# Licensing and legal position

## Summary

| Layer | Licence | Commercial use |
|---|---|---|
| Code | MIT | ✅ Yes |
| `data/` | CC0 1.0 | ✅ Yes |
| Enrichment output | Source terms | ⚠️ Depends — see below |

## Why the committed data is CC0-only

This repository exists to feed AFRICA XI, which intends to monetise through advertising.

**Advertising revenue is commercial use.** CC BY-NC-SA 4.0 prohibits use "primarily intended
for or directed toward commercial advantage or monetary compensation". A free, ad-supported
app falls inside that prohibition. The fact that end users pay nothing is irrelevant.

Transfermarkt-derived data — including `dcaribou/transfermarkt-datasets`, published under
CC BY-NC-SA 4.0 — therefore cannot be redistributed here, and cannot lawfully back a
monetised product. Two constraints compound:

1. **NC** blocks commercial use of any derivative.
2. **SA** forces every derivative under the same restrictive licence, propagating the block.

Beneath the dataset licence sit Transfermarkt's own terms of use, which restrict commercial
exploitation of their content. An upstream republisher cannot grant rights it does not hold.

## What this means in practice

`data/` derives exclusively from:

- **Wikidata** — CC0 1.0, explicit public-domain dedication, commercial use permitted.
- **openfootball** — Public Domain, no restriction.

So everything committed here is safe to ship in a monetised product. That is the point of
the design.

## The enrichment layer

`pipeline/enrich/` can attach FBref stats and Transfermarkt market values **locally**. It is:

- opt-in, disabled by default;
- written only to `data/_local/`, which is git-ignored;
- blocked in CI — a guard job fails the build if enriched columns reach a commit.

If you enable it, compliance is yours. For a monetised product, treat Transfermarkt
enrichment as unavailable.

## Attribution

CC0 requires no attribution. We provide it anyway:

> Contains data from Wikidata (CC0 1.0) and openfootball (Public Domain).

## Not legal advice

This document records the reasoning behind the architecture. It is not legal advice. If
AFRICA XI's monetisation model changes materially, revisit these constraints with a lawyer.
