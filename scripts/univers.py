"""Univers suivi par le tableau de bord : (symbole Yahoo, nom, type, zone, secteur).

Composition du CAC 40 vérifiée le 1er décembre 2026 : Euronext a remplacé Teleperformance
(22 septembre 2025) et Eiffage a remplacé Edenred (22 décembre 2025). Prochaine révision le 10 décembre.
"""
I, E, M = "Indice", "ETF", "Matière, taux ou devise"
CAC, FR, A = "Action CAC 40", "Action France", "Action"
INDICES = [
    ("^FCHI", "CAC 40", I, "France", "Indice"), ("^STOXX50E", "Euro Stoxx 50", I, "Zone euro", "Indice"),
    ("^STOXX", "Stoxx 600", I, "Europe", "Indice"), ("^GDAXI", "DAX", I, "Allemagne", "Indice"),
    ("^FTSE", "FTSE 100", I, "Royaume-Uni", "Indice"), ("^GSPC", "S&P 500", I, "États-Unis", "Indice"),
    ("^IXIC", "Nasdaq", I, "États-Unis", "Indice"), ("^N225", "Nikkei 225", I, "Japon", "Indice"),
]
MACRO = [
    ("EURUSD=X", "Euro / dollar", M, "Monde", "Devise"), ("BZ=F", "Pétrole Brent", M, "Monde", "Matière première"),
    ("GC=F", "Or", M, "Monde", "Matière première"), ("^TNX", "Taux US à 10 ans", M, "États-Unis", "Taux"),
    ("^VIX", "VIX (peur à Wall Street)", M, "États-Unis", "Volatilité"),
]
# Taux de change utilisés pour convertir en euros (portefeuille fictif) ; non affichés en vignette.
CHANGES = [(f"EUR{c}=X", f"Euro / {n}", "Taux de change", "Monde", "Devise") for c, n in
           [("GBP", "livre sterling"), ("CHF", "franc suisse"), ("DKK", "couronne danoise"), ("NOK", "couronne norvégienne"),
            ("JPY", "yen"), ("HKD", "dollar de Hong Kong"), ("KRW", "won")]]
