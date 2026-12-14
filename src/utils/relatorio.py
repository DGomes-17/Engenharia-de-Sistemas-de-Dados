"""Compilar, verificar e empacotar o relatório em Typst (ADR-0022).

Comandos:
* `compilar`: gera `docs/relatorio/build/relatorio.pdf`. Se faltar o logótipo do modelo, compila uma cópia em
  `build/fonte/` com um logótipo substituto (o substituto nunca fica fora de `build/`, que não vai para o Git).
* `verificar`: compila e verifica:
  - avisos e erros do Typst;
  - remissões por ligar («Tabela 4.3» em texto);
  - citações sem referência;
  - regras de escrita («garantir», «assegurar») e voz do grupo (nada atribui trabalho a uma pessoa);
  - carateres sem glifo na Carlito;
  - número de páginas e tamanho do PDF (≤ 15 MB, com as etiquetas de acessibilidade, que ocupam cerca de 4 MB);
  - binários do modelo (fontes e logótipo verdadeiros).
* `empacotar`: zip para carregar num projeto web **novo** em typst.app (nunca no projeto do colega).
* `comparar-web`: CRC32 dos ficheiros do modelo face aos registados no ADR-0022.

O executável do Typst vem da variável de ambiente `TYPST` ou, sem ela, do PATH.

Uso: `python -m src.utils.relatorio {compilar,verificar,empacotar,comparar-web}`.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RELATORIO = RAIZ / "docs" / "relatorio"
BUILD = RELATORIO / "build"
PRINCIPAL = "main.typ"

# Modelo do docente, tal como veio do projeto web (ADR-0022): SHA-256 e CRC32.
MODELO = {
    "main.typ": ("e2041dea64326ac70b3de6a48ce3e654b5c0695c125c89018746e4ea513b6785", "274af0e9"),
    "cover.typ": ("5cde38216c4dbf7adc2128764691fe6014f31db0723ab28f74eca128124c9ba9", "e9cb87ed"),
    "template.typ": ("189030ec58a457ba1b8cc8aff839571262c431f614569c35ab16e675c4f37304", "c3c1843f"),
}
MODELO_ALTERAVEL = {"main.typ"}        # só se acrescentam os #include e as regras próprias
FONTES = {
    "fonts/Carlito-Regular.ttf": "b2f923b3",
    "fonts/Carlito-Bold.ttf": "05e45174",
    "fonts/Carlito-Italic.ttf": "0b3f17de",
    "fonts/Carlito-BoldItalic.ttf": "c2401a81",
}
LOGOTIPO = "images/uminho.png"
LOGOTIPO_CRC32 = "49a3054e"             # do ESD.zip do projeto web, chegado a 11/12/2026
MARCA_SUBSTITUTO = b"zaza-substituto-do-logotipo"
# 15 MB e não 10: o PDF etiquetado (acessível) do Typst tem cerca de 4 MB de estrutura (StructElem); sem etiquetas
# (--no-pdf-tags) teria cerca de 6,7 MB. Decisão do utilizador a 11/12/2026: manter as etiquetas.
LIMITE_PDF = 15 * 1024 * 1024
PASTAS_FONTE = ("capitulos", "anexos")
# O que o Typst pode ler ao compilar (figuras desenhadas em .typ, dados em .csv, imagens e fontes); a cópia com o
# logótipo substituto leva tudo isto, de todas as pastas menos as de saída e de trabalho.
EXTENSOES_LIDAS = (".typ", ".png", ".jpg", ".jpeg", ".svg", ".csv", ".json", ".ttf", ".otf")
PASTAS_IGNORADAS = ("build", "montagem")
# Com só as fontes do modelo (como na web), o template.typ do modelo do docente pede a Calibri antes da Carlito e o Typst avisa que
# a Calibri não existe. O aviso é do modelo, que não se altera, e a Carlito tem as mesmas métricas.
RE_AVISO_DO_MODELO = re.compile(r"template\.typ:\d+:\d+: warning: unknown font family: calibri$")
PALAVRAS_PROIBIDAS = re.compile(r"\b(garant|assegur)\w*", re.IGNORECASE)
# Voz do grupo (regra do grupo de 14/12/2026): o trabalho é da equipa. Nenhum texto atribui contribuições a uma
# pessoa nem diz que alguém não contribuiu. Os nomes só aparecem na lista de autores (capa e linha da equipa).
RE_ATRIBUICAO = re.compile(r"\b(?:um só (?:membro|responsável)|uma só pessoa|não contribu\w*|faz(?:ia)? todo o trabalho"
                           r"|defende sozinh\w*|Diogo Borges|Diogo Gomes|Tiago Mendes|Hugo Martins|Sérgio Carvalho)",
                           re.IGNORECASE)
FICHEIROS_COM_AUTORES = ("main.typ", "cover.typ")
LINHA_DA_EQUIPA = "[Equipa do projeto]"
CODIGO = "\x00"                         # marca do código em linha, no texto sem código
# Remissão em texto simples. Não conta a que aponta para outro documento («secção 3 de `docs/…`»).
RE_REMISSAO_TEXTO = re.compile(r"\b(Tabelas?|Figuras?|[Ss]ecç(?:ão|ões)|Capítulos?|Cap\.|Anexos?)\s+((?:\d+|[A-I])"
                               r"(?:\.\d+)*)\b(?!\s+(?:de|do|da)\s+" + CODIGO + ")")
ANO = r"(?:(?:19|20)\d\d[a-z]?|s\.d\.(?:-[a-z])?)"
RE_CITACAO_PARENTESES = re.compile(r"\(([^()]*?" + ANO + r")\)")
RE_PARTE_CITACAO = re.compile(r"^([A-ZÀ-Ý][^,\d]*?),\s*(" + ANO + r")$")
RE_LINHA_DE_CODIGO = re.compile(r"^\s*(#(?:set|show|import|heading|let)\b|#\[\s*$|\]\s*$|//)")
RE_CITACAO_NARRATIVA = re.compile(r"((?:[A-ZÀ-Ý][\w.-]*\s+)*?[A-ZÀ-Ý][\w.-]*(?:\s+et\s+al\.)?"
                                  r"(?:\s+(?:e|&)\s+[A-ZÀ-Ý][\w-]*)?)\s+\((" + ANO + r")\)")


def crc32(dados: bytes) -> str:
    return format(zlib.crc32(dados) & 0xFFFFFFFF, "08x")


def executavel_typst() -> str:
    caminho = os.environ.get("TYPST") or shutil.which("typst")
    if not caminho:
        raise SystemExit("ERRO: typst não encontrado. Indique o caminho na variável de ambiente TYPST.")
    return caminho


# ------------------------------------------------------------------------------------------------- binários

def png_substituto() -> bytes:
    """PNG cinzento de 1×1 com uma marca no texto, para compilar sem o logótipo verdadeiro."""
    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", ihdr) + bloco(b"tEXt", b"Comment\x00" + MARCA_SUBSTITUTO)
            + bloco(b"IDAT", zlib.compress(b"\x00\x80")) + bloco(b"IEND", b""))


def binarios_em_falta(relatorio: Path) -> list[str]:
    """Fontes e logótipo do modelo que faltam, que não são os do projeto web ou que são o substituto."""
    falta = []
    for nome, esperado in FONTES.items():
        p = relatorio / nome
        if not p.exists():
            falta.append(f"{nome}: em falta")
        elif crc32(p.read_bytes()) != esperado:
            falta.append(f"{nome}: CRC32 {crc32(p.read_bytes())}, esperado {esperado}")
    logo = relatorio / LOGOTIPO
    if not logo.exists():
        falta.append(f"{LOGOTIPO}: em falta")
    elif MARCA_SUBSTITUTO in logo.read_bytes():
        falta.append(f"{LOGOTIPO}: é o substituto, não o do modelo")
    elif crc32(logo.read_bytes()) != LOGOTIPO_CRC32:
        falta.append(f"{LOGOTIPO}: CRC32 {crc32(logo.read_bytes())}, esperado {LOGOTIPO_CRC32}")
    return falta


def ficheiros_lidos(relatorio: Path) -> list[Path]:
    """Ficheiros que o Typst pode ler ao compilar, relativos à pasta do relatório (sem as pastas de saída e de trabalho)."""
    return sorted(p.relative_to(relatorio) for p in relatorio.rglob("*")
                  if p.is_file() and p.relative_to(relatorio).parts[0] not in PASTAS_IGNORADAS
                  and p.suffix.lower() in EXTENSOES_LIDAS)


def preparar_fonte(relatorio: Path, build: Path) -> Path:
    """Pasta a compilar: a do relatório, ou uma cópia em build/fonte com o logótipo substituto se faltar o verdadeiro.

    A cópia atualiza-se ficheiro a ficheiro, sem apagar pastas: no OneDrive, apagar uma pasta sincronizada pode
    falhar com «Acesso negado».
    """
    if (relatorio / LOGOTIPO).exists():
        return relatorio
    copia = build / "fonte"
    copiados = set()

    def copiar(origem: Path, destino: Path) -> None:
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origem, destino)
        copiados.add(destino)

    for rel in ficheiros_lidos(relatorio):
        copiar(relatorio / rel, copia / rel)
    (copia / "images").mkdir(parents=True, exist_ok=True)
    (copia / LOGOTIPO).write_bytes(png_substituto())
    copiados.add(copia / LOGOTIPO)
    for p in copia.rglob("*"):
        if p.is_file() and p not in copiados:
            p.unlink()
    return copia


# ------------------------------------------------------------------------------------------------- compilar

@dataclass
class Compilacao:
    codigo: int
    pdf: Path
    avisos: list = field(default_factory=list)
    erros: list = field(default_factory=list)
    substituto: bool = False


def compilar(relatorio: Path = RELATORIO, pdf: Path | None = None, *, so_fontes_do_modelo: bool = False,
             build: Path | None = None) -> Compilacao:
    """Compila o relatório. `build` dá uma pasta própria (várias compilações em paralelo não se pisam)."""
    build = build or relatorio / "build"
    build.mkdir(parents=True, exist_ok=True)
    pdf = pdf or build / "relatorio.pdf"
    fonte = preparar_fonte(relatorio, build)
    cmd = [executavel_typst(), "compile", "--root", str(fonte), "--diagnostic-format", "short"]
    if (fonte / "fonts").exists():
        cmd += ["--font-path", str(fonte / "fonts")]
    if so_fontes_do_modelo:
        cmd += ["--ignore-system-fonts"]
    cmd += [str(fonte / PRINCIPAL), str(pdf)]
    r = subprocess.run(cmd, capture_output=True)
    saida = r.stderr.decode("utf-8", errors="replace").replace(str(fonte), "docs/relatorio")
    linhas = [x for x in saida.splitlines() if x.strip()]
    return Compilacao(r.returncode, pdf, avisos=[x for x in linhas if ": warning:" in x],
                      erros=[x for x in linhas if ": error:" in x], substituto=fonte != relatorio)


def avisos_por_resolver(avisos: list[str], so_fontes_do_modelo: bool) -> list[str]:
    """Avisos do Typst que contam: sem o da Calibri do template.typ quando se compila só com as fontes do modelo."""
    return [a for a in avisos if not (so_fontes_do_modelo and RE_AVISO_DO_MODELO.search(a.strip()))]


def paginas_pdf(pdf: Path) -> int | None:
    """Número de páginas lido do dicionário /Pages do PDF (sem bibliotecas de PDF)."""
    contagens = [int(n) for n in re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", pdf.read_bytes())]
    return max(contagens) if contagens else None


# ------------------------------------------------------------------------------------------------- texto

def texto_sem_codigo(typ: str) -> str:
    """Tira os comentários, os blocos e trechos de código, as chamadas #ref/#link e os escapes do Typst."""
    t = re.sub(r"```.*?```", " ", typ, flags=re.S)
    t = re.sub(r"`[^`\n]*`", CODIGO, t)
    t = re.sub(r"(?m)^\s*//.*$", "", t)
    t = re.sub(r"#(?:ref|link)\(<[^>]+>[^)]*\)(?:\[[^\]]*\])?;?", " REF ", t)
    t = re.sub(r"\\(.)", r"\1", t)
    return t


