"""Données du tableau de bord « Analyse du marché ».

Usage : python3 scripts/marche.py <dossier de sortie>

Écrit des fichiers JSON {rows, meta} :
  valeurs.json         une ligne par instrument : dernier cours, variations (veille, 1 sem., 1 mois, 3 mois,
                       depuis janvier, 1 an), écarts au plus haut d'un an et aux moyennes 50 et 200 jours,
                       volatilité sur 3 mois, données suspectes repérées
  indices.json         les 8 indices, une ligne par indice, clôtures quotidiennes sur environ 15 mois
  series_fr.json       actions françaises  } une ligne par instrument avec trois séries compactes :
  series_eu.json       actions européennes } quotidienne sur 2 ans (d0, dd, dc), hebdomadaire sur 5 ans
  series_us.json       actions américaines } (w0, wd, wc) et mensuelle depuis l'origine (m0, md, mc)
  series_autres.json   indices, ETF, matières premières, taux, devises, Asie
  titres.json          les derniers titres d'actualité de Yahoo Finance par action et pour le marché

Format compact d'une série : x0 = première date (AAAA-MM-JJ) ; xd = écart en jours avec la date précédente
pour chaque point suivant, un caractère par point dans l'alphabet 0-9a-zA-Z (au-delà de 61 jours : (n)) ;
xc = cours séparés par des virgules.
"""
import json, math, os, statistics, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
sys.path.insert(0, os.path.dirname(__file__))
from yahoo import chart, _ctx
from univers import UNIVERS

ALPHA = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def num(v):
    v = float(v)
    d = 4 if abs(v) < 5 else 2 if abs(v) < 1000 else 1
    s = f"{v:.{d}f}".rstrip("0").rstrip(".")
    return s or "0"

def encode(rows):
    if not rows:
        return "", "", ""
    ds = [date.fromisoformat(r["date"]) for r in rows]
    out = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        out.append(ALPHA[n] if 0 <= n < len(ALPHA) else f"({n})")
    return rows[0]["date"], "".join(out), ",".join(num(r["close"]) for r in rows)

def weekly(rows):
    last = {}
    for r in rows:
        y, w, _ = date.fromisoformat(r["date"]).isocalendar()
        last[(y, w)] = r
    return [last[k] for k in sorted(last)]

def perf(c, n):
    return round((c[-1] / c[-1 - n] - 1) * 100, 2) if len(c) > n and c[-1 - n] else None

def anomalies(rows):
    """Variations extrêmes sur un an, souvent dues à une erreur de données ou à une division d'actions."""
    out = []
    r = rows[-253:]
    i = 1
    while i < len(r):
        a = r[i]["close"] / r[i - 1]["close"] - 1 if r[i - 1]["close"] else 0
        nxt = r[i + 1]["close"] / r[i]["close"] - 1 if i + 1 < len(r) and r[i]["close"] else 0
        if abs(nxt) > 0.12 and abs(a) > 0.12 and a * nxt < 0:
            out.append(f"{r[i]['date']} : {a*100:+.1f} %, puis {nxt*100:+.1f} % à la séance suivante")
            i += 2
            continue
        if abs(a) > 0.25:
            out.append(f"{r[i]['date']} : {a*100:+.1f} %")
        i += 1
    return "; ".join(out[-4:])

