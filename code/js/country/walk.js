// A FIGURE ON ITS WAY (townsfolk.js, herds.js): put somewhere, turned, walked toward a point -- what the country's people and
// animals share. A figure f is { an (engine/composite.js), x, z, h (the way it looks, rad), pace (m/s), gait (m a cycle), hop ({ h, each }: a hopper's bounds, or none) }.
import { clamp, wrapPi } from "../base/num.js";

const TURN = 3.2, ARRIVE = .25;   // (rad/s; m)

export function stand(f, [x, z], heading, groundH) {
  Object.assign(f, { x, z, h: heading, moving: false, route: [] });
  f.an.position.set(x, groundH(x, z), z); f.an.rotY = heading; f.an.animT = Math.round(f.an.animT ?? 0); f.an.ampT = 0;
}
export const facing = (f, x, z) => Math.atan2(-(z - f.z), x - f.x);   // (rotY: a figure's front is +x, turned toward -z)
export function turn(f, to, dt) { const dh = wrapPi(to - f.h); f.h += clamp(dh, -TURN * dt, TURN * dt); f.an.rotY = f.h; return wrapPi(to - f.h); }   // -> what is left to turn
// a step toward (x, z), `haste` times its pace -> is it there
const leap = ({ hop, an }) => { const v = (an.animT * hop.each % 1) / .6; return v < 1 ? 4 * hop.h * v * (1 - v) : 0; };   // (a hopper's: in the air for the first .6 of each bound, hop.each of them a unit of the gait clock)
export function walk(f, [x, z], dt, groundH, haste = 1) {
  const d = Math.hypot(x - f.x, z - f.z); if (d < ARRIVE) return true;
  const ahead = Math.max(0, Math.cos(turn(f, facing(f, x, z), dt))), go = Math.min(d, f.pace * haste * dt * ahead);   // (turned away from its way it turns first)
  f.x += (x - f.x) / d * go; f.z += (z - f.z) / d * go;
  f.an.position.set(f.x, groundH(f.x, f.z), f.z); f.an.animT += go / (f.gait * Math.sqrt(haste)); f.an.ampT = 1; f.moving = true; if (f.hop) f.an.position.y += leap(f);   // (in haste its strides are longer, too)
  return false;
}
