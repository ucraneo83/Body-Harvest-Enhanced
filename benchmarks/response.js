// Delay from a button press to the first changed picture. Run through tools/response.sh.
// args: rom outPrefix press(-1 = never, else refreshes after the start) addrTick addrYaw addrPlayer addrMode handling(0/1)
// The emulator repeats itself exactly, so a run with a press differs from the run without one only because of the press.
const [rom, out, pressA, ...rest] = ares.args;
const at = Number(pressA), [tick, yaw, player, mode, handling] = rest.map(Number);
ares.setRenderer("angrylion");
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
ares.wait(2.5);
const u = (a) => ares.read32(a) >>> 0, s16 = (a) => { const w = ares.read32(a & ~3); return (a & 2) ? (w << 16) >> 16 : w >> 16; };
const rows = ["refresh,tick,yaw,facing,x,z,mode,part"];
let part = "stand", i = 0;
const row = () => { const p = u(player); rows.push([i++, u(tick), s16(yaw), s16(p + 6), s16(p), s16(p + 4), u(mode), part].join(",")); };
if (!handling) {
  for (let n = 0; n < 24; n++) {
    if (n == at) p1.hold("C-Left");
    ares.wait(1 / 60);
    row();
    ares.screenshot().save(`${out}_${String(n).padStart(2, "0")}.png`);
  }
} else {
  const act = (name, on, off, secs) => { part = name; on(); for (let n = 0; n < secs * 60; n++) { ares.wait(1 / 60); row(); } off(); part = "rest"; for (let n = 0; n < 60; n++) { ares.wait(1 / 60); row(); } };
  act("camera C-Left", () => p1.hold("C-Left"), () => p1.release("C-Left"), 2);
  act("run, stick right", () => p1.stick(1, 0), () => p1.stick(0, 0), 2);
  act("run, stick back", () => p1.stick(0, -1), () => p1.stick(0, 0), 2);
  for (const v of [0.25, 0.5, 0.75, 1]) act(`aim ${v}`, () => { p1.hold("R"); p1.stick(v, 0); }, () => { p1.stick(0, 0); p1.release("R"); }, 2);
  act("aim 1 with A", () => { p1.hold("R"); p1.hold("A"); p1.stick(1, 0); }, () => { p1.stick(0, 0); p1.release("A"); p1.release("R"); }, 2);
}
ares.writeFile(`${out}.csv`, rows.join("\n") + "\n");
