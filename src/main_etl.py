"""Orquestrador do ETL (ao estilo do main_etl.py da NextByte).

Etapas:
  * dimensoes        (Fase 2) — dados mestre e calendário; reconstrói as 5 dimensões (SCD tipo 1)
  * factos_internos  (Fase 3) — corre `dimensoes` à mesma data de referência e depois carrega
                       fact_compra, fact_reposicao e fact_relatorio_vendas, uma fonte de cada vez
  * google_trends    (Fase 4) — fonte externa: lê vis2_gtrends_data.csv (verificado contra o manifesto),
                       guarda a cópia datada em data/landing/gtrends e carga fact_interesse_pesquisa
  * reviews          (Fase 9) — fonte semiestruturada: extrai do MongoDB (reviews da Amazon carregadas por
                       src.bootstrap.importar_reviews) e carrega fact_opiniao_atributo (ADR-0019)

Carga incremental SIMULADA (decisão D6 — não é CDC): cada fonte tem um watermark em ctl.watermark
(maior data de negócio já carregada + data de referência da última carga). Em cada execução só se
extrai a janela entre o watermark e a data de referência; raw, stg, facto, quarentena e watermark
são escritos na MESMA transação (uma por fonte). Se algo falhar, nada fica carregado e o watermark
não avança; a execução fica registada como 'falha' em ctl.execucao e o erro em ctl.erro.
Os titulares da lista de supressão (RC8; SUPRESSAO_FICHEIRO) não são extraídos da origem nem do MongoDB. A origem é
lida com o papel só de leitura ORIGEM_LEITURA_USER (E51); sem ele, com ORIGEM_USER e um aviso.

Uso (a partir da raiz do projeto):
    python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
    python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
    python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia 2020-03-02
    python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
    python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24

A data de referência simula "o dia em que o ETL corre": só entra informação com data de
negócio anterior a ela (por omissão, 2020-02-24 = fim do período de análise).
"""
from __future__ import annotations

import argparse
import sys
import time
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Callable

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from src.analise.catalogo_modelos import catalogo
from src.config import RAIZ_PROJETO, Config, base_leitura_origem, carregar_config
from pathlib import Path
from types import SimpleNamespace

from src.etl.extratores import extract_gtrends as gt
from src.etl.extratores import extract_origem as ext
from src.etl.extratores import extract_reviews as ext_rev
from src.etl.loaders import loader
from src.etl.transforms.transform_compras import transformar_compras
from src.etl.transforms.transform_gtrends import qualidade_series, transformar_interesse
from src.etl.transforms.transform_dimensoes import gerar_calendario, transformar_atributos, transformar_produtos
from src.etl.transforms.transform_relatorio import transformar_relatorio
from src.etl.transforms.transform_reposicoes import transformar_reposicoes
from src.etl.transforms.transform_reviews import transformar_reviews
from src.etl.transforms.validacoes import ResultadoTransformacao
from src.reviews import MANIFESTO_REVIEWS, ConfigReviews, cliente, config_reviews
from src.utils import controlo, quarentena, supressao
from src.utils.bd import criar_engine

DATA_REFERENCIA_PADRAO = date(2020, 2, 24)
MODOS = ("inicial", "incremental")


class CargaRecusada(RuntimeError):
    """O modo pedido não é compatível com o estado do DW (nada foi alterado)."""


def _log(msg: str, t0: float) -> None:
    print(f"[{time.perf_counter() - t0:6.1f}s] {msg}", flush=True)


# ====================================================================== dimensões (Fase 2)
def referencia_aceite(ultima: date | None, ref: date, permitir_avanco: bool) -> bool:
    """Regra da ETL-07: sem factos carregados, qualquer data; com factos, a mesma data (ou posterior, se a seguir se
    carregarem os factos)."""
    return ultima is None or ref == ultima or (permitir_avanco and ref > ultima)


def verificar_referencia_dimensoes(dw: Engine, ref: date, permitir_avanco: bool = False) -> None:
    """Os marcos dos produtos (data de lançamento) dependem da data de referência, por isso as dimensões têm de ser
    carregadas à mesma data dos factos internos (achado ETL-07). Sozinha, a etapa só aceita essa data; dentro de
    `factos_internos` (que carrega os factos a seguir) aceita também uma posterior. Sem factos carregados, aceita
    qualquer data."""
    with dw.connect() as c:
        # um DW só com a estrutura da Fase 2 ainda não tem factos (a coluna data_referencia chega com o 06)
        if not c.execute(text("SELECT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'ctl' "
                              "AND table_name = 'watermark' AND column_name = 'data_referencia')")).scalar_one():
            return
        ultima = c.execute(text("SELECT max(data_referencia) FROM ctl.watermark WHERE fonte = ANY(:f)"),
                           {"f": [f.nome for f in FONTES_INTERNAS]}).scalar_one()
    if referencia_aceite(ultima, ref, permitir_avanco):
        return
    raise CargaRecusada(
        f"dimensoes: os factos internos estão carregados até {ultima}; com a referência {ref} as datas de lançamento "
        f"deixariam de corresponder aos factos. Use --data-referencia {ultima}, ou avance com a etapa "
        "factos_internos (que carrega as dimensões à mesma data). Nada foi alterado.")


