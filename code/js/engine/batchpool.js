// BATCHED POOLS: small meshes of many different shapes that share ONE material -- the tools in people's hands, the
// faces -- drawn as one object (three's BatchedMesh). Every object costs three a render-list entry, a bind group and
// a draw on the CPU each frame however small it is (about 16 us here, more in other browsers), and a pool per shape
// was one object per kind: forty kinds of tool in view were forty draws. Batched, the GPU still draws each copy, but
// three walks one object and the copies go as cheap draws inside its pass.
//
//   const pool = batchPool(scene, material, { name })
//   const shape = pool.add(geometry)      // once per shape (geometries alike: the same attributes, indexed)
//   pool.begin(); pool.put(shape, matrix); ...; pool.end()   // each frame: the copies placed, the rest hidden
//   const id = pool.fix(shape, matrix); pool.hide(id), pool.show(id)   // or copies placed once that stay (the meadow's flowers)
//
// It grows as shapes and copies come (doubling its room), and is hidden while it has nothing to draw. GROWING BUILDS A
// NEW ONE (2026-10-23): three's own resizing (setInstanceCount, setGeometrySize) left the WebGPU draw on what it had
// before -- the copies it drew then, where they were then, and nothing added since -- so once more faces came near than
// there was room for, every head stayed behind, piled where they had been, and the people walked on without them. Now
// a pool that must grow makes a fresh BatchedMesh twice the size, adds every shape and copy again in the same order (the
// same ids, so the shapes and copies handed out stay good), and takes the old one's place.
//
// THE OLD ONE IS RETIRED, NOT DISPOSED AT ONCE (2026-11-18): other lists than the scene graph hold objects -- the grass
// mask's flat lists (grass.js), re-gathered twice a second -- and a BatchedMesh disposed while one still held it was
// rendered with its matrices texture gone ("Cannot read properties of null (reading 'image')", every frame until the
// lists caught up). So it is hidden now (three draws nothing hidden, wherever it is listed) and disposed a while later.
//
// THE SHAPES ARE NOT KEPT (2026-11-25): a pool held every shape's own geometry, to add it again when it grew -- the
// near heads' pool 94 MB of them beside its own 104 MB. Now a growing pool cuts each shape out of the old mesh's arrays
// (`shapeOf`), and keeps of each geometry only a STUB: its counts, bounding sphere and `userData` (architecture.js
// itemBudget reads them -- `userData.geos`).
import * as THREE from "three";
import { release, drop } from "./gpuonly.js";
import { PACK_NORMALS, packedNormals } from "./merge.js";

const RETIRE_MS = 3000;
// what is kept of a shape's geometry once it is in the pool (its arrays are the pool's now)
const stub = (g) => ({ index: g.index ? { count: g.index.count } : null, attributes: { position: { count: g.attributes.position.count } },
                       boundingSphere: g.boundingSphere, boundingBox: g.boundingBox, userData: g.userData, computeBoundingSphere() {} });
// shape i of a BatchedMesh, as a geometry of views into its arrays (its indices back to the shape's own: three adds the start)
function shapeOf(m, i) {
  const info = m._geometryInfo[i], src = m.geometry, g = new THREE.BufferGeometry(), v0 = info.vertexStart;
  for (const [k, a] of Object.entries(src.attributes))
    g.setAttribute(k, new THREE.BufferAttribute(a.array.subarray(v0 * a.itemSize, (v0 + info.vertexCount) * a.itemSize), a.itemSize, a.normalized));
  if (src.index) {
    const ix = src.index.array.subarray(info.indexStart, info.indexStart + info.indexCount), own = new Uint32Array(ix.length);
    for (let k = 0; k < ix.length; k++) own[k] = ix[k] - v0;
    g.setIndex(new THREE.BufferAttribute(own, 1));
  }
  g.boundingBox = info.boundingBox; g.boundingSphere = info.boundingSphere;   // (its bounds as the old mesh had them: copied, not walked again)
  return g;
}   // (long after every list that might hold the old mesh has been gathered again)
// (its render objects released too: three's listen on the shared material and would keep it, its arrays and all --
//  gpuonly.js release)
function retire(old) {
  old.visible = false;
  setTimeout(() => {
    const g = old.geometry;
    release(old); old.dispose();
    for (const a of Object.values(g.attributes)) drop(a.array);   // (its arrays its own, copied out long since: freed now, gpuonly.js drop)
    drop(g.index?.array);
  }, RETIRE_MS);
}

