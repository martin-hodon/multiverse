# Review 3: rendering and bodies

Area: `code/js/{engine,creatures,plants,sky,patterns}`, `code/rust`, and the intent in `docs/engines.md`, `docs/webgpu.md`, `docs/wasm.md`. Read on 2026-12-31 while the tree was being worked on, so every line number comes with a function name.

How to read the evidence:

- MEASURED: a number this project measured itself and wrote down (docs or comments). I ran no browser and took no timings.
- COUNTED: counted from the source by a script or by hand.
- RUN: I ran a small read-only node script against the project's own modules.
- ESTIMATED: my arithmetic.
- Statements about three.js or WebGPU say "vendor" when I read them in `code/vendor/vendor_three.js` (r0.185.1), and "assumed" when they are general knowledge I did not check there.

Coverage: read closely: `composite.js`, `skeleton.js`, `bodies.js`, `gpuonly.js`, `batchpool.js`, `merge.js`, `plants/render.js`, `bodyworker.js`, `bodystore.js`, `bcpool.js`, and the JavaScript part of `shell.js`. Read in part: the WGSL of `shell.js`, `grass.js`, `bake.js`, `bodymesh.js`, `sculpt.js`, `sharp.js`. Only in outline (header, declarations, search results): `flowers.js`, `grow.js`, `coatpat.js`, `mammals.js`, `dragons.js`, `sky/*`, `patterns/*`, the Rust sources. Findings about the last group are therefore about structure, not about their arithmetic.

## 1. Map

The area is about 116 JavaScript files, 2.3 MB of source, plus 53 kB of Rust.

| Part | What it does | Main files |
| --- | --- | --- |
| Skeleton | turns a definition into a flat part list and poses it on the CPU each frame | `engine/skeleton.js` (`compileDef`, `writeAnimal`) |
| Figure pool | keeps every posed part as texture rows, uploads the changed rows, handles visibility and level of detail | `engine/composite.js` |
| Shell engine | draws people, statues and overlays as swept lathes; the vertex shader reads the rows | `engine/shell.js`, `composite_wgsl.js`, `banner_wgsl.js`, `loft.js` |
| Sculpted bodies | creatures: a signed-distance field, meshed and simplified in workers, skinned on the GPU, cached in IndexedDB | `creatures/{bodyspec,sculpt,bodymesh,sharp,simplify,mouths,bodyfar,bodypack,bodyworker,bodystore,bodies}.js`, `coatpat.js` |
| Numeric cores | the same field, a PNG decoder and the face hollows in Rust | `code/rust`, `engine/wasmcore.js` |
| Plants | grown skeletons, meshes, painted atlases, instanced draws in four levels | `plants/{grow,mesh,bake,render,flowers,grass}.js` |
| Sky | dome, clouds, weather, night lights, particles | `sky/*.js` |
| Patterns | 2D drawing languages for floors, glass, murals, mosaics | `patterns/**` |
| three.js adaptation | memory release, 16-bit indices, reversed depth, merging, pools | `engine/{gpuonly,depth,merge,batchpool,bounds}.js` |

The flow for one figure is: definition → `compileDef` → `writeAnimal` each frame → rows in the pool, or bones in `bodies.js` → shader.

Dependencies between directories (COUNTED, import statements by file):

- `engine` is imported by almost everything: people 19, arch 12, plants 8, creatures 6, sky 4.
- `engine` also imports upward: arch 3, creatures 2, plants 1, people 1 (ENG-14).
- `arch` imports `patterns` 18 times; `creatures` and `people` import each other (4 and 5).
- There is one real import cycle in the area: `anim.js`, `banner.js`, `skeleton.js`.
- The most imported modules are `creaturefold.js` (50), `patterns.js` (24), `grass.js` (23, mostly for the wind and mask values rather than for grass) and `light.js` (21).

## 2. What works well and should be kept

- **Work follows change.** `touch` in `composite.js` uploads only the changed ranges, `shell.push` compares before it writes, and `bodies.js` uploads bones only when the pose counter moved. `docs/engines.md` ("The draws were not expensive") records why.
- **Draw calls are treated as the main CPU cost**, with a measured price (16–20 µs each, MEASURED in comments). The result is sound: one instanced draw per look, `BatchedMesh` for very far bodies, joined far levels for plants, a single 256-bone shader.
- **Shape and dress are separate** in the body builder, so all coats of a species share one expensive mesh.
- **Fallbacks exist and are comparable.** Many choices have a `?switch=0`, which makes comparing two builds a reload. The wasm field falls back to JavaScript on a trap.
- **The good worker pattern is already here.** `arch/finishpool.js`, `people/heads.js` (`toMain`) and the helper pool in `bodyworker.js` all recover from a failed worker.
- **Growing pools build a new mesh and retire the old one later** (`batchpool.js`). This avoids changing a buffer that is in use.
- **One light function** (`engine/light.js`) and one grass colour (`grass.js`) are shared by all shaders that need them.
- **Comments give reasons and measurements.** Those parts are valuable. ENG-20 is about the rest.

