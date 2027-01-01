// THE FLOAT CHECK (2026-12-01): a part of an item that touches none of the item's other parts and stands clear of the
// ground hangs in the air -- the gaulos's horse ears above its head, the omnibus's step under its platform with nothing
// holding it, a crossing barrier's counterweight beside its post, until they were found by their numbers. Each part is
// built alone (items.js buildItem, the item's own seed 1, in each variant its parts' `when`s ask for: nodeenv.mjs
// itemVariants; an item with a top-level `on` -- laid on another item -- rests on that one's parts too) for its
// bounds; a part fails when its box comes within GAP of
// no other part's box and its foot is above GROUND. Boxes are a part's bounds, so a turned part's are loose: this finds
// the plainly adrift, not a close miss. Items whose parts come from `use` are not judged; components/ are not judged.
//
//     node test/floatcheck.mjs             # every item
//     node test/floatcheck.mjs modern/     # those whose path holds that
import { load, assetBank, argWords, partBounds, itemVariants } from "./nodeenv.mjs";

const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items"), mats = bank.get("items/materials")?.materials ?? {};
const which = argWords();
const GAP = 0.04, GROUND = 0.05;   // (a hand's breadth less: the joints of a chest's lid, a basket on a counter, pass)
const near = (a, b) => [0, 1, 2].every((q) => a.lo[q] <= b.hi[q] + GAP && b.lo[q] <= a.hi[q] + GAP);
const apart = (a, b) => Math.max(...[0, 1, 2].map((q) => Math.max(b.lo[q] - a.hi[q], a.lo[q] - b.hi[q], 0)));
let bad = 0, items = 0;
for (const [k, d] of bank) {
  if (d?.kind !== "item" || !Array.isArray(d.parts) || d.parts.length < 2 || /\/components\//.test(k) || d.use) continue;
  if (which.length && !which.some((w) => k.includes(w))) continue;
  items++;
  const told = new Set();   // (a part adrift in several variants: named once, with the first)
  // (an item laid on another -- its top-level `on`: the season's produce on the market stall's counter -- rests on that
  //  one's parts too, built with the same params: the overlay's own over the stall's, then the variant's)
  const own = Object.fromEntries(Object.entries(d.params ?? {}).filter(([, v]) => v === null || typeof v !== "object"));
  for (const V of itemVariants(d)) {
    const alone = partBounds(buildItem, bank, mats, d, V);
    const under = d.on && bank.get(d.on) ? partBounds(buildItem, bank, mats, bank.get(d.on), { ...own, ...V }).filter(Boolean) : [];
    d.parts.forEach((p, i) => {
      const a = alone[i];
      if (!a || told.has(i) || a.lo[1] <= GROUND || alone.some((b, j) => j !== i && b && near(a, b)) || under.some((b) => near(a, b))) return;
      let best = Infinity, who = "";
      alone.forEach((b, j) => { if (j !== i && b && apart(a, b) < best) { best = apart(a, b); who = d.parts[j].id ?? j; } });
      told.add(i); bad++;
      console.log(`${k}${V ? ` ${JSON.stringify(V)}` : ""}: "${p.id ?? i}" touches nothing -- ${best.toFixed(3)} m from "${who}", its foot at ${a.lo[1].toFixed(2)} m`);
    });
  }
}
console.log(`${items} items`);
console.log(bad ? `${bad} parts adrift\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
