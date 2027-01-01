// FINISHES: what a building's surfaces are made of -- its floors, its walls inside and out, its ceilings and vaults, its
// roofs -- as RULES over the assembled building (assets/finishes/<building>.json), and the texture coordinates each
// surface is patterned by. The patterns themselves are patterns.js; the game's material is architecture.js.
//
// A rule is what it matches and what it gives, and the FIRST rule that matches a piece of surface wins:
//   match   parts: a part's name (its name less a trailing number, a tail of a nested name -- "tent/spire" --, its own
//                  name inside a component, the component's name) or "kind:<kind>", one or a list
//           surface: floor | wall | ceiling | roof     side: in | out
//           below / above: a height (the building's frame, 0 at the ground)     within: [x0, z0, x1, z1] on the plan
//           in: a component's name -- only the parts it made ("propylaia": "propylaia/west portico shafts", ...)
//           reveal: true -- only an opening's REVEAL (its jambs, its sill, its soffit: a face of a wall or a ring's bay
//                  turned square to the wall's own face), false -- never one (a drum's deep oculi, plain in a panelled face)
//   gives   pattern: "family/name", palette, scale (of its tile), turn (degrees), map, align, offset, params, res
//           at: [x, z] (a panel, centred there)  fit: [x0, z0, x1, z1] (a panel made to that size: its params W, H)
//           count: how many tiles round a revolved surface (else as many as fit)
//           -- or a plain stone: color, accent, pat (the old tile patterns: ashlar, marble, tiles...)
// What no rule matches is the building's `stone`.
//   A COMPONENT'S OWN FINISH: { use: "<building>", in: "<part>" } stands for every rule of that building's finish, held to
// the parts of the component part `in` (`in` on each), its heights and plan places moved by where the component stands,
// and last its stone (withUses: a site of buildings -- the Acropolis -- each painted as it is alone).
//
// SURFACE is read from the triangle: up-facing (n.y >= .7) a floor, down-facing a ceiling, else a wall; on a roof or a
// dome, its outside is its roof. SIDE is what the building SAYS: its INTERIORS (parts of type "interior": a nave, an
// aisle up to its roof, a room), a surface being inside when the air just before it is in one -- and a part's own
// `inside`/`outside`. Nothing is guessed from the stone. (docs/patterns.md: the whole of it.)
//   A surface that runs from inside to outside (a platform under a church and out before its door, a tower's face
// inside the aisle's roof and over it) is cut on the interior's outline and at its floor and top; bands (below/above)
// and regions (within, panels) cut what crosses their lines. The cuts are made from the edge's own ends in one order,
// so two triangles sharing an edge cut it at the same point.
//
// MAPPING -- the pattern's (u, v), in metres: `plan` (a floor, a ceiling: u east, v north), `face` (a wall: u along it,
// v up), `revolve` (a dome, a drum, a column, a round roof: u round the part's own axis -- a whole number of tiles round,
// so the rows meet -- and v up the meridian's length on a dome; `meridian` the same in true metres, for a picture; `conformal` with v stretched as u narrows, so a
// star stays a star and only gets smaller toward the crown, as a real dome's lattice does), `slope` (a roof: u along the eave, v up the slope).
// By kind unless the rule says. `align: "part"` sets the tile's foot on the part's foot (a painted beam, a band); `align:
// "above"` on the rule's `above` line (a painted frieze high on a wall). `radial` (an `arch` part's own, by default): u round the
// arch's centre along its middle line, v out from it -- upright stripes become its voussoirs. `whole: true` on a wall: each flat face holds a
// whole number of tiles, stretched to fit, so a painting ends at the room's corner and no picture folds round it.
import { evalNum } from "../base/expr.js";

// a part's names, most particular first: its name, its name less a trailing number ("aisle roof 3"), every tail of a name
// nested in components, longest first ("tent/spire": the spire of every tower's tent, whatever the tower), its own name
// inside a component, the component's name, its kind (architecture.js reads a building's colours by the same list)
export const partNames = (p) => {
  const segs = p.name.split("/"), tails = segs.slice(1, -1).map((_, i) => segs.slice(i + 1).join("/"));
  return [p.name, p.name.replace(/ \d+$/, ""), ...tails, segs[segs.length - 1], segs[0], "kind:" + p.kind];
};
const FLOORLESS = new Set(["roof", "dome", "vault", "groin", "ribs", "pendentives"]);     // (their tops are roofs, not floors)
const ROOFY = new Set(["roof", "dome"]);
// TRIM: a moulding run along a face (a course, a wimperg) is ONE material over all its faces -- its weathered top, its
// drip, its corona's front -- the outside wall's, or what a rule gives it: never a floor's pattern on its top and the
// wall's on its front. Every face of it is a wall, outside.
const TRIM = new Set(["moulding", "wimperg"]);
const STAIRS = new Set(["flight", "staircase", "steps", "spiral-stair", "crepidoma", "base"]);

// ---- inside or out: the building's INTERIORS -------------------------------------------------------------------------
// Which side of a surface is in is not read from the stone: it is SAID, where the building is designed. An interior is
// a space of it -- a nave, an aisle up to its roof, a room, a tower's hall, a gallery -- as a plan and a height (a part
// of type "interior", assemble.js: a marker, carried by every placement as any part is -- a component's copies, the
// base's lift). A surface is inside when the air just before it (30cm off it, along its normal) is in one: so a wall's
// two faces part by themselves, a window's reveals look out with the facade, a platform turns from the nave's floor to
// the pavement before the door on the nave's outline, and a tower's face toward the church is inside up to the aisle's
// roof and out over it. What a part says of itself wins (`inside` / `outside`); a roof's upper face and a dome's outer
// skin are the open air's (a space's box cannot follow a slope).
const TAU = Math.PI * 2, PROBE = .3;
// every interior, placed: its plan's points in the building's frame (and its holes': a court's yard), its floor and its
// top, its box on the plan
export function interiorsOf(asm) {
  const vols = [];
  for (const p of asm.parts) {
    if (p.kind !== "marker" || p.role !== "interior") continue;
    const { pts, holes = [], y0, y1 } = p.data;
    for (const [yaw, X, Y, Z] of p.instances) {
      const c = Math.cos(yaw), s = Math.sin(yaw), at = (q) => q.map(([x, z]) => [x * c + z * s + X, -x * s + z * c + Z]), w = at(pts);
      const xs = w.map((q) => q[0]), zs = w.map((q) => q[1]);
      vols.push({ name: p.name, pts: w, holes: holes.map(at), y0: y0 + Y, y1: y1 + Y, box: [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)] });
    }
  }
  return vols;
}
const inPoly = (pts, x, z) => {   // (even-odd)
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, zi] = pts[i], [xj, zj] = pts[j];
    if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
};
// is a point in an interior: in its plan and none of its holes, between its floor and its top
export function inInterior(vols, x, y, z) {
  for (const v of vols) {
    if (y < v.y0 || y > v.y1 || x < v.box[0] || x > v.box[2] || z < v.box[1] || z > v.box[3]) continue;
    if (inPoly(v.pts, x, z) && !v.holes.some((h) => inPoly(h, x, z))) return true;
  }
  return false;
}
// the planes a surface may pass from one side to the other on: every interior's floor and top (level: axis 1) and the
// walls of its plan (upright, through each edge), each with the stretch of the plan and the heights it bounds
function interiorPlanes(vols) {
  const out = [];
  for (const v of vols) {
    for (const y of [v.y0, v.y1]) out.push({ axis: 1, c: y, box: v.box, y0: y, y1: y });
    for (const ring of [v.pts, ...v.holes]) ring.forEach(([x0, z0], i) => {
      const [x1, z1] = ring[(i + 1) % ring.length], l = Math.hypot(x1 - x0, z1 - z0);
      if (l < 1e-9) return;
      const n = [(z1 - z0) / l, 0, -(x1 - x0) / l];
      out.push({ n, d: n[0] * x0 + n[2] * z0, box: [Math.min(x0, x1), Math.min(z0, z1), Math.max(x0, x1), Math.max(z0, z1)], y0: v.y0, y1: v.y1 });
    });
  }
  return out;
}

// ---- cutting ----------------------------------------------------------------------------------------------------------
// a convex polygon cut by the plane coordinate[axis] = c: the two sides (the point on a cut edge found from the edge's
// ends in one fixed order, so the triangle on the other side of the edge finds the same point)
function cutPoly(poly, axis, c) {
  const lo = [], hi = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length], da = a[axis] - c, db = b[axis] - c;
    if (da <= 0) lo.push(a); if (da >= 0) hi.push(a);
    if ((da < 0 && db > 0) || (da > 0 && db < 0)) {
      const [p, q] = (a[0] < b[0] || (a[0] === b[0] && (a[1] < b[1] || (a[1] === b[1] && a[2] < b[2])))) ? [a, b] : [b, a];
      const t = (c - p[axis]) / (q[axis] - p[axis]), m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t];
      m[axis] = c;
      lo.push(m); hi.push(m);
    }
  }
  return [lo, hi].filter((q) => q.length >= 3);
}
// the lines that may cross a box, in the list's own order (a cut's order decides the pieces): the list is sorted once by
// place on each axis, and only the stretch between the box's two sides is looked at
const sortedLines = new WeakMap(), NO_LINES = [];
function linesIn(lines, lo, hi) {
  let by = sortedLines.get(lines);
  if (!by) {
    by = [0, 1, 2].map((a) => { const l = lines.map((q, i) => [q[1], i]).filter(([, i]) => lines[i][0] === a).sort((p, q) => p[0] - q[0]); return { c: Float64Array.from(l, (q) => q[0]), i: Int32Array.from(l, (q) => q[1]) }; });
    sortedLines.set(lines, by);
  }
  let out = NO_LINES;
  for (let a = 0; a < 3; a++) {
    const { c, i } = by[a], from = lo[a] + 5e-7, to = hi[a] - 5e-7;
    let p = 0, q = c.length;
    while (p < q) { const m = (p + q) >> 1; if (c[m] > from) q = m; else p = m + 1; }
    for (; p < c.length && c[p] < to; p++) { if (out === NO_LINES) out = []; out.push(i[p]); }
  }
  return out.length > 1 ? out.sort((p, q) => p - q) : out;
}
// every cut a polygon crosses: `lines` is [[axis, c], ...]
function cutAll(poly, lines) {
  let polys = [poly];
  // (its box first: a line that misses it misses every piece of it -- a finish of a hundred regions is two hundred lines)
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (const v of poly) for (let a = 0; a < 3; a++) { if (v[a] < lo[a]) lo[a] = v[a]; if (v[a] > hi[a]) hi[a] = v[a]; }
  for (const i of linesIn(lines, lo, hi)) {
    const axis = lines[i][0], c = lines[i][1];
    const next = [];
    for (const q of polys) {
      let mn = Infinity, mx = -Infinity;
      for (const v of q) { if (v[axis] < mn) mn = v[axis]; if (v[axis] > mx) mx = v[axis]; }
      if (c > mn + 1e-6 && c < mx - 1e-6) next.push(...cutPoly(q, axis, c)); else next.push(q);
    }
    polys = next;
  }
  return polys;
}

