#!/usr/bin/env python3
"""Count pictures whose radar shows no dots: radar.py FILE.png ...  (burst pictures of one run)"""
import sys, png
empty = 0
for p in sys.argv[1:]:
    w, h, rows, _ = png.Reader(p).asRGB8(); n = 0
    for y, r in enumerate(rows):
        if 15 <= y < 76:
            for x in range(500, 595):
                a, b, c = r[3*x:3*x+3]
                if (a > 110 and a > 2 * b and a > 2 * c) or (b > 60 and b > 1.5 * a and b > 1.5 * c): n += 1
    empty += n < 6
print(f"{len(sys.argv) - 1} pictures, {empty} with an empty radar")