## 3. Findings, by payoff

### ENG-01 The body cache does not notice changes in half of the code that builds a body
**Severity** high · **Kind** correctness, architecture · **Effort** S · **Risk** low

**Evidence.** `mesher()` in `creatures/bodies.js` (about l.107) hashes the text of four files: `bodymesh.js`, `sculpt.js`, `simplify.js`, `sharp.js`. The stored body is keyed with that hash (`key`, l.228). The worker, however, runs `withMouth(withVeryFar(dressSteps(...)))` and then `packBody` (`bodyworker.js`, end of `onmessage`). So the result also depends on `mouths.js`, `bodyfar.js`, `bodypack.js`, `base/rng.js` and `base/num.js`. None of these is hashed. The only guard is `if (hit?.vfar)` (l.230), which tests that a very far mesh exists, not which version made it. `docs/wasm.md` names only three hashed files. The Rust field is not in the key either.

**Consequence.** Someone edits a mouth or the packed layout, reloads, and gets the old body from IndexedDB. With a changed packed layout the bytes are read with the wrong meaning. The opposite error exists too: a comment edit in any of the four files invalidates all cached and all baked shapes. `base/num.js` says in its header that these files may not use it for that reason, so the cache is now shaping the source code (ENG-17).

**Instruction.**
1. Create `creatures/bodyversion.js` with `SHAPE_VERSION` and `DRESS_VERSION`, two integers, and a comment that lists what each covers.
2. Key shapes and the baked index with `SHAPE_VERSION`, and dressed bodies with both.
3. Add `test/bodyversioncheck.mjs`. It strips comments and white space from the covered files, hashes them, and compares with a hash stored next to the version. It fails with "body code changed: raise DRESS_VERSION or confirm the output is the same".
4. Derive the covered file list in that test from the import graph of `bodyworker.js`, so that a new import cannot be forgotten.
5. If a full change is not wanted now, add the five missing files to the array in `mesher()`. That is one line, but it causes one full rebuild, so ship it together with the next deliberate re-bake.

**Proof.** The new check, and a manual test: change a number in `mouths.js`, reload, see the change.

### ENG-02 A failed worker leaves its job waiting for ever
**Severity** high · **Kind** correctness · **Effort** S · **Risk** low

**Evidence.** In `bodies.js`, `newWorker()`, `w.onerror` only prints a warning. `w.busy` stays 1 and the job stays in `waiting`, so its promise never settles. `pump()` skips busy workers. In `engine/bcpool.js`, `compress()` has the same gap: `onerror` warns, the promise has no reject path, and the caller `compressedAtlas` (`plants/bake.js`) has no `catch`. Errors thrown inside a body job are caught and posted back, so this concerns a worker that fails to start, fails to load an import, or runs out of memory. No timeout exists in either file.

**Consequence.** For bodies: that species never appears, and whoever awaits it, such as the loading screen through `bodiesSoon`, waits for ever. With one worker the whole queue stops. For the spray atlas: the texture stays blank, so all leaves of that species stay invisible (the comment in `bake.js` says they are not drawn until the levels arrive), and because `P.jobs` never empties the workers are never closed.

**Instruction.**
1. Write `base/workerpool.js`: `createPool({ url, size, idleMs, order, fallback })` with `run(msg, transfer) → Promise`. On `error` or `messageerror` it terminates that worker, retries the job once in a new one, and then calls `fallback(msg)` or rejects.
2. Move `bcpool.js` onto it first, as the smallest user. Its transferred pixels are gone after a failure, so the fallback must rebuild them or the job must keep a copy until the reply.
3. Move `bodies.js` next. Keep `rank` as `order`, and use the existing main-thread branch of `inWorker` as `fallback`.
4. Later move `finishpool.js`, `heads.js`, `country/builders.js` and the two pools in `archmat.js`. There are 12 `new Worker` sites under `code/js` and one in `index.html` (COUNTED).

**Proof.** A node test with a fake `Worker` class that fires `onerror`: every promise must settle.

### ENG-03 A head without idle movement never turns, or stays turned
**Severity** medium · **Kind** correctness · **Effort** S · **Risk** low

**Evidence.** `writeAnimal` in `engine/skeleton.js` adds `an.look * p.look` to the head's rotation (l.583). A few lines later (about l.662) a part that "never moves in its parent" takes a matrix cached on the shared compiled part, `p._lm`. The condition excludes `anim`, `ik`, `drape`, `trail`, `fl`, `leg` and perching, but not `look`. RUN: I posed a fresh gecko, frog, monitor and owl with `look` 0, 1, 0. The head matrix never changed after the first call. If the first call had `look` 1, the head stayed turned. The cow and the wolf, whose heads have an idle movement, were right. RUN over `allLooks()`: 88 of 1761 looks have such a head, among them owls, parrots, eagles, frogs, geckos, monitors and scorpions.

