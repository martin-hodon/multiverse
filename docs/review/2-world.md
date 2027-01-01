# Review 2: the world logic (arch, land, country, town, wildlife)

Reviewed on 2026-12-31, read-only. Paths are relative to `code/js/` unless they start with another top folder. Line
numbers are those of that day; the function name is given as well because lines move.

**How numbers are marked.** COUNTED: from a script that parses every file with acorn, or from a word search over code,
tests and pages (without `temp/`, `local/` and `assets/`). MEASURED: timed in node on a shared machine, first run, so
read them as orders of magnitude. ESTIMATED: reasoned, not run. No project test, browser or server was started.

**How closely files were read.** All 156 files were parsed and seen in outline (size, exports, imports, function
sizes). Read closely, or in their main parts: `arch/assemble.js`, `architecture.js`, `finish.js`, `check.js` (`floating`),
`finishpool.js`, `room.js`, `near.js`, `land/harbour.js`, `land/mapgen.js`, `land/landscape.js`, `country/land.js`,
`country/places.js`, `town/village-life.js`, `town/driving.js`, `town/town.js` (`planTown`), `town/sports.js`,
`town/economy.js`, `wildlife/haulout.js`, `wildlife/nature.js`. Read in parts: `town/freight.js`, `land/sea.js`,
`land/paths.js`, `landscape/dress.js`, `wildlife/sealife.js`. Only in outline: `arch/gothic.js`, `archmat.js`, `mine.js`,
`castle.js`, `tiered.js`, most of `build.js`, `land/port.js`, `terrain_data.js`, the shader source
`terrain_lab_wgsl.js`, the other landscape stages, `town/trains.js` and the small ambient and wildlife files.

---

## 1. Map

| folder | files | lines | bytes | of which comments | lines over 160 characters |
|---|---|---|---|---|---|
| arch | 53 | 16,040 | 1,191 kB | 34% | 546 |
| land (with `landscape/`, 16 files) | 36 | 8,641 | 639 kB | 24% | 450 |
| town | 26 | 4,782 | 356 kB | 29% | 207 |
| wildlife | 20 | 3,823 | 265 kB | 29% | 117 |
| country | 21 | 1,658 | 130 kB | 21% | 171 |

All COUNTED. Together: 156 files, about 35,000 lines, 5,464 functions, 54 of them longer than 100 lines.

**The layers in arch.** They exist, and data flows through them in one direction:

1. *Definition*: JSON in `assets/architecture`, with parameters, expressions, patterns and `use`.
2. *Geometry*: `build.js`, `profiles.js`, `solid.js`, `tracery.js`, `wimperg.js` and others, which turn numbers into closed meshes.
3. *Assembly*: `assemble.js`, which reads the definition, places parts and writes the part records. Style generators
   (`gothic`, `castle`, `range`, `tiered`, `mine`) write definitions or meshes for it.
4. *Finish*: `finish.js`, which matches rules to surfaces and maps the texture coordinates. It imports only `base/expr.js`.
5. *Runtime*: `architecture.js` and `archmat.js`, which make three.js meshes, materials, doors and markers.

The first four hold well. The fifth does not: `architecture.js` is runtime, catalogue, analysis and walk check in one
file (WORLD-03). What crosses between layers 3, 4 and 5 is the *part record*, which is not described anywhere (WORLD-02).

**The other folders.** `land` makes the town's ground (map growth, small landscapes, sea, paths, port, harbour).
`country` makes everything beyond it, as a pure function of place and seed. `town` plans the village and runs its life.
`wildlife` runs the animals.

**Dependencies** (COUNTED import edges). Inside: arch 76, land 45, country 16, wildlife 5, town 2. There are no import
cycles in this area. Edges that run against the layering, all few:

- `engine` -> `arch` 3 (`instanced.js` -> textures, `shadows`/`shell` -> sunshadow).
- `items` -> `arch` 3, while `arch/assemble.js` -> `items`; `sky` -> `arch` 3, while `arch` -> `sky` 2.
- `patterns/glass/forms.js` -> `arch/tracery.js`; `land/mapgen.js` -> `town/village.js` (only for `MAX_PIER_DEPTH`).

