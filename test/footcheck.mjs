// THE FOOT CHECK (2026-12-01): a site that keeps its own origin (`site.origin`) is laid out by the yard it says it
// has -- `footW` x `footD` about that origin (town.js plans the plots, the flats and the clashes by it) -- so what it
// builds must lie within it: a part reaching out past it stands in the next plot or the road, and towncheck, which
// knows only footprints, cannot see it (the bus stop's shelter 0.4 m past its yard, the lime kiln's ground 0.6, until
// this looked). Every part's copies by their plan box (code/js/arch/near.js planBox); markers build nothing; a copy wholly below
// the ground takes no plot (the mine's galleries); `site.out` names the parts that reach past it by design -- a jetty
// over the water, a wheel in the river (a name, or the head of one: "jetty" is "jetty piles" too); TOL of slack (an
// edge brushing the next plot). The village's sites and the dwellings: the town plans those by their yards (the
// landmarks and the harbours are laid out by the world, not by a plot).
//
//     node test/footcheck.mjs              # every village asset and dwelling with site.origin and a footprint
//     node test/footcheck.mjs village/silo # those whose path holds one of these
import { load, archNames, readAsset, argWords, isMain } from "./nodeenv.mjs";

const TOL = 0.12;
const { archAssembly } = await load("code/js/arch/architecture.js"), { planBox } = await load("code/js/arch/near.js");
const which = argWords();
const TOP = new WeakMap(), topOf = (g) => { if (!TOP.has(g)) { let t = -Infinity; for (let i = 1; i < g.position.length; i += 3) t = Math.max(t, g.position[i]); TOP.set(g, t); } return TOP.get(g); };
// (one site's assembly against its own yard: null -- no yard of its own to keep to --, "" within it, or the report
//  line -- exported: test/asmcheck.mjs runs it over the assemblies it makes once for every check)
export function pastYardOf(b, A) {
  const doc = readAsset(`architecture/${b}`);
  if (!doc?.site?.origin) return null;
  const out = doc.site.out ?? [], isOut = (name) => { const base = name.replace(/ \d+$/, ""); return out.some((o) => base === o || base.startsWith(o + " ")); };
  const W = A.params.footW, D = A.params.footD;
  if (typeof W !== "number" || typeof D !== "number") return null;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, who = null;
  for (const p of A.parts) for (const inst of p.instances) {
    const q = p.geometry?.position?.length && !isOut(p.name) && inst[2] + topOf(p.geometry) > 0.05 ? planBox(p.geometry, inst) : null;
    if (!q) continue;
    if (q[0] < -W / 2 - TOL || q[1] > W / 2 + TOL || q[2] < -D / 2 - TOL || q[3] > D / 2 + TOL) who ??= p.name;
    x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[1]); z0 = Math.min(z0, q[2]); z1 = Math.max(z1, q[3]);
  }
  return who ? `${b}: builds [${[x0, x1, z0, z1].map((v) => v.toFixed(2)).join(", ")}] past its ${W} x ${D} yard ("${who}" first)` : "";
}

if (isMain(import.meta.url)) {
  let bad = 0, n = 0;
  for (const b of archNames({ only: /^(village|dwellings)\//, which })) {
    let A; try { A = archAssembly(b, {}); } catch { continue; }
    const r = pastYardOf(b, A);
    if (r === null) continue;
    n++;
    if (r) { bad++; console.log(r); }
  }
  console.log(`${n} sites with their own yard`);
  console.log(bad ? `${bad} reach past it\nFAIL` : "PASS");
  process.exit(bad ? 1 : 0);
}
