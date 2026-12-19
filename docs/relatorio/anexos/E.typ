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

Este anexo resume os testes automáticos e os seus resultados. A estratégia de testes está no #ref(<cap-8>). As contagens vêm da recolha do pytest de #data-pt(recolha.data) (commit #raw(recolha.commit)): #strong[#recolha.testes testes], de #recolha.funcoes funções (algumas são parametrizadas). A lista completa vai anexada a este PDF (`E_lista_testes.csv`) e está no repositório (ver E.5).
#pdf.attach("E_lista_testes.csv", bytes(lista-testes), mime-type: "text/csv",
  description: "Lista completa dos testes recolhidos pelo pytest")

A lista deixou de vir da folha «Testes» de `acompanhamento_projeto.xlsx`. A folha estava congelada a 31/10/2026 e não havia script que a regenerasse: com as Fases 9 e 10, a D-03, a D-08 e a D-12, ficou com testes a menos e com um nome que já não existe. Agora, um script recolhe os testes do próprio código, e as Tabelas #ref(<tab-e-1>, supplement: none) e #ref(<tab-e-2>, supplement: none) contam-nos a partir dessa recolha. Assim, o anexo não diverge do que o pytest executa.

#strong[Ambientes:]

- computador do grupo: Windows, Docker Desktop, Python 3.14;
- ambiente de desenvolvimento: Linux, PostgreSQL 16, Python 3.14, sem Docker (até 31/10/2026).

=== E.1 Seleções e marcadores
<sec-e-1>
Os marcadores separam os testes pelo que precisam para correr. É o que permite a pirâmide de testes do #ref(<cap-8>): na base, #contar(com("unitario")) testes `unitario`, funções puras com dados sintéticos, que correm em poucos minutos (2 min 27 s a 19/12/2026, no computador do grupo) na CI e no _hook_ de pré-commit; acima, #contar(com("integracao")) testes `integracao`, sobre as bases e os dados reais. O pytest recusa marcadores que não estejam no `pytest.ini` (`--strict-markers`), para que um erro de escrita não deixe um teste fora de uma seleção.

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
Não há Fase 8 nos testes: é a auditoria e a validação (#ref(<anexo-f>)). As Fases 4 a 7 e 9 têm também verificadores só de leitura sobre o DW principal, `verificar_fase4` a `verificar_fase7` e `verificar_fase9` (E.4).

=== E.3 Resultados por fase e por ambiente
<sec-e-3>
#figure(kind: table, caption: [Resultados registados (registo datado)])[

#nota[Cada linha reflete o estado do repositório #strong[na data indicada]: os números de então não se corrigem com os de hoje. Até 31/10/2026, as contagens do computador do grupo são cumulativas (cada bateria inclui as fases anteriores). Os 3 testes de retoma da Fase 3 (I75) só entraram a 31/10/2026, depois da Fase 7.]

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
    [31/10/2026 (depois da correção I75)], [bateria rápida: 201 aprovados, 0 ignorados, 0 falhados; 20 min 38 s], [bateria rápida: 198 aprovados, 2 ignorados, 1 falhado (= 201); `completo` 5/5 (9 min 27 s). Ver a nota abaixo],
    [09/11/2026 (Fase 9)], [`test_fase9_reviews` 23/23; bateria rápida 224 aprovados, em 32 min, com o MongoDB e o Metabase ligados; `verificar_fase9` 14/14. No fecho do dia, com os 2 unitários da amostra de correspondências, `test_fase9_reviews` 25/25 (15 unitários e 10 de integração)], [---],
    [10/11/2026 (D-02, D-03, D-07, D-08, D-09, D-12)], [`test_fase10_microlotes` 16/16, em 545 s, numa base temporária apagada no fim; dashboard dos micro-lotes com os 8 cartões com dados; `-m unitario` 101/101 e CI verde; bateria rápida 297 aprovados, em 2~015 s; verificadores 18/18, 13/13, 13/13 e 14/14 (Fases 5, 6, 7 e 9)], [---],
    [11/11/2026 (D-04)], [`-m unitario` 107/107 (314 testes recolhidos); `test_fase7_metabase` 35/35], [---],
    [10/12/2026 (execução final)], [401/401: bateria por omissão 389 aprovados e 1 falhado, em 48 min 08 s; o teste que falhou foi corrigido e repetido (390/390); `completo` 5/5 (21 min 49 s); `lento` 6/6 (7 min 59 s); 207 unitários], [---],
    [11/12/2026 (verificação final)], [444 aprovados e 1 ignorado, de 445: bateria por omissão 433 aprovados e 1 ignorado, em 30 min 19 s; `completo` 5/5 (16 min 45 s); `lento` 6/6 (6 min 04 s); `unitario` 248 aprovados e 1 ignorado (59 s). O ignorado precisa do pandoc, que não está instalado neste computador e só serviu a conversão inicial do relatório], [---],
    [#strong[19/12/2026 (bateria final)]], [#strong[969 aprovados e 1 ignorado], de 970. 1.ª passagem (commit `eec5b3f`): bateria por omissão 948 aprovados, 4 falhados, 3 erros e 1 ignorado, em 46 min 29 s, com as falhas e os erros todos em `test_reprocessamento` (defeito de integração, ver abaixo); `completo` 6/6 (18 min 05 s); `lento` 7/7 (8 min 49 s); `unitario` 711 aprovados e 1 ignorado (2 min 27 s). 2.ª passagem por omissão, depois da correção (commit `fe2534d`): 956 aprovados e 1 ignorado, em 46 min 27 s. O ignorado é o do pandoc. CI no GitHub (`fe2534d`): `ruff` sem erros e 708 aprovados, com 4 ignorados (os 3 a mais precisam do Typst e da fonte Carlito)], [---],
  )]

] <tab-e-3>
#strong[A execução final (10/12/2026).] Correu depois das correções da auditoria final, sobre o DW principal e sobre a base de demonstração. O único teste que falhou comparava a precisão dos alertas no Metabase com um número fixo (37,5 %), que mudou com a correção H-02 (33,1 %): `test_precisao_dos_alertas_distinta_da_precisao_de_ordenacao`, da Fase 7. A correção não tocou no sistema: o teste passou a comparar o Metabase com a tabela `ml.antecedencia_deteccao` e com os factos, como os outros testes do Metabase (commit `c66a338`). Depois dessa execução entraram 44 testes: 2 de integração da Fase 7 (um compara os números escritos nos textos dos dashboards 2 e 4 com o DW; o outro confirma que as barras horizontais só servem listas curtas), 1 unitário do ETL (uma interrupção depois do COMMIT não marca a carga como falhada) e 41 unitários das ferramentas do relatório em Typst (ADR-0022). Daí os 445 testes recolhidos a 11/12/2026. Na verificação final desse dia correram todos: 444 passaram e 1 ficou ignorado, por faltar o pandoc.

