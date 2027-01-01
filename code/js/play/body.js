// THE BODY YOU ARE IN (2026-12-31): how wide and tall it is, what it steps over, how fast it goes and where its eyes are -- what the
// walk (index.html fpsStep) and the walls (collides) ask. A person's, or any creature's you have become (guests.js, beasts.js).
//
//   walker(radius)               a person
//   bodyOf(def, base, person)    a creature: def its species, base its leg's length (species.js gaitBase)
//   -> { r (radius against walls), foot (of its stance), step (climbs), tall, ducked, float (its eyes over the water), jump (m/s),
//        near (the camera's near plane), eye: [ahead of its root, over the ground], pace }
//   ridden(def)                  a mount's pace under its rider
//   pace: { walk, run (m/s), fly, climb: [m/s, running] or null: it has no wings }
//
// A creature walks and runs as its legs are long: speeds of equal Froude number (v^2 / leg), its size's own pace -- a mouse's
// scurry, a giraffe's stride. Small ones hop up a stair a person steps: nothing is shut to them that stands open.
import { clamp } from "../base/num.js";
import { sculptOf } from "../creatures/bodyspec.js";

export const walker = (r) => ({ r, foot: .12, step: .5, tall: 1.7, ducked: 1.1, float: .15, jump: 6.7, near: .2, size: 1, pace: { walk: 4, run: 12, fly: null, climb: null } });
export const ridden = ({ mount: { speed, fly } }) => ({ walk: 2.5 * speed, run: 7 * speed, fly: fly ? [3.75 * speed, 10.5 * speed] : null, climb: fly ? [6, 14] : null });

const LEG = .95;   // (m: the leg the paces below are written for, a horse's)
const PACE = { walk: 3.4, run: 11, least: [.7, 2.6], fly: [9, 20], climb: [5, 12] };
const aloft = (def) => !!(def.mount ? def.mount.fly : def.parts.some((p) => p.anim?.wing && p.id.startsWith("wing")));

export function bodyOf(def, base, person) {
  const S = sculptOf(def).sculpted, leg = Math.min(base, S ? S.root0 : base), k = Math.sqrt(leg / LEG);
  const eye = eyesOf(def, S), tall = Math.max(eye[1] * 1.05, .03), wings = aloft(def), big = clamp(k, .45, 1.25);
  return { r: clamp(tall * .3, .03, .6), foot: clamp(tall * .1, .01, .15), step: clamp(tall * .45, .22, .6), tall: Math.min(tall, 2.6), ducked: Math.min(tall, 2.6) * .8,
           float: Math.min(.15, tall * .3), jump: clamp(6.7 * k, 2.6, 7.5), near: clamp(eye[1] * .1, .006, person.near),
           size: tall / person.tall, eye,
           pace: { walk: Math.max(PACE.least[0], PACE.walk * k), run: Math.max(PACE.least[1], PACE.run * k), fly: wings ? PACE.fly.map((v) => v * big) : null, climb: wings ? PACE.climb.map((v) => v * big) : null } };
}
// the eyes' place ahead of the root and over the ground: a little over and behind the creature's own, so that its brow and muzzle lie
// at the foot of the view
function eyesOf(def, S) {
  const e = S?.eyes?.[0]?.at, h = S?.rest[S.bones.indexOf("head")] ?? [0, S?.root0 ?? .3];
  if (!e) return [h[0], h[1]];
  const up = Math.abs(e[2]) * 1.1;
  return [e[0] - up * .7, e[1] + up];
}
