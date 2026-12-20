"""Regra ETL-09 sem bases de dados: cada script database/dw/NN_*.sql tem de coincidir com o manifesto versionado
database/dw/manifesto_sha256.csv, gerado a partir de `ctl.script_sql` do DW principal. Corre na CI e no hook de
pré-commit; até aqui a regra só atuava quando alguém corria `criar_dw --atualizar` contra um DW."""
from __future__ import annotations

import hashlib
import shutil

import pytest

from src.bootstrap import criar_dw

pytestmark = pytest.mark.unitario


def _copia_da_pasta_sql(destino):
    for nome in criar_dw.FICHEIROS_SQL:
        shutil.copyfile(criar_dw.PASTA_SQL / nome, destino / nome)
    return destino


def test_scripts_do_repositorio_coincidem_com_o_manifesto():
    erros = criar_dw.problemas_manifesto(criar_dw.ler_manifesto_sql())
    assert erros == [], "\n".join(erros)


def test_todos_os_scripts_da_pasta_estao_em_ficheiros_sql():
    # um script novo fora de FICHEIROS_SQL nunca seria aplicado pelo criar_dw
    na_pasta = sorted(p.name for p in criar_dw.PASTA_SQL.glob("[0-9][0-9]_*.sql"))
    assert na_pasta == list(criar_dw.FICHEIROS_SQL)


def test_comentario_mudado_num_script_aplicado_falha_com_a_regra(tmp_path):
    pasta = _copia_da_pasta_sql(tmp_path)
    alvo = pasta / "05_dimensoes.sql"
    alvo.write_bytes(alvo.read_bytes().replace(b"-- ", b"-- (comentario mudado) ", 1))
    erros = criar_dw.problemas_manifesto(criar_dw.ler_manifesto_sql(), pasta)
    assert len(erros) == 1
    assert erros[0].startswith("05_dimensoes.sql:") and "ETL-09" in erros[0] and "script novo" in erros[0]
    # aceitar a edição só no manifesto deixaria os DW já criados a recusar o --atualizar
    assert "criar_dw --atualizar --aceitar-alterados" in erros[0]


def test_script_novo_sem_linha_no_manifesto_diz_que_linha_acrescentar(tmp_path):
    pasta = _copia_da_pasta_sql(tmp_path)
    lf = b"COMMENT ON SCHEMA dw IS 'teste';\n"
    (pasta / "18_novo.sql").write_bytes(lf.replace(b"\n", b"\r\n"))       # checkout em Windows
    ficheiros = criar_dw.FICHEIROS_SQL + ("18_novo.sql",)
    manifesto = criar_dw.ler_manifesto_sql()
    erros = criar_dw.problemas_manifesto(manifesto, pasta, ficheiros)
    linha = f"18_novo.sql,{hashlib.sha256(lf).hexdigest()}"
    assert len(erros) == 1 and erros[0].startswith("18_novo.sql:") and linha in erros[0]

    (tmp_path / "manifesto.csv").write_text("nome,sha256\r\n" + "".join(f"{n},{s}\r\n" for n, s in manifesto.items())
                                            + linha + "\r\n", encoding="utf-8", newline="")
    assert criar_dw.problemas_manifesto(criar_dw.ler_manifesto_sql(tmp_path / "manifesto.csv"), pasta, ficheiros) == []


SHA_A, SHA_B = "a" * 64, "b" * 64


# o manifesto edita-se à mão (uma linha por script novo): uma linha repetida ou truncada, p. ex. ao integrar
# ramos, não pode ser aceite em silêncio nem rebentar com KeyError/AttributeError
@pytest.mark.parametrize(("conteudo", "esperado"), [
    (f"nome,sha256\n01_esquemas.sql,{SHA_A}\n01_esquemas.sql,{SHA_B}\n",
     "manifesto.csv, linha 3: 01_esquemas.sql repetido"),
    (f"nome,sha256\n01_esquemas.sql,{SHA_A}\n02_ctl.sql\n", "manifesto.csv, linha 3: SHA-256 inválido para 02_ctl.sql"),
    (f"nome,sha256\n01_esquemas.sql,{SHA_A[:-1]}\n", "manifesto.csv, linha 2: SHA-256 inválido para 01_esquemas.sql"),
    (f"script,sha256\n01_esquemas.sql,{SHA_A}\n", "manifesto.csv: cabeçalho ['script', 'sha256']"),
], ids=["nome-repetido", "sem-sha", "sha-truncado", "cabecalho"])
def test_manifesto_mal_formado_falha_e_diz_a_linha(tmp_path, conteudo, esperado):
    (tmp_path / "manifesto.csv").write_text(conteudo, encoding="utf-8")
    with pytest.raises(ValueError) as erro:
        criar_dw.ler_manifesto_sql(tmp_path / "manifesto.csv")
    assert str(erro.value).startswith(esperado)


def test_manifesto_gravado_com_bom_le_se_como_sem_bom(tmp_path):
    # o «CSV UTF-8» do Excel e alguns editores de Windows gravam um BOM antes do cabeçalho
    (tmp_path / "manifesto.csv").write_text(f"nome,sha256\r\n01_esquemas.sql,{SHA_A}\r\n", encoding="utf-8-sig")
    assert criar_dw.ler_manifesto_sql(tmp_path / "manifesto.csv") == {"01_esquemas.sql": SHA_A}


def test_script_aplicado_retirado_de_ficheiros_sql_falha(tmp_path):
    pasta = _copia_da_pasta_sql(tmp_path)
    erros = criar_dw.problemas_manifesto(criar_dw.ler_manifesto_sql(), pasta, criar_dw.FICHEIROS_SQL[:-1])
    ultimo = criar_dw.FICHEIROS_SQL[-1]
    assert len(erros) == 1 and erros[0].startswith(f"{ultimo}:") and "não se retira" in erros[0]
