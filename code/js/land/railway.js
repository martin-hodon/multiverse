// THE BRANCH LINE (2026-12-31): a railway laid across the open land between two stations -- the town's, as near its gate as a
// platform fits, and another as far along as the land lets a line go. Planned before the ground is built, which is cut along it
// (paths.js planRoads `rail`): the line keeps off the water, the sites and the streets' ground, crosses a lane where it must
// (a level crossing), and never bends tighter than RAIL.radius nor climbs steeper than RAIL.grade.
//
//   planRailway({ busy, ways, ground, wet, R, near }) -> null, or
//     { w, shoulder, samples: [[x, z, distance, y, how wide its banks run out], ...], length, stations: [{ x, z, y, yaw, s, end }] }
//   busy: rectangles [x0, z0, x1, z1] nothing may enter; ways: those of the lanes, which may be crossed at a price;
//   ground(x, z), wet(x, z): the land's height and its distance from water; R the land's radius; near: the point the town
//   station keeps close to. A station: the middle of its straight, `yaw` the frame (its platform on local +z, the track along x).
//   lineAt(line, s) -> { x, y, z, h, pitch }: the line at s metres, h its heading (forward = (cos h, -sin h))
//
// THE SEARCH is over (place, heading): from the station's end the line grows by STEP metres at a time, straight on or bent one
// of TURNS headings either way -- the arc of the least radius -- each place and heading reached the cheapest way (Dijkstra).

export const RAIL = { w: 3.4, top: .2, radius: 71, grade: .04, straight: 92, platform: [-4, 15], least: 240, most: 1100, shoulder: 8, deep: 8, batter: 1.7 };
const CELL = 4, NODE = 8, TURNS = 32, STEP = RAIL.radius * 2 * Math.PI / TURNS, SIDE = 5.5, LEDGE = 13, APART = 26;   // (the masks' cell; the search's; headings; m a step; free ground either side of the middle; where a cliff beside it is looked for; how near it may come to itself)
const COST = { earth: .1, bend: .12, lane: 30 };   // (the earth moved: per metre of line and square metre of its depth; a bend's share of its step; a lane crossed, in metres)

const dirOf = (k) => { const a = k * 2 * Math.PI / TURNS; return [Math.cos(a), -Math.sin(a)]; };

// what may not be entered (1) and what is crossed at a price (2), on a grid
function maskOf({ busy, ways, wet, R }) {
  const n = Math.ceil(2 * R / CELL), M = new Uint8Array(n * n), at = (v) => Math.max(0, Math.min(n - 1, Math.floor((v + R) / CELL)));
  const paint = (list, m, v) => { for (const [x0, z0, x1, z1] of list) for (let j = at(z0 - m); j <= at(z1 + m); j++) for (let i = at(x0 - m); i <= at(x1 + m); i++) M[j * n + i] = v; };
  paint(ways, 0, 2); paint(busy, SIDE, 1);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i + .5) * CELL - R, z = (j + .5) * CELL - R; if (Math.hypot(x, z) > R - SIDE || wet(x, z) < SIDE + 2) M[j * n + i] = 1; }
  return (x, z) => (Math.abs(x) >= R || Math.abs(z) >= R ? 1 : M[at(z) * n + at(x)]);
}

// a station's ground: its straight from (x, z) along heading k, its platform and house on side `sd` -> its level, or null
function plotAt(land, x, z, k, sd) {
  const [ux, uz] = dirOf(k), [vx, vz] = [-uz * sd, ux * sd]; let lo = 1e9, hi = -1e9;
  for (let a = 0; a <= RAIL.straight; a += CELL) for (let b = RAIL.platform[0]; b <= RAIL.platform[1]; b += CELL) {
    const px = x + ux * a + vx * b, pz = z + uz * a + vz * b;
    if (land.mask(px, pz)) return null;
    const y = land.ground(px, pz); lo = Math.min(lo, y); hi = Math.max(hi, y);
    if (hi - lo > 6) return null;
  }
  return { y: (lo + hi) / 2, fall: hi - lo };
}

// the least heap, by cost
function heap() {
  const a = [];
  return {
    get size() { return a.length; },
    push(q) { let i = a.push(q) - 1; while (i) { const p = (i - 1) >> 1; if (a[p][0] <= q[0]) break; a[i] = a[p]; i = p; } a[i] = q; },
    pop() { const top = a[0], q = a.pop(); if (a.length) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= a.length) break; if (c + 1 < a.length && a[c + 1][0] < a[c][0]) c++; if (a[c][0] >= q[0]) break; a[i] = a[c]; i = c; } a[i] = q; } return top; },
  };
}

