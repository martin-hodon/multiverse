// THE SCULPTED BODIES' BUILDER, off the main thread (bodies.js hands it a body, bodymesh.js meshes it): a species'
// surface takes a second or more to sample, mesh and simplify -- a herd of species at once would stall the world.
// Three jobs (2026-11-08): `shape` (bodymesh.js buildShape: the surface, meshed and simplified -- the expensive part,
// shared by every coat and variant of that shape), `dress` (dressBody: a body painted on a shape built before, for it or
// for another look of it) and `body` (both at once, as it always was).
// (and each dressed body's third, very far mesh made here too: bodyfar.js)
import { buildShape, dressBody } from "./bodymesh.js";
import { withVeryFar } from "./bodyfar.js";
import { packBody } from "./bodypack.js";   // (`pack`: each level as the GPU takes it -- bodies.js geometry)
import { useFastField } from "./sculpt.js";
import { loadCore, fastField } from "./wasmcore.js";
// (the field in WebAssembly, 2026-11-25: wasmcore.js -- each worker instantiates mvcore.wasm; a job waits for it.
//  `?wasm=0` on the page reaches this worker by its URL: bodies.js hands the query on)
const coreReady = loadCore().then((ok) => { if (ok) useFastField(fastField); });
const arrays = (o) => Object.values(o ?? {}).filter((v) => ArrayBuffer.isView(v)).map((v) => v.buffer);
self.onmessage = async ({ data: { id, op = "body", body, shape, family, pack } }) => {
  await coreReady;
  try {
    if (op === "shape") {
      const S = buildShape(body, { family });
      self.postMessage({ id, B: S }, [...S.lods.flatMap(arrays), ...S.quills.flatMap(arrays)]);
      return;
    }
    const S = op === "dress" ? shape : buildShape(body), B0 = withVeryFar(dressBody(body, S), S), B = pack ? packBody(B0) : B0;
    self.postMessage({ id, B }, B.lods.flatMap(arrays));
  } catch (e) { self.postMessage({ id, error: e.stack ?? String(e) }); }
};
