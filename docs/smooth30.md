# SMOOTH30: 30 pictures per second from 20 game steps

Prototype, 2026-12-22. Needs the Expansion Pak; without it the original frame thread runs.
Code: `src/bhe/smooth.c` plus one-line hooks in the original files (see the patch).

## How it works
- The game still runs one step every 3 screen refreshes, so speed, timers and balance do not change.
- Each finished step (its display list, vertices and matrices) stays in one of four 142 KB
  blocks at 0x80400000 instead of being overwritten.
- A picture is drawn every 2 refreshes, at 1/3, 2/3 or 3/3 of the way between two steps.
- Blended for each picture: the camera, matrices of tagged objects (vehicles, player, aliens
  and people, walkers), and vertices of tagged groups (ground shadows, walker legs, reticle).
- The sky is 2D tiles, so the game's own sky code runs again for each picture.
- Not blended: camera cuts, objects that move more than 512 units in a step, objects that
  just appeared, explosions and other effects, the HUD.
- If drawing falls 2 steps behind, pictures are skipped. Game speed is never held back.
- Only normal outdoor play uses this. Menus, dialogue, cutscenes, the map and buildings run
  the original path.

- Data the game rewrites in place needs a copy per step (`BHE_KEEP`). Found the hard way: the radar image is
  cleared and refilled on every step, and 3 of 16 pictures of one build showed it empty. The first prototype ROM
  had the same weakness. Anything new that is cleared and refilled each step must go through `BHE_KEEP`.

- Three more kinds of data have copies: nearby trees (`bheTree`), the reflections of shiny creatures (`BHE_KEEP`), and
  the few places inside loaded models that the game rewrites (`bheModelsLoaded`: boss part sizes, tank treads). The
  last are read through segment 8, which every list sets to its step's copy. `tools/moving_check.py` compares the table
  with the ROM in every build.
- When normal play ends (a building, the map, the inventory, dialogue), the next ordinary step waits until every stored
  picture has been drawn, because the game then loads other data over what they use.
- Drawings the CPU reads back must run once, on time: building shapes for collisions go in a list of their own
  (`bheOffscreen*`). See ERA_TESTS.md for the bug that taught us this.
- TEST_STALE must report no changed memory for stored scenes (command below 0x100).

## The camera between two steps (2026-12-25)
The user saw Adam shake while the view went back behind him. Up to ROM fd558658 the finished camera matrix was blended, with two faults:
- **Cut-off digits.** Places on the map reach 7,500 camera units from its middle. The last digit of a matrix is 1/65536, so what blending cuts off moves
  everybody by up to some tenths of a unit, differently in every picture. This also happens when he stands.
- **The short cut across the arc.** Adam's place is blended in a straight line too, so with both moving he was off in two of three pictures.

Now the point the camera looks at, the direction and the distance are blended, a matrix is made from them, and its translation is worked out from
the rotation as it is stored (`blendCamera`, `centreCamera`). The matrix of a full step gets that translation as well.

`tools/camera.sh` records camera and Adam in every picture (scene `TEST_CAMERA`, `TEST_CAMLOG`; `TEST_OLD_BLEND` brings the faults back).
Pixels of a 320x240 picture, change of his movement from one picture to the next, Greece:

| Movement | Before: mean, largest | Now |
|---|---|---|
| Standing, C-Left, then C-Down | 0.89, 2.80 | 0.01, 0.06 |
| Running, C-Down | 0.76, 2.72 | 0.01, 0.11 |
| Running, Z | 0.86, 3.17 | 0.00, 0.04 |
| Turned around, running on | 0.30, 2.63 | 0.01, 0.11 |
| Running in a curve | 1.37, 2.74 | 0.01, 0.20 |
| Turned while running, comes back | 1.02, 3.88 | 0.22, 2.28 |
| Aim, then stand / run | 2.36 / 2.12, 13.57 / 12.91 | 0.88 / 0.84, 12.16 / 11.95 |

What is left in the last two rows is the camera's own zoom, which starts and stops at once; his path is even (looked at picture by picture for
"aim, then run" and "turned while running"). Standing, jump from picture to picture (`tools/camera_still.py`): Greece 1.91 to 0.01, America 1.14 to 0.00, Siberia 0.30 to 0.01.
All 19 scenes of `tools/scenes.sh` play like the original (50,204 steps). Outdoor steps over 50 ms: original 1,789, ROM 394689b8 736 (738 before the fix).
INSIDE Java again has more than the original, 118 against 83 (107 before the fix).
Not covered: rounding inside the graphics chip, which the original has too, and a real console.

## Memory
Sets 4 x 0x22B00, bookkeeping and the thread's stack, all above 0x80400000. TERRAIN_CACHE uses
0x80500000. The code is in the bhe block in the low 4 MB (a gap of 64 KB, 23 KB of it used; 33 KB stay free in the tightest level).

## Tests
`build_src.sh motion`, `soak` and `combat`; results in BENCHMARKS.md. `TEST_4MB` builds a ROM
that behaves as if the pak were missing.
