"""Cópias de segurança e teste de restauro (RM8, ADR-0024) sobre bases temporárias pequenas.

Marcadores `integracao` e `docker` (o do MongoDB também `mongo`): precisam da stack a correr. Cada teste cria a sua
base sintética (visuelle_dw_teste_copias_fonte_* ou reviews_teste_copias_fonte_*), faz `guardar` para uma pasta
temporária fora do repositório e `verificar`, que restaura noutra base temporária, compara com o manifesto e a
apaga. No PostgreSQL, uma linha escrita na fonte depois do pg_dump não entra na impressão, que se tira no mesmo
instantâneo. Nenhuma base principal é copiada nem alterada: só se liga à base de manutenção `postgres` para criar e
apagar as temporárias.
"""
from __future__ import annotations

import dataclasses
import json
import shutil
import subprocess
import uuid

import pytest
from sqlalchemy import text

from src.config import carregar_config
from src.reviews import cliente, config_reviews
from src.utils import copias
from src.utils.bd import criar_engine
from src.utils.copias import Alvo

pytestmark = [pytest.mark.integracao, pytest.mark.docker]
CFG = carregar_config()
SERVIDOR_DW = dataclasses.replace(CFG.dw, nome="postgres")

SQL_FONTE = """
CREATE SCHEMA dw;
CREATE TABLE dw.produto (produto_id serial PRIMARY KEY, nome text NOT NULL, preco numeric(10,2), lancado timestamptz,
                         atributos jsonb, etiquetas text[]);
INSERT INTO dw.produto (nome, preco, lancado, atributos, etiquetas)
SELECT 'Saia plissada nº ' || g || CASE WHEN g % 7 = 0 THEN ' — coleção «verão»' ELSE '' END,
       CASE WHEN g % 5 = 0 THEN NULL ELSE round((g * 3.7)::numeric, 2) END,
       timestamptz '2019-01-07 00:00:00+00' + g * interval '1 day 3 hours',
       jsonb_build_object('cor', (ARRAY['azul', 'preto', 'branco'])[1 + g % 3], 'tamanho', g % 4),
       ARRAY['t' || g % 2, 'linha']
FROM generate_series(1, 60) AS g;
CREATE TABLE dw.semana (semana date PRIMARY KEY, unidades double precision, duracao interval);
INSERT INTO dw.semana
SELECT d::date, random() * 100, d - timestamp '2019-01-07'
FROM generate_series(timestamp '2019-01-07', timestamp '2019-12-30', interval '7 days') AS d;
CREATE TABLE public.vazia (x integer);
CREATE VIEW dw.vw_caras AS SELECT * FROM dw.produto WHERE preco > 100;
"""


@pytest.fixture(scope="module", autouse=True)
def docker_disponivel():
    if shutil.which("docker") is None:
        pytest.skip("Docker não está instalado nesta máquina")


def _temporarias_pg() -> set[str]:
    engine = criar_engine(SERVIDOR_DW)
    try:
        with engine.connect() as c:
            return {r[0] for r in c.execute(text(
                "SELECT datname FROM pg_database WHERE starts_with(datname, 'visuelle_dw_teste_copias_')"))}
    finally:
        engine.dispose()


