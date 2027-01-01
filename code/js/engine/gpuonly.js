// TEXTURES THE GPU ALONE READS ONCE THEY ARE UP (2026-11-25): a texture baked once and never written again -- the plants'
// spray atlases and barks (code/js/plants/bake.js), the meadow flowers' atlas (code/js/plants/flowers.js) -- keeps its pixels in a typed
// array after three has sent them (~60 MB in a town), and they count twice against the page: as memory, and as the
// live heap V8 lets grow by half again before it collects (the load's peak). A texture marked here has that array
// emptied once three has made it on the GPU (WebGPU: the backend's GPUTexture made and filled in one call, updateTexture);
// its width and height are kept. Only for a texture nothing updates again: a `needsUpdate` after the sweep would send
// nothing.
//   gpuOnly(texture) -> texture          sweepGpuOnly(backend) -> { freed bytes, left: marked, not yet on the GPU }
import * as THREE from "three";
const marked = new Set(), attrs = new Set();
export const gpuOnly = (t) => { marked.add(t); return t; };
// (and an attribute (2026-12-02): a geometry's array made for its draw alone -- the plants' far levels, joined from
//  their variants' meshes, which keep their own (code/js/plants/render.js) -- emptied once three has it in a GPU buffer. Not
//  for one nothing writes again: a needsUpdate after would send nothing.)
export const gpuOnlyAttr = (a) => { if (a?.array?.length) attrs.add(a); return a; };
export const unmarkAttrs = (g) => { for (const a of [...Object.values(g.attributes), g.index]) attrs.delete(a); };
export function sweepGpuOnly(backend) {
  let freed = 0;
  for (const a of attrs) {
    if (!a.array?.length) { attrs.delete(a); continue; }
    if (backend.get(a).buffer === undefined) continue;
    const d = a.array; freed += d.byteLength; a.array = new d.constructor(0); attrs.delete(a); drop(d);
  }
  for (const t of marked) {
    const d = t.image?.data;
    if (!d?.length) { marked.delete(t); continue; }
    if (backend.get(t).texture === undefined) continue;
    freed += d.byteLength; t.image.data = new d.constructor(0); marked.delete(t);
    drop(d);   // (a baked texture's own pixels: freed now, not at the next full gc -- drop below)
  }
  return { freed, left: marked.size + attrs.size };
}

// AN ARRAY LET GO AT ONCE (2026-12-02): an ArrayBuffer's memory goes back only when V8 collects the little object that
// holds it, and that is a full collection -- which a page whose live heap stays small (~200 MB here) seldom has. A town's
// load made ~1.5 GB of typed arrays, and at its peak ~450 MB of them were dead and still held (the canvas readbacks,
// the batch pools' outgrown arrays). drop(view) detaches its buffer (ArrayBuffer.transfer to nothing): the memory is
// freed now, and any view on that buffer reads empty -- so only for an array that nothing else holds.
export function drop(a) {
  try { a?.buffer?.transfer?.(0); } catch { /* (not detachable: a wasm memory's, or already gone) */ }
}

// A TEXTURE REPLACED BY A BIGGER ONE, LET GO FOR GOOD (2026-12-02). A texture node whose `value` is swapped (the finish
// tiles' array grown by archmat.js) still hands the OLD texture to every render object made after the swap from a
// material built before it: three (r185) takes a sampled-texture binding's texture from the node when the material is
// first built, and a new render object's bind group is made from that copy -- its texture made on the GPU again (it
// was disposed) before the binding's update swaps in the new one. The old array came back that way, and was never
// let go: 341 MB of GPU memory -- system RAM on a machine without a GPU of its own -- held for nothing in every town.
// retire(t) shrinks the old texture to one texel before disposing of it, so whatever makes it again makes a texel (a block).
export function retire(t) {
  const n = t.isCompressedTexture || t.isCompressedArrayTexture ? 4 : 1;   // (a compressed one: a whole block)
  t.image = { data: null, width: n, height: n, depth: 1 };
  t.generateMipmaps = false; t.mipmaps = n > 1 ? [{ data: null, width: n, height: n }] : [];
  t.dispose();
}

// A MESH TAKEN OUT OF THE WORLD FOR GOOD, LET GO BY THE RENDERER TOO (2026-11-25). three (r185) keeps a "render
// object" for every mesh it has drawn, with every material, pass and light set it was drawn with -- and each of them
// listens on its MATERIAL for `dispose`. A material shared by a town's buildings is never disposed, so every mesh it
// ever drew stayed alive through those listeners, its geometry and arrays with it: `geometry.dispose()` alone only
// clears a render object's attribute cache. The sun shadows are baked (sunshadow.js) from the buildings before
// merge.js joins their pieces -- ~90 MB of furniture and finish pieces, merged away, held all game that way.
// trackRenderObjects(renderer) (once, after init) notes each object's render objects as three makes them (a WeakMap:
// the note does not keep the object); release(o) disposes them -- the material, its pipelines and the other meshes
// drawn with it untouched -- and then o's geometry when `geometry` (only when nothing else draws it).
const renderObjects = new WeakMap();
export function trackRenderObjects(renderer) {
  const R = renderer._objects;
  if (!R || R.__tracked) return false;
  const make = R.createRenderObject.bind(R);
  R.createRenderObject = (...args) => {
    const ro = make(...args), o = args[3];
    let list = renderObjects.get(o);
    if (!list) renderObjects.set(o, list = []);
    list.push(ro);
    const was = ro.onDispose;
    ro.onDispose = () => { was(); const i = list.indexOf(ro); if (i >= 0) list.splice(i, 1); };
    return ro;
  };
  return (R.__tracked = true);
}
export function release(o, { geometry = false } = {}) {
  const list = renderObjects.get(o);
  if (list) { for (const ro of [...list]) ro.dispose(); renderObjects.delete(o); }
  if (geometry) o.geometry?.dispose();
  return list?.length ?? 0;
}

