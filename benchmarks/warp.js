// Pictures after some steps of play. Run through tools/warp_look.sh. args: rom outPrefix addrTest
const [rom, out, addr] = ares.args, test = Number(addr);
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1);
ares.wait(6);
for (let i = 0; i < 200 && ares.read32(test) == 0; i++) { p1.hold(i % 2 ? "A" : "Start"); ares.wait(0.1); p1.release(i % 2 ? "A" : "Start"); ares.wait(0.2); }
p1.clear();
for (const step of [8, 28, 48, 68, 88, 108]) {
  for (let k = 0; k < 2000 && ares.read32(test) < step; k++) ares.wait(1 / 60);
  ares.screenshot().save(`${out}_${String(step).padStart(4, "0")}.png`);
}
console.log("done");
