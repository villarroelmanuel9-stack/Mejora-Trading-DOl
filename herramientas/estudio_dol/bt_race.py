"""Race test: enter when a 'Sí o sí' DOL appears (market, at the close of that bar), TP = DOL (distance d),
SL = k·d on the other side. Outcome: TP first (+1/k R), SL first (−1 R), same bar → loss, or 480 bars → close (in R).
Also with entry only inside killzones, and per asset / half of the period."""
import sys
import numpy as np
sys.path.insert(0, ".")
import estudio as S
from datetime import datetime, timezone, timedelta


def dol_events(path, sym, crypto, minusd):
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
    ev = []
    act = None
    mid_i = n // 2
    for i in range(300, n - 1):
        a15 = atr15[d15[i]] if d15[i] >= 0 else np.nan
        if not np.isfinite(a15):
            continue
        g = (b15[d15[i]] if d15[i] >= 0 else 0, b60[d60[i]] if d60[i] >= 0 else 0, b240[d240[i]] if d240[i] >= 0 else 0)
        if act is not None:
            lvl, dirn, since = act
            if (h[i] >= lvl if dirn == 1 else l[i] <= lvl) or sum(1 for x in g if x == dirn) < 2 or i - since > 480:
                act = None
        if act is None:
            lo_, hi_ = max(0.5 * a15, minusd), max(1.0 * a15, 2 * minusd)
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
                em = etmin[i]
                kz = (120 <= em < 300) or (500 <= em < 660) or (810 <= em < 900)
                ev.append((i, best[2], c[i], best[1], best[0], kz, i >= mid_i))
    return (t, o, h, l, c), ev


def race(data, ev, k, kz_only=False):
    t, o, h, l, c = data
    n = len(c)
    out = []
    for (i, dirn, ent, tp, d, kz, half2) in ev:
        if kz_only and not kz:
            continue
        sl = ent - dirn * k * d
        res = None
        for j in range(i + 1, min(n, i + 481)):
            if t[j] - t[j - 1] > 3600:
                res = (c[j - 1] - ent) * dirn / (k * d); break
            hitS = l[j] <= sl if dirn == 1 else h[j] >= sl
            hitT = h[j] >= tp if dirn == 1 else l[j] <= tp
            if hitS:
                res = -1.0; break
            if hitT:
                res = 1.0 / k; break
        if res is None:
            j = min(n - 1, i + 480)
            res = (c[j] - ent) * dirn / (k * d)
        out.append((res, half2))
    return out


if __name__ == "__main__":
    sets = [("GCF.json", "GOLD", False, 10.0), ("NQF.json", "NQ", False, 0.0), ("BTCUSD.json", "BTC", True, 0.0)]
    cache = {s: dol_events(f"data/{f}", s, cr, mu) for f, s, cr, mu in sets}
    for kz_only in (False, True):
        print(f"\nEntrar cuando aparece el DOL 'Sí o sí' · {'solo en killzone' if kz_only else 'a cualquier hora'} · TP = DOL, SL = k × distancia")
        for k in (0.5, 1.0, 1.5, 2.0):
            line = f"   SL {k:.1f}× (RR {1 / k:.2f}): "
            tot = []
            for s in ("GOLD", "NQ", "BTC"):
                data, ev = cache[s]
                r = race(data, ev, k, kz_only)
                tot += r
                rs = [x for x, _ in r]
                if rs:
                    line += f"{s} {len(rs)} ops {100 * sum(1 for x in rs if x > 0) / len(rs):.0f}% gana {np.mean(rs):+.2f}R · "
            rs = [x for x, _ in tot]
            h1 = [x for x, hh in tot if not hh]; h2 = [x for x, hh in tot if hh]
            line += f"TODOS {len(rs)} ops {100 * sum(1 for x in rs if x > 0) / len(rs):.0f}% {np.mean(rs):+.3f}R (1ª {np.mean(h1):+.2f} · 2ª {np.mean(h2):+.2f})"
            print(line)