def _extrair_mestre(origem: Engine, ref: date, excluir_clientes: frozenset[int] = frozenset()
                    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    return (ext.extrair_produtos(origem), ext.extrair_lojas(origem),
            ext.extrair_marcos_produto(origem, ref, excluir_clientes))


def etapa_dimensoes(data_referencia: date, cfg: Config | None = None, _dentro_dos_factos: bool = False,
                    extrair_mestre: Callable[[Engine, date], tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]]
                    = _extrair_mestre) -> dict[str, int]:
    """Extrai dados mestre da origem e carrega as 5 dimensões numa única transação no DW.

    `extrair_mestre` (produtos, lojas e marcos) recebe o engine de `cfg.origem`; o reprocessamento a partir da raw
    passa um que lê a raw de um DW (src/utils/verificar_reprocessamento.py)."""
    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    origem, dw = criar_engine(base_leitura_origem(cfg)), criar_engine(cfg.dw)
    try:
        verificar_referencia_dimensoes(dw, data_referencia, permitir_avanco=_dentro_dos_factos)
    except CargaRecusada:
        origem.dispose()
        dw.dispose()
        raise
    execucao_id = controlo.iniciar_execucao(dw, "etl", "dimensoes", "completo", data_referencia,
                                            {"data_referencia": data_referencia.isoformat()})
    try:
        # ---- extração (só leitura na origem)
        if extrair_mestre is _extrair_mestre:
            # a lista de supressão (RC8) aplica-se à extração dos marcos da origem
            produtos, lojas, marcos = _extrair_mestre(origem, data_referencia, supressao.da_config(cfg).clientes)
        else:
            produtos, lojas, marcos = extrair_mestre(origem, data_referencia)
        _log(f"Extraídos {len(produtos)} produtos, {len(lojas)} lojas e marcos à data {data_referencia}", t0)

        # ---- transformação (sem acesso a bases)
        stg_produto = transformar_produtos(produtos, marcos)
        atributos = transformar_atributos(stg_produto)
        calendario = gerar_calendario()
        modelos = catalogo()
        sem_atributos = produtos[~produtos["atributos_conhecidos"]]

        # ---- carga: raw -> stg -> dw numa única transação
        with dw.begin() as c:
            # raw guarda só versões novas ou alteradas (I31): reexecutar não repete dados estáticos
            n_raw = (loader.copiar_raw_versionado(c, "raw.produto", produtos, ["produto_id"], execucao_id)
                     + loader.copiar_raw_versionado(c, "raw.loja", lojas, ["loja_id"], execucao_id)
                     + loader.copiar_raw_versionado(c, "raw.produto_marco", marcos, ["produto_id"], execucao_id))
            c.execute(text("TRUNCATE stg.produto, stg.loja"))
            loader.copiar(c, "stg.produto", stg_produto)
            loader.copiar(c, "stg.loja", lojas)
            n_atr = loader.carregar_dim_atributo(c, atributos)
            n_prod = loader.carregar_dim_produto(c)
            n_loja = loader.carregar_dim_loja(c)
            n_data = loader.carregar_dim_data(c, calendario)
            loader.carregar_dim_modelo(c, modelos)        # o resumo conta len(modelos)
            n_q = quarentena.enviar(c, execucao_id, "Q07", "origem.produto", "dw.dim_produto",
                                    sem_atributos, ["produto_id"])
    except BaseException as erro:
        controlo.registar_falha(dw, execucao_id, "dimensoes", erro)
        raise
    else:                                   # depois do COMMIT: um erro aqui não marca 'falha' uma carga confirmada
        _log("Dimensões carregadas (COMMIT)", t0)
        resumo = {"dim_atributo": n_atr, "dim_produto": n_prod, "dim_loja": n_loja,
                  "dim_data": n_data, "dim_modelo": len(modelos), "raw_versoes_novas": n_raw,
                  "quarentena_Q07": n_q}
        controlo.terminar_execucao(dw, execucao_id, "sucesso",
                                   linhas_lidas=len(produtos) + len(lojas),
                                   linhas_carregadas=n_atr + n_prod + n_loja + n_data + len(modelos),
                                   linhas_quarentena=n_q, mensagem=str(resumo))
        return resumo
    finally:
        origem.dispose()
        dw.dispose()


