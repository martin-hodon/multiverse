// DRIVING: the modern world's motor cars -- traffic going round the highway's lanes, cars parked by the road, and the one
// you get into and drive (docs/world.md "Driving"). One small 2-D rigid-body world on the ground plane:
//
//   a CAR is a box (half length L, half width W) with a mass and a moment of inertia, moving in x/z with a velocity and a
//   turn rate; its tyres hold it to where it points (the sideways speed bleeds away -- less with the handbrake on: it
//   slides), the engine and the brakes act along it, the steering turns it by the bicycle model (turn rate = speed x
//   tan(steer) / wheelbase), and the slope it stands on pulls it downhill. Its height, pitch and roll come from the
//   ground under its four wheels.
//   a PROP (a litter bin, a bollard you can knock over, a cone) is a disc of its own mass: knocked, it slides and spins
//   out across the ground, and a hard knock topples it.
//   CRASHES: a car against the world (a wall, a tree, a fence: index.html's `blocked`) or against another car is an
//   impulse along the contact's normal -- restitution e, the turn the off-centre blow gives -- so a car you hit is
//   shoved and spun, and both lose speed; a car of the traffic struck leaves its lane and is a free body until it has
//   stood still a while out of your sight, and goes back to its lane.
//   LIGHTS by the hour (index.html's `dark`): day-running lamps whenever the engine runs; dipped headlights, their beams
//   on the road and the tail lamps once dusk comes; the brake lamps bright red whenever it brakes, day or night. What
//   shines at night is drawn in the night's own glow scene (after the darkening, nightglow.js), the brake lamps' halo by
//   day in the world's.
//
//   THE FORKLIFT (2026-12-22, FORKLIFT): a car with a spec of its own -- 4 t, slow, gentle, and steered by its REAR
//   wheels: the bicycle model with the steered axle behind, so it turns about its FRONT (drive) axle, whose wheels
//   hold it sideways; its tail swings out. R / F raise and lower the forks (drive.lift +1 / -1: its `lift`, 0..1, the
//   item's `by: "lift"` slides). PALLETS are props of their own kind (`pallet`): heavy, never toppled, met by the
//   truck's body only behind its fork carriage (the forks slide under one); raised with one sitting on the forks --
//   its middle between them, turned along them -- it rides on them, goes where the truck goes and as high as the
//   forks; lowered to the ground it is set down where it is.
//
//   const traffic = createTraffic({ scene, glowScene, makeCar, ground, blocked, lane, parked, n, audio, extra })
//     extra: [{ spec, x, z, yaw }] -- cars of a spec of their own standing there (the forklift in its yard)
//     makeCar(path, seed) -> an Object3D built with its joints (architecture.js itemJointed: doors, steering)
//     ground(x, z) -> y; blocked(x, z, y) -> true where a car cannot be (walls, trees, deep water); lane: a closed
//     paths.js lane the traffic drives round (or null); parked: [[x, z, yaw], ...] where cars stand
//   traffic.update(dt, { dark, camera, drive: { throttle, brake, steer, handbrake } | null })
//   traffic.near(x, z, fx, fz) -> the car in reach in front of you, or null;  traffic.enter(car), traffic.leave(car) -> [x, z]
//   traffic.seat(car) -> { x, y, z, dyaw } the driver's eye and the car's turn since the last frame
//   traffic.state(car) -> the car's state for the network; traffic.remote(car, state | null): a peer drives it (mode
//     "remote": steered to the peer's states, between them carried on by their velocity; an immovable body in crashes
//     here, as a lane car is -- its driver's own client works out what it does to it) / the peer got out (it stands)
import * as THREE from "three";
import { fwd, side, corners, impulse, boxes, boxDisc } from "./rigid2d.js";

export const DRIVE = {
  accel: 3.6, brake: 9, reverse: 5, reverseTop: 7,   // m/s^2 (a family car: 0-100 km/h in ~8 s), reverse's top speed
  drag: .0021, roll: .35,                             // air (x v^2: top speed ~41 m/s) and rolling resistance (m/s^2)
  grip: 10, slide: 1.6,                               // the tyres' hold on sideways speed (/s): normally, handbrake on
  steerMax: .6, steerFade: 14, steerRate: 2.6,         // radians at a crawl, halved by steerFade m/s; how fast the wheel turns
  e: .25, eWorld: .2,                                 // restitution car-car, car-world
  laneSpeed: 11, laneGap: 9, rejoin: 6,               // traffic: m/s (40 km/h), the gap it keeps, seconds still before it rejoins
  eye: [-.08, .76],                                   // the driver's eye: back of the seat marker, over it (over the dashboard)
  prop: { friction: 2.5, spinDamp: 1.5, topple: 2.6 },// a knocked prop: slides to a stop, stops spinning, falls over above m/s
};
// the cars: the catalogue's items (assets/items/modern/vehicles), how heavy, and where their wheels are along x
export const FLEET = [
  { path: "items/modern/vehicles/car", mass: 1300, wheelbase: 2.64 },
  { path: "items/modern/vehicles/saloon", mass: 1500, wheelbase: 2.85 },
  { path: "items/modern/vehicles/taxi", mass: 1500, wheelbase: 2.85 },
  { path: "items/modern/vehicles/van", mass: 2000, wheelbase: 3.25 },
  { path: "items/modern/vehicles/estate-car", mass: 1600, wheelbase: 2.85 },
  { path: "items/modern/vehicles/suv", mass: 1900, wheelbase: 2.72 },
  { path: "items/modern/vehicles/pickup", mass: 2000, wheelbase: 3.22 },
  { path: "items/modern/vehicles/coupe", mass: 1500, wheelbase: 2.78 },
  { path: "items/modern/vehicles/cabriolet", mass: 1600, wheelbase: 2.78 },
  { path: "items/modern/vehicles/police-car", mass: 1700, wheelbase: 2.85 },
];

