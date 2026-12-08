// The block compression (bc1.js), off the main thread: an RGBA image in, its compressed levels out -- BC1 for a finish
// tile's square layer (R), BC3 for an image with alpha of any shape (w, h, alpha: a plant's spray atlas). bcpool.js.
import { bc1Levels, bc3Levels } from "./bc1.js";
self.onmessage = (e) => {
  const { id, px, w, h, alpha } = e.data, a = new Uint8Array(px), levels = alpha ? bc3Levels(a, w, h) : bc1Levels(a, w);
  self.postMessage({ id, levels }, levels.map((l) => l.data.buffer));
};
