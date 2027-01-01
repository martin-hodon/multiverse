// A CARVED MESH, walked triangle by triangle (2026-12-27): `walk` the ops, `side` the numbers they ask for, `pts` each new
// point's distance from where a parallelogram over the edge would put it. Written by code/tools/archgen/carved.py, whose head
// says the format; every step here has its twin in `walk` there.
const drop = (m, k, v) => { const L = m.get(k), i = L ? L.indexOf(v) : -1; if (i >= 0) L.splice(i, 1); };
const add = (m, k, v) => { const L = m.get(k); if (L) L.push(v); else m.set(k, [v]); };
const last = (m, k) => { const L = m.get(k); return L[L.length - 1]; };

// -> [the points x, y, z ... in whole numbers, the triangles' corners]
export function walked(ops, side, res) {
  const P = [], T = [], made = new Set(), into = new Map(), out = new Map(), stack = []; let o = 0, s = 0, n = 0;
  const edge = (u, v) => u * 4194304 + v;
  const point = (a, b, c) => {   // the next point: at a + b - c, or by the last one, and its residue
    for (let k = 0; k < 3; k++) P.push(res[3 * n + k] + (c !== undefined ? P[3 * a + k] + P[3 * b + k] - P[3 * c + k] : n ? P[3 * (n - 1) + k] : 0));
    return n++;
  };
  const side3 = (u, v, w, open) => {
    made.add(edge(u, v));
    if (made.has(edge(v, u))) { drop(into, u, v); drop(out, v, u); } else { add(into, v, u); add(out, u, v); }
    if (!open) stack.push(v, u, w);
  };
  const lay = (a, b, c, open) => { T.push(a, b, c); side3(a, b, c, open); side3(b, c, a, false); side3(c, a, b, false); };
  const first = () => { const k = side[s++]; return k ? n - k : point(); };
  while (s < side.length) {
    const a = first(), b = first(), c = first(); lay(a, b, c, false);
    while (stack.length) {
      const w = stack.pop(), v = stack.pop(), u = stack.pop();
      if (made.has(edge(u, v))) continue;
      const op = ops[o++]; let x;
      if (op === 1) x = point(u, v, w); else if (op === 2) x = last(into, v); else if (op === 3) x = last(out, u);
      else { const k = side[s++]; if (!k) continue; x = n - k; }
      lay(u, v, x, true);
    }
  }
  return [P, T];
}
