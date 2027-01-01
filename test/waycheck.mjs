// THE WAY CHECK (2026-12-29): every bridge's deck is driven from end to end. accesscheck.mjs asks only that every floor is
// reached, and a deck with a truss across it is, each half from its own bank: Bayonne's arch and Gateshead's went unseen. Here
// the widest way through is sought along the decks (their `walked` parts), and along each path of it that runs its length, with a walker's headroom.
// Rails must be free all their length besides: the Erasmusbrug's mast stood on its tram tracks, a way left on either side of it.
//     node test/waycheck.mjs [bayonne ...]        one line a bridge: the way's narrowest place, the deck's own width, where and by what
//     SHARE=.4 node test/waycheck.mjs             the share of the deck the way must keep (default .25: one side of a median tower)
import { load, archNames, argWords } from "./nodeenv.mjs";

const { archAssembly } = await load("code/js/arch/architecture.js");
const SHARE = +(process.env.SHARE || .25), STEP = .5, KERB = .45, HEAD = 2.1;
const which = argWords();

/** every triangle of a part, placed, in the bridge's own frame: x along it (`along` z: the axes changed over): fn(a, b, c) */
function eachTriangle({ geometry: { position: P, index: I }, instances }, along, fn) {
  for (const [yaw, x, y, z] of instances) {
    const c = Math.cos(yaw), s = Math.sin(yaw), at = (i) => { const u = x + c * P[i * 3] + s * P[i * 3 + 2], w = z - s * P[i * 3] + c * P[i * 3 + 2]; return along === "z" ? [w, y + P[i * 3 + 1], -u] : [u, y + P[i * 3 + 1], w]; };
    for (let k = 0; k < I.length; k += 3) fn(at(I[k]), at(I[k + 1]), at(I[k + 2]));
  }
}

/** the polygon cut to coordinate `axis` between lo and hi */
function cut(poly, axis, lo, hi) {
  for (const [v, sign] of [[lo, 1], [hi, -1]]) {
    const out = [];
    poly.forEach((p, i) => {
      const q = poly[(i + 1) % poly.length], a = (p[axis] - v) * sign, b = (q[axis] - v) * sign;
      if (a >= 0) out.push(p);
      if (a * b < 0) { const t = a / (a - b); out.push(p.map((c, k) => c + (q[k] - c) * t)); }
    });
    poly = out; if (!poly.length) break;
  }
  return poly;
}

/** the cells a triangle passes over, each with the heights it has there: fn(i, j, y0, y1) */
function rasterise(tri, cell, fn) {
  const span = (axis) => [Math.min(...tri.map((p) => p[axis])), Math.max(...tri.map((p) => p[axis]))].map((v) => Math.floor(v / cell));
  const [i0, i1] = span(0);
  for (let i = i0; i <= i1; i++) {
    const strip = cut(tri, 0, i * cell, (i + 1) * cell); if (!strip.length) continue;
    const zs = strip.map((p) => p[2]), j1 = Math.floor(Math.max(...zs) / cell);
    for (let j = Math.floor(Math.min(...zs) / cell); j <= j1; j++) {
      const bit = cut(strip, 2, j * cell, (j + 1) * cell); if (!bit.length) continue;
      const ys = bit.map((p) => p[1]); fn(i, j, Math.min(...ys), Math.max(...ys));
    }
  }
}

const key = (i, j) => (i + 50000) * 100000 + j + 50000;

const isDeck = (p) => (p.walked || p.kind === "flight") && p.name !== "banks";

/** the box round the decks and which way they run */
function boxOf(A) {
  const lo = [Infinity, Infinity, Infinity], hi = lo.map((v) => -v), grow = (p) => p.forEach((v, k) => { lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); });
  for (const p of A.parts) if (isDeck(p)) eachTriangle(p, "x", (...t) => t.forEach(grow));
  if (hi[2] - lo[2] <= hi[0] - lo[0]) return { along: "x", lo, hi };
  return { along: "z", lo: [lo[2], lo[1], -hi[0]], hi: [hi[2], hi[1], -lo[0]] };
}

