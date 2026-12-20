// Gerado por docs/relatorio/anexos/gerar_anexo_a.py a partir dos catálogos das bases (ADR-0022).
// Não editar à mão: corrigir as descrições em anexos/repositorio/A_descricoes.csv e gerar de novo.
#import "../zaza.typ": *

#inicio-anexo("A", quebra: false)
#paisagem[
#attachment(caption: [Dicionário de dados], numbering: "A")[

Gerado a 15/12/2026 pelo script `docs/relatorio/anexos/gerar_anexo_a.py`, que lê os catálogos de `visuelle_origem` e `visuelle_dw` em transações só de leitura: colunas e tipos, chaves, restrições, comentários SQL e contagens de linhas. O DW é o da execução final de 2026-12-10, com a data de referência 2020-02-24. O script corre de novo sempre que o esquema muda, por isso o anexo não se desatualiza à mão. As tabelas `ctl` e `raw` guardam o histórico de todas as execuções, e as suas contagens crescem a cada carga.

As descrições vêm, por esta ordem: das correções curadas, quando o comentário SQL precisa de uma ressalva; dos comentários SQL das bases; da implementação (código de importação e de transformação, DDL, definição das vistas), indicada entre parênteses retos; das Tabelas #ref(<tab-6-5>, supplement: none)--#ref(<tab-6-9>, supplement: none) do #ref(<cap-6>). As descrições curadas estão em `anexos/repositorio/A_descricoes.csv`. Quando nenhuma fonte confirma o significado, a coluna fica marcada como #emph[não documentado]. Nenhum significado foi inferido só a partir do nome.

O dicionário contém só a estrutura, sem valores de dados. Mostra ao nível da coluna a origem (9 tabelas) e o esquema `dw` (12 tabelas e 11 vistas); as 38 tabelas de `raw`, `stg`, `ml` e `ctl` aparecem ao nível da tabela (A.3). A #ref(<tab-a-aditividade>), no fim (A.4), diz como se agrega cada medida dos factos. O dicionário completo, com todas as colunas, fica no repositório: `docs/relatorio/anexos/repositorio/A_dicionario_completo.typ`.

#strong[Nota.] Os comentários SQL de `origem.cliente` e de `dw.fact_compra.cliente_id` dizem \"anonimizados\" e reproduzem a descrição do conjunto de dados. Neste relatório, os identificadores são tratados como #strong[pseudonimizados] (#ref(<cap-2>)). Os comentários SQL ficam como estão; a ressalva fica no relatório e neste anexo.

=== A.1 Base de origem (`visuelle_origem`, esquema `origem`)
<sec-a-1>
===== `origem.cliente`
Clientes com cartão de fidelização (ids anonimizados de customer\_data.csv; inclui o id 0) #emph[\[comentário SQL original; neste relatório, os identificadores são tratados como pseudonimizados --- #ref(<cap-2>, supplement: [Cap.])\]] \
Linhas: 665~285

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`cliente_id`], [integer], [PK], [não], [], [identificador de cliente (`customer` de customer\_data.csv); pseudonimizado (#ref(<cap-2>, supplement: [Cap.])) \[importar\_origem.py\]],
  )]

===== `origem.compra_cliente`
Linhas de talão de clientes fidelizados (customer\_data.csv). Não é o total de vendas da empresa \
Linhas: 3~184~162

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
price\_discount\_series.csv em formato longo. Desconto em fração (0 a 1); o NaN da fonte é guardado como NULL \
Linhas: 1~282~200

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK composta (com loja\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `external_code` \[importar\_origem.py\]],
    [`loja_id`], [integer], [PK composta (com produto\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `retail` \[importar\_origem.py\]],
    [`semana_ciclo`], [smallint], [PK composta (com produto\_id, loja\_id)], [não], [(semana\_ciclo \>= 0) AND (semana\_ciclo \<= 11)], [coluna semanal 0--11 de price\_discount\_series.csv \[importar\_origem.py\]],
    [`semana_inicio`], [date], [], [não], [], [`release_date` de sales.csv + 7 × semana\_ciclo \[importar\_origem.py\]],
    [`desconto`], [double precision], [], [sim], [], [valor da coluna semanal; fração de 0 a 1, NaN → NULL \[importar\_origem.py; comentário da tabela\]],
  )]

===== `origem.importacao`
Registo da importação: que ficheiro (e com que SHA-256) deu origem aos dados. Não é uma tabela de negócio \
Linhas: 4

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
Pares produto x loja do relatório de vendas (sales.csv). SUBCONJUNTO SELECIONADO (\~28% dos pares abastecidos), não o histórico completo \
Linhas: 106~850

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK composta (com loja\_id); FK → origem.produto], [não], [], [#strong[chave natural] `external_code` de sales.csv \[importar\_origem.py\]],
    [`loja_id`], [integer], [PK composta (com produto\_id); FK → origem.loja], [não], [], [#strong[chave natural] `retail` de sales.csv \[importar\_origem.py\]],
    [`data_lancamento`], [date], [], [não], [], [release\_date de sales.csv (só existe para o subconjunto; não usar como variável de modelos — decisão C1) \[comentário SQL\]],
    [`preco_normalizado`], [double precision], [], [sim], [], [price de price\_discount\_series.csv (normalizado pelo fornecedor do dataset; não está em euros) \[comentário SQL\]],
    [`total_reposto_reportado`], [integer], [], [não], [], [Coluna restock de sales.csv (= soma das reposições do par em restocks.csv) \[comentário SQL\]],
    [`indice_origem`], [integer], [único], [não], [], [Coluna de índice sem nome de sales.csv (rastreabilidade) \[comentário SQL\]],
  )]

===== `origem.loja`
Lojas: união dos identificadores retail de sales, customer\_data, price\_discount\_series e restocks \
Linhas: 129

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`loja_id`], [integer], [PK], [não], [], [#strong[chave natural]: `retail`, união dos identificadores de loja dos 4 CSV internos \[importar\_origem.py\]],
  )]

===== `origem.produto`
Produtos (external\_code). Atributos vêm de sales.csv; produtos que só aparecem noutros ficheiros ficam com atributos\_conhecidos = false \
Linhas: 5~577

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
Reposições semanais de todos os pares abastecidos (restocks.csv). Chave duplicada e datas de 2021-2022 preservadas \
Linhas: 949~766

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`reposicao_id`], [bigint], [PK], [não], [], [Número da linha de dados no CSV (a fonte tem uma chave produto/loja/ano/semana duplicada) \[comentário SQL\]],
    [`produto_id`], [integer], [FK → origem.produto], [não], [], [#strong[chave natural] `external_code` \[importar\_origem.py\]],
    [`loja_id`], [integer], [FK → origem.loja], [não], [], [#strong[chave natural] `retail` \[importar\_origem.py\]],
    [`ano_iso`], [smallint], [], [não], [], [`year` de restocks.csv \[importar\_origem.py\]],
    [`semana_iso`], [smallint], [], [não], [(semana\_iso \>= 1) AND (semana\_iso \<= 53)], [`week` de restocks.csv \[importar\_origem.py\]],
    [`semana_inicio`], [date], [], [não], [], [Segunda-feira da semana ISO (ano\_iso, semana\_iso) \[comentário SQL\]],
    [`quantidade`], [integer], [], [não], [], [`qty` de restocks.csv \[importar\_origem.py\]],
  )]

