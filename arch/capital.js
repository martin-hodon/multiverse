// capital.js -- THE COLUMN'S CARVED PARTS (2026-12-26): what the plain drums of a `colonnade` stood for, cut to their shapes --
// the Attic base (a square plinth, torus, scotia, torus), the shaft's entasis with its astragal, the Doric echinus over its
// annulets, the Ionic cushion with its scrolls, the Corinthian bell in two rows of acanthus under a hollow-sided abacus with
// scrolls at its corners. Every builder returns closed solids in the column's own frame (its axis on y), in the same heights
// and reach the drums had (ORDERS, assemble.js), so nothing round a column moves.
//   HOW FINE follows the building's detail and the column's size: `carving(detail, r)` 0 the plain drums (far off, or a
// baluster), 1 the shapes with few faces (an engaged or a small column), 2 the whole carving.
import { mesh, lathe, box } from "./build.js";

export const carving = (detail, r) => r < .15 || detail < 4 ? 0 : detail < 8 || r < .3 ? 1 : 2;

// THE ATTIC BASE, `h` high and `br` to its lower torus: the plinth a square of that reach
export function atticBase(m, r, br, h, sides, lod) {
  const p = h * .3, y = (t) => p + (h - p) * t, bulge = (y0, y1, r0, out, n) => Array.from({ length: n + 1 }, (_, k) => { const a = Math.PI * k / n; return [r0 + out * Math.sin(a), y0 + (y1 - y0) * (1 - Math.cos(a)) / 2]; });
  box(m, -br, br, 0, p, -br, br);
  const n = lod > 1 ? 4 : 2, low = (br - r) * .45, r2 = r + (br - r) * .28;
  return lathe(m, [...bulge(y(0), y(.42), br - low, low, n), [r2, y(.5)], [r2, y(.66)], ...bulge(y(.7), y(1), r * 1.01, r2 - r, n)], sides);
}

// THE SHAFT from `y0` to `y1`: upright for its lowest third, then drawn in on a curve to `taper` of its foot (the entasis); with
// `ring`, a fillet at its foot and an astragal under the capital
export function shaft(m, r, taper, y0, y1, sides, lod, ring) {
  const H = y1 - y0, n = lod > 1 ? 5 : 3, prof = [[r, y0]];
  for (let k = 0; k <= n; k++) { const t = k / n; prof.push([r * (1 - (1 - taper) * t * t), y0 + H * (1 / 3 + 2 / 3 * t)]); }
  if (ring) {
    const e = Math.min(r * .12, H * .02), top = prof.pop();
    prof[0] = [r * 1.08, y0]; prof.splice(1, 0, [r * 1.08, y0 + e], [r, y0 + 2 * e]);
    prof.push([top[0], y1 - 2 * e], [top[0] * 1.09, y1 - 1.5 * e], [top[0] * 1.09, y1 - .5 * e], [top[0], y1]);
  }
  return lathe(m, prof, sides);
}

// THE DORIC (and Tuscan) ECHINUS from the shaft's top `r0` out to `r1`: annulets at its neck, then the cushion's curve
export function echinus(m, r0, r1, y0, y1, sides, lod) {
  const h = y1 - y0, prof = [[r0, y0]];
  if (lod > 1) for (const k of [0, 1]) prof.push([r0 * (1.03 + .03 * k), y0 + h * (.06 + .1 * k)], [r0 * (1.03 + .03 * k), y0 + h * (.12 + .1 * k)]);
  const a = prof[prof.length - 1], n = lod > 1 ? 4 : 2;
  for (let k = 1; k <= n; k++) { const t = k / n * Math.PI / 2; prof.push([a[0] + (r1 - a[0]) * Math.sin(t), a[1] + (y1 - a[1]) * (1 - Math.cos(t))]); }
  return lathe(m, prof, sides);
}

