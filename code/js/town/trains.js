// THE TRAIN ON THE BRANCH LINE (2026-12-31; land/railway.js lays the line): its track, its level crossings' barriers, and a train
// that runs between the two stations by the world's clock -- the same place at the same time for everyone in the world. You walk
// in from the platform while its doors stand open, and ride: its carriages are moving floors (index.html `movers`), solid where
// they are solid (walls, seats, the shut doors).
//
//   const trains = createTrains({ scene, line, crossings, train: "steam" | "diesel", item: { group, jointed, instanced }, rider, cars, audio, light })
//     line: plan.rail; crossings: plan.crossings; rider(seed) -> { an, sitAt(y) } a seated figure or null
//   trains.place(t)          every frame: the train where the clock has it
//   trains.update(dt, eye)   its sound, near the eye { x, y, z }
//   trains.push(x, z, y, r)  -> [dx, dz] out of the way of a moving train for a body at x, z, or null
//   trains.movers, trains.posts [{ x, z, r, top }], trains.state { s, v, doors, at }
import * as THREE from "three";
import { attribute, uniform, uv, smoothstep, float } from "three/tsl";
import { lineAt, RAIL } from "../land/railway.js";

const BAY = 1.2, CHUNK = 48;                                                      // (track-bay's length; bays drawn as one)
const STOP = { dwell: 26, doors: 1.6, shift: 4 };                                 // (s at a platform, s the doors take, m the train's middle stands past the platform's)
const CROSS = { off: 3.4, before: 9, swing: 2.2, least: 3 };                      // (barrier from the track's middle; s it is down before the train; s to swing; the road that gets one)
const KINDS = {
  steam: { cars: ["steam-locomotive", "carriage", "carriage"], v: 11, a: .45, whistle: [622, 740, 932], stack: [6.7, 4.35] },
  diesel: { cars: ["diesel-locomotive", "carriage", "carriage"], v: 17, a: .6, whistle: [311, 392, 466] },
};
// the inside of items/modern/rail/carriage, in its own frame (code/tools/modern/rail.py carriage): the floor over the rail, half the
// length and the width inside, the doors' middles and half width, where the seats begin either side of the aisle and end
const SALOON = { floor: 1.25, L: 12.95, W: 1.41, door: 11.9, gap: .44, aisle: .3, seats: 10.35, seatTop: .46, tall: 2.2, bay: 1.89, seat: .79 };

// THE TIMETABLE: where the train's middle stands at time t, on a shuttle from s0 to s1 and back -> { s, v (signed), at (0|1|null), rest (s since it stopped), left (s until it goes) }
export function timetable({ s0, s1, v, a }) {
  const D = s1 - s0, ta = Math.min(v / a, Math.sqrt(D / a)), da = a * ta * ta / 2, run = 2 * ta + (D - 2 * da) / (a * ta), half = STOP.dwell + run;
  const gone = (u) => (u < ta ? [a * u * u / 2, a * u] : u > run - ta ? [D - a * (run - u) ** 2 / 2, a * (run - u)] : [da + (u - ta) * a * ta, a * ta]);
  return { run, cycle: 2 * half, at(t) {
    t = ((t % (2 * half)) + 2 * half) % (2 * half); const back = t >= half, u = back ? t - half : t;
    if (u < STOP.dwell) return { s: back ? s1 : s0, v: 0, at: back ? 1 : 0, rest: u, left: STOP.dwell - u };
    const [d, w] = gone(u - STOP.dwell);
    return { s: back ? s1 - d : s0 + d, v: back ? -w : w, at: null, rest: 0, left: 0 };
  } };
}
export const doorsAt = (q) => (q.at === null ? 0 : Math.max(0, Math.min(1, (q.rest - .8) / STOP.doors, (q.left - 1.2) / STOP.doors)));

