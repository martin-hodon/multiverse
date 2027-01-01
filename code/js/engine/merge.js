// STATIC MERGE: fewer objects for three to walk.
//
// The world ends up with about a thousand small meshes -- every wall, sill, shutter, rail, crate and mug its
// own object -- and three pays for each of them BEFORE any pixel is drawn: a world matrix, a visibility test,
// a frustum test, a render-list entry, a bind group. That price is paid once per scene traversal, and a frame
// here traverses the scene five times (the grass mask's three passes, the occluders' depth, the picture), so
// a thousand objects is five thousand visits a frame whatever the GPU is doing. The performance lab was
// rewritten around the same fact (one instanced draw per kind of banner instead of a mesh apiece).
//
// Instancing is the wrong tool for this world: every part has its own geometry (the buildings are generated,
// not stamped), so there is nothing to repeat. Merging is the right one -- concatenate the geometry of parts
// that share a parent and a material into one mesh.
//
// WHAT MAKES IT SAFE. The building shaders read the LOCAL position and normal (that is where their planks,
// bark, stone courses and window frames live), so baking a mesh's own transform into its vertices would move
// the pattern with it. This merge therefore refuses any part that is not already at identity -- and in this
// world 758 of 923 parts are, because the generators write their vertices in place. For those the merge is a
// plain concatenation: every attribute copied verbatim, nothing transformed, the picture identical by
// construction (the probe checks it: docs/engines.md).
//
// (An item's own meshes may stand anywhere, as long as they stand alike: the join then stands there too.)
//
// It also refuses anything that might move on its own (userData.moves / noMerge), anything with children
// hanging off it, multi-material meshes, morph targets, instanced geometry and interleaved attributes.
import * as THREE from "three";
import { release, drop } from "./gpuonly.js";

const ID = new THREE.Matrix4().elements;
const identical = (m) => {
  const e = m.elements;
  for (let i = 0; i < 16; i++) if (Math.abs(e[i] - ID[i]) > 1e-9) return false;
  return true;
};
const interleaved = (g) => {
  for (const name of Object.keys(g.attributes)) if (g.attributes[name].isInterleavedBufferAttribute) return true;
  return false;
};

// everything that has to match before two parts may share one mesh: not just the material, but every piece of
// per-object state the renderer or the engines read (layers decide what the grass mask draws, renderOrder
// decides when, userData carries the flags that markGroundProp and the LOD look at -- but
// not what an item's mesh was painted from: architecture.js itemMesh notes it for whoever builds with the item, done
// with by now. A car's paint, chrome and tyres share one material and were kept apart by those names: 660 meshes in the
// modern town)
const kept = ({ roles, material, ...rest } = {}) => rest;
const ofItem = (o) => o.userData?.roles !== undefined;   // (the pieces of an item's joint, a car's door, hang off its hinge alike: joined in that frame)
function signature(o) {
  const g = o.geometry;
  const attrs = Object.keys(g.attributes).sort()
    .map((k) => `${k}:${g.attributes[k].itemSize}:${g.attributes[k].array.constructor.name}`).join(",");
  let ud = "{}";
  try { ud = JSON.stringify(kept(o.userData)); } catch { return null; }   // a live reference in userData: leave it alone
  return [o.material.uuid, o.layers.mask, o.renderOrder, o.frustumCulled, !!g.index, attrs, ud, ofItem(o) ? o.matrix.elements.join() : ""].join("|");
}

