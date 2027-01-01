// THE ACCESS CHECK (2026-12-21): architecture.js archAccess -- every floor reached, walked from the open ground round the
// building as the game walks it (the step, the fall, the walker's circle); a floor counts if it has a room's headroom over
// it or is open to the sky and `walked` (a terrace, a WALL WALK). Its page (access.html) was gone and nothing ran it: a
// wall walk nobody could get up to (Carcassonne's) went unseen. One line a building, then its unreached regions.
//     node test/accesscheck.mjs carcassonne caerphilly      (those whose path holds one of these)
//     MIN=20 node test/accesscheck.mjs ...                     (regions under MIN m2 left out; 8 by default)
//     CELL=1 node test/accesscheck.mjs golden-gate              (the walk's grid in metres, .25 by default: a big site -- a long
//                                                               bridge, a town wall -- at .5 or 1 so it fits in memory; a step
//                                                               is still .5 m up, so a coarser cell takes slopes up to .5/CELL)
//     FROM=0,40,5 node test/accesscheck.mjs burj-al-arab         (started at x, z, y as well: an island's landing)
import { load, archNames, argWords } from "./nodeenv.mjs";
const { archAccess } = await load("code/js/arch/architecture.js");
const which = argWords(), MIN = +(process.env.MIN || 8), CELL = +(process.env.CELL || .25), from = process.env.FROM?.split(",").map(Number);
let n = 0, bad = 0;
for (const b of archNames({ which })) {
  if (!which.length && /^(components|village|dwellings|elements|furniture|harbour)\//.test(b)) continue;
  let r; const t = Date.now();
  try { r = archAccess(b, {}, { minArea: MIN, cell: CELL, from }); } catch (e) { console.log(`${b}: ERROR ${e.message.slice(0, 160)}`); continue; }
  n++;
  const total = r.levels.reduce((a, l) => a + l.area, 0), lost = r.unreached.reduce((a, u) => a + u.area, 0);
  if (r.unreached.length) bad++;
  console.log(`${b}: ${r.unreached.length ? `${r.unreached.length} regions unreached, ${Math.round(lost)} of ${Math.round(total)} m2` : `every floor reached (${Math.round(total)} m2)`} (${Date.now() - t} ms)`);
  for (const u of r.unreached.slice(0, 12)) console.log(`   y ${u.y.toFixed(1)}  ${Math.round(u.area)} m2  @${u.at.map((v) => v.toFixed(1))}`);
}
console.log(`${n} buildings, ${bad} with floors unreached`);
