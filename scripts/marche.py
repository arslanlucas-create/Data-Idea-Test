"""Données du tableau de bord « Marché » : grands indices mondiaux et valeurs du CAC 40.

Écrit deux fichiers JSON {rows, meta} :
  indices.json   une ligne par séance et par indice sur 5 ans (clôture)
  valeurs.json   une ligne par valeur (CAC 40) et par indice : performances, moyenne 200 jours, volatilité
"""
import json, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
from yahoo import chart

INDICES = [
    ("^FCHI", "CAC 40", "France"), ("^STOXX50E", "Euro Stoxx 50", "Zone euro"), ("^STOXX", "Stoxx 600", "Europe"),
    ("^GDAXI", "DAX", "Allemagne"), ("^FTSE", "FTSE 100", "Royaume-Uni"), ("^GSPC", "S&P 500", "États-Unis"),
    ("^IXIC", "Nasdaq", "États-Unis"), ("^N225", "Nikkei 225", "Japon"),
]
CAC40 = [
    ("AC.PA", "Accor", "Consommation"), ("AI.PA", "Air Liquide", "Matériaux"), ("AIR.PA", "Airbus", "Industrie"),
    ("MT.AS", "ArcelorMittal", "Matériaux"), ("CS.PA", "AXA", "Finance"), ("BNP.PA", "BNP Paribas", "Finance"),
    ("EN.PA", "Bouygues", "Industrie"), ("BVI.PA", "Bureau Veritas", "Industrie"), ("CAP.PA", "Capgemini", "Technologie"),
    ("CA.PA", "Carrefour", "Consommation"), ("ACA.PA", "Crédit Agricole", "Finance"), ("BN.PA", "Danone", "Consommation"),
    ("DSY.PA", "Dassault Systèmes", "Technologie"), ("EDEN.PA", "Edenred", "Industrie"), ("ENGI.PA", "Engie", "Énergie & services publics"),
    ("EL.PA", "EssilorLuxottica", "Santé"), ("ERF.PA", "Eurofins Scientific", "Santé"), ("RMS.PA", "Hermès", "Luxe"),
    ("KER.PA", "Kering", "Luxe"), ("OR.PA", "L'Oréal", "Luxe"), ("LR.PA", "Legrand", "Industrie"), ("MC.PA", "LVMH", "Luxe"),
    ("ML.PA", "Michelin", "Consommation"), ("ORA.PA", "Orange", "Télécoms"), ("RI.PA", "Pernod Ricard", "Consommation"),
    ("PUB.PA", "Publicis", "Médias"), ("RNO.PA", "Renault", "Consommation"), ("SAF.PA", "Safran", "Industrie"),
    ("SGO.PA", "Saint-Gobain", "Industrie"), ("SAN.PA", "Sanofi", "Santé"), ("SU.PA", "Schneider Electric", "Industrie"),
    ("GLE.PA", "Société Générale", "Finance"), ("STLAP.PA", "Stellantis", "Consommation"), ("STMPA.PA", "STMicroelectronics", "Technologie"),
    ("TEP.PA", "Teleperformance", "Industrie"), ("HO.PA", "Thales", "Industrie"), ("TTE.PA", "TotalEnergies", "Énergie & services publics"),
    ("URW.PA", "Unibail-Rodamco-Westfield", "Immobilier"), ("VIE.PA", "Veolia", "Énergie & services publics"), ("DG.PA", "Vinci", "Industrie"),
]

def perf(c, n):
    return round((c[-1] / c[-1 - n] - 1) * 100, 2) if len(c) > n else None

def metrics(rows):
    c = [r["close"] for r in rows]
    a = [r["adjclose"] for r in rows]
    year = rows[-1]["date"][:4]
    prev = [r["close"] for r in rows if r["date"][:4] < year]
    last252 = c[-252:]
    rets = [math.log(a[i] / a[i - 1]) for i in range(max(1, len(a) - 63), len(a)) if a[i - 1]]
    mm200 = statistics.fmean(c[-200:]) if len(c) >= 200 else None
    return {
        "date": rows[-1]["date"], "cours": round(c[-1], 2),
        "perf_1s": perf(c, 5), "perf_1m": perf(c, 21), "perf_3m": perf(c, 63),
        "perf_ytd": round((c[-1] / prev[-1] - 1) * 100, 2) if prev else None, "perf_1a": perf(c, 252),
        "ecart_haut52": round((c[-1] / max(last252) - 1) * 100, 2),
        "mm200": round(mm200, 2) if mm200 else None,
        "ecart_mm200": round((c[-1] / mm200 - 1) * 100, 2) if mm200 else None,
        "volatilite_3m": round(statistics.pstdev(rets) * math.sqrt(252) * 100, 1) if len(rets) > 10 else None,
    }

def code_of(*names):
    d = os.path.dirname(__file__)
    return "\n\n".join(f"# --- {n} ---\n" + open(os.path.join(d, n), encoding="utf-8").read() for n in names)

out = sys.argv[1] if len(sys.argv) > 1 else "."
series, valeurs, manquants = [], [], []
for sym, nom, zone in INDICES:
    try:
        rows, _ = chart(sym, "5y", "1d")
    except Exception as e:
        manquants.append(f"{nom} ({sym}) : {e}"); continue
    series += [{"date": r["date"], "indice": nom, "cloture": round(r["close"], 2)} for r in rows]
    valeurs.append({"symbole": sym, "nom": nom, "type": "Indice", "secteur": zone, **metrics(rows)})
for sym, nom, sect in CAC40:
    try:
        rows, _ = chart(sym, "2y", "1d")
        if len(rows) < 30: raise ValueError("historique trop court")
    except Exception as e:
        manquants.append(f"{nom} ({sym}) : {e}"); continue
    valeurs.append({"symbole": sym, "nom": nom, "type": "Action CAC 40", "secteur": sect, **metrics(rows)})

code = code_of("marche.py", "yahoo.py")
common = [{"label": "Source", "value": "Yahoo Finance, clôtures quotidiennes"},
          {"label": "Valeurs manquantes", "value": "; ".join(manquants) or "aucune"},
          {"label": "marche.py", "value": code, "type": "code", "lang": "python"}]
json.dump({"rows": series, "meta": common}, open(os.path.join(out, "indices.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"rows": valeurs, "meta": [{"label": "Définitions", "value": "Performances sur 5, 21, 63 et 252 séances ; YTD depuis la dernière clôture de l'année précédente ; écart au plus haut des 252 dernières clôtures ; volatilité annualisée des rendements quotidiens sur 63 séances, dividendes inclus. Liste du CAC 40 de référence, composition à vérifier."}] + common},
          open(os.path.join(out, "valeurs.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(series), "points d'indices ;", len(valeurs), "lignes de valeurs ; manquants :", manquants)
