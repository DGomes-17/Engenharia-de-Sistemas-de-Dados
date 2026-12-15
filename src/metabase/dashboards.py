"""Especificação dos 7 dashboards (Fase 7; o 7.º e os perfis vêm da D-12): filtros, cartões, disposição e textos.

O SQL de cada cartão está em database/queries/NN_*.sql (chave entre parênteses retos). Esta especificação diz
só onde e como cada cartão aparece. A grelha do Metabase tem 24 colunas. Lida por src/metabase/provisionar.py.
Cada dashboard corresponde a um requisito de suporte à decisão (RSD1–RSD7, docs/fase7_metabase.md) e fica numa
coleção própria, para o acesso por perfil (PERFIS, no fim). Cada texto principal tem um bloco «Como usar» (pergunta →
ação → limite, E29), só com números já publicados no relatório.
"""
from __future__ import annotations

COLECAO = "ZAZA — Tendências e Previsão (ESD 2026/27)"
# D-04 (ADR-0017): nome da coleção até 2026-11-11. O provisionamento muda-lhe o nome, em vez de criar outra.
COLECAO_ANTIGA = "Nuna Lie — Tendências e Previsão (ESD 2026/27)"
NOME_SITE = "ZAZA — Tendências e Previsão"
BASE_METABASE = "Visuelle DW (só leitura)"
# Fase 10 (D-02): a dashboard dos micro-lotes lê a base de demonstração, numa coleção só do administrador.
COLECAO_DEMO = "Micro-lotes — demonstração da velocidade (ESD 2026/27)"
BASE_DEMO_METABASE = "Visuelle DW demo — micro-lotes (só leitura)"

# ------------------------------------------------------------------------------------------- filtros
# tipo da variável no SQL (template tag) -> tipo do filtro do dashboard
TIPOS = {"text": ("string/=", "string"), "number": ("number/=", "number"), "date": ("date/single", "date")}

FILTROS = {
    "tipo": dict(nome="Tipo de atributo", tipo="text", omissao="categoria", valores=["categoria", "cor", "tecido"]),
    "atributo": dict(nome="Atributo", tipo="text", valores="atributos"),
    "atributo_previsto": dict(variavel="atributo", nome="Atributo", tipo="text", omissao="categoria · long dress",
                              valores="atributos_previstos"),
    "atributo_gt": dict(variavel="atributo", nome="Atributo", tipo="text", omissao="categoria · long dress",
                        valores="atributos_gt"),
    "desde": dict(nome="Desde", tipo="date"),
    "ate": dict(nome="Até", tipo="date"),
    "origem_desde": dict(variavel="desde", nome="Data do alerta desde", tipo="date"),
    "origem_ate": dict(variavel="ate", nome="Data do alerta até", tipo="date"),
    "modelo_produto": dict(nome="Modelo (nível produto)", tipo="text", omissao="P_M2_TALOES",
                           valores=["P_M2_TALOES", "P_M3_TALOES_GT", "P_M0", "P_M1_GT", "P_INGENUO_CAT"]),
    "categoria": dict(nome="Categoria", tipo="text", valores="categorias"),
    "horizonte": dict(nome="Horizonte (semanas)", tipo="number", omissao=1, valores=[1, 4, 8]),
    "horizonte_opcional": dict(variavel="horizonte", nome="Horizonte (semanas)", tipo="number", valores=[1, 4, 8]),
    "modelo": dict(nome="Modelo (nível atributo)", tipo="text", omissao="A_MOMENTUM",
                   valores=["A_MOMENTUM", "A_MOMENTUM_ACEL", "A_MOMENTUM_GT", "A_GT", "A_ETS", "A_B0_CONST", "A_B0_PURO"]),
    "periodo": dict(nome="Período de origens", tipo="text", omissao="2019", valores=["2019", "2019-12-23_a_2020-02"]),
    # D-12 (dashboard 7): a semana por omissão é a de 2019-10-28, a do último lote da demonstração dos micro-lotes
    # (verificação final, D05-03: antes da correção H-02 era também a de mais alertas; hoje já não é)
    "loja": dict(nome="Loja", tipo="number", valores="lojas"),
    "semana": dict(nome="Semana (segunda-feira)", tipo="date", omissao="2019-10-28"),
}