/** the deck as places to stand, {i, j, y, of, by}: `of` the parts one stands on, `by` what stands in the way there */
function deckOf(A, { along, lo, hi }, cell, headroom) {
  const cells = new Map(), all = [];
  for (const p of A.parts) if (isDeck(p)) eachTriangle(p, along, (a, b, c) => {
    const up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), flat = Math.hypot(b[0] - a[0], b[2] - a[2]) * Math.hypot(c[0] - a[0], c[2] - a[2]);
    if (up <= 1e-6 * flat) return;
    rasterise([a, b, c], cell, (i, j, y0, y1) => {
      const k = key(i, j), here = cells.get(k) ?? cells.set(k, []).get(k), y = (y0 + y1) / 2; let q = here.find((o) => Math.abs(o.y - y) < KERB);
      if (!q) { here.push(q = { i, j, y, of: new Set(), by: null }); all.push(q); }
      q.y = Math.max(q.y, y); q.of.add(p.name);
    });
  });
  const beside = (t) => [0, 1, 2].some((k) => { const top = hi[k] + (k === 1 ? headroom : 0), low = lo[k]; return t.every((p) => p[k] < low) || t.every((p) => p[k] > top); });
  for (const p of A.parts) if (p.name !== "banks" && !isDeck(p)) eachTriangle(p, along, (...t) => {
    if (beside(t)) return;
    rasterise(t, cell, (i, j, y0, y1) => { for (const q of cells.get(key(i, j)) ?? []) if (!q.by && y1 > q.y + KERB && y0 < q.y + headroom) q.by = p.name; });
  });
  return { cells, all };
}

/** the deck's one part alone, where it runs most of the bridge's length: a path beside a road is a way of its own */
function strips(deck) {
  const ends = new Map(); let lo = Infinity, hi = -Infinity;
  for (const q of deck.all) { lo = Math.min(lo, q.i); hi = Math.max(hi, q.i); for (const n of q.of) { const e = ends.get(n) ?? ends.set(n, [Infinity, -Infinity]).get(n); e[0] = Math.min(e[0], q.i); e[1] = Math.max(e[1], q.i); } }
  return [...ends].filter(([, [a, b]]) => b - a > .6 * (hi - lo)).map(([name]) => {
    const all = deck.all.filter((q) => q.of.has(name)), cells = new Map(); for (const q of all) { const k = key(q.i, q.j); (cells.get(k) ?? cells.set(k, []).get(k)).push(q); }
    return { name, all, cells };
  });
}

const AROUND = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, Math.SQRT2], [1, -1, Math.SQRT2], [-1, 1, Math.SQRT2], [-1, -1, Math.SQRT2]];

/** how far each place is from the nearest thing `stops` says stands there, or from the deck's edge */
function room({ cells, all }, stops) {
  const next = (q, di, dj) => (cells.get(key(q.i + di, q.j + dj)) ?? []).find((r) => Math.abs(r.y - q.y) <= STEP);
  const far = new Map(), rings = [[]]; const offer = (q, d) => { if (d < (far.get(q) ?? Infinity)) { far.set(q, d); (rings[Math.floor(d * 2)] ??= []).push(q); } };
  for (const q of all) if (stops(q)) offer(q, 0); else if (AROUND.some(([a, b]) => !next(q, a, b))) offer(q, .5);
  for (let r = 0; r < rings.length; r++) for (const q of rings[r] ?? []) for (const [a, b, l] of AROUND) { const n = next(q, a, b); if (n && !stops(n)) offer(n, far.get(q) + l); }
  return { far, next };
}

