# Roteiro da demonstração (10 minutos)

> Base: secção 11.3 do relatório da auditoria inicial, atualizada a 09/11/2026 e revista a 10/12/2026 (auditoria final: MB-06, DOC-03 e DOC-04). A P-01 (reviews) e a D-02 (micro-lotes) estão feitas. Os números das frases-chave são os da execução final de 2026-12-10, já com a H-02 (codificação e limiar fora da dobra): 33,1% dos alertas acertam, precisão da ordenação 0,506, 14 alertas em 71 produtos a 2019-10-28. Os tempos abaixo foram medidos nessa execução. Treinar com cronómetro (ensaios em `notas.md`). **Revisto a 15/12/2026** com o programa de excelência: 49 cartões (aviso de execuções no dashboard 6 e monitorização no 4), o comando do agendamento, a imagem `postgres:16.15` e a frase da previsão com o alcance que a P-09 lhe dá.

## Na véspera

1. **Portas:** desde a D-07, as portas por omissão (origem 15434, DW 15433, Metabase 13000, MongoDB 17017) não colidem com as dos laboratórios (5432 e 5433) e ficam fora da gama dinâmica do Windows. Na máquina da apresentação, confirmar que estão livres e que nenhuma está numa gama reservada:
   ```
   Get-NetTCPConnection -State Listen -LocalPort 15434,15433,13000,17017 -ErrorAction SilentlyContinue
   netsh int ipv4 show excludedportrange protocol=tcp
   ```
2. **Stack arrancada e Metabase provisionado** (tempos medidos: bases ≈ 19 s; Metabase ≈ 2 min até responder; provisionamento ≈ 7 min, com os perfis da D-12). O MongoDB arranca à parte (não depende dos outros serviços) e é preciso no minuto 4–5. Desde 15/12/2026, o Compose pede a imagem `postgres:16.15` (E32). Se ela não estiver na máquina (`docker image ls postgres`), antes do `up -d`: `docker tag postgres:16 postgres:16.15` (a mesma imagem, PG_VERSION 16.15-1.pgdg13+2) ou `docker pull postgres:16.15`, e comparar o digest com o comentário do `docker-compose.yml`. O primeiro `up -d` com a tag nova recria os dois contentores do PostgreSQL, com os mesmos volumes: fazê-lo na véspera, não na hora.
   ```
   docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
   docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews
   docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
   python -m src.metabase.provisionar
   ```
   O `provisionar --demo` só corre no passo 4, depois de criada a base de demonstração; antes disso termina com «ERRO: a base … não existe».
3. **Verificadores só de leitura** (esperado: 18/18, 13/13, 13/13 e 14/14, os resultados da execução final de 2026-12-10; desde 15/12/2026, o `verificar_fase7` confere os 49 cartões e as vistas do script 18):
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
   - O lote ao vivo é o seguinte, a 2019-11-04, só com as tendências (≈ 1 min; os dois lotes de tendências da preparação levaram 52 s cada; a 11/12/2026, com a cache do WSL acabada de libertar, levou 71 s, mais cerca de 15 s a arrancar o Python).
   - Se a base já estiver mais à frente, mostrar `--estado` e correr o lote seguinte. **A 11/12/2026, a gravação do plano B deixou a base em 2019-11-04:** na véspera, repor o instantâneo (comando abaixo) para o lote ao vivo voltar a ser o de 2019-11-04.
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
   - **vídeo da demonstração** (`ZAZA-plano-B.mp4`, 3 min 18 s, sem som, fora do Git, na pasta `apresentacao/` ao lado do repositório), gravado a 11/12/2026 com a stack local. Segue os 7 passos do roteiro mais o acesso por perfil: Figura 5.2; «Micro-lotes» antes do lote; terminal com `--estado`, o lote de 2019-11-04 e `--estado`; «Micro-lotes» depois; dashboard 6; documento no `mongosh` e o agregado `dw.vw_opiniao_atributo`; dashboards 1 a 4; conta `planeamento@zaza.local`, que só vê os dashboards 1, 2, 3 e 7 e não pode abrir o 6. Os terminais repetem as saídas reais, com as pausas longas encurtadas e o tempo real à vista. Foi gravado com o Edge sem janela e o `ffmpeg`, sem capturar o ambiente de trabalho (`gravar_plano_b.mjs` e `registar.mjs`, em `apresentacao/plano_b/`);
   - capturas dos 7 dashboards de 11/12/2026, `docs/relatorio/figuras/fig7_3_dashboard1_tendencias.jpg` a `fig7_9_dashboard7_loja.jpg` (refazem-se com `node docs/relatorio/figuras/capturar_dashboards.mjs .env <pasta> --micro-lotes`, que acrescenta a dashboard «Micro-lotes»). São anteriores às mudanças de 15/12 (ordem pelo alerta no dashboard 1, blocos «Como usar», os 2 cartões novos) e têm de ser refeitas (E30); o vídeo do plano B também é de 11/12;
   - consultas SQL do plano B guardadas no pgAdmin.
