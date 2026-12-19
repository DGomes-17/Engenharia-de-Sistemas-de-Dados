# Roteiro da demonstração (10 minutos)

> Base: secção 11.3 do relatório da auditoria inicial, atualizada a 09/11/2026 e revista a 10/12/2026 (auditoria final: MB-06, DOC-03 e DOC-04). A P-01 (reviews) e a D-02 (micro-lotes) estão feitas. Os números das frases-chave são os da execução final de 2026-12-10, já com a H-02 (codificação e limiar fora da dobra): 33,1% dos alertas acertam, precisão da ordenação 0,506, 14 alertas em 71 produtos a 2019-10-28. Os tempos abaixo foram medidos nessa execução. Treinar com cronómetro (ensaios em `notas.md`). **Revisto a 15/12/2026** com o programa de excelência: 49 cartões (aviso de execuções no dashboard 6 e monitorização no 4), o comando do agendamento, a imagem `postgres:16.15` e a frase da previsão com o alcance que a P-09 lhe dá. **Revisto a 18/12/2026** (E22): a grelha passou a seguir as lâminas (a arquitetura e as limitações ficam nas lâminas, e o acesso por perfil entra nos 10 minutos), a verificação dos 5 minutos antes inclui a cache do WSL, o `--estado` e o projetor, a sessão do `mongosh` abre-se antes, e o plano B passa para lâminas ocultas do PowerPoint. **Revisto a 19/12/2026** (E37): os verificadores e o registo da bateria são os da bateria final de 19/12 (969 de 970 testes aprovados; pergunta 97).

## Na véspera

1. **Portas:** desde a D-07, as portas por omissão (origem 15434, DW 15433, Metabase 13000, MongoDB 17017) não colidem com as dos laboratórios (5432 e 5433) e ficam fora da gama dinâmica do Windows. Na máquina da apresentação, confirmar que estão livres e que nenhuma está numa gama reservada:
   ```
   Get-NetTCPConnection -State Listen -LocalPort 15434,15433,13000,17017 -ErrorAction SilentlyContinue
   netsh int ipv4 show excludedportrange protocol=tcp
   ```
2. **Stack arrancada e Metabase provisionado** (tempos medidos: bases ≈ 19 s; Metabase ≈ 2 min até responder; provisionamento ≈ 7 min, com os perfis da D-12). O MongoDB arranca à parte (não depende dos outros serviços) e é preciso no minuto 3–4 (e a sessão do `mongosh`, nos 5 minutos antes). Desde 15/12/2026, o Compose pede a imagem `postgres:16.15` (E32). Se ela não estiver na máquina (`docker image ls postgres`), antes do `up -d`: `docker tag postgres:16 postgres:16.15` (a mesma imagem, PG_VERSION 16.15-1.pgdg13+2) ou `docker pull postgres:16.15`, e comparar o digest com o comentário do `docker-compose.yml`. O primeiro `up -d` com a tag nova recria os dois contentores do PostgreSQL, com os mesmos volumes: fazê-lo na véspera, não na hora.
   ```
   docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
   docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews
   docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
   python -m src.metabase.provisionar
   ```
   O `provisionar --demo` só corre no passo 4, depois de criada a base de demonstração; antes disso termina com «ERRO: a base … não existe».
3. **Verificadores só de leitura** (esperado: 18/18, 13/13, 13/13 e 14/14, os resultados da execução final de 2026-12-10, repetidos na bateria final de 19/12/2026; desde 15/12/2026, o `verificar_fase7` confere os 49 cartões e as vistas do script 18):
   ```
   python -m src.utils.verificar_fase5
   python -m src.utils.verificar_fase6
   python -m src.utils.verificar_fase7
   python -m src.utils.verificar_fase9      # reviews: relê os ficheiros originais (≈ 2 min)
   python -m src.agendamento --verificar --base visuelle_dw   # aviso de falhas (RO7): esperado 0, «nada a rever»
   ```
   **Tarefa agendada:** confirmar que não está registada (`python -m src.agendamento --remover`; remover uma tarefa que não existe não é erro). Uma tarefa esquecida avançava a base de demonstração antes da apresentação.
