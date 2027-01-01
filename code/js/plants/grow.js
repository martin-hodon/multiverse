// THE GROWTH MODEL (2026-11-18): a plant's SKELETON from its species (species.js) and a seed -- the wood as branches
// (polylines with a radius at every point, each knowing its parent), and where its leaves are as TWIG SPRAYS (cards:
// a base on a branch, an axis, a facing, a size), plus a palm's fronds and a ceiba's prickles. No geometry here:
// mesh.js turns a skeleton into triangles, at each level of detail.
//
// How a tree grows, in order:
//   1. THE TRUNK, walked from the ground in segments, leaning a little and bending in slow S-curves. A broad habit
//      forks at `split.at` into leaders (some fork once more); an excurrent one runs its leader to the top.
//   2. THE LEVELS: along every branch its children, spaced over the part of it that is not bare (`start`), turning
//      round it (the spiral or two ranks: `rot`) or in whorls; each leaves at an angle that changes from the
//      parent's base to its tip, is as long as the crown's envelope allows there (`crown.shape`, over the height
//      in the crown) times its own spread, longer on the side the light comes from (`asym`) -- the crown is never
//      round -- and some never grow (`gaps`) or died young (`dead`: bare snags low in the crown).
//   3. EACH BRANCH is walked like the trunk: gravity pulls it down the more it reaches out (`gravity`), its tip
//      turns up toward the light (`photo`), it wanders (`wiggle`), and a gnarled species' shoots now and then
//      turn sharply where a bud died and a side bud took over (`kink`). Nothing grows into the ground.
//   (a FORKING habit -- the dragon blood tree, the Joshua tree -- has no levels: its trunk forks in two (or three)
//   again and again, each fork shorter, up to `fork.depth` times, and every last shoot ends in a ROSETTE of sword
//   leaves: a few crossed cards round its tip -- forkTree below)
//   4. THE DEEPEST LEVEL IS NOT WOOD: its children become the twig sprays -- each card is one twig with its
//      leaves, painted (bake.js), laid where that twig would grow and turned the way it would grow. So every
//      spray sits on a real branch and the crown's leaves follow its structure, clumped at the shoots' ends.
// The radii follow the pipe model loosely: a child is thinner than its parent where it leaves it, and the
// thinner the shorter it is. The whole tree is then scaled to its drawn height.
import { vAdd, vSub, vSc, vDot, vCross, vNorm, vPerp, vRot } from "../base/geom.js";
import { rng } from "../base/rng.js";
import { clamp, lerp } from "../base/num.js";

const D2R = Math.PI / 180, TAU = 2 * Math.PI, UP = [0, 1, 0];
// the crown's envelope: how long a limb grows at height t through the crown (0 its base, 1 its top)
const SHAPES = {
  conical: (t) => 1 - .86 * t,
  spherical: (t) => .25 + .75 * Math.pow(Math.sin(Math.PI * clamp(.06 + .9 * t, 0, 1)), .7),
  hemispherical: (t) => .18 + .82 * Math.pow(Math.cos(t * Math.PI / 2), .55),
  flame: (t) => t < .28 ? .55 + .45 * t / .28 : 1 - .88 * (t - .28) / .72,
  cylindrical: () => 1,
  tapered: (t) => 1 - .5 * t,
  inverse: (t) => .5 + .5 * t,
  umbrella: (t) => t < .62 ? .4 + .6 * t / .62 : 1 - .65 * (t - .62) / .38,
};

// A CLIMBER'S SUPPORT (`climb.support`), part of its asset -- what it grows on, in metres, the plant's foot at the
// origin: its PARTS (boxes { c, s, mat: "wall" | "timber" } -- drawn by the asset manager, not the plant field: in the
// world a building's wall would be the support), the PLANE its stems creep over ({ o, u, v, n, box: [u0, u1, v0, v1] }:
// a point on it is o + u x + v y, n out of it) and the POSTS they twine round ({ x, z, r }, the front ones first)
//   wall     { w, h, t }: a wall's face, the plant on its +z side
//   pergola  { w, d, h }: four posts, two beams along x on them, rafters across; the stems go up the front posts and
//            out over the rafters
//   trellis  { w, h, style, wires, cell }: free-standing, the plant on its +z side, its stems creeping up its face as up a
//            wall's -- style "lattice" (a garden's: two posts, rails top and foot, slats crossed diamond-wise between
//            them, `cell` metres apart -- parts turned in their plane by `rz` radians) or "wire" (a vineyard's: posts
//            every 1.2 m or so, `wires` heights in metres strung between them -- parts of mat "wire")
//   poles    { w, h, strings } (2026-12-21): a hop garden's -- two tall timber poles w apart, a wire between their tops and
//            `strings` strings hung plumb from it to the ground; the stems twine up the strings (none: up the poles)
//            to near the top, their side shoots each in its own upright plane round its string (climber, "poles")
export function supportOf(K) {
  if (K.kind === "trellis") return trellisOf(K);
  if (K.kind === "poles") return polesOf(K);
  if (K.kind === "pergola") {
    const w = K.w ?? 3, d = K.d ?? 1.8, h = K.h ?? 2.4, px = w / 2 - .15, pz = d / 2, nr = Math.max(3, Math.round(w / .45) + 1), parts = [];
    for (const z of [pz, -pz]) for (const x of [-px, px]) parts.push({ c: [x, h / 2, z], s: [.12, h, .12], mat: "timber" });
    for (const z of [pz, -pz]) parts.push({ c: [0, h + .09, z], s: [w + .5, .18, .1], mat: "timber" });
    for (let i = 0; i < nr; i++) parts.push({ c: [-w / 2 + w * i / (nr - 1), h + .24, 0], s: [.07, .12, d + .6], mat: "timber" });
    return { kind: "pergola", w, d, h: h + .3, parts, posts: [[-px, pz], [px, pz], [-px, -pz], [px, -pz]].map(([x, z]) => ({ x, z, r: .065 })),
             plane: { o: [0, h + .3, 0], u: [1, 0, 0], v: [0, 0, 1], n: [0, 1, 0], box: [-w / 2 - .1, w / 2 + .1, -d / 2 - .25, d / 2 + .25] } };
  }
  const w = K.w ?? 3, h = K.h ?? 3, t = K.t ?? .3;
  return { kind: "wall", w, d: t, h, parts: [{ c: [0, h / 2, -t / 2], s: [w, h, t], mat: "wall" }], posts: [],
           plane: { o: [0, 0, 0], u: [1, 0, 0], v: [0, 1, 0], n: [0, 0, 1], box: [-w / 2 + .05, w / 2 - .05, 0, h - .04] } };
}

function polesOf(K) {
  const w = K.w ?? 2.4, h = K.h ?? 5.5, n = K.strings ?? 2, parts = [], posts = [];
  for (const x of [-w / 2, w / 2]) parts.push({ c: [x, h / 2, 0], s: [.11, h, .11], mat: "timber" });
  parts.push({ c: [0, h - .06, 0], s: [w, .012, .012], mat: "wire" });
  for (let i = 0; i < n; i++) { const x = -w / 2 + w * (i + 1) / (n + 1); parts.push({ c: [x, (h - .06) / 2, 0], s: [.008, h - .06, .008], mat: "wire" }); posts.push({ x, z: 0, r: .004 }); }
  if (!n) posts.push(...[-w / 2, w / 2].map((x) => ({ x, z: 0, r: .055 })));
  return { kind: "poles", w, d: .11, h, parts, posts, plane: { o: [0, 0, 0], u: [1, 0, 0], v: [0, 1, 0], n: [0, 0, 1], box: [-w / 2, w / 2, 0, h - .06] } };
}
function trellisOf(K) {
  const w = K.w ?? 2.4, h = K.h ?? 2.2, parts = [], x0 = -w / 2, x1 = w / 2;
  if (K.style === "wire") {
    const n = Math.max(2, Math.round(w / 1.2) + 1), wires = K.wires ?? [.6, 1.0, 1.4, 1.75];
    for (let i = 0; i < n; i++) parts.push({ c: [x0 + w * i / (n - 1), (h + .05) / 2, -.03], s: [.08, h + .05, .08], mat: "timber" });
    for (const y of wires) parts.push({ c: [0, y, -.03], s: [w, .01, .01], mat: "wire" });
    return { kind: "trellis", w, d: .08, h, parts, posts: [], plane: { o: [0, 0, .01], u: [1, 0, 0], v: [0, 1, 0], n: [0, 0, 1], box: [x0 + .05, x1 - .05, 0, h - .04] } };
  }
  const y0 = .25, y1 = h - .06, cell = K.cell ?? .28, t = .022, z = -.03;
  for (const x of [x0, x1]) parts.push({ c: [x, h / 2, z], s: [.07, h, .07], mat: "timber" });
  for (const y of [y0, y1]) parts.push({ c: [0, y, z], s: [w, .05, .045], mat: "timber" });
  // (the slats: lines x -+ y = c across the frame between the posts and the rails, each cut to it)
  const X0 = x0 + .035, X1 = x1 - .035, Y0 = y0 + .025, Y1 = y1 - .025, step = cell * Math.SQRT2;
  for (const sg of [1, -1]) for (let c = (sg > 0 ? X0 - Y1 : X0 + Y0) + step / 2; c < (sg > 0 ? X1 - Y0 : X1 + Y1); c += step) {
    // points (x, y) on the line: y = sg * (x - c)
    const ts = [];
    for (const x of [X0, X1]) { const y = sg * (x - c); if (y >= Y0 - 1e-6 && y <= Y1 + 1e-6) ts.push([x, y]); }
    for (const y of [Y0, Y1]) { const x = c + sg * y; if (x > X0 && x < X1) ts.push([x, y]); }
    if (ts.length < 2) continue;
    ts.sort((a, b) => a[0] - b[0]);
    const [a, b] = [ts[0], ts[ts.length - 1]], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (len < .05) continue;
    parts.push({ c: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + (sg > 0 ? .012 : -.012)], s: [len, .035, t], rz: sg * Math.PI / 4, mat: "timber" });
  }
  return { kind: "trellis", w, d: .07, h, parts, posts: [], plane: { o: [0, 0, .01], u: [1, 0, 0], v: [0, 1, 0], n: [0, 0, 1], box: [x0 + .06, x1 - .06, 0, h - .04] } };
}

