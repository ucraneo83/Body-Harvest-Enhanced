#!/bin/bash
# Win a stage, let the game save, die, start again: once with "Try Again", once through the title screen as in the
# original. Both must go on in the same way, step by step (WSL).
#   tools/progress.sh [-j JOBS] LEVEL[:EARLY|:LOST|:LAST|:BOSSKEY|:FORGET][+NO_ROOM][+HERO]...
# EARLY: dies before a save. LOST: many humans lost. LAST: one left when the beacon lands. BOSSKEY: one left at the save
# before the boss. NO_ROOM: with "Room for Mistakes: Off" (alone: 1:NO_ROOM). HERO: that difficulty.
# ROUTES=again leaves out the title screen and the comparison.
# FORGET is the control: "Try Again" then forgets to go back, so the runs must differ.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); JOBS=6
while getopts j: o; do case $o in j) JOBS=$OPTARG ;; *) exit 2 ;; esac; done; shift $((OPTIND - 1))
cd "${BH_SRC:-$HOME/bh/decomp}"; D=build/progress; mkdir -p "$D/runs"; todo=$D/todo.txt; : > "$todo"; export D T
for x in "$@"; do
  level=${x%%:*}; extra=${x#$level}; extra=${extra#:}; n=p-$level${extra:+-$extra}; tests=; for e in ${extra//+/ }; do tests="$tests TEST_$e"; done
  NOPATCH=1 bash "$T/tools/build_src.sh" build "$n" $(cat "$T/tools/features.txt") TEST_DRIVER TEST_PROGRESS "TEST_LEVEL$level" $tests > "$D/$n.build" 2>&1 || { tail -15 "$D/$n.build"; exit 1; }
  addr() { echo "0x$(mips-linux-gnu-nm "build/$n/bh.us.elf" | awk -v s="$1" '$3==s{print $1; exit}')"; }
  for route in ${ROUTES:-again quit}; do
    rm -f "${D:?}/${n:?}-$route".txt "${D:?}/${n:?}-${route}"_*.png "${D:?}/${n:?}-${route}_steps.csv"
    w=$D/runs/$n-$route; mkdir -p "$w"; cp "build/$n/bh.us.z64" "$w/game.z64"
    cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"
    echo "$w $D/$n-$route $route $(addr bheTest) $(addr bheProgress) $(addr gameplayMode) $(addr windowSelection) $(addr bheSave)" >> "$todo"
  done
done
one() { set -- $1; w=$1; shift; ARES_AL_SERIAL=1 nice -n 3 timeout 1500 "$w/ares-test" "$T/benchmarks/progress.js" "$w/game.z64" "$@" --timeout 3600 > "$w/log.txt" 2>&1 || tail -3 "$w/log.txt"; }
export -f one
xargs -r -d '\n' -P "$JOBS" -I{} bash -c 'one "{}"' < "$todo"
for x in "$@"; do
  n=p-${x/:/-}; echo "######## $x"; grep -hv "^state" "$D/$n-again.txt"; [ "${ROUTES:-}" != again ] || continue; echo "-- through the title:"; grep -hE "^(life 2|done|timeout)" "$D/$n-quit.txt" || true
  python3 - "$D/$n" <<'P'
import sys
a, b = ([l.strip() for l in open(f"{sys.argv[1]}-{r}_steps.csv")][1:] for r in ("again", "quit"))
s = [dict(l[6:].strip().split(": ") for l in open(f"{sys.argv[1]}-{r}.txt") if l.startswith("state")) for r in ("again", "quit")]
d = [f"{k}: again {s[0][k]}, title {s[1].get(k)}" for k in s[0] if s[0][k].split()[-1] != s[1].get(k, "").split()[-1]]
print("start state:", "the same" if not d else "; ".join(d))
i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
print(f"second life, {min(len(a), len(b))} steps:", "IDENTICAL" if i is None and len(a) == len(b) and len(a) > 200 else f"DIFFERENT ({len(a)} and {len(b)} steps, first at {i})")
P
done
