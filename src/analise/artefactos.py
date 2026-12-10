"""Artefacto do modelo de deteção precoce (RM9): o P_M2_TALOES treinado no corte operacional.

A etapa `deteccao` (src/main_analise.py) guarda em `modelos/` (fora do Git) um ficheiro joblib com o modelo, as
colunas, a codificação dos atributos e o limiar do alerta, e um JSON de metadados com o SHA-256 do ficheiro. Com
o artefacto, um produto novo é pontuado sem retreinar (`prever`). O artefacto não tem dados de clientes: só árvores,
médias por atributo e o limiar.

O nome inclui a base e a data de referência, por isso repetir a etapa com a mesma data substitui o ficheiro.
"""
from __future__ import annotations

import hashlib
import json
import platform
from datetime import date, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from src.analise.deteccao_precoce import MODELOS
from src.config import RAIZ_PROJETO

PASTA = RAIZ_PROJETO / "modelos"
MODELO_GUARDADO = "P_M2_TALOES"
PAPEIS = ("categoria", "cor", "tecido")


class ArtefactoInvalido(RuntimeError):
    """O ficheiro do modelo não corresponde aos metadados (SHA-256 diferente ou metadados em falta)."""


def _sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def construir(info: dict, corte: pd.Timestamp, codigo: str = MODELO_GUARDADO) -> dict:
    """Artefacto a partir da informação de um corte (`deteccao_precoce.avaliar(..., ajustes=...)`)."""
    codificacao = info["codificacao"]
    return {"codigo": codigo, "modelo": info["modelos"][codigo], "colunas": list(MODELOS[codigo]),
            "codificacao": {p: {int(k): float(v) for k, v in codificacao[p].items()} for p in PAPEIS},
            "media_global": codificacao["media_global"], "limiar_alerta": info["limiares"].get(codigo),
            "data_corte": pd.Timestamp(corte).date().isoformat(), "n_treino": int(info["n_treino"])}


def guardar(artefacto: dict, base: str, data_referencia: date, execucao_id: int | None,
            pasta: Path = PASTA) -> Path:
    """Escreve o joblib e o JSON de metadados; devolve o caminho do joblib."""
    pasta.mkdir(parents=True, exist_ok=True)
    nome = f"{base}_{artefacto['codigo']}_ref{data_referencia:%Y%m%d}"
    caminho = pasta / f"{nome}.joblib"
    joblib.dump(artefacto, caminho)
    meta = {"codigo": artefacto["codigo"], "ficheiro": caminho.name, "sha256": _sha256(caminho), "base": base,
            "data_referencia": data_referencia.isoformat(), "data_corte": artefacto["data_corte"],
            "n_treino": artefacto["n_treino"], "colunas": artefacto["colunas"],
            "limiar_alerta": artefacto["limiar_alerta"], "execucao_id": execucao_id,
            "versoes": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
                        "joblib": joblib.__version__},
            "criado_em": datetime.now().isoformat(timespec="seconds")}
    caminho.with_suffix(".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return caminho


def carregar(caminho: Path) -> dict:
    """Lê o artefacto depois de confirmar o SHA-256 registado nos metadados."""
    meta_caminho = caminho.with_suffix(".json")
    if not meta_caminho.exists():
        raise ArtefactoInvalido(f"Faltam os metadados de {caminho.name}.")
    meta = json.loads(meta_caminho.read_text(encoding="utf-8"))
    if meta["sha256"] != _sha256(caminho):
        raise ArtefactoInvalido(f"{caminho.name}: o SHA-256 não corresponde ao dos metadados.")
    return joblib.load(caminho)


def prever(artefacto: dict, variaveis: pd.DataFrame) -> pd.DataFrame:
    """Previsão (unidades D+14 a D+83) e classe do alerta para produtos com as variáveis de `variaveis_d14`."""
    v = variaveis.copy()
    for papel in PAPEIS:
        v[f"te_{papel}"] = v[f"{papel}_key"].map(artefacto["codificacao"][papel]).fillna(artefacto["media_global"])
    previsto = np.expm1(artefacto["modelo"].predict(v[artefacto["colunas"]])).clip(min=0)
    limiar = artefacto["limiar_alerta"]
    classe = np.where(previsto >= limiar, "aceleracao_forte", "sem_alerta") if limiar is not None else None
    return pd.DataFrame({"produto_key": v["produto_key"].to_numpy(), "valor_previsto": previsto,
                         "classe_alerta": classe})