// where one can stand in a carriage and what bars the way: `open` whether its doors do
const footingOf = (car) => ({
  floorsAt: (x, z) => (Math.abs(x) < SALOON.L && Math.abs(z) < SALOON.W + (nearDoor(x) ? .22 : 0) ? [SALOON.floor] : []),
  bars(x, z, y, tall = 1.7) {
    const X = Math.abs(x), Z = Math.abs(z), out = .24;
    if (X > SALOON.L + .4 || Z > SALOON.W + out || y > 4 || y + tall < .3) return false;
    const door = car.open && nearDoor(x);
    if (y < SALOON.floor - .55) return true;                                       // (from the track: the frames and the wheels)
    if (Z > SALOON.W - out) return !door;
    if (y < SALOON.floor - .06) return !door;
    return X > SALOON.L - out || (X < SALOON.seats && Z > SALOON.aisle && y < SALOON.floor + SALOON.seatTop - .02 + (Z > 1 ? 9 : 0));
  },
});
const nearDoor = (x) => Math.abs(Math.abs(x) - SALOON.door) < SALOON.gap;

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _one = new THREE.Vector3(1, 1, 1);
const poseAt = (line, s, out = {}) => Object.assign(out, lineAt(line, s));

function layTrack(scene, line, item) {
  const n = Math.floor(line.length / BAY), group = new THREE.Group(); group.name = "railway track";
  for (let k0 = 0; k0 < n; k0 += CHUNK) {
    const count = Math.min(CHUNK, n - k0), bays = item.instanced("items/modern/infra/track-bay", count);
    for (let k = 0; k < count; k++) { const q = lineAt(line, (k0 + k + .5) * BAY); bays.set(k, _m.compose(_p.set(q.x, q.y, q.z), _q.setFromEuler(_e.set(0, q.h, q.pitch, "YZX")), _one)); }
    bays.commit();
    for (const im of bays.root.children) { im.computeBoundingSphere(); im.frustumCulled = true; im.userData.noMerge = true; }
    group.add(bays.root);
  }
  scene.add(group);
  for (const [s, turn] of [[-3, Math.PI], [line.length + 3, 0]]) {   // the buffer stops, each on its own ten metres of track (its rail top .642 over its foot)
    const q = lineAt(line, s < 0 ? 0 : line.length), o = s < 0 ? s : s - line.length, b = item.group("items/modern/infra/buffer-stop");
    b.position.set(q.x + Math.cos(q.h) * o, q.y + RAIL.top - .642, q.z - Math.sin(q.h) * o); b.rotation.y = q.h + turn; scene.add(b);
  }
}

// a pair of half barriers at every road over the line, down before the train and up behind it
function createBarriers(scene, crossings, item, table) {
  const list = crossings.filter((c) => c.w >= CROSS.least).flatMap((c) => [0, Math.PI].map((turn) => {
    const h = c.yaw + turn, side = c.w / 2 + .5, x = c.x - Math.cos(h) * CROSS.off + Math.sin(h) * side, z = c.z + Math.sin(h) * CROSS.off + Math.cos(h) * side;
    const g = item.jointed("items/modern/infra/crossing-barrier"); g.position.set(x, c.y - .06, z); g.rotation.y = h + Math.PI; scene.add(g);
    return { g, x, z, s: c.s, open: -1 };
  }));
  const halfTrain = 40, near = (t, s) => { const q = table.at(t); return Math.abs(q.s - s) < halfTrain; };
  return { list, place(t) { for (const b of list) {
    let down = 0; for (let u = -CROSS.swing; u <= CROSS.before && !down; u += .7) if (near(t + u, b.s)) down = 1;
    b.want = down ? 0 : 1; const last = b.t ?? t; b.t = t;
    const o = b.open < 0 ? b.want : b.open + Math.sign(b.want - b.open) * Math.min(Math.abs(b.want - b.open), Math.abs(t - last) / CROSS.swing);
    if (o !== b.open) b.g.userData.setOpen(b.open = o);
  } } };
}

