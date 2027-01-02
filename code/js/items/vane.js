// VANE (2027-01-01): one blade of something that turns in air or water -- a fan's, a propeller's, a rotor's, a ship's screw -- as one
// primitive of the items language (items.js part type `vane`). It lies along +x from its root (x 0) to its tip (`length`), its
// chord across z, its thickness in y; a hub sets several `around` itself, `root` metres out.
//
//   shape: the outline -- "wing" (an even chord behind a narrow shank: a helicopter's) | "airscrew" (broadest in the middle, drawn
//          in to a rounded tip) | "screw" (a broad round leaf leaning back: a ship's) | "fan" (spreading outward, its leading corner
//          rounded, its trailing one swept: a table fan's) | "paddle" (a board with round corners: a ceiling fan's)
//   length, chord (the widest), thick (at its thickest), camber (the section's bow, a share of its chord)
//   pitch (degrees, at 0.7 of the radius), helix 0-1: how far it twists as a screw's thread does -- steep at the hub, flat at the tip
//   root: how far from the turning axis it starts (what the twist is reckoned from)
const DEG = Math.PI / 180;
// how far it reaches before and behind its axis, shares of the chord: [along, before, behind]
const SHAPES = {
  wing:     [[0, .16, .16], [.07, .18, .18], [.14, .42, .58], [.9, .42, .58], [.97, .36, .55], [1, .2, .4]],
  airscrew: [[0, .24, .24], [.12, .28, .3], [.45, .47, .53], [.75, .38, .46], [.93, .22, .3], [1, .03, .06]],
  screw:    [[0, .28, .28], [.15, .42, .42], [.45, .62, .64], [.68, .62, .74], [.84, .44, .72], [.95, .12, .58], [1, -.14, .3]],
  fan:      [[0, .2, .2], [.2, .36, .34], [.55, .54, .44], [.8, .56, .42], [.94, .4, .3], [1, .1, .06]],
  paddle:   [[0, .36, .36], [.05, .41, .41], [.9, .5, .5], [.97, .43, .43], [1, .3, .3]],
};
// through the outline's points without overshoot (a monotone cubic, each column for itself)
function outlineAt(O, t) {
  const last = O.length - 2; let k = 0; while (k < last && t > O[k + 1][0]) k++;
  const a = O[k], b = O[k + 1], h = b[0] - a[0], f = (t - a[0]) / h, slope = (i, c) => (O[i + 1][c] - O[i][c]) / (O[i + 1][0] - O[i][0]);
  const tangent = (i, c) => { if (i === 0 || i === O.length - 1) return slope(Math.min(i, last), c); const p = slope(i - 1, c), q = slope(i, c); return p * q <= 0 ? 0 : 2 * p * q / (p + q); };
  return [1, 2].map((c) => a[c] * (1 + 2 * f) * (1 - f) ** 2 + h * tangent(k, c) * f * (1 - f) ** 2 + b[c] * f * f * (3 - 2 * f) + h * tangent(k + 1, c) * f * f * (f - 1));
}
// half a section's thickness at u from its leading edge (0) to its trailing one (1), a share of its thickest: round before, sharp behind
const halfThick = (u) => 2.598 * Math.sqrt(u) * (1 - u);

export function vane(e, p, P) {
  const O = SHAPES[p.shape ?? "airscrew"]; if (!O) throw new Error(`items: no vane shape "${p.shape}" (${Object.keys(SHAPES).join(", ")})`);
  const L = p.length, C = p.chord, T = p.thick ?? C * .08, bow = p.camber ?? .04, root = p.root ?? 0, d = Math.min(1.5, P.detail ?? 1);
  const rows = Math.max(5, Math.round(10 * d)), cols = Math.max(3, Math.round(5 * d)), R = .7 * (root + L), pitch = (p.pitch ?? 0) * DEG, helix = p.helix ?? 0;
  const across = Array.from({ length: 2 * cols }, (_, i) => { const w = Math.PI * i / cols; return [(1 - Math.cos(w)) / 2, i <= cols ? 1 : -1]; });   // (over the top from the leading edge, back underneath)
  const ring = (t) => {
    const [fore, aft] = outlineAt(O, t).map((v) => v * C), c = Math.max(fore + aft, 1e-5), x = t * L, h = T / 2 * Math.min(1, c / C * 1.4) * (1 - .45 * t);
    const a = pitch + helix * (Math.atan(Math.tan(pitch) * R / Math.max(root + x, .12 * R)) - pitch), s = Math.sin(a), k = Math.cos(a);
    return across.map(([u, side]) => { const z = fore - u * c, y = side * h * halfThick(u) + bow * c * 4 * u * (1 - u); return [x, y * k + z * s, z * k - y * s]; });
  };
  const S = Array.from({ length: rows + 1 }, (_, i) => ring(Math.sin(i / rows * Math.PI / 2) ** 1.15)), m = across.length;   // (closer toward the tip, where the outline turns)
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const ids = S.map((ringAt, i) => ringAt.map((q, j) => {
    const along = sub(S[Math.min(i + 1, rows)][j], S[Math.max(i - 1, 0)][j]), round = sub(ringAt[(j + 1) % m], ringAt[(j + m - 1) % m]), n = cross(along, round), l = Math.hypot(...n);
    return e.vert(q, l > 1e-12 ? n.map((v) => v / l) : [1, 0, 0], [q[0], q[2]]);
  }));
  for (let i = 0; i < rows; i++) for (let j = 0; j < m; j++) { const k = (j + 1) % m; e.quad(ids[i][j], ids[i][k], ids[i + 1][k], ids[i + 1][j]); }
  for (const [i, n] of [[0, [-1, 0, 0]], [rows, [1, 0, 0]]]) {   // (its two ends shut)
    const q = S[i].map((v) => e.vert(v, n, [v[2], v[1]]));
    for (let j = 1; j + 1 < m; j++) e.tri(q[0], q[j], q[j + 1]);
  }
}
