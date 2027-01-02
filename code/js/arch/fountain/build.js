// A FOUNTAIN FROM ITS RECIPE (2027-01-01, docs/water.md "The fountain builder"): an architecture definition that carries
// `fountain` in place of parts says what it is made of -- a basin of some outline, what stands in it, bowls one over another,
// beasts, statues, jets, a wall behind or a roof over it -- and here it becomes parts, markers and a finish like any other
// building's. Called where definitions are unfolded (folded.js), so the game, the viewer, the checks and the cache all see
// the finished building; the viewer's panel (viewer/fountainbuilder.js) edits the recipe. Pure: no three.js, no scene.
//
//   fountain: {
//     paving  { shape, size (m across), pattern, palette } | null        people  false: nobody comes to draw water
//     steps   { count, rise, tread }                                     stone, trim, metal  { pattern, palette }
//     basin   { shape, size (reach from the middle), height, wall, section: plain|moulded|round|battered, water (0..1 full) } | null
//     centre  { kind: pedestal|rock|meta|spire|cube|column|lotus|bamboo|dandelion, h, r, sides, statues }
//     tiers   [ { bowl: dish|cup|shell|gadroon|beaker, r, h (its stem), b (the stem's thickness), stem: baluster|column|drum|none, water: rim|spouts|none, n } ]  from the foot up
//     crown   { kind: jet|ball|pinecone|urn|obelisk|statue|<a beast>, h, statue: { kind, pose, style, scale ... } }
//     beasts  [ { kind (beasts.js), count, at: rim|water|corners|under|outside, face: in|out, size, turn, water: false } ]
//     statues [ { count, r, y, on (its pedestal's height), turn, statue: {...} } ]
//     jets    [ { kind: middle|ring|grid|row, count, r, h, out, wide, gap } ]
//     wall    { w, h, t, head: flat|arch|gable, masks, mask (size) }      a wall fountain's, behind the basin
//     canopy  { posts, r, h, roof: dome|tent, taps }                      a fountain house's: posts round the basin, a roof
//     play    a show's name (water/show.js): lit, magic, avenue           stones  statues' stone: marble|bronze|limestone|gold ...
//   }
import { outline, inset, ringed, turned, cut, round } from "./shapes.js";
import { BEASTS, isBeast } from "./beasts.js";
import { fountainFinish } from "./finish.js";

const TAU = Math.PI * 2, { sin, cos, PI, max, min, hypot, abs } = Math, r3 = (v) => Math.round(v * 1e3) / 1e3;
const SHOWS = { none: 0, magic: 1, avenue: 2, lit: 3 };
const ring = (n, r, turn = 0) => Array.from({ length: n }, (_, i) => { const a = (i + turn) / n * TAU; return [r3(sin(a) * r), r3(cos(a) * r), a]; });   // (a: the yaw that faces outward)
const scaled = (profile, r, y, h) => profile.map(([q, t]) => [q * r, y + t * h]);

// [share of the radius, share of the height]
const STEMS = {
  baluster: [[1.3, 0], [1.3, .06], [.95, .1], [.7, .15], [.95, .27], [1.15, .4], [1, .5], [.7, .63], [.55, .78], [.8, .84], [.8, .88], [.6, .92], [1.05, 1]],
  column: [[1.3, 0], [1.3, .07], [1.1, .1], [1, .14], [.86, .88], [1.05, .91], [1.25, .95], [1.25, 1]],
  drum: [[1.12, 0], [1.12, .08], [1, .12], [1, .88], [1.15, .94], [1.15, 1]],
  none: [[1, 0], [1, 1]],
};
const BOWLS = {   // (how deep against its reach, its lobes)
  dish: { deep: .24, lobes: null }, cup: { deep: .5, lobes: null },
  shell: { deep: .26, lobes: { n: 24, by: (t) => .07 * t } }, gadroon: { deep: .36, lobes: { n: 32, by: (t) => .05 * (1 - Math.abs(2 * t - 1)) } }, beaker: { deep: .8, lobes: { n: 12, by: (t) => .14 * t * t } },
};
const bowlProfile = (r, b, y, d) => [[0, y], [b * 1.1, y], [r * .5, y + d * .16], [r * .8, y + d * .46], [r * .95, y + d * .78], [r, y + d * .86], [r, y + d], [r * .93, y + d], [r * .88, y + d * .8], [r * .5, y + d * .6], [0, y + d * .55]];
// [further in, height] of a basin's wall, its height `h` and thickness `w`
const SECTIONS = {
  plain: (h, w) => [[0, 0], [0, h], [w, h], [w, 0]],
  moulded: (h, w) => [[-.1, 0], [-.1, h * .14], [-.04, h * .22], [.03, h * .3], [.03, h * .72], [-.02, h * .84], [-.06, h], [w, h], [w, 0]],
  round: (h, w) => [[.04, 0], [-.05, h * .2], [-.1, h * .45], [-.07, h * .72], [0, h * .88], [0, h], [w, h], [w, 0]],
  battered: (h, w) => [[-.14, 0], [0, h], [w, h], [w, 0]],
};

