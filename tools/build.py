#!/usr/bin/env python3
"""Build an enhanced ROM + BPS patch from the verified original ROM.

  build.py ROM [--patch NAME ...] [--out DIR]     build (no patches = none applied)
  build.py ROM --from-rom BUILT --name NAME       BPS for a ROM built from source
  build.py ROM --selftest                         check pipeline against the original

Patches live in patches/NAME.json:
  {"description": ..., "status": "experimental|verified",
   "edits": [{"segment": "main", "vram": "0x8000FB18",
              "expect": ["24030003"], "write": ["24030002"], "note": ...}]}
Every edit states the original words; a mismatch aborts the build.
"""
import argparse, hashlib, json, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bh_layout as L

HERE = os.path.dirname(os.path.abspath(__file__))
M = 0xFFFFFFFF

def n64_crc(rom, seed):
    """Header checksum for CIC 6101/6102 (seed F8CA4DDC), 6103 and 6106."""
    rol = lambda v, b: ((v << b) | (v >> (32 - b))) & M if b else v
    t1 = t2 = t3 = t4 = t5 = t6 = seed
    for (d,) in struct.iter_unpack(">I", rom[0x1000:0x101000]):
        if (t6 + d) & M < t6:
            t4 = (t4 + 1) & M
        t6 = (t6 + d) & M
        t3 ^= d
        r = rol(d, d & 0x1F)
        t5 = (t5 + r) & M
        t2 = t2 ^ r if t2 > d else t2 ^ t6 ^ d
        t1 = (t1 + (t5 ^ d)) & M
    if seed == 0xA3886759:
        return ((t6 ^ t4) + t3) & M, ((t5 ^ t2) + t1) & M
    if seed == 0x1FEA617A:
        return ((t6 * t4) + t3) & M, ((t5 * t2) + t1) & M
    return t6 ^ t4 ^ t3, t5 ^ t2 ^ t1

SEEDS = {"6101/6102": 0xF8CA4DDC, "6103": 0xA3886759, "6106": 0x1FEA617A}

def detect_seed(rom):
    want = struct.unpack(">II", rom[0x10:0x18])
    for name, s in SEEDS.items():
        if n64_crc(rom, s) == want:
            return name, s
    raise SystemExit("header checksum matches no supported CIC")

def num(n):
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return bytes(out)
        out.append(x)
        n -= 1

BLK = 32

