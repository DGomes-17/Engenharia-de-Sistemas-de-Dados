"""P-19 (E26): funções puras do script de escala, com dados SINTÉTICOS e sem bases.

O script está em docs/auditoria/escala-2026-12-18/p19_escala.py (o registo põe lá o script e as evidências) e carrega-se
pelo caminho. Verifica as datas registadas, as guardas dos nomes das bases, a leitura do `docker stats`, a leitura da
saída dos micro-lotes, as razões e a classificação do lote de pico (limiares 1,5 e 1,25 · r_linhas), a regressão e os
limiares de R² e de *b* > *c*, a extrapolação, a formatação e o texto a publicar
(docs/auditoria/2026-12-14-excelencia/resultados_escala.md, decisões 10 a 14 e 18).
"""
from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta

import pytest

from src.config import RAIZ_PROJETO

pytestmark = pytest.mark.unitario

_CAMINHO = RAIZ_PROJETO / "docs" / "auditoria" / "escala-2026-12-18" / "p19_escala.py"
_spec = importlib.util.spec_from_file_location("p19_escala", _CAMINHO)
p19 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = p19
_spec.loader.exec_module(p19)


# ============================================================================ datas do registo
def test_datas_registadas():
    assert p19.LOTES == tuple(date(2019, 11, 4) + timedelta(weeks=i) for i in range(5))
    assert p19.LOTE_PICO == date(2019, 12, 2) == p19.LOTES[-1]
    assert p19.CARGAS == (date(2018, 1, 1), date(2018, 7, 2), date(2019, 1, 7), date(2019, 10, 7), date(2020, 2, 24))
    assert p19.CARGA_INCREMENTOS == date(2019, 1, 7)
    assert all(d.isoweekday() == 1 for d in p19.LOTES + p19.CARGAS + p19.INCREMENTOS)


def test_incrementos_do_registo():
    inc = p19.INCREMENTOS
    assert len(inc) == 15
    assert inc[0] == date(2019, 2, 4) and inc[-1] == date(2020, 2, 24)
    passos = [(b - a).days for a, b in zip((p19.CARGA_INCREMENTOS,) + inc[:-1], inc)]
    assert passos == [28] * 14 + [21]
    assert date(2019, 12, 9) in inc and date(2020, 1, 6) in inc and date(2020, 2, 3) in inc


# ============================================================================ guardas das bases
@pytest.mark.parametrize("nome", ["visuelle_dw_teste_pico", "visuelle_dw_teste_carga"])
def test_nomes_registados_aceites(nome):
    assert p19.verificar_nome_teste(nome) == nome


@pytest.mark.parametrize("nome", ["visuelle_dw", "visuelle_dw_demo", "visuelle_dw_demo_inst", "visuelle_origem",
                                  "metabase_app", "postgres", "visuelle_dw_teste", "visuelle_dw_teste_microlotes",
                                  "visuelle_dw_antes", "", "visuelle_dw_teste_pico; DROP DATABASE visuelle_dw"])
def test_outros_nomes_recusados(nome):
    with pytest.raises(p19.BaseRecusada):
        p19.verificar_nome_teste(nome)


def test_confirmar_base_atual():
    p19.confirmar_base("visuelle_dw_teste_carga", "visuelle_dw_teste_carga")
    with pytest.raises(p19.BaseRecusada):
        p19.confirmar_base("visuelle_dw_teste_carga", "visuelle_dw")
    with pytest.raises(p19.BaseRecusada):
        p19.confirmar_base("visuelle_dw", "visuelle_dw")


def test_sql_criar_e_apagar():
    assert p19.sql_criar("visuelle_dw_teste_pico") == (
        'CREATE DATABASE "visuelle_dw_teste_pico" TEMPLATE "visuelle_dw_demo_inst" STRATEGY FILE_COPY')
    assert p19.sql_criar("visuelle_dw_teste_carga") == 'CREATE DATABASE "visuelle_dw_teste_carga"'
    assert p19.sql_apagar("visuelle_dw_teste_carga") == 'DROP DATABASE "visuelle_dw_teste_carga" WITH (FORCE)'
    for nome in ("visuelle_dw", "visuelle_dw_demo", "visuelle_dw_demo_inst"):
        with pytest.raises(p19.BaseRecusada):
            p19.sql_apagar(nome)
        with pytest.raises(p19.BaseRecusada):
            p19.sql_criar(nome)


# ============================================================================ docker stats
@pytest.mark.parametrize("texto, esperado", [
    ("62.7MiB / 15.42GiB", 62.7), ("1.5GiB / 15.42GiB", 1536.0), ("512KiB / 1GiB", 0.5), ("0B / 0B", 0.0),
    ("2048B / 1GiB", 2048 / 2 ** 20), ("1MB / 1GB", 1e6 / 2 ** 20), ("1.5kB / 1GB", 1500 / 2 ** 20)])
