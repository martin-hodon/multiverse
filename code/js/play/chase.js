// THE VIEW FROM BEHIND (2026-12-31): you on your mount, or in the creature you have become, seen from over its back. The world
// goes on asking the camera where YOU are, so the camera is moved for the picture alone: put() after the step, restore() when the
// frame is drawn, and atEye(fn) for what asks in between.
//
//   const chase = createChase({ camera, clear })      clear(x, y, z): nothing solid there
//   chase.on                                          whether it is wanted
//   chase.put(yaw, pitch, reach, lift)                reach: metres back; lift: over your eyes
import { Vector3 } from "three";

const STEPS = 10, LEAST = .18, EASE = 6;   // samples along the way back; the nearest it comes, a share of the reach; how fast it lets out again

export function createChase({ camera, clear }) {
  const eye = new Vector3(), seen = new Vector3(), back = new Vector3();
  let away = false, share = 1, last = 0;
  const swap = (to) => camera.position.copy(to);
  return {
    on: false,
    put(yaw, pitch, reach, lift) {
      if (!this.on) return;
      eye.copy(camera.position); away = true;
      const p = Math.min(.5, pitch - .16), c = Math.cos(p);
      back.set(Math.sin(yaw) * c, -Math.sin(p), Math.cos(yaw) * c);
      let s = LEAST;
      for (let i = 1; i <= STEPS; i++) { const u = i / STEPS; if (!clear(eye.x + back.x * reach * u, eye.y + (back.y * reach + lift) * u, eye.z + back.z * reach * u)) break; s = Math.max(LEAST, u); }
      const now = performance.now(), dt = Math.min(.1, (now - last) / 1000); last = now;
      share = s < share ? s : share + (s - share) * Math.min(1, dt * EASE);   // (in at once from behind a wall, out again gently)
      seen.copy(eye).addScaledVector(back, reach * share); seen.y += lift * share;
      swap(seen); camera.rotation.set(p, yaw, 0);
    },
    atEye(fn) { if (!away) return fn(); swap(eye); try { return fn(); } finally { swap(seen); } },
    restore() { if (away) { swap(eye); away = false; } },
  };
}
