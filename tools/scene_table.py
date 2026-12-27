#!/usr/bin/env python3
"""The results table of docs/ERA_TESTS.md from the logs of tools/scenes.sh (WSL).   scene_table.py DIR SCENE:LEVEL..."""
import csv, os, re, sys
MS = 46875.0; D = sys.argv[1]
ERA = {"1": "Greece", "2": "Java", "3": "America", "4": "Siberia", "5": "The Comet"}
load = lambda f: [{k: int(v) for k, v in r.items()} for r in csv.DictReader(open(f))]
print("| Scene | Steps compared | Different | CPU per outdoor step, original | enhanced | Outdoor steps over 50 ms | Early changes |")
print("|---|---:|---:|---:|---:|---:|---:|"); total = different = before = after = 0
for x in sys.argv[2:]:
    scene, level = x.split(":"); p = f"{D}/{scene}-{level}"
    a, b = load(f"{p}-orig_steps.csv"), load(f"{p}-enh_steps.csv"); n = min(len(a), len(b)) - 1
    if abs(len(a) - len(b)) > 3: sys.exit(f"{x}: {len(a)} and {len(b)} steps")
    keys = [k for k in a[0] if k not in ("cpu", "step")]; bad = sum(any(a[i][k] != b[i][k] for k in keys) for i in range(n))
    out = [i for i in range(1, n) if a[i]["mode"] == 1]; c = [[s[i]["cpu"] / MS for i in out] for s in (a, b)]; o = [sum(v > 50 for v in s) for s in c]
    early = "not run"
    if os.path.exists(f"{p}-stale_era.txt"):
        early = sum(int(m[2]) for m in re.finditer(r"changed: .* command ([0-9a-f]+) times (\d+)", open(f"{p}-stale_era.txt").read()) if int(m[1], 16) < 0x100)
    print(f"| {scene} {ERA[level]} | {n} | {bad} | {sum(c[0]) / len(out):.1f} ms | {sum(c[1]) / len(out):.1f} ms | {o[0]} → {o[1]} | {early} |")
    total += n; different += bad; before += o[0]; after += o[1]
print(f"| **Total** | **{total}** | **{different}** | | | **{before} → {after}** | |")
