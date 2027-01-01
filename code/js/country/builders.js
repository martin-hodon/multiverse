// THE COUNTRY'S BUILDERS: a few workers (build_worker.js), each with one order at a time.
//   const builders = createBuilders()
//   builders.ahead(models)         these are made, whole, while there is nothing else to do: the houses of the towns, ordered
//                                  while the home is still being built (the processors idle then)
//   builders.order(key, m, full)   -> a promise of the building, or null where it could not be made; what was ordered ahead
//                                  is handed over    m: { def, params, finish, most, open }; m.dress is set, its finish
//   builders.free()  .idle()       one has nothing to do; none has; both only of what is ordered now
import { PATTERN_LIBRARY, FINISHES, finishFor } from "../arch/architecture.js";
import { LIGHT } from "../engine/light.js";

const BUILDERS = Math.max(1, Math.min(3, ((globalThis.navigator?.hardwareConcurrency ?? 4) >> 1) - 1));
const PLAIN = { finish: { rules: [], stone: {} }, sizes: [] };
const same = (m) => JSON.stringify([m.def, m.params ?? {}, m.most, !!m.open]);

export function createBuilders() {
  const waiting = new Map(), queue = [], made = new Map();   // made: ordered ahead, by what it is -> { promise, dress }
  const dressed = (m) => m.dress ??= finishFor(m.def, m.finish ?? FINISHES[m.def]) ?? PLAIN;
  const crew = Array.from({ length: BUILDERS }, () => {
    const w = new Worker(new URL("./build_worker.js", import.meta.url), { type: "module" }), b = { w, busy: false };
    w.postMessage({ library: PATTERN_LIBRARY });
    w.onerror = (e) => { e.preventDefault?.(); console.error("country: a builder failed (" + (e.message || "?") + ")"); };
    w.onmessage = ({ data }) => {
      const ok = waiting.get(data.key); waiting.delete(data.key); b.busy = false;
      if (data.err) console.warn(`country: ${data.key} could not be built (${data.err.split("\n")[0]})`);
      ok(data.err ? null : data); next();
    };
    return b;
  });
  const free = () => crew.find((b) => !b.busy), idle = () => crew.every((b) => !b.busy);
  const send = (b, key, m, full) => new Promise((ok) => {
    b.busy = true; waiting.set(key, ok);
    b.w.postMessage({ key, doc: m.def, params: m.params ?? {}, ...dressed(m), sun: LIGHT.dir, most: m.most, open: !!m.open, full });
  });
  function next() { for (let b; queue.length && (b = free());) { const { key, m, ok } = queue.shift(); send(b, key, m, true).then(ok); } }
  return {
    free, idle,
    ahead(models) {
      for (const m of models) made.set(same(m), { dress: dressed(m), promise: new Promise((ok) => queue.push({ key: "ahead " + made.size, m, ok })) });
      next();
    },
    order(key, m, full) {
      const kept = made.get(same(m));
      if (kept) { made.delete(same(m)); m.dress = kept.dress; return kept.promise; }
      return send(free(), key, m, full);
    },
    has: (m) => made.has(same(m)),
  };
}
