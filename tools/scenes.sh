#!/bin/bash
# Step-by-step comparison of special scenes with the original (WSL).
#   tools/scenes.sh [-j JOBS] [-k "orig enh stale check"] SCENE:LEVEL...     e.g. INSIDE:1 BOSS:2 LONG:1 ERA:3
# orig: the original code in the test driver. All builds have their variables where tools/bhe_ld.py puts them, so the
# lower halves of their addresses are the retail ROM's.
# Scene CONTROLS (levels 1 to 4) uses R and the C buttons: classic must be IDENTICAL, enh differs, see controls_report.py.
# Scene STUCK:2 gets out of a vehicle that is stuck: orig must end with STOPPED (the original freezes), enh with done.
# Kinds that must also be IDENTICAL: classic (enhanced ROM, option "Controls: Classic"), delay, longdelay (original, random delays), enhdelay, enhlong (enhanced, delays).
# Java's anti-aircraft gun aims without R, so with AIM_GUNS enh differs in DRIVE:2 and ERA:2 once it is manned. Kind oldack gives that
# gun the original's curves and must be IDENTICAL.
# moved (original), enhmoved (enhanced): variables 20 and 32 KB away. enhmoved must differ in INSIDE:2 and DRIVE:2, or the
# test cannot see what the layout is for. Other scenes and distances can come out the same by luck.
# Builds first, then runs the emulators side by side, longest scenes first. A run is reused when the ROM and the
# script are the same as last time: the emulator gives the same answer every time.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); S=$T/tools/build_src.sh
JOBS=5; KINDS="orig enh stale"
while getopts j:k: o; do case $o in j) JOBS=$OPTARG ;; k) KINDS=$OPTARG ;; *) exit 2 ;; esac; done; shift $((OPTIND - 1))
cd "${BH_SRC:-$HOME/bh/decomp}"; D=build/scenes; mkdir -p $D/runs
full=$(cat "$T/tools/features.txt"); todo=$D/todo-$$.txt; : > $todo
for x in "$@"; do
  scene=${x%%:*}; level=${x##*:}; extra=""; [ "$scene" = ERA ] || extra="TEST_$scene"
  for kind in $KINDS; do
    case $kind in orig) f="" ;; enh) f=$full ;; classic) f="$full TEST_CLASSIC" ;; oldack) f="$full TEST_OLD_ACK_ACK" ;; stale) f="$full TEST_STALE" ;; check) f="$full TEST_COMPARE" ;;
      without=*) f=$(for w in $full; do [[ ",${kind#without=}," = *",$w,"* ]] || echo $w; done) ;; # the enhanced ROM less some features (without=A,B), to see what they cost
      delay) f="TEST_DELAY" ;; longdelay) f="TEST_DELAY TEST_LONG_DELAY" ;; enhdelay) f="$full TEST_DELAY" ;;
      enhlong) f="$full TEST_DELAY TEST_LONG_DELAY" ;; moved) f="TEST_PAD=0x5000" ;; enhmoved) f="$full TEST_PAD=0x8000" ;;
      shared) f="TEST_SHARED_RANDOM" ;; shareddelay) f="TEST_SHARED_RANDOM TEST_DELAY" ;; esac
    kind=${kind/=/-}; n=s-$scene-$level-$kind
    NOPATCH=1 bash "$S" build "$n" $f TEST_DRIVER "TEST_LEVEL$level" $extra > $D/$n.build 2>&1 || { tail -5 $D/$n.build; exit 1; }
    addr() { local a; a=$(mips-linux-gnu-nm "build/$n/bh.us.elf" | awk -v s="$1" '$3==s{print $1; exit}'); echo "0x${a:-0}"; }
    key=$( (echo "${STOP:-0}"; cat "build/$n/bh.us.z64" "$T/benchmarks/era.js") | sha1sum | cut -c1-16)
    if [ -f "$D/$scene-$level-${kind}_key" ] && [ "$(cat "$D/$scene-$level-${kind}_key")" = "$key" ]; then echo "same as last time: $scene:$level $kind"; continue; fi
    rm -f "$D/$scene-$level-$kind"_*
    w=$D/runs/$n; rm -rf "$w"; mkdir -p "$w"; cp build/$n/bh.us.z64 "$w/game.z64"
    cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"
    echo "$scene-$level-$kind $w $key $(addr bheTest) $(addr bheStats) $(addr bheCompare) ${STOP:-0} $(addr D_802C4080) $(addr bheStale)" >> $todo
    rm -rf "build/$n"
  done
done
rm -f "$T"/builds/bodyharvest-s-*
export D T
one() { set -- $1; ARES_AL_SERIAL=1 timeout 9000 "$2/ares-test" "$T/benchmarks/era.js" "$2/game.z64" "$D/$1" "$4" "$5" "$6" "$7" "$8" "$9" --timeout 9600 > "$2/log.txt" 2>&1 && echo "$3" > "$D/$1_key"; rm -f "$2/game.z64"; echo "$(date +%H:%M:%S) $1: $(grep -hE 'done|STOPPED|timeout' "$D/$1_era.txt" | cut -c1-60)"; }
export -f one
# in the order given: name the longest scene first
cat $todo | xargs -r -d '\n' -P "$JOBS" -I{} bash -c 'one "{}"; exit 0'
for x in "$@"; do python3 "$T/tools/scene_report.py" "$D/${x%%:*}-${x##*:}"; done
