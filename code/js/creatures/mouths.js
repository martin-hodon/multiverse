// A MOUTH THAT OPENS (2026-12-31). A sculpted creature is one closed skin (bodymesh.js); here it is given a mouth without
// being modelled again: the skin is CUT along the lips and what lies under the cut hangs on one more bone, the JAW, turned
// about a hinge at the back of the head. Three steps, each its own function:
//
//   mouthSpec(def, body)      what the mouth is, from the shapes that draw the head: { bones, bone, hinge, tip, line, ... } or
//                             null (an insect, a snail). Plain data, kept on the body as `mouth`
//   withMouth(B, S, body)     where a body is dressed (bodyworker.js): the near and the far level cut, B.mouth the jaw's bone
//                             (the shape S is untouched, so the baked shapes serve as they are)
//   jawBone(out, o, h, m, a)  a frame's work (bodies.js place): the jaw's matrix from its head's, opened by a radians
//
// THE CUT. On the head's middle plane an axis runs from the hinge to the lips' front: u along it, v up from the lip line. A
// vertex's share of the jaw is a function of where it is alone -- 1 under the lips, 0 over them, and round the CORNER of
// the mouth, where the two meet, eased through one half: cheeks that stretch. So nothing tears, and closed (a = 0) the
// animal is what it was to the last vertex. Triangles across the lip line, before the corner, are split on it; between the
// two lips goes a lining, dark, folded inside the head while the mouth is shut.
// A BIRD's bill is two horns of its own (sharp.js): the lower one goes with the jaw whole, and nothing is cut.
//
// Said in an asset when its own shapes do not tell it well: "mouth": false, or { "open": degrees, "corner": how far back the
// lips part (a share of the way from their front to the hinge), "share": how high the lips lie in the muzzle, 0 its underside }
import { DEG, lerp, smoothstep as smooth } from "../base/num.js";

const UPPER_BILL = /^e?(upper(Bill)?|bill|billA|beak)$/, LOWER_BILL = /^e?lower(Bill)?$/;
const FACE = /snout|muzz|beak|bill|upLip/i, JAW = /jaw|chin|mandib/i, LIPS = /^(L3)?(mouth|lipLine|lipCut|lip$|jaw$|gape)/i;   // (by the shapes' names)
// how wide, and how far back the lips part
const GAPES = { bill: { open: 26 }, graze: { open: 15, corner: .42, share: .36 }, bite: { open: 30, corner: .66, share: .36 } };

const middle = (p) => p.c ?? (p.a && p.b ? p.a.map((v, i) => (v + p.b[i]) / 2) : null);

export function mouthSpec(def, body) {
  const own = def.mouth;
  if (own === false) return null;
  const shapes = [...body.prims, ...(body.details ?? [])].filter((p) => p.id);
  const lower = shapes.find((p) => p.type === "horn" && LOWER_BILL.test(p.id)), upper = lower && shapes.find((p) => p.type === "horn" && UPPER_BILL.test(p.id) && p.bone === lower.bone);
  const round2 = (v) => v.map((x) => +x.toFixed(5));
  if (upper) return { ...GAPES.bill, ...own, bone: body.bones.indexOf(lower.bone), hinge: round2(lower.pts[0].slice(0, 2)), bill: { lower: lower.pts.map(round2), upper: upper.pts.map(round2) } };
  const face = shapes.filter((p) => FACE.test(p.id) && !p.sub), jaw = shapes.filter((p) => JAW.test(p.id) && p.op !== "sub" && p.op !== "paint");
  if (!(face.length ? jaw.length || def.rig || def.parts?.some((p) => p.id === "head") : jaw.length)) return null;
  const bone = body.bones.indexOf(face[0]?.bone ?? "head");
  if (bone < 0) return null;
  // the lips where the shapes draw them: a line painted, or carved
  const line = shapes.filter((p) => LIPS.test(p.id) && (p.op === "sub" || p.op === "paint" || p.type === "tube") && (p.pts || p.op === "sub"))
    .flatMap((p) => (p.pts ? p.pts.map((q) => q.slice(0, 2)) : middle(p) ? [middle(p).slice(0, 2)] : [])).map(round2);
  return { ...(def.graze ? GAPES.graze : GAPES.bite), ...own, bone, kin: kinOf(def, body, bone), ...(line.length > 1 ? { line } : {}) };
}
// the bones that go with the head (its snout, cheeks, a rig's own jaw), not those that move for themselves
function kinOf(def, body, bone) {
  const at = new Map((def.parts ?? []).map((p) => [p.id, p])), head = body.bones[bone], out = [bone];
  body.bones.forEach((id, i) => { let p = at.get(id); if (i !== bone && p && !p.anim && !/ear|eye|horn|antler/i.test(id)) for (p = at.get(p.parent); p; p = at.get(p.parent)) { if (p.id === head) { out.push(i); break; } } });
  return out;
}