`town` and `wildlife` modules hardly import each other because `code/html/index.html` (8,785 lines) wires them by hand.
That is good for coupling between modules, but it hides the real interfaces in the page (WORLD-08).

---

## 2. What works well and should be kept

- **`town/economy.js`** (98 lines) is the model to copy: pure, its data in `assets/world/economy.json`, its interface
  described at the top, its own check (`test/economycheck.mjs`).
- **`finish.js` is pure.** It depends on `base/expr.js` alone, so it runs unchanged on the page, in `finish_worker.js`
  and in the checks. `finishpool.js` spreads it over workers and falls back to the page with the same result.
- **`PART_TYPES`** (`assemble.js:2715`) is a table, not a chain of `if`. The same shape is recommended below for markers and games.
- **`land/landscape.js`**: 59 named stages in one `STAGES` list, each a function of the scene so far, no three.js, no DOM.
- **`country/land.js`** computes the outer land purely from place and seed, and **`country/places.js`** builds it in
  slices of 5 ms, nearest first.
- **Determinism is designed in**: a 50 ms fixed tick, one seeded stream per villager, and in `wildlife/sealife.js` and
  `haulout.js` a pose that is a pure function of the shared clock (`plan(s, T)`), so every player sees the same without messages.
- **`town/freight.js` `GOODS`**: one table says what each state of a piece means, and `goodsTo()` is the only way to change it.
- **Content-hashed assemblies** (`asmHash`): the pregenerated geometry is retired by what was built, not by which assembler file was edited.
- **`test/keycheck.mjs`** finds definition keys nobody reads. Few engines of this kind have that.
- **File headers that state a contract** (`landscape.js`, `sealife.js`, `nature.js`, `freight.js`) really help a new reader.

---

## 3. Findings, ordered by payoff

### WORLD-01 Editing the erosion shader leaves old lands in the cache
**High. Correctness. Effort S, risk low. Certain, by reading.**

*Evidence.* The grown lands are kept under a key that includes a hash of the code that made them. Both places that build
it name one file only: `pregen/pregen.js:27` (`SECTIONS.maps`) and `land/mapgen.js:96` (`shelfKey`) list
`land/terrain_lab.js`. The simulation itself, that is all compute shaders and the material and parameter tables, is in
`land/terrain_lab_wgsl.js`, which `terrain_lab.js:3` imports.

*Consequence.* After a change to the erosion shader, `local/pregen/` and the browser's own store still deliver lands grown by the
old one. The person tuning the shader sees no change, or sees it for new seeds only. Two players with different stores
can stand on different ground with the same seed.

*Instruction.*
1. Export one constant, `MAP_SOURCES`, from `pregen/pregen.js`, holding `terrain_lab.js` and `terrain_lab_wgsl.js`. Use it in
   `SECTIONS.maps` and in `shelfKey`. This retires every stored land once, which is right. Regenerate `local/pregen/`.
2. Add a check, `test/pregencheck.mjs`: for each section, follow the imports of its files and report every project module
   reached that is not listed. Modules left out on purpose (for instance `assemble.js`, which is covered by the content
   hash) go in an explicit list with the reason. The other hand-kept lists have the same weakness.
3. Proof: the check fails before step 1 and passes after it.

### WORLD-02 The part record is the central contract of arch, and it is written down nowhere
**High. Architecture. Effort M, risk low.**

*Evidence.* `buildPart` (`assemble.js`, about :1054-1111) and the 55 `part_*` functions attach fields as they need them:
`name, geometry, instances, kind, role, data, path, edges, soffit, approach, walked, flatRoof, side, light, beam, perch,
railing, cantilever, radial, shell, item, top, stairPart`. `finish.js`, `check.js`, `room.js`, `architecture.js` and
`mine.js` read them. What a *kind* means is repeated as sets in each reader, and the copies already disagree:

| set | place | contents |
|---|---|---|
| `FLOORLESS` | `architecture.js:721` | roof, dome, vault, ribs, pendentives, **glass** |
| `FLOORLESS` | `finish.js:48` | roof, dome, vault, **groin**, ribs, pendentives |
| `KINDLESS` | `assemble.js:1053` | box, prism, wall, column |
| `UNWEIGHED` | `check.js:381` | 12 kinds |
| `ROOFY`, `TRIM`, `STAIRS` | `finish.js:49-54` | three more |