// ...and by any plane n.p = d (an interior's upright walls): the same two sides, the cut edge's point found from its
// ends in the same fixed order
function cutBy(poly, n, d) {
  const lo = [], hi = [], at = (v) => v[0] * n[0] + v[1] * n[1] + v[2] * n[2] - d;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length], da = at(a), db = at(b);
    if (da <= 0) lo.push(a); if (da >= 0) hi.push(a);
    if ((da < 0 && db > 0) || (da > 0 && db < 0)) {
      const first = a[0] < b[0] || (a[0] === b[0] && (a[1] < b[1] || (a[1] === b[1] && a[2] < b[2])));
      const [p, q, dp, dq] = first ? [a, b, da, db] : [b, a, db, da], t = dp / (dp - dq);
      const m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t];
      lo.push(m); hi.push(m);
    }
  }
  return [lo, hi].filter((q) => q.length >= 3);
}

// ---- a component's own finish -----------------------------------------------------------------------------------------
// every { use, in } rule of `finish` replaced by the rules of finishes[use], each held to the component `in` (a part of
// `doc`, the building; `docOf` finds the used one's), its heights (above, below) raised and its plan places (within, a panel's at and fit) moved by
// where that part stands, and the used finish's stone last -- a used finish's own uses, and its rules' own `in`, nested
// under it. One placement, unturned where the rules have places on the plan (a turned copy would need them turned).
export function withUses(finish, doc, { finishes, docOf }) {
  if (!finish?.rules?.some((r) => r.use)) return finish;
  const rules = finish.rules.flatMap((r) => {
    if (!r.use) return [r];
    const used = finishes[r.use], def = doc?.parts?.[r.in];
    if (!used) throw new Error(`finish rule uses "${r.use}": no such finish`);
    if (!def) throw new Error(`finish rule uses "${r.use}" in "${r.in}": no such part`);
    if ((def.at ?? []).length !== 1 || def.repeat) throw new Error(`"${r.in}": a used finish needs its component placed once`);
    const [x, y, z, yaw] = def.at[0].map((v) => evalNum(v ?? 0, doc.params ?? {}));
    const inner = withUses(used, docOf(r.use), { finishes, docOf }).rules.concat([{ ...(used.stone ?? {}) }]);
    if (yaw && inner.some((q) => q.within || q.at || q.fit)) throw new Error(`"${r.in}" is turned: its finish's plan places would need turning`);
    const moveXZ = (q) => [q[0] + x, q[1] + z, ...(q.length > 2 ? [q[2] + x, q[3] + z] : [])];
    return inner.map((q) => ({ ...q, in: q.in ? `${r.in}/${q.in}` : r.in,
      ...(q.above !== undefined ? { above: q.above + y } : {}), ...(q.below !== undefined ? { below: q.below + y } : {}),
      ...(q.within ? { within: moveXZ(q.within) } : {}), ...(q.at ? { at: moveXZ(q.at) } : {}), ...(q.fit ? { fit: moveXZ(q.fit) } : {}) }));
  });
  return { ...finish, rules };
}

// ---- rules ------------------------------------------------------------------------------------------------------------
const listOf = (v) => v === undefined ? null : Array.isArray(v) ? v : [v];
function compile(rule, sizeOf) {
  const parts = listOf(rule.parts), surf = listOf(rule.surface), side = rule.side ?? null;
  let within = rule.within ?? null;
  // a PANEL: centred at `at` at its own size, or made to the size of `fit`
  let panel = null;
  if (rule.pattern && (rule.at || rule.fit)) {
    const [w, h] = rule.fit ? [rule.fit[2] - rule.fit[0], rule.fit[3] - rule.fit[1]] : sizeOf(rule).map((v) => v * (rule.scale ?? 1));
    const cx = rule.fit ? (rule.fit[0] + rule.fit[2]) / 2 : rule.at[0], cz = rule.fit ? (rule.fit[1] + rule.fit[3]) / 2 : rule.at[1];
    panel = { cx, cz, w, h };
    within = within ?? [cx - w / 2, cz - h / 2, cx + w / 2, cz + h / 2];
  }
  return {
    rule, panel, within,
    needsSide: !!side || (surf ?? []).includes("roof"),
    mayMatch: (names) => (!rule.in || names[0].startsWith(rule.in + "/")) && (!parts || names.some((n) => parts.includes(n))),
    // `at` holds the piece: its names, its surface before its side is known (s0), the side (asked for only when a rule
    // needs it: casting rays is the one dear thing here) and its centre
    test(at) {
      // (a pane is finished only by a rule that names IT -- its own part, or kind:glass -- else it is glass: naming the
      //  component it belongs to (the name before the first "/") paints the walls, not their windows)
      const comp = at.glass && at.names[0].includes("/") ? at.names[0].split("/")[0] : null;
      if (rule.in && !at.names[0].startsWith(rule.in + "/")) return false;
      if (parts && !at.names.some((n) => parts.includes(n) && n !== comp)) return false;
      if (!parts && at.glass) return false;
      const c = at.cen;
      if (rule.below !== undefined && c[1] >= rule.below) return false;
      if (rule.above !== undefined && c[1] < rule.above) return false;
      if (within && (c[0] < within[0] || c[0] > within[2] || c[2] < within[1] || c[2] > within[3])) return false;
      if (rule.reveal !== undefined) {
        // (a wall's face, and a ring bay's, is its own z turned by the copy's yaw: a reveal's normal lies across that)
        const n = at.n, rev = (at.p.kind === "wall" || at.p.kind === "ring") && Math.abs(n[0] * Math.sin(at.yaw) + n[2] * Math.cos(at.yaw)) < .5;
        if (rev !== !!rule.reveal) return false;
      }
      if (surf && !surf.includes(at.surface())) return false;
      if (rule.facing && !listOf(rule.facing).includes(Math.abs(at.n[0]) > Math.abs(at.n[2]) ? (at.n[0] > 0 ? "e" : "w") : (at.n[2] > 0 ? "s" : "n"))) return false;   // (which way a wall looks: one picture to a wall)
      if (side && at.side() !== side) return false;
      // (a CELL of a pane by its shape, and every nth of them: which picture each light gets -- map: "opening")
      if (rule.opening && (!at.glass || at.cell().shape !== rule.opening)) return false;
      if (rule.nth && at.glass && at.cell().nth % rule.nth[0] !== rule.nth[1]) return false;
      return true;
    },
  };
}

