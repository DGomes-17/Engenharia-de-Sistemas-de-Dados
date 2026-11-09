"""Carga no Data Warehouse.

- `copiar`: carga em massa de um DataFrame com COPY (dentro da transação recebida);
- `carregar_*`: cargas idempotentes das dimensões a partir de stg (INSERT ... ON CONFLICT
  DO UPDATE), que mantêm as chaves artificiais estáveis entre execuções (SCD tipo 1).
"""
from __future__ import annotations

import io
from contextlib import contextmanager

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection


def copiar(conn: Connection, tabela: str, df: pd.DataFrame) -> int:
    """COPY de um DataFrame para `esquema.tabela`, na transação de `conn`."""
    if df.empty:
        return 0
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            tem_horas = (df[col].dropna().dt.normalize() != df[col].dropna()).any()
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S" if tem_horas else "%Y-%m-%d")
        elif df[col].dtype == bool or str(df[col].dtype) == "boolean":
            df[col] = df[col].map({True: "t", False: "f"})
    buf = io.StringIO()
    df.to_csv(buf, index=False, header=False, na_rep="", lineterminator="\n")
    buf.seek(0)
    cursor = conn.connection.dbapi_connection.cursor()
    cursor.copy_expert(f"COPY {tabela} ({', '.join(df.columns)}) FROM STDIN WITH (FORMAT csv, NULL '')", buf)
    return len(df)


def carregar_dim_atributo(conn: Connection, atributos: pd.DataFrame) -> int:
    conn.execute(text("CREATE TEMP TABLE tmp_atributo (tipo varchar(15), valor varchar(40), "
                      "termo_pesquisa varchar(40), termo_ambiguo boolean) ON COMMIT DROP"))
    copiar(conn, "tmp_atributo", atributos)
    return conn.execute(text("""
        INSERT INTO dw.dim_atributo (tipo, valor, termo_pesquisa, termo_ambiguo)
        SELECT tipo, valor, termo_pesquisa, termo_ambiguo FROM tmp_atributo
        ON CONFLICT (tipo, valor) DO UPDATE
           SET termo_pesquisa = EXCLUDED.termo_pesquisa, termo_ambiguo = EXCLUDED.termo_ambiguo""")).rowcount


def carregar_dim_produto(conn: Connection) -> int:
    """De stg.produto para dw.dim_produto; atributos em falta ligam ao membro -1 (desconhecido)."""
    return conn.execute(text("""
        INSERT INTO dw.dim_produto (produto_id, estacao, tipo_estacao, ano_estacao, categoria_key, cor_key,
                                    tecido_key, atributos_conhecidos, data_lancamento_ref, origem_data_lancamento)
        SELECT s.produto_id, s.estacao, s.tipo_estacao, s.ano_estacao,
               coalesce(ca.atributo_key, -1), coalesce(co.atributo_key, -1), coalesce(te.atributo_key, -1),
               s.atributos_conhecidos, s.data_lancamento_ref, s.origem_data_lancamento
        FROM stg.produto s
        LEFT JOIN dw.dim_atributo ca ON ca.tipo = 'categoria' AND ca.valor = s.categoria
        LEFT JOIN dw.dim_atributo co ON co.tipo = 'cor'       AND co.valor = s.cor
        LEFT JOIN dw.dim_atributo te ON te.tipo = 'tecido'    AND te.valor = s.tecido
        ON CONFLICT (produto_id) DO UPDATE SET
            estacao = EXCLUDED.estacao, tipo_estacao = EXCLUDED.tipo_estacao, ano_estacao = EXCLUDED.ano_estacao,
            categoria_key = EXCLUDED.categoria_key, cor_key = EXCLUDED.cor_key, tecido_key = EXCLUDED.tecido_key,
            atributos_conhecidos = EXCLUDED.atributos_conhecidos,
            data_lancamento_ref = EXCLUDED.data_lancamento_ref,
            origem_data_lancamento = EXCLUDED.origem_data_lancamento,
            atualizado_em = now()""")).rowcount


def carregar_dim_loja(conn: Connection) -> int:
    return conn.execute(text("""
        INSERT INTO dw.dim_loja (loja_id) SELECT loja_id FROM stg.loja
        ON CONFLICT (loja_id) DO NOTHING""")).rowcount


