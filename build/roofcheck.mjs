// THE ROOF CHECK (2026-12-01): every gable, hip or gablet roof of a village asset or a dwelling over the wall boxes it
// sits on -- a roof turned the wrong way leaves the walls' tops out in the rain, and only a look in the game shows it.
// A roof at yaw 0 has its `width` along x and its `length` along z (its ridge runs z: a ridge along x is yaw pi/2 --
// the forica's was turned wrong, 2026-12-01); its eaves `overhang` beyond both. The walls under it: the `box` parts
// named "...wall..." whose tops are within 0.35 m of the roof's foot and which it overlaps; any of them more than 5 cm
// out from under the roof's plan fails. Read from the JSON (numbers only: a roof or a wall written as an expression,
// or a component's, is not judged).
//
//     node build/roofcheck.mjs                 # village/ and dwellings/
//     node build/roofcheck.mjs village/forica  # assets whose path holds that
import { assetKeys, readAsset, argWords, isNum } from "./nodeenv.mjs";

const TOL = 0.05, num = isNum;
const which = argWords();
const files = ["village", "dwellings"].flatMap((d) => assetKeys(`architecture/${d}`)).map((k) => k.slice(13))
  .filter((k) => !which.length || which.some((w) => k.includes(w.replace(/^architecture\//, ""))));
// a part's plan rectangle turned by yaw: [x0, x1, z0, z1] (width along x, length along z at yaw 0)
const rectOf = (x, z, yaw, w, l, out = 0) => {
  const c = Math.abs(Math.cos(yaw)), s = Math.abs(Math.sin(yaw)), hx = (w * c + l * s) / 2 + out, hz = (w * s + l * c) / 2 + out;
  return [x - hx, x + hx, z - hz, z + hz];
};
let bad = 0, roofs = 0;
for (const k of files) {
  const doc = readAsset("architecture/" + k);
  if (!doc?.parts || Array.isArray(doc.parts)) continue;
  const walls = [];
  for (const [n, p] of Object.entries(doc.parts)) {
    if (p?.type !== "box" || !n.includes("wall") || ![p.width, p.length, p.height].every(num)) continue;
    for (const a of p.at ?? []) if (a.slice(0, 4).every(num)) walls.push({ n, r: rectOf(a[0], a[2], a[3], p.width, p.length), top: a[1] + p.height });
  }
  for (const [n, p] of Object.entries(doc.parts)) {
    if (p?.type !== "roof" || !["gable", "hip", "gablet"].includes(p.form) || !num(p.width) || !num(p.length)) continue;
    const o = num(p.overhang) ? p.overhang : 0;
    for (const a of p.at ?? []) {
      if (!a.slice(0, 4).every(num)) continue;
      roofs++;
      const R = rectOf(a[0], a[2], a[3], p.width, p.length, o);
      for (const w of walls) {
        const [x0, x1, z0, z1] = w.r;
        if (Math.abs(w.top - a[1]) > 0.35 || x0 >= R[1] || x1 <= R[0] || z0 >= R[3] || z1 <= R[2]) continue;
        const out = Math.max(R[0] - x0, x1 - R[1], R[2] - z0, z1 - R[3]);
        if (out > TOL) { bad++; console.log(`${k}: roof "${n}" (yaw ${a[3].toFixed(2)}) leaves "${w.n}" ${out.toFixed(2)} m out -- turned the wrong way? (yaw 0: length along z)`); }
      }
    }
  }
}
console.log(`${files.length} assets, ${roofs} roofs`);
console.log(bad ? `${bad} walls out from under their roofs\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
