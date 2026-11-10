# Fase D — Relatório da verificação da versão consolidada provisória

**Data:** 01/11/2026 · **Estado:** versão provisória, **não pronta para entrega**. Falta a revisão do grupo, o preenchimento da capa e a aplicação do modelo oficial do docente, que ainda não foi recebido.

## 1. Ficheiros produzidos

| Ficheiro | Descrição |
|---|---|
| `relatorio_consolidado_provisorio.pdf` | versão paginada: A4, capa + 176 páginas numeradas; anexos A, D e G em paisagem |
| `relatorio_consolidado_provisorio.docx` | mesma fonte, para aplicar o modelo do docente (índice como campo do Word, a atualizar ao abrir) |
| `relatorio_consolidado.md` | fonte única montada a partir dos capítulos, da bibliografia e dos anexos aprovados (não editar: é gerada) |
| `montar.py`, `render.py`, `estilo.css`, `00_capa.html`, `01_resumos.md`, `02_siglas.md` | montagem reprodutível; só leem os ficheiros aprovados |

**Nota de 10/11/2026 (decisão D-06):** o PDF e o DOCX deixaram de estar no Git. A versão de 01/11 está publicada como *release* [`v0.1-relatorio-provisorio`](https://github.com/DGomes-17/Engenharia-de-Sistemas-de-Dados/releases/tag/v0.1-relatorio-provisorio). As versões novas geram-se localmente com `render.py` e ficam fora do Git (`.gitignore`).

**Organização sem modelo do docente:** não foram inventados requisitos de formatação. Foi usada uma apresentação académica neutra: A4, serifa no texto, títulos numerados como nos capítulos, cada capítulo e cada anexo numa página nova.

## 2. Estrutura e paginação

| Parte | Página (numeração do corpo) |
|---|---|
| Capa (sem número; campos por preencher: n.º do grupo, nomes, números, data) | — |
| Resumo / Abstract (com palavras-chave) | 1 / 2 |
| Índice (3 páginas), lista de figuras, lista de tabelas | 3, 6, 7 |
| Lista de siglas e códigos | 10 |
| Capítulos 1 a 10 | 11, 16, 23, 31, 41, 55, 71, 93, 103, 110 |
| Referências (lista única, APA 7) | 113 |
| Anexos (organização, material só no repositório, privacidade) | 115 |
| Anexos A a I | 117, 144, 146, 148, 152, 155, 159, 169, 174 |

O índice, a lista de figuras (18) e a lista de tabelas (108: 82 nos capítulos e 26 nos anexos) foram paginados automaticamente, com três passagens até as páginas estabilizarem. Todos os títulos e legendas foram encontrados no PDF. O PDF tem marcadores de navegação.

## 3. Verificações feitas

| Verificação | Método | Resultado |
|---|---|---|
| Capítulos e anexos completos | montagem a partir dos 10 capítulos, da bibliografia e dos 9 anexos aprovados; os cabeçalhos de estado e as listas "Referências usadas neste capítulo" foram retirados | sem placeholders, estados de revisão nem listas de referências por capítulo no PDF |
| Figuras incorporadas | 18 figuras numeradas, com legenda; 3 BPMN repetidos no Anexo D | todas as imagens incorporadas (PDF e DOCX) |
| BPMN legíveis | Anexo D em paisagem, um diagrama por página, à largura útil da página; inspeção da página D.1 a 70 ppp | tarefas, eventos e anotações legíveis. No Capítulo 6, as Figuras 6.2–6.4 ficam mais pequenas (duas por página) e remetem para o Anexo D |
| Conteúdo cortado | posição de todos os carateres e imagens em todas as páginas | nenhum fora das margens |
| Páginas vazias | páginas sem imagem e com menos de 250 carateres | só a página 16 do corpo (fim do Capítulo 1: duas linhas de lista antes do Capítulo 2, que começa em página nova). Não há páginas em branco |
| Tabelas grandes | Anexos A e G em paisagem, letra de 7,6 pt, cabeçalhos repetidos nas mudanças de página; legendas e tabelas curtas (≤ 22 linhas) mantidas juntas | legíveis; os códigos dos modelos já não se partem; não há legendas isoladas no fim de página nas tabelas verificadas |
| Identificadores e credenciais | pesquisa no texto do PDF | 0 ocorrências dos identificadores dos 3 clientes anómalos, de palavras-passe e do email do administrador |
| Referências cruzadas | as remissões "Tabela X.Y", "Figura X.Y" e "Anexo X" são textuais e foram verificadas na Fase A; a numeração final coincide | sem referências quebradas |

## 4. Limitações conhecidas da versão provisória

- **Referências cruzadas sem hiperligação.** No PDF, "Tabela 7.9" ou "Anexo G" são texto, sem ligação. O índice e os marcadores do PDF são navegáveis.
- **Fim de página.** Algumas tabelas longas (> 22 linhas) continuam na página seguinte, com o cabeçalho repetido. Também há espaços em branco no fim de algumas páginas do Anexo A, porque as tabelas curtas não se partem.
- **Figuras do Capítulo 7.** As capturas dos dashboards (7.3–7.8) ocupam cerca de uma página cada, reduzidas a partir do Metabase, e o texto mais pequeno dos ecrãs fica pouco legível em papel. As versões completas estão em `figuras/`.
- **DOCX.** Gerado diretamente da fonte, sem estilos próprios: serve de base para aplicar o modelo oficial do docente. O índice é um campo do Word, que tem de ser atualizado ao abrir. Os anexos não ficam em paisagem no DOCX.
- **Capa.** Por preencher: número do grupo, nomes, números de aluno e data de entrega.
- **Revisão humana.** A verificação foi automática e por amostragem visual (cerca de 70 páginas inspecionadas em miniatura; BPMN e Anexo A em resolução maior). Não substitui uma leitura completa pelo grupo.
