// ONE TILE OF THE COUNTRY, as arrays (docs/country.md): its ground, its water, its stretches of road and what grows on it.
// Every tile has the same number of cells, whatever its size: the far ones are coarse because they are big. Three-free:
// worker.js runs it, country.js makes the meshes.
//   buildTile(L, { x, z, S, near }, look) -> { ground, water, roads, crops, trees }     (x, z: its least corner; S: its side; near: the
//                                                                                finest tiles, which carry the crops; step: how many times the
//                                                                                finest's side: up to 4 it has trees, ever fewer and bigger)
//   ground { pos, nor, col, idx }, water { pos, idx, river, fall, flow, wdepth, open, depth, surf } | null,
//   crops: fields.js cropRows, roads { pos, uv, w, idx } | null, trees Float32Array [x, y, z, 0..1 (which kind), scale, rank (0..1: the last to go with the distance), ...]
import { gradeRGB } from "../land/terrain_data.js";
import { clamp, lerp, smoothstep, TAU } from "../base/num.js";
import { gardenTrees } from "./towns.js";
import { fieldAt, cropAt, cropRows } from "./fields.js";
import { drape } from "./drape.js";

export const CELLS = 48;
const lin = (h) => [16, 8, 0].map((s) => { const c = ((h >> s) & 255) / 255; return c < .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
const ROCK = lin(0x8b8375), SCREE = lin(0xa39a87), SNOW = lin(0xe9edf2), SHORE = lin(0xb9a67c);
const TREE_STEP = 9.5, WILD_TREES = .035;     // m between the trees of a wood; the share of the open land's spots that have one

const mixTo = (out, c, k) => { for (let i = 0; i < 3; i++) out[i] += (c[i] - out[i]) * k; };
export function buildTile(L, { x: x0, z: z0, S, near = false, step = 1 }, look) {
  const n = CELLS, d = S / n, m = n + 3, H = new Float32Array(m * m);
  const towns = L.placesIn(x0 - 220, z0 - 220, x0 + S + 220, z0 + S + 220).filter((p) => p.kind === "town" || p.kind === "hamlet");
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) {
    const x = x0 + (i - 1) * d, z = z0 + (j - 1) * d; let h = L.groundH(x, z);
    if (d > 4) { const w = L.waterNear(x, z); if (w && w.sd < d * 1.45) h = Math.min(h, w.level - (w.sd < 0 ? .8 : .12)); }   // (a coarse cell that touches the water: none of its corners over it)
    if (near && L.outside(x, z) < 8) { const r = L.roadAt(x, z); if (r && r.d > 0 && r.d < d) h = r.y; }   // (at the home's border a road's side is steeper than a cell can follow: its corners as high as the road)
    H[j * m + i] = h;
  }
  const at = (i, j) => H[(j + 1) * m + i + 1];
  // ---- the ground: a grid less the cells that are the home's, and a skirt hung from its border over the cracks to coarser tiles
  const N = (n + 1) * (n + 1), border = 4 * n, pos = new Float32Array((N + border) * 3), nor = new Float32Array((N + border) * 3), col = new Float32Array((N + border) * 3), c = [0, 0, 0];
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) {
    const k = (j * (n + 1) + i) * 3, x = x0 + i * d, z = z0 + j * d, h = at(i, j), dx = (at(i + 1, j) - at(i - 1, j)) / (2 * d), dz = (at(i, j + 1) - at(i, j - 1)) / (2 * d), l = Math.hypot(dx, 1, dz);
    pos[k] = x; pos[k + 1] = h; pos[k + 2] = z; nor[k] = -dx / l; nor[k + 1] = 1 / l; nor[k + 2] = -dz / l;
    colour(c, x, z, h, 1 / l); col[k] = c[0]; col[k + 1] = c[1]; col[k + 2] = c[2];
  }
  function colour(out, x, z, h, ny) {
    gradeRGB(h > 12 ? 12 + (h - 12) * .15 : h, look.grade, out);
    const away = smoothstep(0, 60, L.outside(x, z));
    if (!look.sand) { const k = L.wooded(x, z, h) * away; if (k > 0) for (let q = 0; q < 3; q++) out[q] *= 1 - k * [.52, .4, .5][q]; }
    for (const p of towns) { const f = fieldAt(p, x, z); if (f) mixTo(out, f.crop.c, (f.edge < 1.6 && d < 6 ? .15 : .9) * away * (ny > .96 ? 1 : 0)); }
    const rock = Math.max(smoothstep(.86, .7, ny), smoothstep(95, 150, h)); if (rock > 0) mixTo(out, ny < .8 ? ROCK : SCREE, rock * away);
    const snow = look.sand ? 0 : smoothstep(185, 225, h) * smoothstep(.55, .75, ny); if (snow > 0) mixTo(out, SNOW, snow);
    const w = L.waterNear(x, z); if (w && w.sd < (w.kind === "sea" ? 14 : 3)) mixTo(out, SHORE, (w.sd < 0 ? .8 : .8 * (1 - w.sd / (w.kind === "sea" ? 14 : 3))) * away);
  }
  const idx = [], v = (i, j) => j * (n + 1) + i;
  const slash = (i, j) => Math.abs(at(i, j) - at(i + 1, j + 1)) < Math.abs(at(i + 1, j) - at(i, j + 1));
  const mine = (i, j) => { const x = x0 + (i + .5) * d, z = z0 + (j + .5) * d; return !L.home(x, z); };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) if (mine(i, j)) {   // (split along the diagonal that lies closer to the land)
    const a = v(i, j), b = v(i + 1, j), e = v(i, j + 1), f = v(i + 1, j + 1);
    if (slash(i, j)) idx.push(a, e, f, a, f, b); else idx.push(a, e, b, b, e, f);
  }
  const point = (i, j) => [x0 + i * d, at(i, j), z0 + j * d];
  const lay = drape({ n, d, x0, z0, corners: (i, j) => { if (!mine(i, j)) return null; const a = point(i, j), b = point(i + 1, j), e = point(i, j + 1), f = point(i + 1, j + 1); return slash(i, j) ? [[a, e, f], [a, f, b]] : [[a, e, b], [b, e, f]]; } });
  const drop = .6 + d * .35, ring = [];
  for (let i = 0; i < n; i++) ring.push([i, 0]); for (let j = 0; j < n; j++) ring.push([n, j]); for (let i = n; i > 0; i--) ring.push([i, n]); for (let j = n; j > 0; j--) ring.push([0, j]);
  ring.forEach(([i, j], q) => { const t = v(i, j) * 3, k = (N + q) * 3; for (let e = 0; e < 3; e++) { pos[k + e] = pos[t + e] - (e === 1 ? drop : 0); nor[k + e] = nor[t + e]; col[k + e] = col[t + e]; } });
  ring.forEach(([i, j], q) => { const r = (q + 1) % border, [a, b] = ring[r]; if (!mine(Math.min(i, a, n - 1), Math.min(j, b, n - 1))) return; const t0 = v(i, j), t1 = v(a, b); idx.push(t0, t1, N + q, t1, N + r, N + q); });
  const ground = { pos, nor, col, idx: new Uint16Array(idx) };
  if (!idx.length) return null;
  return { ground, water: water(L, x0, z0, S), roads: roads(L, { x0, z0, S, d }, lay), crops: near ? cropRows(L, { x: x0, z: z0, S }, towns) : null, trees: step <= 4 ? trees(L, x0, z0, S, step, look) : null };
}