def test_memoria_docker(texto, esperado):
    assert p19.mem_mib(texto) == pytest.approx(esperado)


@pytest.mark.parametrize("texto", ["--", "", None, "-- / --"])
def test_memoria_docker_sem_valor(texto):
    assert p19.mem_mib(texto) is None


def test_cpu_docker():
    assert p19.cpu_pct("12.34%") == pytest.approx(12.34)
    assert p19.cpu_pct("153.07%") == pytest.approx(153.07)
    assert p19.cpu_pct("--") is None and p19.cpu_pct(None) is None


def test_resumo_docker():
    amostras = [{"contentor": "dw", "t": 10.0, "mem_mib": 100.0, "cpu_pct": 5.0},
                {"contentor": "origem", "t": 10.1, "mem_mib": 50.0, "cpu_pct": 1.0},
                {"contentor": "dw", "t": 12.0, "mem_mib": 300.0, "cpu_pct": 80.0},
                {"contentor": "dw", "t": 15.0, "mem_mib": 200.0, "cpu_pct": None},
                {"contentor": "origem", "t": 12.2, "mem_mib": 70.0, "cpu_pct": 3.0}]
    r = p19.resumo_docker(amostras)
    assert r["dw"] == {"n": 3, "int_med_s": pytest.approx(2.5), "int_max_s": pytest.approx(3.0),
                       "mem_max_mib": 300.0, "mem_med_mib": 200.0, "cpu_max": 80.0, "cpu_med": pytest.approx(42.5)}
    assert r["origem"]["n"] == 2 and r["origem"]["int_med_s"] == pytest.approx(2.1)
    um = p19.resumo_docker([{"contentor": "dw", "t": 1.0, "mem_mib": 9.0, "cpu_pct": 2.0}])["dw"]
    assert um["n"] == 1 and um["int_med_s"] is None and um["mem_max_mib"] == 9.0
    assert p19.resumo_docker([]) == {}


# ============================================================================ processo filho e saída dos módulos
@pytest.mark.parametrize("code, esperado", [(None, 0), (0, 0), (2, 2), ("erro", 1), (True, 1)])
def test_codigo_saida(code, esperado):
    assert p19.codigo_saida(code) == esperado


SAIDA_LOTE = """Esquema da base 'visuelle_dw_teste_pico' atualizado: 19_x.sql

=== Micro-lote: semana de 2019-11-25 a 2019-12-01 (data de referência 2019-12-02) — 61.3 s ===
Fonte                                   watermark antes  watermark depois

Deteção precoce: 83 produtos chegaram ao dia 14 nesta semana; 17 com alerta do P_M2_TALOES
Alertas por atributo na semana de 2019-11-25: nenhum

1 micro-lote(s); duração média 61.3 s por semana de negócio.
"""


def test_leitura_da_saida_do_lote():
    assert p19.duracao_lote(SAIDA_LOTE) == pytest.approx(61.3)
    assert p19.produtos_dia14(SAIDA_LOTE) == (83, 17)
    assert p19.esquema_atualizado(SAIDA_LOTE) == "19_x.sql"
    sem = "=== Micro-lote: semana de 2019-10-28 a 2019-11-03 (data de referência 2019-11-04) — 1234.5 s ===\n" \
          "Deteção precoce: não corrida neste lote (pedir com --analise tendencias,deteccao)\n"
    assert p19.duracao_lote(sem) == pytest.approx(1234.5)
    assert p19.produtos_dia14(sem) is None and p19.esquema_atualizado(sem) is None
    assert p19.duracao_lote("nada") is None


def test_referencia_do_estado():
    texto = "Base de demonstração 'visuelle_dw_demo': data de referência atual 2019-10-28\n  origem..."
    assert p19.referencia_estado(texto) == date(2019, 10, 28)
    assert p19.referencia_estado("Base: data de referência atual None") is None


# ============================================================================ regras de leitura
def test_razao_pela_mediana_dos_anteriores():
    assert p19.razao([10.0, 30.0, 20.0, 100.0], 50.0) == pytest.approx(2.0)    # mediana 25 (a média seria 40)
    assert p19.razao([22_000, 23_000, 24_000, 25_000], 49_475) == pytest.approx(49_475 / 23_500)


