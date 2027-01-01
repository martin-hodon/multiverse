// check.mjs NAME... : each species built as the game does (creatures.js buildCreature, bodyspec.js sculptOf) -- its shape
// count, bounding box of the sculpt's primitives, and any error; run with node --import ../../reg.mjs from this folder
import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { readFileSync } from "fs";
await import("../../canvas_shim.mjs");
const R = "/home/martin/store/apps/multiverse/";
globalThis.fetch = async (u) => ({ json: async () => JSON.parse(readFileSync(new URL(u))) });
const { buildCreature } = await import(R + "code/js/creatures/creatures.js");
const { markSculpt, sculptOf } = await import(R + "code/js/creatures/bodyspec.js");
const index = JSON.parse(readFileSync(R + "assets/index.json"));
const bank = new Map();
for (const c of index.categories) for (const p of c.paths) { try { bank.set(p, unfoldCreature(JSON.parse(readFileSync(R + "assets/" + p + ".json")))); } catch (e) {} }
for (const n of process.argv.slice(2)) {
  try {
    const d = unfoldCreature(JSON.parse(readFileSync(R + "assets/creatures/birds/" + n + ".json")));
    const def = buildCreature(d, bank); const s = def.sculpted ? def : sculptOf(markSculpt(def));
    const P = s.sculpted.prims; let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const p of P) { const c = p.c ?? p.a ?? p.pts?.[0]; if (!c) continue; for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], c[k]); hi[k] = Math.max(hi[k], c[k]); } }
    console.log(n.padEnd(12), "prims", P.length, "details", s.sculpted.details.length, "box", lo.map((v) => v.toFixed(3)).join(","), "..", hi.map((v) => v.toFixed(3)).join(","), "coats", (d.coats || []).length);
  } catch (e) { console.log(n, "ERROR", e.stack.split("\n").slice(0, 3).join(" | ")); }
}
