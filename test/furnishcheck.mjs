// THE FURNISHING CHECK (2026-11-30): every dwelling's (and, 2026-12-01, every village building's) furniture against the dwelling's own time -- an item whose `era`
// does not overlap the house's (a Georgian tilt-top table in a Roman domus, a German strongbox in an Egyptian house)
// is listed; so, with --region, is every item made for a region of its own, beside the house's region, to read by eye
// (the regions are words, not places: "Europe" on a six-board chest is no judgement on a yurt's).
//
//     node test/furnishcheck.mjs            # era clashes: FAIL if any
//     node test/furnishcheck.mjs --region   # and the regional items, house by house
//     node test/furnishcheck.mjs --tables   # and the laid tables: a cup or a plate (a table item's `vessel` / `dish`
//                                            # marker) on top of another item the house set there -- FAIL if any
//     node test/furnishcheck.mjs --needs    # and each dwelling's missing basics (NEEDS: a bed, a light, somewhere to
//                                            # cook, storage, a seat -- by item and part names; a fire counts as light).
//                                            # Read by eye, never a failure: a modern house is furnished by the game
import { assetKeys, readAsset } from "./nodeenv.mjs";
import { span } from "./era.mjs";   // ("-500-1900", "1960-today", "any": [from, to])

// (the dwellings, and the village's own buildings -- the civic ones, the shrines, the farm kin: their items too)
const dwellings = assetKeys("architecture/dwellings"), houses = [...dwellings, ...assetKeys("architecture/village")];
// THE BASICS a dwelling is expected to have, each a list of words found in its items' names or its parts' names
const NEEDS = {
  bed: ["bed", "pallet", "futon", "charpai", "hammock", "couch", "divan", "kang", "mat", "fur"],
  light: ["lamp", "candle", "lantern", "torch", "andon", "hearth", "fire", "irori"],
  cook: ["cooking-pot", "cauldron", "hearth", "oven", "stove", "samovar", "kettle", "quern", "metate", "brazier", "irori"],
  store: ["chest", "jar", "amphora", "pithos", "basket", "barrel", "tansu", "cupboard", "cabinet", "sack", "crate", "box", "parfleche"],
  seat: ["stool", "chair", "bench", "settle", "klismos", "divan", "couch", "cushion", "seat", "charpai", "sini", "rug", "mat"],
};
let clashes = 0, crowded = 0;   // (items out of their time; laid places on another item: --tables)
for (const key of houses) {
  const f = key.split("/").pop(), d = readAsset(key), [h0, h1] = span(d.era), bad = new Set(), regional = new Set();
  for (const p of Object.values(d.parts ?? {})) {
    if (p.type !== "item") continue;
    if (typeof p.item !== "string" || !readAsset(p.item)) continue;   // (a word param, or not an asset: not this check's)
    const it = readAsset(p.item), [i0, i1] = span(it.era), name = p.item.split("/").pop();
    if (i1 < h0 || i0 > h1) bad.add(`${name} (${it.era})`);
    if (it.region && !/^(everywhere|any)/.test(it.region)) regional.add(`${name} [${it.region}]`);
  }
  clashes += bad.size;
  if (bad.size) console.log(`${f} (${d.era}): out of its time: ${[...bad].join(", ")}`);
  if (process.argv.includes("--needs") && key.includes("/dwellings/")) {
    const words = Object.entries(d.parts ?? {}).map(([k, p]) => k + " " + (typeof p.item === "string" ? p.item.split("/").pop() : "")).join(" ");
    const miss = Object.entries(NEEDS).filter(([, ws]) => !ws.some((w) => words.includes(w))).map(([k]) => k);
    if (miss.length) console.log(`  ${f}: no ${miss.join(", no ")}`);
  }
  if (process.argv.includes("--region") && regional.size) console.log(`  ${f} (${d.region}): ${[...regional].join(", ")}`);
}
// the laid tables (assembled: the markers come out of the table items where the house put them -- instances [yaw, x, y, z])
if (process.argv.includes("--tables")) {
  const { load } = await import("./nodeenv.mjs"), { archAssembly } = await load("code/js/arch/architecture.js");
  for (const key of dwellings) {
    const h = key.slice(13), d = readAsset(key);
    const a = archAssembly(h, {}), marks = (a.parts ?? a).filter((p) => p.role === "vessel" || p.role === "dish").flatMap((p) => p.instances.map((q) => [p.name, q]));
    const others = Object.entries(d.parts).filter(([, v]) => v.type === "item" && !/table/.test(v.item)).flatMap(([k, v]) => v.at.map((at) => [k, at]));
    for (const [n, [, x, y, z]] of marks) for (const [k, at] of others)
      if (Math.abs(at[1] - y) < .25 && Math.hypot(at[0] - x, at[2] - z) < .18) { crowded++; console.log(`${h}: ${n} on top of ${k} (a table holding something else: its \`meal: 0\`)`); }
  }
}
const fails = [clashes && `${clashes} items out of their house's time`, crowded && `${crowded} laid places on another item`].filter(Boolean);
console.log(fails.length ? `${fails.join("; ")}\nFAIL` : "PASS");
process.exit(clashes || crowded ? 1 : 0);
