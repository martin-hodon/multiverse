// A ROW'S OWN PROPORTIONS (2027-01-01): a variant (creatures.js dressed) that stands in its base's plan but is built otherwise --
// a longer neck, shorter arms, a deep snout -- says so in a few numbers, and the whole drawing follows, bones and shapes alike:
//
//   "build": [ { "x": [[1.6, 1.6], [2.6, 3.4]] },                        STRETCHED: what lies at x 1.6 stays, what lay at 2.6 comes
//                                                                       to 3.4, between them evenly, beyond them only moved along
//              { "y": [[0, 0], [2.1, 1.7]] },                           (y: up; z: out to each side, from the middle)
//              { "on": "^head/", "at": [2.7, 2.9, 0], "by": 1.3 } ]      GROWN about a point: by 1.3, or [along, up, out]
//
// The steps are taken in their order, in the rest frame's metres. `on`: only what it finds in "bone/id" -- a shape by the bone it
// rides ("head/tooth3"), a piece of the rig by its own name twice ("neck/neck", "legF/legF", "legH/legH", "tail/tail",
// "armL/armL"). The variant's own `sculpt` is laid over the result: its shapes are written where they shall be. A radius takes the
// mean of the stretch across it, a turned ellipsoid keeps its turn. In a rig of parts, those that hang on a turned one (a
// pterosaur's wing) stay as they are.
const E = 1e-4, num = (p) => Array.isArray(p) && p.length >= 3 && p.slice(0, 3).every((v) => typeof v === "number");
const mean = (s) => Math.cbrt(s[0] * s[1] * s[2]);

function along(knots, v) {   // the place v comes to
  const last = knots.length - 1;
  if (v <= knots[0][0]) return v + knots[0][1] - knots[0][0];
  if (v >= knots[last][0]) return v + knots[last][1] - knots[last][0];
  const i = knots.findIndex((k) => v < k[0]), [a, A] = knots[i - 1], [b, B] = knots[i];
  return A + (v - a) / (b - a) * (B - A);
}
function mapOf({ at = [0, 0, 0], by, x, y, z }) {
  const B = typeof by === "number" ? [by, by, by] : by;
  return (p) => B ? p.map((v, i) => { const o = i === 2 && p[2] < 0 ? -at[2] : at[i]; return o + (v - o) * B[i]; })   // (a place off the middle: the same on the other side)
                  : [x ? along(x, p[0]) : p[0], y ? along(y, p[1]) : p[1], z ? Math.sign(p[2]) * along(z, Math.abs(p[2])) : p[2]];
}
const slopes = (f, p) => [0, 1, 2].map((i) => { const a = p.slice(0, 3), b = p.slice(0, 3); a[i] -= E; b[i] += E; return (f(b)[i] - f(a)[i]) / (2 * E); });
const moved = (f, p) => (num(p) ? [...f(p.slice(0, 3)), ...p.slice(3)] : p);
function line(f, pts) {   // points with a radius as their fourth: it takes the stretch square to the line
  return pts.map((p, i) => {
    const q = moved(f, p);
    if (!num(p) || typeof p[3] !== "number") return q;
    const a = pts[Math.max(i - 1, 0)], b = pts[Math.min(i + 1, pts.length - 1)], s = slopes(f, p), t = num(a) && num(b) ? [0, 1, 2].map((k) => b[k] - a[k]) : [0, 0, 0];
    const l = Math.hypot(...t), run = l ? Math.hypot(...t.map((v, k) => v * s[k])) / l : mean(s);
    q[3] = p[3] * Math.sqrt(s[0] * s[1] * s[2] / run);
    return q;
  });
}
function turned([x = 0, y = 0, z = 0] = []) {   // the three axes of a shape's `rot` (three's XYZ)
  const [a, b, c, d, e, g] = [x, y, z].flatMap((v) => [Math.cos(v * Math.PI / 180), Math.sin(v * Math.PI / 180)]);
  return [[c * e, a * g + b * d * e, b * g - a * d * e], [-c * g, a * e - b * d * g, b * e + a * d * g], [d, -b * c, a * c]];
}
function ellipsoid(f, c, r, rot) {   // from where the ends of its axes come to
  const ends = turned(rot).map((u, i) => [1, -1].map((s) => f(c.map((v, k) => v + s * r[i] * u[k])))), m = f(c);
  return { c: m.map((v, k) => v + ends.reduce((n, [a, b]) => n + (a[k] + b[k]) / 2 - v, 0)), r: ends.map(([a, b]) => Math.hypot(...a.map((v, k) => v - b[k])) / 2) };
}

