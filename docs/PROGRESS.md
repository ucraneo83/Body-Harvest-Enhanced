# Saves, retries, guidance and difficulty (M4)

Studied 2026-12-23, changes 1 to 5 and 7 built the same day, change 6 on 2026-12-24. Section 1 lists them, section 2 is how the original works,
section 3 the tests. Everything about the original is read in the code of the US version unless a line says it was tried.

# 1. Changes

| # | Change | What the player notices | Switch at build | State |
|---|---|---|---|---|
| 1 | **Try Again** after Game Over | "Try Again / Quit". Goes back to the last save at once, or to where this game was started if nothing was saved since | `TRY_AGAIN` | built |
| 2 | **Save by itself** when a stage is cleared | The game saves when the new beacon has landed and shows "Game Saved" | `BEACON_HELP` | built |
| 3 | **Protect the saves** | A damaged save resets only that file, not all three. A save takes about 0.1 s and the controller keeps working | `SAFE_SAVES` | built |
| 4 | **Explain a beacon that refuses** | "Can't save: too many lost" | `BEACON_HELP` | built |
| 5 | **Arrow to the objective** | A green arrow at the edge of the screen points to the objective circle of the map | `OBJECTIVE_ARROW` | built |
| 6 | **Room for mistakes** | A stage or retry starts with at least 10 losses left before Game Over (Hero allows 25 in an era, Easy 40) | `ROOM` | built, changes the balance |
| 7 | **Change the difficulty later** | Easy / Hero also in the options of a file | `CONTROL_MENU` | built |
| 8 | **Checkpoint inside a stage** | Try again from the last completed objective. Kept in the Expansion Pak, gone when the console is switched off | | proposal, prototype first |

Options of a file, last entry "Enhancements": Controls, Difficulty, Room for Mistakes, Auto Save, Objective Arrow. All are on at first.

## How they behave
- **Room for Mistakes** raises the limit, the losses stay as they are and still count in the scores. With 35 of 40 lost the next
  stage starts with 35 of 45. Nothing changes for a player with 10 or more left.
  - It counts when a stage's beacon has landed, at the save before the boss, and at every start from a save or "Try Again".
  - The warnings of the last two losses (sparks, dark sky, closed beacons) end when there is room again. A game that is lost
    already, or a failed mission that ends it, is not saved by this.
  - A new era starts with 25 or 40 as before.
  - A single event can still cost more than 10: the ambulance in Greece costs 12.
  - Saving by hand and starting again gives room again too, so a patient player can go on losing humans.
  - Off gives the original's limits. Off is refused ("Too many humans lost") if the game would then end at once: from 38 lost on Easy,
    23 on Hero.
- **Auto Save** always saves with Room for Mistakes on, because the next stage has enough left in any case.
- **Auto Save skips a bad stage with Room for Mistakes off.** Humans lost count for the whole era, and a file cannot go back. Beacon n of an era with b
  beacons saves by itself only up to limit * (n + 1) / (b + 2) losses: on Hero in Greece 10, 15, 20, on Easy 16, 24, 32.
  Above that it says "Many lost: not saved". Saving by hand still works.
- **Difficulty** counts from the next start of the file. With Room for Mistakes off, changing to Hero is refused with 23 or more losses in the current
  era ("Too many humans lost"): the game would end at once.
- **The arrow** is hidden inside the circle, in boss fights, in the demo, and while a waypoint of the player or of the game
  is set. Some objectives have no circle on the map, and then no arrow.
- **Try Again** skips the best-score table. "Quit" goes on as in the original.
- Pictures: "Try Again" uses the rows of "Are you sure?", the second options page the rows of the first. Both are put back.

## The save format
- Unchanged: 445 bytes, three files, the original's sums. The options use bits 8 (Auto Save off), 9 (arrow off) and 10 (room off).
- Humans lost take one byte per era and per best score. More than 255 are saved as 255. The original cannot get there.
- Blocks 56 to 59 of the cartridge memory, which the original never uses, hold copies of the four blocks that belong to two
  parts at once. Without them, power lost in such a block would damage a second file.
