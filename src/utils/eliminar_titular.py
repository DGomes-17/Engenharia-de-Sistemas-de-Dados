"""Eliminação de um titular por identificador (RC8, parte técnica; P-03 em docs/ideias.md).

Apaga um cliente do Visuelle 2.0 (`--cliente-id`) ou um autor de reviews da Amazon (`--user-id`) de todas as camadas
que guardam o identificador, e regista-o na lista de supressão (`src.utils.supressao`), que a reimportação e a
extração do ETL passam a aplicar:
  * origem (só com `--origem`): origem.compra_cliente e origem.cliente;
  * DW (`--base`, obrigatória): ctl.quarentena_detecao e ctl.quarentena (Q03 e Q08 guardam a linha com o
    cliente_id; Q05 é um registo por cliente; Q11 a Q13 têm o user_id no início da chave), raw.compra_cliente,
    stg.compra_cliente (guarda o último incremento entre execuções), dw.fact_compra e raw.reviews_amazon;
  * MongoDB (só com `--mongo`): as reviews do utilizador.
Os agregados (factos analíticos, painel, opinião por atributo) não guardam identificadores; o comando lista-os
para recalcular, mas não os recalcula.

Por omissão só SIMULA: conta, por tabela, as linhas que apagaria, numa transação só de leitura, e não escreve a
lista. Com `--executar`: conta primeiro em todas as bases indicadas (uma base inacessível, inexistente ou sem
permissão recusa o pedido sem alterar nada), escreve a lista (se o resto falhar, repetir o comando completa a
eliminação) e depois apaga na origem, no DW (com o trinco do ETL da fonte) e no MongoDB, uma transação por base. O
identificador não fica em ctl.execucao nem em ctl.erro: o registo da execução guarda só o tipo, as bases e as
contagens.

As bases são sempre indicadas na linha de comandos, nunca tiradas do .env. Apagar numa base principal (as do .env e
as de demonstração, ver BASES_PRINCIPAIS) muda os números publicados e as reconciliações dos testes: o comando
recusa-o, salvo com `--permitir-base-principal` além de `--executar` (o passo final num sistema real). Foi testado
só em bases temporárias (tests/test_protecao_dados.py) e não foi aplicado ao sistema académico. Com `--mongo`, a
ligação usa o utilizador de carga das reviews (escrita) ou, na simulação, o de leitura; os dois só têm acesso à
base MONGO_DB.

Uso (a partir da raiz do projeto):
    python -m src.utils.eliminar_titular --cliente-id N --base NOME_DW [--origem NOME] [--simular]
    python -m src.utils.eliminar_titular --user-id X --base NOME_DW [--mongo NOME] --executar
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from src.config import BaseDados, carregar_config
from src.etl.transforms.validacoes import CLIENTES_ANOMALOS
from src.utils import controlo, supressao
from src.utils.bd import criar_engine

BASES_PRINCIPAIS = frozenset({"visuelle_origem", "visuelle_dw", "visuelle_dw_demo", "visuelle_dw_demo_inst",
                              "visuelle_dw_antes", "metabase_app", "reviews_amazon"})
TRINCO = {"cliente_id": "etl:origem.compra_cliente", "user_id": "etl:mongo.reviews_amazon"}   # os do main_etl


class EliminacaoRecusada(RuntimeError):
    """O pedido não é aceite; nada foi alterado."""


@dataclass(frozen=True)
class Titular:
    tipo: str               # 'cliente_id' ou 'user_id'
    valor: int | str

    @classmethod
    def de(cls, tipo: str, valor) -> Titular:
        return cls(tipo, supressao.normalizar(tipo, valor))

    def parametros(self) -> dict:
        if self.tipo == "cliente_id":
            return {"id": self.valor, "id_texto": str(self.valor)}
        return {"prefixo": f"{self.valor}|"}          # review_id = user_id|parent_asin|timestamp


@dataclass(frozen=True)
class Passo:
    tabela: str
    condicao: str

    def contar(self) -> str:
        return f"SELECT count(*) FROM {self.tabela} WHERE {self.condicao}"

    def apagar(self) -> str:
        return f"DELETE FROM {self.tabela} WHERE {self.condicao}"


def _quarentena(condicao: str) -> list[Passo]:
    # a FK de ctl.quarentena_detecao não tem ON DELETE CASCADE (06_factos_internos.sql): as deteções saem primeiro
    return [Passo("ctl.quarentena_detecao",
                  f"quarentena_id IN (SELECT quarentena_id FROM ctl.quarentena WHERE {condicao})"),
            Passo("ctl.quarentena", condicao)]


def passos_origem(t: Titular) -> list[Passo]:
    if t.tipo != "cliente_id":
        return []
    return [Passo("origem.compra_cliente", "cliente_id = :id"), Passo("origem.cliente", "cliente_id = :id")]


def passos_dw(t: Titular) -> list[Passo]:
    if t.tipo == "cliente_id":
        return _quarentena("fonte = 'origem.compra_cliente' AND (registo->>'cliente_id' = :id_texto "
                           "OR (regra = 'Q05' AND chave_origem = :id_texto))") + [
            Passo("raw.compra_cliente", "cliente_id = :id"),
            Passo("stg.compra_cliente", "cliente_id = :id"),
            Passo("dw.fact_compra", "cliente_id = :id")]
    # starts_with compara texto literal: um «_» ou um «%» no user_id não funcionam como curingas
    return _quarentena("fonte = 'mongo.reviews_amazon' AND starts_with(chave_origem, :prefixo)") + [
        Passo("raw.reviews_amazon", "starts_with(review_id, :prefixo)")]


def verificar_alvos(alvos: dict[str, str | None], principais: frozenset[str], executar: bool,
                    permitir_principais: bool) -> None:
    if not alvos.get("dw"):
        raise EliminacaoRecusada("indique a base do DW com --base: o comando nunca a tira do .env.")
    tocadas = sorted({nome for nome in alvos.values() if nome} & principais)
    if executar and tocadas and not permitir_principais:
        raise EliminacaoRecusada(
            f"{', '.join(tocadas)}: base principal. Apagar numa base principal muda os números publicados e as "
            "reconciliações dos testes; só com --permitir-base-principal, além de --executar, o comando apaga nela. "
            "Nada foi alterado.")


def aplicar_passos(conn, passos: list[Passo], params: dict, executar: bool) -> dict[str, int | None]:
    """Conta (simulação, numa transação só de leitura) ou apaga; None = a tabela não existe nesta base."""
    if not executar:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    linhas: dict[str, int | None] = {}
    for p in passos:
        if conn.execute(text("SELECT to_regclass(:t)"), {"t": p.tabela}).scalar() is None:
            linhas[p.tabela] = None
            continue
        resultado = conn.execute(text(p.apagar() if executar else p.contar()), params)
        linhas[p.tabela] = resultado.rowcount if executar else resultado.scalar_one()
    return linhas


def _aplicar_postgres(base: BaseDados, passos: list[Passo], t: Titular, executar: bool,
                      trinco: str | None = None) -> dict[str, int | None]:
    if not passos:
        return {}
    engine = criar_engine(base)
    try:
        with engine.begin() as c:
            if executar and trinco:          # espera que termine uma carga da mesma fonte, e impede a seguinte
                c.execute(text("SELECT pg_advisory_xact_lock(hashtext(:f))"), {"f": trinco})
            return aplicar_passos(c, passos, t.parametros(), executar)
    finally:
        engine.dispose()


def _aplicar_mongo(db, t: Titular, executar: bool) -> dict[str, int]:
    if t.tipo != "user_id":
        return {}
    filtro = {"user_id": t.valor}             # os documentos guardam o user_id tal como chegou
    return {"mongo.reviews": db.reviews.delete_many(filtro).deleted_count if executar
            else db.reviews.count_documents(filtro)}


def _contar(t: Titular, dw: BaseDados, origem: BaseDados | None, mongo_db) -> dict[str, int | None]:
    """Simulação em todas as bases indicadas; na execução, corre antes de qualquer escrita."""
    alvos = [(dw.nome, lambda: _aplicar_postgres(dw, passos_dw(t), t, False))]
    if origem is not None:
        alvos.insert(0, (origem.nome, lambda: _aplicar_postgres(origem, passos_origem(t), t, False)))
    if mongo_db is not None:
        alvos.append((mongo_db.name, lambda: _aplicar_mongo(mongo_db, t, False)))
    linhas: dict[str, int | None] = {}
    for nome, contar in alvos:
        try:
            linhas |= contar()
        except Exception as erro:
            # só a 1.ª linha das falhas de ligação: as outras mensagens (do servidor ou do MongoDB) podem citar o
            # identificador
            causa = str(erro.orig).strip().splitlines()[0] if isinstance(erro, OperationalError) else ""
            raise EliminacaoRecusada(
                f"não foi possível ler a base {nome} ({type(erro).__name__}{': ' + causa if causa else ''}). "
                "Confirme o nome, o servidor e as permissões. Nada foi alterado.") from None
    return linhas


def registo_execucao(t: Titular, linhas: dict[str, int | None], bases: dict[str, str]) -> tuple[dict, str]:
    """Parâmetros e mensagem para ctl.execucao: o tipo, as bases e as contagens, nunca o identificador."""
    return {"tipo": t.tipo, "bases": bases}, str(linhas)


def agregados(t: Titular) -> list[str]:
    if t.tipo == "cliente_id":
        return ["dw.fact_tendencia_atributo, dw.fact_previsao, ml.painel_par_semana e ml.variaveis_produto_d14: "
                "python -m src.main_analise --etapa todas",
                "dw.dim_produto.data_lancamento_ref: na próxima etapa dimensoes (as versões antigas de "
                "raw.produto_marco, só datas, ficam)"]
    return ["dw.fact_opiniao_atributo: só com uma nova carga inicial da etapa reviews (contagens por atributo e "
            "semana, sem identificadores)",
            "ml.comparacao_reviews: python -m src.analise.experiencia_reviews"]


def avisos(t: Titular, origem_indicada: bool, mongo_indicado: bool) -> list[str]:
    lista = []
    if t.tipo == "cliente_id" and t.valor in CLIENTES_ANOMALOS:
        lista.append("o cliente está na lista fechada CLIENTES_ANOMALOS (src/etl/transforms/validacoes.py): "
                     "retirá-lo do código é uma edição manual, e o histórico do Git mantém o identificador.")
    if t.tipo == "cliente_id" and not origem_indicada:
        lista.append("sem --origem, a origem continua com o titular; a lista de supressão impede a extração de o "
                     "voltar a trazer.")
    if t.tipo == "user_id" and not mongo_indicado:
        lista.append("sem --mongo, o MongoDB continua com as reviews do titular; a lista de supressão impede a "
                     "extração de as voltar a trazer.")
    return lista


@dataclass
class Resultado:
    titular: Titular
    executado: bool
    linhas: dict[str, int | None] = field(default_factory=dict)
    lista_nova: bool | None = None            # None na simulação (a lista não é escrita)
    agregados: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)


def eliminar(t: Titular, dw: BaseDados, *, origem: BaseDados | None = None, mongo_db=None, lista: Path,
             executar: bool = False, principais: frozenset[str] = BASES_PRINCIPAIS,
             permitir_principais: bool = False) -> Resultado:
    """Simula (por omissão) ou executa a eliminação. `mongo_db` é uma base pymongo já ligada, ou None."""
    bases = {"dw": dw.nome, "origem": origem.nome if origem else None,
             "mongo": mongo_db.name if mongo_db is not None else None}
    verificar_alvos(bases, principais, executar, permitir_principais)
    r = Resultado(t, executar, agregados=agregados(t), avisos=avisos(t, origem is not None, mongo_db is not None))
    contagens = _contar(t, dw, origem, mongo_db)
    if not executar:
        r.linhas = contagens
        return r
    execucao_id = None
    dw_engine = criar_engine(dw)
    try:
        r.lista_nova = supressao.registar(lista, t.tipo, t.valor)
        parametros, _ = registo_execucao(t, {}, {k: v for k, v in bases.items() if v})
        execucao_id = controlo.iniciar_execucao(dw_engine, "eliminacao", "eliminar_titular", "completo",
                                                None, parametros)
        if origem is not None:
            r.linhas |= _aplicar_postgres(origem, passos_origem(t), t, executar)
        r.linhas |= _aplicar_postgres(dw, passos_dw(t), t, executar, TRINCO[t.tipo])
        if mongo_db is not None:
            r.linhas |= _aplicar_mongo(mongo_db, t, executar)
    except BaseException as erro:
        if execucao_id is not None:          # só o tipo do erro: a mensagem pode trazer o identificador
            controlo.terminar_execucao(dw_engine, execucao_id, "falha", mensagem=type(erro).__name__)
        raise
    else:
        _, mensagem = registo_execucao(t, r.linhas, {})
        controlo.terminar_execucao(dw_engine, execucao_id, "sucesso", mensagem=mensagem)
        return r
    finally:
        dw_engine.dispose()


def argumentos(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Elimina um titular (cliente do Visuelle ou autor de reviews da Amazon) "
                                            "de todas as camadas e regista-o na lista de supressão (RC8).")
    quem = p.add_mutually_exclusive_group(required=True)
    quem.add_argument("--cliente-id", type=int, help="cliente_id do Visuelle 2.0 (talões)")
    quem.add_argument("--user-id", help="user_id do Amazon Reviews 2023")
    p.add_argument("--base", required=True, help="base do DW (obrigatória: nunca vem do .env)")
    p.add_argument("--origem", help="base de origem onde apagar o cliente (opcional)")
    p.add_argument("--mongo", help="base do MongoDB onde apagar as reviews (opcional; os utilizadores do projeto só "
                                   "têm acesso à base MONGO_DB)")
    modo = p.add_mutually_exclusive_group()
    modo.add_argument("--simular", action="store_true", help="só conta as linhas a apagar (por omissão)")
    modo.add_argument("--executar", action="store_true", help="apaga e regista na lista de supressão")
    p.add_argument("--permitir-base-principal", action="store_true",
                   help="com --executar, aceita apagar numa base principal (as do .env e as de demonstração); no "
                        "sistema académico mudaria os números publicados")
    args = p.parse_args(argv)
    if args.permitir_base_principal and not args.executar:
        p.error("--permitir-base-principal só se usa com --executar")
    return args


def imprimir(r: Resultado) -> None:
    print("EXECUÇÃO: linhas apagadas" if r.executado else "SIMULAÇÃO (nada foi alterado): linhas a apagar")
    print(f"  titular: {r.titular.tipo} indicado na linha de comandos")
    for tabela, n in r.linhas.items():
        print(f"  {tabela:28s} {'tabela inexistente' if n is None else f'{n:>8,d}'}")
    if r.executado:
        print("  lista de supressão: " + ("titular registado" if r.lista_nova else "o titular já lá estava"))
    print("Agregados a recalcular (não guardam o identificador):")
    for linha in r.agregados:
        print(f"  - {linha}")
    for linha in r.avisos:
        print(f"AVISO: {linha}")


def main(argv: list[str] | None = None) -> int:
    args = argumentos(argv)
    cfg = carregar_config()
    try:
        t = Titular.de(*(("cliente_id", args.cliente_id) if args.cliente_id is not None else ("user_id", args.user_id)))
    except ValueError as erro:
        print(f"ELIMINAÇÃO RECUSADA: {erro}")
        return 2
    principais = BASES_PRINCIPAIS | {cfg.dw.nome, cfg.origem.nome}
    ligacao = db = None
    if args.mongo:
        from src.reviews import cliente, config_reviews
        cr = config_reviews()
        principais |= {cr.base}
        ligacao = cliente(cr, "escrita" if args.executar else "leitura")
        db = ligacao[args.mongo]
    try:
        r = eliminar(t, dataclasses.replace(cfg.dw, nome=args.base),
                     origem=dataclasses.replace(cfg.origem, nome=args.origem) if args.origem else None,
                     mongo_db=db, lista=cfg.lista_supressao, executar=args.executar, principais=principais,
                     permitir_principais=args.permitir_base_principal)
    except EliminacaoRecusada as erro:
        print(f"ELIMINAÇÃO RECUSADA: {erro}")
        return 2
    finally:
        if ligacao is not None:
            ligacao.close()
    imprimir(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