def carregar_dim_data(conn: Connection, calendario: pd.DataFrame) -> int:
    cols = list(calendario.columns)
    conn.execute(text("CREATE TEMP TABLE tmp_data (LIKE dw.dim_data) ON COMMIT DROP"))
    copiar(conn, "tmp_data", calendario)
    atualiza = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols if c != "data_key")
    return conn.execute(text(f"""
        INSERT INTO dw.dim_data ({', '.join(cols)}) SELECT {', '.join(cols)} FROM tmp_data
        ON CONFLICT (data_key) DO UPDATE SET {atualiza}""")).rowcount


def carregar_dim_modelo(conn: Connection, catalogo: list[dict]) -> int:
    return conn.execute(text("""
        INSERT INTO dw.dim_modelo (codigo, nivel, versao, nome, familia, alvo, variaveis, usa_gt, usa_taloes)
        VALUES (:codigo, :nivel, :versao, :nome, :familia, :alvo, :variaveis, :usa_gt, :usa_taloes)
        ON CONFLICT (codigo, nivel, versao) DO UPDATE SET
            nome = EXCLUDED.nome, familia = EXCLUDED.familia, alvo = EXCLUDED.alvo,
            variaveis = EXCLUDED.variaveis, usa_gt = EXCLUDED.usa_gt, usa_taloes = EXCLUDED.usa_taloes"""),
        catalogo).rowcount


# ====================================================================== Fase 3
def copiar_raw_versionado(conn: Connection, tabela: str, df: pd.DataFrame, chave: list[str],
                          execucao_id: int) -> int:
    """Grava em `raw` só as linhas novas ou alteradas desde a última versão guardada (decisão I31).

    Evita repetir em cada execução os dados mestre estáticos (produtos, lojas, preços dos pares):
    uma linha entra se a chave ainda não existe em `tabela` ou se algum valor mudou em relação à
    versão mais recente (maior execucao_id) dessa chave. Devolve o número de linhas gravadas.
    """
    if df.empty:
        return 0
    colunas = list(df.columns)
    conn.execute(text(f"CREATE TEMP TABLE tmp_raw_versao (LIKE {tabela}) ON COMMIT DROP"))
    conn.execute(text("ALTER TABLE tmp_raw_versao DROP COLUMN execucao_id"))
    copiar(conn, "tmp_raw_versao", df)
    juncao = " AND ".join(f"r.{c} = t.{c}" for c in chave)
    lista = ", ".join(colunas)
    n = conn.execute(text(f"""
        INSERT INTO {tabela} (execucao_id, {lista})
        SELECT :e, {', '.join('t.' + c for c in colunas)}
        FROM tmp_raw_versao t
        LEFT JOIN LATERAL (SELECT {', '.join('r.' + c for c in colunas)} FROM {tabela} r
                           WHERE {juncao} ORDER BY r.execucao_id DESC LIMIT 1) u ON true
        WHERE u.{chave[0]} IS NULL
           OR ({', '.join('u.' + c for c in colunas)}) IS DISTINCT FROM ({', '.join('t.' + c for c in colunas)})"""),
        {"e": execucao_id}).rowcount
    conn.execute(text("DROP TABLE tmp_raw_versao"))
    return n


