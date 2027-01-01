// A species' looks asked whether its shapes show (idle.mjs).
import { readFileSync } from "node:fs";
import { basename } from "node:path";
import { load } from "../../../../test/nodeenv.mjs";
const [SP, { sculptOf }, { jobRoom }, { field, surfaceNets, onSurface }] = await Promise.all(["code/js/creatures/species.js", "code/js/creatures/bodyspec.js", "code/js/creatures/bodymesh.js", "code/js/creatures/sculpt.js"].map(load));
const POINTS = 5000;

// a look's body ready to be asked: its skin as the mesher would sample it (a point a cell), each point brought onto the
// surface and read when it is first wanted
function subject(def) {
  const body = structuredClone(sculptOf(def)?.sculpted ?? null);
  if (!body) return null;
  const { R } = jobRoom(body), P = R.prims, F = field(P, R.A, { sharp: 6 }), cell = body.mesh.cell, net = surfaceNets(F.dist, F.box, cell).pos;
  const read = new Array(net.length / 3), tmp = new Float64Array(R.A);
  const point = (v) => { if (!read[v]) { const p = onSurface(F.dist, [net[3 * v], net[3 * v + 1], net[3 * v + 2]]); tmp.fill(0); F.at(...p, tmp); read[v] = { p, at: tmp.slice() }; } return read[v]; };
  return { P, bound: F.prims, net, point, cell, A: R.A, reach: 3 * Math.max(...P.map((p) => p.k ?? 0)) + 2 * cell };
}
// is the body the same without the shapes named in `ids`? `limit`: { move, paint, skin }: [the most at a point, the mean]
// in cells, linear colour, weight
function same({ P, bound, net, point, cell, A, reach }, ids, limit) {
  const hit = P.map((p) => p.op !== "paint" && ids.has(p.id));
  if (!hit.includes(true)) return true;
  if (hit[P.findIndex((p) => p.op !== "paint")]) return false;   // (the first: the others are blended into it)
  const F = field(P.filter((_, i) => !hit[i]), A, { sharp: 6 }), gone = bound.filter((_, i) => hit[i]), tmp = new Float64Array(A), near = [];
  for (let v = 0; v < net.length; v += 3) if (gone.some((q) => Math.hypot(net[v] - q.bc[0], net[v + 1] - q.bc[1], net[v + 2] - q.bc[2]) - q.br < reach)) near.push(v / 3);
  const step = Math.max(1, near.length / POINTS), sum = { move: 0, paint: 0, skin: 0 };
  const count = (what, v) => { sum[what] += v * step; return v <= limit[what][0]; };
  for (let i = 0; i < near.length; i += step) {
    const { p, at } = point(near[Math.floor(i)]);
    tmp.fill(0);
    const move = Math.abs(F.at(...p, tmp)) / cell;
    if (move > .1) { tmp.fill(0); F.at(...onSurface(F.dist, p), tmp); }   // (its paint is read on the skin as it lies now)
    const most = (a, b) => { let m = 0; for (let k = a; k < b; k++) m = Math.max(m, Math.abs(tmp[k] - at[k])); return m; };
    if (![count("move", move), count("paint", most(0, 6)), count("skin", most(6, A))].every(Boolean)) return false;
  }
  return Object.keys(sum).every((k) => sum[k] / (net.length / 3) < limit[k][1]);
}
function* looksOf(d) {
  yield () => SP.A(d.name);
  for (const v of Object.keys(d.variants ?? {})) yield () => SP.variantDef(d.name, v);
  if (d.young) yield () => SP.makeYoung(d.name);
  for (let i = 0; i < (d.coats ?? []).length; i++) yield () => SP.coatDef(d.name, i);
}
// the species' files: { path, name, file } of each asked for (their stems; none: all), this shard's (SHARD=i/n)
export function speciesFiles(only) {
  const root = new URL("../../../../assets/", import.meta.url), [shard, shards] = (process.env.SHARD ?? "0/1").split("/").map(Number);
  return JSON.parse(readFileSync(new URL("index.json", root))).categories.flatMap((c) => c.paths)
    .filter((p) => p.startsWith("creatures/") && !p.includes("/frames/") && (!only.length || only.includes(basename(p))))
    .filter((_, n) => n % shards === shard).map((path) => ({ name: basename(path), file: new URL(path + ".json", root) }));
}
// the ids (of `ids`) that show in none of the species' looks, each alone and all together
export function unseen(d, ids, limit) {
  const asked = new Set();   // (seen in the field: a fin, a horn, a feather is a mesh of its own, not blended)
  for (const look of looksOf(d)) {
    if (!ids.size) break;
    const S = subject(look());
    if (!S) continue;
    for (const p of S.P) asked.add(p.id);
    const ok = (set) => same(S, set, limit);
    ids = new Set([...ids].filter((id) => ok(new Set([id]))));
    if (!ok(ids)) { const kept = new Set(); for (const id of ids) { kept.add(id); if (!ok(kept)) kept.delete(id); } ids = kept; }   // (two that cover the same place: taken one by one then)
  }
  return new Set([...ids].filter((id) => asked.has(id)));
}
// (an id a variant's sculpt speaks of stays as it is: its words are laid over that shape)
export const spokenOf = (d) => new Set(Object.values(d.variants ?? {}).flatMap((v) => (v.sculpt?.shape ?? []).map((s) => s.id)));
