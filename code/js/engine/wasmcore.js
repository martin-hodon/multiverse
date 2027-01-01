// THE GAME'S NUMERIC CORES IN WEBASSEMBLY (2026-11-25): code/rust (Rust) built to mvcore.wasm by code/rust/build.sh, as the map
// app does (../welle/code/rust/mapgeo): no bindings generator, memory handed over by alloc/dealloc, typed arrays over it. Loaded per
// thread -- each body worker instantiates its own (a worker's memory is its own: no SharedArrayBuffer, which would need
// the page served cross-origin isolated). `?wasm=0` (the page's query, handed on to the workers) keeps the JS; so does
// a missing file or a browser without WebAssembly. Both give the very same bits (test/wasmcheck.py compares them).
//   fastField   sculpt.js field's dist/at over the prepared primitives (sculpt.js useFastField installs it)
//   pngDecode   pregen_tiles.js pngRGBA's inflate and unfilter
export let W = null;
const wanted = () => typeof location === "undefined" || new URLSearchParams(location.search).get("wasm") !== "0";
let loading = null;
export function loadCore() {
  if (loading) return loading;
  return (loading = (async () => {
    if (!wanted() || typeof WebAssembly === "undefined") return false;
    try {
      const r = await fetch(new URL("./mvcore.wasm", import.meta.url));
      if (!r.ok) throw new Error(`${r.status}`);
      W = (await WebAssembly.instantiate(await r.arrayBuffer(), {})).instance.exports;
      return true;
    } catch (e) { console.warn("mvcore.wasm not loaded, the JS is used:", e.message); W = null; return false; }
  })());
}
// a typed array handed in (its bytes copied to a fresh allocation): [ptr, bytes]
function give(a) {
  const bytes = a.byteLength, ptr = W.alloc(bytes);
  new Uint8Array(W.memory.buffer, ptr, bytes).set(new Uint8Array(a.buffer, a.byteOffset, bytes));
  return [ptr, bytes];
}

// ---- the field ------------------------------------------------------------------------------------------------------
// a prepared primitive (sculpt.js prepare: its numbers in q.w, its lumps in q.wl) onto the program A -- as sdf.rs
// read_prim reads it; false when it is one sdf.rs does not take
const arr = (A, a) => { A.push(a.length); for (let i = 0; i < a.length; i++) A.push(+a[i]); };
function enc(q, L, A) {
  const w = q.w;
  if (!w) return false;
  A.push(w.t, q.sub ? 1 : 0, q.paint ? 1 : 0, q.k, q.kc, q.bc[0], q.bc[1], q.bc[2], q.br);
  if (q.wl) A.push(1, q.wl.amp, q.wl.size); else A.push(0);
  if (q.at) { A.push(1); for (let k = 0; k < L; k++) A.push(+q.at[k]); } else A.push(0);
  const rot = (R) => { if (R) { A.push(1); for (let k = 0; k < 9; k++) A.push(R[k]); } else A.push(0); };
  switch (w.t) {
    case 1: A.push(w.c[0], w.c[1], w.c[2], w.r); break;
    case 2: A.push(...w.c, ...w.r); rot(w.R); break;
    case 3: A.push(...w.c, ...w.r, w.rd); rot(w.R); break;
    case 4: A.push(w.a[0], w.a[1], w.a[2], w.b[0], w.b[1], w.b[2], w.ra, w.rb); break;
    case 5: A.push(w.per); arr(A, w.sb); arr(A, w.gb); arr(A, w.segs); break;
    case 6: {
      A.push(w.G, w.ell ? 1 : 0); for (const a of [w.px, w.pr, w.pa, w.ps, w.pu, w.sb, w.gb]) arr(A, a);
      const f = w.atf;
      if (!f) { A.push(0); break; }
      A.push(1);
      if (f.chainIdx) { A.push(1); arr(A, f.chainIdx); } else A.push(0);
      A.push(f.knots.length); for (const [k, wd] of f.knots) A.push(k, wd);
      if (f.bands) { A.push(1, f.bands.length); for (const [a, b, c] of f.bands) A.push(a, b, c[0], c[1], c[2]); } else A.push(0);
      A.push(f.L, f.e); arr(A, f.base);   // (the whole of its attributes: its bones' slots may lie past L)
      break;
    }
    case 7: {
      A.push(w.G); arr(A, w.X); arr(A, w.T); arr(A, w.fb); arr(A, w.gb);
      const f = w.atf;
      if (!f) { A.push(0); break; }
      A.push(1); arr(A, f.S); A.push(f.own); arr(A, f.skinIdx); arr(A, f.base);
      break;
    }
    case 8: A.push(w.A[0], w.A[1], w.A[2] ?? 0, w.B[0], w.B[1], w.B[2] ?? 0, w.C[0], w.C[1], w.C[2] ?? 0, w.r); break;
    case 9: A.push(w.h, w.C.length); for (const c of w.C) if (!enc(c, L, A)) return false; break;
    default: return false;
  }
  return true;
}
// (a field's module copy freed when nothing holds its dist or at any more)
const gone = typeof FinalizationRegistry !== "undefined" ? new FinalizationRegistry((id) => W?.sdf_free(id)) : null;
export function fastField(P, L, sharp, jsDist, jsAt) {
  if (!W) return null;
  const A = [P.length];
  for (const q of P) if (!enc(q, L, A)) return null;
  const prog = Float64Array.from(A), [ptr, bytes] = give(prog);
  const id = W.sdf_new(ptr, prog.length, L, sharp);
  W.dealloc(ptr, bytes);
  // (a TRAP in the module -- a case the port gets wrong, which wasmcheck.html exists to find -- puts this field back on
  //  sculpt.js's own closures for good, the primitives' distances with it: the same numbers, only slower)
  let dead = false;
  const fall = (e) => { if (dead) return; dead = true; console.warn("mvcore.wasm: a field fell back to the JS --", e.message); P.forEach((q) => { if (q.dj) q.d = q.dj; }); };
  const h = { id }, dist = (x, y, z) => {
    if (!dead) try { return W.sdf_dist(h.id, x, y, z); } catch (e) { fall(e); }
    return jsDist(x, y, z);
  };
  // (a call may let the memory grow -- sdf.rs lists a block's shapes as it comes to it -- and every view of it is then void:
  //  asked for anew on either side of one)
  let buf = null, o = null;
  const held = () => { if (buf !== W.memory.buffer) { buf = W.memory.buffer; o = new Float64Array(buf, W.sdf_out(h.id), Math.max(1, L)); } return o; };
  const at = (x, y, z, out) => {
    if (!dead) try {
      const n = Math.min(L, out.length), given = held();
      for (let k = 0; k < n; k++) given[k] = out[k];
      const d = W.sdf_at(h.id, x, y, z);   // (out is written only once it returns: a trap leaves it as it was)
      const got = held();
      for (let k = 0; k < n; k++) out[k] = got[k];
      return d;
    } catch (e) { fall(e); }
    return jsAt(x, y, z, out);
  };
  dist.h = at.h = h;
  // (and each primitive's own distance from the module too -- the same numbers; the prims hold h, so the field lives
  //  as long as any of them is held)
  P.forEach((q, i) => {
    if (q.paint) return;
    q.dj = q.d; q.h = h;
    q.d = (x, y, z, cut = Infinity) => { if (!dead) try { return W.sdf_prim_d(h.id, i, x, y, z, cut); } catch (e) { fall(e); } return q.dj(x, y, z, cut); };
  });
  gone?.register(h, id);
  return { dist, at };
}

