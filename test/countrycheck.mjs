// THE COUNTRY'S CHECK (docs/country.md): the land past the home square of a few seeds, with a river and without --
//   its heights meet the home's at the border, and a step on never leaps; places stand on dry level ground, clear of each other;
//   every road is dry but on a bridge, starts and ends by its place, and runs through none; the same seed gives the same country;
//   its people's errands can be run, one after the other, each to a place there is and with every word filled in;
//   from wherever one stands, on a home square of any size, the tiles close the land round it as far as one sees;
//   a town's houses, plots and trees stand clear of each other and of its streets; every period has its names.
//     node test/countrycheck.mjs
import { makeCountry, countryConfig } from "../code/js/country/land.js";
import { buildTile, riverStretch, STRETCH } from "../code/js/country/tiles.js";
import { makeCover } from "../code/js/country/cover.js";
import { planTown, gardenTrees } from "../code/js/country/towns.js";
import { openWay } from "../code/js/country/wayfarers.js";
import { hauntAt, SIZES } from "../code/js/country/herds.js";
import { cropRows } from "../code/js/country/fields.js";
import { townName } from "../code/js/country/names.js";
import { createFinds } from "../code/js/play/finds.js";
import { createErrands } from "../code/js/play/errands.js";
import { readFileSync } from "node:fs";

const R = 322, SPAN = 5000;
const home = (river) => ({ hasRiver: river, riverZ: (x) => 150 + 20 * Math.sin(x / 200), riverLevel: (x) => -2.2 - x * .001, riverHW: () => 9,
  groundH(x, z) { const h = 3 * Math.sin(x / 60) + 2 * Math.cos(z / 45), b = river ? Math.abs(z - this.riverZ(x)) - 9 : 60; return b < 0 ? -5 : Math.min(1, b / 60) * h - (1 - Math.min(1, b / 60)) * 1.5; } });
const monuments = [["a", 80, 120], ["b", 200, 150], ["c", 60, 60], ["d", 40, 30]].map(([key, w, d]) => ({ key, w, d }));
const LINES = JSON.parse(readFileSync(new URL("../assets/world/errands.json", import.meta.url)));
const wrong = []; const bad = (s) => wrong.push(s);