// ONE IONIC SCROLL: a bolster lying front to back (its axis z), drawn in at its waist, its two round faces sunk between a
// raised rim and the eye
export function bolster(m, vr, half, sides, lod) {
  const face = lod > 1 ? [[vr * .24, 0], [vr * .24, -.1 * vr], [vr * .74, -.1 * vr], [vr * .8, 0], [vr, 0]] : [[vr, 0]];
  const prof = [...face.map(([q, d]) => [q, -half - d]), [vr * .96, -half * .8], [vr * .7, 0], [vr * .96, half * .8], ...[...face].reverse().map(([q, d]) => [q, half + d])];
  const t = mesh(); lathe(t, prof, sides);
  const g = t.arrays(), p = g.position, id = [];
  for (let i = 0; i < p.length; i += 3) id.push(m.vert(p[i], -p[i + 2], p[i + 1]));        // (turned from standing to lying: a turn about x)
  for (let i = 0; i < g.index.length; i += 3) m.tri(id[g.index[i]], id[g.index[i + 1]], id[g.index[i + 2]]);
  return m;
}

// ONE ACANTHUS LEAF on the bell, at the angle `a`: a tapering blade hollow along its midrib, standing up the bell from `y0`
// and curling out and over at `h`; `foot`, `reach` the radii of its foot and of its curled tip, `w` its half width
function leaf(m, a, y0, h, foot, reach, w, n) {
  const c = Math.cos(a), s = Math.sin(a), out = [], back = [];
  // (up the blade: how far along, half width, radius, height; the tip hangs)
  const line = n > 3 ? [[0, .8, 0, 0], [.35, 1, .1, .36], [.7, .92, .34, .74], [.92, .66, .78, .97], [1, .3, 1, .86]] : [[0, .85, 0, 0], [.55, 1, .22, .6], [1, .5, 1, .95]];
  for (const [t, ww, q, v] of line) {
    const R = foot + (reach - foot) * q, y = y0 + h * v, hw = w * ww, th = w * (.34 - .16 * t);
    const at = (u, r) => m.vert(c * r - s * u, y, s * r + c * u);
    out.push([at(-hw, R + th * .35), at(0, R + th), at(hw, R + th * .35)]);
    back.push([at(-hw, R - th * .3), at(0, R - th * .3), at(hw, R - th * .3)]);
  }
  const L = out.length;
  for (let j = 0; j + 1 < L; j++) {
    for (const k of [0, 1]) { m.quad(out[j][k], out[j + 1][k], out[j + 1][k + 1], out[j][k + 1]); m.quad(back[j][k + 1], back[j + 1][k + 1], back[j + 1][k], back[j][k]); }
    m.quad(back[j][0], back[j + 1][0], out[j + 1][0], out[j][0]); m.quad(out[j][2], out[j + 1][2], back[j + 1][2], back[j][2]);
  }
  for (const k of [0, 1]) { m.quad(back[0][k], out[0][k], out[0][k + 1], back[0][k + 1]); m.quad(out[L - 1][k], back[L - 1][k], back[L - 1][k + 1], out[L - 1][k + 1]); }
}