/** the widest way from the deck's left end to its right: {width, at} the narrowest place it cannot avoid */
function widest(deck, stops, cell) {
  const { far, next } = room(deck, stops); let lo = Infinity, hi = -Infinity; for (const q of deck.all) { lo = Math.min(lo, q.i); hi = Math.max(hi, q.i); }
  const from = new Map(), rings = [], push = (q, d, by = null) => { if (!from.has(q) && d > 0) { from.set(q, by); (rings[Math.floor(d * 2)] ??= []).push(q); } }; const edge = Math.max(2, (hi - lo) * .02);
  for (const q of deck.all) if (q.i <= lo + edge) push(q, far.get(q) ?? 0);
  let reach = lo, tight = null;
  for (let r = rings.length - 1; r > 0; r--) for (let k = 0; k < (rings[r]?.length ?? 0); k++) {
    const q = rings[r][k]; if (q.i > reach) { reach = q.i; tight = q; }
    if (q.i >= hi - edge) { let at = q; for (let p = q; p; p = from.get(p)) if (far.get(p) < far.get(at)) at = p; return { width: r * cell, at }; }
    for (const [a, b] of AROUND) { const n = next(q, a, b); if (n) push(n, Math.min(far.get(n) ?? 0, r / 2), q); }
  }
  return { width: 0, at: tight };
}

/** what stands in the way about the place `at` */
function culprits(deck, at, cell) {
  const by = {}; for (const q of deck.all) if (q.by && (!at || Math.abs(q.i - at.i) < 6 / cell)) by[q.by] = (by[q.by] ?? 0) + 1;
  return Object.entries(by).sort((p, q) => q[1] - p[1]).slice(0, 3).map(([k]) => k).join(", ") || "a gap in the deck";
}

const RAIL = /(^| )(deck|tram|metro) rails$/, TRAIN = 4;

/** what stands over the bridge's rails, or on them: a mast between a road's halves is a median, on a track it is a fault */
function onRails(A, { along }, cell) {
  const cells = new Map(), by = {}, track = A.parts.filter((p) => RAIL.test(p.name)), rails = new Set(track);
  for (const p of track) eachTriangle(p, along, (...t) => rasterise(t, cell, (i, j, y0, y1) => { const k = key(i, j); cells.set(k, Math.max(cells.get(k) ?? -Infinity, y1)); }));
  if (cells.size) for (const p of A.parts) if (!rails.has(p) && p.name !== "banks") eachTriangle(p, along, (...t) => rasterise(t, cell, (i, j, y0, y1) => {
    const y = cells.get(key(i, j)); if (y !== undefined && y1 > y + KERB && y0 < y + TRAIN) (by[p.name] ??= new Set()).add(key(i, j));
  }));
  return Object.keys(by);
}

