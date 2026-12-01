"""Historique complet du cours de Schneider Electric (SU.PA), un point par séance."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from yahoo import chart

out = sys.argv[1] if len(sys.argv) > 1 else "su_history.json"
rows, meta = chart("SU.PA", "max", "1d")
rows = [{"date": r["date"], "cours": round(r["close"], 2), "cours_ajuste": round(r["adjclose"], 2)} for r in rows]
code = open(__file__, encoding="utf-8").read() + "\n\n# --- yahoo.py ---\n" + open(os.path.join(os.path.dirname(__file__), "yahoo.py"), encoding="utf-8").read()
json.dump({"rows": rows, "meta": [
    {"label": "Source", "value": "Yahoo Finance, symbole SU.PA (Euronext Paris), séances quotidiennes"},
    {"label": "Période", "value": f"{rows[0]['date']} au {rows[-1]['date']}"},
    {"label": "Note", "value": "cours = clôture ajustée des divisions d'actions ; cours_ajuste = ajusté aussi des dividendes"},
    {"label": "schneider_history.py", "value": code, "type": "code", "lang": "python"}]},
    open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(out, len(rows), rows[0], rows[-1])
