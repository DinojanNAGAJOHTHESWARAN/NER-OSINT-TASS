"""
annotation.py — Étape 2 : sélection des articles et pré-annotation.

Approche : pré-annotation par matching lexical strict (déterministe,
offsets garantis exacts). Équivalent au "LLM pré-annotateur" du cours
mais sans appel API — cohérence > exhaustivité (cf. consigne).

Produit :
  - selection_for_annotation.json  (500 articles choisis)
  - annotations.json               (format spaCy)
  - annotations_readable_sample.json (20 exemples pour validation humaine)
"""

import json
import re
import random

from App.config import (
    CORPUS, SELECTION, ANNOTATIONS, ANNOTATIONS_READABLE,
    N_ARTICLES_TO_ANNOTATE, N_DENSE, ANNOTATION_SEED,
)
from App.lexicon import LEXICON

random.seed(ANNOTATION_SEED)

# Termes triés par longueur décroissante (matcher les expressions longues d'abord)
ALL_TERMS = sorted(
    [(term, label) for label, terms in LEXICON.items() for term in terms],
    key=lambda x: len(x[0]),
    reverse=True,
)
COMPILED = [
    (re.compile(r"\b" + re.escape(term) + r"\b", flags=re.IGNORECASE), label)
    for term, label in ALL_TERMS
]


# ── Sélection ──────────────────────────────────────────────────────────────

def _count_label_hits(text: str) -> int:
    """Nombre de labels distincts détectés dans le texte (0-3)."""
    low = text.lower()
    return sum(
        1 for label, terms in LEXICON.items()
        if any(re.search(r"\b" + re.escape(t.lower()) + r"\b", low) for t in terms)
    )


def select_articles() -> list[dict]:
    """
    Sélectionne N_ARTICLES_TO_ANNOTATE articles depuis corpus.json :
    moitié 'denses' (≥2 labels détectés), moitié aléatoires.
    Écrit selection_for_annotation.json.
    """
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))

    dense  = [a for a in corpus if _count_label_hits(a["text"]) >= 2]
    sparse = [a for a in corpus if _count_label_hits(a["text"]) <  2]

    random.shuffle(dense)
    random.shuffle(sparse)

    n_dense  = min(N_DENSE, len(dense))
    n_sparse = min(N_ARTICLES_TO_ANNOTATE - n_dense, len(sparse))
    selection = dense[:n_dense] + sparse[:n_sparse]
    random.shuffle(selection)

    SELECTION.write_text(json.dumps(selection, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Annotation] Sélection : {len(selection)} articles ({n_dense} denses + {n_sparse} aléatoires)")
    return selection


# ── Annotation ─────────────────────────────────────────────────────────────

def _annotate_text(text: str) -> list[tuple[int, int, str]]:
    """Retourne la liste des entités (start, end, label) sans chevauchement."""
    occupied = [False] * len(text)
    entities = []
    for pattern, label in COMPILED:
        for m in pattern.finditer(text):
            s, e = m.start(), m.end()
            if any(occupied[s:e]):
                continue
            entities.append((s, e, label))
            for i in range(s, e):
                occupied[i] = True
    return sorted(entities, key=lambda x: x[0])


def annotate() -> list:
    """
    Annote les articles sélectionnés et produit :
      - annotations.json (format spaCy)
      - annotations_readable_sample.json (20 exemples lisibles pour validation humaine)
    """
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    print(f"[Annotation] Articles à annoter : {len(selection)}")

    spacy_data = []
    label_counts = {"WEAPON": 0, "MIL_UNIT": 0, "MIL_ORG": 0}
    articles_with_entities = 0

    for art in selection:
        entities = _annotate_text(art["text"])
        if entities:
            articles_with_entities += 1
            for _, _, lbl in entities:
                label_counts[lbl] += 1
        spacy_data.append([
            art["text"],
            {"entities": [[s, e, l] for s, e, l in entities]},
        ])

    ANNOTATIONS.write_text(json.dumps(spacy_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # Échantillon lisible pour validation humaine (obligatoire selon le cours)
    readable = []
    for text, ann in spacy_data:
        if not ann["entities"]:
            continue
        readable.append({
            "text": text,
            "entities": [
                {"text": text[s:e], "label": l, "start": s, "end": e}
                for s, e, l in ann["entities"]
            ],
        })
        if len(readable) >= 20:
            break
    ANNOTATIONS_READABLE.write_text(json.dumps(readable, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[Annotation] Articles avec entités : {articles_with_entities}/{len(selection)}")
    print(f"[Annotation] Décompte : {label_counts} | Total : {sum(label_counts.values())}")
    print(f"[Annotation] ⚠ Validation humaine requise : ouvre {ANNOTATIONS_READABLE}")
    return spacy_data
