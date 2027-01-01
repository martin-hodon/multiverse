// THE OPEN CHECK (2026-12-31): a station's hall, an airport, a crossroads are ITEMS in a site (arch/fields.js walkedAsm): one
// walks up to them and in, no box round the whole shuts them. Each site that holds things larger than BIG m2 is walked from
// the open land about it, a step up or down at a time: of each such thing LEAST of the ground must be come to; and the
// halls named here are walked through floor by floor (architecture.js archAccess).
//     node test/opencheck.mjs [name ...]
import { load, archNames, argWords } from "./nodeenv.mjs";
const { archAccess, archAssembly } = await load("code/js/arch/architecture.js"), { itemOf } = await load("code/js/arch/assemble.js"), { wallCells, wallField, floorTris, floorField } = await load("code/js/arch/fields.js");
const BIG = 400, LEAST = .6, STEP = .5, PACE = .5, FINE = 5, HALLS = ["village/air-terminal", "village/bus-station"], which = argWords(); let n = 0, bad = 0;
const boundsOf = (p) => itemOf(p.item).bounds, size = (p) => { const { lo, hi } = boundsOf(p); return (hi[0] - lo[0]) * (hi[2] - lo[2]); };
const placed = (p) => { const [yaw, X, , Z] = p.instances[0], c = Math.cos(yaw), s = Math.sin(yaw); return (x, z) => [x * c + z * s + X, -x * s + z * c + Z]; };

// every place (PACE apart, in the box) come to on foot from its rim: a set of "i,j"
function walk(asm, [x0, z0, x1, z1]) {
  const walls = wallField(wallCells(asm), []), floors = floorField(floorTris(asm)), nx = Math.ceil((x1 - x0) / PACE), nz = Math.ceil((z1 - z0) / PACE), seen = new Set(), todo = [];
  const foot = (x, z, top) => Math.max(0, ...(floors(x, z) || []).filter((h) => h <= top));
  const visit = (i, j, y) => { const k = `${i},${j},${Math.round(y * 2)}`; if (!seen.has(k)) { seen.add(k); todo.push([i, j, y]); } };
  for (let i = 0; i <= nx; i++) { visit(i, 0, 0); visit(i, nz, 0); }
  for (let j = 0; j <= nz; j++) { visit(0, j, 0); visit(nx, j, 0); }
  while (todo.length) {
    const [i, j, y] = todo.pop();
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      if (i + a < 0 || j + b < 0 || i + a > nx || j + b > nz) continue;
      let h = y, on = true;
      for (let k = 1; on && k <= FINE; k++) { const x = x0 + (i + a * k / FINE) * PACE, z = z0 + (j + b * k / FINE) * PACE; if (walls(x, z, h + STEP, h + 1.7)) on = false; else h = foot(x, z, h + STEP); }
      if (on) visit(i + a, j + b, h);
    }
  }
  const on = new Set([...seen].map((k) => k.slice(0, k.lastIndexOf(",")))); return (x, z) => on.has(`${Math.round((x - x0) / PACE)},${Math.round((z - z0) / PACE)}`);
}

for (const name of archNames({ which })) {
  if (!/^village\//.test(name)) continue;
  const asm = archAssembly(name, {}), large = asm.parts.filter((p) => p.kind === "item" && p.geometry.position.length && size(p) > BIG);
  if (!large.length) continue; n++;
  const corners = large.flatMap((p) => { const { lo, hi } = boundsOf(p), at = placed(p); return [at(lo[0], lo[2]), at(hi[0], lo[2]), at(lo[0], hi[2]), at(hi[0], hi[2])]; }), xs = corners.map((q) => q[0]), zs = corners.map((q) => q[1]);
  const reached = walk(asm, [Math.min(...xs) - 3, Math.min(...zs) - 3, Math.max(...xs) + 3, Math.max(...zs) + 3]);
  for (const p of large) {
    const { lo, hi } = boundsOf(p), at = placed(p); let on = 0, all = 0;
    for (let x = lo[0] + .5; x < hi[0]; x++) for (let z = lo[2] + .5; z < hi[2]; z++) { all++; if (reached(...at(x, z))) on++; }
    if (on < LEAST * all) { bad++; console.log(`${name}: one comes to ${Math.round(100 * on / all)} % of the ground of ${p.item.path}`); }
  }
  if (!HALLS.includes(name)) continue;
  const { levels } = archAccess(name, {}, { cell: .5 }), area = levels.reduce((a, l) => a + l.area, 0), got = levels.reduce((a, l) => a + l.reached, 0);
  if (got < .9 * area) { bad++; console.log(`${name}: ${Math.round(got)} of ${Math.round(area)} m2 of its floors reached`); }
}
console.log(`open: ${n} sites with great things in them, ${bad} shut`); process.exit(bad ? 1 : 0);