// A PART'S FACES: its triangles joined across every edge where the surface bends by less than 25 degrees -- a wall's
// face (holes and all), a dome's skin, a vault's soffit, a roof's slope -- each of which is inside or out as a WHOLE:
// the finish belongs to the element, not to the triangles it happens to be cut into. (Worked out once a part, in its own
// frame; a copy of it only turns it.) For each face: its triangles (largest first), their centres, normals, areas and
// the heights they span.
const faceCache = new WeakMap();
function facesOf(p) {
  let F = faceCache.get(p);
  if (F) return F;
  const P = p.geometry.position, I = p.geometry.index, T = I.length / 3, nv = P.length / 3;
  const nrm = new Float32Array(T * 3), cen = new Float32Array(T * 3), area = new Float32Array(T), up = new Int32Array(T);
  for (let t = 0; t < T; t++) {
    const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, d = I[t * 3 + 2] * 3;
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[d] - P[a], vy = P[d + 1] - P[a + 1], vz = P[d + 2] - P[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz) || 1;
    nrm[t * 3] = nx / l; nrm[t * 3 + 1] = ny / l; nrm[t * 3 + 2] = nz / l; area[t] = l / 2;
    for (let q = 0; q < 3; q++) cen[t * 3 + q] = (P[a + q] + P[b + q] + P[d + q]) / 3;
    up[t] = t;
  }
  const find = (x) => { while (up[x] !== x) { up[x] = up[up[x]]; x = up[x]; } return x; };
  const edges = new Map(), COS = Math.cos(25 * Math.PI / 180), creases = [];
  for (let t = 0; t < T; t++) for (let e = 0; e < 3; e++) {
    const i = I[t * 3 + e], j = I[t * 3 + (e + 1) % 3], key = i < j ? i * nv + j : j * nv + i;
    const o = edges.get(key);
    if (o === undefined) { edges.set(key, t); continue; }
    if (nrm[t * 3] * nrm[o * 3] + nrm[t * 3 + 1] * nrm[o * 3 + 1] + nrm[t * 3 + 2] * nrm[o * 3 + 2] > COS) { const r1 = find(t), r2 = find(o); if (r1 !== r2) up[r1] = r2; }
    else creases.push(t, o);                             // (two faces meet here)
  }
  // ONE FACE IN ONE PLANE: pieces of a flat face that share no edge -- a wall's courses either side of an opening, a
  // tier's seam, the bars of a tracery, met at points that are not each other's corners -- are one face all the same
  // where they lie in one plane and touch: so they are asked once, and are inside or out together
  {
    const flat = new Map();   // (root: [normal, plane distance, box] of a face all of whose triangles face one way)
    for (let t = 0; t < T; t++) {
      const r = find(t), n = [nrm[t * 3], nrm[t * 3 + 1], nrm[t * 3 + 2]];
      let f = flat.get(r);
      if (f === undefined) flat.set(r, f = { n, ok: true, lo: [Infinity, Infinity, Infinity], hi: [-Infinity, -Infinity, -Infinity] });
      if (!f.ok) continue;
      if (n[0] * f.n[0] + n[1] * f.n[1] + n[2] * f.n[2] < .9995) { f.ok = false; continue; }
      for (let e = 0; e < 3; e++) { const i = I[t * 3 + e] * 3; for (let q = 0; q < 3; q++) { f.lo[q] = Math.min(f.lo[q], P[i + q]); f.hi[q] = Math.max(f.hi[q], P[i + q]); } }
    }
    const byPlane = new Map();
    for (const [r, f] of flat) {
      if (!f.ok) continue;
      const i = I[r * 3] * 3, d = f.n[0] * P[i] + f.n[1] * P[i + 1] + f.n[2] * P[i + 2];
      const key = f.n.map((q) => Math.round(q * 40)).join(",") + "," + Math.round(d * 20);
      (byPlane.get(key) ?? byPlane.set(key, []).get(key)).push([r, f, d]);
    }
    const E = .02;
    for (const list of byPlane.values()) for (let a = 0; a < list.length; a++) for (let b = a + 1; b < list.length; b++) {
      const [ra, fa, da] = list[a], [rb, fb, db] = list[b];
      if (Math.abs(da - db) > E || fa.n[0] * fb.n[0] + fa.n[1] * fb.n[1] + fa.n[2] * fb.n[2] < .9995) continue;
      if ([0, 1, 2].some((q) => fa.lo[q] > fb.hi[q] + E || fb.lo[q] > fa.hi[q] + E)) continue;
      const r1 = find(ra), r2 = find(rb); if (r1 !== r2) up[r1] = r2;
    }
  }
  const comp = new Int32Array(T), ids = new Map(), members = [], ylo = new Float32Array(T), yhi = new Float32Array(T);
  for (let t = 0; t < T; t++) {
    const r = find(t);
    let c = ids.get(r);
    if (c === undefined) { ids.set(r, c = members.length); members.push([]); }
    comp[t] = c; members[c].push(t);
    const ys = [P[I[t * 3] * 3 + 1], P[I[t * 3 + 1] * 3 + 1], P[I[t * 3 + 2] * 3 + 1]];
    ylo[t] = Math.min(...ys); yhi[t] = Math.max(...ys);
  }
  for (const l of members) l.sort((x, y) => area[y] - area[x]);   // (largest first: where a face is asked)
  // each face's area, and the faces it meets along a crease (a reveal meets the wall face it pierces)
  const faceArea = new Float64Array(members.length), next = members.map(() => new Set());
  for (let t = 0; t < T; t++) faceArea[comp[t]] += area[t];
  for (let q = 0; q < creases.length; q += 2) { const a = comp[creases[q]], b = comp[creases[q + 1]]; if (a !== b) { next[a].add(b); next[b].add(a); } }
  // ...and its PERIMETER, every edge where it ends (a crease to another face, or the mesh's own edge): with the area, how
  // WIDE it is (2 area / perimeter -- a long strip's width, a square's half side) -- a ledge, or a floor one can stand on
  const facePerim = new Float64Array(members.length), seen = new Map();
  for (let t = 0; t < T; t++) for (let e = 0; e < 3; e++) {
    const i = I[t * 3 + e], j = I[t * 3 + (e + 1) % 3], key = i < j ? i * nv + j : j * nv + i, o = seen.get(key);
    if (o === undefined) { seen.set(key, t); continue; }
    seen.set(key, -1);
    if (o >= 0 && comp[o] !== comp[t]) { const l = Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2]); facePerim[comp[o]] += l; facePerim[comp[t]] += l; }
  }
  for (const [key, t] of seen) if (t >= 0) { const i = Math.floor(key / nv), j = key % nv; facePerim[comp[t]] += Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2]); }
  const faceWidth = faceArea.map((A, c) => 2 * A / (facePerim[c] || 1));
  F = { comp, members, nrm, cen, area, ylo, yhi, P, I, faceArea, faceWidth, next: next.map((x) => [...x]) };
  faceCache.set(p, F);
  return F;
}

// a part's own measures, for mapping round it: its radius and (a dome) its meridian's length at every height
const partInfo = new WeakMap();
function infoOf(p) {
  let f = partInfo.get(p);
  if (f) return f;
  const P = p.geometry.position;
  let R = 0, y0 = Infinity;
  const rows = new Map();
  for (let i = 0; i < P.length; i += 3) {
    const r = Math.hypot(P[i], P[i + 2]); if (r > R) R = r; if (P[i + 1] < y0) y0 = P[i + 1];
    const k = Math.round(P[i + 1] * 100);
    if (!rows.has(k) || rows.get(k) < r) rows.set(k, r);
  }
  const mer = [...rows].sort((a, b) => a[0] - b[0]).map(([k, r]) => [k / 100, r]);
  const S = [0];
  for (let i = 1; i < mer.length; i++) S.push(S[i - 1] + Math.hypot(mer[i][0] - mer[i - 1][0], mer[i][1] - mer[i - 1][1]));
  const along = (y) => {                            // the meridian's length from the foot up to height y (local)
    if (mer.length < 2) return y;
    if (y <= mer[0][0]) return y - mer[0][0];
    for (let i = 1; i < mer.length; i++) if (y <= mer[i][0]) return S[i - 1] + (S[i] - S[i - 1]) * (y - mer[i - 1][0]) / (mer[i][0] - mer[i - 1][0]);
    return S[S.length - 1] + y - mer[mer.length - 1][0];
  };
  // (`along` walks both shells of a thick dome, in and out, which the finishes' scales have grown used to. A picture has to be true: map "meridian" takes the outer one alone)
  const outer = mer.filter((m, i) => mer.slice(i + 1).every((q) => q[1] < m[1]));
  const arc = (y) => { let s = 0; for (let i = 1; i < outer.length; i++) { const a = outer[i - 1], b = outer[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]); if (y <= b[0]) return s + d * Math.max(0, y - a[0]) / (b[0] - a[0]); s += d; } return s; };
  // a roof's slope: the mean sine of its upward faces' pitch (v up a roof is its height over that) -- of the faces
  // mapped up the slope, that is: a flat top is mapped on the plan, and a stepped roof's (a samvarana's courses) would
  // drag the mean down and squeeze its courses
  let sw = 0, ss = 0;
  const I = p.geometry.index;
  for (let k = 0; k < I.length; k += 3) {
    const a = I[k] * 3, b = I[k + 1] * 3, c = I[k + 2] * 3;
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz);
    if (l > 1e-12 && ny / l > .2 && ny / l <= .95) { sw += l; ss += l * Math.sqrt(Math.max(0, 1 - (ny / l) ** 2)); }
  }
  // (the same, a metre up the meridian counting for more as the circle round it narrows: map "conformal")
  const C = [0];
  for (let i = 1; i < mer.length; i++) C.push(C[i - 1] + (S[i] - S[i - 1]) * R / Math.max(R * .08, (mer[i][1] + mer[i - 1][1]) / 2));
  const shrink = (y) => {
    if (mer.length < 2 || y <= mer[0][0]) return y - (mer[0]?.[0] ?? 0);
    for (let i = 1; i < mer.length; i++) if (y <= mer[i][0]) return C[i - 1] + (C[i] - C[i - 1]) * (y - mer[i - 1][0]) / (mer[i][0] - mer[i - 1][0]);
    return C[C.length - 1];
  };
  f = { R, y0, along, arc, shrink, sinSlope: sw > 0 ? Math.max(.2, ss / sw) : 1 };
  partInfo.set(p, f);
  return f;
}

