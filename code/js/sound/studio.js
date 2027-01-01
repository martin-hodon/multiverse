// THE STUDIO: every sound of the world that is worked out sample by sample -- a sentence, a laugh, an animal's call, a
// note -- made in a worker and handed back as a promise of its samples. A sentence is 40-120 ms of work: made in the
// frame that asked for it, each greeting was a late frame; so it is heard a moment later instead.
//
//   const studio = createStudio();
//   await studio.text("hello!", "de", voice, "excited")   the arguments of speech.js renderText, and so on:
//   studio.vocal(kind, voice)  .call(name, over)  .note(instrument, midi, vel, dur)  .level(instrument)

export function createStudio() {
  const waiting = new Map(); let ids = 0;
  const worker = new Worker(new URL("./studio_worker.js", import.meta.url), { type: "module" });
  worker.onmessage = ({ data: { id, out, error } }) => {
    const { ok, no } = waiting.get(id); waiting.delete(id);
    error ? no(new Error(`studio: ${error}`)) : ok(out);
  };
  const ask = (kind) => (...args) => new Promise((ok, no) => { waiting.set(++ids, { ok, no }); worker.postMessage({ id: ids, kind, args }); });
  return Object.fromEntries(["text", "vocal", "call", "note", "level"].map((k) => [k, ask(k)]));
}