def metrics(rows):
    c = [r["close"] for r in rows]
    a = [r["adjclose"] for r in rows]
    year = rows[-1]["date"][:4]
    prev = [r["close"] for r in rows if r["date"][:4] < year]
    last252 = c[-252:]
    rets = [math.log(a[i] / a[i - 1]) for i in range(max(1, len(a) - 63), len(a)) if a[i - 1] and a[i]]
    mm200 = statistics.fmean(c[-200:]) if len(c) >= 200 else None
    mm50 = statistics.fmean(c[-50:]) if len(c) >= 50 else None
    return {
        "date": rows[-1]["date"], "cours": float(num(c[-1])),
        "perf_1j": perf(c, 1), "perf_1s": perf(c, 5), "perf_1m": perf(c, 21), "perf_3m": perf(c, 63),
        "perf_ytd": round((c[-1] / prev[-1] - 1) * 100, 2) if prev else None, "perf_1a": perf(c, 252),
        "plus_haut_1a": float(num(max(last252))), "plus_bas_1a": float(num(min(last252))),
        "ecart_haut52": round((c[-1] / max(last252) - 1) * 100, 2),
        "ecart_mm50": round((c[-1] / mm50 - 1) * 100, 2) if mm50 else None,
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
        if link.startswith("https://"):
            out.append({"date": datetime.fromtimestamp(it.get("providerPublishTime", 0), tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                        "titre": it.get("title", ""), "titre_fr": "", "source": it.get("publisher", ""), "lien": link,
                        "tickers": ",".join(it.get("relatedTickers") or [])})
    return out

def fetch(u):
    sym, nom, typ, zone, sect, serie = u
    try:
        rows, meta = chart(sym, "5y", "1d")
        if len(rows) < 30:
            raise ValueError("historique trop court")
        try:
            mrows, _ = chart(sym, "max", "1mo")
        except Exception:
            mrows = []
    except Exception as e:
        return u, None, f"{nom} ({sym}) : {e}"
    t = news(nom, 3) if typ.startswith("Action") else []
    return u, (rows, meta, mrows, t), None

out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
valeurs, series, idx_rows, titres, manquants = [], {}, [], [], []
with ThreadPoolExecutor(max_workers=4) as pool:
    for u, res, err in pool.map(fetch, UNIVERS):
        if err:
            manquants.append(err)
            continue
        sym, nom, typ, zone, sect, serie = u
        rows, meta, mrows, t = res
        valeurs.append({"symbole": sym, "nom": nom, "type": typ, "zone": zone, "secteur": sect, "serie": serie,
                        "devise": meta.get("currency") or "", **metrics(rows),
                        "anomalies": anomalies(rows) if typ.startswith("Action") or typ == "ETF" else ""})
        d0, dd, dc = encode(rows[-505:])
        w0, wd, wc = encode(weekly(rows))
        m0, md, mc = encode(mrows)
        series.setdefault(serie, []).append({"symbole": sym, "d0": d0, "dd": dd, "dc": dc, "w0": w0, "wd": wd, "wc": wc, "m0": m0, "md": md, "mc": mc})
        if typ == "Indice":
            i0, idd, ic = encode(rows[-320:])
            idx_rows.append({"symbole": sym, "nom": nom, "d0": i0, "dd": idd, "dc": ic})
        titres += [{"symbole": sym, **x} for x in t]
for q in ["^GSPC", "^FCHI", "^STOXX50E", "^IXIC", "S&P 500", "stock market"]:
    titres += [{"symbole": "MARCHE", **x} for x in news(q, 6)]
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
defs = {"label": "Définitions", "value": "Variations sur 1, 5, 21, 63 et 252 séances ; « depuis janvier » à partir de la dernière clôture de l'année précédente ; écarts au plus haut des 252 dernières clôtures et aux moyennes des 50 et 200 dernières clôtures ; volatilité annualisée des rendements quotidiens sur 63 séances, dividendes inclus ; « anomalies » liste les variations quotidiennes de plus de 25 % ou les allers-retours de plus de 12 % sur un an, à vérifier."}
fmt = {"label": "Format des séries", "value": "x0 = première date ; xd = écart en jours avec le point précédent, un caractère par point (alphabet 0-9a-zA-Z, au-delà : (n)) ; xc = cours séparés par des virgules. d = quotidien sur 2 ans, w = hebdomadaire sur 5 ans, m = mensuel depuis l'origine."}
files = [("valeurs.json", valeurs, [defs] + common), ("indices.json", idx_rows, [fmt] + common), ("titres.json", uniq, common)]
files += [(f"{s}.json", series.get(s, []), [fmt] + common) for s in ["series_fr", "series_eu", "series_us", "series_autres"]]
for name, rows, meta in files:
    json.dump({"rows": rows, "meta": meta}, open(os.path.join(out_dir, name), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(valeurs), "instruments ;", {s: len(v) for s, v in series.items()}, ";", len(uniq), "titres")
print("manquants :", manquants)
print("anomalies :", [(v["nom"], v["anomalies"]) for v in valeurs if v["anomalies"]])
