// FLOATING PARTS (2026-12-08): an item's parts must hold together -- a yard on its mast, a mast in the hull, a cabin
// on the deck. Each top-level part is built alone; two parts are joined when they touch (a vertex of one within TOL of
// the other's surface, or inside it); the parts not joined, through others, to the biggest are reported with how far
// they are from it. Ships first (the user saw floating structure on some), any item group by its key.
//     node code/tools/floatcheck.mjs [key-substring ...]          (default: items/ships/)
//     TOL=0.03 node code/tools/floatcheck.mjs items/modern/sea
import { load, assetBank } from "../../test/nodeenv.mjs";
const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items");
const lib = bank.get("items/materials").materials;
const which = process.argv.slice(2).length ? process.argv.slice(2) : ["items/ships/"];
const TOL = +(process.env.TOL || 0.03), VERBOSE = !!process.env.V;

function meshOf(built) {
  const P = [], T = [];
  for (const g of built.groups.values()) { const o = P.length / 3;
    for (const v of g.pos) P.push(v);
    for (let i = 0; i < g.idx.length; i += 3) T.push(g.idx[i] + o, g.idx[i + 1] + o, g.idx[i + 2] + o); }
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < P.length; i += 3) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], P[i + k]); hi[k] = Math.max(hi[k], P[i + k]); }
  return { P, T, lo, hi };
}
// the distance from point p to triangle abc
function ptTri(p, a, b, c) {
  const sub = (u, v) => [u[0] - v[0], u[1] - v[1], u[2] - v[2]], dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
  const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap);
  let q;
  if (d1 <= 0 && d2 <= 0) q = a;
  else { const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp);
    if (d3 >= 0 && d4 <= d3) q = b;
    else { const vc = d1 * d4 - d3 * d2;
      if (vc <= 0 && d1 >= 0 && d3 <= 0) { const v = d1 / (d1 - d3); q = [a[0] + ab[0] * v, a[1] + ab[1] * v, a[2] + ab[2] * v]; }
      else { const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp);
        if (d6 >= 0 && d5 <= d6) q = c;
        else { const vb = d5 * d2 - d1 * d6;
          if (vb <= 0 && d2 >= 0 && d6 <= 0) { const w = d2 / (d2 - d6); q = [a[0] + ac[0] * w, a[1] + ac[1] * w, a[2] + ac[2] * w]; }
          else { const va = d3 * d6 - d5 * d4;
            if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); q = [b[0] + (c[0] - b[0]) * w, b[1] + (c[1] - b[1]) * w, b[2] + (c[2] - b[2]) * w]; }
            else { const den = 1 / (va + vb + vc), v = vb * den, w = vc * den; q = [a[0] + ab[0] * v + ac[0] * w, a[1] + ab[1] * v + ac[1] * w, a[2] + ab[2] * v + ac[2] * w]; } } } } } }
  QQ = q;
  return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
}
let QQ = null; const LAST = {};
// does segment ab cross triangle (p, q, r)? (Moller-Trumbore)
function segTri(a, b, p, q, r) {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e1 = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], e2 = [r[0] - p[0], r[1] - p[1], r[2] - p[2]];
  const h = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2];
  if (Math.abs(det) < 1e-12) return false;
  const f = 1 / det, s = [a[0] - p[0], a[1] - p[1], a[2] - p[2]], u = f * (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]);
  if (u < 0 || u > 1) return false;
  const qq = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], v = f * (d[0] * qq[0] + d[1] * qq[1] + d[2] * qq[2]);
  if (v < 0 || u + v > 1) return false;
  const t = f * (e2[0] * qq[0] + e2[1] * qq[1] + e2[2] * qq[2]);
  return t >= 0 && t <= 1;
}
// a grid of a mesh's triangles, for the near ones
function gridOf(m, cell) {
  const G = new Map(), key = (x, y, z) => x + "," + y + "," + z;
  for (let t = 0; t < m.T.length; t += 3) {
    const lo = [0, 1, 2].map((k) => Math.min(m.P[m.T[t] * 3 + k], m.P[m.T[t + 1] * 3 + k], m.P[m.T[t + 2] * 3 + k]));
    const hi = [0, 1, 2].map((k) => Math.max(m.P[m.T[t] * 3 + k], m.P[m.T[t + 1] * 3 + k], m.P[m.T[t + 2] * 3 + k]));
    const a = lo.map((v) => Math.floor(v / cell)), b = hi.map((v) => Math.floor(v / cell));
    if ((b[0] - a[0] + 1) * (b[1] - a[1] + 1) * (b[2] - a[2] + 1) > 4000) continue;   // (a huge triangle: left to the AABB test)
    for (let x = a[0]; x <= b[0]; x++) for (let y = a[1]; y <= b[1]; y++) for (let z = a[2]; z <= b[2]; z++) { const k = key(x, y, z); if (!G.has(k)) G.set(k, []); G.get(k).push(t); }
  }
  return { G, cell, key };
}
const V = (m, i) => [m.P[i * 3], m.P[i * 3 + 1], m.P[i * 3 + 2]];
// how near A comes to B (0 when touching within TOL, or a vertex of A inside B by ray parity)
function gap(A, B, gB) {
  if (A.lo.some((v, k) => v > B.hi[k] + TOL * 50) || A.hi.some((v, k) => v < B.lo[k] - TOL * 50)) return Infinity;
  let best = Infinity;
  const n = A.P.length / 3, step = Math.max(1, Math.floor(n / 4000));
  for (let i = 0; i < n; i += step) {
    const p = V(A, i);
    if (p.some((v, k) => v < B.lo[k] - TOL * 50 || v > B.hi[k] + TOL * 50)) continue;
    const c = p.map((v) => Math.floor(v / gB.cell));
    for (let x = c[0] - 1; x <= c[0] + 1; x++) for (let y = c[1] - 1; y <= c[1] + 1; y++) for (let z = c[2] - 1; z <= c[2] + 1; z++)
      for (const t of gB.G.get(gB.key(x, y, z)) ?? []) { const d = ptTri(p, V(B, B.T[t]), V(B, B.T[t + 1]), V(B, B.T[t + 2])); if (d < best) { best = d; LAST.at = p; LAST.to = QQ.slice(); if (best <= TOL) return 0; } }
  }
  // an edge of A through a triangle of B (a mast's long faces have vertices only at its ends: a sail's cloth crosses
  // them between) -- the edge walked in steps of half a cell, the triangles near each step tried
  for (let t = 0; t < A.T.length; t += 3) for (const [i0, i1] of [[A.T[t], A.T[t + 1]], [A.T[t + 1], A.T[t + 2]], [A.T[t + 2], A.T[t]]]) {
    const a = V(A, i0), b = V(A, i1), d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], len = Math.hypot(...d);
    if (len < gB.cell) continue;
    const seen = new Set();
    for (let s = 0; s <= len; s += gB.cell / 2) {
      const p = [a[0] + d[0] * s / len, a[1] + d[1] * s / len, a[2] + d[2] * s / len];
      if (p.some((v, k) => v < B.lo[k] - gB.cell || v > B.hi[k] + gB.cell)) continue;
      const c = p.map((v) => Math.floor(v / gB.cell));
      for (const tb of gB.G.get(gB.key(c[0], c[1], c[2])) ?? []) {
        if (seen.has(tb)) continue; seen.add(tb);
        if (segTri(a, b, V(B, B.T[tb]), V(B, B.T[tb + 1]), V(B, B.T[tb + 2]))) return 0;
      }
    }
  }
  // a vertex of A inside B: a ray up from it crosses B's surface an odd number of times
  for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 200))) {
    const p = V(A, i); if (p.some((v, k) => v < B.lo[k] || v > B.hi[k])) continue;
    let hits = 0;
    for (let t = 0; t < B.T.length; t += 3) { const a = V(B, B.T[t]), b = V(B, B.T[t + 1]), c = V(B, B.T[t + 2]);
      // (the ray x = p.x, z = p.z, y > p.y against the triangle's projection on x-z)
      const s = (u, v) => (v[0] - u[0]) * (p[2] - u[2]) - (v[2] - u[2]) * (p[0] - u[0]), s1 = s(a, b), s2 = s(b, c), s3 = s(c, a);
      if (!((s1 >= 0 && s2 >= 0 && s3 >= 0) || (s1 <= 0 && s2 <= 0 && s3 <= 0))) continue;
      const nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
      if (Math.abs(ny) < 1e-12) continue;
      const y = a[1] - (nx * (p[0] - a[0]) + nz * (p[2] - a[2])) / ny; if (y > p[1]) hits++; }
    if (hits % 2 === 1) return 0;
  }
  return best;
}

