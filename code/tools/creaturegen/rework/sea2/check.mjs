// node check.mjs NAME...: builds each assets/creatures/sea/NAME.json as the game does (creatures.js buildCreature,
// bodyspec.js sculptOf) and prints its shape count and bounds -- a fast sanity check before rendering.
import { unfoldCreature } from "../../../../js/creatures/creaturefold.js";
import { readFileSync, readdirSync } from "node:fs";
const GAME = new URL("../../../../../", import.meta.url).pathname;
const { buildCreature } = await import(`${GAME}code/js/creatures/creatures.js`);
const { sculptOf, markSculpt } = await import(`${GAME}code/js/creatures/bodyspec.js`);
const bank = new Map();
for (const d of readdirSync(`${GAME}assets/creatures`)) for (const f of readdirSync(`${GAME}assets/creatures/${d}`)) {
  if (!f.endsWith(".json")) continue;
  bank.set(`creatures/${d}/${f.replace(/\.json$/, "")}`, unfoldCreature(JSON.parse(readFileSync(`${GAME}assets/creatures/${d}/${f}`, "utf8"))));
}
for (const n of process.argv.slice(2)) {
  try {
    const built = buildCreature(bank.get(`creatures/sea/${n}`), bank);
    const def = sculptOf(markSculpt(built)), B = def.sculpted;
    const all = [...(B?.prims ?? []), ...(B?.details ?? [])];
    console.log(n, "ok: prims", B?.prims?.length, "details", B?.details?.length, "eyes", B?.eyes?.length);
  } catch (e) { console.log(n, "FAILED", e.stack.split("\n").slice(0, 4).join(" | ")); }
}
