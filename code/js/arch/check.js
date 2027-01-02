import { cellOf, index, heightOver, upFacing, pointTri, rayIndex, rayHits, rayDist, insideOf } from "./solid.js";
// STAIRS THAT MAKE SENSE: a check over an assembled building (assemble.js) that every stair can be walked.
//
// A stair part carries its WALKING PATH -- every tread's middle and every landing's, with the stair's width -- and
// its FOOT, half a metre before its first riser. Against every OTHER part of the building:
//   headroom   2m clear above every tread, on the walking line and at both edges: nothing between 0.1 and 2.0m
//              over it (a ceiling it climbs into, a floor it passes under, a column it stands against) -- at the
//              edges (a walker's shoulder reaches them) only what hangs over: undersides, not railings or walls
//   inside     the tread is not inside another part's solid (a stair running through a wall: an upward ray from
//              it crosses that part's surface an odd number of times)
//   foot       it starts on a floor -- the ground (the building's own 0) or an up-facing surface within 15cm --
//              with the same 2m clear above
//   approach   before a straight flight's first riser, a strip as deep as the flight is wide (2m at most) is that floor and as
//              clear (room to stand and begin the climb: not a wall, a barrel, a bin) -- neither asked of a copy that
//              begins on another copy of itself (a tread of a stair wound round a wall: it is mid-climb)
// Findings are data: { stair, kind, at: [x, y, z], by }. The check page prints them; a building is right when
// there are none.

export function stairClearance(asm, { head = 2.0 } = {}) {
  const { cells } = index(asm);
  const out = [];
  const near = (x, z) => cells.get(cellOf(x, z)) ?? [];
  for (const s of asm.parts) {
    if (!s.path) continue;
    // (its OWN stone is this copy's -- a stair repeated storey over storey stands on, and passes under, its other copies)
    s.instances.forEach(([yaw, X, Y, Z], inst) => {
      const mine = (t) => t.inst === inst && (t.part.name === s.name || t.part.name === s.name + " newel");
      const c = Math.cos(yaw), sn = Math.sin(yaw);
      const W = ([x, y, z]) => [x * c + z * sn + X, y + Y, -x * sn + z * c + Z];
      const pts = s.path.map((q) => ({ ...q, p: W(q.p) }));
      const report = (kind, at, by) => { if (out.filter((o) => o.stair === s.name).length < 6) out.push({ stair: s.name, kind, at: at.map((v) => +v.toFixed(2)), by }); };
      pts.forEach((q, i) => {
        const o = pts[Math.min(i + 1, pts.length - 1)], pr = pts[Math.max(i - 1, 0)];
        let dx = o.p[0] - pr.p[0], dz = o.p[2] - pr.p[2]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
        const half = Math.max(0, q.w / 2 - .03);   // (at its edges: a walker's shoulder reaches them -- 20cm in, a beam over the edge of a stair's hole went unseen)
        for (const f of [0, -1, 1]) {
          const x = q.p[0] - dz * half * f, z = q.p[2] + dx * half * f, y = q.p[1];
          // headroom: anything over the tread within `head` -- at the EDGES only what hangs over it (an underside: a
          // beam, a slab's edge, a vault), not the stair's own railing or the wall it runs along, standing on the edge
          const rail = (t) => t.part.name.startsWith(s.name + " ") && t.part.name.endsWith("railing");
          for (const t of near(x, z)) {
            if (mine(t) || (f && (upFacing(t) || rail(t)))) continue;
            const h = heightOver(t, x, z);
            if (h !== null && h > y + .1 && h < y + head) { report("headroom", [x, y, z], t.part.name); break; }
          }
          if (f) continue;
          // inside another part's solid: an upward ray crosses its surface an odd number of times
          // (only the triangles over this point can cross the ray: the cell's own list, counted part by part)
          // (the ray is moved a hair off the point: one passing exactly through an edge two triangles share -- a ridge,
          //  a hip -- would count it twice and call the point inside)
          const count = new Map(), rx = x + 1.37e-4, rz = z + 2.71e-4;
          for (const t of near(rx, rz)) {   // the cell the ray passes through, not the point's: at x = -1e-16 they differ
            if (t.part.shell || mine(t)) continue;
            const h = heightOver(t, rx, rz);
            if (h !== null && h > y + .1) count.set(t.part, (count.get(t.part) ?? 0) + 1);
          }
          for (const [part, n] of count) if (n % 2) { report("inside", [x, y, z], part.name); break; }
        }
      });
      // (a copy that begins where another copy of the same stair ends -- one tread of a stair wound round a wall, a
      //  flight repeated end to end -- is mid-climb: its foot is that copy's top)
      const midClimb = s.topOf !== undefined && s.instances.some(([, X2, Y2, Z2], j) => j !== inst && Math.abs(Y2 + s.topOf - (Y + s.foot[1])) < .05 && Math.hypot(X2 - X, Z2 - Z) < 1.5);
      // ARRIVAL: a stair leads somewhere. Past the end of its walk -- its last tread, or the landing it ends on -- the walker
      // steps off onto a floor (another part's up-facing surface within 15cm of the top, or the ground), straight on or to
      // either side; a stair whose top is in the air, or whose landing is a ledge with nothing round it, is found. (A copy
      // that another copy of the same stair carries on from -- a stair wound tread by tread, a flight repeated storey over
      // storey -- arrives on that one.)
      if (pts.length >= 2) {
        const e = pts[pts.length - 1], b = pts[pts.length - 2];
        let ux = e.p[0] - b.p[0], uz = e.p[2] - b.p[2]; const ul = Math.hypot(ux, uz) || 1; ux /= ul; uz /= ul;
        const yTop = e.p[1], reach = (e.landing ? (e.len ?? .9) / 2 : .25) + .35, half = e.w / 2 + .35;
        const goesOn = s.instances.some(([, X2, Y2, Z2], j) => j !== inst && s.foot && Math.abs(Y2 + s.foot[1] - yTop) < .3 && Math.hypot(X2 - X, Z2 - Z) < 1.5 + e.w);
        const floorAt = (x, z, yTop = e.p[1]) => {
          if (Math.abs(yTop) < .05) return true;
          for (const t of near(x, z)) {
            if (mine(t) || !upFacing(t)) continue;
            const h = heightOver(t, x, z);
            if (h !== null && Math.abs(h - yTop) < .15) return true;
          }
          return false;
        };
        const offs = [[ux * reach, uz * reach], [-uz * half, ux * half], [uz * half, -ux * half]];
        // (a staircase's top LANDING is stepped off across any of its free edges -- the floor may begin at its far side,
        //  a landing's width from the middle: probed 35cm past each free edge at the top, along its length)
        const yMax = Math.max(...pts.map((q) => q.p[1]));
        const across = (s.edges ?? []).filter((g) => Math.abs(g.a[1] + Y - yMax) < .05).some((g) => {
          const A = W(g.a), B = W(g.b), nl = Math.hypot(g.n[0], g.n[1]) || 1, nx = g.n[0] / nl, nz = g.n[1] / nl;
          const wx = nx * c + nz * sn, wz = -nx * sn + nz * c;
          return [.1, .3, .5, .7, .9].some((f) => floorAt(A[0] + (B[0] - A[0]) * f + wx * .35, A[2] + (B[2] - A[2]) * f + wz * .35, yMax));
        });
        if (!goesOn && !across && !offs.some(([dx, dz]) => floorAt(e.p[0] + dx, e.p[2] + dz))) report("arrival", e.p, "(nothing to step off onto at the top)");
      }
      if (s.foot && !midClimb) {
        const [x, y, z] = W(s.foot);
        let floor = Math.abs(y) < .05;
        for (const t of near(x, z)) {
          if (mine(t) || !upFacing(t)) continue;
          const h = heightOver(t, x, z);
          if (h !== null && Math.abs(h - y) < .15) { floor = true; break; }
        }
        if (!floor) report("foot", [x, y, z], "(no floor under the foot)");
        for (const t of near(x, z)) {
          if (mine(t)) continue;
          const h = heightOver(t, x, z);
          if (h !== null && h > y + .1 && h < y + head) { report("foot headroom", [x, y, z], t.part.name); break; }
        }
        if (s.approach) {
          const A = s.approach, n = 4;
          let bad = null;
          for (let i = 0; i <= n && !bad; i++) for (let j = 0; j <= n && !bad; j++) {
            const lx = A.x0 + (A.x1 - A.x0) * (.05 + .9 * i / n), lz = A.z0 + (A.z1 - A.z0) * (.05 + .9 * j / n);
            const [px, py, pz] = W([lx, A.y, lz]);
            let fl = Math.abs(py) < .05;
            for (const t of near(px, pz)) {
              if (mine(t)) continue;
              const h = heightOver(t, px, pz);
              if (h === null) continue;
              if (upFacing(t) && Math.abs(h - py) < .15) fl = true;
              else if (h > py + .1 && h < py + head) { bad = [[px, py, pz], t.part.name]; break; }
            }
            if (!bad && !fl) bad = [[px, py, pz], "(no floor before the stair)"];
          }
          if (bad) report("approach", ...bad);
        }
      }
    });
  }
  return out;
}