def texto_simples(typ: str) -> str:
    """Texto legível: sem código e sem as funções de ênfase do Typst (#emph[…], #strong[…])."""
    t = texto_sem_codigo(typ)
    for _ in range(3):
        t = re.sub(r"#(?:emph|strong|sub|super|underline)\[([^\[\]]*)\]", r"\1", t)
    return t


def remissoes_por_ligar(typ: str) -> list[str]:
    return [f"{m.group(1)} {m.group(2)}" for m in RE_REMISSAO_TEXTO.finditer(texto_sem_codigo(typ))]


def palavras_proibidas(typ: str) -> list[str]:
    return [m.group(0) for m in PALAVRAS_PROIBIDAS.finditer(texto_sem_codigo(typ))]


def atribuicoes_individuais(typ: str, ficheiro: str) -> list[str]:
    """Frases que atribuem trabalho a uma pessoa (voz do grupo). A lista de autores é permitida."""
    if ficheiro in FICHEIROS_COM_AUTORES:
        return []
    return [m.group(0) for linha in typ.splitlines() if LINHA_DA_EQUIPA not in linha
            for m in RE_ATRIBUICAO.finditer(linha)]


def primeiro_autor(autor: str) -> str:
    """Primeiro autor, sem o ponto final («Docker Inc.» e «Docker Inc» são o mesmo autor)."""
    return re.split(r"\s+(?:&|e|et al\.)(?:\s|$)|,", autor.strip(), maxsplit=1)[0].strip().rstrip(".")


