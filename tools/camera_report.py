#!/usr/bin/env python3
"""Adam's place on the screen in every picture, from tools/camera.sh: camera_report.py PREFIX [-v]
Jerk is in pixels of a 320x240 picture."""
import csv, math, sys
P = sys.argv[1]; rows = [[int(x) for x in r] for r in csv.reader(open(P + "_log.csv"))]
NAMES = ["turned while running, comes back", "standing, C-Down", "running, C-Down", "running, Z", "aim, then stand", "aim, then run", "turn around, run on", "run in a curve"]
F = 120 / math.tan(math.radians(22.5))
def fixed(w): # 16 words of an N64 matrix to floats
    b = b"".join((x & 0xFFFFFFFF).to_bytes(4, "big") for x in w)
    s = lambda i: int.from_bytes(b[i:i+2], "big")
    return [[(((s(2*(r*4+c)) << 16 | s(32 + 2*(r*4+c))) ^ 0x80000000) - 0x80000000) / 65536 for c in range(4)] for r in range(4)]
pics = []
for r in rows:
    phase, k, cut, found = r[:4]; part = cut >> 8; cut &= 255; V = fixed(r[4:20]); M = fixed(r[20:36])
    p = [M[3][0] / 4, M[3][1] / 4, M[3][2] / 4, 1]; v = [sum(p[i] * V[i][c] for i in range(4)) for c in range(3)]
    # his place is in world units, the camera in quarters
    ok = found and v[2] < -1
    pics.append((phase, k, cut, F * v[0] / -v[2] if ok else None, F * v[1] / -v[2] if ok else None, math.degrees(math.atan2(V[0][2], V[2][2])), -v[2], part))
print(P.split("/")[-1], len(pics), "pictures, Adam found in", sum(p[3] is not None for p in pics), ", cuts", sum(p[2] for p in pics))
for number, name in enumerate(NAMES):
    seg = [p for p in pics if p[7] == number]
    if len(seg) < 3: print("  ", name, "nothing"); continue
    turn = max(abs((b[5] - a[5] + 180) % 360 - 180) / max(b[0] - a[0], 1) * 3 for a, b in zip(seg, seg[1:]))
    # how much his movement changes from one picture to the next: small and even when smooth
    second = sorted(math.hypot(a[3] - 2 * b[3] + c[3], a[4] - 2 * b[4] + c[4]) for a, b, c in zip(seg, seg[1:], seg[2:]) if None not in (a[3], b[3], c[3]) and c[0] - a[0] == 4)
    n = len(second)
    print(f"  {name:34s} pictures {len(seg):3d} cuts {sum(p[2] for p in seg):2d}  turn max {turn:5.1f} deg/step   jerk px: mean {sum(second)/max(n,1):5.2f}  95% {(second or [0])[int(n*.95)]:5.2f}  max {(second or [0])[-1]:5.2f}")
    if "-v" in sys.argv:
        for p in seg: print("     ", p[0], "k", p[1], "cut", p[2], *(f"{x:8.2f}" if x is not None else "   -" for x in p[3:7]))