@pytest.mark.parametrize("r_linhas, r_tempo, rotulo, h1", [
    (2.1, 1.5, "dominado por custos fixos", "refutada"),                  # limite: 1,5 ainda é custo fixo
    (2.1, 1.0, "dominado por custos fixos", "refutada"),
    (2.1, 1.5001, "aproximadamente proporcional", "confirmada"),
    (2.0, 2.5, "aproximadamente proporcional", "confirmada"),             # limite: 1,25 · 2,0 ainda é proporcional
    (2.0, 2.5001, "mais do que proporcional", "refutada no sentido oposto"),
    (1.1, 1.6, "mais do que proporcional", "refutada no sentido oposto"),  # 1,6 > 1,25 · 1,1 = 1,375
])
def test_classificar_lote(r_linhas, r_tempo, rotulo, h1):
    assert p19.classificar_lote(r_linhas, r_tempo) == (rotulo, h1)


def test_regressao_exata_e_com_ruido():
    a, b, r2 = p19.regressao([1, 2, 3, 4, 5], [12, 14, 16, 18, 20])
    assert (a, b, r2) == (pytest.approx(10.0), pytest.approx(2.0), pytest.approx(1.0))
    a, b, r2 = p19.regressao([1, 2, 3, 4], [1, 3, 2, 4])
    assert b == pytest.approx(0.8) and a == pytest.approx(0.5) and r2 == pytest.approx(0.64)
    _, b, r2 = p19.regressao([1, 2, 3], [5, 5, 5])
    assert b == pytest.approx(0.0) and r2 == pytest.approx(1.0)        # SQ_tot = 0: ajuste perfeito, por convenção


@pytest.mark.parametrize("r2, rotulo, h2", [(0.95, "linear no intervalo medido", "confirmada"),
                                            (0.99, "linear no intervalo medido", "confirmada"),
                                            (0.9499, "não linear no intervalo medido", "refutada")])
def test_classificar_memoria(r2, rotulo, h2):
    assert p19.classificar_memoria(r2) == (rotulo, h2)


def test_extrapolar():
    assert p19.extrapolar(200.0, 0.001, 8192) == pytest.approx(7_992_000)      # MB por linha
    assert p19.extrapolar(200.0, 0.0, 8192) is None
    assert p19.extrapolar(200.0, -0.5, 8192) is None


@pytest.mark.parametrize("b, c, h3", [(0.05, 0.03, "confirmada"), (0.03, 0.03, "refutada"), (0.01, 0.03, "refutada")])
def test_classificar_incremental(b, c, h3):
    assert p19.classificar_incremental(b, c)[1] == h3


# ============================================================================ leitura sobre registos sintéticos
def _registo(parte, ref, etapa, passos, pico_b=0, lote_s=None, relogio=10.0, produtos=None, codigo=0):
    return {"parte": parte, "referencia": ref.isoformat(), "etapa": etapa, "codigo": codigo, "relogio_s": relogio,
            "pico_ws_b": pico_b, "duracao_lote_s": lote_s, "produtos_dia14": produtos,
            "passos": [{"processo": pr, "etapa": et, "estado": "sucesso", "linhas_lidas": li, "duracao_s": du}
                       for pr, et, li, du in passos]}


def _sintetico():
    regs = []
    for parte in ("i", "i-b"):
        for k, ref in enumerate(p19.LOTES):
            pico = ref == p19.LOTE_PICO
            lidas = 49_475 if pico else 22_000 + 1_000 * k
            passos = [("etl", "dimensoes", 5_706, 3.0), ("etl", "fact_compra", lidas, 8.0 if pico else 3.0 + 0.5 * k),
                      ("etl", "fact_reposicao", 10_000, 3.0), ("analise", "tendencias", None, 24.0)]
            if parte == "i-b" and pico:
                passos.append(("analise", "deteccao", None, 200.0))
            regs.append(_registo(parte, ref, "lote", passos, lote_s=(100.0 if pico else 50.0 + k),
                                 produtos=(80, 15) if parte == "i-b" and pico else None))
    linhas = (742_151, 1_189_881, 1_705_943, 2_617_730, 3_150_685)
    for ref, n in zip(p19.CARGAS, linhas):
        regs.append(_registo("ii", ref, "factos_internos", [("etl", "fact_compra", n, n / 30_000)],
                             pico_b=int((300 + 0.9 * n / 1000) * 2 ** 20)))
    for k, ref in enumerate(p19.INCREMENTOS):
        n = 90_000 + 1_000 * k
        regs.append(_registo("iii", ref, "factos_internos", [("etl", "fact_compra", n, 2.0 + 0.05 * n / 1000)]))
    return regs


