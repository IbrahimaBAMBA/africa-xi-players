# africa-xi-players

**Dataset des joueurs de football africains et binationaux professionnels.**

Repo communautaire maintenu, source-agnostique, juridiquement sûr : données libres (CC0) + code MIT.

## 🎯 Mission

Creer une base de données référence, complète et à jour, des joueurs africains professionnels (les 7 pays AFRICA XI : CI, SN, MA, CM, DZ, ML, NG) et binationaux (diaspora incluant France, Espagne, Belgique, Italie, Allemagne, USA).

La donne : Wikidata + openfootball comme socle redistributable, FBref en enrichissement optionnel, Transfermarkt en usage interne AFRICA XI (jamais republié).

## 📊 Dataset

**Fichiers de sortie** (générés hebdomadairement) :
- `data/players.json` — Format détail (tous les champs)
- `data/players.csv` — Format tabulaire
- `data/players.parquet` — Format columnar (analytics)

**Schéma** : voir `docs/SCHEMA.md` (v1.0.0)

### Couverture

| Métrique | Statut v1.0 |
|----------|-------------|
| Joueurs extraits | À remplir après 1ère run |
| % avec position | À enrichir en v1.1 (FBref) |
| % avec historique clubs | À enrichir en v1.1 (FBref) |

Voir `data/coverage.md` pour détails par pays.

## 🏗️ Architecture

```
Extraction (Wikidata SPARQL)
         ↓
Transformation (classify binational_type, switch_status)
         ↓
Validation (schéma + contraintes)
         ↓
Export (JSON/CSV/Parquet)
```

### Exécution locale

```bash
# Installation
pip install -r requirements.txt

# Run complet (tous les pays)
python pipeline/run.py

# Run ciblé
python pipeline/run.py --country CI,SN,MA --output data/
```

## 🔐 Licence & légalité

**Données** : CC0 (domaine public)  
**Code** : MIT

Référence complète : voir `docs/LICENSING.md`.

**Sommaire** :
- Wikidata seule en v1 → CC0 redistributable
- FBref en v1.1 (optionnel, scraping courtois) → pas de problème légal pour usage non-commercial
- Transfermarkt **jamais** commité → usage interne AFRICA XI seulement

## 📋 Roadmap

- **v1.0** ✅ Extraction Wikidata + classification binationaux
- **v1.1** 🔄 Enrichissement FBref optionnel (position, stats)
- **v2** 📌 Crosswalk IDs (Wikidata ↔ Transfermarkt ↔ FBref) + intégration Transfermarkt backend
- **v2.1** 🎯 API REST pour AFRICA XI (consumption layer)

Voir issues labellisées `v1.1`, `v2` pour détails.

## 🤝 Contribution

Bienvenue ! Voir `CONTRIBUTING.md` pour :
- Signaler des joueurs manquants (`coverage` issues)
- Améliorer la classif binationaux (pull requests)
- Tester le scraper FBref
- Curating le crosswalk d'IDs

## 📞 Qui / Pourquoi

Créé pour nourrir [**AFRICA XI**](https://africaxi.app) — championnat fantasme des Africains. Usage : scouting, données publicitaires (futur), research.

---

**Last updated** : Générée automatiquement (workflow GitHub Actions hebdo)  
**Mainteneur** : [@IbrahimaBAMBA](https://github.com/IbrahimaBAMBA)
