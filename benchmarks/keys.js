// Presses a list of buttons and takes a picture after each. args: rom outPrefix addrOptions key[:seconds]...
// addrOptions can be several addresses with commas: their words are logged after each key.
// Keys: names of buttons, Up/Down/Left/Right on the D-pad, "-" waits, "A+B" presses both, RESET restarts the console.
const [rom, out, optA, ...keys] = ares.args;
ares.setRenderer("angrylion");
ares.loadRom(rom);
ares.resume();
const p1 = ares.controller(1), log = [];
ares.wait(6);
keys.forEach((k, i) => {
  const [names, secs] = k.split(":");
  if (names == "RESET") ares.reset(); // the cartridge memory stays
  const list = names == "-" || names == "RESET" ? [] : names.split("+");
  list.forEach(b => p1.hold(b)); ares.wait(0.1); list.forEach(b => p1.release(b));
  ares.wait(Number(secs || 1.5));
  ares.screenshot().save(`${out}_${String(i).padStart(2, "0")}.png`);
  log.push(`${i} ${names} options ${optA.split(",").map(a => (ares.read32(Number(a)) >>> 0).toString(16)).join(" ")}`);
});
ares.writeFile(`${out}.txt`, log.join("\n") + "\n");
