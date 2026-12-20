"""Criação e povoamento da base de ORIGEM `visuelle_origem` a partir dos 4 CSV internos.

Não faz parte do ETL: representa a existência do sistema operacional da ZAZA, com os dados da Nuna Lie (Fase 1).

Garantias:
  * os CSV originais só são lidos; a integridade (SHA-256) é verificada antes e depois;
  * os pressupostos estruturais das fontes são validados ANTES de tocar na base;
  * tudo corre numa única transação: ou a origem fica completa e consistente, ou fica como estava;
  * sem `--recriar`, recusa importar se a origem já tiver dados (não há duplicação);
  * com `--recriar`, apaga e recria o esquema `origem` dentro da mesma transação;
  * os problemas de qualidade das fontes são PRESERVADOS (tratados pelo ETL na Fase 3);
  * os titulares da lista de supressão (RC8; `src.utils.supressao`) ficam de fora, para não voltarem numa
    reimportação a partir dos CSV, que nunca mudam (D5);
  * no fim, volta a dar os privilégios ao papel só de leitura do ETL (E51), que se perdem com o esquema.

Uso (a partir da raiz do projeto):
    python -m src.bootstrap.importar_origem              # primeira importação
    python -m src.bootstrap.importar_origem --recriar    # reimportação controlada
"""
from __future__ import annotations

import argparse
import io
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2

from src.bootstrap import configurar_leitura_origem
from src.config import RAIZ_PROJETO, Config, carregar_config, verificar_ficheiros_fonte
from src.utils.bd import criar_engine
from src.utils import supressao
from src.utils.integridade import MANIFESTO, ler_manifesto, verificar

PASTA_SQL = RAIZ_PROJETO / "database" / "sources"
SEMANAS = [str(k) for k in range(12)]
TABELAS = ("loja", "produto", "cliente", "lancamento_produto_loja", "venda_semanal_relatorio",
           "desconto_semanal", "reposicao", "compra_cliente")
ORIGEM_DAS_TABELAS = {
    "sales.csv": "produto, loja, lancamento_produto_loja, venda_semanal_relatorio",
    "price_discount_series.csv": "lancamento_produto_loja.preco_normalizado, desconto_semanal",
    "restocks.csv": "reposicao, produto, loja",
    "customer_data.csv": "compra_cliente, cliente, produto, loja",
}
TAMANHO_BLOCO_COPY = 500_000


class ImportacaoJaExiste(RuntimeError):
    """A origem já tem dados e não foi pedida a recriação."""


class PressupostoFalhou(RuntimeError):
    """Uma fonte não tem a estrutura esperada; nada foi escrito na base."""


class PapelLeituraFalhou(RuntimeError):
    """A origem foi importada, mas o papel só de leitura do ETL não ficou configurado."""


def _log(msg: str, t0: float) -> None:
    print(f"[{time.perf_counter() - t0:6.1f}s] {msg}", flush=True)


# ----------------------------------------------------------------------------- leitura
def ler_fontes(cfg: Config) -> dict[str, pd.DataFrame]:
    p = cfg.caminho_fonte
    sales = pd.read_csv(p("sales.csv"))
    primeira = sales.columns[0]
    if not primeira.startswith("Unnamed"):
        raise PressupostoFalhou(f"sales.csv: esperava uma 1.ª coluna de índice sem nome, encontrei '{primeira}'")
    sales = sales.rename(columns={primeira: "indice_origem"})
    precos = pd.read_csv(p("price_discount_series.csv"))
    reposicoes = pd.read_csv(p("restocks.csv"))
    taloes = pd.read_csv(p("customer_data.csv"),
                         dtype={"customer": "int64", "retail": "int64", "external_code": "int64", "qty": "int64"})
    return {"sales": sales, "precos": precos, "reposicoes": reposicoes, "taloes": taloes}


