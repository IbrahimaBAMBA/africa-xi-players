"""Assign binational_type and switch_status.

This module is the analytical core of the project. Everything else moves data
around; this decides what the data means.

Design principle: when evidence is insufficient, say so. `undetermined` and
`unknown` are correct answers. A confident wrong label is worse than an honest
gap, because downstream users act on it.
"""

from __future__ import annotations

import unicodedata

# Seven launch federations.
CAF_SCOPE: set[str] = {"CIV", "SEN", "MAR", "CMR", "DZA", "MLI", "NGA"}

# Full CAF membership, used to tell "African but out of scope" from "not African".
CAF_ALL: set[str] = {
    "AGO", "BDI", "BEN", "BFA", "BWA", "CAF", "CIV", "CMR", "COD", "COG", "COM",
    "CPV", "DJI", "DZA", "EGY", "ERI", "ETH", "GAB", "GHA", "GIN", "GMB", "GNB",
    "GNQ", "KEN", "LBR", "LBY", "LSO", "MAR", "MDG", "MLI", "MOZ", "MRT", "MUS",
    "MWI", "NAM", "NER", "NGA", "RWA", "SDN", "SEN", "SLE", "SOM", "SSD", "STP",
    "SWZ", "SYC", "TCD", "TGO", "TUN", "TZA", "UGA", "ZAF", "ZMB", "ZWE",
}


def normalise_name(name: str) -> str:
    """Lowercase, strip accents and punctuation. Used as a matching key.

    Critical for African names, which are transliterated inconsistently across
    sources: "Nicolas Pepe" / "Nicolas Pepe", "Sadio Mane" / "Sadio Mane".
    """
    decomposed = unicodedata.normalize("NFKD", name)
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    cleaned = "".join(c if c.isalnum() or c.isspace() else " " for c in stripped)
    return " ".join(cleaned.lower().split())


def classify_binational_type(
    *,
    birth_country: str | None,
    nationalities: list[str],
    senior_caps_country: str | None,
) -> str:
    """Assign one of the four categories, or `undetermined`.

    Cases, in resolution order:
      born_africa            born in a CAF country, represents it (or uncapped)
      diaspora_chose_africa  born abroad, capped by a CAF side
      diaspora_chose_europe  born abroad, holds CAF nationality, capped elsewhere
      naturalised            CAF nationality without birth link, capped by CAF
      undetermined           insufficient evidence
    """
    caf_nationalities = [n for n in nationalities if n in CAF_ALL]

    if not caf_nationalities and senior_caps_country not in CAF_ALL:
        return "undetermined"

    born_in_caf = birth_country in CAF_ALL if birth_country else False
    capped_by_caf = senior_caps_country in CAF_ALL if senior_caps_country else False
    capped_elsewhere = bool(senior_caps_country) and not capped_by_caf

    if born_in_caf:
        # Born in Africa. Capped elsewhere still counts as diaspora-by-choice:
        # the sporting allegiance, not the birthplace, defines the category.
        if capped_elsewhere:
            return "diaspora_chose_europe"
        return "born_africa"

    if birth_country is None:
        # Unknown birthplace. Infer only from a CAF cap; otherwise abstain.
        return "diaspora_chose_africa" if capped_by_caf else "undetermined"

    # Born outside Africa.
    if capped_by_caf:
        # Distinguishing descent from naturalisation needs parentage data that
        # Wikidata rarely carries. Heuristic: holding the nationality alongside
        # another suggests descent; holding it alone suggests naturalisation.
        if len(caf_nationalities) >= 1 and len(nationalities) > 1:
            return "diaspora_chose_africa"
        return "naturalised"

    if capped_elsewhere and caf_nationalities:
        return "diaspora_chose_europe"

    if caf_nationalities:
        # Uncapped, born abroad, holds CAF nationality. The scouting population.
        return "diaspora_chose_africa"

    return "undetermined"


def classify_switch_status(
    *,
    nationalities: list[str],
    senior_caps_country: str | None,
    senior_caps_count: int | None,
) -> str:
    """Flag players who may still change federation.

    Approximates FIFA Statutes Article 9.

    LIMITATIONS - read before relying on this field:
      * Friendlies do not tie a player; Wikidata does not distinguish them.
      * The under-21 / three-match provisions are not modelled.
      * Residency-based eligibility is not modelled.
      * Parentage and grandparentage are not modelled.

    `eligible` means WORTH INVESTIGATING, never CONFIRMED AVAILABLE.
    """
    caf_in_scope = [n for n in nationalities if n in CAF_SCOPE]

    if not caf_in_scope:
        return "unknown"

    if senior_caps_country is None:
        # Uncapped and holds an in-scope nationality: the core target profile.
        return "eligible"

    if senior_caps_country in CAF_SCOPE:
        return "committed"

    # Capped by a non-CAF side. A switch may remain possible under Article 9
    # if those caps were friendlies or fell under the youth provisions, but we
    # cannot verify that here.
    if senior_caps_count is not None and senior_caps_count == 0:
        return "eligible"

    return "unknown"


def compute_confidence(
    *,
    birth_date: str | None,
    birth_country: str | None,
    nationalities: list[str],
    senior_caps_country: str | None,
    binational_type: str,
) -> float:
    """Score field completeness and internal consistency, 0.0-1.0."""
    score = 0.0

    if nationalities:
        score += 0.30
    if birth_country:
        score += 0.25
    if birth_date:
        score += 0.20
    if senior_caps_country:
        score += 0.15
    if binational_type != "undetermined":
        score += 0.10

    return round(min(score, 1.0), 2)
