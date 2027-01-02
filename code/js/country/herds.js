// THE ANIMALS OF THE COUNTRY (docs/country.md): wherever the traveller comes something lives. The land is laid out in squares, one
// haunt in each: cattle near a town, wild herds on the open land, boars and deer in the woods, herons and beavers by the water, and
// over it all birds on the wing. Small beasts have small squares -- a hare is not seen from where a bison is. The same companies
// serve every haunt: as the traveller comes near one, a company of its kind is dealt out there, and past `letGo` it goes home. They
// graze, amble a few steps on, lie down now and then (most of them at night); the shy ones run when the traveller comes close, and
// birds fly up and come down again farther off.
//   const herds = createHerds({ land, companies, groundH, waterY, home, clear })
//     companies: [{ ground, size ("large" | "small" | "air"), flock: [{ an, pace, gait, graze (rad the head goes down), rest (m it sinks to
//                   lie), shy (m), hop (walk.js), wings ({ beat: wing clock a beat }, or none), alt, speed (on the wing) }] }]
//     home(x, z, room) -> the ground there, or null     on the home square, which is not the country's land to judge (none: nobody there)
//     clear(x, z, r)                                    no trunk, no post within r m
//   herds.update(eye, dt, { night })
// Pure: hauntAt(land, size, i, j, home) -> { x, z, seed, ground } | null     ground: kept | open | woods | shore | sky
import { rng } from "../base/rng.js";
import { clamp } from "../base/num.js";
import { stand, walk, turn } from "./walk.js";
import { cropAt } from "./fields.js";

// square: m a side; tries: places looked at in it; room: a haunt's radius; off: what it keeps off roads, water and places; steep: its
// most rise; near, letGo: m from the traveller, dealt out and sent home
export const SIZES = {
  large: { square: 120, tries: 6, room: 17, off: 10, steep: 6, near: 240, letGo: 310 },
  small: { square: 52, tries: 5, room: 7, off: 3, steep: 3, near: 80, letGo: 110 },
  air: { square: 240, tries: 1, near: 300, letGo: 400 },
};
const KEPT = 620, WOODED = .15, SHORE = [1.5, 9], BANK = 4;     // (m from a town's edge: cattle within; how wooded woods are; m from the water: its shore, and the middle of it)
const INSTEAD = { kept: "open", shore: "open", woods: "open", night: "sky" };   // (whom a haunt takes when no company of its ground is free)
const WAIT = [6, 34], AMBLE = [1.5, 7], LIE = { day: .25, night: .8 };   // (s grazing on one spot; m to the next; how many of the stops lying)
const FLIGHT = { haste: 4, far: 46 }, FLUSH = { far: [25, 60], speed: 8, high: .16, tries: 6 };   // (the shy ones' run: times their pace, m; a bird's: m, m/s, its height a share of the way)
const SOAR = { round: [16, 42], high: [14, 38], spread: 7, bank: .35, beat: 1.6, glide: 4.5 };   // (m: a flock's circle and height, how far apart they fly; rad; beats a second; s of beating and of gliding)

const TAU = 2 * Math.PI, between = ([a, b], r = Math.random) => a + (b - a) * r();
const edge = (p, x, z) => Math.hypot(Math.max(0, Math.abs(x - p.x) - p.hx), Math.max(0, Math.abs(z - p.z) - p.hz));

// ---- WHERE THEY LIVE
// what ground (x, z) is to a company that needs S.room about it, or null: no place for one
function groundAt(land, S, x, z) {
  const B = S.room + S.off, by = land.placesIn(x - KEPT, z - KEPT, x + KEPT, z + KEPT);
  if (by.some((p) => edge(p, x, z) < B)) return null;
  const rim = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => [x + a * S.room, z + b * S.room]), h = rim.map(([a, b]) => land.groundH(a, b));
  if (Math.max(...h) - Math.min(...h) > S.steep || rim.some(([a, b]) => (land.roadAt(a, b)?.d ?? 1e9) < S.off / 2)) return null;
  const sd = land.waterSD(x, z); if (sd < B) return sd > SHORE[0] && sd < SHORE[1] ? "shore" : null;
  if (land.wooded(x, z) > WOODED) return "woods";
  if (rim.some(([a, b]) => cropAt(land, a, b)?.h)) return null;   // (not in standing corn)
  return by.some((p) => (p.kind === "town" || p.kind === "hamlet") && edge(p, x, z) < KEPT) ? "kept" : "open";
}
// down to the water's edge, if there is water within reach
function toShore(land, x, z, reach) {
  for (let k = 0; k < 3; k++) {
    const d = land.waterSD(x, z); if (Math.abs(d) > reach) break;
    const gx = (land.waterSD(x + 2, z) - d) / 2, gz = (land.waterSD(x, z + 2) - d) / 2, l = Math.hypot(gx, gz) || 1;
    x -= gx / l * (d - BANK); z -= gz / l * (d - BANK);
  }
  return [x, z];
}
export function hauntAt(land, size, i, j, home = null) {
  const S = SIZES[size], seed = Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ (land.cfg.seed + 303 + S.square), r = rng(seed);
  for (let k = 0; k < S.tries; k++) {
    let x = (i + .1 + .8 * r()) * S.square, z = (j + .1 + .8 * r()) * S.square;
    if (size === "air") return { x, z, seed, ground: "sky" };
    const own = land.home(x, z); if (!own && r() < .5) [x, z] = toShore(land, x, z, S.square / 2);
    const ground = own || land.home(x, z) ? home?.(x, z, S) : groundAt(land, S, x, z);
    if (ground) return { x, z, seed, ground };
  }
  return null;
}

