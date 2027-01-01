// HOW A PIECE OF CLOTH FALLS round a body: from the body's own outline to the oval sections of a loft (engine/loft.js).
//
// The body is an OUTLINE, reach(y) -> { w, f, b }: how far it stands out to a side, before and behind at a height. Cloth is
// laid on it from its top edge down, one sample at a time and each of the three ways on its own:
//   * it never goes inside the body, or whatever is worn under it (`ease` clear of them);
//   * let go, it falls straight from the widest thing above it (the chest, the seat, the shoulders) -- `hug` 0..1 is how far
//     it is cut to follow the body back in instead (a gown's waist), `taper` how fast it may come in below (a pencil skirt);
//   * its `flare` is how much wider it gets a metre: over a fitted top it only comes in as the hips do, so a skirt runs over
//     the hip and spreads below it; `puff` 0..1 has it from the very top (a gathered skirt, a farthingale). `train` spreads
//     it behind more, `curve` bends the flare: > 1 a trumpet's, late; < 1 a bell's, early;
//   * SEWN to the cloth above it (`sewn` 0..1, that cloth's thickness `thick`) it starts in that cloth, no step where they meet, and is
//     clear of what is under it from SEAM down.
// The samples are then drawn through the few knots that tell most (greedily: wherever the curve is furthest off).
import { KNOTS, sectionAt } from "../engine/loft.js";

const WAYS = ["w", "f", "b"], SAMPLES = 48, SEAM = .05;

export function hang({ top, bottom, reach, ease = .006, flare = .2, hug = 0, taper = 0, puff = 0, train = 0, curve = 1, hip, start = null, sewn = 0, thick = 0 }) {
  const len = top - bottom, ds = len / SAMPLES, fall = [];
  let prev = start;
  for (let k = 0; k <= SAMPLES; k++) {
    const s = k * ds, y = top - s, body = reach(y), q = { s };
    const past = hip === undefined || hip >= top ? 1 : Math.min(1, s / Math.max(top - hip, 1e-3)), ramp = past * past * (3 - 2 * past);
    const u = len > 1e-6 ? s / len : 0, slope = flare * (puff + (1 - puff) * ramp) * curve * Math.pow(Math.max(u, .02), curve - 1);
    const off = ease - (s < SEAM ? sewn * (ease + thick) * (1 - s / SEAM) ** 2 : 0);
    for (const v of WAYS) {
      const need = body[v] + off;
      if (!prev) { q[v] = need; continue; }
      const follow = (hip === undefined || y > hip ? hug * Math.max(0, prev[v] - need) : Math.min(taper * ds, Math.max(0, prev[v] - need)));
      q[v] = Math.max(need, prev[v] - follow + ds * slope * (v === "b" ? 1 + train : 1));
    }
    q.room = Math.max(0, Math.min(...WAYS.map((v) => q[v] - body[v])) - .75 * ease);   // (how deep its folds may go: never to the skin)
    fall.push(q); prev = q;
  }
  return knotsOf(fall);
}

// A COLLAR's section, from its seam at height `seat` round a neck `neck(y)` -> { r, c } (its radius, its middle forward of the
// axis): up it by `stand`, over, and down `fall` past the fold, its edge `spread` out from the neck and lying on the shoulders
// (`reach`, as above) wherever they are higher; `tip` how much further its points come down at the front. No fall: a band stood
// up round the neck, leaning out by `spread`. Heights come back as metres below `top`.
export function collar({ top, seat, neck, reach, stand, fall = 0, spread = .02, tip = 0, ease = .005 }) {
  // (a point `out` from the neck at height y: where the shoulders already stand that wide there, it lies on them, higher up)
  const at = (y0, out, drop = 0) => {
    const w = neck(y0).r + out;
    let y = y0;
    if (fall > 0) while (y < seat + stand && reach(y).w + ease > w) y += .002;
    const n = neck(y), on = y < seat + .02 ? reach(y) : { f: 0, b: 0 };
    const f = Math.max(n.c + n.r + out, on.f + ease), b = Math.max(n.r - n.c + out, on.b + ease);
    return [top - y, w, (f + b) / 2, (f - b) / 2, drop + (y - y0) * .6];
  };
  if (!(fall > 0)) return [0, .2, .4, .6, .8, 1].map((u) => at(seat + stand * u, ease + spread * u * u));
  const fold = seat + stand;
  return [at(seat, ease), at(seat + stand * .75, ease), at(fold, ease + .35 * Math.min(.02, spread)), at(fold - .3 * fall, ease + .006 + .45 * spread),
          at(fold - .68 * fall, ease + .008 + .8 * spread, tip * .5), at(fold - fall, ease + .008 + spread, tip)];
}

// the samples' KNOTS: the ends, then wherever the curve so far is furthest from the cloth (in through the body counted double)
function knotsOf(fall) {
  const knot = (q) => [q.s, q.w, (q.f + q.b) / 2, (q.f - q.b) / 2, q.room], at = [0, fall.length - 1];
  while (at.length < Math.min(KNOTS, fall.length)) {
    const K = at.map((i) => knot(fall[i]));
    let worst = -1, pick = -1;
    fall.forEach((q, i) => {
      if (at.some((j) => Math.abs(i - j) < 2)) return;
      const c = sectionAt(K, q.s), e = Math.max(.5 * Math.abs(c.room - q.room), ...WAYS.map((v) => (c[v] < q[v] ? 2 * (q[v] - c[v]) : c[v] - q[v])));
      if (e > worst) { worst = e; pick = i; }
    });
    if (pick < 0) break;
    at.push(pick); at.sort((a, b) => a - b);
  }
  const K = at.map((i) => knot(fall[i]));
  // (where the curve still runs inside, the knot nearest gives way)
  for (const q of fall) {
    const c = sectionAt(K, q.s), j = K.reduce((m, k, i) => (Math.abs(k[0] - q.s) < Math.abs(K[m][0] - q.s) ? i : m), 0);
    K[j][1] += Math.max(0, q.w - c.w);
    const df = Math.max(0, q.f - c.f), db = Math.max(0, q.b - c.b);
    K[j][2] += (df + db) / 2; K[j][3] += (df - db) / 2;
  }
  return K;
}
