"""Programa de excelência (14/12/2026), item E08 — script SÓ DE LEITURA: perfil dos documentos de produto da Amazon.

Fonte das frases do cap. 5 (#sec-5-mongodb), do cap. 1 e do ADR-0019 sobre a forma dos documentos de produto:
  1. quantos documentos tem `meta_Amazon_Fashion.jsonl.gz` e se o SHA-256 coincide com o manifesto;
  2. presença e preenchimento de cada campo de topo (preenchido = não nulo, não vazio, lista ou dicionário com
     pelo menos um elemento);
  3. comprimento das listas `categories` e `features`;
  4. chaves distintas de `details` e em que parte dos documentos aparece cada uma;
  5. a chave `Material` de `details` em todos os produtos e nos produtos de vestuário (filtro pelo título do ETL,
     `src.etl.transforms.transform_reviews.e_vestuario`).
POPULAÇÃO: o ficheiro inteiro (todos os produtos, de todos os anos), e não a coleção `produtos` do MongoDB, que guarda
só os produtos com reviews na janela do Visuelle (448 080). Medição descritiva: não testa hipóteses nem muda resultados.
O «Material em 0,7%» já publicado vem do estudo de viabilidade de 08/11/2026 (`docs/ideias.md`, P-01) e refere-se aos
produtos de vestuário com reviews na janela (185 371, 41,4% dos 447 864); o ponto 5 mede o vestuário do ficheiro
inteiro, com o filtro corrigido na P-07, e não substitui esse número.
Não escreve em nenhum ficheiro nem em nenhuma base; a saída datada guarda-se à parte (e08_perfil_meta_amazon_*.txt).

Uso (a partir da raiz, com o ambiente virtual; o ficheiro vem de DADOS_REVIEWS_DIR, como na carga):
    python -I docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon.py [caminho/meta_Amazon_Fashion.jsonl.gz]
"""
import csv
import gzip
import hashlib
import json
import pathlib
import sys
import time
from collections import Counter
from datetime import datetime

RAIZ = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

from src.etl.transforms.transform_reviews import e_vestuario  # noqa: E402
from src.reviews import FICHEIRO_PRODUTOS, MANIFESTO_REVIEWS, config_reviews  # noqa: E402


def preenchido(v) -> bool:
    return v is not None and v != "" and not (isinstance(v, (list, dict)) and len(v) == 0)


def pct(n: int, total: int) -> str:
    return f"{100 * n / total:.1f}%" if total else "-"


def classe_comprimento(n: int) -> str:
    return "0" if n == 0 else "1" if n == 1 else "2-5" if n <= 5 else "6-10" if n <= 10 else ">10"


def sha256(caminho: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


sys.stdout.reconfigure(encoding="utf-8")
caminho = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else config_reviews().caminho(FICHEIRO_PRODUTOS)
inicio = time.perf_counter()
with open(MANIFESTO_REVIEWS, encoding="utf-8", newline="") as f:
    esperado = {r["ficheiro"]: r["sha256"] for r in csv.DictReader(f)}[FICHEIRO_PRODUTOS]
obtido = sha256(caminho)

n = 0
presentes, cheios = Counter(), Counter()
comprimentos = {"categories": Counter(), "features": Counter()}
chaves_details = Counter()
main_category = Counter()
vestuario = material_todos = material_vestuario = 0
for linha in gzip.open(caminho, "rt", encoding="utf-8"):
    doc = json.loads(linha)
    n += 1
    for campo, valor in doc.items():
        presentes[campo] += 1
        cheios[campo] += preenchido(valor)
    for campo in comprimentos:
        valor = doc.get(campo)
        comprimentos[campo][classe_comprimento(len(valor) if isinstance(valor, list) else 0)] += 1
    details = doc.get("details") if isinstance(doc.get("details"), dict) else {}
    chaves_details.update(details.keys())
    main_category[doc.get("main_category")] += 1
    tem_material = "Material" in details
    material_todos += tem_material
    if e_vestuario(doc.get("title")):
        vestuario += 1
        material_vestuario += tem_material

print(f"Perfil de {FICHEIRO_PRODUTOS} — executado a {datetime.now():%Y-%m-%d %H:%M}")
print(f"População: o ficheiro inteiro, não a coleção do MongoDB. SHA-256 igual ao manifesto: {obtido == esperado}")
print(f"\ndocumentos: {n}")
print(f"main_category distintos: {dict(main_category)}")
print(f"\ncampos de topo distintos: {len(presentes)}")
print(f"{'campo':<18}{'presente':>10}{'preenchido':>12}")
for campo in sorted(presentes, key=lambda c: (-cheios[c], c)):
    print(f"{campo:<18}{pct(presentes[campo], n):>10}{pct(cheios[campo], n):>12}")
for campo, contagem in comprimentos.items():
    classes = ["0", "1", "2-5", "6-10", ">10"]
    print(f"\ncomprimento de {campo}: " + "; ".join(f"{c}: {pct(contagem[c], n)}" for c in classes))
print(f"\nchaves distintas em details: {len(chaves_details)}")
for limite, nome in ((0.5, ">= 50%"), (0.1, ">= 10%"), (0.01, ">= 1%")):
    print(f"  chaves em {nome} dos documentos: {sum(1 for c in chaves_details.values() if c >= limite * n)}")
print(f"  chaves em < 1% dos documentos: {sum(1 for c in chaves_details.values() if c < 0.01 * n)}")
print("  as 10 chaves mais frequentes:")
for chave, c in chaves_details.most_common(10):
    print(f"    {chave:<40}{pct(c, n):>8}")
print(f"\nMaterial em details, todos os produtos: {material_todos} de {n} ({100 * material_todos / n:.2f}%)")
print(f"produtos de vestuário (filtro pelo título do ETL): {vestuario} ({pct(vestuario, n)})")
print(f"Material em details, vestuário: {material_vestuario} de {vestuario} "
      f"({100 * material_vestuario / vestuario:.2f}%)")
print(f"\nduração: {time.perf_counter() - inicio:.0f} s")
