# ADR-0003 — Âmbito das fontes: dados internos e Google Trends (estruturados) e reviews da Amazon (semiestruturadas); sem imagens nem meteorologia

**Estado:** Aceite a 2026-11-11 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08, revisto com as decisões D-01a e D-01b) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D2, D8, D9, D10); a D-01 foi revista e aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-11:** O rascunho descrevia o estado inicial (opção A: só fontes estruturadas). A D-01a acrescentou as reviews da Amazon (opção C, ADR-0019, Fase 9). A D-01b, que deixava as imagens para depois de 29/11 se houvesse capacidade, fica fechada como «não fazer». A decisão passa a ser A + C.

> **Emenda de 2026-12-10 (auditoria final; LING-04):** a resposta «Como explicar ao professor» dizia «amostra validada à mão»; passa a dizer quem marcou a amostra (23 itens por um membro do grupo e 77 por um modelo de linguagem), como o ADR-0019 e as notas da apresentação.

## Contexto

O enunciado descreve dados «estruturados, semiestruturados e não estruturados» e exige, no mínimo, vendas históricas e uma fonte adicional de natureza distinta. O Visuelle 2.0 traz, além das vendas, imagens dos produtos (não estruturadas), meteorologia, Google Trends e os ficheiros `stfore` (as partições do protocolo SO-fore dos autores). As reviews da Amazon (Amazon Reviews 2023, categoria Amazon_Fashion) são uma fonte externa em JSON Lines, com campos variáveis e aninhados e com texto livre. Os testes exploratórios concluíram que a meteorologia e o Google Trends não acrescentam valor preditivo. A auditoria (achado C2b-01) registou que todas as fontes integradas eram estruturadas.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| A. Só fontes estruturadas: talões, relatório, reposições, descontos e Google Trends (estado inicial) | tudo ligável por chave; simples; cumpre o mínimo literal do enunciado | nenhuma fonte semi ou não estruturada; a variedade dos 5 V fica fraca |
| B. + imagens do Visuelle, com variáveis extraídas por uma rede pré-treinada, por produto (D-01b) | não estruturado genuíno, do mesmo dataset, ligado por produto | tempo de CPU (sem GPU) e uma experiência nova a pouco mais de cinco semanas da entrega; valor preditivo incerto |
| **C. + Amazon Reviews 2023, Amazon_Fashion, em MongoDB** — *escolhida, com A* (D-01a, ADR-0019) | semiestruturado e texto livre reais, com volume (1,28 M de reviews na janela do Visuelle) | ligação fraca, só por atributo (pressuposto documentado); fonte de outro mercado |
| D. + posts de redes sociais simulados (JSON) | fáceis de gerar | sinal sintético: a antecedência encontrada seria a que se lá pusesse (D10) |
| Não fazer (manter A e defender a heterogeneidade pela origem, pelo canal e pelo grão) | sem custo | depende de o docente aceitar o argumento |

## Decisão e trade-off

A + C. Entram os quatro CSV internos e o Google Trends, que são estruturados, e as reviews da Amazon, documentos semiestruturados guardados em MongoDB (ADR-0019). O texto livre dos produtos da Amazon (título, categorias, características e detalhes) é a parte não estruturada: é processado por pesquisa de termos, para ligar cada review a uma categoria, cor ou tecido.

Ficam de fora:
- **as imagens** (D-01b, fechada a 2026-11-11 como «não fazer»): o mínimo do enunciado já está cumprido com fontes de três naturezas, e o tempo que resta vai para o relatório e para a defesa. A experiência das reviews mostrou que um sinal externo novo pode não melhorar a previsão, e as imagens custariam mais a testar;
- **a meteorologia**, sem valor nos testes exploratórios, nem com o tempo real futuro (D9);
- **os ficheiros `stfore`**, que são partições das mesmas vendas para o protocolo dos autores, que não replicamos (D-13);
- **os posts simulados**, porque fabricariam o resultado (D10).

O trade-off foi trocar a variedade máxima (as imagens) por uma fonte real, com volume e com uma ligação explícita e validada, dentro do tempo disponível.

## Consequências

