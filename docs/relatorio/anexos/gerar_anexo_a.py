"""Anexo A (dicionário de dados), gerado a partir dos catálogos das duas bases (ADR-0022).

Lê `visuelle_origem` e `visuelle_dw` em transações só de leitura:
  * estrutura: pg_attribute (colunas e tipos), pg_constraint (PK, FK, UNIQUE, CHECK) e pg_description
    (comentários SQL);
  * contagens: count(*) de cada tabela e de cada vista.
Junta-lhes as descrições curadas de `repositorio/A_descricoes.csv` e escreve:
  * `A.typ`: a origem e o esquema `dw` ao nível da coluna; `raw`, `stg`, `ml` e `ctl` ao nível da tabela; no fim,
    inclui `repositorio/A_aditividade.typ` (A.4, aditividade das medidas), que é curado à mão;
  * `repositorio/A_dicionario_completo.typ`: todos os esquemas ao nível da coluna (não entra no PDF; compila à parte).

`A_descricoes.csv` tem as colunas objeto, coluna (vazia = descrição da tabela), modo e descricao (markup Typst):
  * modo «complementa»: usa-se só quando o objeto não tem comentário SQL;
  * modo «sobrepoe»: substitui o comentário SQL, para o corrigir ou lhe juntar uma ressalva;
  * `{cap-6}` e `{tab-6-8}` são remissões: no A.typ passam a #ref, no dicionário completo a texto.
Uma coluna sem comentário SQL nem descrição curada fica «não documentado»: nenhum significado é inferido só do nome.

Uso, na raiz do repositório: python docs/relatorio/anexos/gerar_anexo_a.py [--env CAMINHO/.env] [--saida PASTA]
"""
# ruff: noqa: E501  (o texto fixo do anexo tem um parágrafo por linha)
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ))

import psycopg2  # noqa: E402
from psycopg2 import sql  # noqa: E402

from src.config import FICHEIRO_ENV, BaseDados, carregar_config  # noqa: E402

DESCRICOES = AQUI / "repositorio" / "A_descricoes.csv"
ADITIVIDADE = AQUI / "repositorio" / "A_aditividade.typ"   # secção A.4, curada à mão (não vem dos catálogos)
ESQUEMAS_ORIGEM = ("origem",)
ESQUEMAS_DW = ("raw", "stg", "dw", "ml", "ctl")
NIVEL_COLUNA_NO_ANEXO = ("origem", "dw")       # os outros esquemas aparecem no A.3, ao nível da tabela

SQL_COLUNAS = """
SELECT n.nspname, c.relname, c.relkind, a.attnum, a.attname, format_type(a.atttypid, a.atttypmod),
       a.attnotnull, col_description(c.oid, a.attnum), obj_description(c.oid, 'pg_class')
  FROM pg_attribute a
  JOIN pg_class c ON c.oid = a.attrelid
  JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = ANY(%s) AND c.relkind IN ('r', 'p', 'v') AND a.attnum > 0 AND NOT a.attisdropped
 ORDER BY 1, 2, 4"""
SQL_RESTRICOES = """
SELECT n.nspname, c.relname, k.contype, k.conkey,
       (SELECT rn.nspname || '.' || r.relname FROM pg_class r JOIN pg_namespace rn ON rn.oid = r.relnamespace
         WHERE r.oid = k.confrelid),
       pg_get_constraintdef(k.oid)
  FROM pg_constraint k
  JOIN pg_class c ON c.oid = k.conrelid
  JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = ANY(%s) AND k.contype IN ('p', 'f', 'u', 'c')
 ORDER BY 1, 2, k.contype, k.conname"""


# ------------------------------------------------------------------------------------------------ modelo


@dataclass
class Coluna:
    nome: str
    tipo: str
    nula: bool
    comentario: str | None
    chave: list[str] = field(default_factory=list)
    dominio: list[str] = field(default_factory=list)


@dataclass
class Objeto:
    esquema: str
    nome: str
    vista: bool
    comentario: str | None
    colunas: list[Coluna] = field(default_factory=list)
    linhas: int = 0
    entre_colunas: list[str] = field(default_factory=list)     # restrições CHECK sobre várias colunas

    @property
    def completo(self) -> str:
        return f"{self.esquema}.{self.nome}"


# ------------------------------------------------------------------------------------------------ leitura


