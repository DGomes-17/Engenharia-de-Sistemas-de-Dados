// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/A_dicionario_dados.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("A", quebra: false)
#paisagem[
#attachment(caption: [Dicionário de dados], numbering: "A")[

Gerado por leitura dos catálogos de `visuelle_origem` e `visuelle_dw` (DW de referência do ambiente de desenvolvimento, referência 2020-02-24; ligações só de leitura). As contagens são as desse ambiente. A auditoria da Fase 8 comparou com o DW do grupo só os 14 objetos do `dw` acessíveis ao papel de leitura do Metabase; as tabelas técnicas (`ctl`, `raw`, `stg`) refletem o histórico de execuções do ambiente de desenvolvimento e não foram comparadas. As descrições vêm, por esta ordem: dos comentários SQL das bases; da implementação (código de importação e de transformação, DDL, definição das vistas), indicada entre parênteses retos; das Tabelas #ref(<tab-6-5>, supplement: none)--#ref(<tab-6-9>, supplement: none) do #ref(<cap-6>). Quando nenhuma fonte confirma o significado, a coluna fica marcada como #emph[não documentado]. Nenhum significado foi inferido só a partir do nome.

O dicionário contém só a estrutura, sem valores de dados. Mostra a origem e o esquema `dw` (tabelas e vistas) ao nível da coluna; `raw`, `stg`, `ml` e `ctl` aparecem ao nível da tabela (A.3). O dicionário completo de todas as colunas fica no repositório: `docs/relatorio/anexos/repositorio/A_dicionario_completo.md`.

#strong[Nota.] Os comentários SQL de `origem.cliente` e de `dw.fact_compra.cliente_id` dizem \"anonimizados\" e reproduzem a descrição do conjunto de dados. Neste relatório, os identificadores são tratados como #strong[pseudonimizados] (#ref(<cap-2>)). Os comentários não foram alterados, porque as bases não são modificadas nesta fase.

=== A.1 Base de origem (`visuelle_origem`, esquema `origem`)
<sec-a-1>
===== `origem.cliente`
Clientes com cartão de fidelização (ids anonimizados de customer\_data.csv; inclui o id 0) #emph[\[comentário SQL original; neste relatório, os identificadores são tratados como pseudonimizados --- #ref(<cap-2>, supplement: [Cap.])\]]
Linhas à data de referência 2020-02-24: 665 285

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`cliente_id`], [integer], [PK], [não], [], [identificador de cliente (`customer` de customer\_data.csv); pseudonimizado (#ref(<cap-2>, supplement: [Cap.])) \[importar\_origem.py\]],
  )]

===== `origem.compra_cliente`
Linhas de talão de clientes fidelizados (customer\_data.csv). Não é o total de vendas da empresa
Linhas à data de referência 2020-02-24: 3 184 162

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`linha_id`], [bigint], [PK], [não], [], [Número da linha de dados no CSV (1 = primeira linha após o cabeçalho): rastreável e determinístico. A fonte tem duplicados exatos, por isso não há chave natural \[comentário SQL\]],
    [`cliente_id`], [integer], [FK → origem.cliente], [não], [], [`customer` do talão: identificador de cliente pseudonimizado (#ref(<cap-2>, supplement: [Cap.])) \[importar\_origem.py\]],
    [`loja_id`], [integer], [FK → origem.loja], [não], [], [#strong[chave natural] `retail` do talão \[importar\_origem.py\]],
    [`produto_id`], [integer], [FK → origem.produto], [não], [], [#strong[chave natural] `external_code` do talão \[importar\_origem.py\]],
    [`data_hora`], [timestamp without time zone], [], [não], [], [`data` do talão (AAAA-MM-DD HH:MM:SS) \[importar\_origem.py\]],
    [`quantidade`], [integer], [], [não], [], [`qty` do talão \[importar\_origem.py\]],
  )]

===== `origem.desconto_semanal`
price\_discount\_series.csv em formato longo. Desconto em fração (0 a 1); o NaN da fonte é guardado como NULL
Linhas à data de referência 2020-02-24: 1 282 200

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK composta (com loja\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `external_code` \[importar\_origem.py\]],
    [`loja_id`], [integer], [PK composta (com produto\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `retail` \[importar\_origem.py\]],
    [`semana_ciclo`], [smallint], [PK composta (com produto\_id, loja\_id)], [não], [\(semana\_ciclo \>= 0) AND (semana\_ciclo \<= 11)], [coluna semanal 0--11 de price\_discount\_series.csv \[importar\_origem.py\]],
    [`semana_inicio`], [date], [], [não], [], [`release_date` de sales.csv + 7 × semana\_ciclo \[importar\_origem.py\]],
    [`desconto`], [double precision], [], [sim], [], [valor da coluna semanal; fração de 0 a 1, NaN → NULL \[importar\_origem.py; comentário da tabela\]],
  )]

===== `origem.importacao`
Registo da importação: que ficheiro (e com que SHA-256) deu origem aos dados. Não é uma tabela de negócio
Linhas à data de referência 2020-02-24: 4

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`ficheiro`], [character varying(40)], [PK], [não], [], [nome do CSV importado \[importar\_origem.py\]],
    [`sha256`], [character(64)], [], [não], [], [SHA-256 do ficheiro \[importar\_origem.py\]],
    [`bytes`], [bigint], [], [não], [], [tamanho do ficheiro em bytes \[importar\_origem.py\]],
    [`linhas_csv`], [integer], [], [não], [], [número de linhas de dados lidas do CSV \[importar\_origem.py\]],
    [`tabelas_destino`], [text], [], [não], [], [tabelas da origem povoadas a partir do ficheiro \[importar\_origem.py\]],
    [`importado_em`], [timestamp with time zone], [], [não], [], [data e hora do registo (valor por omissão `now()`) \[DDL\]],
  )]

===== `origem.lancamento_produto_loja`
Pares produto x loja do relatório de vendas (sales.csv). SUBCONJUNTO SELECIONADO (\~28% dos pares abastecidos), não o histórico completo
Linhas à data de referência 2020-02-24: 106 850

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK composta (com loja\_id); FK → origem.produto], [não], [], [#strong[chave natural] `external_code` de sales.csv \[importar\_origem.py\]],
    [`loja_id`], [integer], [PK composta (com produto\_id); FK → origem.loja], [não], [], [#strong[chave natural] `retail` de sales.csv \[importar\_origem.py\]],
    [`data_lancamento`], [date], [], [não], [], [release\_date de sales.csv (só existe para o subconjunto; não usar como variável de modelos --- decisão C1) \[comentário SQL\]],
    [`preco_normalizado`], [double precision], [], [sim], [], [price de price\_discount\_series.csv (normalizado pelo fornecedor do dataset; não está em euros) \[comentário SQL\]],
    [`total_reposto_reportado`], [integer], [], [não], [], [Coluna restock de sales.csv (= soma das reposições do par em restocks.csv) \[comentário SQL\]],
    [`indice_origem`], [integer], [único], [não], [], [Coluna de índice sem nome de sales.csv (rastreabilidade) \[comentário SQL\]],
  )]

