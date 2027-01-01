// WHICH OF THE COUNTRY'S TILES COVER THE VIEW (docs/country.md), and nothing else: no scene, no worker -- country.js draws
// what this chooses, test/countrycheck.mjs walks about in it.
//   const cover = makeCover(R);            R: half the home square's side
//   cover.choose(eye, tiles, now) -> { show: [tile], want: [{ key, x, z, S, dist }] nearest first }
//     tiles: key -> tile, those there are; each one still of use gets `used` = now
const LEAST = 180, VIEW = 4300, SPLIT = 1.15;   // (LEAST: the finest tile's side at most, m; VIEW: how far the land reaches; SPLIT: a tile nearer than this times its side is quartered)

export function makeCover(R) {
  let S0 = 2 * R; while (S0 > LEAST) S0 /= 2;
  let top = 2 * R; while (top < VIEW) top *= 2;
  const keyOf = (i, j, S) => `${S.toFixed(1)}:${i},${j}`, sizes = function* () { for (let S = S0; S <= top + 1; S *= 2) yield S; };
  const squareOf = (key) => { const [s, at] = key.split(":"), [i, j] = at.split(",").map(Number), S = [...sizes()].find((v) => v.toFixed(1) === s); return { x: -R + i * S, z: -R + j * S, S }; };

  // from the biggest tiles down, each quartered while the eye is near it (or the home lies in it); a tile whose quarters
  // are not all there yet is shown whole, one not there itself by its quarters if they are
  function choose(eye, tiles, now) {
    const want = [], show = [];
    const visit = (i, j, S) => {   // -> what covers this square now, or null (a gap: whoever is above covers it)
      const x = -R + i * S, z = -R + j * S;
      if (S <= 2 * R + 1 && x > -R - 1 && z > -R - 1 && x + S < R + 1 && z + S < R + 1) return [];   // (the home's own ground)
      const dx = Math.max(x - eye.x, 0, eye.x - x - S), dz = Math.max(z - eye.z, 0, eye.z - z - S), dist = Math.hypot(dx, dz, Math.max(0, eye.y - 200)), key = keyOf(i, j, S), T = tiles.get(key);
      if (dist > VIEW) return [];   // (nothing to cover out there. It was asked for and struck off the list again: never there, so its whole quarter of the land stayed empty)
      const home = S > 2 * R + 1 && x < R - 1 && z < R - 1 && x + S > -R + 1 && z + S > -R + 1;
      if (T) T.used = now;
      if (S > S0 + 1 && (home || dist < S * SPLIT)) {
        const kids = [0, 1, 2, 3].map((k) => visit(2 * i + (k & 1), 2 * j + (k >> 1), S / 2));
        if (kids.every(Boolean)) return kids.flat();
        if (T && !home) return [T];
        const some = kids.filter(Boolean).flat(); return home ? some : null;
      }
      if (T) return [T];
      want.push({ key, x, z, S, dist: dist + S * .15 });
      if (S > S0 + 1) { const kids = [0, 1, 2, 3].map((k) => tiles.get(keyOf(2 * i + (k & 1), 2 * j + (k >> 1), S / 2))); if (kids.every(Boolean)) { for (const q of kids) q.used = now; return kids; } }
      return null;
    };
    const i0 = Math.floor((eye.x - VIEW + R) / top), i1 = Math.floor((eye.x + VIEW + R) / top), j0 = Math.floor((eye.z - VIEW + R) / top), j1 = Math.floor((eye.z + VIEW + R) / top);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) show.push(...(visit(i, j, top) ?? []));
    return { show, want: want.sort((a, b) => a.dist - b.dist) };
  }
  return { S0, SPLIT, VIEW, squareOf, choose };
}