// THE FORKLIFT (items/modern/machines/forklift): its spec over the car's DRIVE numbers -- `accel` m/s^2, `top` m/s
// (and `reverseTop`), `steerMax` radians at a crawl (60 degrees, its wheels' full lock), `steerFade` (it hardly fades:
// a forklift is slow), `pivot`: where along it (the item's x) the UNSTEERED axle is -- the front axle under the mast,
// about which it turns (a car's pivot is its rear axle, taken as its middle: none given). `lift`: how high the forks
// go (h, m) and how fast (rate, of the way a second); `forks`: their blades' top over the ground at lift 0 (y), how
// far ahead of its origin they reach (x0, x1), how far ahead of it the carriage's face stands (face) -- what a pallet
// meets; `pick`: where a pallet's middle must be to be lifted (ahead x0..x1, across within z, turned within `turn`
// radians of the forks, either way round).
export const FORKLIFT = {
  path: "items/modern/machines/forklift", mass: 4000, wheelbase: 1.55, accel: 1.4, brake: 4, top: 5, reverseTop: 3,
  steerMax: 1.05, steerFade: 40, steerRate: 2.2, pivot: .45,
  lift: { h: 3.0, rate: .3 },
  forks: { y: .1025, x0: .94, x1: 2.01, face: .91 },
  pick: { x0: 1.25, x1: 1.85, z: .22, turn: .3 },
};
export const PALLET = { pocket: .1, r: .5, empty: 25, loaded: 400 };   // the deck's underside over its foot (where the forks lift it); its disc; kg

// THE STREET'S SPOTS along a lane (a closed loop: paths.js laneFrom): where the parked cars stand, the street lamps (an
// asphalt road's) and the loose things on the verges -- picked here, built by index.html. `free(x, z, heading, half)`: is
// a thing of that half length clear and level there; `sides`: the verges used, +1 right of the lane, -1 left; `park`
// and `bin`: how far out the cars and the kerb things stand. A lamp stands every 35 m (24 at most -- the night glow lights the nearest
// 72), on the kerb line, turned so its arm (+x) reaches back over the lane; the props keep clear of the cars
// and the lamps.
//   streetSpots({ lane, free, sides, park, bin, cars, lamps, props }) ->
//     { parked: [[x, z, heading]], lamps: [{ x, z, yaw }], props: [{ x, z, yaw, i }] }   (i: the try it was found on)
export const LAMP = { every: 35, most: 24, out: .3 };
export function streetSpots({ lane, free, sides = [1], park = 2.85, bin = 4.05, cars = 3, lamps = false, props = 8 }) {
  const verge = (k, off) => { const s = lane.total * k, [x, z] = lane.at(s), h = lane.heading(s); return [x + Math.sin(h) * off, z + Math.cos(h) * off, h]; };
  const near = (list, x, z, d) => list.some((q) => Math.hypot((q.x ?? q[0]) - x, (q.z ?? q[1]) - z) < d);
  const out = { parked: [], lamps: [], props: [] };
  for (let i = 0; i < 40 && out.parked.length < cars; i++) {
    const [x, z, h] = verge((.05 + i * .137) % 1, sides[i % sides.length] * park);
    if (free(x, z, h, 2.4) && !near(out.parked, x, z, 7)) out.parked.push([x, z, h]);
  }
  if (lamps) for (let k = 0, n = Math.min(LAMP.most, Math.floor(lane.total / LAMP.every)); k < n; k++) {
    const sd = sides[k % sides.length], [x, z, h] = verge((k + .5) / n, sd * (bin + LAMP.out));
    if (free(x, z, h, .3) && !near(out.parked, x, z, 3.5)) out.lamps.push({ x, z, yaw: h + sd * Math.PI / 2 });
  }
  for (let i = 0; i < props * 2 && out.props.length < props; i++) {
    const [x, z, h] = verge((.09 + i * .083) % 1, sides[i % sides.length] * bin);
    if (free(x, z, h, .4) && !near(out.parked, x, z, 4) && !near(out.lamps, x, z, 1.2)) out.props.push({ x, z, yaw: h - Math.PI / 2, i });
  }
  return out;
}

const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