===== `origem.loja`
Lojas: união dos identificadores retail de sales, customer\_data, price\_discount\_series e restocks
Linhas à data de referência 2020-02-24: 129

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`loja_id`], [integer], [PK], [não], [], [#strong[chave natural]: `retail`, união dos identificadores de loja dos 4 CSV internos \[importar\_origem.py\]],
  )]

===== `origem.produto`
Produtos (external\_code). Atributos vêm de sales.csv; produtos que só aparecem noutros ficheiros ficam com atributos\_conhecidos = false
Linhas à data de referência 2020-02-24: 5 577

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK], [não], [], [#strong[chave natural]: `external_code` \[importar\_origem.py\]],
    [`estacao`], [character varying(4)], [], [sim], [], [`season` de sales.csv \[importar\_origem.py\]],
    [`categoria`], [character varying(40)], [], [sim], [], [`category` de sales.csv \[importar\_origem.py\]],
    [`cor`], [character varying(20)], [], [sim], [], [`color` de sales.csv \[importar\_origem.py\]],
    [`tecido`], [character varying(40)], [], [sim], [], [`fabric` de sales.csv \[importar\_origem.py\]],
    [`caminho_imagem`], [character varying(100)], [], [sim], [], [image\_path de sales.csv, guardado só como metadado (decisão D9: imagens não são usadas) \[comentário SQL\]],
    [`atributos_conhecidos`], [boolean], [], [não], [], [verdadeiro se o produto está em sales.csv (com atributos); falso se só aparece noutros ficheiros \[importar\_origem.py\]],
  )]

===== `origem.reposicao`
Reposições semanais de todos os pares abastecidos (restocks.csv). Chave duplicada e datas de 2021-2022 preservadas
Linhas à data de referência 2020-02-24: 949 766

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`reposicao_id`], [bigint], [PK], [não], [], [Número da linha de dados no CSV (a fonte tem uma chave produto/loja/ano/semana duplicada) \[comentário SQL\]],
    [`produto_id`], [integer], [FK → origem.produto], [não], [], [#strong[chave natural] `external_code` \[importar\_origem.py\]],
    [`loja_id`], [integer], [FK → origem.loja], [não], [], [#strong[chave natural] `retail` \[importar\_origem.py\]],
    [`ano_iso`], [smallint], [], [não], [], [`year` de restocks.csv \[importar\_origem.py\]],
    [`semana_iso`], [smallint], [], [não], [\(semana\_iso \>= 1) AND (semana\_iso \<= 53)], [`week` de restocks.csv \[importar\_origem.py\]],
    [`semana_inicio`], [date], [], [não], [], [Segunda-feira da semana ISO (ano\_iso, semana\_iso) \[comentário SQL\]],
    [`quantidade`], [integer], [], [não], [], [`qty` de restocks.csv \[importar\_origem.py\]],
  )]

===== `origem.venda_semanal_relatorio`
sales.csv em formato longo: colunas 0..11 -\> uma linha por semana do ciclo. Unidades negativas preservadas
Linhas à data de referência 2020-02-24: 1 282 200

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK composta (com loja\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `external_code` \[importar\_origem.py\]],
    [`loja_id`], [integer], [PK composta (com produto\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `retail` \[importar\_origem.py\]],
    [`semana_ciclo`], [smallint], [PK composta (com produto\_id, loja\_id)], [não], [\(semana\_ciclo \>= 0) AND (semana\_ciclo \<= 11)], [coluna semanal 0--11 de sales.csv \[importar\_origem.py\]],
    [`semana_inicio`], [date], [], [não], [], [data\_lancamento + 7 x semana\_ciclo (segunda-feira) \[comentário SQL\]],
    [`unidades`], [integer], [], [não], [], [valor da coluna semanal; negativos preservados \[importar\_origem.py; comentário da tabela\]],
  )]

=== A.2 Data warehouse (`visuelle_dw`, esquema `dw`)
<sec-a-2>
==== Tabelas
===== `dw.dim_atributo`
Valores de categoria, cor e tecido; também é a tabela de lookup atributo -\> termo de pesquisa (PL04)
Linhas à data de referência 2020-02-24: 98

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK], [não], [restrição sobre várias colunas: (atributo\_key \> 0) OR tipo IN (\'desconhecido\', \'nao\_aplicavel\')], [#strong[chave substituta]\; −1 desconhecido, −2 não aplicável \[DDL\]],
    [`tipo`], [character varying(15)], [único em conjunto com valor], [não], [valores: categoria, cor, tecido, desconhecido, nao\_aplicavel; restrição sobre várias colunas: (atributo\_key \> 0) OR tipo IN (\'desconhecido\', \'nao\_aplicavel\')], [categoria, cor ou tecido (ou membro especial) \[DDL; transform\_dimensoes.py\]],
    [`valor`], [character varying(40)], [único em conjunto com tipo], [não], [], [valor do atributo na origem (categoria, cor ou tecido) \[transform\_dimensoes.py\]],
    [`termo_pesquisa`], [character varying(40)], [], [sim], [], [termo do Google Trends; igual ao próprio valor \[transform\_dimensoes.py\]],
    [`termo_ambiguo`], [boolean], [], [não], [], [Curadoria manual a priori (termo que em inglês se pesquisa por outros motivos); não depende dos dados \[comentário SQL\]],
    [`tem_serie_gt`], [boolean], [], [sim], [], [Preenchido pela etapa google\_trends: o termo tem pelo menos um valor válido nas semanas já carregadas \[comentário SQL\]],
    [`qualidade_gt`], [character varying(10)], [], [sim], [valores: valida, esparsa, em\_falta], [SÓ DESCRITIVO: valida / esparsa (\> 50% de zeros) / em\_falta (sem valores), calculada sobre as semanas já carregadas (à data de referência da última carga). Os modelos têm de avaliar a qualidade à data da previsão \[comentário SQL\]],
  )]

===== `dw.dim_data`
Calendário diário 2015-01-01 a 2022-12-31; os factos semanais usam a segunda-feira (inicio\_semana\_key)
Linhas à data de referência 2020-02-24: 2 922

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`data_key`], [integer], [PK], [não], [restrição sobre várias colunas: data\_key = ((((EXTRACT(year FROM data) \* 10000) + (EXTRACT(month FROM data) \* 100)) + EXTRACT(day FROM data)))], [AAAAMMDD \[comentário no DDL\]],
    [`data`], [date], [único], [não], [restrição sobre várias colunas: data\_key = ((((EXTRACT(year FROM data) \* 10000) + (EXTRACT(month FROM data) \* 100)) + EXTRACT(day FROM data)))], [dia do calendário \[DDL\]],
    [`dia_semana_iso`], [smallint], [], [não], [\(dia\_semana\_iso \>= 1) AND (dia\_semana\_iso \<= 7)], [dia da semana ISO, 1 = segunda a 7 = domingo \[transform\_dimensoes.py\]],
    [`nome_dia`], [character varying(15)], [], [não], [], [nome do dia da semana \[transform\_dimensoes.py\]],
    [`fim_de_semana`], [boolean], [], [não], [], [sábado ou domingo \[transform\_dimensoes.py\]],
    [`semana_iso`], [smallint], [], [não], [\(semana\_iso \>= 1) AND (semana\_iso \<= 53)], [semana ISO \[transform\_dimensoes.py\]],
    [`ano_iso`], [smallint], [], [não], [], [ano ISO da semana \[transform\_dimensoes.py\]],
    [`inicio_semana`], [date], [], [não], [EXTRACT(isodow FROM inicio\_semana) = 1], [segunda-feira da semana ISO \[comentário no DDL\]],
    [`inicio_semana_key`], [integer], [], [não], [], [`data_key` da segunda-feira da semana \[transform\_dimensoes.py\]],
    [`dia_mes`], [smallint], [], [não], [], [dia do mês \[transform\_dimensoes.py\]],
    [`mes`], [smallint], [], [não], [\(mes \>= 1) AND (mes \<= 12)], [mês (1--12) \[transform\_dimensoes.py\]],
    [`nome_mes`], [character varying(12)], [], [não], [], [nome do mês \[transform\_dimensoes.py\]],
    [`trimestre`], [smallint], [], [não], [\(trimestre \>= 1) AND (trimestre \<= 4)], [trimestre (1--4) \[transform\_dimensoes.py\]],
    [`ano`], [smallint], [], [não], [], [ano civil \[transform\_dimensoes.py\]],
    [`dia_ano`], [smallint], [], [não], [], [dia do ano \[transform\_dimensoes.py\]],
    [`feriado_nacional`], [boolean], [], [não], [], [feriado nacional italiano (datas fixas, Páscoa e segunda-feira de Páscoa) \[transform\_dimensoes.py\]],
    [`nome_feriado`], [character varying(40)], [], [sim], [], [nome do feriado, em italiano \[transform\_dimensoes.py\]],
    [`periodo_saldos`], [character varying(10)], [], [não], [valores: nenhum, inverno, verao], [Calendário aproximado dos saldos em Itália (conhecido antecipadamente): inverno 5/jan--28/fev; verão 1.º sábado de julho--31/ago \[comentário SQL\]],
    [`periodo_extraordinario`], [character varying(40)], [], [sim], [], [SÓ DESCRITIVO/FILTRAGEM (anotação ex-post, ex.: confinamento COVID-19). Nunca usar como variável preditiva \[comentário SQL\]],
  )]