**Consequence.** The cache belongs to the definition, so the first animal posed decides for all of its species. A sitting bird is not affected while perched, because that branch is excluded. The visible case is the creature the player rides or is, whose `look` is set by `bodyTurn` in `index.html` (about l.7478): its head does not follow the eyes, or is stuck at an angle.

**Instruction.** Add `&& !(an.look && p.look)` to the condition. Better, let `compileDef` set `p.still = true` once from the static properties, and test `p.still && !lookHere && !held && ...` in `writeAnimal`, so that the list of exceptions is in one place.

**Proof.** A new `test/posecheck.mjs`: for every look, pose with `look` 0, 1, 0; the first and the third result must be equal and the second must differ for the head.

### ENG-04 A full shell bucket silently drops parts of figures
**Severity** medium · **Kind** correctness · **Effort** M · **Risk** medium

**Evidence.** `SHELL_ROOM` is 4096 (`shell.js` l.3065). `composite.js` (l.239–243) allocates 4096 and passes `cap: P.cap` by value, so the shell always sees 4096, although the pool doubles later. In `push()` a full bucket sets `b.want = Math.min(cap, ...)`, which is 4096, and skips the chain. `grow()` acts only if `b.want > b.room`, which is 4096 > 4096. The bucket never grows, and the warning written for this case can never print. `resize()` is empty.

**Consequence.** The comment in `grow()` says a far bucket held 3224 chains in a whole town, so the limit is about 27 % away (ESTIMATED). Beyond it, people lose arms or clothes in the distance without any message. If the cap were simply raised, the known and unsolved bug "a bucket grown after it has been drawn still draws only its old room" would appear.

**Instruction.**
1. Now: count skipped chains in `push()` and warn once with the bucket and the number. Show the number in `stats()`.
2. Then replace growing by adding: when a bucket is full, open a second bucket of the same grid with its own mesh. The comment in `grow()` records that a bucket born with its room draws everything, so this avoids the unsolved bug. The cost is one more draw, only when needed.
3. Remove `cap`, `resize`, `want` and `grow`.

**Proof.** A test page with 5000 far figures; `stats()` must list them all, and a screenshot must show whole figures.

### ENG-05 `shell.js` is several programs in one file, and one shader function is 1160 lines long
**Severity** high · **Kind** architecture, readability · **Effort** L · **Risk** medium

**Evidence.** `engine/shell.js` has 3275 lines and 231 kB. About 600 lines are JavaScript and 2600 are WGSL inside strings (COUNTED). `shellPoint` runs from l.1072 to about l.2234. It takes 12 or more parameters and returns a `mat4x4` whose 16 numbers have positional meanings. `shellShade` follows with about 230 lines, `makeDressFns` (l.415) with 340. One file contains lathes, cut rims, cloth, folds, statues and their anatomy, fingers, face marks, self-shadow, level of detail and buffers. One comment block ("THE RIM IS THE TRIANGLE'S OWN BOUNDARY") stands there twice. The header still describes "nine grids" and compares itself with the deleted SDF engine.

**Consequence.** A person changing a skirt has to hold a statue's shoulder in mind. No tool checks the text until a browser compiles it. Every vertex of every figure runs through the code for all cases, because there is one material.

**Instruction.** Split without changing the resulting WGSL:
1. First write a snapshot tool: a node script that builds the shell functions, collects the WGSL text and writes a hash per function to the scratch folder. After each step the hashes must be the same.
2. Move the JavaScript: `engine/shell/chains.js` (`shellChains`, `classOf`), `engine/shell/buckets.js` (grids, push, end), `engine/shell/index.js` (`createShell`).
3. Move whole WGSL functions: `shell/dress.wgsl.js`, `shell/anatomy.wgsl.js`, `shell/stone.wgsl.js`, `shell/shade.wgsl.js`, `shell/point.wgsl.js`.
4. Only then cut `shellPoint` along its existing branches: plate and rim, single part, chain, cloth, face mark. Each becomes a function returning a WGSL `struct`; `shellPoint` selects. From here the text changes, so compare screenshots. `wgslFn` parses function headers itself, so test struct returns on one small function first (assumed, not checked in the vendor source).
5. Consider separate materials for cloth, stone and plain lathes last, after a GPU measurement.

### ENG-06 The packed part format is written and read by hand in many places
**Severity** high · **Kind** architecture · **Effort** M · **Risk** low

