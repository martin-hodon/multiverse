// THE PEOPLE OF THE COUNTRY'S PLACES (docs/country.md): one small company for all of them. As the traveller comes near a
// town, a hamlet or a monument it is dealt out there, far enough off that nobody is seen to appear: in a town they go about its streets, stop, stand
// two and two talking, hens scratch by the houses, a dog trots about; at a monument its visitors walk round it and look up.
//   const folk = createTownsfolk({ land, cast, groundH })
//     cast: { people: [{ an (engine/composite.js figure), pace (m/s), gait (m a cycle) }], hens: [same], dogs: [same] }
//   folk.update(eye, dt, { night })
//   folk.host              in a town: the one who keeps to the crossing and turns to whoever comes near (play/errands.js), or null
// Pure: stageOf(place) -> its ways, wayTo(stage, from, to)
import { rng } from "../base/rng.js";
import { clamp } from "../base/num.js";
import { stand, facing, turn, walk } from "./walk.js";

const NEAR = 230, LET_GO = 300;                       // m from a place's edge: dealt out at, sent home at
const OUT = { town: 1, hamlet: .55, monument: .7, night: .3 };   // the share of the people out of doors
const SIDE = 1.9, WAIT = [3, 16];                  // (m off a street's middle; s standing)
const TALK = { pairs: 2, apart: 1.15, off: 2.3 };     // two and two talking: how many pairs, m between them, m off the street's middle
const HOST = { at: [-2, 5], turns: 9 };                // (m from the crossing; m from where the traveller is turned to)
const HEN = { roam: 3.2, wait: [1, 7] };
const between = ([a, b], r) => a + (b - a) * r();

// ---- THE WAYS of a place: straight stretches along x or z, [[x, z], [x, z]], each with where it meets the others
export function stageOf(p) {
  const e = 2.5, ring = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [p.x + a * (p.hx - e), p.z + b * (p.hz - e)]);
  const ways = p.kind === "monument" ? ring.map((a, k) => [a, ring[(k + 1) % 4]]) : p.streets.map(([a, b]) => [a, b].map(([x, z]) => [clamp(x, p.x - p.hx + 4, p.x + p.hx - 4), clamp(z, p.z - p.hz + 4, p.z + p.hz - 4)]));
  return { p, ways, meets: ways.map((a) => ways.map((b) => (a === b ? null : meet(a, b)))) };
}
const span = (a, b) => [Math.min(a, b) - .1, Math.max(a, b) + .1];
function meet([a, b], [c, d]) {   // the point two ways share, or null
  const alongX = Math.abs(a[1] - b[1]) < .1; if (alongX === Math.abs(c[1] - d[1]) < .1) return null;
  const at = alongX ? [c[0], a[1]] : [a[0], c[1]], on = (p, [q, r]) => p[0] >= span(q[0], r[0])[0] && p[0] <= span(q[0], r[0])[1] && p[1] >= span(q[1], r[1])[0] && p[1] <= span(q[1], r[1])[1];
  return on(at, [a, b]) && on(at, [c, d]) ? at : null;
}
// the corners between way `from` and way `to`: the fewest turns
export function wayTo({ meets }, from, to) {
  const back = new Map([[from, null]]), queue = [from];
  while (queue.length && !back.has(to)) { const a = queue.shift(); meets[a].forEach((m, b) => { if (m && !back.has(b)) { back.set(b, a); queue.push(b); } }); }
  if (!back.has(to)) return null;
  const out = []; for (let b = to; back.get(b) !== null; b = back.get(b)) out.unshift(meets[back.get(b)][b]);
  return out;
}

