# Notas para a apresentação

> Materiais da defesa oral: resposta ao achado N-01 da auditoria inicial e ao `CLAUDE.md` §4.4. Criado a 09/11/2026. Cada membro do grupo tem de conseguir defender todos os componentes, por isso estas notas são também um plano de estudo. Atualizar o bloco de um componente sempre que ele mudar. Revistas a 10/12/2026 com a auditoria final: as listas «ler:» citam funções em vez de números de linha, que mudam a cada alteração do código. Revistas a 18/12/2026 (E19): blocos 23 a 27 (desempenho e tamanhos, reprodução do sistema final, números-chave, viabilidade, e uso de IA e autoria, com o treino das 6 funções centrais) e o estado da P-19 e da P-23.

Ficheiros desta pasta:
- `notas.md` (este): um bloco por componente;
- `perguntas-dificeis.md`: perguntas de um professor exigente, com resposta curta e evidência;
- `roteiro-demo.md`: a demonstração de 10 minutos, com verificação prévia e plano B.

Os ADR-0001 a ADR-0018 começaram como rascunhos retroativos da auditoria inicial (ADR-R, em `docs/auditoria/adr-rascunhos/`) e foram todos aceites a 10 e 11/11/2026; hoje os 25 ADR (ADR-0001 a ADR-0025) estão aceites (`docs/decisoes/README.md`), e o ADR-0023 (indicadores, 15/12/2026) também é retroativo. Cada um tem as secções «Como explicar ao professor» e «Perguntas prováveis do júri», que também servem para estudar. As alternativas dos ADR retroativos foram reconstruídas pela auditoria: na altura não houve comparação formal (o cap. 8 admite-o). Se o júri perguntar, dizer isso.

## Plano de estudo e ensaios

**Método por bloco:**
1. ler os ficheiros indicados em «Para dominar»;
2. correr o comando;
3. explicar o componente em voz alta, em 2 minutos e sem notas;
4. responder às três perguntas de autoavaliação e às perguntas do mesmo tema em `perguntas-dificeis.md`;
5. dar o bloco como dominado só quando as respostas saírem sem hesitar.

| Semana | Blocos | Também nessa semana |
|---|---|---|
| 9–15/11 | 1 Arquitetura · 2 Origem simulada · 3 ETL incremental · 4 Qualidade · 5 Idempotência | pedir ao docente o modelo do relatório |
| 16–22/11 | 6 Classificação das fontes · 7 Google Trends · 8 Reviews e MongoDB · 9 Requisitos | implementação da P-01 (até 29/11) |
| 23–29/11 | 10 Indicadores · 11 Anti-fuga · 12 Deteção precoce | fim da P-01; D-03 e D-09 |
| 30/11–6/12 | 13 Previsão · 14 Metabase · 15 Testes · 16 Big data e 5 V | todas as perguntas difíceis em voz alta; uma demonstração completa |
| 7–18/12 | revisão dos blocos mais fracos; a partir de 15/12, os blocos 17 a 22 (programa de excelência) e as perguntas 60 em diante; a 18/12, os blocos 23 a 27, as 15 perguntas mais prováveis, com a linha «Em 20 s», e o treino gravado das 6 funções (bloco 27) | ensaios; o código do programa de excelência fecha a 18/12, às 12h00 |

**Ensaios** (cronometrados e gravados, para rever depois):
- **Ensaio 1 (até 10/12):** apresentação, demonstração completa (`roteiro-demo.md`) e 10 perguntas sorteadas de `perguntas-dificeis.md`, cada uma respondida em menos de 1 minuto. As perguntas falhadas voltam aos blocos respetivos.
- **Ensaio 2 (18/12, com o relatório final):** repetição completa, incluindo o plano B (Metabase desligado a meio e passagem ao vídeo das lâminas ocultas em menos de 15 s), com a grelha de 10 min de `roteiro-demo.md` cronometrada segmento a segmento, no portátil ligado a um monitor externo pelo adaptador.
- Entre os dois ensaios: uma demonstração por semana num clone limpo.

## Mapa rápido

| # | Componente | ADR | Onde está | Como se mostra |
|---|---|---|---|---|
| 1 | Arquitetura e camadas | ADR-0001, ADR-0002 | `docker/docker-compose.yml`; `database/dw/` | diagrama do cap. 5; `docker compose ps` |
| 2 | Origem simulada | ADR-0001 | `src/bootstrap/importar_origem.py` | pgAdmin: base `visuelle_origem` |
| 3 | ETL incremental, watermark e micro-lotes | ADR-0005 | `src/main_etl.py`; `src/utils/controlo.py`; `src/main_microlotes.py` | um micro-lote ao vivo e a dashboard dos micro-lotes |
| 4 | Qualidade e quarentena | ADR-0013 | `src/etl/transforms/`; `src/utils/quarentena.py` | dashboard 6 |
| 5 | Idempotência | ADR-0002, ADR-0006 | `src/etl/loaders/loader.py` | repetir a carga |
| 6 | Classificação das fontes | P-02 (`docs/ideias.md`) | — | um CSV e um JSON lado a lado |
| 7 | Google Trends | ADR-0004 | `src/main_etl.py` (etapa `google_trends`) | dashboard 5 |
| 8 | Reviews e MongoDB | ADR-0019 | implementado a 09/11 (`docs/fase9_reviews.md`) | `verificar_fase9` 14/14; `tests/test_fase9_reviews.py`: 25 testes (15 unitários e 10 de integração) |
| 9 | Requisitos e perfis | — (cap. 4) | `docs/relatorio/capitulos/cap4.typ` | Tabelas 4.1, 4.2 e 4.16 |
| 10 | Indicadores e normalização | ADR-0007, ADR-0008, ADR-0023 | `src/analise/indicadores.py` | dashboard 1 |
| 11 | Regras anti-fuga | ADR-0009 | `src/analise/`; testes | testes de perturbação |
| 12 | Deteção precoce | ADR-0010 | `src/analise/deteccao_precoce.py` | dashboard 2 |
| 13 | Previsão e avaliação | ADR-0011 | `src/analise/previsao.py`, `avaliacao.py` | dashboards 3 e 4 |
| 14 | Metabase e perfis | ADR-0012, ADR-0020 | `src/metabase/` | dashboards 1 a 7; uma conta por perfil |
| 15 | Testes e reprodutibilidade | ADR-0016, ADR-0015 | `tests/`, `tests/unitarios/`, `pytest.ini`, `.github/workflows/ci.yml`, `.githooks/` | a CI verde num PR; `pytest -m unitario` em segundos |
| 16 | Big data e 5 V | ADR-0005 (velocidade); achado C1-01 | `docs/enquadramento_5v.md`; cap. 1 | tabela real / emulado com números medidos |
| 17 | Agendamento e aviso de falhas (RO7, parcial) | ADR-0025 | `src/agendamento.py`; `dw.vw_execucoes_falhadas` (script 18) | `python -m src.agendamento` e `--verificar`; cartão «Aviso: execuções a rever» do dashboard 6 |
| 18 | Monitorização retrospetiva dos modelos (RM7, parcial) | ADR-0025; P-08 | `dw.vw_monitorizacao_modelo` (script 18); `src/analise/experiencia_monitorizacao.py` | cartão «Monitorização» do dashboard 4 |
| 19 | Cópias de segurança e teste de restauro (RM8, parcial) | ADR-0024 | `src/utils/copias.py` | resposta preparada; o teste de integração |
| 20 | Proteção de dados: eliminação de um titular e papel só de leitura (RC8, parcial; E51) | ADR-0014 e ADR-0001 (emendas de 2026-12-15) | `src/utils/eliminar_titular.py`; `src/utils/supressao.py`; `src/bootstrap/configurar_leitura_origem.py` | a simulação, que não altera nada; o teste de integração |
| 21 | Reprocessamento a partir da `raw` e manifesto dos scripts SQL (E50, E32) | ADR-0002, ADR-0015 e ADR-0016 (emendas) | `src/utils/verificar_reprocessamento.py`; `database/dw/manifesto_sha256.csv` | resposta preparada (≈ 5 min ao vivo) |
| 22 | Experiências pré-registadas (P-08 a P-21) | ADR-0010, ADR-0011, ADR-0023 e ADR-0025 (emendas) | `src/analise/experiencia_*.py`; `docs/auditoria/2026-12-14-excelencia/resultados_*.md` | os CSV do Anexo G; as regras em `docs/ideias.md` |
| 23 | Desempenho das consultas e tamanho por camada (P-20; RO5) | ADR-0020 (nota de 2026-12-15) | `docs/auditoria/desempenho-2026-12-15/`; `resultados_desempenho.md` | resposta preparada; a tabela do desempenho no cap. 8 |
| 24 | Reprodução do sistema final (P-22 e P-23; RM1) | — (P-22 e P-23 em `docs/ideias.md`) | `docs/auditoria/e2e-2026-12-15/`; `docs/auditoria/reproducao-membro-2026-12-16/` | resposta preparada; a caixa «Requisitos medidos» do README |
| 25 | Proveniência executável dos números-chave (E36) | — (`docs/relatorio/README.md`) | `docs/relatorio/numeros_chave.csv`; `src/utils/relatorio.py` | `python -m src.utils.relatorio numeros` |
| 26 | Viabilidade em unidades contáveis (E38) | — (cap. 2, §2.5) | `src/analise/viabilidade.py` | `python -m src.analise.viabilidade` |
| 27 | Uso de IA e autoria (defesa) | ADR-0019 (exemplo de decisão do grupo) | cap. 3 (3.2); perguntas 25 e 92 a 96 | as 6 funções centrais, explicadas sem notas |
| 28 | Esquema conceptual em DFM (técnica das aulas) | ADR-0002 (nota de 2026-12-20); P-24 | `docs/relatorio/figuras/fig5_dfm_*.typ`; cap. 5 | as três figuras do cap. 5; pergunta 99 |

---

## 1. Arquitetura e camadas

- **O que é:** dois PostgreSQL 16 em Docker Compose: `visuelle_origem`, que simula o sistema transacional da empresa, e o DW; mais o Metabase e o MongoDB das reviews. O DW tem cinco esquemas: `raw` (cópia do que foi extraído em cada execução), `stg` (dados limpos e conformados), `dw` (modelo em estrela, com sete tabelas de factos: seis das Fases 3 a 6 e a das reviews, da Fase 9), `ml` (tabelas de trabalho dos modelos) e `ctl` (execuções, watermarks, erros, regras de qualidade e quarentena).
- **Porque foi feito assim:** separar o sistema operacional do analítico e tornar a extração um passo explícito e testável (ADR-0001); separar o bruto, o limpo e o publicado (ADR-0002). Correspondência com a arquitetura de referência: os CSV imutáveis com manifesto e o `raw` fazem de bronze, o `stg` de silver e o `dw` de gold.
- **Alternativas rejeitadas:** um só PostgreSQL com transformações em SQL (mais simples, mas mistura operacional e analítico); um lago de ficheiros (sem ganho a esta escala). O MongoDB entra só para as reviews (ADR-0019).
- **Limitações:** um só computador, sem alta disponibilidade.
- **Ambiente (D-07, ADR-0015):**
  - portas por omissão 15434, 15433, 13000 e 17017, fora das dos laboratórios e da gama dinâmica do Windows;
  - contentores sem nome fixo, o que permite uma 2.ª instância com `-p`;
  - versões exatas em `requirements.lock`, validado num venv novo.
- **Como demonstrar:** diagrama do cap. 5; `docker compose ps`; esquemas no pgAdmin.
- **Para dominar:**
  - ler: `docker/docker-compose.yml` (os quatro serviços e as portas); `database/dw/01_esquemas.sql`; ADR-0001 e ADR-0002;
  - correr: `docker compose --env-file .env -f docker/docker-compose.yml ps`;
  - autoavaliação: (1) Porque dois servidores e não um? (2) O que guarda cada esquema? (3) Onde está o «lago de dados»?