===== `dw.dim_loja`
Lojas. As fontes não trazem atributos de loja (região, tipo); a cobertura por fonte é calculada a partir dos factos quando necessária
Linhas à data de referência 2020-02-24: 129

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`loja_key`], [integer], [PK], [não], [], [#strong[chave substituta] (gerada no DW) \[DDL\]],
    [`loja_id`], [integer], [único], [não], [], [#strong[chave natural] da loja (`retail` na origem), única; a chave substituta é `loja_key` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`atualizado_em`], [timestamp with time zone], [], [não], [], [data e hora da última escrita da linha (técnico) \[DDL\]],
  )]

===== `dw.dim_modelo`
Catálogo de modelos. O nível distingue previsões por produto (resto do ciclo de vida) de previsões por categoria/cor/tecido (intensidade semanal) --- decisão C3
Linhas à data de referência 2020-02-24: 26

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`modelo_key`], [integer], [PK], [não], [], [#strong[chave substituta] \[DDL\]],
    [`codigo`], [character varying(30)], [único em conjunto com nivel, versao], [não], [], [código do modelo (ex.: P\_M2\_TALOES, A\_MOMENTUM) \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`nivel`], [character varying(10)], [único em conjunto com codigo, versao], [não], [valores: produto, categoria, cor, tecido], [produto, categoria, cor ou tecido (C3) \[DDL\]],
    [`versao`], [smallint], [único em conjunto com codigo, nivel], [não], [], [versão da configuração do modelo (RM6) \[DDL; #ref(<cap-4>, supplement: [Cap.])\]],
    [`nome`], [character varying(80)], [], [não], [], [nome legível (ex.: \"M2 --- lançamento + talões dos primeiros 14 dias\") \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`familia`], [character varying(20)], [], [não], [valores: ingenuo, ets, regressao, gradient\_boosting], [ingénuo, ETS, regressão ou #emph[gradient boosting] \[DDL\]],
    [`alvo`], [text], [], [não], [], [o que o modelo prevê (ex.: unidades fidelizadas entre D+14 e D+84) \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`variaveis`], [text], [], [não], [], [variáveis usadas pelo modelo \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`usa_gt`], [boolean], [], [não], [], [o modelo usa o Google Trends \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`usa_taloes`], [boolean], [], [não], [], [o modelo usa talões recentes \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`descricao`], [text], [], [sim], [], [descrição textual (pode estar vazia) \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
  )]

===== `dw.dim_produto`
Produtos (SCD tipo 1: atributos estáticos). Sem preço nem agregados de vendas (regra anti-fuga)
Linhas à data de referência 2020-02-24: 5 579

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_key`], [integer], [PK], [não], [restrição sobre várias colunas: (produto\_key \> 0) OR (produto\_id \< 0)], [#strong[chave substituta] (gerada no DW); −1 desconhecido, −2 não aplicável \[DDL\]],
    [`produto_id`], [integer], [único], [não], [restrição sobre várias colunas: (produto\_key \> 0) OR (produto\_id \< 0)], [#strong[chave natural] do produto (`external_code` na origem), única; a chave substituta é `produto_key` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`estacao`], [character varying(4)], [], [sim], [], [estação da origem \[transform\_dimensoes.py\]],
    [`tipo_estacao`], [character varying(2)], [], [sim], [valores: SS, AW], [2 primeiros caracteres da estação: SS ou AW \[transform\_dimensoes.py\]],
    [`ano_estacao`], [smallint], [], [sim], [], [ano da estação: \"20\" + 3.º e 4.º caracteres \[transform\_dimensoes.py\]],
    [`categoria_key`], [integer], [FK → dw.dim\_atributo], [não], [], [categoria do produto (papel de `dim_atributo`) \[DDL; transform\_dimensoes.py\]],
    [`cor_key`], [integer], [FK → dw.dim\_atributo], [não], [], [cor do produto (papel de `dim_atributo`) \[DDL; transform\_dimensoes.py\]],
    [`tecido_key`], [integer], [FK → dw.dim\_atributo], [não], [], [tecido do produto (papel de `dim_atributo`) \[DDL; transform\_dimensoes.py\]],
    [`atributos_conhecidos`], [boolean], [], [não], [], [como em `origem.produto` \[#ref(<cap-6>, supplement: [Cap.]), #ref(<tab-6-8>)\]],
    [`data_lancamento_ref`], [date], [], [sim], [restrição sobre várias colunas: (data\_lancamento\_ref IS NULL) = (origem\_data\_lancamento IS NULL)], [Aproximação a validar (C2): 1.ª reposição + 7 dias; sem reposições, data da 1.ª compra. NULL se o primeiro evento ainda não tinha ocorrido na data de referência da carga \[comentário SQL\]],
    [`origem_data_lancamento`], [character varying(20)], [], [sim], [restrição sobre várias colunas: (data\_lancamento\_ref IS NULL) = (origem\_data\_lancamento IS NULL); valores: reposicao, primeira\_compra], [evento que deu `data_lancamento_ref`: `reposicao` ou `primeira_compra` \[DDL; comentário de data\_lancamento\_ref\]],
    [`atualizado_em`], [timestamp with time zone], [], [não], [], [data e hora da última escrita da linha (técnico) \[DDL\]],
  )]

===== `dw.fact_compra`
Linhas de talão de clientes fidelizados (grão: 1 linha de talão). NÃO é o total de vendas e nunca se soma a fact\_relatorio\_vendas
Linhas à data de referência 2020-02-24: 3 150 684

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`linha_id`], [bigint], [PK], [não], [], [Dimensão degenerada: nº da linha em customer\_data.csv (origem.compra\_cliente.linha\_id) \[comentário SQL\]],
    [`data_key`], [integer], [FK → dw.dim\_data], [não], [], [data do talão (AAAAMMDD) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`produto_key`], [integer], [FK → dw.dim\_produto], [não], [], [#strong[chave substituta] de `dim_produto`, obtida por junção pela chave natural `produto_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`loja_key`], [integer], [FK → dw.dim\_loja], [não], [], [#strong[chave substituta] de `dim_loja`, obtida por junção pela chave natural `loja_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`cliente_id`], [integer], [], [não], [], [identificador de cliente #strong[pseudonimizado] (dimensão degenerada; 0 = desconhecido). O comentário SQL original diz «anonimizado» (ver nota no início) \[comentário SQL; #ref(<cap-2>, supplement: [Cap.])\]],
    [`data_hora`], [timestamp without time zone], [], [não], [], [data e hora do talão, sem alteração \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`unidades_fidelizadas`], [integer], [], [não], [], [Quantidade comprada na linha de talão (cliente fidelizado) \[comentário SQL\]],
    [`cliente_anomalo`], [boolean], [], [não], [], [Q05: cliente com volume incompatível com uma pessoa; excluir das métricas \[comentário SQL\]],
    [`cliente_desconhecido`], [boolean], [], [não], [], [Cliente 0 (identificador desconhecido) \[comentário SQL\]],
    [`fora_periodo`], [boolean], [], [não], [], [Q06: data\_hora a partir de 2020-02-24 (fora do período de análise; excluir dos modelos) \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]

===== `dw.fact_interesse_pesquisa`
Interesse de pesquisa no Google Trends (grão: atributo x semana; data\_key = segunda-feira de início da semana). Índice RELATIVO 0--100 normalizado por série: não é comparável entre termos nem é uma medida de procura. Hipótese testada na análise exploratória sem valor preditivo demonstrado
Linhas à data de referência 2020-02-24: 21 120

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK composta (com data\_key); FK → dw.dim\_atributo], [não], [atributo\_key \> 0], [#strong[chave substituta] de `dim_atributo`, obtida por junção pelo termo de pesquisa (coluna do ficheiro) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`data_key`], [integer], [PK composta (com atributo\_key); FK → dw.dim\_data], [não], [], [origem coluna `date`\; segunda-feira de início da semana; a extração recusa datas que não sejam segundas-feiras e semanas repetidas (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`indice_interesse`], [double precision], [], [sim], [restrição sobre várias colunas: valor\_em\_falta = (indice\_interesse IS NULL); (indice\_interesse IS NULL) OR ((indice\_interesse \>= 0) AND (indice\_interesse \<= 100))], [Índice 0--100 (0 = interesse residual, um valor real). NULL = dado indisponível (Q09), nunca confundir com 0 \[comentário SQL\]],
    [`valor_em_falta`], [boolean], [], [não], [restrição sobre várias colunas: valor\_em\_falta = (indice\_interesse IS NULL)], [Q09: valor -1 (série indisponível), vazio ou fora de \[0, 100\] no CSV \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]

===== `dw.fact_previsao`
Previsões e alertas (grão: modelo x entidade x origem x período-alvo). Nível produto (Fase 5): unidades fidelizadas entre D+14 e D+84, previstas em D+14; nível categoria/cor/tecido (Fase 6). As métricas são sempre calculadas por nível (C3)
Linhas à data de referência 2020-02-24: 56 881

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`modelo_key`], [integer], [PK composta (com produto\_key, atributo\_key, data\_origem\_key, data\_alvo\_inicio\_key); FK → dw.dim\_modelo], [não], [], [modelo (`dim_modelo`) \[DDL\]],
    [`produto_key`], [integer], [PK composta (com modelo\_key, atributo\_key, data\_origem\_key, data\_alvo\_inicio\_key); FK → dw.dim\_produto], [não], [restrição sobre várias colunas: (produto\_key = -2) \<\> (atributo\_key = -2)], [produto previsto; −2 nas previsões por atributo \[DDL\]],
    [`atributo_key`], [integer], [PK composta (com modelo\_key, produto\_key, data\_origem\_key, data\_alvo\_inicio\_key); FK → dw.dim\_atributo], [não], [restrição sobre várias colunas: (produto\_key = -2) \<\> (atributo\_key = -2)], [atributo previsto; −2 nas previsões por produto \[DDL\]],
    [`data_origem_key`], [integer], [PK composta (com modelo\_key, produto\_key, atributo\_key, data\_alvo\_inicio\_key); FK → dw.dim\_data], [não], [restrição sobre várias colunas: data\_corte\_treino\_key \<= data\_origem\_key; restrição sobre várias colunas: data\_alvo\_inicio\_key \>= data\_origem\_key], [Data em que a previsão é feita (produto: lançamento + 14 dias); só se usa informação anterior \[comentário SQL\]],
    [`data_corte_treino_key`], [integer], [FK → dw.dim\_data], [não], [restrição sobre várias colunas: data\_corte\_treino\_key \<= data\_origem\_key], [Corte da origem móvel: o modelo foi treinado só com exemplos cujo alvo terminou antes desta data \[comentário SQL\]],
    [`data_alvo_inicio_key`], [integer], [PK composta (com modelo\_key, produto\_key, atributo\_key, data\_origem\_key); FK → dw.dim\_data], [não], [restrição sobre várias colunas: data\_alvo\_inicio\_key \>= data\_origem\_key; restrição sobre várias colunas: data\_alvo\_fim\_key \>= data\_alvo\_inicio\_key], [primeiro dia do período-alvo \[DDL; #ref(<cap-7>, supplement: [Cap.])\]],
    [`data_alvo_fim_key`], [integer], [FK → dw.dim\_data], [não], [restrição sobre várias colunas: data\_alvo\_fim\_key \>= data\_alvo\_inicio\_key], [Último dia do período-alvo (inclusive) \[comentário SQL\]],
    [`horizonte_semanas`], [smallint], [], [não], [horizonte\_semanas \> 0], [horizonte em semanas: 1, 4 ou 8 (atributo); 10 (produto, D+14 a D+84) \[DDL; conteúdo do facto\]],
    [`medida`], [character varying(30)], [], [não], [valores: unidades\_fidelizadas, log\_intensidade], [`unidades_fidelizadas` (produto) ou `log_intensidade` (atributo) \[DDL; #ref(<cap-7>, supplement: [Cap.])\]],
    [`valor_previsto`], [double precision], [], [não], [], [valor previsto, na medida indicada \[DDL\]],
    [`valor_real`], [double precision], [], [sim], [], [Valor observado; NULL enquanto o período-alvo não terminou (ou se cai depois de 2020-02-23, fora do período de análise) \[comentário SQL\]],
    [`percentil_previsto`], [double precision], [], [sim], [\(percentil\_previsto \>= 0) AND (percentil\_previsto \<= 1)], [Posição da previsão na distribuição das previsões do conjunto de treino (conhecida na origem) \[comentário SQL\]],
    [`classe_alerta`], [character varying(20)], [], [sim], [valores: aceleracao\_forte, sem\_alerta], [aceleracao\_forte = previsão acima do percentil 90 das previsões do treino \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]

===== `dw.fact_relatorio_vendas`
Relatório de vendas das 12 semanas após o lançamento (grão: produto x loja x semana do ciclo). SUBCONJUNTO SELECIONADO (sales.csv): depende do resultado, não usar a pertença como variável (C1). Nunca se soma a fact\_compra
Linhas à data de referência 2020-02-24: 1 280 416

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_key`], [integer], [PK composta (com loja\_key, semana\_ciclo); FK → dw.dim\_produto], [não], [], [#strong[chave substituta] de `dim_produto`, obtida por junção pela chave natural `produto_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`loja_key`], [integer], [PK composta (com produto\_key, semana\_ciclo); FK → dw.dim\_loja], [não], [], [#strong[chave substituta] de `dim_loja`, obtida por junção pela chave natural `loja_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`semana_ciclo`], [smallint], [PK composta (com produto\_key, loja\_key)], [não], [\(semana\_ciclo \>= 0) AND (semana\_ciclo \<= 11)], [origem `semana_ciclo`\; sem alteração (0 a 11) (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`data_key`], [integer], [FK → dw.dim\_data], [não], [], [Segunda-feira de início da semana do ciclo \[comentário SQL\]],
    [`unidades_reportadas`], [integer], [], [não], [restrição sobre várias colunas: unidades\_reportadas\_validas = GREATEST(unidades\_reportadas, 0); restrição sobre várias colunas: unidades\_negativas = (unidades\_reportadas \< 0)], [Unidades líquidas reportadas (podem ser negativas --- Q01) \[comentário SQL\]],
    [`unidades_reportadas_validas`], [integer], [], [não], [unidades\_reportadas\_validas \>= 0; restrição sobre várias colunas: unidades\_reportadas\_validas = GREATEST(unidades\_reportadas, 0)], [max(0, unidades\_reportadas) \[comentário SQL\]],
    [`unidades_negativas`], [boolean], [], [não], [restrição sobre várias colunas: unidades\_negativas = (unidades\_reportadas \< 0)], [Q01: unidades líquidas negativas na origem \[comentário SQL\]],
    [`desconto`], [double precision], [], [sim], [restrição sobre várias colunas: desconto\_em\_falta = (desconto IS NULL); (desconto IS NULL) OR ((desconto \>= 0) AND (desconto \< 1))], [Fração de desconto \[0, 1); só existe para este subconjunto --- nunca usar como variável de modelo (C1) \[comentário SQL\]],
    [`desconto_em_falta`], [boolean], [], [não], [restrição sobre várias colunas: desconto\_em\_falta = (desconto IS NULL)], [Q02: desconto em falta (ou fora de \[0, 1)) na origem \[comentário SQL\]],
    [`preco_normalizado`], [double precision], [], [sim], [], [SÓ DESCRITIVO: preço normalizado do par; nunca usar como variável de modelo (C1) \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]

===== `dw.fact_reposicao`
Reposições (grão: produto x loja x semana ISO; data\_key = segunda-feira da semana)
Linhas à data de referência 2020-02-24: 939 678

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_key`], [integer], [PK composta (com loja\_key, data\_key); FK → dw.dim\_produto], [não], [], [#strong[chave substituta] de `dim_produto`, obtida por junção pela chave natural `produto_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`loja_key`], [integer], [PK composta (com produto\_key, data\_key); FK → dw.dim\_loja], [não], [], [#strong[chave substituta] de `dim_loja`, obtida por junção pela chave natural `loja_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`data_key`], [integer], [PK composta (com produto\_key, loja\_key); FK → dw.dim\_data], [não], [], [origem `ano_iso`, `semana_iso`, `semana_inicio`\; segunda-feira da semana ISO; a transformação verifica que `semana_inicio` coincide com (`ano_iso`, `semana_iso`) e falha se não coincidir (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`unidades_repostas`], [integer], [], [não], [], [Soma das quantidades repostas na semana (Q04: chave duplicada somada) \[comentário SQL\]],
    [`n_linhas_origem`], [smallint], [], [não], [n\_linhas\_origem \>= 1; restrição sobre várias colunas: chave\_duplicada = (n\_linhas\_origem \> 1)], [origem `reposicao_id`\; número de linhas de origem agregadas (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`chave_duplicada`], [boolean], [], [não], [restrição sobre várias colunas: chave\_duplicada = (n\_linhas\_origem \> 1)], [Q04: a origem tinha mais de uma linha para esta chave \[comentário SQL\]],
    [`fora_periodo`], [boolean], [], [não], [], [Q06: semana a começar a partir de 2020-02-24 \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]

===== `dw.fact_tendencia_atributo`
Indicadores semanais por categoria/cor/tecido (grão: atributo x semana; data\_key = segunda-feira). Calculados SÓ com talões de clientes fidelizados (sem clientes anómalos) e pares ativos. Cada linha usa apenas informação disponível no fim da sua semana (anti-fuga, C1)
Linhas à data de referência 2020-02-24: 13 685

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK composta (com data\_key); FK → dw.dim\_atributo], [não], [atributo\_key \> 0], [atributo (`dim_atributo`) \[DDL\]],
    [`data_key`], [integer], [PK composta (com atributo\_key); FK → dw.dim\_data], [não], [], [segunda-feira da semana \[DDL; conteúdo do facto\]],
    [`pares_ativos`], [integer], [], [não], [pares\_ativos \>= 0], [Pares produto x loja ativos na semana (12 semanas a partir da segunda-feira seguinte à 1.ª reposição --- C2) \[comentário SQL\]],
    [`unidades_fidelizadas_ativas`], [integer], [], [não], [unidades\_fidelizadas\_ativas \>= 0], [Unidades dos talões nos pares ativos (numerador da intensidade) \[comentário SQL\]],
    [`cobertura_suficiente`], [boolean], [], [não], [restrição sobre várias colunas: cobertura\_suficiente = (intensidade IS NOT NULL)], [Pelo menos 30 pares ativos; sem cobertura os indicadores ficam NULL \[comentário SQL\]],
    [`intensidade`], [double precision], [], [sim], [restrição sobre várias colunas: cobertura\_suficiente = (intensidade IS NOT NULL)], [Unidades fidelizadas por par ativo (mede a procura sem o efeito do sortido) \[comentário SQL\]],
    [`crescimento_homologo`], [double precision], [], [sim], [], [Crescimento face à mesma semana do ano anterior: log((i\_t + 0,05) / (i\_t-52 + 0,05)) \[comentário SQL\]],
    [`momentum_14d`], [double precision], [], [sim], [], [Talões dos últimos 14 dias por par ativo face aos mesmos 14 dias do ano anterior (diferença de logaritmos) \[comentário SQL\]],
    [`aceleracao_7d`], [double precision], [], [sim], [], [Momentum a 7 dias menos o momentum a 7 dias da semana anterior \[comentário SQL\]],
    [`residuo_sazonal`], [double precision], [], [sim], [], [Igual a crescimento\_homologo: resíduo face ao sazonal ingénuo (mesma semana do ano anterior) \[comentário SQL\]],
    [`zscore_anomalia`], [double precision], [], [sim], [restrição sobre várias colunas: (alerta IS NULL) OR (zscore\_anomalia IS NOT NULL)], [Z-score robusto do resíduo: (r\_t - mediana) / (1,4826 x MAD) das 52 semanas ANTERIORES (mínimo 26) \[comentário SQL\]],
    [`alerta`], [character varying(14)], [], [sim], [valores: normal, subida\_anomala, queda\_anomala; restrição sobre várias colunas: (alerta IS NULL) OR (zscore\_anomalia IS NOT NULL)], [Situação extraordinária: |z| \>= 3 (subida\_anomala / queda\_anomala); NULL sem histórico suficiente \[comentário SQL\]],
    [`interesse_homologo_gt`], [double precision], [], [sim], [], [SÓ DESCRITIVO: média do índice do Google Trends nas últimas 4 semanas menos as mesmas 4 semanas do ano anterior. Sem valor preditivo demonstrado (análise exploratória); NULL depois de 2019-12-16 ou se a série não existir \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]

==== Vistas
===== `dw.vw_avaliacao_modelo` (vista)
Avaliação dos modelos por nível (C3). Produto: média dos cortes trimestrais de 2019 (WAPE, viés, Spearman, top-10%). Categoria/cor/tecido: por horizonte e período de origens (MAE e MASE na escala log; WAPE e viés na escala da intensidade); n\_cortes = nº de origens. As comparações entre modelos com amostras diferentes (ETS e variantes com Google Trends só onde aplicáveis) devem usar ml.comparacao\_atributo (emparelhada)
Linhas à data de referência 2020-02-24: 131

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`nivel`], [character varying(10)], [], [sim], [], [nível da previsão (C3) \[10\_vistas.sql\]],
    [`modelo_codigo`], [character varying(30)], [], [sim], [], [`dim_modelo.codigo` \[10\_vistas.sql\]],
    [`horizonte`], [smallint], [], [sim], [], [`fact_previsao.horizonte_semanas` \[10\_vistas.sql\]],
    [`periodo`], [character varying()], [], [sim], [], [`2019` ou `2019-12-23_a_2020-02` (atributo); `2019` (produto) \[10\_vistas.sql\]],
    [`n`], [integer], [], [sim], [], [número de previsões com valor real \[10\_vistas.sql\]],
    [`n_cortes`], [integer], [], [sim], [], [cortes (produto) ou origens distintas (atributo) \[10\_vistas.sql\]],
    [`mae`], [double precision], [], [sim], [], [MAE na escala log (só atributo) \[10\_vistas.sql\]],
    [`mase`], [double precision], [], [sim], [], [MAE ÷ média de |crescimento homólogo| das semanas anteriores à origem (só atributo) \[10\_vistas.sql\]],
    [`wape`], [double precision], [], [sim], [], [WAPE: média dos cortes (produto) ou na escala da intensidade (atributo) \[10\_vistas.sql\]],
    [`vies`], [double precision], [], [sim], [], [viés relativo, calculado como o WAPE \[10\_vistas.sql\]],
    [`spearman`], [double precision], [], [sim], [], [correlação de postos, média dos cortes (só produto) \[10\_vistas.sql\]],
    [`prec_top10`], [double precision], [], [sim], [], [precisão no top-10%, média dos cortes (só produto) \[10\_vistas.sql\]],
  )]

===== `dw.vw_comparacao_modelos` (vista)
Comparação emparelhada de cada modelo com o sazonal ingénuo (ml.comparacao\_atributo, Fase 6), com rótulos de validade. O IC 95% é por bootstrap; no período 2019-12-23 a 2020-02 tem 1--2 blocos e não tem significado
Linhas à data de referência 2020-02-24: 126

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`tipo`], [character varying(10)], [], [sim], [], [categoria, cor ou tecido \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`horizonte`], [smallint], [], [sim], [], [horizonte em semanas \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`modelo_codigo`], [character varying(30)], [], [sim], [], [código do modelo \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`modelo_nome`], [character varying(80)], [], [sim], [], [`dim_modelo.nome` \[11\_vistas\_bi.sql\]],
    [`periodo`], [character varying(25)], [], [sim], [], [período das origens \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`validade`], [text], [], [sim], [], [rótulo de validade do período (2019 não é validação independente) \[11\_vistas\_bi.sql\]],
    [`n`], [integer], [], [sim], [], [linhas avaliadas (emparelhadas com o sazonal ingénuo) \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`n_origens`], [integer], [], [sim], [], [origens distintas \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`mae`], [double precision], [], [sim], [], [MAE do modelo (escala log) \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`mae_b0_puro`], [double precision], [], [sim], [], [MAE do sazonal ingénuo nas mesmas linhas \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`ganho_vs_b0_puro`], [double precision], [], [sim], [], [1 − MAE ÷ MAE do sazonal ingénuo \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`ganho_vs_b0_const`], [double precision], [], [sim], [], [1 − MAE ÷ MAE do sazonal ingénuo com constante \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`ic95_inf`], [double precision], [], [sim], [], [percentil 2,5 do ganho em 400 réplicas #emph[bootstrap] por blocos de 4 semanas; vazio com um só bloco \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`ic95_sup`], [double precision], [], [sim], [], [percentil 97,5, idem \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`melhor_que_b0_com_ic`], [boolean], [], [sim], [], [limite inferior do IC \> 0 \[11\_vistas\_bi.sql\]],
    [`pior_que_b0_com_ic`], [boolean], [], [sim], [], [limite superior do IC \< 0 \[11\_vistas\_bi.sql\]],
    [`mase`], [double precision], [], [sim], [], [média de erro ÷ escala do sazonal ingénuo \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`wape`], [double precision], [], [sim], [], [WAPE na escala da intensidade \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`vies`], [double precision], [], [sim], [], [viés relativo na escala da intensidade \[`ml.comparacao_atributo`\; avaliacao.py\]],
    [`usa_gt`], [boolean], [], [sim], [], [`dim_modelo.usa_gt` \[11\_vistas\_bi.sql\]],
  )]

===== `dw.vw_qualidade_cargas` (vista)
Última execução de cada processo/etapa (ETL e análise), com contagens de execuções e falhas. Sem parâmetros nem mensagens de erro
Linhas à data de referência 2020-02-24: 9

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`processo`], [character varying(40)], [], [sim], [], [`ctl.execucao.processo` (ETL ou análise) \[11\_vistas\_bi.sql\]],
    [`etapa`], [character varying(40)], [], [sim], [], [etapa da execução \[11\_vistas\_bi.sql\]],
    [`modo`], [character varying(20)], [], [sim], [], [modo da última execução \[11\_vistas\_bi.sql\]],
    [`estado_ultima_execucao`], [character varying(12)], [], [sim], [], [estado da última execução \[11\_vistas\_bi.sql\]],
    [`data_referencia`], [date], [], [sim], [], [igual a `ctl.execucao.data_referencia` \[definição da vista\]],
    [`inicio`], [timestamp with time zone], [], [sim], [], [início da última execução \[11\_vistas\_bi.sql\]],
    [`fim`], [timestamp with time zone], [], [sim], [], [fim da última execução \[11\_vistas\_bi.sql\]],
    [`duracao_s`], [numeric], [], [sim], [], [fim − início, em segundos \[11\_vistas\_bi.sql\]],
    [`linhas_lidas`], [bigint], [], [sim], [], [linhas lidas na última execução \[11\_vistas\_bi.sql\]],
    [`linhas_carregadas`], [bigint], [], [sim], [], [linhas carregadas na última execução \[11\_vistas\_bi.sql\]],
    [`linhas_quarentena`], [bigint], [], [sim], [], [linhas em quarentena na última execução \[11\_vistas\_bi.sql\]],
    [`execucoes`], [bigint], [], [sim], [], [número total de execuções do processo e etapa \[11\_vistas\_bi.sql\]],
    [`falhas`], [bigint], [], [sim], [], [número de execuções com estado `falha` \[11\_vistas\_bi.sql\]],
  )]

