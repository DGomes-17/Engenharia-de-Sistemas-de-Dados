# Fase 0 — Estrutura do repositório e ambiente

**Estado:** concluída e validada a 30/10/2026 — 24/24 testes no computador do grupo, com os contentores Docker (ver §4).

> **Nota de 2026-11-10 (D-07, ADR-0015):** este documento regista a Fase 0 tal como foi feita.
> - **Portas por omissão:** passaram a ser origem 15434, DW 15433, Metabase 13000 e MongoDB 17017. Ficam fora das portas dos laboratórios e da gama dinâmica do Windows.
> - **Contentores:** deixaram de ter nome fixo e chamam-se `visuelle-<serviço>-1`.
> - **Dependências:** instalam-se a partir de `requirements.lock`, com as versões exatas do ambiente validado.
> - **Onde está o resto:** os procedimentos atuais estão no README e no anexo H.

## 1. Objetivo

Criar o esqueleto do projeto ao estilo da NextByte, configurar os dois serviços PostgreSQL e confirmar que
a configuração, a ligação às bases e a integridade dos CSV originais são verificáveis por testes.
Nesta fase **não** se criam tabelas nem se importam dados (Fase 1).

## 2. O que foi criado

| Ficheiro / pasta | Função |
|---|---|
| `docker/docker-compose.yml` | Serviços `postgres_origem` (5434 → `visuelle_origem`) e `postgres_dw` (5433 → `visuelle_dw`), PostgreSQL 16, UTC, volumes persistentes, *healthcheck* `pg_isready`. Variáveis obrigatórias com erro explícito se faltarem |
| `.env.example` | Modelo da configuração única (Docker + Python) |
| `src/config.py` | Lê o `.env`, valida variáveis e portas, constrói URLs SQLAlchemy, localiza os CSV |
| `src/utils/bd.py` | Criação de *engines* e verificação de ligação |
| `src/utils/integridade.py` | Manifesto SHA-256 e verificação dos CSV originais |
| `data/sources/manifesto_sha256.csv` | Tamanho e SHA-256 dos 5 CSV, calculados no computador do grupo antes de qualquer processamento |
| `requirements.txt`, `pytest.ini`, `.gitignore` | Dependências, configuração dos testes, exclusões do git (inclui `.env` e CSV) |
| `tests/test_fase0_*.py` | 24 testes de aceitação (15 configuração, 2 integridade, 5 bases, 2 Docker) |
| `docs/` | Proposta técnica, plano, registo de decisões, esta documentação |
| `notebooks/analise_exploratoria/` | Scripts e resultados dos testes exploratórios (testes 1–4) |
| Restantes pastas | Estrutura do plano, vazias (`.gitkeep` ou `__init__.py`) |

### Configuração (variáveis do `.env`)

| Variável | Valor por omissão | Uso |
|---|---|---|
| `ORIGEM_DB` / `ORIGEM_USER` / `ORIGEM_PASSWORD` | `visuelle_origem` / `origem` / `origem` | Base de origem |
| `ORIGEM_HOST` / `ORIGEM_PORT` | `localhost` / `5434` | |
| `DW_DB` / `DW_USER` / `DW_PASSWORD` | `visuelle_dw` / `dw` / `dw` | Data Warehouse |
| `DW_HOST` / `DW_PORT` | `localhost` / `5433` | |
| `DADOS_ORIGEM_DIR` | `../visuelle2/visuelle2` | Pasta dos CSV originais (relativa à raiz do projeto) |

As credenciais por omissão destinam-se apenas ao ambiente local de desenvolvimento.

## 3. Testes de aceitação

| Teste | Verifica | Resultado (ambiente de desenvolvimento) |
|---|---|---|
| `test_fase0_config.py` (15) | Variáveis em falta, vazias, portas inválidas, mesma porta na origem e no DW → erro claro; URLs com caracteres especiais; pasta relativa; `.env` presente; 5 CSV presentes; estrutura de pastas | ✅ 15/15 |
| `test_fase0_integridade.py` (2) | Manifesto cobre os 5 CSV; SHA-256 atuais = manifesto | ✅ 2/2 |
| `test_fase0_bases.py` (5) | Ligação a cada base; base correta; PostgreSQL 16; fuso UTC; **0 tabelas**; origem e DW são servidores distintos | ✅ 5/5 |
| `test_fase0_docker.py` (2) | `docker compose config` válido com os 2 serviços, imagem `postgres:16` (desde 15/12/2026, `postgres:16.15`, E32; os contentores em execução ainda usam a etiqueta `postgres:16`, com o mesmo digest, até ao próximo `up -d`) e *healthcheck*; serviços `healthy` | ✅ 1/2 no ambiente de desenvolvimento; ✅ 2/2 no computador do grupo |
| **Total no computador do grupo** (Docker Desktop, 30/10/2026 21:30) | Todos os anteriores contra os contentores reais | ✅ **24/24** |

Verificações manuais adicionais:
- sem `.env`, `python -m src.config` falha com a lista das 11 variáveis em falta e a instrução para copiar `.env.example`;
- sem variáveis, `docker compose config` falha com `required variable ORIGEM_USER is missing a value: defina ORIGEM_USER no .env`;
- o SHA-256 das cópias usadas na análise exploratória é igual ao dos originais no computador do grupo.

## 4. Limitação do ambiente e verificação pendente

O ambiente onde o código foi desenvolvido não tem acesso ao Docker Hub, por isso a imagem `postgres:16`
não pôde ser descarregada. Os testes de ligação foram executados contra dois servidores PostgreSQL 16.15
locais configurados exatamente como no `docker-compose.yml` (mesmas bases, utilizadores, portas e UTC).

**Validação no computador do grupo** (Windows, Docker Desktop, 30/10/2026):

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d
docker compose --env-file .env -f docker/docker-compose.yml ps
python -m pytest
```

Resultado: **24/24 testes** a passar com os contentores `visuelle_origem` e `visuelle_dw`.

Nota para Windows: se a ativação do ambiente virtual for bloqueada, usar
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` antes de `.venv\Scripts\Activate.ps1`.

## 5. Notas para o relatório

- Capítulo "Justificação das ferramentas": PostgreSQL 16 (origem e DW, ACID, `COPY` para cargas em massa,
  esquemas para separar camadas), Docker Compose (reprodutibilidade), Python + SQLAlchemy (integração),
  pytest (testes de aceitação por fase).
- Diferenças face à NextByte: um só `docker-compose.yml`; um só `.env`; testes automáticos; manifesto de
  integridade dos dados de origem (ver `docs/decisoes.md`, I1–I4).
