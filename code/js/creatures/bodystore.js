// THE BUILT BODIES KEPT IN THE BROWSER (an IndexedDB): bodies.js takes them from here, and whoever has one fresh puts it --
// the worker that made it, mostly (bodyworker.js): a put copies the whole mesh first, some 10 ms that the frame is spared.
const skip = typeof location !== "undefined" && /[?&]bodycache=0/.test(location.search);   // (?bodycache=0: nothing kept, nothing taken)
let opened = null;
const db = () => opened ??= new Promise((ok) => {
  if (skip || typeof indexedDB === "undefined") return ok(null);
  const r = indexedDB.open("multiverse-bodies", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("b");
  r.onsuccess = () => ok(r.result); r.onerror = () => ok(null);
});
const ask = async (mode, f) => {
  const D = await db();
  if (!D) return null;
  return new Promise((ok) => { try { const q = f(D.transaction("b", mode).objectStore("b")); q.onsuccess = () => ok(q.result ?? null); q.onerror = () => ok(null); } catch { ok(null); } });
};
export const takeBody = (key) => ask("readonly", (s) => s.get(key));
/** resolves once the thing is copied (its arrays may go elsewhere then); written in the background */
export const putBody = async (key, thing) => { if (await db()) ask("readwrite", (s) => s.put(thing, key)); await null; };