// OVER DUG GROUND (2027-01-01): where the site opens the ground (`dig`: the rectangles [x0, z0, x1, z1] of its `site.dig`) the
// building's 0 is air, and what stands at that level wants something under it. Judged by the PIECE, a part's corners that hang
// together, not by the part: every balustrade of the Belvedere is one part, so the run left hanging over its sunken
// garden was held up by those on its roof. Findings: { part, inst, kind: "over dig", at } -- one a part's copy.
export function overDig(asm, dig, { tol = .06, band = .15, span = 3 } = {}) {
  if (!dig?.length) return [];
  const { cells } = index(asm), out = [];
  const open = ([x, , z]) => dig.some(([x0, z0, x1, z1]) => x > x0 && x < x1 && z > z0 && z < z1);
  for (const p of asm.parts) {
    if (p.kind === "glass" || !p.geometry?.position?.length) continue;
    const pieces = loosePieces(p.geometry), P = p.geometry.position;
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      const c = Math.cos(yaw), s = Math.sin(yaw), at = (j) => [P[j * 3] * c + P[j * 3 + 2] * s + X, P[j * 3 + 1] + Y, -P[j * 3] * s + P[j * 3 + 2] * c + Z];
      const held = ([x, y, z]) => (cells.get(cellOf(x, z)) ?? []).some((t) => { if (t.part.name === p.name) return false; const h = heightOver(t, x, z); return h !== null && Math.abs(h - y) <= tol; });
      // (a window's frame hangs on its wall, a floor spans from wall to wall: no point of a foot further than `span` from
      //  where the piece is held -- a rail of 45 m between two posts is not)
      const fixed = (v) => (cells.get(cellOf(v[0], v[2])) ?? []).some((t) => t.part.name !== p.name && t.top >= v[1] - tol && t.low <= v[1] + tol && pointTri(v, t) <= tol);
      for (const tris of pieces) {
        const T = tris.map((t) => t.map(at)), lo = T.reduce((m, t) => Math.min(m, t[0][1], t[1][1], t[2][1]), Infinity);
        if (Math.abs(lo) > band) continue;
        const foot = T.filter((t) => t.every((v) => v[1] < lo + .05)).flatMap((t) => strewn(t));
        if (!foot.length || !foot.every(open)) continue;
        const stays = [...foot.filter(held), ...tris.flat().map(at).filter(fixed)];
        if (stays.length && foot.every((q) => stays.some((v) => Math.hypot(q[0] - v[0], q[2] - v[2]) <= span))) continue;
        out.push({ part: p.name, inst, kind: "over dig", at: foot[0].map((v) => +v.toFixed(2)) });
        break;
      }
    });
  }
  return out;
}
// a mesh's triangles, by the pieces that share corners (a corner written twice is one place)
function loosePieces({ position: P, index: I }) {
  const ids = new Map(), up = [], root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  const id = (j) => { const k = [0, 1, 2].map((q) => Math.round(P[j * 3 + q] * 1000)).join(); if (!ids.has(k)) { ids.set(k, up.length); up.push(up.length); } return ids.get(k); };
  const tris = []; for (let k = 0; k < I.length; k += 3) { const t = [I[k], I[k + 1], I[k + 2]], [a, b, c] = t.map(id); up[root(a)] = root(b); up[root(b)] = root(c); tris.push([t, a]); }
  const by = new Map(); for (const [t, a] of tris) { const r = root(a); by.has(r) ? by.get(r).push(t) : by.set(r, [t]); }
  return [...by.values()];
}
// points strewn over a triangle
const strewn = ([a, b, c], n = 5) => Array.from({ length: n * n }, (_, k) => [Math.floor(k / n), k % n]).filter(([i, j]) => i + j < n)
  .map(([i, j]) => { const u = (i + .33) / n, v = (j + .33) / n; return a.map((q, k) => q * (1 - u - v) + b[k] * u + c[k] * v); });

