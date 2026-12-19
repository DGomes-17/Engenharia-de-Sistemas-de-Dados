"""Gera os dados do Anexo I (inventário de scripts e consultas) a partir do repositório (achados REL2-08 e TST-07).

Lista todos os ficheiros SQL de `database/` e todos os módulos Python de `src/` que o Git conhece (`git ls-files`),
com o número de linhas físicas (contagem de `\\n`, mais 1 se a última linha não terminar em `\\n`; o
`Measure-Object -Line` do PowerShell dá menos, porque não conta as linhas vazias). Nas consultas dos dashboards conta
também os cartões, com o mesmo leitor que o provisionamento do Metabase usa (`src.metabase.consultas`).

A função de cada ficheiro vem do dicionário FUNCAO, escrito à mão a partir do cabeçalho de cada ficheiro. Um ficheiro
novo sem entrada no dicionário entra com a 1.ª linha do cabeçalho e o script avisa, para que se escreva uma descrição.
Os `__init__.py` vazios ficam de fora; os que têm código entram.

Escreve `docs/relatorio/anexos/I_dados.typ` (um CSV num bloco de texto, que o Anexo I lê com `csv()`).
Uso, na raiz do repositório: `python docs/relatorio/anexos/gerar_anexo_i.py`.
"""
from __future__ import annotations

import ast
import csv
import io
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
MODULO_TYPST = RAIZ / "docs" / "relatorio" / "anexos" / "I_dados.typ"