def citacoes(texto: str) -> list[tuple[str, str]]:
    """Citações autor-data, entre parênteses («(Kimball & Ross, 2013)») e narrativas («Kimball e Ross (2013)»)."""
    encontradas = []
    for m in RE_CITACAO_PARENTESES.finditer(texto):
        for parte in m.group(1).split(";"):
            mp = RE_PARTE_CITACAO.match(parte.strip())
            if mp:
                encontradas.append((mp.group(1).strip(), mp.group(2)))
    for m in RE_CITACAO_NARRATIVA.finditer(texto):
        encontradas.append((m.group(1).strip(), m.group(2)))
    return encontradas


def entradas_referencias(texto: str) -> list[tuple[str, str]]:
    """(autor, ano) de cada entrada da lista de referências («Kimball, R., & Ross, M. (2013). …»)."""
    entradas = []
    texto = "\n".join(x for x in texto.splitlines() if not RE_LINHA_DE_CODIGO.match(x))
    for paragrafo in re.split(r"\n\s*\n", texto):
        m = re.match(r"\s*(.+?)\.?\s+\((" + ANO + r")\)", paragrafo.strip())
        if m:
            entradas.append((m.group(1).strip(), m.group(2)))
    return entradas


def verificar_citacao(autor: str, ano: str, entradas: list[tuple[str, str]]) -> str:
    """'ok', 'sem referência' ou 'ambígua' (por exemplo, «s.d.» quando a lista tem «s.d.-a» e «s.d.-b»).

    Numa citação narrativa, o padrão apanha também as palavras com maiúscula antes do autor («Segundo Skenderi
    et al.»): experimenta-se o nome a começar em cada palavra, da mais longa para a mais curta.
    """
    palavras = autor.split()
    estados = set()
    for k in range(len(palavras)):
        chave = primeiro_autor(" ".join(palavras[k:]))
        if not chave or chave in ("et", "e", "&"):
            continue
        candidatas = [(a, y) for a, y in entradas if a.rstrip(".").startswith(chave)
                      and (y == ano or (ano == "s.d." and y.startswith("s.d.")))]
        if not candidatas:
            estados.add("sem referência")
        elif len(candidatas) > 1 and not any(y == ano for _, y in candidatas):
            estados.add("ambígua")
        else:
            return "ok"
    return "ambígua" if "ambígua" in estados else "sem referência"