def bps_ops(src, dst):
    """Greedy delta: list of (kind, start_in_dst, length, src_offset); kinds same/copy/data."""
    index = {}
    for o in range(0, len(src) - BLK + 1, BLK):
        index.setdefault(src[o:o + BLK], o)
    def run(a, b):
        """length of the common run of src[a:] and dst[b:]"""
        n, step = 0, 4096
        lim = min(len(src) - a, len(dst) - b)
        while n < lim:
            k = min(step, lim - n)
            if src[a+n:a+n+k] == dst[b+n:b+n+k]:
                n += k
            elif k == 1:
                break
            else:
                step = max(1, k // 8)
        return n
    ops, i, lit, delta = [], 0, 0, 0
    def flush(end):
        if end > lit:
            ops.append(("data", lit, end - lit, 0))
    while i < len(dst):
        best, at = 0, 0
        for cand in {i, i - delta, index.get(dst[i:i + BLK], -1)}:
            if 0 <= cand < len(src):
                n = run(cand, i)
                if n > best or (n == best and cand == i):
                    best, at = n, cand
        if best >= 12:
            while i > lit and at > 0 and src[at - 1] == dst[i - 1]:
                i -= 1; at -= 1; best += 1
            flush(i)
            ops.append(("same" if at == i else "copy", i, best, at))
            delta = i - at
            i += best; lit = i
        else:
            i += 1
    flush(len(dst))
    return ops

def bps_make(src, dst):
    out = bytearray(b"BPS1" + num(len(src)) + num(len(dst)) + num(0))
    rel = 0
    for kind, start, n, at in bps_ops(src, dst):
        out += num(((n - 1) << 2) | {"same": 0, "data": 1, "copy": 2}[kind])
        if kind == "data":
            out += dst[start:start + n]
        elif kind == "copy":
            d = at - rel
            out += num((abs(d) << 1) | (d < 0))
            rel = at + n
    out += struct.pack("<II", zlib.crc32(src), zlib.crc32(dst))
    return bytes(out + struct.pack("<I", zlib.crc32(out)))

def bps_apply(src, p):
    if zlib.crc32(p[:-4]) != struct.unpack("<I", p[-4:])[0]:
        raise ValueError("bad patch crc")
    pos = 4
    def rd():
        nonlocal pos
        data, shift = 0, 1
        while True:
            x = p[pos]; pos += 1
            data += (x & 0x7F) * shift
            if x & 0x80:
                return data
            shift <<= 7
            data += shift
    rd(); rd(); meta = rd(); pos += meta
    out = bytearray(); rel = 0
    while pos < len(p) - 12:
        v = rd(); n = (v >> 2) + 1
        if v & 3 == 0:
            out += src[len(out):len(out) + n]
        elif v & 3 == 1:
            out += p[pos:pos + n]; pos += n
        else:
            if v & 3 == 3:
                raise ValueError("target copies are not produced by this tool")
            d = rd(); rel += -(d >> 1) if d & 1 else d >> 1
            out += src[rel:rel + n]; rel += n
    sc, dc = struct.unpack("<II", p[-12:-4])
    if zlib.crc32(src) != sc or zlib.crc32(bytes(out)) != dc:
        raise ValueError("source/target crc mismatch")
    return bytes(out)

def apply(rom, name):
    spec = json.load(open(os.path.join(HERE, "..", "patches", name + ".json")))
    for e in spec["edits"]:
        o = L.rom_off(e["segment"], int(e["vram"], 16))
        old = bytes.fromhex("".join(e["expect"])); new = bytes.fromhex("".join(e["write"]))
        if len(old) != len(new):
            raise SystemExit(f"{name}: length mismatch at {e['vram']}")
        if rom[o:o + len(old)] != old:
            raise SystemExit(f"{name}: unexpected bytes at {e['vram']}: {rom[o:o+len(old)].hex()}")
        rom[o:o + len(new)] = new
    print(f"applied {name} [{spec['status']}]: {spec['description']}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom"); ap.add_argument("--patch", action="append", default=[])
    ap.add_argument("--out", default=os.path.join(HERE, "..", "builds"))
    ap.add_argument("--from-rom"); ap.add_argument("--name", default="source")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    src = open(a.rom, "rb").read()
    if hashlib.sha1(src).hexdigest() != L.SHA1:
        raise SystemExit("wrong ROM: need Body Harvest (USA) .z64, sha1 " + L.SHA1)
    cic, seed = detect_seed(src)
    print("ROM ok, CIC", cic)
    if a.selftest:
        t = bytearray(src); t[0x2000:0x2010] = os.urandom(16); t[-1] ^= 0xFF
        assert bps_apply(src, bps_make(src, bytes(t))) == bytes(t)
        assert bps_apply(src, bps_make(src, src)) == src
        moved = src[:0x5000] + os.urandom(20) + src[0x5000:]
        p = bps_make(src, moved)
        assert bps_apply(src, p) == moved and len(p) < 4096, len(p)
        print("selftest ok: header checksum reproduced, BPS round trip exact")
        return
    if a.from_rom:
        rom = bytearray(open(a.from_rom, "rb").read())
        a.patch = [a.name]
    else:
        rom = bytearray(src)
    for n in [] if a.from_rom else a.patch:
        apply(rom, n)
    rom[0x10:0x18] = struct.pack(">II", *n64_crc(rom, seed))
    dst = bytes(rom); tag = "+".join(a.patch) or "unmodified"
    p = bps_make(src, dst)
    assert bps_apply(src, p) == dst
    os.makedirs(a.out, exist_ok=True)
    for ext, b in ((".z64", dst), (".bps", p)):
        open(os.path.join(a.out, f"bodyharvest-{tag}{ext}"), "wb").write(b)
    print(f"built {tag}: sha1 {hashlib.sha1(dst).hexdigest()}, "
          f"{len(dst)} bytes, patch {len(p)} bytes "
          f"({sum(o[2] for o in bps_ops(src, dst) if o[0] == 'data')} bytes of new data)")

main()
