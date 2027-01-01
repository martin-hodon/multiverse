// THE SCULPTED BODIES' BUILDER, off the main thread (bodies.js hands it a body, bodymesh.js meshes it): a species'
// surface takes a second or more to sample, mesh and simplify -- a herd of species at once would stall the world.
// Three jobs (2026-11-08): `shape` (bodymesh.js buildShape: the surface, meshed and simplified -- the expensive part,
// shared by every coat and variant of that shape), `dress` (dressBody: a body painted on a shape built before, for it or
// for another look of it) and `body` (both at once, as it always was).
// (and each dressed body's third, very far mesh made here too: bodyfar.js)
import { shapeSteps, dressSteps, jobRoom, fieldJob } from "./bodymesh.js";
import { withVeryFar } from "./bodyfar.js";
import { withMouth } from "./mouths.js";   // (its lips cut and its jaw hung, on the dressed body: the shape stays as it was)
import { putBody } from "./bodystore.js";   // (`keep`: under this key, before it is handed back)
import { packBody } from "./bodypack.js";   // (`pack`: each level as the GPU takes it -- bodies.js geometry)
import { useFastField } from "./sculpt.js";
import { loadCore, fastField } from "../engine/wasmcore.js";
// (the field in WebAssembly, 2026-11-25: wasmcore.js -- each worker instantiates mvcore.wasm; a job waits for it.
//  `?wasm=0` on the page reaches this worker by its URL: bodies.js hands the query on)
const coreReady = loadCore().then((ok) => { if (ok) useFastField(fastField); });
const arrays = (o) => Object.values(o ?? {}).filter((v) => ArrayBuffer.isView(v)).map((v) => v.buffer);
// HELPERS (2026-12-26, the asset viewer: an animal opened took one to three seconds, on one processor of many): with
// `?helpers=N` this worker has N more of its own kind, and what bodymesh.js asks for in jobs -- stretches of points read
// from the field -- is shared out among them and itself; the numbers are the same, whoever does them. A helper that
// cannot be made or fails is done without. (The game has none: its workers' memory counts there -- bodies.js WORKERS.)
const HELPERS = +new URLSearchParams(self.location?.search ?? "").get("helpers") || 0;
let helpers = null, turn = 0, room = null;   // (room, as a helper: the body whose jobs come now)
function crew() {
  if (helpers) return helpers;
  helpers = [];
  const u = new URL(import.meta.url); u.searchParams.delete("helpers");
  for (let i = 0; i < HELPERS; i++) try {
    const w = new Worker(u, { type: "module" }), h = { w, turn: 0, job: null };
    w.onmessage = ({ data }) => { const j = h.job; h.job = null; data.error ? j.no(data.error) : j.ok(data.out); };
    w.onerror = () => { const j = h.job; h.job = null; helpers = helpers.filter((x) => x !== h); j?.no("failed"); };
    helpers.push(h);
  } catch { break; }
  return helpers;
}
const buffers = (o) => (ArrayBuffer.isView(o) ? [o.buffer] : arrays(o));
const pause = () => new Promise((ok) => { const c = new MessageChannel(); c.port1.onmessage = ok; c.port2.postMessage(0); });   // (the helpers' answers let in)
async function shared(steps, body, family) {
  const t = ++turn; let mine = null, s = steps.next();
  const here = (j) => fieldJob(mine ?? (mine = jobRoom(body, family)), j);
  while (!s.done) {
    const jobs = s.value, out = new Array(jobs.length); let next = 0;
    const help = async (h) => {
      while (next < jobs.length) {
        const i = next++;
        try { out[i] = await new Promise((ok, no) => { h.job = { ok, no }; h.w.postMessage({ job: jobs[i], ...(h.turn === t ? {} : { of: { body, family } }) }); h.turn = t; }); }
        catch { helpers = helpers.filter((x) => x !== h); out[i] = here(jobs[i]); return; }
      }
    };
    const own = async () => { while (next < jobs.length) { const i = next++; out[i] = here(jobs[i]); if (HELPERS) await pause(); } };
    await Promise.all([...(jobs.length > 1 && HELPERS ? crew() : []).map(help), own()]);
    s = steps.next(out);
  }
  return s.value;
}
self.onmessage = async ({ data: { id, op = "body", body, shape, family, pack, keep, keepShape, job, of } }) => {
  await coreReady;
  if (job) {
    try { if (of) room = jobRoom(of.body, of.family); const out = fieldJob(room, job); self.postMessage({ out }, buffers(out)); }
    catch (e) { self.postMessage({ error: e.stack ?? String(e) }); }
    return;
  }
  try {
    if (op === "shape") {
      const S = await shared(shapeSteps(body, { family }), body, family);
      if (keep) await putBody(keep, S);
      self.postMessage({ id, B: S }, [...S.lods.flatMap(arrays), ...S.quills.flatMap(arrays)]);
      return;
    }
    if (keepShape) await putBody(keepShape, shape);
    const S = op === "dress" ? shape : await shared(shapeSteps(body), body, null), B0 = withMouth(withVeryFar(await shared(dressSteps(body, S), body, null), S), S, body), B = pack ? packBody(B0) : B0;
    if (keep) await putBody(keep, B);
    self.postMessage({ id, B }, B.lods.flatMap(arrays));
  } catch (e) { self.postMessage({ id, error: e.stack ?? String(e) }); }
};