// THE MOUTH'S FRAME, from the skin itself: the axis from the hinge to the lips' front, the lip line over it, the corner
function frameOf(M, body, L, nv) {
  const H0 = body.rest[M.bone], kin = new Set(M.kin), P = L.pos, on = [];
  for (let v = 0; v < nv; v++) { let w = 0; for (let k = 0; k < 4; k++) if (kin.has(L.skinIndex[4 * v + k])) w += L.skinWeight[4 * v + k]; if (w > .6) on.push(v); }
  if (on.length < 60) return null;
  let far = 0, wide = 0; for (const v of on) wide = Math.max(wide, Math.abs(P[3 * v + 2]));
  // (the front of the face: the point farthest out from the head's joint, ahead of it, near the middle plane)
  let tip = null;
  for (const v of on) { const x = P[3 * v] - H0[0], y = P[3 * v + 1] - H0[1]; if (x <= 0 || y > .35 * x || Math.abs(P[3 * v + 2]) > wide * .4) continue; const d = x * x + y * y; if (d > far) { far = d; tip = [P[3 * v], P[3 * v + 1]]; } }
  if (!tip) return null;
  const len = Math.sqrt(far), a = [(tip[0] - H0[0]) / len, (tip[1] - H0[1]) / len], n = [-a[1], a[0]], uv = (x, y) => [(x - H0[0]) * a[0] + (y - H0[1]) * a[1], (x - H0[0]) * n[0] + (y - H0[1]) * n[1]];
  // (its profile in the middle plane: the under and the upper side at stations along the axis)
  const N = 14, lo = new Array(N).fill(Infinity), hi = new Array(N).fill(-Infinity);
  for (const v of on) { const [u, w] = uv(P[3 * v], P[3 * v + 1]), i = Math.floor(u / len * N); if (i < 0 || i >= N) continue; if (w < lo[i]) lo[i] = w; if (w > hi[i]) hi[i] = w; }
  const pts = [];
  if (M.line) for (const q of M.line) { const p = uv(q[0], q[1]); if (p[0] > .1 * len) pts.push(p); }
  if (new Set(pts.map((p) => Math.round(p[0] / len * 40))).size < 2) { pts.length = 0; for (let i = Math.floor(N * .4); i < N - 1; i++) if (hi[i] > lo[i]) pts.push([(i + .5) / N * len, lo[i] + (hi[i] - lo[i]) * M.share]); }
  if (pts.length < 2) return null;
  const c = fit(pts, len), mid = Math.floor(N * .65);
  return { uv, len, c, corner: len * (1 - M.corner), high: Math.max(.05 * len, hi[mid] - lo[mid]), wide, on: new Set(on), H0, a, n };
}
// the lip line as a gentle curve v(u): a parabola laid through the points by least squares (a straight line through few)
function fit(pts, len) {
  const deg = pts.length > 4 ? 2 : 1, m = deg + 1, A = Array.from({ length: m }, () => new Array(m + 1).fill(0));
  for (const [u, v] of pts) { const x = u / len, b = [1, x, x * x]; for (let i = 0; i < m; i++) { for (let j = 0; j < m; j++) A[i][j] += b[i] * b[j] + (i === j && i === 2 ? 1e-3 : 0); A[i][m] += b[i] * v; } }
  for (let i = 0; i < m; i++) { const d = A[i][i] || 1e-12; for (let r = 0; r < m; r++) if (r !== i) { const f = A[r][i] / d; for (let k = i; k <= m; k++) A[r][k] -= f * A[i][k]; } }
  const q = A.map((r, i) => r[m] / (r[i] || 1e-12));
  return (u) => { const x = Math.max(.15, u / len); return q[0] + q[1] * x + (q[2] ?? 0) * x * x; };
}

