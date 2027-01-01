// SIMPLIFICATION: quadric error edge collapse (sculpt.js's until 2026-12-27; bodymesh.js, bodyfar.js)
//   simplify({ pos, tri, mid? }, target, { minQ, anchor, scale, maxEdge }) -> { pos, tri, src, mid? }
// to `target` triangles at most; { pos, tri } compacted. A collapse is refused when it would turn a face over (its
// normal more than ~70 degrees from where it was), leave a face thinner than `minQ` (4 sqrt3 area / sum of squared
// edges: 1 equilateral) that was not already, or join two sheets (more than two neighbours shared: the mesh would stop
// being a surface). `lock(v)`: a vertex that must not move (none by default).
// `anchor` (one weight a vertex): a quadric holding it where it is besides -- a body's colour boundaries kept sharp
// (bodymesh.js: a muzzle's edge is in the vertices, and the paint between them is only interpolated). `scale` (one
// factor a vertex): its quadric that many times dearer to move -- a face kept finer than the broad back it is cut
// from (bodymesh.js: the overlay's mesh.focus). `maxEdge` (one length a vertex, 0 none): no collapse leaves an edge
// longer than the lesser of its two ends' -- a silhouette drawn in short segments where a gently curved face would
// otherwise be spanned by a few long ones (the budget may then be overrun: what is refused stays).
// The result's `src`: which of the input's vertices each output vertex was.
// A HALF (surfaceNets' `half`, with its `mid`): its midline stays on the plane -- a collapse that takes a midline vertex
// puts the joined one on the plane (z = 0 exactly), two midline vertices are joined only along the boundary they draw
// (never across the half: the whole would pinch there), no face may come to lie flat in the plane, and nothing else may
// cross it. What a vertex on the plane costs to move counts twice (its reflection moves with it: in the whole mesh its
// quadric is its half's and its twin's), so the budget is spent as the whole mesh would spend it. Its result has `mid` too.
// HOW (2026-12-27, about half the time): the edges wait in BUCKETS by cost, eight to a doubling (queue), not in a sorted
// heap; a vertex's faces are a chain through their corners (rings), joined end to end when two vertices are; and an edge
// is measured anew only when it comes up, not each time a collapse beside it raises its cost.
// SWEPT FIRST (2026-12-29, half the time again): a net many times its budget needs no order at the start -- in the queue each
// collapse cost ten measurings, of edges whose neighbour had moved. `sweep` joins the cheap ones as it meets them, the net
// renumbered after each, and only the last of the way is walked in order: the surface lies within 1 % as near as before.
const SWEPT = 4, CHEAP = .4, SAMPLE = 1500;   // (swept down to so many times the target; more of either is faster and rougher)
export function simplify({ pos, tri, mid = null }, target, { minQ = .18, anchor = null, scale = null, maxEdge = null } = {}) {
  const P = Float64Array.from(pos), T = Int32Array.from(tri), M = mid ? Uint8Array.from(mid) : null;
  let net = { P, T, M, Q: quadrics(P, T, pos.length / 3, anchor, scale), maxEdge, src: null };
  for (let was = Infinity; faces(net) > SWEPT * target && faces(net) < .9 * was;) { was = faces(net); net = sweep(net, SWEPT * target, minQ); }
  return inOrder(net, target, minQ);
}
const faces = (net) => net.T.length / 3;

// a net, its rings, what joining two vertices would cost and whether it may be; join(a, b, x, y, z) -> [the one that stays, the one gone]
function workshop({ P, T, M, Q, maxEdge }, minQ) {
  const nv = P.length / 3, R = rings(T, nv), fit = placing(P, Q, M), ok = judge(P, T, R, M, minQ, maxEdge), W = { nv, R, fit, ok, faces: T.length / 3, stays: 0, gone: 0,
    join(a, b, x, y, z) {
      if (M && M[b] && !M[a]) [a, b] = [b, a];   // (the one on the plane stays)
      P[3 * a] = x; P[3 * a + 1] = y; P[3 * a + 2] = z;
      for (let k = 0; k < 10; k++) Q[10 * a + k] += Q[10 * b + k];
      W.faces -= R.join(a, b);
      W.stays = a; W.gone = b;
    } };
  return W;
}