===== `origem.venda_semanal_relatorio`
sales.csv em formato longo: colunas 0..11 -\> uma linha por semana do ciclo. Unidades negativas preservadas \
Linhas: 1~282~200

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_id`], [integer], [PK composta (com loja\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `external_code` \[importar\_origem.py\]],
    [`loja_id`], [integer], [PK composta (com produto\_id, semana\_ciclo); FK → origem.lancamento\_produto\_loja], [não], [], [#strong[chave natural] `retail` \[importar\_origem.py\]],
    [`semana_ciclo`], [smallint], [PK composta (com produto\_id, loja\_id)], [não], [(semana\_ciclo \>= 0) AND (semana\_ciclo \<= 11)], [coluna semanal 0--11 de sales.csv \[importar\_origem.py\]],
    [`semana_inicio`], [date], [], [não], [], [data\_lancamento + 7 x semana\_ciclo (segunda-feira) \[comentário SQL\]],
    [`unidades`], [integer], [], [não], [], [valor da coluna semanal; negativos preservados \[importar\_origem.py; comentário da tabela\]],
  )]

=== A.2 Data warehouse (`visuelle_dw`, esquema `dw`)
<sec-a-2>
==== Tabelas
===== `dw.dim_atributo`
Valores de categoria, cor e tecido; também é a tabela de lookup atributo -\> termo de pesquisa (PL04) \
Linhas: 98

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK], [não], [], [#strong[chave substituta]\; −1 desconhecido, −2 não aplicável \[DDL\]],
    [`tipo`], [character varying(15)], [único em conjunto com valor], [não], [valores: categoria, cor, tecido, desconhecido, nao\_aplicavel], [categoria, cor ou tecido (ou membro especial) \[DDL; transform\_dimensoes.py\]],
    [`valor`], [character varying(40)], [único em conjunto com tipo], [não], [], [valor do atributo na origem (categoria, cor ou tecido) \[transform\_dimensoes.py\]],
    [`termo_pesquisa`], [character varying(40)], [], [sim], [], [termo do Google Trends; igual ao próprio valor \[transform\_dimensoes.py\]],
    [`termo_ambiguo`], [boolean], [], [não], [], [Curadoria manual a priori (termo que em inglês se pesquisa por outros motivos); não depende dos dados \[comentário SQL\]],
    [`tem_serie_gt`], [boolean], [], [sim], [], [Preenchido pela etapa google\_trends: o termo tem pelo menos um valor válido nas semanas já carregadas \[comentário SQL\]],
    [`qualidade_gt`], [character varying(10)], [], [sim], [valores: valida, esparsa, em\_falta], [SÓ DESCRITIVO: valida / esparsa (\> 50% de zeros) / em\_falta (sem valores), calculada sobre as semanas já carregadas (à data de referência da última carga). Os modelos têm de avaliar a qualidade à data da previsão \[comentário SQL\]],
  )]
Restrições entre colunas: (atributo\_key \> 0) OR (tipo IN (\'desconhecido\', \'nao\_aplicavel\')).

===== `dw.dim_data`
Calendário diário 2015-01-01 a 2022-12-31; os factos semanais usam a segunda-feira (inicio\_semana\_key) \
Linhas: 2~922

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`data_key`], [integer], [PK], [não], [], [AAAAMMDD \[comentário no DDL\]],
    [`data`], [date], [único], [não], [], [dia do calendário \[DDL\]],
    [`dia_semana_iso`], [smallint], [], [não], [(dia\_semana\_iso \>= 1) AND (dia\_semana\_iso \<= 7)], [dia da semana ISO, 1 = segunda a 7 = domingo \[transform\_dimensoes.py\]],
    [`nome_dia`], [character varying(15)], [], [não], [], [nome do dia da semana \[transform\_dimensoes.py\]],
    [`fim_de_semana`], [boolean], [], [não], [], [sábado ou domingo \[transform\_dimensoes.py\]],
    [`semana_iso`], [smallint], [], [não], [(semana\_iso \>= 1) AND (semana\_iso \<= 53)], [semana ISO \[transform\_dimensoes.py\]],
    [`ano_iso`], [smallint], [], [não], [], [ano ISO da semana \[transform\_dimensoes.py\]],
    [`inicio_semana`], [date], [], [não], [EXTRACT(isodow FROM inicio\_semana) = 1], [segunda-feira da semana ISO \[comentário no DDL\]],
    [`inicio_semana_key`], [integer], [], [não], [], [`data_key` da segunda-feira da semana \[transform\_dimensoes.py\]],
    [`dia_mes`], [smallint], [], [não], [], [dia do mês \[transform\_dimensoes.py\]],
    [`mes`], [smallint], [], [não], [(mes \>= 1) AND (mes \<= 12)], [mês (1--12) \[transform\_dimensoes.py\]],
    [`nome_mes`], [character varying(12)], [], [não], [], [nome do mês \[transform\_dimensoes.py\]],
    [`trimestre`], [smallint], [], [não], [(trimestre \>= 1) AND (trimestre \<= 4)], [trimestre (1--4) \[transform\_dimensoes.py\]],
    [`ano`], [smallint], [], [não], [], [ano civil \[transform\_dimensoes.py\]],
    [`dia_ano`], [smallint], [], [não], [], [dia do ano \[transform\_dimensoes.py\]],
    [`feriado_nacional`], [boolean], [], [não], [], [feriado nacional italiano (datas fixas, Páscoa e segunda-feira de Páscoa) \[transform\_dimensoes.py\]],
    [`nome_feriado`], [character varying(40)], [], [sim], [], [nome do feriado, em italiano \[transform\_dimensoes.py\]],
    [`periodo_saldos`], [character varying(10)], [], [não], [valores: nenhum, inverno, verao], [Calendário aproximado dos saldos em Itália (conhecido antecipadamente): inverno 5/jan–28/fev; verão 1.º sábado de julho–31/ago \[comentário SQL\]],
    [`periodo_extraordinario`], [character varying(40)], [], [sim], [], [SÓ DESCRITIVO/FILTRAGEM (anotação ex-post, ex.: confinamento COVID-19). Nunca usar como variável preditiva \[comentário SQL\]],
  )]
Restrições entre colunas: data\_key = ((((EXTRACT(year FROM data) \* 10000) + (EXTRACT(month FROM data) \* 100)) + EXTRACT(day FROM data))).

===== `dw.dim_loja`
Lojas. As fontes não trazem atributos de loja (região, tipo); a cobertura por fonte é calculada a partir dos factos quando necessária \
Linhas: 129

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
Catálogo de modelos. O nível distingue previsões por produto (resto do ciclo de vida) de previsões por categoria/cor/tecido (intensidade semanal) — decisão C3 \
Linhas: 26

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`modelo_key`], [integer], [PK], [não], [], [#strong[chave substituta] \[DDL\]],
    [`codigo`], [character varying(30)], [único em conjunto com nivel, versao], [não], [], [código do modelo (ex.: P\_M2\_TALOES, A\_MOMENTUM) \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`nivel`], [character varying(10)], [único em conjunto com codigo, versao], [não], [valores: produto, categoria, cor, tecido], [produto, categoria, cor ou tecido (C3) \[DDL\]],
    [`versao`], [smallint], [único em conjunto com codigo, nivel], [não], [], [versão da configuração, prevista para um SCD tipo 2; hoje vale 1 em todas as linhas, porque as correções do catálogo foram aplicadas por reexecução, com o histórico no Git e nos ADR \[DDL; catalogo\_modelos.py; #ref(<cap-5>, supplement: [Cap.])\]],
    [`nome`], [character varying(80)], [], [não], [], [nome legível (ex.: \"M2 --- lançamento + talões dos primeiros 14 dias\") \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`familia`], [character varying(20)], [], [não], [valores: ingenuo, ets, regressao, gradient\_boosting], [ingénuo, ETS, regressão ou #emph[gradient boosting] \[DDL\]],
    [`alvo`], [text], [], [não], [], [o que o modelo prevê (ex.: unidades fidelizadas entre D+14 e D+83) \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`variaveis`], [text], [], [não], [], [variáveis usadas pelo modelo \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`usa_gt`], [boolean], [], [não], [], [o modelo usa o Google Trends \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`usa_taloes`], [boolean], [], [não], [], [o modelo usa talões recentes \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
    [`descricao`], [text], [], [sim], [], [descrição textual (pode estar vazia) \[catalogo\_modelos.py; conteúdo de dim\_modelo\]],
  )]

===== `dw.dim_produto`
Produtos, sem preço nem agregados de vendas (regra anti-fuga). SCD tipo 1: categoria, cor e tecido só mudam por correção; `data_lancamento_ref` e `origem_data_lancamento` mudam com a data de referência e cada carga sobrescreve-as, com as versões em `raw.produto_marco` (#ref(<cap-5>, supplement: [Cap.])). O comentário SQL original diz «atributos estáticos» \[comentário SQL; loader.py; #ref(<cap-5>, supplement: [Cap.])\] \
Linhas: 5~579

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_key`], [integer], [PK], [não], [], [#strong[chave substituta] (gerada no DW); −1 desconhecido, −2 não aplicável \[DDL\]],
    [`produto_id`], [integer], [único], [não], [], [#strong[chave natural] do produto (`external_code` na origem), única; a chave substituta é `produto_key` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`estacao`], [character varying(4)], [], [sim], [], [estação da origem \[transform\_dimensoes.py\]],
    [`tipo_estacao`], [character varying(2)], [], [sim], [valores: SS, AW], [2 primeiros caracteres da estação: SS ou AW \[transform\_dimensoes.py\]],
    [`ano_estacao`], [smallint], [], [sim], [], [ano da estação: \"20\" + 3.º e 4.º caracteres \[transform\_dimensoes.py\]],
    [`categoria_key`], [integer], [FK → dw.dim\_atributo], [não], [], [categoria do produto (papel de `dim_atributo`) \[DDL; transform\_dimensoes.py\]],
    [`cor_key`], [integer], [FK → dw.dim\_atributo], [não], [], [cor do produto (papel de `dim_atributo`) \[DDL; transform\_dimensoes.py\]],
    [`tecido_key`], [integer], [FK → dw.dim\_atributo], [não], [], [tecido do produto (papel de `dim_atributo`) \[DDL; transform\_dimensoes.py\]],
    [`atributos_conhecidos`], [boolean], [], [não], [], [como em `origem.produto` \[#ref(<cap-6>, supplement: [Cap.]), #ref(<tab-6-8>)\]],
    [`data_lancamento_ref`], [date], [], [sim], [], [Aproximação a validar (C2): 1.ª reposição + 7 dias; sem reposições, data da 1.ª compra. NULL se o primeiro evento ainda não tinha ocorrido na data de referência da carga \[comentário SQL\]],
    [`origem_data_lancamento`], [character varying(20)], [], [sim], [valores: reposicao, primeira\_compra], [evento que deu `data_lancamento_ref`: `reposicao` ou `primeira_compra` \[DDL; comentário de data\_lancamento\_ref\]],
    [`atualizado_em`], [timestamp with time zone], [], [não], [], [data e hora da última escrita da linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: (data\_lancamento\_ref IS NULL) = (origem\_data\_lancamento IS NULL); (produto\_key \> 0) OR (produto\_id \< 0).

===== `dw.fact_compra`
Linhas de talão de clientes fidelizados (grão: 1 linha de talão). NÃO é o total de vendas e nunca se soma a fact\_relatorio\_vendas \
Linhas: 3~150~684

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
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [Linhagem: execução que carregou (ou corrigiu) a linha \[comentário SQL\]],
  )]

===== `dw.fact_interesse_pesquisa`
Interesse de pesquisa no Google Trends (grão: atributo x semana; data\_key = segunda-feira de início da semana). Índice RELATIVO 0–100 tal como distribuído no Visuelle 2.0: a escala de cada termo é uma constante fixada pela janela de recolha, que inclui semanas futuras face a uma origem (em 80 dos 93 termos com dados o máximo é 100; nos outros 13 fica entre 27 e 98). Cópia fiel, para consulta. Os modelos de produto reescalam-no em cada origem só com semanas já terminadas (ADR-0021). Não é comparável entre termos nem é uma medida de procura \
Linhas: 21~120

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK composta (com data\_key); FK → dw.dim\_atributo], [não], [atributo\_key \> 0], [#strong[chave substituta] de `dim_atributo`, obtida por junção pelo termo de pesquisa (coluna do ficheiro) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`data_key`], [integer], [PK composta (com atributo\_key); FK → dw.dim\_data], [não], [], [origem coluna `date`\; segunda-feira de início da semana; a extração recusa datas que não sejam segundas-feiras e semanas repetidas (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`indice_interesse`], [double precision], [], [sim], [(indice\_interesse IS NULL) OR ((indice\_interesse \>= 0) AND (indice\_interesse \<= 100))], [Índice 0–100 (0 = interesse residual, um valor real). NULL = dado indisponível (Q09), nunca confundir com 0 \[comentário SQL\]],
    [`valor_em_falta`], [boolean], [], [não], [], [Q09: valor -1 (série indisponível), vazio ou fora de \[0, 100\] no CSV \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: valor\_em\_falta = (indice\_interesse IS NULL).

===== `dw.fact_opiniao_atributo`
Opinião online por atributo e semana (reviews da Amazon de produtos de VESTUÁRIO cujo texto menciona o termo do atributo; data\_key = segunda-feira). Medidas aditivas; as taxas estão em dw.vw\_opiniao\_atributo. Sinal relativo (variação no tempo, quota): NÃO é procura da ZAZA nem é comparável em totais \
Linhas: 6~433

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK composta (com data\_key); FK → dw.dim\_atributo], [não], [atributo\_key \> 0], [#strong[chave substituta] de `dim_atributo`, obtida por junção do termo encontrado no texto do produto com `termo_pesquisa` (só os termos não ambíguos) \[loader.py; transform\_reviews.py\]],
    [`data_key`], [integer], [PK composta (com atributo\_key); FK → dw.dim\_data], [não], [], [segunda-feira (UTC) da semana do `timestamp` da review; só semanas já terminadas na data de referência \[transform\_reviews.py; extract\_reviews.py\]],
    [`n_reviews`], [integer], [], [não], [n\_reviews \> 0], [reviews de produtos de vestuário cujo texto menciona o termo, nessa semana; uma review repetida no ficheiro conta uma vez (Q11) \[transform\_reviews.py\]],
    [`n_produtos`], [integer], [], [não], [], [Produtos distintos com reviews nessa semana (não aditivo entre semanas) \[comentário SQL\]],
    [`soma_notas`], [integer], [], [não], [], [soma das notas (1 a 5 estrelas) dessas reviews; a nota média é `soma_notas` ÷ `n_reviews` \[transform\_reviews.py; 12\_reviews.sql\]],
    [`n_positivas`], [integer], [], [não], [], [Reviews com 4 ou 5 estrelas \[comentário SQL\]],
    [`n_verificadas`], [integer], [], [não], [], [reviews marcadas como compra verificada (`verified_purchase`) \[extract\_reviews.py; transform\_reviews.py\]],
    [`n_reviews_vestuario_semana`], [integer], [], [não], [], [Denominador da quota: todas as reviews de vestuário dessa semana (igual em todos os atributos da semana) \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: (n\_produtos \>= 1) AND (n\_produtos \<= n\_reviews); (soma\_notas \>= n\_reviews) AND (soma\_notas \<= (5 \* n\_reviews)); (n\_positivas \>= 0) AND (n\_positivas \<= n\_reviews); (n\_verificadas \>= 0) AND (n\_verificadas \<= n\_reviews); n\_reviews\_vestuario\_semana \>= n\_reviews.

===== `dw.fact_previsao`
Previsões e alertas (grão: modelo x entidade x origem x período-alvo). Nível produto (Fase 5): unidades fidelizadas de D+14 a D+83 (inclusive), previstas em D+14; nível categoria/cor/tecido (Fase 6). As métricas são sempre calculadas por nível (C3) \
Linhas: 56~881

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`modelo_key`], [integer], [PK composta (com produto\_key, atributo\_key, data\_origem\_key, data\_alvo\_inicio\_key); FK → dw.dim\_modelo], [não], [], [modelo (`dim_modelo`) \[DDL\]],
    [`produto_key`], [integer], [PK composta (com modelo\_key, atributo\_key, data\_origem\_key, data\_alvo\_inicio\_key); FK → dw.dim\_produto], [não], [], [produto previsto; −2 nas previsões por atributo \[DDL\]],
    [`atributo_key`], [integer], [PK composta (com modelo\_key, produto\_key, data\_origem\_key, data\_alvo\_inicio\_key); FK → dw.dim\_atributo], [não], [], [atributo previsto; −2 nas previsões por produto \[DDL\]],
    [`data_origem_key`], [integer], [PK composta (com modelo\_key, produto\_key, atributo\_key, data\_alvo\_inicio\_key); FK → dw.dim\_data], [não], [], [Data em que a previsão é feita (produto: lançamento + 14 dias); só se usa informação anterior \[comentário SQL\]],
    [`data_corte_treino_key`], [integer], [FK → dw.dim\_data], [não], [], [Corte da origem móvel: o modelo foi treinado só com exemplos cujo alvo terminou antes desta data \[comentário SQL\]],
    [`data_alvo_inicio_key`], [integer], [PK composta (com modelo\_key, produto\_key, atributo\_key, data\_origem\_key); FK → dw.dim\_data], [não], [], [primeiro dia do período-alvo \[DDL; #ref(<cap-7>, supplement: [Cap.])\]],
    [`data_alvo_fim_key`], [integer], [FK → dw.dim\_data], [não], [], [Último dia do período-alvo (inclusive) \[comentário SQL\]],
    [`horizonte_semanas`], [smallint], [], [não], [horizonte\_semanas \> 0], [Produto: 10 (D+14 a D+83, inclusive). Atributo: 1, 4 ou 8 semanas depois da origem \[comentário SQL\]],
    [`medida`], [character varying(30)], [], [não], [valores: unidades\_fidelizadas, log\_intensidade], [`unidades_fidelizadas` (produto) ou `log_intensidade` (atributo) \[DDL; #ref(<cap-7>, supplement: [Cap.])\]],
    [`valor_previsto`], [double precision], [], [não], [], [valor previsto, na medida indicada \[DDL\]],
    [`valor_real`], [double precision], [], [sim], [], [Valor observado; NULL enquanto o período-alvo não terminou (ou se cai depois de 2020-02-23, fora do período de análise) \[comentário SQL\]],
    [`percentil_previsto`], [double precision], [], [sim], [(percentil\_previsto \>= 0) AND (percentil\_previsto \<= 1)], [Posição da previsão na distribuição das previsões fora da dobra do treino (5 dobras, semente fixa; conhecida na origem) \[comentário SQL\]],
    [`classe_alerta`], [character varying(20)], [], [sim], [valores: aceleracao\_forte, sem\_alerta], [aceleracao\_forte = previsão \>= percentil 90 das previsões fora da dobra do treino (H-02) \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: (produto\_key = -2) \<\> (atributo\_key = -2); data\_corte\_treino\_key \<= data\_origem\_key; data\_alvo\_inicio\_key \>= data\_origem\_key; data\_alvo\_fim\_key \>= data\_alvo\_inicio\_key.

===== `dw.fact_relatorio_vendas`
Relatório de vendas das 12 semanas após o lançamento (grão: produto x loja x semana do ciclo). SUBCONJUNTO SELECIONADO (sales.csv): depende do resultado, não usar a pertença como variável (C1). Nunca se soma a fact\_compra \
Linhas: 1~280~416

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_key`], [integer], [PK composta (com loja\_key, semana\_ciclo); FK → dw.dim\_produto], [não], [], [#strong[chave substituta] de `dim_produto`, obtida por junção pela chave natural `produto_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`loja_key`], [integer], [PK composta (com produto\_key, semana\_ciclo); FK → dw.dim\_loja], [não], [], [#strong[chave substituta] de `dim_loja`, obtida por junção pela chave natural `loja_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`semana_ciclo`], [smallint], [PK composta (com produto\_key, loja\_key)], [não], [(semana\_ciclo \>= 0) AND (semana\_ciclo \<= 11)], [origem `semana_ciclo`\; sem alteração (0 a 11) (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`data_key`], [integer], [FK → dw.dim\_data], [não], [], [Segunda-feira de início da semana do ciclo \[comentário SQL\]],
    [`unidades_reportadas`], [integer], [], [não], [], [Unidades líquidas reportadas (podem ser negativas — Q01) \[comentário SQL\]],
    [`unidades_reportadas_validas`], [integer], [], [não], [unidades\_reportadas\_validas \>= 0], [max(0, unidades\_reportadas) \[comentário SQL\]],
    [`unidades_negativas`], [boolean], [], [não], [], [Q01: unidades líquidas negativas na origem \[comentário SQL\]],
    [`desconto`], [double precision], [], [sim], [(desconto IS NULL) OR ((desconto \>= 0) AND (desconto \< 1))], [Fração de desconto \[0, 1); só existe para este subconjunto — nunca usar como variável de modelo (C1) \[comentário SQL\]],
    [`desconto_em_falta`], [boolean], [], [não], [], [Q02: desconto em falta (ou fora de \[0, 1)) na origem \[comentário SQL\]],
    [`preco_normalizado`], [double precision], [], [sim], [], [SÓ DESCRITIVO: preço normalizado do par; nunca usar como variável de modelo (C1) \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: unidades\_reportadas\_validas = GREATEST(unidades\_reportadas, 0); unidades\_negativas = (unidades\_reportadas \< 0); desconto\_em\_falta = (desconto IS NULL).

===== `dw.fact_reposicao`
Reposições (grão: produto x loja x semana ISO; data\_key = segunda-feira da semana) \
Linhas: 939~678

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`produto_key`], [integer], [PK composta (com loja\_key, data\_key); FK → dw.dim\_produto], [não], [], [#strong[chave substituta] de `dim_produto`, obtida por junção pela chave natural `produto_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`loja_key`], [integer], [PK composta (com produto\_key, data\_key); FK → dw.dim\_loja], [não], [], [#strong[chave substituta] de `dim_loja`, obtida por junção pela chave natural `loja_id` \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`data_key`], [integer], [PK composta (com produto\_key, loja\_key); FK → dw.dim\_data], [não], [], [origem `ano_iso`, `semana_iso`, `semana_inicio`\; segunda-feira da semana ISO; a transformação verifica que `semana_inicio` coincide com (`ano_iso`, `semana_iso`) e falha se não coincidir (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`unidades_repostas`], [integer], [], [não], [], [Soma das quantidades repostas na semana (Q04: chave duplicada somada) \[comentário SQL\]],
    [`n_linhas_origem`], [smallint], [], [não], [n\_linhas\_origem \>= 1], [origem `reposicao_id`\; número de linhas de origem agregadas (#ref(<cap-6>, supplement: [Cap.])) \[#ref(<cap-6>, supplement: [Cap.])\]],
    [`chave_duplicada`], [boolean], [], [não], [], [Q04: a origem tinha mais de uma linha para esta chave \[comentário SQL\]],
    [`fora_periodo`], [boolean], [], [não], [], [Q06: semana a começar a partir de 2020-02-24 \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: chave\_duplicada = (n\_linhas\_origem \> 1).

===== `dw.fact_tendencia_atributo`
Indicadores semanais por categoria/cor/tecido (grão: atributo x semana; data\_key = segunda-feira). Calculados SÓ com talões de clientes fidelizados (sem clientes anómalos) e pares ativos. Cada linha usa apenas informação disponível no fim da sua semana (anti-fuga, C1) \
Linhas: 13~685

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [PK composta (com data\_key); FK → dw.dim\_atributo], [não], [atributo\_key \> 0], [atributo (`dim_atributo`) \[DDL\]],
    [`data_key`], [integer], [PK composta (com atributo\_key); FK → dw.dim\_data], [não], [], [segunda-feira da semana \[DDL; conteúdo do facto\]],
    [`pares_ativos`], [integer], [], [não], [pares\_ativos \>= 0], [Pares produto x loja ativos na semana (12 semanas a partir da segunda-feira seguinte à 1.ª reposição — C2) \[comentário SQL\]],
    [`unidades_fidelizadas_ativas`], [integer], [], [não], [unidades\_fidelizadas\_ativas \>= 0], [Unidades dos talões nos pares ativos (numerador da intensidade) \[comentário SQL\]],
    [`cobertura_suficiente`], [boolean], [], [não], [], [Pelo menos 30 pares ativos; sem cobertura os indicadores ficam NULL \[comentário SQL\]],
    [`intensidade`], [double precision], [], [sim], [], [Unidades fidelizadas por par ativo (mede a procura sem o efeito do sortido) \[comentário SQL\]],
    [`crescimento_homologo`], [double precision], [], [sim], [], [Crescimento face à mesma semana do ano anterior: log((i\_t + 0,05) / (i\_t-52 + 0,05)) \[comentário SQL\]],
    [`momentum_14d`], [double precision], [], [sim], [], [log(talões dos últimos 14 dias ÷ média dos pares ativos nessas 2 semanas + 0,05), menos o mesmo valor um ano antes. O numerador inclui os talões de #strong[todos] os pares do atributo, também os que já saíram da janela ativa, por isso não é uma taxa «por par ativo» em sentido estrito (I72). O comentário SQL original diz «por par ativo» \[indicadores.py; #ref(<cap-7>, supplement: [Cap.])\]],
    [`aceleracao_7d`], [double precision], [], [sim], [], [Momentum a 7 dias menos o momentum a 7 dias da semana anterior \[comentário SQL\]],
    [`residuo_sazonal`], [double precision], [], [sim], [], [Igual a crescimento\_homologo: resíduo face ao sazonal ingénuo (mesma semana do ano anterior) \[comentário SQL\]],
    [`zscore_anomalia`], [double precision], [], [sim], [], [Z-score robusto do resíduo: (r\_t - mediana) / (1,4826 x MAD) das 52 semanas ANTERIORES (mínimo 26) \[comentário SQL\]],
    [`alerta`], [character varying(14)], [], [sim], [valores: normal, subida\_anomala, queda\_anomala], [Situação extraordinária: |z| \>= 3 (subida\_anomala / queda\_anomala); NULL sem histórico suficiente \[comentário SQL\]],
    [`interesse_homologo_gt`], [double precision], [], [sim], [], [SÓ DESCRITIVO: média do índice do Google Trends nas últimas 4 semanas menos as mesmas 4 semanas do ano anterior. Sem valor preditivo demonstrado (análise exploratória); NULL depois de 2019-12-16 ou se a série não existir \[comentário SQL\]],
    [`execucao_id`], [bigint], [FK → ctl.execucao], [não], [], [execução (`ctl.execucao`) que escreveu a linha (técnico) \[DDL\]],
  )]
Restrições entre colunas: cobertura\_suficiente = (intensidade IS NOT NULL); (alerta IS NULL) OR (zscore\_anomalia IS NOT NULL).

==== Vistas
===== `dw.vw_avaliacao_modelo` (vista)
Avaliação dos modelos por nível (C3). Produto: média dos cortes trimestrais de 2019 (WAPE, viés, Spearman, top-10%, sMAPE e RMSE em unidades). Categoria/cor/tecido: por horizonte e período de origens (MAE e MASE na escala log; WAPE, viés, sMAPE e RMSE na escala da intensidade); n\_cortes = nº de origens. As comparações entre modelos com amostras diferentes (ETS e variantes com Google Trends só onde aplicáveis) devem usar ml.comparacao\_atributo (emparelhada). sMAPE e RMSE: decisão D-09 (14\_metricas\_smape\_rmse.sql) \
Linhas: 131

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`nivel`], [character varying(10)], [], [sim], [], [nível da previsão (C3) \[10\_vistas.sql\]],
    [`modelo_codigo`], [character varying(30)], [], [sim], [], [`dim_modelo.codigo` \[10\_vistas.sql\]],
    [`horizonte`], [smallint], [], [sim], [], [`fact_previsao.horizonte_semanas` \[10\_vistas.sql\]],
    [`periodo`], [character varying], [], [sim], [], [`2019` ou `2019-12-23_a_2020-02` (atributo); `2019` (produto) \[10\_vistas.sql\]],
    [`n`], [integer], [], [sim], [], [número de previsões com valor real \[10\_vistas.sql\]],
    [`n_cortes`], [integer], [], [sim], [], [cortes (produto) ou origens distintas (atributo) \[10\_vistas.sql\]],
    [`mae`], [double precision], [], [sim], [], [MAE na escala log (só atributo) \[10\_vistas.sql\]],
    [`mase`], [double precision], [], [sim], [], [MAE ÷ média de |crescimento homólogo| das semanas anteriores à origem (só atributo) \[10\_vistas.sql\]],
    [`wape`], [double precision], [], [sim], [], [WAPE: média dos cortes (produto) ou na escala da intensidade (atributo) \[10\_vistas.sql\]],
    [`vies`], [double precision], [], [sim], [], [viés relativo, calculado como a WAPE \[10\_vistas.sql\]],
    [`spearman`], [double precision], [], [sim], [], [correlação de postos, média dos cortes (só produto) \[10\_vistas.sql\]],
    [`prec_top10`], [double precision], [], [sim], [], [precisão no top-10%, média dos cortes (só produto) \[10\_vistas.sql\]],
    [`smape`], [double precision], [], [sim], [], [sMAPE (0 a 2): média dos cortes (produto) ou na escala da intensidade (atributo) \[14\_metricas\_smape\_rmse.sql\]],
    [`rmse`], [double precision], [], [sim], [], [RMSE: em unidades fidelizadas, média dos cortes (produto), ou na escala da intensidade (atributo); compara-se só nas mesmas linhas \[14\_metricas\_smape\_rmse.sql\]],
  )]

===== `dw.vw_comparacao_modelos` (vista)
Comparação emparelhada de cada modelo com o sazonal ingénuo (ml.comparacao\_atributo, Fase 6), com rótulos de validade. O IC 95% é por bootstrap; no período 2019-12-23 a 2020-02 tem 1–2 blocos e não tem significado \
Linhas: 126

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
    [`smape`], [double precision], [], [sim], [], [sMAPE na escala da intensidade \[`ml.comparacao_atributo`\; 14\_metricas\_smape\_rmse.sql\]],
    [`rmse`], [double precision], [], [sim], [], [RMSE na escala da intensidade \[`ml.comparacao_atributo`\; 14\_metricas\_smape\_rmse.sql\]],
  )]

===== `dw.vw_execucoes_falhadas` (vista)
Execuções do ETL e da análise que pedem atenção (RO7): estado falha, ou em\_curso há mais de 2 h (presa: o processo morreu sem escrever no DW). por\_resolver = presa, ou falha sem sucesso posterior da mesma etapa. Só o tipo do erro, sem mensagem, parâmetros nem traceback (ficam em ctl.erro). Aviso passivo: com o DW parado nada chega aqui \
Linhas: 1

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`execucao_id`], [bigint], [], [sim], [], [`ctl.execucao.execucao_id` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`processo`], [character varying(40)], [], [sim], [], [processo da execução (`etl` ou `analise`), como em `ctl.execucao` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`etapa`], [character varying(40)], [], [sim], [], [etapa da execução, como em `ctl.execucao` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`modo`], [character varying(20)], [], [sim], [], [modo da execução, como em `ctl.execucao` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`data_referencia`], [date], [], [sim], [], [data de referência da execução, como em `ctl.execucao` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`inicio`], [timestamp with time zone], [], [sim], [], [início da execução \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`fim`], [timestamp with time zone], [], [sim], [], [fim da execução; vazio se ainda está em\_curso \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`situacao`], [character varying(14)], [], [sim], [], [`falha`, ou `presa em curso` (em\_curso há mais de 2 h) \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`horas`], [numeric], [], [sim], [], [Duração até ao fim, ou até agora se ainda está em\_curso \[comentário SQL\]],
    [`tipo_erro`], [character varying(80)], [], [sim], [], [tipo do último erro da execução em `ctl.erro`, sem mensagem \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`por_resolver`], [boolean], [], [sim], [], [verdadeiro se a execução está presa, ou se é uma falha sem sucesso posterior da mesma etapa \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
  )]

===== `dw.vw_loja_semana` (vista)
Loja x semana (segunda-feira) para o planeamento e a reposição (D-12, RSD7): unidades dos TALÕES de clientes fidelizados (sem anómalos nem fora do período), reposições e produtos com alerta do M2 ativos na loja (vendidos ou repostos, entre a origem e o fim do alvo do alerta). Sem identificadores de cliente. Não é o total de vendas. Redefinida no script 18 (produtos\_vendidos\_em\_alerta) \
Linhas: 13~732

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`loja_id`], [integer], [], [sim], [], [#strong[chave natural] da loja (`dim_loja.loja_id`) \[15\_vista\_loja\_semana.sql\]],
    [`semana`], [date], [], [sim], [], [segunda-feira da semana ISO \[15\_vista\_loja\_semana.sql\]],
    [`unidades_vendidas`], [bigint], [], [sim], [], [unidades dos talões de clientes fidelizados (sem clientes anómalos nem linhas fora do período); 0 sem talões \[15\_vista\_loja\_semana.sql\]],
    [`linhas_taloes`], [bigint], [], [sim], [], [linhas de talão nessas condições \[15\_vista\_loja\_semana.sql\]],
    [`produtos_vendidos`], [integer], [], [sim], [], [produtos distintos nesses talões \[15\_vista\_loja\_semana.sql\]],
    [`unidades_repostas`], [bigint], [], [sim], [], [unidades repostas na semana (`fact_reposicao`, sem semanas fora do período) \[15\_vista\_loja\_semana.sql\]],
    [`produtos_repostos`], [integer], [], [sim], [], [produtos distintos repostos na semana \[15\_vista\_loja\_semana.sql\]],
    [`produtos_em_alerta`], [integer], [], [sim], [], [produtos com alerta do `P_M2_TALOES` que a loja vendeu ou repôs nessa semana, contados só entre a origem do alerta (dia 14) e o fim do alvo (dia 83) \[15\_vista\_loja\_semana.sql\]],
    [`produtos_vendidos_em_alerta`], [integer], [], [sim], [], [Dos produtos\_em\_alerta, os que a loja vendeu nos talões dessa semana (os outros só foram repostos) \[comentário SQL\]],
  )]

===== `dw.vw_monitorizacao_modelo` (vista)
Monitorização RETROSPETIVA do nível atributo (RM7, ADR-0025, regra da P-08): por tipo x modelo x horizonte, uma linha por janela de 4 origens consecutivas com alvo observado (só janelas completas). MAE (escala log) = soma dos erros das linhas da janela / número de linhas, para o modelo e para o sazonal ingénuo (A\_B0\_PURO) nas mesmas linhas (atributo, origem, semana-alvo). deriva = MAE do modelo \>= MAE da referência, sem margem. Não é um teste estatístico nem compara o modelo com o seu desempenho anterior. Não há previsões prospetivas: o nível atributo só guarda previsões com o alvo já observado \
Linhas: 2~724

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`tipo`], [character varying(10)], [], [sim], [], [nível da previsão: categoria, cor ou tecido (`dim_modelo.nivel`) \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`modelo_codigo`], [character varying(30)], [], [sim], [], [`dim_modelo.codigo` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`modelo_nome`], [text], [], [sim], [], [`dim_modelo.nome` \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`horizonte`], [smallint], [], [sim], [], [horizonte em semanas (`fact_previsao.horizonte_semanas`) \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`origem_inicial`], [date], [], [sim], [], [primeira das 4 origens da janela \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`origem_final`], [date], [], [sim], [], [última das 4 origens da janela \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`data_alerta`], [date], [], [sim], [], [Dia seguinte ao fim da semana-alvo da última origem: a 1.ª data em que o alerta podia ser dado \[comentário SQL\]],
    [`n_origens`], [integer], [], [sim], [], [origens da janela (sempre 4: só entram janelas completas) \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`n`], [integer], [], [sim], [], [linhas da janela (atributo × origem × semana-alvo) com alvo observado \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`mae`], [double precision], [], [sim], [], [MAE do modelo na janela, na escala log: soma dos erros ÷ n \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`mae_b0_puro`], [double precision], [], [sim], [], [MAE do sazonal ingénuo (A\_B0\_PURO) nas mesmas linhas \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`ganho_vs_b0_puro`], [double precision], [], [sim], [], [1 − mae ÷ mae\_b0\_puro \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`deriva`], [boolean], [], [sim], [], [verdadeiro se mae ≥ mae\_b0\_puro (regra da P-08, sem margem) \[18\_operacao\_monitorizacao\_e\_lojas.sql\]],
    [`periodo`], [character varying(25)], [], [sim], [], [2019 (as 4 origens até 2019-12-16), 2019-12-23\_a\_2020-02 (as 4 depois) ou transição (misturam os dois) \[comentário SQL\]],
    [`execucao_id`], [bigint], [], [sim], [], [Execução das linhas da janela; NULL se a janela juntar linhas de mais do que uma execução \[comentário SQL\]],
  )]

===== `dw.vw_opiniao_atributo` (vista)
Taxas da opinião online por atributo e semana; quota = reviews do atributo / reviews de vestuário da semana (normaliza o crescimento da própria plataforma) \
Linhas: 6~433

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`atributo_key`], [integer], [], [sim], [], [igual a `fact_opiniao_atributo.atributo_key` \[12\_reviews.sql\]],
    [`tipo`], [character varying(15)], [], [sim], [], [categoria, cor ou tecido (`dim_atributo.tipo`) \[12\_reviews.sql\]],
    [`valor`], [character varying(40)], [], [sim], [], [valor do atributo (`dim_atributo.valor`) \[12\_reviews.sql\]],
    [`termo_pesquisa`], [character varying(40)], [], [sim], [], [termo procurado no texto do produto (`dim_atributo.termo_pesquisa`) \[12\_reviews.sql\]],
    [`semana`], [date], [], [sim], [], [`dim_data.data` da segunda-feira da semana \[12\_reviews.sql\]],
    [`n_reviews`], [integer], [], [sim], [], [igual a `fact_opiniao_atributo.n_reviews` \[12\_reviews.sql\]],
    [`n_produtos`], [integer], [], [sim], [], [igual a `fact_opiniao_atributo.n_produtos` (não aditivo entre semanas) \[12\_reviews.sql\]],
    [`nota_media`], [numeric], [], [sim], [], [`soma_notas` ÷ `n_reviews`, com 3 casas decimais \[12\_reviews.sql\]],
    [`pct_positivas`], [numeric], [], [sim], [], [100 × `n_positivas` ÷ `n_reviews` (4 ou 5 estrelas), com 1 casa decimal \[12\_reviews.sql\]],
    [`pct_verificadas`], [numeric], [], [sim], [], [100 × `n_verificadas` ÷ `n_reviews`, com 1 casa decimal \[12\_reviews.sql\]],
    [`n_reviews_vestuario_semana`], [integer], [], [sim], [], [igual a `fact_opiniao_atributo.n_reviews_vestuario_semana` \[12\_reviews.sql\]],
    [`quota`], [numeric], [], [sim], [], [`n_reviews` ÷ `n_reviews_vestuario_semana`: normaliza o crescimento da própria plataforma; é a base do sinal da experiência da Fase 9 \[12\_reviews.sql; experiencia\_reviews.py\]],
  )]

