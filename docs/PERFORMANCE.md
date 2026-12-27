# Where the CPU time goes (outdoor play, Greece)

Measured 2026-12-22 with `tools/probe_run.sh`, which times each stage in a throwaway copy of the source.
Emulator figures, milliseconds per game step, nested stages included in their parents. Budget: 50 ms.
Interrupts are included; the sound and frame threads are listed on their own.

| Stage | Walking | While the sky darkens |
|---|---:|---:|
| Drawing the scene (`DrawScene`) | 17.8 | 20.5 |
| - terrain (`DrawTileBuffer`) | 8.2 | 8.2 |
| - radar (`DisplayScanner`) | 2.1 | 2.2 |
| - water (`DrawVtxBufferWater`) | 1.6 | 1.5 |
| Sound thread | 8.1 | 7.9, up to 19.6 when the harvester's sounds start |
| Vehicles (`UpdateVehicles`) | 4.4 | 4.6 |
| Frame thread (SMOOTH30 blending and submission) | 1.9 | 3.8 |

This table was taken with TERRAIN_CACHE but before FAST_CULL and FAST_TERRAIN.

## Done
| Feature | What it replaces | Saving per step |
|---|---|---|
| TERRAIN_CACHE | Relighting 361 terrain points and searching 64 craters for each, on every step of a fade | 11.1 to 1.6 ms, fades only (also the level start cutscene) |
| FAST_CULL + FAST_TERRAIN | Arctangents and square roots per terrain tile; repeated work per terrain vertex | about 3 ms on every outdoor step |
| POLL_PACING | Reading the controller 41 times per step | 1.1 ms |

## Proof that the picture data is the same (`TEST_COMPARE`, Greece, 26 s including the arrival)
- 101,080 terrain colours and 19,712 sky colours: 0 different.
- 368,388 terrain vertices: 0 different.
- 231,831 visibility tests: 0 things hidden that the original draws; 230 extra drawn at the edge of the cone,
  which is about 4 degrees outside the picture. Those 230 were not harmless (ERA_TESTS.md): since ROM 27b8b18b the
  answer is exactly the original's, 0 wrong either way in 28.8 million tests.
- All five eras, bosses, interiors and the game-over tints: see ERA_TESTS.md, also 0 errors.

The published analysis of the decompilation puts the relighting at 3 ms. It counted two helper functions
only; the loop around them and the crater search were the larger part.

## Next candidates
Sound thread bursts, `UpdateVehicles`, the radar, water, the rest of `DrawTileBuffer`.

## Code position changes the timing (measured 2026-12-22)
Adding 20 bytes of code that never runs in the middle of the outdoor code cost 0.42 ms per step in the Greece walk
(30.16 to 30.58 ms). The likely reason is the CPU's 16 KB direct-mapped instruction cache: moving code changes which
functions push each other out. So:
- a difference below about 0.6 ms between two builds says nothing about the change itself. Compare with padding of
  the same size before blaming or praising a change;
- placing the hottest functions so they do not collide may be worth about as much. Not tried yet.
