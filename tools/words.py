#!/usr/bin/env python3
"""Dump words from a segment. usage: words.py ROM VRAM COUNT [ROMOFF VRAMBASE]"""
import sys, struct
d = open(sys.argv[1], "rb").read()
v, n = int(sys.argv[2], 0), int(sys.argv[3], 0)
ro = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0x1000
vb = int(sys.argv[5], 0) if len(sys.argv) > 5 else 0x80000400
for i in range(0, n, 4):
    a = v + i * 4
    o = ro + a - vb
    print(f"{a:08X}", " ".join(f"{x:08X}" for x in struct.unpack(f">{min(4,n-i)}I", d[o:o + 4*min(4,n-i)])))