# ------------------------------------------------------------------------------------------- visualizações
def linha(x, y, serie=None, **extra):
    return {"display": "line", "visualization_settings": {
        "graph.dimensions": [x] + ([serie] if serie else []), "graph.metrics": y if isinstance(y, list) else [y], **extra}}


def barras(x, y, serie=None, display="bar", **extra):
    # sem agrupar categorias em "Outros": cada modelo/categoria/regra aparece com o seu nome. Só vale nas barras
    # verticais: nas horizontais (display="row"), o Metabase 0.58 junta em "Outros" as linhas que não cabem na altura
    # do cartão, por isso estas ficam só para listas curtas (as regras de qualidade).
    return {"display": display, "visualization_settings": {
        "graph.dimensions": [x] + ([serie] if serie else []), "graph.metrics": y if isinstance(y, list) else [y],
        "graph.max_categories_enabled": False, **extra}}


def numero(campo=None, sufixo=None):
    vis = {"scalar.field": campo} if campo else {}
    if sufixo:                       # o valor já vem em percentagem (× 100); o Metabase só acrescenta o símbolo
        vis["column_settings"] = {f'["name","{campo}"]': {"suffix": sufixo}}
    return {"display": "scalar", "visualization_settings": vis}


TABELA = {"display": "table", "visualization_settings": {}}

# ------------------------------------------------------------------------------------------- textos
def como_usar(pergunta, acao, limite):
    """Bloco «pergunta → ação → limite» (E29). A ação é sempre «rever»: o sistema prioriza, não decide sozinho."""
    return f"**Como usar** — *Pergunta:* {pergunta} → *Ação:* {acao} → *Limite:* {limite}"


AVISO_FONTES = ("**Fontes de vendas:** os *talões* são as compras de clientes fidelizados (cartão de cliente; não são o "
                "total da empresa). O *relatório de vendas* cobre só os pares produto×loja selecionados nas 12 semanas "
                "após o lançamento. As duas fontes **nunca se somam**.")

USO_TENDENCIAS = como_usar(
    "que atributos sobem ou descem fora do normal esta semana?",
    "rever o sortido e a reposição dos atributos em alerta, a começar pelo topo da tabela da última semana.",
    "um alerta é seguido de 4 semanas desviadas no mesmo sentido 3,7 vezes (subidas) e 4,0 vezes (quedas) mais "
    "do que uma semana sem alerta; nas subidas das cores, só 1,2 vezes (2 de 13). A utilidade dos alertas para "
    "decisões não foi medida.")
TEXTO_TENDENCIAS = f"""## Tendências por categoria, cor e tecido
**Para que serve:** acompanhar a procura de cada atributo e detetar subidas ou quedas fora do normal.

{USO_TENDENCIAS}

* **Intensidade** = unidades dos talões de clientes fidelizados ÷ pares produto×loja ativos (separa a procura da quantidade de produtos à venda); só com ≥ 30 pares ativos.
* **Crescimento homólogo** compara a intensidade com a da mesma semana do ano anterior; **momentum** compara os talões dos últimos 14 dias com os mesmos 14 dias do ano anterior (escala logarítmica: 0,1 ≈ +10%). No momentum, o numerador inclui as compras de **todos** os pares do atributo e o denominador só os pares ativos (definição da análise exploratória; limitação metodológica).
* **Alerta** = z-score robusto ≥ 3 (subida) ou ≤ −3 (queda) face às 52 semanas anteriores. A tabela da última semana começa pelos alertas, depois o maior |z| e depois o crescimento homólogo.
* **Fim da série:** sem lançamentos depois de 12/2019, os pares ativos são cada vez menos e mais antigos. A intensidade pode descer só porque os pares envelhecem, e o momentum pode ficar inflacionado, porque as compras dos pares que já saíram da janela ativa pesam cada vez mais no numerador (efeitos não medidos à parte). O crescimento homólogo também reflete o envelhecimento dos pares, mas não mistura universos (numerador e denominador são dos pares ativos).

{AVISO_FONTES} Dados até à semana de 2020-02-17 (data de referência do DW: 2020-02-24). Escolha um *Atributo* do mesmo tipo do filtro *Tipo*."""

