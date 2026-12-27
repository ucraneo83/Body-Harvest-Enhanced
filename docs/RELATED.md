# Related projects (read 2026-12-22; docs and issue pages only, no code copied or run)

| Project | What it is | License |
|---|---|---|
| [adams-ant-farm-recomp](https://github.com/LunarLaurus/adams-ant-farm-recomp) (user's link) | PC port built on the same decompilation, same US ROM hash, playable to the end | Apache-2.0 for its own code; the built program is GPL-3.0 |
| [body-harvest-recomp](https://github.com/danielgomesvieira2000/body-harvest-recomp) | Earlier PC port. Best notes: docs/GAME-INTERNALS.md and docs/findings/phase-08.md | MIT for its own code |
| [BodyHarvest-PC-Port](https://github.com/12feihu/BodyHarvest-PC-Port) | Earlier PC port, memory map and weapon notes; not read in detail | MIT for its own code |

They run on a PC, so their renderers and patches cannot run on an N64. Their facts about the game are what we use.

## Permission
Adam's Ant Farm's LEGAL.md says the decompilation still has no public license, that LunarLaurus and
Jay (jaytheham) wrote it together, and that Jay's permission covers that project only.
The public repository therefore leaves out our changes to its source (`patches/src`) and three tools that quote it. Ask both authors before
publishing those.

## What it gives us
1. **Motion can be blended between game frames.** body-harvest-recomp reports that a renderer smooths
   the 20 FPS game to 60 FPS with 28-53 transforms per frame and all but about one paired. Known
   exceptions: the player's limbs, shadows and the aiming reticle (built in world space).
2. **Possible original bugs to check:** a Siberia save made after the Reactor puzzle can reload without
   the processor and block progress (user report; their author does not know yet if the original does it);
   the interior loader and interior effects read uninitialised variables; the drawing code never checks
   for the end of its per-frame buffers.
3. **Test spot:** boarding the Javanese Queen calls tiny, nearly empty level functions.
4. Gameplay draws at 304x230 and the video hardware stretches it.
