import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { readFileSync } from "fs";
const R = "/home/martin/store/apps/multiverse/";
globalThis.fetch = async (u) => ({ json: async () => JSON.parse(readFileSync(new URL(u))) });
const { buildCreature } = await import(R + "code/js/creatures/creatures.js");
await import(R + "code/js/creatures/dragons.js");
const { markSculpt, sculptOf } = await import(R + "code/js/creatures/bodyspec.js");
const index = JSON.parse(readFileSync(R + "assets/index.json"));
const bank = new Map();
for (const c of index.categories) for (const p of c.paths) { try { bank.set(p, unfoldCreature(JSON.parse(readFileSync(R + "assets/" + p + ".json")))); } catch {} }   // (another agent's entry listed before its file is written: skipped)
const d = [...bank.values()].find((x) => x?.name === process.argv[2]);
const def = buildCreature(d, bank);
const s = sculptOf(markSculpt(def)).sculpted;
const f = (v) => v.map((x) => +x.toFixed(3));
s.bones.forEach((b, i) => console.log(b.padEnd(10), f(s.rest[i])));
