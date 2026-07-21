# AI Deployment — IA appliquée au renseignement OSINT

Pipeline complet : extraction d'un corpus d'articles TASS ("Guerre") → NER
custom (WEAPON / MIL_UNIT / MIL_ORG) → indexation Elasticsearch → dashboards
Kibana.

## Arborescence

```
.
├── main.py                    # orchestrateur : lance les 6 étapes du pipeline
├── src/
│   ├── extraction.py          # étape 1 — parsing JSON, nettoyage du texte
│   ├── annotation.py          # étape 2 — pré-annotation LLM
│   ├── lexicon.py             # listes de termes WEAPON / MIL_UNIT / MIL_ORG
│   ├── training.py            # étape 3 — fine-tuning spaCy (transfer learning)
│   ├── inference.py           # étape 4 — application du modèle au corpus
│   ├── ingestion.py           # étape 5 — indexation Elasticsearch
│   └── dashboard.py           # étape 6 — création des panels Kibana
├── config/
│   ├── config.py               # constantes / clés API / chemins
│   └── config.cfg              # config d'entraînement spaCy
├── data/
│   ├── raw/data_set.json                       # corpus source
│   ├── processed/corpus.json                   # texte nettoyé
│   ├── processed/corpus_enriched.json           # texte + entités extraites
│   └── annotations/
│       ├── selection_for_annotation.json        # échantillon sélectionné
│       ├── annotations.json                     # annotations format spaCy
│       └── annotations_readable_sample.json      # échantillon validé à la main
├── model/
│   ├── train.spacy / dev.spacy                  # binaires DocBin
│   └── output/model-best/                       # modèle NER fine-tuné
└── docs/
    └── screenshots/                              # captures des dashboards Kibana
```

## Reproduire le pipeline

```bash
python3 main.py
```

## Schéma d'entités

| Label | Définition | Exemples |
|---|---|---|
| WEAPON | systèmes et matériels | missile, char, drone |
| MIL_UNIT | unités combattantes | brigade, bataillon, division |
| MIL_ORG | organisations de haut niveau | état-major, ministère de la Défense |

## Note OSINT

Le corpus provient de TASS, média d'État russe : les entités reflètent ce
qu'une source affirme, pas un fait vérifié. Voir `docs/note_renseignement.md`.
