# Benchmarks

Emulator: the decompilation's prebuilt `ares-test` (cycle-counting ares build, Angrylion).
Not original hardware. RDP time in particular is not trustworthy here.

## Method
`tools/build_src.sh frames 20 original poll-pacing` boots the ROM, uses a fixed button
route to Greece, then walks a fixed path. For each game frame it logs the game's own
timers: CPU preparation (frame start to display list ready) and graphics task latency.
Although asked for 20 s, a run covers 40 s (800 game frames), because each script step
waits at least one video frame.

## 2026-12-21, Greece walk (field, then into the sea), 798 frames, 20.00 FPS in every build
| Build | CPU median | CPU mean | CPU p95 | CPU max |
|---|---:|---:|---:|---:|
| original | 32.94 | 33.12 | 35.49 | 41.92 |
| test-shift (control, no code change) | 33.33 | 33.29 | 35.63 | 42.31 |
| poll-pacing | 31.88 | 31.98 | 34.66 | 37.12 |

Times in ms. Raw data: `benchmarks/results/`.
- POLL_PACING saves 1.14 ms per frame on average (3.4%). Frame rate does not change,
  because the game is capped at 20 FPS and this scene already reaches it.
- Moving code by 0x130 bytes alone changed the mean by 0.17 ms. Treat smaller
  differences between builds as noise.
- Not covered here: combat, vehicles, bosses, the other four eras (later sections and ERA_TESTS.md), real hardware,
  Rumble Pak.

## Do not use the ares CPU profiler for totals
Its "idle" row includes real work. In the original, GenerateTerrainVertexRing was listed at
0.2 ms for 324 terrain points, and `__osEnqueueAndYield` (idle) moved 84 KB of data per
frame. It reported 1 ms MORE work for a change the game's timers show saves 1.1 ms. Use it
for call counts and for finding candidates, then confirm with `frames`.
We first blamed cache displacement for that result; the test-shift control disproved it.

## Caveat on the POLL_PACING gain
The saving depends on how long one controller read takes. Our emulator build completes about 830
reads/s (about 1.2 ms each). body-harvest-recomp cites a different ares estimate of about 3 ms with
four ports, or about 285 reads/s. If hardware is that slow, the original wastes less and our gain is
smaller. Needs a real console.

## 2026-12-22, SMOOTH30 prototype (`motion`, `soak`, `combat`)
Both builds include POLL_PACING. Emulator only.

| Greece walk, 6 s | poll-pacing | smooth30 |
|---|---:|---:|
| Game steps per second | 20.06 | 19.89 |
| Pictures per second | 19.89 | 29.92 |
| Refreshes per picture | 2 to 4 (mostly 3) | always 2 |
| CPU per game step, median / mean / max, ms | 31.59 / 31.91 / 39.89 | 33.73 / 33.84 / 41.56 |
| View shift per picture in a steady turn, pixels (spread) | 1.50 (0.20) | 0.94 (0.06) |
| Graphics chip time per picture, median / max, ms | not measured | 22.8 / 25.2 |

- The step counts differ by one step over 6 s, which is where the window happened to end.
- Display delay against poll-pacing: about 0.5 refresh, 8 ms (one turn, fit error 0.34 px).
- `soak`: identical player positions in both builds at every checkpoint up to the pause menu.
  Pause, resume, aiming, shooting and dialogue work. Drowning and reloading also worked in both.
- `TEST_4MB` (no pak): 20 pictures per second, the original behaviour.

Harvester fight (`combat 45`), 3-second windows. Runs differ slightly in timing, so compare loosely:

| Part | poll-pacing | smooth30 |
|---|---|---|
| Walk to the village | 20 steps, 20 pictures | 20 steps, 30 pictures |
| Harvester arrives | CPU median 49.4, max 67.4 ms | CPU median 55.1, max 67.1 ms: 17.4 steps, 25.8 pictures |
| Fight, 24 s | 20 steps, 20 pictures, CPU median 34-42 ms | 20 steps, 30 pictures, CPU median 38-46 ms |

The prototype costs 2 to 3 ms of CPU per game step. Where the original has no room left
(the arrival), that makes the game run slower than the original does.
Graphics chip times come from the emulator and must be confirmed on a console.
Raw data: `benchmarks/results/2026-12-22_*`.

## 2026-12-22, harvester arrival: TERRAIN_CACHE, FAST_CULL, FAST_TERRAIN
`combat 26`, the 5 seconds after the arrival message closes (`tools/budget.py`):

