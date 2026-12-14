"""Testes unitários das verificações do relatório em Typst (ADR-0022): regras puras e uma compilação mínima."""
from __future__ import annotations

import hashlib
import os
import shutil
import struct
import zipfile
import zlib

import pytest

from src.utils.relatorio import (
    atribuicoes_individuais,
    FONTES,
    LOGOTIPO,
    MARCA_SUBSTITUTO,
    MODELO,
    RELATORIO,
    avisos_por_resolver,
    binarios_em_falta,
    caracteres_da_fonte,
    caracteres_usados,
    citacoes,
    comparar_web,
    compilar,
    crc32,
    empacotar,
    entradas_referencias,
    paginas_pdf,
    palavras_proibidas,
    png_substituto,
    preparar_fonte,
    remissoes_por_ligar,
    verificar_citacao,
)

pytestmark = pytest.mark.unitario


def test_crc32():
    assert crc32(b"") == "00000000"
    assert crc32(b"abc") == "352441c2"


def test_o_modelo_do_grupo_no_repositorio_e_o_do_projeto_web():
    """`template.typ` e `cover.typ` nunca se alteram: as regras próprias vivem em `zaza.typ`."""
    for nome in ("template.typ", "cover.typ"):
        dados = (RELATORIO / nome).read_bytes()
        assert (hashlib.sha256(dados).hexdigest(), crc32(dados)) == MODELO[nome], nome


# --------------------------------------------------------------------------------------------------- binários

def test_png_substituto_e_valido_e_tem_a_marca():
    dados = png_substituto()
    assert dados[:8] == b"\x89PNG\r\n\x1a\n" and MARCA_SUBSTITUTO in dados
    assert struct.unpack(">II", dados[16:24]) == (1, 1)
    idat = dados.index(b"IDAT")
    comprimento = struct.unpack(">I", dados[idat - 4:idat])[0]
    assert zlib.decompress(dados[idat + 4:idat + 4 + comprimento]) == b"\x00\x80"


def test_binarios_em_falta(tmp_path):
    assert len(binarios_em_falta(tmp_path)) == len(FONTES) + 1
    (tmp_path / "fonts").mkdir()
    for nome in FONTES:
        (tmp_path / nome).write_bytes(b"outra fonte")
    (tmp_path / "images").mkdir()
    (tmp_path / LOGOTIPO).write_bytes(png_substituto())
    falta = binarios_em_falta(tmp_path)
    assert len(falta) == len(FONTES) + 1
    assert all("CRC32" in f for f in falta[:-1]) and "substituto" in falta[-1]
    # um logótipo que não é o substituto também tem de ser o do modelo
    (tmp_path / LOGOTIPO).write_bytes(b"outro logotipo")
    assert "CRC32" in binarios_em_falta(tmp_path)[-1]


def test_avisos_por_resolver_so_perdoa_a_calibri_do_modelo():
    calibri = "\\\\?\\docs/relatorio\\template.typ:4:17: warning: unknown font family: calibri"
    outro = "docs/relatorio/capitulos/c1.typ:9:2: warning: unknown font family: calibri"
    remissao = "docs/relatorio/template.typ:12:3: warning: label is not attached to anything"
    assert avisos_por_resolver([calibri, outro, remissao], so_fontes_do_modelo=True) == [outro, remissao]
    # com as fontes do sistema a Calibri existe: um aviso destes seria outra coisa e conta
    assert avisos_por_resolver([calibri], so_fontes_do_modelo=False) == [calibri]


def test_comparar_web_confere_o_logotipo(tmp_path, capsys):
    for nome, (sha, _) in MODELO.items():
        (tmp_path / nome).write_bytes((RELATORIO / nome).read_bytes())
    for nome in FONTES:
        (tmp_path / nome).parent.mkdir(exist_ok=True)
        (tmp_path / nome).write_bytes((RELATORIO / nome).read_bytes())
    (tmp_path / "images").mkdir()
    (tmp_path / LOGOTIPO).write_bytes((RELATORIO / LOGOTIPO).read_bytes())
    assert comparar_web(tmp_path) == 0
    (tmp_path / LOGOTIPO).write_bytes(b"outro logotipo")
    assert comparar_web(tmp_path) == 1
    assert "DIFERENTE" in capsys.readouterr().out.splitlines()[-1]


def relatorio_minimo(raiz, corpo="= Olá\n\nTexto.\n"):
    (raiz / "capitulos").mkdir(parents=True)
    (raiz / "main.typ").write_text('#include "capitulos/um.typ"\n#image("images/uminho.png", width: 1cm)\n',
                                   encoding="utf-8")
    (raiz / "capitulos" / "um.typ").write_text(corpo, encoding="utf-8")
    (raiz / "figuras").mkdir()
    (raiz / "figuras" / "f.png").write_bytes(png_substituto().replace(MARCA_SUBSTITUTO, b"x" * len(MARCA_SUBSTITUTO)))
    return raiz