## 2. Origem simulada

- **O que é:** o projeto cria `visuelle_origem` a partir dos CSV do Visuelle 2.0, uma única vez, com verificação SHA-256 e validação de pressupostos. Daí em diante, o ETL trata-a como o sistema transacional da empresa e só a lê, numa transação só de leitura (RO3).
- **Porque foi feito assim:** para demonstrar a extração a partir de um sistema de origem, como numa empresa real (ADR-0001).
- **Alternativas rejeitadas:** ler os CSV diretamente no ETL (sem passo de extração); ligar os servidores por *foreign data wrapper* (acoplamento entre origem e DW).
- **Limitações:** a importação inicial escreve na origem uma vez (*bootstrap*); os dados são históricos e não mudam. Desde 15/12/2026, o ETL pode ler com o papel `etl_leitura`, só com `SELECT` (E51, bloco 20); na origem principal o papel ainda não foi ativado, por isso hoje a proteção é a transação só de leitura.
- **Proveniência (D-10, confirmada a 09/11/2026):** CSV obtidos pelo formulário oficial do HumaticsLab antes de 30/10/2026; sem licença declarada; uso académico, citação de Skenderi et al. (2022), sem redistribuição (`data/sources/README.md`).
- **Como demonstrar:** pgAdmin na base `visuelle_origem`; contagens por tabela.
- **Para dominar:**
  - ler: `src/bootstrap/importar_origem.py` (`validar_pressupostos`, `transformar`, `importar`); `database/sources/origem_schema.sql`; `data/sources/README.md`;
  - correr: `python -m src.utils.integridade verificar`;
  - autoavaliação: (1) Que pressupostos sobre os CSV são verificados antes de importar? (2) O que quer dizer «o ETL não escreve na origem» e como é testado? (3) De onde vieram os CSV e em que condições podem ser usados?

## 3. ETL incremental e watermark

- **O que é:** o ETL corre por etapas (`dimensoes`, `factos_internos`, `google_trends`) com uma **data de referência** que simula o dia da execução. No modo `inicial` carrega o histórico até essa data; no modo `incremental` carrega só o que fica entre o watermark da fonte e a data de referência. O watermark (`ctl.watermark`) guarda, por fonte, a última data de negócio carregada.
- **Porque foi feito assim:** emular a operação semanal de uma empresa com dados históricos (ADR-0005). Cada fonte carrega numa só transação (I32): ou entra tudo, ou nada, e o watermark só avança com os dados.
- **Micro-lotes (D-02, Fase 10, `docs/fase10_microlotes.md`):** o mesmo ETL corre uma semana de negócio de cada vez, numa base de demonstração (`visuelle_dw_demo`).
  - Na execução final (2026-12-10), o ETL de uma semana demorou 13 a 14 s, para 62 a 67 mil linhas lidas nas fontes de factos.
  - Com as tendências, o lote demorou cerca de 52 s; com a deteção, 232 s (a H-02 ajusta cada modelo mais 5 vezes por corte).
  - **Prova anti-fuga:** com dados só até 2019-10-28, a base de demonstração deu as mesmas previsões e os mesmos 14 alertas que o DW principal, para os 71 produtos dessa semana (repetido a 2026-12-10 com o código final).
- **Alternativas rejeitadas:**
  - CDC com Debezium e Kafka: pesado para o prazo e para a memória; fica descrito como evolução;
  - *replay* para a origem com ETL a cada N segundos: altera a origem e depende do relógio;
  - recarregar tudo em cada execução: não mostra incrementalidade.
- **Limitações:**
  - não é CDC nem *streaming*; a latência é de minutos por semana de negócio;
  - a análise recalcula sobre todo o histórico;
  - a execução semanal pode ser agendada (`python -m src.agendamento --registar`), mas o aviso de falhas é passivo, sem notificação ativa: o RO7 fica parcial (bloco 17).
- **Como demonstrar:**
  - `python -m src.main_microlotes --estado`, depois `--semanas 1`;
  - a dashboard «Micro-lotes» antes e depois, com os *watermarks*, as cargas e o *ranking* da última semana.
- **Para dominar:**
  - ler: `src/main_etl.py` (`verificar_modo`, `carregar_fonte`, `etapa_factos_internos` e os argumentos em `main`); `src/utils/controlo.py` (`ler_watermark`, `atualizar_watermark` e `registar_falha`); `database/dw/02_ctl.sql` (tabela `ctl.watermark`, comentada como «NÃO é CDC»); `src/etl/extratores/extract_origem.py` (`_janela`: janela de extração);
  - correr: `python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia 2020-02-24` (repetir à mesma data não altera os dados);
  - autoavaliação: (1) Porque é que isto não é CDC? (2) O que acontece ao watermark se a carga falhar a meio? (3) Como se prova que várias cargas incrementais dão o mesmo resultado que uma carga inicial?

## 4. Qualidade e quarentena

- **O que é:** treze regras (Q01 a Q13; as Q11 a Q13 são das reviews, Fase 9), catalogadas em `ctl.regra_qualidade`. Cada linha que falha vai para `ctl.quarentena` com a regra, a fonte, a chave de origem e o registo original em JSON. Nada é apagado. Os clientes anómalos são tratados por uma lista fechada.
- **Porque foi feito assim:** rastreabilidade e revisão dos problemas, sem os esconder (RC1; ADR-0013).
- **Alternativas rejeitadas:** apagar ou corrigir em silêncio; parar a carga ao primeiro erro.
- **Limitações:** a resolução é manual (colunas `resolvido` e `resolucao`); as regras estão fixas no código.
- **Variedade não é veracidade:** valores impossíveis (por exemplo, 3 386 unidades negativas) são um problema de qualidade e não mudam a forma dos dados (bloco 6).
- **Como demonstrar:** dashboard 6; `SELECT regra, count(*) FROM ctl.quarentena GROUP BY regra ORDER BY regra;`
- **Para dominar:**
  - ler: `database/dw/02_ctl.sql` (tabelas `ctl.regra_qualidade` e `ctl.quarentena`); `src/utils/quarentena.py` (`enviar`); onde nasce cada regra (procurar o código, por exemplo «"Q07"»): `src/etl/transforms/transform_relatorio.py` (Q01, Q02), `transform_compras.py` (Q03, Q05, Q06), `transform_reposicoes.py` (Q04, Q06), `transform_gtrends.py` (Q09), `transform_reviews.py` (Q11 a Q13), `src/main_etl.py` (Q07, Q08 e Q10); `src/etl/transforms/validacoes.py` (`CLIENTES_ANOMALOS`);
  - correr: a consulta acima, no pgAdmin, sobre o DW;
  - autoavaliação: (1) Porque é que as linhas inválidas não são apagadas? (2) O que é que cada uma das regras Q01 a Q13 deteta? (3) Porque é que os clientes anómalos estão numa lista fechada e não numa regra automática?

## 5. Idempotência

- **O que é:** repetir uma carga ou uma análise com a mesma data de referência não altera os dados de negócio. Os factos são escritos por *upsert* na chave do grão, e a atualização só acontece quando os valores mudam (`IS DISTINCT FROM`). As cargas interrompidas podem ser retomadas.
- **Porque foi feito assim:** repetir com segurança depois de uma falha (RO2).
- **Verificado na auditoria:** segunda execução completa com as 42 tabelas iguais nos dados de negócio; só os registos técnicos de `ctl` mudam, por desenho.
- **Alternativas rejeitadas:** apagar e recarregar (perde o histórico e não é incremental); `ON CONFLICT DO UPDATE` sem comparação (reescreve linhas iguais e esconde o que mudou).
- **Limitações:** cada execução cria registos técnicos novos; a idempotência é medida nos dados de negócio.
- **Como demonstrar:** correr o teste de reexecução ou repetir a carga e comparar contagens e somas antes e depois.
- **Para dominar:**
  - ler: `src/etl/loaders/loader.py` (`copiar_raw_versionado`: cópia versionada para `raw`; `carregar_facto`; ambas com `IS DISTINCT FROM`); `src/main_analise.py` (`_upsert`: o mesmo padrão na análise); `tests/test_fase3_factos.py` (`test_reexecucao_a_mesma_data_e_idempotente`, `test_retoma_da_carga_inicial_interrompida` e `test_retoma_de_carga_incremental_interrompida`);
  - correr: `python -m pytest tests/test_fase3_factos.py -k "idempotente or retoma" -q`;
  - autoavaliação: (1) O que muda se a mesma carga correr duas vezes? (2) Porque não basta `ON CONFLICT DO UPDATE`? (3) Como se retoma uma carga inicial interrompida?

## 6. Classificação das fontes (P-02)

- **O que é:** as fontes classificam-se pelo **modelo de dados**, não pelo formato do ficheiro nem pela qualidade dos valores:
  - estruturado: esquema fixo, todos os registos com os mesmos campos simples (CSV do Visuelle, Google Trends);
  - semiestruturado: o esquema viaja com os dados, com campos opcionais, listas e objetos aninhados (JSON das reviews e dos produtos da Amazon);
  - não estruturado: sem campos, o significado tem de ser extraído (texto livre das reviews e dos produtos; as imagens ficaram de fora, com a D-01b fechada como «não fazer», ADR-0003).
- **Porque foi feito assim:** é o critério que separa variedade (forma) de veracidade (qualidade).
- **Ressalva:** o CSV não impõe tipos (tudo é texto até ser lido); por isso o ETL valida os tipos e põe em quarentena as linhas inválidas.
- **Frase para a defesa:** «Classificamos as fontes pelo modelo de dados e não pela qualidade. Os CSV do Visuelle têm o mesmo esquema em todas as linhas e carregam diretamente em tabelas relacionais, por isso são estruturados; os valores impossíveis são um problema de veracidade, que tratamos com as regras de qualidade.»
- **Como demonstrar:** a primeira linha de um CSV ao lado do primeiro registo de `meta_Amazon_Fashion.jsonl.gz` (campo `details` com chaves que mudam de produto para produto).
- **Para dominar:**
  - ler: `docs/ideias.md` (P-02); `data/sources/README.md`; cap. 5;
  - correr: `python -c "import gzip, json; r = json.loads(next(gzip.open('../amazon_reviews_2023/meta_Amazon_Fashion.jsonl.gz', 'rt', encoding='utf-8'))); print(json.dumps(r, indent=1, ensure_ascii=False)[:1500])"`;
  - autoavaliação: (1) Um CSV com valores impossíveis é semiestruturado? (2) Porque é que o JSON das reviews é semiestruturado e o texto da review é não estruturado? (3) O Google Trends é uma fonte de «natureza distinta» e, mesmo assim, estruturada: como se explica?

## 7. Google Trends

- **O que é:** séries semanais de interesse de pesquisa (índice de 0 a 100) por termo, incluídas no próprio Visuelle 2.0 e ligadas aos atributos (categoria, cor, tecido) através de `dw.dim_atributo`. A carga guarda uma cópia de aterragem datada e controla o ficheiro externo. Uso descritivo no dashboard 5; testado como variável nos modelos (`A_GT`, `P_M1_GT`).
- **Porque foi feito assim:** é a fonte externa de natureza distinta que cumpre o mínimo do enunciado (ADR-0004).
- **Resultado:** a comparação emparelhada, com intervalos de confiança, mostra ganho nulo. Por isso fica como informação descritiva (RSD5, prioridade Should), com aviso de utilidade preditiva não demonstrada.
- **Alternativas rejeitadas:** recolher pela API do Google (termos de utilização e instabilidade); não usar.
- **Limitações:** índices relativos, não volumes; valores calculados sobre uma amostra das pesquisas (Google, s.d.).
- **Literatura sobre os mesmos dados (E13; cap. 7, secção do Google Trends):** dizer primeiro o veredicto da P-04 (sem ganho consistente), sem o suavizar. Depois:
  - o artigo do Visuelle 2.0 diz que a eficácia do Google Trends «has been demonstrated before» (Skenderi et al., 2022, p. 2242), mas cita Silva et al. (2019), que preveem a série do Google Trends da Burberry e não vendas, e o GTM-Transformer (Skenderi et al., 2024);
  - no GTM, o índice dos três atributos (52 semanas até ao lançamento, normalizado nessa janela, média de 10 descargas) baixa a WAPE a 6 semanas de 56,7% para 55,2%, sem vendas observadas, numa só partição e sem IC;
  - é o nosso M1 contra o M0: também há ganho na WAPE em 2019 (−0,018 [−0,036; −0,002]), mas não no Spearman nem no top-10%, e a P-04 exige duas de três; com 14 dias de talões (M3 contra M2), nada. Nunca pôr as WAPE lado a lado (D-13: outra fonte, outro grão, outro horizonte, outra partição);
  - leitura possível, não testada: o Google Trends ajuda a «prever o presente» de indicadores agregados (Choi e Varian, 2012); com 14 dias de talões, o presente do produto já se vê;
  - a escala do ADR-0021 partilha com o GTM a propriedade essencial (só semanas anteriores à previsão), não a construção: não dizer que o reproduz.
