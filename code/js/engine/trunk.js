// THE TRUNK's MASSES: how a living torso swells out of the plain slab its cuts sweep (shell.js trunkSwell, in WGSL), and the
// same outline for whoever has to clear it on the CPU -- the tailor's cloth (people/drape.js).
//
// Each mass is [t, w, h]: how far up the trunk (0 the crotch, 1 the shoulders' rim), how wide a bell it is, how far it stands
// out, in the trunk's half-width there. `swell` and `dressed`: the share of them drawn on a bare and on a dressed one. A
// woman's BUST is hers dressed too: each breast `bustU` off the middle, `bustW` across. `pot`: a stout body's belly, per
// unit of it (people.js, body.json perFat.belly), `potSide` of it over the flanks.
export const TRUNK = { swell: .7, dressed: .7, lats: [.68, .2, .07], flanks: [.3, .08, .05], hips: [.08, .08, .03], fullHip: [.17, .12, .05],
  buttocks: [.17, .07, .1], buttockU: .42,
  chest: [.74, .17, .17], back: [.8, .17, .17], belly: [.42, .13, .07], pelvis: [.08, .09, -.07], lumbar: [.38, .1, -.02], bust: [.78, .11, .35], bustU: .48, bustW: .2,
  pot: [.4, .17, .3], potSide: .25 };

const bell = ([t0, w, h], t) => h * Math.exp(-(((t - t0) / w) ** 2));
// how far a DRESSED trunk reaches from its axis at `t` up it: { w: to a side, f: before, b: behind }, in its half-widths
// (`flat` its slab's depth, `pot` its belly)
export function trunkReach(t, { flat, female = false, pot = 0 }) {
  const m = (k) => bell(TRUNK[k], t), k = TRUNK.dressed, paunch = pot * m("pot");
  const side = m("hips") + (female ? m("fullHip") : m("lats") + m("flanks")) + TRUNK.potSide * paunch;
  const fore = m("chest") + m("belly") + m("pelvis") + paunch, aft = m("back");
  const w = 1 + k * side, off = (u) => flat * Math.sqrt(1 - u * u);            // (the slab's depth, u off its middle)
  // (a pair's masses stand u off the middle, where an oval cloth is shallower than at it: the depth it needs there to clear them)
  const pair = (u, out) => (off(u) + out) / Math.sqrt(1 - (u / w) ** 2);
  const bust = female ? pair(TRUNK.bustU, k * fore + m("bust")) : 0;
  return { w, f: Math.max(flat + k * fore, bust), b: Math.max(flat + k * (aft + m("lumbar")), pair(TRUNK.buttockU, k * (aft + m("buttocks")))) };
}
