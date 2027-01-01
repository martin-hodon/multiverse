// WHAT FALLING WATER SOUNDS LIKE FROM WHERE YOU STAND (2026-12-31): every jet and sheet the waterworks draw is a voice where
// it lands, as strong as the water it brings and the height it brings it from. Pure: no sound is made here -- the
// environment (sound/environment.js: the beds `roar` and `splash`) plays what this hears.
//   const V = createWaterVoices();
//   V.add({ strands, falls })        // as W.add takes them (waterworks.js)
//   V.heard(x, y, z) -> { roar, splash }     // 0..1: high falls thunder low, jets and lips patter
const CELL = 6, REACH = 260, FULL = 7;   // (voices nearer together than CELL m are one; none is heard over REACH m; how strong is loud)
const HIGH = [2.5, 12];                  // (m: under the first a patter only, over the second all roar)

export function createWaterVoices() {
  const cells = new Map();
  const voice = (x, y, z, h, power) => {
    const key = `${Math.round(x / CELL)},${Math.round(z / CELL)}`, share = Math.min(1, Math.max(0, (h - HIGH[0]) / (HIGH[1] - HIGH[0])));
    const c = cells.get(key) ?? cells.set(key, { x, y, z, roar: 0, splash: 0 }).get(key);
    c.roar += power * share; c.splash += power * (1 - share);
  };
  return {
    add({ strands = [], falls = [] }) {
      for (const f of falls) { const w = Math.hypot(f.b[0] - f.a[0], f.b[2] - f.a[2]); voice((f.a[0] + f.b[0]) / 2, f.a[1] - f.h, (f.a[2] + f.b[2]) / 2, f.h, w * f.h); }
      // (a jet lands with the speed of its whole drop: up as high as it is thrown, down as far as it falls)
      for (const s of strands) { const h = (9.81 * s.secs - s.v[1]) ** 2 / 19.62; voice(s.p[0] + s.v[0] * s.secs, s.p[1], s.p[2] + s.v[2] * s.secs, h * .4, 12 * s.r * h); }
    },
    heard(x, y, z) {
      let roar = 0, splash = 0;
      for (const c of cells.values()) {
        const d2 = (c.x - x) ** 2 + (c.z - z) ** 2 + (c.y - y) ** 2; if (d2 > REACH * REACH) continue;
        const near = (1 - Math.sqrt(d2) / REACH) / (9 + d2); roar += c.roar * near; splash += c.splash * near * (d2 < 6400 ? 1 - d2 / 6400 : 0);   // (the patter's high notes are gone sooner)
      }
      return { roar: 1 - Math.exp(-roar * FULL), splash: 1 - Math.exp(-splash * FULL / 2) };
    },
    get count() { return cells.size; },
  };
}
