# Controls and camera: the original, and what the enhanced version changes

## Changes
All eight are on by default. "Controls: Classic" (open a file, Options, Enhancements) gives the original's controls
back. Each change also has its own switch at build.

| Change | Switch | Original | Enhanced |
|---|---|---|---|
| Steer while aiming a turret: hold R, use C-Left/C-Right | `TURRET_STEER` | no steering while R is held | the original's steering curve, full after 3 steps (0.15 s) |
| Even aiming on foot (R): stick at 1/4, 1/2, full | `AIM_CURVE` | 4, 21, 55 degrees/s | 10, 37 to 44, 58 degrees/s |
| Even aiming up and down on foot (R): stick at 20, 40, 60, 80 | `AIM_HEIGHT` | 2, 14, 44, 44 degrees/s | 8, 23, 43, 44 degrees/s |
| Even aiming of vehicle guns (R), left and right: stick at 20, 40, 60, 80 | `AIM_GUNS` | 3, 27, 93, 132 degrees/s | 17, 60, 128, 132 degrees/s |
| The same, up and down | `AIM_GUNS` | 2, 14, 44, 44 degrees/s | 8, 23, 43, 44 degrees/s |
| The aim slows down on an alien, on foot and for turrets (R) | `AIM_SLOW` | none | 50 % of the speed for a small push, 80 % for a full one |
| Vehicle camera: C-Left and C-Right together | `VIEW_RESET` | nothing; behind needs up to four taps | straight back behind the vehicle |
| Camera on foot: turned after 0.3 s of C-Left/C-Right | `FAST_CAMERA` | 14 degrees | 27 degrees, same top speed (125 degrees/s) |
| Options page "Enhancements", entry "Controls: Enhanced / Classic" | `CONTROL_MENU` | none | bit 7 of the options |

- The choice is bit 7 of the saved options. The original leaves it 0, so older saves start with Enhanced. The demo always
  uses Classic, because it plays back recorded buttons.
- "Slow Aim on Aliens: On / Off" on the same page turns only the slowdown off (bit 11 of the options, 0 in older saves). Classic turns it off too.
- The slowdown uses what the game works out in every step for the crosshair: what a shot would hit. It works within the weapon's range, not for
  humans, dead aliens or buildings, and not left and right on foot while A is held. It never pulls or stops the aim.
- Left and right, a small push does less for a gun than on foot: guns turn more than twice as fast.
- R and a C button pressed in the same moment only steer; they do not turn the view.
- While you steer this way, the road does not straighten the vehicle.
- Unchanged: running speed, vehicle handling, aim help, dead zone.

### Results, 2026-12-23 (`tools/scenes.sh -k "orig classic enh" CONTROLS:1 CONTROLS:2 CONTROLS:3 CONTROLS:4`)
The scene rides every vehicle of an era with R and the C buttons (`tools/controls_report.py` prints the turns).
- Classic: 11,224 steps in four eras, identical to the original.
- Enhanced: the view goes back behind the vehicle in every vehicle except Java's fixed gun, whose view never turns.
- Enhanced: holding R and C-Left for 1.5 s turned most vehicles 44 to 176 degrees. The original turned at most 21 there,
  from bumps and the road. A few turned 9 to 17 degrees or not at all: they have no turning gun, stood against
  something, or were in the air.
- Menus, looked at in the finished ROM: the entry changes, and Classic is still set after leaving the file and opening it
  again, and after a restart of the console (2026-12-23). View Scores works.
- The demo takes the same route as in the original in the 17 pictures compared by eye (64 s).
- Not tried: how it feels in the hand. That needs a person with a controller.

# How the original behaves
Measured 2026-12-22 with `tools/response.sh original enhanced` (emulator, Greece, on foot); vehicle figures are
calculated from the game's code and not measured.

## Results for AIM_HEIGHT and AIM_SLOW (2026-12-25, ROM 41e791a8, emulator)
`tools/scenes.sh -k "without=AIM_SLOW enh classic" AIM:1`, then `tools/aim_report.py REFERENCE_steps.csv ENH_steps.csv`. Greece, one alien or
human held near the crosshair, 14 parts of 70 steps. Speed compared with the same step without AIM_SLOW:

| Crosshair | Speed |
|---|---|
| Beside an alien | 100 % |
| On an alien, stick 25 / 35 / 45 / full | 61 / 66 / 71 / 80 % |
| On an alien, running and turning with A held | 100 % |
| On an alien, option off | 100 % |
| On a human | 100 % |

- The same on foot and with a vehicle's gun (type 11), left and right and up. Up on foot with the stick at 25: 11.0 degrees/s, original 3.4.
- Classic: original speeds in every part. The control scenes in Greece, Java, America and Siberia are identical to the original with Classic (11,225 steps).
- All 19 scenes of `tools/scenes.sh` play like the original (50,203 steps). Outdoor steps over 50 ms: original 1,789, this ROM 649. One scene
  is worse than the original, as in earlier builds: INSIDE:2 (Java) has 95 against 83.
- "Slow Aim on Aliens: Off" is still off after a restart.
- Not tested: real console, how it feels in the hand, the slowdown in other eras and other vehicles.

## Results for AIM_GUNS (2026-12-26, ROM 8839239b, emulator)
`tools/scenes.sh -k "without=AIM_GUNS enh classic" AIM:1`, parts 14 to 21: gun of vehicle type 11 in Greece, no slowdown. Measured, degrees/s:

