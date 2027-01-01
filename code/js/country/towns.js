// A TOWN'S PLAN: houses along its streets (land.js: a cross, and in a town a lane either side of the main street), each
// facing its street, the crossing left open for the well and the market; behind them and in the gaps their PLOTS -- hen yards,
// haystacks, vegetable beds, what the home's farms have. Pure: the same town for everyone who comes to it.
//   planTown(place, models) -> [{ model (its number), x, z, yaw }]      models: [{ w, d, front (rad: which way its door looks,
//                                                                       0: +z), size: "house" | "church" | "well" | "market" | "plot" }]
//   gardenTrees(place) -> [[x, z], ...]      the trees behind its houses (tiles.js plants them; what is built keeps off them)
import { rng } from "../base/rng.js";
const BACK = 3.6, GAP = [1.5, 6], SQUARE = 11, EDGE = 3, PLOTS = { town: 16, hamlet: 9, tries: 40 };   // (m: a house's front from its street's middle; between two; the crossing kept open; from the town's edge; PLOTS: how many it has at most, and the places tried for each)

const TREES = { town: 26, hamlet: 12, back: 14, apart: 7, room: 1.7 };   // (how many are tried; how far from a street; from each other; what a trunk keeps clear, m)
export function gardenTrees(p) {
  const r = rng(p.seed + 71), out = [];
  for (let n = 0; n < TREES[p.kind]; n++) {
    const x = p.x + (2 * r() - 1) * (p.hx - EDGE), z = p.z + (2 * r() - 1) * (p.hz - EDGE);
    const street = Math.min(...p.streets.map(([a, b]) => Math.hypot(Math.max(Math.min(a[0], b[0]) - x, 0, x - Math.max(a[0], b[0])), Math.max(Math.min(a[1], b[1]) - z, 0, z - Math.max(a[1], b[1])))));
    if (street > TREES.back && out.every(([a, b]) => Math.hypot(a - x, b - z) > TREES.apart)) out.push([x, z]);
  }
  return out;
}

export function planTown(p, models) {
  const r = rng(p.seed), out = [], taken = gardenTrees(p).map(([x, z]) => [x - TREES.room, z - TREES.room, x + TREES.room, z + TREES.room]);
  const of = (size) => models.map((m, i) => ({ ...m, i })).filter((m) => m.size === size), houses = of("house");
  const put = (m, x, z, look) => {   // its middle at (x, z), its door looking along `look` (rad, 0: +z); -> does it fit
    const yaw = look - m.front, turned = Math.abs(Math.sin(yaw)) > .7, hw = (turned ? m.d : m.w) / 2, hd = (turned ? m.w : m.d) / 2;
    const box = [x - hw, z - hd, x + hw, z + hd];
    if (box[0] < p.x - p.hx + EDGE || box[2] > p.x + p.hx - EDGE || box[1] < p.z - p.hz + EDGE || box[3] > p.z + p.hz - EDGE) return false;
    const clear = (a, b, m2) => a[2] + m2 <= b[0] || b[2] + m2 <= a[0] || a[3] + m2 <= b[1] || b[3] + m2 <= a[1];
    if (!p.streets.every(([a, b]) => clear(box, [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])], 2.4)) || !taken.every((q) => clear(box, q, .8))) return false;
    taken.push(box); out.push({ model: m.i, x, z, yaw }); return true;
  };
  const [well] = of("well"), [church] = of("church");
  if (well) put(well, p.x + 6.5, p.z + 6.5, 0);
  if (church && p.kind === "town") { const o = Math.max(church.w, church.d) / 2 + 7; for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1]]) if (put(church, p.x + sx * o, p.z + sz * (Math.min(church.w, church.d) / 2 + 5), 0)) break; }
  const [market] = of("market");
  if (market && p.kind === "town") for (const [sx, sz] of [[1, -1], [-1, 1], [-1, -1]]) if (put(market, p.x + sx * (3 + market.w / 2), p.z + sz * (3 + market.d / 2), 0)) break;
  p.streets.forEach(([a, b], k) => {
    const along = a[1] === b[1], lo = along ? a[0] : a[1], hi = along ? b[0] : b[1], mid = along ? p.x : p.z, at = along ? a[1] : a[0];
    for (const side of [-1, 1]) for (let u = lo + 6 + 8 * r(); u < hi - 6;) {
      const m = houses[Math.floor(r() * houses.length)], sideways = Math.abs(Math.sin(m.front)) > .7, across = sideways ? m.w : m.d, wide = sideways ? m.d : m.w, c = u + wide / 2;
      u += wide + GAP[0] + (GAP[1] - GAP[0]) * r();
      if ((k < 2 && Math.abs(c - mid) < SQUARE + wide / 2) || r() < (p.kind === "town" ? .08 : .3)) continue;   // (a gap now and then: a garden)
      const o = at + side * (BACK + across / 2), look = along ? (side < 0 ? 0 : Math.PI) : (side < 0 ? Math.PI / 2 : -Math.PI / 2);
      put(m, along ? c : o, along ? o : c, look);
    }
  });
  const plots = of("plot");
  if (plots.length) for (let n = 0, k = Math.floor(r() * plots.length); n < PLOTS[p.kind]; n++, k++)
    for (let t = 0; t < PLOTS.tries; t++) if (put(plots[k % plots.length], p.x + (2 * r() - 1) * p.hx, p.z + (2 * r() - 1) * p.hz, Math.floor(r() * 4) * Math.PI / 2)) break;
  return out;
}