- A power cut while saving can still cost the file being saved. There is no room for a second copy of it.

- Hero with Room for Mistakes off is the original's balance. Next: a prototype of 8.

## Not proposed
- **More save files:** the cartridge memory has 512 bytes, 445 are used and a file needs 122.
- **Saving anywhere with the console off:** the state of the enemy waves, buildings and vehicles does not fit in the 67 free bytes.
- **Weaker enemies in general:** no single enemy or boss has been measured. That needs reports from play first.

## To check before M4 ends
- A Siberia save made after the Reactor puzzle is said to block progress (docs/RELATED.md). Not tried.
- A note in the decompilation says that using a beacon during a boss fight can freeze the game. Not tried.

# 2. How the original behaves

## Saving
- One manual way: on foot at a beacon with A, then "Save". A beacon arrives when a stage is cleared (`LaunchNextBeacon`); an
  era has three or four. The game also saves by itself before the boss (`func_800072CC`, key 0x41).
- Whoever clears a stage and dies before reaching the new beacon loses the whole stage.
- Saved: era, beacon, weapons, ammunition, keys, artifacts, missions done and failed, score, time, humans lost, options.
- Not saved: health, vehicles, buildings, enemy waves. After loading you stand at the beacon with the health of a new start.
- Writing takes at least 0.67 s: 56 blocks with a 12 ms wait each. The controller is not read during that time.
- **One damaged byte erases everything.** `guess_restoreSavedData` checks one sum over the whole memory at power-on. If it is
  wrong, `guess_deleteSavedData` empties all three files and the scores, although each file has its own sum. Tried by running
  the game's own functions on a PC: with one bit changed in the best scores, all three files were empty. Switching
  the console off while it saves can cause this.

## Dying
- Game Over, best scores, title screen, file choice, file details, loading (`LoadAndPlayLevels`, `DoBootToStartMenuSequence`).
- How long that takes is not measured: three tries on 2026-12-23 never reached Game Over. Measure it with the test for "Try again".

## Losing humans
| | Easy | Hero |
|---|---|---|
| Humans lost until Game Over | 40 | 25 |
| Humans a Harvester needs for a Mutant | 8 | 6 |
| Damage the player takes | 60 % | 100 % |
| Damage of the player's weapons | 180 % | 100 % |
| Points | half | full |

- The count lasts for the whole era and never goes down (`D_8004816A`). It is saved with the file.
- Beacons stop saving 2 below the limit, without a message (`ActivateBeacon`). So a Hero file can be saved with 22 lost: 3 more
  end the game, in this and every later stage of the era.
- Single events cost a lot: losing the ambulance in Greece costs 12 (10 and 2 for its crew), a house costs everyone inside, a
  vehicle on the road 2.
- The difficulty is chosen when a file is created and cannot be changed later.

## Finding the way
- "New Objective - Check Map" appears. The map opens on a circle around the objective and plays the briefing.
- Outside the map nothing points there. The player can set a waypoint by hand (R on the map, free view), and the
  scanner then shows an arrow to it. Drone Kings always get a red arrow.

# 3. Tests, 2026-12-23
## On the PC: `python3 tools/save_test.py`
The new code and the game's own save functions run against a simulated cartridge memory.
- One damaged bit, each of the 3,560 places: the original empties all files 3,552 times. The new code never touches another part,
  and the original accepts the repaired memory every time.
- Power off at 81 moments of a save: the other files and the scores are intact every time; the file being saved is the old or
  new one 28 times and empty 53 times. The original: 56 moments, all three files empty 56 times.
- A save in play writes 9 blocks instead of 56, 108 ms of waiting instead of 672. The controller is read 9 times meanwhile.
- Writes that fail are repeated; a memory that stops answering does not stop the game.

## In the emulator: `tools/progress.sh 1 2 3 4 5 1:EARLY 3:EARLY 1:LOST 1:FORGET`
The test clears a stage with the game's own function, waits for the beacon, changes points, weapons, ammunition and mission flags,
and kills Adam. Then one run takes "Try Again" and the other the original's way: Quit, title screen, file, Play.

