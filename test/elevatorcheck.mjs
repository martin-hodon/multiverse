// THE LIFT CHECK (2026-12-22): elevators.js run headless in node -- no browser, no GPU, no items: one lift of the
// block of flats' shape (code/tools/archgen/modern.py: three floors 2.85 m apart, the landing doors' wall face .945 m in
// front of the car's middle) stepped at 60 fps, and what should come of it:
//
//   node test/elevatorcheck.mjs        -> one line a case, PASS or FAIL with the numbers; exit 1 if any failed
//
// called from the top floor it comes up at no more than its speed, easing in and out, dings and opens the doors there
// (and only there); the landing door is a wall while it is shut and the shaft a wall where the car is not; inside, you
// stand on the car (floorsAt), its walls and its shut doors hold you, a floor chosen takes you there; someone in the
// doorway keeps the doors open; left alone they close; a lift with its own `speed` runs at that.
import { register } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
import path from "node:path";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const THREE_URL = pathToFileURL(path.join(HERE, "../code/vendor/three.core.js")).href;
register("data:text/javascript," + encodeURIComponent(
  `export async function resolve(s, c, next) { return s === "three" ? { url: ${JSON.stringify(THREE_URL)}, shortCircuit: true } : next(s, c); }`));
const { createElevators, LIFT } = await import(pathToFileURL(path.join(HERE, "../code/js/arch/elevators.js")).href);

// the lift: its car's middle at the origin, turned half round (as the flats' is: its doors look -x), so a point x m
// toward -x is x m out toward the hall
const ys = [.15, 3, 5.85];
const L = createElevators({ list: [{ x: 0, z: 0, yaw: Math.PI, ys, door: .945, wall: .12, shaft: [-.925, .825, -.81, .81] }] }), e = L.list[0];
const W = (lx, lz = 0) => [-lx, lz];   // (a point in the car's frame, in the world)
let failed = 0;
const check = (name, ok, info) => { console.log(`${ok ? "PASS" : "FAIL"}  ${name}  ${info}`); if (!ok) failed++; };
const run = (secs, you = null, each = null) => { for (let i = 0; i < secs * 60; i++) { L.update(1 / 60, you); each?.(); } };
const until = (cond, most = 30, you = null) => { let t = 0; while (!cond() && t < most) { L.update(1 / 60, you); t += 1 / 60; } return t; };