# Carga idempotente dos factos a partir de stg: chaves artificiais por junção às dimensões
# (registos sem correspondência ficam de fora e vão para a quarentena com Q08 — ver main_etl);
# ON CONFLICT pela chave de grão; uma linha já existente só é reescrita se algum valor mudou
# (repetir uma carga não altera nada, nem a linhagem execucao_id).
_COLUNAS_FACTO = {
    "dw.fact_compra": (
        ["linha_id"],
        ["data_key", "produto_key", "loja_key", "cliente_id", "data_hora", "unidades_fidelizadas",
         "cliente_anomalo", "cliente_desconhecido", "fora_periodo"],
        """SELECT s.linha_id, d.data_key, p.produto_key, l.loja_key, s.cliente_id, s.data_hora, s.quantidade,
                  s.cliente_anomalo, s.cliente_desconhecido, s.fora_periodo, :e
           FROM stg.compra_cliente s
           JOIN dw.dim_data d    ON d.data = s.data_hora::date
           JOIN dw.dim_produto p ON p.produto_id = s.produto_id
           JOIN dw.dim_loja l    ON l.loja_id = s.loja_id"""),
    "dw.fact_reposicao": (
        ["produto_key", "loja_key", "data_key"],
        ["unidades_repostas", "n_linhas_origem", "chave_duplicada", "fora_periodo"],
        """SELECT p.produto_key, l.loja_key, d.data_key, s.quantidade, s.n_linhas_origem, s.chave_duplicada,
                  s.fora_periodo, :e
           FROM stg.reposicao s
           JOIN dw.dim_data d    ON d.data = s.semana_inicio
           JOIN dw.dim_produto p ON p.produto_id = s.produto_id
           JOIN dw.dim_loja l    ON l.loja_id = s.loja_id"""),
    "dw.fact_relatorio_vendas": (
        ["produto_key", "loja_key", "semana_ciclo"],
        ["data_key", "unidades_reportadas", "unidades_reportadas_validas", "unidades_negativas",
         "desconto", "desconto_em_falta", "preco_normalizado"],
        """SELECT p.produto_key, l.loja_key, s.semana_ciclo, d.data_key, s.unidades, s.unidades_validas,
                  s.unidades_negativas, s.desconto, s.desconto_em_falta, s.preco_normalizado, :e
           FROM stg.relatorio_vendas s
           JOIN dw.dim_data d    ON d.data = s.semana_inicio
           JOIN dw.dim_produto p ON p.produto_id = s.produto_id
           JOIN dw.dim_loja l    ON l.loja_id = s.loja_id"""),
    "dw.fact_interesse_pesquisa": (
        ["atributo_key", "data_key"],
        ["indice_interesse", "valor_em_falta"],
        """SELECT a.atributo_key, d.data_key, s.indice_interesse, s.valor_em_falta, :e
           FROM stg.interesse_pesquisa s
           JOIN dw.dim_atributo a ON a.termo_pesquisa = s.termo AND a.atributo_key > 0
           JOIN dw.dim_data d     ON d.data = s.semana"""),
    "dw.fact_opiniao_atributo": (
        ["atributo_key", "data_key"],
        ["n_reviews", "n_produtos", "soma_notas", "n_positivas", "n_verificadas", "n_reviews_vestuario_semana"],
        """SELECT a.atributo_key, d.data_key, s.n_reviews, s.n_produtos, s.soma_notas, s.n_positivas, s.n_verificadas,
                  s.n_reviews_vestuario_semana, :e
           FROM stg.opiniao_atributo s
           JOIN dw.dim_atributo a ON a.termo_pesquisa = s.termo AND a.atributo_key > 0
           JOIN dw.dim_data d     ON d.data = s.semana"""),
}

# Consultas Q08: registos de stg sem correspondência numa dimensão (não são carregados)
SEM_DIMENSAO = {
    "stg.compra_cliente": ("linha_id", "data_hora::date"),
    "stg.reposicao": ("produto_id, loja_id, semana_inicio", "semana_inicio"),
    "stg.relatorio_vendas": ("produto_id, loja_id, semana_ciclo", "semana_inicio"),
}


def registos_sem_dimensao(conn: Connection, tabela_stg: str) -> pd.DataFrame:
    """Linhas de stg cujo produto, loja ou data não existem nas dimensões (regra Q08)."""
    chave, data = SEM_DIMENSAO[tabela_stg]
    return pd.read_sql(text(f"""
        SELECT s.*,
               (p.produto_key IS NULL) AS sem_produto, (l.loja_key IS NULL) AS sem_loja,
               (d.data_key IS NULL) AS sem_data
        FROM {tabela_stg} s
        LEFT JOIN dw.dim_produto p ON p.produto_id = s.produto_id
        LEFT JOIN dw.dim_loja l    ON l.loja_id = s.loja_id
        LEFT JOIN dw.dim_data d    ON d.data = s.{data}
        WHERE p.produto_key IS NULL OR l.loja_key IS NULL OR d.data_key IS NULL
        ORDER BY {chave}"""), conn)


def carregar_facto(conn: Connection, tabela: str, execucao_id: int) -> int:
    """Insere/atualiza o facto a partir de stg. Devolve o nº de linhas inseridas ou alteradas."""
    chave, medidas, select = _COLUNAS_FACTO[tabela]
    colunas = chave + medidas + ["execucao_id"]
    atualiza = ", ".join(f"{c} = EXCLUDED.{c}" for c in medidas + ["execucao_id"])
    diferente = (f"({', '.join(f'{tabela}.{c}' for c in medidas)}) IS DISTINCT FROM "
                 f"({', '.join(f'EXCLUDED.{c}' for c in medidas)})")
    return conn.execute(text(f"""
        INSERT INTO {tabela} ({', '.join(colunas)})
        {select}
        ON CONFLICT ({', '.join(chave)}) DO UPDATE SET {atualiza}
        WHERE {diferente}"""), {"e": execucao_id}).rowcount