// NOTHING STANDS ON AIR: every copy of every part is carried, down a chain of parts, to the ground. A part rests on
// another where some point of its underside lies ON that part's surface or INSIDE its solid, hangs from one where
// some point of its top does, and is fixed to one where any corner of it touches its surface; it is carried if it stands on the ground (the building's own 0, or below it: a
// bridge's piers in the water) or rests on, or hangs from, a part that is carried. So a drum set on a neck that was
// left out, with its cap sitting on it, is found -- the two hold each other up, and nothing holds them.
// Findings: { part, inst, kind: "floating", at, gap } -- `gap` how far below its underside the nearest surface of
// another part is (null: none at all) -- and "isolated", "open", "on roof" (below).
export function floating(asm, { tol = .03 } = {}) {
  const { cells } = index(asm);
  const kept = new Map();                                    // (a cell's triangles, looked up once, the highest first)
  const near = (x, z) => { const c = cellOf(x, z); let l = kept.get(c); if (!l) kept.set(c, l = [...(cells.get(c) ?? [])].sort((a, b) => b.top - a.top)); return l; };
  const nodes = [];                                          // one per copy of a part
  for (const p of asm.parts) {
    if (p.kind === "glass") continue;                        // (glass sits in its opening's reveal)
    const P = p.geometry.position, I = p.geometry.index, nv = P.length / 3;
    if (!nv) continue;
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      const c = Math.cos(yaw), s = Math.sin(yaw);
      const V = [];
      for (let j = 0; j < nv; j++) V.push([P[j * 3] * c + P[j * 3 + 2] * s + X, P[j * 3 + 1] + Y, -P[j * 3] * s + P[j * 3 + 2] * c + Z]);
      let lo = Infinity, hi = -Infinity;
      for (const v of V) { if (v[1] < lo) lo = v[1]; if (v[1] > hi) hi = v[1]; }
      // the points it could stand on (or hang by): across its whole underside -- every triangle lying in its lowest
      // 5cm, sampled every 40cm (a wall under a roof is a narrow line), not only its corners (an abacus overhangs its capital, an eave its wall) --
      // and the same across its top
      const face = (inBand) => {
        const pts = [];
        for (let k = 0; k < I.length; k += 3) {
          const a = V[I[k]], b = V[I[k + 1]], d = V[I[k + 2]];
          if (!inBand(a[1]) || !inBand(b[1]) || !inBand(d[1])) continue;
          const L = Math.max(Math.hypot(a[0] - b[0], a[2] - b[2]), Math.hypot(b[0] - d[0], b[2] - d[2]), Math.hypot(d[0] - a[0], d[2] - a[2]));
          // (an even count, so the middle of every edge is sampled: a beam resting on one small block at its middle)
          const n = Math.min(60, 2 * Math.max(1, Math.ceil(L / .8)));
          for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) {
            const u = i / n, v = j / n, w = 1 - u - v;
            pts.push([a[0] * w + b[0] * u + d[0] * v, a[1] * w + b[1] * u + d[1] * v, a[2] * w + b[2] * u + d[2] * v]);
          }
        }
        if (!pts.length) for (const v of V) if (inBand(v[1])) pts.push(v);     // (a rim, not a face: its points)
        return pts.length <= 4000 ? pts : Array.from({ length: 4000 }, (_, i) => pts[Math.floor(i * pts.length / 4000)]);
      };
      // (a sample of its corners, strewn by the golden ratio: an even stride falls in step with a mesh built of
      //  repeated sections -- every eighth corner of a rib is on its outer face -- and misses all that touch)
      const every = V.length <= 600 ? V : Array.from({ length: 600 }, (_, i) => V[Math.floor(((i * .6180339887) % 1) * V.length)]);
      // (its centre of mass, as a shell of even thickness: its surface's area-weighted centroid -- OVERHANG, below)
      let ma = 0; const com = [0, 0, 0];
      for (let k = 0; k < I.length; k += 3) {
        const a = V[I[k]], b = V[I[k + 1]], d = V[I[k + 2]];
        const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
        const ar = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx);
        ma += ar; for (let q = 0; q < 3; q++) com[q] += ar * (a[q] + b[q] + d[q]) / 3;
      }
      if (ma > 0) for (let q = 0; q < 3; q++) com[q] /= ma; else V.forEach((v) => { for (let q = 0; q < 3; q++) com[q] += v[q] / V.length; });
      nodes.push({ key: p.name + "#" + inst, part: p.name, inst, kind: p.kind, shell: !!p.shell, ground: lo <= tol, lo, span: hi - lo, every, com, area: ma,
                   cantilever: p.cantilever ?? null,
                   bottom: face((y) => y < lo + .05), top: face((y) => y > hi - .05) });
    });
  }
  // the copies of parts holding a point: their surface passes through it, or it is inside their solid
  // (a SHELL -- a skin of a dome, a roof's sheet -- has no inside: it holds what passes through it, a point whose part
  //  reaches from below its surface to above it -- a lantern set down into a dome's skin)
  const holders = (x, y, z, self, span = 0) => {
    const out = new Set(), count = new Map(), own = self.split("#")[0];
    for (const t of near(x, z)) {
      if (t.top < y - 2 * tol) break;                        // (this one and all after it wholly below: they neither touch the point nor close over it)
      const k = t.key;
      if (k === self) continue;
      const h = heightOver(t, x, z);
      if (h !== null && (Math.abs(h - y) <= tol || (t.part.shell && h > y && h < y + span))) out.add(k);
      if (t.part.shell || t.part.name === own) continue;
      const hr = heightOver(t, x + 1.37e-4, z + 2.71e-4);
      if (hr !== null && hr > y) {
        const c = count.get(t.part.name) ?? { n: 0, insts: new Set() }; c.n++; c.insts.add(t.inst); count.set(t.part.name, c); }
    }
    // (inside a part is counted over ALL its copies: a ring's bays are open slices, closed only together -- so the
    //  holders are the copies whose faces closed it round the point. Not "any copy of it" (2026-12-21): that let one
    //  chhatri set into a parapet carry all forty of its kind standing on air -- their own columns, a part of 40 copies,
    //  held each platform, and one copy of it was carried)
    for (const [k, c] of count) if (c.n % 2) { if (globalThis.__floatAnyCopy) out.add(k + "#*"); else for (const i of c.insts) out.add(k + "#" + i); }   // (__floatAnyCopy: the old rule, to compare)
    return out;
  };
  const kindOf = new Map(asm.parts.map((p) => [p.name, p.kind])), roofy = (k) => kindOf.get(k.slice(0, k.lastIndexOf("#"))) === "roof";
  for (const n of nodes) {
    n.by = new Set(); n.soft = 0; n.hard = 0; n.held = [];
    if (n.ground) continue;
    for (const [x, y, z] of n.bottom) {
      const hs = [...holders(x, y, z, n.key, n.span), ...holders(x, y - tol / 2, z, n.key)];
      for (const k of hs) n.by.add(k);
      if (hs.length) n.held.push([x, z, [...new Set(hs)], "bear"]);
      // (what this point of its foot bears on: masonry, or only a roof -- unless masonry stands right under the roof
      //  there, a flat roof's slab laid on its walls, which carries the parapet over them down onto them)
      if (hs.length) {
        const through = hs.every(roofy) && near(x, z).some((t) => {
          if (t.part.kind === "roof" || t.part.name + "#" + t.inst === n.key) return false;
          const h = heightOver(t, x, z); return h !== null && h < y - tol && h > y - 1.5;
        });
        if (hs.every(roofy) && !through) n.soft++; else n.hard++;
      }
    }
    for (const [x, y, z] of n.top) { const hs = [...holders(x, y, z, n.key), ...holders(x, y + tol / 2, z, n.key)];
      for (const k of hs) n.by.add(k);
      if (hs.length) n.held.push([x, z, hs, "hang"]); }
    // ...or it is fixed to one at the side: a flyer against its pier and its wall, a landing against the walls round
    // it, a rib on its vault -- some corner of it lies on another part's surface
    // (where it touches at the side is kept only for a part that neither bears nor hangs -- OVERHANG weighs it by those)
    const sideOnly = !n.held.length;
    for (const v of n.every) { const at = new Set();
      for (const t of near(v[0], v[2])) {
        if (t.top < v[1] - tol || t.low > v[1] + tol) continue;
        const k = t.key;
        if (k !== n.key && !at.has(k) && (sideOnly || !n.by.has(k)) && pointTri(v, t) <= tol) { n.by.add(k); at.add(k); }
      }
      if (at.size && sideOnly) n.held.push([v[0], v[2], [...at], "side"]); }
  }
  // ...and a part RESTS ON whatever reaches up to it from below: another's top lying on its surface or set into its
  // solid. A roof's own lowest band is its eave, out in the air; what carries it are the beams of its bracket sets,
  // whose tops meet its soffit somewhere up the slope. (Contact is contact: seen from the beam, the roof hangs from it.)
  const byKey = new Map(nodes.map((n) => [n.key, n]));
  for (const b of nodes) for (const [x, y, z] of b.top) for (const k of holders(x, y, z, b.key)) {
    if (k.endsWith("#*")) { for (const n of nodes) if (n.part + "#*" === k && n.key !== b.key) { n.by.add(b.key); n.held?.push([x, z, [b.key], "bear"]); } }
    else { const n = byKey.get(k); if (n) { n.by.add(b.key); n.held?.push([x, z, [b.key], "bear"]); } }
  }
  // carried: on the ground, or held by something carried -- to a fixed point
  const carried = new Set(nodes.filter((n) => n.ground).map((n) => n.key));
  const any = new Set(nodes.filter((n) => n.ground).map((n) => n.part + "#*"));   // (parts with some copy carried)
  for (let changed = true; changed;) {
    changed = false;
    for (const n of nodes) if (!carried.has(n.key) && [...n.by].some((k) => carried.has(k) || any.has(k))) {
      carried.add(n.key); any.add(n.part + "#*"); changed = true;
    }
  }
  if (globalThis.__floatDebug) globalThis.__floatDebug = { nodes, carried };
  const out = [];
  // (where a part that would stand out also touches carried parts at its side -- a ceiling against its wall, a finger on
  //  its hand -- those points carry it too: looked for only then, it is the slow part)
  const sideOf = (n) => { const pts = [];
    for (const v of n.every) for (const t of near(v[0], v[2])) {
      if (t.top < v[1] - tol || t.low > v[1] + tol) continue;
      const k = t.key;
      if (k !== n.key && (carried.has(k) || any.has(t.part.name + "#*")) && pointTri(v, t) <= tol) { pts.push([v[0], v[2]]); break; }
    }
    return pts; };
  out.push(...overhang(nodes, carried, any, sideOf));
  // BUILT FROM THE GROUND UP: the parts are raised in their build order, and each must be carried by what stands
  // already -- the ground, or a part built before it -- as a mason cannot set a lantern before the dome it stands on.
  // A part carried in the end, but only by one built after it, is reported "before support", with the part it
  // waits for; then it counts as built, so what stands on it is not reported again. Parts named alike but for a number
  // ("upper floor 3", "upper floor 7": one floor cut in pieces round its stairwells) are one element: a piece may lean
  // on another piece of it, wherever that one is listed.
  const famOf = (name) => name.replace(/ \d+$/, ""), partOf = (k) => k.slice(0, k.lastIndexOf("#"));
  const rank = new Map(asm.parts.map((p, i) => [p.name, i]));
  const up = new Set(), upAny = new Set(), turns = new Map();
  for (const n of nodes) { if (!turns.has(n.part)) turns.set(n.part, []); turns.get(n.part).push(n); }
  for (const group of turns.values()) {
    const raise = (n) => { up.add(n.key); upAny.add(n.part + "#*"); };
    const kin = (n, k) => famOf(partOf(k)) === famOf(n.part) && (carried.has(k) || any.has(k));
    for (let changed = true; changed;) {
      changed = false;
      for (const n of group) if (!up.has(n.key) && (n.ground || [...n.by].some((k) => up.has(k) || upAny.has(k) || kin(n, k)))) { raise(n); changed = true; }
    }
    const late = group.find((n) => !up.has(n.key) && carried.has(n.key));
    if (late) {
      const after = [...late.by].map(partOf).filter((k) => (rank.get(k) ?? -1) > rank.get(late.part)
        && nodes.some((m) => m.part === k && carried.has(m.key)));
      out.push({ part: late.part, inst: late.inst, kind: "before support", at: late.bottom[0].map((v) => +v.toFixed(2)), gap: null, by: [...new Set(after)].join(", ") });
    }
    for (const n of group) if (carried.has(n.key)) raise(n);
  }
  // A WALL STANDING ALONE: a wall or a ring of walls that touches nothing of the building but the platform under it
  // (it stands, but apart -- a front a metre and a half off the walls it should close)
  for (const n of nodes) {
    if (!["wall", "enclosure"].includes(n.kind)) continue;
    let joined = false;
    // (its corners, and points along its foot: a band round a tower has its corners where two walls of one part
    //  overlap -- inside both copies, an even count, "outside" -- and lies in one wall all along between)
    const foot = n.bottom.length <= 200 ? n.bottom : Array.from({ length: 200 }, (_, i) => n.bottom[Math.floor(i * n.bottom.length / 200)]);
    for (const v of [...n.every, ...foot]) {
      for (const t of near(v[0], v[2])) {
        const k = t.part.name + "#" + t.inst;
        if (k === n.key || t.part.name === "base") continue;
        if (pointTri(v, t) <= tol) { joined = true; break; }
      }
      if (!joined) joined = [...holders(v[0], v[1], v[2], n.key)].some((k) => !k.startsWith("base#"));   // (or set into one)
      if (joined) break;
    }
    if (!joined) out.push({ part: n.part, inst: n.inst, kind: "isolated", at: n.every[0].map((v) => +v.toFixed(2)), gap: null });
  }
  // MASONRY ON A ROOF: a wall, a ring of walls, a drum, a dome is carried down to the ground through walls and piers -- a
  // roof is a covering, spanning the space under it on its rafters, and bears nothing heavier than a dormer's cheek. A
  // masonry part standing (most of its foot) on roofs alone stands on air with a roof drawn over it: the drum of a dome
  // set on the attic roof with no piers under it inside. (Not a band of marble fixed to a wall's face, its foot on the
  // roof against it: it is fixed to the wall.)
  for (const n of nodes) {
    if (!["wall", "enclosure", "ring", "dome"].includes(n.kind) || n.soft < 3 || n.soft <= n.hard) continue;
    // (fixed to masonry up its side -- on its surface or set into it, halfway between its foot and its top, where
    //  what it carries stands: cladding, a band on a wall)
    const ym = n.lo + n.span / 2;
    const clad = n.every.some(([x, , z]) =>
      near(x, z).some((t) => t.part.kind !== "roof" && t.part.name + "#" + t.inst !== n.key && pointTri([x, ym, z], t) <= tol) ||
      [...holders(x, ym, z, n.key)].some((k) => !roofy(k)));
    if (clad) continue;
    out.push({ part: n.part, inst: n.inst, kind: "on roof", at: n.bottom[0].map((v) => +v.toFixed(2)), gap: null });
  }
  // A HALF DOME OPEN TO THE SKY: a semidome's cut face must look into the building (something over it: the roof of
  // the choir it opens into) or be closed by another part (the choir's end wall) -- not stand open above the roofs
  for (const p of asm.parts) {
    if (!p.cut) continue;
    const top = (x) => { for (let i = 0; i + 1 < p.cut.length; i++) { const [x0, y0] = p.cut[i], [x1, y1] = p.cut[i + 1];
      if ((x0 - x) * (x1 - x) <= 0 && x0 !== x1) return y0 + (y1 - y0) * (x - x0) / (x1 - x0); } return 0; };
    const r = Math.max(...p.cut.map(([x]) => x));
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      const c = Math.cos(yaw), sn = Math.sin(yaw), self = p.name + "#" + inst;
      for (let x = -r * .9; x <= r * .9 + 1e-9; x += Math.max(.5, r / 12)) for (let y = .3; y < top(Math.abs(x)) * .95; y += .5) {
        const lx = x, lz = -.05, w = [lx * c + lz * sn + X, y + Y, -lx * sn + lz * c + Z];
        let covered = holders(w[0], w[1], w[2], self).size > 0;
        if (!covered) for (const t of near(w[0], w[2])) {
          if (t.part.name === p.name) continue;
          const h = heightOver(t, w[0], w[2]);
          if (h !== null && h > w[1]) { covered = true; break; }
        }
        if (!covered) { out.push({ part: p.name, inst, kind: "open", at: w.map((v) => +v.toFixed(2)), gap: null }); return; }
      }
    });
  }
  for (const n of nodes) {
    if (carried.has(n.key)) continue;
    let gap = null;
    for (const [x, y, z] of n.bottom) for (const t of near(x, z)) {
      if (t.part.name + "#" + t.inst === n.key) continue;
      const h = heightOver(t, x, z);
      if (h !== null && h < y - tol && (gap === null || y - h < gap)) gap = y - h;
    }
    out.push({ part: n.part, inst: n.inst, kind: "floating", at: n.bottom[0].map((v) => +v.toFixed(2)), gap: gap === null ? null : +gap.toFixed(2) });
  }
  return out;
}