// (the geometries this file made: their arrays are theirs alone -- disposeUnused frees them at once when joined again)
const MADE = new WeakSet();
// THE MERGED NORMALS IN 4 BYTES, NOT 12 (2026-12-02; ?packnormals=0 as before): a unit vector as three signed bytes,
// read as -1..1 (snorm8x4: WebGPU has no three-byte format, so a fourth pads it), a step 1/127 -- under half a degree.
// The merged buildings' normals were 41 MB of the GPU's memory in the modern town, and their CPU copy as much till
// mergedArraysSweeper. Every shader reads `normal` as a vec3 (attribute("normal", "vec3"), three's own normal node).
export const PACK_NORMALS = typeof location === "undefined" || new URLSearchParams(location.search).get("packnormals") !== "0";
export function packedNormals(list, verts) {
  const arr = new Int8Array(verts * 4);
  let o = 0;
  for (const g of list) {
    const a = g.attributes.normal, n = a.count;
    if (a.array instanceof Int8Array && a.itemSize === 4) arr.set(a.array.subarray(0, n * 4), o * 4);
    else for (let i = 0, s = 0, d = o * 4; i < n; i++, s += a.itemSize, d += 4) {
      arr[d] = Math.round(Math.max(-1, Math.min(1, a.array[s])) * 127);
      arr[d + 1] = Math.round(Math.max(-1, Math.min(1, a.array[s + 1])) * 127);
      arr[d + 2] = Math.round(Math.max(-1, Math.min(1, a.array[s + 2])) * 127);
    }
    o += n;
  }
  return new THREE.BufferAttribute(arr, 4, true);
}
function concat(list) {   // geometries with the same attributes, all already in the parent's space
  const out = new THREE.BufferGeometry();
  MADE.add(out);
  let verts = 0, indices = 0;
  for (const g of list) {
    verts += g.attributes.position.count;
    indices += g.index ? g.index.count : g.attributes.position.count;
  }
  for (const name of Object.keys(list[0].attributes)) {
    const first = list[0].attributes[name];
    if (name === "normal" && PACK_NORMALS) { out.setAttribute(name, packedNormals(list, verts)); continue; }
    const arr = new first.array.constructor(verts * first.itemSize);
    let off = 0;
    for (const g of list) {
      const a = g.attributes[name];
      arr.set(a.array.subarray(0, a.count * a.itemSize), off);
      off += a.count * a.itemSize;
    }
    out.setAttribute(name, new THREE.BufferAttribute(arr, first.itemSize, first.normalized));
  }
  const idx = verts > 65535 ? new Uint32Array(indices) : new Uint16Array(indices);
  let io = 0, base = 0;
  for (const g of list) {
    const n = g.attributes.position.count;
    if (g.index) { for (let i = 0; i < g.index.count; i++) idx[io++] = g.index.getX(i) + base; }
    else { for (let i = 0; i < n; i++) idx[io++] = i + base; }
    base += n;
  }
  out.setIndex(new THREE.BufferAttribute(idx, 1));
  return out;
}

// Merge within each parent, never across one: a cart, a windmill or a door group keeps its own transform and
// still moves as a whole, and only the parts inside it are joined.
export function mergeStatic(root, { minGroup = 2 } = {}) {
  // THE MATRICES FIRST. `o.matrix` is only recomputed when three walks the graph to render, and this runs before the
  // first frame -- so a mesh that was given a position and added straight to the scene still had the IDENTITY in its
  // matrix here, passed the "it must be at identity" test below, and had its geometry concatenated verbatim: it ended
  // up at the world's origin. That is where the fountain's water went (a pool and a jet, 97 m from where they belong).
  root.updateMatrixWorld(true);
  const stats = { groups: 0, before: 0, after: 0, refused: 0 };
  const walk = (node) => {
    for (const child of node.children.slice()) if (child.children.length) walk(child);
    const buckets = new Map();
    for (const o of node.children) {
      if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh) continue;
      stats.before++;
      const g = o.geometry;
      if (o.children.length || !o.visible || Array.isArray(o.material) || !o.material || !g ||
          o.userData?.moves || o.userData?.noMerge || g.isInstancedBufferGeometry ||
          (g.morphAttributes && Object.keys(g.morphAttributes).length) || !g.attributes?.position ||
          interleaved(g) || (g.groups && g.groups.length > 1) || !(ofItem(o) || identical(o.matrix))) { stats.refused++; continue; }
      const key = signature(o);
      if (key === null) { stats.refused++; continue; }
      if (!buckets.has(key)) buckets.set(key, []);
      buckets.get(key).push(o);
    }
    for (const group of buckets.values()) {
      if (group.length < minGroup) continue;
      const m = new THREE.Mesh(itemsKept(concat(group.map((o) => o.geometry)), group.map((o) => o.geometry)), group[0].material);
      m.layers.mask = group[0].layers.mask;
      m.renderOrder = group[0].renderOrder;
      m.frustumCulled = group[0].frustumCulled;
      m.userData = { ...kept(group[0].userData), merged: group.length };
      m.name = `${group[0].name || node.name || "part"}+${group.length}`;
      m.position.copy(group[0].position); m.quaternion.copy(group[0].quaternion); m.scale.copy(group[0].scale); m.updateMatrix();
      m.matrixAutoUpdate = false;          // it never moves in its parent
      for (const o of group) { node.remove(o); dropped.add(o); }
      node.add(m);
      stats.groups++;
    }
  };
  const dropped = new Set();
  walk(root);
  root.traverse((o) => { if (o.isMesh && !o.isInstancedMesh) stats.after++; });
  stats.disposed = disposeUnused(root, dropped);
  return stats;
}

