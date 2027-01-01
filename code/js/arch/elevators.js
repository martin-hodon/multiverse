// ELEVATORS (2026-12-22): the passenger lifts of the modern blocks of flats (docs/world.md "Lifts"). A building's
// definition marks each shaft with an `elevator` marker (code/tools/archgen/modern.py; architecture.js lifeOf): the car's
// middle on the lowest floor, turned so the car's +x (its doors) looks out of the shaft into the hall, and the
// heights of the floors it serves. The building draws only the shaft -- its walls, the holes through the slabs, the
// doorways; this module hangs in it the car (items/modern/lifts/lift-car) and on every floor the landing entrance
// (items/modern/lifts/lift-landing: frame, doors, call button, indicator), each built with its joints, and runs it:
//
//   THE CAR is a vertical moving floor: index.html's support (cartFloorsAt) takes floorsAt(x, z), so whoever stands in
//   it rides it up and down as on a cart's bed. It travels at LIFT.speed (1 m/s; a marker's `speed` its own) with LIFT.accel easing it in and
//   out (a trapezoid: it brakes as soon as the way left would not stop it at the floor), dings on arriving, opens its
//   doors and the landing doors of THAT floor together (LIFT.doorTime), holds them LIFT.dwell, closes them, then
//   serves the next floor called (nearest first, the way it is going first: one collective button a landing).
//   SOLID: blocked(x, z, feetY, r) is the walker's test (index.html collides): a closed landing door is a wall, the
//   shaft without the car at your level is a wall too (you cannot fall into it), and inside the car its walls hold
//   you -- the doorway passes only with the doors open. Someone in the doorway keeps the doors open (the safety edge).
//   CALLS: at a landing, call(e, floor); in the car, go(e, floor) -- interact(x, z, feetY, fx, fz) gives index.html's
//   findInteraction its offer (the call button on the wall beside the doorway; the car's panel), keys 1 2 3 pick the
//   floor inside (press). The floors read 1, 2, 3 from the ground up, on the indicator over every landing door and on
//   the car's display (a small canvas drawn when the floor changes).
//
//   const lifts = createElevators({ scene, list, makeItem, audio })
//     list: [{ x, z, yaw, ys, door, wall, shaft, speed? }] in the world (index.html: each site's def.elevators moved to it)
//     makeItem(path) -> an Object3D built with its joints (architecture.js itemJointed): userData.setOpen(t, "door")
//   lifts.update(dt, { x, z, feetY })   (you: where you stand -- the doors stay open while you are in their way)
//   lifts.floorsAt(x, z) -> [y]   lifts.blocked(x, z, feetY, r) -> bool   lifts.interact(...) -> { label, act } | null
//   lifts.press(x, z, feetY, k) -> true when you are in a car and floor k (0-based) was chosen
//   lifts.list: the elevators' states -- { y, v, at, phase, doorT, calls } each (test/elevatorcheck.mjs reads them)
import * as THREE from "three";

export const LIFT = {
  speed: 1, accel: .6,          // m/s, m/s^2 (an 8-person traction lift in a block of flats: 1 m/s, ~1.7 s to speed)
  doorTime: 1.6, dwell: 4,      // s for the doors to open (or close); s they stand open
  floor: .12,                   // the car item's floor top over its origin (handling.py FLOOR)
  inX: .7, inZ: .55,            // the car's inside: half its depth (to its doors' wall), half its width
  doorHalf: .4,                 // half the clear opening, car and landing
  cop: .495,                    // the car operating panel's middle across the car (lift-car `cop`, on the right return)
  level: .35,                   // how near the car's floor your feet must be to be "at" it
  car: "items/modern/lifts/lift-car", landing: "items/modern/lifts/lift-landing",
};

// THE STEP (pure, no three: the check runs it in node) -- one car's motion and doors over dt
export function stepLift(e, dt, inDoorway = false) {
  const ys = e.ys;
  if (e.phase === "moving") {
    const goal = ys[e.target], d = goal - e.y, dist = Math.abs(d), dir = Math.sign(d);
    // (a trapezoid: speed up at accel to `speed`, and brake at accel once the way left is what braking takes)
    const vMax = Math.min(e.speed ?? LIFT.speed, Math.sqrt(2 * LIFT.accel * dist));
    const sp = Math.min(vMax, Math.abs(e.v) + LIFT.accel * dt);
    e.v = dir * Math.max(sp, .03);   // (a creep at the very end, so it arrives)
    if (dist <= Math.abs(e.v) * dt + 1e-4) { e.y = goal; e.v = 0; e.at = e.target; e.target = null; e.calls.delete(e.at); e.phase = "opening"; e.ding = true; }
    else e.y += e.v * dt;
    return;
  }
  if (e.phase === "opening") { e.doorT = Math.min(1, e.doorT + dt / LIFT.doorTime); if (e.doorT >= 1) { e.phase = "open"; e.hold = LIFT.dwell; } return; }
  if (e.phase === "open") {
    e.calls.delete(e.at);
    if (inDoorway) e.hold = Math.max(e.hold, 1.5);   // (someone in the doorway: they hold it)
    e.hold -= dt;
    if (e.hold <= 0) e.phase = "closing";
    return;
  }
  if (e.phase === "closing") {
    if (inDoorway || e.calls.has(e.at)) { e.phase = "opening"; e.calls.delete(e.at); return; }   // (the safety edge; or called here again)
    e.doorT = Math.max(0, e.doorT - dt / LIFT.doorTime);
    if (e.doorT <= 0) e.phase = "idle";
    return;
  }
  // idle, doors shut: the next call -- here (open up), else the nearest the way it last went, else the nearest
  if (!e.calls.size) return;
  if (e.calls.has(e.at)) { e.calls.delete(e.at); e.phase = "opening"; return; }
  const ahead = [...e.calls].filter((k) => Math.sign(ys[k] - e.y) === (e.dir || 1));
  const pool = ahead.length ? ahead : [...e.calls];
  e.target = pool.reduce((b, k) => Math.abs(ys[k] - e.y) < Math.abs(ys[b] - e.y) ? k : b, pool[0]);
  e.dir = Math.sign(ys[e.target] - e.y) || 1;
  e.phase = "moving";
}
// the floor nearest a height
const floorOf = (e, y) => e.ys.reduce((b, v, k) => Math.abs(v - y) < Math.abs(e.ys[b] - y) ? k : b, 0);

