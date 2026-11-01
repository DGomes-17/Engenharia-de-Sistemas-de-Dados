"""Registo de problemas de qualidade em ctl.quarentena (rejeitados, sinalizados ou corrigidos).

Identidade estável (decisão I29): cada problema é identificado por (regra, fonte, chave_origem)
e fica UMA vez em ctl.quarentena, com o registo original da primeira deteção. Cada execução que
o volta a detetar acrescenta uma linha a ctl.quarentena_detecao (histórico das validações) e
atualiza a última deteção. Assim, repetir uma carga não multiplica os registos em quarentena,
mas continua a saber-se quando e por que execuções o problema foi visto.

O pipeline não para por causa de dados inválidos (padrão NextByte / PL02).
"""
from __future__ import annotations

import json

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection


def _valor_json(v):
    if v is None:
        return None
    if isinstance(v, float) and pd.isna(v):
        return None
    if v is pd.NaT or (not isinstance(v, (list, dict, str)) and pd.isna(v)):
        return None
    if hasattr(v, "item"):          # tipos numpy
        return v.item()
    return v


def enviar(conn: Connection, execucao_id: int, regra: str, fonte: str, tabela_destino: str,
           registos: pd.DataFrame, colunas_chave: list[str], coluna_detalhe: str | None = None) -> int:
    """Regista um problema por linha de `registos` (chave = colunas_chave unidas por '|').

    `coluna_detalhe` (opcional) é uma coluna de dicionários com o contexto desta deteção; não entra
    no registo original. Devolve o número de deteções nesta execução (= nº de chaves distintas).
    """
    if registos.empty:
        return 0
    linhas = []
    colunas_registo = [c for c in registos.columns if c != coluna_detalhe]
    for r in registos.to_dict("records"):
        dados = {k: _valor_json(r[k]) for k in colunas_registo}
        detalhe = r.get(coluna_detalhe) if coluna_detalhe else None
        linhas.append({
            "chave": "|".join(str(_valor_json(r[c])) for c in colunas_chave),
            "registo": json.dumps(dados, default=str, ensure_ascii=False),
            "detalhe": None if detalhe is None else json.dumps(detalhe, default=str, ensure_ascii=False),
        })
    chaves = [l["chave"] for l in linhas]
    if len(set(chaves)) != len(chaves):
        raise ValueError(f"Chaves repetidas ao enviar {regra} para a quarentena ({fonte})")

    conn.execute(text("CREATE TEMP TABLE IF NOT EXISTS tmp_quarentena "
                      "(chave text PRIMARY KEY, registo jsonb, detalhe jsonb) ON COMMIT DROP"))
    conn.execute(text("TRUNCATE tmp_quarentena"))
    conn.execute(text("INSERT INTO tmp_quarentena (chave, registo, detalhe) "
                      "VALUES (:chave, CAST(:registo AS jsonb), CAST(:detalhe AS jsonb))"), linhas)
    return conn.execute(text("""
        WITH problema AS (
            INSERT INTO ctl.quarentena (execucao_id, regra, fonte, tabela_destino, chave_origem, registo,
                                        ultima_execucao_id, ultima_detecao_em)
            SELECT :e, :regra, :fonte, :dest, t.chave, t.registo, :e, now() FROM tmp_quarentena t
            ON CONFLICT (regra, fonte, chave_origem) DO UPDATE
               SET ultima_execucao_id = EXCLUDED.ultima_execucao_id,
                   ultima_detecao_em  = EXCLUDED.ultima_detecao_em
            RETURNING quarentena_id, chave_origem)
        INSERT INTO ctl.quarentena_detecao (quarentena_id, execucao_id, detalhe)
        SELECT p.quarentena_id, :e, t.detalhe
        FROM problema p JOIN tmp_quarentena t ON t.chave = p.chave_origem
        ON CONFLICT (quarentena_id, execucao_id) DO UPDATE SET detalhe = EXCLUDED.detalhe"""),
        {"e": execucao_id, "regra": regra, "fonte": fonte, "dest": tabela_destino}).rowcount
