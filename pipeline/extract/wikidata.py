"""Extract candidate players from Wikidata via SPARQL.

Wikidata is the v1 backbone for one reason: property P1532 ("country for sport")
is distinct from P27 ("country of citizenship"). That separation is what makes
binational modelling possible at all. No other open, CC0 source encodes it.

Two passes are needed:

  Pass 1 - citizenship. Players holding a target CAF nationality, wherever born.
  Pass 2 - diaspora. Players born in a diaspora hub whose sporting country is a
           target CAF nation. Catches records where citizenship is unstated but
           representation is documented.

The union is deduplicated on QID.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from pathlib import Path

import requests
import yaml

log = logging.getLogger(__name__)

WIKIDATA_SPARQL = "https://query.wikidata.org/sparql"
USER_AGENT = (
    "africa-xi-players/1.0 "
    "(https://github.com/IbrahimaBAMBA/africa-xi-players) python-requests"
)

# Association football player. Q937857 (association football player) is the
# canonical occupation; P106 is occupation.
FOOTBALLER_QID = "Q937857"


@dataclass
class RawPlayer:
    """Untyped Wikidata row, before classification."""

    wikidata_qid: str
    full_name: str
    birth_date: str | None = None
    birth_place: str | None = None
    birth_country: str | None = None
    nationalities: list[str] = field(default_factory=list)
    sport_country: str | None = None
    position: str | None = None


def _query(sparql: str, *, retries: int = 3) -> list[dict]:
    """Run a SPARQL query with backoff. WDQS throttles aggressively."""
    headers = {"Accept": "application/sparql-results+json", "User-Agent": USER_AGENT}

    for attempt in range(retries):
        response = requests.get(
            WIKIDATA_SPARQL, params={"query": sparql}, headers=headers, timeout=180
        )
        if response.status_code == 429:
            wait = int(response.headers.get("Retry-After", 30))
            log.warning("WDQS rate limit, sleeping %ss (attempt %d)", wait, attempt + 1)
            time.sleep(wait)
            continue
        response.raise_for_status()
        return response.json()["results"]["bindings"]

    raise RuntimeError("WDQS rate limit not cleared after retries")


def _citizenship_query(country_qid: str) -> str:
    """Pass 1: players holding this citizenship (P27)."""
    return f"""
    SELECT DISTINCT ?player ?playerLabel ?birthDate ?birthPlaceLabel
                    ?birthCountryCode ?nationalityCode ?sportCountryCode ?positionLabel
    WHERE {{
      ?player wdt:P106 wd:{FOOTBALLER_QID} ;
              wdt:P27 wd:{country_qid} .

      OPTIONAL {{ ?player wdt:P569 ?birthDate. }}
      OPTIONAL {{
        ?player wdt:P19 ?birthPlace .
        OPTIONAL {{ ?birthPlace wdt:P17/wdt:P298 ?birthCountryCode. }}
      }}
      OPTIONAL {{ ?player wdt:P27/wdt:P298 ?nationalityCode. }}
      OPTIONAL {{ ?player wdt:P1532/wdt:P298 ?sportCountryCode. }}
      OPTIONAL {{ ?player wdt:P413 ?position. }}

      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "fr,en". }}
    }}
    """


def _diaspora_query(country_qid: str, hub_qids: list[str]) -> str:
    """Pass 2: players born in a diaspora hub whose sporting country is the target.

    Catches documented internationals whose citizenship is missing from Wikidata,
    and surfaces diaspora players that Pass 1 would miss entirely.
    """
    hubs = " ".join(f"wd:{q}" for q in hub_qids)
    return f"""
    SELECT DISTINCT ?player ?playerLabel ?birthDate ?birthPlaceLabel
                    ?birthCountryCode ?nationalityCode ?sportCountryCode ?positionLabel
    WHERE {{
      VALUES ?hub {{ {hubs} }}

      ?player wdt:P106 wd:{FOOTBALLER_QID} ;
              wdt:P19 ?birthPlace .
      ?birthPlace wdt:P17 ?hub .

      {{ ?player wdt:P1532 wd:{country_qid}. }}
      UNION
      {{ ?player wdt:P27 wd:{country_qid}. }}

      OPTIONAL {{ ?player wdt:P569 ?birthDate. }}
      OPTIONAL {{ ?birthPlace wdt:P17/wdt:P298 ?birthCountryCode. }}
      OPTIONAL {{ ?player wdt:P27/wdt:P298 ?nationalityCode. }}
      OPTIONAL {{ ?player wdt:P1532/wdt:P298 ?sportCountryCode. }}
      OPTIONAL {{ ?player wdt:P413 ?position. }}

      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "fr,en". }}
    }}
    """


def _fold(rows: list[dict], into: dict[str, RawPlayer]) -> None:
    """Fold SPARQL rows into players, merging multivalued nationalities.

    SPARQL returns one row per value combination, so a dual national appears
    multiple times. We merge rather than overwrite.
    """
    for row in rows:
        qid = row["player"]["value"].rsplit("/", 1)[-1]

        player = into.get(qid)
        if player is None:
            player = RawPlayer(
                wikidata_qid=qid,
                full_name=row.get("playerLabel", {}).get("value", ""),
            )
            into[qid] = player

        if "birthDate" in row and not player.birth_date:
            player.birth_date = row["birthDate"]["value"][:10]
        if "birthPlaceLabel" in row and not player.birth_place:
            player.birth_place = row["birthPlaceLabel"]["value"]
        if "birthCountryCode" in row and not player.birth_country:
            player.birth_country = row["birthCountryCode"]["value"]
        if "sportCountryCode" in row and not player.sport_country:
            player.sport_country = row["sportCountryCode"]["value"]
        if "positionLabel" in row and not player.position:
            player.position = row["positionLabel"]["value"]

        if "nationalityCode" in row:
            code = row["nationalityCode"]["value"]
            if code not in player.nationalities:
                player.nationalities.append(code)


def extract_all(config_path: Path) -> list[RawPlayer]:
    """Run both passes for every configured country. Returns deduplicated players."""
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    hub_lookup = config.get("diaspora_hub_qids", {})

    players: dict[str, RawPlayer] = {}

    for country in config["countries"]:
        code, qid = country["code"], country["wikidata_qid"]

        log.info("[%s] pass 1 - citizenship", code)
        _fold(_query(_citizenship_query(qid)), players)

        hub_qids = [hub_lookup[h] for h in country.get("diaspora_hubs", []) if h in hub_lookup]
        if hub_qids:
            log.info("[%s] pass 2 - diaspora (%d hubs)", code, len(hub_qids))
            _fold(_query(_diaspora_query(qid, hub_qids)), players)

        time.sleep(2)  # be a good WDQS citizen

    log.info("extracted %d unique players", len(players))
    return list(players.values())
