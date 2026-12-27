#!/bin/bash
# Drive the menus and look (WSL).   tools/keys.sh BUILD OUTNAME key[:seconds]...    pictures and sheet in build/keys
# WORDS="symbol symbol+4": also log these words of memory after each key.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); cd "${BH_SRC:-$HOME/bh/decomp}"; n=$1; o=$2; shift 2; D=build/keys; w=$D/run-$o; rm -rf $w $D/${o}_* $D/$o.txt; mkdir -p $w
cp tools/ares-cpu-profiler/prebuilt/ares-test $w/; chmod +x $w/ares-test; cp -r tools/ares-cpu-profiler/prebuilt/Firmware $w/; cp build/$n/bh.us.z64 $w/game.z64
a=; for x in gameState ${WORDS:-}; do a=$a,$(python3 -c "import sys; print(hex(int(sys.argv[1],16)+int(sys.argv[2],0)))" $(mips-linux-gnu-nm build/$n/bh.us.elf | awk -v s="${x%+*}" '$3==s{print $1}') $([[ $x = *+* ]] && echo ${x#*+} || echo 0)); done; a=${a#,}
ARES_AL_SERIAL=1 nice -n 3 timeout 1500 $w/ares-test $T/benchmarks/keys.js $w/game.z64 $D/$o $a "$@" --timeout 3600 > $w/log.txt 2>&1 || tail -5 $w/log.txt
rm -rf $w; cat $D/$o.txt | paste -sd' '; python3 - $D/$o <<'P'
import glob, sys
from PIL import Image
import os; f = sorted(glob.glob(sys.argv[1] + "_*.png"))[int(os.environ.get("FROM", 0)):]; W = Image.new("RGB", (4 * 324, (len(f) + 3) // 4 * 244))
for i, p in enumerate(f): W.paste(Image.open(p).convert("RGB").resize((320, 240)), (i % 4 * 324, i // 4 * 244))
W.save(sys.argv[1] + ".png")
P
