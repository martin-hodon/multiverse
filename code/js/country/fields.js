// THE PLOUGHLAND ROUND A TOWN (docs/country.md): which field lies where, what grows on it, and its rows as they stand near the
// traveller -- upright ribbons of plants painted by cropmat.js, both ways across the field, and the CANOPY over them, a sheet a little
// under their tops, so that a field is closed from every side and from above. A field that runs up against the town, a road or the water ends
// along it in a clean edge.
// Pure: the same fields for everyone; tiles.js colours the ground by them and carries the rows in its nearest tiles.
//   fieldAt(town, x, z) -> { crop, edge (m from its side) } | null       crop: { c (its colour, linear), h (its height, m), leafy }
//   cropAt(L, x, z) -> its crop | null, of whatever town is by
//   cropRows(L, tile, towns) -> { pos, uv, plant, col, idx } | null      uv: m along the row, 0 at the ground .. 1 at the top (CANOPY: the sheet);
//                                                                        plant: its height, 1 where it is leafy, over .5 where it can stand
import { rng } from "../base/rng.js";

const FIELDS = { from: 14, to: 210, w: 62, d: 38, reach: 215 };          // m: from the town's edge out; a field's sides; reach: no field farther from its edge
const ROWS = { gap: [1, 2], step: 3.1, margin: 1, steep: .3, road: 1.2 };   // m: between two rows (along, across); between a row's points; bare at the edge; the steepest ground sown; off a road's side
const CANOPY = { at: .78, uv: 2 };   // the sheet: how high in the crop; its uv.y, by which cropmat.js knows it
const lin = (h) => [16, 8, 0].map((s) => { const c = ((h >> s) & 255) / 255; return c < .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
const CROPS = [
  { c: lin(0xc9b25f), h: 1.1 },                 // wheat
  { c: lin(0x86a24a), h: .4, leafy: true },     // cabbage and turnips
  { c: lin(0xa9b65a), h: .8 },                  // barley, still green
  { c: lin(0x8a6f4c), h: 0 },                   // fallow, ploughed
  { c: lin(0x6f9a4e), h: .7, leafy: true },     // beans
  { c: lin(0xd2bf74), h: 1.25 },                // rye
];

// a town's fields lie on a grid of its own, turned as the town's seed says, each row of them shifted against the last
const grids = new WeakMap(), gridOf = (p) => grids.get(p) ?? grids.set(p, gridFor(p)).get(p);
const gridFor = (p) => { const a = (p.seed % 628) / 100, c = Math.cos(a), s = Math.sin(a); return {
  sown: new Map(),
  to: (x, z) => { const u = ((x - p.x) * c + (z - p.z) * s) / FIELDS.w, row = Math.floor(u); return { u, row, v: (-(x - p.x) * s + (z - p.z) * c) / FIELDS.d + (row * .37 % 1) }; },
  from: (u, v, row) => { const a1 = u * FIELDS.w, b = (v - (row * .37 % 1)) * FIELDS.d; return [p.x + a1 * c - b * s, p.z + a1 * s + b * c]; } }; };

const outOf = (p, x, z) => Math.max(Math.abs(x - p.x) - p.hx, Math.abs(z - p.z) - p.hz);   // (m from the town's edge)
// what the field in this row and column grows, or null: its middle speaks for all of it; fewer the farther out
function sown(p, grid, row, col) {
  const out = outOf(p, ...grid.from(row + .5, col + .5, row)); if (out < 0 || out > FIELDS.to - FIELDS.w / 2) return null;
  const r = rng(p.seed + row * 7919 + col * 104729)();
  return r < .3 + .5 * out / FIELDS.to ? null : CROPS[Math.floor(r * 997) % CROPS.length];
}
function cropOf(p, grid, row, col) {
  const key = row + "," + col; if (!grid.sown.has(key)) grid.sown.set(key, sown(p, grid, row, col));
  return grid.sown.get(key);
}
export function fieldAt(p, x, z, grid = gridOf(p)) {
  const out = outOf(p, x, z); if (out < FIELDS.from || out > FIELDS.reach) return null;
  const { u, v, row } = grid.to(x, z), col = Math.floor(v), crop = cropOf(p, grid, row, col); if (!crop) return null;
  return { crop, edge: Math.min((u - row) * FIELDS.w, (1 - u + row) * FIELDS.w, (v - col) * FIELDS.d, (1 - v + col) * FIELDS.d) };
}
// what grows at (x, z) on any town's ploughland, or null
export function cropAt(L, x, z) {
  const R = FIELDS.reach;
  for (const p of L.placesIn(x - R, z - R, x + R, z + R)) if (p.kind === "town" || p.kind === "hamlet") { const f = fieldAt(p, x, z); if (f) return f.crop; }
  return null;
}

export function cropRows(L, { x: x0, z: z0, S }, towns) {
  const pos = [], uv = [], plant = [], col = [], idx = [], mine = (x, z) => x >= x0 && x < x0 + S && z >= z0 && z < z0 + S;
  for (const p of towns) {
    const grid = gridOf(p), corners = [[x0, z0], [x0 + S, z0], [x0, z0 + S], [x0 + S, z0 + S]].map(([x, z]) => grid.to(x, z)), span = (k) => [Math.floor(Math.min(...corners.map((q) => q[k]))) - 1, Math.ceil(Math.max(...corners.map((q) => q[k]))) + 1];
    const [u0, u1] = span("u"), [v0, v1] = span("v");
    // a point of the field: `on` over .5 where a plant can stand, under it where not, by how far it is from where that changes
    const spot = (u, v, row, crop) => {
      const [x, z] = grid.from(u, v, row); if (x < x0 - 4 || x > x0 + S + 4 || z < z0 - 4 || z > z0 + S + 4) return null;
      const r = L.roadAt(x, z), w = L.waterNear(x, z), free = Math.min(outOf(p, x, z) - FIELDS.from, L.outside(x, z) - 4, (r?.d ?? 99) - ROWS.road, (w?.sd ?? 99) - 4);
      return { x, z, y: L.groundH(x, z), crop, on: Math.min(1, Math.max(0, .5 + free / 10)) };
    };
    const put = (q, along, up, y) => { pos.push(q.x, q.y + y * q.crop.h, q.z); uv.push(along, up); plant.push(q.crop.h, q.crop.leafy ? 1 : 0, q.on); col.push(...q.crop.c); return pos.length / 3 - 1; };
    // two neighbouring points joined: some of it grows, in this tile, and not on a cliff
    const joined = (a, b) => a && b && (a.on > .5 || b.on > .5) && mine((a.x + b.x) / 2, (a.z + b.z) / 2) && Math.abs(a.y - b.y) < ROWS.steep * Math.hypot(a.x - b.x, a.z - b.z);
    const steps = (long) => Math.round(long / ROWS.step), at = (long, k) => ROWS.margin + (long - 2 * ROWS.margin) * k / steps(long);
    const ribbon = (point, long) => {   // one row, `long` m of it, point by point
      let last = null;
      for (let k = 0; k <= steps(long); k++) {
        const s = at(long, k), q = point(s);
        if (q) { q.i = put(q, s, 0, 0); put(q, s, 1, 1); }
        if (joined(last, q)) idx.push(last.i, q.i, last.i + 1, last.i + 1, q.i, q.i + 1);
        last = q;
      }
    };
    const canopy = (point) => {
      let last = null;
      for (let j = 0; j <= steps(FIELDS.d); j++) {
        const line = Array.from({ length: steps(FIELDS.w) + 1 }, (_, k) => { const a = at(FIELDS.w, k), q = point(a, at(FIELDS.d, j)); if (q) q.i = put(q, a, CANOPY.uv, CANOPY.at); return q; });
        if (last) for (let k = 1; k < line.length; k++) { const [a, b, c, d] = [last[k - 1], last[k], line[k - 1], line[k]]; if (joined(a, d) && joined(b, c)) idx.push(a.i, c.i, b.i, b.i, c.i, d.i); }
        last = line;
      }
    };
    for (let row = u0; row < u1; row++) for (let c = v0; c < v1; c++) {
      const [mx, mz] = grid.from(row + .5, c + .5, row), far = Math.hypot(FIELDS.w, FIELDS.d) / 2;
      if (mx < x0 - far || mx > x0 + S + far || mz < z0 - far || mz > z0 + S + far) continue;
      const crop = cropOf(p, grid, row, c); if (!crop?.h) continue;
      const [g, h] = ROWS.gap, point = (a, b) => spot(row + a / FIELDS.w, c + b / FIELDS.d, row, crop);
      for (let b = ROWS.margin; b <= FIELDS.d - ROWS.margin; b += g) ribbon((s) => point(s, b), FIELDS.w);
      for (let a = ROWS.margin; a <= FIELDS.w - ROWS.margin; a += h) ribbon((s) => point(a, s), FIELDS.d);
      canopy(point);
    }
  }
  return idx.length ? { pos: new Float32Array(pos), uv: new Float32Array(uv), plant: new Float32Array(plant), col: new Float32Array(col), idx: new Uint32Array(idx) } : null;
}
