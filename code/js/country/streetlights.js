// THE STREET LIGHTS of the country's towns: a post of the period's kind (assets/world/streetlights.json) every so far along
// the streets, one side and the other by turns; a hamlet has them at its crossing only. Drawn where the traveller is near.
//   const lights = createStreetlights({ scene, land, groundH, kind, post, posts })
//     kind: { light: [x, y, z], every }     post: its figure (a group)     posts: the things one bumps into (propCols)
//   lights.update(eye)      lights.near     [[x, y, z, ground], ...] where they burn (nightglow.js setLamps)
import * as THREE from "three";

const SEEN = 420, STEP = 25, CAP = 200, HAMLET = 2;        // m: drawn from; dealt out anew every so far; posts at once; a hamlet's
const VERGE = 3.1, CORNER = 7;                             // m: off the street's middle; clear of the crossing

/** where a place's posts stand: [x, z, yaw] each, the yaw turning +x over the street */
export function postsOf(p, every, roadAt) {
  const out = [];
  for (const [a, b] of p.streets ?? []) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
    let side = 1;
    for (let d = CORNER; d < l - CORNER; d += every, side = -side) {
      const nx = -uz * side, nz = ux * side, x = a[0] + ux * d + nx * VERGE, z = a[1] + uz * d + nz * VERGE, r = roadAt(x, z);
      if (r && r.d < .4) continue;   // (out on another street)
      out.push([x, z, Math.atan2(nz, -nx)]);
    }
  }
  return p.kind === "hamlet" ? out.sort((q, w) => Math.hypot(q[0] - p.x, q[1] - p.z) - Math.hypot(w[0] - p.x, w[1] - p.z)).slice(0, HAMLET) : out;
}

export function createStreetlights({ scene, land, groundH, kind, post, posts }) {
  post.updateMatrixWorld(true);
  const sets = [], stood = new Map(), M = new THREE.Matrix4(), near = [], bumps = new Set();
  post.traverse((o) => { if (o.isMesh) sets.push(new THREE.InstancedMesh(o.geometry.clone().applyMatrix4(o.matrixWorld), o.material, CAP)); });
  for (const q of sets) { q.count = 0; q.visible = q.frustumCulled = false; q.name = "street lights"; q.userData.noMerge = true; scene.add(q); }
  const placed = (p) => { if (!stood.has(p.id)) stood.set(p.id, postsOf(p, kind.every, land.roadAt).map(([x, z, yaw]) => ({ x, z, yaw, y: groundH(x, z) }))); return stood.get(p.id); };
  let at = null;
  return {
    near,
    update(eye) {
      if (at && Math.hypot(eye.x - at.x, eye.z - at.z) < STEP) return;
      at = { x: eye.x, z: eye.z };
      const off = (q) => Math.hypot(q.x - eye.x, q.z - eye.z);
      const all = land.placesIn(eye.x - SEEN, eye.z - SEEN, eye.x + SEEN, eye.z + SEEN).filter((p) => p.streets?.length).flatMap(placed)
        .filter((q) => off(q) < SEEN).sort((a, b) => off(a) - off(b)).slice(0, CAP);
      const [lx, ly, lz] = kind.light;
      near.length = 0;
      all.forEach(({ x, z, yaw, y }, i) => {
        const c = Math.cos(yaw), s = Math.sin(yaw);
        M.makeRotationY(yaw).setPosition(x, y, z);
        for (const q of sets) q.setMatrixAt(i, M);
        near.push([x + lx * c + lz * s, y + ly, z - lx * s + lz * c, y]);
      });
      for (const q of sets) { q.count = all.length; q.visible = all.length > 0; q.instanceMatrix.needsUpdate = true; }
      for (const b of bumps) posts.splice(posts.indexOf(b), 1);
      bumps.clear();
      for (const { x, z, y } of all) if (Math.hypot(x - eye.x, z - eye.z) < STEP * 3) { const b = { x, z, r: .12, top: y + 2, on: () => true, by: "street light" }; bumps.add(b); posts.push(b); }
    },
  };
}
