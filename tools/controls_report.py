#!/usr/bin/env python3
"""What R and the C buttons do in each vehicle: controls_report.py DIR/CONTROLS-LEVEL   (logs of tools/scenes.sh, kinds orig and enh)
The step numbers are those of pressControls in src/bhe/testdrive.c."""
import csv, sys
wrap = lambda a: (a + 32768) % 65536 - 32768; deg = lambda a: a * 180 / 32768
def rides(f):
    out, now = [], []
    for r in csv.DictReader(open(f)):
        r = {k: int(v) for k, v in r.items()}
        if r["part"] == 2 and r["type"]: now.append(r)
        elif now: out.append(now); now = []
    return [r for r in out if len(r) > 130]
for kind in ("orig", "enh"):
    print(f"{sys.argv[1].split('/')[-1]} {kind}: degrees turned with R + C-Left (30 steps) | R alone (15) | R + stick right (15): vehicle, gun | R + C-Right (15) | view after letting go of R, two taps, both together")
    for r in rides(f"{sys.argv[1]}-{kind}_steps.csv"):
        f = [wrap(x["buildings"] >> 16) for x in r]; g = [wrap(x["buildings"] & 65535) for x in r]; v = [x["aliens"] >> 16 for x in r]
        turn = lambda s, a, b: deg(sum(wrap(s[i + 1] - s[i]) for i in range(a, b)))
        print(f"  type {r[5]['type']:x}: {turn(f, 31, 61):7.1f} | {turn(f, 61, 76):6.1f} | {turn(f, 76, 91):6.1f}, {turn(g, 76, 91):6.1f} | {turn(f, 91, 106):6.1f} | {v[110]}, {v[122]}, {v[129]}")
