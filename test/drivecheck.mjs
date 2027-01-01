// THE DRIVING CHECK: driving.js's physics run headless in node, no browser and no GPU -- three.js is the vendored core
// (code/vendor/three.core.js, mapped to "three" by the hook below), each car a bare group of the size of the family
// car. Each case drives the step as the game does (traffic.update at 60 fps) and checks what should come of it:
//
//   node test/drivecheck.mjs        -> one line a case, PASS or FAIL with the numbers; exit 1 if any failed
//
// speeding up and braking, a crash into a parked car (it is shoved, you lose speed), a litter bin knocked over (and a
// parking sign beside one), a wall
// bounced off, the street's spots (streetSpots: lamps every 35 m, their arms over the road, the bins clear of cars and
// lamps), the lights by day and by night, the brake lamps, and a peer's car driven over the network (driving.js
// remote: it follows their states, stands firm in a crash here, stands still once they get out); and the FORKLIFT
// (2026-12-22: driving.js FORKLIFT): its governed top speed, its rear steer (it turns left for A, about its front
// axle: that axle's wheels do not slide sideways, its tail swings out), a tight turn, the forks raised and lowered,
// a pallet picked up, carried and set down, and a pallet in front pushed by the carriage, not knocked over by the forks.
import { register } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
import path from "node:path";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const THREE_URL = pathToFileURL(path.join(HERE, "../code/vendor/three.core.js")).href;
register("data:text/javascript," + encodeURIComponent(
  `export async function resolve(s, c, next) { return s === "three" ? { url: ${JSON.stringify(THREE_URL)}, shortCircuit: true } : next(s, c); }`));
// (driving.js draws its soft lamp spot on a canvas once: a stand-in that takes the calls)
const ctx = new Proxy({}, { get: (t, k) => k === "createRadialGradient" ? () => ({ addColorStop() {} }) : () => {} });
globalThis.document = { createElement: () => ({ width: 0, height: 0, getContext: () => ctx }) };

const THREE = await import("three");
const { createTraffic, DRIVE, streetSpots, LAMP, FORKLIFT, PALLET } = await import(pathToFileURL(path.join(HERE, "../code/js/town/driving.js")).href);

// a car: a group the size of the hatchback (4.28 x 1.79 m), its driver's seat marker where the asset has it; the
// forklift's the size of items/modern/machines/forklift (its forks out in front), its one seat on its middle line
const makeCar = (path) => {
  const g = new THREE.Group();
  g.userData.built = path === FORKLIFT.path ? { bounds: { lo: [-1.64, 0, -.66], hi: [2.01, 2.3, .58] }, markers: [{ role: "seat", at: [-.55, 1.2, 0] }] }
                                            : { bounds: { lo: [-2.14, 0, -.9], hi: [2.14, 1.46, .9] }, markers: [{ role: "seat", at: [-.25, .61, -.37] }] };
  return g;
};
const camera = new THREE.PerspectiveCamera();
const world = (o = {}) => createTraffic({ scene: new THREE.Scene(), glowScene: new THREE.Scene(), makeCar, ground: () => 0, blocked: o.blocked ?? (() => false),
  parked: o.parked ?? [[0, 0, 0]], props: o.props ?? [], n: 0, extra: o.extra ?? [] });
// the forklift alone at the origin heading +x (no parked car), and pallets: props of the pallet kind
const truck = (props = []) => { const T = world({ parked: [], props, extra: [{ spec: FORKLIFT, x: 0, z: 0, yaw: 0 }] }); T0 = T; return [T, T.cars[0]]; };
const pallet = (x, z, yaw = 0) => ({ obj: new THREE.Group(), x, z, yaw, r: PALLET.r, mass: PALLET.loaded, pallet: true });
const run = (T, secs, drive = null, dark = 0) => { for (let i = 0; i < secs * 60; i++) T.update(1 / 60, { dark, camera, drive }); };
const fwd = (c) => T0.speed(c);
let T0, failed = 0;
const check = (name, ok, info) => { console.log(`${ok ? "PASS" : "FAIL"}  ${name}  ${info}`); if (!ok) failed++; };

