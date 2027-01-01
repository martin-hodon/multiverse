// THE HIDDEN CHECK (2026-12-01): a part of an item wholly inside one of the item's own boxes is never seen -- the
// roadside shrine's god set behind its door panel, the icon inside its icon box, until they were found by their
// numbers. Each part is built alone (items.js buildItem, the item's own seed 1) for its bounds; a box part standing
// square (no turn in its `at`, numbers only) is a solid, and a part whose bounds lie within one of its copies' -- less
// 2 mm all round, so a part flush with a face counts as out -- fails. Coplanar faces (a disc on a face) are not judged.
// Items whose parts come from `use` (another's) or a `when` are built as they stand; components/ are not judged.
//
//     node test/hiddencheck.mjs            # every item
//     node test/hiddencheck.mjs furniture/ # those whose path holds that
import { load, assetBank, argWords, isNum, partBounds, itemVariants } from "./nodeenv.mjs";

const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items"), mats = bank.get("items/materials")?.materials ?? {};
const which = argWords();
const num = isNum, EPS = 0.002;
// a square box's copies as [lo, hi] boxes, or [] (a turned or written-out one is not judged as a solid)
const solids = (p) => {
  if (p.type !== "box" || !Array.isArray(p.size) || !p.size.every(num) || p.along || p.around) return [];
  const ats = p.at === undefined ? [[0, 0, 0]] : Array.isArray(p.at?.[0]) ? p.at : [p.at];
  if (!ats.every((a) => a.slice(0, 3).every(num) && a.slice(3).every((v) => v === 0))) return [];
  return ats.map((a) => [a.slice(0, 3).map((c, i) => c - p.size[i] / 2), a.slice(0, 3).map((c, i) => c + p.size[i] / 2)]);
};
let bad = 0, items = 0;
for (const [k, d] of bank) {
  if (d?.kind !== "item" || !Array.isArray(d.parts) || /\/components\//.test(k) || d.use) continue;
  if (which.length && !which.some((w) => k.includes(w))) continue;
  // (each part alone: its bounds, or null where it is not built -- a `when` that does not hold: the go board in a chess
  //  set -- in each variant the parts' `when`s ask for: nodeenv.mjs itemVariants)
  let counted = false;
  const told = new Set();
  for (const V of itemVariants(d)) {
    const alone = partBounds(buildItem, bank, mats, d, V);
    const boxes = d.parts.flatMap((p, i) => alone[i] ? solids(p).map((b) => ({ i, id: p.id, b })) : []);
    if (!boxes.length) continue;
    if (!counted) { items++; counted = true; }
    d.parts.forEach((p, i) => {
      const b = alone[i];
      if (!b || told.has(i)) return;
      const box = boxes.find((s) => s.i !== i && [0, 1, 2].every((a) => b.lo[a] > s.b[0][a] + EPS && b.hi[a] < s.b[1][a] - EPS));
      if (box) { told.add(i); bad++; console.log(`${k}${V ? ` ${JSON.stringify(V)}` : ""}: "${p.id ?? i}" lies wholly inside the box "${box.id}" -- never seen`); }
    });
  }
}
console.log(`${items} items with square boxes`);
console.log(bad ? `${bad} parts hidden\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
