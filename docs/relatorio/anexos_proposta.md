# Montagem final — Fase C: inventário e proposta de anexos

> **Proposta para decisão do grupo** (31/10/2026). Nenhum anexo foi ainda produzido. Esta proposta usa só dados e ficheiros que existem, verificados por leitura.

## 1. Anexos previstos no índice aprovado e referências atuais

O índice aprovado prevê sete anexos:
- A. Dicionário de dados;
- B. Scripts SQL e consultas;
- C. Regras de qualidade;
- D. Resultados completos;
- E. Testes;
- F. Auditoria;
- G. Guia de instalação.

O pedido da Fase C acrescenta mapeamentos fonte-destino (STM) e BPMN.

**Referências atuais nos capítulos:**
- só o Capítulo 5 cita explicitamente um anexo: o **Anexo A** (dicionário de dados), em dois sítios;
- o Capítulo 1 (§1.6) enumera os anexos de forma genérica: "dicionário de dados, scripts, resultados completos, testes e evidências da auditoria";
- os restantes capítulos remetem para ficheiros do repositório.

Estas referências serão alinhadas com a lista final.

## 2. Proposta de anexos

**Critério geral:** entra no relatório o que um leitor precisa para verificar o trabalho sem abrir o repositório. Fica no repositório o que é extenso, repetitivo ou executável, com uma remissão clara para o caminho.

| Anexo | Conteúdo proposto no relatório | Fica no repositório | Fonte | Dimensão estimada |
|---|---|---|---|---|
| **A. Dicionário de dados** | origem: 9 tabelas, 44 colunas. Esquema `dw`: 5 dimensões, 6 factos e 7 vistas, cerca de 184 colunas. Por coluna: tipo, chave, obrigatoriedade e descrição. Esquemas `raw`, `stg`, `ml` e `ctl` (28 tabelas) só ao nível da tabela: função, grão e número de linhas | dicionário completo de todas as colunas de `raw`, `stg`, `ml` e `ctl` (cerca de 210), num ficheiro gerado do catálogo | catálogo das bases (`information_schema`), comentários SQL existentes (18 na origem; 94 no DW) e Capítulo 5 | cerca de 230 linhas de tabela + 28 |
| **B. Mapeamentos fonte-destino** | não duplicar as Tabelas 6.5–6.9, que já estão ao nível da coluna. Propõe-se uma matriz curta por fonte: ficheiro → tabela da origem → `raw` → `stg` → facto ou dimensão, com o grão e as regras de qualidade aplicadas | `docs/fase3_factos.md`, `docs/fase4_google_trends.md` | Capítulo 6 e documentação das Fases 3 e 4 | 1 tabela, cerca de 8 linhas |
| **C. Regras de qualidade e quarentena** | catálogo exato de `ctl.regra_qualidade` (Q01–Q10: código, descrição, fonte, ação, tratamento), lido da base, e contagens por regra à referência 2020-02-24 | — | `ctl.regra_qualidade`, `ctl.quarentena`, Tabela 6.10 | 2 tabelas, cerca de 10 linhas cada |
| **D. Diagramas BPMN** | as 3 figuras BPMN (6.2–6.4) em página inteira, para leitura, com a lista dos ficheiros `.bpmn` (BPMN 2.0) e o resultado do `bpmnlint` (0 problemas) | ficheiros `.bpmn` e scripts de geração | `figuras/` | 3 páginas |
| **E. Testes de aceitação** | resumo por fase e por marcador (Tabelas 8.4 e 8.5 desenvolvidas), resultados por ambiente e datas | lista completa dos 208 testes, com o que cada um verifica (folha "Testes" de `acompanhamento_projeto.xlsx`, cerca de 200 linhas) | `tests/`, `registo_progresso.md`, folha "Testes" | 2–3 tabelas |
| **F. Auditoria e validação de ponta a ponta** | verificações e resultados da auditoria interna (§1–2 de `auditoria_fase8.md`, condensados), problemas e correções (§3, §7), resumo da validação de ponta a ponta (âmbito, condições, comparação, diferenças técnicas) e lista dos scripts `a1`–`a7` e `e2e` | relatórios completos, scripts, registos e JSON de comparação | `docs/auditoria_fase8.md`, `docs/validacao_e2e.md`, `docs/auditoria/` | 4–5 tabelas |
| **G. Resultados completos** | `ml.avaliacao_deteccao` (40 linhas: 2 variantes × 5 modelos × 4 cortes) e `ml.comparacao_atributo` (126 linhas: 3 tipos × 3 horizontes × 7 modelos × 2 períodos), exportados só por leitura do DW de referência do ambiente de desenvolvimento | exportação CSV dos dois quadros | DW de referência (igual ao do grupo, exceto o ETS na 3.ª casa decimal, conforme a auditoria) | 2 tabelas; a segunda com 126 linhas |
| **H. Guia de instalação e execução** | requisitos, arranque, sequência de comandos do README, verificações, testes e tempos medidos; variáveis de configuração com **valores substituídos por marcadores** | `README.md`, `.env.example` | README e documentação da Fase 0 | 2–3 páginas |
| **I. Inventário de scripts e consultas** (substitui "B. Scripts SQL" do índice) | lista dos 11 ficheiros SQL do DW, 2 da origem, 6 de consultas dos dashboards e dos módulos Python principais: função e número de linhas. **Sem código integral** (cerca de 1 700 linhas de SQL) | todo o código | repositório | 1–2 tabelas |