@contextmanager
def carga_em_massa(conn: Connection, tabela: str, linhas_novas: int, incluir_pk: bool = False):
    """Carga grande rápida: retira as chaves estrangeiras e os índices secundários durante a carga e
    recria-os no fim, na mesma transação (padrão da Fase 1: FK e índices depois do COPY).

    Só se aplica quando a carga é grande face ao que a tabela já tem (tabela vazia — carga inicial —
    ou incremento com pelo menos tantas linhas como as existentes); nos incrementos pequenos não faz nada.
    Recriar uma FK valida todas as linhas de uma só vez (uma junção) em vez de linha a linha; se a
    validação ou a carga falharem, a transação inteira é anulada, incluindo o DDL. A chave primária
    mantém-se (é usada pelo ON CONFLICT), exceto com `incluir_pk=True` — só para tabelas reconstruídas de raiz
    sem ON CONFLICT (ex.: ml.painel_par_semana): a PK é recriada no fim e valida a unicidade de uma só vez.
    """
    existentes = conn.execute(text(f"SELECT count(*) FROM {tabela}")).scalar_one()
    if linhas_novas == 0 or (existentes and linhas_novas < existentes):
        yield False
        return
    tipos = ["f", "p"] if incluir_pk else ["f"]
    fks = conn.execute(text("SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint "
                            "WHERE conrelid = CAST(:t AS regclass) AND contype = ANY(:tipos) "
                            "ORDER BY contype DESC, conname"),        # PK recriada antes das FK
                       {"t": tabela, "tipos": tipos}).all()
    indices = conn.execute(text("SELECT c.relname, pg_get_indexdef(i.indexrelid) FROM pg_index i "
                                "JOIN pg_class c ON c.oid = i.indexrelid "
                                "WHERE i.indrelid = CAST(:t AS regclass) AND NOT i.indisprimary AND NOT i.indisunique "
                                "ORDER BY c.relname"), {"t": tabela}).all()
    esquema = tabela.split(".")[0]
    for nome, _ in fks:
        conn.execute(text(f'ALTER TABLE {tabela} DROP CONSTRAINT "{nome}"'))
    for nome, _ in indices:
        conn.execute(text(f'DROP INDEX {esquema}."{nome}"'))
    yield True
    for nome, definicao in fks:
        conn.execute(text(f'ALTER TABLE {tabela} ADD CONSTRAINT "{nome}" {definicao}'))
    for _, definicao in indices:
        conn.execute(text(definicao))


def interesse_sem_dimensao(conn: Connection) -> pd.DataFrame:
    """Linhas de stg.interesse_pesquisa cujo termo ou semana não existem nas dimensões (Q08), agregadas por termo."""
    return pd.read_sql(text("""
        SELECT s.termo, count(*) AS semanas, bool_or(a.atributo_key IS NULL) AS sem_atributo,
               bool_or(d.data_key IS NULL) AS sem_data, min(s.semana)::text AS primeira, max(s.semana)::text AS ultima
        FROM stg.interesse_pesquisa s
        LEFT JOIN dw.dim_atributo a ON a.termo_pesquisa = s.termo AND a.atributo_key > 0
        LEFT JOIN dw.dim_data d     ON d.data = s.semana
        WHERE a.atributo_key IS NULL OR d.data_key IS NULL
        GROUP BY s.termo ORDER BY s.termo"""), conn)


def opiniao_sem_dimensao(conn: Connection) -> pd.DataFrame:
    """Linhas de stg.opiniao_atributo (reviews) cujo termo ou semana não existem nas dimensões (Q08), por termo."""
    return pd.read_sql(text("""
        SELECT s.termo, count(*) AS semanas, sum(s.n_reviews) AS reviews, bool_or(a.atributo_key IS NULL) AS sem_atributo,
               bool_or(d.data_key IS NULL) AS sem_data, min(s.semana)::text AS primeira, max(s.semana)::text AS ultima
        FROM stg.opiniao_atributo s
        LEFT JOIN dw.dim_atributo a ON a.termo_pesquisa = s.termo AND a.atributo_key > 0
        LEFT JOIN dw.dim_data d     ON d.data = s.semana
        WHERE a.atributo_key IS NULL OR d.data_key IS NULL
        GROUP BY s.termo ORDER BY s.termo"""), conn)
