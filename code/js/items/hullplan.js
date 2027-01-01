// A HULL'S PLAN AT THE WATER: how far its skin reaches to either side, all along it, read from the item's own triangles (the
// groups in the role `planks`, `hull` or `bottom`) at its waterline and a little under and over it -- between them a hull that rolls and pitches still knows where its side meets the water. Three-free.
//   hullPlan(built, [x, y, z])   (the origin: where the item's waterline amidships is) -> null, or
//     { x0, x1, dy, breadths, inner, R }        breadths: at each of STATIONS from x0 to x1 three halves, dy under, at and dy over;
//                                               inner: where the hull begins, off the middle (two hulls side by side; else 0)
export const STATIONS = 40;
const SKIN = new Set(["planks", "hull", "bottom"]), SAME = .12, SKIN_OUT = .02;   // (m: crossings nearer than SAME are one skin's two faces; the plan a hair outside the skin)

// the skin's section at a height: the segments [xa, za, xb, zb] where its triangles cross it
function section(built, o, y) {
  const out = [];
  for (const g of built.groups) {
    if (![...g.roles].some((r) => SKIN.has(r))) continue;
    for (let t = 0; t < g.idx.length; t += 3) {
      const cut = [];
      for (let e = 0; e < 3; e++) {
        const a = g.idx[t + e] * 3, b = g.idx[t + (e + 1) % 3] * 3, ya = g.pos[a + 1] - o[1] - y, yb = g.pos[b + 1] - o[1] - y;
        if (ya > 0 === yb > 0) continue;
        const f = ya / (ya - yb); cut.push(g.pos[a] + (g.pos[b] - g.pos[a]) * f - o[0], g.pos[a + 2] + (g.pos[b + 2] - g.pos[a + 2]) * f - o[2]);
      }
      if (cut.length === 4) out.push(cut);
    }
  }
  return out;
}
// the hull at one station: [from, to] off the middle line -- the stretch the middle lies in, else the nearest beside it
function breadth(cuts, x) {
  const zs = [];
  for (const [xa, za, xb, zb] of cuts) if (xa > x !== xb > x) zs.push(za + (zb - za) * (x - xa) / (xb - xa));
  zs.sort((a, b) => a - b);
  const skins = []; for (const z of zs) { const s = skins.at(-1); if (s && z - s[1] < SAME) s[1] = z; else skins.push([z, z]); }
  let best = null;
  for (let i = 0; i + 1 < skins.length; i += 2) {
    const a = skins[i][0], b = skins[i + 1][1], from = a <= 0 && b >= 0 ? 0 : Math.min(Math.abs(a), Math.abs(b));
    if (!best || from < best[0]) best = [from, Math.max(Math.abs(a), Math.abs(b))];
  }
  return best;
}
export function hullPlan(built, o = [0, 0, 0]) {
  const water = section(built, o, 0); if (!water.length) return null;
  const xs = water.flatMap((c) => [c[0], c[2]]), beam = Math.max(...water.flatMap((c) => [Math.abs(c[1]), Math.abs(c[3])]));
  const dy = Math.min(.5, Math.max(.1, beam * .16)), cuts = [section(built, o, -dy), water, section(built, o, dy)], all = cuts.flat().flatMap((c) => [c[0], c[2]]);
  const x0 = Math.min(...xs, ...all), x1 = Math.max(...xs, ...all), step = (x1 - x0) / (STATIONS - 1), inner = [];
  const breadths = Float32Array.from({ length: 3 * STATIONS }, (_, n) => {
    const x = Math.min(x1 - .01, Math.max(x0 + .01, x0 + Math.floor(n / 3) * step)), b = breadth(cuts[n % 3], x) ?? (n % 3 ? breadth(water, x) : null);
    if (!b) return 0;
    inner.push(b[0]); return b[1] + SKIN_OUT;
  });
  inner.sort((a, b) => a - b);
  return { x0, x1, dy, breadths, inner: inner.length && inner[inner.length >> 1] > 0 ? inner[inner.length >> 1] - SKIN_OUT : 0, R: Math.hypot(Math.max(-x0, x1), beam + dy) + .5 };
}
