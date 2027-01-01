// node --import ../../reg.mjs check.mjs others/ladybird [...]: builds each species (creatures.js buildCreature, bodyspec.js
// sculptOf, bodymesh.js buildBody) and prints its triangles, bones and build time -- catches errors before a render
import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { readFileSync } from "fs";
const R = "/home/martin/store/apps/multiverse/";
globalThis.fetch = async (u) => ({ json: async () => JSON.parse(readFileSync(new URL(u))) });
const { buildCreature } = await import(R + "code/js/creatures/creatures.js");
const { markSculpt, sculptOf } = await import(R + "code/js/creatures/bodyspec.js");
const { buildBody } = await import(R + "code/js/creatures/bodymesh.js");
const index = JSON.parse(readFileSync(R + "assets/index.json"));
const bank = new Map();
for (const c of index.categories) for (const p of c.paths) if (p.startsWith("creatures/")) { try { bank.set(p, unfoldCreature(JSON.parse(readFileSync(R + "assets/" + p + ".json")))); } catch {} }
for (const a of process.argv.slice(2)) {
  const d = unfoldCreature(JSON.parse(readFileSync(R + "assets/creatures/" + a + ".json")));
  const t0 = Date.now();
  try {
    const s = sculptOf(markSculpt(buildCreature(d, bank))).sculpted;
    const b = buildBody(s);
    console.log(a, "ok", "prims", s.prims.length, "bones", s.bones.length, "lods", JSON.stringify(b.stats ?? b.shape?.stats ?? Object.keys(b)), Date.now() - t0, "ms");
  } catch (e) { console.log(a, "FAILED", e.stack.split("\n").slice(0, 4).join(" | ")); }
}
