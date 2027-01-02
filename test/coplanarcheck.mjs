// THE COPLANAR CHECK (2026-12-30): two finishes drawn in ONE PLANE, facing the same way, fight for every pixel and flicker
// with each step of the eye. finish.js coverIndex leaves one face where two parts meet in a plane; this looks at what is
// drawn in the end -- each building's faces as its finish gives them -- for whatever still lies on something else.
//
//     node test/coplanarcheck.mjs [words]   SHARD=i/n    # the buildings whose path or finish holds a word (all)
//     GAP=.01 node test/coplanarcheck.mjs                # faces up to a centimetre apart (a report: no fight close by)
import { load, assetKeys, readAsset, argWords, isMain } from "./nodeenv.mjs";
const GAP = +(process.env.GAP ?? .0015), LEAST = +(process.env.LEAST ?? 1.5);   // (metres between the two; square metres of overlap that show: a few specks stay)

const { finishPieces, polyArea, ccw, clipConvex } = await load("code/js/arch/finish.js");
const nameOf = (g) => g.glass ? "glass" : g.rule ? g.rule.pattern ?? g.rule.color ?? "plain" : "stone";

// every triangle drawn, by the way it faces (rounded off the common directions: none on a border between two)
function facing(groups) {
  const by = new Map(), at = (v) => Math.floor(v * 100 + .437);
  groups.forEach((g, gi) => {
    if (g.cast) return;   // (a window's light on a floor lies over it by design)
    for (let i = 0; i < g.pos.length; i += 9) {
      const P = g.pos, u = [P[i + 3] - P[i], P[i + 4] - P[i + 1], P[i + 5] - P[i + 2]], v = [P[i + 6] - P[i], P[i + 7] - P[i + 1], P[i + 8] - P[i + 2]];
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n);
      if (l < 1e-6) continue;
      for (let k = 0; k < 3; k++) n[k] /= l;
      const key = n.map(at).join();
      (by.get(key) ?? by.set(key, []).get(key)).push({ gi, i, n, l, d: n[0] * P[i] + n[1] * P[i + 1] + n[2] * P[i + 2] });
    }
  });
  return by;
}
// the pairs of two finishes no further apart than GAP whose boxes meet: plane by plane, swept along it (a paved court is
// thousands of triangles in one plane)
function* meeting(list) {
  for (let i = 0, j; i < list.length; i = j) {
    for (j = i + 1; j < list.length && list[j].d - list[j - 1].d <= GAP;) j++;
    const plane = list.slice(i, j).sort((a, b) => a.b[0] - b.b[0]);
    if (new Set(plane.map((t) => t.gi)).size < 2) continue;
    let open = [];
    for (const B of plane) {
      open = open.filter((A) => A.b[1] > B.b[0]);
      for (const A of open) if (A.gi !== B.gi && Math.abs(A.d - B.d) <= GAP && A.b[2] < B.b[3] && B.b[2] < A.b[3]) yield [A, B];
      open.push(B);
    }
  }
}
// how far two triangles are from one plane: the most a corner of the smaller stands off the larger's (two planes turned a
// little against each other share a distance from the origin and are far apart where they are)
function gapOf(A, B, groups) {
  const [big, small] = A.l > B.l ? [A, B] : [B, A], P = groups[small.gi].pos;
  return Math.max(...[0, 3, 6].map((o) => Math.abs(big.n[0] * P[small.i + o] + big.n[1] * P[small.i + o + 1] + big.n[2] * P[small.i + o + 2] - big.d)));
}
// one building's overlaps between two finishes: { pair, area, gap, at } each, the largest first
export function overlapsIn(groups) {
  const found = new Map();
  for (const list of facing(groups).values()) {
    if (new Set(list.map((t) => t.gi)).size < 2) continue;
    list.sort((a, b) => a.d - b.d);
    const n0 = list[0].n.map(Math.abs), ax = n0.indexOf(Math.max(...n0)), [p, q] = [[1, 2], [0, 2], [0, 1]][ax];
    for (const t of list) {
      const P = groups[t.gi].pos;
      t.q = ccw([0, 3, 6].map((o) => [P[t.i + o + p], P[t.i + o + q]]));
      t.b = [0, 1].flatMap((k) => { const s = t.q.map((v) => v[k]); return [Math.min(...s), Math.max(...s)]; });
    }
    for (const [A, B] of meeting(list)) {
      const area = Math.abs(polyArea(clipConvex(A.q, B.q))) / n0[ax];
      if (area < 1e-5 || gapOf(A, B, groups) > GAP) continue;
      const pair = [A, B].map((t) => nameOf(groups[t.gi])).sort().join(" | "), P = groups[A.gi].pos;
      const f = found.get(pair) ?? found.set(pair, { pair, area: 0, gap: Infinity, most: 0, at: null }).get(pair);
      f.area += area; f.gap = Math.min(f.gap, gapOf(A, B, groups));
      if (area > f.most) { f.most = area; f.at = [0, 1, 2].map((k) => +((P[A.i + k] + P[A.i + 3 + k] + P[A.i + 6 + k]) / 3).toFixed(1)); }
    }
  }
  return [...found.values()].filter((f) => f.area > LEAST).sort((a, b) => b.area - a.area);
}

if (isMain(import.meta.url)) {
  const { archAssembly, FINISHES } = await load("code/js/arch/architecture.js"), { withUses } = await load("code/js/arch/finish.js");
  const { docOf } = await load("code/js/arch/assemble.js");
  const words = argWords(), [si, sn] = (process.env.SHARD ?? "0/1").split("/").map(Number);
  const made = Object.entries(FINISHES).filter(([b]) => b.startsWith("fountains/")).map(([b, F]) => [`finishes/${b}`, { ...F, building: `architecture/${b}` }]);   // (a fountain's: in its recipe)
  const jobs = [...assetKeys("finishes").map((k) => [k, readAsset(k)]), ...made].filter(([k, F]) => F?.building && (!words.length || words.some((w) => k.includes(w) || F.building.includes(w)))).filter((_, i) => i % sn === si);
  let bad = 0, n = 0, not = 0;
  for (const [key, F] of jobs) {
    const b = F.building.replace(/^architecture\//, "");
    const t0 = performance.now();
    let G; try { const A = archAssembly(b, {}); G = finishPieces(A, withUses(F, docOf(b), { finishes: FINISHES, docOf }), { mix: false }).groups; } catch (e) { not++; console.log(`  ${key}: not built -- ${e.message.slice(0, 100)}`); continue; }
    n++;
    if (process.env.TIMES) console.log(`time ${((performance.now() - t0) / 1000).toFixed(1)} ${b}`);
    for (const f of overlapsIn(G)) { bad++; console.log(`${b}: ${f.pair}: ${f.area.toFixed(2)} m2, ${(f.gap * 1000).toFixed(1)} mm apart, at ${f.at}`); }
  }
  console.log(`${n} buildings, ${not} not built, ${bad} pairs of finishes in one plane`);
  console.log(bad ? "FAIL" : "PASS");
  process.exit(bad ? 1 : 0);
}
