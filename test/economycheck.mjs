// THE TOWN'S TRADE (code/js/town/economy.js, assets/world/economy.json): every name in the table known; no unit lost or made twice; a
// town with its whole chain keeps bread on the market for two hours; one that makes nothing lives off the landing; one with neither stands.
import { readFileSync } from "node:fs";
import { createEconomy } from "../code/js/town/economy.js";
const T = JSON.parse(readFileSync(new URL("../assets/world/economy.json", import.meta.url)));
let bad = 0;
const fail = (m) => { bad++; console.log("FAIL " + m); };
for (const [n, t] of Object.entries(T.trades)) for (const k of ["takes", "makes", "keeps"]) for (const g in t[k] ?? {}) if (!T.goods[g]) fail(`${n} ${k} an unknown good: ${g}`);
for (const t of [...Object.values(T.sites), ...Object.values(T.crops), T.imports]) if (!T.trades[t]) fail(`an unknown trade: ${t}`);
for (const g in T.homes) if (!T.goods[g]) fail(`a household buys an unknown good: ${g}`);

const S = (key, o = {}) => ({ key, ...o });
const towns = {
  whole: [S("watermill"), S("barn"), S("ryeField", { farm: true, crop: "rye" }), S("cabbageField", { farm: true, crop: "cabbage" }), S("orchardGrove", { farm: true }), S("bakery7", { trade: "bakery" }), S("smithy8", { trade: "smithy" }),
          S("pottery2", { trade: "pottery" }), S("market"), S("tavern", { role: "inn" }), S("landing"), S("fisherHut")],
  imports: [S("market"), S("tavern", { role: "inn" }), S("landing")],
  nothing: [S("market"), S("tavern", { role: "inn" }), S("smithy1", { trade: "smithy" })],
};
for (const [name, sites] of Object.entries(towns)) {
  const eco = createEconomy(T, sites), total = () => eco.places.reduce((a, p) => a + Object.values(p.store).reduce((x, y) => x + y, 0), 0);
  let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
  const carriers = [null, null, null];
  let sold = 0, empty = 0, made = 0;
  for (let min = 0; min < 120; min++) {
    eco.tick(1);
    for (const p of eco.places) if (p.spec.makes && !p.spec.alone) made += eco.work(p) === "made";
    carriers.forEach((h, i) => { if (h) { const b = total(); eco.lay(h); if (Math.abs(total() - b - h.n) > 1e-6) fail(`${name}: units lost on the way`); carriers[i] = null; } else if ((carriers[i] = eco.haul())) eco.lift(carriers[i]); });
    for (let k = 0; k < 2; k++) { const w = eco.shopping(rnd()); if (w) { if (eco.buy(w.good, w.at)) sold++; else fail(`${name}: sent to a shop that has no ${w.good}`); } }
    if (min % 3 === 0) eco.eat(eco.places.find((p) => p.trade === "inn"));
    for (const p of eco.places) for (const [g, n] of Object.entries(p.store)) if (n < -1e-6) fail(`${name}: ${g} below nothing at ${p.trade}`);
    if (min > 20 && (eco.at(sites.find((s) => s.key === "market")).store.bread ?? 0) < 1) empty++;
    for (const p of eco.places) if (p.trade !== "landing" && /undefined|\{/.test(eco.says(p, (l) => l[0]))) fail(`${name}: ${p.trade} says "${eco.says(p, (l) => l[0])}"`);
  }
  const h = eco.haul(); if (h) { const b = total(); eco.drop(h); if (Math.abs(total() - b - h.n) > 1e-6) fail(`${name}: a haul given up is lost`); }
  console.log(`${name}: ${made} bouts of work, ${sold} sold, the market without bread ${empty} of 99 minutes`);
  if (name !== "nothing" && (sold < 120 || empty > 25)) fail(`${name}: the town goes short`);
}
console.log(bad ? `${bad} FAILED` : "economycheck OK"); process.exit(bad ? 1 : 0);