# ====================================================================== factos internos (Fase 3)
@dataclass(frozen=True)
class FonteInterna:
    """Uma fonte interna e o facto que alimenta."""
    nome: str                 # chave do watermark (tabela de origem principal)
    etapa: str                # nome da etapa em ctl.execucao
    facto: str
    tabela_stg: str
    coluna_negocio: str       # coluna da data de negócio usada no watermark
    extrair: Callable[[Engine, date, datetime | None, supressao.ListaSupressao], dict[str, pd.DataFrame]]
    transformar: Callable[[dict[str, pd.DataFrame]], ResultadoTransformacao]
    raw: tuple[tuple[str, str], ...]           # (dataframe extraído, tabela raw) — incrementos
    raw_versionado: tuple[tuple[str, str, tuple[str, ...]], ...] = ()   # dados estáticos (só versões novas)


def _extrair_compras(o, ref, wm, lista):
    return {"compras": ext.extrair_compras(o, ref, wm, lista.clientes)}


def _extrair_reposicoes(o, ref, wm, _lista):
    return {"reposicoes": ext.extrair_reposicoes(o, ref, wm)}


def _extrair_relatorio(o, ref, wm, _lista):
    return {"vendas": ext.extrair_relatorio(o, ref, wm), "descontos": ext.extrair_descontos(o, ref, wm),
            "precos": ext.extrair_precos_pares(o, ref, wm)}


FONTES_INTERNAS: tuple[FonteInterna, ...] = (
    FonteInterna("origem.compra_cliente", "fact_compra", "dw.fact_compra", "stg.compra_cliente", "data_hora",
                 _extrair_compras, lambda d: transformar_compras(d["compras"]),
                 raw=(("compras", "raw.compra_cliente"),)),
    FonteInterna("origem.reposicao", "fact_reposicao", "dw.fact_reposicao", "stg.reposicao", "semana_inicio",
                 _extrair_reposicoes, lambda d: transformar_reposicoes(d["reposicoes"]),
                 raw=(("reposicoes", "raw.reposicao"),)),
    FonteInterna("origem.venda_semanal_relatorio", "fact_relatorio_vendas", "dw.fact_relatorio_vendas",
                 "stg.relatorio_vendas", "semana_inicio",
                 _extrair_relatorio, lambda d: transformar_relatorio(d["vendas"], d["descontos"], d["precos"]),
                 raw=(("vendas", "raw.venda_semanal_relatorio"), ("descontos", "raw.desconto_semanal")),
                 raw_versionado=(("precos", "raw.lancamento_produto_loja", ("produto_id", "loja_id")),)),
)
FONTES_POR_NOME = {f.nome: f for f in FONTES_INTERNAS}

# Fonte associada a cada problema no registo da quarentena (identidade: regra + fonte + chave)
_FONTE_PROBLEMA = {"Q01": "origem.venda_semanal_relatorio", "Q02": "origem.desconto_semanal"}


def _verificar_modo(estado: controlo.EstadoWatermark | None, n_factos: int, fonte: FonteInterna,
                    modo: str, ref: date) -> None:
    if modo == "inicial":
        if estado is not None or n_factos:
            raise CargaRecusada(
                f"{fonte.nome}: já existe uma carga ({fonte.facto} {'com' if n_factos else 'sem'} dados, watermark "
                f"{'presente' if estado else 'ausente'}). Use --modo incremental.")
    elif modo == "incremental":
        if estado is None:
            raise CargaRecusada(f"{fonte.nome}: ainda não há carga inicial. Use --modo inicial (retoma as fontes em falta).")
        if estado.data_referencia is not None and ref < estado.data_referencia:
            raise CargaRecusada(
                f"{fonte.nome}: a data de referência não pode recuar ({ref} < {estado.data_referencia}, "
                "última carga). Nada foi alterado.")
    else:
        raise ValueError(f"Modo desconhecido: {modo}")


def verificar_modo(dw: Engine, modo: str, ref: date) -> list[FonteInterna]:
    """Verificação prévia (só leitura) para todas as fontes: recusa antes de escrever qualquer coisa.

    Devolve as fontes a carregar. No modo 'inicial', uma carga interrompida a meio é RETOMÁVEL (decisão I75):
    as fontes que já concluíram a carga inicial à MESMA data de referência são ignoradas e as que ainda não
    têm watermark (e têm o facto vazio) são carregadas. Continua a recusar:
      * uma segunda carga inicial sobre uma etapa já concluída (todas as fontes com watermark);
      * uma fonte com dados no facto e sem watermark (estado inconsistente);
      * uma fonte já carregada com outra data de referência.
    """
    estados = {}
    with dw.connect() as c:
        for fonte in FONTES_INTERNAS:
            estado = controlo.ler_estado_watermark(c, fonte.nome, bloquear=False)
            n = c.execute(text(f"SELECT count(*) FROM (SELECT 1 FROM {fonte.facto} LIMIT 1) x")).scalar_one()
            estados[fonte.nome] = (estado, n)
    if modo != "inicial" or all(e is None for e, _ in estados.values()):
        for fonte in FONTES_INTERNAS:          # comportamento anterior: todas as fontes no mesmo estado
            _verificar_modo(*estados[fonte.nome], fonte, modo, ref)
        return list(FONTES_INTERNAS)

    # modo inicial com pelo menos uma fonte já carregada: só é aceite como retoma de uma carga interrompida
    a_carregar = []
    for fonte in FONTES_INTERNAS:
        estado, n = estados[fonte.nome]
        if estado is None:
            if n:
                raise CargaRecusada(f"{fonte.nome}: {fonte.facto} tem dados mas não tem watermark (estado "
                                    "inconsistente). Nada foi alterado.")
            a_carregar.append(fonte)
        elif estado.data_referencia != ref:
            raise CargaRecusada(f"{fonte.nome}: já carregada com outra data de referência ({estado.data_referencia}); "
                                f"a retoma da carga inicial exige a mesma data ({ref}). Nada foi alterado.")
    if not a_carregar:
        raise CargaRecusada("a carga inicial já está concluída para as 3 fontes. Use --modo incremental.")
    return a_carregar


