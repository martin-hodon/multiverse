// A FOUNTAIN'S WATER FROM ITS MARKERS (2026-12-31): a building's `flow` markers (architecture.js: { kind, x, y, z, r, h ... })
// as what the waterworks draw -- strands, falls, pools and froth in the world's metres. Pure: no GPU, no scene.
//   jet    water from a spout: over the middle of its pool it stands up from there `h` high and falls back round itself; off
//          the middle it falls `h` from the spout to where the marker stands, thrown out from the side it came from
//   spray  a jet laid out by its numbers: `h` high, landing `out` m off the way it faces (0: straight up), `drop` m below its
//          spout, `n` strands `r` wide, scattered by `spread` (m where they land)
//   fall   a sheet over a lip `w` wide, `h` down, facing its +z, leaving at `out` m/s
//   pool   round water (r; `seg` sides); sheet: a rectangle (half sizes r and h); oval: an ellipse of them; `run`: [x, z] m/s
//   ring   `count` sprays on an ellipse (r along x, `rz` along z), each thrown in toward the middle (`out` < 0: outward), a
//          strand `wide`; row: `count` of them `gap` apart along the marker's x, thrown the way it faces -- the show runs along both
//   rim    water spilling over an oval lip all along it (r, `rz`; `arc` [from, to] degrees from +z toward +x, else all round), h down
//   basin  a pool of any outline: `pts` [x, z, x, z ...] round it, from the marker
//          (any of them: `play` [show, ring, angle] -- show.js)
import { rng } from "../base/rng.js";
import { G } from "./waterworks.js";
const TAU = Math.PI * 2, dist = Math.hypot, basin = (f) => f.kind === "pool" || f.kind === "sheet" || f.kind === "oval" || f.kind === "basin";
const outline = (f) => (f.kind === "basin" ? Array.from({ length: f.pts.length / 2 }, (_, i) => [f.x + f.pts[i * 2], f.z + f.pts[i * 2 + 1]]) : f.kind === "sheet" ? [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([x, z]) => [f.x + x * f.r, f.z + z * (f.h ?? f.r)])
  : Array.from({ length: f.seg ?? (f.r > 6 ? 48 : 24) }, (_, i, n = f.seg ?? (f.r > 6 ? 48 : 24)) => { const a = (i + .5) / n * TAU; return [f.x + Math.cos(a) * f.r, f.z + Math.sin(a) * (f.kind === "oval" ? f.h : f.r)]; }));
// a ring or a row as the sprays it is made of: `play`'s angle is each one's share of the way round (or its place in the row)
const laidOut = (f) => {
  if (f.kind === "rim") {   // (its lip in short straight sheets, their lanes running on from one to the next)
    const { r, rz = r, arc: [from, to] = [0, 360], ...rest } = f, n = Math.max(3, Math.round((to - from) / 360 * TAU * Math.max(r, rz) / .55)), p = (i) => { const a = (from + (to - from) * i / n) * TAU / 360; return [Math.sin(a) * r, Math.cos(a) * rz]; };
    let lane = 0;
    return Array.from({ length: n }, (_, i) => { const [a, b] = [p(i), p(i + 1)], w = dist(b[0] - a[0], b[1] - a[1]), at = lane; lane += w;
      return { out: .35, ...rest, kind: "fall", w, x: f.x + (a[0] + b[0]) / 2, z: f.z + (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), lane: at, joined: true }; });
  }
  if (f.kind !== "ring" && f.kind !== "row") return [f];
  const { count: n, rz = f.r, gap = 1, wide = .1, play, yaw = 0, ...rest } = f;
  return Array.from({ length: n }, (_, i) => {
    const a = (i + .5) / n * TAU, u = (i - (n - 1) / 2) * gap, round = f.kind === "ring", x = round ? Math.cos(a) * f.r : Math.cos(yaw) * u, z = round ? Math.sin(a) * rz : -Math.sin(yaw) * u;
    return { ...rest, kind: "spray", r: wide, x: f.x + x, z: f.z + z, yaw: round ? Math.atan2(-x, -z) : yaw, play: play && [play[0], play[1], round ? i / n : i] };
  });
};
// the pool a jet lands in: the smallest one round its foot, no higher than it
const poolUnder = (f, flows) => flows.filter((q) => basin(q) && Math.abs(q.x - f.x) < q.r && Math.abs(q.z - f.z) < (q.kind === "pool" ? q.r : q.h ?? q.r) && q.y <= f.y + .05).sort((p, q) => p.r - q.r)[0];