- **Como demonstrar:** dashboard 5.
- **Para dominar:**
  - ler: `src/main_etl.py` (`etapa_google_trends`); `src/etl/extratores/extract_gtrends.py`; `src/etl/transforms/transform_gtrends.py` (Q09); `database/dw/07_google_trends.sql`; `src/analise/variaveis.py` (`_gt_por_semana` e `fator_escala_gt`: só semanas terminadas, também na escala; ADR-0021);
  - correr: `python -m pytest tests/test_fase4_google_trends.py -q`;
  - autoavaliação: (1) Porque é que o Google Trends não ajuda a prever, e porque é que isso é um resultado? (2) Porque não se pode usar a semana em curso? (3) O que significa o valor 100?

## 8. Reviews da Amazon e MongoDB (implementado a 09/11/2026; `docs/fase9_reviews.md`)

- **O que é:** fonte semiestruturada (JSON Lines, com `details` de chaves variáveis e listas) e não estruturada (texto das reviews): Amazon Reviews 2023, categoria Amazon_Fashion (Hou et al., 2024). Os documentos ficam no MongoDB; o ETL extrai uma projeção por pipeline de agregação e carrega `dw.fact_opiniao_atributo` (atributo × semana).
- **Porque foi feito assim:** o enunciado pede diversidade estrutural e os tipos de sistemas de dados adequados (entregável 5); todas as fontes eram estruturadas (C2b-01). O MongoDB foi escolhido em vez do JSONB no PostgreSQL porque a diversidade de sistemas pesou mais do que o custo de mais um serviço (ADR-0019).
- **Números da implementação (09/11/2026):**
  - **Carga:** 1 276 674 reviews únicas e 448 080 produtos na janela de 31/10/2016 a 23/02/2020. As 11 013 reviews repetidas no ficheiro ficam sinalizadas (Q11).
  - **Facto:** 6 402 linhas, de 67 termos ao longo de 173 semanas.
  - **Idempotência:** a 2.ª carga no MongoDB insere e altera 0 documentos, e repetir o ETL altera 0 linhas.
  - **Validação:** a recontagem a partir dos ficheiros originais coincide com o facto em 3 semanas sorteadas. A precisão da correspondência é de 96 % [90,2 %; 98,4 %] numa amostra de 100 (pergunta 35).
  - **Memória:** a extração por blocos de 13 semanas baixou o pico do ETL de 2,7 GB para 0,6 GB.
  - **Valor preditivo:** as reviews não melhoram a previsão. Sozinhas, ficam pior do que o sazonal ingénuo nas 9 combinações. Juntas ao momentum, pioram-no nas 9, comparadas na mesma amostra.
- **Execução final (2026-12-10), com os falsos negativos do filtro corrigidos (P-07):** 605 837 reviews com correspondência (+9 379, +1,6 %) e 6 433 linhas no facto (+31). A conclusão não muda: juntas ao momentum, as reviews melhoram o MAE em 0 das 9 combinações (pergunta 44).
- **Alternativas rejeitadas:** JSONB no PostgreSQL (mais simples; mantém uma só tecnologia); ler os JSONL diretamente no ETL; não fazer.
- **Limitações:** ligação à ZAZA só por atributo (pressuposto documentado); reviews como sinal relativo de opinião online, nunca como procura; só 2 tecidos com volume suficiente; correspondência pelo texto, com 96 % de precisão numa amostra de 100 (23 marcadas à mão e 77 por um modelo de linguagem), sem resolver as variantes de cor de um anúncio; MongoDB num só nó; o Metabase não lê o MongoDB, e as reviews ficam fora dos dashboards porque não têm valor preditivo (decisão de 09/11; pergunta 34).
- **Como demonstrar:** um documento de produto no `mongosh`, com `details` variável; a agregação de extração; o facto no DW; a 2.ª carga com 0 alterações.
- **Para dominar:**
  - ler: `docs/fase9_reviews.md` (sobretudo §4, §6 e §10); `docs/decisoes/ADR-0019-reviews-amazon-mongodb.md` (desenho e perguntas do júri);
  - correr: `python -m src.utils.verificar_fase9` (14 verificações, ≈ 2,5 min) e `python -m pytest tests/test_fase9_reviews.py -m unitario` (15 testes, segundos);
  - autoavaliação: (1) Porque MongoDB e não JSONB? (2) Como é que a carga é idempotente sem transações entre os dois sistemas? (3) Que pressuposto liga as reviews à ZAZA e que limitação traz? (4) Porque é que extrair por blocos de semanas não muda o grão do facto? (5) Porque é que a comparação do `A_MOMENTUM_REV` tem de ser feita na mesma amostra?

## 9. Requisitos, perfis e plano de levantamento

- **O que é:** 7 perfis de utilização (Tabela 4.5); 35 requisitos (7 RSD, 10 RO, 9 RC, 9 RM; os RO9, micro-lotes, e RO10, reviews, formalizados a 11/12/2026) com prioridade MoSCoW e estado; plano de levantamento em seis etapas para o sistema (Tabela 4.1) e por processo (Tabela 4.2); método efetivamente seguido, sem acesso à empresa (4.2); ligação de cada RSD ao dashboard, ao critério de aceitação (escrito a posteriori, a 15/12/2026) e ao teste que o verifica (Tabela 4.16); critério de frescura do RO1 e do RO9 (Tabela 4.7); aprovações propostas na matriz perfil × processo (Tabela 4.11).
- **Porque foi feito assim:** ponto 4 do enunciado; o plano responde ao achado C2a-01.
- **Limitações:** perfis propostos, sem utilizadores reais; RO, RC e RM formalizados depois da implementação (o capítulo di-lo); o RM1 passou a implementado depois da auditoria (C2c-01). Estado a 15/12/2026, com o programa de excelência: 31 implementados, 4 parciais (RC8, RO7, RM7 e RM8) e nenhum por implementar; o RM9 passou a implementado para os modelos de produto do corte operacional (blocos 12 e 17 a 20).
- **Como demonstrar:** seguir um RSD da Tabela 4.6 até ao dashboard e ao teste (Tabela 4.16).
- **Para dominar:**
  - ler: `docs/relatorio/capitulos/cap4.typ` (secções 4.1 e 4.2; Tabelas 4.5, 4.15 e 4.16);
  - correr: abrir o dashboard de cada perfil principal da Tabela 4.12;
  - autoavaliação: (1) Como levantariam os requisitos numa empresa real, e porque por esta ordem? (2) O que fizeram em vez das entrevistas, e que risco isso traz? (3) Que requisitos Must estão parciais e porquê?

## 10. Indicadores de tendência e normalização pelo sortido

- **O que é:** indicadores por atributo × semana (`dw.fact_tendencia_atributo`): intensidade (unidades de talões de clientes fidelizados por par produto × loja ativo), crescimento e aceleração, e subidas ou quedas anómalas por z-score robusto (janela de 52 semanas, mínimo de 26, limiar 3,0): 77 subidas e 115 quedas. Um par está ativo a partir da segunda-feira da 1.ª reposição + 7 dias, durante 12 semanas (ADR-0008). Só se usam talões: o relatório de vendas é um subconjunto selecionado e nunca é somado aos talões (ADR-0007).
- **Porque foi feito assim:** separar «a empresa comprou mais» de «os clientes querem mais». Mais produtos em loja aumentam as vendas sem aumento de procura.
- **Alternativas rejeitadas:** vendas totais por semana (confundem sortido com procura); *sell-through* (falta o stock completo). Para o crescimento e as anomalias (ADR-0023, retroativo; alternativas reconstruídas depois e não testadas): crescimento semana a semana (mistura a estação com a tendência), resíduo de STL (teria de ser reajustada todas as semanas para não usar o futuro), z-score clássico (arrastado pelos próprios picos), CUSUM ou EWMA (mais parâmetros a afinar) e Isolation Forest (pontuação sem limiar natural, difícil de explicar).
- **Limitações:** só clientes fidelizados, não o total das vendas; janela de 12 semanas por par; ε = 0,05, 30 pares, janela de 52/26 semanas e limiar 3 fixados sem comparar alternativas (I50); o limiar não é uma probabilidade de falso alarme.
- **Curva de limiares (P-11, descritiva, 15/12/2026):** de |*z*| ≥ 2 a |*z*| ≥ 3,5, os alertas persistem mais do que a taxa de base em toda a grelha, nos dois sentidos (*lift* mínimo 3,50), e um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta (subida 46,7 % contra 41,2 %; queda 72,0 % contra 58,6 %). Em parte, isto vem da construção (a mesma linha de base e a inércia das séries), por isso não mostra que o limiar 3 seja melhor do que outro; o limiar não muda (emenda ao ADR-0023).
- **Como demonstrar:** dashboard 1.
- **Explicar um alerta com uma linha real** (relatório, §7.1, eq. (7.1) a (7.7); atributo e semana escolhidos por uma regra escrita antes, em `docs/relatorio/figuras/cap7_exemplo_indicadores.sql`): *long sleeve*, semana de 2020-01-27. Intensidade 0,409 contra 0,248 um ano antes; crescimento homólogo 0,431 (+53,9% em i + ε; +64,7% sem o ε); mediana das 52 semanas anteriores −0,028 e MAD escalado 0,145, logo z = 3,17 ≥ 3: subida anómala. O alerta vem de a subida ser grande face à variação habitual da categoria, não só do seu tamanho.
- **Para dominar:**
  - ler: `docs/decisoes/ADR-0023-indicadores-de-tendencia.md` (porquê cada parâmetro e perguntas do júri); `src/analise/indicadores.py` (docstring: regra do fim da semana; `LIMIAR_Z` e `JANELA_Z`; `_zscore_robusto`, `_taxas`, `calcular_indicadores`); `src/analise/variaveis.py` (docstring e `lancamentos`: lançamento); `database/dw/08_factos_analiticos.sql` (comentário do topo: o relatório nunca é usado aqui);
  - correr: `python -m src.utils.verificar_fase5` (só leitura);
  - autoavaliação: (1) Porque dividir pelos pares ativos? (2) Porque não usaram o `sales.csv`, a fonte do artigo? (3) Porque um z-score robusto e não média e desvio-padrão?
  - resposta à (3): a média e o desvio-padrão são arrastados pelos próprios picos (um pico na janela alarga o desvio-padrão durante um ano e esconde os seguintes); a mediana e o MAD resistem, e o 1,4826 põe o MAD na escala do desvio-padrão sob normalidade (Leys et al., 2013). O limiar 3 é mais exigente do que os 2,5 que o artigo sugere por omissão: menos alertas a rever, menos sensibilidade. Os valores foram fixados sem comparar alternativas; dizê-lo se perguntarem (ADR-0023).

## 11. Regras anti-fuga de informação

