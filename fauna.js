// THE ANIMALS OF A WORLD (assets/world/fauna.json): which species a world's cast is made of, by its period's region --
// the farm animals all, a seeded share of the wild ones, a few myth beasts, a few of deep time. Pure: index.html hands
// it the species list, the fauna table, the period and the town's seed; build/faunacheck.mjs checks every period.
import { rng1 } from "./rng.js";

// a shuffled pick of k from a list (the seed's own draw: the same town, the same animals)
function pick(list, k, r) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a.slice(0, Math.max(0, k));
}

// -> { names: Set of the species chosen (deep-time ones too, whether or not in `species`), region, missing: names the
//    table gives that are neither in `species` nor in the catalogue, lazy: the chosen names only the catalogue has --
//    built when cast (species.js A), not at startup as SPECIES is (2026-11-30: a new animal is a line of fauna.json) };
//    a period the table does not know: every species (as before)
export function faunaCast(species, table, period, seed, inCatalogue = () => false) {
  const p = table?.periods?.[period], reg = p && table.regions?.[p.region];
  if (!reg) return null;
  const cap = { ...table.cap, ...(p.cap ?? {}) }, r = rng1((seed ^ 0x5fa17a) >>> 0);
  const known = new Set(species.map((s) => s.name)), names = new Set(), missing = [], lazy = [];
  const take = (list) => { for (const nm of list) {
    // (a deep-time beast only the catalogue has -- the 2026-12-21 extinct ones -- is cast lazily too; one in neither is
    //  no warning, as before: the deep list names some only species.js builds)
    if (!known.has(nm)) { if (inCatalogue(nm)) lazy.push(nm); else if (!table.deep?.includes(nm)) missing.push(nm); }
    names.add(nm);
  } };
  take(reg.farm ?? []);
  take(pick(reg.wild ?? [], cap.wild ?? 16, r));
  take(p.add ?? []);
  take(pick(p.myth ?? reg.myth ?? [], cap.myth ?? 2, r));
  take(pick(table.deep ?? [], cap.deep ?? 2, r));
  return { names, region: p.region, missing, lazy: [...new Set(lazy)] };
}