/** platforms at the deck's level and beside it that are no floor: a link to a tower or a landing built, and left shut */
function shutOff(A, { along, lo, hi }, cell, deck) {
  const near = Math.ceil(.6 / cell), rim = Math.ceil(.5 / cell), ROUND = 12, AT = KERB / 2;
  const level = (i, j, y) => (deck.cells.get(key(i, j)) ?? []).some((q) => Math.abs(q.y - y) < AT);
  const beside = ({ i, j, y }) => { for (let a = -near; a <= near; a++) for (let b = -near; b <= near; b++) if (level(i + a, j + b, y)) return true; return false; };
  const off = (t) => t.every((p) => p[1] < lo[1] - AT) || t.every((p) => p[1] > hi[1] + HEAD) || t.every((p) => p[2] < lo[2] - ROUND) || t.every((p) => p[2] > hi[2] + ROUND);
  const tops = new Map(), others = A.parts.filter((p) => p.name !== "banks" && p.name !== "water");
  const slab = ({ geometry: { position: P } }) => { let a = Infinity, b = -Infinity; for (let k = 1; k < P.length; k += 3) { a = Math.min(a, P[k]); b = Math.max(b, P[k]); } return b - a < .6; };
  for (const p of others) if (!isDeck(p) && slab(p)) eachTriangle(p, along, (a, b, c) => {
    const up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]);
    if (up <= 1e-6 || Math.max(a[1], b[1], c[1]) - Math.min(a[1], b[1], c[1]) > .05 || off([a, b, c])) return;
    rasterise([a, b, c], cell, (i, j, y) => { if (!level(i, j, y) && !(tops.get(key(i, j))?.y > y)) tops.set(key(i, j), { i, j, y, name: p.name }); });
  });
  if (tops.size) for (const p of others) eachTriangle(p, along, (...t) => {                    // (room to stand there)
    if (!off(t)) rasterise(t, cell, (i, j, y0, y1) => { const k = key(i, j), q = tops.get(k); if (q && y1 > q.y + KERB && y0 < q.y + HEAD) tops.delete(k); });
  });
  const next = (q, a, b) => { const n = tops.get(key(q.i + a, q.j + b)); return n && Math.abs(n.y - q.y) < AT ? n : null; };
  const wide = new Map(), seen = new Set(), stack = [...tops.values()].filter(beside);
  while (stack.length) {                                                                      // (what hangs together with a place by the deck; its rim left out: a kerb or a beam is all rim)
    const q = stack.pop(); if (seen.has(q)) continue; seen.add(q);
    if (AROUND.every(([a, b]) => next(q, a * rim, b * rim))) wide.set(q.name, (wide.get(q.name) ?? 0) + cell * cell);
    for (const [a, b] of AROUND) { const n = next(q, a, b); if (n) stack.push(n); }
  }
  return [...wide].filter(([, area]) => area > .4).map(([name]) => name);
}

const OPEN = new Set(["bridges/generic-bascule", "bridges/generic-lift"]);   // (built open for a ship: no way over them)

let n = 0, bad = 0;
const [shard, shards] = (process.env.SHARD ?? "0/1").split("/").map(Number);
for (const b of archNames({ which }).filter((k) => k.startsWith("bridges/") && !OPEN.has(k)).filter((_, i) => i % shards === shard)) {
  const A = archAssembly(b, {}), box = boxOf(A), long = box.hi[0] - box.lo[0];
  if (!(long > 0)) { console.log(`${b}: no deck is \`walked\``); continue; }
  n++;
  const cell = long > 400 ? .5 : .25, deck = deckOf(A, box, cell, HEAD), S = strips(deck), found = [];
  for (const s of [...S, { name: "all", ...deck }]) {
    const free = widest(s, () => false, cell).width; if (!free || (s.name === "all" && found.length)) continue;
    const way = widest(s, (q) => q.by, cell);
    found.push({ name: s.name, free, way: way.width, why: free && way.width < Math.max(Math.min(.8, free), SHARE * free) ? ` BLOCKED${way.at ? ` @${box.along} ${(way.at.i * cell).toFixed(1)}` : ""} by ${culprits(s, way.at, cell)}` : "" });
  }
  if (!found.length) found.push({ name: "all", free: 0, way: 0, why: " BLOCKED by a gap in the deck" });
  const over = onRails(A, box, cell); if (over.length) found.push({ name: "rails", free: TRAIN, way: 0, why: ` BLOCKED by ${over.slice(0, 3).join(", ")}` });
  const shut = shutOff(A, box, cell, deck); if (shut.length) found.push({ name: "beside it", free: 0, way: 0, why: ` SHUT OFF: ${shut.slice(0, 4).join(", ")}` });
  if (found.some((s) => s.why)) bad++;
  console.log(`${b.slice(8).padEnd(28)} ${found.map((s) => `${s.name}: ${s.way.toFixed(1)} of ${s.free.toFixed(1)} m${s.why}`).join("; ")}`);
}
console.log(`${n} bridges, ${bad} whose way is blocked`);
console.log(bad ? "FAIL" : "PASS"); process.exit(bad ? 1 : 0);
