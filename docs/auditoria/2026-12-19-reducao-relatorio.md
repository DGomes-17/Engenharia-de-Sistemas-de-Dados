# Redução do relatório — 19/12/2026

> Revisão interna do relatório técnico (`docs/relatorio`), com apoio de IA, por decisão do grupo: tirar só o que é
> irrelevante e o que é redundante, com o nível igual ou melhor. Cada corte deixa o texto pelo menos tão claro e
> completo como antes; condensar não é apagar a explicação, e não houve meta de páginas. Ponto de partida: o commit
> `b26debd` (ramo `excelencia`). Regista os critérios, as páginas antes e depois, o que saiu e para onde foi, o que
> se rejeitou, a revisão adversarial e a verificação.

## 1. Critérios

- **Irrelevante:** o que não serve nenhum dos entregáveis 1 a 9, não explica uma decisão e não é resultado nem
  limitação do sistema. Inclui toda a preparação da defesa (decisão do grupo) e a cronologia interna do grupo:
  estados de tarefas, datas administrativas e pormenores de «como trabalhámos» que não mudam a compreensão do
  sistema.
- **Redundante:** o mesmo conteúdo em mais de um sítio. Fica no sítio canónico (o capítulo do entregável, ou o
  anexo quando é material de referência extenso); nos outros sítios passa a remissão Typst para a label que já
  existia, ou sai. O Resumo, o Abstract e a Conclusão podem sintetizar, mas não repetem tabelas nem parágrafos.
- **Processo do grupo:** fica uma síntese curta das estratégias de desenvolvimento (metodologia, fases, testes,
  auditorias como técnica de qualidade, pré-registo como método), sem cronologia nem calendários detalhados.
- **Nunca se corta:** conteúdo de um entregável sem equivalente noutro sítio; o porquê, o *trade-off* e as opções
  consideradas de cada decisão; resultados negativos, limitações e pressupostos; as publicações obrigatórias das
  P-08 a P-23 (o que cada pré-registo de `docs/ideias.md` manda publicar); o quadro de conformidade, a capa, o
  Resumo e o Abstract (só se condensam repetições); as referências citadas; as figuras e tabelas que são o sítio
  canónico de um resultado; tudo o que se cita por label e continua a ser preciso.
- **Números-chave:** os 77 números de `docs/relatorio/numeros_chave.csv` continuam no relatório; se a frase de um
  número sai de um ficheiro, o CSV deixa de apontar para esse ficheiro.
- **Ficheiros gerados:** o Anexo A e os `*_dados.typ` dos Anexos E, G e I não se editam à mão (um corte nessas
  partes far-se-ia no gerador). Os capítulos e as partes escritas à mão dos anexos editam-se diretamente.
- **Regras de escrita:** voz do grupo, português europeu e APA 7; `template.typ`, `cover.typ`, `src/` e SQL sem
  alterações.

## 2. Método

1. **Propostas.** Cada capítulo e anexo foi lido contra os critérios. Cada proposta diz as linhas, a ação (cortar,
   condensar ou trocar por remissão), a categoria, o sítio canónico e uma estimativa de páginas.
2. **Juiz.** Uma revisão consolidou as propostas em 189 instruções (138 de redundância, 26 de processo, 13 de
   defesa, 5 de irrelevância e 7 de efeitos de outros cortes, como remissões literais), com uma estimativa de 22
   páginas, e rejeitou 23 propostas (secção 6).
3. **Edição.** Um editor por ficheiro aplicou as instruções. Nenhum gerador de anexo correu: o Anexo A e os
   `*_dados.typ` ficaram iguais; nos Anexos E, G e I só mudaram as partes escritas à mão. A Figura 3.1 mudou na
   fonte (`fig3_1_cronograma.csv` e `gerar_fig3_1.py`) e foi gerada de novo.
4. **Integração.** Acertos entre ficheiros: siglas, `numeros_chave.csv`, remissões literais dos anexos (os títulos
   de nível 3 dos anexos têm o número no texto) e coerência dos factos entre capítulos.