def carregar_fonte(fonte: FonteInterna, modo: str, ref: date, cfg: Config,
                   apos_carga: Callable[[Connection], None] | None = None) -> dict[str, int]:
    """Carrega uma fonte interna numa única transação (raw -> stg -> facto + quarentena + watermark).

    `apos_carga` permite aos testes simular uma falha depois de o facto ter sido escrito.
    """
    t0 = time.perf_counter()
    origem, dw = criar_engine(base_leitura_origem(cfg)), criar_engine(cfg.dw)
    execucao_id = controlo.iniciar_execucao(dw, "etl", fonte.etapa, modo, ref,
                                            {"data_referencia": ref.isoformat(), "fonte": fonte.nome})
    try:
        with dw.begin() as c:
            # uma carga de cada vez por fonte; o watermark fica bloqueado até ao fim da transação
            c.execute(text("SELECT pg_advisory_xact_lock(hashtext(:f))"), {"f": "etl:" + fonte.nome})
            estado = controlo.ler_estado_watermark(c, fonte.nome)
            n_factos = c.execute(text(f"SELECT count(*) FROM (SELECT 1 FROM {fonte.facto} LIMIT 1) x")).scalar_one()
            _verificar_modo(estado, n_factos, fonte, modo, ref)
            wm = estado.ultima_data_negocio if estado else None

            # ---- extração (só leitura na origem): janela ]watermark, ref[
            dados = fonte.extrair(origem, ref, wm, supressao.da_config(cfg))
            principal = dados[fonte.raw[0][0]]
            lidas = sum(len(d) for d in dados.values())
            _log(f"{fonte.nome}: extraídas {len(principal):,d} linhas (watermark {wm}, referência {ref})", t0)

            # ---- raw: incremento extraído + versões novas dos dados estáticos
            n_raw = 0
            for nome, tabela in fonte.raw:
                with loader.carga_em_massa(c, tabela, len(dados[nome])):
                    n_raw += loader.copiar(c, tabela, dados[nome].assign(execucao_id=execucao_id))
            n_raw += sum(loader.copiar_raw_versionado(c, tabela, dados[nome], list(chave), execucao_id)
                         for nome, tabela, chave in fonte.raw_versionado)

            _log(f"  raw: {n_raw:,d} linhas", t0)
            # ---- transformação e validação (sem acesso a bases)
            resultado = fonte.transformar(dados)
            _log(f"  transformação: {len(resultado.stg):,d} linhas para stg", t0)

            # ---- stg (transitória)
            c.execute(text(f"TRUNCATE {fonte.tabela_stg}"))
            loader.copiar(c, fonte.tabela_stg, resultado.stg)

            # ---- quarentena: problemas de qualidade + Q08 (sem correspondência nas dimensões)
            n_q = 0
            for p in resultado.problemas:
                n_q += quarentena.enviar(c, execucao_id, p.regra, _FONTE_PROBLEMA.get(p.regra, fonte.nome),
                                         fonte.facto, p.registos, p.colunas_chave, p.coluna_detalhe)
            sem_dim = loader.registos_sem_dimensao(c, fonte.tabela_stg)
            if not sem_dim.empty:
                chave = loader.SEM_DIMENSAO[fonte.tabela_stg][0].replace(" ", "").split(",")
                n_q += quarentena.enviar(c, execucao_id, "Q08", fonte.nome, fonte.facto, sem_dim, chave)

            _log(f"  stg e quarentena: {n_q:,d} deteções", t0)
            # ---- facto (idempotente; as linhas sem dimensão ficam de fora pela junção)
            with loader.carga_em_massa(c, fonte.facto, len(resultado.stg)):
                n_facto = loader.carregar_facto(c, fonte.facto, execucao_id)
            if apos_carga:
                apos_carga(c)

            # ---- watermark na MESMA transação: só avança se tudo acima correu bem
            novo_wm = principal[fonte.coluna_negocio].max() if not principal.empty else None
            novo_wm = None if novo_wm is None or pd.isna(novo_wm) else pd.Timestamp(novo_wm).to_pydatetime()
            controlo.atualizar_watermark(c, fonte.nome, novo_wm, execucao_id, ref)
    except BaseException as erro:
        controlo.registar_falha(dw, execucao_id, fonte.etapa, erro)
        raise
    else:                                   # depois do COMMIT: um erro aqui não marca 'falha' uma carga confirmada
        _log(f"{fonte.facto}: {n_facto:,d} linhas inseridas/alteradas, {n_q} deteções na quarentena (COMMIT)", t0)
        resumo = {"lidas": lidas, "raw": n_raw, "stg": len(resultado.stg), "facto": n_facto, "quarentena": n_q,
                  **{f"q_{k}": v for k, v in resultado.contagens().items()}, "q_Q08": len(sem_dim)}
        controlo.terminar_execucao(dw, execucao_id, "sucesso", linhas_lidas=lidas, linhas_carregadas=n_facto,
                                   linhas_quarentena=n_q, mensagem=str(resumo))
        return resumo
    finally:
        origem.dispose()
        dw.dispose()