export function growFountain(doc) {
  const F = doc.fountain, parts = {}, build = [], play = SHOWS[F.play] ?? 0;
  const add = (name, part) => { let k = name, i = 2; while (parts[k]) k = `${name} ${i++}`; parts[k] = part; build.push(k); return k; };
  const at = (pts) => pts.map((q) => [r3(q[0]), r3(q[1]), r3(q[2]), r3(q[3] ?? 0)]);
  const solid = (name, mesh, places = [[0, 0, 0, 0]]) => add(name, { ...mesh, at: at(places) });
  const flow = (name, places, { ring, ...data }) => add(name, { type: "marker", role: "flow", at: at(places), data: play && ring !== undefined ? { ...data, play: [play, ring, 0] } : data });
  const lit = (r) => ({ ring: r });
  const use = (name, beast, size, places) => add(name, { type: "component", use: BEASTS[beast].use, params: { S: r3(size * BEASTS[beast].unit), ...BEASTS[beast].params }, at: at(places) });

  // ---- the ground, the steps, the basin
  const B = F.basin, pave = F.paving === undefined ? { shape: "square", size: 8 } : F.paving, G = pave ? .1 : 0;
  const steps = { count: 0, rise: .16, tread: .34, ...F.steps }, R = B?.size ?? 0, W = B?.wall ?? .3, H = B?.height ?? .6;
  if (pave) { const s = pave.size ?? 8; add("paving", pave.shape === "square" || !pave.shape ? { type: "box", width: s, length: s, height: .1, at: [[0, 0, 0, 0]], walked: true } : { type: "prism", plan: { points: outline(pave.shape, s / 2) }, height: .1, railing: false, at: [[0, 0, 0, 0]], walked: true }); }
  const plan = B ? outline(B.shape ?? "round", R) : null, back = B?.shape === "half" ? R * .5 : 0;   // (a half basin is set back, its flat side to the wall)
  const placed = (pts) => pts.map(([x, z]) => [x, r3(z - back)]);
  let y = G;
  for (let i = 0; i < steps.count; i++) {
    const out = (steps.count - i) * steps.tread + .1;
    add(`step ${i + 1}`, { type: "prism", plan: { points: placed(inset(round(plan ?? outline("round", 1)), -out)) }, height: steps.rise, railing: false, at: [[0, r3(y), 0, 0]], walked: true }); y += steps.rise;
  }
  const foot = y, pools = [];   // (the waters so far, the lowest first: { r, y })
  let water = foot;
  if (B) {
    const P = placed(plan), cope = min(.1, H * .2), section = (SECTIONS[B.section] ?? SECTIONS.moulded)(H - cope, W);
    water = r3(foot + .06 + (H - .06) * (B.water ?? .8));
    solid("basin", ringed(P, section.map(([d, t]) => [d, foot + t])));
    solid("basin coping", ringed(P, [[-.09, foot + H - cope], [-.11, foot + H - cope * .5], [-.08, foot + H], [W + .02, foot + H], [W + .04, foot + H - cope * .5], [W, foot + H - cope]]));
    add("basin floor", { type: "prism", plan: { points: inset(P, W * .5) }, height: .06, railing: false, at: [[0, r3(foot), 0, 0]] });
    flow("water", [[0, water, 0]], { kind: "basin", r: R - W, h: R - W, pts: inset(P, W - .02).flat(), ...lit(0) });
    pools.push({ r: R - W, y: water });
  }
  const under = (r, high) => pools.filter((p) => p.r > r + .02 && p.y < high).at(-1)?.y ?? (B ? water : foot + .01);   // (where water thrown from r out comes down)
  const spoutAt = (size, kind) => BEASTS[kind].spout.map((v) => v * size);

  // ---- what stands in the middle, from the basin's floor up
  let top = B ? foot + .06 : foot;
  const C = F.centre ?? {}, sides = C.sides ?? 24, turn = sides <= 8 ? .5 : 0;
  const stands = {
    pedestal() { const h = C.h ?? .8, r = C.r ?? .5; solid("pedestal", turned(scaled([[1.2, 0], [1.2, .1], [1.05, .16], [.9, .2], [.9, .8], [1, .86], [1.12, .9], [1.12, 1]], r, top, h), { n: sides, turn })); top += h; },
    column() {
      const h = C.h ?? 3, r = C.r ?? .2, base = r * 2.6, drum = water - top + .5;
      solid("pedestal", turned(scaled([[1, 0], [1, .8], [1.12, .86], [1.12, 1]], base, top, drum), { n: 8, turn: .5 })); top += drum;
      solid("shaft", turned(scaled(STEMS.column, r, top, h * .86), { n: 24, lobes: C.fluted === false ? null : { n: 24, by: (t) => (t > .14 && t < .88 ? .08 : 0) } }));
      solid("capital", turned(scaled([[1, 0], [1.1, .12], [1.3, .5], [1.9, .8], [1.9, 1]], r, top + h * .86, h * .14), { n: 16, lobes: { n: 8, by: (t) => (t < .7 ? .12 : 0) } }));
      const n = C.pipes ?? 4, yp = top - drum * .25;
      if (n) { const reach = (R - W) * .5;   // (the iron pipes in the block under the shaft)
        add("pipes", { type: "bars", w: .05, h: .05, caps: true, paths: ring(n, 1, .5).map(([sx, sz]) => [[r3(sx * base * .9), r3(yp), r3(sz * base * .9)], [r3(sx * (base + .22)), r3(yp + .03), r3(sz * (base + .22))]]) });
        flow("pipe water", ring(n, base + .24, .5).map(([x, z, a]) => [x, yp + .02, z, a]), { kind: "spray", h: .02, out: r3(reach * .5), drop: r3(yp + .02 - water), r: .022, n: 3, spread: .03, ...lit(1) }); }
      top += h;
    },
    rock() {   // (a crag: rings of a rough stone, the water down it in falls)
      const h = C.h ?? 1.6, r = C.r ?? 1.2, seed = C.seed ?? 1, rough = (j, i) => 1 + .2 * sin(i * 2.4 + j * 1.9 + seed) + .13 * sin(i * 5.1 - j * 3.3 + seed * 2.7);
      solid("rock", turned([[r * 1.15, top], [r * 1.05, top + h * .16], [r * .8, top + h * .24], [r * .86, top + h * .42], [r * .6, top + h * .52], [r * .6, top + h * .72], [r * .38, top + h * .82], [r * .36, top + h], [0, top + h]], { n: 22, rough }));
      const n = C.falls ?? 5; for (const [k, t, q] of [[0, .45, 1], [1, .74, .72]])
        flow(`rock falls ${k + 1}`, ring(n, r * q, k * .5).map(([x, z, a]) => [x, top + h * t, z, a]), { kind: "fall", w: r3(r * .32), h: r3(k ? h * .3 : max(.1, top + h * t - water)), out: .5, ...lit(1 + k) });
      top += h;
    },
    meta() {   // (a racecourse's turning-post as gardens had it: three round masses of tufa under moss, one on another, the water dripping from each)
      const h = C.h ?? 3.6, r = C.r ?? 1.4, seed = C.seed ?? 1, rough = (j, i) => 1 + .05 * sin(i * 2.4 + j * 1.9 + seed) + .05 * sin(i * 5.1 - j * 3.3 + seed * 2.7);
      solid("rock", turned([[.86, 0], [1, .12], [.98, .25], [.8, .36], [.58, .4], [.69, .49], [.66, .6], [.51, .69], [.35, .725], [.42, .8], [.39, .9], [.26, .975], [.07, 1]].map(([q, t]) => [q * r, top + t * h]), { n: 24, rough }));
      for (const [k, t, q, n, d] of [[0, .25, 1.02, 9], [1, .58, .71, 7, .2], [2, .88, .43, 5, .2]]) flow(`meta drip ${k + 1}`, ring(n, r * q, k * .5).map(([x, z, a]) => [x, top + h * t, z, a]), { kind: "fall", w: r3(r * .13), h: r3(k ? h * d : max(.1, top + h * t - water)), out: .25, ...lit(1 + k) });
      top += h;
    },
    spire() {   // (a market's Gothic one: an octagon of niches and figures, a smaller one over it, pinnacles round both, the spirelet)
      const h = C.h ?? 7, r = C.r ?? .9, tier = (q, t, name) => {
        solid(`${name} core`, turned(scaled([[1.15, 0], [1.15, .08], [.8, .12], [.8, .86], [1.1, .9], [1.15, 1]], r * q, top, h * t), { n: 8, turn: .5 }));
        add(`${name} shafts`, { type: "pinnacle", w: r3(r * q * .3), h: r3(h * t * .95), s: r3(h * t * .42), sides: 4, crockets: 3, at: at(ring(8, r * q * 1.02, .5).map(([x, z, a]) => [x, top + h * t * .1, z, a])) });
        if (C.statues !== false) add(`${name} figures`, { type: "marker", role: "statue", at: at(ring(8, r * q * .98).map(([x, z]) => [x, top + h * t * .12, z])), data: { kind: ["man", "man", "woman", "man", "man", "woman", "man", "man"], style: "gothic", stone: F.stones ?? "painted", scale: r3(h * t * .55 / 1.78), seed: ring(8, 1).map((_, i) => (C.seed ?? 3) * 10 + i + (q < .9 ? 20 : 0)), face: ring(8, 1).map(([, , a]) => r3(a - PI / 2)) } });
        top += h * t; };
      const drum = water + .35 - top; solid("pedestal", turned(scaled([[1.2, 0], [1.2, .7], [1.3, .8], [1.3, 1]], r, top, drum), { n: 8, turn: .5 })); top += drum;
      tier(1, .36, "lower"); tier(.62, .27, "upper");
      add("spirelet", { type: "pinnacle", w: r3(r * .62), h: r3(h * .08), s: r3(h * .29), sides: 8, crockets: 6, at: at([[0, top, 0]]) });
      flow("spire water", ring(8, r * 1.32).map(([x, z, a]) => [x, water + .22, z, a]), { kind: "spray", h: .06, out: r3((R - W - r * 1.3) * .55), drop: .22, r: .016, n: 2, spread: .03, ...lit(1) });
      top += h * .37;
    },
    cube() {   // (a block the water runs over on every side)
      const h = C.h ?? 1.6, r = C.r ?? .8; add("block", { type: "box", width: r * 2, length: r * 2, height: r3(h), at: at([[0, top, 0]]) }); top += h;
      flow("block falls", [0, 1, 2, 3].map((i) => [sin(i * PI / 2) * (r + .01), top + .02, cos(i * PI / 2) * (r + .01), i * PI / 2]), { kind: "fall", w: r * 2, h: r3(top + .02 - water), out: .12, ...lit(1) });
      flow("block water", [[0, top + .02, 0]], { kind: "sheet", r: r, h: r, ...lit(1) }); pools.push({ r, y: top + .02 });
    },
    lotus() {   // (an Indian or Persian garden's: petals round a low jet)
      const r = C.r ?? .9, h = C.h ?? .5, lift = max(0, water - top - h * .35);
      solid("lotus", turned([[r * .5, top], [r * .5, top + lift], [r * .8, top + lift + h * .3], [r, top + lift + h * .85], [r * .96, top + lift + h], [r * .84, top + lift + h * .8], [r * .45, top + lift + h * .5], [0, top + lift + h * .45]], { n: 64, lobes: { n: 16, by: (t) => .24 * t * t } })); top += lift + h * .5;
      solid("lotus heart", turned([[r * .3, top - .02], [r * .34, top + h * .3], [r * .2, top + h * .45], [0, top + h * .45]], { n: 32, lobes: { n: 8, by: .1 } })); top += h * .45;
    },
    dandelion() {   // (a ball of fine pipes, each ending in a spray: El Alamein's in Sydney, 1961)
      const r = C.r ?? 1.1, h = (C.h ?? 1.6) + r, n = C.n ?? 84, dirs = Array.from({ length: n }, (_, i) => { const v = 1 - 2 * (i + .5) / n, a = i * 2.39996, q = Math.sqrt(1 - v * v); return [cos(a) * q, v, sin(a) * q]; }).filter(([, v]) => v > -.8);
      add("stem", { type: "column", radius: .09, height: r3(h), sides: 12, at: at([[0, top, 0]]) }); const yc = top + h;
      solid("hub", turned([[0, yc - .14], [.1, yc - .1], [.14, yc], [.1, yc + .1], [0, yc + .14]], { n: 12 }));
      add("pipes", { type: "bars", w: .018, h: .018, caps: true, paths: dirs.map(([a, b, c]) => [[0, r3(yc), 0], [r3(a * r), r3(yc + b * r), r3(c * r)]]) });
      for (const [i, [a, b, c]] of dirs.entries()) { const q = hypot(a, c), up = max(.02, b * .22); flow(`spray ${i + 1}`, [[a * r, yc + b * r, c * r, Math.atan2(a, c)]], { kind: "spray", h: r3(up), out: r3(q * .75), drop: r3(yc + b * r - water), r: .012, n: 3, spread: .3, ...lit(1) }); }
      top = yc + r;
    },
    bamboo() {   // (a tea garden's: a cut pipe over a hollowed stone)
      const h = C.h ?? .9, r = R + .05; add("bamboo post", { type: "column", radius: .05, height: r3(h + .18), sides: 10, at: at([[r, foot, 0]]) });
      add("bamboo spout", { type: "bars", w: .06, h: .06, caps: true, paths: [[[r3(r + .25), r3(foot + h + .09), 0], [r, r3(foot + h + .05), 0], [r3(R * .25), r3(foot + h), 0]]] });
      flow("bamboo water", [[R * .25 - .02, foot + h, 0, -PI / 2]], { kind: "spray", h: .005, out: .1, drop: r3(foot + h - water), r: .014, n: 2, spread: .012, ...lit(1) }); top = foot;
    },
  };
  stands[C.kind]?.();

  // ---- the bowls, one over another
  for (const [i, t] of (F.tiers ?? []).entries()) {
    const b = t.b ?? t.r * .2, h = t.h ?? 1, K = BOWLS[t.bowl] ?? BOWLS.dish, d = (t.deep ?? K.deep) * t.r;
    solid(`stem ${i + 1}`, turned(scaled(STEMS[t.stem] ?? STEMS.baluster, b, top, h), { n: t.stem === "drum" ? 8 : 20, turn: t.stem === "drum" ? .5 : 0 })); top += h;
    solid(`bowl ${i + 1}`, turned(bowlProfile(t.r, b, top, d), { n: K.lobes ? 72 : 40, lobes: K.lobes })); top += d;
    const wet = r3(top - .03), lip = t.r * (K.lobes ? .9 : .92);
    flow(`bowl water ${i + 1}`, [[0, wet, 0]], { kind: "pool", r: r3(lip - .02), seg: 40, ...lit(i + 1) });
    const drop = (r) => r3(wet - under(r, wet - .05));
    if ((t.water ?? "rim") === "rim") flow(`bowl rim ${i + 1}`, [[0, top + .01, 0]], { kind: "rim", r: r3(t.r + .01), h: r3(drop(t.r) + .03), out: .3, ...lit(i + 1) });
    else if (t.water === "spouts") { const n = t.n ?? 8; flow(`bowl spouts ${i + 1}`, ring(n, t.r, .5).map(([x, z, a]) => [x, wet, z, a]), { kind: "spray", h: .01, out: .16, drop: drop(t.r), r: .018, n: 3, spread: .03, ...lit(i + 1) }); }
    pools.push({ r: lip, y: wet }); top -= d * .42;   // (what stands in a bowl stands on its floor)
  }

  // ---- what ends it at the top
  const K = F.crown ?? {}, ch = K.h ?? .6, wetTop = pools.at(-1)?.y ?? top;
  const crowns = {
    jet() { const q = .05; solid("nozzle", turned([[q * 1.6, top], [q * 1.2, top + .1], [q, max(top + .12, wetTop + .05)]], { n: 12 })); flow("crown jet", [[0, max(top + .12, wetTop + .05), 0]], { kind: "spray", h: ch, out: 0, drop: .05, r: K.wide ?? .035, n: 6, spread: r3(min(.12 + ch * .12, (pools.at(-1)?.r ?? 1) * .6)), ...lit(0) }); },
    ball() { solid("ball", turned([[.35, 0], [.35, .06], [.2, .1], [.2, .14], ...Array.from({ length: 11 }, (_, i) => { const a = (i + 1) / 12 * PI; return [sin(a) * .5, .57 - cos(a) * .43]; }), [0, 1]].map(([r, t]) => [r * ch, top + t * ch]), { n: 28 })); },
    pinecone() { solid("pinecone", turned([[.3, 0], [.3, .08], [.16, .12], [.16, .18], [.34, .26], [.42, .4], [.38, .58], [.27, .78], [.12, .93], [0, 1]].map(([r, t]) => [r * ch, top + t * ch]), { n: 48, lobes: { n: 16, by: (t) => (t > .2 ? .13 : 0) } })); flow("crown trickle", [[0, top + ch * .97, 0]], { kind: "spray", h: .08, out: 0, drop: r3(max(.05, top + ch * .97 - wetTop)), r: .016, n: 6, spread: r3(ch * .5), ...lit(0) }); },
    urn() { solid("urn", turned([[.24, 0], [.24, .06], [.1, .12], [.1, .2], [.3, .36], [.36, .56], [.3, .7], [.22, .78], [.34, .92], [.36, 1], [.28, 1], [.2, .88], [0, .88]].map(([r, t]) => [r * ch, top + t * ch]), { n: 24, lobes: { n: 12, by: (t) => (t > .28 && t < .62 ? .08 : 0) } })); },
    obelisk() { const b = K.b ?? ch * .09; solid("obelisk base", turned(scaled([[1.9, 0], [1.9, .7], [2.1, .78], [2.1, 1]], b, top, ch * .16), { n: 4, turn: .5 })); solid("obelisk", turned(scaled([[1.42, 0], [1.42, .02], [.95, .93], [0, 1]], b, top + ch * .16, ch * .84), { n: 4, turn: .5 })); },
    statue() { const q = K.statue ?? {}, on = K.on ?? .25; if (on) solid("plinth", turned(scaled([[1, 0], [1, .6], [1.1, .75], [1.1, 1]], .3 * (q.scale ?? 1), top, on), { n: 8, turn: .5 })); add("crown figure", { type: "marker", role: "statue", at: at([[0, top + on, 0]]), data: { kind: "man", pose: "contrapposto", stone: F.stones ?? "limestone", style: "greek", scale: 1, seed: 7, face: -PI / 2, ...q } }); },
  };
  if (isBeast(K.kind)) { use("crown beast", K.kind, ch, [[0, top, 0, 0]]); const [, sy, sz] = spoutAt(ch, K.kind); flow("crown spout", [[0, top + sy, sz, 0]], { kind: "spray", h: r3(ch * .5), out: r3(min(R * .5, ch * .7)), drop: r3(top + sy - under(sz + ch * .7, top)), r: .025, n: 4, spread: .05, ...lit(0) }); } else crowns[K.kind]?.();

  // ---- the beasts, each with the water from its mouth
  for (const q of F.beasts ?? []) {
    if (!isBeast(q.kind)) continue;
    const n = q.count ?? 4, s = q.size ?? .6, out = (q.face ?? (q.at === "under" || q.at === "outside" ? "out" : "in")) === "out", tier = F.tiers?.[0];
    const r = q.r ?? { rim: R - W * .5, water: (R - W) * .72, corners: R * .86, under: (tier?.r ?? 1) * .62, outside: R + s * .5 + .2 }[q.at ?? "rim"] ?? R;
    const base = { rim: foot + H, corners: foot + H, water: water - .06 * s, under: F.basin ? foot + .06 : foot, outside: G }[q.at ?? "rim"] ?? foot;
    const places = ring(n, r, q.turn ?? 0).map(([x, z, a]) => [x, base, z - back, out ? a : a + PI]);
    if (q.at === "water") add(`rocks ${q.kind}`, { type: "column", radius: r3(s * .42), height: r3(max(.05, base - foot) + .14 * s), sides: 9, taper: .85, at: at(places.map(([x, , z]) => [x, foot, z])) });
    use(`beasts ${q.kind}`, q.kind, s, places);
    if (q.water === false) continue;
    const [, sy, sz] = spoutAt(s, q.kind), reach = q.out ?? (out ? .45 * s + .25 : max(.3, (r - sz) * .62)), lands = q.at === "outside" || (out && q.at === "rim") ? foot + .02 : water;
    flow(`${q.kind} water`, places.map(([x, , z, a]) => [x + sin(a) * sz, base + sy, z + cos(a) * sz, a]), { kind: "spray", h: r3(q.h ?? (out ? .04 : .35 * reach)), out: r3(reach), drop: r3(base + sy - lands), r: q.wide ?? .022, n: 4, spread: .05, ...lit(2) });
  }
  for (const [i, q] of (F.statues ?? []).entries()) {
    const n = q.count ?? 1, on = q.on ?? 0, P = n === 1 && !q.r ? [[0, 0, 0]] : ring(n, q.r ?? R * .6, q.turn ?? 0), y0 = q.y ?? (B ? foot + .06 : foot);
    if (on) solid(`pedestals ${i + 1}`, turned(scaled([[1.1, 0], [1.1, .12], [.95, .16], [.95, .84], [1.12, .9], [1.12, 1]], .42 * (q.statue?.scale ?? 1), 0, on), { n: 4, turn: .5 }), P.map(([x, z, a]) => [x, y0, z, a]));
    add(`figures ${i + 1}`, { type: "marker", role: "statue", at: at(P.map(([x, z]) => [x, y0 + on, z])), data: { kind: "man", style: "greek", stone: F.stones ?? "limestone", ...q.statue, seed: P.map((_, k) => (q.statue?.seed ?? 11) + k), face: P.map(([, , a]) => r3((q.face === "in" ? a + PI : a) - PI / 2)) } });
  }

  // ---- the jets of the basin itself, or out of the paving where there is none
  for (const [i, q] of (F.jets ?? []).entries()) {
    const h = q.h ?? 1, wide = q.wide ?? .03, y0 = water + (B ? .04 : .02), name = `jets ${i + 1}`, n = q.count ?? 12;
    if (q.kind === "middle") flow(name, [[0, max(y0, pools.at(-1)?.y ?? 0), 0]], { kind: "spray", h, out: 0, drop: 0, r: wide, n: 7, spread: r3(.1 + h * .09), ...lit(0) });
    else if (q.kind === "grid" || q.kind === "row") {
      const nx = q.kind === "row" ? n : q.nx ?? 4, nz = q.kind === "row" ? 1 : q.nz ?? nx, gap = q.gap ?? .9, P = Array.from({ length: nx * nz }, (_, k) => [(k % nx - (nx - 1) / 2) * gap, y0, (Math.floor(k / nx) - (nz - 1) / 2) * gap + (q.z ?? 0)]);
      if (!B) add("nozzles", { type: "column", radius: .09, height: .015, sides: 12, at: at(P.map(([x, , z]) => [x, foot, z])) });
      P.forEach((p, k) => flow(name, [p], { kind: "spray", h: r3(h * (q.wave ? .55 + .45 * abs(sin(k * 1.7)) : 1)), out: 0, drop: 0, r: wide, n: 4, spread: .1, ...lit(1 + k % 3) }));
    } else flow(name, ring(n, q.r ?? (R - W) * .75, .5).map(([x, z, a]) => [x, y0, z - back, a + ((q.out ?? .6) < 0 ? 0 : PI)]), { kind: "spray", h, out: Math.abs(q.out ?? .6), drop: 0, r: wide, n: 3, spread: .06, ...lit(1 + i) });
  }

  // ---- a wall behind it, masks in the wall
  if (F.wall) {
    const { w = R * 2 + .8, h = 2.6, t = .45, head = "arch", masks = 1, mask = .45 } = F.wall, z = -back, foot0 = B ? G : foot, arc = { arch: Array.from({ length: 15 }, (_, i) => { const a = PI * i / 14; return [cos(a) * w * .32, h + sin(a) * w * .22]; }), gable: [[w / 2 + .1, h], [0, h + w * .2], [-w / 2 - .1, h]], flat: [] }[head] ?? [];
    solid("wall", cut([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], -t, 0), [[0, foot0, z, 0]]);
    add("wall cornice", { type: "box", width: r3(w + .24), length: r3(t + .2), height: .14, kind: "moulding", at: at([[0, foot0 + h, z - t / 2]]) });
    if (arc.length) solid("wall head", cut(arc.map(([x, v]) => [x, v + .14]), -t, 0), [[0, foot0, z, 0]]);
    add("wall piers", { type: "box", width: .34, length: r3(t + .14), height: r3(h), at: at([1, -1].map((s) => [s * (w / 2 - .17), foot0, z - t / 2 + .05])) });
    if (masks) { const P = Array.from({ length: masks }, (_, i) => [(i - (masks - 1) / 2) * (w / (masks + .3)), foot0 + min(h * .66, 1.9), z]); use("masks", "mask", mask, P); const [, sy, sz] = spoutAt(mask, "mask");
      flow("mask water", P.map(([x, v]) => [x, v + sy, z + sz, 0]), { kind: "spray", h: .03, out: r3(min(.5, (R - W) * .35)), drop: r3(P[0][1] + sy - water), r: .03, n: 4, spread: .035, ...lit(1) }); }
  }
  // ---- posts round it and a roof over them, taps in the basin's wall
  if (F.canopy) {
    const { posts = 8, r = R + .9, h = 3, roof = "dome", taps = posts } = F.canopy, P = ring(posts, r, .5), y0 = G;
    solid("posts", turned(scaled(STEMS.column, .13, 0, h), { n: 16 }), P.map(([x, z, a]) => [x, y0, z, a]));
    const beam = outline(posts === 8 ? "octagon" : posts === 6 ? "hexagon" : posts === 4 ? "square" : "round", r * (posts === 4 ? .71 : 1) + .2);
    solid("beam", ringed(beam, [[0, y0 + h], [0, y0 + h + .35], [.4, y0 + h + .35], [.4, y0 + h]]));
    const e = r + .75, v = y0 + h + .35, n = posts === 8 || posts === 6 || posts === 4 ? posts : 32;
    solid("eaves", turned([[e, v], [e, v + .1], [r * .9, v + .3], [0, v + .3]], { n, turn: .5 }));
    solid("canopy roof", turned((roof === "dome" ? Array.from({ length: 9 }, (_, i) => { const a = i / 9 * PI / 2; return [cos(a) * r * .86, v + .3 + sin(a) * r * .7]; }) : [[r * .95, v + .2], [r * .5, v + .3 + r * .32], [r * .2, v + .3 + r * .62]]).concat([[0, v + .3 + r * (roof === "dome" ? .7 : .78)]]), { n: roof === "dome" ? 32 : n, turn: .5 }));
    solid("finial", turned([[.06, 0], [.1, .12], [.05, .2], [.08, .3], [.02, .42], [0, .62]], { n: 12 }), [[0, v + .28 + r * (roof === "dome" ? .7 : .78), 0, 0]]);
    if (taps && B) { const T = ring(taps, (R + .04) * (B.shape === "octagon" ? cos(PI / 8) : 1)), yt = foot + H * .62; add("taps", { type: "bars", w: .03, h: .03, caps: true, paths: T.map(([x, z]) => [[r3(x * (1 - W / R)), r3(yt), z * (1 - W / R)], [r3(x * (1 + .16 / R)), r3(yt - .01), r3(z * (1 + .16 / R))]]) });
      flow("tap water", T.map(([x, z, a]) => [x * (1 + .17 / R), yt - .02, z * (1 + .17 / R), a]), { kind: "spray", h: .003, out: .05, drop: r3(yt - .02 - foot), r: .01, n: 2, spread: .012, ...lit(1) });
      add("tap stools", { type: "box", width: .34, length: .3, height: .34, at: at(ring(taps, R + .62).map(([x, z, a]) => [x, G, z, a])) }); }
  }

  // ---- who comes to it
  if (F.people !== false && pave) {
    const s = (pave.size ?? 8) / 2, edge = min(s - .35, (B ? R : 1) + steps.count * steps.tread + .55);
    add("fetching", { type: "marker", role: "spot", at: at([[edge * .94, G, edge * -.35, PI], [edge * -.3, G, edge * .95, PI / 2]]), data: { pose: "stand" } });
    add("neighbour", { type: "marker", role: "spot", at: at([[-(s - .9), G, -(s - 1.2), -PI / 4]]), data: { pose: "stand" } });
    if (F.bard) add("bard", { type: "marker", role: "spot", at: at([[-(s - .2), G, -s * .3, 0]]), data: { pose: "stand", work: 1, gesture: "strum", tool: F.bard, bard: true } });
  }
  const size = (pave?.size ?? (R + steps.count * steps.tread) * 2) + 1;
  doc.site ??= { origin: true }; doc.params = { detail: 4, footW: size, footD: size, square: (size - 1) / 2, ...doc.params };
  return Object.assign(doc, { parts, build });
}
export { fountainFinish };
