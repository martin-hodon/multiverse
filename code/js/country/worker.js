// The country's tiles, made off the main thread (country.js asks, nearest first): the world's own land function (land.js)
// built once from its numbers, then a tile's arrays (tiles.js) for every request, or a square of the map (chart.js), handed
// over, not copied.
import { makeCountry } from "./land.js";
import { buildTile } from "./tiles.js";
import { chart } from "./chart.js";
let L = null, look = null;
self.onmessage = ({ data: m }) => {
  if (m.cfg) { L = makeCountry(m.cfg); look = m.look; return; }
  if (m.chart) { const rgba = chart(m.chart, { h: L.groundH, wet: L.waterSD, wood: L.wooded }); self.postMessage({ key: m.key, rgba }, [rgba.buffer]); return; }
  const tile = buildTile(L, m.tile, look), hand = [];
  for (const part of Object.values(tile ?? {})) for (const a of part instanceof Float32Array ? [part] : Object.values(part ?? {})) hand.push(a.buffer);
  self.postMessage({ key: m.key, tile }, hand);
};