4. **Base de demonstração dos micro-lotes** (D-02, `docs/fase10_microlotes.md`), preparada com antecedência:
   ```
   python -m src.main_microlotes --preparar --inicio 2019-10-07     # ≈ 9 min (carga inicial + análise completa)
   python -m src.main_microlotes --semanas 2                        # 2019-10-14 e 2019-10-21 (≈ 2 min)
   python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao   # 2019-10-28: 14 alertas em 71 produtos (≈ 4 min)
   python -m src.metabase.provisionar --demo                        # dashboard «Micro-lotes» (≈ 2 min)
   ```
   - O lote ao vivo é o seguinte, a 2019-11-04, só com as tendências. **Contar com 1 a 1,5 min:** os dois lotes de tendências da preparação levaram 52 s cada (o valor publicado), mas na gravação do plano B, a 11/12/2026, o lote levou 87 s de relógio (71 s, mais cerca de 15 s a arrancar o Python), com a cache do WSL acabada de libertar; na nova gravação, a 19/12/2026, levou cerca de 137 s (117 s, mais cerca de 20 s a arrancar), porque o portátil tinha menos de 2 GB de memória livre. Antes da demonstração, fechar as aplicações pesadas. O lote imprime primeiro um aviso sobre `ORIGEM_LEITURA_USER`: é esperado, porque o papel só de leitura não existe na origem principal (`notas.md`, bloco 20). Ao júri: «ao vivo, 1 a 1,5 min, com o arranque e a memória do portátil; o relatório dá cerca de 52 s por lote».
   - **A base tem de estar em 2019-10-28.** A verificação final de 11/12/2026 repô-la a partir do instantâneo, depois da gravação do plano B, e a medição de escala (P-19) trabalha numa cópia do instantâneo, sem tocar na base de demonstração. Mesmo assim, confirmar com `--estado` na véspera e 5 minutos antes; se mostrar outra data, repor o instantâneo (comando abaixo). Sem tempo para repor, mostrar `--estado` e correr o lote seguinte.
   - Para recomeçar: `--preparar --inicio 2019-10-07 --recriar`, que apaga só a base de demonstração.
   - O script 18 já está aplicado à base de demonstração e ao instantâneo (15/12/2026; `ctl.script_sql` vai até ao 18 nas duas), por isso o lote ao vivo não imprime a linha a mais «Esquema … atualizado». Uma base preparada de novo também o recebe na preparação.
   - Depois do lote de 2019-10-28, guardar um instantâneo da base de demonstração (3 s; 1 570 MB), para voltar a esse estado sem repetir a preparação. Fazê-lo antes do `provisionar --demo`, ou com o Metabase parado, porque o PostgreSQL só copia uma base sem ligações abertas:
     ```
     docker exec visuelle-postgres_dw-1 psql -U dw -d postgres -c "CREATE DATABASE visuelle_dw_demo_inst TEMPLATE visuelle_dw_demo STRATEGY FILE_COPY;"
     ```
   - Reposição a partir do instantâneo (testada a 2026-12-10: 9 s). Fecha as ligações abertas à base de demonstração; depois, abrir de novo a dashboard «Micro-lotes» e confirmar que os cartões têm dados:
     ```
     docker exec visuelle-postgres_dw-1 psql -U dw -d postgres -c "DROP DATABASE visuelle_dw_demo WITH (FORCE);" -c "CREATE DATABASE visuelle_dw_demo TEMPLATE visuelle_dw_demo_inst STRATEGY FILE_COPY;"
     ```