# ------------------------------------------------------------------------------------------------- glifos

def caracteres_da_fonte(dados: bytes) -> set[int]:
    """Códigos Unicode com glifo numa fonte TrueType/OpenType (tabela cmap, formatos 4 e 12)."""
    n_tabelas = struct.unpack(">H", dados[4:6])[0]
    for i in range(n_tabelas):
        tag, _, inicio, _ = struct.unpack(">4sIII", dados[12 + 16 * i:28 + 16 * i])
        if tag == b"cmap":
            break
    else:
        raise ValueError("fonte sem tabela cmap")
    n = struct.unpack(">H", dados[inicio + 2:inicio + 4])[0]
    subtabelas = [struct.unpack(">HHI", dados[inicio + 4 + 8 * k:inicio + 12 + 8 * k]) for k in range(n)]
    for _, _, desvio in sorted(subtabelas, key=lambda s: {(3, 10): 0, (3, 1): 1, (0, 4): 2, (0, 3): 3}.get(s[:2], 9)):
        base = inicio + desvio
        formato = struct.unpack(">H", dados[base:base + 2])[0]
        if formato == 4:
            return _cmap_formato4(dados, base)
        if formato == 12:
            return _cmap_formato12(dados, base)
    raise ValueError("cmap sem subtabela de formato 4 ou 12")


