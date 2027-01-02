// tympana.js -- WHAT IS CARVED IN THE FIELD OVER A DOOR (2027-01-01; doors.js, `carving`):
//   majesty     Christ enthroned in the mandorla, the four beasts of the evangelists round him (Romanesque: Arles, Moissac, Chartres)
//   judgement   the same over a row of standing figures, two kneeling beside him (a Gothic cathedral's middle door)
//   ascension   Christ standing, raised by two angels over the row of apostles (Saint-Sernin's Porte Miegeville)
//   virgin      her coronation: two enthroned side by side, angels kneeling, a third in the arch's point
//   lamb        the Lamb of God with its cross in a roundel between vines (small Norman doors)
//   cross       a flowering cross between vines
//   tracery     blind tracery: a quatrefoil over pointed lights (what stands in a pointed arch when nothing is said)
//   plain       nothing
//   fan         ribs of a shell (what stands in a round one)
// carveTympanum({ kind, w, y0, z, reach, rise }) -> geometries standing out of the plane z: y0 the field's foot, `reach(y)` its half width
// at a height, `rise` its height in the middle
import * as THREE from "three";

export function carveTympanum({ kind, w, y0, z, reach, rise }) {
  const out = [], cx = w / 2, R = rise, put = (g, x, y, e = 0, turn = 0) => { if (turn) g.rotateZ(turn); g.translate(x, y, z + e); out.push(g); return g; };
  const bar = (ax, ay, bx, by, t = .06, d = .07) => put(new THREE.BoxGeometry(Math.hypot(bx - ax, by - ay) + t * .6, t, d * 2), (ax + bx) / 2, (ay + by) / 2, 0, Math.atan2(by - ay, bx - ax));
  const line = (P, t, d) => { for (let i = 1; i < P.length; i++) bar(...P[i - 1], ...P[i], t, d); };
  const arc = (x, y, r, a, b, n = 8, sy = 1) => Array.from({ length: n + 1 }, (_, i) => { const k = a + (b - a) * i / n; return [x + r * Math.cos(k), y + r * sy * Math.sin(k)]; });
  const blob = (x, y, rx, ry, rz, e = 0, turn = 0) => { const g = new THREE.SphereGeometry(1, 7, 5); g.scale(rx, ry, rz); return put(g, x, y, e, turn); };
  // a robed figure h high, its feet at y: seated (its knees forward, a throne behind), kneeling (leaning to `face`), winged, with a halo
  const figure = (x, y, h, { sit = false, kneel = false, wings = false, halo = true, face = 0, arms = "book" } = {}) => {
    const body = new THREE.LatheGeometry((kneel ? [[.24, 0], [.2, .2], [.13, .34], [.15, .5], [.05, .6]] : sit ? [[.2, 0], [.2, .36], [.14, .44], [.18, .7], [.05, .82]] : [[.17, 0], [.13, .3], [.12, .54], [.17, .76], [.05, .84]]).map(([r, v]) => new THREE.Vector2(r * h, v * h)), 7);
    body.scale(1, 1, .75); put(body, x, y); const hy = y + h * (kneel ? .7 : .92), hx = x + face * h * (kneel ? .08 : 0); blob(hx, hy, h * .07, h * .09, h * .08, h * .02);
    if (halo) { const g = new THREE.CylinderGeometry(h * .14, h * .14, .05, 12); g.rotateX(Math.PI / 2); put(g, hx, hy, 0); }
    if (sit) { put(new THREE.BoxGeometry(h * .52, h * .4, h * .2), x, y + h * .2); blob(x - h * .09, y + h * .36, h * .07, h * .07, h * .17, h * .1); blob(x + h * .09, y + h * .36, h * .07, h * .07, h * .17, h * .1); }
    if (wings) for (const q of [-1, 1]) blob(x + q * h * .2, y + h * (kneel ? .5 : .66), h * .07, h * .27, h * .04, 0, -q * .5);
    const sh = y + h * (kneel ? .5 : .7), e = h * .12;
    const arm = (q, bx, by) => { const g = bar(x + q * h * .15, sh, bx, by, h * .07, h * .05); g.translate(0, 0, e); };
    if (arms === "raised") for (const q of [-1, 1]) arm(q, x + q * h * .3, sh + h * .3);
    else if (arms === "bless") { arm(1, x + h * .26, sh + h * .2); arm(-1, x - h * .06, sh - h * .18); put(new THREE.BoxGeometry(h * .13, h * .17, .05), x - h * .07, sh - h * .12, h * .17); }
    else if (face) arm(face, x + face * h * .3, sh + h * .06);
    else { arm(1, x + h * .03, sh - h * .16); arm(-1, x - h * .03, sh - h * .16); }
  };
  const beast = (x, y, h, face, wings = true) => {                                        // (a lion, an ox: lying, its head turned to the middle)
    blob(x, y + h * .4, h * .5, h * .24, h * .16); blob(x + face * h * .48, y + h * .68, h * .19, h * .21, h * .17, h * .06); for (const k of [-.32, .3]) bar(x + k * h, y + h * .3, x + k * h + face * h * .1, y, h * .13, h * .07);
    if (wings) blob(x - face * h * .12, y + h * .78, h * .1, h * .36, h * .05, 0, face * .5);
  };
  const vesica = (x, y, a, b, t) => { const n = 7, S = (q) => Array.from({ length: n + 1 }, (_, i) => { const v = i / n * 2 - 1; return [x + q * a * Math.pow(Math.max(0, 1 - v * v), .75), y + b * v]; }); line(S(1), t, .09); line(S(-1), t, .09); };
  const row = (y, h) => { const W = reach(y + h * .9) - h * .16, n = Math.max(2, Math.floor(2 * W / (h * .42))); for (let i = 0; i < n; i++) figure(cx - W + 2 * W * (i + .5) / n, y, h); const e = reach(y + h * 1.08); bar(cx - e + .05, y + h * 1.08, cx + e - .05, y + h * 1.08, .08, .12); return y + h * 1.14; };
  const vine = (q, y, r) => { line(arc(cx + q * r * 2.1, y, r, q > 0 ? Math.PI : 0, q > 0 ? -Math.PI * .6 : Math.PI * 1.6, 9), r * .2, .05); blob(cx + q * r * 2.1, y, r * .32, r * .32, .06); };
  const half = (y) => Math.max(.1, reach(y));
  const throne = (y, H, full) => {
    vesica(cx, y + H * .5, Math.min(H * .33, half(y + H * .5) * .6), H * .5, .07); figure(cx, y + H * .12, H * .74, { sit: true, arms: "bless" });
    if (!full) { const h = H * .46; for (const q of [-1, 1]) { const x = Math.min(half(y + h * .8) - h * .3, H * .33 + h * .36); if (x > H * .3) figure(cx + q * x, y, h, { kneel: true, face: -q }); } return; }
    const h = H * .36, lo = Math.min(half(y + h * .9) - h * .55, H * .33 + h * .75), up = Math.min(half(y + H * .84) - h * .15, H * .2 + h * .5);
    if (lo > H * .33) { beast(cx - lo, y + .02, h, 1); beast(cx + lo, y + .02, h, -1); }
    if (up > H * .24) for (const q of [-1, 1]) figure(cx + q * up, y + H * .5, h * .95, { kneel: true, wings: true, face: -q });
  };
  if (kind === "majesty") throne(y0 + .04, R * .84, true);
  else if (kind === "judgement") { const y = row(y0 + .03, R * .27); throne(y + .03, (y0 + R * .96) - y - .1, false); }
  else if (kind === "ascension") { const y = row(y0 + .03, R * .3), h = (y0 + R * .93) - y; figure(cx, y + .04, h * .92, { arms: "raised" }); for (const q of [-1, 1]) { const x = Math.min(half(y + h * .6) - h * .18, h * .46); figure(cx + q * x, y + .03, h * .66, { wings: true, face: -q }); } }
  else if (kind === "virgin") {
    const h = R * .58, d = Math.min(h * .31, half(y0 + h) * .42); for (const q of [-1, 1]) { figure(cx + q * d, y0 + .04, h, { sit: true, face: q > 0 ? -1 : 0 }); const k = h * .6, x = Math.min(half(y0 + k * .9) - k * .26, d + h * .55); if (x > d + h * .34) figure(cx + q * x, y0 + .03, k, { kneel: true, wings: true, face: -q }); }
    const a = Math.min(half(y0 + h * 1.12) - .06, d + h * .34); line([[cx - a, y0 + h * 1.1], [cx, y0 + h * 1.24], [cx + a, y0 + h * 1.1]], .07, .1); figure(cx, y0 + h * 1.25, Math.max(.2, R * .9 - h * 1.25) * .95, { wings: true, kneel: true });
  }
  else if (kind === "lamb") {
    const r = Math.min(R * .42, half(y0 + R * .46) * .6), y = y0 + R * .46; line(arc(cx, y, r, 0, Math.PI * 2, 18), .07, .09); beast(cx - r * .06, y - r * .55, r * 1.1, 1, false); bar(cx - r * .2, y - r * .5, cx - r * .2, y + r * .82, .05, .05); bar(cx - r * .48, y + r * .52, cx + r * .08, y + r * .52, .05, .05);
    const v = r * .5; for (const q of [-1, 1]) if (half(y0 + v * 2) > r + v * 2.1) { line(arc(cx + q * (r + v * 1.15), y0 + v * 1.1, v, q > 0 ? Math.PI * 1.1 : -.1 * Math.PI, q > 0 ? -Math.PI * .5 : Math.PI * 1.5, 9), .06, .06); blob(cx + q * (r + v * 1.15), y0 + v * 1.1, v * .3, v * .3, .07); }
  }
  else if (kind === "cross") {
    const h = R * .8, a = h * .26, y = y0 + h * .62; bar(cx, y0 + .05, cx, y0 + h, h * .09, .09); bar(cx - a, y, cx + a, y, h * .09, .09); for (const [x, v] of [[cx, y0 + h], [cx - a, y], [cx + a, y]]) blob(x, v, h * .085, h * .085, .1);
    const r = Math.min(h * .2, half(y0 + h * .4) * .22); for (const q of [-1, 1]) vine(q, y0 + r * 1.25, r);
  }
  else if (kind === "plain") return out;
  else if (kind === "fan") { const r = R * .2; for (let i = 0; i <= 8; i++) { const a = Math.PI * i / 8, c = Math.cos(a), s = Math.sin(a); let k = R; while (k > r && (y0 + k * s > y0 + R || Math.abs(c * k) > half(y0 + k * s))) k -= .04; k *= .9; if (k > r * 1.3 && i % 8) bar(cx + c * r, y0 + s * r, cx + c * k, y0 + s * k, .07, .06); } line(arc(cx, y0 + .03, r, 0, Math.PI, 8), .07, .08); }
  else {
    const r = Math.min(R * .2, half(y0 + R * .6) * .48), y = y0 + R * .62; line(arc(cx, y, r * 1.3, 0, Math.PI * 2, 16), .06, .07); for (let k = 0; k < 4; k++) { const a = Math.PI / 4 + k * Math.PI / 2; line(arc(cx + Math.cos(a) * r * .55, y + Math.sin(a) * r * .55, r * .48, a - 1.9, a + 1.9, 7), .045, .08); }
    const f = y - r * 1.35 - y0, n = Math.max(2, Math.round(2 * half(y0 + f) / Math.max(.3, f * .62))), s = 2 * (half(y0 + f * .5) - .1) / n; for (let i = 0; i < n; i++) { const x = cx - s * n / 2 + s * (i + .5), t = y0 + f * .55; if (Math.abs(x) >= 0 && half(y0 + f) > Math.abs(x - cx) + s * .3) line([[x - s / 2, y0], [x - s / 2, t], [x - s * .28, t + f * .24], [x, y0 + f * .96], [x + s * .28, t + f * .24], [x + s / 2, t], [x + s / 2, y0]], .045, .06); }
  }
  return out;
}