**Evidence.** `composite.js` `add` writes flags into one float (1, 2, 4, 8 × pattern, 256, 512, 1024, 2048 × stone, 16384). `shell.js` and `composite_wgsl.js` decode them with their own literals. A tube's radius and bulge are packed as `-2 - (r2 + 4096 × bulge)` and unpacked in `banner_wgsl.js` `tubeUnpack` and again in JavaScript in `shell.js`, `composite.js` and `instanced.js`. `push()` in `shell.js` packs four things into `b.part[w + 3]`: `2 + round(k × 100) + 256 × round(ease × 1e4) + 1048576 + 2097152`.

**Consequence.** Adding one flag means finding every reader by searching for a number. A wrong bit gives a wrong picture, not an error. The last packing is exact only up to 2^24 in a 32-bit float (arithmetic), and its fields have no range check.

**Instruction.** Create `engine/partlayout.js`, free of three.js, with a table of fields (`name`, texel, component, shift, width). From the table generate `pack(fields)`, `unpack(value)` and `wgslUnpack(name)`. Convert the tube packing first, then `b.part`, then the flags. Add `test/layoutcheck.mjs`: pack and unpack every field at its limits, through `Math.fround`, and check that fields do not overlap.

### ENG-07 Knowledge about three.js internals is spread over the code
**Severity** high · **Kind** architecture · **Effort** M · **Risk** low

**Evidence.** Private names used (COUNTED by search):

| Place | Internal |
| --- | --- |
| `engine/gpuonly.js` | `renderer._objects.createRenderObject`, `backend.attributeUtils.createAttribute`, `updateAttribute`, `_getBufferAttribute`, `device.createBuffer` |
| `engine/depth.js` | replaces `device.createRenderPipeline` and its async form to turn depth bias |
| `engine/batchpool.js` | `_geometryInfo` |
| `creatures/bodies.js` | `_indirectTexture`, `_matricesTexture`, `backend.get(x).buffer` |
| `engine/composite.js`, `arch/archmat.js` | `backend.get(texture).texture` and `device.queue` |
| `arch/architecture.js` | `_instanceInfo` |
| `html/index.html` | `_getFrameBufferTarget` |
| `engine/mirrors.js` | replaces the reflector's `updateBefore` |

Several guards are silent. `trackRenderObjects` returns `false` if `_objects` is missing, and `index.html` ignores the result.

**Consequence.** After an upgrade, some of these fail loudly and some just stop working: memory is no longer released, or indices are 32-bit again. Nobody is told.

**Instruction.** Create `engine/three_adapter.js` as the only file allowed to name a private member. Export `installPatches(renderer)`, `textureOf(renderer, tex)`, `bufferOf(renderer, attr)`, `writeRows(...)`, `batchInfo(mesh)`. `installPatches` checks `THREE.REVISION` and that every member exists with the expected type, and prints one list of what is missing. Add a static check that fails when another file contains one of these names. Move one call site at a time; behaviour does not change.

### ENG-08 The figures' upload depends on an undocumented draw order
**Severity** medium · **Kind** architecture, correctness · **Effort** M · **Risk** medium

**Evidence.** `P.sync` runs in `onBeforeRender` of a hidden "driver" mesh with `renderOrder` 2 (`composite.js` l.250–254). The shell meshes have `renderOrder` 1, so they are recorded first. The row texture is still current only because `queue.writeTexture` is executed before the pass is submitted (assumed from the WebGPU queue model). The instance lists, visibility and counts, however, are set after the shells were recorded, so they belong to the previous pass.

**Consequence.** In a frame with a mirror or a painting, the main view can use lists made for the other camera, for one frame. It also explains why `push()` must not change a geometry and has to defer growth. The rule is not written where `renderOrder` is set.

**Instruction.** Export `syncFigures(renderer, camera)` from the pool. Call it in `index.html` directly before each `renderer.render(scene, camera)`, and in `mirrors.js` and `paintings.js` before their views. Keep the driver for one release with an assertion that the sync has already happened for this camera, then delete it. **Proof:** compare screenshots of a scene with a mirror, and `?profile` numbers.

### ENG-09 The CPU repeats work for figures that did not change
**Severity** medium · **Kind** performance · **Effort** M · **Risk** medium

**Evidence.**
- The pool keeps rows in camera space (`PIPE.viewSpace`). When the camera moves, the rows of every visible figure are transformed and uploaded again, also for a statue, and once more for each secondary view.
- `shell.push` runs for every visible figure in every pass. Per chain it creates the closure `put` and the result of `c.map(...).find(...)`. For marks it also runs `filter().concat()`. All results except the bucket depend only on the part list and `an.base`.
- `yieldArms` in `skeleton.js` creates an object and three closures per dressed figure per frame.

`docs/wasm.md` puts posing at about 1 s of 14.8 s busy time in a 15 s run (MEASURED), and submission by three.js far above it. So this is worth doing for garbage and for crowds, not as the first performance step.

