// SPORTS (2026-12-02): ball games played by the townsfolk on open ground by day -- each period's own -- as a simulation
// in the field's frame (metres, x along it). No meshes: index.html moves the players and the ball.
//
//   const g = createGame(kind, { seed })      // kind: "football" | "kemari" | "catch" | "trigon" | "ulama" (gameFor(period, seed))
//   g.n, g.size [L, W] (the ground it needs), g.goals ([[x, halfwidth]...] or null)
//   g.step(dt) -> { players: [{ x, z, face, g, w, run }], ball: { x, y, z } }
//     face: rotY (atan2(-dz, dx)); g/w: the arms' gesture and strength; run: how fast the legs go (m/s)
//
// FOOTBALL (medieval: the village game; industrial, modern: association football): two sides of three, a keeper and two
//   out on the field. The one on the ball runs at the other goal with it at his feet, passes when one of the other side
//   comes close, shoots from eight metres; the nearest of each side goes for a loose ball, the others keep their places
//   (moving up and down with the ball); a keeper keeps between the ball and his goal and clears what comes to him; one
//   close to the man on the ball may take it off him. A goal: the scorers' arms up, the ball back to the middle, the
//   side that let it in kicks off. The ball runs on along the ground (slowing), a shot or a clearance lofted; it comes
//   back off the field's edges (the crowd's feet).
// KEMARI (Japanese; Chinese: cuju's keep-up): six in a ring keep a ball up -- high, from one to another; each takes it
//   on the foot once to settle it (a little touch up) and sends it on.
// ULAMA (Maya: the ball game, on the town's ballcourt -- index.html puts it there): two a side in the alley, the heavy
//   rubber ball kept off the hands -- struck back off the hip, low, crouching -- along a low arc that bounces once on the
//   floor; the one it comes to runs under it; one now and then misses (the other side's point: they raise their arms,
//   the losers serve again), and very seldom one sends it up THROUGH a ring high in the wall -- the game won: the whole
//   side's arms up a long while. The alley 16 x 4 m (x along it), the rings at x 0, z +-4.17, 2.3 m up.
// CATCH (Greek, Byzantine, Egyptian, Indian, Ottoman, Islamic, Russian): five in a ring throw a ball to each other
//   -- the catcher's arms up for it, a wind-up and the throw (the arm swept over); TRIGON (Roman): three in a triangle.
import { rng } from "../base/rng.js";

export const GAME_FOR = {
  // (2026-12-03: two or three for most -- each a game the period really played: kyudo and tsunahiki in Japan, the archery
  //  of the six arts and the Tang court's bahe in China, Ottoman archery at the Okmeydani, wrestling at Beni Hasan, in
  //  the Greek palaestra and the Roman one, the Russian village's, the Indian village's tug, the industrial sports day's)
  medieval: ["football", "archery", "skittles"], industrial: ["football", "tug"], modern: ["football", "frisbee"], japanese: ["kemari", "archery", "tug"],
  chinese: ["kemari", "archery", "tug"], roman: ["trigon", "wrestle"], maya: ["ulama", "patolli"], greek: ["discus", "wrestle"],
  egyptian: ["tug", "wrestle"], indian: ["wrestle", "tug", "kabaddi"], russian: ["gorodki", "wrestle"],
  byzantine: ["wrestle", "archery"], ottoman: ["wrestle", "archery"], islamic: ["wrestle", "archery"],
};
// (a period with more than one: the town's seed picks -- one village shoots at the butts, the next kicks a ball)
export const gameFor = (period, seed = 1) => { const g = GAME_FOR[period] ?? "catch"; return Array.isArray(g) ? g[Math.floor(rng(seed * 31 + 7)() * g.length)] : g; };
export const GAMES = ["football", "kemari", "catch", "trigon", "ulama", "tug", "discus", "wrestle", "gorodki", "archery", "frisbee", "patolli", "skittles", "kabaddi"];

const faceTo = (dx, dz) => Math.atan2(-dz, dx);
const G = 9.8;

export function createGame(kind, { seed = 1 } = {}) {
  const r = rng(seed * 71 + 9);
  if (kind === "football") return football(r);
  if (kind === "ulama") return ulama(r);
  if (kind === "tug") return tug(r);
  if (kind === "discus") return discus(r);
  if (kind === "wrestle") return wrestle(r);
  if (kind === "gorodki") return gorodki(r);
  if (kind === "archery") return archery(r);
  if (kind === "patolli") return patolli(r);
  if (kind === "skittles") return skittles(r);
  if (kind === "kabaddi") return kabaddi(r);
  return keepUp(kind, r);
}

// THE ONLOOKERS (2026-12-04): a game draws a few of the village to watch it -- along the field's long sides, a step
// off it (a ring game's all round), each turned to the ball as it goes (to the players' middle in a game with none in
// the air: archery, gorodki, wrestling...), easing round as a head and shoulders do; arms folded or hanging, one now and
// then pointing; when the players cheer (a goal, a bout won: a player's arms up) most of them cheer too -- arms up or
// clapping -- a moment after. In the field's frame, as the players: index.html sportTick and assets.html stand them.
//   const w = createWatchers(game, n, seed); w.spots [[x, z]...]; w.step(st, dt) -> [{ x, z, face, g, w }]
export function createWatchers(game, n = 6, seed = 1) {
  const r = rng(seed * 53 + 17), [L, W] = game.size, ring = !game.goals && Math.abs(L - W) < 2;
  const spots = Array.from({ length: n }, (_, i) => {
    if (ring) { const a = (i + r() * .5) / n * Math.PI * 2, R = Math.max(L, W) / 2 + 1.2 + r() * .6; return [Math.cos(a) * R, Math.sin(a) * R]; }
    const side = i % 2 ? 1 : -1, k = Math.floor(i / 2), m = Math.ceil(n / 2);
    return [((k + .5) / m - .5) * L * .75 + (r() - .5) * 1.2, side * (W / 2 + 1.3 + r() * .8)];
  });
  const W0 = spots.map((_, i) => ({ face: 0, g: "hold", w: 0, keen: r() < .75, rest: ["fold", "hold", "hold"][i % 3], lag: .2 + r() * .6, cheer: 0, point: 0 }));
  const out = spots.map(([x, z]) => ({ x, z, face: 0, g: "hold", w: 0 }));
  W0.forEach((s, i) => { s.face = faceTo(-spots[i][0], -spots[i][1]); });
  let calm = 0;
  return { spots, step(st, dt) {
    const P = st.players, B = st.ball, cheering = P.some((p) => p.g === "raise" && p.w > .5);
    const fx = B && B.y >= 0 ? B.x : P.reduce((a, p) => a + p.x, 0) / P.length, fz = B && B.y >= 0 ? B.z : P.reduce((a, p) => a + p.z, 0) / P.length;
    calm = cheering ? 0 : calm + dt;
    W0.forEach((s, i) => {
      const o = out[i], want = faceTo(fx - o.x, fz - o.z), d = Math.atan2(Math.sin(want - s.face), Math.cos(want - s.face));
      s.face += d * Math.min(1, dt * 2.5); o.face = s.face;
      s.cheer = cheering && s.keen ? s.cheer + dt : 0;
      if (s.cheer > s.lag) { o.g = i % 3 === 1 ? "clap" : "raise"; o.w = Math.min(1, o.w + dt * 3); return; }
      if (s.point > 0) { s.point -= dt; o.g = "wave"; o.w = Math.min(.8, o.w + dt * 2); return; }   // (one shows another where the ball went)
      if (calm > 2 && r() < dt * .02) s.point = 1.4;
      o.g = s.rest; o.w = Math.max(s.rest === "fold" ? .9 : .2, o.w - dt * 2);
    });
    return out;
  } };
}

