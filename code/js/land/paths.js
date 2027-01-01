// The path network: the lanes the carts and riders drive (arc-length
// samplers), the town's highway with its lane loop, every track of the
// world laid out and kept OUT OF THE WATER, and the one track mesh.
//
// index.html only hands over the world it needs (buildPathNetwork(world));
// everything about tracks -- their layout, the dry routing, the ribbons --
// lives here, once.
import * as THREE from "three";
import { wgslFn, uniform, uv, attribute, positionWorld, cameraPosition, float, vec3, renderGroup } from "three/tsl";
import { MASK_MODE, NOGRASS_LAYER, GROUND_SNOW } from "../plants/grass.js";
import { roundPlots, straightened } from "./detour.js";
import { valueNoise, landShade, WET, PUDDLE, puddleShade } from "../sky/cloudshadow.js";

// a closed lane: arc-length sampler over a polyline (wrapping), plus the
// arc length of each vertex (`cum`) so stops can be placed by vertex -- or an OPEN one (a way from here to there:
// past its ends it stays at them, and the heading at its end is the last leg's, not back toward its start)
export function laneFrom(lane, open = false) {
  const cum = [0];
  for (let i = 1; i < lane.length; i++) cum.push(cum[i - 1] + Math.hypot(lane[i][0] - lane[i - 1][0], lane[i][1] - lane[i - 1][1]));
  const total = cum[cum.length - 1];
  return { total, cum,
    at(s) {   // arc length (wrapping, or held at the ends) -> [x, z]
      s = open ? Math.max(0, Math.min(total, s)) : ((s % total) + total) % total;
      let lo = 0, hi = cum.length - 2;
      while (lo < hi) { const m = (lo + hi) >> 1; if (cum[m + 1] < s) lo = m + 1; else hi = m; }
      const t = (s - cum[lo]) / Math.max(1e-6, cum[lo + 1] - cum[lo]);
      return [lane[lo][0] + (lane[lo + 1][0] - lane[lo][0]) * t, lane[lo][1] + (lane[lo + 1][1] - lane[lo][1]) * t];
    },
    heading(s) {   // travel direction at arc length s, as a world yaw (where the lane doubles back, the way in)
      if (open) s = Math.max(.5, Math.min(total - .5, s));
      const a = this.at(s - .5);
      let b = this.at(s + .5);
      if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-3) b = this.at(s);
      return Math.atan2(-(b[1] - a[1]), b[0] - a[0]);
    } };
}

// ALONG A WAY (an open lane): o.s on by speed * dt -- where that is, which way it heads, and whether it has arrived
// (tag.js sending the children off the green, hideseek.js running to hide and back)
export function alongLane(o, lane, dt, speed) {
  o.s = Math.min(lane.total, (o.s ?? 0) + speed * dt);
  const [x, z] = lane.at(o.s);
  return [x, z, lane.heading(o.s), o.s >= lane.total];
}

// A wanderer's route, planned once instead of steering every tick: a loop of n waypoints inside its
// range f (a rectangle x0..x1 z0..z1, kept `margin` in from the edge, or the shaped range's own
// f.inside), each within `reach` of the one before, every leg checked every 2m to stay inside; closed
// back to the start when that leg is clear too, else walked back the way it came. The wanderer then
// only advances along it (laneFrom): no range tests, no terrain probes per step (see wanderStep).
export function wanderLoop(f, start, rng, { n = 10 } = {}) {
  const size = Math.min(f.x1 - f.x0, f.z1 - f.z0), margin = Math.min(3, size * .15), reach = Math.max(2, Math.min(30, size * .5));
  const ok = (x, z) => (f.inside ? f.inside(x, z) : x > f.x0 + margin && x < f.x1 - margin && z > f.z0 + margin && z < f.z1 - margin);
  const legOk = (a, b) => {
    const k = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2));
    for (let i = 1; i <= k; i++) if (!ok(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k)) return false;
    return true;
  };
  const pts = [start];
  for (let i = 1; i < n; i++) {
    const p = pts[pts.length - 1];
    for (let k = 0; k < 24; k++) {
      const a = rng() * Math.PI * 2, d = reach * (.3 + .7 * rng()), q = [p[0] + Math.cos(a) * d, p[1] + Math.sin(a) * d];
      if (ok(q[0], q[1]) && legOk(p, q)) { pts.push(q); break; }
    }
  }
  if (pts.length < 2) return [start, [start[0] + .3, start[1]], start];   // nowhere to go (a tiny pen): a step to and fro
  if (legOk(pts[pts.length - 1], start)) pts.push(start);
  else for (let i = pts.length - 2; i >= 0; i--) pts.push(pts[i]);
  return pts;
}