def etapa_factos_internos(data_referencia: date, modo: str = "incremental",
                          cfg: Config | None = None) -> dict[str, int]:
    """Dimensões à mesma data de referência e depois as três fontes internas (uma transação por fonte)."""
    cfg = cfg or carregar_config()
    dw = criar_engine(cfg.dw)
    try:
        a_carregar = verificar_modo(dw, modo, data_referencia)
    finally:
        dw.dispose()
    resumo: dict[str, int] = {}
    for nome, n in etapa_dimensoes(data_referencia, cfg, _dentro_dos_factos=True).items():
        resumo[f"dimensoes.{nome}"] = n
    for fonte in FONTES_INTERNAS:
        if fonte not in a_carregar:            # retoma da carga inicial: fonte já concluída, não é reprocessada
            print(f"{fonte.nome}: carga inicial já concluída a {data_referencia}; ignorada (retoma)")
            resumo[f"{fonte.etapa}.ja_concluida"] = 1
            continue
        for nome, n in carregar_fonte(fonte, modo, data_referencia, cfg).items():
            resumo[f"{fonte.etapa}.{nome}"] = n
    return resumo


# ====================================================================== Google Trends (Fase 4)
FONTE_GT = SimpleNamespace(nome="gtrends.vis2_gtrends_data", etapa="fact_interesse_pesquisa",
                           facto="dw.fact_interesse_pesquisa")


def _atualizar_qualidade_gt(c: Connection, execucao_id: int) -> int:
    """Qualidade de cada série com TODAS as semanas já carregadas -> dim_atributo (SCD1) + Q10.

    Só descritiva (C1). Devolve o nº de termos esparsos detetados nesta execução.
    """
    serie = pd.read_sql(text("""SELECT a.termo_pesquisa AS termo, f.indice_interesse
                                FROM dw.fact_interesse_pesquisa f JOIN dw.dim_atributo a USING (atributo_key)"""), c)
    if serie.empty:
        return 0
    q = qualidade_series(serie)
    c.execute(text("""UPDATE dw.dim_atributo SET tem_serie_gt = :tem, qualidade_gt = :qual
                      WHERE termo_pesquisa = :termo AND atributo_key > 0
                        AND (tem_serie_gt, qualidade_gt) IS DISTINCT FROM (:tem, :qual)"""),
              [{"tem": bool(r.tem_serie_gt), "qual": r.qualidade_gt, "termo": r.termo} for r in q.itertuples()])
    esparsas = q[q["qualidade_gt"] == "esparsa"].copy()
    esparsas["detalhe"] = [{"semanas": int(r.semanas), "com_valor": int(r.com_valor), "zeros": int(r.zeros),
                            "prop_zeros": round(float(r.prop_zeros), 4)} for r in esparsas.itertuples()]
    return quarentena.enviar(c, execucao_id, "Q10", FONTE_GT.nome, "dw.dim_atributo",
                             esparsas[["termo", "detalhe"]], ["termo"], "detalhe")


