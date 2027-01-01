# Review 1: the game shell

Area: `code/html/` (above all `index.html`) and `code/js/{play,people,items,viewer,sound,base,pregen}`.
Read on 2026-12-31. The project was being edited during the reading, so every finding names the function as well as the line.
`index.html` line numbers refer to the 8,785-line version.

How to read the evidence marks:

- **COUNTED**: from grep, `wc`, or a scope analysis of the parsed source (Node's internal acorn).
- **MEASURED**: timed in node on this machine. Nothing was run in a browser.
- **ESTIMATED**: reasoned from the code.

## 1. Map

**The shell.** `code/html/index.html` is one `<script type="module">` (lines 115 to 8783). It does two different jobs. It wires about 175 imported modules together, and it still contains a large part of the game itself. Its module scope holds 1,397 bindings (COUNTED): 407 imported names, 657 `const`, 200 `let`, 133 functions and classes.

**Imports from index.html, by directory (COUNTED):**

| Directory | Imports | Directory | Imports | Directory | Imports |
|---|---|---|---|---|---|
| town | 23 | country | 13 | sound | 6 |
| engine | 19 | arch | 12 | base | 5 |
| play | 19 | sky | 12 | items | 5 |
| wildlife | 17 | plants | 11 | pregen | 2 |
| land | 15 | creatures | 7 | patterns | 1 |
| | | people | 6 | | |

**Boot sequence.** It is one long module run with top-level `await`:

1. Start screen (`askWorld`), configuration and period, wasm core and pregen.
2. GPU device, land map, `GROUND`, town plan.
3. Terrain worker and roads, buildings, plants (`buildFlora`), people, water, country.
4. Villagers, riders, carts, cars, freight, boat.
5. Interaction, multiplayer, sound, interface, input.
6. Mesh merging, then `tick()`, shader sweeps, `loading.leave`, `window.__ready`.

**Frame.** `tick` (7940) calls `frameBody` (8170). Its order is:

1. The 20 Hz simulation (`simTo`, 2544, then `wanderStep`, 2568), drawn between ticks by `tracksDraw`.
2. Moving vehicles, lifts, then the player or the tour, then road traffic.
3. The camera seat, your own body, `poseAll` (7878), doors.
4. Sound, water, `skyAndWeather` (7951), `worldLife` (7992), the country.
5. Mirrors, matrices, culling, the render passes, statistics.

**Layers below the shell.** They are mostly sound:

- `base` is used everywhere: `rng.js` has 58 importers and `num.js` has 40.
- `sound` depends only on `base` (3 edges).
- `play` modules are factories, each imported by `index.html` alone.
- `people` leans on `engine` (19 edges) and `base` (14).
- Two edges go the wrong way: `base/catalogue.js` imports from `creatures`, and `items` and `people` import each other.

## 2. What works well (keep)

- **The `play/` factories.** `createCombat`, `createGuests`, `createCompanion` and others take their dependencies as named arguments and state the contract in a header (`combat.js` above line 41 is a good example). This is the pattern the rest of the shell should follow.
- **The fixed-step simulation with interpolated drawing** (`simTicks`, `tracksSnap`, `tracksDraw`). It gives determinism for lockstep multiplayer and smooth motion at any frame rate.
- **The sound layer.** It has no upward dependencies. Sentences, calls and notes are rendered in a worker (`studio.js`, 20 lines), and ambient beds are rendered within a 3 ms frame budget (`environment.js` `update`).
- **`ground.js` as one definition of the land** for the main thread and the terrain worker, passed as data.
- **Resource care in `heads.js`:** worker with main-thread fallback, idle close, near and far shapes, "nobody without a head".
- **The node checks** (`test/nodeenv.mjs`, `linkcheck.mjs`, `checks.mjs`). They load real modules without a browser and are the safety net for every step proposed here.
- **PROF marks, crash report, `loading.step`.** Small, useful instruments with clear interfaces.
- **The frame-order comment in `frameBody`** ("ONE FRAME OF REFERENCE"). It explains a constraint that the code cannot show.

## 3. Findings, ordered by payoff

### SHELL-01 `?probe` throws before the page is ready, so `worldlint.py` cannot pass
Severity **high**, kind correctness, effort S, risk very low.

- **Evidence.** `index.html:8445`, inside `if (HEADLESS)`, builds `window.__dbg = { …, initAudio, … }`. `initAudio` is not defined or imported anywhere in the file; the function is now `openAudio` (6908). The scope analysis finds it as the only undefined name in `index.html` (COUNTED).
- **Consequence.** With `?probe` the module throws a ReferenceError at that line. The probe, the main debug object (8695), `openAudio()` and `window.__ready = true` (8782) are never reached. `test/worldlint.py:38-39` opens `index.html?probe=px…` and waits up to 900 s for `__ready`, so it times out. Certainty is high from reading; it was not run.
- **Why nothing caught it.** `linkcheck` checks imports, and `node --check` checks syntax. Neither sees an undeclared identifier.
- **INSTRUCTION.**
  1. Replace `initAudio` by `openAudio`, or drop it if no tool under `code/tools/` calls it.
  2. Add `test/namecheck.mjs`: parse every module and inline script, resolve scopes, and fail on any free identifier that is not a known browser or node global. Use a vendored parser; the prototype for this review relied on `--expose-internals`, which is not a stable interface.
  3. Register it first in `test/checks.mjs`.
  4. Proof: `python3 test/worldlint.py` for one seed finishes.

### SHELL-02 `index.html` is the game: 1,397 names in one scope, 200 of them mutable
Severity **high**, kind architecture, effort L, risk medium (low per step if done in the order of section 5).

- **Evidence (COUNTED).** The most shared mutable variables:

| Variable | Reads | Reading functions | Written in |
|---|---|---|---|
| `mounted` | 100 | 22 | `getOn`, `getOff` |
| `weather` | 69 | 36 | `applyNetOp`, the main `keydown`, the headless hook |
| `standY` | 67 | 18 | 11 functions (22 writes) |
| `dark` | 60 | 23 | 5 places |
| `yaw` | 58 | 25 | 12 functions (17 writes) |
| `AC` | 58 | 24 | the audio start |
| `traffic` | 46 | 17 | the cars section |
| `night` | 38 | 30 | the hour |

- **Load order is an invisible dependency.** `supportAt` (854) calls `cartFloorsAt` and `iceFirm`, which are placeholders (`let cartFloorsAt = () => []`) that sections thousands of lines later replace. `elevators`, `traffic`, `atlas`, `TRAINS`, `RAILWAY` and `HARBOUR_LIFE` start as `null` in the same way.
- **Consequence.** No part can be read, tested or loaded alone. Moving a block can create a use-before-initialisation error that appears only at run time. Every change to the player, for example, needs a search through 25 functions.
- **INSTRUCTION.** Do not cut by line count. First turn shared variables into a few owned state objects, then move code. The target:

```
code/js/game/
  boot.js         the order of the steps, and nothing else
  config.js       every URL switch read once -> a frozen object
  world/          period, map, town, walk (floors + collision), ground, buildings, flora, water, country, traffic
  sim/            clock (ticks), tracks, wander, one file per village activity
  player/         state, walker, mount, look, interaction, selfbody
  input/keys.js   one table of bindings
  hud/            toast, hint, stats, help, crash, geomview
  env/            state (weather, night, dark, season), hour, weather, sky
  net/session.js  audio/ambience.js
  frame/          systems (ordered list), pose, render
  debug/          api, probe
```

  State objects, each with one owner:
  - `player { yaw, pitch, standY, vy, airborne, eyeH, mounted, resting, carrying }`
  - `env { weather, wxInt, night, dark, darkTo, autumn }`
  - `sim { tick, clockOff, frozen }`
  - `walk { supportAt, supportNear, collides, hitsBuildings, addFloor(fn), addSolid(rec) }`. `addFloor` replaces the reassigned `cartFloorsAt` and `iceFirm` placeholders by registration.

- **The seams.** "In" is how many outer bindings a block reads, "writes" is how many outer variables it assigns (both COUNTED). A low number means an easy cut.

| Seam (lines) | In | Writes / main outputs | Goes to | Difficulty |
|---|---|---|---|---|
| Geometry view 7105–7163 | 3 (`scene`, `camera`, `bootMark`) | none | `hud/geomview.js` | easy |
| Frame budget, PROF, crash 7788–7864 | 4 (`qp`, `renderer`, `tick`, `HEADLESS`) | out: `schedule`, `mark`, `reportCrash` | `frame/budget.js`, `hud/crash.js` | easy |
| Config, period 293–424 | 0 | out: `qp`, `townSeed`, `PERIOD` | `config.js`, `world/period.js` | easy |
| Render device 440–560 | 8 | out: `renderer`, `CAST`, `FAUNA`, `stir` | `engine/device.js` | easy |
| Map 561–625 | 12 | out: `groundR`, `siteZ`, `MAP` | `world/map.js` | easy |
| Stats and help 7031–7104 | 12 | none | `hud/` | easy |
| Chat 6682–6744 | 13 | none | `hud/chat.js` | easy |
| Tour 6216–6254 | 14 | out: `startTour`, `tourTick`, `endTour` | `player/tour.js` | easy |
| Town plan 626–763 | 15 | out: `GROUND`, `groundH`, `TOWN`, `sites` | `world/town.js` | medium |
| Weather, sky setup 7164–7346 | 17 | none | `env/` | easy |
| Water 5037–5367 | 17 | `iceFirm` | `world/water.js` | medium |
| Walk floors, collision 827–1055 | 18 | out: `supportAt`, `collides`, `hitsBuildings`, `doors`, `treeCols` | `world/walk.js` | medium |
| Audio 6894–7030 | 27 | none | `audio/ambience.js` | easy |
| Multiplayer 6541–6681 | 27 | `weather`, `wxInt`, `darkTo` | `net/session.js` | medium, after `env` |
| Ground, roads 1145–1521 | 32 | out: `ROADPLAN`, `glowWins`, `chimneyTops` | `world/ground.js` | medium |
| Interaction 6326–6478 | 53 | 11, mostly player | `player/interaction.js` | after `player` |
| Walker 7422–7702 | 53 | 15 | `player/walker.js` | after `player`, `walk` |
| Flora 3056–3426 | 55 | out: `buildFlora` results | `world/flora.js` | medium |
| Keys 7347–7421 | 57 | 8 | `input/keys.js` | after `player`, `env` |
| Tracks, sim, wander 2472–3055 | 61 | tick state | `sim/` | hard |
| Riders, carts, cars, boat 5559–6160 | 66 | `TRAINS`, `HARBOUR_LIFE`, `cartFloorsAt`, `traffic` | `world/traffic.js` | hard |
| Village play 3689–4965 | 68 | about 65 out | one file per activity | hard, but divisible |
| Buildings, props 1522–2470 | 93 | many record lists | `world/buildings.js` | hard |
| Debug API and probe 8442–8736 | 113 to 196 | `window.__dbg` | `debug/` | easy by registration (SHELL-09) |
| `worldLife`, `frameBody` 7990–8373 | 129 and 144 | 12 and 17 | `frame/` | last |

- **Rule for each cut.** The new module exports `createX({ … })`; `index.html` destructures the result under the *old* names, so no caller changes in the same step.
- **Proof per step.** The node checks, SHELL-01's name check, and one `worldlint` seed compared with the output before the cut.

### SHELL-03 After a hidden tab, all missed simulation runs in one frame
Severity **high**, kind correctness and performance, effort S, risk low.

- **Evidence.** `simTicks` (2545) runs `while (simTick < target)` without a limit, and `frameBody` calls `simTo(t + clockOff)` with wall-clock time (8199). The browser stops animation frames in a hidden tab, but the clock goes on. The file has no `visibilitychange`, `blur` or `pagehide` listener (COUNTED: 0).
- **Consequence.** One hour away means 72,000 ticks in the first frame back (COUNTED). At even 0.5 ms a tick that is about 36 s of frozen page (ESTIMATED). A guest joining an old session pays the same price through `clockOff` (6640).
- **INSTRUCTION.**
  1. Playing alone: on return, reduce `clockOff` by the hidden time, so the world simply paused. Check first which effects use `t` without `clockOff`.
  2. In a session: catch up in slices of about 8 ms a frame, with a "catching up" notice. Keep the tick order unchanged so lockstep holds.
  3. Proof: a node test of `sim/clock.js` with a fake clock that jumps one hour.

### SHELL-04 Floor queries visit every building, several times per step
Severity **high**, kind performance, effort S to M, risk low.

- **Evidence.** `floorsAt` (839) loops over all `heightFields` and allocates an array on every call. MEASURED in node, town seed 7:

| Town | Sites | One `floorsAt` call |
|---|---|---|
| medieval | 108 | 10.95 µs |
| modern | 63 | 5.66 µs |

- **How it multiplies.** `supportNear` (867) makes 5 `supportAt` calls, so about 55 µs in the medieval town (ESTIMATED). `fpsStep` (7483) calls it several times per substep of at most 20 ms. `hitsBuildings` (1028) calls it again for samples that meet stone. `roofedAt` (7177) is used by weather, footprints and sound. `collides` (982) scans all doors, trees, props, solids and movers linearly.
- **Consequence.** Walking costs a noticeable part of a millisecond per frame, more on low frame rates, and creates garbage. The total in the running game was not measured.
- **INSTRUCTION.**
  1. In `world/walk.js`, build a uniform grid (8 m cells) from site extents to height fields. Query only the cell's list.
  2. Replace the returned array by a visitor or a `highestFloor(x, z, maxY)` that keeps one number. `supportAt` needs nothing else.
  3. Put `treeCols` and `propCols` into the same grid. They grow and shrink with the country, so the grid needs `add` and `remove`.
  4. Proof: a node test comparing old and new `supportAt` on 100,000 random points in three towns, bit for bit; then `doorwalk` and `towncheck`.

### SHELL-05 The frame is a 204-line function, and one exception stops all drawing
Severity **high**, kind architecture, effort M, risk medium.

- **Evidence.** `frameBody` (8170) reads 144 outer names. `tick` (7940) has a single `try` around it. An exception in, for example, `worldLife` repeats every frame, and everything after it, including rendering, is skipped. `renderer.autoClear = false` (8325) and `scene.matrixWorldAutoUpdate = false` (8312) are reset at 8333 and 8334, outside any `finally`.
- **Consequence.** A fault in one bee stops the picture. The order of the work, which matters, can only be learned by reading the whole function.
- **INSTRUCTION.** Introduce `frame/systems.js`: an ordered array of `{ name, when, update(ctx) }`. `when` holds the repeated conditions (`freeze === null`, `camMode === "fps"`). The runner does three things for every system: call it, set the PROF mark from `name`, and catch. A system that throws three frames running is switched off and reported once. Rendering is its own step and always runs, with its renderer flags restored in `finally`. Keep the present order literally, and put the "one frame of reference" comment above the list. Proof: a debug switch that throws in one system; the picture must continue.

### SHELL-06 Pregenerated assets are keyed by raw source text, which blocks refactoring
Severity **high**, kind architecture, effort S to M, risk low.

- **Evidence.** `pregen/pregen.js:22` (`SECTIONS`) lists source files whose raw text, comments included, is hashed. Editing a comment in `architecture.js`, `face.js`, `heads.js` or `items.js` discards the cache. `docs/architecture.md` repeatedly declines a clean-up for this reason ("hashed into pregen: not touched here"). The vector helpers copied into `items.js:294-296` although `geom.js` has them are one result.
- **Consequence.** The cache decides what may be cleaned. During this review the node checks printed that the buildings section was "made by other code", so it is stale at the moment.
- **INSTRUCTION.**
  1. Hash the source with comments and whitespace removed, in the page and in `code/build/pregen.py` alike.
  2. Better, as a second step: give each section an explicit version number, raised by hand, plus a node check that rebuilds a few golden items and compares hashes. It then fails when the output changed and the version did not.
  3. Proof: change a comment, and the cache stays valid; change a number, and the check fails.

### SHELL-07 Keyboard: one double binding, one documented key that does nothing, keys that stick
Severity **medium**, kind correctness, effort S for the bugs and M for the table, risk low.

- **Evidence.**
  - **L does two things.** The listener at 7034 toggles pointer lock, and the main one at 7407 cycles the speech language. Both run on one press.
  - **shift+M does not exist.** The help text (7077, 7098) promises "half resolution", but `KeyM` (7405) ignores shift and opens the network panel. No other code handles it.
  - **Keys stick.** `keys` is emptied by `keyup` and when the atlas or the bestiary opens (6529, 7770). Alt-tabbing while walking can leave a key pressed, because nothing listens for `blur`.
  - There are four separate `keydown` listeners (6703, 7032, 7034, 7369).
- **INSTRUCTION.** Fix the three bugs first: choose another key for one of the L actions, delete the two help lines, clear `keys` on `blur`. Then create `input/keys.js` with a table `{ code, shift, when, label, run }`. The one listener and the help text are both generated from it, and a node check fails on two rows with the same `code`, `shift` and `when`.

### SHELL-08 The tick is called deterministic but reads local state
Severity **medium**, kind correctness, effort M, risk medium.

- **Evidence.** The comment above `TICK` (about 2536) promises "byte-identical herds with zero network traffic". Inside the tick:
  - `shyStep` (2678) and `begStep` (2655) read the local camera and move the animal's *simulated* position. A comment there says this is intended ("a guest's animals run from the guest").
  - `wanderStep` speeds walkers up by `RAIN_HURRY` (2612, 2618) from the current `weather`, and owls, bats and perching birds follow the current `night`.
  - `huntTick`, which runs outside the tick, picks its times with `Math.random`, freezes the eagle's wanderer, and the eagle then counts as a threat in `shyStep`.
- **Consequence.** The local reaction is a deliberate choice, but its effect is not temporary: once an animal has fled in one player's world, its position differs from then on. A guest who joins late also replays past ticks with the present weather. How visible this is was not observed.
- **INSTRUCTION.** Decide first which promise holds. If lockstep: give the tick one explicit input object, `{ tick, players, weather, night }`, filled from network operations stamped with a tick, and give the hunt a seeded stream. If local reactions should stay local: apply the flight as an offset on top of the simulated position that eases back to zero. In both cases correct the comment. Proof: a node test that runs two worlds for 10,000 ticks with different cameras and compares a hash of the simulated positions.

### SHELL-09 The debug interface is written by hand, twice, across the whole scope
Severity **medium**, kind architecture, effort M, risk low.

- **Evidence.** `window.__dbg` is built at 8445 (one line of 3,388 characters, the longest in the file) and again at 8695, then merged through property descriptors. Together they expose about 100 names. `worldlint.py`, the creature tools under `code/tools/creaturegen/` and several docs depend on it.
- **Consequence.** The interface reads 113 to 196 outer names, so it ties every variable to the module scope and is the main obstacle to moving code. SHELL-01 is a direct result.
- **INSTRUCTION.** Create `debug/api.js` with `expose(name, getters)`. Each module registers its own entries when it is created. Keep the flat names as aliases until the Python tools have moved. Move the 244-line probe (8442–8685) to `debug/probe.js` and import it only when `?probe` is present, so normal players do not load it.

### SHELL-10 The other pages repeat the same start-up code
Severity **medium**, kind architecture, effort M, risk low.

- **Evidence (COUNTED).** The import map with the three.js version stands in 13 pages. Eleven pages build renderer, scene, camera, resize and loop by hand. `menagerie`, `wardrobe` and `statuary` share about 12 identical lines (from 46, 55 and 43). The GPU-limit block of `index.html` (about 497) is copied in `assets.html` (about 266). The `/log` reporting is repeated in `arch_lab:186`, `perf_lab:974` and `index.html:485`.
- **Also.** `assets.html` `build()` (688–1006) is a 318-line `if` chain over asset kinds.
- **INSTRUCTION.**
  1. `engine/device.js`: `createDevice({ canvas, pixelRatio })`, containing adapter limits, depth setting, tile layers and tile baking. `index.html` and `assets.html` use it first.
  2. `viewer/stage.js`: `createStage({ camera, ground, sky, onFrame })` returning scene, camera, controls and the loop, and setting `__ready` and `__dbg`. Move the three near-identical pages first, then `grove` and `clouds`.
  3. `viewer/kinds/<kind>.js`, each exporting `{ match, build, update }`, replaces the chain in `assets.html`.
  4. `code/vendor/` already holds three.js for the build and the checks, so the pages can point their import maps there. Only two addons are vendored (OrbitControls, BufferGeometryUtils), and `fflate` also comes from unpkg, so check what each page uses first. The version still stands in 13 files, so add a check that all import maps are equal.
  5. Proof: `test/pagecheck.py`.

### SHELL-11 Comments are a third of the file and hide the ones that matter
Severity **medium**, kind readability, effort M (alongside the cuts), risk low once SHELL-06 is done.

- **Evidence (COUNTED).** 1,398 lines are only comment, about 142 KB, and trailing comments add about 70 KB. That is about 31% of the 696 KB. There are 78 dated notes, and 238 lines are longer than 200 characters.
- **Judgement.** The comments that state a constraint help a lot, for example the frame order in `frameBody`, or why `terrainReady` delays the paintings. The history ("before, near and far each took the n-th…", "since 2026-11-25") hurts: it describes code that no longer exists, and it pushes statements off the screen.
- **A visible symptom.** `bootMark` names are comment sentences cut at a fixed length, such as `bootMark("T: THE GEOMETRY VIEW")` and `bootMark("THE FLOWERS (2026-10-06): polygon plants o")`.
- **INSTRUCTION.** Rule for code that moves: the contract goes in the module header, constraints stay beside the line, history goes to the commit message. Maximum 140 characters a line. Give `bootMark` short fixed names.

### SHELL-12 URL switches are read everywhere, some in every frame
Severity **medium**, kind practice, effort S, risk low.

- **Evidence (COUNTED).** 145 different URL parameters in 254 `qp` or `num` calls. `farhide` (8300) and `ice` (7979) are looked up in every frame, and `roomwarm` (7962) in every frame after dark.
- **Consequence.** There is no list of the switches, and a misspelt one is silently ignored. The per-frame cost itself is small (ESTIMATED).
- **INSTRUCTION.** `game/config.js` declares each switch once with type, default and one line of description, reads the URL once, and exports a frozen object. Unknown parameters give a console warning. The table replaces the hand-kept list in the docs.

### SHELL-13 Small helpers are written out again and again
Severity **low**, kind readability, effort S, risk low.

- **Evidence (COUNTED), in `index.html`.** `(TOWN?.sites ?? [])` 28 times, `.find((s) => s.key …)` or `s.role` 18 times, the 0-to-1 clamp 22 times although `base/num.js` has `clamp`, `fetch("/log")` 19 times. `townRng` (354) is a copy of `base/rng.js`, as is `vrng` in `people/heads.js:281`.
- **Elsewhere.** `sub`, `cross` and `norm` for 3-vectors are defined locally in more than a dozen modules, among them `hair.js`, `jewelry.js`, `face.js`, `items.js`, `petals.js`, `sphereshell.js`, `thorns.js` and `terrain_lab.js`.
- **INSTRUCTION.** Add `town.siteBy({ key, role })` and `town.sitesOf(role)`, `clamp01` in `num.js`, `post()` in `base/log.js`, and use the vector helpers of `geom.js`. The copies are not all identical: some normalise with `|| 1`, some with `map`. For hashed files wait for SHELL-06, and compare output before and after.

### SHELL-14 Large functions and wrong-way dependencies in the libraries
Severity **low**, kind architecture, effort M, risk medium (generated shapes must not change).

- **Evidence (COUNTED).** `makePerson` (`people.js:295`) has 468 lines and about 22 parameters. `createArchView` has 409 lines, `plan` in `planner.js` 402, `hairGeometry` 375, `faceGeometry` 271, `createArchery` 256 and `createHeads` 214. `speech.js` (1,423 lines) mixes tables, tokeniser, synthesis and configuration.
- **Dependencies.** `base/catalogue.js` imports `loadCatalogue` from `creatures/creatures.js`, so the lowest layer needs a high one. `items` and `people` import each other.
- **INSTRUCTION.**
  1. Move `loadCatalogue` into `base/`, and let `creatures.js` import it from there.
  2. Split `makePerson` into its stages (proportions, body parts, clothing, face, carried things), each taking and returning one `person` record.
  3. Split `speech.js` into `speech/{tables,text,synth,config}.js`, with `speech.js` re-exporting.
  4. In `heads.js`, move the worker queue and its fallback out as `people/faceshapes.js`; `createHeads` then only places heads.

### SHELL-15 Small per-frame garbage and dead code
Severity **low**, kind performance and practice, effort S, risk low.

- **Garbage (by reading).** `poseAll` rebuilds nested arrays each frame through `combatNames()`, `shadowHerds()`, the tools list and the lamp list. `tracksSnap` allocates an array per track and tick. Build the lists once and update them when a herd is added.
- **Dead code (COUNTED).** Unused in `index.html`: `SHELL` (import, line 139), `windowFrames`, `ridgeCaps`, `placeX`, `placeZ`, `placeItemM`, `audioT0`, `daySky`, `nightSky`. Exports with no use at all: `geom.aimRot`, `tools.paintedInstanced`, `environment.renderScene`, `g2p_rules.runTest`, and in `instruments.js` `INSTRUMENT_NAMES` and `SONG_TITLES`. Check that no doc or manual tool uses an export before deleting it.
- **Switched off.** The render-bundle code (about 40 lines, 8397–8440) is off by default because it was measured as not paying. Delete it and keep one sentence in the docs.

### SHELL-16 The restructured tree has no baseline in version control
Severity **medium**, kind practice, effort S, risk none.

- **Evidence.** The repository shows 3,485 uncommitted changes; the last commit is 992e104 (COUNTED).
- **Consequence.** None of the steps below can be compared or undone safely.
- **INSTRUCTION.** Commit the present state before the first refactoring step, then one commit per step.

## 4. Numbers

**How counted:** scope and size figures come from parsing with Node's internal acorn; the rest from `wc` and `grep`. Function sizes are in lines, and nested functions also count towards the one that contains them.

| `index.html` | |
|---|---|
| Lines, size | 8,785, 696 KB |
| Import statements | 175 |
| Module-scope bindings | 1,397 (200 `let`) |
| Lines over 200 / over 400 characters | 238 / 18 |
| Longest line | 3,388 characters (8445) |
| Functions named `*Tick` | 37 |
| `addEventListener` / of these `keydown` | 24 / 4 |
| `Math.random` | 94 |

| Largest functions in `index.html` | Lines |
|---|---|
| `buildFlora` (3168) | 245 |
| Probe block (8442) | 244 |
| `frameBody` (8170) | 204 |
| `fpsStep` (7483) | 199 |
| `worldLife` (7992) | 148 |
| `findInteraction` (6329) | 119 |
| `mapWater` (5044) | 94 |

| Other large files | Lines |
|---|---|
| `assets.html` | 1,525 |
| `sound/speech.js` | 1,423 |
| `perf_lab.html` | 1,355 |
| `people/people.js` | 1,000 |
| `items/items.js` | 996 |

Across the area there are 5,736 functions; 66 are longer than 50 lines and 31 longer than 100.

**Undefined names.** The scan over all of `code/js` and `code/html` found one real error (SHELL-01). It also flagged `creatures/{humpback,orca,plesio}_wgsl.js`, which use `wgslFn` and `vn3` without importing them. The only references to them found are in the generators under `code/tools/creaturegen/`. They look like generated fragments, not loadable modules, and would be clearer outside `code/js`.

**Unused imports in pages.** `arch_lab` (5 names from the TSL import, line 42), `assets` (`SKIES`), `greek_lab` (`TECHNIQUES`), `menagerie` (`PIPE`, `setPipe`), `terrain_lab` (`DEFAULTS`), `wardrobe` (`HAIRS`), `webgpu_lab` (`vec4`); in modules `pregen.js` (`sizeOf`) and `tract/measure.js` (`Tube`).

## 5. Next steps

Each step can be shipped alone. After each one, run `node test/checks.mjs` and one `worldlint` seed.

1. Commit the present state (SHELL-16).
2. Fix `initAudio`, add the name check, and confirm that `worldlint` finishes (SHELL-01).
3. Fix the three keyboard bugs (SHELL-07) and the hidden-tab catch-up (SHELL-03).
4. Make the pregen key ignore comments (SHELL-06). This frees all later clean-up.
5. Delete the dead code (SHELL-15) and add the small helpers (SHELL-13).
6. Introduce `config.js` (SHELL-12).
7. Cut the easy leaves, one commit each: geometry view, frame budget and crash report, stats and help, chat, tour, audio.
8. Introduce `debug/api.js`, and move the probe out (SHELL-09).
9. Introduce the `env` state object, then move weather, sky and multiplayer.
10. Create `world/walk.js` with `addFloor`, moving the code unchanged. Add the grid in a second commit (SHELL-04).
11. Introduce the `player` state object, then move mount, look, interaction, walker and the key table.
12. Extract `device.js` and `stage.js`, and move the viewer pages (SHELL-10).
13. Split village play into one module per activity, then flora, water and traffic.
14. Turn `frameBody` into the system list (SHELL-05), and give the tick its explicit input (SHELL-08).
15. Move the world build last (map, town, ground, buildings). What remains in `index.html` is the markup and one import of `game/boot.js`.

## Not covered

- Nothing was run in a browser: no frame times, no confirmation of SHELL-01, 03, 05 and 07 in the running game.
- The only project check run for this review was `towncheck medieval`, which passed.
- Read only in outline: the bodies of the village-play activities and most of `buildFlora`, the shape code in `face.js`, `hair.js` and `clothes.js`, the synthesis in `speech.js` and `sound/tract/`, the call tables in `calls.js`, and the smaller lab pages.
