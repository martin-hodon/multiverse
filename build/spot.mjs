// WHERE THERE IS ROOM IN A HOUSE (2026-12-01): a dwelling's (or village asset's) solid parts and its placed items --
// each item built at its params, turned by its yaw, moved into the house's frame -- against a spot asked for: whatever
// has surface inside the footprint of half-side R at x, z (or "RX,RZ": a rectangle, x and z apart), between heights y + 3 cm and y + H (below that is the
// floor or table it stands on). Surfaces, not boxes: a house's walls are one mesh round the whole house, and their
// box holds every spot in it -- so each triangle is sampled every ~6 cm. Node cannot otherwise see the items (an `item`
// part assembles empty here: the game builds it), so this is the check before setting one down.
//
//     node build/spot.mjs dwellings/minka -2.6 0.53 1.0 0.25 [H]    # what a 0.25 m footprint at that spot meets
//     node build/spot.mjs village/traktir 0.6 0 0.25 1.1,0.2         # a bench's footprint, long along x
//     node build/spot.mjs dwellings/minka                            # every item's box
import { load, ROOT, assetBank } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";

const [name, ...args] = process.argv.slice(2), [X, Y, Z, , H = 1] = args.map(Number);
const [RX, RZ = RX] = (args[3] ?? "0").split(",").map(Number);
const { archAssembly } = await load("architecture.js"), { buildItem } = await load("items.js");
const bank = assetBank("items");
const lib = bank.get("items/materials").materials;
const doc = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/architecture", name + ".json"), "utf8"));
const [qx0, qx1, qz0, qz1, qy0, qy1] = [X - RX, X + RX, Z - RZ, Z + RZ, Y + .03, Y + H];
const tops = {};   // (each thing: [its box lo, hi], and whether it has surface in the spot)
function add(id, pos, idx, [x, y, z, yaw]) {
  const c = Math.cos(yaw), s = Math.sin(yaw), V = (i) => [x + pos[i * 3] * c + pos[i * 3 + 2] * s, y + pos[i * 3 + 1], z - pos[i * 3] * s + pos[i * 3 + 2] * c];
  const t = tops[id] ??= { lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9], hit: false };
  const n = pos.length / 3, vs = Array.from({ length: n }, (_, i) => V(i));
  for (const v of vs) for (let k = 0; k < 3; k++) { t.lo[k] = Math.min(t.lo[k], v[k]); t.hi[k] = Math.max(t.hi[k], v[k]); }
  if (t.hit || args.length < 4) return;
  const I = idx ?? Array.from({ length: n }, (_, i) => i);
  for (let f = 0; f + 2 < I.length && !t.hit; f += 3) {
    const a = vs[I[f]], b = vs[I[f + 1]], d = vs[I[f + 2]];
    if (Math.max(a[0], b[0], d[0]) < qx0 || Math.min(a[0], b[0], d[0]) > qx1 || Math.max(a[2], b[2], d[2]) < qz0 || Math.min(a[2], b[2], d[2]) > qz1
        || Math.max(a[1], b[1], d[1]) < qy0 || Math.min(a[1], b[1], d[1]) > qy1) continue;
    const m = Math.min(60, Math.ceil(Math.max(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), Math.hypot(a[0] - d[0], a[1] - d[1], a[2] - d[2])) / .06) || 1);
    for (let u = 0; u <= m && !t.hit; u++) for (let w = 0; w <= m - u; w++) {
      const p = [0, 1, 2].map((k) => a[k] + (b[k] - a[k]) * u / m + (d[k] - a[k]) * w / m);
      if (p[0] > qx0 && p[0] < qx1 && p[2] > qz0 && p[2] < qz1 && p[1] > qy0 && p[1] < qy1) { t.hit = true; break; }
    }
  }
}
for (const [id, p] of Object.entries(doc.parts ?? {})) {
  if (p.type !== "item" || !bank.has(p.item)) continue;
  let g; try { g = buildItem(p.item, bank, lib, { seed: p.seed ?? 1, params: p.params ?? {} }); } catch { continue; }
  for (const at of (Array.isArray(p.at?.[0]) ? p.at : [p.at ?? [0, 0, 0, 0]]))
    for (const q of g.groups ?? g) if (q.pos?.length) add(id, q.pos, q.idx, [at[0], at[1], at[2], at[3] ?? 0]);
}
for (const p of archAssembly(name, {}).parts ?? []) {   // (the building's own parts: walls, benches, hearths -- not its markers)
  if (p.role || !p.geometry?.position?.length) continue;
  for (const q of p.instances ?? [[0, 0, 0, 0]]) { const [yaw, x, y, z] = q.length === 4 ? q : [0, 0, 0, 0]; add(p.name, p.geometry.position, p.geometry.index, [x, y, z, yaw]); }
}
const f = (b) => b.map((v) => v.toFixed(2).padStart(6)).join(" ");
if (args.length < 4) { for (const [id, t] of Object.entries(tops)) console.log(id.padEnd(30), f(t.lo), "|", f(t.hi)); process.exit(0); }
const hit = Object.entries(tops).filter(([, t]) => t.hit).map(([id]) => id);
console.log(hit.length ? `meets: ${hit.join(", ")}` : "clear");
process.exit(hit.length ? 1 : 0);
