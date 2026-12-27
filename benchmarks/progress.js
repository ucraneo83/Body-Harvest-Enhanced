// Win a stage, save, die, start again (feature TEST_PROGRESS). Run through tools/progress.sh.
// args: rom outPrefix again|quit addrTest addrProgress addrMode addrSelection addrSave
const [rom, out, route, ...rest] = ares.args;
const [test, prog, mode, selection, save] = rest.map(Number);
const u = (a) => ares.read32(a) >>> 0, half = (a) => (ares.read32(a - (a & 3)) >>> (a & 2 ? 0 : 16)) & 0xffff;
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1), log = [];
const press = (b) => { p1.hold(b); ares.wait(0.1); p1.release(b); ares.wait(0.15); };
const say = (s) => { log.push(s); ares.writeFile(`${out}.txt`, log.join("\n") + "\n"); };
const shot = (n) => ares.screenshot().save(`${out}_${n}.png`);
ares.wait(6);
for (let i = 0; i < 200 && u(test) == 0; i++) press(i % 2 ? "A" : "Start");
p1.clear();
say(`first life after ${ares.frameCount()} refreshes`);
let last = 0, lastFrame = ares.frameCount(), life = u(prog), menus = 0, prompt = 0, result = "timeout";
const start = ares.frameCount();
while (ares.frameCount() - start < 60 * 420) {
  ares.wait(1 / 30);
  const steps = u(test), now = ares.frameCount();
  if (u(prog) != life) { life = u(prog); say(`life ${life} starts at step ${u(prog + 4)}, refresh ${now}, ${((now - lastFrame) / 60).toFixed(1)} s after the last step before it, ${menus} presses`); }
  if (u(test + 0x18)) { result = "done"; break; }
  if (steps != last) { if (Math.floor(steps / 20) != Math.floor(last / 20)) shot(`s${String(steps).padStart(4, "0")}`); last = steps; lastFrame = now; continue; }
  if (now - lastFrame < 60) continue;
  if (u(mode) == 7) continue; // loading
  if (menus < 60) shot(`m${String(menus).padStart(2, "0")}`);
  const sel = half(selection);
  if (u(mode) == 4 && (sel == 0x37 || sel == 0x38)) {
    if (!prompt) { prompt = now; say(`"Try Again / Quit" after ${((now - lastFrame) / 60).toFixed(1)} s`); }
    press(route == "quit" && sel == 0x37 ? "Down" : "A");
  } else press(menus % 2 && prompt ? "Start" : "A");
  menus++;
}
shot("end");
say(`${result}: ${u(test)} steps, beacon usable at step ${u(prog + 8)}, refused ${u(prog + 16)}, died ${u(prog + 20)}; saves ${u(save + 4)}, before the beacon ${u(prog + 12)}, blocks ${u(save + 8)}, retries ${u(save + 12)}, failures ${u(save + 16)}`);
const names = "level completed stage warp beacons lost score done failed done2 keysH keysL talksH talksL artifacts artifacts2 crystals objective+flags options limit w0 w1 w2 w3 w4 w5 w6".split(" ");
for (let i = 0; i < 45; i++) say(`state ${names[i] || "ammo" + (i - 27)}: ${[0, 1, 2].slice(0, life).map((l) => u(prog + 0x18 + 4 * (48 * l + i)).toString(16)).join(" ")}`);
// losses, limit, warning state and green of the fog, whenever one changes
let seen = "";
for (let i = 0; i < 500 && i * 4 < u(test); i++) {
  const w = u(prog + 0x258 + 4 * i), now = `lost ${w >>> 24} of ${(w >>> 16) & 255}, warning ${(w >>> 8) & 255}, fog ${w & 255}`;
  if (now.split(", fog")[0] != seen.split(", fog")[0] || (i * 4 % 100 == 0 && now != seen)) say(`watch step ${i * 4}: ${now}`);
  seen = now;
}
const s = Math.min(u(test), 8000) - 2 /* the last one may be half written */, raw = new DataView(ares.readRdram(0x80700000, s * 32)), lines = [];
for (let i = u(prog + 4); i < s; i++) { const o = i * 32; lines.push([i, raw.getUint32(o), raw.getUint32(o + 4), raw.getUint32(o + 8), raw.getUint32(o + 12), raw.getUint32(o + 16), raw.getUint32(o + 20), raw.getUint32(o + 28)].join(",")); }
ares.writeFile(`${out}_steps.csv`, "step,tick,vehicles,aliens,xy,zdir,type,buildings\n" + lines.join("\n") + "\n");
console.log(result);
