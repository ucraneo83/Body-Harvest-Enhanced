#!/usr/bin/env python3
"""Do all variables lie where the retail ROM has them, plus 64 KB? (WSL)   layout_check.py ORIGINAL_DIR BUILD_DIR
Compares the data of every object file (from the linker's map) and every variable's symbol. Why it matters: the original
reads variables it never set, and those can hold the lower half of an address (docs/KNOWLEDGE.md)."""
import collections, re, subprocess, sys
SHIFT = 0x10000
def sections(d):
    out, text = {}, open(f"{d}/bh.us.map").read()
    for m in re.finditer(r"^ (\.data|\.rodata|\.bss)\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)\s+(build/(?!src/bhe/)\S+\.o)$", text, re.M):
        size, address = int(m[3], 16), int(m[2], 16) & 0xFFFFFFFF
        if size and 0x80000400 <= address < 0x80400000: out[m[4], m[1]] = (address, size)
    return out
def symbols(d):
    rows = [l.split() for l in subprocess.run(["mips-linux-gnu-nm", f"{d}/bh.us.elf"], capture_output=True, text=True, check=True).stdout.splitlines()]
    rows = [r for r in rows if len(r) == 3 and r[1] in "dDbBrR" and 0x80000400 <= int(r[0], 16) < 0x80400000]
    count = collections.Counter(r[2] for r in rows)
    return {r[2]: int(r[0], 16) for r in rows if count[r[2]] == 1}
a, b = sections(sys.argv[1]), sections(sys.argv[2]); p, q = symbols(sys.argv[1]), symbols(sys.argv[2])
if len(a) < 100 or len(p) < 1000: sys.exit(f"cannot read {sys.argv[1]}: {len(a)} sections, {len(p)} symbols")
wrong = [(k, v, b.get(k)) for k, v in a.items() if k not in b or b[k][0] != v[0] + SHIFT]
sizes = [(k, v[1], b[k][1]) for k, v in a.items() if k in b and b[k][1] != v[1]]
moved = [(n, x, q[n]) for n, x in p.items() if n in q and q[n] != x + SHIFT and n != "zBuffer"]
for (o, s), v, w in wrong[:12]: print(f"  {o} {s}: {v[0]:08x} -> " + (f"{w[0]:08x}, {w[0] - v[0] - SHIFT:+#x}" if w else "missing"))
for n, x, y in moved[:12]: print(f"  {n}: {x:08x} -> {y:08x}, {y - x - SHIFT:+#x}")
for (o, s), x, y in sizes: print(f"  size of {o} {s}: {x:#x} -> {y:#x}")
print(f"layout: {len(a)} data sections, {len(wrong)} misplaced; {len([n for n in p if n in q])} variables, {len(moved)} misplaced; {len(sizes)} sections of another size")
sys.exit(1 if wrong or moved else 0)
