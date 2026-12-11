"""Exporta do DW, só para leitura, os resultados do Anexo G (achado REL2-07).

Cada tabela `ml` de resultados sai com `\\copy (SELECT …) TO STDOUT WITH CSV HEADER`, pelo `psql` do contentor do DW,
para dois sítios:

* `docs/relatorio/anexos/repositorio/G_*.csv`: os CSV com precisão total, no repositório;
* `docs/relatorio/anexos/G_dados.typ`: os mesmos CSV em blocos de texto, que o Anexo G lê com `csv()` (tabelas
  arredondadas) e anexa ao PDF. Os `.csv` soltos não chegavam ao compilador: `src.utils.relatorio compilar` só copia
  os `.typ` e as imagens, e o zip para o typst.app só leva `.typ`.

Só lê: nenhuma consulta escreve, e o utilizador é o do DW porque o papel do Metabase não vê o esquema `ml`.
Ficam de fora a coluna técnica `execucao_id` (as execuções de origem vão para `G_dados.typ`) e qualquer dado
individual de clientes (as tabelas são agregadas por produto, atributo, corte ou origem).

Uso, na raiz do repositório, com a stack a correr: `python docs/relatorio/anexos/gerar_anexo_g.py`
(opções: `--contentor`, `--utilizador`, `--base`; por omissão visuelle-postgres_dw-1, dw, visuelle_dw).
"""
from __future__ import annotations

import argparse
import re
import subprocess
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ANEXOS = RAIZ / "docs" / "relatorio" / "anexos"
REPOSITORIO = ANEXOS / "repositorio"
MODULO_TYPST = ANEXOS / "G_dados.typ"

ORDEM_VARIANTE = ("CASE variante WHEN 'oficial' THEN 1 WHEN 'lancamento_mais_0' THEN 2 "
                  "WHEN 'retroativo_2018' THEN 3 ELSE 4 END")
COMPARACAO = ("periodo, tipo, horizonte, modelo_codigo, {nome}n, n_origens, mae, mae_b0_puro, ganho_vs_b0_puro, "
              "ganho_vs_b0_const, ic95_inf, ic95_sup, mase, wape, vies, smape, rmse")
NOMES_MODELOS = "(SELECT DISTINCT codigo, nome FROM dw.dim_modelo) m"

# (ficheiro, tabela de origem, consulta): a ordem das linhas é a das tabelas do anexo.
CONSULTAS = (
    ("G_avaliacao_deteccao.csv", "ml.avaliacao_deteccao",
     "SELECT variante, modelo_codigo, data_corte, n_treino, n_teste, wape, spearman, prec_top10, smape, rmse "
     f"FROM ml.avaliacao_deteccao ORDER BY {ORDEM_VARIANTE}, data_corte, modelo_codigo"),
    ("G_comparacao_atributo.csv", "ml.comparacao_atributo",
     f"SELECT {COMPARACAO.format(nome='m.nome, ')} FROM ml.comparacao_atributo c "
     f"LEFT JOIN {NOMES_MODELOS} ON m.codigo = c.modelo_codigo ORDER BY periodo, tipo, modelo_codigo, horizonte"),
    ("G_comparacao_reviews.csv", "ml.comparacao_reviews",
     f"SELECT {COMPARACAO.format(nome='')} FROM ml.comparacao_reviews "
     "ORDER BY periodo, tipo, modelo_codigo, horizonte"),
    ("G_antecedencia_deteccao.csv", "ml.antecedencia_deteccao",
     "SELECT modelo_codigo, n_cortes, n_top10, n_alertas, n_verdadeiros, precisao_alertas, cobertura_alertas, "
     "prec_top10_modelo, prec_top10_vendas_d14, antecedencia_equivalente_dias FROM ml.antecedencia_deteccao "
     "ORDER BY modelo_codigo"),
    ("G_curva_espera_deteccao.csv", "ml.curva_espera_deteccao",
     "SELECT dias_espera, n_cortes, precisao_media FROM ml.curva_espera_deteccao ORDER BY dias_espera"),
    ("G_persistencia_alertas.csv", "ml.persistencia_alertas",
     "SELECT tipo, direcao, n_alertas, n_avaliaveis, n_persistentes, taxa_persistencia, taxa_base, lift "
     "FROM ml.persistencia_alertas ORDER BY CASE tipo WHEN 'categoria' THEN 1 WHEN 'cor' THEN 2 "
     "WHEN 'tecido' THEN 3 ELSE 4 END, direcao DESC"),
    ("G_robustez_deteccao.csv", "ml.robustez_deteccao",
     "SELECT periodo, modelo_a, modelo_b, metrica, n_cortes, n_teste, media_a, media_b, diferenca, ic95_inf, "
     "ic95_sup, cortes_a_melhor, replicas, semente FROM ml.robustez_deteccao "
     "ORDER BY periodo, modelo_a, modelo_b, CASE metrica WHEN 'wape' THEN 1 WHEN 'spearman' THEN 2 ELSE 3 END"),
    ("G_robustez_leitura.csv", "ml.robustez_leitura",
     "SELECT hipotese, periodo, regra, resultado, detalhe FROM ml.robustez_leitura ORDER BY periodo, hipotese, regra"),
)