5. **Revisão adversarial.** Duas revisões independentes: uma pela relevância (entregáveis, conformidade,
   pré-registos, porquês) e outra pela clareza e pela honestidade (cada condensação diz o mesmo que o texto de
   antes?). Seguiu-se uma passagem de correção (secção 7).
6. **Verificação e sincronização** dos documentos vivos (secções 8 e 9).

## 3. Páginas antes e depois

Medidas com o Typst sobre o PDF oficial (fontes do repositório, `--ignore-system-fonts`, como no
`python -m src.utils.relatorio verificar`).

| Bloco | Antes | Depois | Diferença |
|---|---:|---:|---:|
| Capa, Resumo, Abstract, conformidade, índices e siglas | 17 | 17 | 0 |
| Cap. 1 Introdução | 12 | 11 | −1 |
| Cap. 2 Análise de viabilidade | 12 | 12 | 0 |
| Cap. 3 Planeamento e caracterização global do sistema | 15 | 12 | −3 |
| Cap. 4 Levantamento de requisitos e perfis de utilização | 23 | 22 | −1 |
| Cap. 5 Sistemas de dados | 19 | 19 | 0 |
| Cap. 6 Sistema de integração de dados | 21 | 20 | −1 |
| Cap. 7 Sistema de visualização e análise de dados | 45 | 44 | −1 |
| Cap. 8 Construção, validação, documentação e justificação | 16 | 14 | −2 |
| Cap. 9 Análise crítica e propostas de melhoria | 19 | 16 | −3 |
| Cap. 10 Conclusão | 5 | 5 | 0 |
| **Corpo (cap. 1 a 10)** | **187** | **175** | **−12** |
| Referências | 4 | 4 | 0 |
| Nota inicial dos anexos | 2 | 2 | 0 |
| Anexo A — Dicionário de dados | 20 | 20 | 0 |
| Anexo B — Mapeamentos fonte-destino | 3 | 2 | −1 |
| Anexo C — Regras de qualidade e quarentena | 3 | 2 | −1 |
| Anexo D — Diagramas BPMN | 6 | 6 | 0 |
| Anexo E — Testes de aceitação | 6 | 4 | −2 |
| Anexo F — Evidências das auditorias e das validações | 8 | 6 | −2 |
| Anexo G — Resultados completos | 16 | 16 | 0 |
| Anexo H — Guia de instalação e execução | 16 | 14 | −2 |
| Anexo I — Inventário de scripts e consultas | 4 | 4 | 0 |
| Anexo J — Dashboards do Metabase | 7 | 7 | 0 |
| **Anexos** | **91** | **83** | **−8** |
| **Total** | **299** | **279** | **−20** |

- **Numeração impressa:** corpo de 1–187 para 1–175; referências de 188–191 para 176–179; anexos de 192–282 para
  180–262. Os elementos iniciais mantêm a numeração romana.
- **PDF:** de 15 488 544 para 14 974 238 bytes (de 14,8 para 14,3 MiB).
- **Diff:** 24 ficheiros em `docs/relatorio`, com 381 linhas acrescentadas e 954 retiradas.
- **Labels:** de 378 para 366 (tabelas de 186 para 178; títulos com label de 140 para 136); nenhuma label nova.

## 4. O que saiu, por categoria

### 4.1 Preparação da defesa (13 instruções; saiu toda)

- **D-14:** saiu da tabela das decisões da auditoria inicial (Tabela 3.2, agora «D-01 a D-13»), das siglas
  («D-01–D-13») e da Figura 3.1. As decisões não se renumeraram: onde há contagens, o texto diz «D-01 a D-13», e a
  D-14 continua registada em `docs/ideias.md`.
- **Riscos:** o R1 (defesa oral) e o R8 (máquina da demonstração, da categoria «apresentação» no registo, com o
  plano B como mitigação) saíram da tabela dos riscos (Tabela 3.5), e o texto declara a exclusão. No R13 ficou só o
  risco do sistema (decisões explicadas sem alternativas nem *trade-off*), sem ensaios nem perguntas do júri.
