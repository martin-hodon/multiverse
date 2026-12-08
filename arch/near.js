// THE COPIES NEAR A PLACE (2026-12-01): a building's parts with only those placements whose plan box comes within
// `margin` metres of a region -- for a solid index (solid.js index) that is only ever asked about points there. The index
// files a triangle by its own box, so a cell asked about holds the same triangles, in the same order, as the whole
// building's index would give it: the answers are the same, the work only that of the copies near. The railings'
// questions are asked a step or two out from a tread (assemble.js railingsFor), the furniture's within ROOM.reach of
// where a set stands (room.js fitFurniture) -- and the index of a great building, every column and cornice of a palace
// for one stair in a corner tower, was most of an assembly's time.

const LOCAL = new WeakMap();   // (a geometry's plan box before its placement turns it: [x0, x1, z0, z1])
function localBox(g) {
  let b = LOCAL.get(g);
  if (!b) {
    const P = g.position; let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let i = 0; i < P.length; i += 3) {
      if (P[i] < x0) x0 = P[i]; if (P[i] > x1) x1 = P[i];
      if (P[i + 2] < z0) z0 = P[i + 2]; if (P[i + 2] > z1) z1 = P[i + 2];
    }
    LOCAL.set(g, b = [x0, x1, z0, z1]);
  }
  return b;
}

// a placement [yaw, X, Y, Z] of a point, as solid.js index places it: x' = x cos + z sin + X, z' = -x sin + z cos + Z
export const placePoint = ([x, z], [yaw, X, , Z]) => { const c = Math.cos(yaw), s = Math.sin(yaw); return [x * c + z * s + X, -x * s + z * c + Z]; };

// a geometry's plan box at a placement: [x0, x1, z0, z1], or null for one with no vertices
export function planBox(g, inst) {
  const [x0, x1, z0, z1] = localBox(g);
  if (!(x0 <= x1)) return null;
  const xs = [], zs = [];
  for (const x of [x0, x1]) for (const z of [z0, z1]) { const [a, b] = placePoint([x, z], inst); xs.push(a); zs.push(b); }
  return [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
}

// the region round plan points [[x, z]...]: their box grown by margin (null: no points -- ask the whole building)
export function regionOf(pts, margin) {
  if (!pts.length) return null;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  return [x0 - margin, x1 + margin, z0 - margin, z1 + margin];
}

// the parts, each with only its copies that reach the region (the same objects where all do; the list as long, in
// the same order: room.js matches the index's parts to them by position)
export function partsNear(parts, reg) {
  if (!reg) return parts;
  const [rx0, rx1, rz0, rz1] = reg;
  return parts.map((p) => {
    const keep = p.instances.filter((inst) => { const b = planBox(p.geometry, inst); return b && b[1] >= rx0 && b[0] <= rx1 && b[3] >= rz0 && b[2] <= rz1; });
    return keep.length === p.instances.length ? p : { ...p, instances: keep };
  });
}