- **O que é:** nenhum indicador, variável ou modelo usa informação posterior ao instante em que seria calculado. Exemplos: o indicador da semana *s* só usa talões com dia anterior a *s* + 7; as variáveis aos 14 dias só usam talões anteriores à origem e semanas de reposição terminadas; o Google Trends da semana em curso não entra (I54); a escala do MASE usa só semanas terminadas antes da origem.
- **Porque foi feito assim:** sem estas regras, os resultados seriam otimistas e inválidos (ADR-0009).
- **Como é testado:** testes de perturbação com dados reais (alterar o futuro não muda o passado) e testes de que nenhum passo incremental carrega informação futura.
- **Limitações:** as regras são testadas, não provadas; a avaliação de 2019 não é independente, porque o desenho foi afinado com esses dados.
- **Fontes (E14):** a definição de fuga é a de Kaufman et al. (2012): usar informação sobre o alvo que não estaria legitimamente disponível no momento da previsão. Os mesmos autores contam como fuga as decisões de desenho tomadas a olhar para os dados de avaliação, e Gelman e Loken (2014) explicam porque essas escolhas tornam os resultados otimistas mesmo sem intenção: é o caso de 2019. A H-02 foi uma fuga do alvo, não do futuro (Prokhorenkova et al., 2018), e a correção fora da dobra não é perfeita nos valores com poucos produtos. As regras P-04 a P-07 seguem a lógica do pré-registo (Nosek et al., 2018), mas o registo foi interno.
- **Como demonstrar:** correr os testes e explicar um deles.
- **Para dominar:**
  - ler: as docstrings de `src/analise/indicadores.py` e `src/analise/variaveis.py` (regras anti-fuga e escala do Google Trends, ADR-0021); `src/analise/deteccao_precoce.py` (`treino_e_teste`, `previsoes_fora_da_dobra`: H-02); `src/analise/avaliacao.py` (`escala_mase`: só semanas anteriores); `tests/test_fase3_factos.py` (`test_nenhum_passo_incremental_carrega_informacao_futura`); `tests/test_fase5_analise.py` (`test_variaveis_reais_nao_usam_dados_da_origem_em_diante`); `tests/unitarios/test_escala_gt.py`;
  - correr: `python -m pytest "tests/test_fase5_analise.py::test_variaveis_reais_nao_usam_dados_da_origem_em_diante" "tests/test_fase5_analise.py::test_origem_movel_nao_usa_alvos_futuros" -q` (de integração: precisam do DW); o teste da Fase 3 é `completo` e demora vários minutos: `python -m pytest "tests/test_fase3_factos.py::test_nenhum_passo_incremental_carrega_informacao_futura" -m completo`;
  - autoavaliação: (1) Dê um exemplo concreto de fuga de informação que o sistema evita. (2) Como é que um teste de perturbação deteta uma fuga? (3) Porque é que a avaliação de 2019 não é independente?

## 12. Deteção precoce

- **O que é:** para cada produto, aos 14 dias do lançamento, um modelo HistGradientBoosting prevê as unidades de talões dos dias 14 a 83 (10 semanas). Compara quatro conjuntos de variáveis (`P_M0` base: atributos, mês e a distribuição decidida até ao dia 14, sem talões; `P_M1_GT` com Google Trends; `P_M2_TALOES` com os talões das duas primeiras semanas; `P_M3_TALOES_GT` com ambos) e um ingénuo por categoria. Gera alerta quando a previsão fica acima do percentil 90 das previsões fora da dobra do treino (H-02, emenda de 2026-12-10 ao ADR-0010).
- **Resultados (origens de 2019, 1 887 produtos; execução final de 2026-12-10, com a H-02):** o modelo com os talões dos primeiros 14 dias (`P_M2_TALOES`) melhora o modelo base (`P_M0`), que já usa a distribuição decidida pela empresa até ao dia 14: WAPE 0,490 → 0,426 e precisão no top-10% 0,386 → 0,506. A diferença na WAPE é −0,064 [IC 95%: −0,097; −0,041], com o M2 melhor nos 4 cortes. Alertas: 387 avaliáveis, com precisão de 33,1% e cobertura de 67,4% do top-10% real, contra 10% ao acaso.
- **Antes da H-02** (perguntas 42 e 47): WAPE 0,482 → 0,412, top-10% 0,530, 333 alertas, precisão 37,5%, 17 dias. Os números desceram porque os de antes eram otimistas.
- **Armadilha:** 0,506 (precisão da ordenação no top-10%) e 33,1% (precisão dos alertas) são métricas diferentes.
- **Porque foi feito assim:** o sinal útil para detetar cedo é o dos talões das primeiras semanas (ADR-0010).
- **Alternativas rejeitadas:** classificador binário top-10% sim/não (perde a ordenação); ordenar pelos talões D1–14 mais *k* dias de espera, sem modelo (fica como referência: D-03). Desde a auditoria final há também a referência log-linear R_LOGLINEAR_D14 e os cortes de 2018 com IC (P-06, `src/analise/experiencia_robustez.py`). Em 2018, a H1 foi confirmada (o M2 bate o M0 nas três métricas, com IC) e a H2 refutada: no top-10%, a regra sem modelo fica à frente do M2 (0,506 contra 0,456; pergunta 46). O M2 bate a log-linear na WAPE em 3 de 4 cortes, em 2018 e em 2019.
- **Limitações:** antecedência fixa por desenho (14 dias), mas medida contra a alternativa sem modelo: nos cortes de 2019, o M2 vale 14 dias de vendas, e os modelos sem talões (que já usam a distribuição decidida até ao dia 14) não batem a regra simples (D-03; `docs/fase5_analise.md` §7.5); os 14 dias são uma estimativa pontual (critério estrito): na prática, 11 a 14 dias, e, como a regra em *k* = 0 é a `R_REGRA_D14` da robustez, com a mesma média dos 4 cortes, o IC da diferença M2 − regra no top-10% de 2019 (+0,059 [−0,022; +0,143]) põe em 0 dias o limite inferior de um IC de 95% da antecedência (relatório, §7.6, ressalvas); nos de 2018, a regra já fica à frente no top-10% (H2 refutada); os alertas por atributo persistem 3,7 a 4 vezes mais do que a taxa de base, exceto as subidas das cores; sem lançamentos depois de 12/2019, por isso não há alertas atuais; o alvo inclui o efeito das reposições feitas depois do dia 14 (3929: 4 192 unidades; 5116: 1), por isso o alerta prevê vendas dada a reposição habitual da empresa, e não a procura intrínseca.
- **Programa de excelência (15/12/2026; experiências pré-registadas e só de leitura, que não substituem os resultados principais; textos em `docs/auditoria/2026-12-14-excelencia/resultados_*.md`):**
  - **Contra a decisão revelada da empresa (P-10): confirmada.** O M2 ordena melhor do que ordenar pelo stock até D+14, em 2018 e 2019, no Spearman e no top-10 % (por exemplo, 2018, top-10 %: +0,110 [+0,037; +0,184], 4 de 4 cortes; a célula com menos margem é 2019, top-10 %: +0,092 [+0,004; +0,184], 3 de 4). Dizer sempre o contexto: os cortes não são novos, o M2 também usa o stock, por isso o resultado era o provável, e o stock até D+14 inclui reposições que já podem reagir às vendas. O M0 fica abaixo do stock sozinho nas 4 células (descritivo).
  - **Curva de limiares (P-11, descritiva):** entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 %, a cobertura de 84,2 % a 55,3 % e os produtos marcados de 36,3 % a 12,5 %. Nenhum limiar é «melhor»: o P90 fica, porque escolher outro agora seria escolher pelo teste.
  - **Intervalos de previsão do M2 (P-12):** o intervalo empírico de 80 % está calibrado em 2018 (79,8 %) e cobre menos do que o nominal em 2019 (74,5 %; 74,45 % contra o limite de 75 %), sem assimetria clara: a ligação à deriva de nível não se sustenta. O sistema continua a dar previsões pontuais; os intervalos ficam num CSV.
  - **Descritivas (P-15, P-17 e P-18):** os talões são o grupo de maior peso no M2 em 2018 e 2019 (a ablação já o fazia esperar); a P-05 e a H1 são robustas às 11 configurações de hiperparâmetros (leitura sem IC, mais fraca do que a oficial), a H2 fica refutada em todas, e o tamanho do treino, sozinho, não explica a H2; os erros por segmento publicam-se sempre com o n.
  - **Recálculo por outro caminho de código (P-21):** o alvo e o IC de M2 − M0 na WAPE de 2019 (−0,064 [−0,097; −0,041]) reproduzem-se exatamente, sem `src.analise`. Não é independente: as definições são as mesmas e foi o grupo a escrevê-lo.
  - **RM9 completo:** os 5 modelos do corte operacional (os 4 HGB e o ingénuo) ficam em `modelos/`, com o commit, os parâmetros, o SHA-256 do treino e a distribuição fora da dobra, e um registo de versões; `python -m src.analise.artefactos` confere-os. A previsão por atributo e os cortes de avaliação não têm artefacto: reajustam-se em cada origem ou são determinísticos, com as previsões no `fact_previsao`.
- **Trabalho relacionado:** reagir às primeiras vendas é uma ideia conhecida (Fisher e Raman, 1996, resposta rápida na moda), mas a janela D+14 veio da análise exploratória, não da literatura. As imagens ficaram fora (D-01b); o GTM-Transformer (Skenderi et al., 2024) fica como referência multimodal, não reproduzida (relatório, cap. 1, «Trabalho relacionado e posição do grupo»; cap. 7, secção do Google Trends).
- **Como demonstrar:** dashboard 2.
- **Para dominar:**
  - ler: `src/analise/deteccao_precoce.py` (`CORTES_AVALIACAO`, `MODELOS`, `PERCENTIL_ALERTA`; `precisao_top`, `_codificar`, `previsoes_fora_da_dobra`, `previsoes_por_corte`, `avaliar`); `src/analise/variaveis.py` (`variaveis_d14`); `src/main_analise.py` (`HORIZONTE_PRODUTO` e `_deteccao`); `src/analise/artefactos.py` (RM9: `guardar_corte`, `prever`, `listar`); `src/analise/experiencia_robustez.py` (P-06); `docs/auditoria/2026-12-14-excelencia/resultados_empresa_d14.md`, `resultados_limiares.md` e `resultados_intervalos.md` (P-10 a P-12);
  - correr: `python -m pytest tests/test_fase5_analise.py -q`; `python -m src.analise.artefactos` (lista os modelos guardados e confere o SHA-256);
  - autoavaliação: (1) O que prevê o modelo, quando, e porquê aos 14 dias? (2) O que significam 33,1% de precisão e 67,4% de cobertura, e qual é a referência? (3) Porque o percentil 90 das previsões fora da dobra do treino como limiar? (4) Porque é que a H2 foi refutada, e o que isso muda na mensagem? (5) O M2 bate a decisão da empresa? Porque é que esse resultado «era o provável»? (6) O que quer dizer um intervalo de 80 % que cobre 74,5 % em 2019?

## 13. Previsão e avaliação

