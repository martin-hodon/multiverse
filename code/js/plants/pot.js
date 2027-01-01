// THE POT a houseplant stands in (2026-12-29): its shape, and how deep a point is in it -- so the plant can grow clear of
// it (flowers.js) and the check can see that it does (test/potcheck.mjs). r is its rim's radius, h its height, metres.

/** the outside from the foot up over the rolled rim and down inside to the soil: [[radius, height], ...]; and the soil's height */
export function potShape({ r = .1, h = .16 } = {}) {
  const soil = h * .86, outer = [[r * .66, 0], [r * .7, .004], [r * .92, h * .8], [r * 1.06, h * .82], [r * 1.08, h * .94], [r * 1.02, h]];
  return { soil, top: h, outer, inner: [[r * .93, h], [r * .9, soil]] };
}

const radiusAt = (line, y) => {
  for (let i = 1; i < line.length; i++) {
    const [[r0, y0], [r1, y1]] = [line[i - 1], line[i]];
    if (y >= Math.min(y0, y1) && y <= Math.max(y0, y1) && y0 !== y1) return r0 + (r1 - r0) * (y - y0) / (y1 - y0);
  }
  return y < line[0][1] ? line[0][0] : line.at(-1)[0];
};

/** how deep (x, y, z) is in the pot's wall, or in the soil in it (y from the floor the pot stands on): 0 outside both */
export function potDepth(shape, x, y, z) {
  if (y <= 0 || y >= shape.top) return 0;
  const r = Math.hypot(x, z), out = radiusAt(shape.outer, y) - r;
  if (out <= 0) return 0;
  if (y < shape.soil) return Math.min(out, r < shape.inner[1][0] ? shape.soil - y : shape.top - y);
  return Math.max(0, Math.min(out, r - radiusAt([...shape.inner].reverse(), y), shape.top - y));
}

/** the deepest that triangles from the mesh's index `from` on reach into the pot: { depth, at }; points on a net `step` apart */
export function potReach(shape, pos, idx, from = 0, step = .004) {
  let depth = 0, at = null;
  for (let t = from; t < idx.length; t += 3) {
    const [a, b, c] = [3 * idx[t], 3 * idx[t + 1], 3 * idx[t + 2]];
    if (Math.min(pos[a + 1], pos[b + 1], pos[c + 1]) >= shape.top) continue;
    const span = (i, j) => Math.hypot(pos[i] - pos[j], pos[i + 1] - pos[j + 1], pos[i + 2] - pos[j + 2]);
    const n = Math.max(1, Math.ceil(Math.max(span(a, b), span(b, c), span(c, a)) / step));
    for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) {
      const w = n - u - v, p = [0, 1, 2].map((k) => (pos[a + k] * u + pos[b + k] * v + pos[c + k] * w) / n), d = potDepth(shape, ...p);
      if (d > depth) { depth = d; at = p; }
    }
  }
  return { depth, at };
}
