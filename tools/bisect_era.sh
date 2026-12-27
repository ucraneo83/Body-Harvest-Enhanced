#!/bin/bash
# Which feature changes the game? tools/bisect_era.sh LEVEL STEP NAME=FEATURES...   (WSL)
# Runs each feature set with the test driver up to STEP + 40 and compares the logs with the first one.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); cd "${BH_SRC:-$HOME/bh/decomp}"; L=$1; AT=$2; shift 2; mkdir -p build/bisect
for v in "$@"; do bash "$T/tools/build_src.sh" build "b-${v%%=*}" ${v#*=} TEST_DRIVER "TEST_LEVEL$L" TEST_DUMP "TEST_DUMP_AT=$((AT - 7))" | tail -1; done
rm -f "$T"/builds/bodyharvest-b-*
addr() { local a; a=$(mips-linux-gnu-nm "build/b-$n/bh.us.elf" | awk -v s="$1" '$3==s{print $1; exit}'); echo "0x${a:-0}"; }
for v in "$@"; do n=${v%%=*}; w=build/bisect/run-$n; rm -rf "$w"; mkdir -p "$w"
  cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"; cp "build/b-$n/bh.us.z64" "$w/game.z64"
  ARES_AL_SERIAL=1 timeout 2400 "$w/ares-test" "$T/benchmarks/era.js" "$w/game.z64" "build/bisect/$n" "$(addr bheTest)" 0 0 $((AT + 40)) "$(addr D_802C4080)" "$(addr bheStale)" --timeout 3600 > "$w/log.txt" 2>&1 &
done; wait
python3 - "$AT" "$@" <<'PY'
import csv, sys
at = int(sys.argv[1]); names = [a.split("=")[0] for a in sys.argv[2:]]
L = lambda n: [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(f"build/bisect/{n}_steps.csv"))]
ref = L(names[0]); D = lambda n: bytes.fromhex(open(f"build/bisect/{n}_aliens.hex").read())
d0 = D(names[0])
for n in names[1:]:
    b = L(n); m = min(len(ref), len(b)) - 1
    first = {k: next((i for i in range(m) if ref[i][k] != b[i][k]), None) for k in ("aliens", "vehicles", "buildings", "x", "z")}
    print(f"{n:12s} first difference from {names[0]}: {first}")
    d = D(n); shown = 0
    for s in range(16):
        for i in range(255):
            o = s * 0x5000 + i * 0x50; x, y = d0[o:o+0x50], d[o:o+0x50]
            if x != y and shown < 6:
                print(f"   step {at-7+s} alien {i} type {x[0x1a]:x}: " + " ".join(f"+{j:02x}:{x[j:j+2].hex()}/{y[j:j+2].hex()}" for j in range(0, 0x50, 2) if x[j:j+2] != y[j:j+2])); shown += 1
PY
