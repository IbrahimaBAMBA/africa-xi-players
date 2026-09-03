# Couverture par pays (v1.0.0)

Ce fichier est mis à jour après chaque exécution du pipeline pour suivre la complétude des données.

## Métriques

| Pays | Joueurs | % Avec position | % Avec historique clubs | Notes |
|------|---------|-----------------|------------------------|---------|
| CI | — | — | — | À remplir après première extraction |
| SN | — | — | — | À remplir après première extraction |
| MA | — | — | — | À remplir après première extraction |
| CM | — | — | — | À remplir après première extraction |
| DZ | — | — | — | À remplir après première extraction |
| ML | — | — | — | À remplir après première extraction |
| NG | — | — | — | À remplir après première extraction |

## Définitions

- **% Avec position** : Ratio de joueurs avec champ `position` non-null
- **% Avec historique clubs** : Ratio de joueurs avec ≥1 club dans l'historique (via P54 Wikidata)
- **Binational_type** : Répartition des 4 catégories
- **Switch_status** : Nombre de joueurs `eligible` pour changement de fédération

## Lacunes connues

- Wikidata ne couvre pas 100% des joueurs professionnels africains (biais géographique vers les pays francophones/anglophones établis)
- Les joueurs de second/troisième échelon sont sous-représentés
- Les positions manquent pour ~40% des joueurs (données à enrichir en v1.1 via FBref)
- Le `switch_status` est une heuristique basée sur les caps seuls (ne prend pas en compte résidence, U21, filiation)

## Prochaines étapes

- v1.1 : Enrichissement FBref optionnel (position, stats)
- v2 : Intégration Transfermarkt pour market value (usage interne AFRICA XI, non redistribué)
