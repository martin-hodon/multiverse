// THE OVERLAP CHECK (2026-12-01): no two copies of one item part of a village asset or dwelling standing in each other --
// the school's two bicycles were set 1 m apart along their own 1.77 m length, and nothing saw it. Each copy's box
// (the item's own bounds, built by items.js with the part's params -- the assembly carries no geometry for most item
// parts -- its corners placed as code/js/arch/near.js placePoint places them, its height from the bounds' y); a pair
// sharing more than SHARE of the smaller one's volume is named. Only one part's own copies (different parts meet by
// design: a cup on a table); the hand-laid ones as the generated (a stack of crates shares faces, not volume).
//
//     node test/overlapcheck.mjs                # every village asset and dwelling (~3 s)
//     node test/overlapcheck.mjs --all          # every architecture asset: the landmarks, rooms, harbours too (~19 s)
// (test/asmcheck.mjs runs it with the fit check over one assembly of each asset: overlapsOf, exported)
//     node test/overlapcheck.mjs village/school # those whose path holds one of these
import { load, archNames, assetBank, argWords, isMain } from "./nodeenv.mjs";

const SHARE = 0.3, ALL = process.argv.includes("--all");
const { archAssembly } = await load("code/js/arch/architecture.js"), { placePoint } = await load("code/js/arch/near.js"), { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items"), mats = bank.get("items/materials").materials, which = argWords();
const BOUNDS = new Map(), boundsOf = (it) => {   // (an item's bounds with these params, built once)
  const key = `${it.path} ${JSON.stringify(it.params ?? {})}`;
  if (!BOUNDS.has(key)) { let b = null; try { b = buildItem(it.path, bank, mats, { seed: it.seed ?? 1, params: it.params }).bounds; } catch {} BOUNDS.set(key, b?.lo?.every(isFinite) ? b : null); }
  return BOUNDS.get(key);
};
const boxAt = (b, inst) => {   // (an item's bounds at a placement [yaw, X, Y, Z]: [x0, x1, z0, z1, y0, y1])
  const xs = [], zs = [];
  for (const x of [b.lo[0], b.hi[0]]) for (const z of [b.lo[2], b.hi[2]]) { const [a, c] = placePoint([x, z], inst); xs.push(a); zs.push(c); }
  return [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs), inst[2] + b.lo[1], inst[2] + b.hi[1]];
};
const span = (a0, a1, b0, b1) => Math.max(0, Math.min(a1, b1) - Math.max(a0, b0));
// (the pairs of one assembly's item copies standing in each other, as report lines -- "name: ..." each)
export function overlapsOf(b, A) {
  const out = [];
  for (const p of A.parts) {
    const ib = p.item && p.instances.length > 1 ? boundsOf(p.item) : null;
    if (!ib) continue;
    const boxes = p.instances.map((inst) => boxAt(ib, inst));
    const vol = (q) => (q[1] - q[0]) * (q[3] - q[2]) * (q[5] - q[4]);
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const P = boxes[i], Q = boxes[j];
      if (!P || !Q) continue;
      const v = span(P[0], P[1], Q[0], Q[1]) * span(P[2], P[3], Q[2], Q[3]) * span(P[4], P[5], Q[4], Q[5]), m = Math.min(vol(P), vol(Q));
      if (m > 1e-6 && v / m > SHARE) out.push(`${b}: "${p.name}" copies ${i} and ${j} share ${(100 * v / m).toFixed(0)} % (at ${[P, Q].map((q) => `${((q[0] + q[1]) / 2).toFixed(2)}, ${((q[2] + q[3]) / 2).toFixed(2)}`).join(" and ")})`);
    }
  }
  return out;
}

if (isMain(import.meta.url)) {
  let bad = 0, n = 0;
  for (const b of archNames({ only: ALL ? null : /^(village|dwellings)\//, which })) {
    let A; try { A = archAssembly(b, {}); } catch { continue; }
    n++;
    for (const l of overlapsOf(b, A)) { bad++; console.log(l); }
  }
  console.log(`${n} sites and dwellings`);
  console.log(bad ? `${bad} overlapping pairs\nFAIL` : "PASS");
  process.exit(bad ? 1 : 0);
}