| Run | Died | After the restart | Steps compared | Result |
|---|---|---|---|---|
| Greece, Java, America, Siberia | after the beacon's save | at the new beacon, 3 lost, points and ammunition of the save | 258, 258, 258, 257 | start and every step identical |
| Comet | nothing saved | at the start | 580 | identical |
| Greece, America, `EARLY` | nothing saved | at the start | 603, 533 | identical |
| Greece, `LOST` | 35 of 40 lost | at the start: "Many lost: not saved" was shown, then the beacon said "Can't save" | 608 | identical |
| Greece, `FORGET` (control) | | going back left out on purpose | | noticed: flags, weapons, objective differ |

- From the last step of play to the first one after it: 2.9 s with "Try Again", 6.5 s through the title with a button press every quarter
  of a second. A person needs longer for the second.
- Menus, looked at in the finished ROM: both options pages, all four entries, the refusal of Hero (forced in a test ROM), and the old
  entries beside them. After a restart of the console the file and the changed options were still there, with the cartridge memory of
  the emulator; no block was written again without need.
- The odd blue and purple ground at the second beacon of Greece is the original's: `tools/warp_look.sh 1 1`.
- `tools/scenes.sh`: all 19 scenes again in the original and this version: 50,203 steps, 0 different. The arrow is on in them.

- Speed (`tools/scenes.sh -k "enh without=OBJECTIVE_ARROW"`): the arrow costs 0.05 ms per step, everything new together 0.06 to 0.3 ms. The three eras
  measured stay 2.5 to 3.3 ms per step faster than the original. Outdoor steps over 50 ms in the 19 scenes: original 1,803, this
  version 725, the build before it 678.
- TEST_STALE in four scenes (ERA Greece, INSIDE Java, BOSS Java, DRIVE Siberia): 0 early changes in stored scenes, and identical play.

## Room for Mistakes, 2026-12-24, ROM fd558658
`tools/progress.sh` logs losses, limit, warning state and fog. LAST: one human left when the beacon lands. BOSSKEY: one left at the
save before the boss.

| Run | Before | After the beacon or save | After "Try Again" |
|---|---|---|---|
| Greece, `LOST` | 35 of 40 | 35 of 45, saved. Later 43 of 45: the beacon refuses | 35 of 45 |
| Greece, Java, America, Siberia, `LAST` | 39 of 40, dark | 39 of 49, warning over, colours back, saved | 39 of 49 |
| Greece, `BOSSKEY` | 39 of 40, dark | 39 of 49, warning over, saved | 39 of 49 |
| Greece on Hero, `LAST+HERO` | 24 of 25, dark | 24 of 34, warning over, saved | 24 of 34 |
| Greece, `LAST+NO_ROOM` | 39 of 40, dark | 39 of 40, still dark, not saved | 0 of 40, at the start |
| Greece, `LOST+NO_ROOM` | 35 of 40 | 35 of 40, not saved, the beacon refuses | 0 of 40, at the start |

- "Try Again" and the way through the title screen were compared in the three Greece runs `LOST`, `LAST` and `BOSSKEY`: same start and every step
  identical (259, 259 and 822 steps).
- The menu, looked at in the finished ROM: all five rows, and the switch is still off after a restart of the console.
- The refusal, in test ROMs with a set number of losses: Room off is allowed at 37 and refused at 38 on Easy, Hero is allowed at 22 and
  refused at 23 with room off, and always allowed with room on.
- `tools/save_test.py`: all good.
- `tools/scenes.sh`: all 19 scenes identical to the original, 50,202 steps. Outdoor steps over 50 ms: original 1,789, this version 738
  (the build before it, against its own run of the original: 1,803 and 725). One scene has more of them than the original: INSIDE Java,
  107 against 83. The two measured builds before had 99 and 89 there.

## Not tested
- Room for Mistakes over a whole era, played. Whether 10 is the right number.
- A stage won by playing; the test calls the game's own function for it. A real cartridge, a flash cart, the Rumble Pak during a save.
- A save of this version in the original ROM: only on the PC, with the original's functions.
- "Try Again" after "Replay Level" and after a boss: same code as "nothing saved", not run on its own.
