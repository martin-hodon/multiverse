# Architecture

## The core idea

Everything round in this world — a cow's body, an oak's crown, a butterfly's
antenna — is described as data first and rendered by whichever engine is
active. A **part** is one entry in a flat list:

```js
{ id: "legFL", parent: "body", shape: "capsule", size: { r: .09, len: .75 },
  pos: [.55, -.35, .22], rot: [0, 0, 0], pivot: [0, -.375, 0],
  color: 0x6e452a, pat: "spots", anim: { axis: "z", deg: 24, speed: .8, phase: 0 } }
```

- `shape`: `sphere | capsule | cone | tri` (tri = flat triangle membrane:
  three local corner points, used for wings, fins, petals)
- `parent`: another part's id, or `null` for the root — parts form a
  skeleton, and parents always precede children in the list
- `pivot`: where the geometry hangs relative to the group origin, so `anim`
  (a sine swing about one axis) rotates limbs about hips and shoulders
- `pat`: procedural surface pattern id (leaf, bark, stripes, bands, spots,
  wingspots), resolved in the shaders
- **Units are meters.** 1 = 1m everywhere: species, buildings, physics.

Species are pure data (`species.js`, the rigged mammals via `mammals.js`); people, butterflies, fish, trees,
bushes, flowers, mushrooms and clouds are tiny generator functions that
return the same structure with seeded variation. `anim.wing: true` marks
parts that beat on a second clock (`wingT`) so a flying mount can flap
while its legs hang still. A bat wing is four flat triangles whose one
cross-frame seam runs along the spar's hinge axis, so it never gaps.

## Three interchangeable engines

| engine | file | draw calls | what it builds |
|---|---|---|---|
| banner | `banner.js` | 1 per part | one 2-triangle quad per part; SDF silhouette in the fragment shader |
| instanced | `instanced.js` | **1 per herd** | every part everywhere is a row in instanced buffers; the CPU walks skeletons and uploads world-space segments |
| composite | `composite.js` | **1 per herd** (+1 pre-pass) | one quad per *animal* (split into on-screen cells that each evaluate only nearby parts); all its parts come from a float texture (camera-space endpoints) and are smooth-unioned per pixel into one metaball silhouette, exact ray hits per primitive, and within `?near=` metres a raymarched pre-pass supplies the true 3D fillets; every stage switchable via `PIPE` (engines.md) |

`?mode=` picks the engine; the default demo uses composite for the animals
and people (the cast, loose horses and riders, cart teams and drivers, the
arena, mount copies, the crowd, dock hands, the fisherman, remote avatars)
and instanced for everything numerous that is neither (the forest's wood,
bushes, flowers, butterflies, dragonflies, fish, clouds); the trees' leaves
are alpha cut-out cards in one mesh of their own (`foliage.js`). `anim.js` animates the rig/banner
scene-graph form; `skeleton.js` is the shared CPU pose (compile a def, walk
its transform chain, two-bone leg IK, gait bob) that both instanced and
composite replay per frame. See [`engines.md`](engines.md) for the shader
details.

## The mammal rig

`mammals.js` builds the 22 mid-to-large mammals (cat to elephant, plus the
unicorn, centaur and manticore) from a compact root-space description --
metres, feet on y = 0 -- into the same part list: two body lobes (rump and
chest), a tapered neck pill, a head sphere with a muzzle ellipsoid, ears,
eyes, nose, four legs of two bones each with a hoof or paw, a tail as an
arc of chained tapered links, and extras (horns, manes, humps, tusks,
wings, a rider's torso). The rump stays the root capsule named `body`, so
riders, collision circles and terrain probes read it as before. Parts of
the rig carry `k` (blend radius) and `edge: 0` (no outline band of their
own); torso pieces carry `frame: "body"` so their coat pattern is one
solid texture in the animal's frame; a capsule may taper (`size.r` at its
+y end, `size.r2` at the other).

Legs: the upper bone carries `ik: { leg, upper, lower, side, foot }`, the
lower bone `ik: { leg, follow: true }`; every frame the foot is placed by
the gait (stride forward and back, lift on the swing half of the cycle)
and two-bone IK puts the knee where the bone lengths meet -- `side` says
whether it folds forward (a knee) or backward (a hock). `def.gaits` holds
a walk and a run set (leg phase offsets in the order FL, FR, HL, HR,
stride, lift, body bob), defaulting from the leg length; the giraffe and
camel pace. An animal's `amp` fades the stride out when it stands, its
`run` blends walk into run: wanderers walk, ridden mounts, riders on the
tour and hurrying cart teams run. `gaitBase(def)` (species.js) is the
travel distance per gait-clock unit: for rig legs 3.2 x the walk's stride
(a foot sweeps two strides per stance, half a cycle, at .8 cycles per
unit), so a walking foot stays planted. A run covers more ground per
stride: the skeleton stretches the gait clock by the run/walk stride ratio
(`an._tg`), so the cadence follows the speed instead of pedalling. Whether
something runs is its Froude number: `runs(speed, base)` is v^2 > 4.8 x base
(~ v^2/gL > .5), so a cat trots where a horse still walks.

On a slope (2026-11-04): a herd given `herd.ground = (x, z) => y` (the game's
herds: `groundH`) stands its four-legged figures on it (`fitGround`,
skeleton.js; display only, like the rest of the pose). Before, the body
stayed level with its origin on the ground under its middle, so uphill
feet went into the hillside and downhill ones hung in the air. Now the
ground is read under the four hips (`parts.hips`, compiled for any def with
four IK legs that is not biped, flying or swimming). The body pitches to
the line from the hind feet's ground to the front feet's (`an._fit.pitch`,
at most `FIT.max`). Each foot's IK target moves by the ground's distance off
that plane, which covers side slopes and bumps (`dy[leg]`). Where a foot
has to reach further than its leg's slack, the body comes down
(`drop`), so no foot hangs. Only a figure within `FIT.near` of the ground
at its origin is fitted; one on a sill, a floor or a bridge is not. The
fit is recomputed when the figure moves or turns, and eased toward. To
test it: menagerie.html `?slope=deg`, `?tilt=deg`.

## The human rig and wardrobe

`people.js` builds a person the mammal rig's way, from root-space
proportions by kind (man, woman, ten- and five-year-old: children have
bigger heads and shorter legs): a torso of one flattened pill
from the hips to the shoulders (composite `flat`, on the pelvis -- the
root, an x-capsule so the "body frame" points forward, an undrawn bone), a neck pill, a head with an optional nose
(a round cone; config.json people.nose, off by default; no ears), eyes, eyebrows and a mouth drawn as flat face marks (not
SDF parts: white, iris and pupil in real-life colours; the lips a lens), arms of two bones with a hand, legs of two bones with a
foot. Knees come from the shared two-bone IK on a biped walk and run (legs
in antiphase, the hips dropping at double support via the gait's
`bobPh`); feet are `level` (oriented by the root alone, so they stay flat);
arms, the shoulders' twist, skirts and plaits swing on the gait clock with
`anim.amp`, fading with the stride when a person stops.