The top of a groin vault is therefore "not a floor" for the finish and "a floor" for `archMesh` (:708) and `archAccess`
(:1041). About 100 lines in the area compare `.kind` directly (COUNTED). A further silent rule: `seat` is honoured only for `type: "dome"`.

*Consequence.* Whoever adds a kind has to find every set by search. A forgotten one raises no error; it gives a wrong
finish, a wrong walkable surface or a wrong check.

*Instruction.*
1. Write `arch/kinds.js`: one frozen table, kind -> traits (`{ floor, roof, trim, stair, weighed, shapeOnly }`), and
   `trait(kind, name)`, which throws on an unknown kind when run by the checks.
2. Replace the sets one file at a time, first with exactly today's contents. Keep the groin and glass differences as two explicit
   traits so that nothing changes yet.
3. Then decide the groin case on its own, and compare `asmcheck`, `finishcheck` and `accesscheck` before and after.
4. Write `arch/part.js` with a JSDoc `@typedef Part` that lists each field, who sets it and who reads it, and a
   `makePart()` through which every `part_*` returns. In the checks it rejects unknown fields.
5. Report `seat` on any other type as an error, as `keycheck` does for unread keys.

*Proof.* `asmHash` of every catalogue building is unchanged after steps 1, 2 and 4.

### WORLD-03 architecture.js is four modules, and a new building touches five to eight places
**High. Architecture. Effort M, risk medium.**

*Evidence.* `arch/architecture.js` has 1,518 lines and 115 imports, 97 of them JSON files (COUNTED). It holds
(a) the catalogue: finish imports (:50-127), `FINISHES` on one line of 2,303 characters (:160), `BUILD_FACTORIES` (:1341),
`DRESS` (:1505); (b) mesh building; (c) life, doors and markers (`lifeOf`, `doorsOf`); (d) the walk check `archAccess` (:940,
165 lines), which only tests call.

A new monument needs its definition, its finish, the finish's import, its entry in `FINISHES`, and entries in
`assets/world/periods.json` and `monuments.json`; often one in `BUILD_FACTORIES` and one in `DRESS` as well. The code
already knows a better way: the loop at :1491 adds every monument of the catalogue by itself, and the finishes are
reachable the same way through `ASSETS`.

Two values are obtained by **reading the source text of functions**: `MADE` (:1490) and `LANDMARK_NAMES` (:1518) run
`String(f).match(/archBuilding\("([^"]+)"/)` over the factories.

*Consequence.* A factory written with single quotes, a line break or a wrapper drops out of `MADE` without a word, and is
then registered twice or named by its key. A minifier would break it. And because `architecture.js` is in the
"buildings" list of the pregenerated cache, adding one finish line retires the stored geometry of *all* buildings.

*Instruction*, in this order:
1. Turn the plain factories into data: `{ key, def, name, params }`. Only real functions (`colosseum`, `barge`) stay code, with
   `def` and `name` given beside them. Compute `MADE` and `LANDMARK_NAMES` from the table and delete the regular expressions.
2. Build `FINISHES` from `ASSETS.under("finishes/")`; delete the imports and line :160. First confirm that every page and
   worker that imports `architecture.js` has the catalogue loaded by then; `nodeenv.mjs` needs the same.
3. Move `DRESS` into `assets/world/monuments.json`.
4. Split: `arch/catalogue.js` (tables, `BUILDINGS`), `arch/mesh.js` (`archMesh`, `drawPieces`, items), `arch/life/`
   (WORLD-05), `arch/access.js`. Keep `architecture.js` as a file that only re-exports until the importers are moved.
5. Put only the files that shape geometry in the cache list.

*Proof.* Print the keys, names and finish of every `BUILDINGS` entry before and after; the two lists must be equal. After
this, a building is a definition, a finish and one line in its period.

### WORLD-04 assemble.js holds the language, the library, the railings and 55 part types
**High. Architecture and readability. Effort M, risk low (moves only).**

