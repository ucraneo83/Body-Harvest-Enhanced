#!/bin/bash
# Build from the pinned decompilation plus patches/src/*.patch. Run in WSL.
#   tools/build_src.sh setup              clone, pin, apply our patches, extract the ROM
#   tools/build_src.sh build NAME [FEATURE ...]   e.g. build poll-pacing POLL_PACING
#                                         no FEATURE = original game, must match the retail hash
#   tools/build_src.sh export             save the clone's commits to patches/src
#   tools/build_src.sh profile NAME [SECONDS]     headless CPU profile of a built ROM
#   tools/build_src.sh frames SECONDS NAME...     per-frame CPU/graphics time, builds run in parallel
#   tools/build_src.sh motion SECONDS BURST NAME...   picture pacing and consecutive screenshots
#   tools/build_src.sh era LEVEL...               step-by-step comparison with the original (1-5)
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
src=${BH_SRC:-$HOME/bh/decomp}
rom="$here/original/Body Harvest (USA).z64"
upstream=https://github.com/jaytheham/body-harvest-decompilation.git
pin=1345e6efa87dedf7a426c5d3d24fa946fe366d73
export PATH="$HOME/bh/dvenv/bin:$PATH"   # Python 3.12 with tools/windows-equivalent pins
cmd=${1:?see header}; shift
case $cmd in
setup)
  [ -d "$src" ] || git clone -q "$upstream" "$src"
  cd "$src"; git checkout -q -B enhanced "$pin"
  git -c user.name=bhe -c user.email=noreply@localhost -c core.whitespace=cr-at-eol am -q --keep-cr "$here"/patches/src/*.patch
  cp "$rom" baserom.us.z64
  make extract-fast HOSTCC=gcc ;;
build)
  name=${1:?name}; shift; cd "$src"
  mkdir -p build; exec 9> build/.lock; flock 9 # one build at a time in a source copy: two would mix their objects
  # make does not track changed feature flags, so rebuild our C files when they change
  if [ ! -f build/.bhe ] || [ "$(cat build/.bhe)" != "$*" ]; then
    { git diff --name-only "$pin" -- src; find src/bhe -name "*.c" 2>/dev/null; } | sort -u | xargs -r touch; mkdir -p build; echo "$*" > build/.bhe; fi
  verify=(); [ $# -eq 0 ] || verify=(VERIFY=no_verify)
  mkdir -p build
  make --jobs 8 QUIET=1 HOSTCC=gcc "HOSTCC_CHECK_FLAGS=-m32 -D__clang__" "BHE=$*" "${verify[@]}" > build/log.txt 2>&1 \
    || { rm -f build/.bhe; tail -30 build/log.txt; exit 1; }
  mkdir -p "build/$name"; cp build/bh.us.{z64,elf,map} "build/$name/"
  case "$*" in ""|*TEST_PAD*|TEST_SHIFT) ;; *) # every variable at its retail address plus 64 KB, see tools/bhe_ld.py
    if [ -f build/original/bh.us.map ]; then python3 "$here/tools/layout_check.py" build/original "build/$name" || exit 1; fi ;; esac
  if [ -f build/original/bh.us.z64 ] && [ -f src/bhe/smooth.c ]; then python3 "$here/tools/moving_check.py" . || exit 1; fi
  [ -z "${NOPATCH:-}" ] || exit 0 # test ROMs need no patch file
  python3 "$here/tools/build.py" "$rom" --from-rom "build/$name/bh.us.z64" --name "$name" ;;
export)
  cd "$src"; rm -f "$here"/patches/src/*.patch
  git format-patch -q --zero-commit -N -o "$here/patches/src" "$pin" ;;
profile)
  name=${1:?name}; cd "$src"
  bash tools/ares-cpu-profiler/run.sh "build/$name/bh.us.z64" "build/$name/bh.us.elf" "build/cpuprof/$name" "${2:-10}" ;;
frames|motion|soak|combat)
  # frames SECONDS NAME...        per-frame CPU and graphics time from the game's own timers
  # combat SECONDS NAME...        walks to the nearest enemy wave and fights
  # soak SECONDS NAME...          actions and mode changes (SECONDS is ignored)
  # motion SECONDS BURST NAME...  which picture is on screen at each refresh, plus BURST screenshots
  secs=${1:?seconds}; shift; burst=
  if [ "$cmd" = motion ]; then burst=${1:?burst}; shift; fi
  cd "$src"; mkdir -p "build/$cmd"; list=()
  for name in "$@"; do
    w=build/$cmd/run-$name; rm -rf "$w"; mkdir -p "$w"
    cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"
    cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"; cp "build/$name/bh.us.z64" "$w/game.z64"
    addr() { local a; a=$(mips-linux-gnu-nm "build/$name/bh.us.elf" | awk -v n="$1" '$3==n{print $1; exit}'); echo "0x${a:-0}"; }
    args=("$(addr D_80052A8C)" "$(addr cpuFramePrepTime)" "$(addr gfxTaskLatency)" "$(addr gameplayMode)")
    if [ "$cmd" != frames ]; then args=("${args[@]}" "$(addr bheStats)" "$(addr D_80052B34)"); fi
    if [ "$cmd" = combat ]; then args+=("$(addr alienWaves)" "$(addr vehicleInstances)" "$(addr alienInstances)" "$(addr currentShieldWallIndex)" "$(addr bheProbes)" "$(addr bheCompare)"); fi
    if [ "$cmd" = motion ]; then args=("$burst" "${args[@]}"); fi
    ARES_AL_SERIAL=1 timeout 1500 "$w/ares-test" "$here/benchmarks/$cmd.js" "$w/game.z64" "build/$cmd/$name" "$secs" \
      "${args[@]}" --timeout 3600 > "$w/log.txt" 2>&1 &
    ext=$cmd.csv; [ "$cmd" = soak ] && ext=soak.txt; [ "$cmd" = combat ] && ext=motion.csv
    list+=("build/$cmd/${name}_$ext")
  done
  wait; rm -rf "build/$cmd"/run-*/ares-test
  report=$cmd; [ "$cmd" = combat ] && report=motion
  python3 "$here/tools/${report}_report.py" "${list[@]}" ;;
