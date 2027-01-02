// THE ANIMALS OF A WORLD (assets/world/fauna.json): which species a world's cast is made of, by its period's region --
// the farm animals all, a seeded share of the wild ones, a few myth beasts, a few of deep time. Pure: index.html hands
// it the species list, the fauna table, the period and the town's seed; test/faunacheck.mjs checks every period.
import { rng1 } from "../base/rng.js";

// a shuffled pick of k from a list (the seed's own draw: the same town, the same animals)
function pick(list, k, r) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a.slice(0, Math.max(0, k));
}

// -> { names: Set of the species cast on the land and in the air (deep-time ones too, whether or not in `species`), small:
//    those of them that go in little companies (the insects, the snails), water: { fresh, sea, bed, giants } what swims,
//    region, missing: names the table gives that are neither in `species` nor in the catalogue, lazy: the chosen names only
//    the catalogue has -- built when cast (species.js A), not at startup as SPECIES is (2026-11-30: a new animal is a line
//    of fauna.json) }; a period the table does not know: every species (as before).
//    landmark: the world's monument -- one of another land brings that land's animals (the table's `landmarks`)
export function faunaCast(species, table, period, seed, inCatalogue = () => false, landmark = null) {
  const p = table?.periods?.[period], region = table?.landmarks?.[landmark] ?? p?.region, reg = p && table.regions?.[region];
  if (!reg) return null;
  const cap = { ...table.cap, ...(p.cap ?? {}) }, r = rng1((seed ^ 0x5fa17a) >>> 0);
  const known = new Set(species.map((s) => s.name)), names = new Set(), missing = [], lazy = [];
  const take = (list) => { for (const nm of list) {
    // (a deep-time beast only the catalogue has -- the 2026-12-21 extinct ones -- is cast lazily too; one in neither is
    //  no warning, as before: the deep list names some only species.js builds)
    if (!known.has(nm)) { if (inCatalogue(nm)) lazy.push(nm); else if (!table.deep?.includes(nm)) missing.push(nm); }
    names.add(nm);
  } return list; };
  take(reg.farm ?? []);
  take(pick(reg.wild ?? [], cap.wild ?? 16, r));
  if (region === p.region) take(p.add ?? []);   // (the period's own additions are of its own land)
  take(pick(region === p.region ? p.myth ?? reg.myth ?? [] : reg.myth ?? [], cap.myth ?? 2, r));
  const deep = take(pick(table.deep ?? [], cap.deep ?? 2, r)), trees = deep.length ? pick(table.deepTrees ?? [], 1, r) : [];   // (with its beasts of deep time, a tree of theirs among the wild ones)
  take(pick(reg.song ?? [], cap.song ?? 0, r));
  const small = take(pick([...(reg.small ?? []), ...(table.anywhere?.small ?? [])], cap.small ?? 0, r));
  const water = Object.fromEntries(WATERS.map((k) => [k, pick([...(reg.water?.[k] ?? []), ...(table.deepWater?.[k] ?? [])], cap[k] ?? 0, r)]));
  return { names, small, water, trees, region, country: reg.country ?? null, missing, lazy: [...new Set(lazy)] };
}
// the companies that live out on a region's land (the table's `country`, `countryKinds`): of each ground so many kinds, half from the
// head of its list -- the herds that make a country -- and half from the rest, those the world casts anyway first
export function countryCompanies(country, kinds, cast, seed) {
  const r = rng1((seed ^ 0x3c0a11) >>> 0);
  return Object.entries(country).flatMap(([ground, list]) => {
    const names = Object.keys(list), want = Math.min(kinds[ground], names.length), half = Math.ceil(names.length / 2), known = (a) => [...a.filter((n) => cast.has(n)), ...pick(a.filter((n) => !cast.has(n)), a.length, r)];
    const head = known(names.slice(0, half)).slice(0, Math.ceil(want / 2)), rest = known(names.filter((n) => !head.includes(n) && names.indexOf(n) >= half)).slice(0, want - head.length);
    return [...head, ...rest].map((name) => ({ ground, name, n: list[name] }));
  });
}
// what a world's water holds: the river's and the lake's fish, the open sea's, what sits or crawls on its floor, the giants
export const WATERS = ["fresh", "sea", "bed", "giants"];
