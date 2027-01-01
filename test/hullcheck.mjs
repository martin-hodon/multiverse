// THE HULL CHECK (2026-12-31): the plan of every ship at the water (items/hullplan.js), by which the game keeps the water out of
// it (land/dryhulls.js): there is one, it runs the hull's length, both ways as broad as the skin, narrowing at the ends.
//     node test/hullcheck.mjs
import { load, ROOT } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";
const { itemGroup } = await load("code/js/arch/architecture.js"), { hullPlan, STATIONS } = await load("code/js/items/hullplan.js");
const { ships } = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/world/ships.json"), "utf8")), wrong = [];
for (const [id, s] of Object.entries(ships)) {
  const built = itemGroup(s.item).userData.built, wl = built.markers.find((m) => m.role === "waterline")?.at, plan = wl && hullPlan(built, wl);
  if (!plan) { wrong.push(`${id}: no plan at its waterline`); continue; }
  const { lo, hi } = built.bounds, at = (k) => plan.breadths[3 * k + 1], mid = at(STATIONS >> 1), beam = Math.max(-lo[2], hi[2]);
  if (plan.x1 - plan.x0 < .55 * (hi[0] - lo[0])) wrong.push(`${id}: its plan is ${(plan.x1 - plan.x0).toFixed(1)} m of ${(hi[0] - lo[0]).toFixed(1)}`);
  if (!(mid > .1 && mid < beam + .1)) wrong.push(`${id}: ${mid.toFixed(2)} m broad amidships, its half beam ${beam.toFixed(2)}`);
  for (let k = 4; k < STATIONS - 4; k++) if (!(at(k) > .3 * mid)) { wrong.push(`${id}: pinched to ${at(k).toFixed(2)} m at station ${k}`); break; }
}
for (const w of wrong) console.log(w);
console.log(`hulls: ${Object.keys(ships).length} ships, ${wrong.length} wrong`); process.exit(wrong.length ? 1 : 0);
