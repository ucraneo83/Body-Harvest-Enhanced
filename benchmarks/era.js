// One era with the in-game test driver (feature TEST_DRIVER). Run through tools/build_src.sh era.
// args: rom outPrefix addrTest addrStats addrCompare stopAt addrShadows addrStale (0 = not in this build)
const [rom, out, ...rest] = ares.args;
const [test, stats, compare, stopAt, shadows, stale] = rest.map(Number); // stopAt: optional step to stop at, then also saves the alien dumps
const u = (a) => ares.read32(a) >>> 0;
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1);
const press = (b) => { p1.hold(b); ares.wait(0.1); p1.release(b); ares.wait(0.2); };
const log = [];
const say = (s) => { log.push(s); ares.writeFile(`${out}_era.txt`, log.join("\n") + "\n"); };
ares.wait(6);
let menus = 0;
for (; menus < 200 && u(test) == 0; menus++) { press(menus % 2 ? "A" : "Start"); for (let i = 0; i < 4 && u(test) == 0; i++) ares.wait(0.1); }
p1.clear();
say(`outdoors after ${menus} presses, ${ares.frameCount()} refreshes`);
const rows = []; let last = 0, still = 0, shot = -1, result = "timeout";
const f0 = ares.frameCount();
while (ares.frameCount() - f0 < 60 * 1200) {
  ares.wait(1 / 60);
  const steps = u(test), part = u(test + 4);
  rows.push([ares.frameCount(), u(0xA4400004) & 0xFFFFFF, steps, part, u(test + 8), stats ? u(stats + 0x30) : 0, stats ? u(stats + 8) : 0, stats ? u(stats + 0x10) : 0].join(","));
  const alive = steps + u(test + 0x34) * 65536; still = alive == last ? still + 1 : 0; last = alive;
  if (still > 1200) { result = "STOPPED"; break; }
  if (Math.floor(steps / 40) != shot) { shot = Math.floor(steps / 40); ares.screenshot().save(`${out}_e${String(shot * 40).padStart(4, "0")}.png`); }
  if (u(test + 0x18)) { result = "done"; break; }
  if (stopAt && steps >= stopAt) { result = "stopped on request"; break; }
}
ares.screenshot().save(`${out}_end.png`);
const steps = Math.min(u(test), 8000);
const bits = (v) => { const r = []; for (let i = 0; i < 32; i++) if (v & (1 << i)) r.push(i.toString(16)); return r.join(" ") || "none"; };
say(`${result}: ${steps} steps, boarded ${u(test + 0xC)} types: ${bits(u(test + 0x10))}; put in directly: ${bits(u(test + 0x14))}`);
const w = (o) => u(test + o); if (w(0x1C) || w(0x28) || w(0x30)) say(`interiors entered ${w(0x1C)}, left ${w(0x20)}, without the walk to the door ${w(0x24)}; boss ${w(0x28)} steps, parts killed ${w(0x2C)}, ending ${w(0x38)} steps; screens opened ${w(0x30)}, ${w(0x34)} pictures`);
if (compare) { const c = []; for (let j = 0; j < 16; j++) c.push(u(compare + 4 * j)); say(`self-check: terrain ${c[0]} runs (${c[1]} fading, ${c[12]} game-over tints), wrong points ${c[2]}; sky colours wrong ${c[4]} of ${c[3] * 256}; visibility ${c[7]} tests, wrongly hidden ${c[8]}, wrongly shown ${c[9]}, left to the original ${c[15]}; vertices ${c[10]}, wrong ${c[11]}; trees ${c[13]}, wrong ${c[14]}`); }
const raw = new DataView(ares.readRdram(0x80700000, steps * 32)); const lines = [];
for (let i = 0; i < steps; i++) { const o = i * 32; lines.push([i, raw.getUint32(o), raw.getUint32(o + 4), raw.getUint32(o + 8), raw.getInt16(o + 12), raw.getInt16(o + 14), raw.getInt16(o + 16), raw.getInt16(o + 18), raw.getUint8(o + 20), raw.getUint8(o + 21), raw.getUint8(o + 22), raw.getUint32(o + 24), raw.getUint32(o + 28)].join(",")); }
ares.writeFile(`${out}_steps.csv`, "step,tick,vehicles,aliens,x,y,z,direction,type,mode,part,cpu,buildings\n" + lines.join("\n") + "\n");
ares.writeFile(`${out}_vi.csv`, "vi,origin,step,part,vehicle,rcp,skips,cuts\n" + rows.join("\n") + "\n");
if (stale) { const v = (o) => u(stale + o); say(`memory used by scenes: ${v(0)} scenes (${v(0x51C)} stored), ${v(4)} checked (${v(0x520)} stored), ${v(8)} blocks, ${v(12)} changed too early at ${v(0x18)} addresses, ${v(0x10)} not checked; longest shadow model ${v(0x524)}`);
  for (let i = 0; i < v(0x18); i++) { const o = 0x1C + i * 20; say(`  changed: 0x${(0x80000000 + v(o)).toString(16)} size ${v(o + 4).toString(16)} command ${v(o + 8).toString(16)} times ${v(o + 12)} first at step ${v(o + 16)}`); } }
{ // variables the original never sets (unset.c)
  const n = u(0x8073E800), r = ["step,site,value,retail"], q = (v) => (v & 0x8000 ? (v & 0xffff) - 0x10000 : v & 0xffff);
  for (let i = 0; i < Math.min(n, 380); i++) { const a = 0x8073E810 + 16 * i; r.push([u(a), u(a + 4), q(u(a + 8)), q(u(a + 12))].join(",")); }
  ares.writeFile(`${out}_unset.csv`, r.join("\n") + "\n"); say(`unset variables used ${n} times`);
}
if (shadows) { const d = new Uint8Array(ares.readRdram(shadows, 0x5000)); let h = ""; for (const b of d) h += b.toString(16).padStart(2, "0"); ares.writeFile(`${out}_shadows.hex`, h); }
if (stopAt) { const d = new Uint8Array(ares.readRdram(0x80740000, 16 * 0x5000)); let h = ""; for (const b of d) h += b.toString(16).padStart(2, "0"); ares.writeFile(`${out}_aliens.hex`, h); }
console.log(result);