// OVERHANG (2026-12-21): touching is not carrying. The contact check above lets a part be held by ANY point of it that
// touches a carried part -- a corner grazing a parapet's face held up a whole chhatri standing 1.6 m out past the roof's
// edge over the Golden Temple's walkway. Here a part is weighed: its centre of mass (its surface's centroid) must lie,
// seen from above, over what carries it -- inside the outline (convex hull) of the points where it BEARS on a carried
// part, or HANGS from one -- give or take `reach`. A part held only at its SIDE (fixed to a wall's face) may stand out
// from it by `side` (a cornice, an eave board, a corbelled string course); further it needs a bracket or a corbel under it.
// Roofs (their eaves overhang by design), glass and markers are not weighed; a part may say how far it is MEANT to stand
// out -- `"cantilever": 2.5` on a balcony slab, a hoarding, a corbelled turret (its corbels are drawn: the cone under it).
// Findings: { kind: "overhang", part, inst, at: its centre of mass, gap: how far out past its support, by: what holds it }.
export const OVERHANG = { reach: .35, side: .9, minArea: 1 };   // (minArea m2 of surface: a finger, a flag's tassel not weighed)
// NOT WEIGHED: roofs (their eaves overhang by design), glass, markers; railings (fixed along their stair's edge) and
// stairs (the stair checks walk them: carried at their foot, their head and along their wall); and the SHELLS laid on a
// wall's face -- courses, surrounds, tracery, wimpergs: cladding, fixed all over
const UNWEIGHED = new Set(["roof", "glass", "marker", "railing", "flight", "stair", "stairs", "spiral-stair", "staircase", "moulding", "tracery", "wimperg"]);
function overhang(nodes, carried, any, sideOf) {
  const out = [], ok = (k) => carried.has(k) || any.has(k) || (k.endsWith("#*") && any.has(k));
  const seen = new Set();
  for (const n of nodes) {
    if (n.ground || !carried.has(n.key) || n.area < OVERHANG.minArea || UNWEIGHED.has(n.kind) || n.shell || /railing$/.test(n.part)) continue;
    if (n.cantilever === true || seen.has(n.part)) continue;
    const pts = [], sides = [];
    for (const [x, z, hs, how] of n.held) if (hs.some(ok)) (how === "side" ? sides : pts).push([x, z]);
    const [cx, , cz] = n.com;
    const allow = typeof n.cantilever === "number" ? n.cantilever : OVERHANG.reach;
    let gap, how = "bear";
    if (pts.length) {
      gap = hullGap(pts, cx, cz);
      if (gap > allow) { const s = sideOf(n); if (s.length) { gap = Math.min(gap, hullGap([...pts, ...s], cx, cz)); how = "bear+side"; } }
    } else if (sides.length) { gap = hullGap(sides, cx, cz) - OVERHANG.side + OVERHANG.reach; how = "side"; }
    else continue;
    if (gap <= allow) continue;
    seen.add(n.part);   // (one line a part: its copies are alike)
    const by = [...new Set(n.held.filter(([, , hs]) => hs.some(ok)).flatMap(([, , hs]) => hs).map((k) => k.slice(0, k.lastIndexOf("#"))))].slice(0, 3).join(", ");
    out.push({ part: n.part, inst: n.inst, kind: "overhang", at: n.com.map((v) => +v.toFixed(2)), gap: +gap.toFixed(2), by: `${how}: ${by}` });
  }
  return out;
}
// how far (x, z) lies outside the convex hull of `pts` (0 inside; a hull of one point or a line: the distance to it)
export function hullGap(pts, x, z) {
  const P = pts.length > 3000 ? pts.filter((_, i) => i % Math.ceil(pts.length / 3000) === 0) : pts;
  const s = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], hi = [];
  for (const p of s) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
  for (let i = s.length - 1; i >= 0; i--) { const p = s[i]; while (hi.length >= 2 && cr(hi[hi.length - 2], hi[hi.length - 1], p) <= 0) hi.pop(); hi.push(p); }
  const H = [...lo.slice(0, -1), ...hi.slice(0, -1)];
  if (H.length === 0) return 0;
  if (H.length >= 3) { let inside = true; for (let i = 0; i < H.length; i++) if (cr(H[i], H[(i + 1) % H.length], [x, z]) < 0) { inside = false; break; } if (inside) return 0; }
  let d = Infinity;
  for (let i = 0; i < H.length; i++) { const a = H[i], b = H[(i + 1) % H.length], ux = b[0] - a[0], uz = b[1] - a[1], L = ux * ux + uz * uz;
    const t = L ? Math.max(0, Math.min(1, ((x - a[0]) * ux + (z - a[1]) * uz) / L)) : 0; d = Math.min(d, Math.hypot(a[0] + ux * t - x, a[1] + uz * t - z)); }
  return d;
}