===== `dw.vw_qualidade_cargas` (vista)
Última execução de cada processo/etapa (ETL e análise), com contagens de execuções e falhas. Sem parâmetros nem mensagens de erro \
Linhas: 12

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
Quarentena agregada por regra, fonte e destino (um problema = regra x fonte x chave de origem). Sem os registos originais nem as chaves (ficam em ctl, sem acesso para o Metabase) \
Linhas: 9

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`regra`], [character varying(6)], [], [sim], [], [código da regra (Q01--Q13) \[11\_vistas\_bi.sql; 12\_reviews.sql\]],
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
Até onde cada fonte e cada etapa de análise foi carregada (data de referência; nunca recua) \
Linhas: 9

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
Unidades do RELATÓRIO de vendas (fact\_relatorio\_vendas, negativos a 0) por atributo e semana; pares\_reportados = linhas par produto x loja x semana. Cobre só os pares selecionados para o relatório (12 semanas após o lançamento). Nunca somar com vw\_taloes\_semanais\_atributo \
Linhas: 11~311

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`tipo`], [character varying(15)], [], [sim], [], [categoria, cor ou tecido \[11\_vistas\_bi.sql\]],
    [`atributo`], [character varying(40)], [], [sim], [], [`dim_atributo.valor` \[11\_vistas\_bi.sql\]],
    [`atributo_key`], [integer], [], [sim], [], [`dim_atributo.atributo_key` (sem membros especiais) \[11\_vistas\_bi.sql\]],
    [`semana`], [date], [], [sim], [], [`dim_data.inicio_semana` (segunda-feira) \[11\_vistas\_bi.sql\]],
    [`unidades_reportadas_validas`], [bigint], [], [sim], [], [soma de `dw.fact_relatorio_vendas.unidades_reportadas_validas` por atributo e semana \[definição da vista\]],
    [`pares_reportados`], [bigint], [], [sim], [], [linhas par produto × loja × semana \[11\_vistas\_bi.sql\]],
  )]

