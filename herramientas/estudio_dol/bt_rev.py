"""Backtest of the REVERSAL signal after a 'Sí o sí' DOL is reached (the indicator's original BUY / SELL logic):
the DOL is swept → within 20 bars a candle closes back through the DOL level, against the sweep, beyond the last 1m swing
(MSS) → enter at the close. SL = sweep extreme ± 0.1 ATR15. TP = nearest unswept liquidity on the other side at least
max(0.5 ATR15, minPx) away (no timeframe filter for the target). RR ≥ 1.5 required. Exit TP / SL (same bar = loss) /
480 bars. Variants: any hour or killzone only."""
import sys
import numpy as np
sys.path.insert(0, ".")
import estudio as S
from datetime import datetime, timezone, timedelta


def prep(path, crypto):
    t, o, h, l, c = S.load(path)
    n = len(t)
    et = [datetime.fromtimestamp(x, timezone.utc).astimezone(S.ET) for x in t]
    etmin = np.array([d.hour * 60 + d.minute for d in et])
    day = (np.array([datetime.fromtimestamp(x, timezone.utc).date().toordinal() for x in t]) if crypto
           else np.array([(d + timedelta(hours=6)).date().toordinal() for d in et]))
    O15, H15, L15, C15, s15, d15 = S.resample(t, o, h, l, c, 15)
    O60, H60, L60, C60, s60, d60 = S.resample(t, o, h, l, c, 60)
    O240, H240, L240, C240, s240, d240 = S.resample(t, o, h, l, c, 240)
    atr15 = S.atr(H15, L15, C15)
    b15, b60, b240 = S.struct_bias(H15, L15, C15), S.struct_bias(H60, L60, C60), S.struct_bias(H240, L240, C240)
    lv = []
    for (H_, L_, starts) in ((H15, L15, s15), (H60, L60, s60)):
        ph, pl = S.pivots(H_, L_)
        lv += [(H_[j], 1, starts[j + 4], None) for j in ph if j + 4 < len(starts)]
        lv += [(L_[j], -1, starts[j + 4], None) for j in pl if j + 4 < len(starts)]
    days = np.unique(day)
    first_idx = {d: int(np.argmax(day == d)) for d in days}
    for k in range(1, len(days)):
        d0, d1 = days[k - 1], days[k]
        lv += [(h[day == d0].max(), 1, first_idx[d1], d1), (l[day == d0].min(), -1, first_idx[d1], d1)]
    for d in days:
        idx = np.flatnonzero(day == d)
        for a, b in ((20 * 60, 24 * 60), (2 * 60, 5 * 60), (9 * 60 + 30, 11 * 60)):
            sel = idx[(etmin[idx] >= a) & (etmin[idx] < b)]
            if len(sel) >= 30 and sel[-1] + 1 < n:
                lv += [(h[sel].max(), 1, sel[-1] + 1, d), (l[sel].min(), -1, sel[-1] + 1, d)]
    P = np.array([x[0] for x in lv]); SD = np.array([x[1] for x in lv]); B = np.array([x[2] for x in lv]); DD = [x[3] for x in lv]
    W = np.empty(len(lv), dtype=np.int64)
    for k in range(len(lv)):
        hit = np.flatnonzero(h[B[k]:] >= P[k]) if SD[k] == 1 else np.flatnonzero(l[B[k]:] <= P[k])
        W[k] = B[k] + int(hit[0]) if len(hit) else n
    mH = np.full(n, np.nan); mL = np.full(n, np.nan); lastH = lastL = np.nan
    for i in range(n):
        k = i - 2
        if k >= 2:
            if h[k] == h[k - 2:k + 3].max():
                lastH = h[k]
            if l[k] == l[k - 2:k + 3].min():
                lastL = l[k]
        mH[i], mL[i] = lastH, lastL
    return dict(t=t, o=o, h=h, l=l, c=c, n=n, etmin=etmin, day=day, atr15=atr15, d15=d15, d60=d60, d240=d240,
                b15=b15, b60=b60, b240=b240, P=P, SD=SD, B=B, DD=DD, W=W, mH=mH, mL=mL)


