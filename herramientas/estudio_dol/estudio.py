"""DOL touch-rate study on 1-minute data (Yahoo futures / BTC).

For every evaluation time (every 5 min) it lists the resting liquidity the indicator uses
(PDH/PDL, completed session highs/lows, unswept 15m / 1H swings, equal highs/lows),
and records whether price touches each level within 60 / 120 / 240 minutes, with features:
distance in 15m-ATR, theoretical touch probability (reflection principle on 1m volatility),
15m / 1H / 4H structure bias alignment, killzone, level type, nearest-on-side.
Output: a CSV per symbol for the analysis step.
"""
import json, math, sys, csv
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import numpy as np

ET = ZoneInfo("America/New_York")
HS = (60, 120, 240, 480)


def load(path):
    a = np.array(json.load(open(path)), dtype=float)
    return a[:, 0].astype(np.int64), a[:, 1], a[:, 2], a[:, 3], a[:, 4]


def resample(t, o, h, l, c, minutes):
    """Clock-aligned bars. Returns arrays + for each 1m bar the index of the LAST COMPLETED htf bar."""
    key = t // (minutes * 60)
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
    ends = np.r_[starts[1:], len(t)]
    H = np.array([h[s:e].max() for s, e in zip(starts, ends)])
    L = np.array([l[s:e].min() for s, e in zip(starts, ends)])
    C = np.array([c[e - 1] for e in ends])
    O = np.array([o[s] for s in starts])
    grp = np.repeat(np.arange(len(starts)), ends - starts)
    # htf bar g is complete once a 1m bar of group g+1 exists → for 1m bar i in group g, last completed = g-1
    last_done = grp - 1
    return O, H, L, C, starts, last_done


def atr(H, L, C, n=14):
    tr = np.maximum(H - L, np.maximum(abs(H - np.r_[C[0], C[:-1]]), abs(L - np.r_[C[0], C[:-1]])))
    out = np.full(len(tr), np.nan)
    for i in range(len(tr)):
        if i >= n - 1:
            out[i] = tr[i - n + 1:i + 1].mean()
    return out


def pivots(H, L, n=3):
    ph, pl = [], []
    for j in range(n, len(H) - n):
        if H[j] == H[j - n:j + n + 1].max():
            ph.append(j)
        if L[j] == L[j - n:j + n + 1].min():
            pl.append(j)
    return ph, pl


def struct_bias(H, L, C, n=3):
    """Body-close break of the last confirmed swing → +1 / -1 (like the indicator's f_bias)."""
    bias = np.zeros(len(C), dtype=int)
    sh = sl = None
    b = 0
    for j in range(len(C)):
        k = j - n
        if k >= n:
            if H[k] == H[k - n:k + n + 1].max():
                sh = H[k]
            if L[k] == L[k - n:k + n + 1].min():
                sl = L[k]
        if sh is not None and C[j] > sh:
            b, sh = 1, None
        if sl is not None and C[j] < sl:
            b, sl = -1, None
        bias[j] = b
    return bias


