// THE COUNTRY ROUND THE WORLD (2026-12-30; docs/country.md): the land past the home square [-R, R]^2, without an end.
//
// The home world -- its town, its monument, its river -- is laid out once and is finite. Past its border the land goes on:
// a FUNCTION of the place and the seed, so nothing of it is stored, every peer sees the same, and a tile of it can be
// made whenever the traveller comes near (tiles.js, in a worker) and dropped when they are gone.
//   LAND    plains and hills, mountains farther out; for BLEND metres past the border it grows out of the border's own
//           heights, so the two meet
//   WATER   the river goes on upstream to the west and (no sea in the way) downstream to the east; the sea's coast runs on
//           along its own line; small lakes
//   PLACES  one in every cell of `cell` metres, drawn from the seed: a town, a hamlet, a monument, a lake, or nothing --
//           each on ground levelled for it
//   ROADS   from each place to its neighbours, and from the home's highway to the first ones
// Pure data and arithmetic: no three, no DOM. `config` (what makeCountry takes) can be posted to a worker as it is.
import { clamp, lerp, smooth01, smoothstep, TAU } from "../base/num.js";
import { rng } from "../base/rng.js";

const BLEND = 280;                     // m over which the border's heights give way to the country's own
const EDGE_STEP = 2;                   // m between the samples of the border
const ROAD = { corner: 14, w: 4, shoulder: 7, step: 8, bend: .16, ease: 5 };   // (w: the track; step: between its samples; ease: samples its height is averaged over, each way)
// the streets of a town, in shares of its half size: a cross, and a lane on either side of the main street
const STREETS = { town: [[-1, 0, 1, 0], [0, -1, 0, 1], [-.86, -.57, .86, -.57], [-.86, .57, .86, .57]], hamlet: [[-1, 0, 1, 0], [0, -1, 0, 1]] };
const BRIDGE = { least: 9.6, foot: 14.7, bank: 2.2 };   // (village/bridge: the narrowest half river it spans; from the river's edge to its ramps' feet; its ground over the water)
const AGAIN = 5000;                    // m from the home before a monument may come a second time
const FADE = 110;                      // m at most over which a place's level gives way to the land's
const BANK = 5;                        // m of a channel's sloping bank
const IDX = 64;                        // m: the road index's squares

const hash = (i, j, s) => { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(s, 2246822519); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// smooth value noise, -1..1
function noise(x, z, s) {
  const i = Math.floor(x), j = Math.floor(z), a = x - i, b = z - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b);
  return 2 * lerp(lerp(hash(i, j, s), hash(i + 1, j, s), u), lerp(hash(i, j + 1, s), hash(i + 1, j + 1, s), u), v) - 1;
}
const fbm = (x, z, s, n) => { let v = 0, a = .5; for (let k = 0; k < n; k++) { v += a * noise(x, z, s + k); [x, z] = [x * 1.62 - z * 1.22 + 17.3, x * 1.22 + z * 1.62 - 9.1]; a *= .5; } return v; };   // (each octave turned ~37 degrees: no lattice to be seen)
const ridged = (x, z, s, n) => { let v = 0, a = .55, w = 1; for (let k = 0; k < n; k++) { const q = 1 - Math.abs(noise(x, z, s + k)); v += a * q * q * w; w = clamp(q * 1.6, 0, 1); [x, z] = [x * 1.68 - z * 1.26 + 5.7, x * 1.26 + z * 1.68 + 3.3]; a *= .5; } return v; };

