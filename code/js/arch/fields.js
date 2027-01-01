// THE GAME'S WAY THROUGH A BUILDING, READ FROM ITS STONE: the floors one stands on and the walls one meets, as fields over
// the assembled parts (assemble.js). Three-free: architecture.js makes them on the page, country/build_worker.js off it
// (the triangles and the cells are plain data, handed over; the fields themselves are closures over them).
//   floorField(floorTris(asm))                 (x, z) -> [heights] | 0
//   wallField(wallCells(asm), lowDoors(asm))   (x, z, lo, hi) -> is there stone between those heights?

import { itemOf } from "./assemble.js";

// WHAT A THING PUT INTO A BUILDING IS TO THE WALKER. A chair, a bed, a chest: its box (assemble.js part_item) -- nobody goes
// through one, and its hundreds of triangles would say no more. But a box is only right for what a walker goes ROUND: a
// station's hall, a hangar, a runway, a market stall, a crane is an item too, and its box shut the whole airport. So whatever
// takes more ground than a bed (BULK, m2) is met as the building is: by its own triangles, its doorways and its floors.
const BULK = 4;
const asWalked = new WeakMap();   // (assembly -> the one the walker meets: the same, where it holds nothing of that size)
export function walkedAsm(asm) {
  let w = asWalked.get(asm);
  if (w) return w;
  const bulky = (p) => {
    if (p.kind !== "item" || !p.geometry.position.length) return false;
    const { lo, hi } = itemOf(p.item).bounds; return (hi[0] - lo[0]) * (hi[2] - lo[2]) > BULK;
  };
  w = asm.parts.some(bulky) ? { ...asm, parts: asm.parts.flatMap((p) => bulky(p) ? itemOf(p.item).groups.map((g) => ({ name: p.name, kind: "thing", instances: p.instances, geometry: { position: g.pos, index: g.idx } })) : [p]) } : asm;
  asWalked.set(asm, w); asWalked.set(w, w);
  return w;
}

// A STAIR IS WALKED AS A SLOPE: its treads are replaced in the floor field by a ramp through their middles (the
// stair part's `path`), half a tread past the first and last, so running or landing from a jump on it finds one
// smooth surface instead of a comb of 30cm treads with a riser's gap between them. The treads the ramp covers are
// left out; a landing (wider than the ramp's ends) keeps its own flat floor.
function stairRamps(path, W) {
  const tri = [], runs = [];
  let cur = [];
  for (const q of path) {
    const prev = cur[cur.length - 1];
    if (q.landing || (prev && (Math.hypot(q.p[0] - prev.p[0], q.p[2] - prev.p[2]) > 1.2 || Math.abs(q.p[1] - prev.p[1]) > .45))) {
      if (cur.length > 1) runs.push(cur);
      cur = q.landing ? [] : [q];
    } else cur.push(q);
  }
  if (cur.length > 1) runs.push(cur);
  const strips = [];
  for (const r of runs) {
    const n = r.length, P = r.map((q) => W(...q.p));
    const a = P[0], b = P[1], y = P[n - 1], z = P[n - 2];
    const pts = [[2 * a[0] - b[0], 2 * a[1] - b[1], 2 * a[2] - b[2]], ...P, [y[0] + (y[0] - z[0]) / 2, y[1], y[2] + (y[2] - z[2]) / 2]];
    const ws = [r[0].w, ...r.map((q) => q.w), r[n - 1].w];
    const edges = pts.map((p, i) => {
      const o = pts[Math.min(i + 1, pts.length - 1)], pr = pts[Math.max(i - 1, 0)];
      let dx = o[0] - pr[0], dz = o[2] - pr[2]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
      const h = ws[i] / 2;
      return [[p[0] - dz * h, p[1], p[2] + dx * h], [p[0] + dz * h, p[1], p[2] - dx * h]];
    });
    for (let i = 0; i + 1 < edges.length; i++) {
      const [l0, r0] = edges[i], [l1, r1] = edges[i + 1];
      tri.push(...l0, ...r0, ...r1, ...l0, ...r1, ...l1);
      strips.push([l0, r0, r1], [l0, r1, l1]);
    }
  }
  // (a tread is covered when its middle stands over a ramp triangle, within a riser and a half of the ramp's height)
  const covers = (x, y, z) => strips.some(([a, b, c]) => {
    const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
    if (Math.abs(d) < 1e-9) return false;
    const w0 = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d, w1 = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d;
    if (w0 < -1e-3 || w1 < -1e-3 || w0 + w1 > 1.001) return false;
    return Math.abs(w0 * a[1] + w1 * b[1] + (1 - w0 - w1) * c[1] - y) < .3;
  });
  return { tri, covers };
}