6. **Ecrã:** separadores abertos (diagrama da Figura 5.2, pgAdmin no DW com a consulta a `dw.vw_opiniao_atributo` e a de `cap6_percurso.sql` guardadas, Metabase nos dashboards 1, 2, 3, 4, 6 e 7 e na dashboard «Micro-lotes»); uma janela privada do browser com a sessão da conta `planeamento@zaza.local` (palavra-passe `METABASE_DEMO_PASSWORD` do `.env`); terminal na raiz do repositório com o `.venv` ativo; letra grande; notificações desligadas.

## Verificação 5 minutos antes

```
docker compose --env-file .env -f docker/docker-compose.yml ps    # postgres_origem, postgres_dw e mongo_reviews «healthy»; metabase a correr
python -m src.utils.bd                                            # ligação às duas bases
```

Abrir um dashboard no Metabase e confirmar que os cartões têm dados.

## Roteiro

| Min. | O quê | Comando ou ecrã | Frase-chave |
|---|---|---|---|
| 0–1 | arquitetura | Figura 5.2 (camadas) | «A origem simula o sistema da empresa e o DW serve a análise; cada camada tem um papel: bruto, limpo, publicado. As reviews ficam num sistema documental.» |
| 1–3 | carga incremental e velocidade (micro-lote) | `python -m src.main_microlotes --estado` → `python -m src.main_microlotes --semanas 1` (≈ 1 min; enquanto corre, explicar a janela ]watermark, referência[) → dashboard «Micro-lotes» atualizada | «Não é CDC: é a carga incremental por data de referência, em micro-lotes de uma semana de negócio. Este lote trouxe cerca de 25 mil linhas de talões (os lotes de outubro têm entre 22 e 24 mil), e o ETL demorou menos de 30 s. Cada fonte carrega numa só transação; repetir dá o mesmo resultado.» |
| 3–4 | qualidade e operação | dashboard 6 (quarentena por regra; cartão «Aviso: execuções a rever») | «Nada é apagado: cada problema fica em quarentena, com o registo original, a regra e a fonte. Este cartão mostra as execuções falhadas ainda por resolver; o aviso é passivo, sem e-mail.» |
| 4–5 | reviews (P-01) | um documento de produto no `mongosh` (comandos abaixo), com `details` variável; o agregado `dw.vw_opiniao_atributo` no pgAdmin | «Dados semiestruturados num sistema documental; para o DW vai só o agregado por atributo e semana, com as mesmas regras.» |
| 5–6 | tendências | dashboard 1 | «A intensidade é por par ativo: separa o que a empresa comprou do que os clientes querem.» |
| 6–8 | deteção precoce | dashboard 2 | «Aos 14 dias, 33,1% dos alertas acertam no top-10% real, contra 10% ao acaso, e cobrem 67,4% desse top-10%. A precisão da ordenação, 0,506, é outra métrica.» |
| 8–9 | previsão e avaliação | dashboards 3 e 4 (incluindo o cartão «Monitorização») | «Comparamos sempre com o sazonal ingénuo e com intervalos de confiança. Nas origens de 2019, que orientaram o desenho, os talões ajudaram a 1 semana; esse ganho não se repete no 2.º semestre de 2018 nem de dezembro de 2019 a fevereiro de 2020. A 4 e 8 semanas, só a categoria tem ganho em 2019. Este cartão diz, nas últimas 4 origens, se o modelo ainda bate a referência.» |
| 9–10 | limitações | uma lâmina «real / emulado / em falta» | «Os resultados negativos, como o do Google Trends, também são resultados.» |

**Minuto 4–5, comandos.** O MongoDB tem autenticação: a conta só de leitura é a `MONGO_LEITURA_USER` do `.env` (`reviews_leitura` no `.env.example`), autenticada na própria base, e o `-p` sem valor pede a palavra-passe (`MONGO_LEITURA_PASSWORD`):
```
docker compose --env-file .env -f docker/docker-compose.yml exec mongo_reviews mongosh -u reviews_leitura -p --authenticationDatabase reviews_amazon reviews_amazon
db.produtos.findOne({}, {title: 1, features: 1, details: 1})
```

