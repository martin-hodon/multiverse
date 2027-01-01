// THE POT CHECK (2026-12-29): no houseplant grows through its pot. The cyclamen's leaves lay flat in the pot and out through
// its wall. Every potted kind (code/js/plants/flowers.js) is grown in some of its variants; a leaf, stem or flower in the pot's wall
// deeper than TOL, or under the soil away from the plant's foot, is a fault.
//     node test/potcheck.mjs              # every potted kind
//     node test/potcheck.mjs cyclamen     # these
import { load, argWords } from "./nodeenv.mjs";

const { FLOWER_KINDS, flowerPot, flowerGeometry } = await load("code/js/plants/flowers.js"), { potReach } = await load("code/js/plants/pot.js");
const words = argWords(), VARIANTS = 12, TOL = .003, mm = (v) => Math.round(v * 1000);

let bad = 0, n = 0;
for (const kind of FLOWER_KINDS) {
  if (!flowerPot(kind) || (words.length && !words.some((w) => kind.includes(w)))) continue;
  n++; const faults = [];
  for (let v = 0; v < VARIANTS; v++) {
    const g = flowerGeometry(kind, v), pot = g.userData.pot, { depth, at } = potReach(pot, g.attributes.position.array, g.index.array, pot.from);
    if (depth > TOL) faults.push(`variant ${v}: ${mm(depth)} mm deep, ${mm(Math.hypot(at[0], at[2]))} mm out, ${mm(at[1])} mm up`);
  }
  if (faults.length) { bad++; console.log(`${kind} (rim ${mm(flowerPot(kind).r)}, ${mm(flowerPot(kind).h)} high): ${faults.length} of ${VARIANTS} in the pot: ${faults.slice(0, 3).join("; ")}`); }
}
console.log(`${n} potted kinds, ${bad} growing through their pots`);
console.log(bad ? "FAIL" : "PASS"); process.exit(bad ? 1 : 0);
