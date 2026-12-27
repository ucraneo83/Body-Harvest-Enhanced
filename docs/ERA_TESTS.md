# Era and vehicle tests

`tools/build_src.sh era 1 2 3 4 5` builds and runs four test ROMs per level: the original code, the enhanced
code, the enhanced code with TEST_COMPARE, and with TEST_STALE. All run in the emulator.

## What the test does
`src/bhe/testdrive.c` (feature TEST_DRIVER) plays inside the game and gives every build the same input at the same
game step. It walks, runs both kinds of sky fade, then for each vehicle type in the level brings one over, uses the
game's own boarding, drives and fires for 90 steps, and gets out. The Comet starts in the Alpha I, its only vehicle,
which is driven for 600 steps. Health and fuel are kept full.

Every step it logs the player's position and heading, and checksums of all vehicles, all aliens and people, and the
finished building shapes. `tools/era_report.py` compares the logs. Random numbers are reseeded every step and the
level clock follows the steps. The sound code gets random numbers of its own in test builds, because it takes one only
when a sound channel is free, which depends on real time.

Left out: the training targets and the parked plane in Greece, the cable car and the parked Zero in Java, and the
Scud missile and train in Siberia. They are fixed or scripted. Boarding the cable car or the Zero this way (I did
not separate the two) hangs the original as well.

## First results, 2026-12-22 (clone commit 5acf037d9, ROM 656c9505)
The results of the current code, these five included, are further down under "Interiors, bosses and long play".
| Era | Steps compared | Different | Vehicle types | CPU per step, original | CPU per step, enhanced | Steps over 50 ms | Pictures/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Greece | 2149 | 0 | 10 | 38.6 ms | 33.4 ms | 56 → 0 | 20.0 → 29.9 |
| Java | 1999 | 0 | 10 | 36.6 ms | 32.1 ms | 62 → 23 | 20.0 → 29.9 |
| America | 2426 | 0 | 13 | 38.2 ms | 34.3 ms | 14 → 2 | 20.0 → 28.7 |
| Siberia | 2454 | 0 | 13 | 34.1 ms | 30.5 ms | 1 → 0 | 20.0 → 30.0 |
| The Comet | 1164 | 0 | 1 | 31.0 ms | 25.7 ms | 1 → 1 | 20.0 → 29.9 |
| **Total** | **10192** | **0** | **47** | | | **134 → 26** | |

"Different" counts steps where the player, any vehicle, any alien or person, or any finished building shape differs.
Pictures per second drop below 30 in some America scenes, where the emulator reports more than 33 ms of graphics chip
time per picture. Game speed is not affected there.

- Self-checks: 1,378,659 terrain colours, 366,592 sky colours, 3,304,152 terrain vertices, 2,266,738
  visibility tests and 102,131 trees drawn. Wrong: 0.
- Vehicle shadows kept for the level: 94 in the five eras, 0 different from the original.
- TEST_STALE: 8,609 stored scenes, 8,527 of them checked to the end, 0 blocks changed too early. The rest
  were still waiting for their last picture when it was skipped or when normal play stopped.

## The bug this found: wrong building collisions with SMOOTH30
The game has the RDP draw the shape of nearby building types into memory (`GenerateBuildingHeightmap`), and two
steps later turns the depths into heights in the same memory. SMOOTH30 draws a stored scene later than the original,
and sometimes twice, so raw depths could land on top of finished heights and stay there. People and vehicles then
collided with buildings wrongly.

In America it struck at step 1013 with POLL_PACING, SMOOTH30, TERRAIN_CACHE and FAST_CULL together; leaving out any
one of them moved the timing enough to hide it. ROMs built with SMOOTH30 before clone commit e8c1d9973 have it, including the first
`bodyharvest-smooth30` and `bodyharvest-enhanced` ROMs.

Fix: these drawings go into a list of their own that is submitted once, when the step is finished, and the game
waits for it before it reads the result (`bheOffscreen*` in smooth.c). With the fix switched off, the test reports
the difference again.

`tools/bisect_era.sh LEVEL STEP name=FEATURES...` finds which features change the game, and shows the alien records
that differ.

## The second bug: wrong vehicle shadows
The game copies the model of the vehicle whose shadow it draws into one fixed buffer on every step, while the
previous step's list may still be being drawn. In a level's opening scene each step draws another vehicle type's
shadow, and those are kept for the whole level. The original gets away with it because its steps are slow enough.

With faster steps the race can be lost. In America the enhanced test build kept wrong shadows for vehicle types 1
and 3; another build of the same code happened to keep all 19 right. It depends on timing, so any faster ROM built
before clone commit 5acf037d9 may have it, with or without SMOOTH30. No gameplay check could see it.

Fix: two steps in a row never use the same buffer (`src/bhe/shadow.c`). `tools/shadows.py` compares the 19 kept
shadows with the original's, byte for byte.

