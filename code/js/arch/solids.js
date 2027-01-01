// A MESH SAID BRIEFLY (2026-12-26, the user: a building should be short in its file and large only when it is drawn):
// `solids`, a list of rounds, lofts, rings and carved pieces, each with the places it stands at. Written by
// code/tools/archgen/solids.py, whose head says the format; skinned here as meshkit.py's Mesh.rings skins them.
import { walked } from "./carved.js";
const ABC = Array.from({ length: 92 }, (_, i) => String.fromCharCode(35 + i)).filter((c) => c !== "\\" && c !== "$").join(""), B = 45;   // (no $: a name in code/js/arch/text.js)
const DIGIT = new Uint8Array(128); for (let i = 0; i < ABC.length; i++) DIGIT[ABC.charCodeAt(i)] = i;

export function unpack(text) {
  const out = []; let v = 0, k = 1;
  for (let i = 0; i < text.length; i++) {
    const d = DIGIT[text.charCodeAt(i)];
    if (d >= B) { v += (d - B) * k; k *= B; }
    else { v += d * k; out.push(v % 2 ? -(v + 1) / 2 : v / 2); v = 0; k = 1; }
  }
  return out;
}
// rows of numbers, each said as its step from the row before, less the step `back` rows ago; a nought is followed by how
// many more (solids.py `packed`)
export function rowsOf(q) {
  if (!q?.packed) return q;
  const L = unpack(q.packed), D = [], n = q.row, back = q.back * n, out = [];
  if (q.runs) return runsOf(L, n).map((r) => r.map((v) => v / q.per));
  for (let i = 0; i < L.length; i++) { D.push(L[i]); if (L[i] === 0) for (let k = L[++i]; k > 0; k--) D.push(0); }
  if (back) for (let i = back; i < D.length; i++) D[i] += D[i - back];
  for (let i = n; i < D.length; i++) D[i] += D[i - n];
  for (let i = 0; i < D.length; i += n) out.push(D.slice(i, i + n).map((v) => v / q.per));
  return out;
}
// rows said as runs at equal steps (code/tools/archgen/solids.py `runs`): how many (0: one alone), how many runs side by side, and of each its first row and its last
function runsOf(L, n) {
  const out = []; let i = 0, o = Array(n).fill(0);
  const row = (from) => { const r = []; while (r.length < n) if (L[i]) r.push(L[i++]); else { for (let k = L[i + 1]; k >= 0; k--) r.push(0); i += 2; } return r.map((v, c) => v + from[c]); };
  while (i < L.length) {
    const m = L[i++] || 1, k = m > 1 ? L[i++] : 1, ends = [];
    for (let s = 0; s < k; s++) { o = row(o); ends.push([o, m > 1 ? row(o) : o]); }
    for (let j = 0; j < m; j++) for (const [a, b] of ends) out.push(a.map((v, c) => Math.floor(v + (b[c] - v) * j / Math.max(1, m - 1) + .5)));
  }
  return out;
}
// the heights of a `terrain`: rows with points left out (null)
export function heightsOf(q) {
  if (!q?.packed) return q;
  const L = unpack(q.packed), out = []; let row = [], o = 0;
  for (let i = 0; i < L.length; i++) {
    if (L[i] === 0) for (let k = L[++i]; k > 0; k--) row.push(null);
    else { o += L[i] > 0 ? L[i] - 1 : L[i]; row.push(o / q.per); }
    if (row.length === q.row) { out.push(row); row = []; }
  }
  return out;
}

