#!/usr/bin/env python3
"""Markdown summary of the era tests: era_table.py DIR LEVEL..."""
import csv, statistics as st, sys
MS = 46875.0; N = {1: "Greece", 2: "Java", 3: "America", 4: "Siberia", 5: "The Comet"}
L = lambda p: [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(p))]
print("| Era | Steps compared | Different | Vehicle types | CPU per step, original | CPU per step, enhanced | Steps over 50 ms | Pictures/s |")
print("|---|---:|---:|---:|---:|---:|---:|---:|")
tot = [0, 0, 0, 0, 0]
for n in map(int, sys.argv[2:]):
    a, b = (L(f"{sys.argv[1]}/{k}-{n}_steps.csv") for k in ("orig", "enh")); m = min(len(a), len(b)) - 1
    keys = [k for k in a[0] if k not in ("cpu", "step")]
    diff = sum(any(a[i][k] != b[i][k] for k in keys) for i in range(m))
    play = [i for i in range(1, m) if a[i]["mode"] == 1]
    c = [[s[i]["cpu"] / MS for i in play] for s in (a, b)]; over = [sum(x > 50 for x in v) for v in c]
    pics = []
    for k in ("orig", "enh"):
        v = L(f"{sys.argv[1]}/{k}-{n}_vi.csv"); s = set(play); w = [i for i in range(1, len(v)) if v[i]["step"] in s]
        pics.append(sum(v[i]["origin"] != v[i-1]["origin"] for i in w) / (len(w) / 60))
    types = len({x["type"] for x in b if x["part"] == 2 and x["type"]})
    print(f"| {N[n]} | {m} | {diff} | {types} | {st.mean(c[0]):.1f} ms | {st.mean(c[1]):.1f} ms | {over[0]} → {over[1]} | {pics[0]:.1f} → {pics[1]:.1f} |")
    tot = [tot[0] + m, tot[1] + diff, tot[2] + types, tot[3] + over[0], tot[4] + over[1]]
print(f"| **Total** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | | | **{tot[3]} → {tot[4]}** | |")
