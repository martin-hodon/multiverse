// A SURFACE LAID ON A TILE'S GROUND: triangles drawn in (x, z) cut along the ground's own triangles, so that every piece lies
// in the plane of the one under it: no ground shows through, whatever the size of the tile's cells, and at the tile's
// border it ends exactly where the next tile's goes on. Three-free (tiles.js).
//   const lay = drape(grid)                       grid: { n, d, x0, z0, corners(i, j) -> the cell's two triangles, each three [x, y, z], or null }
//   lay([[x, z, ...a] x 3], lift, put)            put([[x, y, z, ...a], ...]): each piece, convex, its extra numbers carried over

// a polygon kept where side(point) >= 0
function cut(P, side) {
  const out = [];
  for (let i = 0; i < P.length; i++) {
    const p = P[i], q = P[(i + 1) % P.length], a = side(p), b = side(q);
    if (a >= 0) out.push(p);
    if ((a > 0 && b < 0) || (a < 0 && b > 0)) { const t = a / (a - b); out.push(p.map((v, k) => v + (q[k] - v) * t)); }
  }
  return out;
}

export function drape({ n, d, x0, z0, corners }) {
  const cell = (v) => Math.max(0, Math.min(n - 1, Math.floor(v / d)));
  return (tri, lift, put) => {
    const xs = tri.map((p) => p[0]), zs = tri.map((p) => p[1]);
    if (Math.max(...xs) <= x0 || Math.min(...xs) >= x0 + n * d || Math.max(...zs) <= z0 || Math.min(...zs) >= z0 + n * d) return;
    for (let j = cell(Math.min(...zs) - z0); j <= cell(Math.max(...zs) - z0); j++) for (let i = cell(Math.min(...xs) - x0); i <= cell(Math.max(...xs) - x0); i++) for (const [a, b, c] of corners(i, j) ?? []) {
      let P = tri; const turn = Math.sign((b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0]));
      for (const [p, q] of [[a, b], [b, c], [c, a]]) if (P.length > 2) P = cut(P, (v) => turn * ((q[0] - p[0]) * (v[1] - p[2]) - (q[2] - p[2]) * (v[0] - p[0])));
      if (P.length < 3) continue;
      const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], D = e[0] * f[2] - e[2] * f[0];
      const sx = (e[1] * f[2] - e[2] * f[1]) / D, sz = (e[0] * f[1] - e[1] * f[0]) / D;   // (the plane's rise along x and z)
      put(P.map(([x, z, ...more]) => [x, a[1] + (x - a[0]) * sx + (z - a[2]) * sz + lift, z, ...more]));
    }
  };
}
