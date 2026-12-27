// The camera coming back behind Adam in every way it can. Run through tools/camera.sh.
// args: rom outPrefix addrLog addrTest
const [rom, out, ...rest] = ares.args, [log, test] = rest.map(Number);
const u = (a) => ares.read32(a) >>> 0;
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1);
ares.wait(6);
for (let i = 0; i < 200 && u(test) == 0; i++) { p1.hold(i % 2 ? "A" : "Start"); ares.wait(0.1); p1.release(i % 2 ? "A" : "Start"); for (let j = 0; j < 6 && u(test) == 0; j++) ares.wait(0.1); }
p1.clear();
for (let i = 0; i < 240 && !u(test + 0x18); i++) ares.wait(0.5);
const n = u(log), d = new DataView(ares.readRdram(log + 16, n * 144)), rows = [];
for (let i = 0; i < n; i++) { const r = []; for (let j = 0; j < 36; j++) r.push(d.getInt32(i * 144 + j * 4)); rows.push(r.join(",")); }
ares.writeFile(`${out}_log.csv`, rows.join("\n") + "\n");
console.log(`done ${u(test)} steps, ${n} pictures`);
