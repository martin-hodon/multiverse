// A DEFINITION UNFOLDED (2026-12-27): its files say what repeats once -- evenly spaced places as a run or a grid, other
// long lists of places packed, a value met twice in `shared` -- and here it is all spelled out again, in place, the moment
// a file is read; a list of rows of numbers unpacked, `build` (how many of the parts, from the first) said by name. Written by code/tools/archgen/folded.py, whose head says the format. Doing it twice does nothing (`shared`, though it be empty, says that there is something to unfold).
import { rowsOf } from "./solids.js";
import { growFountain } from "./fountain/build.js";   // (a fountain is kept as its recipe)
const on = (a, d, k) => Math.round((a + d * k) * 1e4) / 1e4;
const spread = (q) => {
  if (Array.isArray(q) || typeof q !== "object" || q === null) return [q];
  const n = [q.x].flat(), by = Array.isArray(q.by[0]) ? q.by : [q.by]; let out = [q.at];
  for (let i = n.length - 1; i >= 0; i--) out = out.flatMap((r) => Array.from({ length: n[i] }, (_, k) => r.map((a, j) => on(a, by[i][j] ?? 0, k))));
  return out;
};
const isRun = (q) => q !== null && typeof q === "object" && !Array.isArray(q);

export function unfold(doc) {
  if (doc?.fountain && !doc.parts) return growFountain(doc);
  const T = doc?.shared, parts = doc?.parts;
  if (!parts || Array.isArray(parts)) return doc;
  // (each use its own copy: a builder may write into what it is given)
  const back = (v) => {
    if (Array.isArray(v)) return typeof v[0] === "number" ? v.slice() : v.map(back);
    if (v === null || typeof v !== "object") return v;
    if (v.$ !== undefined) return back(T[v.$]);
    if (v.packed !== undefined && v.back !== undefined) { const R = rowsOf(v); return v.flat ? R.flat() : R; }
    const o = {}; for (const k in v) o[k] = back(v[k]); return o;
  };
  for (const k in parts) {
    const p = T ? parts[k] = back(parts[k]) : parts[k], at = p?.at;
    if (Array.isArray(at) && at.some(isRun)) p.at = at.flatMap(spread);
  }
  if (typeof doc.build === "number") doc.build = Object.keys(parts).slice(0, doc.build);
  delete doc.shared;
  return doc;
}