**Instruction.**
1. Precompute chain records: for each part list and band an `Int32Array` with the 16 values relative to `base`. `push()` then adds `base` and copies. Invalidate when `an.base`, the band or a mark's visibility changes.
2. Move `put` out of the loop.
3. Then try world-space rows with a per-figure origin and one view matrix in the shader. The origin keeps the precision that view space gives today. A standing figure then costs no upload.

**Proof.** `mark()` times for the pool and `stats().kb` before and after, in the same town.

### ENG-10 Plant and particle buffers are marked for upload on every pass
**Severity** low to medium · **Kind** performance · **Effort** S · **Risk** low

**Evidence.** Vendor: `Attributes.update` uploads when the version changed **or** `usage === DynamicDrawUsage` (l.31003), once per attribute per `render()` call (l.31307). `updateAttribute` writes the ranges if there are any, clears them, and writes the **whole** array if there are none (l.81121 onward). `plants/render.js` `makeDraw` (l.418) sets this usage on both instance arrays. Their capacity is `(instances + reserve) × 2`. So the first pass of a frame sends ranges, and each further pass that draws the plants, such as a mirror or the water reflection, sends the full arrays. The grass fringe would add another pass, but it is off by default (`base/config.json`, `grassFringe: false`). `instanced.js` l.234 and `docs/engines.md` ("The draws were not expensive") already warn against this usage. In the area it is also set in `shadows.js`, `footprints.js`, `fireworks.js`, `lightning.js`, `leaves.js`, `rainsplash.js`, `nightglow.js` and `butterflies.js`. Several of these keep their own `dirty` flag, which the usage defeats: 900 footprints and 720 leaves are sent again every frame although they rarely change.

**Consequence.** With a reserve of 500 trees, one draw has at least 1000 × 32 bytes = 32 kB, multiplied by draws and extra passes (ESTIMATED). The particle pools are small. This is waste, not a crisis.

**Instruction.** Remove `setUsage(DynamicDrawUsage)` where `needsUpdate` is already set on change. Check each file: a pool that never sets `needsUpdate` relies on the flag. Add a small helper `engine/dynamicattr.js` with `touch(attr, from, count)`, taken from `composite.js`, and use it in `plants/render.js` too. A static check can then forbid the constant.

### ENG-11 `writeAnimal` and `compileDef` hold every movement of every creature
**Severity** medium · **Kind** readability, architecture · **Effort** L · **Risk** medium

**Evidence.** `writeAnimal` (`skeleton.js` l.486, 311 lines) handles about twenty features in one loop: gait, flight, perching, standing upright, look, drape, slide, lift, trail, hinge and more. Conditions name several features at once; ENG-03 is a bug of exactly this kind. `compileDef` (l.163, 199 lines) creates one literal of about 80 fields for all engines. The function uses shared scratch matrices, and `lastFrames()` returns one of them, valid only until the next call.

**Instruction.**
1. Write a golden test first: node, 30 definitions, 10 poses each, with a hash of the output matrices.
2. Turn features into functions `(ctx, part, an)` in `engine/pose/{gait,flight,perch,look,cloth,trail}.js`.
3. Let `compileDef` give each part the list of functions it needs, so that a plain part runs none.
4. Give `writeAnimal` an output argument for the frames instead of `lastFrames()`.

### ENG-12 Rust and JavaScript equality is checked only in a browser, and not for every core
**Severity** medium · **Kind** practice, correctness · **Effort** M · **Risk** low

**Evidence.** Three cores are said to give the same bits: field, PNG and cavity. `test/pages/wasmcheck.html` compares shapes, dresses and tiles. It contains no call to the cavity functions, although `people/facecavity.js` uses them (COUNTED: no match for "cavity" or "smooth"). The default run checks every twelfth look. The field is passed as a positional list of numbers, encoded in `wasmcore.js` and decoded in `sdf.rs` `read_prim`, without a version. `build.sh` runs `wasm-opt` only if it is installed, so two machines produce different files. Nothing ties `mvcore.wasm` to its source. The current file is newer than the sources, so there is no sign that it is stale today. The lib.rs comment and `docs/wasm.md` name old paths.

**Consequence.** An error in the hollows of a face would go unnoticed. A new primitive added on one side only is found by chance, or by a trap in play.

**Instruction.**
1. Add `test/wasmparity.mjs` in node: load `mvcore.wasm` from disk, build fields for one look per primitive type plus random primitives with fixed seeds, and compare bits. Add face hollows and three PNG tiles. Put it into `test/checks.mjs`.
2. Send a layout version as the first number of the field program and return 0 from `sdf_new` if it differs.
3. Let `build.sh` require `wasm-opt`, or never use it, and write a hash of `src/*.rs` to `mvcore.src.txt`. The check compares it.
4. Correct the paths in `lib.rs` and `docs/wasm.md`.

