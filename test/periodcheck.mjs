// THE PERIOD CHECK (2026-11-30): every name assets/world/periods.json uses, against what it names -- a period is data,
// and a word that names nothing fails silently in the game (a musician's instrument missing from instruments.js plays
// nothing, a farm swap to a building town.js never makes leaves a hole, a stall's ware no part of the stall answers
// stands empty). Checked: landmarks (architecture.js LANDMARKS), dress styles (clothes/wardrobe.json), houses and the
// inn (architecture/dwellings), the boat and the orchard's and the wild trees (code/js/plants/species.js TREES), flowers
// (code/js/plants/flowers.js), music (instruments.js and the held item, tools.js TOOL_ITEMS), farm swaps (a village asset of
// that name) and market wares (a `wares` the market stall draws), the furnishing word (architecture/furnishing.json),
// the shrine (world/shrines.json: its asset), the church's top and the mill, the square's centrepiece (none with a cross); and the period's `era` against the
// houses', civic buildings', shrine's, farm kin's and boat's own (test/era.mjs).
//
//     node test/periodcheck.mjs      # FAIL if any name names nothing
import { load, ROOT } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";
import { span, overlaps } from "./era.mjs";

const json = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), "utf8"));
const has = (rel) => fs.existsSync(path.join(ROOT, rel));
const { periods } = process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2], "utf8")) : json("assets/world/periods.json");   // (or a file given: a draft)
const { LANDMARKS } = await load("code/js/arch/architecture.js"), { TREES } = await load("code/js/plants/species.js");
const { FLOWER_KINDS } = await load("code/js/plants/flowers.js"), { INSTRUMENTS } = await load("code/js/sound/instruments.js"), { TOOL_ITEMS } = await load("code/js/items/tools.js");
const styles = json("assets/clothes/wardrobe.json").styles ?? {};
const stall = json("assets/items/furniture/market-stall.json"), WARES = new Set(stall.parts.map((p) => p.when?.wares).filter(Boolean));
const WORKSHOP = json("assets/architecture/village/workshop.json");
const market = json("assets/architecture/village/market.json"), SOLD = new Set(Object.keys(market.params).filter((k) => k.startsWith("sell_")).map((k) => k.slice(5)));
const SHRINES = json("assets/world/shrines.json").shrines;
const furnishing = has("assets/architecture/furnishing.json") ? json("assets/architecture/furnishing.json").swaps ?? {} : {};
// the farms' plots and the kin a period may swap in for one (assets/world/farms.json: layout, kin -- each built here)
const { farmLayout, farmPlots, farmKin, buildFarmKin, CHURCH_TOPS, townStyle, OWN_KEYS, ownAsset, workshopFinish, yardFinish } = await load("code/js/town/town.js"), FARM_PLOTS = [...new Set(farmLayout().flatMap((F) => F.plots.flat()))];

let bad = 0;
// (a kin with no finish of its own is dressed by the farmyard's: every surface it has that is not walked -- the yard's
//  floor rule takes those -- must be one of that finish's named parts, or it is drawn in the default stone)
{ const Y = yardFinish({ stone: "limestone", wood: "oak" }), named = new Set(Y.rules.flatMap((r) => (r.parts ? [r.parts].flat() : [])));
  for (const [kk, K] of Object.entries(farmKin())) {
    if (K.finish) continue;
    const doc = json(`assets/architecture/village/${K.asset}.json`);
    const loose = Object.entries(doc.parts ?? {}).filter(([n, q]) => !["item", "marker", "component"].includes(q.type) && !q.walked && !named.has(n)).map(([n]) => n);
    if (loose.length) { bad++; console.log(`farm kin ${kk}: ${loose.join(", ")} -- no farmyard finish rule (give it a finish, or name them in town.js YARD_WOOD)`); }
  } }
