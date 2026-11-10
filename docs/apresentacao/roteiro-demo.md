# Roteiro da demonstração (10 minutos)

> Base: secção 11.3 do relatório da auditoria inicial, atualizada a 09/11/2026. Os passos marcados «depois da P-01» ou «depois da D-02» só entram quando essas tarefas estiverem feitas e testadas. Treinar com cronómetro (ensaios em `notas.md`).

## Na véspera

1. **Portas:** os laboratórios da UC usam 5432 e 5433, e o DW usa 5433 por omissão. Confirmar que nada está a escutar nas portas do `.env`, ou parar os contentores dos laboratórios (`docker ps`, depois `docker stop <nome>`; nunca apagar volumes):
   ```
   Get-NetTCPConnection -State Listen -LocalPort 5432,5433,5434,3000 -ErrorAction SilentlyContinue
   ```
2. **Stack arrancada e Metabase provisionado** (tempos medidos na auditoria: bases ≈ 19 s; Metabase ≈ 2 min até responder; provisionamento ≈ 5 min):
   ```
   docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
   docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
   python -m src.metabase.provisionar
   ```
3. **Verificadores só de leitura** (resultados da auditoria: 18/18, 13/13, 12/12):
   ```
   python -m src.utils.verificar_fase5
   python -m src.utils.verificar_fase6
   python -m src.utils.verificar_fase7
   ```
4. **Estado para a carga incremental:** uma base de demonstração com o watermark numa data anterior, para que o passo «carga incremental» carregue linhas novas (depois da D-02, com o script de micro-lotes). Até lá, mostrar o watermark e a última execução, e explicar com o teste de equivalência.
5. **Plano B pronto:** capturas `docs/relatorio/figuras/fig7_3_dashboard1_tendencias.png` a `fig7_8_dashboard6_qualidade.png`; captura do watermark antes e depois; consultas SQL do plano B guardadas no pgAdmin.
6. **Ecrã:** separadores abertos (diagrama da Figura 5.2, pgAdmin no DW, Metabase nos dashboards 1, 2, 3, 4 e 6); terminal na raiz do repositório com o `.venv` ativo; letra grande; notificações desligadas.

## Verificação 5 minutos antes

```
docker compose --env-file .env -f docker/docker-compose.yml ps    # postgres_origem e postgres_dw «healthy»; metabase a correr
python -m src.utils.bd                                            # ligação às duas bases
```

Abrir um dashboard no Metabase e confirmar que os cartões têm dados.

## Roteiro

| Min. | O quê | Comando ou ecrã | Frase-chave |
|---|---|---|---|
| 0–1 | arquitetura | Figura 5.2 (camadas) | «A origem simula o sistema da empresa e o DW serve a análise; cada camada tem um papel: bruto, limpo, publicado. As reviews ficam num sistema documental.» |
| 1–3 | carga incremental e watermark | `SELECT fonte, ultima_data_negocio FROM ctl.watermark;` → `python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia <data seguinte>` → o watermark outra vez | «Não é CDC: é extração incremental simulada por data de referência. Cada fonte carrega numa só transação; repetir dá o mesmo resultado.» |
| 3–4 | qualidade | dashboard 6 (quarentena por regra) | «Nada é apagado: cada problema fica em quarentena, com o registo original, a regra e a fonte.» |
| 4–5 | reviews (P-01, implementada a 09/11) | um documento de produto no `mongosh`, com `details` variável; o facto `dw.fact_opiniao_atributo` | «Dados semiestruturados num sistema documental; para o DW vai só o agregado por atributo e semana, com as mesmas regras.» |
| 5–6 | tendências | dashboard 1 | «A intensidade é por par ativo: separa o que a empresa comprou do que os clientes querem.» |
| 6–8 | deteção precoce | dashboard 2 | «Aos 14 dias, 37,5% dos alertas acertam no top-10% real, contra 10% ao acaso. A precisão da ordenação, 0,53, é outra métrica.» |
| 8–9 | previsão e avaliação | dashboards 3 e 4 | «Comparamos sempre com o sazonal ingénuo e com intervalos de confiança. A 1 semana, os talões ajudam; a 4 e 8 semanas, só na categoria.» |
| 9–10 | limitações | uma lâmina «real / emulado / em falta» | «Os resultados negativos, como o do Google Trends, também são resultados.» |

A P-01 está implementada desde 09/11/2026, por isso o minuto 4–5 fica com as reviews.

## Plano B

| Falha | O que fazer |
|---|---|
| Metabase não arranca ou falha a meio | mostrar as capturas `fig7_3` a `fig7_8`; consultar no pgAdmin `dw.vw_qualidade_quarentena`, `dw.vw_avaliacao_modelo` e `dw.vw_comparacao_modelos` |
| Porta ocupada | parar o contentor que a ocupa (sem apagar volumes) ou mudar a porta no `.env` e voltar a arrancar só o serviço afetado |
| Carga incremental lenta ou com erro | mostrar a captura do watermark antes e depois e explicar o teste de equivalência (`tests/test_fase3_factos.py`) |
| Base de dados indisponível | mostrar o registo da última bateria de testes e do pipeline (secção 3 do relatório da auditoria) |
| MongoDB indisponível (depois da P-01) | captura de um documento e da agregação; o facto no DW continua consultável |

Durante as perguntas, não parar contentores: o júri pode pedir para ver outra coisa.

## Mensagens-chave e armadilhas

**Mensagens-chave:**
1. o sistema é reproduzível de ponta a ponta e foi verificado num computador limpo;
2. não há fuga de informação, e isso é testado;
3. a procura é normalizada pelo sortido;
4. os resultados negativos (Google Trends, horizontes longos) são resultados;
5. cada decisão tem alternativas e um trade-off explícito (ADR);
6. cada forma de dados fica num sistema adequado: relacional para as tabelas, documental para o JSON.

**Armadilhas:**
1. chamar «big data» ao volume sem o enquadramento dos 5 V;
2. chamar CDC à carga incremental;
3. somar talões e relatório de vendas;
4. apresentar o 0,53 e os 37,5% como a mesma métrica;
5. dizer que o Google Trends «antecipa» a procura;
6. dizer que as reviews medem a procura da ZAZA (são opinião online sobre atributos);
7. chamar semiestruturado a um CSV com erros (é um problema de veracidade).
