// THE FINISH CHECK (2026-12-01): every finish's rules against what they name -- a pattern "family/name" that is not in
// assets/patterns/<family>.json, a palette not in palettes.json, a `parts` name no part of the building answers to
// (code/js/arch/finish.js partNames: the name, less its number, a tail of a nested name, a component's, "kind:<kind>"). A finish is
// applied only in the browser, and a rule that matches nothing fails silently: its surface is the building's `stone`.
// Checked: assets/finishes/*.json (each against its `building`) and assets/world/shrines.json (each its village asset).
// A rule with `in` or `use` is held to the parts of a component another finish dresses: its names are not checked.
//
//     node test/finishcheck.mjs            # FAIL if a pattern or palette names nothing; dead part names counted per finish
//     node test/finishcheck.mjs --parts    # and every dead part name, one a line
// (part names are a count, not a failure: the ports' finishes share one long list over every kind of port building, and
// a list names what one port has and another has not)
import { load, ROOT, assetKeys, readAsset, isMain } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";

const json = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), "utf8"));
const has = (rel) => fs.existsSync(path.join(ROOT, rel));
const { archAssembly } = await load("code/js/arch/architecture.js"), { partNames } = await load("code/js/arch/finish.js");
const { patternOf, patternNames, PALETTES, registerPatterns } = await load("code/js/patterns/patterns.js");
if (!patternNames().length) {   // (the library as the game registers it: every family file, and the palettes any of them carries)
  registerPatterns(Object.fromEntries(assetKeys("patterns").map((k) => [k.slice(9), readAsset(k)])));
}
const pattern = (p) => patternOf(p), PAL = PALETTES;
const list = (v) => v === undefined ? [] : Array.isArray(v) ? v : [v];
const names = {};   // building -> every name its parts answer to
const asms = {};   // building -> its assembly (or the Error it threw): once, for the names and for --bare
const asmOf = (b) => asms[b] ??= (() => { try { return archAssembly(b, {}); } catch (e) { return e; } })();
const namesOf = (b) => names[b] ??= (() => { const A = asmOf(b); return A instanceof Error ? A : new Set(A.parts.flatMap(partNames)); })();
// THE MINE has two shapes (mine.js): the catalogue's shaft head on level ground (village/mine) and the game's ADIT, driven
// into a hillside -- its portal, its passage, its flights down -- one finish for both; its names are the two together
// (2026-12-01: 17 an ore "answering to nothing" were the adit's). The adit as mine.js lays it into a slope rising west.
const { minePlan, mineDoc } = await load("code/js/arch/mine.js"), aditNames = {};
const mineNames = (who) => {
  const ore = who.match(/mine-(\w+)/)?.[1] ?? "silver";
  return aditNames[ore] ??= (() => { try {   // (both with the finish's own ore: a salt mine has no timber sets, `when: TIMBERED`)
    const ground = (x) => Math.max(0, -.8 * x), plan = minePlan(ground, 0, 0, 0, "adit");
    return new Set([archAssembly("village/mine", { ore }), archAssembly(mineDoc(plan, { ore, ground }).doc, { ore })].flatMap((A) => A.parts.flatMap(partNames)));
  } catch (e) { return e; } })();
};

