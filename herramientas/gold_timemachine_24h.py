#!/usr/bin/env python3
"""Time Machine 24h para oro (XAUUSD) - adaptación de trader-timemachine (.claude/skills, MIT).

Mismo método que la skill original: cada vela de 5m se toma al azar de las velas de GC=F
(futuro COMEX, Yahoo, 60 días) de la misma hora del día (±2 velas), escalada al precio actual;
si una vela toca stop y target, cuenta como stop. Diferencias: cubre la sesión completa del oro
(18:00-17:00 NY, no 9:30-16:00) y simula el plan de una orden LÍMITE: esperar a que llene, cancelarla
si el precio llega a TP1 antes, y después del TP1 mover el SL a entrada.

Los niveles se dan en spot (XAUUSD); se convierten al futuro con --base (futuro - spot).
Es una simulación con la volatilidad reciente del oro, NO una predicción, y no "sabe" de FVG/OB.

Ejemplo (idea del 1-dic-2026):
  python3 herramientas/gold_timemachine_24h.py --side sell --entry 3628 --sl 3658 --tp1 3587.5 --tp2 3557 \
      --base 25.3 --start "2026-12-01 12:45" --hours 23.25
"""
import argparse, datetime as dt, json, random, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
URL = "https://query2.finance.yahoo.com/v8/finance/chart/{}?range=60d&interval=5m"


def load(path, symbol="GC=F"):
    if path:
        raw = open(path, encoding="utf-8").read()
    else:
        req = urllib.request.Request(URL.format(urllib.parse.quote(symbol)), headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        raw = urllib.request.urlopen(req, timeout=20).read().decode()
    r = json.loads(raw)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return [(dt.datetime.fromtimestamp(t, NY), o, h, l, c) for t, o, h, l, c in
            zip(r["timestamp"], q["open"], q["high"], q["low"], q["close"])
            if None not in (o, h, l, c) and t % 300 == 0]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--side", choices=["buy", "sell"], required=True)
    for k in ("entry", "sl", "tp1"):
        p.add_argument("--" + k, type=float, required=True)
    p.add_argument("--tp2", type=float)
    p.add_argument("--symbol", default="GC=F",
                   help="Yahoo: GC=F oro (defecto) · NQ=F Nasdaq 100 · BTC-USD bitcoin (24/7, sin pausa de 17-18)")
    p.add_argument("--base", type=float, help="futuro - spot de tu bróker (defecto: 25 para GC=F, 0 para el resto)")
    p.add_argument("--start", required=True, help='hora NY de inicio, "YYYY-MM-DD HH:MM" (vela de 5m cerrada)')
    p.add_argument("--hours", type=float, default=24)
    p.add_argument("--price", type=float, help="precio spot al inicio (por defecto el cierre de esa vela)")
    p.add_argument("--offline", help="JSON de Yahoo guardado (sin red)")
    p.add_argument("--replays", type=int, default=10000)
    p.add_argument("--seed", type=int, default=19)
    a = p.parse_args()

    if a.base is None:
        a.base = 25.0 if a.symbol == "GC=F" else 0.0
    always_on = "BTC" in a.symbol.upper() or "ETH" in a.symbol.upper()
    bars = load(a.offline, a.symbol)
    start = dt.datetime.strptime(a.start, "%Y-%m-%d %H:%M").replace(tzinfo=NY)
    cut = start.replace(hour=17, minute=0) - dt.timedelta(days=1 if start.hour < 17 else 0)
    pool = {}
    for (t0, *_, c0), (t1, o, h, l, c) in zip(bars, bars[1:]):
        if t1 >= cut or t1 - t0 > dt.timedelta(hours=2):
            continue
        pool.setdefault((t1.hour * 60 + t1.minute) // 5, []).append((h / c0, l / c0, c / c0))
    days = len({b[0].date() for b in bars if b[0] < cut})
    sgn = 1 if a.side == "sell" else -1
    B = a.base
    entry, sl, tp1 = a.entry + B, a.sl + B, a.tp1 + B
    tp2 = a.tp2 + B if a.tp2 else None
    if a.price:
        px0 = a.price + B
    else:
        at = [b for b in bars if b[0] <= start - dt.timedelta(minutes=5)]
        px0 = at[-1][4]
    seq, t = [], start
    while t < start + dt.timedelta(hours=a.hours):
        t += dt.timedelta(minutes=5)
        if always_on or not 17 <= t.hour < 18:
            seq.append((t.hour * 60 + t.minute) // 5)
    cand = {s: [b for d in range(-2, 3) for b in pool.get((s + d) % 288, ())] for s in set(seq)}

    def reached(hi, lo, lvl, adverse):          # adverse: hacia el SL / la entrada de una venta = arriba
        return (hi >= lvl) if (adverse == (sgn == 1)) else (lo <= lvl)

    rng, N = random.Random(a.seed), a.replays
    names = ["sin entrar (no llega a la entrada)", "cancelada (llega a TP1 sin entrar)", "SL primero (-1R)",
             "TP1 y vuelve a entrada (BE)", "TP1 y TP2", "TP1 y sigue abierta", "entra y sigue abierta"]
    cnt = dict.fromkeys(names, 0)
    for _ in range(N):
        px, st = px0, 0
        for s in seq:
            rh, rl, rc = rng.choice(cand[s])
            hi, lo = px * rh, px * rl
            if st == 0:
                if reached(hi, lo, entry, True):
                    st = 3 if reached(hi, lo, sl, True) else 1
                elif reached(hi, lo, tp1, False):
                    st = 2
            elif st == 1:
                if reached(hi, lo, sl, True):
                    st = 3
                elif reached(hi, lo, tp1, False):
                    st = 4
            elif st == 4:
                if tp2 and reached(hi, lo, tp2, False):
                    st = 5
                elif reached(hi, lo, entry, True):
                    st = 6
            px *= rc
            if st in (2, 3, 5, 6):
                break
        cnt[names[{0: 0, 2: 1, 3: 2, 6: 3, 5: 4, 4: 5, 1: 6}[st]]] += 1
    filled = N - cnt[names[0]] - cnt[names[1]]
    print(f"{a.side.upper()} spot {a.entry} · SL {a.sl} · TP1 {a.tp1}" + (f" · TP2 {a.tp2}" if a.tp2 else "")
          + f" · base {B:+} · inicio {a.start} NY · {a.hours} h ({len(seq)} velas de 5m)")
    print(f"{N} simulaciones, seed {a.seed}, pool {a.symbol} de {days} días antes de {cut:%Y-%m-%d %H:%M} NY\n")
    for k in names[:2]:
        print(f"  {k:38s} {100 * cnt[k] / N:5.1f} %")
    print(f"  {'ENTRA':38s} {100 * filled / N:5.1f} %   y de las que entran:")
    for k in names[2:]:
        print(f"     {k:35s} {100 * cnt[k] / max(filled, 1):5.1f} %")
    rr = abs(a.tp1 - a.entry) / abs(a.sl - a.entry)
    w, l_ = sum(cnt[k] for k in names[3:6]), cnt[names[2]]
    if w + l_:
        print(f"\n  TP1 antes que SL en {100 * w / (w + l_):.1f} % de las que tocan uno de los dos; "
              f"con RR {rr:.2f} el empate está en {100 / (1 + rr):.1f} %.")
    print("Simulación con la volatilidad reciente del activo, no una predicción. Noticias (NFP, FOMC, CPI) pueden hacer "
          "cosas que esos días no hicieron.")


if __name__ == "__main__":
    main()