def ligar(base: BaseDados):
    ligacao = psycopg2.connect(host=base.host, port=base.porta, dbname=base.nome, user=base.utilizador,
                               password=base.palavra_passe, connect_timeout=5)
    ligacao.set_session(readonly=True, autocommit=False)
    return ligacao


def ler_catalogo(ligacao, esquemas: tuple[str, ...]) -> dict[str, Objeto]:
    objetos: dict[str, Objeto] = {}
    with ligacao.cursor() as cur:
        cur.execute(SQL_COLUNAS, (list(esquemas),))
        for esq, rel, kind, _num, col, tipo, nao_nula, com_col, com_obj in cur.fetchall():
            o = objetos.setdefault(f"{esq}.{rel}", Objeto(esq, rel, kind == "v", com_obj))
            o.colunas.append(Coluna(col, tipo, not nao_nula, com_col))
        por_num = {}
        cur.execute("""SELECT n.nspname || '.' || c.relname, a.attnum, a.attname FROM pg_attribute a
                         JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace
                        WHERE n.nspname = ANY(%s) AND a.attnum > 0""", (list(esquemas),))
        for obj, num, col in cur.fetchall():
            por_num[(obj, num)] = col
        cur.execute(SQL_RESTRICOES, (list(esquemas),))
        for esq, rel, tipo, conkey, referida, definicao in cur.fetchall():
            o = objetos.get(f"{esq}.{rel}")
            if o is None:
                continue
            nomes = [por_num[(o.completo, k)] for k in conkey]
            aplicar_restricao(o, tipo, nomes, referida, definicao)
        for o in objetos.values():
            cur.execute(sql.SQL("SELECT count(*) FROM {}.{}").format(sql.Identifier(o.esquema),
                                                                     sql.Identifier(o.nome)))
            o.linhas = cur.fetchone()[0]
    ligacao.rollback()
    return objetos


def aplicar_restricao(o: Objeto, tipo: str, nomes: list[str], referida: str | None, definicao: str) -> None:
    colunas = {c.nome: c for c in o.colunas}
    if tipo == "c" and len(nomes) > 1:
        o.entre_colunas.append(dominio(definicao, True))     # escrita uma vez, depois da tabela
        return
    for nome in nomes:
        c = colunas[nome]
        outras = [x for x in nomes if x != nome]
        if tipo == "p":
            c.chave.insert(0, "PK" if not outras else f"PK composta (com {', '.join(outras)})")
        elif tipo == "f":
            c.chave.append(f"FK → {referida}")
        elif tipo == "u":
            c.chave.append("único" if not outras else f"único em conjunto com {', '.join(outras)}")
        elif tipo == "c":
            c.dominio.append(dominio(definicao, len(nomes) > 1))


RE_CAST = re.compile(r"::(?:character varying|double precision|timestamp(?: with(?:out)? time zone)?|"
                     r"[a-z_]+)(?:\[\])?")
RE_ANY = re.compile(r"= ANY \(\(?ARRAY\[(.*?)\]\)?\)")
RE_PARENTESES_SIMPLES = re.compile(r"\((-?[\w.']+)\)")


def sem_parenteses_exteriores(e: str) -> str:
    while e.startswith("(") and e.endswith(")"):
        nivel = 0
        for i, ch in enumerate(e):
            nivel += {"(": 1, ")": -1}.get(ch, 0)
            if nivel == 0 and i < len(e) - 1:
                return e
        e = e[1:-1].strip()
    return e


def dominio(definicao: str, varias: bool) -> str:
    """Texto legível de uma restrição CHECK (sem conversões de tipo; ANY(ARRAY[...]) como IN ou lista de valores)."""
    e = definicao.removeprefix("CHECK ").strip()
    e = RE_CAST.sub("", e)
    e = re.sub(r"'(-?\d+(?:\.\d+)?)'", r"\1", e)          # '-2'::integer → -2
    e = RE_ANY.sub(lambda m: "IN (" + m.group(1) + ")", e)
    anterior = None
    while anterior != e:
        anterior, e = e, RE_PARENTESES_SIMPLES.sub(r"\1", e)
    e = sem_parenteses_exteriores(e)
    m = re.fullmatch(r"\(?\w+\)? IN \((.*)\)", e)
    if m and not varias:
        return "valores: " + ", ".join(v.strip().strip("'") for v in m.group(1).split(","))
    return e


# ------------------------------------------------------------------------------------------------ escrita