// THE STEAM: puffs left behind where the chimney was, each growing and thinning as it ages -- all from the clock
function createSteam(scene, light) {
  const N = 26, LIFE = 5.2, g = new THREE.PlaneGeometry(1, 1), fade = new THREE.InstancedBufferAttribute(new Float32Array(N), 1); g.setAttribute("fade", fade);
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false }), r = uv().sub(.5).length();
  m.colorNode = light ? light.mul(.92) : uniform(new THREE.Color(.9, .9, .9)); m.opacityNode = smoothstep(float(.5), float(.12), r).mul(attribute("fade", "float"));
  const mesh = new THREE.InstancedMesh(g, m, N); mesh.frustumCulled = false; mesh.name = "locomotive steam"; mesh.userData.noMerge = true; scene.add(mesh);
  return (t, from, eye) => {   // (from(t) -> the chimney's mouth and how hard it works, at that time)
    for (let k = 0; k < N; k++) {
      const gap = LIFE / N, born = Math.floor(t / gap) * gap - k * gap, age = t - born, u = age / LIFE, w = from(born), size = .5 + 2.6 * Math.sqrt(u), j = Math.sin(born * 91.7);
      _p.set(w.x + j * .5 * u, w.y + 3.4 * Math.sqrt(u) + age * .35, w.z + Math.cos(born * 57.3) * .5 * u);
      _m.lookAt(_p.clone().set(eye.x, eye.y, eye.z), _p, THREE.Object3D.DEFAULT_UP).setPosition(_p); _m.scale(_one.set(size, size, size)); _one.set(1, 1, 1);
      mesh.setMatrixAt(k, _m); fade.array[k] = (.12 + .6 * w.work) * Math.min(1, age * 5) * (1 - u) ** 1.4;
    }
    mesh.instanceMatrix.needsUpdate = true; fade.needsUpdate = true;
  };
}

// the wheels over the joints, the engine, and its call as it leaves
function createSound(audio, kind) {
  let S = null;
  const build = (AC) => {
    const len = AC.sampleRate * 2, buf = AC.createBuffer(1, len, AC.sampleRate), d = buf.getChannelData(0); let b = 0; for (let i = 0; i < len; i++) { b += (Math.random() * 2 - 1 - b) * .08; d[i] = b * 3; }
    const src = AC.createBufferSource(), f = AC.createBiquadFilter(), beat = AC.createGain(), g = AC.createGain(); src.buffer = buf; src.loop = true; f.type = "lowpass"; f.frequency.value = 420; g.gain.value = 0;
    src.connect(f); f.connect(beat); beat.connect(g); g.connect(AC.destination); src.start(); return { AC, f, beat, g };
  };
  return {
    run(v, near, d) { const AC = audio(); if (!AC || (!S && near <= 0)) return; S ??= build(AC); S.g.gain.setTargetAtTime(near * Math.min(1, v / 9) * .5, AC.currentTime, .2); S.f.frequency.setTargetAtTime(260 + 30 * v, AC.currentTime, .3); S.beat.gain.setTargetAtTime(.55 + .45 * Math.max(0, Math.cos(d * 2 * Math.PI / 9)) ** 6, AC.currentTime, .02); },
    call(near) { const AC = audio(); if (!AC || near <= 0) return; const g = AC.createGain(); g.gain.value = 0; g.connect(AC.destination); const t = AC.currentTime;
      for (const [a, b] of [[0, .5], [.75, 1.7]]) { g.gain.setTargetAtTime(.07 * near, t + a, .04); g.gain.setTargetAtTime(0, t + b, .08); }
      for (const fq of kind.whistle) { const o = AC.createOscillator(); o.type = kind.stack ? "triangle" : "sawtooth"; o.frequency.value = fq; o.connect(g); o.start(); o.stop(t + 2.4); } },
  };
}

