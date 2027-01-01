// PIC2D -- the language the 2D pictures (assets2d/) are written in, and the drawing of it as SVG. No libraries; the same
// module runs in the page (assets2d.html draws and edits definitions live) and in node (code/tools/pic2d.mjs builds the files).
// The language is described in docs/pic2d.md. In one breath:
//
//   A THING is a KIND with its own settings, made of named PARTS; a part is itself a thing, placed on its parent.
//
//     blackbird : songbird "Blackbird"      a thing: its name, the kind it is, its title
//       coat black                          a setting of the kind (a parameter)
//       beak gold                           a part the kind has: change it
//       tuft: leaf 14,5 black at head.top   a part of its own: name, kind, arguments, place
//
// There is one structure only: kinds, pictures and parts are all this same definition. At the bottom are a dozen shapes.
//
// parse(text, group) -> definitions; Library holds them; lib.svg(id, options) -> an SVG string.
// Coordinates: x to the right, y DOWN, any unit -- a picture is fitted to its 256 box at the end (fit), so a definition
// uses whatever numbers suit the thing; outlines are drawn after the fit and have one width in every picture.

export const SIZE = 256, GROUND = 232, EDGE = 3;
const RAD = Math.PI / 180;

export class PicError extends Error {}
const fail = (stmt, msg) => { throw new PicError((stmt?.where ? stmt.where + ": " : "") + msg); };

// ---- colours -----------------------------------------------------------------------------------------------------------
const hex2 = (v) => Math.max(0, Math.min(255, Math.round(v * 255))).toString(16).padStart(2, "0");
export function rgb(c) {
  let h = c.slice(1); if (h.length === 3) h = [...h].map((x) => x + x).join("");
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
}
const toHex = (a) => "#" + a.map(hex2).join("");
function hls([r, g, b]) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn;
  if (!d) return [0, l, 0];
  const s = l > .5 ? d / (2 - mx - mn) : d / (mx + mn);
  const h = mx === r ? ((g - b) / d + (g < b ? 6 : 0)) / 6 : mx === g ? ((b - r) / d + 2) / 6 : ((r - g) / d + 4) / 6;
  return [h, l, s];
}
function unhls(h, l, s) {
  if (!s) return [l, l, l];
  const q = l < .5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
  const c = (t) => { t = (t + 1) % 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < .5 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
  return [c(h + 1 / 3), c(h), c(h - 1 / 3)];
}
/** c lightened (k > 0) or darkened (k < 0) by k per cent of the way to white / black */
export function tone(c, k) {
  if (!k || c === "none") return c;
  let [h, l, s] = hls(rgb(c)); k /= 100;
  return toHex(unhls(h, k > 0 ? l + (1 - l) * k : l * (1 + k), s));
}
/** the outline round a fill: the fill's own dark */
export function edgeOf(c) {
  const [h, l, s] = hls(rgb(c));
  return toHex(unhls(h, Math.min(.22, l * .35), Math.min(1, s * .9 + (s > .02 ? .1 : 0))));
}
const mix = (a, b, t = .5) => { const A = rgb(a), B = rgb(b); return toHex(A.map((x, i) => x + (B[i] - x) * t)); };

// ---- transforms [a b c d e f]: x' = ax + cy + e, y' = bx + dy + f --------------------------------------------------------
const I = [1, 0, 0, 1, 0, 0];
const mul = (m, n) => [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3],
  m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]];
const ap = (m, p) => [m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5]];
const inv = (m) => { const d = m[0] * m[3] - m[1] * m[2] || 1e-9;
  return [m[3] / d, -m[1] / d, -m[2] / d, m[0] / d, (m[2] * m[5] - m[3] * m[4]) / d, (m[1] * m[4] - m[0] * m[5]) / d]; };
const shift = (x, y) => [1, 0, 0, 1, x, y];
const rot = (d) => { const c = Math.cos(d * RAD), s = Math.sin(d * RAD); return [c, s, -s, c, 0, 0]; };
const scale = (x, y = x) => [x, 0, 0, y, 0, 0];
const gain = (m) => Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2]));   // the mean scale of a transform

// ---- outlines: a path is a list of ["M"|"L"|"C"|"Z", numbers...] ----------------------------------------------------------
const map = (path, m) => path.map(([k, ...n]) => { const o = [k]; for (let i = 0; i < n.length; i += 2) o.push(...ap(m, [n[i], n[i + 1]])); return o; });
/** a smooth outline through points (Catmull-Rom); a point marked .sharp is a corner */
function smooth(P, closed = true) {
  const n = P.length; if (n < 2) return [];
  if (n === 2) return [["M", ...P[0].slice(0, 2)], ["L", ...P[1].slice(0, 2)]];
  const out = [["M", P[0][0], P[0][1]]], at = (i) => closed ? P[(i + n) % n] : P[Math.max(0, Math.min(n - 1, i))];
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    // (a tangent no longer than its own segment asks: uneven spacing of key points does not make loops)
    const L = Math.hypot(c[0] - b[0], c[1] - b[1]);
    const h = (p, q, sharp) => { if (sharp) return [0, 0]; let x = (q[0] - p[0]) / 6, y = (q[1] - p[1]) / 6; const l = Math.hypot(x, y);
      if (l > L * .42) { x *= L * .42 / l; y *= L * .42 / l; } return [x, y]; };
    const u = h(a, c, b.sharp), v = h(b, d, c.sharp);
    if (b.sharp && c.sharp) out.push(["L", c[0], c[1]]);
    else out.push(["C", b[0] + u[0], b[1] + u[1], c[0] - v[0], c[1] - v[1], c[0], c[1]]);
  }
  if (closed) out.push(["Z"]);
  return out;
}
const straight = (P, closed = true) => [["M", P[0][0], P[0][1]], ...P.slice(1).map((p) => ["L", p[0], p[1]]), ...(closed ? [["Z"]] : [])];
/** a polygon with its corners rounded by r (0 for a corner marked ! ) */
function rounded(P, r) {
  const n = P.length, out = [];
  P.forEach((p, i) => {
    const a = P[(i + n - 1) % n], b = P[(i + 1) % n], la = Math.hypot(a[0] - p[0], a[1] - p[1]) || 1, lb = Math.hypot(b[0] - p[0], b[1] - p[1]) || 1;
    const k = p.sharp ? 0 : Math.min(r, la / 2, lb / 2);
    const s = [p[0] + (a[0] - p[0]) * k / la, p[1] + (a[1] - p[1]) * k / la], e = [p[0] + (b[0] - p[0]) * k / lb, p[1] + (b[1] - p[1]) * k / lb];
    out.push([i ? "L" : "M", ...s]);
    if (k) { const c = .5523; out.push(["C", s[0] + (p[0] - s[0]) * c, s[1] + (p[1] - s[1]) * c, e[0] + (p[0] - e[0]) * c, e[1] + (p[1] - e[1]) * c, ...e]); }
  });
  out.push(["Z"]); return out;
}
const K = .5523;
const oval = (rx, ry) => [["M", rx, 0], ["C", rx, ry * K, rx * K, ry, 0, ry], ["C", -rx * K, ry, -rx, ry * K, -rx, 0],
  ["C", -rx, -ry * K, -rx * K, -ry, 0, -ry], ["C", rx * K, -ry, rx, -ry * K, rx, 0], ["Z"]];