// A VAULT IS ABUTTED: an arch pushes out at its feet as well as down, and what it springs from must take that push --
// the mason's rule, from Vitruvius' counterforts to Blondel's construction, that the wall or pier behind a vault's
// springing be some share of its span deep (a quarter for a round barrel on a plain wall; less where the push is
// gathered to piers and buttresses, as a groin vault's is). So from every springing -- a barrel's along both its sides,
// a groin vault's at its four corners, out along each of its two spans, a ring vault's at its bay's middle, out and in
// -- the push is followed out: level, a little above the springing, and from the springing joint falling as the weight
// above turns it down, at two slopes. What lies along it is counted: masonry (inside some part's solid), or air under cover (the next bay,
// whose vault pushes back, or an aisle under its roof), until it reaches the open sky. The deepest of the three is the
// abutment, and it must be a tenth of the span at least (`ratio`): a nave's vault on a 1.4m wall over 9m takes 0.16;
// a vault left leaning on a wall's skin, or springing at a wall's end with nothing past it, takes nothing.
// (Not a Gothic system's vaults -- its flyers are set out from their thrust (gothic.js) -- nor a part built `light`, of
// poles and bark, that pushes nothing.)
// Findings: { part, inst, kind: "thrust", at, gap: the abutment found, need }.
export function abutment(asm, { ratio = .1 } = {}) {
  const idx = rayIndex(asm), out = [];
  for (const p of asm.parts) {
    if (!(p.kind === "groin" || p.kind === "barrel" || (p.kind === "vault" && p.count && p.face)) || p.light || p.abutted) continue;
    const P = p.geometry.position;
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let j = 0; j < P.length; j += 3) {
      x0 = Math.min(x0, P[j]); x1 = Math.max(x1, P[j]); y0 = Math.min(y0, P[j + 1]); y1 = Math.max(y1, P[j + 1]);
      z0 = Math.min(z0, P[j + 2]); z1 = Math.max(z1, P[j + 2]);
    }
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    // the springings, in the part's frame: [x, z, push x, push z, span, side shifts] -- a corner's push followed a hand
    // to either side of it, into the pier it stands on (along a wall's face, or past a wall's end, it would run in no
    // stone at all), the better of the two its abutment
    const at = [];
    if (p.kind === "groin") {
      for (const x of [x0, x1]) for (const z of [z0, z1]) {
        const sx = Math.sign(x - cx), sz = Math.sign(z - cz);
        at.push([x, z, sx, 0, x1 - x0, [[0, .1 * sz], [0, -.1 * sz]]], [x, z, 0, sz, z1 - z0, [[.1 * sx, 0], [-.1 * sx, 0]]]);
      }
    } else if (p.kind === "barrel") {
      for (const z of [z0 + .2, cz, z1 - .2]) for (const x of [x0, x1]) at.push([x, z, Math.sign(x - cx), 0, x1 - x0, [[0, 0]]]);
    } else {
      let rI = Infinity, rO = 0, ax = 0, az = 0;
      for (let j = 0; j < P.length; j += 3) {
        ax += P[j]; az += P[j + 2];
        if (P[j + 1] < y0 + .01) { const r = Math.hypot(P[j], P[j + 2]); rI = Math.min(rI, r); rO = Math.max(rO, r); }
      }
      const a = Math.atan2(az, ax), ux = Math.cos(a), uz = Math.sin(a);
      at.push([ux * rO, uz * rO, ux, uz, rO - rI, [[0, 0]]]);
      if (rI > .5) at.push([ux * rI, uz * rI, -ux, -uz, rO - rI, [[0, 0]]]);   // (and in, onto the ring of piers it springs from inside)
    }
    const rise = Math.min(y1 - y0, p.crown ? p.crown - y0 : Infinity);
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      const c = Math.cos(yaw), s = Math.sin(yaw);
      for (const [lx, lz, dx, dz, span, shifts] of at) {
        const wx = lx * c + lz * s + X, wz = -lx * s + lz * c + Z, d = [dx * c + dz * s, -dx * s + dz * c];
        let best = 0;
        for (const [ox, oz] of shifts) for (const fall of [0, .6, 1.2]) {
          if (best >= span * ratio) break;
          const sx = lx + ox, sz = lz + oz, px = sx * c + sz * s + X, pz = -sx * s + sz * c + Z;
          const o = [px - d[0] * .08, y0 + Y + (fall ? -.05 : Math.min(Math.max(.15, span / 8), rise * .3)), pz - d[1] * .08];
          const T = Math.max(3, Math.min(12, span)), st = .05;
          let depth = 0, free = false;
          for (let t = st; t <= T; t += st) {
            const q = [o[0] + d[0] * t, o[1] - t * fall, o[2] + d[1] * t];
            if (q[1] <= .05) break;                                                   // (down to the ground: carried)
            if (insideOf(idx.cells, q[0], q[1], q[2]).length) { depth += st; continue; }
            // (out under the sky -- the ray nudged off the point as insideOf's is: straight up a bay's middle it can run
            //  exactly along the edges the meshes are split on, and slip between the triangles either side)
            if (rayDist(idx, [q[0] + 1.37e-4, q[1], q[2] + 2.71e-4], [0, 1, 0], 300) === Infinity) { free = true; break; }
          }
          best = Math.max(best, free ? depth : Infinity);
        }
        if (best < span * ratio) {
          out.push({ part: p.name, inst, kind: "thrust", at: [wx, y0 + Y, wz].map((v) => +v.toFixed(2)), gap: +best.toFixed(2), need: +(span * ratio).toFixed(2) });
          return;
        }
      }
    });
  }
  return out;
}

