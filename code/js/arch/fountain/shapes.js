// WHAT A FOUNTAIN IS TURNED AND CUT FROM (2027-01-01): outlines of basins, and solids made of them, as `mesh` parts of an
// architecture definition (assemble.js part_mesh). Pure numbers, no three.js.
//   outline(shape, R)          a basin's plan [[x, z], ...], R its reach from the middle
//   round(pts)                 its convex outline (steps)
//   inset(pts, d)              the same outline d further in (d < 0: out)
//   ringed(pts, section)       a wall round an outline: `section` a closed loop of [how far in, height]
//   turned(profile, opt)       turned on the axis: `profile` [[radius, height], ...] from the foot up, over and in; n sides, `lobes`
//   cut(pts, z0, z1)           an upright slab: its outline [[x, y], ...] seen from the front, star-shaped from its middle
const TAU = Math.PI * 2, { cos, sin, hypot, max, abs, sqrt, PI } = Math;
const r4 = (v) => Math.round(v * 1e4) / 1e4;
const around = (n, r, turn = 0) => Array.from({ length: n }, (_, i) => { const a = (i + turn) / n * TAU, q = r(a); return [r4(sin(a) * q), r4(cos(a) * q)]; });

// how far a regular polygon reaches at angle a (a flat side to the front), and a circle of radius r whose middle is c out
const polygon = (n) => (a) => { const s = TAU / n, u = ((a + s / 2) % s + s) % s - s / 2; return cos(s / 2) / cos(u); };
const lobe = (k, c, r, turn = 0) => (a) => { const s = TAU / k, u = ((a + turn + s / 2) % s + s) % s - s / 2, h = c * sin(u); return abs(h) > r ? 0 : c * cos(u) + sqrt(r * r - h * h); };
const either = (...f) => (a) => max(...f.map((g) => g(a)));
const SHAPES = {
  round: () => around(48, () => 1),
  oval: () => around(56, () => 1).map(([x, z]) => [x, r4(z * .68)]),
  square: () => around(4, () => 1, .5).map(([x, z]) => [r4(x * sqrt(2)), r4(z * sqrt(2))]),
  long: () => [[-1, -.5], [-1, .5], [1, .5], [1, -.5]].reverse(),
  hexagon: () => around(6, () => 1, .5),
  octagon: () => around(8, () => 1, .5),
  quatrefoil: () => around(64, lobe(4, .55, .45)),
  trefoil: () => around(60, lobe(3, .5, .5)),
  sixfoil: () => around(72, lobe(6, .7, .3)),
  barbed: () => around(64, either(lobe(4, .58, .42), (a) => polygon(4)(a + PI / 4) * .9)),          // a quatrefoil with a square's corners between its lobes
  star: () => around(16, (a) => either(polygon(4), (b) => polygon(4)(b + PI / 4))(a)),              // two squares, one turned
  scalloped: () => around(96, (a) => .93 + .07 * abs(cos(a * 6))),
  half: () => [...Array.from({ length: 25 }, (_, i) => { const a = -PI / 2 + PI * i / 24; return [r4(sin(a)), r4(cos(a))]; })],   // flat against a wall behind it
};
export const OUTLINES = Object.keys(SHAPES);
export const outline = (shape, R) => (SHAPES[shape] ?? SHAPES.round)().map(([x, z]) => [r4(x * R), r4(z * R)]);

const area = (p) => p.reduce((s, [x, z], i) => { const [u, v] = p[(i + 1) % p.length]; return s + x * v - u * z; }, 0) / 2;
export function inset(pts, d) {
  const n = pts.length, way = Math.sign(area(pts)), nrm = pts.map(([x, z], i) => { const [u, v] = pts[(i + 1) % n], l = hypot(u - x, v - z) || 1; return [-(v - z) / l * way, (u - x) / l * way]; });
  return pts.map(([x, z], i) => { const a = nrm[(i + n - 1) % n], b = nrm[i], k = max(.35, 1 + a[0] * b[0] + a[1] * b[1]); return [r4(x + (a[0] + b[0]) / k * d), r4(z + (a[1] + b[1]) / k * d)]; });
}

