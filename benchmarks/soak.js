// Mode changes and actions. Run through tools/build_src.sh soak.
// args: rom outPrefix seconds(unused) addrTick addrPrep addrGfx addrMode addrStats addrPlayer
const [rom, out, , ...rest] = ares.args;
const [tick, prep, gfx, mode, stats, player] = rest.map(Number);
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
const u = (a) => ares.read32(a) >>> 0;
const rows = [];
let shot = 0;
const act = (name, fn, secs) => {
  const v0 = ares.frameCount(), t0 = u(tick), s0 = stats ? u(stats + 4) : 0;
  fn();
  if (secs) ares.wait(secs);
  const dv = (ares.frameCount() - v0) / 60;
  const pos = u(player);
  const st = []; for (let j = 0; j < 13; j++) st.push(stats ? u(stats + 4 * j) : 0);
  rows.push(`${name.padEnd(16)} mode ${String(u(mode)).padStart(2)} steps/s ${((u(tick) - t0) / dv).toFixed(1).padStart(5)} pictures/s ${stats ? ((u(stats + 4) - s0) / dv).toFixed(1).padStart(5) : "  -"} pos ${ares.read32(pos) >> 16},${ares.read32(pos + 4) >> 16} cpu ${(u(prep) / 46875).toFixed(1)} rcp ${(st[12] / 46875).toFixed(1)} skips ${st[2]} waits ${st[3]} cuts ${st[4]} stray ${st[5]} tags ${st[6]} pairs ${st[7]} vpairs ${st[8]}`);
  ares.screenshot().save(`${out}_s${String(shot++).padStart(2, "0")}_${name.replace(/ /g, "_")}.png`);
  ares.writeFile(`${out}_soak.txt`, rows.join("\n") + "\n");
};
act("stand", () => {}, 1);
act("run", () => p1.stick(0, 1), 2);
act("run turn", () => p1.stick(0.7, 0.7), 1.5);
act("aim R", () => { p1.clear(); p1.hold("R"); }, 1);
act("aim turn", () => p1.stick(0.6, 0.2), 1);
act("shoot", () => { p1.hold("Z"); }, 1.5);
act("release", () => { p1.clear(); }, 1);
act("pause", () => press("Start"), 2);
act("resume", () => press("A"), 2);
act("run again", () => p1.stick(0, 1), 1.5);
act("L", () => { p1.clear(); press("L", 0.3); }, 1);
for (const b of ["A", "B", "C-Up", "C-Down", "C-Left", "C-Right", "Up", "Down"]) {
  try { act("button " + b, () => press(b, 0.2), 1.2); } catch (e) { rows.push(`button ${b}: ${e}`); }
}
act("run last", () => p1.stick(0.3, 1), 3);
p1.clear();
act("end", () => {}, 1);
console.log(rows.join("\n"));