// ---- WHAT THEY DO
export function createHerds({ land, companies, groundH, waterY, home = null, clear = () => true }) {
  const squares = Object.fromEntries(Object.keys(SIZES).map((k) => [k, new Map()]));
  const at = (size, i, j) => { const q = squares[size], k = i + "," + j; if (!q.has(k)) q.set(k, hauntAt(land, size, i, j, home)); return q.get(k); };
  const haunts = (size, x, z, r) => { const s = SIZES[size].square, out = []; for (let i = Math.floor((x - r) / s); i <= Math.floor((x + r) / s); i++) for (let j = Math.floor((z - r) / s); j <= Math.floor((z + r) / s); j++) { const p = at(size, i, j); if (p && Math.hypot(p.x - x, p.z - z) < r) out.push(p); } return out; };
  const sizes = Object.keys(SIZES).filter((k) => companies.some((c) => c.size === k));
  const rid = (c) => { c.at = null; for (const f of c.flock) f.an.hidden = true; };
  companies.forEach(rid);
  let acc = Infinity;

  const free = ([x, z]) => waterY(x, z) < groundH(x, z) - .1 && clear(x, z, .6);
  const about = (c, k = 1) => { const a = Math.random() * TAU, d = Math.sqrt(Math.random()) * SIZES[c.size].room * k; return [c.at.x + Math.cos(a) * d, c.at.z + Math.sin(a) * d]; };
  const place = (c, k) => { for (let n = 0; n < 6; n++) { const p = about(c, k); if (free(p)) return p; } return null; };

  // ---- on the ground
  function rest(f, night) {   // a stop: grazing, or lying
    const lies = f.rest && Math.random() < LIE[night ? "night" : "day"];
    f.wait = between(WAIT) * (lies ? 3 : 1); f.flees = false; f.air = null;
    Object.assign(f.an, { ampT: 0, runT: 0, flyT: 0, restT: lies ? f.rest : 0, nodT: lies ? 0 : -f.graze, peck: f.peck });
  }
  function setOff(f, to, flees = false) { f.route = [to]; f.flees = flees; Object.assign(f.an, { restT: 0, nodT: 0, peck: 0, runT: flees && !f.air ? 1 : 0 }); }
  function flee(f, eye) {
    const away = Math.atan2(f.z - eye.z, f.x - eye.x);
    for (let k = 0; k < FLUSH.tries; k++) {
      const a = away + (Math.random() - .5) * k * .7, far = f.wings ? between(FLUSH.far) : FLIGHT.far, to = [f.x + Math.cos(a) * far, f.z + Math.sin(a) * far];
      if (!free(to)) continue;
      if (f.wings) f.air = { from: [f.x, f.z], to, far, u: 0 };
      return setOff(f, to, true);
    }
  }
  function flutter(f, dt) {   // up, over and down again -> is it down
    const { from, to, far } = f.air, u = f.air.u = Math.min(1, f.air.u + FLUSH.speed * dt / far), y = lerpH(from, to, u) + 4 * u * (1 - u) * far * FLUSH.high;
    f.x = from[0] + (to[0] - from[0]) * u; f.z = from[1] + (to[1] - from[1]) * u;
    turn(f, Math.atan2(-(to[1] - from[1]), to[0] - from[0]), dt);
    f.an.position.set(f.x, Math.max(y, groundH(f.x, f.z)), f.z); f.an.flyT = u < .9 ? 1 : 0; beat(f, dt, 2.4);
    return u >= 1;
  }
  const lerpH = (a, b, u) => groundH(a[0], a[1]) * (1 - u) + groundH(b[0], b[1]) * u;
  const beat = (f, dt, hz) => { f.an.wingT = (f.an.wingT ?? 0) + dt * hz * f.wings.beat; };
  function graze(c, f, eye, dt, night) {
    const d = Math.hypot(f.x - eye.x, f.z - eye.z);
    if (c.ground !== "kept" && f.shy && d < f.shy && !f.flees) flee(f, eye);
    if (f.air) { if (flutter(f, dt)) { f.route = []; f.an.ampT = 0; rest(f, night); } return; }
    if (f.route.length) { if (walk(f, f.route[0], dt, groundH, f.flees ? FLIGHT.haste : 1)) { f.route = []; rest(f, night); } return; }
    if ((f.wait -= dt) > 0) return;
    const a = f.h + (Math.random() - .5) * 2, m = between(AMBLE), on = [f.x + Math.cos(a) * m, f.z - Math.sin(a) * m];   // (on, more or less the way it looks; back toward the others if that leads off)
    const to = Math.hypot(on[0] - c.at.x, on[1] - c.at.z) < SIZES[c.size].room && free(on) ? on : place(c, .6);
    if (to) setOff(f, to); else rest(f, night);
  }

  // ---- on the wing: a loose flock round its place, beating and gliding by turns
  function launch(c, r) {
    const round = between(SOAR.round, r), way = r() < .5 ? 1 : -1, high = clamp(between(c.flock[0].alt ?? SOAR.high, r), ...SOAR.high);
    const a = Math.random() * TAU, about = () => (Math.random() - .5) * SOAR.spread, loose = Math.sqrt(c.flock.length);
    for (const f of c.flock) {
      Object.assign(f, { way, a: a + about() * loose / round, round: round + about(), high: high + about() * .6, t: Math.random() * 9 });
      Object.assign(f.an, { fly: 1, flyT: 1, ampT: 1, roll: -SOAR.bank * way });
    }
  }
  function soar(c, f, dt) {
    const p = f.an.position; f.t += dt; f.a += f.way * f.speed * dt / f.round;
    f.x = c.at.x + Math.cos(f.a) * f.round; f.z = c.at.z + Math.sin(f.a) * f.round;
    const y = Math.max(groundH(f.x, f.z), waterY(f.x, f.z)) + f.high + Math.sin(f.t * .3) * 2;
    f.y = f.y === undefined ? y : f.y + (y - f.y) * Math.min(1, dt * .6);
    p.set(f.x, f.y, f.z); f.an.rotY = Math.atan2(-Math.cos(f.a) * f.way, -Math.sin(f.a) * f.way);
    if (f.t % (SOAR.glide * 2) < SOAR.glide || (f.an.wingT / f.wings.beat * 2) % 1 > .1) beat(f, dt, SOAR.beat);   // (held out level between: on to the beat's middle, and still)
    f.an.animT = f.an.wingT;
  }

  // ---- who is where
  function deal(c, p, night) {
    c.at = p; const r = rng(p.seed + 9), n = Math.ceil(c.flock.length * (.6 + .4 * r()));
    if (c.size === "air") launch(c, r);
    c.flock.forEach((f, k) => {
      const spot = c.size === "air" ? [p.x, p.z] : k < n && place(c, .7); f.an.hidden = k >= n || !spot; if (f.an.hidden) return;
      if (c.size === "air") { f.y = undefined; f.an.wingT ??= 0; return soar(c, f, 0); }
      stand(f, spot, Math.random() * TAU, groundH); rest(f, night); f.wait *= Math.random();
    });
  }
  const groundOf = (p, night) => (p.ground === "sky" && night ? "night" : p.ground);
  // the free company for a haunt: the kind it is this one's turn to be, by its seed -- the same whenever one comes back, if it is free
  function companyFor(size, p, night) {
    for (let g = groundOf(p, night); g; g = INSTEAD[g]) {
      const fit = companies.filter((c) => c.size === size && c.ground === g), k = Math.abs(p.seed >> 3);
      for (let i = 0; i < fit.length; i++) { const c = fit[(k + i) % fit.length]; if (!c.at) return c; }
      if (g === "night") return null;
    }
    return null;
  }
  return {
    companies, haunts,
    update(eye, dt, { night = false } = {}) {
      const s = Math.min(dt, .1), off = (p) => Math.hypot(p.x - eye.x, p.z - eye.z);
      for (const c of companies) if (c.at) for (const f of c.flock) if (!f.an.hidden) { if (c.size === "air") soar(c, f, s); else graze(c, f, eye, s, night); }
      if ((acc += dt) < .5) return; acc = 0;
      for (const c of companies) if (c.at && (off(c.at) > SIZES[c.size].letGo || (c.size === "air" && (c.ground === "night") !== night && off(c.at) > SIZES.air.near * .5))) rid(c);
      for (const size of sizes) {
        if (companies.every((c) => c.at || c.size !== size)) continue;
        const S = SIZES[size], taken = new Set(companies.map((c) => c.at)), open = haunts(size, eye.x, eye.z, S.near).filter((p) => !taken.has(p)).sort((a, b) => off(a) - off(b));
        for (const p of open) { const c = companyFor(size, p, night); if (c) deal(c, p, night); }
      }
    },
  };
}