## The third bug: trees drawn in another tree's place
The game keeps up to 150 nearby trees in a pool and gives a slot to another tree as the player moves. Falling trees
are turned in place. A stored scene could then draw a tree where another one stands. A slot can also change from a
matrix to four vertices, and drawing that with the old list would give a garbled tree for one picture. TEST_STALE
found this in America, Java and Siberia; I did not catch it in a screenshot.

Fix: stored scenes draw a copy, made again only when the game changes the tree (`bheTree` in smooth.c). TEST_COMPARE
checks every tree drawn against the game's own.

## TEST_STALE: memory a scene still needs
These bugs, and the radar one before them, come from the same thing: a scene points to memory the game changes before
the scene has been drawn for the last time. TEST_STALE looks for that everywhere. It walks each finished display
list, takes a checksum of every block outside the step's own memory (models, textures, palettes, matrices), and
compares again when the last picture of that scene is done.

With the shadow and radar fixes switched off it reports both. It also found the sky palette, which the game copies in
at any screen refresh, so a queued picture could take its sky colours one fade step early. Each picture now has its
own copy.

It does not cover memory the RDP draws into: the picture and depth buffers, building shapes (compared step by step
above) and shadows (compared at the end of the run).

Commands above 0x100 in its report are ordinary lists, one picture per step, as the original draws. The blinking
radar palette (0x801444xx, 1f0) and a few trees and the sky palette at level start (101, 1f0) show up there. The
original changes them in the same way while it draws, so they were left alone.

## Interiors, bosses and long play: tools/scenes.sh
`tools/scenes.sh [-j JOBS] SCENE:LEVEL...` runs the same comparison for scenes the era test does not reach. It builds
first, runs several emulators side by side, and reuses a run when neither the ROM nor the script has changed.
`tools/scene_report.py` prints the comparison. `tools/scene_probe.sh SCENE LEVEL STEP name=FEATURES...` shows which
records differ, and between which features.

- INSIDE: goes to up to 14 doors that lead to different interiors, walks in through the game's own door code, moves
  about and presses A for 110 steps, and leaves. After each move to a far door it does what the game's own warp does.
- BOSS: starts the level as "replay boss" in the menu does, circles and fires for 500 steps, then kills the boss part
  by part with the game's own function and lets the level end.
- LONG: Greece, 7,900 steps: interiors, walks, vehicles, and in turn the pause menu, the map and the inventory.
- DRIVE: every vehicle type of a level where it can move: cars on open ground, boats on water, aircraft in the air.
  A ride of 140 steps that covers less than 600 units is tried again elsewhere. The report lists the distances.

### Results, 2026-12-22 (current code)
| Scene | Steps compared | Different | CPU per outdoor step, original | enhanced | Outdoor steps over 50 ms | Early changes |
|---|---:|---:|---:|---:|---:|---:|
| LONG Greece | 7900 | 0 | 39.6 ms | 36.8 ms | 138 → 92 | 0 |
| INSIDE Greece | 3422 | 0 | 40.0 ms | 37.3 ms | 55 → 44 | 0 |
| INSIDE Java | 1847 | 0 | 43.8 ms | 41.9 ms | 84 → 89 | 0 |
| INSIDE America | 3098 | 0 | 43.6 ms | 40.8 ms | 66 → 34 | 0 |
| INSIDE Siberia | 3266 | 0 | 38.6 ms | 35.6 ms | 23 → 16 | 0 |
| BOSS Greece | 1882 | 0 | 43.6 ms | 32.6 ms | 201 → 2 | 0 |
| BOSS Java | 1782 | 0 | 48.3 ms | 37.1 ms | 412 → 81 | 0 |
| BOSS America | 1782 | 0 | 46.2 ms | 36.3 ms | 342 → 4 | 0 |
| BOSS Siberia | 1782 | 0 | 42.3 ms | 31.7 ms | 119 → 2 | 0 |
| BOSS The Comet | 1754 | 0 | 37.2 ms | 34.9 ms | 5 → 0 | 0 |
| DRIVE Greece | 2293 | 0 | 36.6 ms | 33.9 ms | 36 → 26 | 0 |
| DRIVE Java | 3580 | 0 | 42.1 ms | 40.1 ms | 226 → 198 | 0 |
| DRIVE America | 2796 | 0 | 36.3 ms | 33.9 ms | 29 → 17 | 0 |
| DRIVE Siberia | 2824 | 0 | 35.4 ms | 32.6 ms | 27 → 20 | 0 |
| ERA Greece | 2150 | 0 | 35.8 ms | 31.8 ms | 3 → 0 | 0 |
| ERA Java | 1999 | 0 | 34.6 ms | 31.1 ms | 28 → 10 | 0 |
| ERA America | 2427 | 0 | 35.8 ms | 32.6 ms | 3 → 1 | 0 |
| ERA Siberia | 2454 | 0 | 32.4 ms | 29.4 ms | 0 → 0 | 0 |
| ERA The Comet | 1164 | 0 | 28.4 ms | 24.8 ms | 1 → 1 | 0 |
| **Total** | **50202** | **0** | | | **1798 → 637** | |