- **O que é:** previsão por atributo × semana a 1, 4 e 8 semanas, com origem móvel. Modelos: sazonal ingénuo (referência), ETS (Holt-Winters) e regressões sobre os resíduos com sinais (momentum dos talões; Google Trends em `A_GT`). Métricas: MAE em escala log, MASE, WAPE, viés e, desde a D-09, sMAPE e RMSE (na escala da intensidade; no nível produto, em unidades). Comparação emparelhada com intervalos de confiança de 95% por *bootstrap* em blocos de 28 dias (400 réplicas, semente fixa).
- **Resultados (origens de 2019):** a 1 semana, o momentum dos talões melhora o MAE face ao sazonal ingénuo em 12% na categoria, 6% na cor e 5% no tecido, onde o intervalo toca o zero. A 4 e 8 semanas, só a categoria mantém um ganho pequeno com o intervalo acima de zero (+0,055 [+0,023; +0,089] e +0,031 [+0,005; +0,054]); na cor não há ganho e no tecido, a 8 semanas, o momentum é pior (cap. 7, Tabela 7.10). De dezembro de 2019 a fevereiro de 2020, o momentum perde a 1 e 4 semanas (Tabela 7.11).
- **Fora das origens de 2019, o ganho não se repete (P-09, H3 refutada a 15/12/2026):** com o protocolo da Fase 6 e o início do teste em 2018-07-02, nas 27 origens do 2.º semestre de 2018, o ganho de MAE do momentum a 1 semana face ao sazonal ingénuo é +0,034 [−0,039; 0,083] na categoria, −0,059 [−0,186; 0,030] na cor e −0,014 [−0,089; 0,048] no tecido. Pela regra registada antes de correr, a hipótese é refutada: o ganho de 2019 fica demonstrado só nas origens que orientaram o desenho. O período não é virgem (foi treino das previsões de 2019), por isso também não é uma validação. **Frase para a defesa:** «o momentum ganhou ao sazonal ingénuo a 1 semana nas origens de 2019, que orientaram o desenho; não se repete no 2.º semestre de 2018 nem de dezembro de 2019 a fevereiro de 2020». Não dizer «o momentum melhora a previsão» sem este alcance.
- **Descritivos (P-14 e P-16):** nas origens de 2019, a 1 semana, o momentum erra menos do que o sazonal ingénuo em 42 de 50 origens na categoria, 39 de 50 na cor e 35 de 50 no tecido (em dez/2019–fev/2020: 5 de 8, 4 de 8 e 2 de 8). A autocorrelação a 52 semanas mediana dá «sazonalidade anual moderada» nos três tipos (0,333; 0,268; 0,375).
- **Monitorização (P-08, bloco 18):** com janelas de 4 origens, os modelos que batiam a referência em 2019 ficam assinalados em 16,4 % das janelas de 2019 e em 58,6 % das do período seguinte; não é validação.
- **Porque foi feito assim:** comparar sempre com uma referência simples e com a incerteza explícita (ADR-0011).
- **sMAPE e RMSE (D-09):**
  - o sMAPE confirma o MAE em todos os casos;
  - o RMSE também, exceto no tecido a 1 semana: o momentum dá +5,2 % de MAE e −1,6 % de RMSE, porque acerta mais vezes mas falha por mais em algumas semanas;
  - no nível produto, a ordem é a da WAPE: o M2 tem sMAPE 0,493 e RMSE 242,8 unidades (execução final de 2026-12-10).
- **Alternativas não testadas:** SARIMA de período 52 (com cerca de 3 ciclos anuais, poucas temporadas para a parte sazonal), Prophet e LightGBM global (mais parâmetros, mais risco de sobreajuste em séries curtas) (ADR-0011, opção B); o ETS só correu sem tendência. Não se sabe se mudariam a conclusão: são razões dadas antes de qualquer resultado, não resultados. O Holt-Winters ficou como representante dos modelos sazonais clássicos e não ganha ao sazonal ingénuo a 4 e 8 semanas. A tabela «Decisões de modelação» do cap. 7 (§7.5) junta estas opções e as da deteção (HGB, hiperparâmetros do teste 2a sem afinação, alvo em log1p, codificação pela média do alvo).
- **Limitações:** 2019 não é independente; só dez/2019 a fev/2020 é novo e a amostra é pequena; o 2.º semestre de 2018 (P-09), anterior e já usado no treino, também não confirma o ganho; o sMAPE e o RMSE não têm IC (o IC é só o do ganho em MAE).
- **Fontes (E14):** origem móvel com reajuste, o ETS em cada origem e as regressões todos os meses (Tashman, 2000); WAPE = erro absoluto médio ÷ valor real médio, que serve com zeros, ao contrário do MAPE (Kolassa & Schütz, 2007); *bootstrap* em blocos fixos de 28 dias de origens, sem sobreposição, sorteados com reposição (Davison & Hinkley, 1997, cap. 8), e não em blocos móveis sobrepostos.
- **Como demonstrar:** dashboards 3 e 4.
- **Para dominar:**
  - ler: `src/analise/previsao.py` (`HORIZONTES`, `INICIO_TESTE`, `SINAIS`, `MODELOS`; `tabela_origens`, `_regressoes`, `ets_por_origem`, `prever`); `src/analise/avaliacao.py` (docstring e `REPLICAS`, `BLOCO_DIAS`: *bootstrap* em blocos; `escala_mase`, `metricas`); `src/analise/catalogo_modelos.py`;
  - correr: `python -m src.utils.verificar_fase6` (só leitura, com a comparação com o sazonal ingénuo);
  - ler também: `src/analise/experiencia_atributo_2018.py` e `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md` (P-09: regra, texto a publicar e desvio declarado);
  - autoavaliação: (1) Porque é o sazonal ingénuo a referência certa? (2) Porque *bootstrap* em blocos e não simples? (3) Que decisão de negócio se toma com estes resultados? (4) O que mostrou a P-09, e porque é que um período anterior, já usado no treino, ainda assim conta contra o ganho de 2019?

## 14. Metabase e dashboards

- **O que é:** 7 dashboards, um por RSD, com 49 cartões desde 15/12/2026 (eram 47; entraram o «Aviso: execuções a rever» no 6 e a «Monitorização» no 4, ADR-0025), provisionados por código e de forma idempotente (`src/metabase/provisionar.py`); consultas SQL versionadas em `database/queries/`.
- **Mudanças de 15/12/2026 (E28, E29):** a tabela do dashboard 1 ordena pelo alerta (o momentum pode estar inflacionado no fim da série); cada dashboard tem um bloco «Como usar» (pergunta → ação → limite) só com números já publicados; o dashboard 2 tem a coluna «Ficou no top-10% real?»; o dashboard 7 tem a «% dos produtos vendidos em alerta» (`vw_loja_semana`, script 18). O `metabase_leitura` lê 17 objetos. As capturas do relatório (Figuras 7.7 a 7.13 e Anexo J) e o vídeo do plano B foram refeitos a 19/12/2026, já com estas mudanças. O Metabase lê só o esquema `dw`, com o papel `metabase_leitura`; as vistas sobre `ml` e `ctl` devolvem só agregados; portas só em `127.0.0.1`; partilha pública desligada.
- **Perfis (D-12, ADR-0020):**
  - cada dashboard fica numa coleção própria;
  - cada perfil da Tabela 4.5 tem um grupo e uma conta de demonstração (`<perfil>@zaza.local`), que só leem as coleções dos seus dashboards (Tabela 4.12);
  - o grupo «All Users» não lê nenhuma, porque as permissões do Metabase se somam.
- **Nomes (D-04, ADR-0017):** o site, a coleção e o administrador (`admin@zaza.local`) têm o nome da ZAZA. A ligação «Visuelle DW (só leitura)» guarda o nome do dataset, como as bases.
- **Dashboard 7:** planeamento e reposição por loja, sobre `dw.vw_loja_semana` (talões, reposições e produtos em alerta ativos na loja, sem identificadores de clientes).
- **Porque foi feito assim:** ferramenta aberta, baseada em SQL e fácil de correr em Docker (ADR-0012); a D-05 mantém o Metabase e documenta o pgAdmin para inspeção.
- **Alternativas rejeitadas:**
  - Superset (mais pesado), Power BI (licença e Windows), Streamlit (código à medida);
  - para o acesso por perfil, a filtragem por linha (*sandboxing*), que só existe na edição paga.
- **Limitações:**
  - contas de demonstração, com uma palavra-passe comum de desenvolvimento;
  - a vista por loja demora 5 a 7 s por consulta;
  - o arranque leva ≈ 2 min e o provisionamento ≈ 7 min.
- **Como demonstrar:** dashboards 1 a 7; entrar com `planeamento@zaza.local` e mostrar que só vê os dashboards 1, 2, 3 e 7.
- **Para dominar:**
  - ler: `src/metabase/provisionar.py` (`provisionar`, `arquivar_obsoletos`, `seguranca`, `verificar`); `src/metabase/dashboards.py` (`DASHBOARDS` e `PERFIS`); `database/queries/01_tendencias_atributo.sql` a `07_lojas.sql`; `database/dw/11_vistas_bi.sql`;
  - correr: `python -m src.utils.verificar_fase7` (só leitura);
  - autoavaliação: (1) Porque é que o Metabase só lê o esquema `dw`? (2) Como se recriam os dashboards do zero? (3) O que vê hoje o responsável de uma loja e o que falta?

## 15. Testes e reprodutibilidade

- **O que é:** testes `pytest` por fase (17 ficheiros `tests/test_fase*.py`, mais os dos componentes do programa de excelência, como `tests/test_reprocessamento.py`) contra bases reais em contentor, com os marcadores `lento` e `completo` (fora da bateria por omissão do `pytest.ini`) e `dados` (precisam dos CSV); verificadores só de leitura (`verificar_fase4` a `verificar_fase7` e `verificar_fase9`); manifesto SHA-256 dos CSV.
- **Verificado na auditoria de 08/11/2026** (clone limpo, Windows): 208/208 testes (201 rápidos, 5 `completo`, 2 `lento`); pipeline completo em ≈ 24,5 min; Metabase recriado numa stack isolada (12/12), por isso o estado «RM1 parcial» pode ser corrigido (C2c-01).
- **Execução final de 2026-12-10:** 401 testes, todos a passar: 390 rápidos (48 min; o único que falhou comparava com os 37,5% fixos, foi corrigido e repetido), 5 `completo` (22 min) e 6 `lento` (8 min); verificadores 30/30, 18/18, 13/13, 13/13 e 14/14 (fases 4, 5, 6, 7 e 9).
- **Verificação final de 2026-12-11:** 445 testes; 444 aprovados e 1 ignorado (o da conversão inicial do relatório, que precisa do pandoc): 433 rápidos (30 min), 5 `completo` (17 min) e 6 `lento` (6 min); os mesmos verificadores voltaram a passar. Se perguntarem pelo ignorado: o pandoc só serviu a conversão única do Markdown para Typst (ADR-0022), não faz parte do sistema.
- **Bateria final de 2026-12-19** (a que vale para a entrega; `docs/auditoria/2026-12-19-bateria-final.md`): 970 testes; 969 aprovados e 1 ignorado (o mesmo, do pandoc): 956 rápidos (46 min), 6 `completo` (18 min) e 7 `lento` (9 min); 712 unitários; verificadores 30/30, 18/18, 13/13, 13/13 e 14/14. A 1.ª passagem por omissão deu 4 falhas e 3 erros, todos em `tests/test_reprocessamento.py`: um defeito de integração entre o E50 e o RC8, corrigido e testado antes da 2.ª passagem (pergunta 97; bloco 21).
- **Porque foi feito assim:** testes de aceitação por fase, que reconciliam com os dados reais (RM4; ADR-0016).
- **Pirâmide de testes (D-08, ADR-0016):**
  - na base, 712 testes unitários a 19/12/2026 (249 a 11/12; `pytest -m unitario`), com dados sintéticos e valores calculados à mão;
  - a CI no GitHub corre o `ruff` e esses testes em cada PR, sem bases (a 19/12/2026: 708 aprovados e 4 ignorados, por faltarem na CI o pandoc, o Typst e a fonte Carlito);
  - o *hook* de pré-commit do Git recusa ficheiros com mais de 5 MB, dados brutos e ficheiros `.env`, e corre os unitários; só atua nos clones onde foi ativado e contorna-se com `--no-verify`, por isso a barreira comum é a CI.
