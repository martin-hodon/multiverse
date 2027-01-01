// GROUND IN KINDS (a `soils` part, 2026-12-29): one height map whose surface is earth here, rock there and grass elsewhere,
// cut along the outlines between them -- one surface, so nothing lies on anything. Instead of the cut triangles the file
// holds how far inside each kind a point is, on a lattice finer than the map:
//   `origin`, `cell`, `scale`, `heights`   as a terrain's (null: no ground)
//   `sub`      the lattice's steps to a cell (a power of two)
//   `inside`   fields over the lattice, rows as solids.py `packed` says them: metres inside, about, cut off a step or two either side of nought
//   `kinds`    [[name, field, from], ...]: this kind where the field is at least `from`, the first that holds; the last has a name alone
//   `coarsest` no triangle an outline runs through is longer than this
// A cell of one kind stays two triangles; one that an outline crosses is halved until the outline runs straight through it.
import { rowsOf, heightsOf } from "./solids.js";
const BENT = .4;   // (metres an outline may bend within a triangle before that is halved)
const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2];
// (cut once for all its kinds, each a part with its own copy of the ground: known by its text; the last KEPT stay)
const KEPT = 4, CUT = new Map();
const cut = (d) => {
  const key = JSON.stringify(d); let c = CUT.get(key);
  if (!c) { CUT.set(key, c = split(d)); if (CUT.size > KEPT) CUT.delete(CUT.keys().next().value); }
  return c;
};

// the triangles of the kind `layer`, into the mesh `m`
export function soils(m, ground, layer) {
  for (const P of cut(ground)[ground.kinds.findIndex(([n]) => n === layer)]) {
    const I = P.map((p) => m.vert(...p));
    for (let k = 2; k < I.length; k++) m.tri(I[0], I[k - 1], I[k]);
  }
  return m;
}

function split({ origin: [ox, oz], cell, scale = 1, heights, sub, inside, kinds, coarsest = 3.5 }) {
  const H = heightsOf(heights), F = inside.map(rowsOf), g = cell / sub, out = kinds.map(() => []), edges = kinds.slice(0, -1);
  // a corner: [its lattice's column, height, row] -- and there each kind's field, nought at its outline
  const over = (p) => edges.map(([, f, from]) => F[f][p[2]][p[0]] - from), kindOf = (v) => { const k = v.findIndex((x) => x >= 0); return k < 0 ? edges.length : k; };
  const place = ([i, y, j]) => [ox + i * g, y, oz + j * g];
  const nx = F[0][0].length, nz = F[0].length, K = new Uint8Array(nx * nz).fill(edges.length);
  for (let k = edges.length - 1; k >= 0; k--) { const [, f, from] = edges[k]; for (let w = 0; w < nz; w++) { const row = F[f][w], at = w * nx; for (let u = 0; u < nx; u++) if (row[u] >= from) K[at + u] = k; } }
  const oneKind = (i, j) => {   // (-1: an outline runs through the cell)
    const at = j * sub * nx + i * sub, k = K[at];
    for (let b = 0; b <= sub; b++) for (let a = 0; a <= sub; a++) if (K[at + b * nx + a] !== k) return -1;
    return k;
  };
  const clip = (poly, k, sign) => {   // (the crossing is reckoned from the same end whichever side asks: neighbours meet in one point)
    const res = [];
    poly.forEach((A, n) => {
      const B = poly[(n + 1) % poly.length], a = A.v[k] >= 0, b = B.v[k] >= 0;
      if (a === (sign > 0)) res.push(A);
      if (a !== b) { const [I, O] = a ? [A, B] : [B, A], t = I.v[k] / (I.v[k] - O.v[k]), at = (x, y) => x + (y - x) * t; res.push({ p: I.p.map((x, c) => at(x, O.p[c])), v: I.v.map((x, c) => (c === k ? 0 : at(x, O.v[c]))) }); }
    });
    return res.length > 2 ? res : [];
  };
  // a triangle `n` lattice steps long, in its kinds: [[kind, corners], ...]
  const whole = ([a, b, c], n) => {
    const at = a[2] * nx + a[0], s = ((b[2] - a[2]) * nx + b[0] - a[0]) / n, t = ((c[2] - a[2]) * nx + c[0] - a[0]) / n, k = K[at];
    for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) if (K[at + i * s + j * t] !== k) return -1;
    return k;
  };
  const parts = (T, n) => {
    const all = whole(T, n); if (all >= 0) return [[all, T]];
    if (n > 1) {
      const [a, b, c] = T, M = [mid(a, b), mid(b, c), mid(c, a)], v = T.map(over), w = M.map(over);
      const bent = n * g > coarsest || edges.some((_, k) => { const all = [...v, ...w].map((x) => x[k]); return Math.min(...all) < 0 && Math.max(...all) >= 0 && w.some((x, q) => Math.abs(x[k] - (v[q][k] + v[(q + 1) % 3][k]) / 2) > BENT); });
      if (bent) {
        const [ab, bc, ca] = M;
        return [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]].flatMap((t) => parts(t, n / 2));
      }
    }
    let rest = T.map((p) => ({ p, v: over(p) })); const got = [];
    edges.forEach((_, k) => { if (!rest.length) return; const q = clip(rest, k, 1); rest = clip(rest, k, -1); if (q.length) got.push([k, q.map((x) => x.p)]); });
    if (rest.length) got.push([edges.length, rest.map((x) => x.p)]);
    return got;
  };
  for (let j = 0; j < H.length - 1; j++) for (let i = 0; i < H[0].length - 1; i++) {
    const [a, b, c, d] = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([u, w]) => (H[j + w][i + u] === null ? null : [(i + u) * sub, H[j + w][i + u] * scale, (j + w) * sub]));
    if (!a || !b || !c || !d) continue;
    const two = Math.abs(a[1] - c[1]) <= Math.abs(b[1] - d[1]) ? [[a, c, b], [a, d, c]] : [[a, d, b], [b, d, c]], k = oneKind(i, j);   // (along the shorter diagonal, as terrain)
    for (const T of two) for (const [kind, P] of k < 0 ? parts(T, sub) : [[k, T]]) out[kind].push(P.map(place));
  }
  return out;
}