// FURNITURE WITH ROOM ROUND IT: every set of furniture on a floor, in nothing solid and out of the doorways and a stair's
// approach -- the test the assembly fits the furniture by (room.js), asked of what stands now. Findings: { part, inst,
// kind ("floor", "inside", "way"), at, by }; an assembled building has none (what could not stand was moved or left out).
export { furnitureFindings as furnishing } from "./room.js";

// A LINTEL HAS A LENGTH: a flat head is one beam -- a stone, a timber -- laid across its opening, and no quarry or
// forest gives one past a few metres; the Parthenon's architraves span 4.3m from column to column, and wider than
// that a builder turns an arch, or sets pillars in the opening, or corbels brackets out to shorten it. So what counts
// is the FREE span: the longest stretch of the beam's underside with nothing under it -- along the opening, a hand
// under the springing, through the wall's thickness and as much again either side (a pillar standing in the opening,
// a column of a portico before it, a bracket out of a jamb). Over `max` (4.5m) is found: `gap` the free span --
// unless its part is built `light` (poles and laths: no stone), or says what its builders could set (`beam`: the
// Egyptians quarried sandstone architraves of six metres and more for a processional way).
export function lintels(asm, { max = 4.5 } = {}) {
  const out = [];
  let cells = null;
  for (const p of asm.parts) {
    if (!p.lintels?.length || p.light) continue;
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      const c = Math.cos(yaw), s = Math.sin(yaw), W = ([x, z]) => [x * c + z * s, -x * s + z * c];
      const lim = p.beam ?? max;
      for (const { at: [x, y, z], span, e, t } of p.lintels) {
        if (span <= lim + 1e-6) continue;
        cells ??= index(asm).cells;
        const [cx, cz] = W([x, z]), [ex, ez] = W(e), yU = y + Y - .1;
        // (along it every 10cm, jamb to jamb, at five depths from a wall's thickness outside the face to two inside)
        const n = Math.ceil(span / .1), held = [];
        for (let k = 0; k <= n; k++) {
          const u = -span / 2 + span * k / n;
          held.push([-1, -.5, 0, .5, 1, 1.5, 2].some((d) => {
            const px = cx + X + ex * u + ez * d * t, pz = cz + Z + ez * u - ex * d * t;
            return insideOf(cells, px, yU, pz, p.name).length > 0;
          }));
        }
        // (the jambs hold its ends; the free span is the widest stretch between held points)
        let free = 0, last = 0;
        held[0] = held[n] = true;
        for (let k = 1; k <= n; k++) if (held[k]) { free = Math.max(free, (k - last - 1) * span / n); last = k; }
        if (free > lim + 1e-6) out.push({ part: p.name, inst, kind: "lintel", at: [cx + X, y + Y, cz + Z].map((v) => +v.toFixed(2)), gap: +free.toFixed(2), need: lim });
      }
    });
  }
  return out;
}

