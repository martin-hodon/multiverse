// THE WAYS THROUGH THE TREES (2026-12-31): what a climber can stand on, from the trees as the world keeps them (index.html
// treeCol: { x, z, r, h, trunk, boughs }, their centrelines in world space) -- a trunk by height and by the side of it, its
// near-level boughs joined end to end into LINES to walk along, and where from one line another is a leap away. Every place is a
// FRAME: { p: the point on the bark, f: the way along, u: out of the bark } (treefolk.js stands a body on it).

const len = Math.hypot, STEP = .45;   // (metres between the places tried for a leap)
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const unit = (v) => { const l = len(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
export const across = (v, f) => unit(add(v, f, -dot(v, f)));   // (v made square to f)
export const UP = [0, 1, 0];

// the stem a climber climbs: a tree of several (a birch clump, an olive) lists them one after the other -- its first, foot to top
const stemOf = (tr) => {
  if (tr.stem) return tr.stem;
  const T = tr.trunk ?? [], end = T.findIndex((g, i) => i && len(...sub(g.a, T[i - 1].b)) > .1);
  return (tr.stem = end < 0 ? T : T.slice(0, end));
};
// the trunk at height y above its foot: its axis there, the bark's radius, the way it leans
export function trunkAt(tr, y) {
  const T = stemOf(tr);
  if (!T.length) return { c: [tr.x, tr.y0 + y, tr.z], r: tr.r, d: UP };
  const Y = T[0].a[1] + y, g = T.find((q) => Y <= q.b[1]) ?? T[T.length - 1];
  const u = Math.max(0, Math.min(1, (Y - g.a[1]) / Math.max(1e-6, g.b[1] - g.a[1]))), d = sub(g.b, g.a);
  return { c: add(g.a, d, u), r: g.r0 + (g.r1 - g.r0) * u, d: unit(d) };
}
export const trunkTop = (tr) => { const T = stemOf(tr); return T.length ? T[T.length - 1].b[1] - T[0].a[1] : tr.h * .5; };
// on the bark at height y, on the side a (radians round it), heading up (way 1) or down (-1)
export function trunkFrame(tr, y, a, way) {
  const k = trunkAt(tr, y), f = k.d.map((v) => v * way), u = across([Math.cos(a), 0, Math.sin(a)], k.d);
  return { p: add(k.c, u, k.r), f, u };
}

// a tree's bough LINES: segments that meet, end to end -- { tree, pts: [centre], r: [radius], s: [metres along], len }
const JOIN = .5;
export function boughLines(tr) {
  if (tr.lines) return tr.lines;
  const lines = [];
  for (const g of tr.boughs ?? []) {
    const L = lines[lines.length - 1], end = L?.pts[L.pts.length - 1];
    if (end && len(...sub(end, g.a)) < JOIN && dot(sub(g.b, g.a), sub(end, L.pts[L.pts.length - 2])) > 0) { L.pts.push(g.b); L.r.push(g.r1); }
    else lines.push({ tree: tr, pts: [g.a, g.b], r: [g.r0, g.r1] });
  }
  for (const L of lines) {
    L.s = [0]; for (let i = 1; i < L.pts.length; i++) L.s.push(L.s[i - 1] + len(...sub(L.pts[i], L.pts[i - 1])));
    L.len = L.s[L.s.length - 1];
    // (how it is reached from the trunk: the height it leaves it at, and the gap there -- a bough of a bough may be far from it)
    const y = L.pts[0][1] - (stemOf(tr)[0]?.a[1] ?? tr.y0), k = trunkAt(tr, y);
    L.y = y; L.gap = Math.max(0, len(L.pts[0][0] - k.c[0], L.pts[0][2] - k.c[2]) - k.r - L.r[0]);
  }
  return (tr.lines = lines.filter((L) => L.len > .8));
}
const lineAt = (L, s) => {
  let i = 1; while (i < L.s.length - 1 && L.s[i] < s) i++;
  const u = Math.max(0, Math.min(1, (s - L.s[i - 1]) / Math.max(1e-6, L.s[i] - L.s[i - 1])));
  return { c: add(L.pts[i - 1], sub(L.pts[i], L.pts[i - 1]), u), r: L.r[i - 1] + (L.r[i] - L.r[i - 1]) * u };
};
// on the bough s metres along, heading out (way 1) or in (-1), a body `span` long lying along it; side 1 on top of it, -1 hung below
export function boughFrame(L, s, way, span = .2, side = 1) {
  const k = lineAt(L, s), a = lineAt(L, Math.max(0, s - span / 2)).c, b = lineAt(L, Math.min(L.len, s + span / 2)).c;
  const f = unit(sub(b, a)).map((v) => v * way), u = across(UP, f).map((v) => v * side);
  return { p: add(k.c, u, k.r), f, u };
}

// THE WOOD a set of trees makes, for climbers who leap at most so far: near(tree) the trees a dash away, leaps(line) the places
// a leap leads to from it ({ s, to, at } -- from s metres along it to `at` metres along another line), worked out once each when asked
export function createWood(trees, { groundH, dash = [2, 18] }) {
  for (const tr of trees) tr.y0 = groundH(tr.x, tr.z);
  const nearOf = new Map(), leapsOf = new Map();
  const near = (tr) => {
    let n = nearOf.get(tr);
    if (!n) nearOf.set(tr, n = trees.filter((b) => { const d = len(b.x - tr.x, b.z - tr.z); return b !== tr && d > dash[0] && d < dash[1]; }));
    return n;
  };
  const places = (L) => (L.places ??= Array.from({ length: Math.max(2, Math.ceil(L.len / STEP)) }, (_, i) => i * STEP).filter((s) => s < L.len - .1).map((s) => ({ s, c: lineAt(L, s).c })));
  const leaps = (L, far) => {
    let m = leapsOf.get(L); if (!m) leapsOf.set(L, m = new Map());
    if (m.has(far)) return m.get(far);
    const out = [];
    for (const tr of [L.tree, ...near(L.tree)]) for (const K of boughLines(tr)) {
      if (K === L || len(...sub(K.pts[0], L.pts[0])) > K.len + L.len + far) continue;
      let best = null;
      for (const p of places(L)) for (const q of places(K)) {
        const d = len(...sub(q.c, p.c)), up = q.c[1] - p.c[1];
        if (d > .35 && d < far && up < far * .35 && (!best || d < best.d)) best = { s: p.s, to: K, at: q.s, d };
      }
      if (best) out.push(best);
    }
    m.set(far, out);
    return out;
  };
  return { trees, near, leaps, groves: trees.filter((t) => near(t).length) };
}