// THE CORINTHIAN CAPITAL from `y0` to `y1` (the abacus's underside): the bell, eight leaves and eight more between and over
// them, a stalk and its scroll out to each corner of the abacus
export function acanthus(m, r0, cr, y0, y1, sides, lod) {
  const h = y1 - y0, bell = (t) => r0 * (1 + .04 * t) + (cr * .8 - r0) * Math.pow(t, 3.2), rows = lod > 1 ? 6 : 3;
  lathe(m, [...Array.from({ length: rows + 1 }, (_, k) => [bell(k / rows), y0 + h * .94 * k / rows]), [cr * .86, y1 - h * .04], [cr * .86, y1]], sides);
  const n = lod > 1 ? 5 : 3, w = r0 * .34, E = r0 * .03;
  for (let k = 0; k < 8; k++) {
    leaf(m, k * Math.PI / 4, y0, h * .4, r0 + E, r0 * 1.34, w, n);
    if (lod > 1) leaf(m, (k + .5) * Math.PI / 4, y0 + h * .1, h * .6, r0 + E, r0 * 1.42, w, n);
  }
  // the corner scrolls: each a short drum on its side across the diagonal, hanging under the abacus's horn
  const vr = h * .13, tip = cr * 1.1, vs = lod > 1 ? 8 : 6;
  for (let k = 0; k < 4; k++) {
    const a = Math.PI / 4 + k * Math.PI / 2, c = Math.cos(a), s = Math.sin(a), y = y1 - vr * 1.05;
    const pt = (o, v, u) => m.vert(c * o - s * u, v, s * o + c * u);
    const sideRing = (u, f) => Array.from({ length: vs }, (_, i) => { const b = i * 2 * Math.PI / vs; return pt(tip - vr + vr * f * Math.cos(b), y + vr * f * Math.sin(b), u); });
    const L = sideRing(-vr * .55, 1), R = sideRing(vr * .55, 1), cl = pt(tip - vr, y, -vr * .75), cr_ = pt(tip - vr, y, vr * .75);
    for (let i = 0; i < vs; i++) { const j = (i + 1) % vs; m.quad(L[i], L[j], R[j], R[i]); m.tri(cl, L[j], L[i]); m.tri(cr_, R[i], R[j]); }
    // its stalk, up out of the upper leaves
    const foot = bell(.62), st = vr * .4, q = [[foot - st, y0 + h * .6], [foot + st * .6, y0 + h * .6], [tip - vr, y + vr * .2], [tip - vr * 1.4, y1 - h * .02]];
    const f = q.map(([o, v]) => pt(o, v, st)), b = q.map(([o, v]) => pt(o, v, -st));
    m.quad(f[0], f[3], f[2], f[1]); m.quad(b[0], b[1], b[2], b[3]);
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; m.quad(f[i], f[j], b[j], b[i]); }
  }
  return m;
}

// THE CORINTHIAN ABACUS: a slab with hollow sides and its corners cut, a flower in the middle of each side
export function hollowAbacus(m, cr, y0, y1, lod) {
  const n = lod > 1 ? 6 : 2, pts = [], cut = cr * .12, dip = cr * .2;
  for (let k = 0; k < 4; k++) {
    const a = k * Math.PI / 2, c = Math.cos(a), s = Math.sin(a);
    for (let i = 0; i <= n; i++) { const u = (cr - cut) * (2 * i / n - 1), t = u / (cr - cut), o = cr - dip * (1 - t * t); pts.push([c * o - s * u, s * o + c * u]); }
  }
  const N = pts.length, lo = pts.map(([x, z]) => m.vert(x * .94, y0, z * .94)), hi = pts.map(([x, z]) => m.vert(x, y1, z)), a = m.vert(0, y0, 0), b = m.vert(0, y1, 0);
  for (let k = 0; k < N; k++) { const j = (k + 1) % N; m.quad(lo[k], hi[k], hi[j], lo[j]); m.tri(a, lo[k], lo[j]); m.tri(b, hi[j], hi[k]); }
  if (lod > 1) for (let k = 0; k < 4; k++) {
    const h = (y1 - y0) * .5, c = Math.round(Math.cos(k * Math.PI / 2)), s = Math.round(Math.sin(k * Math.PI / 2)), o0 = cr - dip * 1.2, o1 = cr - dip * .45;
    const X = [c * o0 - s * h, c * o1 + s * h, c * o0 + s * h, c * o1 - s * h], Z = [s * o0 - c * h, s * o1 + c * h, s * o0 + c * h, s * o1 - c * h];
    box(m, Math.min(...X), Math.max(...X), (y0 + y1) / 2 - h, (y0 + y1) / 2 + h, Math.min(...Z), Math.max(...Z));
  }
  return m;
}