// NORMALS PACKED (2026-12-02): a shape goes in with its normals as four signed bytes (merge.js packedNormals, as the
// merged buildings': every shader reads `normal` as a vec3) in place of three floats -- the near and far heads' pools
// were ~100 MB, kept twice, on the CPU and on the GPU (system RAM both, here), a fifth of it normals. The geometry handed
// in is left as it was: a view of it, its normal swapped, goes into the pool. ?packnormals=0: as before.
function packed(g) {
  const n = g.attributes.normal;
  if (!PACK_NORMALS || !n || n.itemSize !== 3 || !(n.array instanceof Float32Array)) return g;
  const v = new THREE.BufferGeometry();
  for (const [k, a] of Object.entries(g.attributes)) v.setAttribute(k, k === "normal" ? packedNormals([g], n.count) : a);
  v.setIndex(g.index); v.boundingBox = g.boundingBox; v.boundingSphere = g.boundingSphere;
  return v;
}
// (verts, indices: the room it starts with -- heads.js's far heads, which come in their hundreds while the world runs,
//  start large rather than grow, a new mesh each time, in the middle of a walk)
// (setup: called on each BatchedMesh made, the first and every bigger one -- bodies.js turns off per-copy culling and sorting)
// (NEVER A POWER OF TWO, 2026-12-02: a GPU buffer whose size is exactly one -- a pool's normals, 4 bytes by 2^k
//  vertices; its uvs; its indices -- took TWICE its size of GPU memory, here the system's RAM (Chromium's WebGPU, Dawn,
//  pads a buffer a little and its allocator rounds to the next power: 256 MB in 1 MB buffers cost 542, in buffers 256
//  bytes smaller 281). So the room is a power of two less SLACK, and grows as (room + SLACK) * 2 - SLACK.)
const SLACK = 64;
const under = (n) => Math.max(SLACK, n) - SLACK;   // (a room asked for as a power of two, made just under it)
const twice = (n) => (n + SLACK) * 2 - SLACK;
export function batchPool(scene, material, { name = "batch pool", copies = 16, verts = 2048, indices = 4096, setup = null } = {}) {
  let maxI = copies, maxV = under(verts), maxX = under(indices), usedV = 0, usedX = 0;
  const shapes = [], geos = [], copyOf = [];   // the shapes; each one's geometry; each copy's shape -- in the order added
  const make = () => {
    const m = new THREE.BatchedMesh(maxI, maxV, maxX, material);
    m.name = name; m.frustumCulled = false;   // (its copies roam: each culled on its own, perObjectFrustumCulled)
    m.userData.noMerge = true; m.visible = false; m.userData.geos = geos;   // (its shapes, by index: architecture.js itemBudget)
    setup?.(m);
    return m;
  };
  let mesh = make();
  scene.add(mesh);
  const _m = new THREE.Matrix4();
  // room for v more vertices, x more indices and i more copies: if there is not, a new mesh twice the size, all in it again
  const room = (v, x, i) => {
    if (usedV + v <= maxV && usedX + x <= maxX && copyOf.length + i <= maxI) return;
    while (usedV + v > maxV) maxV = twice(maxV);   // (each on its own: the near heads' indices drove the doubling, and their
    while (usedX + x > maxX) maxX = twice(maxX);   //  vertex room doubled with it -- a million vertices made, 470 000 used, 26 MB)
    while (copyOf.length + i > maxI) maxI *= 2;
    const old = mesh, parent = old.parent;
    mesh = make();
    for (let i = 0; i < geos.length; i++) mesh.addGeometry(shapeOf(old, i));
    if (geos.length) mesh.geometry.boundingSphere ??= new THREE.Sphere(new THREE.Vector3(), Infinity);
    copyOf.forEach((s, id) => {
      mesh.addInstance(s.id);
      mesh.setMatrixAt(id, old.getMatrixAt(id, _m)); mesh.setVisibleAt(id, old.getVisibleAt(id));
    });
    mesh.visible = old.visible;
    parent?.add(mesh); parent?.remove(old);
    retire(old);
  };
  const copy = (s) => { room(0, 0, 1); copyOf.push(s); return mesh.addInstance(s.id); };
  return {
    get mesh() { return mesh; },
    add(geo) {
      const v = geo.attributes.position.count, x = geo.index ? geo.index.count : v;
      room(v, x, 0);
      // (its bounds BEFORE it goes in: three copies a geometry's own, and walks the pool's arrays for any it lacks, a
      //  boxed number a coordinate -- the far heads' and bodies' pools were ~200 MB of garbage in the 15 s after ready)
      if (!geo.boundingBox) geo.computeBoundingBox();
      if (!geo.boundingSphere) geo.computeBoundingSphere();
      const s = { id: mesh.addGeometry(packed(geo)), ids: [], n: 0 };
      // (the pool's own geometry, its bounds given: three walked all its room for a sphere -- 262 144 vertices, a boxed
      //  number a coordinate, each time a pool grew -- to sort it by; drawn uncull'd, its middle is all that is read)
      mesh.geometry.boundingSphere ??= new THREE.Sphere(new THREE.Vector3(), Infinity);
      usedV += v; usedX += x;
      shapes.push(s); geos.push(stub(geo));
      return s;
    },
    begin() { for (const s of shapes) s.n = 0; },
    put(s, matrix) {
      if (s.n === s.ids.length) s.ids.push(copy(s));
      const id = s.ids[s.n++];
      mesh.setMatrixAt(id, matrix); mesh.setVisibleAt(id, true);
    },
    fix(s, matrix) {
      const id = copy(s);
      mesh.setMatrixAt(id, matrix); mesh.visible = true;
      return id;
    },
    hide(id) { mesh.setVisibleAt(id, false); },
    show(id) { mesh.setVisibleAt(id, true); },
    end() {
      let any = false;
      for (const s of shapes) {
        for (let k = s.n; k < s.ids.length; k++) mesh.setVisibleAt(s.ids[k], false);
        if (s.n) any = true;
      }
      mesh.visible = any;
    },
    dispose() { mesh.parent?.remove(mesh); retire(mesh); },
  };
}