const LINES = ["pts", "root", "edge", "roots", "tips"], THICK = ["k", "kc", "round", "thick", "swell"];
function shapeTo(f, q) {
  const o = { ...q }, first = [q.c, q.a, q.at, ...LINES.map((k) => q[k]?.[0]), q.strands?.[0]?.[0], q.rows?.[0]?.at].find(num);
  const s = first ? slopes(f, first) : [1, 1, 1], m = mean(s);
  for (const k of THICK) if (typeof q[k] === "number") o[k] = q[k] * m;
  if (q.fair) o.fair = typeof q.fair === "number" ? q.fair * m : { ...q.fair, ...(q.fair.r ? { r: q.fair.r * m } : {}) };
  for (const k of LINES) if (Array.isArray(q[k])) o[k] = line(f, q[k]);
  if (q.strands) o.strands = q.strands.map((l) => line(f, l));
  if (q.items) o.items = q.items.map((i) => shapeTo(f, i));
  if (q.type === "feathers") o.rows = q.rows.map((w) => { const t = slopes(f, w.at), d = w.dir ?? w.to.map((v, i) => v - w.at[i]), l = Math.hypot(...d) || 1, g = Math.hypot(...d.map((v, i) => v * t[i])) / l;
    return { ...w, at: moved(f, w.at), ...(w.to ? { to: moved(f, w.to) } : {}), ...(w.len ? { len: w.len * g } : {}), ...(w.w ? { w: w.w * mean(t) } : {}) }; });
  if (Array.isArray(q.r) && num(q.c)) return Object.assign(o, ellipsoid(f, q.c, q.r, q.rot));
  if (q.type === "cone") { const [a, b] = line(f, [[...q.a, q.ra], [...q.b, q.rb]]); return Object.assign(o, { a: a.slice(0, 3), ra: a[3], b: b.slice(0, 3), rb: b[3] }); }
  for (const k of ["a", "b", "c", "at"]) if (num(q[k])) o[k] = f(q[k]);   // (`at`: a face's whiskers)
  if (typeof q.r === "number") o.r = q.r * m;
  return o;
}

