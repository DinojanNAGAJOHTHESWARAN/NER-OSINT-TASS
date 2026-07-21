"""
dashboard.py — Étape 6 : création automatique de la data view Kibana.

Crée la data view 'tass_osint' dans Kibana via l'API, ce qui permet
d'accéder immédiatement aux dashboards sans configuration manuelle.

Prérequis dans .env :
  ELASTIC_ENDPOINT=https://...es.region.gcp.elastic.cloud
  KIBANA_ENDPOINT=https://...kb.region.gcp.elastic.cloud   ← à ajouter
  ELASTIC_API_KEY=votre_cle_api
"""

import os
import requests
from dotenv import load_dotenv
from App.config import ES_INDEX

load_dotenv()


def create_data_view() -> None:
    """Crée la data view Kibana pour l'index tass_osint."""

    kibana_endpoint = os.getenv("KIBANA_ENDPOINT")
    api_key         = os.getenv("ELASTIC_API_KEY")

    if not kibana_endpoint or not api_key:
        raise EnvironmentError(
            "KIBANA_ENDPOINT et ELASTIC_API_KEY doivent être définis dans .env"
        )

    url     = f"{kibana_endpoint}/api/data_views/data_view"
    headers = {
        "Authorization": f"ApiKey {api_key}",
        "Content-Type":  "application/json",
        "kbn-xsrf":      "true",
    }
    payload = {
        "data_view": {
            "title":      ES_INDEX,
            "name":       "TASS OSINT",
            "timeFieldName": "date",
        }
    }

    print(f"[Dashboard] Connexion à Kibana : {kibana_endpoint}")
    response = requests.post(url, json=payload, headers=headers)

    if response.status_code in (200, 201):
        data_view_id = response.json().get("data_view", {}).get("id", "N/A")
        print(f"[Dashboard] ✓ Data view 'TASS OSINT' créée (id: {data_view_id})")
        print("[Dashboard] Tu peux maintenant construire les dashboards dans Kibana.")
        _print_dashboard_instructions()
    elif response.status_code == 409:
        print("[Dashboard] ℹ Data view 'TASS OSINT' déjà existante — rien à faire.")
        _print_dashboard_instructions()
    else:
        print(f"[Dashboard] ✗ Erreur {response.status_code} : {response.text}")
        print("[Dashboard] Crée la data view manuellement dans Kibana :")
        print("  Menu ☰ → Management → Data Views → Create data view")
        print(f"  Index pattern : {ES_INDEX}  |  Timestamp field : date")


def _print_dashboard_instructions() -> None:
    """Affiche les instructions pas à pas pour créer les 4 dashboards dans Kibana."""
    print()
    print("=" * 60)
    print("  INSTRUCTIONS — DASHBOARDS KIBANA (5-10 min)")
    print("=" * 60)
    print("""
Dans Kibana → Dashboards → Create dashboard → Add panel :

──────────────────────────────────────────────────────────
DASHBOARD 1 — Top entités (3 barres horizontales)
──────────────────────────────────────────────────────────
Panel 1 : Top armes (WEAPON)
  → Lens > Bar horizontal
  → Horizontal axis : Top values of  entities.WEAPON  (Top 20)
  → Vertical axis   : Count of records
  → Titre : "Top 20 — Armes citées"

Panel 2 : Top unités (MIL_UNIT)
  → Même config avec  entities.MIL_UNIT
  → Titre : "Top 20 — Unités militaires"

Panel 3 : Top organisations (MIL_ORG)
  → Même config avec  entities.MIL_ORG
  → Titre : "Top 20 — Organisations militaires"

──────────────────────────────────────────────────────────
DASHBOARD 2 — Évolution temporelle
──────────────────────────────────────────────────────────
Panel 4 : Mentions par semaine
  → Lens > Area chart (ou Bar vertical stacked)
  → Horizontal axis : date  (intervalle : semaine)
  → Vertical axis   : Count of records
  → Breakdown by    : Top values of entities.WEAPON (Top 5)
  → Titre : "Évolution temporelle des mentions"

──────────────────────────────────────────────────────────
DASHBOARD 3 — Co-occurrences
──────────────────────────────────────────────────────────
Panel 5 : Table armes × organisations
  → Lens > Data table
  → Row    : Top values of  entities.WEAPON   (Top 10)
  → Column : Top values of  entities.MIL_ORG  (Top 5)
  → Metric : Count of records
  → Titre : "Co-occurrences Armes × Organisations"

──────────────────────────────────────────────────────────
DASHBOARD 4 — Filtre temporel global
──────────────────────────────────────────────────────────
  → En haut du dashboard : icône calendrier
  → Choisir une plage (ex. Last 1 year ou Custom range)
  → Ce filtre s'applique à TOUS les panels du dashboard

──────────────────────────────────────────────────────────
→ Sauvegarde chaque dashboard (bouton Save en haut à droite)
→ Fais des screenshots pour ton rapport PDF
""")