- **Cap. 3:** saiu a subsecção «Calendário de fecho» (lâminas, plano B, ensaios, etiquetas e e-mail de entrega) e
  a frase que remetia para ela. Na Figura 3.1 saíram as lâminas e os ensaios da linha do relatório, as linhas
  «Explicação das decisões» e «Revisões céticas e de publicação» e a linha da entrega por e-mail (data
  administrativa).
- **Cap. 7, 8 e 9:** o parágrafo «Demonstração» do cap. 7 passou a «Dashboard dos micro-lotes» (o que o dashboard
  mostra, sem o roteiro); no cap. 8 saíram a linha `docs/apresentacao/` da tabela da documentação (Tabela 8.9) e as
  menções à D-14; no cap. 9 saiu «e à defesa».
- **Anexos F e H:** saíram os «materiais da defesa» do âmbito da auditoria final e o «antes da apresentação» dos
  comandos de agendamento; as lâminas saíram com a tabela do tratamento dos achados (secção 4.2).

### 4.2 Processo do grupo (26 instruções)

- **Cronologia:** a tabela «Prazos previstos e datas reais de conclusão» (antiga Tabela 3.5) e as subsecções
  «Planeamento» e «Execução» do cap. 3 deram lugar a um parágrafo de síntese junto da Figura 3.1, que mostra os
  mesmos prazos e datas. Saiu a tabela «Fases da construção» (antiga Tabela 8.1), coberta pela Tabela 3.4 (fases do
  projeto) e pela Tabela 8.5 (testes por fase).
- **Estados e datas administrativas:** a coluna «Estado» da tabela das decisões; marcas como «(P-09, 15/12/2026)»,
  «a partir de 09/11/2026», «na revisão de 12/2026» e «acrescentada na revisão de…»; o histórico das execuções no
  Anexo G; a nota Q01 do Anexo C (história de uma correção do texto do catálogo).
- **Anexos:** a H.4 (correções ao README face à versão anterior) e a tabela do tratamento dos achados da auditoria
  final, por ramo e por PR (antiga Tabela F.8), que passou a um parágrafo sobre a ordem das correções (regras de
  leitura escritas antes de correr).
- **O que fica (síntese):** a §3.2 mantém o ciclo de cada fase, o registo das decisões, as auditorias como técnica
  de qualidade, o fluxo de trabalho (ramo e PR com lista de verificação, CI e *hook*) e a utilização de IA; a §3.3
  mantém o cronograma (Figura 3.1) e o registo de riscos; o cap. 8 mantém o pré-registo como método (P-04 a P-07) e
  a pirâmide de testes.

### 4.3 Irrelevante (5 instruções)

- **Cap. 7:** o histórico das mudanças dos dashboards a 15/12/2026, a descrição de como se obtiveram as capturas e
  as notas dos gráficos condensaram-se ao que o leitor precisa: o bloco «Como usar», o que cada figura mostra e os
  dois eixos do dashboard 5.
- **Cap. 8:** saiu a nota sobre o critério de citação das bibliotecas; a revisão repô-la, condensada (secção 7).
- **Índice dos anexos:** o marcador «Repositório» da privacidade condensou-se; a revisão repôs a frase dos
  pseudónimos (secção 7).

### 4.4 Redundância (138 instruções)

Ver a secção 5.

### 4.5 Efeitos de outros cortes (7 instruções)

Remissões literais (H.8 → H.7 e H.7 → H.6 nos cap. 1, 4, 8 e 9; F.4 a F.7 → F.3 a F.6), a descrição do Anexo C no
cap. 6 e no índice dos anexos, a remissão da Tabela E.3 para a Tabela E.4 no cap. 8 e, no passo 7 do Anexo H, a
linha do `verificar_fase4`, que a H.4 dizia estar listada.

### 4.6 Tabelas e secções que saíram

