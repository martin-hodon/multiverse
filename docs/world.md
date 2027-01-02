# The world

## The start screen (2026-12-31)

One page of dropdowns before anything is built (`play/setup.js` `askWorld`; `index.html` hands it the lists): the AGE, its
MONUMENT, the LAND (river country, or a rock of `landscape/presets.js`), the CLIMATE that rock weathered in, the WATER
(river only, a lake, a coast). Each says "Random" until it is chosen.
- The seed is new at every start, whatever the address says; what is left random is drawn from it.
- With the age random the monuments of all ages are listed, and the one chosen brings its age. Other monuments stand in the country.
- The climate is for a land of rock; it is greyed where the land has none of its own to choose.

The answer is written into the address (`seed`, `period`, `monument`, `geology`, `climate`, `water`) with `menu=0`, so a reload
or a shared link opens the same world without asking. A `?monument=` that is not among the period's landmarks is still built first.

While it is built the LOADING SCREEN (`play/loading.js`) shows the period, the monument and how far it has come. It goes when the home and
the country within 1300 m stand, or 9 s after the home does; `play/arrival.js` chooses the first look, at the monument.

In play: key 1 opens the map ([country.md](country.md)), shift+T (or `?stats=1`) shows the frame time.

The menu is not shown:
- when the address already says (`?period=` or `?building=`);
- to the build tools: pregen's recording, `?probe=`, or any page driven headless (`navigator.webdriver`).

`?menu=1` asks whatever the address says, and `?menu=0` never asks. To choose again, open the game without an address of its own.

Every monument is in at least one period (2026-10-27: Kandariya Mahadeva came in with medieval India, Chichen Itza with
the Maya, St Basil's with old Russia -- before, they could not be chosen).

## Cultural periods (2026-10-09)

A world is set in one PERIOD, decided at startup (`?period=NAME`, else drawn from the seed by weight):
greek, roman, egyptian, chinese, indian, maya, medieval, byzantine, ottoman, islamic, russian, industrial (and `modern`, weight 0: only
when asked for). Everything with a time and
place follows it, all declared in `assets/world/periods.json`: the monuments (`landmarks`, from architecture.js
LANDMARKS), what people wear (`dress`: wardrobe styles by weight, `""` the village's own -- each style brings its
hair and jewelry), the town (`town.styles`: a medieval town style; or `town.houses`: the period's dwellings in the
street rows, at the inn and on the farms -- a row takes only those that fit its depth, and a deep one (a domus, a
siheyuan) on the main street's south side runs through the block, the south street's row leaving it a gap; `church`, `ring` (false: no town wall, towers, gates or watch -- the modern town), `inn` (the dwelling the inn is: the modern town's the shop-flats, its cafe), and on the period itself `lamps` (the door lamps' kind, nightglow.js createWallLamps: "modern" a flat wall light, else the iron lantern), `walls` [pattern, palette], `without` farm plots such as the
windmill), the fisherman's boat, the trees (flora.js species; the palm is a warm one, never in the wild mix) and the
`ground` -- `grounds` gives its colours into grass.js GRADE, whether blades grow on it (sand: none, no fringe) and how
many flowers it keeps. `?townstyle=` still forces a town style. The town also takes `farm` (a plot swapped for the period's kin:
the shaduf for the well), `inn` (a town of dwellings: its inn, a dwelling or -- 2026-12-01 -- a village asset of its own: the Roman town's `village/thermopolium`, the street bar with its L counter and sunk dolia, the lararium, rooms upstairs, dressed by finishes/thermopolium; the Japanese town's `village/chaya`, the teahouse: benches under red felt in the earth-floored front, the raised tatami room with low tables, cushions, kettle and tea bowls; the Ottoman town's `village/kahvehane`, the coffee house: the cushioned sedir round three walls, the brick coffee hearth by the door, a fountain in the middle -- an inn of its own stands in a town without dwellings too, in the eaves house's place (town.js OWN_INN); the Chinese town's `village/chaguan`, the teahouse: its front of lattice doors folded open, square tables with stools, the counter and the stove with their kettles; the Russian town's `village/traktir`, the log tavern: the great whitewashed stove, the icon shelf in the beautiful corner, the samovar on the counter, long tables and benches; and the Islamic town takes the kahvehane (Cairo's, Mecca's and Isfahan's coffee houses from the 1500s); the Greek and the Byzantine town's `village/kapeleion`, the wine shop (the Byzantine kapelion): the counter with the krater, the pithoi behind it, masonry benches, small tables with stools and kylikes; the Egyptian town's `village/beer-house`, the per-henqet: whitewashed mudbrick under a flat roof, the mud bench round three walls under mats, the beer jars along the back, the brewer's vat (built as the Egyptian house is, an enclosure, roof slab and parapet: a tiered hall always takes a pitched top). the Indian town's `village/dharamshala`, the pilgrims' rest house: a walled court through a gate, a flat-roofed verandah on posts round three sides with charpais under it, the well, its water jars and the tulsi pot in the middle. The Maya town keeps a house for its inn: no tavern of theirs is known; `trades` (2026-12-01: a town of dwellings had no trades at all -- a dwelling has no shop front; now each trade an open-fronted `village/workshop` with its room, furniture/<trade>, and sign, queued after the civic buildings into the street plots, a trade site as the shops are (lamp, the smith's hammer); the period's list, false for none (modern: its shop-flats), else smithy, pottery, bakery, weaver, carpenter; the Maya without the smithy and bakery, Japan with the cooper for the bakery; periodcheck: each trade a `trade <t>` of the workshop); `bank` (2026-12-01: a building of the period's own on the town's river bank, 44 m west of the bridge as the fisherman's hut stands 53 m east -- the Indian town's `village/ghat`: a paved terrace, nine broad steps down into the water with its bathers, the chhatri, the cremation platform and pyre; the Egyptian town's `village/shaduf-bank`: a mud platform to the water's edge, the farms' sweep (items/tools/shaduf) turned with its bucket out over the river, a channel, the lifter; the Islamic and Ottoman towns' `village/tannery` (the dyers' and tanners' yard, as Fez's: fifteen round pits in three rows of colour -- items/tools/dye-vat, a row per seed -- a drain to the river, hides drying on a rack, the dyers; their noria stays the `mill`); the medieval town's `village/river-crane` (a quay on its stone wall with the harbour's treadwheel crane -- components/treadwheel-crane, turned to the water, F 2.21: its jib 3.8 m out past the bank, the hook 0.9 m over the river; finished as the Hanse port's crane; barrels, crates, sacks, the craneman and porters); the industrial town's `village/lavoir` (the wash-house: its floor sunk to the water at -1.9 behind a retaining wall, a `flight` of ten 20 cm steps down its east side (a walked stair, not boxes: the villagers' path and the climb check), washing stones, a tiled gable on four posts, tubs, the washerwomen); a bank asset's own z -3.5 is the bank line, and it gives the river's level as params `water` (test/periodcheck.mjs refuses one without); the ground under it not levelled, a site's `level: false`, index.html; town.js OWN_KEYS); `cemetery` (2026-12-01: a walled burial ground outside the south gate, beside the road out, its gate to the road -- village/cemetery, the graves in rows each side of a path, items/graves/grave in the period's styles: Greece steles; Rome altar tombs and steles sharing the rows; the Ottoman and Islamic towns turbaned headstones; Japan haka; China mounds with their tablets; a churched town keeps its churchyard; Egypt's, India's and the Maya's dead lie elsewhere -- the desert, the burning ghat, under the house -- so none); `workshop` (their look: finishes/workshop-<look> -- timber for Japan, grey brick for China, logs for Russia, mud for Egypt, thatch for the Maya -- else the whitewash and terracotta of finishes/workshop; town.js workshopFinish); `fountain` (2026-12-01: the square's, a village asset of its own in the village fountain's place, on the same 8 x 8 paving with its water, buckets, fetching spots and the bard's pitch -- `village/lacus`, the Roman street fountain with its spouting face, for Rome and Greece; `village/cesme`, the free-standing marble wall fountain, for the Ottoman and Islamic towns; `village/roofed-well` for Japan, China and Russia; `village/well-platform`, the raised well with its pulley pillars, for India, Egypt and the Maya; town.js OWN_KEYS / ownAsset serve `inn` and `fountain` alike, and periodcheck checks each one's asset, finish and era); town.js innDef, periodcheck: asset, era and finish), `fences` (the farmyards' fence styles, one drawn a yard -- 2026-12-01 `bamboo`, the yotsume-gaki of posts, three rails and open canes, in China and Japan; else town.js FENCE_STYLES by the town's building kind; bamboo keeps the rails' footprint, so a yard's site is the same), `market` (a stall's ware swapped: spices for cheese; 2026-12-01 the ware `oil` -- amphorae, a bowl of olives, oil jugs -- for eggs in the Greek and Roman towns, cloth for cheese in the Greek) and the period `music` ({ bard, fire }:
its musicians' instruments) -- 2026-11-30. `churchTop` forces the village church's top (Russia: the onion -- its church, and so its wayside golubets, came back with it); `shrine` names a church-less period's own place of worship (below).

The three periods of 2026-10-27, each with its own dress (wardrobe style, hair, jewelry) and dwellings:
- `indian` (Medieval India: the Kandariya Mahadeva temple, the Taj Mahal): saris over cholis, dhotis, turbans; the
  town of havelis (two storeys round a court, carved jharokhas over the lane) and thatched village huts, red
  sandstone walls; no windmill or pigs; palms on dry ground.
- `maya` (the Maya: Chichen Itza): huipils over wrap skirts, loincloths, ear spools; long thatched houses (na) with
  rounded ends on stone platforms; no windmill, pigs, horses or northern crops; dugouts; palms and oaks.
- `russian` (old Russia: St Basil's, St Isaac's): sarafans and kokoshniks, belted shirts, kaftans, fur hats, the
  cross on a cord; log izbas with carved window frames and a stove's chimney, a brick town wall; birch, spruce, pine.

The `modern` period (2026-11-24, Modern Europe; `?period=modern` only -- weight 0, never drawn by the seed): the
modern wardrobe (jeans, suits, hoodies), the Eiffel Tower, the Berliner Dom, Westminster, the US Capitol, Sacre-Coeur
and Park Guell, `"vehicles": true` for the traffic, and a town of three dwellings (code/tools/archgen/modern.py):
- `modern-house` (11.6 x 9 m, two storeys under a slate gable, render below and larch above, a carport): the hall with
  one straight flight up its east side, the living room (sofa facing the television across a coffee table, an
  armchair, a floor lamp, bookshelves), the kitchen-diner (fridge-freezer, fitted run, cooker along one wall, a table
  for six), a WC with the washing machine; upstairs three bedrooms (bed head to a wall, wardrobe on another) and the
  bathroom round a landing with a balustraded void.
- `townhouse` (5.8 x 10 m, three storeys of brick, flat roof behind a parapet, no windows in its party walls): a
  dog-leg stair up the west side; kitchen-diner and study on the ground floor, the living room and a bedroom on the
  first, two bedrooms and the bathroom on the second.
- `bungalow` (one storey on an L, flat overhanging roofs, the wing clad in larch): a corridor behind the front, two
  bedrooms and the bathroom off it, the kitchen-diner opening wide into the living room in the wing.
- `flats` (2026-11-25; 12.4 x 11 m, three storeys of white render under a flat roof with a parapet): a walk-up, the
  stair hall in the middle with a dog-leg stair turning on a half landing at the back, so each floor's two flat doors
  open off the front landing where the stair arrives; six flats, each a living room to the street, the fitted
  kitchen behind it through a wide opening (its table for four), a bedroom and the bathroom at the back.
- `shop-flats` (2026-11-25): the same block with shops on the ground floor -- a cafe to the west (its counter with an
  espresso machine and cakes, round tables with a chair either side as many as fit, nearest the window first) and a
  corner shop to the east (its counter with the till, stocked shelving round the walls), each its own street door
  beside a broad window under a fascia, a store room of shelving and a WC behind; the first floor's beds are slept in.
Windows are glazed in the openings (no shutter markers, so no lit windows at night); villagers sleep in the beds whose
door lies on the straight walk from the stair (two a house), the rest are furniture.

### The outskirts (outskirts.js, 2026-12-30)

`town.outskirts` in periods.json names a period's own sites in the open land: village/<name>, written by `code/tools/archgen/outskirts.py`
(the railway, the bus station, the building site; the coach yard, the ploughland, the flea market). `placeOutskirts` lays each, the largest first, once the
town, the monument and the mine stand: as near the town as it goes, on dry ground as level as can be had (`LAY`: the fall it takes grows
with its length), on a flat zone of its own. The game's sites all have their origin at height 0, so a site's parts stand on its `lift` parameter, the height of
its land (the mine writes its heights into its definition the same way). What finds no room is left out, and the log says so. `?outskirts=0` does without.
`town.land` is the least radius of a period's world (modern 470, industrial 340); past about 500 the river map finds no window and the old plain ground serves.

### The roadstead (roadstead.js, 2026-12-30)

One giant ship at anchor off a sea shore: `giants` in ships.json (the container ship, the ocean steamer, the submarines), those a culture's `roads` names.

### Deep time's trees

`deepTrees` in fauna.json: a world with a deep-time beast grows lepidodendron, archaeopteris and calamites.

## The grown map (2026-09-28)

By default the land is GROWN at load (`mapgen.js`): the terrain lab (`terrain_lab.js`, docs/terrain_lab.md) runs its
"river country" preset -- 2.6 km at 20 m cells, a big river (10 m³/s) coming in from beyond the region and cutting
down through a layer cake with a basalt sill in it as the land rises, its side streams, its falls -- for 150,000
years on the renderer's own GPU device, and the world is a window cut out of it. `?map=0` keeps the old world below
(the sines, the lake, three landmarks); `?trees=0` scenes have no room for a map and keep it too; `?mapyears=`
grows a shorter history (the headless checks: a software GPU takes minutes).

- **The window**: the world's size (2 x groundR and a margin), along the big river where its banks, the herd's
  meadow and the facade line are gentlest, turned so the river runs east (+x) about `extent + 120` south of the
  middle -- where the old river ran -- so the town, the landing, the mill and the barge still find a river running
  east along `z = riverZ(x)`. The big river (and each side stream) is found as water finds its way: from where it
  comes in, on each time to the lowest cell beside those reached -- filling a hollow until it spills -- to the
  preset's outlet (a stream: to one already drawn, or the edge). (2026-10-23: it followed the lab's discharge
  before, and three of the four cached lands lost their river in a hollow the lab's last fill had left in its bed --
  the lab's water stops there too -- so their worlds fell back to the old ground.)
- **Settling** eases land TOWARDS the town's height, never past it (2027-01-01, mapgen.js `eased`), and a channel's bed
  does not go down with it (`sunk`): a town 37 m over its river had a trench that deep under its bridge, and dry pits.
- **Brooks and the town** (2027-01-01): a town's place costs more where a brook crosses it; a brook that still would
  cross the town, its farms or the monument is led round them to the river (`LED` m off; `course`'s `closed` cells).
  Its channel used to be cut through the streets (modern, seed 5: the church in a ditch 16 m deep).
- **The ground**: the lab's, bicubic onto a 2 m grid with a little detail, then SETTLED -- the land shifted so the
  river stands at the old -2.2 m at the bridge, and eased (a smooth warp ~110 m wide) so the town, its farms, the
  meadow and the monument's stretch stand at 0. Everything built is laid out on 0 and stays there; the land round it
  rises and falls. Plots are levelled toward 0 as before, but never under water (`wet`).
- **The water has no one level any more.** Every channel -- the big river and each side stream with water enough
  (a brook, 0.016 m³/s) -- is carved at ITS OWN level, falling downstream, never rising: the bed under it, a low bank
  raised above it where the land is lower. The lakes the lab held keep their levels, the moats the old one. The
  water is one mesh over the wet samples of the grid, each vertex at its water's height (and a ring round it, sunk
  under the banks, so the shore is where the land rises through it); `river` on it says how much flows (the waves
  slide downstream there), `fall` how steep it is (white water down a fall). The grass's mask reads the same
  surface as a texture (grass.js `WATER_LEVEL`). `waterY(x, z)` (ground.js) is the surface anywhere (-Infinity:
  dry) and `riverLevel(x)` the river's: swimmers, fish, birds, the barge, the rowing boat, arrows, a struck
  animal, the swimming player and the underwater view all ask them. The reflection's plane follows the river's
  level under the camera.
- **Fountain pools, looked at again** (2026-12-03). A pool's rings now spread from where its water lands (`poolRingsAt`
  moves the pool's uv to the nearest jet's landing point, 0.45 m of slack: the lacus's spout lands at its very edge),
  die away outward and are broken by a light wind chop, instead of one target of perfect circles in every basin's
  middle. A jet rising out of its pool's middle opens at the top into a small umbrella of falling spray (the splash
  material, flipped). Geometry already there, no new buffers.
  The same review found asset errors, fixed with code/tools/jsonedit.py: the FOUNTAIN HOUSE's water lay 5 cm inside its
  solid marble basin (and covered 1.4 of its 6 m), its three spouts ran nothing, and a wooden door leaf hung in its
  open colonnade -- now a brimming basin, three jets, `panel: 0`; the same doorway-without-a-door for the MANDAPA's
  open pillared hall and the TOWN HALL's market arcade. The CESME, MADRASA, NORIA and SENTO had their water sheets
  5 cm under a solid box's top too (raised to brim it); the cesme's sheet also lay across its trough, `r` and `h`
  swapped (a sheet's `r` is its half width along x, `h` along z). Basins are SOLID boxes: water goes on top.
- **Water under buildings** (2026-12-03). A building's footprint cuts the water away (a cellar below the water level
  stays dry) only over land now: where `wdepth` says real water stands over the ground, the cut fades out. And the
  sea's own depth (sea.js `openWaterAttributes`) is measured to the game's ground (`groundH`), not the map's raw
  land: a dredged berth under a quay read as a beach and took the shallows' sandy look, a pale slab along the quay.
  Deep water closes up from 0.8 m (shut by 3.5).
- **Cascades without shards** (2026-12-03). On rough land (`?geology=canyon&climate=alpine`) a steep brook came down
  as a staircase of white shards with ground between. Three causes, three fixes: (1) a stream's stretches overlap, and
  a sample kept the first (upstream, higher) stretch's level over the bed the next one cut. Each sample now takes its
  level and bed from its *nearest* stretch (mapgen.js `sNear`/`sOwn`/`wOwn`). (2) The big river's level was read at each
  sample's own x, so across a slanted fall the samples side by side stood metres apart. It is now read at the sample's
  foot on the centre line, so the river is level across. (3) The sheet's dry rim took the highest of its eight
  neighbours' levels (often the diagonal one upstream). It now averages its wet side neighbours (index.html `mapWater`;
  `?rimlevel=max`: as it was). Wall counts (fallscan) on canyon/alpine: 426/381 → 285/241. Tried and dropped: pulling a
  sample's water down where it stands far over its ground beside lower water. That took fins off a karst pool's cliff
  but broke the canyon's main fall into blocks: its curtain stands as high over its bed.
  Those fins were in fact a **lake's** shore: its level came from `sW.lin`, blending the lake's surface with the dry
  cells' ground round it, so the shore's samples stood 5-12 m over the lake. The level now comes from the lake's own
  lab cells only (mapgen.js `lakeLevel`): one level to its edge, the cliff rising through it. Karst/tropical walls
  441/154 → 150/110. (`__dbg.map`: the grown map, for probes.)
  Two more for still water's edge: the lake spreads up to four samples on over land lower than its surface (it had
  ended short of its own shore, which stood dry in grid steps): wet-dry walls 110 → 11. And the SHORELINE: beside still
  water (its wet neighbours within 0.3 m of one level) a dry rim vertex is drawn in along the line to its wet
  neighbours, to where the ground rises through the water (bisection on `groundH`). The sheet ends on the shore's own
  contour, as a road's edge does, instead of 2 m steps sunk under the bank (`?shore=grid`: as it was). Falls and
  cascades keep the sunk rim.
  And the big river's banks are kept from the side streams' carving (mapgen.js `rivLv`): a stream's gorge cut its low
  banks into the river's, leaving the river on a ledge over the hole. Within the river's reach the ground now stays at
  least at the river's level less 0.3 m (`?bankkeep=0`: as it was). Canyon wet-dry walls 240 → 79. Left
  as it is: one pit beside the canyon's main fall belongs to the landscape scene itself, and its rim stays a faded slab.
- **Backwater** (2026-12-03, mapgen.js). A side stream that had cut its gorge down to the river's bed met the river
  metres below the river's surface: a wall of water stood at the mouth, and the drop between them was taken for a
  waterfall. A stream's *water* is now held up to the water it runs into, over its whole carved bed (`bwOwn`), each
  cell at the level of the nearest water (a breadth-first spread from the river's edge, so it follows the river's own
  slope along the mouth); the land is carved as before. Deep water (over 1.5 m) also closes up and darkens a little,
  so a gorge's walls no longer show through it as pale slabs. Left: a building footprint over water (quay, mill)
  cuts the water away (`GROUND_HOLES`), so its pit shows.
- **The soft shore** (2026-12-03). The water's edge was where its 2 m sheet went under the bank: saw teeth along every
  stream, and pale striped strips before them, because the sunk rim vertices counted as a *fall* against their wet
  neighbours. Each vertex now carries `wdepth` (water over ground) and the sheet thins out over its last ~0.4 m along
  a smooth line, with a faint lapping tint; falls are measured between wet cells only, so only a real step breaks
  white. One float a vertex. `?shore=0` turns the fade off.
- **Water without gaps** (2026-12-02). Three things broke a grown map's water into pieces, worst in a landscape's
  canyons: (1) a stream traced on to the big river's centre line ran ALONG its bank at its own level, and beside a
  river falling away from it the two levels made a row of thin curtains -- a stream now ends where it first comes
  into the river's band (riverness > .3; a canyon world's 118 "streams" were mostly these, 2 are real); (2) a
  brook 1.2 m wide crossing the 2 m samples on a slant left a wet sample only here and there -- a stream is never
  narrower than 1.5 m now (`res * .75` a side); (3) the ring round the water took its wet neighbour's level even
  where the land fell away below it (beside a fall), hanging a slab with stair-step edges -- a ring vertex is
  kept under the ground, deeper the steeper it is (inside the land's rim only). Banks on the flat are as before.
  The WHITE WATER follows the drop: the sheet carries `flow` (its downhill, per vertex) and the froth is ribbons
  along it, each lane its own width and speed, two widths of them, the churned green-blue between, melted into
  one froth far off (fwidth) instead of a zigzag flicker. FOUNTAINS (index.html `jetGeometry`, `splashMat`): a
  spout's jet arcs out along a parabola toward the middle of the pool it falls into (a cylinder of 10 rings, sheared;
  thrown at most .3 m, a jet over the pool's centre stays upright), and where it lands a SPLASH CROWN -- a short open
  cone of churned white, flickering on the jets' clock.
- **The town** goes where both banks are flattest and the river quiet (falling 2.5 m at most past it, the banks
  about 2.2 m over the water: a terrace over a gorge would be cut down to it): the bridge there, the town south of
  it, the farms and the mill north and 95 m down. And the river runs PAST it (2026-10-23): along the town and the farms
  it bends no more than `SWING` (6 m) north or south of where it passes the bridge -- the town is laid out as though it
  ran straight on, and a grown river's bend into it stood a gatehouse or a house over the channel, its plot unlevelled.
- **ONE landmark, the monument**, on the facade line where it is flattest; the highway along it reaches the
  meadow's path at x = 0 wherever it stands.

The lab is deterministic on one machine (every pass reads one state and writes another), so a seed grows the same
land every time there. Different GPUs may round differently, so peers of one session on different hardware can
grow different maps -- a shared session would have to send the host's.

## Open water: the sea, the big lake (2026-11-03)

A world may have, besides its river, OPEN WATER far bigger than the river's lake (`sea.js`, the look in
`seawater.js`): a **sea coast** the river runs out into, or a **big lake** the river runs through. `?water=sea|lake|none`;
unasked, the seed draws it on its own stream (`openWaterKind`: a sixth of the worlds a sea, a sixth a lake, the rest the
river alone -- the world's other draws are unchanged). The start menu asks it after the land ("Choose the water": the
river alone, a big lake, a sea coast, as it falls). Both the grown map and a landscape (`?geology=`) take it; the
old world (`?map=0`) has none.

- **Planned first** (`openWaterPlan`): the water lies east of the town, downstream -- a sea's coast crossing the
  river 0.3-0.5 R east of the middle, turned up to ~±30° and wandering in bays and headlands (its biggest bay south of
  the mouth, where the town is); a lake 1.25-1.6 times as long across as along the river, most of it north of it, as
  big as fits inside the world (moved, then shrunk). mapgen.js's site search is handed `keep(rect)` (shapeMap/growMap/
  landscapeMap `keep`): the town, its farms and the monument stand `MARGIN` (60 m) clear of the water, and a town site
  nearer the shore is preferred (`keep.cost`). With no open water `keep` is null and the search is what it was.
  The monument's façade (`facade`, its width) is guarded from the start where it can stand; the plan is then bound
  (`P.bind`) to the river's actual line: a sea's coast turned (tilt candidates) and pushed east in 6 m steps until the
  town, farms and monument are clear (least push wins), a lake moved and shrunk until it fits and the river crosses it.
- **Shaped** (`addOpenWater`, on the shaped map, before anything is built): the water's level is the river's where
  it comes in; the bed falls away from the shore (to 22 m in a sea, 13 m in a lake); the land along it is SHORE by
  what it is and how high it stands -- a BEACH (sand rising 1.5 m to a berm over 20-30 m, a low dune ridge behind, the
  bed shelving 1:22), a ROCKY shore (ledges and boulders, the bed 1:4.5), a CLIFF (the land cut off sheer, 5-20 m,
  deep water at its foot). Which: the geology's bias, the land's height behind it as far as the rock is HARD
  (`SHORE_ROCK.hard`: a grown map's soft beds 0 -- never cliffs, beaches and rocky banks; sandstone, granite, basalt,
  limestone 0.8-1), bays to beaches and headlands to rock, the river's mouth soft. High land behind a beach or a rocky
  shore rises from it as a BANK at ~15-22° (no wall: a lake sits in a bowl of slopes, not a quarry).
  A sea's river widens over its last 90 m into an ESTUARY; past its mouth `riverLevel` is the sea's (a lake's: the
  lake's across it). Nothing is changed more than 58 m inland -- up to ~110 m where a bank must climb high land, but
  never inside the town's, farms', monument's rectangles. The map's own grids say so -- ground, water, wet, sd,
  riverness, and a `surface` (sand, wet sand at the waterline, rock, the bed: bare, no lawn) -- so the terrain, the
  water sheet, the grass's mask, `waterY` and `waterSD` follow with no change of their own.
- **Drawn** in the river's water family: the same reflection, Fresnel and glitter, plus (only on such a world: a
  river-only world's water draws exactly as before) depth colour (the bed through the shallows,
  turquoise over a sea's sand, brown-green in a lake, deepening to blue and opaque where deep), a swell rolling
  onshore (a sea's crests ~14 m apart, a lake's chop ~6 m), its OWN chop instead of the river's ripples (four trains at
  odd angles and lengths over a slowly warped plane, the short ones fading with distance, wide wind patches -- no
  tiling seen from afar; the glitter, waterShade's `gp`, read off the same warped plane turned 35°), and foam -- the
  swash at the waterline, surf bands over the last metre of depth, only where the shore shelves (`surf`: none at a
  cliff's foot). The water sheet carries `open`, `depth` and `surf` attributes for it; a sea's water goes on past the
  map's edge to the horizon (`farSea`). The willows of the river's banks, the scattered trees and bushes, the forest
  and the wandering animals (`COUNTRY.inside`) keep out of it (`waterSD`, only when `SEA`).

**The API** (`window.__sea`, `__dbg.sea`; in index.html `SEA`; pure JS, works in node on a shaped map:
`addOpenWater(M, openWaterPlan(kind, seed, { radius, riverZ, meadow, facade }))`, then `seaAPI(M, { groundH, roads })`). Game
frame: x east, z SOUTH, y up, metres. `null` on a river-only world.

- `kind` "sea" | "lake"; `level` the water's surface y; `rock` the shore's geology; `mouth` {x, z, hw} (a sea's river
  mouth), `inlet` / `outlet` {x, z} (a lake's), `center` [x, z] (a lake's), `swell` [x, z] the direction the swell runs.
- `isOpenWater(x, z)` -> bool (the sea's or the lake's water; not the river or a stream; a sea's past the map edge too).
- `depth(x, z)` -> metres of water there (any water; 0 on dry land). `waterAt(x, z)` -> the surface y or -Infinity.
- `shore` { pts, closed, length }: the waterline as a polyline, ordered, a point every ~4 m inside the world (a lake's
  all round, `closed`); each point { x, z, nx, nz (unit normal INTO the water), u (arc length, m), type ("beach" |
  "rocky" | "cliff" | "mouth"), landY (ground 12 m inland, over the level), d20 (depth 20 m out) }.
- `harbourSite(town, { length = 100, draught = 3, roads, avoid })` -> the best `length` m of shore near `town` ([x, z]
  or {x, z}) for a port: sheltered (rays from 40 m out that meet land), deep enough close in, low gentle dry land
  behind it, no cliff, not the river's mouth itself, clear of `avoid` (default the town's, farms', meadow's and
  monument's rectangles, `MAP.areas`), near the town and the roads (default the planned road surfaces). Returns
  { points [[x, z]...], normals [[nx, nz]...], mid [x, z], normal [nx, nz] (into the water), tangent [tx, tz],
  heading (rotation.y that turns a component's local +z to face the water: atan2(nx, nz)), length, level,
  depth { at10, at20, at40 } (m, out from mid), landY (ground y 12 m inland), shelter 0..1 (0.5 a straight coast, 1
  enclosed), slope, type, score (lower better), dist (to town), road (m to the nearest road), lane { name, at [x, z] }
  (the nearest lane point) } or null.
- `route(a, b, { minDepth = 2.5, clear = 12 })` -> [[x, z], ...] from a to b over open water at least minDepth deep and
  clear m off the shore (A* on an 8 m lattice, pulled straight), or null. `lanes` [{ name, pts [[x, z]...], closed,
  entries }]: the sailing lane over deep water (6 m+, 35 m off shore) -- a sea's along the coast from the world's edge
  to the world's edge (`entries`: where it leaves the world, ships come and go over the horizon), a lake's a loop.
  `entries` also on the API itself.
- `planeY(x, z, riverLevel)`: the reflection plane's height for a camera there; `roads` (settable): harbourSite's
  default roads. `why` { tried, outside, built }: harbourSite's last search (windows tried, out of the world, on built
  ground) -- for when it returns null.

Checked in node on the two cached grown seeds and on landscape seeds (scratch `sea/t1.mjs`): harbourSite returns a
~90-115 m stretch 185-350 m from the town's middle (the round world's edge rules out the coast beside a town in its
south-east), 3.4-7 m deep 40 m out, its land 0.5-4 m over the water, in ~15 ms; `addOpenWater` costs 150-290 ms at load.

## The open water's giants (sealife.js, 2026-11-06)

A sea gets two HUMPBACK whales (14 m) and a pod of three bull ORCAS (7 m) far offshore, and a PLESIOSAUR (3.3 m); a big
lake gets the plesiosaur alone (a Loch Ness wink). Their bodies are the sculpted assets/creatures/sea/{humpback,orca,
plesiosaurus}.json (species.js `makeHumpback`/`makeOrca`/`makePlesiosaurus`) in a composite herd of their own. They are
not wanderers: each swims a LOOP of its own (an ellipse with a wobble, `SEALIFE` axes: a whale's 78 x 40 m, the pod's 66 x
34, a plesiosaur's 40 x 22 in a sea and 24 x 14 in a lake), and where it is, how deep and how tipped is a pure function of
the shared clock (simTick x TICK) -- every peer sees the same blow. `findLoop` tries centres on a 20 m grid, nearest
the world's middle first (a lake's: its centre), and keeps a loop only if every 4th point and a body's margin either
side of it are `isOpenWater` (so never the river's channel) and at least `need` deep (the deepest any part of the body
goes in its cycle, plus a metre: a whale 21 m with its fluke-up dive, else 14 m and no fluke dive; an orca 10; a
plesiosaur 5), 80 m from the mouth, clear of the ships' lanes (40 / 35 / 12 m) and of the loops taken before it (a
small lake's plesiosaur: a loop 0.7 the size, under the boats' round if it must; a shallow lake's: 0.55 the size,
3.8 m deep); none found, that animal is left out.
- HUMPBACK (a 110 s cycle, its speed 1.9 m/s): a cruise 9 m down, up to the surface for three breaths -- the BLOW at each:
  a bushy spout ~4-5 m high, narrow at the blowholes and opening into a V / balloon that drifts downwind and fades over
  ~3 s (breath.js puffs released up the column), and a ring. At a breath the whale rises to 0.9 m under with its nose
  tipped up 0.2 rad, so only the head's top with the blowholes and a little of the back break the water; between
  breaths it sinks to 1.75 m, all of it under; then down again; every third dive FLUKES-UP where the water is deep enough (tipped ~65° nose down, the
  stock and flukes lifted clear and sliding in, a ring where they go). Flukes stroke up and down (the tail bones pitch).
- ORCAS (60 s, 3 m/s): one ahead and two staggered behind on one loop, cruising 4 m down, then a run of three shallow arcs
  at the surface, the bull's 1.5 m fin breaking the water at each crest with a short puff (the whale's spout, small: ~1.3 m).
- PLESIOSAUR (75 s, 1.3 m/s): ~2.6 m down, flying on four flippers (fore and hind flapping out of phase, feathering);
  once a cycle it rises head-up until its head and the top of its neck break the surface, holds, and sinks back.
