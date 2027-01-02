// THE MONUMENTS' ROW: one world's landmarks side by side along the facade line, `gap` metres between their footprints,
// the row's middle at x 0. `w` x `d` is the ground the whole row takes, and `moveTo(x)` carries every site of it to the
// land's flattest stretch (mapgen.js monumentX). Checked by test/rowcheck.mjs.
export function monumentRow(keys, footprintOf, gap) {
  const prints = keys.map(footprintOf), w = prints.reduce((a, f) => a + f[0], 0) + gap * Math.max(0, keys.length - 1), d = Math.max(0, ...prints.map((f) => f[1]));
  let x = -w / 2, mid = 0;
  const sites = keys.map((key, i) => { const s = { key, x: x + prints[i][0] / 2 }; x += prints[i][0] + gap; return s; });
  return { sites, w, d, moveTo(to) { for (const s of sites) s.x += to - mid; mid = to; } };
}