| Stick | 20 | 40 | 60 | 80 |
|---|---|---|---|---|
| Left/right, without AIM_GUNS and with Classic | 3.4 | 27.5 | 92.6 | 131.8 |
| Left/right, with | 17.0 | 60.2 | 127.8 | 131.8 |
| Up, without and with Classic | 1.8 | 13.7 | 43.9 | 43.9 |
| Up, with | 7.8 | 22.6 | 42.7 | 43.9 |

Aiming on foot has the same speeds with and without AIM_GUNS.

- 17 of the 19 scenes play like the original. DRIVE:2 and ERA:2 (Java) differ once Adam mans the anti-aircraft gun: the original lets it aim
  without R, so the new curve works there. With the original's curves for only that gun (kind `oldack`) both are identical (3,581 and 1,999 steps).
- Classic: identical in the control scenes of all four eras (11,224 steps), DRIVE:2 and ERA:2.
- Outdoor steps over 50 ms: original 1,789, this ROM 654. INSIDE:2 (Java) is still worse than the original: 93 against 83.
- Control scenes, stick at 60 for 0.75 s: guns with room to turn go 96 degrees, original 70 (as the table says). The others stop at the same end as in the original.
- Not tested: real console, how it feels in the hand, stick positions between on vehicles other than type 11.

## Delay from button to picture
C-Left pressed at six moments: original 6.2 refreshes (103 ms) on average, enhanced ROM 305b756d 6.5 (108 ms), range 5 to 8
in both. That is the first changed picture; with SMOOTH30 it can show a third or two thirds of the movement. The game
state changes after the same number of refreshes in both.

## On foot
| What | Original | Code |
|---|---|---|
| Aiming (R), stick at 1/4, 1/2, 3/4, full | 4, 21, 55, 55 degrees/s (measured); A doubles it | curve `D_8003E820`, full at 61 of about 80 |
| View while aiming | follows only when the aim is more than 20 degrees off | `func_801336CC` / `func_801333D0`, 0xE38 |
| Turning while running | up to 165 degrees/s | `func_800EA8F8`, 0x5DC per step |
| Camera with C-Left/C-Right | starts at about 28 degrees/s, 125 after 0.6 s (125 measured) | `func_801351DC`, 0x100 to 0x400 |
| Camera behind a running player | follows once he is 30 degrees off | `func_80133F28` |
| Dead zone | 10 on each axis, taken off the value; not applied while R is held | `func_800035D8` |

## Vehicles (from the code)
| What | Original | Code |
|---|---|---|
| Steering while aiming the turret (R) | none: the stick moves only the turret (the Alpha I is an exception) | `func_80103E54`, flag 0x40000 |
| Turret, stick at 20, 40, 60, 80 | 3, 27, 93, 132 degrees/s, cubic | line 632 of 108BF0.c, limit 0x4B0 |
| Turret after letting go of R | swings back to the front at 132 degrees/s | the same function |
| Aim help without R | gun height follows the nearest alien within 34 degrees | the same function, 0x17E8 |
| Camera with C-Left/C-Right | one tap turns 45 degrees and the view stays there; behind needs four taps, and the same to return | `func_801356F4` |

The options screen already has "Aim: Normal / Reverse". C-Left and C-Right do nothing in a vehicle while R is held
(`func_80133A54` replaces the code that reads them).

# Ideas for aiming (2026-12-25; 1 and 2 are built)
The user asked what the PC ports do for aiming that the N64 patch could use. Their public pages (release notes, issues, documents) were read.
The source of Adam's Ant Farm comes only as an archive and was not read, so its "camera tuning" and mouse aiming are not known in detail.

| PC ports | Here |
|---|---|
| Crosshair moves smoothly between game steps (body-harvest-recomp) | already in SMOOTH30: the crosshair's vertices are blended |
| Mouse, right stick, every button free to choose | needs a PC pad; the N64 pad has one stick |
| Aim help or lock-on | none mentioned |

Up and down, from the code (`func_800FB504`, line 640 of 108BF0.c), calculated, not measured. It is the same function for Adam on foot (his type has flags 0x80000 and
0x10000 in all five eras) and for vehicle guns; "Aim: Reverse" turns it round for both. Range 44 degrees up, on foot also 44 down, vehicles on the ground 11 down.

| Stick at 20, 40, 60, 80 | Degrees/s |
|---|---|
| Up and down, on foot and in vehicles | 2, 14, 44, 44 |
| Turret left and right | 3, 27, 93, 132 |

AIM_CURVE changed only left and right on foot. Up and down on foot followed with AIM_HEIGHT, the vehicle guns with AIM_GUNS.

| # | Idea | Effect | Effort |
|---|---|---|---|
| 1 | Even aiming up and down (built), and for vehicle guns (built) | small stick movements count, same top speed | small |
| 2 | The aim slows down while the crosshair is on an alien (built) | easier to stay on target, the player still aims | small |
| 3 | Lock-on on foot: hold R near an alien, flick the stick for the next one | GTA-like | medium |
| 4 | Vehicle guns follow a target by themselves within their turning range | drive and shoot | medium |

Each with a switch; Classic stays the original. The game knows the alien under the crosshair (`D_80158FEC`) at every step, so 2 costs next to nothing.
Weak points need free aim, so 3 must be easy to leave. Targets move while shots fly: 3 and 4 have to aim ahead.