### ENG-13 Shaders are not checked before a browser compiles them
**Severity** medium · **Kind** practice · **Effort** M · **Risk** low

**Evidence.** About 260 `wgslFn(` calls exist in the code (52 in `coatpat.js`, 42 in `shell.js`). No file under `test/` mentions WGSL (COUNTED). `scriptcheck.mjs` parses scripts, which sees a shader as a string. Small functions are written again and again: the hash constant `43758.5` appears in 28 files outside the vendored code, 13 of them in this area.

**Instruction.**
1. `test/wgslcheck.mjs`: load the modules in node, collect the text of every `wgslFn` with its includes, and run a WGSL validator over each. Choose the validator with the user, because it is a new development dependency (`naga` fits the installed Rust tool chain).
2. Until then a cheap static check helps: balanced brackets, unique function names among includes, every called function included.
3. Move hashes and value noise to `engine/wgsl/noise.js`. Keep the numbers of each variant, because changing a hash changes every pattern.

### ENG-14 The engine layer imports from the layers above it
**Severity** medium · **Kind** architecture · **Effort** M · **Risk** low

**Evidence.** `shell.js` imports `arch/sunshadow.js` and `people/fabric.js`; `shadows.js` imports `arch/sunshadow.js`; `instanced.js` imports `plants/grass.js` and `arch/textures.js`; `composite.js` imports `creatures/bodyspec.js`; `skeleton.js` imports `creatures/chewing.js`. `grass.js` in turn imports the occluder scene from `composite.js`, and 23 files import `grass.js`, mostly for wind and mask values.

**Consequence.** No engine file can be tested or reused without buildings, people and lawn. Load order matters.

**Instruction.** Make `engine/world_uniforms.js` for wind, snow, wetness, cloud and mask mode, and `engine/layers.js` for the layer numbers and the occluder scene. Keep re-exports in the old files for one step. Move `sunshadow.js` into `engine`. Pass `fabricNode`, `chew` and `sculptOf` as parameters of `createShell`, `compileDef` and `add`. Add a check with the permitted directions.

### ENG-15 Device loss ends the page, but the page goes on working
**Severity** medium · **Kind** correctness, practice · **Effort** S for the first step · **Risk** low

**Evidence.** Vendor: `_onDeviceLost` logs and sets `_isDeviceLost`; `render` then returns at once. `index.html` (about l.523–545) prints a message for `device.lost` and for uncaptured errors. Nothing stops the frame loop, the workers or direct writes such as `P.upload`, which calls `device.queue.writeTexture`. There is no offer to reload, and the player's state is not saved at that moment.

**Instruction.** Add `engine/devicestate.js` with `lost` and `onLost(fn)`. On loss: stop scheduling frames, terminate the worker pools (easy after ENG-02), save the state if the game has a save, and show a "Reload" button. A full rebuild on a new device is not worth it here, because pixel data is dropped on purpose after upload (`gpuonly.js`). Write that decision down.

### ENG-16 Stores and maps that only grow
**Severity** medium · **Kind** practice, performance · **Effort** S · **Risk** low

**Evidence.** `creatures/bodystore.js` opens "multiverse-bodies" and only gets and puts. Each new mesher hash leaves the old entries for ever. `base/keep.js` already has `keepsake(name, most)` with a time index and `trim()`. In memory, `compiledCache` (`skeleton.js` l.32), `shapes`, `kinds` and `geoms` (`bodies.js` l.178, 261, 362) are strong maps keyed by definition or body and are never cleared.

**Consequence.** Disk use grows with each re-bake until the browser evicts the whole origin (assumed browser behaviour), including things worth keeping. The maps matter in the asset viewer and when the player's body is rebuilt, less in a normal game.

**Instruction.** Replace `bodystore.js` by a `keepsake("multiverse-bodies-2", N)` and delete the old database once. Keep the fast put on the worker. Make `compiledCache` a `WeakMap`; it is only used with `has`, `get` and `set`. For `kinds`, add `releaseBody(body)` where the player's body is replaced.

### ENG-17 Small helpers exist many times, partly because of the cache
**Severity** medium · **Kind** readability · **Effort** S per step · **Risk** low

**Evidence.** `nrm` is defined in 11 files, `lerp` in 9, `hex` in 8, `clamp01` in 6 and `smooth` in 5 of the searched directories (COUNTED by pattern; not every pair is identical). `lin`, `rgb`, `nrm` and `crs` are defined in both `sharp.js` and `bodymesh.js`. `css` and `shade` for canvas colours exist in `flowers.js`, `bake.js` and `patterns.js`, with different meanings of `shade`. `base/num.js` states the reason: hashed files may not import it.

**Instruction.** After ENG-01 the reason is gone. Add `base/colour.js` (`hexToRgb`, `css`, `toLinear`, `lighten`). Replace file by file, only where the bodies are the same expression. Bit-equality of baked shapes can be shown by building ten looks before and after in node and comparing hashes.

