#!/usr/bin/env python3
"""Does the table of model parts the game rewrites (movingParts in src/bhe/smooth.c) name exactly the draw commands in the
ROM that point at them? (WSL)   moving_check.py SOURCE_DIR
Why it matters: bheModelsLoaded leaves a command alone when it is not the expected one, so a wrong table does nothing at all
and says nothing. That happened: tools/scenes.sh -k stale found it, not the comparison with the original."""
import re, struct, subprocess, sys
src = sys.argv[1]
source = open(f"{src}/src/bhe/smooth.c").read()
table = re.search(r"static Moving movingParts\[\] = \{(.*?)\n\};", source, re.S)
if not table: sys.exit("movingParts not found")
rows = re.findall(r"\{ (\w+), (0x\w+), (0x\w+), (0x\w+), \{ ([^}]*) \} \}", table[1])
if len(rows) != table[1].count("\n"): sys.exit("cannot read every line of movingParts")
rom = open(f"{src}/build/original/bh.us.z64", "rb").read()
nm = {f[2]: int(f[0], 16) for f in (l.split() for l in subprocess.run(["mips-linux-gnu-nm", f"{src}/build/original/bh.us.elf"], capture_output=True, text=True, check=True).stdout.splitlines()) if len(f) == 3}
names = {"LEVEL_GREECE": "greece", "LEVEL_COMET": "comet", "6": "boss"}; bad = total = 0
for bank, segment, size, data, commands in rows:
    segment, size, data = (int(x, 16) for x in (segment, size, data)); listed = {int(x, 16) for x in commands.split(",") if x.strip() != "0"}
    model = rom[nm[f"_{names[bank]}_modelsSegmentRomStart"]:nm[f"_{names[bank]}_modelsSegmentRomEnd"]]
    # G_MTX, G_VTX and G_DL commands whose address lies in the rewritten data
    found = {o for o in range(0, len(model) - 7, 8) for w0, w1 in [struct.unpack_from(">II", model, o)] if w0 >> 24 in (1, 4, 6) and 0 <= w1 - (segment << 24 | data) < size}
    total += len(found)
    for text, offsets in (("points elsewhere", listed - found), ("is missing from the table", found - listed)):
        for o in sorted(offsets): bad += 1; print(f"  {names[bank]}: the command at {o:#x} {text}")
print(f"rewritten model parts: {total} draw commands in the ROM, {bad} wrong in the table")
sys.exit(1 if bad or not total else 0)
