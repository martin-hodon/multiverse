// THE ITEM COST REPORT (2026-12-01): every item built once (seed 1, its default params) -- its triangles, its size,
// its triangles per metre of its largest side (the densest first: faces and hair are close-up work, and dense by
// right) -- and then the heaviest uses: an item times the copies a village asset or a dwelling places of it (a
// cabbage field's 224 heads). Read by eye; never a failure. Items that need a wearer to build (neck jewellery) are
// listed as not built.
//
//     node test/itemcost.mjs        # the 25 densest items and the 14 heaviest uses
import { load, assetKeys, readAsset, assetBank } from "./nodeenv.mjs";
const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items");
const lib = bank.get("items/materials").materials, out = [];
for (const [k, d] of bank) { if (d.kind !== "item") continue;
  try { const b = buildItem(k, bank, lib, { seed: 1 }), g = b.groups ?? b; let t = 0, lo = [1e9,1e9,1e9], hi = [-1e9,-1e9,-1e9];
    for (const q of g) { t += (q.idx ?? []).length / 3; const P = q.pos; if (P) for (let i = 0; i < P.length; i += 3) for (let j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], P[i+j]); hi[j] = Math.max(hi[j], P[i+j]); } }
    const size = Math.max(...hi.map((v, j) => v - lo[j])); out.push([k, t, size, t / Math.max(size, .05)]);
  } catch (e) { out.push([k, -1, 0, 0]); } }
out.sort((a, b) => b[3] - a[3]);
for (const [k, t, s, d] of out.slice(0, 25)) console.log(k.padEnd(42), String(t).padStart(7), "tris", s.toFixed(2).padStart(6), "m", Math.round(d).toString().padStart(7), "/m");
console.log("not built:", out.filter((o) => o[1] < 0).map((o) => o[0]).join(" "));
const T = new Map(out.map((o) => [o[0], o[1]])), uses = [];
for (const key of [...assetKeys("architecture/village"), ...assetKeys("architecture/dwellings")]) {
  const d = readAsset(key) ?? {}; const per = {};
  for (const p of Object.values(d.parts ?? {})) if (p.type === "item" && T.has(p.item)) per[p.item] = (per[p.item] ?? 0) + (p.at?.length ?? 1);
  for (const [it, n] of Object.entries(per)) uses.push([key.slice(13), it, n, n * T.get(it)]);
}
uses.sort((a, b) => b[3] - a[3]); console.log("--- heaviest item uses");
for (const u of uses.slice(0, 14)) console.log(u[0].padEnd(30), u[1].padEnd(36), String(u[2]).padStart(4), "x", String(T.get(u[1])).padStart(6), "=", u[3]);