// (the items' triangles the merged geometries carried -- userData.items, architecture.js itemBudget -- summed into the join)
// THE JOINED PIECES LET GO (2026-11-25): the sun shadows are baked (sunshadow.js) from the buildings before they are
// merged, and three keeps every mesh it has drawn alive through its shared material (gpuonly.js release) -- every piece
// merged away stayed, its arrays (~90 MB in the modern town: the furniture's, the finishes') and its GPU buffers. The
// pieces' render objects are disposed, and their geometries when no mesh under `root` still draws them.
function disposeUnused(root, meshes) {
  if (!meshes.size) return 0;
  const used = new Set();
  root.traverse((o) => { if (o.geometry) used.add(o.geometry); });
  for (const o of meshes) {
    const g = o.geometry, gone = !used.has(g);
    release(o, { geometry: gone });
    // (a join of this file's joined again -- mergeAcross of mergeStatic's -- its arrays freed now, not at V8's next
    //  full collection: ~90 MB in the modern town; gpuonly.js drop)
    if (gone && MADE.has(g)) { for (const a of Object.values(g.attributes)) drop(a.array); drop(g.index?.array); }
  }
  return meshes.size;
}

function itemsKept(geo, from) {
  for (const g of from) for (const [p, t] of Object.entries(g.userData?.items ?? {})) (geo.userData.items ??= {})[p] = (geo.userData.items[p] ?? 0) + t;
  return geo;
}

// ACROSS PARENTS: whole streets into one mesh.
//
// mergeStatic stops at each parent, and a building IS a parent -- so after it a village is still a few hundred
// meshes: every house's walls, every house's roof. But a house never moves, and its group differs from the next
// house's by a TRANSLATION alone. So for the groups the world vouches for (`groups`: placed by translation, never
// moved, never hidden, referenced by nobody), parts that share a material are joined across buildings, with each
// building's translation baked into the vertices.
//   The pattern problem (see the top of this file) is solved rather than dodged: `variant(material)` returns the
// material's twin that reads the pattern frame from an `aLocal` attribute -- the vertex's ORIGINAL local position,
// copied verbatim -- so what reaches the pattern is bit for bit what reached it before. A material without a twin
// (variant returns null) does not read the local frame, and is merged plainly.
//   One mesh for the whole world would never be culled, so the joining is per `cell` metres of ground: what is
// behind you still costs nothing.
const _t = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3();
// (a building's meshes may sit a level or two down -- a finished building is a group of one mesh per rule, moved by
//  the offset that centres it on its site -- and are taken from under any group that is only TRANSLATED: each comes
//  with the offset its groups add up to)
const _t2 = new THREE.Vector3(), _q2 = new THREE.Quaternion(), _s2 = new THREE.Vector3();
const meshesUnder = (root, off, out = []) => {
  for (const o of root.children) {
    if (o.isMesh) { out.push({ o, off }); continue; }
    if (!o.children.length || !o.visible || o.userData?.moves || o.userData?.noMerge) continue;
    o.updateMatrix(); o.matrix.decompose(_t2, _q2, _s2);
    if (Math.abs(_q2.w) < 1 - 1e-9 || Math.abs(_s2.x - 1) + Math.abs(_s2.y - 1) + Math.abs(_s2.z - 1) > 1e-9) continue;
    meshesUnder(o, off.clone().add(_t2), out);
  }
  return out;
};
const prune = (root) => { for (const o of [...root.children]) if (!o.isMesh && o.children.length) { prune(o); if (!o.children.length) root.remove(o); } };   // (the groups this emptied)
export function mergeAcross(scene, groups, { cell = 96, variant = () => null } = {}) {
  scene.updateMatrixWorld(true);      // (as above: a stale matrix reads as identity and the part is baked at the origin)
  const stats = { before: 0, after: 0, groups: 0 };
  const buckets = new Map(), dropped = new Set();
  for (const grp of groups) {
    if (grp.parent !== scene) continue;
    grp.updateMatrix(); grp.matrix.decompose(_t, _q, _s);
    if (Math.abs(_q.w) < 1 - 1e-9 || Math.abs(_s.x - 1) + Math.abs(_s.y - 1) + Math.abs(_s.z - 1) > 1e-9) continue;   // translation alone
    const cx = Math.floor(_t.x / cell), cz = Math.floor(_t.z / cell), at = _t.clone();
    for (const { o, off } of meshesUnder(grp, new THREE.Vector3())) {
      if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh) continue;
      const g = o.geometry;
      if (o.children.length || !o.visible || Array.isArray(o.material) || !o.material || !g || o.userData?.moves || o.userData?.noMerge ||
          g.isInstancedBufferGeometry || (g.morphAttributes && Object.keys(g.morphAttributes).length) || !g.attributes?.position ||
          interleaved(g) || (g.groups && g.groups.length > 1) || !identical(o.matrix)) continue;
      const sig = signature(o); if (sig === null) continue;
      const key = `${sig}|${cx},${cz}`;
      if (!buckets.has(key)) buckets.set(key, []);
      buckets.get(key).push({ o, grp, at: at.clone().add(off) });
      stats.before++;
    }
  }
  for (const list of buckets.values()) {
    if (list.length < 2) { stats.after += list.length; continue; }
    const first = list[0].o, twin = variant(first.material);
    const geo = itemsKept(concat(list.map((e) => e.o.geometry)), list.map((e) => e.o.geometry)), pos = geo.attributes.position;
    if (twin) geo.setAttribute("aLocal", new THREE.BufferAttribute(pos.array.slice(), 3));   // the pattern's frame: the local positions, verbatim
    let v = 0;
    for (const e of list) {
      const n = e.o.geometry.attributes.position.count;
      for (let i = 0; i < n; i++, v++) pos.setXYZ(v, pos.getX(v) + e.at.x, pos.getY(v) + e.at.y, pos.getZ(v) + e.at.z);
    }
    const m = new THREE.Mesh(geo, twin ?? first.material);
    m.layers.mask = first.layers.mask; m.renderOrder = first.renderOrder; m.frustumCulled = first.frustumCulled;
    m.userData = { ...first.userData, merged: list.length, across: true };
    m.name = `${first.name || list[0].grp.name || "part"}x${list.length}`;
    m.matrixAutoUpdate = false;
    for (const e of list) { e.o.parent.remove(e.o); dropped.add(e.o); }
    scene.add(m);
    stats.groups++; stats.after++;
  }
  for (const grp of groups) if (grp.parent === scene) { prune(grp); if (!grp.children.length) scene.remove(grp); }   // an emptied building group is one object fewer to walk
  stats.disposed = disposeUnused(scene, dropped);
  return stats;
}