===== `dw.vw_qualidade_quarentena` (vista)
Quarentena agregada por regra, fonte e destino (um problema = regra x fonte x chave de origem). Sem os registos originais nem as chaves (ficam em ctl, sem acesso para o Metabase)
Linhas à data de referência 2020-02-24: 8

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`regra`], [character varying(6)], [], [sim], [], [código da regra (Q01--Q10) \[11\_vistas\_bi.sql\]],
    [`descricao`], [text], [], [sim], [], [`ctl.regra_qualidade.descricao` \[11\_vistas\_bi.sql\]],
    [`acao`], [character varying(10)], [], [sim], [], [`ctl.regra_qualidade.acao` \[11\_vistas\_bi.sql\]],
    [`fonte`], [character varying(60)], [], [sim], [], [fonte do problema \[11\_vistas\_bi.sql\]],
    [`tabela_destino`], [character varying(60)], [], [sim], [], [tabela de destino \[11\_vistas\_bi.sql\]],
    [`problemas`], [bigint], [], [sim], [], [número de problemas (regra × fonte × chave de origem) \[11\_vistas\_bi.sql\]],
    [`por_resolver`], [bigint], [], [sim], [], [problemas não marcados como resolvidos \[11\_vistas\_bi.sql\]],
    [`primeira_detecao`], [timestamp with time zone], [], [sim], [], [primeira deteção \[11\_vistas\_bi.sql\]],
    [`ultima_detecao`], [timestamp with time zone], [], [sim], [], [última deteção \[11\_vistas\_bi.sql\]],
  )]

