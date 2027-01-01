// THE WINDING CHECK (2026-12-29): a face is drawn from the side its corners run round counter-clockwise; one wound the other
// way is a hole one looks through into the body -- every bar's two ends were, in every building, until a scan like this
// found them. In each part's mesh:
//   turned   two faces that share an edge run along it the SAME way (metres of such edges): one of them is inside out --
//            asked of closed bodies alone: two open shells that touch (a window's surround has no back) may do so rightly
//   inward   a closed body whose faces all look in (its volume comes out negative)
//
//     node test/windcheck.mjs [words]         SHARD=i/n     # the buildings whose path holds a word (all); in the suite asmcheck.mjs asks it
import { load, archNames, argWords, isMain } from "./nodeenv.mjs";
const FINE = 1e4, LEAST = .3, SHARE = .2;   // (corners closer than a tenth of a millimetre are one; metres of turned edge a part may have: slivers)

// the corners of a mesh by place, its triangles in them (the ones with no area left out)
function welded({ position: P, index: I }) {
  const ids = new Map(), at = [], of = [];
  for (let v = 0; v < P.length / 3; v++) {
    const q = [0, 1, 2].map((k) => Math.round(P[3 * v + k] * FINE)), key = q.join();
    if (!ids.has(key)) { ids.set(key, at.length); at.push([P[3 * v], P[3 * v + 1], P[3 * v + 2]]); }
    of.push(ids.get(key));
  }
  const T = []; for (let i = 0; i < I.length; i += 3) { const t = [of[I[i]], of[I[i + 1]], of[I[i + 2]]]; if (t[0] !== t[1] && t[1] !== t[2] && t[2] !== t[0]) T.push(t); }
  return { at, T };
}
function weigh(geometry) {
  const { at, T } = welded(geometry), n = at.length, runs = new Map(), up = Array.from({ length: n }, (_, i) => i);
  const root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  for (const t of T) for (let k = 0; k < 3; k++) {
    const a = t[k], b = t[(k + 1) % 3], key = a < b ? a * n + b : b * n + a;
    runs.set(key, (runs.get(key) ?? 0) + (a < b ? 1 : -1)); up[root(a)] = root(b);
  }
  // (0: as many run one way as the other; 1: an open edge; 2 and more: turned. A few turned edges of many are a fold as thin
  //  as paper, where a loft's curve doubles back at a section; a body wound wrong has a good SHARE of them)
  const open = new Set(), odd = new Set(), of = new Map(), add = (r, k, v) => { const s = of.get(r) ?? [0, 0]; s[k] += v; of.set(r, s); };
  for (const [key, r] of runs) {
    const a = Math.floor(key / n), g = root(a), l = Math.hypot(...at[a].map((v, k) => v - at[key % n][k]));
    add(g, 0, l); if (Math.abs(r) === 1) open.add(g); else if (r) { odd.add(g); add(g, 1, l); }
  }
  const turned = [...odd].filter((g) => !open.has(g)).map((g) => of.get(g)).filter(([all, wrong]) => wrong > SHARE * all).reduce((s, [, wrong]) => s + wrong, 0);
  for (const g of odd) open.add(g);
  const volume = new Map();
  for (const [a, b, c] of T) {
    const r = root(a); if (open.has(r)) continue;
    const o = at[r], [A, B, C] = [a, b, c].map((i) => at[i].map((v, k) => v - o[k]));
    volume.set(r, (volume.get(r) ?? 0) + (A[0] * (B[1] * C[2] - B[2] * C[1]) - A[1] * (B[0] * C[2] - B[2] * C[0]) + A[2] * (B[0] * C[1] - B[1] * C[0])) / 6);
  }
  return { turned, inward: [...volume.values()].filter((v) => v < -1e-6).length };
}
// one assembled building's parts with faces wound wrong, the worst first (asmcheck.mjs asks it of every building)
export function wrongOf(A) {
  const out = [];
  for (const p of A.parts) if (p.geometry?.index) {
    const { turned, inward } = weigh(p.geometry), says = [turned > LEAST && `${turned.toFixed(1)} m turned`, inward && `${inward} inward`].filter(Boolean);
    if (says.length) out.push([turned + inward, `${p.name}: ${says.join(", ")}`]);
  }
  return out.sort((a, b) => b[0] - a[0]).map((o) => o[1]);
}

if (isMain(import.meta.url)) {
  const { archAssembly } = await load("code/js/arch/architecture.js"), [mine, of] = (process.env.SHARD ?? "0/1").split("/").map(Number);
  let seen = 0, bad = 0;
  for (const [i, b] of archNames({ which: argWords() }).entries()) {
    if (i % of !== mine) continue;
    let A; try { A = archAssembly(b, {}); } catch { continue; }   // (outlinecheck names what does not assemble)
    const L = wrongOf(A); seen++;
    if (L.length) { bad++; console.log(`${b} (${L.length})\n   ${L.slice(0, 6).join("\n   ")}`); }
  }
  console.log(`${seen} buildings, ${bad} with faces wound wrong`);
  process.exit(bad ? 1 : 0);
}
