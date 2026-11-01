# Fase C — registo das correções (revisão de 01/11/2026)

Correções de redação e de documentação. Nenhum código, base de dados, modelo ou dashboard foi alterado. As bases temporárias da validação de ponta a ponta continuam guardadas.

| # | Pedido | Correção feita |
|---|---|---|
| 1 | Anexo H: ordem de arranque | Confirmado no `docker-compose.yml`: há 3 serviços (`postgres_origem`, `postgres_dw`, `metabase`), sem perfis. Por isso, o `up -d` do passo 2 do README arranca também o Metabase, antes de existir a base `metabase_app`. `configurar_metabase.py` recusa correr se os 14 objetos do `dw` não existirem e indica `up -d metabase` como passo seguinte. **O guia passou a usar:** `up -d postgres_origem postgres_dw`; depois as cargas e a análise; depois `configurar_metabase`, `up -d metabase` e `provisionar`. O README tem a mesma ordem incorreta: a correção documental está proposta no Anexo H (H.4), mas **não foi aplicada** ao README |
| 2 | Anexo H: PowerShell e previsão | Ativação com `.\.venv\Scripts\Activate.ps1`. A etapa `previsao` deixou de ser um passo obrigatório, porque `--etapa todas` já a inclui; fica uma nota a explicar o comando do README |
| 3 | Anexo H: segurança | Verificação normal só com a bateria rápida. `python -m pytest`, `-m lento`, `-m completo`, `--recriar` e `down -v` passaram para uma secção própria de comandos longos ou destrutivos (H.5). Para parar, `docker compose … stop`, que mantém os volumes |
| 4 | Anexo D: ligações | As imagens são ficheiros locais, referidos por caminho relativo (`../figuras/…`), com o caminho completo no repositório indicado em texto. O endereço `claude.ai/figuras/…` era só o visualizador a resolver o caminho relativo. Na montagem, as três imagens são incorporadas, uma por página |
| 5 | Anexo F: âmbito da comparação através do Metabase | Explicitado que a comparação com o DW do grupo cobriu só os 14 objetos autorizados do `dw` (factos analíticos e vistas), e que o papel de leitura não acede a `raw`, `stg`, `ml`, `ctl` nem aos factos de talões, relatório e reposições. A diferença do ETS ficou com o valor da auditoria: somas do nível atributo ≤ 0,35 |
| 6 | Anexo G: ressalva sobre o período posterior | Ressalva explícita no início do anexo e nota por baixo das Tabelas G.6–G.8: os IC desse período (1 ou 2 blocos de *bootstrap*) não permitem conclusões inferenciais fiáveis. **Também corrigido:** o texto dizia que o DW do grupo era "igual nos resultados", mas as tabelas `ml` nunca foram comparadas diretamente com o DW do grupo; agora indica só o que a auditoria comparou (`fact_previsao`) |
| 7 | Separação dos anexos | Confirmado: 9 ficheiros individuais, cada um com um único título de nível 1, mais o índice. O índice diz que cada anexo começa numa página nova na montagem |
| — | Coerência adicional | O Anexo A e o Anexo E deixaram de afirmar, sem âmbito, que as contagens são iguais às do DW do grupo; ficou o âmbito real da auditoria. O Capítulo 8 (8.6) passou a referir que o Anexo H corrige a ordem de arranque |

## Confirmações

- **Identificadores e credenciais:** a pesquisa nos anexos, no material do repositório, nos capítulos, na bibliografia e na revisão da Fase A não encontrou os identificadores dos três clientes anómalos, palavras-passe, o email do administrador nem atribuições `PASSWORD=` com valores.
- **Ficheiros de resultados:** existem em `docs/relatorio/anexos/repositorio/G_avaliacao_deteccao.csv` (41 linhas: cabeçalho + 40) e `docs/relatorio/anexos/repositorio/G_comparacao_atributo.csv` (127 linhas: cabeçalho + 126).
- **Remissões nos capítulos:** A (Cap. 5, 2 ocorrências), B, C, D (Cap. 6), G (Cap. 7), E, F, H, I (Cap. 8) e a lista dos nove anexos (Cap. 1, §1.6). Todas apontam para anexos existentes, com o conteúdo indicado.
- **Repositório:** mantém-se com acesso controlado. Não deve ser publicado abertamente sem revisão de privacidade e das condições de utilização do Visuelle 2.0 (índice dos anexos).

## 2.ª ronda de correções (01/11/2026, 11:26)

| # | Pedido | Correção feita |
|---|---|---|
| 1 | Anexo A: unicidade de restrições compostas | O dicionário passou a ler as colunas de cada restrição. As colunas de chaves e restrições `UNIQUE` compostas aparecem como "PK composta (com …)" ou "único em conjunto com …": por exemplo, `dim_atributo.tipo`/`valor` e `dim_modelo.codigo`/`nivel`/`versao`, conforme `UNIQUE (tipo, valor)` e `UNIQUE (codigo, nivel, versao)` no DDL |
| 2 | Anexo A: domínios `CHECK` cortados | Condições completas, sem o corte de 80 carateres; as listas de valores são resumidas como `IN (…)`; as restrições que envolvem várias colunas são assinaladas (por exemplo, `indice_interesse`, `desconto`, `percentil_previsto`) |
| 3 | Anexo A: pseudonimização | Os identificadores de cliente são descritos como pseudonimizados. Quando o comentário SQL original diz "anonimizado" (`origem.cliente`, `fact_compra.cliente_id`), isso é assinalado |
| 4 | Anexo A: chaves naturais e substitutas | `produto_id` e `loja_id`: **chave natural** (origem e dimensões). `produto_key`, `loja_key`, `atributo_key` e `modelo_key`: **chave substituta**. Nos factos, as `_key` são descritas como substitutas obtidas por junção pela chave natural |
| 5 | Anexo E: 24 testes da Fase 3 | 20 rápidos (17 na aprovação da fase + 3 de retoma, I75) e 4 `completo` |
| 6 | Anexo E: contagem no ambiente de desenvolvimento | 198 aprovados + 2 ignorados + 1 falhado = 201. O nome dos ignorados não ficou registado; a atribuição aos 2 testes do Metabase é declarada como inferência, a partir da folha "Testes" e do código |
| 7 | Anexo E: contagens intermédias | Explicitado que refletem o estado na aprovação de cada fase, antes dos 3 testes I75 (198 → 201) |
| 8 | Anexo H e README | Secção "Utilização" do `README.md` atualizada (só documental): PostgreSQL primeiro e Metabase depois de `configurar_metabase`, `Activate.ps1`, previsão incluída em `--etapa todas`, bateria rápida separada dos comandos destrutivos, `stop`. O Anexo H e o Capítulo 8 (8.6) foram alinhados |
| 9 | Testes rápidos e idempotência | Os testes rápidos não escrevem na origem. Os 4 testes de idempotência não são estritamente só de leitura: criam registos técnicos no DW principal (Anexo H, README) |
| 10 | Versão Python | 3.14 é a versão testada; 3.10 é só o mínimo declarado, não testado (Anexo H, README) |