*Evidence.* 2,868 lines, 230 kB. Beside the dispatch it contains the definition library and its module-level state
(`source` :294, `LIB` :299, `ITEMS` :346, `SPLITS` :361), readers for specifications, `railingsFor` (:797, 187 lines) and
all `part_*` functions, among them `part_colonnade` (:1829, 166 lines) and `part_court` (:2441, 161 lines).
`part_ward`, `part_range` and `part_tiered` (:2416-2439) are the same function but for the generator they call, and
`part_court`, `part_zone` and `part_component` repeat its rename-and-place step. Some steps change their input:
`assemble` unfolds the document in place, `railingsFor` shifts flight vertices, `fitFurniture` moves instances.

*Consequence.* A new part type means editing the largest file of the area, and the order of the in-place steps matters
without being stated.

*Instruction.*
1. Add `layOut(name, defs, def, params, P)`, which builds sub-parts, prefixes their names and places them. Reduce the
   three wrappers to one line each and use it in the other three.
2. Move the functions to `arch/parts/{walls,vaults,roofs,stairs,towers,court,furnishing}.js`. Each exports an object of
   type -> function; `PART_TYPES` becomes the union, and a duplicate key throws.
3. Move the state to `arch/library.js`, `railingsFor` to `arch/railings.js`, the readers to `arch/specs.js`.
4. In `assemble`, list the passes in order (`unfold, build, railings, furniture`), each with a line saying what it may change.

*Proof.* `asmHash` of all buildings is equal, plus `asmcheck` and `keycheck`. Do one group of parts per step.

### WORLD-05 lifeOf is a chain of about 30 role comparisons with geometry analysis inside
**Medium. Readability and architecture. Effort M, risk low.**

*Evidence.* `lifeOf` (`architecture.js:516`, 156 lines, 15.7 kB, 196 branches) turns markers into beds, seats, fires and lamps,
and in the same loop works out roof ridges, edges, hips, chimneys and doorways from triangles. An unknown role is
ignored. `archBuilding` (:1127) then copies each list by name into its result.

*Consequence.* A new marker role needs a list in the initial object, a branch, a copy in `archBuilding`, a consumer in
`index.html` and a line in `docs/arch.md`. A misspelt role in a definition produces nothing and says nothing.

*Instruction.* Create `arch/life/roles.js` with `ROLES = { bed: { list: "beds", read(marker, at) {...} }, ... }` and let
`lifeOf` loop over it. Move the triangle work to `arch/life/rooflines.js`. Let `archBuilding` return `life` as one object
and keep the old names as getters until the page is changed. Report unknown roles in `test/furnishcheck.mjs`.
*Proof:* compare `JSON.stringify(lifeOf(...))` for all buildings before and after.

### WORLD-06 finishPieces does five jobs, and it is where the time goes
**Medium. Performance and readability. Effort M to L, risk medium.**

*Evidence, MEASURED* in node, first run:

| building | triangles | assembly | finish |
|---|---|---|---|
| Pantheon | 149k | 96 ms | 2,365 ms |
| Parthenon | 43k | 83 ms | 747 ms |
| Notre-Dame | 109k | 711 ms | 1,793 ms |
| Cologne | 187k | 570 ms | 2,463 ms |
| Himeji | 43k | 340 ms | 566 ms |

The finish costs 13 to 17 microseconds per triangle and is 1.7 to 25 times the assembly. In the Cologne profile
`finishPieces` itself takes 1,110 ms, garbage collection 536 ms, `facesOf` 330 ms, `coverIndex` 214 ms. The function
(`finish.js:695`, 280 lines, 221 branches) cuts triangles, matches rules, lays panes, maps coordinates in several modes
and keeps statistics, through one shared mutable record `cur`. Workers and the pregenerated geometry hide the cost in normal play;
it shows for every building not in the cache and in the generator's run.

*Instruction.*
1. Move pure helpers out first: `finish/geometry2d.js` (`clipConvex`, `minusCover`, `cutPoly`, `cutBy`) and `finish/rays.js`.
2. Move the coordinate modes to `finish/uv.js` as a table, mode -> function; the panes to `finish/panes.js`.
3. Then work on cost. The collector's share suggests small arrays per triangle: reuse scratch arrays in `finishPieces`
   and `facesOf`. Decide the rule once per part, kind and facing instead of once per triangle, wherever the rule has no
   condition on position. The gain is not known; measure each change.

*Proof.* The output arrays are byte-identical for the five buildings above; `finishcheck` passes.