| Label | O que era | Equivalente que fica |
|---|---|---|
| `tab-3-3` | Tabela 3.5, «Prazos previstos e datas reais de conclusão» | Figura 3.1 e parágrafo da §3.3 |
| `tab-8-fases` | Tabela 8.1, «Fases da construção» | Tabela 3.4 (fases) e Tabela 8.5 (testes por fase) |
| `tab-8-8` | Tabela 8.9, «Resultados da auditoria da Fase 8» | Tabela F.1 (Anexo F) |
| `tab-9-fuga-gt` | Tabela 9.3, «Execução só com a correção do Google Trends» | §9.4 e Tabela 7.6 (colunas «Antes das correções» e «Só a escala do Google Trends (P-04)») |
| `tab-b-2` | Tabela B.2, «Campos das reviews: do MongoDB ao facto» | Tabela 6.15 |
| `sec-c-2`, `tab-c-2` | C.2, problemas na quarentena e linhas sinalizadas nos factos | Tabela 6.12 (regras e resultados à data de referência) |
| `sec-e-4` | E.4, «Verificações adicionais» | §8.4 a §8.6, Tabela 8.6 e Anexo F |
| `sec-f-3`, `tab-f-6` | F.3, «Material no repositório» | linha «Evidência» no fim da F.2 |
| `tab-f-8` | Tabela F.8, «Tratamento dos achados» (por ramo e PR) | §8.5 e um parágrafo na F.3 |
| `sec-h-4` | H.4, «Correções em relação à versão anterior do README» | sai (histórico do processo) |

**Numeração que mudou:** Tabelas 3.6–3.10 → 3.5–3.9; 8.2–8.8 → 8.1–8.7; 8.10–8.12 → 8.8–8.10; 9.4–9.7 → 9.3–9.6;
B.3 → B.2; F.7 → F.6; F.9–F.12 → F.7–F.10. Secções E.5 → E.4, F.4–F.7 → F.3–F.6 e H.5–H.8 → H.4–H.7; a única
secção do Anexo C deixou de ter número. As figuras, as equações e as secções numeradas dos capítulos mantêm o
número.

## 5. Redundâncias: para onde foi cada uma

| Tema | Onde se repetia (saiu ou passou a remissão) | Sítio canónico (fica) |
|---|---|---|
| Volumes e contagens dos dados | cap. 1 (lista de seis contagens; célula «O que é real»), §2.1, cap. 3 (volumes a 11/12), cap. 5 («Volumes finais») | Tabela 1.2 (5 V) e Tabelas 5.2, 5.6 e 5.7; origem e escala no Anexo H |
| Tempos e memória medidos | §2.1 (lista de tempos), §2.5, cap. 1 («Carga hoje»), §9.3 (limitações técnicas), Tabela H.2 (execuções antigas) | Tabela 8.6 (baterias), Tabela 7.34 (micro-lotes), Tabela 1.3 (caminho de escala) e Tabela H.2, só com os valores de 19/12 |
| Classificação das fontes | cap. 1 (parágrafo e Âmbito) | Tabela 5.3 (§5.1) |
| Porquê o MongoDB | cap. 1, cap. 3 e lista das alternativas do cap. 5 | §5.3 e Tabela 5.5; no cap. 1 fica uma frase com o *trade-off* |
| Porquê micro-lotes e não um fluxo | cap. 1 e cap. 7 (alternativas com Kafka e Debezium) | §7.12, Tabela 8.3 e §6.2 |
| Exclusões do âmbito | cap. 1 («Ficaram fora do sistema») e cap. 3 («Ficaram de fora») | §1.7 (Âmbito) e Tabela 8.3 |
| Resultados da deteção e da previsão | cenários S1 a S3 do cap. 1, §9.1 (P-08 a P-18), cap. 10 e frases do cap. 7 que repetiam tabelas | Tabelas 7.12, 7.20 a 7.23, 7.26, 7.27 e 7.29 e §7.7 (robustez) |
| Leituras pré-registadas | Anexo F (F.3 nova) e cap. 9 | Tabela 7.25 e Tabela G.10 |
| Fuga de escala do Google Trends | antiga Tabela 9.3, cap. 7 (testes de perturbação) e cap. 8 (execução só com a correção) | §9.4 e Tabela 7.6 |
| Limitações | §7.13 (lista de 12 itens), §2.1 (o que falta para produção), cap. 4 (região e tipo de loja) | §9.3 e Tabela 9.2; a §7.13 mantém o título, a label e uma remissão; a Conclusão mantém a síntese |
| Validação e reproduções | §5.10 (itens 2 a 4), cap. 6 (resultados dos testes), §8.5 (auditoria da Fase 8), §9.3 («Limitações da validação»), Anexo E (linhas da Tabela E.3 e a E.4), Anexo F (linhas `pytest` e texto da P-21) | §8.4 a §8.6 e Tabelas 8.6 e 8.8; a evidência extensa fica nas Tabelas F.1 a F.10 |
| Atomicidade e idempotência | cap. 8 | §6.8 |
| Retoma de uma carga inicial | cap. 6 (dois parágrafos e duas listas) | Tabela 6.4 e um parágrafo |
| Registo das decisões e ADR | cap. 3 (lista das séries), cap. 8 («Registo das decisões») e cap. 4 | §3.2 e Tabelas 3.2 e 3.3 |
| Estrutura do repositório | Tabela 8.1 (oito linhas de `src/`) e I.4 (linhas de `docker/`, CI e *hook*) | Tabela 3.7 e Anexo I; Tabelas 8.1 e 8.9 |
| Cenário e intervenientes | §3.1 (subsecções «Cenário» e «Intervenientes») | §1.2, §1.3, cap. 4 e Tabela 3.1 |
| Tecnologias | §3.4 (lista) | Tabelas 3.6 e 8.2 |
| Recarga das reviews de 10/12/2026 | subsecção datada do cap. 6 | parágrafo a seguir à Tabela 6.15; §5.5 e §7.10 |
| Desempenho das consultas (P-20) | os 12 textos fixados, no Anexo H (H.6) | Tabela 8.7, Tabela 1.2 e Tabela H.3; texto integral em `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md` |
| Regras de qualidade e de correspondência | Anexo C (notas Q05 e Q11 a Q13) e Anexo B («Regras de correspondência», «Diferenças de contagem») | §6.4 (regras de qualidade, com o *trade-off* da I37), §6.6 (regras de correspondência) e Tabela 6.19 (diferenças de contagem) |
| Ficheiros dos diagramas BPMN | cinco linhas «Ficheiro de imagem» no Anexo D | tabela da introdução do Anexo D |
| Lista dos anexos | §1.8 (lista A–J) e índice dos anexos («a §1.8 enumera…») | tabela do índice dos anexos; a §1.8 fica com um parágrafo |
| Frase-tese das conclusões | cap. 9 (frase igual, palavra a palavra) | cap. 10 |
| Introduções dos cap. 3 e 4 | listas das secções | um parágrafo de abertura em cada capítulo |

