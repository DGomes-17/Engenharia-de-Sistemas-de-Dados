"""Fase 7 — Metabase: configuração partilhada pelo bootstrap, pelo provisionamento e pelos testes.

As variáveis METABASE_* são opcionais no .env (têm valores por omissão para desenvolvimento local), para que um
.env das fases anteriores continue a funcionar. Em produção devem ser alteradas.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import dotenv_values

from src.config import (FICHEIRO_ENV, BaseDados, Config, avisar_palavras_passe_de_exemplo, carregar_config,
                        palavras_passe_de_exemplo)

POR_OMISSAO = {
    "METABASE_PORT": "13000",                 # D-07: fora da gama dinâmica do Windows (ADR-0015)
    "METABASE_LEITURA_USER": "metabase_leitura",
    "METABASE_LEITURA_PASSWORD": "metabase_leitura",
    "METABASE_APP_DB": "metabase_app",
    "METABASE_APP_USER": "metabase_app",
    "METABASE_APP_PASSWORD": "metabase_app",
    "METABASE_ADMIN_EMAIL": "admin@zaza.local",      # D-04 (ADR-0017); antes admin@nunalie.local
    "METABASE_ADMIN_PASSWORD": "ZAZA-ESD-2026",
    "METABASE_DEMO_PASSWORD": "ZAZA-Demo-2026",   # D-12: utilizadores de demonstração por perfil
}

# Objetos do esquema dw que o utilizador só de leitura pode consultar (tudo o resto lhe é negado:
# factos ao nível do talão, raw, stg, ml e ctl). As vistas de qualidade leem ctl com os privilégios do dono.
OBJETOS_LEITURA = (
    "dim_data", "dim_atributo", "dim_produto", "dim_modelo",
    "fact_tendencia_atributo", "fact_previsao", "fact_interesse_pesquisa",
    "vw_avaliacao_modelo", "vw_taloes_semanais_atributo", "vw_relatorio_semanal_atributo",
    "vw_comparacao_modelos", "vw_qualidade_quarentena", "vw_qualidade_cargas", "vw_qualidade_watermark",
    "vw_loja_semana",                         # D-12: loja x semana, agregada e sem identificadores de cliente
    "vw_execucoes_falhadas", "vw_monitorizacao_modelos",   # ADR-0025: aviso de falhas (RO7) e monitorização (RM7)
)


@dataclass(frozen=True)
class ConfigMetabase:
    dw: BaseDados
    leitura: BaseDados          # metabase_leitura na base do DW
    app_db: str
    app_user: str
    app_password: str
    url: str
    admin_email: str
    admin_password: str
    demo_password: str = POR_OMISSAO["METABASE_DEMO_PASSWORD"]


def config_metabase(cfg: Config | None = None) -> ConfigMetabase:
    cfg = cfg or carregar_config()
    v = dict(POR_OMISSAO)
    if FICHEIRO_ENV.exists():
        v.update({k: x for k, x in dotenv_values(FICHEIRO_ENV).items() if k in POR_OMISSAO and x})
    v.update({k: os.environ[k] for k in POR_OMISSAO if os.environ.get(k)})
    avisar_palavras_passe_de_exemplo("Metabase", palavras_passe_de_exemplo(v, POR_OMISSAO))
    leitura = BaseDados(cfg.dw.nome, v["METABASE_LEITURA_USER"], v["METABASE_LEITURA_PASSWORD"], cfg.dw.host, cfg.dw.porta)
    return ConfigMetabase(cfg.dw, leitura, v["METABASE_APP_DB"], v["METABASE_APP_USER"], v["METABASE_APP_PASSWORD"],
                          f"http://localhost:{v['METABASE_PORT']}", v["METABASE_ADMIN_EMAIL"], v["METABASE_ADMIN_PASSWORD"],
                          v["METABASE_DEMO_PASSWORD"])