5. **Plano B pronto:**
   - **vídeo da demonstração** (`ZAZA-plano-B.mp4`, 3 min 38 s, sem som, fora do Git, na pasta `apresentacao/` ao lado do repositório), gravado de novo a 19/12/2026 com a stack local e os dashboards de 15/12 (o de 11/12 ficou guardado fora da pasta), e incorporado numa lâmina oculta do PowerPoint (secção «Plano B», abaixo). Segue os 7 passos do roteiro mais o acesso por perfil: Figura 5.2; «Micro-lotes» antes do lote; terminal com `--estado`, o lote de 2019-11-04 e `--estado`; «Micro-lotes» depois; dashboard 6; documento no `mongosh` e o agregado `dw.vw_opiniao_atributo`; dashboards 1 a 4; conta `planeamento@zaza.local`, que só vê os dashboards 1, 2, 3 e 7 e não pode abrir o 6. Os terminais repetem as saídas reais, com as pausas longas encurtadas e o tempo real à vista. Foi gravado com o Edge sem janela e o `ffmpeg`, sem capturar o ambiente de trabalho (`gravar_plano_b.mjs` e `registar.mjs`, em `apresentacao/plano_b/`);
   - capturas dos 7 dashboards de 19/12/2026, com as mudanças de 15/12 (ordem pelo alerta no dashboard 1, blocos «Como usar», a coluna «Ficou no top-10% real?» e os 2 cartões novos): `docs/relatorio/figuras/fig7_3_dashboard1_tendencias.jpg` a `fig7_9_dashboard7_loja.jpg` no relatório e, nas lâminas ocultas, o topo de cada uma (`apresentacao/figuras/topo_dashboard1.png` a `topo_dashboard7.png`, os mesmos cortes do Anexo J). Refazem-se com `node docs/relatorio/figuras/capturar_dashboards.mjs .env <pasta> --micro-lotes`, que acrescenta a dashboard «Micro-lotes»; essa captura não está nas lâminas;
   - consultas SQL do plano B guardadas no pgAdmin.
6. **Ecrã:** separadores abertos (pgAdmin no DW com a consulta a `dw.vw_opiniao_atributo` e a de `cap6_percurso.sql` guardadas, Metabase nos dashboards 1, 2, 3, 4, 6 e 7 e na dashboard «Micro-lotes»); uma janela privada do browser com a sessão da conta `planeamento@zaza.local` já iniciada (palavra-passe `METABASE_DEMO_PASSWORD` do `.env`); um terminal na raiz do repositório com o `.venv` ativo e outro com a sessão do `mongosh` (aberta nos 5 minutos antes); letra grande; notificações desligadas; o PowerPoint com as lâminas ocultas do plano B. A arquitetura (Figura 5.2) fica na lâmina «Arquitetura» e já não abre a demonstração.

## Verificação 5 minutos antes

```
wsl -d docker-desktop -u root sh -c "sync; echo 3 > /proc/sys/vm/drop_caches"   # liberta a cache do WSL; não apaga dados
docker compose --env-file .env -f docker/docker-compose.yml ps    # postgres_origem, postgres_dw e mongo_reviews «healthy»; metabase a correr
python -m src.utils.bd                                            # ligação às duas bases
python -m src.main_microlotes --estado                            # esperado: 2019-10-28 (senão, repor o instantâneo, passo 4 da véspera)
```

Lista de verificação:
- [ ] cache do WSL libertada (pesou no tempo do lote ao vivo a 11/12);
- [ ] `--estado` mostra 2019-10-28;
- [ ] um dashboard aberto no Metabase, com os cartões com dados;
- [ ] sessão do `mongosh` autenticada num terminal à parte (comandos do minuto 3–4) e janela privada com a conta do planeamento já iniciada;
- [ ] portátil ligado ao carregador; adaptador USB-C/HDMI testado neste portátil com o projetor ou o monitor da sala;
- [ ] ecrã duplicado (não alargado), na resolução do projetor; zoom do browser no Metabase entre 125% e 150%; letra grande no terminal e no pgAdmin;
- [ ] Windows Update em pausa e notificações desligadas (Não incomodar);
- [ ] PowerPoint aberto na primeira lâmina, com as lâminas ocultas do plano B no fim e o número da primeira anotado.

## Roteiro

A arquitetura, os 5 V e as limitações estão nas lâminas; a demonstração começa logo pelo micro-lote e segue a ordem da lâmina «Demonstração». No fim, volta-se ao PowerPoint: à conclusão, se a «Demonstração» vier antes dela (E18, sem lâmina de fecho extra); se for a última, a apresentação acaba aí.

