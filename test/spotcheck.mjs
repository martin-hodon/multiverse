// THE SPOT CHECK (2026-12-01): every standing spot of a village asset or a dwelling -- a `marker` of role "spot" whose
// pose is "stand", where a worker, a bather, a ferryman is put -- standing ON a floor of its building (archBuilding's
// floorY: every top there is under that point), not hanging in the air over one nor sunk into one. Only its own parts'
// spots whose `at` is numbers (a spot written as an expression, or a component's, is the component's business).
// A spot at the ground (0 to 8 cm: floorY does not give the ground under a roof, nor paving 6 cm thin) is fine, as is
// one in the water's plane (params.water, +-0.35: wading, or on the deck of a boat moored there -- an item, no floor).
//
//     node test/spotcheck.mjs                    # village/ and dwellings/
//     node test/spotcheck.mjs village/ferry      # assets whose path holds that
//     node test/spotcheck.mjs --tol 0.05         # how far off a floor counts (default 0.04 m)
import { load, isMain } from "./nodeenv.mjs";

const { archBuilding } = await load("code/js/arch/architecture.js"), { ASSETS } = await load("code/js/base/catalogue.js");
const args = process.argv.slice(2), ti = args.indexOf("--tol");
const TOL = ti >= 0 ? +args[ti + 1] : 0.04, which = args.filter((a, i) => !a.startsWith("--") && !(ti >= 0 && i === ti + 1));
const prefixes = which.length ? which : ["architecture/village/", "architecture/dwellings/"];
const keys = [...ASSETS.keys()].filter((k) => k.startsWith("architecture/") && prefixes.some((p) => k.includes(p.replace(/^architecture\//, ""))));
// (one building's standing spots off its floors, as report lines -- `d` its archBuilding, `doc` its definition.
//  Exported: test/asmcheck.mjs builds each by NAME after assembling it, so archBuilding finds the assembly in
//  archAssembly's cache instead of assembling the document again)
export function spotsOffOf(k, doc, d) {
  const lines = [];
  let spots = 0;
  const [ox, oz] = d.arch?.offset ?? [0, 0], water = typeof doc.params?.water === "number" ? doc.params.water : null;
  const build = new Set(doc.build ?? Object.keys(doc.parts));
  for (const [name, p] of Object.entries(doc.parts)) {
    if (p.type !== "marker" || p.role !== "spot" || (p.data?.pose ?? "stand") !== "stand" || !build.has(name)) continue;
    for (const at of p.at ?? []) {
      if (!at.slice(0, 3).every((v) => typeof v === "number")) continue;
      spots++;
      const [x, y, z] = at, f = d.floorY(x + ox, z + oz);
      const floors = (Array.isArray(f) ? f : [f]).filter((h) => typeof h === "number" && isFinite(h));
      if (floors.some((h) => Math.abs(h - y) <= TOL)) continue;
      // (the ground is no floorY floor: under a roof floorY gives the roof's tops only -- a hamam's bathers at 0 see
      //  [4.3, 4] -- and paving 6 cm thin reads as 0 too; a spot on the ground is fine, as one in a boat on the water)
      if (y >= -TOL && y <= 0.08 || (water !== null && Math.abs(y - water) <= 0.35)) continue;
      const below = floors.filter((h) => h < y).sort((a, b) => b - a)[0], above = floors.filter((h) => h > y).sort((a, b) => a - b)[0];
      const how = below === undefined && above === undefined ? "over no floor" : below !== undefined && (above === undefined || y - below < above - y) ? `${(y - below).toFixed(2)} m over the floor at ${below.toFixed(2)}` : `${(above - y).toFixed(2)} m under the top at ${above.toFixed(2)}`;
      lines.push(`${k.replace("architecture/", "")}: spot "${name}" at ${x}, ${y}, ${z} -- ${how}`);
    }
  }
  return { spots, lines };
}

if (isMain(import.meta.url)) {
  let bad = 0, spots = 0, n = 0;
  for (const k of keys) {
    const doc = ASSETS.get(k);
    if (!doc?.parts || Array.isArray(doc.parts)) continue;
    let d;
    try { d = archBuilding(k.replace(/^architecture\//, ""), { name: k, finish: null }); } catch (e) { console.log(`${k}: not built -- ${e.message.slice(0, 120)}`); bad++; continue; }
    if (!d?.floorY) continue;
    n++;
    const r = spotsOffOf(k, doc, d); spots += r.spots;
    for (const l of r.lines) { bad++; console.log(l); }
  }
  console.log(`${n} buildings, ${spots} standing spots`);
  console.log(bad ? `${bad} spots off their floors\nFAIL` : "PASS");
  process.exit(bad ? 1 : 0);
}