// every place the line can come to from (x, z) heading k at the height y: nodes { x, z, k, d (metres), y (its own level there:
// the ground's as near as the grade lets it come, never cut or banked deeper than RAIL.deep), cost, from }
function reach(land, x, z, k, y) {
  const n = Math.ceil(2 * land.R / NODE), key = (q) => (Math.floor((q.z + land.R) / NODE) * n + Math.floor((q.x + land.R) / NODE)) * TURNS + q.k;
  const done = new Map(), H = heap();
  H.push([0, { x, z, k, d: 0, y, cost: 0, from: null }]);
  while (H.size) {
    const q = H.pop()[1], id = key(q);
    if (done.has(id)) continue;
    done.set(id, q);
    if (q.d > RAIL.most) continue;
    for (const turn of [0, 1, -1]) {
      const [ux, uz] = dirOf(q.k + turn / 2), nx = q.x + ux * STEP, nz = q.z + uz * STEP, a = land.mask(q.x + ux * STEP / 2, q.z + uz * STEP / 2), b = land.mask(nx, nz);
      if (a === 1 || b === 1) continue;
      const nq = { x: nx, z: nz, k: (q.k + turn + TURNS) % TURNS, d: q.d + STEP, y: 0, from: q };
      if (done.has(key(nq))) continue;
      const lie = land.ground(nx, nz), rise = RAIL.grade * STEP; nq.y = Math.max(q.y - rise, Math.min(q.y + rise, lie));
      const deep = Math.abs(lie - nq.y); if (deep > RAIL.deep) continue;
      if ([-LEDGE, LEDGE].some((s) => Math.abs(land.ground(nx - uz * s, nz + ux * s) - nq.y) > RAIL.deep * 1.5)) continue;   // (not along a cliff's edge or foot)
      nq.cost = q.cost + STEP * (1 + COST.earth * deep * deep + (turn ? COST.bend : 0)) + (a === 2 || b === 2 ? COST.lane : 0);
      H.push([nq.cost, nq]);
    }
  }
  return [...done.values()];
}

// the far station: the reached place that gives the longest line for what it costs, with a straight and a platform's ground ahead
function farEnd(land, nodes, plotted, y0) {
  const worth = (q) => 1.6 * q.d - .6 * q.cost;
  for (const q of nodes.filter((q) => q.d >= RAIL.least && q.k % (TURNS / 4) === 0).sort((a, b) => worth(b) - worth(a)).slice(0, 4000)) {
    if (plotted.some(([x, z]) => Math.hypot(q.x - x, q.z - z) < 160)) continue;
    const [ux, uz] = dirOf(q.k), trail = []; for (let p = q.from?.from?.from; p; p = p.from) trail.push(p);
    const own = (x, z) => trail.some((p) => Math.hypot(p.x - x, p.z - z) < APART);
    if (trail.some((p) => trail.some((r) => p.d - r.d > 3 * APART && Math.hypot(p.x - r.x, p.z - r.z) < APART))) continue;   // (come back beside itself)
    for (const sd of [1, -1]) {
      const plot = plotAt(land, q.x, q.z, q.k, sd);
      if (plot && Math.abs(plot.y - y0) < RAIL.grade * .85 * (q.d - 20) && Math.abs(plot.y - q.y) < RAIL.deep && ![.25, .5, .75, 1].some((t) => own(q.x + ux * RAIL.straight * t, q.z + uz * RAIL.straight * t))) return { node: q, plot, sd, worth: worth(q) };
    }
  }
  return null;
}

// ---- the line from its bends: sampled, its corners eased, its heights graded
const resample = (P, step) => {
  const out = [[P[0][0], P[0][1], 0]]; let d = 0, next = step;
  for (let i = 1; i < P.length; i++) {
    const [ax, az] = P[i - 1], [bx, bz] = P[i], l = Math.hypot(bx - ax, bz - az);
    while (next <= d + l) { const t = (next - d) / l; out.push([ax + (bx - ax) * t, az + (bz - az) * t, next]); next += step; }
    d += l;
  }
  return out;
};
const blur = (V, r) => { const n = V.length; let A = V; for (let pass = 0; pass < 3; pass++) { const S = [0]; for (const v of A) S.push(S.at(-1) + v); A = A.map((_, i) => { const w = Math.min(r, i, n - 1 - i); return (S[i + w + 1] - S[i - w]) / (2 * w + 1); }); } return A; };   // (three box filters: a bell; the ends stay)

function graded(smp, ground, y0, y1) {
  const n = smp.length, L = smp[n - 1][2], step = L / (n - 1), flat = RAIL.straight + 4, most = RAIL.grade * step;
  const raw = smp.map(([x, z, d]) => (d < flat ? y0 : d > L - flat ? y1 : ground(x, z)));
  // never steeper than the grade: half way between the line that only cuts and the one that only fills, then smoothed
  const cut = raw.slice(), fill = raw.slice();
  for (let i = 1; i < n; i++) { cut[i] = Math.min(cut[i], cut[i - 1] + most); fill[i] = Math.max(fill[i], fill[i - 1] - most); }
  for (let i = n - 2; i >= 0; i--) { cut[i] = Math.min(cut[i], cut[i + 1] + most); fill[i] = Math.max(fill[i], fill[i + 1] - most); }
  // -- and never further from a station's height than the grade allows from its end
  const cone = (v, yS, d) => Math.max(yS - RAIL.grade * d, Math.min(yS + RAIL.grade * d, v));
  const y = blur(cut.map((v, i) => { const d = smp[i][2]; return cone(cone((v + fill[i]) / 2, y0, Math.max(0, d - flat)), y1, Math.max(0, L - flat - d)); }), Math.round(9 / step));
  // (each station's own straight dead level at its height, met over 40 m)
  const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  return smp.map(([x, z, d], i) => { const a = ease((d - RAIL.straight) / 40), b = ease((L - RAIL.straight - d) / 40); return [x, z, d, y0 + (y1 + (y[i] - y1) * b - y0) * a]; });
}