const no = (per, what) => { bad++; console.log(`${per}: ${what}`); };
for (const [k, P] of Object.entries(periods)) {
  for (const m of P.landmarks ?? []) if (!LANDMARKS.includes(m)) no(k, `landmark "${m}" is not in architecture.js LANDMARKS`);
  for (const s of Object.keys(P.dress ?? {})) if (s && !styles[s]) no(k, `dress style "${s}" is not in clothes/wardrobe.json`);
  if (P.boat && !has(`assets/${P.boat}.json`)) no(k, `boat ${P.boat} is not an item`);
  for (const t of P.trees ?? []) if (!TREES[t]) no(k, `tree "${t}" is not in plants/species.js TREES`);
  for (const f of P.flowers ?? []) if (!FLOWER_KINDS.includes(f)) no(k, `flower "${f}" is not in plants/flowers.js`);
  for (const [who, list] of Object.entries(P.music ?? {})) for (const i of list) {
    if (!INSTRUMENTS.includes(i)) no(k, `music.${who}: "${i}" is not in instruments.js`);
    // (the inn's are heard through its walls, held by nobody: no held item wanted)
    else if (who !== "inn" && (!TOOL_ITEMS[i] || !has(`assets/${TOOL_ITEMS[i]}.json`))) no(k, `music.${who}: "${i}" has no held item (tools.js TOOL_ITEMS)`);
  }
  const T = P.town ?? {}, houses = [T.houses ?? {}].flat().flatMap((h) => Object.keys(h));   // (`houses` a list: several peoples', town.js peopleOf)
  // (a building out of the period's time: its asset's `era` against the period's -- a Georgian house in a Roman town)
  if (!P.era || span(P.era)[0] === -1e9) no(k, `era "${P.era ?? ""}": the period has no years`);
  const ofTime = (rel, what) => { if (!has(rel)) return; const e = json(rel).era; if (P.era && e && !overlaps(e, P.era)) no(k, `${what} (${e}) is out of the period's time (${P.era})`); };
  // (the period's own buildings, town.js OWN_KEYS -- an inn, a fountain: "village/<name>", of its time, with a finish;
  //  an inn may instead name a dwelling, as the houses do)
  const own = OWN_KEYS.flatMap((key) => [T[key] ?? []].flat().map((v) => [key, ownAsset({ [key]: v }, key)])).filter(([, n]) => n);   // (a list: one of them a town)
  for (const [key, n] of own) {   // (a fountain of the builder's -- "fountains/<name>" -- carries its finish in its recipe)
    const made = n.includes("/"), rel = `assets/architecture/${made ? n : `village/${n}`}.json`;
    if (!has(rel) || (!made && !has(`assets/finishes/${n}.json`))) no(k, `its ${key} ${n}: no asset and finish of that name`); else ofTime(rel, `${key} "${n}"`);
  }
  // (a bank building stands at the water -- town.js: its own z -3.5 the bank line -- so it says the river's level,
  //  params `water`, as the fisherman's hut does; anything else would stand its steps or its jetty in the air)
  // (its `waymark`: a village asset at the farm track's corner -- its own item's look, no finish -- of its time)
  { const w = ownAsset(T, "waymark"); if (T.waymark && !w) no(k, `waymark "${T.waymark}" is not "village/<name>"`);
    else if (w && !has(`assets/architecture/village/${w}.json`)) no(k, `waymark village/${w} is not there`); else if (w) ofTime(`assets/architecture/village/${w}.json`, `waymark village/${w}`); }
  // (its watch, town `guard`: a wardrobe outfit and an items/kits kit whose every weapon and shield is an item)
  if (T.guard) {
    const G = T.guard, W = json("assets/clothes/wardrobe.json");
    if (G.outfit && !W.outfits?.[G.outfit]) no(k, `guard outfit "${G.outfit}" is not in the wardrobe's outfits`);
    for (const g of W.outfits?.[G.outfit]?.wear ?? []) if (!W.garments?.[g.garment]) no(k, `guard outfit "${G.outfit}": garment "${g.garment}" is not in the wardrobe's garments`);
    if (G.kit && !has(`assets/${G.kit}.json`)) no(k, `guard kit ${G.kit} is not there`);
    else if (G.kit) for (const L of json(`assets/${G.kit}.json`).loadouts ?? []) for (const it of [L.main, L.off].flatMap((v) => v?.pick ?? (v ? [v] : [])))
      if (!has(`assets/${it}.json`)) no(k, `guard kit ${G.kit}: loadout "${L.id}" carries ${it}, no such item`);
  }
  // (`square`: market parts of its own, each a village/market part that the default build leaves out)
  { const M = json("assets/architecture/village/market.json");
    for (const q of T.square ?? []) if (!M.parts?.[q]) no(k, `square "${q}" is not a village/market part`); else if (M.build?.includes(q)) no(k, `square "${q}" is built in every market already`);
    // (a CENTREPIECE -- a square part standing where the cross stands, within 2 m of the square's middle: the herm, the
    //  stela, the honorific statue -- takes the cross's place, which town.js clears only in a town with `church: false`;
    //  and one centrepiece a square)
    const mid = (q) => (M.parts?.[q]?.at ?? []).some((a) => Math.hypot(+a[0], +a[2]) < 2);
    const centre = (T.square ?? []).filter(mid);
    if (centre.length && T.church !== false) no(k, `square "${centre[0]}" stands where the market cross does: only a town with church false has no cross`);
    if (centre.length > 1) no(k, `square: ${centre.join(", ")} all stand in the square's middle -- one centrepiece`); }
  const bankN = ownAsset(T, "bank");
  if (bankN && has(`assets/architecture/village/${bankN}.json`) && typeof json(`assets/architecture/village/${bankN}.json`).params?.water !== "number") no(k, `its bank village/${bankN} has no params "water" (the river's level under it)`);
  const dwellingInn = T.inn && !ownAsset(T, "inn") ? [T.inn] : [];
  for (const h of [...houses, ...(T.camp ?? []), ...dwellingInn]) ofTime(`assets/architecture/dwellings/${h}.json`, `house "${h}"`);
  if (P.boat) ofTime(`assets/${P.boat}.json`, `boat ${P.boat}`);
  for (const c of T.civic ?? []) ofTime(`assets/architecture/village/${c}.json`, `civic "${c}"`);
  if (T.shrine && SHRINES[T.shrine]) ofTime(`assets/architecture/village/${SHRINES[T.shrine].asset ?? T.shrine}.json`, `shrine "${T.shrine}"`);
  // every farm kin the town's farms hold -- swapped in by `farm` or placed by the layout itself, less its `without` (town.js
  // farmPlots, as planTown lays them out): of the period's time (a lime kiln in the modern town, its era ending 1950, is a
  // `without` forgotten -- 2026-12-01)
  for (const p of new Set(farmPlots(T).flatMap((F) => F.plots.flat()))) if (farmKin()[p]?.asset) ofTime(`assets/architecture/village/${farmKin()[p].asset}.json`, `farm plot "${p}"`);
  for (const h of [...houses, ...(T.camp ?? []), ...dwellingInn]) if (!has(`assets/architecture/dwellings/${h}.json`)) no(k, `house "${h}" is not a dwelling`);
  for (const t of T.orchard?.trees ?? []) { const s = Array.isArray(t) ? t[0] : t; if (!TREES[s]) no(k, `orchard tree "${s}" is not in TREES`); }
  for (const w of T.without ?? []) if (!FARM_PLOTS.includes(w)) no(k, `without "${w}" is no farm plot`);
  for (const [from, to] of Object.entries(T.farm ?? {})) {
    if (!FARM_PLOTS.includes(from)) no(k, `farm swap from "${from}": no farm plot`);
    if (FARM_PLOTS.includes(to)) continue;   // (one plot for another: Egypt's barley for rye)
    if (!farmKin()[to]) no(k, `farm swap to "${to}": not in world/farms.json kin`);
    else try { if (!buildFarmKin(to, townStyle(7), {}).footprint) throw new Error("no footprint"); }   // (built, as the town builds it)
    catch (e) { no(k, `farm swap to "${to}": its building fails: ${e.message.slice(0, 100)}`); }
  }
  for (const [from, to] of Object.entries(T.market ?? {})) {
    if (!SOLD.has(from)) no(k, `market swap from "${from}": no stall sells it (village/market sell_<ware>)`);
    if (!WARES.has(to)) no(k, `market swap to "${to}": the stall draws no such wares`);
  }
  if (T.shrine) {   // (assets/world/shrines.json: its entry, and the asset it builds -- its own name, or the `asset` it names)
    const sh = SHRINES[T.shrine];
    if (!sh) no(k, `shrine "${T.shrine}": not in world/shrines.json`);
    else if (!has(`assets/architecture/village/${sh.asset ?? T.shrine}.json`)) no(k, `shrine "${T.shrine}": no village asset ${sh.asset ?? T.shrine}`);
  }
  if (T.churchTop && !CHURCH_TOPS[T.churchTop]) no(k, `churchTop "${T.churchTop}": not in town.js CHURCH_TOPS`);
  if (T.mill && !["watermill", "noria"].includes(T.mill)) no(k, `mill "${T.mill}": index.html builds only the watermill and the noria`);
  for (const c of T.outskirts ?? []) if (!(has(`assets/architecture/village/${c}.json`) && has(`assets/finishes/${c}.json`))) no(k, `outskirts "${c}": no village asset and finish of that name`);
  for (const c of T.civic ?? []) if (!(has(`assets/architecture/village/${c}.json`) && has(`assets/finishes/${c}.json`))) no(k, `civic "${c}": no village asset and finish of that name`);
  // (a town of dwellings' workshops: each trade a room the workshop can take -- village/workshop `trade <t>`)
  for (const t of Array.isArray(T.trades) ? T.trades : []) if (!WORKSHOP.parts[`trade ${t}`]) no(k, `trade "${t}": village/workshop has no part "trade ${t}"`);
  if (T.trades !== undefined && T.trades !== false && !Array.isArray(T.trades)) no(k, `trades: a list of trades, or false`);
  const CEM = json("assets/architecture/village/cemetery.json").parts;
  for (const g of T.cemetery ?? []) if (!CEM[`graves ${g} a`]) no(k, `cemetery: village/cemetery has no graves "${g}"`);
  if ((T.cemetery?.length ?? 0) > 2) no(k, `cemetery: two grave styles at most (the rows' two halves)`);
  if (T.workshop && !has(`assets/${workshopFinish(T)}.json`)) no(k, `workshop look "${T.workshop}": no ${workshopFinish(T)}`);
  if (T.furnish && !furnishing[T.furnish]) no(k, `furnish "${T.furnish}" is not in furnishing.json swaps`);
}
// (the shrines' finishes -- their patterns, palettes and part names -- are test/finishcheck.mjs's)
console.log(`${Object.keys(periods).length} periods`);
console.log(bad ? `${bad} names name nothing\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