def test_leitura_sintetica():
    r = p19.leitura(_sintetico())
    lote = r["lote_i"]
    # anteriores: 22 000..25 000 (mediana 23 500) e 3,0..4,5 s (mediana 3,75)
    assert lote["r_linhas"] == pytest.approx(49_475 / 23_500)
    assert lote["r_tempo"] == pytest.approx(8.0 / 3.75)
    assert (lote["rotulo"], lote["h1"]) == ("aproximadamente proporcional", "confirmada")
    assert lote["r_tempo_lote"] == pytest.approx(100.0 / 51.5)
    assert lote["r_linhas_etl"] == pytest.approx((5_706 + 49_475 + 10_000) / (5_706 + 23_500 + 10_000))
    ib = r["lote_ib"]
    assert ib["r_tempo_deteccao"] == pytest.approx(200.0 / 177.8) and ib["produtos_dia14"] == (80, 15)
    assert "rotulo" not in ib
    m = r["memoria"]
    assert m["r2"] == pytest.approx(1.0) and m["h2"] == "confirmada"
    assert m["mb_por_milhao"] == pytest.approx(900.0, rel=1e-6)
    assert m["volume_mb"][8192] == pytest.approx((8192 - 300) / 0.0009, rel=1e-6)
    inc = r["incremental"]
    assert inc["b_s_por_mil"] == pytest.approx(0.05) and inc["a_s"] == pytest.approx(2.0)
    assert inc["c_s_por_mil"] == pytest.approx(1000 / 30_000)
    assert inc["h3"] == "confirmada"            # 0,05 > 0,0333
    assert len(inc["pontos"]) == 15


def test_leitura_exclui_partes_com_verificacao_falhada():
    r = p19.leitura(_sintetico(), excluir={"i", "iii"})
    assert r["lote_i"] is None and r["incremental"] is None and r["memoria"] is not None


# ============================================================================ formatação e texto
def test_formatacao_portuguesa():
    assert p19.fmt_dec(1234.56, 1) == "1 234,6"
    assert p19.fmt_dec(0.0286, 3) == "0,029"
    assert p19.fmt_int(3_150_684) == "3 150 684"
    assert p19.fmt_int(-1500) == "-1 500"


def _resultado(h1="confirmada", h2="confirmada", h3="confirmada"):
    rot1 = {"confirmada": "aproximadamente proporcional", "refutada": "dominado por custos fixos",
            "refutada no sentido oposto": "mais do que proporcional"}[h1]
    return {"data": "2026-12-18", "maquina": "portátil (Intel Core i7-1065G7, 31,6 GB de RAM, Windows 11, Docker Desktop 4.73.1)",
            "lote_i": {"lidas_pico": 49_475, "lidas_med": 23_500.0, "dur_pico": 8.0, "dur_med": 3.75,
                       "r_linhas": 2.105, "r_tempo": 2.133, "rotulo": rot1, "h1": h1, "lote_pico_s": 100.0,
                       "lote_med_s": 51.5, "r_tempo_lote": 1.94, "relogio_pico_s": 110.0},
            "lote_ib": {"deteccao_s": 200.0, "r_tempo_deteccao": 1.125, "produtos_dia14": (80, 15),
                        "lote_pico_s": 300.0},
            "memoria": {"pontos": [(742_151, 900.0), (3_150_685, 3_100.0)], "r2": 0.99 if h2 == "confirmada" else 0.9,
                        "h2": h2, "rotulo": "linear no intervalo medido" if h2 == "confirmada"
                        else "não linear no intervalo medido", "mb_por_milhao": 913.0, "a_mb": 220.0,
                        "volume_mb": {8192: 8.73e6, 16384: 17.7e6}},
            "incremental": {"b_s_por_mil": 0.05 if h3 == "confirmada" else 0.01, "a_s": 2.0, "c_s_por_mil": 0.03,
                            "h3": h3, "n": 15}}


def test_texto_ramos_da_regra():
    t = "\n".join(p19.texto_publicar(_resultado()))
    assert "aproximadamente proporcional" in t and "H1 confirmada" in t
    assert "linear no intervalo medido" in t and "extrapolação linear, não medida" in t
    assert "o declive da carga em massa é um limite inferior do incremental" in t
    t = "\n".join(p19.texto_publicar(_resultado("refutada no sentido oposto", "refutada", "refutada")))
    assert "mais do que proporcional" in t and "primeiro sinal de limite do ETL" in t
    assert "não linear no intervalo medido" in t and "extrapolação" not in t
    assert "o incremental não é mais caro por linha do que a carga em massa" in t
    t = "\n".join(p19.texto_publicar(_resultado("refutada")))
    assert "dominado por custos fixos" in t and "H1 refutada" in t
    assert "1 439 MB" in t and "não é comparável" in t        # a nota do registo ao lado de cada pico


def test_texto_sem_palavras_proibidas():
    for r in (_resultado(), _resultado("refutada no sentido oposto", "refutada", "refutada")):
        t = " ".join(p19.texto_publicar(r)).lower()
        assert "garant" not in t and "assegur" not in t


@pytest.mark.skipif(sys.platform != "win32", reason="GetProcessMemoryInfo só existe no Windows")
def test_memoria_do_proprio_processo():
    m = p19.memoria_processo()
    assert m["pico_ws_b"] >= m["ws_b"] > 0