// ONE SWEEP over the net, face by face: an edge among the cheapest (CHEAP of them, by a sample) is joined at once, a vertex once
function sweep(net, target, minQ) {
  const { T } = net, W = workshop(net, minQ), { R, fit, ok } = W, moved = new Uint8Array(W.nv), costs = [];
  for (let i = 0, step = 3 * Math.max(1, Math.floor(T.length / 3 / SAMPLE)); i < T.length; i += step) if (fit.at(Math.min(T[i], T[i + 1]), Math.max(T[i], T[i + 1]))) costs.push(fit.cost);
  const most = costs.sort((a, b) => a - b)[Math.floor(costs.length * CHEAP)] ?? 0;
  for (let e = 0; e < T.length && W.faces > target; e++) {
    if (!R.alive[(e / 3) | 0]) continue;
    const a = T[e], b = T[R.other(e, 1)];
    if (a > b || moved[a] || moved[b] || !fit.at(a, b) || fit.cost > most || !ok(a, b, fit.x, fit.y, fit.z)) continue;
    W.join(a, b, fit.x, fit.y, fit.z); moved[W.stays] = 1;
  }
  return compact(net, R.alive);
}

// THE CHEAPEST EDGE FIRST, to the target
function inOrder(net, target, minQ) {
  const W = workshop(net, minQ), { nv, R, fit, ok } = W, E = queue(3 * nv), ver = new Int32Array(nv);
  const add = () => E.put(fit.cost, fit.a, fit.b, ver[fit.a], ver[fit.b], fit.x, fit.y, fit.z);
  const measure = (a, b) => { if (fit.at(Math.min(a, b), Math.max(a, b))) add(); };
  R.edges(measure);
  // (an edge that may not collapse waits with both its ends until one of them moves -- `held` two a pair, -1 once freed)
  const into = Int32Array.from({ length: nv }, (_, v) => v), waiting = new Map(), held = [];   // (into: the vertex a joined one went into)
  const now = (v) => { while (into[v] !== v) v = into[v] = into[into[v]]; return v; };
  const park = (a, b) => { const e = held.length; held.push(a, b); for (const v of [a, b]) { const w = waiting.get(v); if (w) w.push(e); else waiting.set(v, [e]); } };
  const unpark = (v) => {
    const w = waiting.get(v);
    if (!w) return;
    waiting.delete(v);
    for (const e of w) { if (held[e] < 0) continue; const a = now(held[e]), b = now(held[e + 1]); held[e] = -1; if (a !== b) measure(a, b); }
  };
  while (W.faces > target && E.pop()) {
    const a = now(E.a), b = now(E.b);
    let { x, y, z } = E;
    if (a === b) continue;
    if (a !== E.a || b !== E.b || ver[a] !== E.va || ver[b] !== E.vb) {   // (changed since it was measured)
      if (!fit.at(Math.min(a, b), Math.max(a, b))) continue;
      if (E.later(fit.cost)) { add(); continue; }
      ({ x, y, z } = fit);
    }
    if (!ok(a, b, x, y, z)) { park(a, b); continue; }
    W.join(a, b, x, y, z);
    into[W.gone] = W.stays; ver[W.stays]++;
    unpark(W.stays); unpark(W.gone);
  }
  const { P, T, M, src } = compact(net, R.alive);
  return { pos: P, tri: T, src, ...(M ? { mid: M } : {}) };
}

const len = (x, y, z) => Math.sqrt(x * x + y * y + z * z);

// THE QUEUE: edges by cost, to within an eighth of a doubling -- a bucket is the cost's own first bits (its exponent and
// three of its mantissa: they sort as the number does), a list of entries, the last put in the first out
function queue(room) {
  const f = new Float64Array(1), bits = new Uint32Array(f.buffer), HI = new Uint8Array(Uint32Array.of(1).buffer)[0] ? 1 : 0;
  const of = (c) => { f[0] = c; return bits[HI] >>> 17; };
  const head = new Int32Array(1 << 14).fill(-1);
  let cap = Math.max(64, room), next = new Int32Array(cap), I = new Int32Array(4 * cap), X = new Float64Array(3 * cap), used = 0, spare = -1, low = head.length;
  const grown = (A, n) => { const B = new A.constructor(n); B.set(A); return B; };
  return {
    a: 0, b: 0, va: 0, vb: 0, x: 0, y: 0, z: 0,   // (what pop took out)
    put(cost, a, b, va, vb, x, y, z) {
      let s = spare;
      if (s >= 0) spare = next[s];
      else { if (used === cap) { cap *= 2; next = grown(next, cap); I = grown(I, 4 * cap); X = grown(X, 3 * cap); } s = used++; }
      I[4 * s] = a; I[4 * s + 1] = b; I[4 * s + 2] = va; I[4 * s + 3] = vb; X[3 * s] = x; X[3 * s + 1] = y; X[3 * s + 2] = z;
      const k = of(cost);
      next[s] = head[k]; head[k] = s;
      if (k < low) low = k;
    },
    pop() {
      while (low < head.length && head[low] < 0) low++;
      if (low === head.length) return false;
      const s = head[low];
      head[low] = next[s]; next[s] = spare; spare = s;
      this.a = I[4 * s]; this.b = I[4 * s + 1]; this.va = I[4 * s + 2]; this.vb = I[4 * s + 3]; this.x = X[3 * s]; this.y = X[3 * s + 1]; this.z = X[3 * s + 2];
      return true;
    },
    later: (cost) => of(cost) > low,   // (dearer than the bucket being emptied)
  };
}

