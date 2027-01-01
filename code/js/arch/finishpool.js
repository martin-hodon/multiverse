// A BUILDING FINISHED BY MANY PROCESSORS (2026-12-26). code/js/arch/finish.js finishPieces goes through a building's surfaces part
// by part, no part asking what another was given: so its parts are shared out among a few module workers
// (finish_worker.js), a stretch at a time to whichever is free, and the stretches' groups joined in the parts' own order
// -- the same groups, float for float, as one thread would have made. The page stays alive meanwhile.
//   piecesOf(asm, finish, { sizeOf, sun }) -> Promise of finishPieces(...).groups
// A small building is done at once on this thread (handing it over would cost more); so is any that a worker fails at,
// or everything where there are no workers (node: the checks). The workers close 20 s after their last building.
import { finishPieces } from "./finish.js";
const SMALL = 15000, CHUNKS = 3;                 // (triangles; stretches a worker, so that a slow one is not waited for)
const P = { workers: [], idle: null, busy: Promise.resolve() };
export const processors = () => Math.max(1, Math.min(8, (globalThis.navigator?.hardwareConcurrency ?? 2) - 2));

export function piecesOf(asm, finish, { sizeOf, sun = null } = {}) {
  const here = () => finishPieces(asm, finish, { sizeOf, sun, mix: false }).groups;
  const weight = asm.parts.map((p) => p.kind === "item" ? 0 : (p.geometry?.index?.length ?? 0) / 3 * p.instances.length), total = weight.reduce((a, b) => a + b, 0);
  if (typeof Worker === "undefined" || total < SMALL || processors() < 2 || !finish?.rules) return Promise.resolve().then(here);
  // (one building at a time: the next waits its turn)
  return P.busy = P.busy.catch(() => {}).then(() => shared(asm, finish, sizeOf, sun, weight, total))
    .catch((e) => { console.warn("finishing: the workers failed (" + (e?.message ?? e) + "), done on the page"); drop(); return here(); });
}
function drop() { clearTimeout(P.idle); for (const w of P.workers.splice(0)) w.terminate(); }

async function shared(asm, finish, sizeOf, sun, weight, total) {
  clearTimeout(P.idle);
  const n = processors(), jobs = [];
  while (P.workers.length < n) P.workers.push(new Worker(new URL("./finish_worker.js", import.meta.url), { type: "module" }));
  let from = 0, sum = 0;
  weight.forEach((w, i) => { sum += w; if (sum >= total / (n * CHUNKS) || i === weight.length - 1) { jobs.push({ from, to: i + 1 }); from = i + 1; sum = 0; } });
  // (what the finishing reads of a building, and no more: its parts as numbers and words)
  const doc = { asm: { parts: asm.parts.map(({ item, ...p }) => p) }, finish: { ...finish }, sizes: finish.rules.map((r) => r.pattern ? sizeOf(r) : null), sun };
  const run = (list) => new Promise((ok, fail) => {
    const out = []; let next = 0, left = list.length;
    for (const w of P.workers) {
      const give = () => { if (next < list.length) { w.postMessage({ job: next, ...list[next] }); next++; } };
      w.onmessage = ({ data: m }) => { if (m.err) return fail(new Error(m.err)); out[m.job] = m.out; if (!--left) return ok(out); give(); };
      w.onerror = (e) => { e.preventDefault?.(); fail(new Error(e.message || "a worker did not start")); };
      w.onmessageerror = () => fail(new Error("a message was not read"));
      give();
    }
  });
  for (const w of P.workers) w.postMessage(doc);
  const by = new Map();
  for (const stretch of await run(jobs)) for (const g of stretch) (by.get(g.key) ?? by.set(g.key, []).get(g.key)).push(g);
  const joined = (list, k) => { if (list.length === 1) return list[0][k]; const a = new Float32Array(list.reduce((s, g) => s + g[k].length, 0)); let i = 0; for (const g of list) { a.set(g[k], i); i += g[k].length; } return a; };
  const groups = [...by].map(([key, list]) => {
    const parts = new Map(); for (const g of list) for (const [k, v] of g.parts) parts.set(k, (parts.get(k) ?? 0) + v);
    return { rule: typeof key === "number" ? finish.rules[key] : null, glass: list[0].glass, pos: joined(list, "pos"), nor: joined(list, "nor"), uv: list[0].uv ? joined(list, "uv") : null, parts };
  });
  const lit = sun ? groups.filter((g) => g.rule?.map === "opening") : [];
  if (lit.length) {   // (what one window's light meets is remembered for the next's: one worker, all of them)
    const [cast] = await run([{ cast: lit.map((g) => ({ ...g, rule: undefined, key: finish.rules.indexOf(g.rule) })) }]);
    groups.push(...cast.map(({ key, ...g }) => ({ ...g, rule: finish.rules[key] })));
  }
  P.idle = setTimeout(drop, 20000);
  return groups;
}
