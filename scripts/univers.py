"""Univers suivi par le tableau de bord : (symbole Yahoo, nom, type, zone, secteur)."""
I, A, E, M = "Indice", "Action", "ETF", "Matière, taux ou devise"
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
ETF = [
    ("CW8.PA", "Amundi MSCI World (ETF)", E, "Monde", "ETF actions monde"),
    ("ESE.PA", "BNP Paribas S&P 500 (ETF)", E, "États-Unis", "ETF actions US"),
    ("CAC.PA", "Amundi CAC 40 (ETF)", E, "France", "ETF actions France"),
    ("PAEEM.PA", "Amundi PEA Émergents (ETF)", E, "Émergents", "ETF actions émergentes"),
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
EUROPE = [
    ("ASML.AS", "ASML", "Pays-Bas", "Technologie"), ("SAP.DE", "SAP", "Allemagne", "Technologie"), ("SIE.DE", "Siemens", "Allemagne", "Industrie"),
    ("ALV.DE", "Allianz", "Allemagne", "Finance"), ("DTE.DE", "Deutsche Telekom", "Allemagne", "Télécoms"), ("MBG.DE", "Mercedes-Benz", "Allemagne", "Consommation"),
    ("BMW.DE", "BMW", "Allemagne", "Consommation"), ("VOW3.DE", "Volkswagen", "Allemagne", "Consommation"), ("BAS.DE", "BASF", "Allemagne", "Matériaux"),
    ("BAYN.DE", "Bayer", "Allemagne", "Santé"), ("IFX.DE", "Infineon", "Allemagne", "Technologie"), ("MUV2.DE", "Munich Re", "Allemagne", "Finance"),
    ("RHM.DE", "Rheinmetall", "Allemagne", "Industrie"), ("ADS.DE", "Adidas", "Allemagne", "Consommation"), ("NESN.SW", "Nestlé", "Suisse", "Consommation"),
    ("ROG.SW", "Roche", "Suisse", "Santé"), ("NOVN.SW", "Novartis", "Suisse", "Santé"), ("UBSG.SW", "UBS", "Suisse", "Finance"),
    ("NOVO-B.CO", "Novo Nordisk", "Danemark", "Santé"), ("SHEL.L", "Shell", "Royaume-Uni", "Énergie & services publics"), ("AZN.L", "AstraZeneca", "Royaume-Uni", "Santé"),
    ("HSBA.L", "HSBC", "Royaume-Uni", "Finance"), ("ULVR.L", "Unilever", "Royaume-Uni", "Consommation"), ("RR.L", "Rolls-Royce", "Royaume-Uni", "Industrie"),
    ("ITX.MC", "Inditex", "Espagne", "Consommation"), ("SAN.MC", "Banco Santander", "Espagne", "Finance"), ("IBE.MC", "Iberdrola", "Espagne", "Énergie & services publics"),
    ("ISP.MI", "Intesa Sanpaolo", "Italie", "Finance"), ("ENEL.MI", "Enel", "Italie", "Énergie & services publics"), ("RACE.MI", "Ferrari", "Italie", "Luxe"),
    ("INGA.AS", "ING", "Pays-Bas", "Finance"), ("ABI.BR", "AB InBev", "Belgique", "Consommation"), ("NOKIA.HE", "Nokia", "Finlande", "Technologie"),
]
USA = [
    ("AAPL", "Apple", "Technologie"), ("MSFT", "Microsoft", "Technologie"), ("NVDA", "Nvidia", "Technologie"), ("AMZN", "Amazon", "Consommation"),
    ("GOOGL", "Alphabet (Google)", "Technologie"), ("META", "Meta (Facebook)", "Technologie"), ("TSLA", "Tesla", "Consommation"), ("AVGO", "Broadcom", "Technologie"),
    ("BRK-B", "Berkshire Hathaway", "Finance"), ("JPM", "JPMorgan Chase", "Finance"), ("V", "Visa", "Finance"), ("MA", "Mastercard", "Finance"),
    ("LLY", "Eli Lilly", "Santé"), ("UNH", "UnitedHealth", "Santé"), ("XOM", "ExxonMobil", "Énergie & services publics"), ("JNJ", "Johnson & Johnson", "Santé"),
    ("WMT", "Walmart", "Consommation"), ("PG", "Procter & Gamble", "Consommation"), ("KO", "Coca-Cola", "Consommation"), ("COST", "Costco", "Consommation"),
    ("NFLX", "Netflix", "Médias"), ("AMD", "AMD", "Technologie"), ("INTC", "Intel", "Technologie"), ("ORCL", "Oracle", "Technologie"),
    ("CRM", "Salesforce", "Technologie"), ("ADBE", "Adobe", "Technologie"), ("DIS", "Disney", "Médias"), ("BA", "Boeing", "Industrie"),
    ("CAT", "Caterpillar", "Industrie"), ("GS", "Goldman Sachs", "Finance"), ("MCD", "McDonald's", "Consommation"), ("NKE", "Nike", "Consommation"),
    ("PFE", "Pfizer", "Santé"), ("ABBV", "AbbVie", "Santé"), ("CVX", "Chevron", "Énergie & services publics"), ("PLTR", "Palantir", "Technologie"),
    ("TSM", "TSMC", "Technologie"),
]
ASIE = [("7203.T", "Toyota", "Japon", "Consommation"), ("6758.T", "Sony", "Japon", "Technologie"), ("BABA", "Alibaba", "Chine", "Consommation")]

UNIVERS = (INDICES + MACRO + ETF
           + [(s, n, A + " CAC 40", "France", sec) for s, n, sec in CAC40]
           + [(s, n, A, z, sec) for s, n, z, sec in EUROPE]
           + [(s, n, A, "États-Unis", sec) for s, n, sec in USA]
           + [(s, n, A, z, sec) for s, n, z, sec in ASIE])
