# africa-xi-players

Open, redistributable dataset and pipeline of **African and dual-national professional footballers**.

Built to power [AFRICA XI](#) — *Le championnat des Africains* — and usable by anyone doing
scouting, analysis or data journalism on African football and its diaspora.

---

## Why this exists

There is no maintained, openly-licensed dataset that answers the question:

> *Which professional footballers are African, of African descent, or eligible to represent
> an African nation — and which of them have not yet committed to a federation?*

Global datasets carry a single "nationality" column. That column silently erases the most
interesting population in African football: players born in Europe to African parents, players
who switched federations, and players still eligible to switch. This repository models that
complexity explicitly.

## Scope (v1)

Seven federations, matching AFRICA XI's launch scope:

| Code | Country | Federation |
|------|---------------|------------|
| CIV  | Côte d'Ivoire | FIF |
| SEN  | Sénégal       | FSF |
| MAR  | Maroc         | FRMF |
| CMR  | Cameroun      | FECAFOOT |
| DZA  | Algérie       | FAF |
| MLI  | Mali          | FEMAFOOT |
| NGA  | Nigeria       | NFF |

Scope expands once per-country coverage and curation quality are validated.

## The four population categories

Every player carries a `binational_type` rather than a lossy boolean:

| `binational_type` | Definition | Example profile |
|---|---|---|
| `born_africa` | Born in a CAF country, represents it | Homegrown international |
| `diaspora_chose_europe` | Born outside Africa, African parentage, capped by a non-CAF senior side | Camavinga, Tchouaméni |
| `diaspora_chose_africa` | Born outside Africa, African parentage, capped by a CAF senior side | Ziyech, Hakimi |
| `naturalised` | Acquired nationality without descent or birth link | — |

### The field that matters most

`switch_status` flags players **still eligible to change federation** under FIFA Statutes
Article 9 — typically youth-capped in Europe, never capped at senior competitive level.
This is the scouting signal AFRICA XI is built on, and no public dataset exposes it today.

## Data model

See [`docs/SCHEMA.md`](docs/SCHEMA.md) for the authoritative field reference.

Core identity and eligibility fields:

```
player_id              stable internal ID (axi_######)
full_name              normalised display name
birth_date             ISO 8601
birth_country          ISO 3166-1 alpha-3
nationalities[]        all held nationalities (multivalued)
senior_caps_country    federation capped at senior level, if any
youth_caps_countries[] federations represented at youth level
eligibility_caf[]      CAF federations the player may represent
binational_type        see table above
switch_status          eligible | committed | unknown
confidence             0.0-1.0 derived from source agreement
source                 provenance for every derived field
```

## Sources and licensing

**This repository redistributes only public-domain and CC0 data.** That is a deliberate
legal decision, not an accident of convenience.

| Source | Licence | Role | Committed here? |
|---|---|---|---|
| [Wikidata](https://www.wikidata.org) | CC0 | Identity, nationality, birth, caps | ✅ Yes |
| [openfootball](https://github.com/openfootball) | Public Domain | Clubs, leagues, competitions | ✅ Yes |
| FBref (via worldfootballR) | Terms apply | Performance stats | ⚠️ Opt-in, not committed |
| Transfermarkt (via dcaribou) | CC BY-NC-SA 4.0 | Market value, transfers | ❌ Never committed |

### Read this before using the enrichment layer

Transfermarkt data is **non-commercial only**. If your project is monetised — advertising
included — you may not redistribute it, and running the enrichment step is your own
responsibility. The pipeline therefore treats it as strictly opt-in, writes it only to
git-ignored paths, and CI will fail if enriched columns ever appear in a commit.

Everything in `data/` is CC0 and safe for commercial use. See [`LICENSE`](LICENSE) and
[`docs/LICENSING.md`](docs/LICENSING.md).

## Roadmap

- **v1 — Option B.** Wikidata + openfootball only. Fully redistributable.
- **v2 — Option C.** Optional local enrichment (FBref, Transfermarkt), never committed.
- **v3.** Community curation at scale, per-country maintainers, published quality metrics.

## Contributing

Ambiguous cases are resolved by humans, in the open. Corrections go through
[`data/curation/overrides.csv`](data/curation/overrides.csv) and are reviewed by pull request.
Every override requires a source URL. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licence

Code: MIT. Data in `data/`: CC0 1.0 Universal.
