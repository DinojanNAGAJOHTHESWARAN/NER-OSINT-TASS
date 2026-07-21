"""
extraction.py — Étape 1 : extraction et nettoyage du corpus brut.

Lit data_set.json (articles TASS rubrique Guerre) et produit corpus.json :
un objet JSON par article, avec texte nettoyé et métadonnées utiles.
"""

import json
import re
from datetime import datetime, timezone

from App.config import RAW_DATA, CORPUS


def clean_text(text: str) -> str:
    """Nettoyage minimal : normalise les espaces, supprime les artefacts."""
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    return text.strip()


def extract_corpus() -> list[dict]:
    """
    Charge data_set.json, nettoie chaque article et écrit corpus.json.
    Retourne la liste des articles conservés.
    """
    print("[Extraction] Chargement de", RAW_DATA)
    raw = json.loads(RAW_DATA.read_text(encoding="utf-8"))
    print(f"[Extraction] Articles bruts : {len(raw)}")

    corpus = []
    skipped = 0

    for article in raw:
        text = clean_text(article.get("text", ""))
        if not text:
            skipped += 1
            continue

        ts = article.get("date")
        iso_date = (
            datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
            if isinstance(ts, (int, float))
            else None
        )

        corpus.append({
            "id":        article.get("id"),
            "date":      iso_date,
            "timestamp": ts,
            "title":     clean_text(article.get("title", "")),
            "url":       "https://tass.com" + article["link"] if article.get("link") else None,
            "tags":      article.get("tags", []),
            "text":      text,
        })

    CORPUS.write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Extraction] Conservés : {len(corpus)}  |  Exclus (texte vide) : {skipped}")
    print(f"[Extraction] Écrit dans {CORPUS}")
    return corpus
