"""Extração da fonte externa Google Trends (`vis2_gtrends_data.csv`), lida diretamente pelo ETL.

1. Lê o CSV original UMA vez para memória e calcula o SHA-256 desses mesmos bytes; recusa a carga
   se não coincidir com o manifesto (os originais nunca são alterados — D5).
2. Guarda uma cópia datada em `data/landing/gtrends/` (nome com a data da extração e o início do
   SHA-256). Um conteúdo já copiado não volta a ser copiado.
3. Passa de largo (1 coluna por termo) a longo (termo x semana), sem alterar nenhum valor
   (o -1 é preservado; a limpeza é feita na transformação).
4. Aplica a regra de disponibilidade: uma semana só está disponível quando já terminou
   (`semana + 7 dias <= data de referência`) e só entra se for posterior ao watermark.

O CSV original nunca é escrito nem movido.
"""
from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import FICHEIRO_EXTERNO_GTRENDS, RAIZ_PROJETO, Config
from src.utils.integridade import ler_manifesto

PASTA_LANDING = RAIZ_PROJETO / "data" / "landing" / "gtrends"
COLUNA_DATA = "date"


class FicheiroAlterado(RuntimeError):
    """O CSV do Google Trends não coincide com o manifesto SHA-256 (nada foi carregado)."""


@dataclass(frozen=True)
class FicheiroGT:
    sha256: str
    bytes: int
    nome_original: str
    copia_landing: Path
    copia_nova: bool
    longo: pd.DataFrame          # semana, termo, valor (todas as semanas do ficheiro)

    @property
    def semanas(self) -> int:
        return self.longo["semana"].nunique()

    @property
    def termos(self) -> int:
        return self.longo["termo"].nunique()


def _copia_landing(conteudo: bytes, sha: str, pasta: Path) -> tuple[Path, bool]:
    """Cópia datada do ficheiro recebido; reutiliza uma cópia existente com o mesmo conteúdo."""
    pasta.mkdir(parents=True, exist_ok=True)
    prefixo = Path(FICHEIRO_EXTERNO_GTRENDS).stem
    for existente in sorted(pasta.glob(f"{prefixo}_*_{sha[:16]}.csv")):
        if hashlib.sha256(existente.read_bytes()).hexdigest() == sha:
            return existente, False
    hoje = datetime.now(timezone.utc).strftime("%Y%m%d")
    destino = pasta / f"{prefixo}_{hoje}_{sha[:16]}.csv"
    destino.write_bytes(conteudo)
    return destino, True


def largo_para_longo(largo: pd.DataFrame) -> pd.DataFrame:
    """1 coluna por termo -> 1 linha por (semana, termo). Valida a estrutura do ficheiro."""
    if COLUNA_DATA not in largo.columns:
        raise ValueError(f"O ficheiro do Google Trends não tem a coluna '{COLUNA_DATA}'")
    termos = [c for c in largo.columns if c != COLUNA_DATA]
    if len(set(termos)) != len(termos):
        raise ValueError("Termos repetidos no cabeçalho do Google Trends")
    semanas = pd.to_datetime(largo[COLUNA_DATA], format="%Y-%m-%d")
    if semanas.duplicated().any():
        raise ValueError("Semanas repetidas no Google Trends")
    if (semanas.dt.day_of_week != 0).any():
        raise ValueError("O Google Trends tem datas que não são segundas-feiras (início da semana)")
    valores = largo[termos].astype("float64")       # conversão exata do texto (ida e volta)
    longo = (valores.assign(semana=semanas)
             .melt(id_vars="semana", var_name="termo", value_name="valor")
             .sort_values(["semana", "termo"], kind="stable")
             .reset_index(drop=True))
    return longo[["semana", "termo", "valor"]]


def ler_ficheiro(cfg: Config, pasta_landing: Path = PASTA_LANDING) -> FicheiroGT:
    caminho = cfg.caminho_fonte(FICHEIRO_EXTERNO_GTRENDS)
    conteudo = caminho.read_bytes()
    sha = hashlib.sha256(conteudo).hexdigest()
    tamanho_esperado, sha_esperado = ler_manifesto()[FICHEIRO_EXTERNO_GTRENDS]
    if sha != sha_esperado or len(conteudo) != tamanho_esperado:
        raise FicheiroAlterado(f"{caminho.name} não coincide com o manifesto SHA-256: carga recusada")
    copia, nova = _copia_landing(conteudo, sha, pasta_landing)
    # valores lidos como texto e convertidos com o conversor exato (como na Fase 3, I39)
    largo = pd.read_csv(io.BytesIO(conteudo), dtype=object, keep_default_na=False, na_values=[""])
    return FicheiroGT(sha256=sha, bytes=len(conteudo), nome_original=caminho.name,
                      copia_landing=copia, copia_nova=nova, longo=largo_para_longo(largo))


def janela(longo: pd.DataFrame, ref: date, watermark: datetime | None) -> pd.DataFrame:
    """Semanas já terminadas na data de referência e posteriores ao watermark."""
    disponivel = longo["semana"] + pd.Timedelta(days=7) <= pd.Timestamp(ref)
    if watermark is not None:
        disponivel &= longo["semana"] > pd.Timestamp(watermark)
    return longo[disponivel].reset_index(drop=True)
