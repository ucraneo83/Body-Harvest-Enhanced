#!/usr/bin/env python3
"""Compare the vehicle shadows a level keeps: shadows.py ORIGINAL_shadows.hex OTHER_shadows.hex..."""
import sys
L = lambda p: bytes.fromhex(open(p).read())
a = L(sys.argv[1])
for p in sys.argv[2:]:
    b = L(p); used = [t for t in range(1, 20) if any(a[t*1024:t*1024+1024]) or any(b[t*1024:t*1024+1024])]
    # slot 0 is the current vehicle, drawn again on every step, so two runs stopped a moment apart may differ there
    bad = {t: n for t in used if (n := sum(x != y for x, y in zip(a[t*1024:t*1024+1024], b[t*1024:t*1024+1024])))}
    print(f"{p}: {len(used)} kept shadows, {len(bad)} different" + (f" (type: bytes of 1024) {bad}" if bad else ""))
