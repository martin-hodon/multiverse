// AN INSCRIPTION (an `inscription` part, 2026-12-29): the signs down the four faces of an obelisk's shaft, drawn here from
// a few numbers instead of being kept piece by piece in every obelisk's file. The signs are drawn, not copied: they do not
// read.
//   `foot`, `head`  the shaft's width at its foot and under its point; `height` from the one to the other
//   `columns`       of signs a face, each between two lines; `from` how high above the foot they begin
//   `seed`          which signs, in what order
// SIGNS: each its height (in widths of its column) and its convex pieces, x -.5 to .5 across the column, y up.
import { rng } from "../base/rng.js";
const PI = Math.PI, OUT = .012;                                                    // (how far they stand off the stone)
const pairs = (L, f) => L.slice(1).map((b, i) => f(L[i], b));
const arc = (cx, cy, r, from = 0, to = 2 * PI, n = 12, k = 1) => Array.from({ length: to - from > 6 ? n : n + 1 }, (_, i) => { const a = from + (to - from) * i / n; return [cx + r * k * Math.cos(a), cy + r * Math.sin(a)]; });
const bar = (x0, y0, x1, y1, t = .05) => { const l = Math.hypot(x1 - x0, y1 - y0), a = (y1 - y0) / l * t, b = (x1 - x0) / l * t; return [[x0 - a, y0 + b], [x0 + a, y0 - b], [x1 + a, y1 - b], [x1 - a, y1 + b]]; };
const line = (pts, t) => pairs(pts, (a, b) => bar(...a, ...b, t));
const SIGNS = [
  [.62, [arc(0, .3, .27)]],                                                        // the sun
  [.3, line(Array.from({ length: 7 }, (_, i) => [-.42 + .14 * i, .08 + .14 * (i % 2)]), .035)],   // water
  [.95, [[[-.06, 0], [.06, 0], [.16, .5], [.1, .88], [-.02, .92], [-.12, .5]]]],   // a reed
  [.95, [bar(0, 0, 0, .5, .055), bar(-.25, .48, .25, .48), ...line([...arc(0, .7, .19, -PI / 2, 1.5 * PI, 10, .75), [0, .51]], .04)]],   // the ankh
  [1, [[[-.3, .1], [.05, .22], [.25, .62], [.1, .85], [-.1, .7]], arc(.08, .84, .13), [[.18, .88], [.33, .78], [.18, .78]], bar(-.05, 0, 0, .25, .03), bar(-.12, .02, .2, .02, .03), [[-.3, .1], [-.42, -.02], [-.2, .15]]]],   // a falcon
  [.42, [[[-.4, .2], [-.1, .34], [.2, .32], [.42, .2], [.1, .1], [-.15, .1]], bar(-.05, .1, -.12, 0, .03)]],   // an eye
  [.32, [arc(0, .28, .4, PI, 2 * PI, 10)]],                                        // a basket
  [.55, line([[.1, .5], [-.34, .5], [-.34, .03], [.34, .03], [.34, .5]], .04)],    // a house
  [.5, [arc(0, .24, .2, 0, 2 * PI, 12, .85), arc(0, .44, .1), ...[-1, 1].flatMap((s) => [0, .1].map((d) => bar(s * .12, .2 + d, s * .34, .14 + 1.6 * d, .025)))]],   // a scarab
  [.36, [...line([[-.42, .12], [-.1, .1], [.15, .22], [.4, .1]], .048), bar(-.42, .12, -.46, .28)]],   // a snake
  [.85, [bar(0, 0, 0, .6, .04), [[-.2, .55], [.2, .55], [.26, .8], [0, .72], [-.26, .8]]]],   // a papyrus stem
];
const area = (P) => P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0);

// into the mesh `m`, the shaft's foot at y 0 and its middle at 0
export function inscribe(m, { foot, head, height, columns, from, seed }) {
  const R = rng(seed), wide = (v) => foot + (head - foot) * v / height, half = wide(height / 2), w = .56 / columns * half * (columns === 1 ? 1.25 : 1.3);
  for (let f = 0; f < 4; f++) {
    const c = Math.cos(f * PI / 2), s = Math.sin(f * PI / 2);
    const flat = (P) => {
      const ix = (area(P) > 0 ? P : [...P].reverse()).map(([u, v]) => { const d = wide(v) / 2 + OUT; return m.vert(u * c + d * s, v, d * c - u * s); });
      for (let i = 1; i + 1 < ix.length; i++) m.tri(ix[0], ix[i], ix[i + 1]);
    };
    for (let k = 0; k < columns; k++) {
      const u0 = (k - (columns - 1) / 2) * w * 1.12;
      for (const e of [-1, 1]) flat(bar(u0 + e * w * .54, from + .3, u0 + e * w * .432, height - .2 * foot, .018 * Math.sqrt(foot)));
      for (let v = height - .35 * foot; v > from + .6 + w;) {
        const [h, pieces] = SIGNS[Math.floor(R() * SIGNS.length)], size = w * .82 * Math.sqrt(wide(v) / half); v -= h * size;
        for (const P of pieces) flat(P.map(([x, y]) => [u0 + x * size, v + y * size]));
        v -= .16 * size;
      }
    }
  }
  return m;
}
