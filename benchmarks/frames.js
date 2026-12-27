// Per-frame timing from the game's own counters. Run through tools/build_src.sh frames.
// args: rom outPrefix seconds addrTick addrPrep addrGfx addrMode
// prep = cpuFramePrepTime (frame start -> display list ready), gfx = gfxTaskLatency
// (task submitted -> RCP done), both in CPU Count ticks (46.875 MHz).
const [rom, out, secs, tick, prep, gfx, mode] = ares.args.map((v, i) => i < 2 ? v : Number(v));
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1);
const press = (b) => { p1.hold(b); ares.wait(0.1); p1.release(b); ares.wait(0.2); };
// Same menu route as the decompilation's profile_greece.js
ares.wait(6);
for (let k = 0; k < 14; k++) { press(k % 2 ? "A" : "Start"); ares.wait(1.3); }
ares.wait(2);
press("A");
ares.wait(15);
for (let k = 0; k < 12; k++) { press("A"); ares.wait(1.0); }
ares.wait(2);
ares.screenshot().save(`${out}_start.png`);
const rows = [];
let last = ares.read32(tick);
const f0 = ares.frameCount();
const samples = Math.round(secs * 120);
for (let s = 0; s < samples; s++) {
  if (s % 60 == 0) p1.stick([0, 0.6, 0, -0.6][(s / 60) % 4], -1.0);
  ares.wait(1 / 120);
  const t = ares.read32(tick);
  if (t != last) {
    rows.push([t, ares.frameCount() - f0, ares.read32(prep) >>> 0, ares.read32(gfx) >>> 0, ares.read32(mode)]);
    last = t;
  }
}
p1.clear();
ares.screenshot().save(`${out}_end.png`);
ares.writeFile(`${out}_frames.csv`, "tick,vi,prep,gfx,mode\n" + rows.map(r => r.join(",")).join("\n") + "\n");
console.log(`game frames ${rows.length}, video frames ${ares.frameCount() - f0}`);
