// Figura 3.3 — processos principais do sistema (Typst nativo; substitui o PNG gerado do .mmd).
// Cinco processos do enunciado, com as fontes da Fase 9, os micro-lotes da Fase 10, as regras Q01–Q13 e o RSD7.
#import "fig3_4_desenho.typ": *

#tela(15, 5.0, {
  let w = 2.64
  let g = 0.45
  let x(i) = i * (w + g)
  let h = 3.05
  caixa(x(0), 0, w, h, fundo: cores.ficheiro)[
    *1. Angariação*

    CSV do Visuelle 2.0 → `visuelle_origem`

    JSON Lines da Amazon → MongoDB

    CSV do Google Trends, com cópia datada

    manifestos SHA-256]
  caixa(x(1), 0, w, h, fundo: cores.python)[
    *2. Integração*

    ETL incremental por data de referência

    _watermark_ e idempotência

    micro-lotes semanais (Fase 10)

    → `raw`]
  caixa(x(2), 0, w, h, fundo: cores.python)[
    *3. Transformação*

    regras Q01–Q13 e quarentena

    → `stg` → `dw`

    modelo dimensional: 5 dimensões e 7 factos]
  caixa(x(3), 0, w, h, fundo: cores.python)[
    *4. Análise*

    indicadores de tendência

    deteção aos 14 dias (#box[M0–M3])

    previsão a 1, 4 e 8 semanas

    → `dw` e `ml`; modelos do corte operacional em `modelos/`]
  caixa(x(4), 0, w, h, fundo: cores.docker)[
    *5. Visualização*

    Metabase só de leitura

    7 dashboards (#box[RSD1–RSD7])

    um grupo por perfil

    Micro-lotes na demonstração]
  for i in range(4) { seta(x(i) + w, h / 2, x(i + 1), h / 2) }

  caixa(0, 3.85, 15, 0.8, fundo: cores.controlo)[*Controlo transversal:* `ctl.execucao` · `ctl.watermark` · `ctl.quarentena` · regras anti-fuga · testes e verificadores (`verificar_faseN`)]
  for i in range(5) { linha(x(i) + w / 2, h, x(i) + w / 2, 3.85, tracejada: true, cor: cinza) }
})
