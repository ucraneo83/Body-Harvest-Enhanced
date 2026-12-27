#!/usr/bin/env python3
"""Results of tools/response.sh: response_report.py DIR NAME..."""
import csv, itertools, os, sys
from PIL import Image, ImageChops
D = sys.argv[1]
def pic(n, p, i): return Image.open(f"{D}/{n}-{p}_{i:02d}.png").convert("RGB")
for n in sys.argv[2:]:
    if not os.path.exists(f"{D}/{n}--1.csv"): continue
    delays = []; steps = []
    base = list(csv.DictReader(open(f"{D}/{n}--1.csv")))
    for p in range(6):
        first = next((i for i in range(24) if ImageChops.difference(pic(n, p, i), pic(n, -1, i)).getbbox()), None)
        r = list(csv.DictReader(open(f"{D}/{n}-{p}.csv"))); s = next((i for i in range(24) if r[i]["yaw"] != base[i]["yaw"]), None)
        delays.append(None if first is None else first - p + 1); steps.append(None if s is None else s - p + 1)
    ok = [d for d in delays if d is not None]
    print(f"{n}: refreshes from press to first changed picture {delays}, mean {sum(ok)/len(ok):.1f} = {sum(ok)/len(ok)/.06:.0f} ms; to the changed game state {steps}")
for n in sys.argv[2:]:
    rows = list(csv.DictReader(open(f"{D}/{n}-handling.csv"))); wrap = lambda a: (a + 32768) % 65536 - 32768
    print(f"{n}: degrees per second")
    for part, g in itertools.groupby(rows, key=lambda r: r["part"]):
        g = list(g)
        if part == "rest": continue
        f = [int(r["facing"]) for r in g]; y = [int(r["yaw"]) for r in g]; half = len(g) // 2
        turn = lambda v, a, b: sum(wrap(v[i + 1] - v[i]) for i in range(a, b - 1)) * 180 / 32768 / ((b - a - 1) / 60)
        far = sum(((int(g[i+1]["x"]) - int(g[i]["x"])) ** 2 + (int(g[i+1]["z"]) - int(g[i]["z"])) ** 2) ** .5 for i in range(half, len(g) - 1)) / ((len(g) - half) / 60)
        print(f"  {part:18s} player: first second {turn(f, 0, half):7.1f}, second {turn(f, half, len(g)):7.1f}   camera: {turn(y, 0, half):7.1f}, {turn(y, half, len(g)):7.1f}   speed {far:.0f} units/s, mode {g[-1]['mode']}")