// THE FLOOR, READ FROM THE STONE ITSELF. A building assembled from components has no primitive to guess a
// height field from, and guessing one is how you get a slope where the building has a hole: the village's
// walker climbed the seating straight over the vomitoria, which are tunnels. So the field is the GEOMETRY --
// every up-facing triangle of the assembled building, indexed by its place on the ground. At a point it
// answers with every surface height there (the sand, a step of the cavea, the vault over a tunnel, the deck
// of the upper storey), which is exactly what floorsAt wants, and where the stone has a hole it answers with
// nothing and the walker falls through as it should.
//   Up-facing only (|ny| > .35): a wall is not a floor, and leaving them out cuts the set by two thirds.
export function floorTris(asm) {   // [ax, ay, az, bx, by, bz, cx, cy, cz] per floor triangle
  const tri = [], A = [0, 0, 0], B = [0, 0, 0], C = [0, 0, 0];
  for (const p of walkedAsm(asm).parts) {
    const P = p.geometry.position, I = p.geometry.index;
    for (const inst of p.instances) {
      const ca = Math.cos(inst[0]), sa = Math.sin(inst[0]);
      const W = (x, y, z) => [x * ca + z * sa + inst[1], y + inst[2], -x * sa + z * ca + inst[3]];
      const put = (j, o) => { const x = P[j * 3], z = P[j * 3 + 2]; o[0] = x * ca + z * sa + inst[1]; o[1] = P[j * 3 + 1] + inst[2]; o[2] = -x * sa + z * ca + inst[3]; };
      const ramps = p.path ? stairRamps(p.path, W) : null;
      for (let k = 0; k < I.length; k += 3) {
        put(I[k], A); put(I[k + 1], B); put(I[k + 2], C);
        const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz);
        if (l < 1e-9 || Math.abs(ny / l) < .35) continue;
        if (ramps && ny > 0 && ramps.covers((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3, (A[2] + B[2] + C[2]) / 3)) continue;
        tri.push(...A, ...B, ...C);
      }
      if (ramps) tri.push(...ramps.tri);
    }
  }
  return new Float64Array(tri);
}
// ...indexed by the ground cell each one covers: the height field over them, (x, z) -> every floor's height there, 0 none
export function floorField(tri, cell = 3) {
  const grid = new Map(), key = (i, j) => i * 100003 + j;
  const at = (q) => Math.floor(q / cell);
  for (let t = 0; t < tri.length; t += 9) {
    const x0 = at(Math.min(tri[t], tri[t + 3], tri[t + 6])), x1 = at(Math.max(tri[t], tri[t + 3], tri[t + 6]));
    const z0 = at(Math.min(tri[t + 2], tri[t + 5], tri[t + 8])), z1 = at(Math.max(tri[t + 2], tri[t + 5], tri[t + 8]));
    for (let i = x0; i <= x1; i++) for (let j = z0; j <= z1; j++) {
      const k = key(i, j);
      const list = grid.get(k) ?? (grid.set(k, []), grid.get(k));
      list.push(t);
    }
  }
  const out = [];
  return (x, z) => {
    const list = grid.get(key(at(x), at(z)));
    if (!list) return 0;
    out.length = 0;
    for (let li = 0; li < list.length; li++) {   // (by index: an iterator a call was ~450 MB of a town's load churn -- index.html's ground holes ask a million times)
      const t = list[li];
      // the point inside the triangle's ground projection, by its barycentric coordinates -- then the height
      const ax = tri[t], az = tri[t + 2], bx = tri[t + 3], bz = tri[t + 5], cx = tri[t + 6], cz = tri[t + 8];
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(d) < 1e-9) continue;
      const w0 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d;
      if (w0 < -1e-4 || w0 > 1.0001) continue;
      const w1 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d;
      if (w1 < -1e-4 || w0 + w1 > 1.0001) continue;
      const y = w0 * tri[t + 1] + w1 * tri[t + 4] + (1 - w0 - w1) * tri[t + 7];
      let seen = false;
      for (let qi = 0; qi < out.length; qi++) if (Math.abs(out[qi] - y) < .06) { seen = true; break; }
      if (!seen) out.push(y);
    }
    return out.slice();
  };
}

