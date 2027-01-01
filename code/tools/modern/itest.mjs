import { load, assetBank } from "../../../test/nodeenv.mjs";
const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items");
const lib = bank.get("items/materials").materials;
const which = process.argv.slice(2);
for (const k of [...bank.keys()].filter((k) => k.startsWith("items/modern/") && (!which.length || which.some((w) => k.includes(w))))) {
  try { const b = buildItem(k, bank, lib, { seed: 3 }); const miss = [...new Set(b.groups.filter((g) => g.material.missing).map((g) => g.material.missing))];
    const nan = b.groups.some((g) => g.pos.some((v) => !isFinite(v)));
    console.log(k.padEnd(44), String(b.tris).padStart(6), "tris", b.bounds.lo.map((v) => v.toFixed(2)).join(","), "..", b.bounds.hi.map((v) => v.toFixed(2)).join(","), miss.length ? "MISSING " + miss : "", nan ? "NaN!" : "");
  } catch (e) { console.log(k, "ERROR", e.message.slice(0, 200)); }
}
