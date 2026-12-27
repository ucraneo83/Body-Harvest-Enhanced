#!/usr/bin/env python3
"""While Adam stands and the camera turns around him: how far the point it turns around jumps on the screen.
camera_still.py PREFIX...   (logs of tools/camera.sh, parts 1 and 4)"""
import csv, math, sys
import numpy as np
F = 120 / math.tan(math.radians(22.5))
def fixed(w):
    b = b"".join((x & 0xFFFFFFFF).to_bytes(4, "big") for x in w); s = lambda i: int.from_bytes(b[i:i+2], "big")
    return np.array([[(((s(2*(r*4+c)) << 16 | s(32 + 2*(r*4+c))) ^ 0x80000000) - 0x80000000) / 65536 for c in range(4)] for r in range(4)])
for prefix in sys.argv[1:]:
    rows = [[int(x) for x in r] for r in csv.reader(open(prefix + "_log.csv"))]
    for part, lo, name in ((1, 20, "C-Left, then C-Down"), (4, 60, "after aiming")):
        seg = [(r[0], r[1], fixed(r[4:20])) for r in rows if r[2] >> 8 == part][lo:]
        R = [v[:3, :3].T for _, _, v in seg]; T = [v[3, :3] for _, _, v in seg]
        # the point P that stays at the same place c of the view: R P + T = c, all pictures together
        A = np.vstack([np.hstack([r, -np.eye(3)]) for r in R]); b = -np.concatenate(T)
        x = np.linalg.lstsq(A - 0, b, rcond=None)[0]; P, c = x[:3], x[3:]
        turn = [abs((math.degrees(math.atan2(b2[2][0, 2], b2[2][2, 2]) - math.atan2(a2[2][0, 2], a2[2][2, 2])) + 180) % 360 - 180) for a2, b2 in zip(seg, seg[1:])]
        p = [(F * v[0] / -v[2], F * v[1] / -v[2]) for v in (r @ P + t for r, t in zip(R, T))]
        j = [math.dist(p[i], p[i+1]) for i in range(len(p) - 1) if turn[i] > 0.05]
        print(f"{prefix.split('/')[-1]:9s} {name:20s} at ({P[0]:6.0f},{P[2]:6.0f}) pictures turning {len(j):3d}, fastest {max(turn):4.1f} deg   jumps px: mean {sum(j)/max(len(j),1):5.2f}  max {max(j or [0]):5.2f}")