// the convex outline round an outline: steps round a basin of lobes run past its notches, they do not follow them in
export function round(pts) {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]), turn = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  const side = (Q) => Q.reduce((h, p) => { while (h.length > 1 && turn(h.at(-2), h.at(-1), p) <= 1e-9) h.pop(); h.push(p); return h; }, []).slice(0, -1);
  const hull = [...side(P), ...side([...P].reverse())];
  return Math.sign(area(hull)) === Math.sign(area(pts)) ? hull : hull.reverse();
}

// (wound outward whatever way its outline and its section run: by the sign of what it holds)
function closed(verts, faces) {
  let vol = 0;
  for (let i = 0; i < faces.length; i += 3) { const [a, b, c] = [faces[i] * 3, faces[i + 1] * 3, faces[i + 2] * 3], v = verts;
    vol += v[a] * (v[b + 1] * v[c + 2] - v[b + 2] * v[c + 1]) - v[a + 1] * (v[b] * v[c + 2] - v[b + 2] * v[c]) + v[a + 2] * (v[b] * v[c + 1] - v[b + 1] * v[c]); }
  if (vol < 0) for (let i = 0; i < faces.length; i += 3) [faces[i + 1], faces[i + 2]] = [faces[i + 2], faces[i + 1]];
  return { type: "mesh", verts, faces };
}
const quad = (F, a, b, c, d) => F.push(a, b, c, a, c, d);

export function ringed(pts, section) {
  const V = [], F = [], n = pts.length, m = section.length;
  for (const [d, y] of section) for (const [x, z] of inset(pts, d)) V.push(x, r4(y), z);
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) quad(F, j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i);
  return closed(V, F);
}
// (`lobes`: { n, by } -- its radius waved n times round by that share, or by(height 0..1); `rough`: (ring, side) -> a factor, a rock's)
export function turned(profile, { n = 32, turn = 0, lobes = null, rough = null, squeeze = 1 } = {}) {
  const V = [], F = [], y0 = profile[0][1], y1 = max(...profile.map((p) => p[1])), rings = [];
  profile.forEach(([r, y], j) => {
    if (r < 1e-4) { rings.push([V.length / 3]); V.push(0, r4(y), 0); return; }
    const by = lobes ? (typeof lobes.by === "function" ? lobes.by((y - y0) / (y1 - y0 || 1)) : lobes.by) : 0;
    rings.push(around(n, (a) => r * (1 - by + by * abs(cos(a * (lobes?.n ?? 0) / 2))) * (rough ? rough(j, Math.round(a / TAU * n) % n) : 1), turn).map(([x, z]) => { V.push(x, r4(y), r4(z * squeeze)); return V.length / 3 - 1; }));
  });
  const fan = (ring, y) => { if (ring.length === 1) return; const c = V.length / 3; V.push(0, r4(y), 0); ring.forEach((q, i) => F.push(c, q, ring[(i + 1) % n])); };
  for (let j = 0; j + 1 < rings.length; j++) { const A = rings[j], B = rings[j + 1];
    for (let i = 0; i < n; i++) { const k = (i + 1) % n; if (A.length === 1 && B.length === 1) break; if (A.length === 1) F.push(A[0], B[i], B[k]); else if (B.length === 1) F.push(A[i], B[0], A[k]); else quad(F, A[i], B[i], B[k], A[k]); } }
  fan(rings[0], profile[0][1]);   // (an open foot or top closed flat)
  const last = rings.at(-1); if (last.length > 1) { const c = V.length / 3; V.push(0, r4(profile.at(-1)[1]), 0); last.forEach((q, i) => F.push(c, last[(i + 1) % n], q)); }
  return closed(V, F);
}
export function cut(pts, z0, z1) {
  const V = [], F = [], n = pts.length, mx = pts.reduce((s, p) => s + p[0], 0) / n, my = pts.reduce((s, p) => s + p[1], 0) / n;
  for (const z of [z0, z1]) { for (const [x, y] of pts) V.push(r4(x), r4(y), r4(z)); V.push(r4(mx), r4(my), r4(z)); }
  for (let i = 0; i < n; i++) { const k = (i + 1) % n, o = n + 1; F.push(n, k, i, o + n, o + i, o + k); quad(F, i, k, o + k, o + i); }
  return closed(V, F);
}
