"""Profils des valeurs suivies : à quoi sert l'entreprise, faits clés, chiffre d'affaires et résultats par année.

Usage : python3 scripts/profils.py <dossier de sortie>

Sources : Wikipédia en français (résumé de l'article, licence CC BY-SA) et Wikidata (données chiffrées, CC0).
Écrit deux fichiers JSON {rows, meta} :
  profils.json    une ligne par instrument : description, lien Wikipédia, création, siège, activité, effectifs, site
  finances.json   une ligne par entreprise et par année : chiffre d'affaires, résultat opérationnel, résultat net, devise
Les indices, ETF, matières premières et devises reçoivent une description rédigée à la main (PROFILS_FIXES).
Les données de Wikidata sont saisies par des contributeurs : elles peuvent avoir un ou deux ans de retard.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(__file__))
from yahoo import _ctx
from univers import UNIVERS

UA = "DataIdeaTest-dashboard/1.0 (https://github.com/arslanlucas-create/Data-Idea-Test)"
DEVISES = {"Q4916": "EUR", "Q4917": "USD", "Q25224": "GBP", "Q25344": "CHF", "Q25417": "DKK", "Q8146": "JPY", "Q31015": "HKD",
           "Q202040": "KRW", "Q80524": "INR", "Q132643": "NOK", "Q39099": "CNY", "Q1104069": "CAD", "Q122922": "SEK"}
# Titres Wikipédia à utiliser quand le nom seul est ambigu.
TITRES = {"Orange": "Orange (entreprise)", "Engie": "Engie", "Thales": "Thales (entreprise)", "Vinci": "Vinci (entreprise)", "Danone": "Danone",
          "Accor": "Accor", "Carrefour": "Carrefour (entreprise)", "Michelin": "Michelin", "Renault": "Renault (entreprise)", "Safran": "Safran (entreprise)",
          "Bouygues": "Bouygues", "Capgemini": "Capgemini", "Sanofi": "Sanofi", "Kering": "Kering", "Hermès": "Hermès International", "Euronext": "Euronext",
          "Eiffage": "Eiffage", "Veolia": "Veolia", "Legrand": "Legrand (entreprise)", "Publicis": "Publicis", "Airbus": "Airbus (entreprise)",
          "Alstom": "Alstom", "Arkema": "Arkema", "Amundi": "Amundi", "Ayvens": "Ayvens", "Société BIC": "Société Bic", "Bolloré": "Groupe Bolloré",
          "Coface": "Coface", "Covivio": "Covivio", "Elis": "Elis (entreprise)", "Eramet": "Eramet", "Valeo": "Valeo", "Getlink": "Getlink",
          "Gecina": "Gecina", "GTT": "Gaztransport et Technigaz", "Icade": "Icade", "Ipsen": "Ipsen", "Ipsos": "Ipsos", "Klépierre": "Klépierre",
          "Nexans": "Nexans", "Imerys": "Imerys", "Pluxee": "Pluxee", "Rexel": "Rexel", "Rubis": "Rubis (entreprise)", "SCOR": "SCOR",
          "SES": "SES (entreprise)", "SEB": "Groupe SEB", "Soitec": "Soitec", "SPIE": "SPIE (entreprise)", "Sodexo": "Sodexo", "TF1": "TF1 (entreprise)",
          "Trigano": "Trigano", "Ubisoft": "Ubisoft", "Vivendi": "Vivendi", "Vallourec": "Vallourec", "Verallia": "Verallia", "Worldline": "Worldline",
          "Abivax": "Abivax", "Viridien": "Viridien", "M6 Métropole Télévision": "Groupe M6", "Edenred": "Edenred", "Teleperformance": "Teleperformance",
          "Siemens": "Siemens", "Allianz": "Allianz", "BMW": "BMW", "Volkswagen": "Volkswagen", "BASF": "BASF", "Bayer": "Bayer (entreprise)",
          "Infineon": "Infineon Technologies", "Munich Re": "Munich Re", "Rheinmetall": "Rheinmetall", "Adidas": "Adidas", "E.ON": "E.ON", "RWE": "RWE",
          "DHL Group": "Deutsche Post", "Merck KGaA": "Merck KGaA", "Nestlé": "Nestlé", "Roche": "Hoffmann-La Roche", "Novartis": "Novartis", "UBS": "UBS",
          "ABB": "ABB (entreprise)", "Richemont": "Compagnie financière Richemont", "DSV": "DSV (entreprise)", "Shell": "Shell (entreprise)",
          "HSBC": "HSBC", "Unilever": "Unilever", "BP": "BP", "GSK": "GSK", "Diageo": "Diageo", "Rio Tinto": "Rio Tinto", "Barclays": "Barclays",
          "London Stock Exchange": "London Stock Exchange Group", "BAE Systems": "BAE Systems", "Vodafone": "Vodafone", "National Grid": "National Grid",
          "Inditex": "Inditex", "Banco Santander": "Banco Santander", "BBVA": "Banco Bilbao Vizcaya Argentaria", "Iberdrola": "Iberdrola",
          "Telefónica": "Telefónica", "Intesa Sanpaolo": "Intesa Sanpaolo", "UniCredit": "UniCredit", "Enel": "Enel", "Eni": "Eni", "Ferrari": "Ferrari (entreprise)",
          "ING": "ING Group", "Adyen": "Adyen", "Prosus": "Prosus", "Ahold Delhaize": "Ahold Delhaize", "Heineken": "Heineken (entreprise)", "Philips": "Philips",
          "AB InBev": "AB InBev", "Nokia": "Nokia", "Equinor": "Equinor", "Apple": "Apple", "Microsoft": "Microsoft", "Nvidia": "Nvidia", "Amazon": "Amazon",
          "Alphabet (Google)": "Alphabet (entreprise)", "Meta (Facebook)": "Meta Platforms", "Tesla": "Tesla (automobile)", "Broadcom": "Broadcom",
          "Visa": "Visa (entreprise)", "Mastercard": "Mastercard", "Eli Lilly": "Eli Lilly and Company", "UnitedHealth": "UnitedHealth Group",
          "ExxonMobil": "ExxonMobil", "Walmart": "Walmart", "Procter & Gamble": "Procter & Gamble", "Coca-Cola": "The Coca-Cola Company",
          "PepsiCo": "PepsiCo", "Costco": "Costco", "Home Depot": "The Home Depot", "Lowe's": "Lowe's", "Target": "Target Corporation",
          "Netflix": "Netflix", "Disney": "The Walt Disney Company", "Comcast": "Comcast", "Spotify": "Spotify", "AMD": "Advanced Micro Devices",
          "Intel": "Intel", "Qualcomm": "Qualcomm", "Texas Instruments": "Texas Instruments", "Applied Materials": "Applied Materials", "Micron": "Micron Technology",
          "Marvell": "Marvell Technology", "Arm Holdings": "Arm (entreprise)", "TSMC": "Taiwan Semiconductor Manufacturing Company", "Oracle": "Oracle (entreprise)",
          "Salesforce": "Salesforce", "Adobe": "Adobe", "Cisco": "Cisco", "IBM": "IBM", "Intuit": "Intuit", "Palo Alto Networks": "Palo Alto Networks",
          "Palantir": "Palantir Technologies", "Shopify": "Shopify", "Uber": "Uber", "Airbnb": "Airbnb", "Booking Holdings": "Booking Holdings",
          "McDonald's": "McDonald's", "Starbucks": "Starbucks", "Nike": "Nike (entreprise)", "Boeing": "Boeing", "Caterpillar": "Caterpillar",
          "Deere": "John Deere", "Honeywell": "Honeywell", "GE Aerospace": "GE Aerospace", "RTX": "RTX Corporation", "Lockheed Martin": "Lockheed Martin",
          "Union Pacific": "Union Pacific Railroad", "Goldman Sachs": "Goldman Sachs", "Morgan Stanley": "Morgan Stanley", "Bank of America": "Bank of America",
          "Wells Fargo": "Wells Fargo", "Citigroup": "Citigroup", "American Express": "American Express", "BlackRock": "BlackRock", "PayPal": "PayPal",
          "Coinbase": "Coinbase", "Pfizer": "Pfizer", "Merck & Co": "Merck & Co.", "AbbVie": "AbbVie", "Amgen": "Amgen", "Gilead": "Gilead Sciences",
          "Thermo Fisher": "Thermo Fisher Scientific", "Abbott": "Abbott Laboratories", "Intuitive Surgical": "Intuitive Surgical", "Vertex": "Vertex Pharmaceuticals",
          "Chevron": "Chevron Corporation", "NextEra Energy": "NextEra Energy", "AT&T": "AT&T", "Verizon": "Verizon Communications",
          "Berkshire Hathaway": "Berkshire Hathaway", "JPMorgan Chase": "JPMorgan Chase", "Johnson & Johnson": "Johnson & Johnson",
          "Toyota": "Toyota", "Sony": "Sony", "SoftBank Group": "SoftBank Group", "Mitsubishi UFJ": "Mitsubishi UFJ Financial Group", "Alibaba": "Alibaba Group",
          "Tencent": "Tencent", "Samsung Electronics": "Samsung Electronics", "Infosys": "Infosys", "Novo Nordisk": "Novo Nordisk",
          "Air Liquide": "Air liquide", "ArcelorMittal": "ArcelorMittal", "AXA": "Axa", "BNP Paribas": "BNP Paribas", "Bureau Veritas": "Bureau Veritas",
          "Crédit Agricole": "Crédit agricole SA", "Dassault Systèmes": "Dassault Systèmes", "EssilorLuxottica": "EssilorLuxottica",
          "Eurofins Scientific": "Eurofins Scientific", "L'Oréal": "L'Oréal", "LVMH": "LVMH", "Pernod Ricard": "Pernod Ricard", "Saint-Gobain": "Saint-Gobain",
          "Schneider Electric": "Schneider Electric", "Société Générale": "Société générale", "Stellantis": "Stellantis", "STMicroelectronics": "STMicroelectronics",
          "TotalEnergies": "TotalEnergies", "Unibail-Rodamco-Westfield": "Unibail-Rodamco-Westfield", "Aéroports de Paris": "Groupe ADP",
          "Air France-KLM": "Air France-KLM", "Dassault Aviation": "Dassault Aviation", "bioMérieux": "BioMérieux", "Sartorius Stedim Biotech": "Sartorius Stedim Biotech",
          "OVHcloud": "OVHcloud", "Rémy Cointreau": "Rémy Cointreau", "Technip Energies": "Technip Energies", "Exail Technologies": "Exail Technologies",
          "SAP": "SAP", "ASML": "ASML", "Deutsche Telekom": "Deutsche Telekom", "Mercedes-Benz": "Mercedes-Benz Group", "Deutsche Börse": "Deutsche Börse",
          "Deutsche Bank": "Deutsche Bank", "Zurich Insurance": "Zurich Insurance Group", "AstraZeneca": "AstraZeneca", "Rolls-Royce": "Rolls-Royce Holdings",
          "British American Tobacco": "British American Tobacco"}

PROFILS_FIXES = {
 "^FCHI": "Indice des 40 plus grandes entreprises cotées à la Bourse de Paris, pondérées par leur capitalisation flottante. C'est le baromètre de la Bourse française ; plus de la moitié du chiffre d'affaires de ses membres est réalisée hors de France.",
 "^STOXX50E": "Indice des 50 plus grandes entreprises de la zone euro (France, Allemagne, Pays-Bas, Espagne, Italie…). Il reflète les grandes valeurs européennes cotées en euros.",
 "^STOXX": "Indice de 600 entreprises européennes de toutes tailles, de 17 pays dont le Royaume-Uni et la Suisse. C'est la mesure la plus large du marché actions européen.",
 "^GDAXI": "Indice des 40 plus grandes entreprises allemandes cotées à Francfort. Contrairement au CAC 40, il intègre les dividendes réinvestis (indice de rendement).",
 "^FTSE": "Indice des 100 plus grandes capitalisations de la Bourse de Londres, riche en pétrolières, minières, banques et pharmacie.",
 "^GSPC": "Indice des 500 plus grandes entreprises américaines. C'est la référence mondiale des marchés actions ; la technologie y pèse environ un tiers.",
 "^IXIC": "Indice de toutes les actions cotées sur le Nasdaq, la Bourse américaine des valeurs technologiques et de croissance (Apple, Microsoft, Nvidia…).",
 "^N225": "Indice des 225 grandes entreprises de la Bourse de Tokyo, calculé à partir des prix et non des capitalisations.",
 "EURUSD=X": "Nombre de dollars américains pour un euro. Il monte quand l'euro se renforce ; il dépend surtout de l'écart de taux d'intérêt entre la BCE et la Fed.",
 "BZ=F": "Prix du baril de pétrole Brent de la mer du Nord, en dollars, référence pour l'Europe. Il influence l'inflation, les compagnies pétrolières et les transports.",
 "GC=F": "Prix de l'once d'or (31,1 grammes) en dollars. Valeur refuge, il monte souvent en période de crise et baisse quand les taux réels montent.",
 "^TNX": "Rendement de l'emprunt d'État américain à 10 ans, en pourcentage. C'est le taux de référence mondial : sa hausse pèse sur les actions de croissance.",
 "^VIX": "Indice de la peur : il mesure la volatilité attendue du S&P 500 sur 30 jours. Au-dessus de 20, les investisseurs sont nerveux ; au-dessus de 30, c'est la panique.",
 "CW8.PA": "ETF d'Amundi qui réplique l'indice MSCI World : environ 1 400 grandes entreprises de 23 pays développés, dont environ 70 % d'américaines. Éligible au PEA grâce à un mécanisme de réplication synthétique.",
 "ESE.PA": "ETF de BNP Paribas Asset Management qui réplique l'indice S&P 500 des 500 plus grandes entreprises américaines. Éligible au PEA.",
 "PUST.PA": "ETF d'Amundi qui réplique l'indice Nasdaq-100 des 100 plus grandes valeurs non financières du Nasdaq, très concentré sur la technologie. Éligible au PEA.",
 "CAC.PA": "ETF d'Amundi qui réplique l'indice CAC 40. Éligible au PEA.",
 "MEUD.PA": "ETF d'Amundi qui réplique l'indice Stoxx Europe 600 des 600 entreprises européennes. Éligible au PEA.",
 "PAEEM.PA": "ETF d'Amundi qui réplique un indice des actions des pays émergents (Chine, Inde, Taïwan, Corée, Brésil…). Éligible au PEA.",
}

def get(url, tries=6):
    """GET JSON poli : une requête par seconde au plus, et respect de Retry-After en cas de 429."""
    for i in range(tries):
        time.sleep(1.0)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, context=_ctx(), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            wait = int(e.headers.get("Retry-After") or 0) if e.code == 429 else 0
            print(f"  HTTP {e.code}, nouvelle tentative dans {min(max(wait, 2 ** i), 90)} s", file=sys.stderr, flush=True)
            time.sleep(min(max(wait, 2 ** i), 90))
        except Exception:
            time.sleep(2 ** i)
    return None

def extracts(titles):
    """Résumés (introductions) et identifiants Wikidata de plusieurs articles par requête."""
    out = {}
    for i in range(0, len(titles), 20):
        print(f"Wikipédia : articles {i + 1} à {min(i + 20, len(titles))} sur {len(titles)}", file=sys.stderr, flush=True)
        chunk = titles[i:i + 20]
        d = get("https://fr.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "prop": "extracts|pageprops|info", "exintro": 1, "explaintext": 1,
                "exlimit": 20, "ppprop": "wikibase_item|disambiguation", "inprop": "url", "redirects": 1, "titles": "|".join(chunk), "format": "json"}))
        q = (d or {}).get("query", {})
        alias = {}
        for k in ("normalized", "redirects"):
            for x in q.get(k, []):
                alias[x["from"]] = x["to"]
        pages = {p.get("title"): p for p in q.get("pages", {}).values()}
        for t in chunk:
            u = t
            while u in alias:
                u = alias[u]
            pg = pages.get(u)
            if pg and "missing" not in pg and "disambiguation" not in pg.get("pageprops", {}) and pg.get("pageprops", {}).get("wikibase_item"):
                out[t] = {"title": pg["title"], "extract": pg.get("extract", ""), "wikibase_item": pg["pageprops"]["wikibase_item"],
                          "content_urls": {"desktop": {"page": pg.get("fullurl", "")}}}
    return out

def summary(title, lang="fr"):
    return get(f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"), safe=""))

def search(q):
    d = get("https://fr.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": q, "srlimit": 5, "format": "json"}))
    return [x["title"] for x in (d or {}).get("query", {}).get("search", [])]

def entities(ids, props="claims|sitelinks|descriptions|labels"):
    out = {}
    for i in range(0, len(ids), 40):
        print(f"Wikidata : éléments {i + 1} à {min(i + 40, len(ids))} sur {len(ids)}", file=sys.stderr, flush=True)
        d = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(ids[i:i + 40]), "props": props,
                                                                                  "languages": "fr|en", "sitefilter": "frwiki|enwiki", "format": "json"}))
        out.update((d or {}).get("entities", {}))
    return out

def is_company(e):
    c = (e or {}).get("claims", {})
    return any(p in c for p in ("P414", "P2139", "P1128", "P452", "P3362"))

def trim(text, n=650):
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= n:
        return text
    cut = text[:n]
    return cut[:cut.rfind(". ") + 1] if ". " in cut else cut.rsplit(" ", 1)[0] + "…"

def val(snak):
    return ((snak or {}).get("datavalue") or {}).get("value")

def year_of(st):
    for k in ("P585", "P580", "P582"):
        for q in st.get("qualifiers", {}).get(k, []):
            t = (val(q) or {}).get("time", "")
            if t[1:5].isdigit():
                return int(t[1:5])
    return None

def best(claims, p):
    l = [s for s in claims.get(p, []) if s.get("rank") != "deprecated" and val(s.get("mainsnak"))]
    pref = [s for s in l if s.get("rank") == "preferred"]
    return (pref or l[-1:]) if l else []

out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
actions = [u for u in UNIVERS if u[2].startswith("Action")]
found = {}
titles = {sym: TITRES.get(nom, nom) for sym, nom, *_ in actions}
X = extracts(sorted(set(titles.values())))
for sym, t in titles.items():
    found[sym] = [X[t]] if t in X else []
qids = sorted({c["wikibase_item"] for l in found.values() for c in l})
E = entities(qids)
retry = [(sym, nom) for sym, nom, *_ in actions if not any(is_company(E.get(c["wikibase_item"])) for c in found[sym])]
alt = {}
for sym, nom in retry:
    alt[sym] = search(f"{nom} entreprise")[:3]
X2 = extracts(sorted({t for l in alt.values() for t in l}))
for sym, l in alt.items():
    found[sym] = [X2[t] for t in l if t in X2]
E.update(entities(sorted({c["wikibase_item"] for l in found.values() for c in l} - set(E))))
profils, finances, manquants, refs = [], [], [], set()
chosen = {}
for sym, nom, typ, zone, sect, serie in actions:
    c = next((x for x in found.get(sym, []) if is_company(E.get(x["wikibase_item"]))), None)
    if not c:
        manquants.append(nom)
        continue
    chosen[sym] = c
    cl = E[c["wikibase_item"]]["claims"]
    for p in ("P159", "P452"):
        for s in [x for x in cl.get(p, []) if x.get("rank") != "deprecated"][:2]:
            v = val(s["mainsnak"])
            if isinstance(v, dict) and v.get("id"):
                refs.add(v["id"])
L = entities(sorted(refs), props="labels")
lab = lambda q: (L.get(q, {}).get("labels", {}).get("fr") or L.get(q, {}).get("labels", {}).get("en") or {}).get("value", "")
for sym, nom, typ, zone, sect, serie in UNIVERS:
    if sym in PROFILS_FIXES:
        profils.append({"symbole": sym, "description": PROFILS_FIXES[sym], "source": "Rédaction", "wikipedia": "", "creation": "", "siege": "", "activite": "", "effectifs": None, "effectifs_annee": None, "site": ""})
        continue
    c = chosen.get(sym)
    if not c:
        continue
    q = c["wikibase_item"]; e = E[q]; cl = e["claims"]
    one = lambda p: (best(cl, p) or [None])[0]
    def label_of(p):
        s = one(p); v = val(s["mainsnak"]) if s else None
        return lab(v["id"]) if isinstance(v, dict) and v.get("id") else ""
    inc = val(one("P571")["mainsnak"]) if one("P571") else None
    emp = one("P1128"); empv = val(emp["mainsnak"]) if emp else None
    site = val(one("P856")["mainsnak"]) if one("P856") else ""
    act = ", ".join(x for x in (lab(val(s["mainsnak"])["id"]) for s in cl.get("P452", [])[:2] if isinstance(val(s["mainsnak"]), dict)) if x)
    wiki = (c.get("content_urls", {}).get("desktop", {}) or {}).get("page", "")
    profils.append({"symbole": sym, "description": trim(c.get("extract")), "source": "Wikipédia", "wikipedia": wiki if wiki.startswith("https://") else "",
                    "wikidata": q, "creation": (inc or {}).get("time", "")[1:5] if isinstance(inc, dict) else "", "siege": ", ".join(dict.fromkeys(x for x in (lab(val(s["mainsnak"])["id"]) for s in cl.get("P159", [])[:2] if s.get("rank") != "deprecated" and isinstance(val(s["mainsnak"]), dict)) if x)),
                    "activite": act,
                    "effectifs": round(float(empv["amount"])) if isinstance(empv, dict) and empv.get("amount") else None,
                    "effectifs_annee": year_of(emp) if emp else None, "site": site if isinstance(site, str) and site.startswith("https://") else ""})
    years = {}
    for p, field in (("P2139", "chiffre_affaires"), ("P3362", "resultat_operationnel"), ("P2295", "resultat_net")):
        for s in cl.get(p, []):
            if s.get("rank") == "deprecated":
                continue
            v, y = val(s["mainsnak"]), year_of(s)
            if not isinstance(v, dict) or not y or y < 2010:
                continue
            dev = DEVISES.get(str(v.get("unit", "")).rsplit("/", 1)[-1])
            if not dev:
                continue
            row = years.setdefault((y, dev), {"symbole": sym, "annee": y, "devise": dev})
            if field not in row or s.get("rank") == "preferred":
                row[field] = round(float(v["amount"]) / 1e6, 1)
    if years:
        main = max({d for _, d in years}, key=lambda d: sum(1 for (_, x) in years if x == d))
        for (y, d), row in sorted(years.items()):
            if d == main and "chiffre_affaires" in row:
                finances.append({"symbole": sym, "annee": y, "devise": d, "chiffre_affaires": row.get("chiffre_affaires"),
                                 "resultat_operationnel": row.get("resultat_operationnel"), "resultat_net": row.get("resultat_net")})
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
d = os.path.dirname(__file__)
code = "\n\n".join(f"# --- {n} ---\n" + open(os.path.join(d, n), encoding="utf-8").read() for n in ["profils.py"])
meta = [{"label": "Sources", "value": "Résumés des articles de Wikipédia en français (CC BY-SA 4.0) et données de Wikidata (CC0). Indices, ETF, matières premières et devises : descriptions rédigées par Claude."},
        {"label": "Généré le", "value": now}, {"label": "Entreprises sans profil trouvé", "value": ", ".join(manquants) or "aucune"},
        {"label": "profils.py", "value": code, "type": "code", "lang": "python"}]
json.dump({"rows": profils, "meta": meta}, open(os.path.join(out_dir, "profils.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"rows": finances, "meta": [{"label": "Contenu", "value": "Chiffre d'affaires, résultat opérationnel et résultat net par année, en millions dans la devise indiquée, d'après Wikidata (données saisies par des contributeurs, à vérifier dans les rapports annuels)."}] + meta[1:3]},
          open(os.path.join(out_dir, "finances.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(profils), "profils ;", len({f['symbole'] for f in finances}), "entreprises avec chiffre d'affaires ;", len(finances), "années")
print("sans profil :", manquants)
