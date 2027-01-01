# The numeric cores in Rust / WebAssembly

`wasm/` is a Rust crate (`mvcore`) built to `mvcore.wasm` by `code/rust/build.sh`, the way the map app does it
(`../map/wasm`). There is no bindings generator: memory is handed over with `alloc`/`dealloc` and read as typed
arrays. `wasmcore.js` loads the module and wraps it. Every thread loads its own copy: the main page, each body
worker (`bodyworker.js`) and the far-heads worker (`faceworker.js`). Shared memory (`SharedArrayBuffer`) is not
used, because it needs a cross-origin-isolated page, which the plain static server does not give.

Every port computes **the very same bits** as the JS it stands in for. The operations run in the same order on
IEEE doubles with no fused multiply-adds. `Math.min`, `max`, `sign` and `round` are reproduced with their NaN
and −0 rules, and V8's `Math.hypot` is reproduced as `sculpt.js` `hyp3`. That is why the baked shapes, the pregen
cache and every check stay valid whichever path ran. The JS stays as the fallback, used in three cases:
- `?wasm=0` on the page (it is handed on to the body workers);
- a missing `mvcore.wasm`;
- a browser without WebAssembly.

    sh code/rust/build.sh                      # cargo build --release --target wasm32-unknown-unknown -> mvcore.wasm (~90 KB)
    python3 test/wasmcheck.py [every]    # wasmcheck.html: creature shapes and dresses, JS against wasm, to the bit; tiles

Toolchain (Fedora): `dnf install rust-std-static-wasm32-unknown-unknown lld`. `wasm-opt` is used if present.

## What was measured (2026-11-25)

CPU profile of a modern load from the cache (seed 135623304), page and workers. The profiler is
`scratchpad/cpuprof.py`: CDP `Profiler` on the page and on its auto-attached workers.

| where | busy | what |
|---|---|---|
| body workers, load | 25.5 s | `sculpt.js` field 11.1 s (`far`, `hyp3`, `dist`, `at`, `roundCone`, the primitives' distances), `sharp.js` 5.9, `bodymesh.js` 5.8, GC 1.9 |
| page, load | 39 s | three.js 10.6 s, `bake.js` 2.6, PNG tiles 2.2 (`pngRGBA` + inflate), `expr.js` 1.6, `facecavity.js` 1.5, posing 1.3 |
| page, steady 15 s | 14.8 s | three.js / WebGPU submission almost all of it; posing (`writeAnimal`, `composite.js`) ~1 s |

Ranked by what Rust can take (pure numbers over arrays, hot, and self-contained):

1. **The signed-distance field** (`sculpt.js` `field`). Most of the body workers' time, in both the dress and the
   shape builds. Ported.
2. **The PNG tiles** (`pregen_tiles.js` `pngRGBA`). Inflate plus unfilter, on the main thread. Ported.
3. **A face's hollows and smoothed normals** (`facecavity.js`). Spatial-hash sums, main thread and face worker.
   Ported.
4. Not ported:
   - three.js's own work: not ours.
   - `expr.js`: a parser re-run on every evaluation. The fix is to parse each expression once, in JS, but the file
     is hashed into three pregen sections, so that waits for the next full rebuild.
   - Posing: it works on live object graphs, a large redesign for ~3 % of steady main-thread time.
   - `sharp.js` / `bodymesh.js` (their own share of the dress): hashed by the mesher, and their work is mostly
     calls into the field, now fast.
   - `surfaceNets` / `simplify`: only shape builds use them, and a load uses the baked shapes.

## The modules

**sdf** (`code/rust/src/sdf.rs`). `sculpt.js` `prepare` still prepares each primitive in JS (rotations, curves,
bounding spheres, sheets' face orders) and leaves its numbers in `q.w` (`q.wl` the lumps). `wasmcore.js` `fastField`
encodes them as one flat f64 program. `sdf.rs` reads it and evaluates `dist` and `at`, and each primitive's own
distance (`q.d`, which `patternsMesh` asks for).
- It covers every kind: sphere, ellipsoid, box, cone, tube, sweep (its arc-position attributes too), sheet, tri,
  dabs, and lumps on any of them.
- `sculpt.js` `useFastField` installs it: the workers and the page do so at start.
- A field's module copy is freed when its closures are collected (`FinalizationRegistry`).
- Measured on 89 looks (every 12th, `wasmcheck.html`): shape builds 94.3 → 60.5 s, dresses 15.6 → 10.4 s. Every
  array is bit-identical.

**png** (`code/rust/src/png.rs`). zlib inflate (fixed and dynamic Huffman, stored blocks) and the five scanline filters,
into the caller's buffer. 40 tiles: 276 → 163 ms, identical bytes.

**cavity** (`code/rust/src/cavity.rs`). `smoothArrays` and `cavityArrays`, with the same unique-point keys, the same
cell lists in the same order and the same float32 results. 2–3× faster: 60 000 vertices, 1111 → 564 ms.

## In a load (2026-11-25)

Modern town, seed 135623304, from the cache, baked shapes. The times count from navigation, two runs each
(`scratchpad/bodytime.py`: `bodies.js` `BUILDS` still for 20 s):

| | ready | last creature dressed | browser peak |
|---|---|---|---|
| `?wasm=0` | 24.4–24.5 s | 40.6 s | 2117–2207 MB |
| wasm | 23.5–23.6 s | 36.4–37.2 s | 2080–2117 MB |

The creatures are done ~4 s sooner: the dressing after ready goes from 16.1 to ~13.3 s.

`wasmcheck.html`:
- every 5th look, with its family's paints: 213 looks, shapes 239 → 147 s, dresses 38.4 → 25.7 s, all
  bit-identical;
- every 12th look: 89 looks, shapes 92.3 → 55.4 s.

The bodies' bake (`code/build/pregen.py --bodies`) took 172 s for 445 shapes.

**The mesher's hash.** `bodies.js` keys the baked shapes on the text of `bodymesh.js`, `sculpt.js` and `sharp.js`.
`sculpt.js` gained the hook, so the shapes were re-baked. `wasm/` and `wasmcore.js` are not in that hash: they give
the same bits, so they can change without a re-bake. Run `test/wasmcheck.py` after any change there.

**A port bug costs speed, never a creature.** `sculpt.js` hands the module its own closures too. If a module call
traps, `wasmcore.js` puts that field back on the JS for good (a console warning says so). The first bake caught one
such bug, which the check then learned to cover: a look of a family is read with 3 attributes while a sweep's bone
slots lie past them. A `Float64Array` drops those writes, and the Rust now does too.

## Threads

The body workers (2, `bodies.js` `WORKERS`) and the face worker each instantiate the module. The work they do is
already split across threads by job. WebAssembly makes each job cheaper and keeps the field's state out of the JS
heap, which means less garbage per dress.

More body workers were tried with wasm (`?bodyworkers=N`, two runs each):
- 3 workers: the last creature dressed 36.1–36.2 s, peak 2087–2165 MB;
- 4 workers: 35.2–35.4 s, peak 2200–2445 MB.

The dressing waits on the town asking for its creatures more than on the workers, so `WORKERS` stays at 2.

## Left as options

- **Batching `at`.** `sdf_at_many` exists: n points at once, ~35 % cheaper than one call a point. Using it means
  editing `bodymesh.js`'s per-vertex loops (hashed: a re-bake) for ~0.3 s of a load.
- **`surfaceNets` and `simplify` in Rust.** They would speed the shape builds: the bake, and a species edited since
  it. A load uses none.
- **`expr.js`.** Parse each expression once, in JS. That edit is due at the next full pregen rebuild.
