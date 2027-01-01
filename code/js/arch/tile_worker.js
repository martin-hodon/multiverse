// The finish tiles, drawn off the main thread while the map grows.
//
// A building's finish draws its patterns once each (patterns.js renderPattern) -- seconds of canvas work, most of the
// buildings' boot. The map grows on the GPU before any building is built, and the main thread only waits on it then; so
// archmat.js drawTilesAhead hands the tiles the world will ask for to a few of these, and each draws them with the same
// library (registered from the same documents) and posts back the layer the tile array wants: the tile stretched to
// its square and flipped bottom row first (archmat.js tileLayer), the pixels transferred rather than copied. A tile it
// cannot draw says so, and the page draws it.
import { registerPatterns, renderPattern } from "../patterns/patterns.js";
import { registerGlyphs } from "../patterns/glyphs.js";   // (the layer kinds the page registers too: hieroglyphs, tomb paintings)
import { registerMurals } from "../patterns/murals.js";
import "../patterns/ornament.js";
import "../patterns/mosaic.js";
import "../patterns/medieval.js";
import "../patterns/glass.js";
import { registerGreek } from "../patterns/greek.js";   // (a pattern may hold a Greek painting, an emblema's figures among them)

import { bc1Levels } from "../engine/bc1.js";
import { take, keep, SLOW } from "./tilestore.js";   // (a slow tile kept between visits: the job says under what, `keep`)

let R = 512, cv = null;
const buffers = (t) => (t.px ? [t.px.buffer] : [...new Set(t.levels.flat().map((l) => l.data.buffer))]);
self.onmessage = async (e) => {
  const m = e.data;
  if (m.library) { registerPatterns(m.library.families); registerGlyphs(m.library.glyphs); registerMurals(m.library.murals); registerGreek(m.library.greek); R = m.res; return; }
  try {
    const had = m.keep ? await take(m.keep) : null;
    if (had) { self.postMessage({ key: m.key, ...had }, buffers(had)); return; }
    const t0 = performance.now(), tile = renderPattern(m.pattern, { palette: m.palette, params: m.params, res: m.res });
    const cx = (cv ??= new OffscreenCanvas(R, R)).getContext("2d", { willReadFrequently: true }), n = tile.across, row = R * 4, out = new Uint8Array(n * R * row), W = tile.canvas.width, H = tile.canvas.height;
    for (let k = 0; k < n; k++) {
      cx.clearRect(0, 0, R, R); cx.drawImage(tile.canvas, k * W / n, 0, W / n, H, 0, 0, R, R);
      const px = cx.getImageData(0, 0, R, R).data, base = k * R * row;
      for (let y = 0; y < R; y++) out.set(px.subarray(y * row, (y + 1) * row), base + (R - 1 - y) * row);
    }
    // (`bc`: its layers compressed here as the page's array has them -- archmat.js compressLayer -- so the page has only to hand them to the GPU)
    const done = { size: tile.size, repeat: tile.repeat, across: n, ...(m.bc ? { levels: Array.from({ length: n }, (_, k) => bc1Levels(out.subarray(k * R * row, (k + 1) * R * row), R)) } : { px: out }) };
    if (m.keep && performance.now() - t0 > SLOW) await keep(m.keep, done);
    self.postMessage({ key: m.key, ...done }, buffers(done));
  } catch (err) {
    self.postMessage({ key: m.key, err: String(err?.message ?? err) });
  }
};