USO_DETECAO = como_usar(
    "que produtos recém-lançados merecem atenção aos 14 dias?",
    "rever a reposição dos produtos em alerta, a começar pelos de maior previsão (lista no fim).",
    "dois em cada três alertas ficam fora do top-10% real (precisão de 33,1%); em média, os produtos em alerta "
    "venderam 673 unidades no período-alvo, contra 272 nos restantes. O alerta prioriza a atenção, não decide "
    "sozinho.")
TEXTO_DETECAO = f"""## Deteção precoce: produtos promissores
**Para que serve:** aos 14 dias de vida de cada produto, prever as unidades vendidas a clientes fidelizados entre o dia 14 e o dia 83 e assinalar os produtos com aceleração forte.

{USO_DETECAO}

**Duas métricas diferentes — não as confundir:**
* **Precisão dos alertas operacionais** (33,1% no M2): o alerta usa como limiar o percentil 90 das previsões *fora da dobra* do treino (cada produto do treino previsto por um modelo que não o viu), conhecido aos 14 dias. Como as coortes de 2019 venderam mais do que o histórico, sinaliza 11,5% a 30% dos produtos por corte (não 10%); acerta menos, mas apanha cerca de 2/3 dos produtos que ficaram no top-10% real (*cobertura*).
* **Precisão top-10% de ordenação** (0,506 no M2): dos 10% com maior previsão em cada coorte, quantos ficaram no top-10% real. Só se calcula *a posteriori* (precisa das previsões da coorte inteira); mede a qualidade da ordenação do modelo.

**Validade:** coortes de **2019** (4 cortes trimestrais), as mesmas usadas na análise exploratória para escolher as variáveis e a janela de 14 dias — **não é validação independente** (resultados otimistas). O M2 (lançamento + talões dos primeiros 14 dias) foi o melhor nesses cortes; os modelos com Google Trends não melhoram de forma consistente. Nos 4 cortes de **2018**, fora da análise exploratória, o M2 continua melhor do que o M0 no WAPE, mas no top-10% não bate a regra sem modelo (ordenar pelos talões dos primeiros 14 dias). Sem lançamentos depois de 12/2019: **não há alertas atuais**. Lançamento aproximado (1.ª reposição + 7 dias); sem preços, euros nem imagens."""

USO_PREVISOES_ATR = como_usar(
    "quanto se espera vender por par ativo de um atributo nas próximas semanas?",
    "rever a reposição da semana seguinte só onde o modelo bate o sazonal ingénuo no dashboard 4.",
    "as previsões guardadas são retrospetivas (todas já com o valor observado): não há previsão para as "
    "semanas que ainda não terminaram. A conclusão com IC está no dashboard 4: a 1 semana, o momentum melhora "
    "o MAE da categoria em 12,1% nas origens de 2019, mas fica atrás do sazonal ingénuo nas origens de "
    "2019-12-23 a 2020-02.")
TEXTO_PREVISOES_ATR = f"""## Previsões vs valores observados — nível ATRIBUTO
Intensidade semanal (unidades dos talões por par ativo) prevista a **1, 4 ou 8 semanas** (filtro *Horizonte*). Cada previsão foi feita só com semanas terminadas antes da origem. A linha *Sazonal ingénuo* é a referência (mesma semana do ano anterior). Origens de 2019-01-07 a 2020-02-10; os modelos com Google Trends só existem até 2019-12-23.

{USO_PREVISOES_ATR}"""

TEXTO_PREVISOES_PROD = """## Previsões vs valores observados — nível PRODUTO
Unidades dos talões de clientes fidelizados entre o dia 14 e o dia 83 de cada produto (coortes de 2019). **Não é comparável** com o nível atributo (outra medida e outro horizonte)."""

USO_AVALIACAO = como_usar(
    "que modelo usar em cada tipo de atributo e horizonte?",
    "rever a escolha quando o IC não exclui o zero ou quando a tabela da monitorização, mais abaixo, mostra «deriva».",
    "o ganho mais claro é o do momentum na categoria a 1 semana nas origens de 2019 (12,1%, IC 95% [6,5; "
    "17,1]), que não é validação independente; nas origens seguintes ficou em −7,7%, com poucas origens e IC "
    "sem significado.")