| Min. | O quê | Comando ou ecrã | Frase-chave |
|---|---|---|---|
| 0–2 | 1. Micro-lote: carga incremental e velocidade emulada | `python -m src.main_microlotes --estado` (2019-10-28) → `python -m src.main_microlotes --semanas 1` (lote de 2019-11-04, 1 a 1,5 min; enquanto corre, explicar a janela ]watermark, referência[) → `--estado` (2019-11-04) → dashboard «Micro-lotes» atualizada | «Não é CDC: é a carga incremental por data de referência, em micro-lotes de uma semana de negócio. Este lote trouxe cerca de 25 mil linhas de talões (os lotes de outubro têm entre 22 e 24 mil), e o ETL demorou menos de 30 s. Cada fonte carrega numa só transação; repetir dá o mesmo resultado.» |
| 2–3 | 2. Qualidade e operação | dashboard 6: quarentena por regra e cartão «Aviso: execuções a rever» (a 0 no DW principal; a «Última falha», de 09/11/2026, já teve uma execução posterior com sucesso, e por isso não conta) | «Nada é apagado: cada problema fica em quarentena, com o registo original, a regra e a fonte. Este cartão mostra as execuções falhadas ainda por resolver, e hoje está a 0. O aviso é passivo, sem e-mail: por isso o RO7 é parcial.» |
| 3–4 | 3. Reviews (P-01) | no terminal do `mongosh`, já autenticado, escrever só o `findOne` (abaixo), com `details` variável; no pgAdmin, o agregado `dw.vw_opiniao_atributo` | «Dados semiestruturados num sistema documental; para o DW vai só o agregado por atributo e semana, com as mesmas regras.» |
| 4–5 | 4. Tendências | dashboard 1 (tabela ordenada pelo alerta; bloco «Como usar») | «A intensidade é por par ativo: separa o que a empresa comprou do que os clientes querem.» |
| 5–7 | 5. Deteção precoce | dashboard 2 (coluna «Ficou no top-10% real?») | «Aos 14 dias, 33,1% dos alertas acertam no top-10% real, contra 10% ao acaso, e cobrem 67,4% desse top-10%. A precisão da ordenação, 0,506, é outra métrica.» |
| 7–8 | 6. Previsão e avaliação | dashboards 3 e 4, com o cartão «Monitorização: última janela de 4 origens face ao sazonal ingénuo» | «Comparamos sempre com o sazonal ingénuo e com intervalos de confiança. Nas origens de 2019, que orientaram o desenho, os talões ajudaram a 1 semana; esse ganho não se repete no 2.º semestre de 2018 nem de dezembro de 2019 a fevereiro de 2020. Este cartão diz, na última janela de 4 origens, se o modelo ainda bate a referência; é retrospetivo, por isso o RM7 é parcial.» |
| 8–9 | 7. Acesso por perfil (D-12, RO8 e RSD7) | na janela privada, a conta `planeamento@zaza.local`: a lista mostra só os dashboards 1, 2, 3 e 7; o endereço do dashboard 6, colado da outra janela, é recusado | «Cada perfil entra com a sua conta e só vê o que precisa; o Metabase lê só objetos agregados, sem clientes.» |
| 9–10 | 8. Margem | para um lote mais lento ou uma pergunta; depois, voltar ao PowerPoint | — |

**Minuto 3–4, comandos.** O MongoDB tem autenticação: a conta só de leitura é a `MONGO_LEITURA_USER` do `.env` (`reviews_leitura` no `.env.example`), autenticada na própria base. A sessão abre-se nos 5 minutos antes, num terminal à parte: o `-p` sem valor pede a palavra-passe (`MONGO_LEITURA_PASSWORD`) com a escrita oculta, e assim não se escreve nada à frente do júri. Ao vivo, escreve-se só o `findOne`:
```
docker compose --env-file .env -f docker/docker-compose.yml exec mongo_reviews mongosh -u reviews_leitura -p --authenticationDatabase reviews_amazon reviews_amazon   # nos 5 minutos antes
db.produtos.findOne({}, {title: 1, features: 1, details: 1})                                                                                                       # ao vivo
```