def etapa_google_trends(data_referencia: date, modo: str = "incremental", cfg: Config | None = None,
                        pasta_landing: Path = gt.PASTA_LANDING,
                        apos_carga: Callable[[Connection], None] | None = None) -> dict[str, int]:
    """Carga incremental do Google Trends numa única transação (raw -> stg -> facto + quarentena + watermark).

    Não depende da origem: lê o CSV externo. Precisa de dim_atributo carregada (etapa dimensoes).
    `apos_carga` permite aos testes simular uma falha depois de o facto ter sido escrito.
    """
    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    ref, fonte = data_referencia, FONTE_GT
    dw = criar_engine(cfg.dw)
    try:
        with dw.connect() as c:          # verificações prévias, só leitura: nada é escrito se falharem
            _verificar_modo(controlo.ler_estado_watermark(c, fonte.nome, bloquear=False),
                            c.execute(text("SELECT count(*) FROM (SELECT 1 FROM dw.fact_interesse_pesquisa LIMIT 1) x")).scalar_one(),
                            fonte, modo, ref)
            if not c.execute(text("SELECT count(*) FROM dw.dim_atributo WHERE termo_pesquisa IS NOT NULL")).scalar_one():
                raise CargaRecusada("dim_atributo ainda não tem termos: corra primeiro a etapa dimensoes.")
        execucao_id = controlo.iniciar_execucao(dw, "etl", fonte.etapa, modo, ref,
                                                {"data_referencia": ref.isoformat(), "fonte": fonte.nome})
    except Exception:
        dw.dispose()
        raise
    try:
        ficheiro = gt.ler_ficheiro(cfg, pasta_landing)
        _log(f"{ficheiro.nome_original}: {ficheiro.semanas} semanas x {ficheiro.termos} termos, SHA-256 confere; "
             f"cópia {'nova' if ficheiro.copia_nova else 'já existente'} em {ficheiro.copia_landing.name}", t0)
        with dw.begin() as c:
            c.execute(text("SELECT pg_advisory_xact_lock(hashtext(:f))"), {"f": "etl:" + fonte.nome})
            estado = controlo.ler_estado_watermark(c, fonte.nome)
            n_factos = c.execute(text("SELECT count(*) FROM (SELECT 1 FROM dw.fact_interesse_pesquisa LIMIT 1) x")).scalar_one()
            _verificar_modo(estado, n_factos, fonte, modo, ref)
            wm = estado.ultima_data_negocio if estado else None

            # ---- registo do ficheiro recebido (uma vez por conteúdo)
            try:
                copia = ficheiro.copia_landing.resolve().relative_to(RAIZ_PROJETO).as_posix()
            except ValueError:
                copia = ficheiro.copia_landing.as_posix()
            semanas = ficheiro.longo["semana"]
            c.execute(text("""INSERT INTO ctl.ficheiro_externo (sha256, fonte, nome_original, bytes, semanas, termos,
                                  primeira_semana, ultima_semana, copia_landing, execucao_id)
                              VALUES (:sha, :fonte, :nome, :bytes, :sem, :ter, :p, :u, :copia, :e)
                              ON CONFLICT (sha256) DO NOTHING"""),
                      {"sha": ficheiro.sha256, "fonte": fonte.nome, "nome": ficheiro.nome_original,
                       "bytes": ficheiro.bytes, "sem": ficheiro.semanas, "ter": ficheiro.termos,
                       "p": semanas.min().date(), "u": semanas.max().date(), "copia": copia, "e": execucao_id})

            # ---- janela ]watermark, ref[ (semanas já terminadas) -> raw
            incremento = gt.janela(ficheiro.longo, ref, wm)
            _log(f"{fonte.nome}: {len(incremento):,d} valores na janela (watermark {wm}, referência {ref})", t0)
            n_raw = loader.copiar(c, "raw.gtrends_interesse",
                                  incremento.assign(execucao_id=execucao_id, ficheiro_sha256=ficheiro.sha256))

            # ---- transformação, stg, quarentena (Q09, Q08) e facto
            resultado = transformar_interesse(incremento)
            c.execute(text("TRUNCATE stg.interesse_pesquisa"))
            loader.copiar(c, "stg.interesse_pesquisa", resultado.stg)
            n_q = 0
            for p in resultado.problemas:
                n_q += quarentena.enviar(c, execucao_id, p.regra, fonte.nome, fonte.facto, p.registos,
                                         p.colunas_chave, p.coluna_detalhe)
            sem_dim = loader.interesse_sem_dimensao(c)
            if not sem_dim.empty:
                n_q += quarentena.enviar(c, execucao_id, "Q08", fonte.nome, fonte.facto, sem_dim, ["termo"])
            n_facto = loader.carregar_facto(c, fonte.facto, execucao_id)

            # ---- qualidade das séries (só quando chegam semanas novas) + Q10
            n_q10 = _atualizar_qualidade_gt(c, execucao_id) if not incremento.empty else 0
            n_q += n_q10
            if apos_carga:
                apos_carga(c)

            # ---- watermark na MESMA transação
            novo_wm = incremento["semana"].max().to_pydatetime() if not incremento.empty else None
            controlo.atualizar_watermark(c, fonte.nome, novo_wm, execucao_id, ref)
    except BaseException as erro:
        controlo.registar_falha(dw, execucao_id, fonte.etapa, erro)
        raise
    else:                                   # depois do COMMIT: um erro aqui não marca 'falha' uma carga confirmada
        _log(f"{fonte.facto}: {n_facto:,d} linhas inseridas/alteradas, {n_q} deteções na quarentena (COMMIT)", t0)
        resumo = {"valores_ficheiro": len(ficheiro.longo), "copia_landing_nova": int(ficheiro.copia_nova),
                  "lidas": len(incremento), "raw": n_raw, "stg": len(resultado.stg), "facto": n_facto,
                  "quarentena": n_q, **{f"q_{k}": v for k, v in resultado.contagens().items()},
                  "q_Q10": n_q10, "q_Q08": len(sem_dim)}
        controlo.terminar_execucao(dw, execucao_id, "sucesso", linhas_lidas=len(incremento),
                                   linhas_carregadas=n_facto, linhas_quarentena=n_q, mensagem=str(resumo))
        return resumo
    finally:
        dw.dispose()