def _cmap_formato4(d: bytes, b: int) -> set[int]:
    seg2 = struct.unpack(">H", d[b + 6:b + 8])[0]
    seg = seg2 // 2
    fins = struct.unpack(f">{seg}H", d[b + 14:b + 14 + seg2])
    inicios = struct.unpack(f">{seg}H", d[b + 16 + seg2:b + 16 + 2 * seg2])
    deltas = struct.unpack(f">{seg}h", d[b + 16 + 2 * seg2:b + 16 + 3 * seg2])
    pos_ro = b + 16 + 3 * seg2
    desvios = struct.unpack(f">{seg}H", d[pos_ro:pos_ro + seg2])
    codigos = set()
    for i in range(seg):
        for c in range(inicios[i], fins[i] + 1):
            if c == 0xFFFF:
                continue
            if desvios[i] == 0:
                glifo = (c + deltas[i]) & 0xFFFF
            else:
                pos = pos_ro + 2 * i + desvios[i] + 2 * (c - inicios[i])
                glifo = struct.unpack(">H", d[pos:pos + 2])[0]
                glifo = (glifo + deltas[i]) & 0xFFFF if glifo else 0
            if glifo:
                codigos.add(c)
    return codigos


def _cmap_formato12(d: bytes, b: int) -> set[int]:
    n = struct.unpack(">I", d[b + 12:b + 16])[0]
    codigos = set()
    for k in range(n):
        inicio, fim, _ = struct.unpack(">III", d[b + 16 + 12 * k:b + 28 + 12 * k])
        codigos.update(range(inicio, fim + 1))
    return codigos


def caracteres_usados(typ: str) -> set[str]:
    """Carateres não ASCII do texto (fora do código, que usa a fonte monoespaçada do Typst)."""
    t = texto_sem_codigo(typ)
    usados = {c for c in t if ord(c) > 127 and not c.isspace()}
    if '"' in t:
        usados |= {"“", "”"}
    return usados