def psql(args: argparse.Namespace, comando: str) -> str:
    cmd = ["docker", "exec", "-e", "PGCLIENTENCODING=UTF8", args.contentor, "psql", "-X", "-q",
           "-v", "ON_ERROR_STOP=1", "-U", args.utilizador, "-d", args.base, "-c", comando]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"psql falhou ({r.returncode}): {r.stderr.decode('utf-8', 'replace')}")
    return r.stdout.decode("utf-8").replace("\r\n", "\n")


def exportar(args: argparse.Namespace, consulta: str) -> str:
    return psql(args, f"\\copy ({consulta}) TO STDOUT WITH CSV HEADER")


def cadeia_typst(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def bloco_typst(texto: str) -> str:
    maior = max((len(m) for m in re.findall(r"`+", texto)), default=0)
    cerca = "`" * max(3, maior + 1)
    return f"{cerca}csv\n{texto.rstrip(chr(10))}\n{cerca}"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--contentor", default="visuelle-postgres_dw-1")
    p.add_argument("--utilizador", default="dw")
    p.add_argument("--base", default="visuelle_dw")
    args = p.parse_args()

    blocos, origens = [], []
    for ficheiro, tabela, consulta in CONSULTAS:
        texto = exportar(args, consulta)
        (REPOSITORIO / ficheiro).write_text(texto, encoding="utf-8", newline="\n")
        blocos.append(f"  {cadeia_typst(ficheiro)}: {bloco_typst(texto)}.text,")
        linhas = texto.count("\n") - 1
        print(f"{ficheiro}: {linhas} linhas de {tabela}")
    # Execuções que produziram as linhas exportadas (rastreabilidade: ctl.execucao).
    uniao = " UNION ".join(f"SELECT '{t}' AS tabela, execucao_id FROM {t}" for _, t, _ in CONSULTAS)
    execucoes = exportar(args, (
        f"SELECT u.tabela, e.execucao_id, e.etapa, e.data_referencia, to_char(e.inicio AT TIME ZONE 'UTC', "
        f"'YYYY-MM-DD HH24:MI') AS inicio_utc FROM ({uniao}) u JOIN ctl.execucao e USING (execucao_id) "
        f"GROUP BY 1, 2, 3, 4, 5 ORDER BY 1, 2"))
    origens.append(f"  \"execucoes.csv\": {bloco_typst(execucoes)}.text,")
    modulo = (
        "// Gerado por docs/relatorio/anexos/gerar_anexo_g.py: não editar à mão (ADR-0022).\n"
        "// Exportação só de leitura do DW (\\copy … TO STDOUT WITH CSV HEADER). Os mesmos CSV estão em\n"
        "// anexos/repositorio/; aqui ficam em blocos de texto para chegar ao compilador.\n"
        f"#let exportacao = (data: {cadeia_typst(date.today().isoformat())}, base: {cadeia_typst(args.base)})\n"
        "#let csvs = (\n" + "\n".join(blocos + origens) + "\n)\n"
    )
    MODULO_TYPST.write_text(modulo, encoding="utf-8", newline="\n")
    print(f"{MODULO_TYPST.relative_to(RAIZ).as_posix()} ({MODULO_TYPST.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
