// Runs from the landing site to the nearest enemy wave, steering by the game's own tables, then stays and fights.
// args: rom outPrefix seconds addrTick addrPrep addrGfx addrMode addrStats addrPlayer addrWaves addrVehicles addrAliens
const [rom, out, secsA, ...rest] = ares.args;
const WAVE_SIZE = 0x14, WAVE_X = 2, WAVE_Z = 4;
const [tick, prep, gfx, mode, stats, player, waves, vehicles, aliens, stageAddr, probes, compare] = rest.map(Number);
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1);
const press = (b, t = 0.1) => { p1.hold(b); ares.wait(t); p1.release(b); ares.wait(0.2); };
ares.wait(6);
for (let k = 0; k < 14; k++) { press(k % 2 ? "A" : "Start"); ares.wait(1.3); }
ares.wait(2);
press("A");
ares.wait(15);
for (let k = 0; k < 12; k++) { press("A"); ares.wait(1.0); }
ares.wait(2);
const u = (a) => ares.read32(a) >>> 0, s16 = (a) => (ares.read16(a) << 16) >> 16, u8 = (a) => ares.read8(a) & 255;
const pos = () => { const p = u(player); return [s16(p), s16(p + 4)]; };
const log = [];
const say = (s) => { log.push(s); ares.writeFile(`${out}_combat.txt`, log.join("\n") + "\n"); };
const here = pos(), dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const list = [];
for (let i = 0; i < 0xC0; i++) {
  const a = waves + i * WAVE_SIZE, w = [s16(a + WAVE_X), s16(a + WAVE_Z)];
  if ((w[0] || w[1]) && u8(a + 0x12) == (u(stageAddr) & 255)) list.push({ i, w, d: dist(here, w), raw: Array.from({ length: WAVE_SIZE }, (_, j) => u8(a + j).toString(16).padStart(2, "0")).join("") });
}
list.sort((a, b) => a.d - b.d);
say(`start ${here} stage ${u(stageAddr)}; nearest waves: ` + list.slice(0, 8).map((w) => `#${w.i} at ${w.w} dist ${w.d | 0} [${w.raw}]`).join("\n  "));
const veh = [];
for (let i = 0; i < 48; i++) { const a = vehicles + i * 0x5C; if (ares.read16(a + 0x20) & 0x8000) veh.push(`type ${u8(a + 0x1A)} at ${s16(a)},${s16(a + 4)} dist ${dist(here, [s16(a), s16(a + 4)]) | 0}`); }
say("vehicles: " + veh.join("; "));
const enemies = () => { let n = 0, near = 1e9, at = null; const me = pos();
  for (let i = 0; i < 255; i++) { const a = aliens + i * 0x50, t = u8(a + 0x1A); if (t >= 0x0A && t < 0x40) { const d = dist(me, [s16(a), s16(a + 4)]); if (d < 3000) { n++; if (d < near) { near = d; at = [s16(a), s16(a + 4)]; } } } }
  return { n, near, at }; };
const rows = [], probeRows = []; const secs = Number(secsA);
let target = list[0].w, last = pos(), heading = null, stuck = 0, dodge = 0, shots = 0, prevTick = u(tick), fight = 0;
for (let i = 0; i < secs * 60; i++) {
  if (u(mode) == 9) { if (i % 40 == 0) p1.hold("A"); if (i % 40 == 6) p1.release("A"); }
  else if (i % 15 == 0) {
    p1.release("A");
    const me = pos(), d = dist(me, last), e = enemies();
    if (e.at) { target = e.at; fight++; }
    if (d > 15) heading = Math.atan2(me[1] - last[1], me[0] - last[0]);
    stuck = d < 8 ? stuck + 1 : 0;
    if (stuck > 5) { dodge = 6; stuck = 0; }
    let x = 0, y = -1; // the scripting stick has up = -1; right increases the heading angle
    if (heading !== null) { let err = Math.atan2(target[1] - me[1], target[0] - me[0]) - heading; while (err > Math.PI) err -= 2 * Math.PI; while (err < -Math.PI) err += 2 * Math.PI; x = Math.max(-1, Math.min(1, err / 0.6)); }
    if (dodge > 0) { dodge--; x = 1; }
    p1.stick(x, dodge > 3 ? 1 : y);
    if (e.near < 1200) { p1.hold("R"); if (i % 30 == 0) p1.hold("Z"); else p1.release("Z"); } else { p1.release("R"); p1.release("Z"); }
    last = me;
    if (i % 120 == 0) say(`t ${(i / 60).toFixed(0)} pos ${me} target ${target} dist ${dist(me, target) | 0} enemies ${e.n} nearest ${e.near | 0} mode ${u(mode)}`);
    if (i % 120 == 0) ares.screenshot().save(`${out}_c${String(shots++).padStart(2, "0")}.png`);
  }
  ares.wait(1 / 60);
  if (i >= 18 * 60 && i < 18 * 60 + 48) ares.screenshot().save(`${out}_b${String(i - 1080).padStart(2, "0")}.png`); // the harvester walks by
  const st = []; for (let j = 0; j < 13; j++) st.push(stats ? u(stats + 4 * j) : 0);
  if (probes) { const q = []; for (let j = 0; j < 128; j++) q.push(u(probes + 12 * j + 4), u(probes + 12 * j + 8)); probeRows.push([u(tick), ...q].join(",")); }
  rows.push([ares.frameCount(), u(0xA4400004) & 0xFFFFFF, u(tick), u(prep), u(gfx), u(mode), ...pos(), ...st].join(","));
}
ares.writeFile(`${out}_motion.csv`, "vi,origin,tick,prep,gfx,mode,x,z,steps,pictures,skips,waits,cuts,stray,tags,pairs,vpairs,k,ptime,ptimesum,rcp\n" + rows.join("\n") + "\n");
if (probes) ares.writeFile(`${out}_probes.csv`, probeRows.join("\n") + "\n");
if (compare) { const c = []; for (let j = 0; j < 12; j++) c.push(u(compare + 4 * j)); say(`self-check: runs ${c[0]} (fading ${c[1]}), wrong points ${c[2]} of ${c[0] * 361}; palettes ${c[3]}, wrong colours ${c[4]} of ${c[3] * 256}; original ${(c[5] / 46875 / c[0]).toFixed(2)} ms, cached ${(c[6] / 46875 / c[0]).toFixed(2)} ms per run; visibility tests ${c[7]}, wrongly hidden ${c[8]}, extra ${c[9]}; vertices ${c[10]}, wrong ${c[11]}`); }
console.log("done");
