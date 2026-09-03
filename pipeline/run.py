#!/usr/bin/env python3
"""Orchestrateur principal du pipeline.

Charge de travail :
  1. Extraire les joueurs depuis Wikidata (par pays, avec hubs diaspora)
  2. Transformer et classifier (binational_type, switch_status)
  3. Valider le schéma
  4. Exporter en CSV/JSON/Parquet

Usage:
  python pipeline/run.py [--country CI,SN,MA] [--output data/]
"""

import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# Imports locaux
sys.path.insert(0, str(Path(__file__).parent))
from extract.wikidata import extract_all
from transform.classify import classify_players
from validate import validate_dataset
from load.export import export_all


def main(countries: List[str] = None, output_dir: str = "data") -> int:
    """Exécute le pipeline complet.
    
    Args:
        countries: Liste des codes ISO (ex: ['CI', 'SN']). Si None, tous les pays.
        output_dir: Répertoire de sortie.
    
    Returns:
        0 si succès, 1 sinon.
    """
    logger.info(f"=== AFRICA XI PLAYERS PIPELINE ===")
    logger.info(f"Cibles : {countries or 'tous les 7 pays'}")
    logger.info(f"Sortie : {output_dir}")

    try:
        # Étape 1 : Extraction
        logger.info("\n[1/4] Extraction depuis Wikidata...")
        players = extract_all(countries=countries)
        logger.info(f"  → {len(players)} joueurs extraits")
        if not players:
            logger.error("  ✗ Aucun joueur trouvé. Vérifier la config pays et la connexion WDQS.")
            return 1

        # Étape 2 : Transformation
        logger.info("\n[2/4] Classification et enrichissement...")
        players = classify_players(players)
        logger.info(f"  → Classification complétée")

        # Étape 3 : Validation
        logger.info("\n[3/4] Validation du schéma...")
        is_valid, errors = validate_dataset(players)
        if not is_valid:
            logger.error(f"  ✗ {len(errors)} erreurs détectées")
            return 1
        logger.info(f"  ✓ {len(players)} joueurs valides")

        # Étape 4 : Export
        logger.info("\n[4/4] Export...")
        export_all(players, output_dir=output_dir)
        logger.info(f"  ✓ Fichiers générés dans {output_dir}/")

        # Résumé
        logger.info(f"\n=== SUCCÈS ===")
        logger.info(f"Total : {len(players)} joueurs")
        logger.info(f"Timestamp : {datetime.utcnow().isoformat()}Z")
        return 0

    except Exception as e:
        logger.error(f"\n✗ Erreur : {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Pipeline d'extraction et de classification des joueurs africains."
    )
    parser.add_argument(
        "--country",
        type=str,
        default=None,
        help="Codes ISO séparés par virgule (ex: CI,SN,MA). Défaut: tous."
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data",
        help="Répertoire de sortie (défaut: data/)"
    )

    args = parser.parse_args()
    countries = args.country.split(",") if args.country else None

    sys.exit(main(countries=countries, output_dir=args.output))
