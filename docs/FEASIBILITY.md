# Feasibility report (Milestone 0)

## Answer
- **Steady 20 FPS with no slowdown: realistic.** The game already aims for exactly this.
- **30 pictures per second: works in a prototype (emulator, Greece).** Game logic stays at 20
  steps per second and in-between pictures are drawn (docs/smooth30.md). Real hardware is untested.
- **Expansion Pak: easy to enable, limited direct effect.** The known bottleneck is CPU
  time, not memory. Extra RAM helps only where a cache replaces CPU work.

## Evidence
| Item | Value | Source |
|---|---|---|
| Outdoor cap | 3 retraces = 20 FPS | our disassembly |
| Simulation step | 1 per rendered frame, no delta time | our disassembly |
| CPU per frame, Greece landing | 31.95 ms median | decomp docs, ares |
| CPU per frame, road combat | up to 41.36 ms median | decomp docs, ares |
| CPU per frame, harvester arrival | 49.74 ms median | decomp docs, ares |
| RSP and RDP time | not measured by anyone | - |

A 30 FPS frame allows 33.33 ms, so combat needs about 20% less CPU time and the arrival
effect about 33% less, before any safety margin. Our own Greece walk baseline is 33.12 ms mean, 41.92 ms worst.
All figures are from one emulator and one level.

## Options for 30 FPS
1. Convert the simulation to 30 steps/s: rescale speeds, accelerations, timers and
   animation. 103 tick-counter loads are only part of the work. Highest fidelity, largest job.
2. Keep 20 steps/s and draw in-between frames by re-submitting the finished display list with
   blended matrices. **Prototyped 2026-12-22, see docs/smooth30.md.** Game speed and balance stay untouched,
   and update and drawing do not have to be separated.
   - For: a PC renderer already smooths this game this way (docs/RELATED.md); 28-53 transforms per
     frame; the outdoor camera uses two fixed slots (frame buffer +0x180 and +0x200) [V].
   - Costs: 1.5x the RSP/RDP work, about 8 ms of extra display delay (measured; first estimated at 50 ms), and room for four
     frame buffer sets (0x22B00 bytes each): a real use for the Expansion Pak.
   - Unknown: whether the RDP can draw 30 frames/s on hardware. World-space shadows, the reticle,
     and camera cuts needed special handling, which the prototype has.

## Base for the work
The user chose the public decompilation (github.com/jaytheham/body-harvest-decompilation). It lists this exact
ROM hash and reports complete matching C code and movable builds. Its repository has **no
license**. We reproduced its build byte for byte and measured our own baseline (docs/BENCHMARKS.md).

## Not found / unreliable
- No existing frame rate or widescreen hack found.