// A RING throwing (catch, trigon) or kicking (kemari) a ball about: the ball flies a parabola from the one who has it
// to another, who has turned to it (arms up for a catch); held a moment, then sent on
function keepUp(kind, r) {
  // (FRISBEE, 2026-12-03, modern: four on a wide ring tossing a flying disc -- flat and quick at shoulder height, curving
  //  off its line a little as it spins, caught at the chest; the throw a backhand, the arm swept across)
  const disc = kind === "frisbee";
  const kick = kind === "kemari", n = kind === "trigon" ? 3 : kick ? 6 : disc ? 4 : 5, R = kind === "trigon" ? 3.2 : kick ? 3.4 : disc ? 8 : 3.8;
  const P = Array.from({ length: n }, (_, i) => {
    const a = i / n * Math.PI * 2;
    return { hx: Math.cos(a) * R, hz: Math.sin(a) * R, x: Math.cos(a) * R, z: Math.sin(a) * R, face: faceTo(-Math.cos(a), -Math.sin(a)), g: kick ? "hold" : "catch", w: 0, run: 0, drift: r() * 6 };
  });
  const out = { players: P, ball: { x: 0, y: 1, z: 0 } };
  const handY = kick ? .35 : 1.45;
  let from = 0, to = 1, t = 0, T = 1, apex = 2, holder = 0, hold = .6, touch = false, next = 1, curve = 0;   // (holder >= 0: the ball is with them; next: whom they send it to)
  const pick = (i) => { let j = i; while (j === i) j = Math.floor(r() * n); return j; };
  const send = (i) => {
    const j = next;
    from = i; to = j; t = 0; holder = -1; touch = false;
    const d = Math.hypot(P[j].x - P[i].x, P[j].z - P[i].z);
    apex = kick ? 3.6 + r() * 1.6 : 1.2 + r() * 1.5 + d * .1; T = 2 * Math.sqrt(2 * apex / G);   // (up and down again)
    if (disc) { apex = .25 + r() * .5; T = d / (8 + r() * 3); curve = (r() - .5) * 2.4; }   // (a disc glides: flat, ~9 m/s, its curve to one side)
  };
  return { kind, n, size: [R * 2 + 3, R * 2 + 3], goals: null, step(dt) {
    if (!(dt > 0)) return out;   // (a frame that took no time: nothing moves -- a speed over it would be 0 / 0)
    for (const [i, p] of P.entries()) {   // (each wanders a little about their place, and turns to the ball)
      p.drift += dt * .3;
      const tx = p.hx + Math.sin(p.drift + i) * .35, tz = p.hz + Math.cos(p.drift * 1.3 + i) * .35;
      const mx = tx - p.x, mz = tz - p.z, m = Math.hypot(mx, mz), sp = Math.min(m, dt * .8);
      if (m > 1e-3) { p.x += mx / m * sp; p.z += mz / m * sp; }
      p.run = sp / dt;
    }
    const B = out.ball;
    if (holder >= 0) {
      const p = P[holder];
      hold -= dt;
      if (kick && !touch && hold < .45) {   // (kemari: the settling touch -- the ball up a metre off the foot and down again)
        touch = true; from = to = holder; t = 0; apex = 1.0; T = 2 * Math.sqrt(2 * apex / G); holder = -1;
      } else {
        const fx = Math.cos(p.face), fz = -Math.sin(p.face);
        B.x = p.x + fx * (kick ? .35 : .3); B.z = p.z + fz * (kick ? .35 : .3); B.y = handY;
        if (!kick) { p.g = hold > .45 ? "catch" : "throw"; p.w = hold > .45 ? Math.min(1, p.w + dt * 3) : Math.min(1, p.w + dt * 4); }
        if (hold <= 0) { if (!kick) p.w = 0; send(holder); }   // (the throw: the wound-up arm let go -- swept forward and down)
      }
    }
    if (holder < 0) {
      t += dt;
      const a = P[from], b = P[to], u = Math.min(1, t / T);
      B.x = a.x + (b.x - a.x) * u + (from === to ? Math.cos(a.face) * .35 : 0);
      B.z = a.z + (b.z - a.z) * u + (from === to ? -Math.sin(a.face) * .35 : 0);
      B.y = handY + 4 * apex * u * (1 - u);
      if (disc && from !== to) { const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz) || 1, k = 4 * curve * u * (1 - u); B.x += -dz / L * k; B.z += dx / L * k; }
      if (u >= 1) { holder = to; if (from === to) hold = .3; else { hold = kick ? .9 : .5 + r() * .7; next = pick(holder); } }
    }
    for (const [i, p] of P.entries()) {   // (turned to where the ball is; the catcher's arms up as it comes)
      const want = i === holder ? faceTo(P[next].x - p.x, P[next].z - p.z) : faceTo(B.x - p.x, B.z - p.z);   // (the one with it: to whom it goes next)
      const d = Math.atan2(Math.sin(want - p.face), Math.cos(want - p.face)); p.face += d * Math.min(1, dt * 6);
      if (i === holder) continue;
      if (!kick) { const coming = i === to && holder < 0 && T - t < .7; p.g = "catch"; p.w = Math.max(0, Math.min(1, p.w + (coming ? dt * 4 : -dt * 2))); }
      else { p.g = "hold"; p.w = Math.max(0, Math.min(.7, p.w + (i === to && holder < 0 ? dt * 2 : -dt))); }
    }
    return out;
  } };
}

// ULAMA in the alley: side 0 at x < 0, side 1 at x > 0
function ulama(r) {
  const AX = 7.6, AZ = 1.7, HIP = .85, RING = [0, 2.3, 4.17];
  const P = [];
  for (let s = 0; s < 2; s++) for (let k = 0; k < 2; k++) {
    const dir = s ? 1 : -1, hx = dir * (k ? 5.2 : 2.6), hz = (k ? -.7 : .7) * dir;
    P.push({ side: s, hx, hz, x: hx, z: hz, face: faceTo(-dir, 0), g: "hipball", w: .25, run: 0, speed: 3.2 + r() * .6, late: 0 });
  }
  const out = { players: P, ball: { x: 0, y: HIP, z: 0 } }, B = out.ball;
  // the ball's way: a list of arcs [x0, y0, z0, x1, y1, z1, h, T] flown one after another; t along the current one
  let arcs = [], t = 0, hitter = 0, recv = -1, pause = 1.5, scored = -1, cheer = 0, server = 0;
  const arc = (a, b, h, v) => { const T = Math.max(.35, Math.hypot(b[0] - a[0], b[2] - a[2]) / v); arcs.push([...a, ...b, h, T]); };
  const serve = (side) => {   // (the server: the side's back player, the ball dropped onto the hip)
    hitter = side * 2 + 1; recv = -1; const p = P[hitter]; B.x = p.x; B.y = HIP; B.z = p.z; strike(hitter);
  };
  const strike = (i) => {   // i sends it on: to a spot in the other half, bouncing once -- or, seldom, at a ring
    const p = P[i], other = 1 - p.side, dir = other ? 1 : -1, from = [p.x, HIP, p.z];
    arcs = []; t = 0; hitter = i; p.w = 1;
    if (Math.abs(p.x) < 4.5 && r() < .05) {   // AT THE RING: up through it, over onto the platform behind
      const zs = r() < .5 ? -1 : 1, ring = [RING[0], RING[1], zs * RING[2]];
      arc(from, ring, .6, 6); arc(ring, [ring[0] + (r() - .5), 2.65, zs * 5.4], .3, 3);
      recv = -2; return;
    }
    const to = [dir * (2 + r() * 5.2), HIP, (r() * 2 - 1) * AZ], bounce = [from[0] + (to[0] - from[0]) * .55, .12, from[2] + (to[2] - from[2]) * .55];
    arc(from, bounce, .7 + r() * .5, 7.5); arc(bounce, to, .55, 6);
    // the receiver: the one of the other side nearer the spot -- and now and then a beat late (a miss)
    const cand = P.filter((q) => q.side === other).sort((a, b) => Math.hypot(a.x - to[0], a.z - to[2]) - Math.hypot(b.x - to[0], b.z - to[2]));
    recv = P.indexOf(cand[0]); P[recv].late = r() < .14 ? .9 : 0; P[recv].tx = to[0]; P[recv].tz = to[2];
  };
  const flight = () => arcs.reduce((s, a) => s + a[7], 0);
  return { kind: "ulama", n: 4, size: [22, 12.8], goals: null, ring: RING, step(dt) {
    if (!(dt > 0)) return out;
    if (pause > 0) {   // between points: the ball held at the server's hip; a point's winners' arms up
      pause -= dt; cheer -= dt;
      for (const p of P) {
        const tx = p.hx, tz = p.hz, mx = tx - p.x, mz = tz - p.z, m = Math.hypot(mx, mz), sp = Math.min(m, dt * 1.6);
        if (m > 1e-3) { p.x += mx / m * sp; p.z += mz / m * sp; }
        p.run = sp / dt;
        const want = faceTo(p.side ? -1 : 1, 0), d = Math.atan2(Math.sin(want - p.face), Math.cos(want - p.face)); p.face += d * Math.min(1, dt * 5);
        if (cheer > 0 && p.side === scored) { p.g = "raise"; p.w = Math.min(1, p.w + dt * 3); } else { p.g = "hipball"; p.w = Math.max(.25, p.w - dt * 2); }
      }
      const sp = P[server * 2 + 1]; B.x = sp.x + Math.cos(sp.face) * .3; B.y = HIP; B.z = sp.z - Math.sin(sp.face) * .3;
      if (pause <= 0) { for (const p of P) { p.g = "hipball"; p.w = .25; } serve(server); }
      return out;
    }
    t += dt;
    while (arcs.length && t >= arcs[0][7]) {
      t -= arcs[0][7];
      if (arcs.length === 1) {   // the ball has come down: to the receiver -- struck back if he is under it
        const a = arcs[0];
        if (recv === -2) { scored = P[hitter].side; cheer = pause = 6; server = 1 - scored; arcs = []; B.x = a[3]; B.y = a[4]; B.z = a[5]; return out; }
        const q = P[recv];
        if (Math.hypot(q.x - a[3], q.z - a[5]) < .8) { strike(recv); break; }
        scored = P[hitter].side; cheer = 2.5; pause = 3.2; server = 1 - scored; arcs = []; B.y = .12; return out;   // (missed: their point)
      }
      arcs.shift();
    }
    if (arcs.length) {
      const [x0, y0, z0, x1, y1, z1, h, T] = arcs[0], u = Math.min(1, t / T);
      B.x = x0 + (x1 - x0) * u; B.z = z0 + (z1 - z0) * u; B.y = y0 + (y1 - y0) * u + 4 * h * u * (1 - u);
    }
    const left = flight() - t;
    for (const [i, p] of P.entries()) {
      // the receiver runs under the ball (a late one starts late); the rest drift back to their places, shading the ball
      let tx = p.hx + (B.z - p.hz) * .25, tz = p.hz + (B.z - p.hz) * .3, sp = 1.4;
      if (i === recv) { p.late -= dt; if (p.late <= 0) { tx = p.tx; tz = p.tz; sp = p.speed; } }
      const mx = tx - p.x, mz = tz - p.z, m = Math.hypot(mx, mz), st = Math.min(m, dt * sp);
      if (m > 1e-3) { p.x += mx / m * st; p.z += mz / m * st; }
      p.x = Math.max(-AX - 2, Math.min(AX + 2, p.x)); p.z = Math.max(-AZ, Math.min(AZ, p.z));
      p.run = st / dt;
      const want = faceTo(B.x - p.x, B.z - p.z), d = Math.atan2(Math.sin(want - p.face), Math.cos(want - p.face)); p.face += d * Math.min(1, dt * 7);
      // the hip strike: down low as the ball comes (the last half second), up again after
      p.g = "hipball";
      const coming = i === recv && left < .5;
      p.w = Math.max(.25, Math.min(1, p.w + (coming ? dt * 4 : -dt * 1.5)));
    }
    return out;
  } };
}