===== `dw.vw_taloes_semanais_atributo` (vista)
Unidades dos TALÕES de clientes fidelizados (fact\_compra, sem clientes anómalos nem linhas fora do período) por atributo e semana (segunda-feira). Não é o total de vendas da empresa. Nunca somar com vw\_relatorio\_semanal\_atributo \
Linhas: 12~311

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \[fonte\]],),
    table.hline(),
    [`tipo`], [character varying(15)], [], [sim], [], [categoria, cor ou tecido \[11\_vistas\_bi.sql\]],
    [`atributo`], [character varying(40)], [], [sim], [], [`dim_atributo.valor` \[11\_vistas\_bi.sql\]],
    [`atributo_key`], [integer], [], [sim], [], [`dim_atributo.atributo_key` (sem membros especiais) \[11\_vistas\_bi.sql\]],
    [`semana`], [date], [], [sim], [], [`dim_data.inicio_semana` (segunda-feira) \[11\_vistas\_bi.sql\]],
    [`unidades_fidelizadas`], [bigint], [], [sim], [], [soma de `dw.fact_compra.unidades_fidelizadas` por atributo e semana, sem clientes anómalos nem linhas fora do período \[definição da vista\]],
  )]

=== A.3 Esquemas técnicos (nível da tabela)
<sec-a-3>
Uma tabela por esquema, com as contagens de 15/12/2026. Nas duas secções anteriores ficaram descritas 288 colunas; nenhuma ficou marcada como #emph[não documentado].

