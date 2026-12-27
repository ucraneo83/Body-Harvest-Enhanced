#!/usr/bin/env python3
"""Disassemble a range of the ROM as MIPS (R4300) code.

usage: bhdis.py ROM VRAM COUNT [--rom-off OFF --vram-base VB]
Default mapping: main code segment, ROM 0x1000 -> VRAM 0x80000400.
"""
import sys, argparse, struct
import rabbitizer

ap = argparse.ArgumentParser()
ap.add_argument("rom")
ap.add_argument("vram", type=lambda x: int(x, 0))
ap.add_argument("count", type=lambda x: int(x, 0))
ap.add_argument("--rom-off", type=lambda x: int(x, 0), default=0x1000)
ap.add_argument("--vram-base", type=lambda x: int(x, 0), default=0x80000400)
a = ap.parse_args()

data = open(a.rom, "rb").read()
off = a.rom_off + (a.vram - a.vram_base)
for i in range(a.count):
    w = struct.unpack(">I", data[off + i * 4: off + i * 4 + 4])[0]
    va = a.vram + i * 4
    ins = rabbitizer.Instruction(w, vram=va)
    print(f"{va:08X} {off + i*4:06X} {w:08X}  {ins.disassemble()}")