// THE PIECES: every triangle of the building (each copy of each part) cut where it must be, classified, matched and
// mapped. Returns { groups: [{ rule (null: the stone), glass, pos, nor, uv }], stats }. `sizeOf(rule)`: the rule's
// pattern's tile in metres (patterns.js); `seconds`: the budget classification may take before it is abandoned (the
// rest then counts as inside) -- a safeguard, not a setting.
// ---- ONE FACE WHERE TWO PARTS MEET IN A PLANE ------------------------------------------------------------------------
// Two parts whose faces lie in one plane, facing the same way, overlapping -- a floor's edge in a wall's face, a cornice
// in its drum's, two roofs over one corner, two fences' posts at one corner -- draw the same place twice, and the depth
// buffer flips between them (the flicker). So the place is KEPT BY ONE: of each pair of such triangles the larger keeps
// it (the wall's face, not the floor's 5 cm edge; on a tie the part that comes first), and the other has it CUT OUT.
// (A PANE that runs on into the masonry beside its opening loses to it however large it is, 2026-12-30.)
// covers(): for each triangle that loses somewhere, the triangles it loses to -- in a 2D frame of their plane
// (a direction to a hundredth -- and beside the border between two, both: walls turned alike to four decimals fell to either
//  side of one and never met, 2026-12-30)
const stepsOf = (v) => { const s = v * 100, k = Math.round(s), off = s - k; return Math.abs(off) < .47 ? [k] : [k, k + Math.sign(off)]; };
function coverIndex(asm) {
  if (globalThis.location?.search?.includes("nocover")) return new Map();   // (?nocover: without it, to compare)
  const tris = [];   // { o (owner: part + copy), pi, k (triangle), n0..n2, d, A (area), V + ia, ib, id (its 3 pts in V) }
  asm.parts.forEach((p, pi) => {
    if (p.kind === "item" || p.kind === "marker" || !p.geometry?.index) return;
    const P = p.geometry.position, I = p.geometry.index, glass = p.kind === "glass";
    p.instances.forEach(([yaw, X, Y, Z], inst) => {
      // (each vertex placed once a copy, shared by its triangles -- read only; three new arrays a triangle were most of
      //  this index's ~60 MB that lived through the whole building, 2026-12-02; and the placed points in one typed array a
      //  copy, a triangle's normal and corners its own numbers -- the arrays a vertex and two a triangle were ~45 MB more
      //  of a modern town's load garbage, the same sums)
      const c = Math.cos(yaw), s = Math.sin(yaw), V = new Float64Array(P.length), done = new Uint8Array(P.length / 3);
      const W = (j) => { if (!done[j]) { done[j] = 1; V[j * 3] = P[j * 3] * c + P[j * 3 + 2] * s + X; V[j * 3 + 1] = P[j * 3 + 1] + Y; V[j * 3 + 2] = -P[j * 3] * s + P[j * 3 + 2] * c + Z; } return j * 3; };
      for (let k = 0; k < I.length; k += 3) {
        const a = W(I[k]), b = W(I[k + 1]), d = W(I[k + 2]);
        const ux = V[b] - V[a], uy = V[b + 1] - V[a + 1], uz = V[b + 2] - V[a + 2], vx = V[d] - V[a], vy = V[d + 1] - V[a + 1], vz = V[d + 2] - V[a + 2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz);
        if (l < 1e-9) continue;
        const n0 = nx / l, n1 = ny / l, n2 = nz / l;
        tris.push({ o: pi * 4096 + inst, pi, glass, inst, k: k / 3, n0, n1, n2, d: n0 * V[a] + n1 * V[a + 1] + n2 * V[a + 2], A: l / 2, V, ia: a, ib: b, id: d });
      }
    });
  });
  const byN = new Map();
  for (const t of tris) for (const a of stepsOf(t.n0)) for (const b of stepsOf(t.n1)) for (const c of stepsOf(t.n2)) { const key = ((a + 100) * 201 + b + 100) * 201 + c + 100; (byN.get(key) ?? byN.set(key, []).get(key)).push(t); }
  const losers = new Map();   // "pi#inst#k" -> [{ ax, poly2 }]
  const axisOf = (n) => (Math.abs(n[0]) > Math.abs(n[1]) ? (Math.abs(n[0]) > Math.abs(n[2]) ? 0 : 2) : (Math.abs(n[1]) > Math.abs(n[2]) ? 1 : 2));
  const test = (A, B) => {
    if (A.o === B.o || Math.abs(A.d - B.d) > .002 || A.n0 * B.n0 + A.n1 * B.n1 + A.n2 * B.n2 < .9995) return;
    const ax = A.ax, qa = A.q2, qb = B.q2;
    if (!(A.b[0] < B.b[2] - 1e-5 && B.b[0] < A.b[2] - 1e-5 && A.b[1] < B.b[3] - 1e-5 && B.b[1] < A.b[3] - 1e-5)) return;
    {
        if (Math.abs(polyArea(clipConvex(qa, qb))) < 1e-5) return;
        // the larger keeps it; on a tie (within 1%) the part that comes first
        const [win, lose, qw] = (A.glass !== B.glass ? A.glass : B.A > A.A * 1.01 || (Math.abs(B.A - A.A) <= A.A * .01 && B.pi < A.pi)) ? [B, A, qb] : [A, B, qa];
        const key = lose.pi + "#" + lose.inst + "#" + lose.k;
        (losers.get(key) ?? losers.set(key, []).get(key)).push({ ax, w: qw });
    }
  };
  for (const list of byN.values()) {
    if (list.length < 2) continue;
    list.sort((a, b) => a.d - b.d);
    // the plane's own clusters (d within 2mm of the one before), and in each the triangles met through a GRID of their
    // 2D boxes -- a large floor is thousands of triangles of one part in one plane, and all-against-all was minutes
    for (let i0 = 0; i0 < list.length;) {
      let i1 = i0 + 1;
      while (i1 < list.length && list[i1].d - list[i1 - 1].d < .002) i1++;
      const cl = list.slice(i0, i1); i0 = i1;
      if (cl.length < 2 || new Set(cl.map((t) => t.o)).size < 2) continue;
      // (one axis to draw the whole cluster on: a face at 45 degrees is as much x as z, and two of its triangles drawn on
      //  different axes would be compared in coordinates that are not the same -- two towers' faces on one diagonal met)
      const ax0 = axisOf([cl[0].n0, cl[0].n1, cl[0].n2]);
      for (const t of cl) {
        const ax = t.ax = ax0, f = (v) => (ax === 0 ? [v[1], v[2]] : ax === 1 ? [v[0], v[2]] : [v[0], v[1]]);
        t.q2 = ccw([t.ia, t.ib, t.id].map((j) => f([t.V[j], t.V[j + 1], t.V[j + 2]])));
        const xs = t.q2.map((v) => v[0]), ys = t.q2.map((v) => v[1]);
        t.b = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
      }
      if (cl.length <= 48) { for (let i = 0; i < cl.length; i++) for (let j = i + 1; j < cl.length; j++) test(cl[i], cl[j]); continue; }
      const C = Math.max(.5, Math.sqrt(cl.reduce((a, t) => a + (t.b[2] - t.b[0]) * (t.b[3] - t.b[1]), 0) / cl.length)), grid = new Map(), seen = new Set();
      cl.forEach((t, ti) => {
        for (let gx = Math.floor(t.b[0] / C); gx <= Math.floor(t.b[2] / C); gx++) for (let gy = Math.floor(t.b[1] / C); gy <= Math.floor(t.b[3] / C); gy++) {
          const key = gx * 100003 + gy, cell = grid.get(key);
          if (!cell) { grid.set(key, [ti]); continue; }
          for (const tj of cell) {
            if (cl[tj].o === t.o) continue;
            const pk = tj * 1e6 + ti;
            if (seen.has(pk)) continue;
            seen.add(pk); test(cl[tj], t);
          }
          cell.push(ti);
        }
      });
    }
  }
  return losers;
}
export const polyArea = (q) => { let A = 0; for (let i = 0; i < q.length; i++) { const [x1, y1] = q[i], [x2, y2] = q[(i + 1) % q.length]; A += x1 * y2 - x2 * y1; } return A / 2; };
export const ccw = (q) => (polyArea(q) < 0 ? q.slice().reverse() : q);
const boxesMeet = (a, b) => { const ax = a.map((v) => v[0]), ay = a.map((v) => v[1]), bx = b.map((v) => v[0]), by = b.map((v) => v[1]);
  return Math.min(...ax) < Math.max(...bx) - 1e-5 && Math.min(...bx) < Math.max(...ax) - 1e-5 && Math.min(...ay) < Math.max(...by) - 1e-5 && Math.min(...by) < Math.max(...ay) - 1e-5; };
export function clipConvex(subj, clipP) {   // the part of `subj` inside the convex counter-clockwise `clipP` (Sutherland-Hodgman)
  let out = subj;
  for (let i = 0; i < clipP.length && out.length; i++) {
    const [ax, ay] = clipP[i], [bx, by] = clipP[(i + 1) % clipP.length], inp = out; out = [];
    const side = (v) => (bx - ax) * (v[1] - ay) - (by - ay) * (v[0] - ax);
    for (let j = 0; j < inp.length; j++) {
      const P = inp[j], Q = inp[(j + 1) % inp.length], sp = side(P), sq = side(Q);
      if (sp >= 0) out.push(P);
      if ((sp >= 0) !== (sq >= 0)) { const t = sp / (sp - sq); out.push(P.map((v, k) => v + (Q[k] - v) * t)); }
    }
  }
  return out;
}
// a convex polygon (3D, on its plane) less a convex cover: the pieces outside it, each convex -- cut by each of the
// cover's edges in turn (what lies outside an edge goes, what lies inside goes on to the next)
function minusCover(poly, ax, cover) {
  const f = (v) => (ax === 0 ? [v[1], v[2]] : ax === 1 ? [v[0], v[2]] : [v[0], v[1]]);
  const out = [];
  let rest = poly;
  for (let i = 0; i < cover.length && rest.length > 2; i++) {
    const [x0, y0] = cover[i], [x1, y1] = cover[(i + 1) % cover.length];
    const side = (v) => { const [x, y] = f(v); return (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0); };
    const inside = [], outside = [];
    for (let j = 0; j < rest.length; j++) {
      const P = rest[j], Q = rest[(j + 1) % rest.length], sp = side(P), sq = side(Q);
      if (sp >= 0) inside.push(P); if (sp <= 0) outside.push(P);
      if ((sp > 0 && sq < 0) || (sp < 0 && sq > 0)) { const t = sp / (sp - sq), m = P.map((v, k) => v + (Q[k] - v) * t); inside.push(m); outside.push(m); }
    }
    if (outside.length > 2 && Math.abs(polyArea(outside.map(f))) > 1e-7) out.push(outside);
    rest = inside;
  }
  return out;   // (what was left inside every edge is the covered part: dropped)
}