- **Ambiente fixado (D-07, ADR-0015):** `requirements.lock`, validado num venv novo. Desde 15/12/2026, as duas bases estão fixadas em `postgres:16.15` no Compose (E32; os contentores recriam-se no próximo `up -d`), e um teste falha se a tag mudar.
- **Scripts SQL aplicados (ETL-09, E32):** `database/dw/manifesto_sha256.csv` guarda o SHA-256 de cada script aplicado, e um teste unitário compara-o com os ficheiros na CI e no *hook*, sem DW. Um script novo tem de acrescentar a sua linha (o 18 entrou a 15/12).
- **Alternativas rejeitadas:**
  - só unitários, que não reconciliam com os dados reais;
  - só o *hook* local, sem CI, porque ninguém veria o resultado nos PR.
- **Limitações:**
  - a bateria de aceitação demora mais de 1 hora com as longas, e corre à mão porque precisa dos dados;
  - a cobertura de código não é medida.
- **Como demonstrar:**
  - `python -m pytest -m unitario` ao vivo;
  - a CI verde num PR;
  - o registo de uma execução da bateria de aceitação.
- **Para dominar:**
  - ler: `pytest.ini` (marcadores); `tests/test_fase3_factos.py` (idempotência, retoma, equivalência); `src/utils/integridade.py` (`verificar`); secção 3 do relatório da auditoria;
  - correr: `python -m pytest -q` (o `pytest.ini` já exclui os `lento` e os `completo`);
  - autoavaliação: (1) Que tipos de teste existem e o que verifica cada um? (2) Como se prova que o sistema é reproduzível noutro computador? (3) O que falta na estratégia de testes e como vai ser resolvido?

## 16. Big data e os 5 V (achado C1-01; base em `docs/enquadramento_5v.md`)

- **Números verificados a 10/11/2026 (o DW, a 2026-12-10):**
  - origem com 863 MB, 3,18 M de linhas de talões, 129 lojas e 665 285 clientes;
  - DW principal com 2,6 GB, dos quais 1,4 GB na `raw` (2,3 GB e 1,2 GB a 10/11; a diferença é a 2.ª extração das reviews, com a P-07, e as tabelas da robustez);
  - 1,28 M de reviews no MongoDB;
  - 14 631 registos em quarentena.
- **Os 5 V** (tabela completa em `docs/enquadramento_5v.md`):
  - **volume:** real, mas moderado (gigabytes);
  - **velocidade:** emulada e medida. Um micro-lote de uma semana demora cerca de 52 s, dos quais 13 a 14 s de ETL (D-02; medido a 2026-12-10);
  - **variedade:**
    - estruturados: CSV e Google Trends;
    - semiestruturados: JSON das reviews, em MongoDB (ADR-0019);
    - o texto das reviews fica guardado, mas não é analisado;
  - **veracidade:** regras Q01 a Q13, quarentena, manifesto SHA-256 e regras anti-fuga testadas;
  - **valor:** nos cortes de 2019, a deteção poupa 14 dias de vendas (estimativa pontual: 11 a 14 na prática, e um IC de 95% começaria em 0 dias; bloco 12), e os alertas acertam 33,1 % (em 2018, a regra sem modelo fica à frente no top-10 %).
- **Escalabilidade:** estimada a partir das medições atuais, não medida (relatório, §1.4, tabela «Caminho de escala»): a 10×, o primeiro limite é a carga inicial dos factos em memória (1,4 GB hoje; mitigação já testada: carga inicial antiga + incrementos) e a análise, que relê o histórico em cada lote (mitigação: D1–14 no DW e painel incremental). A partição da `raw` serve a retenção (P-03), não a velocidade. Distribuir só depois de agregar no motor e usar armazenamento colunar. O CDC é velocidade, não volume.
- **Medições do programa de excelência:** os tamanhos por camada e os tempos das consultas foram medidos a 15/12/2026 (P-20, bloco 23; porque é que o DW é três vezes maior do que a origem: pergunta 79). A escala foi medida a 18/12/2026 (P-19, registada a 14/12: lote da semana de pico, memória de cinco cargas iniciais e custo dos incrementos), com H1, H2 e H3 confirmadas: na semana de pico, o passo dos talões cresce aproximadamente na proporção das linhas; o pico de memória da carga inicial é linear nas linhas; e os incrementos custam mais por linha do que a carga em massa. Números na pergunta 81, no relatório (§1.4, tabela «Caminho de escala», e Anexo H.7) e em `docs/fase10_microlotes.md` §4.2.
- **Para dominar:**
  - ler: cap. 1 e 2 do relatório; secção 3 do relatório da auditoria;
  - correr: `SELECT pg_size_pretty(pg_database_size(current_database()));` em cada base;
  - autoavaliação: (1) Porque é que isto é um cenário de big data, se cabe num portátil? (2) Que V são reais e quais são emulados? (3) O que mudaria com 10× e 100× o volume?

## 17. Agendamento e aviso de falhas (RO7, parcial; ADR-0025)

- **O que é:** `python -m src.agendamento` mostra a tarefa semanal (um micro-lote na base de demonstração, à segunda-feira às 06:00) e só a regista com `--registar`: `Register-ScheduledTask` no Windows, com a pasta de trabalho na raiz do projeto, ou uma linha marcada no cron, no Linux. Registar de novo substitui a tarefa, e `--remover` apaga-a. O aviso de falhas é passivo, em três sítios: o código de saída do micro-lote (0 sucesso, 2 recusado, 1 erro), que o Agendador guarda e o cron escreve no registo; o cartão «Aviso: execuções a rever» do dashboard 6, sobre `dw.vw_execucoes_falhadas` (falhas sem sucesso posterior da mesma etapa e execuções presas há mais de 2 h); e `--verificar`, que sai com 3 quando há algo a rever e com 1 quando o DW não responde.
- **Porque foi feito assim:** a carga semanal não pode depender de alguém se lembrar de a correr, e uma falha tem de se ver sem abrir a base. Para um lote por semana, o agendador do sistema operativo chega, e a vista reutiliza o `ctl` que já existia.
- **Alternativas rejeitadas:** um orquestrador (Airflow, Prefect, Dagster: mais um serviço e outra base de metadados, já rejeitado no ADR-0018); notificação ativa por e-mail ou alerta do Metabase (precisa de um canal que o projeto não tem; seria um 5.º serviço); só documentar.
- **Limitações:** sem e-mail nem mensagem; com o Docker parado, nada chega à base, e o aviso só existe fora dela (o código de saída, ou o 1 de `--verificar`); o registo real no Agendador e no cron nunca foi exercitado; por omissão, a tarefa do Windows só corre com a sessão iniciada e o Docker Desktop ativo; depois de 2020-02-24, cada lote é recusado (código 2).
- **Porque é parcial:** o RO7 pede agendar e notificar. Agendar está feito; notificar quer dizer que o aviso chega a alguém sem que o vá procurar, e o nosso aviso é passivo.
- **Como demonstrar:** `python -m src.agendamento` (mostra o comando, sem registar) e `python -m src.agendamento --verificar --base visuelle_dw` (a 15/12/2026, saída 0: a única falha do DW principal, a execução 9, já tem um sucesso posterior); o cartão no dashboard 6. Nunca registar a tarefa na apresentação: avançava a base de demonstração.
- **Para dominar:**
  - ler: `src/agendamento.py` (docstring, `comando_windows`, `linha_cron`, `verificar`); `database/dw/18_operacao_monitorizacao_e_lojas.sql` (`vw_execucoes_falhadas`); ADR-0025;
  - correr: `python -m pytest tests/unitarios/test_agendamento.py -q`;
  - autoavaliação: (1) Porque não um orquestrador? (2) O que acontece ao aviso se o Docker estiver parado? (3) Porque é que o RO7 fica parcial e não implementado?

## 18. Monitorização retrospetiva dos modelos (RM7, parcial; ADR-0025, P-08)

- **O que é:** a vista `dw.vw_monitorizacao_modelo` tem, para cada tipo × modelo × horizonte da previsão por atributo, uma linha por janela de 4 origens consecutivas com alvo observado: o MAE do modelo e o do sazonal ingénuo nas mesmas linhas, a marca `deriva` (MAE do modelo ≥ MAE da referência, sem margem), o período e a data em que o alerta podia ser dado. O cartão «Monitorização» do dashboard 4 mostra a última janela de cada série e só escreve «deriva» nas 13 séries do grupo A (as que batiam a referência em 2019 com IC > 0).
- **Porque foi feito assim:** a regra e a janela foram registadas antes de se calcular qualquer janela (P-08), para que a leitura saísse da regra e não da vontade. A ação associada é «rever o modelo ou voltar à referência», não «retreinar», porque o retreino já é periódico.
- **Resultado (P-08, 15/12/2026): «o mecanismo comporta-se como descrito».** No grupo A, 100 de 611 janelas de 2019 assinaladas (16,4 %) e 17 de 29 no período de 2019-12-23 a 2020-02 (58,6 %); não é validação, porque o resultado agregado desse período já era conhecido e são 29 janelas sobrepostas. No grupo B, um alerta quer dizer que o modelo não bate a referência, e não deriva (63,6 % e 65,5 %). A H2 passou com uma margem de 3 janelas.
- **Alternativas rejeitadas:** monitorização prospetiva com uma tabela só de acréscimo de previsões com alvo futuro (obrigava a mudar `previsao.py`, a criar uma tabela e a reexecutar a análise); um teste estatístico de deriva (poucas origens no fim da série).
- **Limitações:** retrospetiva, sobre as previsões guardadas, que acabam nas semanas-alvo de fevereiro de 2020: não diz se a rutura de março de 2020 seria assinalada; mede a perda de vantagem face à referência, não a mudança face ao próprio passado do modelo; na base de demonstração, o grupo A tem 11 séries e não 13 (outra execução). A revisão declarou que o cartão correu no Metabase antes da execução da P-08 (4 das 29 janelas visíveis), sem efeito na leitura.
- **Porque é parcial:** faltam as previsões prospetivas imutáveis e uma regra de revisão validada.
- **Como demonstrar:** o cartão no dashboard 4; `docs/auditoria/2026-12-14-excelencia/resultados_monitorizacao.md`.
- **Para dominar:**
  - ler: P-08 em `docs/ideias.md` (regra, hipóteses e leituras); `database/dw/18_operacao_monitorizacao_e_lojas.sql` (`vw_monitorizacao_modelo`); `src/analise/experiencia_monitorizacao.py`;
  - correr: `python -m pytest tests/test_operacao_monitorizacao_dw.py -q` (só lê o DW principal);
  - autoavaliação: (1) O que mede a marca «deriva», e o que não mede? (2) Porque é que o grupo B não se lê como deriva? (3) Porque é que este resultado não é validação?

## 19. Cópias de segurança e teste de restauro (RM8, parcial; ADR-0024)

- **O que é:** `python -m src.utils.copias guardar --destino PASTA` faz `pg_dump -Fc` de `visuelle_origem`, `visuelle_dw` e `metabase_app` e `mongodump --archive --gzip` de `reviews_amazon`, dentro dos contentores, com um manifesto (SHA-256, tamanhos, commit, versões e uma impressão de cada tabela, tirada no mesmo instantâneo do dump). `verificar --origem PASTA` confere os SHA-256, restaura cada cópia numa base temporária, compara-a com a impressão e apaga-a.
- **Porque foi feito assim:** a reconstrução a partir das fontes imutáveis continua a ser o caminho principal (45 a 75 min, estimados), mas não devolve as alterações feitas à mão no Metabase nem o histórico do controlo. Uma cópia que nunca foi restaurada não prova nada, por isso o restauro é testado.
- **Alternativas rejeitadas:** `pg_dumpall` (levaria os instantâneos, cerca de 5,5 GB, e os papéis com os hashes das palavras-passe); cópia física com WAL (pgBackRest: desproporcionada num só computador); copiar os volumes (obriga a parar a stack); servidor próprio para os metadados (no mesmo disco não separa a falha).
- **Limitações:** no mesmo disco (protege de erros lógicos, não de uma avaria); sem agendamento nem cifra; destino recusado no repositório, noutro repositório Git e no OneDrive, mas não noutras pastas sincronizadas; sem a `METABASE_ENCRYPTION_KEY`, o dump do `metabase_app` guarda em claro a palavra-passe da ligação ao DW; um restauro traz de volta um titular eliminado (bloco 20); a execução real sobre as quatro bases e o RTO do restauro estão por medir.
- **Como demonstrar:** resposta preparada; o teste de integração (`tests/test_copias_restauro.py`), que mostra também que a comparação deteta uma diferença.
- **Para dominar:**
  - ler: ADR-0024 (RPO, RTO e recuperação a sério); `src/utils/copias.py` (`guardar`, `verificar`, `validar_destino`, `validar_temporaria`: a lista branca das bases temporárias);
  - correr: `python -m pytest tests/unitarios/test_copias.py -q`;
  - autoavaliação: (1) Uma cópia no mesmo disco é uma cópia de segurança? (2) Porque se compara com o manifesto e não com a base atual? (3) Qual é o RPO e o RTO?

