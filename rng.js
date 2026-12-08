// A SEEDED RANDOM STREAM (mulberry32): rng(seed) returns a function giving the next number in [0, 1) -- the same
// seed, the same stream, so a world, a tree or a crowd grows the same every time. Shared by every engine (it lived
// in flora.js until 2026-11-18).
export const rng = (seed) => {
  let a = seed | 0;
  return () => {
    a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
};
// (the same stream with a seed of 0 taken as 1 -- as the engines' own copies did, so their creatures and glyphs grow as
//  they always have: bodymesh, hair, items, manes, glyphs)
export const rng1 = (seed) => rng((seed >>> 0) || 1);
// A SMALL LINEAR CONGRUENTIAL STREAM, [0, 1): cheaper and rougher than rng -- what the sea's creatures were placed
// with (pterosaurs, haulout, sealife), kept so they stand where they always stood
export const lcg = (seed) => { let s = (seed >>> 0) || 1; return () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296; };
// A WEIGHTED DRAW: one key of `w` -- an object { key: weight } or a list of [key, weight] -- chosen with r() in
// proportion to its weight (none of weight 0); the town's styles and houses, the port's ships
export const pickWeighted = (r, w) => {
  const e = (Array.isArray(w) ? w : Object.entries(w)).filter(([, v]) => v > 0), tot = e.reduce((s, [, v]) => s + v, 0);
  let u = r() * tot;
  for (const [k, v] of e) if ((u -= v) < 0) return k;
  return e[e.length - 1]?.[0];
};
// A HASH OF TWO INTEGERS to [0, 1): the sea creatures' spots (haulout, sealife -- pterosaurs keep their own, offset: a
// different sky)
export const hash2u = (a, b) => { let h = (Math.imul(a | 0, 2654435761) ^ Math.imul(b | 0, 1597334677)) >>> 0; h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0; return ((h ^ (h >>> 13)) >>> 0) / 4294967296; };
