// check.mjs PATH... : builds each asset (creatures.js buildCreature + bodyspec.js sculptOf) and prints the shape count,
// the box and the bones' rest positions (where a rig's joints really are), to catch errors before rendering.
import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { readFileSync, readdirSync } from "node:fs";
const GAME = new URL("../../../../../", import.meta.url).pathname;
const { buildCreature } = await import(`${GAME}code/js/creatures/creatures.js`);
const { sculptOf, markSculpt } = await import(`${GAME}code/js/creatures/bodyspec.js`);
const bank = new Map();
for (const d of readdirSync(`${GAME}assets/creatures`)) for (const f of readdirSync(`${GAME}assets/creatures/${d}`))
  if (f.endsWith(".json")) bank.set(`creatures/${d}/${f.replace(/\.json$/, "")}`, unfoldCreature(JSON.parse(readFileSync(`${GAME}assets/creatures/${d}/${f}`, "utf8"))));
const bones = process.argv.includes("--bones");
for (const path of process.argv.slice(2).filter((a) => !a.startsWith("--"))) {
  try {
    const built = buildCreature(bank.get(path), bank);
    const def = sculptOf(markSculpt(built)), B = def.sculpted;
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const s of B.prims) for (const p of [s.c, s.a, s.b, ...(s.pts ?? [])]) if (p && typeof p[0] === "number") p.slice(0, 3).forEach((v, i) => { lo[i] = Math.min(lo[i], v); hi[i] = Math.max(hi[i], v); });
    console.log(path, "prims", B.prims.length, "details", B.details?.length, "box", lo.map((v) => v.toFixed(3)).join(","), "..", hi.map((v) => v.toFixed(3)).join(","));
    if (bones) for (const p of built.parts ?? []) if (p.id) console.log("  ", p.id, JSON.stringify((p.pos ?? p.at ?? p.from ?? []).map?.((v) => +v.toFixed(3))), p.parent ?? "");
  } catch (e) { console.log(path, "ERROR", e.stack.split("\n").slice(0, 4).join(" | ")); }
}
