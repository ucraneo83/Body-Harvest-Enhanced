# How enhanced code is added
- Pinned source: jaytheham/body-harvest-decompilation 1345e6e (no license; do not publish
  its code). Our changes are in `patches/src` (not in the public repository), new code in `src/bhe`.
- `BHE="FEATURE ..."` turns features on. With none, the build matches the retail ROM exactly.
- `tools/bhe_ld.py` links `src/bhe` into one block behind core's code, in a gap of 64 KB. All variables of the game lie
  exactly 64 KB above their retail addresses; `tools/layout_check.py` checks it after every build. Why: KNOWLEDGE.md,
  "Variables the original never sets".
  Core's code stays where it was, apart from what we change in it. Changed code in an overlay may shrink but not grow
  past the start of that overlay's data; then the link stops.
- Prefer redirecting an existing call over changing the size of an original function.
- RAM: outdoor levels leave about 97 KB free below the Z-buffer (Java and Siberia are the
  tightest), so about 33 KB remain with the 64 KB gap. Computed from segment sizes. The gap itself holds about 34 KB
  now, so about 30 KB of it are free for later features.

## POLL_PACING
The controller thread (priority 5, above the game's 4) restarted a read as soon as one
ended: 41 reads per game frame. It now waits 4 ms between reads, about 9 per frame, so input
is at most about 5 ms old. While rumble is active the original full rate is kept, because
rumble strength is timed by counting reads. Idle counters are scaled. Rumble is NOT tested yet.

## Full feature set (build name `enhanced`)
The list is `tools/features.txt`. All scripts read it.
- SMOOTH30: smooth30.md. TERRAIN_CACHE, FAST_CULL, FAST_TERRAIN: PERFORMANCE.md.
- TURRET_STEER, AIM_CURVE, AIM_HEIGHT, AIM_GUNS, AIM_SLOW, VIEW_RESET, FAST_CAMERA, CONTROL_MENU: CONTROLS.md. `bheEnhancedControls()` is asked at every step, so
  the options entry works at once.
- SAFE_COLLISION: stops a freeze of the original, KNOWLEDGE.md, "Vehicles stuck in each other". Not tied to the options entry.
- SAFE_SAVES (save.c), TRY_AGAIN, BEACON_HELP, OBJECTIVE_ARROW, ROOM (progress.c): PROGRESS.md. The hooks take the place of existing calls with
  the same arguments, so no overlay grew.