# ====================================================================== Reviews da Amazon (Fase 9)
FONTE_REVIEWS = SimpleNamespace(nome="mongo.reviews_amazon", etapa="fact_opiniao_atributo",
                                facto="dw.fact_opiniao_atributo")


def _contar_factos_reviews(c: Connection) -> int:
    return c.execute(text("SELECT count(*) FROM (SELECT 1 FROM dw.fact_opiniao_atributo LIMIT 1) x")).scalar_one()


def etapa_reviews(data_referencia: date, modo: str = "incremental", cfg: Config | None = None,
                  cfg_reviews: ConfigReviews | None = None, db=None, manifesto: Path = MANIFESTO_REVIEWS,
                  apos_carga: Callable[[Connection], None] | None = None) -> dict[str, int]:
    """Reviews da Amazon: MongoDB -> DW numa única transação (raw -> stg -> facto + quarentena + watermark).

    Precisa de dim_atributo (etapa dimensoes) e de uma carga no MongoDB feita a partir dos ficheiros do
    manifesto (python -m src.bootstrap.importar_reviews). Lê o MongoDB com o utilizador só de leitura.
    `db` e `manifesto` permitem aos testes usar uma base e ficheiros temporários; `apos_carga` simula uma falha
    depois do facto.
    """
    from pymongo.errors import PyMongoError

    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    cr = cfg_reviews or config_reviews()
    ref, fonte = data_referencia, FONTE_REVIEWS
    dw = criar_engine(cfg.dw)
    ligacao = None
    try:
        with dw.connect() as c:          # verificações prévias, só leitura: nada é escrito se falharem
            _verificar_modo(controlo.ler_estado_watermark(c, fonte.nome, bloquear=False),
                            _contar_factos_reviews(c), fonte, modo, ref)
            termos = [t for (t,) in c.execute(text(
                "SELECT termo_pesquisa FROM dw.dim_atributo WHERE termo_pesquisa IS NOT NULL "
                "AND NOT termo_ambiguo AND atributo_key > 0 ORDER BY 1"))]
        if not termos:
            raise CargaRecusada("dim_atributo ainda não tem termos: corra primeiro a etapa dimensoes.")
        if db is None:
            ligacao = cliente(cr, "leitura")
            db = ligacao[cr.base]
        try:
            carga = ext_rev.ultima_carga(db, manifesto)
        except ext_rev.CargaMongoInvalida as erro:
            raise CargaRecusada(str(erro)) from None
        except PyMongoError as erro:
            raise CargaRecusada(f"MongoDB inacessível ({cr.host}:{cr.porta}): {erro}") from None
        execucao_id = controlo.iniciar_execucao(dw, "etl", fonte.etapa, modo, ref, {
            "data_referencia": ref.isoformat(), "fonte": fonte.nome, "carga_mongo": str(carga["_id"]),
            "sha256": carga["sha256"]})
    except Exception:
        dw.dispose()
        if ligacao is not None:
            ligacao.close()
        raise
    try:
        with dw.begin() as c:
            c.execute(text("SELECT pg_advisory_xact_lock(hashtext(:f))"), {"f": "etl:" + fonte.nome})
            estado = controlo.ler_estado_watermark(c, fonte.nome)
            _verificar_modo(estado, _contar_factos_reviews(c), fonte, modo, ref)

            # ---- janela [início, fim): semanas terminadas na referência e posteriores ao watermark
            inicio, fim = ext_rev.janela(ref, estado.ultima_data_negocio if estado else None)
            vazia = inicio is not None and inicio >= fim          # nenhuma semana nova terminou

            # ---- por blocos de semanas (memória limitada): raw (projeção extraída), stg e quarentena (Q11–Q13)
            c.execute(text("TRUNCATE stg.opiniao_atributo"))
            n_reviews = n_raw = n_raw_produtos = n_stg = n_q = 0
            asins: set[str] = set()
            regras: Counter[str] = Counter()
            partes = ext_rev.blocos(inicio, fim)
            excluir = supressao.da_config(cfg).utilizadores
            for b_inicio, b_fim in partes:
                reviews = ext_rev.extrair_reviews(db, b_inicio, b_fim, excluir)
                produtos = ext_rev.extrair_produtos(db, b_inicio, b_fim, excluir)
                n_reviews += len(reviews)
                asins.update(produtos["parent_asin"])
                n_raw += loader.copiar(c, "raw.reviews_amazon", ext_rev.reviews_para_raw(reviews, execucao_id))
                c.execute(text("TRUNCATE stg.produtos_amazon"))
                loader.copiar(c, "stg.produtos_amazon", ext_rev.produtos_para_raw(produtos, execucao_id))
                n_raw_produtos += c.execute(text("""
                    INSERT INTO raw.produtos_amazon (parent_asin, conteudo_sha256, execucao_id, tem_metadados, titulo,
                                                     categorias, caracteristicas, detalhes)
                    SELECT parent_asin, conteudo_sha256, execucao_id, tem_metadados, titulo, categorias,
                           caracteristicas, detalhes
                    FROM stg.produtos_amazon ON CONFLICT DO NOTHING""")).rowcount
                resultado = transformar_reviews(reviews, produtos, termos)
                n_stg += loader.copiar(c, "stg.opiniao_atributo", resultado.stg)
                for p in resultado.problemas:
                    n_q += quarentena.enviar(c, execucao_id, p.regra, fonte.nome, fonte.facto, p.registos,
                                             p.colunas_chave, p.coluna_detalhe)
                regras.update(resultado.contagens())
                del reviews, produtos, resultado          # liberta o bloco antes de extrair o seguinte
            _log(f"{fonte.nome}: {n_reviews:,d} reviews e {len(asins):,d} produtos extraídos do MongoDB em "
                 f"{len(partes)} blocos (semanas de {inicio or 'início'} a {fim - timedelta(days=7)}; "
                 f"referência {ref})", t0)

            # ---- Q08 e facto
            sem_dim = loader.opiniao_sem_dimensao(c)
            if not sem_dim.empty:
                n_q += quarentena.enviar(c, execucao_id, "Q08", fonte.nome, fonte.facto, sem_dim, ["termo"])
            n_facto = loader.carregar_facto(c, fonte.facto, execucao_id)
            if apos_carga:
                apos_carga(c)

            # ---- watermark na MESMA transação: última semana terminada processada
            novo_wm = None if vazia else datetime.combine(fim - timedelta(days=7), datetime.min.time())
            controlo.atualizar_watermark(c, fonte.nome, novo_wm, execucao_id, ref)
    except BaseException as erro:
        controlo.registar_falha(dw, execucao_id, fonte.etapa, erro)
        raise
    else:                                   # depois do COMMIT: um erro aqui não marca 'falha' uma carga confirmada
        _log(f"{fonte.facto}: {n_facto:,d} linhas inseridas/alteradas, {n_q} deteções na quarentena (COMMIT)", t0)
        resumo = {"reviews": n_reviews, "produtos": len(asins), "raw": n_raw, "raw_produtos_novos": n_raw_produtos,
                  "stg": n_stg, "facto": n_facto, "quarentena": n_q,
                  **{f"q_{k}": v for k, v in sorted(regras.items())}, "q_Q08": len(sem_dim)}
        controlo.terminar_execucao(dw, execucao_id, "sucesso", linhas_lidas=n_reviews,
                                   linhas_carregadas=n_facto, linhas_quarentena=n_q, mensagem=str(resumo))
        return resumo
    finally:
        dw.dispose()
        if ligacao is not None:
            ligacao.close()


