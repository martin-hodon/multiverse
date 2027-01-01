// WHERE THE TRAVELLER ARRIVES: a spot on dry open ground the world's monument is seen well from -- far enough off for all of it,
// near enough to be large, its front to the eye, nothing in between.
//   firstView({ at: {x, z, hx, hz, top}, ways, groundH, free(x, z), things }) -> { x, z, yaw, pitch } or null
//     at      the monument: its middle, its half sizes, its highest point (world y)
//     ways    the roads' points [[x, z], ...]: liked best to stand on
//     free    may one stand there (dry, no wall, inside the world)?
//     things  [{ x, z, r }]: what would stand in the picture -- crowns, other buildings
const EYE = 1.7, WAY_NEAR = 3;
const RAYS = [-.8, -.4, 0, .4, .8];   // across the monument's width

export function firstView({ at, ways = [], groundH, free, things = [] }) {
  const half = Math.max(at.hx, at.hz), tall = at.top - groundH(at.x, at.z), want = Math.max(28, half * 1.5 + tall * 1.2);   // m from its middle
  const spots = [];
  for (const k of [1, 1.25, .85, 1.5]) for (let a = 0; a < 48; a++) { const q = a / 48 * Math.PI * 2; spots.push({ x: at.x + Math.sin(q) * want * k, z: at.z + Math.cos(q) * want * k, way: false }); }
  for (const [x, z] of ways) { const d = Math.hypot(x - at.x, z - at.z); if (d > want * .7 && d < want * 1.7) spots.push({ x, z, way: true }); }
  let best = null;
  for (const s of spots) {
    if (Math.abs(s.x - at.x) < at.hx + 4 && Math.abs(s.z - at.z) < at.hz + 4 || !free(s.x, s.z)) continue;
    const eye = groundH(s.x, s.z) + EYE, dx = at.x - s.x, dz = at.z - s.z, d = Math.hypot(dx, dz), nx = -dz / d, nz = dx / d;
    let seen = 0;
    for (const r of RAYS) {
      const tx = at.x + nx * half * r, tz = at.z + nz * half * r, lx = tx - s.x, lz = tz - s.z, l = Math.hypot(lx, lz), n = Math.ceil(l / 4);
      let open = true;   // (the land under the look at its lower third)
      for (let i = 1; i < n && open; i++) { const t = i / n, x = s.x + lx * t, z = s.z + lz * t; if (l * (1 - t) < half) break; open = groundH(x, z) < eye + (at.top - tall * .67 - eye) * t; }
      if (open) open = !things.some((q) => { const t = ((q.x - s.x) * lx + (q.z - s.z) * lz) / (l * l); return t > 0 && t < 1 && Math.hypot(s.x + lx * t - q.x, s.z + lz * t - q.z) < q.r; });
      if (open) seen++;
    }
    const front = dz < 0 ? -dz / d : 0;   // (a landmark's front looks to +z)
    const crowd = things.filter((q) => { const x = q.x - s.x, z = q.z - s.z, t = (x * dx + z * dz) / d; return t > 0 && t < 16 && Math.abs(x * nx + z * nz) < t * .7 + q.r; }).length;   // (what stands close before the eye)
    const score = -crowd * .7 + seen / RAYS.length * 4 + front * 1.6 - Math.abs(d / want - 1.1) + (s.way || ways.some(([x, z]) => Math.hypot(x - s.x, z - s.z) < WAY_NEAR) ? .5 : 0) + Math.min(1, Math.max(-1, (eye - EYE - groundH(at.x, at.z)) / 10)) * .4;
    if (!best || score > best.score) best = { ...s, score, yaw: Math.atan2(-dx, -dz), pitch: Math.min(.3, Math.atan2(at.top - tall * .5 - eye, d) * .8) };
  }
  return best;
}