TEXTO_AVALIACAO = f"""## Avaliação e comparação dos modelos
{USO_AVALIACAO}

**Atenção à validade:**
* **Origens de 2019:** os sinais, a referência e o conjunto de modelos foram escolhidos na análise exploratória com estas mesmas origens — **não é validação independente** (resultados otimistas).
* **Origens 2019-12-23 a 2020-02:** ficaram fora da análise exploratória, mas são poucas (8 / 5 / 1 origens a 1 / 4 / 8 semanas); os IC não têm significado.

**Resultados principais (2019):** o momentum dos talões melhora o sazonal ingénuo a 1 semana nos três tipos; o Google Trends piora; o ETS e a constante não batem a referência a 4 e 8 semanas. No período seguinte, o momentum foi **pior** a 1 e 4 semanas.

**Monitorização (RM7, só retrospetiva; regra pré-registada na P-08):** para cada modelo e horizonte, a última janela de 4 origens consecutivas com alvo observado, com o MAE do modelo contra o do sazonal ingénuo nas mesmas linhas. A marca só se lê como **deriva** nas séries em que o modelo batia a referência nas origens de 2019 com IC 95% > 0; nas outras quer dizer só que o modelo não bate a referência, o que já acontecia em 2019. Não é um teste estatístico nem compara o modelo com o seu desempenho anterior."""

TEXTO_EXPLORATORIO = """### Exploratório vs DW (validado)
| | Análise exploratória (notebooks) | DW (validado no computador do grupo) |
|---|---|---|
| Deteção M0 → M2 (WAPE) | 0,449 → 0,396 | 0,490 → **0,426** |
| Spearman M0 → M2 | 0,45 → 0,64 | 0,552 → **0,649** |
| Top-10% M0 → M2 | 0,40 → 0,47 | 0,386 → **0,506** |
| Momentum, categoria, h = 1 | +0,114 | **+0,121** |
| Sazonal ingénuo, MAE categoria h = 1 | 0,4368 | 0,4368 (mesma seleção de termos) |

Os números do exploratório usaram `release_date` e preço, excluídos dos modelos oficiais por causarem fuga de informação; servem só de comparação. O resultado do DW também não é validação independente (ver à esquerda)."""

USO_GT = como_usar(
    "o interesse de pesquisa acompanha a procura de um atributo?",
    "rever só como contexto para o marketing, nunca para prever nem para repor.",
    "na previsão por atributo, o modelo com o Google Trends ficou pior do que o sazonal ingénuo em 8 dos 9 "
    "casos (em 7, com o IC a excluir o zero).")
TEXTO_GT = f"""## Vendas e interesse de pesquisa (Google Trends) — comparação DESCRITIVA
> ⚠️ **A utilidade preditiva do Google Trends não foi demonstrada.** Na análise exploratória e nos modelos das Fases 5 e 6, juntar o Google Trends **não melhorou** (e muitas vezes piorou) as previsões. Este painel só mostra as séries lado a lado.

{USO_GT}

* O índice do Google Trends é **relativo** (0–100 dentro de cada termo), não é uma medida de vendas nem comparável entre termos, e termina em 2019-12-16.
* Talões (clientes fidelizados) e relatório de vendas são **fontes diferentes**, mostradas em gráficos separados e **nunca somadas**."""

USO_QUALIDADE = como_usar(
    "os dados desta semana entraram completos e sem falhas?",
    "rever o aviso de execuções a rever e as regras com mais problemas antes de usar os outros dashboards.",
    "as 13 regras puseram 14 631 registos em quarentena sem parar as cargas. O aviso é passivo: só se vê aqui "
    "ou no código de saída de `python -m src.agendamento --verificar`; com o DW parado, nada chega a este "
    "dashboard.")
