// THE CHECKS, ALL OF THEM (2026-12-01): every node check in build/, one after another, each in its own process (they
// load the game's modules into node's globals: build/nodeenv.mjs), and a line each -- PASS, or FAIL with the check's
// own last lines -- and the time it took. Exit 1 if any failed. None needs a browser or a GPU. (A .py check runs in
// python3.)
//
//     node build/checks.mjs            # all
//     node build/checks.mjs town door  # the checks whose names hold these words
//     node build/checks.mjs -j 2       # two at a time (~half the wall time; ~2 GB at its peak)
import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SLOW = ["float", "hidden", "town", "assembly"];   // (in rising order of time: under -j the last starts first)
// (the slow ones last: a town plan is ~1 s in node, the furnishing tables assemble every dwelling)
const CHECKS = [
  ["link", "linkcheck.mjs"], ["period", "periodcheck.mjs"],
  ["fauna", "faunacheck.mjs"],
  ["furnish", "furnishcheck.mjs", "--tables"], ["drive", "drivecheck.mjs"], ["lift", "elevatorcheck.mjs"], ["boat", "boatcheck.mjs"],
  ["town", "towncheck.mjs"],
  ["roof", "roofcheck.mjs"],   // (every numeric gable / hip roof over the wall boxes under it: yaw 0 runs its length along z)
  ["ring", "ringcheck.mjs"],   // (every ring of box copies written as numbers turned as a ring: yaw -t, not the mirror +t)
  ["material", "materialcheck.mjs"],   // (every material an item names is a colour, a role of its own or in the library)
  ["hidden", "hiddencheck.mjs"],   // (no part of an item wholly inside one of its own square boxes: never seen)
  ["doorwalk", "doorwalk.mjs"],   // (the walker gets through every door of the village and the dwellings, along its own axis)
  ["archtext", "archtextcheck.mjs"],   // (every building said as text and read back builds the very same)
  ["assembly", "asmcheck.mjs"],   // (one assembly of every architecture asset read by five: no furniture set left out by
                                     //  room.js fitFurniture -- a hanging item wants `solid: false` --, no two copies of one item part
                                     //  standing in each other, and the finishes: names over every finish, and every village, farm
                                     //  kin and dwelling finish dressing all its parts; no house door blocked inside, every village
                                     //  site and dwelling within its own yard (`site.out`: what reaches past by design), every standing spot on a floor;
                                     //  fit, overlap --all, finish --bare village/ dwellings/ --strict, door, foot, spot run each alone)
  ["float", "floatcheck.mjs"],   // (no part of an item off the ground and touching none of its others: adrift)
  ["script", "scriptcheck.mjs"],   // (every page's inline scripts parse: index.html's game is run by no other check)
  ["shape", "shapecheck.mjs"],   // (shapes.js: each rig keeps its law, closed curves close, every frame drawable)
  ["form", "formcheck.py"],   // (the world files tools/jsonedit.py edits stay plain json dumps)
];
// (-j N: N checks at once, each still its own process, the slow ones started first so they overlap; the lines are
//  printed in the list's order once all are done. Opt-in: the assembly pass and the town plans each peak near 1 GB)
const argv = process.argv.slice(2), ji = argv.indexOf("-j"), JOBS = ji >= 0 ? Math.max(1, +argv[ji + 1] || 1) : 1;
const want = argv.filter((a, i) => !(ji >= 0 && (i === ji || i === ji + 1)));
const run = want.length ? CHECKS.filter(([n]) => want.some((w) => n.includes(w))) : CHECKS;
const one = ([name, file, ...args]) => new Promise((done) => {
  const t0 = Date.now(), out = [];
  const c = spawn(file.endsWith(".py") ? "python3" : process.execPath, [path.join(HERE, file), ...args]);
  c.stdout.on("data", (b) => out.push(b)); c.stderr.on("data", (b) => out.push(b));
  c.on("close", (status) => done({ name, ok: status === 0, secs: (Date.now() - t0) / 1000, text: Buffer.concat(out).toString("utf8") }));
});
// (the longest first when running several: they set the wall time)
const order = JOBS > 1 ? [...run].sort((a, b) => (SLOW.indexOf(b[0]) + 1 || 0) - (SLOW.indexOf(a[0]) + 1 || 0)) : run;
const results = new Map();
let next = 0;
const worker = async () => { while (next < order.length) { const c = order[next++]; results.set(c[0], await one(c)); } };
const T0 = Date.now();
await Promise.all(Array.from({ length: Math.min(JOBS, order.length) }, worker));
let failed = 0;
for (const [name] of run) {
  const r = results.get(name);
  console.log(`${r.ok ? "PASS" : "FAIL"} ${name.padEnd(8)} ${r.secs.toFixed(1).padStart(5)} s`);
  if (!r.ok) {
    failed++;
    const tail = r.text.split("\n").filter((l) => l && !l.startsWith("pregen")).slice(-8);
    for (const l of tail) console.log(`       ${l.slice(0, 200)}`);
  }
}
if (JOBS > 1) console.log(`(${JOBS} at once: ${((Date.now() - T0) / 1000).toFixed(1)} s in all)`);
console.log(failed ? `${failed} of ${run.length} checks failed\nFAIL` : `${run.length} checks\nPASS`);
process.exit(failed ? 1 : 0);