==== Esquema `raw`: o que cada execução extraiu das fontes
#align(center)[#table(
    columns: 4,
    align: (left,right,right,left,),
    table.header([Tabela], [Colunas], [Linhas], [Descrição \[comentário SQL\]],),
    table.hline(),
    [`raw.compra_cliente`], [7], [3~150~685], [Incremento de origem.compra\_cliente extraído em cada execução (data\_hora entre o watermark e a data de referência)],
    [`raw.desconto_semanal`], [6], [1~280~416], [Incremento de origem.desconto\_semanal (mesma janela do relatório de vendas)],
    [`raw.gtrends_interesse`], [5], [21~120], [Incremento do Google Trends extraído em cada execução: uma linha por termo x semana, valor tal como no CSV (-1 preservado). A passagem de largo (96 colunas) a longo é estrutural e não altera nenhum valor],
    [`raw.lancamento_produto_loja`], [4], [106~850], [Preço normalizado dos pares do relatório, guardado só quando o par aparece pela primeira vez (ou o preço muda). release\_date e total\_reposto\_reportado NÃO são extraídos (regra C1)],
    [`raw.loja`], [2], [129], [Versões de origem.loja: uma linha só quando a loja é nova],
    [`raw.produto`], [7], [5~577], [Versões de origem.produto: uma linha só quando o produto é novo ou mudou (caminho\_imagem não é extraído — D9)],
    [`raw.produto_marco`], [4], [5~577], [Versões das datas do PRIMEIRO evento de cada produto à data de referência (só quando mudam). Base de data\_lancamento\_ref],
    [`raw.produtos_amazon`], [8], [448~080], [Metadados dos produtos extraídos do MongoDB (título, categorias, características e detalhes, tal como estão nos documentos). Uma linha por conteúdo distinto (como ctl.ficheiro\_externo): execucao\_id = 1.ª extração. detalhes é semiestruturado: as chaves mudam de produto para produto],
    [`raw.reposicao`], [8], [939~679], [Incremento de origem.reposicao (semanas terminadas entre o watermark e a data de referência)],
    [`raw.reviews_amazon`], [7], [2~553~348], [Reviews extraídas do MongoDB em cada execução (projeção: só os campos usados). review\_id = \_id no MongoDB (user\_id|parent\_asin|timestamp); data\_hora em UTC; ocorrencias \> 1 = linha repetida no ficheiro (Q11)],
    [`raw.venda_semanal_relatorio`], [6], [1~280~416], [Incremento de origem.venda\_semanal\_relatorio (semanas terminadas)],
  )]

