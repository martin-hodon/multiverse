// node code/tools/archgen/grounds.mjs ASSET [CELL] -> what a building covers, for grounds.py (which lays the ground round it), as JSON:
// { cell, x0, z0, nx, nz, mask: rows of runs, doors: [{ part, x, z, dx, dz, w, h, y }] } -- mask: every cell of the plan anything stands on or hangs over (runs: how many empty, how many full, ...);
// doors: its unglazed doorways at the ground, the middle of their front face, the way from back to front
import { load } from "../../../test/nodeenv.mjs";
const { archAssembly } = await load("code/js/arch/architecture.js");
const [name, c0] = process.argv.slice(2), cell = +(c0 ?? .5), asm = archAssembly(name, {}), P = asm.parts.filter((p) => p.kind !== "marker" && p.kind !== "base" && p.geometry?.position);
const base = asm.parts.find((p) => p.kind === "base")?.top ?? 0, T = [], doors = []; let lo = [1e9, 1e9], hi = [-1e9, -1e9];
for (const p of P) {
  const g = p.geometry, v = g.position, ix = g.index ?? [...Array(v.length / 3).keys()];
  for (const [a, X, Y, Z] of p.instances) {
    const c = Math.cos(a), s = Math.sin(a), at = (x, z) => [x * c + z * s + X, -x * s + z * c + Z];
    const Q = []; for (let i = 0; i < v.length; i += 3) { const q = at(v[i], v[i + 2]); Q.push(q); for (const k of [0, 1]) { if (q[k] < lo[k]) lo[k] = q[k]; if (q[k] > hi[k]) hi[k] = q[k]; } }
    for (let i = 0; i < ix.length; i += 3) T.push([Q[ix[i]], Q[ix[i + 1]], Q[ix[i + 2]]]);
    for (const d of g.doorways ?? []) {
      if (d.glass || d.sill) continue;
      const mid = (e) => { const m = [0, 1, 2].map((k) => (e[0][k] + e[1][k]) / 2); return [...at(m[0], m[2]), m[1] + Y]; }, f = mid(d.front), b = mid(d.back), l = Math.hypot(f[0] - b[0], f[1] - b[1]) || 1;
      if (f[2] - base < 1.5) doors.push({ part: p.name, x: f[0], z: f[1], dx: (f[0] - b[0]) / l, dz: (f[1] - b[1]) / l, t: l, y: f[2] - base, w: Math.hypot(...[0, 1, 2].map((k) => d.front[0][k] - d.front[1][k])), h: d.spring, crown: d.crown });
    }
  }
}
const x0 = Math.floor(lo[0] / cell) * cell, z0 = Math.floor(lo[1] / cell) * cell, nx = Math.ceil((hi[0] - x0) / cell) + 1, nz = Math.ceil((hi[1] - z0) / cell) + 1, M = new Uint8Array(nx * nz);
const put = (x, z) => { M[Math.min(nx - 1, Math.max(0, Math.floor((x - x0) / cell))) * nz + Math.min(nz - 1, Math.max(0, Math.floor((z - z0) / cell)))] = 1; };
for (const [a, b, c] of T) {
  const n = Math.max(1, Math.ceil(Math.max(Math.hypot(a[0] - b[0], a[1] - b[1]), Math.hypot(a[0] - c[0], a[1] - c[1]), Math.hypot(b[0] - c[0], b[1] - c[1])) / cell * 1.5)), flat = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-6;
  for (let i = 0; i <= n; i++) for (let j = 0; j <= (flat ? 0 : n - i); j++) put(a[0] + (b[0] - a[0]) * i / n + (c[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * i / n + (c[1] - a[1]) * j / n);
  if (flat) for (let i = 0; i <= n; i++) put(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n);
}
const rows = []; for (let i = 0; i < nx; i++) { const r = []; let v = 0, k = 0; for (let j = 0; j < nz; j++) { if (M[i * nz + j] === v) k++; else { r.push(k); v ^= 1; k = 1; } } r.push(k); rows.push(r); }
console.log(JSON.stringify({ cell, x0, z0, nx, nz, mask: rows, doors }));