# ------------------------------------------------------------------------------------------------- comandos

def fontes_typ(relatorio: Path) -> dict[str, str]:
    """Ficheiros .typ que entram no PDF (sem o material do repositório, que compila à parte)."""
    ficheiros = {}
    for p in sorted(relatorio.glob("*.typ")) + sorted(relatorio.glob("capitulos/*.typ")) + sorted(
            relatorio.glob("anexos/*.typ")):
        ficheiros[p.relative_to(relatorio).as_posix()] = p.read_text(encoding="utf-8")
    return ficheiros


def verificar(relatorio: Path = RELATORIO) -> int:
    resultados = []        # (nome, ok, detalhe)
    falta = binarios_em_falta(relatorio)
    c = compilar(relatorio, so_fontes_do_modelo=not falta)
    avisos = avisos_por_resolver(c.avisos, so_fontes_do_modelo=not falta)
    resultados.append(("compilação sem erros", c.codigo == 0 and not c.erros, "\n".join(c.erros[:20])))
    resultados.append(("zero avisos do Typst" + (" (fora o da Calibri no modelo)" if len(avisos) < len(c.avisos)
                                                 else ""), not avisos, "\n".join(avisos[:20])))
    fontes = fontes_typ(relatorio)
    texto_relatorio = {k: v for k, v in fontes.items() if k.startswith(("capitulos/", "anexos/"))}
    por_ligar = [f"{k}: {r}" for k, v in texto_relatorio.items() for r in remissoes_por_ligar(v)]
    resultados.append(("remissões ligadas", not por_ligar, "\n".join(por_ligar[:30])))
    proibidas = [f"{k}: {p}" for k, v in fontes.items() for p in palavras_proibidas(v)]
    proibidas += [f"{k}: {p} (voz do grupo)" for k, v in fontes.items() for p in atribuicoes_individuais(v, k)]
    resultados.append(("sem «garantir» nem «assegurar»; voz do grupo", not proibidas, "\n".join(proibidas)))
    refs = entradas_referencias(texto_simples(fontes.get("capitulos/referencias.typ", "")))
    problemas = []
    for k, v in texto_relatorio.items():
        if k == "capitulos/referencias.typ":
            continue
        for autor, ano in citacoes(texto_simples(v)):
            estado = verificar_citacao(autor, ano, refs)
            if estado != "ok":
                problemas.append(f"{k}: {autor} ({ano}): {estado}")
    resultados.append((f"citações com referência ({len(refs)} referências)", not problemas,
                       "\n".join(sorted(set(problemas)))))
    regular = relatorio / "fonts" / "Carlito-Regular.ttf"
    if regular.exists():
        com_glifo = caracteres_da_fonte(regular.read_bytes())
        usados = set().union(*(caracteres_usados(v) for v in fontes.values()))
        sem = sorted(ch for ch in usados if ord(ch) not in com_glifo)
        resultados.append(("glifos na Carlito", not sem, " ".join(f"{ch} (U+{ord(ch):04X})" for ch in sem)))
    else:
        resultados.append(("glifos na Carlito", False, "não verificado: falta fonts/Carlito-Regular.ttf"))
    if c.pdf.exists():
        tamanho = c.pdf.stat().st_size
        resultados.append(("PDF ≤ 15 MB", tamanho <= LIMITE_PDF, f"{tamanho / 1024 / 1024:.1f} MB"))
        resultados.append(("páginas", paginas_pdf(c.pdf) is not None, f"{paginas_pdf(c.pdf)} páginas"))
    resultados.append(("binários do modelo verdadeiros", not falta, "\n".join(falta)))
    falhas = 0
    for nome, ok, detalhe in resultados:
        print(f"{'OK   ' if ok else 'FALHA'} {nome}" + (f": {detalhe}" if detalhe and "\n" not in detalhe else ""))
        if detalhe and "\n" in detalhe:
            for linha in detalhe.splitlines():
                print(f"        {linha}")
        falhas += not ok
    print(f"\n{len(resultados) - falhas}/{len(resultados)} verificações OK; PDF em {c.pdf}")
    return 1 if falhas else 0