// FOOTBALL on a pitch L x W: goals at x = -L/2 (side 0's) and +L/2 (side 1's)
// TUG-OF-WAR (2026-12-03): as Egypt's tombs show it (Saqqara, Mereruka's: two lines of men, each gripping the one
// before), India's rassa-kashi, Russia's pereтягивание -- two sides of four on one rope, a rag tied at its middle. The
// rope heaves to and fro, a side gaining, holding, losing; the drift wanders until one side drags the rag DRAW m over
// to its own, cheers (arms up) and both line up again. The rope is the game's "ball": its middle, on the u axis.
function tug(r) {
  const PER = 4, GAP = .85, FIRST = 1.1, DRAW = 1.2, P = [];
  for (let s = 0; s < 2; s++) for (let k = 0; k < PER; k++) {
    const dir = s ? 1 : -1;   // (side 0 stands on -u, pulling toward -u)
    P.push({ side: s, k, x: dir * (FIRST + k * GAP), z: (k & 1 ? .17 : -.17) * (s ? -1 : 1), face: faceTo(-dir, 0), g: "pull", w: 0, run: 0 });
  }
  let x = 0, v = 0, bias = 0, bt = 0, T = 0, cheer = -1, won = -1, rest = 0, bouts = 0;
  return { kind: "tug", n: P.length, size: [2 * (FIRST + PER * GAP) + 2.5, 3.5], goals: null, step(dt) {
    T += dt;
    if (rest > 0) {   // (after a win: the winners cheer, then all walk back to their marks)
      rest -= dt; x += (0 - x) * Math.min(1, dt * 1.5); v = 0;
      if (rest < 1.4) cheer = -1;
    } else {
      if ((bt -= dt) <= 0) { bt = 1.2 + r() * 2.2; bias = (r() - .5) * .9 + (r() < .25 ? (r() < .5 ? -.5 : .5) : 0); }   // (a side finding its strength, losing it)
      const heave = .35 * Math.sin(T * 4.4) + .18 * Math.sin(T * 1.7 + 1);   // (the rhythm of the heaves)
      v += ((bias + heave) * .7 - v * 1.6 - x * .05) * dt;
      x += v * dt;
      if (Math.abs(x) > DRAW) { won = x < 0 ? 0 : 1; cheer = won; rest = 3.6; bouts++; }
    }
    for (const p of P) {
      const dir = p.side ? 1 : -1, cheering = cheer === p.side;
      p.x = x + dir * (FIRST + p.k * GAP) + (cheering ? dir * .15 : 0);
      p.g = cheering ? "raise" : "pull"; p.w = cheering ? 1 : .85 + .15 * Math.sin(T * 4.4 + p.k * .7);   // (w: the pose's strength -- 0 is no pose at all)
      p.run = rest > 0 ? Math.min(1, Math.abs(x) * 1.2) * .6 : Math.min(.6, Math.abs(v) * 3);   // (feet working as the rope moves)
      p.face = faceTo(-dir, 0);
    }
    return { players: P, ball: { x, z: 0, y: .92 }, won, bouts };
  } };
}
// GORODKI (Russia, 2026-12-03: "little towns") -- five birch pins stand in the TOWN, a 2 m square marked on the ground;
// three players in turn throw a heavy bat from the line 13 m off, flat and spinning, low over the grass: the pins it
// strikes fly out and lie where they fall. When all three have thrown they walk up together, pick up their bats and
// stand the pins again (the figure: the "fence", a row along the square's front), and walk back to the line.
// Its pieces are `props` (index.html builds one mesh each): the pins, the bats, the square's four laths
// ARCHERY AT THE BUTTS (medieval; 2026-12-03): the Sunday practice the law asked of every man -- four archers on a
// line, two straw targets on stands 30 m down the green, a painted face on each. An END: each in turn nocks, draws to
// the jaw (people.js "aim": the bow arm straight out, the string hand back at the cheek), holds and looses; the arrow
// flies on its arc -- a little wide or short as a man's arrows go -- and sticks in the boss, or in the turf. Two arrows
// each, then all walk down to the butts, pull their arrows (they vanish into the quiver), and walk back.
// props: the butts (boss, face, gold; two legs behind) and the arrows (two a man), each a log on the ground under it.
function archery(r) {
  const n = 4, LINE = -15, BUTT = 15, CY = 1.05, HAND = 1.45, V = 42, P = [], props = [];
  for (let k = 0; k < n; k++) P.push({ k, hx: LINE - 1.2, hz: -2.4 + k * 1.6, x: LINE - 1.2, z: -2.4 + k * 1.6, face: 0, g: "hold", w: 0, run: 0, butt: k < 2 ? 0 : 1 });
  const BZ = [-1.6, 1.6];
  for (const bz of BZ) {
    props.push({ size: [.24, 1.25, 1.25], colour: [.76, .64, .38], ends: [.72, .6, .34], x: BUTT + .12, z: bz, y: CY, yaw: 0, tilt: 0 });   // (the boss: bound straw)
    props.push({ size: [.02, 1.0, 1.0], colour: [.9, .87, .78], ends: [.9, .87, .78], x: BUTT - .01, z: bz, y: CY, yaw: 0, tilt: 0 });   // (its face: a painted cloth)
    props.push({ size: [.024, .58, .58], colour: [.16, .2, .36], ends: [.16, .2, .36], x: BUTT - .02, z: bz, y: CY, yaw: 0, tilt: 0 });  // (a woad ring)
    props.push({ size: [.028, .22, .22], colour: [.86, .66, .16], ends: [.86, .66, .16], x: BUTT - .03, z: bz, y: CY, yaw: 0, tilt: 0 });  // (the gold)
    for (const s of [-1, 1]) props.push({ size: [1.5, .06, .06], colour: [.5, .38, .24], ends: [.58, .46, .3], x: BUTT + .55, z: bz + s * .45, y: .62, yaw: Math.PI, tilt: 1.05 });   // (the legs: leaning back)
  }
  const arrows = [];
  for (let k = 0; k < n * 2; k++) { const q = { size: [.76, .022, .022], colour: [.66, .54, .36], ends: [.92, .9, .86], x: 0, z: 0, y: -2, yaw: 0, tilt: 0, vx: 0, vy: 0, vz: 0, st: "quiver" }; arrows.push(q); props.push(q); }
  let cur = 0, shot = 0, phase = "nock", t = 0;
  const walkTo = (p, x, z, dt, sp) => {
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
    if (d < .05) { p.run = 0; return true; }
    const s = Math.min(d, sp * dt); p.x += dx / d * s; p.z += dz / d * s; p.face = faceTo(dx, dz); p.run = .45; return false;
  };
  return { kind: "archery", n, size: [BUTT - LINE + 5, 8], goals: null, props, step(dt) {
    t += dt;
    const p = P[cur];
    if (phase === "nock") {   // an arrow from the quiver to the string; the others stand easy
      p.g = "hold"; p.w = 0; p.face = 0;
      if (t > 1.2) { phase = "draw"; t = 0; }
    } else if (phase === "draw") {   // raised and drawn, held a breath
      p.g = "aim"; p.w = Math.min(1, t * 1.4); p.face = 0;
      if (t > 1.9) {
        const a = arrows[cur * 2 + shot], tz = BZ[p.butt] + (r() - .5) * .9, ty = CY + (r() - .5) * .9 - (r() < .15 ? .9 : 0);   // (now and then one drops short)
        const sx = p.x + .7, sz = p.z, T = (BUTT - sx) / V;
        Object.assign(a, { st: "fly", x: sx, y: HAND, z: sz, vx: V, vz: (tz - sz) / T, vy: (ty - HAND + G * T * T / 2) / T });
        phase = "loose"; t = 0;
      }
    } else if (phase === "loose") {   // the string hand flies back; the bow arm stays up a moment
      p.g = "aim"; p.w = Math.max(0, 1 - t * 1.2);
      if (t > 1.6) { p.g = "hold"; shot++; if (shot === 2) { shot = 0; cur++; } phase = cur < n ? "nock" : "walk"; if (cur >= n) cur = 0; t = 0; }
    } else if (phase === "walk") {   // the end shot: down the green to the butts
      let there = 0; P.forEach((q, k) => { q.g = "hold"; q.w = 0; if (walkTo(q, BUTT - 1.1, BZ[q.butt] + (k % 2 ? .5 : -.5), dt, 1.3)) { q.face = 0; there++; } });
      if (there === n) { phase = "pull"; t = 0; }
    } else if (phase === "pull") {   // each pulls his arrows from the boss and the grass
      P.forEach((q) => { q.g = "pick"; q.w = Math.sin(Math.min(1, t / 2.4) * Math.PI); q.face = 0; });
      if (t > 1.4) for (const a of arrows) a.st = "quiver";
      if (t > 2.4) { phase = "back"; t = 0; }
    } else {   // back to the line
      let there = 0; P.forEach((q) => { q.g = "hold"; if (walkTo(q, q.hx, q.hz, dt, 1.3)) { q.face = 0; there++; } });
      if (there === n) { phase = "nock"; t = 0; }
    }
    for (const a of arrows) {
      if (a.st === "fly") {
        a.vy -= G * dt; a.x += a.vx * dt; a.y += a.vy * dt; a.z += a.vz * dt;
        a.yaw = -Math.atan2(a.vz, a.vx); a.tilt = Math.atan2(a.vy, Math.hypot(a.vx, a.vz));
        const bz = BZ.find((z) => Math.abs(a.z - z) < 1);
        if (a.x >= BUTT - .2 && bz !== undefined && Math.hypot(a.z - bz, a.y - CY) < .6) { a.x = BUTT - .12; a.st = "stuck"; }   // (in the boss: the head through the straw, the shaft and fletching out)
        else if (a.y <= .1) { a.y = Math.max(.04, .38 * Math.sin(-a.tilt) - .12); a.st = "stuck"; }   // (in the turf, at the angle it came down)
        else if (a.x > BUTT + 6) { a.st = "quiver"; }
      } else if (a.st === "quiver") a.y = -2;   // (out of sight: in the quiver)
    }
    return { players: P, ball: { x: 0, z: 0, y: -1 }, props };
  } };
}