// THE RINGS: each vertex's faces, a chain through their corners e (T[e] the vertex, e / 3 the face)
function rings(T, nv) {
  const nf = T.length / 3, alive = new Uint8Array(nf).fill(1), head = new Int32Array(nv).fill(-1), next = new Int32Array(T.length);
  for (let e = T.length - 1; e >= 0; e--) { next[e] = head[T[e]]; head[T[e]] = e; }
  const other = (e, k) => { const f = e - e % 3; return f + (e - f + k) % 3; };   // (the face's corner k after e)
  return {
    alive, head, next, other,
    // each edge once: when the first face that has it is met
    edges(each) {
      for (let f = 0; f < nf; f++) for (let c = 0; c < 3; c++) {
        const e = 3 * f + c, a = T[e], b = T[other(e, 1)];
        let first = true;
        for (let g = head[a]; g >= 0 && g < 3 * f; g = next[g]) if (T[other(g, 1)] === b || T[other(g, 2)] === b) { first = false; break; }
        if (first) each(a, b);
      }
    },
    // b's faces made a's, those with both gone -> how many went
    join(a, b) {
      let gone = 0, tail = -1;
      for (const v of [a, b]) for (let e = head[v]; e >= 0; e = next[e]) {
        const f = (e / 3) | 0;
        if (!alive[f]) continue;
        const u = T[other(e, 1)], w = T[other(e, 2)];
        if (v === a ? u === b || w === b : u === a || w === a) { alive[f] = 0; gone++; continue; }
        if (v === b) T[e] = a;
        if (tail < 0) head[a] = e; else next[tail] = e;
        tail = e;
      }
      if (tail < 0) head[a] = -1; else next[tail] = -1;
      head[b] = -1;
      return gone;
    },
  };
}

// THE QUADRICS, ten numbers a vertex: its faces' planes by their areas, dearer by `scale`, held in place by `anchor`
function quadrics(P, T, nv, anchor, scale) {
  const Q = new Float64Array(nv * 10), K = new Float64Array(10);
  for (let f = 0; f < T.length; f += 3) {
    const a = 3 * T[f], b = 3 * T[f + 1], c = 3 * T[f + 2];
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = len(nx, ny, nz);
    if (l < 1e-14) continue;
    const x = nx / l, y = ny / l, z = nz / l, d = -(x * P[a] + y * P[a + 1] + z * P[a + 2]), w = l / 2;
    K[0] = x * x * w; K[1] = x * y * w; K[2] = x * z * w; K[3] = x * d * w; K[4] = y * y * w; K[5] = y * z * w; K[6] = y * d * w; K[7] = z * z * w; K[8] = z * d * w; K[9] = d * d * w;
    for (let e = f; e < f + 3; e++) for (let k = 0, o = 10 * T[e]; k < 10; k++) Q[o + k] += K[k];
  }
  if (scale) for (let v = 0; v < nv; v++) { const f = scale[v]; if (f > 0 && f !== 1) for (let k = 0; k < 10; k++) Q[10 * v + k] *= f; }
  if (anchor) for (let v = 0; v < nv; v++) {
    const w = anchor[v];
    if (!(w > 0)) continue;
    const x = P[3 * v], y = P[3 * v + 1], z = P[3 * v + 2], o = 10 * v;
    Q[o] += w; Q[o + 4] += w; Q[o + 7] += w; Q[o + 3] -= w * x; Q[o + 6] -= w * y; Q[o + 8] -= w * z; Q[o + 9] += w * (x * x + y * y + z * z);
  }
  return Q;
}

