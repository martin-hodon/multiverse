// ROUND THE PLOTS: a way laid across somebody's plot -- a mill, a sty, a bee garden, the mine's yard -- led round it
// instead, by the shortest way over the plots' corners. Three-free; asked by paths.js (planRoads).

const inside = ([x0, z0, x1, z1], [x, z], m = 0) => x > x0 - m && x < x1 + m && z > z0 - m && z < z1 + m;
const grown = ([x0, z0, x1, z1], m) => [x0 - m, z0 - m, x1 + m, z1 + m];
const gap = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

/** does the line a-b run through the plot? (clipped against its two slabs) */
function crosses([x0, z0, x1, z1], a, b) {
  let t0 = 0, t1 = 1;
  for (const [p, d, lo, hi] of [[a[0], b[0] - a[0], x0, x1], [a[1], b[1] - a[1], z0, z1]]) {
    if (Math.abs(d) < 1e-9) { if (p <= lo || p >= hi) return false; continue; }
    const u = (lo - p) / d, v = (hi - p) / d;
    t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v));
  }
  return t1 - t0 > 1e-6;
}

/** the shortest way a -> b over the nodes, each leg `open` -> its points without a, or null */
function shortest(a, b, nodes, open) {
  const all = [a, b, ...nodes], far = all.map((_, i) => (i ? Infinity : 0)), from = [], done = new Set();
  for (;;) {
    let i = -1;
    all.forEach((_, k) => { if (!done.has(k) && far[k] < Infinity && (i < 0 || far[k] < far[i])) i = k; });
    if (i < 0) return null;
    if (i === 1) { const way = []; for (let k = 1; k; k = from[k]) way.unshift(all[k]); return way; }
    done.add(i);
    all.forEach((p, k) => { const d = far[i] + gap(all[i], p); if (!done.has(k) && d < far[k] && open(all[i], p)) { far[k] = d; from[k] = i; } });
  }
}

/**
 * path: [[x, z], ...] closely sampled; plots: [[x0, z0, x1, z1], ...]; clear: how far off a plot its middle keeps;
 * dry(a, b): may a leg run there?  -> the path, round every plot it neither starts nor ends at
 */
export function roundPlots(path, plots, { clear = 1.5, dry = () => true, reach = 60 } = {}) {
  const ends = [path[0], path.at(-1)];
  const others = plots.filter((p) => !ends.some((e) => inside(p, e, clear)));
  const hit = others.filter((p) => path.some((q) => inside(p, q, -.3)));
  if (!hit.length) return path;
  const near = others.filter((p) => hit.some((h) => inside(grown(h, reach), [(p[0] + p[2]) / 2, (p[1] + p[3]) / 2]))).map((p) => grown(p, clear));
  const taken = (q) => near.some((p) => inside(p, q));
  const corners = near.flatMap(([x0, z0, x1, z1]) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]).filter((q) => !taken(q));
  const open = (a, b) => !near.some((p) => crosses(p, a, b)) && dry(a, b);
  const out = [];
  for (let i = 0; i < path.length; i++) {
    if (!taken(path[i])) { out.push(path[i]); continue; }
    let j = i;
    while (taken(path[j])) j++;   // (the last point is never taken: a plot a way ends at is not among the others)
    const way = out.length && j < path.length ? shortest(out.at(-1), path[j], corners, open) : null;
    if (way) out.push(...way); else out.push(...path.slice(i, j + 1));   // (no way round: as it was laid)
    i = j;
  }
  return out;
}

/** the bends of a closely sampled way: the points it cannot do without, to `off` metres */
export function straightened(path, off = .3) {
  if (path.length < 3) return path.slice();
  const a = path[0], b = path.at(-1), l = gap(a, b);
  let most = off, at = 0;
  for (let i = 1; i < path.length - 1; i++) {
    const [x, z] = path[i], t = l && Math.max(0, Math.min(1, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / (l * l)));
    const d = gap([x, z], [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    if (d > most) { most = d; at = i; }
  }
  return at ? [...straightened(path.slice(0, at + 1), off).slice(0, -1), ...straightened(path.slice(at), off)] : [a, b];
}
