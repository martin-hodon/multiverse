# Landmarks: support, reach and likeness -- the plan (2026-12-21)

Four bugs reported together -- the Golden Temple's towers on air, Carcassonne's walls not walkable, Malbork's ground
plan simplified, Neuschwanstein barely recognisable -- are one problem seen four times: the landmarks come in two
generations, and the checks that keep the newer ones honest do not reach the older ones, or have holes.

## What was found

| bug | cause | systematic? |
|---|---|---|
| Golden Temple: ~40 chhatris on the ring buildings stand 1.6 m out past the roof edge, 0.6 m over the roof | the generator offset them the wrong way (`- n * 1.6` instead of in); the support check (code/js/arch/check.js `floating`) passed them: (1) "inside a part" was counted over ALL copies of a part (meant for a ring's slices), so one corner chhatri set into a parapet carried all forty through their own column bases, a part of 40 copies; (2) touching = carried: a corner grazing a parapet holds a whole kiosk standing out over the walkway | yes: both holes are in the check, for every building |
| Carcassonne: the walls cannot be walked | the wall walk is a 2 m ledge marked `walked`, but the towers are SOLID cylinders across it and nothing leads up to it (no stair, no tower door); the generator draws raw boxes and columns, not the `ward` that Caerphilly is built from (walk through the towers, newel stairs, crenels); the reach check that would have said so (architecture.js `archAccess`) had lost its page and was run by nothing | yes |
| Malbork: simplified plan | the generator says it: "NOT BUILT: the outer bailey (the Vorburg)... ESTIMATED: the Middle Castle's plan" -- three blocks and a straight wall; no source plan to build to | yes: plans are estimated, not taken from a survey |
| Neuschwanstein: barely recognisable | 51 parts (Hohenzollern, its kin: 317, 157 of them components); the signature features -- the 65 m slender north stair tower, the turret clusters of the west front, the Romanesque arcaded windows, the narrow crag -- missing or generic; site a stepped flat terrace | yes: nothing says which features make a landmark itself |

The two generations, by how much of a landmark is raw `box`/`column`/`prism` (the rest: components, wards,
enclosures, rings, walls...): 45 of 144 landmarks are over half raw primitives -- teotihuacan 1.00, burj-khalifa 1.00,
palace-of-culture .96, djoser .92, potala .90, wild-goose-pagoda .88, golden-gate-bridge .87, meenakshi .84, knossos .80,
kizhi .79, kailasa .79, karnak .76, great-wall .74, forbidden-city .73, golden-temple .64, carcassonne .63, el-escorial .59...
(script in the session that wrote this; a `code/tools/archgen/rawratio.py` if it is kept). A raw box is not wrong in itself
(a pylon is a box) but it is where the rules of the newer buildings -- walls with openings, stairs that arrive, floors
reached, things that bear -- are not applied.

## 1. The checks (first: they find the rest)

1. **Support, done 2026-12-21** (code/js/arch/check.js):
   - "inside a part" names the copies whose faces close round the point, not "any copy" (`name#*`);
   - **OVERHANG**: a part's centre of mass (its surface centroid) must lie over the convex hull of the points where it
     bears on or hangs from carried parts, within `OVERHANG.reach` (.35 m); held only at its side (fixed to a face),
     within `OVERHANG.side` (.9 m: a cornice, an eave board). Roofs, glass, markers are not weighed. A part MEANT to
     stand out says so: `"cantilever": 2.5` (metres) or `true` -- a balcony, a hoarding, a flag on its staff, a
     corbelled turret (with its corbels drawn);
   - `node test/supportcheck.mjs [names]`: the support findings without a browser (archcheck.py still runs it all).
   - To do: triage the corpus findings (new overhangs; floating ones the "#*" fix uncovered); give `cantilever` to the
     parts that are right; add supportcheck to the suite once the corpus is at 0.
2. **Reach** (`node test/accesscheck.mjs [names]`, new runner for archAccess): every floor with headroom, and every
   `walked` surface open to the sky (terraces, WALL WALKS), reached from the ground as the game walks. Big sites need a
   coarser cell (Carcassonne at .25 m ran out of memory) -- `CELL=.5`. Caerphilly shows 10 small regions (158 m2) to look at.
   Then into the suite.
3. **Facts** (new): a landmark's JSON carries `facts` -- the sourced numbers that make it itself, each tied to parts:
   `{ "north stair tower": { "parts": ["north tower*"], "top": 65, "src": "Wikipedia" }, "footprint": { "length": 150 } }`;
   `test/factcheck.mjs` measures the assembly (a part's top, a plan's extent, a count of towers) and reports what is
   off by more than a tolerance. Cheap, and it turns "barely recognisable" into a list.
4. **Signature** (new, with facts): `signature: [...]` -- the five to ten features a visitor knows it by, each naming the
   part(s) that draw it; the check fails a landmark whose signature names parts it does not have. The list is written
   from sources first, then built to -- it is the brief for a rework.

## 2. Components (second: so a fix is made once)

1. **Fortification along any line** -- generalise `ward` (code/js/arch/castle.js, convex plans only) to a `curtain` that follows
   any polyline, open or closed, concave, stepping down a slope (terrain-following walk with steps or ramps), keeping
   what ward already does right (walk through the towers by doorways, newel stair in each tower, crenels as notches,
   talus, loops staggered, machicolations over gates). Options it lacks: tower kinds (round, D, square, OPEN-GORGE --
   Carcassonne's outer towers), tower roofs (witch-hat slate, low tile, deck), concentric rings with the lists between,
   hoardings, barbicans and twin-tower gatehouses, stairs up the curtain's inner face. For: Carcassonne, Malbork's rings,
   Great Wall, Kremlin, Avila/Dubrovnik-type town walls, village walls.
2. **Brick Gothic kit** (Malbork; also the Hanseatic churches and town halls): the stepped/blind-panelled gable, glazed
   brick bands, corbelled corner turrets, pointed windows in brick reveals, and the **Teutonic convent house** as a
   component -- four wings round a cloister court, church with its main tower, chapter house, refectory, dormitory.
3. **Romanesque Revival kit** (Neuschwanstein; also Hohenzollern's neighbours): arcaded biforium/triforium windows,
   a slender stair tower with a spire and its turret, turret clusters on corbelled bases, a balcony, the Palas block with
   steep gables and dormers; and a **crag** terrain (narrow ridge with cliff faces) instead of a stepped plateau.
4. **Placement on another part** for generators -- the Golden Temple bug was a hand-computed offset. `atop` exists for a
   part's top; add `on: { part, inset, edge }`: points along a named part's roof/top, inset from its edges, so a
   generator asks for "every 17 m along the ring's roof, 2 m in" instead of computing it.

## 3. Ground plans from a survey (code/tools/archgen/osmplan.py, 2026-12-21)

Plans were estimated by hand. Now `code/tools/archgen/osmplan.py` fetches a site's box from Overpass (mirrors in turn, backing
off -- the main server is often at capacity), keeps an EXTRACT in `code/tools/archgen/osm/<site>.json` (only buildings,
historic, barriers, towers, water, bridges, and only the tags a plan needs -- not the businesses' mails and phones some
outlines carry), and gives a generator the outlines in its frame: `Site(site, origin=(lat, lon), yaw).outline(name=...)`,
`.lines(barrier="city_wall")`, `.find(building="castle")`; `show` lists them, `svg ... [focus radius]` draws them. Data
(c) OpenStreetMap contributors, ODbL 1.0: an asset built on it says so in its _about. (Fetching is agreed, standing.)

Fetched: malbork (397 features), carcassonne (1090), neuschwanstein (37). What they show against the models:
- MALBORK: the whole castle relation (Zamek w Malborku) round all three parts, turned ~40 degrees off the grid; the
  HIGH CASTLE (Zamek Wysoki, a relation) square round its court; the MIDDLE CASTLE (Zamek Sredni, 3582 m2) a large court
  with wings on three sides; the GRAND MASTER'S PALACE (Palac Wielkich Mistrzow) on the river side; the GDANISKO with its
  long bridge-gallery; the mill (Mlyn); the outer wall ring and the moats' lines; St Lawrence's church in the Low Castle.
  The model: two blocks and a straight wall.
- CARCASSONNE: both rings and every tower (as circles: their centres and radii) -- the town is a shield-shaped outline,
  not the ellipse the generator draws; the Chateau Comtal's walls and towers, the basilica's cross plan, the barbican.
- NEUSCHWANSTEIN: the castle's outline along the ridge, ~25 degrees off east-west; PALAS (height 65 incl. the tower
  tag), its round corner towers and the stair tower (cone, 52 m, 24 m2), RITTERHAUS (36 m), KEMENATE (18 m, 3 levels),
  TORBAU (22 m) at the east end, the courtyard (6 m) -- heights tagged, usable as `facts`.

## 4. Order of work

0. Survey plans: osmplan.py (done; three sites fetched).
1. Checks: support (done) -> corpus triage (130/144 run: 43 with findings, docs list below); reach runner (done) -> coarse cell, corpus; facts + signature.
2. Components: curtain (generalised ward); placement `on`.
3. The four: Golden Temple (chhatris moved in, done; rest by the checks), Carcassonne on `curtain` (walk through towers,
   stairs, open-gorge outer towers, witch-hat roofs), Malbork on brick-gothic + curtain + a surveyed plan (High, Middle,
   Low Castle; moats; Gdanisko), Neuschwanstein on romanesque-revival + crag + its signature.
4. Then the raw-primitive landmarks by fame, each with facts and signature first.

## 5. The whole corpus gone through (2026-12-31)

All 287 landmarks were looked at in pictures and those whose text said "estimated", "guessed" or "simplified" were checked one by one
against what is published. What was missing round a monument is built when it is a real part of it, by generators several share
(`code/tools/archgen/`):

| script | what it adds |
|---|---|
| `close.py` | a cathedral's cloister and chapter house |
| `mughal.py` | the four-part garden, its wall and gatehouses, the mosque beside a tomb |
| `pisa_square.py` | Pisa's Baptistery and Camposanto |
| `versailles_garden.py` | the parterres, Latona's fountain, the Tapis Vert |

Each script's docstring says what is MEASURED, WELL KNOWN, ESTIMATED and left out. Where no measured plan was found the asset still says so.

`test/supportcheck.mjs` was read through for every landmark (`SHARD=0/6` ... to run it in parts). Most of what it still lists is no fault:
a bell or a chandelier on its chain, a finial whose tip only just enters the ball under it, statues that carry a roof (the finish places them).