// THE VAULT IS ROOFED: a groin vault's cells open on each side in an arch -- its lunette -- and a wall must stand in
// that arch, or an arcade under it, up to where the roof takes over. A wall stopped at the vault's springing, under a
// roof set on the vault's crown, leaves every lunette open to the sky the length of the nave. So from the middle of
// every bay, level rays are cast out through its four mouths at two fifths of its rise and four fifths: one that leaves the building
// is a hole IF something stands just under its path where it passes the mouth -- the top of a wall stopped short. (A
// loggia's arch under a vault is open as it should be: under it the air runs down to the floor.)
// Findings: { part, inst, kind: "open vault", at } -- `at` where the ray leaves the vault.
export function vaultsRoofed(asm) {
  const idx = rayIndex(asm), out = [];
  for (const p of asm.parts) {
    if (p.kind !== "groin") continue;
    const P = p.geometry.position;
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let j = 0; j < P.length; j += 3) {
      x0 = Math.min(x0, P[j]); x1 = Math.max(x1, P[j]); y0 = Math.min(y0, P[j + 1]); y1 = Math.max(y1, P[j + 1]);
      z0 = Math.min(z0, P[j + 2]); z1 = Math.max(z1, P[j + 2]);
    }
    const crown = p.crown ?? y1, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      const c = Math.cos(yaw), s = Math.sin(yaw), W = (x, z) => [x * c + z * s + X, -x * s + z * c + Z];
      const [ox, oz] = W(cx, cz);
      // (the four mouths: the ray's way out, and how far from the middle the mouth is; low in the lunette and high)
      for (const f of [.4, .8]) for (const [lx, lz, reach] of [[1, 0, x1 - cx], [-1, 0, cx - x0], [0, 1, z1 - cz], [0, -1, cz - z0]]) {
        const ym = y0 + f * (crown - y0), o = [ox, ym + Y, oz];
        const d = [lx * c + lz * s, 0, -lx * s + lz * c];
        if (rayHits(idx, o, d, 400)) continue;
        // (what stands under the path just past the mouth: a wall's top within the lunette's own height)
        const under = [.1, .3, .6, 1, 1.5].some((k) => {
          const q = [o[0] + d[0] * (reach + k), o[1], o[2] + d[2] * (reach + k)];
          return rayDist(idx, q, [0, -1, 0], ym - y0 + .3) < Infinity;
        });
        if (under) { out.push({ part: p.name, inst, kind: "open vault", at: [o[0] + d[0] * reach, o[1], o[2] + d[2] * reach].map((v) => +v.toFixed(2)) }); return; }
      }
    });
  }
  return out;
}

// A copy of a part where it stands: its corners, its lowest and highest level.
function placed(p, [yaw, X, Y, Z]) {
  const P = p.geometry.position, c = Math.cos(yaw), s = Math.sin(yaw), V = [];
  let lo = Infinity, hi = -Infinity;
  for (let j = 0; j < P.length; j += 3) {
    const y = P[j + 1] + Y;
    V.push([P[j] * c + P[j + 2] * s + X, y, -P[j] * s + P[j + 2] * c + Z]);
    if (y < lo) lo = y; if (y > hi) hi = y;
  }
  return { V, lo, hi };
}

