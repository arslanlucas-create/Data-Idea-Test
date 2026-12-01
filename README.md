# Data-Idea-Test

Scripts de collecte des données boursières utilisées par deux tableaux de bord :

- **Schneider Electric : 10 000 €** — `scripts/schneider_history.py` télécharge l'historique quotidien du cours (SU.PA) depuis 2000.
- **Analyse du marché** — `scripts/marche.py` télécharge l'univers défini dans `scripts/univers.py` (indices, actions du CAC 40, d'Europe, des États-Unis et d'Asie, ETF, pétrole, or, taux, euro-dollar), calcule variations, écart à la moyenne 200 jours et volatilité, et récupère les derniers titres d'actualité. Une tâche programmée le relance chaque matin de semaine et met le tableau de bord à jour.

Source : API publique de graphiques de Yahoo Finance (`scripts/yahoo.py`). Python 3 standard, aucune dépendance.

```sh
python3 scripts/schneider_history.py su_history.json
python3 scripts/marche.py .        # écrit valeurs.json, cours_1a.json, cours_5a.json, titres.json
```

Ces données ne constituent pas un conseil en investissement.
