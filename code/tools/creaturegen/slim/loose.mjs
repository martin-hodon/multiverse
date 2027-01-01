// loose.mjs (2026-12-29): THE PIECES OF AN ANIMAL'S SKIN THAT ARE NOT ITS SKIN. A sculpted body is one surface; a closed
// piece apart from it is a shape hanging in the air beside it ("out": a belly's spots under the belly) or a hollow inside it
// nobody sees ("in": the gap where shapes meet round nothing), and both cost triangles the rest could use.
//
//     node code/tools/creaturegen/slim/loose.mjs [--shard i/n] [names ...]
import fs from "node:fs";
const ROOT = new URL("../../../../", import.meta.url), { load } = await import(new URL("test/nodeenv.mjs", ROOT));
const args = process.argv.slice(2), k = args.indexOf("--shard"), [mine, of] = (k < 0 ? "0/1" : args.splice(k, 2)[1]).split("/").map(Number);
const [{ allLooks }, { sculptOf }, BM, S, C] = await Promise.all(["code/js/creatures/species.js", "code/js/creatures/bodyspec.js", "code/js/creatures/bodymesh.js", "code/js/creatures/sculpt.js", "code/js/engine/wasmcore.js"].map(load));
const f0 = globalThis.fetch; globalThis.fetch = async (u) => (String(u).endsWith(".wasm") ? new Response(fs.readFileSync(new URL(u))) : f0(u));
if (await C.loadCore()) S.useFastField(C.fastField);

// each closed piece of a net: its triangles' count, box and signed volume (a hollow's is negative)
function pieces({ pos, tri }) {
  const up = Int32Array.from({ length: pos.length / 3 }, (_, i) => i), top = (v) => { while (up[v] !== v) v = up[v] = up[up[v]]; return v; };
  for (let t = 0; t < tri.length; t += 3) { up[top(tri[t])] = top(tri[t + 1]); up[top(tri[t + 1])] = top(tri[t + 2]); }
  const all = new Map(), P = (v) => pos.subarray(3 * v, 3 * v + 3);
  for (let t = 0; t < tri.length; t += 3) {
    const r = top(tri[t]), q = all.get(r) ?? all.set(r, { n: 0, vol: 0, at: [], lo: [9e9, 9e9, 9e9], hi: [-9e9, -9e9, -9e9] }).get(r), [a, b, c] = [P(tri[t]), P(tri[t + 1]), P(tri[t + 2])];
    q.n++; q.at.push(tri[t]); q.vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6;
    for (const p of [a, b, c]) for (let i = 0; i < 3; i++) { q.lo[i] = Math.min(q.lo[i], p[i]); q.hi[i] = Math.max(q.hi[i], p[i]); }
  }
  return [...all.values()].sort((a, b) => b.n - a.n);
}

// how far a piece is from the main one, by a sample of its corners
const gap = ({ pos }, a, b) => { let best = Infinity; const step = Math.ceil(a.at.length / 300);
  for (let i = 0; i < a.at.length; i += step) { const u = 3 * a.at[i]; for (const w of b.at) { const v = 3 * w, d = (pos[u] - pos[v]) ** 2 + (pos[u + 1] - pos[v + 1]) ** 2 + (pos[u + 2] - pos[v + 2]) ** 2; if (d < best) best = d; } } return Math.sqrt(best); };
const seen = new Set(); let n = 0;
for (const d of allLooks()) {
  if (seen.has(d.name) || (args.length && !args.includes(d.name))) continue; seen.add(d.name);
  let body; try { body = sculptOf(d)?.sculpted; } catch { continue; }
  if (!body || n++ % of !== mine) continue;
  const { F, prims } = BM.jobRoom(body).R, net = S.surfaceNets(F.dist, F.box, body.mesh.cell), [main, ...rest] = pieces(net);
  const named = (q) => { const c = q.lo.map((v, i) => (v + q.hi[i]) / 2); let best = Infinity, who = null; F.prims.forEach((r, i) => { const p = prims[i]; if (r.paint) return; const e = Math.abs(r.d(...c)); if (e < best) { best = e; who = p; } }); return `${who.id ?? who.type}@${who.bone ?? "body"}`; };
  if (rest.length) console.log(`${d.name.padEnd(22)} ${rest.length} apart, ${(100 * rest.reduce((s, q) => s + q.n, 0) / main.n).toFixed(1)} % of its net: ` +
    rest.filter((q) => q.n >= 24).slice(0, 6).map((q) => `${q.vol * main.vol < 0 ? "in" : "out"} ${named(q)} ${q.lo.map((v, i) => ((v + q.hi[i]) / 2).toFixed(3)).join(",")} (${Math.round(1000 * Math.max(...q.hi.map((v, i) => v - q.lo[i])))} mm${q.vol * main.vol < 0 ? "" : `, gap ${(gap(net, q, main) / body.mesh.cell).toFixed(1)} cells`})`).join("; "));
}
