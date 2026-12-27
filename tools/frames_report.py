#!/usr/bin/env python3
"""Summarise *_frames.csv files made by benchmarks/frames.js. First file is the reference."""
import csv, statistics as st, sys
MS = 46875.0
ref = None
print(f"{'build':18s} {'frames':>6s} {'fps':>6s} | {'CPU med':>8s} {'mean':>6s} {'p95':>6s} {'max':>6s} | {'GFX med':>8s} {'p95':>6s} {'max':>6s}   ms")
for p in sys.argv[1:]:
    r = [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(p))][2:]
    c = sorted(x["prep"] / MS for x in r); g = sorted(x["gfx"] / MS for x in r)
    q = lambda a, f: a[min(len(a) - 1, int(len(a) * f))]
    fps = (r[-1]["tick"] - r[0]["tick"]) / ((r[-1]["vi"] - r[0]["vi"]) / 60)
    m = st.mean(c); ref = ref or m
    print(f"{p.split('/')[-1][:-11]:18s} {len(r):6d} {fps:6.2f} | {st.median(c):8.2f} {m:6.2f} {q(c,.95):6.2f} {c[-1]:6.2f} | {st.median(g):8.2f} {q(g,.95):6.2f} {g[-1]:6.2f}   CPU mean {m-ref:+.2f}")
