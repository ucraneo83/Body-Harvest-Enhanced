#!/usr/bin/env python3
"""Contact sheet of consecutive screenshots: sheet.py OUT.png COLS [x0,y0,x1,y1] FILE..."""
import sys, png
out, cols = sys.argv[1], int(sys.argv[2]); a = sys.argv[3:]
box = None
if "," in a[0]: box = list(map(int, a[0].split(","))); a = a[1:]
ims = []
for p in a:
    w, h, rows, _ = png.Reader(p).asRGB8(); rows = [bytes(r) for r in rows]
    x0, y0, x1, y1 = box or (0, 0, w, h)
    ims.append([r[x0*3:x1*3] for r in rows[y0:y1]])
w = len(ims[0][0]); h = len(ims[0]); sheet = []
gap = bytes((255, 0, 255)) * 2
for i in range(0, len(ims), cols):
    row = ims[i:i+cols] + [[bytes(w)] * h] * (cols - len(ims[i:i+cols]))
    sheet += [gap.join(im[y] for im in row) for y in range(h)]
    sheet += [gap[:3] * (len(sheet[0]) // 3)] * 2
png.from_array(sheet, "RGB").save(out)