TEXTO_QUALIDADE = f"""## Qualidade dos dados e quarentena
Problemas detetados pelo ETL (regras Q01–Q13; Q11–Q13: reviews da Amazon). Nenhum registo é perdido em silêncio: cada problema fica em quarentena com a ação aplicada (rejeitar, corrigir ou sinalizar). Os registos originais ficam no esquema de controlo, **sem acesso** a partir do Metabase.

{USO_QUALIDADE}"""

TEXTO_LIMITACOES = """### Limitações dos dados
* **Só clientes fidelizados** nos talões; o relatório de vendas é um subconjunto selecionado (não representa o total).
* **Data de lançamento e par ativo aproximados** (1.ª reposição + 7 dias; 12 semanas).
* **Pouco histórico:** só 2019 tem um ano anterior completo; avaliação de 2019 não independente.
* **DW até 2020-02-24:** sem dados da pandemia (março de 2020 testado à parte) e sem lançamentos depois de 12/2019.
* **Google Trends** até 2019-12-16, índice relativo, 3 termos sem série e 6 esparsos.
* Sem preços em euros, sem lojas georreferenciadas e sem imagens (fora do âmbito)."""


USO_LOJAS = como_usar(
    "que lojas têm mais produtos em alerta esta semana?",
    "rever a reposição desses produtos nessas lojas.",
    "dois em cada três alertas do M2 ficam fora do top-10% real (precisão de 33,1%), e o alerta é de produto, "
    "não de loja.")
TEXTO_LOJAS = f"""## Planeamento e reposição por loja
Uma linha por loja e semana (`dw.vw_loja_semana`, D-12), sem identificadores de clientes: unidades vendidas nos **talões**, unidades **repostas** e **produtos em alerta** (alerta do M2 aos 14 dias, contado nas semanas a que se refere, quando a loja vendeu ou repôs o produto).

{USO_LOJAS}

* A semana por omissão é a de 28/10/2019, a mesma da demonstração dos micro-lotes; escolha outra segunda-feira no filtro. A tabela do fundo mostra essa semana e as 4 anteriores.
* A variação compara a semana com a média das 4 anteriores da mesma loja, em percentagem (as maiores, para cima ou para baixo, primeiro).
* As **reposições** são unidades enviadas para a loja, não vendas. Acompanham os lançamentos (a 1.ª reposição marca o lançamento) e, sem lançamentos depois de 12/2019, descem no fim da série.
{AVISO_FONTES}"""

TEXTO_MICROLOTES = """## Micro-lotes: a velocidade emulada (D-02)
Esta dashboard lê a **base de demonstração** `visuelle_dw_demo`, **não** o DW principal. Cada micro-lote é uma semana de negócio: o ETL incremental extrai só a janela entre o *watermark* e a nova data de referência, e a análise recalcula as tendências e a deteção precoce.
* Avançar uma semana: `python -m src.main_microlotes --semanas 1` e depois atualizar esta página.
* Não é *streaming* nem CDC: é a mesma carga incremental por data de referência, em lotes curtos (ADR-0005)."""


def texto(conteudo, row, col, size_x, size_y):
    return dict(texto=conteudo, row=row, col=col, size_x=size_x, size_y=size_y)


def cartao(chave, row, col, size_x, size_y, filtros=(), **vis):
    return dict(chave=chave, row=row, col=col, size_x=size_x, size_y=size_y, filtros=list(filtros), vis=vis)


# As alturas dos textos cresceram com os blocos «Como usar» (E29); os cartões abaixo de cada texto descem o mesmo.
CORES_CONCLUSAO = {"melhor (IC > 0)": {"color": "#84BB4C"}, "pior (IC < 0)": {"color": "#ED6E6E"},
                   "sem diferença clara": {"color": "#A7ADB3"}, "sem IC (amostra mínima)": {"color": "#F9CF48"}}