def esc(texto: str) -> str:
    """Texto simples → markup Typst (escapa os carateres com significado)."""
    saida = []
    for i, ch in enumerate(texto):
        if ch in "\\#$*_<>@[]`~\"'":
            saida.append("\\" + ch)
        elif ch == "/" and texto[i + 1:i + 2] in ("/", "*"):
            saida.append("\\/")
        else:
            saida.append(ch)
    s = "".join(saida)
    return "\\" + s if re.match(r"^(?:[=+-] |\d+\. )", s) else s


def milhares(n: int) -> str:
    return f"{n:,}".replace(",", "~")             # espaço inseparável do Typst: o número nunca se parte


RE_TOKEN = re.compile(r"\{((cap|tab)-([0-9a-z]+(?:-[0-9]+)?))\}")


def remissoes(texto: str, no_anexo: bool) -> str:
    def trocar(m):
        rotulo, tipo, resto = m.group(1), m.group(2), m.group(3)
        if no_anexo:
            return f"#ref(<{rotulo}>, supplement: [Cap.])" if tipo == "cap" else f"#ref(<{rotulo}>)"
        return f"Cap. {resto}" if tipo == "cap" else "Tabela " + resto.replace("-", ".")
    return RE_TOKEN.sub(trocar, texto)


def ler_descricoes(caminho: Path) -> dict[tuple[str, str], tuple[str, str]]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return {(r["objeto"], r["coluna"]): (r["modo"], r["descricao"]) for r in csv.DictReader(f)}


class Descritor:
    def __init__(self, curadas: dict[tuple[str, str], tuple[str, str]]):
        self.curadas = curadas
        self.usadas: set[tuple[str, str]] = set()

    def _escolher(self, chave: tuple[str, str], comentario: str | None, sufixo: str) -> str | None:
        modo, texto = self.curadas.get(chave, (None, None))
        if modo == "sobrepoe" or (modo == "complementa" and not comentario):
            self.usadas.add(chave)
            return texto
        if comentario:
            return esc(" ".join(comentario.split())) + sufixo
        return None

    def objeto(self, o: Objeto) -> str:
        return self._escolher((o.completo, ""), o.comentario, "") or "#emph[sem descrição]"

    def coluna(self, o: Objeto, c: Coluna) -> str | None:
        texto = self._escolher((o.completo, c.nome), c.comentario, " \\[comentário SQL\\]")
        if texto is None and "FK → ctl.execucao" in c.chave:
            # linhagem: o significado vem da chave estrangeira, não do nome
            texto = "execução (`ctl.execucao`) que escreveu a linha (técnico) \\[DDL\\]"
        return texto


CABECALHO_TABELA = """#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Coluna], [Tipo], [Chave], [Nulo], [Domínio], [Descrição \\[fonte\\]],),
    table.hline(),
"""


def tabela_colunas(o: Objeto, d: Descritor, no_anexo: bool, contagem: list[int]) -> str:
    linhas = []
    for c in o.colunas:
        desc = d.coluna(o, c)
        contagem[0] += 1
        if desc is None:
            contagem[1] += 1
            desc = "#emph[não documentado]"
        celulas = [f"`{c.nome}`", esc(c.tipo), esc("; ".join(c.chave)), "sim" if c.nula else "não",
                   esc("; ".join(c.dominio)), remissoes(desc, no_anexo)]
        linhas.append("    " + ", ".join(f"[{x}]" for x in celulas) + ",")
    texto = CABECALHO_TABELA + "\n".join(linhas) + "\n  )]\n"
    if o.entre_colunas:
        texto += "Restrições entre colunas: " + "; ".join(f"{esc(x)}" for x in o.entre_colunas) + ".\n"
    return texto


def bloco_objeto(o: Objeto, d: Descritor, titulo, no_anexo: bool, contagem: list[int]) -> str:
    vista = " (vista)" if o.vista else ""
    return (f"{titulo(f'`{o.completo}`{vista}')}\n"
            f"{remissoes(d.objeto(o), no_anexo)} \\\n"
            f"Linhas: {milhares(o.linhas)}\n\n"
            f"{tabela_colunas(o, d, no_anexo, contagem)}\n")


