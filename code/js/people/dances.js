// DANCES (2026-12-02): real figures, danced by a group to a beat -- where each dancer is, which way they face and what
// their arms do, at any moment of the dance. Pure choreography: no meshes, no figures (index.html moves the people).
//
//   const d = createDance(name, n)          // name: a key of CHOREO (danceFor(period, seed) picks the period's own)
//   const s = d.at(t, i)                    // t: seconds since the dance began; i: the dancer (0..n-1) ->
//     { x, z, face, g, w, mark }            //   x, z: metres from the floor's middle; face: rotY (atan2(-dz, dx): x forward);
//                                           //   g: the gesture (people.js GESTURES), w: how strongly (0..1, faded over a
//                                           //   change of gesture), mark: stepping on the spot, m/s of stride, besides moving
//   d.bpm, d.kind ("ring", "set", "waltz", "swing", "line"), d.pairs (danced in couples: dancer 2k leads, 2k+1 follows)
//
// THE DANCES, one or two for each period's people -- each its tradition's own figures, simplified to what a figure can do:
// RINGS hand in hand round the floor's middle --
//   branle (medieval): the branle simple -- a double to the left (four steps), a single back to the right (two): drifting
//     left; then all in to the middle, hands raised, and out again
//   syrtos (Greek, Byzantine, Roman: tripudium): an open chain facing along the line, three steps on and a rock back
//   halay (Ottoman, Islamic: dabke): shoulder to shoulder, side steps to the right, a dip and a stamp
//   kalamatianos (Greek, Byzantine, 2026-12-03): the twelve-step chain in the W hold, hands joined at the shoulders --
//     on along the line, a lilting leap, a rock back
//   tripudium (Roman, 2026-12-03: the Salii's three-beat dance): three stamps and a step on, in and out with arms up
//   sema (Ottoman, Islamic, 2026-12-03: the Mevlevi ceremony): arms crossed on the chest, then each semazen whirls on
//     the spot, right palm up and left palm down, the whole ring slowly revolving -- and a bow at the end
//   guozhuang (Chinese, 2026-12-03: the Tibetan ring dance of the plateau): slow, gliding steps round the ring
//     swinging the arms, a pause; then the quick half -- running steps, a turn with the arms up, a stamp
//   awa (Japanese, 2026-12-03: the Awa odori of Tokushima): on along the ring with both hands up, a quick shuffle
//   khorovod (Russian): the slow round, walking smooth, hand in hand; in and out
//   garba (Indian): two steps on, a turn on the spot, a clap
//   kadril (Russian, 2026-12-03): the village quadrille -- four couples on a square: bow, opposites cross over and back,
//     the women's star in the middle while the men stamp, partners turn, the drobushki stamping, a promenade on a side
//   raas (Indian, 2026-12-03): two facing rings strike hands with their partners, turn, and move on to the next
//   tanko (Japanese: Tankō Bushi, the bon odori): dig, dig, throw the coal over the shoulder, shade the eyes at the moon,
//     push the cart, push it -- and clap clap clap -- round and round
//   yangge (Chinese): on along the ring with the arms swaying, a turn with them raised
//   round (Egyptian, Maya): clapping on round the ring, swaying, in and out with the arms up
//   ibau (Egyptian, 2026-12-03: the group dance of the Old Kingdom tombs -- Mereruka's, Kagemni's): stepping on with
//     both arms raised over the head in an arc, a clap, a turn on the spot with the arms up; in and out, clapping
//   xtoles (Maya, 2026-12-03: the Yucatec ring dance of the old festivals): stamping on round the ring, swaying,
//     a turn with the arms raised, stamping in to the middle and out
// BASSE (medieval, 2026-12-03: the basse danse, as the Brussels manuscript and Arena's notation give it) -- couples
//   side by side, inside hands joined, processing slowly round the floor in a measure of steps: R the reverence (turned
//   to the partner, a bow), b the branle (facing the partner, swaying on the spot), s a simple (one step on), d a double
//   (three steps on and close), r a reprise (a step back). Each couple dances the same measure: R b ss d r d ss b
// SET (industrial: the longways country dance -- a Virginia reel's): couples in two lines facing their partners -- honour
//   your partner, lines forward and back, right-hand turn, left-hand turn, do-si-do (back to back, arms folded), swing,
//   and the top couple casts off down the outside to the bottom: each round every couple has moved up one place
// WALTZ (industrial): couples in hold turning (a half turn a bar) as they travel round the floor, opening into a
//   promenade side by side every sixteen bars
// TANGO (modern, 2026-12-03: the Argentine tango's floor craft) -- couples in close embrace going round the floor
//   counterclockwise (the line of dance), a 16-beat phrase: the CAMINATA, the walk -- slow, slow, quick, quick, slow --
//   the leader forward, the follower backward; OCHOS, the follower pivoting side to side in a figure eight while the
//   leader stands; a GIRO, the couple turning once round its own centre. Low gliding steps, no rise and fall
// POLKA (industrial): the waltz's turning couples in two-four -- hop, step, close, step -- a half turn a bar, quicker
// SWING (modern: East Coast swing, the jitterbug's basic): couples in open hold facing each other, one hand joined -- a
//   triple step left, a triple step right, a rock step back and in again (six counts) -- and every third time round they
//   change places, the follower turning under the leader's raised arm
// LINE (modern: the Electric Slide): rows facing one wall -- grapevine right, grapevine left, three steps back and a
//   touch, rock back and forward, step on with a quarter turn left: the next wall. Each in their own place.
import { rng } from "../base/rng.js";