const points = (s) => {   // [x, y, z, ...] of one solid about its place, and how many to the ring
  const out = [];
  if (s.round) {
    const n = Math.abs(s.sides), step = 2 * Math.PI / s.sides, t = (s.turn ?? 0) * Math.PI / 180;
    for (let i = 0; i < s.round.length; i += 2) for (let j = 0; j < n; j++) out.push(s.round[i] * Math.cos(t + step * j), s.round[i + 1], s.round[i] * Math.sin(t + step * j));
    return [out, n];
  }
  if (s.step === "turn") {
    for (let i = 0; i < s.on.length; i += 5) {
      const [y, x, z, k, turn] = s.on.slice(i, i + 5), a = turn * Math.PI / 180, c = k * Math.cos(a), d = k * Math.sin(a);
      for (let j = 0; j < s.loft.length; j += 2) out.push(x + c * s.loft[j] - d * s.loft[j + 1], y, z + d * s.loft[j] + c * s.loft[j + 1]);
    }
    return [out, s.loft.length / 2];
  }
  if (s.loft) {
    const O = s.loft, k = s.step ?? 5;
    for (let i = 0; i < s.on.length; i += k) for (let j = 0; j < O.length; j += 2) {
      const y = s.on[i], a = k === 1 ? O[j] : s.on[i + 1] + O[j] * s.on[i + 3], b = k === 1 ? O[j + 1] : s.on[i + 2] + O[j + 1] * s.on[i + 4];
      if (s.axis === "z") out.push(a, b, y); else if (s.axis === "x") out.push(y, b, a); else out.push(a, y, b);
    }
    return [out, O.length / 2];
  }
  const L = numbers(s.pts), n = s.rings, back = 3 * n, per = s.per ?? 1000;
  for (let i = 0; i < L.length; i++) L[i] += i >= back ? L[i - back] : i >= 3 ? L[i - 3] : 0;
  return [L.map((v) => v / per), n];
};
const faces = (s, V, n) => {   // its triangles; the middles of its caps are added to V
  const T = [];
  const m = V.length / 3 / n;
  for (let i = 0; i + 1 < m; i++) for (let j = 0; j < n; j++) { const a = i * n, b = a + n, k = (j + 1) % n; T.push(a + j, a + k, b + k, a + j, b + k, b + j); }
  if (s.caps !== 0) for (const [r, d] of [[0, 1], [m - 1, -1]]) {
    const o = r * n; let far = 0, x = 0, y = 0, z = 0;
    for (let j = o; j < o + n; j++) { far = Math.max(far, Math.hypot(V[3 * j] - V[3 * o], V[3 * j + 1] - V[3 * o + 1], V[3 * j + 2] - V[3 * o + 2])); x += V[3 * j]; y += V[3 * j + 1]; z += V[3 * j + 2]; }
    if (far < 5e-4) continue;
    if (n === 4) { if (d > 0) T.push(o + 3, o + 2, o + 1, o + 3, o + 1, o); else T.push(o, o + 1, o + 2, o, o + 2, o + 3); continue; }
    const c = V.length / 3; V.push(x / n, y / n, z / n);
    for (let j = 0; j < n; j++) { const p = o + (j + 1) % n, q = o + j; if (d > 0) T.push(c, p, q); else T.push(q, p, c); }
  }
  if (s.flip) for (let i = 0; i < T.length; i += 3) { const a = T[i]; T[i] = T[i + 2]; T[i + 2] = a; }
  return T;
};
const skinned = (s) => { const [V, n] = points(s); return [V, faces(s, V, n)]; };
const three = (text) => { const o = []; for (let i = 0; i < text.length; i++) { const d = DIGIT[text.charCodeAt(i)]; o.push(d >> 4, d >> 2 & 3, d & 3); } return o; };   // (carved.py `three`)
const sculpture = (s) => { const [P, T] = walked(three(s.walk), unpack(s.side), numbers(s.pts)), per = s.per ?? 1000; return [P.map((v) => v / per), T]; };
const placesOf = (s) => {
  if (typeof s.at !== "string") return s.at ?? [0, 0, 0];
  const L = unpack(s.at), per = s.pts === undefined ? 1000 : s.per ?? 1000; for (let i = 3; i < L.length; i++) L[i] += L[i - 3];
  return L.map((v) => v / per);
};
// SOLIDS OF ONE MAKE (2026-12-29; code/tools/archgen/alike.py): square struts from foot to head, `rods` half their thickness; and
// carved ones walked the same way, or rings of one size, their numbers one after the other in `many`
const BOX = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]].flatMap((q) => [q[0], q[2], q[1], q[0], q[3], q[2]]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// one strut: from `foot` on by `on`, `half` thick each way
function addRod(m, foot, on, half) {
  const l = Math.hypot(...on), d = on.map((v) => v / l), across = cross(d, Math.abs(d[1]) < .9 ? [0, 1, 0] : [1, 0, 0]), w = Math.hypot(...across), a = across.map((v) => v / w * half), b = cross(a, d), ix = new Array(8);
  [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([p, q], k) => { for (const e of [0, 1]) ix[k + 4 * e] = m.vert(...foot.map((v, c) => v + e * on[c] + p * a[c] + q * b[c])); });
  for (let k = 0; k < BOX.length; k += 3) m.tri(ix[BOX[k]], ix[BOX[k + 1]], ix[BOX[k + 2]]);
}
function addHoops(m, s) {   // (round each level of a `loft`)
  const [V, n] = points(s), at = placesOf(s), P = (i) => [0, 1, 2].map((c) => V[3 * i + c] + at[c]);
  for (let i = 0; i < V.length / 3; i++) { const a = P(i), b = P(i % n === n - 1 ? i - n + 1 : i + 1); addRod(m, a, b.map((v, c) => v - a[c]), s.rods); }
}
function addRods(m, s) {
  if (s.loft) return addHoops(m, s);
  const L = unpack(s.lines), per = s.per ?? 1000, foot = [0, 0, 0], on = [0, 0, 0];
  for (let i = 0; i < L.length; i += 6) {
    for (let c = 0; c < 3; c++) { foot[c] += L[i + c]; on[c] += L[i + 3 + c]; }
    addRod(m, foot.map((v) => v / per), on.map((v) => v / per), s.rods);
  }
}
function apart(s) {   // -> the solids of a `many`, each as if it had been said alone
  const L = unpack(s.many), n = 3 * s.of, per = s.per ?? 1000, o = [0, 0, 0], out = [];
  for (let i = 0; i < L.length; i += n + 3) { for (let c = 0; c < 3; c++) o[c] += L[i + c]; out.push({ ...s, many: undefined, pts: L.slice(i + 3, i + 3 + n), at: o.map((v) => v / per) }); }
  return out;
}
const numbers = (v) => (typeof v === "string" ? unpack(v) : v);
// every solid of the list, at every place it stands at, into a mesh (code/js/arch/build.js) `m`
export function addSolids(m, list) {
  for (const s of list) if (s.rods) addRods(m, s); else if (s.many) addSolids(m, apart(s)); else {
    const [V, T] = s.walk !== undefined ? sculpture(s) : skinned(s), at = placesOf(s), ix = new Array(V.length / 3);
    for (let p = 0; p < at.length; p += 3) {
      for (let i = 0; i < ix.length; i++) ix[i] = m.vert(V[3 * i] + at[p], V[3 * i + 1] + at[p + 1], V[3 * i + 2] + at[p + 2]);
      for (let i = 0; i < T.length; i += 3) m.tri(ix[T[i]], ix[T[i + 1]], ix[T[i + 2]]);
    }
  }
}
