// THE ASSEMBLY CHECKS, ONE PASS (2026-12-01): the fit, the overlap, the door, the foot and the finish checks each
// assembled every architecture asset (the door and foot checks the village and dwelling ones) (~17 s of the ~19 each took), the same 433 assemblies three times -- here each is assembled once
// and all read it: build/fitcheck.mjs leftOutOf (no furniture set left out; components/ aside), build/overlapcheck.mjs
// overlapsOf (no two copies of one item part standing in each other), then build/finishcheck.mjs runFinishCheck with
// the suite's flags (--bare village/ dwellings/ --strict), its buildings already in archAssembly's cache; and
// build/doorcheck.mjs blockedDoorsOf (no door blocked just inside), build/footcheck.mjs pastYardOf (a site within its
// own yard), build/spotcheck.mjs spotsOffOf (every standing spot on a floor: archBuilding by name, which finds the
// assembly in archAssembly's cache). Each still runs alone.
//
//     node build/asmcheck.mjs              # every architecture asset, and the finishes
//     node build/asmcheck.mjs village/ el- # those whose path holds one of these (no finish pass)
import { load, archNames, argWords } from "./nodeenv.mjs";
import { leftOutOf } from "./fitcheck.mjs";
import { overlapsOf } from "./overlapcheck.mjs";
import { runFinishCheck } from "./finishcheck.mjs";
import { blockedDoorsOf } from "./doorcheck.mjs";
import { pastYardOf } from "./footcheck.mjs";
import { spotsOffOf } from "./spotcheck.mjs";

const { archAssembly, archBuilding } = await load("architecture.js"), { ASSETS } = await load("catalogue.js");
const which = argWords();
const HOUSE = /^(village|dwellings)\/[^/]+$/, YARD = /^(village|dwellings)\//;   // (the door check's buildings; the foot check's)
let left = 0, over = 0, door = 0, doors = 0, foot = 0, spot = 0, spots = 0, n = 0;
for (const b of archNames({ which })) {
  let A; try { A = archAssembly(b, {}); } catch (e) {
    if (HOUSE.test(b)) { door++; console.log(`door: ${b}: does not build: ${e.message.slice(0, 120)}`); }   // (a house must; a landmark that does not assemble alone is linkcheck's and the town's)
    continue;
  }
  n++;
  if (!b.startsWith("components/")) for (const l of leftOutOf(b, A)) { left++; console.log(`fit: ${l}`); }
  for (const l of overlapsOf(b, A)) { over++; console.log(`overlap: ${l}`); }
  if (HOUSE.test(b)) { const r = blockedDoorsOf(b, A); doors += r.doors; for (const l of r.lines) { door++; console.log(`door: ${l}`); } }
  if (YARD.test(b)) { const r = pastYardOf(b, A); if (r) { foot++; console.log(`foot: ${r}`); } }
  const doc = YARD.test(b) ? ASSETS.get(`architecture/${b}`) : null;   // (the spot check's: built by name, its assembly the one above)
  if (doc?.parts && !Array.isArray(doc.parts)) {
    let d; try { d = archBuilding(b, { name: `architecture/${b}`, finish: null }); } catch (e) { spot++; console.log(`spot: ${b}: not built -- ${e.message.slice(0, 120)}`); }
    if (d?.floorY) { const r = spotsOffOf(`architecture/${b}`, doc, d); spots += r.spots; for (const l of r.lines) { spot++; console.log(`spot: ${l}`); } }
  }
}
console.log(`${n} assemblies: ${left} sets left out, ${over} overlapping pairs, ${door} of ${doors} doors blocked, ${foot} sites past their yard, ${spot} of ${spots} standing spots off their floors`);
const fin = which.length ? 0 : await runFinishCheck(["node", "finishcheck.mjs", "--bare", "village/", "dwellings/", "--strict"]);
const bad = left + over + door + foot + spot + fin;
console.log(bad ? `${bad} failures\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