### WORLD-07 Seats and berths that are remembered wrongly (three small bugs)
**Medium. Correctness. Effort S, risk low. Certain by reading; not reproduced.**

1. *A pew is reserved and never released.* `town/village-life.js`, `bell` (:345): `q.by = v` stands before
   `if (v.haul?.up || v.buying) continue;`. A villager with a load skips church but keeps the pew. A pew is released only
   when the villager is *at* it (`go`, :229), which never happens. Each strike of the bell can take another one, until
   later villagers find none free.
   **Fix:** move the assignment into the `pending` branch. `go()` already sets it for the other branch.
2. *A struck villager keeps the place they were walking to.* `strike` (:432) frees `v.at` and `v.work`, not `v.goal` or
   `v.pending`. **Fix:** one function `release(v)` that frees all four, used by `strike` and `go`.
3. *Two ships of one type share a berth gap.* `land/harbour.js`, `gapFor` (:331) caches by `${S.id}|${b.id}`, where `S.id` is
   the ship *type*. The result depends on the length, beam and shift of the individual ship, and lengths are drawn per
   ship. A longer ship can get the gap of a shorter one and lie on the rising bed, which the function exists to prevent.
   **Fix:** add the length to the key, or keep the map on the ship.

*Proof.* Add to `economycheck` or a new `lifecheck`: after 24 simulated hours, every spot with `by` set is the `at`,
`goal`, `work`, `bed` or `pending` of that villager.

### WORLD-08 Adding a game or an activity touches six places
**Medium. Architecture. Effort M, risk low.**

*Evidence.* A game needs `GAME_FOR`, `GAMES` and the `createGame` chain in `town/sports.js:27-55`, the number of players in
`town/activities.js` (`MEN`), its kit and ball colours, special cases in `code/html/index.html` (about :4538, for ulama, discus,
catch and trigon) and a list in the asset page. `createGame` falls through to `keepUp` for any unknown name, so a
misspelt game becomes a ball game. The 25 or more ambient activities are separate hand-written tick calls in the page.

*Instruction.* One file per game, `town/games/<name>.js`, exporting `{ name, players, men, kit, ball, props, create(r) }`,
and `town/games/index.js` with the registry; `GAMES` and `createGame` follow from it, and an unknown name throws. Move
`GAME_FOR` into `assets/world/periods.json`. For activities, agree on one shape, `{ update(t, dt), dispose() }`, and let
the page loop over a list. Start with one game (skittles) as the pattern. *Proof:* a fixed-seed run of each game for 60
seconds gives the same positions.

### WORLD-09 The same small geometry is written again and again
**Medium. Practice. Effort M, risk low.**

*Evidence*, COUNTED by comparing normalised function bodies; 73 duplicate groups touch this area:

| helper | copies | shared version |
|---|---|---|
| `vCross` | 17 | `base/geom.js:10` |
| `vSub` / `vAdd` / `vNorm` / `vLerp` | 15 / 7 / 6 / 5 | `base/geom.js` |
| smoothstep `t*t*(3-2*t)` by hand | about 20 | `base/num.js:7` |
| placement `[yaw, x, y, z]` applied by hand | about 28 lines | `placePoint` in `near.js` |
| point in polygon | 6 | none |
| closed loop with arc length and binary search | 2 (`haulout.js` `smoothLoop`, `sealife.js` `makeLoop`) | none |
| chamfer distance from many sources | 2 (`mapgen.js:458`, `sea.js:288`) | none |
| road index and `roadAt` | 2 (`ground.js`, `country/land.js`) | none |

One reason is stated in `base/num.js`: sources hashed by the startup cache avoid it, because an edit there would retire the cache.

*Consequence.* The placement transform is the dangerous one: its signs are easy to get wrong, and each copy has to be checked alone.

*Instruction.*
1. Freeze `base/geom.js` and `base/num.js`: add functions, do not edit existing ones. They may then be listed in the
   cache sections, and the stated reason falls away.
2. Create `arch/placement.js` with `place`, `unplace`, `compose` and `forEachPlaced(part, fn)`; replace the hand-written
   lines in `check.js`, `architecture.js`, `assemble.js` and `finish.js`.
