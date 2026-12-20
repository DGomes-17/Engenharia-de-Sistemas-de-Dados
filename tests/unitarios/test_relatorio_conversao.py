"""Testes unitários da conversão do relatório de Markdown para Typst (ADR-0022): regras puras sobre o AST do pandoc."""
from __future__ import annotations

import os
import shutil
import struct
import zlib

import pytest

from src.utils.relatorio_conversao import (
    Contexto,
    ErroConversao,
    Raw,
    Remissoes,
    Str,
    _ref,
    converter_legendas,
    converter_titulo,
    desembrulhar_tabelas,
    dimensao_imagem,
    ler_legenda,
    ligar_remissoes,
    limpar_estado,
    mapear,
    pandoc_ast,
    pandoc_typst,
    parte_abstract,
    parte_bibliografia,
    rotulo,
    tirar_referencias_do_capitulo,
    trocar_carateres,
)

pytestmark = pytest.mark.unitario
ESPACO = {"t": "Space"}


def inlines(frase: str) -> list:
    """«ver Tabela 4.3.» → Str/Space como o pandoc os escreve."""
    saida = []
    for k, palavra in enumerate(frase.split(" ")):
        if k:
            saida.append(ESPACO)
        saida.append(Str(palavra))
    return saida


def titulo(nivel: int, frase: str) -> dict:
    return {"t": "Header", "c": [nivel, ["", [], []], inlines(frase)]}


def png(largura: int, altura: int) -> bytes:
    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados))
    return (b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", struct.pack(">IIBBBBB", largura, altura, 8, 0, 0, 0, 0))
            + bloco(b"IEND", b""))


# ------------------------------------------------------------------------------------------- pré-processamento

def test_rotulos():
    assert rotulo("tab", "4.3") == "tab-4-3"
    assert rotulo("tab", "G.3") == "tab-g-3"
    assert rotulo("cap", "7") == "cap-7"
    assert rotulo("anexo", "G") == "anexo-g"
    assert rotulo("sec", "9.2.1") == "sec-9-2-1"


def test_limpar_estado_tira_so_a_nota_a_seguir_ao_titulo():
    md = "# 2. Viabilidade\n> **Aprovado pelo grupo a 31/10/2026.**\n> segunda linha\n\nTexto.\n> **Aprovado** citação\n"
    assert limpar_estado(md) == "# 2. Viabilidade\n\nTexto.\n> **Aprovado** citação\n"


def test_tirar_referencias_do_capitulo():
    md = "# 9. Análise\n\nTexto.\n\n---\n\n### Fontes usadas neste capítulo\n\n- `docs/x.md`\n"
    assert tirar_referencias_do_capitulo(md) == "# 9. Análise\n\nTexto.\n\n"
    assert tirar_referencias_do_capitulo("# 1. Sem fontes\n") == "# 1. Sem fontes\n"


def test_bibliografia_acaba_no_primeiro_separador_e_abstract_e_obrigatorio():
    assert parte_bibliografia("# Referências\n\nA. (2020).\n---\nnotas de verificação\n") == "# Referências\n\nA. (2020)."
    assert parte_abstract("# Resumo\n\nTexto.\n\n# Abstract\n\nText.\n") == "# Abstract\n\nText.\n"
    with pytest.raises(ErroConversao):
        parte_abstract("# Resumo\n\nTexto.\n")


# ---------------------------------------------------------------------------------------------------- títulos

def test_titulos_de_capitulo_validam_a_numeracao_e_criam_rotulos():
    ctx = Contexto("capitulo", "4", "cap4.md")
    assert converter_titulo(titulo(1, "4. Requisitos"), ctx)[0]["c"][1][0] == "cap-4"
    assert converter_titulo(titulo(2, "4.1 Plano"), ctx)[0]["c"][1][0] == "sec-4-1"
    sem_numero = converter_titulo(titulo(2, "Síntese"), ctx)[0]
    assert sem_numero["c"][1][1] == ["unnumbered"]
    assert converter_titulo(titulo(3, "4.1.1 Detalhe"), ctx)[0]["c"][1][0] == "sec-4-1-1"
    assert ctx.rotulos == {"cap-4": "auto", "sec-4-1": "auto", "sec-4-1-1": "literal"}
    with pytest.raises(ErroConversao, match="fora de ordem"):
        converter_titulo(titulo(2, "4.3 Salto"), ctx)
    with pytest.raises(ErroConversao, match="esperava 5"):
        converter_titulo(titulo(1, "4. Repetido"), Contexto("capitulo", "5", "cap5.md"))


