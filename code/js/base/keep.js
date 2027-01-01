// KEPT IN THE BROWSER between visits: a shelf of an IndexedDB, things filed under a key with the time they were put there.
// Where there is none, or no room on it, nothing is kept and take gives null: whoever asks makes the thing again.
//   const shelf = keepsake(name, most)
//   shelf.take(key) -> Promise of what keep put there (an object), or null
//   shelf.keep(key, thing), shelf.trim()       (trim: only the `most` latest stay)
export function keepsake(name, most) {
  let db = null;
  const open = () => db ??= new Promise((ok) => {
    if (typeof indexedDB === "undefined") return ok(null);
    const r = indexedDB.open(name, 1);
    r.onupgradeneeded = () => r.result.createObjectStore("t").createIndex("at", "at");
    r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => ok(null);
  });
  const ask = async (mode, f) => { const D = await open(); if (!D) return null; return new Promise((ok) => { try { const q = f(D.transaction("t", mode).objectStore("t")); q.onsuccess = () => ok(q.result ?? null); q.onerror = () => ok(null); } catch { ok(null); } }); };
  return {
    async take(key) { const t = await ask("readonly", (s) => s.get(key)); if (!t) return null; const { at, ...thing } = t; return thing; },
    keep: (key, thing) => ask("readwrite", (s) => s.put({ ...thing, at: Date.now() }, key)),
    async trim() {
      let over = (await ask("readonly", (s) => s.count()) ?? 0) - most;
      if (over > 0) await ask("readwrite", (s) => { const q = s.index("at").openCursor(); q.addEventListener("success", () => { const c = q.result; if (c && over-- > 0) { c.delete(); c.continue(); } }); return q; });
    },
  };
}