3. Create `base/poly2d.js` (`inside`, `clipConvex`, `area`) and `base/polyline.js` (`arcLengths`, `at`, closed or open).
4. Replace copies only in files that are being edited anyway, except in step 2. Compare the operand order first: a
   different rounding changes hashes.

### WORLD-10 planTown draws everything from one random stream
**Medium. Architecture. Effort M, risk high for existing worlds.**

*Evidence.* `town/town.js:498`, 330 lines, 154 branches. One stream, `rng(seed * 13 + 5)`, is drawn from through houses, looks,
farms and longhouses, and the function writes into the global `BUILDINGS`. `makeLandscape` has the same property, which its
header says openly: "the scene's random numbers are drawn in it". `wildlife/haulout.js` shows the workaround this leads to:
the sea lions swap the shared `R` for a stream of their own and put it back, so that the seals stay where they were.

*Consequence.* One more draw for a house moves every farm after it, in every world. Small additions become changes to all worlds.

*Instruction.* First split without changing the order of draws: `frame`, `rows`, `square`, `farms`, `outskirts`, each returning
`{ sites, routes, flats }`, with the registration in `BUILDINGS` done by the caller. Later, at a moment when worlds may change, give each
section its own stream, `rng(hash(seed, "farms"))`. Use named sub-streams for everything new from today.
*Proof:* the plan as JSON is equal for 50 seeds after the split.

### WORLD-11 The big closures: one function, many machines
**Medium. Readability. Effort L in total, S to M each, risk low to medium.**

*Evidence* (COUNTED, lines): `createTraffic` 448 (`town/driving.js:107`: physics, forklift, lanes, sound, lights, network and seat
camera), `createHaulout` 401, `createVillageLife` 392, `createLab` 369, `createHarbourLife` 351 (`land/harbour.js:189`),
`createFreight` 348, `basilica` 608 (`arch/gothic.js:299`, 271 branches), `shapeMap` 335, `planRoads` 267, `placeNature`.
Everything inside shares all variables, so nothing can be tested or reused alone.

*Instruction.* Cut where the seams already are:
- `haulout.js`: `sites` and `place` (where), `plan` (when, already pure), poses, `update`. Replace the tests on `s.name`
  by a species record with `{ rest, land, swim, voice }`, so that a fourth animal is a new record.
- `harbour.js`: `makeShip` to `land/ship.js`, berth poses to `land/berthing.js`, the hands' way round obstacles (`hit`, `clearLine`, `around`)
  to its own module; the update stays.
- `shapeMap`: one function for each stage its header already names (GROW, CUT, UPSCALE, SITES, SETTLE, CARVE, WATER).
- `driving.js`: `vehiclePhysics.js`, `laneAI.js`, `vehicleSound.js`, `vehicleLights.js`.
- `planRoads`: `dryRoute` with its helpers takes only `waterSD` and `kept`; move it out first.

Do this when a file is next worked on, not as a campaign.

### WORLD-12 The landscape scene is a bag of 173 names
**Medium. Architecture. Effort M, risk low.**

*Evidence.* Every stage takes `c` and reads what it needs by destructuring. Over all stages at least 173 different names are
read; `dress.js` `ground` takes 56 in one statement, `result` 60, `water` 58 (COUNTED). The names are short
(`tinM`, `rgM`, `lobeM`, `cockM`), and masks use bare numbers: surface `s = 9` is cinders, `kind === 4` is sea bed.
`ground` (195 lines, 279 branches) decides the surface by a long run of overrides in which the last one wins.

*Consequence.* Adding a landform means knowing which later stage overwrites it. A stage that runs before its input exists
reads `undefined`, and nothing reports it.

*Instruction.* Add constants, `SURFACE = { rock: 0, scree: 1, ... }` and `KIND = { ... }`, in `landscape/presets.js`, and use them.
Group the masks as `c.masks.*`, with one comment for each in `frame.js`, where they are allocated. Let each landform give its
own surface rule beside its carving, `surfaceRules.push({ after, test, surface })`, and let `ground` apply them in the
present order. *Proof:* the output arrays for every preset are equal.

### WORLD-13 Animals and passers-by in the country are placed without a seed
**Medium. Correctness and practice. Effort S, risk low.**

