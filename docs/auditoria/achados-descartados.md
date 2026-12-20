# Achados descartados e reclassificados (auditoria de 2026-11-08)

> Nota de 14/12/2026: formulação revista para a voz do grupo (sem atribuição individual de trabalho); o conteúdo técnico não mudou.

Cada achado de severidade Média ou superior foi revisto por um revisor independente que tentou refutá-lo com evidência do repositório, aplicando três lentes: refutação (já está tratado? é falso? não é exigido?), severidade (inflacionada ou subestimada face ao enunciado e ao prazo) e evidência (cada referência aberta e confirmada). Os revisores trabalharam por lotes (12, 12 e 5 achados) e reviram também as 9 hipóteses.

## 1. Achados refutados na verificação adversarial

**Nenhum.** Os 29 achados de severidade Média ou superior resistiram à refutação: 6 foram confirmados tal como estavam e 23 foram confirmados nos factos mas reformulados (secção 2).

## 2. Achados reformulados ou reclassificados pela revisão

| ID | Severidade proposta | Severidade final | Motivo principal da revisão |
|---|---|---|---|
| A1-01 | Média | Baixa | As referências confirmam-se (15 ficheiros em docs/auditoria; 981 linhas de código em docs/), com duas correções: a tabela do cap. 8 está nas linhas 247-248 (não 246-247) e a nota de registo_progresso.md está na linha 23 (não 29) e situa o ficheiro «no projeto ESD», fora do repositório, pelo que não é uma ligação partida. A co… |
| A1-03 | Média | Baixa | Confirmam-se os 4 ficheiros e as linhas (guarda.sh:6,7,13,22; juntar_capturas.py:5-6; contexto_novo_chat.md:34 e :606; validacao_e2e.md:29) e a ausência de caminhos absolutos em src/, tests/ e database/. Mas validacao_e2e.md:29 documenta que a validação correu numa cópia isolada nesse caminho, a afirmação de reprodução (valid… |
| A2-03 | Média | Baixa | As referências confirmam-se: playwright, pypdf, PIL e matplotlib importados, pdftotext/pdftoppm chamados por subprocess, node_modules/bpmn-js sem package.json, e montar.py só escreve o .md (linhas 51-52) apesar de o docstring anunciar HTML, PDF e DOCX; nenhuma destas ferramentas é mencionada na documentação. Contudo, o enunci… |
| A4-01 | Média | Baixa | Confirma-se: 1 commit, 0 tags, «230 files changed, 32163 insertions(+)». Mas o enunciado (§4) só pede o envio do relatório por e-mail, o relatório explica o processo que gerou este histórico (desenvolvimento no ambiente do assistente, validação e aprovação pelo grupo, sincronização por SHA-256: cap3_planeamento.md:65-69; regi… |
| A4-02 | Média | Baixa | git check-ignore confirma: data/sources/sales.csv é ignorado, mas data/sources/visuelle2/sales.csv, ficheiros .zip e .jpg, data/raw/, docs/relatorio/figuras/node_modules/ e montagem/corpo.html não o são. Porém o procedimento documentado nunca põe dados dentro do repositório (data/sources/README.md:3-4; H_guia_instalacao.md:11… |
| A5-01 | Alta | Média | Todas as referências citadas existem e dizem o que o achado afirma; git grep confirma 0 ocorrências de «ZAZA», 0 de «idealiz» em docs/ e README, e 28 ficheiros/71 linhas com «Nuna Lie» (30 dessas linhas nos dois consolidados). A severidade Alta está inflacionada: é uma alteração decidida pelo grupo (CLAUDE.md:8) ainda por exe… |
| A5-02 | Média | Baixa | As linhas citadas confirmam-se (README.md:10; registo_progresso.md:5 e :471; contexto_novo_chat.md:5-6; auditoria_fase8.md:4; verificacao_visual.md:3), e o próprio registo_progresso.md:463 regista capítulos aprovados, o que contradiz o seu cabeçalho. É desatualização documental corrigível em minutos; o relatório segue por e-m… |
| A5-03 | Média | Baixa | Os factos confirmam-se: das sete localizações só docs/decisoes.md existe, com tabelas de três e quatro colunas (linhas 8 e 51). Contudo, o CLAUDE.md diz «Se não existir, usa a checklist da secção 3 e pede o PDF» e «Se estas pastas não existirem, cria-as», e a secção 11 declara que a implementação foi feita antes destas regras… |
| A6-10 | Média | Baixa | As divergências confirmam-se: 665 285 clientes e talões até 24/06/2021 (contexto_novo_chat.md:89), série comum de Google Trends com 220 semanas × 96 termos (:92), meteorologia excluída (decisoes.md:19; contexto_novo_chat.md:131) e 0 ocorrências de smape, rmse, prophet, lightgbm e sarima em src/. Mas CLAUDE.md:103, :108 e :119… |
| B-02 | Média | Baixa | Os factos confirmam-se (evidencias/pip-freeze.txt; requirements.txt:5-21; versões validadas só em prosa em registo_progresso.md:243-244; CLAUDE.md:95; postgres:16 em docker-compose.yml:16,37), e a pré-versão entrou porque formulaic exige «wrapt>=1.17.0rc1» (pip-install.out:47-48). Mas evidencias/reconciliacao-fase8.md mostra … |
| B-03 | Média | Baixa | Os tempos de comandos.tsv confirmam-se, mas o título compara a bateria rápida com «4–7 min», valor que não encontrei na documentação: o registado é 20 min 38 s (H_guia_instalacao.md:162; cap8:141) e os 7 min 15 s de validacao_e2e.md:49 são o pipeline. A Tabela H.2 indica o ambiente de cada tempo, e as medições da auditoria sã… |
| B-04 | Média | Baixa | Confirmam-se os 9 módulos com CFG = carregar_config() ao nível do módulo, o ConfigError de src/config.py:103-110, os marcadores de pytest.ini:5-10 e a duração da bateria. Mas a afirmação de que não há bateria independente dos dados reais é inexata: test_fase4_google_trends.py:63-117 e test_fase5_analise.py:61-147 testam trans… |
| B-05 | Média | Baixa | A evidência da API confirma-se (1 utilizador, grupos Administrators e All Users, 0 alertas, 0 subscrições, sem SMTP) e seguranca() em provisionar.py:235-247 restringe em bloco os grupos não administradores. Mas o entregável 4 pede identificar e caracterizar perfis e associá-los aos processos, o que cap4_requisitos.md faz (Tab… |
| B-06 | Média | Baixa | Confirmam-se name: visuelle, os container_name fixos e as portas 5434/5433, com duas referências deslocadas: os container_name estão em docker-compose.yml:17,38,59 (36 e 56 são as chaves dos serviços) e as portas em .env.example:10,17 (não 11,18). O CLAUDE.md:92 pede portas configuráveis via .env e nome de projeto Compose pró… |
| C1-01 | Alta | Média | As referências confirmam-se: «big data» só surge em dois documentos internos (contexto_novo_chat.md:42 e proposta_tecnica.md:369, este marcado como substituído) e há 0 ocorrências de 5 V, velocidade, variedade ou veracidade nos capítulos, anexos e bibliografia; os números de volume conferem com o DW (1801 MB; 3 150 684 linhas… |
| C1-03 | Média | Baixa | Confirma-se que o ficheiro não existe, que auditoria_fase8.md §6 (linhas 210-230, não 210-229) marca como pendentes capítulos já aprovados e que a proposta técnica está marcada como substituída. Mas «nenhum completo» ignora o que o relatório já faz: cap1 §1.6 liga os pontos do enunciado aos capítulos, cap4:197 remete o estado… |
| C2b-01 | Alta | Média | Os excertos confirmam-se (cap5:40 e :59, D3, D9, D10, cap9:55 e :148-149). Mas «sem desenho nem alternativas» é exagerado na parte das alternativas: a D3 exclui de propósito bases não relacionais e processamento distribuído (repetido em cap8:68), D9/D10 registam as exclusões e o cap. 9 lista imagens e outra fonte externa como… |
| C2b-03 | Alta | Média | O núcleo confirma-se: cap8:52 admite que não houve comparação formal e não há qualquer menção a ARIMA/SARIMA, Prophet, LightGBM ou XGBoost em cap7–cap9, decisoes.md ou proposta_tecnica.md. Mas o achado generaliza demais: o cap. 7 avalia vários modelos contra o sazonal ingénuo e o ingénuo da categoria (cap7:119-127, 175-216), … |
| C2b-04 | Média | Baixa | Confirma-se o alvo log(intensidade + 0,05) (cap7:145) e a falta, no relatório, de um exemplo de conversão em quantidades. Mas «nem porque não há previsão em unidades por categoria» é refutado por cap7:37-39 (somar talões misturaria procura e tamanho do sortido), o alvo da previsão é o próprio indicador do §7.1 e o modelo por … |
| D-01 | Média | Média | O código citado confirma-se (importar_origem.py:60-67; extract_origem.py:78-84) e as medições também: o máximo de 1 439 MB do Python aparece às 21:17:41, dentro da carga inicial dos factos (iniciada às 21:15:05, 411 s), e a análise demorou 742 s. O título é, porém, impreciso: o relatório não se limita à frase de cap. 2:37 — d… |
| H-01 | Média | Média | Os excertos de código e do cap. 7 confirmam-se, mas o impacto declarado é falso numa parte: a precisão e o recall (cobertura) dos alertas por produto estão medidos e publicados por corte (cap. 7:297-312; 02_deteccao_precoce.sql:80-81), como a própria evidência m4-provisionar mostra, e o recálculo no DW dá 125/333 = 37,5% e 12… |
| I-01 | Média | Baixa | Os factos confirmam-se (OBJETOS_LEITURA sem dim_loja, fact_reposicao nem fact_compra; nenhuma consulta agrega por loja), mas o achado omite que a ausência é uma decisão de âmbito declarada em dois capítulos e que, pela definição do próprio relatório (Tabela 4.1), a informação de que o perfil precisa são previsões e alertas, q… |
| N-01 | Alta | Alta | Os factos citados confirmam-se (1 commit; uso «substancial» de IA declarado em 3.2), mas o enunciado não diz que os cinco membros têm de defender qualquer decisão — a secção 4 só trata da entrega por e-mail —, pelo que essa exigência deve ser atribuída às regras do grupo. Um único commit é, por si, um instantâneo pub… |

O texto reformulado de cada achado está na secção 5 do relatório, junto do achado.

## 3. Candidatos a achado descartados pelo auditor ao verificar a evidência

Antes da revisão adversarial, a auditoria descartou estes candidatos porque a evidência não os sustentava:

| Candidato | Porque foi descartado | Evidência |
|---|---|---|
| «Uma execução de `main_analise` interrompida deixa um registo `em_curso` órfão em `ctl.execucao`» (rascunho B-07) | o estado era transitório: a execução 27 estava em curso quando foi observada e terminou com `sucesso`; não ficou nenhum registo preso, e `verificar_fase4`/`verificar_fase5` do repositório verificam precisamente que não há execuções presas | consulta só de leitura: `select estado, count(*) from ctl.execucao` → `sucesso 39`, 0 `em_curso`; `ctl.erro` vazio |
| «19 lojas aparecem nos talões mas não nas reposições nem no relatório, e as suas vendas ficam fora dos indicadores» | impacto desprezável: 252 linhas de talão e 254 unidades, 0,01% do total | consulta só de leitura à base de origem (lojas 34, 70, 71, 97, 98, 111–128) |
| «O teste `test_anomalia_sinaliza_marco_de_2020` falha» | falha provocada pelo próprio auditor: duas cópias concorrentes do teste, uma apagou a base temporária da outra; repetido sozinho, passou em 394 s | `evidencias/c5-completo-concorrente.out`; `comandos-executados.md` (notas) |
| «Os dados de 2020–2022 contaminam o DW» | o pipeline só carrega até à data de referência (2020-02-24); talões posteriores e reposições até 2022 ficam na origem | `fact_compra` com 0 linhas `fora_periodo`; watermarks a 2020-02-24 |

## 4. Hipóteses que a revisão alterou

| Hipótese | Avaliação inicial do auditor | Estado final | Motivo |
|---|---|---|---|
| H5 | Refutada | Parcial | o numerador do momentum e da aceleração usa os talões de todos os pares (limitação I72) e o sell-through não é métrica de tendência; coerência de critério com H3, H6 e H9 |
| H4, H6, H9 | Confirmada | Confirmada (reformulação corrigida) | H4: a decisão já está justificada em D6 e nos cap. 1, 6 e 9; H6: a meteorologia não é classificada no repositório; H9: as reviews nunca foram consideradas no repositório (0 ocorrências de «Amazon») |