// (the check itself, over its flags -- exported: test/asmcheck.mjs runs it in its own process after its assemblies, which
//  archAssembly keeps, so the finishes' buildings are not assembled twice; its failure count back)
export async function runFinishCheck(argv) {
  let bad = 0, checked = 0;
  const no = (who, what) => { bad++; console.log(`${who}: ${what}`); }, dead = {};
  function check(who, finish, building) {
    checked++;
    const N = building === "village/mine" ? mineNames(who) : building ? namesOf(building) : null;
    if (N instanceof Error) { no(who, `its building ${building} does not assemble (${N.message.slice(0, 80)})`); return; }
    for (const r of finish.rules ?? []) {
      if (r.pattern && !pattern(r.pattern)) no(who, `no pattern "${r.pattern}"`);
      // (a tall light's picture lies on its side in its tile: a rule without the quarter turn hangs it sideways, 2026-12-26)
      if (r.pattern?.startsWith("glass/") && pattern(r.pattern)) { const [w, h] = pattern(r.pattern).size ?? [1, 1]; if (w > 1.5 * h && Math.abs(r.turn ?? 0) % 180 !== 90) no(who, `"${r.pattern}" hung sideways: a tall picture wants "turn": 90`); }
      if (typeof r.palette === "string" && !r.palette.startsWith("#") && !PAL[r.palette]) no(who, `no palette "${r.palette}"`);   // (or its own colours: "#..,#..")
      if (N && !r.in && !r.use) for (const n of list(r.parts)) if (!N.has(n)) (dead[who] ??= []).push(n);
    }
  }
  const FINISH_KEYS = assetKeys("finishes");
  for (const key of FINISH_KEYS) {
    const F = readAsset(key), b = F.building?.replace(/^architecture\//, "");
    check(key, F, b && has(`assets/architecture/${b}.json`) ? b : null);
  }
  for (const [k, sh] of Object.entries(json("assets/world/shrines.json").shrines)) check(`shrine ${k}`, sh.finish, `village/${sh.asset ?? k}`);
  for (const [who, ns] of Object.entries(dead).sort((a, b) => b[1].length - a[1].length))
    console.log(`  ${who}: ${ns.length} part names answer to nothing` + (argv.includes("--parts") ? `\n    ${ns.join("\n    ")}` : ""));
  // --bare [prefix...] [--strict]: what each finish leaves BARE -- the parts with pieces no rule took (drawn in the building's `stone`),
  // their piece counts, by the matching the game does (code/js/arch/finish.js finishPieces); the farm kin with no finish of their
  // own through the farmyard's (town.js yardFinish). A report: a part may be meant to be the plain stone.
  const BI = argv.indexOf("--bare");
  if (BI >= 0) {
    const { finishPieces } = await load("code/js/arch/finish.js"), { yardFinish, farmKin, workshopDress } = await load("code/js/town/town.js");
    const after = argv.slice(BI + 1), pres = after.slice(0, (after.findIndex((a) => a.startsWith("-")) + 1 || after.length + 1) - 1);   // (the prefixes up to the next flag: none, every finish)
    const jobs = FINISH_KEYS.map((k) => [k.slice(9), readAsset(k)])
      // (a workshop's as the town dresses it: town.js workshopDress adds the trade rooms' rules)
      .map(([n, F]) => [`finishes/${n}`, /^workshop(-|$)/.test(n) ? workshopDress(n === "workshop" ? null : { workshop: n.slice(9) }, { wood: "oak" }) : F, F.building?.replace(/^architecture\//, "")]).filter(([, , b]) => b && has(`assets/architecture/${b}.json`));
    for (const [k, K] of Object.entries(farmKin())) if (!K.finish) jobs.push([`farm kin ${k} (the yard's)`, yardFinish({ stone: "limestone", wood: "oak" }), `village/${K.asset}`]);
    let n = 0;
    for (const [who, F, b] of jobs) {
      if (pres.length && !pres.some((pre) => b.startsWith(pre) || who.includes(pre))) continue;
      const asm = asmOf(b);
      if (asm instanceof Error) continue;
      const bare = {};
      for (const g of finishPieces(asm, F).groups) if (!g.rule && !g.glass) for (const [pn, c] of g.parts) bare[pn] = (bare[pn] ?? 0) + c;
      if (Object.keys(bare).length) { n++; console.log(`  ${who}: ${Object.entries(bare).sort((a, b) => b[1] - a[1]).map(([pn, c]) => `${pn} ${c}`).join(", ")}`); }
    }
    console.log(`${n} finishes leave parts bare`);
    if (n && argv.includes("--strict")) bad += n;   // (--strict: a bare part fails -- test/checks.mjs `bare`, over the finishes kept clean)
  }
  console.log(`${checked} finishes`);
  console.log(bad ? `${bad} failures (a pattern or palette naming nothing; under --strict, a finish leaving parts bare)\nFAIL` : "PASS");
    return bad;
}

if (isMain(import.meta.url)) process.exit((await runFinishCheck(process.argv)) ? 1 : 0);

