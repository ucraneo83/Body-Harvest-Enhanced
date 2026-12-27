# Changelog
## Unreleased
- Even aiming for the guns of vehicles, both ways (AIM_GUNS). Same top speeds.
- Even aiming up and down on foot (AIM_HEIGHT). The aim slows down on an alien, on foot and for turrets (AIM_SLOW), with a switch in the options.
- Fixed: Adam shook on the screen while the camera turned (all builds with SMOOTH30). Found by the user on 2026-12-25.
- Room for Mistakes (ROOM): every start of a stage has at least 10 humans to lose. The limit goes up, the losses stay. Switch in the options.
- "Try Again" after Game Over (TRY_AGAIN). The game saves when a stage's beacon has landed, and a beacon that cannot save says so
  (BEACON_HELP). An arrow to the objective (OBJECTIVE_ARROW). Difficulty, saving and the arrow can be changed in the options.
- One damaged byte no longer empties all three files. Only changed parts are written, and the controller works meanwhile (SAFE_SAVES).
- `tools/progress.sh`, `tools/save_test.py`, `tools/warp_look.sh`. The list of release features is in `tools/features.txt`.
- Fixed: the game could freeze when two vehicles, or the player and a vehicle, were stuck in each other. The original has this
  fault, and so do all earlier enhanced ROMs (SAFE_COLLISION).
- Steer with C-Left/C-Right while aiming a turret; an even aiming curve on foot; C-Left and C-Right together put the vehicle
  camera back; the camera on foot starts faster. "Controls: Classic" in the options gives the original's controls.
- Scene tests CONTROLS and STUCK, and `tools/keys.sh` for menus.
- Fixed: with SMOOTH30, pictures could still be drawn while a building's inside, the map or the inventory was being
  loaded over the data they used.
- Fixed: with SMOOTH30, reflections on shiny creatures, growing or shrinking boss parts (America, the Comet) and the
  Crocodile tank's treads could show the state of a later step. ROM 27b8b18b still has this for boss parts and treads.
- FAST_CULL gives exactly the original's answer. Before, it could count an extra building as visible, which changed
  the collision shapes the game makes.
- Fixed: the original reads a few variables it never sets, and in moved code they gave other results. Java's Locusts flew
  at another height than in the original in all earlier enhanced ROMs. Stepping off roofs, creatures turning at
  building corners and people put down next to buildings could change with any added code. Every variable of the game now
  keeps the lower half of its original address, which rules this out for all of them, and each build is checked for it.
- Fixed: with SMOOTH30, building shapes made while driving had slightly other heights than in the original. ROM 27b8b18b
  still has this, and vehicles or people could still turn or land differently in it.
- Scene tests: interiors, all five bosses to the end of the level, a long session, and every vehicle really driven.
- Fixed: with SMOOTH30, building shapes used for collisions could be overwritten, so people and vehicles collided
  with buildings wrongly. All earlier SMOOTH30 ROMs have this bug.
- Fixed: with faster steps, the vehicle shadows kept for a level could come out wrong. Any earlier faster ROM may have
  this.
- Fixed: with SMOOTH30, a tree could be drawn for one picture in the place of another, or garbled.
- Each picture's sky has its own palette.
- TEST_STALE finds memory that changes while a stored scene still needs it.
- Era test driver: identical input per game step in any build and level, with a step-by-step comparison.
- TERRAIN_CACHE (needs the Expansion Pak), FAST_CULL, FAST_TERRAIN: the harvester's arrival stays close to full
  speed, and every outdoor step in Greece is about 3 ms cheaper than the original. Same terrain and sky colours.
- Fixed: the radar could flicker empty with SMOOTH30.
- SMOOTH30 (prototype, needs the Expansion Pak): 30 pictures per second outdoors with the game
  still at 20 steps per second. Falls back to the original behaviour without the pak.
- `motion`, `soak` and `combat` tests.
- POLL_PACING: controller reads paced to about 9 per game frame instead of 41. Saves
  1.14 ms of CPU time per frame in the Greece walk (emulator). Rumble untested.
- Source build from the pinned decompilation; original ROM reproduced byte for byte.
- BPS writer encodes moved data, so patches do not carry game data.
- Per-frame benchmark tool using the game's own timers.
- `exp-cap30`: measurement probe only (not an enhancement).
