"""Lista de supressão dos titulares eliminados (RC8; P-03 em docs/ideias.md).

Os ficheiros de aterragem nunca mudam (D5) e as cargas são idempotentes: reimportar a origem ou as reviews a partir
deles traria de volta um titular já eliminado. Por isso `src.utils.eliminar_titular --executar` regista aqui cada
pedido, e a reimportação (`importar_origem`, `importar_reviews`) e a extração do ETL (talões, marcos dos produtos e
reviews) ignoram estes identificadores.

O ficheiro fica fora do Git (`data/**` no .gitignore; caminho em SUPRESSAO_FICHEIRO) e guarda só o tipo, o
identificador pseudónimo e a data do registo: sem nome, contacto nem motivo do pedido. Guardar o identificador é
o mínimo para o reconhecer numa recarga; um hash não o protegeria, porque o espaço dos `cliente_id` é pequeno.
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

TIPOS = ("cliente_id", "user_id")
CABECALHO = ("tipo", "identificador", "registado_em")


@dataclass(frozen=True)
class ListaSupressao:
    clientes: frozenset[int] = frozenset()          # cliente_id do Visuelle 2.0
    utilizadores: frozenset[str] = frozenset()      # user_id do Amazon Reviews 2023

    @property
    def vazia(self) -> bool:
        return not (self.clientes or self.utilizadores)


def normalizar(tipo: str, identificador) -> int | str:
    """Valida o identificador e devolve-o no tipo usado nas bases (int para cliente_id, texto para user_id)."""
    if identificador is None:                    # ex.: linha da lista sem a coluna do identificador
        raise ValueError("identificador em falta")
    if tipo == "cliente_id":
        try:
            valor = int(str(identificador).strip())
        except ValueError:
            raise ValueError(f"cliente_id tem de ser um número inteiro (recebido: {identificador!r})") from None
        if valor <= 0:
            raise ValueError("cliente_id tem de ser positivo: o 0 identifica as compras de cliente desconhecido, "
                             "partilhado por muitas linhas, e não um titular")
        return valor
    if tipo == "user_id":
        valor = str(identificador).strip()
        if not valor or "|" in valor:
            raise ValueError("user_id vazio ou com «|», o separador da chave das reviews (user_id|parent_asin|timestamp)")
        return valor
    raise ValueError(f"tipo de identificador desconhecido: {tipo!r} (esperado: {' ou '.join(TIPOS)})")


def ler(caminho: Path | None) -> ListaSupressao:
    """Lê a lista; um caminho não configurado ou um ficheiro que ainda não existe dão uma lista vazia."""
    if caminho is None or not Path(caminho).is_file():
        return ListaSupressao()
    clientes: set[int] = set()
    utilizadores: set[str] = set()
    with Path(caminho).open(encoding="utf-8-sig", newline="") as f:      # -sig: aceita a lista gravada à mão com BOM
        for n, linha in enumerate(csv.DictReader(f), start=2):
            try:
                valor = normalizar(linha.get("tipo"), linha.get("identificador"))
            except ValueError:
                # sem o valor: a mensagem pode acabar em ctl.erro, e uma lista ilegível tem de parar a carga
                raise ValueError(f"lista de supressão {caminho}, linha {n}: tipo ou identificador inválido "
                                 f"(colunas esperadas: {', '.join(CABECALHO)})") from None
            (clientes if linha["tipo"] == "cliente_id" else utilizadores).add(valor)
    return ListaSupressao(frozenset(clientes), frozenset(utilizadores))


def da_config(cfg) -> ListaSupressao:
    """Lista indicada na configuração (`Config.lista_supressao`); uma configuração sem ela conta como lista vazia."""
    return ler(getattr(cfg, "lista_supressao", None))


def registar(caminho: Path, tipo: str, identificador) -> bool:
    """Acrescenta o titular à lista (cria o ficheiro e a pasta se preciso). Devolve False se já lá estava."""
    valor = normalizar(tipo, identificador)
    lista = ler(caminho)
    if valor in (lista.clientes if tipo == "cliente_id" else lista.utilizadores):
        return False
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    novo = not caminho.exists() or caminho.stat().st_size == 0
    with caminho.open("a", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f, lineterminator="\n")
        if novo:
            escritor.writerow(CABECALHO)
        escritor.writerow([tipo, valor, datetime.now(timezone.utc).date().isoformat()])
        f.flush()
        os.fsync(f.fileno())       # a lista tem de estar em disco antes de se apagar nas bases
    return True