export function createElevators({ scene = null, list, makeItem = null, audio = () => null }) {
  const lifts = list.map((m) => {
    const c = Math.cos(m.yaw), s = Math.sin(m.yaw);
    const e = { ...m, c, s, y: m.ys[0], v: 0, at: 0, target: null, dir: 1, phase: "idle", doorT: 0, hold: 0, calls: new Set(), ding: false, shown: -1,
                plane: m.door - m.wall - .02 };   // (plane: the landing doors' leaves, just behind the wall -- the line a closed one bars)
    if (makeItem && scene) {
      e.car = makeItem(LIFT.car); e.car.rotation.y = m.yaw; scene.add(e.car);
      e.landings = m.ys.map((y) => {
        const o = makeItem(LIFT.landing);
        o.position.set(m.x + c * m.door, y, m.z - s * m.door); o.rotation.y = m.yaw; scene.add(o);
        return o;
      });
      // the floor numbers: one small canvas a lift, on every indicator and the car's display
      const cv = typeof document !== "undefined" ? document.createElement("canvas") : null;
      if (cv?.getContext) {
        cv.width = 96; cv.height = 32;
        e.cv = cv; e.tex = new THREE.CanvasTexture(cv); e.tex.colorSpace = THREE.SRGBColorSpace;
        const mat = new THREE.MeshBasicMaterial({ map: e.tex, toneMapped: false });
        const quad = (w, h, at, into, turn = Math.PI / 2) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); q.position.set(...at); q.rotation.y = turn; into.add(q); };
        for (const o of e.landings) quad(.24, .08, [.0195, 2.35, 0], o);              // (over the landing door: lift-landing `indicatorGlass`)
        quad(.15, .045, [LIFT.inX - .0045, LIFT.floor + 2.15, 0], e.car, -Math.PI / 2);   // (inside, over the car's doorway, facing in: lift-car `display`)
        quad(.09, .05, [LIFT.inX - .0165, LIFT.floor + 1.38, LIFT.cop], e.car, -Math.PI / 2);   // (and the operating panel's: lift-car `copDisplay`)
      }
    }
    return e;
  });

  // a world point in a lift's car frame: along its doors' way (lx, + toward the hall) and across (lz)
  const local = (e, x, z) => { const dx = x - e.x, dz = z - e.z; return [dx * e.c - dz * e.s, dx * e.s + dz * e.c]; };
  const near = (e, lx, lz, r = 0) => lx > e.shaft[0] - r && lx < e.door + r && Math.abs(lz) < e.shaft[3] + r;
  const open = (e) => e.doorT > .75;

  // ---- the sounds: the ding on arriving (two soft sine notes, a third apart), the hum of the motor while it runs ------
  function ding() {
    const AC = audio(); if (!AC) return;
    const g = AC.createGain(); g.gain.value = 0; g.connect(AC.destination);
    [[880, 0], [698, .32]].forEach(([fq, t]) => {
      const o = AC.createOscillator(), gg = AC.createGain(); o.type = "sine"; o.frequency.value = fq; o.connect(gg); gg.connect(AC.destination);
      gg.gain.setValueAtTime(0, AC.currentTime + t); gg.gain.linearRampToValueAtTime(.08, AC.currentTime + t + .01); gg.gain.exponentialRampToValueAtTime(.0005, AC.currentTime + t + 1.1);
      o.start(AC.currentTime + t); o.stop(AC.currentTime + t + 1.2);
    });
  }
  function draw(e) {   // the floor number (1 from the ground) and an arrow the way it goes
    const k = floorOf(e, e.y), arrow = e.phase === "moving" ? (e.v > 0 ? "▲" : "▼") : "";
    const key = k * 3 + (arrow === "▲" ? 1 : arrow === "▼" ? 2 : 0);
    if (key === e.shown || !e.cv) return;
    e.shown = key;
    const x = e.cv.getContext("2d");
    x.fillStyle = "#0b0c0e"; x.fillRect(0, 0, 96, 32);
    x.fillStyle = "#ff8a1e"; x.font = "bold 26px monospace"; x.textAlign = "center"; x.textBaseline = "middle";
    x.fillText(String(k + 1), 48, 17);
    if (arrow) { x.font = "16px monospace"; x.fillText(arrow, 18, 17); x.fillText(arrow, 78, 17); }
    e.tex.needsUpdate = true;
  }

  return {
    list: lifts,
    update(dt, you = null) {
      for (const e of lifts) {
        let inDoor = false;
        if (you) {   // (you in the doorway, at the car's level: between the car's inside and the hall)
          const [lx, lz] = local(e, you.x, you.z);
          inDoor = Math.abs(you.feetY - e.y) < LIFT.level && lx > LIFT.inX - .35 && lx < e.door + .3 && Math.abs(lz) < LIFT.doorHalf + .1;
        }
        stepLift(e, dt, inDoor);
        if (e.ding) { e.ding = false; ding(); }
        if (e.car) {
          e.car.position.set(e.x, e.y - LIFT.floor, e.z);
          e.car.userData.setOpen?.(e.doorT, "door");
          e.landings.forEach((o, k) => o.userData.setOpen?.(k === e.at && e.phase !== "moving" ? e.doorT : 0, "door"));
          draw(e);
        }
      }
    },
    // the car's floor under a point: anywhere over its platform, to the landing doors' line (its sill and the gap)
    floorsAt(x, z) {
      const out = [];
      for (const e of lifts) { const [lx, lz] = local(e, x, z); if (lx > -LIFT.inX - .02 && lx < e.plane + .02 && Math.abs(lz) < LIFT.inZ + .02) out.push(e.y); }
      return out;
    },
    // the walker's walls: the landing doors shut, the shaft with no car at your level, the car's own walls and its doorway
    blocked(x, z, feetY, r = .25) {
      for (const e of lifts) {
        const [lx, lz] = local(e, x, z);
        if (lx > e.plane + r || lx < e.shaft[0] - r || Math.abs(lz) > e.shaft[3] + r) continue;   // (clear of this shaft and its doorway)
        if (Math.abs(feetY - e.y) > LIFT.level) return true;   // (no car here: the landing door is shut, the shaft beyond it)
        const inside = lx >= -LIFT.inX + r && Math.abs(lz) <= LIFT.inZ - r;
        if (inside && lx <= LIFT.inX - r) continue;   // (in the car)
        // (in its doorway, or the landing's: only with the doors open, and only through the opening)
        if (open(e) && Math.abs(lz) <= LIFT.doorHalf - .1 && lx >= -LIFT.inX + r) continue;
        return true;
      }
      return false;
    },
    // which lift's car you are in (at its level, over its floor), or null
    inCar(x, z, feetY) {
      for (const e of lifts) { const [lx, lz] = local(e, x, z); if (Math.abs(feetY - e.y) < LIFT.level && lx > -LIFT.inX && lx < LIFT.inX && Math.abs(lz) < LIFT.inZ) return e; }
      return null;
    },
    call(e, k) { if (k >= 0 && k < e.ys.length) e.calls.add(k); },
    go(e, k) { if (k >= 0 && k < e.ys.length) e.calls.add(k); if (e.phase === "open" && k !== e.at) e.hold = Math.min(e.hold, .6); },   // (chosen inside: the doors close soon)
    press(x, z, feetY, k) { const e = this.inCar(x, z, feetY); if (!e || k >= e.ys.length) return false; this.go(e, k); return true; },
    // FIND-INTERACTION's offer: in a car, its panel (click: the next floor up, from the top the ground floor); at a
    // landing, facing its doorway, the call button
    interact(x, z, feetY, fx, fz) {
      const car = this.inCar(x, z, feetY);
      if (car) {
        const here = floorOf(car, car.y), next = car.phase === "moving" ? car.target : here + 1 < car.ys.length ? here + 1 : 0;
        return { label: car.phase === "moving" ? `going to floor ${car.target + 1}  ·  keys 1-${car.ys.length} choose the floor` : `click for floor ${next + 1}  ·  keys 1-${car.ys.length} choose the floor`,
          act: () => { if (car.phase !== "moving") this.go(car, next); } };
      }
      for (const e of lifts) {
        const [lx, lz] = local(e, x, z);
        if (lx < e.door - .1 || lx > e.door + 2.2 || Math.abs(lz) > 1.4) continue;
        const k = e.ys.findIndex((y) => Math.abs(y - feetY) < .5);
        if (k < 0) continue;
        const dx = e.x + e.c * e.door - x, dz = e.z - e.s * e.door - z, d = Math.hypot(dx, dz);   // (facing the doorway)
        if ((dx * fx + dz * fz) / Math.max(d, .01) < .3) continue;
        const here = e.at === k && e.phase !== "moving";
        return { label: here && e.phase !== "idle" ? "the lift is here" : e.calls.has(k) ? "the lift is coming" : "click to call the lift",
          act: () => this.call(e, k) };
      }
      return null;
    },
  };
}