==== Esquema `stg`: preparação transitória
#align(center)[#table(
    columns: 4,
    align: (left,right,right,left,),
    table.header([Tabela], [Colunas], [Linhas], [Descrição \[comentário SQL\]],),
    table.hline(),
    [`stg.compra_cliente`], [9], [0], [área de preparação transitória de `fact_compra` (UNLOGGED): esvaziada (TRUNCATE) no início de cada carga dessa fonte; pode ficar com as linhas da última carga \[04\_stg.sql; main\_etl.py\]],
    [`stg.interesse_pesquisa`], [4], [0], [área de preparação transitória de `fact_interesse_pesquisa` (UNLOGGED): esvaziada (TRUNCATE) no início de cada carga dessa fonte; pode ficar com as linhas da última carga \[04\_stg.sql; main\_etl.py\]],
    [`stg.loja`], [1], [129], [área de preparação transitória de `dim_loja` (UNLOGGED): esvaziada (TRUNCATE) no início de cada carga dessa fonte; pode ficar com as linhas da última carga \[04\_stg.sql; main\_etl.py\]],
    [`stg.opiniao_atributo`], [8], [0], [área de preparação transitória de `fact_opiniao_atributo` (UNLOGGED), por termo e semana; esvaziada no início de cada carga das reviews \[12\_reviews.sql; main\_etl.py\]],
    [`stg.produto`], [10], [5~577], [área de preparação transitória de `dim_produto` (UNLOGGED): esvaziada (TRUNCATE) no início de cada carga dessa fonte; pode ficar com as linhas da última carga \[04\_stg.sql; main\_etl.py\]],
    [`stg.produtos_amazon`], [8], [0], [área de preparação transitória dos metadados de produto extraídos do MongoDB (UNLOGGED); esvaziada em cada bloco da carga das reviews \[12\_reviews.sql; main\_etl.py\]],
    [`stg.relatorio_vendas`], [10], [0], [área de preparação transitória de `fact_relatorio_vendas` (UNLOGGED): esvaziada (TRUNCATE) no início de cada carga dessa fonte; pode ficar com as linhas da última carga \[04\_stg.sql; main\_etl.py\]],
    [`stg.reposicao`], [7], [0], [área de preparação transitória de `fact_reposicao` (UNLOGGED): esvaziada (TRUNCATE) no início de cada carga dessa fonte; pode ficar com as linhas da última carga \[04\_stg.sql; main\_etl.py\]],
  )]

