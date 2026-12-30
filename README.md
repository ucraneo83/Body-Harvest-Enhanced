# Body Harvest Enhanced

Performance and quality-of-life patch for Body Harvest (USA, N64, 1998). Target:
original hardware with the Expansion Pak. No ROM or game asset is stored in this repo.

**Status: 30 pictures per second outdoors at the original's game speed, and fewer slow moments.** In the emulator 50,203
game steps in all five eras (bosses, buildings, vehicles, a long session) play exactly like the original, apart from how fast Java's anti-aircraft gun turns. Not tested: a
whole mission, the Rumble Pak, real hardware.

**Saves and guidance** (docs/PROGRESS.md). Open a file, Options, "Enhancements" has the switches.
- After Game Over: "Try Again" goes back to the last save at once.
- The game saves when the beacon of a cleared stage has landed. Saving by hand stays.
- Room for Mistakes: every stage starts with at least 10 humans to lose before Game Over. Off gives the original's limits.
- A damaged save costs one file at most, not all three. A beacon that cannot save says why.
- A green arrow points to the objective circle of the map.
- Easy / Hero can be changed later.

**Controls** (docs/CONTROLS.md). "Controls: Classic" gives the original's back.
- In a vehicle, hold R to aim and steer with C-Left/C-Right.
- In a vehicle, C-Left and C-Right together put the camera back behind it.
- Aiming with R slows down a little while the crosshair is on an alien. "Slow Aim on Aliens: Off" turns only this off.
- Aiming with R reacts to small stick movements in all directions, on foot and with vehicle guns.
- On foot, the camera starts turning faster.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## How to play
You need your own copy of the game and a console or emulator with the 8 MB Expansion Pak memory.
1. Use the USA version as a `.z64` file, SHA-1 `bbb6666f5014a473747ee4145f036d9fb25d7348`. No ROM is offered here.
2. Apply `release/Body Harvest Enhanced.bps` with any BPS patcher, such as Floating IPS.
3. The result must have CRC32 `C77D92E1` (SHA-1 `8839239bd2122eeb35f95cf8ef92a3420fae3087`).

## Builds
The patch file is always `Body Harvest Enhanced.bps`, the current one is in `release/`. Builds are named by the start of the patched ROM's SHA-1.

| Build | Date | Changes |
|---|---|---|
| 8839239b | 2026-12-26 | Even aiming with vehicle guns, same top speeds |
| 41e791a8 | 2026-12-25 | Even aiming up and down on foot; the aim slows down on aliens, with a switch |
| 394689b8 | 2026-12-25 | Adam no longer shakes while the camera turns |
| fd558658 | 2026-12-24 | Room for Mistakes, with a switch |
| 4ad14d28 | 2026-12-23 | Try Again, saving by itself, protected saves, objective arrow, difficulty in the options |
| ec436618 | 2026-12-23 | New controls and camera with an options entry. Fixes a freeze of the original when vehicles are stuck in each other |
| 305b756d | 2026-12-22 | Building shapes while driving, creatures and people placed as in the original; boss part sizes and tank treads correct in every picture. Can freeze like the original |
| 27b8b18b | 2026-12-22 | Pictures during loads, reflections, exact visibility, Java's Locusts at the right height. Has the faults fixed above |
| 656c9505 | 2026-12-22 | Vehicle shadows, trees, sky palette |

## Build
Put your own ROM at `original/Body Harvest (USA).z64`
(SHA-1 `bbb6666f5014a473747ee4145f036d9fb25d7348`), then in WSL:

    python3 tools/build.py "original/Body Harvest (USA).z64" --selftest
    python3 tools/build.py "original/Body Harvest (USA).z64" --patch exp-cap30

Output goes to `builds/` (git-ignored): a ROM and a `.bps` patch. The builder checks the
ROM hash, checks the original bytes of every edit, repairs the header checksum, and
re-applies the BPS to prove it reproduces the ROM.

`exp-cap30` is a measurement probe, not an improvement: game speed rises with frame rate.

See `docs/FEASIBILITY.md`, `docs/KNOWLEDGE.md` and `ROADMAP.md`.

## Build from source
Not possible from the public repository yet. The enhanced version is built on the Body Harvest decompilation, which has no license. So the
changes to its source (`patches/src`) and three tools that quote it (`probe`, `save_test`, `cone_test`) are left out until its authors
agree. Some documents and scripts still mention these files. With them, in WSL:

    bash tools/build_src.sh setup
    bash tools/build_src.sh build enhanced $(cat tools/features.txt)
    bash tools/build_src.sh motion 6 48 original enhanced

## Our code, and code from others
Our own work (the changes to the game, the tools and the documents) was built with Claude, from Anthropic, under the maintainer's
supervision. What this project adds is licensed under PolyForm Noncommercial 1.0.0; see [LICENSE](LICENSE).

The rest is not ours, and these terms do not cover it. The patch is built on the
[Body Harvest decompilation](https://github.com/jaytheham/body-harvest-decompilation) by jaytheham and LunarLaurus. It has no license today. If
its authors change that or set terms, we will change whatever they require here. The tests run in `ares-test`, which comes with the
decompilation. The game belongs to its owners.

## Credits
- **[body-harvest-decompilation](https://github.com/jaytheham/body-harvest-decompilation)** by jaytheham and LunarLaurus: the complete source
  this patch is built on. Without it, nothing here would exist. This project is not connected to them or approved by them.
- [body-harvest-recomp](https://github.com/danielgomesvieira2000/body-harvest-recomp) and
  [Adam's Ant Farm](https://github.com/LunarLaurus/adams-ant-farm-recomp), PC ports: their public notes about the game (docs/RELATED.md).
- [ares](https://ares-emu.net/): the emulator all tests run in.
- Body Harvest was made by DMA Design and published in 1998. All rights to the game stay with their owners. This is a free fan project.

Are you one of the authors and want something changed or removed? Please open an issue.