// PATOLLI (2026-12-03, Maya -- and Aztec: the boards scratched into the floors and benches at Tikal, Palenque, Becan):
// four kneel round a cross painted on the ground, a track of squares out along each arm and back. In turn each shakes
// five beans in the cupped hands -- one face of each marked with a dot -- and casts them on the board: the dots
// counted move their pebble on (all five: ten squares), and it is the next one's turn. The others watch, kneeling.
function patolli(r) {
  const n = 4, R = 1.45, SQ = .21, LANE = .085, HY = .5, P = [], props = [];
  for (let k = 0; k < n; k++) { const a = Math.PI / 4 + k * Math.PI / 2; P.push({ k, hx: Math.cos(a) * R, hz: Math.sin(a) * R, x: Math.cos(a) * R, z: Math.sin(a) * R, face: faceTo(-Math.cos(a), -Math.sin(a)), g: "kneel", w: 1, run: 0 }); }
  const ochre = [.62, .26, .16], paler = [.78, .66, .5];
  for (const yaw of [0, Math.PI / 2]) props.push({ size: [2.7, .008, .36], shape: "box", colour: ochre, ends: ochre, x: 0, z: 0, y: .004, yaw, tilt: 0 });   // (the cross: painted red)
  props.push({ size: [.36, .01, .36], shape: "box", colour: paler, ends: paler, x: 0, z: 0, y: .006, yaw: 0, tilt: 0 });   // (the middle square, left pale)
  // the track: out along each arm on one lane and back on the other, round the four arms
  const track = [];
  for (let a = 0; a < 4; a++) { const ux = Math.cos(a * Math.PI / 2), uz = Math.sin(a * Math.PI / 2), vx = -uz, vz = ux;
    for (let j = 1; j <= 6; j++) track.push([ux * (j - .5) * SQ + vx * LANE, uz * (j - .5) * SQ + vz * LANE]);
    for (let j = 6; j >= 1; j--) track.push([ux * (j - .5) * SQ - vx * LANE, uz * (j - .5) * SQ - vz * LANE]); }
  const PC = [[.92, .9, .84], [.18, .16, .14], [.36, .52, .3], [.7, .5, .2]];   // (the pebbles: white, black, jade, amber)
  const pieces = P.map((p, k) => { const q = { size: [.07, .045, .07], shape: "ball", colour: PC[k], ends: PC[k], x: 0, z: 0, y: .03, yaw: 0, tilt: 0, at: k * 12 + 2 }; props.push(q); return q; });
  const beans = Array.from({ length: 5 }, () => { const q = { size: [.04, .02, .025], shape: "box", colour: [.9, .86, .74], ends: [.9, .86, .74], x: 0, z: 0, y: -1, yaw: 0, tilt: 0, sx: 0, sz: 0, tx: 0, tz: 0, dot: false }; props.push(q); return q; });
  // (each bean's dot: a speck of black on its top, shown when it lies dot up -- a prop's colour is fixed, so the dot is its own)
  const dots = beans.map(() => { const q = { size: [.016, .006, .016], shape: "box", colour: [.1, .08, .06], ends: [.1, .08, .06], x: 0, z: 0, y: -1, yaw: 0, tilt: 0 }; props.push(q); return q; });
  let cur = 0, phase = "shake", t = 0, moves = 0;
  const place = (q, i) => { const [x, z] = track[((i % track.length) + track.length) % track.length]; q.x = x; q.z = z; };
  pieces.forEach((q) => place(q, q.at));
  return { kind: "patolli", n, size: [4.2, 4.2], goals: null, props, step(dt) {
    t += dt;
    const p = P[cur], hx = p.x * .72, hz = p.z * .72;   // (the hands: over the board's corner in front of the knees)
    for (const q of P) { q.g = q === p && (phase === "shake" || phase === "cast") ? "cast" : "kneel"; q.w = 1; q.run = 0; }
    if (phase === "shake") {   // the beans rattled in the cupped hands
      for (const b of beans) { b.x = hx; b.z = hz; b.y = -1; }
      if (t > 1.1) { phase = "cast"; t = 0;
        for (const b of beans) { b.sx = hx; b.sz = hz; const a = r() * Math.PI * 2, d = .1 + r() * .45; b.tx = Math.cos(a) * d; b.tz = Math.sin(a) * d; b.dot = r() < .5; b.yaw = r() * 6.28; }
        moves = beans.filter((b) => b.dot).length; if (moves === 5) moves = 10; }
    } else if (phase === "cast") {   // thrown: each bean a low arc to where it lands
      const u = Math.min(1, t / .45);
      for (const b of beans) { b.x = b.sx + (b.tx - b.sx) * u; b.z = b.sz + (b.tz - b.sz) * u; b.y = .02 + HY * (1 - u) + .25 * 4 * u * (1 - u); b.yaw += dt * 9 * (1 - u); }
      if (u >= 1) { phase = "count"; t = 0; beans.forEach((b, i) => { if (b.dot) Object.assign(dots[i], { x: b.x, z: b.z, y: b.y + .012, yaw: b.yaw }); }); }
    } else if (phase === "count") {   // lying where they fell: the dots read
      if (t > 1.3) { phase = moves ? "move" : "pass"; t = 0; }
    } else if (phase === "move") {   // the pebble hopped on, square by square
      const q = pieces[cur];
      if (t > .28) { q.at++; moves--; t = 0; place(q, q.at); if (!moves) { phase = "pass"; t = 0; } }
      q.y = .03 + .05 * Math.sin(Math.min(1, t / .28) * Math.PI);
    } else {   // the beans gathered up, the next one's turn
      if (t > .7) { for (const b of [...beans, ...dots]) b.y = -1; cur = (cur + 1) % n; phase = "shake"; t = 0; }
    }
    return { players: P, ball: { x: 0, z: 0, y: -1 }, props };
  } };
}

