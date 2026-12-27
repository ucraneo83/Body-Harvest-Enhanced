# Reverse-engineering knowledge base (US rev 0, NBHE)

[V] = read directly in this ROM's code or data by us. [D] = reported by the
jaytheham/body-harvest-decompilation docs, not re-checked by us.

## ROM
- [V] 12 MB, SHA-1 bbb6666f5014a473747ee4145f036d9fb25d7348, CRC 5326696F FE9A99C3, CIC 6101/6102 checksum.
- [V] Gfx microcode: F3DEX 1.21 and L3DEX 1.21 (strings at 0x8003EB10 / 0x8003F5D0).
- [D] Assets are MIO0-compressed. Saves use a 4 Kbit EEPROM.

## Segments [V] (machine-readable: tools/bh_layout.py)
| Segment | ROM | RAM | Loader |
|---|---|---|---|
| main | 0x001000-0x040720 | 0x80000400 | boot |
| front end | 0x040720-0x07F220 | 0x80070270 | 0x800115F4 |
| outdoor game | 0x07F220-0x158330 | 0x80070270 | 0x80011674 |
| third overlay ([D]: indoor) | 0x158330-0x18D7E0 | 0x80070270 | 0x800117D8 |
| level 1-5 code | 0x18D7E0, 0x1ED9E0, 0x254410, 0x2B7100, 0x318E20 | 0x802D4CD0 | 0x800116DC |

## RAM [V]
- BSS of main: 0x8003FB20-0x80070270. Boot also clears up to 0x803FFFFF only.
- Two 320x240x16 framebuffers: 0x80267080 and 0x8028C880.
- 0x803DA800 is referenced by main; [D] it is the Z-buffer (top of 4 MB).
- No reference to osMemSize (0x80000318) was found in main or the outdoor segment.

## Frame scheduling [V]
Thread 6 (0x8000F6B0, priority 8) starts a game frame when fewer than 2 graphics
tasks are pending and N retraces have passed. N is chosen at 0x8000FAC8-0x8000FB70:
- byte 0x80052ACA in {0,2,4,5}: N = 3, or 2 when gameplayMode is 6; otherwise N = 1
- gameplayMode (word 0x80052ADC) in {0,4,7,14,16}: N = 1
- byte 0x80052ACC nonzero: N = 2
Normal outdoor play therefore has a hard 20 FPS ceiling (`li v1,3` at 0x8000FB18).

## Timing model [V]
- The outdoor loop (0x800720F4) runs one update per produced frame, then adds 1 to the
  tick counter 0x80052A8C. That counter is loaded at 103 places in the outdoor segment.
- Only 3 calls read the CPU clock there. 0x800702C0 accumulates real milliseconds at
  0x80052A90 while gameplayMode is 1; the other two feed a profiling table.
- Consequence: raising the frame rate speeds the game up; dropping below 20 FPS slows it down.

## Variables the original never sets [V]
Read in the machine code of the retail ROM. S is the stack pointer on entry.
- `func_80109C84` (vehicles and Adam on the ground) compares the height with the halfword at S-6 (`lh t1,138(sp)` at
  0x80109DBC) when one has just left a roof or bridge, and nothing in the function sets it. Usually it holds the lower
  half of a weapon table entry that `func_80113310` looked up (`sw t2,80(sp)` at 0x80113358, table at 0x80140768): 1896
  or more, above nearly every height, so he steps down. Past 0x80148000 it is negative and he falls.
- `func_800831A4` (creature or person against a building) uses `rightAngle` at S-54 and `leftAngle` at S-52 even when no
  finer probe on that side hit. `rightAngle` can then hold the lower half of an `alienInstances` entry (0x80048198).
- `func_802DCA54` (Java, Locust) starts a maximum with the halfword at S-26, the lower half of a return address into
  `func_8007D690`. It is negative in the retail ROM, so it never counts. In a build where it is positive the Locust aims
  for another height.
- `func_800105F0` (entering a building) loads 4 bytes from ROM through an unset pointer. In the retail ROM it points into
  the inside overlay (0x800A5270), at a debug text, so nothing breaks. A larger overlay would be damaged.
- `func_80080510` (puts a person or creature on the ground) uses a height on its stack that `func_8011DE6C` leaves unset
  when a building stands there whose shape is not in memory yet. In America it held the lower half of the address of
  `D_80052B34`: he starts 11,060 units up in the retail ROM. All other callers of `func_8011E6FC` share this weakness.
  Compilers do not warn, because the variable is passed by address.
- `func_800AD240` and `func_800AD3BC` (people leave a building) ignore that `func_8011B454` finds no door for some
  building types, and use an unset place: half of a return address in `func_8011A604`, usually 0x8011A634. That is
  (-22988, 11060, -32751), off the map. Seen in America, where the person was gone again 64 steps later.
- `rightAngle` above can also hold the lower half of the address of `alienTypes` or `D_80146680` (both end in 6680).
- Also unset, but the same wherever the code lies: the throw direction of an airborne vehicle that enters a beacon
  (`func_8011049C`), the Mutant's distance limits (`func_80093C7C`), a start height in Java's evacuation scene.
- Very rare and not pinned down: `hit` in the Mantosaur's attack (`func_802D962C`, `func_802DA210`), `armA`/`armB` of the
  Processor (`func_800A41B0`).
In the enhanced version every variable lies exactly 64 KB above its retail address (`tools/bhe_ld.py`), so the lower
halves are the retail ROM's. `tools/layout_check.py` proves that for each build. Code lies elsewhere, so the return addresses (Locust, people
without a door) are set to the retail value in the code, and the unset pointer has its own memory. EU version not checked.

## Vehicles stuck in each other: the original freezes [V]
`func_801073FC` (0x801073FC, two vehicles touch) pushes both apart with 1.5 times their speed towards each other. When they
are stuck, that speed is there again the next time and grows by half each time, until it is infinite. Then `func_80102DDC`
does an invalid floating-point operation and the processor stops the main thread. The picture stays still. Two ways lead there:
- Getting out. The player counts as a vehicle, and `func_800FDEA8` tries many places around the vehicle in one step. In
  a place where he touches another vehicle, each try adds a push. This also happens when a vehicle is destroyed and
  throws the player out (from the code; the test got out with the button).
- Two parked or driven vehicles wedged in each other, step after step (`ResolveVehicleCollision`).

Seen in Java with the plain original code, step 1807 of the scene STUCK. ROM 305b756d and earlier have it too.
SAFE_COLLISION takes the push away from both above 1,000 units per step. The fastest vehicle in the tests moves 158, so two of them
head-on reach about 320.

## Built-in timers [V]
0x80052B38 = CPU frame preparation, 0x80052B3C = graphics task latency (Count ticks).
The debug printf 0x8001CC6C is an empty stub, still called everywhere.
