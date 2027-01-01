// THE LAND ON A MAP: a square of it as a small picture, in a map's few colours, lit from the north-west. Pure (the country's own
// is made in its worker, worker.js; the home's on the page).
//   chart({ x, z, S, n }, { h, wet, wood }) -> Uint8ClampedArray (n x n, RGBA)
//     h(x, z) the ground's height, wet(x, z) metres from the water (- in it), wood(x, z) how wooded, 0..1
import { clamp, smoothstep } from "../base/num.js";

const LOW = [205, 211, 160], MID = [222, 207, 158], HIGH = [186, 168, 146], SNOW = [246, 244, 238], WOOD = [138, 164, 107], WATER = [142, 180, 196], SHORE = [96, 134, 152];
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);

export function chart({ x: x0, z: z0, S, n }, { h, wet, wood }) {
  const out = new Uint8ClampedArray(n * n * 4), d = S / n, row = Array.from({ length: 2 }, () => new Float32Array(n + 1));
  const fill = (a, j) => { for (let i = 0; i <= n; i++) a[i] = h(x0 + i * d, z0 + j * d); };
  fill(row[1], 0);
  for (let j = 0; j < n; j++) {
    const [now, next] = [row[1], row[0]]; row[0] = now; row[1] = next; fill(next, j + 1);
    for (let i = 0; i < n; i++) {
      const x = x0 + (i + .5) * d, z = z0 + (j + .5) * d, y = now[i], sd = wet(x, z);
      let c = sd < 0 ? (sd > -d ? SHORE : WATER) : mix(mix(mix(LOW, MID, smoothstep(8, 45, y)), HIGH, smoothstep(60, 140, y)), SNOW, smoothstep(180, 225, y));
      if (sd >= 0) { c = mix(c, WOOD, .85 * wood(x, z)); c = mix(c, [0, 0, 0], clamp(((next[i] - y) + (now[i + 1] - y)) / d * -.55, -.18, .3)); }
      out.set([c[0], c[1], c[2], 255], (j * n + i) * 4);
    }
  }
  return out;
}
