#!/usr/bin/env python3
"""Display delay of build B against build A over identical play: delay.py x0,y0,x1,y1 PREFIX_A PREFIX_B"""
import glob, sys
import numpy as np
sys.argv, a = [sys.argv[0], sys.argv[1]], sys.argv
src = open(__file__.replace("delay.py", "evenness.py")).read().split("for pre in")[0]
exec(src)
fa, fb = (sorted(glob.glob(p + "_b*.png")) for p in a[2:4])
ref = load(fa[len(fa)//2])
def track(files): return np.array([shift(ref, load(f)) * -1 for f in files])
ta, tb = track(fa), track(fb)
sign = np.sign(ta[-1] - ta[0]); ta, tb = ta * sign, tb * sign
n = len(ta); best = []
for lag in np.arange(-4, 8.01, 0.1):
    t = np.arange(8, n - 8)
    best.append((np.abs(np.interp(t + 0.0, np.arange(n) - lag, tb) - ta[8:n-8]).mean(), lag))
e, lag = min(best)
print(f"view position A {np.round(ta[::6],1)}\n              B {np.round(tb[::6],1)}")
print(f"B shows the same view {lag:.1f} refreshes ({lag*1000/60:.0f} ms) after A (fit error {e:.2f} px)")