// ---- WHAT THE HOME WORLD HANDS OVER: its border's heights, the river's two ends, the sea's coast, the highway's gates.
// ground: ground.js's; gates: [{ x, z }] where the home's roads cross the border; monuments: [{ key, w, d }] to be met
// out there, in no order (the seed shuffles them)
export function countryConfig({ R, seed, ground, sea = null, gates = [], monuments = [] }) {
  const n = Math.round(2 * R / EDGE_STEP), edge = new Float32Array(4 * n);   // (round the square: north side west to east, east, south, west)
  for (let k = 0; k < n; k++) {
    const t = -R + 2 * R * k / n;
    edge[k] = ground.groundH(t, -R); edge[n + k] = ground.groundH(R, t); edge[2 * n + k] = ground.groundH(-t, R); edge[3 * n + k] = ground.groundH(-R, -t);
  }
  const end = (x) => ({ z: ground.riverZ(x), level: ground.riverLevel(x), hw: ground.riverHW(x), slope: clamp((ground.riverZ(x) - ground.riverZ(x - Math.sign(x) * 24)) / 24, -.7, .7) });
  const coast = sea?.kind === "sea" ? { P0: sea.coast.P0, N: sea.coast.N, A: sea.plan.A, L: sea.plan.L, ph: sea.plan.ph, level: sea.level, depth: sea.plan.depth } : null;
  const river = ground.hasRiver ? { west: end(-R), east: coast ? null : end(R) } : null;
  return { R, seed, cell: Math.max(820, 2.3 * R), edge, river, coast, gates: gates.map((g) => ({ ...g, y: ground.groundH(g.x, g.z) })), monuments };
}

