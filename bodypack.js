// A DRESSED BODY'S LEVELS PACKED AS THE GPU TAKES THEM (2026-11-25): two interleaved float arrays a level -- its
// GEOMETRY (where a vertex is, its normal, its skin weights, the quills' uv) and its PAINT (colour, hair and wet masks,
// the three pattern slots) -- made where the body is dressed (bodyworker.js), so the main thread wraps them as they come
// (bodies.js geometry) instead of copying fourteen separate arrays into them and dropping those: a load dressed ~90 looks
// that way, ~250 MB made and thrown away while the town was being put up (the load's peak). Pure, no three.
//   GEO / PAINT: [attribute, the level's key, floats] in the buffer's order (bodies.js names the attributes by them)
export const GEO = [["position", "pos", 3], ["normal", "nor", 3], ["skinWeight", "skinWeight", 4], ["uv", "uv", 2]];
export const PAINT = [["color", "col", 3], ["hairMask", "hair", 1], ["wetMask", "wet", 1],
                      ["patId", "patId", 3], ["patKT", "patKT", 3], ["patP", "patP", 4], ["patQ", "patQ", 4], ["patR", "patR", 4]];
export const strideOf = (layout) => layout.reduce((s, l) => s + l[2], 0);
// a level's arrays (by the layout's keys; one missing: zeros) into one array, vertex by vertex
export function interleave(L, layout, nv) {
  const stride = strideOf(layout), data = new Float32Array(nv * stride);
  let off = 0;
  for (const [, key, n] of layout) {
    const src = L[key];
    if (src) for (let v = 0; v < nv; v++) for (let k = 0; k < n; k++) data[v * stride + off + k] = src[v * n + k];
    off += n;
  }
  return data;
}
// the bounding sphere of positions `stride` floats apart, as three's computeBoundingSphere makes it (the box's centre,
// the farthest vertex from it) -> [cx, cy, cz, r]
export function sphereOf(p, stride = 3) {
  let x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < p.length; i += stride) {
    const x = p[i], y = p[i + 1], z = p[i + 2];
    if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z;
  }
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, cz = (z0 + z1) / 2;
  let r2 = 0;
  for (let i = 0; i < p.length; i += stride) { const dx = p[i] - cx, dy = p[i + 1] - cy, dz = p[i + 2] - cz, d = dx * dx + dy * dy + dz * dz; if (d > r2) r2 = d; }
  return [cx, cy, cz, Math.sqrt(r2)];
}
// a dressed body B, each level packed: { geo, paint, skinIndex, index, sphere, packed: true } (its stats and the rest kept)
export function packBody(B) {
  B.lods = B.lods.map((L) => {
    const nv = L.pos.length / 3;
    return { packed: true, geo: interleave(L, GEO, nv), paint: interleave(L, PAINT, nv), skinIndex: L.skinIndex, index: L.index, sphere: sphereOf(L.pos) };
  });
  return B;
}