**Acesso por perfil (minuto 8–9).** É a prova ao vivo do RO8, por isso entra na grelha e não fica para «se o tempo der». A sessão da conta `planeamento@zaza.local` inicia-se antes, na janela privada, para não escrever a palavra-passe ao vivo. Se o tempo apertar, corta-se a margem, e não este passo.

**Percurso de um registo (opcional, 1 min, se o tempo der ou se o júri perguntar pela linhagem).** No pgAdmin, no DW, correr `docs/relatorio/figuras/cap6_percurso.sql` (só de leitura, sem `cliente_id`; tabela «Percurso de dois talões» do Capítulo 6). Guardar a consulta no pgAdmin na véspera. O talão 1840939 do produto 3929 aparece na `raw` e no facto com o mesmo `linha_id` e a execução 3. Soma 1 unidade ao painel e às tendências da semana de 2019-03-04, conta em `tal_d8_14` = 137 e chega ao cartão «Produtos em alerta» do dashboard 2 (previsto 763, percentil 97,4%). O duplicado 2502313 fica na `raw` e na quarentena (Q03) e não chega ao facto. Frase-chave: «Isto ilustra a linhagem com um registo; a prova está na reconciliação em totais.»

## Plano B

**Dentro do PowerPoint, em lâminas ocultas.** Depois da lâmina «Demonstração» ficam lâminas ocultas, que não aparecem na sequência normal: (1) na lâmina 16, o vídeo `ZAZA-plano-B.mp4` incorporado, a começar ao clique (3 min 38 s, sem som, pela ordem do roteiro); (2) nas lâminas 17 a 23, o topo de cada um dos 7 dashboards, uma por lâmina (a «Micro-lotes» não tem lâmina: fica no vídeo). Para lá chegar durante a apresentação, usar o botão «Ir para o plano B» da lâmina «Demonstração», ou escrever 16 e Enter (o PowerPoint salta também para lâminas ocultas); cada lâmina oculta tem a ligação «Voltar à conclusão». Meta do ensaio 2: com o Metabase parado a meio, passar ao vídeo em menos de 15 s. O vídeo e as capturas são de 19/12/2026, já com as mudanças de 15/12. No vídeo, o lote demora cerca de 137 s, mais do que ao vivo com a memória livre; o tempo mostrado é o real.

| Falha | O que fazer |
|---|---|
| Falha geral (stack, rede ou computador) | lâmina oculta com o vídeo `ZAZA-plano-B.mp4`, narrado por cima, pela mesma ordem do roteiro. Se o próprio portátil falhar, levar o `.pptx` com o vídeo e o PDF das lâminas numa pen, para outro computador |
| Metabase não arranca ou falha a meio | lâminas ocultas 17 a 23, com o topo de cada dashboard (os dashboards completos estão nas Figuras 7.7 a 7.13 do relatório), ou o troço do vídeo; consultar no pgAdmin `dw.vw_qualidade_quarentena`, `dw.vw_avaliacao_modelo` e `dw.vw_comparacao_modelos` |
| Porta ocupada | parar o contentor que a ocupa (sem apagar volumes) ou mudar a porta no `.env` e voltar a arrancar só o serviço afetado |
| Micro-lote lento ou com erro | mostrar o resumo de um lote anterior (`--estado` e a tabela de tempos em `docs/fase10_microlotes.md` §4) e a dashboard «Micro-lotes»; explicar o teste de equivalência (`tests/test_fase3_factos.py`) e o da Fase 10 |
| Base de dados indisponível | mostrar o registo da bateria final de 19/12/2026 (969 de 970 testes aprovados; relatório, Tabela 8.7, e `docs/auditoria/2026-12-19-bateria-final.md`) e da reprodução de ponta a ponta (secção 3 de `docs/auditoria/2026-11-08-auditoria-inicial.md`) |
| MongoDB indisponível | o troço «Reviews» do vídeo (documento e agregado); o facto no DW continua consultável |

Durante as perguntas, não parar contentores: o júri pode pedir para ver outra coisa.

## Respostas preparadas (só se o júri perguntar; nenhuma corre na demonstração)

