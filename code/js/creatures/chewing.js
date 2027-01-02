// WHAT A CREATURE DOES WITH ITS MOUTH (2026-12-31), a frame at a time: an.mouth, 0 shut .. 1 as wide as it goes (mouths.js cuts
// the lips and hangs the jaw, bodies.js turns it). Read off what the animal is doing already, so nobody has to tell it:
//
//   GRAZING   its head down at the grass (an.nod near an.nodT): a bite, a pull, a bite; and for a while after it has lifted
//             its head, chewing, small and even
//   PECKING   a bird's quick dips (an.dip, skeleton.js): the bill open as it comes down, shut on the grain
//   CALLING   an.callS seconds of it (whoever plays the call sets them): wide, trembling, closing at the end
//   YAWNING   lying down, once in a long while
//   HELD      an.mouthHeld 0..1, as whoever shows it says (viewer/doing.js)
import { TAU, clamp } from "../base/num.js";

export const CHEW = { bite: [1.15, .6], chew: [1.35, .22, 7], call: [.75, .25, 6], yawn: [40, 90, 2.6], quick: 16 };   // bite: a second, how wide; chew: a second, how wide, for how long; call: wide, trembling by, how fast; yawn: seconds between two (least, more), how long

export function chew(an, dt) {
  if (!an.sculpted?.mouth) return;
  const J = (an.jaw ??= { t: Math.random() * 9, cud: 0, yawn: CHEW.yawn[0] * Math.random() + 5 });
  J.t += dt;
  const want = clamp(wide(an, J, dt), 0, 1), to = (an.mouth ?? 0) + (want - (an.mouth ?? 0)) * Math.min(1, dt * CHEW.quick);
  an.mouth = to < .004 ? 0 : to;
}
function wide(an, J, dt) {
  if (an.mouthHeld !== undefined) return an.mouthHeld;
  if (an.callS > 0) { an.callS -= dt; const [w, by, hz] = CHEW.call; return Math.min(1, an.callS * 6) * (w + by * Math.sin(J.t * TAU * hz)); }
  if (an.peck) return (an.dip ?? 0) * .9;
  if (an.nodT < 0 && an.nod < an.nodT * .8) { J.cud = CHEW.chew[2]; const [hz, w] = CHEW.bite, s = Math.sin(J.t * TAU * hz); return s > 0 ? w * Math.sqrt(s) : 0; }
  if (J.cud > 0) { J.cud -= dt; const [hz, w] = CHEW.chew; return w * (.5 - .5 * Math.cos(J.t * TAU * hz)); }
  if (an.restT > 0 && (J.yawn -= dt) < 0) { const u = 1 + J.yawn / CHEW.yawn[2]; if (u < 0) J.yawn = CHEW.yawn[0] + Math.random() * CHEW.yawn[1]; return Math.sin(Math.PI * clamp(u, 0, 1)) ** .6; }
  return 0;
}
