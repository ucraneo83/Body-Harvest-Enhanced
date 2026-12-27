#!/usr/bin/env python3
"""Compare the step logs of two builds: era_report.py ORIGINAL_PREFIX ENHANCED_PREFIX"""
import csv, statistics as st, sys
MS = 46875.0
def load(p, kind): return [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(f"{p}_{kind}.csv"))]
a, b = (load(p, "steps") for p in sys.argv[1:3]); va, vb = (load(p, "vi") for p in sys.argv[1:3])
for p in sys.argv[1:3]: print(open(p + "_era.txt").read().strip())
n = min(len(a), len(b)) - 1; firsts = {}  # the last entry may still be in the CPU cache
for k in ("mode", "part", "type", "x", "y", "z", "direction", "vehicles", "aliens", "buildings"):
    firsts[k] = next((i for i in range(n) if a[i][k] != b[i][k]), None)
bad = [f"{k} at step {v}" for k, v in firsts.items() if v is not None]
print(f"gameplay: {n} steps compared, " + ("IDENTICAL (player, vehicles, aliens, building shapes)" if not bad else "first differences: " + ", ".join(bad)))
def rate(v, lo, hi):
    w = [x for x in v if lo <= x["step"] < hi]
    if len(w) < 60: return 0, 0
    s = (w[-1]["vi"] - w[0]["vi"]) / 60
    return (w[-1]["step"] - w[0]["step"]) / s, sum(1 for i in range(1, len(w)) if w[i]["origin"] != w[i-1]["origin"]) / s
print(f"{'part':22s} {'steps':>5s} | {'original: CPU med':>17s} {'max':>5s} {'>50':>4s} {'steps/s':>7s} {'pics/s':>6s} | {'enhanced: CPU med':>17s} {'max':>5s} {'>50':>4s} {'steps/s':>7s} {'pics/s':>6s} {'RCP max':>7s}")
names = {0: "on foot", 1: "boarding", 2: "driving", 3: "on foot again", 4: "sky fades"}
i = 0
while i < n:
    if b[i]["mode"] != 1: i += 1; continue
    key = (b[i]["part"], b[i]["type"] if b[i]["part"] == 2 else 0); j = i
    while j < n and b[j]["mode"] == 1 and (b[j]["part"], b[j]["type"] if b[j]["part"] == 2 else 0) == key: j += 1
    if key[0] in (0, 2, 4) and j - i >= 20:
        out = f"{names[key[0]] + (f' type {key[1]:x}' if key[0] == 2 else ''):22s} {j-i:5d}"
        for s, v in ((a, va), (b, vb)):
            c = [x["cpu"] / MS for x in s[i+1:j+1] if x["cpu"]]; r, p = rate(v, i, j)
            out += f" | {st.median(c):17.1f} {max(c):5.1f} {sum(x > 50 for x in c):4d} {r:7.1f} {p:6.1f}"
        rc = [x["rcp"] / MS for x in vb if i <= x["step"] < j]
        print(out + f" {max(rc) if rc else 0:7.1f}")
    i = j
print(f"pictures skipped {vb[-1]['skips']}, camera cuts {vb[-1]['cuts']}")
