// A SPHERICAL SHELL TRIANGLE (2026-12-22, the Sydney Opera House): a piece of one sphere, the way Utzon's "spherical
// solution" cut every shell of the roof -- a fan of RIBS, each a great circle through one POLE (the pedestal the half-shell
// springs from), from the rib through `from` to the rib through `to`, every rib running out from the pole until it meets
// a CUT plane (a main shell's ridge: the vertical plane on the hall's axis; a side shell's foot: the podium's level).
//
//   centre, radius   the sphere (Sydney: 75.2 m, every shell)
//   pole             where the ribs meet (a main half-shell's pedestal on the podium; a side shell's top corner)
//   from, to         a point on each edge rib (a main shell's tip and its back corner); moved onto the sphere if off it
//   cut              { normal, point }: the plane every rib ends on (default: the VERTICAL plane through from and to)
//   step             degrees between ribs (Sydney 3.65); rows: points along each rib from the pole to the cut
//   skin "tiles"     the tile lids: a slab t thick under the sphere, its lids each a shallow crown between two ribs
//                    (the joint along a rib `crease` m down -- the lines of the border tiles read in the light)
//        "ribs"      the precast ribs under the lids: a solid from the lids' underside down to a fan of ribs `depth`
//                    [at the pole, at the cut] deep, the channels between them `channel` of that -- the ribbed
//                    vault seen from inside and under a shell's mouth
//        "joints"    the matt cream BORDER TILES along every lid joint (each rib, the two edge ribs included): a low ridge
//                    laid on the "tiles" skin, `border` of the half-lid wide each side of the rib (so the bands taper into
//                    the pedestal as the lids do), `lift` m proud at the rib -- an open sheet, every face outward; the lids
//                    between them stay plain glossy white (from across the harbour: a fan of faint lines on white)
// Every face wound outward (a closed solid); `mesh` is build.js's welded mesh.
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => { const l = Math.hypot(...a) || 1; return mul(a, 1 / l); };

// the ribs' unit directions out from the centre: [rib][row], and each rib's end angle -- shared by the skins
export function sphereShellGrid({ centre, radius, pole, from, to, cut = null, step = 3.65, rows = 10 }) {
  const C = centre, R = radius, u0 = unit(sub(pole, C));
  const tangent = (X) => unit(sub(sub(X, C), mul(u0, dot(sub(X, C), u0))));
  const dA = tangent(from), dB = tangent(to), w = cross(u0, dA);
  let phi = Math.atan2(dot(w, dB), dot(dA, dB));   // (signed about u0: the fan turns the short way from `from` to `to`)
  const nRib = Math.max(1, Math.ceil(Math.abs(phi) / (step * Math.PI / 180) - 1e-6));
  let n, c0;
  if (cut) { n = unit(cut.normal); c0 = dot(n, cut.point); }
  else { const h = sub(to, from); n = unit([-h[2], 0, h[0]]); c0 = dot(n, from); }
  if (dot(n, pole) - c0 > 0) { n = mul(n, -1); c0 = -c0; }   // (the pole on the plane's negative side)
  const ribs = [];
  for (let k = 0; k <= 2 * nRib; k++) {   // (half steps: the ribs at even k, the middle of each lid at odd k)
    const f = phi * k / (2 * nRib), d = add(mul(dA, Math.cos(f)), mul(w, Math.sin(f)));
    const a = dot(n, C) - c0, b = R * dot(n, u0), g = R * dot(n, d), rho = Math.hypot(b, g), del = Math.atan2(g, b);
    let end = Math.PI / 2;
    if (rho > Math.abs(a)) {
      const q = Math.acos(-a / rho), cands = [del - q, del + q, del - q + 2 * Math.PI, del + q + 2 * Math.PI, del - q - 2 * Math.PI, del + q - 2 * Math.PI].filter((t) => t > 1e-6 && t <= Math.PI);
      if (cands.length) end = Math.min(...cands);
    }
    const dirs = [];
    for (let j = 0; j <= rows; j++) { const t = end * j / rows; dirs.push(add(mul(u0, Math.cos(t)), mul(d, Math.sin(t)))); }
    ribs.push(dirs);
  }
  return { C, R, u0, ribs, nRib };
}

