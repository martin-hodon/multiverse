// A share of a building's finishing, off the main thread (finishpool.js): the building and its finish once, then stretch
// after stretch of its parts, each answered with its groups; or the light its windows cast, once the groups are whole.
import { finishPieces, castLight } from "./arch/finish.js";
let B = null;
self.onmessage = (e) => {
  const m = e.data;
  try {
    if (m.asm) { B = { asm: m.asm, finish: m.finish, sun: m.sun, sizes: new Map(m.finish.rules.map((r, i) => [r, m.sizes[i]])) }; return; }
    const back = [];
    if (m.cast) {
      const out = castLight(m.cast.map((g) => ({ ...g, rule: B.finish.rules[g.key] })), B.asm, B.sun)
        .map((g) => { back.push(g.pos.buffer, g.nor.buffer, g.uv.buffer); return { ...g, rule: undefined, key: B.finish.rules.indexOf(g.rule) }; });
      self.postMessage({ job: m.job, out }, back);
      return;
    }
    const out = finishPieces(B.asm, B.finish, { sizeOf: (r) => B.sizes.get(r) ?? [1, 1], mix: false, from: m.from, to: m.to }).groups.map((g) => {
      back.push(g.pos.buffer, g.nor.buffer); if (g.uv) back.push(g.uv.buffer);
      return { ...g, rule: undefined, key: g.rule ? B.finish.rules.indexOf(g.rule) : g.glass ? "glass" : "stone" };
    });
    self.postMessage({ job: m.job, out }, back);
  } catch (err) { self.postMessage({ job: m.job, err: String(err?.message ?? err) }); }
};
