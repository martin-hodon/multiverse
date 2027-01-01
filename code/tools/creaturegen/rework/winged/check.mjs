// node --import ../../reg.mjs check.mjs bee [...]: builds each assets/creatures/others/<name>.json as the game does
// (creatures.js buildCreature, bodyspec.js sculptOf, bodymesh.js buildBody) and its flying variant -- errors before a render
import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { readFileSync } from "fs";
const R = "/home/martin/store/apps/multiverse/";
globalThis.fetch = async (u) => ({ json: async () => JSON.parse(readFileSync(new URL(u))) });
const { buildCreature, dressed } = await import(R + "code/js/creatures/creatures.js");
const { markSculpt, sculptOf } = await import(R + "code/js/creatures/bodyspec.js");
const { buildBody } = await import(R + "code/js/creatures/bodymesh.js");
for (const a of process.argv.slice(2)) {
  const d = unfoldCreature(JSON.parse(readFileSync(R + "assets/creatures/others/" + a + ".json")));
  const t0 = Date.now();
  try {
    const s = sculptOf(markSculpt(buildCreature(d, new Map()))).sculpted;
    const b = buildBody(s);
    const tris = (b.near ?? b).index ? (b.near ?? b).index.length / 3 : JSON.stringify(b.stats ?? Object.keys(b));
    let fly = "";
    if (d.variants?.flying) { const f = buildCreature({ ...d, params: { ...d.params, ...d.variants.flying.params } }, new Map()); fly = " fly-anims " + f.parts.filter((p) => p.anim && /wing/i.test(p.id)).length; }
    console.log(a, "ok", "prims", s.prims.length, "details", s.details?.length, "bones", s.bones.length, "tris", tris, Date.now() - t0, "ms" + fly);
  } catch (e) { console.log(a, "FAILED", e.stack.split("\n").slice(0, 4).join(" | ")); }
}