ETAPAS = {"dimensoes": etapa_dimensoes, "factos_internos": etapa_factos_internos,
          "google_trends": etapa_google_trends, "reviews": etapa_reviews}
COM_MODO = ("factos_internos", "google_trends", "reviews")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ETL do projeto ZAZA (dados do Visuelle 2.0).")
    parser.add_argument("--etapa", choices=sorted(ETAPAS), required=True)
    parser.add_argument("--data-referencia", type=date.fromisoformat, default=DATA_REFERENCIA_PADRAO,
                        help="data de referência simulada (AAAA-MM-DD), por omissão 2020-02-24")
    parser.add_argument("--modo", choices=MODOS, default=None,
                        help="factos_internos, google_trends e reviews: 'inicial' (primeira carga) ou 'incremental' (seguintes)")
    args = parser.parse_args(argv)
    if args.etapa in COM_MODO:
        if args.modo is None:
            parser.error(f"--modo inicial|incremental é obrigatório na etapa {args.etapa}")
        try:
            resumo = ETAPAS[args.etapa](args.data_referencia, args.modo)
        except (CargaRecusada, gt.FicheiroAlterado) as erro:
            print(f"CARGA RECUSADA: {erro}")
            return 2
    else:
        if args.modo is not None:
            parser.error("--modo só se aplica às etapas factos_internos, google_trends e reviews")
        try:
            resumo = etapa_dimensoes(args.data_referencia)
        except CargaRecusada as erro:
            print(f"CARGA RECUSADA: {erro}")
            return 2
    print("\nResumo:")
    for nome, n in resumo.items():
        print(f"  {nome:40s} {n:>10,d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
