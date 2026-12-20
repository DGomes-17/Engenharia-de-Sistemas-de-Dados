"""Testes unitários das verificações do relatório em Typst (ADR-0022): regras puras e uma compilação mínima."""
from __future__ import annotations

import csv
import hashlib
import os
import shutil
import struct
import subprocess
import zipfile
import zlib

import pytest

from src.utils.relatorio import (
    atribuicoes_individuais,
    autores_da_capa,
    FONTES,
    LOGOTIPO,
    MARCA_SUBSTITUTO,
    MODELO,
    NUMEROS_CHAVE,
    RAIZ,
    RELATORIO,
    avisos_por_resolver,
    binarios_em_falta,
    calcular_numero,
    caracteres_da_fonte,
    caracteres_usados,
    citacoes,
    comparar_web,
    compilar,
    crc32,
    empacotar,
    entradas_referencias,
    fontes_typ,
    formatar_numero,
    numeros,
    numeros_chave_por_confirmar,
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


# Autores fictícios: os verdadeiros só estão na capa (main.typ) e na linha da equipa (cap. 3), e o verificador lê-os
# da capa, sem os ter escritos no código.
CAPA_FICTICIA = ('#cover(title: [Título], authors: (\n'
                 '  (name: "Ana Exemplo", number: "PG00001"),\n'
                 '  (name: "Rui Fictício", number: "PG00002")),\n'
                 '  "Dezembro, 2026")\n')


def test_autores_da_capa_leem_se_so_de_main_typ_e_cover_typ():
    fontes = {"main.typ": CAPA_FICTICIA, "cover.typ": "#text(size: 10pt, it.name) \\\n#text(size: 10pt, it.number)\n",
              "capitulos/cap1.typ": '(name: "Nome Fora Da Capa", number: "PG99999")\n'}
    assert autores_da_capa(fontes) == ["Ana Exemplo", "PG00001", "Rui Fictício", "PG00002"]
    assert autores_da_capa({"capitulos/cap1.typ": CAPA_FICTICIA}) == []


def test_atribuicoes_individuais_voz_do_grupo():
    # Regra do grupo (14/12/2026): o trabalho é da equipa; nada atribui contribuições a uma pessoa.
    autores = autores_da_capa({"main.typ": CAPA_FICTICIA})
    typ = ("A tarefa X ficou com um só membro, Ana Exemplo (PG00001).\n"
           "Com um só responsável não há revisão. Uma só pessoa fez a carga; o resto da equipa não contribuiu.\n"
           "O responsável de reposição vê o dashboard 7; um só PostgreSQL chegava.\n")
    assert atribuicoes_individuais(typ, "capitulos/cap3.typ", autores) == [
        "um só membro", "Ana Exemplo", "PG00001", "um só responsável", "Uma só pessoa", "não contribuiu"]
    # Os autores contam em qualquer caixa, mas só como palavra inteira.
    assert atribuicoes_individuais("Ver RUI FICTÍCIO e pg00002.\n", "anexos/A.typ", autores) == [
        "RUI FICTÍCIO", "pg00002"]
    assert atribuicoes_individuais("Ana Exemplos e PG000011.\n", "anexos/A.typ", autores) == []
    # A lista de autores (capa e linha da equipa na Tabela 3.1) é permitida.
    assert atribuicoes_individuais(CAPA_FICTICIA, "main.typ", autores) == []
    equipa = "    [Equipa do projeto], [grupo de cinco estudantes: Ana Exemplo (PG00001), Rui Fictício (PG00002)],\n"
    assert atribuicoes_individuais(equipa, "capitulos/cap3.typ", autores) == []
    # Sem a lista de autores, ficam só as frases.
    assert atribuicoes_individuais(typ, "capitulos/cap3.typ") == [
        "um só membro", "um só responsável", "Uma só pessoa", "não contribuiu"]


def test_a_voz_do_grupo_apanha_os_autores_verdadeiros_sem_os_ter_no_codigo():
    """Os nomes e números verdadeiros leem-se da capa do relatório no repositório; o teste só os conta."""
    fontes = fontes_typ(RELATORIO)
    autores = autores_da_capa(fontes)
    n_autores = len(autores)
    assert n_autores == 10                                      # 5 nomes e 5 números na capa
    nao_apanhados = sum(atribuicoes_individuais(f"Parte de {a}.\n", "capitulos/cap9.typ", autores) != [a]
                        for a in autores)
    assert nao_apanhados == 0
    # O relatório cumpre a regra: os autores só estão na capa e na linha da equipa.
    fora_do_sitio = sum(len(atribuicoes_individuais(v, k, autores)) for k, v in fontes.items())
    assert fora_do_sitio == 0
    # Nenhum código nem teste os tem escritos.
    codigo = [p for pasta in ("src", "tests") for p in (RAIZ / pasta).rglob("*.py")]
    com_autores = sum(any(a.lower() in p.read_text(encoding="utf-8", errors="replace").lower() for a in autores)
                      for p in codigo)
    assert com_autores == 0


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


# ------------------------------------------------------------------------------------------ números-chave (E36)

CABECALHO_NUMEROS = "id,descricao,valor_pt,valor_en,ficheiros,contexto,fonte,filtro,agregacao,casas,formato\n"
FONTE_G = "docs/relatorio/anexos/repositorio/G_teste.csv"
DADOS_G = ("modelo,corte,wape,ganho\n"
           "M0,1,0.49,\nM0,2,0.4901,\n"
           "M2,1,0.4200,0.1207\nM2,2,0.4318,\n")
LINHAS_BOAS = [
    f'wape_m2,WAPE do M2,"0,426",0.426,main.typ;capitulos/abstract.typ;capitulos/cap10.typ,,{FONTE_G},modelo=M2,'
    "media(wape),3,",
    f'ganho_m2,Ganho do M2,+12%,,capitulos/cap10.typ,categoria {{}},{FONTE_G},modelo=M2;corte=1,valor(ganho),0,+%',
]
TEXTOS_BONS = {
    "main.typ": "a WAPE desce de 0,490 para 0,426 nos cortes de 2019\n",
    "capitulos/abstract.typ": "WAPE falls from 0.490 to 0.426 in the 2019 cut-offs\n",
    "capitulos/cap10.typ": "// comentário: 0,999\nde 0,490 para 0,426 (categoria +12%, cor +6%)\n",
}


def arvore_numeros(raiz, linhas=LINHAS_BOAS, textos=TEXTOS_BONS, dados=DADOS_G):
    """Raiz de repositório mínima: docs/relatorio com os .typ e o numeros_chave.csv, e a fonte versionada."""
    rel = raiz / "docs" / "relatorio"
    for nome, texto in textos.items():
        (rel / nome).parent.mkdir(parents=True, exist_ok=True)
        (rel / nome).write_text(texto, encoding="utf-8")
    (raiz / FONTE_G).parent.mkdir(parents=True, exist_ok=True)
    (raiz / FONTE_G).write_text(dados, encoding="utf-8")
    (rel / NUMEROS_CHAVE).write_text(CABECALHO_NUMEROS + "".join(f"{x}\n" for x in linhas), encoding="utf-8")
    return rel


def test_formatar_numero_em_portugues_e_em_ingles():
    assert formatar_numero(0.4259134323275895, 3) == "0,426"
    assert formatar_numero(0.4259134323275895, 3, lingua="en") == "0.426"
    assert formatar_numero(-0.06413675881869702, 3) == "−0,064"          # sinal de menos tipográfico (U+2212)
    assert formatar_numero(0.03382284873067609, 3, "+") == "+0,034"
    assert formatar_numero(0.330749354005168, 1, "%") == "33,1%"
    assert formatar_numero(0.330749354005168, 1, "%", lingua="en") == "33.1%"
    assert formatar_numero(0.12069913934729504, 0, "+%") == "+12%"
    assert formatar_numero(0.29961832061068705, 1, "%") == "30,0%"
    assert formatar_numero(1226, 0) == "1~226"                           # espaço inseparável do Typst nos milhares
    assert formatar_numero(1226, 0, lingua="en") == "1,226"
    assert formatar_numero(-0.0004, 3) == "0,000"                        # nunca «−0,000»
    assert formatar_numero(0.0005, 3) == "0,001"                         # metade para cima, sobre o valor decimal


def test_calcular_numero_filtros_e_agregacoes(tmp_path):
    (tmp_path / "f.csv").write_text("periodo,modelo,valor,acima,abaixo\n2019,A,0.5,1,3\n2019,B,0.3,2,2\n"
                                    "2018,A,0.1,0,4\n2019-12,A,-0.2,1,1\n", encoding="utf-8")

    def calc(filtro, agregacao, fonte="f.csv"):
        return calcular_numero({"fonte": fonte, "filtro": filtro, "agregacao": agregacao}, tmp_path)

    assert calc("periodo=2019;modelo=A", "valor(valor)") == 0.5
    assert calc("periodo=2019", "media(valor)") == pytest.approx(0.4)
    assert calc("periodo^=2019", "soma(acima)") == 4
    assert calc("periodo^=2019", "soma(acima+abaixo)") == 10
    assert calc("valor<0", "contagem()") == 1
    assert calc("valor>=0.3;periodo!=2018", "contagem()") == 2
    assert calc("modelo=Z", "contagem()") == 0
    assert calc("periodo^=2019", "razao(acima/acima+abaixo)") == pytest.approx(4 / 10)
    extremos = (calc("", "max(valor)"), calc("", "min(valor)"), calc("", "mediana(valor)"))
    assert extremos == pytest.approx((0.5, -0.2, 0.2))
    with pytest.raises(ValueError, match="1 linha"):
        calc("periodo=2019", "valor(valor)")
    with pytest.raises(ValueError, match="nenhuma linha"):
        calc("modelo=Z", "media(valor)")
    with pytest.raises(ValueError, match="coluna"):
        calc("loja=1", "contagem()")
    with pytest.raises(ValueError, match="coluna"):
        calc("", "media(preco)")
    with pytest.raises(ValueError, match="agregação"):
        calc("", "desvio(valor)")
    with pytest.raises(ValueError, match="denominador"):
        calc("periodo=2018", "razao(abaixo/acima)")                   # Σacima = 0: falha legível, não ZeroDivisionError
    with pytest.raises(ValueError, match="número"):
        calc("periodo=2019", "media(modelo)")                         # texto (ou célula vazia) onde se espera um número
    for fonte in ("../fora.csv", "data/bruto.csv", "docs/relatorio/build/x.csv", "f.parquet"):
        with pytest.raises(ValueError, match="fonte"):
            calc("", "contagem()", fonte=fonte)


def test_numeros_chave_trocar_0426_por_0427_num_typ_falha_e_repor_volta_a_passar(tmp_path):
    rel = arvore_numeros(tmp_path)
    assert numeros_chave_por_confirmar(rel) == (2, [])
    main = rel / "main.typ"
    original = main.read_text(encoding="utf-8")
    main.write_text(original.replace("0,426", "0,427"), encoding="utf-8")
    n, problemas = numeros_chave_por_confirmar(rel)
    assert n == 2 and len(problemas) == 1
    assert "wape_m2" in problemas[0] and "main.typ" in problemas[0] and "0,426" in problemas[0]
    main.write_text(original, encoding="utf-8")
    assert numeros_chave_por_confirmar(rel) == (2, [])


@pytest.mark.parametrize("texto", ["de 0,490 para 0,4261", "de 0,490 para −0,426", "de 0,490 para 10,426",
                                   "// de 0,490 para 0,426"])
def test_numeros_chave_so_contam_valores_exatos_fora_dos_comentarios(tmp_path, texto):
    rel = arvore_numeros(tmp_path, textos={**TEXTOS_BONS, "main.typ": texto + "\n"})
    _, problemas = numeros_chave_por_confirmar(rel)
    assert len(problemas) == 1 and "main.typ" in problemas[0]


def test_numeros_chave_contexto_e_formato_ingles_do_abstract(tmp_path):
    # o contexto prende o número à frase; no Abstract procura-se o formato inglês
    rel = arvore_numeros(tmp_path, textos={**TEXTOS_BONS, "capitulos/cap10.typ": "de 0,490 para 0,426; +12%\n"})
    _, problemas = numeros_chave_por_confirmar(rel)
    assert len(problemas) == 1 and "ganho_m2" in problemas[0] and "categoria +12%" in problemas[0]
    rel = arvore_numeros(tmp_path / "en", textos={**TEXTOS_BONS, "capitulos/abstract.typ": "from 0.490 to 0,426\n"})
    _, problemas = numeros_chave_por_confirmar(rel)
    assert len(problemas) == 1 and "abstract.typ" in problemas[0] and "0.426" in problemas[0]


def test_numeros_chave_contextos_alternativos_nao_aceitam_o_mesmo_numero_noutra_frase(tmp_path):
    # «a || b»: cada ficheiro tem de ter uma das frases. Um 0,426 noutra frase (H-02) não substitui o da conclusão.
    linha = (f'wape_m2,WAPE do M2,"0,426",,main.typ;capitulos/cap10.typ,"0,490 para {{}} || {{}} contra 0,490",'
             f"{FONTE_G},modelo=M2,media(wape),3,")
    textos = {"main.typ": "a WAPE desce de 0,490 para 0,426\n",
              "capitulos/cap10.typ": "WAPE 0,426 contra 0,490; a H-02 levou-a de 0,412 para 0,426\n"}
    assert numeros_chave_por_confirmar(arvore_numeros(tmp_path / "a", linhas=[linha], textos=textos)) == (1, [])
    textos["capitulos/cap10.typ"] = textos["capitulos/cap10.typ"].replace("0,426 contra", "0,427 contra")
    _, problemas = numeros_chave_por_confirmar(arvore_numeros(tmp_path / "b", linhas=[linha], textos=textos))
    assert len(problemas) == 1 and "cap10.typ" in problemas[0] and "«0,426 contra 0,490»" in problemas[0]


def test_numeros_chave_recusa_valores_e_linhas_mal_formados(tmp_path):
    linhas = [
        LINHAS_BOAS[0].replace('"0,426"', '"0,427"'),                                    # CSV diferente dos dados
        LINHAS_BOAS[1],
        LINHAS_BOAS[1],                                                                  # identificador repetido
        f"sem_en,x,\"0,426\",,capitulos/abstract.typ,,{FONTE_G},modelo=M2,media(wape),3,",  # Abstract sem valor_en
        f"sem_marca,x,+12%,,capitulos/cap10.typ,categoria,{FONTE_G},modelo=M2;corte=1,valor(ganho),0,+%",
        f"sem_typ,x,\"0,426\",,capitulos/cap99.typ,,{FONTE_G},modelo=M2,media(wape),3,",
        "sem_fonte,x,1,,main.typ,,docs/relatorio/anexos/repositorio/G_nao_existe.csv,,contagem(),0,",
    ]
    rel = arvore_numeros(tmp_path, linhas=linhas)
    n, problemas = numeros_chave_por_confirmar(rel)
    texto = "\n".join(problemas)
    assert n == 7 and len(problemas) == 6, texto
    assert "wape_m2: o CSV diz «0,427»" in texto and "dá «0,426»" in texto
    assert "ganho_m2: identificador repetido" in texto
    assert "sem_en:" in texto and "valor_en" in texto
    assert "sem_marca:" in texto and "{}" in texto
    assert "sem_typ:" in texto and "cap99.typ" in texto
    assert "sem_fonte:" in texto and "G_nao_existe.csv" in texto
    (rel / NUMEROS_CHAVE).write_text("id,valor_pt\nx,1\n", encoding="utf-8")
    assert numeros_chave_por_confirmar(rel)[1][0].startswith(f"{NUMEROS_CHAVE}: faltam as colunas")


def test_numeros_chave_do_relatorio_conferem_com_os_csv_versionados():
    n, problemas = numeros_chave_por_confirmar(RELATORIO)
    assert n >= 40 and problemas == [], "\n".join(problemas)


def test_numeros_chave_do_relatorio_trocar_0426_por_0427_no_resumo_falha(tmp_path):
    """O critério do E36 na árvore real: só com os CSV versionados e os .typ, sem bases de dados."""
    with (RELATORIO / NUMEROS_CHAVE).open(encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    copiar = {f"docs/relatorio/{NUMEROS_CHAVE}"} | {x["fonte"] for x in linhas}
    copiar |= {f"docs/relatorio/{t.strip()}" for x in linhas for t in x["ficheiros"].split(";") if t.strip()}
    for rel_ in copiar:
        (tmp_path / rel_).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RAIZ / rel_, tmp_path / rel_)
    rel = tmp_path / "docs" / "relatorio"
    assert numeros_chave_por_confirmar(rel) == (len(linhas), [])
    main = rel / "main.typ"
    original = main.read_text(encoding="utf-8")
    assert "0,426" in original
    main.write_text(original.replace("0,426", "0,427"), encoding="utf-8")
    _, problemas = numeros_chave_por_confirmar(rel)
    assert problemas and all("main.typ" in p and "0,426" in p for p in problemas)
    main.write_text(original, encoding="utf-8")
    assert numeros_chave_por_confirmar(rel) == (len(linhas), [])


def test_fontes_dos_numeros_chave_estao_no_git():
    git = shutil.which("git")
    if not git:
        pytest.skip("git não encontrado")
    with (RELATORIO / NUMEROS_CHAVE).open(encoding="utf-8", newline="") as f:
        fontes = sorted({x["fonte"] for x in csv.DictReader(f)})
    r = subprocess.run([git, "ls-files", "--error-unmatch", *fontes], cwd=RAIZ, capture_output=True, text=True)
    if "not a git repository" in r.stderr:
        pytest.skip("fora de um repositório Git")
    assert r.returncode == 0, r.stderr


def test_comando_numeros_mostra_o_resultado(tmp_path, capsys):
    rel = arvore_numeros(tmp_path)
    assert numeros(rel) == 0
    assert "OK" in capsys.readouterr().out
    (rel / "main.typ").write_text("nada\n", encoding="utf-8")
    assert numeros(rel) == 1
    assert "FALHA" in capsys.readouterr().out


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
