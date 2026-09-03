# Data schema

Authoritative field reference for `data/players.csv` / `.parquet` / `.json`.

Schema version: **1.0.0**. Breaking changes bump the major version and are logged in
`docs/CHANGELOG.md`.

## Identity

| Field | Type | Null | Description |
|---|---|---|---|
| `player_id` | string | no | Stable internal ID, `axi_######`. Never reused. |
| `full_name` | string | no | Display name, Unicode preserved. |
| `normalised_name` | string | no | Lowercase, unaccented, punctuation-stripped. Used for matching. |
| `birth_date` | date | yes | ISO 8601. Null when unknown — never imputed. |
| `birth_country` | string | yes | ISO 3166-1 alpha-3. |
| `birth_place` | string | yes | Municipality label. |
| `position` | string | yes | `GK` \| `DF` \| `MF` \| `FW`. |

## Nationality and eligibility

| Field | Type | Null | Description |
|---|---|---|---|
| `nationalities` | list[string] | no | All held nationalities, alpha-3. Order not meaningful. |
| `senior_caps_country` | string | yes | Federation capped at senior level. Null = uncapped. |
| `senior_caps_count` | integer | yes | Senior appearances. |
| `youth_caps_countries` | list[string] | yes | Federations represented at youth level. |
| `eligibility_caf` | list[string] | yes | CAF federations the player may represent. Derived. |
| `binational_type` | enum | no | See below. |
| `switch_status` | enum | no | `eligible` \| `committed` \| `unknown`. |

### `binational_type`

- `born_africa` — born in a CAF country and represents it.
- `diaspora_chose_europe` — born outside Africa, African parentage, capped by a non-CAF senior side.
- `diaspora_chose_africa` — born outside Africa, African parentage, capped by a CAF senior side.
- `naturalised` — nationality acquired without birth or descent link.
- `undetermined` — insufficient evidence. Explicit, never silently defaulted.

### `switch_status`

Approximates FIFA Statutes Article 9 (federation change). A player is `eligible` when they
hold or may claim a CAF nationality **and** have not played a senior competitive match for
another federation.

> ⚠️ **This is a heuristic, not a legal determination.** Friendlies, age at first cap and
> residency rules all affect real eligibility and are not fully modelled. Treat `eligible`
> as *worth investigating*, never as *confirmed available*. Verify with the federation
> before acting.

## Provenance

| Field | Type | Description |
|---|---|---|
| `confidence` | float | 0.0–1.0. Source agreement and field completeness. |
| `source` | string | Provenance per derived field, `field:source` pairs. |
| `wikidata_qid` | string | Wikidata entity ID. Join key. |
| `manually_curated` | boolean | True when an override applies. |
| `last_updated` | timestamp | Last pipeline write, UTC. |

## Confidence scoring

| Range | Meaning |
|---|---|
| 0.9–1.0 | Birth, nationality and caps all present and consistent. |
| 0.7–0.9 | Core fields present, minor gaps. |
| 0.5–0.7 | Nationality known, birth or caps missing. |
| < 0.5 | Sparse. Flagged for curation. Excluded from default exports. |

A manual override sets `confidence` to 1.0 and `manually_curated` to true.

## Wikidata properties used

| Property | Meaning | Maps to |
|---|---|---|
| `P27` | country of citizenship (multivalued) | `nationalities` |
| `P19` | place of birth | `birth_place`, `birth_country` |
| `P569` | date of birth | `birth_date` |
| `P1532` | country for sport | `senior_caps_country` |
| `P54` | member of sports team | club history, youth caps |
| `P413` | position played | `position` |

`P1532` is the reason this project is built on Wikidata: it distinguishes *sporting
representation* from *citizenship*, which is precisely the distinction that makes
binational modelling possible. No other open source encodes it.
