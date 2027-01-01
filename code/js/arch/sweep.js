// THE SWEEP (2026-11-02): a cross-section carried along a curve -- a bench snaking along a terrace's edge, the coping of a
// curved wall, a kerb, a handrail, a viaduct's battered wall, the crest of a park wall. What `loft` cannot do (its rings
// stand square to one straight axis) and `range` will not (its band is a folding line of straight walls).
//
//   path     [[x, z] | [x, y, z], ...]: where the profile's origin runs (y 0 when not given), smoothed on a Catmull-Rom curve
//            through its points (`closed`: a loop), then laid out every `step` metres of its own length
//   profile  [[u, v], ...]: a closed outline across the path, u to the RIGHT of the way it runs, v up. It is kept upright
//            (it never banks), and widened at a bend by its mitre, so the section across stays the profile
//   wave     { amp, length, phase }: the path swung to its right and left, amp * sin(2 pi s / length + phase) along its own
//            length s -- the concave and convex bays of a serpentine bench -- before the rings are set square to the result
//   round    true: the profile's corners smoothed (shared vertices); else each of its edges is a flat face along the curve
//   caps     the two ends closed (not on a loop; default true)
//   sharp    true: the path taken as a polyline (its corners kept, mitred), not smoothed into a curve
//   pitch    true: the profile square to the path in 3D -- tipped up and down with it, not kept upright -- so a tube that
//            climbs keeps its round section and its ends are cut square to it (the Atomium's tubes, 2026-12-22); v is then
//            "up" square to the path, u still level and to its right
//   scale    [[y, k], ...]: the profile scaled by k about its origin, k read off this table (linear between its rows,
//            held past its ends) at each ring's own height y -- a section that shrinks as it rises: the Gateway Arch's
//            triangle, 54 ft a side at the feet and 17 ft at the crown, its area in proportion to the height (2026-12-22)
//            or { helix: { r: [first, last], y: [first, last], turns, from (degrees from +z toward +x) } }: a ramp winding
//            up round the axis, u outward (the New York Guggenheim's, 2026-12-29)
import { earClip } from "./build.js";

const HELIX_KNOTS = 16;   // (a turn)
export function pathPoints(path) {
  if (!path.helix) return path;
  const { r, y, turns, from = 0 } = path.helix, n = Math.max(2, Math.ceil(Math.abs(turns) * HELIX_KNOTS));
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n, q = from * Math.PI / 180 + 2 * Math.PI * turns * t, R = r[0] + (r[1] - r[0]) * t;
    return [R * Math.sin(q), y[0] + (y[1] - y[0]) * t, R * Math.cos(q)];
  });
}

const crPoint = (p0, p1, p2, p3, t) => p1.map((_, k) => .5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t * t * t));

// the path as a dense polyline on its spline, then laid out at a uniform step along its length
export function sweepPath(path, { closed = false, step = .5, sharp = false } = {}) {
  const q = path.map((p) => (p.length === 2 ? [p[0], 0, p[1]] : [p[0], p[1], p[2]]));
  if (q.length < 2) throw new Error("a sweep's path has two points at least");
  // (`sharp`, 2026-12-22: the path is its polyline, not a curve -- every point a corner kept, each span cut every `step`:
  //  a square tower's battered shell, a ramp wound round a square core with its landings flat at the corners)
  if (sharp) {
    const out = [], spans = closed ? q.length : q.length - 1;
    let s = 0;
    for (let i = 0; i < spans; i++) {
      const a = q[i], b = q[(i + 1) % q.length], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), k = Math.max(1, Math.ceil(L / step - 1e-9));
      for (let j = 0; j < k; j++) out.push({ p: a.map((v, c) => v + (b[c] - v) * j / k), s: s + L * j / k });
      s += L;
    }
    if (!closed) out.push({ p: q[q.length - 1], s });
    return { pts: out, length: s };
  }
  const n = q.length, at = (i) => (closed ? q[(i + n) % n] : q[Math.max(0, Math.min(n - 1, i))]), dense = [];
  const spans = closed ? n : n - 1, K = 12;
  for (let i = 0; i < spans; i++) for (let j = 0; j < K; j++) dense.push(crPoint(at(i - 1), at(i), at(i + 1), at(i + 2), j / K));
  dense.push(closed ? dense[0] : q[n - 1]);
  const len = [0];
  for (let i = 1; i < dense.length; i++) len.push(len[i - 1] + Math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1], dense[i][2] - dense[i - 1][2]));
  const L = len[len.length - 1], N = Math.max(1, Math.round(L / step)), out = [];
  for (let k = 0, j = 0; k <= N; k++) {
    if (closed && k === N) break;
    const s = L * k / N;
    while (j + 1 < len.length - 1 && len[j + 1] < s) j++;
    const f = len[j + 1] > len[j] ? (s - len[j]) / (len[j + 1] - len[j]) : 0;
    out.push({ p: dense[j].map((v, c) => v + (dense[j + 1][c] - v) * f), s });
  }
  return { pts: out, length: L };
}