// which way a pane looks out: the side an interior isn't on; where none says, the side that sees more sky (an aisle or a tower has no
// interior of its own, and a tower's window may look over the nave's roof: more of the building ahead of it than behind)
const solidOf = new WeakMap();
function massOf(asm) {
  let m = solidOf.get(asm);
  if (m) return m;
  const out = [];
  for (const p of asm.parts) {
    if (p.kind === "item" || p.kind === "glass" || p.kind === "marker" || p.kind === "tracery" || !p.geometry?.index) continue;
    const P = p.geometry.position, I = p.geometry.index;
    for (const [yaw, X, Y, Z] of p.instances) {
      const c = Math.cos(yaw), s = Math.sin(yaw);
      for (let k = 0; k < I.length; k += 3) {
        const tri = [I[k], I[k + 1], I[k + 2]].flatMap((j) => [P[j * 3] * c + P[j * 3 + 2] * s + X, P[j * 3 + 1] + Y, -P[j * 3] * s + P[j * 3 + 2] * c + Z]);
        const ax = tri[3] - tri[0], ay = tri[4] - tri[1], az = tri[5] - tri[2], bx = tri[6] - tri[0], by = tri[7] - tri[1], bz = tri[8] - tri[2];
        if (Math.hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx) > .05) out.push(...tri);   // (no moulding: but a spire or a vault is many small faces, and sky mustn't leak through it)
      }
    }
  }
  solidOf.set(asm, m = new Float32Array(out));
  return m;
}
function hitAt(T, i, o, d) {                                           // (how far along the ray triangle i lies, or -1)
  const ax = T[i + 3] - T[i], ay = T[i + 4] - T[i + 1], az = T[i + 5] - T[i + 2], bx = T[i + 6] - T[i], by = T[i + 7] - T[i + 1], bz = T[i + 8] - T[i + 2];
  const px = d[1] * bz - d[2] * by, py = d[2] * bx - d[0] * bz, pz = d[0] * by - d[1] * bx, det = ax * px + ay * py + az * pz;
  if (Math.abs(det) < 1e-9) return -1;
  const tx = o[0] - T[i], ty = o[1] - T[i + 1], tz = o[2] - T[i + 2], u = (tx * px + ty * py + tz * pz) / det;
  if (u < 0 || u > 1) return -1;
  const qx = ty * az - tz * ay, qy = tz * ax - tx * az, qz = tx * ay - ty * ax, v = (d[0] * qx + d[1] * qy + d[2] * qz) / det;
  if (v < 0 || u + v > 1) return -1;
  return (bx * qx + by * qy + bz * qz) / det;
}
// THE MASS AS A TREE (2026-12-26): every ray went through every triangle -- 6.7 of Aachen's 10.5 s. The triangles in the
// order of a curve through space (Morton), four to a leaf, and a complete binary tree of boxes over the leaves; a ray goes
// only where it meets a box. The boxes stand 1 mm out, so nothing hitAt would take is missed: the answers are the same.
const treeOf = new WeakMap(), LEAF = 4;
function massTree(T) {
  let t = treeOf.get(T);
  if (t) return t;
  const n = T.length / 9, lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < T.length; i++) { const a = i % 3, v = T[i]; if (v < lo[a]) lo[a] = v; if (v > hi[a]) hi[a] = v; }
  const k = [0, 1, 2].map((a) => 1023 / (hi[a] - lo[a] || 1)), spread = (v) => { v = (v | v << 16) & 0x30000ff; v = (v | v << 8) & 0x300f00f; v = (v | v << 4) & 0x30c30c3; return (v | v << 2) & 0x9249249; };
  const keys = new Float64Array(n);                                     // (the code and the triangle in one number: sorted by code, then by number)
  for (let i = 0; i < n; i++) {
    const j = i * 9, c = (a) => spread(((T[j + a] + T[j + a + 3] + T[j + a + 6]) / 3 - lo[a]) * k[a] | 0);
    keys[i] = (c(0) + c(1) * 2 + c(2) * 4) * 4194304 + i;
  }
  keys.sort();
  const leaves = Math.max(1, Math.ceil(n / LEAF)), size = 2 ** Math.ceil(Math.log2(leaves)), order = new Uint32Array(n), B = new Float64Array(size * 2 * 6);
  for (let i = 0; i < size * 2; i++) for (let a = 0; a < 3; a++) { B[i * 6 + a] = Infinity; B[i * 6 + a + 3] = -Infinity; }
  for (let i = 0; i < n; i++) {
    const j = order[i] = keys[i] % 4194304 * 9, b = (size + (i / LEAF | 0)) * 6;
    for (let v = 0; v < 9; v++) { const a = v % 3, x = T[j + v]; if (x - .001 < B[b + a]) B[b + a] = x - .001; if (x + .001 > B[b + a + 3]) B[b + a + 3] = x + .001; }
  }
  for (let i = size - 1; i > 0; i--) for (let a = 0; a < 3; a++) {
    B[i * 6 + a] = Math.min(B[i * 12 + a], B[i * 12 + 6 + a]); B[i * 6 + a + 3] = Math.max(B[i * 12 + a + 3], B[i * 12 + 6 + a + 3]);
  }
  treeOf.set(T, t = { B, order, size, n, stack: new Int32Array(64) });
  return t;
}
// (every triangle the ray o + t d may meet for t in (0, far()), by its place in T; `each` gives true to stop)
function alongRay(T, o, d, far, each) {
  if (!T.length) return;
  const { B, order, size, n, stack } = massTree(T);
  let top = 0; stack[top++] = 1;
  while (top) {
    const i = stack[--top], b = i * 6;
    let t0 = 0, t1 = far();
    for (let a = 0; a < 3 && t0 <= t1; a++) {
      const p = o[a], v = d[a];
      if (v === 0) { if (p < B[b + a] || p > B[b + a + 3]) t1 = -1; continue; }
      let q = (B[b + a] - p) / v, w = (B[b + a + 3] - p) / v;
      if (q > w) { const x = q; q = w; w = x; }
      if (q > t0) t0 = q; if (w < t1) t1 = w;
    }
    if (!(t0 <= t1)) continue;
    if (i < size) { stack[top++] = i * 2 + 1; stack[top++] = i * 2; continue; }
    const e = Math.min(n, (i - size + 1) * LEAF);
    for (let j = (i - size) * LEAF; j < e; j++) if (each(order[j])) return;
  }
}
const FAR = () => Infinity;
function blocked(T, o, d) {                                            // (does a ray from the pane meet the building?)
  let hit = false;
  alongRay(T, o, d, FAR, (i) => (hit = hitAt(T, i, o, d) > .5));
  return hit;
}
const DOWN = [0, -1, 0];
function groundBelow(T, x, y, z, reach) {                              // (the height of what's under a point within reach, or Infinity)
  let t = reach;
  const o = [x, y, z];   // (one ray for all the triangles: two arrays a triangle were 4 GB of a town's load churn)
  alongRay(T, o, DOWN, () => t, (i) => { const h = hitAt(T, i, o, DOWN); if (h > 0 && h < t) t = h; });
  return t < reach ? y - t : Infinity;
}
function skyAlong(T, o, m) {                                           // (of a fan of rays, level to steep, how many get out)
  const l = Math.hypot(m[0], m[2]) || 1, x = m[0] / l, z = m[2] / l;
  return [[0, 0], [.5, 0], [1.7, 0], [.5, .6], [.5, -.6]].filter(([up, yaw]) => !blocked(T, o, [x * Math.cos(yaw) - z * Math.sin(yaw), up, z * Math.cos(yaw) + x * Math.sin(yaw)])).length;
}
// the mullions before a pane, this copy of it: where the bars of its tracery cross a level, along the pane, as a sorted list
function mullions(asm, p, inst, N, c0, u0, u1, level, rx, rz) {
  const T = asm.parts.find((t) => t.kind === "tracery" && t.name === p.name.replace(/glass$/, "tracery"));
  if (!T?.geometry?.index) return [];
  const [yaw, X, Y, Z] = T.instances[inst] ?? T.instances[0], c = Math.cos(yaw), s = Math.sin(yaw), P = T.geometry.position, I = T.geometry.index, at = [];
  const W = (j) => [P[j * 3] * c + P[j * 3 + 2] * s + X, P[j * 3 + 1] + Y, -P[j * 3] * s + P[j * 3 + 2] * c + Z];
  for (let k = 0; k < I.length; k += 3) {
    const a = W(I[k]), b = W(I[k + 1]), d = W(I[k + 2]), lo = Math.min(a[1], b[1], d[1]), hi = Math.max(a[1], b[1], d[1]);
    if (lo > level || hi < level) continue;
    const m = [(a[0] + b[0] + d[0]) / 3, (a[2] + b[2] + d[2]) / 3];
    if (Math.abs((m[0] - c0[0]) * N[0] + (m[1] - c0[2]) * N[2]) > 1) continue;  // (another window's)
    const u = m[0] * rx + m[1] * rz;
    if (u > u0 + .05 && u < u1 - .05) at.push(u);
  }
  at.sort((x, y) => x - y);
  const out = []; let run = [];
  for (const u of at) { if (run.length && u - run[run.length - 1] > .25) { out.push(run.reduce((x, y) => x + y) / run.length); run = []; } run.push(u); }
  if (run.length) out.push(run.reduce((x, y) => x + y) / run.length);
  return out;
}
// how a light goes up in rows, whatever is painted on them: under the tall figure's build it's panels near square, a long light
// figures one over another. The stone and the leads decide this, and a picture fills what it's given (levels, foot to top)
function rowsOf(y0, y1, w) {
  const a = (y1 - y0) / (w || 1);
  let r = Math.ceil(a / 3.75);
  if (a / r < 2.2) r = Math.max(1, Math.round(a / 1.1));
  return Array.from({ length: r + 1 }, (_, j) => y0 + (y1 - y0) * j / r);
}