// THE BEST PLACE for a and b joined: where their summed quadric is least, else the best of the ends and the middle ->
// at(a, b) false when there is none, else its a, b, x, y, z and cost
function placing(P, Q, M) {
  const q = new Float64Array(10);
  const err = (x, y, z) => q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9];
  const F = { a: 0, b: 0, x: 0, y: 0, z: 0, cost: Infinity, at(a, b) {
    for (let k = 0; k < 10; k++) q[k] = Q[10 * a + k] + Q[10 * b + k];
    F.a = a; F.b = b; F.cost = Infinity;
    const flat = M !== null && (M[a] || M[b]);
    (flat ? onPlane : free)(a, b);
    if (F.cost === Infinity) return false;
    F.cost = Math.max(0, flat ? 2 * F.cost : F.cost);   // (on the plane: its reflection moves with it)
    return true;
  } };
  const tryAt = (x, y, z) => { const e = err(x, y, z); if (e < F.cost) { F.cost = e; F.x = x; F.y = y; F.z = z; } };
  const free = (a, b) => {
    const ax = P[3 * a], ay = P[3 * a + 1], az = P[3 * a + 2], bx = P[3 * b], by = P[3 * b + 1], bz = P[3 * b + 2];
    const mx = (ax + bx) / 2, my = (ay + by) / 2, mz = (az + bz) / 2;
    const c0 = q[4] * q[7] - q[5] * q[5], c1 = q[2] * q[5] - q[1] * q[7], c2 = q[1] * q[5] - q[2] * q[4], det = q[0] * c0 + q[1] * c1 + q[2] * c2;
    if (det > 1e-18) {
      const x = -(q[3] * c0 + q[6] * c1 + q[8] * c2) / det, y = -(q[3] * c1 + q[6] * (q[0] * q[7] - q[2] * q[2]) + q[8] * (q[1] * q[2] - q[0] * q[5])) / det,
            z = -(q[3] * c2 + q[6] * (q[1] * q[2] - q[0] * q[5]) + q[8] * (q[0] * q[4] - q[1] * q[1])) / det;
      // (only near the edge: an ill-posed solve throws the point across the body; a half's never across the plane)
      if (len(x - mx, y - my, z - mz) < len(ax - bx, ay - by, az - bz) && !(M !== null && !(z > 0))) return tryAt(x, y, z);
    }
    if (M === null || az > 0) tryAt(ax, ay, az);
    if (M === null || bz > 0) tryAt(bx, by, bz);
    if (M === null || mz > 0) tryAt(mx, my, mz);
  };
  const onPlane = (a, b) => {   // (z = 0: the ends that are on it, the middle brought onto it, the least of the quadric there)
    const ax = P[3 * a], ay = P[3 * a + 1], bx = P[3 * b], by = P[3 * b + 1], mx = (ax + bx) / 2, my = (ay + by) / 2, det = q[0] * q[4] - q[1] * q[1];
    tryAt(mx, my, 0);
    if (M[a]) tryAt(ax, ay, 0);
    if (M[b]) tryAt(bx, by, 0);
    if (Math.abs(det) > 1e-18) {
      const x = (q[6] * q[1] - q[3] * q[4]) / det, y = (q[3] * q[1] - q[6] * q[0]) / det;
      if (len(x - mx, y - my, 0) < len(ax - bx, ay - by, P[3 * a + 2] - P[3 * b + 2])) tryAt(x, y, 0);
    }
  };
  return F;
}