export function createTownsfolk({ land, cast, groundH }) {
  const all = [...cast.people, ...cast.hens, ...cast.dogs];
  for (const f of all) { f.an.hidden = true; f.route = []; f.moving = false; }
  let stage = null, host = null, r = Math.random, acc = 0;

  const off = () => (r() * 2 - 1) * SIDE;
  const spot = (k) => { const [a, b] = stage.ways[k], u = .04 + .92 * r(), v = off(), x = a[0] === b[0]; return [a[0] + (b[0] - a[0]) * u + (x ? v : 0), a[1] + (b[1] - a[1]) * u + (x ? 0 : v)]; };
  const put = (f, at, heading) => stand(f, at, heading, groundH);

  function deal(p, night) {
    stage = stageOf(p); r = rng(p.seed + 77);
    const out = Math.round(cast.people.length * OUT[p.kind] * (night ? OUT.night : 1)), talking = p.kind === "monument" || night ? 0 : TALK.pairs * 2;
    cast.people.forEach((f, i) => {
      f.an.hidden = i >= out; if (f.an.hidden) return;
      f.way = Math.floor(r() * stage.ways.length); f.wait = r() * WAIT[1]; f.talks = i < talking;
      if (f.talks && i % 2) { const a = cast.people[i - 1], t = r() * Math.PI * 2; f.way = a.way; put(f, [a.x + Math.cos(t) * TALK.apart, a.z + Math.sin(t) * TALK.apart], 0); f.an.rotY = f.h = facing(f, a.x, a.z); a.an.rotY = a.h = facing(a, f.x, f.z); }
      else put(f, spot(f.way), r() * Math.PI * 2);
    });
    host = p.kind === "monument" ? null : cast.people[talking + p.seed % Math.max(1, out - talking)];   // (one of those who are not talking: another in each town)
    if (host) { host.an.hidden = false; put(host, [p.x + HOST.at[0], p.z + HOST.at[1]], -Math.PI / 2); }   // (looking down the street from the south, +z)
    const farm = p.kind !== "monument" && !night, yard = farm && [p.x - 7, p.z + 7 * (r() < .5 ? -1 : 1)];   // (the hens by the crossing, across from the well)
    for (const f of cast.hens) { f.an.hidden = !farm; if (farm) { f.yard = yard; f.wait = r() * 4; put(f, [yard[0] + off(), yard[1] + off()], r() * 6); } }
    for (const f of cast.dogs) { f.an.hidden = !farm; if (farm) { f.way = 0; f.wait = r() * 5; put(f, spot(0), r() * 6); } }
  }
  const home = () => { stage = host = null; for (const f of all) f.an.hidden = true; };

  // where to next
  function setOff(f) {
    if (f.yard) { f.route = [[f.yard[0] + (r() * 2 - 1) * HEN.roam, f.yard[1] + (r() * 2 - 1) * HEN.roam]]; return; }
    const to = r() < .6 ? f.way : Math.floor(r() * stage.ways.length), corners = wayTo(stage, f.way, to); if (!corners) return;
    f.route = [...corners.map(([x, z]) => [x + off() * .6, z + off() * .6]), spot(to)]; f.way = to;
  }
  function step(f, dt, eye) {
    if (f.an.hidden || f.talks) return;
    if (f === host) { f.an.ampT = 0; f.moving = false; if (Math.hypot(eye.x - f.x, eye.z - f.z) < HOST.turns) turn(f, facing(f, eye.x, eye.z), dt); return; }
    if (!f.route.length) {
      f.an.ampT = 0; f.moving = false;
      if ((f.wait -= dt) > 0) { if (stage.p.kind === "monument" && !f.yard) turn(f, facing(f, stage.p.x, stage.p.z), dt); return; }   // (a visitor turns to what it came to see)
      setOff(f); return;
    }
    if (walk(f, f.route[0], dt, groundH)) { f.route.shift(); if (!f.route.length) f.wait = between(f.yard ? HEN.wait : WAIT, r); }
  }

  const edge = (p, eye) => Math.hypot(Math.max(0, Math.abs(eye.x - p.x) - p.hx), Math.max(0, Math.abs(eye.z - p.z) - p.hz));
  return {
    get at() { return stage?.p ?? null; },
    get host() { return host; },
    update(eye, dt, { night = false } = {}) {
      if (stage) for (const f of all) step(f, Math.min(dt, .1), eye);
      if ((acc += dt) < .5) return; acc = 0;
      if (stage && edge(stage.p, eye) > LET_GO) home();
      if (stage && edge(stage.p, eye) < NEAR) return;
      const p = land.placesIn(eye.x - NEAR, eye.z - NEAR, eye.x + NEAR, eye.z + NEAR).filter((q) => q.kind in OUT && edge(q, eye) < NEAR).sort((a, b) => edge(a, eye) - edge(b, eye))[0];
      if (p && p !== stage?.p) deal(p, night);
    },
  };
}