## 6. Propostas rejeitadas (juiz)

| Proposta | Porque se rejeitou |
|---|---|
| Anexo A: tirar a «Nota» da introdução | ganho mínimo; regenerar o Anexo A exige as bases ligadas e muda contagens e a data «Gerado a»; a P-23 cita «as 32 contagens do Anexo A» |
| Anexo G: trocar as listas dos códigos dos modelos por remissão | as 25 tabelas em paisagem usam os códigos como rótulos, e o anexo tem de se ler sozinho |
| Cap. 8: reduzir a Tabela 8.6 às baterias de 31/10 e de 19/12 | é o sítio canónico das baterias; cortaram-se antes as linhas repetidas na Tabela E.3 |
| Anexo F: apagar as tabelas das condições e dos passos da validação de 31/10 e o «Âmbito» | o anexo é o sítio canónico dessa evidência extensa; encolheu o resumo do cap. 8 |
| Cap. 7: condensar o texto que a regra da P-12 escreve | publicação obrigatória da P-12, gerada pela regra; condensou-se a cópia do cap. 9 |
| Cap. 7: cortar a «Conclusão» da §7.3 | síntese de uma secção de cinco páginas, com a frase que a P-09 fixa |
| Cap. 7: encurtar a coluna «Requisito» da Tabela 7.18 | já é curta; ganho nulo |
| Cap. 2: encurtar o contrafactual do M0 | sítio canónico do contrafactual da viabilidade económica |
| Cap. 1: cortar a frase da P-09 e dos cortes de 2018 na motivação | aviso metodológico que o leitor precisa logo ali; saiu só a frase repetida da §1.1 |
| Cap. 1: trocar o parágrafo do MongoDB só por uma remissão | preferiu-se deixar o porquê e o *trade-off* numa frase, com remissão para a §5.3 |
| Cap. 4: condensar a evidência do RO3 | o papel por configurar no computador do grupo é uma limitação |
| Cap. 8: encurtar o parágrafo do pré-registo (P-04 a P-07) | é a síntese do método que o §3 do enunciado pede |
| Cap. 8: cortar a remissão para a declaração de IA | já é uma linha |
| Cap. 8: juntar linhas da tabela da documentação e tirar a folha de acompanhamento | é o inventário da documentação (entregável 8); saíram só a linha `docs/apresentacao/` e as menções à defesa |
| Cap. 9: tirar a limitação da imagem do PostgreSQL fixada pela etiqueta | limitação curta no sítio canónico; saiu só a do B4, cosmética e já na Tabela 8.2 e na Tabela F.2 |
| Cap. 9: variante pesada das limitações técnicas (sem os números da P-19 e do ETS) | os 1 596 MB e os 6 de 9 números do ETS dão o peso da limitação |
| Cap. 9: apagar os parágrafos do RM9 e do RO8 | a limitação das contas de demonstração só está ali; ficaram curtos e sem datas |
| Cap. 9: apagar as alíneas da P-12, da P-11 e das P-14 a P-18 e tirar o cap. 9 do CSV | preferiu-se condensar: o cap. 9 continua a sintetizar todas as experiências |
| Cap. 10: tirar as ressalvas da P-10 | perdia a ressalva de que os cortes não são novos e de que o stock pode reagir às vendas |
| Cap. 10: tirar o IC e os ganhos da cor e do tecido da H3 | os resultados negativos têm o mesmo destaque na conclusão |
| Cap. 10: juntar as quatro alíneas do que falta para produção | já é uma linha por requisito |
| Cap. 10: reescrever a declaração de IA | já remete para o cap. 3; a proposta tinha o mesmo tamanho |
| Cap. 6: encurtar o item do `etl_leitura` nas limitações da integração | lista canónica das limitações do entregável 6 |