A letra B passa a ser usada pelos mapeamentos. Se o grupo preferir a ordem do índice aprovado, a letra de cada anexo ajusta-se sem mudar o conteúdo.

## 3. Exclusões

| Excluído | Motivo |
|---|---|
| CSV originais e qualquer extrato de dados por linha | redistribuição não confirmada (Capítulo 2); dados individuais |
| Identificadores de clientes (valores de `cliente_id`) | dados pseudonimizados de pessoas (ver a decisão D8) |
| `.env`, palavras-passe por omissão, credenciais do Metabase | segredos; no guia, só marcadores |
| Registos completos de execução (`log_e2e.txt`, etc.) | extensos; ficam no repositório |
| Ficheiros do NextByte | redistribuição não autorizada |
| `docs/contexto_novo_chat.md`, `docs/proposta_tecnica.md` (substituída), diagramas intermédios `modelo_dw_fase2–6`, `.mmd` antigos dos BPMN | documentos de trabalho, não evidência final |

## 4. Decisões em aberto

| # | Decisão | Proposta |
|---|---|---|
| **D1** | Descrição das colunas do dicionário: só 112 colunas e tabelas têm comentário SQL | usar o comentário SQL ou a descrição já escrita no Capítulo 5 e na documentação das fases. Quando não houver nenhuma, escrever uma descrição curta derivada do nome e do código, marcada para revisão, **ou** deixar "—". Recomenda-se a primeira opção, com revisão do grupo |
| **D2** | STM: matriz curta (Anexo B) ou nenhum anexo, só remissão para as Tabelas 6.5–6.9 | matriz curta |
| **D3** | Regras de qualidade: anexo próprio (C), apesar de a Tabela 6.10 já ter as regras e os resultados | anexo curto com o texto exato do catálogo da base, que a Tabela 6.10 resume |
| **D4** | BPMN em página inteira no anexo (D), repetindo as Figuras 6.2–6.4 | sim, só por legibilidade, sem nova numeração de figura |
| **D5** | Testes: resumo no relatório e lista completa no repositório, **ou** lista completa dos 208 testes no anexo (cerca de 8 páginas) | resumo no relatório; lista completa no repositório |
| **D6** | Resultados: os 126 + 40 linhas completos, **ou** só as linhas já discutidas | completos (é o que o índice prevê); cerca de 4 páginas |
| **D7** | Substituir "B. Scripts SQL (01–11) e consultas (01–06)" por um inventário sem código (I) | sim |
| **D8** | **Identificadores de clientes no texto do relatório.** O Capítulo 6 (Tabela 6.5, linha de `cliente_anomalo`) e a revisão da Fase A citam os 3 identificadores dos clientes anómalos. Também aparecem na documentação interna (`decisoes.md` I37, `fase1_origem.md`, `fase3_factos.md`) e no código | no relatório e na revisão da Fase A, substituir por "3 clientes com volume anómalo, numa lista fechada no código (I37)". Na documentação interna e no código, manter (é a regra implementada), mas confirmar se o repositório vai ser entregue ou partilhado |
| **D9** | Onde guardar os anexos | `docs/relatorio/anexos/`, um ficheiro por anexo, com os ficheiros extensos gerados (dicionário completo, CSV dos resultados) ao lado |
| **D10** | Alinhar as referências nos capítulos | Capítulo 1 (§1.6) com a lista final; Capítulo 5 mantém o "Anexo A"; acrescentar remissões curtas onde ajudam: Cap. 6 → B, C, D; Cap. 7 → G; Cap. 8 → E, F, H, I |

Nenhuma destas decisões implica alterar código, bases, modelos ou dashboards. Os dados dos anexos A, C e G serão lidos com ligações só de leitura.