## 20. Proteção de dados: eliminação de um titular e papel só de leitura (RC8, parcial; E51)

- **O que é:**
  - `python -m src.utils.eliminar_titular (--cliente-id N | --user-id X) --base NOME_DW [--origem] [--mongo]` apaga um titular da origem, da `raw`, da `stg`, de `dw.fact_compra`, da quarentena e do MongoDB. Por omissão só simula; recusa as bases principais (só com `--executar` e `--permitir-base-principal`); lê todas as bases antes de escrever. O pedido fica numa lista de supressão fora do Git, que o `importar_origem`, o `importar_reviews` e a extração aplicam, para o titular não voltar numa reimportação dos ficheiros imutáveis;
  - o papel `etl_leitura` só tem `SELECT` no esquema `origem`; um `INSERT` ou um `CREATE` dá «permission denied», mesmo que a sessão desligue o modo só de leitura.
- **Porque foi feito assim:** a aterragem é imutável e a reconstrução parte dela, por isso apagar só no DW não chegava. O papel passa a proteção da origem da transação para o utilizador.
- **Alternativas rejeitadas:** apagar à mão em cada tabela (esquecia a `stg` e a reimportação); retenção por janela (P-03, opção B: continua proposta); aplicar a eliminação ao sistema académico (mudaria os números publicados e as reconciliações).
- **Limitações:** testado só em bases temporárias; os agregados não são recalculados (só listados); a lista dos clientes anómalos no código edita-se à mão, e o histórico do Git mantém os pseudónimos; um restauro de uma cópia traz o titular de volta. Na origem principal, o papel ainda não existe e o `.env` não tem `ORIGEM_LEITURA_*`: o ETL lê com o dono e avisa.
- **Porque é parcial:** a base jurídica, os prazos de conservação e a resposta aos titulares são decisões da organização, que o projeto não toma.
- **Como demonstrar:** a simulação numa base temporária, que conta por tabela e não altera nada; o teste `tests/test_protecao_dados.py`.
- **Para dominar:**
  - ler: P-03 e as suas emendas em `docs/ideias.md`; emendas de 2026-12-15 aos ADR-0014 e ADR-0001; `src/utils/eliminar_titular.py`; `src/utils/supressao.py`;
  - correr: `python -m pytest tests/unitarios/test_eliminar_titular.py tests/unitarios/test_lista_supressao.py -q`;
  - autoavaliação: (1) Porque é que a reimportação traria o titular de volta? (2) Porque não apagaram um cliente no DW principal? (3) O que falta ao RC8?

## 21. Reprocessamento a partir da `raw` e manifesto dos scripts SQL (E50, E32)

- **O que é:**
  - `python -m src.utils.verificar_reprocessamento` reconstrói os factos numa base temporária só a partir da `raw` de um DW, com o código de carga do ETL (um extrator da `raw` no lugar do da origem), e compara-os com os do DW por chaves naturais, nos dois sentidos. Não abre a origem nem o MongoDB, e o DW só é lido;
  - o manifesto `database/dw/manifesto_sha256.csv` e um teste unitário verificam a regra ETL-09 (um script aplicado não se edita) na CI e no *hook*, sem DW.
- **Porque foi feito assim:** guardar cada incremento na `raw` só se justifica se o reprocessamento existir; agora tem comando e testes. A regra ETL-09 só se verificava com um DW à mão.
- **Resultado:** a primeira extração das reviews (anterior à recarga de 2026-12-10), lida da `raw` e transformada com a regra da P-07, dá as mesmas 6 433 linhas do facto: a recarga não precisava de voltar ao MongoDB. A recuperação da Q08 não se conta como ganho (0 casos).
- **Defeito encontrado na bateria final (19/12/2026; pergunta 97):** o E50 e o RC8 foram feitos em ramos próprios e juntos por *cherry-pick* a 15/12. O RC8 passou a lista de supressão como 4.º argumento de `FonteInterna.extrair`, e o extrator da `raw` ficou com 3 argumentos e sem a lista. O teste unitário fixava a assinatura antiga; só os testes de integração o mostraram (4 falhas e 3 erros). Correção (`fe2534d`): o extrator da `raw` tem o contrato do da origem e aplica a lista aos talões, para um titular eliminado não voltar num reprocessamento; o teste unitário passa a exigir a assinatura de `FonteInterna.extrair` (falha na CI se voltar a divergir), e um teste de integração novo confirma que, com um cliente na lista, a origem e a `raw` dão as mesmas linhas, sem ele.
- **Limitações:** a comparação dos cinco factos com o DW principal parou a 19/12/2026 com o defeito acima e, depois da correção, passou no mesmo dia (5 398 331 linhas iguais, 0 diferenças, em 6 min 17 s, numa base temporária de 1,5 a 2 GB); a comparação cobre só os factos; a `raw` não regista ausências. O manifesto pode ser «aceite» mudando a linha: a barreira é a revisão do commit.
- **Como demonstrar:** resposta preparada (≈ 5 min ao vivo): `python -m src.utils.verificar_reprocessamento --fontes fact_opiniao_atributo --reviews-primeira-extracao`.
- **Para dominar:**
  - ler: emenda de 2026-12-15 ao ADR-0002; `src/etl/extratores/extract_raw.py`; `src/bootstrap/criar_dw.py` (`ler_manifesto_sql`, `problemas_manifesto`);
  - correr: `python -m pytest tests/unitarios/test_scripts_sql_aplicados.py -q`;
  - autoavaliação: (1) Conseguem reprocessar sem a origem? Como o provam? (2) Como sabem que ninguém editou um script SQL depois de aplicado?

## 22. Experiências pré-registadas do programa de excelência (P-08 a P-21)

- **O que é:** experiências só de leitura, cada uma com a regra de leitura registada em `docs/ideias.md` antes de correr (commit de 14/12), uma só execução, o resumo MD5 das tabelas de resultados igual antes e depois e uma revisão cética. Os textos a publicar saíram mecanicamente das regras (`docs/auditoria/2026-12-14-excelencia/resultados_*.md`).
- **Resultados, pela ordem em que se dizem:**
  - **P-09 (H3) refutada:** o ganho do momentum a 1 semana não se repete no 2.º semestre de 2018 (bloco 13). Dizer com o mesmo destaque dos favoráveis;
  - **P-10 confirmada:** o M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas (bloco 12);
  - **P-08:** «o mecanismo comporta-se como descrito», e não é validação (bloco 18);
  - **P-12:** intervalo de 80 % calibrado em 2018 e a cobrir menos do que o nominal em 2019, sem assimetria que sustente a deriva de nível (bloco 12);
  - **P-11 e P-14 a P-18:** descritivas (blocos 10, 12 e 13);
  - **P-21:** recálculo por outro caminho de código, com reprodução exata (bloco 12);
  - **P-13:** retirada antes do registo, porque o resultado já era provável; a hipótese do fim dos lançamentos fica «não testada».
- **O que nunca dizer:** que algum destes resultados é uma validação independente. Os cortes e as origens já tinham sido vistos, e cada registo diz o que o grupo já sabia antes de correr. Os resultados principais (P-04 a P-07) não mudam.
- **Para dominar:**
  - ler: a secção «Pré-registo do programa de excelência» de `docs/ideias.md` e os `resultados_*.md`;
  - autoavaliação: (1) O que é um pré-registo interno, e porque não é um registo público? (2) Que resultado desfavorável publicaram e o que mudou na mensagem? (3) Porque é que a P-13 foi retirada?

## 23. Desempenho das consultas e tamanho por camada (P-20; RO5)

- **O que é:** um script só de leitura (`docs/auditoria/desempenho-2026-12-15/p20_desempenho.py`) que mede as 47 consultas registadas dos dashboards, a frio e a quente, em SQL e pela API do Metabase; guarda os planos `EXPLAIN (ANALYZE, BUFFERS)` das mais lentas e da extração de talões; e mede o tamanho de cada base, esquema e tabela, com o fator face às entradas.
- **Porque foi feito assim:** o RO5 dizia que não tinha havido avaliação formal de desempenho, e os volumes publicados eram de datas diferentes. As hipóteses e a regra de leitura (os limites de 1 s e 10 s de Nielsen, 1993) foram registadas antes de medir (P-20), e o texto publicado saiu delas.
- **Resultados (2026-12-15, um portátil):**
  - **H1 confirmada:** a quente e pela API, 42 cartões em 1 s ou menos, 5 entre 1 e 10 s (os 4 da `dw.vw_loja_semana` e o MASE) e nenhum acima; o Metabase acrescenta cerca de 50 ms por cartão;
  - **H2 refutada:** a extração semanal usa `ix_compra_data_hora`, mas a carga inicial percorre o índice da chave primária, e não a tabela inteira (`Seq Scan`), como o registo previa;
  - **tamanhos:** DW de 2,6 GB (`raw` 1 479 MB, `dw` 721 MB, `ml` 393 MB e `ctl` 17 MB); os índices são 38,2% do DW; o DW ocupa 4,1 vezes as entradas.
- **Alternativas:** não houve comparação de métodos; o registo fixou a medição. Ficou de fora um teste com vários utilizadores em simultâneo.
- **Limitações:** uma máquina, uma data e uma execução, sem IC; a cache do sistema operativo não é controlada a frio; um só utilizador; a vista da loja não foi reescrita (o nó mais caro é um `Incremental Sort` que passa em parte a disco), porque a regra não o previa.
- **Como demonstrar:** resposta preparada, com `resultados_desempenho.md` e a tabela do desempenho no cap. 8. Não correr ao vivo: a medição a frio reinicia o contentor do DW.
- **Para dominar:**
  - ler: `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md` («Aplicação mecânica da regra de leitura» e «Observações descritivas»); P-20 em `docs/ideias.md`; a nota de 2026-12-15 no ADR-0020;
  - autoavaliação: (1) Porque é que a H2 foi refutada, e isso é um problema? (2) Porque é que a vista loja × semana demora 4 a 5 s? (3) Porque é que o DW ocupa três vezes a origem (pergunta 79)?

## 24. Reprodução do sistema final (P-22 e P-23; RM1)

- **O que é:** duas reproduções registadas a 14/12/2026, com o critério fixado antes de correr:
  - a de raiz (P-22): no computador do grupo, a partir de um clone limpo, em bases temporárias nos mesmos servidores, comparada tabela a tabela pela contagem e pela soma de `hashtext` (no MongoDB, por SHA-256), com uma lista fechada das tabelas que podem diferir;
  - a de um membro do grupo, na sua máquina, só com o README (P-23), com um guia, um formulário e um script de contagem (`docs/auditoria/reproducao-membro-2026-12-16/`).