// ---- the PNG tiles --------------------------------------------------------------------------------------------------
let zb = { ptr: 0, bytes: 0 }, ob = { ptr: 0, bytes: 0 };
const room = (b, n) => { if (b.bytes < n) { if (b.bytes) W.dealloc(b.ptr, b.bytes); b.bytes = Math.max(n, b.bytes * 2); b.ptr = W.alloc(b.bytes); } return b.ptr; };
// the IDAT chunks (concatenated: z) of a w x h 8-bit RGBA PNG -> its pixels into `into` (w*h*4 bytes); false if not read
export function pngDecode(z, w, h, flip, into) {
  if (!W) return false;
  const n = w * h * 4, zp = room(zb, z.length), op = room(ob, n);
  new Uint8Array(W.memory.buffer, zp, z.length).set(z);
  if (!W.png_decode(zp, z.length, w, h, flip ? 1 : 0, op)) return false;
  into.set(new Uint8Array(W.memory.buffer, op, n));
  return true;
}

// ---- a face's smoothed normals and hollows (facecavity.js) ----------------------------------------------------------
const f32 = (a) => a == null || a instanceof Float32Array;
// float32 arrays into the module (null: 0), f run over their pointers, the result (m floats) copied out, all freed
function withArrays(arrays, m, f) {
  const given = arrays.map((a) => (a ? give(a) : [0, 0])), outB = m * 4, out = W.alloc(outB);
  try { f(...given.map(([p]) => p), out); return new Float32Array(W.memory.buffer, out, m).slice(); }
  finally { for (const [p, b] of given) if (b) W.dealloc(p, b); W.dealloc(out, outB); }
}
export function faceSmooth(P, N, hm, wm, C) {
  if (!W || ![P, N, hm, wm].every(f32)) return null;
  const n = P.length / 3;
  return withArrays([P, N, hm, wm], 3 * n, (p, nr, h, w, out) => W.face_smooth(n, p, nr, h, w, C.r, C.cos, out));
}
export function faceCavity(P, N, hm, C) {
  if (!W || ![P, N, hm].every(f32)) return null;
  const n = P.length / 3;
  return withArrays([P, N, hm], n, (p, nr, h, out) => W.face_cavity(n, p, nr, h, C.r[0], C.r[1], C.k[0], C.k[1], C.max, out));
}
