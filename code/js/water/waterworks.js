// WATER IN THE AIR AND IN BASINS (2026-12-31; before it a jet was a streaked cylinder): the fountains', cascades' and falls'
// moving water, all of it worked out on the GPU from the clock -- nothing touched per frame but the uniforms.
//   STRANDS (a jet is a few): a ribbon facing the eye along the path water thrown at `v` from `p` takes. What is drawn at one
//     point of it left the spout `tau` seconds ago, and keeps the speed the spout gave it THEN: a jet that swells and drops
//     (show.js) sends the change up its own water, as a real one does; the streaks and drops ride at the water's speed
//     and part the longer they have flown.
//   FALLS: a sheet over a lip (a cascade's step, a weir, a cliff), thrown out by its own speed and falling free, in lanes.
//   POOLS: flat water that mirrors the sky, ruffled, running where it `flow`s, lit from under by a show at night.
//   FROTH: where water lands -- white in the middle, rings running out of it.
//   SPRAY: the cloud of it that hangs at a waterfall's foot, puffs rising and thinning on the air.
//
//   const W = createWaterworks({ sky, sunDir, sunCol })     // the hour's light on water (index.html applyHour's uniforms)
//   W.add(scene, { strands, falls, pools, froth, spray })   // a fountain's (fountains.js), a waterfall's (cataracts.js), in the world's own metres
//   W.update(t, { dark, ice })                               // the clock (s); 0 by day .. 1 at night; 0 running .. 1 frozen hard
import * as THREE from "three";
import { attribute, uniform, varying, positionGeometry, cameraPosition, vec3, wgslFn } from "three/tsl";
import { showWGSL } from "./show.js";

const ALONG = 18, SHEET = [10, 14], PUFFS = 5;   // (a strand's pieces along its flight; a fall's grid; a spray's puffs in the air)
export const G = 9.81;

export const waterNoise = wgslFn(`
  fn waterNoise(p: vec2<f32>) -> f32 {
    let i = floor(p); let f = fract(p); let u = f * f * (3.0 - 2.0 * f);
    let a = fract(sin(dot(i, vec2<f32>(127.1, 311.7))) * 43758.5453); let b = fract(sin(dot(i + vec2<f32>(1.0, 0.0), vec2<f32>(127.1, 311.7))) * 43758.5453);
    let c = fract(sin(dot(i + vec2<f32>(0.0, 1.0), vec2<f32>(127.1, 311.7))) * 43758.5453); let d = fract(sin(dot(i + vec2<f32>(1.0, 1.0), vec2<f32>(127.1, 311.7))) * 43758.5453);
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
  }`);

// ---- strands. at: the spout (xyz), the ribbon's half width there; vel: its throw (m/s), seconds in the air at most;
// play: the show it plays in (0: none), its ring and its angle round it (show.js), a seed
const strandAt = wgslFn(`
  fn strandAt(g: vec3<f32>, at: vec4<f32>, vel: vec4<f32>, play: vec4<f32>, t: f32, eye: vec3<f32>) -> mat4x4<f32> {
    let tau = g.y * vel.w;
    let te = t - tau;
    let k = sqrt(showHeight(play.x, play.y, play.z, te, play.w));
    let v = vel.xyz * vec3<f32>(0.35 + 0.65 * k, k, 0.35 + 0.65 * k);
    var p = at.xyz + v * tau; p.y = p.y - 4.905 * tau * tau;
    let along = v - vec3<f32>(0.0, 9.81 * tau, 0.0);
    let side = normalize(cross(along + vec3<f32>(1e-3, 0.0, 1e-3), eye - p));
    let w = at.w * (1.0 + 1.6 * g.y) * step(0.02, k);
    p = p + side * g.x * w;
    // (gone where it is back down at the level it lands on: the flight worked out for the full throw)
    let floorY = at.y + vel.y * vel.w - 4.905 * vel.w * vel.w;
    return mat4x4<f32>(vec4<f32>(p, 1.0), vec4<f32>(g.x, g.y, te, play.w), vec4<f32>(showLight(play.x, play.y, play.z, t), smoothstep(-0.05, 0.12, p.y - floorY)), vec4<f32>(length(along), 0.0, 0.0, 0.0));
  }`, [showWGSL]);
