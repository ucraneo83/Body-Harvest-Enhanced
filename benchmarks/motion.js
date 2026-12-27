// Picture pacing and motion. Run through tools/build_src.sh motion.
// args: rom outPrefix seconds burst addrTick addrPrep addrGfx addrMode addrStats(0 = none) addrPlayer
// Menus run without drawing; the walk is drawn by Angrylion. Writes one row per video refresh and
// "burst" consecutive screenshots while walking and turning.
const [rom, out, secsA, burstA, ...rest] = ares.args;
const [tick, prep, gfx, mode, stats, player] = rest.map(Number);
const secs = Number(secsA), burst = Number(burstA);
ares.setRenderer("angrylion"); // "none" never signals the end of a drawing task, so the game stalls
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1);
const press = (b) => { p1.hold(b); ares.wait(0.1); p1.release(b); ares.wait(0.2); };
ares.wait(6);
for (let k = 0; k < 14; k++) { press(k % 2 ? "A" : "Start"); ares.wait(1.3); }
ares.wait(2);
press("A");
ares.wait(15);
for (let k = 0; k < 12; k++) { press("A"); ares.wait(1.0); }
ares.wait(2);
ares.wait(0.5);
ares.screenshot().save(`${out}_start.png`);
const u = (a) => ares.read32(a) >>> 0;
const rows = [];
const n = Math.round(secs * 60);
const burstAt = Math.round(n / 2);
for (let i = 0; i < n; i++) {
  if (i % 60 == 0) p1.stick([0, 0.6, 0, -0.6][(i / 60) % 4], -1.0);
  if (i >= burstAt - 60 && i < burstAt + burst) p1.stick(0.6, -1.0); // one second to reach a steady turn
  ares.wait(1 / 60);
  const pos = player ? u(player) : 0;
  const row = [ares.frameCount(), u(0xA4400004) & 0xFFFFFF, u(tick), u(prep), u(gfx), u(mode),
               pos ? (ares.read32(pos) >> 16) : 0, pos ? (ares.read32(pos + 4) >> 16) : 0];
  for (let j = 0; j < 13; j++) row.push(stats ? u(stats + 4 * j) : 0);
  rows.push(row);
  if (i >= burstAt && i < burstAt + burst) ares.screenshot().save(`${out}_b${String(i - burstAt).padStart(2, "0")}.png`);
}
p1.clear();
ares.screenshot().save(`${out}_end.png`);
ares.writeFile(`${out}_motion.csv`, "vi,origin,tick,prep,gfx,mode,x,z,steps,pictures,skips,waits,cuts,stray,tags,pairs,vpairs,k,ptime,ptimesum,rcp\n"
  + rows.map(r => r.join(",")).join("\n") + "\n");
console.log(`done ${rows.length}`);
