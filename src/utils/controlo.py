"""Controlo das execuções e watermarks (esquema ctl do DW).

- O registo da execução é escrito na SUA PRÓPRIA transação (fica registado mesmo que a carga falhe).
- O watermark é lido e atualizado na MESMA transação da carga (padrão da PL04): se a carga
  falhar, o watermark não avança e o lote é repetido na execução seguinte.
"""
from __future__ import annotations

import json
import sys
import traceback
from dataclasses import dataclass
from datetime import date, datetime

from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine


def iniciar_execucao(engine: Engine, processo: str, etapa: str, modo: str,
                     data_referencia: date | None = None, parametros: dict | None = None) -> int:
    with engine.begin() as c:
        return c.execute(text(
            "INSERT INTO ctl.execucao (processo, etapa, modo, data_referencia, parametros) "
            "VALUES (:p, :e, :m, :d, CAST(:par AS jsonb)) RETURNING execucao_id"),
            {"p": processo, "e": etapa, "m": modo, "d": data_referencia,
             "par": json.dumps(parametros or {}, default=str)}).scalar_one()


def terminar_execucao(engine: Engine, execucao_id: int, estado: str, linhas_lidas: int | None = None,
                      linhas_carregadas: int | None = None, linhas_quarentena: int | None = None,
                      mensagem: str | None = None) -> None:
    with engine.begin() as c:
        c.execute(text(
            "UPDATE ctl.execucao SET fim = now(), estado = :s, linhas_lidas = :l, linhas_carregadas = :c, "
            "linhas_quarentena = :q, mensagem = :m WHERE execucao_id = :id"),
            {"s": estado, "l": linhas_lidas, "c": linhas_carregadas, "q": linhas_quarentena,
             "m": mensagem, "id": execucao_id})


def registar_erro(engine: Engine, execucao_id: int, etapa: str, erro: BaseException) -> None:
    with engine.begin() as c:
        c.execute(text(
            "INSERT INTO ctl.erro (execucao_id, etapa, tipo, mensagem, detalhe) "
            "VALUES (:id, :e, :t, :m, CAST(:d AS jsonb))"),
            {"id": execucao_id, "e": etapa, "t": type(erro).__name__, "m": str(erro)[:2000],
             "d": json.dumps({"traceback": traceback.format_exception(erro)[-5:]})})


def registar_falha(engine: Engine, execucao_id: int, etapa: str, erro: BaseException) -> None:
    """Regista o erro e marca a execução como 'falha', incluindo as interrupções (KeyboardInterrupt, SystemExit), que
    `except Exception` não apanha (achado ETL-05). Se o próprio registo falhar (por exemplo, o DW está indisponível),
    avisa e não esconde o erro original, que o chamador volta a lançar."""
    mensagem = str(erro) if isinstance(erro, Exception) else f"interrompida ({type(erro).__name__})"
    try:
        registar_erro(engine, execucao_id, etapa, erro)
        terminar_execucao(engine, execucao_id, "falha", mensagem=mensagem[:500])
    except Exception as outro:
        print(f"AVISO: não foi possível marcar a execução {execucao_id} como 'falha' em ctl.execucao ({outro}). "
              "Fica 'em_curso': ver «Execuções presas» no README.", file=sys.stderr)


def ler_watermark(conn: Connection, fonte: str) -> datetime | None:
    """Lê (e bloqueia até ao fim da transação) o watermark de uma fonte."""
    return conn.execute(text("SELECT ultima_data_negocio FROM ctl.watermark WHERE fonte = :f FOR UPDATE"),
                        {"f": fonte}).scalar_one_or_none()


@dataclass(frozen=True)
class EstadoWatermark:
    ultima_data_negocio: datetime | None
    data_referencia: date | None
    execucao_id: int


def ler_estado_watermark(conn: Connection, fonte: str, bloquear: bool = True) -> EstadoWatermark | None:
    """Estado completo do watermark (None se a fonte nunca foi carregada). Por omissão bloqueia a linha."""
    linha = conn.execute(text(
        "SELECT ultima_data_negocio, data_referencia, execucao_id FROM ctl.watermark WHERE fonte = :f"
        + (" FOR UPDATE" if bloquear else "")), {"f": fonte}).one_or_none()
    return None if linha is None else EstadoWatermark(*linha)


def atualizar_watermark(conn: Connection, fonte: str, ultima_data: datetime | None, execucao_id: int,
                        data_referencia: date | None = None) -> None:
    """Avança o watermark — chamar dentro da MESMA transação que carregou os dados.

    Nunca recua: se a data de negócio ou a data de referência forem anteriores às guardadas,
    nada muda. `ultima_data` pode ser None (a fonte ainda não tinha dados nesta data de referência).
    """
    conn.execute(text(
        "INSERT INTO ctl.watermark (fonte, ultima_data_negocio, execucao_id, data_referencia) "
        "VALUES (:f, :d, :id, :ref) "
        "ON CONFLICT (fonte) DO UPDATE SET "
        "  ultima_data_negocio = greatest(ctl.watermark.ultima_data_negocio, EXCLUDED.ultima_data_negocio), "
        "  data_referencia = greatest(ctl.watermark.data_referencia, EXCLUDED.data_referencia), "
        "  execucao_id = EXCLUDED.execucao_id, atualizado_em = now() "
        "WHERE (EXCLUDED.ultima_data_negocio IS NULL OR ctl.watermark.ultima_data_negocio IS NULL "
        "       OR ctl.watermark.ultima_data_negocio <= EXCLUDED.ultima_data_negocio) "
        "  AND (EXCLUDED.data_referencia IS NULL OR ctl.watermark.data_referencia IS NULL "
        "       OR ctl.watermark.data_referencia <= EXCLUDED.data_referencia)"),
        {"f": fonte, "d": ultima_data, "id": execucao_id, "ref": data_referencia})
