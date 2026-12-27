#!/usr/bin/env python3
"""Per-window figures from *_motion.csv: windows.py SECONDS FILE..."""
import csv, sys
MS = 46875.0; W = int(sys.argv[1]) * 60
for f in sys.argv[2:]:
    r = [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(f))]
    print("==", f.split("/")[-1][:-11])
    for a in range(0, len(r) - W + 1, W):
        w = r[a:a+W]; sec = (w[-1]["vi"] - w[0]["vi"]) / 60
        sw = sum(1 for i in range(1, W) if w[i]["origin"] != w[i-1]["origin"])
        steps = (w[-1]["tick"] - w[0]["tick"]) / sec
        p = sorted(x["prep"] / MS for x in w); rc = sorted(x["rcp"] / MS for x in w)
        d = lambda k: w[-1][k] - w[0][k]
        print(f"  {a//60:2d}-{(a+W)//60:2d}s mode {sorted(set(x['mode'] for x in w))} steps/s {steps:5.1f} pictures/s {sw/sec:5.1f} | CPU med {p[W//2]:5.1f} max {p[-1]:5.1f} | RCP med {rc[W//2]:5.1f} max {rc[-1]:5.1f} | skips {d('skips')} waits {d('waits')} cuts {d('cuts')} pairs {max(x['pairs'] for x in w)}")