DASHBOARDS = [
    dict(nome="1 · Tendências por categoria, cor e tecido", requisito="RSD1",
         descricao="Intensidade, crescimento, momentum e alertas de anomalia por atributo (talões de clientes fidelizados).",
         filtros=["tipo", "atributo", "desde", "ate"],
         cartoes=[
             texto(TEXTO_TENDENCIAS, 0, 0, 24, 9),
             cartao("t_ultima_semana", 9, 0, 6, 3, **numero()),
             cartao("t_atributos_cobertos", 9, 6, 6, 3, ["tipo"], **numero("Atributos com cobertura")),
             cartao("t_alertas_subida", 9, 12, 6, 3, ["tipo", "atributo", "desde", "ate"], **numero()),
             cartao("t_alertas_queda", 9, 18, 6, 3, ["tipo", "atributo", "desde", "ate"], **numero()),
             cartao("t_intensidade", 12, 0, 24, 8, ["tipo", "atributo", "desde", "ate"], **linha("Semana", "Intensidade", "Atributo")),
             cartao("t_crescimento", 20, 0, 24, 7, ["tipo", "atributo", "desde", "ate"],
                    **linha("Semana", ["Crescimento homólogo", "Momentum 14 dias"])),
             cartao("t_ranking", 27, 0, 14, 9, ["tipo"], **TABELA),
             cartao("t_anomalias", 27, 14, 10, 9, ["tipo", "atributo", "desde", "ate"], **TABELA),
         ]),
    dict(nome="2 · Deteção precoce e alertas de produtos promissores", requisito="RSD2",
         descricao="Previsão aos 14 dias das vendas (talões) até ao dia 83 e alertas de aceleração forte — nível produto.",
         filtros=["modelo_produto", "categoria", "origem_desde", "origem_ate"],
         cartoes=[
             texto(TEXTO_DETECAO, 0, 0, 24, 9),
             cartao("p_produtos", 9, 0, 5, 3, ["modelo_produto", "categoria", "origem_desde", "origem_ate"], **numero()),
             cartao("p_alertas", 9, 5, 5, 3, ["modelo_produto", "categoria", "origem_desde", "origem_ate"], **numero()),
             cartao("p_sinalizados", 9, 10, 4, 3, ["modelo_produto", "categoria", "origem_desde", "origem_ate"],
                    **numero("% sinalizados", "%")),
             cartao("p_acerto_alertas", 9, 14, 5, 3, ["modelo_produto", "categoria", "origem_desde", "origem_ate"],
                    **numero("Precisão dos alertas (%)", "%")),
             cartao("p_cobertura", 9, 19, 5, 3, ["modelo_produto", "categoria", "origem_desde", "origem_ate"],
                    **numero("Cobertura do top-10% real (%)", "%")),
             cartao("p_por_corte", 12, 0, 15, 5, ["modelo_produto"], **TABELA),
             cartao("p_metricas", 12, 15, 9, 5, ["modelo_produto"], **TABELA),
             cartao("p_alertas_categoria", 17, 0, 10, 10, ["modelo_produto", "categoria", "origem_desde", "origem_ate"],
                    **barras("Categoria", ["Em alerta", "Sem alerta"], **{"stackable.stack_type": "stacked"})),
             cartao("p_previsto_vs_real", 17, 10, 14, 10, ["modelo_produto", "categoria", "origem_desde", "origem_ate"],
                    **barras("Mês da origem", ["Em alerta", "Sem alerta"])),
             cartao("p_lista", 27, 0, 24, 10, ["modelo_produto", "categoria", "origem_desde", "origem_ate"], **TABELA),
         ]),
    dict(nome="3 · Previsões versus valores observados", requisito="RSD3",
         descricao="Previsto vs observado por atributo (1, 4 e 8 semanas) e por produto (D+14 a D+83), sempre separados.",
         filtros=["atributo_previsto", "horizonte", "modelo", "modelo_produto"],
         cartoes=[
             texto(TEXTO_PREVISOES_ATR, 0, 0, 24, 5),
             cartao("v_erro_modelo", 5, 0, 6, 3, ["atributo_previsto", "horizonte", "modelo"], **numero("MAE do modelo")),
             cartao("v_erro_b0", 5, 6, 6, 3, ["atributo_previsto", "horizonte", "modelo"], **numero()),
             cartao("v_serie", 8, 0, 24, 8, ["atributo_previsto", "horizonte", "modelo"],
                    **linha("Semana-alvo", ["Observado", "Previsto (modelo)", "Sazonal ingénuo"])),
             cartao("v_tabela", 16, 0, 24, 7, ["atributo_previsto", "horizonte", "modelo"], **TABELA),
             texto(TEXTO_PREVISOES_PROD, 23, 0, 24, 2),
             cartao("v_produto_dispersao", 25, 0, 12, 9, ["modelo_produto"],
                    **barras("Previsto (unid.)", "Observado (unid.)", display="scatter")),
             cartao("v_produto_categoria", 25, 12, 12, 9, ["modelo_produto"],
                    **barras("Categoria", ["Previsto (unid.)", "Observado (unid.)"])),
         ]),
    dict(nome="4 · Avaliação e comparação dos modelos", requisito="RSD4",
         descricao="Comparação emparelhada com o sazonal ingénuo (IC 95%), MASE, WAPE, viés, monitorização das últimas "
                   "origens e métricas da deteção precoce.",
         filtros=["tipo", "periodo", "horizonte_opcional"],
         cartoes=[
             texto(TEXTO_AVALIACAO, 0, 0, 14, 12),
             texto(TEXTO_EXPLORATORIO, 0, 14, 10, 12),
             cartao("a_resumo_validade", 12, 0, 24, 3, **TABELA),
             cartao("a_ganho_grafico", 15, 0, 12, 8, ["tipo", "periodo", "horizonte_opcional"],
                    **barras("Modelo e horizonte", "Ganho vs sazonal ingénuo", "Conclusão",
                             **{"stackable.stack_type": "stacked", "series_settings": CORES_CONCLUSAO})),
             cartao("a_mase", 15, 12, 12, 8, ["tipo", "periodo", "horizonte_opcional"],
                    **barras("Modelo", "MASE", "Horizonte")),
             cartao("a_tabela", 23, 0, 24, 9, ["tipo", "periodo", "horizonte_opcional"], **TABELA),
             cartao("a_monitorizacao", 32, 0, 24, 7, ["tipo", "horizonte_opcional"], **TABELA),     # RM7 (ADR-0025)
             cartao("a_produto", 39, 0, 24, 5, **TABELA),
         ]),
    dict(nome="5 · Vendas e Google Trends (comparação descritiva)", requisito="RSD5",
         descricao="Talões, relatório de vendas e interesse de pesquisa lado a lado. Descritivo: o Google Trends não demonstrou valor preditivo.",
         filtros=["atributo_gt", "desde", "ate"],
         cartoes=[
             texto(TEXTO_GT, 0, 0, 24, 7),
             cartao("g_termo", 7, 0, 16, 3, ["atributo_gt"], **TABELA),
             cartao("g_correlacao", 7, 16, 8, 3, ["atributo_gt", "desde", "ate"], **numero("Correlação (mesma semana)")),
             cartao("g_comparacao", 10, 0, 24, 8, ["atributo_gt", "desde", "ate"],
                    **linha("Semana", ["Intensidade (talões)", "Índice Google Trends"],
                            **{"graph.y_axis.auto_split": True,
                               "series_settings": {"Índice Google Trends": {"axis": "right"}}})),
             cartao("g_taloes", 18, 0, 12, 7, ["atributo_gt", "desde", "ate"], **linha("Semana", "Unidades (talões)")),
             cartao("g_relatorio", 18, 12, 12, 7, ["atributo_gt", "desde", "ate"], **linha("Semana", "Unidades (relatório)")),
         ]),
    dict(nome="6 · Qualidade dos dados e quarentena", requisito="RSD6",
         descricao="Aviso de execuções a rever, quarentena por regra, estado das cargas, watermarks e limitações dos dados.",
         filtros=[],
         cartoes=[
             texto(TEXTO_QUALIDADE, 0, 0, 14, 6),
             texto(TEXTO_LIMITACOES, 0, 14, 10, 10),
             cartao("q_referencia", 6, 0, 5, 4, **numero()),
             cartao("q_por_resolver", 6, 5, 5, 4, **numero("Problemas registados")),
             cartao("q_falhas", 6, 10, 4, 4, **numero("Execuções com falha")),
             cartao("q_execucoes_a_rever", 10, 0, 24, 3, **TABELA),                            # RO7 (ADR-0025)
             cartao("q_quarentena", 13, 0, 24, 6, **TABELA),
             cartao("q_quarentena_grafico", 19, 0, 12, 7, **barras("Regra", "Problemas", **{"graph.y_axis.scale": "log"})),
             cartao("q_gt", 19, 12, 6, 7, **TABELA),
             cartao("q_produtos", 19, 18, 6, 7, **TABELA),
             cartao("q_cargas", 26, 0, 16, 6, **TABELA),
             cartao("q_watermark", 26, 16, 8, 6, **TABELA),
         ]),
    dict(nome="7 · Planeamento e reposição por loja", requisito="RSD7",
         descricao="Vendas (talões), reposições e produtos em alerta por loja e semana, sem identificadores de clientes.",
         filtros=["loja", "semana", "desde", "ate"],
         cartoes=[
             texto(TEXTO_LOJAS, 0, 0, 24, 9),
             cartao("l_serie", 9, 0, 24, 8, ["loja", "desde", "ate"],
                    **linha("Semana", ["Unidades vendidas (talões)", "Unidades repostas"])),
             cartao("l_alertas", 17, 0, 12, 9, ["semana"], **TABELA),
             cartao("l_variacao", 17, 12, 12, 9, ["semana"], **TABELA),
             cartao("l_tabela", 26, 0, 24, 9, ["loja", "semana"], **TABELA),
         ]),
]

