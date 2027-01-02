// HEAD DOWN TO THE GRASS (2027-01-01): how a four-legged beast gets its muzzle to the ground, worked out once from its own skeleton
// (skeleton.js compileDef; writeAnimal takes it by how far an.nod is down). Turned on its neck by an angle set by hand, hardly
// one of them reached it: a sheep cropped the air at the height of its hips. What a real one does, all of it growing with
// one effort 0..1, found so that the lowest of its face meets the ground:
//   a  the neck swung down about its root     b  the face turned on the neck toward the ground
//   k  the neck stretched out of its bend     s  the forequarters let down, the hind hips where they are (the forelegs fold by it)
//   grazeReach(def, parts) -> { from, a, b, k, s, at, dir, head, hind, drop[leg] } | null   (an asset's `graze` from DOWN on: to the
//     ground; less: only a nod of so many radians -- a monkey, a weasel looking down)
import * as THREE from "three";

export const GRAZE = { DOWN: .4, neck: -62, face: -42, turn: [-60, 45], stretch: .3, short: .13, stoop: 9, over: .012 };   // (degrees; stretch a share of the neck, or `short` of the legs where the neck is drawn short; over: what it stops short of the ground, a share of the legs)
const deg = Math.PI / 180, NOT_FACE = /ear|horn|antler|mane|beard|tusk|trunk|lock|dewlap|wattle|hair/;
const ramp = (e, from) => Math.max(0, (e - from) / (1 - from));

export function grazeReach(def, parts) {
  if (!(def.graze >= GRAZE.DOWN) || !parts.hips) return null;
  const iHead = def.parts.findIndex((p) => p.id === "head"), iNeck = def.parts.findIndex((p) => p.id === "neck"), head = parts[iHead], neck = parts[iNeck];
  if (!head?.nod || !neck || head.parentIdx !== neck.parentIdx) return null;
  // the bind pose, in the root's frame: the neck's root, the head's joint, the face's points and how thick it is there
  const world = [];
  for (const p of parts) { const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...p.baseRot)).setPosition(...p.pos); if (p.scale) m.scale(new THREE.Vector3(...p.scale)); if (p.parentIdx >= 0) m.premultiply(world[p.parentIdx]); world.push(m); }
  const inFace = parts.map((p, i) => i === iHead), face = [];
  for (const [i, p] of parts.entries()) {
    if (p.parentIdx >= 0 && inFace[p.parentIdx] && !NOT_FACE.test(def.parts[i].id)) inFace[i] = true;
    if (inFace[i] && p.pB) for (const [q, r] of [[p.pA, p.r1], [p.pB, p.r2]]) { const v = q.clone().applyMatrix4(world[i]); face.push([v.x, v.y, Math.max(0, r)]); }
  }
  const P = neck.parentIdx >= 0 ? world[neck.parentIdx] : new THREE.Matrix4(), N = neck.nod.clone().applyMatrix4(P), H = new THREE.Vector3(...head.pos).applyMatrix4(P);
  const L = Math.hypot(H.x - N.x, H.y - N.y), up = Math.atan2(H.y - N.y, H.x - N.x), nose = face.reduce((m, f) => (Math.hypot(f[0] - H.x, f[1] - H.y) + f[2] > Math.hypot(m[0] - H.x, m[1] - H.y) + m[2] ? f : m));
  if (L < 1e-3) return null;
  const looks = Math.atan2(nose[1] - H.y, nose[0] - H.x), hind = parts.hips.filter((q) => q.leg >= 2), hx = (hind[0].x + hind[1].x) / 2, hy = (hind[0].y + hind[1].y) / 2;
  const most = Math.max(GRAZE.stretch, GRAZE.short * parts.legLen / L);
  const turned = (x, y, t) => [x * Math.cos(t) - y * Math.sin(t), x * Math.sin(t) + y * Math.cos(t)];
  const at = (e) => {
    const a = Math.min(0, GRAZE.neck * deg - up) * Math.min(1, e * 1.25), want = looks + (GRAZE.face * deg - looks) * Math.min(1, e * 1.6);
    return { a, b: Math.max(GRAZE.turn[0] * deg, Math.min(GRAZE.turn[1] * deg, want - looks - a)), k: most * ramp(e, .4), s: GRAZE.stoop * deg * ramp(e, .55) };
  };
  const lowest = ({ a, b, k, s }) => {
    const [jx, jy] = turned(L * (1 + k) * Math.cos(up), L * (1 + k) * Math.sin(up), a);
    return Math.min(...face.map(([x, y, r]) => { const [u, v] = turned(x - H.x, y - H.y, a + b); return hy + turned(N.x + jx + u - hx, N.y + jy + v - hy, -s)[1] - r; }));
  };
  const floor = parts.legLen * GRAZE.over;
  let lo = 0, hi = 1;
  if (lowest(at(1)) < floor) for (let i = 0; i < 18; i++) { const e = (lo + hi) / 2; if (lowest(at(e)) < floor) hi = e; else lo = e; }
  const R = at(hi), drop = [0, 0, 0, 0];
  for (const q of parts.hips) drop[q.leg] = q.y - hy - turned(q.x - hx, q.y - hy, -R.s)[1];
  const dir = new THREE.Vector3(...head.pos).sub(neck.nod).normalize();   // (along the neck, in its parent's frame)
  return { ...R, from: def.graze, at: neck.nod, dir, head: iHead, joint: new THREE.Vector3(...head.pos), stretch: R.k * L, hind: { x: hx, y: hy }, drop };
}

// the turn of a part that rides the neck (the neck, a mane on it, the head), its head `w` of the way down: into `m`
const _a = new THREE.Matrix4(), _b = new THREE.Matrix4();
const about = (m, c, angle) => m.makeRotationZ(angle).setPosition(c.x - c.x * Math.cos(angle) + c.y * Math.sin(angle), c.y - c.x * Math.sin(angle) - c.y * Math.cos(angle), 0);
export function grazeTurn(m, G, i, w, a) {
  const d = G.dir, k = G.k * w;
  about(m, G.at, a);
  if (i === G.head) return m.multiply(_a.makeTranslation(d.x * G.stretch * w, d.y * G.stretch * w, d.z * G.stretch * w)).multiply(about(_b, G.joint, G.b * w));
  const c = d.dot(G.at) * k;   // (longer by k along the neck, from its root)
  return m.multiply(_a.set(1 + k * d.x * d.x, k * d.x * d.y, k * d.x * d.z, -c * d.x, k * d.y * d.x, 1 + k * d.y * d.y, k * d.y * d.z, -c * d.y, k * d.z * d.x, k * d.z * d.y, 1 + k * d.z * d.z, -c * d.z, 0, 0, 0, 1));
}
