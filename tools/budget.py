#!/usr/bin/env python3
"""Steps over the 50 ms budget around the harvester's arrival: budget.py FILE_motion.csv ...
The window is the 5 s after the arrival message closes (mode 9 -> 1)."""
import csv, statistics as st, sys
MS = 46875.0
for f in sys.argv[1:]:
    r = [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(f))]
    a = max(i for i in range(1, len(r)) if r[i-1]["mode"] == 9 and r[i]["mode"] == 1)
    w = r[a:a+300]; sec = (w[-1]["vi"] - w[0]["vi"]) / 60
    p = [w[i]["prep"] / MS for i in range(1, len(w)) if w[i]["tick"] != w[i-1]["tick"]]
    sw = sum(1 for i in range(1, len(w)) if w[i]["origin"] != w[i-1]["origin"])
    print(f"{f.split('/')[-1][:-11]:12s} steps {len(p):3d} ({(w[-1]['tick']-w[0]['tick'])/sec:.1f}/s) pictures {sw/sec:.1f}/s  CPU mean {st.mean(p):.1f} median {st.median(p):.1f} max {max(p):.1f} ms  over 50 ms: {sum(x > 50 for x in p)}")
