"""Présélection chiffrée pour le Top 10 quotidien.

Usage : python3 scripts/preselection.py <dossier contenant valeurs.json>

Écrit preselection.json {rows, meta} : environ 20 actions à étudier en détail, avec leurs notes chiffrées.
  - note_tendance (0-10) : rang de la hausse sur 1 an (35 %), 3 mois (30 %), 1 mois (15 %) et de l'écart
    à la moyenne 200 jours (20 %), parmi toutes les actions suivies
  - note_risque (0-10, 10 = le moins risqué) : faible volatilité sur 3 mois (60 %), proximité du plus haut d'un an (40 %)
  - note_chiffree = 70 % tendance + 30 % risque
Liste « tendance » : 15 meilleures notes chiffrées au-dessus de leur moyenne 200 jours, 3 par secteur au plus.
Liste « rebond » : 5 actions à plus de 25 % sous leur plus haut d'un an, volatilité < 45 %, en hausse sur un mois.
Les actions dont les données sont suspectes sur les 30 derniers jours sont écartées.
"""
import json, os, sys
from datetime import date, timedelta

PEA = {"France", "Allemagne", "Pays-Bas", "Espagne", "Italie", "Belgique", "Finlande", "Danemark", "Norvège", "Luxembourg", "Irlande", "Portugal", "Autriche", "Suède"}

def pct_rank(values):
    s = sorted(v for v in values if v is not None)
    n = len(s)
    def f(v):
        if v is None or n < 2:
            return 0.5
        lo = sum(1 for x in s if x < v); eq = sum(1 for x in s if x == v)
        return (lo + (eq - 1) / 2) / (n - 1)
    return f

d = sys.argv[1] if len(sys.argv) > 1 else "."
V = json.load(open(os.path.join(d, "valeurs.json")))["rows"]
A = [v for v in V if str(v["type"]).startswith("Action") and v.get("perf_1a") is not None and v.get("volatilite_3m") is not None]
last = max(v["date"] for v in A)
recent = (date.fromisoformat(last) - timedelta(days=30)).isoformat()
r1a, r3m, r1m, rmm = (pct_rank([v.get(k) for v in A]) for k in ("perf_1a", "perf_3m", "perf_1m", "ecart_mm200"))
rvol, rhaut = pct_rank([v["volatilite_3m"] for v in A]), pct_rank([v.get("ecart_haut52") for v in A])
rows = []
for v in A:
    t = 10 * (0.35 * r1a(v["perf_1a"]) + 0.30 * r3m(v.get("perf_3m")) + 0.15 * r1m(v.get("perf_1m")) + 0.20 * rmm(v.get("ecart_mm200")))
    r = 10 * (0.6 * (1 - rvol(v["volatilite_3m"])) + 0.4 * rhaut(v.get("ecart_haut52")))
    suspect = any(part.split(" : ")[0] >= recent for part in (v.get("anomalies") or "").split("; ") if part)
    rows.append({**{k: v.get(k) for k in ("symbole", "nom", "type", "zone", "secteur", "devise", "cours", "date", "perf_1m", "perf_3m", "perf_1a",
                                         "ecart_haut52", "ecart_mm50", "ecart_mm200", "volatilite_3m")},
                 "pea": v["zone"] in PEA, "note_tendance": round(t, 1), "note_risque": round(r, 1), "note_chiffree": round(0.7 * t + 0.3 * r, 1), "suspect": suspect})
ok = [x for x in rows if not x["suspect"]]
tendance, par_secteur = [], {}
for x in sorted(ok, key=lambda x: -x["note_chiffree"]):
    if (x["ecart_mm200"] or 0) > 0 and par_secteur.get(x["secteur"], 0) < 3:
        tendance.append({**x, "liste": "tendance"}); par_secteur[x["secteur"]] = par_secteur.get(x["secteur"], 0) + 1
    if len(tendance) == 15:
        break
rebond = [{**x, "liste": "rebond"} for x in sorted((x for x in ok if (x["ecart_haut52"] or 0) < -25 and x["volatilite_3m"] < 45 and (x["perf_1m"] or 0) > 0),
                                                   key=lambda x: -(x["perf_1m"] or 0))[:5]]
out = tendance + rebond
json.dump({"rows": out, "meta": [{"label": "Méthode", "value": __doc__.strip()}, {"label": "Séance", "value": last}]},
          open(os.path.join(d, "preselection.json"), "w"), ensure_ascii=False, indent=0)
for x in out:
    print(f'{x["liste"]:9} {x["nom"][:24]:24} {x["zone"][:12]:12} {x["secteur"][:14]:14} PEA={int(x["pea"])} chiffrée={x["note_chiffree"]} t={x["note_tendance"]} r={x["note_risque"]} 1a={x["perf_1a"]} 3m={x["perf_3m"]} mm200={x["ecart_mm200"]}')
