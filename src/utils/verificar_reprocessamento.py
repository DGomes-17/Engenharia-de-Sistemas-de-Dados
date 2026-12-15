"""Reprocessamento a partir da camada raw, verificado contra o DW (E50).

Reconstrói os factos numa base TEMPORÁRIA a partir da raw de um DW (por omissão, o principal), sem ligar à origem nem
ao MongoDB, e compara-os com os desse DW por chaves naturais (EXCEPT nos dois sentidos). Usa o código de carga do ETL:
  * dimensões: etapa_dimensoes, com os dados mestre lidos da raw (última versão);
  * talões, reposições e relatório: carregar_fonte, com o extrator da raw no lugar do da origem;
  * Google Trends e reviews: as mesmas transformações e o mesmo carregar_facto, sobre o que a raw guarda.
A data de referência de cada fonte é a do watermark do DW lido. Esse DW só é lido; a base temporária é apagada no fim
(exceto com --manter).

Uso (a partir da raiz do projeto; precisa só do contentor do DW):
    python -m src.utils.verificar_reprocessamento
    python -m src.utils.verificar_reprocessamento --fontes fact_opiniao_atributo --reviews-primeira-extracao
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
import tempfile
from collections import Counter
from datetime import date

from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.bootstrap.criar_dw import criar
from src.config import BaseDados, Config, carregar_config
from src.etl.extratores import extract_raw
from src.etl.extratores import extract_reviews as ext_rev
from src.etl.loaders import loader
from src.etl.transforms.transform_gtrends import transformar_interesse
from src.etl.transforms.transform_reviews import transformar_reviews
from src.main_etl import FONTE_GT, FONTE_REVIEWS, FONTES_INTERNAS, carregar_fonte, etapa_dimensoes
from src.utils import controlo
from src.utils.bd import criar_engine

PREFIXO_TEMPORARIO = "visuelle_dw_teste_reprocessamento_"
BASE_TEMPORARIA = PREFIXO_TEMPORARIO + "verificacao"
FACTOS_INTERNOS = tuple(f.etapa for f in FONTES_INTERNAS)
FACTOS = (*FACTOS_INTERNOS, FONTE_GT.etapa, FONTE_REVIEWS.etapa)
_FONTE_DO_FACTO = {**{f.etapa: f.nome for f in FONTES_INTERNAS}, FONTE_GT.etapa: FONTE_GT.nome,
                   FONTE_REVIEWS.etapa: FONTE_REVIEWS.nome}
# A mesma lista de termos que a etapa reviews procura (main_etl.etapa_reviews)
SQL_TERMOS_REVIEWS = ("SELECT termo_pesquisa FROM dw.dim_atributo WHERE termo_pesquisa IS NOT NULL "
                      "AND NOT termo_ambiguo AND atributo_key > 0 ORDER BY 1")
# Chaves artificiais trocadas pela chave natural da dimensão; a data_key já é a data (AAAAMMDD)
_CHAVES_NATURAIS = {
    "produto_key": ("p.produto_id", "JOIN dw.dim_produto p ON p.produto_key = f.produto_key"),
    "loja_key": ("l.loja_id", "JOIN dw.dim_loja l ON l.loja_key = f.loja_key"),
    "atributo_key": ("a.tipo, a.valor", "JOIN dw.dim_atributo a ON a.atributo_key = f.atributo_key"),
}


def _n(valor: int) -> str:
    return f"{valor:,d}".replace(",", " ")


@dataclasses.dataclass(frozen=True)
class Comparacao:
    """Um facto do DW comparado com o reprocessado, linha a linha por chaves naturais."""
    facto: str
    n_dw: int
    n_reprocessado: int
    so_no_dw: int                 # linhas do DW sem linha igual no reprocessado
    so_no_reprocessado: int

    @property
    def iguais(self) -> int:
        return self.n_dw - self.so_no_dw

    @property
    def diferentes(self) -> int:
        return self.so_no_dw + self.so_no_reprocessado

    @property
    def ok(self) -> bool:
        return self.diferentes == 0 and self.n_dw == self.n_reprocessado

    def linha(self) -> str:
        return (f"{self.facto:24s} DW {_n(self.n_dw):>9s} | reprocessado {_n(self.n_reprocessado):>9s} | "
                f"iguais {_n(self.iguais):>9s} | diferentes {_n(self.diferentes)} "
                f"(só no DW {_n(self.so_no_dw)}; só no reprocessado {_n(self.so_no_reprocessado)})")


def projecao_natural(facto: str, colunas: list[str]) -> str:
    """SELECT das colunas de um facto com as chaves artificiais trocadas pelas naturais (sem execucao_id)."""
    selecao, juncoes = [], []
    for coluna in colunas:
        if coluna in _CHAVES_NATURAIS:
            natural, juncao = _CHAVES_NATURAIS[coluna]
            selecao.append(natural)
            juncoes.append(juncao)
        elif coluna.endswith("_key") and coluna != "data_key":
            raise ValueError(f"{facto}.{coluna}: chave artificial sem chave natural conhecida")
        else:
            selecao.append(f"f.{coluna}")
    return " ".join([f"SELECT {', '.join(selecao)} FROM {facto} f", *juncoes])


def comparar(dw: Engine, reprocessado: Engine, facto: str) -> Comparacao:
    """EXCEPT nos dois sentidos. As duas bases estão no mesmo servidor, mas o PostgreSQL não junta bases diferentes numa
    consulta: a projeção do DW (só lido) é copiada para uma tabela temporária da base reprocessada."""
    tabela = f"dw.{facto}"
    with reprocessado.connect() as c:
        colunas = [col for (col,) in c.execute(text(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = 'dw' AND table_name = :t "
            "ORDER BY ordinal_position"), {"t": facto}) if col != "execucao_id"]
    sql = projecao_natural(tabela, colunas)
    with tempfile.TemporaryFile() as buf:
        ligacao = dw.raw_connection()
        try:
            cur = ligacao.cursor()
            cur.execute("SET TRANSACTION READ ONLY")
            cur.copy_expert(f"COPY ({sql}) TO STDOUT", buf)
            ligacao.rollback()
        finally:
            ligacao.close()
        buf.seek(0)
        with reprocessado.begin() as c:
            c.execute(text(f"CREATE TEMP TABLE cmp_dw ON COMMIT DROP AS {sql} WITH NO DATA"))
            c.connection.dbapi_connection.cursor().copy_expert("COPY cmp_dw FROM STDIN", buf)
            n_dw, n_rep, so_dw, so_rep = c.execute(text(f"""
                SELECT (SELECT count(*) FROM cmp_dw), (SELECT count(*) FROM ({sql}) r),
                       (SELECT count(*) FROM (TABLE cmp_dw EXCEPT {sql}) a),
                       (SELECT count(*) FROM ({sql} EXCEPT TABLE cmp_dw) b)""")).one()
    return Comparacao(facto, n_dw, n_rep, so_dw, so_rep)


# ====================================================================== Google Trends e reviews
def _executar(destino: Engine, etapa: str, ref: date, parametros: dict, carga) -> dict[str, int]:
    """Corre `carga(conexão, execucao_id)` numa transação, registada em ctl.execucao como as etapas do ETL."""
    execucao_id = controlo.iniciar_execucao(destino, "reprocessamento", etapa, "inicial", ref,
                                            {"data_referencia": ref.isoformat(), "fonte": "raw", **parametros})
    try:
        with destino.begin() as c:
            resumo = carga(c, execucao_id)
    except BaseException as erro:
        controlo.registar_falha(destino, execucao_id, etapa, erro)
        raise
    controlo.terminar_execucao(destino, execucao_id, "sucesso", linhas_lidas=resumo["lidas"],
                               linhas_carregadas=resumo["facto"], mensagem=str(resumo))
    print(f"{etapa} (a partir da raw): " + ", ".join(f"{k} {_n(v)}" for k, v in resumo.items()), flush=True)
    return resumo


def reprocessar_google_trends(raw: Engine, destino: Engine, ref: date) -> dict[str, int]:
    """fact_interesse_pesquisa a partir de raw.gtrends_interesse (sem ler o CSV)."""
    def carga(c, execucao_id):
        incremento = extract_raw.extrair_interesse(raw, ref, None)
        resultado = transformar_interesse(incremento)
        c.execute(text("TRUNCATE stg.interesse_pesquisa"))
        loader.copiar(c, "stg.interesse_pesquisa", resultado.stg)
        return {"lidas": len(incremento), "facto": loader.carregar_facto(c, FONTE_GT.facto, execucao_id),
                **{f"q_{k}": v for k, v in resultado.contagens().items()},
                "q_Q08": len(loader.interesse_sem_dimensao(c))}
    return _executar(destino, FONTE_GT.etapa, ref, {}, carga)


def reprocessar_reviews(raw: Engine, destino: Engine, ref: date, ate_execucao: int | None = None) -> dict[str, int]:
    """fact_opiniao_atributo a partir de raw.reviews_amazon e raw.produtos_amazon (sem o MongoDB), pelos mesmos blocos
    de semanas da etapa reviews. Com `ate_execucao`, só as extrações até essa execução."""
    with destino.connect() as c:
        termos = [t for (t,) in c.execute(text(SQL_TERMOS_REVIEWS))]

    def carga(c, execucao_id):
        inicio, fim = ext_rev.janela(ref, None)
        c.execute(text("TRUNCATE stg.opiniao_atributo"))
        lidas, regras = 0, Counter()
        for b_inicio, b_fim in ext_rev.blocos(inicio, fim):
            reviews = extract_raw.extrair_reviews(raw, b_inicio, b_fim, ate_execucao)
            produtos = extract_raw.extrair_produtos_amazon(raw, b_inicio, b_fim, ate_execucao)
            resultado = transformar_reviews(reviews, produtos, termos)
            loader.copiar(c, "stg.opiniao_atributo", resultado.stg)
            lidas += len(reviews)
            regras.update(resultado.contagens())
            del reviews, produtos, resultado
        return {"lidas": lidas, "facto": loader.carregar_facto(c, FONTE_REVIEWS.facto, execucao_id),
                **{f"q_{k}": v for k, v in sorted(regras.items())}, "q_Q08": len(loader.opiniao_sem_dimensao(c))}
    return _executar(destino, FONTE_REVIEWS.etapa, ref, {"ate_execucao": ate_execucao}, carga)


def primeira_extracao_reviews(raw: Engine) -> int | None:
    """execucao_id da primeira extração das reviews guardada na raw (no DW principal, a anterior à recarga de 10/12)."""
    with raw.connect() as c:
        c.exec_driver_sql("SET TRANSACTION READ ONLY")
        return c.execute(text("SELECT min(execucao_id) FROM raw.reviews_amazon")).scalar_one()


# ====================================================================== base temporária e orquestração
def _verificar_nome(nome: str) -> None:
    if not nome.startswith(PREFIXO_TEMPORARIO):
        raise ValueError(f"a base temporária tem de começar por {PREFIXO_TEMPORARIO} (recebido: {nome})")


def apagar_base_temporaria(bd: BaseDados) -> None:
    """Apaga uma base temporária do reprocessamento, no servidor do DW."""
    _verificar_nome(bd.nome)
    admin = criar_engine(dataclasses.replace(bd, nome="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{bd.nome}" WITH (FORCE)'))
    finally:
        admin.dispose()


def _criar_base_temporaria(cfg: Config) -> None:
    apagar_base_temporaria(cfg.dw)
    admin = criar_engine(dataclasses.replace(cfg.dw, nome="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as c:
            c.execute(text(f'CREATE DATABASE "{cfg.dw.nome}"'))
    finally:
        admin.dispose()
    criar(cfg)


def _referencias(raw: Engine) -> dict[str, date]:
    with raw.connect() as c:
        c.exec_driver_sql("SET TRANSACTION READ ONLY")
        return dict(c.execute(text("SELECT fonte, data_referencia FROM ctl.watermark")).all())


def reprocessar(cfg: Config, fontes=FACTOS, base_raw: str | None = None, destino: str = BASE_TEMPORARIA,
                reviews_ate_execucao: int | None = None, manter: bool = False) -> list[Comparacao]:
    """Reprocessa `fontes` (nomes dos factos) a partir da raw de `base_raw` numa base temporária `destino` e
    compara-as com os factos de `base_raw`. A origem e o MongoDB de `cfg` nunca são usados."""
    desconhecidas = sorted(set(fontes) - set(FACTOS))
    if desconhecidas:
        raise ValueError(f"fontes desconhecidas: {desconhecidas} (conhecidas: {', '.join(FACTOS)})")
    if not fontes:
        # sem factos não há nada a comparar, e o resultado vazio passaria por «todos iguais»
        raise ValueError(f"nenhum facto a reprocessar (conhecidos: {', '.join(FACTOS)})")
    _verificar_nome(destino)
    bd_raw = dataclasses.replace(cfg.dw, nome=base_raw or cfg.dw.nome)
    if bd_raw.nome == destino:
        raise ValueError(f"a base temporária {destino} não pode ser a base de onde se lê a raw: seria apagada antes "
                         "de ser lida")
    # para o ETL, a «origem» passa a ser o DW de onde se lê a raw, e o DW a base temporária
    cfg_reproc = dataclasses.replace(cfg, origem=bd_raw, dw=dataclasses.replace(cfg.dw, nome=destino))
    raw = criar_engine(bd_raw)
    try:
        refs = _referencias(raw)
        sem_carga = [f for f in fontes if _FONTE_DO_FACTO[f] not in refs]
        if sem_carga:
            raise ValueError(f"{bd_raw.nome} não tem carga (watermark) de: {', '.join(sem_carga)}")
        ref_internos = [refs[f.nome] for f in FONTES_INTERNAS if f.nome in refs]
        ref_dimensoes = max(ref_internos or [refs[_FONTE_DO_FACTO[f]] for f in fontes])

        reprocessado = criar_engine(cfg_reproc.dw)
        try:
            _criar_base_temporaria(cfg_reproc)
            etapa_dimensoes(ref_dimensoes, cfg_reproc, extrair_mestre=extract_raw.extrair_mestre)
            for fonte in FONTES_INTERNAS:
                if fonte.etapa in fontes:
                    carregar_fonte(dataclasses.replace(fonte, extrair=extract_raw.extrator(fonte.nome)), "inicial",
                                   refs[fonte.nome], cfg_reproc)
            if FONTE_GT.etapa in fontes:
                reprocessar_google_trends(raw, reprocessado, refs[FONTE_GT.nome])
            if FONTE_REVIEWS.etapa in fontes:
                reprocessar_reviews(raw, reprocessado, refs[FONTE_REVIEWS.nome], reviews_ate_execucao)
            return [comparar(raw, reprocessado, f) for f in FACTOS if f in fontes]
        finally:
            reprocessado.dispose()
            if not manter:
                apagar_base_temporaria(cfg_reproc.dw)
    finally:
        raw.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Reprocessa os factos a partir da raw numa base temporária, sem a origem nem o MongoDB, e compara-os "
                    "com os do DW por chaves naturais.")
    parser.add_argument("--fontes", default=",".join(FACTOS),
                        help=f"factos a reprocessar, separados por vírgulas (por omissão, os cinco: {','.join(FACTOS)})")
    parser.add_argument("--base-raw", default=None, help="DW de onde se lê a raw e com que se compara (por omissão, o "
                                                         "do .env); só é lido")
    parser.add_argument("--destino", default=BASE_TEMPORARIA,
                        help=f"base temporária (por omissão {BASE_TEMPORARIA}); é recriada")
    parser.add_argument("--reviews-primeira-extracao", action="store_true",
                        help="reviews: só a primeira extração guardada na raw (a anterior à recarga de 2026-12-10)")
    parser.add_argument("--manter", action="store_true", help="não apaga a base temporária no fim")
    args = parser.parse_args(argv)
    fontes = [f.strip() for f in args.fontes.split(",") if f.strip()]
    if not fontes or set(fontes) - set(FACTOS):
        parser.error(f"fontes vazias ou desconhecidas; use {','.join(FACTOS)}")
    if args.reviews_primeira_extracao and FONTE_REVIEWS.etapa not in fontes:
        parser.error(f"--reviews-primeira-extracao só se aplica a {FONTE_REVIEWS.etapa}; inclua-o em --fontes")
    cfg = carregar_config()
    nome_raw = args.base_raw or cfg.dw.nome
    ate = None
    if args.reviews_primeira_extracao:
        engine = criar_engine(dataclasses.replace(cfg.dw, nome=nome_raw))
        try:
            ate = primeira_extracao_reviews(engine)
        finally:
            engine.dispose()
        if ate is None:
            parser.error(f"{nome_raw} não tem reviews na raw: não há primeira extração a reprocessar")
        print(f"Reviews: só a primeira extração guardada na raw (execucao_id {ate})")
    print(f"Reprocessamento a partir da raw de {nome_raw}, sem a origem nem o MongoDB, na base {args.destino}")
    comparacoes = reprocessar(cfg, fontes, nome_raw, args.destino, ate, args.manter)
    print(f"\nComparação com {nome_raw}, por chaves naturais (EXCEPT nos dois sentidos):")
    for c in comparacoes:
        print("  " + c.linha())
    iguais = all(c.ok for c in comparacoes)
    print("\nResultado: " + ("todos os factos iguais ao DW" if iguais else "HÁ DIFERENÇAS (reportar; não ajustar)"))
    return 0 if iguais else 1


if __name__ == "__main__":
    sys.exit(main())
