// THE DOOR WALK (2026-12-24): can the walker get THROUGH every door? doorcheck.mjs looks for a thing standing behind one and
// passes over the wall the door is cut in -- so eight round houses whose doorway was never cut, and three with the marker
// before blind wall, passed it for weeks; accesscheck.mjs counts a room under a pitched roof as roof space. Here each `door`
// marker is walked along its own axis, whichever way it is turned, from REACH outside to REACH inside, against the wall field
// the game walks by (architecture.js archWallField, its low doors ducked through), free to sidestep within the door's width.
//
//     node test/doorwalk.mjs             # the village and the dwellings: FAIL if a door is shut
//     node test/doorwalk.mjs melk krak   # those whose path holds one of these
import { load, archNames, argWords } from "./nodeenv.mjs";

const REACH = .7, STEP = .05, R = .18;   // (R the game's walker, as archAccess has it)
const RIM = [[0, 0], [R, 0], [-R, 0], [0, R], [0, -R]];
// shut on purpose, or walked round: a closed gate, a shrine's own doors, a rack or a lamp pillar standing before the way in
const SHUT = { "village/drum-tower": "its gate is a closed leaf on a solid base", "village/egypt-chapel": "the sanctuary's shut doors",
               "village/boathouse": "the boat rack stands across it", "village/mandir": "the lamp pillar stands before the stair",
               "versailles@51.5,10.0": "a stair's flank .7 m behind it: one turns aside" };   // (NAME, or NAME@x,z for one door of many)
const { archAssembly, archWallField } = await load("code/js/arch/architecture.js");
const words = argWords(), names = archNames({ which: words.length ? words : ["village/", "dwellings/"] });
let doors = 0, bad = 0;
for (const n of names) {
  let asm, walls = null;
  try { asm = archAssembly(n, {}); } catch (e) { console.log(`${n}: does not build: ${e.message.slice(0, 120)}`); bad++; continue; }
  for (const p of asm.parts) if (p.kind === "marker" && p.role === "door") for (const [k0, [yaw, x, y, z]] of p.instances.entries()) {
    walls ??= archWallField(n, {});
    doors++;
    const own = (v, d) => (Array.isArray(v) ? v[k0] : v) ?? d, W = own(p.data?.w, .9);   // (a size a door, or one for all)
    const c = Math.cos(yaw), s = Math.sin(yaw), M = Math.round(W / 2 / STEP) + 4;
    const free = (i, v) => Math.abs(i) <= M && !RIM.some(([a, b]) => walls(x + i * STEP * c + v * s + a, z - i * STEP * s + v * c + b, y + .55, y + 1.7));
    let at = new Set();
    for (let i = -M; i <= M; i++) if (free(i, REACH)) at.add(i);
    for (let k = Math.round(2 * REACH / STEP); k >= 0 && at.size; k--) {
      const v = -REACH + k * STEP, to = [...at].flatMap((i) => [i - 1, i, i + 1]).filter((i) => free(i, v)), next = new Set(to);
      while (to.length) { const i = to.pop(); for (const j of [i - 1, i + 1]) if (!next.has(j) && free(j, v)) { next.add(j); to.push(j); } }
      at = next;
    }
    if (at.size) continue;
    const why = SHUT[n] ?? SHUT[`${n}@${x.toFixed(1)},${z.toFixed(1)}`];
    if (why) { console.log(`${n}: known -- ${why}`); continue; }
    bad++; console.log(`${n}: ${p.name} at [${[x, y, z].map((q) => q.toFixed(1)).join(", ")}], ${W} x ${own(p.data?.h, "?")} m: no way through`);
  }
}
console.log(`${names.length} buildings, ${doors} doors, ${bad} shut`);
console.log(bad ? "FAIL" : "PASS");
process.exit(bad ? 1 : 0);