// A router over the whole network, for people walking from door to door: the
// dry lines (rt.path) as one graph -- every vertex a node, every segment an
// edge -- with each route's two ends tied to the nearest point of any other
// route within 3m (a spur meets the street mid-segment: the street is split
// there); `links` join what no drawn track does (the bridge deck between its
// ramp feet). route(a, b) -> [a, ...the shortest way's nodes..., b], from the
// node nearest a to the node nearest b (Dijkstra).
export function routeGraph(pathRoutes, links = []) {
  const nodes = [], adj = [];
  const node = ([x, z]) => { nodes.push([x, z]); adj.push([]); return nodes.length - 1; };
  const link = (i, j) => { const d = Math.hypot(nodes[i][0] - nodes[j][0], nodes[i][1] - nodes[j][1]); adj[i].push([j, d]); adj[j].push([i, d]); };
  const lines = pathRoutes.map((rt) => rt.path);
  const ties = [];
  lines.forEach((A, a) => [0, A.length - 1].forEach((ei) => {
    const [ex, ez] = A[ei];
    let best = null;
    lines.forEach((B, b) => {
      if (b === a) return;
      for (let k = 0; k + 1 < B.length; k++) {
        const [ax, az] = B[k], dx = B[k + 1][0] - ax, dz = B[k + 1][1] - az;
        const t = Math.max(0, Math.min(1, ((ex - ax) * dx + (ez - az) * dz) / (dx * dx + dz * dz || 1e-9)));
        const d = Math.hypot(ax + dx * t - ex, az + dz * t - ez);
        if (d < 3 && (!best || d < best.d)) best = { b, k, t, d, p: [ax + dx * t, az + dz * t] };
      }
    });
    if (best) ties.push({ a, ei, ...best });
  }));
  const ends = lines.map((L, li) => {   // each line's nodes in order, the tie points spliced in; its two end nodes
    const pts = L.map((p, k) => ({ k, t: 0, p }));
    for (const ti of ties) if (ti.b === li) pts.push({ k: ti.k, t: ti.t || 1e-6, p: ti.p, tie: ti });
    pts.sort((u, v) => u.k - v.k || u.t - v.t);
    const ids = pts.map((q) => { const id = node(q.p); if (q.tie) q.tie.node = id; return id; });
    for (let i = 0; i + 1 < ids.length; i++) link(ids[i], ids[i + 1]);
    return [ids[pts.findIndex((q) => q.k === 0 && !q.tie)], ids[pts.map((q) => q.k === L.length - 1 && !q.tie).lastIndexOf(true)]];
  });
  for (const ti of ties) link(ends[ti.a][ti.ei ? 1 : 0], ti.node);
  const nearestOf = (ids, [x, z]) => { let bi = ids[0], bd = Infinity; for (const i of ids) { const d = (nodes[i][0] - x) ** 2 + (nodes[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
  const all = nodes.map((_, i) => i);
  for (const [a, b] of links) link(nearestOf(all, a), nearestOf(all, b));
  // walkers join the network only where it is ONE: the largest connected part (a stray spur a dry-route
  // detour cut loose, a track that meets nothing, never swallows a walker into a dead end)
  const comp = new Int32Array(nodes.length).fill(-1), sizes = [];
  for (let s = 0; s < nodes.length; s++) if (comp[s] < 0) {
    const c = sizes.length, stack = [s]; comp[s] = c; sizes.push(0);
    while (stack.length) { const i = stack.pop(); sizes[c]++; for (const [j] of adj[i]) if (comp[j] < 0) { comp[j] = c; stack.push(j); } }
  }
  const mainC = sizes.indexOf(Math.max(...sizes)), main = all.filter((i) => comp[i] === mainC);
  const nearest = (p) => nearestOf(main, p);
  function route(a, b) {
    const s0 = nearest(a), s1 = nearest(b), n = nodes.length;
    const dist = new Float64Array(n).fill(Infinity), prev = new Int32Array(n).fill(-1), heap = [[0, s0]];
    dist[s0] = 0;
    while (heap.length) {   // a binary heap on distance
      const [d, i] = heap[0], last = heap.pop();
      if (heap.length) { heap[0] = last; for (let j = 0; ;) { const l = 2 * j + 1, r = l + 1; let m = j; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === j) break; [heap[j], heap[m]] = [heap[m], heap[j]]; j = m; } }
      if (d > dist[i]) continue;
      if (i === s1) break;
      for (const [j, w] of adj[i]) if (d + w < dist[j]) {
        dist[j] = d + w; prev[j] = i; heap.push([d + w, j]);
        for (let c = heap.length - 1; c > 0; ) { const p = (c - 1) >> 1; if (heap[p][0] <= heap[c][0]) break; [heap[p], heap[c]] = [heap[c], heap[p]]; c = p; }
      }
    }
    if (!Number.isFinite(dist[s1])) return [a, b];
    const way = [];
    for (let i = s1; i >= 0; i = prev[i]) { way.push(nodes[i]); if (i === s0) break; }
    return [a, ...way.reverse(), b];
  }
  // edges(): every edge as [[x, z], [x, z]] (checks: nothing may cross the water but the bridge link)
  const edges = () => adj.flatMap((es, i) => es.filter(([j]) => j > i).map(([j]) => [nodes[i], nodes[j]]));
  return { route, edges, nearest: (p) => nodes[nearest(p)], nodes: nodes.length, parts: sizes.length, main: main.length };
}

// world: { scene, town, BUILDINGS, frontZ, extent, hasLake, LAKE, waterSD (+ on land), riverZ, BASIN,
//          MILL, RIVERSIDE, quayZ, VILLAGE_X, TOWN (town.js: its streets), groundH }
// -> { pathRoutes (each { w, pts, path }: path is the dry line), highway (the carts' lane loop),
//      hwGeom (the highway's geometry), dryKeep, links (walkable joins no track draws: the bridge deck) }
// The cart track's surface, in WGSL: a ragged edge cut per pixel, rutted dirt with stone specks -- and, in the
// grass mask pass, the one value that says "a track is not grass" (only this shader knows where the track
// really is, which is why the mask draws it in its own material and not an override).
// WET ROADS (index.html sets these every frame): `wet` 0 dry .. 1 soaked -- rising while it rains, drying slowly after;
// the road darkens with it and PUDDLES spread in its hollows (the wheel ruts first, then the low patches), shining
// with the sky's colour (`sky`: the horizon's), the drops' rings on them while it still rains (`rain`: how many cells
// have one; `t` the clock) -- cloudshadow.js puddleShade, the square's and the farmyards' puddles too
export const ROAD_WET = { wet: WET, ...PUDDLE };
const HASH_T = wgslFn(`fn hashT(p: vec2<f32>) -> f32 { return fract(sin(dot(p, vec2<f32>(127.1, 311.7))) * 43758.5); }`);
// the worn verge: grass and dirt, or blown sand where the ground is bare
const VERGE = wgslFn(`
  fn vergeColour(wp: vec3<f32>, bare: f32) -> vec3<f32> {
    let n = smoothstep(0.3, 0.7, valueNoise2(wp.xz * 1.9 + 11.0));
    return mix(mix(vec3<f32>(0.36, 0.42, 0.2), vec3<f32>(0.46, 0.42, 0.26), n), mix(vec3<f32>(0.6, 0.47, 0.26), vec3<f32>(0.54, 0.42, 0.24), n), bare);
  }
`, [valueNoise]);
// THE SEALED SURFACES (a period with "roads": "asphalt"): a road 3 m wide or more is ASPHALT -- dark, a fine
// aggregate in it, patched, a white line along either edge (on a road 9 m wide, inside its parking strips), and down the middle a dashed one where it is wide enough
// for two lanes (4.8 m), a kerb of stone along it; a MOTOR ROAD (over 11 m) has a pavement of slabs outside its kerbs, WALK m
// wide, and parking strips inside them; both kerbs and edge lines are open where another road joins (`joint`: metres to its edge); a narrower way is PAVING, concrete slabs 0.6 m square with their joints. Wet: darker, a sheen of puddles in the low patches; snow: ploughed, white at the edges
const SEALED = wgslFn(`
  fn sealedFrag(uvc: vec2<f32>, wp: vec3<f32>, maskMode: f32, wet: f32, sky: vec3<f32>, t: f32, rain: f32, cam: vec3<f32>, snow: f32, w: f32, bare: f32, joint: f32) -> vec4<f32> {
    if (maskMode > 0.5) { return vec4<f32>(0.0, 0.0, 0.0, 0.5); }
    let m = abs(uvc.x) * w * 0.5;                     // metres from the middle
    let edge = w * 0.5 - m;                           // metres to the edge
    let open = smoothstep(0.7, 0.2, joint);           // (where another road joins: no kerb, no edge line)
    let verge = smoothstep(0.04, 0.0, edge) * (1.0 - open);
    var col: vec3<f32>;
    var hollow = 0.0;
    let walk = select(0.0, 1.6, w >= 11.0);                                              // (ROADS.walk)
    let road = edge - walk;                           // metres to the kerb's face
    if (w >= 3.0 && road > 0.0) {
      let g = hashT(floor(wp.xz * 23.0));
      col = vec3<f32>(0.2, 0.2, 0.21) * (0.85 + 0.3 * g);                                    // the aggregate
      let mend = smoothstep(0.62, 0.7, valueNoise2(wp.xz * 0.11 + 5.0));
      col = mix(col, vec3<f32>(0.15, 0.15, 0.16), mend * 0.8);                             // patched, darker
      col = col * (0.9 + 0.15 * valueNoise2(wp.xz * 0.35));
      let lineIn = select(0.4, w * 0.5 - 2.85 - walk, w >= 9.0);                                   // (a motor road's: between the lane and the parking strip)
      let side = smoothstep(0.03, 0.0, abs(road - lineIn) - 0.06) * (1.0 - open);            // the edge lines
      let dash = step(fract(uvc.y / 6.0), 0.5) * step(4.8, w) * smoothstep(0.03, 0.0, m - 0.06);   // the middle's dashes
      col = mix(col, vec3<f32>(0.86, 0.86, 0.82), max(side, dash) * 0.9);
      let kerb = smoothstep(0.17, 0.15, road) * (1.0 - open);
      col = mix(col, vec3<f32>(0.62, 0.61, 0.58) * (0.92 + 0.12 * hashT(vec2<f32>(floor(uvc.y), 5.0))) * (1.0 - 0.4 * smoothstep(0.03, 0.0, abs(fract(uvc.y) - 0.5) - 0.47)), kerb);
      col = col * (1.0 - 0.45 * smoothstep(0.06, 0.0, abs(road - 0.2)) * (1.0 - open));      // (the gutter in its shade)
      hollow = 0.12 * smoothstep(0.55, 0.75, valueNoise2(wp.xz * 0.2 + 17.0));
    } else {
      let q = fract(wp.xz / 0.6);
      let j = min(min(q.x, 1.0 - q.x), min(q.y, 1.0 - q.y));
      let slab = hashT(floor(wp.xz / 0.6));
      col = vec3<f32>(0.6, 0.59, 0.56) * (0.9 + 0.12 * slab) * (0.96 + 0.06 * hashT(floor(wp.xz * 19.0)));
      col = col * (1.0 - 0.35 * smoothstep(0.025, 0.0, j));                                // the joints
      hollow = 0.05 * smoothstep(0.7, 0.9, slab);
    }
    col = mix(col, vergeColour(wp, bare), verge);
    if (wet > 0.001) { col = col * (1.0 - 0.35 * wet); col = puddleShade(col, wp, hollow, 1.0 - verge, wet, sky, t, rain, cam); }
    if (snow > 0.001) {
      let cover = snow * mix(0.15, 1.0, smoothstep(w * 0.5 - 0.9, w * 0.5 - 0.2, m));            // ploughed: white at the edges
      col = mix(col, vec3<f32>(0.9, 0.92, 0.96), cover);
    }
    return vec4<f32>(col, 1.0);
  }
`, [HASH_T, valueNoise, puddleShade, VERGE]);
// THE RAILWAY'S BED: broken stone, darker between the rails where the engines drip, thinning into the grass at its edges
const BALLAST = wgslFn(`
  fn ballastFrag(uvc: vec2<f32>, wp: vec3<f32>, maskMode: f32, wet: f32, snow: f32, w: f32, bare: f32) -> vec4<f32> {
    if (maskMode > 0.5) { return vec4<f32>(0.0, 0.0, 0.0, 0.5); }
    let m = abs(uvc.x) * w * 0.5;
    let g = hashT(floor(wp.xz * 17.0)) * 0.6 + hashT(floor(wp.xz * 9.0 + 3.0)) * 0.4;
    var col = mix(vec3<f32>(0.4, 0.37, 0.34), vec3<f32>(0.62, 0.59, 0.55), g) * (0.9 + 0.15 * valueNoise2(wp.xz * 0.3));
    col = mix(col, vec3<f32>(0.3, 0.26, 0.22) * (0.75 + 0.5 * g), 0.55 * smoothstep(0.75, 0.45, m));
    let ragged = w * 0.5 - 0.12 - 0.3 * valueNoise2(wp.xz * 2.3);
    col = mix(col, vergeColour(wp, bare), smoothstep(ragged - 0.1, ragged + 0.1, m));
    col = mix(col * (1.0 - 0.3 * wet), vec3<f32>(0.9, 0.92, 0.96), snow * (0.45 + 0.5 * smoothstep(0.8, 1.5, m)));
    return vec4<f32>(col, 1.0);
  }
`, [HASH_T, valueNoise, VERGE]);
const trackFrag = wgslFn(`
  fn trackFrag(uvc: vec2<f32>, wp: vec3<f32>, maskMode: f32, wet: f32, sky: vec3<f32>, t: f32, rain: f32, cam: vec3<f32>, snow: f32, w: f32, sealed: f32, bare: f32, joint: f32) -> vec4<f32> {
    if (sealed > 1.5) { return ballastFrag(uvc, wp, maskMode, wet, snow, w, bare); }
    if (sealed > 0.5) { return sealedFrag(uvc, wp, maskMode, wet, sky, t, rain, cam, snow, w, bare, joint); }
    // ragged edges: the track width breathes along its length
    // (the road is cut into the terrain now: nothing under it to show through -- the ragged edge is painted, a worn
    //  verge of grass and dirt, not cut away)
    let edge = 0.78 + 0.2 * (hashT(floor(vec2<f32>(uvc.y * 0.7, 3.0))) - 0.5);
    let verge = smoothstep(edge - 0.06, edge + 0.06, abs(uvc.x));
    // .5: not grass, but flat enough for a stalk beside it to cross
    if (maskMode > 0.5) { return vec4<f32>(0.0, 0.0, 0.0, 0.5); }
    // (2026-12-03: the dirt's mottle in smooth noise and the stones round pebbles -- the cells' hashes read as a
    //  checkerboard of half-metre squares and square white specks)
    let n = valueNoise2(wp.xz * 1.6) * 0.65 + valueNoise2(wp.xz * 5.3 + 2.0) * 0.35;
    var col = mix(vec3<f32>(0.55, 0.45, 0.32), vec3<f32>(0.43, 0.35, 0.25), smoothstep(0.3, 0.7, n));
    col = col * (1.0 - 0.16 * smoothstep(0.14, 0.03, abs(abs(uvc.x) - 0.5)));   // wheel ruts
    let pc = floor(wp.xz * 4.7);
    let st = hashT(pc + 7.0);
    let po = vec2<f32>(hashT(pc + 13.0), hashT(pc + 29.0)) * 0.5 + 0.25;       // (the pebble's middle in its cell)
    let pr = length(fract(wp.xz * 4.7) - po);
    col = mix(col, vec3<f32>(0.6, 0.57, 0.51) * (0.9 + 0.2 * hashT(pc + 41.0)), step(0.93, st) * smoothstep(0.2, 0.12, pr) * 0.75);   // pebbles
    col = col * (0.93 + 0.11 * valueNoise2(wp.xz * 0.35 + 3.0));                // large-scale tone patches
    col = mix(col, vergeColour(wp, bare), verge * 0.85);
    if (wet > 0.001) {
      col = col * (1.0 - 0.3 * wet);   // soaked: darker
      // the puddles in its hollows, deepest along the ruts; none on the verge
      col = puddleShade(col, wp, 0.22 * smoothstep(0.16, 0.02, abs(abs(uvc.x) - 0.5)), 1.0 - verge, wet, sky, t, rain, cam);
    }
    if (snow > 0.001) {
      // SNOW (and frost) on it, as on the ground beside it (grass.js GROUND_SNOW): the verge white like the meadow, the
      // track itself trodden -- patchy, thinner the more it is driven on, the wheel ruts left brown
      let ruts = smoothstep(0.16, 0.04, abs(abs(uvc.x) - 0.5));
      let trod = smoothstep(0.35, 0.75, valueNoise2(wp.xz * 0.8 + 31.0)) * 0.55 + 0.25;
      let cover = snow * mix(trod * (1.0 - ruts * 0.85), 1.0, verge);
      let lum = dot(col, vec3<f32>(0.333));
      col = mix(col, min(vec3<f32>(1.0), vec3<f32>(0.9, 0.92, 0.96) * (0.55 + 0.9 * lum)), cover);
    }
    return vec4<f32>(col, 1.0);
  }
`, [HASH_T, valueNoise, puddleShade, VERGE, SEALED, BALLAST]);


// sealed: asphalt and paving; ballast: a railway's bed; bare: no grass grows here; joints: its geometry says where other roads join (roadJoint)
export function trackMaterial({ sealed = false, ballast = false, bare = false, joints = false } = {}) {
  const uMask = uniform(0).setGroup(renderGroup).onRenderUpdate(() => MASK_MODE.value);
  const mat = new THREE.MeshBasicNodeMaterial({ transparent: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });   // (roads overlapping at a junction: drawn over the ground they share points with)
  mat.blending = THREE.NoBlending;       // in the mask pass the channels are data; in the world it is opaque
  const out = trackFrag({ uvc: uv(), wp: positionWorld, maskMode: uMask, wet: ROAD_WET.wet, sky: ROAD_WET.sky, t: ROAD_WET.t, rain: ROAD_WET.rain, cam: cameraPosition, snow: GROUND_SNOW, w: attribute("roadW", "float"), sealed: float(ballast ? 2 : sealed ? 1 : 0), bare: float(bare ? 1 : 0), joint: joints ? attribute("roadJoint", "float") : float(9) });
  // (the clouds' shadows on it, as on the ground -- not in the mask pass, where the channels are data)
  mat.colorNode = out.xyz.mul(uMask.greaterThan(.5).select(vec3(1), landShade()));
  mat.opacityNode = out.w;
  return mat;
}

// THE ROADS PLANNED (2026-10-06) -- before the terrain is built, since the terrain is cut along them: every route laid
// out and kept dry (as before), then each SAMPLED every ~1.5 m with its SURFACE: its centreline's height following
// the natural ground along it (smoothed over ~6 m, so it does not ripple with every hump), pinned where it meets a
// wider road already laid (a spur arrives at the street's own height), and LEVEL ACROSS -- both edges at the centre's
// height. The edges are split wherever they cross the terrain's lattice lines (`lattice`: { origin, cell }), and the
// road between two samples is one convex piece [[x, y, z], ...] -- the very points the terrain is cut along
// (terrain_data.js) and the road mesh is made of (buildPathNetwork), so the two share them.
// (a route: { to?: "row" | "gate" | "monument" | "meadow" | "lake", loop?, w, pts: its bends, path: closely sampled })
// -> { routes, highway, hwGeom, dryKeep, links, surfaces ([{ w, pts: [[x, z, y], ...] }]: ground.js's roads), pieces }
//
// THE ROADS OF AN AGE (`world.motor`: a period of sealed roads): the highway a carriageway with parking strips and pavements,
// its turning loops roundabouts, its gates and the freight road two lanes wide, and a road to every yard and works out in the
// open land (`world.access`: { x, z, hx, hz, front? }, the ground it stands on, and where it is come to if not by any side)
export const ROADS = { walk: 1.6, carts: { row: 6, gate: 4, freight: 4, access: 3 }, motor: { row: 12.8, gate: 7, freight: 5, access: 5 }, reach: 190 };   // (walk: a pavement's breadth, inside the row's; reach: the longest road to a yard)
// `world.rail` (land/railway.js): the line, laid first: the ways that meet it go over it at the rails' height -> `crossings`
// [{ x, z, y, yaw (the way's), w, s (along the line) }]
export function planRoads(world) {
  const { town, BUILDINGS, frontZ, extent, hasLake, LAKE, waterSD, riverZ, BASIN, MILL, RIVERSIDE, quayZ, VILLAGE_X, TOWN, naturalH, lattice } = world;
  const pathRoutes = [], links = [], gates = [], crossings = [], RW = world.motor ? ROADS.motor : ROADS.carts, rail = world.rail ?? null;
  let highway = null, hwGeom = null;
  // medieval tracks: packed-earth ribbons draped over the terrain, with wheel
  // ruts, stone specks and ragged grassy edges -- one merged mesh, one call.
  // The town's spine is a 6m HIGHWAY (a Roman via: two 3.5m-spaced lanes,
  // right-hand traffic) running the whole facade line, ending in a 9m-radius
  // turning loop past the last building at each end so wagons never have to
  // reverse -- `highway` is the closed lane loop the carts drive.
  // No track runs through the lake or the river. A route is densified; where
  // it would enter the water it follows the SHORE instead -- the contour at
  // the track's half width plus a margin from open water -- from the last dry
  // point before the water to the first dry point after it, whichever way
  // round is shorter, and rejoins its own line as soon as the straight way
  // there is dry. A route that starts or ends in the water just has those
  // points pushed ashore. Only the bridge's own approaches may come to the
  // water (`dryKeep`: points whose surroundings are left as laid). Riders
  // ride the corrected line too (route.path).
  const dryKeep = [];
  const shore = (w) => w / 2 + .8;   // (how far off open water a way's middle keeps)
  const kept = (q) => dryKeep.some(([kx, kz]) => Math.hypot(q[0] - kx, q[1] - kz) < 6);
  const isWet = (q, w, slack = 0) => !kept(q) && waterSD(q[0], q[1]) < shore(w) - slack;
  const dryLine = (a, b, w, slack) => { const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]))); for (let k = 1; k < n; k++) if (isWet([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n], w, slack)) return false; return true; };
  function dryRoute(pts, w) {
    const need = shore(w), e = .5;
    const wet = (q) => isWet(q, w);
    const grad = (q) => { const gx = waterSD(q[0] + e, q[1]) - waterSD(q[0] - e, q[1]), gz = waterSD(q[0], q[1] + e) - waterSD(q[0], q[1] - e), l = Math.hypot(gx, gz) || 1; return [gx / l, gz / l]; };
    const toContour = (q) => { for (let i = 0; i < 8; i++) { const d = waterSD(q[0], q[1]); if (Math.abs(d - need) < .05) break; const g = grad(q); q[0] += g[0] * (need - d); q[1] += g[1] * (need - d); } return q; };
    const pushOut = (q) => { if (!kept(q) && waterSD(q[0], q[1]) < need) toContour(q); return q; };
    const shoreWalk = (E, X) => {   // along the contour from E toward X, both ways round; the shorter arrival wins
      let best = null;
      for (const side of [1, -1]) {
        const way = [];
        let q = toContour([E[0], E[1]]);
        for (let i = 0; i < 700 && (!best || way.length < best.length); i++) {
          if (dryLine(q, X, w)) { if (!best || way.length < best.length) best = way.slice(); break; }
          const g = grad(q);
          q = toContour([q[0] - g[1] * side * 1.5, q[1] + g[0] * side * 1.5]);
          way.push([q[0], q[1]]);
        }
      }
      return best;
    };
    const out = [];
    for (let i = 0; i + 1 < pts.length; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1], n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / 1.5));
      for (let k = i ? 1 : 0; k <= n; k++) out.push([ax + (bx - ax) * k / n, az + (bz - az) * k / n]);
    }
    const res = [];
    for (let i = 0; i < out.length; ) {
      if (!wet(out[i])) { res.push(out[i]); i++; continue; }
      let j = i;
      while (j < out.length && wet(out[j])) j++;
      const E = res[res.length - 1], X = out[j];
      const around = E && X ? shoreWalk(E, X) : null;
      if (around) res.push(...around);
      else for (let k = i; k < j; k++) res.push(pushOut([out[k][0], out[k][1]]));   // an end in the water: ashore
      i = j;
    }
    return res;
  }
  if (town.length) {
    const routes = pathRoutes;
    const roadZ = frontZ + 7;
    // (it reaches the meadow's path at x = 0 whatever the row -- one monument off to the side on a grown map)
    const xW = Math.min(-12, Math.min(...town.map((s) => s.x - BUILDINGS[s.key].footprint[0] / 2)) - 16);
    const xE = Math.max(12, Math.max(...town.map((s) => s.x + BUILDINGS[s.key].footprint[0] / 2)) + 16);
    const LR = 9, LANE = 1.75;
    const inner = world.motor ? LR + 2 : LR - 3, outer = world.motor ? LR + 2 : LR;   // (where a road ends at a turning loop: on its inside, a roundabout's at its outer kerb)
    routes.push({ to: "row", w: RW.row, pts: [[xW + inner, roadZ], [xE - inner, roadZ]] });
    // (out of the world: the highway runs on from its turning loops to the square's west and east sides, where the country's
    //  roads take it up -- country/land.js -- unless the sea is there)
    if (world.edge) for (const [mid, way] of [[xW, -1], [xE, 1]]) {
      const x1 = way * world.edge, x0 = way * Math.min(way * mid + outer, world.edge - 10);   // (a monument so wide that the loop lies at the border: from within the loop)
      if (way * mid > world.edge || waterSD(x1, roadZ) < 8) continue;
      routes.push({ to: "gate", w: RW.gate, pts: [[x0, roadZ], [x1, roadZ]] }); gates.push({ x: x1, z: roadZ });
    }
    for (const s of town) routes.push({ to: "monument", w: 1.5, pts: [[s.x, roadZ], [s.x, frontZ + .6]] });
    routes.push({ to: "meadow", w: 1.9, pts: [[0, roadZ], [3, roadZ + 12], [-2, roadZ + 24], [1, 6]] });
    if (hasLake) routes.push({ to: "lake", w: 1.5, pts: [[1, 6], [8, extent + 12], [LAKE.x, LAKE.z]] });   // through the C's opening to the lagoon heart
    const arc = (cx, t0, t1, n) => Array.from({ length: n + 1 }, (_, i) =>
      [cx + Math.cos(t0 + (t1 - t0) * i / n) * LR, roadZ + Math.sin(t0 + (t1 - t0) * i / n) * LR]);
    const LAND = RIVERSIDE.find((s) => s.key === "landing");
    if (LAND) routes.push({ w: RW.freight, pts: [[BASIN.x, roadZ], [BASIN.x, LAND.z - 8]] });   // the freight road: highway to the landing yard
    hwGeom = { roadZ, xW, xE, LR, LANE, arc };
    routes.push(...[xE, xW].map((x) => ({ loop: true, w: 6, pts: arc(x, 0, Math.PI * 2, 40) })));   // the turning loops
    if (MILL) {   // the riverside street: from the lake path west along the shore, then along the bank to the mill door
      const north = RIVERSIDE.filter((s) => !s.bank && !s.plot);
      const xE = Math.max(...north.map((s) => s.x + BUILDINGS[s.key].footprint[0] / 2)) + 12;
      const xM = MILL.x + BUILDINGS[MILL.key].footprint[0] / 2 + 1.5;
      const quay = [];
      for (let x = xE; x > xM; x -= 6) quay.push([x, quayZ(x)]);
      routes.push({ w: 1.5, pts: [[8, extent + 12], [-40, extent + 26], [xE + 20, quayZ(xE) - 22], ...quay, [xM, MILL.z]] });
      if (VILLAGE_X !== null) {   // the bridge road: quay -> round the landing yard -> north ramp; the deck to the town's own streets
        const xb = VILLAGE_X, BR = BUILDINGS.bridge, LAND = RIVERSIDE.find((s) => s.key === "landing"), lfp = BUILDINGS.landing.footprint;
        const xe = LAND.x + lfp[0] / 2 + 2, xw = LAND.x - lfp[0] / 2 - 2, zN = LAND.z - lfp[1] / 2 - 2;
        const footN = riverZ(xb) - BR.halfL - BR.ramp;   // the north ramp's foot: the road must arrive there from beyond it, not run in under the ramp
        dryKeep.push([xb, footN], [xb, riverZ(xb) + BR.halfL + BR.ramp]);   // the bridge's ramp feet: the only place a track meets the water
        links.push([[xb, footN + .5], [xb, riverZ(xb) + BR.halfL + BR.ramp]]);   // ...and the deck between them joins the two roads for walkers
        routes.push({ w: 2.2, pts: [[xM, quayZ(xM)], [xe, quayZ(xe)], [xe, zN], [xw, zN], [xw, Math.min(quayZ(xw), footN - 4)], [xb + 6, footN - 3], [xb, footN - 2], [xb, footN + .5]] });
        // THE TOWN'S STREETS (town.js): gate to gate, the bridge to the south gate, the lanes, every door's spur, the farm tracks
        for (const rt of TOWN?.routes ?? []) routes.push({ w: rt.w, pts: rt.pts.map((q) => q.slice()) });
      }
    }
    {   // the lane loop: eastbound on the south lane, round the east loop, back west, round the west loop
      const a0 = Math.asin(LANE / LR), xc = Math.sqrt(LR * LR - LANE * LANE);
      const lane = [[xW + xc, roadZ + LANE], [xE - xc, roadZ + LANE],
                    ...arc(xE, Math.PI - a0, -(Math.PI - a0), 48).slice(1, -1),
                    [xE - xc, roadZ - LANE], [xW + xc, roadZ - LANE],
                    ...arc(xW, -a0, -(2 * Math.PI - a0), 48).slice(1, -1)];
      lane.push(lane[0]);
      highway = laneFrom(lane);
      hwGeom.xc = xc; hwGeom.a0 = a0;
    }
    // (world.extra: streets planned elsewhere -- a sea port's, from the quay up to the town's streets: harbour.js)
    for (const rt of world.extra ?? []) routes.push({ w: rt.w, pts: rt.pts.map((q) => q.slice()) });
    // (round the plots by the river: the farms, the mill, the mine -- the town's houses and walls, on its `bank`, have streets of their own)
    const plots = RIVERSIDE.filter((q) => !q.bank).map((q) => {
      const [w, d] = BUILDINGS[q.key].footprint;   // (not its `extent`: a mine's counts the galleries under the ground)
      return [q.x - w / 2, q.z - d / 2, q.x + w / 2, q.z + d / 2];
    });
    for (const q of world.access ?? []) { const pts = accessTo(q, routes, [...plots, ...town.map((s) => { const [w, d] = BUILDINGS[s.key].footprint; return [s.x - w / 2, frontZ - d, s.x + w / 2, frontZ]; })]); if (pts) routes.push({ to: "yard", w: RW.access, pts }); }
    for (const rt of routes) {
      rt.path = roundPlots(dryRoute(rt.pts, rt.w), plots, { clear: rt.w / 2 + .3, dry: (a, b) => dryLine(a, b, rt.w, .3) });
      if (!rt.loop) rt.pts = straightened(rt.path);   // (its bends as laid: for the hedges, the map, the riders)
    }
  }
  // a corner at b from a to c taken round, `r` m before it to `r` after
  function rounded(a, b, c, r) {
    const to = (p) => { const l = Math.hypot(p[0] - b[0], p[1] - b[1]) || 1, k = Math.min(r, l / 2) / l; return [b[0] + (p[0] - b[0]) * k, b[1] + (p[1] - b[1]) * k]; }, u = to(a), v = to(c);
    return [0, .2, .4, .6, .8, 1].map((t) => [0, 1].map((i) => (1 - t) ** 2 * u[i] + 2 * t * (1 - t) * b[i] + t * t * v[i]));
  }
  // the road to a yard: from the middle of one of its sides straight to the nearest road that carts drive, over dry land
  // and past every plot
  function accessTo(q, routes, plots) {
    let best = null;
    const over = (a, b) => plots.some(([x0, z0, x1, z1]) => { for (let t = .04; t < 1; t += .04) { const x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t; if (x > x0 && x < x1 && z > z0 && z < z1 && Math.hypot(x - a[0], z - a[1]) > 1) return true; } return false; });
    for (const e of q.front ? [q.front] : [[q.x - q.hx, q.z], [q.x + q.hx, q.z], [q.x, q.z - q.hz], [q.x, q.z + q.hz]]) for (const rt of routes) {
      if (rt.w < 3 || rt.loop) continue;
      for (let i = 0; i + 1 < rt.pts.length; i++) {
        const [a, b] = [rt.pts[i], rt.pts[i + 1]], dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((e[0] - a[0]) * dx + (e[1] - a[1]) * dz) / (dx * dx + dz * dz || 1)));
        const p = [a[0] + dx * t, a[1] + dz * t], d = Math.hypot(p[0] - e[0], p[1] - e[1]), n = [Math.sign(Math.round(e[0] - q.x)), Math.sign(Math.round(e[1] - q.z))];
        if (d < 4 || d > (best?.d ?? ROADS.reach)) continue;
        // (out of its own side: straight, or -- where it is come to by one side only -- round from a stretch before it)
        const ahead = (p[0] - e[0]) * n[0] + (p[1] - e[1]) * n[1] > 0, f = q.front ? [e[0] + n[0] * 9, e[1] + n[1] * 9] : e;
        if (!ahead && !q.front) continue;
        const own = ([x, z]) => Math.abs(x - q.x) < q.hx + 3 && Math.abs(z - q.z) < q.hz + 3;
        if (q.front && [.1, .2, .3, .5, .7, .9].some((t) => own([f[0] + (p[0] - f[0]) * t, f[1] + (p[1] - f[1]) * t]))) continue;
        if (dryLine(f, p, RW.access, 0) && !over(f, p)) best = { d, pts: q.front ? [e, ...rounded(e, f, p, 7), p] : [e, p] };
      }
    }
    return best?.pts;
  }
  // ---- the surfaces: samples, heights, edges, pieces
  const surfaces = [], pieces = [];
  const order = pathRoutes.map((_, k) => k).sort((a, b) => pathRoutes[b].w - pathRoutes[a].w);   // (the widest first: the others are pinned to them)
  const laid = [];   // { w, smp, rail? } of the roads already laid, for the pinning -- and by squares of LG metres: the pieces near each
  const LG = 8, squares = new Map();
  const lay = (L) => {
    const k = laid.push(L) - 1, m = L.w / 2 + LG;
    for (let i = 0; i + 1 < L.smp.length; i++) { const a = L.smp[i], b = L.smp[i + 1];
      for (let cx = Math.floor((Math.min(a[0], b[0]) - m) / LG); cx <= Math.floor((Math.max(a[0], b[0]) + m) / LG); cx++) for (let cz = Math.floor((Math.min(a[1], b[1]) - m) / LG); cz <= Math.floor((Math.max(a[1], b[1]) + m) / LG); cz++) {
        const q = cx * 100003 + cz, l = squares.get(q); if (l) l.push(k, i); else squares.set(q, [k, i]); } }
  };
  // the surface of a laid road over (x, z), if any: its height and how far inside it is (roads only: `rails` as well)
  const onLaid = (x, z, upto = laid.length, reach = .3, { rails = false, but = null, least = 0 } = {}) => {
    let best = null;
    const near = squares.get(Math.floor(x / LG) * 100003 + Math.floor(z / LG)) ?? [];
    for (let q = 0; q < near.length; q += 2) {
      const L = laid[near[q]], i = near[q + 1]; if (near[q] >= upto || L === but || L.w < least || (L.rail && !rails)) continue;
      const a = L.smp[i], b = L.smp[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1e-9;
      const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L2)), d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) - L.w / 2;
      if (d < reach && (!best || d < best.d)) best = { d, y: a[3] + (b[3] - a[3]) * t + (L.rail ? L.rail : 0), L, i, t };
    }
    return best;
  };
  const { origin: LO = 0, cell: LC = 2 } = lattice ?? {};
  if (rail) { const smp = rail.samples; lay({ w: rail.w, smp, rail: rail.over }); surfaces.push({ w: rail.w, rail: true, shoulder: rail.shoulder, pts: smp.map((q) => [q[0], q[1], q[3], q[4]]) }); rail.pieces = cutPieces(smp, rail.w); pieces.push(...rail.pieces.map((q) => q.P)); }
  for (const k of order) {
    const rt = pathRoutes[k], smp = [];   // [x, z, distance, y]
    let dist = 0;
    for (let s2 = 0; s2 + 1 < rt.path.length; s2++) {
      const [ax, az] = rt.path[s2], [bx, bz] = rt.path[s2 + 1];
      const len2 = Math.hypot(bx - ax, bz - az), steps2 = Math.max(1, Math.ceil(len2 / 1.5));
      for (let i = s2 ? 1 : 0; i <= steps2; i++) { const t = i / steps2; smp.push([ax + (bx - ax) * t, az + (bz - az) * t, dist + t * len2, 0]); }
      dist += len2;
    }
    if (smp.length < 2) continue;
    // the profile: the natural ground along the centreline, smoothed (a Gaussian over 3 m by distance)
    const raw = smp.map((q) => naturalH(q[0], q[1]));
    for (let i = 0; i < smp.length; i++) {
      let sw = 0, sy = 0;
      for (let j = i; j >= 0 && smp[i][2] - smp[j][2] < 9; j--) { const w = Math.exp(-(((smp[i][2] - smp[j][2]) / 3) ** 2)); sw += w; sy += w * raw[j]; }
      for (let j = i + 1; j < smp.length && smp[j][2] - smp[i][2] < 9; j++) { const w = Math.exp(-(((smp[j][2] - smp[i][2]) / 3) ** 2)); sw += w; sy += w * raw[j]; }
      smp[i][3] = sy / sw;
    }
    // pinned where it runs onto a laid road: the offset to that road's surface there, eased in over ~8 m either side
    const fix = [];
    for (let i = 0; i < smp.length; i++) { const L = onLaid(smp[i][0], smp[i][1], laid.length, .3, { rails: true }); if (L) fix.push([smp[i][2], L.y - smp[i][3]]); }
    if (fix.length) for (const q of smp) {
      let sw = 0, so = 0;
      for (const [fd, fo] of fix) { const w = Math.exp(-(((q[2] - fd) / 6) ** 2)); sw += w; so += w * fo; }
      if (sw > 1e-4) q[3] += so / Math.max(1, sw) * Math.min(1, sw);
    }
    if (rail) crossesAt(rt, smp);
    const own = { w: rt.w, smp }; lay(own);
    rt.samples = smp;
    surfaces.push({ w: rt.w, pts: smp.map((q) => [q[0], q[1], q[3]]) });
    rt.pieces = cutPieces(smp, rt.w, own);
    pieces.push(...rt.pieces.map((q) => q.P));
  }
  // a surface's pieces between its samples: the edges, level across; an inner edge that would run backwards round a sharp
  // bend held still instead
  function cutPieces(smp, w, own = null) {
    const hw = w / 2, out = [], Le = [], Re = [];
    for (let i = 0; i < smp.length; i++) {
      const [x, z, , y] = smp[i], q = smp[Math.max(0, i - 1)], nq = smp[Math.min(smp.length - 1, i + 1)];
      const tl = Math.hypot(nq[0] - q[0], nq[1] - q[1]) || 1, tx = (nq[0] - q[0]) / tl, tz = (nq[1] - q[1]) / tl, px = -tz, pz = tx;
      let l = [x - px * hw, y, z - pz * hw], r = [x + px * hw, y, z + pz * hw];
      if (i) {
        const pl = Le[i - 1], pr = Re[i - 1];
        if ((l[0] - pl[0]) * tx + (l[2] - pl[2]) * tz < 0) l = [pl[0], y, pl[2]];
        if ((r[0] - pr[0]) * tx + (r[2] - pr[2]) * tz < 0) r = [pr[0], y, pr[2]];
      }
      Le.push(l); Re.push(r);
    }
    // an edge from a to b split where it crosses the lattice's lines (x = LO + k LC, z = LO + k LC)
    const split = (a, b) => {
      const ts = [];
      for (const ax of [0, 2]) {
        const lo = Math.min(a[ax], b[ax]), hi = Math.max(a[ax], b[ax]);
        for (let m = Math.ceil((lo - LO) / LC); LO + m * LC <= hi; m++) { const v = LO + m * LC; if (Math.abs(b[ax] - a[ax]) > 1e-9) { const t = (v - a[ax]) / (b[ax] - a[ax]); if (t > 1e-6 && t < 1 - 1e-6) ts.push([t, ax, v]); } }
      }
      ts.sort((p, q) => p[0] - q[0]);
      return ts.map(([t, ax, v]) => { const p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; p[ax] = v; return p; });   // (exactly on the line)
    };
    const near = smp.map((q) => !!own && !!onLaid(q[0], q[1], laid.length - 1, hw + .3));   // (a sample whose edges may reach onto an earlier road)
    for (let i = 0; i + 1 < smp.length; i++) {
      // the right edge forward, the left edge back (clockwise in (x, z); terrain_data.js orders it as it needs)
      const P = [Re[i], ...split(Re[i], Re[i + 1]), Re[i + 1], Le[i + 1], ...split(Le[i + 1], Le[i]), Le[i]];
      const uv = P.map((p) => { const fl = Math.hypot(p[0] - Le[i][0], p[2] - Le[i][2]), fr = Math.hypot(p[0] - Re[i][0], p[2] - Re[i][2]);
        return [fl <= fr ? 1 : -1, smp[i][2]]; });
      // (where it runs over a road laid before it -- a door's spur on the street it leaves -- its surface sinks 3 cm under
      //  that road's: the two at one height drew both, the spur's verge flickering over the street. The mesh only: the
      //  terrain is cut along the pieces as they are, and none of these points is on its edge)
      const sink = !(near[i] || near[i + 1]) ? [] : P.map((q) => { const L = onLaid(q[0], q[2], laid.length - 1); return L && L.d < 0 ? Math.min(.03, -L.d * .5) : 0; });
      out.push({ P, uv, d0: smp[i][2], d1: smp[i + 1][2], ...(sink.some((v) => v > 0) ? { sink } : {}) });
    }
    return out;
  }
  // where a way goes over the line: the middle of the stretch of it that lies on the line's bed
  function crossesAt(rt, smp) {
    let from = -1;
    for (let i = 0; i <= smp.length; i++) {
      const L = i < smp.length ? onLaid(smp[i][0], smp[i][1], 1, 0, { rails: true }) : null;
      if (L && from < 0) from = i;
      if (L || from < 0) continue;
      const m = (from + i - 1) >> 1, q = smp[m], a = smp[Math.max(0, m - 1)], b = smp[Math.min(smp.length - 1, m + 1)], on = onLaid(q[0], q[1], 1, 0, { rails: true });
      crossings.push({ x: q[0], z: q[1], y: on.y, yaw: Math.atan2(a[1] - b[1], b[0] - a[0]), w: rt.w, s: rail.samples[on.i][2] });
      from = -1;
    }
  }
  // how far a point is from the edge of any road that carts drive but `rt` (< 0: on it), up to `most` m -> { d, y, L, i, t } or null
  const joint = (x, z, rt, most = 2) => onLaid(x, z, laid.length, most, { but: laid.find((L) => L.smp === rt?.samples), least: 3 });
  return { gates, pathRoutes, highway, hwGeom, dryKeep, links, surfaces, pieces, crossings, joint, onRoad: (x, z) => onLaid(x, z, laid.length, 0, { rails: true }), rail };
}