export const DANCE_FOR = {
  medieval: ["branle", "basse"], greek: ["syrtos", "kalamatianos"], byzantine: ["syrtos", "kalamatianos"], roman: ["tripudium", "syrtos"], ottoman: ["halay", "sema"], islamic: ["halay", "sema"],
  russian: ["khorovod", "kadril"], indian: ["garba", "raas"], japanese: ["tanko", "awa"], chinese: ["yangge", "guozhuang"], egyptian: ["ibau", "round"], maya: ["xtoles", "round"],
  industrial: ["set", "waltz", "polka"], modern: ["line", "swing", "tango"],
};
export const danceFor = (period, seed = 1) => { const L = DANCE_FOR[period] ?? ["branle"]; return L[Math.floor(rng(seed * 13 + 5)() * L.length)]; };

// a ring's figures: b beats; d metres along the ring (+ counter-clockwise seen from above... the way the angle grows);
// r0 -> r1 metres off the ring (- in); face "in" | "line" (the way it travels); spin: whole turns on the spot; smooth:
// gliding, not stepping (the pulse of steps on the beat otherwise); g the arms; mark: stepping on the spot
const F = (b, o = {}) => ({ b, d: 0, r0: 0, r1: 0, face: "in", spin: 0, g: "hold", mark: .45, ...o });
const inOut = (b, g = "raise", back = "hold", r = -.65) => [F(b, { r1: r, g }), F(b, { r0: r, g: back })];
const times = (k, figs) => Array.from({ length: k }, () => figs).flat();
const CHOREO = {
  branle:   { kind: "ring", bpm: 104, figs: [...times(3, [F(4, { d: 1.2 }), F(2, { d: -.5 })]), ...inOut(4)] },
  syrtos:   { kind: "ring", bpm: 112, figs: [...times(4, [F(3, { d: 1.0, face: "line" }), F(1, { d: -.2, face: "line" })]), ...inOut(2)] },
  halay:    { kind: "ring", bpm: 120, figs: times(4, [F(2, { d: -.6, g: "shoulders" }), F(1, { g: "stomp", mark: .2 }), F(1, { g: "shoulders" })]) },
  khorovod: { kind: "ring", bpm: 84, figs: [F(16, { d: 4.5, face: "line", smooth: true }), ...inOut(4)] },
  garba:    { kind: "ring", bpm: 120, figs: [...times(4, [F(2, { d: .8, face: "line", g: "dance" }), F(1, { d: .2, face: "line", spin: 1, g: "dance" }), F(1, { g: "clap", mark: .25 })]), ...inOut(4, "clap", "dance", -.5)] },
  tanko:    { kind: "ring", bpm: 100, figs: [F(2, { d: .3, face: "line", g: "dig" }), F(2, { d: .2, face: "line", g: "pitch" }), F(2, { face: "line", g: "shade", mark: .2 }),
                                             F(2, { d: .4, face: "line", g: "push" }), F(4, { g: "clap", mark: .2 })] },
  yangge:   { kind: "ring", bpm: 110, figs: [...times(2, [F(4, { d: 1.1, face: "line", g: "dance" }), F(2, { spin: 1, g: "raise" }), F(2, { g: "dance" })]), ...inOut(4, "raise", "dance")] },
  round:    { kind: "ring", bpm: 100, figs: [F(4, { d: 1, face: "line", g: "clap" }), F(4, { d: 1, face: "line", g: "dance" }), ...inOut(4, "raise", "dance")] },
  kalamatianos: { kind: "ring", bpm: 126, figs: times(4, [F(4, { d: 1.3, face: "line", g: "kal" }), F(2, { d: .5, face: "line", g: "kal", mark: .7 }), F(2, { d: -.3, g: "kal" })]) },
  tripudium: { kind: "ring", bpm: 108, figs: [...times(4, [F(3, { d: .3, face: "line", g: "stomp", mark: .25 }), F(1, { d: .6, face: "line" })]), ...inOut(2, "raise", "stomp")] },
  sema:     { kind: "ring", bpm: 72, figs: [F(4, { g: "fold", mark: 0 }), F(32, { d: 3, spin: 24, g: "sema", smooth: true, mark: 0 }), F(4, { g: "bow", mark: 0 })] },
  awa:      { kind: "ring", bpm: 132, figs: [F(8, { d: 2.2, face: "line", g: "raise", mark: .65 }), F(4, { d: 1, face: "line", g: "dance", mark: .65 })] },
  guozhuang: { kind: "ring", bpm: 104, figs: [...times(2, [F(4, { d: .8, face: "line", g: "dance", smooth: true }), F(2, { d: .2, g: "hold", mark: .2 })]), ...times(2, [F(2, { d: 1, face: "line", g: "dance", mark: .7 }), F(1, { spin: 1, g: "raise", mark: .5 }), F(1, { g: "stomp", mark: .3 })])] },
  basse:    { kind: "basse", bpm: 66, steps: "Rbssdrdssb" },
  raas:     { kind: "raas", bpm: 112 },
  kadril:   { kind: "square", bpm: 120 },
  ibau:     { kind: "ring", bpm: 96, figs: [...times(2, [F(4, { d: 1.2, face: "line", g: "raise" }), F(2, { g: "clap", mark: .2 }), F(2, { spin: 1, g: "raise", mark: .3 })]), ...inOut(4, "raise", "clap")] },
  xtoles:   { kind: "ring", bpm: 126, figs: [...times(2, [F(2, { d: .7, face: "line", g: "stomp", mark: .25 }), F(2, { d: .7, face: "line", g: "dance" })]), F(4, { spin: 1, g: "raise" }), ...inOut(4, "stomp", "dance")] },
  set:      { kind: "set", bpm: 116 },
  waltz:    { kind: "waltz", bpm: 168 },
  polka:    { kind: "waltz", bpm: 120, bar: 2, mark: .8 },
  tango:    { kind: "tango", bpm: 120 },
  swing:    { kind: "swing", bpm: 140 },
  line:     { kind: "line", bpm: 120 },
};
export const DANCES = Object.keys(CHOREO);
export const PAIRS = new Set(["set", "waltz", "swing", "basse", "raas", "kadril", "tango"]);   // (the kinds danced in couples)