// the right-hand normal (in plan) at each point of a polyline, mitred: its length is 1 / cos of half the bend
function normals(P, closed) {
  const n = P.length, seg = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = P[i], b = P[(i + 1) % n], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz) || 1;
    seg.push([-dz / l, dx / l]);
  }
  // a plumb path (no run in plan anywhere) has no plan normal: lay its profile's u along +x, not on a point
  if (seg.length && seg.every((s) => !s[0] && !s[1])) return P.map(() => [1, 0]);
  return P.map((_, i) => {
    const s0 = closed ? seg[(i - 1 + n) % n] : seg[Math.max(0, i - 1)], s1 = closed ? seg[i % n] : seg[Math.min(seg.length - 1, i)];
    const mx = s0[0] + s1[0], mz = s0[1] + s1[1], ml = Math.hypot(mx, mz) || 1, ux = mx / ml, uz = mz / ml;
    const c = Math.max(.35, ux * s1[0] + uz * s1[1]);
    return [ux / c, uz / c];
  });
}

export function sweepScale(table, y) {
  if (!table || !table.length) return 1;
  if (y <= table[0][0]) return table[0][1];
  for (let i = 1; i < table.length; i++) if (y <= table[i][0]) { const [y0, k0] = table[i - 1], [y1, k1] = table[i]; return k0 + (k1 - k0) * (y - y0) / ((y1 - y0) || 1); }
  return table[table.length - 1][1];
}

export function sweepMesh(m, { path, profile, closed = false, step = .5, wave = null, round = false, caps = true, pitch = false, scale = null, sharp = false }) {
  const { pts } = sweepPath(path, { closed, sharp, step: wave ? Math.min(step, wave.length / 12) : step });
  let P = pts.map((q) => q.p);
  if (wave && wave.amp) {
    const N0 = normals(P, closed), w = (s) => wave.amp * Math.sin(2 * Math.PI * s / wave.length + (wave.phase ?? 0));
    P = pts.map((q, i) => { const d = w(q.s), l = Math.hypot(...N0[i]) || 1; return [q.p[0] + N0[i][0] / l * d, q.p[1], q.p[2] + N0[i][1] / l * d]; });
  }
  const N = normals(P, closed);
  // the profile counter-clockwise in (u, v) -- u right, v up -- so its faces point out
  let prof = profile.map(([u, v]) => [u, v]);
  const area = prof.reduce((s, p, i) => { const q = prof[(i + 1) % prof.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0);
  if (area < 0) prof = prof.reverse();
  const np = prof.length, rings = P.length, rings0 = rings;
  // (pitch: v along the up square to the path's own tangent and its level right-hand normal)
  const UP = pitch ? P.map((p, i) => {
    const a = P[closed ? (i - 1 + rings0) % rings0 : Math.max(0, i - 1)], b = P[closed ? (i + 1) % rings0 : Math.min(rings0 - 1, i + 1)];
    const t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], nl = Math.hypot(N[i][0], N[i][1]) || 1, r = [N[i][0] / nl, 0, N[i][1] / nl];
    const up = [r[1] * t[2] - r[2] * t[1], r[2] * t[0] - r[0] * t[2], r[0] * t[1] - r[1] * t[0]], l = Math.hypot(...up) || 1;
    return up.map((q) => q / l);
  }) : null;
  const K = scale ? P.map((p) => sweepScale(scale, p[1])) : null, uv = (i, k) => (K ? [prof[k][0] * K[i], prof[k][1] * K[i]] : prof[k]);
  const at = pitch ? (i, k) => { const [u, v] = uv(i, k), p = P[i], nn = N[i], w = UP[i]; return [p[0] + nn[0] * u + w[0] * v, p[1] + w[1] * v, p[2] + nn[1] * u + w[2] * v]; }
                   : (i, k) => { const [u, v] = uv(i, k), p = P[i], nn = N[i]; return [p[0] + nn[0] * u, p[1] + v, p[2] + nn[1] * u]; };
  // along the path: a quad per profile edge per span. Viewed along the way the path runs, u to the right and v up is a
  // left-handed frame, so a counter-clockwise profile's edge (k -> k+1) faces out with the rings taken (i+1, i)
  const spans = closed ? rings : rings - 1;
  if (round) {
    const V = P.map((_, i) => prof.map((_, k) => m.vert(...at(i, k))));
    for (let i = 0; i < spans; i++) { const i2 = (i + 1) % rings; for (let k = 0; k < np; k++) { const k2 = (k + 1) % np; m.quad(V[i2][k], V[i2][k2], V[i][k2], V[i][k]); } }
  } else {
    for (let k = 0; k < np; k++) {
      const k2 = (k + 1) % np, A = P.map((_, i) => m.vert(...at(i, k))), B = P.map((_, i) => m.vert(...at(i, k2)));
      for (let i = 0; i < spans; i++) { const i2 = (i + 1) % rings; m.quad(A[i2], B[i2], B[i], A[i]); }
    }
  }
  if (caps && !closed) {
    // (each ear counter-clockwise in (u, v) first; the start cap then faces back along the path, the end cap on along it)
    const tris = earClip(prof, prof.map((_, k) => k)).map(([a, b, c]) => {
      const A = prof[a], B = prof[b], C = prof[c];
      return (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) > 0 ? [a, b, c] : [a, c, b];
    });
    for (const [i, end] of [[0, false], [rings - 1, true]]) {
      const V = prof.map((_, k) => m.vert(...at(i, k)));
      for (const [a, b, c] of tris) (end ? m.tri(V[c], V[b], V[a]) : m.tri(V[a], V[b], V[c]));
    }
  }
  return m;
}