// MAY a and b be joined at x, y, z?
function judge(P, T, R, M, minQ, maxEdge) {
  const { alive, head, next, other } = R, nv = P.length / 3, stamp = new Int32Array(nv);
  let st = 0;
  const lim = (v) => (maxEdge[v] > 0 ? maxEdge[v] : Infinity);
  // the neighbours both have (each once), and how many faces have both
  const shared = (a, b) => {
    const sa = ++st, sb = ++st;
    let n = 0;
    for (let e = head[a]; e >= 0; e = next[e]) if (alive[(e / 3) | 0]) { stamp[T[other(e, 1)]] = sa; stamp[T[other(e, 2)]] = sa; }
    for (let e = head[b]; e >= 0; e = next[e]) if (alive[(e / 3) | 0]) for (let k = 1; k < 3; k++) { const u = T[other(e, k)]; if (stamp[u] === sa && u !== a) { stamp[u] = sb; n++; } }
    return n;
  };
  const facesOf = (a, b) => { let n = 0; for (let e = head[a]; e >= 0; e = next[e]) if (alive[(e / 3) | 0] && (T[other(e, 1)] === b || T[other(e, 2)] === b)) n++; return n; };
  // (the joined vertex on the plane: another midline vertex may then share one face with it at most -- two, and the whole
  //  would meet itself along that edge -- and no face may have all three corners on the plane)
  const lies = (a, b) => {
    const s = ++st;
    for (let v = a, w = b, i = 0; i < 2; i++, v = b, w = a) for (let e = head[v]; e >= 0; e = next[e]) {
      if (!alive[(e / 3) | 0]) continue;
      const u0 = T[other(e, 1)], u1 = T[other(e, 2)];
      if (u0 === w || u1 === w) continue;
      if (M[u0] && M[u1]) return false;
      const u = M[u0] ? u0 : M[u1] ? u1 : -1;
      if (u >= 0) { if (stamp[u] === s) return false; stamp[u] = s; }
    }
    return true;
  };
  // does v's ring allow it at x, y, z (w goes): no edge too long, no face turned over, none left too thin?
  const stands = (v, w, x, y, z, la) => {
    const px = P[3 * v], py = P[3 * v + 1], pz = P[3 * v + 2];
    for (let e = head[v]; e >= 0; e = next[e]) {
      if (!alive[(e / 3) | 0]) continue;
      const u0 = T[other(e, 1)], u1 = T[other(e, 2)];
      if (maxEdge) for (let k = 0; k < 2; k++) {
        const u = k ? u1 : u0, L = Math.min(la, lim(u));
        if (u !== w && L < Infinity && len(P[3 * u] - x, P[3 * u + 1] - y, P[3 * u + 2] - z) > L) return false;
      }
      if (u0 === w || u1 === w) continue;   // (it goes)
      const bx = P[3 * u0], by = P[3 * u0 + 1], bz = P[3 * u0 + 2], ex = P[3 * u1] - bx, ey = P[3 * u1 + 1] - by, ez = P[3 * u1 + 2] - bz, e2 = ex * ex + ey * ey + ez * ez;
      // (the face as it is, o, and as it would be, m: its edge from v and the one across from it)
      const ox = bx - px, oy = by - py, oz = bz - pz, mx = bx - x, my = by - y, mz = bz - z;
      const o0 = oy * ez - oz * ey, o1 = oz * ex - ox * ez, o2 = ox * ey - oy * ex, m0 = my * ez - mz * ey, m1 = mz * ex - mx * ez, m2 = mx * ey - my * ex;
      const lo = len(o0, o1, o2), lm = len(m0, m1, m2);
      if (lm < 1e-14 || lo < 1e-14 || o0 * m0 + o1 * m1 + o2 * m2 < .35 * lo * lm) return false;
      const qm = quality(lm, e2, mx, my, mz, mx + ex, my + ey, mz + ez);
      if (qm < minQ && qm < quality(lo, e2, ox, oy, oz, ox + ex, oy + ey, oz + ez)) return false;
    }
    return true;
  };
  return (a, b, x, y, z) => {
    if (M && M[a] && M[b]) { if (facesOf(a, b) !== 1 || shared(a, b) !== 1) return false; }   // (two on the midline: only along it -- an edge of one face, the half's boundary)
    else if (shared(a, b) !== 2) return false;
    if (M && (M[a] || M[b]) && !lies(a, b)) return false;
    const la = maxEdge ? Math.min(lim(a), lim(b)) : 0;
    return stands(a, b, x, y, z, la) && stands(b, a, x, y, z, la);
  };
}
// (4 sqrt3 x area / the squared edges' sum: 1 equilateral. A2: twice the area)
const quality = (A2, e2, ux, uy, uz, vx, vy, vz) => 2 * Math.sqrt(3) * A2 / (e2 + ux * ux + uy * uy + uz * uz + vx * vx + vy * vy + vz * vz);

// what is left of a net, its vertices numbered in the order its faces name them (`src`: which of the first net's each was)
function compact({ P, T, M, Q, maxEdge, src }, alive) {
  const map = new Int32Array(P.length / 3).fill(-1), kept = [], tri = [];
  for (let e = 0; e < T.length; e++) {
    if (!alive[(e / 3) | 0]) continue;
    const v = T[e];
    if (map[v] < 0) { map[v] = kept.length; kept.push(v); }
    tri.push(map[v]);
  }
  const some = (A, w) => { if (!A) return null; const out = new A.constructor(w * kept.length); for (let i = 0; i < kept.length; i++) for (let k = 0; k < w; k++) out[w * i + k] = A[w * kept[i] + k]; return out; };
  return { P: some(P, 3), T: Int32Array.from(tri), M: some(M, 1), Q: some(Q, 10), maxEdge: some(maxEdge, 1), src: src ? some(src, 1) : Int32Array.from(kept) };
}
