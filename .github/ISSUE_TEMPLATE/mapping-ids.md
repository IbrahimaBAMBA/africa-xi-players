---
name: "v2 Roadmap: Crosswalk IDs"
about: "Mapping Wikidata ↔ Transfermarkt ↔ FBref ↔ FotMob"
title: "[v2] Crosswalk d'IDs maison"
labels:
  - enhancement
  - v2
  - data-integration
---

## Contexte

Différentes sources (Wikidata, Transfermarkt, FBref, FotMob) utilisent des IDs propriétaires. Pour aller au-delà de Wikidata, il faut mapper ces IDs.

## Scope v2

1. **Entrepôt de mapping** : `data/id_crosswalk.csv`
   - Colonnes : `wikidata_qid | transfermarkt_id | fbref_id | fotmob_id | name | last_updated`
   - Curé manuellement via GitHub Issues + contrib community
   - Versionné dans le repo (CSV ou Parquet)

2. **Heuristiques semi-auto** : `pipeline/match/fuzzy_match.py`
   - Matching fuzzy sur (nom + année naissance + club actuel)
   - Candidate scoring pour Transfermarkt/FBref
   - Output : suggestions manuelles à valider

3. **Integration Transfermarkt v2** :
   - **Politique stricte** : Transfermarkt data JAMAIS committée
   - Utilisation interne AFRICA XI via API/scraping backend
   - Repo contient juste le crosswalk (IDs), pas les valeurs

## Acceptance criteria

- [ ] Crosswalk pour 80%+ des joueurs majeurs (7 pays)
- [ ] Fuzzy matching F1-score > 0.85
- [ ] License guard reste stricte (Transfermarkt-free)
- [ ] Docs : usage sécurisé pour AFRICA XI