@pytest.fixture()
def fonte_pg():
    nome = f"visuelle_dw_teste_copias_fonte_{uuid.uuid4().hex[:8]}"
    admin = criar_engine(SERVIDOR_DW, isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as c:
            c.execute(text(f'CREATE DATABASE "{nome}"'))
    except Exception as erro:                                  # noqa: BLE001 — qualquer falha de ligação
        admin.dispose()
        pytest.skip(f"Servidor do DW inacessível: {erro}")
    try:
        engine = criar_engine(dataclasses.replace(CFG.dw, nome=nome))
        with engine.begin() as c:
            c.execute(text(SQL_FONTE))
        engine.dispose()
        yield nome
    finally:
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
        admin.dispose()


def test_copia_e_restauro_de_uma_base_pequena_postgresql(fonte_pg, tmp_path):
    antes = _temporarias_pg()
    fonte = criar_engine(dataclasses.replace(CFG.dw, nome=fonte_pg))

    def executar_e_escrever_depois_do_dump(cmd, **kwargs):
        # Uma escrita entre o fim do pg_dump e a impressão: a impressão tem de ver a base como o dump a viu.
        r = subprocess.run(cmd, **kwargs)
        if "pg_dump" in cmd and "--version" not in cmd:
            with fonte.begin() as c:
                c.execute(text("INSERT INTO dw.produto (nome) VALUES ('depois da cópia')"))
        return r

    try:
        pasta = copias.guardar(tmp_path / "copias", alvos=[Alvo("postgresql", "postgres_dw", fonte_pg,
                                                               CFG.dw.utilizador)],
                               cfg=CFG, executar=executar_e_escrever_depois_do_dump)
        with fonte.connect() as c:
            assert c.execute(text("SELECT count(*) FROM dw.produto")).scalar_one() == 61
    finally:
        fonte.dispose()
    (entrada,) = copias.ler_manifesto(pasta)["copias"]
    assert set(entrada["impressao"]) == {"dw.produto", "dw.semana", "public.vazia"}     # a vista não é tabela
    assert entrada["impressao"]["dw.produto"]["linhas"] == 60 and entrada["impressao"]["public.vazia"]["linhas"] == 0
    assert entrada["bytes"] == (pasta / entrada["ficheiro"]).stat().st_size > 0
    assert entrada["versao_servidor"].startswith("16") and entrada["versao_ferramenta"].startswith("pg_dump")
    assert entrada["imagem"] == "postgres:16"

    (resultado,) = copias.verificar(pasta, cfg=CFG)
    assert resultado["diferencas"] == [] and resultado["objetos"] == 3
    assert resultado["temporaria"].startswith("visuelle_dw_teste_copias_")
    assert _temporarias_pg() == antes                          # a base de restauro foi apagada

    # A comparação não é vazia: com a impressão do manifesto alterada, o restauro passa a ser dado como diferente.
    caminho = pasta / copias.MANIFESTO
    manifesto = json.loads(caminho.read_text(encoding="utf-8"))
    manifesto["copias"][0]["impressao"]["dw.produto"]["linhas"] = 59
    caminho.write_text(json.dumps(manifesto), encoding="utf-8")
    (resultado,) = copias.verificar(pasta, cfg=CFG)
    assert len(resultado["diferencas"]) == 1 and resultado["diferencas"][0].startswith("dw.produto:")
    assert _temporarias_pg() == antes


@pytest.mark.mongo
def test_copia_e_restauro_de_uma_base_pequena_mongodb(tmp_path):
    try:
        ligacao = cliente(config_reviews(), "root", timeout_ms=3000)
        ligacao.admin.command("ping")
    except Exception as erro:                                  # noqa: BLE001 — qualquer falha de ligação
        pytest.skip(f"MongoDB inacessível: {erro}")
    temporarias = lambda: {n for n in ligacao.list_database_names() if n.startswith("reviews_teste_copias_")}
    antes = temporarias()
    nome = f"reviews_teste_copias_fonte_{uuid.uuid4().hex[:8]}"
    try:
        db = ligacao[nome]
        db.reviews.insert_many([{"parent_asin": f"B{i:05d}", "rating": i % 5 + 1, "text": "Vestido ótimo — «leve»",
                                 "timestamp": 1546300800000 + i * 86_400_000,
                                 "images": [{"url": f"https://exemplo/{i}"}] if i % 3 else []} for i in range(40)])
        db.produtos.insert_many([{"parent_asin": f"B{i:05d}", "categories": ["Clothing", "Women"],
                                  "price": None if i % 2 else 19.9} for i in range(8)])
        db.reviews.create_index("parent_asin")

        pasta = copias.guardar(tmp_path / "copias", alvos=[Alvo("mongodb", "mongo_reviews", nome)])
        (entrada,) = copias.ler_manifesto(pasta)["copias"]
        assert {k: v["documentos"] for k, v in entrada["impressao"].items()} == {"produtos": 8, "reviews": 40}
        assert all(v["md5"] for v in entrada["impressao"].values())
        assert entrada["versao_ferramenta"].startswith("mongodump version") and entrada["imagem"] == "mongo:8.0.34"

        (resultado,) = copias.verificar(pasta)
        assert resultado["diferencas"] == [] and resultado["objetos"] == 2
        assert temporarias() == antes | {nome}                 # a base de restauro foi apagada
    finally:
        ligacao.drop_database(nome)
        ligacao.close()