def test_titulo_do_anexo_passa_a_legenda_e_os_outros_descem_um_nivel():
    ctx = Contexto("anexo", "G", "G.md")
    assert converter_titulo(titulo(1, "Anexo G — Resultados completos"), ctx) == []
    assert [x["c"] for x in ctx.titulo_anexo if x["t"] == "Str"] == ["Resultados", "completos"]
    sub = converter_titulo(titulo(2, "G.1 Deteção precoce"), ctx)[0]
    assert sub["c"][0] == 3 and sub["c"][1][0] == "sec-g-1" and ctx.rotulos["sec-g-1"] == "literal"
    with pytest.raises(ErroConversao):
        converter_titulo(titulo(1, "Anexo H — Outro"), Contexto("anexo", "G", "G.md"))


def test_titulos_sem_numero_fora_dos_capitulos():
    abstract = converter_titulo(titulo(1, "Abstract"), Contexto("frente"))[0]
    assert abstract["c"] == ["typst", "#heading(level: 1, numbering: none, outlined: false)[Abstract]"]
    siglas = converter_titulo(titulo(1, "Lista de siglas"), Contexto("frente"))[0]
    assert siglas["c"][1] == "#heading(level: 1, numbering: none)[Lista de siglas]"
    assert converter_titulo(titulo(1, "Índice dos anexos"), Contexto("indice_anexos"))[0]["c"][1].endswith("[Anexos]")
    assert converter_titulo(titulo(2, "Parte"), Contexto("repositorio"))[0]["c"][0] == 3


# --------------------------------------------------------------------------------------------------- legendas

def legenda(frase: str, resto: str = "") -> dict:
    tipo, numero, _, *titulo_ = frase.split(" ")
    forte = [Str(tipo), ESPACO, Str(numero), ESPACO, Str("—"), ESPACO] + inlines(" ".join(titulo_))
    return {"t": "Para", "c": [{"t": "Strong", "c": forte}] + ([ESPACO] + inlines(resto) if resto else [])}


TABELA = {"t": "Table", "c": []}


def test_ler_legenda():
    tipo, numero, titulo_, resto = ler_legenda(legenda("Tabela 4.3 — Perfis de utilização", "(resumo)"))
    assert (tipo, numero) == ("Tabela", "4.3") and titulo_[0] == Str("Perfis") and resto == [Str("(resumo)")]
    assert ler_legenda({"t": "Para", "c": inlines("Tabela 4.3 — sem negrito")}) is None


def test_legenda_de_tabela_envolve_a_tabela_e_aceita_paragrafos_de_legenda_pelo_meio(tmp_path):
    ctx = Contexto("capitulo", "4", "cap4.md")
    nota = {"t": "Para", "c": inlines("Legenda: ● sim")}
    blocos = converter_legendas([legenda("Tabela 4.1 — Plano"), nota, TABELA], ctx, tmp_path, paisagem=False)
    assert blocos[0]["c"][0] == Raw("#figure(kind: table, caption: ")
    assert blocos[1:3] == [nota, TABELA] and blocos[3] == {"t": "RawBlock", "c": ["typst", "] <tab-4-1>"]}
    assert ctx.rotulos == {"tab-4-1": "auto"}


def test_legendas_fora_de_ordem_ou_sem_tabela_falham(tmp_path):
    with pytest.raises(ErroConversao, match="fora de ordem"):
        converter_legendas([legenda("Tabela 4.2 — Salto"), TABELA], Contexto("capitulo", "4"), tmp_path, False)
    with pytest.raises(ErroConversao, match="não tem tabela"):
        converter_legendas([legenda("Tabela 4.1 — Só legenda")], Contexto("capitulo", "4"), tmp_path, False)