==== Esquema `ml`: resultados e avaliação da análise
#align(center)[#table(
    columns: 4,
    align: (left,right,right,left,),
    table.header([Tabela], [Colunas], [Linhas], [Descrição \[comentário SQL\]],),
    table.hline(),
    [`ml.antecedencia_deteccao`], [11], [5], [Deteção precoce por produto, origens de 2019 agregadas, por modelo. Alertas (aceleracao\_forte): precisão = verdadeiros positivos / alertas; cobertura = verdadeiros positivos / produtos do top-10% real. prec\_top10\_modelo = média dos cortes da precisão no top-10%. prec\_top10\_vendas\_d14 = a mesma métrica para a regra sem modelo na origem (ordenar pelos talões D1–14). antecedencia\_equivalente\_dias = menor número de dias de vendas que a regra sem modelo tem de esperar para igualar o modelo (0 = a regra já iguala na origem)],
    [`ml.avaliacao_deteccao`], [11], [76], [Métricas da deteção precoce por corte da origem móvel (só produtos com alvo conhecido). Variante \"oficial\" = lançamento à 1.ª reposição + 7 dias (é a que alimenta fact\_previsao); \"lancamento\_mais\_0\" = sensibilidade C2 (etapa deteccao). Experiência de robustez: \"retroativo\_2018\" = os modelos em 4 cortes de 2018 e as referências R\_LOGLINEAR\_D14 e R\_REGRA\_D14; \"referencia\_2019\" = as duas referências nos cortes oficiais. R\_REGRA\_D14 ordena pelos talões D1–14 (não está nas unidades do alvo: sem WAPE, sMAPE nem RMSE)],
    [`ml.comparacao_atributo`], [18], [126], [Comparação EMPARELHADA de cada modelo com o sazonal ingénuo nas mesmas linhas (termo x origem), com IC 95% por bootstrap em blocos de 4 semanas de origens. Regenerável (etapa previsao de main\_analise)],
    [`ml.comparacao_reviews`], [18], [108], [Experiência isolada (src/analise/experiencia\_reviews.py): ganho de MAE face ao sazonal ingénuo dos modelos com o sinal das reviews, emparelhado e com IC 95% por bootstrap em blocos, como ml.comparacao\_atributo. Não alimenta dim\_modelo nem fact\_previsao],
    [`ml.curva_espera_deteccao`], [4], [70], [Precisão no top-10% (média dos cortes de 2019) de uma regra sem modelo que ordena os produtos pelas unidades vendidas desde o lançamento até à origem + dias\_espera. Em 0 só usa os talões D1–14],
    [`ml.painel_par_semana`], [5], [4~521~954], [Pares produto x loja nas semanas ativas, COM ZEROS: 12 semanas a partir da segunda-feira seguinte à 1.ª reposição (C2). Unidades = talões de clientes fidelizados (sem clientes anómalos). Só semanas já terminadas na data de referência. Base do denominador (pares ativos) dos indicadores por atributo],
    [`ml.persistencia_alertas`], [9], [8], [Alertas por atributo (|z| \>= 3). Um alerta na semana s é persistente se a média do crescimento homólogo nas 4 semanas seguintes fica a \>= 1 MAD escalado da linha de base da semana s, no mesmo sentido. taxa\_base = a mesma medida nas semanas sem alerta; lift = taxa\_persistencia / taxa\_base. Só semanas com as 4 seguintes terminadas (n\_avaliaveis)],
    [`ml.robustez_deteccao`], [15], [28], [Experiência isolada (src/analise/experiencia\_robustez.py): diferença entre dois modelos de deteção precoce (média dos cortes de a menos a de b) e IC 95% por bootstrap por conglomerado (semanas de lançamento sorteadas com reposição dentro de cada corte, o mesmo sorteio para todos os modelos; percentis). Período 2018: cortes 2018-01-01/04-01/07-01/10-01, nunca usados antes; 2019: os cortes oficiais. Não alimenta fact\_previsao],
    [`ml.robustez_leitura`], [6], [7], [Regras de leitura pré-registadas (docs/ideias.md, P-04 a P-06) aplicadas a ml.robustez\_deteccao pelo código: o texto do relatório sai daqui, seja qual for o resultado],
    [`ml.sensibilidade_par_ativo`], [7], [9], [Sensibilidade da definição de par ativo (C2): desfasamento 0/7/14 dias x 8/12/16 semanas. Cobertura = unidades dos talões dentro das janelas / total; correlação do log da intensidade (atributo x semana) com a definição base (7 dias, 12 semanas); MAE do sazonal ingénuo a 1 semana em 2019 (categorias)],
    [`ml.variaveis_produto_d14`], [25], [5~577], [Variáveis de cada produto conhecidas em D+14 (origem = lançamento + 14 dias) e alvo (unidades fidelizadas de D+14 a D+83, todas as lojas). Sem preço, release\_date nem pertença ao relatório de vendas (C1)],
  )]

