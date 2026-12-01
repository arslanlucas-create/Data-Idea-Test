# Banc de test local du tableau de bord « Analyse du marché »

Simule l'environnement du tableau de bord (API `dash`, couleurs) pour ouvrir la page hors de claude.ai, cliquer dans chaque onglet avec Playwright et faire des captures (ordinateur et téléphone).

1. Dans un dossier vide : `python3 <dépôt>/scripts/marche.py .` (valeurs, indices, series_*, titres).
2. Y copier `harness.html`, `run.cjs`, `dashboards/marche/index.html` renommé `page.html`, `d3.min.js` (d3 7.9.0), et `actualites.json`, `idees.json`, `point_du_jour.json` au format {rows, meta}.
3. `python3 -m http.server 8765 --bind 127.0.0.1 &` puis `mkdir -p captures && node run.cjs captures` : affiche les erreurs de la console, ou « aucune erreur ».