let total = 0, bad = 0;
for (const key of [...bank.keys()].filter((k) => k.startsWith("items/") && which.some((w) => k.includes(w))).sort()) {
  const def = bank.get(key); if (!def?.parts?.length || def.kind === "materials") continue;
  total++;
  const parts = [];
  for (const p of def.parts) {
    try { const b = buildItem({ ...def, parts: [p] }, bank, lib, { seed: 3 }); const m = meshOf(b); if (m.T.length) parts.push({ id: p.id ?? p.use ?? p.type, m }); }
    catch (e) { /* (a part that needs another to build: skipped) */ }
  }
  if (parts.length < 2) continue;
  const size = Math.max(...[0, 1, 2].map((k) => Math.max(...parts.map((q) => q.m.hi[k])) - Math.min(...parts.map((q) => q.m.lo[k]))));
  const cell = Math.max(TOL * 4, size / 60), grids = parts.map((q) => gridOf(q.m, cell));
  const par = parts.map((_, i) => i), f = (x) => par[x] === x ? x : (par[x] = f(par[x]));
  const D = parts.map(() => parts.map(() => Infinity)), VEC = {};
  for (let i = 0; i < parts.length; i++) for (let j = i + 1; j < parts.length; j++) {
    const g1 = gap(parts[i].m, parts[j].m, grids[j]), v1 = LAST.at && [LAST.to[0] - LAST.at[0], LAST.to[1] - LAST.at[1], LAST.to[2] - LAST.at[2], ...LAST.at]; LAST.at = null;
    const g2 = gap(parts[j].m, parts[i].m, grids[i]), v2 = LAST.at && [LAST.at[0] - LAST.to[0], LAST.at[1] - LAST.to[1], LAST.at[2] - LAST.to[2], ...LAST.to]; LAST.at = null;
    const g = Math.min(g1, g2); VEC[i + "," + j] = g1 <= g2 ? v1 : v2; VEC[j + "," + i] = VEC[i + "," + j] && [-VEC[i + "," + j][0], -VEC[i + "," + j][1], -VEC[i + "," + j][2], ...VEC[i + "," + j].slice(3)];
    D[i][j] = D[j][i] = g; if (g <= TOL) par[f(i)] = f(j); }
  // (the main body: the hull, where there is one -- else the part of the most triangles)
  const hullI = def.parts.findIndex((p) => p.type === "hull"), hid = hullI >= 0 ? (def.parts[hullI].id ?? "hull") : null;
  const hi_ = parts.findIndex((q) => q.id === hid);
  const big = hi_ >= 0 ? hi_ : parts.reduce((b, q, i) => q.m.T.length > parts[b].m.T.length ? i : b, 0), main = f(big);
  // THE GROUND holds what stands on it (a log beside a woodpile, a bench before the stocks): off a ship, every part
  // down at the item's floor joins the main body
  if (hullI < 0) { const floor = Math.min(...parts.map((q) => q.m.lo[1]));
    parts.forEach((q, i) => { if (q.m.lo[1] <= Math.max(floor, 0) + TOL) par[f(i)] = f(main); }); }   // (the item's floor, or y = 0 where a stone is set into the ground below it)
  const loose = parts.map((q, i) => i).filter((i) => f(i) !== f(main));
  if (!loose.length) { if (VERBOSE) console.log("ok   ", key); continue; }
  bad++;
  const groups = new Map(); for (const i of loose) { const r = f(i); if (!groups.has(r)) groups.set(r, []); groups.get(r).push(i); }
  console.log("FLOAT", key);
  for (const g of groups.values()) {
    let near = Infinity, nv = null, nto = null;
    for (const i of g) parts.forEach((_, j) => { if (f(j) === f(main) && D[i][j] < near) { near = D[i][j]; nv = VEC[i + "," + j]; nto = parts[j].id; } });
    console.log("      ", g.map((i) => parts[i].id).join(", "), "-- nearest to the main", isFinite(near) ? near.toFixed(3) + " m" : "far",
      nv ? `(to ${nto}: move by ${nv.slice(0, 3).map((v) => v.toFixed(2)).join(",")} at ${nv.slice(3).map((v) => v.toFixed(2)).join(",")})` : "");
  }
}
console.log(total, "items,", bad, "with parts apart");