- MANTAS (2026-11-07; a sea only, two; assets/creatures/sea/ray.json's "manta (reef manta)" variant, 3.4 m across):
  loops of their own offshore like the orcas' (44 x 24 m, 1.1 m/s, 7 m of water, 25 m off the lanes), a 70 s cycle:
  gliding ~3.5 m down, then up to cruise a metre under -- no shallower: the asset's wing wave lifts a tip ~0.7 m, and a
  black tip out of the water reads as a shark's fin -- and down again. Banked into the turns (less near the top),
  pitched with the climb, the wings' slow wave.
- STINGRAYS (2026-11-07; a sea only, one or two; the ray's coats by seed, so a dark or a sandy one): a small loop
  (9 x 4.5 m) 9-17 m off a beach where the water is 1.1-5 m deep (`findShallow`), a hand's breadth over the sand.
- CRABS (2026-11-07; a sea only, two groups of 3-4 on beaches; coats edible, green shore crab, red-orange): `crabBeaches`
  picks beach shore points (clear of the mouth, 50 m from the port, the sites, the stands; dry low ground 0.7-2.2 m up
  the sand), nearest the town first, 30 m apart. Each crab WALKS SIDEWAYS (rotY faces it to the water, so its +x runs
  along the shore) every 11 s to a new spot a few metres along the shore and up or down the wet sand, set on the
  ground (`ground`). Not on a lake: the edible and shore crabs are marine.
- NARWHALS (2026-11-07; a sea only; assets/creatures/sea/narwhal.json, species.js `makeNarwhal` and its variants): in a
  COLD sea (`climate` "alpine", the coldest a landscape has) a pod of four -- a tusked bull, a cow, her calf (1.6 m) at
  her side and an old pale bull; where it is temperate (or the river country) a fifth of the worlds get a pair (a bull
  and a cow); none in an arid, tropical or mediterranean sea. One loop (54 x 28 m, 1.6 m/s, 9 m of water -- the tusk's
  point tipped down on a dive -- 30 m off the lanes), laid last and on a random stream of its own, so the other animals'
  loops are as they were. A 52 s cycle: cruising 3.5 m down, then up to 1.6 m and two slow arcs cresting at 39 and 45 s
  (the root 0.3 m under: the back awash, the bull's tusk lifting clear as the head comes up), a small puff and a ring at
  each; pitched with the climb, the flukes beating up and down.
`createSeaLife(scene, { SEA, seed, ring, ground, blocked, harbour, climate })` (null with no open water; `update(T, t)` each frame; `list`, `callers` for
calls.js -- the whale's song, the orcas' whistles and pulsed calls; `__dbg.seaLife`). The console says where each swims
("sealife: ...").

## Seals and walruses on the shore (haulout.js, 2026-11-06)

HAUL-OUTS: groups of seals lying out on the shore of a sea or a big lake, and on a cold sea a herd of walruses. The
bodies are the sculpted assets/creatures/sea/{seal,walrus}.json (species.js `makeSeal({ seed | coat })`, `makeWalrus`)
in a composite herd of their own (`HAULOUT` in haulout.js holds the numbers).

- WHO: a sea gets two groups of 4-7 seals, a lake one group of 3-4 (freshwater seals, as in Lake Iliamna or Saimaa).
  Seven in ten sea groups are HARBOUR SEALS (the asset's coats 0-3: silver grey, dark, brown); the rest are GREY SEALS
  (coats 4 and 5: a dark bull at 1.25x and pale cows at 1.1x). WALRUSES are Arctic, so they go by the world's climate
  (`MAP.climate`): an "alpine" landscape (1 °C, the coldest there is) gets a herd of 3-5 on the sea's shore; a temperate
  one, or the river country, gets one lone VAGRANT 35% of the time (walruses have wandered to Ireland, Wales, the
  Netherlands and Spain); arid, tropical and mediterranean worlds and every lake get none. `?walrus=N` puts N there
  whatever the climate.
- WHERE: a stretch of shore (`SEA.shore` points, ±12 m of it) of the right kind -- seals beach first, then low rock;
  walruses rock first, then beach; never a cliff or the river's mouth -- whose strip inland is dry from 2 m up, gentle
  (no step over 0.45 m in a metre) and free of the town's sites, the port and its quays (`inSites`), trees, props and
  claimed paths (`clearOfStands`), with water 0.8 m deep 8 m out and 1.6 m deep 18 m out. Kept 70 m from the port's
  shore and 60 m from the river's mouth; groups 70 m apart, the walruses (the rarer) choosing first. A stretch none of a
  group could swim off (no loop out and back through open water a metre deep) is passed over for the next. Each animal gets a SPOT 2-5 m up the shore (a walrus
  2.5-5.5 m), a body or two from the next, lying FACING THE WATER give or take 45° (it hauls out where it can slip off).
  Not on the quays: the port is busy with ships, freight and dock hands all day, and a seal on the quay would lie in
  their way.
- WHEN: a pure function of the shared clock, like the sea's giants. Each animal has its own cycle (a seal 3.5-5.5 min,
  a walrus 5-7.5 min). In a share of the cycles (`goes`, drawn per cycle: half a seal's, 40% a walrus's) it goes in:
  it turns toward the water and GALUMPHS down (a seal humps along on its belly at 0.45 m/s -- its back arching as the
  hindquarters are drawn in, then the chest thrown forward; its hind flippers cannot turn under it, so they stay up off
  the ground. A walrus WALKS at 0.24 m/s on all four flippers, the hind ones turned forward under the pelvis, rolling
  from side to side), a ring where it reaches the water; then SWIMS a smooth loop out from the shore (12-26 m out for a
  seal, as far as the water is open and a metre deep), the hind flippers sweeping side to side (a seal's 1.2 a second, a
  walrus's 0.7), with two dives as deep as the water allows; at the loop's far end it BOTTLES -- floats upright, its
  head out and bent level, looking about -- for 7-14 s (a walrus 12-24 s); swims back and hauls out to its spot,
  turning round there over 6 s to face the water again. The rest of the time it lies: the head up, now and then
  looking about; a seal now and then in the "banana" (the head and the hind flippers raised together); a walrus now
  and then laying its head down. Lying, it is tipped to the ground under it.
- THE POSES are `an.pose` per bone (skeleton.js writeAnimal's held rotations: neck, head, hips, tail, the four
  flippers) -- the assets themselves are drawn level, a seal as it swims, a walrus lying with its fore flippers under
  it.
- VOICES (calls.js): every other seal moans (long, wavering, nasal), barks hoarsely twice or growls; a walrus bull
  bellows or grunts, and a second walrus (if there is one) rings its "bell" -- a run of struck pure tones.

`createHaulout(scene, { SEA, ground, blocked, harbour, climate, seed, ring, force })` (null with no open water or no
place; `update(T, t)`; `list`, `groups`, `callers`; debug `hold`, `shift`, `peek(i, T)`, `next(i, state)`;
`__dbg.haulout`). The console says where ("haulout: 6 harbour seals on the beach at x, z; ...").

## Pteranodons over the water (pterosaurs.js, 2026-11-06)

Two or three PTERANODONS (6 m across: assets/creatures/dinosaurs/pteranodon.json, species.js `makePteranodon`) soar
over the open water -- the sea or the big lake (sea.js `isOpenWater`), else the small lake (ground.js `lakeSD`), else
(two of them, higher) over the country round the town -- in a composite herd of their own, always in the flight pose
(skeleton.js `an.fly` 1). Not wanderers: where each one is is a pure function of the shared clock (simTick x TICK), as
the whales' is. `PTERO`:
- CIRCLING: round a centre at its own radius (26-46 m) and speed (8-10.5 m/s), one way round, banked into the turn as its
  speed and the turn's rate want (`roll`: atan(v w / g)) and pitched with its climb. Its centres are its ANCHORS, found
  once on a 16 m grid nearest the town first: up to three within 260 m of each other where the whole circle (and 10 m)
  lies over open water, 70 m from another's. Each CYCLE (80-120 s, its own) a hash of the cycle picks the anchor, and
  the centre glides there (6 m/s), so it drifts as a soaring bird does on the wind.
- HEIGHT: 16-34 m over the water (34-48 over the land), swelling slowly (two sines, 5 and 3 m) -- and never under the
  FLOOR: the ground plus 26 m (trees and roofs are not in groundH), or the water plus 1.4 m where there is water over
  it, sampled along its path every 0.5 s of the clock from 6 s behind to 6 s ahead (under both wingtips too, 3.1 m
  either side), less 2.6 m for every second away -- so it rises smoothly to a coast or a hill before it reaches it.
  Each sample is memoised: one new one a step.
- SWOOP: in half the cycles, once the centre has settled, the root dips over 18 s to 1.9 m above the water and up
  again -- only where the water lies under the whole stretch (from 4 s before to 6 s after, and the floor's 6 s look
  beyond) and 30 m from the ships' lanes; then six hard beats on the climb away.
- BEATS: bursts of 0-5 beats (1.35 a second) every 13 s (`flaps`), the wings otherwise still and level: the wing clock
  (`an.wingT`) is each burst's progress in whole beats, so it starts over each slot unseen. On each upstroke the hand
  flexes back and down at the wrist (the parts' `flyUp`); it is straight again through the downstroke and the glide.
`createPterosaurs(scene, { SEA, hasLake, lakeSD, waterY, groundH, groundR, seed })` (null if none fit; `update(T, t)`
each frame; `peek(i, T)`: where one is at clock T, its cycle, swoop and floor; `__dbg.pterosaurs`). They are silent
(calls.js). The console says where each circles ("pterosaurs: ...").

## The port's layout (port.js, 2026-11-03)

`port.js` is a pure module (no imports; node tests it) that says where a culture's harbour pieces stand along a shore
stretch -- harbourSite's result passes straight in. `layoutPort({ points, normals, heading, length, level, period,
dress, seed, table, gate, groundY, maxLength })`: `points` [[x, z]...] in order, `normals` the seaward unit normals
(or `heading`, atan2(nx, nz)), `level` the water's y, `table` = `assets/world/ports.json`, `gate` [x, z] the town gate
the street climbs to, `groundY(x, z)` optional. Same inputs and seed, same port. `portCulture(table, period, dress)`:
the table's entry for the period, else the first dress style it has, else `default` (`like` resolved) -- greek, roman,
byzantine, egyptian, indian, maya, chinese, japanese, islamic, ottoman, medieval (Hanse), russian, industrial.

Returns { culture, finish, quayTop (level + the culture's F), waterY, quayLine, placements, berths, path, pads, dropped }:
- `placements` [{ id, role (quay, pier, mole, light, crane, sheds, slip, office, warehouse, market, store), def (a path
  under assets/architecture: `components/quay`, `components/speicher`, `dwellings/minka` ...), params, finish, x, y, z,
  yaw, w, d }]. Build each with `archBuilding(def, { params, finish: ASSETS.get(finish), origin: true })` at x, y, z
  turned by `yaw` (rotation.y; the piece's local +z, its seaward side, ends up along (sin yaw, cos yaw)). Every harbour
  piece shares one frame: y 0 its quay top, +z the sea, x along the shore, the water at y -F (code/tools/archgen/harbour.py).
- `berths` [{ id, kind quay|pier, a, b (the hull's line at the waterline), out (the side the hull lies on), length (the
  longest hull), depth, moor (bollards [x, z]) }]: quay faces between the piers, cut to <= 45 m, both sides of each pier.
- `path` [[x, z]...] from the apron through the street gap in the warehouse row to the gate (else 30 m inland).
- `pads` [{ x, z, yaw, w, d, y }]: rectangles to level the ground to y under (the quay strip; every land plot, at
  max(quayTop, groundY)). `dropped`: the pieces that found no room.

How: the middle `length` m of the stretch (the culture's, <= the stretch) is resampled and straightened into runs
(Douglas-Peucker 1.5 m, no run under 10 m); slips and ship sheds from one end (<= 40 % of the quay), piers spread along
it, the mole from the other end swung 37 deg in over the harbour and shortened until it keeps clear of the piers (the light
on its head, or on land past the quay's end), the quay run by run (mitred at bends, a water stair on the longest stone run),
cranes at the longest quay berths, the street where the quay comes nearest the gate, then the office beside the street
and the warehouses, market and houses out along the row behind the apron (plots square to their run, fanning on a bend,
set back where a neighbour is in the way; oriented-box overlap test). Each crane is swung over its berth's hold (a
point 2.5 m out from the hull, along the berth's middle half): `jib` (degrees) and `reach` for the treadwheel and iron
cranes, `lean` for the polyspastos (ports.json `swing`). On a stepped quay a pier gets `z0` = the steps' reach: its deck
spans the steps from the top, its bents stand past the ledge, its berths start past it. A stretch under 40 m comes out
`compact`: one straight quay, one pier if it has 20 m, the smallest store, the light on land -- no mole, slips or cranes. Checked in node (scratch `six/port_test.mjs`) on
a straight 240 m shore, a 120 m-radius bay and a 38 m stretch for six cultures: deterministic, nothing overlapping; a
short stretch keeps its quay, a pier and the light and drops what does not fit.

## The harbour in the game (harbour.js, 2026-11-03)

On a world with open water (`SEA` not null) the town gets its port; a river-only world runs none of this (`HARBOUR`
null, `createFreight` as before). Three steps, called from index.html:
- `planHarbour` -- before the roads and before the ground is built. `SEA.harbourSite(town middle, { length: the
  culture's ports.json length (else 140, else sea.js's default), roads: TOWN.routes })`, then `layoutPort` with that
  stretch, the period/dress and the town seed. The port's street joins the town: its end is the nearest point of the
  town's streets a straight way reaches clear of buildings and water (`junction`, <= 260 m), and it goes to `planRoads`
  as `extra` (paths.js: one more route, `w` 3, from just behind the quay through the row's street gap) -- so it is paved,
  cut into the ground and joined into the path graph like any street, and villagers' walks route over it. THE TERRACE:
  every pad is taken to the quay's height (port.js asks max(quayTop, ground) for the row's plots) -- ground.js settles
  a point to its NEAREST zone's y, so a plot at the land's height beside a quay pad metres lower met it in a sheer
  bank (sand-coloured, the terrain mesh smearing it: the stacks on its lip floated). The pads go into `flatZones` as
  squares along each turned rectangle (zones are axis-aligned; `y`, `fade` 14 m -- ground.js indexes zones 20 m round,
  keep under it -- `harbour: true`), and the beach's bare sand (sea.js paints 26 m back from the water) is eased off
  over them and 10 m round (`MAP.surface.bare`, before the texture's first upload): grass behind the quay.
  `HARBOUR.inside(x, z, m)` (the pads' and every piece's turned box) is part of `inSites`, so no tree, bush or wild
  plant stands on the quay or a pier.
- `buildHarbour` -- with the town's buildings: each placement through `archBuilding(def, { params + yaw in degrees,
  finish, origin })` (the archgen turns the geometry itself, so the piece stands by translation: `siteGroups` -- the
  sun's shadow map and the merge -- and `markGroundProp`), its `floorY` into `heightFields` and its `wallField` into
  `colliderSites`, both offset by the piece's y: quay, piers, mole and the buildings are walkable and solid.
- `createHarbourLife` -- after the freight. The culture's fleet (ships.json `cultures[period]`, else a dress style,
  else `default`): 2-4 ships moored at the longest berths that fit them (length range and draught against the berth's
  length and depth; one berth kept free), each built twice from its item -- `moored` (sails furled, oars shipped) and its
  going state (`sailing`, `rowing` or `under way` from `drive`) -- and swapped (2026-11-22: the going state only when
  the ship first casts off, harbour.js `variant`: 7-22 ms then, instead of every hull twice at load and in the GPU); the gangplank (items/components/
  gangplank, stretched) from the rail on the quay side to a step inland of the quay face. 1-3 more sail or row the
  lane (`SEA.lanes[0]`) with a little heel under sail, pitch and roll, and a wake each (wakes.js, the same as swimmers').
  A sea's ship that has gone over the horizon (an open lane's end) comes back after 25-60 s and -- when the port's timer
  (45-100 s) is up and a free berth takes it -- comes in: along the lane to the harbour's point, `SEA.route` over water
  deep enough for its draught to an approach point off the berth, slowing and turning onto the berth's line; a lake's
  ship on its round turns in the same way. A moored ship lies 60-120 s and leaves once its hold is empty and no hand is
  aboard: off a quay ahead, off a pier astern, out over deep water to the lane. `PORT_LIFE` holds the numbers.
- THE FREIGHT is freight.js's own: `createFreight({ port: true })` builds the goods pool (the culture's vessels, 26
  more pieces) even with no river landing, and `addDock({ ships, stores, posts })` gives the port three dock hands
  (the same `makeHand` as the barge's: one loaded rig per carrying style -- the amphora on the shoulder, the cask in
  the arms). A ship that moors comes laden (`loadShip`: up to 8 pieces into `hold` state, `it.ship` the ship, beside
  each hatch -- the ship's `hold` markers -- at deck height). A hand walks the apron to the plank, up it, to a piece,
  back down and to the nearest warehouse (else a store, the market or the office) with room on its stack (12 slots
  in front of the door); stacked pieces are `store` and the pool takes them back after 90 s, as a yard's. The hold's
  pieces stand, and the hands walk, at the plank marker's `deck` -- an open hull's: its own floor just under the
  waterline (DRY HULLS, below). port.js stands each crane at its
  berth's middle, where a hull's plank comes down: planHarbour moves it along the quay by half its width and 3 m (a jib
  crane's jib turned to keep over the hold). A ship also moors shifted along its berth (as far as the berth has room) so its plank's foot is clear of a crane on the quay behind,
  and the hands' way over the apron goes round what stands on it: `D.path(pts)` tests each straight stretch against
  the pieces' own walls (archgen `wallField`, at a walker's height) and goes round by a point beside it, or two.
- DRY HULLS (2026-12-31): the world's water is one sheet, flat through every hull afloat. `items/hullplan.js` reads each
  hull's plan from its own skin (40 stations, at the waterline and a little under and over it); `land/dryhulls.js` keeps up to 12
  hulls nearest the eye in a small texture, each with the inverse of where it is drawn THIS frame, and the water's shader draws
  nothing inside them -- so it holds as she rolls, pitches and turns, on rivers too. Whoever puts a hull on the water says so
  once: `DRY.add(object, plan)` (`harbour.js`, the fisherman's boat). `node test/hullcheck.mjs`.
- CREWS (`land/shipcrew.js`): one at the helm and up to four hands about the deck, once a ship is within 260 m; small craft
  one alone, sitting. With nobody left at her helm a ship lies where she is.
- ABOARD FROM THE WATER (`play/boarding.js`): swimming within 1.3 m of anything afloat with a floor, Space climbs its side.
  The great ship at anchor (`roadstead.js`) too: a liner's side is a climb of 10 m.
- DECKS ARE READ IN A WORKER (`items/decksurvey.js`, `shipdecks.js` `survey` / `answers`): up to 100 ms for a port's ship, 2 s for a liner.
- The sea bed often lies higher than an open hull's bottom boards. So an OPEN HULL (its plank marker's deck more than .1 m under the waterline) gets a floor
  of its own 8 cm OVER the waterline (`OPEN_FLOOR`, above the moored bob and pitch at its ends) -- outlined by the planking's own section at that height (each hull triangle
  crossing it, the widest |z| in 0.5 m bins), in the deck's material, one more draw a ship -- the cargo and the hands
  on it (`deck` .08), the planking drawn from both sides (its material's `double` twin); and moored off the berth
  line by `gap` (0-3 m, in 0.5 m steps: the first where the bed along the hull's quay side lies .15 m under that
  floor; the plank's foot moves in by as much).
- THE APRON (pass 3): a quay's pad is its paving (a 12 cm slab, its top at quayTop) and the ground was levelled to
  the same height: coplanar, the lawn z-fought through the flags in patches, and the axis-aligned zone squares left a
  turned quay's corners to the 14 m ease, the rising land coming up through the paving. Now a quay's zones lie
  `PORT_LIFE.apron.sink` (7 cm) under the paving's top -- inside the slab, so its back edge into the grass is a clean
  kerb with no gap under it -- each square grown to cover its turned stretch and `apron.edge` (2 m) round it, and
  they come first in `flatZones` (ground.js takes the first nearest zone: where a plot's pad overlaps, the quay wins).
  On a rocky shore the row of ground just behind the quay wall stood up to 13 cm over the top for a metre or two --
  ground.js never levels where `M.wet` > 0, and the wet grid's interpolation let the natural rock through. Fixed
  (2026-11-03): a quay's zones carry its turned `pad`, and under it ground.js levels whatever the wet mask says (only
  under the pad itself: its squares reach past the face, over the berth). Measured: every apron sample 7 cm under the
  top on seed 353465086 (greek sea, lake) and seed 1.
- THE BERTHS DREDGED (2026-11-03): the shore's bed rose at the quay's face -- a strip of beach or rock stood out of the
  water under the wall, and the ships moored up to 3 m off it. Now one more zone before each quay, `dig` (ground.js
  naturalH): the bed taken down to `PORT_LIFE.berth.depth` (2.4 m) under the water over `reach` (9 m) out from the face
  along the quay, back up to the bed over `fade` (6 m) -- never behind the face nor under any quay's pad (quays meeting
  at an angle). The moored ships' `gap` comes out 0 on the worlds above.
- THE PORT COLLIDES (2026-11-03): walkers went through the warehouses, the lighthouse and the moored hulls. Two causes:
  a piece's wall-field site was boxed round its origin at `r - 2`, but a piece built with `origin: true` reaches out
  `extent` from it (a warehouse 23 m one way) -- the site now takes `def.extent`; and the ships were never colliders.
  Now each shown ship is a mover (index.html `movers`, the same as a cart: a box in its own frame, `top` the deck,
  `side` the rail over it -- you stand on its deck and are carried) and a moored ship's plank one more, a `ramp`
  (its top `bedY` along the slope; freight.js puts no piece down on it). Measured on seed 353465086 (greek sea, lake)
  and the egyptian: blocked at warehouse and lighthouse walls and at a moored hull's side and bow; walk up the plank
  and stand on the deck (standY the deck's, not swimming); no console errors.

A ship under way slows, down to a stop, behind another going the same way (head-on ones pass). `__dbg.harbour` is
the life ({ ships, berths, stores, dock, H: the plan }) or the plan. Not done: a ship's deck is one flat floor at
`top` (no holds, no raised poop) and villagers get no errands to the port (they only walk its street). The harbour's own CPU: 0.2-0.3 ms a
frame for its update (ships, wakes), 0.15 ms more submitting the ships' meshes. Checked in game on seed 353465086 (sea: greek -- 14 pieces, 5 berths, 3 moored + 2 under
way; medieval -- 15 pieces, 3 warehouses, 4 moored + 3 under way; lake: greek, ships lapping the lake) and seeds 1
and 2 (`menu=0`: ottoman dhows and a galley, 13 and 15 pieces): no console errors; quay and pier floors walkable
(`supportNear` at the quay top, nothing in the way but a bollard); no hand's way over the land through a crane; GPU 6.5-9 ms and 167 draws from the start view, 7 ms and 103 draws looking over the port (the river world of
the same seed: 9.1 ms, 183 draws).

## Terrain and layout (the old world, `?map=0`)

Ground height is an analytic function: three layered sines, blended flat
(smoothstep over 20m) under every building footprint, the herd meadow, and
the lake's surroundings. **There is one water level for the whole world**
(-2.2m): the plain is held softly above it (a smooth floor at -1.4m), and
only what is deliberately carved fills with water -- the lake (a bowl
5.5m deep), the river (a 16m groove 4.4m deep), the castle moat. One
translucent water sheet at that level covers the whole ground; it shows
wherever terrain dips below it and hides under the plain elsewhere. The
rendered ground is a 400x400 plane displaced by the same function (cells
~4m in the full town, so the river groove survives sampling),
vertex-colored by elevation (lush valleys → dry crests) with barely-there contour
bands, a per-pixel grass overlay (blade flecks + `groundMottle`, smooth noise shared
with the stalks) and `meadowPatches` over it, drifts of lusher and drier grass at
three scales (cloudshadow.js), injected into the toon material. The material's toon
ramp is a soft one (`SLOPE_RAMP`), so a hill turns from the sun without an edge, and
a shadow on the land leans blue (`landShade` is a vec3): the sky is what lights it. Because mesh interpolation can sit a hair
above the analytic surface, walkers stand 4cm proud and paths float 12cm.

The **river** meanders in from the west edge (a sine of 12m amplitude) and
flows east into the lake's west arm, fading into the lake bowl over its
last 25m. Flow is in the water shader: inside the river band the whole
wave pattern slides downstream at 1.6 m/s and fine streaks stretch along
the current; the lake stays still.

Zones: buildings line up along a north road; the fenced nature range holds
animals and people; a smaller fenced pen to the east holds the monsters;
the lake lies south, the river runs into it from the west, and the water
mill stands on the river's north bank (the one building off the facade
row: sites carry an optional `z`). Packed-earth paths (one merged mesh with wheel
ruts, stone specks and a worn grassy verge) connect the road, every building
door, the meadow and the lake.

**Roads cut into the terrain (2026-10-06).** The roads are planned BEFORE the
ground is built (paths.js `planRoads`): each route laid out and kept dry,
sampled every ~1.5 m, its centreline's height following the natural ground
along it (smoothed over ~6 m), pinned where it runs onto a wider road already
laid (a spur meets the street at its height), and LEVEL ACROSS -- both edges
at the centre's height. The ground then adjusts to the road, not the road to
the ground: inside a road `groundH` is the road's surface, and over a 3 m
shoulder beyond its edge it eases back to the land (ground.js `roads`,
`naturalH` the land without them). The terrain is CUT along the roads' edges
(terrain_data.js `roadTileData`): a tile a road or its shoulder touches is
built at its finest level, and each cell a road touches is the cell less the
road -- the square cut by every road piece over it, convex pieces fanned into
triangles; the road's edges are split where they cross the lattice's lines, so
the cut's points ARE the road's points, shared by the road mesh
(buildPathNetwork) and the terrain, at the same heights. No terrain lies under
a road; the skirts skip the stretches of a tile's border a road crosses.
`?roadcut=0` lays the roads over the uncut ground as before (the comparison).
Where a road runs over one laid before it (a door's spur on the street it leaves) its surface sinks up to 3 cm under
that road's, in the mesh only: at one height the two drew over each other, the spur's verge flickering on the street.

The road itself is a 6m **highway** in the Roman manner: two lanes 3.5m
apart, right-hand traffic, running the whole facade line and ending in a
9m-radius turning loop past the last building at each end (the ground
plane is widened to hold them). The closed lane loop is the carts' route,
sampled by arc length so teams bend around the loops.

## Walkability

The FPS controller is a 0.25m circle at eye height 1.5m: wall collision
with sliding, climb ≤ 0.5m (stairs are real 0.25m steps with a 1m landing),
gravity with anti-tunneling landing checks, Space jump (~0.9m of rise, 2026-10-03: was 1.2, so
with the step-up a 1.4m sill is reachable), Shift+Space 10m dash. Every
wall opening is real: doors from the floor, windows between sill and
lintel -- open a window, jump, and you are through it: in the air the body
tucks (collides `duck`: 60cm of gap instead of 1.2m), lands on the sill,
and where only a ducked body fits (`wedged`: on a sill under its lintel) it
ducks on through and down; a closed pane blocks at its own height. Steps
are judged with the feet where they will stand: going down a stair the
headroom is from the lower tread (and a ring sample that meets stone is
asked again from the floor under it). A straight flight's sides and
underside are in the wall field: it is walked up, not through. Support is footprint-aware (five probes) so hairline seams can't
swallow you. Colliders derive automatically from building data — boxes and
closed cylinders over 1.2m tall, `hwall` segments with passable door holes —
plus closed doors and tree trunks. `floorY` fields make every storey,
staircase, bowl and gallery walkable, with headroom cutouts sized for a 2m
walker. The big animals are bodies too: every mount (and anything with a
trunk over .35m) carries one collision circle round its trunk -- cheaper
and steadier than testing every part -- that you cannot walk into, though
you can always walk out of one that has stepped onto you.

## Life

- **A world's animals** (2026-11-25; fauna.js `faunaCast`, assets/world/fauna.json, `test/faunacheck.mjs`): no longer
  one of every species in every world (130, ~840 MB of sculpted bodies -- a third of the game's memory -- and a Maya
  town with kangaroos and penguins). A period names its REGION (europe, north, mediterranean, nile, neareast, india,
  china, japan, mesoamerica); the world gets the region's FARM animals, all of them (the Maya: dog, turkey, duck -- no
  horses, cattle or hens before 1500; no pigs in the Near East's yards; no hens on the Nile), 16 of its WILD ones
  picked by the town's seed, 2 of its MYTH beasts (Greece: pegasus, centaur, minotaur, cerberus...; China: its three
  dragons and the fox spirit; the Maya: the feathered serpent), and 2 of DEEP time (the dinosaurs and the prehistoric
  mammals and reptiles, in the monster fence) -- 22 to 34 species. A period may add its own (Rome's arena lion and
  leopard, the industrial town's turkeys and peacocks) or change the caps (the modern town: one myth beast). The
  climate's extras (the fennec, the herps) and a sea world's puffins are as before. `?fauna=all`: every species;
  `?species=a,b`: just those. The HUD's count: "31 animals" for the modern town, seed 7.
  2026-11-30: a name in fauna.json needs no line in species.js -- one only the catalogue has (assets/creatures) is
  built when a world casts it (faunaCast's `lazy`, species.js `inCatalogue`; SPECIES is built at startup for every
  world). So the wild lists took 35 animals the catalogue had and no world placed: the otter, polecat, marmot,
  dormouse, shrew and vole in Europe; the wolverine and muskox (and the pony on the farm) in the north; the jackal,
  jerboa, gerbil, hyrax and cheetah round the Nile and the Near East; the macaque in India, China and Japan; the puma,
  tapir, armadillo, opossum, raccoon, coyote and sloth with the Maya. Their ranges are index.html `NEW_RANGES` (the
  otter and tapir by the water, the marmot, hyrax and puma on the crags, the forest's own in the woods).
  And birds the same way: the stork, buzzard, magpie, jay, kingfisher (at the water), lapwing, partridge and pheasant
  (his hens with him) in Europe; capercaillie, black grouse, raven and crane in the north; bee-eater, roller and
  Egyptian vulture round the Mediterranean; the shoebill and the cormorant on the Nile; the bustard in the Near East;
  cranes and cormorants in India and China; the hummingbird and the caracara with the Maya -- and on the farms the goose
  (Europe, the north, the Nile, China) and the guineafowl (the Nile). index.html's coat picks (the geese's greylag,
  white and Canada, the buzzards' morphs, a black stork in four) take them as they come.
  And the reptiles: the viper, grass snake and slow-worm in Europe; the chameleon (in the hedges) and the gecko (on the
  walls, as the wall lizard) round the Mediterranean and the Near East; the cobra and the monitor on the Nile and in
  India, with the python; the rattlesnake, the boa and the tree frog with the Maya.
  The river's own fish follow the region too (index.html FRESH): every tenth swimmer a carp, a pike or a trout in Europe,
  a grayling in the north's place of the carp, the great wels catfish in the warm rivers (the Nile, India, the Near
  East, China, the Maya) where the pike and the trout do not live.

- **Species** (`species.js`): 42 animals with real sizes, mirrored
  symmetry, surface-snapped eyes with real colors, gaits whose cadence
  follows actual travel speed. The 22 mid-to-large mammals (cat, fox, dog,
  wolf, sheep, pig, boar, deer, tiger, lion, cow, ox, zebra, horse, camel,
  bear, hippo, giraffe, elephant, unicorn, centaur, manticore) use the
  mammal rig (`mammals.js`, see architecture.md): two-lobe metaball
  bodies, head and muzzle, two-bone legs with knees and hocks from IK,
  hooves or paws, curved tails (a cat's curl, a pig's corkscrew), and walk
  and run gaits -- walk or run by one Froude rule (`runs()`: every
  wanderer, and a ridden mount at 2.5x its speed, 7x with Shift), head and
  tail on the same stretched gait clock as the legs, a standing
  animal fades its stride out onto straight legs. The first primates
  (2026-11-05: gorilla and orangutan knuckle- and fist-walking, baboon
  and ring-tailed lemur on their palms) and the kangaroo (a biped that
  bounds, `hop.sync` below) are sculpted on the same rig, and so are
  (2026-11-05) the spotted hyena, impala, giant anteater, pangolin, striped
  skunk and capybara (each with its call in calls.js), and (2026-11-06) the
  European badger and the least weasel: the badger low and wedge-shaped on
  short black legs, its striped face sharp-edged (coatpat.js `badger`),
  walking with a rolling waddle (`gaits.walk.roll`); three in the meadow,
  two of them out only from dusk and by night (`active: "night"`: in the
  sett by day); the weasel a 20 cm chestnut-and-white tube that BOUNDS
  (`hop.sync`, its back humping up and lying out each bound: `flex`), three
  of them each on a hedge bank of its own beside a hedged country lane
  (index.html `hedgeBeat`, else the meadow) -- and, stopping, half the time
  it stands up on its hind legs to look about (`upright`, skeleton.js
  UPRIGHT). The badger grunts and purrs, the weasel trills. And (2026-11-06)
  five more, each in its own range (index.html `NEW_RANGES`): the Eurasian
  lynx on the cat frame (high on long legs, jointed at wrist and hock,
  broad furred paws with toe lobes, a bobbed black-tipped tail, a pale
  ruff down the jaw line to points beside the throat, a thin dark line
  along each cheek, tall ears with long black tufts, spots small to
  medium, densest on the legs and flanks -- coatpat.js 63 -- on
  sandy-grey to red: coats grey/red,
  the `spotted` variant its spots smaller and denser -- `patScale`) alone at the forest's EDGE (a
  ring round the forest's spot: `forestSpot`, the search buildFlora grows
  the forest at, run before the cast is spawned); four chamois on the deer
  frame (hooked black horns, the white face with its black eye-to-muzzle
  stripes, dark legs and dorsal stripe, a pale rump; summer or `winter`
  coats) on the CRAGS -- `cragRange`, a 14 m disc round the steepest, barest
  dry ground of a grown landscape (`MAP.surface.bare`, the slope of
  `groundH`), else the meadow -- stocky, short-necked goat-antelopes on
  sturdy legs; two giant pandas (the bear's rig at 0.62: a big round head
  on a short muzzle, white, the black legs, shoulder band and slanting
  oval eye patches drawn per pixel -- coatpat.js 64/65 -- round black
  ears; they lie down at their stops -- `rest` -- no sitting pose) and two
  red pandas (short and round-backed, rusty red, black legs and belly, a
  big round head, smallish white-rimmed ears with rounded tips, a black nose, white brows, cheeks and
  muzzle with a red-brown tear between, a thick bushy tail ringed red and
  buff) inside the woods;
  and three crested porcupines in the meadow (two out only by night): a
  stocky dark rodent, its black-and-white banded quills swept back close
  to the body and raised into a fan only over the rump, a crest of long
  pale bristles on its head and neck (bodymesh.js coat `bands`, `fan`,
  `sparse`, a shape's numeric `coat`). Calls: the lynx hisses and yowls, the chamois whistles,
  the red panda squeaks and twitters, the giant panda bleats, the
  porcupine grunts and rattles its quills. (2026-11-07) The mammals in
  coats and variants of their own (docs/assets.md, Coats and variants):
  each bear, fox, dog, leopard, cow, baboon, kangaroo and camel in a coat
  the town's seed picks (a grizzly, a silver fox, a black panther, a
  Jersey or a hornless Angus, a hamadryas, an eastern grey); three
  striped piglets with the boar, two hinds and a fallow or a roe doe
  with the red stag, two fawn blackbuck does, a gorilla female and a
  hippo calf. (2026-11-08) The NORTHERN UNGULATES (tools/creaturegen/ungulates):
  a bull MOOSE (palmate antlers, the bell, the overhanging muzzle) with a
  cow and a reddish calf at the forest's EDGE (`woodsRange(true)`, as the
  lynx); a bull BISON (the shaggy cape, the hump, the head carried low)
  with three cows and an orange-red calf in the meadow; an IBEX billy
  (the knobbed scimitar horns, a beard) with two nannies and a kid on the
  CRAGS (`cragRange`, as the chamois) -- each herd its variants (index.html
  `kin`), each in the range its species' name gives (`NEW_RANGES`). The small and odd ones
  keep their classic capsule parts (still a trot of diagonal leg pairs);
  monsters (hydra, dragon, manticore, cerberus, unicorn, beast-men, tauric beasts) with
  jointed bat wings -- all on the rig: the dragon (a long raised neck,
  horns and frill, spines, a sweeping tail with a spade), the hydra (three
  slender necks splaying apart, each an arc chain with its head), the
  beast-men (species.js `beastman`: the human rig with an animal's own
  rig head -- its head sphere and everything hung on it, muzzle, ears,
  eye marks, horns, tusks, fangs -- scaled to a human-sized head, in the
  animal's hide with its tail, hooves for the hoofed, dressed by `outfit`
  -- kilts, tunics, breeches, never headwear; they call as the animal): the minotaur (ox, red-eyed), wolfman, boarman, catman,
  foxman, bearman, ramman, smilodonman; tauric beasts (species.js
  `tauric`: an animal's trunk, legs and tail without its head, neck and
  mane, optionally scaled, with a person's upper body -- makePerson's
  `upper` -- standing on its chest): the centaur (horse), the drider (the
  spider at 25x) and the sphinx (lion); winged people (winged.js, kind
  "winged" in assets/creatures/monsters: makePerson's whole figure with a
  pair of wings from the back of the chest, on a root bone turned up the
  back so the wings spread behind it, chord hanging down, flapping about
  the spine): the angel (mammals.js `birdWing`: primaries rooted ON the
  hand's axis, secondaries along the forearm, coverts over their roots)
  and the demon (`batWing`: the arm to the wrist, three fingers fanned
  from it in the hand's frame, the skin between them scalloped and from
  the last finger back to the flank -- the dragon and the manticore have
  the same wing -- red skin, two horns); two camels, the dromedary and the
  two-humped bactrian; dinosaurs (`dinosaur: true`, in the monster pen)
  on the rig's `biped` option -- the tyrannosaur at real size (12.7m,
  hips at 3.3m, knees folding forward, tiny arms, the tail held out as a
  counterweight) and the triceratops (9.1m: brow and nose horns, a parrot
  beak, the frill as three flat triangles fanned into a shield) -- one
  `ceratopsian()` family: the styracosaurus is its frame at .6 (5.5m) with a
  long nose horn and a crown of frill spikes; the diabloceratops (2026-11-05,
  sculpted: the styracosaurus' body, two long devil's-horn spikes up and out
  off the frill's top, small hooks along its sides, tall brow horns, a low
  nose horn and a deep short face; its own honk in calls.js); four more
  sculpted on the tyrannosaur's rig (2026-11-05, generators outside the
  repo, notes rework/newdinos.md): the carnotaurus (7.8m, hips 2.1m: a
  short deep boxy skull with two thick horns over the eyes, out and up,
  arms reduced to stubs, long slim legs, a tail broad at its root, and
  rows of big domed feature scales over neck, back, flanks and tail -- the
  coat pattern `osteoderms`, coatpat.js 25); the dilophosaurus (7m, hips
  1.6m: slender, a long neck, a narrow snout kinked at the subnarial notch,
  two thin arched crests side by side on the skull, long three-fingered
  arms); the allosaurus (8.5m, hips 2.15m: an S-neck, a long narrow skull
  with triangular lacrimal horns and a nasal ridge, strong arms with big
  curved thumb claws, the tail level); and the pachycephalosaurus (4.5m,
  hips 1.3m: a thick dome ringed by knobs and blunt spikes, knobs on a
  short beaked snout, short arms, a deep gut and a stiff tail); each with
  its own call (the carnotaur's and allosaur's booms, the dilophosaur's
  higher hoot, the pachycephalosaur's honk-grunt) and all four mountable;
  the stegosaurus (9.1m: two
  rows of plates, the tail's riding its links, the four-spiked
  thagomizer) and the ankylosaurus (8.2m, twin side lobes for its width,
  scutes, flank spikes, a tail club); all but the stegosaurus
  mountable; with them in the pen (2026-11-08: the world's prehistoric corner -- there is no other) one each
  of three PREHISTORIC MAMMALS, sculpted (assets/creatures/mammals, generator code/tools/creaturegen/prehistoric/gen.py;
  index.html pushes them onto the cast with MFENCE as their range, in a coat the town's seed picks, and their calves
  join YOUNG's spring kinds): the uintatherium (3.9 m: three pairs of skull knobs, sabre tusks), the brontotherium
  (Megacerops, 5 m, 2.5 m at the withers hump: the forked nasal horns) and the elasmotherium (4.5 m: the shoulder
  hump, one 1.1 m forehead horn, a woolly coat), each calling as the rhinoceros (`call`), all mountable;
  and two PREHISTORIC REPTILES with them, likewise one each in a coat by the town's seed (assets/creatures/dinosaurs,
  generators code/tools/creaturegen/prehistoric/dimetrodon.py and desmatosuchus.py, "parts" rigs in the crocodile's plan):
  the dimetrodon (3.2 m, Permian: the spined sail, the stepped jaw with its fangs) and the desmatosuchus (4.5 m,
  Triassic aetosaur: rows of plates from neck to tail tip, the great curved shoulder spikes, the upturned spade snout);
  riders sit at one shared `saddle(def)` point, a third
  of the way from rump to chest (or, opt-in, the definition's own
  `saddle: { x, y }` in root space: x forward, y the back's height
  there. The sculpted dragons use it, dragons.js PLANS `seat`: at the
  neck's base, ahead of the wings, with a gap in the dorsal spikes;
  geom.js scaleDef scales it); generative
  butterflies, pond fish, a shark and a dolphin (the swimmers: assets/creatures/sea, the catalogue's "Sea life";
  species.js makeFish picks a fish's coat and one of three sizes by its seed, makeDolphin/makeShark are A(); every tenth
  of the pond fish is a carp, a pike or a trout instead -- index.html addSwimmer, the same random draws -- while the sea's
  own, the swordfish, clownfish, lionfish, eel and octopus, are only in the catalogue; the open water's
  humpbacks, orcas and plesiosaur, a sea's mantas and stingrays (the ray) and its beach crabs, are in sealife.js --
  "The open water's giants"). The small and odd ones:
  a snake whose chained segments carry a travelling wave, rat, wild boar
  with bristle mane and tusks, hedgehog SCULPTED -- one skinned surface, eyes in its face, a coat of quills sown on it (bodies.js),
  scorpion with pincers and a tail curled over its back, a tarantula-sized
  spider stepping its eight legs in two alternating sets, a peacock whose
  seven-plume train is eyespotted in the shader; on the lake three swans
  and three mallards (`swim`: they ride the shared water level
  half-submerged) and on
  the lagoon's grassy heart a crocodile, a frog, a turtle and a beaver
  with its paddle tail (`shore`). Four HERPS (2026-11-08, assets/creatures/others, generators tools/creaturegen/herps/;
  catalogue species built by coatDef, index.html pushes them with a range of their own, by MAP.climate as the fennec):
  the AGAMA (28 cm, the male orange-headed and indigo, the females brown) -- in a warm world (arid, tropical,
  mediterranean) a male and two females on the crags (an arid land's) or at the foot of a building's sunny walls (the
  wall lizard's range), elsewhere a stray male in a town in three; the FIRE SALAMANDER (20 cm, glossy black, yellow
  spots or stripes, rarely orange-red) -- two in any world but an arid or a tropical one, in the forest's heart or,
  without woods, on the shore; the GILA MONSTER (50 cm, beaded, black and pink, banded or reticulated) -- two in an arid
  world on the open ground, elsewhere a stray one in a town in five; the GREEN IGUANA (1.5 m, spined crest, dewlap,
  the cheek's pale shield; green, the orange breeding male) -- two in a tropical world, one by the water and one in the
  forest's heart (else the shore), elsewhere a stray one on the shore in a town in six.
- **Ranges**: a wanderer's range is a rectangle, or a shape: the lake range
  tests the carved bottom for water and steers home toward the arc, so
  fish, swans and ducks spread over the whole C instead of one belly.
- **Wanderers**: every creature alternates walking and standing at random
  intervals; hoppers (the frog) travel in bursts, airborne on a little
  parabola for each hop and still between; a BOUNDER (`hop.sync`: the
  kangaroo) moves on over its feet while they are down, its bound's clock
  runs with its speed and its legs' cycle is locked to the bound -- one
  stride a hop, pushing off behind, landing reaching forward (index.html
  hopStep; the frog is unchanged). All are
  steered back inside their fence; standers settle legs perfectly
  straight. Fliers cruise at per-individual altitudes and glide instead of
  standing: twenty parrots, fifty owls, twenty eagles, a hundred bats and 140 butterflies
  (`?butterflies=N`) range over the whole sky, spawned across the ground
  (butterflies PERCH, 2026-10-09: at the end of a flight one may make
  for the nearest free flower head within 18m, land on its bloom, fan its
  wings there 4-14s and fly on -- one butterfly a flower; picking the
  flower sends it off; `perchStep`, the flowers' `perches`)
  disc like the people, parrots up to 60m, owls 45m, eagles up to 155m
  -- the cathedral spires (bats swarm low around the buildings they roost
  in, town row and riverside); parrots and eagles fly by day, owls and bats
  only at night (N), roosting out of sight otherwise; swimmers do the same between lake floor and surface. Terrain is
  sampled under nose, center and tail so long bodies never bury a nose.
  PERCHERS (perchers.js, 2026-11-06): the owls, the parrots (macaws) and the eagles no longer only fly. Out and about,
  a flight now and then ends on a perch near it (owls half their flights, within 90 m; macaws 60 %, 70 m; eagles 30 %,
  170 m), sat 15-140 s; in their resting time (owls by day, the others by night) each flies to the nearest free perch,
  however far, and sits there till it is out again and a minute more -- the bats still roost out of sight (and so does
  any bird that found no perch). At the world's start the resting ones are already sat, and a third to a half of the
  others. WHERE: the trees' near-level boughs (flora.js makeTree `boughs`: limbs off the trunk and the next out, rising
  at most 1 in 2, over 3 cm thick; eight a tree, spread up the crown), the upper boughs of the trees over 9 m (`top`),
  the gable ends of the roofs' ridges (on the ridge tiles) and the ridges 8 m and more up (`high`) -- pitched, tiled
  ridges only: no hips, no shared wall tops or level ridges, where the tail would sink into the roof. Owls: boughs 3-11 m
  and gables; macaws: boughs 3-15 m, a tree with macaws in it counting 40 m nearer (they gather); eagles: the tall
  crowns and the high ridges. One bird a perch; it sits across the bough or the ridge, facing the way nearer its
  flight. COMING IN: to a point `fin` m (6-14) short of it and a third of that above, circling down where too high to
  glide there, a last glide slowing all the way, the flare over its last third (tipped up, deep beats), touch-down and
  0.9 s settling: the wings fold along the flanks and it stands up (skeleton.js PERCH: an.perch folds each wing chain
  -- arm, wrist, hand -- stills the beat, droops the tail, keeps the head level on the tipped body; an.pitch tips it
  62 deg for an owl, 55 an eagle, 50 a macaw). The fold hangs each wing down its flank about its own chord, the
  feathers still pointing back, the hand turned back so the primaries reach over the tail; a rigid wing is twice as
  deep as the flank, so the arm's frame is squeezed too (`squeeze`: the chord to a half or so, the span to a third --
  the feathers stacked as a folded wing's are). Each species has its own (PERCHERS `fold`, `squeeze`), fitted to its
  model by a search against the body's shapes. PERCH LEGS (owl, eagle, macaw): each has a leg chain -- `legL/R`
  (the thigh, in the eagles' and owls' feathered "trousers"), `shinL/R` (the tarsus, feathered to the toes in those
  two), `footL/R` and four toe bones (`toeL0..3`: two forward and two back, the owl's and the macaw's; three forward
  and the long hind talon, the eagle's). The model is drawn PERCHED -- the body upright above the feet, the toes
  curled round a bough of radius `curl.r0` -- and aloft the chain is tucked back under the tail (a bone's `tuck`,
  degrees about z, scaled by 1 - an.legs). an.legs (perchers.js, drawn smooth) lets them down over the flare's last
  half and draws them up as it takes off; on the perch each toe's `curl` turns it to fit the bough it is on
  (an.perchR, the bough's radius there, or a ridge's 5 cm): a thicker bough opens the toes, a thinner one closes them;
  tucked they lie back along the underside. The foot's `perchPitch` is the tip the model was drawn at, and the toes' root (summed down the
  chain) is what rests on the perch (built by a script from the body's shapes: the birds' `tag: "perchleg"` prims).
  The owl's tail is a broad rounded fan. SAT: the head turning to a new bearing now and then and held (an owl's far round, its
  turns three times rarer while it dozes by day); a macaw sidles along its bough. TAKING OFF: wings out, a drop off
  the perch on hard beats, away level, then climbing back to its cruising height at 1.6 m/s (wanderStep `yFrom`). On
  the wanderer's own seeded stream and the tick, deterministic; pitch, fold and look are drawn smooth between ticks
  (a track). A perched eagle is not taken for a hunt. The GREAT HORNBILL (2026-11-07: hornbill.json, from the macaw's
  plan at 1.3 times its size) perches too: three over the forest by day, on boughs 5-20 m and the tall crowns, pitched
  30 deg, keeping together (`group`); its perch legs three toes forward and one back, the thighs white.
  THE BIRDS OF 2026-11-07: an Atlantic PUFFIN colony (six) on the steepest dry ground within a few metres of the sea --
  sea worlds only (index.html seaCliff; elsewhere the one in the cast walks the shore); a pair of GREY CROWNED CRANES
  and three SPOONBILLS on the shore (`shore`; the spoonbills each in a coat the town's seed picks: the Eurasian, the
  roseate); a SOUTHERN CASSOWARY, one, deep in the forest (woodsRange); wild TURKEYS at the forest's edge -- the tom, a
  tom in display (his `display` variant: the tail raised in its fan) and two hens (`hen`: smaller, duller, no snood or
  beard) -- and a white domestic turkey (coat 1) among the hens of each hen yard. The birds' other coats in the cast
  (coatDef, picked by the town's seed): a Pekin duck among the mallards, a juvenile among every four flamingos, a bald
  eagle among every five eagles, a barn owl in five owls and a snowy owl in ten, the river's swans black in a town in
  three, the woodpecker a green woodpecker in every other town, the penguin an emperor; the pigeons' morphs mixed in a
  flock (blue bar, checker, ash-red, white, pied, spread black), the gulls' four kinds, the crows hooded in a town in
  three, the geese greylag, domestic white and Canada, the buzzards' pale and dark morphs, a kestrel among the falcons,
  the sparrows' and blackbirds' hens, a black stork in four, the ibis sacred in every other town, the cockatiels' lutino
  and whiteface, a white dove in three, a great egret among the herons; an ostrich hen with the cock and two pheasant
  hens (their `hen` variants). The spoonbill feeds standing with its head down (`graze`) and swinging side to side.
- **People** (`people.js`, see architecture.md): seeded kind -- man, woman, ten-year-old,
  five-year-old (children with bigger heads and shorter legs; working people are adults) -- height,
  build, skin, face (nose, ears), hair style and a medieval wardrobe: shirts, tunics, dresses,
  kirtle + surcoat, hose, trousers, skirts, hoods, caps, brimmed, pointed and straw hats,
  belts, boots or shoes, aprons, in patterned cloth with trims, pleats and seams. They walk on
  IK knees with counter-swinging arms and settle when they stop; poses —
  standing, sitting (cathedral pews, cart boxes), riding, carrying (a load in both arms), lying. 66 wanderers by default (`?people=N`), spread uniformly over
  the whole open country -- every patch of grass on the ground that is not
  water, moat or a building -- and kept out of those as they roam.
  Cathedrals export `folkSpots` and get a static congregation.
- **Dragonflies** (`makeDragonfly` in `species.js`, from the definition
  assets/creatures/others/dragonfly.json: its coat and its size `k` picked by the seed): 70 generative
  darters, 7-8cm with a 10cm span in four colorings, beating four glassy
  wings fast and low (0.3-2.2m) over water only -- their range is the 5m
  band along the lake's shores and the river; every flier now rides above
  the water surface rather than the carved bed beneath it. A world with a river but no lake has 30 of them along the
  river's banks (index.html DFLY_RIVER; before 2026-10-23 none at all).
- **Animal calls** (`calls.js`, standalone): 35 species have a
  synthesized call -- moo, bleat, grunt, bark, meow, howl, neigh, bray,
  roar, trumpet, cluck, quack, hoot, screech, squawk, croak, hiss, squeak,
  the peacock's scream, the dragon's roar -- each a recipe of notes (a
  buzzing, pulsing, pure or noisy source through a resonance standing in
  for the mouth, with pitch glide, envelope, vibrato, tremolo or
  roughness). What keeps them from sounding like game bleeps is chaos:
  every voiced note carries random pitch jitter and loudness flicker,
  growls pulse at a subharmonic, mouths can glide between two shapes
  (a "mee-ow"), and all calls sound in a light outdoor reverb. No two
  repeats are the same bark: each is a shade higher or lower, shorter or
  longer, its gap uneven; the slow pitch wander and the growl/bleat
  wobble rates drift too. Every recipe carries a measured `level` (make-up
  gain) so all species sound about equally loud at the source (a sheep's
  narrow mouth swallowed 12 dB, a horse's broad one gave 7 back). Every such creature calls now and then within earshot (up
  to ~55m, louder species carry further but are not louder up close --
  a mount is right under the ear -- and all animals sit ~8 dB under the
  people), from where it stands, pitched to its own size. The Colosseum's lions and tigers roar. Mounting an
  animal rouses it; creatures with a voice that cannot be ridden offer
  "click to rouse" when you stand close and look at them.
- **Cobwebs**: some ceiling corners (houses, tavern, mill, castle hall,
  palace wings) carry a web: an inclined triangle with a vertex a little
  way along each of the three edges meeting in the corner, so it really
  spans the corner; one mesh for all of them, spokes and rings from the
  shader, translucent.
- **Speech** (`speech.js`, see architecture.md): every person -- walkers,
  the tavern's company, riders in the saddle, cart drivers on the box, the
  Colosseum's gladiators, the dock hands and the boatman -- has a
  language (English, German, French, Spanish, Russian) drawn from their
  seed and a voice that follows their body -- man, woman, ten-year-old or
  five-year-old, with a seeded pitch jitter -- and a mood per utterance
  (normal, excited, angry: key, pace, how hard the stresses land, how the
  line falls, loudness), and says
  a word -- sometimes a two-word phrase, sometimes a question -- from the
  shared 18-word lexicon every ~30s while you are within
  ~40m -- full within 3m, then about 4 dB per doubling of distance, and
  panned to where they stand. Standing
  within reach of someone and looking at them offers "click to greet
  them": they answer "hello, <word>!" at once, turn to you, and a walker stands still
  for half a minute before wandering on. **L** cycles a
  language override for everyone, **K** a voice override (kid, woman,
  man), **J** pins the word everyone says (random, then each of the 18 in
  turn -- for testing pronunciation), **H** pins a mood; "random" gives
  each their own. The label shows all four.
- **The mine** (2026-10-03; laid into the land 2026-11-03: **mine.js** makes the definition for the place it is put --
  `code/tools/archgen/mine.mjs` (run by `code/tools/archgen/mine.py`) writes the catalogue's copy on level ground,
  assets/architecture/village/mine.json, the cart and the finishes mine-silver, mine-copper, mine-salt;
  `?mine=silver|copper|salt` picks, `?mine=0` none): one a world, its ore by the town's seed. ONLY ITS ENTRANCE NEEDS
  LEVEL GROUND: the shaft head (shaft house + walking shaft, ~15 x 6 m, `MINE.FLAT`) stands on a small flat spot settled
  to the ground's own height there (a flat zone with `y`, coming back to the hillside over `fade` 8 m: ground.js); the
  spoil heap, the bench, the pit timber stand each on the ground under it. Before, the whole yard was levelled to 0 with a
  20 m fade -- on a hill that cut a pit or a steep valley 40 m deep (volcanic seed 7). `placeMine` tries a grid of sites
  x four quarter turns: the yard dry (water 8 m off) and clear of the other sites, the flat spot's ground within 4 m of
  level; the GALLERIES MAY RUN UNDER ANYTHING -- `minePlan` reads the ground over every 4.5 m stretch of them, the shaft
  bottom and the stopes and keeps `COVER` (4 m) of ground over every head: the shafts go down 10 m or more in steps of
  5 m (two of the walking shaft's 2.5 m flights), and a gallery whose land above falls away (a hill's flank, a valley)
  steps DOWN at the end of a stretch -- a flight of 12.5-20 cm steps, at most `DMAX` 2 m, under the higher stretch's
  own roof -- and never back up; the stope is at its last stretch's floor. Score: below (with the adit). Every y in the
  game's definition is the world's (the site's `y` = its ground level: GROUND_HOLES and the sites' ground check read
  it). `window.__mine` = { key, x, z, y, plan, cover() } -- cover(): floor, head, lowest ground over it and the rock
  between, for the shaft bottom, each stretch and each stope on the finished ground. `?mineat=x,z,dir` puts it there
  (to look at one on a slope). Checked 2026-11-03 on `?seed=7&geology=volcanic`: placed on the mesa top at 45.6 m
  (the flat spot's ground 0.05 m off level, galleries level 10 m down, cover >= 6.5 m) where the old placing had sunk it
  in a pit 40 m deep; with `mineat=-90,22,1` on a slope the main gallery steps down five times from 12.7 to 3.5 m and
  every part keeps >= 4.2 m of ground over its head.
  OR AN ADIT (Stollen; `plan.kind`): `placeMine` picks the kind by the site's slope -- where the land rises
  `ADIT.SLOPE` (2.4 m within 8 m) behind the spot an adit is driven in, on level ground or a hilltop a shaft is sunk;
  both kinds are planned (the best 40 of each) and scored alike: half the entrance's height, less the distance, the
  cut and the shafts' depth past 10 m, plus the galleries' descent and 10 for an adit (a hillside beats a hilltop).
  The adit: a rubble-stone portal (headwall 3.4 m, wing walls, coping; finish `stone/rubble` sandstone-grey) with a
  timber door set, a cart and a hauler before it; only a level APRON 4.5 x 5.2 m before the portal is settled to the
  portal's floor (flat zone `fade` 3 m), the slope behind it untouched. The adit runs level into the hill until the
  ground stands `RISE` 6.1 m (COVER + head) over its floor -- at most `PCMAX` 24 m, else no adit there (`bad: "hill"`)
  -- then `LIN` 10 m on to the chamber, from which the galleries leave as from a shaft's bottom (the chamber and their
  first stretches need COVER at the adit's level, else `bad: "rock"`); the main gallery follows its vein down `DIP`
  0.75 m a stretch besides what the land asks. The portal is SET INTO THE HILL: its headwall is 1.5 m thick and
  `mineBank` heaps earth behind it -- a ground.js zone with `raise` (the ground lifted to at least its `y`, never
  lowered, falling back to the land over `fade`, none past its `cut` half-plane) -- up to `ADIT.BANK.H` 3.3 m over the
  floor, from the headwall back until the hillside itself stands that high, falling away either side over 4 m; the
  wing walls continue the headwall's line either side, stepping down with that earth. The cut is sheer 1.4 m behind
  the headwall's face, inside it (the terrain mesh's cells are ~1.3 m: its slope down to the apron stays inside the
  wall). Over the adit, from 2 m behind the headwall and on while the ground is under 0.7 m over its roof, a hood of
  rock comes up flush with the ground, and the ground is open only inside the adit: the site's
  `dig` (the mine's `deep` is 0 -- none of its floors opens the ground, so the yard's heap and bench on a slope cut no
  slivers; GROUND_HOLES and the walk read `deep`). Its yard (the heap, the bench, the timber) lies before the portal,
  each thing on the ground under it. `?mineat=x,z,dir,1` makes an adit with its portal at x z. Checked 2026-11-03:
  of seeds 1-5 and 7, an adit on 1, 3, 5 and a shaft on 2, 4, 7 (gentle or flat land; seed 1's land changed later
  the same day -- its ground there fell to -9 m -- and it now has a shaft on a hillside); seed 1 (river country): an
  adit by the river at h0 5.2 m, passage 17 m, the main gallery down from 5.2 to 1.2 m, every head under >= 4.06 m
  of ground (cover()); seed 5: h0 24.8, main 24.8 -> 20.8, cover >= 4.4; seed 3: h0 36.8, passage 23 m, cover >= 4.0.
  The faint rectangle round the yard was the wall shade (shadows.js createWallShade, from the site's footprint):
  the mine is left out of it (index.html, `^mine`). The surface: the shaft house over the
  hauling shaft with its windlass (two men at the cranks) and kibbles, the walking shaft with steep flights (25 cm on
  25 cm) under a roof, the spoil heap, the dressing bench, pit timber. Down below: the shaft bottom, two galleries
  with door sets every 1.5 m (none in the salt) and a plank track, carts, stopes with the vein and hewers, oil lamps.
  Its CREW (the spots with `crew: "miner"`) is its own: men in the wardrobe's `miner` outfit (linen smock and hood,
  leather apron), at work day and night with the spot's gesture and tool (index.html crewHerd); village-life leaves those
  spots alone. The ground over the deep galleries stays a floor (`DIG`: only a floor within 4 m of the surface opens
  the ground, and a building's `dig` rectangles -- the shafts' mouths); colliders reach the whole `extent`.
- **The forest** (config.json `forest`, `?forest=N`): one dense wood -- `trees` trees `spacing` (6.6 m, 2026-10-03: was 4.4) apart, thinning
  to an irregular edge `radius` (46 m) across, spruce, pine, oak, birch and maple with an undergrowth of bushes and
  mushrooms -- on the clearest patch of open land nearest the world's middle (away from the sites with a margin for
  their streets, the water and the meadow). Same herd and foliage mesh as the woods: no extra draw calls (+~140k
  triangles in view at 130 trees; 60 now).
- **Contact shadows** (shadows.js, index.html `floorUnder`): a soft dark ellipse on the ground under every figure within
  60 m (the 160 nearest) -- people, animals, riders, the carts' teams, and the carts' beds by their own footprint
  (`bodies`: halfL, halfW, yaw) -- along its heading, as wide as its bones spread plus a body's
  flesh and the shade past its feet (composite.js now keeps each drawn figure's lowest point and spread: an._y0, _fx,
  _fz). On the floor or the ground under it (supportAt, but never a cellar's floor deep under the ground; looked up
  again only when the figure has moved 15 cm), lifted 10 cm and pulled nearer in depth than the roads' paving; none
  for what is off the floor (a bird in the air, a swimmer) -- fainter the higher a figure is off it (the child on the swing,
  a leap: gone at .6 m). One mesh, one draw, placed on the CPU. PITFALLS found on
  the way: a per-frame geometry draw range was not honoured here (unused quads are folded out of sight instead); a
  figure's `_out` is the LAST render pass's culling (a reflection's), not the main view's; and darkening blends in
  linear light, so a shadow needs ~.6 to read at all on screen.
  The trees cast the same soft shade, round, under each crown (shadows.js `createShadeBlobs`, built with the flora in
  buildFlora: as wide as the crown reaches -- flora.js makeTree `crown`, where nine leaves in ten lie -- at half the
  strength, the light coming through the leaves; ~130 of them, one static mesh, one draw).
  In autumn the same mesh carries LEAF LITTER under every broadleaf crown (index.html LITTER, flora.js makeTree
  `evergreen`/`autumnC`): a patch .85 of the crown's reach in the tree's own autumn colour browned a third toward russet,
  as strong as the autumn is far on, drawn as scattered leaves (shadows.js `blobT`: in two offset world grids a leaf a
  cell, its centre jittered, turned its own way, twice as long as wide, each its own shade). index.html `treeCol` is
  now the one place a tree is recorded in treeCols.
  And the buildings: a soft band 1.5 m wide round the foot of every building's walls, darkest at the wall
  (shadows.js `createWallShade`, from the sites' footprints -- not the fields, yards, market paving, fountain, landing
  or bridge -- in pieces of 4 m following the ground; ~900 quads, one static mesh, one draw). `?shadows=0`: none of it. Not round a ROUND building (the windmill, the wall's towers): its footprint's square showed as a dark square round it (2026-10-24).
- **Haycocks** (index.html HAY, `?hay=0`): in summer the meadows round the farm fields are mown and the hay stands in
  nine cocks to dry -- a rounded cone each (three balls stacked round a pole, blocks.js, in the straw's shades), 10-34 m
  from a field on open level ground, clear of the lanes, the sites, the hedges, the river and the children's green.
  One mesh, shown in summer only (I).
- **Coming and going out of sight** (index.html `outToPlay`, `unseen`): the figures who go home at dusk or in the wet
  (kite flyers, the bubble child, the swing's, the leapfrog pair, bathers, skaters, the washerwoman, the stone-skimmer)
  appear and leave only where you cannot see them -- 40 m off, or out of view -- judged where they stand (or, hidden,
  where they will appear). Before, only distance counted: they popped away in front of you in the rain, or a skater
  kept skating on thawed ice while you stood by watching. The washerwoman and the skimmer used to blink out at once.
  The night watchman does the same (judged at his height on the wall walk). Groups go together with `party` /
  `partyToPlay`, all out or all home while no part of them (a sphere r metres round their middle) is in view: the
  juggler and his crowd, the fire's sitters and its dancing couple, the shepherd with the flock and the dog; the
  wedding starts and ends by the same `unseen` test. On the world's first frame everyone just takes their place (and
  the bonfire starts burning or cold), so you do not arrive to an empty show. Fixed with it: a figure never hidden
  before has `an.hidden` undefined, which the old `hidden === out` test never matched -- kite flyers never went home.
- **Home at dusk, and in the rain** (tag.js `send`, index.html `tagPlanTick`, TAG_HOME; village-life.js `homeWay`): the
  children at tag no longer vanish in view at nightfall. Once the dark passes TAG_HOME (.3), or it rains, the game ends
  and each runs home along the streets (the router's way to a house door, `TAG.way` 2.3 m/s) and goes in there; in the
  morning, or when it clears, they come out of those doors and the game takes up. On the world's tick, from the
  world's clock: the same in a shared world. On a dance day they walk to the maypole (mode "held") and the dance
  starts when all are there, on its own clock; after it the game takes up from where they stand -- they used to jump
  from the ring to the green when it started to rain.
- **Rain sends people in** (village-life.js RAIN, the world's `isWet` and `roofed`): when it starts to rain, the
  villagers working or idling under the open sky -- the fields, the market, the green -- take their next decision within
  a few seconds of each other (`stagger`), hurry (`hurry` 1.35) to a free place to eat or home, and
  stay while it rains; walking in it by day with nothing in their hands, they hold both hands over their heads (the
  `cover` gesture). When it clears they go back to their day.
- **Life on the wall** (index.html SENTRY, WATCH, `wallStep`; pigeons.js on `perch` parts): by day a SENTRY in the
  guard's kit walks the wall walk, stopping every `every` metres (34: the towers' spacing) to look out over the field
  for 5-11 s, a hand shading his eyes, facing away from the town; at night the watchman walks it with his lantern as
  before. Pigeons settle on the battlements: the crenellation's merlons are `perch` parts (their share of birds .06),
  their tops ridge lines the pigeons land on (architecture.js), as on the roofs. Both walk the walk's MIDDLE, town.js
  `frame.walkIn` in from the wall's line -- between the field parapet's inner face and the town-side rail, from the wall's
  own `fp` and `ri` (they walked a metre in: on the rail).
- **Up the towers** (index.html SPIRAL_STEER): every wall tower can be climbed from its walk door up the spiral stair to
  the platform. On the stair the view is steered round with the treads within `from` (.9 m) of the axis, at most
  `most` (.2 rad) a frame, and kept on the stair's walking line (`keep` a frame per metre off it): near the newel the
  view used to spin, and a walker drifted out to the wall and stuck at a window's shutter.
- **Hide and seek** (hideseek.js HIDE; index.html `hideSpots`, `seenFrom`): by day in the dry, come up to the two
  children at leapfrog and click: you count twenty seconds while each runs off along the paths to a place you cannot
  see from where you stand (round a house's corner, behind a haycock: a crouched child there hidden from your eyes by a
  wall or a prop) and crouches. Then go and find them -- a child is found within 1.8 m, or when you look at it within
  7 m with nothing between; it laughs and runs back to where you counted. All found, or three minutes gone (they come
  out by themselves), they go back to leapfrog. On the frame's clock: the game is yours alone.
- **The market by the season, and its crier** (items/furniture/stall-season; index.html stallSeasons, CRY): the
  greengrocer's and the fruiterer's counters show the season's produce -- radishes, leeks and spring onions in spring;
  peas, beans, cucumbers, strawberries and cherries in summer; cabbages, carrots, beetroot, plums, apples, pears and
  grapes in autumn; what keeps (leeks, onions, parsnips, cabbages, apples, pears) late in the year -- Old World produce
  only, as the market stands in every period. Each season's wares for both stalls are one item, built once; the
  season's is shown. Now and then (every 10-26 s) by day in the dry, when you are within 38 m, a vendor at their stall
  calls out their wares in the people's language ("Frisches Gemüse, frisch vom Feld!").
- **Chores of the seasons** (index.html CHORES, `choreTick`, `choreMiss`): someone at the season's work with its things
  about them, by day, not in the rain, out and home out of your sight. While the river is frozen hard, a man FISHES
  THROUGH THE ICE beyond the skaters, sitting on a stool by a hole cut in it (items/components/ice-hole), jigging his
  rod over it (the `jig` gesture). In autumn a man SPLITS LOGS at a farmhouse's chopping block (items/furniture/
  woodpile: the stump, a round on it, the billets stacked beside; there all year), the axe in both hands up over his
  head and down (`split`). Once the corn is cut, a HARVEST WAGON stands in a grain field heaped with sheaves (the cart
  bodies' load 5, items/tools/sheaf -- never on the road; it stands there overnight) and a man pitches more up onto it
  with a fork (`pitch`). A chore's place is the first of its candidates whose points are all open ground and claimed by
  nothing else; `__dbg.choreWhy(name)` says why each candidate would not do. A tool's tilt can be the holder's own
  (tools.js holders' `follow`): an item worked by what reaches up out of the hand -- the rod over the hole, the axe
  coming down on the block, the fork -- tips forward as the forearm lifts, where a spade's blade swings forward.
- **Ground claimed** (index.html `claim`, `claimedAt`, `lintPlaces`; test/worldlint.py): every activity laid out on
  open ground claims it -- the green, the kites, the bubbles, the spots by the river (the washerwoman's, the skimmer's,
  the bathers': `wet`), the pasture, the fire, the snowman, the swing, the leapfrog line, the sled run, the chores --
  and nothing later is laid out over a claim (`clearOfStands`). `python3 test/worldlint.py [SEED ...]` loads worlds one
  at a time (the cached seeds by default) and checks every claim's ground, a metre apart along it and round it at its
  breadth, for walls and yards, water, the land's edge, tree trunks, props not its own, and other claims.
  A chore placed on a site's own ground by design (`own`: the harvest's cart in its grain field) claims `own`, and the
  check counts only walls and posts there, not the site itself -- in autumn it was flagged as all in a building or yard (2026-10-24).
- **Snow on the roads** (paths.js trackFrag `snow`, grass.js GROUND_SNOW): the roads used to stay bare brown in snow
  with a bright green verge along both edges. Now the verge whitens with the meadow, and the track is trodden snow --
  patchy, the wheel ruts left brown; frost rimes the verges too.
  And the open-air sites -- the market, the farmyards, the bridge -- declare it (their finish's `open: true`): their
  surfaces and the items on them (the stalls' awnings and counters) take snow at any height, where a building's
  take it only well above the ground (its floors are indoors).
- **Placed by rule, checked against the buildings** (index.html `hitsBuildings` -- the buildings' part of `collides`,
  usable from the start -- and `openStand`: no building part there and nothing lower than 3 m overhead): the juggler's
  spectators take the nearest open spot on their ring (one used to stand inside a market stall, behind its counter; one
  with nowhere open is left out), and trees, bushes and hedges are never planted in a wall or a fence. Checked over
  three worlds: every placed figure and prop clear (harness game/placed.js).
- **Props you bump into** (index.html `propCols`, checked in `collides` beside the tree trunks): circles placed with
  the props that stand in the open -- each haycock (summer only), the snowman (while it stands), the swing's four legs;
  you used to walk straight through them.
- **Windows on the wall's face** (index.html `wallOuter`, SHUTTER): the window markers stand in the wall's middle and
  say nothing of its thickness, so each window's outer face is measured once at load (a ray from outside just under the
  sill). Its flower box sits just outside it (0.15-0.33 m out, by wall), not a fixed 0.33 m (a box on a thick wall sat
  inside the window's reveal); its SHUTTER hangs on that face -- closed over the opening from outside, and open it
  swings right back flat against the wall (SHUTTER.open, 173 degrees; it used to stick out of the reveal at 109) --
  and its night glow is drawn in front of the closed shutter (nightglow.js: the leaks round it and its cut heart).
  Glass casements stay in the wall, opening as before.
- **Terrain seams closed** (terrain_data.js roadTileData `nb`, 2026-10-23): the tiles a road touches are built at the
  finest level and cut along the roads, but they did not know their neighbours' levels -- beside a coarser tile on a
  slope their border followed the ground while the neighbour's edge was a straight chord, and slivers showed along the
  join (measured: 34 points along the borders disagreeing by 5-13 cm). Their border vertices now take the coarser
  neighbour's chord, as ordinary tiles' always did; the same measurement finds none.
- **No trees in the streets** (index.html `offRoad`, 2026-10-23): the woods' trees keep 2 m off every road and the
  scattered bushes 1.2 m (they used to check the sites and the water only -- a bush could stand in a town street); the
  hedges use the same check.
- **Hedgerows** (index.html buildFlora HEDGE, `hedgeSpots`): the country lanes (routes 1.4 m wide or more, not the
  carts' turning loops) are hedged on both sides outside the town's walls -- a bush of 1.5-2.1 m every 2.1 m, 1.6 m
  off the lane's edge, in runs with gaps (a fifth left open, each gap 2-6 bushes long); never on another road, in water
  or on a site. Seeded by the town (their own stream: the woods' and meadows' draws unchanged), rebuilt with the
  season like every bush; same herd and leaf cards (no draw of their own; ~220 bushes). The children's green is found
  clear of them (its search rejects a spot with a hedge within its radius + 3 m).
- **Riders**: a person in riding pose fused onto a horse skeleton, patrolling
  one grand tour of the whole path network; loose horses roam free and can
  be mounted. Where a rider sits is ONE placement (index.html `riderOrigin` /
  `riderEye`, from the saddle `fuseRider` hangs the fused riders at): your
  eyes when you ride anything -- a horse or a diplodocus -- your own body on
  the saddle, a peer's rider and a clone all sit there. Your own body is
  placed right after the move, before its head and the bow read it.
  The fused rider's horse is drawn SCULPTED like a loose one since 2026-11-08 (its body carried in the fused
  definition's `sculpts`, bodyspec.js `sculptPart`; engines.md "A sculpted body inside a bigger figure") -- it was
  plain pills before, and so were the cart teams and the centaur's horse.
- **Riding** (2026-11-08): the mount and your eye stand at `rideY`, eased toward the ground under them -- a bumpy
  track jolted both. HOW IT FEELS (2026-11-09): the mount bobs with its gait as any walker (on 2026-11-08 a ridden one
  did not, and rode dead under a level view), and the rider absorbs the bob as a seated body does: hips with the saddle,
  trunk .45 of it, neck and head .2 (people.js pose "ride" -> skeleton.js `bobK`, a part's own share of its figure's
  bob; your own rider figure hangs on its mount's bob through `an.bobExt`); your eye takes the head's .2 (`RIDE_FEEL.eyeBob`),
  and the view sways in step with the stride -- pitch ±.5° twice a stride, roll ±.3° once, from the mount's `gaitPhase`
  and `gaitAmp`, scaled down as it slows and gone when it stands (`CONFIG.rideFeel` = { eyeBob, pitch, roll }).
  The larger beasts that had no `mount` can be ridden now: the moose, the bison, the
  stegosaurus, the desmatosuchus, the cerberus, the ostrich -- and the PEGASUS and the GRIFFIN, flying (E up, Q down,
  as a dragon; docs/motion.md "A sky steed ridden": their wings fold by PERCH and their legs tuck as when they fly on
  their own; mounting one puts its own flights off). A mount must be on your level to be mounted (a pegasus circling
  overhead is not).
- **Water mill** (`assets/architecture/village/watermill`, code/tools/archgen/riverside.py): a 9 x 6.5m stone
  mill house with a 6.1m undershot wheel standing off the river wall on a
  piled frame, its axle only .5m above the floor so the paddles reach the
  stream 2.35m below (the wheel turns at flow speed over radius, bottom
  running with the current). Inside, walkable: the axle's pit wheel turns
  in a fenced pit cut through the floor and drives the wallower on the
  upright shaft; the runner stone turns over the bedstone on the hurst
  frame under a hopper, meal runs down a chute; wheat waits in sacks by
  the door, flour leaves in barrels along the wall. The door opens east
  onto the riverside street.
- **Fire**: a hearth's fire is live -- a handful of cones that sway, stretch and flicker in a vertex shader on
  the render clock (far faster than the water), yellow core to orange tips; any building may export `fires`
  (a definition's `fire` markers) and get one.
- **Riverside street**: a 1.5m track along the north bank 4m up from the water, from the lake path to the
  mill's door, then on round the landing yard to the bridge's north ramp.
- **Stone bridge** (`assets/architecture/village/bridge`, code/tools/archgen/village.py): 35m west of the basin
  a three-arch bridge crosses the river, built to the river's width where
  it stands. The middle arch (4.3m radius) springs .3m over the water, so
  its crown clears the barge and its boatman by more than a metre; the side
  arches reach the abutments on the bank lines; two piers with cutwaters
  stand on footings below the bed. The 4.4m deck sits 2.9m over the banks
  behind .95m parapets, reached by 14m stone-faced ramps (11.7 degrees) at
  either end, all walkable through its `floorY`. The barge passes under it
  coming and going. Roads: from the mill west along the quay, round the
  landing yard, up the north ramp; down the south ramp into the town's bridge street.
- **The town** (`town.js`, 2026-09-27): a walled market town on the south bank at the bridge's head, and its
  farms over the river -- laid out and styled by the world's seed, built of the village definitions alone
  (`assets/architecture/village`, docs/arch.md "The village"). The seed draws a STYLE first -- timbered (framed
  upper storeys over plastered or stone ground storeys), stone (grey ashlar or rubble under slate), brick, or
  plastered -- and every building shares it: one stone for the walls, the church, cellars and flagstones, ONE
  roof covering for the town (its church, towers and most houses; since 2026-10-23 about a third of the houses --
  town.js `roofAt`, by a hash of where they stand -- wear another of the style's roofs, a town re-roofed over the
  years: red tiles among the slates), one wood, two or three plasters and one or two timber colours the houses
  choose among, the house kinds the town favours, and the tops of its church tower (spire, pyramid, saddleback,
  onion, battlements), its wall towers (open behind merlons, or a room under a cone, an ogee bell or a tent
  roof) and its gatehouses (hipped roof or battlements). `?townstyle=timbered|stone|brick|plastered` forces one.
  THE PLAN: the main street runs east-west 30m south of the bridge's foot from the west gate to the east gate;
  the bridge street runs from the south ramp's foot past the square to the south gate; the south street 36m
  beyond the main street, two lanes between them. Every house faces its street, set 1.2m back from its edge,
  eaves-drip alleys between them and now and then a passage to the yards; each is its own definition --
  frontage, depth, two or three storeys, pitch, jetty, a cellar or not, turned to its street (`yaw`) -- and its
  own look within the style. Eight of them on the main and bridge streets are SHOPS (the ground storey an open
  arch, a trade's furniture in the front room and its worker at it: smithy, bakery, pottery, weaver, tailor,
  carpenter, cooper, butcher). The SQUARE at the bridge's head holds the market (stalls, market cross, vendors)
  and the fountain; the INN (`tavern`: the eaves house at its largest, a cellar, the tavern room with the keeper
  at the bar and two tables of guests) faces it from the east, the CHURCH (`church`: nave, chancel, west tower
  with a spiral turret to the belfry, pews, the altar and the priest) from across the main street, its door in
  the tower toward the bridge street. The fisherman's hut stands on the bank east of the square (its jetty, and
  the fisherman's boat: rowed out, fished from, rowed back on the sim tick like the barge).
  THE WALL: west, south and east, open to the river; a gatehouse where each street leaves (the west and east
  gates watched: two soldiers in mail and steel caps outside each, armed out of the watch's kit -- a spear or a
  sword and a shield, a halberd, a bill, an axe, a crossbow, a musket (assets/items/kits/guard, docs/items.md) -- the
  gatehouse's `guard` markers), a round tower at each corner, at each river end and between, every stretch at
  most 34m. The walk runs along the top all the way round -- behind the towers (their doors face it), through
  the gatehouses' upper storeys -- behind a crenellated parapet on the field side and a low one on the town
  side, which run into the corner towers and meet the gatehouses' faces; a flight climbs to it beside each gate.
  The towers between FLANK the wall, as they were built (town.js FLANK, from the assets' R and T): out from its field
  face, their backs where the field parapet's inside runs, so the walk passes each full width with the tower's door
  on it, the crenellated parapet runs into the tower (flankStop) and the town-side balustrade runs on behind it,
  one post where two walls' meet. They used to stand astride the wall's outer face, taking half the walk, with
  both parapets stopped 2.8 m short of them -- no balustrade there at all. The corner and river-end towers stay
  astride: they close the wall's turn and its end.
  THE LONGHOUSE: 3m walls under a thatched shell roof, a boarded loft over the whole house at the eaves (a stair up the
  middle under the ridge, a smoke hole over the hearth), arched doors in both long sides.
  THE FARMS: over the river, two longhouse farmsteads west of the bridge road (a farm track from the north
  ramp's foot along their doors) and one east of the landing on the quay road, each with its plots in rows
  behind it: rye and barley (14 x 12m), cabbage, beans on poles and garlic (12 x 10 / 10 x 8m), the plowed
  field, three rows of currant bushes, the orchard (apples and cherries on a 5m grid), the pig yard (a
  pigsty with lean-to roof, trough and a wallow of trodden mud in overlapping rounds with a wet, darker middle, the rest of the yard rooted bare -- `scratched`, as the hen yard's), the hen yard (a hen house on legs, the ground scratched bare -- `scratched`, dry earth in overlapping rounds over most of the pen, palette `dust`), the stable yard (the ground trodden bare before the stalls and from the gate -- `scratched`; a stable
  block with four stalls, a trough, a hitching rail, hay) and the beekeeper's garden -- five pigs, eight hens
  and four horses in their yards, penned by their own ranges. The hen yard has a rooster too (the chicken's `rooster` variant; the dawn crow -- ROOSTER -- now comes from him,
  wherever he is in the yard, and he crows now and then through the day too, every three to seven minutes), and the hens and
  the cock go in at dusk and come out in the morning (index.html roostTick, `hidden` while out of sight). By day a woman
  feeds them (CHORES `feed`: the basket on her arm, the `scatter` gesture -- people.js -- casting the grain: GRAIN, a few dozen specks arcing from her hand
  to the ground in time with the swing, one small instanced mesh placed each frame -- only during a bout: inBout,
  the one clock the lure reads too), and the hens gather round her feet; in the pig yard a farmhand tips out a bucket of slop
  (CHORES `slop`, the `pour` gesture) and the pigs crowd to it; in the stable yard a stable-hand forks hay (CHORES
  `hay`, `pitch`, `lureR` 2.6: the horses keep a wider ring). A chore's `lure` names a yard (its fence's `yard`):
  choreLureTick lures that yard's animals that `beg` to places of their own round the worker (begStep's lure, as the
  ducks to a splash) -- in bouts (`FEED.bout` seconds in every `FEED.cycle`, each chore its own moment; the worker's
  swing, `an.work`, eased in for a bout and out after it); between them they wander (the pigs: 5.3 m round the farmhand, 1.8 m in a bout, 7.6 m after it). Chores may name a working kit (`outfit`: wardrobe.json `farmhand` -- the slop, the woodchopping,
  the harvest -- and `farmwife`, the hens' feeding) -- medieval kits, so only in a period that dresses in the default
  style (periods.json `dress` with ""): an Egyptian or a Roman farmhand keeps his period's own dress. The chicken now `beg`s too: it comes to its fence when you stand still near. Each farm's side track runs past its plots' real east edge (2026-10-24: a pair of plots
  reaches 1.5 m plus its own width each way; half their summed widths put the track inside the hen yard's fence), and
  the second western farm moves west if its track and plots would run into the first's. The currant bushes and the orchard trees are
  PLANTS, not building parts (`plants`: the flora builder grows them with the woods' `makeBush` / `makeTree`);
  fields are tilled slabs whose crops are shader cut-outs, so a field costs a few dozen boxes. Nothing in a
  field obstructs walking.
  A PERIOD'S ORCHARD (2026-11-30, periods.json `town.orchard`: { name, trees }, a tree `[species, k]` grown k times
  the orchard's height): the same grid in the land's own trees -- an olive grove in Greece, olives and vines in Rome,
  olives and figs in Byzantium, figs for the Ottomans, dates on the Nile, dates and oranges in the Islamic world,
  plantains and coconuts in India, persimmons in China and Japan, cacao and avocado with the Maya; medieval, Russian,
  industrial and modern Europe keep apples and cherries. town.js makes it `orchardGrove` from the cached orchard.
  THE FARM WELL (2026-11-30, assets/architecture/village/well.json): the first farm's plots have a well between the
  pig yard and the vegetable fields in every period -- a dry-stone drum and rim, two posts with a windlass, crank and
  rope under a little thatch gable, a bucket on the rim, the water down the shaft (a `flow` pool), a place to draw it;
  town.js `farmFinish` (the farmyard's rubble and wood). Open air: no wall shade, rain falls on its yard.
  THE SHADUF (village/shaduf.json + items/tools/shaduf, same day): where the period lifts its water by a counterweighted
  pole -- Egypt, India, the Islamic town (periods.json town `farm: { "well": "shaduf" }`: a period's `farm` swaps a plot
  for its kin, as `without` drops one) -- the well shaft, two mud pillars and a crossbar, the pole with its clay weight,
  rope and bucket over the water, a basin and a channel off to the fields. Built only where swapped in; open air.
  THE MILPA (village/milpa.json + items/tools/maize-plant, same day): the Maya farms' field where Europe's grow rye and
  barley (Maya `farm`: ryeField and barleyField -> milpa; `without` also drops the haystacks and the dovecote) -- 63
  maize plants in hills, squash between, two places to tend it. town.js marks it `farm` (BUILDINGS.milpa.farm: land the
  farmers work, as a crop field or the orchard), so the farmers pick there. items/food/corn's era now reaches back to
  the first maize (-5000).
  THE RICE PADDY (village/paddy.json + items/tools/rice-clump, same day): China's and Japan's rye and barley, India's
  rye -- four flooded basins between earth bunds, 168 transplanted clumps (some ripe, their panicles drooping), two
  places to tend it on the bunds. The water is a `flow` of the new kind `sheet` (index.html: a rectangle of the pools'
  water, `r` half its width, `h` half its depth). Egypt's rye is barley now (`farm` may swap one plot for another).
  THE PRESS YARD (village/press-yard.json, 2026-12-01): a Greek, Roman or Byzantine farm presses its olives where the
  bean field was (periods.json town `farm` beanField -> pressYard, world/farms.json kin) -- items/tools/olive-press (the
  stone press bed and settling vat, the stack of rush baskets, the lever beam between its uprights hauled down by the
  windlass, the weight stone) on a stone floor, oil amphorae and baskets, two places to work. periodcheck now builds
  every kin a period swaps in (town.js buildFarmKin with a stand-in style) instead of looking for a file by the kin's name.
THE VINEYARD (village/vineyard.json, 2026-12-01): the same farms grow vines where the currants were (`farm` berries
  -> vineyard, farms.json kin, `farm`) -- five rows of items/tools/grapevine (stake, gnarled trunk, two arms, the canopy,
  bunches beneath) with an end post at each row's head.
THE CIVIC BUILDINGS (2026-12-01): periods.json town `civic` lists a town's public buildings, each placed in the first
  street plot it fits (in order), turned to its street like a dwelling, its site keyed by its name, role "civic" (no
  one's home); a new one is a village asset and a finish of one name, and a line in periods.json. The BATH HOUSES -- Rome's
  BALNEUM (village/balneum.json: a hall under tile, an apse with its half dome, the plunge pool, benches), the Islamic
  HAMAM (village/hamam.json: a flat-roofed stone hall, the great dome on its drum over the navel stone, two small domes,
  basins), Russia's BANYA (village/banya.json: a log hut, the stone stove and chimney, the high bench, a tub, the
  woodpile), Japan's SENTO (village/sento.json: a timber hall under a hipped-and-gabled tile roof, the noren over the
  door, the deep tub and the washing stools, the boiler house and its tall chimney). Beside them the Maya BALLCOURT (village/ballcourt.json: the
  playing alley between two masonry structures of bench, slope and platform, a stone ring high in each wall --
  items/furniture/ballcourt-ring -- three marker stones, the end zones; no door). Greece's STOA (village/stoa.json: nine columns under
  the architrave and a lean-to roof, back and end walls, a bench), Egypt's GRANARY (village/granary.json: a walled
  yard, four domed silos with their hatches, the stair to the wall top, sacks, the scribe's table), China's DRUM TOWER (village/drum-tower.json: a
  high brick base with its gate and side stair, a chinese-hall on top over items/tools/great-drum), India's MANDAPA rest
  house (village/mandapa.json: a plinth and steps, twelve pillars under a flat roof and chhajja, two chhatris, water
  jars, travellers sitting). The medieval TOWN HALL (village/town-hall.json: an open market arcade on stone piers, the
  council hall above under a steep gable with pointed windows, a bell turret on the ridge with items/tools/bell) takes
  a main-street house. Byzantium's FOUNTAIN HOUSE (village/fountain-house.json: a marble basin fed by three spouts,
  four columns, a small dome), the industrial FIRE STATION (village/fire-station.json: two engine doors, the crew's
  storey, the hose tower, items/modern/carriages/steam-fire-engine inside), the modern SCHOOL (village/school.json: two
  storeys of classrooms, desks, the canopy, flagpole and bike rack). Every period now has one. A civic building's
  door marker faces the street at +z (as a dwelling's); towncheck fails one turned the wrong way (its path runs
  through it).
PERIOD YEARS (2026-12-01): every period has an `era` ("-800--146", "1914-today"); test/periodcheck.mjs fails a house,
  inn, civic building, shrine, farm kin or boat whose asset's `era` does not overlap it (test/era.mjs: the era parser the
  furnishing check shares). The shrines and farm kin carry their own `era` and `region` (jinja, masjid, mandir, miao,
  naiskos, egypt-chapel, maya-temple, milpa, paddy, shaduf, noria, press yard, vineyard); the generic village pieces
  none (always). test/furnishcheck.mjs reads the village buildings' items against their era too (the mandapa's water
  jars were Greek amphorae: now storage jars).
THE FISHERMAN'S BOAT (2026-12-01): the period's `boat` is set on the water by its `waterline` marker (the ships drawn
  from the stern, x = 0 .. L -- skiff, sampan, reed boat, dugout, fishing boat -- had sat their waterline's height up
  and the fisherman behind the stern, on the fisher boat's numbers); the rower's places (thwart, oarlocks, rod, stern
  lantern, bottom boards) from the boat's `rower` marker (the fisher boat has one), else from its `helm` and breadth
  (boatrig.js boatRig). test/boatcheck.mjs rigs every period's boat (and any ship named: `node test/boatcheck.mjs
  items/ships/felucca`) and fails a seat under water or off the hull, oarlocks or boards past it. A boat without a
  `rower` marker has its breadth at the seat measured from its own vertices (boatrig.js hullBeam: not its bounds, which
  take in oars, floats, paddles); a kayak's paddle across it still reads as hull -- give such a boat a `rower` marker.
  Browser check owed. Each its finish finishes/<bath> (drawn ahead with the town's). A town of town houses (the Ottoman hamam) gives
  up, for each, the first house on the main street whose plot has the room -- between its neighbours, no deeper than the house,
  not a shop.
THE CHARCOAL CLAMP (village/charcoal-clamp, 2026-12-01): the collier's burning -- an earth-skinned drum and a turf cap
  2.1 m high with its vents and top hole, the collier's turf hut, woodpiles, spade and rake on a black hearth. A plot of
  its own on the outermost western farm (world/farms.json kin `charcoalClamp`: only where the land has room), dropped by
  modern, Egyptian and Maya towns (`without`). A kin's `finish` may now be a finish asset's path (finishes/charcoal-clamp:
  earth, turf, charcoal), besides { stone, wood } or the yard's.
THE LIME KILN (village/lime-kiln, 2026-12-01): a battered limestone kiln 3.6 m high, its sooted draw arch to the yard,
  the pot open at the top, a stair (a `flight`) and stage behind for charging it, the stone heap, woodpile, lime sacks
  and the burner at the arch; the yard white with lime (finishes/lime-kiln). A plot on the second outer western farm
  (world/farms.json kin `limeKiln`, where the land has room); the modern town drops it (`without`).
THE SAWPIT (village/saw-pit, 2026-12-01): planks before the sawmill -- a log in its bark on two trestles, the top
  sawyer's spot on it (2.36 m) and the pitman's below on the sawdust, the long pit saw (items/tools/pit-saw: blade,
  tiller, box handle) through the cut, a ladder (items/tools/ladder, `lean` 23) up, the waiting logs, the planks stacked
  on stickers to season, the felling axe (finishes/saw-pit). A plot beside the charcoal clamp on the outermost western
  farm (world/farms.json kin `sawPit`, where the land has room); dropped by the modern town, the Maya's (no metal saws)
  and Egypt's (the log lashed upright to a post) -- and the Greek's: pit sawing is Roman (from c. 100 BC), which
  test/periodcheck.mjs now catches: every farm kin a period's layout places (not swapped, not `without`) must be of
  the period's time by its asset's `era`, as the swapped-in kin already had to be.
THE CISTERN (village/cistern, 2026-12-01): the Byzantine town's second civic building (after the fountain house; 31
  homes to 30) -- a brick chamber sunk 4.4 m (`site.dig`, its walls a square `ring` whose top is the rim), nine marble
  columns standing in the water, the stone roof at street level (two slabs: the stairwell left open on the west), a
  walkway along the west wall at -3.2 and the stair up to the rim (a flight's top must reach the rim: 16 steps of
  0.28 from z -0.5 meet it at 4.0), a parapet along the stairwell, a marble well-head on the roof with its bucket;
  one drawing water above, a visitor below (finishes/cistern).
  With it every period's town has two civic buildings or more.
  WHY A CIVIC BUILDING MAY COST A HOME (looked into 2026-12-01): town.js `row` gives it no house plot -- it takes its
  own width along the street (+0.6, then a gap of 0.8-2.4) and the next house follows; what a stretch has left at its
  end is shared out between its buildings. A home goes only when that width pushes the stretch's last house off its
  end: 0 or 1 a town (the krene, xitai, nilometer, palaestra, playground none; the others one). Land used, not
  wasted -- no 'small plot' path wanted.
THE CHASOVNYA (village/chasovnya, 2026-12-01): the Russian town's second civic building (after the banya; 32 homes
  to 31; the town has no shrine, and this is its chapel) -- a log cell (a `tiered` storey as the banya's: door side "s"
  is +z; its gable's ridge runs z, at 5 m for w 3.6, pitch 48), a drum astride the ridge, an onion `dome` (head onion:
  r 0.55 rises ~1.5) and the eight-pointed cross, the icon on the east wall with the candle stand before it; two
  praying, the keeper (finishes/chasovnya).
THE BANDSTAND (village/bandstand, 2026-12-01): the industrial town's second civic building (after the fire station;
  31 homes to 30) -- a brick octagon 1 m high (`column`, sides 8), eight cast-iron columns on its vertices ((k + 1/2) x
  45 degrees from +z, as build.js planPoints lays a polygon), rails on seven sides (a box at angle t from +z at yaw t
  runs along that face), the front open for the steps, a frieze, an ogee `dome` and a finial; a fiddler (the bard), a
  flautist, the bandmaster, the drum, listeners below (finishes/bandstand: a dome is no `surface: "roof"` -- a rule
  with that filter leaves it bare).
THE PLAYGROUND (village/playground, 2026-12-01): the modern town's second civic building (after the school; no home
  lost) -- a 12 m square in picket fence (components/fence runs along +x from its `at`; at yaw pi/2 toward -z), the
  gate in the front; swing set, slide and seesaw (items/toys) on red surfacing, a sandpit in a timber kerb (a square
  `ring`), two benches, a bin and a lamp (items/modern/street); parents standing, two sitting (finishes/playground).
  Made of items only, no geometry of its own but the kerb and the ground: the way for a modern civic place.
THE BATHHOUSE (village/badestube, 2026-12-01): the medieval town's second civic building (after the town hall, which
  is the market hall too; 31 homes to 30) -- the Badestube: an `enclosure` on a rect plan (faces: 0 front +z, 1 +x,
  2 back -z, 3 -x; windows by `pattern` n, the door as face 0's `middle`) on a stone sill, the stove heaped with
  stones and its chimney through the roof, tiered sweating benches on the back wall, two round wooden tubs (`column`
  parts) with water in them; the Bader, sweaters and bathers sitting, one waiting (finishes/badestube).
  A GABLE ROOF at yaw 0 has its `length` along z, its ridge running z: for a ridge along x, yaw pi/2 (the forica's
  roof was turned so, 2026-12-01 -- it had left the side walls' tops 0.4 m out from under it).
THE FORICA (village/forica, 2026-12-01): the Roman town's second civic building (after the balneum; a domus given up,
  8 homes to 7) -- Ostia's public latrine: a walled room under a tiled gable, the marble bench round three sides at
  0.55 (`sit` spots on it, the seats dark inlays), the water channel at its foot (a `flow` sheet), a basin with its jet
  in the middle, the door in the street front, an attendant (finishes/forica).
THE SEBIL (village/sebil, 2026-12-01): the Ottoman and the Islamic town's second civic building (after the hamam; one
  house each given up) -- an octagonal marble kiosk on two octagonal steps (`column` parts of 8 sides), its eight faces
  one `ring` (count 8, polygon) whose arched openings carry unglazed `bars` tracery: the bronze grilles ("kiosk
  tracery", its own part to finish); a wide eave, a drum and a lead dome, a gilt finial; the attendant inside, two
  drinkers on the plinth at the grilles (finishes/sebil). A grilled window anywhere: `tracery: {style: "bars"}`, glass false.
THE FIRE LOOKOUT (village/fire-tower, 2026-12-01): the Japanese town's second civic building (after the sento) -- the
  Edo hinomi-yagura: four 10.2 m posts tied at 2, 4 and 6 m, the platform at 8 m with its rail, a pyramid roof on the
  posts, the alarm bell (items/tools/bell) hung from a beam under it, a ladder (items/tools/ladder, n 28, lean 0)
  straight up the front, fire buckets at its foot; the watchman on the platform, a fireman below (finishes/fire-tower:
  wood patterns are `timber/...`, there is no `wood/` family and no "weathered" palette -- finishcheck names them).
THE PALAESTRA (village/palaestra, 2026-12-01): the Greek town's second civic building (after the stoa; no house lost)
  -- 12 x 14: a walled sand court, a Doric colonnade round it, four `shed` roofs over the porticoes each falling to the
  court (a shed at yaw 0 is high toward +x, at pi toward -x, at pi/2 toward -z, at -pi/2 toward +z), the gate in the
  street front; two wrestlers, the trainer, elders on two marble benches (the bench item is 1000-1800: furnishcheck), one oiling in the west portico (finishes/palaestra).
  Every period now has two civic buildings or more but the bath towns (roman, japanese, ottoman, islamic, russian), the
  medieval, byzantine, industrial and modern ones.
THE NILOMETER (village/nilometer, 2026-12-01): the Egyptian town's second civic building (after the granary; no house
  lost) -- the stairwell kind (Elephantine): a 4 m square shaft dug 4.2 m (`site.dig`), its walls and the paved rim each
  one square `ring` as the stepwell's, a stair down the west wall to a corner landing at -2 and on up the north wall
  (a flight's `at` y is ADDED to its `base`: write y 0 and the heights in base/top), the water at -3 over the lower
  steps, seven cubit marks on the east wall facing the reader on the landing, the scribe at the rim (finishes/nilometer).
THE OPERA STAGE (village/xitai, 2026-12-01): the Chinese town's second civic building (after the drum tower; no
  house lost -- the siheyuan's plots have the room) -- components/chinese-hall with a `build` list (platform, columns,
  architrave, brackets, roof, ridge: no walls, no steps), its platform the stage at 1.2 m, a painted screen at its back,
  a side stair rising west onto it (a flight at yaw pi rises toward -x); the paved yard before it with six benches,
  sitting spots on them, two standing at the back; on the stage a singer, a pipa (the bard) and an erhu (finishes/xitai).
  A hall component without its walls is any open pavilion: a stage, a well pavilion, a market hall.
THE KRENE (village/krene, 2026-12-01): the Greek town's square fountain (periods.json town `fountain`; it had the
  Roman lacus) -- a Doric porch in antis on the square's 8 x 8 paving (`square` 4, as every fountain): two columns
  between the antae, entablature and a low pediment roof, the draw basin behind a marble parapet fed by three lion
  heads (three `jet` flows into the `sheet`), the bucket on the parapet, the fetching spots, the bard (with a lyre) and
  the neighbour where the lacus has them (finishes/krene).
  Fixed 2026-12-03 in a review of every period's fountain: its columns were plain drums with `taper` 0.15 (the top's
  share of the foot: a spike), now a Doric colonnade with capitals; and its jets stood on the lion heads, rising up the
  wall -- a jet marker is where the water lands, `h` up to the mouth (as the fountain house, lacus and cesme have it).
THE TEMAZCAL (village/temazcal, 2026-12-01): the Maya sweat bath, the Maya town's second civic building (after the
  ballcourt, periods.json town `civic`) -- a plastered stone dome 1.7 m in radius on a stucco plinth, its crawl-in door
  (a dome `door`, `at` 0: toward +z, the street, as every civic building's front) 0.9 m high, the firebox against its
  back under a small dome with its stoke hole, a vent at the crown; firewood, a storage jar, a broom, the attendant at
  the door (finishes/temazcal). No `door` marker: no one walks in upright.
THE STEPWELL (village/stepwell, 2026-12-01): the Indian town's second civic building (after the mandapa) -- a baoli
  as at Abhaneri: a 6 m square pit, the ground opened over it (`site.dig`), its sides six walked terraces of 0.6 m, each
  ring 0.4 m narrower (each ring one square `ring` part: count 4, polygon, solid, rOuter / rInner the corners'
  radii = half-side x sqrt 2 -- 7 parts where 28 script-written boxes were, floorY the same), to the pool 3.8 m down (a `flow` sheet);
  the paved rim, a chhatri (components/chhatri, r 1, floor 1) on the back of it; a spot drawing water on the rim, a
  bather on the lowest terrace (finishes/stepwell: sandstone, a catch-all rule).
THE ASBAD (village/asbad, 2026-12-01): the Persian vertical-axis windmill (Nashtifan, Khorasan) -- a mud-brick mill
  house with its door, four tall piers over it, in each of the three bays a rotor of six reed-mat blades on an upright
  shaft (boxes at (cos a, -sin a) round it with yaw a: a box's yaw turns +x toward -z), the wind wall half-closing each
  bay on the windward side, the beam over the top; the miller's spot (finishes/asbad). The Islamic town's windmill
  (periods.json `farm` windmill -> asbad; it no longer drops the windmill plot). Its rotors stand still for now.
THE FERRY LANDING (village/ferry-landing, 2026-12-01): the town's river bank (periods.json town `bank`) where no other
  building stands there -- the Greek, Roman, Chinese, Japanese, Byzantine and Russian towns: a terrace on its rubble
  bank wall, a railed stair (a `flight`, its foot on the jetty, yaw -pi/2 rising toward the bank) down to a plank jetty
  on piles just above the water (params.water -2.21, as the ghat and the crane), the ferry moored alongside
  (items/ships/ferry-punt: a flat punt, ramps at both ends, rails, the pole on deck; `wl` 0.22), bollard and rope, the
  ferryman's boarded hut under thatch, the bell on its post to call him, a bench; the ferryman's spot on his deck
  (finishes/ferry-landing). The Maya (canoes) and the modern town (bridges) have none.
THE YAKHCHAL (village/yakhchal, 2026-12-01): the Persian ice house -- a mud-brick cone 11.5 m high (a `dome`,
  `trigonal`, its `door` at angle pi: a dome door's `at` is measured from +z toward +x, so pi faces -z) on a round step,
  the shading wall north of it with its end buttresses, and in its shadow the freezing pool (rim, plaster bed, a `flow`
  sheet), the ice cutter's spot on the frozen pool, cut blocks, straw sacks and the pick by the wall, the carrier's spot
  (finishes/yakhchal: mud plaster). The Islamic town's swap for the sawpit (periods.json `farm` sawPit -> yakhchal).
THE THRESHING FLOOR (village/threshing-floor, 2026-12-01): the round floor the harvest was threshed on, from the Greek
  aloni to the Indian khalihan -- 9 m of flags (a `column`, walked) ringed with 28 set stones, a post in the middle, the
  (the kerb a `spiral` of 28 since 2026-12-01: written out by a script before, each stone at angle t turned +t where
  -t was meant -- up to 77 degrees askew; a scan of every asset's rings found no other)
  straw spread in a ring, the threshing sledge on it (items/tools/threshing-sledge: the tribulum, a planked board with
  rows of flints underneath, its nose bent up), the grain heaped for winnowing with its basket and sacks, sheaves waiting
  by the edge, a haystack, the flail and pitchfork; a thresher's and a winnower's spot (finishes/threshing-floor). A plot
  on the outer eastern farm (world/farms.json kin `threshingFloor`, where the land has room); dropped by the modern
  town (the combine) and the Maya's (no draught animals, the maize shelled by hand).
THE FARMS' FRUIT (2026-12-01): the currant bushes (`berries`) only in the northern towns -- swapped (town `farm`) for
  the vineyard in Egypt, the Islamic and Ottoman towns (as in Greece, Rome, Byzantium), for the milpa in the Maya's,
  for village/tea-garden in China and Japan (five rows of tea clipped to flat-topped hedges, pickers with baskets;
  finishes/tea-garden; world/farms.json kin `teaGarden`); left out in India (`without`).
  The rye (`ryeField`) likewise only in the north: village/field-wheat (world/farms.json kin `wheatField`, its own
  finishes/field-wheat -- the rye's; the yard's floor rule would have given the same earth) in the Greek, Roman, Byzantine, Islamic and Ottoman towns -- painted with the rye's crop look,
  architecture.js's CROP_LOOK being hashed into pregen.
  A kin with no `finish` is dressed by the farmyard's (town.js yardFinish, exported): its walked floors take the earth
  rule, every other surface must be named in one of its rules (YARD_WOOD: the vineyard's `wire posts`, which were the
  default stone) -- test/periodcheck.mjs fails a kin whose surface no rule names.
  test/towncheck.mjs --list now also prints a town's square extras, its waymark and its farms' plots by name.
THE WAYMARK (periods.json town `waymark`, 2026-12-01): a village asset town.js sets 1.8 m off both ways from the corner
  where the farm track turns west off the bridge road, where the ground has room -- village/fingerpost
  (items/furniture/fingerpost: an oak post, a gable cap, two painted arms, one back to the bridge, one along the track;
  medieval, Russian, industrial) or village/milestone (items/furniture/milestone: the Roman road's column on its base,
  its inscription to the road; Greek, Roman, Byzantine). Its look is its item's (no finish); test/periodcheck.mjs asks
  it to be a village asset of the period's time.
THE SQUARE'S OWN (periods.json town `square`, 2026-12-01): village/market parts outside its default build, added by
  town.js to the market's build list (to the churchless list where the town has no church) -- `stocks`
  (items/furniture/stocks: two oak posts, the ankle boards with their holes and the hasp, a bench behind, by the
  cross) and `maypole` (items/furniture/maypole: 8.7 m, white, a green garland and crown, six ribbons). Medieval:
  both; industrial: the maypole. test/periodcheck.mjs asks each to be a market part the default build leaves out.
THE NORIA (village/noria.json, 2026-12-01): in an Islamic or Ottoman world the river's mill is a noria, not the
  water mill (periods.json town `mill`; index.html MILL_KEY builds it and puts it in the mill's place, paths.js reads
  its footprint by the key) -- a 9 m wheel between two river piers (its `rotor` marker: the same water-wheel item the
  current turns at the mill), a head trough, an aqueduct on piers inland to a tower, a basin and a field channel.
  periodcheck allows `mill` only "watermill" or "noria". Browser check owed.
  Their tiles are drawn ahead with the town's (town.js townFinishes adds the period's shrine finish and, since
  2026-12-01, its own mill's -- finishes/noria -- with its inn's, bank's and cemetery's) -- before, a shrine's carpets or caihua were drawn only when it was first seen.
assets/world/farms.json `kin`: the farm kin a period swaps in (shaduf, milpa, paddy, vineyard, pressYard), each built only where used (town.js buildFarmKin: its asset, name, `farm`, and the yard's finish or a farm building's { stone, wood }); a new kin is one entry
  there and one `farm` entry in periods.json -- data, no code -- and test/periodcheck.mjs builds every kin a period swaps in. The farms' `layout` (each farm's anchor, offset and rows of plots) is the same file's.
  THE VILLAGE SHRINE (village/jinja.json, same day): a period with no church may name its own place of worship
  (periods.json town `shrine`), which stands on the church's plot, its gate to the main street, role "shrine" (none of
  the church's pews, bell or crosses). Japan's jinja: a gravel court, a vermilion torii (components/torii), the paved
  approach between two stone lanterns (items/furniture/stone-lantern), the little honden on a stone base under a gable
  roof, places to pray. assets/world/shrines.json holds each one's name, asset, params and finish (data: town.js reads it from the catalogue); periodcheck checks them.
  The Islamic and Ottoman towns' MASJID (village/masjid.json): a paved court, the prayer hall a small domed square
  (components/qubba: its great arch in every face, the muqarnas dome under a lead roof), a slender minaret at its
  corner (components/ottoman-minaret, 15 m), the ablution fountain (a `pool`); whitewashed, a prayer carpet inside.
  China's MIAO (village/miao.json): a three-bay hall (components/chinese-hall) on its platform, red columns and walls,
  grey tube tiles, its brackets green and blue, a bronze censer before it. India's MANDIR (village/mandir.json): a
  small temple of the candi kind (components/candi: a moulded base, one stair, the cella, a stepped crown of ratnas) in
  sandstone, a lamp pillar before it. periodcheck also checks every pattern and palette the shrines' finishes in world/shrines.json name.
  Greece's NAISKOS (village/naiskos.json: a cella on a stepped base, a four-column porch of `order` under its pediment,
  components/portico; the altar in the open before it) -- and Rome's AEDES, the same asset on a 1.4 m podium with a
  corinthian porch (a SHRINES entry may name another's `asset` with its own `params`). Egypt's CHAPEL
  (village/egypt-chapel.json: two pylon towers and their lintel at the street, a court, the closed sanctuary under its
  cornice, an offering table). The Maya TEMPLE (village/maya-temple.json: three terraces, one steep stair -- a `flight`,
  `steep`, no railing -- to the one-room temple and its roof comb; an altar stone at the foot). Every period without a
  church now has a shrine.
  THE HAYSTACKS (village/haystacks.json, same day): on the second farm, by the stable yard -- three stacks (one tapered
  drum each, the farmyard finish's `hay`: thatch), bales beside them, a farmhand's place; open air like the well.
  THE DOVECOTE (village/dovecote.json): beside the haystacks -- a round rubble tower, a ledge against the rats, a low door,
  a thatched cone with a lantern; pigeons sit on lantern and ledge (`perch`). farmFinish(S, name, stone parts, wood
  parts) is the well's finish made general.
  BY THE ROADSIDE (index.html WAYSIDE): every ~140 m of road out past the town (25 m clear of any site), at the road's
  edge and facing it, the period's marker -- a wayside cross (medieval, industrial, Byzantine), the Russian roofed
  golubets, a Roman milestone, a little stone shrine (Japan, China); blocks.js boxes in one mesh, each a prop you bump
  into. ?wayside=0 leaves them out.
  THE GROUND UNDER THE BUILDINGS is cut away (grass.js `GROUND_HOLES`): wherever a town building has a floor of its own
  at or below its ground floor -- its rooms, a cellar, the stair down -- read from its own floors on a 20cm grid, the
  ground's material, the grass mask and the water plane all leave it out, so a stairwell opens onto the cellar and not
  onto the lawn, nothing grows indoors, and a cellar dug below the water level stays dry.
  The town's ground is level from the river to past the south wall; every building levels its own plot too
  (`flatZones` with `level`, which also suppresses the river-bank carve under it; a zone with `y` is settled to that
  height instead of 0 and `fade` shortens the 20 m way back to the land -- the mine's shaft head; one with `raise` heaps the ground up instead: an
  adit's bank, mine.js mineBank) except what reaches over the
  water -- landing, mill, fisherman's jetty, bridge -- and the wall, whose ends stand by the river. The
  streets are paths.js tracks (`TOWN.routes`: gate to gate, the bridge to the south gate, the lanes, a spur to
  every door, the farm tracks) and the villagers walk them. The town's buildings are drawn in the finish
  material and merged across buildings (merge.js `mergeAcross`, taking the meshes from under each building's
  translated groups): some 45 meshes for the whole town, about 2-3s of building at startup (pregen/ holds
  every style's tiles, `town/<style>`; the houses' geometry is made per seed).
- **Goods** (`architecture.js`): barrels at two real sizes (the ~225 l
  barrique and the ~40 l keg) and full grain sacks (~1m long, ~.5m
  across, standing or lying) -- shared by the mill and the cart loads.
- **Carts** (`carts.js`): three real-dimension vehicles -- a two-wheeled
  cart on 1.5m wheels behind a single animal in shafts, a 2.8m farm wagon
  (one pair, or a single), and a 4.2m freight wagon behind two or three
  pairs -- drawn by oxen (a new draft species) or horses under a yoke, ox
  pairs with their neck bows, the first pair on the pole, further pairs on
  trace chains. Loads come in five variants per size: barrels in lying
  rows chocked into pyramids, standing casks, kegs in the gaps, grain
  sacks laid across the bed in two courses, and mixed sack-and-cask
  loads. A driver sits on the front board. Bodies are merged
  polygon groups (architecture materials), wheels are shared instanced
  meshes rolled by distance / radius (three sizes for the whole fleet),
  teams and drivers are banner skeletons in one herd, so a dozen carts
  cost a few dozen draw calls. Carts circle the highway on the sim tick,
  spaced evenly, oxen at .85 m/s and horses at 1.25 m/s, slowing behind a
  slower cart instead of driving through it. Bodies pitch over the terrain
  between their axle probes. `?carts=N` sets the fleet (default one per
  ~200m of lane, 2-12). Carts are placed every frame at their fractional
  position between sim ticks, so they glide; a bed is a floor -- jump on
  and it carries you, turning with it, at its own pace -- and the body is
  solid: below the bed you are blocked, the side boards are stepped over
  when low and jumped when high (the freight wagon keeps you in). The
  barge's hull and gunwales work the same way. The walker's
  physics itself sub-steps at 50Hz whatever the frame rate. ONE FRAME
  OF REFERENCE (2026-10-09): `frameBody` advances the simulation and
  places every mover (carts, barge, boat) and every rider first, then
  moves the walker and the camera, so the cart, its driver, its load and
  you on its bed all stand in the same frame; the bed's height is taken
  on its tilted floor (`bedY`), the eye sits fixed on it (no easing while
  carried), and figures on a mover (`moving`) are posed every frame
  whatever their distance.
- **Freight** (the transport chain): 60m west of the mill the river
  widens into a ~36m basin with a **landing** -- a gravel yard on the
  quay top, a plank deck on piles out over the bank, stairs down to a
  floating stage at barge-deck height, bollards -- joined to the highway
  by a 4m freight road. A **barge** (11m, raked ends, cabin, tiller,
  gangplank) sails in from downriver, moors at the stage, is unloaded,
  sails out, waits out of sight, refills and returns. Two **dock hands**
  carry each barrel or sack from the hold, over the plank, up the stairs
  to the yard's storage rows, one at a time, and wait when the barge is
  away. Five **freight carts** run their own loop -- yard, freight road,
  the highway east, into the palace yard and the castle yard, round the
  east loop, back west -- halting at the quay to load (a piece every 3s,
  2-5 per cart by size) and at the yards to unload; delivered goods are
  consumed after 90s and return to the pool for the barge's next trip.
  Goods are one pool of `pool` (28) pieces, one instanced mesh per vessel,
  each piece always somewhere: hold, hands, quay, bed, yard, ground or
  your arms. Cart beds and the barge deck are moving floors. The whole
  chain runs on the deterministic tick.
  **The culture's ships** (2026-11-03, assets/world/ships.json, keyed the
  same way; docs/ships.md): its merchant, war and small craft by weight,
  each ship's crew, drive, burden, length, beam and draught, the poses
  (`moored`, `sailing`, `rowing`) as item params, and the anchors every
  ship carries (`waterline`, `moor`, `gangplank`, `hold`, `helm`).
  **The culture's vessels** (2026-11-03, assets/world/goods.json -- data,
  read by freight.js `goodsCulture(PERIOD_NAME, PERIOD.dress)`, index.html
  `GOODS_CULTURE`): keyed by the period, else its dress style, else
  `default`. `freight` shares the pool out among vessels by weight --
  Greek and Roman transport amphorae (and sacks), Egyptian jars, baskets
  and sacks, Chinese tubs, baskets and bales, Japanese tawara rice bales,
  Islamic/Ottoman bales and jars, Maya jars and baskets, medieval and
  industrial Europe barrels, sacks and crates (`default`: barrels and
  sacks). `teams` names the draught beasts a culture put to carts (index.html
  `teamOf`: a horse team becomes oxen where only oxen pulled -- Egypt,
  Japan; `[]`: the Maya had none, so no road or freight carts at all, the
  porters carry everything). Each vessel says how it lies set down (`rest`: an amphora on its
  belly, a sack across) and how a porter carries it: `carry` styles
  `arms` (before the belly, pose "carry"), `shoulder` (an amphora or sack on
  the right shoulder), `head` (jar or basket on the head), `pole` (hung from
  a carrying pole, items/tools/carrying-pole), `back` (a bale high on the
  back) and `tumpline` (the Maya mecapal, items/tools/tumpline) -- each a
  people.js pose, an anchor read off the figure (feet, shoulder, crown) and
  the piece's frame in it; a culture may override a vessel's style
  (`carry`). Each dock hand has one loaded rig per style the culture
  needs (freight.js `placeHands`). `loads` picks the road carts' load
  variants (carts.js; 6-12 are amphorae in straw, amphorae and sacks, jars
  and hampers in straw, bales, crates and sacks, tubs and bales, rice
  bales -- code/tools/propgen.py `cultural`). Labels use the vessel's `name`.
- **Flora** (`flora.js`): trees GROWN from a seed by recursive branching
  (after the trees lab): six species -- oak (random forks), birch
  (alternate, drooping twigs), Scots pine (whorled crown on a long bole),
  spruce (a leader with whorls of near-level branches, conical), willow
  (weeping), maple (dichotomous) -- each a mode plus depth, fork count and
  angle, jitter, length/radius ratios, curvature, wobble and lean, grown in
  trunk units and scaled to its real height. The wood is capsule banners
  in the trunk's bark out to the thinnest twig; the outer
  levels carry leaf cards painted from the leaf atlas (oval, ovate, lobed,
  needles, willow; textures.js -- ovate, the birch's and some bushes', was "round", discs, until 2026-10-24: now
  pointed at the tip, broad at the base, on a stalk; flora.js takes the cells' ids from LEAF_STYLES, no copy), cut out by alpha with alpha-to-coverage
  edges, shaded by facing and depth in the crown, swaying in the wind, all
  cards of the forest in one draw (`foliage.js`). By default every card is
  a banner turned to the camera (each by its own angle in the screen
  plane; its grown orientation still shades it) -- `?billboard=0` stands
  them fixed in space. Autumn turns each card on its own, so a crown turns
  mottled. Bushes (1.6-3.2m) are a few bark stems fanning out of the ground
  with a rounded clump of the same leaf cards; about a third bear fruit --
  berry-cluster cards in currant, blueberry, blackberry, gooseberry or rose
  hip colour on the clump's surface alongside the leaves. Five flower kinds at
  generous real sizes; drifting multi-tone clouds. The wood and
  undergrowth share one instanced draw; everything rebuilds
  deterministically when the season changes. The MUSHROOMS in the trees' shade (a fly agaric, a cep, a chanterelle,
  at real sizes, 6-20 cm) are ITEMS since 2026-11-08 -- `assets/items/mushrooms/<kind>`, written by
  code/tools/mushroomgen.py in lathes as the flowers are, each kind in three growths by its seed, the fly agaric's warts
  turned by `spin` -- drawn in the flowers' one batched pool (`buildFlora` collects their spots, `mspots`, and fixes
  a copy each) and picked like a flower (its copy hidden). They were the last figures the game still made in the old
  part vocabulary, a pill under a squashed sphere, in the tree herd. `grove.html` shows every
  species (A: autumn, R: re-roll).

### Burrows, anthills and nests (nature.js, 2026-11-08)

Placed once the drawn ground has arrived (`terrainReady`), by `nature.js placeNature`; what each kind is lives in its
asset, `assets/nature/` (the asset viewer's **Nature** group shows each one as the world builds it). `?nature=0` leaves
them out; `__dbg.nature` lists them.

- **Burrows** (burrows.js; assets `nature/burrows/*`: the badger's sett, the fox's earth, the wolf's and hyena's den,
  the bear's den, the small one of the porcupine, pangolin and skunk, the rats' warren, the kingfisher's and puffin's
  bank hole -- each names its `species`). For each species of the cast that digs, one burrow in its range near where it
  is, on a slope or a bank (the tunnel runs into the hill), clear of buildings, roads, trees and water (`where: bank`:
  1-3 m from the water's edge). **The hole is real**: the ground's pixels inside each mouth's oval are discarded --
  grass.js `PITS` (up to 23 ovals, after the 16 `DIG_RECTS`, in the same texture; the ground, the water and the grass
  mask all ask `groundHole`, and only pixels inside the box round all the ovals pay for the loop, one texel read per oval
  that is not near). Each oval is a D (its near half squarer, `PITS.d`): the tube is D-sectioned -- an arched roof, a
  flat trodden floor -- and the cut is fitted inside its rim with the same test. Round every mouth and under its heap the
  ground is **bare earth** (grass.js `groundEarth`/`earthOver`: an apron about half the mouth's width, the heap's
  footprint and a little past it, the edge frayed by noise into the lawn; crumbly, a few pebbles; the grass mask counts it
  bare, so no stalks stand on it). Under it a tube of earth goes down at the burrow's `dip`, levels, turns and ends in a chamber; the
  tube is the cylinder whose cut the oval is, its rim laid on the DRAWN terrain (burrows.js `terrainSampler`: the tiles'
  own triangles, not `groundH`, which they stray from by up to 15 cm) 1.8 cm under it, with a flange of earth running
  out under the ground round it, so no seam and no sky shows at any angle. The walls are lit earth by the lip and darken
over about one tunnel-width in, so from above the floor is seen going down into the dark under the far lip (baked per vertex; the soil's grain per pixel: grass.js `soilGrain`). Before the
  mouth the spoil heap: a fan of bare earth rising from the cut's own front lip (the oval's, not the tube's rim, which can
lie a hand further out), a FAN narrow at the mouth and spreading out down the slope, highest a little out from the
hole, its outline ragged and its toe running out low and the colour of the bare earth round it, lumpy, a trough worn down its middle by the comings and goings, clods and a few stones lying on it (`clods`,
`stones`), on a sett's old bedding dragged out (`bedding`); `roots` can lay arcs of root over a mouth's back (off in the shipped
assets: on open ground they read as a lid); its outer edge
under the ground, on the bare earth (a ground prop: no grass
  through it, snow on it). The animals that walk get a **den** (`w.den`, burrows.js `makeDen`, stepped in `wanderStep`
  before anything else): every `visit` seconds or so one walks to its mouth, stands looking about, and half the time goes
  in nose down along the tunnel's floor (hidden once inside) and comes out a while later nose up; out of its hours
  (`active`: the night badgers and porcupines by day) it goes in and stays; a shy one you come near at its mouth bolts in.
  A sett's mouths are shared out among its badgers. Cost: one draw for all the tunnels, one a heap.
- **Anthills** (ants.js; asset `nature/anthill`): two wood ants' mounds at the forest's edge (1.8-6 m from a tree, in the
  open; else by a tree in the meadow), each a dome of needles 1.5-2.2 m across and knee high (a needle-streak pattern per
  pixel on snowyLit), 4-7 trails running 5-11 m out over dry open ground, each a worn strip of litter in the grass
  (part of the mound's mesh: no stalks over it). Its ants -- 150 milling over the dome, 900 on the trails, out and back
  on either side of the strip, every ant of a trail keeping to its winding (antTrailAng) -- are cards lying ON the ground with an ant drawn per pixel (black gaster,
  waist, red-brown thorax and head, six legs stepping in alternating tripods, elbowed antennae; 1.1 cm), placed on the
  GPU from the time and their seeds; their height is the drawn ground (a 64x64 float patch round each mound, read
  bilinearly in the vertex stage) plus the mound's dome (the same formula as its mesh). Out by day in fair weather; in at
  night, in the rain, in the frost and the snow; fewer in late autumn. Not drawn beyond 16 m. One draw for every ant.
  True size within 1 m of the eye (`ANTS.legible`); farther, drawn growing with the distance -- a 1 cm ant is a speck
  from eye height and a trail of specks does not read -- but at most 2.5 times (`ANTS.grow`: a 2.8 cm ant; uncapped,
  the trails' ants 8 m off were 10 cm, mice in a file): so from a few metres the trails are lines of moving ants, a
  little larger than life, and farther they thin to specks.
- **Nests** (nests.js; assets `nature/nests/*`): sticks (blocks.js logs) in courses round a rim, each crossing the last,
  a floor across the bowl, a lining, eggs. A **stick nest** in the fork of a tree's highest bough for the crow, the raven
  and the buzzard; a **heronry** of three big ones in tall trees near the water, a heron standing on one; the **magpie's**
  roofed with a dome of sticks; the **eyrie** in the tallest tree (wide, thick sticks, green sprigs, two eggs), the eagle
  sat in it (perchers.js's seat: the same foot and pitch as on a bough); on dry ground 1-2.5 m from the water the
  **duck's** and the **goose's** (grass and stems, a ring of grey down, eggs) and the **swan's** reed mound with a swan
  standing by it. The nests are placed whether or not their builders are in the cast (the crow, raven, magpie, buzzard
and goose are not); a bird is added only for a species that is (`defOf`). The birds at the nests are herd figures that
stay put (`a.nest`) -- sculpted bodies, so in a fresh profile one shows only once bodies.js has built its mesh (the
first time it is in view: up to a minute headless; from the IndexedDB cache after that). All the tree nests are one mesh; a
  ground nest is a ground prop of its own. The storks' nests stay on the chimneys (storkNests), the swallows' under the
  eaves (icicles.js).
- **Cost** (a typical town: 10 burrows with 15 mouths, 2 anthills, 820 ants, 10 nests): about 20 draws -- one for the
  tunnels, one per burrow's heap, one per mound, one for every ant, one for the tree nests, one per ground nest -- and
  placing it all takes 0.2-0.3 s once, after the terrain. Headless, by an anthill with all of it on and with it hidden:
  16.3 and 16.4 ms a frame (the frame is held at 60 Hz there; no difference to measure).

## Village life

`village-life.js` gives the town and its farms their people (`?villagers=32`):
every villager has a home -- a house and a place in one of its double beds
(each house exports `beds` and, when the beds are upstairs, `ways.up` -- the
walk up the stairs) -- and a job: a work spot a building exports (folkSpots
with `role: "work"`: miller, inn keeper, market vendors, baker, potter, smith,
weaver, spinner, tailor, priest, a fisher on the jetty), two sack carriers
(home to the mill's `drop` with wheat, or back with flour), and farming for
everyone else (places spread over the fields, the orchard, the currants).

- Night (N): home to bed; the keeper stays at the inn, a quarter first go
  to the inn to eat if a seat is free.
- The bell (the real clock's hours): half of those awake -- a different half
  each hour, never the sleepers -- sit ten minutes in church (the rest stand
  at the back), then go on.
- Work: arms busy by trade -- `GESTURES` in `people.js` (dig, hoe, mow,
  hammer, knead, sell, fish, strum, bless, eat, pick, weave, sew, lift), named by
  the spot, swung by `skeleton.js` on the world clock (`an.gesture`, `an.work`);
  a worker whose spot names a `tool` holds it in the right hand -- a low-poly
  mesh (`tools.js`, one instanced draw per kind, placed each frame from the
  posed hand and forearm; SDF shafts smeared the one-quad engine): the
  scythe in the rye and barley, the spade on the plowed field, the hoe among
  the vegetables, the smith's hammer, the fisher's rod, the bard's lute. Seated
  hands work too (potter, weaver, spinner; guests eat). Between spells a small
  chance to go and eat (a seat free) or to buy at the market or a shop.
- The trades work in their shops on the main and bridge streets (town.js); the
  beekeeper tends straw skeps in the garden behind a farmstead over the river.
- What a site IS comes from the town plan, never from its key: `home`, `role`
  ("inn": its keeper and its guests' seats; "church": the pews and the back),
  `farm` (land the farmers work; the tool by the field's `crop`).
- Homes: every site the town plan marks `home` (the houses, the inn, the
  longhouses) with beds; two sleepers to a bed, laid along the bed however it is
  turned; an upstairs bed's way up is the house's `way` markers only as far as
  its own storey. A house's own table is its household's: only a place where
  someone works (a shop, the market) takes customers.
- The inn is never empty: at least three guests, day and night -- one whose
  meal is over waits until someone new has come in and sat down.
- Shutters stand open by day and close at night; glass (palace, church) stays.
- The bard at the fountain plays a random song on a random instrument of the
  day, then another -- heard from where they stand (`instruments.js`). The
  instruments are the period's (periods.json `music`: `bard` for the fountain,
  `fire` for the bonfire, the inn and the wedding): lyre and aulos in Greece and
  Rome, harp and ney in Egypt, pipa and erhu in China, koto and shamisen in Japan, sitar
  in India, oud and ney in the Ottoman and Islamic towns; Europe's lute, lyre,
  harp, flute, recorder and fiddle where a period names none (2026-11-30).
- Walking: out of the door (down the stairs first), the shortest way over the
  path network (`routeGraph` in `paths.js`; the bridge deck is its one link
  over the water), in at the door; doors open as they pass.
- Each villager is four composite entries (walking, seated, lying, carrying a
  sack), one shown; it moves on the fixed tick by its own seeded stream and is
  drawn between ticks by the shared tracks. `__dbg.life.census()` lists where
  everyone is; `__dbg.life.bell(h)` rings the bell for them.

Sound: `environment.js` is fed the world's state each frame (weather,
intensity, wind, night, indoors, distance to lake, river and hearth); `calls.js`
gives every creature its own call; `speech.js` gives every person a seeded
voice preset of their kind (`voiceFor`: men, women, children, and some old
voices) and they say one to three random words when you are near.

Wandering animals follow ROUTES planned once (`wanderLoop` in paths.js): a loop of waypoints inside
their range, every leg checked when planned; per tick they only advance along it (walking and
standing, hops, gliding and swimming as before), their heights sampled along the route the first time
they pass and read back ever after -- no range tests or terrain probes per step (about 4.5 ms -> 1 ms a
tick for ~520 of them). One moved by something else (a ridden horse let go) plans a new loop from there.

Squirrels, monkeys and apes live in the trees (`wildlife/treefolk.js` over `treeways.js`: docs/beasts.md; `?squirrels=14`): up and down
the trunks, out along the boughs, a leap to the next one, the body turned to whatever it stands on.

Behind the mirrors, on the salon side of the partition, hang gilt-framed paintings whose canvases are
views of the world itself: on the third frame `paintings.js` draws the scene once from ten lookouts
(on the town wall's walk, the middle of each stretch, spread round the town, each looking at its heart) into 640 x 480 pictures, which the frames take in turn.

The lake is 6.6 m deep at its deepest (the bowl carved 8.8 m below the plain), with 30 fish. In water
deeper than you stand you swim: afloat with the head just above the surface, E rises, Q dives to the
bottom (Shift faster), a little slower than walking; a mount swims the same way, and a winged one
lands on the water going down onto it and takes off from its surface. Bees hum round the beekeeper's
hives by day in dry weather (the environment's `hives` distance).

The palace's gallery is a Hall of Mirrors: sixteen tall gilt-framed mirrors on the partition opposite
the windows (`mirror` markers in versailles.json, each with the gallery it reflects in: code/tools/archgen/versailles.py). `mirrors.js` makes them reflect with three's
Reflector -- the scene drawn again from the mirrored camera. The reflection through a plane is the same
for every mirror on it, so all the mirrors of one wall are ONE Reflector over their merged panes: one
extra draw of the scene lights all sixteen. Up to two planes reflect (the largest on screen, in view,
within 60 m), at half resolution, dulled like old glass, one bounce only; a plane off the budget shows
still glass of the same tone. During a reflection the composite figures are drawn in full.

Grain sways in the wind: the rye and barley cut-outs bend as rows on the
leaves' wind clock (`FOLIAGE_T`), gusts running over the field -- broad bands
travelling down the wind (the grass's way) in world space, so they run on from
one field to the next, bending the stalks further and turning the ears a third
paler as they bow: the silver waves over ripe grain (architecture.js archFrag).
In LATE AUTUMN the grain is in (foliage.js HARVEST, set by index.html from the season): the rye and barley stand
cut to stubble a hand high, and the sheaves are stood up in stooks every 3 m across the field -- a cone each, drawn
in the same cut-out shader where the crossing rows meet, so two silhouettes cross in it and it reads round.

Culling the GPU-placed effects: smoke, washing, window flowers, pigeons, flags, swallows, starlings, bees, reeds, the
juggler's balls, the bonfire's light and the river mist are drawn where their shaders put them, so their vertices
say nothing of where they are; bounds.js `boundTo` gives each the sphere round its anchors (padded by how far the
shader takes it) and three skips it while that is out of view. The bees, the balls and the ducklings are also not
drawn past 100, 120 and 160 m (index.html farOff). Together: about half a millisecond of a frame for all of the
loop's additions (12.4 against 11.9 ms measured headless with them switched off).

## Environment switches

- The church bell strikes the hours by the real clock: on the hour, as
  many strikes as the hour shows, the same moment on every peer's wall
  clock -- and the roofs' pigeons go up at the first strike (checked every frame, sound or no sound).
- **P** rain → snow → clear; **O** intensity -- which on a clear day also
  sets the cloud cover (sky.js: a threshold on the clouds' noise, see **The clouds** under the sky below); rain and snow always fill the sky. Precipitation is three
  depth-tested billboard curtains 4/10/22m ahead of the camera, so walls
  occlude it and interiors stay dry (each curtain also hides itself when its
  anchor point is under a roof). Snow raises a shared uniform (foliage.js SNOW) that whitens
  roofs, spires, grass and the trees' crowns (the leaves facing up, the outside of the crown most) while keeping relief shading
  -- settling over a minute and a half of snowfall (on buildings in an uneven dusting first: archmat.js SNOW_ON's noise)
  and melting over five minutes once it stops, everything wet while it melts (index.html SNOW_EASE); light rain, and the
  minute and a half after any rain stops, shows a rainbow -- in the sky dome's shader (sky.js), 42 degrees round
  the point opposite the sun, so low at noon and a tall arch toward evening, with the faint reversed second bow,
  the brighter sky inside and Alexander's dark band; by day only, since it needs rain AND sun (`?bow=1`).
- **Music from the inn** at night: its guests' fiddle and lute, muffled by the walls (a 900 Hz low-pass), heard in the
  street outside -- the musicians' player (playAt, `muffle`), from the inn's door.
- **A tour flight** (index.html startTour, Y): the camera glides along a smooth curve (centripetal Catmull-Rom, 12 s a
  leg) through the world's sights -- the town from above, the market and its juggler, the children's green, the bridge
  and the river, the mill, the fields over the river, a herd in the meadow -- looking at each as it passes, at least 4 m
  over the ground between them, and back to where you stood; any key or click ends it there.
  The first time the world is opened in a browser, a welcome hint says so (Y for the tour, Tab for the controls).
- **Ring the bell yourself** (index.html ringBell): at the church's door, facing it, "click to ring the bell" -- three
  strikes of the bell, the roofs' and the square's pigeons up, and half of the villagers about walk to church as at
  the hour (village-life.js bell); not again for half a minute.
- **A wedding** (index.html WEDDING/weddingTick, `?wedding=0`): every 4-7 minutes by day in fair weather the bells
  peal (8 strikes; the pigeons go up) and a couple just married stands at the church door, 2.2 m out (town.js
  `doorNormal`: the way out of a door) -- the bride in white (wardrobe.json `bride`: white wool houppelande trimmed with
  white fur, a linen coif), the groom in his best (`groom`: woad tunic with gold braid, black hose and felt hat), who
  waves now and then -- with seven guests in an arc 4.2 m round them clapping in bursts and laughing, one more at its
  end playing a lute (heard: playAt "wedding"), and handfuls of pink petals thrown over the couple for the first 25 s
  (createPuffs, falling). It lasts 75 s; never begun or ended while you are within 25 m (no one appears or vanishes
  in front of you).
- **The rooster** (calls.js `rooster`): as the night turns to morning (dark falls past .45) the cock in the hen yard
  crows -- "cock-a-doodle-DOO", two clipped notes, a rising run and the long wavering last one -- three times over
  the next minute, heard as far as a cow's moo.
- **Sunbeams** (sky.js `sunRays`, U.rays): round sunset (dark .24-.52) in a clear sky, the sun's wide glow breaks into
  bands of light and cloud-shadow fanning out of it -- crepuscular rays, by the angle round the sun, drifting slowly.
  In the dome's shader.
- **The northern lights** (sky.js `aurora`/`curtain`, index.html AURORA): at each nightfall a 3-in-10 chance
  (`?aurora=1`: every night) that once it is dark (dark > .6, dry) the aurora eases in over half a minute -- two curtains
  low over the northern sky (-z), their feet folding and drifting, a bright lower rim, fine rays flickering along them,
  bright stretches and gaps, green at the foot going violet up their height, a faint red haze above. In the dome's
  shader (no extra draw), behind the far ridges; a toast when it comes. `__dbg.setAurora(k, t)`.
- **Morning mist** (index.html `fogFrom`): at the same turn to morning, seven dawns in ten (not in rain) a mist lies
  on the land -- the scene fog pulled in to 8..110 m, so the far trees and hills are pale shapes in the dawn's colour
  -- and after a minute it lifts over two more, back to the day's fog. `__dbg.setFog(t)` starts one.
- **N** night, and **U** the hours: one value, `dark` (0 day .. 1 night), eased over ~7 s by N or run round a
  whole day every 4 minutes by U (`?day=minutes`, `?dark=` presets the hour; .4 is sunset). It drives the SKY
  (sky.js: a dome from zenith to horizon, the sun high and pale by day, setting a little south of west with the sky
  round it on fire, gone at night; the fog takes the horizon's colour so the land melts into it), the frame's TINT
  (the one multiply pass: through warm evening light to deep blue), the four brightness classes of stars and the
  crescent moon (fading in past the middle of the dusk), the MILKY WAY (sky.js `milky`: a band along a great circle,
  mottled by value-noise fbm and split by a dark rift, brightest toward its core, with a dust of faint stars; never
  under cloud), occasional shooting stars, and DISTANT MOUNTAINS round the edge of the world (sky.js `ridges`: two
  ridges 2-6 degrees over the horizon, a height by bearing from whole-numbered waves; the far one paler, silhouettes
  against the sunset; below the horizon -- past the land's edge, seen from high up -- the haze of the fog's colour). `night` -- the villagers' bed
  time, the owls, the shutters -- turns at the middle of the dusk.
- **Lightning** (lightning.js): in mid and heavy rain a strike every half minute or so (twice as often in heavy): a
  bolt 0.6-5.6 km off -- a jagged channel from the cloud base, a branch or two forking off it, a ribbon facing the eye
  -- flickering in two or three return strokes over half a second, and the whole sky lit with it (an additive flash in
  the glow scene, closer strikes brighter). Its THUNDER comes km / 0.343 s later: the environment renders a clap ahead
  and the game calls it (`createEnvironment({ selfThunder: false })`), so every clap follows its own flash.
- **Breath on a cold day** (breath.js): in snow (or a deep-autumn evening) the people within 16 m breathe out a puff
  of steam every 2.6-4.2 s -- from the mouth (by their height: man, woman, child), out a hand's breadth the way they
  face and up, swelling and gone in 1.5 s -- and so do you, just below your eyes. A pool of 64 puffs on the GPU.
- **Footprints in the snow -- and the mud** (footprints.js): while snow lies (SNOW over .5: on after the snowfall
  stops, until it half melts), walking outdoors on the ground itself (not mounted, swimming, resting, under a roof, nor
  up on a bridge's deck or the wall's walk -- the print went on the ground under you) leaves a print every
  0.72 m, left and right by turns 13 cm off your line, pointing the way you went -- a boot sole (heel, waist, ball)
  pressed blue-grey into the white, filling in over 2.5 minutes; 320 kept (the oldest reused). On a road soaked by the
  rain (ROAD_WET over .45, no snow) the same prints in the mud, dark wet earth (per print: `printKind`).
  And everyone else's: while snow lies, every figure walking within 35 m of you -- villagers, walkers, children, the
  animals -- leaves its own trail, a print a pace of its legs (`parts.legLen` x .8), left and right by turns, sized by
  its legs, not under a roof nor off the ground (every third frame; a pool of 900). A person's is a boot; an ANIMAL'S
  is its kind's (2026-10-24 -- every animal had left the same boot print, a hen's as big as a man's): a species
  declares `print` (assets/creatures; composite.js carries it onto the animal; tauric beasts keep their base's -- the
  centaur's hooves) -- `hoof` (a horse's rounded U), `cloven` (cattle, deer, sheep, pigs), `paw` (a pad and four toes:
  dogs, cats, bears, small beasts; also the default), `bird` (three toes and a spur: the birds, the two-legged
  dinosaurs), `pad` (round, its nails in front: elephants, hippos, camels, the great dinosaurs) or `none` (a snake, a
  spider). footprints.js PRINTS sizes each from the legs (printOf: k x leg length, within min..max metres; a gauge
  from the legs too) and draws its shape in the shader (`printShape`).
- **Rain and snow under a grey sky**: the weather sets the sky's `overcast` (.3/.6/.9 by intensity): the blue and the
  sunset's colours give way to grey, the sun goes behind the cloud (its disc and glitter), the light dims by up to a
  third (the tint pass runs by day then too), the clouds turn grey. In rain every stretch of water is pocked with
  drops: a ring spreading in each cell of two offset 0.6 m grids, each drop at its own moment, more of them the harder
  it rains (waterShade `rain`).
- **The clouds** (sky.js, since 2026-11-01 in the dome's own shader; the 28 banner heaps are gone, and a draw call with them): a
  layer 900 m up read from one baked 512 x 512 tile of noise (`bakeCloudNoise`, about 40 ms at the start: r heaped Worley billows, g the same finer,
  b broad drifts, a smooth wisps), six texture reads a sky pixel and no marching. The ray meets the layer bent a little (`up + .075`) so it never runs
  out at the horizon, and it starts from the camera, so clouds keep their place as you fly. Above a threshold (`cover`, moved by the drifts) is cloud;
  a step toward the sun tells a billow's lit side from its shaded one, a thick middle is a shaded belly, thin cloud near the sun takes a silver lining, and low
  down it all goes into the horizon's haze. Behind it a veil of cirrus, the same tile stretched. Colours by hour: `lit`, `shade` in KEYS (white and blue-grey by day,
  gold and rose at sunset, moonlit by night, when the clouds thin to let the stars be). Rain and snow: cover to full, greyer and darker the harder it falls.
  The sky's blues are deeper than the first ones (zenith to horizon by an exponential, and a little deeper away from the sun).
- **The water and the clouds keep the hour**: away from the mirror (the water reflector works near the water only) the
  surface takes a share of the horizon's colour at grazing angles -- gold at sunset, deep blue at night -- and the
  sun's path, and at night the moon's, glitter on it: only the crests' facets that catch the light, more of them the
  lower it lies (waterShade's sky/sunDir/sunCol/moonDir/moonCol, set by applyHour). The clouds (and the chimney smoke)
  are multiplied by the hour's `cloud` colour: rose-gold under the low sun, slate at night (createHerd `tint`).
- **What the small life costs**: `?ambient=0` hides the smoke, the starlings, the wash, the flower boxes, the reeds, the
  falling leaves and the wall lamps. Measured headless on this PC's GPU (the medieval town, 120 frames, two runs
  each): 232 draws against 224, 10.3 against 10.5 ms a frame, GPU 4.1-4.6 ms both -- inside the noise.
- **Flags** (flags.js): a pole on the spire of every wall tower, gatehouse and the church's tower (architecture.js
  lifeOf exports a roof whose top is a point as `peaks`), with a pennant (tapering, split along) or a swallowtailed
  banner (split across) in the town's two colours (one heralds' pair by the town's seed) -- streaming down the wind,
  waves running out from the pole, gusting and slackening with the grass's wind. Two meshes.
- **Bees** (bees.js): round each of the beekeeper's eight skeps a dozen bees zigzag about its mouth, and every 15-35 s
  each flies out 3-9 m on its own bearing (a new one each trip), stays a while at the flowers and comes back. Tiny
  cards facing the eye (a striped amber body under a blur of wings), placed on the GPU from the time and their seeds;
  out by day in fair weather, home at dusk and in the rain (the hum: environment.js near the hives). One draw.
- **Rooks going home** (geese.js ROOKS, index.html `rookWay`): at dusk (dark .28-.52, dry) loose streams of 28 rooks
  every 25-60 s cross toward the woods (the middle of the trees), 22-45 m up, quick wingbeats, cawing as they pass
  (calls.js WILD `crow`: playCall now reads the WILD calls too). The same flyover as the geese (createFlyover, one kind
  of flock declared as data: a V or a loose stream).
- **Wild geese** (geese.js, index.html `geeseWay`): in autumn (both stages) a skein of 21 crosses the sky going south
  every 70-170 s, in spring coming back north; by day, in fair weather. A ragged V (the left arm longer), 60-100 m up,
  15 m/s, passing over you or up to 130 m off to the side: out of the haze 700 m off and into it on the far side. Each
  goose is a chevron (murmuration.js `chevronBirds`/`chevron`, now shared with the starlings) placed on the GPU from the
  leader and its rank and side, bobbing in its place, the slow wingbeat running down the line. Honks (calls.js `goose`,
  the duck's QUACK voice longer and higher) from along the skein while it is near. `__dbg.geese.fly(t, camera, [dx, dz])`.
- **Herons** (assets/creatures/birds/heron.json, from the flamingo's parts: grey back and wings, white neck and head,
  a black crest, a yellow dagger bill; flags shore, shy 9, peck .45 about the neck's root): three along a river, two at
  a lake, standing at the water's edge or wading the shallows, now and then striking down at a fish (the hens' `peck`).
  With no lake the shore birds -- herons and flamingos -- keep to the river's BANKS (index.html: a band from .6 m in
  from the water's edge to 2 m up the bank), not the herd's meadow.
- **Six more birds** (2026-11-05; assets/creatures/birds, the catalogue's "Birds", one of each in the cast: species.js
  SPECIES `A(...)`, each with its call in calls.js): the **rooster** (rooster.json -- the chicken's cock as a bird of his
  own: red-junglefowl colours, the comb and wattles, the golden hackles and saddle, the long iridescent sickles; the
  dawn crow `rooster`), the **toucan** (a keel-billed: the huge lime bill with its orange band and red tip, black with
  the lemon bib; a croaking "krrrek"), and on the shore (`shore`, with the herons) the scarlet **ibis** (the long
  decurved bill; low honks), the king **penguin** (upright, the orange ear patches and golden bib, stiff FLIPPERS in
  place of feathered wings that flap a little as it WADDLES -- the body rocking once a stride; a brassy trumpet) and the
  great white **pelican** (the hooked bill and the yellow pouch, black flight feathers, ~2.9 m across aloft; a grunt);
  and the **ostrich** (2.5 m: the black body plumes, white wing and tail plumes, the long bare neck, bare pink thighs,
  two toes; a closed-bill boom). The penguin and the ostrich are FLIGHTLESS: no `flight` flag and no `flyRot`, so
  skeleton.js gives them no flight pose (parts.flight null) and nothing takes them into the air; the toucan, ibis and
  pelican spread their wings aloft (the spread wing of nbwing.py, hidden inside the body on the ground) but walk the
  world like the other birds. Built by tools in the birds scratch kit (nb.py newbirds.py; rooster.py from the chicken).
  (A note: index.html binds the hen yard's dawn crow to the first cast animal NAMED rooster -- now the meadow's.)
- **Six more birds again** (2026-11-05; the same "Birds", the cast and calls.js): the griffon **vulture** (vulture.json --
  hunched, tilted up at the shoulders, the dark mantle and folded wings over a sandy body, the S-neck sunk in a shaggy
  cream ruff, the bald white head held low, the deep hooked bill dark-tipped; ~1 m long; aloft
  the huge broad FINGERED wings, ~2.6 m; a hiss and a grunt), the **tawny owl** (tawny-owl.json, name "tawny owl" --
  smaller than the eagle-owl, PLUMP, the big round head on the shoulders and NO ear tufts: russet, streaked below, pale
  scapular spots; the buff facial disc in a pale ring edged dark, the pale frowning V of the brows, big black eyes;
  "ke-wick" then the hoot), the **hoopoe** (cinnamon-pink, the
  black-tipped fan crest, the long thin decurved bill, broad rounded BLACK wings barred white and the black tail with
  its white band -- the white as geometry over the black: nbwing.py `strips` (bars across the spread wing) and
  `bands` (feathers' copies cut short and stacked), nb.py tail `strip`;
  "oop-oop-oop"), the great spotted **woodpecker** (pied, the white shoulder patches, red nape and vent, the chisel bill,
  the stiff tail propped on the ground beneath it -- it stands upright on it; it does not cling to trunks; a sharp
  "kik"), the sulphur-crested **cockatoo** (white, the raised yellow crest, the dark heavy hooked bill; a screech) and the
  **cockatiel** (grey, the white wing patches, the yellow face and orange cheeks, the long upright crest and long
  pointed tail; a rising "queel"). The parrots, owl and woodpecker stand on ZYGODACTYL feet (two toes forward, two
  back: nb.py `zygo`); the crests are rows of feathers on the head bone (newbirds.py `crest`). All six fly in the
  spread-wing pose aloft and walk the world like the other nb birds.
- **Wakes** (wakes.js): a duck or a swan under way draws a V of ripples behind it on the water -- two arms at the
  Kelvin angle (19.5 degrees each side, as every boat's and duck's wake), short crests slanting off them, fading behind;
  longer and brighter with its speed (full at .45 m/s), gone when it rests or is 90 m off. One card a swimmer, one draw.
- **Swallows** (swallows.js): three flocks of seven hawk for flies over the river round the bridge -- fast figure-of-
  eight loops round their patch at 9 m/s, dipping now and then to skim the water and climbing again, wings flicking
  in quick beats between glides; each a card from below (swept pointed wings, forked tail, dark blue-black over a
  pale throat), all from the time and their seeds on the GPU. Half of them out by day, all of them toward evening,
  gone at nightfall (the bats' hour) and in rain; a run of bright chirps now and then within 30 m. One draw.
- **River mist** (mist.js): from dusk (dark .3) to full night the river grows banks of mist -- 114 soft, wide
  quads facing the eye, 9-16 m long and a man's height deep, three to every 9 m of river within 200 m of the bridge
  where it is half a metre deep -- each sliding 22 m downstream at .35 m/s and fading in and out at the ends of its
  run so the drift never jumps, the top edge rolling in slow lobes, thinning to nothing within 4 m of the eye. Lit by
  the hour's cloud colour (rose at sunset, slate at night), thin in rain, thicker in autumn; eased over 6 s, hidden
  by day. One draw.
- **Fishing** (fishing.js, R): on the bank, facing the water, R casts -- the float lands in the first water half a metre
  deep 4-9 m ahead (a ring from it, a plop), bobs on the ripples, nibbles for a moment after 4-14 s and then goes
  under: R within 1.3 s strikes and lands a fish (a roach, a perch, a trout, a carp or a pike, its weight, how many
  today; a splash); too slow and it is gone with the bait. R while it floats reels in.
- **Your footsteps** (footsteps.js): a step every stride you actually walk (.72 m; 1.05 running) by what is under your
  feet -- grass (a soft brush), a road (grit; a squelch once it is soaked), stone a hand above the ground (flags,
  paving: a sharp tap), boards raised off it (floors, the bridge: a hollow knock), snow (a squeaky crunch), water when
  wading (a splash) -- and riding, two hoof-falls a stride (clops on hard ground). Synthesized once a surface, four
  takes each (noise through a couple of poles, a heel thump, grit, a struck resonance for boards, flags and horn),
  left and right a little apart. 2026-10-23 (too loud and harsh, by ear): each take scaled to its loudness (the RMS of
  its first 60 ms), not its peak, times the surface's `vol` (grass softest, water loudest), darker (lower low-passes, less
  grit, stone's ring 640 Hz not 1100, a 4 ms onset at least) and 12-14 dB under what it was; config.json `footsteps`
  (?steps=) scales it, 0 for none.
- **A dog at your heel** (companion.js, X): a whistle (two notes, the second sliding up) brings the nearest dog
  within 150 m running; it barks, and keeps at your left heel (1.3 m behind, .7 m aside) -- trotting when you walk,
  running when you run or ride (up to 7 m/s), standing turned to you when you stop, never stepping into the water.
  Throw a stone (G) and it races to where the stone came down (stones.js `land`), noses about for it a second, brings
  it to your feet and barks. X again sends it off (its wanderer replans from where it stands). While it is yours its
  wanderer is frozen and companion.js moves it every frame (local to you, like riding). Something shy within 10 m of it
  (a hare, a cat, a hen, a fox...) and it is off after it, barking, at a romp (4.5 m/s) -- the prey runs from the dog
  as from you (shyStep: both are threats) -- until it comes within a metre (a bark: let it go), loses it past 25 m or
  has run 5 s; then back to your heel, and no other chase for 20 s. It swims after a duck.
- **The river freezes** (index.html ICE, waterShade `ice`, `?ice=1` frozen from the start): under deep snow (SNOW over
  .8) the water freezes over three minutes, and thaws over two and a half once the snow has gone (under .3) --
  waterfalls never. The ice: dark glassy blue-grey with snow blown over it in pale drifts, long cracks through the clear
  stretches, the low sun glinting on it; opaque once frozen. Frozen hard (over .9) it BEARS YOU: supportAt counts its
  surface as a floor (`iceFirm`), so you walk out on it dry-footed; the ducks and swans stand on it (`floatY`); the
  contact shadows lie on it. SKATERS (SKATE/skateTick): three townsfolk skate near the bridge -- each a long
  figure-of-eight over the ice, arms out to the sides swinging with the strokes (`skate`), leaning onto each skate in
  turn and into the turns (an.roll); by day, not in the rain.
- **Sledding** (sled.js, index.html SLEDS/sledTick, `?sled=0`): while snow lies (SNOW over .5), by day, two children
  sled down the steadiest slope near the green (searched at load: an 18 m run dropping all the way, at least 2.2 m in
  all, on open ground -- no water, sites, hedges, tree trunks or props (index.html `clearOfStands`) across both
  children's lanes, every 1.5 m; the cheap height profile first, the lanes only for a run that would win -- ~20 ms).
  The steepest such run is taken if it drops at least `SLEDS.drop` (1 m): in gentle country (seed 7) a run of a metre
  or two does, the sleds going slower -- a 2.2 m floor used to leave such a seed without sledding. (Seed 7's run used
  to go through a tree.) Each child is two figures, sitting on
  the sled and walking, shown in turn: sitting at its back, tipped with the hill (an.pitch), pushing off and gathering
  speed by the slope against the snow's drag (to 6.5 m/s), snow kicked up behind when fast; at the bottom off and
  trudging back up pulling the sled on its rope (a line from the hand to the sled's curled front); a wait at the top,
  and again, the two 3.5 s apart. Sleds are blocks.js meshes (runners curled up in front, posts, five slats).
- **A snowball fight** (index.html SNOWBALL): in snow the children at tag lob snowballs at each other now and then
  (each every 1.4-3.4 s, at the nearest within 2.5-9 m, aimed where they are running to): an arc 1.3 m high over 0.8 s,
  a burst of snow where it lands (createPuffs) and, three times in ten, a laugh from the one it hit.
- **A snowman** (index.html, blocks.js `ball` shapes): on the far side of the children's green from the bonfire,
  looking into its middle -- three balls of snow, coal eyes and three coal buttons, a carrot nose, stick arms raised a
  little and an old black hat; there while the snow lies (SNOW over .35: built as it settles, gone as it melts).
- **The maypole** (maypole.js, index.html MAYDANCE): in spring a 6.5 m pole stands in the middle of the children's
  green -- a wreath of greenery and flowers at its top, a gilded knob -- and on a fair day the children dance round it
  instead of playing tag: each holding a ribbon in a raised right hand (`ribbon`), half going one way round and half
  the other, weaving in and out past each other; the ribbons (a strip each, sagging and fluttering, in fair colours)
  re-laid every frame from under the wreath to the hand that holds it. At night and in the rain the pole stands with
  its ribbons hanging; when the dance ends the game of tag takes up from where the children are.
- **Kites** (kites.js, index.html KITE/kiteTick, `?kites=0`): on a dry day, two children stand on the upwind side of
  the green (WIND_DIR: the way the grass's gusts travel) and fly kites out over it -- a two-coloured diamond on a sagging
  string, its tail of bows snaking out downwind. The line pays out as the wind takes it; the kite climbs, sways across
  the wind, banks into its swings, lifts in a gust (grass.js `gustAt`: the grass's own gusts on the CPU) and now and
  then turns a loop. A fine day's breeze now comes and goes over minutes (index.html `breeze`: .45..1.25, the grass,
  smoke and windmill with it): below KITE.wind the kites sink and are reeled in and lie in the grass by their flyers
  until it freshens. The flyers hold the string up (`kite` gesture) while there is a kite on it; they go home at dusk and
  in the wet (out of your sight: outToPlay). Their spots keep off sites and tree trunks (`clearOfStands`); the
  leapfrog line too. Two draws (the kites and tails; the strings as lines), CPU-placed.
- **The swing** (swing.js, index.html swingTick, `?swing=0`): on the green's edge (5 m out, clear of the bonfire,
  the snowman and the kite flyers, on level ground) an A-frame of rough poles with a crossbeam, two ropes and a board
  seat. By day in fair weather a child swings on it -- seated (`pose: "sit"`), hands up on the ropes, leaning back on
  each forward swing (`swing` gesture), the body tipped with the ropes (an.pitch) -- and another stands behind and
  pushes each time the seat comes back (`push`: on the world clock, in step with the seat). The seat rides a
  pendulum of .36 swings a second, what 2 m ropes swing at; without the children it eases to rest.
  YOU CAN RIDE IT: by its seat, "click to sit on the swing" -- the child on it hops off and sits on the grass by the
  frame watching, the other goes on pushing, and you swing (index.html `swingSeat`: resting `swing`, the camera on the
  seat each frame); click to stand up.
- **Working down low** (people.js gestures' `crouch` -> CROUCH, carried on the compiled parts with the legs' length,
  skeleton.js adds `crouch x work x legLen` to an.rest): a gesture done low bends the knees -- the washerwoman crouched
  at the water's edge scrubbing (.42 of the legs), the berry pickers (.12), the beekeeper (.15), a child out of breath
  with its hands on its knees (.1) -- easing in and out with the gesture's strength. Declared on the gesture: any figure
  doing it crouches.
- **Leapfrog** (leapfrog.js, index.html leapTick, `?leapfrog=0`): two children at the green's edge (clear of the swing,
  the fire, the kites and the hedges) take turns: one crouched as the frog (skeleton.js `an.rest` -- the same lowering
  that lays the cattle down folds a child's knees -- and the hands-on-knees `puff`), the other running up from wherever
  it stands (round the frog, at the line's turn), vaulting over its back (`leap`: the hands forward and down; the body
  pitched forward through the arc, .75 m high) and landing crouched 1.5 m on, the frog springing up to go next. A
  cycle of 2.2 s; they work their way 10 m along the edge and back. By day in fair weather (outToPlay).
- **Soap bubbles** (bubbles.js, index.html kiteTick `bubbleKid`): between the kite flyers a little one blows bubbles
  from a wand (`blow` gesture: the wand before the mouth for a breath of ~1.6 s, a stream of a bubble every ~.1 s, then
  down to the pot for 2 s). The breeze takes them over the green -- downwind with the grass's gusts (`gustAt`),
  wobbling, rising and sinking a little -- each a card drawn as a sphere: clear in the middle, the thin film's swirling
  bands of colour (sky.js `spectrum`, the rainbow's hues) toward its rim, a bright window of sky on its shoulder; they
  pop (swell a little and are gone) after 3.5-9 s or on touching the grass (each its own ground height). A pool of 48,
  one draw. **Z** (held): you blow them too, off ahead of you (`blowYours`).
- **The shepherd's flock** (pasture.js, `?flock=0` none): on a level round of open country 90-180 m from the town, a
  shepherd walks his loop with his crook (.55 m/s), standing a while every 20-40 s to let them graze; seven sheep follow
  in a loose bunch behind him -- each to its own place in the flock, turned with him, kept apart -- heads down to the
  grass whenever they stand (their `graze`); his dog runs wide circles round them, one way and then the other. By day;
  in extrasHerd; the shepherd a talker.
- **Children bathing** (index.html BATHE/batheTick): in summer, on warm fair days, three children wade knee-deep off the
  town's bank downstream of the stone-skimmer (`bankAt`, then out toward the river's middle until the water is .3 m
  deep) -- ambling about their patch of shallows (only where it stays knee-deep), and now and then turning to the
  nearest and splashing at them (`splash`: bent forward, both arms sweeping the water up, in turn) -- spray thrown their
  way and rings on the water (stones.js `spray`, now exported, and `ring`), a laugh now and then.
- **A child skimming stones** (index.html SKIM/skimTick): further along the town's bank (`bankAt`, the washerwoman's
  bank search, now shared) a child throws a stone every 4-9 s, a sidearm throw (`skim` gesture) let go at the swing's
  forward peak -- stones.js `throw({ p, dir })`, the same stones as yours (G): skipping, ringing and spraying, but quiet
  (no count shown, the dog does not fetch them). By day, in fair weather.
- **The washerwoman** (index.html washer): on the town's bank a little below (or above) the bridge, where the bank is
  clear, a woman bends over the water scrubbing linen (`scrub`: bent forward, both arms down in it, working in turn),
  rings spreading from her hands every second or two, her basket of washing beside her (blocks.js). By day, not in the
  rain. In extrasHerd; a talker.
- **The night watchman** (index.html WATCH): after dark a man walks the town wall's walk, from the river end of the
  west wall round the south to the east wall's and back, a lantern in his left hand (its light on the walk: the
  lanterns' glow) and a spear in his right; every minute or two he calls the old verse -- "Hört, ihr Leut, und lasst
  euch sagen: bewahrt das Feuer und das Licht!" -- in the people's language (WATCH_CALL: de en fr es it ru cs). He
  keeps to the floor 6 m up (over a gate passage, at the walk's height). In extrasHerd; a talker.
- **The juggler** (juggler.js, index.html SHOW, `?juggler=0` none): on the open south side of the market square a fool
  in motley (the wardrobe's `jester`: red-striped tunic, saffron hood, green hose) keeps three balls going -- the
  `juggle` gesture (forearms out, the hands bobbing in turn at 1.5 Hz) and a real cascade: three throws a second,
  each ball two beats in the air from one hand to the other in a 55 cm arc and one beat carried, the hands' places
  read from the posed figure every frame (the composite's ends). Five people stand round watching and every 9 s
  applaud for a moment (`clap`, each a little late or early; a patter of synthesized claps within 30 m). By day, not
  in the rain. In extrasHerd; talkers.
- **The bonfire** (bonfire.js, `?bonfire=0` none): beside the children's green (the first level round of ground just
  past its edge) a ring of eleven stones with four logs crossed in it and five log seats round it. As night falls
  (dark .45, not in rain; eased over 5 s) it is lit -- seven flame tongues standing on the logs, facing the eye,
  swaying and flickering (white-gold at the root, orange, red at the tips), forty embers rising on wobbling paths and
  winking out, a 13 m pool of firelight on the grass breathing with the flames -- all one additive mesh in the
  night's glow scene, shaded from the time on the GPU; its crackle is the environment's fire (environment.js, fed the
  distance to it scaled so it carries 35 m). Five villagers sit on the logs, facing the fire, while it burns -- the
  first of them PLAYING, a lute in hand and strumming, songs on a lute, fiddle or recorder (index.html MUSICIANS: the
  same player as the bard at the fountain, one graph a musician) -- and a couple DANCES to it in the seats' gap (the
  fire's `floor`), circling each other face to face, stepping, arms up and swaying (`dance`); there is room for you at
  the end of every log, beside the one sitting there (click to sit) (in extrasHerd; talkers, so they
  chat). By day the ring stands cold, the seats empty. The stones and logs: blocks.js (shared with the wall lamps).
- **Children playing tag** (tag.js, `?kids=6`, 0 none): on the flattest open round of ground nearest the town's
  middle (a 9 m green the country's wanderers could stand on, level within a metre) six children of the period play
  tag by day. "It" counts 1.8 s facing the middle, then chases the nearest it may catch (no tagging straight back for
  4 s), aiming a little ahead and bursting over the last two metres; the rest flee when it comes within 6.5 m --
  curving round along the green's edge rather than out of it -- and jog about or stand catching their breath when it
  is far. Long sprints tire a runner (6 s to spent, then 40% slower), so catches come every few seconds. Real run
  gait (people.js `run`, by species.js `runs`), the catcher laughs (speech.js vocal). Pure logic on the fixed sim
  tick from the children's state and a seeded stream, so deterministic; in the townsfolk-at-play herd (index.html extrasHerd: one draw shared with the juggler's and the bonfire's people),
  talkers (they chatter, can be greeted), home at night. YOU CAN PLAY: walk onto the green on foot and you are one of
  them -- it may chase you, and a touch makes you it ("You're it! Catch one of them"); reach one (85 cm) and they
  are it ("Got one! Now run"); walk off while you are it and the nearest child takes over. (Your part is local: a
  guest's children would go their own way from there.)
- **Pigeons** (pigeons.js): on nearly half the roofs a few rock doves (and the odd white one) sit along the ridge
  (architecture.js lifeOf exports each roof part's `ridges`: its top line end to end), bobbing their heads; every 35-90 s
  one takes off, wheels round over the lane on beating wings and lands back in its place; at night they sleep. One
  card a bird facing the eye (sitting: side view; flying: the shape from below), all from time and seeds on the GPU.
  STARTLED (`pigeons.scare({ x, z, r, delay })`): the bell's first strike, a near clap of thunder (under 3 km), the
  fireworks' first bangs (F), a thrown stone coming down within 14 m -- every pigeon in reach goes up at once, the
  ones nearest the fright first (it spreads at 25 m/s), round a wider, higher loop and home 10 s later, with the
  clatter of wings if you are within 45 m. One fright at a time (a uniform: where, how far, when).
  A second flock pecks about the MARKET SQUARE's paving round the cross (the same module on four short lines on the
  ground, `share: 1`): walk in among them (within 4.5 m, on foot) and up they all go, back ten seconds later.
  And in late autumn CROWS pick over the stubble of the grain fields (the same module, black, none white, three lines
  across each field): come within 9 m and up they go.
- **The smith's sparks** (sparks.js): while the smithy's smith is at the anvil (village-life holders carry their
  workshop's `trade`; a cooper's hammer throws none), every blow throws a spray of sparks -- out low and fast, arcing
  down, gone in half a second, brighter by night -- and rings the anvil (a struck-steel ting within 35 m). The blows
  keep the `hammer` gesture's own time: once a second on the world clock, landing three quarters into it; where they
  land is the smith's hand at that moment (index.html `anvils`).
- **Reeds** (reeds.js): 900 clumps where the banks of the river (and the lake) run into the water -- found by walking
  out from the water's middle to where the ground comes up out of it, then standing the clump in the last 1.2 m of
  shallows or 0.4 m up the bank. Three crossed cards a clump, five blades a card cut in the shader (tapering leaves; one
  in four a cattail: a stalk with its dark brown head), swaying with the grass's wind, straw-gold in autumn. One mesh.
- **Fish in the river, and leaps**: a world without a lake (a grown map) stocks its river instead -- 24 fish in its
  deep water (RIVERF = riverRange(.7): 70 cm or more, home the river's line) -- and its swans and ducks float on it
  (RIVER_FLOAT = riverRange(.3); before, with no lake they took the whole land for their range and waddled on the
  grass), a pair of swans and a flotilla of ducks. Now and then a fish -- or the lake's dolphin -- leaps
  clear in an arc, nose up and down (`an.pitch`), with rings where it leaves the water and where it falls back;
  when, from its place in the herd and the shared sim clock (LEAP), so every peer sees the same leaps.
- **Greetings**: walk up to someone -- within 4.5 m, facing them -- and they wave (the `wave` gesture, people.js,
  laid over whatever they were doing for 2.6 s) and say "hello!" in their own language and voice; walk off past 9 m
  and they wave you goodbye. Each greets you at most once a minute (index.html GREET, greetTick). While greeting (and
  while you stay close) the head turns to you as far as a neck goes (+-70 degrees, eased): `an.look`, the skeleton's
  head turn about the vertical, two fifths of it in the neck and the rest in the head (skeleton.js LOOK). Since
  2026-11-08 the neck's share is a turn about the vertical through the neck's root -- the neck swings round and the
  head (hung beside it on the body, a mammal's; or on it, a person's) rides that swing and adds its own -- where before
  it was a turn about the neck's own axis, a pill spun about its length, so the head turned alone as if on a pin. The chatter and the
  greetings speak through one `utter(talker, figure, {text | vocal, mood})`: language, voice, distance law, pan, face.
- **The meadows' drifts** (cloudshadow.js `meadowPatches`, on the ground): the lawn is never one green -- broad drifts
  a little drier and yellower, others lusher and deeper, at two scales (~60 m and ~20 m), from the same smooth noise.
- **The wind by the weather** (grass.js WIND, `windAt()`): one strength for everything the wind moves -- the grass and
  its lawn texture, the grain, the leaves, the flags, the washing, the reeds, the chimney smoke -- a breeze on a fine
  day (.85), more in snow (1.3), rising with the rain (1.2, 1.6, 2.2: a gale in a storm), eased over a few seconds;
  the flags and the washing never blow backwards, a gale only snaps them harder.
  The rain slants with it (weather.js: steeper in a gale) and the snow is blown sideways once it rises past a breeze. Falling leaves and
  chimney smoke are carried further downwind the harder it blows. The windmill's sails turn with it too, lazily on a still day,
  racing in a gale (and the millwork inside with them).
- **Moss on the roofs** (architecture.js finishShade): weathered patches of dull green on every patterned face that
  slopes and looks up (a roof; never a ceiling, never a floor), more on the north side where the sun is short -- two
  octaves of the shared smooth noise, the moss keeping a third of the roof's own colour.
- **Cloud shadows** (cloudshadow.js): on a clear day soft shade patches slide over the land at the clouds' drift
  (1.5 m/s along +x) -- two octaves of smooth noise over the world's x/z, about a sixth of the land under a few
  clouds, a third under half, nearly half under many (O on a clear day), each 36% darker at its heart. One function
  (`landShade()`) on everything that lies on the land, so it darkens together: the ground, the roads, every building
  material (pattern, finish, plain stone) and the trees' leaves; none in rain or snow (the sky is grey all over) or
  after sunset. (The people and animals keep their light: small, and quick to walk out of it.)
- **Spray at the water wheel**: where its paddles strike the river a fine white mist puffs up and drifts downstream,
  all the time it turns (a puff every .12 s within 80 m of you; createPuffs again).
- **Dust behind the carts**: on a dry day (no rain, the roads dry) a rolling cart within 70 m of you kicks up dust
  behind each back wheel, a puff every .2 s drifting back and up and spreading (breath.js `createPuffs`, the same
  pool as breath on a cold day: brown, bigger, slower). One draw.
- **Raindrops splashing** (rainsplash.js): in rain, on the open dry ground within 10 m of you (not in a building's
  footprint, not on water), little crowns of spray pop up and are gone in a quarter of a second -- a ring of droplets
  thrown out and up and falling back, the drop's own jet, a ripple at the foot; a pool of 220 dealt round you again as
  each ends, as many in use as the rain is heavy. One draw.
- **Wet roads and puddles** (paths.js ROAD_WET, in the road's own shader -- no extra draw): rain soaks the roads over
  about a minute (faster the harder it falls), and they dry over four after it stops. Soaked, the packed earth darkens
  by a third and puddles spread in its hollows -- a smooth lumpiness over the ground, deepest along the wheel ruts,
  the water standing higher in it the wetter it is -- showing the sky's colour (the horizon's, by the hour), more of it
  the flatter you look across them (a puddle at your feet shows the mud), a darker rim of wet earth round each, and the
  drops' rings on them while it still rains (as many as on the river).
  The market square's paving takes them too (2026-10-23): one shader function for both (cloudshadow.js `puddleShade`,
  PUDDLE: the sky, clock and rain the roads' ROAD_WET shares), on the level faces of a finish rule that says
  `puddles` (town.js marketFinish: the paving) -- so the square's puddles fill and dry with the roads'.
  The same wetness (cloudshadow.js `WET`, which ROAD_WET.wet is) darkens the buildings: their roofs by up to 30%, walls
  by 10% -- outside faces only (archmat.js finishMaterial: not a room's inside, a ceiling or a floor).
- **Ducklings** (ducklings.js): behind every duck three to five ducklings swim in a line, each where its mother was
  a moment before -- her wake kept as a trail of points every 6 cm she swims (160 of them), the ducklings 38 cm apart
  along it, so they follow her curves and bunch up when she stops; bobbing on the ripples, at the water's height.
  Each is one card facing the eye, drawn in the shader side on and turned to the way it swims: a fluffy round body
  sitting low, a big head, a dusky back over a yellow face and breast, an eye stripe, a little bill. One draw for all.
- **Frost** (index.html FROST, late autumn): through the night the grass rimes white (the ground's snow input at .58,
  grass.js GROUND_SNOW -- the fringe's stalks whiten with it), forming over 2.5 minutes of dark and melting by morning.
- **Lying down to rest** (skeleton.js `an.rest`/`restT`, a species' `rest` in its asset -- cow, ox, sheep, ram .75; deer,
  reindeer, dog .7; camel, bactrian, pig .8: how far down it lies, a share of its legs' hip-to-foot length, skeleton.js
  `legLength`): the body is lowered so many metres and each leg's IK aims its foot as much higher, so the legs fold
  under it by themselves -- no new pose data. A herd animal of such a species lies down for some of its stops (REST:
  three in ten by day, most at night), head up instead of grazing, lowering itself slowly (.35 m/s) and getting up
  quicker (1.1 m/s) when it walks on; the shepherd's sheep lie down through his stops, four in ten (pasture.js `lie`).
- **Grazing**: a grazer standing between walks lowers its head to the grass -- its species' `graze` (radians, in its
  asset: horse and zebra 1.25, deer and reindeer 1.1, oryx and blackbuck 1.05, cattle and sheep 1, camels .7, pigs and
  boar .5, rhino .45; and nosing the ground: bear .6, dog .55, fox and wolf .45), eased down over a second or so and up again when it walks on (or you mount it). skeleton.js
  `an.nod` turns the neck about its root and swings the head -- hung beside it on the body -- about that same root, in
  the body's frame; an extra marked `"nod": true` (the manes along a horse's, a reindeer's, a giraffe's neck) rides
  down with them.
  The HENS in their yard peck: a bird with `peck` (radians) standing about dips every second or so on its own beat --
  the body tipping forward over its feet and the head down with it (skeleton.js: half the dip each; a neckless head
  turns about its definition's `nodPivot`).
- **An eagle hunting** (index.html HUNT, huntTick): every minute or so by day, one of the eagles within 140 m of you
  with a hare, a rat or a hen within 70 m below it stoops: a 2.6 s dive, faster and faster, onto where the prey is
  now (nose down: an.pitch), and a 4 s climb back to its height on the way it was going, then it soars on. The prey
  bolts as it comes down (shyStep: a hunting eagle is a threat once it is low). Its wanderer is frozen while it hunts.
- **Come for bread -- or just to look** (index.html begStep; a species' `beg`, metres, in its asset -- duck 16, swan 14,
  horse 12, cow and goat (ram) 10, pig 9, ox and sheep 8): stand still on foot for 2.5 s and the animals of those
  kinds within their range come over, turned to you -- the ducks and swans paddling to the bank, the livestock to
  their fence (their range: as near as it lets them) -- the nose 2.2 m from you (BEG.stop plus its half-length), and
  wait there, a call when they arrive and now and then after (BEG.call: a duck oftener than a horse); a lying cow
  gets up to come (and does not lie down at your feet). Take a step and they go about their business (or are shy
  again: shyStep). `youStill` is the frame's (frameBody: the camera unmoved 5 cm, not riding, swimming or resting);
  `__dbg.setStill`. And a splash brings the water birds too: where a skipped stone sinks (stones.js `land`), the ducks
  and swans within 22 m rush to the spot (index.html `lureBirds`: at 1.6 times their paddling pace, for up to 9 s) --
  it might be bread -- and, finding nothing, go about their business.
- **Shy animals** (index.html shyStep; a species' `shy`, metres, in its asset -- deer 14, oryx and blackbuck 14, wolf 13,
  reindeer and zebra 12, fox 11, boar 10, hare 9, beaver 7, duck and peacock 6, cat 5, rat 4, the hens in their yard
  and the frogs 3, the turtles 2.5):
  come nearer than that, on foot or riding (not flying over), and it bolts straight away from you at a gallop by its
  legs' length (v^2 = 25 x its gait base: a deer ~4.5 m/s, a hen ~2), swinging back toward the middle of its range
  where running on would take it out, and keeps running 3.5 s after you were last too near -- then walks on from
  there, its route replanned. Ducks flee across the water, staying on it. (Your camera, read in the sim's tick: local.)
- **The old** (index.html OLD, people.js makePerson `old`): one country walker in seven (not a child) is old --
  grey to white hair (OLD_HAIR; the seed's draws unchanged; and a child is never grey: GREY_HAIR), stooped a little from the hips (the chest held tipped
  forward 0.2 rad: skeleton.js an.pose), walking at .62 the pace, a walking staff in the right hand (tools.js, the
  `staff` gesture holding the hand forward so it stands clear of a gown); idle, they only look about, and in the rain
  they keep the staff down rather than their hands over their heads.
- **Carrying things** (index.html CARRY): one country walker in five (not the old) is on its way somewhere with
  something in hand -- a basket or a bucket hanging from it, a sack, a rake or a pitchfork upright (tools.js, the
  folk's holders; a child: a basket). With something in hand (`laden`: these and the old) a walker only looks about
  when idle, keeps it down in the rain, and greets you with a word but no wave.
- **Standing about** (index.html IDLE, idleTick): a wanderer stopped between walks, every 5-14 s, looks about (its
  head turned one way, then the other -- `t.idleLook`, which greetTick eases the head to) or for 2-4 s stretches,
  scratches its head or shades its eyes to look far off (people.js idle gestures `stretch`, `scratch`, `shade`, their
  strength `work` eased in and out over a third of a second); a child at tag who has stopped running out of breath
  puts their hands on their knees (`puff`). A greeting takes over at once. Display only, on the frame's clock.
  IN THE RAIN the people out walking hurry -- half as fast again (RAIN_HURRY, their gait clock with them, so the feet
  stay planted) -- with both hands held over their heads (`cover`, eased in and out), until it stops.
- **Washing lines** (laundry.js): ropes strung from an upstairs window to the one facing it across the lane (pairs of
  upper-storey windows of two houses, 4-10 m apart, facing each other, at about the same height; 16 at most), sagging,
  with the wash pegged along them -- sheets, shirts, breeches, stockings, cloths, in linen and the town's dyes -- each
  piece a 4x3 grid blown out of the line's plane by the grass's own gusts, more the lower it hangs; the shapes cut in
  the shader. One mesh for the wash, one for the ropes. The wash is taken in when it rains or snows and for the
  night (`update(t, out)`, 2026-10-24); the lines stay up.
- **Flower boxes** (windowbox.js): seven houses in ten keep a box under most of their windows (shutters, not glass;
  not a shop's wide opening): a plank box on the sill's outside (0.33 m out from the window's middle -- the walls are
  0.35-0.65 m thick) and two crossed cards of leaves and round blooms cut in the shader, all one colour a house
  (geranium, pink, daisy, violet, marigold, nasturtium), swaying a little in the grass's wind. Two meshes.
  In winter (foliage.js `SNOW`, 2026-10-24) the blooms go, the plants are cut back by a third and withered, and snow
  caps them; they had flowered red through the snow.
- **Window and door frames** (windowframes.js, 2026-10-24): every window on the glow's list gets jambs and a lintel
  standing a little proud of the wall's outer face and a sill reaching further out (the flower boxes sit on it), a
  flat-headed doorway its jambs and lintel -- in one colour a house (oak, weathered, or painted green, blue-grey,
  oxblood, white), pale stone round glass; an arched window its sill and a keystone at its crown (`FRAME.key`). One lit mesh for the town (`?frames=0` off).
  The boxes are wound by the wall's side (a left- or right-handed along-up-out frame): culled the wrong way round they
  hid inside the wall. A house's ROOF EDGES get boards too (`boards`, FRAME.board: 20 cm deep, upright): the outline of
  the roof's upper sheet but the ridge (architecture.js lifeOf `roofEdges` -- a shell roof is a closed slab, so its
  open edges are none; the up-facing triangles' outline is the eaves and the verges) -- a bargeboard up each gable, a
  fascia along the eaves, in the house's paint. The frames, boards, ridge tiles and chimney caps take the snow on their
  faces looking up (windowframes.js `snowyLit`, foliage.js SNOW): a bare terracotta ridge on a white roof read as a stripe.
  After rain they darken wet with the walls and roofs (cloudshadow.js WET).
- **Doorsteps and woodpiles** (2026-10-24): a door whose sill stands 5-50 cm over the street gets a stone step out in
  front (windowframes.js, `FRAME.step`, given `groundH`); and nearly half the houses keep a woodpile against the wall
  beside the door (index.html `WOODPILE`: split logs in courses, ends out, blocks.js logs, one lit mesh that takes the snow -- blockMesh may be given a material; propCols keeps you
  out of it). windowframes.js `wallFrame` -- an opening's along/out frame and a point off its wall -- serves both.
- **Cottage beds** (index.html buildFlora `BEDS`, 2026-10-24): under three in ten of the houses' ground-floor shuttered
  windows, two staggered rows of one tall garden flower along the wall -- foxgloves, irises, roses or lilies (the
  flower items) -- in the flowers' one batched pool, rebuilt with them by the season. The meadow's flowers keep off the
  sites, so there were none by a house. Never in a road, a wall or a prop; `?beds=0`.
  ALL the flowers (the meadow's too) and the woods' mushrooms (in the same pool) are hidden while the snow lies
  (`SNOW` > .5, the tick) and cannot be picked then -- they had grown through it.
  The BUTTERFLIES fly only by day, in fair weather and with no snow lying (the gate in index.html, not butterflies.js,
  which keys the startup cache's wings: they
  had fluttered at night, in the rain and over the snow), and the bees stay in while snow lies; the swallows are gone
  south in late autumn and while snow lies, and no moths come to the lamps in the snow.
  The DUCKLINGS swim behind their mothers in spring and summer only, with no snow lying -- folded into their own
  near-you cull at the end of the frame (it set `visible` last, so a separate season check before it did nothing).
  No FALLING LEAVES drift down while snow lies (the crowns are bare): hidden after leaves.update, which shows them by
  distance.
  The WASHERWOMAN stays home while snow lies, as in the rain (she knelt at the icy river while the town's wash was in).
  On a river frozen hard (`iceFirm`: the skaters' ice) the WATER MILL'S WHEEL stands, its millwork with it, and no
  spray rises off it; the windmill's sails turn on. The fisherman's SKIFF stays at its mooring (one out when the ice
  firms turns for home -- boatStep); the ducks and swans already stand on the ice (floatY). (The harness pins the animation clock: checked by the ice state the
  gate reads -- `?ice=1` firm, open water not -- not by watching the wheel.)
- **Farm wood** (town.js, 2026-10-24): the yards' sheds (the hen house, the pigsty, the stable) are boards
  (`timber/boards`), their posts, fences and gates planed wood (`timber/wood`), and the longhouse's woodwork and the
  railings planed wood too -- all were `timber/bark`, which read as zebra stripes (the town houses' woodwork had
  moved off it earlier the same night). The shed rule sits after the hay, floor and ground rules: the first rule that
  matches a surface wins, and those are the sheds' own parts too.
- **Roof boards only in styled towns** (2026-10-24): the painted bargeboards and fascias (windowframes.js `boards`) are
  given only where the town is built in the styles (a period without its own `houses`, periods.json) -- on a Greek
  courtyard house's roof they crossed its corners as two broad white bands.
- **Bank places clear of trees** (index.html bankAt, 2026-10-24): the riverbank spots for the washerwoman and the
  stone-skipper are checked against the trees too (treeCols, which buildFlora has filled by then), with more places
  to try for the skimmer -- the placement check had found the skimmer under a tree in two worlds of three.
- **The drip line** (index.html `DRIP`, 2026-10-24): round every house's foot a .55 m strip of trodden earth where
  the eaves drip and feet go (the lawn had run right up to the stone). The wall's face is found per side by stepping in
  from the footprint (which reaches past the wall: eaves, a margin) with hitsBuildings at three places, the middle
  answer kept (a doorway's hole, a frame proud of the wall), plus CR (hitsBuildings asks round a body's width). In
  1 m pieces, each left out on a road, in another site or in the water; snowyLit under landShade.
- **The fields' edges** (index.html `SKIRT`, 2026-10-24): a tilled field's soil slab (village/field-* `soil`, 12 cm
  proud) had straight sides -- a hard box edge. A skirt of earth now slopes from its top edge out to the grass
  (`SKIRT.out` .45 m), corners mitred, snowyLit under landShade; laid at runtime, the cached fields untouched.
- **The landing's gravel** (index.html, 2026-10-24): the river landing's apron (village/landing `apron`) has no finish
  and showed one flat grey. A thin gravel sheet is laid on it at runtime -- 60 x 36 cells, its tone mottled per vertex
  (linear colours: the sRGB tone raised to 2.2), snowyLit and under landShade -- at the floor supportAt measures, so
  the cached building stays as it is (no pregen rerun).
- **Barrels by the shops** (index.html `SHOP_BARRELS`, 2026-10-24): seven shops in ten stand a barrel or two
  (items/furniture/barrel) against the wall beside their door, on the side away from the lamp; never in the
  carriageway; propCols (`by: "barrel"`).
- **Cats on the sills** (index.html `SILL_CATS`, 2026-10-24): a cat or two asleep on a ground-floor window's sill --
  shutters, no flower box (windowbox.js now returns its `windows`), lying along it (`an.rest`, in the extras herd),
  its coat by the seed; `?cats=0`. They go in out of the rain and the snow (roostTick, while out of sight).
  And one lies on the market's paving by the corner of the fish stall, waiting for scraps (a small propCol: the
  shoppers step round it).
- **Wayside shrines** (index.html `SHRINES`, 2026-10-24): two or three a world along the country roads and tracks
  (`from` 75 m out of the market, `apart` 70 m from each other), `side` metres off the road's edge and turned to it --
  by turns a stone pillar (a step, the shaft, a niche with its dark hollow to the road, a small roof, an iron cross)
  and a wooden wayside cross with a pale figure under a little roof -- a few flowers at the foot. Clear of the road,
  buildings and water; propCols (`by: "shrine"`); `?shrines=0`. A stone pillar's niche holds a candle that glows at night
  (`LITTLE_LIGHTS`, with the grave lights: after every other lamp; the light a little in front of the niche -- inside
  the stone the glow's shape cut through it). Only in a period whose town has a church
  (periods.json `church`): none in a Greek, Roman, Egyptian, Chinese, Indian, Maya, Russian, Ottoman or Islamic town.
- **Icicles** (icicles.js, 2026-10-24): while the snow lies (`SNOW` > .5) icicles hang along the houses' eaves -- the
  level roof edges (lifeOf roofEdges, the fascia boards' lines; not the gables' verges), a board's depth down, every
  ~20 cm with gaps, 7-55 cm long and thicker the longer they are, a little off plumb. One lit mesh (~2500 in a town),
  hidden the rest of the year.
  The same module puts SWALLOWS' NESTS under some eaves all year (`ICICLES.nest`: one eave in three, one to three mud
  cups -- half bowls against the wall's top under the board -- in a mesh of their own).
- **The churchyard** (index.html `CHURCHYARD`, 2026-10-24): up to 46 graves round the church on the ground it has free,
  in rows square to it between `near` and `far` metres out of its walls: headstones with rounded tops (a blocks.js
  log across the slab, its round faces stone), some leaning (`tilt`), crosses of stone or weathered wood, now and then
  a flat ledger, and a low grassed mound before each, flowers on some. Never on a road (offRoad), in a building (inSites), by the water,
  under anything (openStand) or in the forecourt at the church door (`door`: the wedding gathers there). One snowyLit
  mesh; propCols so walkers go round (`by: "grave"`); `?graves=0` leaves it out.
  About one grave in four has a GRAVE LIGHT (red glass under a cap) that the night glow lights after dark --
  `LITTLE_LIGHTS`, appended after every other lamp (the glow takes `LAMPS` at most: they never crowd out a carried
  lantern).
- **Stork nests** (index.html `STORK`, 2026-10-24): two house chimneys a town (chimneyTops carry `home`), picked by
  its seed, carry a stork's nest: sticks in four courses round the capstone (`RIDGE.cap`) and a darker bowl, made of
  blocks.js logs in one snowyLit mesh, with a pair of storks (items/birds/stork, `pose: folded`) standing in it -- the
  mate turned well away from the other, and keeping the nest while it flies. A nested
  chimney gets `nest`, and smoke.js passes it over (a cold chimney). The nests are not in the sun-shadow bake.
  WHY THEY LOOKED LIKE STATUES (until 2026-11-03): both birds were rigid items in one pose with nothing animated; only
  the flier ever changed, 95 s in every 260 s with a per-nest offset, so the first flight came a minute or more after
  load, and it went 26 m straight up onto a 34 m ring, out of sight from the nest. A visitor saw two fixed birds.
  NOW (storkTick, storkMood, storkRoute; `STORK`, `STORK_POSES`, `STORK_MOOD`): each bird is a set of hidden item groups,
  one per pose of items/birds/stork (`storkSet`), the one shown switched. The mate (and the flier while home) lives a
  small state machine: stands, turns about (the yaw eased), bows, preens, clatters (head thrown back, the bill
  opening at 7 Hz: `clatter`/`clatter2`) and sits down in the bowl (`sit`, lowered `sitDrop`) -- at night mostly
  sitting, weights and durations in `STORK_MOOD`. The flier leaves `STORK.first` s after load, then after `rest`
  s at home, by day and dry only: a centripetal Catmull-Rom route (`storkRoute`) up toward a field, round `laps` times
  on a circle `field` m out and `high` m up (`clear` m over the ground at least), back in low over the roofs and onto
  the nest. It glides (`spread`), beats its wings continuously on the climb and in bursts otherwise
  (`flap-up`/`flap-down`), shows `landing` (legs down, wings braked) in the last metres, banks into its turns, and
  slows on the climb and the approach. The mate bows it off, and both clatter when it lands. In late autumn and in
  winter (`SNOW`) the nest is empty -- they are away south. `__dbg.storkNests` exposes them.
- **Ivy** (ivy.js, 2026-10-24): nearly half the houses' plain doors (`IVY.share` .45) have ivy planted on the side
  away from the woodpile (`d.pile`). From the root its stems wander up the wall and branch to the sides (`IVY.branch`).
  They go round the door and the house's windows on that wall, which are boxes with a margin, and stop where the wall's
  face ends. That edge is found by probing: frameDoors carry `probe(x, y, z)`, the same wallOuter ray, so a corner, a
  jetty's overhang or the eaves ends them. The leaves are three-lobed polygons, the older ones bigger and the young
  ones at the stems' ends a fresher green, tilted off the wall on their stalks. Their tips stir in the wind (a
  positionNode, `flex`). Leaves and stems are one snowyLit mesh each; ?ivy=0 leaves them out.
  Arched doors get it more often (`IVY.arched`: the church's, a merchant's), with a taller margin over the arch. A
  door's wall lamp (frameDoors `lamp`, from index.html `hasLamp` -- the same rule createWallLamps uses) is kept
  clear, and a stem that reaches the top ends there, under a top that is ragged along the wall.
- **Board shutters** (index.html `shutterGeometry`, 2026-10-24): the unit box each shutter is stretched from carries two
  ledges across and a Z-brace between them, a shade darker, proud on both faces (a shutter opens back against the wall:
  either face is seen) -- it was a plain slab.
- **Grime at the wall's foot** (archmat.js `GRIME`, 2026-10-24): an outside wall darker and a little green to knee
  height, its top line ragged -- by the pattern's v, which is the height over the building's ground for a pattern laid
  from the ground (not for one laid from each part's foot, `align: part`: no grime there). Faint RAIN STREAKS run down
  those walls too (`GRIME.streak`: a noise narrow across the wall, long down it, stronger low). (And the roofs' moss
  now mixes into what is already there -- it mixed from the bare colour and would have wiped anything before it.)
- **The sun's shadows** (sunshadow.js, 2026-10-24): the sun is static, so the buildings are drawn ONCE from it, after
  they are built, into two depth maps (an orthographic camera along LIGHT.dir, every caster on layer 7 with one plain
  override material): a FINE one sized by the town's core (the sites within `SUN_SHADOW.reach` 200 m of their middle:
  3072 texels, ~11 cm) and a COARSE one over every building (2048, ~40 cm: the mill, the farms, the windmill). The fine
  map draws every building too -- its square reaches past the core's circle, and a mill standing in it undrawn cast
  nothing (the fine map wins wherever it reaches); the coarse one is read, one filtered tap, only outside it.
  `landShade()` (cloudshadow.js) multiplies `sunShade()` in -- the ground, the roads, the walls, roofs and paving -- and
  the figures' shells too (shell.js, with their own world position and normal): four filtered comparison taps (fine), and in
  shade Lambert's direct share of the light taken off (times `depth` 1.5, at most .55 -- the world's high ambient left
  a shadow at Lambert's alone a smudge). Faint under a grey sky, none by night (`SUN.k`, set with the clouds'
  shadow). `?sunshadow=0` off. Trees do not cast (their shade blobs do that). The WATER takes them too, softer (.7 of
  the land's: what it mirrors is not shaded) -- the bridge's shadow lies across the river under its arches.
  **Figures cast too** (shadows.js, `SHADOWS.cast`): each figure within 40 m standing in the sun gets, besides the
  shade under it, its own sun shadow -- an ellipse from its feet away from the sun, as long as its height (composite.js
  `an._y1`) over the sun's slope, as wide as it is across that way, as strong as `SUN.k`. "In the sun" is read on the
  CPU (sunshadow.js `sunAt`): the fine map's view drawn once more at 1024 texels with its depth as colour (an RGBA
  float target -- a one-channel one drew nothing; no scene background for it, or the sky was its clear) and read back,
  rows as the shader samples them (v down) -- so nobody casts a sun shadow indoors or in a house's shade. Its edge is
  crisper than the shade under a body (`blobH` 1: the fall-off from .82 of the ellipse out, not from half). The carts
  cast one too (a body's `high`, 1.6 m by default).
  **Trees cast too** (index.html buildFlora, shadows.js `createShadeBlobs` `sun` blobs): besides a lighter shade right
  under the crown, the crown's own shadow -- an ellipse cast away from the sun as far as the crown stands high (`AWAY`,
  `SLOPE`), firm-edged, fading with the sun on the GPU (`blobSun` times SUN.k: none by night, faint under grey skies).
- **Ridge tiles** (ridgecaps.js): a row of half-round tiles along each roof ridge in the roof's palette's second
  colour (lifeOf records the ridge's `part`; index.html roofRuleOf finds the finish rule over it), each tile's lapped
  end darker; a thatch gets a thick roll. A HIPPED roof's hips are tiled too (lifeOf `roofHips`: an edge two up-facing
  slopes share at a crease that climbs -- the stone houses', the gatehouses' pyramids, the longhouses' hipped ends;
  ridgecaps.js follows a line from `ya` to `yb`; the pigeons perch on the level ridges only). Every chimney's top a capstone a little wider than the stack over a darker
  brick course (`RIDGE.cap`).
- **Leaded glass** (archmat.js `leadedGlass`, `LEAD`): glazed panes in diamond quarries, the lead opaque and dark, the
  glass faintly blue; an arched pane by its geometry in metres, a box pane by its uv. At night a lit glazed window shows
  the same diamond leading against the room's light (nightglow.js reads archmat.js `LEAD`; it drew a plain cross of
  bars), its light cut to a round head where the window has one (glowWins `arched`). The glass catches the sky by
  Fresnel (little square on, much at a glance) and each quarry a little askew, so the sky in it varies pane to pane.
- **A murmuration** (murmuration.js): 800 starlings over the farms' fields, ~34 m up, flying as one cloud that folds,
  stretches and ripples while it wanders over the land -- by day and at dusk (gone to roost once it is dark). Each
  bird is a chevron of two flapping wings turned along its own flight; where it is comes from the time and its three
  seeds alone (flockPos, WGSL), its heading from where it will be 0.12 s later. One draw.
- **Lamps and fireflies** (nightglow.js): a scene of its own drawn AFTER the tint, with the world's depth, so it
  keeps its brightness and walls still hide it. Most houses have a lamp burning: the light leaks round a closed
  shutter's edges, down the crack between its leaves and through the heart cut in each; an opened shutter or glass
  shows the room's warm glow and its glazing bars; each lamp breathes, and they come on one by one as the dusk
  deepens. Now and then SOMEONE INSIDE crosses the room in front of the lamp -- every 25-55 s a window, each on its
  own clock (its one phase: drawn once a window, not per corner, or it ran across the pane) -- a head and shoulders
  gliding past the glass in 3.2 s, bobbing as they walk, a dark shape across the light between the shutters too.
  Fireflies blink over the grass, more along the water (not in rain, snow or deep autumn).
- **Lanterns**: villagers out after dark (walking home, to the inn) carry a lantern in the left hand -- two in three
  of them (village-life `holders`, the lantern item in tools.js) -- and nightglow.js draws a halo round each and a
  pool of warm light on the ground under it (`setLamps`, 48 at most, placed every frame from the hands) -- and the fisherman's skiff carries one at its stern, its light on the water.
- **Splashes**: your feet going into water -- striding in from the bank, or jumping off the bridge -- make a splash
  as big as you came in hard (stones.splash: a ring, spray, a plunge); wading or swimming, a ring spreads from you
  every half second while you move.
- **Fireworks** (F, and by themselves on a festive night): `sky/pyro.js` writes the show, `sky/fireworks.js` fires it. A PROGRAMME
  (assets/activities/fireworks.json: early, hanabi, industrial, modern) is a list of acts, each so many volleys of so many shells;
  `score()` turns it into launches. The shells' kinds are the KINDS table in fireworks.js; every spark's place is worked out on the GPU
  from the clock. `early` has gold, silver and orange fire alone: true colour came in the 1830s. WHEN a town celebrates, by period, is
  assets/world/festivities.json; a period that is not in it had no fireworks (F still fires the plainest show). They go up over a landmark
  with a playing fountain (Montjuïc), else over the town. `?festive=0` none by themselves, `soon` at once; `?fwshow=<programme>`,
  `?fwkind=<kind>`, `?fwglow=0` (no light on the scene), `?fwtrail=0`.
- **The village dance** (dances.js, 2026-12-02): at the lit bonfire (or `?dancenow=1`), eight dancers on a floor 7.5 m
  from the fire (searched clear of plants, seats and slopes; `claim("dance")`), each period its own dance with real
  figures, stepped on the beat: the medieval BRANLE (a ring, double steps left and a single right) or BASSE DANSE
  (2026-12-03: couples side by side processing slowly round the floor in the measure R b ss d r d ss b -- reverence
  to the partner, branle facing them, simples, doubles, a reprise back), the Greek/Roman/
  Byzantine SYRTOS or the Greek/Byzantine KALAMATIANOS (2026-12-03: the twelve-step chain in the W hold), the Roman
  TRIPUDIUM (2026-12-03: three stamps and a step), the Ottoman/Islamic HALAY (open lines, hands on shoulders, stomps)
  or SEMA (2026-12-03: the Mevlevi whirling -- arms crossed, then each turning on the spot, one palm up and one down,
  the ring slowly revolving, a bow), the Japanese AWA ODORI (2026-12-03, besides the Tanko Bushi: hands up, a quick
  shuffle along the ring), the Chinese GUOZHUANG (2026-12-03, besides the yangge: the Tibetan ring, slow gliding
  then quick running steps, a turn, a stamp), the Russian KHOROVOD or KADRIL (2026-12-03: the village quadrille,
  four couples on a square -- bow, head then side couples crossing over and back, the women's star in the middle while
  the men stamp, partners turning, the drobushki stamping, a promenade on to the next side), the
  Indian GARBA (claps and turns) or RAAS (2026-12-03: two facing rings striking hands with their partners -- tali raas,
  the dandiya without sticks -- a turn, and both rings moving on half a place for a new partner each eight beats), the Japanese TANKO (the miners' bon-odori: digging, carrying, pushing), the Chinese
  YANGGE, for Egypt the tomb reliefs' IBAU (arms raised in an arc, claps, turns) and for the Maya the stamping XTOLES
  ring (2026-12-03), or a plain ROUND; the industrial age a longways SET (honour, forward and back, right- and
  left-hand turns, do-si-do, swing, the top couple casting off) or a WALTZ (couples turning a half turn a bar while
  circling the floor, a promenade every 16 bars) or a POLKA (the same turning couples in two-four, hopping), today the
  LINE dance (the Electric Slide: four walls, a quarter turn left each) or SWING (East Coast swing: couples in open
  hold -- triple step, triple step, rock step -- changing places every third time with the follower's underarm turn) or TANGO (2026-12-03: couples in close
  embrace counterclockwise round the floor, a 16-beat phrase -- the caminata's slow, slow, quick, quick, slow; the
  follower's ochos; a giro, the couple turning once round its centre). `?dance=<name>` picks one. New gestures in people.js: hold, shoulders, stomp, raise, bow, turnR,
  turnL, fold, waltz, groove, catch, throw. Dancers and players wear their period's leisure clothes (`LEISURE`: no
  hi-vis at the dance).
- **A Chinese city wall** (2026-12-03): the same `fort` setting, minus the plain parapet. The gate is a hipped roof of
  grey tube tiles over the arch, the towers have tent roofs, and the crenellated wall is laid in `qing-brick`, the
  blue-grey fired brick of a Ming wall (palettes.json; periods.json chinese town `walls`).
- **A Japanese town wall** (2026-12-03, periods.json town `fort` { tower, gate, parapet, roof }): a town of dwellings
  got a European curtain wall, merlons on every tower and battlements on the gates. Japan's now has a plain plastered
  breastwork (village/wall `parapet plain`), hipped (`tent`) towers like yagura and roofed gates, tiled in grey
  (`tile-grey`, tube tiles).
- **Byzantium's dome** (2026-12-03, town.js CHURCH_TOPS `dome`, periods.json byzantine town `churchTop: "dome"`):
  the Byzantine town's church drew a western slate spire; its tower now carries the onion drum under a lead hemisphere
  (village/church `byz dome`, `byz cross`, `byz cross arm`). And a jettied house in a plastered town (Byzantium's, the
  Ottomans' when they draw it) no longer always shows a timber frame: its upper storeys take the style's own finish.
- **Sun-dried mud plaster** (2026-12-03, palette `mud-plaster`): the `mud` palette -- the wet black-brown of a pig's
  wallow -- also plastered the Egyptian workshops and roof terraces, the beer house's roof, the asbad, the yakhchal's
  dome and the shaduf's platform, so an Egyptian town looked burnt from above. Those are now dry mud plaster, a warm
  tan; `mud` stays for the wallow and the smoke-dark ovens and kamado.
- **Each period's own well** (2026-12-03, town.js `finishName`, periods.json town `finishes` { asset: variant }): a
  civic building may wear a period's variant finish (finishes/<variant>.json, the same parts). The Maya and Egyptian
  wells were red fired brick, China's and Japan's the same grey-roofed well: now the Maya's limestone and cream plaster,
  Egypt's sun-dried mud brick (palette `mudbrick`) on a lime-washed platform, China's on grey hutong brick in
  basketweave under grey tube tiles (`tile-grey`), Japan's a timber igeta kerb under cedar shingles (`cedar-shingle`).
- **The lacus in lava stone** (2026-12-03, finishes/lacus.json, palette `basalt`; village/lacus.json pool): the Roman
  street fountain's four slabs were blue-grey granite in small ashlar -- now dark Vesuvian lava stone as at Pompeii, laid
  as great single slabs (`scale: 3`), against the travertine paving; and its water sheet's r and h were swapped (1.16 x
  1.8 m in a 1.76 x 1.16 m basin), so a strip of water stood out through both long slabs -- now it fills the basin.
- **Warm yard earth** (2026-12-03, town.js yardFinish, palettes `dust` and new `wallow`): the hen yard's scratched
  ground was a cold grey taupe and the pig wallow shared the fields' `earth`; now sun-dried ochre-brown for the hens and a
  warmer, wetter brown for the pigs' mud.
  The hen yard's patch no longer ends in round disc edges: a fringe of small scratched spots (`scratched fringe`,
  `scratched crumbs`, 61 low discs on the outer rims only) frays it into the grass; the pig yard's trodden ground the
  same (86 discs).
- **Market awnings you can see** (2026-12-03, village/market.json, items/furniture/market-stall): the stalls' striped
  awnings (madder, woad, green, one per stall) were laid at the cloth's own scale -- 2 cm bands, 7 cm a repeat -- and
  read as plain beige from across the square; now `scale: 8`, broad market-cloth stripes.
- **House by house** (2026-12-03, archmat.js finishShade, `HOUSE_VARY`): the same house built once and set down along
  a street was the same colour every time -- outside walls and roofs now drift in warmth and brightness over the town (a
  noise ~15 m across: walls -5..+7 %, roofs older-browner or newer-redder), so neighbours differ by a shade. Shader
  only, no memory. `?housevary=0`.
- **Terracotta roofs the right way round** (2026-12-03, palettes.json `coppi-terracotta`): a pattern's palette slots
  mean different things -- coppi lays its tiles in slot 0, the gaps in slot 1 -- and `terracotta` (laid out for brick:
  cream joints first) had put CREAM tiles over orange gaps on 16 roofs (the Greek house, stoa, domus, the Greek and
  Roman ports, kapeleion, thermopolium, the Alhambra, Cordoba...): now orange tiles over dark gaps. (The Hanse quay's
  `fieldstone` likewise ordered for sampietrini: setts 0, sand 2.)
- **Hanse brick, fieldstone quay** (2026-12-03, assets/patterns/palettes.json, finishes/hanse-port): the Hanse
  warehouses' brick a deeper red-brown (it read pink-red in the sun); the Hanse quay paved in a new `fieldstone` palette
  -- warm grey-brown cobbles -- not the Roman sampietrini's basalt.
- **Rivers end at the rim** (2026-12-03, index.html mapWater): where a river runs off the land's round edge and no sea
  goes on past it (or the river stands above the sea), the water sheet's vertices past the rim are drawn in onto it -- its
  cells had hung out over the sky in grid steps. `?rimclip=0`.
- **Earth banks** (2026-12-03, index.html groundOverlay): a ground face steeper than ~55-70 degrees -- a gorge's wall,
  a cut bank, the mesh's step at a quay's foot (the dredged berth 2.4 m under the water against the quay 1.4 m over it) --
  is bare warm soil of the lawn's own brightness, no blades: it had been lawn, green cliffs and a green wedge under the
  quay wall. `?steep=0`.
- **Softer tracks** (2026-12-03, paths.js trackFrag): the dirt's mottle in smooth noise at two scales and the stones as
  small round pebbles -- the per-cell hashes had read as a checkerboard of half-metre squares with square white specks.
- **Warmer fountain squares** (2026-12-03): the period fountains' 8 x 8 m paving was all grey granite -- now Rome's
  lacus on travertine, the cesme on limestone, the Victorian drinking fountain on Pennant sandstone (assets/finishes). (2026-12-03: the roofed well's square too -- Japanese, Chinese, Russian -- pennant flags, and its roof weathered wooden shingles, not grey tile; the Indian well platform's sandstone; the modern plaza keeps its granite)
- **Meadow patches** (2026-12-03): the lawn drifts in field-sized patches (~20 m) warmer -- toward straw and
  buttercup -- or cooler -- toward clover -- only where the blades grow (index.html groundOverlay `MEADOW`, the fringe's
  stalks the same: grass.js), so a green is not one colour to the horizon. One noise lookup a ground pixel. `?meadow=0`.
- **A clear first sight** (2026-12-03): where you come in (`?cx`/`?cz`, by default just south of the town) and a lane
  9 m along your first look toward it are claimed (`claim("start")`, `"start view"`), and the plants whose crown reaches
  in are dropped before the field is built (code/js/plants/render.js `drop`) -- the start had you standing inside a shrub in
  most periods, the first sight a wall of leaves.
- **Games on the green** (sports.js, 2026-12-02): by day in fair weather (or `?sportnow=1`) a game on open flat ground
  12-90 m from the green (`claim("sport")`): FOOTBALL (medieval, industrial, modern: three a side on an 18 x 11 m
  pitch with goals of poles -- logs before, whitewashed in the industrial and modern ages -- keepers, dribbling,
  passing, shots, tackles, a goal cheered then a kick-off; today's sides in red and blue shirts over shorts, earlier
  ones in scarlet and woad sashes, keepers in their own colour), KEMARI (Japan, China: a ring keeping the ball up,
  each settling it with one touch before passing), TRIGON (Rome: three throwing to each other), ULAMA (the Maya ball
  game, on the town's own BALLCOURT: two a side in loincloths and hide yokes -- red and dark -- crouched low, the black
  rubber ball struck back off the hip on a low arc that bounces once in the alley; a late runner misses and the other
  side has the point; now and then one sends it up through a ring -- the whole side's arms up. The court's standing
  players and the villagers' work spots there make way for it: `PLAYS_ULAMA`), TUG-OF-WAR (2026-12-03: Egypt, as the
  Saqqara tombs show it: four a side on a hemp rope with a red rag at its middle, leaning
  back hard -- the `pull` gesture -- the rope heaving to and fro on a wandering drift until one side drags the rag
  1.2 m over, cheers, and both line up again; bouts of 10-100 s; the rope is the game's "ball" mesh), the DISCUS
  (Greece, 2026-12-03: four athletes in turn step into the throwing place, turn one and a half times and let the bronze
  discus fly 16-26 m on a low arc; it hops and lies, the thrower fetches it back while the others watch it; on less
  than 32 m of level ground, trigon instead), WRESTLING (2026-12-03: the Ottoman/Islamic yagli gures in oiled
  leather breeches, the Indian kushti in the langot, the Byzantine pale: two wrestlers on a ring of sand circle crouched,
  lock -- the `grapple` gesture -- and shove each other over the ring until one is thrown, bent double, the winner's
  arms up and the four onlookers clapping; the ring is its "ball" mesh), GORODKI (Russia, 2026-12-03: three players
  in turn throw a heavy bat, flat and spinning, from 13 m at five birch pins standing in the "town", a 2 m square of
  laths; struck pins fly out and lie; when all have thrown they walk up, take their bats and stand the pins again --
  pins, bats and laths are the game's `props`, a mesh each moved by sports.js), ARCHERY AT THE BUTTS (medieval,
  2026-12-03, by the town's seed instead of football: four men with longbows on a line, two straw butts on stands 30 m
  off with a painted face -- cloth, woad ring, gold; each in turn nocks, draws to the jaw (people.js `aim`: bow arm out,
  string hand at the cheek, side-on; the bow held upright, `follow: 0`) and looses; the arrow flies its arc and sticks in
  the boss or the turf; two arrows each, then all walk down, pull them and walk back -- the bows in hand by tools.place,
  `sportHold`) and CATCH
  everywhere else; a pitch that
  does not fit falls back to catch. `?game=<kind|0>`.
  Two or three games for most periods (2026-12-03, sports.js GAME_FOR, the town's seed picks): archery also in Japan
  (kyudo), China (one of the six arts), Byzantium and the Ottoman and Islamic towns; tug of war also in Japan
  (tsunahiki), China (the Tang court's bahe), India and the industrial sports day; wrestling also in Greece and Rome
  (the palaestra), Egypt (Beni Hasan) and Russia -- the Egyptian, Greek and Roman wrestlers in loincloths.
  FRISBEE (2026-12-03, modern, besides football): four on a ring 16 m across tossing an orange flying disc -- flat
  and quick at shoulder height (~9 m/s, a little rise), curving off its line, caught with the arms up (sports.js keepUp).
  PATOLLI (2026-12-03, Maya, besides the ballgame -- the boards scratched into floors at Tikal, Palenque, Becan): four
  kneel (people.js `kneel`) round a red cross painted on the ground, a track of squares out along each arm and back;
  in turn each shakes five beans (`cast`) and throws them -- the beans lying dot up move the pebble on, all five ten
  squares. A game prop may now say its `shape` (box, ball; log unless it says). The Maya town's ballcourt flag draws
  with the town's seed, as the game does.
  SKITTLES (2026-12-03, medieval, besides football and the butts -- the Kegelspiel): a 12 m lane of boards with a
  kick-plank at its head, nine pins in a diamond on a square bed at its end; three bowl in turn (crouch, `cast`) and the
  wooden ball rolls down the boards. A pin it passes close to falls away from the blow, and may take a neighbour with
  it; the pin boy rolls the ball back and stands the pins again after every third ball. `?game=skittles`.
  The field now keeps 2.4 m from any tree's trunk (was 1 m: a pine stood between the 2.5 m samples, on the lane).
  KABADDI (2026-12-03, Indian, beside wrestling and the tug): four a side in the halves of a chalked court (12 x 8 m,
  midline, end and baulk lines), the defenders crouched in a chain that edges in and follows the raider along. The
  sides raid in turn: the raider crosses the line, stalks in and out, then tags one and dashes home (the tagged one out,
  past his end line) or the chain closes round him and holds him down (he is out); the winners' arms go up and one of
  their outs comes back; a side all out comes back whole (a lona). About 14 s a raid; sashes scarlet and woad.
  `?game=kabaddi`. Its chalk lines are the first FIXED props (sports.js `fixed: true`): one mesh, laid in 1 m pieces on
  the DRAWN ground once it has come (burrows.js terrainSampler), each tilted to the slope between its ends -- at groundH
  half the court sank under the terrain's mesh, which may stand 15 cm off it (terrain_data.js `tol`).
- **Onlookers at the game** (2026-12-04, sports.js `createWatchers`, index.html sport): six of the village (a third
  may be children, in their leisure dress) stand a step off the field's long sides -- all round a ring game -- each
  where the ground is clear (no tree, prop, wall or water; none on the Maya court), turned to the ball as it goes (to the
  players' middle in a game with nothing in the air), arms folded or hanging, one now and then pointing; when the
  players cheer (a goal, a bout or a pull won) three in four cheer too, a moment after -- arms up or clapping. They come
  and go with the game (its party). `?watchers=N` (0: none). The game and the fireworks are also played in the asset
  viewer (assets.html Activities; docs/assets.md), the game's pieces shared through activities.js.
- **Clapping along, and the show** (2026-12-04, dances.js `createClappers`, index.html villageDanceTick/watchShow): four
  of the village (one may be a child) stand round the dance on the side away from the fire, facing the floor, clapping
  and swaying on the beat, each resting a few bars now and then (`?clappers=N`, 0-6). When the night's FIREWORKS go up
  (the festive show, or F) the dance stops -- its clock held, so it goes on where it left off -- and dancers and clappers
  turn to the latest burst (fireworks.js `lastBurst`), arms folded or hanging, most throwing their arms up a moment after
  a burst (all of them for a salute), a few waving. `?watchshow=0`: they dance through it. (fireworks.js `lastBurst` returns the latest burst that
  has happened: a flash is listed at its launch, its burst the rise ahead.)
- **A bench by the game** (2026-12-04, index.html sport): items/furniture/bench (1.7 m), 3 m back from the middle of a
  long side where the ground is clear, turned to the field, with two of the OLD (grey-haired, `old: true`) sitting on it
  to watch -- an arm up when the players cheer. No onlooker stands in front of it. The bench stays when the game is over;
  you can sit between them (a seat). Not on the Maya court. `?bench=0`: none.
- **The game breaks off** (2026-12-04, index.html sportTick/homeTick): rain or dusk while the game is in sight, and it
  stops: the ball is carried off, and players and onlookers go home along the paths (village-life.js `homeWay`: each to a
  house's door, and in at it) -- running with a hand up against the rain (3.4 m/s), walking at dusk (1.4 m/s), each after
  a moment's pause. The two on the bench get up (each swapped for its standing self a step in front of the bench) and
  follow, slower and never running. The goals stay; the game is not played again until no part of it is in view (the
  party's rule). Out of sight it ends as before. `?breakoff=0`: they play on while you watch.
- **The balls** (2026-12-04, activities.js `ballMesh`, `rollBall`): each made as it is -- a modern football white with
  its twelve black patches (at an icosahedron's corners); an older one tan leather, its two seams crossing round it; the
  kemari's white deerskin with its waist seam (the seams rings of stitch beads -- a disc wider than the ball hid it whole
  when it turned face-on); and every ball ROLLS, turned by how far it went (distance over radius, about the level axis
  across its way). The rope, the wrestlers' ring and the discs do not. In the asset viewer too.
- **A room at night** (2026-12-03, index.html `ROOM_LAMP`): under a roof after dark, the frame's night tint eases over
  1.2 s from the street's blue to a lamp's amber, so a room you step into is lamplit, not moonlit. It changes only the one
  multiply pass's colour: nothing drawn, no memory. `?roomwarm=0`: as it was.
- **Lanterns under the market's awnings** (nightglow.js `createHangingLamps`, index.html): a lantern on a short chain at
  the front of each of the market's eight stalls (from the market asset's own `stall` parts: where each stands and
  which way it faces the square; 1.75 m up under the valance), one block mesh, its lights joining the wall lamps' list
  (wallLamps) -- the night's glow lights them, a pool on the paving, and moths come. The lantern itself is one helper
  (`lantern`) shared with the wall lamps.
  Paper lanterns in Japan and China (2026-12-03, `createHangingLamps(scene, points, paper)`): a round chochin between
  two black rings on a cord instead of the iron lantern -- Japan's pale washi, China's red.
- **Moths** (moths.js): round each of the ten lanterns nearest you (within 40 m: the wall lamps, the lanterns carried,
  the watchman's, the skiff's -- the frame's own lamp list) four pale moths flutter in erratic loops, in close to the
  light and out, beating; tiny bright cards in the glow scene. Not in the rain.
- **Wall lamps** (nightglow.js createWallLamps): an iron lantern on a bracket beside the door of the inn, the church
  and every shop (town.js sites carry their `trade`), horn panes pale by day; at night they join the carried lanterns
  in the glow's lamps (setLamps, 72 at most): a halo and a pool of light on the step.
- **Skipping stones** (G, stones.js): a flat pebble thrown low over the lake or the river skims while it comes in
  shallow and fast enough, each touch costing a fifth of its speed and kicking up spray and rings; too steep or too
  slow and it sinks with a plunk. The skips are counted (and your best for the visit). The rings are a public
  `stones.ring(x, y, z, strength)` for anything else that touches the water.
- **Chimney smoke** (smoke.js): the chimneys of the lit hearths (a building's `chimney` part: its top, lifeOf
  `chimneys`) smoke all day -- soft puffs placed by the GPU from the time alone, leaning with the grass's wind,
  growing and thinning as they climb; more on a cold day (snow, autumn). One draw for the town. Seven chimneys in ten
  smoke all year (`SMOKE.lit`, each chimney's `warm`); the rest light up only while the snow lies (2026-10-24: every
  hearth burning in winter), their puffs shrunk to nothing the rest of the year so they cost no overdraw.
  The farm LONGHOUSES have no chimney: their hearth smoke rises through the thatch at the middle of the ridge
  (`smokeHoles`, handed to createSmoke beside the chimneys but not chimneys -- no capstone, no stork's nest).
- **I** season: summer → half → full autumn → SPRING (flora rebuilds in place; `?season=spring`). In spring the
  deciduous leaves are the first pale yellow-green (flora.js SPRING_GREEN, by each card's own tint) and the orchard
  trees are in blossom -- apple pink-white, cherry white (a species' `blossom`): the fruit's places flower and half
  of each crown with them, drawn as clusters of dots, and their PETALS drift down round you (leaves.js, 240 at a time, from the trees in flower only: a tree's `bloom`); a fruit bush's berries are white flowers. No fireflies in late
  autumn; the mist thicker and the smoke more in autumn, not in spring. Leaves FALL from the trees within 45 m of
  you (leaves.js): 60 at a time in summer, up to 720 in full autumn, in the season's colours -- each from one tree's
  crown, swinging like a pendulum, spinning, drifting with the grass's wind, then lying flat five seconds and fading;
  dealt again to a tree near you when it has gone (the CPU writes four vertices; the fall is the GPU's, from time). In spring the YOUNG are out (index.html
  YOUNG; a species' `young` in its asset: { s, n, side, hop, name }; species.js makeYoung, scaled whole by geom.js
  `scaleDef`): the shepherd's first two ewes (else the meadow's) have TWIN LAMBS at their sides, two mares a FOAL each,
  a cow a CALF -- trotting with her, now and then gambolling a quick circle round her at a run, springing up off all
  four feet every few seconds (a lamb high, a calf hardly), and lying down by her side when she lies down.
- Underwater (below the water level over carved ground: lake, river or
  moat), the whole view washes blue-green with drifting light bands.

## Interactions

At most one action is available at a time, shown bottom-center:

- **mount / dismount** — click a loose horse within ~1m while looking at
  it. The camera sits at the rider's head (2.35m), movement drives the horse
  at double speed, its legs trot in step; click again to dismount.
- **lie down** — on a bed you lie flat: peers and your Shift+N copies show
  the lying figure (pose "lie" in `people.js`), not a seated one.
- **fly** — the dragon, the manticore and the hydra are mountable too
  (visit the monster pen). On a winged mount **E** climbs and **Q**
  descends (running, Shift on/off: faster); in the air gravity is off, the mount never
  sinks below the ground it crosses, walls still block, and it moves 1.5x
  faster. In flight the wings beat on their own clock and the legs hang
  still, while head and tail keep the pace of movement (faster with
  Shift, as on the ground); on the ground the legs trot and the wings
  rest folded. Landing
  is holding Q down onto support; dismounting needs solid ground. Peers
  see a flying mount beat its wings from the pose altitude alone.
- **pick up / put down** — a barrel or sack lying on the quay, in a yard,
  on the ground, on a cart bed or on the barge's deck offers "click to pick up"
  (not one a dock hand is already heading for); you carry it in front of you
  (it rides carts and the barge with you) and "click to put down" sets it
  on whatever is in front of you. A piece in your arms is out of the
  chain until you drop it; drop it on the quay rows and the carts take it.
- **open / close** — every building exports its doorways and its windows
  (all storeys, palace included); a hinged panel swings ~110° on click.
  Closed doors are genuine walls. Glass was a luxury: only buildings
  flagged `glazed` (the palace, the church) have glass panes, every other
  window is a wooden shutter. All panes share two InstancedMeshes (glass,
  shutters): each hinge is a bare transform whose matrix feeds its
  instance when it swings, so hundreds of openable windows cost two draws.
- Stairs whose one side is open carry a balustrade along the flight (a
  baluster per step, close enough to stop the walker, plus the handrail);
  the top landing stays open so you can step off, and stairs against a
  wall need none. Stairwell openings in upper floors are railed the same
  way (`wellRail`): the drop edges get posts and a rail, the landing's
  stretch stays free.

## The bow (archery.js)

B takes the bow out or puts it away (a counter shows the quiver, 24 to
start). With it out the mouse is the bow: hold to draw (~0.8 s to full
draw, the view closing in a little, the player's own body in the draw
pose with the bow in its left hand), release to loose, right button to
lower it; clicking a stuck or fallen arrow close by takes it back. An
arrow leaves at 14-50 m/s by the draw (the square root of it: a half draw
already carries it past 100m, a full one about 240m at 45 degrees, as a
real war bow), falls under gravity with a little
drag and is traced every frame in steps of at most a metre against the
ground, the water, the buildings' colliders (only the sites its path
crosses), tree trunks, moving decks and every composite figure (a
bounding sphere, then each part as a capsule). It sticks where it hits,
a little way in: still targets keep it in the world; a cart, the barge
or a figure keep it in their own frame -- a figure's in the very part it
struck -- so it goes along. In water it floats a while and is gone.
People and animals are struck alike, no reactions yet. All arrows are
one InstancedMesh; the twang and the impacts (wood, body, earth, splash)
are synthesised once. A shot is sent to peers (op `arrow`), who fly it
too.

## Tableware (tableware.js)

The inn's mugs and jugs and the food on its plates are not building parts
but data the building exports (`vessels`, `dishes`), built as separate
objects because they change: each vessel an open stoneware shell (seen
into) with a floor and the drink inside as a disc at its level -- 90%, 60%
or 30% of the way up, or none when empty (dealt out in turn; ale in mugs,
ale or wine in the jugs), the disc as wide as the inside at that height.
Within reach and looked at -- standing, or seated at the table (the drink
comes before "stand up": look away to rise) -- a click drinks one level
down, or eats the bread, cheese or sausage off its plate. Both go to peers
(ops `drink`, `eat`). Water vessels are the same thing: the fountain's two
buckets on its rim and the stable yard's stone trough (a box vessel, an
unseen solid box keeping you out of it) show their water at the same
empty / 30% / 60% / 90% levels and can be drunk from.



## A rider is parted once (2026-09-25)

A rider on the tour is ONE figure -- the horse's parts and the man's, fused in a single def -- so a blow has to
part it: the struck one falls and the other goes on (the horse riderless, the man on foot). `onStrike` decides
whether the figure it was handed is still that fused one, and the test used to be a count of parts: more parts
than a horse has, so it must be horse-and-man. It is not. A man in a hat with a braid has thirty parts and a
horse twenty-five -- so felling the horse and then shooting the man who walked on parted him a second time,
and a fresh horse appeared out of nowhere under him.

The rider now remembers the figure it was MADE as (`fused`), and only that one can be parted; parting clears
it. `ref/rider.html` shoots both orders and counts the figures in the world: the first blow adds two (the horse
and the man, the fused one hidden), the second adds none.

## Driving (driving.js, 2026-11-24)

A period with `vehicles` (assets/world/periods.json; or `?cars=N` in any world) has motor cars instead of carts: `N`
(default 6) going round the highway's lane loop as traffic, half as many PARKED on its verges, and street props on the
verges between them (litter bins, now and then a parking sign or a meter, facing the oncoming traffic: index.html STREET). Where each stands -- the parked cars, the lamps, the props clear of
both -- is picked by driving.js streetSpots (tested in test/drivecheck.mjs); index.html builds them. On asphalt, STREET LAMPS every 35 m along the
loop (24 at most), their arms over the road, lit at night with the wall lamps; a car crashes into the column. Click beside a car, looking at it, to get in; W/S throttle and brake (S held when stopped: reverse),
A/D steer, Space the handbrake (the rear slides), Q switches the view (the driver's seat / behind the car), E the horn;
click again, stopped, to get out by the driver's door (or the first free side).

- **The model** is one 2-D rigid body per car on the ground plane (`DRIVE` in driving.js holds every number): mass and
  moment of inertia from the item's box; engine, brakes, air and rolling drag along it; the tyres bleeding away its
  sideways speed (`grip`, less on the handbrake: `slide`); the steering by the bicycle model (turn rate = speed x
  tan(steer) / wheelbase, the lock fading with speed); the slope's pull downhill. Height, pitch and roll come from the
  ground under its four wheels; then the car is lifted until no wheel, and no point of its underside (15 points over
  its length and width, half a wheel's radius up), is in the ground: on a hill steeper than the tilt's clamp, at the
  foot of a slope or over a crest, the wheels' mean alone buried an end or the middle -- up to 1.1 m, 35 of 300 steep
  spots (2026-11-26). The car goes up at once and down eased. It steps at 120 Hz whatever the frame rate. The eye
  in it is set after `traffic.update` has moved it (index.html `seatCamera`): set before, it sat on the car's last
  pose, and on a slope the car bobbed in view.
- **Crashes** are impulses along the contact normal: a car against the world (index.html's `blocked`: walls and fittings
  from 30 cm up -- a kerb is driven over --, trunks, standing props, water over 60 cm) is put back and bounced (`eWorld`);
  car against car by separating axes, with the turn an off-centre blow gives (`e`); a knocked street prop (a disc `r` round of `mass` kg) slides, spins
  and above `prop.topple` m/s falls over. A traffic car struck leaves its lane as a free body; once it has stood still
  `rejoin` seconds with you 60 m off, it goes back to the nearest point of its lane. The traffic keeps `laneGap` behind
  whatever is ahead and stops short of you standing on the road. A crash bangs (louder the harder); your engine hums with
  speed and throttle (a sawtooth through a low-pass, three "gears").
- **Lights** follow the hour (`dark`): day-running lamps whenever an engine runs (the `lamp` paint's meshes get a lit copy
  over them -- items.js groups carry their `roles`, architecture.js itemMesh keeps them on the mesh); from dusk dipped
  headlights -- a halo at each lamp and a beam laid on the road ahead, row by row on the ground there -- and red tail
  lamps, in the night's glow scene (nightglow.js: drawn after the darkening); brake lamps bright whenever a car brakes,
  their halo by day in the world's scene.
- **Built with its joints**: architecture.js `itemJointed` (assemble.js `itemSplitOf`) builds an item split, each copy its
  own, so a car's driver door opens as you get in and out and its front wheels steer (`setDrive("steer")`).
- **The roads** of a period with `"roads": "asphalt"` (periods.json; the modern one) are sealed: paths.js `sealedFrag`
  draws ways 3 m wide and more as asphalt (its aggregate, patches, a white edge line either side, a dashed centre line
  from 5 m), narrower ones as 0.6 m concrete slabs, wet and snowed like the rest (the width reaches the shader as the
  `roadW` attribute). Such a period's highway is 9.6 m wide (paths.js `world.roadW`): the two lanes where the old
  road's were, a 2.1 m PARKING STRIP outside each edge line, where the parked cars stand.
- **Where there is no highway** (a world without the grown map's), the traffic goes round the town: index.html
  `townLoop(F)`, a one-way rectangle on the town frame's streets (town.js gives `xL`, `xE2`), parked cars on both
  sides. A car is parked only where the ground under its four wheels is level within 35 cm and nothing blocks it;
  pitch and roll stay within 0.6 rad whatever the ground.
- **Drivers**: each car of the traffic has someone at the wheel -- a sitting figure (people.js `makePerson` pose "sit",
  `sitAt` the seat marker's top) in a herd of its own (index.html `carFolk`), placed with its car every frame; a parked
  car stands empty. The car you take is yours: its driver is gone, and you are seen at the wheel only from behind (Q).
- **Plate glass**: a house asm with `plate` (a modern house: code/tools/archgen/modern.py) has its panes drawn as one clear
  sheet (archmat.js `leadedGlass(metric, plate)`: no lead, no quarries askew), not as an older house's leaded quarries.
- The wheels ROLL (each a `roll` hinge about its axle, code/tools/modern/kit.py `rolling`; the steered pair inside its steering
  hinge), turned from the way gone. Not yet: other players do not see you drive (the pose op
  has no car), no damage to the bodywork.

`node test/drivecheck.mjs` runs this physics headless (three.js from build/vendor, no browser): speeding up and
braking, a crash into a parked car, a bin knocked over, a wall, the lights by day and night and the brake lamps, and a
peer's car driven over the network (`traffic.remote`, docs/networking.md) -- one PASS/FAIL line a case, exit 1 on a
failure.

## The forklift (driving.js FORKLIFT, 2026-12-22)

In a modern town one forklift stands in a yard behind a block of flats over the shops (else behind a block of flats),
three pallets in a row ahead of its forks: one of cartons, one of sacks, one empty (index.html, the block before
`createTraffic`: the first stretch of level open ground 4-13 m out from the back wall, the truck's whole working strip
-- 2.2 m wide, from behind it to past the last pallet -- clear of walls, trunks and props, 6 m off the traffic's lane,
2 m off any street, out of every site and of the churchyard). The log says where: `forklift: in the yard behind ...`.
Click beside it to get in, as a car.

- **It drives** as the cars do (one 2-D rigid body, driving.js driveStep), with its own numbers from the spec: 4 t,
  wheelbase 1.55 m, top 5 m/s forward and 3 back, slow to speed up. Its REAR wheels steer (`steerMax` 1.05 rad, slow to
  fade with speed): the body turns about the front axle -- the sideways speed relaxes to `w x pivot` instead of 0, so
  the forks stay on the line while the tail swings out, as a real one's does. A and D still turn it left and right.
- **R raises the forks, F lowers them** (`lift` in the drive input; R's fishing and F's fireworks wait while you
  drive): the carriage eases to 0..3 m at 0.3 of its travel a second; the item's slides follow (`setDrive("lift")`:
  the inner mast half as far).
- **Pallets** are street props with `pallet: true` (index.html: `r` 0.5, their mass, `top`): drive the forks into one,
  low, and raise them -- when the forks' tops pass up through the pocket (0.1 m) with the pallet's middle 1.25-1.85 m
  ahead of the front axle, within 0.22 m of the line and turned less than 0.3 rad, it is picked up, and from then on
  rides on the forks (`p.carried`, its height `p.lift`), moving and turning with the truck, out of every collision.
  Lowered to the ground (forks under 1 cm) it is set down where it is. A pallet met with the forks low and not lined up
  is pushed by the carriage's face instead of bouncing off the truck's box. A pallet never topples.
- Not yet: pallets do not stack on one another, nor collide with each other (props meet only cars); the chains keep
  their length.

`node test/drivecheck.mjs` (2026-12-22) has nine forklift cases: its top speed, that A turns it left, the rear steer
pivoting about the front axle, a tight turn, forks raised and lowered, a pallet picked up, carried and set down, and a
pallet pushed by the carriage.

## Lifts (elevators.js, 2026-12-22)

Every block of flats and flats over the shops (code/tools/archgen/modern.py flats) has a passenger lift behind its stair:
a shaft 1.75 x 1.62 m in the east flat's corner by the hall (the east living room and kitchen give up that corner --
the living room its TV stand), its door on the hall at each storey, a pit in the ground floor's slab. The building
marks it with an `elevator` marker (its data: `ys` the floors' heights, `door` the doorway's x from the car's middle,
`wall`, `shaft` its inside box, and optionally `speed`, its own top speed in m/s -- the Burj Khalifa's 10, as the real
ones; LIFT.speed, 1 m/s, when left out) -- architecture.js lifeOf gives `def.elevators`; the building viewer shows the shaft
and its doorways but no car (the car is the game's).

- **The car** is items/modern/lifts/lift-car, one jointed copy a lift, a `lift-landing` at every floor (architecture.js
  itemJointed). It runs up and down at most 1 m/s, eased in and out (0.6 m/s2: a trapezoid, a slow creep for the last
  few centimetres); it waits at a floor with its doors open 4 s, then shuts them. Doors take 1.6 s.
- **Doors**: the car's and the landing's open together and only at the floor where the car stands; a landing's leaves
  are solid when shut (index.html `collides` -> `elevators.blocked`: the shaft's walls and every shut landing doorway,
  and inside the car its walls, so you cannot fall down the shaft, nor walk out between floors). Someone standing in
  the doorway holds the doors open (a safety edge: shutting doors open again).
- **Calling**: click the call button by a landing (`click to call the lift`); the car comes, a ding, and the doors open.
  In the car, click the panel (`click for floor N`) or press 1-3 (`Digit1..9`, the floor's number counted from the
  ground floor as 1) -- the doors shut and it goes. Each landing's indicator shows the car's floor and the car's
  displays (over the door and on the panel) show it too, with arrows while it moves (a canvas texture each).
- **Riding**: the car's floor is a moving floor (index.html `cartFloorsAt` starts with `elevators.floorsAt`), so you
  are carried as on a cart's bed; the lift updates before you move each frame.
- Not yet: villagers do not use it; one lift a building (the east flat's), not one a stair.

`node test/elevatorcheck.mjs` runs it headless (elevators.js `stepLift` and `blocked`, no browser): the shut
doorway a wall, the speed and easing, the doors opening only at the car's floor, the shaft's walls, walking into the
car, the car's own walls, being carried down, the doorway shut while it moves, the doorway holding the doors, a call
where the car already stands -- one PASS/FAIL line each (part of test/checks.mjs as `lift`).

The reach check (architecture.js `archAccess`, test/accesscheck.mjs) takes each lift as a connection: once the walk
reaches the floor just out of one of its landing doors, the same spot on every other stop is seeded and the walk goes
on from there -- so floors reached only by lift (the Burj Khalifa's observation decks, the Atomium's top sphere) count
as reached. A building without `elevator` markers walks exactly as before.

## The town's trade (economy.js, 2026-12-31)

Who makes what of what, what lies in each store, and what has to be carried where. The table is `assets/world/economy.json` (its `_about`
says what each word means); `town/economy.js` is pure, and `village-life.js` sends the people: they ask it what there is to do.

- **Every chain is closed.** What nobody here makes comes in at the landing (`imports`); without a landing whoever needs it does without.
- **Goods are carried**, in the arms or in the hand, by someone who walks: a mill without grain stands idle until some is brought.
- **Prices** follow what lies in store. Whoever works at a place tells you how it is doing.
- **Leisure**: the industrial period has a theatre, the modern one a cinema, a theatre and a fitness centre, with people who go there. The
  film (`arch/filmscreen.js`) runs on any building's `screen` markers. Football and the other games: `town/sports.js`.
- **A civic building with no plot left on the streets** goes to the outskirts, where the period has them.

`node test/economycheck.mjs` runs a town's trade with no browser: no unit lost, bread on the market.

## The seasons turn (plants/season.js, 2026-12-31)

A season's change alters the plants' look a little every frame; no tree is taken away and planted again. Out of autumn the way leads
through the bare wood, since a turned leaf never goes green again.
