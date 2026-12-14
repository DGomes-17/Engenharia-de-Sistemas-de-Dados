"""RC8: comando de eliminação de um titular (src.utils.eliminar_titular), sem bases de dados.

Plano por camada (ordem imposta pelas chaves), filtros por cliente_id e user_id, recusa das bases principais,
simulação sem nenhum DELETE e registo da execução sem o identificador.
"""
from __future__ import annotations

import pytest

from src.utils import eliminar_titular as el

pytestmark = pytest.mark.unitario
TITULAR = 170903                     # está em CLIENTES_ANOMALOS


# ====================================================================== titular e plano
@pytest.mark.parametrize("tipo, valor", [("cliente_id", 0), ("cliente_id", "x"), ("user_id", "a|b"), ("user_id", "")])
def test_titular_invalido_recusado(tipo, valor):
    with pytest.raises(ValueError):
        el.Titular.de(tipo, valor)


def test_plano_do_cliente_segue_a_ordem_das_chaves_e_cobre_todas_as_camadas():
    t = el.Titular.de("cliente_id", TITULAR)
    assert [p.tabela for p in el.passos_origem(t)] == ["origem.compra_cliente", "origem.cliente"]
    tabelas = [p.tabela for p in el.passos_dw(t)]
    # a FK de ctl.quarentena_detecao não tem ON DELETE CASCADE: as deteções saem antes dos problemas
    assert tabelas == ["ctl.quarentena_detecao", "ctl.quarentena", "raw.compra_cliente", "stg.compra_cliente",
                       "dw.fact_compra"]
    assert t.parametros() == {"id": TITULAR, "id_texto": str(TITULAR)}
    quarentena = el.passos_dw(t)[1]
    assert "registo->>'cliente_id' = :id_texto" in quarentena.condicao          # Q03 e Q08 guardam a linha
    assert "regra = 'Q05' AND chave_origem = :id_texto" in quarentena.condicao  # Q05 é um registo por cliente
    for p in el.passos_origem(t) + el.passos_dw(t):
        assert p.contar().startswith("SELECT count(*) FROM " + p.tabela)
        assert p.apagar().startswith("DELETE FROM " + p.tabela)


def test_plano_do_utilizador_usa_o_prefixo_da_chave_sem_curingas():
    t = el.Titular.de("user_id", "u_6")
    assert el.passos_origem(t) == []
    assert [p.tabela for p in el.passos_dw(t)] == ["ctl.quarentena_detecao", "ctl.quarentena", "raw.reviews_amazon"]
    assert t.parametros() == {"prefixo": "u_6|"}
    assert all("starts_with(" in p.condicao and "LIKE" not in p.condicao for p in el.passos_dw(t))


# ====================================================================== bases principais
PRINCIPAIS = frozenset({"visuelle_dw", "visuelle_origem", "visuelle_dw_demo", "reviews_amazon"})


@pytest.mark.parametrize("alvos", [
    {"dw": "visuelle_dw"},
    {"dw": "visuelle_dw_teste_eliminacao_x", "origem": "visuelle_origem"},
    {"dw": "visuelle_dw_teste_eliminacao_x", "mongo": "reviews_amazon"},
    {"dw": "visuelle_dw_demo"},
])
def test_executar_numa_base_principal_recusado_sem_permissao_explicita(alvos):
    with pytest.raises(el.EliminacaoRecusada, match="base principal"):
        el.verificar_alvos(alvos, PRINCIPAIS, executar=True, permitir_principais=False)
    el.verificar_alvos(alvos, PRINCIPAIS, executar=False, permitir_principais=False)      # simular só lê
    el.verificar_alvos(alvos, PRINCIPAIS, executar=True, permitir_principais=True)


def test_sem_base_do_dw_recusado_e_bases_temporarias_aceites():
    with pytest.raises(el.EliminacaoRecusada):
        el.verificar_alvos({"dw": None}, PRINCIPAIS, executar=False, permitir_principais=False)
    el.verificar_alvos({"dw": "visuelle_dw_teste_eliminacao_x", "origem": "visuelle_origem_teste_eliminacao_x"},
                       PRINCIPAIS, executar=True, permitir_principais=False)
    assert {"visuelle_dw", "visuelle_origem", "visuelle_dw_demo", "visuelle_dw_demo_inst", "visuelle_dw_antes",
            "metabase_app", "reviews_amazon"} <= el.BASES_PRINCIPAIS