# ----------------------------------------------------------------------------- validação
def validar_pressupostos(f: dict[str, pd.DataFrame]) -> None:
    """Confirma as propriedades estruturais de que a importação depende. Não 'limpa' nada."""
    s, pr, r, c = f["sales"], f["precos"], f["reposicoes"], f["taloes"]
    erros = []
    esperadas = {"sales": ["indice_origem", "external_code", "retail", "season", "category", "color",
                           "image_path", "fabric", "release_date", "restock"] + SEMANAS,
                 "precos": ["external_code", "retail"] + SEMANAS + ["price"],
                 "reposicoes": ["external_code", "retail", "week", "year", "qty"],
                 "taloes": ["customer", "retail", "external_code", "data", "qty"]}
    for nome, cols in esperadas.items():
        em_falta = set(cols) - set(f[nome].columns)
        if em_falta:
            erros.append(f"{nome}: colunas em falta {sorted(em_falta)}")
    if erros:
        raise PressupostoFalhou("; ".join(erros))

    if s.duplicated(["external_code", "retail"]).any():
        erros.append("sales.csv: pares produto x loja repetidos")
    if s["indice_origem"].duplicated().any():
        erros.append("sales.csv: índice de origem repetido")
    atrib = s.groupby("external_code")[["season", "category", "color", "fabric", "image_path"]].nunique()
    if (atrib > 1).any().any():
        erros.append("sales.csv: o mesmo produto tem atributos diferentes em lojas diferentes")
    v = s[SEMANAS].to_numpy()
    if np.isnan(v).any() or not np.array_equal(v, np.round(v)):
        erros.append("sales.csv: semanas 0..11 com valores em falta ou não inteiros")
    if pd.to_datetime(s["release_date"], format="%Y-%m-%d", errors="coerce").isna().any():
        erros.append("sales.csv: release_date inválida")

    if pr.duplicated(["external_code", "retail"]).any():
        erros.append("price_discount_series.csv: pares repetidos")
    pares_s = set(zip(s["external_code"], s["retail"]))
    pares_p = set(zip(pr["external_code"], pr["retail"]))
    if pares_s != pares_p:
        erros.append(f"price_discount_series.csv: pares diferentes de sales.csv "
                     f"({len(pares_p - pares_s)} a mais, {len(pares_s - pares_p)} em falta)")

    if not r["week"].between(1, 53).all():
        erros.append("restocks.csv: semana ISO fora de 1..53")
    try:
        _semana_iso(r["year"], r["week"])
    except ValueError as erro:
        erros.append(f"restocks.csv: semana ISO inexistente ({erro})")

    if pd.to_datetime(c["data"], format="%Y-%m-%d %H:%M:%S", errors="coerce").isna().any():
        erros.append("customer_data.csv: data inválida")
    if erros:
        raise PressupostoFalhou("; ".join(erros))


def _semana_iso(ano: pd.Series, semana: pd.Series) -> pd.Series:
    texto = ano.astype(str) + "-W" + semana.astype(str).str.zfill(2) + "-1"
    return pd.to_datetime(texto, format="%G-W%V-%u", errors="raise")


