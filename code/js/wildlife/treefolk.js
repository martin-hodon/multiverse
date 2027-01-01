// THE FOLK OF THE TREES (2026-12-31; squirrels.js before, which knew only the trunks): the squirrels, the monkeys, the apes and the
// others that live in the branches. Each goes about on LEGS of a way -- along the ground to a tree's foot, up or down its trunk,
// out along a bough, a leap to the next bough or the next tree -- and sits a while where one ends. A leg is a line of
// frames (treeways.js: a point on the bark, the way along, the way out of it); the body stands on the frame whatever way that faces: on a
// trunk with its belly to the bark, on a bough along it, a sloth hung below. A TROOP keeps to the trees round its home.
// Each runs on the world's fixed tick by its own seeded stream (deterministic, like every wanderer), drawn between ticks by the
// shared tracks -- which blend its turn as a quaternion, not as angles: a body straight up a trunk has no heading.
import * as THREE from "three";
import { rng } from "../base/rng.js";
import { UP, add, sub, dot, cross, unit, across, trunkFrame, trunkTop, boughLines, boughFrame, createWood } from "./treeways.js";

// HOW EACH LIVES. m/s along the ground (run), a trunk (climb) and a bough (walk); leap: metres at most; sit: seconds; ground: how
// often it comes down to go on by the ground rather than through the crowns; troop: how many; hug: how low it crouches to the
// bark (share of its legs); darts: runs by fits and starts [going, still]; upright: a body carried upright, on the trunk too; under: hung
// below its boughs; night: about by night only
const MONKEY = { run: 2.4, climb: 1.2, walk: 1.1, leap: 3.6, sit: [3, 14], ground: .2, troop: 4, hug: .25 };
export const LIVES = {
  squirrel: { run: 3.2, climb: 1.5, walk: 1.5, leap: 2.6, sit: [1.5, 7], ground: .5, troop: 1, hug: .2, darts: [.7, .35] },
  macaque: { ...MONKEY, ground: .45 }, guenon: MONKEY, capuchin: { ...MONKEY, sit: [2, 9] }, "bald-uakari": { ...MONKEY, ground: .1, troop: 3 },
  colobus: { ...MONKEY, leap: 5, sit: [8, 30], ground: .05 }, "proboscis-monkey": { ...MONKEY, leap: 5, sit: [8, 30], troop: 3 },
  "spider-monkey": { ...MONKEY, walk: 1.5, leap: 5, ground: .03 },
  "golden-lion-tamarin": { ...MONKEY, run: 2, climb: 1, walk: 1, leap: 2.4, sit: [2, 8], ground: .05, troop: 3 },
  lemur: { ...MONKEY, ground: .5, troop: 4 }, sifaka: { ...MONKEY, leap: 6, ground: .3, troop: 3, upright: true },
  gibbon: { ...MONKEY, walk: 1.6, leap: 6, ground: .02, troop: 3, upright: true }, siamang: { ...MONKEY, walk: 1.3, leap: 5, ground: .02, troop: 2, upright: true },
  "aye-aye": { ...MONKEY, climb: .6, walk: .6, leap: 1.6, troop: 1 }, "slow-loris": { ...MONKEY, run: .5, climb: .22, walk: .25, leap: .8, sit: [5, 20], ground: .1, troop: 1 },
};
const GROUND = 0, TRUNK = 1, BOUGH = 2, LEAP = 3;
const TURN = 9, PUSH = 5, G = 9.81, SAT = .6, _m = new THREE.Matrix4(), _e = new THREE.Euler(), _q = new THREE.Quaternion();   // (SAT: how far a body that can sit up sinks to sit, share of its legs)
const turnOf = (f, u, q = new THREE.Quaternion()) => { const z = cross(f, u); return q.setFromRotationMatrix(_m.set(f[0], u[0], z[0], 0, f[1], u[1], z[1], 0, f[2], u[2], z[2], 0, 0, 0, 0, 1)); };