def test_linha_de_comandos_exige_base_e_titular_e_simula_por_omissao():
    with pytest.raises(SystemExit):
        el.argumentos(["--cliente-id", "5"])                                  # sem --base: o .env nunca escolhe
    with pytest.raises(SystemExit):
        el.argumentos(["--base", "x"])                                        # sem titular
    with pytest.raises(SystemExit):
        el.argumentos(["--base", "x", "--cliente-id", "5", "--user-id", "u"])
    with pytest.raises(SystemExit):
        el.argumentos(["--base", "x", "--cliente-id", "5", "--simular", "--executar"])
    a = el.argumentos(["--base", "x", "--cliente-id", "5"])
    assert a.executar is False and a.origem is None and a.mongo is None


# ====================================================================== simulação e registo
class _Resultado:
    def __init__(self, existe=True):
        self.rowcount, self._existe = 2, existe

    def scalar(self):
        return "tabela" if self._existe else None

    def scalar_one(self):
        return 3


class _Ligacao:
    def __init__(self, inexistentes=()):
        self.sql, self.inexistentes = [], set(inexistentes)

    def exec_driver_sql(self, sql):
        self.sql.append(sql)

    def execute(self, clausula, params=None):
        sql = str(clausula)
        self.sql.append(sql)
        return _Resultado(existe=not (sql.startswith("SELECT to_regclass") and params["t"] in self.inexistentes))


def test_simulacao_so_le_numa_transacao_read_only_e_nao_apaga_nada():
    t = el.Titular.de("cliente_id", TITULAR)
    ligacao = _Ligacao(inexistentes={"stg.compra_cliente"})
    linhas = el.aplicar_passos(ligacao, el.passos_dw(t), t.parametros(), executar=False)
    assert ligacao.sql[0] == "SET TRANSACTION READ ONLY"
    assert not any(s.lstrip().upper().startswith("DELETE") for s in ligacao.sql)
    assert linhas["stg.compra_cliente"] is None and linhas["dw.fact_compra"] == 3
    a_executar = _Ligacao()
    linhas = el.aplicar_passos(a_executar, el.passos_dw(t), t.parametros(), executar=True)
    assert sum(s.startswith("DELETE FROM") for s in a_executar.sql) == 5 and linhas["dw.fact_compra"] == 2
    assert "SET TRANSACTION READ ONLY" not in a_executar.sql


def test_registo_da_execucao_nao_guarda_o_identificador():
    t = el.Titular.de("cliente_id", TITULAR)
    parametros, mensagem = el.registo_execucao(t, {"dw.fact_compra": 3, "raw.compra_cliente": 4},
                                               {"dw": "visuelle_dw_teste_eliminacao_x"})
    assert parametros["tipo"] == "cliente_id" and "dw.fact_compra" in mensagem
    assert str(TITULAR) not in repr(parametros) + mensagem


def test_avisos_e_agregados_por_recalcular():
    cliente = el.Titular.de("cliente_id", TITULAR)
    avisos = el.avisos(cliente, origem_indicada=False, mongo_indicado=False)
    assert any("CLIENTES_ANOMALOS" in a for a in avisos) and any("--origem" in a for a in avisos)
    assert not any("CLIENTES_ANOMALOS" in a for a in el.avisos(el.Titular.de("cliente_id", 5), True, False))
    assert any("fact_tendencia_atributo" in a for a in el.agregados(cliente))
    assert any("fact_opiniao_atributo" in a for a in el.agregados(el.Titular.de("user_id", "u6")))
    assert any("--mongo" in a for a in el.avisos(el.Titular.de("user_id", "u6"), False, False))


def test_recusa_acontece_antes_de_escrever_a_lista_ou_de_ligar_a_uma_base(tmp_path):
    from src.config import BaseDados
    principal = BaseDados("visuelle_dw", "dw", "dw", "host-que-nao-existe.invalid", 1)
    with pytest.raises(el.EliminacaoRecusada):
        el.eliminar(el.Titular.de("cliente_id", 5), principal, lista=tmp_path / "lista.csv", executar=True)
    assert not (tmp_path / "lista.csv").exists()