// THE WALLS, READ FROM THE STONE: the collision counterpart of archFloorField. Every near-vertical triangle of the
// assembled building is sampled on the ground at `cell` spacing, and each cell keeps the heights its walls span
// (merged into intervals). A walker is blocked where a cell under it has stone between its knees and its head --
// so a doorway, an arch or a window leaves its own gap, with nothing written by hand.
// (0.2m cells: a wall sampled into a cell stands, for the walk, anywhere in that cell -- at 0.4 a doorway had to be
//  1.3m wide to pass the walker's 0.5m circle; at 0.2 a 0.9m one does)
export const WALL_CELL = .2;
const cellKey = (i, j) => i * 131071 + j;
export function wallField(cells, low, cell = WALL_CELL) {
  return (x, z, lo, hi) => {
    const list = cells.get(cellKey(Math.floor(x / cell), Math.floor(z / cell)));
    if (!list) return false;
    for (let i = 0; i < list.length; i++) { const iv = list[i]; if (iv[0] < hi && iv[1] > lo && !(low.length && ducked(low, x, z, lo, iv[0]))) return true; }   // (by index: asked every step of every walker)
    return false;
  };
}
// A LOW DOOR IS DUCKED THROUGH: a yurt's is 1.35 m high, a longhouse's 1.4, a wigwam's under a metre, and a walker is stone
// stiff up to 1.7 -- so in a `door` marker's way what hangs over one's head (its lintel, a low eave, a shop's curtain, a
// valance) does not stop one. Its jambs do, and so does everything past DUCK metres before or behind it.
const DUCK = 1.1;
export function lowDoors(asm) {
  const out = [];
  for (const p of asm.parts) {
    if (p.kind !== "marker" || p.role !== "door") continue;
    const own = (v, k, d) => (Array.isArray(v) ? v[k] : v) ?? d;   // (a size a door, or one for all)
    p.instances.forEach(([yaw, x, y, z], k) => {
      const h = own(p.data?.h, k, 2), w = own(p.data?.w, k, 1);
      if (h < 2.3) out.push({ x, y, z, c: Math.cos(yaw), s: Math.sin(yaw), hw: w / 2 + .1, head: y + h * .55 });
    });
  }
  return out;
}
function ducked(low, x, z, lo, foot) {   // is (x, z) in a low door's way, and does this stone begin over its head?
  for (const d of low) {
    const dx = x - d.x, dz = z - d.z;
    if (foot >= d.head && Math.abs(lo - .5 - d.y) < .6 && Math.abs(dx * d.c - dz * d.s) <= d.hw && Math.abs(dx * d.s + dz * d.c) <= DUCK) return true;
  }
  return false;
}
export function wallCells(asm, cell = WALL_CELL) {
  const key = cellKey;
  const cells = new Map();
  const add = (x, z, y0, y1) => {
    const k = key(Math.floor(x / cell), Math.floor(z / cell));
    const list = cells.get(k);
    if (!list) { cells.set(k, [[y0, y1]]); return; }
    for (const iv of list) if (y0 <= iv[1] + .05 && y1 >= iv[0] - .05) { iv[0] = Math.min(iv[0], y0); iv[1] = Math.max(iv[1], y1); return; }
    list.push([y0, y1]);
  };
  const A = [0, 0, 0], B = [0, 0, 0], C = [0, 0, 0];
  for (const p of walkedAsm(asm).parts) {
    // (a stair's upright faces are its risers and its edges: steps, walked up, not walls -- its open sides have
    //  railings, which are walls; a riser in the wall field stops the walk at the step after next)
    // (but a STRAIGHT flight's SIDES and its UNDERSIDE are in the way: one walks up it, not through it from beside or
    //  beneath -- in its own frame the run is x, so a side faces z and an underside faces down)
    if (p.path && p.kind !== "flight") continue;
    const P = p.geometry.position, I = p.geometry.index;
    const sideOrUnder = p.path ? (k) => {
      const a = I[k] * 3, b = I[k + 1] * 3, c = I[k + 2] * 3;
      const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
      const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz);
      return l > 1e-12 && (Math.abs(nz / l) > .9 || ny / l < -.35);
    } : null;
    for (const inst of p.instances) {
      const ca = Math.cos(inst[0]), sa = Math.sin(inst[0]);
      const put = (j, o) => { o[0] = P[j * 3] * ca + P[j * 3 + 2] * sa + inst[1]; o[1] = P[j * 3 + 1] + inst[2]; o[2] = -P[j * 3] * sa + P[j * 3 + 2] * ca + inst[3]; };
      for (let k = 0; k < I.length; k += 3) {
        if (sideOrUnder && !sideOrUnder(k)) continue;
        put(I[k], A); put(I[k + 1], B); put(I[k + 2], C);
        const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz);
        if (l < 1e-9 || (Math.abs(ny / l) > .35 && !sideOrUnder)) continue;   // floors and roofs are not walls (a flight's underside is: it comes down to the floor)
        // sample the triangle at under a cell's spacing (by its full size: a tall thin sliver of wall still has
        // its height), and give each cell it touches ONE interval, from its lowest sample there to its highest
        const len = Math.max(Math.hypot(ux, uy, uz), Math.hypot(vx, vy, vz), Math.hypot(C[0] - B[0], C[1] - B[1], C[2] - B[2]));
        const n = Math.max(1, Math.ceil(len / (cell * .7)));
        const span = new Map();
        for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) {
          const a = i / n, b = j / n, x = A[0] + ux * a + vx * b, z = A[2] + uz * a + vz * b, y = A[1] + uy * a + vy * b;
          const ck = key(Math.floor(x / cell), Math.floor(z / cell)), iv = span.get(ck);
          if (!iv) span.set(ck, [x, z, y, y]); else { if (y < iv[2]) iv[2] = y; if (y > iv[3]) iv[3] = y; }
        }
        span.forEach((iv) => add(iv[0], iv[1], iv[2], iv[3]));
      }
    }
  }
  return cells;
}
