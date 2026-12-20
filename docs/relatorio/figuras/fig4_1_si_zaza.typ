// Figura do capítulo 4 — o sistema de dados no sistema de informação da ZAZA (Typst nativo).
// Estado de cada sistema: real, simulado com os dados reais da Nuna Lie, ou em falta (melhoria 8 da auditoria final).
#import "fig3_4_desenho.typ": *

#tela(15, 11.75, {
  // Moldura do sistema de dados deste projeto (desenhada primeiro, por trás das caixas).
  place(top + left, dx: 3.95cm, dy: 0.38cm, rect(width: 11.05cm, height: 8.3cm, radius: 4pt, fill: rgb("fffdf5"),
    stroke: (paint: rgb("b45309"), thickness: 0.7pt, dash: "dashed")))
  texto(0, 0, 3.6, [Sistemas operacionais da ZAZA], peso: "bold", cor: tinta)
  texto(3.95, 0, 11.05, [Sistema de dados deste projeto], peso: "bold", cor: rgb("92400e"))

  // Sistemas da ZAZA e fontes externas
  let lx = 0
  let lw = 3.6
  let lh = 0.8
  caixa(lx, 0.55, lw, lh, fundo: cores.simulado)[*Pontos de venda das lojas* \ relatório de vendas por produto e loja]
  caixa(lx, 1.5, lw, lh, fundo: cores.simulado)[*Programa de fidelização (CRM)* \ clientes com cartão e os seus talões]
  caixa(lx, 2.45, lw, lh, fundo: cores.simulado)[*ERP comercial* \ catálogo, atributos, preços e descontos]
  caixa(lx, 3.4, lw, lh, fundo: cores.simulado)[*Logística e armazém* \ reposições das lojas]
  caixa(lx, 4.35, lw, lh, tracejado: true, cor-texto: cinza)[*Loja online* \ sem dados no Visuelle 2.0]
  caixa(lx, 5.3, lw, lh, tracejado: true, cor-texto: cinza)[*Stock e fornecedores* \ stock e prazos de entrega]
  texto(lx, 6.3, lw, [Fontes externas], peso: "bold", cor: tinta)
  caixa(lx, 6.75, lw, lh, fundo: cores.real)[*Google Trends* \ interesse de pesquisa semanal (CSV)]
  caixa(lx, 7.7, lw, lh, fundo: cores.real)[*Amazon Reviews 2023* \ opiniões de clientes (JSON Lines)]

  // Bases de origem do sistema de dados
  caixa(4.2, 0.55, 3.2, 3.65, fundo: cores.sistema)[
    `visuelle_origem` \ (PostgreSQL)

    sistema operacional simulado: junta os quatro sistemas, com os dados reais da Nuna Lie

    importado uma vez]
  for y in (0.95, 1.9, 2.85, 3.8) { seta(lw, y, 4.2, y) }
  caixa(4.2, 7.7, 3.2, 0.8, fundo: cores.sistema)[`mongo_reviews` (MongoDB) \ documentos das reviews]
  seta(lw, 8.1, 4.2, 8.1)

  // Fluxos de retorno propostos
  let proposto = rgb("fce7f3")
  caixa(4.2, 4.65, 3.2, 2.0, fundo: proposto, tracejado: true, cor-texto: tinta)[
    *Proposto, não implementado*

    alertas e previsões para o planeamento das reposições; atributos em alta para o CRM (lote semanal, _push_)]
  seta(4.2, 5.3, lw, 4.0, tracejada: true, cor: cinza)
  // segunda seta, para o CRM (atributos em alta)
  linha(4.2, 4.95, 3.85, 4.95, tracejada: true, cor: cinza)
  linha(3.85, 4.95, 3.85, 2.1, tracejada: true, cor: cinza)
  seta(3.85, 2.1, lw, 2.1, tracejada: true, cor: cinza)

  // Integração, armazenamento, análise e visualização
  caixa(8.0, 0.55, 2.6, 7.95, fundo: cores.sistema)[
    *ETL* \ (`main_etl.py`)

    lote semanal, por _pull_, à data de referência

    só leitura nas fontes (RO3)

    _watermark_, regras de qualidade e quarentena]
  seta(7.4, 2.4, 8.0, 2.4)
  seta(lw, 7.15, 8.0, 7.15)
  seta(7.4, 8.1, 8.0, 8.1)

  caixa(11.2, 0.55, 3.65, 3.6, fundo: cores.sistema)[
    `visuelle_dw` (PostgreSQL)

    camadas `raw`, `stg`, `dw`, `ml` e `ctl`

    análise: indicadores, deteção precoce e previsão (`main_analise.py`)]
  seta(10.6, 2.4, 11.2, 2.4)
  caixa(11.2, 4.85, 3.65, 1.6, fundo: cores.sistema)[
    *Metabase*

    7 dashboards só de leitura; um grupo e uma conta por perfil (RO8)]
  seta(13.025, 4.15, 13.025, 4.85)

  // Distribuição aos perfis
  let pw = 2.8
  let px(i) = i * (pw + 0.25)
  linha(13.025, 6.45, 13.025, 9.0)
  linha(px(0) + pw / 2, 9.0, px(4) + pw / 2, 9.0)
  let perfis = ([Direção], [Gestão de categoria], [Planeamento e reposição], [Marketing e CRM], [Equipa de dados])
  for (i, p) in perfis.enumerate() {
    seta(px(i) + pw / 2, 9.0, px(i) + pw / 2, 9.4)
    caixa(px(i), 9.4, pw, 0.65, fundo: cores.pessoas)[*#p*]
  }

  // Legenda
  item-legenda(0, 10.5, cores.real)[dados reais]
  item-legenda(3.0, 10.5, cores.simulado)[papel simulado, com os dados reais da Nuna Lie]
  item-legenda(9.6, 10.5, white, tracejado: true)[em falta (fora do âmbito)]
  item-legenda(0, 10.95, cores.sistema)[componente do sistema de dados]
  item-legenda(5.2, 10.95, cores.pessoas)[áreas e perfis de utilização]
  item-legenda(9.6, 10.95, proposto, tracejado: true)[proposto, não implementado]
  texto(0, 11.35, 15, [Setas cheias: fluxos implementados. Setas a tracejado: fluxos propostos para produção.], tam: 6pt)
})
