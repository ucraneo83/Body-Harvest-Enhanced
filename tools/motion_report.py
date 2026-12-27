#!/usr/bin/env python3
"""Summarise *_motion.csv from benchmarks/motion.js."""
import collections, csv, statistics as st, sys
MS = 46875.0
for p in sys.argv[1:]:
    r = [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(p))]
    name = p.split("/")[-1][:-11]
    secs = (r[-1]["vi"] - r[0]["vi"]) / 60
    sw = [i for i in range(1, len(r)) if r[i]["origin"] != r[i-1]["origin"]]
    gaps = collections.Counter(b - a for a, b in zip(sw, sw[1:]))
    print(f"== {name}: {secs:.1f} s")
    print(f"  game steps/s {(r[-1]['tick']-r[0]['tick'])/secs:.2f}   pictures/s {len(sw)/secs:.2f}   refreshes per picture {dict(sorted(gaps.items()))}")
    pr = sorted({(x['tick'], x['prep']) for x in r}); c = sorted(v / MS for _, v in pr[2:])
    print(f"  CPU per step, ms: median {st.median(c):.2f} mean {st.mean(c):.2f} p95 {c[int(len(c)*.95)]:.2f} max {c[-1]:.2f}")
    if r[-1]["pictures"]:
        a, b = r[0], r[-1]; n = b["pictures"] - a["pictures"]
        rc = sorted(x["rcp"] / MS for x in r)
        print(f"  blending+submit per picture {(b['ptimesum']-a['ptimesum'])/max(n,1)/MS:.2f} ms, RCP per picture median {st.median(rc):.1f} max {rc[-1]:.1f} ms")
        print(f"  skips {b['skips']-a['skips']} waits {b['waits']-a['waits']} cuts {b['cuts']-a['cuts']} stray {b['stray']-a['stray']}; tags {b['tags']} paired {b['pairs']} vertex groups {b['vpairs']}; thirds used {dict(collections.Counter(x['k'] for x in r))}")
