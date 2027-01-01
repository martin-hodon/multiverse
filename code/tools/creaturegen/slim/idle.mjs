// idle.mjs -- the shapes a species does not need (2026-12-27): those the others cover. A shape is IDLE when the body
// without it is the same body: its surface moves by less than half a grid cell at the most and next to nothing on
// average, and so its paint and its skin -- in every look that draws it (its coats, its variants, its young).
//
//   node code/tools/creaturegen/slim/idle.mjs [--write] [names...]     (the files' stems; none: all)     SHARD=i/n
//
// Reports `species: ids`; a MARKING among them (a nose, a streak: a colour nobody sees) wants bringing up onto the skin,
// not taking out: surface.mjs. --write takes them out of the species' `sculpt.shape`. Re-bake the shapes afterwards
// (code/build/pregen.py --bodies).
import { readFileSync, writeFileSync } from "node:fs";
import { speciesFiles, spokenOf, unseen } from "./body.mjs";
import { editShapes } from "./shapes.mjs";

const LIMIT = { move: [.4, .006], paint: [.2, .002], skin: [.35, .004] };
const args = process.argv.slice(2), write = args.includes("--write");
let all = 0;
for (const { name, file } of speciesFiles(args.filter((a) => !a.startsWith("--")))) {
  const text = readFileSync(file, "utf8"), d = JSON.parse(text), shapes = d.sculpt?.shape, spoken = spokenOf(d);
  if (!shapes) continue;
  // (one with a pattern stays too: its frame is its own)
  const ids = unseen(d, new Set(shapes.filter((s) => s.id && s.op !== "paint" && s.type !== "dabs" && !s.pat && !spoken.has(s.id)).map((s) => s.id)), LIMIT);
  if (!ids.size) continue;
  all += ids.size;
  console.log(`${name}: ${ids.size} of ${shapes.length}: ${[...ids].join(" ")}`);
  if (write) writeFileSync(file, editShapes(text, (s) => (ids.has(s.id) ? null : s)));
}
console.log(`${all} idle`);
