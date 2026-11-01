"""Monta o relatório consolidado provisório (Markdown único → HTML → PDF; e DOCX). Só lê os capítulos e anexos."""
import re, pathlib, subprocess, json
R = pathlib.Path(__file__).resolve().parents[1]          # docs/relatorio
M = R / 'montagem'
CAPS = ['cap1_introducao','cap2_viabilidade','cap3_planeamento','cap4_requisitos','cap5_sistemas_de_dados',
        'cap6_integracao','cap7_visualizacao_analise','cap8_construcao_validacao','cap9_analise_critica','cap10_conclusao']
ANEXOS = ['A_dicionario_dados','B_mapeamentos_fonte_destino','C_regras_qualidade','D_diagramas_bpmn','E_testes_aceitacao',
          'F_auditoria_validacao','G_resultados_completos','H_guia_instalacao','I_inventario_scripts']
PAISAGEM = {'A_dicionario_dados','G_resultados_completos','D_diagramas_bpmn'}

def limpar_estado(t):
    # retira as linhas de estado ("> **Aprovado…", "> **Em revisão…") a seguir ao título
    return re.sub(r'\n> \*\*(Aprovad|Em revisão|Proposta)[^\n]*(\n>[^\n]*)*', '', t, count=1)

def tirar_referencias_do_capitulo(t):
    m = re.search(r'\n(---\s*\n+)?### (Referências usadas neste capítulo|Fontes usadas neste capítulo|Fontes utilizadas neste capítulo)[^\n]*\n', t)
    return t[:m.start()] + '\n' if m else t

def embutir_figuras(t):
    def sub(m):
        num, titulo, ficheiro, resto = m.group(1), m.group(2), m.group(3), m.group(4) or ''
        png = re.sub(r'\.(bpmn|mmd)$', '.png', ficheiro)
        resto = re.sub(r'^\s*/\s*`?\.png`?\)?', '', resto).lstrip(').').strip()
        cap = f'**Figura {num} — {titulo}**' + (f'. {resto}' if resto else '')
        return f'\n::: {{.figura}}\n![](../{png})\n\n{cap}\n:::\n'
    return re.sub(r'^\*\*Figura (\d+\.\d+) — (.+?)\*\* \(`(figuras/[^`]+)`(?: / `\.png`)?\)\.?(.*)$', sub, t, flags=re.M)

partes = []
partes.append((M/'01_resumos.md').read_text(encoding='utf-8'))
partes.append('# Índice {.unnumbered .sem-numero #indice}\n\nZZINDICEZZ\n\n# Lista de figuras {.unnumbered .sem-numero}\n\nZZFIGURASZZ\n\n# Lista de tabelas {.unnumbered .sem-numero}\n\nZZTABELASZZ\n')
partes.append((M/'02_siglas.md').read_text(encoding='utf-8'))
for c in CAPS:
    t = (R/f'{c}.md').read_text(encoding='utf-8')
    t = embutir_figuras(tirar_referencias_do_capitulo(limpar_estado(t)))
    partes.append(t)
bib = (R/'bibliografia.md').read_text(encoding='utf-8').split('\n---\n')[0]
bib = limpar_estado(bib).replace('# Referências', '# Referências {.unnumbered .sem-numero .referencias}', 1)
partes.append(bib)
idx = limpar_estado((R/'anexos'/'00_indice_anexos.md').read_text(encoding='utf-8'))
idx = idx.replace('# Anexos — índice e materiais do repositório', '# Anexos {.unnumbered .sem-numero}', 1)
partes.append(idx)
for a in ANEXOS:
    t = limpar_estado((R/'anexos'/f'{a}.md').read_text(encoding='utf-8'))
    t = t.replace('](../figuras/', '](../figuras/')
    t = re.sub(r'^# (Anexo [A-I] — [^\n]*)$', r'# \1 {.anexo}', t, count=1, flags=re.M)
    if a in PAISAGEM:
        extra = ' .bpmn' if a == 'D_diagramas_bpmn' else ''
        t = '::: {.paisagem' + extra + '}\n' + t + '\n:::\n'
    partes.append(t)
md = '\n\n'.join(partes)
(M/'relatorio_consolidado.md').write_text(md, encoding='utf-8')
print('md', len(md))