==== Esquema `ctl`: controlo, qualidade e linhagem
#align(center)[#table(
    columns: 4,
    align: (left,right,right,left,),
    table.header([Tabela], [Colunas], [Linhas], [Descrição \[comentário SQL\]],),
    table.hline(),
    [`ctl.erro`], [7], [0], [Erros técnicos (ligações, exceções); erros de DADOS vão para ctl.quarentena],
    [`ctl.execucao`], [13], [115], [Uma linha por execução de uma etapa do ETL ou da análise],
    [`ctl.ficheiro_externo`], [11], [1], [Versões dos ficheiros externos lidos pelo ETL (uma linha por conteúdo distinto, identificado pelo SHA-256), com a cópia datada em data/landing. Um ficheiro igual não volta a ser copiado],
    [`ctl.quarentena`], [12], [14~631], [Registos rejeitados ou sinalizados, com o registo original em JSON para revisão],
    [`ctl.quarentena_detecao`], [4], [33~858], [Histórico das validações: uma linha por (problema, execução que o detetou). O registo original fica uma única vez em ctl.quarentena],
    [`ctl.regra_qualidade`], [5], [13], [Catálogo das regras de qualidade aplicadas pelo ETL (problemas conhecidos das fontes)],
    [`ctl.script_sql`], [4], [18], [Ficheiros database/dw\/\*.sql aplicados a este DW (permite acrescentar fases sem recriar o DW)],
    [`ctl.watermark`], [5], [9], [Última data de negócio carregada por fonte (carga incremental simulada; NÃO é CDC)],
  )]

#include "repositorio/A_aditividade.typ"

] <anexo-a>
]