ETF = [
    ("CW8.PA", "Amundi MSCI World (ETF)", E, "Monde", "ETF actions monde"),
    ("ESE.PA", "BNP Paribas S&P 500 (ETF)", E, "États-Unis", "ETF actions US"),
    ("PUST.PA", "Amundi PEA Nasdaq-100 (ETF)", E, "États-Unis", "ETF actions US"),
    ("CAC.PA", "Amundi CAC 40 (ETF)", E, "France", "ETF actions France"),
    ("MEUD.PA", "Amundi Stoxx Europe 600 (ETF)", E, "Europe", "ETF actions Europe"),
    ("PAEEM.PA", "Amundi PEA Émergents (ETF)", E, "Émergents", "ETF actions émergentes"),
]
CAC40 = [
    ("AC.PA", "Accor", "Consommation"), ("AI.PA", "Air Liquide", "Matériaux"), ("AIR.PA", "Airbus", "Industrie"),
    ("MT.AS", "ArcelorMittal", "Matériaux"), ("CS.PA", "AXA", "Finance"), ("BNP.PA", "BNP Paribas", "Finance"),
    ("EN.PA", "Bouygues", "Industrie"), ("BVI.PA", "Bureau Veritas", "Industrie"), ("CAP.PA", "Capgemini", "Technologie"),
    ("CA.PA", "Carrefour", "Consommation"), ("ACA.PA", "Crédit Agricole", "Finance"), ("BN.PA", "Danone", "Consommation"),
    ("DSY.PA", "Dassault Systèmes", "Technologie"), ("FGR.PA", "Eiffage", "Industrie"), ("ENGI.PA", "Engie", "Énergie & services publics"),
    ("EL.PA", "EssilorLuxottica", "Santé"), ("ERF.PA", "Eurofins Scientific", "Santé"), ("ENX.PA", "Euronext", "Finance"),
    ("RMS.PA", "Hermès", "Luxe"), ("KER.PA", "Kering", "Luxe"), ("OR.PA", "L'Oréal", "Luxe"), ("LR.PA", "Legrand", "Industrie"),
    ("MC.PA", "LVMH", "Luxe"), ("ML.PA", "Michelin", "Consommation"), ("ORA.PA", "Orange", "Télécoms"),
    ("RI.PA", "Pernod Ricard", "Consommation"), ("PUB.PA", "Publicis", "Médias"), ("RNO.PA", "Renault", "Consommation"),
    ("SAF.PA", "Safran", "Industrie"), ("SGO.PA", "Saint-Gobain", "Industrie"), ("SAN.PA", "Sanofi", "Santé"),
    ("SU.PA", "Schneider Electric", "Industrie"), ("GLE.PA", "Société Générale", "Finance"), ("STLAP.PA", "Stellantis", "Consommation"),
    ("STMPA.PA", "STMicroelectronics", "Technologie"), ("HO.PA", "Thales", "Industrie"), ("TTE.PA", "TotalEnergies", "Énergie & services publics"),
    ("URW.PA", "Unibail-Rodamco-Westfield", "Immobilier"), ("VIE.PA", "Veolia", "Énergie & services publics"), ("DG.PA", "Vinci", "Industrie"),
]
FRANCE = [  # autres grandes valeurs françaises (SBF 120)
    ("ADP.PA", "Aéroports de Paris", "Industrie"), ("AF.PA", "Air France-KLM", "Industrie"), ("ALO.PA", "Alstom", "Industrie"),
    ("AM.PA", "Dassault Aviation", "Industrie"), ("AKE.PA", "Arkema", "Matériaux"), ("AMUN.PA", "Amundi", "Finance"),
    ("AYV.PA", "Ayvens", "Finance"), ("BB.PA", "Société BIC", "Consommation"), ("BIM.PA", "bioMérieux", "Santé"),
    ("BOL.PA", "Bolloré", "Médias"), ("COFA.PA", "Coface", "Finance"), ("COV.PA", "Covivio", "Immobilier"),
    ("DIM.PA", "Sartorius Stedim Biotech", "Santé"), ("EDEN.PA", "Edenred", "Industrie"), ("ELIS.PA", "Elis", "Industrie"),
    ("ERA.PA", "Eramet", "Matériaux"), ("FDJ.PA", "FDJ United", "Consommation"), ("FR.PA", "Valeo", "Consommation"),
    ("GET.PA", "Getlink", "Industrie"), ("GFC.PA", "Gecina", "Immobilier"), ("GTT.PA", "GTT", "Énergie & services publics"),
    ("ICAD.PA", "Icade", "Immobilier"), ("IPN.PA", "Ipsen", "Santé"), ("IPS.PA", "Ipsos", "Médias"),
    ("LI.PA", "Klépierre", "Immobilier"), ("NEX.PA", "Nexans", "Industrie"), ("NK.PA", "Imerys", "Matériaux"),
    ("OVH.PA", "OVHcloud", "Technologie"), ("PLX.PA", "Pluxee", "Industrie"), ("RCO.PA", "Rémy Cointreau", "Consommation"),
    ("RXL.PA", "Rexel", "Industrie"), ("RUI.PA", "Rubis", "Énergie & services publics"), ("SCR.PA", "SCOR", "Finance"),
    ("SESG.PA", "SES", "Médias"), ("SK.PA", "SEB", "Consommation"), ("SOI.PA", "Soitec", "Technologie"),
    ("SOP.PA", "Sopra Steria", "Technologie"), ("SPIE.PA", "SPIE", "Industrie"), ("SW.PA", "Sodexo", "Consommation"),
    ("TE.PA", "Technip Energies", "Énergie & services publics"), ("TEP.PA", "Teleperformance", "Industrie"), ("TFI.PA", "TF1", "Médias"),
    ("TRI.PA", "Trigano", "Consommation"), ("UBI.PA", "Ubisoft", "Technologie"), ("VIV.PA", "Vivendi", "Médias"),
    ("VK.PA", "Vallourec", "Industrie"), ("VRLA.PA", "Verallia", "Matériaux"), ("WLN.PA", "Worldline", "Technologie"),
    ("ABVX.PA", "Abivax", "Santé"), ("EXA.PA", "Exail Technologies", "Industrie"), ("VIRI.PA", "Viridien", "Énergie & services publics"),
    ("MMT.PA", "M6 Métropole Télévision", "Médias"),
]
EUROPE = [
    ("ASML.AS", "ASML", "Pays-Bas", "Technologie"), ("SAP.DE", "SAP", "Allemagne", "Technologie"), ("SIE.DE", "Siemens", "Allemagne", "Industrie"),
    ("ALV.DE", "Allianz", "Allemagne", "Finance"), ("DTE.DE", "Deutsche Telekom", "Allemagne", "Télécoms"), ("MBG.DE", "Mercedes-Benz", "Allemagne", "Consommation"),
    ("BMW.DE", "BMW", "Allemagne", "Consommation"), ("VOW3.DE", "Volkswagen", "Allemagne", "Consommation"), ("BAS.DE", "BASF", "Allemagne", "Matériaux"),
    ("BAYN.DE", "Bayer", "Allemagne", "Santé"), ("IFX.DE", "Infineon", "Allemagne", "Technologie"), ("MUV2.DE", "Munich Re", "Allemagne", "Finance"),
    ("RHM.DE", "Rheinmetall", "Allemagne", "Industrie"), ("ADS.DE", "Adidas", "Allemagne", "Consommation"), ("DB1.DE", "Deutsche Börse", "Allemagne", "Finance"),
    ("DBK.DE", "Deutsche Bank", "Allemagne", "Finance"), ("EOAN.DE", "E.ON", "Allemagne", "Énergie & services publics"), ("RWE.DE", "RWE", "Allemagne", "Énergie & services publics"),
    ("DHL.DE", "DHL Group", "Allemagne", "Industrie"), ("MRK.DE", "Merck KGaA", "Allemagne", "Santé"),
    ("NESN.SW", "Nestlé", "Suisse", "Consommation"), ("RO.SW", "Roche", "Suisse", "Santé"), ("NOVN.SW", "Novartis", "Suisse", "Santé"),
    ("UBSG.SW", "UBS", "Suisse", "Finance"), ("ZURN.SW", "Zurich Insurance", "Suisse", "Finance"), ("ABBN.SW", "ABB", "Suisse", "Industrie"),
    ("CFR.SW", "Richemont", "Suisse", "Luxe"), ("NOVO-B.CO", "Novo Nordisk", "Danemark", "Santé"), ("DSV.CO", "DSV", "Danemark", "Industrie"),
    ("SHEL.L", "Shell", "Royaume-Uni", "Énergie & services publics"), ("AZN.L", "AstraZeneca", "Royaume-Uni", "Santé"), ("HSBA.L", "HSBC", "Royaume-Uni", "Finance"),
    ("ULVR.L", "Unilever", "Royaume-Uni", "Consommation"), ("RR.L", "Rolls-Royce", "Royaume-Uni", "Industrie"), ("BP.L", "BP", "Royaume-Uni", "Énergie & services publics"),
    ("GSK.L", "GSK", "Royaume-Uni", "Santé"), ("DGE.L", "Diageo", "Royaume-Uni", "Consommation"), ("RIO.L", "Rio Tinto", "Royaume-Uni", "Matériaux"),
    ("BARC.L", "Barclays", "Royaume-Uni", "Finance"), ("LSEG.L", "London Stock Exchange", "Royaume-Uni", "Finance"), ("BA.L", "BAE Systems", "Royaume-Uni", "Industrie"),
    ("BATS.L", "British American Tobacco", "Royaume-Uni", "Consommation"), ("VOD.L", "Vodafone", "Royaume-Uni", "Télécoms"), ("NG.L", "National Grid", "Royaume-Uni", "Énergie & services publics"),
    ("ITX.MC", "Inditex", "Espagne", "Consommation"), ("SAN.MC", "Banco Santander", "Espagne", "Finance"), ("BBVA.MC", "BBVA", "Espagne", "Finance"),
    ("IBE.MC", "Iberdrola", "Espagne", "Énergie & services publics"), ("TEF.MC", "Telefónica", "Espagne", "Télécoms"),
    ("ISP.MI", "Intesa Sanpaolo", "Italie", "Finance"), ("UCG.MI", "UniCredit", "Italie", "Finance"), ("ENEL.MI", "Enel", "Italie", "Énergie & services publics"),
    ("ENI.MI", "Eni", "Italie", "Énergie & services publics"), ("RACE.MI", "Ferrari", "Italie", "Luxe"),
    ("INGA.AS", "ING", "Pays-Bas", "Finance"), ("ADYEN.AS", "Adyen", "Pays-Bas", "Finance"), ("PRX.AS", "Prosus", "Pays-Bas", "Technologie"),
    ("AD.AS", "Ahold Delhaize", "Pays-Bas", "Consommation"), ("HEIA.AS", "Heineken", "Pays-Bas", "Consommation"), ("PHIA.AS", "Philips", "Pays-Bas", "Santé"),
    ("ABI.BR", "AB InBev", "Belgique", "Consommation"), ("NOKIA.HE", "Nokia", "Finlande", "Technologie"), ("EQNR.OL", "Equinor", "Norvège", "Énergie & services publics"),
]
USA = [
    ("AAPL", "Apple", "Technologie"), ("MSFT", "Microsoft", "Technologie"), ("NVDA", "Nvidia", "Technologie"), ("AMZN", "Amazon", "Consommation"),
    ("GOOGL", "Alphabet (Google)", "Technologie"), ("META", "Meta (Facebook)", "Technologie"), ("TSLA", "Tesla", "Consommation"), ("AVGO", "Broadcom", "Technologie"),
    ("BRK-B", "Berkshire Hathaway", "Finance"), ("JPM", "JPMorgan Chase", "Finance"), ("V", "Visa", "Finance"), ("MA", "Mastercard", "Finance"),
    ("LLY", "Eli Lilly", "Santé"), ("UNH", "UnitedHealth", "Santé"), ("XOM", "ExxonMobil", "Énergie & services publics"), ("JNJ", "Johnson & Johnson", "Santé"),
    ("WMT", "Walmart", "Consommation"), ("PG", "Procter & Gamble", "Consommation"), ("KO", "Coca-Cola", "Consommation"), ("PEP", "PepsiCo", "Consommation"),
    ("COST", "Costco", "Consommation"), ("HD", "Home Depot", "Consommation"), ("LOW", "Lowe's", "Consommation"), ("TGT", "Target", "Consommation"),
    ("NFLX", "Netflix", "Médias"), ("DIS", "Disney", "Médias"), ("CMCSA", "Comcast", "Médias"), ("SPOT", "Spotify", "Médias"),
    ("AMD", "AMD", "Technologie"), ("INTC", "Intel", "Technologie"), ("QCOM", "Qualcomm", "Technologie"), ("TXN", "Texas Instruments", "Technologie"),
    ("AMAT", "Applied Materials", "Technologie"), ("MU", "Micron", "Technologie"), ("MRVL", "Marvell", "Technologie"), ("ARM", "Arm Holdings", "Technologie"),
    ("TSM", "TSMC", "Technologie"), ("ORCL", "Oracle", "Technologie"), ("CRM", "Salesforce", "Technologie"), ("ADBE", "Adobe", "Technologie"),
    ("CSCO", "Cisco", "Technologie"), ("IBM", "IBM", "Technologie"), ("INTU", "Intuit", "Technologie"), ("PANW", "Palo Alto Networks", "Technologie"),
    ("PLTR", "Palantir", "Technologie"), ("SHOP", "Shopify", "Technologie"), ("UBER", "Uber", "Technologie"), ("ABNB", "Airbnb", "Consommation"),
    ("BKNG", "Booking Holdings", "Consommation"), ("MCD", "McDonald's", "Consommation"), ("SBUX", "Starbucks", "Consommation"), ("NKE", "Nike", "Consommation"),
    ("BA", "Boeing", "Industrie"), ("CAT", "Caterpillar", "Industrie"), ("DE", "Deere", "Industrie"), ("HON", "Honeywell", "Industrie"),
    ("GE", "GE Aerospace", "Industrie"), ("RTX", "RTX", "Industrie"), ("LMT", "Lockheed Martin", "Industrie"), ("UNP", "Union Pacific", "Industrie"),
    ("GS", "Goldman Sachs", "Finance"), ("MS", "Morgan Stanley", "Finance"), ("BAC", "Bank of America", "Finance"), ("WFC", "Wells Fargo", "Finance"),
    ("C", "Citigroup", "Finance"), ("AXP", "American Express", "Finance"), ("BLK", "BlackRock", "Finance"), ("PYPL", "PayPal", "Finance"),
    ("COIN", "Coinbase", "Finance"), ("PFE", "Pfizer", "Santé"), ("MRK", "Merck & Co", "Santé"), ("ABBV", "AbbVie", "Santé"),
    ("AMGN", "Amgen", "Santé"), ("GILD", "Gilead", "Santé"), ("TMO", "Thermo Fisher", "Santé"), ("ABT", "Abbott", "Santé"),
    ("ISRG", "Intuitive Surgical", "Santé"), ("VRTX", "Vertex", "Santé"), ("CVX", "Chevron", "Énergie & services publics"), ("NEE", "NextEra Energy", "Énergie & services publics"),
    ("T", "AT&T", "Télécoms"), ("VZ", "Verizon", "Télécoms"),
]
ASIE = [
    ("7203.T", "Toyota", "Japon", "Consommation"), ("6758.T", "Sony", "Japon", "Technologie"), ("9984.T", "SoftBank Group", "Japon", "Technologie"),
    ("8306.T", "Mitsubishi UFJ", "Japon", "Finance"), ("BABA", "Alibaba", "Chine", "Consommation"), ("0700.HK", "Tencent", "Chine", "Technologie"),
    ("005930.KS", "Samsung Electronics", "Corée du Sud", "Technologie"), ("INFY", "Infosys", "Inde", "Technologie"),
]

def _serie(typ, zone):
    if typ in (CAC, FR):
        return "series_fr"
    if typ == A and zone == "États-Unis":
        return "series_us"
    if typ == A and zone not in ("Japon", "Chine", "Corée du Sud", "Inde"):
        return "series_eu"
    return "series_autres"

UNIVERS = [(s, n, t, z, sec, _serie(t, z)) for s, n, t, z, sec in
           (INDICES + MACRO + CHANGES + ETF
            + [(s, n, CAC, "France", sec) for s, n, sec in CAC40]
            + [(s, n, FR, "France", sec) for s, n, sec in FRANCE]
            + [(s, n, A, z, sec) for s, n, z, sec in EUROPE]
            + [(s, n, A, "États-Unis", sec) for s, n, sec in USA]
            + [(s, n, A, z, sec) for s, n, z, sec in ASIE])]
