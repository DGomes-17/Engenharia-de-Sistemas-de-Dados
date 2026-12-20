# Fase 7 — Metabase e dashboards

**Estado:** **concluída** (31/10/2026). Validada no computador do grupo: 6 dashboards criados no Metabase, 40 cartões com dados (provisionamento repetido às 16:59 com os ajustes visuais); `verificar_fase7` 10/10; testes da Fase 7 31/31; testes rápidos terminados às 17:04 sem falhas. Os pontos de apresentação e configuração encontrados na auditoria da Fase 8 estão em [`auditoria_fase8.md`](auditoria_fase8.md) (M1–M3, B2, B4).

## 1. Objetivo e regras

O plano aprovado (`plano_implementacao.md`, Fase 7) pede:

- o serviço `metabase` no Docker Compose;
- um utilizador só de leitura;
- `database/queries/` com as consultas de cada dashboard;
- 6 dashboards, cada um ligado a um requisito de suporte à decisão (RSD), como na NextByte.

Regras seguidas:

- **Bases existentes.** O Metabase usa os dois PostgreSQL do projeto e não cria servidores novos:
  - lê o DW com o utilizador `metabase_leitura`;
  - guarda os seus próprios metadados (perguntas, dashboards, utilizadores) na base `metabase_app`, no mesmo servidor do DW;
  - não toca em `visuelle_origem` nem altera dados do DW.
- **Sem estruturas redundantes.** As consultas usam os factos e vistas que já existiam: `fact_tendencia_atributo`, `fact_previsao`, `fact_interesse_pesquisa`, `vw_avaliacao_modelo` e as dimensões. Só se acrescentaram 6 **vistas** (`11_vistas_bi.sql`), sem tabelas novas, para três fins:
  - dar ao Metabase totais semanais, sem lhe dar acesso às linhas de talão;
  - pôr rótulos de validade na comparação dos modelos;
  - mostrar a qualidade dos dados sem expor o esquema de controlo.
- **Separações sempre visíveis** (C3, I35):
  - talões e relatório de vendas ficam em vistas e cartões separados e nunca se somam;
  - as previsões por produto e por atributo nunca aparecem na mesma consulta;
  - o horizonte (1, 4 ou 8 semanas) é um filtro explícito;
  - os resultados exploratórios e os do DW aparecem lado a lado, com a validade indicada.
- **Fora do âmbito:** valores em euros, preços, lojas e mapas, e imagens de produtos. Um teste confirma que nenhuma consulta os usa.
- **Data de referência:** os dashboards mostram o DW a 2020-02-24 (I58). Nada foi recalculado nem avançado.

## 2. Arquitetura

```
visuelle_dw (PostgreSQL, :5433)                                   Metabase v0.58.38 (:3000)
 ├ base visuelle_dw ── esquema dw: dimensões, factos, vistas ──▶   ligação "Visuelle DW (só leitura)"
 │                     (lido por metabase_leitura, só SELECT)      (filtro de esquema: dw)
 └ base metabase_app ◀── metadados do Metabase ──────────────────  (MB_DB_*: utilizador metabase_app)
```

## 3. Ficheiros