# ----------------------------------------------------------------------------- transformação estrutural
def transformar(f: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Só transformações ESTRUTURAIS (largo -> longo, datas, chaves). Ver docs/fase1_origem.md."""
    s, pr, r, c = f["sales"], f["precos"], f["reposicoes"], f["taloes"]
    s = s.assign(release_date=pd.to_datetime(s["release_date"], format="%Y-%m-%d"))

    # produto: atributos de sales.csv; ids só presentes noutros ficheiros sem atributos
    prod = (s.drop_duplicates("external_code")
             .rename(columns={"external_code": "produto_id", "season": "estacao", "category": "categoria",
                              "color": "cor", "fabric": "tecido", "image_path": "caminho_imagem"})
             [["produto_id", "estacao", "categoria", "cor", "tecido", "caminho_imagem"]])
    prod["atributos_conhecidos"] = True
    outros = sorted((set(pr["external_code"]) | set(r["external_code"]) | set(c["external_code"]))
                    - set(prod["produto_id"]))
    prod = pd.concat([prod, pd.DataFrame({"produto_id": outros, "atributos_conhecidos": False})],
                     ignore_index=True).sort_values("produto_id")

    lojas = sorted(set(s["retail"]) | set(pr["retail"]) | set(r["retail"]) | set(c["retail"]))
    loja = pd.DataFrame({"loja_id": lojas})
    cliente = pd.DataFrame({"cliente_id": np.sort(c["customer"].unique())})

    lanc = (s[["external_code", "retail", "release_date", "restock", "indice_origem"]]
            .merge(pr[["external_code", "retail", "price"]], on=["external_code", "retail"], how="left")
            .rename(columns={"external_code": "produto_id", "retail": "loja_id",
                             "release_date": "data_lancamento", "restock": "total_reposto_reportado",
                             "price": "preco_normalizado"})
            [["produto_id", "loja_id", "data_lancamento", "preco_normalizado",
              "total_reposto_reportado", "indice_origem"]])

    def longo(df, valor):
        m = df.melt(id_vars=["external_code", "retail"], value_vars=SEMANAS,
                    var_name="semana_ciclo", value_name=valor)
        m["semana_ciclo"] = m["semana_ciclo"].astype(int)
        m = m.merge(s[["external_code", "retail", "release_date"]], on=["external_code", "retail"])
        m["semana_inicio"] = m["release_date"] + pd.to_timedelta(m["semana_ciclo"] * 7, unit="D")
        return (m.rename(columns={"external_code": "produto_id", "retail": "loja_id"})
                 .sort_values(["produto_id", "loja_id", "semana_ciclo"]))

    venda = longo(s, "unidades")
    venda["unidades"] = venda["unidades"].astype("int64")
    venda = venda[["produto_id", "loja_id", "semana_ciclo", "semana_inicio", "unidades"]]
    desc = longo(pr, "desconto")[["produto_id", "loja_id", "semana_ciclo", "semana_inicio", "desconto"]]

    repo = pd.DataFrame({
        "reposicao_id": np.arange(1, len(r) + 1),
        "produto_id": r["external_code"], "loja_id": r["retail"],
        "ano_iso": r["year"], "semana_iso": r["week"],
        "semana_inicio": _semana_iso(r["year"], r["week"]),
        "quantidade": r["qty"],
    })
    compra = pd.DataFrame({
        "linha_id": np.arange(1, len(c) + 1),
        "cliente_id": c["customer"], "loja_id": c["retail"], "produto_id": c["external_code"],
        "data_hora": pd.to_datetime(c["data"], format="%Y-%m-%d %H:%M:%S"),
        "quantidade": c["qty"],
    })
    return {"loja": loja, "produto": prod, "cliente": cliente, "lancamento_produto_loja": lanc,
            "venda_semanal_relatorio": venda, "desconto_semanal": desc, "reposicao": repo,
            "compra_cliente": compra}


def aplicar_supressao(tabelas: dict[str, pd.DataFrame],
                      clientes: frozenset[int]) -> tuple[dict[str, pd.DataFrame], int]:
    """Retira as compras e o registo dos clientes suprimidos. Corre depois de `transformar`, para o linha_id das
    outras linhas continuar a ser a linha do CSV. Devolve as tabelas e o nº de linhas de compra retiradas."""
    if not clientes:
        return tabelas, 0
    fora = tabelas["compra_cliente"]["cliente_id"].isin(clientes)
    novas = dict(tabelas)
    novas["compra_cliente"] = tabelas["compra_cliente"][~fora]
    novas["cliente"] = tabelas["cliente"][~tabelas["cliente"]["cliente_id"].isin(clientes)]
    return novas, int(fora.sum())


# ----------------------------------------------------------------------------- base de dados
def origem_tem_dados(cursor) -> bool:
    cursor.execute("SELECT to_regclass('origem.compra_cliente') IS NOT NULL")
    if not cursor.fetchone()[0]:
        return False
    cursor.execute("SELECT EXISTS (SELECT 1 FROM origem.compra_cliente)")
    return bool(cursor.fetchone()[0])


def _para_csv(df: pd.DataFrame) -> io.StringIO:
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            formato = "%Y-%m-%d %H:%M:%S" if (df[col].dt.normalize() != df[col]).any() else "%Y-%m-%d"
            df[col] = df[col].dt.strftime(formato)
        elif df[col].dtype == bool:
            df[col] = df[col].map({True: "t", False: "f"})
        elif col == "atributos_conhecidos":
            df[col] = df[col].map({True: "t", False: "f"})
    buf = io.StringIO()
    df.to_csv(buf, index=False, header=False, na_rep="", lineterminator="\n")  # \n também no Windows
    buf.seek(0)
    return buf


def copiar(cursor, tabela: str, df: pd.DataFrame) -> None:
    colunas = ", ".join(df.columns)
    sql = f"COPY origem.{tabela} ({colunas}) FROM STDIN WITH (FORMAT csv, NULL '')"
    for i in range(0, len(df), TAMANHO_BLOCO_COPY):
        cursor.copy_expert(sql, _para_csv(df.iloc[i:i + TAMANHO_BLOCO_COPY]))


def importar(cfg: Config | None = None, recriar: bool = False, manifesto: Path = MANIFESTO) -> dict[str, int]:
    """`manifesto` permite aos testes usar CSV sintéticos numa base temporária."""
    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    verificar_ficheiros_fonte(cfg)
    erros = verificar(cfg.dados_origem_dir, manifesto)
    if erros:
        raise PressupostoFalhou("CSV diferentes do manifesto: " + "; ".join(erros))
    _log("CSV originais verificados (SHA-256 = manifesto)", t0)

    engine = criar_engine(cfg.origem)
    try:
        ligacao = engine.raw_connection()
        try:
            cur = ligacao.cursor()
            if origem_tem_dados(cur) and not recriar:
                raise ImportacaoJaExiste(
                    "A base visuelle_origem já tem dados. Nada foi alterado. "
                    "Para reimportar de forma controlada use --recriar.")
            ligacao.rollback()

            fontes = ler_fontes(cfg)
            _log("CSV lidos", t0)
            validar_pressupostos(fontes)
            _log("Pressupostos estruturais validados", t0)
            tabelas = transformar(fontes)
            _log("Transformações estruturais concluídas (largo -> longo, datas, chaves)", t0)
            lista = supressao.da_config(cfg)
            tabelas, suprimidas = aplicar_supressao(tabelas, lista.clientes)
            if lista.clientes:
                _log(f"Lista de supressão: {len(lista.clientes)} clientes, {suprimidas:,d} linhas de compra retiradas", t0)

            # ---- transação única
            cur.execute("SET LOCAL statement_timeout = 0")
            if origem_tem_dados(cur) and not recriar:  # nova verificação já dentro da transação
                raise ImportacaoJaExiste("A base visuelle_origem já tem dados.")
            cur.execute("DROP SCHEMA IF EXISTS origem CASCADE")
            cur.execute((PASTA_SQL / "origem_schema.sql").read_text(encoding="utf-8"))
            for nome in TABELAS:
                copiar(cur, nome, tabelas[nome])
                _log(f"  {nome:26s} {len(tabelas[nome]):>10,d} linhas", t0)
            cur.execute((PASTA_SQL / "origem_indices.sql").read_text(encoding="utf-8"))
            _log("Chaves estrangeiras validadas e índices criados", t0)
            registos_manifesto = ler_manifesto(manifesto)
            linhas_csv = {"sales.csv": len(fontes["sales"]), "price_discount_series.csv": len(fontes["precos"]),
                          "restocks.csv": len(fontes["reposicoes"]), "customer_data.csv": len(fontes["taloes"])}
            for ficheiro, destino in ORIGEM_DAS_TABELAS.items():
                tamanho, h = registos_manifesto[ficheiro]
                cur.execute("INSERT INTO origem.importacao (ficheiro, sha256, bytes, linhas_csv, tabelas_destino) "
                            "VALUES (%s, %s, %s, %s, %s)", (ficheiro, h, tamanho, linhas_csv[ficheiro], destino))
            ligacao.commit()
            _log("Transação confirmada (COMMIT)", t0)
        except Exception:
            ligacao.rollback()
            raise
        finally:
            ligacao.close()

        with engine.connect() as c:
            c.exec_driver_sql("ANALYZE")
            c.commit()
    finally:
        engine.dispose()

    erros = verificar(cfg.dados_origem_dir, manifesto)
    if erros:
        raise PressupostoFalhou("CSV alterados durante a importação: " + "; ".join(erros))
    _log("CSV originais verificados novamente: intactos", t0)
    configurar_papel_leitura(cfg, t0)
    return {nome: len(df) for nome, df in tabelas.items()}


def configurar_papel_leitura(cfg: Config, t0: float | None = None) -> dict[str, str] | None:
    """E51: os GRANT do papel só de leitura pertencem ao esquema, que a importação acabou de recriar."""
    t0 = time.perf_counter() if t0 is None else t0
    if cfg.origem_leitura is None:
        print("AVISO: ORIGEM_LEITURA_USER não está definido: o papel só de leitura do ETL não foi configurado e o ETL "
              "lê a origem com ORIGEM_USER (ver .env.example).")
        return None
    utilizador, palavra_passe = cfg.origem_leitura
    try:
        r = configurar_leitura_origem.configurar(cfg.origem, utilizador, palavra_passe)
    except (psycopg2.Error, configurar_leitura_origem.PapelRecusado) as erro:
        raise PapelLeituraFalhou(f"a origem foi importada (COMMIT), mas o papel '{utilizador}' não ficou configurado: "
                                 f"{erro}. Corrija e corra python -m src.bootstrap.configurar_leitura_origem.") from erro
    _log(f"Papel só de leitura '{utilizador}' {r['papel']}: SELECT em {r['tabelas']} tabelas do esquema origem", t0)
    return r


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cria e povoa a base de origem visuelle_origem.")
    parser.add_argument("--recriar", action="store_true",
                        help="apaga e recria o esquema origem (numa única transação)")
    args = parser.parse_args(argv)
    try:
        contagens = importar(recriar=args.recriar)
    except ImportacaoJaExiste as erro:
        print(f"IMPORTAÇÃO RECUSADA: {erro}")
        return 2
    except PressupostoFalhou as erro:
        print(f"IMPORTAÇÃO CANCELADA (nada foi escrito): {erro}")
        return 1
    except PapelLeituraFalhou as erro:
        print(f"AVISO: {erro}")
        return 1
    print("\nImportação concluída:")
    for nome, n in contagens.items():
        print(f"  origem.{nome:26s} {n:>10,d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