| Pergunta | O que mostrar | Notas |
|---|---|---|
| «E se o disco falhar?» (RM8) | ADR-0024; o teste `tests/test_copias_restauro.py`; os comandos `python -m src.utils.copias guardar` e `verificar` no README | não correr ao vivo: o restauro de teste do DW ocupa cerca de 2,6 GB e demora; dizer que as cópias ficam no mesmo disco (pergunta 67) |
| «E se um cliente pedir para ser apagado?» (RC8) | `python -m src.utils.eliminar_titular --cliente-id N --base <base temporária>`, sem `--executar`: só simula e conta por tabela | nunca sobre o DW principal (recusa sem `--permitir-base-principal`); pergunta 66 |
| «Conseguem reprocessar sem a origem?» (E50) | `python -m src.utils.verificar_reprocessamento --fontes fact_opiniao_atributo --reviews-primeira-extracao` (≈ 5 min) | só se houver tempo nas perguntas; resultado esperado: as mesmas 6 433 linhas (pergunta 68) |
| «Como agendam as cargas?» (RO7) | `python -m src.agendamento` (mostra o comando do Agendador do Windows, sem registar) | nunca `--registar` na apresentação: a tarefa avançava a base de demonstração (pergunta 60) |
| «Que modelos guardam?» (RM9) | `python -m src.analise.artefactos` (lista os artefactos e confere o SHA-256) | só lê `modelos/` (pergunta 71) |
| «Os índices servem? As consultas são rápidas?» (RO5, P-20) | `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md` e a tabela do desempenho no cap. 8 | não correr ao vivo: a medição reinicia o contentor do DW (perguntas 79 e 80) |
| «Os números-chave do texto batem com os dados?» (E36) | `python -m src.utils.relatorio numeros` (segundos, sem Typst nem bases) | só lê o CSV dos números-chave, os CSV versionados e os `.typ` (pergunta 92) |

## Mensagens-chave e armadilhas

**Mensagens-chave:**
1. o sistema é reproduzível de ponta a ponta a partir dos scripts: a reprodução de raiz do sistema final (P-22, 15/12/2026), num clone limpo, no computador do grupo, deu os mesmos dados (41 de 42 tabelas e as 2 coleções MongoDB) e, pela regra registada, «não equivalente», só por fins de linha no registo dos scripts SQL; a 19/12/2026, um membro do grupo reproduziu-o na sua máquina, seguindo o README (P-23): critério cumprido, «reproduzida com desvios» ao README e ao pré-registo;
2. não há fuga de informação, e isso é testado;
3. a procura é normalizada pelo sortido;
4. os resultados negativos (Google Trends, horizontes longos, a H3 refutada no 2.º semestre de 2018) são resultados;
5. cada decisão tem alternativas e um trade-off explícito (ADR);
6. cada forma de dados fica num sistema adequado: relacional para as tabelas, documental para o JSON.

**Armadilhas:**
1. chamar «big data» ao volume sem o enquadramento dos 5 V;
2. chamar CDC à carga incremental;
3. somar talões e relatório de vendas;
4. apresentar o 0,506 e os 33,1% como a mesma métrica;
5. dizer que o Google Trends «antecipa» a procura;
6. dizer que as reviews medem a procura da ZAZA (são opinião online sobre atributos);
7. chamar semiestruturado a um CSV com erros (é um problema de veracidade);
8. dizer que «o momentum melhora a previsão» sem o alcance: o ganho é das origens de 2019 e não se repete no 2.º semestre de 2018 (P-09) nem em dez/2019–fev/2020;
9. chamar notificação ao aviso de falhas, que é passivo (RO7 parcial);
10. chamar validação, ou validação independente, aos resultados das experiências pré-registadas (P-08 a P-22); a P-23 só valida a linha «reprodução noutra máquina» (com desvios), e nunca é independente;
11. dizer que o MQTT foi avaliado: não foi usado e só entrou na tabela de alternativas na revisão de 12/2026;
12. chamar «independente» ou «externa» a uma reprodução ou a uma auditoria: foram feitas pelo grupo, com apoio de IA, e a P-23 por um membro do grupo;
13. atribuir partes do trabalho a pessoas: o trabalho é do grupo.
