// THE ASSEMBLY CHECKS, ONE PASS (2026-12-01): the fit, the overlap, the door, the foot and the finish checks each
// assembled every architecture asset (the door and foot checks the village and dwelling ones) (~17 s of the ~19 each took), the same 433 assemblies three times -- here each is assembled once
// and all read it: test/fitcheck.mjs leftOutOf (no furniture set left out; components/ aside), test/overlapcheck.mjs
// overlapsOf (no two copies of one item part standing in each other), then test/finishcheck.mjs runFinishCheck with
// the suite's flags (--bare village/ dwellings/ --strict), its buildings already in archAssembly's cache; and
// test/doorcheck.mjs blockedDoorsOf (no door blocked just inside), test/footcheck.mjs pastYardOf (a site within its
// own yard), test/windcheck.mjs wrongOf (no face wound inside out), test/spotcheck.mjs spotsOffOf (every standing spot on a floor: archBuilding by name, which finds the
// assembly in archAssembly's cache). Each still runs alone.
//
//     node test/asmcheck.mjs              # every architecture asset, and the finishes
//     node test/asmcheck.mjs village/ el- # those whose path holds one of these (no finish pass)
import { load, archNames, argWords } from "./nodeenv.mjs";
import { leftOutOf } from "./fitcheck.mjs";
import { overlapsOf } from "./overlapcheck.mjs";
import { runFinishCheck } from "./finishcheck.mjs";
import { blockedDoorsOf } from "./doorcheck.mjs";
import { pastYardOf } from "./footcheck.mjs";
import { spotsOffOf } from "./spotcheck.mjs";
import { wrongOf } from "./windcheck.mjs";

const { archAssembly, archBuilding } = await load("code/js/arch/architecture.js"), { ASSETS } = await load("code/js/base/catalogue.js");
const which = argWords();
const HOUSE = /^(village|dwellings)\/[^/]+$/, YARD = /^(village|dwellings)\//;   // (the door check's buildings; the foot check's)
let left = 0, over = 0, door = 0, doors = 0, foot = 0, spot = 0, spots = 0, wind = 0, n = 0;
for (const b of archNames({ which })) {
  let A; try { A = archAssembly(b, {}); } catch (e) {
    if (HOUSE.test(b)) { door++; console.log(`door: ${b}: does not build: ${e.message.slice(0, 120)}`); }   // (a house must; a landmark that does not assemble alone is linkcheck's and the town's)
    continue;
  }
  n++;
  if (!b.startsWith("components/")) for (const l of leftOutOf(b, A)) { left++; console.log(`fit: ${l}`); }
  for (const l of overlapsOf(b, A)) { over++; console.log(`overlap: ${l}`); }
  if (HOUSE.test(b)) { const r = blockedDoorsOf(b, A); doors += r.doors; for (const l of r.lines) { door++; console.log(`door: ${l}`); } }
  for (const l of wrongOf(A)) { wind++; console.log(`wind: ${b}: ${l}`); }
  if (YARD.test(b)) { const r = pastYardOf(b, A); if (r) { foot++; console.log(`foot: ${r}`); } }
  const doc = YARD.test(b) ? ASSETS.get(`architecture/${b}`) : null;   // (the spot check's: built by name, its assembly the one above)
  if (doc?.parts && !Array.isArray(doc.parts)) {
    let d; try { d = archBuilding(b, { name: `architecture/${b}`, finish: null }); } catch (e) { spot++; console.log(`spot: ${b}: not built -- ${e.message.slice(0, 120)}`); }
    if (d?.floorY) { const r = spotsOffOf(`architecture/${b}`, doc, d); spots += r.spots; for (const l of r.lines) { spot++; console.log(`spot: ${l}`); } }
  }
}
console.log(`${n} assemblies: ${left} sets left out, ${over} overlapping pairs, ${door} of ${doors} doors blocked, ${foot} sites past their yard, ${spot} of ${spots} standing spots off their floors, ${wind} parts wound inside out`);
const fin = which.length ? 0 : await runFinishCheck(["node", "finishcheck.mjs", "--bare", "village/", "dwellings/", "--strict"]);
const bad = left + over + door + foot + spot + wind + fin;
console.log(bad ? `${bad} failures\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