*Evidence.* `Math.random` occurs in 15 files of the area (COUNTED). In most it is sound or sparkle and does no harm. In
`country/herds.js` (4 uses), `wayfarers.js` (2) and `stray.js` it affects who is where or what they do. `docs/networking.md`
does say that herds are each client's own, so this is a known limit and not an oversight.

*Consequence.* Two players side by side see different herds, and a fault seen once cannot be repeated by a check.

*Instruction.* Take `r` as a parameter, as `townsfolk.js` partly does, seeded with the world's seed and the cell. State in each file
whether its randomness is cosmetic. Add a line to `test/worldlint.py` that rejects `Math.random` in the area
except in a short list of named files.

### WORLD-14 Caches that only grow
**Low to medium. Performance. Effort S, risk low. Growth is certain; its size was not measured.**

*Evidence.* `archCacheAsm` (`architecture.js:491`) keeps every assembly, with all its arrays, for the whole session.
`ITEMS`, `SPLITS`, `doorPanels`, `windowPanes` and `geoCache` have no limit either. In `country/`, the `towns` map of
`places.js` and `places`, `roadMemo` and `indexed` of `land.js` grow with the distance travelled.

*Instruction.* First log entries and bytes after a long journey. If assemblies dominate, keep the last 20 or so and drop
the vertex arrays once the mesh, the life and the wall field exist. A small `base/lru.js` serves all of them. The country maps
hold small records; leave them unless the log says otherwise.

### WORLD-15 Work per frame: small savings, no emergency
**Low. Performance. Effort S.**

