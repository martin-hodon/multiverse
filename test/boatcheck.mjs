// THE BOAT CHECK (2026-12-01): every period's `boat` (assets/world/periods.json), and every ship named on the
// command line, rigged as the fisherman's is (boatrig.js) -- FAIL where the rower's places leave the hull: the thwart
// above the water and inside the hull's length, the oarlocks inside its breadth (a hand's breadth over is allowed:
// they stand on the gunwale), the bottom boards within its length and breadth. The hull is the item's bounds about its
// waterline marker, its breadth at the seat boatrig.js hullBeam's.
// And of every ship there is, each part by itself: FAIL where one but the hull and what belongs in the water (rudders, oars,
// anchors, the keel) hangs through below the hull's lowest point (a sampan's round shelter did, its hoops with it).
//
//     node test/boatcheck.mjs                         # the periods' boats
//     node test/boatcheck.mjs items/ships/felucca     # and these (a boat to try before a period takes it)
import { load, ROOT, assetBank } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";

const { itemGroup } = await load("code/js/arch/architecture.js"), { boatRig, hullBeam } = await load("code/js/items/boatrig.js");
const { periods } = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/world/periods.json"), "utf8"));
const boats = new Map();
for (const [k, P] of Object.entries(periods)) if (P.boat) boats.set(P.boat, [...(boats.get(P.boat) ?? []), k]);
for (const b of process.argv.slice(2)) if (!boats.has(b)) boats.set(b, ["(asked)"]);

const r2 = (a) => a.map((v) => +v.toFixed(2)).join(", ");
let bad = 0;
for (const [b, who] of boats) {
  const built = itemGroup(b).userData.built, R = boatRig(built), W = R.waterline;
  const lo = built.bounds.lo.map((v, i) => v - W[i]), hi = built.bounds.hi.map((v, i) => v - W[i]), no = [];
  if (R.seat[1] <= 0) no.push(`the seat is under the water (y ${R.seat[1].toFixed(2)})`);
  if (R.seat[0] < lo[0] || R.seat[0] > hi[0]) no.push(`the seat is off the hull (x ${R.seat[0].toFixed(2)})`);
  const beam = hullBeam(built, W, R.seat) ?? hi[2];   // (the hull's breadth at the seat: not its oars', its float's)
  if (R.oarlock[2] > beam + .1 || R.oarlock[0] < lo[0] || R.oarlock[0] > hi[0]) no.push(`the oarlocks are off the hull [${r2(R.oarlock)}]`);
  if (R.boards[0] > (hi[0] - lo[0]) / 2 || R.boards[1] > beam) no.push(`the bottom boards are wider than the hull [${r2(R.boards)}]`);
  console.log(`${b.padEnd(28)} ${who.join(" ").padEnd(30)} seat [${r2(R.seat)}] oarlock [${r2(R.oarlock)}]${no.length ? "  FAIL: " + no.join("; ") : ""}`);
  bad += no.length;
}
const { buildItem } = await load("code/js/items/items.js"), bank = assetBank("items"), mats = bank.get("items/materials").materials;
const WET = /hull|keel|rudder|oar|paddle|yuloh|sweep|anchor|ram|spur|screw|propeller|shaft|skeg|fin|float|outrigger|leeboard/i; let ships = 0;
for (const [name, def] of bank) {
  if (!/^items\/(ships|modern\/sea)\//.test(name) || !def.parts?.some((p) => p.type === "hull")) continue;
  const lowest = (parts) => { try { return buildItem({ ...def, parts, holds: undefined, markers: undefined }, bank, mats, { seed: 1 }).bounds.lo[1]; } catch { return Infinity; } };
  const keel = lowest(def.parts.filter((p) => p.type === "hull")); ships++;
  for (const p of def.parts) if (p.type !== "hull" && !WET.test(`${p.id} ${p.use ?? ""}`)) { const y = lowest([p]); if (y < keel - .05) { bad++; console.log(`${name}: "${p.id}" hangs ${(keel - y).toFixed(2)} m below the keel  FAIL`); } }
}
console.log(`${ships} ships looked at from below`);
console.log(bad ? `${bad} misplaced\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