## 7. Revisão adversarial

As duas revisões encontraram 19 problemas (4 importantes e 15 menores), 18 distintos: o da Tabela H.2 foi apontado
pelas duas. Todos foram corrigidos, depois de conferidos contra o ficheiro atual e contra o commit de partida.

**Importantes** (todos de honestidade):

1. **P-23 (§9.3, «Limitações da validação», e §8.6):** a condensação tirou a leitura estrita da regra registada
   («pela letra, seria "não feita"») e a admissão de que o novo prazo foi fixado já depois do prazo registado.
   Repostas nos dois sítios.
2. **Cap. 9, resultados positivos:** a condensação passou a dizer que todas as reproduções a partir de bases vazias
   deram resultados iguais, o que contradiz a P-22 («não equivalente») e a P-23 (6 de 37 tabelas diferem). Agora
   diz-o só da reprodução da cadeia de dados e análise de 31/10/2026.
3. **Cap. 9, P-14 e P-18:** a condensação trocou números por uma interpretação («varia de termo para termo») que os
   registos não autorizam («publicam-se só números, sempre com o n»). Repostos os números: 17 de 22 categorias,
   10 de 10 cores e 16 de 22 tecidos; 42 de 50 origens e 5 de 8.
4. **Anexo H, H.6 (P-20):** o texto continuava a dizer que as frases fixadas antes de medir estavam publicadas sem
   edição, depois de a lista ter saído, e perdeu-se a ressalva de que o fator das reviews não se compara com o dos
   CSV (entrada comprimida). As «Leituras» foram reescritas (o texto integral está em `resultados_desempenho.md`) e
   a ressalva voltou.

**Menores:**

- **Cap. 6 (§6.9):** reposta a única falha registada no DW (a análise de sensibilidade interrompida por falta de
  memória e repetida com sucesso), um resultado negativo sem equivalente.
- **Tabela H.2, testes `completo`** (as duas revisões): remetia para a Tabela E.3, que não tem tempos. Repostos os
  tempos (18 min 05 s com 6 testes; no ambiente de desenvolvimento, de 6 min 30 s com 4 testes a 9 min 27 s com 5).