- "Different" counts steps where the player, any vehicle, any alien or person, or any height of any finished building
  shape differs. "Early changes" is TEST_STALE: memory changed before the last picture of a stored step.
- CPU times are from the test builds and include the test's own work in both columns. For the speed of the real ROM see
  BENCHMARKS.md. INSIDE Java has more slow steps than the original (89 against 84), although its mean is lower.
- 69 buildings entered and 68 left (in Java the scene ends in the eighth, where the game goes on to its level ending).
  LONG opened the pause menu, the map and the inventory 18 times. All five bosses were killed and the levels ended.
- Vehicles really driven: 45 of 46 types in DRIVE and the Comet's one in ERA. The missing one, type 1 in Java, is a fixed gun.
- Self-checks in 18 scenes (all but LONG): 28,817,655 visibility tests, 11,809,504 terrain vertices, 196,658 trees,
  1,537,280 sky colours and 17,851 terrain lighting runs. Wrong: 0. These builds also played identically.
- TEST_STALE in 18 scenes: 29,872 stored steps, 29,588 of them checked to the end, 0 early changes.
- With random delays (`-k "longdelay enhlong"`), INSIDE Java and DRIVE Java: identical, for the original and for the
  enhanced code.

### Again on 2026-12-23, with the controls and SAFE_COLLISION
All 19 scenes were run again in the original and the full enhanced build: 50,202 steps, 0 different. These scenes do not use R or
the C buttons, so the new controls must not show in them, and do not. The self-check and TEST_STALE columns above are
from 2026-12-22. That code has not changed since, and both were run again in the four CONTROLS scenes.

- CONTROLS (levels 1 to 4): the ride of DRIVE, with R and the C buttons. Classic is identical to the original in all
  11,224 steps. Enhanced must differ, see CONTROLS.md. Self-checks: 0 wrong. TEST_STALE: 0 early changes. Both of these
  builds played exactly like the enhanced one.
- STUCK (level 2 only): gets out of a vehicle that is stuck. The original freezes at step 1807 and must do so in this
  test; the enhanced build plays on to the end, 3,779 steps.

### The freeze this found
CONTROLS froze in Java in the enhanced build only, at step 1859. The new steering was not at fault: it had left an earlier vehicle
in another place, and the next one got stuck. Getting out a little earlier froze the plain original and ROM 305b756d as well.
My first fix covered only getting out. STUCK then froze again at step 2740, through two vehicles wedged in each other. The
fix is now in the collision calculation both share (KNOWLEDGE.md).

### Bugs these scenes found
- **Pictures drawn during a load.** Entering a building, the map or the inventory ends normal play. Finished steps
  still had pictures to come, and those were drawn after the game had begun to load other code and models over the
  outdoor ones. The original shows two black pictures first, and counts on every older list being done by then. Now an
  ordinary step starts only when every stored picture has been drawn (`picturesLeft` in smooth.c).
- **Reflections.** Shiny creatures keep their reflection vectors in a shared table (`D_8014D550`) that is rewritten on
  every step. A stored scene now has its own copy (BHE_KEEP). In the fight with the Greek boss the old build used
  about 4,460 vectors that had already changed.
- **Extra objects in view.** FAST_CULL widened the camera's cone by 0.18 degrees so that it never hid anything the
  original shows, and I accepted that it showed a little more. But the game has a building's collision shape made when
  the building comes into view, so one extra building changed the shapes in memory (Greece, step 3208). The test now
  gives exactly the original's answer and leaves the few points near the edge to the original code. `tools/cone_test.sh`
  compares it with the original formula and the ROM's own tables: 0 wrong in 48 million cases, either way.
- **Growing boss parts and tank treads.** The game rewrites a few places inside the loaded models on every step: seven
  matrices that set the size of boss parts (four in America, three in the Comet), and the texture position of the
  Crocodile tank's treads in Greece. A stored scene could be drawn with the size of a later step. The 14 model commands
  that read them now go through segment 8, which no model uses, and every stored step has its own copy
  (`bheModelsLoaded` in smooth.c). I searched the source for every other write into model memory outdoors and found none.

  My first version of this fix did nothing. The positions of the 14 commands in its table were counted from a wrong
  start, and the code leaves a command alone when it is not the expected one, without a word. ROM 27b8b18b has that
  version. Running TEST_STALE again after the fix showed it: 282 early changes in the America boss fight, 110 in the
  Comet's, 262 with the Crocodile tank. With the right positions all three are 0. `tools/moving_check.py` now compares
  the table with the ROM's own commands in every build, and fails on the old table.