// THE MERGED MESHES' ARRAYS LET GO ONCE ON THE GPU (2026-11-25): a merged building's normals, uvs, colours, slots and
// local frame are read by nothing after the world is built but three's upload -- and three keeps the CPU copy all game
// (~110 MB in the modern town). The sweep (index.html, every 10 s from __ready until none is left) empties every
// attribute but the position (the raycasts read it, with the index) of each merged mesh once the GPU has its buffer.
// three uploads a mesh when it is first drawn, so a building not yet seen keeps its arrays until it is. `count`
// stays: three reads it, not the array. Attributes the material never reads (three uploads none of those) go
// once the mesh's other attributes are up. -> sweep() { freed bytes, left attributes }
const KEEP_POS = typeof location !== "undefined" && new URLSearchParams(location.search).has("keeppos");
export function mergedArraysSweeper(scene, backend) {
  const todo = [];
  scene.traverse((o) => { if (o.isMesh && o.userData.merged) todo.push(o); });
  return () => {
    let freed = 0, left = 0;
    for (let i = todo.length - 1; i >= 0; i--) {
      const attrs = Object.entries(todo[i].geometry.attributes).filter(([name, a]) => name !== "position" && !a.isInterleavedBufferAttribute && a.array?.length);
      const up = attrs.filter(([, a]) => backend.get(a).buffer !== undefined);
      // (none up: not yet drawn by its own material -- wait; some up: it has drawn, and the rest are attributes its
      //  material never reads, which three never uploads -- let those go too. Position alone up is the shadow pass.)
      const rest = up.length ? 0 : attrs.length;
      if (up.length) for (const [, a] of attrs) { freed += a.array.byteLength; const was = a.array; a.array = new was.constructor(0); if (MADE.has(todo[i].geometry)) drop(was); }   // (concat's own arrays: freed now, not at the next full gc)
      if (rest) { left += rest; continue; }
      // (AND THE POSITIONS AND INDICES, 2026-12-02: kept "for the raycasts" -- but nothing in the game casts a ray at a
      //  merged mesh (index.html's wallOuter asks a building before it is merged; cursornav's picks are the viewers').
      //  48 MB of a modern town's live heap. Once both are up they go too; ?keeppos: kept, as before. A mesh without
      //  them is skipped by the geometry view, index.html buildWire.)
      const g = todo[i].geometry, pos = g.attributes.position, idx = g.index;
      if (KEEP_POS) { todo.splice(i, 1); continue; }
      if (backend.get(pos).buffer === undefined || (idx && backend.get(idx).buffer === undefined)) { left++; continue; }
      for (const a of [pos, idx]) if (a?.array?.length) { freed += a.array.byteLength; const was = a.array; a.array = new was.constructor(0); if (MADE.has(g)) drop(was); }
      g.userData.gpuOnly = true;
      todo.splice(i, 1);
    }
    return { freed, left };
  };
}