| Ficheiro | Novo/alterado | Função |
|---|---|---|
| `docker/docker-compose.yml` | alterado | serviço `metabase` (imagem fixa `metabase/metabase:v0.58.38`, *healthcheck*, `depends_on` do DW saudável) |
| `.env.example` | alterado | variáveis `METABASE_*` (opcionais, com valores por omissão) |
| `database/dw/11_vistas_bi.sql` | novo | 6 vistas para os dashboards (§5) |
| `database/queries/01–06_*.sql` | novos | as 43 consultas (40 + 3 acrescentadas na auditoria da Fase 8), uma secção por dashboard (`-- [chave] Título`, `-- descrição:`) |
| `src/bootstrap/configurar_metabase.py` | novo | papel `metabase_leitura` e privilégios; base `metabase_app` (idempotente) |
| `src/metabase/__init__.py` | novo | configuração (`METABASE_*`) e lista dos 14 objetos visíveis para o Metabase |
| `src/metabase/consultas.py` | novo | leitura dos ficheiros SQL e execução fora do Metabase (testes) |
| `src/metabase/dashboards.py` | novo | especificação dos 6 dashboards: filtros, cartões, grelha, textos |
| `src/metabase/provisionar.py` | novo | cria ou atualiza, pela API REST, a ligação, as perguntas e os dashboards; `--verificar` executa todos os cartões |
| `src/utils/verificar_fase7.py` | novo | verificação só de leitura (10 verificações) |
| `src/bootstrap/criar_dw.py` | alterado | aplica `11_vistas_bi.sql` |
| `tests/test_fase7_metabase.py` | novo | 31 testes (§9) |
| `pytest.ini` | alterado | marcador `metabase` |
| `tests/test_fase0_docker.py`, `test_fase2_dw.py`, `test_fase3_factos.py` | alterados | adaptações (§9) |

## 4. Segurança: utilizador só de leitura

`python -m src.bootstrap.configurar_metabase` (idempotente) configura o papel `metabase_leitura`:

