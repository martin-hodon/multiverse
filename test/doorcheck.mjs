// THE DOOR CHECK (2026-12-01): nothing stands just inside a door -- a stair run up behind the doorway, a table set
// across it, a pier left in the arcade's mouth (the school's stair stood behind its door until this looked). For every
// village asset and dwelling, each door marker: the point `IN` metres in from the doorway (toward the building's
// middle, along the axis the door faces: town.js doorNormal's -- a marker turned 90 degrees faces along x, else along
// z) at 1 m above its sill, against every part's copies, each its own box; a part whose box holds the doorway itself is
// the wall the door is cut in, and is passed over. Only for buildings whose doors face out from their middle, as the
// town's do: a palace's doors onto its own courts (Versailles' wings) face inward, and read as blocked here.
//
//     node test/doorcheck.mjs            # FAIL if anything blocks a door
//     node test/doorcheck.mjs village/x  # just these
import { load, assetKeys, isMain } from "./nodeenv.mjs";

const IN = 0.8, UP = 1.0;
const { archAssembly } = await load("code/js/arch/architecture.js");
const list = (dir) => assetKeys(`architecture/${dir}`).map((k) => k.slice(13));
const names = process.argv.length > 2 ? process.argv.slice(2) : [...list("village"), ...list("dwellings")];

// a part copy's box: its geometry turned by the copy's yaw and moved to it (instances [yaw, x, y, z])
function boxes(p) {
  const pos = p.geometry?.position; if (!pos?.length) return [];
  return (p.instances ?? [[0, 0, 0, 0]]).map((q) => {
    const [yaw, x, y, z] = q.length === 4 ? q : [0, 0, 0, 0], c = Math.cos(yaw), s = Math.sin(yaw), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let i = 0; i < pos.length; i += 3) {
      const v = [x + pos[i] * c + pos[i + 2] * s, y + pos[i + 1], z - pos[i] * s + pos[i + 2] * c];
      for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], v[k]); hi[k] = Math.max(hi[k], v[k]); }
    }
    return [lo, hi];
  });
}
// is the point within the part's own solid (a pier of a gate that stands askew: its box holds the passage, its stone does
// not)? the faces met going straight up from it, in each copy: an odd number, it is inside
function within(part, pt) {
  const pos = part.geometry?.position, idx = part.geometry?.index; if (!pos?.length || !idx) return true;
  return (part.instances ?? [[0, 0, 0, 0]]).some((q) => {
    const [yaw, X, Y, Z] = q, c = Math.cos(yaw), s = Math.sin(yaw), dx = pt[0] - X, dz = pt[2] - Z, x = dx * c - dz * s + 1.3e-5, y = pt[1] - Y, z = dx * s + dz * c + 2.7e-5; let n = 0;
    for (let k = 0; k < idx.length; k += 3) {
      const [a, b, d] = [idx[k] * 3, idx[k + 1] * 3, idx[k + 2] * 3], den = (pos[b + 2] - pos[d + 2]) * (pos[a] - pos[d]) + (pos[d] - pos[b]) * (pos[a + 2] - pos[d + 2]); if (Math.abs(den) < 1e-12) continue;
      const u = ((pos[b + 2] - pos[d + 2]) * (x - pos[d]) + (pos[d] - pos[b]) * (z - pos[d + 2])) / den, v = ((pos[d + 2] - pos[a + 2]) * (x - pos[d]) + (pos[a] - pos[d]) * (z - pos[d + 2])) / den;
      if (u >= 0 && v >= 0 && u + v <= 1 && u * pos[a + 1] + v * pos[b + 1] + (1 - u - v) * pos[d + 1] > y) n++;
    }
    return n % 2 === 1;
  });
}
// has the part a face within `r` of the point? (a string course round a whole house: its box holds every room)
function nearby(part, pt, r = .35) {
  const pos = part.geometry?.position, idx = part.geometry?.index; if (!pos?.length || !idx) return true;
  return (part.instances ?? [[0, 0, 0, 0]]).some(([yaw, X, Y, Z]) => {
    const c = Math.cos(yaw), s = Math.sin(yaw), dx = pt[0] - X, dz = pt[2] - Z, p = [dx * c - dz * s, pt[1] - Y, dx * s + dz * c];
    for (let k = 0; k < idx.length; k += 3) if ([0, 1, 2].every((j) => { const v = [0, 1, 2].map((q) => pos[idx[k + q] * 3 + j]); return Math.min(...v) - r < p[j] && Math.max(...v) + r > p[j]; })) return true;
    return false;
  });
}
const inside = ([lo, hi], p, m = 0) => p.every((v, k) => v > lo[k] + m && v < hi[k] - m);

// (one assembly's doors, and those blocked inside, as report lines -- exported: test/asmcheck.mjs runs it over the
//  assemblies it makes once for every check)
export function blockedDoorsOf(n, a) {
  const parts = a.parts ?? a, solid = parts.filter((p) => !p.role).map((p) => [p.name, boxes(p), p]), lines = [];
  let doors = 0;
  for (const d of parts.filter((p) => p.role === "door")) for (const q of d.instances ?? []) {
    const [yaw, x, y, z] = q; doors++;
    const ax = Math.abs(Math.abs(yaw) - Math.PI / 2) < .02, at = [x, y + UP, z];   // (the axis it faces out along, as town.js doorNormal reads it)
    const inP = ax ? [x - Math.sign(x) * IN, y + UP, z] : [x, y + UP, z - Math.sign(z) * IN];
    const hit = solid.filter(([, bs, part]) => bs.some((b) => inside(b, inP, .02) && !inside(b, at, -.15)) && (within(part, inP) || (part.kind !== "prism" && nearby(part, inP)))).map(([nm]) => nm);
    if (hit.length) lines.push(`${n}: door at [${x.toFixed(1)}, ${z.toFixed(1)}] blocked inside by ${hit.join(", ")}`);
  }
  return { doors, lines };
}

if (isMain(import.meta.url)) {
  let bad = 0, doors = 0;
  for (const n of names) {
    let a; try { a = archAssembly(n, {}); } catch (e) { console.log(`${n}: does not build: ${e.message.slice(0, 120)}`); bad++; continue; }
    const r = blockedDoorsOf(n, a); doors += r.doors;
    for (const l of r.lines) { bad++; console.log(l); }
  }
  console.log(`${names.length} buildings, ${doors} doors`);
  console.log(bad ? `${bad} blocked\nFAIL` : "PASS");
  process.exit(bad ? 1 : 0);
}
