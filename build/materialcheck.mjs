// THE MATERIAL CHECK (2026-12-01): every material an item names -- a role's value in its `materials`, or one of a
// `pick` -- is a colour ("#rrggbb"), another of the item's own roles, or a name in the library (assets/items/
// materials.json). Anything else items.js materialOf draws in a flat beige paint (`missing`) and says nothing: the
// milestone's and the sundial's "limestone" and "sandstone" (no such material until 2026-12-01), the fauteuil's
// "silk-azure", the steam fire engine's wheels (`cwood: "gear"`, its `gear` never given). A component's roles are its
// parent's to give (`wood` on the knob): the components/ folders are not judged. From the JSON, instant.
//
//     node build/materialcheck.mjs
import { assetBank } from "./nodeenv.mjs";

const bank = assetBank("items"), lib = bank.get("items/materials")?.materials ?? {};
const names = (v) => typeof v === "string" ? [v] : Array.isArray(v) ? v.flatMap(names)
  : v && typeof v === "object" && Array.isArray(v.pick) ? v.pick.flatMap(names) : [];
let bad = 0, items = 0;
for (const [k, d] of bank) {
  if (d.kind !== "item" || /\/components\//.test(k) || !d.materials || typeof d.materials !== "object") continue;
  items++;
  for (const [role, v] of Object.entries(d.materials))
    for (const n of names(v)) if (!n.startsWith("#") && !(n in lib) && !(n in d.materials)) { bad++; console.log(`${k}: ${role} -> "${n}": no such material (drawn in beige)`); }
}
console.log(`${items} items`);
console.log(bad ? `${bad} unknown materials\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
