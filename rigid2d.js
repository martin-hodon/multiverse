// RIGID BODIES ON THE GROUND PLANE (2026-11-30, out of driving.js createTraffic): the cars' and the street props' contacts
// -- a car a box (centre x, z; yaw; half-length L about an offset cx along it, half-width W), a prop a disc (x, z, r) --
// and the impulse that parts two bodies. Pure: no three, no state; driving.js steps the bodies, build/drivecheck.mjs
// checks it in node. (The arithmetic is driving.js's own, moved whole: the drive check prints the same numbers.)
//
// The engine's yaw: forward is (cos, -sin), the right side (sin, cos); turning by +w moves a point at r by w * (r.z, -r.x).
export const fwd = (c) => [Math.cos(c.yaw), -Math.sin(c.yaw)], side = (c) => [Math.sin(c.yaw), Math.cos(c.yaw)];
// what an immovable body (a lane car, a remote one) weighs in an impulse: its own velocity is read, never written
export const FIXED_MASS = 1e9, FIXED_I = 1e12;
const RING = [[1, 1], [1, 0], [1, -1], [0, -1], [-1, -1], [-1, 0], [-1, 1], [0, 1]];

// the box's outline: corners and side middles, in the world
export const corners = (c) => {
  const [fx, fz] = fwd(c), [sx, sz] = side(c), ox = c.x + fx * c.cx, oz = c.z + fz * c.cx, out = [];
  for (const [a, b] of RING) out.push([ox + fx * c.L * a + sx * c.W * b, oz + fz * c.L * a + sz * c.W * b]);
  return out;
};
// an impulse j along n (unit, x/z) at the point p, on body a (and -j on b, if any); aFixed / bFixed: that body is
// immovable (FIXED_MASS, FIXED_I) and left as it is. Returns the closing speed it stopped (0: parting already).
export function impulse(a, b, n, p, e, aFixed = false, bFixed = false) {
  const ma = aFixed ? FIXED_MASS : a.mass, Ia = aFixed ? FIXED_I : a.I, mb = b && (bFixed ? FIXED_MASS : b.mass), Ib = b && (bFixed ? FIXED_I : b.I);
  const rax = p[0] - a.x, raz = p[1] - a.z, rbx = b ? p[0] - b.x : 0, rbz = b ? p[1] - b.z : 0;
  const vax = a.vx + a.w * raz, vaz = a.vz - a.w * rax;
  const vbx = b ? b.vx + b.w * rbz : 0, vbz = b ? b.vz - b.w * rbx : 0;
  const vn = (vax - vbx) * n[0] + (vaz - vbz) * n[1];
  if (vn >= 0) return 0;   // (parting already)
  const ca = raz * n[0] - rax * n[1], cb = rbz * n[0] - rbx * n[1];   // (r x n, in the sense w turns)
  const inv = 1 / ma + ca * ca / Ia + (b ? 1 / mb + cb * cb / Ib : 0);
  const j = -(1 + e) * vn / inv;
  if (!aFixed) { a.vx += j * n[0] / ma; a.vz += j * n[1] / ma; a.w += j * ca / Ia; }
  if (b && !bFixed) { b.vx -= j * n[0] / mb; b.vz -= j * n[1] / mb; b.w -= j * cb / Ib; }
  return -vn;
}
// a point inside a car's box
const inside = (p, c, f, s) => { const dx = p[0] - c.x - f[0] * c.cx, dz = p[1] - c.z - f[1] * c.cx;
  return Math.abs(dx * f[0] + dz * f[1]) < c.L && Math.abs(dx * s[0] + dz * s[1]) < c.W; };
// box against box (separating axes): the normal from b to a, the depth, and a contact point -- or null
export function boxes(a, b) {
  const A = corners(a), B = corners(b), fa = fwd(a), sa = side(a), fb = fwd(b), sb = side(b);
  let best = null;
  for (const ax of [fa, sa, fb, sb]) {
    let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (const p of A) { const d = p[0] * ax[0] + p[1] * ax[1]; a0 = Math.min(a0, d); a1 = Math.max(a1, d); }
    for (const p of B) { const d = p[0] * ax[0] + p[1] * ax[1]; b0 = Math.min(b0, d); b1 = Math.max(b1, d); }
    const o = Math.min(a1 - b0, b1 - a0);
    if (o <= 0) return null;
    if (!best || o < best.depth) best = { depth: o, n: a1 - b0 < b1 - a0 ? [-ax[0], -ax[1]] : ax };
  }
  // the contact: the mean of the outline points inside the other box (in A's order then B's, as the sum always ran)
  let n = 0, sx = 0, sz = 0;
  for (const p of A) if (inside(p, b, fb, sb)) { n++; sx += p[0]; sz += p[1]; }
  for (const p of B) if (inside(p, a, fa, sa)) { n++; sx += p[0]; sz += p[1]; }
  best.p = n ? [sx / n, sz / n] : [(a.x + b.x) / 2, (a.z + b.z) / 2];
  return best;
}
// a car against a prop's disc: the normal from the car to the prop, the depth, the contact -- or null
export function boxDisc(c, p) {
  const [fx, fz] = fwd(c), [sx, sz] = side(c), dx = p.x - c.x - fx * c.cx, dz = p.z - c.z - fz * c.cx;
  const lf = Math.max(-c.L, Math.min(c.L, dx * fx + dz * fz)), ls = Math.max(-c.W, Math.min(c.W, dx * sx + dz * sz));
  const qx = c.x + fx * (c.cx + lf) + sx * ls, qz = c.z + fz * (c.cx + lf) + sz * ls, ex = p.x - qx, ez = p.z - qz, d = Math.hypot(ex, ez);
  if (d >= p.r) return null;
  return d > 1e-4 ? { n: [ex / d, ez / d], depth: p.r - d, p: [qx, qz] } : { n: fwd(c), depth: p.r, p: [qx, qz] };
}
