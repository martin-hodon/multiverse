// node test/faunacheck.mjs -- every period's cast (fauna.js faunaCast over assets/world/fauna.json): how many species,
// and that every name the table gives is a species (species.js SPECIES, read from its source; or one the catalogue has,
// assets/creatures, cast lazily) or one of deep time's catalogue beasts. Exits 1 on a name that is none of these.
import fs from "node:fs";
import { assetKeys, readAsset } from "./nodeenv.mjs";
import { faunaCast } from "../code/js/creatures/fauna.js";
import { ownKinds } from "../code/js/creatures/creatures.js";
const root = new URL("../", import.meta.url).pathname;
const src = fs.readFileSync(root + "code/js/creatures/species.js", "utf8"), body = src.slice(src.indexOf("export const SPECIES"));
const names = new Set([...body.matchAll(/^\s+A\("([^"]+)"\)/gm)].map((m) => m[1]));
for (const m of body.matchAll(/^\s+(?:tauric|beastman)\("([^"]+)"/gm)) names.add(m[1]);
const table = readAsset("world/fauna");
const periods = Object.keys(readAsset("world/periods").periods);
const species = [...names].map((name) => ({ name }));
const catalogue = new Set(assetKeys("creatures", { deep: true }).flatMap((k) => { const d = readAsset(k); return d ? [d, ...ownKinds(d)] : []; }).map((d) => d.name).filter(Boolean));
let bad = 0;
for (const p of periods) {
  const counts = [];
  for (const seed of [1, 7, 42, 1234]) {
    const f = faunaCast(species, table, p, seed, (nm) => catalogue.has(nm));
    if (!f) { console.log(`FAIL ${p}: no region`); bad++; break; }
    if (f.missing.length) { console.log(`FAIL ${p}: not species -- ${f.missing.join(", ")}`); bad++; }
    counts.push(`${[...f.names].filter((n) => names.has(n)).length}+${f.lazy.length}`);
  }
  console.log(`${p.padEnd(11)} ${table.periods[p]?.region?.padEnd(14)} species ${counts.join(" / ")} (seeds 1, 7, 42, 1234) of ${names.size}`);
}
const kinds = new Map(assetKeys("creatures", { deep: true }).flatMap((k) => { const d = readAsset(k); return d ? [d, ...ownKinds(d)] : []; }).map((d) => [d.name, d]));
const flies = (d) => !!(d?.fly || d?.flags?.fly || d?.flight || d?.flags?.flight);
for (const [region, { country }] of Object.entries(table.regions)) for (const [ground, list] of Object.entries(country)) {   // (what lives out on its land: known, and in its sky what flies)
  if (!table.countryKinds[ground]) { console.log(`FAIL ${region}: no such ground, ${ground}`); bad++; }
  for (const name of Object.keys(list)) if (!names.has(name) && !kinds.has(name)) { console.log(`FAIL ${region} ${ground}: not species -- ${name}`); bad++; }
    else if ((ground === "sky" || ground === "night") && kinds.has(name) && !flies(kinds.get(name))) { console.log(`FAIL ${region} ${ground}: ${name} does not fly`); bad++; }
}
const used = new Set(Object.values(table.regions).flatMap((r) => [...r.farm, ...r.wild, ...r.myth]).concat(table.deep, Object.values(table.periods).flatMap((p) => [...(p.add ?? []), ...(p.myth ?? [])])));
console.log(`in no region: ${[...names].filter((n) => !used.has(n)).join(", ")}`);
console.log(bad ? `${bad} FAIL` : "PASS");
process.exit(bad ? 1 : 0);
