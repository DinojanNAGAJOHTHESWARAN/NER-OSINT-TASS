"""
inference.py — Étape 4 : inférence NER sur l'ensemble du corpus.

Applique le modèle fine-tuné (output/model-best) aux 21 676 articles
via nlp.pipe() (traitement par lots pour la performance).

Produit corpus_enriched.json : chaque article est enrichi d'un champ
'entities' regroupant les entités détectées par label.
"""

import json
from collections import defaultdict

import spacy

from App.config import CORPUS, CORPUS_ENRICHED, MODEL_BEST, LABELS, INFERENCE_BATCH_SIZE


def run_inference() -> list[dict]:
    """
    Charge le modèle fine-tuné, applique le NER sur tous les articles,
    écrit corpus_enriched.json et retourne la liste enrichie.
    """
    print(f"[Inférence] Chargement du modèle : {MODEL_BEST}")
    nlp = spacy.load(MODEL_BEST)

    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    print(f"[Inférence] Articles à traiter : {len(corpus)}")

    texts = [art["text"] for art in corpus]
    enriched = []
    label_counts = defaultdict(int)
    articles_with_entities = 0

    for art, doc in zip(corpus, nlp.pipe(texts, batch_size=INFERENCE_BATCH_SIZE)):
        by_label = defaultdict(list)
        for ent in doc.ents:
            by_label[ent.label_].append(ent.text)
            label_counts[ent.label_] += 1

        if by_label:
            articles_with_entities += 1

        enriched.append({
            "id":        art["id"],
            "date":      art["date"],
            "timestamp": art["timestamp"],
            "title":     art["title"],
            "url":       art["url"],
            "tags":      art.get("tags", []),
            "text":      art["text"],
            "entities":  {label: by_label.get(label, []) for label in LABELS},
        })

    CORPUS_ENRICHED.write_text(json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Inférence] Articles avec entités : {articles_with_entities}/{len(corpus)}")
    print(f"[Inférence] Décompte : {dict(label_counts)}")
    print(f"[Inférence] Écrit dans {CORPUS_ENRICHED}")
    return enriched
