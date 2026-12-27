#!/usr/bin/env python3
import sys
for p in sys.argv[1:]:
    print("==", p.split("/")[-1][:-9]); print(open(p).read())
