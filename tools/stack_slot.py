#!/usr/bin/env python3
"""Which functions called by CALLER write the stack word that FUNCTION reads before setting it? (WSL)
  tools/stack_slot.py ELF CALLER DEPTH      DEPTH = distance of the word below CALLER's stack pointer
Example, bridgeHeight in docs/KNOWLEDGE.md:  stack_slot.py build/original/bh.us.elf UpdateVehicles 8
Lists stores into the word, and addresses of locals close below it, which another function may write through."""
import re, subprocess, sys
elf, caller, depth = sys.argv[1], sys.argv[2], int(sys.argv[3], 0)
text = subprocess.run(["mips-linux-gnu-objdump", "-d", "-j", ".overlay_gameplay_outside", "-j", ".core", elf], capture_output=True, text=True).stdout
functions, current = {}, None
for line in text.splitlines():
    m = re.match(r"^[0-9a-f]{8} <(.*)>:", line)
    if m:
        current = functions.setdefault(m.group(1), [])
    elif current is not None and "\t" in line:
        current.append(line)
if caller not in functions: sys.exit(f"{caller} not found")
called = dict.fromkeys(m.group(1) for l in functions[caller] if (m := re.search(r"jal\t[0-9a-f]+ <([^>+]+)>", l)))
show = lambda lines: [l.split("\t", 2)[2].replace("\t", " ").strip() for l in lines]
for name in called:
    body = functions.get(name, [])
    frame = next((int(m.group(1)) for l in body if (m := re.search(r"addiu\tsp,sp,-(\d+)", l))), 0)
    if not frame: continue
    word = "|".join(str(frame - depth + k) for k in range(4)); below = "|".join(str(frame - depth - k) for k in range(24))
    stores = [l for l in body if re.search(rf"\ts(w|h|b|wc1|dc1|wl|wr)\t\S+,({word})\(sp\)", l)]
    locals_ = [l for l in body if re.search(rf"\taddiu\t\w+,sp,({below})$", l)]
    if stores or locals_: print(f"{name} (frame {frame}): stores {show(stores)}; locals below {show(locals_)}")
