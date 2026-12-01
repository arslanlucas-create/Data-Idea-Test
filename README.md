# Data-Idea-Test

Scripts de collecte des données boursières utilisées par deux tableaux de bord :

- **Schneider Electric : 10 000 €** — `scripts/schneider_history.py` télécharge l'historique quotidien du cours (SU.PA) depuis 2000.
- **Analyse du marché** — `scripts/marche.py` télécharge 8 grands indices (5 ans) et les 40 valeurs du CAC 40 (2 ans), puis calcule performances, écart à la moyenne 200 jours et volatilité.

Source : API publique de graphiques de Yahoo Finance (`scripts/yahoo.py`). Python 3 standard, aucune dépendance.

```sh
python3 scripts/schneider_history.py su_history.json
python3 scripts/marche.py .        # écrit indices.json et valeurs.json
```

Ces données ne constituent pas un conseil en investissement.