# ------------------------------------------------------------------------------------------- perfis (D-12)
# Um grupo e um utilizador de demonstração por perfil (secção 4.3 do relatório). Cada grupo vê as coleções dos
# dashboards em que o perfil é utilizador principal ou secundário (matriz perfil × RSD da secção 4.7, com o RSD7).
# A palavra-passe dos utilizadores de demonstração vem de METABASE_DEMO_PASSWORD (.env; só para desenvolvimento
# local).
PREFIXO_GRUPO = "Perfil · "
PERFIS = [
    dict(nome="Direção", email="direcao@zaza.local", requisitos=["RSD1", "RSD4"]),
    dict(nome="Gestor de categoria", email="gestor.categoria@zaza.local",
         requisitos=["RSD1", "RSD2", "RSD3", "RSD5", "RSD7"]),
    dict(nome="Planeamento e reposição", email="planeamento@zaza.local", requisitos=["RSD1", "RSD2", "RSD3", "RSD7"]),
    dict(nome="Marketing e CRM", email="marketing@zaza.local", requisitos=["RSD1", "RSD5"]),
    dict(nome="Engenheiro de dados", email="engenharia.dados@zaza.local", requisitos=["RSD6"]),
    dict(nome="Cientista de dados", email="ciencia.dados@zaza.local", requisitos=["RSD2", "RSD3", "RSD4", "RSD5", "RSD6"]),
    dict(nome="Analista de BI", email="analista.bi@zaza.local",
         requisitos=["RSD1", "RSD2", "RSD3", "RSD4", "RSD5", "RSD6", "RSD7"]),
]

# Fora de DASHBOARDS: só existe quando há base de demonstração (python -m src.metabase.provisionar --demo).
# Reutiliza consultas dos dashboards 1, 2 e 6, sem SQL novo.
DASHBOARD_DEMO = dict(
    nome="Micro-lotes (demonstração da velocidade)", requisito="D-02",
    descricao="Base de demonstração: cada micro-lote avança uma semana de negócio (ETL incremental + análise).",
    filtros=["tipo", "modelo_produto"],
    cartoes=[
        texto(TEXTO_MICROLOTES, 0, 0, 24, 4),
        cartao("q_referencia", 4, 0, 6, 3, **numero()),
        cartao("t_ultima_semana", 4, 6, 6, 3, **numero()),
        cartao("p_alertas", 4, 12, 6, 3, ["modelo_produto"], **numero()),
        cartao("p_produtos", 4, 18, 6, 3, ["modelo_produto"], **numero()),
        cartao("q_watermark", 7, 0, 10, 7, **TABELA),
        cartao("q_cargas", 7, 10, 14, 7, **TABELA),
        cartao("t_ranking", 14, 0, 12, 9, ["tipo"], **TABELA),
        cartao("p_lista", 14, 12, 12, 9, ["modelo_produto"], **TABELA),
    ])