/** the curve pieces of a circle's arc from a0 to a1 degrees (clockwise on the screen, 0 to the right) */
function arc(r, a0, a1, first = "M") {
  const n = Math.max(1, Math.ceil(Math.abs(a1 - a0) / 60)), d = (a1 - a0) / n * RAD, k = 4 / 3 * Math.tan(d / 4) * r, out = [];
  for (let i = 0; i <= n; i++) {
    const t = a0 * RAD + d * i, c = Math.cos(t), s = Math.sin(t);
    if (!i) out.push([first, r * c, r * s]);
    else { const u = t - d, cu = Math.cos(u), su = Math.sin(u); out.push(["C", r * cu - k * su, r * su + k * cu, r * c + k * s, r * s - k * c, r * c, r * s]); }
  }
  return out;
}
/** a path as closely spaced points, by sub-path */
function flatten(path, per = 10) {
  const subs = []; let cur, p;
  for (const [k, ...n] of path) {
    if (k === "M") { cur = [n]; subs.push(cur); p = n; }
    else if (k === "L") { cur.push(n); p = n; }
    else if (k === "C") { for (let i = 1; i <= per; i++) { const t = i / per, u = 1 - t;
      cur.push([0, 1].map((j) => u * u * u * p[j] + 3 * u * u * t * n[j] + 3 * u * t * t * n[2 + j] + t * t * t * n[4 + j])); } p = n.slice(4); }
    else cur.closed = true;
  }
  return subs;
}
function boxOf(paths) {
  let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity;
  for (const p of paths) for (const s of flatten(p, 6)) for (const [x, y] of s) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); }
  return a === Infinity ? [0, 0, 0, 0] : [a, b, c, d];
}
/** a drawing with every outline that comes back, only elsewhere, written once: <use> puts it where it is wanted */
function once(svg) {
  const seen = new Map(), key = (d) => { const n = d.match(/-?[\d.]+/g), x = +n[0], y = +n[1]; let i = 0; return [d.replace(/-?[\d.]+/g, (v) => { const w = (v - (i++ % 2 ? y : x)).toFixed(1); return w.endsWith(".0") ? w.slice(0, -2).replace(/^-0$/, "0") : w === "-0.0" ? "0" : w; }), x, y]; };
  const all = /<path( id="\w+")? d="([^"]{90,})"/g; for (const m of svg.matchAll(all)) { const [k] = key(m[2]); seen.set(k, (seen.get(k) ?? 0) + 1); }
  const ids = new Map(); let out = svg.replace(all, (whole, id, d) => { const [k, x, y] = key(d); if (seen.get(k) < 2) return whole; if (!ids.has(k)) ids.set(k, "s" + (ids.size + 1)); return `<use${id ?? ""} href="#${ids.get(k)}" x="${x}" y="${y}"`; });
  if (!ids.size) return svg; const defs = [...ids].map(([k, id]) => `<path id="${id}" d="${k}"/>`).join("");
  return out.includes("<defs>") ? out.replace("<defs>", "<defs>" + defs) : out.replace(/(<svg[^>]*>(?:<title>[^<]*<\/title>)?)/, `$1<defs>${defs}</defs>`);
}
/** a path wound clockwise (each of its rings turned round if it is not) */
function oneWay(path) {
  const area = (R) => { let s = 0, a = R[0].slice(-2); for (const c of R.slice(1)) for (let i = 1; i < c.length; i += 2) { const b = [c[i], c[i + 1]]; s += a[0] * b[1] - b[0] * a[1]; a = b; } return s; };
  const rings = []; for (const c of path) c[0] === "M" ? rings.push([c]) : c[0] !== "Z" && rings.at(-1).push(c);
  if (rings.length !== 1 || area(rings[0]) >= 0) return path;
  const R = rings[0], out = [["M", ...R.at(-1).slice(-2)]];
  for (let i = R.length - 1; i > 0; i--) { const to = R[i - 1].slice(-2), c = R[i]; out.push(c[0] === "L" ? ["L", ...to] : ["C", c[3], c[4], c[1], c[2], ...to]); }
  return [...out, ["Z"]];
}
/** n points evenly along a polyline, with the direction there */
function even(poly, n, closed) {
  const P = closed ? [...poly, poly[0]] : poly, len = [0];
  for (let i = 1; i < P.length; i++) len.push(len[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const L = len.at(-1), out = []; let j = 1;
  for (let i = 0; i < n; i++) {
    const s = L * i / (closed ? n : n - 1 || 1);
    while (j < P.length - 1 && len[j] < s) j++;
    const k = (s - len[j - 1]) / (len[j] - len[j - 1] || 1), a = P[j - 1], b = P[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    out.push({ x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, dx: (b[0] - a[0]) / l, dy: (b[1] - a[1]) / l, t: s / (L || 1) });
  }
  return out;
}
const corner = (p) => { p.sharp = true; return p; };
/** a repeatable random number 0..1 */
const noise = (seed) => { const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/** a strand: a limb, horn, tail, rope -- points with widths, the outline carried along the smooth curve through them */
function strand(P, wide, flat) {
  const curve = flatten(smooth(P, false), 8)[0], n = Math.max(6, (P.length - 1) * 5 + 1), S = even(curve, n, false);
  // (the width at a key point is the one written there: find each key point's place along the curve)
  const at = P.map((p) => { let best = 0, bd = Infinity; S.forEach((s, i) => { const d = (s.x - p[0]) ** 2 + (s.y - p[1]) ** 2; if (d < bd) { bd = d; best = i; } }); return best; });
  at[0] = 0; at[at.length - 1] = n - 1;
  const w = (i) => { let j = 1; while (j < at.length - 1 && at[j] < i) j++; const a = P[j - 1][2] ?? wide, b = P[j][2] ?? wide, k = Math.max(0, Math.min(1, (i - at[j - 1]) / (at[j] - at[j - 1] || 1)));
    return (a + (b - a) * (k * k * (3 - 2 * k))) / 2; };
  const left = S.map((s, i) => [s.x - s.dy * w(i), s.y + s.dx * w(i)]), right = S.map((s, i) => [s.x + s.dy * w(i), s.y - s.dx * w(i)]).reverse();
  const cap = (s, r, back) => { if (r < .2) return [];
    if (flat) return []; const a = Math.atan2(s.dy, s.dx) + (back ? Math.PI : 0);
    return [-45, 0, 45].map((d) => [s.x + Math.cos(a - d * RAD) * r, s.y + Math.sin(a - d * RAD) * r]); };
  const e = cap(S[n - 1], w(n - 1)), b = cap(S[0], w(0), true);
  const mark = (L) => { if (flat || w(n - 1) < .2) corner(L[L.length - 1]); if (flat || w(0) < .2) corner(L[0]); return L; };
  mark(left); right.reverse(); mark(right); right.reverse();
  return smooth([...left, ...e, ...right, ...b]);
}
function leafPath(L, w, bend, fat, blunt) {
  const m = (s, o) => [L * s, o + bend * L * Math.sin(Math.PI * s)], r = fat;
  const base = [0, 0], tip = [L, 0]; corner(base); if (!blunt) corner(tip);
  return smooth([base, m(r * .5, w * .37), m(r, w / 2), m((1 + r) / 2, w * (blunt ? .4 : .32)), tip, m((1 + r) / 2, -w * (blunt ? .4 : .32)), m(r, -w / 2), m(r * .5, -w * .37)]);
}
/** an outline changed along its length: shaggy (fur, straw), scallop (foliage, cloud, wool), teeth (a saw, a cog), rough
    (rock), wavy; each with a height and a count */
function ruffle(path, how, h, n, seed) {
  return flatten(path, 10).flatMap((poly) => {
    const closed = !!poly.closed; n = Math.max(3, Math.round(n));
    const area = poly.reduce((s, p, i) => { const q = poly[(i + 1) % poly.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0), o = area > 0 ? 1 : -1;
    const out = (s, k) => [s.x + s.dy * k * o, s.y - s.dx * k * o];
    const P = [], S = even(poly, closed ? n * 4 : n * 4 + 1, closed);
    S.forEach((s, i) => {
      const q = i % 4, r = noise(seed + (i >> 2));
      if (how === "shaggy") { if (q === 0) P.push(corner(out(s, 0))); if (q === 2) P.push(corner(out({ ...s, x: s.x + s.dx * h * .5, y: s.y + s.dy * h * .5 }, h * (.7 + r * .6)))); }
      else if (how === "scallop") { if (q === 0) P.push(corner(out(s, 0))); else P.push(out(s, h * (q === 2 ? 1 : .78) * (.85 + r * .3))); }
      else if (how === "teeth") { if (q === 0) P.push(corner(out(s, 0))); if (q === 2) P.push(corner(out(s, h))); }
      else if (how === "cogs") P.push(corner(out(s, q === 0 || q === 3 ? 0 : h)));
      else if (how === "rough") { if (q === 0) P.push(corner(out(s, (r - .5) * 2 * h))); }
      else P.push(out(s, h * Math.sin(Math.PI / 2 * q)));      // wavy
    });
    if (!closed && how !== "wavy") { const s = S.at(-1); P.pop(); P.push(corner([s.x, s.y])); }
    return smooth(P, closed);
  });
}

// ---- the shapes ----------------------------------------------------------------------------------------------------------
// Each: its settings in order (by their defaults: a colour, a number, a point, points, a word, yes/no) and its outline.
const PT = (a) => Array.isArray(a) ? a : [a, a];
const both = (P) => [...P, ...P.slice().reverse().filter((p) => Math.abs(p[0]) > 1e-6).map((p) => { const q = [-p[0], ...p.slice(1)]; q.sharp = p.sharp; return q; })];
export const SHAPES = {
  oval: { set: { r: [10, 10], color: "#cccccc" }, path: (s) => oval(...PT(s.r)) },
  box: { set: { r: [20, 20], color: "#cccccc", round: 0 }, path: (s) => { const [w, h] = PT(s.r).map((v) => v / 2); return rounded([[-w, -h], [w, -h], [w, h], [-w, h]], s.round); } },
  poly: { set: { pts: [], color: "#cccccc", both: false, round: 0 }, path: (s) => { const P = s.both ? both(s.pts) : s.pts; return s.round ? rounded(P, s.round) : straight(P); } },
  blob: { set: { pts: [], color: "#cccccc", both: false }, path: (s) => smooth(s.both ? both(s.pts) : s.pts) },
  limb: { set: { pts: [], color: "#cccccc", wide: 8, flat: false }, path: (s) => strand(s.pts, s.wide, s.flat) },
  leaf: { set: { r: [20, 8], color: "#cccccc", bend: 0, fat: .45, blunt: false }, path: (s) => leafPath(...PT(s.r), s.bend, s.fat, s.blunt), tip: (s) => [PT(s.r)[0], 0], stretch: true },
  ring: { set: { r: [20, 14], color: "#cccccc" }, path: (s) => [...oval(s.r[0], s.r[0]), ...map(oval(s.r[1], s.r[1]), [1, 0, 0, -1, 0, 0])] },
  sector: { set: { r: 20, span: 90, start: -90, color: "#cccccc", inner: 0 }, path: (s) => [...arc(s.r, s.start, s.start + s.span), ...(s.inner ? arc(s.inner, s.start + s.span, s.start, "L") : s.span % 360 ? [["L", 0, 0]] : []), ["Z"]] },
  crescent: { set: { r: 20, k: .5, color: "#cccccc" }, path: (s) => { // the lit limb on the right; k: how much of the disc is lit
    const R = s.r, b = R * (1 - 2 * s.k), n = 8, P = []; for (let i = 1; i < n; i++) { const t = (90 - 180 * i / n) * RAD; P.push([b * Math.cos(t), R * Math.sin(t)]); }
    const a = corner([0, R]), z = corner([0, -R]); return [...arc(R, -90, 90), ...smooth([a, ...P, z], false).slice(1), ["Z"]]; } },
  star: { set: { r: 20, points: 5, inner: .4, color: "#cccccc" }, path: (s) => straight([...Array(s.points * 2)].map((_, i) => { const t = Math.PI * i / s.points - Math.PI / 2, r = i % 2 ? s.r * s.inner : s.r; return [r * Math.cos(t), r * Math.sin(t)]; })) },
  ngon: { set: { r: 20, sides: 6, color: "#cccccc", round: 0 }, path: (s) => { const P = [...Array(s.sides)].map((_, i) => { const t = 2 * Math.PI * i / s.sides - Math.PI / 2; return [s.r * Math.cos(t), s.r * Math.sin(t)]; }); return s.round ? rounded(P, s.round) : straight(P); } },
  line: { set: { pts: [], color: "#2a2422", wide: 2 }, stroke: true, path: (s) => smooth(s.pts, false) },
  arc: { set: { r: [20, 20], span: 180, start: 180, color: "#2a2422", wide: 2 }, stroke: true, path: (s) => { const [a, b] = PT(s.r); return map(arc(1, s.start, s.start + s.span), scale(a, b)); } },
  text: { set: { words: "", tall: 20, color: "#2a2422", bold: false, serif: false, script: false }, text: true, path: (s) => { const w = [...String(s.words)].length * s.tall * (s.serif ? .5 : .56) / 2, h = s.tall * .36; return straight([[-w, -h], [w, -h], [w, h], [-w, h]]); } },
  group: { set: {}, group: true },
  fused: { set: {}, group: true, fused: true },     // its shapes run together: one outline round them all
  view: { set: {}, group: true, window: true },   // its first shape is a frame: the rest is seen only inside it
  none: { set: {}, group: true, nothing: true },
};

// words any part takes, after its own settings
const PLACE = { at: 1, by: 1, turn: 1, size: 1, from: 0, to: 0, flip: 0, flipv: 0, level: 0, mirror: 0, x: 1, step: 1, around: 1, fan: 1, first: 1, upright: 0, apart: 0,
  behind: 0, under: 1, over: 1, on: 1, mark: 0, if: 1, tone: 1, fade: 1, edge: 1, thick: 1, beyond: 0, shaded: 0, shine: 0, melt: 0, skew: 1, spin: 1,
  shaggy: 1, scallop: 1, teeth: 1, cogs: 1, rough: 1, wavy: 1, seed: 1 };
const RUFFLES = ["shaggy", "scallop", "teeth", "cogs", "rough", "wavy"];

// ---- reading the text ------------------------------------------------------------------------------------------------------
function words(s, where) {
  const out = []; const re = /\s*(?:"((?:[^"\\]|\\.)*)"|([^\s"]+))/y;
  s = s.trimEnd();
  while (re.lastIndex < s.length) { const i = re.lastIndex, m = re.exec(s); if (!m) throw new PicError(where + ": cannot read '" + s.slice(i) + "'");
    if (m[1] !== undefined) out.push({ str: m[1].replace(/\\(.)/g, "$1") });
    else { const w = m[2]; if (w === "#") break; if (w === ",") continue; out.push(w.length > 1 && w.endsWith(",") ? w.slice(0, -1) : w); } }
  return out;
}
/** definitions of one text; group: the folder its pictures belong to ("animals/birds"), file: its name for messages */
export function parse(text, group = "", file = group) {
  const defs = [], lines = []; let last;
  text.split("\n").forEach((raw, i) => {
    const t = raw.replace(/\t/g, "  ").trimEnd(); if (!t.trim() || /^\s*#(\s|$)/.test(t)) return;
    if (/^\s*\.\.\.\s/.test(t)) { if (!last) throw new PicError(`${file}:${i + 1}: nothing to go on from`); last.text += " " + t.trim().slice(3); return; }
    last = { indent: t.length - t.trimStart().length, text: t.trim(), where: `${file}:${i + 1}` }; lines.push(last);
  });
  let def, stack;
  for (const l of lines) {
    const w = words(l.text, l.where);
    if (!l.indent) {
      // id : kind "Title" settings...
      const id = w[0].replace(/:$/, ""); let k = 1; if (!w[0].endsWith?.(":")) { if (w[1] !== ":") throw new PicError(l.where + ": a definition starts `name : kind`"); k = 2; }
      if (!/^[a-z0-9][a-z0-9-]*$/.test(id)) throw new PicError(l.where + ": a name is small letters, digits and -: " + id);
      def = { name: id, group, base: w[k] ?? "group", title: null, meta: {}, body: [], where: l.where }; k++;
      if (w[k]?.str !== undefined) def.title = w[k++].str;
      if (k < w.length) def.body.push({ words: w.slice(k), body: [], where: l.where, args: true });
      defs.push(def); stack = [{ indent: 0, body: def.body }]; continue;
    }
    if (!def) throw new PicError(l.where + ": a line before any definition");
    while (stack.length > 1 && stack.at(-1).indent >= l.indent) stack.pop();
    if (l.text[0] === "@") {   // @note, @says, @3d, @stand, @show, @fit ...
      const m = /^@([\w-]+)\s*(.*)$/.exec(l.text); def.meta[m[1]] = m[2] || true; continue;
    }
    const s = { words: w, body: [], where: l.where };
    stack.at(-1).body.push(s); stack.push({ indent: l.indent, body: s.body });
  }
  return defs;
}

// ---- values ------------------------------------------------------------------------------------------------------------------
const FN = { sin: (a) => Math.sin(a * RAD), cos: (a) => Math.cos(a * RAD), abs: Math.abs, min: Math.min, max: Math.max, sqrt: Math.sqrt, floor: Math.floor,
  mod: (a, b) => ((a % b) + b) % b, rnd: (a, b = 0, c = 1) => b + (c - b) * noise(a), odd: (a) => Math.abs(Math.round(a)) % 2, not: (a) => a ? 0 : 1 };
/** the value of an arithmetic word; look(name) gives a setting's value; undefined when the word is not arithmetic */
function number(w, look) {
  let i = 0; const NO = {};
  const get = () => w[i], eat = (c) => w[i] === c && ++i;
  const sum = () => { let v = prod(); for (;;) if (eat("+")) v += prod(); else if (eat("-")) v -= prod(); else return v; };
  const prod = () => { let v = atom(); for (;;) if (eat("*")) v *= atom(); else if (eat("/")) v /= atom(); else return v; };
  const atom = () => {
    if (eat("-")) return -atom(); if (eat("+")) return atom();
    if (eat("(")) { const v = sum(); if (!eat(")")) throw NO; return v; }
    let m = /^\d*\.?\d+/.exec(w.slice(i)); if (m) { i += m[0].length; return +m[0]; }
    m = /^[A-Za-z_]\w*/.exec(w.slice(i)); if (!m) throw NO; i += m[0].length;
    if (get() === "(" && FN[m[0]]) { i++; const a = [sum()]; while (eat(";")) a.push(sum()); if (!eat(")")) throw NO; return FN[m[0]](...a); }
    const v = look(m[0]); if (v === true) return 1; if (v === false) return 0; if (typeof v !== "number") throw NO; return v;
  };
  try { const v = sum(); return i === w.length ? v : undefined; } catch (e) { if (e === NO) return undefined; throw e; }
}
/** a point "x,y" or "x,y,w", "!" after it: a corner */
function point(w, look) {
  const sharp = w.endsWith("!"); if (sharp) w = w.slice(0, -1);
  if (!w.includes(",")) return undefined;
  const v = w.split(",").map((x) => number(x, look)); if (v.some((x) => x === undefined)) return undefined;
  if (sharp) v.sharp = true; return v;
}
const isColor = (v) => typeof v === "string" && (v[0] === "#" || v === "none");
const typeOf = (v) => Array.isArray(v) ? (v.length && !Array.isArray(v[0]) ? "point" : "points") : isColor(v) ? "color" : typeof v === "object" ? "text" : typeof v;

export class Library {
  constructor() { this.defs = new Map(); this.byName = new Map(); this.colors = new Map(); this.chains = new Map(); this.errors = []; }

  /** add a text's definitions (a text of the same group and file replaces its old ones) */
  add(text, group, file = group) {
    const defs = parse(text, group, file);
    for (const [k, d] of this.defs) if (d.file === file) { this.defs.delete(k); this.byName.set(d.name, (this.byName.get(d.name) ?? []).filter((x) => x !== d)); }
    for (const d of defs) {
      d.file = file; const id = (d.title !== null && group ? group + "/" : "") + d.name; d.id = id;
      if (SHAPES[d.name] && (d.title === null || !group)) { this.errors.push(`${d.where}: '${d.name}' is a shape: another name`); continue; }
      if (this.defs.has(id)) { this.errors.push(`${d.where}: ${id} is defined already (${this.defs.get(id).where}); this one is left out`); continue; }
      this.defs.set(id, d); if (SHAPES[d.name]) continue;     // (a picture may be called like a shape, box: it is found by its id only)
      if (!this.byName.has(d.name)) this.byName.set(d.name, []); this.byName.get(d.name).push(d);
    }
    this.chains.clear(); return defs;
  }
  /** colours: lines `name #rrggbb` (or an earlier name with a tone: `oak-dark oak-25`) */
  addColors(text) {
    for (const l of text.split("\n")) { const m = /^([a-z][a-z0-9_]*)\s+(\S+)/.exec(l); if (!m) continue; this.colors.set(m[1], this.color(m[2], () => undefined) ?? fail(null, "colours: " + l)); }
  }
  pictures() { return [...this.defs.values()].filter((d) => d.title !== null); }

  find(name, near) {
    if (this.defs.has(name)) return this.defs.get(name);
    const l = this.byName.get(name.split("/").pop()); if (!l?.length || name.includes("/")) return undefined;
    if (l.length === 1) return l[0];
    return l.find((d) => d.title === null) ?? l.find((d) => d.file === near) ?? l.find((d) => d.group === near) ?? fail(null, `'${name}' may be ${l.map((d) => d.id).join(" or ")}: write the whole id`);
  }
  /** a definition's line of kinds, the shape first */
  chain(def) {
    let c = this.chains.get(def); if (c) return c;
    c = []; const seen = new Set();
    for (let d = def; ;) { if (seen.has(d)) fail(d, d.name + " is a kind of itself"); seen.add(d); c.unshift(d);
      if (SHAPES[d.base] && d.base !== d.name || SHAPES[d.base]) { c.shape = d.base; break; }
      const b = this.find(d.base, d.file); if (!b) fail(d, `no kind '${d.base}'`);
      d = b; }
    c.params = new Set(Object.keys(SHAPES[c.shape].set));
    for (const d of c) for (const s of d.body) if (s.words[0] === "with") for (let i = 1; i < s.words.length; i += 2) { if (s.words[i] in PLACE && s.words[i] !== "x") fail(s, `'${s.words[i]}' is a word of the language: another name for the setting`); c.params.add(s.words[i]); }
    this.chains.set(def, c); return c;
  }
  meta(def) { const m = {}; for (const d of this.chain(def)) for (const k in d.meta) if (d === def || !["note", "3d", "show", "zoom", "word"].includes(k)) m[k] = d.meta[k]; return m; }

  color(w, look) {
    if (w === "none") return "none";
    if (/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(w)) return w.toLowerCase();
    let c, rest;
    if (/^(mix|pick)\(/.test(w)) {      // pick(i;red;blue;green): one of them by number; mix(a;b;t), its colours mixes themselves if wanted, a tone after it
      const pick = w[0] === "p"; let d = 0, i = pick ? 4 : 3, from = i + 1; const a = []; for (; i < w.length; i++) { if (w[i] === "(") d++; else if (w[i] === ")") { if (!--d) break; } else if (w[i] === ";" && d === 1) { a.push(w.slice(from, i)); from = i + 1; } }
      if (d) return undefined; a.push(w.slice(from, i)); rest = w.slice(i + 1); if (rest && !/^[+-]/.test(rest)) return undefined;
      if (pick) { const n = number(a[0], look); if (n === undefined || a.length < 2) return undefined; c = this.color(a[1 + ((Math.floor(n) % (a.length - 1)) + a.length - 1) % (a.length - 1)], look); if (!c) return undefined; }
      else { const p = this.color(a[0], look), q = this.color(a[1] ?? "", look), t = a[2] === undefined ? .5 : number(a[2], look);
      if (!p || !q || t === undefined) return undefined; c = p === "none" ? q : q === "none" ? p : mix(p, q, t); }
    } else {
      const m = /^(#[0-9a-f]{3,6}|[A-Za-z]\w*)([+-].+)?$/i.exec(w); if (!m) return undefined;
      c = m[1][0] === "#" ? m[1] : look(m[1]) ?? this.colors.get(m[1]); if (!isColor(c)) return undefined; rest = m[2];
    }
    if (!rest) return c; const k = number(rest, look); return k === undefined ? undefined : c === "none" ? c : tone(c, k);
  }

  // ---- making a thing ---------------------------------------------------------------------------------------------------
  /** an instance of a kind: { name, kind, m (its place in its parent), world, points, items (what it paints, in order) } */
  make(kind, args, ctx) {
    // args: [{ words, look, stmt }] in order of authority; ctx: { parent, name, look, near, depth, extra: [{stmt, scope}] }
    if (ctx.depth > 40) fail(ctx.stmt, "parts within parts without end");
    const shape = SHAPES[kind], def = shape ? null : this.find(kind, ctx.near);
    if (!shape && !def) fail(ctx.stmt, `no kind '${kind}'`);
    const chain = def ? this.chain(def) : Object.assign([], { shape: kind, params: new Set(Object.keys(SHAPES[kind].set)) });
    const base = SHAPES[chain.shape], own = new Map(), node = { name: ctx.name, kind, parent: ctx.parent, points: new Map(), parts: [], items: [], m: I, base };

    // what each setting is: the kinds' defaults (`with`), then settings along the line of kinds, then the arguments
    const busy = new Set();
    const look = (n) => {
      if (own.has(n)) { const s = own.get(n);
        if (s.done) return s.value;
        if (busy.has(s)) { if (s.before) { return s.before.done ? s.before.value : (s.before.value = this.value(s.before.words, s.before.look ?? look, s.before.stmt, s.type), s.before.done = true, s.before.value); } return undefined; }
        busy.add(s); s.value = this.value(s.words, s.look ?? look, s.stmt, s.type); s.done = true; busy.delete(s); return s.value; }
      return ctx.boxOf?.(n);
    };
    look.owns = (n) => own.has(n);
    // (written inside a part's lines, a name is first the writer's own, then the part's)
    for (const [k, v] of Object.entries(base.set)) own.set(k, { value: v, done: true, type: typeOf(v) });
    const put = (n, w, lk, stmt) => { const b = own.get(n); own.set(n, { words: w, look: lk, stmt, type: b?.type ?? this.guess(w, lk ?? look), before: b }); };
    const place = {}, inner = (lk) => Object.assign((n) => lk(n) ?? look(n), { owns: lk.owns });
    const takeArgs = (w, lk, stmt) => this.args(w, lk ?? look, stmt, chain, own, (n, v) => put(n, v, lk, stmt), place);

    const stmts = [];       // [stmt, look, level] of parts, in order
    const sort = (list, lk, level, scopeNear) => { for (const s of list) {
      const a = s.words[0];
      if (s.args) takeArgs(s.words, lk, s);
      else if (a === "with") { for (let i = 1; i < s.words.length; i += 2) { if (s.words[i + 1] === undefined) fail(s, `'${s.words[i]}' needs a value`); if (!own.has(s.words[i])) put(s.words[i], [s.words[i + 1]], lk, s); else { const b = own.get(s.words[i]); own.set(s.words[i], { words: [s.words[i + 1]], look: lk, stmt: s, type: b.type, before: b }); } } }
      else if (typeof a === "string" && a !== "point" && !a.endsWith(":") && s.words[1] !== ":" && (chain.params.has(a) || a in PLACE && a !== "mark" && a !== "on") && !stmts.some((x) => x.name === a && x.level < level)) takeArgs(s.words, lk, s);
      else stmts.push({ s, look: lk, level, near: scopeNear, name: typeof a === "string" ? a.replace(/:$/, "") : "" });
    } };
    chain.forEach((d, i) => sort(d.body, null, i, d.file));
    // colours flow down by name: a part whose kind has a colour `skin` takes its owner's `skin` unless it is told another
    node.flow = (n) => { const v = own.has(n) && !(n in base.set) ? look(n) : undefined; return isColor(v) ? v : ctx.parent?.flow?.(n); };
    for (const [n, o] of own) if (o.type === "color" && !(n in base.set)) { const v = ctx.parent?.flow?.(n); if (v !== undefined) own.set(n, { value: v, done: true, type: "color", before: o }); }
    for (const a of args) takeArgs(a.words, inner(a.look), a.stmt);
    let lv = chain.length; for (const e of ctx.extra ?? []) sort([e.s], inner(e.look), e.level !== undefined ? lv + e.level : lv, e.near);

    // the parts: base kinds' first, changed by later kinds and by the caller
    const parts = [];
    for (const { s, look: lk, level, near } of stmts) {
      let w = s.words.slice(), name, mark = false;
      if (w[0] === "mark") { mark = true; w.shift(); }
      if (w[0] === "no") { for (const n of w.slice(1)) { const p = this.part(parts, n, level + 1), g = !p && this.through(parts, n, level + 1); if (g) { g.extra.push({ s: { ...s, words: ["no", n] }, look: lk ?? look, near, level }); continue; } if (!p) fail(s, `no part '${n}' to leave out`); this.drop(parts, p, n, s, lk, level); } continue; }
      if (w[0] === "point") { parts.push({ point: w[1], words: w.slice(2), look: lk, s, level }); continue; }
      let isNew = false;
      if (w[0]?.endsWith?.(":")) { name = w.shift().slice(0, -1); isNew = true; }
      else if (w[1] === ":") { name = w[0]; w.splice(0, 2); isNew = true; }
      const first = isNew ? name : w[0];
      if (typeof first !== "string") fail(s, "a line starts with a part, a kind or a setting");
      const old = this.part(parts, first.split(".")[0], level);
      const group = !old && level > 0 && this.through(parts, first.split(".")[0], level);
      if (group) { group.extra.push({ s: { ...s, words: s.words }, look: lk ?? look, near, level }); continue; }
      if (first.includes(".")) {     // head.eye gold: the line belongs to the part's own part
        if (!old) fail(s, `no part '${first.split(".")[0]}'`);
        old.extra.push({ s: { ...s, words: [first.slice(first.indexOf(".") + 1) + (isNew ? ":" : ""), ...(isNew ? w : w.slice(1))] }, look: lk ?? look, near, level }); continue;
      }
      const extra = s.body.map((b) => ({ s: b, look: lk ?? look, near, level }));
      if (isNew) {
        const p = { name, kind: w.shift(), args: [{ words: w, look: lk ?? look, stmt: s }], extra, s, level, near, mark, klook: lk ?? look };
        if (p.kind === undefined) fail(s, `what is '${name}'? name: kind`);
        if (old) { p.place = old.args; p.args = [...old.args.map((a) => ({ ...a, placeOnly: true })), ...p.args]; p.mark ||= old.mark; parts[parts.indexOf(old)] = p; } else parts.push(p);
      } else if (old) { w.shift(); old.args.push({ words: w, look: lk ?? look, stmt: s }); old.extra.push(...extra); }
      else { const kindw = w.shift(); if (!SHAPES[kindw] && !this.find(kindw, near)) fail(s, `'${kindw}' is no part, setting or kind here${ctx.kindTrail ?? ""}`);
        let n = kindw, i = 2; while (parts.some((p) => p.name === n)) n = kindw + i++;
        parts.push({ name: n, kind: kindw, args: [{ words: w, look: lk ?? look, stmt: s }], extra, s, level, near, mark, klook: lk ?? look }); }
    }

    // where it stands (its own turn and size first: its parts do not feel them)
    node.look = look; node.place = place; node.args = args;
    const vals = {}; const val = (n) => { if (!(n in vals)) vals[n] = look(n); return vals[n]; };
    node.world = ctx.world ?? I;
    if (ctx.preplace) ctx.preplace(node, place, base, val);

    // its shape
    if (!base.group) {
      const s = {}; for (const k in base.set) s[k] = val(k);
      if (base.set.pts && !s.pts.length) fail(ctx.stmt, `${kind} needs points`);
      let path = base.path(s); const P = place;
      for (const r of RUFFLES) if (P[r]) { const a = P[r].value, [h, n] = PT(a); path = ruffle(path, r, h, Array.isArray(a) ? n : 12, P.seed?.value ?? 1); }
      node.path = path; node.box = boxOf([path]);
      const [a, b, c, d] = node.box, q = (n, x, y) => node.points.set(n, [x, y]);
      q("top", (a + c) / 2, b); q("bottom", (a + c) / 2, d); q("left", a, (b + d) / 2); q("right", c, (b + d) / 2); q("middle", (a + c) / 2, (b + d) / 2);
      if (base.tip) node.points.set("tip", base.tip(s)); if (s.pts?.length) { node.points.set("tip", s.pts.at(-1).slice(0, 2)); node.points.set("foot", s.pts[0].slice(0, 2)); }
      node.items.push({ node, path, stroke: !!base.stroke, text: base.text ? s : null, wide: s.wide, color: s.color, marks: [], place });
    }
    const target0 = node.items[0];

    // its parts, each made in order and painted in order
    for (const p of parts) {
      if (p.point) {
        const v = p.words[0]; let xy = point(String(v), p.look ?? look) ?? this.where(v, node, p.s, p.look ?? look);
        const t = p.words.indexOf("turn"); const o = xy.slice(0, 2); if (t > 0) o.turn = number(p.words[t + 1], p.look ?? look);
        const by = p.words.indexOf("by"); if (by > 0) { const b = point(p.words[by + 1], p.look ?? look) ?? fail(p.s, "by dx,dy"); o[0] += b[0]; o[1] += b[1]; }
        node.points.set(p.point, o); continue;
      }
      this.addPart(node, p, ctx, look, target0);
    }
    for (const [g, w, over, p] of node.later ?? []) {      // under / over a part that came after it
      const k = node.items.findIndex((x) => x.name === w); if (k < 0 && over) fail(p.s, `no part '${w}' to go over`);
      node.items.splice(k < 0 ? 0 : k + over, 0, g);
    }
    return node;
  }
  part(parts, name, level) { for (let i = parts.length - 1; i >= 0; i--) if (parts[i].name === name && parts[i].level < level) return parts[i]; }
  /** a grouping part (group, fused) whose lines name the part: names are found through it, `head.eye` not `skin.head.eye` */
  through(parts, name, level) { return parts.findLast((p) => p.level < level && (p.kind === "fused" || p.kind === "group") && p.extra?.some((e) => { const w = e.s.words, a = w[0] === "mark" ? w[1] : w[0]; return typeof a === "string" && (a.replace(/:$/, "") === name) || (["fused", "group"].includes(w[1]) && this.through([{ level: -1, kind: w[1], extra: e.s.body.map((s) => ({ s })) }], name, 0)); })); }
  kid(node, name) { return node.parts.findLast((x) => x.name === name) ?? node.parts.filter((x) => x.kind === "fused" || x.kind === "group").map((x) => this.kid(x, name)).findLast((x) => x); }
  /** the way from a node to its part `name`, through groupings: the transforms multiplied */
  matrixTo(node, kid) { let m = I; for (let k = kid; k && k !== node; k = k.parent) m = mul(k.m, m); return m; }
  drop(parts, p, n, s, lk, level) { parts.splice(parts.indexOf(p), 1); }
  guess(w, look) { const v = this.value(w.slice(0, 1), look, null, null, true); return v === undefined ? "string" : typeOf(v); }

  /** the value of a setting's words as the type asks */
  value(w, look, stmt, type, soft) {
    const one = w[0]; if (one?.str !== undefined) return type === "string" || !type ? one.str : fail(stmt, `"${one.str}"?`);
    if (type === "points") return w.map((x) => point(x, look) ?? fail(stmt, `'${x}' is no point`));
    if (type === "color") return this.color(one, look) ?? fail(stmt, `'${one}' is no colour`);
    if (type === "boolean") return one === "yes" || (one === "no" ? false : !!number(one, look));
    if (type === "point") return point(one, look) ?? number(one, look) ?? fail(stmt, `'${one}' is no size or point`);
    if (type === "number") return number(one, look) ?? fail(stmt, `'${one}' is no number`);
    if (one.includes("-") && (this.byName.has(one) || SHAPES[one])) return one;
    const n = number(one, look); if (n !== undefined) return n;
    const p = point(one, look); if (p) return p;
    const v = /^[A-Za-z_]\w*$/.test(one) ? look(one) : undefined; if (v !== undefined) return v;
    if (one === "yes") return true; if (one === "no") return false;
    const c = one === "none" ? undefined : this.color(one, look); if (c) return c;
    return soft ? undefined : one;
  }

  /** the words after a kind: its settings by name or by place, and the places' own words */
  args(w, look, stmt, chain, own, put, place) {
    const names = [...own.keys()], used = new Set(); let i = 0;
    const isPlace = (x) => typeof x === "string" && x in PLACE, isSet = (x) => typeof x === "string" && own.has(x);
    const starts = (x) => x === undefined || isPlace(x) || isSet(x);
    const free = (t) => names.find((n) => !used.has(n) && t.includes(own.get(n).type));
    while (i < w.length) {
      const a = w[i];
      if (isPlace(a) && !(isSet(a) && a !== "x")) { i++;
        const n = PLACE[a]; let v = true;
        if (a === "from") { const t = w.indexOf("to", i); if (t < 0 || w[i] === undefined || w[t + 1] === undefined) fail(stmt, "from POINT to POINT"); place.from = { words: [w[i], w[t + 1]], look, stmt }; i = t + 2; continue; }
        if (n) { if (w[i] === undefined) fail(stmt, `'${a}' needs a value`); v = w[i++]; }
        else if (a === "shaded" || a === "shine") { const k = typeof w[i] === "string" ? number(w[i], look) : undefined; if (k !== undefined && !starts(w[i])) { v = k; i++; } }
        place[a] = { raw: v, look, stmt };
        if (a === "if") { const c = number(String(v), look) ?? (this.color(String(v), look) ?? look(String(v))); if (c === undefined) fail(stmt, `if '${v}'?`); place.if.value = !!c && c !== "none"; }
        else if (RUFFLES.includes(a) || ["seed", "tone", "fade", "thick", "x", "turn", "fan", "first", "around", "skew", "spin"].includes(a)) { const q = point(String(v), look) ?? number(String(v), look); if (q === undefined) fail(stmt, `${a} '${v}'?`); place[a].value = q; }
        else if (a === "size" || a === "step" || a === "by") { place[a].value = point(v, look) ?? number(v, look) ?? fail(stmt, `${a} '${v}'?`); }
        else if (a === "edge") place[a].value = v === "none" ? "none" : this.color(v, look) ?? fail(stmt, `edge '${v}'?`);
        else if (n === 0) place[a].value = v;
        continue;
      }
      if (isSet(a) && this.fits(own.get(a).type, w[i + 1], look, starts)) { i++;
        if (isSet(w[i]) && own.get(w[i]).type === own.get(a).type && own.get(a).type === "color" && a !== w[i]) fail(stmt, `'${a} ${w[i]}' may be read two ways: write each colour with its name (${a} ${a} ${w[i]} ${w[i]}), or leave it out -- colours flow down by name`); const t = own.get(a).type; used.add(a);
        if (t === "boolean" && (starts(w[i]) || !["yes", "no"].includes(w[i]))) { put(a, ["yes"]); continue; }
        if (t === "points") { const v = []; while (i < w.length && typeof w[i] === "string" && w[i].includes(",") && point(w[i], look)) v.push(w[i++]); put(a, v); continue; }
        if (w[i] === undefined) fail(stmt, `'${a}' needs a value`); put(a, [w[i++]]); continue; }
      if (a.str !== undefined) { const n = free(["string", "text"]); if (!n) fail(stmt, `nothing here takes "${a.str}"`); used.add(n); put(n, [a]); i++; continue; }
      const pn = free(["points"]), pt = point(a, look);
      if (pt && pn) { const v = []; while (i < w.length && typeof w[i] === "string" && point(w[i], look)) v.push(w[i++]); used.add(pn); put(pn, v); continue; }
      if (pt) { const n = free(["point"]); if (!n) fail(stmt, `nothing here takes '${a}'`); used.add(n); put(n, [a]); i++; continue; }
      const col = this.color(a, look);
      if (col !== undefined) { const n = free(["color"]); if (!n) fail(stmt, `no colour left for '${a}'`); used.add(n); put(n, [a]); i++; continue; }
      const num = number(a, look);
      if (num !== undefined) { const n = free(["point", "number"]); if (!n) fail(stmt, `nothing here takes '${a}'`); used.add(n); put(n, [a]); i++; continue; }
      const n = free(["string"]); if (n && /^[a-z][\w-]*$/i.test(a) && (this.find(a) || SHAPES[a] || look(a))) { used.add(n); put(n, [a]); i++; continue; }
      fail(stmt, `'${a}' is not understood here (settings: ${names.join(" ") || "none"})`);
    }
  }

  /** whether a word can be the value of a setting: `coat black` sets coat, `coat at 3,4` gives the writer's own coat by place */
  fits(t, x, look, starts) {
    if (t === "boolean") return true; if (x === undefined) return false; if (x.str !== undefined) return t === "string";
    if (x in PLACE) return false;
    if (t === "color") return this.color(x, look) !== undefined; if (t === "points") return !!point(x, look);
    if (t === "number") return number(x, look) !== undefined; if (t === "point") return (point(x, look) ?? number(x, look)) !== undefined;
    return !x.includes(",");
  }

  /** a place by name, as a point of `node`'s own frame: `x,y`, a point or part of it (`neck`, `head.top`), or of those around it */
  where(w, node, stmt, look) {
    const p = point(w, look); if (p) return p;
    const path = w.split(".");
    for (let n = node; n; n = n.parent) {
      let c = n, m = I, ok = true, pt = null;
      for (let i = 0; i < path.length; i++) {
        const q = c.points.get(path[i]);
        if (q && i === path.length - 1) { pt = q; break; }
        const k = this.kid(c, path[i]); if (!k) { ok = false; break; }
        m = mul(m, this.matrixTo(c, k)); c = k;
      }
      if (!ok && ["top", "bottom", "left", "right", "middle"].includes(path.at(-1)) && path.length > 1) {   // of a part of many shapes: of its whole reach
        let g = n, k = I; for (const q of path.slice(0, -1)) { const h = this.kid(g, q); if (!h) { g = null; break; } k = mul(k, this.matrixTo(g, h)); g = h; }
        if (g?.items.length) { const [a, b, x, y] = boxOf(g.items.flatMap((it) => this.outlines(it))); pt = { top: [(a + x) / 2, b], bottom: [(a + x) / 2, y], left: [a, (b + y) / 2], right: [x, (b + y) / 2], middle: [(a + x) / 2, (b + y) / 2] }[path.at(-1)]; m = k; ok = true; }
      }
      if (!ok) continue;
      const world = mul(n.world, m), v = ap(mul(inv(node.world), world), pt ?? [0, 0]); if (pt?.turn !== undefined) v.turn = pt.turn + (Math.atan2(m[1], m[0]) / RAD); return v;
    }
    fail(stmt, `no place '${w}' (points: ${[...node.points.keys()].join(" ") || "none"}; parts: ${node.parts.map((x) => x.name).join(" ") || "none"})`);
  }

  addPart(node, p, ctx, look, target0) {
    // a kind given by a setting (`beak: bill` with bill = beak-hook)
    let kind = p.kind; const v = /^[A-Za-z_]\w*$/.test(kind) && !SHAPES[kind] ? p.klook(kind) : undefined; if (typeof v === "string" && !isColor(v)) kind = v; if (kind === "none" || v === "none" || v === false) return;
    if (typeof kind !== "string") fail(p.s, `a kind's name, not '${kind}'`);
    // the words for repeating are read before the part is made (they give it i, n, t)
    const pre = {}; for (const a of p.args) { const w = a.words; for (let i = 0; i < w.length; i++) if (["x", "around", "mirror", "step", "fan", "first", "upright", "spin"].includes(w[i])) { if (w[i] === "mirror" || w[i] === "upright") pre[w[i]] = true; else if (w[i + 1] !== undefined) { const q = point(String(w[i + 1]), a.look) ?? number(String(w[i + 1]), a.look); if (q !== undefined) pre[w[i]] = q; } } }
    const n = Math.max(0, Math.round(pre.x ?? pre.around ?? 1)), sides = pre.mirror ? 2 : 1;
    const marks = p.mark || p.args.some((a) => a.words.includes("mark") || a.words.includes("on"));
    let box; const boxVars = (k) => { if (!["left", "right", "top", "bottom", "width", "height"].includes(k)) return undefined;
      if (!marks) return ctx.boxOf?.(k);
      box ??= this.reach(node, p); return { left: box[0], top: box[1], right: box[2], bottom: box[3], width: box[2] - box[0], height: box[3] - box[1] }[k]; };
    const made = [];
    for (let i = 0; i < n; i++) for (let side = 0; side < sides; side++) {
      const vars = pre.x !== undefined || pre.around !== undefined || pre.mirror ? { i, n, t: n > 1 ? i / (n - 1) : 0, side: side ? -1 : 1 } : null, outer = vars && p.args[0]?.look("i"); if (typeof outer === "number") vars.j = outer;   // (j: the i of the repeat round this one)
      // (a name in a repeated part: the repeat's i, t, side and n -- but a setting `n` of the writer's own is that)
      const wrap = (lk) => Object.assign((k) => (vars && k in vars && !(k === "n" && lk.owns?.("n")) ? vars[k] : undefined) ?? lk(k) ?? boxVars(k), { owns: lk.owns });
      const args = p.args.map((a) => ({ words: a.placeOnly ? this.onlyPlace(a.words) : a.words, look: wrap(a.look), stmt: a.stmt }));
      const extra = p.extra.map((e) => ({ ...e, look: wrap(e.look) }));
      const child = this.make(kind, args, { parent: node, name: p.name, look, near: p.near, depth: ctx.depth + 1, extra, stmt: p.s, boxOf: boxVars,
        preplace: (c, place, base, val) => this.settle(c, place, base, val, node, p, { i, n, side, pre }) });
      if (child.place.if && !child.place.if.value) continue;
      made.push(child); node.parts.push(child);
      this.paint(node, child, p, target0);
    }
  }
  onlyPlace(w) { const out = []; for (let i = 0; i < w.length; i++) if (w[i] in PLACE) { if (w[i] === "from") { const t = w.indexOf("to", i); out.push(...w.slice(i, t + 2)); i = t + 1; } else { out.push(w[i]); if (PLACE[w[i]]) out.push(w[++i]); } } return out; }

  /** the part's transform: from its own frame to its parent's */
  settle(c, P, base, val, node, p, { i, n, side, pre }) {
    let m = I; const s = P.size?.value, look = P.at?.look;
    let at = [0, 0], turn = P.turn?.value ?? 0;
    if (P.at) { at = this.where(P.at.raw, node, P.at.stmt, P.at.look); if (at.turn !== undefined) turn += at.turn; }
    if (P.by) { const b = PT(P.by.value); at = [at[0] + b[0], at[1] + b[1]]; }
    if (P.from) {
      const [a, b] = P.from.words.map((w) => this.where(w, node, P.from.stmt, P.from.look)), L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const tip = base.tip ? base.tip(Object.fromEntries(Object.keys(base.set).map((k) => [k, val(k)]))) : [val("len") ?? fail(P.from.stmt, `${c.kind} has no length (a setting 'len') to lay from a point to a point`), 0];
      at = a; turn += Math.atan2(b[1] - a[1], b[0] - a[0]) / RAD; const k = L / (Math.hypot(...tip) || 1);
      m = base.stretch || val("stretch") ? scale(k, 1) : scale(k);
    }
    if (P.skew) m = mul([1, 0, Math.tan(P.skew.value * RAD), 1, 0, 0], m);
    if (P.flip) m = mul(scale(-1, 1), m); if (P.flipv) m = mul(scale(1, -1), m);
    if (s !== undefined) m = mul(scale(...PT(s)), m);
    if (P.x && P.step) { const d = PT(P.step.value); at = [at[0] + d[0] * i, at[1] + (Array.isArray(P.step.value) ? d[1] * i : 0)]; }
    if (P.x && P.spin) turn += P.spin.value * i;
    if (P.around) {   // n round the place, first at `start` (up is -90), over `span` degrees; the part's +x points outward
      const span = P.fan?.value ?? 360, a = (P.first?.value ?? -90) + (span >= 360 ? span * i / n : n > 1 ? span * (i / (n - 1) - .5) : 0);
      const off = P.by ? PT(P.by.value) : [0, 0], c0 = [at[0] - off[0], at[1] - off[1]], o = ap(rot(a), off);
      m = mul(mul(shift(c0[0] + o[0], c0[1] + o[1]), rot((P.upright ? 0 : a) + turn)), m);
    } else m = mul(mul(shift(...at), rot(turn)), m);
    if (P.level) { const w = node.world, g = gain(w), u = inv([w[0] / g, w[1] / g, w[2] / g, w[3] / g, 0, 0]), e = [m[4], m[5]]; m = mul(u, [m[0], m[1], m[2], m[3], 0, 0]); m[4] = e[0]; m[5] = e[1]; }
    if (side) m = mul(scale(-1, 1), m);
    c.m = m; c.world = mul(node.world, m);
  }

  /** the reach of what a mark is painted on, in the frame the mark is written in (left top right bottom width height) */
  reach(node, p) { const t = this.target(node, p, node.base.group ? undefined : node.items[0]), m = t.node === null ? I : mul(inv(node.world), this.frameOf(t));
    return boxOf((t.node ? [t] : t.items).flatMap((it) => this.outlines(it, m))); }
  outlines(it, m = I) { return it.node ? [map(it.path, m)] : (it.window ? it.items.slice(0, 1) : it.items).flatMap((x) => this.outlines(x, mul(m, it.m))); }
  /** what a mark is painted on: the part named by `on`, the shape it is written under, or the shape painted before it */
  target(node, p, target0) {
    let on; for (const a of p.args) { const i = a.words.indexOf("on"); if (i >= 0) on = a.words[i + 1]; }
    if (on) { let n = node; for (const k of on.split(".")) { let q = this.kid(n, k); for (let u = n.parent; !q && u; u = u.parent) q = this.kid(u, k); if (!q) fail(p.s, `no part '${k}' to paint on`); n = q; } return this.own(node, n); }
    if (target0) return target0;
    if (node.base.fused) return { node: null, items: node.items, fusedOf: node, marks: (node.fusedMarks ??= []) };
    const prev = node.items.filter((x) => !x.isMark).at(-1); if (!prev) fail(p.s, "nothing painted yet to mark");
    return prev;
  }
  own(node, part) { return part.items.length === 1 && part.items[0].node === part ? Object.assign(part.items[0], {}) : part.group ?? fail(null, `cannot paint on ${part.name}`); }

  /** put a made part among its parent's painted things */
  paint(node, child, p, target0) {
    const P = child.place, mark = p.mark || P.mark || P.on;
    const g = { items: child.items, m: child.m, name: child.name, part: child, tone: P.tone?.value ?? 0, fade: P.fade?.value ?? 1, melt: !!P.melt, edge: P.edge?.value, fused: child.base.fused, window: child.base.window, marks: child.fusedMarks ?? (child.base.fused ? (child.fusedMarks = []) : []), isMark: !!mark };
    child.group = g;
    if (mark) {
      const t = this.target(node, p, target0);
      if (t.node === null) { t.marks.push(g); return; }
      // the mark is written in this node's frame, the shape painted in its own: carry it over
      const from = this.frameOf(t), rel = mul(inv(from), node.world); g.m = mul(rel, g.m); (t.marks ??= []).push(g); return;
    }
    // (under or over a part of an owner further out: a wig's back goes under the head it is laid on; alone, just behind)
    if ((P.under || P.over) && !node.items.some((x) => x.name === (P.under ?? P.over).raw)) {
      const w = (P.under ?? P.over).raw; let u = node.parent; while (u && !u.items.some((x) => x.name === w)) u = u.parent;
      if (u) { const k = u.items.findIndex((x) => x.name === w); g.m = mul(mul(inv(u.world), node.world), g.m); u.items.splice(P.under ? k : k + 1, 0, g); return; }
      (node.later ??= []).push([g, w, P.over ? 1 : 0, p]); return;
    }
    const near = (w) => node.items.findIndex((x) => x.name === w);
    if (P.behind) { const k = node.behind ?? (node.base.window ? 1 : 0); node.items.splice(node.base.group ? k : 0, 0, g); node.behind = k + 1; }
    else if (P.under) node.items.splice(near(P.under.raw), 0, g);
    else if (P.over) node.items.splice(near(P.over.raw) + 1, 0, g);
    else node.items.push(g);
  }
  frameOf(t) { return t.node ? t.node.world : t.part.world; }

  // ---- drawing ------------------------------------------------------------------------------------------------------------
  build(id) {
    const def = typeof id === "string" ? this.find(id) ?? fail(null, "no picture " + id) : id;
    const node = this.make(def.id, [], { depth: 0, near: def.file, name: def.name, stmt: def });
    const P = node.place, m = mul(mul(rot(P.turn?.value ?? 0), scale(...PT(P.size?.value ?? 1))), P.flip ? scale(-1, 1) : I);
    return { def, node, root: { items: node.items, m, name: def.name, part: node, tone: P.tone?.value ?? 0, fade: P.fade?.value ?? 1, fused: node.base.fused, window: node.base.window, marks: node.fusedMarks ?? [] }, meta: this.meta(def) };
  }
  /** every part's path of names in a picture: head, head.eye ... */
  names(id) { const out = []; const go = (n, pre) => { for (const c of n.parts) { const dim = c.kind === "fused" || c.kind === "group", k = pre + c.name; if (!out.includes(k)) out.push(k); go(c, dim ? pre : k + "."); } }; go(this.build(id).node, ""); return out; }

  svg(id, opt = {}) {
    const { def, root, node, meta } = this.build(id), show = opt.show ?? meta.show;
    // the frame: the whole picture's reach, or the shown part's surroundings
    let lit = null;
    if (show) { lit = new Set(); for (const s of String(show).split(/\s+/)) { let found = false; const go = (n, path) => { for (const c of n.parts) { if (c.name === path[0]) { if (path.length === 1) { lit.add(c); found = true; } else go(c, path.slice(1)); } else if (c.kind === "fused" || c.kind === "group") go(c, path); } }; go(node, s.split(".")); if (!found) fail(def, `no part '${s}' to show`); } }
    const reach = []; let litReach = [];
    const marked = (g, m, on) => { const k = mul(m, g.m), o = on || lit.has(g.part); for (const x of g.items) if (x.node) { if (o) litReach.push(map(x.path, k)); } else marked(x, k, o); };
    const walk = (it, m, on) => { if ((it.place ?? it.part?.place)?.beyond) return; if (it.node) { const q = map(it.path, m), bare = it.color === "none" && !it.stroke && it.place.edge?.value === "none"; if (!bare) reach.push(q); if (on) litReach.push(q);
      if (lit) for (const g of it.marks) marked(g, m, on); return; } const k = mul(m, it.m), o = on || lit?.has(it.part); for (const x of it.window && !o && !lit ? it.items.slice(0, 1) : it.items) walk(x, k, o); if (lit) for (const g of it.marks ?? []) marked(g, k, o); };
    walk(root, I, false);
    let [a, b, c, d] = boxOf(reach); if (a === c && b === d) fail(def, "an empty picture");
    let fitTo = +(meta.fit ?? 1) * .85 * SIZE; const zoom = +(opt.zoom ?? meta.zoom ?? 0);
    if (zoom && litReach.length) {
      // (a mark's part has no reach of its own in the walk; it is in the shapes')
      const [p, q, r, s] = boxOf(litReach), h = Math.max(r - p, s - q) * zoom / 2; [a, b, c, d] = [(p + r) / 2 - h, (q + s) / 2 - h, (p + r) / 2 + h, (q + s) / 2 + h]; fitTo = 224; }
    const k = fitTo / Math.max(c - a, d - b), stand = !zoom && meta.stand !== undefined && meta.stand !== "no", h = (d - b) * k;
    // (@canvas 1024,768: a sheet of that size, drawn as it is written, not fitted -- the walk sheets)
    const [W, H] = meta.canvas ? String(meta.canvas).split(",").map(Number) : [SIZE, SIZE];
    const top = stand ? GROUND - h : (SIZE - h) / 2, F = meta.canvas ? I : [k, 0, 0, k, SIZE / 2 - (a + c) / 2 * k, top - b * k];
    const out = [], defs = []; let clips = 0; const f = (v) => { const s = v.toFixed(1); return s.endsWith(".0") ? s.slice(0, -2) : s === "-0.0" ? "0" : s; };
    const dOf = (p) => { let s = ""; for (const [c, ...n] of p) { s += c; for (let i = 0; i < n.length; i += 2) s += (i ? " " : "") + f(n[i]) + "," + f(n[i + 1]); } return s; };
    const pale = (c) => c === "none" ? c : mix(tone(c, 45), "#efece4", .62);
    const clip = (paths) => { const id = "c" + ++clips; defs.push(`<clipPath id="${id}">${(paths.length > 1 ? paths.map(oneWay) : paths).map((p) => `<path d="${dOf(p)}"/>`).join("")}</clipPath>`); return id; };
    // phase: undefined draws fill and outline; "edge" the wide outline of a fused shape; "fill" its fill and marks
    const draw = (it, m, st, phase) => {
      if (it.node) {
        const P = it.place, col = (c) => { c = tone(c, st.tone + (P.tone?.value ?? 0)); return lit && !st.lit ? pale(c) : c; };
        const path = map(it.path, m), color = col(it.color), fade = P.fade?.value ?? 1, op = fade < 1 ? ` opacity="${f2(fade)}"` : "";
        if (it.text) { if (phase === "edge") return; const s = it.text, t = m.map((v) => +v.toFixed(3)); out.push(`<text transform="matrix(${t.join(" ")})" font-family="${s.script ? "cursive" : s.serif ? "Georgia, 'DejaVu Serif', serif" : "'DejaVu Sans', Verdana, sans-serif"}"${s.bold ? ' font-weight="bold"' : ""} font-size="${s.tall}" text-anchor="middle" y="${f(s.tall * .36)}" fill="${color}"${op}>${esc(s.words)}</text>`); return; }
        if (it.stroke) { if (phase !== "edge") out.push(`<path d="${dOf(path)}" fill="none" stroke="${color}" stroke-width="${f(Math.max(.8, it.wide * gain(m)))}" stroke-linecap="round" stroke-linejoin="round"${op}/>`); return; }
        const [x0, y0, x1, y1] = boxOf([path]), least = Math.min(x1 - x0, y1 - y0), auto = least > 26 ? EDGE : least < 5 ? 1.2 : 1.2 + (EDGE - 1.2) * (least - 5) / 21;
        const edgeC = P.edge?.value ?? st.edge, width = P.thick ? P.thick.value : auto, flat = st.mark && !P.edge && !st.edge;
        const line = edgeC === "none" || flat ? null : edgeC ? col(edgeC) : color === "none" ? col("#2a2422") : lit && !st.lit ? mix(edgeOf(color), "#efece4", .55) : edgeOf(color);
        if (phase === "edge") { if (line) out.push(`<path d="${dOf(path)}" fill="${line}" stroke="${line}" stroke-width="${f(EDGE * 2)}" stroke-linejoin="round"/>`); return; }
        const stroke = line && phase !== "fill" ? ` stroke="${line}" stroke-width="${f(width)}" stroke-linejoin="round"` : "";
        const inside = it.marks.length || P.shaded || P.shine;
        if (!inside) { if (color !== "none" || stroke) out.push(`<path d="${dOf(path)}" fill="${color}"${stroke}${op}/>`); return; }
        if (fade < 1) out.push(`<g${op}>`);
        const sh = P.shaded?.value === true ? 16 : P.shaded?.value, id = "c" + ++clips; defs.push(`<clipPath id="${id}"><path id="p${id}" d="${dOf(path)}"/></clipPath>`);
        if (color !== "none") out.push(`<use href="#p${id}" fill="${sh ? tone(color, -sh) : color}"/>`);
        out.push(`<g clip-path="url(#${id})">`);
        if (sh) { const q = Math.min(x1 - x0, y1 - y0) * .13; out.push(`<use href="#p${id}" x="${f(-q)}" y="${f(-q * .7)}" fill="${color}"/>`); }
        for (const g of it.marks) draw(g, m, { ...st, mark: true, edge: undefined });
        if (P.shine) { const q = P.shine.value === true ? .5 : P.shine.value, w = x1 - x0, hh = y1 - y0; out.push(`<path d="${dOf(map(oval(w * .09, hh * .3), mul(shift(x0 + w * .24, y0 + hh * .38), rot(8))))}" fill="#ffffff" opacity="${f2(q)}"/>`); }
        out.push("</g>"); if (stroke) out.push(`<use href="#p${id}" fill="none"${stroke}/>`);
        if (fade < 1) out.push("</g>");
        return;
      }
      const M = mul(m, it.m), alone = isShape(it), s2 = { tone: st.tone + (alone ? 0 : it.tone),     // (a single shape's tone and fade are drawn by the shape itself)
        mark: st.mark, edge: it.edge ?? st.edge, lit: st.lit || lit?.has(it.part) };
      const see = it === root || !it.part || it.part.kind === "group" || it.part.kind === "fused", named = opt.names && !see && !phase && !st.mark;   // (groupings have no name to show)
      s2.path = see ? st.path : st.path ? st.path + "." + it.name : it.name; if (named) out.push(`<g data-part="${esc(s2.path)}">`);
      const faded = it.fade < 1 && !alone; if (faded) out.push(`<g opacity="${f2(it.fade)}">`);
      if (it.window && it.items.length) {
        const [frame, ...inner] = it.items, solid = (x, mm) => x.node ? [map(x.path, mm)] : x.items.flatMap((y) => solid(y, mul(mm, x.m)));
        draw(frame, M, { ...s2, edge: "none" }); out.push(`<g clip-path="url(#${clip(solid(frame, M))})">`); for (const x of inner) draw(x, M, s2); out.push("</g>");
        const e = frame.node ? frame : frame.items[0], c = e.color === "none" ? "#8a8376" : tone(e.color, s2.tone), E = e.place.edge?.value; if (E !== "none") out.push(`<path d="${dOf(solid(frame, M).flat())}" fill="none" stroke="${lit && !s2.lit ? pale(edgeOf(c)) : edgeOf(c)}" stroke-width="${EDGE}"/>`);
      } else if (it.fused && !phase) {
        // one outline round all: every shape's outline first, then every fill; parts not of the skin (melt no) after
        const skin = [], rest = [], marks = [];
        const gather = (g, m2, st2) => { for (const x of g.items) if (x.node || isShape(x) && !x.items[0].place.apart) skin.push([x, m2, st2]);
          else if (x.melt) { const st3 = { tone: st2.tone + x.tone, mark: st2.mark, edge: x.edge ?? st2.edge, lit: st2.lit || lit?.has(x.part), path: st2.path ? st2.path + "." + x.name : x.name }, m3 = mul(m2, x.m); gather(x, m3, st3); if (x.marks.length) marks.push([x, m3, st3]); }
          else rest.push([x, m2, st2]); };
        gather(it, M, s2); if (it.marks.length) marks.push([it, M, s2]);
        const solid = (x, mm) => x.node ? (x.stroke || x.text || x.color === "none" ? [] : [map(x.path, mm)]) : x.items.flatMap((y) => solid(y, mul(mm, x.m)));
        for (const q of skin) draw(...q, "edge"); for (const [x, m2, st2] of skin) { if (opt.names) out.push(`<g data-part="${esc(st2.path ? st2.path + "." + x.name : x.name ?? "")}">`); draw(x, m2, st2, "fill"); if (opt.names) out.push("</g>"); }
        if (marks.length) { const id = clip(skin.flatMap(([x, m2]) => solid(x, m2))); out.push(`<g clip-path="url(#${id})">`); for (const [g, m2, st2] of marks) for (const q of g.marks) draw(q, m2, { ...st2, mark: true, edge: undefined }); out.push("</g>"); }
        for (const q of rest) draw(...q);
      } else {
        for (const x of it.items) draw(x, M, s2, phase);
        if (it.marks?.length && phase !== "edge") { const solid = (x, mm) => x.node ? (x.stroke || x.text || x.color === "none" ? [] : [map(x.path, mm)]) : x.items.flatMap((y) => solid(y, mul(mm, x.m)));
          const id = clip(it.items.flatMap((x) => solid(x, M))); out.push(`<g clip-path="url(#${id})">`); for (const g of it.marks) draw(g, M, { ...s2, mark: true, edge: undefined }); out.push("</g>"); }
      }
      if (faded) out.push("</g>"); if (named) out.push("</g>");
    };
    if (stand) { let lo = Infinity, hi = -Infinity; for (const p of reach) for (const q of flatten(p, 4)) for (const [x, y] of q) if (y > d - (d - b) * .12) { lo = Math.min(lo, x); hi = Math.max(hi, x); }
      const w = Math.max((hi - lo) * 1.12, (c - a) * .4) * k * (+meta.stand || 1); out.push(`<ellipse cx="${f(((lo + hi) / 2) * k + F[4])}" cy="${GROUND}" rx="${f(w / 2)}" ry="${f(Math.min(13, w * .07))}" fill="#000" opacity="0.18"/>`); }
    if (zoom) { const id = clip([map(oval(120, 120), shift(128, 128))]); out.push(`<circle cx="128" cy="128" r="120" fill="#fbf9f4"/><g clip-path="url(#${id})">`); }
    draw(root, F, { tone: 0, path: "", lit: false });
    if (zoom) out.push(`</g><circle cx="128" cy="128" r="120" fill="none" stroke="#8a8376" stroke-width="3"/>`);
    return once(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">${def.title ? `<title>${esc(def.title)}</title>` : ""}${defs.length ? `<defs>${defs.join("")}</defs>` : ""}${out.join("")}</svg>\n`);
  }
}
const isShape = (g) => g.items.length === 1 && g.items[0].node === g.part;
const f2 = (v) => String(+(+v).toFixed(2));
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