FUNCAO = {
    # SQL da origem e do DW (aplicados por ordem numérica: importar_origem.py e criar_dw.py)
    "database/sources/origem_schema.sql": "esquema da base de origem (sistema operacional simulado): tabelas e chaves primárias",
    "database/sources/origem_indices.sql": "chaves estrangeiras e índices da origem, aplicados depois da carga em massa",
    "database/dw/01_esquemas.sql": "esquemas (camadas) do DW: `raw`, `stg`, `dw`, `ml`, `ctl`",
    "database/dw/02_ctl.sql": "controlo de execuções, _watermarks_, quarentena e catálogo das regras de qualidade",
    "database/dw/03_raw.sql": "aterragem (`raw`) das extrações para as dimensões",
    "database/dw/04_stg.sql": "preparação transitória (`stg`) das dimensões",
    "database/dw/05_dimensoes.sql": "as 5 dimensões e os membros especiais",
    "database/dw/06_factos_internos.sql": "factos internos (talões, reposições, relatório de vendas), com `raw` e `stg`",
    "database/dw/07_google_trends.sql": "fonte externa Google Trends (`raw`, `stg`, facto, registo do ficheiro externo)",
    "database/dw/08_factos_analiticos.sql": "factos analíticos: `fact_tendencia_atributo`, `fact_previsao`",
    "database/dw/09_ml.sql": "camada analítica `ml` (tabelas regeneráveis)",
    "database/dw/10_vistas.sql": "vista de avaliação dos modelos e tabela de comparação com IC",
    "database/dw/11_vistas_bi.sql": "vistas para os dashboards (acesso do Metabase)",
    "database/dw/12_reviews.sql": "reviews (Fase 9): regras Q11–Q13, `raw`, `stg`, `fact_opiniao_atributo`, vista e `ml.comparacao_reviews`",
    "database/dw/13_avaliacao_alertas.sql": "avaliação dos alertas (D-03): antecedência, curva de espera e persistência",
    "database/dw/14_metricas_smape_rmse.sql": "sMAPE e RMSE nas tabelas de avaliação e nas vistas (D-09)",
    "database/dw/15_vista_loja_semana.sql": "vista agregada loja × semana para o planeamento e a reposição (D-12)",
    "database/dw/16_robustez_e_correcoes.sql": "robustez da deteção precoce (`ml.robustez_*`) e comentários corrigidos (auditoria final)",
    "database/dw/17_comentario_google_trends.sql": "comentário corrigido da escala do Google Trends (verificação final)",
    "database/dw/18_operacao_monitorizacao_e_lojas.sql": "operação e monitorização (ADR-0025): vistas das execuções a rever (RO7) e da monitorização dos modelos (RM7); `dw.vw_loja_semana` com os produtos vendidos em alerta",
    # Consultas dos dashboards (um ficheiro por dashboard)
    "database/queries/01_tendencias_atributo.sql": "1 --- tendências por categoria, cor e tecido (RSD1)",
    "database/queries/02_deteccao_precoce.sql": "2 --- deteção precoce: produtos promissores (RSD2)",
    "database/queries/03_previsoes_vs_observado.sql": "3 --- previsões versus valores observados (RSD3)",
    "database/queries/04_avaliacao_modelos.sql": "4 --- avaliação e comparação dos modelos (RSD4)",
    "database/queries/05_vendas_google_trends.sql": "5 --- vendas e interesse de pesquisa, comparação descritiva (RSD5)",
    "database/queries/06_qualidade_dados.sql": "6 --- qualidade dos dados e quarentena (RSD6)",
    "database/queries/07_lojas.sql": "7 --- planeamento e reposição por loja (RSD7, D-12)",
    # Python
    "src/config.py": "configuração central (`.env` e variáveis de ambiente)",
    "src/main_etl.py": "orquestrador do ETL: etapas, modos, transações por fonte, retoma",
    "src/main_analise.py": "orquestrador da análise: tendências, deteção, sensibilidade, previsão",
    "src/main_microlotes.py": "micro-lotes semanais numa base de demonstração (Fase 10, D-02)",
    "src/agendamento.py": "agendamento semanal dos micro-lotes e aviso de execuções a rever (RO7, ADR-0025)",
    "src/bootstrap/importar_origem.py": "criação e povoamento da origem a partir dos 4 CSV internos",
    "src/bootstrap/criar_dw.py": "criação ou atualização da estrutura do DW (recusa scripts já aplicados que mudaram)",
    "src/bootstrap/configurar_metabase.py": "papel só de leitura e base de metadados do Metabase",
    "src/bootstrap/configurar_mongo.py": "utilizadores, coleções e índices do MongoDB das reviews (Fase 9)",
    "src/bootstrap/configurar_leitura_origem.py": "papel só de leitura na origem relacional, idempotente (E51)",
    "src/bootstrap/importar_reviews.py": "carga das reviews no MongoDB, com manifesto e janela do Visuelle (Fase 9)",
    "src/etl/extratores/extract_origem.py": "extração da origem (só leitura)",
    "src/etl/extratores/extract_gtrends.py": "extração do Google Trends, com cópia datada",
    "src/etl/extratores/extract_reviews.py": "extração das reviews a partir do MongoDB (Fase 9)",
    "src/etl/extratores/extract_raw.py": "extração a partir da camada `raw` de um DW, para reprocessar sem a origem nem o MongoDB, com a lista de supressão (E50)",
    "src/etl/transforms/transform_dimensoes.py": "transformações das dimensões",
    "src/etl/transforms/transform_compras.py": "transformação dos talões",
    "src/etl/transforms/transform_relatorio.py": "transformação do relatório de vendas",
    "src/etl/transforms/transform_reposicoes.py": "transformação das reposições",
    "src/etl/transforms/transform_gtrends.py": "transformação do Google Trends",
    "src/etl/transforms/transform_reviews.py": "filtro de vestuário, correspondência de atributos e agregação das reviews (Fase 9)",
    "src/etl/transforms/validacoes.py": "regras de qualidade (catálogo `ctl.regra_qualidade`)",
    "src/etl/loaders/loader.py": "carga no DW (`COPY`, inserção idempotente)",
    "src/analise/extracao.py": "leitura dos dados de entrada das análises",
    "src/analise/painel.py": "painel par × semana e agregados por atributo",
    "src/analise/indicadores.py": "indicadores de tendência por atributo e semana",
    "src/analise/variaveis.py": "variáveis de deteção precoce conhecidas em D+14",
    "src/analise/deteccao_precoce.py": "modelos de deteção precoce, origem móvel e métricas",
    "src/analise/artefactos.py": "artefacto do modelo de deteção precoce treinado no corte operacional (RM9)",
    "src/analise/avaliacao_alertas.py": "antecedência da deteção e persistência dos alertas (D-03)",
    "src/analise/previsao.py": "previsão da procura por atributo",
    "src/analise/avaliacao.py": "avaliação emparelhada e intervalos de confiança",
    "src/analise/catalogo_modelos.py": "catálogo dos modelos (fonte de `dim_modelo`)",
    "src/analise/experiencia_reviews.py": "experiência isolada: valor preditivo das reviews (Fase 9)",
    "src/analise/experiencia_robustez.py": "experiência isolada de robustez da deteção (cortes de 2018, IC, leituras pré-registadas)",
    "src/analise/experiencia_empresa_d14.py": "experiência isolada: o M2 contra a decisão revelada da empresa (P-10, E25)",
    "src/analise/experiencia_atributo_2018.py": "experiência isolada: previsão por atributo nas origens do 2.º semestre de 2018 (P-09, E24)",
    "src/analise/experiencia_monitorizacao.py": "experiência: monitorização retrospetiva da deriva dos modelos por atributo (P-08, RM7)",
    "src/analise/experiencia_limiares.py": "experiência descritiva: curva de limiares dos alertas no produto e no atributo (P-11, E33)",
    "src/analise/experiencia_intervalos.py": "experiência isolada: intervalos de previsão empíricos do M2, com cobertura medida (P-12, E34)",
    "src/analise/experiencia_descritivas.py": "análises descritivas do M2 e das séries por atributo, só de leitura (P-14 a P-18, E52)",
    "src/analise/viabilidade.py": "viabilidade em unidades contáveis: as contas do cap. 2 sobre os CSV do Anexo G",
    "src/metabase/__init__.py": "configuração partilhada do Metabase, com os objetos que o papel só de leitura vê",
    "src/metabase/dashboards.py": "especificação dos 7 dashboards e dos perfis (D-12)",
    "src/metabase/provisionar.py": "provisionamento do Metabase pela API REST",
    "src/metabase/consultas.py": "leitura e execução das consultas fora do Metabase (testes)",
    "src/reviews/__init__.py": "configuração do MongoDB das reviews: ligação, utilizadores e janela (Fase 9)",
    "src/utils/bd.py": "ligações às bases",
    "src/utils/controlo.py": "controlo das execuções e _watermarks_",
    "src/utils/quarentena.py": "registo na quarentena",
    "src/utils/integridade.py": "integridade dos CSV (manifesto SHA-256)",
    "src/utils/copias.py": "cópias de segurança lógicas das bases, com teste de restauro (RM8, ADR-0024)",
    "src/utils/eliminar_titular.py": "eliminação de um titular por identificador, em todas as camadas que o guardam (RC8, parte técnica)",
    "src/utils/supressao.py": "lista de supressão dos titulares eliminados, aplicada na reimportação e na extração (RC8)",
    "src/utils/verificar_reprocessamento.py": "reprocessamento a partir da `raw` numa base temporária, comparado com o DW (E50)",
    "src/utils/antes_do_commit.py": "verificação do _hook_ de pré-commit: tamanho, caminhos de dados, `.env`, caminho da pasta pessoal e testes unitários (D-08)",
    "src/utils/verificar_fase4.py": "verificação só de leitura da Fase 4",
    "src/utils/verificar_fase5.py": "verificação só de leitura da Fase 5",
    "src/utils/verificar_fase6.py": "verificação só de leitura da Fase 6",
    "src/utils/verificar_fase7.py": "verificação só de leitura da Fase 7",
    "src/utils/verificar_fase9.py": "verificação só de leitura da Fase 9 e amostra para validação",
    "src/utils/relatorio.py": "compilar, verificar e empacotar o relatório em Typst (ADR-0022)",
    "src/utils/relatorio_conversao.py": "conversão única do relatório de Markdown para Typst (ADR-0022)",
}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout


def linhas_fisicas(dados: bytes) -> int:
    return dados.count(b"\n") + (0 if not dados or dados.endswith(b"\n") else 1)


def cabecalho(caminho: str, texto: str) -> str:
    if caminho.endswith(".py"):
        doc = ast.get_docstring(ast.parse(texto)) or ""
        return doc.strip().splitlines()[0] if doc.strip() else ""
    for linha in texto.splitlines():
        if linha.startswith("--") and linha.strip("-= "):
            return linha.lstrip("- ").strip()
    return ""


def grupo(caminho: str) -> str:
    if caminho.startswith("database/queries/"):
        return "consultas"
    return "sql" if caminho.endswith(".sql") else "python"


def main() -> int:
    sys.path.insert(0, str(RAIZ))
    from src.metabase.consultas import ler_consultas

    cartoes: dict[str, int] = {}
    for c in ler_consultas().values():
        nome = Path(c.ficheiro).name
        cartoes[nome] = cartoes.get(nome, 0) + 1
    linhas, sem_descricao = [], []
    # Pela ordem em que os scripts são aplicados: a origem primeiro (esquema antes dos índices), depois o DW.
    caminhos = sorted(git("ls-files", "database", "src").splitlines(),
                      key=lambda c: (not c.startswith("database/sources/"), not c.endswith("origem_schema.sql"), c))
    for caminho in caminhos:
        if not caminho.endswith((".sql", ".py")):
            continue
        dados = (RAIZ / caminho).read_bytes()
        n = linhas_fisicas(dados)
        if caminho.endswith("__init__.py") and not dados.strip():
            continue
        funcao = FUNCAO.get(caminho)
        if funcao is None:
            funcao = cabecalho(caminho, dados.decode("utf-8"))
            sem_descricao.append(caminho)
        g = grupo(caminho)
        linhas.append({"grupo": g, "caminho": caminho, "linhas": n,
                       "cartoes": cartoes.get(Path(caminho).name, "") if g == "consultas" else "", "funcao": funcao})
    vazios = [c for c in git("ls-files", "src").splitlines() if c.endswith("__init__.py")
              and not (RAIZ / c).read_bytes().strip()]
    testes = [c for c in git("ls-files", "tests").splitlines() if re.search(r"/test_[^/]+\.py$", c)]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=("grupo", "caminho", "linhas", "cartoes", "funcao"), lineterminator="\n")
    w.writeheader()
    w.writerows(linhas)
    texto = buf.getvalue()
    maior = max((len(m) for m in re.findall(r"`+", texto)), default=0)
    cerca = "`" * max(3, maior + 1)
    commit = git("rev-parse", "--short", "HEAD").strip()
    modulo = (
        "// Gerado por docs/relatorio/anexos/gerar_anexo_i.py: não editar à mão (ADR-0022).\n"
        f"#let inventario = (data: \"{date.today().isoformat()}\", commit: \"{commit}\", "
        f"init-vazios: {len(vazios)}, ficheiros-teste: {len(testes)}, "
        f"ficheiros-teste-unitarios: {sum(1 for t in testes if '/unitarios/' in t)})\n"
        f"#let lista-codigo = {cerca}csv\n{texto.rstrip(chr(10))}\n{cerca}.text\n"
    )
    MODULO_TYPST.write_text(modulo, encoding="utf-8", newline="\n")
    total = {g: sum(x["linhas"] for x in linhas if x["grupo"] == g) for g in ("sql", "consultas", "python")}
    print(f"{len(linhas)} ficheiros; linhas: {total}; cartões: {sum(cartoes.values())}; "
          f"{len(vazios)} __init__.py vazios; {len(testes)} ficheiros de testes")
    for c in sem_descricao:
        print(f"AVISO: {c} sem descrição em FUNCAO (usado o cabeçalho); acrescente-a ao dicionário")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