- **Anexo D e §6.7:** remissão circular sobre a validação dos BPMN. O Anexo D diz agora o que se validou (XML bem
  formado, leitura sem avisos pelo bpmn-moddle e pelo bpmn-js 18.33.1, 0 problemas no bpmnlint 12.2.0).
- **Cap. 5:** reposta a explicação de como o desenho passou de 10 para 6 factos («Diferenças face ao desenho
  inicial»), uma decisão de modelação.
- **Cap. 7 e cap. 5 (`vw_loja_semana`):** reposta a base da decisão do ADR-0020 (5 a 7 s, abaixo do limite de
  cerca de 10 s do plano), com a medição de 15/12 ao lado.
- **Tabela 3.5:** o R8 tinha sido reescrito em vez de retirado, o que mudava um registo datado. Foi retirado, como
  o R1, e o texto declara a exclusão.
- **Tabela 2.4:** reposta uma medida de proteção de dados do procedimento de eliminação (o identificador do titular
  não fica no controlo das execuções).
- **Índice dos anexos:** reposta a frase dos pseudónimos de clientes (só no código, nos testes e na documentação
  interna).
- **Cap. 8:** reposto, condensado, o critério das referências das ferramentas (sem ele, a falta de referência de
  algumas ferramentas parecia uma falha de APA).
- **Cap. 1, cenário S1:** reposta a definição de «deriva de nível».
- **Cap. 9 (§9.4):** os nomes das colunas da Tabela 7.6 na remissão passaram a ser os do cabeçalho real.
- **Cap. 4:** saiu uma remissão duplicada para a §3.2.
- **Cap. 5:** corrigida a remissão circular da pasta `modelos/`.
- **§2.1:** a lista do que falta para produção aparecia três vezes (cap. 2, cap. 9 e cap. 10); no cap. 2 passou a um
  parágrafo com remissão para a §9.3. Ficou o item «ligação a sistemas reais», central para a viabilidade técnica, e
  a lista da Conclusão, que é a síntese.

A integração corrigiu ainda dois defeitos anteriores à redução: no cap. 6, o ficheiro do Google Trends diferente do
manifesto remetia para a tabela dos testes de retoma, e passou a remeter para a Tabela 6.17; no cap. 3, o nome
«programa de excelência», usado na Figura 3.1 e nos cap. 4 e 9, ficou definido.

## 8. Verificação

- **`python -m src.utils.relatorio verificar`:** 10/10 — compilação sem erros; zero avisos do Typst (fora o da
  Calibri no modelo); remissões ligadas; sem «garantir» nem «assegurar» e com a voz do grupo; citações com
  referência (54 referências); números-chave iguais aos CSV (77 números); glifos na Carlito; PDF com 14,3 MB; 279
  páginas; binários do modelo verdadeiros.
- **Labels:** saíram as 12 previstas, nenhuma continua citada e não há labels novas; 25 mudaram de número
  (secção 4.6).
- **Pesquisas em `docs/relatorio/capitulos` e `docs/relatorio/anexos`:**
  - as 12 labels removidas: 0 ocorrências;
  - numeração antiga dos anexos (`F.7`, `H.8`, `E.5`, `C.1`, `C.2`): 0;
  - preparação da defesa (D-14, defesa, júri, lâmina, plano B, roteiro, ensaios cronometrados,
    `docs/apresentacao`): 0; as ocorrências de «apresentação» que ficam são técnicas (a camada `dw`, a forma de
    apresentar as métricas) e a frase da §3.3 que declara o R1 e o R8 fora da tabela dos riscos;
  - frases repetidas entre capítulos: nenhuma sequência de 18 palavras ou mais.
- **Números-chave:** 14 linhas de `numeros_chave.csv` mudaram só na coluna dos ficheiros (o Anexo F, o Anexo H ou o
  cap. 10 deixaram de ter a frase); nenhum número saiu do relatório.
- **Siglas:** «D-01–D-14» passou a «D-01–D-13»; «P-01–P-07» passou a «P-01–P-23» (as P-08 a P-23 como experiências
  e verificações complementares; a P-13 retirada antes do registo).