export function fountainWater(markers, { x: X = 0, y: Y = 0, z: Z = 0, seed = 1 } = {}) {
  const flows = markers.flatMap(laidOut), r = rng(seed * 131 + 7), out = { strands: [], falls: [], pools: [], froth: [] }, both = () => r() * 2 - 1;
  const at = (x, y, z) => [X + x, Y + y, Z + z];
  // n strands thrown from p so as to stand `h` high and come down `drop` under p, `reach` m off along (ux, uz), each scattered by `spread`
  const spray = (p, { h, ux = 1, uz = 0, reach = 0, drop = 0, n = 5, width, spread, play }) => {
    const vy = Math.sqrt(2 * G * Math.max(h, 0)), secs = (vy + Math.sqrt(vy * vy + 2 * G * drop)) / G;
    for (let i = 0; i < n; i++) {
      const a = (i + r() * .6) / n * TAU, s = spread * (.35 + .65 * r()), k = 1 - (i ? .28 * r() : 0);
      out.strands.push({ p: at(...p), v: [(ux * reach + Math.cos(a) * s) / secs, vy * Math.sqrt(k), (uz * reach + Math.sin(a) * s) / secs], r: width, secs, play });
    }
    const w = Math.max(spread, width * 3) + .12 + reach * .04;
    out.froth.push({ p: at(p[0] + ux * reach, p[1] - drop + .03, p[2] + uz * reach), half: [w * 1.7, w * 1.7], play });
  };
  for (const f of flows) {
    if (basin(f)) { out.pools.push({ pts: outline(f).map(([x, z]) => [X + x, Z + z]), y: Y + f.y, flow: f.run, play: f.play }); continue; }
    const a = f.yaw ?? 0, fx = Math.sin(a), fz = Math.cos(a);
    if (f.kind === "fall") {
      const w = (f.w ?? 1) / 2, v = f.out ?? .5, land = v * Math.sqrt(2 * f.h / G);
      out.falls.push({ a: at(f.x - fz * w, f.y, f.z + fx * w), b: at(f.x + fz * w, f.y, f.z - fx * w), out: [fx * v, fz * v], h: f.h, play: f.play, lane: f.lane, joined: f.joined });
      out.froth.push({ p: at(f.x + fx * land, f.y - f.h + .03, f.z + fz * land), half: [f.joined ? w + .5 * Math.sqrt(f.h) : w * 1.04, .25 + .3 * Math.sqrt(f.h)], yaw: a, play: f.play });
    } else if (f.kind === "spray") {
      const h = f.h ?? 1; spray([f.x, f.y, f.z], { h, ux: fx, uz: fz, reach: f.out ?? 0, drop: f.drop ?? 0, n: f.n ?? 5, width: f.r, spread: f.spread ?? .1 * h, play: f.play });
    } else {
      const pool = poolUnder(f, flows), dx = pool ? f.x - pool.x : both(), dz = pool ? f.z - pool.z : both(), d = dist(dx, dz);
      if (pool && d < .08) spray([f.x, f.y, f.z], { h: f.h, n: 6, width: f.r * .9, spread: Math.min(pool.r * .6, .12 + f.h * .13), play: f.play });
      else { const reach = Math.min(.45, f.h * .3, d * .6) + .02, ux = dx / (d || 1), uz = dz / (d || 1); spray([f.x - ux * reach, f.y + f.h, f.z - uz * reach], { h: 0, ux, uz, reach, drop: f.h, n: 3, width: f.r * .75, spread: f.r * .7, play: f.play }); }
    }
  }
  return out;
}
