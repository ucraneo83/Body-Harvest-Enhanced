#!/bin/bash
# Which feature changes a scene? tools/scene_probe.sh SCENE LEVEL STEP NAME=FEATURES...   (WSL)
# Like bisect_era.sh for the scenes of scenes.sh: runs up to STEP + 12 and compares the logs and the alien table
# with the first one. Uses its own source copy, so it can run while scenes.sh works.
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); SC=$1; L=$2; AT=$3; shift 3
cd "${BH_PROBE:-$HOME/bh/probe}"; export BH_SRC=$PWD
if [ -z "${KEEP_SRC:-}" ]; then rsync -a --delete ~/bh/decomp/src/ src/; cp ~/bh/decomp/Makefile .; cp ~/bh/decomp/tools/bhe_ld.py tools/; rm -f build/.bhe; fi
D=build/probe; mkdir -p $D
addr() { local a; a=$(mips-linux-gnu-nm "build/q-$n/bh.us.elf" | awk -v s="$1" '$3==s{print $1; exit}'); echo "0x${a:-0}"; }
for v in "$@"; do n=${v%%=*}; NOPATCH=1 bash "$T/tools/build_src.sh" build "q-$n" ${v#*=} TEST_DRIVER "TEST_LEVEL$L" "TEST_$SC" TEST_DUMP "TEST_DUMP_AT=$((AT - 4))" > $D/$n.build 2>&1 || { tail -5 $D/$n.build; exit 1; }; done
rm -f "$T"/builds/bodyharvest-q-*
for v in "$@"; do n=${v%%=*}; w=$D/run-$n; rm -rf "$w" "$D/${n}_"*; mkdir -p "$w"
  cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"; cp build/q-$n/bh.us.z64 "$w/game.z64"
  ARES_AL_SERIAL=1 nice -n 5 timeout 2400 "$w/ares-test" "$T/benchmarks/era.js" "$w/game.z64" "$D/$n" "$(addr bheTest)" 0 0 $((AT + 12)) "$(addr D_802C4080)" 0 --timeout 3600 > "$w/log.txt" 2>&1 &
done; wait
python3 - "$AT" "$@" <<'PY'
import csv, sys
at = int(sys.argv[1]); names = [a.split("=")[0] for a in sys.argv[2:]]
L = lambda n: [{k: int(v) for k, v in x.items()} for x in csv.DictReader(open(f"build/probe/{n}_steps.csv"))]
D = lambda n: bytes.fromhex(open(f"build/probe/{n}_aliens.hex").read())
ref, d0 = L(names[0]), D(names[0]); keys = [k for k in ref[0] if k not in ("cpu", "step")]
for n in names[1:]:
    b = L(n); m = min(len(ref), len(b)) - 1
    print(f"{n:10s} steps {len(b)}; first difference from {names[0]}:", {k: f for k in keys if (f := next((i for i in range(m) if ref[i][k] != b[i][k]), None)) is not None} or "none")
    d = D(n); shown = 0
    for s in range(16):
        for i in range(255):
            o = s * 0x5000 + i * 0x50; x, y = d0[o:o+0x50], d[o:o+0x50]
            if x != y and shown < 8:
                print(f"   step {at-4+s} alien {i} type {x[0x1a]:x}/{y[0x1a]:x}: " + " ".join(f"+{j:02x}:{x[j:j+2].hex()}/{y[j:j+2].hex()}" for j in range(0, 0x50, 2) if x[j:j+2] != y[j:j+2])); shown += 1
PY
