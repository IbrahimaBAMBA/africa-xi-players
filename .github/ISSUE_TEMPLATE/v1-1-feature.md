---
name: "v1.1 Roadmap: Enrichissement FBref"
about: "Tracking pour scraper FBref (position, stats détaillées) — démarrage post-v1"
title: "[v1.1] Enrichissement FBref optionnel"
labels:
  - enhancement
  - v1.1
  - fbref-scrape
---

## Contexte

La v1.0 porte les données Wikidata seul. Couverture acceptable pour identité + nationalités, mais lacunaire sur :
- Position (40% manquants)
- Historique des clubs
- Stats (xG, minutes, etc.)

## Scope v1.1

1. **Scraper FBref léger** : ciblé sur les 7 pays + joueurs identifiés v1.0
   - Endpoint : `https://fbref.com/fr/comps/` (ligues africaines) ou international pour joueurs de diaspora
   - Respecte `robots.txt` et rate-limit (min 1s entre requêtes)
   - Extraction : position principale, clubs (3 derniers), minutes en carrière

2. **Pipeline optionnel** : `pipeline/enrich/fbref_scrape.py`
   - Input : `data/players.json` v1.0
   - Output : même fichier, avec champs complétés
   - Fallback gracieux si FBref inaccessible ou joueur absent

3. **Tests de scraping** : `tests/test_fbref_scrape.py`
   - Mock pour pas dépendre de FBref en CI/CD
   - Validation que les enrichissements respectent le schéma

## Considérations juridiques

- FBref (StatsBomb) : ToS ne mentionnent pas d'interdiction de scraping non-commercial
- Approche : scraping courtois (throttle, user-agent), pas de redistribution de `market_value`
- Alternative : publier juste le code + instructions, utilisateur run localement

## Acceptance criteria

- [ ] 80%+ de joueurs v1.0 enrichis avec position
- [ ] 60%+ avec historique clubs
- [ ] Tests passent
- [ ] Docs mises à jour (`CONTRIBUTING.md`, tuto scraping)