- **Testes:** `pytest -m unitario tests/unitarios/test_relatorio.py`: 36 aprovados.
- **Quadro de conformidade:** todas as remissões existem e apontam para secções que continuam a ter o conteúdo; a
  linha do entregável 8 mantém a P-23.

## 9. Sincronização fora do relatório

Remissões numéricas atualizadas nos documentos vivos (16, em 7 ficheiros):

| Ficheiro | Antes | Depois |
|---|---|---|
| `docs/rastreabilidade.md` (1.9, duas vezes) | Tabela 9.6 | Tabela 9.5 |
| `docs/rastreabilidade.md` (1.11, duas vezes) | Tabela 8.4 | Tabela 8.3 |
| `docs/rastreabilidade.md` (E8) | Tabelas 8.3 e 8.4 | Tabelas 8.2 e 8.3 |
| `docs/apresentacao/notas.md` | Anexo H.8; Tabela 9.6 | Anexo H.7; Tabela 9.5 |
| `docs/apresentacao/perguntas-dificeis.md` | Tabela 8.4 (duas perguntas); Tabelas 9.6 e 8.10; Anexo H.8 | Tabela 8.3; Tabelas 9.5 e 8.8; Anexo H.7 |
| `docs/apresentacao/perguntas-dificeis.md` | D-01 a D-14 «(cap. 3, Tabela 3.2)» | a tabela tem as D-01 a D-13; as D-01 a D-14 estão em `docs/ideias.md` |
| `docs/apresentacao/perguntas-dificeis.md` | cap. 9 («Etiquetagem») | cap. 9 («Amostra de validação») |
| `docs/apresentacao/roteiro-demo.md` | Tabela 8.7 | Tabela 8.6 |
| `docs/decisoes/ADR-0005-carga-incremental-simulada.md` | Anexo H, H.6 | Anexo H, H.5 |
| `docs/decisoes/ADR-0020-vista-loja-e-perfis-metabase.md` | Anexo H (H.7) | Anexo H (H.6) |
| `docs/fase10_microlotes.md` | Anexo H.8 | Anexo H.7 |

- As outras remissões ao relatório nos documentos vivos (README, rastreabilidade, ADR, `docs/fase*.md`,
  `docs/enquadramento_5v.md`, `docs/auditoria_fase8.md` e `docs/apresentacao/`) foram conferidas contra o mapa das
  labels antes e depois: apontam para secções dos capítulos, que não mudaram de número, ou para tabelas e títulos que
  ficaram («Caminho de escala», «Estado da construção e da validação», «Limitações da validação»).
- Os documentos vivos não têm contagens de páginas do relatório.
- Os registos datados (`docs/diario.md`, `docs/ideias.md`, `docs/auditoria/`, `docs/registo_progresso.md`) não se
  reescreveram.
- Fora do Git, o gerador das lâminas e os rascunhos de e-mail têm remissões, páginas e contagens a acertar pelo
  grupo antes de seguirem.

## 10. Pendentes (pequenos; não mexidos)

- O título «Experiências complementares (P-08 a P-21)» da §9.1 e o texto logo a seguir («P-08 a P-23») não
  coincidem; já era assim antes da redução.
- No cap. 9, a alínea da P-11 no atributo remete para a Tabela 7.23, que é a do produto; a leitura do atributo está
  no texto a seguir a essa tabela, numa subsecção sem label.
- No Anexo H, «1,6 GB para a base» de demonstração é o espaço pedido, e a P-20 mede 1,5 GB: não é uma contradição.
- No índice dos anexos, a linha do Anexo F não menciona a F.5 (P-21) nem a F.6 (P-22); já era assim antes.

## Correção depois do commit da redução (19/12/2026)

Na conferência final, viu-se que a redução tinha tirado do índice dos anexos («Privacidade e condições de utilização») a frase sobre a visibilidade do repositório: privado até ao fim do prazo e público depois dele, por decisão do grupo, sem os dados. Era a única indicação do relatório sobre o acesso ao código, por isso foi reposta, condensada, na alínea «Repositório». `relatorio verificar`: 10/10.