Clothing follows the clothing lab (garments are shells round the body):
a garment that covers a whole piece is that piece's colour, slightly
thicker; anything else is an extra shell part the engine's nearest-surface
rule puts on top -- short sleeves, boot shafts, skirts (round cones cut
flat at waist and hem, swinging behind the stride), the surcoat over a
kirtle (a chest shell cut at the shoulders: arm holes), hair caps cut at
the hairline, bob and long hair, plaits, buns, ponytails, hoods with a
capelet, caps, pointed hats, brims and straw hats (a sphere cut to a
disc), belts, aprons (two flat triangles). Under a skirt the legs it covers
are cut away entirely, as in the lab, so a knee never pokes through, and
skirted people take shorter steps. Seated, a short skirt becomes a lap
ending round at the knees and a long one stays one piece, tilted forward
from the waist to drape over the knees to the floor; the reported `hipY`
puts the lowest seated point just on the board, and a shorter thigh sits
further forward (a child near the front edge). Long hair is five thick
tapered locks fanned round the back of the head, blending into one mass. The wardrobe is drawn from its own seeded
stream by kind and can be overridden (`makePerson({ outfit })`);
`wardrobe.html` shows every garment, hat, hairstyle and pose.

## Buildings

The village's land and its riverside -- the stone bridge, the yards, the market, the apiary, the fountain, the fields,
the currant rows, the orchard, the fisherman's hut, the water mill, the landing -- and the town's buildings -- houses,
shops, inn, church, walls, towers, gatehouses, longhouses -- are component-engine definitions
(`assets/architecture/village`, written by `code/tools/archgen/village.py` and `riverside.py`), laid out and finished by
`town.js` and the demo (docs/world.md, docs/arch.md). So are the landmarks, Caerphilly and Versailles among them.

The hand-written generators (`amphitheatre`, `gothicCathedral`, the part-list `furniture`) were removed on
2026-11-24: every building is a definition now, and the colosseum's crowd and sand are read from its own
(`colosseum()`). `buildBuilding` still consumes the richer part vocabulary they used (`box`, `cyl`, `arch`,
`spandrel`, `hwall` = wall with real cut openings, `capsule`, `gable`; a part with `collide: false` is drawn but
never blocks, one with `render: false` blocks but is never drawn -- the level stand-ins under a sloped handrail):
archBuilding's buildings are drawn through it. Each building returned has:

- `footprint` — for town layout, terrain flattening and tree exclusion
- `floorY(x, z)` — walkable floor heights (multi-storey: an array), including
  staircases step by step
- optionally `doors` (clickable door panels) and `folkSpots` (where static
  people belong — cathedral pews and altars)

Blocks of the baroque palace that stand face to face share a *party
wall*: the generator detects coplanar contact, drops windows and facade
trim on the shared stretch, and makes each passage one doorway (the later
block snaps its doorway onto the earlier block's and leaves the door panel
to it). Floors carry `checker` marble downstairs and `parquet` (pattern
11) above; partitions are `marble`- or `ornament`-paneled.

`buildInstanced(def, count)` is the same merged build as `InstancedMesh`
copies (the material's vertex shader honors `instanceMatrix`), one draw
per material for any number of identical movable objects — cart wheels.
`carts.js` composes both worlds: polygon cart bodies, barrels and wheels
via architecture, teams and drivers as banner skeletons.

`outline.js` is the world's one outline switch (Shift+O, off by default):
banner, instanced and composite quads compare its uniform, the polygon
rig's and the buildings' hull copies show or hide through its hook. On,
everything gets a one-pixel line; off, nothing is drawn for outlines at
all.

## The orchestrator

`index.html` holds the single demo: town layout, terrain (layered sines,
flattened under buildings and the lake bowl), the lake and its swimmers,
wanderer AI, riders, the cart fleet, the FPS controller with collision,
stairs and mounted flight, weather/night/season state, interaction (mount,
doors), the multiplayer session, and the render loop. The world is
assembled here; self-contained subsystems live in their own modules and
are handed the world they need as one explicit object, so each has one
owner and no second copy:

- `paths.js` -- `buildPathNetwork(world)`: route layout, dry routing round
  the lake and river, the highway lane loop, the track mesh; `laneFrom`
  (arc-length lanes with `at` / `heading`) is what carts AND riders drive
- `sound/studio.js` -- `createStudio()`: sentences, laughs, animals' calls and notes worked out in a worker
  (`studio_worker.js`), each a promise of its samples; index.html `openAudio` opens the device behind the loading
  screen, the first key or click only sets it going
- `creatures/bodystore.js` -- the built bodies kept in the browser: taken by bodies.js, put by the worker that made
  them. `askBodies(herds)` asks for a herd's bodies before the first frame, `bodyHands(n)` sets the workers (2 behind
  the loading screen, 1 in play); the screen waits for them (`bodies.share()`) and for the towns within 800 m
- `detour.js` -- `roundPlots(path, plots)`: a way laid across a plot (mill, sty, bee garden, mine) led round it
  by the shortest dry way over the plots' corners; `straightened(path)`: a laid way's bends. A route's `pts` are
  those bends as laid; the few that others look for carry a name (`to`: row, gate, monument, meadow, lake)
