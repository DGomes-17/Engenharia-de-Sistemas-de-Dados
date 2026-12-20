"""Fase 10 — velocidade emulada em micro-lotes (decisão D-02, ADR-0005).

Numa base de demonstração SEPARADA (por omissão `visuelle_dw_demo`, no servidor do DW), avança a data de
referência uma semana de cada vez. Em cada micro-lote corre o ETL incremental que já existe (dimensões, talões,
reposições, relatório de vendas e Google Trends) e a análise pedida, e mostra:
  * os watermarks antes e depois;
  * por passo, as linhas lidas, carregadas e em quarentena e a duração (lidas de ctl.execucao);
  * os alertas novos (produtos com alerta do M2 e alertas por atributo da última semana).

Não é streaming nem CDC: é a carga incremental por data de referência, repetida em lotes curtos, para medir a
latência de um lote e mostrar o sistema a atualizar-se. O DW principal nunca é tocado: o script recusa o nome
da base do .env e o da origem. As reviews (MongoDB) ficam de fora: a análise não precisa delas.

Uso (a partir da raiz do projeto):
    python -m src.main_microlotes --preparar --inicio 2019-10-07     # cria e carrega a base (~30 min)
    python -m src.main_microlotes --semanas 1                        # um micro-lote (ETL + tendências)
    python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao   # + deteção precoce (mais lento)
    python -m src.main_microlotes --estado                           # watermarks e últimas execuções
    python -m src.main_microlotes --preparar --inicio 2019-10-07 --recriar   # apaga SÓ a base de demonstração
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
import time
from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.config import Config, carregar_config
from src.utils.bd import criar_engine

BASE_DEMO = "visuelle_dw_demo"
PREFIXOS_DEMO = ("visuelle_dw_demo", "visuelle_dw_teste")     # as únicas bases que --preparar --recriar pode apagar
INICIO_MINIMO = date(2019, 2, 4)          # antes de meados de jan/2019 a deteção e a previsão não têm cortes de 2019
REFERENCIA_MAXIMA = date(2020, 2, 24)     # fim do período de análise (como em main_etl e main_analise)
ETAPAS_ANALISE = ("tendencias", "deteccao", "sensibilidade", "previsao")     # ordem de src.main_analise.ETAPAS
ANALISE_LOTE = ("tendencias",)            # a deteção demora minutos por lote: pede-se à parte (--analise)
MODELO_ALERTA = "P_M2_TALOES"
FONTE_REFERENCIA = "origem.compra_cliente"


class MicroloteRecusado(RuntimeError):
    """O pedido não é compatível com a base de demonstração (nada foi alterado)."""


# ====================================================================== regras (funções puras)
def config_demo(cfg: Config, nome: str = BASE_DEMO) -> Config:
    """Configuração igual à do .env, mas com o DW na base de demonstração.

    Só aceita nomes de bases de demonstração ou de teste (`visuelle_dw_demo*`, `visuelle_dw_teste*`), porque a
    preparação com --recriar apaga a base: o DW, a origem, a base do Metabase (no mesmo servidor) e as bases do
    sistema ficam sempre de fora (achado ML-01)."""
    if nome in (cfg.dw.nome, cfg.origem.nome):
        raise MicroloteRecusado(f"'{nome}' é a base principal (DW ou origem do .env): os micro-lotes só correm "
                                "numa base de demonstração separada.")
    if not nome.startswith(PREFIXOS_DEMO):
        raise MicroloteRecusado(f"'{nome}' não é uma base de demonstração: o nome tem de começar por "
                                f"{' ou '.join(PREFIXOS_DEMO)}.")
    return dataclasses.replace(cfg, dw=dataclasses.replace(cfg.dw, nome=nome))


def validar_referencia(ref: date) -> date:
    if ref.isoweekday() != 1:
        raise MicroloteRecusado(f"{ref} não é uma segunda-feira: cada micro-lote é uma semana ISO completa.")
    if not INICIO_MINIMO <= ref <= REFERENCIA_MAXIMA:
        raise MicroloteRecusado(f"{ref} fora do intervalo da demonstração ({INICIO_MINIMO} a {REFERENCIA_MAXIMA}).")
    return ref


def calendario(atual: date, semanas: int) -> list[date]:
    """Datas de referência dos próximos `semanas` micro-lotes, a partir da referência atual da base."""
    if semanas < 1:
        raise MicroloteRecusado("--semanas tem de ser pelo menos 1.")
    return [validar_referencia(atual + timedelta(weeks=i)) for i in range(1, semanas + 1)]


def etapas_analise(pedido: str) -> tuple[str, ...]:
    """'tendencias,deteccao' | 'todas' | 'nenhuma' -> etapas na ordem de src.main_analise."""
    pedido = pedido.strip().lower()
    if pedido == "nenhuma":
        return ()
    if pedido == "todas":
        return ETAPAS_ANALISE
    pedidas = {p.strip() for p in pedido.split(",") if p.strip()}
    desconhecidas = pedidas - set(ETAPAS_ANALISE)
    if desconhecidas or not pedidas:
        raise MicroloteRecusado(f"Etapas de análise desconhecidas: {sorted(desconhecidas) or pedido!r}.")
    if "previsao" in pedidas and "tendencias" not in pedidas:
        raise MicroloteRecusado("A previsão lê as tendências à mesma data: peça também 'tendencias'.")
    return tuple(e for e in ETAPAS_ANALISE if e in pedidas)


# ====================================================================== leitura do estado da base
def _admin(cfg_principal: Config) -> Engine:
    return criar_engine(cfg_principal.dw, isolation_level="AUTOCOMMIT")


def base_existe(cfg_principal: Config, nome: str) -> bool:
    admin = _admin(cfg_principal)
    try:
        with admin.connect() as c:
            return c.execute(text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": nome}).first() is not None
    finally:
        admin.dispose()


def referencia_atual(engine: Engine) -> date | None:
    with engine.connect() as c:
        return c.execute(text("SELECT data_referencia FROM ctl.watermark WHERE fonte = :f"),
                         {"f": FONTE_REFERENCIA}).scalar_one_or_none()


def watermarks(engine: Engine) -> dict[str, tuple]:
    with engine.connect() as c:
        return {r[0]: (r[1], r[2]) for r in c.execute(text(
            "SELECT fonte, ultima_data_negocio, data_referencia FROM ctl.watermark ORDER BY fonte"))}


def _ultimo_id(engine: Engine) -> int:
    with engine.connect() as c:
        return c.execute(text("SELECT coalesce(max(execucao_id), 0) FROM ctl.execucao")).scalar_one()


def execucoes_desde(engine: Engine, execucao_id: int) -> list[dict]:
    with engine.connect() as c:
        return [dict(r._mapping) for r in c.execute(text("""
            SELECT execucao_id, processo, etapa, estado, linhas_lidas, linhas_carregadas, linhas_quarentena,
                   round(extract(epoch FROM fim - inicio)::numeric, 1) AS duracao_s
            FROM ctl.execucao WHERE execucao_id > :i ORDER BY execucao_id"""), {"i": execucao_id})]


def alertas(engine: Engine, ref: date) -> dict:
    """Produtos avaliados pela primeira vez neste lote (origem = dia 14 em ]ref - 7, ref], porque a deteção
    avalia os produtos com origem <= ref) e os seus alertas do M2; alertas por atributo na última semana com
    tendência calculada."""
    with engine.connect() as c:
        produtos = c.execute(text("""
            SELECT count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte'), count(*)
            FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_data d ON d.data_key = f.data_origem_key
            WHERE m.codigo = :m AND f.produto_key > 0 AND d.data > :ini AND d.data <= :ref"""),
            {"m": MODELO_ALERTA, "ini": ref - timedelta(days=7), "ref": ref}).one()
        semana = c.execute(text("""SELECT max(d.data) FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key)""")).scalar_one()
        atributos = [] if semana is None else [tuple(r) for r in c.execute(text("""
            SELECT a.tipo, a.valor, t.alerta FROM dw.fact_tendencia_atributo t
            JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
            WHERE d.data = :s AND t.alerta IN ('subida_anomala', 'queda_anomala') ORDER BY a.tipo, a.valor"""), {"s": semana})]
    return {"produtos_em_alerta": produtos[0], "produtos_avaliados": produtos[1], "semana_tendencias": semana,
            "alertas_atributo": atributos}


# ====================================================================== preparação e micro-lotes
@dataclass
class Lote:
    referencia: date
    duracao_s: float
    antes: dict
    depois: dict
    passos: list[dict]
    alertas: dict
    etapas: tuple[str, ...] = ()


def _etl_e_analise(ref: date, modo: str, etapas: tuple[str, ...], cfg: Config) -> None:
    from src.main_analise import executar as executar_analise
    from src.main_etl import etapa_factos_internos, etapa_google_trends

    etapa_factos_internos(ref, modo, cfg)        # inclui as dimensões à mesma data de referência
    etapa_google_trends(ref, modo, cfg)
    for etapa in etapas:
        executar_analise(etapa, ref, cfg)


def preparar(cfg_principal: Config, cfg: Config, inicio: date, recriar: bool = False,
             etapas: tuple[str, ...] = ETAPAS_ANALISE) -> Lote:
    """Cria a base de demonstração, aplica o esquema, dá a leitura ao Metabase e faz a carga inicial."""
    from src.bootstrap.configurar_metabase import configurar
    from src.bootstrap.criar_dw import criar
    from src.metabase import config_metabase

    validar_referencia(inicio)
    config_demo(cfg_principal, cfg.dw.nome)               # recusa a base principal, mesmo com cfg montado à mão
    existe = base_existe(cfg_principal, cfg.dw.nome)
    if existe and not recriar:
        raise MicroloteRecusado(f"A base '{cfg.dw.nome}' já existe. Avance com --semanas, ou use --recriar para "
                                "a apagar e começar de novo.")
    admin = _admin(cfg_principal)
    try:
        with admin.connect() as c:
            if existe:
                c.execute(text(f'DROP DATABASE "{cfg.dw.nome}" WITH (FORCE)'))
            c.execute(text(f'CREATE DATABASE "{cfg.dw.nome}"'))
    finally:
        admin.dispose()
    criar(cfg)
    configurar(config_metabase(cfg))
    t0 = time.perf_counter()
    _etl_e_analise(inicio, "inicial", etapas, cfg)
    engine = criar_engine(cfg.dw)
    try:
        return Lote(inicio, round(time.perf_counter() - t0, 1), {}, watermarks(engine), execucoes_desde(engine, 0),
                    alertas(engine, inicio), etapas)
    finally:
        engine.dispose()


def executar_lote(cfg: Config, ref: date, etapas: tuple[str, ...] = ANALISE_LOTE) -> Lote:
    """Um micro-lote: ETL incremental + análise à data de referência `ref` (uma semana depois da anterior)."""
    validar_referencia(ref)
    engine = criar_engine(cfg.dw)
    try:
        antes, id0 = watermarks(engine), _ultimo_id(engine)
    finally:
        engine.dispose()
    t0 = time.perf_counter()
    _etl_e_analise(ref, "incremental", etapas, cfg)
    duracao = round(time.perf_counter() - t0, 1)
    engine = criar_engine(cfg.dw)
    try:
        return Lote(ref, duracao, antes, watermarks(engine), execucoes_desde(engine, id0), alertas(engine, ref), etapas)
    finally:
        engine.dispose()


def avancar(cfg: Config, semanas: int, etapas: tuple[str, ...] = ANALISE_LOTE) -> list[Lote]:
    engine = criar_engine(cfg.dw)
    try:
        atual = referencia_atual(engine)
    finally:
        engine.dispose()
    if atual is None:
        raise MicroloteRecusado(f"A base '{cfg.dw.nome}' ainda não tem carga inicial: corra primeiro --preparar.")
    from src.bootstrap.criar_dw import atualizar
    aplicados = atualizar(cfg)            # o esquema da demonstração acompanha o do DW principal (ficheiros novos)
    if aplicados:
        print(f"Esquema da base '{cfg.dw.nome}' atualizado: {', '.join(aplicados)}")
    lotes = []
    for ref in calendario(atual, semanas):
        lote = executar_lote(cfg, ref, etapas)
        imprimir_lote(lote)
        lotes.append(lote)
    return lotes


# ====================================================================== apresentação
def _wm(valor) -> str:
    return "—" if valor is None else str(valor[0])[:10]


def imprimir_passos(passos: list[dict]) -> None:
    print(f"\n{'Passo':38s} {'estado':8s} {'lidas':>10s} {'carregadas':>11s} {'quarentena':>11s} {'duração':>9s}")
    for p in passos:
        print(f"{p['processo'] + '.' + p['etapa']:38s} {p['estado']:8s} {p['linhas_lidas'] or 0:>10,d} "
              f"{p['linhas_carregadas'] or 0:>11,d} {p['linhas_quarentena'] or 0:>11,d} {float(p['duracao_s'] or 0):>8.1f}s")


def imprimir_lote(lote: Lote) -> None:
    semana = lote.referencia - timedelta(days=7)
    print(f"\n=== Micro-lote: semana de {semana} a {lote.referencia - timedelta(days=1)} "
          f"(data de referência {lote.referencia}) — {lote.duracao_s:.1f} s ===")
    print(f"{'Fonte':38s} {'watermark antes':>16s} {'watermark depois':>17s}")
    for fonte in sorted(set(lote.antes) | set(lote.depois)):
        print(f"{fonte:38s} {_wm(lote.antes.get(fonte)):>16s} {_wm(lote.depois.get(fonte)):>17s}")
    imprimir_passos(lote.passos)
    a = lote.alertas
    if "deteccao" in lote.etapas:
        print(f"\nDeteção precoce: {a['produtos_avaliados']} produtos chegaram ao dia 14 nesta semana; "
              f"{a['produtos_em_alerta']} com alerta do {MODELO_ALERTA}")
    else:
        print("\nDeteção precoce: não corrida neste lote (pedir com --analise tendencias,deteccao)")
    if "tendencias" in lote.etapas:
        lista = ", ".join(f"{t} {v} ({'subida' if al == 'subida_anomala' else 'queda'})" for t, v, al in a["alertas_atributo"])
        print(f"Alertas por atributo na semana de {a['semana_tendencias']}: {lista or 'nenhum'}")


def imprimir_estado(engine: Engine, nome: str) -> None:
    print(f"Base de demonstração '{nome}': data de referência atual {referencia_atual(engine)}")
    for fonte, (wm, ref) in watermarks(engine).items():
        print(f"  {fonte:38s} watermark {str(wm)[:10]}  referência {ref}")
    print("Últimas execuções:")
    for p in execucoes_desde(engine, max(_ultimo_id(engine) - 12, 0)):
        print(f"  {p['execucao_id']:5d} {p['processo'] + '.' + p['etapa']:38s} {p['estado']:8s} {float(p['duracao_s'] or 0):7.1f}s")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Velocidade emulada em micro-lotes semanais numa base de demonstração (D-02).")
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--preparar", action="store_true", help="cria a base de demonstração e faz a carga inicial")
    modo.add_argument("--semanas", type=int, help="número de micro-lotes (semanas) a avançar")
    modo.add_argument("--estado", action="store_true", help="mostra os watermarks e as últimas execuções")
    parser.add_argument("--inicio", type=date.fromisoformat, help="data de referência da carga inicial (segunda-feira)")
    parser.add_argument("--analise", default=None,
                        help="etapas de análise: 'tendencias' (omissão dos lotes), lista separada por vírgulas "
                             "(ex.: 'tendencias,deteccao'), 'todas' (omissão da preparação) ou 'nenhuma'")
    parser.add_argument("--recriar", action="store_true", help="com --preparar: apaga SÓ a base de demonstração")
    parser.add_argument("--base", default=BASE_DEMO, help=f"nome da base de demonstração (omissão: {BASE_DEMO})")
    args = parser.parse_args(argv)
    from src.main_analise import AnaliseRecusada
    from src.main_etl import CargaRecusada
    try:
        cfg_principal = carregar_config()
        cfg = config_demo(cfg_principal, args.base)
        if args.recriar and not args.preparar:
            raise MicroloteRecusado("--recriar só se usa com --preparar.")
        if args.preparar:
            if args.inicio is None:
                raise MicroloteRecusado("--preparar precisa de --inicio (uma segunda-feira, ex.: 2019-10-07).")
            etapas = etapas_analise(args.analise or "todas")
            lote = preparar(cfg_principal, cfg, args.inicio, args.recriar, etapas)
            imprimir_passos(lote.passos)
            print(f"\nBase '{cfg.dw.nome}' preparada à data de referência {lote.referencia} em {lote.duracao_s:.0f} s.")
            for fonte, (wm, ref) in lote.depois.items():
                print(f"  {fonte:38s} watermark {str(wm)[:10]}  referência {ref}")
        elif args.estado:
            engine = criar_engine(cfg.dw)
            try:
                imprimir_estado(engine, cfg.dw.nome)
            finally:
                engine.dispose()
        else:
            lotes = avancar(cfg, args.semanas, etapas_analise(args.analise or ",".join(ANALISE_LOTE)))
            media = sum(l.duracao_s for l in lotes) / len(lotes)
            print(f"\n{len(lotes)} micro-lote(s); duração média {media:.1f} s por semana de negócio.")
    except MicroloteRecusado as erro:
        print(f"MICRO-LOTE RECUSADO: {erro}")
        return 2
    except (CargaRecusada, AnaliseRecusada) as erro:        # nada foi alterado nessa etapa
        print(f"RECUSADO: {erro}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