function gorodki(r) {
  const n = 3, LINE = -7, CITY = 6, HAND = 1.25, P = [], props = [];
  for (let k = 0; k < n; k++) P.push({ k, hx: LINE - 1.4, hz: -1.1 + k * 1.1, x: LINE - 1.4, z: -1.1 + k * 1.1, face: 0, g: "hold", w: 0, run: 0 });
  const PIN = { size: [.2, .055, .055], colour: [.86, .8, .66], ends: [.8, .7, .52] }, BAT = { size: [.8, .055, .055], colour: [.5, .36, .22], ends: [.62, .5, .34] };
  const pins = [], bats = [];
  const setPins = () => { for (let k = 0; k < 5; k++) Object.assign(pins[k], { x: CITY - .8, z: (k - 2) * .3, y: .1, yaw: 0, tilt: Math.PI / 2, vx: 0, vz: 0, vy: 0, st: "set" }); };
  for (let k = 0; k < 5; k++) { const q = { ...PIN }; pins.push(q); props.push(q); }
  for (let k = 0; k < n; k++) { const q = { ...BAT, x: 0, z: 0, y: 0, yaw: 0, tilt: 0, vx: 0, vz: 0, vy: 0, st: "held", spin: 0 }; bats.push(q); props.push(q); }
  for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]])   // (the TOWN: a 2 m square scored in the turf, birch laths at its edges -- props so each sits on the ground under it)
    props.push({ size: [2.04, .045, .06], colour: [.8, .74, .6], ends: [.8, .74, .6], x: CITY + u, z: v, y: .07, yaw: u ? Math.PI / 2 : 0, tilt: 0 });
  setPins();
  let cur = 0, phase = "step", t = 0, score = 0;
  const walkTo = (p, x, z, dt, sp) => {
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
    if (d < .05) { p.run = 0; return true; }
    const s = Math.min(d, sp * dt); p.x += dx / d * s; p.z += dz / d * s; p.face = faceTo(dx, dz); p.run = sp > 2 ? .9 : .45; return false;
  };
  const fly = (q, dt) => {   // (a thrown or struck piece: ballistic, then sliding to rest on the grass)
    q.vy -= G * dt; q.x += q.vx * dt; q.z += q.vz * dt; q.y += q.vy * dt; q.yaw += q.spin * dt;
    if (q.y <= .03) { q.y = .03; q.vy = 0; q.vx *= Math.max(0, 1 - dt * 5); q.vz *= Math.max(0, 1 - dt * 5); q.spin *= Math.max(0, 1 - dt * 6);
      if (Math.hypot(q.vx, q.vz) < .1) q.st = "lie"; }
  };
  return { kind: "gorodki", n, size: [CITY - LINE + 6, 5], goals: null, props, step(dt) {
    t += dt;
    const p = P[cur];
    if (phase === "step") {   // the thrower to the line
      if (walkTo(p, LINE - .3, .4, dt, 1.4) && t > .6) { phase = "aim"; t = 0; }
      p.face = faceTo(1, 0);
    } else if (phase === "aim") {   // the bat drawn back over the shoulder, a step, and away
      p.g = "throw"; p.w = Math.min(1, t * 2); p.face = faceTo(1, 0);
      if (t > 1.1) {
        const b = bats[cur], tu = CITY - .8 + (r() - .3) * 1.2, tz = (r() - .5) * 1.4, sx = p.x + .5, sz = p.z, d = Math.hypot(tu - sx, tz - sz), T = d / 17;
        Object.assign(b, { st: "fly", x: sx, z: sz, y: HAND, vx: (tu - sx) / T, vz: (tz - sz) / T, vy: (.08 - HAND + G * T * T / 2) / T, spin: (r() < .5 ? -1 : 1) * 15, tilt: 0 });
        phase = "fly"; t = 0;
      }
    } else if (phase === "fly") {
      p.w = Math.max(0, 1 - t * 2);
      if (t > 2.2) { p.g = "hold"; phase = "next"; t = 0; }
    } else if (phase === "next") {   // back beside the line; the next one up -- or all out to the town
      if (walkTo(p, p.hx, p.hz, dt, 1.4)) { p.face = faceTo(1, 0); cur++; t = 0; phase = cur < n ? "step" : "fetch"; if (cur >= n) cur = 0; }
    } else if (phase === "fetch") {   // all up to the town: each to his bat, then to the square
      let there = 0;
      P.forEach((q, k) => { const b = bats[k]; if (b.st !== "held") { if (walkTo(q, b.x - .4, b.z, dt, 1.5)) { b.st = "held"; } } else if (walkTo(q, CITY - 1.6, -.8 + k * .8, dt, 1.5)) there++; q.g = "hold"; q.w = .3; });
      if (there === n) { phase = "set"; t = 0; }
    } else if (phase === "set") {   // the pins stood again
      P.forEach((q) => { q.face = faceTo(1, 0); q.g = t < 2 ? "bow" : "hold"; q.w = t < 2 ? Math.sin(Math.PI * t / 2) : .3; });
      if (t > 1) setPins();
      if (t > 2.2) { phase = "home"; t = 0; }
    } else {   // home to the line
      let there = 0; P.forEach((q) => { if (walkTo(q, q.hx, q.hz, dt, 1.5)) { q.face = faceTo(1, 0); there++; } });
      if (there === n) { phase = "step"; t = 0; }
    }
    for (const b of bats) {
      if (b.st === "fly") {
        const was = b.y; fly(b, dt);
        for (const q of pins) if (q.st === "set" && Math.abs(q.z - b.z) < .5 && Math.abs(q.x - b.x) < .35 && b.y < .5) {   // (struck: out it goes)
          Object.assign(q, { st: "fly", vx: 2 + r() * 3, vz: (r() - .5) * 2.4, vy: 1.5 + r() * 2, spin: (r() - .5) * 20, tilt: 0 }); score++;
        }
        if (was > .03 && b.y <= .03) b.vx *= .5;
      } else if (b.st === "held") { const q = P[bats.indexOf(b)]; b.x = q.x + .15; b.z = q.z + .25; b.y = .75; b.tilt = -1.3; b.yaw = 0; }
    }
    for (const q of pins) if (q.st === "fly") fly(q, dt);
    return { players: P, ball: { x: CITY, z: 0, y: -1 }, props, score };
  } };
}
// SKITTLES (2026-12-03: the medieval Kegelspiel -- nine pins, nine-pin bowling's forebear, played on a plank lane
//   beside the inn): nine pins stood in a diamond at the far end of a 12 m lane of boards; three bowlers in turn step
//   to the line, crouch and roll the wooden ball along the boards; a pin it passes close to goes down, and a falling
//   pin may take its neighbour; the pin boy by the pins rolls the ball back down the side, and when all three have
//   bowled he stands the pins up again
function skittles(r) {
  const n = 4, LINE = -6, PINX = 5, SP = .42, BR = .11, P = [], props = [];
  for (let k = 0; k < 3; k++) P.push({ k, hx: LINE - 1.3, hz: -1.4 + k * .9, x: LINE - 1.3, z: -1.4 + k * .9, face: 0, g: "hold", w: 0, run: 0 });
  const boy = { k: 3, hx: PINX + 1.4, hz: 1.2, x: PINX + 1.4, z: 1.2, face: faceTo(-1, 0), g: "hold", w: 0, run: 0 }; P.push(boy);
  // (the lane: boards on sleepers, the kick-plank at its head, the pin bed a square of boards)
  props.push({ size: [12.6, .05, .62], colour: [.62, .48, .32], ends: [.62, .48, .32], x: (LINE + PINX) / 2 + .6, z: 0, y: .025, yaw: 0, tilt: 0, shape: "box" });
  props.push({ size: [.3, .1, .9], colour: [.48, .36, .24], ends: [.48, .36, .24], x: LINE - .1, z: 0, y: .05, yaw: 0, tilt: 0, shape: "box" });
  props.push({ size: [2.1, .06, 2.1], colour: [.58, .45, .3], ends: [.58, .45, .3], x: PINX, z: 0, y: .03, yaw: Math.PI / 4, tilt: 0, shape: "box" });
  const PIN = { size: [.36, .075, .075], colour: [.9, .85, .72], ends: [.72, .2, .14] };   // (turned maple, a red cap)
  const pins = [], spot = [];
  for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) spot.push([PINX + (a + b) * SP * .707, (a - b) * SP * .707]);
  for (let k = 0; k < 9; k++) { const q = { ...PIN }; pins.push(q); props.push(q); }
  const setPins = () => pins.forEach((q, k) => Object.assign(q, { x: spot[k][0], z: spot[k][1], y: .24, yaw: 0, tilt: Math.PI / 2, st: "up", f: 0, dx: 0, dz: 0 }));
  setPins();
  const ball = { x: LINE, y: -1, z: 0, vx: 0, vz: 0 };
  let cur = 0, phase = "step", t = 0, score = 0, rolled = 0;
  const walkTo = (p, x, z, dt, sp) => {
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
    if (d < .05) { p.run = 0; return true; }
    const st = Math.min(d, sp * dt); p.x += dx / d * st; p.z += dz / d * st; p.face = faceTo(dx, dz); p.run = sp > 2 ? .9 : .45; return false;
  };
  const knock = (q, dx, dz) => { if (q.st !== "up") return; q.st = "fall"; q.f = 0; const d = Math.hypot(dx, dz) || 1; q.dx = dx / d; q.dz = dz / d; q.yaw = faceTo(q.dx, q.dz); score++; };
  return { kind: "skittles", n, size: [PINX - LINE + 5, 4.5], goals: null, props, step(dt) {
    t += dt;
    const p = P[cur];
    if (phase === "step") {   // the bowler to the kick-plank
      if (walkTo(p, LINE - .5, -.1, dt, 1.3) && t > .5) { phase = "bowl"; t = 0; }
    } else if (phase === "bowl") {   // a crouch, the arm swung back and through: the ball away along the boards
      p.face = faceTo(1, 0); p.g = "cast"; p.w = Math.min(1, t * 2.5);
      ball.x = p.x + .3; ball.z = p.z - .25; ball.y = .5 - .35 * Math.min(1, t / .9);
      if (t > .9) { Object.assign(ball, { x: LINE + .2, z: -.05, y: BR + .05, vx: 5 + r() * 2, vz: (r() - .5) * .5 }); phase = "roll"; t = 0; }
    } else if (phase === "roll") {
      p.w = Math.max(0, 1 - t * 2);
      ball.vx *= Math.max(0, 1 - dt * .08); ball.x += ball.vx * dt; ball.z = Math.max(-.27, Math.min(.27, ball.z + ball.vz * dt));
      if (ball.x > PINX - 1.2) for (const q of pins) if (q.st === "up" && Math.abs(q.x - ball.x) < .14 && Math.abs(q.z - ball.z) < .2)
        { knock(q, 1, (q.z - ball.z) * 3 + (r() - .5)); ball.vx *= .8; ball.vz += (q.z < ball.z ? 1 : -1) * .3; }
      if (ball.x > PINX + 1.4) { ball.y = -1; phase = "back"; t = 0; p.g = "hold"; }
    } else if (phase === "back") {   // the bowler back to his place; the pin boy rolls the ball back down the side
      walkTo(p, p.hx, p.hz, dt, 1.3);
      boy.g = t < .8 ? "cast" : "hold"; boy.w = t < .8 ? Math.sin(Math.PI * t / .8) : 0; boy.face = faceTo(-1, 0);
      if (t > 3.2) { rolled++; cur = (cur + 1) % 3; t = 0; phase = rolled % 3 === 0 ? "reset" : "step"; }
    } else if (phase === "reset") {   // the pin boy into the bed, stands every pin again, back to his corner
      if (t < 2.6) { walkTo(boy, PINX + .2, .5, dt, 1.2); if (t > 1.6) { boy.g = "bow"; boy.w = Math.sin(Math.PI * (t - 1.6)); } }
      else { if (t < 2.7) setPins(); boy.g = "hold"; if (walkTo(boy, boy.hx, boy.hz, dt, 1.2) && t > 3.4) { boy.face = faceTo(-1, 0); phase = "step"; t = 0; } }
    }
    for (const q of pins) if (q.st === "fall") {   // (over it goes, away from the blow; it may take a neighbour with it)
      q.f = Math.min(1, q.f + dt * 3); const e = q.f * q.f;
      q.tilt = Math.PI / 2 * (1 - e); q.y = .24 - .2 * e; q.x += q.dx * dt * .8; q.z += q.dz * dt * .8;
      if (q.f > .5 && !q.hit) { q.hit = true;
        for (const o of pins) if (o.st === "up" && Math.hypot(o.x - q.x, o.z - q.z) < SP * 1.05 && r() < .3) knock(o, o.x - q.x, o.z - q.z); }
      if (q.f >= 1) { q.st = "down"; q.hit = false; }
    }
    for (const q of pins) if (q.st === "up") q.hit = false;
    for (const q of P) if (q.run && phase !== "step" && q !== p && q !== boy) q.run = 0;
    return { players: P, ball, props, score };
  } };
}
// WRESTLING (2026-12-03: the Ottoman yagli gures, the Indian kushti in its akhara, the Byzantine pale) -- two wrestlers
// in a ring of sand, four looking on: they circle each other, crouched, close and lock (the hands on the neck and
// arms), shove each other back and forth over the ring, until one is thrown -- he goes down bent, the other raises his
// arms, the onlookers clap -- and they walk back to their marks for the next bout
// KABADDI (India, 2026-12-03: the village game, played on bare earth from the Punjab to Tamil Nadu) -- four a side, each
// in its half of a chalked court (12 x 8 m: the midline, the end lines, a baulk line in each half), the defenders
// crouched in a CHAIN. The sides send a RAIDER in turn: he crosses the line on one breath (the chant, "kabaddi,
// kabaddi..."), stalks the chain in and out, reaching for one -- and TAGS him and dashes back over the line (the tagged
// one is out: off to stand past his end line), or the chain closes round him and holds him down (he is out). The raid's
// winners throw their arms up and one of their outs comes back in; a side all out comes back in whole (a lona).
function kabaddi(r) {
  const L = 12, W = 8, N = 4, BAULK = 3.75, P = [], props = [], chalk = [.9, .88, .8];
  for (let s = 0; s < 2; s++) for (let i = 0; i < N; i++) P.push({ s, x: (s ? 1 : -1) * 4.4, z: (i - (N - 1) / 2) * 1.5, hx: 0, hz: 0, face: 0, g: "hold", w: 0, run: 0, out: false });
  // (chalk lines in 1 m pieces, each laid on the ground where it lies -- `fixed`: still, index.html merges them into one mesh)
  const line = (x, z, lx, lz) => { const n = Math.ceil(Math.max(lx, lz));
    for (let k = 0; k < n; k++) { const f = (k + .5) / n - .5; props.push({ size: [lx > lz ? lx / n : lx, .05, lz >= lx ? lz / n : lz], colour: chalk, ends: chalk,
      x: x + (lx > lz ? f * lx : 0), y: 0, z: z + (lz >= lx ? f * lz : 0), yaw: 0, tilt: 0, shape: "box", fixed: true }); } };
  line(0, 0, .08, W); line(-L / 2, 0, .07, W); line(L / 2, 0, .07, W); line(0, -W / 2, L, .07); line(0, W / 2, L, .07); line(-BAULK, 0, .05, W); line(BAULK, 0, .05, W);
  const sideP = (s) => P.filter((p) => p.s === s), active = (s) => sideP(s).filter((p) => !p.out);
  const go = (p, tx, tz, sp, dt) => {
    const dx = tx - p.x, dz = tz - p.z, d = Math.hypot(dx, dz), m = Math.min(d, sp * dt);
    if (d > 1e-3) { p.x += dx / d * m; p.z += dz / d * m; }
    p.run = d > .05 ? Math.min(1.2, sp * .3) : 0; return d;
  };
  const home = (s) => { const A = active(s), sg = s ? 1 : -1; A.forEach((p, k) => { p.hx = sg * 4.4; p.hz = (k - (A.length - 1) / 2) * 1.5; }); };
  const outSpot = (p) => [(p.s ? 1 : -1) * (L / 2 + 1.3), -W / 2 + .6 + sideP(p.s).filter((q) => q.out).indexOf(p) * .9];
  const revive = (s) => { const o = sideP(s).find((p) => p.out); if (o) o.out = false; };
  let att = r() < .5 ? 0 : 1, phase = "reset", t = 0, dur = 2, raider = null, target = null, caught = false, win = -1, raids = 0;
  const rot = [0, 0];
  home(0); home(1);
  return { kind: "kabaddi", n: P.length, size: [L + 4, W + 2], goals: null, props, step(dt) {
    t += dt;
    const def = 1 - att, ds = att ? -1 : 1;   // (the defenders' half: the sign of its x)
    if (phase === "reset") {
      if (t > dur) { const A = active(att); raider = A[rot[att]++ % A.length]; target = null; caught = false; phase = "walk"; t = 0; }
    } else if (phase === "walk") {   // (out to the line and over it)
      if (go(raider, ds * .6, raider.z * .5, 2.6, dt) < .1) { const D = active(def); target = D[Math.floor(r() * D.length)]; phase = "stalk"; t = 0; dur = 3 + r() * 3; }
    } else if (phase === "stalk") {   // (in and out before the chain, sidling toward the one he means to touch)
      go(raider, ds * (2.2 + .8 * Math.sin(t * 1.4)), target.z + Math.sin(t * 2.1) * .6, 2.2, dt);
      if (t > dur) { phase = r() < .6 ? "lunge" : "close"; t = 0; }
    } else if (phase === "lunge") {   // (the touch: a reach and a lunge at him)
      const d = go(raider, target.x - ds * .45, target.z, 4.5, dt);
      if (d < .1 || t > .8) { phase = "dash"; t = 0; caught = r() < .25; }
    } else if (phase === "dash") {   // (back for the line, the chain after him)
      go(raider, -ds * .9, raider.z, 5.5, dt);
      if (caught && (t > .3 || raider.x * ds < .5)) { phase = "hold"; t = 0; }
      else if (raider.x * ds < -.5) { phase = "result"; t = 0; win = att; target.out = true; revive(att); }
    } else if (phase === "close") {   // (the chain closes on him first)
      raider.run = 0;
      if (Math.min(...active(def).map((p) => Math.hypot(p.x - raider.x, p.z - raider.z))) < .8 || t > 2) { phase = "hold"; t = 0; }
    } else if (phase === "hold") {   // (held down: out)
      raider.run = 0;
      if (t > 2) { phase = "result"; t = 0; win = def; raider.out = true; revive(def); }
    } else if (t > 2.5) {   // (the result: the winners' arms up -- then a lona's return, the places, the other side's raid)
      if (!active(0).length || !active(1).length) for (const p of P) p.out = false;
      home(0); home(1); phase = "reset"; t = 0; dur = 2.5; att = def; raids++;
    }
    const raid = phase !== "reset" && phase !== "result", closing = phase === "close" || phase === "hold" || (phase === "dash" && caught);
    if (raid) {
      const p = raider;
      p.face = phase === "walk" || !target ? faceTo(ds, 0) : phase === "dash" && !caught ? faceTo(-ds, 0) : faceTo(target.x - p.x, target.z - p.z);
      p.g = phase === "hold" ? "bow" : phase === "walk" ? "hold" : "grapple"; p.w = phase === "hold" ? Math.min(1, t * 2) : phase === "lunge" ? 1 : .6;
      active(def).forEach((p, k, D) => {   // the chain: back near its end line, edging in as he comes deep, following him along
        let tx, tz, sp;
        if (closing) { const a = k / D.length * Math.PI * 2 + 1; tx = raider.x + Math.cos(a) * .6; tz = raider.z + Math.sin(a) * .6; sp = 4.2; }
        else if (phase === "dash") { tx = raider.x; tz = raider.z; sp = 3.2; }
        else { const near = Math.max(0, 1 - Math.abs(raider.x) / 4.5); tx = ds * (4.6 - near * .9); tz = (k - (D.length - 1) / 2) * 1.4 + raider.z * .35; sp = 1.8; }
        if (tx * ds < .3) tx = ds * .3;   // (never over the line)
        go(p, tx, tz, sp, dt);
        p.face = faceTo(raider.x - p.x, raider.z - p.z); p.g = "grapple"; p.w = phase === "hold" ? 1 : .55;
      });
    }
    for (const p of P) {
      const sg = p.s ? 1 : -1;
      if (p.out && !(p === raider && phase === "hold")) { const [ox, oz] = outSpot(p); go(p, ox, oz, 1.6, dt); p.face = faceTo(-sg, 0); p.g = "hold"; p.w = .3; continue; }
      if (raid && (p === raider || p.s === def)) continue;
      go(p, p.hx, p.hz, 2, dt);   // (the rest at their places: watching the raid; the winners' arms up)
      p.face = raider ? faceTo(raider.x - p.x, raider.z - p.z) : faceTo(-sg, 0);
      const won = phase === "result" && p.s === win; p.g = won ? "raise" : "hold"; p.w = won ? Math.min(1, t * 2) : .3;
    }
    return { players: P, ball: { x: 0, y: 0, z: 0 }, props, raids };
  } };
}
function wrestle(r) {
  const RING = 3.2, P = [];
  for (let k = 0; k < 2; k++) P.push({ k, x: k ? 1.4 : -1.4, z: 0, face: faceTo(k ? -1 : 1, 0), g: "grapple", w: 0, run: 0 });
  for (let k = 0; k < 4; k++) { const a = Math.PI / 4 + k * Math.PI / 2 + (r() - .5) * .3, d = RING + .9 + r() * .4;
    P.push({ k: k + 2, x: Math.cos(a) * d, z: Math.sin(a) * d, hx: Math.cos(a) * d, hz: Math.sin(a) * d, face: 0, g: "hold", w: 0, run: 0 }); }
  let phase = "circle", t = 0, dur = 3, cx = 0, cz = 0, ang = 0, spin = 1, push = 0, pv = 0, win = 0, T = 0, bouts = 0, gap = 2.8;
  return { kind: "wrestle", n: P.length, size: [2 * RING + 3, 2 * RING + 3], goals: null, step(dt) {
    T += dt; t += dt;
    const [a, b] = P;
    if (phase === "circle") {   // (round each other, an arm's length and more apart, feeling for a hold)
      ang += spin * dt * .7; gap += (2.2 - gap) * Math.min(1, dt * 2);
      if (t > dur) { phase = "lock"; t = 0; dur = 3 + r() * 5; }
    } else if (phase === "lock") {   // (locked: the pair shoving each other over the ring, now one way, now the other)
      gap += (.62 - gap) * Math.min(1, dt * 4);
      pv += ((r() - .5) * 6 - pv * 1.5 - push * 1.2) * dt; push += pv * dt;
      cx += Math.cos(ang) * pv * dt; cz += Math.sin(ang) * pv * dt; ang += Math.sin(T * .9) * dt * .3;
      const d = Math.hypot(cx, cz); if (d > RING - 1.4) { cx *= (RING - 1.4) / d; cz *= (RING - 1.4) / d; }
      if (t > dur) { phase = "throw"; t = 0; win = pv > 0 ? 0 : 1; bouts++; }
    } else if (phase === "throw") {   // (the loser sent down: a stagger back and bent double; the winner up, arms high)
      if (t > 3.2) { phase = "back"; t = 0; }
    } else {   // back to the marks
      cx += -cx * Math.min(1, dt * 1.2); cz += -cz * Math.min(1, dt * 1.2); gap += (2.8 - gap) * Math.min(1, dt * 1.2);
      if (t > 2.4) { phase = "circle"; t = 0; dur = 2 + r() * 3; spin = r() < .5 ? -1 : 1; }
    }
    const ux = Math.cos(ang), uz = Math.sin(ang), thrown = phase === "throw", fell = thrown ? Math.min(1, t * 2.5) : 0;
    for (const p of [a, b]) {
      const s = p.k ? 1 : -1, loser = thrown && p.k !== win, off = gap / 2 + (loser ? .9 * fell : 0);
      const nx = cx + ux * s * off, nz = cz + uz * s * off, mv = Math.hypot(nx - p.x, nz - p.z) / Math.max(dt, 1e-3);
      p.x = nx; p.z = nz; p.face = faceTo(-ux * s, -uz * s);
      p.g = thrown ? (loser ? "bow" : "raise") : phase === "back" ? "hold" : "grapple";
      p.w = thrown ? (loser ? fell : Math.min(1, t * 2)) : phase === "lock" ? .85 + .15 * Math.sin(T * 5 + p.k) : phase === "circle" ? .65 : .3;
      p.run = Math.min(.8, mv * .35) + (phase === "circle" ? .3 : 0);
    }
    for (const p of P.slice(2)) {   // the onlookers: turned to the bout, clapping at the throw
      p.face = faceTo(cx - p.x, cz - p.z); p.g = thrown ? "clap" : "hold"; p.w = thrown ? 1 : .4; p.run = 0;
    }
    return { players: P, ball: { x: 0, z: 0, y: .02 }, won: thrown ? win : -1, bouts };
  } };
}
// THE DISCUS (Greece, 2026-12-03: the pentathlon's throw, as the vases and Myron's Discobolus show it) -- four athletes
// take turns from the throwing place at one end: step in, swing the discus back and turn one and a half times, the arm
// whipping round, and let it fly -- 16-26 m on a long low arc; it lands, bounces once and lies; the thrower walks out,
// picks it up and brings it back, and the next steps in. The others stand by in a row, watching it fly.
function discus(r) {
  const n = 4, L = 30, U0 = -L / 2 + 1.5, P = [], HAND = 1.3;
  for (let k = 0; k < n; k++) P.push({ k, hx: U0 - 1.2 + k * .2, hz: 1.8 + k * .85, x: 0, z: 0, face: 0, g: "hold", w: 0, run: 0 });
  for (const p of P) { p.x = p.hx; p.z = p.hz; p.face = faceTo(1, 0); }
  const disc = { x: 0, y: 1, z: 0 };
  let cur = 0, phase = "step", t = 0, D = 20, T = 1, vy = 0, lz = 0, best = 0;
  const walkTo = (p, x, z, dt, sp) => {   // (returns true when there)
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
    if (d < .05) { p.run = 0; return true; }
    const s = Math.min(d, sp * dt); p.x += dx / d * s; p.z += dz / d * s; p.face = faceTo(dx, dz); p.run = sp / 3.3; return false;
  };
  return { kind: "discus", n, size: [L + 2, 9], goals: null, step(dt) {
    t += dt;
    const p = P[cur];
    if (phase === "step") {   // into the throwing place, the discus in hand
      if (walkTo(p, U0, 0, dt, 1.4) && t > .6) { phase = "spin"; t = 0; p.run = 0; }
    } else if (phase === "spin") {   // the turn: from looking back to facing the field, one and a half turns
      const f = Math.min(1, t / 1.5);
      p.face = faceTo(1, 0) + Math.PI + f * f * Math.PI * 3; p.g = "throw"; p.w = Math.min(1, t * 2); p.run = .35;
      if (f >= 1) { phase = "fly"; t = 0; D = 16 + r() * 10; lz = (r() - .5) * 3; T = D / 15; vy = (G * T * T / 2 - HAND) / T; p.face = faceTo(1, 0); }
    } else if (phase === "fly") {
      p.w = Math.max(0, p.w - dt * 2);
      if (t >= T) { phase = "lie"; t = 0; best = Math.max(best, D); }
    } else if (phase === "lie") {   // (a hop and it lies)
      if (t > 1.2) { phase = "fetch"; t = 0; p.g = "hold"; }
    } else if (phase === "fetch") {
      if (walkTo(p, U0 + D - .5, lz, dt, 2.6)) { phase = "back"; t = 0; }
    } else if (phase === "back") {
      if (walkTo(p, p.hx, p.hz, dt, 2.2)) { p.face = faceTo(1, 0); cur = (cur + 1) % n; phase = "step"; t = 0; }
    }
    // the discus: in the hand (swung round in the turn), in flight, lying, carried back
    const hx = (q) => q.x + Math.cos(q.face) * .35, hz = (q) => q.z - Math.sin(q.face) * .35;
    if (phase === "fly") { const f = t / T; disc.x = U0 + D * f; disc.z = lz * f; disc.y = HAND + vy * t - G * t * t / 2; }
    else if (phase === "lie") { const b = Math.max(0, Math.sin(Math.min(1, t / .45) * Math.PI)) * .35; disc.x = U0 + D + Math.min(t, .45) * 2.2; disc.z = lz; disc.y = .03 + b; }
    else if (phase === "fetch") { disc.x = U0 + D + 1; disc.z = lz; disc.y = .03; }
    else { disc.x = hx(p); disc.z = hz(p); disc.y = phase === "spin" ? 1.05 : .9; }
    for (const q of P) if (q !== p) { q.g = "hold"; q.w = 0; q.run = 0; q.face = faceTo(disc.x - q.x, disc.z - q.z); }   // (the others watch the discus)
    return { players: P, ball: disc, best };
  } };
}
function football(r) {
  const L = 18, W = 11, GW = 1.5, PER = 3;   // (a kick-about's pitch; GW: half the goal's width)
  const P = [];
  for (let s = 0; s < 2; s++) for (let k = 0; k < PER; k++) {
    const dir = s ? -1 : 1, keeper = k === 0;
    P.push({ side: s, keeper, base: keeper ? [-dir * (L / 2 - .7), 0] : [-dir * 3.5, k === 1 ? -3.2 : 3.2], x: 0, z: 0, face: faceTo(dir, 0), g: "hold", w: 0, run: 0, cool: 0, speed: 3.3 + r() * .6 });
  }
  const B = { x: 0, y: .11, z: 0, vx: 0, vy: 0, vz: 0 };
  const out = { players: P, ball: B };
  let owner = -1, pause = 1.5, scored = -1, kickoffSide = 0;
  const place = () => { for (const p of P) { p.x = p.base[0]; p.z = p.base[1]; } B.x = B.z = B.vx = B.vz = B.vy = 0; B.y = .11; owner = -1; };
  place();
  const goalX = (side) => (side ? -L / 2 : L / 2);   // (the goal side `side` attacks)
  const kickTo = (x, z, speed, loft = 0) => { const dx = x - B.x, dz = z - B.z, d = Math.hypot(dx, dz) || 1; B.vx = dx / d * speed; B.vz = dz / d * speed; B.vy = loft; };
  const moveTo = (p, x, z, sp, dt) => {
    const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), m = Math.min(d, sp * dt);
    if (d > 1e-3) { p.x += dx / d * m; p.z += dz / d * m; }
    p.run = m / dt;
    return d;
  };
  const turnTo = (p, want, dt) => { const d = Math.atan2(Math.sin(want - p.face), Math.cos(want - p.face)); p.face += d * Math.min(1, dt * 8); };
  return { kind: "football", n: P.length, size: [L + 3, W + 2], goals: [[-L / 2, GW], [L / 2, GW]], step(dt) {
    if (!(dt > 0)) return out;   // (a frame that took no time: nothing moves -- a speed over it would be 0 / 0)
    for (const p of P) { p.cool = Math.max(0, p.cool - dt); p.g = "hold"; }
    if (pause > 0) {   // (after a goal: the scorers' arms up, then all back to their places for the kick-off)
      pause -= dt;
      for (const p of P) {
        const cheer = scored >= 0 && p.side === scored && pause > 1.2;
        p.g = cheer ? "raise" : "hold"; p.w = cheer ? 1 : Math.max(0, p.w - dt * 2);
        if (pause <= 1.2) { moveTo(p, p.base[0], p.base[1], 4, dt); turnTo(p, faceTo(p.side ? -1 : 1, 0), dt); } else p.run = 0;
      }
      if (pause <= 0) { place(); owner = P.findIndex((p) => p.side === kickoffSide && !p.keeper); scored = -1; }
      return out;
    }
    // the ball: at a player's feet, or running on the ground (slowing), or in the air
    if (owner >= 0) {
      const p = P[owner], fx = Math.cos(p.face), fz = -Math.sin(p.face);
      B.x = p.x + fx * .45; B.z = p.z + fz * .45; B.y = .11; B.vx = B.vz = B.vy = 0;
    } else {
      B.x += B.vx * dt; B.z += B.vz * dt;
      if (B.y > .11 || B.vy > 0) { B.vy -= G * dt; B.y += B.vy * dt; if (B.y < .11) { B.y = .11; B.vy = B.vy < -1.5 ? -B.vy * .4 : 0; B.vx *= .8; B.vz *= .8; } }
      else { const s = Math.hypot(B.vx, B.vz), k = Math.max(0, s - dt * 2.2) / (s || 1); B.vx *= k; B.vz *= k; }
      // a goal: over the line between the posts, under the bar
      for (const side of [0, 1]) {
        const gx = goalX(side);
        if ((side ? B.x < gx : B.x > gx) && Math.abs(B.z) < GW && B.y < 2) { scored = side; kickoffSide = 1 - side; pause = 3.2; B.vx *= .2; B.vz *= .2; return out; }
      }
      if (Math.abs(B.x) > L / 2 + .5) { B.x = Math.sign(B.x) * (L / 2 + .5); B.vx = -B.vx * .5; }   // (back off the crowd behind the goal)
      if (Math.abs(B.z) > W / 2) { B.z = Math.sign(B.z) * W / 2; B.vz = -B.vz * .5; }
    }
    const loose = owner < 0, slow = Math.hypot(B.vx, B.vz) < 7 && B.y < .9;
    // who goes for a loose ball: the nearest of each side out on the field (and a keeper, when it is in his box)
    const chaser = [-1, -1];
    if (loose) for (const s of [0, 1]) {
      let best = 1e9;
      for (const [i, p] of P.entries()) if (p.side === s && (!p.keeper || Math.abs(B.x - goalX(1 - s)) < 4 && Math.abs(B.z) < 4)) {
        const d = Math.hypot(p.x - B.x, p.z - B.z); if (d < best) { best = d; chaser[s] = i; } }
    }
    for (const [i, p] of P.entries()) {
      const dir = p.side ? -1 : 1, own = goalX(1 - p.side);
      if (i === owner) {   // on the ball: run at their goal with it, pass when pressed, shoot when near
        const gx = goalX(p.side), tx = p.x + dir * 2, tz = p.z * .8 + Math.sin(p.x * .7 + i) * .5;   // (on at the goal, weaving a little)
        turnTo(p, faceTo(tx - p.x, tz - p.z), dt);
        moveTo(p, tx, tz, p.speed * .85, dt);
        const press = P.some((q) => q.side !== p.side && Math.hypot(q.x - p.x, q.z - p.z) < 1.7);
        if (Math.abs(gx - p.x) < 8) {   // shoot: at a corner of the goal, lofted a little
          p.cool = .8; owner = -1; kickTo(gx + dir * 1, (r() < .5 ? -1 : 1) * GW * (.4 + r() * .6), 13 + r() * 4, 1 + r() * 2);
        } else if (press && r() < dt * 3) {   // pass to the other out on the field, a little ahead of them
          const mate = P.find((q) => q.side === p.side && !q.keeper && q !== p);
          if (mate) { p.cool = .8; owner = -1; const d = Math.hypot(mate.x - p.x, mate.z - p.z); kickTo(mate.x + dir * 1.2, mate.z, Math.min(12, 3 + d * 1.1)); }
        }
        continue;
      }
      if (p.keeper) {   // between the ball and the goal; a ball near him his
        const tz = Math.max(-GW * .9, Math.min(GW * .9, B.z * .35));
        moveTo(p, own + dir * .7, tz, 2.5, dt);
        turnTo(p, faceTo(B.x - p.x, B.z - p.z), dt);
        p.w = Math.min(1, p.w + dt * 2);
        if (owner < 0 && Math.hypot(B.x - p.x, B.z - p.z) < .9 && B.y < 1.8 && p.cool <= 0) {   // (caught: cleared up the field at once)
          owner = -1; p.cool = .8; kickTo(dir * (4 + r() * 6), (r() - .5) * W * .7, 12, 3.5);
        }
      } else if (loose && chaser[p.side] === i) {   // after the loose ball
        moveTo(p, B.x + B.vx * .3, B.z + B.vz * .3, p.speed, dt);
        turnTo(p, faceTo(B.x - p.x, B.z - p.z), dt);
        p.w = Math.max(0, p.w - dt * 2);
      } else if (owner >= 0 && P[owner].side !== p.side && Math.hypot(P[owner].x - p.x, P[owner].z - p.z) < 6) {   // closing down the man on the ball
        const o = P[owner];
        moveTo(p, o.x + Math.cos(o.face) * .6, o.z - Math.sin(o.face) * .6, p.speed * .95, dt);
        turnTo(p, faceTo(o.x - p.x, o.z - p.z), dt);
        if (Math.hypot(o.x - p.x, o.z - p.z) < .75 && p.cool <= 0 && r() < dt * 1.2) { owner = i; o.cool = 1; }   // (a tackle: his now)
      } else {   // in their place, moved up and down the field with the ball
        const bx = Math.max(-L / 2 + 3, Math.min(L / 2 - 3, p.base[0] + B.x * .6 + dir * 2));
        moveTo(p, bx, p.base[1] + B.z * .25, p.speed * .6, dt);
        turnTo(p, faceTo(B.x - p.x, B.z - p.z), dt);
        p.w = Math.max(0, p.w - dt * 2);
      }
      if (loose && slow && p.cool <= 0 && !p.keeper && Math.hypot(B.x - p.x, B.z - p.z) < .55) owner = i;   // (the ball taken)
    }
    for (const p of P) { p.x = Math.max(-L / 2 - .3, Math.min(L / 2 + .3, p.x)); p.z = Math.max(-W / 2, Math.min(W / 2, p.z)); }
    return out;
  } };
}