| Build | Steps over 50 ms | Steps/s | Pictures/s | CPU mean | CPU max |
|---|---:|---:|---:|---:|---:|
| original | 62 of 94 | 18.9 | 18.9 | 49.9 ms | 62.3 ms |
| smooth30 (first prototype) | 62 of 89 | 17.9 | 26.3 | 52.5 ms | 67.1 ms |
| enhanced (all features) | 5 of 99 | 19.8 | 29.2 | 41.8 ms | 61.5 ms |

`frames 8`, Greece walk, 318 steps: original 33.17 ms mean, smooth30 33.19, enhanced 30.11 (measured before the
radar fix, which adds a 544-byte copy per step).
The 5 remaining steps come when the harvester's sounds start and the sound thread takes twice its usual time.
View movement per picture in a turn: original 1.46 pixels (spread 0.17), enhanced 0.97 (0.04).
Without the Expansion Pak (`TEST_4MB`): 20 pictures per second, 30.35 ms against the original's 33.53.

## 2026-12-22, after the building fix
`frames 8`: original 33.17 ms mean, enhanced 29.97. Harvester arrival: 5 of 98 steps over 50 ms, max 52.3 ms,
19.7 steps/s, 29.1 pictures/s. Radar intact in 48 of 48 pictures. All eras: ERA_TESTS.md.

## 2026-12-22, after the shadow and tree fixes (ROM 656c9505)
`frames 8`: original 33.17 ms mean, enhanced 30.80; without the Expansion Pak 30.11, at 20 pictures/s. The 0.8 ms lost
since the previous build comes mostly from code position, not from the fixes (PERFORMANCE.md). Harvester arrival: 2 of
98 steps over 50 ms, max 52.2 ms, 19.7 steps/s, 29.1 pictures/s, radar intact in 48 of 48 pictures.

## 2026-12-22, after the scene tests (ROM 305b756d)
| Test | Original | Enhanced | Enhanced without the Expansion Pak |
|---|---:|---:|---:|
| Greece walk (`frames 8`, 318 steps), CPU mean | 33.17 ms | 30.03 ms | 29.35 ms |
| The same, highest | 39.36 ms | 33.53 ms | 32.25 ms |
| Harvester arrival, steps over 50 ms | 62 of 94 | 5 of 99 | not measured |
| The same, CPU mean / highest | 49.9 / 62.3 ms | 41.0 / 52.2 ms | not measured |
| The same, steps/s and pictures/s | 18.9 and 18.9 | 19.9 and 29.3 | not measured |

`motion 6 48`: 19.9 steps/s, 29.9 pictures/s, nothing skipped. `soak`: 20 steps/s and 30 pictures/s in all outdoor parts.
Radar dots present in 10 of 10 arrival pictures and, checked by eye, 48 of 48 pictures of the walk. (`tools/radar.py`
needs at least six bright pixels, so it is only for the arrival: in the walk there is one pulsing dot, and it counts
the darker phases as empty. In the original that dot is really missing in some pictures.)

Slow steps in the scene tests, bosses included: ERA_TESTS.md. Boss fights gain most: 201, 412, 342, 119 and 5 steps over
50 ms in the original, 2, 81, 4, 2 and 0 in the enhanced build.

## 2026-12-23, controls and SAFE_COLLISION (ROM ec436618)
Same run, previous ROM 305b756d beside it.
| Test | Original | 305b756d | ec436618 | ec436618 without the Expansion Pak |
|---|---:|---:|---:|---:|
| Greece walk (`frames 8`, 318 steps), CPU mean | 33.17 ms | 30.03 ms | 30.21 ms | 29.49 ms |
| The same, highest | 39.36 ms | 33.53 ms | 33.82 ms | 32.46 ms |
| Harvester arrival, steps over 50 ms | 62 of 94 | 5 of 99 | 6 of 98 | not measured |
| The same, CPU mean / highest | 49.9 / 62.3 ms | 41.0 / 52.2 ms | 41.7 / 62.0 ms | not measured |
| The same, steps/s and pictures/s | 18.9 and 18.9 | 19.9 and 29.3 | 19.7 and 29.1 | not measured |

`motion 6 48`: 19.9 steps/s, 30.1 pictures/s, nothing skipped. `soak`: 20 steps/s and 30 pictures/s while playing outdoors.

Slightly slower than 305b756d: 0.2 ms per step in the walk, 0.4 to 0.7 ms in most scenes, while the boss fights became
0.5 to 0.8 ms faster. In the 19 scenes, steps over 50 ms are 1,794 in the original and 678 now; with 305b756d they
were 637. Around buildings in Java there are now 99, against 83 in the original (89 with 305b756d). The new code does
very little per step and some scenes gained, so I think this is the changed code position (PERFORMANCE.md), but I have
not proved it. The arrival has one step of 62 ms with ordinary ones around it, not explained.
