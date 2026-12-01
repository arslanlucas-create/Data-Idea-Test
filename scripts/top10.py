"""Assemble le Top 10 du jour à partir des notes attribuées après recherche.

Usage : python3 scripts/top10.py <dossier> <notes.json> [<top10_suivi actuel.json>]

<dossier> contient valeurs.json et preselection.json (scripts/preselection.py).
<notes.json> est une liste, une entrée par action présélectionnée :
  {"symbole", "note_croissance", "note_valorisation", "note_actualite", "note_strategie", "note_risque",
   "these", "catalyseurs", "risques", "sources": [{"titre", "url"}]}   (notes sur 10 ; risque : 10 = faible)
La note de tendance vient de la présélection. Note sur 100 = croissance 25 % + tendance 20 % + valorisation 15 %
+ actualité 15 % + risques 15 % + stratégie 10 %.
Écrit top10.json (les actions classées) et top10_suivi.json (l'historique, complété des 10 premières du jour).
"""
import json, os, sys

POIDS = {"croissance": .25, "tendance": .20, "valorisation": .15, "actualite": .15, "risque": .15, "strategie": .10}
d, notes_path = sys.argv[1], sys.argv[2]
suivi_path = sys.argv[3] if len(sys.argv) > 3 else None
pre = {r["symbole"]: r for r in json.load(open(os.path.join(d, "preselection.json")))["rows"]}
val = {r["symbole"]: r for r in json.load(open(os.path.join(d, "valeurs.json")))["rows"]}
notes = json.load(open(notes_path))
seance = max(r["date"] for r in pre.values())
rows = []
for n in notes:
    p = pre.get(n["symbole"])
    if not p:
        sys.exit(f"{n['symbole']} n'est pas dans la présélection")
    sc = {"tendance": p["note_tendance"], **{k: float(n["note_" + k]) for k in POIDS if k != "tendance"}}
    for k, v in sc.items():
        if not 0 <= v <= 10:
            sys.exit(f"note {k} hors de 0-10 pour {n['symbole']}")
    srcs = [s for s in n.get("sources", []) if str(s.get("url", "")).startswith("https://")]
    rows.append({"date": seance, "symbole": p["symbole"], "nom": p["nom"], "zone": p["zone"], "secteur": p["secteur"], "pea": p["pea"],
                 "liste": p["liste"], "note_totale": round(sum(POIDS[k] * v for k, v in sc.items()) * 10, 1), **{"note_" + k: v for k, v in sc.items()},
                 "these": n["these"], "catalyseurs": n["catalyseurs"], "risques": n["risques"],
                 "sources": " | ".join(f"{s['titre']} — {s['url']}" for s in srcs), "cours": p["cours"], "devise": p["devise"]})
missing = set(pre) - {r["symbole"] for r in rows}
if missing:
    print("Attention, actions présélectionnées sans notes :", ", ".join(sorted(missing)))
rows.sort(key=lambda r: -r["note_totale"])
for i, r in enumerate(rows, 1):
    r["rang"] = i
meta = [{"label": "Méthode", "value": "Présélection chiffrée (scripts/preselection.py), puis analyse à partir de recherches web. Note sur 100 = croissance et résultats 25 % + tendance du cours 20 % (calculée) + valorisation 15 % + actualité et catalyseurs 15 % + risques, dont politiques et réglementaires, 15 % (10 = risque faible) + stratégie et qualité 10 %. Les notes autres que la tendance sont des appréciations de Claude, pas des données."},
        {"label": "Rédaction", "value": f"Classement établi par Claude après la séance du {seance}. Pas un conseil en investissement personnalisé."}]
json.dump({"rows": rows, "meta": meta}, open(os.path.join(d, "top10.json"), "w"), ensure_ascii=False, separators=(",", ":"))
old = json.load(open(suivi_path))["rows"] if suivi_path and os.path.exists(suivi_path) else []
ref = val.get("CW8.PA", {}).get("cours")
new = [{"date": seance, "rang": r["rang"], "symbole": r["symbole"], "nom": r["nom"], "cours": r["cours"], "devise": r["devise"], "ref_symbole": "CW8.PA", "ref_cours": ref} for r in rows[:10]]
suivi = [r for r in old if r["date"] != seance] + new
json.dump({"rows": suivi, "meta": [{"label": "Contenu", "value": "Chaque ligne est une action du Top 10 au jour de sa sélection, avec son cours de clôture et celui de l'ETF Amundi MSCI World (CW8.PA) ce jour-là."}]},
          open(os.path.join(d, "top10_suivi.json"), "w"), ensure_ascii=False, separators=(",", ":"))
for r in rows[:10]:
    print(r["rang"], r["nom"], r["note_totale"], "PEA" if r["pea"] else "")
print(len(suivi), "lignes de suivi")
