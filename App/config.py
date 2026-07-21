"""
config.py — Paramètres centraux de la pipeline.
Tous les scripts importent leurs constantes depuis ici.
"""

from pathlib import Path


ROOT_DIR        = Path(__file__).resolve().parent.parent
RAW_DATA        = ROOT_DIR / "data_set.json"
DATA_DIR        = ROOT_DIR / "Data"
CORPUS          = DATA_DIR / "corpus.json"
SELECTION       = DATA_DIR / "selection_for_annotation.json"
ANNOTATIONS     = DATA_DIR / "annotations.json"
ANNOTATIONS_READABLE = DATA_DIR / "annotations_readable_sample.json"
TRAIN_SPACY     = DATA_DIR / "train.spacy"
DEV_SPACY       = DATA_DIR / "dev.spacy"
CORPUS_ENRICHED = DATA_DIR / "corpus_enriched.json"
SPACY_CONFIG    = ROOT_DIR / "App" / "config.cfg"
MODEL_OUTPUT    = ROOT_DIR / "output"
MODEL_BEST      = MODEL_OUTPUT / "model-best"

# ── Annotation ─────────────────────────────────────────────────────────────
N_ARTICLES_TO_ANNOTATE = 500
N_DENSE                = 250          # articles riches en entités
ANNOTATION_SEED        = 42

# ── Entraînement ───────────────────────────────────────────────────────────
TRAIN_SPLIT    = 0.8                  # 80% train / 20% dev
SPACY_MODEL    = "en_core_web_sm"     # modèle de départ (transfer learning)
LABELS         = ["WEAPON", "MIL_UNIT", "MIL_ORG"]

# ── Inférence ──────────────────────────────────────────────────────────────
INFERENCE_BATCH_SIZE = 64

# ── Elasticsearch / Kibana ─────────────────────────────────────────────────
ES_INDEX = "tass_osint"
ES_BULK_CHUNK = 500
# KIBANA_ENDPOINT et ELASTIC_ENDPOINT sont lus depuis .env dans ingestion.py / dashboard.py