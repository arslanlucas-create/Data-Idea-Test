"""Petit client pour l'API publique de graphiques de Yahoo Finance."""
import json, os, ssl, time, urllib.request
from datetime import datetime, timezone

def _ctx():
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if not ca and os.path.exists("/root/.ccr/ca-bundle.crt"):
        ca = "/root/.ccr/ca-bundle.crt"
    return ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()

def chart(symbol, rng="2y", interval="1d", tries=4):
    span = "period1=0&period2=9999999999" if rng == "max" else f"range={rng}"
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?{span}&interval={interval}&includeAdjustedClose=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, context=_ctx(), timeout=30) as r:
                res = json.load(r)["chart"]["result"][0]
            break
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    ts = res.get("timestamp") or []
    q = res["indicators"]["quote"][0]
    adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    rows = []
    for t, c, a in zip(ts, q["close"], adj):
        if c is None:
            continue
        d = datetime.fromtimestamp(t + res["meta"].get("gmtoffset", 0), tz=timezone.utc).strftime("%Y-%m-%d")
        rows.append({"date": d, "close": round(c, 4), "adjclose": round(a if a is not None else c, 4)})
    # une ligne par jour (la dernière l'emporte)
    dedup = {}
    for r in rows:
        dedup[r["date"]] = r
    out = [dedup[k] for k in sorted(dedup)]
    # Séance en cours : on ne garde que des clôtures définitives.
    reg = (res["meta"].get("currentTradingPeriod") or {}).get("regular") or {}
    if interval == "1d" and out and reg.get("start") and reg.get("end") and reg["start"] <= time.time() < reg["end"]:
        today = datetime.fromtimestamp(reg["start"] + res["meta"].get("gmtoffset", 0), tz=timezone.utc).strftime("%Y-%m-%d")
        if out[-1]["date"] == today:
            out = out[:-1]
    return out, res["meta"]

import urllib.parse  # noqa: E402
