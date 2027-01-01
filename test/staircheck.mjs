// THE STAIR CHECK (2026-12-29): nobody walks off a stair's top. Every landing (a spiral's end, the flat between two flights, the
// floor a stair arrives on) is gone round along its free edges: where the walker gets past one -- no wall, no railing -- the
// floor beyond must be within a step down. Porta Nigra's spirals ended in the open: one leaves them sideways, straight on
// was the drop to the turn below. Asked of the game's own floors and walls, not of what railed them (assemble.js railingsFor).
//     node test/staircheck.mjs [porta-nigra ...]      a line for each edge one falls from: its stair, where, how wide, how deep
import { load, archNames, argWords } from "./nodeenv.mjs";

const { archAssembly, archFloorField, archWallField } = await load("code/js/arch/architecture.js");
const STEP = .1, WIDE = .4, DROP = 1.2, REACH = .45;   // (the walker is .36 m across; a drop he is hurt by; a gap he strides over)

/** a point and a way of a part, in its building's frame */
const placed = ([yaw, X, Y, Z]) => {
  const c = Math.cos(yaw), s = Math.sin(yaw), turn = ([x, z]) => [x * c + z * s, -x * s + z * c];
  return { point: ([x, y, z]) => { const [u, w] = turn([x, z]); return [u + X, y + Y, w + Z]; }, turn };
};

/** how far one falls going out over an edge at p: 0 where something stops one, or a floor is there */
function fallAt(p, out, floors, wall) {
  const past = (d) => [p[0] + out[0] * d, p[2] + out[1] * d];
  for (let d = -.2; d <= REACH; d += .1) if (wall(...past(d), p[1] + .5, p[1] + 1.5)) return 0;
  const below = [.15, .3, REACH].flatMap((d) => floors(...past(d)) ?? []).filter((h) => h < p[1] + .5);
  const fall = p[1] - Math.max(0, ...below);
  return fall > DROP ? fall : 0;
}

/** the stretches of an edge one falls from, wide enough to walk through: [{ at, width, fall }] */
function gapsAlong(a, b, out, floors, wall) {
  const len = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(1, Math.ceil(len / STEP)), gaps = [];
  let from = null, worst = 0;
  for (let k = 0; k <= n; k++) {
    const p = a.map((v, i) => v + (b[i] - v) * (k + .5) / n), fall = k < n ? fallAt(p, out, floors, wall) : 0;
    if (fall) { from ??= k; worst = Math.max(worst, fall); continue; }
    if (from !== null && (k - from) * len / n >= WIDE) gaps.push({ at: a.map((v, i) => v + (b[i] - v) * (from + k) / 2 / n), width: (k - from) * len / n, fall: worst });
    from = null; worst = 0;
  }
  return gaps;
}

let stairs = 0, bad = 0;
const [shard, shards] = (process.env.SHARD ?? "0/1").split("/").map(Number);
for (const name of archNames({ which: argWords() }).filter((_, i) => i % shards === shard)) {
  let landings;
  try { landings = archAssembly(name, {}).parts.filter((p) => p.edges?.length && p.kind !== "railing"); } catch (e) { console.log(`${name}: ERROR ${e.message.slice(0, 160)}`); bad++; continue; }
  if (!landings.length) continue;
  const floors = archFloorField(name, {}), wall = archWallField(name, {});
  for (const part of landings) for (const inst of part.instances) {
    const { point, turn } = placed(inst); stairs++;
    for (const { a, b, n } of part.edges) {
      const o = turn(n), l = Math.hypot(...o) || 1;
      for (const g of gapsAlong(point(a), point(b), [o[0] / l, o[1] / l], floors, wall)) {
        bad++; console.log(`${name}: ${part.name} @${g.at.map((v) => v.toFixed(1))} open ${g.width.toFixed(1)} m wide, ${g.fall.toFixed(1)} m down`);
      }
    }
  }
}
console.log(`${stairs} landings, ${bad} edges one falls from`);
process.exitCode = bad ? 1 : 0;
