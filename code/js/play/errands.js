// ERRANDS: in each town of the country someone waits at the crossing (country/townsfolk.js `host`) with something to ask of a
// traveller -- to carry a letter to another town, to go and see a monument and come back to tell of it, or to bring home an animal that
// strayed (country/stray.js). Whoever one meets on the roads tells of a place, too. One errand at a time; the
// arrow (finds.goal) leads there. For thanks they tell of a place not yet found: it stands on the map by its name (finds.tell).
// Kept with the world in the browser's storage. No page in here: what is said comes back as text.
//   const errands = createErrands({ land, finds, key, nameOf, lines, beast })     lines: assets/world/errands.json; beast: the animal kept here, or none
//   errands.meet(place) -> { text, ask }       what is said at this town's crossing; ask: it can be taken on (accept)
//   errands.accept(place) -> the place it leads to
//   errands.update(eye) -> { home: the place to go back to, stray } the moment what one was sent for is reached or found, else null
//   errands.lost -> { x, z, found } the strayed animal, or null
//   errands.rumour({ x, z }) -> what someone on the road there says
//   errands.waiting(place) -> "ask" | "home" (it is awaited here) | null
import { rng } from "../base/rng.js";
import { cropAt } from "../country/fields.js";

const REACH = 1700, NEWS = 5200;                    // m: the farthest errand; the farthest place told of
const STRAY = { from: 180, to: 420, tries: 40, seen: 6 };   // m from the town's edge; the places tried; as near as it is found
const DIRS = ["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"];   // (+x east, +z south)
const lived = (p) => p?.kind === "town" || p?.kind === "hamlet";

export function createErrands({ land, finds, key, nameOf, lines, beast = null }) {
  const store = "bannerfield-errands:" + key; let S = { now: null, done: {} };   // now: { kind, from, to, seen } (places by their cell); done: errands by the town that gave them
  try { S = JSON.parse(localStorage.getItem(store)) ?? S; } catch { /* (no storage: for this visit) */ }
  const save = () => { try { localStorage.setItem(store, JSON.stringify(S)); } catch { /* (as above) */ } };
  const cell = (p) => (p.stray ? { x: p.x, z: p.z } : [p.i, p.j]), at = (c) => (Array.isArray(c) ? land.place(...c) : { ...c, stray: true, id: "stray", hx: 0, hz: 0 }), same = (c, p) => c[0] === p.i && c[1] === p.j;
  const dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), around = (p, R) => land.placesIn(p.x - R, p.z - R, p.x + R, p.z + R).filter((q) => q.id !== p.id && dist(p, q) < R);
  const pick = (r, a) => a[Math.floor(r() * a.length)];
  const said = (line, from, { to, news, by } = {}) => {
    const q = news ?? to, m = q ? dist(from, q) : 0, way = q ? DIRS[(Math.round(Math.atan2(q.z - from.z, q.x - from.x) / (Math.PI / 4)) + 8) % 8] : "";
    return line.replace(/\{(\w+)\}/g, (_, k) => ({ way, far: m < 1000 ? `${Math.round(m / 100) * 100} metres` : `${(m / 1000).toFixed(1)} kilometres`, from: by && nameOf(by), to: to && !to.stray && nameOf(to), beast, news: news && nameOf(news) })[k]);
  };
  // where p's animal has strayed to: open dry ground off the roads and the fields
  function strayed(p, r) {
    for (let n = 0; n < STRAY.tries; n++) {
      const a = r() * Math.PI * 2, m = Math.max(p.hx, p.hz) + STRAY.from + r() * (STRAY.to - STRAY.from), x = Math.round(p.x + Math.cos(a) * m), z = Math.round(p.z + Math.sin(a) * m);
      if (land.outside(x, z) > 30 && land.waterSD(x, z) > 15 && (land.roadAt(x, z)?.d ?? 99) > 12 && land.wooded(x, z) < .2 && !cropAt(land, x, z) && !land.placesIn(x - 25, z - 25, x + 25, z + 25).length) return at({ x, z });
    }
    return null;
  }
  // what town p has to ask: the same until it is done, then the next
  function offer(p) {
    const r = rng(p.seed + 911 + 7919 * (S.done[p.id] ?? 0)), near = around(p, REACH), towns = near.filter(lived), sights = near.filter((q) => q.monument), stray = beast && r() < .35 ? strayed(p, r) : null;
    if (stray) return { kind: "stray", to: stray, line: pick(r, lines.stray.ask) };
    const kind = !towns.length || (sights.length && r() < .5) ? "sight" : "letter";
    const all = kind === "sight" ? sights : towns, fresh = all.filter((q) => !finds.has(q)), to = pick(r, fresh.length ? fresh : all);
    return to ? { kind, to, line: pick(r, lines[kind].ask) } : null;
  }
  function finish(p, { kind, from, to }) {
    const giver = at(from), r = rng(p.seed + (S.done[giver.id] ?? 0)), text = said(pick(r, lines[kind].thanks), p, { to: at(to), by: giver });
    S.done[giver.id] = (S.done[giver.id] ?? 0) + 1; S.now = null; save();
    const news = around(p, NEWS).filter((q) => q.kind !== "lake" && !finds.knows(q)).sort((a, b) => !a.monument - !b.monument || dist(p, a) - dist(p, b))[0];
    if (news) finds.tell(news);
    return news ? `${text} ${said(pick(r, lines.news), p, { news })}` : text;
  }
  const awaited = (p) => { const e = S.now; return !!e && (e.kind === "letter" ? same(e.to, p) : e.seen && same(e.from, p)); };
  const errands = {
    count: () => Object.values(S.done).reduce((a, b) => a + b, 0),
    waiting: (p) => !lived(p) ? null : awaited(p) ? "home" : !S.now && offer(p) ? "ask" : null,
    meet(p) {
      const e = S.now, r = rng(p.seed + 5 + errands.count());
      if (awaited(p)) return { text: finish(p, e), ask: false };
      if (e) return { text: same(e.from, p) ? said(pick(r, lines[e.kind].remind), p, { to: at(e.to) }) : pick(r, lines.chat), ask: false };
      const o = offer(p); return o ? { text: said(o.line, p, { to: o.to }), ask: true } : { text: pick(r, lines.chat.slice(1)), ask: false };
    },
    accept(p) { const { kind, to } = offer(p); S.now = { kind, from: cell(p), to: cell(to), seen: false }; save(); if (!to.stray) finds.tell(to); return finds.goal = to; },
    update(eye) {
      const e = S.now, stray = e?.kind === "stray"; if (!e || e.seen || e.kind === "letter") return null;
      if (stray ? Math.hypot(e.to.x - eye.x, e.to.z - eye.z) > STRAY.seen : !finds.here || !same(e.to, finds.here)) return null;
      e.seen = true; save(); return { home: finds.goal = at(e.from), stray };
    },
    get lost() { const e = S.now; return e?.kind === "stray" ? { ...e.to, found: e.seen } : null; },
    rumour(spot) {
      const news = around(spot, REACH).filter((q) => q.kind !== "lake" && !finds.knows(q)).sort((a, b) => dist(spot, a) - dist(spot, b))[0]; if (!news) return pick(Math.random, lines.chat.slice(1));
      finds.tell(news); return said(pick(Math.random, lines.road), spot, { news });
    },
  };
  if (S.now) finds.goal = at(S.now.seen ? S.now.from : S.now.to);   // (taken on at an earlier visit)
  return errands;
}