===== `dw.vw_qualidade_watermark` (vista)
Até onde cada fonte e cada etapa de análise foi carregada (data de referência; nunca recua)
Linhas à data de referência 2020-02-24: 8

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`fonte`], [character varying(60)], [], [sim], [], [fonte ou etapa (`ctl.watermark.fonte`) \[11\_vistas\_bi.sql\]],
    [`ultima_data_negocio`], [timestamp without time zone], [], [sim], [], [igual a `ctl.watermark.ultima_data_negocio` \[definição da vista\]],
    [`data_referencia`], [date], [], [sim], [], [igual a `ctl.watermark.data_referencia` \[definição da vista\]],
    [`atualizado_em`], [timestamp with time zone], [], [sim], [], [última atualização do watermark (técnico) \[11\_vistas\_bi.sql\]],
  )]

===== `dw.vw_relatorio_semanal_atributo` (vista)
Unidades do RELATÓRIO de vendas (fact\_relatorio\_vendas, negativos a 0) por atributo e semana; pares\_reportados = linhas par produto x loja x semana. Cobre só os pares selecionados para o relatório (12 semanas após o lançamento). Nunca somar com vw\_taloes\_semanais\_atributo
Linhas à data de referência 2020-02-24: 11 311

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`tipo`], [character varying(15)], [], [sim], [], [categoria, cor ou tecido \[11\_vistas\_bi.sql\]],
    [`atributo`], [character varying(40)], [], [sim], [], [`dim_atributo.valor` \[11\_vistas\_bi.sql\]],
    [`atributo_key`], [integer], [], [sim], [], [`dim_atributo.atributo_key` (sem membros especiais) \[11\_vistas\_bi.sql\]],
    [`semana`], [date], [], [sim], [], [`dim_data.inicio_semana` (segunda-feira) \[11\_vistas\_bi.sql\]],
    [`unidades_reportadas_validas`], [bigint], [], [sim], [], [igual a `dw.fact_relatorio_vendas.unidades_reportadas_validas` \[definição da vista\]],
    [`pares_reportados`], [bigint], [], [sim], [], [linhas par produto × loja × semana \[11\_vistas\_bi.sql\]],
  )]

