#!/bin/bash
# Pictures of the start at a beacon, as after loading a save: original above, enhanced below (WSL).
#   tools/warp_look.sh LEVEL BEACON     sheet in build/warp/LEVEL-BEACON.png
set -euo pipefail
T=$(cd "$(dirname "$0")/.." && pwd); cd "${BH_SRC:-$HOME/bh/decomp}"; L=$1; B=$2; D=build/warp; mkdir -p "$D"
for kind in orig enh; do
  name=w-$L-$B-$kind; f=""; [ $kind = orig ] || f=$(cat "$T/tools/features.txt")
  NOPATCH=1 bash "$T/tools/build_src.sh" build "$name" $f TEST_DRIVER "TEST_LEVEL$L" "TEST_WARP=$B" > "$D/$name.build" 2>&1 || { tail -9 "$D/$name.build"; exit 1; }
  w=$D/run-$name; mkdir -p "$w"; cp "build/$name/bh.us.z64" "$w/game.z64"
  cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"; cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"
  a=0x$(mips-linux-gnu-nm "build/$name/bh.us.elf" | awk '$3=="bheTest"{print $1}')
  ARES_AL_SERIAL=1 nice -n 3 timeout 900 "$w/ares-test" "$T/benchmarks/warp.js" "$w/game.z64" "$D/$name" "$a" --timeout 1200 > "$w/log.txt" 2>&1 &
done
wait
python3 - "$D/w-$L-$B" "$D/$L-$B.png" <<'P'
import glob, sys
from PIL import Image
W = Image.new("RGB", (6 * 324, 2 * 244))
for r, k in enumerate(("orig", "enh")):
    for i, p in enumerate(sorted(glob.glob(f"{sys.argv[1]}-{k}_*.png"))): W.paste(Image.open(p).convert("RGB").resize((320, 240)), (i * 324, r * 244))
W.save(sys.argv[2])
P
