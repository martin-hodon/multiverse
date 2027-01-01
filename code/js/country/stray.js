// A STRAYED ANIMAL (play/errands.js, the errand "stray"): one beast, out on the land where it was lost. It grazes there; once found it
// comes along behind the traveller, all the way home, and stays there until nobody is by.
//   const stray = createStray({ beast, groundH })       beast: { an, pace, gait, graze } (herds.js)
//   stray.update(eye, dt, lost)                         lost: { x, z, found } | null (nothing is lost, or it is home)
import { stand, walk } from "./walk.js";

const SHOWN = 300, HEEL = 2.8, LEFT = 45, HURRY = 9;       // m: seen from; how far behind it keeps; so far behind it is fetched up; times its pace at most

export function createStray({ beast: f, groundH }) {
  f.an.hidden = true;
  return {
    beast: f,
    update(eye, dt, lost) {
      const off = f.an.hidden ? Infinity : Math.hypot(f.x - eye.x, f.z - eye.z), s = Math.min(dt, .1);
      if (!lost) { if (off > SHOWN) f.an.hidden = true; else { f.an.ampT = 0; f.an.nodT = -f.graze; } return; }
      if (!lost.found) {
        const far = Math.hypot(lost.x - eye.x, lost.z - eye.z) > SHOWN;
        if (!far && (f.an.hidden || f.x !== lost.x || f.z !== lost.z)) stand(f, [lost.x, lost.z], 1, groundH);
        f.an.hidden = far; f.an.nodT = -f.graze; return;
      }
      if (off > LEFT) { const a = Math.random() * 6.283; stand(f, [eye.x + Math.cos(a) * HEEL * 2, eye.z + Math.sin(a) * HEEL * 2], 0, groundH); f.an.hidden = false; return; }
      f.an.nodT = 0;
      if (off > HEEL) walk(f, [eye.x, eye.z], s, groundH, Math.min(HURRY, 1 + (off - HEEL) * .7)); else { f.an.ampT = 0; f.moving = false; }
    },
  };
}
