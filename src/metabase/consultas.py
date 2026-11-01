"""Leitura das consultas dos dashboards (database/queries/*.sql) e execução fora do Metabase (testes).

Formato dos ficheiros: cada cartão começa por uma linha "-- [chave] Título", opcionalmente seguida de
"-- descrição: texto"; o resto, até ao cartão seguinte, é SQL nativo com a sintaxe de variáveis do Metabase:
{{variavel}} e blocos opcionais [[ ... ]] (omitidos quando a variável não tem valor).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.config import RAIZ_PROJETO

PASTA_CONSULTAS = RAIZ_PROJETO / "database" / "queries"
_CABECALHO = re.compile(r"^-- \[(?P<chave>[a-z0-9_]+)\] (?P<titulo>.+)$")
_VARIAVEL = re.compile(r"\{\{\s*([a-z_]+)\s*\}\}")
_OPCIONAL = re.compile(r"\[\[(.*?)\]\]", re.S)


@dataclass(frozen=True)
class Consulta:
    chave: str
    titulo: str
    descricao: str
    sql: str
    ficheiro: str

    @property
    def variaveis(self) -> list[str]:
        return list(dict.fromkeys(_VARIAVEL.findall(self.sql)))

    @property
    def obrigatorias(self) -> list[str]:
        opcionais = set(_VARIAVEL.findall(" ".join(_OPCIONAL.findall(self.sql))))
        fora = set(_VARIAVEL.findall(_OPCIONAL.sub("", self.sql)))
        return [v for v in self.variaveis if v in fora or v not in opcionais]


def ler_consultas(pasta: Path = PASTA_CONSULTAS) -> dict[str, Consulta]:
    consultas: dict[str, Consulta] = {}
    for ficheiro in sorted(pasta.glob("[0-9][0-9]_*.sql")):
        atual, linhas = None, []

        def fechar():
            if atual:
                sql = "\n".join(linhas).strip().rstrip(";").strip()
                if atual[0] in consultas:
                    raise ValueError(f"Consulta repetida: {atual[0]}")
                consultas[atual[0]] = Consulta(atual[0], atual[1], atual[2], sql, ficheiro.name)

        for linha in ficheiro.read_text(encoding="utf-8").splitlines():
            m = _CABECALHO.match(linha)
            if m:
                fechar()
                atual, linhas = [m["chave"], m["titulo"].strip(), ""], []
            elif atual and linha.startswith("-- descrição:") and not linhas:
                atual[2] = linha.split(":", 1)[1].strip()
            elif atual and not (linha.startswith("-- ==") or (not linhas and linha.startswith("--"))):
                linhas.append(linha)
        fechar()
    return consultas


def renderizar(sql: str, valores: dict) -> tuple[str, dict]:
    """Converte a sintaxe do Metabase em SQL com parâmetros nomeados (:x), como o Metabase faria."""
    def opcional(m):
        bloco = m.group(1)
        return bloco if all(valores.get(v) is not None for v in _VARIAVEL.findall(bloco)) else ""
    sql = _OPCIONAL.sub(opcional, sql)
    usados = _VARIAVEL.findall(sql)
    em_falta = [v for v in usados if valores.get(v) is None]
    if em_falta:
        raise ValueError(f"Variáveis obrigatórias sem valor: {em_falta}")
    return _VARIAVEL.sub(lambda m: f":{m.group(1)}", sql), {v: valores[v] for v in usados}


def executar(c: Connection, consulta: Consulta, valores: dict):
    sql, parametros = renderizar(consulta.sql, valores)
    resultado = c.execute(text(sql), parametros)
    return list(resultado.keys()), resultado.all()
