// THE HERDS OF THE COUNTRY (docs/country.md): sheep, cattle, deer ... out on its open land. The land is laid out in squares, a
// herd's pasture in about every other one: kept beasts near a town, wild ones farther off. The same few animals serve them all:
// as the traveller comes within NEAR of a pasture a herd is dealt out there, small with distance; past LET_GO it goes home. They graze,
// amble a few steps on, lie down now and then (most of them at night); the wild ones run when the traveller comes close.
//   const herds = createHerds({ land, casts, groundH })
//     casts: [{ wild, flock: [{ an, pace, gait, graze (rad the head goes down), rest (m it sinks to lie), shy (m) }] }]
//   herds.update(eye, dt, { night })
// Pure: pastureAt(land, i, j) -> { x, z, wild, seed } | null
import { rng } from "../base/rng.js";
import { stand, walk } from "./walk.js";
import { cropAt } from "./fields.js";

const SQUARE = 340, SHARE = .55, NEAR = 330, LET_GO = 430;      // (m; the share of the squares with a pasture; m dealt out at, sent home at)
const KEPT = 620, ROOM = 22, CLEAR = 14, STEEP = 7;             // (m from a town's edge: kept beasts within, wild ones beyond; a pasture's radius, m; what it keeps off roads and water, m; its most rise, m)
const WAIT = [6, 34], AMBLE = [1.5, 7], LIE = { day: .25, night: .8 };   // (s grazing on one spot; m to the next; how many of the stops lying)
const FLIGHT = { haste: 4, far: 46 };                           // (the wild ones' run: times their pace, m)

const edge = (p, x, z) => Math.hypot(Math.max(0, Math.abs(x - p.x) - p.hx), Math.max(0, Math.abs(z - p.z) - p.hz));

export function pastureAt(land, i, j) {
  const seed = Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ (land.cfg.seed + 303), r = rng(seed); if (r() > SHARE) return null;
  const x = (i + .2 + .6 * r()) * SQUARE, z = (j + .2 + .6 * r()) * SQUARE, B = ROOM + CLEAR;
  if (Math.abs(x) < land.R + B && Math.abs(z) < land.R + B) return null;   // (the home's own land)
  const by = land.placesIn(x - KEPT, z - KEPT, x + KEPT, z + KEPT); if (by.some((p) => edge(p, x, z) < B)) return null;
  if (land.waterSD(x, z) < B || land.wooded(x, z) > .15) return null;
  const rim = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => [x + a * ROOM, z + b * ROOM]);
  if (rim.some(([a, b]) => (land.roadAt(a, b)?.d ?? 1e9) < 5 || cropAt(land, a, b)?.h)) return null;   // (nor in standing corn)
  const h = rim.map(([a, b]) => land.groundH(a, b)); if (Math.max(...h) - Math.min(...h) > STEEP) return null;
  return { x, z, seed, wild: !by.some((p) => (p.kind === "town" || p.kind === "hamlet") && edge(p, x, z) < KEPT) };
}

export function createHerds({ land, casts, groundH }) {
  const squares = new Map(), at = (i, j) => { const k = i + "," + j; if (!squares.has(k)) squares.set(k, pastureAt(land, i, j)); return squares.get(k); };
  for (const c of casts) { c.at = null; for (const f of c.flock) f.an.hidden = true; }
  let acc = 0;
  const between = ([a, b]) => a + (b - a) * Math.random(), about = (p, k = 1) => { const a = Math.random() * 6.283, d = Math.sqrt(Math.random()) * ROOM * k; return [p.x + Math.cos(a) * d, p.z + Math.sin(a) * d]; };

  // a stop: grazing, or lying
  function rest(f, night) {
    const lies = f.rest && Math.random() < LIE[night ? "night" : "day"];
    f.wait = between(WAIT) * (lies ? 3 : 1); f.flees = false;
    Object.assign(f.an, { ampT: 0, runT: 0, restT: lies ? f.rest : 0, nodT: lies ? 0 : -f.graze });
  }
  function setOff(f, to, flees = false) { f.route = [to]; f.flees = flees; Object.assign(f.an, { restT: 0, nodT: 0, runT: flees ? 1 : 0 }); }
  function deal(c, p, night) {
    c.at = p; const r = rng(p.seed + 9), n = Math.ceil(c.flock.length * (.6 + .4 * r()));
    c.flock.forEach((f, k) => { f.an.hidden = k >= n; if (k < n) { stand(f, about(p, .7), Math.random() * 6.283, groundH); rest(f, night); f.wait *= Math.random(); } });
  }
  const home = (c) => { c.at = null; for (const f of c.flock) f.an.hidden = true; };
  function step(c, f, eye, dt, night) {
    if (f.an.hidden) return;
    const dx = f.x - eye.x, dz = f.z - eye.z, d = Math.hypot(dx, dz);
    if (c.wild && f.shy && d < f.shy && !f.flees) { const k = FLIGHT.far / (d || 1), to = [f.x + dx * k, f.z + dz * k]; if (land.waterSD(...to) > 3) setOff(f, to, true); }
    if (f.route.length) { if (walk(f, f.route[0], dt, groundH, f.flees ? FLIGHT.haste : 1)) { f.route = []; rest(f, night); } return; }
    if ((f.wait -= dt) > 0) return;
    const a = f.h + (Math.random() - .5) * 2, m = between(AMBLE), on = [f.x + Math.cos(a) * m, f.z - Math.sin(a) * m];   // (on, more or less the way it looks; back toward the others if that leads off)
    setOff(f, Math.hypot(on[0] - c.at.x, on[1] - c.at.z) < ROOM ? on : about(c.at, .6));
  }

  return {
    casts, pastures: (x, z, r) => { const out = []; for (let i = Math.floor((x - r) / SQUARE); i <= Math.floor((x + r) / SQUARE); i++) for (let j = Math.floor((z - r) / SQUARE); j <= Math.floor((z + r) / SQUARE); j++) { const p = at(i, j); if (p) out.push(p); } return out; },
    update(eye, dt, { night = false } = {}) {
      const s = Math.min(dt, .1), off = (p) => Math.hypot(p.x - eye.x, p.z - eye.z);
      for (const c of casts) if (c.at) for (const f of c.flock) step(c, f, eye, s, night);
      if ((acc += dt) < .5) return; acc = 0;
      for (const c of casts) if (c.at && off(c.at) > LET_GO) home(c);
      if (casts.every((c) => c.at)) return;
      const taken = new Set(casts.map((c) => c.at)), open = this.pastures(eye.x, eye.z, NEAR).filter((p) => !taken.has(p) && off(p) < NEAR).sort((a, b) => off(a) - off(b));
      for (const p of open) { const c = casts.find((q) => !q.at && q.wild === p.wild); if (c) deal(c, p, night); }
    },
  };
}
