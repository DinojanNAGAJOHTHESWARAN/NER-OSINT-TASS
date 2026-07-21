"""
ingestion.py — Étape 5 : ingestion dans Elasticsearch.

Lit corpus_enriched.json et indexe chaque article dans Elasticsearch
avec un mapping adapté (texte, date, entités structurées par type).

Prérequis : fichier .env avec :
  ELASTIC_ENDPOINT=https://...es.region.gcp.elastic.cloud
  ELASTIC_API_KEY=votre_cle_api
"""

import json
import os

from dotenv import load_dotenv
from elasticsearch import Elasticsearch, helpers

from App.config import CORPUS_ENRICHED, ES_INDEX, ES_BULK_CHUNK, LABELS

load_dotenv()

MAPPING = {
    "mappings": {
        "properties": {
            "id":        {"type": "keyword"},
            "date":      {"type": "date"},
            "timestamp": {"type": "long"},
            "title":     {"type": "text"},
            "url":       {"type": "keyword"},
            "tags":      {"type": "keyword"},
            "text":      {"type": "text"},
            "entities": {
                "properties": {
                    label: {"type": "keyword"} for label in LABELS
                }
            },
        }
    }
}


def ingest() -> None:
    """
    Crée (ou recrée) l'index Elasticsearch et ingère tous les articles
    en bulk depuis corpus_enriched.json.
    """
    endpoint = os.getenv("ELASTIC_ENDPOINT")
    api_key  = os.getenv("ELASTIC_API_KEY")

    if not endpoint or not api_key:
        raise EnvironmentError(
            "ELASTIC_ENDPOINT et ELASTIC_API_KEY doivent être définis dans .env"
        )

    print(f"[Ingestion] Connexion à {endpoint} ...")
    es = Elasticsearch(endpoint, api_key=api_key)
    version = es.info()["version"]["number"]
    print(f"[Ingestion] Connecté : Elasticsearch {version}")

    if es.indices.exists(index=ES_INDEX):
        es.indices.delete(index=ES_INDEX)
        print(f"[Ingestion] Index '{ES_INDEX}' supprimé (recréation).")

    es.indices.create(index=ES_INDEX, body=MAPPING)
    print(f"[Ingestion] Index '{ES_INDEX}' créé avec le mapping.")

    corpus = json.loads(CORPUS_ENRICHED.read_text(encoding="utf-8"))
    print(f"[Ingestion] Documents à ingérer : {len(corpus)}")

    def generate():
        for art in corpus:
            yield {"_index": ES_INDEX, "_id": str(art["id"]), "_source": art}

    success, failed = helpers.bulk(
        es, generate(),
        chunk_size=ES_BULK_CHUNK,
        raise_on_error=False,
        stats_only=True,
    )
    print(f"[Ingestion] Terminé : {success} indexés  |  {failed} échecs.")