export function createTraffic({ scene, glowScene, makeCar, ground, blocked, lane = null, parked = [], n = 6, props = [], audio = () => null, busy = () => false, seed = 1, extra = [] }) {
  const cars = [], all = [];
  let rs = seed * 7919 + 13;
  const rnd = () => ((rs = (rs * 16807) % 2147483647) / 2147483647);

  // ---- a car -----------------------------------------------------------------------------------------------------
  function addCar(spec, x, z, yaw, mode) {
    const obj = makeCar(spec.path, 1 + Math.floor(rnd() * 999));
    scene.add(obj);
    const b = obj.userData.built.bounds, L = (b.hi[0] - b.lo[0]) / 2, W = (b.hi[2] - b.lo[2]) / 2, cx = (b.hi[0] + b.lo[0]) / 2;
    const seats = obj.userData.built.markers.filter((m) => m.role === "seat");
    const seat = seats.find((m) => m.at[2] < 0) ?? seats[0] ?? { at: [-.3, .6, -.37] };   // (the driver's, on the left; a forklift's one seat on its middle line)
    // its lamps: the meshes drawn in a lamp's paint (items.js roles), where they are, and a lit copy of each over it
    const lamps = { head: [], tail: [], lit: [] };
    obj.traverse((m) => {
      // (by the material drawn -- a lamp component paints its `lens` role in it -- or by a role of that name)
      const roles = m.userData.roles, mat = m.userData.material;
      if (!m.isMesh || (!roles && !mat)) return;
      const kind = mat === "lamp" || roles?.has("lamp") ? "head" : mat === "lamp-red" || roles?.has("lamp-red") ? "tail" : null;
      if (!kind) return;
      m.geometry.computeBoundingBox();
      const bb = m.geometry.boundingBox, mid = new THREE.Vector3(); bb.getCenter(mid);
      // (one mesh holds every lamp of a paint: the two sides found by z, the front or back by x)
      for (const s of [-1, 1]) if (!lamps[kind].some((q) => Math.abs(q[2] - s * Math.abs(bb.max.z)) < .5)) lamps[kind].push([kind === "head" ? bb.max.x - .05 : bb.min.x + .05, mid.y, s * Math.max(.3, Math.max(-bb.min.z, bb.max.z) - .18)]);
      const lit = new THREE.Mesh(m.geometry, new THREE.MeshBasicMaterial({ color: kind === "head" ? 0xfffbe8 : 0xff2a14, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      lit.position.copy(m.position); lit.quaternion.copy(m.quaternion); lit.visible = false; lit.userData.kind = kind;
      m.parent.add(lit); lamps.lit.push(lit);
    });
    const c = { kind: "car", obj, spec, L, W, cx, rad: Math.hypot(L, W) + Math.abs(cx), mass: spec.mass, I: spec.mass * ((2 * L) ** 2 + (2 * W) ** 2) / 12,
      x, z, y: ground(x, z), yaw, vx: 0, vz: 0, w: 0, steer: 0, mode, s: 0, still: 0, lamps,
      lights: false, braking: false, engine: mode === "lane", seat: seat.at, dyaw: 0, pitch: 0, roll: 0, hit: 0,
      spin: 0, wheelR: obj.userData.joints?.find((j) => j.by === "roll")?.pivot[1] ?? .32, ...(spec.lift ? { lift: 0, liftV: 0, load: null } : {}) };
    cars.push(c); all.push(c);
    return c;
  }
  if (lane) for (let i = 0; i < n; i++) {
    const c = addCar(FLEET[i % FLEET.length], 0, 0, 0, "lane");
    c.s = i * lane.total / n; const [x, z] = lane.at(c.s); c.x = x; c.z = z; c.yaw = lane.heading(c.s);
  }
  for (const [i, [x, z, yaw]] of parked.entries()) addCar(FLEET[(i + 1) % FLEET.length], x, z, yaw, "free");
  for (const q of extra) addCar(q.spec, q.x, q.z, q.yaw ?? 0, "free");
  for (const p of props) all.push(Object.assign(p, { kind: "prop", vx: 0, vz: 0, w: 0, yaw: p.yaw ?? 0, I: p.mass * p.r * p.r / 2, down: false, lift: 0 }));

  // ---- the forces on a free car, one step -------------------------------------------------------------------------
  function driveStep(c, dt, inp) {
    const [fx, fz] = fwd(c), [sx, sz] = side(c), S = c.spec;   // (S: a spec's own numbers over DRIVE's -- the forklift's)
    let vf = c.vx * fx + c.vz * fz, vs = c.vx * sx + c.vz * sz;
    const thr = inp?.throttle ?? 0, brk = inp?.brake ?? 0, hb = !inp || inp.handbrake;
    const accel = S.accel ?? DRIVE.accel, brake = S.brake ?? DRIVE.brake, revTop = S.reverseTop ?? DRIVE.reverseTop;
    c.braking = false;
    if (thr && vf > -.5) vf += accel * thr * dt;
    else if (thr) { vf = Math.min(0, vf + brake * dt); c.braking = true; }
    if (brk && vf > .5) { vf = Math.max(0, vf - brake * brk * dt); c.braking = true; }
    else if (brk) vf = Math.max(-revTop, vf - Math.min(DRIVE.reverse, accel * 1.5) * brk * dt);
    if (S.top) vf = Math.min(vf, S.top);   // (a governed top speed)
    const slow = (DRIVE.drag * vf * vf + DRIVE.roll + (hb ? 6 : 0)) * dt;   // (parked or handbrake: the wheels locked)
    vf = Math.abs(vf) <= slow ? 0 : vf - Math.sign(vf) * slow;
    // downhill: the ground's fall along the car (pitch: +nose up)
    vf -= 9.81 * Math.sin(c.pitch) * dt * (hb && Math.abs(vf) < .5 ? 0 : 1);
    // the tyres pull the sideways speed to what the unsteered axle allows: none at a car's middle; for the forklift,
    // turning about its front axle (`pivot` ahead of its origin), the origin's own share of the turn -- w x pivot to its
    // right while it turns left (rigid2d.js: a point r ahead moves by -w r sideways): its tail swings out
    const vsT = S.pivot !== undefined ? c.w * S.pivot : 0;
    vs = vsT + (vs - vsT) * Math.exp(-(hb && inp ? DRIVE.slide : DRIVE.grip) * dt);
    // the wheel turns toward the steer asked, less at speed; the car turns by the bicycle model, the tyres pulling its
    // turn rate to it (steered at the rear the formula is the same: the turn's middle lies on the unsteered axle's line,
    // and the steered wheels point the other way -- the item's hinge turns them so, `max` -60)
    const rate = S.steerRate ?? DRIVE.steerRate;
    c.steer += Math.max(-rate * dt, Math.min(rate * dt, (inp?.steer ?? 0) - c.steer));
    const delta = c.steer * (S.steerMax ?? DRIVE.steerMax) / (1 + Math.abs(vf) / (S.steerFade ?? DRIVE.steerFade));
    const wT = vf * Math.tan(delta) / c.spec.wheelbase;
    c.w += (wT - c.w) * Math.min(1, dt * (hb && inp ? 2.5 : 9));
    // THE FORKS: R / F move them at the spec's rate, eased in and out (a hydraulic valve opened, not a switch)
    if (S.lift) {
      const want = (inp?.lift ?? 0) * S.lift.rate;
      c.liftV += Math.max(-dt * 1.2, Math.min(dt * 1.2, want - c.liftV));
      const was = c.lift;
      c.lift = Math.max(0, Math.min(1, c.lift + c.liftV * dt));
      if (c.lift === 0 || c.lift === 1) c.liftV = 0;
      forkLoad(c, c.lift - was);
    }
    c.vx = fx * vf + sx * vs; c.vz = fz * vf + sz * vs;
  }
  // A PALLET ON THE FORKS: picked up as the forks rise under one sitting on them, set down once they lower it to the
  // ground. The forks' top over the ground is forks.y + lift x lift.h; a pallet rides with its deck's underside
  // (PALLET.pocket over its foot) on them.
  const forkTop = (c) => c.spec.forks.y + c.lift * c.spec.lift.h;
  function forkLoad(c, dLift) {
    const S = c.spec, [fx, fz] = fwd(c), [sx, sz] = side(c);
    if (c.load) {
      const p = c.load.p;
      p.lift = Math.max(0, forkTop(c) - PALLET.pocket);
      if (dLift < 0 && p.lift <= .01) { p.lift = 0; p.carried = null; c.load = null; return; }   // (down on the ground: set down)
      p.x = c.x + fx * c.load.lx + sx * c.load.lz; p.z = c.z + fz * c.load.lx + sz * c.load.lz; p.yaw = c.yaw + c.load.dyaw;
      p.vx = p.vz = p.w = 0;
      return;
    }
    if (dLift <= 0 || forkTop(c) < PALLET.pocket || forkTop(c) > PALLET.pocket + .08) return;   // (rising, just come up under a pallet's deck)
    for (const p of all) {
      if (!p.pallet || p.carried || p.lift > .01) continue;
      const dx = p.x - c.x, dz = p.z - c.z, lx = dx * fx + dz * fz, lz = dx * sx + dz * sz;
      const turn = Math.abs(Math.sin(p.yaw - c.yaw));   // (its length along the forks, either way round)
      if (lx < S.pick.x0 || lx > S.pick.x1 || Math.abs(lz) > S.pick.z || turn > Math.sin(S.pick.turn)) continue;
      c.load = { p, lx, lz, dyaw: p.yaw - c.yaw }; p.carried = c; p.vx = p.vz = p.w = 0;
      p.lift = forkTop(c) - PALLET.pocket;
      return;
    }
  }
  // a pallet in front of a forklift, low enough for the forks to go under it: only the carriage's face meets it -- it is
  // pushed ahead (never knocked aside by the forks' box) when the truck drives in further than its length allows.
  // True: handled here, the box test passed over.
  function forkFace(c, p) {
    const S = c.spec, [fx, fz] = fwd(c), [sx, sz] = side(c), dx = p.x - c.x, dz = p.z - c.z, lx = dx * fx + dz * fz, lz = dx * sx + dz * sz;
    if (lx < S.forks.face || Math.abs(lz) > .75 || forkTop(c) > PALLET.pocket + .1) return false;   // (forks up: it is a body in the way)
    const half = Math.abs(Math.cos(p.yaw - c.yaw)) * .6 + Math.abs(Math.sin(p.yaw - c.yaw)) * .4, depth = S.forks.face + half - lx;   // (its half length along the truck)
    if (depth > 0) {   // (shoved along by the carriage's face)
      p.x += fx * depth; p.z += fz * depth;
      const vf = c.vx * fx + c.vz * fz, pv = p.vx * fx + p.vz * fz;
      if (vf > pv) { p.vx += fx * (vf - pv); p.vz += fz * (vf - pv); }
    }
    return true;
  }
  // a knocked prop: slides and spins to a stop
  function propStep(p, dt) {
    const v = Math.hypot(p.vx, p.vz), slow = DRIVE.prop.friction * dt;
    if (v <= slow) { p.vx = p.vz = 0; } else { p.vx -= p.vx / v * slow; p.vz -= p.vz / v * slow; }
    p.w *= Math.exp(-DRIVE.prop.spinDamp * dt);
  }

  const fixed = (o) => o.mode === "lane" || o.mode === "remote";   // (a peer's car: moved by its driver's client alone)
  // ---- contacts ----------------------------------------------------------------------------------------------------
  // (the contacts -- corners, boxes, boxDisc, impulse -- are rigid2d.js's)

  // ---- sounds: the engine's hum (yours), a crash's bang ------------------------------------------------------------
  let hum = null;
  function sound(c, dt) {
    const AC = audio();
    if (!AC) return;
    if (!hum && c) {
      const o = AC.createOscillator(), o2 = AC.createOscillator(), f = AC.createBiquadFilter(), g = AC.createGain();
      o.type = "sawtooth"; o2.type = "square"; f.type = "lowpass"; f.frequency.value = 380; g.gain.value = 0;
      o.connect(f); o2.connect(f); f.connect(g); g.connect(AC.destination); o.start(); o2.start();
      hum = { o, o2, g };
    }
    if (!hum) return;
    const v = c ? Math.hypot(c.vx, c.vz) : 0, gear = v < 7 ? v / 7 : v < 16 ? (v - 7) / 9 : (v - 16) / 18;
    hum.o.frequency.setTargetAtTime(32 + 38 * Math.min(1, gear) + v * .6, AC.currentTime, .08);
    hum.o2.frequency.setTargetAtTime((32 + 38 * Math.min(1, gear) + v * .6) * .5, AC.currentTime, .08);
    hum.g.gain.setTargetAtTime(c ? .035 + .03 * (c.thr ?? 0) : 0, AC.currentTime, .15);
  }
  function bang(k) {
    const AC = audio();
    if (!AC) return;
    const len = Math.floor(AC.sampleRate * .35), buf = AC.createBuffer(1, len, AC.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / len * 7) * (i < 200 ? i / 200 : 1);
    const s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain();
    s.buffer = buf; f.type = "lowpass"; f.frequency.value = 900 + 300 * k; g.gain.value = Math.min(.6, .08 * k);
    s.connect(f); f.connect(g); g.connect(AC.destination); s.start();
  }
  const horn = () => {
    const AC = audio();
    if (!AC) return;
    const g = AC.createGain(); g.gain.value = .07; g.connect(AC.destination);
    for (const fq of [405, 510]) { const o = AC.createOscillator(); o.type = "square"; o.frequency.value = fq; o.connect(g); o.start(); o.stop(AC.currentTime + .45); }
    g.gain.setTargetAtTime(0, AC.currentTime + .4, .03);
  };

  // ---- the lights: halos and beams, one mesh in the glow scene; brake halos by day in the world -------------------------
  const MAXQ = 64 * 6;   // quads: per car 2 halos + 2 beams + 2 tail halos
  const UV0 = [0, 0, 1, 0, 0, 1, 1, 1], put = (arr, o, p) => { arr[o] = p[0]; arr[o + 1] = p[1]; arr[o + 2] = p[2]; };
  function quadMesh(name, into, additive = true) {
    const g = new THREE.BufferGeometry(), pos = new Float32Array(MAXQ * 12), col = new Float32Array(MAXQ * 12), uv = new Float32Array(MAXQ * 8), idx = new Uint32Array(MAXQ * 6);
    for (let q = 0; q < MAXQ; q++) { uv.set([0, 0, 1, 0, 0, 1, 1, 1], q * 8); idx.set([q * 4, q * 4 + 1, q * 4 + 3, q * 4, q * 4 + 3, q * 4 + 2], q * 6); }
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setDrawRange(0, 0);
    const mat = new THREE.MeshBasicMaterial({ map: SOFT, vertexColors: true, transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, side: THREE.DoubleSide, fog: false });
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.name = name; m.renderOrder = 5; into.add(m);
    let q = 0;
    return { m, begin() { q = 0; }, end() { g.setDrawRange(0, q * 6); g.attributes.position.needsUpdate = true; g.attributes.color.needsUpdate = true; },
      // a quad by its four corners (0: near left, 1: near right, 2: far left, 3: far right) and a colour
      // (written number by number: it was four spread arrays and a uv array a quad, some hundreds of quads a frame at night)
      quad(p0, p1, p2, p3, rgb, uvs = null) {
        if (q >= MAXQ) return;
        const o = q * 12;
        put(pos, o, p0); put(pos, o + 3, p1); put(pos, o + 6, p2); put(pos, o + 9, p3);
        for (let v = 0; v < 4; v++) put(col, o + v * 3, rgb);
        uv.set(uvs ?? UV0, q * 8); g.attributes.uv.needsUpdate = true;
        q++;
      } };
  }
  const SOFT = (() => {   // a soft round spot: white in the middle fading to nothing at the rim
    const cv = document.createElement("canvas"); cv.width = cv.height = 64;
    const x = cv.getContext("2d", { willReadFrequently: true }), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.25, "rgba(255,255,255,.55)"); gr.addColorStop(1, "rgba(255,255,255,0)");
    x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
  })();
  const night = quadMesh("car lights", glowScene), day = quadMesh("brake lights", scene);
  const _m = new THREE.Matrix4(), _v = new THREE.Vector3(), camR = new THREE.Vector3(), camU = new THREE.Vector3();
  const toWorld = (c, p) => _v.set(...p).applyMatrix4(c.obj.matrixWorld).toArray();
  // a camera-facing spot: its corners at -+r -+u (the same sums, in the same order, as the vectors made them)
  const HC = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]];
  function halo(into, at, size, rgb) {
    const r = [camR.x * size, camR.y * size, camR.z * size], u = [camU.x * size, camU.y * size, camU.z * size];
    for (let k = 0; k < 4; k++) for (let i = 0; i < 3; i++) HC[k][i] = (k & 1 ? at[i] + r[i] : at[i] - r[i]) + (k & 2 ? u[i] : -u[i]);
    into.quad(HC[0], HC[1], HC[2], HC[3], rgb);
  }
  // a headlight's beam: a fan of road ahead, from the lamp out to ~28 m, each row laid on the ground there
  function beam(c, lamp, k) {
    const [fx, fz] = fwd(c), [sx, sz] = side(c), at = toWorld(c, lamp), rows = 6, reach = 26, rgb = [.9 * k, .82 * k, .6 * k];
    let prev = null;
    for (let i = 0; i <= rows; i++) {
      const d = 1.2 + reach * (i / rows) ** 1.4, half = .6 + d * .32, mx = at[0] + fx * d, mz = at[2] + fz * d;
      const row = [-1, 1].map((s) => { const x = mx + sx * half * s, z = mz + sz * half * s; return [x, ground(x, z) + .06, z]; });
      if (prev) {
        const v0 = .5 + .5 * (i - 1) / rows, v1 = .5 + .5 * i / rows;   // (the spot's lower half: bright near, gone at the far end)
        night.quad(prev[0], prev[1], row[0], row[1], rgb, [0, v0, 1, v0, 0, v1, 1, v1]);
      }
      prev = row;
    }
  }
  function drawLights(camera, dark) {
    camera.matrixWorld.extractBasis(camR, camU, _v);
    night.begin(); day.begin();
    const lit = dark > .3, kN = Math.min(1, (dark - .25) * 3);
    for (const c of cars) {
      c.lights = c.engine && lit;
      const near = Math.hypot(c.x - camera.position.x, c.z - camera.position.z) < 220;
      for (const m of c.lamps.lit) m.visible = c.engine && (m.userData.kind === "head" ? true : c.lights || c.braking);
      if (!near) continue;
      if (c.lights && kN > 0) {
        for (const h of c.lamps.head) { halo(night, toWorld(c, h), .45, [kN, kN * .95, kN * .8]); beam(c, h, kN * .55); }
        for (const h of c.lamps.tail) halo(night, toWorld(c, h), c.braking ? .5 : .28, c.braking ? [kN, .1 * kN, .05 * kN] : [.6 * kN, .05 * kN, .03 * kN]);
      }
      if (c.braking && !lit) for (const h of c.lamps.tail) halo(day, toWorld(c, h), .3, [.9, .08, .04]);
    }
    night.end(); day.end();
  }

  // ---- the step ----------------------------------------------------------------------------------------------------
  let you = null, dyawAcc = 0;
  const H = 1 / 120;
  function laneCar(c, dt) {   // the traffic: on round its lane, slowing behind whatever is ahead of it
    const [fx, fz] = fwd(c);
    let gap = 1e9;
    for (const o of all) {
      if (o === c || (o.kind === "prop" && o.down)) continue;
      const dx = o.x - c.x, dz = o.z - c.z, along = dx * fx + dz * fz, across = Math.abs(dx * fz - dz * fx);
      if (along > 0 && across < 2.2) gap = Math.min(gap, along - c.L - (o.L ?? o.r ?? 0));
    }
    if (busy(c.x + fx * (c.L + 3), c.z + fz * (c.L + 3))) gap = Math.min(gap, 3.5);   // (someone on the road ahead: it stops short)
    const target = gap < DRIVE.laneGap ? Math.max(0, DRIVE.laneSpeed * (gap - 3) / (DRIVE.laneGap - 3)) : DRIVE.laneSpeed;
    const v0 = c.v ?? 0, v = v0 + Math.max(-DRIVE.brake * dt, Math.min(DRIVE.accel * dt, target - v0));
    c.braking = v < v0 - .5 * dt;
    c.v = v; c.s = (c.s + v * dt) % lane.total;
    const [x, z] = lane.at(c.s), yaw = lane.heading(c.s);
    c.vx = (x - c.x) / dt; c.vz = (z - c.z) / dt; c.w = wrap(yaw - c.yaw) / dt;
    c.x = x; c.z = z; c.yaw = yaw;
    c.steer = Math.max(-1, Math.min(1, c.w * c.spec.wheelbase / Math.max(1, v) / DRIVE.steerMax));
  }
  function remoteCar(c, dt) {   // a peer's car: their last state carried on by its velocity, the car eased onto it
    const n = c.net, k = Math.min(1, dt * 8);
    n.x += n.vx * dt; n.z += n.vz * dt; n.yaw += n.w * dt;
    c.vx = n.vx; c.vz = n.vz; c.w = n.w; c.steer = n.steer; c.braking = n.braking;
    c.x += (n.x - c.x) * k + c.vx * dt * (1 - k); c.z += (n.z - c.z) * k + c.vz * dt * (1 - k); c.yaw += wrap(n.yaw - c.yaw) * k;
  }
  function free(c) { if (c.mode === "lane") { c.mode = "free"; c.still = 0; c.wasLane = true; } }
  function step(dt, drive, camera) {
    for (const c of cars) {
      if (c.mode === "lane") laneCar(c, dt);
      else if (c.mode === "remote") remoteCar(c, dt);
      else { driveStep(c, dt, c === you ? drive : null); c.thr = c === you ? drive?.throttle ?? 0 : 0; }
    }
    for (const b of all) if (b.kind === "prop" && !b.carried && (b.vx || b.vz || b.w)) propStep(b, dt);
    // move the free bodies; a car that meets the world is put back and bounced off it
    for (const b of all) {
      if (b.kind === "car" && (b.mode === "lane" || b.mode === "remote")) continue;
      if (b.carried || (!b.vx && !b.vz && !b.w)) continue;   // (a pallet on the forks: where the truck puts it, below)
      const ox = b.x, oz = b.z, oy = b.yaw;
      b.x += b.vx * dt; b.z += b.vz * dt; b.yaw += b.w * dt;
      if (b === you) dyawAcc += b.w * dt;
      const y = b.kind === "car" ? b.y : ground(b.x, b.z);
      const hits = b.kind === "car" ? corners(b).filter(([x, z]) => blocked(x, z, y)) : blocked(b.x, b.z, y) ? [[b.x, b.z]] : [];
      if (hits.length) {
        b.x = ox; b.z = oz; if (b === you) dyawAcc -= b.yaw - oy; b.yaw = oy;
        let nx = 0, nz = 0; for (const [x, z] of hits) { nx += b.x - x; nz += b.z - z; }
        const l = Math.hypot(nx, nz) || 1, n = [nx / l, nz / l];
        const p = [hits.reduce((s, q) => s + q[0], 0) / hits.length, hits.reduce((s, q) => s + q[1], 0) / hits.length];
        // (bounced off along the normal, its speed scrubbed and its turn damped -- the world is immovable, and a car glancing
        //  off a wall does not spin as one struck by another car does)
        const k = impulse(b, null, n, p, b.kind === "car" ? DRIVE.eWorld : .3);
        if (b.kind === "car") { b.vx *= .85; b.vz *= .85; b.w *= .5; if (k > 2.5) { b.hit = Math.max(b.hit, k); bang(k); } }
      }
    }
    for (const c of cars) if (c.load) forkLoad(c, 0);   // (the pallet on the forks: carried where the truck went)
    // body against body
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j];
      if (a.kind === "prop" && b.kind === "prop") continue;
      if (a.carried || b.carried) continue;   // (a pallet up on the forks: over the others' heads)
      if (Math.abs(a.x - b.x) > 9 || Math.abs(a.z - b.z) > 9) continue;
      const car = a.kind === "car" ? a : b, other = car === a ? b : a;
      // (two lane cars queued nose to tail: neither moves the other -- skipped before their boxes are built)
      if (fixed(car) && fixed(other)) continue;
      if (other.kind === "car") { const R = car.rad + other.rad, dx = car.x - other.x, dz = car.z - other.z; if (dx * dx + dz * dz > R * R) continue; }
      if (other.pallet && car.spec.forks && forkFace(car, other)) continue;   // (a pallet ahead of a forklift: the forks slide under it)
      const hit = other.kind === "car" ? boxes(other, car) : boxDisc(car, other);   // (normal: from car toward other / from other's partner)
      if (!hit) continue;
      // the bodies apart (by their masses: a lane car stands firm until it is knocked free)
      const n = hit.n, ma = fixed(car) ? Infinity : car.mass, mb = fixed(other) ? Infinity : other.mass;
      // (boxes(other, car) gives the normal from car to other; boxDisc the normal from car to the prop: both push other along +n)
      const wa = ma === Infinity ? 0 : mb === Infinity ? 1 : mb / (ma + mb), wb = 1 - wa;
      car.x -= n[0] * hit.depth * wa; car.z -= n[1] * hit.depth * wa; other.x += n[0] * hit.depth * wb; other.z += n[1] * hit.depth * wb;
      const rel = (car.vx - other.vx) * n[0] + (car.vz - other.vz) * n[1];
      if (rel <= 0) continue;   // (parting)
      if (car.mode === "lane" && rel > 1.2) free(car);
      if (other.mode === "lane" && rel > 1.2) free(other);
      const k = impulse(other, car, n, hit.p, other.kind === "car" ? DRIVE.e : .5, fixed(other), fixed(car));   // (a lane car: immovable, left as it is)
      if (other.kind === "prop" && !other.down && !other.pallet && k > DRIVE.prop.topple) { other.down = true; other.fall = Math.atan2(other.vz, other.vx); }
      if (other.kind === "car" && k > 2.5) { car.hit = other.hit = k; bang(k); }
    }
  }
  // where a car stands: on the ground under its wheels, pitched and rolled by it
  const _q = new THREE.Quaternion(), _e = new THREE.Euler();
  // (A CAR AT REST IS NOT PLACED AGAIN, 2026-12-02: every car, the parked ones too, was set on the ground every frame --
  //  nineteen ground heights, a closure or three and their arrays a car: ~360 MB of garbage in 30 s of a modern town,
  //  which keeps V8's heap the larger. One whose place, heading and steering are as they were when it last came to rest
  //  stands where it stood.)
  function place(c, dt) {
    if (c._rest && c.x === c._px && c.z === c._pz && c.yaw === c._pyaw && c.steer === c._pst && c.lift === c._plift) {
      if (c.kind === "car" && c.mode === "free" && c !== you) c.still += dt;   // (as below: it stands still)
      return;
    }
    const [fx, fz] = fwd(c), [sx, sz] = side(c), wb = c.spec.wheelbase / 2, tw = c.W * .85, ox = c.x + fx * c.cx, oz = c.z + fz * c.cx;
    const h = (a, s) => ground(ox + fx * wb * a + sx * tw * s, oz + fz * wb * a + sz * tw * s);
    const fl = h(1, -1), fr = h(1, 1), rl = h(-1, -1), rr = h(-1, 1);
    // (clamped: a bank steeper than ~33 degrees under one side is a kerb or a ditch, not a slope it lies on)
    const lim = (v) => Math.max(-.6, Math.min(.6, v));
    c.pitch = lim(Math.atan2((fl + fr) - (rl + rr), 4 * wb)); c.roll = lim(Math.atan2((fl + rl) - (fr + rr), 4 * tw));
    // the plane through the wheels' mean, so tilted -- then lifted until no wheel and no part of the body is in the ground:
    // on a hill steeper than the clamp, at a hollow's foot or over a crest the four wheels' mean alone sinks an end, or
    // its middle, into the slope (a walker stands on the ground under its feet; a car's ends reach out over it)
    let yT = (fl + fr + rl + rr) / 4;
    const tp = Math.tan(c.pitch), tr = Math.tan(c.roll), under = c.wheelR * .5;
    const over = (a, s, clr) => ground(ox + fx * a + sx * s, oz + fz * a + sz * s) - clr - (yT + a * tp - s * tr);   // (clr: how high that point rides over the plane)
    let lift = Math.max(over(wb, -tw, 0), over(wb, tw, 0), over(-wb, -tw, 0), over(-wb, tw, 0));
    for (const a of [-1, -.5, 0, .5, 1]) for (const s of [-1, 0, 1]) lift = Math.max(lift, over(c.L * a, c.W * .8 * s, under));
    yT += Math.max(0, lift);
    c.y = yT > c.y ? yT : c.y + (yT - c.y) * Math.min(1, dt * 20);   // (up at once -- never into a rise -- down eased)
    c._rest = Math.abs(yT - c.y) < 1e-4 && Math.hypot(c.vx, c.vz) < 1e-6; c._px = c.x; c._pz = c.z; c._pyaw = c.yaw; c._pst = c.steer; c._plift = c.lift;
    c.obj.position.set(c.x, c.y - c.cx * tp, c.z);   // (the plane is at c.y under the footprint's middle, cx ahead of the origin)
    c.obj.quaternion.copy(_q.setFromEuler(_e.set(c.roll, c.yaw, c.pitch, "YZX")));   // (turned, then pitched, then rolled about its own length)
    c.obj.userData.setDrive?.("steer", c.steer);
    if (c.lift !== undefined) c.obj.userData.setDrive?.("lift", c.lift);   // (the forklift's mast and forks)
    // the wheels ROLL by the way gone along the car (a half turn either way of the `roll` param: wrapped -1..1)
    c.spin -= (c.vx * fx + c.vz * fz) * dt / c.wheelR;
    c.obj.userData.setDrive?.("roll", ((c.spin / Math.PI + 1) % 2 + 2) % 2 - 1);
    if (c.kind === "car" && c.mode === "free" && c !== you) {   // a free car of the traffic, stood still out of your way: back to its lane
      c.still = Math.hypot(c.vx, c.vz) < .1 ? c.still + dt : 0;
    }
  }
  function placeProp(p, dt) {
    if (p.carried) {   // (on the forks: as high as they are over the ground under the truck)
      p.obj.position.set(p.x, p.carried.y + p.lift, p.z); p.obj.rotation.set(0, p.yaw, 0); return;
    }
    p.obj.position.set(p.x, ground(p.x, p.z) + (p.down ? p.r * .9 : 0), p.z);
    if (p.down) { p.tip = Math.min(Math.PI / 2, (p.tip ?? 0) + dt * 6); p.obj.rotation.set(0, 0, 0); p.obj.rotateY(-p.fall); p.obj.rotateZ(-p.tip); p.obj.position.y = ground(p.x, p.z) + p.r * Math.sin(p.tip); }
    else p.obj.rotation.set(0, p.yaw, 0);
  }
  function rejoin(c, camera) {   // stood long enough, far from you: back onto the nearest point of the lane, heading on round it
    if (!lane || c.still < DRIVE.rejoin || Math.hypot(c.x - camera.position.x, c.z - camera.position.z) < 60) return;
    let best = 0, bd = Infinity;
    for (let s = 0; s < lane.total; s += 2) { const [x, z] = lane.at(s), d = Math.hypot(x - c.x, z - c.z); if (d < bd) { bd = d; best = s; } }
    c.mode = "lane"; c.s = best; c.v = 0; c.engine = true; c.still = 0;
  }

  let acc = 0;
  return {
    cars, props, all,
    get driving() { return you; },
    update(dt, { dark = 0, camera, drive = null }) {
      acc += Math.min(dt, .1);
      dyawAcc = 0;
      while (acc >= H) { step(H, drive, camera); acc -= H; }
      for (const c of cars) { place(c, dt); if (c.home !== false && c.mode === "free" && c.wasLane) rejoin(c, camera); c.hit *= Math.exp(-dt * 4); }
      for (const p of props) placeProp(p, dt);
      for (const c of cars) c.obj.updateMatrixWorld();
      if (you) you.dyaw = dyawAcc;
      drawLights(camera, dark);
      sound(you, dt);
    },
    // the car in reach: you beside it (within 2 m of its side or ends), looking at it
    near(x, z, fx, fz) {
      let best = null, bd = 3.2;
      for (const c of cars) {
        const dx = c.x - x, dz = c.z - z, d = Math.hypot(dx, dz);
        if (d > bd || (dx * fx + dz * fz) / Math.max(d, .01) < .2) continue;
        if ((c.mode === "lane" && Math.hypot(c.vx, c.vz) > .5) || c.mode === "remote") continue;   // (not one going by, nor a peer's)
        best = c; bd = d;
      }
      return best;
    },
    enter(c) {
      if (c.mode === "lane") { c.wasLane = false; }
      c.mode = "free"; c.engine = true; c.home = false; you = c; c.vx = c.vz = c.w = 0;
      c.obj.userData.setOpen?.(.9, "door0"); setTimeout(() => c.obj.userData.setOpen?.(0, "door0"), 700);
    },
    leave(c) {   // out of the driver's door, onto the ground beside it -- or the other side, or behind
      you = null; c.engine = false; c.steer = 0;
      const [fx, fz] = fwd(c), [sx, sz] = side(c);
      c.obj.userData.setOpen?.(.9, "door0"); setTimeout(() => c.obj.userData.setOpen?.(0, "door0"), 900);
      for (const [a, s] of [[c.seat[0], -(c.W + .7)], [c.seat[0], c.W + .7], [-c.L - .8 + c.cx, 0], [c.L + .8 + c.cx, 0]]) {
        const x = c.x + fx * a + sx * s, z = c.z + fz * a + sz * s;
        if (!blocked(x, z, ground(x, z))) return [x, z];
      }
      return [c.x + sx * -(c.W + .7), c.z + sz * -(c.W + .7)];
    },
    // the driver's eye in the world, and how far the car has turned this frame
    seat(c, behind = false) {
      if (behind) {   // the chase view: up and behind it
        const [fx, fz] = fwd(c);
        return { x: c.x - fx * 8.5, y: c.y + 3.2, z: c.z - fz * 8.5, dyaw: c.dyaw };
      }
      const p = toWorld(c, [c.seat[0] + DRIVE.eye[0], c.seat[1] + DRIVE.eye[1], c.seat[2]]);
      return { x: p[0], y: p[1], z: p[2], dyaw: c.dyaw };
    },
    state: (c) => ({ x: +c.x.toFixed(2), z: +c.z.toFixed(2), yaw: +c.yaw.toFixed(3), vx: +c.vx.toFixed(2), vz: +c.vz.toFixed(2), w: +c.w.toFixed(3),
                     steer: +c.steer.toFixed(2), braking: c.braking ? 1 : 0 }),
    remote(c, st) {
      if (!st) { if (c.mode === "remote") { c.mode = "free"; c.engine = false; c.steer = 0; c.braking = false; c.vx = c.vz = c.w = 0; delete c.net; } return; }
      if (c === you) return;   // (yours here: a stale op from before you got in)
      if (c.mode !== "remote") { c.mode = "remote"; c.engine = true; c.home = false; c.wasLane = false; c.x = st.x; c.z = st.z; c.yaw = st.yaw; }
      c.net = { ...st, braking: !!st.braking };
    },
    speed: (c) => Math.hypot(c.vx, c.vz) * Math.sign((c.vx * Math.cos(c.yaw) - c.vz * Math.sin(c.yaw)) || 1),
    horn,
    // for walking: a car is in the way (its box, grown by r)
    hitsCar(x, z, r = .25) {
      for (const c of cars) {
        const [fx, fz] = fwd(c), [sx, sz] = side(c), dx = x - c.x - fx * c.cx, dz = z - c.z - fz * c.cx;
        if (Math.abs(dx * fx + dz * fz) < c.L + r && Math.abs(dx * sx + dz * sz) < c.W + r) return true;
      }
      return false;
    },
  };
}