### ENG-18 Plant painting and growing are written as very large functions and tables
**Severity** medium · **Kind** readability, architecture · **Effort** L · **Risk** low

**Evidence.** `growPlant` (`grow.js` l.107) is 678 lines. It contains trees, palms, columns, pads, climbers and clipped shrubs as inner functions sharing one closure. `SPRAYS` (`bake.js` l.1064) is one object of about 900 lines, a painter per species, with 147 lines over 160 characters in the file. `plantParts` (`flowers.js` l.1228) is 316 lines.

**Consequence.** Adding a species means editing the middle of a 185 kB file. Species colours and shapes are partly in `assets/plants/*.json` and partly in code. `species.js` lists about 110 JSON imports by hand.

**Instruction.**
1. Split `bake.js` into `plants/paint/{canvas,bark,leaves,fruit,sprays,atlas}.js`, with sprays in one file per family that register into `SPRAYS`. No logic changes. All painters draw from one seeded generator, so the order of calls must stay the same.
2. Split `growPlant` by habit: `plants/grow/{tree,palm,column,pads,climber,clipped}.js` with an explicit context `{ S, r, out }`. **Proof:** hash the skeleton of every species for three seeds before and after.
3. Generate the species import list with the existing catalogue mechanism, or fetch it.
4. Move simple recipes, which are only a `broadSpray` call with numbers, into the species' JSON.

### ENG-19 Dead code, dead parameters and an engine kept for one insect
**Severity** low to medium · **Kind** readability · **Effort** S · **Risk** low

**Evidence.**
- `createComposite(capacity = 256)` never reads `capacity`. There are about 40 calls in the code and the pages (COUNTED), and many compute a value for it. The module variable `driver` (l.46) is not used either.
- `createHerd` of `instanced.js` is used once, for dragonflies (`index.html` about l.5023). `banner.js` and `anim.js` are otherwise only a fallback. `instanced.js` still carries bark relief that nothing drawn uses, and the introduction of `docs/engines.md` still says that trees and clouds are drawn this way.
- `humpback_wgsl.js`, `orca_wgsl.js`, `plesio_wgsl.js` and two JSON files (21 kB) have no importer. Python tools write them, and their functions are pasted into `coatpat.js`.
- Exports that appear only where they are declared: `dabsLaid`, `makePteranodon`, `textureNames`, `drawGreekSheet`, `FIELD_NAMES`, `STRIP_NAMES`, `figureNames`, `paintingNames`, `tileSampler`, `usesOfPattern`, `flowerAtlas`, `MASK_BLOCK_LAYER`, `FRUIT_TREES`.
- `onOutline` in `outline.js` has no user, so its list of hooks is always empty.
- Imports that are not used: `SHADE` in `manes.js` and `bodies.js`, `scaleDabs` in `bodymesh.js`, `ringPieces` in `glass.js`, `cutPane` and `foldLeads` in `glass/panes.js`, `pick` in `greek/field.js`.

**Instruction.** Delete in this order, one commit each: unused imports; exports named above (search once more, since the tree is moving); `capacity` with its callers; the generated WGSL files, after moving their output path into the tool's own folder. Then draw dragonflies with the instanced approach of `butterflies.js`. Before removing `instanced.js`, `banner.js` and `anim.js`, move `segmentFor` (`banner.js`, imported by `skeleton.js`) into `skeleton.js`, and change `index.html` (imports at l.134–175) and `wardrobe.html` l.44, which takes `OUTLINE` through `banner.js`. Functions of `banner_wgsl.js` that the shell uses move to `engine/shell/`. Note that `scaleDabs` is in a hashed file (ENG-01).

### ENG-20 Comments and documents tell history where the reader needs the present
**Severity** medium · **Kind** readability · **Effort** M · **Risk** low

**Evidence.** `shell.js` is 41 % comment. `docs/engines.md` has 3186 lines, and large parts describe the deleted SDF engine. Comments in living code still argue against "the SDF" and GLSL, for example in `grass.js`, where one remark about the screen's y axis and one about clip space each stand twice in a row in `FRINGE_BODY`. In `docs/webgpu.md` the same sentence ("Two rules the harness learned the hard way") was pasted in three places (l.5, 82, 98), one of them in the middle of the introduction. `shadows.js` says that the draw range is not honoured by the WebGPU backend; the vendor source handles `geometry.drawRange`, so that is at least out of date.

What helps: reasons with a measurement ("a draw costs 16–20 µs", "a bucket born with the room draws them all"). What hurts: dates, former values, names of removed things, and long parentheses in the middle of a statement.

