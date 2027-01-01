// THE PREGEN TILES, KEPT AS THEIR PNG FILES AND DECODED ONLY WHEN A FINISH ASKS FOR ONE (2026-11-25).
//
// pregen.js loadPregen decoded every tile a world's buildings might use, all at once: the modern town 649 of them,
// ~700 MB of canvases held before the first was drawn into the tile array -- of which ~270 ever were. The load
// peaked at 3.5 GB. This store stands in for PREGEN.tiles (a Map's has / get / set / delete / clear / size): it holds
// the files as fetched (~85 KB each) and decodes one synchronously -- the finish's tile is drawn the moment it is asked
// for (archmat.js finishTile) -- the first time `get` is called. The tile array then lets the canvas go (tileLayer).
//
// (pregen.js is not edited for this: its source is hashed into every section of the cache, and an edit to it sends
//  all of them back to building. Instead, while loadPregen runs this store says it has every tile -- so loadPregen
//  fetches none -- and fill() then fetches the files of the tiles the buildings name.)
import { unzlibSync } from "https://unpkg.com/fflate@0.8.2/esm/browser.js";
import { PREGEN, PREGEN_BASE } from "./pregen.js";
import { W as core, pngDecode } from "../engine/wasmcore.js";

class LazyTiles {
  constructor() { this.files = new Map(); this.decoded = new Map(); this.filling = true; }
  get size() { return this.files.size + this.decoded.size; }
  has(k) { return this.filling || this.files.has(k) || this.decoded.has(k); }
  get(k) {
    if (this.decoded.has(k)) return this.decoded.get(k);
    const f = this.files.get(k); if (!f) return undefined;
    this.files.delete(k);
    const cv = pngCanvas(f);
    if (cv) this.decoded.set(k, cv);
    return cv ?? undefined;   // (a PNG this reader does not take: drawn from scratch, as without pregen)
  }
  // a tile of `size` square straight into the tile array's form (bottom row first), no canvas -- or null (another
  // size, a file this reader does not take: get() then gives the canvas)
  pixels(k, size) {
    const f = this.files.get(k); if (!f || f.length < 24) return null;
    const dv = new DataView(f.buffer, f.byteOffset, 24);
    if (dv.getUint32(16) !== size || dv.getUint32(20) !== size) return null;
    const img = pngRGBA(f, { flip: true, into: new Uint8Array(size * size * 4) });
    if (img) this.files.delete(k);
    return img?.data ?? null;
  }
  set(k, v) { this.decoded.set(k, v); return this; }
  delete(k) { return this.files.delete(k) | this.decoded.delete(k); }
  clear() { this.files.clear(); this.decoded.clear(); }
  // the files of the tiles these buildings name (keys of the manifest's `buildings`, as loadPregen was given them)
  async fill(buildings) {
    this.filling = false;
    const m = PREGEN.manifest;
    if (!m || !PREGEN.ok.tiles) return 0;
    const want = new Set();
    for (const b of buildings) for (const k of m.buildings?.[b]?.tiles ?? []) if (m.tiles?.[k]) want.add(k);
    await Promise.allSettled([...want].map(async (k) => {
      const r = await fetch(PREGEN_BASE + m.tiles[k]);
      if (r.ok) this.files.set(k, new Uint8Array(await r.arrayBuffer()));
    }));
    return this.files.size;
  }
}

// install before loadPregen (not while build/pregen.html makes the parts: it writes the tiles out from their canvases;
// a world recording -- index.html?pregenrecord -- writes only the tiles the cache has not got, drawn afresh, so it
// takes the cache's own lazily like any load: decoding all ~650 of them killed the modern town's recording)
export function lazyPregenTiles() {
  if ((PREGEN.record && !PREGEN.record.world) || PREGEN.tiles instanceof LazyTiles) return null;
  return (PREGEN.tiles = new LazyTiles());
}

// a PNG -- 8-bit RGBA, not interlaced, as code/build/pregen.py writes them -- decoded synchronously; null otherwise.
// `flip`: bottom row first (as the tile array's layers are); the inflate goes into one buffer of the known size, and
// the scanlines into `into` when given (fflate's own growing buffer was 645 MB made and dropped in a load)
const SIG = [137, 80, 78, 71, 13, 10, 26, 10];
let RAW = null;   // (the inflated scanlines: one buffer, reused -- it is read before the next tile is decoded)
export function pngRGBA(buf, { flip = false, into = null, js = false } = {}) {
  if (SIG.some((b, i) => buf[i] !== b)) return null;
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength), idat = [];
  let w = 0, h = 0, at = 8, n = 0;
  while (at + 8 <= buf.length) {
    const len = dv.getUint32(at), type = String.fromCharCode(buf[at + 4], buf[at + 5], buf[at + 6], buf[at + 7]), d = at + 8;
    if (type === "IHDR") {
      w = dv.getUint32(d); h = dv.getUint32(d + 4);
      if (buf[d + 8] !== 8 || buf[d + 9] !== 6 || buf[d + 12] !== 0) return null;   // (bit depth 8, colour type 6, no interlace)
    } else if (type === "IDAT") { idat.push(buf.subarray(d, d + len)); n += len; }
    else if (type === "IEND") break;
    at = d + len + 4;
  }
  if (!w || !h) return null;
  const z = new Uint8Array(n); let o = 0; for (const c of idat) { z.set(c, o); o += c.length; }
  if (core && !js) {   // (in WebAssembly, where mvcore.wasm is loaded: wasmcore.js -- the same bytes)
    const out = into ?? new Uint8ClampedArray(w * h * 4);
    if (pngDecode(z, w, h, flip, out)) return { w, h, data: out };
  }
  const row = w * 4, need = (row + 1) * h;
  if (!RAW || RAW.length < need) RAW = new Uint8Array(need);
  const raw = unzlibSync(z, { out: RAW.length === need ? RAW : RAW.subarray(0, need) }), out = into ?? new Uint8ClampedArray(row * h);
  const rowAt = (y) => (flip ? h - 1 - y : y) * row;
  for (let y = 0, s = 0; y < h; y++) {
    const f = raw[s++], cur = rowAt(y), prev = y ? rowAt(y - 1) : 0;
    for (let x = 0; x < row; x++, s++) {
      const a = x >= 4 ? out[cur + x - 4] : 0, b = y ? out[prev + x] : 0, c = x >= 4 && y ? out[prev + x - 4] : 0;   // (left, up, up-left: the rows as the file has them)
      let v = raw[s];
      if (f === 1) v += a;
      else if (f === 2) v += b;
      else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      out[cur + x] = v & 255;
    }
  }
  return { w, h, data: out };
}
// (wasmcheck.html: the two decoders side by side -- pngRGBA in JS, and through the module)
export const pngRGBAjs = (buf, o = {}) => pngRGBA(buf, { ...o, js: true });
export const pngRGBAwasm = (buf, o = {}) => (core ? pngRGBA(buf, o) : null);
function pngCanvas(buf) {
  const img = pngRGBA(buf); if (!img) return null;
  const cv = typeof OffscreenCanvas !== "undefined" ? new OffscreenCanvas(img.w, img.h) : Object.assign(document.createElement("canvas"), { width: img.w, height: img.h });
  cv.getContext("2d", { willReadFrequently: true }).putImageData(new ImageData(img.data, img.w, img.h), 0, 0);
  try { img.data.buffer.transfer?.(0); } catch { /* (not detachable) */ }   // (the canvas has its copy: the decoded pixels let go now)
  return cv;
}