def test_preparar_fonte_usa_uma_copia_com_o_substituto_so_se_faltar_o_logotipo(tmp_path):
    rel = relatorio_minimo(tmp_path / "relatorio")
    for nome in ("figuras/fig.typ", "anexos/repositorio/G.csv", "montagem/velho.typ", "build/antigo.pdf"):
        (rel / nome).parent.mkdir(parents=True, exist_ok=True)
        (rel / nome).write_text("x", encoding="utf-8")
    copia = preparar_fonte(rel, rel / "build")
    assert copia == rel / "build" / "fonte"
    assert (copia / "capitulos" / "um.typ").exists() and (copia / "figuras" / "f.png").exists()
    # figuras desenhadas em Typst e dados em CSV também se leem ao compilar; montagem/ e build/ não entram
    assert (copia / "figuras" / "fig.typ").exists() and (copia / "anexos" / "repositorio" / "G.csv").exists()
    assert not (copia / "montagem").exists() and not (copia / "build").exists()
    assert MARCA_SUBSTITUTO in (copia / LOGOTIPO).read_bytes() and not (rel / LOGOTIPO).exists()
    (rel / "images").mkdir()
    (rel / LOGOTIPO).write_bytes(b"logotipo verdadeiro")
    assert preparar_fonte(rel, rel / "build") == rel


def test_paginas_pdf(tmp_path):
    pdf = tmp_path / "a.pdf"
    pdf.write_bytes(b"%PDF-1.7\n1 0 obj\n<</Type /Pages /Count 149 /Kids [2 0 R]>>\nendobj\n")
    assert paginas_pdf(pdf) == 149
    pdf.write_bytes(b"%PDF-1.7\n")
    assert paginas_pdf(pdf) is None


# ------------------------------------------------------------------------------------------------------ texto

def test_remissoes_por_ligar_ignora_codigo_comentarios_e_outros_documentos():
    typ = ("// Tabela 1.1 num comentário\nVer Tabela 4.3, #ref(<tab-4-4>) e `Tabela 9.9`.\n"
           "O detalhe está na secção 3 de `docs/auditoria.md`; ver a secção 3.2 e o Anexo G.\n")
    assert remissoes_por_ligar(typ) == ["Tabela 4.3", "secção 3.2", "Anexo G"]


def test_palavras_proibidas():
    typ = "Isto garante a carga e Assegura o resto; `garantir` em código e a garagem não contam.\n"
    assert palavras_proibidas(typ) == ["garante", "Assegura"]


def test_atribuicoes_individuais_voz_do_grupo():
    # Regra do grupo (14/12/2026): o trabalho é da equipa; nada atribui contribuições a uma pessoa.
    typ = ("A partir de 09/11, o trabalho ficou a cargo de um só membro, Diogo Borges.\n"
           "Com um só responsável, o PR não tem revisão. Uma só pessoa fez tudo; os outros não contribuíram.\n"
           "O responsável de reposição vê o dashboard 7; um só PostgreSQL chegava.\n")
    assert atribuicoes_individuais(typ, "capitulos/cap3.typ") == [
        "um só membro", "Diogo Borges", "um só responsável", "Uma só pessoa", "não contribuíram"]
    # A lista de autores (capa e linha da equipa na Tabela 3.1) é permitida.
    assert atribuicoes_individuais('(name: "Diogo Borges", number: "PG64174"),\n', "main.typ") == []
    equipa = "    [Equipa do projeto], [grupo de cinco estudantes: Diogo Borges (PG64174), Tiago Mendes (PG64031)],\n"
    assert atribuicoes_individuais(equipa, "capitulos/cap3.typ") == []


def test_citacoes_entre_parenteses_e_narrativas():
    texto = ("Segundo Skenderi et al. (2022), a tarefa é nova (Kimball & Ross, 2013; Hyndman & Koehler, 2006). "
             "A licença (Docker Inc., s.d.-b) e o Docker Inc. (s.d.-a).")
    assert citacoes(texto) == [("Kimball & Ross", "2013"), ("Hyndman & Koehler", "2006"), ("Docker Inc.", "s.d.-b"),
                               ("Segundo Skenderi et al.", "2022"), ("Docker Inc.", "s.d.-a")]


REFERENCIAS = """#heading(level: 1, numbering: none)[Referências]
#[
#set par(hanging-indent: 1.27cm)
Docker Inc. (s.d.-a). Docker Compose.

Kimball, R., & Ross, M. (2013). The data warehouse toolkit.

Metabase. (s.d.-a). Documentação.

Metabase. (s.d.-b). Licença.

Skenderi, G., Joppi, C., & Cristani, M. (2022). Well googled is half done.
]
"""


def test_citacoes_face_a_lista_de_referencias():
    entradas = entradas_referencias(REFERENCIAS)
    assert entradas[1] == ("Kimball, R., & Ross, M", "2013") and len(entradas) == 5
    assert verificar_citacao("Kimball & Ross", "2013", entradas) == "ok"
    assert verificar_citacao("Skenderi et al.", "2022", entradas) == "ok"
    assert verificar_citacao("Segundo Skenderi et al.", "2022", entradas) == "ok"      # palavra antes do autor
    assert verificar_citacao("Google Trends", "2015", entradas) == "sem referência"
    assert verificar_citacao("Docker Inc.", "s.d.-a", entradas) == "ok"
    assert verificar_citacao("Docker Inc.", "s.d.-b", entradas) == "sem referência"
    assert verificar_citacao("Kimball & Ross", "2014", entradas) == "sem referência"
    assert verificar_citacao("Metabase", "s.d.", entradas) == "ambígua"
    assert verificar_citacao("Metabase", "s.d.-b", entradas) == "ok"