const ease = (f) => f * f * (3 - 2 * f);
const clamp01 = (v) => Math.max(0, Math.min(1, v));
const lerp = (a, b, f) => a + (b - a) * f;
const faceTo = (dx, dz) => Math.atan2(-dz, dx);
const pulse = (beat, smooth) => (smooth ? beat : Math.floor(beat) + ease(beat - Math.floor(beat)));   // (steps on the beat)
const FADE = .35;   // (beats over which the arms let go of one figure's gesture and take up the next's)
const envelope = (fb, b, prevDiff, nextDiff) => Math.min(1, prevDiff ? fb / FADE : 1, nextDiff ? (b - fb) / FADE : 1);

// THE ONLOOKERS WHO CLAP ALONG (2026-12-04): a few stand round the floor a step out from the widest the dance goes,
// on the side away from the fire (+x: the floor's frame, as index.html lays it -- skip:false all round), facing the
// middle, clapping and swaying on the beat; now and then one rests, arms down, a few bars, and joins in again.
//   const c = createClappers(dance, n, seed); c.R (the dance's reach); c.at(t, i) -> { x, z, face, g, w, mark }
export function createClappers(dance, n = 4, seed = 1, { skip = true } = {}) {
  let R = 1.5;
  for (let k = 0; k < 480; k++) for (let i = 0; i < (dance.n ?? 2); i++) { const s = dance.at(k * .25, i); R = Math.max(R, Math.hypot(s.x, s.z)); }
  const r = rng(seed * 59 + 3), spb = 60 / dance.bpm;
  const C = Array.from({ length: n }, (_, i) => {
    const a = skip ? Math.PI + ((i + .5) / n - .5) * Math.PI * 1.2 : (i + r() * .4) / n * Math.PI * 2, d = R + 1.1 + r() * .5;
    return { x: Math.cos(a) * d, z: Math.sin(a) * d, face: faceTo(-Math.cos(a), -Math.sin(a)), rest: 8 + r() * 24, ph: r() * 40 };
  });
  const out = { x: 0, z: 0, face: 0, g: "clap", w: 1, mark: .3 };
  return { R, n, at(t, i) {
    const c = C[i], bars = (t + c.ph) / (spb * 4), cyc = bars % (c.rest + 4), resting = cyc > c.rest;   // (every so many bars, four bars' rest)
    const fade = resting ? Math.max(0, 1 - (cyc - c.rest) * 2) : Math.min(1, cyc * 2);
    out.x = c.x; out.z = c.z; out.face = c.face; out.g = fade > .05 ? "clap" : "hold"; out.w = fade > .05 ? fade : .2; out.mark = resting ? 0 : .35;
    return out;
  } };
}

