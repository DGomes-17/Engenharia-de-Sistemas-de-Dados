"""Configuração comum dos testes (achado TST-08).

Vários módulos de teste leem a configuração ao serem importados (`CFG = carregar_config()`). Sem `.env` (um clone
novo ou a CI), os valores de exemplo do `.env.example` entram no ambiente antes da recolha, sem substituir variáveis
já definidas: os testes unitários correm em qualquer máquina, e os de integração só falham ao ligar às bases.
"""
from __future__ import annotations

import os

from dotenv import dotenv_values

from src.config import FICHEIRO_ENV, RAIZ_PROJETO

if not FICHEIRO_ENV.exists():
    for chave, valor in dotenv_values(RAIZ_PROJETO / ".env.example").items():
        if valor is not None:
            os.environ.setdefault(chave, valor)