export function createTrains({ scene, line, crossings = [], train = "diesel", item, rider = () => null, audio = () => null, light = null }) {
  const kind = KINDS[train], L = line.length;
  layTrack(scene, line, item);
  let at = 0;
  const cars = kind.cars.map((name, i) => {
    const coach = name === "carriage", g = (coach ? item.jointed : item.group)(`items/modern/rail/${name}`, { seed: 3 }), b = g.userData.built.bounds; scene.add(g);   // (one seed: a train of one livery)
    const long = b.hi[0] - b.lo[0], c = { name, coach, body: g, mid: at - long / 2 - (b.hi[0] + b.lo[0]) / 2, long, base: coach ? 9.5 : 5.2, yaw: 0, open: false, carry: { dx: 0, dz: 0, dyaw: 0 },
      halfL: coach ? SALOON.L : long / 2, halfW: SALOON.W, top: coach ? SALOON.floor : 4.2, riders: [] };
    if (coach) { c.footing = footingOf(c);
      for (let k = 0; k < 6; k++) { const q = rider(i * 100 + k * 7), n = (k * 5 + i * 3) % 11 - 5, f = k % 2 ? 1 : -1; if (q) c.riders.push({ ...q, at: [n * SALOON.bay + f * .6, q.sitAt(SALOON.floor + SALOON.seatTop), (k % 3 ? 1 : -1) * (SALOON.seat + (k % 4 < 2 ? .25 : -.25))], turn: f > 0 ? Math.PI : 0 }); } }
    at -= long - .5; return c;
  });
  const middle = at / 2, long = -at; for (const c of cars) c.mid -= middle;   // (each from the train's middle)
  const table = timetable({ s0: line.stations[0].s + STOP.shift, s1: line.stations[1].s + STOP.shift, v: kind.v, a: kind.a });
  const barriers = createBarriers(scene, crossings, item, table), steam = kind.stack ? createSteam(scene, light) : null, sound = createSound(audio, kind);
  const state = { s: 0, v: 0, doors: 0, at: 0, left: 0 }, A = {}, B = {};
  let was = null;
  const chimney = (t) => { const q = table.at(t), p = poseAt(line, q.s + cars[0].mid + kind.stack[0], A); return { x: p.x, y: p.y + RAIL.top + kind.stack[1], z: p.z, work: q.at === null ? Math.min(1, .35 + Math.abs(q.v) / kind.v) : .12 }; };

  function place(t, eye = null) {
    const q = table.at(t), doors = doorsAt(q); Object.assign(state, q, { doors });
    for (const c of cars) {
      const a = poseAt(line, q.s + c.mid + c.base, A), b = poseAt(line, q.s + c.mid - c.base, B), dx = a.x - b.x, dz = a.z - b.z, d = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx);
      const x = (a.x + b.x) / 2, z = (a.z + b.z) / 2;
      c.carry.dx += x - c.body.position.x; c.carry.dz += z - c.body.position.z; c.carry.dyaw += Math.atan2(Math.sin(yaw - c.yaw), Math.cos(yaw - c.yaw));
      c.yaw = yaw; c.body.position.set(x, (a.y + b.y) / 2 + RAIL.top, z); c.body.quaternion.setFromEuler(_e.set(0, yaw, Math.atan2(a.y - b.y, d), "YZX"));
      if (c.coach && doors !== c.doors) { c.doors = doors; c.open = doors > .85; c.body.userData.setOpen(doors); }
      for (const r of c.riders) { _p.set(...r.at).applyQuaternion(c.body.quaternion).add(c.body.position); r.an.position.copy(_p); r.an.rotY = yaw + r.turn; }
    }
    barriers.place(t);
    if (steam && eye) steam(t, chimney, eye);
  }
  place(0); for (const c of cars) Object.assign(c.carry, { dx: 0, dz: 0, dyaw: 0 });

  return {
    movers: cars, state, line, table, posts: barriers.list.map((b) => ({ x: b.x, z: b.z, r: .3, top: b.g.position.y + 3, on: () => true, by: "level crossing" })), place,
    update(dt, eye) {
      let d = Infinity; for (const c of cars) d = Math.min(d, Math.hypot(c.body.position.x - eye.x, c.body.position.z - eye.z));
      const near = Math.max(0, 1 - d / 130) ** 2; sound.run(Math.abs(state.v), near, state.s);
      if (was !== null && state.at === null) sound.call(near); was = state.at;
    },
    push(x, z, y, r) {
      if (Math.abs(state.v) < .2) return null;
      for (const c of cars) {
        const dx = x - c.body.position.x, dz = z - c.body.position.z, cs = Math.cos(c.yaw), sn = Math.sin(c.yaw), lx = dx * cs - dz * sn, lz = dx * sn + dz * cs, W = 1.6 + r;
        if (Math.abs(lx) > c.long / 2 + r || Math.abs(lz) > W || y > c.body.position.y + (c.coach ? SALOON.floor - .3 : 3)) continue;
        const o = (lz < 0 ? -W : W) - lz; return [sn * o, cs * o];
      }
      return null;
    },
  };
}
