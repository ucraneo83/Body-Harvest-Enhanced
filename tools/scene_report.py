#!/usr/bin/env python3
"""One scene, original against enhanced: scene_report.py DIR/SCENE-LEVEL"""
import csv, os, sys
MS = 46875.0
p = sys.argv[1]; L = lambda f: [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(f))]
print(f"######## {os.path.basename(p)}")
for k in ("orig", "enh", "classic", "stale", "check"):
    f = f"{p}-{k}_era.txt"
    if os.path.exists(f):
        for line in open(f):
            if not line.startswith("outdoors after") and (k != "enh" or "interiors" not in line): print(f"  {k:5s} {line.rstrip()}")
if os.path.exists(f"{p}-stale_era.txt"):  # command numbers from 0x100 are ordinary lists, drawn as in the original
    real = [l for l in open(f"{p}-stale_era.txt") if "changed:" in l and int(l.split("command ")[1].split()[0], 16) < 0x100]
    if real: print(f"  stale: REAL CHANGES: {len(real)} blocks of game memory changed before the last picture of a stored step")
runs = {k: L(f"{p}-{k}_steps.csv") for k in ("orig", "enh", "classic", "oldack", "stale", "check", "delay", "longdelay", "enhdelay", "enhlong", "moved", "enhmoved", "raw", "enhraw", "shared", "shareddelay") if os.path.exists(f"{p}-{k}_steps.csv")}
a = runs.pop("orig", None)
if a is None: print("  no run of the original"); sys.exit()
keys = [k for k in a[0] if k not in ("cpu", "step")]
for k, b in runs.items():
    n = min(len(a), len(b)) - 1; bad = [i for i in range(n) if any(a[i][q] != b[i][q] for q in keys)]
    note = f"DIFFERENT in {len(bad)} steps, first {bad[0]} (mode {a[bad[0]]['mode']}, part {a[bad[0]]['part']}): " + " ".join(q for q in keys if a[bad[0]][q] != b[bad[0]][q]) if bad else "IDENTICAL"
    if abs(len(a) - len(b)) > 3: note += f"; lengths differ: {len(a)} and {len(b)}"
    print(f"  {k}: {n} steps compared, {note}")
# variables the original never sets: what they would hold in the retail ROM, and how often that needed correcting
U = lambda k: [tuple(map(int, l.split(","))) for l in open(f"{p}-{k}_unset.csv").read().split()[1:]] if os.path.exists(f"{p}-{k}_unset.csv") else None
u0 = U("orig")
if u0:
    print(f"  unset variables in the original: roof {sum(x[1] == 1 for x in u0)}, turning right {sum(x[1] == 2 for x in u0)}, left {sum(x[1] == 3 for x in u0)}; addresses {sum(x[2] != x[3] for x in u0)}")
    for k in runs:
        v = U(k)
        if v is not None:
            wrong = [i for i in range(min(len(u0), len(v))) if (u0[i][0], u0[i][1], u0[i][3]) != (v[i][0], v[i][1], v[i][3])]
            print(f"  {k}: {len(v)} uses, corrected {sum(x[2] != x[3] for x in v)}, " + (f"FIRST DIFFERENT {u0[wrong[0]]} {v[wrong[0]]}" if wrong else "same as the original"))
if "enh" in runs:
    b = runs["enh"]; n = min(len(a), len(b)) - 1
    for mode, name in ((1, "outdoors"), (6, "inside")):
        i = [j for j in range(1, n) if a[j]["mode"] == mode]
        if i: c = [[s[j]["cpu"] / MS for j in i] for s in (a, b)]; print(f"  {name}: {len(i)} steps, CPU mean {sum(c[0])/len(i):.1f} -> {sum(c[1])/len(i):.1f} ms, max {max(c[0]):.1f} -> {max(c[1]):.1f}, over 50 ms {sum(v>50 for v in c[0])} -> {sum(v>50 for v in c[1])}")
if "DRIVE" in p:  # how far every vehicle really went
    far, last = {}, None
    for x in a:
        if x["part"] == 2 and x["mode"] == 1:
            d = far.setdefault(x["type"], 0)
            if last and last["type"] == x["type"] and last["part"] == 2: far[x["type"]] = d + ((x["x"] - last["x"]) ** 2 + (x["z"] - last["z"]) ** 2) ** .5
        last = x
    print("  distance driven: " + ", ".join(f"{t:x}: {d:.0f}" for t, d in far.items() if t))
    print(f"  {sum(d >= 300 for t, d in far.items() if t)} of {len([t for t in far if t])} vehicles drove; stood still: {' '.join(f'{t:x}' for t, d in far.items() if t and d < 300) or 'none'}")