// the legs. at(s): the frame s metres along; v: its speed; from here `leap`s arc by the time they take
const groundLeg = (a, b, groundH, v) => {
  const d = sub(b, a), L = Math.hypot(d[0], d[2]), f = unit([d[0], 0, d[2]]);
  return { kind: GROUND, len: L, v, at: (s) => { const x = a[0] + f[0] * s, z = a[2] + f[2] * s; return { p: [x, groundH(x, z), z], f, u: UP }; } };
};
const trunkLeg = (tr, a, y0, y1, v) => { const way = Math.sign(y1 - y0) || 1; return { kind: TRUNK, len: Math.abs(y1 - y0), v, at: (s) => trunkFrame(tr, y0 + way * s, a, way) }; };
const boughLeg = (L, s0, s1, v, span, side) => { const way = Math.sign(s1 - s0) || 1; return { kind: BOUGH, len: Math.abs(s1 - s0), v, at: (s) => boughFrame(L, s0 + way * s, way, span, side) }; };
function leapLeg(from, to) {   // (from, to: frames; over the straight line by what a body falls in half the time)
  const d = sub(to.p, from.p), L = Math.hypot(...d), T = Math.max(.22, Math.sqrt(L) * .32), h = G * T * T / 8, flat = unit([d[0] || 1e-4, 0, d[2]]);
  return { kind: LEAP, len: L, v: L / T, at: (s) => {
    const u = L ? s / L : 1, f = unit(add(flat, UP, (d[1] + 4 * h * (1 - 2 * u)) / Math.max(.3, Math.hypot(d[0], d[2]))));
    return u >= 1 ? to : { p: add(add(from.p, d, u), UP, 4 * h * u * (1 - u)), f: L < 1 ? unit(add(from.f, sub(to.f, from.f), u)) : f, u: L < 1 ? unit(add(from.u, sub(to.u, from.u), u)) : across(UP, f) };
  } };
}

