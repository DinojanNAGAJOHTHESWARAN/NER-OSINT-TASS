"""
main.py — Point d'entrée de la pipeline OSINT.

Lance l'ensemble des étapes dans l'ordre :
  1. Extraction      — data_set.json       → corpus.json
  2. Annotation      — corpus.json         → annotations.json
  3. Entraînement    — annotations.json    → output/model-best
  4. Inférence       — corpus.json         → corpus_enriched.json
  5. Ingestion       — corpus_enriched.json → Elasticsearch

Usage :
  python3 main.py              # pipeline complète
  python3 main.py --from 3     # reprendre à partir de l'étape 3
  python3 main.py --only 4     # exécuter uniquement l'étape 4
"""

import argparse
import sys
import time

from App.extraction import extract_corpus
from App.annotation import select_articles, annotate
from App.training   import make_spacy_data, train
from App.inference  import run_inference
from App.ingestion  import ingest
from App.dashboard  import create_data_view


STEPS = {
    1: ("Extraction",   lambda: extract_corpus()),
    2: ("Annotation",   lambda: (select_articles(), annotate())),
    3: ("Entraînement", lambda: (make_spacy_data(), train())),
    4: ("Inférence",    lambda: run_inference()),
    5: ("Ingestion",    lambda: ingest()),
    6: ("Dashboard",    lambda: create_data_view()),
}


def run_step(step_num: int) -> None:
    name, func = STEPS[step_num]
    print()
    print("=" * 55)
    print(f"  ÉTAPE {step_num}/6 — {name.upper()}")
    print("=" * 55)
    t0 = time.time()
    func()
    elapsed = time.time() - t0
    print(f"  ✓ Étape {step_num} terminée en {elapsed:.1f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline OSINT — AI Deployment")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--from", dest="from_step", type=int, default=1,
                       metavar="N", help="Reprendre à partir de l'étape N (défaut: 1)")
    group.add_argument("--only", dest="only_step", type=int,
                       metavar="N", help="Exécuter uniquement l'étape N")
    args = parser.parse_args()

    if args.only_step:
        if args.only_step not in STEPS:
            print(f"Étape invalide : {args.only_step}. Choisir entre 1 et 6.")
            sys.exit(1)
        run_step(args.only_step)
    else:
        steps_to_run = [n for n in sorted(STEPS) if n >= args.from_step]
        print()
        print("╔══════════════════════════════════════════════════════╗")
        print("║     PIPELINE OSINT — TASS WAR CORPUS                ║")
        print("║     AI Deployment — Eugenia School MSc 2025-2026    ║")
        print("╚══════════════════════════════════════════════════════╝")
        print(f"  Étapes à exécuter : {steps_to_run}")
        t_total = time.time()
        for n in steps_to_run:
            run_step(n)
        total = time.time() - t_total
        print()
        print("=" * 55)
        print(f"  ✅ Pipeline terminée en {total:.1f}s")
        print("  → Étapes manuelles restantes :")
        print("  1. Ouvre annotations_readable_sample.json")
        print("     et valide 20 annotations (obligatoire cours)")
        print("  2. Suis les instructions dashboard affichées")
        print("     ci-dessus pour créer les 4 panels Kibana")
        print("=" * 55)


if __name__ == "__main__":
    main()