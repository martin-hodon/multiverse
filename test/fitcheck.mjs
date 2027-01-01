// THE FIT CHECK (2026-12-01): no furniture left out. Every assembly gives its furniture room (code/js/arch/room.js fitFurniture):
// a set standing in a wall, a column or a doorway is moved to the nearest place it stands clear -- or, where none is,
// LEFT OUT, silently: chenonceau's chandeliers and belvedere's mirrors (an item part with a box is furniture standing on
// a floor -- a hanging one wants `solid: false`), el-pilar's organs deeper than their lofts, its first stalls in the
// coro's walls, the bale stack's upper bales, the dolmen's and the menhir's stones (set into the ground: room.js floorAt
// now takes a foot down to -0.5 m as the ground's), the bank shaduf's sweep out over the river -- 24 sets that never
// showed, until this looked. (Every architecture asset, deep: assetKeys's default lists only the top-level landmarks.) A move is fine; a set left
// out fails, with why (no floor under it, inside a part, in a doorway).
//
//     node test/fitcheck.mjs              # every architecture asset, all folders (components/ aside)
//     node test/fitcheck.mjs village/ el- # those whose path holds one of these
// (test/asmcheck.mjs runs it with the overlap check over one assembly of each asset: leftOutOf, exported)
import { load, archNames, argWords, isMain } from "./nodeenv.mjs";

const { archAssembly } = await load("code/js/arch/architecture.js");

// (one assembly's furniture sets left out, as report lines)
export const leftOutOf = (b, A) => A.fitted.filter((q) => q.left).map((f) => `${b}: "${f.set}" left out -- ${f.left.kind} ${f.left.by} at [${f.left.at.map((v) => v.toFixed(2)).join(", ")}]`);

if (isMain(import.meta.url)) {
  const which = argWords();
  let bad = 0, n = 0;
  for (const b of archNames({ only: /^(?!components\/)/, which })) {
    let A; try { A = archAssembly(b, {}); } catch { continue; }   // (one that does not assemble alone: linkcheck's and the town's)
    n++;
    for (const l of leftOutOf(b, A)) { bad++; console.log(l); }
  }
  console.log(`${n} assemblies`);
  console.log(bad ? `${bad} sets left out\nFAIL` : "PASS");
  process.exit(bad ? 1 : 0);
}
