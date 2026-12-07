"""
Tests de l'extraction des chiffres, sans ChromaDB ni modèle d'embeddings :
on donne directement tous les chunks d'un PDF à l'extracteur (= retrieval
parfait). Si un test échoue ici, le problème vient des regex, pas du RAG.

Usage : python -m pytest tests/
"""

import pytest

from src.ingestion.chunker import chunk_pages
from src.ingestion.pdf_parser import extract_text_by_page
from src.rag.tools._extraction import Chunk, extract_all, group_by_label


def _values(pdf: str) -> dict[str, set[float]]:
    pages = extract_text_by_page(f"data/raw/{pdf}")
    chunks = [Chunk(c["source"], str(c["page"]), c["text"]) for c in chunk_pages(pages, pdf)]
    return {label: {v.value for v in vals} for label, vals in group_by_label(extract_all(chunks)).items()}


@pytest.fixture(scope="module")
def delice():
    return _values("delice_holding_2024.pdf")


@pytest.fixture(scope="module")
def exemple():
    return _values("exemple_rapport_test.pdf")


@pytest.mark.parametrize(
    "label, expected",
    [
        ("resultat_net", 58_901_016),
        ("chiffre_affaires", 61_732_497),  # "Total des produits d'exploitation" (holding)
        ("capitaux_propres", 621_435_474),
        ("total_bilan", 623_715_162),
        ("actif_circulant", 50_374_600),
    ],
)
def test_delice_values(delice, label, expected):
    # Une seule valeur par libellé : la colonne 2023 ne doit pas être reprise.
    assert delice.get(label) == {expected}


def test_exemple_detects_injected_inconsistency(exemple):
    # 45,2 M dans le résumé exécutif vs 45,3 M dans les états détaillés
    assert exemple["chiffre_affaires"] == {45_200_000, 45_300_000}


def test_exemple_other_values(exemple):
    assert exemple["resultat_net"] == {6_100_000}
    assert exemple["capitaux_propres"] == {32_400_000}
    assert exemple["dette_financiere"] == {12_700_000}


def test_delice_current_liabilities_components(delice):
    # Pas de "Total des passifs courants" dans ce bilan : on lit les composantes.
    # La variation de l'état des flux (F-1 : 197 268) ne doit PAS être reprise.
    assert delice["pc_fournisseurs"] == {30_170}
    assert delice["pc_autres"] == {1_637_294}
