#!/usr/bin/env python3
"""Stack screenshots: pngpairs.py OUT.png A1.png B1.png [A2.png B2.png ...] (A left, B right)"""
import sys, png
def rd(p):
    w, h, rows, _ = png.Reader(p).asRGB8(); return w, h, [bytes(r) for r in rows]
out = []; f = sys.argv[2:]
for a, b in zip(f[::2], f[1::2]):
    (w, h, x), (_, _, y) = rd(a), rd(b)
    out += [p + q for p, q in zip(x, y)]
    print(a.split("/")[-1], "vs", b.split("/")[-1], "identical" if x == y else "different")
png.from_array(out, "RGB").save(sys.argv[1])
