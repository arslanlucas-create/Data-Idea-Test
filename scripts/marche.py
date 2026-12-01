"""Données du tableau de bord « Analyse du marché ».

Écrit dans le dossier donné (par défaut le dossier courant) quatre fichiers JSON {rows, meta} :
  valeurs.json   une ligne par instrument : dernier cours, variations (veille, 1 sem., 1 mois, 3 mois, depuis janvier, 1 an),
                 écart au plus haut sur un an et à la moyenne 200 jours, volatilité sur 3 mois
  cours_1a.json  une clôture par séance et par instrument sur un an
  cours_5a.json  une clôture par semaine et par instrument sur cinq ans
  titres.json    les derniers titres d'actualité de Yahoo Finance pour chaque action et pour le marché
"""
import json, math, os, statistics, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(__file__))
from yahoo import chart, _ctx
from univers import UNIVERS

def perf(c, n):
    return round((c[-1] / c[-1 - n] - 1) * 100, 2) if len(c) > n and c[-1 - n] else None

def metrics(rows):
    c = [r["close"] for r in rows]
    a = [r["adjclose"] for r in rows]
    year = rows[-1]["date"][:4]
    prev = [r["close"] for r in rows if r["date"][:4] < year]
    last252 = c[-252:]
    rets = [math.log(a[i] / a[i - 1]) for i in range(max(1, len(a) - 63), len(a)) if a[i - 1] and a[i]]
    mm200 = statistics.fmean(c[-200:]) if len(c) >= 200 else None
    return {
        "date": rows[-1]["date"], "cours": round(c[-1], 4 if c[-1] < 5 else 2),
        "perf_1j": perf(c, 1), "perf_1s": perf(c, 5), "perf_1m": perf(c, 21), "perf_3m": perf(c, 63),
        "perf_ytd": round((c[-1] / prev[-1] - 1) * 100, 2) if prev else None, "perf_1a": perf(c, 252),
        "ecart_haut52": round((c[-1] / max(last252) - 1) * 100, 2),
        "ecart_mm200": round((c[-1] / mm200 - 1) * 100, 2) if mm200 else None,
        "volatilite_3m": round(statistics.pstdev(rets) * math.sqrt(252) * 100, 1) if len(rets) > 10 else None,
    }

def news(query, n=4):
    url = "https://query1.finance.yahoo.com/v1/finance/search?" + urllib.parse.urlencode({"q": query, "quotesCount": 1, "newsCount": n})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, context=_ctx(), timeout=20) as r:
            items = json.load(r).get("news", [])
    except Exception:
        return []
    out = []
    for it in items:
        link = it.get("link", "")
        if not link.startswith("https://"):
            continue
        out.append({"date": datetime.fromtimestamp(it.get("providerPublishTime", 0), tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                    "titre": it.get("title", ""), "source": it.get("publisher", ""), "lien": link,
                    "tickers": ",".join(it.get("relatedTickers") or [])})
    return out

out = sys.argv[1] if len(sys.argv) > 1 else "."
valeurs, jour, semaine, titres, manquants = [], [], [], [], []
for sym, nom, typ, zone, sect in UNIVERS:
    try:
        rows, meta = chart(sym, "2y", "1d")
        if len(rows) < 30:
            raise ValueError("historique trop court")
        wk, _ = chart(sym, "5y", "1wk")
    except Exception as e:
        manquants.append(f"{nom} ({sym}) : {e}")
        continue
    valeurs.append({"symbole": sym, "nom": nom, "type": typ, "zone": zone, "secteur": sect,
                    "devise": meta.get("currency") or "", **metrics(rows)})
    jour += [{"date": r["date"], "symbole": sym, "cours": round(r["close"], 4)} for r in rows[-260:]]
    semaine += [{"date": r["date"], "symbole": sym, "cours": round(r["close"], 4)} for r in wk]
    if typ.startswith("Action"):
        for t in news(nom, 3):
            titres.append({"symbole": sym, **t})
    time.sleep(0.15)
for q in ["^GSPC", "^FCHI", "^STOXX50E", "^IXIC", "S&P 500", "stock market"]:
    for t in news(q, 6):
        titres.append({"symbole": "MARCHE", **t})
seen, uniq = set(), []
for t in titres:
    k = (t["symbole"], t["lien"])
    if k not in seen:
        seen.add(k); uniq.append(t)

d = os.path.dirname(__file__)
code = "\n\n".join(f"# --- {n} ---\n" + open(os.path.join(d, n), encoding="utf-8").read() for n in ["marche.py", "univers.py", "yahoo.py"])
common = [{"label": "Source", "value": "Yahoo Finance (API publique de graphiques et de recherche)"},
          {"label": "Généré le", "value": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")},
          {"label": "Instruments manquants", "value": "; ".join(manquants) or "aucun"},
          {"label": "marche.py", "value": code, "type": "code", "lang": "python"}]
defs = {"label": "Définitions", "value": "Variations sur 1, 5, 21, 63 et 252 séances ; « depuis janvier » à partir de la dernière clôture de l'année précédente ; écart au plus haut des 252 dernières clôtures ; volatilité annualisée des rendements quotidiens sur 63 séances, dividendes inclus. Pour les taux, la variation porte sur le niveau du taux."}
for name, rows, meta in [("valeurs.json", valeurs, [defs] + common), ("cours_1a.json", jour, common), ("cours_5a.json", semaine, common), ("titres.json", uniq, common)]:
    json.dump({"rows": rows, "meta": meta}, open(os.path.join(out, name), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(valeurs), "instruments ;", len(jour), "points 1 an ;", len(semaine), "points 5 ans ;", len(uniq), "titres ; manquants :", manquants)