#strong[A bateria final (19/12/2026).] Correu no computador do grupo (Windows 11, Docker Desktop, Python 3.14), um passo de cada vez, com a cache do WSL libertada antes de cada passo pesado. Os testes novos desde 11/12/2026 cobrem sobretudo as cópias de segurança, a operação e monitorização, a proteção de dados, o reprocessamento a partir da `raw` e as experiências pré-registadas. Na 1.ª passagem, as 4 falhas e os 3 erros vieram todos de `test_reprocessamento`, por um defeito de integração entre o reprocessamento a partir da `raw` (E50) e a lista de supressão (RC8), juntos a 15/12/2026: o RC8 passou a lista de supressão como 4.º argumento de `FonteInterna.extrair`, e o extrator da `raw` ficou com 3 argumentos e sem a lista. Só os testes de integração o mostravam; o teste unitário fixava a assinatura antiga. O `verificar_reprocessamento` parou com o mesmo erro. Na correção (commit `fe2534d`), o extrator da `raw` passou a ter o contrato do extrator da origem e a aplicar a lista de supressão aos talões: um titular eliminado não volta num reprocessamento. O teste unitário passou a exigir a assinatura de `FonteInterna.extrair` (falhava antes da correção e passa depois), e um teste de integração novo confirma que, com um cliente na lista, a origem e a `raw` dão as mesmas linhas, sem esse cliente. Depois da correção, `test_reprocessamento` deu 21 aprovados (5 min 04 s), o _hook_ 711 aprovados e 1 ignorado, e a 2.ª passagem por omissão 956 aprovados e 1 ignorado. Somados os 6 `completo` e os 7 `lento` da 1.ª passagem, a bateria deu 969 aprovados e 1 ignorado, dos 970 testes recolhidos (commit `fe2534d`). A correção está coberta pelos 21 testes de `test_reprocessamento` da bateria por omissão (7 unitários e 14 de integração) e pelo `verificar_reprocessamento` na escala completa (os cinco factos do DW principal, comparados com `EXCEPT` nos dois sentidos), que correu no mesmo dia, depois da correção, sem diferenças (E.4).

#strong[Nota sobre a bateria rápida no ambiente de desenvolvimento (31/10/2026).] O registo de progresso guarda o resumo «198 passed, 2 skipped» e indica que a única falha é o teste dos contentores Docker, que não existem nesse ambiente: 198 + 2 + 1 = 201. A saída original do pytest com os nomes dos testes ignorados não foi guardada. A folha «Testes» identificava como não executáveis nesse ambiente exatamente três testes:

- `test_fase0_docker::test_servicos_estao_healthy`, a falha (sem contentores);
- `test_fase7_metabase::test_metabase_ligado_ao_dw_so_de_leitura` e `test_fase7_metabase::test_seis_dashboards_criados_e_todos_os_cartoes_com_dados` (o nome de então; com a D-12 passou a `test_sete_dashboards_…`), que precisam do serviço Metabase.

