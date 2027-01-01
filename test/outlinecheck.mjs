// THE OUTLINE CHECK (2026-12-27): a flat outline -- a floor's plan, a gable, a profile's end -- is cut into triangles
// (code/js/arch/build.js earClip); one that runs across itself, or whose well reaches out over its edge, has no inside there, and
// its face comes out with a hole or a piece too many. Every outline the buildings and the items cut: its area against that
// of its triangles.
//     node test/outlinecheck.mjs                 # every building, every item
//     node test/outlinecheck.mjs krak            # the buildings whose path holds that
//     SHARD=0/8 node test/outlinecheck.mjs       # every eighth building
import { load, archNames, argWords, assetBank } from "./nodeenv.mjs";
const { archAssembly } = await load("code/js/arch/architecture.js"), { clipping } = await load("code/js/arch/build.js"), { buildItem } = await load("code/js/items/items.js");
const NEAR = .02, SHARE = .005;   // (m2, and the share of the outline: less is a rounded corner)
const which = argWords(), [shard, shards] = (process.env.SHARD ?? "0/1").split("/").map(Number);

const UNSEEN = { albrechtsburg: 9000 };   // (the underside of its rock, spread wide on the ground: a hole that large is that one)
let owner = "", found = new Map();
const twice = (P) => P.reduce((s, [x, y], i) => { const [u, v] = P[(i + 1) % P.length]; return s + x * v - u * y; }, 0);
clipping.watch = (pts, loop, tris) => {
  const area = Math.abs(twice(loop.map((i) => pts[i]))) / 2, cut = tris.reduce((s, t) => s + Math.abs(twice(t.map((i) => pts[i]))) / 2, 0), off = cut - area;
  if (Math.abs(off) < NEAR + SHARE * area) return;
  if (off < -(UNSEEN[owner] ?? Infinity)) return;
  const key = `${owner}: ${off > 0 ? "across itself" : "a hole"}, ${Math.abs(off).toFixed(2)} of ${area.toFixed(2)} m2 at ${loop.slice(0, 3).map((i) => pts[i].map((v) => +v.toFixed(2)).join(",")).join(" ")} ..`;
  found.set(key, (found.get(key) ?? 0) + 1);
};
let n = 0;
for (const b of archNames({ which }).filter((_, i) => i % shards === shard)) { owner = b; n++; try { archAssembly(b, {}); } catch (e) { console.log(`${b}: NOT CHECKED, it does not assemble: ${e.message}`); } }
if (!which.length && !shard) {
  const bank = assetBank("items"), mats = bank.get("items/materials").materials;
  for (const [k, d] of bank) if (d?.kind === "item" && Array.isArray(d.parts)) { owner = k; n++; try { buildItem(d, bank, mats, { seed: 1 }); } catch { /* (floatcheck's) */ } }
}
for (const [k, c] of found) console.log(k + (c > 1 ? ` (${c} times)` : ""));
console.log(`${n} definitions, ${found.size} outlines cut wrong`);
process.exit(found.size ? 1 : 0);