const strandLook = wgslFn(`
  fn strandLook(q: vec4<f32>, lamp: vec4<f32>, speed: f32, day: vec3<f32>, dark: f32) -> vec4<f32> {
    let parted = smoothstep(0.1, 0.9, q.y);
    let streak = waterNoise(vec2<f32>(q.x * 2.5 + q.w * 17.0, q.z * 9.0 + q.w * 31.0));
    let drops = waterNoise(vec2<f32>(q.x * 6.0 + q.w * 41.0, q.z * 26.0));
    let body = (1.0 - q.x * q.x) * mix(1.0, smoothstep(0.25, 0.75, 0.55 * streak + 0.45 * drops) * 1.15, 0.35 + 0.6 * parted);
    let a = clamp(body * mix(0.92, 0.5, parted), 0.0, 1.0) * lamp.w;
    let white = day * (0.82 + 0.3 * streak);
    // (lit from its foot: brightest there, the drops still bright at the top)
    let glow = lamp.rgb * dark * (1.25 - 0.55 * q.y) * (0.7 + 0.6 * streak);
    return vec4<f32>(white + glow, a);
  }`, [waterNoise]);

// ---- falls. a, b: the lip's two ends (a.w: how wide, m; b.w: seconds to its foot); out: the way and speed it leaves at, where its lanes are counted from (m)
const fallAt = wgslFn(`
  fn fallAt(g: vec3<f32>, a: vec4<f32>, b: vec4<f32>, o: vec4<f32>) -> vec3<f32> {
    let tau = g.y * b.w;
    // (its two ends draw in a little as it falls; the sheet wavers where it is thin)
    // (a.w < 0: a strip of a curved lip, its neighbours either side: it widens as the curve does)
    let x = 0.5 + (g.x - 0.5) * mix(1.0, select(0.94, 1.12, a.w < 0.0), g.y);
    let p = mix(a.xyz, b.xyz, x) + o.xyz * tau * (1.0 + 0.12 * sin((g.x * abs(a.w) + o.w) * 1.7));
    return vec3<f32>(p.x, p.y - 4.905 * tau * tau, p.z);
  }`);
const fallLook = wgslFn(`
  fn fallLook(g: vec2<f32>, wide: f32, secs: f32, lane: f32, lamp: vec3<f32>, t: f32, day: vec3<f32>, dark: f32) -> vec4<f32> {
    let x = g.x * abs(wide) + lane; let te = t - g.y * secs;
    // (big: a high fall's own bundles, thick and thin, some of it hardly more than a veil the rock shows through)
    let high = smoothstep(0.7, 1.6, secs); let big = waterNoise(vec2<f32>(x * 0.55, te * 0.6));
    let broad = waterNoise(vec2<f32>(x * 1.6, te * 1.7)); let fine = waterNoise(vec2<f32>(x * 7.0, te * 7.0));
    let blur = clamp(fwidth(x) * 7.0, 0.0, 1.0);
    let st = smoothstep(0.2, 0.85, mix(0.5 * broad + 0.5 * mix(fine, 0.5, blur), 0.6 * big + 0.4 * broad, 0.55 * high));
    let edge = select(smoothstep(0.0, 0.03, g.x) * smoothstep(1.0, 0.97, g.x), 1.0, wide < 0.0);
    let fell = smoothstep(0.0, 0.7, g.y);
    let glass = vec3<f32>(0.5, 0.68, 0.72); let foam = vec3<f32>(0.95, 0.98, 1.0);
    let col = mix(glass, foam, clamp(0.25 + 0.75 * st, 0.0, 1.0) * mix(0.55, 1.0, fell)) * day;
    return vec4<f32>(col + lamp * dark * (0.35 + 0.8 * st), clamp(mix(0.5 - 0.3 * high, 0.86, st) + 0.1 * fell, 0.0, 0.95) * edge * smoothstep(1.0, 0.93, g.y));
  }`, [waterNoise]);