// A VIEW DRAWN ONCE, FORGOTTEN (2026-11-25): three keeps each (scene, camera)'s render list -- the last frame's items,
// every object it drew -- for as long as the camera lives, and the camera lives as long as the render context of the
// target it drew into (keyed by the target): a target kept all game (the sun's shadow maps, sunshadow.js) kept its
// one-off camera, and through its list every building piece the bake drew -- merged away since (merge.js), ~90 MB. The
// same view drawn once more with no layer on, into a throwaway target, leaves the list empty.
export function forgetView(renderer, scene, camera) {
  const was = renderer.getRenderTarget(), mask = camera.layers.mask, tmp = new THREE.RenderTarget(1, 1);
  camera.layers.disableAll();
  renderer.setRenderTarget(tmp); renderer.render(scene, camera); renderer.setRenderTarget(was);
  camera.layers.mask = mask; tmp.dispose();
}

// BUFFERS FILLED BY A WRITE, NOT A MAPPING (2026-11-25; ?upload=map: the old way): three makes every vertex and index
// buffer `mappedAtCreation`, fills the mapped range and unmaps it. A buffer made so here keeps COPY_DST and is filled with
// queue.writeBuffer when three unmaps it -- through the browser's own staging ring rather than a shared mapping the size
// of the buffer. Only buffers the page never maps again (no MAP_READ / MAP_WRITE). Two A/B pairs: the GPU process 25-50
// MB lighter at the load's peak, the tree's peak 2258 against 2346 MB (means).
export function uploadsByWrite(device) {
  const make = device.createBuffer.bind(device), MAP = GPUBufferUsage.MAP_READ | GPUBufferUsage.MAP_WRITE;
  device.createBuffer = (d) => {
    if (!d.mappedAtCreation || (d.usage & MAP)) return make(d);
    const buf = make({ ...d, mappedAtCreation: false, usage: d.usage | GPUBufferUsage.COPY_DST });
    let staging = new ArrayBuffer(d.size);
    buf.getMappedRange = () => staging;
    // (writeBuffer copies it there and then: the staging memory given back at once -- a building first drawn, a walk into
    //  another quarter, left its whole vertex data behind as ArrayBuffers for V8's next full collection; 2026-12-02)
    buf.unmap = () => { if (staging) { device.queue.writeBuffer(buf, 0, staging); try { staging.transfer?.(0); } catch { /* (not detachable) */ } } staging = null; };
    return buf;
  };
}

// SIXTEEN-BIT INDICES KEPT SO (2026-12-02; ?idx32: as before): three (r185) widens every Uint16 index to a Uint32 copy
// before it makes the GPU buffer (a patch for primitive restart, which triangle lists never use), and hands the copy to
// the attribute in place of the original -- every small mesh's indices twice the size on the GPU, and a second array in
// the heap. WebGPU draws uint16 indices as they are (three picks the format from the array's type at the draw). The
// one catch: a buffer write must be a whole number of 4 bytes, and three's BatchedMesh (a pool under 65536 vertices:
// Uint16) writes its index in ranges of any length -- so a 16-bit index's updates go through here, widened to even ends.
export function indices16(backend) {
  const U = backend.attributeUtils, make = U.createAttribute.bind(U), update = U.updateAttribute.bind(U), own = new WeakSet();
  U.createAttribute = (attribute, usage) => {
    const a = U._getBufferAttribute(attribute);
    if (!(usage & GPUBufferUsage.INDEX) || !(a.array instanceof Uint16Array) || attribute.normalized) return make(attribute, usage);
    attribute.normalized = true;   // (three widens only an attribute not normalized: an index never is otherwise)
    try { make(attribute, usage); } finally { attribute.normalized = false; }
    own.add(a);
  };
  U.updateAttribute = (attribute) => {
    const a = U._getBufferAttribute(attribute);
    if (!own.has(a) || !(a.array instanceof Uint16Array)) return update(attribute);
    const d = a.array, buf = backend.get(a).buffer, q = backend.device.queue;
    for (const r of a.updateRanges.length ? a.updateRanges : [{ start: 0, count: d.length }]) {
      const s = r.start & ~1, e = Math.min(d.length, (r.start + r.count + 1) & ~1);
      if (e <= s) continue;
      let src = d.subarray(s, e);
      if (src.length & 1) { const t = new Uint16Array(src.length + 1); t.set(src); src = t; }   // (the buffer is padded to 4 bytes: room for it)
      q.writeBuffer(buf, s * 2, src.buffer, src.byteOffset, src.byteLength);
    }
    a.clearUpdateRanges();
  };
}