def empacotar(relatorio: Path = RELATORIO, *, incompleto: bool = False) -> int:
    falta = binarios_em_falta(relatorio)
    if falta and not incompleto:
        print("ERRO: faltam binários do modelo (use --incompleto para empacotar na mesma):\n  " + "\n  ".join(falta))
        return 1
    destino = relatorio / "build" / "relatorio-typst.zip"
    destino.parent.mkdir(exist_ok=True)
    # O mesmo que o compilar lê (figuras em .typ, dados em .csv, …): o zip tem de compilar sozinho na web.
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in ficheiros_lidos(relatorio):
            if MARCA_SUBSTITUTO not in (relatorio / rel).read_bytes():
                z.write(relatorio / rel, rel.as_posix())
    print(f"{destino} ({destino.stat().st_size / 1024 / 1024:.1f} MB)")
    print("Carregue-o num projeto NOVO em typst.app (New project → Upload). Não o carregue no projeto do colega.")
    return 0


def comparar_web(relatorio: Path = RELATORIO) -> int:
    problemas = 0
    for nome, (_, esperado) in MODELO.items():
        p = relatorio / nome
        atual = crc32(p.read_bytes()) if p.exists() else "em falta"
        if atual == esperado:
            estado = "igual ao projeto web"
        elif nome in MODELO_ALTERAVEL and p.exists():
            estado = "alterado (esperado: #include e regras próprias)"
        else:
            estado = "DIFERENTE"
            problemas += 1
        print(f"{nome:32} {atual:10} {esperado:10} {estado}")
    for nome, esperado in FONTES.items():
        p = relatorio / nome
        atual = crc32(p.read_bytes()) if p.exists() else "em falta"
        estado = "igual ao projeto web" if atual == esperado else "DIFERENTE"
        problemas += atual != esperado
        print(f"{nome:32} {atual:10} {esperado:10} {estado}")
    logo = relatorio / LOGOTIPO
    atual = crc32(logo.read_bytes()) if logo.exists() else "em falta"
    problemas += atual != LOGOTIPO_CRC32
    print(f"{LOGOTIPO:32} {atual:10} {LOGOTIPO_CRC32:10} "
          f"{'igual ao projeto web' if atual == LOGOTIPO_CRC32 else 'DIFERENTE'}")
    return 1 if problemas else 0


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="comando", required=True)
    c = sub.add_parser("compilar", help="gera build/relatorio.pdf")
    c.add_argument("--build", type=Path, help="pasta de compilação própria (por omissão docs/relatorio/build)")
    sub.add_parser("verificar", help="compila e verifica o relatório")
    e = sub.add_parser("empacotar", help="zip para um projeto web novo")
    e.add_argument("--incompleto", action="store_true", help="empacotar mesmo sem as fontes ou o logótipo")
    sub.add_parser("comparar-web", help="CRC32 do modelo face ao projeto web")
    a = p.parse_args(argv)
    if a.comando == "compilar":
        c = compilar(build=a.build)
        for linha in c.erros + c.avisos:
            print(linha)
        if c.substituto:
            print("AVISO: compilado com o logótipo substituto (falta images/uminho.png).")
        print(f"{'OK' if c.codigo == 0 else 'ERRO'}: {c.pdf} ({paginas_pdf(c.pdf) if c.pdf.exists() else 0} páginas,"
              f" {len(c.avisos)} avisos)")
        return c.codigo
    if a.comando == "verificar":
        return verificar()
    if a.comando == "empacotar":
        return empacotar(incompleto=a.incompleto)
    return comparar_web()


if __name__ == "__main__":
    raise SystemExit(main())
