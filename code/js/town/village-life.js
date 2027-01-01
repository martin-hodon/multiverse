// Village life: the villagers' day. Every villager has a HOME -- a house and
// a place in one of its beds (the houses export `beds`; two to a bed, as
// families slept) -- and a JOB: a work spot some building exports
// (folkSpots with role "work": the miller, the inn's keeper, the market's
// vendors, baker, potter, smith, weaver, spinner, tailor, the priest, a
// fisher on the jetty), or carrying what one place makes to where it is
// wanted, or farming: a place in a field, the orchard or the currant rows --
// or, those left over, no trade at all: out and about all day.
//
// THE TRADE (economy.js): every bout of work takes and makes goods. A maker
// short of something fetches it himself if no carrier has it on the way; what
// people go out for they buy where it lies, and carry home.
//
// The day (night is the world's N switch, the hours the real clock's bell):
//   night   home to bed, asleep -- but the keeper keeps the inn, and some go
//           to the inn to eat first (if a seat is free), then home
//   hours   when the bell strikes, half of those awake go to church and sit
//           (or stand at the back) ten minutes, then go on
//   work    at their spot, arms busy (a gesture by trade: hoeing, selling,
//           kneading...); now and then an outing -- to the inn to eat (a seat
//           free), to the market or a shop to buy and home with it, for a
//           rest at the well or on a bench -- then back to work
//   haul    a carrier walks to where a good lies, takes it up, brings it where
//           it is wanted most, and looks for the next
//   evening some go out: to the theatre, the cinema, the gym (places marked `show`)
//   inn     never empty: at least MIN_INN guests, day and night -- one whose
//           meal is over waits until someone new has come in and sat down
//   bard    the fountain's musician (a work spot flagged `bard`): the demo
//           plays their songs while they stand there (bards())
//   rain    (world isWet) those whose place is under the sky -- in the
//           fields, at the mill's door -- go in: to the inn if it has a seat,
//           else inside their own door, and wait there until it stops; and
//           everyone walking hurries (RAIN), by day with both hands held over
//           the head (the `cover` gesture)
// Walking: out of the door (down the stairs first, from an upstairs bed),
// the path network's shortest way (paths.js routeGraph), in at the door,
// to the spot; doors open as they pass. Each villager is one person in four
// poses (walking, seated, lying, carrying a sack) -- four composite
// entries, one shown -- moved on the world's fixed tick by its own seeded
// stream (deterministic, like every wanderer) and drawn between ticks by the
// shared tracks.
import { rng } from "../base/rng.js";
import { laneFrom } from "../land/paths.js";
import { handIndex } from "../items/tools.js";
import { createEconomy } from "./economy.js";

const CHURCH = 600, EAT = [240, 420], SHOP = [25, 60], WORK = [35, 90], REST = [60, 150], SHOW = [300, 600], WAIT = [15, 40], HANDOVER = [5, 10];   // seconds
const OUTING = { eat: .06, shop: .16, rest: .08, idle: 3 };   // the chance of each after a bout of work; so much likelier for one with no trade
const EVENING = { eat: .25, out: .35 };   // the share who go to the inn, or out, before bed
const HANDS = { carry: 1 / 8, farm: 1 / 6 };   // the share of the people kept for carrying and for the fields
// (what a site IS comes from the town plan, not its key: `home`, `role` "inn" or "church", `farm` -- town.js)
// farm work by what grows there (people.js GESTURES; the tool rides in the right hand)
const FARMWORK = (def) => (["rye", "barley"].includes(def.crop) ? ["mow", "scythe"] : def.crop === "soil" ? ["dig", "spade"] : def.crop ? ["hoe", "hoe"] : ["pick", null]);
const MIN_INN = 3;
const RAIN = { hurry: 1.35, stagger: 6, wait: [20, 40] };   // walking faster in the wet; seconds to react; seconds between looks out