export function planRailway(world) {
  const land = { ...world, mask: maskOf(world) }, { R, near } = world, home = world.ground(...near), starts = [];
  for (let x = -R; x < R; x += NODE) for (let z = -R; z < R; z += NODE) for (const k of [0, TURNS / 4]) {
    const [ux, uz] = dirOf(k), far = Math.hypot(x + ux * RAIL.straight / 2 - near[0], z + uz * RAIL.straight / 2 - near[1]);
    if (land.mask(x, z) || far > R * .9) continue;
    starts.push([far + 6 * Math.abs(land.ground(x, z) - home), x, z, k]);   // (near the town, and not high over it)
  }
  let best = null; const tried = [];
  for (const [far, x, z, k] of starts.sort((a, b) => a[0] - b[0])) {
    if (best || tried.length >= 40) break;
    if (tried.some(([p, q, h]) => h === k && Math.hypot(p - x, q - z) < 24)) continue;   // (as good as the one beside it)
    const [tx, tz] = dirOf(k), facing = (sd) => sd * (-tz * (near[0] - x) + tx * (near[1] - z));   // (its street side toward the town, if it can)
    const sides = [1, -1].map((sd) => ({ sd, plot: plotAt(land, x, z, k, sd) })).filter((q) => q.plot).sort((a, b) => facing(b.sd) - facing(a.sd));
    if (!sides.length) continue;
    tried.push([x, z, k]);
    const [ux, uz] = dirOf(k), mid = [x + ux * RAIL.straight / 2, z + uz * RAIL.straight / 2];
    for (const back of [false, true]) {   // (leaving by either end)
      const a = back ? [x + ux * RAIL.straight, z + uz * RAIL.straight] : [x, z], k0 = back ? (k + TURNS / 2) % TURNS : k, [vx, vz] = dirOf(k0);
      const e = [a[0] + vx * RAIL.straight, a[1] + vz * RAIL.straight], end = farEnd(land, reach(land, e[0], e[1], k0, sides[0].plot.y), [mid], sides[0].plot.y);
      if (end && (!best || end.worth > best.worth)) best = { worth: end.worth, at: mid, a, k0, sd: sides[0].sd * (back ? -1 : 1), y: sides[0].plot.y, end };
    }
  }
  if (!best) return null;
  const nodes = []; for (let q = best.end.node; q; q = q.from) nodes.unshift([q.x, q.z]);
  const [ux, uz] = dirOf(best.end.node.k), last = nodes.at(-1), far = [last[0] + ux * RAIL.straight, last[1] + uz * RAIL.straight];
  const P = resample([best.a, ...nodes, far], 1.5), r = 6, xs = blur(P.map((q) => q[0]), r), zs = blur(P.map((q) => q[1]), r);
  const samples = graded(resample(xs.map((x, i) => [x, zs[i]]), 1.5), land.ground, best.y, best.end.plot.y), length = samples.at(-1)[2];
  // (a bank as wide as the cut is deep asks: the deepest within a few metres either way, so that its edge runs smooth)
  const wide = blur(samples.map(([x, z, , y]) => Math.max(RAIL.shoulder, RAIL.batter * Math.abs(land.ground(x, z) - y))), 6); samples.forEach((q, i) => q.push(wide[i]));
  const station = ([x, z], k, sd, y, s, end) => { const [vx, vz] = dirOf(k); return { x: x + vx * RAIL.straight / 2, z: z + vz * RAIL.straight / 2, y, yaw: ((sd > 0 ? k : k + TURNS / 2) * 360 / TURNS) % 360, s, end }; };
  return { w: RAIL.w, shoulder: Math.max(...wide), samples, length,
           stations: [station(best.a, best.k0, best.sd, best.y, RAIL.straight / 2, "town"), station(last, best.end.node.k, best.end.sd, best.end.plot.y, length - RAIL.straight / 2, "far")] };
}

export function lineAt({ samples, length }, s) {
  s = Math.max(0, Math.min(length - 1e-3, s));
  const step = samples[1][2], i = Math.min(samples.length - 2, Math.floor(s / step)), a = samples[i], b = samples[i + 1], t = (s - a[2]) / (b[2] - a[2]);
  return { x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, y: a[3] + (b[3] - a[3]) * t, h: Math.atan2(a[1] - b[1], b[0] - a[0]), pitch: Math.atan2(b[3] - a[3], b[2] - a[2]) };
}
