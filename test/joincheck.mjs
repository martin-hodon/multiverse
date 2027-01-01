// THE JOIN CHECK (2026-12-29): an item is one thing -- every piece of it joined to the rest. floatcheck.mjs compares the parts'
// boxes and passes over the shared components (`use`): the tractor's front wheels hung 11 cm beyond their axle and its exhaust
// beside the cab. Here every surface is laid into small cells and the cells that touch are followed: what the largest body does
// not reach is named, with how much of it there is. A wheel on the ground is no more joined for that.
//     node test/joincheck.mjs                 # vehicles, machines, carriages, aircraft, ships
//     node test/joincheck.mjs siege/ tools/   # those whose path holds one of these
import { load, assetBank, argWords } from "./nodeenv.mjs";

const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items"), mats = bank.get("items/materials").materials, words = argWords();
const which = words.length ? words : ["modern/vehicles/", "modern/machines/", "modern/carriages/", "modern/air/", "modern/rail/", "modern/lifts/", "items/carriages/", "items/ships/", "modern/sea/"];
const CELL = .025, FINEST = 120, COARSEST = 320, LEAST = 6;   // (cells: 2.5 cm, or this many to the item's length; fewer cells than LEAST together are a speck)

const SET_IN = ["lifts/lift-landing"];   // (plates set in a wall that is the building's, not the item's)

/** the item's triangles, part by part, each part built alone */
function pieces(def) {
  return def.parts.flatMap((p, i) => {
    let b; try { b = buildItem({ ...def, parts: [p], holds: undefined, markers: undefined }, bank, mats, { seed: 1 }); } catch { return []; }
    return [...b.groups.values()].map(({ pos, idx }) => ({ pos, idx, part: p.id ?? `${i} ${p.type ?? p.use}` }));
  });
}

/** the cells a triangle passes through: its points on a net finer than a cell */
function touch(pos, a, b, c, cell, fn) {
  const at = (i, k) => pos[3 * i + k], span = (i, j) => Math.hypot(at(i, 0) - at(j, 0), at(i, 1) - at(j, 1), at(i, 2) - at(j, 2));
  const n = Math.max(1, Math.ceil(Math.max(span(a, b), span(b, c), span(c, a)) / (cell * .8)));
  for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) {
    const w = n - u - v; fn(...[0, 1, 2].map((k) => Math.floor((at(a, k) * u + at(b, k) * v + at(c, k) * w) / n / cell)));
  }
}

const OFF = 2048, SPAN = 4096, key = (x, y, z) => ((x + OFF) * SPAN + y + OFF) * SPAN + z + OFF;

/** the bodies the item falls into: [{ cells, parts: Map(part -> cells), at: its middle }], the largest first */
function bodies(P) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const { pos } of P) for (let i = 0; i < pos.length; i++) { const k = i % 3; lo[k] = Math.min(lo[k], pos[i]); hi[k] = Math.max(hi[k], pos[i]); }
  const size = Math.max(...hi.map((v, k) => v - lo[k])), cell = Math.max(size / COARSEST, Math.min(CELL, size / FINEST)), owner = new Map();
  for (const { pos, idx, part } of P) for (let t = 0; t < idx.length; t += 3) touch(pos, idx[t], idx[t + 1], idx[t + 2], cell, (x, y, z) => { const k = key(x, y, z); if (!owner.has(k)) owner.set(k, part); });
  const seen = new Set(), out = [];
  for (const start of owner.keys()) {
    if (seen.has(start)) continue;
    const parts = new Map(), todo = [start]; let cells = 0; const sum = [0, 0, 0]; seen.add(start);
    while (todo.length) {
      const k = todo.pop(), part = owner.get(k); cells++; parts.set(part, (parts.get(part) ?? 0) + 1);
      [Math.floor(k / SPAN / SPAN), Math.floor(k / SPAN) % SPAN, k % SPAN].forEach((v, i) => { sum[i] += (v - OFF + .5) * cell; });
      for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { const q = k + (x * SPAN + y) * SPAN + z; if (owner.has(q) && !seen.has(q)) { seen.add(q); todo.push(q); } }
    }
    out.push({ cells, parts, at: sum.map((v) => +(v / cells).toFixed(2)) });
  }
  return out.sort((a, b) => b.cells - a.cells);
}

let bad = 0, n = 0;
for (const [k, d] of bank) {
  if (d?.kind !== "item" || !Array.isArray(d.parts) || d.use || /\/components\//.test(k) || !which.some((w) => k.includes(w)) || SET_IN.some((w) => k.includes(w))) continue;
  const P = pieces(d); if (!P.length) continue;
  n++; const loose = bodies(P).slice(1).filter((b) => b.cells >= LEAST);
  if (!loose.length) continue;
  bad++; console.log(`${k.slice(6)}: ${loose.length} loose: ${loose.slice(0, 12).map((b) => [...b.parts.keys()].slice(0, 4).join("+") + ` [${b.at}]`).join(", ")}`);
}
console.log(`${n} items, ${bad} with something loose`);
console.log(bad ? "FAIL" : "PASS"); process.exit(bad ? 1 : 0);