**Instruction.**
1. Split `docs/engines.md` into `docs/engine/{overview,shell,bodies,performance}.md`, present tense, and `docs/history/engines-2026.md` with the rest.
2. Adopt a rule: a comment says what is true now and why. A date or "it was" belongs to the history file. Limit one comment block to about eight lines, with a link for more.
3. Apply it when a file is split anyway (ENG-05, ENG-18), not in a separate sweep. Mind hashed files.

### ENG-21 `writeRows` changes shared state and may leave it wrong
**Severity** low · **Kind** correctness · **Effort** S · **Risk** low

**Evidence.** `composite.js` l.506–508 sets `an.base = 0`, calls `writeAnimal`, and restores it. If `writeAnimal` throws, `base` stays 0. The frame loop catches the error and goes on (`index.html` l.7942), so from then on this figure writes over the figure in slot 0.

**Instruction.** Pass the target offset as an argument of `writeAnimal`. As a first step use `try { ... } finally { an.base = base; }`.

### ENG-22 `composite.js` and `grass.js` own things that are not theirs
**Severity** low to medium · **Kind** architecture · **Effort** S · **Risk** low

**Evidence.** `composite.js` contains the figure pool, and also the occluder layer and scene, the hooks for secondary views, the level-of-detail settings, `touch`, and the pose counters. `grass.js` contains the fringe pass, and also ground holes, burrow pits, bare earth, water level, wind and ground snow.

**Instruction.** Move `touch` to the helper of ENG-10, the hooks to `engine/views.js`, and the occluders to `engine/layers.js` (ENG-14). Split `grass.js` into `land/ground_holes.js`, `land/ground_colour.js`, `engine/world_uniforms.js` and `plants/fringe.js`. This is moving code only; do it together with ENG-14.

## 4. Numbers

Counted with `awk` and small scripts. Function lengths come from an indentation scan that misses WGSL in strings; those were measured by hand.

| File | Lines | kB |
| --- | --- | --- |
| `engine/shell.js` | 3275 | 231 |
| `plants/bake.js` | 2293 | 185 |
| `plants/flowers.js` | 2125 | 160 |
| `creatures/coatpat.js` | 1471 | 93 |
| `creatures/bodyspec.js` | 969 | 86 |
| `creatures/bodymesh.js` | 1145 | 81 |
| `creatures/sculpt.js` | 1037 | 75 |
| `creatures/sharp.js` | 1008 | 71 |
| `engine/skeleton.js` | 814 | 69 |
| `patterns/pic2d.js` | 763 | 65 |

| Function | Lines |
| --- | --- |
| `shellPoint` (WGSL, `shell.js`) | about 1160 |
| `SPRAYS` (table, `bake.js`) | about 900 |
| `growPlant` (`grow.js`) | 678 |
| `makeDressFns` (`shell.js`) | 340 |
| `createPlantField` (`plants/render.js`) | 328 |
| `plantParts` (`flowers.js`) | 316 |
| `writeAnimal` (`skeleton.js`) | 311 |
| `createComposite` (`composite.js`) | 298 |
| `createBodies` (`bodies.js`) | 266 |
| `dragonDef` (`dragons.js`) | 236 |
| `mammal` (`mammals.js`) | 234 |
| `shellShade` (WGSL, `shell.js`) | about 230 |

- 37 JavaScript functions have 100 lines or more.
- Longest lines: `coatpat.js` 1006 characters, `shell.js` 639, `composite.js` 448.
- Exports used nowhere outside their own file: about 80. Of these, 13 are used nowhere at all (listed in ENG-19).

## 5. Next steps

Each step can be shipped alone. The checks come before the restructuring they protect.

1. ENG-03: fix the head cache and add `test/posecheck.mjs`.
2. ENG-02: let failed workers settle their jobs in `bodies.js` and `bcpool.js`. The common pool can follow later.
3. ENG-04, step 1: count and report dropped chains.
4. ENG-21: `finally` in `writeRows`.
5. ENG-19: unused imports, dead exports, the `capacity` parameter.
6. ENG-01: version constants and their check, together with the next planned re-bake. Then ENG-16 for the store.
7. ENG-12: the parity check in node, including the cavity core.
8. ENG-07: `three_adapter.js` with its startup report. Do this before any upgrade of three.js.
9. ENG-06: `partlayout.js` with its check.
10. ENG-14 and ENG-22: shared uniforms and layers out of `grass.js` and `composite.js`.
11. ENG-10: remove the dynamic usage, one file at a time.
12. ENG-13: the shader check. The user chooses the validator.
13. ENG-05: split `shell.js` in the order given there, first with identical shader text.
14. ENG-08, then ENG-04 step 2, then ENG-09: explicit sync, extra buckets, cached chain records.
15. ENG-11 and ENG-18: poses and plants, each behind a golden test.
16. ENG-15, ENG-17 and ENG-20 fit in between; ENG-17 needs ENG-01 first.