// ---- pools (one mesh a fountain). flow: which way and how fast it runs; lamp: its show's light from under
const poolLook = wgslFn(`
  fn poolLook(p: vec3<f32>, flow: vec2<f32>, lamp: vec3<f32>, t: f32, eye: vec3<f32>, sky: vec3<f32>, sunDir: vec3<f32>, sunCol: vec3<f32>, day: vec3<f32>, dark: f32) -> vec4<f32> {
    let q = p.xz - flow * t; let runs = clamp(length(flow), 0.0, 1.0);
    let far = clamp(fwidth(q.x) * 3.0 + fwidth(q.y) * 3.0, 0.0, 1.0);
    let n1 = waterNoise(q * 2.1 + vec2<f32>(t * 0.45, -t * 0.32)); let n2 = waterNoise(q * 5.3 + vec2<f32>(-t * 0.7, t * 0.55)); let n3 = waterNoise(q * 1.1 - vec2<f32>(t * 0.2, t * 0.27));
    let ruffle = (vec2<f32>(n1 + 0.5 * n2, n3 + 0.5 * n2) - vec2<f32>(0.75)) * 0.34 * (1.0 - 0.8 * far);
    let n = normalize(vec3<f32>(ruffle.x, 1.0, ruffle.y));
    let v = normalize(eye - p); let fres = 0.05 + 0.95 * pow(1.0 - clamp(dot(v, n), 0.0, 1.0), 4.0);
    let deep = vec3<f32>(0.10, 0.27, 0.32) * day * (0.8 + 0.5 * n1);
    var col = mix(deep, sky * 0.92, fres);
    let fine = waterNoise(q * 17.0 + vec2<f32>(t * 1.3, -t * 1.1));   // (glitter, not a blob: the small facets that catch it)
    col = col + sunCol * pow(max(dot(reflect(-v, n), sunDir), 0.0), 120.0) * smoothstep(0.6, 0.85, fine) * 1.6 * (1.0 - far);
    col = col + day * vec3<f32>(0.75, 0.82, 0.84) * smoothstep(0.62, 0.9, 0.6 * n2 + 0.4 * n1) * runs * 0.8;   // (white threads where it runs)
    col = col + lamp * dark * (0.1 + 0.3 * n1);
    return vec4<f32>(col, mix(0.74, 0.97, fres));
  }`, [waterNoise]);

// ---- froth. half: the ellipse's own size; what stands white of it, and the rings that run out
const frothLook = wgslFn(`
  fn frothLook(q: vec2<f32>, size: f32, seed: f32, lamp: vec3<f32>, t: f32, day: vec3<f32>, dark: f32) -> vec4<f32> {
    let r = length(q);
    let n = waterNoise(q * size * 3.0 + vec2<f32>(seed * 19.0, t * 2.3)) * 0.6 + waterNoise(q * size * 8.0 - vec2<f32>(t * 3.1, seed * 7.0)) * 0.4;
    let white = smoothstep(0.62, 0.12, r + (n - 0.5) * 0.45);
    let ring = smoothstep(0.55, 1.0, sin((r * size - t * 0.9) * 9.0 + n * 2.0)) * smoothstep(1.0, 0.45, r) * 0.4;
    let a = clamp(white * (0.45 + 0.6 * n) + ring, 0.0, 0.95) * smoothstep(1.0, 0.8, r);
    return vec4<f32>(day * (0.86 + 0.2 * n) + lamp * dark * 0.8, a);
  }`, [waterNoise]);

// ---- spray. at: the foot, a seed; puff: how big it grows, the way it drifts (m/s), how long it lasts (s)
const sprayAt = wgslFn(`
  fn sprayAt(g: vec3<f32>, at: vec4<f32>, puff: vec4<f32>, t: f32, eye: vec3<f32>) -> vec4<f32> {
    let age = fract(t / puff.w + at.w);
    let c = at.xyz + vec3<f32>(puff.y, 0.0, puff.z) * age * puff.w + vec3<f32>(0.0, puff.x * (0.15 + 0.75 * age), 0.0);
    let side = normalize(vec3<f32>(eye.z - c.z, 0.0, c.x - eye.x) + vec3<f32>(1e-4, 0.0, 0.0)); let r = puff.x * (0.45 + 0.75 * age);
    return vec4<f32>(c + side * g.x * r + vec3<f32>(0.0, (g.y * 2.0 - 1.0) * r, 0.0), age);
  }`);
const sprayLook = wgslFn(`
  fn sprayLook(q: vec3<f32>, seed: f32, t: f32, day: vec3<f32>) -> vec4<f32> {
    let p = vec2<f32>(q.x, q.y * 2.0 - 1.0); let r = length(p);
    let n = waterNoise(p * 2.2 + vec2<f32>(seed * 31.0, q.z * 3.0)) * 0.65 + waterNoise(p * 5.0 + vec2<f32>(seed * 11.0, -q.z * 5.0)) * 0.35;
    let a = smoothstep(1.0, 0.1, r + (n - 0.5) * 0.5) * smoothstep(0.0, 0.2, q.z) * smoothstep(1.0, 0.45, q.z);
    return vec4<f32>(day * 0.98, a * 0.2);
  }`, [waterNoise]);

