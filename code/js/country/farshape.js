// A BUILDING FROM AFAR: its triangles with every corner moved to the middle of the `cell`-metre cube it lies in -- those
// that shrink to a line or a point gone, each that is left once -- flat-shaded, in its surface's one colour.
//   farShape([{ pos (9 numbers a triangle), tone [r, g, b] linear }], size, most) -> { pos, nor, col } (three corners a
//   triangle): the cubes a ninetieth of the building's size, or as much bigger as it takes to keep to `most` triangles
export function farShape(groups, size, most) {
  let cell = Math.max(.3, size / 90), out = cluster(groups, cell);
  for (let k = 0; k < 8 && out.pos.length / 9 > most; k++) out = cluster(groups, cell *= clampTo(Math.sqrt(out.pos.length / 9 / most), 1.12, 2));
  return out;
}
const clampTo = (v, a, b) => Math.max(a, Math.min(b, v));
function cluster(groups, cell) {
  const cells = new Map(), mid = [];   // (a cube's number; the sum of the corners in it, and how many)
  const cubeOf = (x, y, z) => {
    const k = (Math.floor(x / cell) + 2048) * 16777216 + (Math.floor(y / cell) + 2048) * 4096 + (Math.floor(z / cell) + 2048);
    let i = cells.get(k); if (i === undefined) { cells.set(k, i = mid.length / 4); mid.push(0, 0, 0, 0); }
    mid[i * 4] += x; mid[i * 4 + 1] += y; mid[i * 4 + 2] += z; mid[i * 4 + 3]++; return i;
  };
  const seen = new Set(), tris = [], tones = [];
  for (const { pos: P, tone } of groups) for (let t = 0; t + 8 < P.length; t += 9) {
    const a = cubeOf(P[t], P[t + 1], P[t + 2]), b = cubeOf(P[t + 3], P[t + 4], P[t + 5]), c = cubeOf(P[t + 6], P[t + 7], P[t + 8]);
    if (a === b || b === c || a === c) continue;
    const lo = Math.min(a, b, c), key = lo === a ? `${a},${b},${c}` : lo === b ? `${b},${c},${a}` : `${c},${a},${b}`;   // (its way round kept: a wall's two sides are two)
    if (seen.has(key)) continue; seen.add(key); tris.push(a, b, c); tones.push(tone);
  }
  const n = tris.length / 3, pos = new Float32Array(n * 9), nor = new Float32Array(n * 9), col = new Float32Array(n * 9);
  let o = 0;
  for (let t = 0; t < n; t++) {
    const p = [0, 1, 2].map((q) => { const i = tris[t * 3 + q] * 4; return [mid[i] / mid[i + 3], mid[i + 1] / mid[i + 3], mid[i + 2] / mid[i + 3]]; }), [A, B, C] = p;
    const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz);
    if (l < 1e-6) continue;
    for (const q of p) { pos.set(q, o); nor[o] = nx / l; nor[o + 1] = ny / l; nor[o + 2] = nz / l; col.set(tones[t], o); o += 3; }
  }
  return { pos: pos.slice(0, o), nor: nor.slice(0, o), col: col.slice(0, o) };
}
