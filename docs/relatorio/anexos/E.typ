// Anexo E — testes de aceitação. As contagens saem da recolha do pytest (E_dados.typ, gerado por
// gerar_anexo_e.py); só o texto e os resultados datados se escrevem à mão (TST-06, MB-10, REL2-10, RAST-07).
#import "../zaza.typ": *
#import "E_dados.typ": recolha, marcadores, lista-testes

#let testes = csv(bytes(lista-testes), row-type: dictionary)
#let marcas(t) = t.marcadores.split(" ")
#let contar(f) = testes.filter(f).len()
#let com(m) = t => m in marcas(t)
#let data-pt(iso) = iso.split("-").rev().join("/")
#let ficheiros(lista) = lista.map(t => t.ficheiro).dedup()
#let nome-curto(caminho) = caminho.split("/").last().trim(".py", at: end)

#inicio-anexo("E")
#attachment(caption: [Testes de aceitação: resumo e resultados], numbering: "A")[

Este anexo resume os testes automáticos e os seus resultados. A estratégia de testes está no #ref(<cap-8>). As contagens vêm da recolha do pytest de #data-pt(recolha.data) (commit #raw(recolha.commit)): #strong[#recolha.testes testes], de #recolha.funcoes funções (algumas são parametrizadas). A lista completa vai anexada a este PDF (`E_lista_testes.csv`) e está no repositório (ver E.4).
#pdf.attach("E_lista_testes.csv", bytes(lista-testes), mime-type: "text/csv",
  description: "Lista completa dos testes recolhidos pelo pytest")

As Tabelas #ref(<tab-e-1>, supplement: none) e #ref(<tab-e-2>, supplement: none) contam os testes a partir dessa recolha, e não de uma lista mantida à mão; assim, o anexo não diverge do que o pytest executa.

#strong[Ambientes:]

- computador do grupo: Windows, Docker Desktop, Python 3.14;
- ambiente de desenvolvimento: Linux, PostgreSQL 16, Python 3.14, sem Docker (até 31/10/2026).