// ---- THE WATER: a sheet of it, corner by corner and square by square, and what the water's shader is told of each corner
function sheet(L) {
  const W = { pos: [], idx: [], river: [], open: [], depth: [], wdepth: [], surf: [] };
  const put = (x, y, z, river, open) => { const dep = y - L.groundH(x, z); W.pos.push(x, y, z); W.river.push(river); W.open.push(open); W.depth.push(dep); W.wdepth.push(dep); W.surf.push(1); return W.pos.length / 3 - 1; };
  const quad = (a, b, c, e) => W.idx.push(a, c, b, b, c, e);
  const done = () => { const nv = W.pos.length / 3; return !W.idx.length ? null : { ...Object.fromEntries(["pos", "river", "open", "depth", "wdepth", "surf"].map((k) => [k, new Float32Array(W[k])])), fall: new Float32Array(nv), flow: new Float32Array(nv * 2), idx: new Uint16Array(W.idx) }; };
  return { W, put, quad, done };
}
// THE RIVER is a ribbon along its course, in stretches of its own (number k: STRETCH metres of x) -- no tile's, so that the size
// of the tiles it passes through is no matter to it
export const STRETCH = 160;
const UNDER = 4;   // m: how far it goes on under its banks (a far tile's bank is a coarse one)
export function riverStretch(L, k) {
  const x0 = k < 0 ? k * STRETCH : Math.max(k * STRETCH, L.R), x1 = k < 0 ? Math.min((k + 1) * STRETCH, -L.R) : (k + 1) * STRETCH; if (x1 <= x0 || !L.course(x0)) return null;
  const { put, quad, done } = sheet(L), m = Math.ceil((x1 - x0) / 6), row = [];
  for (let i = 0; i <= m; i++) {
    const x = lerp(x0, x1, i / m), e = x < 0 ? -2 : 2, c = L.course(x), sl = (L.course(x + e).z - c.z) / e, l = Math.hypot(1, sl), hw = c.hw + .8 + UNDER * smoothstep(10, 60, L.outside(x, c.z));
    const end = i === 0 || i === m;   // (its ends cut along z, where the next one begins)
    row.push([-1, -.6, 0, .6, 1].map((q) => (end ? put(x, c.level, c.z + hw * q * l, 1, 0) : put(clamp(x - sl / l * hw * q, x0, x1), c.level, c.z + hw * q / l, 1, 0))));
  }
  for (let i = 0; i < m; i++) for (let q = 0; q < 4; q++) quad(row[i][q], row[i + 1][q], row[i][q + 1], row[i + 1][q + 1]);
  return done();
}
// a tile's own: its lakes as discs, and the sea as the cells it reaches
function water(L, x0, z0, S) {
  const { W, put, quad, done } = sheet(L);
  for (const p of L.placesIn(x0, z0, x0 + S, z0 + S)) {
    if (p.kind !== "lake" || p.x < x0 || p.x >= x0 + S || p.z < z0 || p.z >= z0 + S) continue;
    const mid = put(p.x, p.level, p.z, 0, 0), A = 40, rings = [.4, .8, 1.04];
    const vs = rings.map((f) => Array.from({ length: A }, (_, q) => { const a = q / A * TAU, r = p.hx * (.82 + .13 * Math.sin(2 * a + p.wig[0]) + .05 * Math.sin(5 * a + p.wig[1])) * f; return put(p.x + Math.cos(a) * r, p.level, p.z + Math.sin(a) * r, 0, 0); }));
    for (let q = 0; q < A; q++) { const e = (q + 1) % A; W.idx.push(mid, vs[0][e], vs[0][q]); for (let r = 0; r + 1 < rings.length; r++) W.idx.push(vs[r][q], vs[r][e], vs[r + 1][q], vs[r][e], vs[r + 1][e], vs[r + 1][q]); }
  }
  const C = L.cfg.coast;
  if (C) {
    const n = CELLS / 2, e = S / n, id = new Map(), sea = (i, j) => { const w = L.waterNear(x0 + i * e, z0 + j * e); return w?.kind === "sea" && w.sd < e * 1.5; };
    const vert = (i, j) => { const k = j * (n + 1) + i; if (!id.has(k)) id.set(k, put(x0 + i * e, C.level, z0 + j * e, 0, 1)); return id.get(k); };
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) if (!L.home(x0 + (i + .5) * e, z0 + (j + .5) * e) && (sea(i, j) || sea(i + 1, j) || sea(i, j + 1) || sea(i + 1, j + 1))) quad(vert(i, j), vert(i + 1, j), vert(i, j + 1), vert(i + 1, j + 1));
  }
  return done();
}

