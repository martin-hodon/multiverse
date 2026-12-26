// THE SLOW TILES KEPT (2026-12-26, the asset viewer). A mosaic laid stone by stone or a story window takes seconds to draw
// (Aachen's 23 mosaics: ninety of one processor), so a tile that took longer than SLOW ms stays in the browser's IndexedDB
// (compressed for the GPU: 170 kB) and the next visit reads it. Filed under what it was made from: pregen.js tileKey (the pattern, all it uses, its
// colours, params), the library's glyphs, murals and Greek figures, and the source of every module that draws
// (tile_worker.js and all it imports, followed file by file) -- an edit to any of them and it is drawn anew. Where the
// sources cannot be read (a page opened from the disk) nothing is kept. `?tilestore=0` skips it.
//   drawnBy() -> Promise of the drawing code's hash, or null       (the page: archmat.js drawTilesNow)
//   take(key), keep(key, tile), trim()                             (take, keep: tile_worker.js)
export const SLOW = 250, MOST = 500;                 // (ms; tiles kept, the latest)
const db = (() => { let p = null; return () => p ??= new Promise((ok) => {
  if (typeof indexedDB === "undefined") return ok(null);
  const r = indexedDB.open("multiverse-tiles", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("t").createIndex("at", "at");
  r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => ok(null);
}); })();
const ask = async (mode, f) => { const D = await db(); if (!D) return null; return new Promise((ok) => { try { const q = f(D.transaction("t", mode).objectStore("t")); q.onsuccess = () => ok(q.result ?? null); q.onerror = () => ok(null); } catch { ok(null); } }); };

export async function take(key) {
  const t = await ask("readonly", (s) => s.get(key)); if (!t) return null;
  const { at, ...tile } = t; return tile;
}
export const keep = (key, tile) => ask("readwrite", (s) => s.put({ ...tile, at: Date.now() }, key));   // (no room: null, and it is drawn again next time)
export async function trim() {
  let over = (await ask("readonly", (s) => s.count()) ?? 0) - MOST;
  if (over > 0) await ask("readwrite", (s) => { const q = s.index("at").openCursor(); q.addEventListener("success", () => { const c = q.result; if (c && over-- > 0) { c.delete(); c.continue(); } }); return q; });
}
let code = null;
export const drawnBy = () => code ??= (async () => {
  if (/[?&]tilestore=0/.test(globalThis.location?.search ?? "")) return null;
  const texts = new Map(), read = async (url) => {
    if (texts.has(url)) return; texts.set(url, "");
    const r = await fetch(url); if (!r.ok) throw new Error(url);
    const t = await r.text(); texts.set(url, t);
    if (/\.m?js$/.test(url)) await Promise.all([...t.matchAll(/(?:\bfrom|\bimport)\s*\(?\s*["'](\.{1,2}\/[^"']+)["']/g)].map((m) => read(new URL(m[1], url).href)));
  };
  try { await read(new URL("./tile_worker.js", import.meta.url).href); } catch { return null; }
  let a = 0x811c9dc5, b = 0x9e3779b9;
  for (const [u, t] of [...texts].sort((x, y) => (x[0] < y[0] ? -1 : 1))) for (const s of [u, t]) for (let i = 0; i < s.length; i++) { a = Math.imul(a ^ s.charCodeAt(i), 16777619); b = Math.imul(b ^ s.charCodeAt(i), 2246822519); b ^= b >>> 15; }
  return (a >>> 0).toString(36) + (b >>> 0).toString(36);
})();
