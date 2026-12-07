"""
Récupération des passages utiles aux outils de calcul (ratios, incohérences).

Ces outils savent PRÉCISÉMENT quels libellés financiers ils doivent trouver :
plutôt qu'un seul retrieve() sur la question libre de l'utilisateur (souvent
plus proche du vocabulaire d'audit que des pages chiffrées du bilan), on fait
une recherche ciblée par libellé connu et par synonyme, puis on fusionne les
passages trouvés sans doublons. Partagé par ratios.py et
inconsistency_detector.py pour ne pas dupliquer cette logique.
"""

import re

from src.rag.retriever import all_chunks, retrieve
from src.rag.tools._extraction import LABEL_DISPLAY, LABEL_PATTERNS, LABEL_SEARCH_QUERIES

# Nombre maximum de chunks ajoutés par le repli lexical pour un même libellé.
_FALLBACK_PER_LABEL = 3


def retrieve_for_labels(company: str = "", k: int = 5) -> list[dict]:
    source_filter = company or None
    queries = list(LABEL_DISPLAY.values())
    for extra in LABEL_SEARCH_QUERIES.values():
        queries.extend(extra)

    seen: set[tuple] = set()
    hits = []
    for query in queries:
        for h in retrieve(query, k=k, source_filter=source_filter):
            key = (h["source"], h["page"], h["text"])
            if key not in seen:
                seen.add(key)
                hits.append(h)

    # Repli lexical : la recherche vectorielle classe les passages par sens
    # général, et un tableau de chiffres (bilan) y est mal représenté. Mesuré
    # avec src/evaluation/eval_qa.py : avec le modèle multilingue, la ligne
    # "TOTAL DES ACTIFS COURANTS" du bilan Délice n'était jamais ramenée, et
    # le ratio de liquidité n'était pas calculable. Pour chaque libellé dont
    # aucune occurrence n'a été trouvée, on parcourt donc les chunks du
    # document avec la regex du libellé. Limité au rapport d'une entreprise
    # (sans `company`, on ne parcourt pas tout le corpus).
    if company:
        found = " ".join(h["text"] for h in hits)
        missing = [l for l, pat in LABEL_PATTERNS.items() if not re.search(pat, found, re.IGNORECASE)]
        if missing:
            document = all_chunks(company)
            for label in missing:
                added = 0
                for h in document:
                    key = (h["source"], h["page"], h["text"])
                    if key in seen or not re.search(LABEL_PATTERNS[label], h["text"], re.IGNORECASE):
                        continue
                    seen.add(key)
                    hits.append(h)
                    added += 1
                    if added >= _FALLBACK_PER_LABEL:
                        break
    return hits


def as_context(hits: list[dict]) -> str:
    return "\n\n".join(f"[{h['source']} p.{h['page']}] {h['text']}" for h in hits)