export function makeCountry(cfg) {
  const { R, seed, cell: C, edge, river, coast, gates, monuments } = cfg, n = edge.length / 4, NE = edge.length;

  // ---- THE BORDER: its heights, and the same smoothed wider and wider -- what is carried outward loses its detail as it goes
  const smoothed = [edge];
  for (const w of [6, 24, 90]) {
    const a = new Float32Array(NE), src = smoothed[0]; let s = 0;
    for (let k = -w; k <= w; k++) s += src[(k + NE) % NE];
    for (let k = 0; k < NE; k++) { a[k] = s / (2 * w + 1); s += src[(k + w + 1) % NE] - src[(k - w + NE) % NE]; }
    smoothed.push(a);
  }
  const FAR = [0, 20, 80, 240];
  const borderH = (x, z, d) => {   // (d: metres from the border)
    let qx = clamp(x, -R, R), qz = clamp(z, -R, R);
    if (qx === x && qz === z) { if (Math.abs(x) > Math.abs(z)) qx = Math.sign(x) * R; else qz = Math.sign(z || 1) * R; }   // (inside: the nearest side -- a tile's row of halo)
    const u = qz <= -R ? (qx + R) / (2 * R) * n : qx >= R ? n + (qz + R) / (2 * R) * n : qz >= R ? 2 * n + (R - qx) / (2 * R) * n : 3 * n + (R - qz) / (2 * R) * n;
    const k = Math.floor(u) % NE, m = (k + 1) % NE, f = u - Math.floor(u), at = (a) => a[k] + (a[m] - a[k]) * f;
    let q = 0; while (q < 2 && d > FAR[q + 1]) q++;
    return lerp(at(smoothed[q]), at(smoothed[q + 1]), smoothstep(FAR[q], FAR[q + 1], d));
  };
  const outside = (x, z) => Math.hypot(Math.max(0, Math.abs(x) - R), Math.max(0, Math.abs(z) - R));

  // ---- THE RIVER past either end: its middle's z, its level and half width at x
  const course = (x) => {
    const E = x < 0 ? river?.west : river?.east; if (!E) return null;
    const d = Math.max(0, Math.abs(x) - R), k = smoothstep(0, 420, d), s = seed % 97 + (x < 0 ? 0 : 50);
    return { z: E.z + E.slope * 90 * (1 - Math.exp(-d / 90)) + k * (105 * Math.sin(d / 310 + s) + 34 * Math.sin(d / 118 + 2 * s)) - 105 * k * Math.sin(s),
             level: E.level + (x < 0 ? .0012 : -.0012) * d, hw: E.hw + (8.5 - E.hw) * k };
  };
  const riverD = (x, z, c = course(x)) => { if (!c) return 1e9; const e = 6, a = course(x < 0 ? Math.min(-R, x - e) : Math.max(R, x + e)), sl = (a.z - c.z) / e; return Math.abs(z - c.z) / Math.hypot(1, clamp(sl, -2, 2)) - c.hw; };   // (metres from the bank; - in the water)
  const inland = (x) => Math.abs(x) > R;                       // (the river's two ends lie west and east of the square)

  // ---- THE COAST (sea.js seaShape's own line, carried on): + in the water
  const seaS = !coast ? () => -1e9 : (x, z) => {
    const { P0, N } = coast, u = -(x - P0[0]) * N[1] + (z - P0[1]) * N[0], v = (x - P0[0]) * N[0] + (z - P0[1]) * N[1];
    let c = 0, dc = 0; for (let k = 0; k < coast.A.length; k++) { c += coast.A[k] * Math.sin(u / coast.L[k] + coast.ph[k]); dc += coast.A[k] / coast.L[k] * Math.cos(u / coast.L[k] + coast.ph[k]); }
    return (v - c) / Math.sqrt(1 + .35 * dc * dc);
  };

  // ---- THE LAND ITSELF, before anything is built on it
  const ownH = (x, z) => {
    const far = Math.hypot(x, z), wild = smoothstep(1100, 3600, far) * smoothstep(-.12, .3, fbm(x / 3100, z / 3100, seed + 71, 2));
    const rolling = 5 + 15 * fbm(x / 900, z / 900, seed + 3, 2) + 13 * fbm(x / 330, z / 330, seed + 11, 3) * (.6 + .4 * noise(x / 1500, z / 1500, seed + 19)) + 1.1 * noise(x / 46, z / 46, seed + 23);
    return rolling + (wild > 0 ? wild * (300 * Math.pow(ridged(x / 1500, z / 1500, seed + 31, 5), 1.7) + 9 * fbm(x / 70, z / 70, seed + 41, 3)) : 0);
  };
  const wildH = (x, z) => {   // the land with its border and its waters
    const d = outside(x, z);
    let h = d < BLEND ? lerp(borderH(x, z, d), ownH(x, z), smooth01(d / BLEND)) : ownH(x, z);
    if (coast) {
      const s = seaS(x, z), k = smooth01(d / 60), S = coast.level;
      if (s > 0) h = lerp(h, S - Math.min(coast.depth, .25 + s * .07), k);
      else if (s > -200) h = lerp(h, S + .15 - s * .035 + (h - S) * smooth01(-s / 200), k * (1 - smooth01(-s / 200)));
    }
    const c = inland(x) && course(x);
    if (c) {
      const b = riverD(x, z, c);
      if (b > 0 && b < 260) h = lerp(h, lerp(c.level + .5 + Math.min(b, 60) * .03, h, smoothstep(0, 260, b)), smooth01(d / 90));   // (its low banks: none yet at the border, whose land is the home's)
    }
    return h;
  };

  // THE RIVER'S CHANNEL, cut last: into whatever stands there, a place's levelled ground and a road's shoulder too
  const channel = (x, z, h) => {
    const c = inland(x) && course(x); if (!c) return h;
    const b = riverD(x, z, c), d = outside(x, z);
    if (b < 0) return Math.min(h, c.level + .5 * smoothstep(-1.5, 0, b)) - 2.7 * smooth01(-b / BANK) * smooth01(d / 12 + .4);
    return b < 8 ? lerp(h, Math.max(h, c.level + .35), smooth01(d / 14)) : h;
  };

  // ---- THE PLACES. The eight cells round the home are dealt a fixed hand, so the first walk out always finds something;
  // farther out each cell draws its own. A monument is taken from the shuffled list by a number of the cell's own, near
  // ones first, so the nearest are all different.
  const HAND = ["monument", "town", "monument", "hamlet", "town", "monument", "lake", "town"];
  const order = (() => { const r = rng(seed * 101 + 7), a = monuments.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; })();
  const RING = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]];
  const turn = Math.floor(hash(1, 2, seed) * 8);
  const spiral = (i, j) => { const k = Math.max(Math.abs(i), Math.abs(j)), side = 2 * k; return (2 * k - 1) ** 2 + (j === -k ? i + k : i === k ? side + j + k : j === k ? 2 * side + k - i : 3 * side + k - j); };
  const kindOf = (i, j) => { const q = RING.findIndex(([a, b]) => a === i && b === j); if (q >= 0) return HAND[(q + turn) % 8]; const u = hash(i, j, seed + 5); return u < .27 ? "monument" : u < .55 ? "town" : u < .78 ? "hamlet" : u < .87 ? "lake" : null; };
  // how many monuments are nearer the home than this cell's, counted round and round (far out: any number) -- the next in the list
  const ranks = [];
  const rank = (i, j) => {
    const n = spiral(i, j); if (n > 4000) return Math.floor(hash(i, j, seed + 21) * 1e6);
    if (!ranks.length) { let c = 0; for (let k = 1, R = 32; k < R; k++) for (let q = -k; q < k; q++) for (const [a, b] of [[q, -k], [k, q], [-q, k], [-k, -q]]) ranks[spiral(a, b)] = kindOf(a, b) === "monument" ? 1 : 0; for (let q = 0; q < ranks.length; q++) { const v = ranks[q] ?? 0; ranks[q] = c; c += v; } }
    return ranks[n];
  };
  const places = new Map(), x0 = (p, u) => p.x + u * (p.hx + 3), z0 = (p, u) => p.z + u * (p.hz + 3);
  const place = (i, j) => {
    const key = i + "," + j; if (places.has(key)) return places.get(key);
    let p = null, kind = i || j ? kindOf(i, j) : null;
    if (kind) {
      let x = (i + (hash(i, j, seed + 6) - .5) * .36) * C, z = (j + (hash(i, j, seed + 7) - .5) * .36) * C;
      const m = kind === "monument" ? order[rank(i, j) % Math.max(1, order.length)] : null;
      if (m && rank(i, j) >= order.length && Math.max(Math.abs(i), Math.abs(j)) * C < AGAIN) return places.set(key, null), null;   // (all met already: no second one near)
      if (kind === "monument" && !m) kind = "town";
      const hx = m ? m.w / 2 + 6 : kind === "town" ? 74 : kind === "hamlet" ? 44 : 60 + 50 * hash(i, j, seed + 8), hz = m ? m.d / 2 + 6 : hx, r = Math.hypot(hx, hz) * .8;
      const c = inland(x) && course(x), keep = c ? c.hw + hz + 72 : 0;   // (room for a bridge's way down between)
      if (c && Math.abs(z - c.z) < keep) z = [-keep, keep].map((k) => c.z + k).sort((a, b) => Math.abs(a - z) - Math.abs(b - z)).find((q) => Math.abs(q - j * C) + hz + FADE < C) ?? NaN;   // (off the river, on the side it is on -- and no farther than near4 looks)
      if (z === z && outside(x, z) - Math.max(hx, hz) > 60 && seaS(x, z) < -(r + 40))
        p = { id: key, i, j, kind, x, z, hx, hz, seed: Math.floor(hash(i, j, seed + 9) * 1e9), ...(m ? { monument: m.key } : {}) };
      if (p) {   // (its level: the land's round it, averaged)
        let s = 0; for (let k = 0; k < 9; k++) s += wildH(x + (k % 3 - 1) * hx * .7, z + (Math.floor(k / 3) - 1) * hz * .7);
        p.y = s / 9; if (c) p.y = clamp(p.y, c.level + 1.2, c.level + 2 + Math.max(0, Math.abs(z - c.z) - c.hw - hz) * .1);   // (over the flood, and no higher than a road climbs to it from the bank)
        if (coast) p.y = Math.max(p.y, coast.level + 1.2);
        if (kind === "lake") { p.level = p.y - .5; p.wig = [hash(i, j, seed + 12) * TAU, hash(i, j, seed + 13) * TAU]; }
      }
    }
    if (p) p.streets = STREETS[p.kind]?.map(([ax, az, bx, bz]) => [[x0(p, ax), z0(p, az)], [x0(p, bx), z0(p, bz)]]) ?? [];
    places.set(key, p); return p;
  };
  // the places whose ground reaches (x, z): of the four nearest cells
  const near4 = (x, z) => { const i = Math.floor(x / C), j = Math.floor(z / C); return [place(i, j), place(i + 1, j), place(i, j + 1), place(i + 1, j + 1)]; };
  const lakeS = (p, x, z) => { const a = Math.atan2(z - p.z, x - p.x); return p.hx * (.82 + .13 * Math.sin(2 * a + p.wig[0]) + .05 * Math.sin(5 * a + p.wig[1])) - Math.hypot(x - p.x, z - p.z); };   // (+ in the water)
  const naturalH = (x, z) => {
    let h = wildH(x, z);
    for (const p of near4(x, z)) {
      if (!p) continue;
      const fade = Math.max(50, Math.min(FADE, p.hx)), dx = Math.max(0, Math.abs(x - p.x) - p.hx), dz = Math.max(0, Math.abs(z - p.z) - p.hz);
      if (dx > fade || dz > fade) continue;
      h = lerp(p.y, h, smooth01(Math.hypot(dx, dz) / fade));
      if (p.kind === "lake") { const s = lakeS(p, x, z); if (s > 0) h -= Math.min(6, .5 + s * .16) * smooth01(s / 4); }
    }
    return channel(x, z, h);
  };

  // ---- THE ROADS: a place to its neighbours east and south, and the home's gates to the place that way
  const dryAt = (x, z) => waterSD(x, z) > 5;
  // a gently curved way from a to b, leaving a along its `dir` and coming to b against b's (their ways out)
  const bend = (a, b, h) => {
    const L = Math.hypot(b.x - a.x, b.z - a.z), m = Math.max(2, Math.round(L / ROAD.step)), o = (h - .5) * 2 * ROAD.bend * L, nx = -(b.z - a.z) / L, nz = (b.x - a.x) / L;
    return Array.from({ length: m + 1 }, (_, k) => { const t = k / m, s = Math.sin(Math.PI * t) ** 2 * o, u = 1 - t, q = Math.min(L * .4, 140), w = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t];
      return [w[0] * a.x + w[1] * (a.x + a.dir[0] * q) + w[2] * (b.x + b.dir[0] * q) + w[3] * b.x + nx * s, w[0] * a.z + w[1] * (a.z + a.dir[1] * q) + w[2] * (b.z + b.dir[1] * q) + w[3] * b.z + nz * s]; });
  };
  const side = (p, q, river = false) => {   // where a road to q leaves p: the middle of the side of its ground that faces q (over the river: that faces it, north or south)
    if (!p.kind) return { ...p, dir: Math.abs(p.x) > Math.abs(p.z) ? [Math.sign(p.x), 0] : [0, Math.sign(p.z)] };   // (a gate: straight out)
    const dx = q.x - p.x, dz = q.z - p.z; if (p.kind !== "lake") return !river && Math.abs(dx) * p.hz > Math.abs(dz) * p.hx ? { x: p.x + Math.sign(dx) * (p.hx + 3), z: p.z, dir: [Math.sign(dx), 0] } : { x: p.x, z: p.z + Math.sign(dz) * (p.hz + 3), dir: [0, Math.sign(dz)] };
    const l = Math.hypot(dx, dz), a = p.hx * 1.12; return { x: p.x + dx / l * a, z: p.z + dz / l * a, dir: [dx / l, dz / l] };
  };
  // the heights along a way: the land's, averaged so it neither jolts nor climbs like a goat path; its ends at the heights given
  const graded = (pts, y0, y1) => {
    const raw = pts.map(([x, z]) => naturalH(x, z)), L = raw.length - 1, ends = Math.min(6, raw.length >> 1);
    const y = raw.map((_, k) => { let s = 0, c = 0; for (let q = -ROAD.ease; q <= ROAD.ease; q++) { const v = raw[k + q]; if (v !== undefined) { s += v; c++; } } return s / c; });
    for (let k = 0; k < ends; k++) { const t = k / ends; y[k] = lerp(y0 ?? raw[0], y[k], t); y[L - k] = lerp(y1 ?? raw[L], y[L - k], t); }
    return pts.map(([x, z], k) => [x, z, y[k]]);
  };
  const clear = (pts) => pts.every(([x, z]) => (dryAt(x, z) || outside(x, z) < 20) && (outside(x, z) > 0 || Math.max(Math.abs(x), Math.abs(z)) > R - 1));
  const way = (a, b, h) => { for (const t of [h, 1 - h, .5, 0, 1]) { const pts = bend(a, b, t); if (clear(pts)) return pts; } return null; };   // (the bend that stays dry; none: no way)
  const roadMemo = new Map();
  // the road from a to b: [{ id, w, from, to, pts: [[x, z, y], ...], bridge? }] -- one stretch, or two with a bridge over the
  // river between them (village/bridge: it runs along z, its foot at the height of the bank, BRIDGE.bank over the water)
  const roadOf = (key, a, b, h) => {
    if (roadMemo.has(key)) return roadMemo.get(key);
    let A = side(a, b), B = side(b, a); const road = (id, pts, y0, y1) => ({ id, w: ROAD.w, from: a.id ?? "home", to: b.id ?? "home", pts: graded(pts, y0, y1) });
    let out = [];
    const cA = inland(a.x) && course(a.x), cB = inland(b.x) && course(b.x), sA = cA && Math.sign(a.z - cA.z), sB = cB && Math.sign(b.z - cB.z), over = cA && cB && sA !== sB && a.x * b.x > 0;
    if (!over) { const pts = way(A, B, h); if (pts) out = [road(key, pts, a.y, b.y)]; }
    else { A = side(a, { x: a.x, z: a.z - sA }, true); B = side(b, { x: b.x, z: b.z - sB }, true); }
    if (over) for (const t of [Math.abs(A.z - cA.z) < Math.abs(B.z - cB.z) ? 0 : 1, .5, .35, .65, .2, .8]) {   // (straight across from the place nearer the river, else between them)
      const x = lerp(A.x, B.x, t), c = course(x), up = A.z < c.z ? -1 : 1, half = Math.max(BRIDGE.least, c.hw), foot = half + BRIDGE.foot, near = half + 5, y = c.level + BRIDGE.bank;
      if (outside(x, c.z) < 40) continue;
      const p = way(A, { x, z: c.z + up * (foot + 12), dir: [0, up] }, h), q = way({ x, z: c.z - up * (foot + 12), dir: [0, -up] }, B, h); if (!p || !q) continue;
      const on = (s) => [foot + 6, foot, (foot + near) / 2, near].map((v) => [x, c.z + s * v]);
      const r1 = road(key, p, a.y, y), r2 = road(key + "+", q, y, b.y);
      r1.pts.push(...on(up).map((v) => [...v, y])); r2.pts.unshift(...on(-up).reverse().map((v) => [...v, y]));
      r1.bridge = { id: "bridge " + key, x, z: c.z, y, hw: half, bank: BRIDGE.bank };
      out = [r1, r2]; break;
    }
    roadMemo.set(key, out); return out;
  };
  // the roads that belong to a cell: to its east and its south neighbour; and its place's own streets
  const cellWays = (i, j) => {
    const p = place(i, j); if (!p) return [];
    return [[1, 0, 14], [0, 1, 15]].flatMap(([a, b, s]) => { const q = place(i + a, j + b); return q && hash(i, j, seed + s) < .82 ? roadOf(`${i},${j}>${a}`, p, q, hash(i, j, seed + s + 2)) : []; });
  };
  const streetsOf = (p) => (p?.streets ?? []).map(([a, b], k) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / ROAD.step); return { id: `${p.id}/${k}`, w: ROAD.w, from: p.id, to: p.id, pts: Array.from({ length: n + 1 }, (_, q) => [lerp(a[0], b[0], q / n), lerp(a[1], b[1], q / n), p.y]) }; });
  // where a road comes to a monument it goes on round its ground, its corners rounded, to the middle of the front (+z)
  const approaches = (p) => {
    if (!p?.monument) return [];
    const X = p.hx + 3, Z = p.hz + 3, c = Math.min(ROAD.corner, X / 2, Z / 2), round = (sx, sz) => [0, .25, .5, .75, 1].map((t) => { const a = t * Math.PI / 2; return [sx * (X - c + c * Math.cos(a)), sz * (Z - c + c * Math.sin(a))]; });   // (from the side sx to the side sz)
    const ends = [...cellWays(p.i, p.j), ...cellWays(p.i - 1, p.j), ...cellWays(p.i, p.j - 1), ...gateRoads()].flatMap((r) => [r.pts[0], r.pts.at(-1)]);
    const comes = (dx, dz) => ends.some((e) => Math.hypot(e[0] - p.x - dx, e[1] - p.z - dz) < 1), front = (sx) => [...round(sx, 1), [0, Z]];
    const north = comes(0, -Z), ways = [];
    if (comes(X, 0) || north) ways.push([...(north ? [[0, -Z], ...round(1, -1).reverse()] : []), [X, 0], ...front(1)]);
    if (comes(-X, 0)) ways.push([[-X, 0], ...front(-1)]);
    return ways.map((w, k) => ({ id: `${p.id}/${k}`, w: ROAD.w, from: p.id, to: p.id, pts: w.slice(1).reduce((out, b) => {
      const a = out.at(-1), n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / ROAD.step); for (let q = 1; q <= n; q++) out.push([lerp(a[0], b[0], q / n), lerp(a[1], b[1], q / n)]); return out; }, [w[0]]).map(([x, z]) => [p.x + x, p.z + z, p.y]) }));
  };
  const cellRoads = (i, j) => [...streetsOf(place(i, j)), ...approaches(place(i, j)), ...cellWays(i, j)];
  let atGates = null; const gateRoads = () => atGates ??= gates.flatMap((g, k) => {
    const [a, b] = Math.abs(g.x) > Math.abs(g.z) ? [Math.sign(g.x), 0] : [0, Math.sign(g.z)], tries = a ? [[a, 0], [a, -1], [a, 1]] : [[0, b], [-1, b], [1, b]];
    for (const [i, j] of tries) { const p = place(i, j), r = p ? roadOf(`gate${k}>${i},${j}`, g, p, .5) : []; if (r.length) return r; }
    return [];
  });
  // (indexed by squares of IDX metres, a cell's roads as that cell's surroundings are first asked about)
  const index = new Map(), indexed = new Set();
  const lay = (r) => { for (let k = 0; k + 1 < r.pts.length; k++) { const a = r.pts[k], b = r.pts[k + 1], m = r.w / 2 + ROAD.shoulder;
    for (let i = Math.floor((Math.min(a[0], b[0]) - m) / IDX); i <= Math.floor((Math.max(a[0], b[0]) + m) / IDX); i++) for (let j = Math.floor((Math.min(a[1], b[1]) - m) / IDX); j <= Math.floor((Math.max(a[1], b[1]) + m) / IDX); j++) {
      const key = i * 1000003 + j; let l = index.get(key); if (!l) index.set(key, l = []); l.push(r, k); } } };
  const indexAt = (x, z) => {
    const i0 = Math.round(x / C), j0 = Math.round(z / C), key = i0 + "," + j0; if (indexed.has(key)) return;
    indexed.add(key);
    if (!index.size && !indexed.has("gates")) { indexed.add("gates"); gateRoads().forEach(lay); }
    for (let i = i0 - 2; i <= i0 + 1; i++) for (let j = j0 - 2; j <= j0 + 1; j++) { const k = "c" + i + "," + j; if (!indexed.has(k)) { indexed.add(k); cellRoads(i, j).forEach(lay); } }
  };
  const roadAt = (x, z) => {   // the nearest road: its height there and how far beyond its edge (- on it), or null
    indexAt(x, z);
    const l = index.get(Math.floor(x / IDX) * 1000003 + Math.floor(z / IDX)); if (!l) return null;
    let best = null;
    for (let q = 0; q < l.length; q += 2) {
      const r = l[q], a = r.pts[l[q + 1]], b = r.pts[l[q + 1] + 1], dx = b[0] - a[0], dz = b[1] - a[1], t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1e-9), 0, 1);
      const d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) - r.w / 2;
      if (!best || d < best.d) best = { d, y: a[2] + (b[2] - a[2]) * t };
    }
    return best;
  };

  // ---- WHAT THE WORLD ASKS
  const groundH = (x, z) => {
    const g = naturalH(x, z), r = roadAt(x, z);
    return !r || r.d >= ROAD.shoulder || (r.d > 0 && inland(x) && riverD(x, z) < 0) ? g : r.d <= 0 ? r.y : lerp(g, lerp(r.y, g, smooth01(r.d / ROAD.shoulder)), smooth01(outside(x, z) / 8));   // (none at the border: the home's ground is not levelled there)
  };
  // the nearest water: metres to it (- in it), its level, what it is (null: none within reach)
  const waterNear = (x, z) => {
    let best = null; const take = (sd, level, kind) => { if (!best || sd < best.sd) best = { sd, level, kind }; };
    if (inland(x)) { const c = course(x); if (c) take(riverD(x, z, c), c.level, "river"); }
    if (coast) take(-seaS(x, z), coast.level, "sea");
    for (const p of near4(x, z)) if (p?.kind === "lake") take(-lakeS(p, x, z), p.level, "lake");
    return best;
  };
  function waterSD(x, z) { return waterNear(x, z)?.sd ?? 1e9; }
  const waterY = (x, z) => { const w = waterNear(x, z); return w && w.sd < 1 ? w.level : -Infinity; };
  // how wooded: 0 open .. 1 deep in a forest (never on a place, a road, in the water, up on the rock)
  const wooded = (x, z, h = groundH(x, z)) => {
    let k = smoothstep(.02, .2, fbm(x / 420, z / 420, seed + 51, 3)) * smoothstep(150, 95, h);
    if (k <= 0) return 0;
    for (const p of near4(x, z)) if (p) k *= smoothstep(10, 60, Math.max(Math.abs(x - p.x) - p.hx, Math.abs(z - p.z) - p.hz));
    const r = k > 0 && roadAt(x, z); if (r && r.d < 6) return 0;
    return k > 0 && waterSD(x, z) < 6 ? 0 : k;
  };
  const placesIn = (x0, z0, x1, z1) => { const out = []; for (let i = Math.floor(x0 / C) - 1; i <= Math.ceil(x1 / C) + 1; i++) for (let j = Math.floor(z0 / C) - 1; j <= Math.ceil(z1 / C) + 1; j++) { const p = place(i, j); if (p && p.x + p.hx > x0 && p.x - p.hx < x1 && p.z + p.hz > z0 && p.z - p.hz < z1) out.push(p); } return out; };
  // the bridges its roads cross the river by: { id, x, z, y (its feet), hw (half the river), bank (y over the water) }
  const bridgesIn = (x0, z0, x1, z1) => { const out = [...gateRoads()]; for (let i = Math.floor(x0 / C) - 1; i <= Math.ceil(x1 / C); i++) for (let j = -2; j <= 1; j++) out.push(...cellWays(i, j)); return out.map((r) => r.bridge).filter((b) => b && b.x > x0 && b.x < x1 && b.z > z0 && b.z < z1); };   // (the river keeps to the cells about z 0)
  const roadsIn = (x0, z0, x1, z1) => { const out = new Set(); for (let x = x0; x <= x1 + IDX; x += IDX) for (let z = z0; z <= z1 + IDX; z += IDX) { indexAt(x, z); const l = index.get(Math.floor(x / IDX) * 1000003 + Math.floor(z / IDX)); if (l) for (let q = 0; q < l.length; q += 2) out.add(l[q]); } return [...out]; };
  return { R, cell: C, cfg, home: (x, z) => Math.abs(x) <= R && Math.abs(z) <= R, outside, groundH, naturalH, waterNear, waterY, waterSD, roadAt, wooded, place, placesIn, roadsIn, bridgesIn, course };
}
