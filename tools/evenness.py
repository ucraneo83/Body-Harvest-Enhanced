#!/usr/bin/env python3
"""How evenly the view pans: evenness.py x0,y0,x1,y1 PREFIX...   (PREFIX_b00.png ... from the motion test)
For each new picture, finds the horizontal shift that best lines a region up with the previous picture."""
import csv, glob, sys
import numpy as np, png
box = list(map(int, sys.argv[1].split(",")))
def load(p):
    w, h, rows, _ = png.Reader(p).asRGB8()
    a = np.array([bytearray(r) for r in rows], dtype=float).reshape(h, w, 3).sum(2)
    return a
def shift(a, b):
    x0, y0, x1, y1 = box; R = 40
    ref = b[y0:y1, x0:x1]; e = []
    for d in range(-R, R + 1):
        e.append(np.abs(a[y0:y1, x0 + d:x1 + d] - ref).mean())
    i = int(np.argmin(e))
    if 0 < i < 2 * R:
        l, c, r = e[i-1], e[i], e[i+1]
        i += 0.5 * (l - r) / (l - 2 * c + r + 1e-9)
    return (i - R) / 2  # screenshots are 640 wide for a 320 wide picture
for pre in sys.argv[2:]:
    f = sorted(glob.glob(pre + "_b*.png")); im = [load(p) for p in f]
    s = [shift(im[i-1], im[i]) for i in range(1, len(im))]
    new = [round(x, 1) for x in s]
    moves = [x for x in s if abs(x) > 0.3]
    print(f"{pre.split('/')[-1]:14s} shift per refresh, pixels: {' '.join(f'{x:g}' for x in new)}")
    m = np.array(moves[1:-1])
    print(f"{'':14s} pictures that moved {len(moves)}, step mean {m.mean():.2f}, spread (std) {m.std():.2f}")