def gerar_anexo(objetos: dict[str, Objeto], d: Descritor, lido: date, referencia: str) -> tuple[str, list[int]]:
    contagem = [0, 0]
    def titulo(t):
        return f"===== {t}"
    por_esquema = defaultdict(list)
    for o in sorted(objetos.values(), key=lambda x: (x.esquema, x.vista, x.nome)):
        por_esquema[o.esquema].append(o)
    n_tab = {e: sum(not o.vista for o in v) for e, v in por_esquema.items()}
    n_vis = {e: sum(o.vista for o in v) for e, v in por_esquema.items()}
    partes = [INTRO_ANEXO.format(
        lido=lido.strftime("%d/%m/%Y"), referencia=referencia, n_origem=n_tab["origem"], n_dw_t=n_tab["dw"],
        n_dw_v=n_vis["dw"], n_tecnicas=sum(n_tab[e] for e in ("raw", "stg", "ml", "ctl")))]
    partes.append("=== A.1 Base de origem (`visuelle_origem`, esquema `origem`)\n<sec-a-1>\n")
    partes += [bloco_objeto(o, d, titulo, True, contagem) for o in por_esquema["origem"]]
    partes.append("=== A.2 Data warehouse (`visuelle_dw`, esquema `dw`)\n<sec-a-2>\n==== Tabelas\n")
    partes += [bloco_objeto(o, d, titulo, True, contagem) for o in por_esquema["dw"] if not o.vista]
    partes.append("==== Vistas\n")
    partes += [bloco_objeto(o, d, titulo, True, contagem) for o in por_esquema["dw"] if o.vista]
    partes.append(
        "=== A.3 Esquemas técnicos (nível da tabela)\n<sec-a-3>\n"
        "Uma tabela por esquema, com as contagens de "
        f"{lido.strftime('%d/%m/%Y')}. Nas duas secções anteriores ficaram descritas {contagem[0]} colunas; "
        + ("nenhuma ficou marcada" if contagem[1] == 0 else f"{contagem[1]} ficaram marcadas")
        + " como #emph[não documentado].\n\n")
    papel = {"raw": "o que cada execução extraiu das fontes", "stg": "preparação transitória",
             "ml": "resultados e avaliação da análise", "ctl": "controlo, qualidade e linhagem"}
    for esquema in ("raw", "stg", "ml", "ctl"):
        partes.append(f"==== Esquema `{esquema}`: {papel[esquema]}\n"
                      "#align(center)[#table(\n    columns: 4,\n    align: (left,right,right,left,),\n"
                      "    table.header([Tabela], [Colunas], [Linhas], [Descrição \\[comentário SQL\\]],),\n"
                      "    table.hline(),\n")
        for o in por_esquema[esquema]:
            partes.append(f"    [`{o.completo}`], [{len(o.colunas)}], [{milhares(o.linhas)}], "
                          f"[{remissoes(d.objeto(o), True)}],\n")
        partes.append("  )]\n\n")
    partes.append(f'#include "repositorio/{ADITIVIDADE.name}"\n\n')
    partes.append("] <anexo-a>\n]\n")
    return "".join(partes), contagem


def gerar_completo(objetos: dict[str, Objeto], d: Descritor, lido: date, referencia: str) -> tuple[str, list[int]]:
    contagem = [0, 0]
    def titulo(t):
        return f"#heading(level: 5, numbering: none)[{t}]"
    partes = [CABECALHO_GERADO, '#import "../../zaza.typ": *\n\n',
              "#heading(level: 1, numbering: none)[Dicionário de dados completo (material do repositório)]\n",
              f"Mesmas fontes e regras do Anexo A (lido a {lido.strftime('%d/%m/%Y')}), para todos os esquemas, "
              "incluindo `raw`, `stg`, `ml` e `ctl`. Só estrutura, sem valores de dados.\n\n"]
    for esquema in ESQUEMAS_ORIGEM + ESQUEMAS_DW:
        lista = sorted((o for o in objetos.values() if o.esquema == esquema), key=lambda x: (x.vista, x.nome))
        partes.append(f"#heading(level: 3, numbering: none)[Esquema `{esquema}`]\n")
        partes += [bloco_objeto(o, d, titulo, False, contagem) for o in lista]
    partes.append(f"Total de colunas: {contagem[0]}; #emph[não documentado]: {contagem[1]}.\n")
    return "".join(partes), contagem


CABECALHO_GERADO = (
    "// Gerado por docs/relatorio/anexos/gerar_anexo_a.py a partir dos catálogos das bases (ADR-0022).\n"
    "// Não editar à mão: corrigir as descrições em anexos/repositorio/A_descricoes.csv e gerar de novo.\n")

