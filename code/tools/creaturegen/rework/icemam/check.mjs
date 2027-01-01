// check.mjs NAME [NAME...]: builds each species (buildCreature + sculptOf + bodymesh buildBody) in node, prints bones,
// triangle counts and the box -- a fast error check before rendering. (copied from rework/small for rework/mammalsB, 2026-12-19; to rework/icemam 2026-12-20)
import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { register } from "node:module";
register("../../hooks.mjs", import.meta.url);
import { readFileSync } from "fs";
const R = "/home/martin/store/apps/multiverse/";
globalThis.fetch = async (u) => ({ json: async () => JSON.parse(readFileSync(new URL(u))) });
const { buildCreature } = await import(R + "code/js/creatures/creatures.js");
await import(R + "code/js/creatures/dragons.js");
const { markSculpt, sculptOf } = await import(R + "code/js/creatures/bodyspec.js");
const { buildBody } = await import(R + "code/js/creatures/bodymesh.js");
const index = JSON.parse(readFileSync(R + "assets/index.json"));
const bank = new Map();
for (const c of index.categories) for (const p of c.paths) { try { bank.set(p, unfoldCreature(JSON.parse(readFileSync(R + "assets/" + p + ".json")))); } catch {} }   // (another agent's entry listed before its file is written: skipped)
for (const f of ["creatures/frames"]) {}
const full = process.argv.includes("--mesh");
for (const name of process.argv.slice(2).filter((a) => !a.startsWith("--"))) {
  try {
    const d = [...bank.values()].find((x) => x?.name === name);
    const def = buildCreature(d, bank);
    const s = sculptOf(markSculpt(def)).sculpted;
    let msg = `${name}: ${s.bones.length} bones`;
    if (full) {
      const t0 = Date.now(); const b = buildBody(s);
      const L = b.lods?.[0] || b.lod?.[0] || b;
      const P = L.pos || L.position || L.positions;
      let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
      if (P) for (let i = 0; i < P.length; i += 3) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], P[i + k]); mx[k] = Math.max(mx[k], P[i + k]); }
      msg += ` mesh ${Date.now() - t0} ms, box ${mn.map((x) => x.toFixed(3))} .. ${mx.map((x) => x.toFixed(3))}`;
    }
    console.log(msg);
  } catch (e) { console.log(name, "ERROR", e.stack.split("\n").slice(0, 4).join("\n")); }
}
