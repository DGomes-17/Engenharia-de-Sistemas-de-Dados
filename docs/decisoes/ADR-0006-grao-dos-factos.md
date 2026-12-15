# ADR-0006 — Grão dos factos, membros especiais e um único facto de previsões com dois níveis

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como C3, I19, I20, I21, I35, I36, I59)

> **Nota de 2026-11-10 (Fase 9):** A Fase 9 acrescenta `dw.fact_opiniao_atributo`, com grão atributo × semana e medidas aditivas (contagens e somas). As taxas calculam-se na vista `dw.vw_opiniao_atributo` (ADR-0019).

> **Emenda de 2026-12-10 (auditoria final; DOC-12):** a remissão para o rascunho ADR-R-0003 passa para o ADR-0003, aceite a 2026-11-11.

> **Emenda de 2026-12-14 (programa de excelência, E06):** Tipo de cada facto pelo critério de Kimball e Ross (2013): `fact_compra` é transacional; `fact_reposicao` e `fact_opiniao_atributo` são transacionais agregados à semana (a falta de linha é um zero; no facto das reviews, quota 0, como em `src/analise/experiencia_reviews.py:47-53`); `fact_relatorio_vendas`, `fact_interesse_pesquisa` e `fact_tendencia_atributo` são instantâneos periódicos; `fact_previsao` comporta-se como instantâneo acumulado (quatro papéis de data; `valor_real` fica NULL até o alvo terminar e é preenchido por uma execução posterior). O facto de previsões é um desvio deliberado à regra de um só grão por facto (dois grãos e duas unidades em `valor_previsto`), controlado pela restrição `CHECK` em `database/dw/08_factos_analiticos.sql:75` e pelos testes `test_niveis_de_previsao_nunca_misturados`, `test_fact_previsao_nivel_produto` e `test_fact_previsao_nivel_atributo`. O outro desvio é `dim_data` diária referenciada por factos semanais (I19): os factos semanais agregam-se só por `ano_iso`, `semana_iso` ou `inicio_semana`, e nenhuma consulta publicada usa os atributos do dia (`docs/auditoria/2026-12-14-excelencia/e06_modelacao_dimensional.py`; não há teste automático). A aditividade de cada medida está no Anexo A do relatório (A.4).

## Contexto

As fontes têm grãos diferentes: linha de talão (cliente × produto × loja × instante), reposição semanal (produto × loja × semana ISO), relatório de 12 semanas (produto × loja × semana do ciclo) e Google Trends (termo × semana). As análises produzem tendências (atributo × semana) e previsões por produto e por atributo.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Um facto por grão natural (6 factos), PK no grão, membros −1/−2 só em `dim_atributo`/`dim_produto`, e um só `fact_previsao` com `nivel` e `medida`** — *escolhida* | grão inequívoco nos factos de base; nada se perde; um só catálogo de modelos e uma vista de avaliação | `fact_previsao` mistura dois grãos e duas medidas |
| B. Agregar tudo à semana × produto × loja | um só facto simples | perde a linha de talão e a linhagem; mistura talões e relatório |
| C. Dois factos de previsão (produto e atributo) | grão de previsão inequívoco | lógica de avaliação e dashboards duplicada |
| Não fazer (consultar a origem) | — | sem modelo analítico |

## Decisão e trade-off

Opção A: preservar o grão de cada fonte e nunca somar talões com relatório (I35). No facto de previsões, a simplicidade de um catálogo único pesou mais do que a pureza do grão, com mitigação por vistas que agrupam sempre por `nivel`.

## Consequências

- **Mais fácil:** reconciliação linha a linha com a origem; linhagem por `execucao_id`; avaliação separada por nível (C3).
- **Mais difícil:** consultas ad hoc a `fact_previsao` podem somar níveis por engano.
- **Dívida aceite:** sem `dim_cliente` (o cliente fica como dimensão degenerada); `dim_loja` só com o identificador (ver ADR-0003 e achado E-01).

## Validação

PK no grão em todos os factos; testes de reconciliação das Fases 3–6; vistas `vw_avaliacao_modelo` iguais ao Python (teste da Fase 6).

## Como explicar ao professor

Cada facto tem uma frase de grão: «uma linha é uma linha de talão», «uma linha é um produto numa loja numa semana de reposição», e assim por diante. Nunca juntamos talões com o relatório de vendas, porque se sobrepõem em cerca de 84% e somá-los contaria duas vezes. As previsões por produto e por atributo partilham uma tabela, mas estão separadas por nível e nunca são avaliadas em conjunto.

## Perguntas prováveis do júri

- **P:** Qual é o grão de `fact_previsao`? — **R:** Modelo × entidade (produto ou atributo) × origem × período-alvo; o nível diz qual das duas entidades está preenchida e a outra fica no membro −2.
- **P:** Porque não uma dimensão cliente? — **R:** Os modelos não usam atributos de cliente (não existem no dataset); o identificador fica como dimensão degenerada para a deteção de anomalias.
- **P:** Porque é que a loja não tem atributos? — **R:** O dataset não os traz diretamente; a correspondência loja → localidade existe mas não foi integrada.

## Gatilhos de revisão

Novas análises por cliente ou por loja; erros de soma entre níveis nos dashboards.

## Referências

`database/dw/05_dimensoes.sql`; `database/dw/06_factos_internos.sql`; `database/dw/08_factos_analiticos.sql:59-92`; `docs/decisoes.md` (C3, I19–I21, I35, I36, I59).