- **Porque foi feito assim:** as reproduções anteriores (31/10 e 07–08/11) eram do sistema de então, sem o MongoDB nem as correções P-04 a P-07. Fixar o critério antes impede que a leitura dependa do resultado.
- **Resultado da P-22 (15/12/2026): «não equivalente».** 41 das 42 tabelas que tinham de ser iguais e as 2 coleções MongoDB ficaram iguais; verificadores 30/30, 18/18, 13/13 e 14/14; cerca de 38 min. Difere só `ctl.script_sql` (6 SHA-256, por fins de linha, da história do DW principal). Começou apesar de uma pré-condição falhada pela mesma razão, como desvio declarado. Nenhum número publicado muda.
- **Resultado da P-23 (19/12/2026): «reproduzida com desvios».** Um membro do grupo, na sua máquina (Windows 11, i9-14900HX, 29,7 GB de RAM), seguindo o README do commit `e23624a`, criou de raiz os contentores, os volumes e o MongoDB, o que a P-22 não testava. Critério cumprido nas quatro partes: verificadores 30/30, 18/18, 13/13 e 14/14; 32 de 32 contagens; 587 testes unitários aprovados e 2 ignorados; as 7 leituras, as WAPE de 2019 (0,426 e 0,490) e o IC iguais. Cerca de 45 min de execução e 2 h 25 min de relógio. Desvios ao README: com a saída redirecionada para `Tee-Object`, o `experiencia_robustez` falhou com `UnicodeEncodeError` (carácter «−» em cp1252), depois de gravar os resultados; resolvido com `PYTHONUTF8=1`, e o README passou a dizê-lo (tipos 4, 1 e 2; o grupo não o conta como tipo 3, e a leitura mais estrita, «não reproduzida», fica declarada). Desvios ao pré-registo: terminou a 19/12, depois do prazo de 18/12 às 12h00 (pela letra, «não feita»); commit anterior à ponta do ramo; mensagem do grupo além do material registado; declaração final do formulário registada pelo grupo depois da entrega. Impressão digital: 6 de 37 tabelas diferem (as previsões por atributo e as suas comparações, mais três tabelas da deteção e da sensibilidade, sem diferença à precisão impressa); nos ganhos e IC, só o ETS na categoria muda na 3.ª casa. Nunca «independente» nem «externa».
- **Escolhas do desenho:** nenhum `docker compose` a partir do clone, porque o nome de projeto `visuelle` atuaria sobre os contentores principais; igualdade bit a bit, sem tolerância numérica; o critério, a lista fechada e o DW principal nunca se mudam para a comparação passar.
- **Limitações:** a P-22 usou a mesma máquina, os mesmos servidores e o próprio grupo, com apoio de IA; não testa a criação dos contentores nem o arranque do MongoDB; a soma de `hashtext` de 32 bits por tabela é uma impressão digital, não uma comparação linha a linha. A P-23 foi feita por um membro do grupo que já tinha instalado uma versão anterior; terminou um dia depois do prazo registado; a declaração final do formulário foi registada pelo grupo depois da entrega; ficaram de fora o Metabase, os micro-lotes e a bateria com bases; nenhuma reprodução foi feita por alguém de fora do grupo.
- **Como demonstrar:** resposta preparada: `docs/auditoria/e2e-2026-12-15/resultados.md`, `docs/auditoria/reproducao-membro-2026-12-16/resultados.md` (critério, impressão digital e desvios) e a caixa «Requisitos medidos» do README.
- **Para dominar:**
  - ler: P-22 e P-23 em `docs/ideias.md`; `docs/validacao_e2e.md` (secção 7);
  - autoavaliação: (1) Porque é que «não equivalente» não quer dizer «não reproduzível» (pergunta 82)? (2) Porque é que não mudaram o critério depois de ver a diferença? (3) O que acrescenta a P-23, e o que nunca se pode dizer dela?

## 25. Proveniência executável dos números-chave (E36)

- **O que é:** `docs/relatorio/numeros_chave.csv` liga cada número-chave do texto ao CSV versionado de onde vem, com o filtro, a agregação e as casas decimais. O `python -m src.utils.relatorio verificar` (10.ª verificação) e o `numeros` recalculam cada número e procuram-no, escrito exatamente assim, nos `.typ` indicados. Como só lê ficheiros do Git, corre também na CI, num teste unitário.
- **Porque foi feito assim:** na verificação final, contagens copiadas à mão divergiram; um número que muda com o sistema tem de vir do código (cap. 9, Tabela 9.5).
- **Alternativas:** não houve comparação formal.
- **Limitações:** cobre os números listados (Resumo, Abstract, conclusões dos cap. 7, 9 e 10 e experiências pré-registadas), não todos os números do texto; confere a escrita do número, não o sentido da frase (a coluna `contexto` reduz o risco nos números pequenos); os CSV são exportações do DW, por isso a verificação não volta ao DW.
- **Como demonstrar:** `python -m src.utils.relatorio numeros` (segundos, sem Typst nem bases).
- **Para dominar:**
  - ler: `docs/relatorio/README.md` («Números-chave»);
  - autoavaliação: (1) O que confere a 10.ª verificação, e o que não confere? (2) Porque corre na CI sem bases de dados?

## 26. Viabilidade em unidades contáveis (E38; cap. 2, §2.5)

- **O que é:** `src/analise/viabilidade.py`, funções puras sobre os CSV do Anexo G que reproduzem a subsecção «Compensa?»: alertas, falsos positivos e acertos do M2 face ao M0; acertos no top-10% face ao M0 e à regra sem modelo, em 2019 e 2018; a carga de revisão por semana; e o limiar por alerta *r* > (1 − *p*)/*p*.
- **Porque foi feito assim:** sem preços nem custos, a viabilidade só se responde em grandezas contáveis, com o contrafactual nomeado (opções A, B e C). As contas saem do código, para não haver números copiados à mão.
- **Alternativas rejeitadas:** atribuir preços ou margens sem fonte (o ganho e a perda teriam de vir da empresa); comparar só as precisões dos alertas, com orçamentos diferentes (387 contra 601 alertas), em vez de listas do mesmo tamanho (o top-10%).
- **Limitações:** a precisão de 2019 não é independente; o ganho e a perda são iguais para todos os produtos; o tempo de revisão por alerta não foi medido; o piloto é uma proposta, não testada.
- **Como demonstrar:** `python -m src.analise.viabilidade`.
- **Para dominar:**
  - ler: cap. 2, §2.5; `tests/unitarios/test_viabilidade.py`;
  - correr: `python -m pytest tests/unitarios/test_viabilidade.py -q`;
  - autoavaliação: (1) Porque é que a comparação justa com o M0 é a do top-10%? (2) O que quer dizer «*r* > 2,0» no M2? (3) Porque é que o piloto alterna semanas de lançamento, e não lojas?

## 27. Uso de IA e autoria (para a defesa)

- **O que é:** o que o cap. 3 (3.2) declara, dito sem suavizar e sem acrescentar: o projeto recorreu de forma substancial a ferramentas de IA generativa. O Claude (Anthropic) fez a proposta de arquitetura e de plano, escreveu o código do ETL, dos modelos e dos dashboards e os testes, executou as análises, as auditorias e a reexecução final, e redigiu a documentação e o relatório; o ChatGPT (OpenAI) fez a revisão crítica de propostas e resultados e apoiou a tomada de decisões. O grupo definiu e acompanhou o âmbito, analisou as propostas, decidiu (cada fase e cada decisão só avançou com aprovação explícita) e validou o sistema no seu próprio computador. A responsabilidade pelas decisões e pelo conteúdo é do grupo.
- **Porque se defende assim:** o argumento é a reprodutibilidade (tudo volta a correr: SHA-256, verificadores, reconciliação origem → DW, reprodução de raiz, números-chave) e o pré-registo com data no Git, e não a independência: as auditorias e os scripts de verificação também foram feitos com IA.
- **Exemplo documentado de decisão do grupo contra a análise:** o MongoDB, escolhido quando a comparação de 09/11 apontava o JSONB como a opção de menor custo (ADR-0019, «Decisão e trade-off»). Aceitar números piores com a H-02 não é exemplo: foi aplicar a regra do ADR-0009.
- **Treino gravado das 6 funções centrais** (cada uma explicada em 2 min ou menos, sem notas; gravar e rever):

| Função | Ficheiro | O que explicar | Perguntas |
|---|---|---|---|
| `_janela` | `src/etl/extratores/extract_origem.py` | a janela ]watermark, referência[ e porque não é CDC | 9 e 78 |
| `carregar_facto` | `src/etl/loaders/loader.py` | o *upsert* na chave do grão, com `IS DISTINCT FROM`, numa transação por fonte | 10 e 29 |
| `_zscore_robusto` | `src/analise/indicadores.py` | mediana e MAD escalado (1,4826) em 52 semanas, com mínimo de 26 e limiar 3 | 16 e 63 |
| `_codificar` | `src/analise/deteccao_precoce.py` | a média de log1p(alvo) por categoria, cor e tecido, e porque usava o próprio alvo (H-02) | 42 e 47 |
| `previsoes_fora_da_dobra` | `src/analise/deteccao_precoce.py` | 5 dobras com semente fixa: a codificação e o P90 sem a dobra do produto | 14 e 42 |
| `fator_escala_gt` | `src/analise/variaveis.py` | 100 / máximo do termo até à semana, como numa descarga feita nesse dia | 17 e 41 |

- **Quem vai à defesa:** é decisão do grupo, registada no diário. O trabalho é do grupo, e não se atribuem partes a pessoas.
- **Limitações:** não há medida independente, e uma verificação feita pelo mesmo processo pode falhar da mesma maneira (a fuga pela escala do Google Trends escapou aos testes e às auditorias anteriores). A precisão de 96% foi marcada em parte por um modelo de linguagem, sem medida de concordância (pergunta 95).
- **Como demonstrar:** explicar ao vivo, sem notas, a função que o júri escolher.
- **Para dominar:**
  - ler: cap. 3 (3.2, «Utilização de inteligência artificial», e «Auditorias»); ADR-0019 («Decisão e trade-off»); as perguntas 25 e 92 a 96;
  - autoavaliação: (1) O que fez a IA, e o que fez o grupo? (2) Porque é que o argumento não é a independência? (3) Quem validou os 96%?

## 28. Esquema conceptual em DFM (2026-12-20; P-24)

- **O que é:** um esquema de factos no *Dimensional Fact Model* (Golfarelli, Maio & Rizzi, 1998), a notação das aulas, para cada grão do DW: 8 esquemas para as 7 tabelas de factos (a previsão tem dois grãos). Estão no cap. 5, entre os quatro passos de Kimball e a estrela, com o método do §5 do artigo (factos, árvore de atributos, podas e enxertos, dimensões, medidas, hierarquias) e a tradução para a estrela.
- **Porque foi feito assim:** a estrela mostra tabelas e chaves, mas não as hierarquias, os arcos opcionais nem os operadores permitidos por medida e dimensão; o DFM mostra-os no desenho. Descreve o DW tal como está, sem atributos inventados (a loja fica sem hierarquia).
- **Alternativas rejeitadas:** não fazer (a notação das aulas ficaria de fora); só os três factos internos (deixava de fora as reviews, a tendência e a previsão, onde o DFM mais acrescenta).
- **Limitações:** é uma reconstrução, desenhada depois da implementação; a notação de 1998 não representa dependências entre dimensões nem a soma só dentro do mesmo tipo de atributo (ficam nas legendas); duas convenções de desenho (chaveta e junções das linhas tracejadas) não vêm do artigo.
- **Como demonstrar:** abrir as três figuras do cap. 5 e ler um exemplo: o desconto do relatório (AVG, MIN e MAX nas quatro dimensões), as contagens das reviews (não se agregam entre atributos) e a convergência em «tipo de atributo» na previsão por atributo.
- **Para dominar:**
  - ler: cap. 5, «Esquema conceptual: o Dimensional Fact Model» e «Do esquema conceptual ao esquema lógico»; o artigo, §3 (notação), §3.3 (aditividade), §4 (esquemas compatíveis) e §5 (método);
  - autoavaliação: (1) Porque é que `fact_previsao` dá dois esquemas? (2) O que quer dizer uma linha tracejada sem rótulo? (3) Porque não há arco semana → mês? (4) Que restrições ficam fora da notação?
