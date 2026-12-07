"""Descarga ~4 semanas de velas de 1 minuto de Yahoo (oro GC=F, Nasdaq NQ=F, Bitcoin BTC-USD) en data/.

Uso:  python descargar.py      (crea data/GCF.json, data/NQF.json, data/BTCUSD.json)
Yahoo solo entrega 1 minuto de los últimos ~30 días, en tramos de 7 días.
"""
import json, os, time, urllib.request

os.makedirs("data", exist_ok=True)
now = int(time.time())
for sym in ["GC=F", "NQ=F", "BTC-USD"]:
    rows = {}
    for k in range(4, 0, -1):
        p2 = now - (k - 1) * 7 * 86400
        p1 = p2 - 7 * 86400 + 60
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1m"
               f"&period1={p1}&period2={p2}&includePrePost=true")
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                r = json.loads(urllib.request.urlopen(req, timeout=30).read())["chart"]["result"][0]
                q = r["indicators"]["quote"][0]
                for i, t in enumerate(r.get("timestamp") or []):
                    o, h, l, c, v = q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i]
                    if None not in (o, h, l, c):
                        rows[t] = (o, h, l, c, v or 0)
                break
            except Exception as e:
                print(sym, "reintento", e)
                time.sleep(5 * (attempt + 1))
        time.sleep(2)
    ts = sorted(rows)
    json.dump([[t, *rows[t]] for t in ts], open(f"data/{sym.replace('=', '').replace('-', '')}.json", "w"))
    print(sym, len(ts), "velas")