Estes dois testes do Metabase dependem de um #emph[fixture] que ignora o teste quando o serviço não está acessível. A atribuição dos 2 ignorados a estes testes é, por isso, uma inferência a partir da folha e do código, não um registo nominal da execução.

#figure(kind: table, caption: [Estado de cada grupo de testes por ambiente])[

#align(center)[#table(
    columns: (auto, 1.6fr, 1.3fr, 1fr),
    align: (left, left, left, left),
    table.header([Grupo], [Computador do grupo], [Ambiente de desenvolvimento (31/10/2026)], [Auditoria inicial (clone limpo em Windows, 07--08/11/2026)]),
    table.hline(),
    [Bateria por omissão], [#strong[956 aprovados e 1 ignorado] a 19/12/2026, na 2.ª passagem (433 aprovados e 1 ignorado a 11/12/2026; 390/390 a 10/12/2026; 201/201 a 31/10/2026)], [198 aprovados, 2 ignorados (Metabase), 1 falhado (contentores Docker), de 201], [201/201],
    [`completo` (6; 5 até 11/12/2026)], [#strong[6/6] a 19/12/2026; 5/5 a 10/12/2026 e a 11/12/2026; antes, não executados], [5/5], [5/5],
    [`lento` (7; 6 até 11/12/2026; 2 a 31/10/2026)], [#strong[7/7] a 19/12/2026; 6/6 a 10/12/2026 e a 11/12/2026; antes, não executados, por serem destrutivos], [2/2], [2/2],
  )]

] <tab-e-4>
Até 31/10/2026, os testes `completo` e `lento` só tinham corrido no ambiente de desenvolvimento, com o mesmo código e os mesmos CSV, verificados por SHA-256. Na auditoria inicial passaram num clone limpo em Windows (208/208), e a 10/12/2026 correram também no computador do grupo. Os 2 testes `lento` da Fase 1 apagaram e recriaram a base de origem, e confirmaram que a reimportação dá exatamente o mesmo resultado.

=== E.4 Verificações adicionais
<sec-e-4>
#align(center)[#table(
    columns: 4,
    align: (left, left, left, left),
    table.header([Verificação], [Ambiente], [Resultado], [Anexo]),
    table.hline(),
    [Auditoria técnica interna (scripts `a1`--`a6`\; `a7` acrescentado na revisão do #ref(<cap-7>))], [desenvolvimento, com comparação com o DW do grupo através do Metabase (só os 14 objetos autorizados na altura)], [sem erros de dados nem de cálculo], [F],
    [Validação de ponta a ponta da cadeia de dados e análise], [desenvolvimento (Linux), bases temporárias], [igual ao DW de referência nos dados de negócio; `verificar_fase4/5/6` 30/30, 18/18, 13/13], [F],
    [Verificadores só de leitura depois da execução final (10/12/2026), na verificação final (11/12/2026) e na bateria final (19/12/2026)], [computador do grupo, DW principal], [`verificar_fase4/5/6/7/9`: 30/30, 18/18, 13/13, 13/13 e 14/14; a 19/12/2026, o `verificar_fase7` com os 7 dashboards e os 49 cartões com dados], [---],
    [`verificar_reprocessamento` na escala completa (os cinco factos do DW principal, `EXCEPT` nos dois sentidos)], [computador do grupo, base temporária com todos os factos], [a 19/12/2026, antes da correção, parou com o erro do defeito de integração (E.3); depois da correção, no mesmo dia: os cinco factos iguais ao DW nos dois sentidos (3~150~684, 939~678, 1~280~416, 21~120 e 6~433 linhas; 0 diferenças), em 6 min 17 s], [---],
  )]

=== E.5 Lista completa e como se regenera
<sec-e-5>
A lista tem uma linha por teste recolhido, com sete colunas: a fase, o ficheiro, a função, o teste (com os parâmetros), os marcadores, a seleção (`rápida`, `lento` ou `completo`) e o que verifica (a 1.ª frase da docstring ou, sem docstring, o nome da função em palavras, porque os nomes são frases: «porta invalida»). Fica em três sítios, com o mesmo conteúdo: anexada a este PDF, como `E_lista_testes.csv`; no repositório, em `docs/relatorio/anexos/repositorio/E_lista_testes.csv`; e formatada em `anexos/repositorio/E_lista_testes.typ`, que se compila à parte.

Para a regenerar depois de mudar os testes, na raiz do repositório:

```powershell
python docs/relatorio/anexos/gerar_anexo_e.py   # recolhe; não executa nem liga às bases
```

O script corre `pytest --collect-only -m ""` (o `-m ""` anula o filtro por omissão, para recolher também os `lento` e os `completo`) e escreve o CSV e o `E_dados.typ` que este anexo lê. Recolhe, não executa: os resultados das execuções são os registos datados da #ref(<tab-e-3>).

] <anexo-e>
