// Saves memory blocks at every game step in a range, without changing the ROM. Used by tools/scene_watch.sh.
// args: rom outPrefix addrTest firstStep lastStep name:address:size...
const [rom, out, t, a, b, ...blocks] = ares.args;
const T = Number(t), first = Number(a), last = Number(b);
const u = (x) => ares.read32(x) >>> 0;
ares.setRenderer("angrylion"); ares.loadRom(rom); ares.resume();
const p1 = ares.controller(1);
const press = (k) => { p1.hold(k); ares.wait(0.1); p1.release(k); ares.wait(0.2); };
ares.wait(6);
// the same presses as era.js, so that the run is the same
for (let m = 0; m < 200 && u(T) == 0; m++) { press(m % 2 ? "A" : "Start"); for (let i = 0; i < 4 && u(T) == 0; i++) ares.wait(0.1); }
p1.clear();
const list = blocks.map((x) => x.split(":")).map(([n, p, s]) => [n, Number(p), Number(s)]);
let seen = 0; const lines = []; const f0 = ares.frameCount();
while (ares.frameCount() - f0 < 60 * 420) {
  ares.wait(1 / 60);
  const step = u(T);
  if (step == seen) continue;
  seen = step;
  if (step > last) break;
  if (step < first) continue;
  for (const [n, p, s] of list) { let h = ""; for (const v of new Uint8Array(ares.readRdram(p, s))) h += v.toString(16).padStart(2, "0"); lines.push(`${step} ${n} ${h}`); }
}
ares.writeFile(`${out}_watch.txt`, lines.join("\n") + "\n");
console.log(`stopped at step ${seen}`);
