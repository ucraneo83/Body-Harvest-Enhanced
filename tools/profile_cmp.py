#!/usr/bin/env python3
"""Compare two CPU profiles (ares *_functions.csv): profile_cmp.py BEFORE AFTER [N]"""
import csv, sys
def load(p):
    rows = list(csv.DictReader(open(p)))
    k = {c.lower(): c for c in rows[0]}
    name = next(k[c] for c in k if c in ("function", "name"))
    ex = next(k[c] for c in k if "excl" in c and "us" in c and "%" not in c)
    calls = next(k[c] for c in k if "calls" in c)
    d = {}
    for r in rows:
        e, c = d.get(r[name], (0, 0))
        d[r[name]] = (e + float(r[ex]), c + float(r[calls]))
    return d
a, b = load(sys.argv[1]), load(sys.argv[2])
idle = "__osEnqueueAndYield"
for n, d in (("before", a), ("after", b)):
    t = sum(v[0] for v in d.values())
    print(f"{n:6s} total {t/1000:6.2f} ms/frame, idle {d[idle][0]/1000:6.2f}, work {(t-d[idle][0])/1000:6.2f}")
diff = sorted(((b.get(k, (0, 0))[0] - a.get(k, (0, 0))[0], k) for k in a.keys() | b.keys() if k != idle), key=lambda x: -abs(x[0]))
print(f"{'function':34s} {'before us':>10s} {'after us':>10s} {'change':>9s}  calls/frame")
for d, k in diff[:int(sys.argv[3]) if len(sys.argv) > 3 else 20]:
    x, y = a.get(k, (0, 0)), b.get(k, (0, 0))
    print(f"{k:34s} {x[0]:10.1f} {y[0]:10.1f} {d:9.1f}  {x[1]:.1f} -> {y[1]:.1f}")