===== `dw.vw_taloes_semanais_atributo` (vista)
Unidades dos TALÕES de clientes fidelizados (fact\_compra, sem clientes anómalos nem linhas fora do período) por atributo e semana (segunda-feira). Não é o total de vendas da empresa. Nunca somar com vw\_relatorio\_semanal\_atributo
Linhas à data de referência 2020-02-24: 12 311

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`tipo`], [character varying(15)], [], [sim], [], [categoria, cor ou tecido \[11\_vistas\_bi.sql\]],
    [`atributo`], [character varying(40)], [], [sim], [], [`dim_atributo.valor` \[11\_vistas\_bi.sql\]],
    [`atributo_key`], [integer], [], [sim], [], [`dim_atributo.atributo_key` (sem membros especiais) \[11\_vistas\_bi.sql\]],
    [`semana`], [date], [], [sim], [], [`dim_data.inicio_semana` (segunda-feira) \[11\_vistas\_bi.sql\]],
    [`unidades_fidelizadas`], [bigint], [], [sim], [], [igual a `dw.fact_compra.unidades_fidelizadas` \[definição da vista\]],
  )]

=== A.3 Esquemas técnicos (nível da tabela)
<sec-a-3>
#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Tabela], [Colunas], [Linhas (ref. 2020-02-24)], [Descrição \[comentário SQL\]],),
    table.hline(),
    [`ctl.erro`], [7], [4], [Erros técnicos (ligações, exceções); erros de DADOS vão para ctl.quarentena],
    [`ctl.execucao`], [13], [135], [Uma linha por execução de uma etapa do ETL ou da análise],
    [`ctl.ficheiro_externo`], [11], [1], [Versões dos ficheiros externos lidos pelo ETL (uma linha por conteúdo distinto, identificado pelo SHA-256), com a cópia datada em data/landing. Um ficheiro igual não volta a ser copiado],
    [`ctl.quarentena`], [12], [3 618], [Registos rejeitados ou sinalizados, com o registo original em JSON para revisão],
    [`ctl.quarentena_detecao`], [4], [17 665], [Histórico das validações: uma linha por (problema, execução que o detetou). O registo original fica uma única vez em ctl.quarentena],
    [`ctl.regra_qualidade`], [5], [10], [Catálogo das regras de qualidade aplicadas pelo ETL (problemas conhecidos das fontes)],
    [`ctl.script_sql`], [4], [11], [Ficheiros database/dw/\*.sql aplicados a este DW (permite acrescentar fases sem recriar o DW)],
    [`ctl.watermark`], [5], [8], [Última data de negócio carregada por fonte (carga incremental simulada; NÃO é CDC)],
    [`ml.avaliacao_deteccao`], [9], [40], [Métricas da deteção precoce por corte da origem móvel (só produtos com alvo conhecido). Variante \"oficial\" = lançamento à 1.ª reposição + 7 dias (é a que alimenta fact\_previsao); \"lancamento\_mais\_0\" = sensibilidade C2],
    [`ml.comparacao_atributo`], [16], [126], [Comparação EMPARELHADA de cada modelo com o sazonal ingénuo nas mesmas linhas (termo x origem), com IC 95% por bootstrap em blocos de 4 semanas de origens. Regenerável (etapa previsao de main\_analise)],
    [`ml.painel_par_semana`], [5], [4 521 954], [Pares produto x loja nas semanas ativas, COM ZEROS: 12 semanas a partir da segunda-feira seguinte à 1.ª reposição (C2). Unidades = talões de clientes fidelizados (sem clientes anómalos). Só semanas já terminadas na data de referência. Base do denominador (pares ativos) dos indicadores por atributo],
    [`ml.sensibilidade_par_ativo`], [7], [9], [Sensibilidade da definição de par ativo (C2): desfasamento 0/7/14 dias x 8/12/16 semanas. Cobertura = unidades dos talões dentro das janelas / total; correlação do log da intensidade (atributo x semana) com a definição base (7 dias, 12 semanas); MAE do sazonal ingénuo a 1 semana em 2019 (categorias)],
    [`ml.variaveis_produto_d14`], [25], [5 577], [Variáveis de cada produto conhecidas em D+14 (origem = lançamento + 14 dias) e alvo (unidades fidelizadas de D+14 a D+83, todas as lojas). Sem preço, release\_date nem pertença ao relatório de vendas (C1)],
    [`raw.compra_cliente`], [7], [3 150 685], [Incremento de origem.compra\_cliente extraído em cada execução (data\_hora entre o watermark e a data de referência)],
    [`raw.desconto_semanal`], [6], [1 280 416], [Incremento de origem.desconto\_semanal (mesma janela do relatório de vendas)],
    [`raw.gtrends_interesse`], [5], [21 120], [Incremento do Google Trends extraído em cada execução: uma linha por termo x semana, valor tal como no CSV (-1 preservado). A passagem de largo (96 colunas) a longo é estrutural e não altera nenhum valor],
    [`raw.lancamento_produto_loja`], [4], [106 850], [Preço normalizado dos pares do relatório, guardado só quando o par aparece pela primeira vez (ou o preço muda). release\_date e total\_reposto\_reportado NÃO são extraídos (regra C1)],
    [`raw.loja`], [2], [258], [Versões de origem.loja: uma linha só quando a loja é nova],
    [`raw.produto`], [7], [11 154], [Versões de origem.produto: uma linha só quando o produto é novo ou mudou (caminho\_imagem não é extraído --- D9)],
    [`raw.produto_marco`], [4], [11 154], [Versões das datas do PRIMEIRO evento de cada produto à data de referência (só quando mudam). Base de data\_lancamento\_ref],
    [`raw.reposicao`], [8], [939 679], [Incremento de origem.reposicao (semanas terminadas entre o watermark e a data de referência)],
    [`raw.venda_semanal_relatorio`], [6], [1 280 416], [Incremento de origem.venda\_semanal\_relatorio (semanas terminadas)],
    [`stg.compra_cliente`], [9], [0], [área de preparação transitória de `fact_compra`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; #ref(<cap-8>, supplement: [Cap.])) \[main\_etl.py\]],
    [`stg.interesse_pesquisa`], [4], [0], [área de preparação transitória de `fact_interesse_pesquisa`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; #ref(<cap-8>, supplement: [Cap.])) \[main\_etl.py\]],
    [`stg.loja`], [1], [0], [área de preparação transitória de `dim_loja`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; #ref(<cap-8>, supplement: [Cap.])) \[main\_etl.py\]],
    [`stg.produto`], [10], [0], [área de preparação transitória de `dim_produto`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; #ref(<cap-8>, supplement: [Cap.])) \[main\_etl.py\]],
    [`stg.relatorio_vendas`], [10], [0], [área de preparação transitória de `fact_relatorio_vendas`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; #ref(<cap-8>, supplement: [Cap.])) \[main\_etl.py\]],
    [`stg.reposicao`], [7], [0], [área de preparação transitória de `fact_reposicao`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; #ref(<cap-8>, supplement: [Cap.])) \[main\_etl.py\]],
  )]

Colunas descritas ao nível da coluna neste anexo: 228; marcadas como #emph[não documentado]: 0.

] <anexo-a>
]
