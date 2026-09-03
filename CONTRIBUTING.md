# Contributing

The automated pipeline handles the easy cases. The hard ones — who is genuinely eligible for
which federation — need human judgement. That is where contributions matter most.

## Correcting a player record

1. Find the player's Wikidata QID.
2. Add a row to [`data/curation/overrides.csv`](data/curation/overrides.csv).
3. Include a public `source_url`. Pull requests without evidence are closed.
4. Open a PR describing what is wrong and why your source is authoritative.

One row per corrected field. Lists are pipe-separated: `SEN|FRA`.

## Fixing it upstream instead

If the error is in Wikidata, **fix Wikidata**. It benefits every downstream consumer, and the
next pipeline run picks it up automatically. Use an override only when Wikidata is correct
but our derivation is wrong, or when the nuance cannot be expressed upstream.

## The bar for `switch_status = eligible`

Highest in the project. Claiming a player is available to an African federation when they are
not damages the dataset's credibility and can mislead real scouting decisions.

Required: an explicit, citable statement that the player has not played a senior competitive
match for another federation, or a federation/FIFA confirmation of eligibility. Absence of
evidence is `unknown`, never `eligible`.

## Data you must not contribute

Do not add data scraped from Transfermarkt, FBref, Sofascore, Opta or any source with
restrictive terms — even reformatted, even partially. `data/` is CC0 and must stay legally
clean end to end. CI enforces this; PRs introducing enriched columns fail automatically.

See [`docs/LICENSING.md`](docs/LICENSING.md).

## Code

- Python 3.11+, `ruff` for linting, `pytest` for tests.
- Schema changes require a matching update to `docs/SCHEMA.md` and a version bump.
- Pipeline changes need a test covering the new behaviour.
