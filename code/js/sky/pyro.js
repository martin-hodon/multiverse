// A FIREWORK SHOW AS IT IS WRITTEN (2026-12-31): a programme (assets/activities/fireworks.json `programmes`) is a list of
// ACTS, each so many volleys of so many shells; score() works it out to the list of launches the stage (fireworks.js) fires,
// and createFestivity says when the town celebrates (assets/world/festivities.json). Pure: no GPU, no sound, no scene.
//
// an ACT: { secs, every, n, kinds: { kind: weight }, aim, run, colours, size, high, after }
//   every: seconds from volley to volley; n: shells in one; after: seconds' pause before the act
//   aim    "any" (each where it likes), "row" (evenly across), "fan" (all from the middle, leaning out), "pair" (two, mirrored)
//   run    seconds from one shell of a volley to the next along it (0: all at once; the way turns with every volley)
//   colours "any", "one" (a volley of one), "two" (turn about)
//   size   how large they open (1: about 25 m across); high: [from, to] of the way up, 0 .. 1
const pickOf = (weights, r) => { const e = Object.entries(weights); let x = r * e.reduce((s, [, w]) => s + w, 0); return (e.find(([, w]) => (x -= w) < 0) ?? e[0])[0]; };

// -> [{ t, kind, u, w, lean, high, colour, tip, size }] by t: u across and w deep (-1 .. 1), lean (-1 .. 1) out from the foot, colours of `palette`
export function score(acts, { palette, rnd = Math.random, only = null }) {
  const out = []; let t = 0;
  const colour = () => palette[Math.floor(rnd() * palette.length)];
  for (const { secs, every, n = 1, kinds, aim = "any", run = 0, colours = "any", size = 1, high = [.6, 1], after = 0 } of acts) {
    t += after;
    for (let v = 0, at = 0; at < secs; v++, at += every) {
      const pair = [colour(), colour()], kind = pickOf(kinds, rnd()), whole = aim === "row" || aim === "fan" || aim === "pair", up = high[0] + rnd() * (high[1] - high[0]);
      for (let i = 0; i < n; i++) {
        const s = n > 1 ? (i / (n - 1)) * 2 - 1 : 0, k = v % 2 ? n - 1 - i : i;   // (s: its place in the volley, -1 .. 1; k: its turn)
        out.push({
          t: t + at + k * run + (whole ? 0 : rnd() * every * .6), kind: only ?? (whole ? kind : pickOf(kinds, rnd())),
          u: aim === "fan" ? 0 : whole ? s * (aim === "pair" ? .35 + .65 * rnd() : 1) : rnd() * 2 - 1, w: whole ? 0 : rnd() * 2 - 1, lean: aim === "fan" ? s : 0,
          high: whole ? up : high[0] + rnd() * (high[1] - high[0]), colour: colours === "one" ? pair[0] : colours === "two" ? pair[i % 2] : colour(), tip: colours === "any" ? colour() : pair[1], size: size * (.9 + .2 * rnd()),
        });
      }
    }
    t += secs;
  }
  return out.sort((p, q) => p.t - q.t);
}

// WHEN: once the night has fallen (`dark` over NIGHT) the first show `after` seconds into it, `shows` of them `apart`, the
// next night again; not in the rain -- it waits for a dry spell. update(t, { dark, fair }) -> true at the moment one begins
//   spec: a period's row of festivities.json, or null (its people had none); soon: the first five seconds into the night
const NIGHT = .6, DAY = .2;
export function createFestivity(spec, { rnd = Math.random, soon = false } = {}) {
  const between = ([a, b]) => a + rnd() * (b - a);
  let left = 0, next = Infinity, night = false;
  return {
    update(t, { dark, fair = true }) {
      if (!spec) return false;
      if (!night && dark > NIGHT) { night = true; left = spec.shows ?? 1; next = t + (soon ? 5 : between(spec.after)); }
      if (night && dark < DAY) { night = false; next = Infinity; }
      if (!night || left < 1 || !fair || t < next) return false;
      left--; next = t + between(spec.apart ?? [240, 420]); return true;
    },
    get next() { return left > 0 ? next : Infinity; },
  };
}
