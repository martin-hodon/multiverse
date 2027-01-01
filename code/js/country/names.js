// WHAT A PLACE IS CALLED: its monument's name; a town's or a hamlet's in the period's manner (assets/world/placenames.json), its
// own for its seed; a lake's after the same. Pure.
//   nameOf(place, { parts: { first, last }, landmarks: key -> name }) -> string
import { rng } from "../base/rng.js";

export function townName(seed, { first, last }) {
  const r = rng(seed + 409), pick = (a) => a[Math.floor(r() * a.length)];
  return pick(first) + pick(last);
}
export const nameOf = (p, { parts, landmarks }) => p.monument ? landmarks[p.monument] ?? p.monument : (p.kind === "lake" ? "Lake " : "") + townName(p.seed, parts);