export function sphereShellMesh(m, def) {
  const G = sphereShellGrid(def), { C, R, ribs } = G, rows = ribs[0].length - 1, K = ribs.length - 1;
  const skin = def.skin ?? "tiles", t = def.t ?? .3;
  if (skin === "joints") { jointsMesh(m, G, def); return; }
  // the outer and inner radius of column k, row j
  let rOut, rIn;
  if (skin === "tiles") {
    const cr = def.crease ?? .04;
    rOut = (k, j) => (k % 2 === 0 && j > 0 ? R - cr : R); rIn = () => R - t;
  } else {
    const [d0, d1] = def.depth ?? [1, 1.5], ch = def.channel ?? .35, top = R - t + (def.overlap ?? .05);
    rOut = () => top; rIn = (k, j) => R - t - (d0 + (d1 - d0) * j / rows) * (k % 2 === 0 || k === K ? 1 : ch);
  }
  const P = (k, j, r) => add(C, mul(ribs[k][j], r));
  const face = (A, B, D, want) => {
    const nrm = cross(sub(B, A), sub(D, A)), [a, b, c] = [A, B, D].map((p) => m.vert(...p));
    if (dot(nrm, want) >= 0) m.tri(a, b, c); else m.tri(a, c, b);
  };
  const quad = (A, B, D, E, want) => { face(A, B, D, want); face(A, D, E, want); };
  const O = (k, j) => P(k, j, j ? rOut(k, j) : rOut(0, 0)), I = (k, j) => P(k, j, j ? rIn(k, j) : rIn(0, 0));
  // (the hidden face -- the lids' underside, sunk in the ribs; the ribs' top, inside the lids -- is drawn only at the
  //  ribs (even columns): the seen face keeps the lids' crowns or the channels between the ribs)
  const fine = skin === "tiles" ? O : I, coarse = skin === "tiles" ? I : O, out = skin === "tiles" ? 1 : -1;
  for (let k = 0; k < K; k++) for (let j = 0; j < rows; j++) {
    const g = mul(ribs[k][j + 1], out);
    if (j === 0) face(fine(k, 0), fine(k, 1), fine(k + 1, 1), g);
    else quad(fine(k, j), fine(k + 1, j), fine(k + 1, j + 1), fine(k, j + 1), g);
  }
  for (let k = 0; k < K; k += 2) for (let j = 0; j < rows; j++) {
    const g = mul(ribs[k][j + 1], -out);
    if (j === 0) face(coarse(k, 0), coarse(k, 1), coarse(k + 2, 1), g);
    else quad(coarse(k, j), coarse(k + 2, j), coarse(k + 2, j + 1), coarse(k, j + 1), g);
  }
  // the sides: along the two edge ribs and along the cut (there the fine edge's middle points fanned to the coarse one's)
  for (const [k, kn] of [[0, 1], [K, K - 1]]) for (let j = 0; j < rows; j++) {
    const want = sub(P(k, j + 1, R), P(kn, j + 1, R));
    if (j === 0) face(O(k, 0), O(k, 1), I(k, 1), want), face(O(k, 0), I(k, 1), I(k, 0), want);
    else quad(O(k, j), O(k, j + 1), I(k, j + 1), I(k, j), want);
  }
  for (let k = 0; k < K; k += 2) {
    const want = sub(P(k + 1, rows, R), P(k + 1, rows - 1, R));
    face(coarse(k, rows), fine(k, rows), fine(k + 1, rows), want);
    face(coarse(k, rows), fine(k + 1, rows), coarse(k + 2, rows), want);
    face(coarse(k + 2, rows), fine(k + 1, rows), fine(k + 2, rows), want);
  }
}

// the border tiles along the lid joints (skin "joints"): on the "tiles" skin's outer surface (crease `crease` at the ribs)
function jointsMesh(m, G, def) {
  const { C, R, ribs } = G, rows = ribs[0].length - 1, K = ribs.length - 1;
  const cr = def.crease ?? .04, b = def.border ?? .12, lift = def.lift ?? .03, lo = lift * .4;
  const S = (k, j) => add(C, mul(ribs[k][j], j === 0 ? R : (k % 2 === 0 ? R - cr : R)));   // the tiles' outer vertex
  const up = (k, j, h) => add(S(k, j), mul(ribs[k][j], h));
  const side = (k, kn, j) => { const A = S(k, j), B = S(kn, j); return add(add(A, mul(sub(B, A), b)), mul(ribs[k][j], lo)); };
  const face = (A, B, D, want) => {
    const nrm = cross(sub(B, A), sub(D, A)), [a, bb, c] = [A, B, D].map((p) => m.vert(...p));
    if (dot(nrm, want) >= 0) m.tri(a, bb, c); else m.tri(a, c, bb);
  };
  for (let k = 0; k <= K; k += 2) {
    // (an inner rib: one flat band from the lid on one side to the lid on the other, bridging the crease; an edge rib:
    //  from the rib, lifted, to its one lid)
    const L = k > 0 ? (j) => side(k, k - 1, j) : (j) => up(k, j, lift), Rr = k < K ? (j) => side(k, k + 1, j) : (j) => up(k, j, lift);
    for (let j = 0; j < rows; j++) {
      const want = ribs[k][j + 1];
      if (j === 0) { face(up(k, 0, lo), L(1), Rr(1), want); continue; }
      face(L(j), Rr(j), Rr(j + 1), want); face(L(j), Rr(j + 1), L(j + 1), want);
    }
  }
}