export function withMouth(B, S, body) {
  const M = body.mouth;
  if (!M || !S?.lods) return B;
  const jaw = B.nb, done = M.bill ? B.lods.slice(0, 2).map((L, i) => hangBill(L, M, S.lods[i].pos.length / 3, jaw)) : openLips(B, S, body, M, jaw);
  if (!done) return B;
  if (!M.bill) done.lods.forEach((L, i) => { B.lods[i] = L; });
  B.nb = jaw + 1; B.mouth = { bone: M.bone, hinge: M.bill ? M.hinge : done.hinge, open: M.open * DEG };
  B.stats.tris = B.lods.map((L) => L.index.length / 3);
  return B;
}

// ---- a bird's bill ------------------------------------------------------------------------------------------------
// the pieces of a mesh past its skin (eyes, bills, claws, feathers): each a run of joined vertices
function piecesOf(L, from) {
  const V = L.pos.length / 3, up = new Int32Array(V).map((_, i) => i), I = L.index;
  const root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  for (let t = 0; t < I.length; t += 3) if (I[t] >= from) { const a = root(I[t]); up[root(I[t + 1])] = a; up[root(I[t + 2])] = a; }
  const out = new Map();
  for (let v = from; v < V; v++) { const r = root(v); if (!out.has(r)) out.set(r, []); out.get(r).push(v); }
  return [...out.values()];
}
const hang = (L, v, jaw, s) => {   // a vertex given to the jaw by the share s, the rest left to the bones it had
  let least = 0;
  for (let k = 0; k < 4; k++) { L.skinWeight[4 * v + k] *= 1 - s; if (L.skinWeight[4 * v + k] < L.skinWeight[4 * v + least]) least = k; }
  L.skinIndex[4 * v + least] = jaw; L.skinWeight[4 * v + least] = s;
  let sum = 0; for (let k = 0; k < 4; k++) sum += L.skinWeight[4 * v + k];
  for (let k = 0; k < 4; k++) L.skinWeight[4 * v + k] /= sum;
};
function hangBill(L, M, nv, jaw) {
  const off = (p, pts) => { let m = Infinity; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = d[0] ** 2 + d[1] ** 2 + d[2] ** 2 || 1e-12; const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1] + (p[2] - a[2]) * d[2]) / l)); m = Math.min(m, Math.hypot(a[0] + d[0] * t - p[0], a[1] + d[1] * t - p[1], a[2] + d[2] * t - p[2])); } return m; };
  let best = null, least = Infinity;   // (the piece that lies along the lower bill's line, not the upper's)
  for (const vs of piecesOf(L, nv)) {
    let lower = 0, upper = 0; for (const v of vs) { const p = [L.pos[3 * v], L.pos[3 * v + 1], L.pos[3 * v + 2]]; lower += off(p, M.bill.lower); upper += off(p, M.bill.upper); }
    lower /= vs.length; upper /= vs.length;
    if (lower < upper && lower < least) { least = lower; best = vs; }
  }
  for (const v of best ?? []) hang(L, v, jaw, 1);
  return L;
}