function bent(f, t) {   // a chain's arc laid through where its root, its middle and its tip come to
  const P = [0, .5, 1].map((u) => { const a = t.a0 + (t.a1 - t.a0) * u; return f([t.c[0] + t.R * Math.cos(a), t.c[1] + t.R * Math.sin(a), t.z ?? 0]); }), [A, B, C] = P;
  const D = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1])), q = P.map((p) => p[0] ** 2 + p[1] ** 2);
  if (Math.abs(D) <= 1e-9) return t;
  const c = [(q[0] * (B[1] - C[1]) + q[1] * (C[1] - A[1]) + q[2] * (A[1] - B[1])) / D, (q[0] * (C[0] - B[0]) + q[1] * (A[0] - C[0]) + q[2] * (B[0] - A[0])) / D];
  const a0 = Math.atan2(A[1] - c[1], A[0] - c[0]); let da = Math.atan2(C[1] - c[1], C[0] - c[0]) - a0;
  da -= 2 * Math.PI * Math.round(da / (2 * Math.PI));
  const m = mean(slopes(f, [t.c[0] + t.R * Math.cos(t.a0), t.c[1] + t.R * Math.sin(t.a0), 0]));
  return { ...t, c, R: Math.hypot(A[0] - c[0], A[1] - c[1]), a0, a1: a0 + da, r1: t.r1 * m, r2: t.r2 * m };
}
const ELLS = { body: ["rear"], front: ["front"] }, TAPERS = { neck: "neck" }, BALLS = { head: ["head", "eyes", "nose"] };
function rigTo(f, on, d) {
  const o = { ...d }, has = (id) => on(`${id}/${id}`);
  for (const [id, keys] of Object.entries(ELLS)) for (const k of keys) if (d[k] && has(id)) { const e = ellipsoid(f, d[k].slice(0, 3), d[k].slice(3)); o[k] = [...e.c, ...e.r]; }
  for (const [id, k] of Object.entries(TAPERS)) if (d[k] && has(id)) { const n = d[k], [a, b] = line(f, [[...n.slice(0, 3), n[6]], [...n.slice(3, 6), n[7]]]); o[k] = [...a.slice(0, 3), ...b.slice(0, 3), a[3], b[3]]; }
  for (const [id, keys] of Object.entries(BALLS)) for (const k of keys) if (d[k] && has(id)) o[k] = [...f(d[k].slice(0, 3)), d[k][3] * mean(slopes(f, d[k]))];
  if (d.legs) {
    const L = o.legs = { ...d.legs };
    for (const [id, k] of [["legF", "front"], ["legH", "hind"]]) if (L[k] && has(id)) { const [x, y, z, up] = L[k], hip = f([x, y, z]); L[k] = [...hip, hip[1] - f([x, y - up, z])[1]]; }
    if (has("legH")) {
      const s = slopes(f, [L.hind[0], E, L.hind[2]]), m = Math.sqrt(Math.abs(s[0] * s[2]));
      L.radii = L.radii.map((r) => r * m); L.foot = L.foot.map((r, i) => r * s[i]);
      if (L.toe) L.toe *= s[0];
      if (L.toes) L.toes = { ...L.toes, len: L.toes.len * m, r: L.toes.r.map((r) => r * m) };
    }
  }
  if (d.tail?.c && has("tail")) o.tail = bent(f, d.tail);
  if (d.extras) o.extras = d.extras.map((x) => {
    if (!on(`${x.id}/${x.id}`)) return x;
    if (x.from) { const [a, b] = line(f, [[...x.from, x.r1], [...x.to, x.r2 ?? x.r1]]); return { ...x, from: a.slice(0, 3), to: b.slice(0, 3), r1: a[3], r2: b[3] }; }
    if (x.ell) { const e = ellipsoid(f, x.ell.slice(0, 3), x.ell.slice(3)); return { ...x, ell: [...e.c, ...e.r] }; }
    return x.arc?.c ? { ...x, arc: bent(f, x.arc) } : x;
  });
  if (d.mount?.h && has("body")) o.mount = { ...d.mount, h: f([0, d.mount.h, 0])[1] };
  if (d.parts) {
    const was = new Map(), now = new Map(), still = new Set();
    o.parts = d.parts.map((p) => {
      const up = was.get(p.parent) ?? [0, 0, 0], at = p.pos.map((v, i) => v + up[i]);
      if (still.has(p.parent)) { still.add(p.id); return p; }
      if (p.rot?.some((v) => v)) still.add(p.id);
      const go = has(p.id) ? f : (v) => v, to = go(at), s = slopes(go, at), m = mean(s), base = now.get(p.parent) ?? [0, 0, 0], size = { ...p.size };
      was.set(p.id, at); now.set(p.id, to);
      for (const k of ["r", "r1", "r2", "h"]) if (size[k]) size[k] *= m;
      if (size.len) size.len *= p.geomRot ? s[0] : s[1];
      if (!p.rot) for (const k of ["a", "b", "c"]) if (num(size[k])) size[k] = go(size[k].map((v, i) => v + at[i])).map((v, i) => v - to[i]);
      return { ...p, pos: to.map((v, i) => v - base[i]), size, ...(p.pivot ? { pivot: p.pivot.map((v, i) => v * s[i]) } : {}) };
    });
    if (d.flags?.legLen && has("body")) o.flags = { ...d.flags, legLen: f([0, d.flags.legLen, 0])[1] - f([0, 0, 0])[1] };
  }
  return o;
}

export const proportioned = (def, steps) => steps.reduce((d, step) => {
  const f = mapOf(step), find = step.on ? new RegExp(step.on) : null, on = (name) => !find || find.test(name), o = rigTo(f, on, d), S = d.sculpt;
  if (!S) return o;
  o.sculpt = { ...S, shape: S.shape.map((q) => (on(`${q.bone ?? "body"}/${q.id}`) ? shapeTo(f, q) : q)) };
  if (num(S.eyes?.at) && on(`${S.eyes.bone ?? "head"}/eyes`)) o.sculpt.eyes = { ...S.eyes, at: f(S.eyes.at), ...(num(S.eyes.from) ? { from: f(S.eyes.from) } : {}), r: S.eyes.r * mean(slopes(f, S.eyes.at)) };
  return o;
}, def);