era)
  # era LEVEL...  builds and runs original, enhanced and self-check test ROMs for levels 1-5, then compares
  cd "$src"; mkdir -p build/era; full=$(cat "$here/tools/features.txt")
  for n in "$@"; do
    "$0" build "t-orig-$n" TEST_DRIVER "TEST_LEVEL$n" | tail -1
    "$0" build "t-enh-$n" $full TEST_DRIVER "TEST_LEVEL$n" | tail -1
    "$0" build "t-check-$n" $full TEST_DRIVER "TEST_LEVEL$n" TEST_COMPARE | tail -1
    "$0" build "t-stale-$n" $full TEST_DRIVER "TEST_LEVEL$n" TEST_STALE | tail -1
  done
  rm -f "$here"/builds/bodyharvest-t-*
  for n in "$@"; do
    for kind in ${KINDS:-orig enh check stale}; do
      name=t-$kind-$n; w=build/era/run-$name; rm -rf "$w"; mkdir -p "$w"
      cp tools/ares-cpu-profiler/prebuilt/ares-test "$w/"; chmod +x "$w/ares-test"
      cp -r tools/ares-cpu-profiler/prebuilt/Firmware "$w/"; cp "build/$name/bh.us.z64" "$w/game.z64"
      addr() { local a; a=$(mips-linux-gnu-nm "build/$name/bh.us.elf" | awk -v n="$1" '$3==n{print $1; exit}'); echo "0x${a:-0}"; }
      ARES_AL_SERIAL=1 timeout 2400 "$w/ares-test" "$here/benchmarks/era.js" "$w/game.z64" "build/era/$kind-$n" \
        "$(addr bheTest)" "$(addr bheStats)" "$(addr bheCompare)" 0 "$(addr D_802C4080)" "$(addr bheStale)" --timeout 3600 > "$w/log.txt" 2>&1 &
    done
    wait
    echo "######## level $n"
    [ -f "build/era/orig-$n"_steps.csv ] && [ -f "build/era/enh-$n"_steps.csv ] && python3 "$here/tools/era_report.py" "build/era/orig-$n" "build/era/enh-$n"
    grep -h self-check "build/era/check-$n"_era.txt || true
    python3 "$here/tools/shadows.py" "build/era/orig-$n"_shadows.hex "build/era/enh-$n"_shadows.hex
    grep -h -A64 "memory used" "build/era/stale-$n"_era.txt || true
  done ;;
*) echo "unknown command $cmd"; exit 2 ;;
esac
