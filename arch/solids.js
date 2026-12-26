// A MESH SAID BRIEFLY (2026-12-26, the user: a building should be short in its file and large only when it is drawn):
// `solids`, a list of rounds, lofts, rings and carved pieces, each with the places it stands at. Written by
// tools/archgen/solids.py, whose head says the format; skinned here as meshkit.py's Mesh.rings skins them.
const ABC = Array.from({ length: 92 }, (_, i) => String.fromCharCode(35 + i)).filter((c) => c !== "\\" && c !== "$").join(""), B = 45;   // (no $: a name in arch/text.js)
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
// rows of numbers, each said from the one before it (the lines of `bars`)
export function rowsOf(q) {
  if (!q?.packed) return q;
  const L = unpack(q.packed), n = q.row, o = new Array(n).fill(0), out = [];
  for (let i = 0; i < L.length; i += n) out.push(o.map((_, j) => (o[j] += L[i + j]) / q.per));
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

const points = (s) => {   // [x, y, z, ...] of one solid about its place, and how many to the ring (0: not rings)
  const out = [];
  if (s.round) {
    const n = Math.abs(s.sides), step = 2 * Math.PI / s.sides, t = (s.turn ?? 0) * Math.PI / 180;
    for (let i = 0; i < s.round.length; i += 2) for (let j = 0; j < n; j++) out.push(s.round[i] * Math.cos(t + step * j), s.round[i + 1], s.round[i] * Math.sin(t + step * j));
    return [out, n];
  }
  if (s.loft) {
    const O = s.loft, k = s.step ?? 5;
    for (let i = 0; i < s.on.length; i += k) for (let j = 0; j < O.length; j += 2) {
      const y = s.on[i], a = k === 1 ? O[j] : s.on[i + 1] + O[j] * s.on[i + 3], b = k === 1 ? O[j + 1] : s.on[i + 2] + O[j + 1] * s.on[i + 4];
      if (s.axis === "z") out.push(a, b, y); else if (s.axis === "x") out.push(y, b, a); else out.push(a, y, b);
    }
    return [out, O.length / 2];
  }
  const L = unpack(s.pts), n = s.rings ?? 0, back = 3 * (n || 1), per = s.per ?? 1000;
  for (let i = 0; i < L.length; i++) L[i] += i >= back ? L[i - back] : i >= 3 ? L[i - 3] : 0;
  return [L.map((v) => v / per), n];
};
const faces = (s, V, n) => {   // its triangles; the middles of its caps are added to V
  const T = [];
  if (!n) { const L = unpack(s.tris); let a = 0; for (let i = 0; i < L.length; i += 3) { a += L[i]; const b = a + L[i + 1]; T.push(a, b, b + L[i + 2]); } return T; }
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
// every solid of the list, at every place it stands at, into a mesh (arch/build.js) `m`
export function addSolids(m, list) {
  for (const s of list) {
    const [V, n] = points(s), T = faces(s, V, n), at = s.at ?? [0, 0, 0], ix = new Array(V.length / 3);
    for (let p = 0; p < at.length; p += 3) {
      for (let i = 0; i < ix.length; i++) ix[i] = m.vert(V[3 * i] + at[p], V[3 * i + 1] + at[p + 1], V[3 * i + 2] + at[p + 2]);
      for (let i = 0; i < T.length; i += 3) m.tri(ix[T[i]], ix[T[i + 1]], ix[T[i + 2]]);
    }
  }
}