// A WALL STANDS ON ITS WHOLE FOOT (2026-12-27): `overhang` weighs a part's middle, and a tower wider than what is under
// it passes that with one whole wall hanging in the air (Durham's west towers: 9.4 m wide on feet of 7). So every point
// of a high wall's foot must lie, seen from above, inside the outline of the points where it bears -- on something that
// reaches up to it from BELOW (what stands on the tower does not hold it), or that it is built against at its side --
// give or take `reach`. Only what hangs in the OPEN is a finding: air under it, and nothing between it and the sky
// outwards (a partition over a hall, a drum's lining in a roof are the frame's business, which is not drawn). A part that
// is meant to stand out says so (`cantilever`).
// Findings: { kind: "foot in air", part, inst, at: the point furthest out, gap: how far out it is }.
export const FOOTING = { reach: 1, minHeight: 3, kinds: ["wall", "enclosure", "ring"] };
export function footings(asm, { reach = FOOTING.reach, tol = .1 } = {}) {
  const out = [], seen = new Set();
  let cells = null, lows = null, rays = null;
  for (const p of asm.parts) {
    if (!FOOTING.kinds.includes(p.kind) || p.shell || p.cantilever === true) continue;
    const allow = Math.max(reach, p.cantilever ?? 0);
    for (const [inst, place] of p.instances.entries()) {
      const { V, lo, hi } = placed(p, place);
      if (hi - lo < FOOTING.minHeight || lo <= tol || seen.has(p.name)) continue;
      cells ??= index(asm).cells;
      lows ??= new Map(asm.parts.map((q) => [q.name, q.instances.map((at) => placed(q, at).lo)]));
      const foot = footPoints(p.geometry.index, V, lo + .05);
      // (does another part reach up to (x, y, z) from under this one's foot: its surface there, or its solid round it
      // -- or, `touching`, its face built against this one's)
      const held = (x, y, z, touching = false) => {
        const over = new Map();
        for (const t of cells.get(cellOf(x, z)) ?? []) {
          if ((t.part.name === p.name && t.inst === inst) || !(lows.get(t.part.name)[t.inst] < lo - .03)) continue;
          const h = heightOver(t, x, z);
          if ((h !== null && Math.abs(h - y) <= tol) || (touching && pointTri([x, y, z], t) <= tol)) return true;
          const above = heightOver(t, x + 1.37e-4, z + 2.71e-4);
          if (above !== null && above > y && !t.part.shell) over.set(t.part, (over.get(t.part) ?? 0) + 1);
        }
        return [...over.values()].some((n) => n % 2);
      };
      const bears = foot.filter(([x, y, z]) => held(x, y, z));
      if (!bears.length || bears.length === foot.length) continue;                     // (on nothing at all: `floating`'s)
      const beyond = (stand) => {
        const S = stand.map((v) => [v[0], v[2]]);
        return foot.map((q) => ({ q, gap: hullGap(S, q[0], q[2]) })).filter((f) => f.gap > allow).sort((a, b) => b.gap - a.gap);
      };
      if (!beyond(bears).length) continue;
      const stand = [...bears, ...foot.filter(([x, , z]) => [0, .25, .5, .75].some((f) => held(x, lo + (hi - lo) * f, z, true)))];
      const mx = stand.reduce((m, v) => m + v[0], 0) / stand.length, mz = stand.reduce((m, v) => m + v[2], 0) / stand.length;
      const open = ({ q: [x, y, z] }) => {
        rays ??= rayIndex(asm);
        const l = Math.hypot(x - mx, z - mz) || 1, o = [x, y - .3, z];
        return !rayHits(rays, [x, y - .05, z], [0, -1, 0], 1.5) && !rayHits(rays, o, [(x - mx) / l, 0, (z - mz) / l], 200);
      };
      const { q: at, gap } = beyond(stand).find(open) ?? {};
      if (at) { seen.add(p.name); out.push({ part: p.name, inst, kind: "foot in air", at: at.map((v) => +v.toFixed(2)), gap: +gap.toFixed(2) }); }
    }
  }
  return out;
}
// the points of the faces lying under `y`, some 40 cm apart
function footPoints(I, V, y) {
  const pts = new Map(), add = (q) => pts.set(`${q[0].toFixed(1)},${q[2].toFixed(1)}`, q);
  for (let k = 0; k < I.length; k += 3) {
    const a = V[I[k]], b = V[I[k + 1]], d = V[I[k + 2]];
    if (a[1] > y || b[1] > y || d[1] > y) continue;
    const L = Math.max(Math.hypot(a[0] - b[0], a[2] - b[2]), Math.hypot(b[0] - d[0], b[2] - d[2]), Math.hypot(d[0] - a[0], d[2] - a[2]));
    const n = Math.min(60, Math.max(1, Math.ceil(L / .4)));
    for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) { const u = i / n, v = j / n, w = 1 - u - v; add([0, 1, 2].map((q) => a[q] * w + b[q] * u + d[q] * v)); }
  }
  return [...pts.values()];
}

// A ROOF'S END MEETS ITS RIDGE (2026-12-27): the half cone or half pyramid over a choir's end goes on from the ridge of
// the roof before it. One set on the same eaves, as wide, but lower -- or a little apart -- leaves the gable's top
// standing open over it (Naumburg's and Bamberg's choirs). At each end of a gable roof's ridge, what lies just
// beyond is looked at: a roof with the same eaves and width must be there at once, and as high.
// Findings: { kind: "roof step" | "roof gap", part, inst, at: the ridge's end, gap: how much too low | how far off, by }.
export function roofJoins(asm, { tol = .15, far = 1.5 } = {}) {
  const roofs = asm.parts.filter((p) => p.kind === "roof" || p.kind === "dome").flatMap((p) => p.instances.map((at, inst) => ({ p, inst, ...placed(p, at) })));
  const out = [], byKey = new Map(roofs.map((r) => [r.p.name + "#" + r.inst, r]));
  let cells = null;
  for (const r of roofs) {
    const ridge = r.V.filter((v) => v[1] > r.hi - .02), a = ridge[0];
    const far2 = (o) => ridge.reduce((m, v) => (Math.hypot(v[0] - o[0], v[2] - o[2]) > Math.hypot(m[0] - o[0], m[2] - o[2]) ? v : m), o);
    const A = far2(a), B = far2(A), L = Math.hypot(A[0] - B[0], A[2] - B[2]);
    if (L < 2) continue;
    const across = (V, d, E) => Math.max(...V.map((v) => Math.abs((v[0] - E[0]) * d[1] - (v[2] - E[2]) * d[0])));
    for (const [E, F] of [[A, B], [B, A]]) {
      const d = [(E[0] - F[0]) / L, (E[2] - F[2]) / L], wide = across(r.V, d, E);
      if (!r.V.some((v) => v[1] < r.lo + .3 && Math.abs((v[0] - E[0]) * d[0] + (v[2] - E[2]) * d[1]) < .3)) continue;   // (hipped: no gable here)
      cells ??= index(asm).cells;
      for (const s of [.1, .3, .6, 1, far]) {
        const x = E[0] + d[0] * s, z = E[2] + d[1] * s;
        let top = -Infinity, by = null;
        for (const t of cells.get(cellOf(x, z)) ?? []) {
          const key = t.part.name + "#" + t.inst, h = key === r.p.name + "#" + r.inst ? null : heightOver(t, x, z);
          if (h !== null && h > top) { top = h; by = key; }
        }
        if (top < r.lo - .1) continue;                                                 // (nothing at the roof's height yet: further out)
        // (an end roof: the same eaves and width, its own top standing here -- not another gable crossing this one)
        const o = byKey.get(by), like = o && Math.abs(o.lo - r.lo) < .6 && Math.abs(across(o.V, d, E) - wide) < 1
          && o.V.filter((v) => v[1] > o.hi - .02).every((v) => Math.hypot(v[0] - E[0], v[2] - E[2]) < 1);
        if (like && s > .3) out.push({ part: r.p.name, inst: r.inst, kind: "roof gap", at: E.map((v) => +v.toFixed(2)), gap: s, by: o.p.name });
        else if (like && r.hi - o.hi > tol) out.push({ part: r.p.name, inst: r.inst, kind: "roof step", at: E.map((v) => +v.toFixed(2)), gap: +(r.hi - o.hi).toFixed(2), by: o.p.name });
        break;
      }
    }
  }
  return out;
}