{ // speeding up, then braking to a stop
  const T = T0 = world(), c = T.cars[0]; T.enter(c);
  run(T, 4, { throttle: 1 });
  const v4 = fwd(c);
  let t = 0;   // (S brakes, and once stopped backs it up: held only until it stands)
  while (T.speed(c) > .05 && t < 5) { run(T, 1 / 60, { brake: 1 }); t += 1 / 60; }
  run(T, 1);
  check("accelerate 4 s", v4 > 11 && v4 < 15.5, `${(v4 * 3.6).toFixed(0)} km/h (accel ${DRIVE.accel} m/s2 less drag)`);
  check("brake to a stop", t < v4 / DRIVE.brake + .3 && Math.abs(T.speed(c)) < .1, `${t.toFixed(2)} s to stop from ${v4.toFixed(1)} m/s (${DRIVE.brake} m/s2)`);
}
{ // a crash: at ~10 m/s into a parked car 25 m ahead (its tail ~21 m off your nose)
  const T = T0 = world({ parked: [[0, 0, 0], [25, 0, 0]] }), [a, b] = T.cars; T.enter(a);
  run(T, 3, { throttle: 1 });
  const before = T.speed(a);
  let hit = 0; for (let i = 0; i < 90; i++) { run(T, 1 / 60, { throttle: 0 }); hit = Math.max(hit, a.hit); }
  check("crash shoves the parked car", b.x > 26, `it moved to x ${b.x.toFixed(2)} (from 25)`);
  check("crash slows you", T.speed(a) < before * .7 && hit > 2.5, `${before.toFixed(1)} -> ${T.speed(a).toFixed(1)} m/s; blow ${hit.toFixed(1)}`);
}
{ // a litter bin in the way: knocked, and over above the topple speed
  const bin = { obj: new THREE.Group(), x: 10, z: 0, r: .32, mass: 30 };
  const T = T0 = world({ props: [bin] }), c = T.cars[0]; T.enter(c);
  run(T, 3.5, { throttle: 1 });
  check("bin knocked over", bin.down && Math.hypot(bin.x - 10, bin.z) > .5, `down ${bin.down}, at ${bin.x.toFixed(1)}, ${bin.z.toFixed(1)}`);
}
{ // a parking sign (12 kg on its thin pole) beside a bin: both go over (a car's tonne gives either about the same speed)
  const sign = { obj: new THREE.Group(), x: 10, z: .5, r: .15, mass: 12 }, bin = { obj: new THREE.Group(), x: 10, z: -.5, r: .32, mass: 30 };
  const T = T0 = world({ props: [sign, bin] }), c = T.cars[0]; T.enter(c);
  run(T, 3.5, { throttle: 1 });
  check("sign and bin knocked over", sign.down && bin.down && Math.hypot(sign.x - 10, sign.z - .5) > .5, `sign at ${sign.x.toFixed(1)}, ${sign.z.toFixed(1)}; bin at ${bin.x.toFixed(1)}, ${bin.z.toFixed(1)}`);
}
{ // a wall at x 15: bounced off it, not through
  const T = T0 = world({ blocked: (x) => x > 15 }), c = T.cars[0]; T.enter(c);
  run(T, 4, { throttle: 1 });
  check("wall stops the car", c.x + c.L < 15.3, `front at ${(c.x + c.L).toFixed(2)}, ${T.speed(c).toFixed(1)} m/s`);
}
{ // the lights: headlamps lit by night with the engine running, not by day; the brake lamps when braking
  const T = T0 = world(), c = T.cars[0]; T.enter(c);
  run(T, .5, null, 0); const day = c.lights;
  run(T, .5, null, 1); const night = c.lights;
  run(T, 2, { throttle: 1 }, 1); run(T, .2, { brake: 1 }, 1); const brakes = c.braking;
  const [x, z] = T.leave(c); run(T, .5, null, 1);
  check("lights by night only", !day && night, `day ${day}, night ${night}`);
  check("brake lamps", brakes, `braking ${brakes}`);
  check("lights off when parked", !c.lights && !c.engine, `out at ${x.toFixed(1)}, ${z.toFixed(1)}; lights ${c.lights}`);
}
{ // a peer drives car a east at 10 m/s (their states at 8 Hz) into parked car b
  const T = T0 = world({ parked: [[0, 0, 0], [20, 0, 0]] }), [a, b] = T.cars;
  let px = 0;
  for (let f = 0; f < 150; f++) {
    if (f % 8 === 0) T.remote(a, { x: px, z: 0, yaw: 0, vx: 10, vz: 0, w: 0, steer: 0, braking: 0 });
    px += 10 / 60; T.update(1 / 60, { camera });
  }
  check("remote car follows its driver", Math.abs(a.x - px) < .3 && a.mode === "remote", `${a.x.toFixed(2)} vs ${px.toFixed(2)}`);
  check("remote car shoves, stands firm", b.x > 20.5 && Math.abs(a.vx - 10) < .01, `b at ${b.x.toFixed(2)}`);
  check("nobody else gets in", T.near(a.x - 3, 0, 1, 0) !== a, "near() passes it over");
  T.remote(a, null); run(T, 1);
  check("released: it stands", a.mode === "free" && !a.engine && Math.hypot(a.vx, a.vz) < .1, `${a.mode}, ${Math.hypot(a.vx, a.vz).toFixed(2)} m/s`);
}
{ // the street's spots on a ring road 100 m round its middle: lamps every 35 m reaching over the road, props clear of all
  const R = 100, lane = { total: 2 * Math.PI * R, at: (s) => [R * Math.cos(s / R), -R * Math.sin(s / R)], heading: (s) => s / R + Math.PI / 2 };
  const off = (x, z) => Math.abs(Math.hypot(x, z) - R);   // (how far from the lane's line)
  const S = streetSpots({ lane, free: () => true, sides: [1, -1], park: 2.85, bin: 4.05, cars: 3, lamps: true, props: 8 });
  check("lamps every 35 m", S.lamps.length === Math.min(LAMP.most, Math.floor(lane.total / LAMP.every)), `${S.lamps.length} lamps on ${lane.total.toFixed(0)} m`);
  const over = S.lamps.every(({ x, z, yaw }) => off(x + Math.cos(yaw) * 1.8, z - Math.sin(yaw) * 1.8) < off(x, z) - 1.5);
  check("lamp arms over the road", over, S.lamps.slice(0, 2).map(({ x, z, yaw }) => `${off(x, z).toFixed(2)} -> ${off(x + Math.cos(yaw) * 1.8, z - Math.sin(yaw) * 1.8).toFixed(2)} m`).join(", "));
  const gap = Math.min(...S.props.flatMap((p) => [...S.parked.map((q) => Math.hypot(q[0] - p.x, q[1] - p.z) - 4), ...S.lamps.map((q) => Math.hypot(q.x - p.x, q.z - p.z) - 1.2)]));
  check("props clear of cars and lamps", S.props.length === 8 && S.parked.length === 3 && gap >= 0, `${S.props.length} props, ${S.parked.length} cars, spare ${gap.toFixed(2)} m`);
  const half = streetSpots({ lane, free: (x) => x < 0, lamps: true, props: 8 });
  check("nothing where it is not free", [...half.parked.map((q) => q[0]), ...half.lamps.map((q) => q.x), ...half.props.map((q) => q.x)].every((x) => x < 0), `${half.lamps.length} lamps, ${half.props.length} props west`);
}
{ // THE FORKLIFT: governed to its top speed
  const [T, c] = truck(); T.enter(c);
  run(T, 10, { throttle: 1 });
  check("forklift top speed", T.speed(c) <= FORKLIFT.top + .01 && T.speed(c) > FORKLIFT.top - .3, `${T.speed(c).toFixed(2)} m/s after 10 s (top ${FORKLIFT.top})`);
}
{ // ...steered by its REAR wheels: A turns it left (yaw grows), about its front axle (no sideways slip there), its tail
  //  swinging out to the right; a tight turn
  const [T, c] = truck(); T.enter(c);
  run(T, 1.5, { throttle: .5 });
  const y0 = c.yaw;
  run(T, 1.5, { throttle: .3, steer: 1 });
  const fx = Math.cos(c.yaw), fz = -Math.sin(c.yaw), sx = Math.sin(c.yaw), sz = Math.cos(c.yaw);
  const vs = c.vx * sx + c.vz * sz, front = vs - c.w * FORKLIFT.pivot, rear = vs - c.w * (FORKLIFT.pivot - FORKLIFT.wheelbase);
  const v = c.vx * fx + c.vz * fz, R = Math.abs(v / c.w);
  check("forklift turns left for A", c.yaw > y0 + .5 && c.w > 0, `yaw ${y0.toFixed(2)} -> ${c.yaw.toFixed(2)}, w ${c.w.toFixed(2)} rad/s`);
  check("rear steer: pivots on its front axle", Math.abs(front) < .05 && rear > .3, `sideways at the front axle ${front.toFixed(3)} m/s, at the rear axle ${rear.toFixed(2)} m/s (out, to the right)`);
  check("forklift turns tight", R < 2.2, `radius ${R.toFixed(2)} m about the front axle's middle at ${v.toFixed(2)} m/s`);
}
{ // the forks: R raises them (smoothly, to the top and no further), F lowers them
  const [T, c] = truck(); T.enter(c);
  run(T, .5, { lift: 1 }); const a = c.lift;
  run(T, 6, { lift: 1 }); const top = c.lift;
  run(T, 8, { lift: -1 }); const down = c.lift;
  check("forks raised and lowered", a > 0 && a < .15 && top === 1 && down === 0, `after .5 s ${a.toFixed(3)}, after 6.5 s ${top}, lowered ${down}`);
}
{ // a pallet on the forks (its middle 1.55 m ahead, along them): raised, it rides on them; driven, it goes along; lowered
  //  to the ground, it is set down where it is
  const p = pallet(1.55, .05, .1), [T, c] = truck([p]); T.enter(c);
  run(T, 2, { lift: 1 });
  const up = p.carried === c, h = p.lift;
  run(T, 3, { throttle: .6 });
  const dx = p.x - c.x, dz = p.z - c.z, along = dx * Math.cos(c.yaw) - dz * Math.sin(c.yaw);
  check("pallet picked up", up && h > .2, `on the forks ${up}, its foot ${h.toFixed(2)} m up`);
  check("pallet carried", Math.abs(along - 1.55) < .02 && c.x > 2, `truck at ${c.x.toFixed(2)}, pallet ${along.toFixed(2)} m ahead of it`);
  run(T, 1, { brake: 1 }); run(T, 1);
  const at = [p.x, p.z];
  run(T, 6, { lift: -1 });
  run(T, 2, { brake: 1 });
  check("pallet set down", !p.carried && p.lift === 0 && Math.hypot(p.x - at[0], p.z - at[1]) < .05 && c.x < at[0] - 1, `carried ${!!p.carried}, at ${p.x.toFixed(2)}, ${p.z.toFixed(2)}; the truck backed off to ${c.x.toFixed(2)}`);
}
{ // a pallet ahead, the forks down: the forks go under it, the carriage pushes it -- it is never knocked over
  const p = pallet(2.2, 0, 0), [T, c] = truck([p]); T.enter(c);
  run(T, 3, { throttle: .5 });
  const dx = p.x - c.x;
  check("pallet pushed by the carriage", p.x > 2.4 && !p.down && Math.abs(dx - (FORKLIFT.forks.face + .6)) < .1, `pallet at ${p.x.toFixed(2)}, ${dx.toFixed(2)} ahead of the truck; down ${p.down}`);
}
process.exit(failed ? 1 : 0);