// THE LIGHT A WINDOW CASTS (docs/glass.md): its panes that face the sun, carried down the sun's rays to the level face they meet, as a group of their own (`cast`) with the glass's own uvs.
// A ray a couple of metres of window: what the building shades casts nothing, and what meets a wall or a pier first is lost with it. Each pane falls in thirds, and a third that's left its floor is dropped
export function castLight(groups, asm, sun) {
  const T = massOf(asm), lit = new Map(), lands = new Map(), under = new Map(), out = [], down = sun.map((v) => -v);
  const memo = (m, c, size, f) => { const k = c.map((v) => Math.round(v / size)).join(); if (!m.has(k)) m.set(k, f()); return m.get(k); };
  const open = (c) => memo(lit, c, 2, () => !blocked(T, c.map((v, i) => v + sun[i] * 2), sun));   // (from just past the wall's depth, each way: a reveal doesn't count)
  const landing = (c) => memo(lands, c, 2, () => {
    const o = c.map((v, i) => v + down[i] * 2);
    let t = Infinity, at = -1;
    alongRay(T, o, down, () => t, (i) => { const h = hitAt(T, i, o, down); if (h > .01 && (h < t || h === t && i < at)) { t = h; at = i; } });
    if (at < 0) return null;
    const ax = T[at + 3] - T[at], ay = T[at + 4] - T[at + 1], az = T[at + 5] - T[at + 2], bx = T[at + 6] - T[at], by = T[at + 7] - T[at + 1], bz = T[at + 8] - T[at + 2], nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
    return Math.abs(ny) > .9 * Math.hypot(nx, ny, nz) ? o[1] + down[1] * t : null;
  });
  const fall = (v, y) => { const d = (v[1] - y) / sun[1]; return [v[0] - sun[0] * d, y, v[2] - sun[2] * d]; };
  const onFloor = (q) => Math.abs(memo(under, q, .4, () => groundBelow(T, q[0], q[1] + .3, q[2], .6)) - q[1]) < .05;
  for (const g of groups) {
    if (g.rule?.map !== "opening") continue;
    const pos = [], nor = [], uv = [];
    for (let i = 0; i < g.pos.length; i += 9) {
      if (g.nor[i] * sun[0] + g.nor[i + 1] * sun[1] + g.nor[i + 2] * sun[2] < .05) continue;
      const A = [0, 1, 2].map((k) => g.pos.slice(i + k * 3, i + k * 3 + 3)), U = [0, 1, 2].map((k) => g.uv.slice(i / 3 * 2 + k * 2, i / 3 * 2 + k * 2 + 2)), c = [0, 1, 2].map((q) => (A[0][q] + A[1][q] + A[2][q]) / 3);
      if (!open(c)) continue;
      const y = landing(c);
      if (y === null) continue;
      const at = (a, b) => { const k = 3 - a - b; return { q: fall([0, 1, 2].map((q) => (A[0][q] * a + A[1][q] * b + A[2][q] * k) / 3), y), u: [0, 1].map((q) => (U[0][q] * a + U[1][q] * b + U[2][q] * k) / 3) }; };
      for (let a = 0; a < 3; a++) for (let b = 0; a + b < 3; b++) for (const tri of [[at(a, b), at(a + 1, b), at(a, b + 1)], ...(a + b < 2 ? [[at(a + 1, b), at(a + 1, b + 1), at(a, b + 1)]] : [])]) {
        if (!tri.every(({ q }) => onFloor(q))) continue;
        for (const { q, u } of tri) { pos.push(q[0], y + .02, q[2]); nor.push(0, 1, 0); uv.push(u[0], u[1]); }
      }
    }
    if (pos.length) out.push({ rule: g.rule, glass: false, cast: true, pos: new Float32Array(pos), nor: new Float32Array(nor), uv: new Float32Array(uv), parts: new Map() });
  }
  return out;
}

// (a group's floats, grown in place: a Float32Array doubled when full -- not a JS array of doubles, twice the bytes and
//  copied as it grew, all of it garbage once a building is done; 2026-12-02)
const grow = () => ({ a: new Float32Array(768), n: 0 });
// (outgrown or copied out, a buffer is this file's alone: its memory given back at once -- ~55 MB of a modern load's
//  garbage otherwise waiting on V8's full collection)
const free = (a) => { try { a.buffer.transfer?.(0); } catch { /* (not detachable) */ } };
const room = (b, k) => { if (b.n + k > b.a.length) { const a = new Float32Array(b.a.length * 2); a.set(b.a); free(b.a); b.a = a; } };
const put3 = (b, x, y, z) => { room(b, 3); b.a[b.n++] = x; b.a[b.n++] = y; b.a[b.n++] = z; };
const put2 = (b, x, y) => { room(b, 2); b.a[b.n++] = x; b.a[b.n++] = y; };
const done = (b) => { const o = b.a.slice(0, b.n); free(b.a); return o; };