# Texto fixo do início do anexo (markup Typst; cada parágrafo numa linha).
INTRO_ANEXO = CABECALHO_GERADO + """#import "../zaza.typ": *

#inicio-anexo("A", quebra: false)
#paisagem[
#attachment(caption: [Dicionário de dados], numbering: "A")[

Gerado a {lido} pelo script `docs/relatorio/anexos/gerar_anexo_a.py`, que lê os catálogos de `visuelle_origem` e `visuelle_dw` em transações só de leitura: colunas e tipos, chaves, restrições, comentários SQL e contagens de linhas. O DW é o da execução final de 2026-12-10, com a data de referência {referencia}. O script corre de novo sempre que o esquema muda, por isso o anexo não se desatualiza à mão. As tabelas `ctl` e `raw` guardam o histórico de todas as execuções, e as suas contagens crescem a cada carga.

As descrições vêm, por esta ordem: das correções curadas, quando o comentário SQL precisa de uma ressalva; dos comentários SQL das bases; da implementação (código de importação e de transformação, DDL, definição das vistas), indicada entre parênteses retos; das Tabelas #ref(<tab-6-5>, supplement: none)--#ref(<tab-6-9>, supplement: none) do #ref(<cap-6>). As descrições curadas estão em `anexos/repositorio/A_descricoes.csv`. Quando nenhuma fonte confirma o significado, a coluna fica marcada como #emph[não documentado]. Nenhum significado foi inferido só a partir do nome.

O dicionário contém só a estrutura, sem valores de dados. Mostra ao nível da coluna a origem ({n_origem} tabelas) e o esquema `dw` ({n_dw_t} tabelas e {n_dw_v} vistas); as {n_tecnicas} tabelas de `raw`, `stg`, `ml` e `ctl` aparecem ao nível da tabela (A.3). A #ref(<tab-a-aditividade>), no fim (A.4), diz como se agrega cada medida dos factos. O dicionário completo, com todas as colunas, fica no repositório: `docs/relatorio/anexos/repositorio/A_dicionario_completo.typ`.

#strong[Nota.] Os comentários SQL de `origem.cliente` e de `dw.fact_compra.cliente_id` dizem \\"anonimizados\\" e reproduzem a descrição do conjunto de dados. Neste relatório, os identificadores são tratados como #strong[pseudonimizados] (#ref(<cap-2>)). Os comentários SQL ficam como estão; a ressalva fica no relatório e neste anexo.

"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--env", type=Path, default=FICHEIRO_ENV,
                   help="ficheiro .env com as ligações (por omissão, o da raiz)")
    p.add_argument("--saida", type=Path, default=AQUI, help="pasta dos anexos (por omissão, a deste script)")
    a = p.parse_args(argv)
    config = carregar_config(ficheiro_env=a.env)
    objetos: dict[str, Objeto] = {}
    for base, esquemas in ((config.origem, ESQUEMAS_ORIGEM), (config.dw, ESQUEMAS_DW)):
        ligacao = ligar(base)
        try:
            objetos.update(ler_catalogo(ligacao, esquemas))
            if base is config.dw:
                with ligacao.cursor() as cur:
                    cur.execute("SELECT max(data_referencia) FROM ctl.watermark")
                    referencia = cur.fetchone()[0].isoformat()
                ligacao.rollback()
        finally:
            ligacao.close()
    lido = date.today()
    descritor = Descritor(ler_descricoes(DESCRICOES))
    anexo, c_anexo = gerar_anexo(objetos, descritor, lido, referencia)
    completo, c_completo = gerar_completo(objetos, descritor, lido, referencia)
    (a.saida / "A.typ").write_text(anexo, encoding="utf-8", newline="\n")
    (a.saida / "repositorio" / "A_dicionario_completo.typ").write_text(completo, encoding="utf-8", newline="\n")
    sobram = sorted(set(descritor.curadas) - descritor.usadas)
    print(f"A.typ: {c_anexo[0]} colunas, {c_anexo[1]} sem documentação")
    print(f"A_dicionario_completo.typ: {c_completo[0]} colunas, {c_completo[1]} sem documentação")
    if sobram:
        print("Descrições curadas não usadas (objeto ou coluna inexistente, ou já com comentário SQL):")
        for objeto, coluna in sobram:
            print(f"  {objeto}.{coluna}" if coluna else f"  {objeto}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
