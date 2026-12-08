// THE BLOCK COMPRESSION'S WORKERS (2026-12-02): two module workers (bc1_worker.js) that close 3 s after their last job --
// a worker's heap is the renderer's memory while it lives. compress(px, w, h, alpha) -> Promise of the levels (bc1.js:
// BC1 for a square RGBA layer, BC3 with `alpha`); px (RGBA, its rows as the texture wants them) is handed over, not
// copied -- the caller lets it go. Without workers (node: the checks) at once, on this thread.
import { bc1Levels, bc3Levels } from "./bc1.js";
const P = { workers: [], next: 0, jobs: new Map(), id: 0, idle: null };
export function compress(px, w, h, alpha = false) {
  if (typeof Worker === "undefined") return Promise.resolve(alpha ? bc3Levels(px, w, h) : bc1Levels(px, w));
  clearTimeout(P.idle);
  if (P.workers.length < 2) {
    const wk = new Worker(new URL("./bc1_worker.js", import.meta.url), { type: "module" });
    wk.onmessage = (e) => {
      const j = P.jobs.get(e.data.id);
      P.jobs.delete(e.data.id);
      j?.ok(e.data.levels);
      if (!P.jobs.size) P.idle = setTimeout(idle, 3000);
    };
    wk.onerror = (e) => { e.preventDefault(); console.warn("block compression: a worker failed (" + (e.message || "?") + ")"); };
    P.workers.push(wk);
  }
  const id = ++P.id;
  return new Promise((ok) => {
    P.jobs.set(id, { ok });
    P.workers[P.next++ % P.workers.length].postMessage({ id, px: px.buffer, w, h, alpha }, [px.buffer]);
  });
}
function idle() { if (!P.jobs.size) for (const w of P.workers.splice(0)) w.terminate(); }