// mix: work out `mixed` (the faces in more than one finish: archcheck.html) -- the game asks for the groups alone
// from, to: only the parts in that stretch of the list (finishpool.js: a building shared out over the processors)
const coverOf = new WeakMap();
export function finishPieces(asm, finish, { sizeOf = () => [1, 1], sun = null, mix: wantMix = true, from = 0, to = Infinity } = {}) {
  const t0 = performance.now(), share = from > 0 || to < asm.parts.length;
  const covered = coverOf.get(asm) ?? coverIndex(asm); if (share) coverOf.set(asm, covered);   // (where another part's face takes this one's place in a plane)
  const rules = (finish?.rules ?? []).map((r) => compile(r, sizeOf));
  const needSide = rules.some((r) => r.needsSide), pictures = rules.some((r) => r.rule.map === "opening");
  const vols = needSide ? interiorsOf(asm) : null, planes = vols ? interiorPlanes(vols) : [];
  // the lines every piece is cut on: bands, regions
  const bands = [...new Set(rules.flatMap((r) => [r.rule.below, r.rule.above]).filter((v) => v !== undefined))].map((c) => [1, c]);
  const regions = rules.filter((r) => r.within).flatMap((r) => [[0, r.within[0]], [0, r.within[2]], [2, r.within[1]], [2, r.within[3]]]);
  const lines0 = [...bands, ...regions];
  const groups = new Map();
  // (what each wall FACE was given, by area: a face that comes out in two finishes is either cut on purpose -- a level
  //  line where it passes from inside to out -- or patchy, a stray piece of another finish in it: `mix`, for the checks)
  const mix = new Map();
  const groupOf = (key, rule, glass) => { let g = groups.get(key); if (!g) groups.set(key, g = { rule, glass, pos: grow(), nor: grow(), uv: rule?.pattern ? grow() : null, parts: new Map() }); return g; };
  // THE PIECE BEING MATCHED, one record for all of them (no object per piece: a building is a hundred thousand of them):
  // its part and copy, normal and centre, and -- asked for only when a rule needs it -- its side and its surface
  const sideOf = () => {
    const { p, n, cen, X, Z } = cur;
    if (!vols || cur.glass) return "out";
    // (a dome's or a round roof's face turned toward its own axis is its underside: inside -- a dome's even rising, a
    //  coffer's step; a vault's only steep, its axis not its placement's; the rest of a dome's skin, and a roof's upper
    //  face, the open air's)
    if (p.kind === "dome" || p.kind === "vault") {
      const toward = n[0] * (cen[0] - X) + n[2] * (cen[2] - Z);
      if (n[1] < (p.kind === "dome" ? .9 : .3) && (toward < 0 || n[1] < -.9)) return "in";
      if (p.kind === "dome") return "out";
    }
    if (p.kind === "roof" && n[1] > .2) return "out";
    // (a vault's face turned down is its ceiling -- a groin's crown may rise past the interior's top, its back never faces down)
    if ((p.kind === "groin" || p.kind === "ribs" || p.kind === "vault") && n[1] < -.5) return "in";
    return inInterior(vols, cen[0] + n[0] * PROBE, cen[1] + n[1] * PROBE, cen[2] + n[2] * PROBE) ? "in" : "out";
  };
  // a triangle's pieces cut where it passes from one side to the other: on the floors, tops and walls of the
  // interiors whose stretch it reaches
  const cutByInteriors = (polys, a, b, d) => {
    const x0 = Math.min(a[0], b[0], d[0]), x1 = Math.max(a[0], b[0], d[0]), z0 = Math.min(a[2], b[2], d[2]), z1 = Math.max(a[2], b[2], d[2]);
    // (N: within PROBE of a plane's stretch, not only on it -- a wall's face just behind an oriel's interior, that sets
    //  in from it by the oriel's wall, probes into it: uncut, all of a long triangle reaching out past the oriel went in)
    const y0 = Math.min(a[1], b[1], d[1]), y1 = Math.max(a[1], b[1], d[1]), E = 1e-6, N = PROBE + E;
    for (const q of planes) {
      if (x1 < q.box[0] - N || x0 > q.box[2] + N || z1 < q.box[1] - N || z0 > q.box[3] + N || y1 < q.y0 - N || y0 > q.y1 + N) continue;
      // (a new list only when the plane cuts one: most planes near a triangle cut none of its pieces, and a list a
      //  plane was 670 MB of a town's load churn)
      let cut = null;
      for (let k = 0; k < polys.length; k++) {
        const poly = polys[k];
        let mn = Infinity, mx = -Infinity;
        for (const v of poly) { const t = q.axis === 1 ? v[1] - q.c : v[0] * q.n[0] + v[2] * q.n[2] - q.d; if (t < mn) mn = t; if (t > mx) mx = t; }
        if (!(mn < -E && mx > E)) { if (cut) cut.push(poly); continue; }
        cut ??= polys.slice(0, k);
        for (const piece of q.axis === 1 ? cutPoly(poly, 1, q.c) : cutBy(poly, q.n, q.d)) cut.push(piece);
      }
      if (cut) polys = cut;
    }
    return polys;
  };
  const lookingOut = (m, c0) => {
    let out = 0;
    if (vols) for (const d of [.6, 1.2, 2.5, 4, 8]) {
      const a = inInterior(vols, c0[0] + m[0] * d, c0[1] + m[1] * d, c0[2] + m[2] * d), b = inInterior(vols, c0[0] - m[0] * d, c0[1] - m[1] * d, c0[2] - m[2] * d);
      if (a !== b) { out = a ? -1 : 1; break; }
    }
    if (!out) {
      const T = massOf(asm), ahead = skyAlong(T, c0, m), behind = skyAlong(T, c0, [-m[0], -m[1], -m[2]]);
      out = ahead !== behind ? (ahead > behind ? 1 : -1) : m[0] * c0[0] + m[2] * c0[2] < 0 ? -1 : 1;
    }
    return out < 0 ? [-m[0], -m[1], -m[2]] : m;
  };
  const cur = {
    p: null, names: null, glass: false, inst: 0, yaw: 0, X: 0, Z: 0, n: null, cen: null, poly: null, tri: 0, surf0: "", sideV: null, surfV: null,
    side: () => cur.sideV ??= sideOf(),
    // (a roof's GABLE -- the vertical end of a gable roof, a verge -- is a wall: it takes the finish of the walls under it)
    surface: () => cur.surfV ??= (ROOFY.has(cur.p.kind) && cur.n[1] > -.2 && !(cur.p.kind === "roof" && Math.abs(cur.n[1]) < .05) ? (cur.side() === "out" ? "roof" : "wall")
                                  : cur.surf0 === "top" ? (cur.side() === "out" ? "roof" : "wall") : cur.surf0),
  };
  const centre = (poly) => {
    let cx = 0, cy = 0, cz = 0;
    for (const v of poly) { cx += v[0]; cy += v[1]; cz += v[2]; }
    return [cx / poly.length, cy / poly.length, cz / poly.length];
  };
  // (the rule a piece takes -- and the surface it is -- if it is inside, and if it is out: the same both ways, its side
  //  need not be asked)
  const matchAs = (side) => {
    cur.sideV = side; cur.surfV = null;
    let hit = mine.find((r) => r.test(cur)), sf = cur.surface();
    if (!hit && sf === "ceiling") { cur.surfV = sf = "wall"; hit = mine.find((r) => r.test(cur)); }
    return [hit, sf];
  };
  let mine = [];
  const sideFree = (poly) => {
    cur.cen = centre(poly); cur.poly = poly;
    const [h1, s1] = matchAs("in"), [h2, s2] = matchAs("out");
    return h1 === h2 && s1 === s2;
  };
  for (const [pi, p] of asm.parts.entries()) {
    if (pi < from || pi >= to || p.kind === "item") continue;   // (a piece of furniture: its box is the walk's, the item draws itself -- architecture.js itemMeshes)
    const P = p.geometry.position, I = p.geometry.index, names = partNames(p), glass = p.kind === "glass";
    mine = rules.filter((r) => r.mayMatch(names));                  // (the rules this part can meet at all)
    const info = infoOf(p);
    cur.p = p; cur.names = names; cur.glass = glass;
    for (const [inst, [yaw, X, Y, Z]] of p.instances.entries()) {
      cur.inst = inst; cur.yaw = yaw; cur.X = X; cur.Z = Z;
      const c = Math.cos(yaw), s = Math.sin(yaw);
      const W = (j) => [P[j * 3] * c + P[j * 3 + 2] * s + X, P[j * 3 + 1] + Y, -P[j * 3] * s + P[j * 3 + 2] * c + Z];
      // A PANE, this copy of it: which way it looks out, its box along itself, seen from inside, and its CELLS: what the
      // stone divides it into. Each row of each light between its mullions is one, the tracery over them another (a window of one
      // light goes up in rows head and all, and a rose's whole pane is one). Each cell takes its own picture.
      const paneBoxes = new Map();
      cur.pane = () => {
        const face = facesOf(p).comp[cur.tri];
        let q = paneBoxes.get(face);
        if (q) return q;
        const N = lookingOut(cur.n, cur.cen), l = Math.hypot(N[0], N[2]) || 1, rx = -N[2] / l, rz = N[0] / l;
        let u0 = Infinity, u1 = -Infinity, y0 = Infinity, y1 = -Infinity;
        const pts = [];
        for (const t of facesOf(p).members[face]) for (let e = 0; e < 3; e++) { const w = W(I[t * 3 + e]), u = w[0] * rx + w[2] * rz; pts.push(u, w[1]); if (u < u0) u0 = u; if (u > u1) u1 = u; if (w[1] < y0) y0 = w[1]; if (w[1] > y1) y1 = w[1]; }
        const ratio = (y1 - y0) / (u1 - u0 || 1), full = facesOf(p).faceArea[face] / ((y1 - y0) * (u1 - u0) || 1), round = Math.abs(ratio - 1) < .12 && full < .82;
        // (the springing: as high as it still runs its full width)
        let spring = y0; for (let i = 0; i < pts.length; i += 2) if ((pts[i] - u0 < .01 || u1 - pts[i] < .01) && pts[i + 1] > spring) spring = pts[i + 1];
        const walls = round ? [] : mullions(asm, p, inst, N, cur.cen, u0, u1, (y0 + spring) / 2, rx, rz);
        // (lights end where their little arches close, not where those spring: the stone crops the picture, as it does in a church)
        const cuts = [u0, ...walls, u1], width = (u1 - u0) / (walls.length + 1), top = walls.length ? Math.min(y1, spring + .87 * width) : y1;
        paneBoxes.set(face, q = { N, rx, rz, u0, u1, y0, y1, round, top, cuts, ys: round ? [y0, y1] : rowsOf(y0, top, width), nth: inst + face });
        return q;
      };
      cur.cell = () => cur.cellV ??= (() => {
        const q = cur.pane(), u = cur.cen[0] * q.rx + cur.cen[2] * q.rz, head = cur.cen[1] > q.top;
        if (q.round) return { shape: "round", nth: q.nth, u0: q.u0, u1: q.u1, y0: q.y0, y1: q.y1 };
        if (head) return { shape: "head", nth: q.nth, u0: q.u0, u1: q.u1, y0: q.top, y1: q.y1 };
        let k = 0, j = 0; while (k < q.cuts.length - 2 && u > q.cuts[k + 1]) k++;
        while (j < q.ys.length - 2 && cur.cen[1] > q.ys[j + 1]) j++;
        const u0 = q.cuts[k], u1 = q.cuts[k + 1], y0 = q.ys[j], y1 = q.ys[j + 1];
        return { shape: (y1 - y0) / (u1 - u0 || 1) >= 2.2 ? "tall" : "short", nth: q.nth + k + j * 3, u0, u1, y0, y1 };
      })();
      const spans = new Map(), spanOf = (face, W, tx, tz) => {          // (how far a flat face runs along itself, this copy of it)
        let q = spans.get(face);
        if (!q) {
          q = [Infinity, -Infinity];
          for (const t of facesOf(p).members[face]) for (let e = 0; e < 3; e++) { const w = W(I[t * 3 + e]), u = w[0] * tx + w[2] * tz; if (u < q[0]) q[0] = u; if (u > q[1]) q[1] = u; }
          spans.set(face, q);
        }
        return q;
      };
      for (let k = 0; k < I.length; k += 3) {
        const a = W(I[k]), b = W(I[k + 1]), d = W(I[k + 2]);
        const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
        const nx0 = uy * vz - uz * vy, ny0 = uz * vx - ux * vz, nz0 = ux * vy - uy * vx, area2 = Math.hypot(nx0, ny0, nz0);
        if (area2 < 1e-12) continue;
        const n = [nx0 / area2, ny0 / area2, nz0 / area2];
        cur.n = n; cur.tri = k / 3;
        let surf0 = TRIM.has(p.kind) ? "wall" : n[1] >= .7 ? (FLOORLESS.has(p.kind) ? "top" : "floor") : n[1] <= -.7 ? "ceiling" : "wall";
        // (a LEDGE -- a sill, a cornice's top, a column base's ring round its shaft, a merlon's top, a buttress's set-off
        //  or its head -- faces up but is no floor: a column's, or anything under 2 square metres or too narrow to stand
        //  on (under 90cm wide) that is not a stair's tread, is the masonry of its element, like its walls; and so is
        //  every up-facing face of a wall -- its sills, its set-backs, its top -- unless the wall is walked)
        if (surf0 === "floor" && !STAIRS.has(p.kind) && !p.walked) {
          const F = facesOf(p), c = F.comp[k / 3];
          if (p.kind === "column" || p.kind === "wall" || F.faceArea[c] < 2 || F.faceWidth[c] < .9) surf0 = "wall";
        }
        cur.surf0 = surf0;
        let polys = lines0.length ? cutAll([a, b, d], lines0) : [[a, b, d]];
        // (WHERE THE SIDE DECIDES NOTHING -- the same rule and the same surface whether the piece is inside or out: a
        //  floor no rule asks the side of, a wall under rules that name only its surface -- it is not cut for its side)
        const free = !vols || glass || !!p.side || TRIM.has(p.kind) || polys.every((poly) => sideFree(poly));
        if (!free && planes.length) polys = cutByInteriors(polys, a, b, d);
        const cov = covered.get(pi + "#" + inst + "#" + k / 3);
        if (cov) for (const { ax, w } of cov) polys = polys.flatMap((q) => minusCover(q, ax, w));   // (one face where two parts meet in a plane)
        if (!polys.length) continue;
        if (glass && pictures) {                                         // (each cell of a pane cut out of it, so that a picture stops at the stone)
          cur.cen = centre([a, b, d]); cur.cellV = null;
          const q = cur.pane();
          for (const c of q.cuts.slice(1, -1)) polys = polys.flatMap((poly) => cutBy(poly, [q.rx, 0, q.rz], c));
          polys = polys.flatMap((poly) => cutAll(poly, [...q.ys.slice(1), q.y1].map((y) => [1, y])));
        }
        for (const poly of polys) {
          const cen = centre(poly);
          cur.cen = cen; cur.poly = poly; cur.cellV = null; cur.sideV = p.side ?? (TRIM.has(p.kind) || (free && vols) ? "out" : null); cur.surfV = null;
          let hit = mine.find((r) => r.test(cur));
          // (a soffit -- under an arch, a window's head -- that no rule takes is the masonry of its wall)
          if (!hit && cur.surface() === "ceiling") { cur.surfV = "wall"; hit = mine.find((r) => r.test(cur)); }
          const g = hit ? groupOf(rules.indexOf(hit), hit.rule, glass) : groupOf(glass ? "glass" : "stone", null, glass);
          g.parts.set(p.name, (g.parts.get(p.name) ?? 0) + 1);             // (what each rule took, for the viewer and the checks)
          if (wantMix && !glass && !TRIM.has(p.kind) && p.kind !== "dome" && p.kind !== "vault" && cur.surface() === "wall") {
            let ar = 0;
            for (let i = 1; i + 1 < poly.length; i++) {
              const A = poly[0], B = poly[i], C = poly[i + 1], u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]];
              ar += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2;
            }
            // (keyed by its FACE -- facesOf: all of a plane that touches, the pieces an opening or a tier's seam cut
            //  apart one face)
            const fk = pi + "#" + inst + "#" + facesOf(p).comp[k / 3], gk = hit ? rules.indexOf(hit) : "stone";
            // (and in which CELL of it: between which of the rules' lines its centre lies, and on which side -- one cell,
            //  one finish; two in one cell are a patch, not a band)
            const cell = lines0.map(([ax, c]) => +(cen[ax] > c)).join("") + "/" + (vols ? cur.side() : "");
            let fm = mix.get(fk); if (!fm) mix.set(fk, fm = { by: new Map(), cells: new Map(), at: new Map() });
            fm.by.set(gk, (fm.by.get(gk) ?? 0) + ar);
            if (!fm.at.has(gk)) fm.at.set(gk, cen.map((q) => +q.toFixed(2)));   // (where each finish was first met: for the checks' report)
            let cm = fm.cells.get(cell); if (!cm) fm.cells.set(cell, cm = new Map());
            cm.set(gk, (cm.get(gk) ?? 0) + ar);
          }
          // the pattern's coordinates, in metres
          let uvs = null;
          if (g.uv) {
            const r = hit.rule, size = hit.size ??= sizeOf(r).map((q) => q * (r.scale ?? 1));   // (worked out once a rule)
            let mode = r.map ?? (hit.panel ? "plan" : p.radial ? "radial" : ["dome", "vault"].includes(p.kind) || (["column", "ring"].includes(p.kind) && Math.abs(n[1]) < .7) ? "revolve"
                                 : p.kind === "roof" ? "slope" : surf0 === "floor" || surf0 === "ceiling" ? "plan" : "face");
            if ((mode === "face" || mode === "slope") && Math.abs(n[1]) > .95) mode = "plan";
            if (mode === "slope" && Math.abs(n[1]) < .05) mode = "face";   // (a gable: its wall's own coordinates)
            // (a pier's or a reveal's side looks along the circle, not out of it: round the axis it would be one stripe per tile)
            if (mode === "revolve" && !r.map && !["dome", "vault"].includes(p.kind)) {
              const cx = poly.reduce((q, v) => q + v[0], 0) / poly.length - X, cz = poly.reduce((q, v) => q + v[2], 0) / poly.length - Z, l = Math.hypot(cx, cz);
              if (l > 1e-6 && Math.abs(n[0] * cx + n[2] * cz) / l < .5) mode = "face";
            }
            const th = Math.hypot(n[0], n[2]) || 1, tx = n[2] / th, tz = -n[0] / th;
            if (mode === "radial" && p.radial) {
              // (AN ARCH'S VOUSSOIRS: u round the arch's own centre -- this copy's, in its own frame -- in metres along its
              //  middle line, v out from the centre; so a pattern's upright stripes are the wedges of an arch, on its faces and
              //  round its soffit alike)
              const { yc, R } = p.radial;
              uvs = poly.map((v) => {
                const dx = v[0] - X, dz = v[2] - Z, lx = dx * c - dz * s, ly = v[1] - Y - yc;
                return [Math.atan2(lx, ly) * R, Math.hypot(lx, ly)];
              });
            } else if (mode === "opening") {
              // (A PICTURE TO A CELL, read from inside: as wide as the cell, as many of it up the cell as its shape allows, filling it exactly.
              //  Only a cell far wider than a picture crops it, about the middle, for a figure keeps its build. A rose fills; tracery is plain metres.)
              const q = cur.pane(), c = cur.cell(), side90 = Math.abs(r.turn ?? 0) % 180 === 90, w = side90 ? size[1] : size[0], h = side90 ? size[0] : size[1];
              const uAt = (v) => v[0] * q.rx + v[2] * q.rz;
              if (c.shape === "head") uvs = poly.map((v) => [uAt(v) - q.u0, v[1] - c.y0]);
              else if (c.shape === "round") uvs = poly.map((v) => [((uAt(v) - c.u0) / (c.u1 - c.u0 || 1) - .5) * w * .996, ((v[1] - c.y0) / (c.y1 - c.y0 || 1) - .5) * h * .996]);
              else {
                const cw = c.u1 - c.u0 || 1, ch = c.y1 - c.y0, row0 = cw * h / w, rows = Math.max(1, Math.round(ch / row0)), row = Math.max(ch / rows, row0 * .75), foot = (c.y0 + c.y1 - rows * row) / 2;
                uvs = poly.map((v) => [((uAt(v) - c.u0) / cw - .5) * w * .996, ((v[1] - foot) / row - .5) * h]);
              }
            } else if (mode === "revolve" || mode === "conformal" || mode === "meridian") {
              // (a whole number of tiles round -- `count` of them if the rule says: one carved panel to a balustrade's bay)
              const R = r.radius ?? info.R, C = (r.count ?? Math.max(1, Math.round(TAU * R / size[0]))) * size[0];
              let ang = poly.map((v) => Math.hypot(v[0] - X, v[2] - Z) < 1e-6 ? null : Math.atan2(v[0] - X, v[2] - Z));
              const known = ang.filter((q) => q !== null);
              if (known.length && Math.max(...known) - Math.min(...known) > Math.PI) ang = ang.map((q) => (q !== null && q < 0 ? q + TAU : q));
              const mean = known.length ? ang.filter((q) => q !== null).reduce((x, y) => x + y, 0) / known.length : 0;
              uvs = poly.map((v, i) => [(ang[i] ?? mean) / TAU * C, mode === "meridian" ? info.arc(v[1] - Y) : mode === "conformal" ? info.shrink(v[1] - Y) : ["dome", "vault"].includes(p.kind) ? info.along(v[1] - Y) : v[1]]);
            } else if (mode === "plan") uvs = poly.map((v) => [v[0], -v[2]]);
            else if (mode === "slope") uvs = poly.map((v) => [v[0] * tx + v[2] * tz, v[1] / info.sinSlope]);
            else uvs = poly.map((v) => [v[0] * tx + v[2] * tz, v[1]]);
            if (r.whole && mode === "face") {
              const [lo, hi] = spanOf(facesOf(p).comp[k / 3], W, tx, tz), L = hi - lo || 1, n = Math.max(1, Math.round(L / size[0]));
              uvs = uvs.map(([u, v]) => [(u - lo) / L * n * size[0] - size[0] / 2, v]);
            }
            if (hit.panel) uvs = uvs.map(([u, v]) => [u - hit.panel.cx, v + hit.panel.cz]);
            if (r.turn) { const cs = Math.cos(r.turn * Math.PI / 180), sn = Math.sin(r.turn * Math.PI / 180); uvs = uvs.map(([u, v]) => [u * cs - v * sn, u * sn + v * cs]); }
            if (r.align === "part") { const foot = info.y0 + Y; uvs = uvs.map(([u, v]) => [u, v - foot - size[1] / 2]); }
            if (r.align === "above") uvs = uvs.map(([u, v]) => [u, v - r.above - size[1] / 2]);   // (a painted frieze: its foot on the band's own line, moved with a used finish)
            if (r.offset) uvs = uvs.map(([u, v]) => [u + r.offset[0], v + r.offset[1]]);
          }
          const nv = g.rule?.map === "opening" ? cur.pane().N : n;   // (a picture's pane looks out: its material tells the two sides by this)
          for (let i = 1; i + 1 < poly.length; i++) for (const j of [0, i, i + 1]) {
            const v = poly[j];
            put3(g.pos, v[0], v[1], v[2]); put3(g.nor, nv[0], nv[1], nv[2]);
            if (uvs) put2(g.uv, uvs[j][0], uvs[j][1]);
          }
        }
      }
    }
  }
  const out = [...groups.values()].map((g) => ({ ...g, pos: done(g.pos), nor: done(g.nor), uv: g.uv ? done(g.uv) : null }));
  // (the faces in more than one finish, each with its finishes' areas and how much of it is a PATCH: in a cell of it --
  //  between the rules' bands and regions and its own level cuts -- that another finish holds most of)
  const mixed = [...mix.entries()].filter(([, f]) => f.by.size > 1).map(([key, f]) => {
    const [pi, inst] = key.split("#").map(Number), total = [...f.by.values()].reduce((a, b) => a + b, 0);
    let patch = 0;
    for (const cm of f.cells.values()) { const v = [...cm.values()]; patch += v.reduce((a, b) => a + b, 0) - Math.max(...v); }
    return { part: asm.parts[pi].name, inst, total: +total.toFixed(2), minor: +(patch / total).toFixed(3), cuts: patch / total < 1e-3,
             by: Object.fromEntries([...f.by.entries()].map(([k, a]) => [k === "stone" ? "stone" : (rules[k].rule.pattern ?? rules[k].rule.color ?? k), +a.toFixed(2)])),
             at: Object.fromEntries([...f.at.entries()].map(([k, c]) => [k === "stone" ? "stone" : (rules[k].rule.pattern ?? rules[k].rule.color ?? k), c])) };
  });
  if (sun && out.some((g) => g.rule?.map === "opening")) out.push(...castLight(out, asm, sun));
  return { groups: out, mixed, stats: { ms: performance.now() - t0, interiors: vols?.length ?? 0 } };
}

// the params a rule's pattern is drawn with: its own, and a fitted panel's size (W, H) -- the one place both the tile's
// size and its texture are worked out from
export const ruleParams = (r) => ({ ...(r.params ?? {}), ...(r.fit ? { W: r.fit[2] - r.fit[0], H: r.fit[3] - r.fit[1] } : {}) });
// every pattern family the finish's rules name (to fetch before building)
export const familiesOf = (finish) => [...new Set((finish?.rules ?? []).filter((r) => r.pattern).map((r) => r.pattern.split("/")[0]))];
