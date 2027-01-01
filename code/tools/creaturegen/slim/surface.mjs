// surface.mjs -- buried markings brought up onto the skin (2026-12-27). A nose pad, a throat's streaks, a crest's tufts laid
// as blended shapes a millimetre under the surface never showed; each becomes a PAINT (op "paint": no shape at all)
// centred where the skin is, no smaller than the mesh can draw.
//
//   node code/tools/creaturegen/slim/surface.mjs [--write] species id-pattern [species id-pattern ...]     (a pattern: a whole-id regular expression)
//
// The skin point: the nearest to the shape -- for a nose, where the line from between the eyes through it comes out.
import { readFileSync, writeFileSync } from "node:fs";
import { basename } from "node:path";
import { load } from "../../../../test/nodeenv.mjs";
import { editShapes } from "./shapes.mjs";
const [SP, { sculptOf }, { jobRoom }, { onSurface }] = await Promise.all(["code/js/creatures/species.js", "code/js/creatures/bodyspec.js", "code/js/creatures/bodymesh.js", "code/js/creatures/sculpt.js"].map(load));

const ROOT = new URL("../../../../assets/", import.meta.url), LEAST = 1.1;   // (cells: a marking's least half-width)
const args = process.argv.slice(2), write = args.includes("--write"), rest = args.filter((a) => a !== "--write");
const paths = JSON.parse(readFileSync(new URL("index.json", ROOT))).categories.flatMap((c) => c.paths).filter((p) => p.startsWith("creatures/") && !p.includes("/frames/"));
const r4 = (v) => Math.round(v * 1e4) / 1e4;

function comesOut(dist, from, to, cell) {
  const d = to.map((v, k) => v - from[k]), l = Math.hypot(...d);
  for (let t = l; t < 3 * l; t += cell / 4) { const p = from.map((v, k) => v + d[k] / l * t); if (dist(...p) > 0) return p; }
  return null;
}
for (let i = 0; i < rest.length; i += 2) {
  const path = paths.find((p) => basename(p) === rest[i]), like = new RegExp(`^(${rest[i + 1]})$`), file = new URL(path + ".json", ROOT), done = [];
  const text = readFileSync(file, "utf8"), body = structuredClone(sculptOf(SP.A(JSON.parse(text).name)).sculpted), { R } = jobRoom(body), { cell } = body.mesh, dist = R.F.dist;
  const eyes = body.eyes ?? [], between = eyes.length ? [0, 1, 2].map((k) => (k === 2 ? 0 : eyes.reduce((s, e) => s + e.at[k], 0) / eyes.length)) : null;
  const out = editShapes(text, (s) => {
    if (!like.test(s.id ?? "") || s.op || s.type !== "ell" || ![...s.c, ...[s.r].flat()].every((v) => typeof v === "number")) return s;
    const c = s.c.map((v) => v ?? 0), at = (/^nose/.test(s.id) && between && comesOut(dist, between, c, cell)) || onSurface(dist, c, 8);
    if (Math.abs(c[2]) < 1e-6) at[2] = 0;
    const r = [s.r].flat().map((v) => r4(Math.max(v, LEAST * cell))), { k, ...as } = s;
    done.push(s.id);
    return { ...as, op: "paint", c: at.map(r4), r, kc: r4(Math.min(s.kc ?? k ?? cell, .5 * Math.min(...r))) };
  });
  console.log(`${rest[i]}: ${done.join(" ")}`);
  if (write && done.length) writeFileSync(file, out);
}