// THE ROAD MESH from the plan: each piece fanned from its first point, the points the terrain shares; v along the road,
// u across it (-1 the right edge, +1 the left)
// world.surface: "asphalt" (a period's `roads`, assets/world/periods.json) -- sealed roads and paved ways, else the tracks
export function buildPathNetwork(world, plan = null) {
  const P0 = plan ?? planRoads(world);
  const { scene } = world, sealed = world.surface === "asphalt";
  const ribbon = (routes, material) => {
    const pos = [], uvs = [], idx = [], ws = [], joints = [];
    for (const rt of routes) for (const pc of rt.pieces ?? []) {
      const base = pos.length / 3, n = pc.P.length;
      // u across from the edges' own geometry: the share of the way from the right edge to the left
      const R0 = pc.P[0], L0 = pc.P[n - 1], wx = L0[0] - R0[0], wz = L0[2] - R0[2], W2 = wx * wx + wz * wz || 1;
      const tx = -wz, tz = wx, T2 = Math.sqrt(W2);
      for (const [i, p] of pc.P.entries()) {
        pos.push(p[0], p[1] - (pc.sink?.[i] ?? 0), p[2]);
        const u = ((p[0] - R0[0]) * wx + (p[2] - R0[2]) * wz) / W2 * 2 - 1, v = pc.d0 + ((p[0] - R0[0]) * tx + (p[2] - R0[2]) * tz) / T2;
        uvs.push(-u, v); ws.push(rt.w); joints.push(sealed && rt.w >= 3 ? P0.joint(p[0], p[2], rt)?.d ?? 2 : 2);
      }
      for (let k = 1; k + 1 < n; k++) idx.push(base, base + k, base + k + 1);   // (a piece runs clockwise in (x, z): wound so to face up)
    }
    const pgeo = new THREE.BufferGeometry();
    pgeo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    pgeo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    pgeo.setAttribute("roadW", new THREE.Float32BufferAttribute(ws, 1));
    pgeo.setAttribute("roadJoint", new THREE.Float32BufferAttribute(joints, 1));
    pgeo.setIndex(idx);
    const track = new THREE.Mesh(pgeo, material);
    track.userData.cut = true;   // (its own material writes the grass mask)
    track.layers.enable(NOGRASS_LAYER);
    scene.add(track);
  };
  if (P0.rail) ribbon([P0.rail], trackMaterial({ ballast: true, bare: world.bare }));
  if (P0.pathRoutes.length) ribbon(P0.pathRoutes, trackMaterial({ sealed, bare: world.bare, joints: true }));
  const { pathRoutes, highway, hwGeom, dryKeep, links } = P0;
  return { pathRoutes, highway, hwGeom, dryKeep, links };
}

