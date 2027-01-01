// A SHIP'S FOOTING, READ IN A WORKER: a liner's decks take two seconds, which no frame has.
//   footingOf(built, { at, over, from }) -> a promise of the footing (shipdecks.js footingFrom), asked from the point `from` of
//                                          the item; at: on the gangplank's deck; over: how far above it to look
import { footingFrom } from "./shipdecks.js";

const waiting = new Map(); let worker = null, asked = 0;
function start() {
  worker = new Worker(new URL("./decks_worker.js", import.meta.url), { type: "module" });
  worker.onmessage = ({ data: { key, data } }) => { waiting.get(key)(data); waiting.delete(key); };
  worker.onerror = (e) => { e.preventDefault?.(); console.error("ships: decks not read (" + (e.message || "?") + ")"); };
}

export async function footingOf(built, { at, over, from }) {
  if (!worker) start();
  const key = ++asked, groups = built.groups.map(({ roles, pos, idx }) => ({ roles, pos, idx }));
  const data = await new Promise((ok) => { waiting.set(key, ok); worker.postMessage({ key, built: { groups, bounds: built.bounds }, at, over }); });
  return footingFrom(data, from);
}