# ------------------------------------------------------------------------------------------------------ glifos

def fonte_sintetica(formato: int, intervalos: list[tuple[int, int]]) -> bytes:
    """TrueType mínimo só com a tabela cmap (formato 4 ou 12) que dá um glifo a cada código dos intervalos."""
    if formato == 4:
        segmentos = intervalos + [(0xFFFF, 0xFFFF)]
        n = len(segmentos)
        corpo = struct.pack(">HHHH", 2 * n, 0, 0, 0)
        corpo += struct.pack(f">{n}H", *(f for _, f in segmentos)) + b"\x00\x00"
        corpo += struct.pack(f">{n}H", *(i for i, _ in segmentos))
        corpo += struct.pack(f">{n}h", *([1 - i for i, _ in intervalos] + [1]))
        corpo += struct.pack(f">{n}H", *([0] * n))
        sub = struct.pack(">HHH", 4, 6 + len(corpo), 0) + corpo
    else:
        corpo = b"".join(struct.pack(">III", i, f, 1) for i, f in intervalos)
        sub = struct.pack(">HHIII", 12, 0, 16 + len(corpo), 0, len(intervalos)) + corpo
    cmap = struct.pack(">HH", 0, 1) + struct.pack(">HHI", 3, 10 if formato == 12 else 1, 12) + sub
    return struct.pack(">IHHHH", 0x00010000, 1, 16, 0, 0) + struct.pack(">4sIII", b"cmap", 0, 28, len(cmap)) + cmap


@pytest.mark.parametrize("formato", [4, 12])
def test_carateres_com_glifo_na_fonte(formato):
    codigos = caracteres_da_fonte(fonte_sintetica(formato, [(0x41, 0x43), (0xE1, 0xE1)]))
    assert codigos == {0x41, 0x42, 0x43, 0xE1}


def test_fonte_sem_cmap_falha():
    with pytest.raises(ValueError):
        caracteres_da_fonte(struct.pack(">IHHHH", 0x00010000, 1, 16, 0, 0) + struct.pack(">4sIII", b"head", 0, 28, 0))


def test_carlito_tem_os_carateres_mais_usados_se_estiver_presente():
    regular = RELATORIO / "fonts" / "Carlito-Regular.ttf"
    if not regular.exists():
        pytest.skip("fonts/Carlito-Regular.ttf ainda não está no repositório")
    codigos = caracteres_da_fonte(regular.read_bytes())
    assert {ord(c) for c in "AÁÃÇçéêíóõú—–«»"} <= codigos


def test_carateres_usados_ignora_o_codigo():
    assert caracteres_usados("Olá → mundo `código ü`\n// comentário ñ\n") == {"á", "→"}
    assert caracteres_usados('Diz "olá"') == {"á", "“", "”"}


# ---------------------------------------------------------------------------------------------------- empacotar

def test_empacotar_recusa_sem_binarios_e_nunca_leva_o_substituto(tmp_path, capsys):
    rel = relatorio_minimo(tmp_path / "relatorio")
    (rel / "images").mkdir()
    (rel / LOGOTIPO).write_bytes(png_substituto())
    # figuras desenhadas em Typst e dados em CSV também se leem ao compilar; scripts, montagem/ e build/ não
    for nome in ("figuras/fig.typ", "anexos/repositorio/G.csv", "anexos/gerar.py", "montagem/velho.typ",
                 "build/antigo.typ"):
        (rel / nome).parent.mkdir(parents=True, exist_ok=True)
        (rel / nome).write_text("x", encoding="utf-8")
    assert empacotar(rel) == 1
    assert empacotar(rel, incompleto=True) == 0
    with zipfile.ZipFile(rel / "build" / "relatorio-typst.zip") as z:
        nomes = set(z.namelist())
    assert nomes == {"main.typ", "capitulos/um.typ", "figuras/f.png", "figuras/fig.typ", "anexos/repositorio/G.csv"}
    assert "projeto NOVO" in capsys.readouterr().out


# -------------------------------------------------------------------------------------------- com o Typst

TYPST = os.environ.get("TYPST") or shutil.which("typst")


@pytest.mark.skipif(not TYPST, reason="typst não encontrado (variável TYPST ou PATH)")
def test_compilar_documento_minimo_com_o_logotipo_substituto(tmp_path):
    rel = relatorio_minimo(tmp_path / "relatorio")
    c = compilar(rel)
    assert c.codigo == 0 and not c.erros and c.substituto
    assert paginas_pdf(c.pdf) == 1
    rel_erro = relatorio_minimo(tmp_path / "erro", corpo="#funcao-que-nao-existe()\n")
    c = compilar(rel_erro)
    assert c.codigo != 0 and c.erros and "funcao-que-nao-existe" in c.erros[0]
