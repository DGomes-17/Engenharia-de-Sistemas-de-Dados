"""Conversão única do relatório Markdown (`docs/relatorio/*.md`) para Typst (ADR-0022).

Correu uma vez: depois da conversão, a fonte do relatório passou a ser o Typst, que se edita à mão. Os `.md` de origem
saíram do repositório na limpeza do Bloco 4 e ficam no histórico do Git (commit e9e0125 e anteriores). O módulo fica
para documentar como os ficheiros `.typ` nasceram e para que a conversão se possa repetir a partir desse histórico.

Caminho: Markdown → pandoc (commonmark_x, AST JSON) → transformações em Python → pandoc (Typst) → pós-processamento.
As transformações:
* títulos: os números escritos à mão («4.», «4.1») passam a numeração automática, com rótulos `<cap-4>` e
  `<sec-4-1>`; os títulos sem número ficam sem número; nos anexos, os títulos descem um nível (o título do anexo é o
  `attachment` do modelo, de nível 2);
* legendas «**Tabela 4.3 — …**» e «**Figura 3.1 — …** (`figuras/…`)» passam a `figure` com rótulo `<tab-4-3>` e
  `<fig-3-1>`; o texto que vinha depois do negrito fica na legenda do corpo, e as listas mostram só o título;
* remissões «Tabela 4.3», «Tabelas 4.4 a 4.8», «secção 7.2», «Capítulo 3», «Cap. 6», «Anexo G» passam a `#ref`;
  as que não têm destino ficam em texto e são listadas;
* carateres sem glifo na Carlito: ✓ → ●, índices e expoentes Unicode → `#sub[…]` e `#super[…]`.

Os executáveis vêm das variáveis de ambiente `PANDOC` e `TYPST` ou, sem elas, do PATH.

Uso: `python -m src.utils.relatorio_conversao [--saida DIR]` (por omissão, escreve em `docs/relatorio/`).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RELATORIO = RAIZ / "docs" / "relatorio"

CAPITULOS = ["cap1_introducao", "cap2_viabilidade", "cap3_planeamento", "cap4_requisitos", "cap5_sistemas_de_dados",
             "cap6_integracao", "cap7_visualizacao_analise", "cap8_construcao_validacao", "cap9_analise_critica",
             "cap10_conclusao"]
ANEXOS = ["A_dicionario_dados", "B_mapeamentos_fonte_destino", "C_regras_qualidade", "D_diagramas_bpmn",
          "E_testes_aceitacao", "F_auditoria_validacao", "G_resultados_completos", "H_guia_instalacao",
          "I_inventario_scripts"]
REPOSITORIO = ["A_dicionario_completo", "E_lista_testes"]
PAISAGEM = {"A", "D", "G"}          # tabelas largas ou diagramas (como na montagem antiga)

FORMATO_ENTRADA = ("commonmark_x-smart-raw_html-subscript-superscript-tex_math_dollars-emoji-fancy_lists"
                   "-definition_lists-task_lists-alerts-implicit_figures-implicit_header_references"
                   "-gfm_auto_identifiers+autolink_bare_uris")

# Área útil da página (cm): A4 com as margens do template (3 cm laterais, 2,5 cm em cima e em baixo).
LARGURA_RETRATO, ALTURA_MAX_RETRATO = 15.0, 19.0
LARGURA_PAISAGEM, ALTURA_MAX_PAISAGEM = 23.7, 13.0

CABECALHO = ("// Gerado uma vez por src/utils/relatorio_conversao.py a partir de {origem} (ADR-0022).\n"
             "// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.\n"
             "#import \"{zaza}\": *\n\n")

INLINES = {"Str", "Emph", "Underline", "Strong", "Strikeout", "Superscript", "Subscript", "SmallCaps", "Quoted",
           "Cite", "Code", "Space", "SoftBreak", "LineBreak", "Math", "RawInline", "Link", "Image", "Note", "Span"}
BLOCOS = {"Plain", "Para", "LineBlock", "CodeBlock", "RawBlock", "BlockQuote", "OrderedList", "BulletList",
          "DefinitionList", "Header", "HorizontalRule", "Table", "Figure", "Div"}
SEM_TRANSFORMAR = {"Link", "Code", "CodeBlock", "RawInline", "RawBlock", "Math"}

SUBSCRITOS = dict(zip("₀₁₂₃₄₅₆₇₈₉₋ₛ", "0123456789−s"))
SOBRESCRITOS = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789−"))
TROCAS = {"✓": "●"}


class ErroConversao(Exception):
    """A fonte Markdown não tem a forma esperada (numeração, legendas): corrige-se a fonte, não se adivinha."""


# --------------------------------------------------------------------------------------------- executáveis

def executavel(variavel: str, nome: str) -> str:
    caminho = os.environ.get(variavel) or shutil.which(nome)
    if not caminho:
        raise SystemExit(f"ERRO: {nome} não encontrado. Indique o caminho na variável de ambiente {variavel}.")
    return caminho


# --------------------------------------------------------------------------------- pré-processamento (texto)

def limpar_estado(t: str) -> str:
    """Retira a nota de estado («> **Aprovado…**», «> **Em revisão…**») que segue o título (como `montar.py`)."""
    return re.sub(r"\n> \*\*(Aprovad|Em revisão|Proposta)[^\n]*(\n>[^\n]*)*", "", t, count=1)


def tirar_referencias_do_capitulo(t: str) -> str:
    """Retira a secção final de referências do capítulo: a bibliografia é única (como `montar.py`)."""
    m = re.search(r"\n(---\s*\n+)?### (Referências usadas neste capítulo|Fontes usadas neste capítulo|"
                  r"Fontes utilizadas neste capítulo)[^\n]*\n", t)
    return t[:m.start()] + "\n" if m else t


def parte_bibliografia(t: str) -> str:
    """A bibliografia acaba no primeiro `---`: o resto são notas de verificação, fora do relatório."""
    return limpar_estado(t.split("\n---\n")[0])


def parte_abstract(t: str) -> str:
    """De `montagem/01_resumos.md` só entra o Abstract: o Resumo é o do `main.typ` do grupo."""
    i = t.find("\n# Abstract")
    if i < 0:
        raise ErroConversao("01_resumos.md sem «# Abstract»")
    return t[i + 1:]


# ----------------------------------------------------------------------------------------- utilitários AST

def Str(t: str) -> dict:
    return {"t": "Str", "c": t}


def Raw(t: str) -> dict:
    return {"t": "RawInline", "c": ["typst", t]}


def RawB(t: str) -> dict:
    return {"t": "RawBlock", "c": ["typst", t]}


def texto(ins: list) -> str:
    """Texto simples de uma lista de inlines."""
    partes = []
    for i in ins:
        t = i["t"]
        if t == "Str":
            partes.append(i["c"])
        elif t in ("Space", "SoftBreak", "LineBreak"):
            partes.append(" ")
        elif t in ("Code", "Math", "RawInline"):
            partes.append(i["c"][1])
        elif t in ("Emph", "Strong", "Strikeout", "Underline", "SmallCaps", "Superscript", "Subscript"):
            partes.append(texto(i["c"]))
        elif t in ("Quoted",):
            partes.append(texto(i["c"][1]))
        elif t in ("Link", "Span", "Image"):
            partes.append(texto(i["c"][1]))
    return "".join(partes)


def _e_lista(x, tipos: set) -> bool:
    return isinstance(x, list) and bool(x) and all(isinstance(i, dict) and i.get("t") in tipos for i in x)


def mapear(obj, f_inlines=None, f_blocos=None):
    """Percorre o AST em pós-ordem e aplica as funções às listas de inlines e de blocos (não entra em ligações)."""
    if isinstance(obj, dict):
        if obj.get("t") in SEM_TRANSFORMAR:
            return obj
        if "c" in obj:
            obj["c"] = mapear(obj["c"], f_inlines, f_blocos)
        return obj
    if isinstance(obj, list):
        novo = [mapear(x, f_inlines, f_blocos) for x in obj]
        if f_inlines and _e_lista(novo, INLINES):
            novo = f_inlines(novo)
        if f_blocos and _e_lista(novo, BLOCOS):
            novo = f_blocos(novo)
        return novo
    return obj


def _sem_espacos_nas_pontas(ins: list) -> list:
    ins = list(ins)
    while ins and ins[0]["t"] in ("Space", "SoftBreak"):
        ins.pop(0)
    while ins and ins[-1]["t"] in ("Space", "SoftBreak"):
        ins.pop()
    return ins


# ---------------------------------------------------------------------------------------------- rótulos

def rotulo(tipo: str, numero: str) -> str:
    """`tab`/`fig`/`sec` + «4.3» → `tab-4-3`; `cap` + «3» → `cap-3`; `anexo` + «G» → `anexo-g`."""
    return f"{tipo}-{numero.lower().replace('.', '-')}"


@dataclass
class Contexto:
    """Onde estamos: um capítulo (número), um anexo (letra) ou uma parte sem numeração."""
    tipo: str                          # capitulo | anexo | frente | referencias | indice_anexos | repositorio
    numero: str = ""
    origem: str = ""
    rotulos: dict = field(default_factory=dict)      # rótulo → "auto" (numeração do Typst) ou "literal"
    seccao: int = 0
    tabelas: int = 0
    figuras: int = 0
    titulo_anexo: list | None = None


# ---------------------------------------------------------------------------------------------- títulos

RE_NUM_TITULO = re.compile(r"^(\d+(?:\.\d+)*)\.?$")
RE_NUM_ANEXO = re.compile(r"^([A-I](?:\.\d+)+)$")


def _tirar_numero(ins: list) -> tuple[str | None, list]:
    """«4.1 Título» → ("4.1", [Título]). Também aceita um travessão a seguir ao número («D.1 — Título»)."""
    if len(ins) >= 2 and ins[0]["t"] == "Str" and ins[1]["t"] == "Space":
        m = RE_NUM_TITULO.match(ins[0]["c"]) or RE_NUM_ANEXO.match(ins[0]["c"])
        if m:
            resto = ins[2:]
            if len(resto) >= 2 and resto[0] == Str("—") and resto[1]["t"] == "Space":
                resto = resto[2:]
            return m.group(1), resto
    return None, ins


def titulo_raw(ins_texto: str, *, nivel: int = 1, outlined: bool = True) -> dict:
    esc = ins_texto.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("#", "\\#")
    extra = "" if outlined else ", outlined: false"
    return RawB(f"#heading(level: {nivel}, numbering: none{extra})[{esc}]")


def converter_titulo(h: dict, ctx: Contexto) -> list:
    """Devolve a lista de blocos que substitui o título (vazia se o título passa a legenda do anexo)."""
    nivel, attr, ins = h["c"]
    num, resto = _tirar_numero(ins)
    if ctx.tipo == "capitulo":
        if nivel == 1:
            if num != ctx.numero:
                raise ErroConversao(f"{ctx.origem}: o título do capítulo tem o número {num}, esperava {ctx.numero}")
            ctx.rotulos[rotulo("cap", num)] = "auto"
            return [{"t": "Header", "c": [1, [rotulo("cap", num), [], []], resto]}]
        if nivel == 2:
            if num is None:
                return [{"t": "Header", "c": [2, ["", ["unnumbered"], []], ins]}]
            ctx.seccao += 1
            if num != f"{ctx.numero}.{ctx.seccao}":
                raise ErroConversao(f"{ctx.origem}: secção {num} fora de ordem (esperava {ctx.numero}.{ctx.seccao})")
            ctx.rotulos[rotulo("sec", num)] = "auto"
            return [{"t": "Header", "c": [2, [rotulo("sec", num), [], []], resto]}]
        ident = ""
        if num and num.startswith(ctx.numero + ".") and num.count(".") >= 2:
            ident = rotulo("sec", num)
            ctx.rotulos[ident] = "literal"
        return [{"t": "Header", "c": [nivel, [ident, [], []], ins]}]
    if ctx.tipo == "anexo":
        if nivel == 1:
            t = texto(ins)
            m = re.match(r"^Anexo ([A-I]) — ", t)
            if not m or m.group(1) != ctx.numero:
                raise ErroConversao(f"{ctx.origem}: título do anexo inesperado: {t!r}")
            ctx.titulo_anexo = _sem_espacos_nas_pontas(ins[6:])
            return []
        ident = ""
        if num and RE_NUM_ANEXO.match(num) and num.startswith(ctx.numero + "."):
            ident = rotulo("sec", num)
            ctx.rotulos[ident] = "literal"
        return [{"t": "Header", "c": [nivel + 1, [ident, [], []], ins]}]
    if nivel == 1:
        if ctx.tipo == "frente":
            return [titulo_raw(texto(ins), outlined=texto(ins) != "Abstract")]
        nome = "Anexos" if ctx.tipo == "indice_anexos" else texto(ins)
        return [titulo_raw(nome)]
    novo_nivel = nivel + 1 if ctx.tipo == "repositorio" else nivel
    return [{"t": "Header", "c": [novo_nivel, ["", ["unnumbered"], []], ins]}]


# ---------------------------------------------------------------------------------------------- legendas

RE_LEGENDA = re.compile(r"^(Tabela|Figura) ([A-I]|\d+)\.(\d+) — ")


def ler_legenda(bloco: dict) -> tuple[str, str, list, list] | None:
    """Para «**Tabela 4.3 — Título** resto» → ("Tabela", "4.3", [Título], [resto]); None se não for legenda."""
    if bloco.get("t") != "Para" or not bloco["c"] or bloco["c"][0]["t"] != "Strong":
        return None
    forte = bloco["c"][0]["c"]
    m = RE_LEGENDA.match(texto(forte))
    if not m:
        return None
    esperado = [Str(m.group(1)), {"t": "Space"}, Str(f"{m.group(2)}.{m.group(3)}"), {"t": "Space"}, Str("—"),
                {"t": "Space"}]
    if forte[:6] != esperado:
        raise ErroConversao(f"legenda com forma inesperada: {texto(forte)!r}")
    return m.group(1), f"{m.group(2)}.{m.group(3)}", forte[6:], _sem_espacos_nas_pontas(bloco["c"][1:])


def dimensao_imagem(png: Path, largura_cm: float, altura_max_cm: float) -> str:
    """Argumento de tamanho para `image`: a largura toda, salvo se a altura passar do máximo."""
    dados = png.read_bytes()[:24]
    if dados[:8] != b"\x89PNG\r\n\x1a\n":
        raise ErroConversao(f"{png.name} não é PNG")
    largura, altura = struct.unpack(">II", dados[16:24])
    if largura_cm * altura / largura <= altura_max_cm:
        return "width: 100%"
    return f"height: {altura_max_cm:g}cm"


def _caminho_figura(resto: list) -> tuple[str, list]:
    """Do resto da legenda de uma figura tira o caminho («(`figuras/x.png`)» ou «(`x.bpmn` / `.png`)»)."""
    for i, x in enumerate(resto):
        if x["t"] == "Code" and x["c"][1].startswith("figuras/"):
            caminho = re.sub(r"\.(bpmn|mmd)$", ".png", x["c"][1])
            j = i + 1
            while j < len(resto) and not (resto[j]["t"] == "Str" and ")" in resto[j]["c"]):
                j += 1
            if j == len(resto):
                raise ErroConversao(f"legenda sem «)» depois de {caminho}")
            depois = resto[j]["c"].split(")", 1)[1].lstrip(".")
            cauda = ([Str(depois)] if depois else []) + resto[j + 1:]
            antes = _sem_espacos_nas_pontas(resto[:i])
            if antes and not (len(antes) == 1 and antes[0] == Str("(")):
                raise ErroConversao(f"texto antes do caminho da figura: {texto(antes)!r}")
            return caminho, _sem_espacos_nas_pontas(cauda)
    raise ErroConversao(f"legenda de figura sem caminho: {texto(resto)!r}")


def _legenda_typst(titulo: list, resto: list) -> list:
    """Inlines da legenda: `legenda[título][resto]` (as listas mostram só o título) ou `[título]`."""
    if resto:
        return [Raw("legenda[")] + titulo + [Raw("][")] + resto + [Raw("]")]
    return [Raw("[")] + titulo + [Raw("]")]


def converter_legendas(blocos: list, ctx: Contexto, figuras_dir: Path, paisagem: bool) -> list:
    """Junta cada legenda à tabela ou à figura que descreve e valida a numeração seguida."""
    largura, altura = (LARGURA_PAISAGEM, ALTURA_MAX_PAISAGEM) if paisagem else (LARGURA_RETRATO, ALTURA_MAX_RETRATO)
    saida, i = [], 0
    while i < len(blocos):
        b = blocos[i]
        leg = ler_legenda(b)
        if leg is None:
            if b.get("t") == "Para" and len(b["c"]) == 1 and b["c"][0]["t"] == "Image":
                url = b["c"][0]["c"][2][0]
                png = (figuras_dir.parent / "anexos" / url).resolve() if url.startswith("../") else figuras_dir / url
                tam = dimensao_imagem(png, largura, altura)
                caminho = "../figuras/" + png.name
                saida.append(RawB(f'#align(center, image("{caminho}", {tam}))'))
            else:
                saida.append(b)
            i += 1
            continue
        tipo, numero, titulo, resto = leg
        if ctx.tipo not in ("capitulo", "anexo"):
            raise ErroConversao(f"{ctx.origem}: legenda fora de capítulo ou anexo: {tipo} {numero}")
        prefixo, n = numero.split(".")
        if tipo == "Tabela":
            ctx.tabelas += 1
            contador = ctx.tabelas
        else:
            ctx.figuras += 1
            contador = ctx.figuras
        if prefixo != ctx.numero or int(n) != contador:
            raise ErroConversao(f"{ctx.origem}: {tipo} {numero} fora de ordem (esperava {ctx.numero}.{contador})")
        if tipo == "Figura":
            caminho, cauda = _caminho_figura(resto)
            png = figuras_dir / Path(caminho).name
            if not png.exists():
                raise ErroConversao(f"{ctx.origem}: imagem em falta: {png}")
            tam = dimensao_imagem(png, largura, altura)
            lbl = rotulo("fig", numero)
            ctx.rotulos[lbl] = "auto"
            saida.append({"t": "Para", "c": [Raw(f'#figure(image("../figuras/{png.name}", {tam}), caption: ')]
                          + _legenda_typst(titulo, cauda) + [Raw(f") <{lbl}>")]})
            i += 1
            continue
        j = i + 1
        while j < len(blocos) and j <= i + 3 and blocos[j]["t"] != "Table":
            if blocos[j]["t"] != "Para":
                break
            j += 1
        if j >= len(blocos) or blocos[j]["t"] != "Table":
            raise ErroConversao(f"{ctx.origem}: a Tabela {numero} não tem tabela logo a seguir")
        lbl = rotulo("tab", numero)
        ctx.rotulos[lbl] = "auto"
        saida.append({"t": "Para", "c": [Raw("#figure(kind: table, caption: ")] + _legenda_typst(titulo, resto)
                      + [Raw(")[")]})
        saida.extend(blocos[i + 1:j + 1])
        saida.append(RawB(f"] <{lbl}>"))
        i = j + 1
    return saida


# ---------------------------------------------------------------------------------------------- remissões

PALAVRAS = {
    "Tabela": ("tab", True, None), "Tabelas": ("tab", False, None),
    "Figura": ("fig", True, None), "Figuras": ("fig", False, None),
    "Capítulo": ("cap", True, None), "Capítulos": ("cap", False, None), "Cap.": ("cap", True, "[Cap.]"),
    "secção": ("sec", True, None), "Secção": ("sec", True, "[Secção]"),
    "secções": ("sec", False, None), "Secções": ("sec", False, None),
    "Anexo": ("anexo", True, None), "Anexos": ("anexo", False, None),
}
RE_PALAVRA = re.compile(r"^([(\[«“\"]*)(" + "|".join(re.escape(p) for p in PALAVRAS) + r")$")
RE_NUMERO = re.compile(r"^((?:\d+|[A-I])(?:\.\d+)*)(?:–((?:\d+|[A-I])(?:\.\d+)*))?([^\w–]*)$")
CONJUNCOES = {"a", "e", "ou"}


@dataclass
class Remissoes:
    """Rótulos conhecidos e o que ficou por ligar."""
    rotulos: dict
    ligadas: int = 0
    por_ligar: list = field(default_factory=list)
    origem: str = ""


def _numero_valido(tipo: str, numero: str) -> bool:
    if tipo == "anexo":
        return bool(re.fullmatch(r"[A-I]", numero))
    if tipo == "cap":
        return numero.isdigit()
    return "." in numero


def _ref(lbl: str, suplemento: str | None, rotulos: dict, texto_original: str, seguinte: str) -> dict:
    if rotulos.get(lbl) == "literal":
        return Raw(f"#link(<{lbl}>)[{texto_original}]")
    args = f"<{lbl}>" + (f", supplement: {suplemento}" if suplemento else "")
    fim = ";" if seguinte[:1] in ("(", "[") or re.match(r"^\.\w", seguinte) else ""
    return Raw(f"#ref({args}){fim}")


def ligar_remissoes(ins: list, rem: Remissoes) -> list:
    """Troca «Tabela 4.3», «Tabelas 4.4 a 4.8», «secção 7.2», «Cap. 6», «Anexo G»… por referências do Typst.

    Numa palavra no plural, ligam-se os números seguidos, separados por vírgula, «a», «e», «ou» ou travessão;
    o número aparece sem a palavra (`supplement: none`). Uma remissão sem destino fica em texto e é registada.
    """
    saida, i, n = [], 0, len(ins)
    while i < n:
        x = ins[i]
        m = RE_PALAVRA.match(x["c"]) if x["t"] == "Str" else None
        if not (m and i + 2 < n and ins[i + 1]["t"] == "Space"):
            saida.append(x)
            i += 1
            continue
        abre, palavra = m.groups()
        tipo, singular, suplemento = PALAVRAS[palavra]

        def numero_em(k: int):
            if k >= n or ins[k]["t"] != "Str":
                return None
            mn = RE_NUMERO.match(ins[k]["c"])
            return mn if mn and _numero_valido(tipo, mn.group(1)) else None

        itens, j, sep, fecho, ultimo = [], i + 2, "", "", None
        while (mn := numero_em(j)) is not None:
            a, b, fecho = mn.groups()
            itens.append((sep, a))
            if b:
                itens.append(("–", b))
            ultimo = j
            if singular:
                break
            if fecho == "," and j + 2 < n and ins[j + 1]["t"] == "Space" and numero_em(j + 2):
                sep, j = ", ", j + 2
                continue
            if (fecho == "" and j + 4 < n and ins[j + 1]["t"] == "Space" and ins[j + 2]["t"] == "Str"
                    and ins[j + 2]["c"] in CONJUNCOES and ins[j + 3]["t"] == "Space" and numero_em(j + 4)):
                sep, j = f" {ins[j + 2]['c']} ", j + 4
                continue
            break
        if not itens:
            saida.append(x)
            i += 1
            continue
        if abre:
            saida.append(Str(abre))
        if not singular:
            saida += [Str(palavra), {"t": "Space"}]
        for k, (sep_k, num) in enumerate(itens):
            if sep_k:
                saida.append(Str(sep_k))
            com_palavra = singular and k == 0
            lbl = rotulo(tipo, num)
            original = f"{palavra} {num}" if com_palavra else num
            if lbl in rem.rotulos:
                if k + 1 < len(itens):
                    seguinte = itens[k + 1][0]
                else:
                    seguinte = fecho or (" " if ultimo + 1 >= n or ins[ultimo + 1]["t"] != "Str"
                                         else ins[ultimo + 1]["c"])
                saida.append(_ref(lbl, suplemento if com_palavra else "none", rem.rotulos, original, seguinte))
                rem.ligadas += 1
            else:
                saida.append(Str(original))
                if rem.rotulos:          # material do repositório: compila à parte, fica sempre em texto
                    rem.por_ligar.append(f"{rem.origem}: {palavra} {num}")
        if fecho:
            saida.append(Str(fecho))
        i = ultimo + 1
    return _juntar_str(saida)


def _juntar_str(ins: list) -> list:
    """Junta Str seguidos (o pandoc escreve-os juntos; evita espaços a mais à volta das conjunções)."""
    saida = []
    for x in ins:
        if x["t"] == "Str" and saida and saida[-1]["t"] == "Str":
            saida[-1] = Str(saida[-1]["c"] + x["c"])
        else:
            saida.append(x)
    return saida


# ---------------------------------------------------------------------------------------------- carateres

def trocar_carateres(ins: list) -> list:
    """✓ → ●; índices e expoentes Unicode (sem glifo na Carlito) → `#sub[…]` e `#super[…]`."""
    saida = []
    for x in ins:
        if x["t"] != "Str" or not any(c in SUBSCRITOS or c in SOBRESCRITOS or c in TROCAS for c in x["c"]):
            saida.append(x)
            continue
        buf, modo, grupo = "", None, ""
        for c in x["c"]:
            novo_modo = "sub" if c in SUBSCRITOS else "super" if c in SOBRESCRITOS else None
            if novo_modo != modo and grupo:
                saida.append(Raw(f"#{modo}[{grupo}]"))
                grupo = ""
            if novo_modo:
                if buf:
                    saida.append(Str(buf))
                    buf = ""
                grupo += (SUBSCRITOS if novo_modo == "sub" else SOBRESCRITOS)[c]
            else:
                buf += TROCAS.get(c, c)
            modo = novo_modo
        if grupo:
            saida.append(Raw(f"#{modo}[{grupo}]"))
        if buf:
            saida.append(Str(buf))
    return saida


# ---------------------------------------------------------------------------------------------- pandoc

def pandoc_ast(md: str, pandoc: str) -> dict:
    r = subprocess.run([pandoc, "-f", FORMATO_ENTRADA, "-t", "json"], input=md.encode("utf-8"),
                       capture_output=True, check=True)
    return json.loads(r.stdout.decode("utf-8"))


def pandoc_typst(ast: dict, pandoc: str) -> str:
    r = subprocess.run([pandoc, "-f", "json", "-t", "typst", "--wrap=preserve", "--columns=100000"],
                       input=json.dumps(ast).encode("utf-8"), capture_output=True, check=True)
    return r.stdout.decode("utf-8").replace("\r\n", "\n")


ABRE_FIGURA_TABELA = "#figure(\n  align(center)[#table("
FECHA_FIGURA_TABELA = "  )]\n  , kind: table\n  )"


def desembrulhar_tabelas(t: str) -> str:
    """O pandoc põe cada tabela numa `figure` sem legenda, que o Typst contaria: fica só `align` + `table`.

    As colunas sem alinhamento no Markdown (`auto`) passam a `left`: com `auto`, as células herdavam o centro do
    `align(center)` que envolve a tabela. As alinhadas à direita ou ao centro no Markdown ficam como estão.
    """
    if t.count(ABRE_FIGURA_TABELA) != t.count(FECHA_FIGURA_TABELA):
        raise ErroConversao("tabelas do pandoc com forma inesperada")
    t = t.replace(ABRE_FIGURA_TABELA, "#align(center)[#table(").replace(FECHA_FIGURA_TABELA, "  )]")
    return re.sub(r"(?m)^(\s*align: \()([^)]*)(\),)$", lambda m: m.group(1) + re.sub(r"\bauto\b", "left", m.group(2))
                  + m.group(3), t)


# ---------------------------------------------------------------------------------------------- documentos

@dataclass
class Documento:
    origem: str          # caminho relativo a docs/relatorio
    destino: str         # idem
    ctx: Contexto
    ast: dict | None = None


def documentos(relatorio: Path) -> list[Documento]:
    docs = [Documento("montagem/01_resumos.md", "capitulos/abstract.typ", Contexto("frente")),
            Documento("montagem/02_siglas.md", "capitulos/siglas.typ", Contexto("frente"))]
    for k, c in enumerate(CAPITULOS, 1):
        docs.append(Documento(f"{c}.md", f"capitulos/cap{k}.typ", Contexto("capitulo", str(k))))
    docs.append(Documento("bibliografia.md", "capitulos/referencias.typ", Contexto("referencias")))
    docs.append(Documento("anexos/00_indice_anexos.md", "anexos/indice.typ", Contexto("indice_anexos")))
    for a in ANEXOS:
        docs.append(Documento(f"anexos/{a}.md", f"anexos/{a[0]}.typ", Contexto("anexo", a[0])))
    for a in REPOSITORIO:
        docs.append(Documento(f"anexos/repositorio/{a}.md", f"anexos/repositorio/{a}.typ", Contexto("repositorio")))
    for d in docs:
        d.ctx.origem = d.origem
    return docs


def markdown_de(doc: Documento, relatorio: Path) -> str:
    t = (relatorio / doc.origem).read_text(encoding="utf-8")
    if doc.origem.endswith("01_resumos.md"):
        return parte_abstract(t)
    if doc.ctx.tipo == "referencias":
        return parte_bibliografia(t)
    t = limpar_estado(t)
    if doc.ctx.tipo == "capitulo":
        t = tirar_referencias_do_capitulo(t)
    return t


def primeira_passagem(doc: Documento, relatorio: Path, pandoc: str) -> None:
    """Títulos e legendas: fixa os rótulos de todos os documentos antes de ligar as remissões."""
    ast = pandoc_ast(markdown_de(doc, relatorio), pandoc)
    blocos = []
    for b in ast["blocks"]:
        blocos.extend(converter_titulo(b, doc.ctx) if b["t"] == "Header" else [b])
    paisagem = doc.ctx.tipo == "anexo" and doc.ctx.numero in PAISAGEM
    ast["blocks"] = mapear(blocos, f_blocos=lambda bl: converter_legendas(bl, doc.ctx, relatorio / "figuras",
                                                                           paisagem))
    if doc.ctx.tipo == "anexo":
        if doc.ctx.titulo_anexo is None:
            raise ErroConversao(f"{doc.origem}: anexo sem título")
        doc.ctx.rotulos[rotulo("anexo", doc.ctx.numero)] = "auto"
    doc.ast = ast


def segunda_passagem(doc: Documento, rotulos: dict, pandoc: str) -> tuple[str, Remissoes]:
    rem = Remissoes(rotulos=rotulos if doc.ctx.tipo != "repositorio" else {}, origem=doc.origem)
    ast = doc.ast
    blocos = mapear(ast["blocks"], f_inlines=lambda ins: trocar_carateres(ligar_remissoes(ins, rem)))
    if doc.ctx.tipo == "anexo":
        letra = doc.ctx.numero
        paisagem = letra in PAISAGEM
        abre = [RawB(f'#inicio-anexo("{letra}"' + (", quebra: false)" if paisagem else ")"))]
        if paisagem:
            abre.append(RawB("#paisagem["))
        abre.append({"t": "Para", "c": [Raw("#attachment(caption: [")] + doc.ctx.titulo_anexo
                     + [Raw('], numbering: "A")[')]})
        fecha = [RawB(f"] <{rotulo('anexo', letra)}>")] + ([RawB("]")] if paisagem else [])
        blocos = abre + blocos + fecha
    elif doc.ctx.tipo == "referencias":
        blocos = blocos[:1] + [RawB("#[\n#set par(hanging-indent: 1.27cm, justify: false)")] + blocos[1:] + [RawB("]")]
    ast["blocks"] = blocos
    corpo = desembrulhar_tabelas(pandoc_typst(ast, pandoc))
    profundidade = doc.destino.count("/")
    zaza = "../" * profundidade + "zaza.typ"
    return CABECALHO.format(origem=f"docs/relatorio/{doc.origem}", zaza=zaza) + corpo, rem


def converter(relatorio: Path = RELATORIO, saida: Path | None = None) -> dict:
    """Converte tudo e devolve o resumo (ficheiros, rótulos, remissões ligadas e por ligar)."""
    pandoc = executavel("PANDOC", "pandoc")
    saida = saida or relatorio
    docs = documentos(relatorio)
    rotulos = {}
    for d in docs:
        primeira_passagem(d, relatorio, pandoc)
        if d.ctx.tipo != "repositorio":
            repetidos = set(rotulos) & set(d.ctx.rotulos)
            if repetidos:
                raise ErroConversao(f"{d.origem}: rótulos repetidos {sorted(repetidos)}")
            rotulos.update(d.ctx.rotulos)
    resumo = {"ficheiros": [], "ligadas": 0, "por_ligar": [], "rotulos": len(rotulos)}
    for d in docs:
        typ, rem = segunda_passagem(d, rotulos, pandoc)
        destino = saida / d.destino
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(typ.encode("utf-8"))
        resumo["ficheiros"].append(d.destino)
        resumo["ligadas"] += rem.ligadas
        resumo["por_ligar"] += rem.por_ligar
    resumo["tabelas"] = sum(1 for r in rotulos if r.startswith("tab-"))
    resumo["figuras"] = sum(1 for r in rotulos if r.startswith("fig-"))
    return resumo


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--saida", type=Path, help="pasta de destino (por omissão, docs/relatorio)")
    a = p.parse_args(argv)
    r = converter(saida=a.saida)
    print(f"{len(r['ficheiros'])} ficheiros; {r['rotulos']} rótulos ({r['tabelas']} tabelas, {r['figuras']} figuras); "
          f"{r['ligadas']} remissões ligadas; {len(r['por_ligar'])} por ligar")
    for x in r["por_ligar"]:
        print("  por ligar:", x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
