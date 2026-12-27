#!/usr/bin/env python3
"""Coarse map of the ROM: per 16 KB block, count MIPS 'jr $ra' (code marker),
zero bytes, and a byte-entropy estimate (compressed data is ~8 bits/byte)."""
import sys, math, struct
from collections import Counter

data = open(sys.argv[1], "rb").read()
BS = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x4000
for base in range(0, len(data), BS):
    blk = data[base:base + BS]
    jr = sum(1 for i in range(0, len(blk) - 3, 4) if blk[i:i+4] == b"\x03\xe0\x00\x08")
    c = Counter(blk)
    ent = -sum(v / len(blk) * math.log2(v / len(blk)) for v in c.values())
    zeros = c.get(0, 0) * 100 // len(blk)
    print(f"{base:08X} jr={jr:4d} zero%={zeros:3d} ent={ent:4.2f}")
