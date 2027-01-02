// THE KEYS CHECK (2026-12-29): a part of a building says something nothing reads -- a word misspelt, or set where its type does
// not look: Belem's terrace had its `well` beside its plan, not in it, and lay over the open cloister like a lid; Angkor's
// ruined towers said `crown: false` and wore crowns. Every building is assembled, its definitions watched as they are read;
// a key nothing asked for, in a part that was built, is named. (A definition copied whole hides what is done with the copy.)
// A `plant` marker that asks for what does not grow (assets/plants/trees, a bush's fruits) is named too.
//     node test/keycheck.mjs [words]         SHARD=i/n     # the buildings whose path holds a word (all); exit 1 if any
import fs from "node:fs";
import { load, archNames, readAsset, argWords } from "./nodeenv.mjs";
import { unfold } from "../code/js/arch/folded.js";
const { assemble, loadUses } = await load("code/js/arch/assemble.js");
// (read only when part of a building is asked for; what every face has, and each face says its own; a flight whose steps are
//  counted; a Lombard band whose `on` is off)
const FINE = /^(interior\.of|enclosure\.(openings|tiers|faces\.\d+)|flight\.rise|wall\.lombard\..*)$/;
const pathOf = (name) => name.replaceAll(".", " ");
const PLANTS = new URL("../assets/plants/", import.meta.url), TREES = new Set(["trees", "climbers"].flatMap((d) => fs.readdirSync(new URL(d, PLANTS)).map((f) => f.slice(0, -5))));
const FRUITS = new Set(JSON.parse(fs.readFileSync(new URL("bush.json", PLANTS))).fruits.map((f) => f.name));
const grows = (d) => (d.kind === "bush" ? !d.fruit || FRUITS.has(d.fruit) : (d.kind ?? "tree") === "tree" && TREES.has(d.species ?? "oak"));
const plain = (v) => v && typeof v === "object" && Object.getPrototypeOf(v) === Object.prototype;

// `o` watched: the paths read out of it into `seen` (an array, a list of placements, goes out as it is)
function watch(o, path, seen) {
  return new Proxy(o, {
    get(t, k) { const v = t[k], p = `${path}.${String(k)}`; if (Object.hasOwn(t, k)) seen.add(p); return plain(v) ? watch(v, p, seen) : v; },
    has(t, k) { if (k in t) seen.add(`${path}.${String(k)}`); return k in t; },
  });
}
function* unread(o, path, seen) {
  for (const [k, v] of Object.entries(o)) {
    if (k.startsWith("_")) continue;
    const p = `${path}.${k}`;
    if (!seen.has(p)) { if (!(Array.isArray(v) && !v.length)) yield p.split(".").slice(1).join("."); } else if (plain(v)) yield* unread(v, p, seen);
  }
}

const [mine, of] = (process.env.SHARD ?? "0/1").split("/").map(Number), byKey = new Map();
let n = 0;
for (const [i, b] of archNames({ which: argWords() }).entries()) {
  if (i % of !== mine) continue;
  const doc = readAsset(`architecture/${b}`), seen = new Set(), parts = {};
  unfold(doc); await loadUses(doc, async (p) => readAsset(`architecture/${p}`));
  for (const [name, d] of Object.entries(doc.parts ?? {})) parts[name] = plain(d) ? watch(d, pathOf(name), seen) : d;
  let built, all;
  try { all = assemble({ ...doc, parts }, { detail: 1 }).parts; built = new Set(all.map((p) => p.name)); } catch { continue; }   // (what does not assemble is asmcheck.mjs's to say)
  n++;
  for (const p of all) if (p.role === "plant" && !grows(p.data ?? {})) { const id = `no such plant: ${p.data.kind ?? "tree"} ${p.data.species ?? p.data.fruit ?? ""}`; byKey.set(id, [...byKey.get(id) ?? [], `${b} "${p.name}"`]); }
  for (const [name, d] of Object.entries(doc.parts ?? {})) {
    const path = pathOf(name); if (!plain(d) || !built.has(name)) continue;
    for (const k of unread(d, path, seen)) { const id = `${d.type}.${k}`; if (!FINE.test(id)) byKey.set(id, [...byKey.get(id) ?? [], `${b} "${name}"`]); }
  }
}
for (const [id, at] of [...byKey].sort((a, b) => b[1].length - a[1].length)) console.log(`${id}   ${at.length}: ${at.slice(0, 4).join(", ")}`);
console.log(`${n} buildings, ${byKey.size} keys nothing reads`);
process.exitCode = byKey.size ? 1 : 0;
