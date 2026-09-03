"""Validation du schéma et des contraintes de données."""

import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Schéma requis (depuis docs/SCHEMA.md v1.0.0)
REQUIRED_FIELDS = {
    "wikidata_qid": str,
    "name": str,
    "birth_country": str,
    "birth_year": (int, type(None)),
    "nationalities": list,  # ISO 3166-1 alpha-2
    "senior_caps_country": (str, type(None)),  # ISO 3166-1 alpha-2
    "senior_goals_country": (int, type(None)),
    "youth_caps_countries": list,  # ISO 3166-1 alpha-2
    "position": (str, type(None)),  # GK, D, M, F ou combined: D/M, M/F, etc.
    "binational_type": str,  # né_afrique, diaspora_choix_europe, diaspora_choix_afrique, naturalisé
    "switch_status": str,  # eligible, capped, ineligible, unknown
    "confidence": float,  # 0.0-1.0
    "source": str,  # wikidata, fbref_scrape, manual_override, etc.
    "last_updated": str,  # ISO 8601
}

VALID_BINATIONAL_TYPES = {
    "né_afrique",
    "diaspora_choix_europe",
    "diaspora_choix_afrique",
    "naturalisé",
}

VALID_SWITCH_STATUSES = {
    "eligible",
    "capped",
    "ineligible",
    "unknown",
}

VALID_POSITIONS = {
    "GK", "D", "M", "F",
    "D/M", "M/F", "D/F",  # Combined
    None,  # Unknow
}


def validate_record(record: Dict[str, Any], row_num: int) -> List[Tuple[str, str]]:
    """Valide un enregistrement joueur. Retourne liste (champ, erreur)."""
    errors = []

    # Vérifier les champs requis
    for field, expected_type in REQUIRED_FIELDS.items():
        if field not in record:
            errors.append((field, f"Champ manquant (ligne {row_num})"))
            continue

        value = record[field]
        if value is None and expected_type == (int, type(None)):
            continue
        if value is None and expected_type == (str, type(None)):
            continue

        if not isinstance(value, expected_type if isinstance(expected_type, tuple) else expected_type):
            errors.append((field, f"Type invalide : {type(value).__name__} au lieu de {expected_type} (ligne {row_num})"))

    # Validations métier
    if record.get("binational_type") not in VALID_BINATIONAL_TYPES:
        errors.append(("binational_type", f"Valeur invalide : '{record.get('binational_type')}' (ligne {row_num})"))

    if record.get("switch_status") not in VALID_SWITCH_STATUSES:
        errors.append(("switch_status", f"Valeur invalide : '{record.get('switch_status')}' (ligne {row_num})"))

    if record.get("position") and record["position"] not in VALID_POSITIONS:
        errors.append(("position", f"Valeur invalide : '{record.get('position')}' (ligne {row_num})"))

    confidence = record.get("confidence")
    if confidence is not None and not (0.0 <= confidence <= 1.0):
        errors.append(("confidence", f"Doit être entre 0.0 et 1.0 (ligne {row_num})"))

    # QID Wikidata doit être Q + chiffres
    qid = record.get("wikidata_qid", "")
    if not (isinstance(qid, str) and qid.startswith("Q") and qid[1:].isdigit()):
        errors.append(("wikidata_qid", f"Format invalide : '{qid}' (ligne {row_num})"))

    # Les nationalités doivent être ISO 3166-1 alpha-2
    for nat in record.get("nationalities", []):
        if not (isinstance(nat, str) and len(nat) == 2 and nat.isupper()):
            errors.append(("nationalities", f"Code ISO invalide : '{nat}' (ligne {row_num})"))

    return errors


def validate_dataset(data: List[Dict[str, Any]]) -> Tuple[bool, List[str]]:
    """Valide l'ensemble du dataset. Retourne (is_valid, list of errors)."""
    all_errors = []
    qid_seen = set()

    for idx, record in enumerate(data, start=1):
        errors = validate_record(record, idx)
        all_errors.extend([(err[0], err[1]) for err in errors])

        # Déduplication sur QID
        qid = record.get("wikidata_qid")
        if qid in qid_seen:
            all_errors.append(("wikidata_qid", f"Doublon : QID {qid} (lignes {idx})"))
        qid_seen.add(qid)

    if all_errors:
        for field, error in all_errors[:20]:  # Afficher les 20 premiers
            logger.error(f"[{field}] {error}")
        if len(all_errors) > 20:
            logger.error(f"... et {len(all_errors) - 20} autres erreurs")
        return False, [str(e) for e in all_errors]
    else:
        logger.info(f"✓ Dataset valide : {len(data)} joueurs")
        return True, []


if __name__ == "__main__":
    # Test avec données JSON
    if len(sys.argv) > 1:
        filepath = Path(sys.argv[1])
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            is_valid, errors = validate_dataset(data)
            sys.exit(0 if is_valid else 1)