**Acesso por perfil (D-12, RO8 e RSD7; 30 s, se o tempo der, por exemplo no fim do minuto 8–9).** Na janela privada, a conta `planeamento@zaza.local` só vê os dashboards do seu perfil (1, 2, 3 e 7). Frase-chave: «Cada perfil entra com a sua conta e só vê o que precisa; o Metabase lê só objetos agregados, sem clientes.»

**Percurso de um registo (opcional, 1 min, se o tempo der ou se o júri perguntar pela linhagem).** No pgAdmin, no DW, correr `docs/relatorio/figuras/cap6_percurso.sql` (só de leitura, sem `cliente_id`; tabela «Percurso de dois talões» do Capítulo 6). Guardar a consulta no pgAdmin na véspera. O talão 1840939 do produto 3929 aparece na `raw` e no facto com o mesmo `linha_id` e a execução 3. Soma 1 unidade ao painel e às tendências da semana de 2019-03-04, conta em `tal_d8_14` = 137 e chega ao cartão «Produtos em alerta» do dashboard 2 (previsto 763, percentil 97,4%). O duplicado 2502313 fica na `raw` e na quarentena (Q03) e não chega ao facto. Frase-chave: «Isto ilustra a linhagem com um registo; a prova está na reconciliação em totais.»

## Plano B

| Falha | O que fazer |
|---|---|
| Falha geral (stack, rede ou computador) | passar o vídeo `ZAZA-plano-B.mp4` e narrar por cima, pela mesma ordem do roteiro |
| Metabase não arranca ou falha a meio | mostrar as capturas `fig7_3` a `fig7_9` ou o troço do vídeo; consultar no pgAdmin `dw.vw_qualidade_quarentena`, `dw.vw_avaliacao_modelo` e `dw.vw_comparacao_modelos` |
| Porta ocupada | parar o contentor que a ocupa (sem apagar volumes) ou mudar a porta no `.env` e voltar a arrancar só o serviço afetado |
| Micro-lote lento ou com erro | mostrar o resumo de um lote anterior (`--estado` e a tabela de tempos em `docs/fase10_microlotes.md` §4) e a dashboard «Micro-lotes»; explicar o teste de equivalência (`tests/test_fase3_factos.py`) e o da Fase 10 |
| Base de dados indisponível | mostrar o registo da bateria final (relatório, Tabela 8.8) e da reprodução de ponta a ponta (secção 3 de `docs/auditoria/2026-11-08-auditoria-inicial.md`) |
| MongoDB indisponível | o troço «Reviews» do vídeo (documento e agregado); o facto no DW continua consultável |

Durante as perguntas, não parar contentores: o júri pode pedir para ver outra coisa.

## Respostas preparadas (só se o júri perguntar; nenhuma corre na demonstração)

| Pergunta | O que mostrar | Notas |
|---|---|---|
| «E se o disco falhar?» (RM8) | ADR-0024; o teste `tests/test_copias_restauro.py`; os comandos `python -m src.utils.copias guardar` e `verificar` no README | não correr ao vivo: o restauro de teste do DW ocupa cerca de 2,6 GB e demora; dizer que as cópias ficam no mesmo disco (pergunta 67) |
| «E se um cliente pedir para ser apagado?» (RC8) | `python -m src.utils.eliminar_titular --cliente-id N --base <base temporária>`, sem `--executar`: só simula e conta por tabela | nunca sobre o DW principal (recusa sem `--permitir-base-principal`); pergunta 66 |
| «Conseguem reprocessar sem a origem?» (E50) | `python -m src.utils.verificar_reprocessamento --fontes fact_opiniao_atributo --reviews-primeira-extracao` (≈ 5 min) | só se houver tempo nas perguntas; resultado esperado: as mesmas 6 433 linhas (pergunta 68) |
| «Como agendam as cargas?» (RO7) | `python -m src.agendamento` (mostra o comando do Agendador do Windows, sem registar) | nunca `--registar` na apresentação (pergunta 60) |
| «Que modelos guardam?» (RM9) | `python -m src.analise.artefactos` (lista os artefactos e confere o SHA-256) | só lê `modelos/` (pergunta 71) |

## Mensagens-chave e armadilhas

**Mensagens-chave:**
1. o sistema é reproduzível de ponta a ponta a partir dos scripts: foi verificado num clone limpo, numa stack Compose isolada, no computador do grupo; a reprodução noutra máquina, por outra pessoa, fica por fazer;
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
10. chamar validação, ou validação independente, aos resultados das experiências pré-registadas (P-08 a P-21).