export function growPlant(S, seed) {
  const r = rng(seed * 7919 + 13);
  const gauss = () => (r() + r() + r() - 1.5) * 1.15;   // (near enough a unit normal)
  const H = lerp(S.height[0], S.height[1], r());
  const T = S.trunk, C = S.crown ?? {}, L = S.levels ?? [];
  // the deepest level with children is the twigs: the sprays, not wood
  const twigLevel = L.reduce((m, P, i) => (P.n ? i + 1 : m), 0);
  const branches = [], cards = [], knobs = [], fronds = [], bodies = [];
  let support = null;   // (a climber's: grow.js supportOf)
  // the side the tree gets its light from: its crown reaches further that way
  const la = r() * 2 * Math.PI, lightDir = [Math.cos(la), 0, Math.sin(la)];

  // ---- walking a branch: segments from p0 along d0, bending as it goes; returns its points and directions
  function walk(p0, d0, len, segs, P, stiff = 0) {
    const pts = [p0], dirs = [d0];
    let p = p0, d = d0;
    const step = len / segs;
    for (let i = 1; i <= segs; i++) {
      const t = i / segs;
      const out = Math.sqrt(Math.max(0, 1 - d[1] * d[1]));   // (how far it reaches out sideways: gravity bends a level branch most)
      let nd = vAdd(d, [0, -(P.gravity ?? 0) * (1.6 / segs) * (.35 + out) * (1 - stiff), 0]);
      nd = vAdd(nd, [0, (P.photo ?? 0) * (1.6 / segs) * t * (1 - stiff * .5), 0]);
      nd = vAdd(nd, vSc([gauss(), gauss() * .5, gauss()], (P.wiggle ?? 0) * (1 - stiff * .7)));
      if (r() < (P.kink ?? 0)) nd = vRot(nd, vRot(vPerp(nd), nd, r() * 2 * Math.PI), (22 + r() * 18) * D2R);
      d = vNorm(nd);
      if (p[1] + d[1] * step < .4 && d[1] < .15) d = vNorm([d[0], .15 + r() * .2, d[2]]);   // (never into the ground)
      p = vAdd(p, vSc(d, step));
      pts.push(p); dirs.push(d);
    }
    return { pts, dirs };
  }
  // a point and direction a share t along a walked branch
  function along(b, t) {
    const n = b.pts.length - 1, f = clamp(t, 0, 1) * n, i = Math.min(n - 1, Math.floor(f)), u = f - i;
    return { p: vAdd(b.pts[i], vSc(vSub(b.pts[i + 1], b.pts[i]), u)), d: vNorm(vAdd(vSc(b.dirs[i], 1 - u), vSc(b.dirs[i + 1], u))),
             r: lerp(b.rad[i], b.rad[i + 1], u) };
  }
  // a branch's radii: from r0 at its base toward r1 at its tip; `hold` < 1 keeps it thick longer
  const radii = (n, r0, r1, hold = 1) => Array.from({ length: n + 1 }, (_, i) => lerp(r0, r1, Math.pow(i / n, hold)));

  function addBranch(level, parent, tParent, w, rad, typ, extra = {}) {
    const b = { level, parent, tParent, pts: w.pts, dirs: w.dirs, rad, len: 0, typ, ...extra };
    for (let i = 1; i < w.pts.length; i++) b.len += Math.hypot(...vSub(w.pts[i], w.pts[i - 1]));
    branches.push(b);
    return b;
  }

  // ---- the children of branch b (level b.level + 1), or its twig sprays when that level is the twigs'
  function sprout(b) {
    const li = b.level;   // children of a level-0 branch use L[0]
    const P = L[li];
    if (!P || !P.n || b.dead) return;
    const isTwig = li + 1 === twigLevel;
    const crownBase = H * (C.base ?? 0), crownTop = H;
    // how many: the level's count for a branch of its typical length, by its real length
    let count = Math.round(P.n * Math.pow(clamp(b.len / b.typ, .25, 1.8), .85) * (.85 + .3 * r()));
    if (isTwig) count = Math.round(count * (S.twig?.dense ?? 2.2));   // (more than enough: mesh.js keeps what the crown needs)
    const start = b.level === 0 && !b.leader ? Math.max(P.start ?? 0, (crownBase - b.pts[0][1]) / Math.max(1, b.len)) : (P.start ?? 0);
    let phi = r() * 2 * Math.PI;
    const whorl = P.whorl ?? 1;
    for (let k = 0; k < count; k++) {
      const slot = whorl > 1 ? Math.floor(k / whorl) : k, slots = whorl > 1 ? Math.ceil(count / whorl) : count;
      let t = start + (1 - start) * clamp((slot + .5 + (whorl > 1 ? .08 : .35) * gauss()) / slots, 0, .985);
      if (isTwig) t = start + (1 - start) * Math.pow((k + r() * .8) / count, .7);   // (twigs crowd toward the shoot's end)
      const at = along(b, t);
      phi += whorl > 1 ? (k % whorl === 0 ? (P.rot ?? 137.5) * D2R : 2 * Math.PI / whorl) + .25 * gauss() : (P.rot ?? 137.5) * D2R + .2 * gauss();
      const ang = (lerp(P.angle[0], P.angle[1], t) + (P.jitter ?? 0) * gauss()) * D2R;
      const side = vRot(vPerp(at.d), at.d, phi);
      let dir = vNorm(vAdd(vSc(at.d, Math.cos(ang)), vSc(side, Math.sin(ang))));
      // its length: the crown's envelope at its height (limbs of the trunk and the leaders), else by where on its parent
      const yRel = clamp((at.p[1] - crownBase) / Math.max(1, crownTop - crownBase), 0, 1);
      let len = b.level === 0 ? H * (b.leader ? .55 : 1) * P.len * (SHAPES[C.shape] ?? SHAPES.spherical)(yRel)
                              : b.len * P.len * (1 - .45 * t);
      len *= Math.exp((P.lenV ?? .2) * gauss());
      if (b.nodFrom !== undefined && t > b.nodFrom) len *= .4 - .3 * (t - b.nodFrom) / (1 - b.nodFrom);   // (a nodding leader: a thin whip, short sprays)
      const hz = Math.hypot(dir[0], dir[2]) || 1;
      if (li <= 1) len *= 1 + (C.asym ?? 0) * .7 * (dir[0] * lightDir[0] + dir[2] * lightDir[2]) / hz;
      if (isTwig) {
        twigCard(at, dir, b, t);
        continue;
      }
      if (li === 0 && r() < (C.gaps ?? 0)) continue;                 // a limb that never grew: a hole in the crown
      const dead = li === 0 && yRel < .3 && r() < (C.dead ?? 0);     // a bare snag low in the crown
      if (dead) len *= .3 + .25 * r();
      const segs = Math.max(2, Math.round((P.segs ?? 4) * clamp(len / (b.typ * P.len), .5, 1.3)));
      const r0 = Math.min(at.r * .82, at.r * (P.rr ?? .55) * Math.pow(clamp(len / Math.max(.1, b.len), .05, 1), .35));
      const w = walk(vAdd(at.p, vSc(dir, -at.r * .3)), dir, len, segs, P);
      const c = addBranch(li + 1, b, t, w, radii(segs, r0, Math.max(.004, r0 * .22), .9), Math.max(.1, b.typ * P.len), { dead });
      if (P.knobs) for (let j = 0; j < P.knobs; j++) knob(c, .05 + .5 * r());
      sprout(c);
    }
  }

  // ---- a twig spray: a card based at `at` on branch b, growing along `dir`, facing mostly up (or hanging)
  function twigCard(at, dir, b, t) {
    const W = S.twig;
    if (b.dead || t < (W.start ?? 0)) return;
    let ax = dir;
    if (W.hang) ax = vNorm(vAdd(vSc(ax, 1 - W.hang), [0, -W.hang * 1.6, 0]));
    // its face: the plane holding the twig, turned toward the sky by `up` (leaves spread to the light)
    const across = vNorm(vCross(ax, UP)), flat = vNorm(vCross(across, ax));   // (flat: the face of a twig lying level)
    let n = vRot(flat, ax, (r() - .5) * Math.PI * (1.1 - (W.up ?? .5)));   // (up 0: any roll round its axis; 1: flat to the sky)
    if (W.hang) n = vRot(vPerp(ax), ax, r() * 2 * Math.PI);
    const size = lerp(W.size[0], W.size[1], r()) * (b.level >= 2 || twigLevel <= 1 ? 1 : 1.1);
    cards.push({ p: at.p, d: ax, n: vNorm(n), size, level: b.level, shade: r(), flower: r(), on: b, s: t * b.len });
  }

  // ---- a banana's BUNCH (crown.bunch), as BODIES -- tubes { kind, pts, rad }, meshed by mesh.js in their own swatch
  // of the atlas, not painted on a card: a bunch is too big and too solid for one. The stalk leaves the crown's heart,
  // bows out and over and hangs; the HANDS up its hanging part in a spiral, each a crescent of fingers in two rows that
  // leave it level and curve up to the light (the lowest hands smaller); below them the bare rachis, and the purple BUD
  function bunch(top, B) {
    const a = r() * 2 * Math.PI, out = [Math.cos(a), 0, Math.sin(a)], R = B.arc ?? .22, s0 = vAdd(top, [0, -.12, 0]);
    const nh = Math.round(lerp(B.hands[0], B.hands[1], r())), gap = B.gap ?? .11, drop = (B.drop ?? .5) * (.8 + .4 * r());
    const stalk = [], rad = [];
    for (let i = 0; i <= 8; i++) {   // (a half circle: up out of the heart, over, and down)
      const th = i / 8 * Math.PI;
      stalk.push(vAdd(s0, vAdd(vSc(out, R * (1 - Math.cos(th))), [0, R * Math.sin(th) * .8, 0]))); rad.push(.032);
    }
    const hang = stalk[8], lean = vSc(out, .05 + .05 * r());
    const down = (y) => vAdd(hang, vAdd(vSc(lean, y), [0, -y, 0]));   // (the hanging part, y metres below the bow)
    const hangLen = nh * gap + drop;
    for (let y = .1; y <= hangLen + 1e-6; y += .1) { stalk.push(down(y)); rad.push(y < nh * gap ? .028 : .017); }
    bodies.push({ kind: "stalk", pts: stalk, rad });
    const nf = Math.round(lerp(B.fingers[0], B.fingers[1], r()));
    for (let h = 0; h < nh; h++) {
      const y = .06 + h * gap, c = down(y), th0 = h * 2.4 + a, k = 1 - .3 * h / Math.max(1, nh - 1);
      for (let row = 0; row < 2; row++) {
        const n = Math.round(nf / 2) - row;
        for (let i = 0; i < n; i++) {
          const ph = th0 + ((i + .5) / n - .5) * 3.4 + .08 * gauss(), rd = [Math.cos(ph), 0, Math.sin(ph)];
          const kk = k * (.9 + .2 * r()), up = (y2) => [0, y2 * kk, 0], go = (d) => vSc(rd, d * kk);
          const p0 = vAdd(c, vAdd(vSc(rd, .025), [0, row * .035, 0]));
          const p1 = vAdd(p0, vAdd(go(.05), up(-.01))), p2 = vAdd(p1, vAdd(go(.055), up(.04)));
          const p3 = vAdd(p2, vAdd(go(.025), up(.07))), p4 = vAdd(p3, vAdd(go(.002), up(.045)));
          bodies.push({ kind: "finger", pts: [p0, p1, p2, p3, p4], rad: [.007, .016, .019, .016, .006].map((x) => x * (.85 + .15 * kk)) });
        }
      }
    }
    const e = down(hangLen), L = (B.bud ?? .26) * (.85 + .3 * r()), tilt = vSc(out, .15);   // (the bud: a teardrop, hanging)
    const bud = [0, .12, .3, .5, .7, .88, 1].map((t) => vAdd(e, vAdd(vSc(tilt, t * L), [0, -t * L, 0])));
    bodies.push({ kind: "bud", pts: bud, rad: [.018, .042, .052, .05, .04, .022, .003].map((x) => x * L / .26) });
  }

  // ---- a fan palm's SKIRT (`crown.skirt`: { n: [lo, hi] dead fronds, down: metres of trunk it hangs over, len: their
  // length to a live frond's }): the dead leaves kept for years, hanging flat against the trunk under the crown, a
  // shaggy brown thatch -- fronds of their own, painted dry (bake.js: the spray's second column, `dead`). Each is hung
  // by its stalk from high in the crown's foot, so the thatch starts right under the live leaves; the oldest lowest
  function skirt(top, foot, K, shape, rTop) {
    const n = Math.round(lerp(K.n[0], K.n[1], r())), down = Math.min(K.down ?? 3, (top[1] - foot[1]) * .8);
    for (let i = 0; i < n; i++) {
      const a = i * 137.5 * D2R + .3 * gauss(), out = [Math.cos(a), 0, Math.sin(a)];
      const len = lerp(C.len[0], C.len[1], r()) * (K.len ?? .75) * (.85 + .3 * r()), u = Math.pow(i / n, 1.2);
      const y = len * (shape.fan ?? 0) * .7 - .1 - u * Math.max(0, down - len * .8);
      fronds.push({ p: vAdd(vAdd(top, [0, y, 0]), vSc(out, rTop * (1.05 + .25 * u) + .04)), d: vNorm(vAdd(vSc(out, .1 + .1 * r()), [0, -1, 0])), len, droop: .02,
                    width: C.width * (.45 + .2 * r()), ...shape, fold: .6, dead: true });
    }
  }

  // ---- COCONUTS (`crown.nuts`: { n: [lo, hi] a tree, bunches: [lo, hi], len: metres, r: girth to length }): ovoid
  // nuts in bunches round the crown's heart, under the fronds' bases, as BODIES (painted: bake.js paintBodies)
  function nuts(top, K, rTop) {
    const nb = Math.round(lerp((K.bunches ?? [2, 3])[0], (K.bunches ?? [2, 3])[1], r())), n = Math.round(lerp(K.n[0], K.n[1], r()));
    for (let b = 0; b < nb; b++) {
      const a0 = b / nb * TAU + r() * 1.2;
      for (let i = 0; i < Math.round(n / nb); i++) {
        const a = a0 + (r() - .5) * 1.1, out = [Math.cos(a), 0, Math.sin(a)], L = (K.len ?? .28) * (.85 + .25 * r()), R = L * (K.r ?? .42);
        const root = vAdd(top, vAdd(vSc(out, rTop + R * (.7 + .8 * r())), [0, -.25 - .45 * r(), 0]));
        const d = vNorm(vAdd(vSc(out, .5 + .4 * r()), [0, -1, 0]));
        const pts = [0, .1, .28, .5, .72, .9, 1].map((u) => vAdd(root, vSc(d, u * L)));
        bodies.push({ kind: "nut", pts, rad: [.3, .76, .96, 1, .93, .66, .12].map((x) => x * R) });
      }
    }
  }

  // ---- FIDDLEHEADS (`crown.croziers`: a tree fern's young fronds, { n: [lo, hi], len: [lo, hi] metres, r: girth }):
  // rising out of the crown's heart, each a stalk whose tip is rolled up in a coil -- turning outward, over and down,
  // tighter as it goes -- as BODIES (bake.js paintBodies: the stalk's swatch, a furred green)
  function croziers(top, K, rTop) {
    const n = Math.round(lerp(K.n[0], K.n[1], r())), base = r() * TAU;
    for (let i = 0; i < n; i++) {
      const a = base + i / n * TAU + .4 * gauss(), out = [Math.cos(a), 0, Math.sin(a)], L = lerp(K.len[0], K.len[1], r()), R = K.r ?? .02;
      const pts = [], rad = [], lean = .25 + .2 * r();
      for (let u = 0; u <= 1.001; u += .25) { pts.push(vAdd(top, vAdd(vSc(out, rTop * .3 + u * L * lean), [0, u * L - .1, 0]))); rad.push(R * (1.2 - .3 * u)); }
      let p = pts.at(-1), phi = Math.atan2(lean, 1);   // (the coil: from the stalk's own slant, outward, over and down)
      const cr = L * .22, end = phi + 1.7 * Math.PI;
      for (let k = 0; phi < end; k++) {
        const t = (phi - Math.atan2(lean, 1)) / (1.7 * Math.PI), rho = cr * (1 - .7 * t), dphi = .45;
        const d = vAdd(vSc([0, 1, 0], Math.cos(phi)), vSc(out, Math.sin(phi)));
        p = vAdd(p, vSc(d, rho * dphi)); phi += dphi;
        pts.push(p); rad.push(R * (1 + .4 * Math.sin(Math.PI * t)) * (1 - .5 * t * t));
      }
      bodies.push({ kind: "crozier", pts, rad });
    }
  }

  // ---- PODS (`pods`: a cacao's) borne on the old wood -- the trunk and the limbs, not the twigs -- each a ridged
  // spindle, as BODIES: hanging off the bark on a short stalk, swinging out a little ({ n: [lo, hi] a tree, len: [lo,
  // hi] metres, r: its girth to its length, up: to what share of the height, on: share of them on the limbs })
  // ---- a NODDING leader (`trunk.nod` {top: the share of the trunk that bends, angle: degrees it turns by at its tip --
  // a hemlock's, a deodar's): the top of the walked trunk curving over toward one side, more and more toward its tip
  function nod(w, N) {
    const n = w.pts.length - 1, i0 = Math.max(1, Math.round(n * (1 - (N.top ?? .12)))), az = (r() < .5 ? 0 : Math.PI) + (r() - .5) * .5, side = [Math.cos(az), 0, Math.sin(az)];   // (across the model's x: placing turns it anyway)
    w.nodFrom = (i0 - 1) / n;
    for (let i = i0; i <= n; i++) {
      const u = (i - i0 + 1) / (n - i0 + 1), a = (N.angle ?? 70) * D2R * u * u, step = Math.hypot(...vSub(w.pts[i], w.pts[i - 1]));
      const d = vNorm(vAdd(vSc([0, 1, 0], Math.cos(a)), vSc(side, Math.sin(a))));
      w.dirs[i] = d; w.pts[i] = vAdd(w.pts[i - 1], vSc(d, step));
    }
  }
  function pods(P) {
    const n = Math.round(lerp(P.n[0], P.n[1], r())), wood = branches.filter((b) => b.level <= 1 && b.rad[0] > .025);
    for (let i = 0, guard = 0; i < n && guard < n * 6; guard++) {
      const b = r() < (P.on ?? .5) && wood.length > 1 ? wood[1 + Math.floor(r() * (wood.length - 1))] : branches[0], t = .1 + .8 * r(), at = along(b, t);
      if (at.p[1] > H * (P.up ?? .6) || at.p[1] < .3) continue;
      const out = vRot(vPerp(at.d), at.d, r() * TAU), L = lerp(P.len[0], P.len[1], r()), R = L * (P.r ?? .2);
      const root = vAdd(at.p, vSc(out, at.r * .9)), d = vNorm(vAdd([0, -1, 0], vSc(out, .45 + .3 * r())));
      const pts = [0, .06, .2, .4, .6, .8, .93, 1].map((u) => vAdd(root, vAdd(vSc(out, .03 + R * .9 * Math.min(1, u * 4)), vSc(d, .02 + u * L))));
      bodies.push({ kind: "pod", pts, rad: (P.look === "jack" ? [.08, .3, .8, .97, 1, .92, .66, .1] : [.12, .2, .82, 1, .96, .74, .4, .02]).map((x) => x * R), on: b, s: t * b.len });
      i++;
    }
  }

  // ---- KNEES (`trunk.knees`: a bald cypress's): woody cones standing up out of the ground round the trunk, from its
  // roots -- { n: [lo, hi], out: [lo, hi] metres from the trunk's axis, h: [lo, hi] metres tall, r: [lo, hi] their
  // girth at the foot }. Wood of their own (level 1, `root`: never swaying -- mesh.js swayer -- and no perch: `dead`),
  // their feet a little under the ground, leaning and bending a little as they rise to a blunt, swollen tip. (The same
  // would make a mangrove's or a kapok's surface roots, given a curve.)
  function knees(trunk, K) {
    const rr = (x) => lerp(x[0], x[1], r()), n = Math.round(rr(K.n)), base = r() * TAU;
    for (let i = 0; i < n; i++) {
      const a = base + i / n * TAU + .5 * gauss(), out = rBase + rr(K.out), h = rr(K.h), R = rr(K.r);
      const tilt = vNorm([Math.cos(a) * .12 + .06 * gauss(), 1, Math.sin(a) * .12 + .06 * gauss()]);
      const w = walk([Math.cos(a) * out, -.15, Math.sin(a) * out], tilt, h + .15, 4, { wiggle: .08 });
      addBranch(1, trunk, 0, w, [R * 1.3, R, R * .82, R * .7, R * .42], h, { dead: true, root: true });   // (a rounded top: mesh.js closes it a little beyond)
    }
  }

  // ---- a ceiba's prickle on branch b at share t: a stout cone out of the bark, sloping up
  function knob(b, t) {
    const at = along(b, t), out = vRot(vPerp(at.d), at.d, r() * 2 * Math.PI);
    const d = vNorm(vAdd(out, vSc(at.d, .35 + .2 * r())));
    const len = (T.knobs?.len ?? .06) * (.6 + .8 * r()) * clamp(at.r / .2, .45, 1.2);
    knobs.push({ p: vAdd(at.p, vSc(out, at.r * .96)), axis: at.p, trunk: !b.parent, d, len, r: len * (.6 + .25 * r()) });
  }

  // ---- 1. THE TRUNK (or a shrub's stems)
  const lean = (T.lean ?? 0) * D2R * Math.sqrt(r()), la2 = r() * 2 * Math.PI;
  const d0 = vNorm([Math.sin(lean) * Math.cos(la2), Math.cos(lean), Math.sin(lean) * Math.sin(la2)]);
  // (gnarl 0..1: a contorted trunk and leaders -- an old olive's, a yew's -- wandering and kinking as they go)
  const gnarl = T.gnarl ?? 0;
  const trunkP = { gravity: 0, photo: .25, wiggle: .02 + .03 * (T.sway ?? .3) + .1 * gnarl, kink: .1 * gnarl };
  const rBase = (T.r ?? .02) * H;
  // the trunk's girth along it: tapering, a ceiba's bulge, held toward a broad tree's fork
  const trunkRad = (n, len, r1) => Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    let rr = lerp(rBase, r1, Math.pow(t, T.taper ?? .8));
    if (T.bulge) rr *= 1 + T.bulge.a * Math.exp(-(((t - T.bulge.at) / .28) ** 2));
    return rr;
  });
  if (S.habit === "shrub") {
    const ns = Math.round(lerp(T.stems[0], T.stems[1], r()));
    for (let i = 0; i < ns; i++) {
      const a = i / ns * 2 * Math.PI + r() * .9, tilt = (T.spread ?? 25) * D2R * (.4 + .9 * r());
      const d = vNorm([Math.sin(tilt) * Math.cos(a), Math.cos(tilt), Math.sin(tilt) * Math.sin(a)]);
      const len = H * (.75 + .3 * r()), segs = 4, r0 = rBase * (.7 + .5 * r());
      const w = walk([Math.cos(a) * .06, 0, Math.sin(a) * .06], d, len, segs, { gravity: .1, photo: .15, wiggle: .08 });
      sprout(addBranch(0, null, 0, w, radii(segs, r0, r0 * .3, .9), H, { leader: true }));
    }
  } else if (S.habit === "palm") {
    const segs = 10, len = H * .96;
    const w = walk([0, 0, 0], d0, len, segs, { gravity: -.05, photo: .35, wiggle: .025 + .03 * T.sway }, 0);
    addBranch(0, null, 0, w, trunkRad(segs, len, rBase * (1 - (T.taper ?? .2))), len);
    const top = w.pts[segs], nf = Math.round(lerp(C.fronds[0], C.fronds[1], r())), [lo, hi] = C.rise ?? [-35, 72];
    const shape = { fan: C.fan ?? 0, fold: C.fold ?? .35 }, rTop = trunkRad(segs, len, rBase * (1 - (T.taper ?? .2)))[segs];
    const crownAt = (top, rTop, nf, k = 1) => {
      for (let i = 0; i < nf; i++) {   // the fronds, oldest (lowest, hanging) to youngest (standing up in the heart), from round the trunk's rim
        const age = i / (nf - 1), a = i * 137.5 * D2R + .2 * gauss();
        const rise = lerp(lo, hi, Math.pow(1 - age, .8)) * D2R + .1 * gauss();
        fronds.push({ p: vAdd(top, [Math.cos(a) * rTop * .7, -.25 * age, Math.sin(a) * rTop * .7]), d: vNorm([Math.cos(a) * Math.cos(rise), Math.sin(rise), Math.sin(a) * Math.cos(rise)]),
                      len: lerp(C.len[0], C.len[1], r()) * (1 - .35 * (1 - age) * (1 - age)) * k, droop: (C.droop ?? 1) * (.35 + .5 * age + .15 * r()),
                      width: C.width * (.85 + .3 * r()) * k, ...shape });
      }
    };
    crownAt(top, rTop, nf);
    if (C.skirt) skirt(top, w.pts[0], C.skirt, shape, rTop);
    if (C.bunch) bunch(top, C.bunch);
    if (C.nuts) nuts(top, C.nuts, rTop);
    if (C.croziers) croziers(top, C.croziers, rTop);
    if (C.cone) {   // (a cycad's: one great upright cone in the crown's heart, as a BODY -- { len, r: girth to length }; every variant has its
      // bodies or none: render.js draws a kind's parts alike)
      const L = C.cone.len * (.85 + .3 * r()), R = L * (C.cone.r ?? .3), d = vNorm([.08 * gauss(), 1, .08 * gauss()]);
      bodies.push({ kind: "cone", pts: [0, .08, .25, .45, .65, .82, .94, 1].map((u) => vAdd(top, vSc(d, u * L - .1))), rad: [.55, .85, 1, .98, .88, .68, .4, .05].map((x) => x * R) });
    }
    // (a CLUMP -- `trunk.clump` { n: [lo, hi] more stems, h: [lo, hi] their height to the first's, out: metres from it,
    //  lean: degrees outward, fronds: their crowns' share of the first's }: a dwarf fan palm's suckering stems, 2026-12-21)
    if (T.clump) {
      const K = T.clump, rr = (x) => lerp(x[0], x[1], r()), n = Math.round(rr(K.n)), base = r() * TAU;
      for (let k = 0; k < n; k++) {
        const a = base + k / n * TAU + .5 * gauss(), out = [Math.cos(a), 0, Math.sin(a)], hk = rr(K.h ?? [.3, .8]);
        const tilt = (K.lean ?? 15) * D2R * (.5 + .8 * r()), dk = vNorm(vAdd(vSc(out, Math.sin(tilt)), [0, Math.cos(tilt), 0]));
        const lenK = len * hk, segsK = Math.max(3, Math.round(segs * hk)), r1 = rBase * (1 - (T.taper ?? .2));
        const wk = walk(vSc(out, (K.out ?? .3) * (.6 + .6 * r())), dk, lenK, segsK, { gravity: -.05, photo: .35, wiggle: .025 + .03 * T.sway }, 0);
        const radK = trunkRad(segsK, lenK, r1).map((x) => x * (.75 + .15 * hk));
        addBranch(0, null, 0, wk, radK, lenK);
        crownAt(wk.pts[segsK], radK[segsK], Math.max(5, Math.round(nf * (K.fronds ?? .8))), .8 + .2 * hk);
      }
    }
  } else if (S.habit === "forking") {
    forkTree();
  } else if (S.habit === "column") {
    columnCactus();
  } else if (S.habit === "pads") {
    padPlant();
  } else if (S.habit === "climber") {
    climber();
  } else {
    const split = S.habit !== "excurrent" && T.split;
    const hTrunk = split ? H * clamp(split.at + .06 * gauss(), .15, .7) : H * .985;
    const segs = Math.max(6, Math.round(hTrunk / 1.6));
    const w = walk([0, 0, 0], d0, hTrunk, segs, trunkP, .6 * (1 - gnarl));
    if (T.nod) nod(w, T.nod);
    const rTop = split ? rBase * (.7 - .15 * r()) : Math.max(.01, rBase * .06);
    const trunk = addBranch(0, null, 0, w, trunkRad(segs, hTrunk, rTop), H);
    if (w.nodFrom !== undefined) trunk.nodFrom = w.nodFrom;
    sprout(trunk);
    if (T.knobs) for (let j = 0; j < T.knobs.n; j++) knob(trunk, .04 + Math.pow(r(), 1.4) * (T.knobs.up - .04));
    if (T.knees) knees(trunk, T.knees);
    if (split) {   // the leaders
      const lead = (from, dir, len, rad, depth) => {
        const segsL = Math.max(4, Math.round(len / 1.5));
        const wl = walk(from, dir, len, segsL, { gravity: .02, photo: .3, wiggle: .05 + .1 * gnarl, kink: .06 + .14 * gnarl });
        const b = addBranch(0, trunk, 1, wl, radii(segsL, rad, Math.max(.01, rad * .1), .8), len * 1.6, { leader: true });
        if (T.knobs) for (let j = 0; j < 6; j++) knob(b, r() * .5);
        if (depth === 0 && r() < (split.again ?? 0)) {   // a leader forking once more, part way up
          const tf = .3 + .25 * r(), at = along(b, tf), k = 2;
          b.pts.length = b.dirs.length = b.rad.length = Math.max(2, Math.round(tf * segsL) + 1);
          b.len *= tf;
          const base = r() * 2 * Math.PI;
          for (let j = 0; j < k; j++) {
            const side = vRot(vPerp(at.d), at.d, base + j * Math.PI + .3 * gauss());
            const nd = vNorm(vAdd(vSc(at.d, Math.cos(split.angle * .8 * D2R)), vSc(side, Math.sin(split.angle * .8 * D2R))));
            lead(b.pts[b.pts.length - 1], nd, len * (1 - tf) * (.85 + .25 * r()), b.rad[b.rad.length - 1] * .8, 1);
          }
        }
        sprout(b);
      };
      const n = Math.round(lerp(split.n[0], split.n[1], r())), base = r() * 2 * Math.PI, top = w.pts[segs], td = w.dirs[segs];
      for (let i = 0; i < n; i++) {
        const ang = (split.angle + 10 * gauss()) * D2R, side = vRot(vPerp(td), td, base + i / n * 2 * Math.PI + .35 * gauss());
        const nd = vNorm(vAdd(vSc(td, Math.cos(ang)), vSc(side, Math.sin(ang))));
        lead(top, nd, (H - hTrunk) * (.8 + .25 * r()), rTop * Math.pow(1 / n, .45) * (.9 + .2 * r()), 0);
      }
    }
  }

  // ---- a FORKING tree: the trunk to `trunk.split.at`, then forks of forks (fork { depth: [lo, hi] times, n: 2, three:
  // share forking in three, angle: degrees each side of the parent, len: the first forks' length as a share of the
  // height, ratio: each fork's length to its parent's, lenV: spread, stop: chance a shoot stops forking early (a
  // Joshua tree's uneven arms), gravity / photo / wiggle as a level's }), every last shoot ending in a rosette
  function forkTree() {
    const F = S.fork, hTrunk = H * clamp((T.split?.at ?? .4) + .05 * gauss(), .15, .8), segs = Math.max(4, Math.round(hTrunk / 1.2));
    const w = walk([0, 0, 0], d0, hTrunk, segs, trunkP, .6 * (1 - gnarl));
    const rTop = rBase * (.75 - .1 * r());
    const trunk = addBranch(0, null, 0, w, trunkRad(segs, hTrunk, rTop), H);
    const depth = Math.round(lerp(F.depth[0], F.depth[1], r())), P = { gravity: F.gravity ?? 0, photo: F.photo ?? .3, wiggle: F.wiggle ?? .04, kink: F.kink ?? 0 };
    const fork = (b, d, len, rad) => {
      const end = b.pts.length - 1, at = { p: b.pts[end], d: b.dirs[end] }, k = r() < (F.three ?? 0) ? 3 : 2, base = r() * TAU;
      for (let j = 0; j < k; j++) {
        const ang = ((F.angle ?? 30) + 8 * gauss()) * D2R, side = vRot(vPerp(at.d), at.d, base + j / k * TAU + .3 * gauss());
        const dir = vNorm(vAdd(vSc(at.d, Math.cos(ang)), vSc(side, Math.sin(ang))));
        const l = len * Math.exp((F.lenV ?? .12) * gauss()), sg = Math.max(2, Math.round(l / .7));
        const r0 = rad * Math.pow(1 / k, .5) * (.92 + .16 * r());
        // (all level 1: a forking tree's arms are thick to their ends -- the far levels keep them by their girth, so the
        // rosettes never float free of their wood)
        // (from its parent's end girth, swelling the fork as a real one does, down to its own soon after)
        const c = addBranch(1, b, 1, walk(at.p, dir, l, sg, P), radii(sg, Math.max(r0, b.rad[b.rad.length - 1] * .9), r0 * .8, .35), l);
        if (d < depth && !(d >= 2 && r() < (F.stop ?? 0))) fork(c, d + 1, l * (F.ratio ?? .8), r0 * .8);
        else { rosette(c); tips.push(c); }
      }
    };
    const tips = [];
    fork(trunk, 1, H * (F.len ?? .2), rTop);
    if (F.panicle) panicles(tips, F.panicle);
  }
  // ---- PANICLES (`fork.panicle`: a yucca's -- { n: [lo, hi] a tree (one at least: a kind's variants all have bodies),
  // len: [lo, hi] metres, r: the head's girth to its length, stalk: share of it bare }): a stout stalk out of the highest
  // rosettes, standing up above the leaves, and a tall head of bells on it, broadest low and lumpy with its side
  // branches, each a short spur of its own -- BODIES (bake.js paintBodies: the head's swatch, cream bells)
  function panicles(tips, K) {
    const n = Math.max(1, Math.round(lerp(K.n[0], K.n[1], r()))), top = [...tips].sort((a, b) => b.pts.at(-1)[1] - a.pts.at(-1)[1]);
    for (let i = 0; i < Math.min(n, top.length); i++) {
      const b = top[i], p0 = b.pts.at(-1), L = lerp(K.len[0], K.len[1], r()), R = L * (K.r ?? .14), st = K.stalk ?? .35;
      const d = vNorm(vAdd(vSc(b.dirs.at(-1), .3), [.06 * gauss(), 1, .06 * gauss()])), at = (u) => vAdd(p0, vSc(d, u * L));
      const head = [st, st + .05, st + .15, st + .27, st + .4, st + .52, st + .64, st + .76, st + .88, 1].map((u) => Math.min(1, u));
      bodies.push({ kind: "stalk", pts: [0, .3, .6, 1].map((u) => at(u * st)), rad: [.05, .04, .035, .03].map((x) => x * L / 1.5), on: b, s: b.len });
      bodies.push({ kind: "panicle", pts: head.map(at), rad: head.map((u, j) => { const v = (u - st) / (1 - st); return R * (j === 0 ? .2 : Math.pow(1 - v, .7) * (j % 2 ? .55 : .36)) + .01; }), on: b, s: b.len });
      for (let j = 0, m = 7; j < m; j++) {   // (the side branches: spurs out from the head's lower two thirds, arching up, longest low)
        const u = st + (1 - st) * (.05 + .6 * j / m), a = j * 2.4 + r(), side = vRot(vPerp(d), d, a), q0 = at(u);
        const l = R * 3.2 * (1 - .55 * j / m), p1 = vAdd(q0, vSc(vNorm(vAdd(vSc(side, 1), vSc(d, .35))), l * .5)), p2 = vAdd(p1, vSc(vNorm(vAdd(vSc(side, .5), vSc(d, .9))), l * .55));
        bodies.push({ kind: "panicle", pts: [q0, vAdd(q0, vSc(vSub(p1, q0), .5)), p1, vAdd(p1, vSc(vSub(p2, p1), .5)), p2], rad: [.25, .6, .7, .55, .15].map((x) => x * R * .38), on: b, s: b.len });
      }
    }
  }
  // ---- a COLUMN cactus (the saguaro): one ribbed column, rounded at the top, and `arms` { n: [lo, hi], at: [lo, hi]
  // share of the height they leave from, out: [lo, hi] metres level before they turn, up: [lo, hi] share of the height
  // they then rise, r: [lo, hi] girth as a share of the trunk's there, droop: share that dip before turning up }. The
  // points are dense round an arm's elbow and its dome (mesh.js rings a column at its points); a `rosette` crowns
  // every top (its flowers and fruit)
  function columnCactus() {
    const A = S.arms ?? {}, rr = (x) => lerp(x[0], x[1], r());
    const dome = (pts, dirs, rad) => {   // (the rounded top: rings closing over the last one)
      const p = pts[pts.length - 1], d = dirs[dirs.length - 1], R = rad[rad.length - 1];
      for (const a of [30, 55, 75]) { pts.push(vAdd(p, vSc(d, R * Math.sin(a * D2R) * .85))); dirs.push(d); rad.push(R * Math.cos(a * D2R)); }
    };
    const segs = Math.max(8, Math.round(H / .5));
    const w = walk([0, 0, 0], d0, H * .97, segs, { gravity: 0, photo: .6, wiggle: .008 }, .8);
    const rad = radii(segs, rBase, rBase * (1 - (T.taper ?? .25)), 1.6);
    dome(w.pts, w.dirs, rad);
    const trunk = addBranch(0, null, 0, w, rad, H), all = [trunk];
    const n = Math.round(lerp((A.n ?? [0, 3])[0], (A.n ?? [0, 3])[1], Math.pow(r(), .8))), base = r() * TAU;
    for (let i = 0; i < n; i++) {
      const t = rr(A.at ?? [.3, .6]), at = along(trunk, t), ra = at.r * rr(A.r ?? [.6, .8]);
      const az = base + i / n * TAU + .5 * gauss(), out = [Math.cos(az), 0, Math.sin(az)];
      const tilt = (r() < (A.droop ?? 0) ? -15 - 15 * r() : 5 + 15 * r()) * D2R;   // (leaving level, a little up -- or dipping)
      const bend = ra * 1.4 + .15, run = at.r * .7 + rr(A.out ?? [.3, .6]);
      const rise = clamp(H * rr(A.up ?? [.2, .4]), .4, H * (.88 - .1 * r()) - at.p[1] - bend);   // (an arm stays below the top)
      const pts = [], dirs = [], rads = [];
      let p = vAdd(at.p, vSc(out, at.r * .2)), d = vNorm(vAdd(vSc(out, Math.cos(tilt)), [0, Math.sin(tilt), 0]));
      const push = (s) => { pts.push(p); dirs.push(d); rads.push(ra * (.8 + .2 * clamp(s / (ra * 2.5), 0, 1))); };   // (pinched where it joins)
      let s = 0;
      for (const step of Array(Math.ceil(run / .15)).fill(run / Math.ceil(run / .15))) { push(s); p = vAdd(p, vSc(d, step)); s += step; }
      const turn = Math.PI / 2 - tilt + .08 * gauss(), arcN = Math.max(4, Math.round(turn * bend / .1));   // (the elbow)
      for (let k = 0; k < arcN; k++) {
        push(s);
        const a = tilt + turn * (k + 1) / arcN;
        d = vNorm(vAdd(vSc(out, Math.cos(a)), [0, Math.sin(a), 0]));
        p = vAdd(p, vSc(d, turn * bend / arcN)); s += turn * bend / arcN;
      }
      const upN = Math.max(2, Math.round(rise / .5));
      for (let k = 0; k < upN; k++) { push(s); p = vAdd(p, vSc(d, rise / upN)); s += rise / upN; }
      push(s);
      dome(pts, dirs, rads);
      const arm = addBranch(1, trunk, t, { pts, dirs }, rads, rise);
      all.push(arm); rosette(arm);
    }
    rosette(trunk);
    if (S.twig.hair) for (const b of all) hair(b, S.twig.hair);
  }
  // ---- HAIR down a column (`twig.hair` { step: metres between rings, n: cards a ring, size: [lo, hi] metres, off: their
  // distance out as a share of the column's girth, bald: the share of the height below which it thins out }: an old man
  // cactus's -- 2026-12-21): rings of the twig's cards hung round the column, each one's top at its ring and the hair
  // painted hanging from it (bake.js oldman), its foot a little out from the column, so the hair hides the green and
  // softens the outline. They never flower, nor fruit: the shader's fruit test (render.js: fract(tone.z * 7.31 +
  // tone.y * 3.17) < the share bearing) kept false by shades chosen where it lands at .4 or more
  function hair(b, Hh) {
    const step = Hh.step ?? .3, n = Hh.n ?? 7, bald = Hh.bald ?? 0, up = [0, 1, 0];
    for (let s = b.len - step * .4, k = 0; s > .05; s -= step * (.85 + .3 * r()), k++) {
      const t = s / b.len, ph = r() * TAU;
      if (bald && t < bald && r() > .25 + .75 * t / bald) continue;
      for (let i = 0; i < n; i++) {   // (each card's top a little up or down its ring: no ledge round the column)
        const at = along(b, clamp(t + (r() - .5) * step * .9 / b.len, 0, 1)), o = vRot(vPerp(at.d), at.d, ph + (i + .3 * (r() - .5)) / n * TAU), size = lerp(Hh.size[0], Hh.size[1], r());
        const ax = vNorm(vAdd(vSc(up, .7), vSc(at.d, .3))), top = vAdd(at.p, vSc(o, at.r * (Hh.off ?? .85)));
        const shade = [.03, .35, .66][Math.floor(r() * 3)] + .16 * r();
        cards.push({ p: vSub(top, vSc(ax, size * .92)), d: vNorm(vSub(ax, vSc(o, .14))), n: o, size, level: b.level, shade, flower: 1, on: b, s });
      }
    }
  }
  // ---- a PAD cactus (the prickly pear): a short woody stem (`trunk.stem` metres), on it `pads.first` flat pads, each
  // growing `kids` more from its upper rim, `depth` deep, each `shrink` the size of its parent, turned off its axis by
  // up to `spread` degrees and leaning up by `rise`. A pad is a card that is never turned to the eye (`flat`: mesh.js)
  // -- on the stem, so it sways as stiffly as the stem does
  function padPlant() {
    const P = S.pads, rr = (x) => lerp(x[0], x[1], r()), ri = (x) => Math.round(rr(x));
    const sl = T.stem ?? .25, w = walk([0, 0, 0], d0, sl, 2, { wiggle: .05 });
    const stem = addBranch(0, null, 0, w, radii(2, rBase, rBase * (1 - (T.taper ?? .3))), H);
    const depth = ri(P.depth), top = w.pts[2];
    const pad = (p, d, size, k) => {
      const n = vRot(vPerp(d), d, r() * TAU), side = vNorm(vCross(d, n));
      cards.push({ p, d, n, size, level: 1, shade: r(), flower: r(), on: stem, s: sl, flat: true });
      if (k >= depth) return;
      const kids = ri(P.kids) - (k > 1 && r() < .3 ? 1 : 0);
      for (let j = 0; j < kids; j++) {   // (on the upper rim: the painted pad -- bake.js opuntia -- is an oval .36 long a side of its middle, .23 wide)
        const phi = ((kids > 1 ? j / (kids - 1) - .5 : 0) * 1.6 + .35 * gauss()), c = vAdd(p, vSc(d, size * .38));
        const q = vAdd(c, vAdd(vSc(d, size * .34 * Math.cos(phi)), vSc(side, size * .21 * Math.sin(phi))));
        const turn = vNorm(vAdd(vSc(d, Math.cos(phi * .7)), vSc(side, Math.sin(phi * .7))));
        const nd = vNorm(vAdd(vRot(turn, vPerp(turn), (P.spread ?? 35) * D2R * .4 * gauss()), [0, P.rise ?? .3, 0]));
        pad(q, nd, size * (P.shrink ?? .9) * (.9 + .2 * r()), k + 1);
      }
    };
    const nf = ri(P.first), base = r() * TAU;
    for (let i = 0; i < nf; i++) {
      const a = base + i / nf * TAU + .4 * gauss(), tilt = (15 + 35 * r()) * D2R;
      pad(vAdd(top, [0, -.03, 0]), vNorm([Math.sin(tilt) * Math.cos(a), Math.cos(tilt), Math.sin(tilt) * Math.sin(a)]), rr(P.size), 1);
    }
  }
  // ---- a CLIMBER (habit "climber": ivy, wisteria -- 2026-12-21): its stems grown over its SUPPORT, which is part of
  // the asset (`climb.support`: supportOf below), pressed onto the support's SURFACE -- a plane with a frame { o, u, v,
  // n, box } (v its up: a wall's up; on a roof nothing is up) -- and twined round its POSTS (a pergola's). Its `levels`
  // are a tree's read in the surface's plane: `angle` turns a child off its parent in the plane, to either side in
  // turn; `photo` turns a stem toward the plane's up, `gravity` away; a stem meeting the surface's edge turns back
  // along it (creep). The deepest level is the cards, as a tree's (climbCard): laid on the surface facing out, held
  // off it by `climb.lift`, or hanging from it (`twig.hang`, a share: wisteria's racemes)
  function climber() {
    const K = S.climb, sup = support = supportOf(K.support), rr = (x) => lerp(x[0], x[1], r());
    const roots = Math.max(1, Math.round(rr(K.roots ?? [1, 1])));
    for (let i = 0; i < roots; i++) {
      const ns = Math.max(1, Math.round(rr(K.stems ?? [2, 3])));
      if (sup.kind === "poles") {   // TWINING up a hop garden's string (2026-12-21) to near the top -- its side shoots and
        // cards in an upright plane of their own round it (each stem its own: they face every way), the plane `climb.across` metres wide
        const post = sup.posts[i % sup.posts.length], pitch = K.pitch ?? .6, sign = K.twine ?? 1, half = (K.across ?? .9) / 2;
        for (let j = 0; j < ns; j++) {
          const r0 = rBase * (.75 + .4 * r()), R = post.r + r0 * .9, ph = j / ns * TAU + .4 * gauss(), top = sup.h * (.84 + .12 * r()), yaw = r() * TAU;
          const u = [Math.cos(yaw), 0, -Math.sin(yaw)], nn = [Math.sin(yaw), 0, Math.cos(yaw)], off = post.r + r0 * 2;
          const F = { o: [post.x + nn[0] * off, 0, post.z + nn[2] * off], u, v: [0, 1, 0], n: nn, box: [-half, half, 0, sup.h - .1] };
          const pts = [], q = [], as = [];
          for (let k = 0, y = 0; y < top; k++, y = k * pitch / 8) { const a = ph + sign * TAU * y / pitch; pts.push([post.x + Math.cos(a) * R, y, post.z + Math.sin(a) * R]); q.push([0, y]); as.push(0); }
          const n = pts.length - 1, dirs = pts.map((_, k) => vNorm(vSub(pts[Math.min(n, k + 1)], pts[Math.max(0, k - 1)])));
          sproutPlane(addBranch(0, null, 0, { pts, dirs }, radii(n, r0, r0 * .4, .7), H, { plane: { F, q, a: as, i0: 0 } }));
        }
      } else if (sup.posts.length) {   // TWINING up a post (the front ones first), then out over the roof from its top
        const post = sup.posts[i % sup.posts.length], F = sup.plane, top = F.o[1], pitch = K.pitch ?? .7, sign = K.twine ?? 1;
        for (let j = 0; j < ns; j++) {
          const r0 = rBase * (.75 + .4 * r()), R = post.r + r0 * .9, ph = j / ns * TAU + .4 * gauss(), pts = [];
          for (let k = 0, y = -.1; y < top; k++, y = -.1 + k * pitch / 16) { const a = ph + sign * TAU * y / pitch; pts.push([post.x + Math.cos(a) * R, y, post.z + Math.sin(a) * R]); }
          const len = H * (.8 + .4 * r()), segs = Math.max(4, Math.round(len / .25));
          const w = creep(F, [post.x, post.z], Math.atan2(-post.x, -post.z) + .9 * gauss(), len, segs, { wiggle: K.wiggle ?? .15 }, r0 * .8);
          const all = [...pts, ...w.pts], n = all.length - 1, i0 = pts.length;
          const dirs = all.map((_, k) => vNorm(vSub(all[Math.min(n, k + 1)], all[Math.max(0, k - 1)])));
          // (sproutPlane reads plane.q from i0 on, so its own points alone: `climb.sprout` "along". Without it -- wisteria's,
          // as first grown -- they are read from the twined part's, and every side shoot leaves from the post's top)
          const along = K.sprout === "along";
          sproutPlane(addBranch(0, null, 0, { pts: all, dirs }, radii(n, r0, r0 * .3, .7), H, { plane: { F, q: along ? w.q : [...pts.map(() => w.q[0]), ...w.q], a: along ? w.a : [...pts.map(() => w.a[0]), ...w.a], i0 } }));
        }
      } else {                  // CREEPING up a wall's face from a root at its foot, the stems fanned out
        const F = sup.plane, x0 = (r() - .5) * (F.box[1] - F.box[0]) * (K.spread ?? .4), fan = (K.fan ?? 35) * D2R;
        for (let j = 0; j < ns; j++) {
          const r0 = rBase * (.6 + .5 * r()), a = ((j + .5) / ns - .5) * 2 * fan + .2 * gauss() * (K.aim ?? 1), len = H * (.7 + .35 * r()) * (K.reach ?? 1);
          const segs = Math.max(6, Math.round(len / .15)), sx = x0 + .04 * gauss(), st = K.stand ?? 0;
          const w = creep(F, [sx, st], a, len, segs, { wiggle: K.wiggle ?? .15, photo: K.photo ?? .3 }, r0 * .9);
          if (!st) { sproutPlane(addBranch(0, null, 0, w, radii(segs, r0, r0 * .25, .8), H, { plane: { F, q: w.q, a: w.a, i0: 0 } })); continue; }
          // (a STANDING trunk first -- `climb.stand` metres, a vineyard's: the root's stems one twisted trunk to there,
          // round each other, then out along the wires: `fan` near 180, `reach` a share of their length, `aim` of
          // their heading's scatter)
          const ph = j / ns * TAU, pts = [], m = Math.max(3, Math.round(st / .12));
          for (let k = 0; k < m; k++) { const y = st * k / m, aa = ph + TAU * y / (K.pitch ?? 1.2), R = r0 * .9 * (1 + .25 * Math.sin(y * 9 + ph));
            pts.push(vAdd(F.o, vAdd(vAdd(vSc(F.u, sx + Math.cos(aa) * R), vSc(F.v, y)), vSc(F.n, r0 * 1.6 + Math.sin(aa) * R)))); }
          const all = [...pts, ...w.pts], n = all.length - 1, i0 = pts.length;
          const dirs = all.map((_, k) => vNorm(vSub(all[Math.min(n, k + 1)], all[Math.max(0, k - 1)])));
          sproutPlane(addBranch(0, null, 0, { pts: all, dirs }, radii(n, r0, r0 * .3, .6), H, { plane: { F, q: w.q, a: w.a, i0 } }));
        }
      }
    }
  }
  // a stem walked on a surface F from q0 (its plane's [u, v]) heading a0 (radians from its up, v, toward u): wandering,
  // turning up (photo) or down (gravity), and turned back along the surface's edge where it meets it; `lift` metres off
  // it (its own girth: it lies on the wall). Its points and directions, and its plane's points and headings (sproutPlane)
  function creep(F, q0, a0, len, segs, P, lift) {
    const pts = [], dirs = [], q = [], as = [], step = len / segs, B = F.box;
    let x = q0[0], y = q0[1], a = a0;
    const put = () => { pts.push(vAdd(F.o, vAdd(vAdd(vSc(F.u, x), vSc(F.v, y)), vSc(F.n, lift)))); dirs.push(vAdd(vSc(F.u, Math.sin(a)), vSc(F.v, Math.cos(a)))); q.push([x, y]); as.push(a); };
    put();
    for (let i = 1; i <= segs; i++) {
      a += (P.wiggle ?? .1) * gauss() - ((P.photo ?? 0) - (P.gravity ?? 0)) * (1.6 / segs) * Math.sin(a);
      x += Math.sin(a) * step; y += Math.cos(a) * step;
      if (x < B[0] || x > B[1]) { x = clamp(x, B[0], B[1]); a = -a; }
      if (y < B[2]) { y = B[2]; a = Math.PI - a; }
      if (y > B[3]) { y = B[3]; a = (Math.sin(a) < 0 ? -1 : 1) * Math.PI * .55; }   // (along the top, a little down)
      put();
    }
    return { pts, dirs, q, a: as };
  }
  // the children of a climber's stem b, in its surface's plane (on its part on the surface: `plane.i0` on), to either
  // side in turn -- or its cards
  function sproutPlane(b) {
    const P = L[b.level];
    if (!P || !P.n) return;
    const isTwig = b.level + 1 === twigLevel, pl = b.plane, n = b.pts.length - 1, t0 = pl.i0 / n;
    let count = Math.round(P.n * Math.pow(clamp(b.len / b.typ, .25, 1.8), .85) * (.85 + .3 * r()));
    if (isTwig) count = Math.round(count * (S.twig?.dense ?? 2.2));
    const start = t0 + (1 - t0) * (P.start ?? 0);
    let side = r() < .5 ? 1 : -1;
    for (let k = 0; k < count; k++) {
      const t = start + (1 - start) * clamp((k + .5 + .35 * gauss()) / count, 0, .985);
      const f = t * n - pl.i0, i = clamp(Math.floor(f), 0, pl.q.length - 2), u = clamp(f - i, 0, 1);
      const q = [lerp(pl.q[i][0], pl.q[i + 1][0], u), lerp(pl.q[i][1], pl.q[i + 1][1], u)], a = lerp(pl.a[i], pl.a[i + 1], u);
      side = -side;
      const ca = a + side * (lerp(P.angle[0], P.angle[1], t) + (P.jitter ?? 0) * gauss()) * D2R;
      if (isTwig) { climbCard(pl.F, q, ca, b, t); continue; }
      const at = along(b, t), len = b.len * P.len * (1 - .45 * t) * Math.exp((P.lenV ?? .2) * gauss());
      const segs = Math.max(2, Math.round((P.segs ?? 4) * clamp(len / (b.typ * P.len), .5, 1.3)));
      const r0 = Math.min(at.r * .82, at.r * (P.rr ?? .55) * Math.pow(clamp(len / Math.max(.1, b.len), .05, 1), .35));
      const w = creep(pl.F, q, ca, len, segs, P, r0 * .9);
      sproutPlane(addBranch(b.level + 1, b, t, w, radii(segs, r0, Math.max(.003, r0 * .25), .9), Math.max(.1, b.typ * P.len), { plane: { F: pl.F, q: w.q, a: w.a, i0: 0 } }));
    }
  }
  // a climber's card at q on surface F, its shoot heading a: laid on the surface facing out (`twig.flat`: never turned
  // to the eye, a pad's way -- ivy), its face wandering `climb.tilt` degrees, `climb.lift` off it and darker the deeper
  // (its own `ao`); or hanging from it (a `twig.hang` share: wisteria's racemes -- the ones that flower). Few at the foot
  // (`climb.bare` metres: the woody stems show); over `climb.adult` (a share of the support's height) the ADULT form's,
  // the ones that bear (season.fruit: ivy's berries) -- each card's chance picked so (render.js cardUv)
  function climbCard(F, q, a, b, t) {
    const W = S.twig, K = S.climb, size = lerp(W.size[0], W.size[1], r()), hang = r() < (W.hang ?? 0);
    const [l0, l1] = K.lift ?? [.01, .1], deep = r(), at = vAdd(F.o, vAdd(vSc(F.u, q[0]), vSc(F.v, q[1])));
    if (K.bare && at[1] < K.bare && r() > .15 + .85 * (at[1] / K.bare) ** 2) return;
    const adult = K.adult != null && at[1] > (K.adult + .06 * gauss()) * support.h;   // (a ragged edge, not a line)
    let p = vAdd(at, vSc(F.n, lerp(l0, l1, deep) * (adult ? 1.8 : 1))), d, nn;
    if (hang) { d = vNorm([.2 * gauss(), -1, .2 * gauss()]); nn = vRot(vPerp(d), d, r() * TAU); }
    else {
      const ad = a + (W.splay ?? 40) * D2R * gauss();
      d = vNorm(vAdd(vSc(F.u, Math.sin(ad)), vSc(F.v, Math.cos(ad))));
      nn = vRot(vRot(F.n, d, (K.tilt ?? 20) * D2R * gauss()), vCross(d, F.n), (K.tilt ?? 20) * D2R * (gauss() + (adult ? .8 : 0)));
      p = vSub(p, vSc(d, size * .25));   // (its painted shoot over the real one, the leaves round it)
      const tx = vDot(vAdd(p, vSc(d, size * .8)), F.u);   // (none reaching past the surface's sides: turned back over it)
      if (tx < F.box[0] - .05 || tx > F.box[1] + .05) d = vNorm(vSub(d, vSc(F.u, 2 * vDot(d, F.u))));
      if (p[1] + d[1] * size < .03 || p[1] < .03) { d = vNorm([d[0], Math.abs(d[1]) + .3, d[2]]); p = [p[0], Math.max(.03, p[1]), p[2]]; }   // (none into the ground)
    }
    const shade = r(), fruit = S.season?.fruit ?? 0, bloom = S.season?.blossom ?? S.season?.flowers ?? 0;
    const bear = (u) => ((((u - shade * 3.17) % 1) + 1) % 1 + Math.floor(r() * 7)) / 7.31;   // (fract(chance * 7.31 + shade * 3.17) = u)
    // (`climb.bears` "hang": the hanging cards are the ones that bear -- a grapevine's bunches under its pergola; a
    // climber hung with none, `twig.hang` 0, flowers on any card -- a rose's, a clematis's)
    const flower = K.adult != null ? bear(adult ? r() * fruit * .95 : fruit + (1 - fruit) * r())
      : K.bears === "hang" ? bear(hang ? r() * fruit * .95 : fruit + (1 - fruit) * r())
      : hang ? r() * bloom * .95 : W.hang ? bloom + (1 - bloom) * r() : r();
    cards.push({ p, d, n: vNorm(nn), size, level: b.level, shade, flower, on: b, s: t * b.len, flat: !hang && !!W.flat, ao: W.flat ? .55 + .45 * deep : undefined });
  }
  // ---- a ROSETTE of sword leaves round a shoot's tip: `twig.cards` crossed cards turned round its axis (the painting's
  // middle -- bake.js rosette -- a share `twig.mid` up the card, sat on the tip), more along the shoot (`twig.along`:
  // a Joshua tree's arms are leafy a way back from their ends)
  function rosette(b) {
    const W = S.twig, n = W.cards ?? 3, mid = W.mid ?? .38;
    for (let a = 0; a <= (W.along ?? 0); a++) {
      const t = 1 - a * .22, at = along(b, t), ax = vNorm(vAdd(at.d, [0, W.rise ?? .6, 0]));
      const size = lerp(W.size[0], W.size[1], r()) * (1 - .25 * a), base = vSub(at.p, vSc(ax, size * mid)), ph = r() * Math.PI;
      for (let k = 0; k < n; k++)
        cards.push({ p: base, d: ax, n: vRot(vPerp(ax), ax, ph + k / n * Math.PI), size, level: b.level, shade: r(), flower: r(), on: b, s: t * b.len });
    }
  }

  if (S.pods) pods(S.pods);
  if (C.clip) clipCrown(C.clip);

  // ---- a CLIPPED crown (`crown.clip` {y: its middle as a share of the height, r: its radius across, v: half its height,
  // both shares of the height; deep: how far in the leaves may sit}: box, a topiary ball, a clipped hedge): every
  // spray moved onto the shorn surface and laid flat on it, the wood cut back inside it
  function clipCrown(K) {
    const c = [0, H * (K.y ?? .5), 0], R = [H * (K.r ?? .5), H * (K.v ?? .5), H * (K.r ?? .5)];
    const rel = (p) => [(p[0] - c[0]) / R[0], (p[1] - c[1]) / R[1], (p[2] - c[2]) / R[2]];
    // (`p` (2026-12-21): the surface a superellipse up and down -- its top and foot flattened, a tea bush's plucked table: 4;
    //  without it an ellipsoid)
    const P = K.p, size = P ? (q) => Math.pow(Math.pow(Math.hypot(q[0], q[2]), P) + Math.pow(Math.abs(q[1]), P), 1 / P) : (q) => Math.hypot(...q);
    for (const b of branches) b.pts = b.pts.map((p) => { const q = rel(p), m = size(q); return m > .92 ? vAdd(c, vSc(vSub(p, c), .92 / m)) : p; });
    for (const cd of cards) {
      let q = rel(cd.p), m = size(q);
      if (m < 1e-3) { q = [0, 1, 0]; m = 1; }
      const h = P ? Math.pow(Math.hypot(q[0], q[2]) / m, P - 2) : 1, v = P ? Math.pow(Math.abs(q[1]) / m, P - 2) : 1;
      const k = (1 - (K.deep ?? .08) * r()) / m, out = vNorm([h * q[0] / R[0], v * q[1] / R[1], h * q[2] / R[2]]);
      cd.p = [c[0] + q[0] * k * R[0], c[1] + q[1] * k * R[1], c[2] + q[2] * k * R[2]];
      if (cd.p[1] < .05) cd.p[1] = .05;
      cd.n = out; cd.d = vNorm(vRot(vPerp(out), out, r() * TAU));
      cd.p = vSub(cd.p, vSc(cd.d, cd.size * .45));   // (its middle on the surface: a card grows from its foot)
    }
  }
  // ---- to its drawn height: the top of the leaves (or the wood) is H
  let top = 0;
  for (const b of branches) for (const p of b.pts) top = Math.max(top, p[1]);
  for (const c of cards) top = Math.max(top, c.p[1] + c.d[1] * c.size);
  const k = H / Math.max(top, 1e-3);
  if (Math.abs(k - 1) > 1e-3 && !support) {   // (a climber is as tall as it grew up its support: metres, not scaled)
    for (const b of branches) { b.pts = b.pts.map((p) => vSc(p, k)); b.rad = b.rad.map((x) => x * k); b.len *= k; }
    for (const c of cards) { c.p = vSc(c.p, k); c.s *= k; if (c.flat) c.size *= k; }   // (a pad is wood, near enough: all of it scales)
    for (const q of knobs) { q.p = vSc(q.p, k); q.axis = vSc(q.axis, k); }
    for (const f of fronds) f.p = vSc(f.p, k);
    for (const q of bodies) { q.pts = q.pts.map((p) => vSc(p, k)); if (q.on) q.s *= k; }   // (moved with the plant, not grown: a bunch is a bunch)
  }
  if (support) return { H: top, branches, cards, knobs, fronds, bodies, lightDir, stiff: T.stiff ?? 0, support };
  return { H, branches, cards, knobs, fronds, bodies, lightDir, stiff: T.stiff ?? 0 };
}