// world: { sites (the village's and hamlet's), BUILDINGS, siteZ, supportAt, router (routeGraph), makePerson,
//          gaitBase, herd (a composite), track, talkers, isNight(), bellHour(), doors, count }
export function createVillageLife(world) {
  const { sites, BUILDINGS, siteZ, supportAt, router, makePerson, personKind = null, gaitBase, herd, track, talkers, isNight, bellHour, doors = [], count = 32,
          isWet = () => false, roofed = () => true, trades = null } = world;
  const sky = (sp) => (sp.sky ??= !roofed(sp.x, sp.z, (sp.y ?? 0) + .1));   // (a place under the open sky: the rain sends them in from it)
  const toW = (s, x, z) => [s.x + x, siteZ(s) + z];
  const doorOf = new Map(sites.map((s) => {
    const d = BUILDINGS[s.key].doors?.[0];
    if (!d) return [s, null];
    const alongZ = Math.abs(Math.abs(d.yaw ?? 0) - 90) < 1;   // a doorway spanning z sits in a wall facing x
    const nx = alongZ ? -Math.sign(d.x || 1) : 0, nz = alongZ ? 0 : -Math.sign(d.z || 1);   // inward: toward the middle
    return [s, { inn: toW(s, d.x + nx * 1.0, d.z + nz * 1.0), out: toW(s, d.x - nx * 1.3, d.z - nz * 1.3) }];
  }));
  // a place to be: where (x, y the floor or seat top, z), facing h, in what pose, reached through the
  // site's door and `via` (inside the house), `goal` the last step (a bed's foot); `by` who has it
  const spot = (s, x, y, z, o = {}) => { const [wx, wz] = toW(s, x, z); return { s, x: wx, y, z: wz, h: 0, pose: "stand", via: [], goal: [wx, wz], door: doorOf.get(s), by: null, ...o }; };
  const WORKS = [], EATS = [], SHOPS = [], PEWS = [], FIELDS = [], BEDS = [], RESTS = [], SHOWS = [];
  const eco = trades ? createEconomy(trades, sites.map((s) => Object.assign(s, { crop: BUILDINGS[s.key].crop }))) : null;
  const HOMES = sites.filter((s) => s.home && doorOf.get(s));
  for (const s of sites) {
    const def = BUILDINGS[s.key];
    // (a place that is not work is a guest's -- at the inn, in church, or a customer's where someone works: a shop, the
    //  market; a house's own table is its household's, not a shop)
    const shop = (def.folkSpots ?? []).some((sp) => sp.role === "work");
    for (const sp of def.folkSpots ?? []) {
      if (sp.crew) continue;   // (a crew's place: the building keeps its own people there -- index.html, a mine's miners)
      const q = spot(s, sp.x, sp.pose === "sit" ? sp.y : sp.y + .01, sp.z, { h: sp.h, pose: sp.pose === "sit" ? "sit" : "stand", bard: !!sp.bard,
                     late: !!sp.late, stride: sp.stride ?? 0, wear: sp.wear ?? null,
                     gesture: sp.gesture ?? (sp.role === "work" ? "sell" : s.role === "inn" && sp.pose === "sit" ? "eat" : null), tool: sp.tool ?? null });
      const list = sp.role === "work" ? WORKS : sp.show ? SHOWS : s.role === "inn" ? EATS : s.role === "church" ? PEWS : !shop ? null : eco && !eco.at(s) ? RESTS : SHOPS;   // (a rest: at the fountain, in the bath -- where nothing is sold)
      list?.push(q);
    }
    if (s.farm) {   // a few places spread over the field, each facing its own way
      const [fw, fd] = def.footprint, r = rng(s.x * 7 + 11), [gesture, tool] = FARMWORK(def);
      for (const [a, b] of [[-.3, -.25], [.3, .25], [-.3, .3], [.3, -.3]]) {
        const x = a * (fw - 3), z = b * (fd - 3);
        FIELDS.push(spot(s, x, supportAt(s.x + x, siteZ(s) + z, 1e9), z, { h: r() * Math.PI * 2, door: null, gesture, tool }));
      }
    }
    if (s.home && def.beds && doorOf.get(s)) {   // (a home: the town plan says which sites are lived in -- and its beds are reached through its door)
      const up = (def.ways?.up ?? []).map(([x, z]) => toW(s, x, z)), upStorey = def.ways?.upStorey ?? [];
      // the way up to a storey: every point up to the first that reaches it (not on to the foot of the next flight)
      const upTo = (st) => { const out = []; for (let i = 0; i < up.length; i++) { out.push(up[i]); if ((upStorey[i] ?? st) >= st) break; } return out; };
      def.beds.forEach((b, i) => {
        const a = b.yaw ?? 0, ax = Math.cos(a), az = -Math.sin(a);   // the bed's own x, turned: the sleepers lie side by side along it
        for (const o of b.one ? [0] : [-.38, .38]) {   // two sleepers to a bed, side by side (one to a hammock)
          const q = spot(s, b.x + o * ax, b.y + .05, b.z + o * az, { pose: "lie", h: Math.PI / 2 + a, yaw: a, via: b.storey ? upTo(b.storey) : [],
                                                                    goal: toW(s, b.foot[0] + o * ax, b.foot[1] + o * az) });
          q.slot = i * 2 + (o > 0); BEDS.push(q);
        }
      });
    }
  }
  // the church's back, for those the pews cannot seat: standing a step inside the door
  const church = sites.find((s) => s.role === "church"), cd = church && doorOf.get(church);
  if (cd) for (let k = 0; k < 10; k++) {
    const [ix, iz] = cd.inn, [ox, oz] = cd.out, nx = (ix - ox) / 2.3, nz = (iz - oz) / 2.3;   // inward unit (door in/out are 2.3m apart)
    const u = (k % 5 - 2) * .75, w = .4 + Math.floor(k / 5) * .8;
    PEWS.push({ s: church, x: ix + nx * w - nz * u, y: supportAt(ix, iz, 1e9) + .01, z: iz + nz * w + nx * u, h: Math.atan2(-nz, nx), pose: "stand", via: [], goal: null, door: cd, by: null, back: true });
    PEWS[PEWS.length - 1].goal = [PEWS[PEWS.length - 1].x, PEWS[PEWS.length - 1].z];
  }
  // WHERE GOODS ARE TAKEN UP AND LAID DOWN at a place of the trade: the mill's own spot for it; inside a workshop's door; behind
  // whoever works there under the open sky; else at the edge toward the paths
  const counters = new Map();
  function counterOf(p) {
    if (counters.has(p)) return counters.get(p);
    const s = p.site, def = BUILDINGS[s.key], d = doorOf.get(s), w = WORKS.find((q) => q.s === s) ?? FIELDS.find((q) => q.s === s);
    const at = (x, z, o = {}) => ({ s, x, y: supportAt(x, z, 1e9) + .01, z, h: 0, pose: "stand", via: [], goal: [x, z], door: null, by: null, shared: true, ...o });
    let c;
    if (def.drop) { const [x, z] = toW(s, def.drop.x, def.drop.z); c = at(x, z, { h: Math.PI / 2 }); }
    else if (d && (s.home || s.role)) c = at(...d.inn, { y: .16, door: d });
    else if (w) c = at(w.x - Math.cos(w.h) * .9, w.z + Math.sin(w.h) * .9, { h: w.h, door: w.door });
    else {
      const [fw, fd] = def.footprint, near = router.nearest([s.x, siteZ(s)]), out = (v, half) => Math.max(-half - .7, Math.min(half + .7, v));
      const dx = near[0] - s.x, dz = near[1] - siteZ(s), side = Math.abs(dx) / fw > Math.abs(dz) / fd;
      c = at(...toW(s, side ? Math.sign(dx) * (fw / 2 + .7) : out(dx, fw / 2 - 1.5), side ? out(dz, fd / 2 - 1.5) : Math.sign(dz) * (fd / 2 + .7)), { h: Math.atan2(dz, -dx) });
    }
    counters.set(p, c);
    return c;
  }
  // field places round the fields: every field's first place, then every second place... -- the farmers
  // spread over all the crops (grain, vegetables, the plowed field, the fruit) before any field gets two
  FIELDS.forEach((q, i) => { q.slot = i - FIELDS.findIndex((p) => p.s === q.s); });
  FIELDS.sort((a, b) => a.slot - b.slot);
  // beds house by house, slot by slot: villagers fill every house before any bed takes a second sleeper
  BEDS.sort((a, b) => a.slot - b.slot);
  const n = Math.min(count, BEDS.length);

  // ---- the villagers
  const vs = [];
  const keeperSpot = WORKS.find((q) => q.s.role === "inn");
  // one at every place first, then the hands the trade needs -- carriers, farmers -- and only then a place's second and third
  const nth = (q) => WORKS.filter((p) => p.s === q.s).indexOf(q), firsts = WORKS.filter((q) => !nth(q)), rest = WORKS.filter(nth).sort((a, b) => nth(a) - nth(b));
  firsts.sort((a, b) => (b === keeperSpot) - (a === keeperSpot) || !!eco?.at(b.s) - !!eco?.at(a.s));
  const some = (what, share) => Array(Math.ceil(n * share)).fill(what), hands = [...(eco ? some("carry", HANDS.carry) : []), ...(FIELDS.length ? some("farm", HANDS.farm) : [])];
  const jobs = [...firsts.slice(0, n - hands.length), ...hands, ...firsts.slice(n - hands.length), ...rest];
  // WHO DOES WHAT: the jobs in order, each to the first villager left who may do it -- the priest's place and the
  // forge a man's -- and those left over have no trade ("idle"). One at work dresses for it (people.js `work`: the wardrobe's working
  // outfits, never a lady's gown in a field): all but the priest, the keeper and the vendors, the tailor, the musicians
  const MENS = new Set(["bless", "hammer"]), FINE = new Set(["sell", "bless", "sew", "play", "strum", "dance"]);
  const jobOf = new Array(n).fill("idle"), left = [...Array(n).keys()];
  for (const job of jobs) {
    const k = left.findIndex((i) => typeof job === "string" || !MENS.has(job.gesture) || personKind?.(500 + i * 13, true) !== "woman");
    if (k >= 0) jobOf[left.splice(k, 1)[0]] = job;
  }
  let farmers = 0;
  for (let i = 0; i < n; i++) {
    const seed = 500 + i * 13, r = rng(seed * 31 + 7), job = jobOf[i];
    const work = typeof job === "string" || !(job.bard || FINE.has(job.gesture)), outfit = job.wear ?? undefined;   // (wear: a costume by its name, wardrobe.json `outfits` -- a player's)
    const walkDef = makePerson({ seed, adult: true, work, outfit }), sitDef = makePerson({ seed, adult: true, pose: "sit", work, outfit });
    const lieDef = makePerson({ seed, adult: true, pose: "lie", work, outfit }), carryDef = makePerson({ seed, adult: true, pose: "carry", work, outfit });
    const S = walkDef.hipY / .919, tall = walkDef.hipY / .525;   // the body's scale and height (people.js: hips at .525 of the height)
    carryDef.parts.push({ id: "load", parent: "pelvis", shape: "capsule", size: { r: .16 * S, len: .22 * S }, geomRot: [90, 0, 0], pos: [.3 * S, .3 * S, 0], color: 0xcbb68c, edge: 0 });   // the sack in the arms
    const workSpot = job === "farm" ? FIELDS[farmers++ % Math.max(1, FIELDS.length)] : typeof job === "string" ? null : job;
    const vr = { walk: herd.add(walkDef), sit: herd.add(sitDef), lie: herd.add(lieDef), carry: herd.add(carryDef) };
    const bed = BEDS[i], house = bed.s, hd = doorOf.get(house);
    const v = { id: i, kind: walkDef.kind, dress: walkDef.outfit.style, r, vr, sitAt: sitDef.sitAt, tall, hand: handIndex(walkDef), handL: handIndex(walkDef, "L"), lamp: i % 3 !== 2, base: gaitBase(walkDef), speed: 1.1 + r() * .4, bed, house, job, load: null, haul: null,
                work: workSpot,
                keeper: job === keeperSpot || !!job.late, homeStand: { s: house, x: hd.inn[0], y: .16, z: hd.inn[1], h: 0, pose: "stand", via: [], goal: hd.inn, door: hd, by: null, shared: true },
                pos: [0, 0, 0], h: 0, animT: r() * 10, at: null, lane: null, s: 0, goal: null, until: 0, night: null };
    if (v.work && typeof job !== "string" && job !== "farm") v.work.by = v;
    v.place = eco?.at(v.work?.s);   // (where in the trade the work is done)
    if (!v.work) v.work = v.homeStand;   // no fields to farm (a volcanic island's village): the day spent at the own door
    // Stand him in his own doorway, in one pose, BEFORE the first tick. Until his routine first ran, all four
    // of his poses were drawn and all of them sat at the origin -- so the opening frames of every session put
    // every villager in the world (four figures each) in one pile on one spot: the wrong picture, and the
    // heaviest thing this renderer can be asked to draw.
    // ...and housemates share a doorway, so give each his own half-metre of it: figures standing in exactly
    // the same place are the one case where this renderer pays twice for one silhouette
    const jr = rng(seed * 17 + 3);
    v.pos = [hd.inn[0] + (jr() - .5) * 1.1, .16, hd.inn[1] + (jr() - .5) * 1.1];
    v.h = jr() * 6.2832;
    for (const key in vr) {
      const an = vr[key];
      an.hidden = key !== "walk";                  // one pose shown, the other three held back
      an.position.set(v.pos[0], v.pos[1], v.pos[2]);
      an.rotY = v.h;
      an.animT = v.animT;
    }
    vs.push(v);
    // (figure: the pose shown now -- its face is the one that changes; asleep: in bed, where only a cough or a sneeze comes)
    talkers.push({ p: vr.walk, seed, kind: walkDef.kind, figure: () => Object.values(vr).find((an) => !an.hidden) ?? vr.walk, asleep: () => v.at === v.bed && !v.lane });
    track(() => [v.pos[0], v.pos[1], v.pos[2], v.h, v.animT], (a) => place(v, a), { angles: [3] });
  }
  const rand = (v, [a, b]) => a + v.r() * (b - a);
  // a load: a sack in the arms (the figure that carries one), or something in the hand (holders)
  const inArms = (v) => v.load && eco.goods[v.load].in === "sack", gait = (v) => (inArms(v) ? "carry" : "walk");
  const show = (v, k) => { for (const key in v.vr) v.vr[key].hidden = key !== k; };
  function place(v, a) { if (v.down) return; for (const key in v.vr) { const an = v.vr[key]; an.position.set(a[0], a[1], a[2]); an.rotY = a[3]; an.animT = a[4]; } }
  const free = (list, v) => { const f = list.filter((q) => !q.by || q.by === v); return f.length ? f[Math.floor(v.r() * f.length)] : null; };

  // ---- walking: from where they are to a spot
  const exitOf = (sp) => (sp.door ? [...[...sp.via].reverse(), sp.door.inn, sp.door.out] : []);
  const entryOf = (sp) => (sp.door ? [sp.door.out, sp.door.inn, ...sp.via] : []);
  function pathTo(v, sp) {
    const from = [v.pos[0], v.pos[2]], at = v.at;
    let pts;
    if (at && at.s === sp.s && sp.door && at.door === sp.door) pts = [from, ...[...at.via].reverse(), sp.door.inn, ...sp.via];   // within one house
    else {
      const out = at ? exitOf(at) : [], inn = entryOf(sp);
      const a = out.length ? out[out.length - 1] : from, b = inn.length ? inn[0] : sp.goal;
      pts = [from, ...out, ...router.route(a, b), ...inn];
    }
    pts.push(sp.goal);
    return pts.filter((p, i) => !i || Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > .05);
  }
  function go(v, sp, t, dur, onArrive) {
    if (isWet() && !isNight() && sp !== v.bed && sky(sp)) {   // (raining: not out there -- in, until it stops)
      sp = free(EATS, v) ?? v.homeStand; dur = rand(v, RAIN.wait); onArrive = null; v.sheltering = true; letGo(v); v.buying = null;
    } else v.sheltering = false;
    const pts = pathTo(v, sp);
    if (v.at && !v.at.shared && v.at.by === v) v.at.by = null;
    if (!sp.shared) sp.by = v;
    Object.assign(v, { at: null, goal: sp, dur, onArrive, s: 0, lane: pts.length > 1 ? laneFrom(pts, true) : null });
    show(v, gait(v));
    for (const key in v.vr) v.vr[key].work = 0;
    v.vr.walk.ampT = v.vr.carry.ampT = 1;
    if (!v.lane) arrive(v, t);
    return true;
  }
  function arrive(v, t) {
    const sp = v.goal, cb = v.onArrive;
    v.lane = null; v.onArrive = null;
    cb?.();
    settle(v, sp);
    v.until = isWet() && sp !== v.bed && sky(sp) ? t : t + v.dur;   // (come out under the sky while it rains -- set off before it began: in again)
    if (v.pending) { const [q, d] = v.pending; v.pending = null; go(v, q, t, d); }
  }
  function settle(v, sp) {   // arrived: take the spot's pose
    v.at = sp; v.h = sp.h;
    let k;
    if (sp.pose === "lie") {   // the lying figure runs from its origin (the feet) along its heading: head to the headboard (the bed's -z)
      const a = sp.yaw ?? 0;
      k = "lie"; v.pos = [sp.x + Math.sin(a) * v.tall * .47, sp.y, sp.z + Math.cos(a) * v.tall * .47];
    }
    else if (sp.pose === "sit") { k = "sit"; v.pos = [sp.x, v.sitAt(sp.y), sp.z]; }
    else { k = gait(v); v.pos = [sp.x, sp.y, sp.z]; }
    show(v, k);
    for (const key in v.vr) v.vr[key].work = 0;
    if (sp.gesture && !v.load) Object.assign(v.vr[k], { gesture: sp.gesture, work: 1 });   // hands busy: the spot's trade (or a guest's meal)
    v.vr.walk.ampT = v.vr.carry.ampT = sp.stride ? 1 : 0;   // (a running machine: the legs go, the floor goes the other way)
    place(v, [...v.pos, v.h, v.animT]);
  }

  // ---- the trade: hauling, and going out to buy
  const eat = (v, q, t) => go(v, q, t, rand(v, EAT), () => { const p = eco?.at(q.s); if (p) eco.eat(p); });
  function haul(v, t, h) {   // there for it, here with it
    v.haul = h;
    go(v, counterOf(h.from), t, rand(v, HANDOVER));
    return true;
  }
  function hauling(v, t) {   // one step further on it: at the store it lies in, take it up; where it is wanted, lay it down
    const h = v.haul;
    if (h.up) { eco.lay(h); v.haul = v.load = null; return false; }
    eco.lift(h); v.load = h.good;
    return go(v, counterOf(h.to), t, rand(v, HANDOVER));
  }
  function letGo(v) { if (v.haul) eco.drop(v.haul); v.haul = v.load = null; }   // (called away on the road)
  function toShop(v, t) {   // to where it is to be had, and home with it
    const want = eco?.shopping(v.r());
    if (!want) { const q = free(SHOPS, v); return q && go(v, q, t, rand(v, SHOP)); }
    const q = free(SHOPS.filter((p) => p.s === want.at.site), v) ?? counterOf(want.at);
    v.buying = want;
    return go(v, q, t, rand(v, SHOP));
  }
  function bought(v, t) {
    const { good, at } = v.buying; v.buying = null;
    if (!eco.buy(good, at)) return false;   // (sold out while he stood there)
    v.load = good;
    return go(v, v.homeStand, t, rand(v, HANDOVER), () => { v.load = null; });
  }

  // ---- the inn: never fewer than MIN_INN guests (seated, or on their way in)
  const lifeR = rng(4711);
  const inInn = (v) => EATS.includes(v.lane ? v.goal : v.at);
  const guests = () => vs.reduce((n, v) => n + inInn(v), 0);
  function recruit(t) {   // someone idle comes in to eat: the awake first; by night, if need be, one gets up again
    const idle = vs.filter((v) => !v.lane && !v.keeper && !v.haul && !v.buying && v.job !== "carry" && !inInn(v) && !PEWS.includes(v.at));
    const awake = idle.filter((v) => v.at !== v.bed), pool = awake.length ? awake : idle;
    const q = pool.length && free(EATS, pool[0]);
    if (!q) return;
    const v = pool[Math.floor(lifeR() * pool.length)];
    v.ate = true;   // (by night: back to bed after the meal)
    eat(v, q, t);
  }

  // ---- what next
  function decide(v, t) {
    const night = isNight();
    if (night !== v.night) { v.night = night; v.ate = false; v.eatTonight = v.r() < EVENING.eat; v.outTonight = v.r() < EVENING.out; }
    if (EATS.includes(v.at)) {   // the meal is over -- but nobody leaves an inn that would drop below MIN_INN
      if (guests() - 1 < MIN_INN) recruit(t);
      if (vs.filter((u) => u !== v && EATS.includes(u.at)).length < MIN_INN) { v.until = t + 10; return; }   // stay till the newcomer sits
    }
    if (night && !v.keeper) {
      letGo(v); v.buying = null;
      if (v.outTonight) { v.outTonight = false; const q = free(SHOWS, v); if (q) return go(v, q, t, rand(v, SHOW)); }
      if (v.eatTonight && !v.ate && v.at?.s.role !== "inn") { const q = free(EATS, v); v.ate = true; if (q) return eat(v, q, t); }
      if (v.at === v.bed) { v.until = t + 20; return; }   // asleep
      return go(v, v.bed, t, 20);
    }
    if (isWet() && v.at && v.at !== v.bed) {   // raining: out under the sky, in (go() finds where); in already, stay in
      if (sky(v.at)) return go(v, v.at, t, 0);
      if (v.sheltering) { v.until = t + rand(v, RAIN.wait); return; }
    }
    if (v.haul && hauling(v, t)) return;
    if (v.buying && bought(v, t)) return;
    if (v.job === "carry") {   // the next good somebody waits for; none: a rest till there is
      const h = eco.haul();
      if (h) return haul(v, t, h);
      const q = v.at === v.homeStand || RESTS.includes(v.at) ? v.at : free(RESTS, v) ?? v.homeStand;
      if (q !== v.at) return go(v, q, t, rand(v, WAIT));
      v.until = t + rand(v, WAIT); return;
    }
    if (v.at === v.work || v.job === "idle") {   // a bout done: what it made; and now and then an outing
      if (v.place && eco.work(v.place) === "short") { const h = eco.haul(v.place); if (h) return haul(v, t, h); }
      const k = v.job === "idle" ? OUTING.idle : 1;
      let u = v.keeper ? 1 : v.r() / k;
      if ((u -= OUTING.eat) < 0) { const q = free(EATS, v); if (q) return eat(v, q, t); }
      else if ((u -= OUTING.shop) < 0) { if (toShop(v, t)) return; }
      else if ((u -= OUTING.rest) < 0) { const q = free(v.r() < .5 && SHOWS.length ? SHOWS : RESTS, v); if (q) return go(v, q, t, rand(v, REST)); }
      v.until = t + rand(v, WORK);
      if (v.at === v.work) return;
    }
    return go(v, v.work, t, rand(v, WORK));
  }
  // the bell: half of those awake (a different half each hour) to church for ten minutes
  function bell(t, hour) {
    for (const v of vs) {
      if (v.down) continue;   // (struck down, combat.js)
      if ((v.id + hour) % 2 || v.at === v.bed || v.goal === v.bed || v.keeper) continue;
      const q = free(PEWS.filter((p) => !p.back), v) ?? free(PEWS, v);
      if (!q) continue;
      q.by = v;
      if (v.haul?.up || v.buying) continue;   // (with a load on the shoulder: next hour)
      letGo(v);
      if (v.lane) v.pending = [q, CHURCH];   // on their way somewhere: church once they get there
      else { v.load = null; go(v, q, t, CHURCH); }
    }
  }
  // doors swing open as they pass (and shut behind them): only doors of the village's own buildings
  const ours = doors.filter((d) => !d.win && sites.some((s) => { const f = BUILDINGS[s.key].footprint; return Math.abs(d.wx - s.x) < f[0] / 2 + 1 && Math.abs(d.wz - siteZ(s)) < f[1] / 2 + 1; }));
  function doorsTick() {
    for (const d of ours) {
      const near = vs.some((v) => v.lane && Math.abs(v.pos[0] - d.wx) < 1.7 && Math.abs(v.pos[2] - d.wz) < 1.7 && Math.abs(v.pos[1] - d.wy) < 1.6);
      if (near && !d.open) { d.open = true; d.byLife = true; }
      else if (!near && d.byLife) { d.open = false; d.byLife = false; }
    }
  }

  let started = false, lastHour = -1, lastWet = false;
  function start(t) {   // at their places when the world begins: in bed by night, at work by day
    const night = isNight();
    for (const v of vs) {
      if (v.down) continue;   // (struck down, combat.js)
      v.night = night; v.eatTonight = false;
      const sp = night && !v.keeper ? v.bed : v.work;
      if (!sp.shared) sp.by = v;
      settle(v, sp);
      v.until = t + v.r() * 60;
    }
    // the inn starts with its company already seated: farmers off work for a meal
    for (const v of [...vs.filter((u) => u.job === "idle"), ...vs.filter((u) => u.job === "farm")].slice(0, MIN_INN)) {
      const q = free(EATS, v); if (!q) break;
      v.at.by = null; q.by = v; settle(v, q); v.until = t + rand(v, EAT);
    }
    started = true;
  }
  function step(t) {   // one fixed tick of the world
    if (!started) start(t);
    const hr = bellHour();
    if (hr >= 0 && hr !== lastHour) { if (lastHour !== -2) bell(t, hr); lastHour = hr; }
    const dt = world.TICK ?? .05, wet = isWet();
    if (wet !== lastWet) {   // the rain begins: those out under the sky go in (one after another); it stops: the sheltering go back out
      lastWet = wet;
      for (const v of vs) if (!v.lane && !v.down && (wet ? v.at && v.at !== v.bed && sky(v.at) : v.sheltering)) v.until = Math.min(v.until, t + v.r() * RAIN.stagger);
    }
    for (const v of vs) {
      if (v.down) continue;   // (struck down, combat.js)
      if (v.lane) {
        const speed = v.speed * (wet ? RAIN.hurry : 1), walk = v.vr.walk, cover = wet && !isNight() && !v.load;   // (by day: by night the hands hold a lantern)
        if (cover !== (walk.gesture === "cover")) { walk.gesture = cover ? "cover" : undefined; walk.work = cover ? 1 : 0; }   // (hands held over the head: people.js GESTURES)
        v.s = Math.min(v.lane.total, v.s + speed * dt);
        const [x, z] = v.lane.at(v.s);
        v.h = v.lane.heading(v.s);
        v.pos = [x, supportAt(x, z, v.pos[1] + .6) + .01, z];
        v.animT += speed * dt / v.base;
        if (v.s >= v.lane.total - 1e-6) arrive(v, t);
      } else { v.animT += (v.at?.stride ?? 0) * dt / v.base; if (t >= v.until) decide(v, t); }
    }
    if (guests() < MIN_INN) recruit(t);
    eco?.tick(dt / 60);
    doorsTick();
  }
  const where = (v) => (v.lane ? "walking to " + (v.goal === v.bed ? "bed" : v.goal.s.key) : v.at === v.bed ? "asleep" : (v.at?.s.key ?? "?") + (v.at === v.work ? " (work)" : ""));
  return {
    step, villagers: vs,
    bell: (hour = 12, t) => bell(t ?? vs[0]?.until ?? 0, hour),   // (checks: ring it now)
    census: () => vs.map((v) => ({ id: v.id, job: typeof v.job === "string" ? v.job : v.job.s.key, home: v.house.key, where: where(v), load: v.load, haul: v.haul && `${v.haul.good} ${v.haul.from.trade}>${v.haul.to.trade}`, pos: v.pos.map((c) => +c.toFixed(2)) })),
    router, pathTo, guests,   // (checks)
    // the way from a point to the door of the i-th home and in (a child of the green running home at nightfall: tag.js
    // send) -- [from, ...the paths..., the door outside, inside]; null in a world with no home to go to
    homeWay: (from, i) => { const d = HOMES.length ? doorOf.get(HOMES[i % HOMES.length]) : null; return d ? [...router.route(from, d.out), d.inn] : null; },
    // who holds a tool now (at their work spot, standing, hands free): for tools.js to put it in their hand
    // ...and who walks the streets after dark: two in three carry a lantern, in the left hand (its glow: nightglow.js)
    holders: () => {
      const out = vs.filter((v) => !v.down && !v.lane && v.at === v.work && v.work?.tool && !v.load).map((v) => ({ an: v.vr.walk, tool: v.work.tool, hand: v.hand, trade: v.work.s?.trade ?? null, bard: !!v.work.bard }));   // (trade: the workshop's -- a smithy's hammer throws sparks; bard: the fountain's player, whose instrument is the song's)
      for (const v of vs) if (!v.lane && !v.down && v.at !== v.work && v.at?.tool) out.push({ an: v.vr.walk, tool: v.at.tool, hand: v.hand }, { an: v.vr.walk, tool: v.at.tool, hand: v.handL });   // (a guest's: a dumbbell in either hand)
      for (const v of vs) if (v.load && !v.down && !inArms(v)) out.push({ an: v.vr.walk, tool: eco.goods[v.load].in, hand: v.hand });   // (a basket, a pitcher)
      if (isNight()) for (const v of vs) if (v.lane && v.lamp && !v.down && !v.load) out.push({ an: v.vr.walk, tool: "lantern", hand: v.handL, lamp: true });
      return out;
    },
    bards: () => vs.filter((v) => v.at?.bard).map((v) => ({ id: v.id, seed: 500 + v.id * 13, pos: v.pos })),   // who is playing at their pitch now
    // one of a villager's figures struck down (combat.js): they lie where they fell, their day over, their spot freed
    strike(an) {
      const v = vs.find((u) => Object.values(u.vr).includes(an));
      if (!v || v.down) return false;
      letGo(v); v.down = true; v.lane = null;
      if (v.at && !v.at.shared && v.at.by === v) v.at.by = null;
      if (v.work?.by === v) v.work.by = null;
      return true;
    },
    // who does what, and in what (the checks: a worker in a working outfit, the priest a man)
    jobs: () => vs.map((v) => ({ id: v.id, kind: v.kind, dress: v.dress, job: typeof v.job === "string" ? v.job : v.job.gesture ?? "work" })),
    places: { works: WORKS.length, eats: EATS.length, shops: SHOPS.length, pews: PEWS.length, fields: FIELDS.length, beds: BEDS.length, rests: RESTS.length, shows: SHOWS.length },
    eco,
    // the one at work within reach of x, z, and what they say of their trade: { v, text } or null
    trader(x, z, reach) {
      const v = eco && vs.find((u) => !u.down && !u.lane && u.at === u.work && u.place && Math.hypot(u.pos[0] - x, u.pos[2] - z) < reach);
      return v ? { v, text: eco.says(v.place, (l) => l[Math.floor(Math.random() * l.length)]) } : null;
    },
  };
}
