// A WALL OF UNCUT STONES (an `uncut-stones` part, 2026-12-29): the ishigaki under a Japanese castle -- boulders fitted face
// to face, no two alike. Each face is strewn with points in loose rows and cut into the cells nearest to each (Voronoi, a
// joint lying flatter than it stands), every cell a stone that bulges out of the wall, tilted a little its own way.
//   `faces`   [[a, b, c, d], ...]: a face's corners [x, y, z] -- its foot from a to b, its top from c back to d --
//             counter-clockwise seen from outside
//   `size`    a stone's height, about; `bulge` how far one stands out at the most (metres)
//   `seed`, `tones`, `tone`   the stones dealt out to that many parts, each of a colour of its own; this one's number
import { rng } from "../base/rng.js";
const WIDE = [.4, .55, .8, 1.05, 1.4, 1.85], ROOM = [1.7, 1.2], FLAT = 1.5, LEAST = .02, JOINT = .035, EDGE = .13, BED = -.06;   // (widths to a size; the most a cell reaches; how much flatter its joints lie; the smallest, m2; metres)
const sub = (a, b) => a.map((v, k) => v - b[k]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a) => { const l = Math.sqrt(dot(a, a)); return a.map((v) => v / l); };

// the part of a polygon where x nx + y ny <= d
function clip(P, nx, ny, d) {
  const out = [];
  P.forEach(([a, b], i) => {
    const [c, e] = P[(i + 1) % P.length], s = a * nx + b * ny - d, t = c * nx + e * ny - d;
    if (s <= 0) out.push([a, b]);
    if (s * t < 0) { const k = s / (s - t); out.push([a + (c - a) * k, b + (e - b) * k]); }
  });
  return out;
}
const area = (P) => P.reduce((s, [a, b], i) => { const [c, d] = P[(i + 1) % P.length]; return s + a * d - c * b; }, 0) / 2;

// a face `Q` (its corners [u, v] in its own plane) cut into stones
function cells(Q, size, R) {
  const between = (a, b) => a + (b - a) * R(), top = Math.max(Q[2][1], Q[3][1]), lo = Math.min(...Q.map((q) => q[0])), hi = Math.max(...Q.map((q) => q[0])), S = [], near = new Map(), at = (i, j) => i * 4096 + j;
  for (let v = 0; v < top + .3;) {
    const h = size * between(.5, 1.05);
    for (let u = lo - R(); u < hi + 1;) { const w = size * WIDE[Math.floor(R() * WIDE.length)]; S.push([u + w / 2, v + h * between(.25, .75)]); u += w; }
    v += h;
  }
  S.forEach(([a, b], i) => { const k = at(Math.floor(a / 2), Math.floor(b / 2)); near.has(k) ? near.get(k).push(i) : near.set(k, [i]); });
  return S.map(([a, b], i) => {
    const [x, y] = ROOM; let P = [[a - x, b - y], [a + x, b - y], [a + x, b + y], [a - x, b + y]];
    for (let I = -1; I < 2; I++) for (let J = -1; J < 2; J++) for (const j of near.get(at(Math.floor(a / 2) + I, Math.floor(b / 2) + J)) ?? []) {
      if (j === i || !P.length) continue;
      const [c, d] = S[j], nx = c - a, ny = (d - b) * FLAT; P = clip(P, nx, ny, (nx * (a + c) + ny * (b + d)) / 2);
    }
    Q.forEach(([a, b], k) => { const [c, d] = Q[(k + 1) % 4], nx = d - b, ny = a - c; P = clip(P, nx, ny, nx * a + ny * b); });
    return P;
  }).filter((P) => P.length > 2 && area(P) > LEAST);
}

export function uncutStones(m, { faces, size = .95, bulge = .13, seed = 1, tones = 1, tone = 0 }) {
  faces.forEach((C, f) => {
    const R = rng(seed * 101 + f), [a, b, , d] = C, U = unit(sub(b, a)), N = unit(cross(U, sub(d, a))), V = cross(N, U), Q = C.map((p) => { const q = sub(p, a); return [dot(q, U), dot(q, V)]; });
    const P3 = (u, v, o) => a.map((x, k) => x + U[k] * u + V[k] * v + N[k] * o);
    for (const P of cells(Q, size, R)) {
      const n = P.length, [cu, cv] = [0, 1].map((k) => P.reduce((s, p) => s + p[k], 0) / n), r = Math.min(...P.map(([u, v]) => Math.hypot(u - cu, v - cv)));
      const out = Math.min(bulge, r * .4) * (.6 + .75 * R()), tu = .18 * R() - .09, tv = .18 * R() - .09, mine = Math.floor(R() * tones) === tone;
      if (!mine) continue;
      // (three rings: bedded in the wall, at the joint, and in from it on the stone's own face; closed at both ends)
      const ring = (k, o) => P.map(([u, v]) => m.vert(...P3(cu + (u - cu) * k, cv + (v - cv) * k, o + (o > 0 ? tu * (u - cu) + tv * (v - cv) : 0))));
      const at = Math.max(r, .05), k1 = 1 - Math.min(JOINT, r * .2) / at, L = [ring(k1, BED), ring(k1, out * .45), ring(1 - Math.min(EDGE, r * .42) / at, out)];
      for (let j = 0; j < 2; j++) for (let i = 0; i < n; i++) { const e = (i + 1) % n; m.tri(L[j][i], L[j][e], L[j + 1][e]); m.tri(L[j][i], L[j + 1][e], L[j + 1][i]); }
      for (let i = 2; i < n; i++) { m.tri(L[2][0], L[2][i - 1], L[2][i]); m.tri(L[0][0], L[0][i], L[0][i - 1]); }
    }
  });
  return m;
}