def run(D, minusd, kz_only, strict_dol=True):
    t, o, h, l, c, n = D["t"], D["o"], D["h"], D["l"], D["c"], D["n"]
    P, SD, B, DD, W = D["P"], D["SD"], D["B"], D["DD"], D["W"]
    trades = []
    act = None; arm = None; pos = None
    for i in range(300, n):
        a15 = D["atr15"][D["d15"][i]] if D["d15"][i] >= 0 else np.nan
        if not np.isfinite(a15):
            continue
        g = tuple(D[b][D[d][i]] if D[d][i] >= 0 else 0 for b, d in (("b15", "d15"), ("b60", "d60"), ("b240", "d240")))
        if pos is not None:
            dirn, ent, sl, tp, risk, bi = pos
            hitS = l[i] <= sl if dirn == 1 else h[i] >= sl
            hitT = h[i] >= tp if dirn == 1 else l[i] <= tp
            if hitS:
                trades.append((-1.0, i)); pos = None
            elif hitT:
                trades.append(((tp - ent) * dirn / risk, i)); pos = None
            elif i - bi >= 480 or t[i] - t[i - 1] > 3600:
                trades.append(((c[i] - ent) * dirn / risk, i)); pos = None
        # active 'Sí o sí' DOL and its sweep
        if act is not None:
            lvl, dirn, since = act
            if (h[i] >= lvl if dirn == 1 else l[i] <= lvl):
                arm = {"dir": -dirn, "lvl": lvl, "ext": h[i] if dirn == 1 else l[i], "bar": i,
                       "mss": D["mL"][i - 1] if dirn == 1 else D["mH"][i - 1]}
                act = None
            elif sum(1 for x in g if x == dirn) < 2 or i - since > 480:
                act = None
        if act is None and arm is None and pos is None:
            lo_, hi_ = max(0.5 * a15, minusd), max(1.0 * a15, 2 * minusd)
            best = None
            for side in (1, -1):
                if strict_dol and not all(x == side for x in g):
                    continue
                m = (B <= i) & (W > i) & (SD == side) & ((i - B) <= 2880)
                for k in np.flatnonzero(m):
                    if DD[k] is not None and DD[k] != D["day"][i]:
                        continue
                    dist = (P[k] - c[i]) * side
                    if lo_ <= dist <= hi_ and (best is None or dist < best[0]):
                        best = (dist, P[k], side)
            if best:
                act = (best[1], best[2], i)
        if arm is not None and pos is None and i > arm["bar"]:
            dirn = arm["dir"]
            arm["ext"] = max(arm["ext"], h[i]) if dirn == -1 else min(arm["ext"], l[i])
            em = D["etmin"][i]
            kz = (120 <= em < 300) or (500 <= em < 660) or (810 <= em < 900)
            candle = (c[i] < arm["lvl"] and c[i] < o[i]) if dirn == -1 else (c[i] > arm["lvl"] and c[i] > o[i])
            mss = np.isnan(arm["mss"]) or ((c[i] < arm["mss"]) if dirn == -1 else (c[i] > arm["mss"]))
            sl = arm["ext"] + 0.1 * a15 if dirn == -1 else arm["ext"] - 0.1 * a15
            risk = abs(c[i] - sl)
            # target: nearest unswept liquidity in the trade direction, far enough
            m = (B <= i) & (W > i) & (SD == dirn) & ((i - B) <= 2880)
            tp = None
            for k in np.flatnonzero(m):
                if DD[k] is not None and DD[k] != D["day"][i]:
                    continue
                dist = (P[k] - c[i]) * dirn
                if dist >= max(0.5 * a15, minusd) and (tp is None or dist < tp[0]):
                    tp = (dist, P[k])
            rr = tp[0] / risk if tp and risk > 0 else 0
            if candle and mss and rr >= 1.5 and (kz or not kz_only):
                pos = (dirn, c[i], sl, tp[1], risk, i)
                arm = None
            elif i - arm["bar"] >= 20:
                arm = None
    return trades


if __name__ == "__main__":
    sets = [("GCF.json", "GOLD", False, 10.0), ("NQF.json", "NQ", False, 0.0), ("BTCUSD.json", "BTC", True, 0.0)]
    data = {s: (prep(f"data/{f}", cr), mu) for f, s, cr, mu in sets}
    for strict in (True, False):
        for kz_only in (False, True):
            print(f"\nGiro tras tocar el DOL ({'DOL Sí o sí' if strict else 'cualquier DOL cercano'}, {'solo killzone' if kz_only else 'cualquier hora'}):")
            tot = []
            for s in ("GOLD", "NQ", "BTC"):
                D, mu = data[s]
                r = run(D, mu, kz_only, strict)
                rs = [x for x, _ in r]
                tot += [(x, ii >= D["n"] // 2) for x, ii in r]
                if rs:
                    print(f"   {s:>5}: {len(rs):3d} ops · ganadoras {100 * sum(1 for x in rs if x > 0) / len(rs):4.0f} % · promedio {np.mean(rs):+.2f} R · total {np.sum(rs):+.1f} R")
            rs = [x for x, _ in tot]
            if rs:
                h1 = [x for x, hh in tot if not hh] or [0]; h2 = [x for x, hh in tot if hh] or [0]
                print(f"   TODOS: {len(rs):3d} ops · ganadoras {100 * sum(1 for x in rs if x > 0) / len(rs):4.0f} % · promedio {np.mean(rs):+.2f} R"
                      f" (1ª mitad {np.mean(h1):+.2f} · 2ª {np.mean(h2):+.2f})")
