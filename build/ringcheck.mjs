// THE RING CHECK (2026-12-01): a ring of box copies written out as numbers -- six or more round one centre at one
// radius, each turned its own way -- must be turned as a ring is: a copy at angle t (atan2 of its z and x from the
// centre) at yaw -t (its width radial) or -t + pi/2 (its width along the ring, as `spiral` turns them), give or take a
// half turn. Yaw +t is the mirror: each copy askew by 2t -- the threshing floor's kerb stones, up to 77 degrees out,
// until 2026-12-01. Copies all square to the axes (yaws in quarter turns) are walls' furniture, no ring: not judged.
// Better than any of it: write the ring as a `spiral` (docs/architecture.md, A RING OF COPIES).
//
//     node build/ringcheck.mjs             # every architecture asset
//     node build/ringcheck.mjs village/    # those whose path holds that
import { archNames, readAsset, argWords, isNum } from "./nodeenv.mjs";

const num = isNum, wrap = (d) => Math.abs(((d + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI);
const which = argWords();
let bad = 0, rings = 0;
for (const k of archNames({ which })) {
  const doc = readAsset(`architecture/${k}`);
  if (!doc?.parts || Array.isArray(doc.parts)) continue;
  for (const [n, p] of Object.entries(doc.parts)) {
    if (p?.type !== "box") continue;
    const at = (p.at ?? []).filter((a) => Array.isArray(a) && a.slice(0, 4).every(num));
    if (at.length < 6) continue;
    const cx = at.reduce((s, a) => s + a[0], 0) / at.length, cz = at.reduce((s, a) => s + a[2], 0) / at.length;
    const rs = at.map((a) => Math.hypot(a[0] - cx, a[2] - cz)), R = Math.max(...rs);
    if (Math.min(...rs) < 0.3 || R - Math.min(...rs) > 0.05 * R) continue;          // (not one radius round one centre)
    if (at.every((a) => wrap(a[3] - Math.round(a[3] / (Math.PI / 2)) * (Math.PI / 2)) < 0.01)) continue;   // (square to the axes)
    rings++;
    const fit = (fn) => Math.max(...at.map((a) => { const t = Math.atan2(a[2] - cz, a[0] - cx); return Math.min(wrap(a[3] - fn(t)), wrap(a[3] - fn(t) - Math.PI)); }));
    const off = Math.min(fit((t) => -t), fit((t) => -t + Math.PI / 2));
    // (askew AND the mirror's own turn: pairs on an octagon's faces, a rectangle's pegs, all turned alike, lie round a
    //  centre too, and are no ring gone wrong -- eleven of them were reported until 2026-12-25)
    const mirror = Math.min(fit((t) => t), fit((t) => t + Math.PI / 2));
    if (off > 0.05 && mirror < 0.1) { bad++; console.log(`${k}: "${n}" -- ${at.length} copies round (${cx.toFixed(2)}, ${cz.toFixed(2)}) at r ${R.toFixed(2)}, up to ${(off * 180 / Math.PI).toFixed(0)} degrees off the ring${fit((t) => t) < 0.02 ? " (yaw +t: the mirror -- -t was meant)" : ""}`); }
  }
}
console.log(`${rings} rings of numbers`);
console.log(bad ? `${bad} rings turned wrong\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