=== E.1 Seleções e marcadores
<sec-e-1>
Os marcadores separam os testes pelo que precisam para correr, e o pytest recusa os que não estão no `pytest.ini` (`--strict-markers`), para que um erro de escrita não deixe um teste fora de uma seleção. A pirâmide que esta separação permite (os #contar(com("unitario")) `unitario` na CI e no _hook_, os #contar(com("integracao")) `integracao` sobre as bases e os dados reais) está na #ref(<sec-8-3>).

#figure(kind: table, caption: [Seleções e marcadores (#recolha.testes testes recolhidos pelo pytest)])[

#nota[Descrição dos marcadores: texto do `pytest.ini`.]

#align(center)[#table(
    columns: 4,
    align: (left, left, right, left),
    table.header([Seleção ou marcador], [Comando], [Testes], [O que significa]),
    table.hline(),
    [Bateria por omissão], [`python -m pytest`], [#contar(t => t.selecao == "rápida")], [o `pytest.ini` aplica `-m "not lento and not completo"`; inclui os unitários e não escreve na origem],
    [`completo`], [`-m completo`], [#contar(com("completo"))], [carregam todo o histórico em bases temporárias: equivalência entre carga incremental e carga única e reconciliação total (4), anomalia de março de 2020 (1) e reprocessamento da 1.ª extração das reviews a partir da `raw` do DW principal (1)],
    [`lento`], [`-m lento`], [#contar(com("lento"))], [os 2 da Fase 1 apagam e recriam a base de origem (destrutivos); os 4 da Fase 10 criam e apagam uma base temporária no servidor do DW; o da comparação com a decisão revelada da empresa (P-10, Fase 5) recalcula os 8 cortes e 2~000 réplicas do _bootstrap_, só com leitura (cerca de 3 min)],
    [Todos], [`-m ""`], [#testes.len()], [o `-m` da linha de comandos substitui o filtro do `pytest.ini`],
    table.hline(),
    ..marcadores.filter(((m, _)) => m not in ("lento", "completo")).map(((m, d)) => (
      raw(m), raw("-m " + m), [#contar(com(m))], [#d])).flatten(),
  )]

] <tab-e-1>
Um teste pode ter mais de um marcador: os do MongoDB, por exemplo, são `integracao` e `mongo`. Os #contar(t => not ("unitario" in marcas(t) or "integracao" in marcas(t))) que não são `unitario` nem `integracao` são os de `dados`, `docker` e `metabase` e o `completo` do reprocessamento a partir da `raw`.

=== E.2 Testes por fase
<sec-e-2>
#let fases = (
  ("0", [Estrutura e ambiente], [configuração válida e inválida; ligação às duas bases; Compose válido, com os 4 serviços e _healthcheck_; as duas bases saudáveis; CSV iguais ao manifesto]),
  ("1", [Base de origem], [contagens e somas iguais aos CSV; problemas de qualidade preservados; reimportação igual e atómica (`lento`)]),
  ("2", [DW: esquemas, controlo e dimensões], [96 atributos com correspondência no Google Trends; chaves únicas; membros especiais; sem fuga de informação nas dimensões]),
  ("3", [ETL dos factos internos], [incremental = carga única; idempotência; nada posterior à referência; reconciliação; falha e retoma]),
  ("4", [Google Trends], [220 × 96 valores; nulos (−1) distintos dos zeros; só semanas terminadas; ficheiro alterado recusado]),
  ("5", [Indicadores, deteção precoce e alertas (D-03)], [anti-fuga com dados reais; M2 melhor do que M0; anomalia em março de 2020; antecedência e persistência dos alertas iguais às dos factos; com a decisão revelada da empresa (P-10), as comparações alargadas reproduzem as oficiais (`lento`)]),
  ("6", [Previsão por atributo], [MAE do sazonal ingénuo reproduzido; anti-fuga; métricas por nível; sMAPE e RMSE iguais em Python e em SQL (D-09); com o início do teste explícito, as previsões do DW reproduzidas (E24)]),
  ("7", [Metabase], [permissões mínimas do utilizador só de leitura; 7 dashboards com todos os cartões com dados; números e textos iguais aos do DW; cada perfil vê só os seus dashboards (D-12)]),
  ("9", [Reviews em MongoDB], [carga idempotente e manifesto; incremental = carga única; modos recusados e falha simulada; reconciliação semana a semana entre o MongoDB e o `raw`; regras Q11–Q13]),
  ("10", [Micro-lotes (D-02)], [os _watermarks_ avançam uma semana por lote sem passar a referência; repetir o último lote não muda os factos; o DW principal fica igual]),
  ("outros", [Operação, proteção de dados e experiências], [cópias de segurança com restauro (RM8); vistas de operação e monitorização do script 18 (RO7, RM7); lista de supressão, eliminação de um titular e papel só de leitura na origem (RC8); reprocessamento a partir da `raw` igual ao DW (E50); experiências pré-registadas coerentes com o DW principal, só com leitura]),
  ("unitários", [Bateria unitária (D-08)], [transformações, métricas, indicadores, escala do Google Trends, deteção fora da dobra, robustez, nomes do Metabase, _hook_, ferramentas do relatório, experiências pré-registadas, cópias de segurança, agendamento, eliminação de titulares e lista de supressão]),
)
#figure(kind: table, caption: [Testes por fase e critério principal de aceitação])[

#nota[Contagens da recolha do pytest. Os testes `unitario` de cada fase estão na coluna própria; a pasta `tests/unitarios/` só tem testes desses.]

#align(center)[#table(
    columns: (1fr, 1.1fr, auto, auto, 2.2fr),
    align: (left, left, right, right, left),
    table.header([Fase], [Ficheiro(s)], [Testes], [dos quais `unitario`], [Critério principal (#ref(<cap-3>), #ref(<tab-3-2>))]),
    table.hline(),
    ..fases.map(((f, nome, criterio)) => {
      let ts = testes.filter(t => t.fase == f)
      let fs = ficheiros(ts)
      let extra = ("lento", "completo").filter(m => ts.any(com(m))).map(m => [#ts.filter(com(m)).len() #raw(m)])
      (
        if f in ("unitários", "outros") [#nome] else [#f --- #nome],
        if f == "unitários" [`tests/unitarios/` (#fs.len() ficheiros)] else { fs.map(x => raw(nome-curto(x))).join(linebreak()) },
        if extra.len() > 0 [#ts.len() (#extra.join[, ])] else [#ts.len()],
        [#ts.filter(com("unitario")).len()],
        criterio,
      )
    }).flatten(),
    table.hline(),
    [Total], [#ficheiros(testes).len() ficheiros], [#testes.len()], [#contar(com("unitario"))], [],
  )]

] <tab-e-2>
Não há Fase 8 nos testes: é a auditoria e a validação (#ref(<anexo-f>)).

=== E.3 Resultados por fase e por ambiente
<sec-e-3>
#figure(kind: table, caption: [Validação de cada fase (registo datado)])[

#nota[Cada linha reflete o estado do repositório #strong[na data indicada]: os números de então não se corrigem com os de hoje. Até 31/10/2026, as contagens do computador do grupo são cumulativas (cada bateria inclui as fases anteriores). As execuções completas da bateria (31/10, 10/12, 11/12 e 19/12/2026, com o defeito de integração da bateria final) estão na #ref(<tab-8-6>) e na #ref(<sec-8-4>)\; o estado por ambiente, na #ref(<tab-e-4>).]

#align(center)[#table(
    columns: 3,
    align: (left, left, left),
    table.header([Fase ou data], [Computador do grupo], [Ambiente de desenvolvimento]),
    table.hline(),
    [0], [24/24], [aprovados, exceto o teste dos contentores Docker, que não existem nesse ambiente],
    [1], [63 aprovados (24 da Fase 0 + 39 da Fase 1), `lento` excluídos], [41/41 da Fase 1, incluindo os 2 `lento`],
    [2], [97 aprovados], [34/34 da Fase 2],
    [3], [114 aprovados], [17 rápidos da Fase 3 + 4 `completo` aprovados],
    [4], [137 aprovados; `verificar_fase4` 30/30], [23 da Fase 4 aprovados],
    [5], [154 aprovados; `verificar_fase5` 18/18], [17 rápidos + 1 `completo` aprovados],
    [6], [166 aprovados; `verificar_fase6` 13/13], [12 da Fase 6 aprovados],
    [7], [32 testes da Fase 7 aprovados; `verificar_fase7` 12/12; 43 cartões com dados (depois das correções da auditoria da Fase 8)], [testes sem o serviço Metabase aprovados],
    [09/11/2026 (Fase 9)], [`test_fase9_reviews` 23/23; bateria rápida 224 aprovados, em 32 min, com o MongoDB e o Metabase ligados; `verificar_fase9` 14/14. No fecho do dia, com os 2 unitários da amostra de correspondências, `test_fase9_reviews` 25/25 (15 unitários e 10 de integração)], [---],
    [10/11/2026 (Fase 10)], [`test_fase10_microlotes` 16/16, em 545 s, numa base temporária apagada no fim; dashboard dos micro-lotes com os 8 cartões com dados; `-m unitario` 101/101 e CI verde; bateria rápida 297 aprovados, em 2~015 s; verificadores 18/18, 13/13, 13/13 e 14/14 (Fases 5, 6, 7 e 9)], [---],
  )]

] <tab-e-3>

#figure(kind: table, caption: [Estado de cada grupo de testes por ambiente])[

#align(center)[#table(
    columns: (auto, 1.6fr, 1.3fr, 1fr),
    align: (left, left, left, left),
    table.header([Grupo], [Computador do grupo], [Ambiente de desenvolvimento (31/10/2026)], [Auditoria inicial (clone limpo em Windows, 07--08/11/2026)]),
    table.hline(),
    [Bateria por omissão], [#strong[956 aprovados e 1 ignorado] a 19/12/2026 (2.ª passagem; execuções anteriores na #ref(<tab-8-6>))], [198 aprovados, 2 ignorados (Metabase), 1 falhado (contentores Docker), de 201], [201/201],
    [`completo` (6; 5 a 31/10/2026)], [#strong[6/6] a 19/12/2026; antes de 10/12/2026, não executados neste computador], [5/5], [5/5],
    [`lento` (7; 2 a 31/10/2026)], [#strong[7/7] a 19/12/2026; antes de 10/12/2026, não executados, por serem destrutivos], [2/2], [2/2],
  )]

] <tab-e-4>
#strong[Ignorados no ambiente de desenvolvimento (31/10/2026).] O registo de progresso guarda só o resumo («198 passed, 2 skipped») e a falha do teste dos contentores Docker, que não existem nesse ambiente. Os 2 ignorados atribuem-se aos dois testes do Metabase, que um #emph[fixture] ignora quando o serviço não está acessível; é uma inferência a partir da folha «Testes» de `acompanhamento_projeto.xlsx` (a lista de testes mantida à mão até 31/10/2026) e do código, e não um registo nominal da execução.

=== E.4 Lista completa e como se regenera
<sec-e-5>
A lista tem uma linha por teste recolhido, com sete colunas: a fase, o ficheiro, a função, o teste (com os parâmetros), os marcadores, a seleção (`rápida`, `lento` ou `completo`) e o que verifica (a 1.ª frase da docstring ou, sem docstring, o nome da função em palavras, porque os nomes são frases: «porta invalida»). Fica em três sítios, com o mesmo conteúdo: anexada a este PDF, como `E_lista_testes.csv`; no repositório, em `docs/relatorio/anexos/repositorio/E_lista_testes.csv`; e formatada em `anexos/repositorio/E_lista_testes.typ`, que se compila à parte.

Para a regenerar depois de mudar os testes, na raiz do repositório:

```powershell
python docs/relatorio/anexos/gerar_anexo_e.py   # recolhe; não executa nem liga às bases
```

O script corre `pytest --collect-only -m ""` (o `-m ""` anula o filtro por omissão, para recolher também os `lento` e os `completo`) e escreve o CSV e o `E_dados.typ` que este anexo lê. Recolhe, não executa: os resultados das execuções são os registos datados das Tabelas #ref(<tab-e-3>, supplement: none) e #ref(<tab-8-6>, supplement: none).

] <anexo-e>
