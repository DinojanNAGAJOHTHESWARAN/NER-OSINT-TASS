"""
training.py — Étape 3 : conversion au format spaCy + fine-tuning du NER.

1. Split train/dev (80/20)
2. Conversion en fichiers binaires .spacy via DocBin
3. Génération de la config spaCy (transfer learning depuis en_core_web_sm)
4. Lancement de python -m spacy train (via subprocess)
"""

import json
import random
import subprocess
import sys
from pathlib import Path

import spacy
from spacy.tokens import DocBin

from App.config import (
    ANNOTATIONS, TRAIN_SPACY, DEV_SPACY,
    SPACY_CONFIG, MODEL_OUTPUT, SPACY_MODEL,
    TRAIN_SPLIT, ANNOTATION_SEED,
)

random.seed(ANNOTATION_SEED)


# ── Conversion .spacy ──────────────────────────────────────────────────────

def _build_docbin(examples: list, name: str) -> DocBin:
    nlp = spacy.blank("en")
    db = DocBin()
    dropped = 0
    kept = 0
    for text, ann in examples:
        doc = nlp.make_doc(text)
        ents = []
        for s, e, label in ann["entities"]:
            span = doc.char_span(s, e, label=label, alignment_mode="contract")
            if span is None:
                dropped += 1
                continue
            ents.append(span)
        doc.ents = spacy.util.filter_spans(ents)
        kept += len(doc.ents)
        db.add(doc)
    print(f"[Training] [{name}] entités conservées : {kept}  |  droppées : {dropped}")
    return db


def make_spacy_data() -> None:
    """Charge annotations.json, split 80/20, écrit train.spacy et dev.spacy."""
    data = json.loads(ANNOTATIONS.read_text(encoding="utf-8"))
    random.shuffle(data)
    split = int(len(data) * TRAIN_SPLIT)
    train_data, dev_data = data[:split], data[split:]
    print(f"[Training] Total : {len(data)}  |  Train : {len(train_data)}  |  Dev : {len(dev_data)}")

    _build_docbin(train_data, "train").to_disk(TRAIN_SPACY)
    _build_docbin(dev_data,   "dev").to_disk(DEV_SPACY)
    print(f"[Training] Écrits : {TRAIN_SPACY} / {DEV_SPACY}")


# ── Config spaCy ───────────────────────────────────────────────────────────

def _generate_config() -> None:
    """Génère config.cfg via spacy init config."""
    print("[Training] Génération de config.cfg ...")
    subprocess.run(
        [sys.executable, "-m", "spacy", "init", "config",
         str(SPACY_CONFIG), "--lang", "en", "--pipeline", "ner", "--force"],
        check=True,
    )


def _patch_config() -> None:
    """
    Corrige config.cfg pour sourcer en_core_web_sm :
    - [components.ner] ne doit contenir QUE 'source = "en_core_web_sm"'
    - Supprime les sous-sections conflictuelles (model, scorer)
    """
    lines = SPACY_CONFIG.read_text(encoding="utf-8").splitlines()
    drop_sections = {
        "[components.ner.model]",
        "[components.ner.model.tok2vec]",
        "[components.ner.scorer]",
    }
    drop_keys = {"factory", "moves", "update_with_oracle_cut_size", "incorrect_spans_key"}
    out = []
    skip_section = False
    in_ner = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            skip_section = stripped in drop_sections
            in_ner = (stripped == "[components.ner]")
            if not skip_section:
                out.append(line)
            continue
        if skip_section:
            continue
        if in_ner and stripped.split("=")[0].strip() in drop_keys:
            continue
        out.append(line)

    text = "\n".join(out)
    if 'source = "' + SPACY_MODEL + '"' not in text:
        text = text.replace(
            "[components.ner]",
            f'[components.ner]\nsource = "{SPACY_MODEL}"',
            1,
        )
    SPACY_CONFIG.write_text(text + "\n", encoding="utf-8")
    print(f"[Training] config.cfg patché : [components.ner] source = {SPACY_MODEL}")


# ── Entraînement ───────────────────────────────────────────────────────────

def train() -> None:
    """Lance python -m spacy train et sauvegarde le meilleur modèle."""
    _generate_config()
    _patch_config()

    print("[Training] Lancement de l'entraînement (peut prendre plusieurs minutes)...")
    MODEL_OUTPUT.mkdir(exist_ok=True)
    subprocess.run(
        [sys.executable, "-m", "spacy", "train", str(SPACY_CONFIG),
         "--output", str(MODEL_OUTPUT),
         "--paths.train", str(TRAIN_SPACY),
         "--paths.dev",   str(DEV_SPACY)],
        check=True,
    )
    print(f"[Training] Terminé. Meilleur modèle dans {MODEL_OUTPUT / 'model-best'}")
