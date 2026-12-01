# Data-Idea-Test

Scripts de collecte des données boursières utilisées par deux tableaux de bord :

- **Schneider Electric : 10 000 €** — `scripts/schneider_history.py` télécharge l'historique quotidien du cours (SU.PA) depuis 2000.
- **Analyse du marché** — `scripts/marche.py` télécharge l'univers défini dans `scripts/univers.py` (270 instruments : indices, CAC 40, SBF 120, Europe, États-Unis, Asie, ETF, pétrole, or, taux, devises), calcule variations, écart à la moyenne 200 jours et volatilité, et récupère les derniers titres d'actualité. Une tâche programmée le relance chaque matin de semaine et met le tableau de bord à jour.

**Profils** : `scripts/profils.py` récupère chaque semaine la description de chaque entreprise (Wikipédia en français) et son chiffre d'affaires et ses résultats par année (Wikidata), en respectant les limites de débit de Wikimedia.

**Top 10 du jour** : `scripts/preselection.py` présélectionne chaque matin une vingtaine d'actions sur des critères chiffrés ; la tâche quotidienne les étudie (recherches web), les note sur six critères, puis `scripts/top10.py` calcule les notes pondérées, le classement et le suivi des performances.

Le code des pages publiées est sauvegardé dans `dashboards/` (la page vit dans le tableau de bord lui-même ; ces copies servent d'historique). `tests/banc/` contient un banc de test local.

Source : API publique de graphiques de Yahoo Finance (`scripts/yahoo.py`). Python 3 standard, aucune dépendance.

```sh
python3 scripts/schneider_history.py su_history.json
python3 scripts/marche.py .        # écrit valeurs.json, indices.json, series_{fr,eu,us,autres}.json, titres.json
```

Ces données ne constituent pas un conseil en investissement.
