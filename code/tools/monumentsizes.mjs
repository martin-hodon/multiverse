// THE MONUMENTS' SIZES (assets/world/monuments.json): each landmark's asset and its footprint in metres, read from its
// assembly -- so the country (code/js/country/) can level a place for one, and have one built in its worker, without building
// any on the page. Run again after a monument is added or changes its size (all of them: some ten minutes of one processor;
// several runs, each of some names, may go on at once):
//   node code/tools/monumentsizes.mjs [name ...]
import fs from "node:fs"; import path from "node:path";
import { load, ROOT } from "../../test/nodeenv.mjs";
const OUT = path.join(ROOT, "assets/world/monuments.json"), A = await load("code/js/arch/architecture.js");
const names = process.argv.slice(2), found = {};
for (const k of names.length ? names : A.LANDMARKS) {
  try {
    const t0 = performance.now(), b = A.BUILDINGS[k], a = b.arch; if (!a) { console.error(k + ": built by code"); continue; }
    found[k] = { size: b.footprint.map(Math.round), ...(a.def !== k ? { def: a.def } : {}), ...(Object.keys(a.params ?? {}).length ? { params: a.params } : {}), ...(b.moat ? { water: true } : {}),
                 ...(a.finish !== (A.FINISHES[a.def] ?? null) ? { ownFinish: true } : {}), ...(performance.now() - t0 > 15000 ? { slow: true } : {}) };
  } catch (e) { console.error(k + ": " + e.message); }
}
// (read again only now: another run may have written since)
const had = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT, "utf8")).monuments ?? {} : {};
const all = Object.entries({ ...had, ...found }).filter(([k]) => A.LANDMARKS.includes(k)).sort(([a], [b]) => (a < b ? -1 : 1));
const doc = { name: "The monuments' sizes", kind: "table", _about: "each landmark's asset (its own name when left out) and footprint [along x, along z] in metres; water: it stands in or by its own; slow: long to assemble; written by code/tools/monumentsizes.mjs" };
fs.writeFileSync(OUT, JSON.stringify(doc, null, 1).slice(0, -2) + ',\n "monuments": {\n' + all.map(([k, v]) => `  ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(",\n") + "\n }\n}\n");
console.log(Object.keys(found).length, "read,", all.length, "in all");
