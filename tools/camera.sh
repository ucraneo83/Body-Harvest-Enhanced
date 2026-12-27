#!/bin/bash
# How steady Adam stays on the screen while the camera moves around him (WSL).   tools/camera.sh NAME...
# Builds: NOPATCH=1 tools/build_src.sh build NAME $(cat tools/features.txt) TEST_DRIVER TEST_LEVEL1 TEST_CAMERA TEST_CAMLOG
# With TEST_OLD_BLEND added, the build must show the shaking of ROM fd558658.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); cd "${BH_SRC:-$HOME/bh/decomp}"; D=build/camera; mkdir -p $D; export T D
one() { local n=$1 w=$D/run-$1 a; mkdir -p "$w"; cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"
  cp "build/$n/bh.us.z64" "$w/game.z64"; a=0x$(mips-linux-gnu-nm "build/$n/bh.us.elf" | awk '$3=="bheTest"{print $1}')
  ARES_AL_SERIAL=1 nice -n 3 timeout 1500 "$w/ares-test" "$T/benchmarks/camera.js" "$w/game.z64" "$D/$n" 0x807A0000 "$a" --timeout 2400 > "$w/log.txt" 2>&1 || true; tail -1 "$w/log.txt"; rm -f "$w/game.z64"; }
export -f one
printf '%s\n' "$@" | xargs -P 6 -I{} bash -c 'one "{}"'
for n in "$@"; do python3 "$T/tools/camera_report.py" "$D/$n"; done