// ---- THE ROADS: a ribbon along each one's middle, laid on the tile's ground (drape.js)
const LIFT = .02, ALONG = 2.7;   // (m over the ground; m between its samples on the finest tiles)
function roads(L, { x0, z0, S, d }, lay) {
  const pos = [], uv = [], w = [], idx = [];
  let lift = LIFT;
  const put = (P) => { const base = pos.length / 3; for (const [x, y, z, u, v] of P) { pos.push(x, y, z); uv.push(u, v); w.push(put.w); } for (let k = 1; k + 1 < P.length; k++) idx.push(base, base + k, base + k + 1); };
  for (const r of L.roadsIn(x0 - 10, z0 - 10, x0 + S + 10, z0 + S + 10)) {
    let run = 0; put.w = r.w; lift = lift > LIFT + .012 ? LIFT : lift + .004;   // (two that cross: one over the other)
    const dir = (k) => { const a = r.pts[Math.max(0, k - 1)], b = r.pts[Math.min(r.pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
    for (let k = 0; k + 1 < r.pts.length; k++) {
      const a = r.pts[k], b = r.pts[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), from = run; run += l;
      if (l < .01 || Math.max(a[0], b[0]) < x0 - 4 || Math.min(a[0], b[0]) > x0 + S + 4 || Math.max(a[1], b[1]) < z0 - 4 || Math.min(a[1], b[1]) > z0 + S + 4) continue;
      const m = Math.max(1, Math.round(l / Math.max(ALONG, d))), da = dir(k), db = dir(k + 1);
      const at = (q, s) => { const t = q / m, ux = lerp(da[0], db[0], t), uz = lerp(da[1], db[1], t), o = s * r.w / 2; return [lerp(a[0], b[0], t) - uz * o, lerp(a[1], b[1], t) + ux * o, s, from + l * t]; };
      for (let q = 0; q < m; q++) { const A = at(q, -1), B = at(q, 1), C = at(q + 1, 1), E = at(q + 1, -1); lay([A, B, C], lift, put); lay([A, C, E], lift, put); }
    }
  }
  const nv = pos.length / 3;
  return idx.length ? { pos: new Float32Array(pos), uv: new Float32Array(uv), w: new Float32Array(w), idx: nv > 65535 ? new Uint32Array(idx) : new Uint16Array(idx) } : null;
}

// ---- WHAT GROWS: a wood's trees on a jittered grid, thinning at its edge, and single ones over the open land. The grid is the
// world's, not the tile's, and each of its squares has one tree or none, always the same one: a bigger tile has only the
// first of them by their `rank`, and woods.js shows them by their distance, so no tile brings trees another did not have.
export const SHARES = { 1: 1, 2: .5, 4: .2 };   // (a tile so many times the finest's side: the share of the trees it has)
const draw = (i, j, k) => { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(k, 2246822519); h = Math.imul(h ^ (h >>> 13), 1274126177); h = Math.imul(h ^ (h >>> 15), 2246822507); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function trees(L, x0, z0, S, step, look) {
  const G = TREE_STEP, seed = L.cfg.seed, much = look.trees ?? 1, open = WILD_TREES * much, out = [], inside = (x, z) => x >= x0 && x < x0 + S && z >= z0 && z < z0 + S;
  for (let j = Math.floor(z0 / G) - 1; j <= Math.ceil((z0 + S) / G); j++) for (let i = Math.floor(x0 / G) - 1; i <= Math.ceil((x0 + S) / G); i++) {
    const rank = draw(i, j, seed); if (rank >= SHARES[step]) continue;
    const x = (i + .1 + .8 * draw(i, j, seed + 1)) * G, z = (j + .1 + .8 * draw(i, j, seed + 2)) * G, u = draw(i, j, seed + 3);
    if (!inside(x, z) || L.outside(x, z) < 3) continue;
    const k = L.wooded(x, z);
    if (u > Math.max(k * .8 * much, open)) continue;
    if (k < .02) {   // (a single tree: off the places, the roads, the ploughland, the water)
      const h = L.groundH(x, z); if (h > 100 || L.waterSD(x, z) < 5) continue;
      const q = L.roadAt(x, z); if (q && q.d < 3) continue;
      if (L.placesIn(x - 12, z - 12, x + 12, z + 12).length) continue;
      if (cropAt(L, x, z)) continue;
    }
    out.push(x, L.groundH(x, z) - .1, z, draw(i, j, seed + 4), .8 + .5 * draw(i, j, seed + 5), rank);
  }
  for (const p of L.placesIn(x0, z0, x0 + S, z0 + S)) if (p.kind === "town" || p.kind === "hamlet") for (const [x, z] of gardenTrees(p)) {
    const u = Math.abs(Math.sin(x * 12.9898 + z * 78.233)); if (inside(x, z) && u < much + .3) out.push(x, p.y - .1, z, u, .6 + .3 * u, 0);
  }
  return new Float32Array(out);
}
