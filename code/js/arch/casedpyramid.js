// A CASED PYRAMID (a `cased-pyramid` part, 2026-12-29): the outside of a pyramid of stone, its CORE in courses stepping back
// and over it the smooth CASING wherever time has left it. A few numbers, instead of every block in the file:
//   `profile`  [y, half width] from the foot up, straight between
//   `courses`, `cell`, `depth`  how many courses, how long a block is, how thick the casing
//   `door`     [x0, x1, y0, y1]: cut through the north face (-z)
//   `casing`   what is left of it, the damage D being a slow wave over each face, -1 to 1 (`waves` [[along, up, phase], ...]):
//                `from`, `to`   [y, by D]: from this height up to that
//                `edge`         [share, by D]: so far out toward the corners (1: to them)
//                `faces`        these alone (0 north, 1 east, 2 south, 3 west); `over`: only where D is more
//                `gaps`         [[face, share, y], ...]: gone below y so far to either side of the face's middle
//   `seed`     the blocks' unevenness; `layer` "core" or "casing": which of the two this part is
// So a pyramid is two parts of one shell, each with a stone of its own.
import { rng } from "../base/rng.js";
const FACES = [(u, w) => [u, -w], (u, w) => [w, u], (u, w) => [-u, w], (u, w) => [-w, -u]];

const widthOf = (P) => (y) => {
  const i = Math.max(1, P.findIndex((p) => p[0] >= y)), [y0, w0] = P[i - 1], [y1, w1] = P[i];
  return w0 + (w1 - w0) * (y - y0) / (y1 - y0);
};
// is the casing still there, at the share u (-1 to 1) along face f and the height y?
const leftOf = ({ from = [-1, 0], to = [1e9, 0], edge = [2, 0], faces, over = -2, gaps = [], waves }) => (f, u, y) => {
  const D = waves.reduce((s, [a, b, p]) => s + Math.sin(a * u + b * y + p + f * 1.7), 0) / waves.length, at = ([v, by]) => v + by * D;
  return y >= at(from) && y <= at(to) && Math.abs(u) <= at(edge) && D > over && (!faces || faces.includes(f)) && !gaps.some(([g, s, h]) => g === f && Math.abs(u) < s && y < h);
};

// into the mesh `m`, its foot at y 0 and its middle at 0
export function casedPyramid(m, { profile, courses, cell, depth, door, casing, seed, layer }) {
  const R = rng(seed), hw = widthOf(profile), left = leftOf(casing), top = profile[profile.length - 1][0], core = layer !== "casing";
  for (let i = 0; i < courses; i++) {
    const y0 = top * i / courses, y1 = top * (i + 1) / courses, w0 = hw(y0), w1 = hw(y1), c0 = Math.max(.4, w0 - depth), c1 = Math.max(.3, w1 - depth), back0 = c0 - .2, back1 = c1 - .2;
    const n = Math.max(1, Math.round(2 * w0 / cell)), at = (k) => -1 + 2 * k / n;
    const cut = (f, a, b) => door && f === 0 && a * w0 < door[1] && b * w0 > door[0] && y1 > door[2] && y0 < door[3];
    // the course's cells, round all four faces: `q` how far out the core's block stands
    const ring = FACES.flatMap((_, f) => Array.from({ length: n }, (_, k) => {
      const a = at(k), b = at(k + 1), uneven = R() * .3 - .18, open = cut(f, a, b), cased = !open && left(f, (a + b) / 2, (y0 + y1) / 2);
      return { f, k, a, b, open, cased, q: open || cased ? c0 : c0 + uneven };
    }));
    ring.forEach(({ f, k, a, b, open, cased, q }, i) => {
      const quad = (...pts) => { const [p, r, s, t] = pts.map(([u, w, y]) => { const [x, z] = FACES[f](u, w); return m.vert(x, y, z); }); m.tri(p, s, r); m.tri(p, t, s); };
      const next = ring[(i + 1) % ring.length], inFace = (j) => j >= 0 && j < n && ring[f * n + j].cased;
      if (open) {                                                                  // (what of the cell is beside the door)
        if (!core) for (const [p, r] of [[a * w0, door[0]], [door[1], b * w0]]) if (r > p) quad([p, w0, y0], [r, w0, y0], [r * w1 / w0, w1, y1], [p * w1 / w0, w1, y1]);
      } else if (core) {
        quad([a * q, q, y0], [b * q, q, y0], [b * q, q, y1], [a * q, q, y1]); quad([a * q, q, y1], [b * q, q, y1], [b * c1, back1, y1], [a * c1, back1, y1]);
        if (!next.open && Math.abs(next.q - q) > .001) quad([b * q, q, y0], [b * next.q, next.q, y0], [b * next.q, next.q, y1], [b * q, q, y1]);   // (the step to the next block's face)
      } else if (cased) {
        quad([a * w0, w0, y0], [b * w0, w0, y0], [b * w1, w1, y1], [a * w1, w1, y1]);
        quad([a * w1, w1, y1], [b * w1, w1, y1], [b * w1, back1, y1], [a * w1, back1, y1]);
        if (k === 0 || k === n - 1) quad([b * w0, back0, y0], [a * w0, back0, y0], [a * w1, back1, y1], [b * w1, back1, y1]);   // (a corner's block, seen from behind where the next face's is gone)
        quad([b * w0, back0, y0], [b * w0, w0, y0], [a * w0, w0, y0], [a * w0, back0, y0]);
        const end = (u) => [[u * w0, back0, y0], [u * w0, w0, y0], [u * w1, w1, y1], [u * w1, back1, y1]];
        if (!inFace(k - 1)) quad(...end(a));
        if (!inFace(k + 1)) quad(...end(b).reverse());
      }
    });
  }
  return m;
}
