// THE SIDES CHECK (2026-12-27): a surface drawn from one side only is not there when it is looked at from the other -- a
// sail, a hull's inside, a plate with no thickness. Each item is drawn into a depth buffer from fourteen directions round
// it; where the nearest face turns its back to the eye and its material shows no backs (items.js: the group's `open`, the
// material's `side`), one looks through it: counted by the part it belongs to, a share of the picture.
//
//     node test/sidecheck.mjs                 # the ships, vehicles, machines and carriages
//     node test/sidecheck.mjs items/tools/    # those whose path holds that
import { load, assetBank, argWords, itemVariants } from "./nodeenv.mjs";
const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items"), mats = bank.get("items/materials").materials, words = argWords(), which = words.length ? words : ["items/ships/", "/machines/", "/vehicles/", "/carriages/", "/rail/", "/lifts/", "/air/"];
const N = 220, LEAST = 12;   // (the picture's side; fewer points than this together are an edge seen by rounding)
const DIRS = []; for (const y of [-.45, .25, .9]) for (let k = 0; k < 4; k++) { const a = (k + (y > 0 ? .5 : .15)) * Math.PI / 2; DIRS.push([Math.cos(a), y, Math.sin(a)]); }
DIRS.push([.05, 1, .03], [.05, -1, .03]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a) => { const l = Math.hypot(...a); return a.map((v) => v / l); };

// the parts' triangles: { pos, idx, two (both sides drawn), part }
function pieces(def, params) {
  const out = [];
  def.parts.forEach((p, i) => {
    let b; try { b = buildItem({ ...def, parts: [p], holds: undefined, markers: undefined }, bank, mats, { seed: 1, params }); } catch { return; }
    for (const g of b.groups.values()) out.push({ pos: g.pos, idx: g.idx, two: !!g.open || g.material?.side === "double", part: p.id ?? `${i} ${p.type ?? p.use}` });
  });
  return out;
}
function seenBacks(P) {
  let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; const count = new Map();
  for (const q of P) for (let i = 0; i < q.pos.length; i++) { const k = i % 3; if (q.pos[i] < lo[k]) lo[k] = q.pos[i]; if (q.pos[i] > hi[k]) hi[k] = q.pos[i]; }
  const mid = lo.map((v, k) => (v + hi[k]) / 2), R = Math.hypot(...hi.map((v, k) => v - lo[k])) / 2;
  for (const d0 of DIRS) {
    const d = unit(d0), u = unit(cross([0, 1, 0], d)), v = cross(d, u), z = new Float32Array(N * N).fill(-1e9), back = new Int32Array(N * N).fill(-1);
    P.forEach((q, qi) => {
      const S = new Float64Array(q.pos.length);
      for (let i = 0; i < S.length; i += 3) { const p = [q.pos[i] - mid[0], q.pos[i + 1] - mid[1], q.pos[i + 2] - mid[2]]; S[i] = (dot(p, u) / R * .5 + .5) * N; S[i + 1] = (dot(p, v) / R * .5 + .5) * N; S[i + 2] = dot(p, d); }
      for (let t = 0; t < q.idx.length; t += 3) {
        const [a, b, c] = [3 * q.idx[t], 3 * q.idx[t + 1], 3 * q.idx[t + 2]], A = (S[b] - S[a]) * (S[c + 1] - S[a + 1]) - (S[c] - S[a]) * (S[b + 1] - S[a + 1]);
        if (Math.abs(A) < 1e-9) continue;
        const x0 = Math.max(0, Math.ceil(Math.min(S[a], S[b], S[c]) - .5)), x1 = Math.min(N - 1, Math.floor(Math.max(S[a], S[b], S[c]) - .5)), y0 = Math.max(0, Math.ceil(Math.min(S[a + 1], S[b + 1], S[c + 1]) - .5)), y1 = Math.min(N - 1, Math.floor(Math.max(S[a + 1], S[b + 1], S[c + 1]) - .5));
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
          const X = x + .5, Y = y + .5, w1 = ((X - S[a]) * (S[c + 1] - S[a + 1]) - (S[c] - S[a]) * (Y - S[a + 1])) / A, w2 = ((S[b] - S[a]) * (Y - S[a + 1]) - (X - S[a]) * (S[b + 1] - S[a + 1])) / A;
          if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue;
          const h = S[a + 2] + (S[b + 2] - S[a + 2]) * w1 + (S[c + 2] - S[a + 2]) * w2, i = x + N * y;
          if (h > z[i] + 1e-4 * R || (h > z[i] - 1e-4 * R && (A > 0 || q.two))) { z[i] = Math.max(h, z[i]); back[i] = A > 0 || q.two ? -1 : qi; }   // (two faces in one place: the one that is seen)
        }
      }
    });
    for (const qi of back) if (qi >= 0) count.set(P[qi].part, (count.get(P[qi].part) ?? 0) + 1);
  }
  return [...count].filter(([, n]) => n >= LEAST).sort((a, b) => b[1] - a[1]);
}

let bad = 0, n = 0;
for (const [k, d] of bank) {
  if (d?.kind !== "item" || !Array.isArray(d.parts) || d.use || /\/components\//.test(k) || !which.some((w) => k.includes(w))) continue;
  n++; const found = new Map();
  for (const V of [undefined, ...(k.includes("/ships/") ? [{ set: "furled" }] : [])]) for (const [p, c] of seenBacks(pieces(d, V ?? {}))) found.set(p, Math.max(found.get(p) ?? 0, c));
  if (found.size) { bad++; console.log(`${k}: ${[...found].sort((a, b) => b[1] - a[1]).map(([p, c]) => `${p} ${c}`).join(", ")}`); }
}
console.log(`${n} items, ${bad} with a back that is not drawn`);
process.exit(bad ? 1 : 0);
