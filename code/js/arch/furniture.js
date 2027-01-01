// A BUILDING'S FURNITURE, MERGED: every copy of every item it is furnished with (assemble.js `item` parts: its chairs,
// tables, beds, chests) in one set of triangles per material -- a room's oak, its linen, its iron -- in the building's
// frame like the stone round them. Three-free: architecture.js itemMeshes draws them, country/build_worker.js makes them.
//   mergeItems(asm) -> [{ material, pos, nor, uv, idx, src }]      (src: { item's path: its triangles }, for itemBudget)
import { itemOf } from "./assemble.js";

export function mergeItems(asm) {
  const by = new Map();
  for (const p of asm.parts) {
    if (p.kind !== "item") continue;
    const it = itemOf(p.item);
    for (const [a, X, Y, Z] of p.instances) for (const g of it.groups) {
      let o = by.get(g.material.key);
      if (!o) by.set(g.material.key, o = { material: g.material, copies: [], verts: 0, idx: 0 });
      o.copies.push([g, Math.cos(a), Math.sin(a), X, Y, Z]); o.verts += g.pos.length / 3; o.idx += g.idx.length;
      if (g.src) (o.src ??= {})[g.src] = (o.src[g.src] ?? 0) + g.idx.length / 3;
    }
  }
  return [...by.values()].map((o) => {
    const pos = new Float32Array(o.verts * 3), nor = new Float32Array(o.verts * 3), uv = new Float32Array(o.verts * 2);
    const idx = new (o.verts > 65535 ? Uint32Array : Uint16Array)(o.idx);
    let v = 0, t = 0;
    for (const [g, c, sn, X, Y, Z] of o.copies) {
      const n = g.pos.length / 3;
      for (let i = 0; i < n; i++) {
        const k = (v + i) * 3, x = g.pos[i * 3], y = g.pos[i * 3 + 1], z = g.pos[i * 3 + 2], nx = g.nor[i * 3], nz = g.nor[i * 3 + 2];
        pos[k] = x * c + z * sn + X; pos[k + 1] = y + Y; pos[k + 2] = -x * sn + z * c + Z;
        nor[k] = nx * c + nz * sn; nor[k + 1] = g.nor[i * 3 + 1]; nor[k + 2] = -nx * sn + nz * c;
      }
      uv.set(g.uv, v * 2);
      for (let k = 0; k < g.idx.length; k++) idx[t + k] = g.idx[k] + v;
      v += n; t += g.idx.length;
    }
    return { material: o.material, pos, nor, uv, idx, src: o.src };
  });
}