- **Mais fácil:** mostrar as três naturezas de dados com dados reais:
  - estruturados: os CSV e o Google Trends;
  - semiestruturados: os documentos JSON no MongoDB;
  - não estruturados: o texto livre dos produtos, processado por termos. A precisão da ligação foi medida numa amostra de 100 correspondências: 96 %, com IC de 95 % de [90,2; 98,4].
- **Mais difícil:**
  - a parte não estruturada limita-se a texto processado por regras, sem imagens nem modelos de linguagem;
  - a ligação ao Visuelle é só por atributo;
  - as reviews não melhoram a previsão e ficam descritivas (`docs/fase9_reviews.md` §10).
- **Dívida aceite:**
  - o `caminho_imagem` fica guardado só como metadado, o que mantém possível a extensão às imagens;
  - o texto das próprias reviews fica guardado no MongoDB, mas não é analisado (por exemplo, quanto ao sentimento);
  - a meteorologia e a ligação loja→município ficam por integrar;
  - os `stfore` não são usados.

## Validação

- Análise exploratória: `notebooks/analise_exploratoria/teste3_meteorologia.py`, com os resultados em `resultados/`; decisões D9 e D10.
- Fase 9:
  - `python -m src.utils.verificar_fase9` passa 14/14;
  - a precisão da amostra calcula-se com `--precisao`;
  - a experiência `python -m src.analise.experiencia_reviews` não mostra ganho.
- Critérios de classificação das fontes: P-02 em `docs/ideias.md`.

## Como explicar ao professor

Integrámos as fontes que respondem ao problema e que conseguimos ligar com um pressuposto explícito. As vendas, as reposições e os descontos da Nuna Lie e o Google Trends são estruturados; as reviews de moda da Amazon são documentos JSON semiestruturados, guardados em MongoDB. O texto livre dos produtos é a parte não estruturada: procuramos nele os termos de cada categoria, cor e tecido, com 96 % de precisão numa amostra de 100 correspondências, 23 marcadas por um membro do grupo e 77 por um modelo de linguagem, com justificação. A meteorologia ficou de fora porque não acrescentou nada nos testes. As imagens também ficaram de fora: transformá-las em variáveis custava tempo que preferimos dar ao relatório e à defesa, para um valor incerto, e o caminho de cada imagem fica guardado para uma extensão futura.

## Perguntas prováveis do júri

- **P:** Onde estão os dados semiestruturados e os não estruturados?
  - **R:** Os semiestruturados são as reviews da Amazon, em JSON Lines, guardadas como documentos no MongoDB. Os não estruturados são o texto livre dos produtos, de onde extraímos os atributos por pesquisa de termos. As imagens do Visuelle não foram integradas.
- **P:** Porque não usaram as imagens, que estão no próprio dataset?
  - **R:** O enunciado já estava cumprido com três naturezas de dados, e as imagens exigiam extrair variáveis com uma rede pré-treinada, só com CPU, e depois testar o seu valor. A experiência das reviews mostrou que uma fonte nova pode não melhorar a previsão, por isso preferimos dar esse tempo ao relatório e à defesa. O caminho das imagens fica na base de origem (`origem.produto.caminho_imagem`); o DW não o carrega (D9).
- **P:** Porque não simularam redes sociais, como o enunciado sugere?
  - **R:** Um sinal simulado mostraria a antecedência que lá puséssemos. Preferimos uma fonte real com uma ligação fraca, mas declarada e medida.
- **P:** O Google Trends é semiestruturado?
  - **R:** Não: é uma tabela numérica termo × semana, portanto estruturada.
- **P:** As reviews são de clientes da ZAZA?
  - **R:** Não: são de clientes da Amazon dos EUA e ligam-se só por atributo. São um sinal relativo da opinião online, nunca a procura da empresa.

## Gatilhos de revisão

- Indicação do docente sobre a variedade exigida.
- Uma fonte de texto ou de imagens ligada por produto.
- Tempo disponível depois da entrega (trabalho futuro: imagens com variáveis de uma rede pré-treinada).

## Referências

`docs/decisoes.md` (D2, D8, D9, D10); ADR-0004; ADR-0019; `docs/fase9_reviews.md`; `docs/ideias.md` (P-01, P-02 e decisões D-01a, D-01b e D-13); `data/sources/README.md`; Hou et al. (2024); Skenderi et al. (2022).
