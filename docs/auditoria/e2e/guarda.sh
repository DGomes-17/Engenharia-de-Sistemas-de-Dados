#!/bin/bash
# Guarda: redireciona e confirma, antes de cada passo, que TODOS os componentes apontam para as bases temporárias.
set -e
export ORIGEM_DB=visuelle_origem_e2e_20261031 DW_DB=visuelle_dw_e2e_20261031
export ORIGEM_HOST=localhost ORIGEM_PORT=5434 DW_HOST=localhost DW_PORT=5433
cd /home/claude/e2e/visuelle-tendencias
/home/claude/venv314/bin/python - <<'P'
import sys
from src.config import carregar_config, RAIZ_PROJETO
from src.utils.bd import criar_engine
from sqlalchemy import text
cfg = carregar_config()
assert str(RAIZ_PROJETO) == "/home/claude/e2e/visuelle-tendencias", RAIZ_PROJETO
for b, nome, porta in [(cfg.origem, "visuelle_origem_e2e_20261031", 5434), (cfg.dw, "visuelle_dw_e2e_20261031", 5433)]:
    assert (b.nome, b.porta, b.host) == (nome, porta, "localhost"), b.descricao()
    with criar_engine(b).connect() as c:
        r = c.execute(text("select current_database(), inet_server_port()")).one()
    assert tuple(r) == (nome, porta), r
    print("GUARDA OK:", b.descricao(), "current_database() =", r[0], "porta servidor =", r[1])
P
echo "+ $*"
exec /home/claude/venv314/bin/python "$@"
