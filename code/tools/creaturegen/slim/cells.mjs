// cells.mjs (2026-12-29): IS AN ANIMAL'S GRID FINER THAN ITS MESH NEEDS? A body is meshed on a grid (`mesh.cell`) and the net
// simplified to its budget (`mesh.tris`): where the net has twenty triangles for each one kept, most of the work is thrown
// away. Each animal whose net is more than MOST times its budget is meshed again on coarser grids, and the finished near
// mesh measured against the true surface (its field): the coarsest grid whose mesh lies as near to it as today's is named.
//
//     node code/tools/creaturegen/slim/cells.mjs [--shard i/n] [--out FILE.json] [names ...]
//     node code/tools/creaturegen/slim/cells.mjs --write FILE.json ...     # write the cells found into assets/creatures/
import fs from "node:fs";
import path from "node:path";
const ROOT = new URL("../../../../", import.meta.url), { load } = await import(new URL("test/nodeenv.mjs", ROOT));
const MOST = 6, TRY = [2.2, 1.9, 1.65, 1.45, 1.3, 1.18], POINTS = 9000;
// (how far off the new mesh may lie: no farther than today's, or within these shares of the body's size -- on the mean, for one
//  point in a hundred, in a thousand; a body filling an 800 pixel picture: .4, 1.3 and 4 pixels)
const FINE = { mean: .0005, p99: .0016, far: .005 }, BROKEN = .008;   // (BROKEN: today's mesh misses a thousandth of the surface by more: named)
const args = process.argv.slice(2), take = (n) => { const i = args.indexOf(n); return i < 0 ? null : args.splice(i, 2)[1]; };

// ---- the distance of points to a mesh: its triangles in a hash of cubes ----
function nearest(pos, tri, size) {
  const at = new Map(), key = (i, j, k) => ((i + 2048) * 4096 + j + 2048) * 4096 + k + 2048, f = (v) => Math.floor(v / size);
  for (let t = 0; t < tri.length; t += 3) {
    const lo = [0, 1, 2].map((c) => f(Math.min(...[0, 1, 2].map((v) => pos[3 * tri[t + v] + c])))), hi = [0, 1, 2].map((c) => f(Math.max(...[0, 1, 2].map((v) => pos[3 * tri[t + v] + c]))));
    for (let i = lo[0]; i <= hi[0]; i++) for (let j = lo[1]; j <= hi[1]; j++) for (let k = lo[2]; k <= hi[2]; k++) { const q = key(i, j, k), l = at.get(q); if (l) l.push(t); else at.set(q, [t]); }
  }
  const P = (v) => [pos[3 * v], pos[3 * v + 1], pos[3 * v + 2]];
  return (p) => {
    const c = p.map(f); let best = Infinity;
    for (let r = 0; r <= 12 && best > ((r - 1) * size) ** 2; r++)
      for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) for (let k = -r; k <= r; k++) if (Math.max(Math.abs(i), Math.abs(j), Math.abs(k)) === r)
        for (const t of at.get(key(c[0] + i, c[1] + j, c[2] + k)) ?? []) best = Math.min(best, toTriangle(p, P(tri[t]), P(tri[t + 1]), P(tri[t + 2])));
    return Math.sqrt(best);
  };
}
function toTriangle(p, a, b, c) {   // (squared; Ericson's regions)
  const sub = (u, v) => [u[0] - v[0], u[1] - v[1], u[2] - v[2]], dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
  const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap), at = (v, w) => { const q = sub(p, [0, 1, 2].map((k) => a[k] + ab[k] * v + ac[k] * w)); return dot(q, q); };
  if (d1 <= 0 && d2 <= 0) return dot(ap, ap);
  const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp); if (d3 >= 0 && d4 <= d3) return dot(bp, bp);
  const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return at(d1 / (d1 - d3), 0);
  const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp); if (d6 >= 0 && d5 <= d6) return dot(cp, cp);
  const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return at(0, d2 / (d2 - d6));
  const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 >= d3 && d5 >= d6) { const w = (d4 - d3) / (d4 - d3 + d5 - d6); return at(1 - w, w); }
  const n = va + vb + vc; return at(vb / n, vc / n);
}

