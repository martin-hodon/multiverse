// THE LAND'S OWN WATERFALLS (2026-12-31): where a grown map's water drops steeply enough to leave its bed, the sheet that
// falls free in front of the rock, the froth at its foot and the spray that hangs there -- found from the water's own
// height grid, for the waterworks to draw. Pure: no GPU, no scene.
//   cataracts({ n, res, x0, z0, level }) -> { falls, froth, spray, feet }    // level: the water's height by sample, NaN dry
//   feet: [{ x, y, z, h, w }] one a waterfall: its foot, how high it is and how wide (the sound, the map's names)
import { G } from "./waterworks.js";

export const FALLING = { steep: .8, height: 1.3, plunge: .75, reach: 40 };   // (a sample's slope that leaves the bed; the least drop; drop over run; samples followed at most)
const ROUND = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];

export function cataracts({ n, res, x0, z0, level }) {
  const wet = (i, j) => i >= 0 && j >= 0 && i < n && j < n && level[j * n + i] === level[j * n + i];
  // where the water at a sample goes: its steepest way down over water, and how steep
  const down = new Map(), downOf = (i, j) => {
    const k = j * n + i; if (down.has(k)) return down.get(k);
    let best = null; for (const [di, dj] of ROUND) if (wet(i + di, j + dj)) { const s = (level[k] - level[(j + dj) * n + i + di]) / (res * Math.hypot(di, dj)); if (s > (best?.s ?? 1e-3)) best = { i: i + di, j: j + dj, s }; }
    down.set(k, best); return best;
  };
  const steep = (i, j) => (downOf(i, j)?.s ?? 0) > FALLING.steep, seen = new Uint8Array(n * n), runs = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    if (!wet(i, j) || !steep(i, j)) continue;
    if (ROUND.some(([di, dj]) => { const q = wet(i + di, j + dj) && steep(i + di, j + dj) && downOf(i + di, j + dj); return q && q.i === i && q.j === j; })) continue;   // (a lip: nothing falls onto it)
    let a = i, b = j; for (let g = 0; g < FALLING.reach && steep(a, b); g++) ({ i: a, j: b } = downOf(a, b));
    const h = level[j * n + i] - level[b * n + a], dx = (a - i) * res, dz = (b - j) * res, d = Math.hypot(dx, dz);
    if (h < FALLING.height || h / d < FALLING.plunge) continue;
    runs.push({ i, j, a, b, h, d, dx: dx / d, dz: dz / d }); seen[j * n + i] = runs.length;
  }
  // neighbouring lips are one waterfall: they fall the same way (each a strip of one sheet), and it has one foot
  const of = runs.map((_, k) => k), root = (k) => (of[k] === k ? k : (of[k] = root(of[k])));
  runs.forEach((r, k) => { for (const [di, dj] of ROUND) for (const m of [1, 2]) { const q = r.i + di * m >= 0 && r.i + di * m < n && seen[(r.j + dj * m) * n + r.i + di * m]; if (q) of[root(k)] = root(q - 1); } });
  const groups = new Map(); runs.forEach((r, k) => { const g = root(k); if (!groups.has(g)) groups.set(g, []); groups.get(g).push(r); });
  const out = { falls: [], froth: [], spray: [], feet: [] };
  for (const g of groups.values()) {
    const sum = (f) => g.reduce((a, r) => a + f(r), 0), ux = sum((r) => r.dx), uz = sum((r) => r.dz), u = Math.hypot(ux, uz) || 1, [wx, wz] = [ux / u, uz / u];
    const foot = { x: 0, y: 0, z: 0, h: Math.max(...g.map((r) => r.h)), w: 0 };
    for (const r of g) {
      const x = x0 + r.i * res, z = z0 + r.j * res, y = level[r.j * n + r.i] + .06, yb = level[r.b * n + r.a], half = res * .72, h = y - yb, v = r.d / Math.sqrt(2 * h / G);
      const bx = x + wx * r.d, bz = z + wz * r.d;
      out.falls.push({ a: [x - wz * half, y, z + wx * half], b: [x + wz * half, y, z - wx * half], out: [wx * v, wz * v], h, lane: x * wz - z * wx - half });   // (lane: where along the lip it is -- neighbours are one sheet)
      out.froth.push({ p: [bx, yb + .06, bz], half: [res * 1.3, .8 + .5 * Math.sqrt(h)], yaw: Math.atan2(wx, wz) });
      foot.x += bx / g.length; foot.y += yb / g.length; foot.z += bz / g.length;
    }
    foot.w = Math.max(res, ...g.map((r) => 2 * Math.abs((x0 + r.i * res + wx * r.d - foot.x) * wz - (z0 + r.j * res + wz * r.d - foot.z) * wx) + res));
    for (let k = 0, m = Math.min(8, 1 + Math.round(foot.w * Math.sqrt(foot.h) / 5)); k < m; k++) { const s = ((k + .5) / m - .5) * foot.w; out.spray.push({ p: [foot.x + wz * s, foot.y, foot.z - wx * s], size: 1 + foot.h * .45, drift: [wx * .5, wz * .5] }); }
    out.feet.push(foot);
  }
  return out;
}
