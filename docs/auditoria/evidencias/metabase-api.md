# Evidência do Metabase (API, só leitura)

URL: http://localhost:13000 (porta da auditoria) · recolhido pelo auditor com as credenciais de administrador definidas no .env do clone limpo (não registadas aqui).

- `/api/health`: {'status': 'ok'} (2106 ms)
- autenticação: ok
- versão: v0.58.38 (2026-10-23)
- utilizadores: 1 → admin@… (superuser=True)
- grupos de permissões: Administrators (1 membros), All Users (1 membros)
- bases ligadas: Visuelle DW (só leitura) [postgres] user=metabase_leitura schema-filter=dw
- definição `enable-public-sharing`: False
- definição `enable-embedding`: None
- definição `email-smtp-host`: None
- definição `site-locale`: None
- definição `report-timezone`: None
- definição `anon-tracking-enabled`: None
- definição `check-for-updates`: None
- dashboards: 6
  - `1 · Tendências por categoria, cor e tecido`: 8 cartões de consulta + 1 de texto; parâmetros: 4 (2234 ms para carregar a definição)
  - `2 · Deteção precoce e alertas de produtos promissores`: 10 cartões de consulta + 1 de texto; parâmetros: 4 (2206 ms para carregar a definição)
  - `3 · Previsões versus valores observados`: 6 cartões de consulta + 2 de texto; parâmetros: 4 (2151 ms para carregar a definição)
  - `4 · Avaliação e comparação dos modelos`: 5 cartões de consulta + 2 de texto; parâmetros: 3 (2165 ms para carregar a definição)
  - `5 · Vendas e Google Trends (comparação descritiva)`: 5 cartões de consulta + 1 de texto; parâmetros: 3 (2144 ms para carregar a definição)
  - `6 · Qualidade dos dados e quarentena`: 9 cartões de consulta + 2 de texto; parâmetros: 0 (2150 ms para carregar a definição)
- alertas (`/api/alert`): 0; subscrições (`/api/pulse`): 0

## Desempenho: cartões do dashboard `1 · Tendências por categoria, cor e tecido` (POST /api/card/{id}/query, parâmetros por omissão)

| cartão | 1.ª execução (ms) | 2.ª execução (ms) | linhas | estado |
|---|---|---|---|---|
| 1 · Atributos na última semana (ordenados por momentum) | 2255 | 2168 | 18 | completed |
| 1 · Semanas com tendência anómala | 2138 | 2120 | 67 | completed |
| 1 · Quedas anómalas no período | 2144 | 2129 | 1 | completed |
| 1 · Intensidade semanal (unidades por par ativo) | 2178 | 2166 | 1005 | completed |
| 1 · Última semana com dados | 2115 | 2128 | 1 | completed |
| 1 · Subidas anómalas no período | 2127 | 2171 | 1 | completed |
| 1 · Crescimento homólogo e momentum (escala log) | 2132 | 2192 | 116 | completed |
| 1 · Atributos com cobertura na última semana | 2403 | 2236 | 1 | completed |

Resumo 2.ª execução: mín 2120 ms · mediana 2168 ms · máx 2236 ms · total 17310 ms (8 cartões)