def test_legenda_de_figura_le_o_caminho_e_dimensiona_a_imagem(tmp_path):
    (tmp_path / "fig3_1_arquitetura.png").write_bytes(png(1000, 600))
    ctx = Contexto("capitulo", "3", "cap3.md")
    fig = legenda("Figura 3.1 — Arquitetura")
    fig["c"] += [ESPACO, Str("("), {"t": "Code", "c": [["", [], []], "figuras/fig3_1_arquitetura.png"]}, Str(").")]
    bloco = converter_legendas([fig], ctx, tmp_path, paisagem=False)[0]
    assert bloco["c"][0] == Raw('#figure(image("../figuras/fig3_1_arquitetura.png", width: 100%), caption: ')
    assert bloco["c"][-1] == Raw(") <fig-3-1>")


def test_dimensao_da_imagem(tmp_path):
    (tmp_path / "larga.png").write_bytes(png(1000, 600))
    (tmp_path / "alta.png").write_bytes(png(600, 1000))
    (tmp_path / "falso.png").write_bytes(b"GIF89a" + bytes(30))
    assert dimensao_imagem(tmp_path / "larga.png", 15, 19) == "width: 100%"
    assert dimensao_imagem(tmp_path / "alta.png", 15, 19) == "height: 19cm"
    with pytest.raises(ErroConversao):
        dimensao_imagem(tmp_path / "falso.png", 15, 19)


# -------------------------------------------------------------------------------------------------- remissões

ROTULOS = {"tab-4-3": "auto", "tab-4-4": "auto", "tab-4-8": "auto", "tab-6-5": "auto", "tab-6-9": "auto",
           "cap-5": "auto", "cap-6": "auto", "sec-7-2": "auto", "sec-9-2-1": "literal", "anexo-g": "auto"}


def ligar(frase: str, rotulos: dict | None = None) -> tuple[list, Remissoes]:
    rem = Remissoes(ROTULOS if rotulos is None else rotulos, origem="cap.md")
    return ligar_remissoes(inlines(frase), rem), rem


def test_remissao_simples_com_pontuacao():
    saida, rem = ligar("ver Tabela 4.3.")
    assert saida == [Str("ver"), ESPACO, Raw("#ref(<tab-4-3>)"), Str(".")] and rem.ligadas == 1
    saida, _ = ligar("(Capítulo 5)")
    assert saida == [Str("("), Raw("#ref(<cap-5>)"), Str(")")]


def test_remissoes_no_plural_ligam_cada_numero_sem_a_palavra():
    saida, rem = ligar("Tabelas 6.5–6.9")
    assert saida == [Str("Tabelas"), ESPACO, Raw("#ref(<tab-6-5>, supplement: none)"), Str("–"),
                     Raw("#ref(<tab-6-9>, supplement: none)")]
    saida, rem = ligar("Tabelas 4.4 a 4.8")
    assert saida == [Str("Tabelas"), ESPACO, Raw("#ref(<tab-4-4>, supplement: none)"), Str(" a "),
                     Raw("#ref(<tab-4-8>, supplement: none)")] and rem.ligadas == 2


def test_suplementos_proprios_e_titulos_sem_numeracao_do_typst():
    assert ligar("Cap. 6")[0] == [Raw("#ref(<cap-6>, supplement: [Cap.])")]
    assert ligar("Secção 7.2")[0] == [Raw("#ref(<sec-7-2>, supplement: [Secção])")]
    assert ligar("secção 9.2.1")[0] == [Raw("#link(<sec-9-2-1>)[secção 9.2.1]")]
    assert ligar("Anexo G")[0] == [Raw("#ref(<anexo-g>)")]


def test_ponto_e_virgula_quando_o_typst_leria_o_seguinte_como_argumento():
    assert _ref("tab-4-3", None, ROTULOS, "Tabela 4.3", "(")["c"][1] == "#ref(<tab-4-3>);"
    assert _ref("tab-4-3", None, ROTULOS, "Tabela 4.3", ".csv")["c"][1] == "#ref(<tab-4-3>);"
    assert _ref("tab-4-3", None, ROTULOS, "Tabela 4.3", ".")["c"][1] == "#ref(<tab-4-3>)"