// ---- lips cut in the skin -----------------------------------------------------------------------------------------
const GUM = [.2, .045, .04], THROAT = [.035, .008, .008];   // (the lining's colours, linear)
function openLips(B, S, body, M, jaw) {
  const nvs = S.lods.map((L) => L.pos.length / 3), F = frameOf(M, body, B.lods[0], nvs[0]);
  if (!F) return null;
  const hinge = [F.H0[0] + F.n[0] * F.c(0), F.H0[1] + F.n[1] * F.c(0)];
  return { hinge, lods: B.lods.slice(0, 2).map((L, i) => cutLips(L, nvs[i], S.lods[i].tri.length / 3, body, M, F, jaw)) };
}
function cutLips(L, nv, nt, body, M, F, jaw) {
  const kin = new Set(M.kin), V = L.pos.length / 3, P = L.pos, U = new Float32Array(V), W = new Float32Array(V);
  for (let v = 0; v < V; v++) { const [u, w] = F.uv(P[3 * v], P[3 * v + 1]); U[v] = u; W[v] = w - F.c(u); }
  const own = (v) => { let w = 0; for (let k = 0; k < 4; k++) if (kin.has(L.skinIndex[4 * v + k])) w += L.skinWeight[4 * v + k]; return w; };
  // the jaw's share at a point: how far along (0 at the hinge), which side of the lips, and the corner's stretched cheek
  const part = F.len * .16, band = F.high * .5;
  const shareAt = (u, w, under) => { const g = smooth(0, F.corner * .9, u), tight = (1 - smooth(F.corner, F.corner + part, u)) * (1 - smooth(0, band, Math.abs(w))) * .5; return g * (under ? 1 - tight : tight); };
  const share = new Float32Array(V);
  for (let v = 0; v < nv; v++) if (U[v] > 0) share[v] = shareAt(U[v], W[v], W[v] < 0) * smooth(.3, .8, own(v));
  // (teeth, whiskers, a painted lip's strip: each goes where it is rooted; one lying along the lips, by its vertices)
  for (const vs of piecesOf(L, nv)) {
    if (!own(vs[0])) continue;
    const r = vs.slice(0, 3), u = r.reduce((s, v) => s + U[v], 0) / r.length, w = r.reduce((s, v) => s + W[v], 0) / r.length;
    let u0 = Infinity, u1 = -Infinity; for (const v of vs) { u0 = Math.min(u0, U[v]); u1 = Math.max(u1, U[v]); }
    if (u1 - u0 > .4 * F.len && Math.abs(w) < .3 * F.high) { for (const v of vs) if (U[v] > 0) share[v] = shareAt(U[v], W[v], false); }
    else if (u > 0) { const s = shareAt(u, w, w < 0); for (const v of vs) share[v] = s; }
  }
  // the triangles across the lips, before the corner: split on the line
  const I = L.index, tris = [], extra = [], cuts = new Map(), under = (v) => W[v] < 0;
  const cutOf = (a, b) => {   // the point of the edge a-b on the line: its two lips (upper, lower) and its lining's three
    if (a > b) [a, b] = [b, a];
    const key = a * V + b; let c = cuts.get(key);
    if (c) return c;
    const t = W[a] / (W[a] - W[b]), u = lerp(U[a], U[b], t), near = t < .5 ? a : b, k = smooth(.3, .8, lerp(own(a), own(b), t));
    const s = [shareAt(u, 0, false) * k, shareAt(u, 0, true) * k], id = V + extra.length;
    extra.push({ a, b, t, near, s: s[0] }, { a, b, t, near, s: s[1] },   // (the lips, as the skin is there)
               { a, b, t, near, s: s[0], colour: GUM }, { a, b, t, near, s: (s[0] + s[1]) / 2, colour: THROAT, deep: u }, { a, b, t, near, s: s[1], colour: GUM });
    cuts.set(key, c = { up: id, down: id + 1, in: [id + 2, id + 3, id + 4], u });
    return c;
  };
  for (let f = 0; f < I.length; f += 3) {
    const T = [I[f], I[f + 1], I[f + 2]], n = f < 3 * nt ? under(T[0]) + under(T[1]) + under(T[2]) : 0;
    const across = n === 1 || n === 2, k = across ? T.findIndex((v) => under(v) === (n === 1)) : -1;   // (the vertex alone on its side)
    if (!across || Math.max(U[T[0]], U[T[1]], U[T[2]]) < F.corner || own(T[k]) < .5) { tris.push(...T); continue; }
    const [a, b, c] = [T[k], T[(k + 1) % 3], T[(k + 2) % 3]], p = cutOf(a, b), q = cutOf(a, c), low = n === 1, A = low ? "down" : "up", O = low ? "up" : "down";
    tris.push(a, p[A], q[A], b, c, q[O], b, q[O], p[O]);
    const [x, y] = low ? [p, q] : [q, p];   // (the lining faces out as the skin it hangs in does)
    for (const i of [0, 1]) tris.push(x.in[i + 1], x.in[i], y.in[i], x.in[i + 1], y.in[i], y.in[i + 1]);
  }
  return widened(L, V, extra, tris, share, jaw, F);
}
// the level with its new vertices, each between two old ones (paint and skin as they are there), and the jaw's shares laid on
function widened(L, V, extra, tris, share, jaw, F) {
  const n = V + extra.length, out = {};
  for (const [key, a] of Object.entries(L)) {
    if (key === "index" || !ArrayBuffer.isView(a)) { if (key !== "index" && key !== "half") out[key] = a; continue; }
    const m = a.length / V, b = new a.constructor(n * m), whole = key === "skinIndex" || key === "skinWeight" || key === "patId";
    b.set(a);
    extra.forEach((e, i) => { for (let k = 0; k < m; k++) b[(V + i) * m + k] = whole ? a[e.near * m + k] : a[e.a * m + k] + (a[e.b * m + k] - a[e.a * m + k]) * e.t; });
    out[key] = b;
  }
  extra.forEach((e, i) => {
    const v = V + i, l = Math.hypot(out.nor[3 * v], out.nor[3 * v + 1], out.nor[3 * v + 2]) || 1;
    for (let k = 0; k < 3; k++) out.nor[3 * v + k] /= l;
    if (!e.colour) return;
    out.col.set(e.colour, 3 * v); out.hair[v] = 0; out.wet[v] = .12; out.patId.fill(0, 3 * v, 3 * v + 3); out.patKT.fill(0, 3 * v, 3 * v + 3);
    if (e.deep !== undefined) {   // (inward and back: the depth of the mouth)
      const back = (e.deep - F.corner) * .45;
      out.pos[3 * v] -= F.a[0] * back; out.pos[3 * v + 1] -= F.a[1] * back; out.pos[3 * v + 2] *= .35;
    }
  });
  for (let v = 0; v < V; v++) if (share[v] > 1e-3) hang(out, v, jaw, share[v]);
  extra.forEach((e, i) => { if (e.s > 1e-3) hang(out, V + i, jaw, e.s); });
  out.index = Uint32Array.from(tris);
  return out;
}

// THE JAW'S MATRIX: its head's (at `h` in `out`), turned down about the hinge by `angle` -- all in the frame the skin was made in
export function jawBone(out, o, h, { hinge: [x, y] }, angle) {
  const c = Math.cos(angle), s = -Math.sin(angle), tx = x - c * x + s * y, ty = y - s * x - c * y;
  for (let r = 0; r < 3; r++) {
    const X = out[h + r], Y = out[h + 4 + r];
    out[o + r] = X * c + Y * s; out[o + 4 + r] = Y * c - X * s; out[o + 8 + r] = out[h + 8 + r]; out[o + 12 + r] = X * tx + Y * ty + out[h + 12 + r];
  }
  out[o + 3] = out[o + 7] = out[o + 11] = 0; out[o + 15] = 1;
}
