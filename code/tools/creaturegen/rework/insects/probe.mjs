// node --import ../../reg.mjs probe.mjs FILE.json < rays.json  -> JSON [[x, y, z, nx, ny, nz] | null, ...]
// rays: { "without": "regex over shape ids left out of the field", "rays": [[x, y, z, dx, dy, dz, (far)], ...] } in metres;
// each marched from its start toward d to where the field (the species' sculpted shapes, built as the game builds them,
// paints left out) first crosses zero -- its first exit if it starts inside, its first entry if outside
import { readFileSync } from "fs";
const R = "/home/martin/store/apps/multiverse/";
globalThis.fetch = async (u) => ({ json: async () => JSON.parse(readFileSync(new URL(u))) });
const { buildCreature } = await import(R + "code/js/creatures/creatures.js");
const { markSculpt, sculptOf } = await import(R + "code/js/creatures/bodyspec.js");
const { field, gradient } = await import(R + "code/js/creatures/sculpt.js");
const d = JSON.parse(readFileSync(process.argv[2]));
const q = JSON.parse(readFileSync(0));
const s = sculptOf(markSculpt(buildCreature(d, new Map()))).sculpted;
const RX = q.without ? new RegExp(q.without) : null;
const F = field(s.prims.filter((p) => !(RX && RX.test(p.id ?? "")) && p.type !== "horn" && p.type !== "fin")), dist = F.dist;
const out = [];
for (const [x, y, z, dx0, dy0, dz0, far0] of q.rays) {
  const n = Math.hypot(dx0, dy0, dz0), dx = dx0 / n, dy = dy0 / n, dz = dz0 / n, far = far0 ?? 1;
  const sg = Math.sign(dist(x, y, z)) || 1, step = far / 4000;
  let t = 0, hit = null;
  while (t < far) { const t2 = t + step; if (Math.sign(dist(x + dx * t2, y + dy * t2, z + dz * t2)) !== sg) { let lo = t, hi = t2;
      for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (Math.sign(dist(x + dx * m, y + dy * m, z + dz * m)) === sg) lo = m; else hi = m; }
      hit = (lo + hi) / 2; break; } t = t2; }
  if (hit === null) { out.push(null); continue; }
  const P = [x + dx * hit, y + dy * hit, z + dz * hit], g = gradient(dist, P[0], P[1], P[2], far * 1e-4);
  out.push([...P, ...g].map((v) => +v.toFixed(7)));
}
console.log(JSON.stringify(out));