*Evidence.* `createTraffic` MEASURED with a stub ground: 15.5 microseconds a frame without lane cars, 39.7 with 6 (the game's number),
86 with 14. It asks for the ground height 149 times a frame with 6 cars, 11 of them for things standing still.
`village-life.js` `doorsTick` tests every door against every villager 20 times a second, and `free()` filters a
new array each time; with 32 villagers this is small (ESTIMATED). `haulout.js` `sites` examines the same shore strip up to four
times, because neighbouring candidates share it, and repeats that for each species; it runs once per world.

*Instruction.* Skip resting props in `placeProp`. Memoise `strip` by shore point and species. Leave the rest alone until a
profile in the real page names it.

### WORLD-16 Comments and very long lines
**Medium. Readability. Effort M, spread over time, no risk.**

*Evidence.* A quarter to a third of the area is comment. Three sorts are mixed:
- *Contracts at the head of a file.* These help; keep them.
- *Reasons beside a line* ("the plank's foot kept clear of a crane"). These help as well.
- *History* ("(2026-12-21): that let one chhatri ... carry all forty of its kind"). This costs. In `check.js` `floating` the old
  behaviour is even still in the code behind `globalThis.__floatAnyCopy`, and the present rule has to be picked out of the story.

1,491 lines are longer than 160 characters and 168 longer than 240 (COUNTED). `country/` is the worst for its size: one line
in ten. Trailing comments sit at the end of long statements, where neither an editor nor a diff shows them.
Some have drifted to the wrong line: in `dress.js` `ground`, "a braid's bars" stands after the polygon rule, one statement too late.

*Instruction.* Rule: a comment says what holds now and why; dates and earlier versions go to `docs/` or the version history. Set a limit of
140 characters for new and changed lines and let `worldlint.py` report the number of longer ones, so that it can only fall.
Clean a file when it is split (WORLD-03, 04, 06, 11). Remove `__floatAnyCopy`; turn `__floatDebug` into a parameter.

### WORLD-17 Dead and needlessly public exports
**Low. Practice. Effort S, no risk.**

*Evidence.* Of 677 exports, four are used nowhere: `finishTileList` (`archmat.js`), `familiesOf` (`finish.js`), `buildTerrain`
(`land/terrain.js`), `MAX_MATS` (`terrain_lab_wgsl.js:22`). About 60 more
are exported but used only in their own file, for example `buildInstanced`, `PATTERN_FAMILIES`, `finishRuleSize`,
`detailFor`, `usesOf`. Others exist for tests only (`archAccess`, `stairClearance`, `vaultsRoofed`, `watchFit`).

*Instruction.* Delete the first group after a last search. Drop `export` on the second. Move test-only code beside `check.js`, so that the
page does not load it. `check.js` already does this right: only tests import it.

### WORLD-18 The few edges against the layering
**Low. Architecture. Effort S, risk low.**

*Instruction.* Move `MAX_PIER_DEPTH` from `town/village.js` to a small constants file, so that `land` does not need `town`. Move
`sunshadow` and the shared textures from `arch` to `engine`, so that `engine` no longer imports `arch`. Move `tracery.js` to a
geometry folder used by both `arch` and `patterns`. Then let `worldlint.py` check the permitted directions between folders.
There are no cycles now, and a rule keeps it so.

---

## 4. Numbers

**Largest functions** (COUNTED; branches are conditionals, loops and logical operators):

| function | place | lines | branches |
|---|---|---|---|
| `basilica` | `arch/gothic.js:299` | 608 | 271 |
| `createTraffic` | `town/driving.js:107` | 448 | 249 |
| `createHaulout` | `wildlife/haulout.js:103` | 401 | - |
| `createVillageLife` | `town/village-life.js:59` | 392 | 278 |
| `createLab` | `land/terrain_lab.js:87` | 369 | - |
| `createHarbourLife` | `land/harbour.js:189` | 351 | 223 |
| `createFreight` | `town/freight.js:37` | 348 | - |
| `shapeMap` | `land/mapgen.js:145` | 335 | 185 |
| `planTown` | `town/town.js:498` | 330 | 154 |
| `finishPieces` | `arch/finish.js:695` | 280 | 221 |
| `createSeaLife` | `wildlife/sealife.js:197` | 274 | - |
| `planRoads` | `land/paths.js:295` | 267 | - |
| `makeCountry` | `country/land.js:52` | 244 | 193 |
| `mineDoc` | `arch/mine.js:131` | 240 | - |
| `floating` | `arch/check.js:138` | 229 | - |
| `water` | `land/landscape/water.js:6` | 225 | - |
| `ground` | `land/landscape/dress.js:28` | 195 | 279 |

"-" means not noted. Closures count with everything inside them.

**Longest lines** (characters): `architecture.js:160` 2,303 (`FINISHES`), `:1505` 917 (`DRESS`), `mine.js:363` 664,
`assemble.js:12` 532, `landscape/volcano.js:138` 513, `landscape/colour.js:3` 493, `landscape/desert.js:165` 475.

**Most imported in the area:** `landscape/core.js` 14, `arch/build.js` 11, `arch/architecture.js` 9, `arch/assemble.js` 6.
**Most importing:** `architecture.js` 115, `assemble.js` 31.

**Limits of the counts.** Dead exports come from a word search, so a name built at run time would be missed. Duplicates are functions whose
text is equal after renaming variables; near-copies are not in the 73.

---

## 5. Next steps, each shippable alone

1. Fix the cache sources of the grown lands and add `pregencheck` (WORLD-01). S.
2. Fix the pew, the struck villager and the berth gap, with a check on reservations (WORLD-07). S.
3. Delete the dead exports and the `__floatAnyCopy` switch (WORLD-17, 16). S.
4. Add a script that writes `asmHash`, finish hash, `lifeOf` and the `BUILDINGS` table for every building to one file.
   It is the proof for steps 5 to 11, so it comes before them. S.
5. `arch/kinds.js` with today's contents, then the groin decision (WORLD-02). S.
6. Building factories as data, no regular expressions over source text (WORLD-03, step 1). S.
7. Finishes and dress from the catalogue (WORLD-03, steps 2 and 3). M.
8. `arch/placement.js`, and the hand-written transforms replaced (WORLD-09, step 2). M.
9. `layOut` for the generator parts, then `arch/parts/*` one group at a time (WORLD-04). M.
10. `ROLES` table and `rooflines.js`; split the rest of `architecture.js` (WORLD-05, WORLD-03 step 4). M.
11. `finish/` split, then the measured work on its cost (WORLD-06). M to L.
12. Games registry, with skittles first (WORLD-08). M.
13. Seeded herds and wayfarers, and the lint rule (WORLD-13). S.
14. `planTown` split with the same order of draws; sub-streams at the next deliberate change of worlds (WORLD-10). M.
15. Landscape constants and masks (WORLD-12), and the large closures as each is next worked on (WORLD-11).