| Aspeto | Configuração |
|---|---|
| Atributos | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`, máximo de 20 ligações |
| Sessão | `default_transaction_read_only = on`, `statement_timeout = 120s`, `search_path = dw` |
| Bases | `CONNECT` só a `visuelle_dw`. A base `metabase_app` não tem `CONNECT` para `PUBLIC` |
| Esquemas | `USAGE` só em `dw`. Nada em `raw`, `stg`, `ml`, `ctl` nem `public` |
| Objetos | `SELECT` em 14 objetos: `dim_data`, `dim_atributo`, `dim_produto`, `dim_modelo`, `fact_tendencia_atributo`, `fact_previsao`, `fact_interesse_pesquisa`, `vw_avaliacao_modelo` e as 6 vistas de `11_vistas_bi.sql` |
| Sem acesso | `fact_compra` (linhas de talão), `fact_relatorio_vendas`, `fact_reposicao`, `dim_loja`, quarentena com os registos originais, parâmetros e mensagens de erro |

As vistas de qualidade leem `ctl` com os privilégios do dono (`dw`) e devolvem só agregados. Assim, o Metabase vê quantos problemas existem por regra, mas não vê os registos nem as chaves de origem.

Na ligação criada no Metabase, além disso:
- o filtro de esquema é `dw`;
- o exemplo do Metabase (*sample database*) não é carregado;
- a recolha anónima de dados está desligada.

Um teste confirma que uma pergunta SQL escrita à mão no Metabase (`DELETE …`) falha.

## 5. Vistas acrescentadas (`11_vistas_bi.sql`)

| Vista | Conteúdo | Porquê |
|---|---|---|
| `vw_taloes_semanais_atributo` | unidades dos **talões** (clientes fidelizados, sem anómalos nem linhas fora do período) por atributo × semana | totais por atributo sem dar acesso às linhas de talão |
| `vw_relatorio_semanal_atributo` | unidades do **relatório** (negativos a 0) e pares reportados, por atributo × semana | **vista separada**: as duas fontes nunca se juntam |
| `vw_comparacao_modelos` | `ml.comparacao_atributo` + nome do modelo + rótulo de validade + conclusão pelo IC | o Metabase não lê `ml`; a validade fica explícita em cada linha |
| `vw_qualidade_quarentena` | problemas por regra, fonte e destino | sem registos nem chaves |
| `vw_qualidade_cargas` | última execução de cada etapa, contagem de execuções e falhas | sem parâmetros nem mensagens |
| `vw_qualidade_watermark` | data de referência e última data de negócio por fonte | — |

Os filtros por atributo usam `tipo` e `valor` em separado (`split_part`), para chegarem aos índices: o cartão dos talões passou de 10 s para 0,4 s.

## 6. Dashboards

A coleção **"Nuna Lie — Tendências e Previsão (ESD 2026/27)"** tem os 6 dashboards e a subcoleção com as 43 perguntas SQL. O dashboard 1 é a página inicial. Os números e as datas usam o formato português (1.887; 0,41; 15 abril, 2019).

| # | Requisito | Perfis | Filtros | Cartões |
|---|---|---|---|---|
| 1 | **RSD1** — acompanhar a procura por categoria, cor e tecido e detetar subidas ou quedas anómalas | direção, gestor de categoria | tipo (obrigatório), atributo, desde, até | última semana; atributos com cobertura; subidas e quedas anómalas; intensidade semanal (6 atributos com mais unidades, ou o escolhido); crescimento homólogo e momentum; situação de cada atributo na última semana; semanas anómalas |
| 2 | **RSD2** — identificar aos 14 dias os produtos promissores | gestor de categoria, planeamento e reposição | modelo de produto (M2 por omissão), categoria, datas do alerta | produtos avaliados; em alerta; % de alertas no top-10% real; WAPE, Spearman e top-10%; alertas por categoria; vendas observadas com e sem alerta; lista dos produtos em alerta (previsto, percentil, observado) |
| 3 | **RSD3** — comparar previsões e valores observados | planeamento, cientista de dados | atributo, horizonte (1/4/8), modelo de atributo, modelo de produto | **nível atributo:** MAE do modelo e do sazonal ingénuo nas mesmas semanas; série observado × previsto × sazonal ingénuo; detalhe por origem e corte. **Nível produto** (separado e com aviso): dispersão previsto × observado; totais por categoria |
| 4 | **RSD4** — escolher modelos com base na avaliação | cientista de dados, direção | tipo, período de origens, horizonte | resumo por período (melhor/pior com IC); ganho face ao sazonal ingénuo; MASE; tabela emparelhada com IC 95%, MASE, WAPE, viés e conclusão; métricas da deteção por produto; **quadro exploratório vs DW** |
| 5 | **RSD5** — comparar vendas e interesse de pesquisa (**descritivo**) | marketing/CRM | atributo, desde, até | termo e qualidade da série; correlação na mesma semana (descritiva); intensidade × Google Trends em eixos separados; talões; relatório (gráficos separados) |
| 6 | **RSD6** — confiar nos dados: qualidade, cargas e limitações | engenheiro de dados, analista BI | — | data de referência; problemas registados; execuções com falha; quarentena por regra; problemas por regra; qualidade das séries GT; cobertura dos produtos; estado das cargas; watermarks; **limitações dos dados** |

Cada dashboard começa por um texto que diz para que serve, como ler as medidas e os avisos que lhe dizem respeito:
- **Dashboard 5:** "A utilidade preditiva do Google Trends não foi demonstrada".
- **Dashboard 4:** as origens de 2019 "não são validação independente".
- **Dashboard 3:** os níveis produto e atributo "não são comparáveis".
- **Dashboard 2:** não há alertas atuais (sem lançamentos depois de 12/2019).
- **Dashboard 6:** o quadro das limitações.

### Distinções pedidas e onde aparecem

| Distinção | Como |
|---|---|
| Talões vs relatório | vistas, cartões e gráficos separados (dashboard 5); textos dos dashboards 1 e 5; teste: nenhuma consulta lê as duas |
| Produto vs atributo | filtros diferentes (`modelo_produto`, `modelo`); secções separadas no dashboard 3; teste: toda a consulta a `fact_previsao` filtra o nível |
| Horizontes 1, 4 e 8 | filtro com 3 valores (dashboard 3) e séries por horizonte (dashboard 4) |
| Exploratório vs validado | quadro "Exploratório vs DW" e coluna *Validade* (dashboard 4) |

## 7. Reproduzir num ambiente novo

Com o DW carregado até à Fase 6:

```powershell
python -m src.bootstrap.criar_dw --atualizar                  # aplica 11_vistas_bi.sql
python -m src.bootstrap.configurar_metabase                   # papel só de leitura + base metabase_app
docker compose --env-file .env -f docker/docker-compose.yml up -d   # inclui o Metabase (1.º arranque: 1–3 min)
python -m src.metabase.provisionar                            # administrador, ligação, 43 perguntas, 6 dashboards, segurança
python -m src.utils.verificar_fase7                           # só leitura: esperado 10/10
```

- **Idempotência:** o provisionamento pode repetir-se. Atualiza os cartões e os dashboards com o mesmo nome e não os duplica.
- **Dashboard 7 e perfis (D-12, ADR-0020), a 2026-11-10:**
  - **Dashboard 7:** «Planeamento e reposição por loja» (RSD7), com 4 cartões em `database/queries/07_lojas.sql`, sobre a vista `dw.vw_loja_semana` (`15_vista_loja_semana.sql`, em `OBJETOS_LEITURA`).
  - **Coleções:** cada dashboard passou a ter uma coleção própria, com os seus cartões. O provisionamento encontra os cartões antigos pelo nome, muda-os de coleção e arquiva a subcoleção única de perguntas, que fica vazia.
  - **Perfis:** um grupo «Perfil · …» e uma conta de demonstração por perfil da Tabela 4.5 do relatório (`dashboards.PERFIS`). Cada grupo só lê as coleções dos seus dashboards (Tabela 4.12), e os outros grupos não leem nenhuma.
  - **Contagens:** 7 dashboards e 49 cartões desde 15/12/2026 (47 até 14/12; mais o «Aviso: execuções a rever» no 6 e a «Monitorização» no 4, ADR-0025); `verificar_fase7` com 13 verificações, incluindo a dos perfis.
  - O que este documento diz dos «6 dashboards», dos «14 objetos» e da coleção única é o estado da Fase 7. Desde a D-12, o `metabase_leitura` lê 15 objetos (os 14 e a `dw.vw_loja_semana`). Desde 15/12/2026 (script 18, ADR-0025), lê 17: mais `dw.vw_execucoes_falhadas` e `dw.vw_monitorizacao_modelo`.
- **Portas (D-07), a 2026-11-10:** o Metabase passou a publicar, por omissão, a porta 13000, e o DW a 15433. O diagrama e a tabela B3 deste documento mostram as portas de origem, 3000 e 5433. Os contentores chamam-se `visuelle-<serviço>-1`. A ligação do Metabase ao DW usa o nome do serviço (`postgres_dw`), por isso não mudou.
- **Fase 10 (D-02), a 2026-11-10:** `python -m src.metabase.provisionar --demo` cria uma 2.ª ligação, à base de demonstração `visuelle_dw_demo`, e a dashboard «Micro-lotes».
  - Fica numa coleção própria, só para o administrador (`seguranca()` dá-lhe «none» nos outros grupos).
  - Os 8 cartões reutilizam consultas dos dashboards 1, 2 e 6, sem SQL novo.
  - Os 6 dashboards, os 43 cartões e os testes desta fase não mudam (`docs/fase10_microlotes.md`).
- **Nomes da ZAZA (D-04, ADR-0017), a 2026-11-11:**
  - A coleção do projeto chama-se «ZAZA — Tendências e Previsão (ESD 2026/27)», e o site «ZAZA — Tendências e Previsão». O provisionamento muda o nome da coleção antiga («Nuna Lie — …») sem a duplicar; se encontrar uma coleção nova vazia, arquiva-a primeiro.
  - O administrador por omissão passou a `admin@zaza.local` (`.env.example`), com o nome «Administrador ZAZA». Um Metabase criado antes continua a funcionar com o `.env` antigo; para mudar, altera-se o e-mail e a palavra-passe na conta do administrador e no `.env`. Um `.env` sem `METABASE_ADMIN_EMAIL` passa a usar os valores novos: nesse caso, acrescentar ao `.env` os antigos (`admin@nunalie.local` e `NunaLie-ESD-2026`) ou mudar a conta.
  - A verificação (`provisionar --verificar` e `verificar_fase7`) deixou de criar a coleção quando não a encontra.
  - Os nomes técnicos ficam: a ligação «Visuelle DW (só leitura)» e as bases `visuelle_*` descrevem a origem dos dados.
- **Alterar um dashboard:**
  1. muda-se o SQL em `database/queries/` ou a disposição em `src/metabase/dashboards.py`;
  2. corre-se de novo `provisionar`.

  As alterações feitas à mão no Metabase são substituídas.
- **Credenciais:** os valores por omissão (`.env.example`) são só para desenvolvimento local. O administrador do Metabase é `METABASE_ADMIN_EMAIL` / `METABASE_ADMIN_PASSWORD`.
- **Recomeçar o Metabase do zero:**
  1. `docker compose … stop metabase`;
  2. apagar a base `metabase_app` (não toca no DW);
  3. `configurar_metabase`, `up -d` e `provisionar`.

## 8. Resultados no computador do grupo (31/10/2026)

- 1.ª tentativa: a descarga da imagem falhou com um erro de rede do Docker Hub (EOF). Repetiu-se com `docker compose pull metabase`.
- `provisionar`:
  - criou o administrador, a ligação (id 1, `metabase_leitura`, esquema `dw`) e os 6 dashboards (8 + 7 + 6 + 5 + 5 + 9 = 40 cartões);
  - executou no Metabase os 40 cartões: **todos com dados**.
- `verificar_fase7`: **10/10**.
- `pytest tests/test_fase7_metabase.py`: **31 passed**.
- Testes rápidos completos (antes de o Metabase arrancar): **195 passed, 2 skipped** (os 2 do Metabase).
- Revisão visual no browser: 6 dashboards abertos e percorridos. Ajustes feitos depois:
  - títulos sem o prefixo numérico;
  - formato português dos números e datas;
  - percentil em %;
  - alertas com nomes legíveis;
  - gráficos sem agrupar em "Outros";
  - altura dos textos.

## 9. Testes

### Fase 7 (`tests/test_fase7_metabase.py`, 31 testes)

| Grupo | Testes |
|---|---|
| Especificação (sem bases) | 43 consultas, todas num dashboard; filtros ligados às variáveis, com valor por omissão quando obrigatórios; grelha sem sobreposições; nenhuma consulta usa preços, lojas, imagens, `ctl`, `raw`, `ml` ou factos ao nível do talão; talões e relatório nunca na mesma consulta; níveis de previsão nunca misturados; textos com os avisos obrigatórios |
| Permissões (`metabase_leitura`) | atributos do papel; `SELECT` exatamente nos 14 objetos; zero privilégios de escrita; sem acesso a `metabase_app`; **13 tentativas recusadas** (ler `fact_compra`, `fact_relatorio_vendas`, `dim_loja`, `ctl`, `raw`, `ml`; `INSERT`, `UPDATE`, `DELETE`, `CREATE` em `dw` e `public`), mesmo forçando `READ WRITE` |
| Consultas | cada uma das 40, com as combinações de tipo, horizonte, período e modelos, devolve dados; filtros opcionais restringem |
| Consistência com o DW | alertas (77 subidas, 115 quedas); 1 887 produtos e alertas por modelo; métricas = `ml.avaliacao_deteccao`; observado = intensidade do DW; tabela de avaliação = `ml.comparacao_atributo`; talões e relatório = factos (por tipo e por atributo); quarentena, cargas e watermarks = `ctl` |
| `metabase` (com o serviço a correr) | ligação com `metabase_leitura` e esquema `dw`; `DELETE` no Metabase falha; sem partilha pública e sem SQL nativo para quem não é administrador; os 6 dashboards existem e os 43 cartões executam com dados |

### Testes das fases anteriores (adaptados, sem retirar verificações)

| Ficheiro | Adaptação |
|---|---|
| `test_fase0_docker.py::test_compose_e_valido_e_define_os_dois_servicos` | o compose passa a ter 3 serviços; o Metabase com a imagem fixa e *healthcheck* |
| `test_fase2_dw.py::test_as_cinco_dimensoes_e_so_os_factos_implementados` | `dw` + as 6 vistas da Fase 7 (igualdade exata; nenhuma tabela nova) |
| `test_fase3_factos.py` | comentários: a migração aplica 06 a 11 (o teste já era genérico). O teste das medidas continua a exigir que nenhuma vista leia talões e relatório juntos, e as 2 vistas novas cumprem-no |

## 10. Limitações

- **Dados:**
  - só clientes fidelizados nos talões;
  - relatório de vendas selecionado;
  - lançamento e par ativo aproximados;
  - avaliação de 2019 não independente;
  - DW até 2020-02-24;
  - Google Trends relativo e só até 2019-12-16.

  Estão todas no dashboard 6 e nos textos de cada dashboard.
- **Sem alertas atuais:** o dataset não tem lançamentos depois de 12/2019.
- **Metadados no mesmo servidor do DW:** `metabase_app` vive no mesmo servidor por simplicidade (não há serviço novo). Em produção seria um servidor próprio, com cópias de segurança. As cópias lógicas com teste de restauro estão em `src/utils/copias.py` (ADR-0024); o servidor próprio continua a ser só para produção.
- **Configuração por código:** alterações feitas à mão no Metabase são substituídas no provisionamento seguinte.
- **Idioma:** o Metabase não tem português europeu. A interface usa `pt_BR`, com números e datas em formato português.

## 11. Correções da auditoria da Fase 8 (31/10/2026)

Aprovadas pelo grupo (ver [`auditoria_fase8.md`](auditoria_fase8.md) §7). Não alteram dados, modelos nem a arquitetura:

| ID | Correção |
|---|---|
| M1 | Dashboard 2: a **precisão dos alertas operacionais** (37,5%) e a **precisão top-10% de ordenação** (0,53) passam a aparecer com nomes distintos e explicadas no texto. Acrescentam-se 3 cartões: **% de produtos sinalizados** (17,7%), **cobertura do top-10% real** (65,8%) e a tabela **por corte** com as duas métricas lado a lado. Passa a haver 43 cartões |
| M3 | Texto do dashboard 2 com a ressalva de que a avaliação de 2019 (cortes e janela D+14) não é independente |
| M2 | `provisionar` desativa a partilha pública (`enable-public-sharing = false`) |
| B2 | `provisionar` deixa os grupos que não são de administradores só a ver: sem SQL nativo nem editor de consultas, sem descargas, coleções só de leitura |
| B1 | Descrição do momentum corrigida no texto do dashboard 1 e na consulta (o numerador inclui todos os pares) |
| B3 | As portas 5433, 5434 e 3000 ficam publicadas só em `127.0.0.1` (o Metabase continua a chegar ao DW pela rede interna do Docker) |

Testes acrescentados: precisão dos alertas ≠ precisão de ordenação (cada uma igual à sua definição); partilha pública desativada; permissões dos grupos.

## 12. Notas para o relatório

- Um dashboard por requisito (RSD1–RSD6), como na NextByte. Os perfis vêm da proposta técnica.
- Segurança por menor privilégio: o Metabase lê só agregados e vistas, e os testes provam as recusas.
- Reprodutibilidade:
  - os dashboards são **código** (SQL versionado + especificação + API);
  - recriam-se num ambiente novo com 4 comandos;
  - a NextByte, pelo contrário, tinha dashboards só no Metabase.