- `village-life.js` -- `createVillageLife(world)`: the villagers' day on the world tick -- homes and
  beds (`beds`/`ways` from the houses), jobs (folkSpots with `role: "work"`, fields, sacks to the
  mill's `drop`), four composite poses per villager (one shown), routes from `paths.js`
  `routeGraph(pathRoutes, links)` (Dijkstra over the dry lines; `links` = the bridge deck)
- sound: `calls.js` (creature calls, `animalCall`), `speech.js` (formant speech, `VOICES`,
  `voiceFor(kind)`), `environment.js` (`createEnvironment(ctx).update(state)`: the world's
  ambience from weather, night, indoors and distances to water and fire), `instruments.js`
  (`playSong`: any song on any instrument), all rendering through the shared `dsp.js`
- `freight.js` -- `createFreight(world)`: goods with ONE state table
  (`GOODS`, changed only through `goodsTo`), the barge, the dock hands,
  the freight carts' stops, goods riding moving floors
- `weather.js` -- `createWeather(scene)`: the rain and snow curtains
- `geom.js` -- the vector maths and the aim rotation the generators share
- `num.js` -- `clamp`, `lerp`, `smoothstep(a, b, x)` and `smooth01(u)`, the scalar one-liners a dozen modules wrote again (2026-11-25: skysteeds,
  pterosaurs, haulout, sealife, plants/bake, plants/grow, plants/mesh, mapgen, sea now import them; dsp.js and
  code/js/land/landscape/core.js re-export them, so their importers are unchanged). Not used by the sources the startup cache
  hashes (pregen.js SECTIONS: code/js/patterns/greek/figure.js, hair.js, jewelry.js; the baked shapes' sharp.js), which keep their own
  copies: an edit there throws that cache away. dsp.js's clamp was `min(b, max(a, v))`, which differs only for
  inverted bounds; none of its calls has them (instruments.js's range +-12: every range spans 26 semitones or more)
  Second pass (same day): the smooth steps of pterosaurs, sealife, haulout, clouds, skysteeds, burrows, tract/synth
  and tract/planner come from num.js too, imported under their old local names (`ss`, `smoothstep01`, `smooth`), and
  the 3D cross products of manes.js, bodyspec.js and code/js/arch/truss.js (and truss's `sub`) from geom.js's `vCross` /
  `vSub`. Left as they were: truss's `unit` (geom.js `vNorm` multiplies by 1/l, not divides: the last bit can
  differ), bodyspec's any-length `sub`, and the `isPlain` / `isObj` checks of four modules (not numbers; one line).
  Third pass (2026-11-30): num.js also has `TAU`, `DEG` and `wrapPi(v)` / `angDiff(a, b)` -- the angle brought into
  [-pi, pi), written out in 25 places (companion, tag, pasture, clothes, clipcheck, cursornav, freight, skeleton, burrows,
  perchers, skysteeds, pterosaurs, sealife, harbour and seven in index.html; bit-identical: `b - a + PI` is
  `(b - a) + PI`, checked over 1e6 angles), and the turn limits are `clamp(dh, -R * dt, R * dt)`. rng.js has
  `hash2u` (haulout's and sealife's spot hash; pterosaurs' offset one is a different sky, kept); harbour.js takes
  `rng1`, `norm`, `toWorld` (port.js exports them) and num's `smooth01` instead of its copies; every module imports
  `rng` from rng.js (flora.js no longer re-exports it). Left: haulout's `angTo` and the atan2 wraps (they round
  differently at +-pi), mapgen's unclamped smoothstep.
- `rigid2d.js` -- the cars' and street props' contacts (`corners`, `boxes`, `boxDisc`, `impulse` with fixed bodies
  as flags, not a copy at 1e9 kg made per contact): pure, out of driving.js createTraffic (2026-11-30;
  test/drivecheck.mjs prints the same numbers); its night lights' quads are written number by number (no spread
  arrays or cloned vectors a quad: the halos' corners checked equal over 2e5 random ones). geom.js `vLerp` (any
  length) is winged's and dragons' `lerp`
- people's seating goes through `sitAt` / `rideAt` from `people.js`; its poses are module-level functions
  (`armPose`, `seatPose`, `restPose`, 2026-11-30: makePerson 615 -> 439 lines, its output identical over 800 people)
- `archmat.js`'s building fragment is assembled from one chunk a kind of pattern (`pomChunk`, `flatChunk`,
  `woodChunk`, `cropChunk`, `dotChunk`), the ids named (`WOOD`, `flatPat`, `isFloor`, `cropPat`, `dotPat`) and the
  crops' and fruit's numbers in tables (`GRAIN`, `DOTS`); archFragSource 205 -> 26 lines, its WGSL byte-identical
  over all 336 variants (2026-11-30)

CHECKS WITHOUT A BROWSER (2026-11-30; the game needs ~2.3 GB and a GPU): `test/nodeenv.mjs` gives node the page's
world -- three from code/vendor, fetch reading the repository, inert canvases -- so the modules load and build there:
`node test/linkcheck.mjs` imports every root module and index.html's module (a name imported that is not exported,
one bound twice, a missing file: FAIL; 183 of 192 also run clean). The species build too (species.js `A(name)`), and
`makePerson` -- compare its JSON over seeds x kinds x poses before and after a change.
  test/towncheck.mjs (2026-12-01): every period's town planned in node (planTown on a flat stand-in river, with and
  without the outer farms) -- FAIL where two sites' footprints overlap or a way runs more than 1 m inside a footprint
  (the ring's pieces meet by design, the streets pass its gates, a way ending inside a site is its own way in). It found
  the period farmhouses (domus, siheyuan, haveli) set back by a longhouse's breadth, the farm track through them.
  WHERE A TOWN'S PLANNING TIME GOES (measured 2026-12-01, node, seed 7): 0.25-2 s a period (modern 1.5, industrial 1.2,
  ottoman 1.2, the town of no period 2.1), nearly all archBuilding -- 860 calls over the 15 towns, ~10 s, and of that
  architecture.js wallCells alone ~4.6 s (then solid.js heightOver / upFacing). No call repeats within a town (one, 8 ms):
  planTown's caches (streetBuilders, BUILDINGS) already hold. Same calls across towns ~1.85 s -- the check's cost
  only, a game plans one town. So the lever is wallCells itself (architecture.js, hashed into pregen: not touched here);
  the most-built: gable-house 65 calls, jettied-house 46, wall-tower 98, wall 168 (each wall piece its own length).
  code/tools/newasset.py tidies floats to 10 significant digits (2026-12-01: a generator's 2.1999999999999997 is written
  2.2; 3.14159265 kept). The 1403 such values already in 137 assets are left: a floor(x / step) can count them
  differently, and nothing short of rebuilding every asset would prove a sweep harmless.
  A RING OF COPIES is `spiral` with no `dy` (2026-12-01): { count, radius, turn, turns, x, z, y } -- copy k at angle
  a = turn + k x 2 pi x turns / count from +z toward +x, at (x + r sin a, z + r cos a), turned by a: its own +x runs
  along the tangent, its own +z outward (a radial blade: `length` the blade, `width` its thickness). Seven of eight
  faces: count 7, turns 7/8. The bandstand's columns and rails and the asbad's 18 blades (three parts, one a rotor)
  are written so now instead of a script's list of numbers -- rails and blades placed the same to the millimetre,
  the columns each turned to face outward.
  A square frame is one `ring` part (count 4, polygon, solid; rOuter / rInner = half-side x sqrt 2, the corners'
  radii; the sides face the axes): the stepwell's terraces, 2026-12-01 -- not four boxes a frame.
  town.js farmPlots / buildFarmBuildings (2026-12-01): out of planTown (~390 lines) -- which plots a period's farms
  hold (layout less `without`, `farm` swaps, the orchard grove) and the farm buildings into BUILDINGS (in their order:
  the yards' fences draw from the town's rng). periodcheck judges the kin by farmPlots, the code the town lays out by,
  not a copy of it. Proven by a snapshot of planTown's whole output (sites, routes, flats, left, frame, BUILDINGS' keys)
  for every period x outer farms or not x two seeds, before and after: byte-identical -- the way to refactor planTown.
  Then streetBuilders(period, S): the dwelling / civic / workshop definitions turned to their street, one cache --
  identical again. What is left in planTown (the rows, the inn, the trades, the wall ring, the streets, the cemetery)
  lives on its closures (place, room, key, sites, the frame's numbers): a split there wants a town object, not helpers.
  NO TACK (2026-12-01, for the owner): riders sit bareback -- no saddle, bridle or harness item anywhere (species.js
  `saddle` is only the seat's place). A saddle set on the mount by its seat would want a look in the game.
  CARRIAGES THAT NEVER DRIVE (2026-12-01, for the owner): items/modern/carriages -- hansom, gig, brougham, omnibus,
  stagecoach, the steam fire engine (1850-1920) -- stand only in the fire station; the industrial period's roads carry
  freight carts alone (index.html nCarts; cars only where periods.json `vehicles`). Driving them needs carts.js / driving.js
  to take a carriage and its horses, and a look in the game.
  TOWN PLANNING TIME (profiled 2026-12-01, towncheck medieval + greek): planTown 2.96 s, archBuilding 2.77 s of it,
  wallCells (architecture.js, hashed) 1.47 s self -- the one place left worth speeding up.
  A PERIOD STILL MISSING (2026-12-01, for the owner): no period before the Bronze Age's Egypt in Europe -- an IRON AGE
  (Celtic) one would stand on what is there: dwellings/roundhouse (-800--100) and crannog, the farm kin as they are,
  ring false or a timber palisade; still wanting its own dress and guard (people's garments), a shrine (a stone circle,
  a village asset) and two civic buildings (a granary on posts, a smithy-hall). Not added in the loop: a period is one
  more draw in periods.json's weights, so every world seed's period after it would change.
  LANDMARKS (surveyed 2026-12-01; those missing then have since been built, more follow: docs/arch.md, 2026-12-26). Not
  added in the improvement loop: a landmark's definition comes from the catalogue by itself (since 2026-12-25); it is listed in architecture.js (FINISHES,
  LANDMARKS, its style), which is hashed into pregen -- adding one changes that hash.
  THE ASSETS ON DISK (test/nodeenv.mjs, 2026-12-01): assetKeys(sub, { deep }), readAsset(key), assetBank(sub) -- the
  one walk over assets/ for the checks that read the JSON as it stands; spot, itemcost, doorcheck, roofcheck and
  ringcheck use them, and since the same day furnishcheck, faunacheck (both: output byte-identical before and after) and
  finishcheck (its patterns and finishes lists).
  finishcheck and THE MINE (2026-12-01): a mine finish names the parts of both of mine.js's shapes -- the catalogue's
  shaft head and the hillside ADIT the game drives where the land rises (code/tools/archgen/mine.mjs writes it so) -- so the
  check takes the names of both, each assembled with the finish's own ore: copper and silver now 0 names answering to
  nothing (17 before, all the adit's); salt 22, the timber sets a salt mine has none of (`when: TIMBERED`), kept as the
  generator's one list for every ore.
  test/materialcheck.mjs (2026-12-01): every material an item names a colour, its own role or the library's; 582
  items, instant; `material` in test/checks.mjs (13 checks). See docs/items.md LIMESTONE, SANDSTONE.
  ITEM BOUNDS: buildItem returns `bounds` { lo, hi } -- measure with it (code/tools/archgen/bounds.mjs prints them as JSON;
  it and code/tools/modern/itest.mjs are on assetBank since 2026-12-01, output identical). Surveyed 2026-12-01: 14 furniture,
  games and toys items reach 3-13 mm under the floor (splayed legs turned about their top, a rug's thickness) -- let
  be: sunk by millimetres reads as standing, floating would not; the ballcourt ring (on a wall) and the chandelier
  (hung) by design.
  THE WAYSIDE (2026-12-01): periods.json town `wayside`, a village asset east of the bridge road (docs/items.md WAYSIDE
  SHRINES). town.js planTown `ownSmall(k)`: a period's own small village asset built once (the waymark, the wayside).
  test/nodeenv.mjs argWords() / isNum (2026-12-01): a check's path words (flags left out) and the number test, shared
  by ringcheck, roofcheck, hiddencheck, towncheck. The 14 waysides' village wrappers were looked at for a period-level
  item reference instead and kept: each carries its own turn and set-back, and the asset browser shows them.
  code/tools/itemsite.py (2026-12-01): an architecture/village asset that only sets one item down (the waysides, the old
  stones, the silo's and bale stack's plots) written from the item: name, era, region, footprint from its bounds.
  THE MILL (2026-12-01): village/mill + finishes/mill -- a brick hall of tall windows under a slate gable (9 m deep: a
  civic building of a town of town houses takes a main-street house's plot, no deeper than the house + 0.5 m), the
  boiler house, the 24.8 m round chimney in two stages; the industrial town's third civic building. town.js now names
  a civic building no plot had room for in `left.civic`, and test/towncheck.mjs fails it (it was dropped unsaid).
  Check-suite speed: assembly time is solid.js index (~13 %), build.js geometry and GC -- hashed or diffuse; declined.
  town.js placeIf(k, def, X, Z, extra) (2026-12-01): place where the footprint has the room, else count it in
  `left.plots` and give null -- the cemetery, the old stones, the waymark and the wayside through it (the waymark and
  the wayside were dropped uncounted before).
  THE BOATHOUSE (2026-12-01): village/boathouse + finishes/boathouse -- the lavoir's bank section (retaining wall, the
  stage sunk to -1.9, the steps down its east side; the river to -z, the bank line at z -3.5) with a boarded shed and
  its boat racks on top, a skiff moored and one on the stage; the modern town's `bank` (it had none).
  test/formcheck.py (2026-12-01, the 19th check; test/checks.mjs runs a .py check in python3): periods.json,
  farms.json, ships.json and shrines.json stay plain json dumps, as code/tools/jsonedit.py needs -- a list hand-written on one
  line had made it refuse periods.json. Edit them with `python3 code/tools/jsonedit.py <file> <path> set|append|remove`.
  test/overlapcheck.mjs (2026-12-01, the 20th check, ~3 s): no two copies of one item part of a village asset or
  dwelling share more than 30 % of the smaller one's box (the item's own bounds from items.js with the part's params,
  placed by code/js/arch/near.js placePoint -- the assembly carries no geometry for most item parts). Found the school's
  bicycles and four pairs of lying sacks (lime kiln, river crane, watermill, yakhchal) set inside each other: the second
  sack of each now lies across the first. checks.mjs runs it `--all` (every architecture asset, ~19 s: clean).
  village/market `advertising-column` (2026-12-01): an optional square part (as the stocks, the maypole) at the
  paving's front middle; periods.json `square` lists it for the industrial and the modern town.
  village/market centrepieces (2026-12-01): a town with no church has no market cross, and its square's middle stood
  empty; `herm` (greek), `stela` (maya), `bixi` (chinese), `stone lantern` (japanese) -- existing items, optional
  parts at [0, 0.1, 0], listed in periods.json town `square`; and `honorific statue` (roman: components/pedestal,
  a marble figure standing), `chabutra` (indian: items/monuments/chabutra, the pakshi chabutra bird-feeding tower).
  Islamic, ottoman: their cesme is the square's piece.
  village/bakehouse (2026-12-01): the common oven (four banal, Backhaus) -- a stone house on the badestube's plan, the
  oven body and vault against its blind back wall, the flue through the roof, kneading table with loaves, peel, flour
  sacks, woodpile outside; finishes/bakehouse; the medieval town's third civic building.
  village/han (2026-12-01): the caravanserai, 11 x 10 m -- a blind-walled court, one pointed gate for a loaded camel,
  the stable hall across the back and the rooms down both sides behind pier galleries, the kiosk mosque (koshk mescit)
  on four piers in the court, trough, jars, sacks; finishes/han. Civic in the islamic and the ottoman town.
  town.js civic placement (2026-12-01): the queue goes LARGEST FIRST (footprint area; equal ones in the list's order),
  and each plot takes the first queued building it has the room for -- before, only the queue's head was tried, so a
  building that fitted no plot of a stretch kept the rest off it, and a small one ahead took the plot only a large one
  fitted (the han found none behind the hamam and the sebil). The list's order no longer decides what fits; all 60
  test towns place every civic building.
  village/kalancha (2026-12-01): the Russian pozharnaya kalancha -- the log fire depot with its wide gates, the 11 m
  timber tower beside it, the railed gallery round the octagonal lookout under its tent roof, the signal mast and
  yard; ladder, buckets; finishes/kalancha; the russian town's third civic building.
  village/kegelbahn (2026-12-01): the covered skittle alley (code/tools/archgen/civic.py kegelbahn) -- a lean timber shed
  10 x 3.4 m open to the street, items/games/skittles with its lane along -x, bench, cask, the bowler, the pin boy,
  watchers; finishes/kegelbahn; the industrial town's fourth civic building.
  components/paifang (2026-12-01): the Chinese memorial archway -- three bays of stone posts on clamped drums, the
  middle one taller with its inscribed plaque, hipped roofs with upturned eaves; params span, side, H, r, foot,
  upturn. village/market `paifang` stands it over the square's entry (z 5.4); the chinese `square` lists it.
  test/periodcheck.mjs guards them: a square part within 2 m of the middle is a centrepiece -- only in a town with
  church false (else the cross stands there too), and one a square. Egyptian stays empty by design (its obelisks and
  sphinxes stood at temple gates, not in squares).
  village/market `pump` (2026-12-01): the cast-iron village pump (items/furniture/village-pump), optional, at [2.4, 5.0]
  beside the column; periods.json `square` lists it for the industrial town.
  test/nodeenv.mjs archNames({ only, which }) (2026-12-01): every architecture asset name, filtered by a name test and
  the path words -- the walk asmcheck, fitcheck, overlapcheck, footcheck and ringcheck each wrote out.
  test/asmcheck.mjs (2026-12-01): the fit and the overlap checks each assembled all 433 architecture assets (~17 s
  of their ~19 s each); one pass now assembles each once and runs both (fitcheck.mjs leftOutOf, overlapcheck.mjs
  overlapsOf, exported; each file still runs alone -- nodeenv.mjs isMain), then finishcheck.mjs runFinishCheck with the
  suite's flags over the assemblies archAssembly already holds; and doorcheck.mjs blockedDoorsOf, footcheck.mjs
  pastYardOf over the village and dwelling ones, and spotcheck.mjs spotsOffOf (archBuilding by name: the cached
  assembly, finish null -- by document it assembled again). checks.mjs: "assembly", ~22 s for the six's ~70 (peak
  ~1.15 GB). `node test/checks.mjs -j 2` runs two checks at once: ~41 s wall for the suite (peak ~2.2 GB).
  THE PUB (2026-12-01): village/pub + finishes/pub -- two brick storeys (the ground one `roof: false`: no skirt) under a
  hipped slate roof; the bar: counter with foot rail, casks, the upright piano (items/furniture/upright-piano) with its
  player on a stool, tables and stools, the sign over the door (door at x 3: the tiered stair climbs the front wall
  from x -2.55 to 1.35). The industrial town's inn (periods.json industrial `inn`). Not wired: a piano to the town's
  music -- the one bard (index.html musicians "bard") is the fountain's.
  THE INN'S MUSIC (2026-12-01): periods.json `music.inn` -- what is heard muffled through the inn's door at night
  (index.html INN_INSTRUMENTS; else the fire's), held by nobody, so periodcheck wants no held item for it: the pub's
  piano. Industrial and modern now name their music (fiddle, flute, guitar; the inn piano); tools.js TOOL_ITEMS guitar.
  town.js setBack(def, axis): the wayside's and the waymark's distance off a 2 m road, one rule.
  THE QUBBA (2026-12-01): items/monuments/qubba (a saint's domed tomb, whitewashed cube, pointed doorway, drum and
  dome) on village/qubba -- the Islamic town's wayside (the Ottoman keeps the trough fountain). town.js now sets the
  wayside back by its own half width off the bridge road's edge (1 m) and a step, at least 1.8 m: the wider ones (stela,
  trough fountain, bus stop, qubba) no longer reach onto the road.
  THE OAST HOUSE (2026-12-01): village/oast-house -- the round brick kiln (a `ring` of 16) under its cone, the white
  cowl, the gabled stowage with its hop pockets; farms.json kin `oastHouse`, the industrial farm's in place of the
  dovecote (periods.json industrial `farm`).
  THE MADRASA (2026-12-01): village/madrasa + finishes/madrasa -- a walled court with its pointed gate, the iwan (a
  tiered range open to the court) under a small dome, the cells' ranges, the ablution basin; the Islamic town's civic
  pair is now hamam + madrasa (the Ottoman keeps hamam + sebil): the two periods' towns no longer the same.
  test/footcheck.mjs (2026-12-01): a village site or dwelling with `site.origin` builds within its own `footW` x
  `footD` (towncheck knows only footprints): the bus stop's shelter was 0.4 m past its yard (now 2.6 x 5.2), the lime
  kiln's and the charcoal clamp's ground patches 0.6 and 0.15 (trimmed to it). `site.out` (new; read only by the check)
  names the parts that reach past by design -- the fisher hut's, the ferry's and the landing's jetties, the noria's and
  the mill's wheels in the river; copies wholly underground (the mine's galleries) take no plot; 0.12 m of slack.
  test/fitcheck.mjs (2026-12-01): no furniture LEFT OUT. room.js fitFurniture moves a set that stands in a wall to
  the nearest clear place, or drops it without a word where none is -- 21 sets never showed: chenonceau's chandeliers
  and belvedere's wall mirrors (an item part with a box is furniture on a floor: a hanging one now `solid: false`),
  el-pilar's two organs deeper than their lofts (lofts deepened to 2.7 m, organs set to the wall) and its first stalls
  in the coro's walls (9.8 m now: moved, not dropped), the bale stack's upper bales. A move passes; a set left out fails.
  Then deep (assetKeys lists one folder unless `deep`: the first pass saw only the 86 landmarks): the dolmen's and the
  standing stone's stones, set into the ground, were dropped (room.js floorAt: the ground now any foot from -0.5 to
  +0.05 m -- only those two assemblies change), the bank shaduf's sweep reaching out over the river (`solid: false`).
  test/towncheck.mjs watches the fit too (room.js watchFit, called by assemble.js for every set left out; null in the
  game): a town's buildings are built with the town's params, which archBuilding keeps no word of.
  test/scriptcheck.mjs (2026-12-01; checks.mjs `script`, 3 s): every root page's inline <script> parsed (node --check,
  a module as a module; an importmap as JSON) -- index.html's game is parsed by no other check. 18 checks in all.
  test/wgslcheck.mjs (2027-01-01; checks.mjs `wgsl`): every wgslFn with what it includes put before naga, a WGSL validator
  (`cargo install naga-cli --root local/cargo`; without it the check says so and passes). `--lazy`: the few it cannot reach.
  test/hiddencheck.mjs (2026-12-01; checks.mjs `hidden`, 2 s): no part of an item wholly inside one of its own square
  box parts (each part built alone for its bounds; a part not built under seed 1's params -- the go board in a chess
  set -- is no solid). It found six: the trough fountain's water in its solid trough (made hollow), the fitted kitchen's
  sink bowl, floor and waste buried in a whole carcass (code/tools/modern/furniture.py: the carcass now five boxes round the
  bowl), the mixer truck's headlamps behind its bumper (machines.py, x 3.99), the motorcycle's front sprocket and the
  chain's front inside the crankcase (vehicles.py, z 0.18), the fisher boat's bilge -- and the deck its markers stand
  on -- inside a solid hull (code/tools/propgen.py: the hull a bottom to the waterline, two sides, two ends). propgen.py also
  carries the hand edits it would have undone (the krater's era to 400, the storage jar's slimmer tie and lugs): a
  rerun now changes only what was meant.
  THE COPIES NEAR (2026-12-01): code/js/arch/near.js partsNear(parts, regionOf(pts, margin)) -- the parts with only the copies
  whose plan box reaches the region, for a solid index asked only there: the railings (assemble.js railingsFor, 6 m round
  the stairs) and the furniture fit (room.js cellsOf, ROOM.reach + 0.5 round the sets). The index files a triangle by
  its own box, so every cell asked holds what it held: all 28039 parts of the 259 assemblies identical; 18.4 -> 17.3 s.
  (solid.js index itself is in pregen's hash: its own time, 2.8 -> 2.2 s of finishcheck's profile, is the copies near.)
  planTown's farms were looked at for a split and left: twenty of its locals, no cleaner as parameters.
  WRITING JSON BACK (2026-12-01): code/tools/jsonedit.py write_back(path, raw, doc) writes a document in its file's own dump
  and refuses one laid out by hand (False); code/tools/place.py and code/tools/mergeparts.py both go through it -- place.py
  used to guess the indent and dump over any file.
  ONE PART, MANY PLACES (2026-12-01): item copies that differ only in `at` are one part -- "stool" with sixteen
  placements, not "stool 1" .. "stool 16" (an item part's copies share one build: its seed is the part's, not the name's;
  its markers come out at every placement). code/tools/mergeparts.py folds numbered copies (item parts only; every copy of
  the name, all in `build`; files in their own json dump): 21 groups in chaguan, chaya, beer-house, dharamshala,
  kapeleion, kahvehane, traktir, bedouin-tent, minka, stilt-house -- the teahouse 34 parts to 12; the ten assemblies'
  items, markers and parts identical before and after. code/tools/place.py now adds a placement to a part of the same item
  and params already there (one id, one more `at`).
  test/ringcheck.mjs (2026-12-01): every ring of box copies written as numbers in any architecture asset (six or more
  round one centre at one radius, turned each its own way, not square to the axes) turned as a ring -- yaw -t at
  angle t, or -t + pi/2 -- and not the mirror +t (the threshing floor's kerb, up to 77 degrees askew). From the JSON,
  instant; 6 such rings today. In test/checks.mjs as `ring`. Better still: a `spiral`.
  test/roofcheck.mjs (2026-12-01): every numeric gable / hip / gablet roof of a village asset or dwelling over the
  `...wall...` boxes whose tops meet its foot -- none more than 5 cm out from under its plan (a roof at yaw 0: `width`
  along x, `length` along z, `overhang` beyond both). From the JSON, no build: instant. It would have caught the
  forica's roof (turned wrong, 2026-12-01: five wall boxes out). In test/checks.mjs as `roof`.
  test/spotcheck.mjs (2026-12-01): every standing spot (a `marker`, role "spot", pose "stand") of a village asset or
  dwelling ON a floor of its building by archBuilding's floorY, within 4 cm (`--tol`) -- not over one, not in one. Its
  own lessons: floorY gives no ground under a roof (a hamam's bathers at 0 see only [4.3, 4]) and no paving 6 cm thin,
  so a spot 0..8 cm up passes, as one within 0.35 of params.water (a boat's deck). Found: the fountain's second
  water-fetcher 18 cm in the air past its octagonal step's edge (r 2.45 against an apothem of 2.36), the sento's
  bather beside the tub at the tub's height. 5 s for 122 buildings.
  test/checks.mjs (2026-12-01): every node check below (link, period, finish -- with --bare village/ dwellings/
  --strict: any part those finishes leave bare fails; one run since 2026-12-01, each building assembled once, ~55 s for
  all ten where eleven took ~75 --, fauna, furnish --tables, drive, boat, door, town, spot, roof, ring, material) in its own process, a PASS/FAIL line and the seconds each; `node test/checks.mjs town door` for some.
  test/spot.mjs (2026-12-01): room for an item in a dwelling or village asset -- `node test/spot.mjs dwellings/minka
  -2.6 0.53 1.0 0.25` says `clear` or what has surface in that footprint (items built and turned; walls sampled per
  triangle, not boxed). docs/items.md, Games.
  code/tools/place.py (2026-12-01): set an item down -- `python3 code/tools/place.py dwellings/beehive-hut "mancala 1"
  items/games/board-game 1.2 0.04 0.05 1.57 --params '{"style": "mancala"}'`: the item's size from node, the footprint
  a rectangle, x and z apart, swapped by a quarter turn (a long bench is no longer a square); (it looks from 3 cm over y up to the item's height only: a stool slid under a table top is "clear" -- look at the boxes, `node test/spot.mjs <asset>`, when seating); (an `enclosure`'s thickness runs inward from its plan: a 7 x 8 rect is 6 x 7 inside at 0.5 m walls); the spot
  through test/spot.mjs (refused where it meets something, unless --force; --dry only asks), then the part added
  with the file's own indent and numbers and its id appended to `build`. (Plain python3: standard library only.)
  (tiered storeys of one size: the lower `roof: false`, no skirt; `floors` adds a stair along the longer side of the
  storey below, against the front wall when the building is wider than deep -- make it deeper than wide to run it up
  a side wall: the thermopolium, 8 x 8.5)
  test/towncheck.mjs --list (2026-12-01): what each period's town holds -- its inn, fountain, civic buildings,
  shrine and trades by name (and finish, where it is not the building's own), the homes counted, what found no ground.
  (A period's own fountain stands under its own key, `fountain-<name>`: BUILDINGS.fountain is the shared lazy
  village one, and a setter on it would keep the last town's for the next town planned in the same process.)
  code/tools/register.py (2026-12-01): add paths to assets/index.json, one line each in the file's own indent --
  `python3 code/tools/register.py architecture/village/chaguan --after architecture/village/kahvehane`, or
  `--category "Items: games"` for the end of a category; refuses a path already there or without a file.
  code/tools/newasset.py (2026-12-01): a NEW asset -- its JSON on stdin to assets/<path>.json, then register.py (same
  `--after`/`--category`; `--no-register`). Refuses a file that is there already: an uncommitted asset has no copy in git,
  and a plain json.dump over one is lost (the farms' shaduf was, and was rebuilt from the session's commands). A failed
  registration removes the file again.
  code/tools/jsonedit.py (2026-12-01): one value of a JSON file by its dotted path -- get, set, append, remove (a period's
  `without`, a `farm` swap: `periods.islamic.town.farm.sawPit set '"yakhchal"'`). Only for a file a plain json dump
  writes exactly as it is (periods.json, farms.json, ~3 in 4 assets -- tested, the file dumped back in its own indent
  and compared, before anything changes); a hand-laid-out one is refused. Refuses a duplicate append, a missing remove.
  code/tools/addrule.py (2026-12-01): a rule appended to a finish AS TEXT -- one line in the file's own style before the
  rules' closing bracket, the rest of the file as written (many finishes are laid out by hand, a rule a line, long ones
  wrapped: a json.dump over st-basil turned a one-rule change into 227 lines of diff). Last is where a rule for what
  nothing else takes belongs (the first rule that matches wins). Refuses if the text would not read back as finish+rule.
  test/itemcost.mjs (2026-12-01): a report, not a check -- every item's triangles and triangles per metre (densest
  first), then the heaviest uses (item x copies in a village asset or dwelling: a cabbage field's 224 heads, 31k). It
  found the storage jar's lugs and tie over-built (1052 -> 820 triangles; the jar stands in ~17 houses).
  test/doorcheck.mjs (2026-12-01): every village asset's and dwelling's door markers -- FAIL where a part stands 0.8 m
  inside a doorway at 1 m up (the box of each part's copy; the wall the door is cut in, whose box holds the doorway, is
  passed over). It found the stoa's middle column in its way in (now ten columns, the middle a bay) and would have
  found the school's stair behind its door.
  test/doorwalk.mjs (2026-12-24): THROUGH every door -- each marker walked along its own axis, however it is turned, against
  the wall field the game walks by; with names, any landmark's. doorcheck passes over the wall a door is cut in, so it had
  let by eight round houses whose doorway was never cut (a ring with `solid` lost its `opening`; one written out is now
  always cut), the bakehouse and the badestube (a `middle` in an even row) and the blackhouse (its marker before blind wall).
  A LOW DOOR IS DUCKED THROUGH (architecture.js lowDoors): in the way of a door under 2.3 m what begins above half its
  height -- the lintel of a yurt's 1.35 m door, a thatch's eave, a shop's curtain -- does not stop a walker; its jambs do.
  test/finishcheck.mjs (2026-12-01): every finish (assets/finishes/*.json against its `building`, world/shrines.json
  against its village asset) -- FAIL on a pattern or palette the library (patterns.js, as the game registers it) does
  not have; a count of the `parts` names no part answers to (code/js/arch/finish.js partNames), --parts to list them. The
  generated landmark finishes name parts generously (albrechtsburg lists both "x/glass" and "x glass"), the ports share
  one list over every kind of port building: the counts are to read, not to fail.
  --bare [prefix]: the reverse -- the parts each finish leaves BARE (pieces no rule took, drawn in the building's
  `stone`), by the game's own matching (finishPieces), the farm kin without a finish through the yard's. Its lessons:
  `surface: "floor"` on a rule that names a box dresses only the box's top (its 10 side triangles stay bare -- drop the
  surface where the rule names the part); `surface: "roof"` does not take a dome's faces; a nested part answers to
  its last segment, not a middle one ("brackets front" names nothing). Fixed after it (2026-12-01): EVERY trade room
  of the period workshops (town.js workshopDress: the trades' material words and wood before finishes/workshop-*,
  the inside plaster after), the drum tower's whole hall (roof, dougong, columns -- all the default stone), the inns'
  stair, railings and inside faces, the paving and soil sides, the dwellings' stair and ladder railings (pueblo,
  haveli, courtyard house, Egyptian house, stilt house). Each such change misses pregen and is computed at load:
  5-96 ms a building (haveli the most); then the thatch roofs' edges (blackhouse, minka, viking longhouse: a plain
  thatch rule under the `surface: "roof"` one) and the modern houses' slab undersides and edges (a last catch-all in
  white plaster). Every village, farm and dwelling finish now leaves nothing bare. Then the landmarks: florence (the
  dome's and vaults' backs in brick, the tribune morte's hoods in marble, the gable roofs tiled), moritzburg (its
  ceilings and a last ochre catch-all), abu simbel (the baboons' heads and the fallen crown: domes, which its `surface:
  "wall"` catch-all does not take), the pantheon's aedicula pediments. Some landmark finishes are WRITTEN by their
  generator (grep tools/ for "finishes/<name>": moritzburg.py, abu_simbel.py -- the rule goes in both, the generator
  not run), others are hand-kept (florence.py writes only the building). Left (11): mostly vault and rib backs under
  the roofs (ulm, milan, colosseum, arena, cologne, stephansdom), sultan qaboos' shaft caps, the fishermen's bastion's
  spires, the taj's iwan hoods -- for a browser look.
  test/furnishcheck.mjs (2026-11-30): the dwellings' furniture against each house's era; --region for the regional items; --tables for a laid table's cup or plate on another item. `node test/periodcheck.mjs`: every name in assets/world/periods.json (landmarks, dress, houses, trees, flowers, boat, music, farm and market swaps, furnish) against what it names.
  buildTownWall (2026-12-01): the wall ring -- towers, the stretches between, the gates and their watch -- out of
  planTown (its frame, place/key, guards, bank in; { walkIn } back). planTown 281 lines from 356; all 60 towns
  byte-identical by the snapshot.

THE PART TYPES (2026-11-30): code/js/arch/assemble.js's buildPart_ was one function of 1,470 lines, an `if (def.type === ...)`
block for each of the 46 types; each block is now a function of its own (`part_wall`, `part_dome`, `part_spiralStair`...,
each `(name, def, defs, params, P)`) and `PART_TYPES` maps a type to it -- a new type is a function and a line in the
table. buildPart_ keeps the lookup, the oval parts' turn-off and the unknown type's error. Checked: all 318
architecture assets assemble to the same bytes (geometry, instances, every field) before and after.
  The mesh's WELD (code/js/arch/build.js mesh().vert, same day): the rounded point's three integers hashed to a number and
  compared exactly, instead of a string key made on every call -- the same vertices in the same order (the 318 assets'
  bytes again), the whole assembly of them 29.7 s -> 25.3 s in node and ~270 MB less at the peak (with closeFace's edges keyed by
  number, not by string).

Refactors are checked with the deterministic sim: hashes of every herd,
the freight chain, the paths and the generators' output after a fixed
number of ticks must stay byte-identical.

## Speech (`speech.js`, standalone)

Klatt-style formant synthesis on Web Audio, independent of the engine: a
glottal sawtooth (with a mild high shelf) and white noise through a
CASCADE vocal tract -- peaking resonators F1..F3 in series that move,
F4/F5 fixed -- so formant bandwidths and relative levels come out as a
real tract makes them; a fricative path -- a highpass corner then a resonant peak,
so /s/ has nothing below 4 kHz and reads as a sibilant rather than wind
-- for noise and bursts, and a low murmur resonator for nasals. Gains
move by exponential approach, never by steps, so nothing clicks. `PHONEMES` is an IPA-keyed table rich enough
for English, German, French, Spanish and Russian together -- vowels as
formant targets (nasal vowels, diphthongs), glides and liquids (trill,
tap, uvular, English r), nasals, fricatives with their noise band,
plosives with closure/burst/aspiration and formant loci, affricates.
Consonant loci drive the formant ramps into and out of each vowel, which
is where intelligibility mostly lives: a vowel snaps out of a stop in
~20 ms (a slow sweep out of /b/ is a /w/) but eases out of a glide, and
velars (/k/, /g/) take their locus and burst from the vowel beside them
-- low by a back vowel, high by a front one. Length is real: lax vowels are short, a marked long vowel (ː) is 1.7x
a plain one, and a length mark on a consonant makes a geminate -- a held
fricative, nasal or liquid, or a long closure before a stop's release.
`LANGS[l]` gives each language its
phoneme subset, the transcription of the shared 18-word lexicon (`WORDS`),
and a prosody set -- rate, stress lengthening and pitch, final fall or
lift -- that is most of what an accent is. Intonation is a contour over the whole
utterance: each vowel glides from an onset to an offset pitch along a
line that declines across the sentence and steps up a little at every
new word, rising through stressed vowels to their accent peaks, lifting
before a comma, and shaped at the end by the mark -- a fall for a
statement, a higher peak and deeper fall for "!", a rise for "?" -- in a
slightly different key every utterance. Words join legato (a brief dip,
not a silence). `sayText("hello, beer please!", lang, at, mood)` speaks a sentence:
lexicon keys become their transcriptions, anything else is read as IPA;
`MOODS` (normal, excited, angry) scale one utterance's key, pace, stress
height, fall and loudness. `createSpeaker(ctx, { pitch,
scale, rate })` is one voice (formant scale = throat size); `say(word,
lang, at)` schedules an utterance, `renderWord` renders one offline.
`speech.html` is the test page.

What keeps the voice from sounding like a machine is measured, not
guessed (offline renders through `renderWord`, analysed for pitch
jitter, drift, harmonics-to-noise ratio, formant tracks and levels):
the pitch wanders ~1.3% slowly and jitters ~.4% cycle to cycle (the
modulators are lowpassed noise, which keeps only a few percent of its
amplitude -- the gains are scaled by that, and an unscaled version
measured .04% and sounded like a buzzer), the level shimmers a few
percent, the vibrato is faint; the breath noise is gated by the glottal
cycle so breathiness is a throat and not a hiss laid on top; every
segment's length varies a few percent; a vowel starts a little high out
of a voiceless consonant and low out of a voiced one; a stressed vowel
rises to its peak and turns down instead of sliding; and an unstressed
short vowel undershoots its target by a fifth toward its neighbours,
the way a tongue already on its way to the next sound does.

## Build targets

- **dev**: `index.html` + separate module files over any static server;
  real files and line numbers in devtools.
- **dist**: `code/build/build.py` bundles the inline module script, all local
  modules and three.js itself into `local/dist/app/bannerfield.html` — one minified,
  fully offline file. See the build script header for how.
