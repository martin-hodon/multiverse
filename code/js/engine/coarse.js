// A SMALL THING FROM AFAR: an indexed geometry with the vertices of every `cell`-sized cube run together into one, everything they
// carry -- place, normal, colour, masks -- averaged, and the triangles that shrink to nothing or come twice gone. (A whole
// building's: country/farshape.js, flat-shaded, in a worker.)
//   coarse(geometry, cell) -> geometry (indexed, the same attributes)
import * as THREE from "three";

export function coarse(geo, cell) {
  const P = geo.attributes.position.array, n = geo.attributes.position.count, cubes = new Map(), of = new Uint32Array(n), count = [];
  for (let i = 0; i < n; i++) {
    const key = [0, 1, 2].map((c) => Math.round(P[i * 3 + c] / cell)).join();
    let k = cubes.get(key); if (k === undefined) { cubes.set(key, k = count.length); count.push(0); }
    of[i] = k; count[k]++;
  }
  const seen = new Set(), index = [], I = geo.index.array;
  for (let t = 0; t < I.length; t += 3) {
    const v = [of[I[t]], of[I[t + 1]], of[I[t + 2]]]; if (v[0] === v[1] || v[1] === v[2] || v[0] === v[2]) continue;
    const key = [...v].sort((a, b) => a - b).join(); if (seen.has(key)) continue;
    seen.add(key); index.push(...v);
  }
  const out = new THREE.BufferGeometry();
  for (const [name, a] of Object.entries(geo.attributes)) {
    const s = a.itemSize, sum = new Float32Array(count.length * s);
    for (let i = 0; i < n; i++) for (let c = 0; c < s; c++) sum[of[i] * s + c] += a.array[i * s + c] / count[of[i]];
    out.setAttribute(name, new THREE.BufferAttribute(sum, s));
  }
  out.setIndex(index); out.normalizeNormals(); out.userData = geo.userData;
  return out;
}