for (const river of [true, false]) for (const seed of [1, 7, 23, 5, 11, 42, 99, 1234]) {
  const G = home(river), make = () => makeCountry(countryConfig({ R, seed, ground: G, gates: [{ x: -R, z: -60 }, { x: R, z: -60 }], monuments })), L = make(), at = `seed ${seed}${river ? ", river" : ""}`;
  const nearRiver = (x, z) => river && L.course(x) && Math.abs(z - L.course(x).z) < 60;
  let jump = 0, where; for (let k = 0; k <= 2000; k++) { const s = -R + 2 * R * k / 2000; for (const [a, b, c, d] of [[R, s, R + .01, s], [-R, s, -R - .01, s], [s, R, s, R + .01], [s, -R, s, -R - .01]]) { const j = Math.abs(G.groundH(a, b) - L.groundH(c, d)); if (j > jump && !(river && Math.abs(b - G.riverZ(a)) < 12)) { jump = j; where = [a, b]; } } }
  if (jump > .35) bad(`${at}: the border leaps ${jump.toFixed(2)} m at ${where.map(Math.round)}`);
  const places = L.placesIn(-SPAN, -SPAN, SPAN, SPAN);
  if (places.filter((p) => p.kind === "town").length < 5 || !places.some((p) => p.kind === "monument")) bad(`${at}: hardly a place in ${2 * SPAN} m (${places.length})`);
  for (const p of places) {
    for (const q of places) if (p !== q && p.kind !== "lake" && Math.abs(p.x - q.x) < p.hx + q.hx && Math.abs(p.z - q.z) < p.hz + q.hz) bad(`${at}: ${p.id} stands in ${q.id}`);
    if (p.kind === "lake") continue;
    for (const [a, b] of [[0, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]]) { const x = p.x + a * p.hx, z = p.z + b * p.hz, h = L.groundH(x, z); if (Math.abs(h - p.y) > .3) bad(`${at}: ${p.kind} ${p.id} is not level (${(h - p.y).toFixed(2)} m)`); if (L.waterY(x, z) > h) bad(`${at}: ${p.kind} ${p.id} is wet`); }
  }
  for (const r of L.roadsIn(-1500, -1500, 1500, 1500)) for (const [x, z] of openWay(r)) if (L.waterSD(x, z) < 1) { bad(`${at}: who walks on ${r.id} gets wet at ${Math.round(x)}, ${Math.round(z)}`); break; }
  for (const [size, S] of Object.entries(SIZES)) {   // (its animals: of every stretch of land most hold something, and no ground goes without)
    const N = Math.round(1500 / S.square), on = {}; let land = 0, held = 0;
    for (let i = -N; i < N; i++) for (let j = -N; j < N; j++) {
      const x = (i + .5) * S.square, z = (j + .5) * S.square; if (L.home(x, z) || L.waterSD(x, z) < 0) continue;
      land++; const p = hauntAt(L, size, i, j); if (p) { held++; on[p.ground] = (on[p.ground] ?? 0) + 1; if (size !== "air" && L.waterSD(p.x, p.z) < 1) bad(`${at}: ${size} animals in the water`); }
    }
    if (held < land * .75) bad(`${at}: ${size} animals on ${held} of ${land} squares only`);
    if (size !== "air" && ["kept", "open", "woods"].some((g) => !(on[g] > 3))) bad(`${at}: ${size} animals, ${JSON.stringify(on)}`);
  }
  { const p = places.find((q) => q.kind === "town"), t = { x: p.x + 40, z: p.z + 40, S: 170 }, c = cropRows(L, t, [p]);   // (the crops: on their tile, on the ground, dry, off the roads and out of the town)
    for (let k = 0; k < (c?.pos.length ?? 0); k += 3) {
      if (c.plant[k + 2] <= .5) continue;   // (not drawn there)
      const [x, y, z] = c.pos.subarray(k, k + 3), d = L.roadAt(x, z);
      if (Math.abs(y - L.groundH(x, z) - c.plant[k] * (c.uv[k / 3 * 2 + 1] > 1.5 ? .78 : c.uv[k / 3 * 2 + 1])) > .01 || L.waterSD(x, z) < 1 || (d && d.d < 1) || (Math.abs(x - p.x) < p.hx + 8 && Math.abs(z - p.z) < p.hz + 8)) { bad(`${at}: a crop stands wrong at ${Math.round(x)}, ${Math.round(z)}`); break; }
    }
    if (c && c.idx.some((i) => i >= c.pos.length / 3)) bad(`${at}: a crop's mesh is broken`); }
  {   // (a dozen errands run: taken on, gone to, brought home)
    const nameOf = (p) => p.monument ?? townName(p.seed, { first: ["Al"], last: ["ford", "ham"] }), finds = createFinds({ land: L, key: "check", onArrive() {} }), errands = createErrands({ land: L, finds, key: "check", nameOf, lines: LINES, beast: "sheep" });
    let p = places.find((q) => q.kind === "town"), t = 0; const go = (q) => finds.update({ x: q.x, z: q.z }, t += 1), heard = (m) => { if (/[{}]|undefined|null|NaN/.test(m.text)) bad(`${at}: an errand's words: ${m.text}`); return m; };
    for (let n = 0; n < 12; n++) {
      go(p); const m = heard(errands.meet(p)); if (!m.ask) { bad(`${at}: no errand in ${p.id}`); break; }
      const to = errands.accept(p); if (heard(errands.meet(p)).ask) bad(`${at}: a second errand at once`);
      go(to); const teller = errands.update(to)?.home; if (!!teller !== !!(to.monument || to.stray)) bad(`${at}: an errand to ${to.id} not noticed`);
      const end = teller ?? to; if (errands.waiting(end) !== "home") bad(`${at}: nobody waits in ${end.id}`);
      heard(errands.meet(end)); heard({ text: errands.rumour(to) }); if (errands.count() !== n + 1) { bad(`${at}: the errand to ${to.id} has no end`); break; }
      p = end;
    }
  }
  const twice = places.filter((p) => p.monument && Math.hypot(p.x, p.z) < 4500).map((p) => p.monument); if (new Set(twice).size < twice.length) bad(`${at}: a monument twice near the home: ${twice}`);
  for (const r of L.roadsIn(-3000, -3000, 3000, 3000)) for (const [x, z] of r.pts) {
    if (Math.max(Math.abs(x), Math.abs(z)) < R - .5) { bad(`${at}: road ${r.id} runs into the home square at ${[x, z].map(Math.round)}`); break; }
    if (L.waterY(x, z) > L.groundH(x, z) + .05 && !(r.bridge && Math.abs(z - r.bridge.z) < r.bridge.hw + 16)) { bad(`${at}: road ${r.id} is under water at ${[x, z].map(Math.round)}`); break; }
    const in_ = places.find((p) => p.kind !== "lake" && p.id !== r.from && p.id !== r.to && Math.abs(x - p.x) < p.hx - 2 && Math.abs(z - p.z) < p.hz - 2); if (in_) { bad(`${at}: road ${r.id} runs through ${in_.kind} ${in_.id}`); break; }
  }
  if (river) for (let x = -4000; x <= 4000; x += 4) {   // (no land across it: no place's level ground, no road's shoulder)
    if (Math.abs(x) <= R + 20) continue; const c = L.course(x), q = [-.7, 0, .7].find((q) => L.groundH(x, c.z + q * c.hw) > c.level);
    if (q !== undefined) { bad(`${at}: the river is dry at ${x}, ${Math.round(c.z + q * c.hw)}`); break; }
  }
  if (river) for (const s of [-1, 1]) for (let k = 3; k < 20; k++) {   // the river: a stretch begins where the last ended
    const ends = (n, right) => { const w = riverStretch(L, n), x = right ? (n + 1) * STRETCH : n * STRETCH; return w ? [...Array(w.pos.length / 3).keys()].filter((i) => Math.abs(w.pos[3 * i] - x) < 1e-3).map((i) => w.pos[3 * i + 2]) : []; };
    const a = ends(s * k, true), b = ends(s * k + 1, false); if (a.length && b.length && Math.abs(Math.min(...a) - Math.min(...b)) + Math.abs(Math.max(...a) - Math.max(...b)) > .5) bad(`${at}: the river is torn at stretch ${s * k}`);
  }
  const M = make(); for (let k = 0; k < 300; k++) { const x = Math.sin(k * 7.3) * SPAN, z = Math.cos(k * 3.1) * SPAN; if (L.groundH(x, z) !== M.groundH(x, z)) { bad(`${at}: two countries of one seed`); break; } }
}
// ---- THE ROADS AS THEY ARE DRAWN: at every size of tile there is paving under each step along each road, edge to edge, over
// the tiles' borders too, up to the home square and past its bends
function paved(road) {   // -> is there any at (x, z)?
  const G = new Map(), C = 4, { pos, idx } = road;
  for (let t = 0; t < idx.length; t += 3) {
    const T = [0, 1, 2].map((k) => [pos[3 * idx[t + k]], pos[3 * idx[t + k] + 2]]), xs = T.map((p) => p[0]), zs = T.map((p) => p[1]);
    for (let i = Math.floor(Math.min(...xs) / C); i <= Math.max(...xs) / C; i++) for (let j = Math.floor(Math.min(...zs) / C); j <= Math.max(...zs) / C; j++) { const k = `${i},${j}`; G.has(k) ? G.get(k).push(T) : G.set(k, [T]); }
  }
  const side = (a, b, x, z) => (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]), SLIT = 1e-3;   // (m2: a hair, of numbers in 32 bits)
  return (x, z) => (G.get(`${Math.floor(x / C)},${Math.floor(z / C)}`) ?? []).some(([a, b, c]) => { const u = side(a, b, x, z), v = side(b, c, x, z), w = side(c, a, x, z); return (u >= -SLIT && v >= -SLIT && w >= -SLIT) || (u <= SLIT && v <= SLIT && w <= SLIT); });
}
const LOOK = { grade: { lo: 0x4a7a35, mid: 0x6f9a45, hi: 0xa9a565, span: 20, band: 2 }, sand: false, trees: 0 }; let steps = 0;
for (const river of [true, false]) for (const seed of [7, 23]) {
  const L = makeCountry(countryConfig({ R, seed, ground: home(river), gates: [{ x: -R, z: -60 }, { x: R, z: -60 }], monuments })), S0 = R / 2, REACH = 1400;
  for (const step of [1, 2, 4, 8, 16]) {
    const S = S0 * step, tiles = new Map(), tileAt = (x, z) => { const i = Math.floor(x / S), j = Math.floor(z / S), k = `${i},${j}`; if (!tiles.has(k)) { const t = buildTile(L, { x: i * S, z: j * S, S, near: step === 1, step }, LOOK); tiles.set(k, t?.roads ? paved(t.roads) : () => false); } return tiles.get(k); };
    const cell = S / 48, isHome = (x, z) => L.home((Math.floor(x / cell) + .5) * cell, (Math.floor(z / cell) + .5) * cell);
    for (const r of L.roadsIn(-REACH, -REACH, REACH, REACH)) { let gap = null, n = 0;
      for (let k = 0; k + 1 < r.pts.length; k++) {
        const [a, b] = [r.pts[k], r.pts[k + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .01) continue;
        for (let d = 0; d < l; d += .5) for (const s of [-.3, 0, .3]) {
          const x = a[0] + (b[0] - a[0]) * d / l - (b[1] - a[1]) / l * s * r.w, z = a[1] + (b[1] - a[1]) * d / l + (b[0] - a[0]) / l * s * r.w;
          if (Math.max(Math.abs(x), Math.abs(z)) > REACH || isHome(x, z)) continue;
          steps++; if (!tileAt(x, z)(x, z)) { n++; gap ??= [x, z].map((v) => +v.toFixed(1)); }
        }
      }
      if (n) bad(`seed ${seed}${river ? ", river" : ""}: road ${r.id} has ${n} holes on tiles of ${Math.round(S)} m, the first at ${gap}`);
    }
  }
}
// ---- THE TOWNS: whatever is laid out, on ground of its own
const MODELS = [[9, 8, 0, "house"], [12, 9, 1.571, "house"], [16, 12, 0, "church"], [4, 4, 0, "well"], [14, 12, 0, "market"], [15, 13, 0, "plot"], [9, 4.4, 3.142, "plot"]].map(([w, d, front, size]) => ({ w, d, front, size }));
for (const seed of [2, 8, 31]) for (const p of makeCountry(countryConfig({ R, seed, ground: home(false), monuments })).placesIn(-SPAN, -SPAN, SPAN, SPAN)) {
  if (p.kind !== "town" && p.kind !== "hamlet") continue;
  const at = `seed ${seed}: ${p.kind} ${p.id}`, box = ({ model, x, z, yaw }) => { const m = MODELS[model], t = Math.abs(Math.sin(yaw)) > .7, a = (t ? m.d : m.w) / 2, b = (t ? m.w : m.d) / 2; return [x - a, z - b, x + a, z + b]; };
  const plan = planTown(p, MODELS), all = [...plan.map(box), ...gardenTrees(p).map(([x, z]) => [x - .5, z - .5, x + .5, z + .5]), ...p.streets.map(([a, b]) => [Math.min(a[0], b[0]) - 2, Math.min(a[1], b[1]) - 2, Math.max(a[0], b[0]) + 2, Math.max(a[1], b[1]) + 2])], own = all.length - p.streets.length;
  if (!plan.some((h) => MODELS[h.model].size === "house") || !plan.some((h) => MODELS[h.model].size === "plot")) bad(`${at} has no house or no plot`);
  for (let i = 0; i < own; i++) for (let j = i + 1; j < all.length; j++) { const a = all[i], b = all[j]; if (a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]) bad(`${at}: two things on one spot, near ${a.map(Math.round)}`); }
}
const json = (p) => JSON.parse(readFileSync(new URL("../assets/world/" + p, import.meta.url))), NAMES = json("placenames.json").names;
for (const k of Object.keys(json("periods.json").periods)) if (!NAMES[k] || !(townName(1, NAMES[k]).length > 3)) bad(`no place names for "${k}"`);
for (const R of [322, 420, 510, 569, 640, 900]) for (const [fx, fz] of [[0, 0], [-.9, .07], [.3, -.98], [1.4, -1.2], [-6, 3]]) {   // (R 510, by the border: a quarter of the land stayed empty, 2026-12-31)
  const cover = makeCover(R), tiles = new Map(), eye = { x: fx * R, y: 2, z: fz * R }; let q, n = 0;
  while ((q = cover.choose(eye, tiles, 0)).want.length && n++ < 400) for (const w of q.want) tiles.set(w.key, w);
  for (let k = 0; k < 720; k++) {
    const a = k * 2.399963, d = cover.VIEW * .98 * Math.sqrt(k / 720), x = eye.x + Math.cos(a) * d, z = eye.z + Math.sin(a) * d;
    if (Math.max(Math.abs(x), Math.abs(z)) > R && !q.show.some((T) => x >= T.x - .1 && x <= T.x + T.S + .1 && z >= T.z - .1 && z <= T.z + T.S + .1)) { bad(`home of ${R} m, seen from ${fx}, ${fz} of it: no land ${Math.round(d)} m away`); break; }
  }
}
const kinds = [...new Set(wrong)]; for (const s of kinds.slice(0, 40)) console.log(s);
console.log(`country: ${kinds.length} wrong (${steps} steps along the roads)`); process.exit(kinds.length ? 1 : 0);
