// THE TOWN CHECK (2026-12-01): every period's town planned (town.js planTown, as index.html plans it, on a flat
// stand-in river), and its sites against each other and its ways -- two footprints overlapping, a street or a path
// running through a footprint (more than INSET inside it: a path ends at its door, a yard's track may brush its edge)
// show only in a game load otherwise -- and a building of the town's that the furniture fit leaves a set out of. Planned with and without the outer farms (`fits`: where the land has the room).
// Not clashes: the ring's pieces (walls, towers, gates) meet one another by design and the streets pass its gates; a
// way that ends inside a site is that site's own way in (a shrine's path across its court to the door).
//
//     node test/towncheck.mjs              # FAIL on any overlap
//     node test/towncheck.mjs greek roman  # those periods only ("none": the town of no period)
//     node test/towncheck.mjs --list       # and what each town holds: its inn, fountain, civic buildings, shrine and
//                                           # trades by name and finish, the homes counted, what found no ground
import { load, ROOT, argWords } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";

const INSET = 1.0, RING = /^(wall|tower|gate)\d/;
const { BUILDINGS } = await load("code/js/arch/architecture.js"), { planTown } = await load("code/js/town/town.js"), { ASSETS } = await load("code/js/base/catalogue.js");
const P = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/world/periods.json"), "utf8")).periods;
const BASE = new Set(Object.keys(BUILDINGS));
// (and what a town's buildings, each built with the town's params, lose to the furniture fit -- code/js/arch/room.js watchFit:
//  archBuilding keeps no word of it, and test/fitcheck.mjs builds each asset only with its own defaults)
const { watchFit } = await load("code/js/arch/room.js");
let building = "";
const lost = new Set();
watchFit((name, f) => { const k = `${building}: "${name}" left out its "${f.set}" -- ${f.left.kind} ${f.left.by}`; if (!lost.has(k)) { lost.add(k); no(building, k.slice(building.length + 2)); } });
const which = argWords();
const periods = which.length ? which : ["none", ...Object.keys(P)], LIST = process.argv.includes("--list");
let bad = 0;
const no = (who, what) => { bad++; console.log(`${who}: ${what}`); };
for (const k of periods) for (const fits of [() => true, null]) {
  for (const b of Object.keys(BUILDINGS)) if (!BASE.has(b)) delete BUILDINGS[b];
  BUILDINGS.bridge = { halfL: 20, ramp: 6, footprint: [10, 40] };
  const who = `${k}${fits ? "" : " (no outer farms)"}`;
  let T;
  building = who;
  try { T = planTown({ seed: 7, BUILDINGS, riverZ: () => 40, riverHW: () => 6, quayZ: () => 32, BASIN: { x: 30, z: 40 }, bridgeX: 0, groundR: 400, period: k === "none" ? null : P[k]?.town, fits }); }
  catch (e) { no(who, `planTown throws: ${e.message}`); continue; }
  if (!P[k]?.town?.outskirts?.length) for (const c of T.left?.civic ?? []) no(who,   // (with outskirts it stands there: index.html)
    `civic "${c}" found no plot with the room (town.js: deeper than a house, or wider than its gap)`);
  if (LIST && fits) {   // (the town with its outer farms, as a game load on open land plans it)
    const named = (s) => { const d = BUILDINGS[s.key]; return `${d?.name ?? s.key}${d?.finish?.name && d.finish.name !== d.name ? ` [${d.finish.name}]` : ""}`; };
    const by = (f) => T.sites.filter(f).map(named).join(", ") || "-";
    console.log(`${k}\n  inn       ${by((s) => s.role === "inn")}\n  fountain  ${by((s) => /^fountain/.test(s.key))}\n  civic     ${by((s) => s.role === "civic")}` +
      `\n  shrine    ${by((s) => /^shrine/.test(s.key))}\n  trades    ${by((s) => s.trade)}\n  homes     ${T.sites.filter((s) => s.home && !s.trade && s.role !== "inn").length}` +
      `   left ${JSON.stringify(T.left ?? {})}`);
    // (the square's own -- town `square`: market parts past its default build --, the waymark, and the farms' plots by name)
    const mDefault = new Set(ASSETS.get("architecture/village/market")?.build ?? []);
    const extra = (BUILDINGS.market?.arch?.params?.build ?? []).filter((b) => !mDefault.has(b));
    const plots = {}; for (const s of T.sites.filter((s) => s.plot)) { const n = named(s); plots[n] = (plots[n] ?? 0) + 1; }
    console.log(`  square    ${extra.join(", ") || "-"}\n  waymark   ${by((s) => /^waymark/.test(s.key))}` +
      `\n  farms     ${Object.entries(plots).map(([n, c]) => (c > 1 ? `${n} x${c}` : n)).join(", ") || "-"}`);
  }
  const box = (s) => { const f = BUILDINGS[s.key]?.footprint; return f ? [s.x - f[0] / 2, s.z - f[1] / 2, s.x + f[0] / 2, s.z + f[1] / 2] : null; };
  const S = T.sites.filter((s) => s.key !== "bridge" && box(s)).map((s) => ({ s, b: box(s) }));
  for (let i = 0; i < S.length; i++) for (let j = i + 1; j < S.length; j++) {
    const a = S[i].b, c = S[j].b, ox = Math.min(a[2], c[2]) - Math.max(a[0], c[0]), oz = Math.min(a[3], c[3]) - Math.max(a[1], c[1]);
    if (ox > .05 && oz > .05 && !(RING.test(S[i].s.key) && RING.test(S[j].s.key))) no(who, `${S[i].s.key} and ${S[j].s.key} overlap ${ox.toFixed(1)} x ${oz.toFixed(1)} m`);
  }
  for (const r of T.routes ?? []) for (let i = 0; i + 1 < r.pts.length; i++) {
    const [a, b] = [r.pts[i], r.pts[i + 1]], n = Math.max(2, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .5));
    const inside = (p, q) => p[0] > q[0] && p[0] < q[2] && p[1] > q[1] && p[1] < q[3];
    for (const { s, b: q } of S) {
      if (/^gate\d/.test(s.key) || inside(r.pts[0], q) || inside(r.pts[r.pts.length - 1], q)) continue;
      let hit = false;
      for (let t = 0; t <= n && !hit; t++) { const x = a[0] + (b[0] - a[0]) * t / n, z = a[1] + (b[1] - a[1]) * t / n;
        hit = x > q[0] + INSET && x < q[2] - INSET && z > q[1] + INSET && z < q[3] - INSET; }
      if (hit) no(who, `a way (${r.w} m, [${a.map((v) => v.toFixed(0))}]-[${b.map((v) => v.toFixed(0))}]) runs through ${s.key}`);
    }
  }
}
console.log(`${periods.length} towns`);
console.log(bad ? `${bad} clashes\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
