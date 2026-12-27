#!/usr/bin/env python3
"""Differences between two memory watches: watch_report.py DIR KIND KIND..."""
import sys
STRIDE = {"alienInstances": 0x50, "vehicleInstances": 0x9C}
def load(p):
    r = {}
    for line in open(p):
        s, n, h = line.split(); r[(int(s), n)] = bytes.fromhex(h)
    return r
d = sys.argv[1]; ref = load(f"{d}/{sys.argv[2]}_watch.txt")
for k in sys.argv[3:]:
    o = load(f"{d}/{k}_watch.txt"); print(f"--- {sys.argv[2]} / {k}")
    for (s, n) in sorted(ref):
        x, y = ref[(s, n)], o.get((s, n))
        if y is None or x == y: continue
        st = STRIDE.get(n, 0x20); rows = [i for i in range(0, len(x), st) if x[i:i+st] != y[i:i+st]]
        print(f"step {s} {n}: {len(rows)} of {len(x)//st} records differ")
        for i in rows[:6]: print(f"    #{i//st} (+{i:x}): " + " ".join(f"+{j:02x}:{x[i+j:i+j+2].hex()}/{y[i+j:i+j+2].hex()}" for j in range(0, st, 2) if x[i+j:i+j+2] != y[i+j:i+j+2])[:260])