def run(sym_path, sym, crypto=False):
    t, o, h, l, c = load(sym_path)
    n = len(t)
    et = [datetime.fromtimestamp(x, timezone.utc).astimezone(ET) for x in t]
    etmin = np.array([d.hour * 60 + d.minute for d in et])
    # trading day id
    if crypto:
        day = np.array([datetime.fromtimestamp(x, timezone.utc).date().toordinal() for x in t])
    else:
        day = np.array([(d + timedelta(hours=6)).date().toordinal() for d in et])
    # htf bars
    O15, H15, L15, C15, s15, d15 = resample(t, o, h, l, c, 15)
    O60, H60, L60, C60, s60, d60 = resample(t, o, h, l, c, 60)
    O240, H240, L240, C240, s240, d240 = resample(t, o, h, l, c, 240)
    atr15 = atr(H15, L15, C15)
    b15, b60, b240 = struct_bias(H15, L15, C15), struct_bias(H60, L60, C60), struct_bias(H240, L240, C240)
    # 1m volatility (std of close changes over last 200 bars)
    dc = np.r_[0.0, np.diff(c)]
    gap = np.r_[False, np.diff(t) > 300]
    dc[gap] = 0.0
    sig = np.full(n, np.nan)
    cs = np.cumsum(dc); cs2 = np.cumsum(dc * dc)
    for i in range(200, n):
        m = (cs[i] - cs[i - 200]) / 200.0
        v = (cs2[i] - cs2[i - 200]) / 200.0 - m * m
        sig[i] = math.sqrt(max(v, 0.0))
    # forward extremes (next H bars, starting next bar) + gap check
    fmax, fmin, fok = {}, {}, {}
    for Hh in HS:
        fm = np.full(n, np.nan); fn = np.full(n, np.nan); ok = np.zeros(n, bool)
        from numpy.lib.stride_tricks import sliding_window_view as sw
        if n > Hh + 1:
            wh = sw(h[1:], Hh); wl = sw(l[1:], Hh)
            m = len(wh)
            fm[:m] = wh.max(axis=1); fn[:m] = wl.min(axis=1)
            span = np.full(n, 10 ** 9); span[:n - Hh] = t[Hh:] - t[:n - Hh]
            ok = span <= (Hh + 45) * 60
        fmax[Hh], fmin[Hh], fok[Hh] = fm, fn, ok
    # ── liquidity levels: (price, side, type, born_idx) ; swept index computed from 1m data
    levels = []
    # swings on 15m and 60m
    for (H_, L_, starts, tag) in ((H15, L15, s15, "SW15"), (H60, L60, s60, "SW60")):
        ph, pl = pivots(H_, L_)
        for j in ph:
            if j + 4 < len(starts):
                levels.append((H_[j], 1, tag, starts[j + 4]))
        for j in pl:
            if j + 4 < len(starts):
                levels.append((L_[j], -1, tag, starts[j + 4]))
    # PDH / PDL: born at the first bar of the next trading day, only alive that day
    days = np.unique(day)
    first_idx = {d: int(np.argmax(day == d)) for d in days}
    dh = {d: h[day == d].max() for d in days}
    dl = {d: l[day == d].min() for d in days}
    pdl_levels = []
    for k in range(1, len(days)):
        d0, d1 = days[k - 1], days[k]
        pdl_levels.append((dh[d0], 1, "PDH", first_idx[d1], d1))
        pdl_levels.append((dl[d0], -1, "PDL", first_idx[d1], d1))
    # completed session ranges inside the trading day (ET): Asia 20-24, London 2-5, NY AM 9:30-11
    sess = [("ASIA", 20 * 60, 24 * 60), ("LON", 2 * 60, 5 * 60), ("NYAM", 9 * 60 + 30, 11 * 60)]
    for d in days:
        idx = np.flatnonzero(day == d)
        for name, a, b in sess:
            sel = idx[(etmin[idx] >= a) & (etmin[idx] < b)]
            if len(sel) < 30:
                continue
            born = sel[-1] + 1
            if born < n:
                pdl_levels.append((h[sel].max(), 1, name + "H", born, d))
                pdl_levels.append((l[sel].min(), -1, name + "L", born, d))
    # swept index for every level
    def swept_at(price, side, born):
        if side == 1:
            hit = np.flatnonzero(h[born:] >= price)
        else:
            hit = np.flatnonzero(l[born:] <= price)
        return born + int(hit[0]) if len(hit) else n
    lv = []
    for (p, s, tg, b) in levels:
        lv.append((p, s, tg, b, swept_at(p, s, b), None))
    for (p, s, tg, b, d) in pdl_levels:
        lv.append((p, s, tg, b, swept_at(p, s, b), d))
    P = np.array([x[0] for x in lv]); S = np.array([x[1] for x in lv]); B = np.array([x[3] for x in lv]); W = np.array([x[4] for x in lv])
    T = [x[2] for x in lv]; DD = [x[5] for x in lv]
    rows = []
    for i in range(300, n - 1, 5):
        a15 = atr15[d15[i]] if d15[i] >= 0 else np.nan
        if not np.isfinite(a15) or a15 <= 0 or not np.isfinite(sig[i]) or sig[i] <= 0:
            continue
        alive = np.flatnonzero((B <= i) & (W > i) & ((i - B) <= 2880))
        if len(alive) == 0:
            continue
        px = c[i]
        cand = []
        for j in alive:
            if DD[j] is not None and DD[j] != day[i]:
                continue                                   # day / session levels only live during their day
            side = S[j]
            if (side == 1 and P[j] <= px) or (side == -1 and P[j] >= px):
                continue
            dist = abs(P[j] - px)
            datr = dist / a15
            if datr > 12:
                continue
            cand.append((datr, j, dist))
        if not cand:
            continue
        # equal highs / lows among alive swings (tolerance 0.1 ATR15)
        for side in (1, -1):
            cs_ = sorted([x for x in cand if S[x[1]] == side], key=lambda x: x[0])
            for rank, (datr, j, dist) in enumerate(cs_):
                eq = any(k != j and S[k] == side and abs(P[k] - P[j]) <= 0.1 * a15 for _, k, _ in cs_)
                g = (b15[d15[i]] if d15[i] >= 0 else 0, b60[d60[i]] if d60[i] >= 0 else 0, b240[d240[i]] if d240[i] >= 0 else 0)
                al = sum(1 for x in g if x == side)
                agst = sum(1 for x in g if x == -side)
                em = etmin[i]
                kz = (120 <= em < 300) or (500 <= em < 660) or (810 <= em < 960)
                pot = {}
                for Hh in HS:
                    zz = dist / (sig[i] * math.sqrt(Hh))
                    pot[Hh] = min(1.0, 2.0 * (1.0 - 0.5 * (1.0 + math.erf(zz / math.sqrt(2.0)))))
                out = {}
                for Hh in HS:
                    if not fok[Hh][i]:
                        out[Hh] = ""
                    else:
                        out[Hh] = int(fmax[Hh][i] >= P[j]) if side == 1 else int(fmin[Hh][i] <= P[j])
                mom15 = (c[i] - c[max(0, i - 15)]) * side / a15
                mom30 = (c[i] - c[max(0, i - 30)]) * side / a15
                oppsw = int(np.any((S == -side) & (W > i - 60) & (W <= i) & (B < W)))
                rows.append([sym, i, int(j), side, T[j], round(mom15, 3), round(mom30, 3), oppsw, round(datr, 3), rank, int(eq), g[0] == side, g[1] == side, g[2] == side, al, agst,
                             int(kz), em, round(pot[60], 4), round(pot[120], 4), round(pot[240], 4), out[60], out[120], out[240], out[480],
                             round(dist, 4), round(a15, 4)])
    return rows


if __name__ == "__main__":
    base = sys.argv[1]
    allrows = []
    for f, s, cr in (("GCF.json", "GOLD", False), ("NQF.json", "NQ", False), ("BTCUSD.json", "BTC", True)):
        r = run(f"{base}/data/{f}", s, cr)
        print(s, len(r), "candidates")
        allrows += r
    with open(f"{base}/cands.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sym", "i", "lid", "side", "type", "mom15", "mom30", "oppsw", "datr", "rank", "eq", "al15", "al60", "al240", "aln", "agn", "kz", "etmin",
                    "pot60", "pot120", "pot240", "hit60", "hit120", "hit240", "hit480", "dpx", "atr15"])
        w.writerows(allrows)
    print("total", len(allrows))
