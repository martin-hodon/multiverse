// A ROOF OVER AN OUTLINE (2026-12-31; a `roof` part's `outline`): one slope up from every wall of a convex plan, whatever its
// angles -- a wing that tapers, a skewed range, an end that is not square. All at one pitch, each slope covers what lies
// nearer to its wall than to any other, so the hips and the ridge fall where the plan puts them; a wall among `gables`
// has no slope, the others running out to it over an upright end. y 0 is the walls' top, the eaves `overhang` out.
import { earClip } from "./build.js";

export function outlineRoofMesh(m, pts, { pitch, overhang = 0, gables = [] }) {
  const n = pts.length, T = Math.tan(pitch * Math.PI / 180), yE = -overhang * T;
  // each wall's line: its inward normal and offset (the outside is on the right) -- in(p) metres from the wall
  const walls = pts.map(([x0, z0], i) => { const [x1, z1] = pts[(i + 1) % n], L = Math.hypot(x1 - x0, z1 - z0), nx = (z1 - z0) / L, nz = (x0 - x1) / L; return { nx, nz, c: -(nx * x0 + nz * z0) }; });
  const inside = (w, [x, z]) => w.nx * x + w.nz * z + w.c;
  if (pts.some((p) => walls.some((w) => inside(w, p) < -1e-6))) throw new Error("a roof over an outline needs a convex one, the outside on its right");
  // the eaves: every wall's line moved out, met with the one before it
  const eaves = walls.map((b, i) => { const a = walls[(i + n - 1) % n], D = a.nx * b.nz - a.nz * b.nx, ca = -(a.c + overhang), cb = -(b.c + overhang); return [(ca * b.nz - a.nz * cb) / D, (a.nx * cb - ca * b.nx) / D]; });
  const clip = (poly, f) => poly.flatMap((p, i) => {   // (what of a polygon has f <= 0)
    const q = poly[(i + 1) % poly.length], a = f(p), b = f(q), cut = [p[0] + (q[0] - p[0]) * a / (a - b), p[1] + (q[1] - p[1]) * a / (a - b)];
    return [...(a <= 1e-9 ? [p] : []), ...((a < -1e-9 && b > 1e-9) || (a > 1e-9 && b < -1e-9) ? [cut] : [])];
  });
  const slopes = walls.filter((_, i) => !gables.includes(i)), made = new Map();
  const vert = (x, y, z) => { const k = [x, y, z].map((v) => Math.round(v * 1e4)).join(); if (!made.has(k)) made.set(k, m.vert(x, y, z)); return made.get(k); };
  const fan = (v) => { for (let i = 1; i + 1 < v.length; i++) m.tri(v[0], v[i], v[i + 1]); };
  const edge = gables.map(() => []);   // (the slopes' ends on each gable, [along it, x, y, z])
  let ridge = 0;
  for (const w of slopes) {
    const cell = slopes.reduce((c, o) => (o === w ? c : clip(c, (p) => inside(w, p) - inside(o, p))), eaves);
    if (cell.length < 3) continue;
    fan(cell.map((p) => {
      const y = inside(w, p) * T; ridge = Math.max(ridge, y);
      gables.forEach((g, k) => { const a = eaves[g]; if (Math.abs(inside(walls[g], p) + overhang) < 1e-6) edge[k].push([Math.hypot(p[0] - a[0], p[1] - a[1]), p[0], y, p[1]]); });
      return vert(p[0], y, p[1]);
    }));
  }
  for (const e of edge) {   // the gables' upright ends, from the eaves' level up to the slopes
    const top = e.filter((p) => p[2] > yE + 1e-6).sort((a, b) => b[0] - a[0]), ends = e.filter((p) => p[2] <= yE + 1e-6).sort((a, b) => a[0] - b[0]);
    if (top.length) fan([...new Set([vert(...ends[0].slice(1)), vert(...ends[ends.length - 1].slice(1)), ...top.map((p) => vert(...p.slice(1)))])]);
  }
  for (const [a, b, c] of earClip(eaves, eaves.map((_, i) => i))) m.tri(...[a, b, c].map((i) => vert(eaves[i][0], yE, eaves[i][1])));
  return { m, ridge };
}
