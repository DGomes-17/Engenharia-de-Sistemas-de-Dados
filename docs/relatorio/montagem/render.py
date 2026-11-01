"""HTML → PDF (Chromium), com índice, lista de figuras e de tabelas paginados (duas passagens). Só lê os ficheiros de montagem."""
import re, subprocess, html, pathlib
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
M = pathlib.Path(__file__).resolve().parent
base = (M/'corpo.html').read_text(encoding='utf-8')
import re as _r
def _agrupar(m):
    linhas = m.group(2).count('<tr')
    cls = 'bloco-tabela' if linhas <= 22 else 'bloco-tabela-longa'
    return f'<div class="{cls}">' + m.group(1) + m.group(2) + '</div>'
base = _r.sub(r'(<p><strong>Tabela (?:(?!</p>).)*</p>\s*)(<table.*?</table>)', _agrupar, base, flags=_r.S)
def _agrupar_h4(m):
    return ('<div class="bloco-tabela">' if m.group(0).count('<tr') <= 22 else '<div class="bloco-tabela-longa">') + m.group(0) + '</div>'
base = _r.sub(r'<h4[^>]*>(?:(?!</h4>).)*</h4>\s*(?:<p>(?:(?!</p>).)*</p>\s*){0,3}<table.*?</table>', _agrupar_h4, base, flags=_r.S)
heads = re.findall(r'<h([12])([^>]*)>(.*?)</h\1>', base, flags=re.S)
def texto(h): return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', h)).split())
entradas = [(int(l), texto(h)) for l, a, h in heads if texto(h) not in ('Índice',)]
FOOT = '<div style="font-size:8pt;width:100%;text-align:center;color:#555;font-family:Liberation Sans,Arial"><span class="pageNumber"></span></div>'
HEAD = '<div style="font-size:7.5pt;width:100%;text-align:right;color:#888;padding-right:14mm;font-family:Liberation Sans,Arial">Nuna Lie — Deteção precoce de tendências e previsão da procura · versão provisória</div>'
def pdf(html_path, out, header=True):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto(html_path.as_uri()); pg.wait_for_load_state('networkidle')
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True, outline=True, tagged=True,
               display_header_footer=header, header_template=HEAD if header else '<span></span>', footer_template=FOOT if header else '<span></span>')
        b.close()
def paginas_titulos(pdfp):
    r = PdfReader(str(pdfp)); res = {}
    def walk(o):
        for it in o:
            if isinstance(it, list): walk(it)
            else:
                t = ''.join(it.title.split()); 
                if t not in res: res[t] = r.get_destination_page_number(it) + 1
    walk(r.outline); return res, len(r.pages)
def paginas_legendas(pdfp, inicio):
    txt = subprocess.run(['pdftotext', '-layout', str(pdfp), '-'], capture_output=True, text=True).stdout.split('\f')
    figs = re.findall(r'<strong>(Figura \d+\.\d+ — .*?)</strong>', base, flags=re.S)
    tabs = re.findall(r'<strong>(Tabela [A-Z0-9]+\.\d+ — .*?)</strong>', base, flags=re.S)
    def pag(lab):
        chave = texto(lab).split(' — ')[0] + ' —'
        for i in range(inicio, len(txt)):
            if re.search(re.escape(chave).replace('\\ ', r'\s+'), txt[i]): return i + 1
        return '?'
    return [(texto(f), pag(f)) for f in figs], [(texto(t), pag(t)) for t in tabs]
def lin(t, n, cls): return f'<p class="toc-linha {cls}"><span class="t">{html.escape(t)}</span><span class="p"></span><span class="n">{n}</span></p>'
corpo = base; pags = {}; figs = []; tabs = []
for passagem in range(3):
    ind = ''.join(lin(t, pags.get(''.join(t.split()), '00'), f'toc-l{l}') for l, t in entradas)
    lf = ''.join(lin(t, n, 'toc-l2') for t, n in figs) or ''.join(lin(texto(f), '00', 'toc-l2') for f in re.findall(r'<strong>(Figura \d+\.\d+ — .*?)</strong>', base, flags=re.S))
    lt = ''.join(lin(t, n, 'toc-l2') for t, n in tabs) or ''.join(lin(texto(f), '00', 'toc-l2') for f in re.findall(r'<strong>(Tabela [A-Z0-9]+\.\d+ — .*?)</strong>', base, flags=re.S))
    import re as _re
    corpo = _re.sub(r'<p>\s*ZZINDICEZZ\s*</p>', lambda m: ind, base); corpo = _re.sub(r'<p>\s*ZZFIGURASZZ\s*</p>', lambda m: lf, corpo); corpo = _re.sub(r'<p>\s*ZZTABELASZZ\s*</p>', lambda m: lt, corpo)
    assert 'ZZ' not in corpo
    (M/'corpo_final.html').write_text(corpo, encoding='utf-8')
    pdf(M/'corpo_final.html', M/'corpo.pdf')
    pags, n = paginas_titulos(M/'corpo.pdf')
    inicio = pags.get('Listadesiglasecódigos', 1)
    figs, tabs = paginas_legendas(M/'corpo.pdf', inicio)
    print('passagem', passagem, 'páginas', n)
pdf(M/'capa.html', M/'capa.pdf', header=False)
w = PdfWriter()
for f in ['capa.pdf', 'corpo.pdf']:
    for p in PdfReader(str(M/f)).pages: w.add_page(p)
w.write(str(M/'relatorio_consolidado_provisorio.pdf'))
falta = [t for l, t in entradas if ''.join(t.split()) not in pags]
print('títulos sem página:', falta[:10]); print('legendas sem página:', [t for t, n in figs + tabs if n == '?'][:10])
print('figuras', len(figs), 'tabelas', len(tabs))