{ // called from floor 3: up at its speed, eased, the doors open there
  const [hx, hz] = W(1.4);   // (standing on the top landing, 1.4 m out from the car's middle)
  check("shut landing door is a wall", L.blocked(...W(1.0), ys[2], .25) && !L.blocked(hx, hz, ys[2], .25), "a step to the door: blocked; the landing: free");
  L.call(e, 2);
  let vMax = 0, aMax = 0, vPrev = 0;
  const t = until(() => e.phase === "open", 30);
  run(0);
  // (again, measured: a fresh lift, the same call)
  const M = createElevators({ list: [{ x: 0, z: 0, yaw: Math.PI, ys, door: .945, wall: .12, shaft: [-.925, .825, -.81, .81] }] }), m = M.list[0];
  M.call(m, 2);
  for (let i = 0; i < 1200 && m.phase !== "opening"; i++) { M.update(1 / 60); vMax = Math.max(vMax, Math.abs(m.v)); if (m.v && vPrev) aMax = Math.max(aMax, Math.abs(m.v - vPrev) * 60); vPrev = m.v; }   // (the last creep to a stop, 3 cm/s, aside)
  const ideal = (ys[2] - ys[0]) / LIFT.speed + LIFT.speed / LIFT.accel + LIFT.doorTime;
  check("comes up at its speed, eased", vMax <= LIFT.speed + 1e-6 && aMax <= LIFT.accel * 1.25 && Math.abs(t - ideal) < 1, `${t.toFixed(1)} s to open (ideal ${ideal.toFixed(1)}), top ${vMax.toFixed(2)} m/s, ${aMax.toFixed(2)} m/s2 at most`);
  check("doors open at floor 3", e.at === 2 && e.y === ys[2] && e.doorT === 1, `at floor ${e.at + 1}, y ${e.y}, doors ${e.doorT}`);
  check("shaft a wall below the car", L.blocked(...W(.2), ys[1], .25) && L.blocked(...W(.2), ys[0], .25), "floors 1 and 2: blocked at the shaft");
  check("walk in at floor 3", !L.blocked(...W(.8), ys[2], .25) && !L.blocked(...W(0), ys[2], .25) && L.floorsAt(...W(0))[0] === ys[2], "the doorway and the car free, standing on its floor");
  check("the car's walls hold you", L.blocked(...W(0, .45), ys[2], .25) && L.blocked(...W(-.6), ys[2], .25), "against its side and back wall: blocked");
}
{ // inside, floor 1 chosen: the doors shut, it goes down with you on it, the doorway is a wall while it moves
  const you = { x: 0, z: 0, feetY: ys[2] };
  check("in the car", L.inCar(0, 0, ys[2]) === e, "inCar finds it");
  L.press(0, 0, ys[2], 0);
  let ride = 0, wall = true;
  const t = until(() => e.phase === "moving", 10, you);
  for (let i = 0; i < 1200 && e.phase === "moving"; i++) {
    L.update(1 / 60, you); you.feetY = L.floorsAt(0, 0)[0]; ride = Math.max(ride, ys[2] - you.feetY);
    if (!L.blocked(...W(.85), you.feetY, .25)) wall = false;
  }
  until(() => e.phase === "open", 5, you);
  check("closes, then goes down", t < LIFT.doorTime + 1.2 && e.at === 0, `moving ${t.toFixed(1)} s after the press; now at floor ${e.at + 1}`);
  check("carries you", Math.abs(you.feetY - ys[0]) < 1e-6 && ride > 5.6, `your feet at ${you.feetY.toFixed(2)} (rode ${ride.toFixed(2)} m)`);
  check("doorway shut while moving", wall, "the doorway blocked the whole way");
  check("landing doors: only where the car is", L.blocked(...W(1.0), ys[2], .25) && !L.blocked(...W(1.0), ys[0], .25), "floor 3 shut, floor 1 open");
}
{ // standing in the doorway holds the doors; stepping out lets them close
  const you = { ...Object.fromEntries([["x", W(.85)[0]], ["z", 0]]), feetY: ys[0] };
  run(LIFT.dwell + 3, you);
  const held = e.phase === "open";
  run(LIFT.dwell + LIFT.doorTime + 1, { x: -3, z: 0, feetY: ys[0] });
  check("doorway holds the doors, then they close", held && e.phase === "idle" && e.doorT === 0, `held ${held}, then ${e.phase}, doors ${e.doorT}`);
  L.call(e, 0); run(.1);
  check("called where it stands: it opens", e.phase === "opening", e.phase);
}
{ // a lift's own `speed` (the marker's: the Burj Khalifa's 10 m/s) -- its top speed, not LIFT.speed; none left as it was
  const tall = [0, 400], F = createElevators({ list: [{ x: 0, z: 0, yaw: Math.PI, ys: tall, door: .945, wall: .12, shaft: [-.925, .825, -.81, .81], speed: 10 }] }), f = F.list[0];
  F.call(f, 1);
  let vMax = 0, t = 0;
  for (; t < 120 && f.phase !== "opening"; t += 1 / 60) { F.update(1 / 60); vMax = Math.max(vMax, Math.abs(f.v)); }
  const ideal = 400 / 10 + 10 / LIFT.accel;
  check("its own speed", vMax > 9.99 && vMax <= 10 + 1e-6 && Math.abs(t - ideal) < 1, `400 m in ${t.toFixed(1)} s (ideal ${ideal.toFixed(1)}), top ${vMax.toFixed(2)} m/s`);
}
process.exit(failed ? 1 : 0);