- **Building shapes made while driving.** The game does not set the scale for projections when it draws a building's shape
  into memory. In a vehicle it gets the one left by the drawing of the vehicle's shadow, which is coarser. SMOOTH30 draws
  shapes in a list of their own and always used the one that applies on foot, so heights came out up to 4 units
  different along an edge (Greece, step 1277). The list now takes the scale the game had at that point. The test had seen
  only every 61st height; it now covers all of them.
- **Boss models** are loaded over the level's during normal play (`AddBossComponent`). All pictures are drawn first
  (`bheDrawAll`). This is a precaution: in the
  fights with the Greek and the Java boss no stored step was found using memory that this loading overwrote.

- **Variables the original never sets.** The original has a few local variables that it reads without setting. They
  hold what earlier code left on the stack, and in three places that can be half of an address, which every added line
  of code changes (KNOWLEDGE.md):
  - stepping off a roof or bridge: step down or fall;
  - a creature or person walking into a building's corner: which way it turns;
  - the height at which Java's Locusts fly. This one was already different in the enhanced ROMs before this fix, and in
    my "original" test builds as well, so no comparison could show it.

  The first one gave the trouble away: the self-check build of the Java interiors has more code, and played differently
  from step 1276 on. My first fix corrected the value when it was an address in one of four tables. I had all 114 places
  read where GCC suspects an unset variable, and thought that was all of them. The DRIVE scenes proved otherwise: a creature in Java turned
  by the address of a fifth table, and a person in America was put down at a height that was the address of
  `D_80052B34`, through a variable no compiler warns about.

  So now nothing is corrected one by one. The new code sits in a gap of 64 KB, and every variable of the game lies
  exactly 64 KB above its retail address (`tools/bhe_ld.py`). The lower halves are the same, whoever reads them.
  `tools/layout_check.py` compares all of them after each build, and the build fails if one is off. Three cases needed a
  correction in the code, because they do not hold the address of a variable: the Locusts' height and the place of
  people who leave a building without a door (halves of return addresses; America, step 1531 of DRIVE), and an unset
  pointer the game loads four bytes through when a building is entered (`func_800105F0`). Code still lies elsewhere than
  in the retail ROM, and differently in the reference and the enhanced build. So another case of this kind would show as
  a difference between those two, but only in a scene that reaches it.

  Does the test see it? With every variable moved by 32 KB (`-k enhmoved`), INSIDE Java plays differently from step 1276
  on and lasts 1,984 steps instead of 1,848: a vehicle falls off a roof where it stepped down before. DRIVE Java differs
  from step 2664 on, where a creature turns another way. DRIVE America stays the same. Moved by 12 KB the
  values differed too, but every decision happened to come out the same, in all four scenes tried. So a build with moved
  variables can pass by luck; the layout check cannot.

### A fault in the test itself
Until 2026-12-22 the test builds saved the game's random state before each sound update and put it back afterwards. The
sound update can wait for the cartridge when it starts new music, for example just after a building, and the game goes
on meanwhile, so putting the state back rewound the game's random numbers. A few people then turned another way in some
builds. The enhanced game itself was not involved.

`-k "orig delay"` runs the original against itself with a random delay of up to 5.6 ms in every step. If those two ever
differ, the test or the original depends on real time there, and a difference in the enhanced game proves nothing.

### A gap in the vehicle test
The era test above brings each vehicle to the player wherever he stands. Going through the logs showed that 14 of the
47 types moved 13 units or less there: they stood against a wall or a tree, the boats were on land, and the planes had no runway.
They were boarded, turned and fired, and nothing differed, but they were not driven. The DRIVE scenes close that gap.

## Rules that follow
- Behaviour of the original can depend on where code lies. The reference build is laid out so that the lower halves of
  addresses are as in the retail ROM, and so is every other build. `-k enhmoved` puts the variables elsewhere: that must
  show a difference in INSIDE:2 and DRIVE:2, or the test could not see the problem.
- A list of known cases is not a proof. Prefer a fix that rules the whole class out, and a check that covers everything.
- Check in the log that the thing under test really happened. "Boarded" was not "driven".
- Run the check that found a bug again after the fix. Code that quietly skips what it does not recognise needs a check
  that it recognised something.
- "Shows a little more" is not harmless: the game acts on what is in view. Fast versions must give the same answer.
- Anything the CPU reads back from an RDP drawing must be drawn once, in its own list.
- Anything the game clears and refills on every step must go through BHE_KEEP.
- Faster steps can lose races the original wins by being slow. After any speed gain, run the era tests again.
- "Identical when tested alone" is not enough. Test the full feature set in every era.

## Not covered
A whole mission, Rumble Pak, a real console.
