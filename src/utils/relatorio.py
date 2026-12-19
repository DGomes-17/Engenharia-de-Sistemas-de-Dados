"""Compilar, verificar e empacotar o relatório em Typst (ADR-0022).

Comandos:
* `compilar`: gera `docs/relatorio/build/relatorio.pdf`. Se faltar o logótipo do modelo, compila uma cópia em
  `build/fonte/` com um logótipo substituto (o substituto nunca fica fora de `build/`, que não vai para o Git).
* `verificar`: compila e verifica:
  - avisos e erros do Typst;
  - remissões por ligar («Tabela 4.3» em texto);
  - citações sem referência;
  - números-chave (E36): cada número de `numeros_chave.csv` é recalculado a partir do CSV versionado indicado e tem
    de aparecer, com esse valor, nos .typ indicados (só lê CSV e .typ, sem bases de dados);
  - regras de escrita («garantir», «assegurar») e voz do grupo (nada atribui trabalho a uma pessoa; os nomes e os
    números dos autores, lidos da capa, só aparecem na capa e na linha da equipa);
  - carateres sem glifo na Carlito;
  - número de páginas e tamanho do PDF (≤ 15 MB, com as etiquetas de acessibilidade, que ocupam cerca de 4 MB);
  - binários do modelo (fontes e logótipo verdadeiros).
* `numeros`: só a verificação dos números-chave, sem compilar (não precisa do Typst).
* `empacotar`: zip para carregar num projeto web **novo** do grupo em typst.app (nunca no projeto web original).
* `comparar-web`: CRC32 dos ficheiros do modelo face aos registados no ADR-0022.

O executável do Typst vem da variável de ambiente `TYPST` ou, sem ela, do PATH.

Uso: `python -m src.utils.relatorio {compilar,verificar,numeros,empacotar,comparar-web}`.
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import re
import shutil
import statistics
import struct
import subprocess
import sys
import zipfile
import zlib
from collections.abc import Iterable
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path, PurePosixPath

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
# (--no-pdf-tags) teria cerca de 6,7 MB. Decisão do grupo a 11/12/2026: manter as etiquetas.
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
# pessoa nem diz que alguém não contribuiu. Os nomes e os números dos autores só aparecem na lista de autores
# (capa e linha da equipa). Não estão escritos aqui: leem-se da capa (`autores_da_capa`).
FRASES_DE_ATRIBUICAO = (r"um só (?:membro|responsável)|uma só pessoa|não contribu\w*|faz(?:ia)? todo o trabalho"
                        r"|defende sozinh\w*")
RE_AUTOR_DA_CAPA = re.compile(r'\b(?:name|number):\s*"([^"]+)"')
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


def autores_da_capa(fontes: dict[str, str]) -> list[str]:
    """Nomes e números dos autores (`name:` e `number:` de main.typ e cover.typ), pela ordem da capa."""
    return list(dict.fromkeys(m.group(1).strip() for ficheiro in FICHEIROS_COM_AUTORES
                              for m in RE_AUTOR_DA_CAPA.finditer(fontes.get(ficheiro, "")) if m.group(1).strip()))


def re_atribuicao(autores: Iterable[str] = ()) -> re.Pattern:
    """Frases que atribuem trabalho a uma pessoa e, como palavras inteiras, os nomes e números dos autores."""
    nomes = "".join(f"|{re.escape(a)}(?!\\w)" for a in sorted(set(autores), key=len, reverse=True))
    return re.compile(rf"\b(?:{FRASES_DE_ATRIBUICAO}{nomes})", re.IGNORECASE)


def atribuicoes_individuais(typ: str, ficheiro: str, autores: Iterable[str] = ()) -> list[str]:
    """Voz do grupo: frases que atribuem trabalho a uma pessoa e autores (de `autores_da_capa`) fora do sítio.

    A lista de autores é permitida: a capa (main.typ, cover.typ) e a linha da equipa na Tabela 3.1.
    """
    if ficheiro in FICHEIROS_COM_AUTORES:
        return []
    padrao = re_atribuicao(autores)
    return [m.group(0) for linha in typ.splitlines() if LINHA_DA_EQUIPA not in linha
            for m in padrao.finditer(linha)]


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


# ------------------------------------------------------------------------------------------------- números-chave

# Proveniência executável dos números do texto (E36): cada linha de numeros_chave.csv diz de que CSV versionado vem um
# número, com que filtro, agregação e casas decimais, e em que .typ aparece. Formato em docs/relatorio/README.md.
NUMEROS_CHAVE = "numeros_chave.csv"
COLUNAS_NUMEROS = ("id", "descricao", "valor_pt", "valor_en", "ficheiros", "contexto", "fonte", "filtro", "agregacao",
                   "casas", "formato")
FICHEIROS_EN = ("capitulos/abstract.typ",)      # o Abstract escreve os números em inglês (ponto decimal)
MENOS = "−"                               # o texto usa o sinal de menos tipográfico, não o hífen
SEPARADOR_CONTEXTOS = " || "              # frases alternativas no `contexto`: cada ficheiro tem de ter uma delas
RE_CONDICAO = re.compile(r"^(\w+)\s*(<=|>=|!=|\^=|=|<|>)\s*(.*)$")
RE_AGREGACAO = re.compile(r"^(valor|media|mediana|soma|min|max|contagem|razao)\(([^()]*)\)$")
AGREGACOES = {"media": statistics.fmean, "mediana": statistics.median, "soma": math.fsum, "min": min, "max": max}


def formatar_numero(valor: float, casas: int, formato: str = "", lingua: str = "pt") -> str:
    """O número como o texto o escreve: «−0,064», «+12%», «1~226» (pt) ou «0.426», «1,226» (en).

    `formato`: «%» multiplica por 100 e acrescenta «%»; «+» escreve o sinal dos positivos. Arredonda metade para cima
    sobre o valor decimal (o repr do float), e um zero arredondado nunca leva sinal.
    """
    d = Decimal(repr(float(valor))) * (100 if "%" in formato else 1)
    d = d.quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)
    inteiro, _, decimais = f"{abs(d):f}".partition(".")
    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    pt = lingua == "pt"
    texto = ("~" if pt else ",").join([inteiro, *grupos]) + ((("," if pt else ".") + decimais) if decimais else "")
    sinal = MENOS if d < 0 else ("+" if "+" in formato and d > 0 else "")
    return sinal + texto + ("%" if "%" in formato else "")


def _numero(texto: str) -> float:
    try:
        return float(texto)
    except ValueError:
        return math.nan


def ler_fonte(raiz: Path, fonte: str) -> tuple[list[str], list[dict]]:
    """Cabeçalho e linhas de um CSV versionado, dado relativo à raiz do repositório."""
    p = PurePosixPath(fonte.replace("\\", "/"))
    if (not fonte or p.is_absolute() or ".." in p.parts or p.suffix.lower() != ".csv" or p.parts[0] == "data"
            or p.parts[:3] == ("docs", "relatorio", "build")):
        raise ValueError(f"fonte inválida (tem de ser um CSV versionado, relativo à raiz do repositório): {fonte!r}")
    caminho = raiz / p
    if not caminho.is_file():
        raise ValueError(f"fonte em falta: {fonte}")
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f)
        return list(leitor.fieldnames or []), list(leitor)


def filtrar(cabecalho: list[str], linhas: list[dict], filtro: str) -> list[dict]:
    """Linhas que cumprem todas as condições separadas por «;» («periodo=2019;wape<0.5»).

    `=` e `!=` comparam como números quando os dois lados o são (e como texto nos outros casos); `^=` é «começa por»;
    `<`, `<=`, `>` e `>=` comparam números, e uma célula vazia nunca os cumpre.
    """
    for condicao in filter(None, (c.strip() for c in filtro.split(";"))):
        m = RE_CONDICAO.match(condicao)
        if not m:
            raise ValueError(f"condição inválida no filtro: {condicao!r}")
        coluna, op, alvo = m.group(1), m.group(2), m.group(3).strip()
        if coluna not in cabecalho:
            raise ValueError(f"coluna inexistente no filtro: {coluna}")

        def cumpre(celula: str) -> bool:
            a, b = _numero(celula), _numero(alvo)
            if op in ("=", "!="):
                igual = a == b if not (math.isnan(a) or math.isnan(b)) else celula.strip() == alvo
                return igual if op == "=" else not igual
            if op == "^=":
                return celula.startswith(alvo)
            return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]

        linhas = [x for x in linhas if cumpre(x[coluna])]
    return linhas


def calcular_numero(linha: dict, raiz: Path, cache: dict | None = None) -> float:
    """Valor de uma linha de numeros_chave.csv: lê a `fonte`, aplica o `filtro` e a `agregacao`.

    Agregações: valor(col) (o filtro tem de deixar 1 linha), media, mediana, min e max (col), soma(a+b…), contagem()
    e razao(a/b), que é Σa ÷ Σb, com somas de colunas em cada lado («falhas_acima/falhas_acima+falhas_abaixo»).
    """
    cache = {} if cache is None else cache
    fonte = linha["fonte"].strip()
    if fonte not in cache:
        cache[fonte] = ler_fonte(raiz, fonte)
    cabecalho, todas = cache[fonte]
    linhas = filtrar(cabecalho, todas, linha.get("filtro") or "")
    m = RE_AGREGACAO.match(re.sub(r"\s+", "", linha["agregacao"]))
    if not m:
        raise ValueError(f"agregação inválida: {linha['agregacao']!r}")
    funcao, expressao = m.groups()
    colunas = [c for c in re.split(r"[/+]", expressao) if c]
    em_falta = [c for c in colunas if c not in cabecalho]
    if em_falta:
        raise ValueError(f"coluna inexistente na agregação: {', '.join(em_falta)}")
    if funcao == "contagem":
        if colunas:
            raise ValueError("contagem() não leva coluna")
        return float(len(linhas))
    if not linhas:
        raise ValueError(f"o filtro {linha.get('filtro')!r} não deixa nenhuma linha em {fonte}")

    def celula(x: dict, c: str) -> float:
        v = _numero(x[c])
        if math.isnan(v):
            raise ValueError(f"a coluna {c} de {fonte} tem «{x[c]}», que não é um número")
        return v

    def soma(parte: str) -> float:
        return math.fsum(celula(x, c) for x in linhas for c in parte.split("+"))

    if funcao == "razao":
        numerador, barra, denominador = expressao.partition("/")
        if not (barra and numerador and denominador):
            raise ValueError(f"razao() precisa de «a/b»: {expressao!r}")
        if (total := soma(denominador)) == 0:
            raise ValueError(f"razao({expressao}): o denominador soma 0 em {fonte}")
        return soma(numerador) / total
    if funcao == "soma" and "/" not in expressao:
        return soma(expressao)
    if len(colunas) != 1 or "/" in expressao or "+" in expressao:
        raise ValueError(f"{funcao}() leva uma só coluna: {expressao!r}")
    valores = [celula(x, colunas[0]) for x in linhas]
    if funcao == "valor":
        if len(valores) != 1:
            raise ValueError(f"valor() precisa de 1 linha, e o filtro deixa {len(valores)} em {fonte}")
        return valores[0]
    return float(AGREGACOES[funcao](valores))


def contem_numero(texto: str, literal: str) -> bool:
    """O texto tem o literal como número inteiro: «0,426» não conta em «0,4261», «10,426» nem «−0,426»."""
    return re.search(r"(?<![\d.,+\-" + MENOS + r"])" + re.escape(literal) + r"(?!\d)(?![.,]\d)", texto) is not None


def numeros_chave_por_confirmar(relatorio: Path = RELATORIO) -> tuple[int, list[str]]:
    """(números, problemas): recalcula cada número de numeros_chave.csv e confirma que os .typ indicados o contêm.

    Só lê ficheiros versionados (o CSV dos números, as fontes CSV e os .typ, sem os comentários, o código e as funções
    de ênfase), por isso corre sem bases de dados, também na CI. A fonte é relativa à raiz do repositório, dois níveis
    acima de `relatorio`. O `contexto`, se existir, prende o número à frase nos ficheiros em português («{}» marca o
    número); com várias frases separadas por « || », cada ficheiro tem de ter pelo menos uma delas.
    """
    raiz = relatorio.parents[1]
    caminho = relatorio / NUMEROS_CHAVE
    if not caminho.exists():
        return 0, [f"{NUMEROS_CHAVE}: em falta"]
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f)
        em_falta = [c for c in COLUNAS_NUMEROS if c not in (leitor.fieldnames or [])]
        linhas = list(leitor)
    if em_falta:
        return 0, [f"{NUMEROS_CHAVE}: faltam as colunas {', '.join(em_falta)}"]
    problemas, vistos, fontes, textos = [], set(), {}, {}
    for i, ln in enumerate(linhas, start=2):
        ln = {k: (v or "").strip() for k, v in ln.items() if k}
        ident = ln["id"] or f"linha {i}"
        if ident in vistos:
            problemas.append(f"{ident}: identificador repetido")
            continue
        vistos.add(ident)
        ficheiros = [x.strip() for x in ln["ficheiros"].split(";") if x.strip()]
        com_en = any(x in FICHEIROS_EN for x in ficheiros)
        try:
            casas = int(ln["casas"])
            valor = calcular_numero(ln, raiz, fontes)
        except (ValueError, OSError) as e:
            problemas.append(f"{ident}: {e}")
            continue
        pt, en = (formatar_numero(valor, casas, ln["formato"], lingua) for lingua in ("pt", "en"))
        if ln["valor_pt"] != pt:
            problemas.append(f"{ident}: o CSV diz «{ln['valor_pt']}», mas {ln['fonte']} dá «{pt}»")
            continue
        if not ficheiros:
            problemas.append(f"{ident}: sem ficheiros .typ")
            continue
        if com_en != bool(ln["valor_en"]):
            problemas.append(f"{ident}: valor_en preenche-se só, e sempre, quando a lista tem o Abstract")
            continue
        if com_en and ln["valor_en"] != en:
            problemas.append(f"{ident}: o CSV diz «{ln['valor_en']}» (en), mas {ln['fonte']} dá «{en}»")
            continue
        contextos = [c.strip() for c in ln["contexto"].split(SEPARADOR_CONTEXTOS)] if ln["contexto"] else []
        if any("{}" not in c for c in contextos):
            problemas.append(f"{ident}: o contexto tem de marcar o número com {{}}: «{ln['contexto']}»")
            continue
        for ficheiro in ficheiros:
            if ficheiro not in textos:
                p = relatorio / ficheiro
                textos[ficheiro] = texto_simples(p.read_text(encoding="utf-8")) if p.is_file() else None
            if textos[ficheiro] is None:
                problemas.append(f"{ident}: ficheiro em falta: {ficheiro}")
                continue
            literais = [en] if ficheiro in FICHEIROS_EN else ([c.replace("{}", pt) for c in contextos] or [pt])
            if not any(contem_numero(textos[ficheiro], x) for x in literais):
                procurados = " nem ".join(f"«{x}»" for x in literais)
                problemas.append(f"{ident}: {ficheiro} não tem {procurados} ({ln['fonte']} dá {valor!r})")
    return len(linhas), problemas


def numeros(relatorio: Path = RELATORIO) -> int:
    """Comando `numeros`: só a verificação dos números-chave, sem compilar (corre sem o Typst)."""
    n, problemas = numeros_chave_por_confirmar(relatorio)
    print(f"{'FALHA' if problemas else 'OK   '} números-chave iguais aos CSV versionados ({n} números)")
    for p in problemas:
        print(f"        {p}")
    return 1 if problemas else 0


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
    autores = autores_da_capa(fontes)
    if not autores:
        proibidas.append(f"{PRINCIPAL}: sem a lista de autores (name:, number:), que a voz do grupo usa")
    proibidas += [f"{k}: {p} (voz do grupo)" for k, v in fontes.items()
                  for p in atribuicoes_individuais(v, k, autores)]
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
    n_numeros, por_confirmar = numeros_chave_por_confirmar(relatorio)
    resultados.append((f"números-chave iguais aos CSV versionados ({n_numeros} números)", not por_confirmar,
                       "\n".join(por_confirmar)))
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
    print("Carregue-o num projeto NOVO em typst.app (New project → Upload). Não o carregue no projeto web original.")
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
    sub.add_parser("numeros", help="só os números-chave face aos CSV versionados, sem compilar")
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
    if a.comando == "numeros":
        return numeros()
    if a.comando == "empacotar":
        return empacotar(incompleto=a.incompleto)
    return comparar_web()


if __name__ == "__main__":
    raise SystemExit(main())
