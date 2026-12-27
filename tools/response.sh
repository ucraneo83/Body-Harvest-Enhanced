#!/bin/bash
# Delay from button to picture, and turning speeds (WSL).   tools/response.sh NAME...   (builds of tools/build_src.sh)
# HANDLING=1: only the turning speeds, 1 run per build instead of 8.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); cd "${BH_SRC:-$HOME/bh/decomp}"; D=build/response; [ -n "${HANDLING:-}" ] || rm -rf $D; mkdir -p $D; export T D
one() { set -- $1; local w=$D/run-$1-$2; mkdir -p $w; cp tools/ares-cpu-profiler/prebuilt/ares-test $w/; chmod +x $w/ares-test; cp -r tools/ares-cpu-profiler/prebuilt/Firmware $w/
  cp build/$1/bh.us.z64 $w/game.z64; ARES_AL_SERIAL=1 nice -n 3 timeout 1500 $w/ares-test $T/benchmarks/response.js $w/game.z64 $D/$1-$2 $3 $4 $5 $6 $7 $8 --timeout 3600 > $w/log.txt 2>&1 || tail -3 $w/log.txt; rm -rf $w/ares-test $w/game.z64; }
export -f one
for n in "$@"; do a=(); for s in D_80052A8C cameraViewYaw D_80052B34 gameplayMode; do a+=("0x$(mips-linux-gnu-nm build/$n/bh.us.elf | awk -v s=$s '$3==s{print $1}')"); done
  [ -n "${HANDLING:-}" ] || for p in -1 0 1 2 3 4 5; do echo "$n $p $p ${a[*]} 0"; done; echo "$n handling -1 ${a[*]} 1"; done > $D/todo
xargs -d '\n' -P 7 -I{} bash -c 'one "{}"' < $D/todo
python3 $T/tools/response_report.py $D "$@"
