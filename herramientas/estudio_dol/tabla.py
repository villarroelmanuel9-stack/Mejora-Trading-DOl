"""Tabla principal del estudio: cuando un DOL APARECE (primera vez que pasa el filtro), ¿se toca en 4 h?

Uso:  python tabla.py cands.csv     (cands.csv lo genera:  python estudio.py .)
"""
import csv, sys
from collections import defaultdict

rows = list(csv.DictReader(open(sys.argv[1])))
for r in rows:
    r["datr"] = float(r["datr"]); r["dpx"] = float(r["dpx"]); r["aln"] = int(r["aln"]); r["agn"] = int(r["agn"]); r["i"] = int(r["i"])
days = defaultdict(set)
syms = sorted({r["sym"] for r in rows})
mid = {s: sorted(r["i"] for r in rows if r["sym"] == s)[len([r for r in rows if r["sym"] == s]) // 2] for s in syms}


def show(label, gate, H="240"):
    first = {}
    for r in rows:
        if r["hit" + H] == "" or not gate(r):
            continue
        k = (r["sym"], r["lid"])
        if k not in first or r["i"] < first[k]["i"]:
            first[k] = r
    fq = list(first.values())
    if not fq:
        print(f"{label:<52} sin casos"); return
    by = defaultdict(lambda: [0, 0]); hv = defaultdict(lambda: [0, 0])
    for r in fq:
        by[r["sym"]][0] += int(r["hit" + H]); by[r["sym"]][1] += 1
        hf = 1 if r["i"] < mid[r["sym"]] else 2
        hv[hf][0] += int(r["hit" + H]); hv[hf][1] += 1
    tot = sum(int(r["hit" + H]) for r in fq)
    det = "  ".join(f"{k} {100 * v[0] / v[1]:.0f}% ({v[1]})" for k, v in sorted(by.items()))
    hal = "  ".join(f"{'1ª' if k == 1 else '2ª'} {100 * v[0] / v[1]:.0f}%" for k, v in sorted(hv.items()))
    print(f"{label:<52} {100 * tot / len(fq):5.1f} %  n {len(fq):4d}   [{det}]  [{hal}]")


A3 = lambda r: r["aln"] == 3
for H, hl in (("240", "4 h"), ("480", "8 h")):
    print(f"\nCuando el DOL aparece, ¿se toca en {hl}? (todos los activos)")
    for lo, hi in ((0.5, 0.75), (0.75, 1.0), (1.0, 1.5), (1.0, 2.0), (2.0, 3.0)):
        show(f"{lo}-{hi} ATR · 15m+1H+4H a favor", lambda r, a=lo, b=hi: a <= r["datr"] < b and A3(r), H)
    show("0,5-0,75 ATR · sin filtro de sesgo", lambda r: 0.5 <= r["datr"] < 0.75, H)
    print(f"Oro en dólares de distancia (0,01 lote: 1 USD por cada 1,00 de precio), {hl}:")
    for lo, hi in ((5, 10), (10, 15), (10, 20), (15, 20), (20, 30)):
        show(f"oro {lo}-{hi} USD · 15m+1H+4H a favor", lambda r, a=lo, b=hi: r["sym"] == "GOLD" and a <= r["dpx"] < b and A3(r), H)