// ---- an animal's search ----
async function search() {
  const [{ allLooks }, { sculptOf }, BM, S, C] = await Promise.all(["code/js/creatures/species.js", "code/js/creatures/bodyspec.js", "code/js/creatures/bodymesh.js", "code/js/creatures/sculpt.js", "code/js/engine/wasmcore.js"].map(load));
  const f0 = globalThis.fetch; globalThis.fetch = async (u) => (String(u).endsWith(".wasm") ? new Response(fs.readFileSync(new URL(u))) : f0(u));
  if (await C.loadCore()) S.useFastField(C.fastField);
  const [mine, of] = (take("--shard") ?? "0/1").split("/").map(Number), out = take("--out"), found = {}, seen = new Set(); let n = 0;
  const shape = (body) => { const g = BM.shapeSteps(body, {}); let room = null, st = g.next(); while (!st.done) { room ??= BM.jobRoom(body); st = g.next(st.value.map((j) => BM.fieldJob(room, j))); } return st.value; };
  for (const d of allLooks()) {
    if (seen.has(d.name) || (args.length && !args.includes(d.name))) continue; seen.add(d.name);
    let body; try { body = sculptOf(d)?.sculpted; } catch { continue; }
    if (!body || n++ % of !== mine) continue;
    const on = (f) => { const b = structuredClone(body); b.mesh.cell *= f; const t = performance.now(), s = shape(b); return { s, ms: performance.now() - t }; };
    const old = on(1), ratio = old.s.stats.nets / body.mesh.tris[0]; if (ratio < MOST && !args.length) continue;
    // (the true surface: points of the field's own finest net, put on it)
    const { F } = BM.jobRoom(body).R, net = S.skinOf(S.surfaceNets(F.dist, F.box, body.mesh.cell)), step = Math.max(1, Math.floor(net.pos.length / 3 / POINTS)), pts = [];
    for (let v = 0; v < net.pos.length / 3; v += step) pts.push([...net.pos.subarray(3 * v, 3 * v + 3)]);
    const off = (L) => { const q = nearest(L.pos, L.tri, body.mesh.cell * 6), e = pts.map(q).sort((a, b) => a - b); return { mean: e.reduce((a, b) => a + b, 0) / e.length, p99: e[Math.floor(e.length * .99)], far: e[Math.floor(e.length * .999)] }; };
    const was = off(old.s.lods[0]), size = Math.hypot(...[0, 1, 2].map((k) => F.box.hi[k] - F.box.lo[k])); let best = null;
    for (const f of TRY) { if (f * f > ratio / 2) continue; const now = on(f), e = off(now.s.lods[0]); if (Object.keys(FINE).every((k) => e[k] <= Math.max(was[k], size * FINE[k]))) { best = { f, ms: now.ms, e }; break; } }
    const say = (e) => Object.values(e).map((v) => (100 * v / size).toFixed(2)).join("/");
    console.log(`${d.name.padEnd(24)} net ${ratio.toFixed(0).padStart(3)}x  ${old.ms.toFixed(0).padStart(5)} ms  off ${say(was)} %${was.far > size * BROKEN ? " BROKEN" : ""}  ${best ? `-> cell x${best.f}  ${best.ms.toFixed(0)} ms  off ${say(best.e)} %` : "as it is"}`);
    found[d.name] = { cell: body.mesh.cell, f: best?.f ?? 1 }; if (out) fs.writeFileSync(out, JSON.stringify(found, null, 1));
  }
}

// ---- what was found, into the assets ----
// (the search weighs a body's whole surface: a painted stripe is no shape to it, a cut nostril too small a share -- each needs MARK
//  cells to its half width; and none goes past COARSEST, for the lids and lips nobody has listed)
const MARK = 1.5, COARSEST = 1.65, half = (q) => (Array.isArray(q.r) ? [...q.r].sort((a, b) => a - b)[1] : q.r ?? Math.min(...[q.ra, q.rb].filter((v) => v > 0), ...(q.pts ?? []).map((p) => p[3]).filter((v) => v > 0)));
const finest = (shape) => Math.min(...(shape ?? []).filter((q) => q.op === "paint" || q.op === "sub").map(half).filter((v) => v > 0 && isFinite(v)));
// (an asset's grid serves its variants too: the least coarsening that any of its looks allows; the file's text else as it was)
function write(files) {
  const found = Object.assign({}, ...files.map((f) => JSON.parse(fs.readFileSync(f)))), dir = new URL("assets/creatures/", ROOT);
  for (const f of fs.readdirSync(dir, { recursive: true }).filter((f) => f.endsWith(".json"))) {
    const at = new URL(f, dir), text = fs.readFileSync(at, "utf8"), d = JSON.parse(text), mine = found[d.name];
    if (!mine || typeof d.sculpt !== "object") continue;
    const cap = finest(d.sculpt.shape) / (MARK * mine.cell);
    const by = Math.min(cap, COARSEST, ...[d.name, ...Object.keys(d.variants ?? {}), d.young?.name].map((n) => found[n]?.f ?? Infinity));
    if (by < 1.1) continue;
    const own = d.sculpt.mesh?.cell, cell = +((own ?? mine.cell) * by).toPrecision(3), mesh = /("mesh": *\{\s*)/;
    const next = own !== undefined ? text.replace(/("cell": *)[\d.e-]+/, `$1${cell}`) : d.sculpt.mesh ? text.replace(mesh, `$1"cell": ${cell}, `) : text.replace(/("sculpt": *\{\s*)/, `$1"mesh": {"cell": ${cell}}, `);
    const got = JSON.parse(next); d.sculpt.mesh = { ...d.sculpt.mesh, cell };
    if (JSON.stringify(sorted(got)) !== JSON.stringify(sorted(d))) throw new Error(`${f}: its cell is not where it was looked for`);
    fs.writeFileSync(at, next); console.log(`${d.name.padEnd(24)} cell x${by.toFixed(2)}`);
  }
}
const sorted = (v) => (Array.isArray(v) ? v.map(sorted) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sorted(v[k])])) : v);

const w = args.indexOf("--write");
await (w < 0 ? search() : write(args.slice(w + 1)));
