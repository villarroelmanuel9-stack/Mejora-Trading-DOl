"""Backtest of the continuation entry toward a 'Sí o sí' DOL.

Active DOL: an unswept level (PDH/PDL, session H/L, 15m / 1H swing) with 15m, 1H and 4H structure in its direction,
inside the band [max(0.5 ATR15, minPx), max(1.0 ATR15, 2·minPx)] (gold minPx = 10 USD; Nasdaq / BTC 0).
Kept until touched, until fewer than 2 timeframes agree, or 480 bars.
Entry: price sweeps the last 1m swing AGAINST the DOL (pivot len 2), then within 20 bars a candle closes back through it,
in the DOL direction, beyond the last 1m swing on the other side (MSS), inside a killzone, with RR ≥ 1.5 to the DOL.
SL = sweep extreme ∓ 0.1 ATR15. Exit: TP (DOL) or SL (same bar → loss) or 480 bars (close, in R).
"""
import sys, math
import numpy as np
sys.path.insert(0, ".")
import estudio as S
from datetime import datetime, timezone, timedelta


def run(path, sym, crypto, minusd, use_pd):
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
    # levels (same as the study)
    lv = []
    for (H_, L_, starts, tag) in ((H15, L15, s15, "SW15"), (H60, L60, s60, "SW60")):
        ph, pl = S.pivots(H_, L_)
        for j in ph:
            if j + 4 < len(starts):
                lv.append((H_[j], 1, starts[j + 4], None))
        for j in pl:
            if j + 4 < len(starts):
                lv.append((L_[j], -1, starts[j + 4], None))
    days = np.unique(day)
    first_idx = {d: int(np.argmax(day == d)) for d in days}
    for k in range(1, len(days)):
        d0, d1 = days[k - 1], days[k]
        lv.append((h[day == d0].max(), 1, first_idx[d1], d1))
        lv.append((l[day == d0].min(), -1, first_idx[d1], d1))
    for d in days:
        idx = np.flatnonzero(day == d)
        for a, b in ((20 * 60, 24 * 60), (2 * 60, 5 * 60), (9 * 60 + 30, 11 * 60)):
            sel = idx[(etmin[idx] >= a) & (etmin[idx] < b)]
            if len(sel) >= 30 and sel[-1] + 1 < n:
                lv.append((h[sel].max(), 1, sel[-1] + 1, d))
                lv.append((l[sel].min(), -1, sel[-1] + 1, d))
    P = np.array([x[0] for x in lv]); SD = np.array([x[1] for x in lv]); B = np.array([x[2] for x in lv]); DD = [x[3] for x in lv]
    W = np.empty(len(lv), dtype=np.int64)
    for k in range(len(lv)):
        hit = np.flatnonzero(h[B[k]:] >= P[k]) if SD[k] == 1 else np.flatnonzero(l[B[k]:] <= P[k])
        W[k] = B[k] + int(hit[0]) if len(hit) else n
    # 1m micro swings (len 2), known 2 bars later
    mH = np.full(n, np.nan); mL = np.full(n, np.nan)
    lastH = lastL = np.nan
    for i in range(n):
        k = i - 2
        if k >= 2:
            if h[k] == h[k - 2:k + 3].max():
                lastH = h[k]
            if l[k] == l[k - 2:k + 3].min():
                lastL = l[k]
        mH[i], mL[i] = lastH, lastL
    # 2-day range mid for premium / discount
    trades = []
    act = None          # (level, dir, since)
    arm = None          # dict
    pos = None
    for i in range(300, n):
        a15 = atr15[d15[i]] if d15[i] >= 0 else np.nan
        if not np.isfinite(a15):
            continue
        g = (b15[d15[i]] if d15[i] >= 0 else 0, b60[d60[i]] if d60[i] >= 0 else 0, b240[d240[i]] if d240[i] >= 0 else 0)
        # manage open trade
        if pos is not None:
            dirn, ent, sl, tp, risk, bi = pos
            hitTP = h[i] >= tp if dirn == 1 else l[i] <= tp
            hitSL = l[i] <= sl if dirn == 1 else h[i] >= sl
            if hitSL:
                trades.append((-1.0, sym)); pos = None
            elif hitTP:
                trades.append(((tp - ent) * dirn / risk, sym)); pos = None
            elif i - bi >= 480 or (t[i] - t[i - 1]) > 3600:
                trades.append(((c[i] - ent) * dirn / risk, sym)); pos = None
        # active DOL
        if act is not None:
            lvl, dirn, since = act
            touched = h[i] >= lvl if dirn == 1 else l[i] <= lvl
            agree = sum(1 for x in g if x == dirn)
            if touched or agree < 2 or i - since > 480:
                act = None
        if act is None:
            lo_ = max(0.5 * a15, minusd)
            hi_ = max(1.0 * a15, 2 * minusd)
            best = None
            for side in (1, -1):
                if not all(x == side for x in g):
                    continue
                m = (B <= i) & (W > i) & (SD == side) & ((i - B) <= 2880)
                for k in np.flatnonzero(m):
                    if DD[k] is not None and DD[k] != day[i]:
                        continue
                    dist = (P[k] - c[i]) * side
                    if lo_ <= dist <= hi_ and (best is None or dist < best[0]):
                        best = (dist, P[k], side)
            if best:
                act = (best[1], best[2], i)
        if pos is not None or act is None:
            arm = None if act is None else arm
            continue
        lvl, dirn, _ = act
        # arm: sweep of the last 1m swing against the DOL
        if arm is None or arm["dir"] != dirn:
            sw = mL[i - 1] if dirn == 1 else mH[i - 1]
            if np.isfinite(sw) and ((dirn == 1 and l[i] < sw) or (dirn == -1 and h[i] > sw)):
                hi2 = h[max(0, i - 2880):i].max(); lo2 = l[max(0, i - 2880):i].min(); mid = (hi2 + lo2) / 2
                arm = {"dir": dirn, "lvl": sw, "ext": l[i] if dirn == 1 else h[i], "bar": i,
                       "mss": mH[i - 1] if dirn == 1 else mL[i - 1], "pd": (l[i] < mid) if dirn == 1 else (h[i] > mid)}
                continue
        if arm is not None:
            arm["ext"] = min(arm["ext"], l[i]) if dirn == 1 else max(arm["ext"], h[i])
            em = etmin[i]
            kz = (120 <= em < 300) or (500 <= em < 660) or (810 <= em < 900)
            candle = (c[i] > arm["lvl"] and c[i] > o[i]) if dirn == 1 else (c[i] < arm["lvl"] and c[i] < o[i])
            mss = np.isnan(arm["mss"]) or ((c[i] > arm["mss"]) if dirn == 1 else (c[i] < arm["mss"]))
            sl = arm["ext"] - 0.1 * a15 if dirn == 1 else arm["ext"] + 0.1 * a15
            risk = abs(c[i] - sl)
            rr = abs(lvl - c[i]) / risk if risk > 0 else 0
            if candle and mss and kz and rr >= 1.5 and (not use_pd or arm["pd"]) and (lvl - c[i]) * dirn > 0:
                pos = (dirn, c[i], sl, lvl, risk, i)
                arm = None
            elif i - arm["bar"] >= 20:
                arm = None
    return trades


if __name__ == "__main__":
    for use_pd in (True, False):
        allt = []
        for f, s, cr, mu in (("GCF.json", "GOLD", False, 10.0), ("NQF.json", "NQ", False, 0.0), ("BTCUSD.json", "BTC", True, 0.0)):
            allt += run(f"data/{f}", s, cr, mu, use_pd)
        print(f"\nFiltro premium/discount: {'sí' if use_pd else 'no'}")
        for s in ("GOLD", "NQ", "BTC", None):
            rs = [r for r, ss in allt if s is None or ss == s]
            if not rs:
                print(f"   {s or 'TODOS'}: sin operaciones"); continue
            wins = sum(1 for r in rs if r > 0)
            print(f"   {s or 'TODOS':>5}: {len(rs):3d} operaciones · ganadoras {100 * wins / len(rs):5.1f} % · "
                  f"promedio {np.mean(rs):+.2f} R · total {np.sum(rs):+.1f} R")
