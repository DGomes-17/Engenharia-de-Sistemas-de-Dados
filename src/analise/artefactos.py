"""Artefactos dos modelos de deteção precoce (RM9): os 4 HistGradientBoosting e o ingénuo do corte operacional.

A etapa `deteccao` (src/main_analise.py) guarda em `modelos/` (fora do Git), por modelo, um ficheiro joblib com o
modelo (nenhum, no ingénuo), as colunas, a codificação dos atributos, o limiar do alerta e as previsões fora da dobra
do treino, ordenadas, para reproduzir o percentil. Ao lado fica um JSON de metadados com o SHA-256 do ficheiro, o
commit do código, os parâmetros, o SHA-256 da matriz de treino e as versões das bibliotecas. Cada gravação acrescenta
uma linha ao registo de versões (`modelos/registo.jsonl`), que guarda também as versões substituídas. Com o
artefacto, um produto novo é pontuado sem retreinar (`prever`). O artefacto não tem dados de clientes: só árvores,
médias por atributo, o limiar e previsões sem identificação do produto.

O nome inclui a base, o modelo e a data de referência, por isso repetir a etapa com a mesma data substitui o ficheiro.
Os modelos dos cortes de avaliação e das dobras não se guardam: são determinísticos, e as previsões dos cortes de
avaliação já ficam no dw.fact_previsao com o modelo e a execução (RM6).

Listar e conferir os artefactos guardados:
    python -m src.analise.artefactos
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from src.analise import deteccao_precoce
from src.analise.deteccao_precoce import INGENUO, MODELOS
from src.config import RAIZ_PROJETO

PASTA = RAIZ_PROJETO / "modelos"
REGISTO = "registo.jsonl"
MODELO_PRINCIPAL = "P_M2_TALOES"
MODELOS_GUARDADOS = (*MODELOS, INGENUO)
PAPEIS = ("categoria", "cor", "tecido")


class ArtefactoInvalido(RuntimeError):
    """O ficheiro do modelo não corresponde aos metadados (SHA-256 diferente, metadados em falta ou ilegíveis) ou o
    registo de versões tem uma linha ilegível."""


def _sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def _ler_metadados(meta_caminho: Path) -> dict:
    try:
        return json.loads(meta_caminho.read_text(encoding="utf-8"))
    except ValueError:                           # inclui o JSON cortado a meio e bytes que não são UTF-8
        raise ArtefactoInvalido(f"{meta_caminho.name}: os metadados não são um JSON legível.") from None


def estado_git(raiz: Path = RAIZ_PROJETO) -> dict:
    """Commit do código e se há alterações por gravar; ambos None fora de um repositório Git ou sem o git."""
    def git(*args: str) -> str:
        # utf-8 e não a página de código do Windows: com core.quotepath=false os nomes dos ficheiros vêm em UTF-8
        return subprocess.run(["git", "--no-optional-locks", "-C", str(raiz), *args], capture_output=True,
                              encoding="utf-8", errors="replace", check=True, timeout=60).stdout
    try:
        commit = git("rev-parse", "HEAD").strip()
        alteracoes = bool(git("status", "--porcelain").strip())
    except (OSError, subprocess.SubprocessError):
        return {"commit": None, "alteracoes_por_gravar": None}
    return {"commit": commit, "alteracoes_por_gravar": alteracoes}


def construir(info: dict, corte: pd.Timestamp, codigo: str = MODELO_PRINCIPAL) -> dict:
    """Artefacto de um modelo a partir da informação de um corte (`deteccao_precoce.avaliar(..., ajustes=...)`)."""
    codificacao = info["codificacao"]
    ingenuo = codigo == INGENUO
    parametros = {"k_dobras": deteccao_precoce.K_DOBRAS, "semente_dobras": deteccao_precoce.SEMENTE_DOBRAS,
                  "percentil_alerta": deteccao_precoce.PERCENTIL_ALERTA}
    if not ingenuo:
        parametros = {**deteccao_precoce.PARAMETROS_HGB, **parametros}
    fora = info.get("fora_da_dobra", {}).get(codigo)
    return {"codigo": codigo, "modelo": None if ingenuo else info["modelos"][codigo],
            "colunas": ["te_categoria"] if ingenuo else list(MODELOS[codigo]),
            "codificacao": {p: {int(k): float(v) for k, v in codificacao[p].items()} for p in PAPEIS},
            "media_global": codificacao["media_global"], "limiar_alerta": info["limiares"].get(codigo),
            "fora_da_dobra": None if fora is None else np.sort(np.asarray(fora, dtype="float64")),
            "parametros": parametros, "sha256_treino": info.get("sha256_treino", {}).get(codigo),
            "data_corte": pd.Timestamp(corte).date().isoformat(), "n_treino": int(info["n_treino"])}


def guardar(artefacto: dict, base: str, data_referencia: date, execucao_id: int | None,
            pasta: Path = PASTA, git: dict | None = None) -> Path:
    """Escreve o joblib e o JSON de metadados e acrescenta a versão ao registo; devolve o caminho do joblib."""
    pasta.mkdir(parents=True, exist_ok=True)
    nome = f"{base}_{artefacto['codigo']}_ref{data_referencia:%Y%m%d}"
    caminho = pasta / f"{nome}.joblib"
    joblib.dump(artefacto, caminho)
    fora = artefacto.get("fora_da_dobra")
    meta = {"codigo": artefacto["codigo"], "ficheiro": caminho.name, "sha256": _sha256(caminho), "base": base,
            "data_referencia": data_referencia.isoformat(), "data_corte": artefacto["data_corte"],
            "n_treino": artefacto["n_treino"], "colunas": artefacto["colunas"],
            "limiar_alerta": artefacto["limiar_alerta"], "execucao_id": execucao_id,
            **(estado_git() if git is None else git),
            "parametros": artefacto.get("parametros"), "sha256_treino": artefacto.get("sha256_treino"),
            "fora_da_dobra": None if fora is None else {"n": len(fora),
                                                        "sha256": hashlib.sha256(fora.tobytes()).hexdigest()},
            "versoes": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
                        "joblib": joblib.__version__, "numpy": np.__version__, "pandas": pd.__version__},
            "criado_em": datetime.now().isoformat(timespec="seconds")}
    caminho.with_suffix(".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (pasta / REGISTO).open("a", encoding="utf-8") as registo:
        registo.write(json.dumps(meta, ensure_ascii=False) + "\n")
    return caminho


def guardar_corte(info: dict, corte: pd.Timestamp, base: str, data_referencia: date, execucao_id: int | None,
                  pasta: Path = PASTA) -> list[Path]:
    """Guarda os 5 modelos de um corte (os 4 HistGradientBoosting e o ingénuo), com o mesmo estado do Git."""
    git = estado_git()
    return [guardar(construir(info, corte, codigo), base, data_referencia, execucao_id, pasta, git)
            for codigo in MODELOS_GUARDADOS]


def carregar(caminho: Path) -> dict:
    """Lê o artefacto depois de confirmar o SHA-256 registado nos metadados."""
    meta_caminho = caminho.with_suffix(".json")
    if not meta_caminho.exists():
        raise ArtefactoInvalido(f"Faltam os metadados de {caminho.name}.")
    if _ler_metadados(meta_caminho).get("sha256") != _sha256(caminho):
        raise ArtefactoInvalido(f"{caminho.name}: o SHA-256 não corresponde ao dos metadados.")
    return joblib.load(caminho)


def listar(pasta: Path = PASTA) -> pd.DataFrame:
    """Metadados dos artefactos atuais (um por base, modelo e data de referência), com o SHA-256 conferido.

    Recusa a lista inteira se algum joblib não corresponder ao seu JSON, se faltar um dos dois ou se o JSON não se
    conseguir ler."""
    metas, recusados = [], []
    for meta_caminho in sorted(pasta.glob("*.json")):
        try:
            meta = _ler_metadados(meta_caminho)
        except ArtefactoInvalido:
            recusados.append(meta_caminho.name)
            continue
        caminho = meta_caminho.with_suffix(".joblib")
        if not caminho.exists() or meta.get("sha256") != _sha256(caminho):
            recusados.append(meta_caminho.name)
        metas.append(meta)
    recusados += [c.name for c in sorted(pasta.glob("*.joblib")) if not c.with_suffix(".json").exists()]
    if recusados:
        raise ArtefactoInvalido("Artefactos com o SHA-256 diferente, sem o joblib ou o JSON, ou com o JSON ilegível: "
                                f"{', '.join(recusados)}.")
    return pd.DataFrame(metas)


def historico(pasta: Path = PASTA) -> pd.DataFrame:
    """Registo de versões: uma linha por gravação, pela ordem em que foram feitas, incluindo as substituídas."""
    caminho = pasta / REGISTO
    if not caminho.exists():
        return pd.DataFrame()
    linhas = []
    for n, linha in enumerate(caminho.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        if not linha:
            continue
        try:
            linhas.append(json.loads(linha))
        except ValueError:
            raise ArtefactoInvalido(f"{REGISTO}: a linha {n} não é um JSON válido (gravação interrompida?).") from None
    return pd.DataFrame(linhas)


def prever(artefacto: dict, variaveis: pd.DataFrame) -> pd.DataFrame:
    """Previsão (unidades D+14 a D+83), percentil e classe do alerta para produtos com as variáveis de `variaveis_d14`."""
    v = variaveis.copy()
    for papel in PAPEIS:
        v[f"te_{papel}"] = v[f"{papel}_key"].map(artefacto["codificacao"][papel]).fillna(artefacto["media_global"])
    if artefacto["codigo"] == INGENUO:
        previsto = np.expm1(v["te_categoria"].to_numpy())
    else:
        previsto = np.expm1(artefacto["modelo"].predict(v[artefacto["colunas"]])).clip(min=0)
    limiar = artefacto["limiar_alerta"]
    classe = np.where(previsto >= limiar, "aceleracao_forte", "sem_alerta") if limiar is not None else None
    fora = artefacto.get("fora_da_dobra")       # os artefactos anteriores ao registo de versões não a têm
    percentil = deteccao_precoce._percentil(fora, previsto) if fora is not None else np.full(len(previsto), np.nan)
    return pd.DataFrame({"produto_key": v["produto_key"].to_numpy(), "valor_previsto": previsto,
                         "percentil_previsto": percentil, "classe_alerta": classe})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lista os artefactos dos modelos (RM9) e confere o SHA-256 de cada um.")
    parser.add_argument("--pasta", type=Path, default=PASTA)
    args = parser.parse_args(argv)
    try:
        atuais = listar(args.pasta)
        gravacoes = len(historico(args.pasta))
    except ArtefactoInvalido as erro:
        print(f"RECUSADO: {erro}")
        return 1
    if atuais.empty:
        print(f"Sem artefactos em {args.pasta}.")
        return 0
    colunas = [c for c in ("base", "data_referencia", "codigo", "execucao_id", "commit", "criado_em") if c in atuais]
    print(atuais.sort_values(["base", "data_referencia", "codigo"])[colunas].to_string(index=False))
    print(f"{len(atuais)} artefactos com o SHA-256 conferido; {gravacoes} gravações no registo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