const unitGrid = (nx, ny, x0, x1) => {   // (a strip or a sheet: x from x0 to x1, y 0..1 along the water's way)
  const pos = [], idx = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) pos.push(x0 + (x1 - x0) * i / nx, j / ny, 0);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i; idx.push(a, a + 1, a + nx + 2, a, a + nx + 2, a + nx + 1); }
  return { pos: new THREE.Float32BufferAttribute(pos, 3), idx };
};
const STRIP = unitGrid(1, ALONG, -1, 1), CLOTH = unitGrid(...SHEET, 0, 1), FLAT = unitGrid(1, 1, -1, 1);

export function createWaterworks({ sky, sunDir, sunCol }) {
  const U = { t: uniform(0), dark: uniform(0), day: uniform(new THREE.Color(1, 1, 1)) };
  const wet = (opts = {}) => new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, ...opts });
  const A = (n, type = "vec4") => attribute(n, type), light = { day: U.day, dark: U.dark };
  const paint = (mat, look) => { mat.colorNode = look.xyz; mat.opacityNode = look.w; return mat; };
  const strandMat = wet(), fallMat = wet(), poolMat = wet(), frothMat = wet(), sprayMat = wet();
  {
    const s = strandAt({ g: positionGeometry, at: A("at"), vel: A("vel"), play: A("play"), t: U.t, eye: cameraPosition }).toVar();
    strandMat.positionNode = s.element(0).xyz;
    paint(strandMat, strandLook({ q: varying(s.element(1)), lamp: varying(s.element(2)), speed: varying(s.element(3).x), ...light }));
    const lampOf = wgslFn(`fn lampOf(play: vec4<f32>, t: f32) -> vec3<f32> { return showLight(play.x, play.y, play.z, t); }`, [showWGSL]);
    const lamp = varying(lampOf({ play: A("play"), t: U.t }));
    fallMat.positionNode = fallAt({ g: positionGeometry, a: A("a"), b: A("b"), o: A("out") });
    paint(fallMat, fallLook({ g: varying(positionGeometry.xy), wide: varying(A("a").w), secs: varying(A("b").w), lane: varying(A("out").w), lamp, t: U.t, ...light }));
    const wp = varying(positionGeometry, "vPoolAt");
    paint(poolMat, poolLook({ p: wp, flow: varying(A("flow", "vec2")), lamp, t: U.t, eye: cameraPosition, sky, sunDir, sunCol, ...light }));
    const c = A("at"), h = A("half");   // (half: half its length, half its width, its heading's cos and sin)
    const x = positionGeometry.x.mul(h.x), y = positionGeometry.y.mul(2).sub(1).mul(h.y);
    frothMat.positionNode = c.xyz.add(wgslFn(`fn turned(x: f32, y: f32, c: f32, s: f32) -> vec3<f32> { return vec3<f32>(x * c + y * s, 0.0, y * c - x * s); }`)({ x, y, c: h.z, s: h.w }));
    paint(frothMat, frothLook({ q: varying(wgslFn(`fn frothQ(g: vec3<f32>) -> vec2<f32> { return vec2<f32>(g.x, g.y * 2.0 - 1.0); }`)({ g: positionGeometry })), size: varying(h.x.min(h.y)), seed: varying(c.w), lamp, t: U.t, ...light }));
  }
  {
    const at = sprayAt({ g: positionGeometry, at: A("at"), puff: A("puff"), t: U.t, eye: cameraPosition }).toVar();
    sprayMat.positionNode = at.xyz;
    paint(sprayMat, sprayLook({ q: varying(vec3(positionGeometry.xy, at.w)), seed: varying(A("at").w), t: U.t, day: U.day }));
  }
  const many = (unit, n, attrs, box, mat, name, order) => {   // n copies of a unit piece, each its own attributes
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute("position", unit.pos); g.setIndex(unit.idx); g.instanceCount = n;
    for (const [k, v] of Object.entries(attrs)) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(v), 4));
    g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    return named(g, mat, name, order);
  };
  const named = (g, mat, name, order) => { const m = new THREE.Mesh(g, mat); m.name = name; m.renderOrder = order; m.userData.noMerge = true; return m; };
  const playOf = (q, seed = 0) => [...(q.play ?? [0, 0, 0]), seed];   // (show, ring, angle; a seed)

  // strands: [{ p, v, r, secs, play? }]; falls: [{ a, b, out: [x, z] m/s, h, play?, lane?, joined? }] (the lip from a to b, falling h);
  // pools: [{ pts: [[x, z]] round, y, flow?, play? }] (convex, the middle its mean); froth: [{ p, half: [along, across], yaw?, play? }]; spray: [{ p, size, drift: [x, z] }]
  function add(scene, { strands = [], falls = [], pools = [], froth = [], spray = [] }) {
    const made = [], box = new THREE.Box3(), grow = (...p) => box.expandByPoint(new THREE.Vector3(...p));
    for (const s of strands) { const up = Math.max(0, s.v[1]) ** 2 / 2 / G; grow(...s.p); grow(s.p[0] + s.v[0] * s.secs, s.p[1] + up, s.p[2] + s.v[2] * s.secs); }
    for (const f of falls) { grow(...f.a); grow(...f.b); grow(f.a[0], f.a[1] - f.h, f.a[2]); }
    for (const q of pools) for (const [x, z] of q.pts) grow(x, q.y, z);
    for (const f of froth) grow(...f.p);
    for (const f of spray) { grow(f.p[0] - f.size, f.p[1], f.p[2] - f.size); grow(f.p[0] + f.size * 2, f.p[1] + 2 * f.size, f.p[2] + f.size * 2); }
    box.expandByScalar(1);
    let seed = 0; const next = () => (seed = (seed + .6180339887) % 1);
    if (pools.length) {
      const pos = [], flow = [], play = [], idx = [];
      for (const q of pools) {
        const n = q.pts.length, o = pos.length / 3, m = q.pts.reduce((a, p) => [a[0] + p[0] / n, a[1] + p[1] / n], [0, 0]);
        for (const [x, z] of [m, ...q.pts]) { pos.push(x, q.y, z); flow.push(...(q.flow ?? [0, 0])); play.push(...playOf(q)); }
        for (let i = 0; i < n; i++) idx.push(o, o + 1 + i, o + 1 + (i + 1) % n);
      }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("flow", new THREE.Float32BufferAttribute(flow, 2)); g.setAttribute("play", new THREE.Float32BufferAttribute(play, 4)); g.setIndex(idx);
      made.push(named(g, poolMat, "water: pools", 1));
    }
    if (froth.length) made.push(many(FLAT, froth.length, { at: froth.flatMap((f) => [...f.p, next()]), half: froth.flatMap((f) => [...f.half, Math.cos(f.yaw ?? 0), Math.sin(f.yaw ?? 0)]), play: froth.flatMap((f) => playOf(f)) }, box, frothMat, "water: froth", 2));
    if (falls.length) made.push(many(CLOTH, falls.length, { a: falls.flatMap((f) => [...f.a, Math.hypot(...f.b.map((v, i) => v - f.a[i])) * (f.joined ? -1 : 1)]), b: falls.flatMap((f) => [...f.b, Math.sqrt(2 * f.h / G)]),
                                                            out: falls.flatMap((f) => [f.out[0], 0, f.out[1], f.lane ?? next() * 40]), play: falls.flatMap((f) => playOf(f)) }, box, fallMat, "water: falls", 3));
    if (strands.length) made.push(many(STRIP, strands.length, { at: strands.flatMap((s) => [...s.p, s.r]), vel: strands.flatMap((s) => [...s.v, s.secs]), play: strands.flatMap((s) => playOf(s, next())) }, box, strandMat, "water: jets", 4));
    if (spray.length) made.push(many(FLAT, spray.length * PUFFS, { at: spray.flatMap((f) => Array.from({ length: PUFFS }, () => [...f.p, next()]).flat()), puff: spray.flatMap((f) => Array.from({ length: PUFFS }, () => [f.size * (.7 + .6 * next()), ...f.drift, 3.5 + 3 * next()]).flat()) }, box, sprayMat, "water: spray", 5));
    for (const m of made) scene.add(m);
    return made;
  }
  let last = null, clock = 0, frozen = false;
  // (ice, 0..1: the water runs slower as it takes hold; past half the jets are off, and what stands in the sheets and the basins is ice)
  function update(t, { dark = 0, ice = 0 } = {}) {
    clock = last === null ? t : clock + (t - last) * Math.max(0, 1 - 2 * ice); last = t; U.t.value = clock; U.dark.value = dark;
    if (frozen !== (ice >= .5)) { frozen = ice >= .5; for (const m of [strandMat, frothMat, sprayMat]) m.visible = !frozen; }
    // (the light water shows white in: the sky's and the sun's, never quite none -- the town's own lamps)
    U.day.value.copy(sky.value).multiplyScalar(.72).addScalar(.05); U.day.value.r += sunCol.value.r * .22; U.day.value.g += sunCol.value.g * .22; U.day.value.b += sunCol.value.b * .22;
  }
  return { add, update };
}
