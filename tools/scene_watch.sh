#!/bin/bash
# Compare memory of the original and the enhanced build at the same game steps, from outside (WSL).
#   tools/scene_watch.sh SCENE LEVEL FIRST LAST SYMBOL:SIZE...      e.g. INSIDE 3 674 680 alienInstances:0x4FB0
# Builds exactly the ROMs of scenes.sh, in a second source copy.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); SC=$1; L=$2; A=$3; B=$4; shift 4
cd "${BH_PROBE:-$HOME/bh/probe}"; export BH_SRC=$PWD
if [ -z "${KEEP_SRC:-}" ]; then rsync -a --delete ~/bh/decomp/src/ src/; cp ~/bh/decomp/Makefile .; cp ~/bh/decomp/tools/bhe_ld.py tools/; rm -f build/.bhe; fi
D=build/watch; mkdir -p $D; full="POLL_PACING SMOOTH30 TERRAIN_CACHE FAST_CULL FAST_TERRAIN"
for k in ${KINDS:-orig enh}; do
  case $k in orig) f="" ;; stale) f="$full TEST_STALE" ;; *) f=$full ;; esac
  NOPATCH=1 bash "$T/tools/build_src.sh" build "w-$k" $f TEST_DRIVER "TEST_LEVEL$L" "TEST_$SC" ${EXTRA:-} > $D/$k.build 2>&1 || { tail -5 $D/$k.build; exit 1; }
  addr() { mips-linux-gnu-nm "build/w-$k/bh.us.elf" | awk -v s="$1" '$3==s && !f {print "0x" $1; f=1}'; }
  w=$D/run-$k; rm -rf "$w"; mkdir -p "$w"; cp build/w-$k/bh.us.z64 "$w/game.z64"
  cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"
  args=(); for s in "$@"; do args+=("${s%%:*}:$(addr "${s%%:*}"):${s##*:}"); done
  ARES_AL_SERIAL=1 timeout 1800 "$w/ares-test" "$T/benchmarks/watch.js" "$w/game.z64" "$D/$k" "$(addr bheTest)" "$A" "$B" "${args[@]}" --timeout 3600 > "$w/log.txt" 2>&1 &
done; wait
tail -qn1 $D/run-*/log.txt
python3 "$T/tools/watch_report.py" $D ${KINDS:-orig enh}
