"""Reviews (Fase 9): falsos negativos do filtro de vestuário e da correspondência de termos (achado MB-11, P-07)."""
from __future__ import annotations

import pytest

from src.etl.transforms.transform_reviews import e_vestuario, padrao_termos, texto_produto

pytestmark = pytest.mark.unitario


@pytest.mark.parametrize("titulo", [
    "Womens Wrap Midi Dress with Belt", "Women's Shirt Dress With a Belt", "Mens Boot Cut Jeans",
    "Bootcut Yoga Pants", "Women Paper Bag Waist Shorts", "Paper-Bag Trousers", "Scarf Neck Blouse",
    "Bra Friendly Tank Top", "O-Ring Zip Hoodie"])
def test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario(titulo):
    assert e_vestuario(titulo)


@pytest.mark.parametrize("titulo", [
    "Shirt Stays for Men", "Leather Belt", "Ankle Boots", "Dress Shoes", "Tote Bag", "Silk Scarf", "Lace Bra",
    "Dress Belt with Buckle", "Ring Pop", None])
def test_acessorios_continuam_excluidos(titulo):
    assert not e_vestuario(titulo)


def test_hifen_entre_palavras_conta_como_espaco_sem_partir_t_shirt():
    padrao = padrao_termos(["long sleeve", "sleeve", "red", "black", "dress", "shirt"])
    texto = texto_produto("Red-Black Long-Sleeve Dress", None, None, None)
    assert texto == "red black long sleeve dress"
    assert set(padrao.findall(texto)) == {"red", "black", "long sleeve", "dress"}
    assert "t-shirt" in texto_produto("Men's Cotton T-Shirt", ["Clothing"], None, None)
    assert texto_produto("X-Large Top", None, None, None) == "x-large top"