export function createDance(name, n) {
  const C = CHOREO[name] ?? CHOREO.branle, spb = 60 / C.bpm, out = { x: 0, z: 0, face: 0, g: "hold", w: 1, mark: .45 };
  const set = (x, z, face, g, w, mark) => { out.x = x; out.z = z; out.face = face; out.g = g; out.w = Math.max(0, w); out.mark = mark; return out; };

  if (C.kind === "ring") {
    const figs = C.figs, total = figs.reduce((s, f) => s + f.b, 0), R = Math.max(1.5, n * .8 / (2 * Math.PI));
    const drift = figs.reduce((s, f) => s + f.d, 0);   // (how far one round of the figures carries the ring on)
    return { kind: C.kind, bpm: C.bpm, name, n, at(t, i) {
      const beat = t / spb, round = Math.floor(beat / total);
      let fb = beat - round * total, k = 0, d = round * drift;
      while (fb >= figs[k].b) { fb -= figs[k].b; d += figs[k].d; k++; }
      const f = figs[k], p = pulse(fb, f.smooth) / f.b, prev = figs[(k + figs.length - 1) % figs.length], next = figs[(k + 1) % figs.length];
      d += f.d * p;
      const r = R + lerp(f.r0, f.r1, ease(clamp01(fb / f.b))), th = d / R + i / n * Math.PI * 2;
      const x = Math.cos(th) * r, z = Math.sin(th) * r;
      const dir = f.d < 0 ? -1 : 1;
      let face = f.face === "line" ? faceTo(-Math.sin(th) * dir, Math.cos(th) * dir) : faceTo(-x, -z);
      face += f.spin * Math.PI * 2 * ease(clamp01(fb / f.b));
      return set(x, z, face, f.g, envelope(fb, f.b, prev.g !== f.g, next.g !== f.g), f.mark);
    } };
  }

  if (C.kind === "set") {
    // couples: dancer 2k and 2k+1; their PLACE (slot) moves up one each round -- the top couple casting off to the bottom
    const m = Math.max(1, n >> 1), gap = 1.45, half = 1.2;
    const FIG = [["honour", 4, "bow"], ["forward", 8, "hold"], ["turnR", 8, "turnR"], ["turnL", 8, "turnL"], ["dosido", 8, "fold"], ["swing", 8, "waltz"], ["progress", 8, "hold"]];
    const total = FIG.reduce((s, f) => s + f[1], 0);
    const home = (slot, side) => [(slot - (m - 1) / 2) * gap, side ? half : -half];
    return { kind: C.kind, bpm: C.bpm, name, n, at(t, i) {
      const beat = t / spb, round = Math.floor(beat / total), k = i >> 1, side = i & 1, sg = side ? 1 : -1;
      let fb = beat - round * total, q = 0;
      while (fb >= FIG[q][1]) { fb -= FIG[q][1]; q++; }
      const [fig, b, g] = FIG[q], p = clamp01(fb / b), slot = ((k - round) % m + m) % m;   // (couple k's place this round: up one each time)
      const [hx, hz] = home(slot, side), facePartner = faceTo(0, -sg);
      const w = envelope(fb, b, FIG[(q + FIG.length - 1) % FIG.length][2] !== g, FIG[(q + 1) % FIG.length][2] !== g);
      const around = (turns, rIn, keepFace) => {   // (partners going round their middle: in close, round, back out)
        const r = p < .2 ? lerp(half, rIn, ease(p / .2)) : p > .8 ? lerp(rIn, half, ease((p - .8) / .2)) : rIn;
        const a = sg * Math.PI / 2 + turns * Math.PI * 2 * ease(clamp01((p - .15) / .7)), px = hx + r * Math.cos(a), pz = r * Math.sin(a);
        return set(px, pz, keepFace ? facePartner : faceTo(hx - px, -pz), g, w, .5);
      };
      switch (fig) {
        case "honour": return set(hx, hz, facePartner, g, w, 0);
        case "forward": return set(hx, hz - sg * .75 * Math.sin(Math.PI * pulse(p * b, false) / b), facePartner, g, w, .5);
        case "turnR": return around(1, .4, false);
        case "turnL": return around(-1, .4, false);
        case "dosido": return around(1, .4, true);
        case "swing": return around(-2, .3, false);
        default: {   // progress: every couple up one place; the top one down the outside of its line to the bottom
          const to = ((k - round - 1) % m + m) % m, [tx] = home(to, side), e = pulse(p * b, false) / b;
          if (to < slot || m === 1) return set(lerp(hx, tx, e), hz, facePartner, g, w, .5);
          const x = lerp(hx, tx, ease(e)), z = hz + sg * 1.0 * Math.sin(Math.PI * e);
          return set(x, z, faceTo(tx - hx, 0), g, w, .5);
        }
      }
    } };
  }

  if (C.kind === "square") {
    // KADRIL (2026-12-03): couples on the sides of a square, the man on his partner's left; one round of the figures and
    // each couple has promenaded a quarter round to the next side
    const m = Math.max(1, n >> 1), S = Math.max(2, m * .55), off = .45;
    const FIG = [["bow", 4, "bow"], ["cross", 16, "hold"], ["star", 8, "raise"], ["turn", 8, "turnR"], ["drob", 4, "stomp"], ["prom", 8, "hold"]];
    const total = FIG.reduce((a, f) => a + f[1], 0);
    const home = (slot, side) => { const a = slot / m * Math.PI * 2, sg = side ? 1 : -1;
      return [Math.cos(a) * S - Math.sin(a) * off * sg, Math.sin(a) * S + Math.cos(a) * off * sg, a]; };
    return { kind: C.kind, bpm: C.bpm, name, n, pairs: true, at(t, i) {
      const beat = t / spb, round = Math.floor(beat / total), k = i >> 1, side = i & 1, sg = side ? 1 : -1;
      let fb = beat - round * total, q = 0;
      while (fb >= FIG[q][1]) { fb -= FIG[q][1]; q++; }
      const [fig, b, g0] = FIG[q], p = clamp01(fb / b), slot = (k + round) % m, [hx, hz, a] = home(slot, side);
      const toMid = faceTo(-Math.cos(a), -Math.sin(a)), toPartner = faceTo(Math.sin(a) * sg, -Math.cos(a) * sg);
      const w = envelope(fb, b, FIG[(q + FIG.length - 1) % FIG.length][2] !== g0, FIG[(q + 1) % FIG.length][2] !== g0);
      switch (fig) {
        case "bow": return set(hx, hz, toPartner, "bow", w * Math.sin(Math.PI * p), 0);
        case "cross": {   // opposite couples change sides and back, passing right shoulders: the head couples (even sides)
          //               in the first eight beats, the side couples in the next
          const h = slot & 1 ? clamp01(p * 2 - 1) : clamp01(p * 2), dirOut = h < .5 ? 1 : -1;
          if (h <= 0 || h >= 1) return set(hx, hz, toMid, "hold", w, .2);
          const [ox, oz] = home((slot + (m >> 1)) % m, 1 - side), e = h < .5 ? ease(h * 2) : ease((1 - h) * 2);
          const lx = -(oz - hz), lz = ox - hx, L = Math.hypot(lx, lz) || 1, sw = .5 * Math.sin(Math.PI * e);
          return set(lerp(hx, ox, e) + lx / L * sw, lerp(hz, oz, e) + lz / L * sw, faceTo((ox - hx) * dirOut, (oz - hz) * dirOut), "hold", w, .5);
        }
        case "star": {   // the women's right-hand star in the middle, once round; the men stamp at home, facing in
          if (!side) return set(hx, hz, toMid, "stomp", w, .25);
          const r = .75, a0 = a + .3, e = p < .15 ? ease(p / .15) : p > .85 ? ease((1 - p) / .15) : 1;
          const ang = a0 + Math.PI * 2 * ease(clamp01((p - .15) / .7)), sx = Math.cos(ang) * r, sz = Math.sin(ang) * r;
          return set(lerp(hx, sx, e), lerp(hz, sz, e), e > .5 ? faceTo(-Math.sin(ang), Math.cos(ang)) : toMid, "raise", w, .5);
        }
        case "turn": {   // partners turn each other twice round their middle
          const cx = Math.cos(a) * S, cz = Math.sin(a) * S, ang = Math.atan2(hz - cz, hx - cx) + Math.PI * 4 * ease(p), r = off * (1 - .2 * Math.sin(Math.PI * p));
          const px = cx + Math.cos(ang) * r, pz = cz + Math.sin(ang) * r;
          return set(px, pz, faceTo(cx - px, cz - pz), "turnR", w, .5);
        }
        case "drob": return set(hx, hz, toMid, "stomp", w, .2);
        default: {   // promenade: the couple on round the square to the next side
          const [nx, nz] = home((slot + 1) % m, side), e = pulse(p * b, false) / b;
          const aa = lerp(a, a + Math.PI * 2 / m, e), rr = Math.hypot(hx, hz);
          const px = Math.cos(aa + Math.atan2(hz, hx) - a) * rr, pz = Math.sin(aa + Math.atan2(hz, hx) - a) * rr;
          return set(e < 1 ? px : nx, e < 1 ? pz : nz, faceTo(-Math.sin(aa), Math.cos(aa)), "hold", w, .5);
        }
      }
    } };
  }

  if (C.kind === "raas") {
    // RAAS (Gujarat; 2026-12-03): two rings, the inner facing out, the outer in, each dancer face to face with a partner.
    // Eight beats a round: four striking -- own hands, then across to the partner's (the dandiya sticks, here the bare
    // hands, as tali raas) -- two turning on the spot, two moving on: the inner ring half a place back, the outer half a
    // place on, so every round brings a new partner
    const m = Math.max(1, n >> 1), Rf = Math.max(1.8, m * 1.3 / (2 * Math.PI)), gap = .5;
    return { kind: C.kind, bpm: C.bpm, name, n, pairs: true, at(t, i) {
      const beat = t / spb, round = Math.floor(beat / 8), fb = beat - round * 8, k = i >> 1, out = i & 1, sg = out ? 1 : -1;
      const mv = fb < 6 ? 0 : ease((fb - 6) / 2), slot = k + sg * (round + mv) / 2;
      const th = slot / m * Math.PI * 2 + beat * .012, r = Rf + sg * gap * (fb < 4 ? 1 - .25 * Math.sin(Math.PI * (fb % 1)) : 1);
      const x = Math.cos(th) * r, z = Math.sin(th) * r, toPartner = faceTo(-Math.cos(th) * sg, -Math.sin(th) * sg);
      if (fb < 4) return set(x, z, toPartner, "clap", envelope(fb, 4, true, true), .2);
      if (fb < 6) return set(x, z, toPartner + sg * Math.PI * 2 * ease((fb - 4) / 2), "raise", envelope(fb - 4, 2, true, true), .3);
      return set(x, z, toPartner + sg * .5 * Math.sin(Math.PI * mv), "dance", envelope(fb - 6, 2, true, true), .35);
    } };
  }

  if (C.kind === "basse") {
    // each letter: [beats, metres on, facing the partner?, gesture]
    const STEP = { R: [4, 0, true, "bow"], b: [4, 0, true, "hold"], s: [2, .45, false, "hold"], d: [4, 1.3, false, "hold"], r: [2, -.4, false, "hold"] };
    const seq = [...C.steps].map((c) => STEP[c]), total = seq.reduce((a, q) => a + q[0], 0), drift = seq.reduce((a, q) => a + q[1], 0);
    const m = Math.max(1, n >> 1), Rf = Math.max(2, m * 1.6 / Math.PI);
    return { kind: C.kind, bpm: C.bpm, name, n, pairs: true, at(t, i) {
      const beat = t / spb, round = Math.floor(beat / total), k = i >> 1, side = i & 1;
      let fb = beat - round * total, j = 0, along = round * drift;
      while (fb >= seq[j][0]) { fb -= seq[j][0]; along += seq[j][1]; j++; }
      const [b, d, toPartner, g] = seq[j], f = fb / b, prev = seq[(j + seq.length - 1) % seq.length], next = seq[(j + 1) % seq.length];
      along += d * (d > 0 ? pulse(f * (b / 2), false) / (b / 2) : ease(f));   // (a double's steps on the beat; a reprise one ease back)
      const th = along / Rf + k / m * Math.PI * 2, tx = -Math.sin(th), tz = Math.cos(th), sg = side ? 1 : -1;
      const x = Math.cos(th) * (Rf + sg * .42), z = Math.sin(th) * (Rf + sg * .42);   // (the man on the inside, the lady -- odd dancers -- outside)
      const turn = toPartner ? Math.min(1, fb * 1.5, (b - fb) * 1.5) : 0;   // (turning to the partner and back, eased)
      const fwd = faceTo(tx, tz), toward = faceTo(-Math.cos(th) * sg, -Math.sin(th) * sg);
      const face = fwd + Math.atan2(Math.sin(toward - fwd), Math.cos(toward - fwd)) * ease(turn);
      return set(x, z, face, g, envelope(fb, b, prev[3] !== g, next[3] !== g) * (g === "bow" ? Math.sin(Math.PI * f) : 1), d ? .4 : toPartner ? .15 : .3);
    } };
  }

  if (C.kind === "waltz") {
    // couples on a ring of the floor, going round it (the line of dance) a step a beat, each couple turning in its hold
    const m = Math.max(1, n >> 1), Rf = Math.max(1.8, m * 1.1 / Math.PI * 1.2), off = .24, bar = C.bar ?? 3, promEvery = 16, promBars = 4, mk = C.mark ?? .55;
    return { kind: C.kind, bpm: C.bpm, name, n, pairs: true, at(t, i) {
      const beat = t / spb, bars = beat / bar, k = i >> 1, side = i & 1;
      const cyc = bars % (promEvery + promBars), prom = cyc >= promEvery;
      const along = pulse(beat, false) / bar * .55;   // (metres round the floor)
      const th = along / Rf + k / m * Math.PI * 2, cx = Math.cos(th) * Rf, cz = Math.sin(th) * Rf;
      const tx = -Math.sin(th), tz = Math.cos(th);   // (the line of dance)
      if (prom) {   // side by side, inside hands joined, walking on
        const u = cyc - promEvery, open = Math.min(1, u * 2, (promBars - u) * 2), s = side ? 1 : -1;
        const ox = -tz * s * .3, oz = tx * s * .3;
        return set(cx + ox, cz + oz, faceTo(tx, tz), "hold", open, .5);
      }
      const psi = -Math.PI * pulse(beat, false) / bar + (side ? Math.PI : 0), x = cx + Math.cos(psi) * off, z = cz + Math.sin(psi) * off;
      const u = cyc, w = Math.min(1, u * 2, (promEvery - u) * 2 + (cyc < promEvery ? 0 : 1));
      return set(x, z, faceTo(cx - x, cz - z), "waltz", Math.max(.2, w), mk);
    } };
  }

  if (C.kind === "tango") {
    const m = Math.max(1, n >> 1), Rf = Math.max(2, m * 1.3 / Math.PI * 1.2), phrase = 16, off = .21, stride = .45;
    const WALK = [[0, 2], [2, 4], [4, 5], [5, 6], [6, 8]];   // (slow, slow, quick, quick, slow: a step's beats)
    const walked = (b) => WALK.reduce((s, [a, e]) => s + stride * ease(clamp01((b - a) / (e - a))), 0);
    return { kind: C.kind, bpm: C.bpm, name, n, pairs: true, at(t, i) {
      const beat = t / spb, P = Math.floor(beat / phrase), b = beat - P * phrase, k = i >> 1, side = i & 1;
      const along = (P + (b < 8 ? 0 : 1)) * WALK.length * stride + (b < 8 ? walked(b) : 0);
      const th = along / Rf + k / m * Math.PI * 2, cx = Math.cos(th) * Rf, cz = Math.sin(th) * Rf;
      const giro = b >= 12 ? Math.PI * 2 * pulse((b - 12), false) / 4 : 0;
      const ang = Math.atan2(Math.cos(th), -Math.sin(th)) + giro, ux = Math.cos(ang), uz = Math.sin(ang), s = side ? -1 : 1;
      // (the leader, 2k, behind on the line of dance facing on; the follower ahead, walking backward)
      let x = cx - ux * s * off, z = cz - uz * s * off, face = faceTo(ux * s, uz * s);
      if (b >= 8 && b < 12 && side) {   // ochos: the follower's hips pivot side to side, a little step out each time
        const o = Math.sin(Math.PI * (b - 8));
        face += .75 * o; x += -uz * .08 * o; z += ux * .08 * o;
      }
      return set(x, z, face, "waltz", Math.min(1, beat / FADE), b >= 8 && b < 12 ? .2 : .28);
    } };
  }

  if (C.kind === "swing") {
    // couples on a grid, each its own axis; the leader (2k) and follower (2k+1) at either end of it, facing
    const m = Math.max(1, n >> 1), cols = Math.min(2, m), rows = Math.ceil(m / cols), pat = 6, half = .42, sp = 2.6;
    const isChange = (P, k) => (P + k) % 3 === 2;
    const changes = (P, k) => Math.floor((P + k + 1) / 3) - Math.floor((k + 1) / 3);   // (place changes done before pattern P)
    return { kind: C.kind, bpm: C.bpm, name, n, pairs: true, at(t, i) {
      const beat = t / spb, k = i >> 1, side = i & 1, P = Math.floor(beat / pat), b = beat - P * pat, ch = isChange(P, k);
      const cx = (k % cols - (cols - 1) / 2) * sp, cz = (Math.floor(k / cols) - (rows - 1) / 2) * sp;
      const turn = ch ? ease(clamp01(b / 4)) : 0;
      const a = k * 1.1 + (changes(P, k) + turn) * Math.PI, ux = Math.cos(a), uz = Math.sin(a), s = side ? 1 : -1;
      // the rock step: both lean back from each other (beat 4), and come in again (5)
      const rock = b < 4 ? 0 : .16 * Math.sin(Math.PI * clamp01((b - 4) / 1.5));
      // the triple steps: the couple sways to the leader's left (beats 0-2), then back (2-4)
      const lat = b < 4 ? .14 * Math.sin(Math.PI * pulse(b, false) / 2) : 0;
      const h = (ch ? half * (1 - .45 * Math.sin(Math.PI * clamp01(b / 4))) : half) + rock;   // (closer as they pass)
      const x = cx + ux * s * h - uz * lat, z = cz + uz * s * h + ux * lat;
      let face = faceTo(-ux * s, -uz * s), g = "hold", w = 1;
      if (ch && b < 4) {
        g = "raise"; w = Math.min(1, b / FADE, (4 - b) / FADE);
        if (side) face += Math.PI * 2 * ease(clamp01(b / 4));   // (the follower's turn under the arm)
      } else if (ch) w = Math.min(1, (b - 4) / FADE);
      else if (isChange(P + 1, k)) w = Math.min(1, (pat - b) / FADE);
      return set(x, z, face, g, w, b < 4 ? .55 : .3);
    } };
  }

  // LINE: the Electric Slide, wall after wall, each dancer in their own place
  const cols = Math.min(4, n), wall = 16, rows = Math.ceil(n / cols);
  const STEPS = [   // [from beat, to beat, metres forward, metres right] -- the travel of one wall
    [0, 3, 0, 1.0], [4, 7, 0, -1.0], [8, 11, -.9, 0], [12, 13, -.2, 0], [13, 14, .2, 0], [14, 16, .45, 0]];
  const local = (b) => { let f = 0, r = 0; for (const [a, e, df, dr] of STEPS) { const u = clamp01((b - a) / (e - a)), s = e - a; const v = s > 1 ? pulse(u * s, false) / s : ease(u); f += df * v; r += dr * v; } return [f, r]; };
  return { kind: "line", bpm: C.bpm, name, n, at(t, i) {
    const beat = t / spb, k = Math.floor(beat / wall), b = beat - k * wall;
    const hx = -(Math.floor(i / cols) - (rows - 1) / 2) * 1.3, hz = (i % cols - (cols - 1) / 2) * 1.25;
    const th = (j) => -j * Math.PI / 2;   // (wall j's facing: a quarter turn left each time)
    let x = hx, z = hz;
    const walk = (j, f, r) => { const a = th(j), fx = Math.cos(a), fz = -Math.sin(a), lx = Math.sin(a), lz = Math.cos(a); x += fx * f - lx * r; z += fz * f - lz * r; };
    for (let j = k - (k % 4); j < k; j++) walk(j, ...local(wall));   // (four walls bring each dancer back where they began)
    walk(k, ...local(b));
    const face = th(k) - (b > 14 ? ease((b - 14) / 2) * Math.PI / 2 : 0);
    return set(x, z, face, "groove", 1, .35);
  } };
}
