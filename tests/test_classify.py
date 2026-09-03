"""Tests unitaires pour la logique de classification."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.transform.classify import (
    classify_binational_type,
    classify_switch_status,
    normalise_name,
)


def test_classify_binational_type():
    """Test les 4 catégories de binationalité."""

    # Case 1: Né en Afrique, caps pour pays africain
    assert classify_binational_type(
        birth_country="SN",
        nationalities=["SN"],
        senior_caps_country="SN"
    ) == "né_afrique"

    # Case 2: Né en France (hors Afrique), choisit club français, pas capé
    assert classify_binational_type(
        birth_country="FR",
        nationalities=["FR"],
        senior_caps_country=None
    ) == "diaspora_choix_europe"

    # Case 3: Né en France, double national, capé pour Sénégal
    assert classify_binational_type(
        birth_country="FR",
        nationalities=["FR", "SN"],
        senior_caps_country="SN"
    ) == "diaspora_choix_afrique"

    # Case 4: Naturalisé français, caps pour France (avant naturalisation en théorie, mais caps après)
    assert classify_binational_type(
        birth_country="CI",
        nationalities=["FR"],  # Naturalisé
        senior_caps_country="FR"
    ) == "naturalisé"

    print("✓ test_classify_binational_type PASSED")


def test_classify_switch_status():
    """Test le statut d'éligibilité pour changement de fédération."""

    # Déjà capé = ineligible
    assert classify_switch_status(
        nationalities=["CI", "FR"],
        senior_caps_country="FR",
        youth_caps_countries=["FR"]
    ) == "capped"

    # Pas capé mais double national = eligible
    assert classify_switch_status(
        nationalities=["SN", "FR"],
        senior_caps_country=None,
        youth_caps_countries=[]
    ) == "eligible"

    # Single national = ineligible
    assert classify_switch_status(
        nationalities=["FR"],
        senior_caps_country=None,
        youth_caps_countries=[]
    ) == "ineligible"

    # Caps jeunes mais pas senior = eligible (rare mais possible)
    assert classify_switch_status(
        nationalities=["MA", "FR"],
        senior_caps_country=None,
        youth_caps_countries=["FR"]
    ) == "eligible"

    print("✓ test_classify_switch_status PASSED")


def test_normalise_name():
    """Test la normalisation des noms (translittération, accents)."""
    
    # Accents et diacritiques
    assert normalise_name("Sadio Mané") == "sadio mane"
    assert normalise_name("N'Golo Kanté") == "ngolo kante"
    assert normalise_name("Pépé") == "pepe"
    
    # Espaces multiples
    assert normalise_name("Mohamed  Salah") == "mohamed salah"
    
    # Majuscules/minuscules
    assert normalise_name("RIYAD MAHREZ") == "riyad mahrez"

    print("✓ test_normalise_name PASSED")


if __name__ == "__main__":
    try:
        test_classify_binational_type()
        test_classify_switch_status()
        test_normalise_name()
        print("\n✓ All tests passed!")
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