// world: { kinds: [{ def, name (its LIVES), count? }], herd, trees, groundH, gaitBase, track, night: () => bool, TICK, seed }
export function createTreefolk({ kinds, herd, trees, groundH, gaitBase, track, night = () => false, TICK = .05, seed = 77 }) {
  const wood = createWood(trees, { groundH }), folk = [], r0 = rng(seed);
  if (!wood.groves.length) return { step() {}, folk };
  const crowned = wood.groves.filter((t) => boughLines(t).length > 1), pick = (r, L) => L[Math.floor(r() * L.length)];
  const between = (r, [a, b]) => a + r() * (b - a);

  function join(def, life, home, i) {
    const an = herd.add(def), r = rng(seed * 31 + i * 7919), hips = an.parts?.hips, tr = pick(r, home.trees);
    const half = hips?.length ? Math.max(...hips.map((h) => Math.abs(h.x))) * 1.35 : .1;   // (half its length on the bark)
    const c = { an, active: def.active, life, home, r, half, base: gaitBase(def), legLen: an.parts?.legLen ?? 0, rest: (an.parts?.legLen ?? 0) * life.hug, sits: !!def.upright && !life.upright, side: life.under ? -1 : 1, legs: [], s: 0, v: 0, until: r() * 4, still: 0, animT: r() * 10,
                P: null, Q: new THREE.Quaternion(), on: null };
    an.name = def.name;
    // (it begins up in its tree, on a bough, or where there is none at the foot)
    const L = boughLines(tr).filter((q) => q.gap < 1);
    if (L.length) { const l = pick(r, L); c.on = { tree: tr, line: l, s: l.len * (.3 + .4 * r()) }; stand(c, boughFrame(l, c.on.s, 1, half * 2, c.side), 1); }
    else { c.on = { tree: tr }; stand(c, footOf(c, tr, r() * 6.28), 1); }
    folk.push(c);
    track(() => [...c.P, ...c.Q.toArray(), c.animT, c.hug ?? 0], (v) => pose(c, v), { live: () => !an.down });
  }
  // at a tree's foot, on its side a, far enough off for the body
  const footOf = (c, tr, a) => { const d = tr.r + c.half + .05, x = tr.x + Math.cos(a) * d, z = tr.z + Math.sin(a) * d; return { p: [x, groundH(x, z), z], f: [-Math.cos(a), 0, -Math.sin(a)], u: UP }; };

  // THE BODY ON ITS FRAME: turned to it a little at a time (k 1: at once)
  function stand(c, q, k) {
    let { p, f, u } = q;
    if (c.life.upright && Math.abs(f[1]) > .8) { p = add(p, u, c.half); f = unit([-u[0], 0, -u[2]]); u = UP; }   // (upright: before the trunk, facing it)
    turnOf(f, across(u, f), _q);
    if (_q.dot(c.Q) < 0) _q.set(-_q.x, -_q.y, -_q.z, -_q.w);   // (the near way round -- and one sign from tick to tick, for the tracks' blend)
    c.P = p; c.Q.slerp(_q, k);
  }
  // what is drawn: (values: the point, the turn, the gait's clock, how far crouched to the bark)
  function pose(c, v) {
    const an = c.an, rest = v[8]; if (an.down) return;   // (struck down, combat.js: it lies where it fell)
    _e.setFromRotationMatrix(_m.makeRotationFromQuaternion(_q.set(v[3], v[4], v[5], v[6]).normalize()), "YZX");
    const [ux, uy, uz] = [_m.elements[4], _m.elements[5], _m.elements[6]];
    an.rotY = _e.y; an.pitch = _e.z; an.roll = _e.x; an.animT = v[7]; an.rest = rest;
    an.position.set(v[0] - ux * rest, v[1] - uy * rest + rest, v[2] - uz * rest);   // (skeleton.js lowers a crouching body plumb: along its own up instead)
  }

  // WHERE NEXT. Each way is a list of legs to `on` = { tree, line?, s? }
  const angleTo = (tr, p) => Math.atan2(p[2] - tr.z, p[0] - tr.x);
  function outAlong(c, L, s) {   // from the trunk beside it onto the line and along to s
    const a = angleTo(L.tree, L.pts[Math.min(1, L.pts.length - 1)]), s0 = Math.min(c.half, L.len * .4), on = boughFrame(L, s0, 1, c.half * 2, c.side), y = Math.max(c.half + .05, L.y + .1);
    return { a, y, legs: (from) => [leapLeg(from, on), boughLeg(L, s0, s, c.life.walk, c.half * 2, c.side)] };
  }
  function toTrunk(c) {   // back along its bough to the trunk -> { legs, a, y }
    const { line: L, s, tree } = c.on, o = outAlong(c, L, 0), s0 = Math.min(c.half, L.len * .4);
    return { a: o.a, y: o.y, legs: [boughLeg(L, s, s0, c.life.walk, c.half * 2, c.side), leapLeg(boughFrame(L, s0, -1, c.half * 2, c.side), trunkFrame(tree, o.y, o.a, -1))] };
  }
  // a place to sit along a bough: of a few, the one farthest from the others there
  const spot = (c, L) => { const room = (s) => Math.min(9, ...folk.filter((o) => o !== c && o.on.line === L).map((o) => Math.abs(o.on.s - s)));
    return Array.from({ length: 4 }, () => L.len * (.3 + .6 * c.r())).reduce((a, b) => (room(b) > room(a) + .1 ? b : a)); };
  function upTree(c, tr, a, y) {   // from the trunk at y (its side a) to a bough of it, or up a bare trunk
    const L = boughLines(tr).filter((q) => q.gap < 1 && q !== c.on.line);
    if (!L.length) { const top = Math.max(y, Math.min(trunkTop(tr) - c.half, 3 + c.r() * 5)); c.on = { tree: tr, y: top, a }; return [trunkLeg(tr, a, y, top, c.life.climb)]; }
    const l = pick(c.r, L), s = spot(c, l), o = outAlong(c, l, s); c.on = { tree: tr, line: l, s };
    return [...roundTrunk(c, tr, a, o.a, y, o.y), ...o.legs(trunkFrame(tr, o.y, o.a, Math.sign(o.y - y) || 1))];
  }
  // up the trunk, spiralling from its side a to b on the way
  function roundTrunk(c, tr, a, b, y0, y1) {
    const turn = Math.atan2(Math.sin(b - a), Math.cos(b - a)), H = Math.abs(y1 - y0), R = tr.r * Math.abs(turn), L = Math.hypot(H, R), way = Math.sign(y1 - y0) || 1;
    return L < .02 ? [] : [{ kind: TRUNK, len: L, v: c.life.climb, at: (s) => { const t = s / L, q = trunkFrame(tr, y0 + (y1 - y0) * t, a + turn * t, way);
      const side = [-Math.sin(a + turn * t) * Math.sign(turn), 0, Math.cos(a + turn * t) * Math.sign(turn)]; return { ...q, f: across(unit(add(q.f.map((v) => v * H), side, R)), q.u) }; } }];
  }
  function byGround(c) {   // down, across to a neighbour and up it
    const { tree } = c.on, foot = c.half + .05, legs = []; let a = 0;
    if (c.on.line) { const t = toTrunk(c); legs.push(...t.legs, trunkLeg(tree, t.a, t.y, foot, c.life.climb)); a = t.a; }
    else if (c.on.y) { a = c.on.a; legs.push(trunkLeg(tree, a, c.on.y, foot, c.life.climb)); }
    else a = angleTo(tree, c.P);
    const next = pick(c.r, wood.near(tree).filter((t) => c.home.has.has(t)).concat(c.home.trees.length > 1 ? [] : [tree])) ?? tree, here = footOf(c, tree, a);
    if (c.on.line || c.on.y) legs.push(leapLeg(trunkFrame(tree, foot, a, -1), here));
    const b = angleTo(next, here.p), there = footOf(c, next, b);
    if (next !== tree) legs.push(groundLeg(here.p, there.p, groundH, c.life.run));
    legs.push(leapLeg(there, trunkFrame(next, foot, b, 1)));
    c.on = { tree: next };
    return [...legs, ...upTree(c, next, b, foot)];
  }
  function onward(c) {
    const { line: L, s } = c.on, w = c.r();
    if (!L || w < c.life.ground) return byGround(c);
    const far = c.life.leap, ways = wood.leaps(L, far).filter((q) => c.home.has.has(q.to.tree)), out = ways.filter((q) => q.to.tree !== c.on.tree);
    if (ways.length && c.r() < .75) {
      const q = pick(c.r, out.length && c.r() < .6 ? out : ways), way = Math.sign(q.s - s) || 1, t = spot(c, q.to);
      c.on = { tree: q.to.tree, line: q.to, s: t };
      const land = boughFrame(q.to, q.at, Math.sign(t - q.at) || 1, c.half * 2, c.side);
      return [boughLeg(L, s, q.s, c.life.walk, c.half * 2, c.side), leapLeg(boughFrame(L, q.s, way, c.half * 2, c.side), land), boughLeg(q.to, q.at, t, c.life.walk, c.half * 2, c.side)];
    }
    if (L.gap < 1 && c.r() < .5) { const t = toTrunk(c); return [...t.legs, ...upTree(c, c.on.tree, t.a, t.y)]; }
    const t = spot(c, L); c.on = { ...c.on, s: t };
    return [boughLeg(L, s, t, c.life.walk, c.half * 2, c.side)];
  }

  // how low it is: sat up (a species with an `upright`: skeleton.js), or crouched to the bark it goes along
  function sit(c, still, k, kind) {
    const up = still && c.sits && Math.abs(c.last?.f[1] ?? 0) < .7;
    c.an.uprightT = up ? 1 : 0;
    c.hug = (c.hug ?? 0) + ((up ? c.legLen * SAT : kind === TRUNK || (still && c.on.y) ? c.rest : kind === BOUGH ? c.rest * .5 : 0) - (c.hug ?? 0)) * k;
  }
  function step(t) {
    const dt = TICK, dark = night(), k = 1 - Math.exp(-TURN * dt);
    for (const c of folk) {
      const an = c.an, { active } = c;
      if (an.down) continue;
      if (active) an.hidden = (active === "night") !== dark;
      let leg = c.legs[0];
      if (!leg) {
        c.v = 0; an.ampT = 0; an.runT = 0;
        if (t < c.until) { if (c.last) stand(c, c.last, k); sit(c, true, k); continue; }
        c.legs = onward(c).filter((q) => q.len > .02); c.s = 0; leg = c.legs[0];
        if (!leg) { c.until = t + between(c.r, c.life.sit); continue; }
      }
      if (leg.kind === GROUND && c.life.darts) {   // (by fits and starts)
        if (c.still > 0) { c.still -= dt; an.ampT = 0; if (c.still <= 0) c.going = c.life.darts[0] * (.6 + c.r()); continue; }
        if ((c.going = (c.going ?? c.life.darts[0]) - dt) < 0) { c.still = c.life.darts[1] * (.5 + c.r()); c.going = 0; continue; }
      }
      const left = c.legs.length > 1 ? Infinity : leg.len - c.s;
      c.v = leg.kind === LEAP ? leg.v : Math.min(leg.v, c.v + PUSH * dt, Math.sqrt(2 * PUSH * Math.max(.01, left)));   // (off gently, and gently to a stop)
      const ds = Math.min(c.v * dt, leg.len - c.s);
      c.s += ds;
      const q = leg.at(c.s);
      stand(c, q, k); c.last = q;
      sit(c, false, k, leg.kind);
      an.ampT = 1; an.runT = leg.kind === LEAP || leg.v > 2 ? 1 : 0;
      if (leg.kind !== LEAP) c.animT += ds / c.base;   // (in the air the legs hold their reach)
      if (c.s >= leg.len - 1e-6) { c.legs.shift(); c.s = 0; if (!c.legs.length) c.until = t + between(c.r, c.life.sit); }
    }
  }

  // THE TROOPS, each round a home tree: those with boughs first
  let i = 0;
  for (const { def, name, count } of kinds) {
    const life = LIVES[name], n = count ?? life.troop;
    for (let left = n; left > 0;) {
      const heart = pick(r0, crowned.length ? crowned : wood.groves), all = [heart, ...wood.near(heart)], home = { trees: all, has: new Set(all) };
      for (let j = 0; j < Math.min(left, life.troop); j++) join(def, life, home, i++);
      left -= life.troop;
    }
  }
  return { step, folk };
}