def test_remissao_sem_destino_fica_em_texto_e_e_registada():
    saida, rem = ligar("Tabela 9.9")
    assert saida == [Str("Tabela 9.9")] and rem.por_ligar == ["cap.md: Tabela 9.9"]
    saida, rem = ligar("Tabela 9.9", rotulos={})          # material do repositório: não se regista
    assert saida == [Str("Tabela 9.9")] and rem.por_ligar == []


def test_numero_que_nao_e_remissao_fica_como_esta():
    frase = "secção 3 de"                                  # secção de outro documento (sem ponto: não é do relatório)
    assert ligar(frase)[0] == inlines(frase)
    assert ligar("Tabela de custos")[0] == inlines("Tabela de custos")


def test_mapear_nao_entra_no_codigo_nem_nas_ligacoes():
    codigo = {"t": "Code", "c": [["", [], []], "Tabela 4.3"]}
    para = {"t": "Para", "c": inlines("ver Tabela 4.3") + [ESPACO, codigo]}
    rem = Remissoes(ROTULOS)
    [novo] = mapear([para], f_inlines=lambda ins: ligar_remissoes(ins, rem))
    assert novo["c"][2] == Raw("#ref(<tab-4-3>)") and novo["c"][-1] is codigo and rem.ligadas == 1


# -------------------------------------------------------------------------------------------------- carateres

def test_indices_e_expoentes_unicode_passam_a_sub_e_super():
    assert trocar_carateres([Str("10⁻⁶")]) == [Str("10"), Raw("#super[−6]")]
    assert trocar_carateres([Str("xₛ,")]) == [Str("x"), Raw("#sub[s]"), Str(",")]
    assert trocar_carateres([Str("a₁b₂")]) == [Str("a"), Raw("#sub[1]"), Str("b"), Raw("#sub[2]")]
    assert trocar_carateres([Str("✓")]) == [Str("●")]
    assert trocar_carateres([Str("normal")]) == [Str("normal")]


# ---------------------------------------------------------------------------------------------------- tabelas

PANDOC_TABELA = "#figure(\n  align(center)[#table(\n    columns: 2,\n    align: (auto,right,),\n    [a], [b],\n  )]\n  , kind: table\n  )"


def test_desembrulhar_tabelas_e_alinhar_a_esquerda():
    t = desembrulhar_tabelas("Antes\n\n" + PANDOC_TABELA + "\n")
    assert t == "Antes\n\n#align(center)[#table(\n    columns: 2,\n    align: (left,right,),\n    [a], [b],\n  )]\n"
    with pytest.raises(ErroConversao):
        desembrulhar_tabelas(PANDOC_TABELA.replace("  , kind: table\n  )", ""))


# -------------------------------------------------------------------------------------------- com o pandoc

PANDOC = os.environ.get("PANDOC") or shutil.which("pandoc")


@pytest.mark.skipif(not PANDOC, reason="pandoc não encontrado (variável PANDOC ou PATH)")
def test_capitulo_pequeno_de_ponta_a_ponta():
    md = "# 5. Dados\n\n## 5.1 Fontes\n\nVer Tabela 5.1 e o Capítulo 5.\n\n**Tabela 5.1 — Fontes**\n\n| a | b |\n|---|--:|\n| 1 | 2 |\n"
    ctx = Contexto("capitulo", "5", "cap5.md")
    ast = pandoc_ast(md, PANDOC)
    blocos = []
    for b in ast["blocks"]:
        blocos.extend(converter_titulo(b, ctx) if b["t"] == "Header" else [b])
    blocos = mapear(blocos, f_blocos=lambda bl: converter_legendas(bl, ctx, None, False))
    rem = Remissoes(ctx.rotulos)
    ast["blocks"] = mapear(blocos, f_inlines=lambda ins: ligar_remissoes(ins, rem))
    t = desembrulhar_tabelas(pandoc_typst(ast, PANDOC))
    assert "= Dados\n<cap-5>" in t and "== Fontes\n<sec-5-1>" in t
    assert "Ver #ref(<tab-5-1>) e o #ref(<cap-5>)." in t
    assert "#figure(kind: table, caption: [Fontes])[" in t and "] <tab-5-1>" in t
    assert "align: (left,right,)" in t and rem.ligadas == 2
