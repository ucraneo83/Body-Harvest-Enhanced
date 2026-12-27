#!/usr/bin/env python3
"""How fast the aim moves beside and on an alien (scene TEST_AIM).   aim_report.py [-v] REFERENCE_steps.csv FILE_steps.csv...
The speed of a step depends on the stick and on how long it is held, so each step is compared with the same step of the reference."""
import csv, sys
NAMES = {0: "foot, left/right, stick 25", 1: "foot, left/right, 35", 2: "foot, left/right, full", 3: "foot, left/right, full with A",
         4: "foot, up, 25", 5: "foot, up, full", 6: "foot, left/right, 35, option off", 7: "foot, up, 35, human",
         10: "vehicle, left/right, 25", 11: "vehicle, left/right, full", 12: "vehicle, up, 45", 13: "vehicle, up, full",
         **{14 + i: f"gun, left/right, stick {s}" for i, s in enumerate((20, 40, 60, 80))}, **{18 + i: f"gun, up, stick {s}" for i, s in enumerate((20, 40, 60, 80))}}
wrap = lambda a: (a + 32768) % 65536 - 32768
def load(f):
    rows = list(csv.DictReader(open(f))); parts = {}
    for part, name in NAMES.items():
        g = [r for r in rows if int(r["part"]) == part]; up = " up" in name
        ang = [(int(r["vehicles"]) >> 16 if up else int(r["vehicles"]) & 0xFFFF) for r in g]
        seen = [(int(r["aliens"]) >> 16) & 0xFF if (int(r["aliens"]) >> 24) & 0xFF in (7, 8) else 0 for r in g]
        parts[part] = [abs(wrap(ang[i + 1] - ang[i])) * 360 / 65536 * 20 for i in range(len(g) - 1)], seen, g
    return parts
med = lambda v: sorted(v)[len(v) // 2] if v else None
files = [a for a in sys.argv[1:] if a != "-v"]; ref = load(files[0])
for f in files:
    print(f"{f}: degrees/s (20 steps/s), and share of the reference's speed"); mine = load(f)
    for part, name in NAMES.items():
        speed, seen, g = mine[part]; base = ref[part][0]; out = []
        for want in (0, 1):
            use = [i for i in range(15, min(len(speed), len(base))) if speed[i] and base[i] and (seen[i] == 0 if not want else seen[i] == 1 if part == 7 else seen[i] > 1)]
            out.append(f"{med([speed[i] for i in use]):6.1f} {med([speed[i] / base[i] for i in use]) * 100:4.0f}% ({len(use):2d} steps)" if use else "   -                  ")
        print(f"  {name:34s} beside {out[0]}   on it {out[1]}   vehicle type {g[-1]['type'] if g else '-'}, options {int(g[-1]['aliens']) & 0xFFFF if g else 0:x}")
        if "-v" in sys.argv: print("   ", " ".join(f"{s:.0f}{'*' if h else ''}" for s, h in zip(speed, seen)))
