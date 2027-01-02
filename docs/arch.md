# The architecture engine

(The buildings are one of the kinds of asset in `assets/`; the definition language they share with
the creatures -- `use`, params, expressions, merging -- is described in docs/assets.md.)

A separate engine from the game's `architecture.js`: buildings described in JSON, assembled from named parts
down to arch profiles, and turned into triangles that meet **exactly**. `arch_lab.html` is its viewer.

    code/js/arch/profiles.js   the curve an opening's head follows, as mathematics
    code/js/arch/build.js      wall faces and extrusion -- where "exactly" is enforced
    code/js/arch/assemble.js   the JSON layer: params, expressions, patterns, parts
    assets/architecture/*.json   the buildings
    arch_lab.html      the viewer and the geometry's self-check

## What "exactly" means, and how it is got

Three properties, each one a thing that goes wrong in procedural architecture:

- **closed** -- every edge belongs to exactly two triangles. One means a hole; three means two pieces overlap.
- **no T-junctions** -- no vertex sits in the middle of another triangle's edge. A T-junction is not a hole in
  the mesh but it *is* a hairline crack on screen, because the two sides of it round differently.
- **the ring closes** -- turning a bay by one step lands its side face exactly on its neighbour's.

They are got by three habits. A **weld table** (a micrometre grid), so a vertex asked for twice is one vertex.
A **common cut grid**: before a wall face is triangulated, every strip is subdivided at the same set of
heights, so a pier's edge and the arch band beside it break at the same points. And a **derived boundary**:
the loops that the extrusion's sides are built from are chained out of the edges that belong to one triangle,
never declared by hand -- which is also why an opening reaching the floor needs no special case, being simply
a notch in the outer loop.

`arch_lab.html?probe=1` checks all three headless and prints where any failure is. The arena currently reads:
`244 triangles, 124 vertices, 40 instances, open edges 0, edges shared by 3+ 0, T-junctions 0`.

## The definition language

```json
{
  "params": { "bays": 40, "rOuter": 48, "wallT": 2.4, "storeyH": 10.5, "openW": 4.4, "springing": 5.6 },
  "parts": {
    "arcade": {
      "type": "ring", "count": "bays", "rOuter": "rOuter", "rInner": "rOuter - wallT",
      "height": "storeyH",
      "opening": { "width": "openW", "springing": "springing",
                   "head": { "profile": "semicircular", "seg": 24 } }
    }
  },
  "build": [{ "part": "arcade" }]
}
```

Any number may be an **expression** over the params (`"rOuter - wallT"`, `"storeyH * 0.62"`) -- parsed, not
`eval`ed: names, numbers, `+ - * /` and brackets.

**An opening is three heights**: the `sill` it starts at, the `springing` where its head begins (the top of the
straight jambs), and the crown the head reaches. An arcade is mostly jamb; a head sitting straight on the sill
is not an arch but a hole shaped like one.

**Arch profiles** (`head.profile`), all the same construction with the centres moved:

| profile | parameters | what it is |
|---|---|---|
| `semicircular` | — | one centre on the springing line: the Roman arch |
| `segmental` | `rise` | the centre below the line: a shallow arc through the same springing points |
| `horseshoe` | `over` | the centre above the line: the curve turns back in under itself |
| `pointed` | `spread`, `over` | two centres, `spread` half-widths apart: equilateral at 1, lancet above, drop below; `over` raises both centres that many half-widths over the springing -- the Maghreb's POINTED HORSESHOE (2026-12-22, Hassan II Mosque) |
| `trigonal` | `rise` | two straight chamfers to a point |
| `flat` | — | a square head, so a window needs no special case |

`seg` is how many segments the curve is drawn with, and it belongs to the *definition*: two pieces meeting
along an arch must be told the same number or they cannot share its points.

**Part types**

| type | what it is |
|---|---|
| `wall` | straight, with openings given one by one or as a **pattern**: `"pattern": "2-3-2"` is three blocks of two, three and two openings, `gap` apart within a block and `pier` apart between them, and the wall's length follows from the rhythm |
| `ring` | a round storey: one bay built in its own wedge and turned, so the copies meet exactly |
| `vault` | a ring of barrel vaults over the corridor between two walls. Its cross-section *is* a wall face whose single opening spans the full width, swept between the bay's radial planes rather than extruded straight; `clears` is the height it must spring above (the crown of the arches below), and the engine refuses rather than quietly roofing across them; `place` sets it round a centre of its own, as a ring's does (Milan's ambulatories, round the apse) |
| `steps` | seating or stairs -- the same part at two scales. A stepped cross-section swept through a bay's wedge, standing on `base` and rising `out` or `in`. `every`/`offset` say which bays get it: leave every fifth bay out and those gaps are the **vomitoria**, with a narrower, finer-stepped flight (`span`, `only: "every"`) climbing in them |
| `tunnel` | the void a passage runs in, as its surfaces: `floor` and `ceiling` are each `[height at rInner, height at rOuter]`, so a stair's tunnel has its ceiling straight on the flight's slope a head's height over it, and a landing's or a level passage's is flat. `faces`: `top` the ceiling, `sides` the two walls between floor line and ceiling line, `base`, `end-in`/`end-out`. Laid out like a parallel passage (`width`), same bay selection as `steps` |
| `column` | a drum of `sides` faces (from the detail level and its radius unless named: `detailFor`) |

Steps are triangulated from their OUTLINE, not filled as a grid of cells: both are exact, but the grid spends
a triangle on every cell under the steps -- a 33-step flight costs 1,100 of them, all masonry nobody sees --
where the outline spends two per step. The arena's seating and stairs went from 68,352 triangles to 21,504
that way, with the same geometry.

## The viewer

`arch_lab.html` — W/A/S/D + Q/E to fly, pointer to look, **T** triangle edges in red, **F** flat fill, **O**
orbit, **R** reload the definition. The readout gives fps, ms/frame, the split into cpu / gpu / rest, the
triangle and vertex counts, how many instances and how many draw calls. `?def=name` picks a definition,
`?probe=1` runs the geometry check headless (`&shot=`, `&eye=x,y,z`, `&edges=1` for the picture it takes).

## Straight buildings: placement, and the barrel vault (2026-09-24)

A ring needs no placement -- being a ring IS its placement -- but a straight building is nothing without one,
so `wall` (and the new `barrel`) take **`at`: [[x, y, z, yaw], ...]**, one entry per copy, exactly as `column`
already did. A wall is measured from its MIDDLE unless it says `"center": false`, which is how a symmetrical
building is written without arithmetic on every line.

**`barrel`** is the straight vault: the same cross-section the radial `vault` carries round a ring -- an arch's
head with the masonry above it, flat on top where the floor or roof above sits -- extruded along a line.
`width`, `springing`, `top`, `length`, and `clears` (the height its springing must not fall below, so a vault
that would cut across the arches it roofs is refused rather than built).

Three smaller things the cathedrals needed:

- **A parameter may be a WORD.** `"arch": "pointed"` in the params, `"head": { "profile": "arch" }` in every
  opening, and one line turns a Roman basilica into a Gothic one. A parameter may point at another
  (`"naveArch": "arch"`), so a part follows the building's own choice unless given one of its own.
- **A pattern's block counts are expressions**: `"pattern": "bays"` rather than `"pattern": "8"`.
- **`build` may be overridden by the caller**: the village builds a cathedral's walls, roofs and towers itself
  and asks this engine only for the arcades and the vaults.
- And a failing part now says **which part** it is: a bare complaint about a wall is no help in a building of
  fifty.

**A pointed head's rise is its `spread`**, and that is what makes a vault fit a height rather than a profile
being chosen by eye: the two centres stand `spread` half-widths apart and the crown then sits
`(w/2) * sqrt(1 + 2 * spread)` over the springing -- .87 of the span at spread 1 (the equilateral arch), half
of it at spread 0 (the semicircle). So the cathedral generator solves for the spread that fits the room it
has, and only where even a semicircle is too tall does the vault become a shallow `segmental` one.

## Vaults, domes and stairs (2026-09-24)

Three part types the cathedrals and Florence needed, and one way of placing copies:

- **`groin`** -- one bay of a groin vault, which is what a Gothic bay is roofed with: two barrels crossing.
  It needs no intersection to be computed. Over the bay's plan the soffit is simply the HIGHER of the two
  barrels, `y(u, v) = max(across(u), along(v))`: at a wall one of the two is at the springing, so the other
  draws that wall's arch; on the diagonal the two are equal, and that is the groin. (The LOWER of the two is
  the cloister vault -- the dome's shape -- which is why the two look like each other's negative.) `across`
  and `along` are separate heads, because a bay is rarely square and **a groin vault's crown is set by its
  longer arch**: Florence's aisle bays are 20.3m long against a 9.5m aisle, so their longitudinal arch is a
  shallow segmental one and only the transverse arch is pointed.
- **`dome`** -- a cloister vault over a regular polygon: Brunelleschi's eight webs on eight groins. Its
  meridian is an arch profile over its own span (the *quinto acuto*, the arc struck at four fifths of the
  span, is the pointed head at spread 0.6 -- which is how it was set out), and the horizontal section at any
  height is the same polygon shrunk to that meridian's radius, so the webs are the strips between successive
  polygons and the groins are where their corners line up. Two shells, inner and outer, with `oculus` left
  open at the crown for the lantern to stand on.
- **`flight`** -- a straight run of stairs, checked like the ring's: 12-22cm rise on a tread of 25cm or more.
- **`repeat`** on any placed part -- `{ count, step: [dx, dy, dz, dyaw] }` -- so a row of vault bays, a
  colonnade or the storeys of a tower is described rather than written out. (`place` is the placement list;
  on a ring `at` already means which BAYS are the part's own, so placement there is `place` alone.)

**A stair climbs a circle, so `spiral` places it**: `{ count, radius, x, z, y, dy, dr }` puts `count` flights
round a centre, each turned to follow the tangent and raised by `dy`. Given `curve` -- the same profile the
dome's meridian is struck with -- it reads that curve's radius at each step's own height and draws in by it,
less `inset`: the climb between a dome's two shells then stays in the gap. Set out any other way (a fixed
radius, or a centre left at the origin) the flights climb straight out through the vault and end in mid-air,
which is exactly what Florence's did until it was written down.

**A dome's RIBS are a part of their own**: eight box sections carried up the groins, set out on the same rows
as the webs, and emitted as a second part so they can be another stone -- white marble against the tile.

Florence's campanile is the case that shows why stairs turn: 84.7m of stair will not go up a 14.45m room in
straight runs, so it climbs in four flights a storey, turning at every wall -- twenty flights, 414 steps.

## In the village

Two buildings are built by this engine now, through `architecture.js`:

- **The Colosseum** (`colosseum.json`, code/tools/archgen/colosseum.py) is the whole building: `BUILDINGS.colosseum`, on
  its four-centred oval at its real size (`arena.json`, the earlier circular amphitheatre, is kept as an example).
- **Santa Maria del Fiore** (`florence.json`) is the whole church: `BUILDINGS.florence`. Real dimensions --
  four 20.3m nave bays, an octagon 45.5m across the flats, the dome springing at 54.8m to a crown at 91m --
  with the three tribunes, the campanile and its stairs. What the engine has no part for is a timber roof, so
  the nave's gable, the aisles' lean-tos, the tower's cornice and the lantern's cone are prisms of the
  village's own kind. **The climb is continuous and it is walked on the stone itself**: eight flights round
  the crossing to the gallery at 40m, eight more round the drum to the dome's springing at 54.8m, fourteen
  between the shells to the lantern at 90m -- and twenty in the campanile, four to a storey, from a door at
  the foot to the belfry at 84.7m. A building's parts may each have their own stone (`arch.colors`, by part
  name), which is how the dome is tile between marble ribs and the tower is banded.
- **The cathedrals** take their INTERIORS from it (`basilica.json`: arcades, clerestory, nave and aisle
  vaults) and the massing -- walls, roofs, towers, spires, buttresses, the apse (the old `gothicCathedral` generator, removed 2026-11-24).
  What the arcades replaced were square piers carrying nothing under a flat slab.

`buildBuilding` bakes the parts and their instances into ONE flat-shaded mesh in the village's own stone (the
village draws a static building as a single mesh and merges it with its neighbours), and two things the
village needs come from the definition's own numbers rather than being written twice:

- **The floor is read from the stone.** `archFloorField` indexes every up-facing triangle by its place on the
  ground and answers, at a point, with every surface height there -- the sand, a step of the cavea, the vault
  over a tunnel, the deck above. Where the building has a hole (a vomitorium), it answers with nothing. A
  guessed height field is how a walker climbs a slope the building does not have.
- **The colliders are the piers alone**, at the HALF angle between two bays: a bay is centred on its own
  angle, so a collider on the bay's angle stands in the archway you can see through.

## Not there yet

A floor with a stairwell as a part of its own (the towers' top floors are written as boxes and ring bays
round their hatches), the cross-gable and other roofs that intersect each other, balustrades, and the
room/floor layers above `part`.

## What a bay is, and which bays a part stands in

A ring of sixty is not sixty of the same thing. Every part now names its bays the same way:

    "every": 5, "offset": 0          every fifth bay is LEFT OUT (the plain cavea)
    "every": 5, "only": "every"      every fifth bay is TAKEN (the vomitorium's own pieces)
    "skip": [0, 30]                  ...except these, whatever the rule said
    "at": [0, 30]                    only these

The arena reads as 48 plain bays, 10 vomitoria and 2 main entrances on the axis, and the entrances exist
because the podium substructure -- a `solid` ring, an arcade with no opening -- is absent from those bays.
An absence is a doorway; nothing has to be cut.

## Steps that start where their neighbours have got to

`steps` takes a `first`: the height of the FIRST tread above the base, where `rise` governs every one after it.
It is what lets a mass standing on a tunnel head carry seating that continues the rows outside it. Without it
a stepped mass divides its own height by its own column count and comes out half a row off its neighbours --
which is exactly what the flanking seating did before, 27 rows of 67cm beside bays of 40 rows of 45cm.

The arena's numbers are chained so nothing is approximate: the row lattice is 70.5cm because the stair's 47
steps of 30cm then measure exactly 20 rows in plan, and the rows are 45cm on a 4m podium because the stair's
47 risers of exactly 20cm then arrive at row 12. Every radius in the definition is `rArena + row * rowRun` and
every height `podium + row * rowRise`, so seating that crosses a tunnel meets the seating either side of it
at the same rows, to the micrometre the welder works at.

A key beginning with `_` in `params` is a note, not a parameter -- the reason for a number can sit next to it.

## Surfaces, not solids

Most of a building is never seen from inside its own masonry. A part now says which of its surfaces to emit:

    "faces": ["top"]                  the treads and risers of a stepped mass
    "faces": ["top", "base"]          ...and the flat underside, which is a tunnel's soffit
    "faces": ["top", "sides"]         ...and the two ends of the sweep -- a passage's side walls
    "faces": ["end-in"]               the vertical at the near end (the two ends are named separately,
                                      because two pieces meeting end to end must not both draw the face
                                      between them: that is how you get z-fighting out of exact geometry)

A part built this way is a SHELL. It has boundary edges by design, and the self-check reports them as boundary
rather than as holes -- but everything else still holds: no T-junction, no edge used by three triangles, the
ring still closing exactly under rotation. The arena's whole cavea is four triangles per row per bay.

## How a cross-section is carried round: `plan`

    wedge (default)   swept between the bay's two radial planes -- seating, arcades, vaults
    parallel          run out along ONE ray at a fixed width -- a passage, which must not fan out to half
                      again its width at the facade; its width is the arch it comes through
    flank             the seating beside such a passage: bay plane on one side, passage wall on the other
    along             climbing ALONG the ring instead of across it

`along` carries a landing round the ring. The stair between storeys is a SWITCHBACK, and it lies entirely
PAST the arcade: level out of the ambulatory through one arch, then 28 risers of 20cm climbing inward inside
the cavea's own mass to a landing halfway up, then 27 back outward in the next bay, arriving at the floor above
exactly at the face of the cavea. So the ambulatory keeps its vault and its arches unbroken all the way round.

Two things that only arithmetic gets right. The return flight has one riser fewer than the first -- 28 + 27 of
20cm is the 11m storey -- so its treads are 31cm rather than 30, which is what makes both halves span the same
8.4m and land the top ON the floor instead of a step short of it. And a landing belongs to no single bay: it
straddles the two its flights climb in, so a part may be `turn`ed by half a bay, and its arc must be a bay PLUS
a flight's width -- a landing one bay wide reaches only the flights' centre lines and leaves half of each of
them hanging in the air.

A stepped cross-section's own sides stop at the treads, so they are not the walls of the stairwell: the wall
above a stair is a separate piece, floor to soffit. The landing's back and ends are walls too, but its front is
where the flights arrive, which is why a part can emit one side of its sweep (`side-in`, `side-out`) and not
both -- only the strip between the two flights is walled.

## An oval of four centres: `oval`

A Roman amphitheatre is not a circle and not an ellipse: it is set out from FOUR CENTRES, two end arcs about
(±c, 0) and two flatter side arcs about (0, ±d), meeting where the radii through the centres cross -- so every ring
of the building is an offset of the same four arcs, and a radial plane is straight through each. A `ring`, `vault`,
`steps` or `tunnel` part takes `oval: { c, d, ends, sides }` (bays in an end arc, in a side arc; odd, so a bay sits
on each axis) and its radii as the END arcs' (a side arc's are K = hypot(c, d) more). The part is built twice, as a
ring of the end arcs' bay angle and one of the side arcs', each copy turned and moved onto its arc's centre; the
side arcs' parts are named `"<name> 2"` (a finish rule for the name matches both). Bays are numbered as in a ring:
bay 0 on the +x axis, then on toward -z, `every`/`only`/`skip`/`at` choosing among all of them (assemble.js
ovalOf). The Colosseum's 15 + 25 bays a quarter are solved for equal bays on the facade (6.75m), which puts the
arena's end arcs at 15m radius -- an oval, not a lemon.

## Seating that ends on a walkway, a mass with a sloping underside, a stair cut as steps

`steps` takes `landing`: the last tread carried on that far past `rOuter` -- the walkway (praecinctio) behind a
maenianum's top row, and the mass under it, in one piece with the rows. `soffit: [yIn, yOut]` gives it a sloping
underside instead of a flat `base` (heights absolute, as `base` is): the seating over a stair that climbs under
it, the stair's headroom kept under the whole of it. And `use: "stair"` -- besides holding the rise and the tread
to what feet can climb -- gives the part a walking line, every tread's middle and width and the foot it is
stepped onto, as a `flight` has: the walk ramps it (its risers are not walls: three of them within a stride are
a wall's height, and the climb stopped there), the stair check asks its headroom and arrival, and its open sides
are railed.

## Two lessons from the arena's mouths and floors

**A wedge and a passage do not end on the same line.** A wedge's outer edge is the chord between its bay's two
radial planes -- at 40m that chord lies 5cm inside the radius it is named for -- while a parallel passage and
the seating flanking it start at the radius itself, square to the passage. Put a wedge of seating below a
vomitorium's mouth and a sliver of daylight opens between its last row and the top of the stair. So a bay with a
passage in it is built from `flank` pieces and a `parallel` piece all the way down to the arena, never from a
wedge: their edges are the same lines by construction.

**The top edge of a wall is a floor.** `wallFace` used to give every segment of an arch's curve its own piece of
masonry running up to the top of the wall, which cut the top edge once per segment -- and the top edge, extruded,
is the flat extrados of a vault or the top of an arcade. Arch `detail` therefore multiplied every flat floor in
the building. The masonry over a head is now two fans from ONE point on the top edge, over the crown (any convex
head is in plain sight from there), so the top edge is cut once per opening whatever the detail.


## Florence: which way a tribune faces, and where the church stands (2026-09-25)

Three lessons from finishing Santa Maria del Fiore, all of the same kind -- a number written twice.

**A ring's bays face where the place's yaw puts them.** A tribune is five bays of a ten-bay ring
(`skip: [0,1,2,8,9]`), and the five that are built are the ones centred on bay 5, a half turn from the place's
own yaw. The two side tribunes carried the yaws the wrong way round, so their arcades swept INTO the crossing
and their open side faced the fields -- which no picture of the east end shows and no measurement had been
asked for. `ref/trib.html` asks it now: for every bay, does it face away from the crossing?

**The marble and the roofs follow the tribune, not a copy of it.** The courses round a tribune were drawn as
full rings, so half of each hung in the air beside the church; the terrace and the cone over it are half rounds
too. They all come off one list in `architecture.js` (`TRIB`, the three seats with the yaw that points away
from the crossing) and are drawn as ARCS: `cyl` takes `a0` and `span` now, as CylinderGeometry always could.
A sector's edges are radial, so exactly half a round is a roof whose open side is the tribune's own diameter --
which is where the octagon's wall stands. Swept any further it pushes through the drum.

**A building stands in the middle of its site.** The world flattens the ground and keeps trees off a box
centred on the site, and Florence is set out from the middle of its NAVE -- with 43 m of church in front of
that point and 113 m behind. Trees grew through the apse. `zc` slides the whole church forward by half the
difference (it was already there for the nave; the crossing, the tower and the west front use it now too), and
the footprint is the true span about that middle.

**A door in the wall is not a door in the collider.** The tower's walls were four boxes, so Giotto's campanile
had 414 steps and no way in, and the facade's collider had one hole where the drawn facade has three portals.
The doors are named params in `florence.json` (`campDoorW`, `wingDoorW`, ...) and the colliders cut the same
holes from the same numbers. `ref/doors.html` walks each doorway and each blind wall between them, through the
game's own `collides()`.


## The masonry over a head, and what "in plain sight" cost (2026-09-25)

The face of a wall is triangulated by hand, and the piece over an opening -- between the head's curve and the
top edge -- was two FANS from one point on the top edge. The reason was sound: the top edge, extruded, is a
FLOOR (a vault's extrados, the top of an arcade wall), and giving every curve segment its own quad cuts that
edge once per segment, so every floor in the building multiplies with the arches' detail.

But a fan is only valid when every corner of the piece is in plain sight from its apex, and for a ROUND head
it is not: the chord from a point above the crown to a springing point passes INSIDE the curve. So the fan's
own rays cut across the arch, the shoulders came out as missing triangles, and a semicircular opening was
drawn as a coarse polygon with the arc floating inside it -- while the soffit behind it, swept from the same
curve, was smooth. That is what "the face does not follow the arch" was.

The piece is ONE polygon now -- along the curve, up the far side (broken at the cuts, because that vertical
stands against a pier whose edge is broken there too), across the top, down the near side -- and it is
EAR-CLIPPED, which is valid for any simple polygon and adds no vertex at all. The top edge is still cut once
per opening.

**A head may also overhang its jambs.** A horseshoe comes back in under itself, so the opening is wider above
the springing than the straight sides are, and the polygon touched its own edge at the bulge -- a pinch point,
where ear clipping has nothing to bite. The jambs stay put, the opening's SPAN grows to whatever the curve
reaches (plus a millimetre, so the shoulder beside it is a sliver and not a pinch), and the shoulder below the
springing is filled solid: which is what a horseshoe arch is built as.

Checked with the lab's own probe (`arch_lab.html?probe=1`) on the arena, the basilica and Florence: 0 open
edges, 0 T-junctions, 0 edges shared by three triangles -- the engine's three promises, unchanged.


## Triangles that were never needed (2026-09-25)

Two of them, both the same mistake: spending detail where there is no shape.

**A cut belongs to its opening, not to the wall.** A vertical is broken at a height for ONE reason: the edge
it stands against is broken there, and if it is not the two meet as one long edge against several short ones
-- a T-junction. That was implemented as a grid over the whole face: every solid strip cut at every opening's
sill, springing and crown, wherever they were. A pier between two openings carries their cuts on the sides
that touch them and nothing in between now, and a stretch of wall with no opening in it is ONE polygon
whatever its height. (Ear-clipped, so the sides keep the vertices they must have and the inside is the fewest
triangles that polygon can be.)

**A groin's grid follows its curves.** The soffit was sampled on a square grid, so a bay that is round across
and nearly flat along spent as many rows on the flat direction as on the round one. Each direction takes the
stations its own profile has -- which the profile library already gives by ARC, so a shallow segmental head
gets fewer points than a semicircle.

Measured, with the lab's probe still reporting 0 open edges, 0 T-junctions and 0 edges shared by three
triangles: the arena 56,580 -> 52,740 triangles, Florence 18,252 -> 16,844, and the cathedral interiors (whose
vaults are groins) Cologne 11,748 -> 8,364, Notre-Dame 10,918 -> 5,326, Milan 15,068 -> 10,812.

**...and a groin springs from the same arch both ways.** One `head` serves both directions unless they are
given separately: two different profiles no longer meet at one crown, and the vault reads as two mismatched
halves. Over an OBLONG bay the flatter span keeps the crown by taking a segmental head with its rise written
out, which is what the cathedrals' definitions do.


## Webs, profiles, domes of every kind, roofs, stairs that fly, coffers and the orders (2026-09-26)

**The groin vault is four webs.** Split the bay by its diagonals and each triangle is ONE web: the barrel that
springs from that wall, its edge on the wall being that wall's arch point for point, running in straight lines
to the groins. Where the two arches rise alike the webs are level; where one crown is lower its web ramps up
to the groin, which is set by the HIGHER of the two (a builder stilts the lower arch). The groins are where two
webs meet, so their points are made once -- from both arches' stations together, snapped to one list (two
stations a tenth of a millimetre apart are one point), always including the middle of the bay -- and both webs
use them. The crease is an edge of the mesh now, not something a grid cell folds across. Checked closed, no
T-junction, at detail 2 to 16, on Florence, the basilica and an oblong bay with unequal crowns.

**Arch profiles with more than one centre turned against each other:** `ogee` (an S of two radii: convex, then
concave to a point), `onion` (the same S swelling out past its springing first -- `bulge` is the first radius,
`neck` the second, in half-widths, and those two numbers fix the height), `trefoil` (three `lobe`s meeting in
cusps) and `inflexed` (two arcs bowing inward to a point, `rise` and `bow`).

**A dome is an arch turned about its axis**, so every profile is a dome: hemisphere, lowered (`segmental`),
pointed, horseshoe, onion, bell (`ogee`), cone (`trigonal`), flared spire (`inflexed`). `sides` a number is a
cloister vault of that many webs (Florence's 8); left out, the dome is ROUND and its facets follow the detail
level. `thickness` 0 is a SKIN -- the way a roof is built, closed by a disc underneath. `sweep` .5 is a
SEMIDOME, the conch over an apse, closed along its cut (a skin by the flat of its profile: a half-cone roof
against a wall). Two faults fixed on the way: the meridian used to stop at the last sample outside the oculus
and run in FLAT, laying the inner and outer shells over each other at the crown; and a dome closed at its
crown had an inner shell 2cm wide at the tip's own height, poking through it (it is now the outer one scaled
in by the thickness both ways).

**Ribs are laid ON a dome, not built into it:** a `ribs` part names the dome it stands `on` and takes that
dome's meridian, sides and placement, so the two cannot disagree. A plain dome has none; Florence adds its
eight (`florence.json` "dome ribs"), standing on the GROINS now -- they used to stand on the middle of each web.

**Roofs are stacks of rectangles** (`roof`, `form`): eave, any break line, ridge, joined side to side; a side
that comes in between two levels is a slope and one that does not is a gable. flat, shed, gable, hip,
pyramid, mansard, gambrel, jerkinhead, gablet, saltbox -- one function, and each form is only its levels.
`overhang` carries the eave out and down its own slope (every sloped side as far as makes one level eave) and
the verge out over a gable. Tower roofs are dome skins: `assets/architecture/elements/roofs.json` has both.
`compluvium` (2026-11-25) is the one that falls INWARD: from the walls' ring at the wall top down to an open
rectangle, `top` [w, l] at `opening` [x, z] off the middle, every side down to one level (the nearest side at
`pitch`); build.js `compluviumMesh` makes it a slab `thickness` deep -- slopes, underside, outer band, the rim round
the opening -- with no soffit or lid, so the opening stays open. The domus has two: the atrium's over the impluvium,
the peristyle's portico on the columns round its garden (its columns' height: the wall top less that drop and the
thickness).

**Stairs that fly.** `flightFace` is a flight's side profile with a sloped SOFFIT parallel to its pitch, cut
into one pentagon per step so a helical map can bend it. `spiral-stair` winds it round a newel (tread measured
on the walking line, `hand` left or right -- the mirror is undone by swapping the two sides -- headroom
checked, `post` optional). `staircase` is a WALK: a flight, the landing it arrives on, and the flights leaving
that landing `ahead`, `left`, `right` or `back` beside the one that came, each with its own landing and flights;
`times` repeats a flight-and-landing, which is how a square tower's stair goes round its well storey after
storey. Where a flight meets a landing the two are one piece of stone: the landing's outline is broken at the
flight's corners and neither draws the face between them.

**Coffers are cut into a surface** (build.js `cofferedSurface`): over any S(u, v), a frame left at the surface
and a pocket sunk behind it in `steps` (one by default). The cell edges carry every station on them, so the
plain surface round the field meets it exactly. A dome takes `coffers` on its soffit (`count`, `rows`, `from`,
`to` along the inner meridian); `coffered-ceiling` is the flat case. `toward` sinks the pockets along the line
of sight from a point on the axis -- the Pantheon's are aimed at a standing eye in the middle of its floor, so
from there no coffer shows its sides.

**The orders:** `colonnade` is columns (base, tapered shaft, capital and abacus) and their entablature, STRAIGHT
at a spacing or ROUND on a radius (a whole ring, or an `arc` with a column at each end); `box` is the block
podiums, courses and entablatures are made of; `column` takes a `taper`, and one `drum` builds every round shaft.

**New assets:** elements `dome` (a gallery of every profile), `dome-ribbed`, `semidome`, `roofs`, `staircases`,
`towers` (a square tower with its stair round the well, a round one with a spiral), `colonnades`, `stoa`,
`rotunda` (a tempietto), `coffers`; and `pantheon.json`, the whole building at its real size -- a 43.3m rotunda
with eight niches, the drum and its step rings, the coffered hemisphere with its 9m oculus, the intermediate
block and the portico of sixteen columns under its pediment.

**Two old faults found by the new checks.** `extrude` turned every opening's REVEAL to face into the stone (a
face's border edges run with the masonry on the same side whether they bound the outside or a hole, and holes
were flipped a second time); and `column` was wound inside out. Neither showed, because the materials are
double-sided; both are right now. The floor field reads `|ny|`, so neither change moved a floor.

The headless check used for all this builds each definition and counts open edges, edges shared by three
triangles, T-junctions and the signed volume (positive = wound outward); every part of every new asset reads
closed, 0, 0, positive -- except the spiral stair with a post, whose inner ends are left open inside the newel
by design.

**The towers are fitted to their stairs** (`elements/towers.json`, generated arithmetic written out as data).
A stair ends ON something: the square tower's last landing is flush with a top floor that is cut away only
where the last flight and a half need headroom (2m under the slab), and the round tower's floor is a ring of
one bay per step of the spiral with the thirteen over its last steps left out -- the hatch it comes up
through. And a window belongs where the stair STOPS: the square tower's walls are built in pieces that begin
at the landings, so each landing has a slit window beside it and none falls halfway up a flight; the round
tower's windows are staggered up the helix, each in the bay the stair is passing, a metre over the tread.


## Temples, the orders, pendentives, rib vaults and the pieces before 1800 (2026-09-26, later)

**The orders are data** (`assemble.js ORDERS`): each is proportions of the shaft's radius -- base, capital,
abacus, the flare of the echinus or the bell, the taper -- and `volutes` for the Ionic. `colonnade` takes
`order`, and anything given outright wins over it; `shaft: "square"` makes pilasters and piers. A colonnade can
now be a PERISTYLE (`front` by `side` columns round a rectangle, the corners counted in both, the side columns
turned to face out), and its entablature is architrave and frieze (`h`), a CORNICE standing `out` proud of
them, and Doric TRIGLYPHS over every column and every gap -- one box drawn as many times as there are (the
Parthenon's ninety-six). Round a peristyle the entablature is a FRAME (build.js `frame`), a ring beam.
**`crepidoma`** is the stepped platform, one solid (the roof's stack of rectangles, `roofMesh`).

**The temples are assets now**, built from those components at their real sizes: `hephaestus.json` and
`parthenon.json` -- crepidoma, Doric peristyle with its triglyph frieze and cornice, the cella with its door,
porches of columns before and behind it, a coffered ceiling inside the entablature, one gable whose ends are
the pediments, acroteria. (The village still draws its temples with `architecture.js greekTemple`; they can be
moved onto these definitions the way the arena and Florence were.)

**The Pantheon got what it was missing**: the interior order (six exedrae each screened by two Corinthian
columns, the entablature they carry round the room, broken over the entrance and the apse), eight aediculae
between them (podium, two columns, a pediment -- placed by `spiral`), the attic zone with a blind window in
every bay (an inner ring cut through, a solid one behind it), the podium steps and the raised floor, Corinthian
columns and a cornice on the portico, and the cornices banding the drum. A wall STANDS ON a floor rather than
beside it: a floor's edge against a wall's face is two faces in one place, and they fight.

**Pendentives** (build.js `pendentives`): four arches over a square, and between them the spherical triangles of
the ONE sphere through the square's corners, cut level at the circle inscribed in the square -- the dome's
springing. Their stations are a dome's with its corners on the axes, so a dome `turn`ed by -0.5 (new: `turn`
on a dome) and a ring of windows turned by half a bay meet them point for point. Left whole, the same sphere is
the **sail vault** (`sail: true`). **Rib vaults**: `ribs` laid `on` a groin vault follow its groins (and with
`wall` its arches), set out from `groinGeometry` -- the numbers the vault itself is built from. Every rib in
the engine is now one function, `ribAlong` (a box section along a path of framed points).

**`elements/byzantine.json`** is what Hagia Sophia is made of, at a third of its size: piers, great arches,
pendentives, a ring of forty windows, a shallow dome of forty ribs, a semidome on its half ring of windows, an
exedra; and the vaults of a square bay side by side -- sail, cloister, rib. **`elements/details.json`**:
battlements on a wall and round a tower, a balustrade, an obelisk with its pyramidion, stepped buttresses with
weatherings, an Ottoman minaret, a window aedicula, a Romanesque portal in recessed orders.
**`elements/towers.json`** has a third tower: the viewing tower, whose stair arrives in a top room with a door
onto a GALLERY round the outside, on corbels, behind a parapet. **`elements/orders.json`**: the four orders side
by side, and pilasters.

Checked: all twenty-six architecture assets, 415 parts, closed or declared shells, no T-junction, no edge
shared by three triangles, none wound inward, at detail 4 and 8.


## Components, walls round plans, and five famous buildings (2026-09-26, evening)

**A building may use another building.** A `component` part names a definition (`use`, a path under
`assets/architecture`), gives it params as expressions over the caller's own, may pick some of its parts
(`build`), and places everything it makes at each of its own placements (`at`, `repeat`, `spiral`). The
definitions live in a library: `registerSource` stands it on the game's catalogue, each read when first built from (creatures.js `Bank`) (the JSON -- Florence's `iwan`), and
`loadUses` fetches what a definition asks for, all the way down (assets.html, arch_lab.html). Components nest: a
minaret carries a chhatri. `assets/architecture/components/` holds them, each written once:

    chhatri          the domed kiosk: platform, columns, eave, drum, onion, finial
    minaret          plinth, shaft, `balconies` balconies spaced up it, and a chhatri (or a pencil cap) on top
    iwan             the back of a deep arched recess: half cylinder, pointed semidome whose section is the arch's
    domed-tower      polygon tower, kokoshniki, drum and a cap of ANY profile (`cap`: onion / bell / trigonal),
                     optional ribs on the cap -- St Basil's chapels and tent, the Frauenkirche's towers, a flèche
    gallery          a one-storey wing of arched windows with a terrace roof and balustrades
    curved-gallery   the same round an arc (`range` of a ring's bays)
    pavilion         two storeys -- an arcade below, tall windows above -- under a mansard
    pinnacle         shaft, four-sided spire, finial
    flying-buttress  pier, pinnacle, and the flyer to the clerestory

**Walls round any plan** (`enclosure`): a rectangle, a chamfered rectangle or a regular polygon (build.js
`planPoints`), each edge a wall face with its own openings, the faces meeting on their mitres. Every edge has a
LABEL ("main", "chamfer", "side") and a plan may SPLIT the edges of a label into segments ("main:0", "main:1"...),
so a facade is flank, centre bay and flank; `faces` addresses faces by number, label or family. The inner face
of a thick wall runs PARALLEL through the middle of each face and takes up the mitre only at its ends, so a
reveal goes straight through: the Taj Mahal's iwans are the reveals of a 5m wall. `prism` is the solid on the
same plans.

**A face in tiers.** `wallFace` cuts a face into vertical strips, so it cannot stand a window over a door. A
face may now be `tiers` -- bands stacked from the ground, each with its own openings -- and where two bands meet
the joint is not drawn and is ONE edge on both sides: `wallFace` takes `topCuts`/`bottomCuts` (points its top and
bottom edges must carry) and `endCuts` (heights its end verticals must carry, so a tiered face meets an untiered
neighbour round a corner). Both `wall` and `enclosure` take tiers.

**An opening may have a FOOT**: a second profile below its sill, drawn downward -- a round window is a
semicircular head over a semicircular foot (Florence's drum oculi, Notre-Dame's roses); a trefoil foot cusps a
window's bottom. Every part that makes openings goes through one `openingOf`, so every one takes a foot.

**The `bell` profile**: concave below its WAIST, convex above it, vertical where it turns -- `waist` (how far out)
and `lift` (how high) say the whole shape. The Frauenkirche's stone bell. **`flyer`**: a strut on a rampant
quarter-arch from a pier to a wall.

**The buildings**, all at their real sizes, and each made mostly of components:

- `st-basil.json` -- nine `domed-tower`s at five sizes (the central tent with a small tower on its tip, four
  great ribbed onions on the axes, four smaller on the diagonals) and the belfry, on a platform with a gallery
  whose main faces are SPLIT for a door in each.
- `taj-mahal.json` -- the tomb's 5m walls round a chamfered, split plan, every iwan an opening closed by the
  `iwan` component, two tiers of them on the flanks and chamfers; parapet, pishtaq crowns, drum, onion, finial;
  four `chhatri`s on the roof, four `minaret`s on the plinth.
- `frauenkirche.json` -- a chamfered square in two tiers of arched windows with a portal in each side, the choir
  apse, a mansard, the windowed drum, the stone bell, its lantern and four corner towers (`domed-tower`s with bells).
- `zwinger.json` -- `gallery` wings, two `curved-gallery` ends, six `pavilion`s, and the Kronentor under an onion
  on a SQUARE plan (a dome of four sides) with its lantern.
- `notre-dame.json` -- its nave IS `basilica.json` used as a component (pointed arcades, clerestory, aisle walls,
  rib vaults -- the arch along a bay a lancet that meets the crown of the wide one); `flying-buttress`es down both
  flanks and radiating round the chevet; the west front in three tiers under two towers; the transept's roses;
  the apse, its half vault and roofs; the flèche.

**Florence is whole in its definition now.** The roofs the game used to draw as prisms (nave, aisles, the half
cones over the tribunes, the lantern's cone and ball) are `roof` and `dome` parts in florence.json, and the game
no longer draws them; the drum has its eight round oculi; the four tribune morte stand against the octagon's
diagonal faces (the `iwan` component with a round hood); the lantern has its eight radiating buttresses
(`flyer`s); the campanile its cornice. The game still draws the pavement, the marble courses and the colliders.
**The Gothic interiors** (`basilica.json`, used by the game for Cologne, Notre-Dame and Milan) have RIB VAULTS:
ribs along the groins and on the arches of every bay, nave and aisles.

Checked: forty-one architecture assets and components, 661 parts, closed or declared shells, no T-junction, no
edge shared by three triangles, none wound inward, at detail 4 and 8; the game's catalogue builds (Florence
17,714 triangles). The generators are `tools/archgen/*.py`.


## Walkable, and in the game (2026-09-26, night)

**The game builds from the definitions.** `architecture.js archBuilding(doc)` turns any definition into a site: its
mesh (coloured by part name, a component's part by its own name, or by KIND -- `kind:dome`, `kind:roof`,
`kind:ribs`...), its FLOORS read from its own geometry (`archFloorField`: every up-facing triangle -- the base,
stairs, landings, terraces, roofs), and its WALLS read the same way (`archWallField`): every near-vertical triangle
is sampled onto a 0.4m grid and each cell keeps the heights its stone spans, so a walker is blocked where there is
stone between knee and head, and a doorway, an arch or a window leaves its own gap with nothing written by hand
(index.html `collides` samples the walker's circle against it). It is centred on its site by the rectangle round
what it built. The Pantheon, the Taj Mahal, St Basil's, the Frauenkirche, the Zwinger, Notre-Dame, Cologne and Milan
are such sites, and the temples of Hephaestus and the Parthenon are their definitions now rather than code.

**Three buildings a world.** The catalogue is FACTORIES (`BUILDINGS` builds an entry the first time it is read), and
index.html picks three of `LANDMARKS` at random -- `?seed=` (written into the address if absent, so a shared link
opens the same world), or `?building=a,b` outright -- and lays them out in a row, facades on one line, each on its
own flattened rectangle with 40m of open ground to the next.

**A base under every building.** A definition's `base: { height, steps, stepOut, margin, plan }` is a platform built
first and everything lifted onto it; without a `plan` it is the rectangle round what the building built, `margin`
out, stepped (one solid, `stackMesh`). The Zwinger, the Frauenkirche, Notre-Dame, Cologne, Milan and Florence have
one (the game asks Florence without it -- `base: false` -- since it lays its own pavement).

**`atop`**: a part stands on another part's top -- a dome's crown (its placement plus its meridian's rise) or
anything with a height. The finials of `domed-tower` and `chhatri` are set this way; St Basil's lanterns on the
tents' tips are set where the tent has narrowed to their width (code/tools/archgen/shapes.py: the profiles' arithmetic).

**What is walked, building by building:**
- Zwinger: each `pavilion` has a dog-leg stair to its upper floor, level with the gallery terraces, and doors
  onto them; the terraces are floors behind their balustrades.
- Taj Mahal: a flight up the plinth; the great iwans' backs have doors into the tomb (the `iwan` back is cut so a
  bay is centred on its axis: `back door`).
- St Basil's: the platform's flight and gallery doors; every `domed-tower` has a door at its foot (a lower tier).
- Frauenkirche: the galleries (Emporen) round the inside -- the `enclosure` again, deep and thin -- and a flight
  up to them.
- Notre-Dame and Cologne (one generator, `code/tools/archgen/notre_dame.py gothic`): a spiral turret in each tower from
  the aisle to the tower's terrace, which is a floor round the turret's hatch; Cologne's spires stand on it.
- Milan: spiral turrets inside the facade to the outer aisles' flat terraces, a flight on up to the inner ones -- its aisle roofs are walked, under the flyers.
- Karlskirche: a flight up the back wall of each side hall to its gate pavilion's belfry floor, a door through both
  walls at its head.
- The temples: a flight up the east front (the Parthenon's steps are half a metre, the climb limit).

**Fixes on the way.** Florence's tribunes stood 1.85m short of the octagon and the sky showed past their ends: a
tribune now stands on the octagon's face (`tribD`, one param the game reads too) and a spandrel fills the wedge
beside each end. The clerestory now rises to the vault's top, closing the lunettes (the Gothic interiors had sky
behind every wall arch). A wall rib hangs on its own bay's side of the arch -- it poked out through the vault's side
wall, and two bays' transverse ribs lay on top of each other. An ambulatory's lean-to is a half cone cut off at
the apse's wall (`oculus`, `cap: false`), not one reaching across the apse. A masonry part-dome is a VAULT (stone),
not a dome (a roof's colour). Ribs stop short of a dome's tip, where they all met.

Checked: forty-three architecture assets and components, 804 parts, clean at detail 4 and 8; the game with seeds
1-4 and with named buildings (floors, wall-field probes: doorways open, walls blocking, terraces walkable).

## Stairs checked, glass, and five more buildings (2026-09-26, late)

**Every stair is checked** (`code/js/arch/check.js stairClearance`): each stair part carries its walking PATH (every tread's
middle and every landing's, with its width) and its FOOT; against every other part -- and every other COPY of
itself, so a stair repeated storey over storey stands on the one below -- it must have 2m clear over every tread,
no tread inside another part's solid (an odd count of crossings up from it), and a floor under its foot. A flight
arrives on a landing unless it says `landing: 0` (it arrives on a floor of its own); `walk: false` is stepped stone
that is not a way up (a balustrade). All fifty definitions pass.
A straight flight with a `soffit` has ONE underside quad (build.js flightFace `whole`: its section fanned from the
soffit's high corner), not one a step; a spiral keeps a station a step (its soffit bends). The headroom is asked at
the tread's very edges too (a walker's shoulder reaches them), there only of what hangs over (undersides).
A straight flight also has its APPROACH (2026-10-03): before its first riser, a strip as deep as the flight is wide
(2m at most for a broad one) must be floor and as clear -- room to stand and begin the climb, not a wall, a barrel, a
bin (item parts count as solids in the check). A copy that begins on another copy's top (a tread of a stair wound
round a wall) is mid-climb: neither its foot nor its approach is asked. Accepted findings: Chichen Itza's stairs (the
approach steps 30cm off its base platform), the landing's stair down into the water, and the older pit-house,
pueblo and Florence findings.

**A stair is walked as a slope** (`architecture.js stairRamps`): in the floor field its treads are replaced by a ramp
through their middles, half a tread past each end, so running and landing from a jump find one surface. And a jump
lands on a floor up to a step above where the fall started (index.html), so a stair rising under the feet catches
them.

**Glass is declared, not guessed.** An opening's `glass: true|false` is said once for a kind of opening: on an
openings spec (a pattern or a list entry), on a TIER, or on the PART -- the most particular wins; said nowhere, an
opening with a sill over 30cm is a window. The flag may be an expression (`domed-tower`'s `glazed` param: 0 for an
open belfry). Open belfries, galleries, loggias, iwans, the Pantheon's niches say `glass: false`.

**The engine, a little more general:**
- expressions know `min`, `max`, `floor`, `ceil`, `round` (expr.js) -- a count that follows the detail level but
  stays within what the shape allows (the iwan's back and hood are ONE polygon of `sides`, at most as many bays as
  leave the door room);
- a `repeat` count may be 0 (a one-storey wing has no storeys above); a `spiral` placement may go round `turns`
  times (a band wound up a column);
- a `crepidoma` may lean its steps in (`batter`: a Maya pyramid's talud); a flight may be `steep` (30cm on 22cm);
- a roof's `form`, like a profile, may name a param (`"form": "roofForm"`);
- a prism's caps are ear-clipped, so its plan may be concave (a floor round a half ring);
- a door in an upper tier stands on the tier below, whose top is drawn there as its threshold;
- colours: a part's own name, its name less a trailing number ("aisle roof 3"), its name inside a component, the
  component's name, its kind.

**`palace-wing`** (components/): the block every palace, abbey and castle is made of -- `n` storeys of `H` on
`L` x `D`, a window every `axis` metres, the ground storey's +z face doors or windows, floors, a dog-leg stair to
every storey (`stairAt` sets it in from the end, clear of a neighbouring wing), a roof of any form. Walked through.
`doorPlusX` / `doorMinusX` (2026-10-30): the top storey's middle window on that end a door, where a terrace comes up
to it -- Melk's Altane, its roof a walked terrace level with the wings' top floor (H 9.3 + slab .7 = 2 x 5 m; at 7.7 m
it met the wing ends halfway up a window, no way between them).

**New buildings:** Hagia Sophia (the Byzantine kit at full size: dome on pendentives and forty windows, semidomes
over two-storey half-ring arcades, tympana, galleries over the aisles reached by stairs along the outer walls,
narthex, apse, buttresses, minarets); Stift Melk (four wings round the Prälatenhof, the church with its twin towers
and the dome on pendentives over the crossing, the terrace between two wings closed by the curved Altane); Schloss
Schwerin (wings round a pentagonal court, a tower over every corner, the gate tower with its gilded dome, the lake
as a moat and the bridge); the Karlskirche (round church, drum and tall dome, the portico, two giant columns with
their wound bands, gate pavilions); Chichen Itza (nine battered terraces, four steep stairs of 91 steps, the
temple). Generators in tools/archgen (hagia_sophia, melk, schwerin, karlskirche, chichen_itza).

**Fixes:** Cologne's octagon stages and spires are nearly the towers' width (the stair turrets moved to the towers'
outer flanks, out of the octagon's way) with a pinnacle on every corner; Milan's front is one gable (its buttresses
and pinnacles climb with the slope) and the flank rows stop a bay short of it (they doubled its pinnacles).

## Nothing on air, courts, and three more buildings (2026-09-26, later still)

**Everything is carried to the ground** (`code/js/arch/check.js floating`). Every copy of every part must stand on the
ground or be held -- resting on another part (a point of its underside, sampled every 40cm, lies on that part's
surface or inside its solid), hanging from one (the same for its top), or fixed to one at the side (a corner of it
touches its surface: a flyer against its pier) -- by something that is itself carried, all the way down. Two parts
holding each other up in the air (a drum and the cap on it, the neck they should stand on left out) are found. A
shell (a dome's skin) holds what passes through it; "inside" is counted over all copies of a part (a ring's bays
are open slices). The check page prints it beside the stairs: `SUPPORT <def>: n floating`.

**A part says what it stands on**: `standsOn: ["neck"]` -- asking for it builds that too. The `domed-tower`'s parts
are chained so (tower <- head <- neck <- drum <- cornice <- cap <- finial): a caller that picks the cap cannot leave
its supports out. The tower's head is now a floor closing the hollow tower (the neck used to hang over the hollow),
and a cornice round the drum's top carries a cap wider than its drum.

**`atopR`**: a part set `atop` a dome stands where the dome has narrowed to that radius -- a lantern on a pointed or
onion dome sits on its surface, not on its tip (the Python generators no longer work this out themselves).

**Statues** (2026-10-04, `statues.js`, `code/tools/archgen/statuary.py`): a `statue` marker -- { kind, pose, style (greek |
roman | gothic | chinese) or outfit, hold { R, L } (items, carved too), grip { R, L } (a grip for that hand over its pose's), wings, stone (marble | bronze | gold | limestone), scale
(x a person), seed, face, head (a lying one's) } -- is a carved FIGURE. Its POSE (2026-10-29, `assets/people/statuary.json`) is a body position
of `assets/people/positions.json` held by the figure's joints (joints.js: a rig attached once, the angles set, the body
set on its feet; reach.js where a position says where a hand goes -- the pensive chin on its hand, hands joined at the
breast): contrapposto, the orator, the spear bearer, hand on hip, offering, aloft, blessing, prayer, mourning, victor,
striding, seated -- seated, enthroned, reading, pensive -- and RECLINING (2026-10-30: on its side, propped on the
elbow, the roll found that rests the forearm and the hip on the floor together -- joints.js `support` with `tilt:
"roll"`; built by people.js `recline`, its long cloth falling in round the legs) and KNEELING (2026-10-30: a warrior
down on one knee, the other foot planted, spear up and shield before it -- positions.json `kneeling`, anchored on the
knees; its pose's `dress: "active"` girds it short, statuary.json `dress.active`: in a himation it was a stone tube to
the floor) and SEATED CROSS-LEGGED (2026-10-30: a Buddha -- positions.json `lotus`, limber: the shins flat on the floor,
crossed, the hands in the `lap`; its mudras `lotus earth` (calling the earth to witness), `lotus boon`, `lotus fearless`,
`lotus teaching`; statuary.json poses of the family `lotus`, `floor`: built by people.js pose "floor", every hanging
piece cut at the seat along the thighs' tops and draping the arms and chest only, the legs out from under it in their
own cloth, set down by its joints with its lowest point on the pedestal; dress `monastic`, the wardrobe's statue outfit
`buddha` -- the robe over the left shoulder, an under-robe on the legs, the outfit's own hair a topknot -- and anatomy
`soft`: Borobudur's niches seat one in each, its side's gesture -- a style a pose's table does not name dressed from
the general one: a Greek Buddha drew from all the Greek outfits, a traveller's petasos over the lotus), each with its mirror image (`orator
left`). The marker names one, or a FAMILY (`stand`, `guard`, `sit`, `lie`, `kneel`, `lotus`) and its seed draws one of it whose hands are
not `free` where it puts an item -- and, lying, whose `head` lies the way the marker's `head` (left | right, from the
figure's front) says. Each hand says how it holds (a GRIP: upright, hanging, held forward, a shield at the
side...: tools.js holders' `follow` and `turn`). `statuary.html` is the bench: rows of every pose, stone, item and style
on pedestals (`?specs=[marker data...]` those alone, `?row=`, `?cam=`). The figure is the people engine's own, every part, its cloth, its
mesh head and what it holds marked stone (skeleton.js `stone`, composite flags 2048 x the material; shell.js `stoneAt`
paints it in a world-space grain under the world's Lambert, the metals with the sun's highlight; `stoneMaterial` for
the head and the items, tools.js `@stone<m>`, held items scaled with the figure). The stone's own LIGHT (shell.js `STONE`,
2026-10-29): a lower ambient than the world's so the folds and the face model, a darker rim where the surface turns
away, marble's soft drifting veins (integer-hashed value noise: a sin hash tears far from the origin) and its warm
translucence in shade; the cloth's pattern CUT IN -- its lines, where its colour changes, incised (a meander at the hem,
the clavi), the weave's faint grain not; a carved head (heads.js `stoneFaceGeometry`, `stoneMaterial(m, { head })`) its
hair in wavy locks in relief, lit across them (docs/items.md: carved), and its hollows (eyes, nostrils, lips) darkened by the mesh's cavity,
its EARS thick and laid closer (face.js `CARVED_EAR`, 2026-10-30: a painted ear's thin plate, seen from the front, was a
rod beside each cheek), its eyes BLANK and its brows the edge of their ridge (face.js `CARVED_OMIT`, 2026-10-30: the
iris, pupil, catchlight, lash line and brow strip a living face is painted with are not carved -- discs standing off the
eye stared, a strip over the ridge arched it in alarm), its face the IDEAL of its own (face.js `CARVED_IDEAL`,
2026-10-30: each attribute in `to` taken `k` .7 of the way toward it, `times` scaled -- the nose straight on from its
root, no hump, a small mouth with no shelf of upper lip over a deep fold and a full chin, the eyes less sunk, the
flesh fuller: its own was a portrait, hollow-cheeked under hard light; nothing of the forehead, which the hair's scalp
follows), its normals SMOOTHED (heads.js `smoothNormals`, `CARVED_SMOOTH`, 2026-10-30: each the mean of those within 2 cm facing
its way, not across a lip or a lid -- the face's field is creased along its guide lines, unseen under paint, in
hard-lit stone a low-poly mask of planes over the cheeks and the jaw; `DETAIL.stone` its own subdivision, 1.5 (twice:
some twenty thousand triangles a head where the game's are five; at once, with the smoothing, the mouth was a smudge
and a ledge from cheek to cheek, twice its lips have their shape -- statues are few, and a face family shares one shape;
a recorded world's pregen holds them at the old detail until it is recorded again, code/build/pregen.py);
a beard carved in CURLS, and a Buddha's hair (`ushnisha`) in snail curls, each with its spiral (docs/items.md: carved); its strands
grown as solid LOCKS, shorter and tighter, the face kept clear of them (hair.js `CARVE`, docs/items.md: a curly fringe
had hung over the eyes in shards). Carved cloth is FULL: every
garment cut closed (its clip `solid`: the hem, a sleeve's mouth) -- real cloth is a shell open at its edges; but a
standing piece's OPENING stays open, as painted (2026-10-30: it was filled, a smooth slab of stone over the side a
mantle's wrap leaves bare, where the chiton and its belt now show). The pattern's lines are cut only as far as the eye
can make them out (`STONE.inciseLine`: a meander seen from across a square was a scatter of broken dashes), while a
layer's own edge -- a band's border, a mantle's, a neckline -- is a GROOVE a pixel or more wide at any distance. Its
FOLDS are CUT IN (2026-10-30): near (the finest LOD grid), a carved cut shell of cloth gets `STONE.divs` (4) times the
grid's points round it, and each point is pushed in by the valley of the fold the shading draws there (shell.js
dressFold: the same phase and depth, a fold's width x its depth), so the silhouette waves with the folds -- painted,
they are shading alone. A
sleeve that SLIDES down a raised arm (skeleton.js SLIDE, `fall`) stays open too: closed, its gathered mouth was a flat
disc of stone round the arm like a shield; open, its INSIDE -- any standing piece's lining: a mantle's inner side, a
hem seen from below -- is a hollow in shade (`STONE.hollow`), deepening from its lip over `hollowIn` (shell.js dressEdge:
how far round the wrap from its edge, or up from an open end): one flat shade all over made a mantle's turned edge a
dark wedge cut through the cloth (2026-10-30). On a bone the POSE holds out of the plumb by more than statuary.json
`sleeves.raised` (35 degrees: the orator's raised arm, a forearm held out, an arm along a reclining body -- measured
on the figure posed once off the herd, statues.js fitToPose) a hanging sleeve is carved CLOSE round it instead: not
`fall`, no `sag`, no flare -- a bell tips toward the plumb by no more than its half-angle, and held out it stood off
the arm like a mace or a trumpet -- and no wider than the bone's own girth and `sleeves.ease` (3.5 cm): a great sleeve
closed at the width it had reached at the elbow was a cannon's barrel off a forearm held forward, its mouth a ring. (The def's parts as compiled are kept by the def, skeleton.js compileDef: the herd
adds those same ones, so they are changed too.) A MANTLE over an upper arm held out past `drape.raised` (50 degrees:
a Victory's arms up, a kneeling figure's held forward) is WRAPPED UNDER it, as a sculptor frees a raised arm: that arm
taken out of what the piece is draped over, the cloth drawn close (its cling at least `drape.cling`, 1) -- cut for the
arms hanging, its cone stood a wall of stone off the shoulder, the arm up out of it, or a curtain off the forward hand. What
holds it out is drawn as close and laid on its host, and the cloth lies on the trunk in the arms' freed slots (docs/clothes.md). A
mantle over the arms clings at least `drape.carved` (.9) in stone, and a sleeve on an arm it lies over is carved close.
A FOREARM held out past it over an arm left hanging in the mantle (an orator's, holding his staff) is not carried in
it (skeleton.js `fore` off): the cloth falls from the elbow, the forearm out of it -- carried, the mantle hung a
hollow box from the forearm to the knees, its lining showing down the open side.
HANDS (2026-10-30, people's too): a hand is a flat part
turned PALM IN (people.js `palm`: squashed across its own axis and the figure's forward, so a hanging hand lies flat
against the thigh -- it faced forward, a paddle), its fingers GROOVES cut along its far half (shell.js `FINGERS`: four
across, their walls catching the light, darker carved than painted, fading under a pixel). ITS ANATOMY (shell.js
`ANATOMY`, 2026-10-30): a bare torso -- a god's or hero's in his mantle alone, a nude (wardrobe outfits `hero`, `nude`,
marked `statue`: carved only; statuary.json `dress` greek, and `active` for the kneeling warriors, helmeted as
Aegina's) -- is a relief cut into the flattened cone, the sculptor's: the pectorals overhanging the ribs, the linea
alba, the rectus crossed by its intersections, the ribs' arch, the iliac furrow round the hips, the navel; the spine's
groove and the shoulder blades behind. Each torso piece carries where it is on the trunk (people.js `anat`: its ends'
heights from the crotch to the shoulders' rim, and the sex -- a woman's only the navel and a soft middle line), packed
in its third texel's z, a flat part's spare; the height field's slope tilts the normal, its grooves in shade, fading to
`far` under the pixel. Without it a nude was a mannequin. Over the top (2026-10-30): the COLLARBONES and the notch between them on the shoulders' cap -- the chest's top was a
bare dome the neck stood out of. ITS OUTLINE (shell.js `TRUNK`, 2026-10-30): the vertex swells a bare carved torso (not a dressed one) by masses over its cone -- the lats' flare under the arms, the flanks over the iliac line, the hips, a woman's fuller hip, the buttocks, the chest's arch, the lumbar hollow -- each a Gaussian in t up the trunk round its sides, front or back, plus `swell` of the anatomy's relief (the pectorals in profile): it had been a cone from armpit to hip and a slab from the side. A woman's BUST (`bust`; people.js anat's bit 32768, apart from the soft 16384 a Buddha shares) swells hers dressed too: the bodice is lifted off the swelled surface, a chiton clinging over it, and cloth clinging on the torso lies on it as well (shell.js trunkBust in drapeReach, carved only: a painted bodice is not lifted). ITS LIMBS (shell.js `LIMBS`, 2026-10-30): a bare arm or leg
was a tube; now each carries its kind and side (people.js `LIMB`, in its third texel's x, a round part's spare -- not
flagged as read by the vertex's cut code) and its MUSCLES are a height field round it, each an oval in (down the limb,
round it from its front toward its outer side) -- the thigh's rectus, the vastus medialis' teardrop over the knee, the
sartorius' diagonal groove, the kneecap; the calf's two heads, the tibialis; the deltoid's cap and the V of its edge,
biceps, triceps; the brachioradialis' swell -- a table of numbers, not code. The fragment tilts the light by its slope
and shades its grooves; the vertex raises `swell` of it as real geometry, so a calf or a shoulder shows against the sky
(eased off toward the joints, where the next part meets it). A woman's limbs, and a Buddha's (`soft`), only hint them.
Its front is the figure's forward (or up, where the limb points forward: a seated thigh's top); a carved ring hands the
fragment its own part (a bare limb's chain otherwise shades as its first part: the shin as the thigh), and a carved
chain is drawn a ring class finer than a person's (shell.js push: its swell and its joints want the rings). The FOOT
(kind 5) is the same: the toes parted by four grooves over its cap, the arch hollowed under it -- the foot itself (a
person's too, people.js, 2026-10-30) round at the heel and narrowing to the toes (body.json leg `toe`, .6 of the heel),
tipped toes down by the difference so its sole lies on the ground and its instep falls to them: a ball as tall as the
heel had stood at the toes under every hem. Its angle round the limb
is taken by how far to the side a point is of its round's radius (on a cap, the ball's), so a groove at an angle runs
along the limb to its end -- by the bare angle every one of them met at the cap's pole, a claw's fan. The figure's up
is the chest's A end less its B (the chest is laid DOWN from its top: its own axis points to the feet). AT A JOINT
the two parts' shades meet on one ring, each part's own: a feature there SITS ON the joint (the kneecap at the thigh's
t 1 and again at the shin's t 0 -- a peak has no slope, so neither side tilts the light) or keeps its tail off it (the
forearm's swells narrow enough to be gone at the elbow); a slope left at the ring is a seam drawn round the limb. Easing
the shade off toward the joint is no cure -- the fall-off is a slope too, a dark band above the knee -- so only the
OUTLINE is eased (shell.js limbEase, LIMBS.ease of the length; `loose` the ends no part follows in the chain: the
shin's ankle, the foot). And the elbow is one girth (people.js rElbowJ, between the joint's and the forearm's): a
physique's fuller forearm stood out of it a step. ITS IDEAL (2026-10-30, statuary.json `physique` by kind, a
pose's or the marker's over it; body.json `build.physiques`): a man carved `heroic` (the chest broad over a narrow
waist, lean hips, full thighs and arms), a woman `classical`, a Buddha `lion` -- at the survey's mean a nude's trunk was
a box as wide at the hips as at the shoulders. ITS OWN SHADE (shell.js
`SELF`, 2026-10-30): every pixel of a carving asks the figure's parts (composite flags from 16384 up: how many) what
they hide -- the sky a limb's ball hides near it (the armpit, between the legs) and the sun a limb stands in the way of
(an arm's soft shadow on the flank, its edge widening away from it); a standing piece casts from its HEM only (the
thighs under a tunic, the chiton under a himation's edge: as a whole cone it threw boxes over what its wrap leaves
bare), and never on a standing piece laid over it (a longer himation round a chiton's hem, a hard wedge of shade across
it). `?selfshade=0` leaves it out. A mantle's falling edge is closed carved, a lit top at the hip, where it stood off the
chiton as a dark slot (docs/clothes.md: a standing piece begins where its cloth does). A mantle's cape lies on the
shoulder it covers, laid on from its top over the chest it hangs from, where it was a flat plate round the neck
(docs/clothes.md: a mantle is laid on, from its top). WINGS (2026-10-30: a marker's `wings`, statuary.json `wings` -- `raised`,
`spread`, `folded`, or { of, ...numbers }): a bird's pair from the back of the chest (winged.js `wingsFor`, the angel's
own; mammals.js birdWing `lift`, `spread` and `bend` -- the hand folded back at the wrist, the primaries hanging: a wing
closed at rest), carved with the rest -- the Karlskirche's angels. ATTRIBUTES (2026-10-30, docs/items.md): the palm, the horn of plenty, the scroll, the victor's wreath, and the gods' patera, lyre, trident and caduceus -- an item `upright` in its hold takes the `upright` grip in any hand, held up to be seen. A marker's own GRIP for a hand (2026-10-30) overrides its pose's: `shield rest` stands the shield on its rim on the ground by the figure's side, face out, the hand on it (statuary.json `ground`; tools.js stands any held item on the feet's level for it, as an item that rests on the ground stands) -- the Athena Parthenos's, her right hand held out with a wreath; her shield had hung in front of her like a tray. WHAT A STATUE IS CARVED IN (2026-10-30, statuary.json `dress`): of its style's outfits only those a figure is set up in -- a citizen's, a matron's, a dignitary's, never a labourer's belted tunic -- and the whole of it (people.js outfit `dress`, `full`; clothes.js drawOutfit `only`, `full`): the orator had stood in a plain work tunic, his toga a 70% chance. A Gothic portal's are its kings and queens, crowned and in the mantle, its saints and the veiled Virgin (docs/clothes.md). A marker's `wear` (2026-10-30: garments put on over its dress, architecture.js lifeOf passes it) crowns both Athenas with a crested helmet pushed up off the face (docs/clothes.md). A gown falls onto the legs as a column, a bent knee
showing through it (shell.js `CLING`, docs/clothes.md); a mantle is draped over the upper arms it covers and the legs (2026-10-30: it was a lampshade's cone), falls in under the arms toward the hips (it hung a box's walls from the elbows) and its cape lies on the shoulders (it stood a millstone's brim); the palla is wrapped from the left, its edge across the body. A reclining figure's gown lies on its legs (the cling GIVES as its axis tips toward the floor): it was a closed tube round both. A mantle's falling edge
gathers SWAGS under it (docs/clothes.md: the himation's roll, the toga's sinus, now closed round the body). A pediment's figures FIT ITS TRIANGLE AT ONE SCALE (temples.py pediment_figures,
2026-10-30: each sized to its own room, a row of standing figures shrank toward the corners like a scale drawing): the
size the middle figure stands at under the ridge (`PEDIMENT_GOD` larger than the rest), and each place the tallest pose
whose PROFILE (`PEDIMENT_POSES`; a reclining figure: its head and shoulders over its place, its legs low out to the
corner) stands under the raking cornice there, a little smaller if it must (`PEDIMENT_GIVE`) -- the poses follow the
slope down: standing in the middle facing out, seated further out on a seat of its own (a box as high as its knees:
it used to sit on the ledge's edge, its legs and its skirt hanging over) turned toward the middle and the front,
then a warrior kneeling with spear and shield (2026-10-30, Aegina's) turned further in, mirrored so the shield is on
the side toward the tympanum (toward the front it hid the body) -- an aspis with its flat offset rim (`rimFlat`), the spear's butt on the floor he kneels on --, reclining in the corners facing out, its head toward the middle. Pedestals are the definition's own
boxes (`statuary.pedestal`); at most 50 a building (`statuary.capped`: the first listed are the most prominent). The
game stands them in one herd (index.html statueHerd, `?statues=0` none); the asset viewer shows them with the building
(lifeOf, as the game reads them). Placed: the Parthenon (Athena Parthenos in gold, 23 with the two pediments, the
gables set back 1 m for the ledge), the Hephaestus temple (its bronze pair), Didyma (Apollo), the Pantheon (the gods in
the exedrae, the apse and the aediculae), Notre-Dame (the Gallery of Kings, 28), Karlskirche (pediment and the two
angels before the steps), St Paul's (the apostles on the pediment, the Evangelists at the towers), Versailles (the
roofline's balustrade), the Zwinger (Hercules on the Wallpavillon, the Langgalerie's terrace).

**Below the ground** (2026-10-03, the mine): `site.dig: [[x0, z0, x1, z1], ...]` are rectangles where the ground is OPEN
over a building (a shaft's mouth: no floor near the surface to open it as a cellar's stair does); the game opens it
over floors within `DIG` (4 m) of the surface and over these, and leaves it whole -- walked on -- over anything deeper.
`archBuilding` returns the building's `extent` (half sizes from its middle, past a footprint of its own) for the
walls the walker meets, and its `dig`. Marker data `crew` keeps a spot for the building's own people (a mine's
miners), not the villagers'.

**`court`**: a ring of rooms round a courtyard as ONE part -- outer and courtyard walls on any plan (rect, sides,
points), windows every `axis` metres, doors from the court into the rooms, floors continuous on every storey, a
dog-leg stair up every storey (the floors cut round it), a `gate` through both walls, a roof on every side. It is
written as the engine's own parts (enclosures, prisms, a staircase, roofs) and built as any other. Melk's
Prälatenhof and Schwerin's pentagon are each one court now: walked all the way round, entered by the gate (at
Schwerin through the gate tower). `joins: [{face, at, width, door}]`: where another building stands against an outer
face, that stretch has no windows and, with `door`, a doorway on the ground storey (Melk's crossing against the west
wing: the church and the abbey one plan, 2026-10-03). A pattern's `middle` is another opening in the middle of an odd row (the gate among
the windows).

**`tower-stair`** (components/): a round turret in a square tower's corner, a spiral to the top floor, and that floor
round the turret's head -- the Stephansdom's two towers are climbed by it (next: Notre-Dame's and Cologne's, whose
generator writes the same thing out by hand).

**Fixes:** the Zwinger's curved galleries have their balustrade along the inner edge too; the Karlskirche's sides
are halls from the church (a door through its diagonal faces) to the gate pavilions (an arch into each), not screen
walls standing apart; the lanterns of Melk, the Karlskirche and Sacre-Coeur stand on their domes.

**New buildings:** Sacre-Coeur (a Greek cross round a crossing with pendentives, the colonnaded drum and pointed dome,
small domed towers in the angles, a stair turret up to the flat roofs walked round the drum, porch, campanile,
terrace); the Stephansdom (a groin-vaulted hall church under the great tiled roof, choir and apse, the south tower in
stages to its 136m spire and the north tower under its cap, both climbed, the Heathen Towers either side of the
Giant's Door).

## Repeatable pieces, and two more buildings (2026-09-26, last)

**What was written out by hand in several buildings is a component now:**
- `drum-dome`: a drum of `n` bays (a window every `every`th), a dome of any profile, the lantern standing on it where
  it has narrowed to the lantern's width, and -- by name -- ribs and a PERISTYLE of columns round the drum. The
  Karlskirche, Melk, Sacre-Coeur, Hagia Sophia (drum = the ring of forty windows, ribs on), St Paul's (peristyle)
  and the Parliament (ribs) all use it.
- `portico`: a temple front against a wall -- steps, a row of columns of an order with their entablature, the
  pediment roofing back to the wall; side columns by name. St Paul's west front is two of them, one over the other.
- `tower-stair` places its turret anywhere in the tower (`tx`, `tz`; the corner by default), its door toward the
  tower's middle, its top floor in up to four pieces round the turret's head. Notre-Dame and Cologne use it now
  (their generator wrote the same thing out); their turret doors, which faced the flank wall, face into the tower.
- `pendentives` `deck: { thickness, out }`: the roof over the crossing's corners round the drum's circle -- Melk's
  and Sacre-Coeur's generators each had their own copy of it (`corner_fill`).
- `gallery` takes `sill` and `arch`: with `sill` 0 it is an open arcade, a loggia (the Parliament's river front).
- expressions know `abs` and `atan2`; the colonnade's `order` may name a param.

**New buildings:** St Paul's (a Latin cross round the crossing and its pendentives, a round base over the roofs, the
`drum-dome` with its peristyle of 32 columns, attic, dome and lantern; the two-storey west portico; the west towers,
climbed, under their belfries; the semicircular transept porticoes; balustrades round every roof) and the Hungarian
Parliament (two `court`s gated toward the domed central hall, the tall ribbed dome and its spire, turrets, the
river loggias, pinnacles, the entrance porch).

Not yet: St Paul's stair to its galleries round the dome; the Parliament's two chambers and its many smaller towers.

**Two more checks** (`code/js/arch/check.js floating`, printed on the check page): a WALL STANDING ALONE -- a wall or an
enclosure touching nothing of the building but its platform (`ALONE`; element and component sheets are exempt, they
show pieces alone) -- found Hagia Sophia's narthex front 1.5m off its walls: a `wall`'s thickness lies on the -z side
of its placement (-x turned a quarter), and three generators had assumed +z (Hagia Sophia's narthex and tympana,
Sacre-Coeur's porch). And a HALF DOME OPEN TO THE SKY (`OPEN`): a semidome's cut face must look into the building (a
roof over it) or be closed by another part -- St Paul's and Sacre-Coeur's apses rose above their choirs' end walls;
they spring lower now. A wall given a `width` keeps it and centres its pattern of openings (it used to take the
pattern's length). New: St Isaac's (the body under a flat roof walked on, piers, arches, pendentives, a stylobate and
the `drum-dome` with its peristyle of 24 -- the colonnade walked round the drum, reached by a `tower-stair` and a
flight -- four octastyle `portico`s, four small gilded domes).

## Floors, railings, and every floor reached (2026-09-26, night)

**Floors are floors** (architecture.js `archMesh` `floor`): every flat, up-facing triangle of the stone -- floors,
landings, treads, terraces, the platform -- is baked apart in the building's floor pattern and colours
(`archBuilding(..., { floor: { pat, color, accent } })`: checkered marble by default, black-and-white at St Paul's,
terracotta tiles at Melk, flagstones at Chichen Itza...). Roofs, domes and vaults keep their own.

**Railings where a stair could be fallen off** (assemble.js `railingsFor`, after the whole building is assembled):
along each side of every flight and staircase, just past the tread's edge, the building is asked whether stone stands
there (a wall the stair hugs) and whether the floor beside is more than half a metre below the tread; where it is open
and there is a drop, the side gets a railing -- `railing: { type, height }` on the definition: "balusters" (the
default), "iron" (dark in the game), "stone" (a sloping parapet) -- on the tread's very edge. A component's railings
are recomputed by the building that uses it. Spiral stairs, walled in their turrets, get none.
(2026-10-06) The open side of a flight is closed by a STRINGER, part of the railing: a board 6 cm thick from 1 cm inside
the flight's side to 5 cm outside it, its top 3 cm over the nosings, its foot under the soffit, swept along the treads
and half a step on to the floor it starts from; the balusters (or the iron posts) stand on it and the handrail is
centred over them. A side with stone beside EVERY tread needs none -- the wall is the stringer -- and the flight's own
flat side, which lay in the wall's face and drew over it wherever the wall showed beside a tread, is pushed a
centimetre into the wall. (The town's houses finish their railings in the flights' wood: `kind:railing`.)

**Every floor reached** (architecture.js `archAccess`, the check page `access.html`): the building is walked as the
game walks it -- the same floor field and wall field, the same step (the next floor at most .5m up, else the fall),
the walker's 0.25m circle -- from the open ground round it, over a 0.25m grid in eight directions. Then every flat
floor with a room's headroom (2m of it under a ceiling, no more than 20m up) or open to the sky and marked walked, is
looked at, and the ones never reached are reported in regions per level. Not floors: the tops of walls, enclosures
and rings (sills, a wall's head) unless `walked`; a slab marked `flatRoof`; an attic under a pitched roof; anything
inside a solid. What it found and what was fixed:
- the wall field held every stair's risers, and the step after next read as a wall: stairs are left out of it now
  (their open sides have railings, which are walls) -- the game's walk up a stair is no longer stopped short;
- the wall field's cells are 0.2m (they were 0.4: a doorway had to be 1.3m to pass the walker): turret doors are
  1.3m, in turrets of 8 or 10 bays;
- a turret's octagon sits inside the circle its floor was cut to -- a crack round the stair's head: the floor reaches
  the octagon's faces (`tR cos(pi/n)`);
- a spiral starts at its door (it used to start anywhere and the door opened on its middle), and a pair of towers'
  spirals wind one each way (`hand`) to arrive on the same side;
- courts and palace wings, Melk's terrace (the Altane an open arcade now: `curved-gallery` `sill`), Schwerin's gate
  (a square gate storey with the gateway through it), the Pantheon's door (it was glazed), the Zwinger's galleries
  (a door at each end), Milan's turrets. A domed tower's door is on its first face, 180/sides degrees round from +z.

**Walking a spiral stair** (index.html): the game knows every spiral's axis (`archBuilding` `spirals`); walking on
one, the view turns by the angle the walk goes round the axis, so going up or down faces along the treads.

**More pieces:** `apse` (a half ring of windows under a half dome or a half cone: Hagia Sophia, St Paul's, Sacre-Coeur,
the Stephansdom); `tower-stair` takes `tx`/`tz`/`n`/`doorBay`/`hand` (Milan's turrets are it now); `gallery` has a
door at each end; `chhatri` `floor`; parts may say `walked` and `flatRoof` as expressions (`terrace`); expressions
know `sin`, `cos`, `sqrt`. New buildings: the Berliner Dom and Moritzburg (and the Fisherman's Bastion, Mainz
Cathedral).

## Detail by size, and four more buildings (2026-09-26, last of the night)

**A round thing's detail follows its size** (`detailFor(params, radius)` in assemble.js). A great dome 30m across
needs far more points on its meridian than a lantern 2m across to look as smooth, so domes and columns no longer
take the building's `detail` flat: at about 4m radius they get it, twice it at 8m, four times at 16m (to the nearest
power of two, so from about 11m), capped at `maxDetail` (a param, 16 unless the building says), and half of it
under 2m (lanterns, finials, column shafts). St Paul's, the Pantheon, Hagia Sophia, Florence and the Berliner Dom get
16 per quarter on their main dome; columns got cheaper. Every building together grew by about 1%.
  Everything set out from a dome's meridian reads the same curve (`domeCurve`): the dome, the ribs laid on it, a
spiral whose flights follow it (`spiral.curve`), a stair wound under it (`follow`), and `atop`/`atopR`. A height
worked out by hand from the curve does not survive a change of detail: Florence's lantern stood at `drumTop +
domeRise`, sunk 3.5m into the shell at detail 4 and floating at 16. It stands `atop` the dome at its oculus now, its
roof `atop` the lantern and its ball `atop` the roof -- `topOf` follows an `atop` chain -- and the eight buttresses
stand on the dome at their own radius (`atopR: "lanternR + 4.2"`).
  The support check samples a part's corners strewn by the golden ratio, not at an even stride, which fell in step
with meshes built of repeated sections and missed every corner that touches.

**The drum-dome's peristyle carries a deck** (`peristyle deck`, a ring from the drum to the colonnade's outer edge
at the columns' head) instead of a wide entablature disc: the Berliner Dom's dome looked like it sat on a platform.
The Berliner Dom was redone round it (corner towers from the ground, a bigger dome on a taller drum, the front's
great arch); St Paul's and St Isaac's use the same deck.

**New buildings**, each by its own generator, with its pieces as components: **El Pilar** (Zaragoza: a hall church
under a central dome and coloured cupolas, four `baroque-tower`s, one climbed); the **Sultan Qaboos Grand Mosque**
(`arcade-walk` riwaqs with `crenellation` round the court, `portal`s -- a deep frame closed by an `iwan` --, the
prayer hall under a `drum-dome`, `omani-minaret`s: square, then octagonal between balconies); **Ulm Minster**
(the five-aisled `basilica`, and the west tower stacked from `gothic-tower-stage`s, a `gothic-octagon-stage` and a
hollow `gothic-spire`, climbed by a `round-stair-tower` to the gallery at 143m); the **Blue Mosque** (the Ottoman
`dome-cascade`: central dome, four semidomes with their exedrae, corner domes, turrets; a `riwaq` of four
`domed-arcade` rows round the forecourt; six `ottoman-minaret`s, `minaret` on a tall pedestal under a pencil cap).
All four pass the stair, support and access checks (the only unreached floors are pockets under 20m²: minaret
balconies with no stair, a cornice ledge).

## Chinese roofs, brackets and halls; the Temple of Heaven (2026-09-26, later)

**A Chinese roof's section is its own profile, `jujia`** (profiles.js): the "raising" of the purlins -- the half-span
cut into steps from the eave in, each steeper than the one outside it, from `lo` (the slope at the eave) to `hi` (at
the crown), the Qing rule's 0.5, 0.65, 0.75, 0.9 in proportion. The purlins lie on the parabola y = lo d + (hi - lo) d^2
/ 2a whatever their number, so the detail level changes the steps and not the roof. Turned about its axis it is a round
hall's or a pavilion's roof -- a `dome` whose head is `jujia` -- and with an `oculus` the ring of roof round the drum of
the tier above, which stands on it where it has narrowed to its radius (`atop`, `atopR`).

**Any rectangular roof bends into it** (build.js `curvedRoof`): given `lo`/`hi` or `upturn`/`flare`, a `roof` of any
form (hip: wudian; gablet: xieshan; gable; pyramid) has its stack cut finer and every level raised along the concave
curve (a straight roof's height share t becomes (lo t + (hi - lo) t^2/2) / ((lo + hi)/2)), and its sides cut into
pieces so the EAVE can rise toward its corners (`upturn` metres, over `reach`, dying away up the roof) and sweep out
there (`flare`): the hips curve up at their feet. Every level has the same number of points, so it closes exactly.

**`repeat` may be a list** (a grid): each repeats everything the one before made -- a hall's columns, row by row.

**Components:** `dougong` (one bracket set: cap block, arms, tongues, blocks, the beams the rafters rest on -- placed
round a ring by `spiral` or along a row by `repeat`), `chinese-hall` (platform and steps, a grid of columns, lattice
doors and windows front and back, the ends blind, architrave, dougong rows, a curved roof of any form with its ridge
and ridge beasts; `backSill` 0 makes it a gate hall walked through), `palace-wall` (a red wall under a tiled coping).
`elements/chinese.json` shows the roofs side by side and a row of brackets.

**The Temple of Heaven** (`temple-of-heaven.json`, code/tools/archgen/temple_of_heaven.py): the Hall of Prayer for Good
Harvests on the Altar of Prayer -- three round marble tiers as the building's `base` (91, 80 and 68m across), a
balustrade of posts and panels round every tier, stairs on four sides (to the south and north two flights either side
of the carved imperial way, a `shed` roof as its wedge) -- the hall in three tiers (twelve bays of lattice between the
eave columns, a drum of windows on the gold columns, a smaller drum on the four dragon-well columns, three jujia roofs
on rings of dougong, the gilt finial, the coffered caisson inside), in its court with the Qinian Gate and the annex
halls. Walked: every floor reached (archAccess), stairs and support clean.

**Two things the support check could not see** (check.js `floating`): a beam resting on one small block at its middle
(the underside is now sampled on an even grid, so every edge's middle is a sample), and a roof resting on its bracket
sets -- the roof's own lowest band is its eave, out in the air; now a part also rests on whatever reaches up to it from
below (another part's top lying on its surface or set into its solid).

## Surfaces: patterns and finishes (2026-09-26, later still)

Every building has a FINISH now -- its floors, walls inside and out, ceilings, vaults and roofs as rules over its parts
(assets/finishes/, code/js/arch/finish.js), patterned from a library of patterns written as mathematics (assets/patterns/,
patterns.js). docs/patterns.md has the language, the rules, how inside and outside are told, and the mapping. The
buildings' colours, which were code in architecture.js, are in their finishes.

## Railings round landings (2026-09-27)

A stair's railing used to stop where its flight did: the flat between the two flights of a dog-leg, the platform a
flight arrives on, stood open over the drop. A staircase now reports its landings' FREE EDGES (build.js `staircase`:
every stretch of a landing's outline no flight arrives at or leaves from, in the order and direction the outline runs,
each with the way out across it), and a flight its own landing's three; `railingsFor` walks them round the landing as
one railing -- one post and a mitred rail at each corner, back to where it began -- asking at every point the same
question the flights ask (`openBeside`: no stone just past the edge at knee and chest height, and a drop of more than
half a metre), and puts posts and a level rail on the open stretches. They are a part of their own ("<stair> landing
railing"), so they meet the flights' railings end to end rather than welding into them.

## The village: town houses, longhouses, the wall and the church (2026-09-27)

`code/tools/archgen/village.py` writes the village's definitions (`assets/architecture/village`, `.../furniture`), and
`town.js` builds a whole town of them (docs/world.md "The town"). What they added to the engine and its conventions:

- **Four kinds of town house** from one generator: the GABLE house (narrow and deep, its gable to the street), the
  EAVES house (broad, its ridge along the street -- the roof turned), the JETTIED house (upper storeys out over the
  street and the yard by `j`), the STONE house (thick walls, round heads, a hipped roof). Params: `W` frontage, `D`
  depth, `n` storeys (2 or 3; the roof sits on the n-th), `H` a storey, `pitch`, `t`, `j`. The street front is +z. A
  dog-leg stair climbs the -x side wall in two columns (1.15m wide: a flight's railing, as the walker's wall field
  sees it, takes 0.4m of its open side, and a narrower one left a lane no walker fits), one flight a storey, each floor cut only over the flight
  that comes up through it (the ground floor over the cellar's, open from its first step's top: 2m over every
  tread); the door on the +x side of the front; the beds upstairs against the back wall; a CELLAR dug under the
  whole house with its own flight; a SHOP front replacing door and window with one wide arch and a trade's
  furniture in the front room. What a house has is its BUILD LIST (`walls 0` or `walls 0 shop`, `walls 1..n-1`,
  `floor 0` or the cellar set, `floor k` + `flight k-1` + `way k` per upper storey, beds, the door, a trade):
  the definition holds every part any house may need, the plan builds the ones this house has.
- **The longhouse**: one long low jerkinhead roof over people at one end round an open hearth and beasts at the
  other beyond a partition; doors in the middle of both long sides. Furnished as a byre-house (2026-11-25): the
  hearth (`xh`) east of the cross passage between the doors (`xd`), the cauldron over it on a pot crane, the table
  across the middle beyond it; west of the passage the beds on the back wall, the chest by the partition, the spinning
  wheel under the front window, the quern and churn; in the byre the stalls off the front wall, a manger at the head of
  each, the hay and fork in the back corner -- the back wall is the beasts' wide door, which the stalls used to stand in. Every place is written in L and B, and is clear of the aisle posts for the town's whole range (L 16-19, B 6.5-7.5).
- **The wall**: a stretch whose top is the walk, a crenellated parapet on the field side (+z), a low one on the
  town side; each parapet's two ends stop where the town plan says (`pa`/`pb`, `ia`/`ib`: short of a tower
  astride the wall, into a corner tower, flush with a gatehouse's face); with `stair` a flight climbs the town
  face to a landing of its own beside the walk, and the low parapet opens there (stepped off the flight's side,
  its railing -- rising where the wall's top falls below knee height -- was in the way). **The round tower** stands astride the wall's outer face (`zt`):
  solid to the walk, then a stage entered from the walk that passes behind it, a spiral to a platform (its
  hatch the bays over the spiral's last 2.3m), and a top: merlons, or a room under a cone, an ogee bell or a
  tent roof. **The gatehouse**: the gate passage through its field and town faces, the walk through its upper
  storey by doors in its side faces, a hipped roof or battlements, `guard` places outside.
- **The church**: nave, lower chancel through a round chancel arch, a square west tower (its door the church's)
  with the spiral turret up to the belfry floor (a turret of 1.8m radius in six bays: at 1.3m no walker fits
  between the newel and the turret wall, so the tower is 7.2m to hold it, the way through its foot clear of it); its top one of spire (and cross), pyramid (and cross),
  saddleback, onion (on a drum), battlements; pews in two ranks, the altar.
- **Furniture** as components (`furniture/*`): bed, table (its seats and sitting places), hearth (its fire),
  chest, barrels, the tavern room, pew, altar, and a trade's workplace each (smithy, bakery, pottery, weaver,
  tailor, carpenter, cooper, butcher) with its worker's place and a customer's. The movables in them are ITEMS
  (a part of `type: "item"`: a bedstead, a trestle table and benches, casks, a settle for a pew -- docs/items.md):
  the building keeps the item's box and takes its markers, `architecture.js` draws the item in its own materials.
- **Dwellings** (`assets/architecture/dwellings/*`, `code/tools/archgen/dwellings.py`, the "Dwellings" category, each with
  its finish in `assets/finishes/<name>.json`): 31 tents and houses beyond the medieval town -- pavilion, bell tent,
  marquee, wedge tent, Roman papilio, ger, tipi, Bedouin black tent, wigwam; igloo, Iron Age roundhouse, crannog,
  rondavel, beehive hut, hogan; pit house, Norse and Iroquois longhouses, stilt house, minka; domus, Greek house,
  Arab courtyard house, siheyuan (the `court` part); Egyptian house, pueblo, blackhouse; the Russian izba (round
  logs, carved window frames, the stove's chimney), the Maya house, the Indian village hut and the haveli. Round ones have their door at
  +x (ring bay 0), straight ones on face 0 (+z; on a CHAMFERED rect face 2 is +z). Every one can be entered, and its
  inside follows its outside: domes and cones have no cap (`cap: false`), a cone or a dome down to the ground gets its
  doorway as a band cut off at the door's head (`oculus`) with a gap round it (`sweep`) and the rest above it (a
  sphere's top is a segmental dome), ridge tents and the pit house leave their front gable open (roof `open`). Their
  windows are unglazed (`glass: false`, which `court` now passes to its walls). Curved meridians carry `seg`, so a
  small dome stays a dome at a low detail.
  The nine the period towns are built of (domus, Greek house, courtyard house, siheyuan, haveli, Egyptian house,
  izba, Maya house, Indian hut) are FURNISHED (2026-10-27): a `door` marker in the doorway (its panel, and the way
  the villagers go in and out: village-life.js), beds of the time and place (lectus, kline, pallet, Ming canopy bed,
  charpai, Egyptian bed, hammock -- a bed marker `one: 1` sleeps one), a table or a tray with seats and a sitting
  `spot` at each (the town's inn is one of these houses: its guests eat there), and for the look the rest (the
  triclinium, the main hall's altar table and cabinets, the upper rooms). What the villagers use stands in the room
  the door opens into, in a straight line from a step inside it -- a court house's front wing, beside the gate.
- **Period furniture in the village's houses** (`assets/architecture/furnishing.json` `swaps`): a town of a period
  built of the village's houses gives them a `furnish` word (periods.json `town.furnish`: ottoman, industrial),
  which a `component` passes on like `detail`; under it an `item` part is the one the swap names -- its own
  `params` over the placement's, its own `markers`, turned `turn` about its foot. The Ottoman house sleeps on a
  mattress and eats from a brass tray between divans; the Victorian sits on settles at a deal table.
- **Roof `open`**: "front" (+z), "back" (-z) or "ends" -- the gable ends left out (a shell roof's inner face too).
- (Two engine fixes found on the way: a face's TIERS are known by `openings` as well as `h` -- a one-storey court's
  single tier was read as a list of openings; and a finish rule naming a component paints its walls, not its window
  panes -- a pane is finished only by a rule naming its own part or `kind:glass`.)
- **`when`** on any part: drawn only while a WORD parameter has the value (or one of the values) it names
  (`"when": {"style": ["rails", "picket"]}`) -- one fence definition holds its five styles. A word param is
  passed to a component by name (`"params": {"style": "fence"}`: the yard's `fence` word reaches the component).
  An OPENING in a face's list (or a fitted row's `with`) may carry a `when` too (2026-11-03): twin-tower-front's
  `portals: one|three` puts a door in each tower's front in place of its window.
  `p0`/`p1` 0 leave out the post at the start/the end of a run: where two runs meet at a corner ONE post stands
  (the town wall's town-side balustrades both run to the corner, `ia`/`ib` = T/2 - .15; the wall a side begins
  leaves its end post out, `ka`/`kb`).
- **The market and the beekeeper's garden** (`village/market`, `village/apiary`, 2026-10-02; were village.js code): the
  paving and the market cross as parts, eight `items/furniture/market-stall` items (counter, posts as tall as the awning
  over them, a tilted striped awning, wares by `wares`, the vendor's spot), shoppers' spots; the apiary's picket fence,
  `items/tools/skep` hives, bench, the beekeeper's spot. town.js finishes them (`marketFinish`, the yards' wood).
- **Farmyards as assets** (`village/pig-yard`, `hen-yard`, `stable-yard`; `code/tools/archgen/village.py`): a `fence`
  component a side (styles rails, picket, wattle, zigzag, stone; `L`, `bay`, `h`), a `gate` leaf swung open
  toward the street, a `pigsty` / `hen-house` / `stable` component, and the markers the game's stock live by:
  `pen` (the range, `w` by `d`, of a `kind`), `block` rects they keep out of (a value a placement), `trough`
  (a water vessel). town.js builds them in the town's style (`yardFinish`, a fence style per town style) and
  `lifeOf` hands `pen`, `blocks` and `vessels` on as the old village.js farmyard did.
- **Zones** (a part of `type: "zone"`): a floor area marked by WHAT BELONGS THERE, not by the furniture itself --
  `zone` names a rule of `assets/architecture/furnishing.json` (`seating`, `altar`, `organ`, `lectern`, `choir`),
  `w` across (the zone's z), `d` deep (its x), `h` the headroom, `at` its centre and turn with its +x the way the
  furniture faces (toward the altar). The rule fills it: `one` component or item at the centre (the altar, the
  organ -- `yaw` turned, `params` as expressions over w, d, h) or `rows` of a component from the back (`pitch`
  apart, `margin` free at the sides, an `aisle` down the middle when wider than `aisleOver`; `L` a row's length).
  A church says where its seats, altar and organ are; what stands there is the rule's -- the village church
  (seating, altar) and the cathedrals (Cologne, Notre-Dame, Milan: + organ) are furnished this way, their items and markers (seats, the priest's
  and the organist's spots) coming out as from any `item` or `component` part.
- **Markers** (a part of `type: "marker"`, no geometry, placed like any part): `bed`, `door` (`panel: 0` a doorway
  without a door), `window`, `spot` (a person's place: `face`, `pose`, `work`, `gesture`, `tool`), `seat`/`lie`,
  `fire`, `guard`, `way` (the route up the stairs, by `order` and `storey`). `architecture.js lifeOf` reads them into
  the shapes the game's hand-built houses always exported (beds, doors, windows, folkSpots, seats, fires, guards,
  ways), so the villagers' day, the door panels, the seats and the guards take a definition as they took those.
- **Turned buildings**: `yaw` (degrees) among a building's params turns the whole assembly about its origin
  (`archAssembly` -> `turnAssembly`: every instance of every part) -- a house facing its street -- so its mesh,
  floors, walls, finish and markers all come out turned alike.
- **A gable is a wall** (code/js/arch/finish.js): a roof's vertical triangles take the finish of the walls under them, not
  the roof covering, and are mapped in the wall's own coordinates -- a timber-framed gable over framed storeys,
  a pediment in the temple's marble.
- **The timber family** (`assets/patterns/timber.json`): `frame` (a storey of framing: sill, plate, a rail at the
  window-sill line, a post every 1.3m, braces; plastered infill) and `close studding`, both a storey tall and laid
  with `align: "part"` on the storey's foot; `boards`; plain `wood`. And `roofs/thatch`; palettes for timbers,
  woods, thatch, earth and a brown tile.

Checked (the scratchpad harness): every house variant (three storeys, cellar, shop), the inn, the church with each
top, the wall with its stair and corner ends, the tower and the gatehouse -- 0 bad parts, 0 stair and 0 support
findings; `archAccess` reaches the cellar, every storey under a ceiling and the belfry, and a walk along the flights
reaches the top storeys and steps off the wall stair's landing onto the walk. (`archAccess` now stands on the
highest floor at or below the walker, as the game does -- it used to put the ground at 0 under everything, and a
cellar could never be reached.)

## Shell roofs, lofts and doors that fit (2026-09-27, later)

- **A roof is solid down to its eaves** -- a stack of levels closed by a flat soffit at the overhang's eave line -- which
  under a longhouse's low eaves was a ceiling 1.7m over the floor. `shell` (metres) makes it a COVERING over an open roof
  space instead (build.js `roofMesh` with an inner stack): its underside follows the slopes that far below them, its
  gables stand in the wall plane (`overhang(..., false)`: the verge is the covering's alone), and a band round the eave
  closes the skin. The longhouse's roof is a shell: its walls are 3m, a boarded LOFT spans the house at the eaves (open
  over the hearth for the smoke and over its stair), and the stair runs down the middle under the ridge -- a stair along a
  wall climbs into the low slope.
- **Door panels are shaped to their doorways**: a door marker carries its opening's `spring` and `head` (the same numbers
  as the opening's), and architecture.js `doorPanel` builds the panel from `archCurve` -- flat, segmental, round, pointed
  -- 3cm clear of the jambs and 2cm under the head, with iron strap hinges and a knob on both faces. The game draws every
  door of one shape in one instanced draw.

## The last code-built buildings, and the site's own life (2026-10-02)

Every building the game stands up is a definition now. What was left as code -- the fisherman's hut, the fountain, the
fields, the currant rows and the orchard (village.js), the water mill and the landing, Caerphilly and Versailles
(architecture.js englishCastle, baroquePalace) -- is `assets/architecture/village/*`, `caerphilly.json` and
`versailles.json`, written by `code/tools/archgen/village.py`, `riverside.py`, `caerphilly.py` and `versailles.py`, each with
its finish. village.js keeps only MAX_PIER_DEPTH; the old box stairs (stairSteps, wellRail, stairY) went with them.

- **`site`** on a definition: `origin: true` keeps the definition's own origin as the site's (the mill and the hut are set
  against the bank by their yard, not by the middle of a jetty or a wheel out over the water), its footprint the params
  `footW` x `footD`; `moat: { hw, hd, w, depth }` is the island's water the game carves (Caerphilly); `glazed: true` makes
  its windows' panes glass instead of shutters (Versailles).
- **More of a site's life as markers** (architecture.js lifeOf): `vessel` (a mug, a jug, a bucket, a trough to drink
  from: tableware.js), `dish` (food on a plate), `flow` (a falling jet or a rippling pool: the fountain), `cobweb`,
  `plant` (a fruit tree or a bush the flora grows), `crop` (a field's painted rows: cropPanels), `slot` (the quay's
  goods), `path` (the dock hands' way, by `i`), `dock` (the boat's), `rotor` (the mill wheel's axle and numbers),
  `drop` (the sacks'), `berth` (the barge's), `lift` (a stair's shortcut: from the marker to its top `dx`, `dy`, `dz`),
  `painting` and `mirror` (`w` x `h`, facing the marker's +z; a mirror reflects only within its `room`).
- **Marker data per placement**: a list in a marker's `data` is one value per placement when it has several (a door
  part's widths, the cobwebs' corners) -- so a value that is itself a list (a mirror's `room`) is given once per
  placement too.
- **The catalogue registers itself**: every `architecture/*` definition assets/index.json lists is in the library, and
  every finish in it serves the building it names -- a new definition needs no import in architecture.js.
- **The land is cached**: architecture.js `LAND` lists the village's and the riverside's sites; pregen.html bakes them
  with the landmarks and index.html asks for them.

Versailles is the plan the code laid, by its rules: a wall per face in three storey TIERS (a window over a door), the
end walls between the long ones (no face in another's plane), the party walls between touching blocks with one
doorway through them (the corps' end doors moved 7.5 m toward the court, clear of the stairs), real flights through
railed stairwells, the Hall of Mirrors' mirrors and the canvases behind them as markers, its furniture items. The
ground floor runs under the walls, so a doorway has its floor.

## Open stairs, notches, shutters (2026-10-02, later)

- **`soffit` on a `flight`**: an OPEN stair -- its underside a sloping soffit that far under the nosings (build.js
  `flightFace`, as a spiral's), room beneath it. Without it a flight is solid to its base.
- **An opening open to the top** (flat head, springing at the wall's height) is a NOTCH: nothing is built over it
  (build.js `wallFace`). The village church's nave has one in its west wall as wide as the tower: the tower's east
  wall is the only wall there (two walls in one place flickered), and the nave roof's west gable stands in the
  middle of that wall; the floors of the nave, the tower and the chancel meet end to end (no two floors in a
  doorway), the chancel's side walls stop at its east wall.
- **Town houses**: the window openings are holes (`glass: false`); every window has a `window` marker, so the game
  hangs wooden SHUTTERS there (open by day) -- or glass panes where the house's `glazed` param is 1 (the stone
  merchant's house); archBuilding takes `glazed` from the params as from `site`. The longhouse's windows are shuttered
  too, the gatehouse's unglazed. A house with a cellar builds `flight 0 open` (the first flight on a soffit), and the
  cellar's flight runs UNDER it in the same column against the side wall, entered from behind the stair, with a rail
  beside its well on the ground floor.
- **Temples**: the Greek temples' added "front steps" flight is gone -- they are climbed by the crepidoma's own steps
  (the Parthenon's 0.5 m ones are just within the walk's step); only Didyma keeps its genuine east stairway
  (temples.py `front_stair`).


## Workshops and trade signs (2026-10-02, last)

- **The trades' furniture** (village.py `furniture()`: smithy, bakery, pottery, weaver, tailor, carpenter, cooper,
  butcher, tavern-room) has its real pieces -- a brick forge with hood, chimney and bellows, an anvil with its horn,
  the quench tub and tool rack; the oven with its mouth, woodpile, peel, loaves and flour; the kick wheel, a brick kiln,
  shelves of pots, jars and bowls; a floor loom with warp, heddles and treadles; bolts of dyed cloth and a dress form;
  the joiner's bench with its vice, sawhorse and stacked planks; a cask being raised; the meat rail with hams and
  sausages. Its parts are NAMED BY THEIR MATERIAL (last word: brick, iron, clay, leather, cloth, wool, meat, linen,
  madder, woad, weld, russet) and town.js `TRADE_MATERIAL` finishes them by that word; the rest is the town's wood.
- **Trade signs**: items/components/trade-sign (propgen.py) -- a wrought bracket and the emblem on chains, `kind` a
  word: anvil, pretzel, jug, shuttle, shears, saw, cask, ham, ale-bush and tankard. Each house's `sign <trade>` part
  hangs it by the +x corner under the first floor; town.js builds it with the trade, and a shop front drops the
  front-window shutters (they had stood inside the arch).

## One face where two parts meet in a plane (2026-10-02, last)

Two parts whose faces lie in one plane, facing the same way, and overlap -- a floor's edge in a wall's face, a cornice
in its drum's, two roofs over a corner, two fences' posts at a corner, a pavement over a pavement -- drew the same place
twice, and the depth buffer flipped between them. A scan of every definition (scratchpad harness ships.html
`?coplanar=1&arch=...`) found them in most buildings, landmarks included. code/js/arch/finish.js `coverIndex` now settles it
for every finished building: of each such pair of triangles the LARGER keeps the place (the wall's face, not the
floor's 5 cm edge; on a tie the part that comes first) and the other has it cut out (`minusCover`: convex pieces of it
outside the cover). Undersides are left alone in the scan (two bottoms on the ground are never seen). Hidden by it,
not removed from the definitions: the overlapping solids still stand (the walk's floors and walls are unchanged).
Also fixed at the source: the centaur's kind (species.js `tauric`) lost its man's mesh head -- makePerson's upper body
returned before the face was made.
And (2026-10-24) it no longer carries the animal's `mane`: mammals.js reports a mane by its neck's and head's part
INDICES, and with the neck and head dropped those indices fell on a leg, which wore the horse's mane of thorns.

## Mills that grind, and an open longhouse (2026-10-03)

- **`spin` markers** (architecture.js lifeOf -> a building's `spins`): a piece of millwork -- an item: a gear, a shaft,
  a runner stone -- that the game turns about its own `axis` (x, y, z of the marker's frame) `ratio` times as fast as
  the building's drive: its water wheel (the current) or its sails (the wind). Millwork items (code/tools/propgen.py):
  components/face-gear (pit wheel, brake wheel), lantern-pinion (wallower), millstone, tun, hopper-horse, mill-shaft.
- **The water mill** (riverside.py) in two storeys: the pit wheel on the wheel's axle drives the wallower, its upright
  shaft goes up through the stone floor to the runner (underdrift); upstairs the bedstone and runner in the tun under the
  hopper on its horse, the grain sacks, reached by a stair up the north wall; below the meal chute into the meal bin.
- **The windmill** (windmill.py), walkable: three storeys of round tower (each narrower), steps wound up the wall
  (spiral placement, one tread a copy) through a hatch in each floor; the meal floor (meal chute, bin, flour sacks),
  the stone floor (bedstone, runner, tun, hopper fed from the grain bin above by a chute), the bin floor under the cap,
  where the windshaft from the sails carries the brake wheel that drives the wallower on the main shaft. Every world
  has one among the first farm's fields (town.js FARMS) as it has its water mill by the river; architecture.js LAND
  caches it.
- **The longhouse** has no loft: the roof open to its frame -- two rows of aisle posts with purlins, tie beams and
  king posts, wall plates -- and the open hearth in the middle of the living end (a kerb of stones round the ash, no
  chimney or hood: the smoke goes out under the thatch); the byre partition stops at the tie beams.

## Furniture with room round it (2026-10-23)

A building's furniture stands where its definition's numbers put it, and the same numbers in a smaller house, or with a
trade's workshop in the front room, put things where they cannot be: every town house's upstairs beds stood in the
chimney, the eating table's bench in a small house's forge or oven, the tavern's tables in the shop's side wall and a
bench in its doorway, Florence's pews in the nave arcade's piers, a cask in the watermill's meal bin. Now
(`code/js/arch/room.js`), once a building is assembled -- the whole of it, not each component on its own -- every SET of
furniture (a solid `item` part's copies near one another in one group: a table and its benches, a row of casks, a bed)
is tested where it stands: every point of its footprint on a floor, in no other part's solid (a point is in a part's
solid when that part's surface crosses an odd number of times both above it and below it -- a roof open underneath is
not round what stands far under it), in no other set, and out of the ways (1 m either side of a door, across its width
and 10 cm; a stair's approach). A set that fails is moved, as one and turned as it was, to the nearest place within
2.4 m where it stands so, its markers (seats, sleepers, places at a table) with it, or left out where there is none.
`assemble()` returns what it did as `fitted`; `check.js furnishing` asks the same test of what stands (none, once
assembled). The beds now stand beside the chimney, the tables and benches clear of the forge, the oven, the bar and
the doorway; Florence's seating zone was narrowed to clear the piers itself, so its pews need no moving.

**In archcheck (2026-11-25).** `test/archcheck.py` now runs `furnishing` over every building it assembles and prints
`furniture <kind> <part>#<inst> @<at> by <what>` (`archcheck.html?furn=0` leaves it out). Over all 141 buildings
(Village, Dwellings, Architecture) it finds nothing. The other columns there are the same as at the last commit: 840
support and stair findings in 21 large buildings (the grand palace 300, Aurea 132, Moritzburg 97, ...). A palace's
"support before" lists the furniture on a floor among what that floor waits for, so furniture shows up in that column
too; the faults are in the order the floors are built, not in where the furniture stands.

**Rerun (2026-11-25, later).** Dwellings found one fault: the minka's pot hook (`jizai-kagi`) floated 0.91 m under
the roof. The frame's beams run front to back at x -2.0, 0.94 and 3.1, and the irori is at x -0.5. homes.py now
spans a `tie beam` across the hiroma over the hearth, from the screens' beam to the floor's edge beam, and the hook
hangs from it (`python3 code/tools/archgen/homes.py minka`). After that fix: Village 28 and Dwellings 36 buildings with
nothing found. Architecture, each building on its own: no furniture findings, and only the support and stair
findings already listed. The whole Architecture category in one page now takes longer than archcheck.py's 1800 s:
the colosseum alone takes ~230 s, the alhambra ~210 s, the grand palace 644 s and Yunding 519 s. Check those with
`only=`; neither has a furniture finding.

## Joists under the floors (2026-10-24)

The town houses (code/tools/archgen/village.py) carry `joists 1` / `joists 2`: a 14 x 16 cm beam across the house every
0.75 m under the upper floors' slabs, the ceiling's timbers seen from the room below -- only beside the stair's two
columns (the flights' headroom, tuned to the walker, is untouched); they span the house's width within its walls (a
jetty's joist ends, out through the front, are not drawn). town.js `houseSpec` builds them with their floor; they take the house's woodwork (`WOODWORK`).

## String courses (2026-10-24)

The town houses but the jettied one carry `course 1` / `course 2`: an enclosure band 16 cm high standing 6 cm proud of
the walls at each upper floor's line, in the town's fine stone (town.js houseFinish: `S.fine`) -- the storeys read on
a plastered front as on a stone one. The jettied house has its jetty for that.
**Quoins** (`quoins`, `quoins b`): dressed stones up each corner of a town house, long and short in turn, 2 cm proud of
both faces, in the fine stone -- town.js builds them only on a plastered or stone house (no timber frame on the ground
or upper storeys: drawn after the house's look) and not on the jettied one.
**Plinth** (`plinth`, `plinth shop`): a low wall of the town's rough stone round the foot of every town house but the
stone one, 55 cm high and 4 cm proud, cut for the door (or the shop's arch) -- what a framed or plastered house stands
on. (An enclosure's opening may not rise above the wall: the cut is the plinth's own height.)

## A fireplace, not a box (2026-10-24)

`furniture/hearth` (village.py): the raised hearth now has two jambs up to its hood, the hood a flue on up to the
ceiling (it had hung in the air), and a sooted brick fireback against the wall behind the fire (town.js: the rule
`hearth/fireback`, iron-black brick, before the hearth's own stone). The furniture check: no change in any house.
**Jetty joist ends** (`jetty 1`, `jetty 2`): under a jettied house's overhang, front and back, its floor's joists show as
a row of beam ends every half metre (woodwork) -- the jettied house's mark where the others have string courses.
**The church tower's courses** (`tower courses`): two bands 12 cm proud round the tower at its stages -- over the door's
storey and under the belfry. **Arched doorways** get a keystone at the crown (windowframes.js: frameDoors' `arched`;
the church's, the stone houses'), and their doorstep like any door; woodpiles stand only by plain doors.
**Planed wood indoors** (town.js houseFinish, churchFinish: `WOODWORK` -- furniture, stairs, joists, pews -- in
`timber/wood`, the pattern meant for them): the coarse `timber/bark` read as zebra stripes on a bar counter. Bark stays
on the yards' posts, the longhouse's rustic woodwork and its frame, and the wall-walk's rails. The ITEMS' woods too
(assets/items/materials.json `oak`, `pine`, `oak-grey`: furniture, stalls, carts, ships, tool handles) are planed wood
now -- the market's counters were striped bark.
**Windmill sails with their lattice** (code/tools/propgen.py `components/windmill-arm`): the cloth now has its bars across
every ~45 cm and the hemlath along its outer edge in front of it -- it was a plain board. (Regenerating propgen rewrote
all 44 props; only the arm's content changed.)
**The fisherman's hut** (code/tools/archgen/riverside.py finish): its reed roof's gable ends -- vertical faces, a wall to
`surface` -- took the catch-all floorboards, a big plank triangle under the thatch. The roof is now thatch by its part
alone (its underside boards), and the walls weatherboard (floorboards stood in for them). (The watermill's gable ends
are stone, as its walls: right for a stone mill.)

## Structure first: double aisles, wells, and stairs that arrive (2026-10-27)

**Double aisles** (gothic.js `basilica`, `aisles: 2`): two rings of aisle round the nave and the apse, a row of
free-standing piers on the line between them (placed wherever a bay beside them has its aisle), each ring its own rib
vaults (the cells on the mid line share their side, and a transverse rib is hung there once). The transept carries the
same rings across it, its side walls one lower arch and one upper window per ring. Over two aisles the flyers are
`flyerStages`: **2** (Cologne) -- an intermediate pier rises from the mid-line pier through the inner aisle's lean-to,
with its own pinnacle, one flight from the clerestory to it and one on down to the outer buttress; **1** (Notre-Dame's
single leap) -- one flight over both. `roofAt(x)` gives the lean-to's height wherever a flight or a pier meets it.
Notre-Dame's aisles are now its real double ones, and Cologne's too (53k and 68k triangles).

**A well through a prism** (`plan.well`: `radius`/`sides` or `rect`, `at`; build.js `wellPoints`, `prismMesh`): the hole
a stair comes up through. The outline takes a corner where the cut line x = cx crosses it, the well's sides face into
it, and each cap is the plan halved on that line with the well's half ring carried round -- ear-clipped, closed (the
mesh check finds no open edge). Florence's two shaft floors over the octagon became one slab with the dome stair's
well; the dome stair arrives on a 6.4 m landing, and the gallery between the shells is a ring of eight floor slabs.

**Finishes by what a surface is, not where it happens to be**: a wall's top, sill or set-back is masonry unless walked
(the ledge rule takes `kind: "wall"`); a floor is indoors when a ray straight up meets a ceiling and, from a point
under it, every one of 16 rays round meets stone -- a platform outside a door, under the sky beyond its edge, is
paving; probes more than a metre apart no longer share a cached answer; and a floor piece that is part in, part out is
halved along its longer side (down to 60 cm) until each piece's probes agree -- no checker mixed into paving.

**The arrival check across an edge** (check.js): a staircase's top landing is stepped off across any free edge -- the
floor may begin past its far side, a landing's width from its middle -- so 35 cm past each free edge at the top is
probed along its length; a spiral's landing reaches as far as its own length (`len`).

**`arrive`: the floor a stair arrives on** (assemble.js `arrivalFloor`; on a `staircase`, a `flight`, a `spiral-stair`):
a stair leads somewhere, and one standing alone is given the floor it would reach in a house -- built from the ground
up: square posts (`post`, 35 cm) at its corners and every `span` (3.5 m) along its sides, standing where the stair
stands, and on them a slab `thick` deep (the stair's soffit). A straight stair's floor begins at the far edge of each
top landing (build.js `staircase` hands back `tops`; landings ending on one line share one floor: the imperial stair's
two arrive on one gallery), `depth` deep (2.5 m) and `width` wide (their span and a metre either side). A spiral's is a
square `depth` past its treads every way, with a polygonal well whose sides stand 5 cm clear of the treads' outer edge.
The floor's outline and the well's are its `edges`, so railingsFor rails them as a landing's -- wherever the drop is:
round the well but over the treads just below the arrival, along the outer sides but where the landing meets them.
All the staircase specimens and the plain flight arrive now (elements/staircases, elements/stairs: no finding).

**Two railing faults**: a rail's two end caps were wound against its sides (every rail failed the mesh check: an edge
walked twice); and the railing round a staircase's landings, turned to begin at a closed point, joined the list's end
to its start even where the landings' edges did not close -- a rail flew from one landing's corner to another's. It
is turned without a break only round a closed loop now.

## Things bear on what is under them: seated roofs, cut doorways, flat octagons (2026-10-27)

**The wall's front face** is the line a wall stands on: `straightAt` runs its thickness BACK from z 0 to -t, and only
along x is it centred. A veneer -- a band of coloured marble on a facade, a course round a tower -- stands on the
wall's outer face line, a few centimetres into it, not on a centre line it does not have (Florence's bands floated
half a wall off the stone).

**Polygonal rings** (`ring.polygon`; build.js `chordal`): a bay laid flat on the chord between its two corners at the
ring's corner radii, as wide as the chord -- an octagon's faces flat, as its dome's webs are. A round ring's bay is
an arc (`radial`). Florence's octagon, drum, piers, tribunes and their cornices are polygonal now; the drum no longer
bulges past the dome's corners and the face walls, and its marble courses are eight-sided rings 4 cm into the faces.
(A ring's radii are corner radii: a face set d out is d / cos(pi / n) out at the corner.)

**A sloped prism** (`prism.slope` [sx, sz]): its top a plane, `height` at the plan's origin and rising sx a metre along
x. The wedge beside a tribune, between its end and the octagon's diagonal face, is built up to the tribune roof's line
along the cut, so the half pyramid's cut -- wider than the octagon's face -- rests against masonry all along, not sky.
The tribune roofs are half pyramids on the tribunes' five faces (`sides` 10, corner for corner with the polygonal ring).

**A spiral stair's end is railed** (`part_spiralStair` gives its top's rim as `edges`, `railingsFor` rails them where nothing is there): one steps off a
spiral's landing sideways, straight on is the drop to the turn below (Porta Nigra's). A wall, a door or a floor beyond the edge leaves it free. A landing given no length
turns no further than leaves 1.9 m under it over the turn below (the Arch of Constantine's hung 1.65 m over its own treads).

**A seated roof** (`dome.seat`: the name of a ring or of an enclosure on a `sides` plan; assemble.js `seatLift`): the dome
is lifted until its soffit meets the wall's outer edge 2 cm under the wall head, where the soffit is lowest over it
(mid-face). A cone guessed at a height stood a hand's breadth over its wall (the rondavel), or with its foot ring out
past the wall in the air (the crannog). The roundhouse, crannog, rondavel and hogan roofs are seated now; the hogan's
roof was widened until its soffit reaches out over the walls (`seat` refuses one that does not).

**A doorway cut in a dome** (`dome.door` { width, height, at }; build.js `domeShell`): whole faces of its polygon (the
count nearest `width` at the springing), centred on `at` (+x), up to `height` -- a row spliced into the web and the
soffit there, the web and soffit left out below it, the jambs closed by the section through the shell, a lintel facing
down, no springing ring across the threshold. The igloo and the tipi were a band with a gap under a separate cap,
whose meridians never met: the band's cut was taken on its sampled meridian (0.58 m up), the cap's on the true sphere
(0.75 m) -- a ledge round the house with sky in it. The igloo's tunnel now runs from 3.2 m out back into the dome's
wall, its side walls under the barrel along the same stretch.

**A semidome's cut** (the `open` support finding) is asked only of a dome of sweep 0.5 or less -- whose open side is one
plane. A doorway's jambs are not a cut.

**Shell roofs open at a gable** (build.js `roofMesh`, `open` with an `inner` stack): the covering's thickness shows at the
doorway -- a strip up each verge from the outer slope to the inner, the eave band left off that side -- so the sheet is
closed (the tents' and the pit house's roofs had six open edges).

**Railings**: an open stretch of ONE tread gets none (a lone post beside the top tread of a short flight, holding no rail,
on 5 cm of tread). **Pyramids** are shells by design -- each band one mass's faces cut where the stone changes, the
rooms its hollows -- and say so (`shell`), so the mesh check takes their edges for what they are.

**Fixes found by the check, made in the definitions**: the Zwinger's and Schwerin's bridge steps climbed 60 cm past the
deck (`top` is the deck's 0 now, four steps from the shore); Didyma's front stair stopped on the crepidoma's lowest
step -- it climbs over the steps to the stylobate's edge; the windmill's cap overhung the tower on nothing -- it turns
on a timber CURB laid on the wall head and reaching out under its eaves; the hen house's perch ends 1 cm into its end
boards (it stopped 6 cm short of both); the stable's hay is a heap on each stall's floor showing over the half-door (a
cap of it hung at the door's height); the fountain's finial is closed underneath and sits on its stem; the landing's
stair comes down onto the stage, through a break in the deck's rail (it came down past the stage's end); the mine's
windlass has an axle through its posts, the crank arms on its ends and the grips on the arms, and its walking shaft's
landings are as deep as a flight is wide (room to stand at the next flight's foot); the marquee's roof is planned on
its walls' outline and takes their heads into its sheet, its poles under the ridge's ends; the longhouse's ends are
walls with doors (they were 12 cm enclosures, inside out); the pueblo's second ladder climbs level 1's west face from
the terrace (it climbed inside the rooms); the pit house's steps come up from its floor through a gap in the lining,
beside the ridge post.

## The hall church, and tracery drawn with compasses (2026-10-27)

**A HALL (`basilica` with `hall: true`, gothic.js `hallLevels`).** Stephansdom was assembled from old parts: an
enclosure, a row of columns, groin vaults, a flat ceiling box and a roof, its long walls flat, with nothing to take
the vaults' thrust. A Gothic hall church is a structural type of its own: nave and aisles vaulted from the SAME
capitals (the aisles' keystones as high as the nave's, or `aisleDrop` under them: Vienna's stepped hall), so there
is no clerestory, no triforium and no aisle roof, and nothing for a flyer to stand on. The light comes in through
the outer walls, which stand to the vaults' extrados with tall windows under the aisle vaults. One roof covers all
three vessels, its eave on the outer wall (the high roof's eave line is the outer line, hipped over the apse). The
thrust is taken in the wall's own plane by deep stepped buttresses at every node, round the apse's polygon as down
the flanks. Each buttress's head stops under the eave and its pinnacle stands out past the overhang, in front of
the roof. The arcade wall is only the strip from the arch up to the vaults, and the arch rises as high as the lower
of the two wall arches over it allows. The vaulting shafts are gone, since the vaults spring from the piers'
capitals. `skipButtress: [[from, to]]` leaves a node bare where a tower stands against the wall. A hall has no
transept here (it says so). Stephansdom is now one `basilica` hall: ten bays, a five-sided apse with its
ambulatory, the two towers against the wall on the sixth node, the west front across the open west end, and a
west gable cut to the roof's pitch: two prisms whose `slope` falls with the roof.

**TRACERY (tracery.js), an opening's `tracery`.** `true` takes as many lights as the span allows; a number gives
the lights; `{ lights, foils, bar, depth }` sets each. The tracery is drawn from the window's own arch by the rules
masons used:
- mullions split the span into equal lights;
- the lights are gathered under sub-arches of the window's own profile at their smaller span: in pairs when even
  (a 4-light window is two 2-light windows under one arch, so the rule recurses), one each when odd;
- in the head, the largest circle that fits on the axis between the sub-arches and the arch over them. In an
  equilateral 2-light window that is the classical quarter-span oculus √5/4 of the span up; it is found, not
  placed, so it holds for any profile;
- foils are cusped inside the window's top circle: four over a pair, three over an odd row, each touching its
  neighbours and the ring.

A ROUND window (a head and a foot) is a ROSE: a hub, an even number of spokes, a pointed arch over each light, and
between each two arches and the rim the largest circle on the spoke's line. Every line is a bar of one width and
depth, centred on it, in the middle of the wall round the glass. `glassPanes` builds the bars into `g.tracery`;
the part with the glass gets a `<name> tracery` part (kind `tracery`, stone, a shell). `basilica` tracers all its
windows and roses unless `tracery: false`. Cost: the sub-arches use a step coarser segmentation than the head, the
circles 8 to 12 sides, the foils 6 to 8, and the small circles over the sub-arches are left plain. Notre-Dame,
Cologne and Stephansdom together went from 89k to 124k vertices.

**Other tracery styles.** `style: "perpendicular"` fills the head with panels: mullions run up into the arch,
transoms cut the tall lights about every 1.6 widths, and a small pointed head stands under each transom
(Parliament's tall windows). `style: "bars"` draws a sash: 50 cm panes in 5 cm bars, rows 1.35 panes tall, and a
fanlight with radial bars where the head rises past 0.6 of the half span (Moritzburg). Moritzburg finishes its bars
white, like its dormers (`"parts": "kind:tracery"`). Milan, Ulm (stages and octagon included, by a `lights` param)
and the basilica's clerestory (`clearLights`) use the geometric rule.

## Envelopes that close, and one place one finish (2026-10-27)

**A VAULT IS ROOFED (check.js `vaultsRoofed`, in archcheck's support column).** A groin vault's cells open on
every side in their wall arches, the lunettes. A wall must stand in each lunette, or an arcade under it, up to
the wall plate the roof sits on. Two buildings had walls stopped at the vault's springing under a roof set at
its crown, leaving the lunettes open to the sky: Florence along the whole nave, and the basilica example at both
end walls. The check casts level rays from the middle of every bay out through its four mouths, at 0.4 and 0.8
of its rise. A ray that escapes the building is a hole if something stands just under its path past the mouth:
the top of a wall stopped short. Under a loggia's open arch the air runs down to the floor, so it is not flagged.

**Florence, set right.** Florence's arcade and flank walls had been set on centre lines, but a wall stands on its
line with its thickness behind it. So the arcade ran 1.5 m into the nave vault and left a slot from the floor to
the roof beside the aisle vaults, and the flanks stood 90 cm inside the facade's ends. `halfB` and `halfA` are
now outer faces. The clerestory rises to `naveTop`. The tribunes were rings of 6 m arches open from the
pavement, with the green course crossing each one in mid air. They are now chapels lit by a traceried lancet in
each face. The basilica example is roofed too: a gable roof over the nave and lean-tos over the aisles. Its end
walls step in at the aisles' wall plate (`eaveA`) and rise to the nave's (`east gable wall`; `west rose` with
`west aisle ends` beside it).

**ONE PLACE, ONE FINISH (finish.js).**
- A face's bands are asked at five points spread evenly along the line the band's level cuts through the face,
  each counting alike. Before, a band was asked at its largest triangles, weighted by area. Moritzburg's
  courtyard facades went white (inside) because their largest triangles were their two ends, buried in the
  hollow corner towers.
- A FLOOR under cover is inside if rays close all round at two of its three heights (a room or a nave, broken
  only by doors low down), or if under a tenth of all 48 level rays escape. Each height is turned a third of a
  step from the last, so a point lined up behind an arcade's pier doesn't find its rows blocked by the same
  piers. Before, one closed height was enough, and a loggia, closed only in the spandrel band under its deck,
  came out as a room.
- A WALL OR SOFFIT FOUND CLOSED IN GOES AS THE FLOOR UNDER IT. A loggia's back wall and ceiling face a cover and
  little sky, but the loggia's floor is open sideways, so it is outside. Parliament's river loggias now read as
  one outdoor space: limestone wall, ceiling and pavement, where the walls and ceiling had been painted faux marble.
  The same rule moves portico back walls, and the Frauenkirche's corner towers above the cornice, to their outside
  finishes.
- Stephansdom's west gable prisms had their `at` in the wrong order. A part's `at` is `[x, y, z, yaw]`, so the
  two halves had been standing in the nave. They now close the roof's west end.

## The wimperg: a gable drawn from the arch under it (2026-10-27)

`code/js/arch/wimperg.js`. Any opening may say `wimperg: true` (or `{ pitch, coping, depth, crockets, finial, field, shafts,
side, top }`); a `basilica` says `wimpergs: true` for its aisle windows and transept portals, and the `gothic`
generator's `portalGables` puts one over each west portal (Cologne: yes; Notre-Dame, whose portals stand under the
gallery of kings: no). Nothing in it is placed by eye -- every line follows from the opening laid out by `wallFace`:

- the ARCHIVOLT: a band a coping wide round the arch's extrados (the curve offset along its own outward normals), run
  on down both jambs to the sill, so it frames the opening from the ground (or sill) up -- it stands where the opening
  stands;
- the ARMS at the pitch asked (62 degrees), spread as wide as they must be for their inner edges to clear the archivolt
  by a quarter coping everywhere. (Steepening the pitch cannot do it: at a pointed arch's foot the archivolt rises
  straight, so the arms' feet must stand out past it -- as the masons set them);
- the SHAFTS the arms' feet stand on, from the sill to the springing: the gable is carried, not stuck on the wall;
- the WALL'S TOP bounds it: `glassPanes` is told how high the wall it is part of rises (a tiered wall: all its tiers),
  and a gable whose apex would stand over it is tried flatter, down to 40 degrees, and left off if none fits -- it never
  pierces the roof over the eave. The finial takes what room is left, or is left off;
- CROCKETS every three copings up the outer edges, a FINIAL on the apex, and in the FIELD the largest circle on the
  axis touching both arms and clear of the archivolt's crown, a trefoil cusped in it when there is room -- blind
  tracery drawn with tracery.js's `barsMesh`, a bar's depth proud of the wall.

`side: true` sets it on the face's back, for a wall whose outside is `map`'s far side (a basilica's aisle wall).
All of Stephansdom's aisle windows cost 2,775 vertices.

## Courses: plinth, string course, cornice as the wall's own (2026-10-27)

`code/js/arch/courses.js`. A `wall` or an `enclosure` may say `courses: true` (or `{ plinth, strings, cornice, skip }`): the
mouldings run along its outer face, each a PROFILE (`PROFILES`: plinth -- a water table; string -- a band with a drip
and a weathered top; cornice -- corbelled out to a corona with a cyma; band) carried along the face's line at a height
the wall gives:

- the PLINTH at its foot, the CORNICE crowning its top, a STRING COURSE at every TIER JOINT -- the floor line where one
  storey of the facade stands on the next (or `strings: [heights]`). Sizes follow the wall's height, the projection each
  moulding's own height; any may be `{ h, out, profile }` or `false`;
- round a corner of an enclosure every line of the profile runs on to where it meets the neighbouring face's offset
  line -- a true MITRE, out on a convex corner, in on a concave one -- so a cornice turns a tower's corner as one moulding;
- an opening whose height it crosses STOPS it at the jambs, its end closed with the profile (a door breaks the plinth, a
  window the string course it would cut); so does a wall's free end;
- `skip`: faces (number, label or family) it does not run along -- one against a neighbouring block, or inside one; a
  moulding coming to that corner ends flush there, so the neighbour's own course takes up from it.

They are a part of their own, "<name> courses", kind `moulding` (open at the back: a shell). St Paul's arms and west
towers carry them: the plinth, the floor line at 15m and the cornice under the balustrade run round the whole
cross and its towers, and turn every corner.

A RING bay (a rotunda's drum, the Pantheon's 24-gon) is built once and turned round the ring, so its courses could
not see their neighbours: the bay's line is laid with the neighbouring bays' first and last segments as GHOSTS --
mitred into, not drawn -- so each bay's cornice ends on the very plane its neighbour's starts on, and the turned copies
meet in true mitres. `clear`: spans of a face (keyed by number, label or family, `[[x0, x1], ...]` along it) the
courses leave free over their whole height -- the Berliner Dom's body runs its mouldings only between the corner
towers, which carry their own. `strings: { at: [heights], h, out, profile }` gives a string course its own heights and
section: the Pantheon's drum is banded by a cornice-profile course at 12.4m between plinthless brick and its crowning
cornice (all marble, kind `moulding` in its finish).

`courses.inner` runs them along an enclosure's INSIDE face (its inner outline walked backwards, so the inside is on
the left; an opening at x on the outer face comes through at the face's own square-reveal mapping, `innerAlong` in
build.js). A `court` with `courses` gives them to both its rings of wall: the outer walls on their outside -- stopped
where a joined building stands against a face -- and the courtyard walls on the face the court sees; its eaves reach
past the crowning cornice. The `palace-wing` component carries them too: a plinth and a band under each floor, and a
top storey of its own whose cornice is sized by the whole front, not by the storey.

TRIM in the finishes (finish.js): a part of kind `moulding` or `wimperg` is one material over all its faces -- every
face of it a wall, outside -- so a cornice's top does not take the terrace's flagstones and its underside the
ceiling's plaster, nor a court's string course the rooms' faux marble. What no rule names takes the facade's own
finish (relief, not colour); `{"parts": "kind:moulding", ...}` gives the trim its own -- Melk's and Moritzburg's white
on the render, Schwerin's dressed sandstone.

## The applied order: pilasters and entablature from the storey's height (2026-10-27)

`code/js/arch/order.js`. A `wall` or an `enclosure` may say `orders: [{ tier, kind, span, ends, proj }]`: an order of
pilasters standing in storey `tier` (and rising through `span` of them: a giant order), set out the way Vignola set
out every order -- from the height it has to fill:

- the height from the pilasters' foot (the top of whatever course runs under it: the plinth, a string course) to the
  storey's top is divided into MODULES (the column's radius): the column takes 14 (tuscan), 16 (doric), 18 (ionic) or
  20 (corinthian), the entablature a quarter of that (`VIGNOLA`); so the storey gives the module and the module gives
  everything else -- the pilaster two modules wide and half a module proud (`proj`), its base and capital by
  `ORDERS` (the same table the free-standing columns use), architrave, frieze and cornice by Vignola's shares, the
  cornice reaching out as far as it is tall;
- the PILASTERS stand on the piers between the storey's openings, in the middle of every pier wide enough for a
  capital clear of both windows, and at each face's ends (`ends: false` leaves those off): in from the corner by their
  own half and by what the next face's pilaster reaches out, so a convex corner has one on each face side by side and
  a concave one keeps them clear of each other;
- the ENTABLATURE is a course with its own section (`pts`, in metres) -- run round the whole building by courses.js,
  mitred at every corner, stopped where something cuts through it -- its architrave flush with the pilasters' faces,
  so they carry it. It takes the place of the string course at the order's top and of the cornice when the order
  crowns the wall; a giant order has no string course across it.

Pilasters and entablature are drawn into the wall's "<name> courses" part (kind `moulding`: one trim material).
St Paul's arms carry two storeys of Corinthian pilasters; Versailles was rebuilt on it: each block of the plan ONE
enclosure (its courses mitred round its corners, `clear` where another block stands against a face), Ionic pilasters
through the piano nobile and a Tuscan attic order over them on the stone blocks, the brick court wings only their
courses, the ground storey rusticated (a finish band), a pierced balustrade on the wall heads round the roof slab --
where the old port had cornice boxes overlapping each other at every corner and pilasters as loose boxes.

## The window surround: architrave, sill, cornice, pediment from the opening (2026-10-27)

`code/js/arch/surround.js`, the classical counterpart of the wimperg. An opening (in a pattern or a list) may say
`surround: true | { band, depth, sill, keystone, head, pediment, pitch, side }`, and every size comes from the
opening's own width:

- the ARCHITRAVE is a band a seventh of the opening wide (`band`, held between 12 and 40 cm), half that proud. It
  frames the jambs from the sill up (from the ground for a door) and then the head: a lintel over a flat head, or a
  band carried along an arched head with a KEYSTONE at its crown (`keystone: false` leaves it off);
- a window's SILL is a slab reaching past the architrave and standing out twice as far, so it sheds the rain
  (`sill: false` leaves it off);
- the HEAD over the architrave is a frieze and a cornice (`head: "cornice"`), and on the cornice a PEDIMENT
  (`head: "pediment"`, the default). It can be triangular at the classical 22.5° (`pitch`), segmental (an arc rising a
  quarter of its half-width), or `alternate`, the two taking turns along the row with the middle one triangular, as
  on Roman palace fronts (the row numbers each surround by how far it stands from the middle). `head: false` gives
  the architrave alone. A head that would rise past the wall's top falls back to its cornice, or to the architrave;
- `side: 1` sets it on the face's back, as with a wimperg: the court type uses this on its courtyard walls, whose
  face towards the court is their back.

It is drawn into the wall's "<name> surrounds" part, kind `moulding`, so it takes the trim material. Its slabs leave
off their backs, which lie flush on the wall. The court type takes `surround` as one spec for every storey or as a
list storey by storey. It puts the ground storey's on the outer windows, the gate and the court doors, and the upper
storeys' on both rings of windows. Melk is plain on the ground floor, has cornice heads on the two main floors and is
plain under the main cornice. Schwerin has alternating pediments on its piano nobile. Versailles has architraves and
keystones round the arched windows and cornice heads on the brick wings. Melk's palace wing has its own surrounds,
storey by storey.

## Folded pilasters, plinths that break forward, and two buildings dressed (2026-10-27)

- A shallow OUTER CORNER (a polygon's, turning less than about 46°: an octagon's, a rotunda's sixteen faces) no
  longer gets two pilasters side by side, one in from each face. It gets ONE pilaster FOLDED over the arris: each
  face draws its half, its end mitred by the tangent of half the corner's turn, so the two halves meet in one block
  (`pilasterSpots` returns `folds` beside `spots`; `pilasterMesh(..., fold, k)`). A square corner still has one
  pilaster on each face.
- A pilaster's base reaches out further than the plinth or string course it stands on, so it stood on air. The
  course now BREAKS FORWARD under every pilaster: a block from the course's foot to the pilaster's foot, as wide and
  as deep as the base (`yb`, the foot of the course under the order).
- Finishes:
  - A point inside a tall solid (the foot of a 30 m column) counts as buried all the way up, not only within 8 m.
  - A floor piece that a wall's foot crosses (some sample points under stone, some open) is halved down to 0.6 m
    even when its open points agree.
  - The pavement at a wall's foot, under a cornice reaching out over it, counts as outside when three of eight ways
    round at 46° see the sky. Before, the ground between pilasters there took the inside floor's checker.
- St Isaac's has a giant Corinthian order through its two storeys of windows. Its entablature sits at the porticoes'
  height and runs round the building, with an attic over it. The lower windows have triangular pediments, the upper
  ones cornices, and the plinth is red granite like the porticoes' columns.
- Karlskirche:
  - The church's door was on face 0, which on a sixteen-sided plan sits 22.5° off the axis, with a window on the
    axis behind the portico. It is now on the axis (face 15).
  - The side halls' doors were on faces 2 and 14, one on each side of the portico, so neither led into a hall. Their
    rectangular plans never met the church's wall either. Each hall is now a pentagon whose inner end lies on the
    church's diagonal face (faces 1 and 13, the two wall faces in one plane), with a door through both walls.
  - The church has a giant Corinthian order folded round its sixteen corners. The halls are as tall as the
    portico's entablature and continue its order out to the pavilions. Each pavilion has a Doric order round its
    arches and an Ionic one above.

## The Frauenkirche carried down to the ground (2026-10-27)

- The drum and the stone bell stood on the attic roof, a solid filling the whole square from the cornice to the
  ridge, with nothing under it inside. The drum now stands on a RING OF PIERS (`dome piers`): the drum's own sixteen
  faces carried down to the floor, with the same corners (`turn` 0 sets a pier under each corner of the drum) and
  the same thickness, arched between, up to the drum's foot.
- The attic roof is a `shell` over an open attic. Between the walls and the piers, a slab over the galleries
  (`vaults`, a `prism` on the church's inner plan) forms the attic floor. Its `well` is the piers' inner polygon,
  so from the floor the church looks up past the arches into the drum and the bell.
  - Wells take `turn` (build.js `wellPoints`), so a well can follow a polygon plan.
  - A prism passes `railing: false` through to its well's edges, so an attic floor nobody walks gets no rail round its hole.
- ROOFS ON CHAMFERED PLANS: a roof takes `chamfer`, the corners cut that far along each side in the wall plane.
  Every level of the roof becomes an octagon whose corner face comes in as far as the slopes beside it
  (build.js `chamferLevels`, with `roofMesh` drawing eight-sided rings and fans). The Frauenkirche's mansard is now
  hipped down onto its chamfers between the stair towers, where it used to overhang them as a square.
- The east front, where the choir stands against it: the middle bay is the CHOIR ARCH, the church's full-height
  opening into the apse. The flanks' windows have moved out past the apse wall, which used to cut through them.
- Finish: the piers and vaults are plain plaster, the structure, and the painted panels stay on the walls between them.

## Masonry does not stand on roofs; orders round rings; the Zwinger dressed (2026-10-27)

- A NEW CHECK, "on roof" (check.js `floating`). A wall, a ring of walls, a drum or a dome is carried down to the ground
  through walls and piers; a roof is a covering on rafters. A masonry part with most of its foot on roofs alone is
  reported. Two cases are excused:
  - a point where masonry stands within 1.5 m under the roof surface, as with a flat roof slab laid on walls,
    carrying the parapet above them;
  - a part fixed to masonry halfway up its side, as cladding is (a marble band on an octagon's wall, its foot on
    the roof against it).
  It finds the old Frauenkirche's drum. On the full set it found:
  - Milan's tiburio, standing on the nave roof. Milan now has a crossing that carries it: a DIAPHRAGM wall at each
    end of the two crossing bays, over the transverse arch and pierced by it, from the vault's springing to the
    roof's foot. The tiburio's octagon is widened so that its sides stand on the clerestory walls and its ends on
    the diaphragms, its foot at the clerestory's top (inside the roof, as a crossing tower rises through it).
- ORDERS ON RINGS (assemble.js, ring): `orders: [{ kind }]` over the ring's height. A pilaster on every pier is folded
  over the corner between two bays: each bay draws a half at either end of its face, and the neighbouring bay, the
  same bay turned, draws the other half. The entablature runs round as a course mitred into the next bays.
  `dress: "in"` puts the ring's courses and order on its INNER face, walked backwards so that what it faces is on
  its left, with the corners turning in: the court side of a curved gallery's inner wall.
- OPENINGS KNOW THE ORDER OVER THEM. The courses and orders of a wall are planned before its openings are drawn
  (`orderPlan`). Every tier an order spans gets a `top` at the entablature's foot (`withOrderTops`), and a window's
  surround or wimperg stays under it: a pediment that would rise into the architrave is left at its architrave.
- COMPONENTS DRESSED ON REQUEST:
  - An order of kind "none" is none, so a component can name its orders by parameter (`"kind": "order1"`) and stay
    plain by default.
  - `courses` and `surround` may be flags over the parameters (`"courses": "dressed"`).
  - The pavilion, gallery and curved-gallery components take `order` / `order1`, `order2` and `dressed`. The
    galleries take `head`, the wall left over their arches (1.2 by default, room for an entablature when ordered).
  - The pavilion's arches crown a fifth of each storey below its top.
- THE ZWINGER, one decision for the whole court: the galleries' arches between Doric pilasters, with an entablature
  under the terrace balustrade, the curved galleries dressed on both faces. The pavilions have Doric pilasters round
  their arcades, Corinthian above, and framed windows. This cost about 50k triangles (balusters remain the largest item).
- THE ARENA's two outer arcades take a Tuscan order (`orders: [{ kind: "tuscan" }]` on the rings), as the Colosseum's
  lowest storey does: a pilaster folded over every pier between two arches, the entablature running round over them,
  and the plinth breaking forward under each pilaster's base. 0 findings, 57.6k vertices.

## Built in order; the pedestal (2026-10-27)

- BUILT FROM THE GROUND UP (check.js `floating`, finding "before support"): the parts are raised in their build order,
  as a mason raises them, and each must be carried by what stands already, the ground or a part built before it. A
  part carried in the end, but only by a part built after it, is reported along with the part it waits for. It then
  counts as built, so nothing standing on it is reported again. On the first five buildings it found one: Florence's
  gallery between the shells, which was built before the inner dome it rests on. archcheck prints "waits for <part>".
- A NAME STANDS FOR A WORD as it does for a number (expr.js `evalValue`): a component's `"stone": "stone"` takes the
  word the building gave it ("bronze"). A marker's data is read over the parameters inside its tables too (a
  statue's `hold: { R, L }`).
- THE PEDESTAL (components/pedestal), proportioned as the classical writers have it: the BASE (a plinth and a
  moulding over it, a quarter of the height), the DIE (three fifths) and the CORNICE (a bed moulding and the slab,
  the rest). The base and the cornice stand out round the die, the cornice further. On it stands a `statue` marker:
  the carved figure (statues.js), given its kind, style, stone, scale and what it holds by parameter. Sacre-Coeur's
  saints over the porch (bronze, gothic) and the Berliner Dom's six figures (limestone) were green and grey blocks
  and columns; they stand on pedestals now.
- The full set with the new rule: 13 buildings had parts listed before what carries them. All are reordered at their
  source:
  - piles before the crannog's platform and the jetty;
  - legs before tables and benches, posts before the hitching rail;
  - floor rings before the windmill's floor discs;
  - Sultan Qaboos's platform laid first (it was added last);
  - the Pantheon's floor before its niches;
  - Versailles' stairs after the floors they start on;
  - the arena's landing walls before the landing;
  - the tents' poles before their roofs and the pavilion's valance after its roof;
  - the longhouse's walls before its vault.
- Parts named alike but for a trailing number ("upper floor 3" and "upper floor 7": one floor cut into pieces round
  its stairwells) are one element. A piece may lean on another piece of the same element wherever that piece is
  listed.

## The fortified ward: Caerphilly from the rules of defence (2026-10-27)

A `ward` part (code/js/arch/castle.js `wardDefs`; assemble.js builds what it writes, as for `court`) is a curtain round a
convex `plan`, its outer face line, `height` to the wall walk and `thickness` thick. Everything else follows from the
rules a thirteenth-century mason worked by:
- FLANKING: a tower on every corner, centred on the corner of the outer face, projects its whole radius past both
  curtains it joins, so its loops see the foot of each. A face longer than `towers.flank` (40 m, bowshot between two
  towers) gets towers between, evenly spaced.
- GATES (`gate` or `gates`: face, width, height, radius, at): a passage through the curtain between two towers that
  stand clear of it on either side. The curtain and the walk carry on over it.
- THE WALL WALK is the curtain's head behind a CRENELLATED PARAPET on its outer edge. The parapet is one wall with
  crenels cut down from its top as notches, `step` apart and `crenel` wide, the merlons wider than the crenels.
- THE TOWERS rise `over` above the walk, with a floor at the walk and every `storeyH` below it, and a deck with its own
  crenellated parapet on top. Every level is a whole number of treads (the rise is worked from the walk's height),
  so ONE NEWEL STAIR climbs from the ward to the deck past every floor, through a well in each. It stands against the
  wall a quarter turn from the door and arrives on the deck through a railed well.
- THE WALK RUNS THROUGH THE TOWERS: a doorway at its level on the face where each curtain's walk line meets the tower.
  The faces a curtain (or, above the walk, its parapet) stands against are blind.
- LOOPS look onto the field, staggered storey by storey so that no vertical line of the wall is cut all the way up.
  Every storey also has a loop on the first face clear of each curtain, the one that rakes its foot. The face onto the
  ward has the door below and windows above. A storey too low for a loop gets none.
- Curtains and parapets end inside the tower walls, square, clear of the room.
- THE TALUS: the foot of the curtain and the towers spreads in a batter (the courses' new `batter` profile, a plinth
  of one slope), at one level all round. It is a quarter of the walk's height, sloping one in three and a half. It
  throws stones dropped from the parapet out at attackers and thickens the wall where it would be mined.
- MACHICOLATIONS over every gate: the parapet over the gate is carried forward on corbels a metre apart, with holes
  between them over the passage's mouth. The build-order check caught the first draft, which built the parapet before
  its corbels.

CAERPHILLY is two wards now, CONCENTRIC: the inner ward is higher (9 m to the walk), so both lines can shoot over the
outer one at once. The inner ward has four drum towers and the twin-towered gatehouse to the front; the outer ward
(5.5 m) has a turret on every corner and gates front and back between pairs. It replaces solid columns, boxes for
parapets, and lifts onto the tower decks. 0 findings (the stairs walked foot to arrival), 24.1k vertices.

## The Egyptian temple: Dendera from the rules of the axis (2026-10-27)

Dendera was fourteen parts, thirteen of them boxes: a temple modelled as blocks with nothing to say why any block was
where it was. It is now set out by the rules the Egyptian temple is built by (code/tools/archgen/dendera.py), and the
engine has learnt the pieces those rules need:
- TWO NEW PROFILES (courses.js): the `torus`, a half round, and the `gorge`, the cavetto cornice, a hollow rising out of
  the face and sweeping forward under a fillet.
- COURSES AS A LIST: `courses: [{ y, h, out, profile }, ...]` (or `{ list, skip, clear }`) when a wall's mouldings are not
  plinth, string courses and cornice. The Egyptian wall is `crown(H)`: a BATTER from the ground leaning back 1 in 12, the
  torus over it, the gorge (a ninth of the height) on top, all sized from the wall's height. A `clear` stretch may now
  give `[x0, x1, y0, y1]` and stop only the courses in that height band. The pronaos's back face keeps its torus and gorge
  above the lower temple it stands against and loses only the batter there.
- EGYPTIAN ORDERS (assemble.js ORDERS): `hathoric` (a flat disc base, a barely tapering shaft, the goddess's four-faced
  block, the sistrum's shrine with its lip, and an abacus narrower than the shaft) and `campaniform` (a bell turned as one
  `lathe` surface, swelling slowly and then fast, with a small abacus on its broad top).
- THE HYPOSTYLE (`colonnade` with `plan: "grid"`): `count` files at `spacing`, the middle intercolumniation `nave`, `rows` at
  `rowSpacing`. Its entablature is ARCHITRAVES over the files, front to back, with `reach` [a, b] how far each runs past
  the first and last rows (to the facade's and the back wall's faces), so the roof slabs span across from beam to beam.
The temple itself:
- ONE AXIS: the pronaos (6 × 4 Hathor columns, the middle aisle 1.3 times the rest; the front row standing in the open
  facade and joined by half-height screen walls with their own gorges, the middle bay a door with a broken lintel), the
  Hall of Appearances (six campaniform columns, three store rooms either side behind partitions, each with a door), the
  Hall of Offerings, the Hall of the Ennead, and the sanctuary standing free in its corridor with the naos in it.
- FLOORS RISE AND ROOFS FALL: each hall is a list entry {depth, floor, soffit, wall}. At every door the floor steps up (a
  short flight on the lower side, a threshold through the wall at the higher level), and each roof is lower than the one
  before. Each cross wall is built up to the soffit of the hall in front of it, so that hall's slabs bear on it and the
  lower roof behind abuts it: the roof falls in steps exactly where the walls are.
- THE ROOF IS USED: a newel stair in its own walled room off the Hall of Offerings climbs through a well in that hall's
  roof and arrives on the slab. Short flights on the axis join each terrace to the next one up, and the twelve-column
  kiosk with its screens stands on the lowest terrace's south-west corner. LION SPOUTS drain every terrace through the
  side walls, at its own surface under the torus, one either side for each 12 m of its length.
0 findings, 61 parts, 6.8k vertices (it was 14 parts of boxes).

## El Castillo counted by the calendar; the corbel vault (2026-10-27)

Chichen Itza's pyramid was right in outline, but its serpent heads and roof crest were boxes and its temple was a hollow
cube. Now (code/tools/archgen/chichen_itza.py):
- THE CALENDAR decides the details. 91 steps × 4 + 1 = 365. The nine terraces, cut by the stairs, give the 18 Haab months
  on each face. Each face carries 52 recessed PANELS (the Calendar Round): 26 on each side of the stair, shared among the
  terraces in proportion to their length by largest remainder (5, 4, 4, 3, 3, 2, 2, 2, 1 from the foot), the same on
  both sides, so every face is symmetrical.
- TALUD AND TABLERO: the crepidoma's new `tablero` share makes each step a leaning talud with a vertical band over it.
  The panels are a skin laid on that band with the panels cut through it, so the core shows behind them. Each terrace
  has one skin that runs on to the corner and one that stops at it; turned round the pyramid, the four faces close the
  corners without overlapping. The skins are dressed stone and the taluds rubble, so the recesses read.
- THE FEATHERED SERPENT as two components: `serpent-head` (the skull with its plume collar, wedge-shaped jaws gaping
  over the tongue, fangs, brow plates and nose curl, all from its width) and `serpent-column` (the head on the floor,
  the body rising out of its skull as the shaft, the tail bent forward as the capital under the lintel). Only the north
  stair has heads, as at the real one, and the check moved them clear of the treads' approach. Two serpent columns
  divide the temple's north door into three.
- THE CORBEL VAULT (profiles.js `corbel`: straight soffits leaning in at `slope`, closed by a capstone `cap`, optionally
  with `steps` showing) limits a Maya room's width, so the temple is narrow rooms: a gallery round three sides with a
  door in each, the portico, and the sanctuary, whose two pillars (the middle piers of walls along the axis, the
  lintels over them) cut its vault in three. The temple's HEIGHT is worked out, not given: the springing, the widest
  span's corbel rise, the capstone. The medial moulding runs at the springing, the cornice at the roof, and the
  crest of stepped merlons along the roof's edge.
0 findings, 9.8k vertices.

## Finishes checked for patches; the Romanesque opening (2026-10-27)

**A face in one finish per cell.** `finishPieces` now reports, for every wall face (not domes or vaults, whose
inside and outside are one skin), the area each finish takes in each CELL of it: the cells are cut by the rules'
own band and region lines (`below`, `above`, `within`) and by the face's level cuts between inside and outside.
A face may change finish at those lines -- the Iznik tiles stop at 12 m and kalemisi paint goes on above -- but two
finishes in one cell are a patch. `archcheck.py finish=1 minor=0.01` lists faces whose patched share is over
`minor`. All 93 buildings pass.

**The Romanesque opening** (`surround: { style: "romanesque", orders, band, depth, shafts }`, surround.js). The
opening is not framed but recessed in ORDERS, the outer ones standing furthest out. Each order has:
- a strip of jamb;
- a NOOK SHAFT in the angle of its step: a half-round on a base, under a cushion capital;
- a band of archivolt round the head, with the shaft carried on round it as a roll.

An IMPOST runs across every order under the springing. Measures come from the opening: the step is about a ninth
of the span. The step is limited by `o.room`, the free wall each side of the opening, which `glassPanes` now
works out from the face (half the pier when a neighbour shares it). So an arcade of dressed arches shares its
piers without overlaps. Orders are dropped until the archivolt fits under the wall's top.

Used on Fisherman's Bastion (the arcades in one order, the end doors in three) and Mainz Cathedral (its
transept portals in three orders, the tower openings in one).

**Covered faces on a diagonal.** Where two parts' faces lie in one plane, `coverIndex` drops the smaller one's
share. It compares them in 2D, projected along the plane's main axis. A face at 45° is as much x as z, and
rounding sent its triangles to different axes, so St Basil's chapels, whose diagonal faces share planes
across the gaps, had triangles compared in mismatched coordinates. The wrong pieces were dropped, and holes
showed the painted inside through the brick. Each plane cluster now uses one axis.

**The Lombard band** (lombard.js), the articulation of a Romanesque wall:
- LESENES, flat pilaster strips at the face's ends and every `bay`;
- under the top, an ARCHED CORBEL TABLE: a band with small round arches hanging from it, field by field between
  the lesenes, a whole number about `arch` wide in each, every foot on a corbel.

A lesene that would cross an opening is left out, and so is an arch over an opening's head. `lombard` goes on a
tier (`{ h, openings, lombard }`: one band per storey, as Romanesque fronts have it), or on a wall or an
enclosure, where it applies to the top tier of every face. It is drawn into the openings' dressing mesh, so a
finish rule for `kind:moulding` can set it off. Mainz's articulation is now in lighter dressed sandstone.

**The rising frieze** (`frieze` on a gable roof, `gableFriezeMesh`). The same corbel table runs up both rakes
of the gable under a band that follows the slope. Each arch's crown sits under the band and its springing at
the lower of its two feet, so the row climbs in steps. It starts where the first arch clears the gable's foot
(the wall's own band lies below it), and the two rows meet at the apex. Used on Mainz's transept fronts and
towers.

`lombard` may also be a flag, or carry `on` (a flag over the params). The `basilica` component uses this: its
clerestory and aisle walls take the band when `lombard: 1`, with lesenes a bay apart, and Mainz's nave sets
it. The vaulted basilica (gothic.js) takes `lombard`/`aisleLombard` and a `surround` for its windows the same
way.

## Maria Laach: the helm, the dwarf gallery, and finishes by face (2026-10-27)

**The Rhenish helm** (`type: "helm"`, helm.js). This is the Romanesque tower roof of the Rhineland: a GABLE over
every side of the tower, and between the gables the roof's faces, each a RHOMBUS from a corner up past the two
neighbouring apexes to the point. Only the gables' `pitch` is chosen. A rhombus is flat only if the point
stands where the lines from the corners through the apexes meet, which is `g / sin²(π/n)` over the eaves for
gables `g` high on an `n`-sided tower: twice the gable on a square tower, about seven times on an octagon. The
helm takes `sides` (4), `radius` or a square's `width`, `pitch` (60) and `turn`. `frieze` adds a rising arched
frieze up every gable, as a moulding part of its own.

**Maria Laach Abbey** (code/tools/archgen/maria_laach.py) is the building that tries all of this: six towers, every
one with a helm. Its parts:
- the nave is the `basilica` component under groin vaults over oblong bays, with the Lombard band on its walls;
- the transept fronts carry rising friezes, and the arms have apsidioles;
- the westwork is a square tower over the west bay;
- two ROUND STAIR TOWERS (`round-stair-tower`, which now takes `doorW`/`archW` for narrow bays) climb from the
  aisles to the tower's floor. The number of steps is chosen so each landing faces the door into the tower;
- the PARADISE is an atrium of arcades in Romanesque orders, with lean-to roofs and a gabled west portal.

**The gallery apse** (`components/gallery-apse`) is the Rhenish apse with its DWARF GALLERY. It has:
- the half-ring wall with its windows;
- the conch, springing from the wall's inner face;
- under the eaves, a PASSAGE inside the wall's thickness, with an open arcade on the outer face and a solid
  wall behind;
- a half cone over all.

The passage's floor is not chosen. The conch's back rises inward from the springing, and the floor goes where
that back has dropped below the passage's inner edge (`spring + sqrt(cr² − rp²)`), so the walk never cuts into
the vault. The old Mainz apses opened the gallery straight through the wall into the void over the conch;
Mainz's four apses now use the component.

**`outside: true`** on a part says its faces belong to the open air, whatever the finishes' rays make of them.
The dwarf gallery's passage is open through its arcade but too narrow to see out of, and the rays called it
a room.

**Finishes by face, not by plane.** facesOf now joins flat pieces of one face that share no edge, as long as
they lie in one plane and touch. Examples are a wall's courses on either side of an opening, a tier's seam,
and the bars of a tracery. Such a face is asked once and is inside or out as a whole. The patch check (`mixed`)
is keyed by that face, and reports where each finish was first met (`at`). The plane-keyed check flagged 12
buildings, all of them coplanar faces far apart: the two ends of a vault, a stair's risers a flight apart.
With the face key, 0 are flagged.

**Bands cut where the cover is.** Where two of a face's 3m bands disagree (a wall inside under a roof and
outside above it), the face is asked again between them, halving the gap down to 20cm. The finish changes
where the roof meets the wall, not on the 3m grid. A covered FLOOR is asked at shares of its whole height up
to its cover (0.3, 0.55, 0.8 from the floor), not from 1.2m up, so a low gallery is asked through its arches.

**Hidden sides.** proudOf's `slab` takes `hide`, a list of side edges that stand against something just as
proud. The Lombard band's spandrels skip their tops (under the band) and their uprights (against the next arch
or a lesene); the lesenes skip their heads and feet; the corbels skip their tops. This cuts about 45% of a
frieze's triangles. A Romanesque head's curve is also thinned to about 12cm a segment.

**The Lombard band stops at what stands against the wall.** `lombard.clear` lists stretches of a face, each
`[from, to]` in face metres, where something stands against it, such as a stair tower or a buttress. The band
and its lesenes stop at either side, and each remaining stretch is laid out as a face of its own, with whole
fields and whole arches. Maria Laach's west bay uses this where its round stair towers meet it, so the corbel
table does not run through a stair's headroom.

**Lombard bands on rings.** A ring passes its `lombard` to each bay's face, so an apse or a round tower gets
lesenes and an arched corbel table bay by bay, as at Maria Laach's west apse.

**A crossing stage roof.** At Maria Laach the square crossing stage carries a low pyramid (pitch 30) from its
eaves to the foot of the octagonal tower. The stage's top is not left as a flat terrace that rain would stand on.

## Abutment: every vault's push is taken (2026-10-27)

An arch pushes out at its feet as well as down, so a vault needs masonry behind its springing. The new check
`abutment` (check.js, run by archcheck with the support findings) follows that push from every springing:
- a barrel's along both sides;
- a groin vault's from its four corners, out along each of its two spans, a hand to either side of the corner
  (into whatever pier is there);
- a ring vault's at the middle of its bay, out and in.

It walks the push level, a little above the springing, and also down from the springing joint at two slopes, as
the weight above turns it. Masonry (inside some part's solid) counts. Covered air is passed through: the next bay
pushes back, or it is an aisle under its roof. The walk stops at open sky. The best of the three walks must be at
least a tenth of the span. A finding is `thrust`, with the abutment found (`gap`) and what was needed (`need`).

Measured across the buildings, Romanesque and Gothic nave vaults have 0.13–0.17 of their span. The vaults a Gothic
system lays out are skipped, because gothic.js sets their flyers out from the thrust. A part built `light: true`
(poles, laths and bark: the longhouse's barrel) is skipped too, since it pushes nothing.

The check and the support check found faults in the element demos (assets/architecture/elements), which archcheck
does not cover:
- The barrel vault's walls stood off to one side and along the wrong half of its length, so one side sprang from
  air.
- The groin and rib vaults had their corners on slender columns, or on nothing. They now stand on square piers
  under their corners, each reaching past its corner.
- The cloister vault stood on the ground. It now covers a square room.
- The Byzantine exedra stood on nothing, its mouth open to the sky, so it was removed.
- The semidomes stood alone. They now open from an end wall over their arch.
- The rotunda's lantern hovered over its dome, and the minaret's upper shaft hovered over the balcony. The
  minaret's cap now sits on a cornice.

Also, a stair's arrival floor now lists its posts before its slab, the order they are raised in.

## Shikhara and samvarana: a tower made of copies of itself (2026-10-27)

A Nagara temple tower can't be modelled well from its outline. Its form comes from rules, and shikhara.js builds
it from those rules.

**The ratha plan** (`rathaPlan`): a square divided along each side into offsets.
- `rathas` 5 makes it pancharatha: karna, pratiratha, bhadra, pratiratha, karna.
- The bhadra is `bhadra` of the side wide.
- Each offset stands `step` further out toward the middle.

Every ring of the tower and of the hall roofs is this plan, scaled.

**The shikhara** (type `shikhara`: width, height, rathas, step, bhadra, top, bend, bhumis, nest, tiers, corners):
- **The body** is a stack of bhumis (storeys). Each is closed by a projecting band.
- **The rekha:** the sides bend in along a curve, 1 − (1 − top)(y/H)^bend.
- **The crown** sits on the shoulder: neck, ribbed amalaka, chandrika, amalasaraka and kalasha (crownMesh). A small
  crown is simplified.
- **The urushringas** are COPIES of the tower: smaller, with fewer rathas, set into the middle of each face, tier
  by tier. Each tier gives `{ scale, lift, out }`, where `out` is how far the copy stands out of the face (0.45
  shows a little under half of it). Copies of copies follow, as deep as `nest` allows.
- **Karna shringas** (`corners`) stand on the karnas at the heights given.

The copies are parts by tier, "shringas 1", "shringas 2" and so on, because insideOf counts crossings part by part
and would be fooled by overlapping solids inside one part.

**The samvarana** (type `samvarana`: width, length, rise, tiers, top, bells, rathas): a hall roof.
- It is a stepped pyramid of slab courses on the ratha plan, each course set back from the one below.
- A bell stands on every course, at the corners and over the bhadras (`bells: false` makes the plain phamsana of
  a porch).
- A bell-crowned finial sits on top. `length` stretches the plan for an oblong hall.

**Kandariya Mahadeva** (kandariya.py) builds its parts in the order they are raised:
- the terrace and its stairs;
- each unit's moulded plinth;
- the sanctum: a square core on the karna line, with the pratirathas and the back bhadra set against it (a wall
  0.3 m deep can't be 1.2 m thick: the inset outline would cross itself), and the cell inside;
- the balconies on the bhadras;
- the halls' parapets, pillars and beams, and the roofs on the beams;
- the tower on the sanctum's cornice.

That comes to 40k triangles, with no findings.

**Fix:** rathaPlan used to return the outline wound with the outside on the right, so every shikhara and
samvarana came out inside-out (negative volume in archcheck's mesh check). It now returns it in planPoints'
winding.

**Courses on solids.** A `box` or a `prism` now takes `courses`, as a wall or an enclosure does:
- the mouldings run round its own outline, closed and mitred at every corner, in and out;
- `clear` stops them where something stands against a face, such as a stair;
- the faces are numbered as an enclosure's are.

The Nagara plinth's mouldings are profiles in courses.js, beside the Egyptian torus and gorge:
- **khura**, the hoof: its top sloping steeply back;
- **kumbha**, the pot: a fillet, a swelling belly, a neck;
- **kalasha**, a smaller roll;
- **kapota**, the dovecote eave: its underside curling out to a drooping beak.

Kandariya's adhishthana is now ONE prism on the union of the units' outlines. Its half-width is a function of z,
because every unit is centred on the axis. The five mouldings run round all of its projections and stop at the
stair. The terrace's foot and eave are courses too. This replaced stacked boxes, whose tops counted as one big
floor (most of it buried) and so painted a strip of flagstones along each visible ledge.

**Rect face numbering.** planPoints reverses `rect` into its winding, so rect face 0 is the +z side, 1 is +x, 2 is
−z and 3 is −x.

**Roof slope mapping (finish.js).** v up a roof is the height divided by the mean sine of the roof's pitch. That
mean now covers only the faces mapped up the slope. Before, it also counted flat tops, which are mapped on the
plan. A stepped roof's course tops dragged it to its floor of 0.2, and the sloped faces' stone courses came out
squeezed by up to 3.5×.

## Lintels: a beam has a length (2026-10-27)

A flat head is one beam laid across its opening, of stone or timber, and no quarry or forest gives one longer than
a few metres. The Parthenon's architraves span 4.3 m from column to column. Wider than that, a builder turns an
arch, sets pillars in the opening, or corbels brackets out to shorten it.

**Walls and enclosures record their lintels.** Every wall and enclosure records the lintel of each flat-headed
opening as `lintels: [{ at, span, e, t }]`, in the part's frame (assemble.js lintelsOf).

**The check** (`lintels` in check.js, run by archcheck with the support findings) measures the FREE span: the
widest stretch of the beam's underside, jamb to jamb, with nothing standing under it. The underside is probed
every 10 cm, a hand under the springing, at depths from a wall's thickness outside the face to two inside. That
finds a pillar standing in the opening, a portico's column before it, or a bracket out of a jamb.

**The limit:**
- A free span over 4.5 m is a finding: `lintel`, with `gap` the free span.
- A part may say what its builders could set with `beam` (metres). Dendera's pronaos says 6.5, for the sandstone
  architraves over its processional way.
- A part built `light` (poles and laths) is skipped.

**What it found:**
- Kandariya's great hall had bare openings of 6 m and 5.6 m. Each now has two pillars standing under its lintel.
- Dendera's middle intercolumniation has 5.8 m free.
- The Greek temples' great doors are single marble lintels: the Parthenon's spans 4.8 m and Didyma's 5.5 m (on
  site 5.6 m, about seventy tonnes). temples.py gives the cella front `beam: 6`.

Over all 95 buildings, the full archcheck with the lintel check now reports 0 findings.

## Ranges along a line, tiered towers, and the first Japanese castle (2026-10-27)

Two new composite parts. Like `ward`, each writes the engine's own parts and builds them under its name
(`<part>/<sub>`), placed together.

**The range** (`range`, code/js/arch/range.js) is a building one bay deep carried along a folding line. Examples are a
covered walk on a city wall, the arcaded corridors of a bastion, a palace's long gallery, and the watari-yagura
of a Japanese castle.
- `path` is its middle line. `width` is one number, or one per segment. `height` is the height of the walk, and
  `side` says which side looks out.
- `bandPoints` mitres the band at every fold and refuses a path that folds back on itself.
- `faces` give the openings of the `out`, `in` and `end` faces, or of one face: `"out:2"`, `"end:1"`.
- `walk` lays a slab on top, just over the faces. `parapet` crenellates its edge from the corners in, with `gaps`
  where a stair or a tower arrives. A gap is given from its path segment's middle and carried across onto the
  parapet's face.
- `solid: true` builds one mass on the band instead of walls round a hollow: a breastwork or a dyke.

**A row that fits its face.** An openings spec with `every` holds as many openings as the face has room for, at
that pitch, centred, with the outermost `end` clear of the corners. One spec then serves faces of every length:
a range's folds, an irregular plan, a tower's storeys. `with` adds other openings (a door in the row) and `clear`
keeps stretches blind. A fitted opening that overlaps either is left out.

**Batter.** A prism's `batter` { out, power, steps } carries its plan out toward the foot by `out` × (depth/H)^power.
Power 1 is a straight talus. Power 2 is the Japanese fan slope (ōgi-kōbai): upright at the top, flaring at the
ground.

**Flights carried to the ground.** A flight's `ground` builds its masonry down to that height, not as a solid only
one riser deep. It is for an outside stair standing off a sloping wall.

**Lintels open to the sky.** An opening that runs to the top of a wall's topmost tier has no beam over it (a gap
in a parapet), so lintelsOf no longer records one.

**Roofs.** There are two new forms and a ring:
- `pent` is a skirt from its eave up to the wall of a smaller storey standing on it (`top: [w, l]`).
- `kara` is the cusped kara-hafu: a bell section that breaks the eave.
- curvedRoof's `ring` closes a pent round its hole, with a soffit and an inner face against the wall above.
- A pent is always curved (lo = hi = 1 by default), so `upturn` and `flare` lift its corners.

**The tiered tower** (`tiered`, code/js/arch/tiered.js) stacks storeys `{ w, l, h }`, each set in from the one below. It
is a Japanese keep, a yagura, a pagoda.
- Each storey gets plastered walls with its windows, laid out by `every` and kept above the skirt below.
- A pent skirt runs round the foot of every storey but the first. `roof: false` hides a storey's floor behind the
  roof below, as the great keep's fourth floor is hidden.
- The crowning roof is a hip-and-gable (irimoya) with its ridge along the longer side.
- Gables sit on the slopes (`gables: [{ side, kind, width, at }]`): `chidori` (a small triangular gable on the
  slope), `irimoya` (a larger one, lower down) and `kara`.
- Doors are given by side, with `at` a plain x or z. A list makes a passage through.
- Inside there is a floor on every storey. A steep flight runs up the longer side to each floor, against
  alternate walls, with the floor above open over its whole run.

**The Fisherman's Bastion** (fishermans_bastion.py) is rebuilt on its OpenStreetMap plan:
- the folded corridors as `range`s: arcaded toward the Danube, open toward the square, walked on top behind
  battlements;
- the middle parapet as `solid` ranges;
- the three-stage Schulek stair on the hill's battered wall;
- the seven towers, each on its foot;
- St Stephen's court.

**Himeji Castle** (himeji.py, himeji.json) is the great keep and the East, Inui and West small keeps. Two-storey
watari-yagura join them round their court, and all of it stands on one fan-sloped stone base 14.85 m high. The
great keep follows the Japanese Wikipedia's floors in ken, with its gables placed storey by storey: kara on the
first roof's east, kara south and great irimoya gables east and west on the second, twin gables on the third,
chidori and kara on the fourth, and kara under the crowning roof. A stone stair climbs the west face to the gate
through the western watari. Its finish (finishes/himeji.json) has white plaster, grey hongawara tiles (a new
`kawara` palette) and rough granite.

**arch_lab** takes `&finish=1` to draw a definition in its finish (finishes/<def>.json), as the game does.

**A roof along a line** (build.js bandRoofMesh; a roof part given a `path` instead of a length) puts two slopes
either side of a ridge that follows the path.
- They are mitred at every fold: a hip outside the bend, a valley inside.
- Each end is a gable or a hip (`ends`), and the eaves overhang at the sides and the ends.
- It is solid down to a flat underside. With `shell` it is a covering that thick, with its underside following
  the slopes and open gables: a corridor's roof with its rafters showing.
- A `range` takes it as `roof` { pitch, overhang, ends, shell } in place of the walk. It is one width all along.

**The finial.** A `tiered` tower's `finial` { height, radius, rings, base } sets a pagoda's sōrin on the apex of
its pyramid: a square base, the mast, the nine rings and the jewel.

**Bracket sets.** A `tiered` tower's `brackets` { use, s, every } sets a row of bracket sets under every eave,
along each side from corner to corner. The default is components/dougong, now shared with the Temple of Heaven.
They hang twice the straight slope's drop below the wall top, because a curved slope sags under its pitch line
toward the eave. usesOf now also loads the components a tiered part uses.

**The Japanese wall.** A new `timber/shinkabe` pattern draws posts standing proud of white plaster, one to a
bay, with the low nuki, the head nageshi and the plate across them. With the new `ni-red` palette the timber is a
temple's faded red ochre.

**Hōryū-ji** (horyuji.py, horyuji.json), the Western Precinct:
- the five-storeyed pagoda, `tiered`: square storeys, the fifth half the first, every eave deep, not climbed;
- the Golden Hall, two `tiered` storeys under a hip-and-gable roof;
- the Middle Gate, its passage through the two middle bays;
- each on its stone platform with a stair;
- the kairō, a roofed `range` round the court from the gate back to the gate: lattice windows outward, open to the
  court between its posts.

**Kinkaku-ji** (kinkakuji.py, kinkakuji.json), the Golden Pavilion on its island in the Mirror Pond:
- one `tiered` part of three storeys in three manners. The first (the palace manner, dark timber and white plaster)
  has no roof of its own. The second has the same plan, with the skirt roof round it. The third is the small square
  Zen hall with bell-headed windows (katōmado), under the pyramid. The phoenix is a short `finial` with no rings.
- The upper two storeys are gilt by the finish (gold leaf on their outer walls), and so are the bracket sets.
- The pond is the site's `moat`, which the game carves round the island. Its footprint (`footW` x `footD`) takes in
  the water, as Caerphilly's does. A stone bridge of five arches crosses it behind.
- A tiered storey must be tall enough for what the skirt below covers. The skirt rises up the wall above it by the
  set-in times the slope, here (13.6 - 6.5)/2 x tan 24° = 1.6 m, and tiered lifts the windows' sills over it. So the
  third storey is 4.5 m, not the 3 m of the room inside.
- The bridge component's arches are semicircles over their span. Their crown must stay under the body's `depth`,
  so a long, shallow bridge needs more arches (`n`), not fewer.

**Curved roofs rest on their walls.** A curved (jujia) slope sags below the straight line from eave to ridge. A roof
placed by that line passed over the wall line lower than the wall top, so the wall's top edge came up through it.
This was 0.38 m on a one-storey hall and 0.13 m under Himeji's skirts. Archcheck found it only on a one-storey hall,
whose walls then touched nothing ("support isolated"); on towers the skirts and floors hid it.
- A roof part now takes `rest: true`. build.js `restLift` measures the curve's sag where it crosses the wall top, and
  the roof is lifted by that much.
- `tiered` sets it on every skirt and on its top, and its windows' sills clear the lifted skirt.
- It is the curved roof's counterpart of a dome's `seat`. A straight roof needs neither: its slope is the line.

**Bracket sets and openings.** Lowered under the sag, a tiered storey's bracket sets could hang in front of its
windows. Kinkaku-ji's second storey had one bracket hanging in front of a window head. Hōryū-ji's Kondō doors were
3.6 m, under bracket seats at 3.2 m. Now:
- the windows' heads are kept under the seat (a head that is not flat, by its width more);
- a storey with no room for windows between the skirt below and the brackets is an error;
- so is a door that runs into the brackets.
Hōryū-ji's Kondō and pagoda doors and the Chūmon's were lowered to fit. Kinkaku-ji's second roof is flatter (21°, as
the real one), with smaller bracket sets.

**The beam.** A new part, `beam`, is a member swept up at its ends (build.js beamMesh):
- `length` along x, `height` deep, `depth` across;
- its soffit rises by `sori` at `reach` from the middle, as the `power` of the distance (2 by default);
- `taper` cuts the tips back underneath.
It is drawn as an elevation and carried across its depth, as the flyer is. Two beams of one `sori` and `reach` lie
exactly one on the other, whatever their lengths: a torii's shimaki and the longer kasagi on it.

**The torii** (components/torii) is a myōjin torii:
- two round pillars on stone footings, running up into the shimaki where its soffit rises over them;
- the nuki through them;
- the plaque (gaku) on its strut, which `plaque: "no"` leaves out (a part's `when`);
- the shimaki and the kasagi, `beam`s on one curve.
Its params are `span`, `height`, `r`, `over` and `sori`.

**Fushimi Inari Taisha** (fushimi_inari.py, fushimi-inari.json; built again on 2026-12-30 from its surveyed plan, OpenStreetMap, ODbL):
- the frame is the shrine's own axis (+z west, the approach; +x south); `place(east, south)` brings a surveyed point into it;
- the first and second torii, the tower gate (romon) between its corridors, the foxes (`components/inari-fox`, inari_fox.py);
- the open stage (gehaiden), eleven steps, the worship hall with its cusped porch joined to the main hall, the halls and
  small shrines beside them where they stand;
- the path of large torii behind the halls, the SENBON TORII from the fork as two tunnels along their surveyed lines
  (`climb`: whole steps shared out over the stretches; `gates`: a torii every so many metres, on the step it stands on), the okusha;
- the levels are the stairs' counted steps and an estimate of the slope between (`land`): the terrain tiles see the tree tops.
Its finish uses a new `shu-vermilion` palette: the torii and the halls' timber in shu, the kasagi capped in black.

**The site lint and moats.** worldlint's check of a building's own ground (index.html lintPlaces) skips the ring of
the site's own moat, which is water by design. Before this, Kinkaku-ji reported "ground fallen away" over 44% of
its ground: the pond inside its footprint. The check now covers only the island and the ground beyond the water.

**In the game** a new period, "Edo Japan" (assets/world/periods.json `japanese`), has Himeji, Hōryū-ji,
Kinkaku-ji and Fushimi Inari as its landmarks and minka for its town. Its people wear a new `japanese` dress style (wardrobe.json):
- men: a samurai's kosode with hakama and obi, or a commoner's short kosode and kasa;
- women: a kosode to the floor with a broad obi.

Over all 104 buildings the full archcheck reports 0 findings. The arena's upper vomitoria had a finding from
before this work: their stair feet stood on nothing, because the level passage had a ceiling and no floor. The
passage now has its own floor.

## The Matthias Church at the bastion, the Kremlin at St Basil's (2026-10-28)

Two landmarks stood alone where the real ones stand in an ensemble. The Fisherman's Bastion is a lookout in front of
the Matthias Church; St Basil's is one end of Red Square, with the Kremlin wall along its west side. Each now has its
neighbours, on the real plan (OpenStreetMap).

**The Matthias Church** (fishermans_bastion.py) stands on the hill behind the bastion, along its own axis (21.3°
north of east):
- a Gothic hall church (`basilica` with `hall`) of seven bays, its five-sided apse toward the bastion;
- side chapels between the buttresses, under lean-to roofs;
- the west front with its portal and traceried window, its gable;
- the Matthias tower at the south-west: two `gothic-tower-stage`s, a `gothic-octagon-stage` and a ribbed
  `gothic-spire`, 80 m over the square;
- the lower Béla tower at the north-west.
The roofs are in Zsolnay's glazed diamonds (`roofs/glazed diamonds`, palette `zsolnay`) and the windows in stained
glass. The **Holy Trinity Column** stands in the square west of the church: its steps, pedestal, shaft and clouds,
the gilt Trinity on top and three saints round the pedestal (statue markers). The hill's outline was carried west
to hold both.

**Long triangles in the solid index (solid.js).** The index skips a triangle that covers more than 4000 cells,
because filing it in every cell is too slow. Those vast triangles were then left out of every cell lookup, so a
height query over the hill's broad top found nothing: the Trinity Column "floated" and a stair had "no floor". The
index now keeps each vast triangle with its cell box, and a lookup adds those whose box holds the cell.

**Forked merlons** (components/crenellation). `merlon` names the merlons' heads:
- "stepped" (the default: the Omani and Persian kind);
- "square";
- "forked": the swallowtail. A V `fork` deep is cut into each head, and the two horns are half-width prisms whose
  tops slope (a prism's `slope`) from the V's bottom up to the merlon's full height. This is the Ghibelline merlon
  of Verona and Milan, and the Kremlin's.
The body of a forked merlon is its own part, so that each kind is chosen by `when`. Every existing caller keeps its
merlons.

**Two new components** for a fortress:
- **curtain-wall**: a stretch of wall `L` long, `T` thick and `H` high to its walk. The battlements (any
  `crenellation`) run along its outer edge (+z) and a low parapet along its inner edge. One is set between each pair
  of towers, from the face of one to the face of the next.
- **kremlin-tower**: a tower of the Moscow Kremlin. It has a square body with a loop high in each face (`gate`
  "yes": an arched passage through faces 0 and 2 instead), the corbel band, the forked battlements round a deck, the
  square tier (chetverik) with an arched window in each face, the open octagon (vosmerik) and the tent. Leave out
  the tier or the octagon for a lower tower, with `ch` or `oH` set to 0 so that what is above comes down.

**Red Square** (st_basil.py), on its OSM plan in metres from the cathedral's middle:
- The Kremlin wall runs from the Konstantino-Eleninskaya tower, past the Nabatnaya, to the Spasskaya and on
  north-west to the Senate tower. It is 11 m to the walk and 4.5 m thick, behind forked merlons.
- The Tsarskaya is the `kremlin-tower`'s tier and tent alone: a pavilion of four arches on the wall's walk.
- The Spasskaya is two gate bodies, the tower and its barbican, the passage straight through both. On the tower
  stand Galloway's tiers of 1625 (two `gothic-tower-stage`s with white-stone corner pinnacles), the open octagon and
  the tent, its ruby star at 71 m.
- Lenin's mausoleum is red granite in steps up to a colonnade, with tribunes either side, square to the wall before
  the Senate tower.
- The Lobnoye Mesto is the round stone tribune before the cathedral, with its stair.
The cathedral itself was turned to its real orientation: its stair up from the square on the north, its belfry
against the gallery on the east (it was on the south-west).

**Rules name a tail of a nested part** (finish.js partNames). A part inside a component inside a component is called
"nabatnaya tower/tent/spire". A rule could name only all of that, its last name ("spire") or its first ("nabatnaya
tower"). Now every tail is a name too, longest first: "tent/spire" is the spire of every Kremlin tower's tent. The
check that keeps a component's name from painting its windows now compares that name instead of a list position.

Over all 104 buildings the full archcheck (meshes and finishes) reports 0 findings. worldlint finds nothing on the
bastion's or St Basil's own ground; the few problems on some seeds are village buildings by the river, and the old
St Basil's had them too.

## Polygonal tiered towers, the Summer Palace and the Sheikh Zayed Grand Mosque (2026-10-28)

**A tiered tower on an n-gon** (tiered.js `sides`). With `sides` n, a storey is `{ r, h }`: a regular n-gon `r` to
its outer corners, with a face on each axis's side (planPoints' `sides` plan). A tower is built as before (storeys
set in one above another, bracket sets, floors with steep stairs inside, a finial), but its roofs are different:
- every skirt and the top is a `dome` of n faces on the jujia section. `roof` { lo, hi, overhang, t } gives the
  slopes at the eave and at the crown, the eave's reach square to the faces and the thickness; `top` overrides any
  of them;
- each roof is `seat`ed on the wall it covers, with its soffit on the wall head (assemble.js seatLift). A skirt is
  cut by an `oculus` where the storey above rises through it;
- the windows' sills clear the skirt below. The bracket sets run along every face, set low enough that their outer
  tips stay under the slope;
- a door's `side` is the face toward it, found from the plan's own edges;
- there are no gables.

A seated dome is placed at 0. seatLift measures the wall's head from the wall's own placement and lifts the dome
from its own, so a dome placed at the wall's foot would be lifted by the wall's height twice. The first skirt, on
a wall standing at 0, looked right; the second floated 7.5 m in the air.

**The Summer Palace** (summer_palace.py) is the axis of Longevity Hill. The plan is OpenStreetMap's, its axis (four
degrees off north) turned to north, with the Foxiang Ge at the origin:
- On the lakeshore: the Yunhui Yuyu pailou (four columns, the beams, three roofs, the middle one raised), a stretch
  of the Long Corridor (a roofed `range`, open between its posts on both sides), the embankment and the lake.
- Up the hill: the Paiyun Gate and the Second Gate, then the Paiyun Dian between its ear halls and side halls, then
  the Dehui Hall. All are `chinese-hall`s.
- The hill is its terraces, at 3, 7, 12, 31 and 50 m, with flights between them: on the axis, either side past the
  Paiyun Dian, and up the sides of the tower's terrace and on along the summit's.
- The Foxiang Ge stands on its octagonal plinth: four storeys, three skirts and the top (the real tower's four
  eaves), bracket sets on every face, floors and stairs inside, the gilt jewel 36 m over its terrace.
- On the summit: the Sea of Wisdom behind its glazed pailou.

**The Sheikh Zayed Grand Mosque** (sheikh_zayed.py) is on its OSM plan too, the axis (twelve degrees off west)
turned to east-west, with the prayer hall toward the qibla in the west:
- The sahn is 110 × 150 m between the riwaq's piers. A `riwaq` of small domes closes it on three sides. Its rows'
  bay counts are odd, since `domed-arcade` puts its gate in the middle bay.
- The prayer hall stands behind a portico (an `arcade-walk`). It has walls, flat roofs on a grid of columns, and
  three crossings cut through the roofs: piers, round arches, pendentives, and tympana closing the arches over the
  roofs. Each crossing carries a `drum-dome` on the onion section with bulge 1.08, the slight swell of the real
  domes: the main dome, 32.8 m across and 85 m to its finial, and the two 65 m domes.
- Small onion domes stand over the hall's entrance and in rows on its roofs. Counted with the riwaq's, the main
  entrance's and the great three, there are 79, close to the real 82.
- On the east: the entrance hall, its dome, and a `portal` deep enough for its iwan.
- Four `omani-minaret`s, 107 m, stand on the court's corners. Reflecting pools run outside the riwaq. A platform
  carries it all, with flights on three sides.
- The finish is white marble, a floral inlay in the sahn and at the walls' feet, gold leaf on every finial, and the
  hall's carpet in three pieces (one under each great dome). The lab's headless render draws carpets black, the
  Sultan Qaboos's included.

Over all 106 buildings the full archcheck (meshes and finishes) reports 0 findings: the square tiered towers
(Himeji, Horyu-ji, Kinkaku-ji, Fushimi Inari) are unchanged by the polygonal mode. worldlint finds nothing on either
new landmark's ground. The only problems it reports are village buildings by the river, the same as on other seeds.

## Borobudur and Angkor Wat (2026-10-28)

Both are new buildings made only from existing parts. Both are on their OSM plans, made symmetric, and both join
the Medieval India period's landmarks, the Indianized temples of Java and Cambodia beside Kandariya Mahadeva.

**Borobudur** (borobudur.py) is the foot, five square terraces, three round ones and the great stupa:
- Each square terrace is a `prism` from the ground up, its outline written as a profile from the axis to the corner:
  the stair projection, the redents, the corner. The survey's outlines give the steps. The overlaps are one stone.
- The stairs climb straight up the four axes, each flight cut into the terrace it climbs: a notch in that
  terrace's outline as deep as the flight is long, the flight standing in it. They are `steep` (28 cm on 22 cm), as
  on site. archcheck's approach rule wants a strip as deep as the flight is wide before each flight's foot. Between
  one flight's head and the next one's foot there must be a gallery's width, so the stair projections stand a
  metre or two further out than the survey's.
- The four galleries are walled in by balustrades: `enclosure`s on the terrace's own edge (their walls inward from
  it), the outline without its notch, broken over the stair. Each has a niche every 2.6 m, its openings written per
  face from the outline's own edges. A small stupa (cushion, bell, spire) stands over every niche, 392 in all. A
  seated Buddha (a `statue`, limestone) sits in each of the first balustrade's 32 niches on the stair projections --
  cross-legged, in its side's gesture as on site (`MUDRAS`: the east calling the earth to witness, the south granting
  a boon, the west in meditation, the north fearless; statuary.json's `lotus` poses).
- On the round terraces stand 72 perforated stupas in rings of 32, 24 and 16, set so that the stairs come up between
  two. Each is a lotus cushion, a `dome` on the bell section (the skirt flaring to the cushion, a level crown) with
  the jali lattice on it, the harmika (square on the first two rings, octagonal on the last) and the spire, each one
  `atop` the last. The great stupa is the same on its own cushion, 8.4 m in radius, the spire's tip 41 m up.
- The finish is grey andesite (the trachyte palette) throughout.

**Angkor Wat** (angkor_wat.py) faces west, the central tower at the origin:
- Before it: a stretch of the causeway with its naga balustrades, the stairs down to the two reflecting ponds, and
  the cruciform Terrace of Honour with the naga on its edges (an `enclosure` on the cross's outline, broken where the
  causeway and the stairs come in).
- The three enclosures stand at 3, 9.5 and 22.5 m: the outer terrace, the second platform and the bakan, the
  last two with battered sides.
- The galleries are roofed `range`s, each an open path from its west gopura round to it again. Their faces open as
  each side does: a colonnade out and windows in on the outer gallery, windows both sides on the second, balustered
  windows on the bakan's. Each has a door wherever another gallery meets or crosses it, an `every` row `with` the
  door.
- The pavilions are `enclosure`s with their doors where a gallery passes through: the gopuras on every axis and the
  pavilions on every corner. Those under a tower carry a flat slab or a cornice, the rest a hip roof.
- The cruciform cloister is three galleries along the axis and one across, pillared on both sides. The kerbs of
  basins stand in its four courts. Its two libraries, and the two in the second court, are each a plinth with a
  stair at each end, a hall and a steep gable.
- The stairs: ordinary flights up to the outer terrace, `steep` ones up to the second platform, and on the bakan,
  44 risers on four axes. The bakan's square gallery and the cross of galleries meet under the sanctuary.
- The five towers are `shikhara`s without the Nagara crown: five rathas, five banded storeys, bending in on the
  rekha to a fifth of their width. Small spires on the corners at four heights stand for the antefixes. Each tower
  has an onion `dome` `atop` it as the lotus bud. The central tower is 15 m across and its bud's tip 65 m up; the
  corner towers reach about 52 m, the second gallery's 28 m. The west gopura's three towers are truncated, with no bud.
- The finish is grey sandstone, the roofs cut as tiles, the platforms' sides and the paving in a darker stone, and
  the ponds' water.
- Checked: archcheck finds nothing on either; over all 108 buildings the full archcheck (meshes and finishes)
  reports 0 findings, and worldlint none on either landmark's ground.

**The Imam Mosque** (imam_mosque.py), Isfahan, on its OSM plan with the qibla axis turned to run west, the dome's
axis at the origin:
- The court (56 x 75m, its pool in the middle) is closed by four `range`s, 8m deep and 13m high, their court faces
  two tiers of pointed niches (fitted rows). Each range is an L round a corner, broken where an iwan stands: the
  iwans are `portal`s set flush with the court's face, their depth the range's, so the court is one plane of niches
  and pishtaqs. `side_away` picks each range's `side` so that `in` is the court's face whichever way its path runs.
- The qibla iwan's pishtaq (30m) stands before the sanctuary, a hall 38 x 91m under flat roofs. The dome chamber in
  it is a crossing as Sheikh Zayed's are -- four piers, semicircular arches (a pointed one would rise past the
  pendentives' top), pendentives, tympana closing the arches over the roofs -- under a `drum-dome` on the onion section
  (bulge 1.06, neck .32): 52m to its crown. The two qibla minarets (`minaret`, one balcony and its kiosk) stand on
  the sanctuary's roof beside the pishtaq.
- Behind the side iwans the winter halls, under low pointed domes of bare brick; either side of the sanctuary a
  madrasa, a `range` round its court with a gap on the east, through to the winter hall's door.
- The entrance is turned to the square (the portal faces north in the world, 33 degrees off the court's axis): the
  portal, the square vestibule behind it and its dome, all at that yaw, the vestibule's back door looking at the
  east iwan's across a few metres of open ground; the two entrance minarets behind the portal's corners.
- Everything stands on a platform one riser high (15cm): the main block in tiles, and a quad under the entrance
  band, cut to meet it at x 91, so the two never overlap.
- The finish: the rumi arabesque in cream and turquoise on cobalt (palette `isfahan`) on every face of the court,
  the iwans' half domes and the entrance portal (one `within` box over the court and the iwans' depth); the onions
  turquoise with yellow arabesques (`isfahan-dome`); girih on cobalt (`isfahan-girih`) on the drums, the minarets and
  in the domes; prayer carpets in the sanctuary and winter halls, the court flagged, the roofs and every outer wall in
  buff brick.
- Checked: archcheck (meshes and finishes) finds nothing.

## Interiors: inside and out without rays (2026-10-28)

The finish used to MEASURE each face's side: rays to the sky and into the air before it, bands of 3m, a 2m
grid on the floors. That took most of the finishing time and failed wherever a ray slipped through a crack or a
column hid a wall. Now the building SAYS where its inside is. docs/patterns.md has the rules; in short:

- An INTERIOR is a volume of air on the plan, a polygon with holes from `y0` to `y1`. It is a marker part
  (`role: "interior"`), so a component that has one has it in every copy, and nothing is stored per face.
- Interiors come from three places:
  - the `interior` flag on plan parts (`true`, or a height), on by default for `range` and `tiered` storeys;
  - the `interior` part type (`plan` or `radius`/`sides`, `arc`, `hole`, `of`);
  - the engines: `basilica` and `gothic` give their aisles, nave and transept, `court` the ring of wings round
    the court.
- `inside` / `outside` on a part still overrides; buttresses, flyers and pinnacles are always outside.
- A face is in when the point 30cm before it lies in an interior. A dome's skin turned toward its axis is
  inside, a vault's down-turned face too, a roof's upper slopes outside. Pieces are cut first on the
  interiors' planes, so a tower's face changes along a level line at the church roof.
- An interior runs on the walls' MIDDLE line, so a window's reveal is split at mid-wall: outer half the facade's,
  inner half the room's. It stops at the vault's springing or under the roof. Where a tower rises beside a sloped
  roof, it stops at the eave.
- Open porticoes, loggias and colonnades get none:
  - Horyuji's kairo and the Long Corridor (`interior: false`);
  - an `arcade-walk` without its own back wall;
  - a `gallery` or `curved-gallery` with sill 0 (the `hall` param);
  - the Tsarskaya (`tierIn` 0).

Every landmark and the village buildings were given their interiors. Compared with the rays, 8.2% of the surface area
across the 92 finished buildings now takes another rule. The largest changes, read cell by cell, are mostly the
rays' mistakes put right:
- Cologne's tower halls and crossing vault are in;
- the Hagia Sophia's ground storey is revetment;
- the Blue Mosque's crossing piers are tiled;
- a pier's or an opening's two halves no longer differ by chance.

The rest is hidden: roof undersides, vault backs, a platform's underside. Finishing all 92 buildings took
154s and now takes 27.5s. Rays survive only in check.js, for stairs and support (solid.js `rayIndex`). The full
archcheck (meshes and finishes) reports 0 findings over 108 buildings.

Left open:
- Himeji: a skirt roof runs on inside the storey above (tiered.js).
- The Frauenkirche: the mansard roof crosses the drum, because roofs have no `well`.
- El Pilar: the finish rule `portal` does not reach the names `portal 1/...`.
- The Temple of Heaven and St Paul's: their compass panels at `at: [0, 0]` cover nothing.

## The Acropolis: a site of buildings, painted (2026-10-30)

The Parthenon, the Hephaestus and four new buildings are painted as the reconstructions show them (Brinkmann and
Koch-Brinkmann, the Acropolis Museum). The stone is left its own on the columns and walls. The colour is in the
entablature, the pediments, the ceilings and the statues.

**Temples** (code/tools/archgen/temples.py `temple`):
- A gable roof's `rake` (assemble.js, lombard.js `rakeCorniceMesh`): the raking cornice up both slopes, the pediment's
  frame. It is a moulding of its own, "<roof> rake", so a finish paints it apart from the tympanum ("roof", surface wall).
- The acroteria are `type: item` parts of items/ornaments/acroterion: a palmette over two volutes on a calyx,
  painted. They are `solid: false`.
- `porches` (False: no pronaos or opisthodomos, as on the Nike temple).
- `inner`: a two-storey colonnade inside the cella. It runs down both sides and across the back: "inner colonnade",
  "inner colonnade back", "... upper", "... upper back", each with its entablature. A "cross wall" closes the naos off
  from the back room. The Parthenon's has 9 a side and 5 across, 5.6 + 3.5 m. Athena Parthenos now stands at z -1.5,
  with the colonnade behind her.

**Statues** take `stone: "painted"` (dyed drapery, a man's skin sunburnt and a woman's pale, the hair and eyes their own)
or `"chryselephantine"` (ivory flesh, gold hair and robe). See people/statuary.json `paint` and statues.js. The pediments'
figures, the korai and the cult statues are painted. Athena Parthenos is gold and ivory.

**The buildings** (code/tools/archgen/acropolis.py):
- **The Erechtheion.** An Ionic east porch of six columns and the cella with its doors and windows. The west wall has
  four engaged columns. The north porch is taller, with a coffered ceiling under its own gable. On the
  south are the six korai on their podium, painted, in contrapposto, the capitals on their heads carrying the flat roof.
  Inside stands the olivewood Athena Polias. The frieze is dark Eleusinian stone.
- **The Propylaia.** Two Doric hexastyle porticoes, the gate wall with five doors, and the Ionic hall between them.
  The north wing holds the Pinakotheke, its walls plastered red. The south wing is a shallower hall.
- **Athena Nike.** An amphiprostyle Ionic temple, four columns at each end and no inner porches. The cult statue holds
  a pomegranate.
- **The Acropolis.** The rock: a 24-point outline raised 14 m as a battered prism. On its edges stand the circuit wall
  and the Nike bastion's parapet, open at the stair. The buildings are `component`s:
  - the Parthenon;
  - the Erechtheion;
  - the Propylaia;
  - Athena Nike.

  Also on the rock: the old temple's foundations, the great altar, and the bronze Athena Promachos (scale 5) on her
  base, facing the gate. A ramp of steps climbs the west slope to the Propylaia.

**A component's own finish** (code/js/arch/finish.js `withUses`, docs/patterns.md): the site's finish says `{use: "parthenon",
in: "parthenon"}`. That expands to the Parthenon's own rules, matched only inside that component ("parthenon/..."), with
their heights and plan places moved by the placement and its stone last. So each building is painted once, and the
site follows it. architecture.js expands the catalogue's finishes at load, and archMesh expands any finish passed to it
(the viewer passes the raw one).

The Hephaestus was repainted the same way: blue triglyphs, red metopes, a meander on the cornice and the abaci, blue
tympana.

The whole site is a game landmark (`LANDMARKS`, the Greek period's menu). It holds its own Parthenon, so `LANDMARK_HOLDS`
keeps the two out of one world.

Left open:
- The Erechtheion's north porch is one level. The real one stands about 3 m lower, on the rock's lower terrace.
- The Propylaia's wings are simplified, and the eastern halls Mnesikles planned (never built) are left out.

## Landmarks against the originals: kinds of pinnacle, open spires, fronts of their own (2026-11-01)

Every landmark was rendered and compared with the real building. The worst were the ones whose parts could only say one thing: one
pinnacle for a whole skyline, one window for a whole tower, one front for every Gothic church. So the abstractions changed first.

**`pinnacle` (code/js/arch/pinnacle.js).** One part per kind: `w` `h` `s`, `sides` (4 or 8), `gablets`, `crockets`, `figure`, `attendants`, and
`pair` { d, axis, scale } for a mass carrying two. A `basilica` takes `pinnacleKinds` (sizes in shaft widths), given out by turns along the
church; with none it keeps the old plain shaft and spire. Transept pinnacles are not converted yet.

**`cresting`.** An openwork parapet along a raking `run` in the part's plane, with a spirelet every `every` posts.

**`screen`.** A stone outline of any shape, its face at z 0 and `t` behind, as a wall stands on its line: a gable that is not one pitch, a
tondo, a relief plaque. Set a plaque's back exactly on the wall's face. Where two copies of a wall part overlap at a corner, a point
inside both counts as inside neither, and support reports it floating.

**`open-spire`.** A net of ribs, rings and tracery lozenges with the sky through it: `R` `rise`, `sides`, `rows`, `rib`, `bar`, `topR`, `crockets`,
`finial`. It is a shell, so give it a core or a stair to stand round if something rides on top.

**`gothic()` takes `front`** (code/tools/archgen/notre_dame.py): tier heights, portals, what stands in the middle tier of the wall and of the towers,
open galleries, belfry lights, `towerOut` (towers standing out past the aisle walls), stepped buttresses, string courses, a gable. A church
without it keeps the old front.

**The lab.** `arch_lab.html?still=1` draws a few frames and hides its panels (they had been darkening whatever stood behind them in shots, which looks
exactly like a dark lantern). Scripts get `__view`, `__bbox`, `__parts`, `__ready`.

What changed, building by building:

- **Milan.** 14 bays and 158 m, not 10. Five aisles in three levels, transept aisles, the sacristies, a five-faced apse. The front is the
  real broken gable between six buttresses, with three kinds of pinnacle, the doubled ones doubled, lace, statues under canopies, and
  Pellegrini's pedimented portals and windows under pointed ones. The tiburio has its open spire round a core and the gold Madonnina.
- **Florence.** The campanile is five different zones on the true 14.45 m square, not five equal storeys: hexagons under lozenges, sixteen niches
  with statues, two storeys of paired two-light windows, the great three-light one, a cornice on corbels, octagonal corner buttresses. It stands 6 m off
  the aisle wall, level with the front (it was 13 m off). The front has four piers with tabernacles, raking wings, the apostles' row, the gable's
  lace and tondo. The lantern is 13 m of octagon under a tall cone, with a cross on the ball.
- **Notre-Dame.** Broad portals, the rose tier with paired windows, the gallery running across towers and wall alike, stepped buttresses, string
  courses, wider towers. The flèche is now taller than the towers. It was shorter.
- **Cologne.** The front is 60 m wide on towers 19.5 m square (it was 44 m on 14.4), with a great window where it had a rose, tiers of tall lights, a
  gable and open spires.
- **Ulm.** The west spire is open round its stair. The east spires are still solid. Its nave is the older `basilica.json` component, not the `basilica` part, so `pinnacleKinds` does not reach it: its flank pinnacles are still one kind. (Both done: see "Closer looks" below.)
- **Stephansdom.** Two kinds of pinnacle.
- **Sacre-Coeur.** The dome is the tall egg on a colonnaded drum, the rose is glazed, and the campanile has stages: shaft, open belfry, corner
  buttresses and pinnacles, an arcaded head, a small dome.

Triangles: Milan 73.8k to 139k (+88%, a good part of it the true length), Florence 58.5k to 76.5k (+31%), Notre-Dame 78k to 82k, Cologne 98k to 115.5k
(+18%), Ulm 75.6k to 78.8k, Stephansdom 54.2k to 56.9k, Sacre-Coeur 20.3k to 28.9k (+43%).

Left open:
- Florence's body is 48 m wide against the real 43, and its finish has rules tied to coordinates, so narrowing it means redoing those. The
  Baptistery is not there; it would be a new building.
- Milan's transept aisles stand at the outer aisles' height (the real ones are higher), and its front has a fraction of the real ornament.
- Notre-Dame's side portals have no door leaves. The Gallery of Kings was raised to 20.3 m, but no statues showed in the lab's renders, and why has not been looked into. (Both done: see "Closer looks" below.)
- Schwerin is still a symmetrical pentagon, where the real castle is irregular with a crowd of turrets. It needs its own rebuild. (Rebuilt: see "Closer looks" below.)
- Baked data under `local/dist/app/` and any pregenerated worlds may need regenerating to pick up the new sizes. Neither was checked, and neither was the game itself: all of this was seen in the lab.


## Four more landmarks: Forbidden City, St Mark's, Dome of the Rock, Eiffel Tower (2026-11-02)

Each has a generator in `tools/archgen/`, a JSON in `assets/architecture/`, a finish, an entry in its period's landmarks and one in `LANDMARKS`. Sizes are the
published ones (Wikipedia's pages for each, and the figures their generators' headers name); no plan came from OSM this time, so positions are worked from sizes, not traced.

New parts (code/js/arch/truss.js, code/js/arch/assemble.js, code/js/arch/build.js):

**`bars`.** Square tubes between points: `lines` [[x0, y0, z0, x1, y1, z1], ...] or `paths` of points (`closed`), `w`, `h`, `caps`. A shell, kind "iron" unless the part says
otherwise. At 12 triangles a bar (8 with `caps: false`) it is the cheap way to draw anything thin: rails, a cross, a balustrade's posts, dragon spouts, a horse.

**`truss`.** A lattice between cross sections: `stations` (each a list of corners [x, y, z]), `chord`, `strut`, `brace` widths (or [first, last], tapered by height), `bracing` ("x", "n",
"none"), `faces`, `open`. Real tubes with the sky between them, so openwork needs no alpha. The Eiffel Tower's legs are one truss turned four times.

**`hips` on a Chinese roof.** `{ w, h, beasts, beast }`: a raised bar up each corner of the slopes, following their curve (curvedRoof now records `m.corners`), and the row of
beasts on its foot. It comes out as its own part, "<roof> hips", so a finish can name it.

| building | triangles | what was used |
|---|---|---|
| Forbidden City | 84.6k | terrace 8.13 m in three tiers, I-shaped, 130 x 232 m; hall on the published bays, 59.6 x 33.3 m on its columns, 27.5 m to the chiwen over the terrace, 35.7 m over the court |
| St Mark's | 39.9k | 76.5 m long, 62.6 m across the transept, front 51.8 m, cross 44.5 m (real 43); Campanile shaft 12 m square, spire 96.4 m plus its angel |
| Dome of the Rock | 18.3k | octagon side 20.6 m, walls 11.6 m, dome 20.4 m inside, crown 34.9 m over the floor |
| Eiffel Tower | 63.4k | the published half-widths by height, floors 57.6, 115.7 and 276 m, 300 m plus the mast to 330 |

Left open:
- Forbidden City: the court and its Gate of Supreme Harmony are left out (only the axial way runs on), so the terrace stands in open country. The Baohe Dian is single-eaved where the
  real one is double. Posts stand every 3.3 m against the real 1.7 or so, and a spout under each makes 732 against the real 1,142. The dragons on the gilded columns are plain gilding.
- St Mark's: the column clusters are far fewer than the real 500, in flat colours; no Treasury, Porta della Carta or Piazza arcades; the north and south sides have only a short run of the
  crown. The mosaics are the library's own pictures, not the real scenes. The horses are bars, readable at a distance only. The Campanile's place is estimated, not surveyed.
- Dome of the Rock: the tile is the library's pattern in a blue palette, not Suleiman's designs, and the platform is a clean plain tiled block, without the Haram's real shape.
- Eiffel Tower: no stairs or lifts to walk; the floors cannot be reached on foot. Its first-floor buildings are simple boxes.
- `local/pregen/` was not rerun: until it is, these four are built at startup rather than read from the cache.

## Four landmarks for periods that had none: Pont du Gard, Abu Simbel, Tikal, Pisa (2026-11-02)

Generators in `tools/archgen/` (`pont_du_gard.py`, `abu_simbel.py`, `tikal.py`, `pisa.py`), each writing its building and its finish. All four are in
their period's `landmarks` (roman, egyptian, maya, medieval), with `?monument=pontdugard|abusimbel|tikal|pisa`.

New parts, all generic:

- **`lean` and `stretch` on any part** (`code/js/arch/assemble.js leaned`). `lean { deg, toward: [dx, dz], at: [x, y, z], shift: [x, y, z] }` tips the part's built
  geometry about `at`, then moves it by `shift`; `stretch: [sx, sy, sz]` scales it. Either one bakes the part to a single instance at the origin, its
  triangles already in place, so walls, floors and the support check read the leaning surfaces. It drops `face`, `count`, `bayWidth`, `lintels` and
  `edges`, so the finish can't address a leaned part's bays. Pisa's tower is all `lean`, one angle a storey; the Duomo's oval dome is a `stretch`.
- **A filled moat: `site.moat.pool: true`** (`ground.js`, `index.html`). The rectangle `hw` x `hd` itself is the water, not a ring round an island; `w` is
  ignored, and the bed slopes down over its first 2.5m. The map and the lint follow. It is not a river: the Pont du Gard's Gardon is a rectangle of
  water that stops at its ends.
- **A statue's `broken: true`** (`statues.js`): everything from the chest up isn't carved and it has no face.
- **Pose `colossus`** (positions.json, statuary.json), an Egyptian king enthroned. **Garments** `clothes/pharaoh-crown` (nemes as a cap, double crown,
  cobra, false beard) and `clothes/falcon-head` (head, beak, sun disc). Palette **`nubian sandstone`**, warmer than `sandstone`.

What each is built from:

- **Pont du Gard.** Real counts and lengths: 48.8m high; 6 arches, 142m, 6m thick, 22m high; 11 arches, 242m, 4m, 20m; 35 arches, 275m, 3m, 7m; a
  1.2 x 1.8m channel. Bosses are one box through each pier, proud on both faces. Beds of rock climb both banks, with `steep` flights up the east one to
  the conduit's roof, which is walked. Arch spans are estimates. No 1743 road bridge (the period is Roman) and no curve in the conduit.
- **Abu Simbel.** The front 38 x 33m with torus, cornice and 22 baboons; four colossi about 20m to the crown (scale 12.5) on rock thrones, the one left
  of the door `broken` with its pieces at its feet; Ra-Horakhty in the niche. Rooms on one axis: hypostyle with eight Osirid figures (hall 18 x 16.7m),
  second hall with four pillars, vestibule, sanctuary with four seated gods. The statues are `sandstone` in `STONES`.
- **Tikal Temple I.** 47m (the sources disagree, 47 to 55), nine terraces with recessed corners and aprons, 102 steep steps, three corbelled rooms one
  behind another, a three-stage comb with the seated king. The foot (36 x 34m), terrace heights and comb sizes are estimates from the proportions.
- **Pisa.** Tower: 15.48m across, well 7.37m, 55.8m on its axis, 3.97 degrees average with the top 3.87m out and the lean easing storey by storey (the
  curve is real, the per-storey angles are chosen to reach that offset); ground storey of 15 blind arches, six galleries of 30, belfry of 12 (belfry
  sizes unsourced). Duomo: about 100m long, front 35.4 x 34.2m, transept about 72m, four loggia tiers, three doors. It reads as three aisles, not five.

Triangles (`test/archcheck.py`, statues not included): Pont du Gard 5,936, Abu Simbel 2,326, Tikal 6,858, Pisa 88,637 (tower alone about 44k).

Left open:

- The colossi are the people engine's figure: mannequin limbs, a bare body with no kilt (a garment showed a saucer at the waist), and a generic face
  with its hair and beard under the crown, not Ramesses'. Close to, this is the building's weakest point.
- Abu Simbel's hill is a faceted symmetrical bun, where the real one is an irregular cliff. The Pont du Gard's banks are stepped, not natural slopes.
- Pisa's tower has no spiral stair: its galleries and top are floors no one can reach. No bells, and no statue on the Duomo's gable. Its piers are square
  where the real ones are columns.
- `archcheck`'s support test doesn't count a touch against a wall's +z face (a boss, a lintel set on it was reported floating; the -z face wasn't). Worked
  round by running those parts through the wall; the cause wasn't looked into.

## Closer looks: Schwerin, Notre-Dame's kings, Kinkaku-ji's pond and others against photographs (2026-11-02)

Each building here was rendered in close views (`arch_lab.html`, not the low-res surveys) and laid beside photographs from its Wikipedia page, and for Schwerin the
OpenStreetMap plan. Proportions marked "read off a photograph" are that, not survey figures.

- **Schwerin** (`schwerin.py`, rewritten). On OSM's plan (relation 20744): one seven-sided `court` with a depth per wing, the town front toward -z. Wings of
  differing storeys and roofs, the town towers, the great tower, the gilded dome, the copper dome and the slender turrets (`components/stage-tower`), the portal block with
  its niches, the loggia, the chapel's Gothic choir, chimneys, the forecourt, the bridge. Town-front heights read off a photograph, scaled by the towers' spacing.
- **Notre-Dame.** The kings did not show because a `statue` marker has no geometry: the game's herd draws it, and the lab drew none. `arch_lab.html?statues=1` now does.
  They had also been spread evenly, so some stood inside buttresses: they are three runs between the buttresses now, under pointed arcading. Portals have tympana, lintels,
  archivolts and door leaves (shut on the side portals, opened back on the central one).
- **Kinkaku-ji.** It had an island, a stone bridge and a raked-gravel yard, none of them real. It stands on the north shore with the pond in FRONT (`pool` moat, `z` offset), its stone
  edge in the water, rocks and islets in the pond, the sosei on piles off the west end. About 12.5 m plus phoenix (it was about 16.5), the first storey dark with a white plaster bay,
  railed balconies, the phoenix in `bars` on a stepped base.
- **St Basil.** The central tent was barely over the onions: it now reaches about 65 m, the axial onions about two-thirds of that. Chapels crowded closer, rows of kokoshniki and white string
  courses, onions drawn up from balls, the tent red with white diamonds, the belfry at the south-east corner, a roof round the gallery, two tented porches.
- **Imam Mosque.** Iwan mouths were under half their frames' width: widened, within what `portal` allows (it needs `D >= w / 2 + it`). Side iwans raised, minarets thinned, a block-cell muqarnas
  under each hood, low domes on the prayer halls, the kiosk on the north iwan (which side was worked out from one photograph).
- **Versailles.** The T of three blocks is now the real massing on rectangular blocks: the corps standing forward, wings set back behind it, the narrow brick Marble Court, stone arms and
  Ministers' wings under slate with dormers and chimneys, the Royal Chapel, the Royal Court and its grille, two water parterres.
- **Ulm.** East spires are `open-spire`s. The flank pinnacles come off `flying-buttress` as `pinnacle` parts, two kinds by turns. **Stephansdom's** pinnacles were looked at close to: they are crocketed and gableted, but those views did not clearly show the two kinds apart.
- **Taj Mahal.** The dome was an onion with a long neck and a 10 m finial: it is a near-ball with a short tip and a 5 m finial. Plain white marble on the walls (the pietra dura panels read as a grey
  grid), calligraphy frames round the great iwans, guldastas at the corners.
- **Summer Palace:** the hill's terraces are green on top, not stone. **Frauenkirche:** the body's roofs are sandstone-coloured, not green.

New in the engine: `court` `depths` (per face), `roof: false`, `surroundCourt: false`, `extra.middle`'s fit in `row`. `site.moat` `x` `z` (water set off from the origin) and `surface` (a level relative to the site's
own ground, on grown maps: `moat.y`, read by `waterY` and `mapWater`). Without `surface` a moat fills only where its carved bed falls below the world's one level, so **any other moat on a site
higher than about 2 m stays dry**; that was seen at Kinkaku-ji. Schwerin, Caerphilly, Moritzburg and the Zwinger were then shot in the game (seed 3, grown map) and all four have water in their rings.

Triangles (`test/archcheck.py`, before and after): Schwerin 56,323 to 111,117; Versailles 152,976 to 267,376; Notre-Dame 81,780 to 84,336; Ulm about 78.8k to 84,775; St Basil 45,572 to 47,604; Imam Mosque 37,704 to 41,050; Kinkaku-ji 19,444 to 21,520. The check finds nothing on any of these; its only findings are the 46 on the Acropolis, Erechtheion and Propylaia, left alone.

Left open:

- Versailles' garden front is about 500 m where the real one is about 670 m; it has no gardens beyond the parterres, and no rounded apse on the chapel. It is the heaviest building by far (see the counts).
- Schwerin's moat is still a rectangle, not the lake; no Orangerie or Burggarten; Niklot stands rather than rides.
- Kinkaku-ji's pond is smaller than the real one. `map=0` worlds ignore `surface`, so the water sits lower there and its rocks stand tall.
- St Basil's podklet is plain brick (no arches), the porches are solids, and the tent's real colours are simplified. Onions are ribbed, not twisted.
- The Imam Mosque's muqarnas is a pattern of blocks, not vaulting, and mostly reads as spots of colour. The iwan frames are one tile pattern, which shimmers at distance.
- Dendera's Hathor capitals are blocks without faces.
- Statue heads and hands do not draw in `?statues=1`, so sleeves look detached there. `statuary.html` draws whole figures.

### Second pass: every remaining landmark from the front, three-quarter and close to (2026-11-02)

Every key in `periods.json` `landmarks` (56) has had lab renders with finishes: six views at the least, from the front or back low down, three-quarter and near. That is what was seen, and no more: nearly all of it in the lab, compared with memory of the buildings and not with photographs (none were fetched in this pass); near views that land inside a building or against a blank wall show little; interiors were not walked. In the game, only Kinkaku-ji, Abu Simbel, Versailles before its trim, the moats above and an earlier Summer Palace hill, not the final one. Most held up. These were changed:

- **Giza.** The Great Sphinx (a stack of the rock's own beds, drawn in as they rise; the small head and nemes, the forepaws) at the pyramids' quarter scale, the Sphinx Temple before it, Khafre's Valley Temple in granite, his causeway and mortuary temple. `code/tools/archgen/giza_sphinx.py` adds them to the otherwise hand-written `giza.json`.
- **Fushimi Inari.** The senbon torii stood on bare grey plinths in a flat yard. They now climb a green hillside, terraces either side of their level stretches, with the foot of Mount Inari behind.
- **Summer Palace.** Longevity Hill had no hill: the tower's terrace and the summit were a grey cube on a lawn. (Reworked below: one smooth hill, and the lake as real water.)
- **Karlskirche.** The giant columns' relief band stood out so far it read as a stair round a screw: it is a low relief now, half as many pieces. The dome gained its eight ribs, and the drum slim pilasters between its windows.
- **Melk.** The towers were blank ochre shafts: three white cornices and corner pilasters.
- **Hagia Sophia.** The semidomes were plaster below their crowns (`surface: roof` only takes the shallow part of a dome): lead right down now.
- **Pantheon.** The ring of white dashes on the lead was the top row of coffers coming out through the dome: a soffit is the outer shell moved in sideways by `domeT`, so the shell thins upward (.82 m square to that row against pockets .9 deep). The coffers are .68 deep now.
- **Kandariya.** A pattern of figure registers on the jangha, and a net of horseshoe dormers on the shikhara and its urushringas (`stone/nagara figures`, `stone/gavaksha mesh`). Painted, not carved, and close to the mesh reads as wallpaper. **Sheikh Zayed:** the court's floor is inlaid flowers in colour, tile by tile, not the real flowing design.
- **St Mark's.** The decks and pier heads round the domes were bare default stone among the lead: leaded now. **Sacré-Coeur:** its flat roofs white, not sand. **Cologne:** the stone seen through the towers' lancets dark, not pale. **Pont du Gard:** scrub on the valley sides' beds of rock.
- **Moss (archmat.js `BARE_OF_MOSS`).** It no longer grows on sheet metal, gold leaf, glazed tile, or the palettes lead and copper (a flag by the finish's pattern and palette, not a shader guess). Seen on the Pantheon's roof, clean, and on Schwerin's slate, still mossy.
- **Rain streaks (archmat.js `finishShade`).** They covered every wall in fine parallel lines, so plain plaster read as planks (Moritzburg, Melk, Himeji and others). Wider and in patches now, as their comment always said.
- **Versailles** drew 1.86M triangles in frame with it in view against 0.86M looking away (a frame's budget 116% against 56%, the rest of that being the town and the woods). About 105k of its own were roofline balustrades 18 m up: one baluster a metre instead of two, except on the corps, leaves them about 60k and the building at 219,496 from 267,376 (`test/archcheck.py`), 47,880 saved. The game's frame cost was not measured again.

`test/archcheck.py --all` after all this: 121 buildings, 3,935,228 triangles, findings only on the Acropolis, Erechtheion and Propylaia (the same 46).

## Closing the open list, and a check against sources (2026-11-02)

**`loft`** (code/js/arch/assemble.js): a smooth carved mass skinned through `sections` along `axis`, each a superellipse `{s, u, v, a, a2, b, b2, n}`, on a Catmull-Rom curve, `smooth` rings to a span. `half` skins only the upper half, standing on the ground. `hill` with `half` makes that half a bell, flat at foot and crown, because a superellipse's foot stands up like a wall. It returns kind `prism`.

**`drum-dome` attic.** `attic: "yes"` with `atticH`, built by name (`attic`, `attic piers`): a second windowed storey of the drum over the peristyle's deck, the dome on it. `entH` is the peristyle's entablature and deck. Used by St Isaac's, the Berliner Dom and St Paul's, whose old attic was a window row high up a single drum.

- **Giza.** The plan now follows the coordinates on Wikipedia's four pages, at the pyramids' quarter scale: Khafre 339 m south and 322 m west of Khufu, Menkaure 740 m south and 563 m west, the Sphinx 434 m south and 329 m east. Each pyramid is turned a half-circle so its entrance faces true north, with chamber, sarcophagus, `dig` and mural offsets following. A chamber wall's name stays the builder's local one: north and south are true, east and west trade places. The Sphinx is lofts: body, haunches, shoulders, paws, nemes, face. The three queens' pyramids stand south of Menkaure's; their position there is from the photograph and memory, not a source's figures.
- **Summer Palace.** Longevity Hill is one `hill` loft, its crown behind the summit, its long south slopes swinging forward either side of the stone axis. Kunming Lake is real water: `site.moat` as a pool, in place of the painted prism, with the plate (`base`) removed so it doesn't cover it. The pool now has a `shore` (below): straight along the embankment as the north shore is, then swinging round, wide at the north and drawn in to the south, inside the 300 x 67 m rectangle the site keeps it in. A low `lake meadow` prism fills the rectangle outside the shore, and a `south lake island` prism stands in for South Lake Island (no Seventeen-Arch Bridge: it would not fit). Still far smaller than the real lake.
- **St Isaac's, Berliner Dom.** Attic drums as above, St Isaac's with a parapet at the attic's foot. The Berliner Dom's front has the great arch: 16 m wide, springing at 20, an archivolt from `surround`, three doors and a great window in a darker niche, heavier paired columns and the order's cornice carried along the front.
- **Didyma** stays in its fullest ancient form, on purpose. The game has no ruined building: the Parthenon and the Colosseum are both whole, and the only ruin-like things are single `broken` statues. The temple really was never finished, and the model already says what that meant: no roof and no pediments. It is not shown as it is since the 1493 earthquake, because Wikipedia gives no count of what stands, so a ruin would be invented. Some columns were also never erected, and all stand here.
- **Abu Simbel.** The hill is one loft from the ground, and the rock behind the front is its own part. It keeps a superellipse, not a `hill` bell, because a bell would be too low behind the front; its exponent is now 1.8 (was 2.4), and a wider, lower `hill scree` bell round its foot meets the plain flat, so the hill no longer comes down as a wall. The colossi use `sandstone`, which replaces `ivory` in `STONES` (nothing else used it). Chryselephantine flesh keeps its own colour.
  Kilts: the wardrobe's carved `kilt` on the seated `colossus` pose falls to the ankles as two tubes, so the colossi's shendyt is the rock's own: per colossus a `kilt` loft over hips and thighs stopping short of the knees, a `kilt belt` and a `kilt tab` down the lap over the seat's edge (plain sandstone, `stone/plaster`). The statues stay `bare`.
- **Tikal.** `stone/rubble long`: unequal courses of unequal blocks on a 4.2 x 3 m tile.
- **Kandariya, Sheikh Zayed.** Left alone. A carved net or a flowing court design would be a new geometry generator or a very large tile, not a cheap fix.

In the game, seen once each (a camera on the building, one seed, default weather): rain streaks and moss on Moritzburg, Melk, the Pantheon and Schwerin; the hill and the lake at the Summer Palace; Abu Simbel's colossi against the rock. Abu Simbel's frame from its front read 220% of budget, with GPU 24 ms; see the next section for why and the fix. A paired Versailles frame cost, and game views of Giza, St Isaac's and the Berliner Dom, were not taken: that batch was stopped when the machine ran low on memory.

**Reference check.** Fifteen landmarks, each lab render set side by side with the lead images of its Wikipedia page, which were fetched for the purpose. These compare one or two photographs against untextured-sky lab views, so they catch silhouette, massing and colour, not detail.

- Changed: **Notre-Dame** (belfry lancets wider, dark behind them), **St Paul's** (attic, dome ribs, smaller tower caps), **Sacré-Coeur** (small domes near half the great dome's width), **Pantheon** (the block's second pediment, the block lower, a duller brick), **Hagia Sophia** (paler plaster, the dome's ribs in lead), **Giza** (above).
- No clear difference at this level: **Milan, Florence, Cologne, Taj Mahal, Parthenon, Colosseum, Himeji, St Basil**. **Pisa**: only the tower was compared, the page's lead images have no view of the cathedral.
- The Parthenon and Giza are shown restored and the photographs show them as they are now, so colour there was not compared.

`test/archcheck.py --all` after all this: 121 buildings, 3,949,586 triangles, findings only on the Acropolis, Erechtheion and Propylaia (the same 46).

Left open then: Dendera's Hathor capitals without faces, Kunming Lake a rectangle. Both done below.

## The last round: the statues' cost, the capitals' faces, the lake's shore (2026-11-02)

**Why Abu Simbel's front cost 24 ms of GPU.** Measured with paired `__dbg.bench`-style timings, one load, the camera placed by hand (the orbit camera 65 m in front on the axis, then turned away): 28.5 ms toward, 9.9 ms away. Hiding every figure took the toward view to 7.5 ms; hiding only the 17 statues took it to 5.3. So it was the statues, not the hill's triangles or the rock's overdraw: the four colossi with the sun god about 13 ms, the twelve statues inside the rock about 6 ms, the rest of the world's figures about 1.5 ms. Three causes, all in how carved figures are shaded (shell.js):
- **Self-shading per pixel.** `selfShade` loops every part of the figure per pixel, taking each part's ends out of camera space with a matrix each. `?selfshade=0` took the view from 28.5 to 16.4 ms (80 to 37 ms close up). It now does the arithmetic in the texture's own camera space (the point, normal and sun brought in once), and skips the sun test for a part lying wholly down-sun of the point. Same picture.
- **Drawn first.** The shells were drawn among the world's solids, so a statue behind a wall was shaded in full before the wall hid it. The shell buckets now have `renderOrder = 1` (after the solids, before the composite driver at 2), so the depth test spares the hidden pixels.
- **Statues inside the rock.** The depth test spares pixels, not the vertex work. A statue marker may now carry `seen`: rectangles `[x0, x1, z0, z1]` about the statue where the eye must be for it to be drawn at all (statues.js `statuesSeen`, called each frame before the statue herd updates). Abu Simbel's Osiris pillars and sanctuary gods are seen from inside the rock or on the axis in front of the door only.
Result from the same spot: 17.9 ms toward (from 28.5), 24 ms close up (from 80); the HUD there read 143% with GPU 15.9 (was 220%, GPU 24.4). The colossi still cost about 12 ms on this machine when they fill a third of the screen: what's left is the stone shading itself.

**Hathor capitals** (code/js/arch/assemble.js, the `hathoric` order): each capital block now has her face on all four sides, one side built and instanced round. A low oval boss for the face with a nose on it and a cow's ears over the wig (`<colonnade> hathor faces`), the wig's lappets with curled ends and its band over the brow (`hathor wigs`), the eyes, brows and mouth as blocks (`hathor features`) for the finish to paint dark. Dendera's finish paints the wig blue. Sized in the column's radius, so the roof kiosk's small columns have them too.

**Pool shores** (ground.js `moatSD`): a `pool` moat may have `shore`, a closed polygon about its middle inside its rectangle. Every question of whether a point is in a moat's water now goes through `moatSD` (ground.js's carving and water level, the water sheet, the wanderers' ground and the site checks in index.html). It returns the rectangle's distance outside the rectangle and the polygon's signed distance inside it. Kunming Lake uses it.

**St Isaac's**: the two dark diagonal strokes at the roofline left of the drum were the iron railings (`kind:railing`, near black) of the `colonnade stair`, the flight from the roof up onto the colonnade, seen over the front. The flight now has stone parapets in the drum's marble (`railing: {type: "stone"}` and a finish rule ahead of the iron one).

**Seen in the game this round** (one page at a time, free memory above 2 GB throughout): Tikal, Notre-Dame, St Paul's, Sacré-Coeur, Hagia Sophia, St Isaac's, Abu Simbel and the Summer Palace from a camera in front of each, and the Domus's dining room in a Roman world (`period=roman`, the town's houses are all domus): the emblema shows under the triclinium's table, and the meander band round the room. Khufu's and Menkaure's chambers were seen in the lab: the murals are centred on their walls and the sarcophagi stand where they should. Notre-Dame's front read 197% of budget (GPU 21.9 ms, 1.54 M triangles, 193 draw calls); not looked into.

**Kandariya, Sheikh Zayed**: still left alone, no cheaper route than before.


## Doors in the doorways (2026-11-02)

A definition says where its walls are cut, not what hangs in the cuts, and a cathedral's west portal is an arch like its arcade's: so most landmarks had doorways and no doors. Now **`assets/doors/<definition>.json`** says which doorways have doors and what doors (architecture.js `doorsOf`, read after `lifeOf`; the Doors category in `assets/index.json`). An entry is one of:
- `{ part, near?, below?, flip?, set?, style, ... }`: the doorways a part's walls cut (code/js/arch/build.js `extrude` now records every opening with no sill as `geometry.doorways`, and a low unglazed one over the wall's foot with its `sill` -- hung only where the entry says `sill`, the height its floor lies over that foot: the Belvedere's 0.9; `test/hungcheck.mjs` finds the entries whose doors hang elsewhere or nowhere; `lifeOf` carries them into the site's frame as `L.doorways`), all of them or the one nearest each `near` point (the definition's frame), only those lower than `below` (a tower's door, not the belfry opening over it at the same spot). The door hangs at the inner face (the face nearer the building's middle; `flip` the other) and swings inward.
- `{ at: [x, y, z, yaw], w, h, ... }`: a doorway the walls do not cut (Notre-Dame's west portals stand between piers; its old fixed `door leaves` parts are gone from the generator).
- `{ markers: true, near?, ... }`: restyles the definition's own door markers (Versailles, Caerphilly).

**Styles by culture** (`assets/doors/styles.json`): a look from doors.js -- `boards`, `iron` (oak under Biscornet-style scrolled straps), `trellis` (a Russian church's diamond strapping), `panel` (stiles, rails, sunk margins and raised fields; gilt beads on a pale painted leaf), `bronze` (coffers and bosses), `studded` (a Chinese gate's rows of nail heads and lion rings), `lattice` (Chinese geshan, Japanese shoji; `slide` slides; `pane` wide makes a French door's glazing bars), `carved` (lozenges and bosses: mosques, Mughal), `hide` (a flap of hide or felt, a stick across its foot: no hinge, no latch), `flush` (a present-day slab, an upright pull bar, no hinges showing), `shopfront` (an aluminium frame round one tall pane, a long pull bar) -- with colours and leaves: gothic, gothic-great, romanesque, tower, bronze, bronze-great, greek, baroque, baroque-green, classical, palace, french, castle, russian, byzantine, islamic, ottoman, persian, mughal, gulf, chinese-gate, chinese-hall, japanese-swing, japanese-slide, japanese-castle, egyptian, plain, hide, modern (the modern houses' front doors), shopfront (shop-flats' shop doors, picked by `near`).

**The great portal stands shut.** `wicket: true` cuts a small door in the left leaf and makes the great leaves `fixed`: the wicket is the way in, as at most cathedrals (Notre-Dame's Last Judgment portal, Cologne, Stephansdom, Milan, Pisa, Florence, the castle gates). `leafH` caps the leaves and fills the arch above with a fixed tympanum in `fill` (a lintel, an inner arch moulding, a mandorla in relief): a 14m doorway gets 7m leaves, not 14m ones.

**In the game** (index.html): each leaf is its own door record, grouped per doorway -- "click to open the doors / the wicket" toggles the group; a fixed leaf and the tympanum never open; the collider follows each leaf (two bars round a wicket's notch). Lacquered and bronze leaves are drawn without the wood's grain.

**Where there are none, on purpose**: Giza, Tikal, Chichen Itza, Angkor, Borobudur, Kandariya, the Colosseum, the Pont du Gard, the Eiffel Tower, Abu Simbel; arcades, cloisters, porch arches, the Kronentor, the Long Corridor, the Rōmon and the haiden stand open. St Mark's west doors and the Taihe Dian's door bays had been glazed by their wall's `glass: true` (an opening with no sill takes it too, assemble.js `glazed`); they now say `glass: false` (and their generators).

Checked: every entry of the 46 door files finds its doorway (no warnings); each building's doors photographed from outside; in the game, the Notre-Dame wicket, Kinkaku-ji's sliding doors and a Forbidden City four-leaf door each show their prompt, block shut and pass open, the great leaves beside the wicket still block. Building geometry changed (code/js/arch/build.js, architecture.js), so the pregen caches are stale until `code/build/pregen.py` runs again.

In the asset manager (assets.html) every building now shows its doors shut, built by `doorGroup` (doors.js) from the same records the game uses. `doorsOf` takes the doors file and styles as the editor has them, so an unsaved edit shows at once. A doors file (Buildings › Doors) opens on its building. `doors/styles` lays out one door of each style in rows of nine, seen square on.

## Six more landmarks: Regensburg, Byodo-in, Topkapi, Jeronimos, Park Guell, Prambanan (2026-11-02)

Each was analysed from its Wikipedia pages (several languages: German for Regensburg, Japanese for Byodo-in, Portuguese for Jeronimos, Catalan and Spanish for
Park Guell, Indonesian and German for Prambanan), built, then reviewed by someone who had not built it (likeness against photographs, abstraction, finish)
and fixed after the review. Each has its generator in `tools/archgen/`, its building and finish JSON, a doors file (not Prambanan: its cellas stand open), an
entry in `LANDMARKS` and in its period (`?monument=regensburg|byodoin|topkapi|jeronimos|parkguell|prambanan`; periods medieval, japanese, ottoman, medieval,
industrial, indian). The generators' headers say which numbers are sourced and which are estimates.

What is reusable goes in the lowest layer general enough for it: engine part types (L0, `arch/*.js`), parametric components (L1,
`assets/architecture/components/`), style libraries that compose them (L2, `tools/archgen/<style>.py`), the landmark's own numbers (L3).

**L2 libraries, new:** `ottoman.py` (conical-tower, ottoman-portico, ottoman-kiosk), `japanese.py` (phoenix, hoju, railed balconies, raised corridor
wings; Kinkaku-ji now uses its phoenix and rails and regenerates byte-identical), `manueline.py` (portal orders, front buttresses, crests,
manueline-portal, mitre-tower), `gaudi.py` (gaudi-pavilion, gaudi-mushroom, gaudi-cross, hyperboloid-tower, `hypostyle()`), `javanese.py` (candi,
ratna, paduraksa, `finish_rules()`). `notre_dame.gothic()` gained `more=` (a callback with the anchors: side, towerZ, towerTop, front, bodyW, zCross, crossW)
and `spire=` (octagon, gables, pinnacles and open spire in one); `shapes.py` gained `inset_points` and `plan_edges`.

**L1 components, new:** `triangle-porch` (a porch on a polygon plan round one pier: arches, free gables, pinnacles; `half`, `depth`), `phoenix`
(`pedestal`, `tail_rise`), `hoju`, `conical-tower`, `ottoman-portico`, `ottoman-kiosk`, `manueline-portal`, `mitre-tower`, `gaudi-pavilion`,
`gaudi-mushroom`, `gaudi-cross`, `hyperboloid-tower`, `candi` (foot, tiers, ratnas per side, stairs 1/2/4, a cheap variant for the 224 perwara), `ratna`
(vajra, bell, spike), `paduraksa`. `domed-arcade` gained options (chimneys, back arches) that build Topkapi's Divan, treasury and kitchens; the old
`domed-hall` was folded into it. All are in index.json's Architecture components.

**L0, new or extended (additive; buildings that don't set the new keys build as before):**
- `sweep` (code/js/arch/sweep.js): a profile swept along a curve (Park Guell's serpentine bench, its pavilions' lobed roofs).
  (`sharp: true`, 2026-12-22: the path kept as its polyline, every point a mitred corner -- the Pharos's battered square
  shell, plumb inside, and its ramp wound round the square core with level landings at the corners.)
- `column.twist` (build.js `twistedShaft`): rope and Solomonic shafts, rings by detail level, capped at 240. `court.arcade` places its own buttresses and
  walk vaults (Jeronimos' cloister).
- `lean.each` / `lean.local`: one lean per instance, about its own foot (Park Guell's leaning columns).
- gothic.js: `ambulatory: false` (staggered polygonal choirs), `chancelBays`, `sideApse`, `sideApsePitch`, `transeptRose: false`, `choirWin`,
  `choirButtress`.
- tiered.js: per-face openings of a storey (`faces`), a raised bay cut through a skirt roof (`lift`, build.js `gaps`), a railing on the skirt (`rail`),
  ornaments on the ridge's ends or a pyramid's apex (`top.ridgeEnds`, components).
- A flight's `railing: false` is now passed through (only a literal false).
- `site.moat.pool` with `islands` (ground.js): rings of land inside the shore (Byodo-in on its island in the Aji pond).
- A `shards` layer kind for patterns (code/js/patterns/ornament/shards.js, docs/patterns.md): trencadis, crazy paving, field-stone rubble.

**Surfaces:** patterns `stone/ashlar two stones` (limestone with scattered greensand), `stone/pebbles`, `stone/almasik`, `stone/manueline band`,
`manueline relief`, `manueline candelabra`, `stone/field rubble`, `stone/candi reliefs`, `prambanan motif`, `candi niches`, `timber/renji` (slats),
`painted/sachak` (a painted eave's soffit), `tiles/trencadis` (plain, chequer, bands, spotted). Palettes `regensburg`, `byodo-ni`, `suhama`, `almasik`,
`divan-green`, `lioz`, `andesite` (four tones), `trencadis` (multicolour, -white, -blue, -green, -ochre, -amanita), `montjuic`.

| building | triangles | what was built |
|---|---|---|
| Regensburg | 99.0k | 85.4 m long, 34.8 m wide, vault 32.8 m, spires 105 m; three choirs without ambulatory, the triangle porch, Eselsturm, tile roofs, copper Dachreiter |
| Byodo-in | 22.5k | the Phoenix Hall facing east on its island: core 3x2 bays under its mokoshi, raised front bay, phoenixes, folded wings with towers, tail corridor on posts |
| Topkapi | 57.5k | the ceremonial core: Middle Gate, Second Court porticoes, Divan, Tower of Justice, kitchens, Gate of Felicity, Audience Chamber (rebuilt 2026-11-04 on OSM's plan, the whole palace: 161.7k, see "TOPKAPI PALACE REBUILT") |
| Jeronimos | 106.5k | hall church, south portal (tabernacle of tapering niches), west portal, bell tower, two-storey chamfered vaulted cloister, the south front, the west tower |
| Park Guell | 66.3k | the entrance pavilions, dragon stair, hypostyle (vaults and medallions), Nature Square and bench, the portico up the hill (rebuilt 2026-11-04 on OSM's plan and the IGN's ground, with the viaducts, the wall and the hill: 163.3k; with its paths, the Calvary and the trees' kinds 2026-11-05: 188.1k, see "PARK GUELL REBUILT") |
| Prambanan | 114.4k | Shiva 47 m, Vishnu and Brahma 33 m, the vahana temples, apit, kelir, patok; 224 perwara in four rows (cheap variant); gates and walls |

Left open:
- Regensburg: the main choir is glassier than before but still less open than the real one (each apse side is only 3.5 m wide). The Eselsturm overlaps
  the transept window by 2.8 m, so it doesn't cover the door.
- Byodo-in: the walled back of the skirt is red, not white earth wall. The window behind the raised bay is round-headed, not fan-shaped. One of the two
  north bridges is built. The tower doors are holes, not hung doors.
- Topkapi: no Baghdad Kiosk (the kiosk component can build it), no trees or court paths. The kitchens are 24.9 m deep against 21 m. The Divan's marble and
  porphyry are not modelled. (All but the last answered by the 2026-11-04 rebuild, "TOPKAPI PALACE REBUILT" below.)
- Jeronimos: the Manueline carving is patterns, not relief geometry, so it reads flat close up. The 19th-century range is simplified to its rhythm.
- Park Guell: the columns are plain Doric (no flutes or octagonal abacus: that would mean changing the shared order engine). No side grottos at the
  vestibule. The vault trencadis streaks seen straight up (UV of a stretched dome). Downhill, the portico shows up to 7 m of rubble terrace. The square's
  back edge stands as a drop above the hill. (The last two answered by the 2026-11-04 rebuild, "PARK GUELL REBUILT" below: the portico and the square
  stand on the real hill now.)
- Prambanan: the gods are limestone (statue stones are shader ids). The upper tiers carry a simpler moulding. The perwara are coarse by design.
  `borobudur.py`'s `square_outline` cuts each corner on the diagonal; Prambanan doesn't share it, and it isn't fixed.
- `local/pregen/` was not rerun.

## Six more landmarks and the Parliament rebuilt: Drachenburg, US Capitol, Fulda, Frauenkirche Munich, St Peter's, Albrechtsburg (2026-11-03)

The same method as the round before: analysis from the Wikipedia pages (German, English, Italian, Hungarian), OSM outlines where they exist, a build,
a review by someone who had not built it (likeness against photographs, abstraction, finish), then a second build applying the review.
`?monument=drachenburg|uscapitol|fulda|frauenkirchemunich|stpeters|albrechtsburg|parliament`; periods industrial (Drachenburg, Capitol, Fulda,
St Peter's) and medieval (Frauenkirche, Albrechtsburg, both dress gothic). Each has its doors file.

**L2 libraries, new:** `historicism.py` (cone-turret, oriel, castle-tower; `gable()`/`gabled()` pointed or stepped gable screens with their roof,
`storey_row`, `block`, `crest_rect`, `parapets(holes=, closed=)`), `neoclassical.py` (`block` with pilasters, `Balusters`, `temple_front(pedOut)`,
`grand_stair`, `dome_on_drum(windows=)`, `dome_windows`, the generated `tholos` with `check_tholos()`), `baroque.py` (baroque-helm `lanterns: one|two`,
twin-tower-front with every helm param passed as `h<Param>`, `clock`, `pediment`, `clockStage`; `basilica_body()`: nave, aisles, transept with barrel
vaults and lunettes), `clocks.py` (`clock-dial`), `roman_baroque.py` (curved-colonnade, `arc_points`, `obelisk(lions=, crown=)`, `fountain`,
`giant_front`), `late_gothic.py` (curtain-arch and `castle_window`, `Frame` on `shapes.plan_edges`, `lucarne_row`, `wing`/`storeys`, wendelstein,
lucarne), `neogothic.py` (`Rect`, `facade_block`, `turret`, `gothic_tower`, `flyer_ring`, `gothic_dome` with `oculus`/`atticRound`/`footPin`, `arcade`,
`great_gable` with rose, `risalit`).

**L1 components, new:** `welsche-haube` (the Munich cap: flared skirt, ribbed bulb), `cone-turret` (1-4 storeys, up to 32 sides), `oriel`,
`castle-tower`, `tholos`, `baroque-helm`, `twin-tower-front`, `clock-dial` (plate, chapter ring, marks, hub, hands; `R t ring marks mw hw hour minute`;
origin on the wall face facing +z: shared by Fulda, Munich and Drachenburg), `curved-colonnade` (rows of columns on an arc with entablature, roof,
saints, end and middle piers, `colGrow`), `wendelstein` (an open spiral stair tower: arcade foot, open pointed storeys on slender piers, balustrade
bands, crown gables, slate needle; `turns`, `arch`, `pier`, `climb` (0 level storeys as Meissen, 1 stepped per face as Torgau); variants
`wendelstein-n{n}-r{rows}` by `write_components(variants=)`), `lucarne` (a two-storey dormer with pinnacled gable). `drum-dome` grew additive params and
by-name parts: drum a/b, buttresses with cornice, paired columns, attic strips, rib pairs (`ribPair`), lucarnes (`lucN`, `lucR1-3`, `lucW1-3`), a
ribbed lantern with columns, spire, ball and cross placed with `atop`, `atticSill`/`atticWinH`/`atticHead`, `domeR`, `domePlinth`, `plinth`, `tholosN`,
`tholosGlobe`. Its default build is unchanged (St Paul's, St Isaac's, Berliner Dom re-assembled to the same triangle counts).

**L0, additive:**
- gothic.js hall church: `eaveRise`, `aisleWinTop`, `aisleDoors`, `buttressIn`/`buttressInTop` (internal wall piers, sloped tops), `pent`.
- profiles.js: the `curtain` head (Vorhangbogen; `rise`, `lobes`, `sag`, `seg`).
- assemble.js: `loadUses` always recurses (with a seen set), so the uses of an already registered component load too; a part's `when` can name values
  of a NUMBER param (`{"storeys": 2}`), before only word params matched.

**Surfaces:** patterns `stone/brick monk bond`, `stone/tracery frieze`, `roofs/beaver tail`, `stone/banded ashlar`, `roofs/diamond slate`,
`floors/sampietrini`, `stone/travertine drums`, `roofs/patterned tile`; palettes `munich-brick`, `munich-floor`, `drachenburg`, `rose-sandstone`,
`slate-light`, `capitol-marble`, `iron-white`, `lawn`, `fulda`, `meissen-sandstone`, `meissen-dark`, `tile-saxon`, `granite-rose`, `parliament-tile`;
material `grass`.

| building | triangles | what was built |
|---|---|---|
| Drachenburg | 51.5k | the villa on its terrace and mound, red stone gables with crestings, Nordturm with bartizans and clock, Kunsthalle with stained glass, round bastion with flank flights and gatehouse, garden and fountain, the Vorburg |
| US Capitol | 122.5k | Bulfinch's centre with the east portico, the cast-iron dome (peristyle, attic, three tiers of windows, tholos, Freedom at 87.8 m), Senate and House extensions with porticoes, the west terraces with three stairs |
| Fulda | 46.5k | the twin-tower front with stacked paired orders and clocks, the nave with barrel vaults and lunettes, the crossing drum dome above the ridges, domed side chapels, obelisks |
| Frauenkirche Munich | 55.3k | the brick hall church under one roof, towers to 98.5 m in three stages with copper broaches and Welsche Hauben, clocks, the west portal, the pent roof, the interior with ochre ribs |
| St Peter's | 135.1k | Maderno's front (eight giant columns, attic, loggia), the cross plan with apses, Michelangelo's dome (paired columns, rib pairs, lucarnes, lantern, 136.4 m), minor cupolas; Bernini's colonnade, the trapezoidal piazza retta, obelisk, fountains, paving rays |
| Albrechtsburg | 75.9k | the palace on the Burgberg 32 m above the Elbe on its battered rock, substructures, curtain-arch windows, lucarnes, the Grosser Wendelstein; Meissen Cathedral (~42%): west front with spires to 81 m, Hoeckriger Turm, Fuerstenkapelle |
| Parliament | 150.2k | rebuilt: the river front with arcade, loggia and risalits, pinnacled piers, the 16-sided drum with oculi and ribbed dome to 96 m, the two chambers, end pavilions, courts per OSM, river towers with open spires, the land porch |

Left open:
- Drachenburg: the hill is a flat-topped mound, not the wooded Drachenfels slope; the south towers rise from the terrace instead of corbelling out;
  `stepped_gable` is copied from schwerin.py (importing it would regenerate Schwerin: it lacks a `__main__` guard).
- DRACHENBURG, its interior and its garden (2026-11-03, user report: untextured spots, no stair from the garden, no
  inside, no stags, lawns askew). `code/tools/archgen/drachenburg.py`:
  - THE WHITE SPOTS were the open porches' walls dressed as rooms: the loggia, the south porch, the portico and the
    gatehouse were blocks with an interior, so every wall facing into them -- the arches' reveals, the house's own
    wall behind -- took the interior's white plaster. historicism.py `block(..., interior=False)`: an open porch, no
    room inside, its walls the facade's. And each porch's back wall (a blind skipped face) stood in front of the door
    behind it: the doors opened on 0.6 m of stone. Now the porch's back wall opens where the door is (`PORTAL`).
  - THE VENUSTERRASSE: the terrace's south end is a garden 1.5 m LOWER (GL 3.5, the hill's top 3.4 under it), the
    terrace polygon cut square to the garden's own walls (OSM's: turned ~10 degrees from the castle's axis; `gu`, `gv`).
    The FREITREPPE (9 steps, 3.4 m wide) climbs from it to the terrace on the garden's middle line; the two GILT STAGS
    (components/standing-stag, code/tools/archgen/stag.py: lofts -- body, neck, head, ears, legs, antlers with brow, trez
    and crown tines) stand on pedestals either side of it; the FOUNTAIN in the middle -- an octagonal basin (as on the
    1887 plan), a column in it carrying a white robed figure (Venus once; replaced in the 1930s); four lawns in gravel
    and a round tiered flower bed ("Tortenbeet") in each, all square to the garden's walls; a gap in its back wall to
    the hill. The lawn by the Nordturm is turned square to the terrace's wall there.
  - THE INTERIOR, after the ground-floor plan of 1887 (Architektonische Rundschau; Wikimedia Commons), fitted to OSM's
    walls: portico -> vestibule -> the HALL along the hill side (to the stair hall and to the south wing's salon), off
    it the Kneipzimmer and Billardzimmer (hill side), the dining room (an arch into the gable bay) and the music room
    (out to the loggia, through to the corner room) on the Rhine side. The STAIR HALL holds the great stair: 13 + 13
    steps a storey round a landing at the Rhine end, twice (`repeat`), a balustraded gallery beside the well. The
    KUNSTHALLE is one tall hall, its domed end parted off by a screen with one wide arch; through it the north wing's
    room. Upstairs the walls repeat the ground floor's (the upper plans were not found), floors and thresholds through
    the doubled walls. Not built: the towers' rooms, the service stair, the cellars, door leaves inside.
  - THE WALKER'S WIDTH: config.json `player.collisionRadius` 0.25 -> 0.18 (`near` 0.2 -> 0.12, under it): the walls'
    field is in 0.2 m cells, so a 60 cm gap keeps two clear cells, 40 cm -- a radius under 0.2 squeezes through, as a
    person turned sideways does. archAccess walks with the same radius (`WALKER_R`).
- FOLLOW-UPS (2026-11-03, user report):
  - A WALL BEHIND AN ORIEL went white beside it (Drachenburg's south oriel): the oriel's interior sets in from the wall
    by the oriel's own wall, so the planes of its plan never reached the wall's face to cut it -- yet the face's probe,
    30 cm out, landed inside, and all of a long triangle reaching past the oriel was "in". finish.js cutByInteriors now
    cuts a surface on every interior plane within PROBE of its stretch, not only on it.
  - PARLIAMENT'S ROSE: neogothic.great_gable stood the rose's wall in a SOLID gable, the gable's face exactly where the
    rose's glass is -- the two fought, the stone breaking through the window. The gable's outline is now notched round the
    rose's wall, so the rose is a real window.
  - MILAN: the front's pinnacles as they are -- by the nave a doubled pair, between the aisles one, at the corners three
    (a heavy one before two lighter side by side). Every flyer's straight back now clears its quarter-ellipse soffit
    (by 0.7-0.8 m: the arch rises off its pier vertically and bulges some 0.41 of its rise over the chord, and broke up
    through the back, rounding the top -- the lower tier's soffit is kept 7.3 m over the terrace by the arcade, where the
    terrace stair's landing passes under). The nave and transept roofs are laid at 15 degrees, the nave's walked, a stair up
    the clerestory from each inner terrace (three pairs of flights, each pair its own part: railingsFor takes no stair
    for stone beside itself, and one part repeated up had its landing railed shut over the next pair's foot).
  - A FOLD OVER EVERY ARCH OF A ROUND WALL (a turret's door, a drum's windows, an apse's): a `radial` bay bends its face
    round the arc, and the masonry over a head, ear-clipped, ran long triangles from the top corners down to points of the
    curve, each on its own chord -- the wall creased along their diagonals (up to 20 degrees). build.js chordMap now lays
    everything within an opening's span on the chord between its two edges, at its own height (extrude and glassPanes
    use it; the lombard band keeps the curve): opening, reveals, head masonry and glass are one flat facet, as the solid
    strips beside it already were. A straight map is linear in x and comes back to the bit, so flat walls are untouched;
    the face's top and bottom edges keep the map's points, which the parts above and below share. What is left is the
    reveal's own warp (outer and inner chords differ in width: ~2 degrees in a soffit).
- BURG HOHENZOLLERN (2026-11-04; new, code/tools/archgen/hohenzollern.py writes hohenzollern.json, its finish and doors;
  key hohenzollern, period industrial). The plan is OpenStreetMap's (ways 93612350 the bastion ring, 296628895/-898/-900
  the main building, 282888746/-748/296628901/282888749/296628896 the Markgrafen-, Kaiser-, Bischofs-, Wart- and
  Michaelsturm, 282888752 the Christuskapelle, 282887645 St Michael's, 275154208/-209 Adler- and Torturm, 54228 the
  Rampenturm's ring, the service roads 275154210-218 for the approach), heights from Commons photographs (aerials, the
  views from the south and south-west, the Adlertor, the court) and de/en.wikipedia. THREE LEVELS OF BAILEY on prisms
  of their own (the lower Zwinger yA 9, the Rampenturm's yard HV ~20, the inner castle G 32.6 over a battered summit
  and hilltop, the hill never showing in a lower yard), every bastion crenellated with bartizans on its salients. THE
  ROAD is a chain of sweeps whose heights follow from where it crosses itself: up the hillside to the ADLERTOR, through it,
  round the Wilhelmsturm (components/round-keep) and BACK THROUGH THE ADLERTOR on a deck over the first passage, along
  the inner wall and round the Zwinger loop, over a bridge across its own ramp into the Rampenturm's yard, ONE TURN IN
  THE TUNNEL inside the Rampenturm's ring under the open turn above it, out over its own portal, along the viaduct and
  the bridge into the TORTURM (machicolated, four corner turrets). THE CASTLE: the four ranges round the court mitred
  where they meet, each cut round the round tower in its angle by `bite()` (the tower's own faces become the range's,
  so one call cuts a doorway through both walls); three storeys (5.0 / 6.5 / 6.0 m), windows filled by rule round
  every face that looks out, clear of towers, of what stands before a front and of doorways; corbel tables and
  battlements on every outer face, hipped slate roofs, slender corbelled corner turrets and two stair turrets on the
  court front. Towers: Kaiser- and Markgrafenturm (round-keep: gallery storey on a corbel table, tall cone), the
  Bischofsturm (round-keep platform carrying a castle-tower belfry and the tallest spire), the Michaelsturm (cone-turret
  head, copper cap), the Wartturm (platform and flag). INSIDE: the Freitreppe and its porch to the STAMMBAUMHALLE on
  the principal floor, the GRAFENSAAL (six rib-vaulted bays: groin + ribs on two marble columns), the library
  (bookcases), the king's and the queen's rooms, doorways through the mitres and into every tower on every storey,
  slabs, the STATE STAIR (a dog-leg pair of flights a storey, each pair its own part, the well cut in the slab in the
  wing's own frame), the WARTTURM's spiral (two spiral-stairs with landings at the doors to the west range) and the
  gatehouse's newel stair (its start angle worked back from where it must come out). Walk check: the courts, terraces
  and ramps are prisms with flatRoof false (a flatRoof top is a roof, never a floor, to archAccess), the roof decks a
  part of their own with it true; a `screen` is solid, so the Adlertor's arch frame is a pointed U outline (a closed
  arch outline first shut the gate to the walk). The
  CHRISTUSKAPELLE (nave and three-sided apse, tall two-light windows in coloured glass, buttresses and pinnacles, steep
  roof and copper flèche, a flat painted ceiling -- not the real rib vault, whose crown would not clear the roof's
  tie level here) and ST MICHAEL'S (plastered, lancets, chancel, apse, ridge turret), three bronze
  kings on the south terrace. THE STATE ROOMS' SCHEME (finish rules banded by height on the principal floor): the
  Grafensaal's webs and lunettes blue with gold stars, brass-gilt ribs and capitals on dark green marble columns, red
  damask over a walnut dado, a star-and-cross marble floor; the Stammbaumhalle red over an oak dado under a gilt
  tracery frieze, a panelled ceiling between its beams, an opus sectile floor; the library green silk, the king's rooms
  red, the Blue Salon blue brocade, herringbone parquet and panelled ceilings; gilt chandeliers (items, `solid: false`
  -- a solid hanging item is taken out by the furnishing check). THE BASTIONS: a battered rusticated plinth a few metres
  over the ground before each face (a part per height, copies every 3 m), a string course under the parapet, pilaster
  strips and keyhole gun loops, all kept clear of the road, the gate towers and the Rampenturm; their faces in larger,
  darker blocks than the palace's (palettes hohenzollern-bastion / -plinth). Additive library bits: historicism.py `round_keep()` / `write_castle_components()` ->
  components/round-keep.json (listed in assets/index.json), palettes `hohenzollern` (buff-grey limestone), `hohenzollern-bastion`, `hohenzollern-plinth`. The stone is
  the photographs' muted buff, not the "grey-white" of the descriptions. Not built: the cellars and casemates, the
  treasury's vault, the Wartturm's exact position (~4 m east of OSM's, clear of the court front), the rooms' real
  divisions on the upper floor.
- BIBLIOTHECA AUREA (2026-11-04; NEW ORIGINAL design, code/tools/archgen/aurea.py writes aurea.json, its finish and doors;
  key aurea, period industrial; the docstring is the design document). The library and observatory of a learned academy,
  Palladian/neoclassical, on a terraced hill: a water parterre and canal, the cascade stair between twin flights, the
  Court of the Muses (Ionic colonnades with the nine Muses and nine philosophers, the fountain of Urania with a gilt
  armillary), the cube of the core (giant Corinthian order, hexastyle portico) round the domed ROTUNDA reading room --
  27 m across, sixteen giant marble columns, three storeys of walnut stacks with two walnut galleries reached by four
  spirals in the corner stair rooms, a coffered inner dome open at its eye, the great globe on a compass-rose floor --
  under the copper dome on its peristyled drum with tholos and gilt globe 62 m up. East and west the barrel-vaulted
  library galleries (galleries on two spirals each, globes, tables, chandeliers), ending in two small domed pavilions:
  the Cabinet of Globes under a lantern and the Observatory (slit dome, refractor on its pier, spiral up). The upper
  garden behind with a basin and a philosophers' exedra. One module M = 4.5 m: rotunda 27 : core 45 : court 72 = 3:5:8
  (Fibonacci, so ~phi), front 144 = 2 x 72, storeys 5.4, the rotunda's cylinder as high as wide, columns 10 D. Additive
  library bits: palettes aurea-honey / aurea-books / aurea-globe, timber.json pattern "books" (leather spines on
  walnut shelves, gilt bands).
- CHATEAU DE CHENONCEAU (2026-11-04; new, code/tools/archgen/chenonceau.py writes chenonceau.json, its finish and doors;
  key chenonceau, period medieval). The plan from OSM (the logis 304289430 and its parts, the chapel/library 304292286,
  the corner turrets 304289418/421/432/434, the gallery on the bridge 222468703 / 304289408 and its pier cutwaters
  222468979 ..., the Tour des Marques 222468693, the forecourt island 119209245, the river 363823721, Diane's canal
  200236124, the parterres 200129081-097 / 379358420 / 200073915-930), turned so the gallery runs along -z (+x west,
  downstream); heights from Commons photos (aerials from the west, the north front, the Tour des Marques, the gallery
  inside) and fr.wikipedia. THE LOGIS on its two mill piers with the mill-race barrel between, two storeys (5.0 + 4.8 m)
  of cross windows between pilaster strips to the cornice at 15.2, the door under its balcony on columns, the bridge and
  a broad flight north to the forecourt; four corbelled corner turrets (new components/loire-turret: a cul-de-lampe of
  narrowing rings, belts at the floors, a slate cone and lead finial), the steep mansard (62 degrees to a flat top) with
  eight Loire lucarnes (new components/loire-dormer: a stone frontispiece -- cross window, pilasters, entablature, stepped
  gable with niche and candelabra -- before its own 72-degree slate hip, whose sides read as the dark triangles of the
  photographs), tall chimneys; the chapel (apse, pointed traceried windows, rib vault, bell lantern) and the library on
  corbels on the east front with the little terrace between at the upper floor. INSIDE: the vestibule through the
  middle under four rib-vaulted bays (groin + ribs, flagged), the rooms either side on both floors (walls with
  doorways per storey, slabs, timber ceilings, terracotta), the straight rampe-sur-rampe stair (staircase with a
  landing and a returning flight beside a spine wall; the well left open over the second flight). THE GALLERY: two
  storeys 66 m across the river, nine windows a side (round-headed over the piers), the chequered marble floor below
  (a 4 cm paving prism: the bridge wall's top is not a "floor" to the finish), oak herringbone above, the chimneypiece
  and its stack at the south end, oculus dormers (new components/oculus-dormer) on the hip; under it the five-arch
  bridge (a wall as thick as the gallery, crowns 6.8 m over the water) with pointed cutwaters downstream and rounded
  bastions upstream, the abutment and flight to the south bank. THE TOUR DES MARQUES on the forecourt island: grey
  older masonry, machicolation ring, white top storey, slate cone with a lucarne, lantern and chimney, its stair turret
  (loire-turret). THE GARDENS as flat parterres: Diane's walled terrace (eight lawns from OSM, the fountain with its
  jet) and Catherine's (five lawns, round basin), each with a flight up from the bank. THE WATER: `site.moat` as a
  pool 363 x 242 m round the definition's point (-63.5, 29), its shore OSM's river with Diane's canal spliced in and
  clipped to the rectangle (Sutherland-Hodgman), the forecourt and the river's wooded island as islands, the surface
  at the world's water level; where the site's rectangle cuts the river and the canal, the bank is bowed round
  (round_cuts) so the river ends rounded, not square. The setting: pale gravel walks (palette loire-gravel), box
  hedges round every lawn (a `bars` part), yew cones at the lawns' sharp corners, box balls round the fountains,
  lawn strips and a double row of clipped limes (column trunks, loft crowns) on the forecourt. New palettes tuffeau,
  chenonceau-slate and loire-gravel (added, none changed). No engine change.
- NOTRE-DAME DE LA GARDE (2026-11-04; new, code/tools/archgen/notre_dame_garde.py writes notre-dame-garde.json, its finish
  and doors; key notredamegarde, period industrial). Espérandieu's Romanesque-Byzantine basilica (1853-64) on the fort
  of the Garde, from fr/en Wikipedia (fr.wikipedia.org/wiki/Basilique_Notre-Dame-de-la-Garde,
  en.wikipedia.org/wiki/Notre-Dame_de_la_Garde) and OSM (the church way 69137913, height 13; its building:parts 1324841042
  the 41 m tower, 1558275295 the dome at 45 m, 1558275296 the campanile to 64.7 m; the terrace walk 103879962; the
  fort's building 69131508 and retaining walls 178027585/588/589); Commons photos for the
  elevations and the interior. Levels: the drawbridge and crypt at +7.3, the upper church and summit terrace at +13.3.
  THE FORT: the porch terrace on the bastion, the drawbridge over the ditch from the gate platform (bartizans, chains),
  the double approach stair down to a landing, the bridge to the LIFT TOWER (a `lift` marker down to the road), the road
  flights; the terrace walk round the church (solid parapets), the lower east terrace with its two flights, casemates
  and the west range with tiled hip roofs. THE CRYPT in the rock: a low segmental barrel on arcades, side chapels and
  transepts, the apse with the Vierge au Bouquet, Mazenod and Pius IX in the narthex, the two stairs up by the
  sacristies. THE UPPER CHURCH, 8.2 m half width: three bays with cupolas on pendentives (gold mosaic, roundel
  pendentives, blue starry lunettes), side chapels, the crossing on four great arches with the octagonal drum-dome
  (`components/drum-dome`, pointed, gabled windows, ribs, its own interior box for the drum), barrel-vaulted transepts
  and choir, the apse of blind arcades on red granite columns under a half dome of vines on gold, the high altar and the
  silver Virgin; outside, twin windows, transept gables with roses, the pierced frieze hiding low stone roofs. THE TOWER
  (9 m square, 41 m to its terrace): the porch with the bronze door over the crypt's arch, two arcaded stages, the open
  belfry on columns (bourdon), the balustrade with four angels, the campanile on 16 red columns and the 11.2 m gilt
  Virgin and Child (statuary.py `madonna`, new: two markers, the Child on her held-out left forearm); the round stair
  turret to the belvedere. New stone patterns "striped courses" (white Calissanne / green Golfolina) and "striped
  marble" (Carrara / La Celle red) with palettes garde-stripes, garde-marble, garde-vine -- added, none changed. No
  engine change. About 67k triangles.
- ALEXANDER NEVSKY CATHEDRAL, Sofia (NEW 2026-11-04; code/tools/archgen/alexander_nevsky.py writes alexander-nevsky.json, its
  finish and doors; key alexandernevsky). Pomerantsev's neo-Byzantine cathedral (1882 / 1904-12) on its real plan: OSM way
  155447771 (73.5 x 52.2 m, read in the building's own frame, turned 10 degrees), en/bg Wikipedia (dome 45 m, bell tower
  50.5 + 2.5 m cross, 1.4 m granite plinth, the five-aisled cross-domed plan, the three iconostases, the 2.5 t chandelier),
  cathedral.bg/en/architecture and Commons photos. The byz kit at full size: the 17 m square on four piers, great arches,
  `pendentives`, a square deck with the arches' half-round gables (zakomary) and their short barrel roofs, the gilded
  `drum-dome` (twenty windows between colonnettes, a sweep hood over each: the arched cornice), the ball and Orthodox
  cross. North and south the arms' half rings (arcade, gallery, windows) under green semidomes, the arms' end walls with
  portals and great half-round gables; east the bema's barrel and the apse (two storeys of windows, semidome); west the
  nave's barrel to the tympanum. A barrel vault with its own roof is ONE `sweep` of a half annulus, `kind: "vault"`, placed
  on its axis: finish.js then takes its underside and the flanks turned to its axis as inside, its back as the roof (a
  `sweep` hood/gable is `kind: "roof"`: copper on the curve, stone on its face). A `dome` with `sweep` .25 is a quarter
  dome, its middle on the placement's +z (the round east corners). Five aisles: the inner ones with galleries (west),
  reached by a dog-leg `staircase` in each (two flights of 28, landing, `from: back`), the arms' galleries round their
  half rings and the choir across the nave's west end through doors; the outer aisles and the east chapels single storey,
  the east corners round under low quarter-domes. The narthex with its corner chapels under small green domes, arcaded
  porches before its wings; the frontispiece with its great gable over the three-arched west porch and three doors; the
  bell tower (shaft with triple window, the mosaic icon of St Alexander, belfry of three arches a side, gilded dome, cross
  at ~53 m). Inside: the central iconostasis (white marble lower tier of icons on green marble columns, light red upper
  tier, the royal doors), the Russian (north) and Bulgarian (south) ones, solea, the royal and patriarchal thrones under
  canopies with little gilded onion domes, the altar's baldachin, the great chandelier (gilt hoops of `bars` hung with
  `items/furniture/chandelier`) and eleven lesser ones; finish: Vratsa limestone with darker cornices and hoods, granite
  plinth, green copper (semidomes, vault backs, gables, flat and lean-to roofs), gold leaf (the two great domes, finials),
  chequered marble floor, marble lower walls, the saints on gold only as ONE band (piers at 3-8 m, the drum), deep blue
  dotted walls above, muted ochre painted vaults, arches and pendentives, the Deesis in the arm semidomes and the Virgin
  in the apse (their own registers, not the piers' pattern), the Pantocrator in the dome. archAccess: the floor and all galleries and the choir reached (gallery level
  456 of 521 m2; the rest is cornice tops). No engine or shared-library change. About 49k triangles at detail 4.
- THE BELVEDERE, Vienna (2026-11-04; new, code/tools/archgen/belvedere.py writes belvedere.json, its finish and doors; key
  belvedere, period industrial). Hildebrandt's Upper Belvedere for Prince Eugene (1717-23) on OSM's plan (way 5887599 and
  its building:parts 807860296-311, the pool 5887597, the cascade 98116794), turned so the palace runs along x, the pool
  south (+z), the garden north. Every block is ONE `enclosure` on its OSM outline with its own storeys (a `block()` helper:
  faces counted from the south-west corner, windows chosen by the face's outward normal -- arched to the garden, square to
  the court, pedimented on the bel etage, oculi in the Marmorsaal's upper tier and the pavilions' attics; per-face tiers
  where a face needs them: the projection's back wall splits at the bel etage for the Marmorsaal's door). Blocks standing
  face to face keep their own walls with a `party()` strip between (no windows there, the courses cleared up to the lower
  one, doorways through both). The silhouette: the Marmorsaal's chamfered centre under the tallest roof (a chamfered
  `mansard`), the three-storey blocks and the two-storey wings each under its own copper mansard with oval dormers
  (`oculus-dormer`), the four octagonal corner pavilions under `baroque-helm` bell domes, the links' roofs as terraces;
  balustrades with urns and statues on every roofline; the south projection with three glazed arches between Ionic
  pilasters, oval windows, the BROKEN CURVED PEDIMENT (two `screen` halves, the cartouche with the gilt arms and crown),
  the perron, its flight and the two curved carriage ramps (sloped prism segments) with the horse groups (`equestrian`).
  The POOL is real water (`site.moat`, pool: true, 56 x 62 m: compressed from 112 m long). Inside: the SALA TERRENA's nine
  `groin` bays, the middle one on four ATLANTES -- bearded giants carved bare (girt with a loincloth) on tall pedestals, each
  bowed under his impost block, the block on his shoulders and nape behind his bent head, both arms raised to it; no
  pier stands with them, the figure is the support (new statue pose `atlas`: positions.json, statuary.json `poses` and
  its `dress` table, body.json physique `titan`); the PRUNKSTIEGE (a flight down from
  the vestibule to the lower hall and the Sala Terrena, two flights up the side walls turning in along the north wall to
  meet before the Marmorsaal's door); the MARMORSAAL through two storeys (red marble lower zone, Adnet-red pilasters with
  gilt capitals, white upper zone round the oculi, painted ceiling, chandeliers, battle pieces); the state rooms of the
  bel etage in enfilade (damask, parquet, furnished: audience room, bedchamber, cabinet, the wings' picture gallery); the
  CHAPEL in the south-east pavilion (rose marbling, retable with the altarpiece, painted cupola, pews); spiral stairs to
  the top storeys. The garden (compressed: the site is ~123 x 252 m): the terrace with its flights, the new
  `components/sphinx` (code/tools/archgen/sphinx.py) on the stair cheeks and at the cascade, the upper parterre (lawn panels
  with box broderie and yew cones, vases, side allees between tall hedges, two round fountains), the upper cascade falling
  in steps into the lower basin's SUNKEN COURT (3.6 m deep, `site.dig`), its balustraded rim the garden's end and lookout;
  the Lower Belvedere was left out (added 2026-12-31, below). archAccess: nothing unreached (bel etage 1702 m2 reached, top storeys 770 of 786).
  The bel etage's doors onto the links' terraces are French doors (doors/styles.json `french`, glazed, the windows' width
  and segmental pediment): a doors entry may now say `above` a height (architecture.js doorsOf, additive: the upper
  storey's door, not the one under it). About 190k triangles at detail 4.
- YUNDING TEMPLE, "Cloud-summit Temple" (2026-11-04; NEW ORIGINAL design, code/tools/archgen/yunding.py writes yunding.json,
  its finish and doors; key yunding, period chinese; the docstring is the design document). A Chan monastery climbing
  the cove of a hill in three granite terraces -- a mountain monastery, not a flat palace: one axis climbs 108 steps
  (4 flights of 27 with three landings and lanterns) from a forecourt with a three-bay pailou and a pair of guardian
  lions to the Hall of Heavenly Kings (Maitreya, Weituo, the four kings), flanked by bell and drum towers; the court
  of ginkgos (cloisters, side halls, steles on turtles, incense burner) and the double-eaved, yellow-glazed Mahavira
  Hall on its white platform and moon terrace (Buddha triad on lotus thrones before mandorlas, Guanyin on her rock
  behind the screen, eighteen arhats, coffered ceiling, walls painted with gold xiangyun clouds); side stairs to the
  second terrace and the DOMINANT: a seven-storey octagonal pagoda, 54 m from plinth to finial tip, every storey a
  room with a balcony walked round, timber stairs inside to the top (Buddha in the ground storey under a mantle
  gallery); top terrace: the two-storey sutra library and the Kanyun Ting pavilion. East, off-axis (the deliberate
  break), a walled garden: moon gate, pond with islet pavilion and zig-zag bridge (site pool, carved in the game),
  taihu rocks, the Tingyu Xuan. Module M = 6 m: hall 32.4 x 19.2 (~phi), columns M high, court 44 x 40, pagoda taper
  4.3/7.0 ~ 0.614. New component architecture/components/shishi (a seated guardian lion on its plinth, lofts). About
  257k triangles. No engine or shared-library change. Additive data for its Buddhas: position and statue pose
  `lotus meditation` (dhyana: the arms set by joints, forearms turned in level over the lap -- the `lap` reach crossed
  the two hands in an X) and `lotus earth close`, both in the new dress `monastic close` = outfit `buddha close`
  (wardrobe, chinese) in the new garment clothes/kasaya (the himation's cut ending at the waist: the himation to the
  calves stood a pleated box off the hanging left arm of a seated figure); index: items/hair/ushnisha was missing
  (every Buddha statue threw in the game).
- EL PILAR REWORKED (2026-11-03; code/tools/archgen/el_pilar.py rewritten, writes el-pilar.json, its finish and doors; new
  palettes el-pilar-white, pilar-glaze-grey, pilar-tile, pilar-brick, alabaster, pilar-fresco, pilar-jasper -- added,
  none changed). The plan from OSM (relation 1352311, its building:part ways for the domes and towers) and the Commons
  plans of the church and the Santa Capilla: a 131 x 69 m brick HALL CHURCH on the Ebro, three naves of one height on
  two rows of cruciform piers (seven bays), side chapels between buttress walls, end chapels and vestibules; pendentives
  under the domes and sail vaults ('platos') over the other bays, each closed by an interior so the cupolas are stucco
  and fresco inside. ELEVEN DOMES, each with its lantern: eight small `drum-dome`s over the side naves and two middling
  ones on the axis (Santa Capilla, coro) in glazed diamonds (green/yellow, blue/yellow, white/green), the great one on
  a tall drum with eight buttresses of paired columns, ribbed, in grey-green scales. Hip roofs of buff tile over the
  vaults, lean-to roofs over the chapels, a balustrade with saints. The plaza front: giant Corinthian order, two
  pedimented porticoes and the great niche with the relief; two storeys of windows in stone surrounds. FOUR TOWERS
  (~89 m: brick shaft, clock stage, open arched stage, belfry, balustrades and urns, the copper helm of two lanterns,
  `baroque-helm`), each with a door from the church; the north-west one (San Francisco de Borja) has a street door, a
  `tower-stair` to 54 m and a `lift` marker beside it, and its belfry glazed as the MIRADOR (the real viewpoint is at
  ~80 m). Inside: the Santa Capilla (twelve jasper columns on an oval, the gilt entablature an oval `enclosure`, the
  painted oval dome open in an oculus, the Venida's altar, the pillar with its silver foot and the Virgin under a gilt
  canopy, angels), Forment's alabaster retablo (predella, three niches under canopies, buttresses and pinnacles), the
  coro (marble walls, oak stalls in tiers, organ loft and organ, lectern, Celma's grille), the coreto (stalls, organ,
  Goya's vault), pews, chapel altars; marble floors (compass, checker, opus sectile). The towers' faces toward the end
  chapels are stuccoed by a `within`/`below` rule (no chapel interior reaches them). The `baroque-tower` component the
  old generator wrote is no longer used (left in place). Not modelled: the humilladero, the stone cladding of the plaza
  front (brick here with stone dressings), the real mirador's height.
- MAINZ CATHEDRAL REWORKED (2026-11-03; code/tools/archgen/mainz.py rewritten, writes mainz.json, its finish and doors and,
  unchanged, components/round-stair-tower.json; new palettes mainz, mainz-paint, mainz-vault -- added, none changed).
  The plan is OpenStreetMap's (way 155551498 and its building:parts; the cloister, Gotthardkapelle, sacristy and the
  two Domhaeuser as their own ways), turned 12.7 degrees onto the nave's axis (+z west, +x south), checked against the
  Commons ground plan (File:MZ_Dom_Grundriss.png) for piers, chapels, trefoil and crypt; heights from OSM's parts and
  Wikipedia (nave 13.6 m wide, vault 28 m, ridges 42 m, Westturm 83.5 m). No `base`: the crypt is at the ground's level.
  Built from walls (`seg`/`fl`: a wall on a line, openings by z or x) instead of the old `basilica` component: ten round
  arches a side under five rib vaults over double bays, the blind storey and clerestory under a Lombard band; aisles
  rib-vaulted per arch; the GOTHIC CHAPELS between buttresses (pinnacles) under one copper lean-to a side, the north row
  broken by the MARKTPORTAL's vestibule (three-order surround, bronze doors) between the Dom-Cafe and Dominformation;
  the EAST TRANSEPT as walls (triumphal arch, arm vaults), the crossing octagon with gables and slate tent (~75 m), the
  octagonal dome on squinches, the `gallery-apse`, the two `round-stair-tower`s (38 m belvederes, reached), the hall
  CRYPT (segmental groins on columns) under the raised EAST CHOIR with two flights up from the nave; the WEST TRANSEPT
  (Leichhof portal, three-light end fronts, buttresses), the WESTTURM (Romanesque octagon with dwarf gallery, Gothic
  belfry with clock, Neumann's balustrade, pinnacles, two stone stages, bell helm, lantern, spire, gilt cock); the
  TREFOIL WEST CHOIR nine steps up, choir stalls, three polygonal conchs (`ring` polygon, half-domes, an open dwarf
  gallery each, slate half-pyramids set 0.4 m into the bay's wall so their cut face never shows inside), crossing gables
  with roses, St Martin on horseback, two slender octagonal towers; the sacristy (OSM outline, flat copper). South: the
  MEMORIE (one rib vault, door to the aisle and the west walk), the CLOISTER's three vaulted walks with tracery to the
  garth, the ranges behind them and the DOMMUSEUM storey over all, reached by a two-flight staircase. North: the
  GOTTHARDKAPELLE, a double chapel (lower vaults open in the middle, a spiral in the north-west bay to the upper chapel),
  its apse, the passage to the transept. Finish: banded red sandstone outside, paler dressings, slate and copper, the
  red-ochre paint with white joints inside, pale vault webs, red ribs, sandstone flags, the Domhaeuser plastered white.
  Not modelled: the Nassau chapel, the Domhaeuser's interiors, the cloister's upper vaults, the east crossing's Gothic
  turret detail; the plan is symmetric about the axis (OSM's flanks differ by up to a metre).
  assets/index.json now lists components/equestrian: it was missing, so in game a definition using it (St Martin here,
  Sacre-Coeur's statues) failed with "component is not loaded" -- the lab's loadUses fetched it, hiding that.
- ST PAUL'S CATHEDRAL REWORKED (2026-11-03; code/tools/archgen/st_pauls.py rewritten, writes st-pauls.json and its finish;
  new palette thornhill-grisaille -- added, none changed; no engine change). The old model was a `drum-dome` and a
  `portico` on a box-ish cross with nothing walkable above the floor. The plan now is OpenStreetMap's (way 369161987,
  turned onto the church's axis: dome centre at the origin, west front +z, north -x) with the inside from Remi Parr's
  engraved plan (Yale Center for British Art, on Commons) and Wren's plan and section: the outer walls one `enclosure`
  on the 28-point outline (basement with the crypt's windows, the lower storey's round-headed windows with keystones,
  the upper storey -- the SCREEN hiding the aisle flats and the `flyer`s behind it -- with alternating pediments; an
  order on each storey, balustrade along the head); nave and choir arcades (`wall` tiers: arch per bay, clerestory
  lunette), transverse arches, `pendentives` and saucer domes in every bay of nave, choir and transepts and smaller ones
  in the aisles; the CROSSING an octagon `enclosure` (four great arches, four diagonal ones, crypt arches under), the
  Whispering Gallery (walked ring, balustrade), the inner drum (32 bays: windows in threes between niches), the inner
  dome with its oculus; outside the podium, the PERISTYLE of 32 columns with every fourth bay filled, the STONE GALLERY
  on its entablature, the attic, the lead outer dome (pointed, ribbed), the Golden Gallery and the lantern
  (`domed-tower`, `atop` the dome) with the gilt ball and cross at 111 m. West: the portico in two storeys of paired
  columns (six pairs, four over) under the pediment with St Paul, Peter and James; the two baroque towers (plinth with
  the clock in the south-west one, belfry with paired columns, chamfered stage, ogee lead cap, gilt pineapple); the
  four Evangelists. The transepts' half-round porticoes under half domes, the apse in two storeys under its half dome.
  Inside: chairs, Gibbons's stalls, the organ, the baldacchino on four Solomonic columns (`twist`), Nelson's tomb in the
  CRYPT under the whole church (pier grid), reached by a dog-leg stair from the south transept. THE WAY UP: a spiral in
  the south-west corner block from the floor to the lead flats round the drum; a door through the podium into a SHAFT
  in the drum's wall (its outer skin stands 0.45 m out of the drum, behind the peristyle: a spiral needs 1.45 m radius
  for the walker in 0.2 m wall cells), a door from it onto the Whispering Gallery and a spiral up it (100 steps) to a
  door onto the Stone Gallery; the GEOMETRIC STAIRCASE (open-well spiral) in the south-west tower to its upper floor
  and the door onto the portico's upper loggia. archAccess: every floor reached but slivers inside the 2.2 m outer walls
  (the base under a solid wall's bottom face looks like a floor). Finish: pale Portland ashlar, rusticated basement, lead
  roofs and domes, gilt ball, cross, pineapples and baldacchino; inside pale stone, the choir's saucers and pendentives
  in gold mosaic, the apse's half dome gold-ground, the inner dome a grisaille arcade (mosaic `wall arcade` in the new
  palette), black-and-white marble floors with a compass under the dome. Not modelled: the Golden Gallery is not walked
  (no stair inside the brick cone), the Library and Trophy Room, the transepts' steps are straight flights (the real
  ones fan round the half rounds), the upper order is Corinthian (Composite in the real one).
- GRAND PALACE, BANGKOK (2026-11-03, NEW: code/tools/archgen/grand_palace.py on the new Thai library code/tools/archgen/thai.py;
  writes assets/architecture/grand-palace.json, assets/finishes/grand-palace.json, assets/doors/grand-palace.json and the
  eleven components thai-gable, thai-hall, thai-cross, thai-roof, thai-spire, chedi, prang, thai-wall, thai-gate,
  yaksha, seated-buddha). The plan comes from OpenStreetMap (way 23482754 the palace wall, relation 10124 the cloister,
  23482983 the ubosot, 23482991-98 the eight prangs, relation 18593471 Chakri, 82541999 Dusit, 205631558/82538505/229772447
  Maha Monthien), checked against the labelled Commons plans of Wat Phra Kaew and the Grand Palace. +z is north, +x west.
  - THAI KIT: a roof is stacked tiers telescoped along the ridge (each end piece a step lower), green-glazed eaves, every
    gable a `thai-gable` (na ban, bai raka serrations, chofa horn), halls on a stepped platform with pillars round, a
    cross plan (`thai-cross`) for the prasats with a `thai-spire` at the crossing; `chedi` (stepped base, lotus rings,
    bell, rings, spire), `prang` (redented tower in bhumis, a cheap `lean` variant), merloned `thai-wall`, `thai-gate`
    (prang or crown over the arch).
  - WAT PHRA KAEW: the ubosot on its terrace, three doors each end, sema shrines round, the EMERALD BUDDHA (jade green) on
    a gilt altar of four stages under a canopy, painted walls and a starry ceiling inside; the upper terrace with the Phra
    Si Rattana Chedi, the Mondop, Phra Thep Bidon and the Angkor model; the eight prangs in porcelain, each its colour; the
    cloister (galleries walked round, the Ramakien murals inside) with its gates, the twelve yakshas each in his colour,
    the salas, bell tower, Wihan Yot, Hor Phra Nak, golden chedis.
  - THE PALACE: Chakri Maha Prasat (neoclassical.block wings and centre under three Thai spires; its doorways' glass
    taken out after the call so the doors walk), the Dusit Maha Prasat (cross, spire, throne inside), Aphorn Phimok,
    the Maha Monthien group (Amarin Winitchai with its throne and busabok, Phaisan Thaksin, Chakraphat Phiman), the
    Boromphiman, Sitalaphirom in the Siwalai garden, the walls and forts, gates, lawns, paving.
  - THE OUTER COURT'S BUILDINGS (offices, museums, the ranges along the walls), first plain prisms -- flat-topped grey
    boxes, some as tall as the cloister's roofs -- now: each OSM outline turned to its own axes (its longest side) and
    cut greedily into the largest oblongs it holds (0.5 m cells, none under 3 m), each oblong a windowed `enclosure`
    (one storey to 6 m, two to 11, three from 12; a window every 5.2 m; string courses and cornice) under a hip roof
    of red tiles (the Middle Court's lesser halls glazed orange, Sala Sahathai Samakhom under a `thai-roof`). The five
    big outlines (north range, textile museum, Sala Luk Khun Nai, the Royal Household Bureau, the Emerald Buddha
    museum) are engine `court`s on their quadrangle -- a ring of rooms round a courtyard, a gate in -- the rest of
    their outline cut into wings. Probes 0.9 m out of every face blank the windows where another building or a wall
    stands against it; a door goes where a probe 3 m out is clear too (two on a big wing), so every wing is walked.
  - Every hall is walked inside (archAccess: 6 small regions unreached, 135 m^2, ledges of chedis, a platform course
    and a strip of the wall's plinth under a range's eaves). 3075 parts, ~432k triangles (382k before the outer
    court's buildings had windows and courts; merlons now 2.6 m apart, the bai raka's fins 4 a side) -- heavy.
- STIFT MELK REBUILT (2026-11-03, code/tools/archgen/melk.py, which now writes its finish and assets/doors/melk.json too): the
  old model was one court block, a church and a curved terrace. Now on OpenStreetMap's plan (way 41656763 the abbey,
  303398928 the church, the building:parts 827142334..827142370, the courts' ways), turned so the axis (7.1 degrees off
  east) is x, z south, the dome's centre the origin; dimensions from de.wikipedia "Stift Melk" (320 m axis, Praelatenhof
  84 x 42 m, the 196 m Kaisergang on the first floor) and austria-forum (towers and dome 64 m), heights read off the
  Commons photographs. Note the Library is the NORTH pavilion and the Marble Hall the SOUTH one.
  - WINGS: every range is one `enclosure` on its OSM outline (the two arms splayed 9 degrees) with storeys of 6.0, 4.6,
    4.4, 4.0 m to 19 m eaves, a window every 3.9 m centred per face; where two wings meet (versailles' scheme) both faces
    are blind, their courses cleared, a doorway through both on each storey and an `interior` strip between the walls'
    middles. Hipped red-tile roofs over each wing's middle line, pedimented Zwerchhaus fronts on the pavilions and the
    courts' axes.
  - INSIDE: the Praelatenhof's wings and the Kaisertrakt have slabs on every storey, a corridor wall along the court
    side (the KAISERGANG) with a door into every room, partitions with an enfilade by the windows; the KAISERSTIEGE in
    the west wing's south end is a dog-leg `staircase` per storey (each its own part) round a balustraded well. The
    LIBRARY (walnut, parquet, a gallery round three sides at the second floor up a `flight`, Troger's ceiling), the small
    library and the WENDELTREPPE (`spiral-stair` r 2.05 to the ground, the door to the Kolomanihof); the MARBLE HALL
    (marbled walls, rose marble floor); between them the ALTANE, a `range` whose walked roof meets both halls' doors at
    the principal floor, balusters on both edges, the great arch through it with its columns.
  - THE CHURCH, built in fulda.py's frame and turned in (a helper rotates every `at`; a prism's plan stays local, its
    yaw carries it): `twin-tower-front` (Tuscan + Corinthian storeys, three portals, no pediment but an attic with
    Christ and two angels, Peter, Paul, Michael, the guardian angel; clock stage with dials, chamfered belfry, ONION
    helms with two lanterns, 65 m), the nave as `baroque.basilica_body` (its aisles the wall-pillar chapels, their outer
    walls given two window tiers by overriding faces 1/3 after the call), the EMPOREN as prisms over the chapels with a
    `spiral-stair` up to each, the transept, crossing piers and arches, `pendentives`, `drum-dome` (with its `interior`)
    to 65 m, the presbytery with a gilt retable, the monks' choir with a little helm, slate roofs, pews and altar zones.
  - SPIRAL STAIRS NEED ROOM: a spiral of r 1.15 (newel 0.28) was climbed only a quarter turn -- its railing at the
    outer edge falls in the same 0.2 m wall cell as the walker's rim on the walking line. r 1.45 / newel 0.25 is climbed;
    and of two stairs mirrored across the nave the north one was only climbed with `hand: "left"` (mirrored too).
  - TORWARTLHOF: the gate building between two bastions (prisms walked on top, balustrades, a `flight` up to each from
    the court), Leopold and Koloman by the gateway, the round tower with a helm; the Kolomanibrunnen
    (roman_baroque.fountain) in the Praelatenhof. archAccess: every court, storey, the halls, the Library gallery, the
    Emporen, the Altane walk and the bastions reached; unreached only the fountain's basin and the towers' ledges.
    Not built: the towers' and the outer ranges' upper floors, the rock and the town below (the site is a flat base).
- ST ISAAC'S REBUILT (2026-11-03, code/tools/archgen/st_isaacs.py, which now writes its finish too): the old model was a
  60 x 76 m box with four identical porticoes and round colonnaded drums for belfries. Now from the ground plan
  (Commons "File:Plan of St. Isaac's cathedral.png", scaled to Wikipedia's 111.3 x 97.6 m over the steps; OSM relation
  3229838 for proportions and orientation; the Commons cross-section and south-front photographs for heights). Frame: +z
  the west (entrance) front, -z the altar, +x south (St Isaac's Square), -x north (the Neva).
  - OUTSIDE: a granite podium 1.8 m (nine steps) under a 52.8 x 90.3 m body of grey marble, a giant Corinthian order
    through two storeys of windows, an attic to the flat roof walked at 33 m, balustrades round it. Porticoes of 17 m red
    granite monoliths: north and south of sixteen (eight in front, two rows of four behind columns 1, 3, 6, 8 -- the
    plan's Pantheon layout, extra `colonnade`s under the `portico`'s pediment), west and east of eight, each on its own
    `crepidoma`; bronze reliefs on the tympana (finish: `stone/candi reliefs` in a bronze palette). Four corner towers
    against the flanks beside the north and south porches: the NW and SE ones (the plan's two spirals) hold
    `tower-stair`s from the porch to the roof, all four have a door at their foot and one onto the roof; on each a square
    belfry -- an arched core, columns paired at its corners, crossed pediments, a small gilded `drum-dome` with a ribbed
    lantern and cross (to 54 m). The stylobate ring to 43 m is the visitors' colonnade walk, a flight up from the roof on
    the east axis; the `drum-dome`: R 11 (22 m inside), 12 windows, 24 columns of 14 m, Hermann's 24 angels over them on
    the balustrade, the attic, a plinth, the gilded dome 25.8 m across with 24 ribs, the colonnaded `ribbed lantern`, the
    cross at 102.0 m (0.5 over the real one). 40 bronze statues (12 apostles on the pediments, 4 lamp angels on the attic
    corners, 24 angels), under statuary.LIMIT.
  - INSIDE: pier lines (`wall`s 3.5 m thick) and cross walls with their arches set out a central nave and two side naves
    under barrel vaults (each in lengths from wall to wall), the north-south arm through the crossing, pendentives under the
    drum; the west bay behind the great door; the iconostasis across the nave -- a screen with the royal doors and the
    deacons' doors, six malachite columns (9.66 m) and two small lapis ones by the royal doors, a gilt entablature -- on
    a solea; behind it the sanctuary with the altar and the stained-glass apse window, a chapel either side (doors from
    the side naves). Finish: floors of grey, pink and cherry marble (`floors/opus sectile`), white marble walls, the
    piers white framed in pink, white-and-gold `painted/caisson` vaults and dome.
  - CHECKED: asm 261 parts, 84.7 k triangles; archAccess reaches the whole church floor, the porches, both stairs, the roof
    walk (2860 of 2863 m2) and the colonnade walk (331 of 335 m2). Left unreached: the main entablature's top at 22.9 m
    (four ledges of ~39 m2 under the attic cornice -- ornament). Two lessons: the analysis counts a floor INSIDE A THICK
    WALL as unreached when something else's underside (a vault running through the wall, a neighbour's string course)
    is the next surface over it -- split vaults at the walls and keep a course off a face buried in another block
    (`courses.skip`); and two enclosures overlapping their walls left such cells too: the towers now stand against the
    body's face, not into it.
  - NOT BUILT: the portico ceilings' coffers, the inner galleries, the crypt; the iconostasis' icons are a repeated
    mosaic, the dome's Bryullov painting a caisson pattern; the drum's columns stand on the walk with no pedestals.
- SACRE-COEUR REBUILT (2026-11-03, code/tools/archgen/sacre_coeur.py, which now writes its finish; new code/tools/archgen/horse.py ->
  components/equestrian.json). The old model was a 120-line Greek cross of guessed sizes. Now from OSM (way 23762981 and
  its building:parts: the arms' eaves 24 m and ridges 33 m, the corner drums 33 m, small domes 46 m, the porch's statue
  piers 13 m, the campanile), Wikipedia (en/fr: 85 x 35 m, the dome ~83 m, the campanile 84 m, the apse mosaic 475 m2) and
  the Commons plans ("Plan de la Basilique du Sacre-Coeur de Montmartre.jpg", "Sacre-Coeur-de-Montmartre plan roofs.png").
  Frame kept: +z the front (south, toward Paris), the origin at the dome's centre.
  - OUTSIDE: four barrel-vaulted gabled arms round the 16 m crossing, gutter walks along their wall heads; four corner
    towers over sail-vaulted bays, each with an octagonal `drum-dome` (pointed, ribbed lantern); the great `drum-dome`
    (16 windows, attic, pointed egg dome with 16 ribs, the colonnaded lantern, the gilt cross at 88.9 m) over a gallery
    storey with the open 48-arch outer arcade and the inner gallery; low aisles under flat roofs; the long choir, the apse
    with its half dome and roof, the ambulatory and six half-domed radiating chapels (the axial one the campanile's
    foot); the square campanile (string courses, belfry with the Savoyarde in a bell frame, buttress pinnacles, the top
    stage and its small dome); the porch of three arches with a balustrade, the two bronze equestrians (Saint Louis west,
    Joan of Arc east: the new `equestrian` component, a horse in lofts as the stag is, the rider a seated `statue`
    marker) on plinths run forward of the piers, the Sacred Heart in its niche on the gable, the turrets beside it; the
    parvis and the great flight.
  - INSIDE: the crypt under the whole church (piers, arches through every wall, the chapels' crypts, a door out on the
    west), the church floor (nave, transepts, crossing, aisles, corner bays, choir, ambulatory, chapels), `interior`
    markers for crypt, church, nave/vaults and campanile. The climb: a `round-stair-tower` in the back west angle to the
    choir-aisle terrace, the gutter walks to the deck round the drum, a second turret against the drum to the outer and
    inner galleries at 48.5 m.
  - FINISH: white travertine (carrara ashlar) outside, limestone ashlar inside, flagstones in the crypt and opus sectile
    above; gold mosaic on the choir barrel and apse wall, the half dome one picture (`mosaic/wall deesis`, `map:
    meridian`, `count: 2` -- one tile over the half round, `offset` its foot on the springing; Merson's Christ with the
    Virgin and Saint Michael is a Deesis-like group); stained glass (roses, saints, medallions); bronze; gilt cross.
  - CHECKED: asm 278 parts, 78.8 k triangles; archAccess: the ground/crypt 2475 of 2685 m2, the parvis 669 of 670, the
    church floor 3115 of 3154, the high terraces 719 of 721, the galleries 147 of 147. Left: six crypt-floor pockets of
    8-15 m2 inside the 2.85 m arm walls between their arches (the thick-wall artefact St Isaac's notes).
  - NOT BUILT: the dome's double shell and the stair between them, the real climb's route (the turrets are a plausible
    one), the aisle roofs as walks, the mosaic's own figures, the organ, the Joan/Louis statues' real poses (both ride
    with a raised sword).
- QASR AL-NUR, "Palace of Light" (2026-11-04, ORIGINAL; code/tools/archgen/qasr_al_nur.py -- its docstring is the design
  document; writes architecture/, finishes/ and doors/qasr-al-nur.json; new palette `persian-buff` in
  patterns/palettes.json). A Persian/Moorish garden palace on one 245 m axis, organised by water and light, on a 1.2 m
  platform; module the bay B = 4.5 m (courts 7x12, 7x7 and 14x14 bays), storeys 5.6 + 4.6, iwans ~1:2, pishtaq frames
  ~1:sqrt2, the great dome's crown = 1.618 x its pishtaq's 30 m. Frame: +z the front (south), origin the pavilion.
  - SEQUENCE: street flight -> entrance pishtaq (18 x 25.5, muqarnas hood) -> domed vestibule with two-storey porters'
    lodges (dog-leg stairs to the galleries and roofs) -> Court of Water (two-storey riwaqs, jali galleries, walked
    roofs, the 7 x 40 m reflecting pool mirroring the gate pishtaq, two wind-catchers) -> four-iwan court (octagonal
    fountain, plane trees; the hammam -- lantern hall, hot room, two cells, glass-light bulbs, chimney -- off the east
    iwan, the tall-drummed library off the west: the deliberate symmetry break) -> chahar bagh (sunken parterres, cypress
    rows, four channels, the domed octagonal pavilion on its island, talar walks, round corner towers) -> terrace and
    minarets -> audience hall: cross of barrel arms round a 32-rib onion dome on a jali drum (crown ~51 m), inner
    pointed dome, four corner rooms with spiral stairs to the upper rooms and roof, throne dais, divans, carpets.
  - FINISH: buff brick outside, turquoise and cobalt domes, zellige dadoes and stucco inside, marble floors and copings,
    gold on finials and the throne. The tile in a HIERARCHY (2026-11-04 second round): every pishtaq front is a banna'i
    field on the piers (new `tiles/bannai`: brick with glazed lozenges), a cobalt girih border inside the corner shafts
    and under the top, a large haft-rangi panel in the spandrels, a white-on-cobalt kufic band across the top and round
    the sides (new `tiles/kufic band`), the recess within tiled; frames' sides and backs brick. The four-iwan court: large
    arabesque field, niches lined in girih, a kufic frieze, a storey band, marble dado; its outer faces brick under a
    frieze. Minarets banna'i with kufic and girih bands; wind-catchers brick/banna'i with bands; hall fronts tiled in
    the middle, banna'i wings. The hierarchy is built as THIN SKIN PARTS (section 6b of the generator: 4 cm panels a few
    cm proud -- each pishtaq's spandrel, field, border, border head, inscription and its returns, flanks and cap; the
    hall fronts' piers and band; ring bands on the minarets; a band box on each wind-catcher), matched by name: a band
    or region done with above/below/within puts a cut line through EVERY triangle of the building at that height
    (finish.js), and the first version of this hierarchy so made took the finished mesh from 365 k to 840 k triangles;
    as skins it is 377 k. The court bands reuse the Court of Water's heights for the same reason.
  - PERFORMANCE: in game the palace adds 29 draw calls (475 -> 446 with its meshes hidden, the view over the hall; the
    rest is the world in that view): its finish merges into a handful of material meshes; the rest are the 9 water
    jets (each flow jet is its own mesh in index.html -- cut from 17 to 9). Compare the Imam Mosque 19, the Grand
    Palace 102.
  - CHECKED: asm 685 parts, 110 k triangles (377 k finished); doors 13 (26 leaves), no warns; archAccess: every floor, gallery, walk
    and roof terrace reached (the court ranges' walks through a gap in their breastwork from the arcade roofs; the
    lodges' upper stair runs to the walk's top) -- left only the minarets' corbelling (ornament, 8.5 m2 at 39 m).
  - NOT BUILT: the double dome's interstitial stair, the town, service courts; trees are simple masses; the hall's
    muqarnas are the pishtaq component's, no stalactite vaults inside.
- US Capitol: bronze has no patina option (shell.js STONES). (Freedom's globe was fixed 2026-11-03: the tholos's `globe`
  is now a full sphere of `globeR` -- `lanternR * 0.18` in drum-dome.json, 1.0 m on the Capitol -- on a collar, sunk 0.165 R
  into it, with a band at 0.715 R; `tholos_heights` counts it, so Freedom still stands on its top.)
- Fulda: no oculus into the lantern, statues on pedestals (no blind-niche primitive). (`portals: three` exists now -- an opening's
  `when` -- but Fulda keeps its one portal: the sources found did not settle whether its towers have doors.)
- Frauenkirche: the portal is a deep recess in the porch, not one fifth of the tower's height.
- St Peter's: no curved central flight; one colonnade saint dropped by the 50-statue cap.
- Albrechtsburg: no Bischofsschloss (and its round white tower); one straight flight up from the town.
- Parliament: no hip/ridge finish selector for lead ridges; 8 courts, not 10. (The LIONS are there now: a pair of
  `components/couchant-lion` on plinths either side of the main stair's foot, facing Kossuth Square -- a stone lion lying
  with its head up and its forepaws out, carved in lofts as the Sphinx is: body, folded haunches, forelegs, the mane's ruff
  down over the chest, head and short muzzle, the tail round the flank; `S` its length, `plinthH`; code/tools/archgen/lion.py.
  The statues are people only, so a lion is architecture, not statuary.)
- `local/pregen/` was not rerun.
- ZWINGER REBUILT (2026-11-03, code/tools/archgen/zwinger.py): the plan is OpenStreetMap's (ways 192745237 Langgalerie,
  192745235 Kronentor, 23039959 Wallpavillon, 192745254 Glockenspielpavillon, 23039960 / 192745244 / 23039962 / 192745236
  the corner pavilions, 3278037 / 192749266 / 243012354 the Bogengalerien, 3278006 Sempergalerie, 148734764 Nymphenbad,
  242553936 Zwingergraben) turned into the model frame and made symmetric, checked against the 1755 plans on Commons
  (GrundrissZwinger1755NaturalienGalerien / ...Obergeschoss). THE FRAME WAS MIRRORED before: +x now points to the
  Glockenspielpavillon (bearing 122 degrees), the Wallpavillon at -x; +z is still the front, the Kronentor and the moat.
  - LEVELS: the court at 0; every gallery and pavilion floor at 1.05 (the raised walk, four steps, along the Bogengalerien;
    steps at the doors elsewhere); the galleries' walls 8.6, their flat roofs the TERRACES at 9.2 -- walked all round the
    court (Langgalerie, through the Kronentor's open stage, the four Bogengalerien), and level with the pavilions' upper
    halls, the rampart behind the Wallpavillon, the terraces to the Sempergalerie and its upper floor.
  - PIECES: the court (gravel, the four L lawns, four quatrefoil basins with jets, the long basins and wall fountains
    under the Langgalerie, lawns in the apses); points enclosures for the Bogengalerien (a straight run and a 7-bay
    quarter circle each; openings chosen per edge tag); corner pavilions with a dog-leg `staircase` beside the outer wall
    and the upper floor slabbed round its well (railed), a front terrace and perron, copper mansards; the Wallpavillon's
    grand stair (one flight in through the middle arch, the grotto landing, two arms back to the festival hall), Hercules
    on the roof; the Glockenspielpavillon's passage, stair and forty bells (bell-profile domes on gilt frames); the
    Kronentor's gate storey, open Corinthian stage, onion and gilt crown (`components/domed-tower`), `components/bridge`
    over the moat; the Nymphenbad (a `solid` range wall round its apse, four cascade falls, the basins, the steps down from
    the Franzoesischer Pavillon); the Sempergalerie (rusticated ground storey, Corinthian upper one, halls / spine /
    cabinets with doors in line on both floors, a dog-leg stair per wing, the passage and the domed hall over it --
    `components/drum-dome`); the rampart (lawn top, balustrade, the shell fountain).
  - MOAT: the Zwingergraben is now the definition's `site.moat` (a `pool` with OSM's shore, kept clear of the
    Langgalerie's outer face); architecture.js no longer hard-codes `moat` for `zwinger`.
  - CHECKED: asm 382 parts, 163 k triangles; archcheck clean; archAccess reaches 14651 of 14671 m2 at the court, 4306 of
    4343 at the raised floors, 1744 of 1828 in the Sempergalerie's ground floor (left: two strips of its passage floor
    under the walls) and 7233 of 7288 on the terraces and upper floors.
  - LESSON: a `staircase` stands CENTRED on its placement (build.js: z to the right of the heading, -w/2 .. w/2), while a
    `flight` spans local z -w .. 0 -- place a staircase by its foot's middle, a flight by its corner.
  - NOT BUILT: the Polish crown's eagles are pinnacles, the crown a small gilt onion tower; Permoser's sculpture is
    statue markers only (no herms, no cartouches); the perrons are straight flights; the annexes behind the corner
    pavilions are plain blocks; the Nymphenbad's grotto niches and the Semper passage's coffering are plain.
- SCHLOSS MORITZBURG REBUILT (2026-11-03, code/tools/archgen/moritzburg.py, which now writes its finish too; the old model
  was a `court` with domed-tower components on a rectangle): the plan is OpenStreetMap's turned into the castle's own
  frame (+x east, +z south = the causeway, origin the middle of the four towers; relations 20405783 castle, 20408145
  terrace, 124276 lake/island; ways 246775517/521/529/533 towers, 246775488 chapel), heights from OSM and photographs
  (Commons: the south-west view 2005, the "Above the Moritzburg Castle" aerials), rooms after de.wikipedia and the
  SBG/museum-digital descriptions.
  - OUTSIDE: the main body (13 axes, the Mittelbau's five with the portal, the south balcony and the halls' tall
    arched lights) between the two wings; four 24-sided round towers of the same four storeys (TT 5.0 + 4.8/5.4/4.6/4.2,
    cornice 24) under red bell caps with two rings of oeil-de-boeuf dormers, white octagonal lanterns, copper caps,
    gilt vanes; the chapel risalit (west: tall arched windows, oculi, side wings, mansard, slate Dachreiter with an
    octagonal clock stage and `baroque-helm` with two lanterns and the needle spire to 43 m); the Speisesaal risalit
    (east, hipped roof); red mansards with dormers, the Mittelbau's high hip (ridge 34), lead flat between the ranges;
    white lesenes between the axes over the ground floor. The TERRACE (5 m, grey sandstone, OSM's outline) with vault
    doors and windows, a balustrade with piers, vases and 15 statue markers (huntsmen, Diana, putti) at the ramp and stair
    heads, the north and south ramps (sloped prisms, setts, parapets), the four curved stairs down the lobes (three
    flights each with landings, OSM's steps), the two Piqueurs on pedestals at the south ramp's foot. The ISLAND (OSM
    polygon, quay walls into the water), gravel walks, 144 trees, 8 guardhouses, boat landings (water stairs) in the
    east and west coves, the south bridge and causeway, the north footbridge.
  - INSIDE: vaulted entrance halls on the axis; on the principal floor the Billardsaal, Steinsaal and Monstroesensaal
    (two storeys each, no floor at the second) and the Speisesaal in the east risalit, with 97 red-deer trophies
    (`bars` antlers on boards); the chapel (one room, altar and retable, pews) with the princely gallery on the principal
    floor entered from the west wing; the Federzimmer's bed in the west wing; enfilade doors in the wings, cross walls
    with doorways through the ranges, rooms in the towers; two dog-leg `staircase`s (one part per storey) where the
    light wells are, every floor slabbed round its well. Finish: ochre plaster, white trim and lesenes, red beaver-tail
    roofs, grey sandstone terrace, flags/parquet/marble inside, red and brown leather hangings in the halls, sandstone
    Steinsaal, assets/doors/moritzburg.json re-pointed at the portals, the risalit's door and the guardhouses.
  - LAKE: the doc's `_moat` is now a `pool` (OSM's shore, the causeway notched out, the island as `islands`, 270 x 330
    site, `site.origin`); architecture.js's `moritzburg` entry spreads `_moat` instead of copying hw/hd/w (one line).
  - CHECKED: asm 365 parts, 200 k triangles; archAccess: nothing unreached, every probe (portal halls, the four halls,
    chapel and gallery, towers, all storeys of both stairs, terrace, ramps, lobe stairs, island, guardhouses, boat
    landings, causeway) reached; lab views with finish clean, no console errors.
  - LESSONS: `baroque-helm`'s lantern takes the helm's `sides` -- at 24 sides its arches (LR * 0.62) are wider than a
    face and assembly throws, so the towers' caps are built from the same stages by hand (sides 24 bell, 8-sided
    lantern). An enclosure's walls stand INSIDE its rect (inner face T in) while a `wall`'s `at` is a face -- offset it
    by t/2 for a wall centred on its line. Openings in one tier must not overlap in plan: an oculus over a tall window
    needs a tier of its own.
  - NOT BUILT: the light wells and the D-shaped sunken courts of the terrace; the curved stairs are straight flights;
    the causeway stops after 35 m; the upper storeys' room plans are inferred; the Federzimmer's place is assumed.
- TOPKAPI PALACE REBUILT (2026-11-04, code/tools/archgen/topkapi.py, which now writes its finish and assets/doors/topkapi.json
  too; the old model was the ceremonial core only, placed by eye): the plan is OpenStreetMap's (Overpass 2026-11-04)
  turned into the palace's own frame: +x along its axis, azimuth 27.3 deg (Imperial Gate -> Sarayburnu, measured off the
  kitchens', the Divan's and the gates' edges), +z azimuth 117.3 (the Marmara, the kitchens: the front the game turns to
  the meadow), origin the Gate of Salutation's outer face on its passage (41.011320 N, 28.983128 E). Ways: 335415778
  palace outline, 335402649 Gate of Salutation, 32396096 kitchens, 103907772 Divan, 335402671 its portico, 335402653
  Tower of Justice, 335402652 Outer Treasury, 1396051571 NW portico, 32396154 halberdiers, relation 4743322 Harem (and
  its courts 335402648/645/686), 32396111 Gate of Felicity, 103907818 Audience Chamber, 32396231 Library of Ahmed III,
  32396236 Mosque of the Agas, 335402654 Conqueror's Pavilion, 32396205 Holy Mantle, 32396296 Baghdad, 969327995 Revan,
  335415776 Circumcision Room, 1272157518 Iftariye, 194486642 Sofa Kiosk, 32396254 Mecidiye, 335364925 Imperial Gate,
  relation 4742554 Hagia Irene, 335364924 the mint's wall, 103339336 Sur-i Sultani (all ids in the generator's `OSM`).
  Ground from SRTM 30 m (opentopodata): Imperial Gate 44 m, courts 52-55, the lower Fourth Court and Mecidiye 40-44.
  Sourced from en/tr.wikipedia (Topkapı Sarayı, Adalet Kulesi, Bağdat Köşkü): the Divan's three domes, the treasury's
  eight, the kitchens' ten halls with twenty chimneys, the Audience Chamber's 22 columns, the library's Greek cross on a
  basement with twin stairs, the Baghdad Kiosk's domed octagon in its colonnade. Heights estimated from Commons photos
  against OSM's widths (no source gives them): Tower of Justice 44 m over the court (shaft 25, marble stage 7.5, cap
  10), the Gate of Salutation's towers 25 (shaft 14.5, cap 10.5) on a 10.5 m crenellated wall, Imperial Gate 16.5,
  porticoes' columns 4.6, ranges 8-11, Harem 12, Hagia Irene's main dome 15 m across, 35 m up.
  - SITE 704 x 242 m (x -329..375, z -135..107; bbox-centred, no `site.origin`). THE GROUND in three levels: y 0 the
    Imperial Gate's (the game's); the FIRST COURT a sloped prism (`slope`, walked) rising 8 m over the 330 m to the Gate
    of Salutation, with the road (a ribbon kept north of the mint's wall, which reaches z -1.4 at x -121), 60 plane trees
    and Hagia Irene in its own yard at y 0 behind a retaining wall (the court's outline notched round it); the PLATEAU
    PT 8 on OSM's palace outline (Second and Third Courts, the Harem), its faces the terrace walls; the MARBLE TERRACE
    at PT (Baghdad, Revan, Circumcision Room, Iftariye, the pool) and the LOWER GARDEN PL 3 (tulip garden, Sofa Kiosk,
    Mecidiye, Sofa Mosque, everything east of the Fourth Court's wall line) -- all clipped from the one outline by
    half-planes (Sutherland-Hodgman in the generator), two stairs down (from the terrace by the Sofa Kiosk, from the
    Third Court's corner).
  - BUILDINGS at their OSM places and sizes: the Imperial Gate (41 x 15 m block, the deep arched niche) in the
    crenellated Sur-i Sultani; the Gate of Salutation's two octagonal `conical-tower`s 18.35 m apart, its hall, guard
    rooms and court portico; the Second Court's porticoes (kitchen side 30 bays, Felicity side, the NW portico turned
    5.6 deg as OSM's roof, the Divan's with its wing before the tower), two paths, cypresses and planes; the kitchens
    as two back-to-back `domed-arcade` rows of ten (B 9.85: 99.3 x 22.0 m against OSM's 105.6 x 21.4) behind the court
    range and the kitchen street, the confectionery's five domes, the larders; the Divan (3 domes, B 8.9 in OSM's 26.6 x
    11.8), the Outer Treasury (2 x 4 domes, B 8.1), the halberdiers' range; the HAREM as massing: three prisms split
    at its courts (each court a `well`), two storeys of windows, ten great and small lead domes, chimneys, a tower; the
    Gate of Felicity's range and domed canopy; the Audience Chamber (`ottoman-kiosk` 19.5 x 17.4, gallery 3.5 + eave
    2.4 = OSM's 31.3 x 29.2 outline as its eaves); the Library (cross, basement 1.6, dome, porch and two flights); the
    Mosque of the Agas turned to Mecca as OSM has it, with its minaret; five dormitories with porticoes; the
    Conqueror's Pavilion with its 14-arch loggia over the Marmara and four domes; the Holy Mantle's four domes and
    porch; the Baghdad Kiosk (kiosk with dome, turned 10.3 deg, 25.8 x 24.8 against OSM 26.3 x 24.9), Revan, the
    Circumcision Room, the gilt Iftariye; Sofa Kiosk (two timber storeys), Mecidiye (two storeys of round-headed
    windows), the Sofa Mosque and minaret; pools from OSM.
  - FINISH (style kept): lead on every dome, cap, roof and flat; painted sachak soffits; almasik on the kitchens and
    treasury; limestone gates and towers, the Tower of Justice's stage marble above 25 m; marble columns, arcades,
    terrace and kiosk walls; Iznik and kalemisi inside the Divan and the kiosks; Hagia Irene brick; lawns per court by
    `within` rects on the one plateau prism.
  - CHECKED: 195 parts (543 assembled, 3454 instances), 161.7k triangles (old 57.5k), 70 door leaves; archcheck (with
    finish) no findings; archAccess (cell 0.5) nothing unreached, every probe reached: Imperial Gate, road, Hagia
    Irene and its atrium, gate hall, Second Court and paths, Divan and portico, kitchen portico, range, street, both
    kitchen rows, confectionery, both treasury rows, the Felicity passage and canopy, Audience Chamber and gallery
    (8.45), library (9.6) and porch, Third Court, Holy Mantle porch, Conqueror's Pavilion and loggia, marble terrace,
    Baghdad (8.6), Revan (8.5), Circumcision (8.4), Iftariye, lower garden (3.0), Sofa Kiosk, Mecidiye, both stairs,
    dormitories. index.html?monument=topkapi boots (ready, no error); views from four sides clean.
  - LESSONS: a `wall`'s openings are measured from its START, not its middle (an enclosure face's are from the
    middle) -- the gate wall's passage at -0.1 threw "runs past the end of the wall". A `ring` with `place` is N bays
    round each place, not one drum per place (cheap enough for drums under domes, but each bay is a part instance in
    the float check). A flat prism's top is `floor` to the finish, never `roof`: lead slabs need a rule without
    `surface` (or surface floor). A prism `well` comes with a landing railing unless `railing: false` (4k triangles
    each round the Harem's courts). Closed courts (the Harem's, the tops under Hagia Irene's domes) are flagged
    unreached unless covered by a `flatRoof` slab -- a 10 cm paving slab marks them seen-not-walked. Build order
    matters for the float check: a portico on a base prism must come after it.
  - ROUND 2 (after the 2026-11-05 review, plan fidelity 8/10): (1) the MARBLE TERRACE is one L-shaped prism on the line
    its buildings give (OSM draws no outline): the Golden Horn edge at z -54.6 just behind the Circumcision Room and
    the Iftariye (which now stands on the edge), round the Baghdad Kiosk's iwans on its corner, down to the Sofa
    Kiosk's front and round the Revan Kiosk's platform; parapets on its edges, the lower garden now one prism under it
    and the north garden (the 1272157519 pool) at PL. (2) The FIRST COURT's outline follows OSM's lines: the Sur-i
    Sultani's inner face to its corner, Hagia Irene's yard (now ground at y 0, its own prism), the precinct wall
    335402638, the Archaeology Museum's south front 319020883, the palace's west wall, the mint's wall; the mint's
    precinct is its own sloped prism (`mint yard`) out to its outermost buildings (103907779, 103907800). (3) The HAREM
    is seven ranges of 8.5-15 m split where the plans' blocks meet, the Black Eunuchs', Concubines' and Valide
    Sultan's courts as wells (OSM's inner ways, unnamed there: named from the published plans), the Golden Road a 3 m
    lane between the body and the range along the Third Court, 7 great domes, 55 small ones, 42 chimneys, four raised
    rooms and the tower, placed by a seeded scatter clear of the courts, the lane and the ranges' edges. (4) The
    HILLSIDE, a `terrain` height map (5 m cells), falls from 1.6 m under the plateau's edge (0.8 m under the First
    Court's) to the ground over 20 m on every side: the terrace walls now stand on a slope, 28 trees on it. Checked
    again: 190k triangles; archcheck with finish clean; archAccess nothing unreached (lesson: a court the Harem's
    ranges close against the outer wall, outside OSM's Harem, needed its paving slab too).
  - NOT BUILT: the Harem's interior (massing only, its courts closed); the stables and the Golden Horn slopes'
    gardens (Gülhane) outside the outline; the Imperial Mint's buildings beyond two; the First Court's real fall is
    not uniform (one slope); the dormitories' and the Holy Mantle's room plans; the Divan's marble and porphyry; all
    heights estimated. The hillside stops at the game's ground 20 m out: the real fall to the shore is 40 m. The
    Archaeology Museum, the Çinili Köşk and the Imperial Stables are not built.
- PARK GUELL REBUILT (2026-11-04, code/tools/archgen/park_guell.py, which now writes its finish too; the old model was the
  monumental core placed by eye on flat ground): the plan is OpenStreetMap's (api 0.6, 2026-11-04) turned into the
  park's frame: origin the main gate on Carrer d'Olot (node 402883145, 41.413488 N 2.1530954 E, 131.0 m above the
  sea), +z down the axis to the street (bearing 138.3, SE: the square's prow to the gate; 228.3 here until 2026-11-05 was
  a slip in the text, the geometry always used 138.3), +x along the street north-east (48.3);
  the stair, dragon and hall on x = -0.5. Ways: 1105836977 the square (2701 m2; sources 2694), 1105836969/65/70 the
  bench, relation 14718228 + way 1105836971 the hypostyle room (a pentagon of 1503 m2, 42 x 43.7 m; sources 1500 m2, 43
  m deep), 451140323..333 the stair's eight flights, 295826465 the dragon, 672895475 the porter's lodge, 672895651 the
  administration, 672895744 the coach house, 1430523772/73 the street wall, 460419313 the washerwoman's retaining wall,
  61942877 / 61942853 / 629678545 the viaducts de Baix, del Mig and de Dalt, 126856515 the Casa-Museu, 672896040 the
  Casa Larrard (all in the generator's header). Ground from the IGN's MDT05 (5 m model, servicios.idee.es WCS):
  square +17.9 (17.0-18.3 sampled), vestibule +0..+1.0, the stair's head about +8.5, the street climbing 11 m west, the
  hill to +50. Sourced from es/ca.wikipedia and parkguell.barcelona: the wall 2-4 m with 15 medallions 1.4 m across;
  the lodge 14.80 x 7.66 m, 21 m; the administration 12.60 x 6.60 m, 29 m, its cross 3.8 m; the stair's 45 steps and
  three fountains, the dragon 2.4 m; the hall's 86 Doric columns 6.16 m by 1.20, trencadis to 1.8 m, the outer ones
  leaning, 90 planned and 4 left out for Jujol's rosettes 3 m across, 14 medallions; the lower viaduct two files of
  columns, the upper two three.
  - SITE: the hill a `terrain` part (new, below), 85 x 52 points 5 m apart (x -170..250, z -230..25), heights in
    decimetres; under the stair it is held below the flights' own level (the DTM's 5 m cells put the slope through the
    steps), faded to 0 over 35 m at the sides, 60 m behind and 16 m to the street.
  - THE ENTRANCE: the rubble wall along Carrer d'Olot on OSM's two lines (103 + 66 m), its crest 2.8 m over the street
    side and at least 1 m over the garden side, the 15 medallions on its face; the porter's lodge (x 4.2..19.9) and the
    administration (x -18.2..-4.9) 9.1 m apart, the gate between; the coach house on its plan, sunk in the slope.
  - THE STAIR: vestibule +1.0, four pairs of flights (11, 11, 11, 12 steps; 45 risers of 16.9 cm on 32 cm treads)
    round the spines from z -17.6 to -41 on OSM's lines, rectangular landings between, the grotto, the arms with the
    snake, the dragon at z -33.6, the odeon's bench in a niche bulging forward on the last spine; side walls with
    merlons following OSM's offsets and their planters.
  - THE HALL: the pentagon from OSM, floor +8.6 (45 risers from +1.0; DTM +8..+9.9 there), 86 columns on a 3.8 m
    square grid on the axis (73 upright, 7 west and 6 east leaning 5 deg; the grid's step the one that drops 90 places in
    the pentagon with the front pair and the axis column where the 1909 photograph has them), the 4 rosettes, the 14
    medallions; the square over it at +17.9 on OSM's outline, the entablature and the bench above it waving with the
    bench's loops (seen in the photographs), gargoyles and triglyphs.
  - PORTICOES: the washerwoman's along its retaining wall (78.5 m traced), two files of 29 leaning columns, the
    washerwoman, its deck level with the square; the viaducts on OSM's lines (Baix 56 m, Mig 63, Dalt 74), each
    turned so the hill is on its left, the deck straight between the heights where its ends meet the ground, a gallery
    under it where the clear height reaches 2.5 m (H 4.5 / 5.0 / 6.2), its floor eased toward the hillside so it meets
    the ground; Baix two files of 13, Mig and Dalt three of 17 and 16, planters and agaves on Baix and Dalt.
  - HOUSES: the two pavilions from gaudi.py's component (two floors and the stair between them now -- 1.5 m wide,
    `stairW`; the door unglazed), the Casa-Museu and the Casa Larrard as massing on their plans; 570 trees (one
    generic kind in three sizes) where the World Imagery tiles show crowns, kept 5 m clear of the porticoes, standing on the triangulated
    ground.
  - FINISH (style kept): trencadis on the pavilions' roofs and the dragon, the bench and the medallions, rubble on the
    walls and porticoes, the stair's treads, landings, vestibule and hall floor in stone, white trencadis on the vaults,
    the bench and the lower shafts, gravel on the square and the decks, earth on the hill.
  - CHECKED: 114 parts, 163.3k triangles (old 66.3k), 86 hall columns; archcheck no findings; archAccess (cell 0.5)
    nothing unreached, every probe reached: street, gate, vestibule (1.0), every landing (2.85, 4.70, 6.55), odeon
    (8.6), both terraces, hall front, middle and back (8.6), the square (17.9) at prow, middle and back, the bench's
    loop, the washerwoman's gallery (13.55) and deck (18.55), Baix (16.5), Mig gallery (24.4) and deck (29.45), Dalt
    gallery (30.4) and deck (36.6), the lodge's floors (0.2, 3.5), the administration's (0.2, 3.0), the hill (39.4).
    index.html?monument=parkguell boots without errors; assets/doors/park-guell.json's parts resolve.
  - L0: `terrain` (code/js/arch/assemble.js): ground from a height map -- `heights` rows along +x (strings of numbers or
    arrays), `cell`, `origin` [x, z], `scale`, `base`; "-" or null leaves a point out and every cell touching it is a
    hole; skinned as a closed solid (each cell split along its shorter diagonal, skirts on open edges, `bottom: false`
    leaves the underside off); kind prism. `loft` `shell: true`: a half open underneath (a roof of lobes) is a skin, so
    the checks do not call what is under it "inside".
  - LESSONS: anything sampled off the ground in the generator must use the TRIANGLES' height, not a bilinear one --
    the two differ by tens of centimetres on a slope (a trunk stood on its crown; the walk's floors moved). A 5 m
    terrain cell under a stair puts the slope through the steps: clamp each node to the stair's level a cell further
    down. Null at the edge of the height map cuts cells away and leaves cliffs: write a low value instead. A `sweep`'s
    Catmull-Rom curve wanders between sparse points (medallions hung off a 20 m wall segment): densify straight runs.
    A duplicated point in a prism's polygon breaks it (the odeon bench floated). A half `loft` is open underneath, so
    the "inside" parity test calls the room under it solid: `shell`. A part-level `glass: true` glazes every opening,
    the door too -- the walk stops at the pane: give the door `glass: false`. A steep flight (27.5 cm on 22 cm) fails
    the walk at cell 0.5, and a 1.0 m flight passes or not by the grid's luck (the walker's 0.3 m rim meets a side): 1.5
    m. On an enclosure's face 6 "along the face" runs toward -x. check.js wants about 1.9 m of floor before a flight's
    first riser (the vestibule prism).
  - NOT BUILT: interiors except the pavilions' two floors; the Casa-Museu and the Casa Larrard as massing only; the
    side grottos at the vestibule; the columns' flutes; the viaducts' sections and the decks' heights estimated.
    (The Calvary, the paths and the trees' kinds: added 2026-11-05, below.)
  - ROUND 2 (2026-11-05, after a second review that rated the plan 8/10 and found its frame right):
    - THE PATHS: every OSM footway, steps, path and track inside the park's outline (way 66713401) and the height map,
      split where it meets something built -- 137 runs, 5.0 km -- laid as two `sweep` parts (`paths` new on sweep: one
      profile along many paths) on the ground's TRIANGULATED height at their middle and edges; the ground within 2.5 m
      of each let down to the way (the cut), the way a bank of rubble 2.2 m deep, so across a slope its downhill side
      stands as a retaining wall. They run up to the viaducts' causeways, the square's back, the Casa-Museu and the
      Calvary's ring; trees keep 2.5 m off them.
    - THE CALVARY: the height map now runs from x -290 (109 x 52 points), the Turo de les Tres Creus (OSM peak
      6286148116, 185 m) at x -201, z -19 inside it: a round battered mound of rough stone (radius 3.6 at its top,
      4.4 at its foot, its top 3.2 m over the highest ground round it: estimated) inside OSM's ring path 61942870, two
      flights tangent to its side (16 and 26 steps, put where the ground stands highest) on levelled feet, and the three
      crosses (es.wikipedia: 1.7 and 1.5 m) -- the tallest Gaudi's four-armed one, the two lower ones' bars north-south
      and east-west (the frame turned by 48.3 deg).
    - THE TREES: 1054 crowns found in the World Imagery tiles over the wider map, then kept clear of the paths, the
      Calvary and a slow field of glades (about a fifth of the hill); 511 stand, of seven kinds: Aleppo pines in three
      sizes on the upper hill (tall bare trunks, flat open crowns), carobs in two low on the terraces, Canary palms in
      two heights about the square and the entrance (crowns of fronds: a loft of `n` 0.5, two stars turned on each
      other).
    - EL DRAC: re-carved on OSM's outline (295826465, z -32.5..-34.7) as a salamander on a bed of rough stone that rises
      behind it: body (hips high, belly low), a broad flat head with the upper jaw lifted and the lower dropped (the
      mouth open over the basin), bulging eyes, four splayed legs with their toes on the stone, the tail curling round
      to its side and up at the tip (a loft along x, so it can turn back), the ridge of plates on its back.
    - CHECKED: 135 parts, 188.1k triangles; archcheck no findings; archAccess (cell 0.5) see the report; renders top,
      q and close-ups of the dragon, the Calvary and the Dalt viaduct.
    - LESSONS: a lizard's tail that curls back on itself cannot be one loft along the body's axis (its stations must
      advance): carry it on in a second loft along the axis across. A flight laid tangent to a mound on a slope gets
      long on the falling side -- try the places round it and keep the shortest. Paths taken from OSM cross what the
      model builds (a flight's foot, a gallery): clip them against the built things AFTER those are placed.

## The harbour's pieces (2026-11-03)

`code/tools/archgen/harbour.py` writes eighteen components and nine finishes; `port.js` (docs/world.md, "The port's
layout") places them, `code/tools/archgen/port_sample.mjs` writes one laid-out harbour per finish (`harbour/*.json`, the
"Harbour" category). **One frame for every piece**: y 0 its quay top, +z the sea, x along the shore, the water at y -F,
the bed at -F-D -- so a piece's origin sits on the quay face and the layout only turns and moves it.

- **Quay and water**: `quay` (`style` stone: ashlar wall, coping, oak fenders, bronze rings, a water stair between two
  bollards; timber: plank bulkhead on piles, cap beam, ladder -- the Hanse Bollwerk; steps: the whole face a flight to a
  ledge -- gangi, ghats; paved apron B deep, bollards a `bay` apart, `slot` markers), `pier` (plank deck on piles, caps,
  braces, bollards, ladder), `mole` (rubble mound with a battered head, parapet on the open-sea `side`).
- **Lights**: `pharos` (square, octagon, drum, columned lantern, fire: Alexandria/Ostia), `light-tower` (round tower,
  corbelled parapet, turret: La Lanterna, Travemuende), `lighthouse` (tapered tower, gallery, glazed lantern, dome),
  `stone-lantern` (Japanese toro on `hoju`), `beacon-pagoda` (seven eaves).
- **Stores and offices**: `horreum` (colonnaded porch, `order` doric/tuscan/ionic/square), `speicher` (four storeys,
  loading doors over each other, hoist beam and hood, `gableForm` stepped|plain), `kura` (white walls on a skirt,
  heavy roof, `firewalls`), `customs-house` (arcade below, `arch` its head, offices above, hipped roof), `fish-market`
  (open hall, tables with the catch, sellers' spots), `ship-shed` (neosoikoi: `n` sloping slips under a row of
  roofs), `boat-slip` (ramp, capstan, a fisher boat).
- **Cranes**: `treadwheel-crane` (round tower, roof, jib, treadwheel: Danzig, Lueneburg), `polyspastos` (Roman
  A-frame with its block and wheel, leaning `lean` m), `jib-crane` (iron pillar and jib).
- **Finishes** (building `architecture/harbour/<key>`): greek-port, roman-port, hanse-port, chinese-port,
  japanese-port, industrial-port, rustic-port (Maya, India, villages: thatch, earth, timber), mediterranean-port
  (Byzantine, Islamic, Ottoman), nile-port. Rules are by part names, so the same finish dresses a piece wherever it
  stands. `assets/world/ports.json` says per culture which pieces, how many, which params and which finish. A dwelling
  the layout sets on the quay (greek-house, minka, maya-house, egyptian-house) keeps its own finish's rules: harbour.py
  copies them into its port's finish (`borrow`), so one finish dresses the whole harbour. chinese-port dresses the
  merchants' hall (`chinese-hall`, the office): grey tube tiles, red-lacquered columns, white plaster, painted beams and
  brackets. hanse-port's brick is the new palette `hanse-brick` (patterns/palettes.json: deep red stretchers, headers burnt
  near black, grey lime joints -- Luebeck's; `brick` with its pale joints read pink at a distance).
- **Turning**: `treadwheel-crane` and `jib-crane` take `jib` (degrees from straight out over the water, toward +x): the
  cap, jib, rope and hook swing round the tower/post (`swung()` in harbour.py). `pier` takes `z0`, where its bents begin
  (a pier over a stepped quay: the deck spans the steps, the stringers start clear of the top steps).

Checked: archcheck clean (0 findings, mesh) for all eighteen components and the nine harbours with their finishes;
headless assemble with stair headroom and support checks clean.

## Al-Andalus: the Great Mosque of Cordoba and the Alhambra (2026-11-18)

Two landmarks at their height, with nothing Christian added: the **Mezquita** as al-Hakam II and al-Mansur left it
(c. 988 -- no cathedral in its middle, the court open on the hall), and the **Alhambra** as Muhammad V left it
(c. 1370-91 -- no palace of Charles V, no Santa Maria, no bastions or Peinador gallery), with the **Generalife**
across the ravine as Ismail I remade it (1319 -- no gallery of 1494, no Sultana galleries, no Romantic mirador or
modern gardens); what each generator leaves out and why is in its docstring. Both are built by scripts in `tools/archgen` from one shared kit and one module of
components, so the next building of the Islamic west starts from pieces, not from a blank file.

**Engine.**
- A new part `type: "arch"`: a FREE arch, the band of voussoirs alone on its two imposts (Cordoba's horseshoe braces
  between the columns, an arch across a court). `width` clear span, `head` the intrados (any profile), `depth` the
  voussoirs, `thickness` through the wall, `stilt`, optional `extrados`. An arch *in* a wall stays an opening.
- A new arch profile `lobed` (code/js/arch/profiles.js): `lobes` whole lobes between two half lobes at the imposts, strung
  inside a horseshoe (`over`) or a semicircle; cusps point into the opening; lobes too small to meet are refused.
- Column orders `caliphal` (re-used shaft, honeycomb bell capital) and `nasrid` (ring base, tall cubic capital).
- Finish mapping `radial`, an arch part's default: u round the arch's centre along its middle line, v out from it, so
  upright stripes become voussoirs (`stone/voussoirs`, docs/patterns.md).
- Palettes `cordoba-voussoir`, `cordoba-stone`, `nasrid-stucco`, `nasrid-tile`, `alhambra-earth`; door style `andalusi`.

**Generators.** `kit.py` gathers what had been copied from script to script (`tiles` now comes from there in
imam_mosque, qasr_al_nur, sheikh_zayed, st_marks): `Doc`, `at`, `wall_at`, arch heads, `tiles`/`split`, muqarnas
(`muqarnas_dome`: rings of cells over a unit hemisphere, placed by the qubba as expressions), `plant`, `hedges`.
`andalusi.py` writes seven components: `cordoban-arcade`, `cordoban-lantern`, `alminar`, `bab`, `nasrid-portico`,
`qubba`, `torre` (README). Their sizes are params with defaults that build Cordoba's; the Alhambra's mosque minaret
is the same `alminar` at 19 m with smaller storeys, every Nasrid court's arcade the same `nasrid-portico`.

**THE WALL CONVENTION** (the cause of every floating finding met here): a `wall` part stands *behind* its placement --
its local z runs from -thickness to 0 -- while a box, an arch, a prism or a roof is centred on it. A wall meant to sit
on a line must be placed with `kit.wall_at(x, y, z, yaw, t)`. Reliefs on a wall's face (an alfiz, a blind arcade) go at
z = their own half depth in front of 0.

**Faces of a rect enclosure**: built from [[-a,-b],[a,-b],[a,b],[-a,b]] and turned so that face 0 is +z (south), 1
+x, 2 -z (north), 3 -x; an opening's `at` is from the face's middle. One face's openings may not overlap even one
above another: two storeys of doors and windows are `tiers` (alhambra.py `storeys`).

**The Alhambra's ground.** The IGN's MDT05 (5 m) as `alhambra_dtm.txt`, decimetres over 772 m, y 0 = 745 m. Every
building declares its SITE (rectangles and a level); the hill is cut to just under each site and a cell round it
*before* anything reads the ground (a tower's foot, a house, the wall's walk), and a walked platform stands from the
lowest ground under the site to its level. The city wall is one closed `sweep` along the OSM ring, its walk 9 m over
the smoothed ground and let down under a palace's floor where it runs through one; breastwork sweeps and one merlon
part on the outer side of every run outside a site (which side is outside: the ring's signed area).

**Frames.** A plan turned off the compass gets its own `Frame` (alhambra.py: origin, turn; `w`/`l` map between local
and world, `at` places in it). Sites, halls, courts, pools, porticoes and free walls (`fwall`) all take one, and
`kit.Doc.slabs` takes `place`, so the Generalife -- 38 degrees off -- is written in the court's own axes, square to
OSM's outline there. A free `wall`'s openings count from its START (its local -x end), not its middle as an
enclosure face's do; `fwall` takes them as coordinates along its line and converts.

**Terrain left open below**: a `terrain` with `bottom: false` now reports `openBelow`, and archcheck's closed-solid
test passes over it (its only open edges are the rim at `base`, by design; Park Guell's hill had carried the same
finding).

**Checked**: archcheck (mesh, finish) clean for both; every new component alone clean (comp.mjs); headless renders
of both reviewed from full-size close-ups. **Lessons**: a component's sizes belong in params from its first use (the
alminar and its lantern had Cordoba's metres written in and could not be built smaller); a fountain's basin on lions
must sit on their backs, not their manes; a qubba standing in a range is built round, never under that range's roof
(the Two Sisters and the Abencerrajes first stood inside it); a bab's blind arcade stands over `ay`, so its `H` must
clear it (~8 m). **Not built**: the dadoes of tiles under the plaster (a finish cannot tell a band of a wall yet), the
muqarnas as more than a lining of cells, the Lions' pavilions on their clustered columns (walled qubbas stand for
them), the medina's real street plan (unmapped; a grid of courtyard houses stands for it), the Dar al-Arusa and the
Alijares (beyond the frame), the path across the ravine to the Generalife.

## The curtain: a fortification along any line, and Carcassonne on its survey (2026-12-22)

`ward` (code/js/arch/castle.js) sets a castle out round a CONVEX plan inside the engine. A town wall is not convex -- Carcassonne's
rings are shield-shaped, Malbork's follow a river bend, a caponniere runs down a hillside -- so the general case is a
generator library, **tools/archgen/curtain.py**, that sets a fortification out along any polyline and writes the engine's
own parts (sweep, wall, enclosure, prism, spiral-stair, flight, roof, column). No engine change: the walk is exactly the
geometry written, and the checks see it as they see any part. It keeps ward's rules and adds what ward lacks.

- **The wall** is a `sweep` of its section along the line: the body from `sink` under its ground to the WALK (`walked`),
  a breastwork `breast` high on the outer edge; MERLONS every `step` on it, one instanced `box` part for every curtain
  that shares their size (`Works.group`). The line may be the wall's centre, its outer or inner face (`ref`) -- a survey's
  line is a face; despiked (a point where the line turns back on itself, past `spike` = 155 degrees, dropped -- right angles and
  acute salients stay; a rough survey may pass `spike=(100, 75)` for the line and its offset) and offset to the middle,
  the offset cleaned of the knots where a short segment inverts (`offset_clean`); every point dropped is reported on stderr. `ground` is a
  number or a function of (x, z): the walk follows it, so a wall down a slope has its head as a ramp (Carcassonne's
  caponniere). `inside` says which side is the ward on an open line; a closed one is wound so the ward is on its right.
- **Towers** (`tower(name, at, R, kind, e, w, over, roof, stair, size, base, low, spur, upper)`) are set out in their own
  frame -- u along the line, v outward from its middle -- from the centre's offset `e` (read from `at`, clamped so the
  walk's line crosses the room): `round`, `D` (the drum cut flat a wall's thickness inside the curtain: its back is a face
  to the ward), `square` (`size`: along the line, and how far it stands out past the outer face), `open` (OPEN-GORGE: a
  half drum swept round from the curtain's inner face, open to the ward, floored at the walk; its breastwork only where
  the field is, so the walk comes in over its ends). `spur` gives a drum or a square a PROW to the field (the Narbonnaise's
  becs).
- **The walk runs through every tower.** The curtain ends where its middle line leaves the tower's wall-middle outline
  (found by search along the line, any shape); a floor at the walk's height fills the room; a doorway opens on the face
  the walk's middle line meets on each side a run comes in -- found by casting that line against the faces -- widened
  where the walk comes in aslant (a doorway is cut square through its face: its clear way kept at 1.2 m). Below the walk,
  storeys every `storeyH` snapped to the stair's rise; above it `upper` more; a NEWEL STAIR (`stair`) from the ground
  storey's door (the back face, to the ward) through a well in every floor to the top one, set against the field-side
  wall so its well is clear of the walk's line, arriving on the floor round its well (`landing: 0`: a landing slab
  continuing the turn in a small tower lay 1.5 m over the treads a turn below -- the reach check found it). Loops on the
  field faces, staggered by storey; windows to the ward above the walk; the faces a curtain covers blind. A PLINTH from
  `low` to the ground storey carries a tower whose floor stands above the ground outside (a town tower over the lists).
  Tops: `cone` (a witch's hat, slate; one `column` part per size, shared), `low` (a shallow cone, tile), `pyramid` (square
  towers, a `roof` hip or pyramid), `deck` (a walked deck behind a crenellated parapet, as ward's).
- **Doors and stairs that meet the walk** (2026-12-22, from Malbork): a drum's sides and their phase are chosen (when
  `sides` is not given) so the walk's line comes in through the middle of a face on both sides, not at a corner -- among
  counts within 0.2 of a face's middle, first those whose faces are 2 m or more (a small drum's 12 faces of 1.2 m left
  doorways narrower than the walk: Malbork's river tower 2, now 9 faces; a shorter face is warned of); and the
  walk's doorways are cut along a band 1.4 m wide round its line -- every face the band crosses near where the walk meets
  the wall is opened where it crosses (widened by the wall's half-thickness times the slant), so an oblique entry is not
  left a 0.4 m slot (and not beside the newel, whose treads would be left open to a drop). The newel stair keeps its
  plain placement (28 degrees a step, its foot toward the field) wherever every floor it arrives at -- the walk's among
  them -- has floor beside the well; where one does not, its turn a step (within 1.9 m headroom and a 20 cm tread) and
  its yaw are searched for the most floor beside the well at every arrival. `flights_auto(n)`
  places at most one flight per long-enough run and says so when n is more.
- **Gates**: `gate` -- a straight stretch of the curtain as a `wall` with an arched passage, the walk and its parapet going
  on over it; `gatehouse(name, ta, tb, back, front, top)` -- the run between two towers replaced by a block: the passage
  through its ground storey (front and back), a hall at the walk's height entered from both towers by doors on their
  common axis, its own gable roof with the ridge from town to field.
- **Stairs up from the ward**: `flight(at, way)` -- a straight flight against the inner face, its landing beside the walk;
  `flights_auto(n)` puts n of them in the longest runs, spread round the curtain (a run must hold the flight and its
  approach). On a tight concave arc a straight flight cuts into the wall: give such a curtain (a barbican) no flight.
- **On a slope** each run's walk follows its ground and ramps over its last metres (1:8, at least 2 m) to the walk height of
  the tower or gate it ends in (set at that station's middle; `Curtain.ys(s)` gives the walk's height), so there is no
  step at a door; the merlons follow. The ramp is made long enough that, with the ground's own fall under it, the walk
  climbs no more than 1:5 (the reach check would walk steeper -- any face within ~69 degrees of level, .5 m a cell -- but
  a wall walk should not); where the run is too short for that it warns. A flight's foot stands on the ground where it lands (its steps counted from
  there), it is kept inside its run (left out, with a warning, if the run is too short), slides along it to where the
  face is straightest and is laid on the face's chord. A run too short to build, a newel well that reaches into the
  walk's way, a face that bows into a flight, two flights overlapping on one face, a gate or gatehouse whose passage (or
  the ground 2-4 m before or behind it) lies inside any curtain's tower: all reported on stderr.
- **Hoardings** (`hoard(at0, at1)`, drawn as a SOLID timber box, not a walkable gallery): the timber gallery over the parapet on the outer face and its pent roof, sweeps along
  the run, `cantilever`ed (they stand out on their beams).
- **Curtains meet**: an open curtain may begin and end inside another curtain's towers (`start`, `end`): its line is
  trimmed where it leaves their wall-middle outline and their walk doors are opened for it (`Works.flush` has every
  curtain plan its runs and doors first, then emit). The build order is the Works' phases: ground, plinths, walls,
  towers, floors, stairs, parapets, roofs.

**Carcassonne** (code/tools/archgen/carcassonne.py) is the first built on it, from its OpenStreetMap extract
(code/tools/archgen/osm/carcassonne.json). The `citywalls` multipolygon's two rings are the OUTER FACES of the two walls with
every tower's bump traced into them; `strip` keeps, where the ring runs round a tower, only the two points where it meets
it -- the curtain's face. Every named tower (45) is fitted from its own outline in the curtain's frame: its width along
the wall the drum's diameter, its far point the drum's front. The inner ring: D towers (slate cones; the Gallo-Roman
north front's low tile), ten with newel stairs, the Narbonnaise's two prowed towers (R 6.6, two storeys over the walk)
and its gate block; the outer ring: open-gorge towers, the big ones (Vade, Peyre, Brulas, Benazet) closed with stairs,
l'Eveque and Saint-Nazaire square; on the inner ring the Tour du Treseau square under a steep hipped roof between two corner
turrets, and the TOUR PINTE, the counts' slender watch tower, ~27 m over the court (four storeys over the walk, a shallow roof); the Narbonnaise barbican's half moon put into the outer ring's gap, bulging to the field, its outer gate on its south-east
side over a dry ditch and bridge (in, then a turn to the gate between the towers). The Chateau Comtal's curtain runs from the Tour Pinte (in the town wall) round its south, east and north to the
Tour de la Chapelle (in the town wall), with its four towers, its twin-towered gate, hoardings, the moat (the town's
platform cut round it), the bridge and its barbican's half moon (OSM tags it "Grande Barbacane"; the real one was the lost barbican by the Aude, of
which a stump stands at the caponniere's foot). The town stands on a platform 3 m over the
lists (its edge under the inner wall: a 4 m terrain cell straddling the wall made the street at a tower's door a slope,
and the door unreachable); 199 of OSM's 290 houses on their oriented rectangles, as `sweep` `paths` grouped by width and
height (walls and roofs: ~100 parts for all), kept clear of a lane inside the wall, the towers and the flights. Checks:
archcheck 0, supportcheck 0, accesscheck (CELL=.5) every floor reached -- both wall walks continuous and reached by 17
flights (8 inner, 7 outer, 2 in the chateau) and the tower stairs. ~171k triangles (the old oval: 38k), most of them the 49 towers' walls and stairs.

**Ridge walls** (2026-12-22, the Great Wall at Badaling): options of `Curtain`, all off by default (Carcassonne, Malbork,
Neuschwanstein regenerate byte-identical): `batter` (the OUTER face leans out, metres a metre down; the inner face stays
plumb so flights stand against it), `inner=(h, t)` (a low inner parapet, the Ming yuqiang, cut open where a flight lands --
the flights are set out before the runs), `treads={"grade", "rise"}` (where the walk climbs steeper than `grade`, steps a
`rise` each between the parapets, the walk a ramp under them; not in the last 1.5 m of a run, where it ramps into the
tower's door), `merlon_slope` (each merlon level-topped, its foot down to the breastwork's lower end: stepped battlements),
`holes=(w, h)` (a shot hole in each merlon's outer face). `tower(..., back=, build=)`: a square tower's projection past the
inner face, and a function that draws the tower instead of the curtain's own (the runs, their ends and `_doors` stay the
curtain's) -- the Ming dilou solid to the walk. `flight(..., railing=False)`. Lessons: a tower astride a sharp corner of
the line takes the walk in through a corner of its room (a 9.5 m doorway was asked for) -- set it a few metres along a
leg; a flight's foot must stand on the ground AS DRAWN (a coarse terrain grid lies a metre and more under the analytic
crest: the flight hung over it and nothing reached the walk); a 1.3 km site does not fit the reach check at a .5 m cell --
the generator writes a stretch alone (`GW_CHECK=s0,s1`, a stair up to it) and the stretches are checked in turn; at a
.5 m cell the walker's reach spans ~.7 m and takes in TWO risers, so a tread rise over ~.22 m stops it on a steep
stretch (the game's own walker climbs them) -- the Great Wall's treads rise .2 m. On an 18 m terrain grid a ridge wall shows 12-16 m on steep flanks (the nodes either side lie far down the slope): grade the flanks gently (.2 m a metre for 4-10 m out, then blend to the DEM) and keep any levelled court from pulling the wall's flanks down -- the wall then shows 11 m at most.

## Bridges: a library of types and 37 bridges (2026-12-22)

**tools/archgen/bridges.py** is a generator library of bridge TYPES; **tools/archgen/bridge_assets.py** builds the bridges in
`assets/architecture/bridges/` from it (`python3 code/tools/archgen/bridge_assets.py [word ...]` rebuilds those whose name
holds a word, all without one; each writes its JSON, its finish `assets/finishes/<name>.json`, and registers both in the
catalogue's **Bridges** category through `kit.index_add`). The library writes only the engine's own parts (box, prism,
screen, sweep, loft, column, bars, wall, roof, terrain, marker, flight): no engine change. x runs along every bridge
(a curved or kinked one: its runs each in a frame), z across, y up; the deck's top is the number most functions take.

**The frame of a bridge.** `Bridge(name, title, era, region, about, mats, facts)` collects the parts; `B.add` marks
every part that is not walked `flatRoof` (a bar's or a cable's top is no floor the walk must reach); `B.last(names)`
moves parts to the end of the build (what rests on parts made later: a promenade on its truss, a deck on its masts);
`with B.frame(x, z, yaw):` builds the parts made inside turned and moved (a kinked or curved bridge's straight runs, one
of Hohenzollern's three bridges); `B.view(...)` names camera views; `B.write()` writes the asset, its finish (one rule a
material group: stone, voussoirs, steel, cable, timber, roads... palettes added to `assets/patterns/palettes.json` by
`ensure_setup`) and the catalogue entries. `site(B, x0, x1, profile, zh, water, cell, z_profile, zc)` lays the ground (a
`terrain`) and the river (a water box at 0): `banks(xl, xr, top, slope)` makes the usual profile -- land at the deck's
level beyond both ends, coming down at a slope the access walk can climb (.45 at CELL 1; .9 at .5) -- `gentle(pts, smax)`
raises a profile where it is steeper; `z_profile(x, z, y)` lets a curved bridge's valley be a function of both.

**The types: one call a bridge** (the end of bridges.py). Each builds the whole structure of its type over a laid
site -- foundations, piers, abutments, what spans, the walked deck with its railings -- and works out the offsets between
them itself (the deck's depth, the truss or girder under it, the hangers' feet, the bearings), so a bridge of another
size is a different number, not new code; each returns the levels it set out. `girder_viaduct(stations, deck_y, girder
box|plate, depth, haunch, pier kind)`; `viaduct_arches(n, span, pier, deck_y, width, radius=None|R, per_run)` (straight
or curved masonry); `truss_bridge(stations, yb, h|f(t), zh, pattern, through|deck, deck=True, pier={kind masonry|column|
trestle})`; `cantilever(main, arm, anchor, susp, deck_y, top)` with `cantilever_unit` (the arm toward the river by its
sign, the anchor arm toward its pier) and `forth_unit`; `arch_bridge(span, rise, deck_y, kind deck|through, rib
box|truss)`; `suspension_bridge(main, side, tower_top, sag, deck_y, stiffen truss|box)`; `cable_stayed(main, side,
deck_y, top, pylon_kind, planes, arrangement, n, spacing)` with `stayed_deck` (n, spacing, first worked out from the main span unless given); `movable(span, deck_y, kind
bascule|swing|lift, open_deg | turn | lift)`; `covered(span, deck_y, truss, walls)`; `timber_arch(spans, pier, deck_y,
rise_deck, rise_arch)`; `trestle(x0, x1, deck_y, every)`. The 15 generic-* assets are each one call of these with a few
numbers. The famous bridges call the low-level helpers (`masonry`, `suspension`, `pylon`, `truss_span`...) directly, by
design: each has details of its own (Brooklyn's promenade and stays, the Forth's tubes, Sydney's pylons, Hohenzollern's
three bridges) that a type builder's few numbers do not describe. **They raise ValueError** where the numbers make no bridge: a main cable's lowest point under `min_hanger` over
the deck (`suspension` itself checks this too), a through truss (or cantilever tip, or tied arch) leaving less than
HEADROOM over the deck (5 m road, 6.5 m rail, 2.6 m foot), stays reaching past mid-span or landing off the deck, 2 x arm +
suspended span not the main span, a walk over a timber arch steeper than .62, a bascule past 85 degrees, an unknown pier, pylon, girder or stay arrangement kind, a lift higher
than its towers allow, and, given `clearance`, a span's underside lower than it over the water. `site(..., rock="all" |
slope)` gives bare rock (the "rock" material) everywhere or wherever the ground is steeper than `slope` (a second terrain
sheet a little over the first there, under it elsewhere: Landwasser's cliff). `B.write()` writes camera views to
$BRIDGE_VIEWS only when that is set (the render scripts' file).

**Shared parts.** `deck` (slab walked, kerbs, footways, ballast and rails, railing, lamps); `railing` (parapet,
balustrade, iron, lattice, mesh, glass, timber; following `yfn` on a humped deck); `lamps`; `pier_masonry` (cutwater
plans), `pier_column` (single, twin, wall, hollow: a tapering box with a flared head, split: one shaft parting into two near the top; cross head); `abutment`; `bearings` (blocks set 5 cm into what carries
and what is carried); `anchorage` (a block with HOUSINGS the cables end in); `Lines` + `truss_face` (pratt, howe,
warren, warren-v, x, k, lattice, n) + `truss_span` (through or deck, inclined ends, a Parker/camelback/bowstring top
chord as a function); `lattice_pier` (four battered legs and X bracing: Garabit's pylons, Duluth's towers);
`arch_ribs` (truss or box ribs, parabolic or circular, crescent depth, splay; returns the chords' heights); `cable`,
`cable_path`, `suspension` (main cables from anchorage to saddle to saddle, hangers meeting cable and deck chord, Roebling's
stays, side spans hung or not); `portal_tower`, `pylon` (H, A, inverted Y, diamond, single) + `stays` (harp, fan, semi-fan);
`bascule_leaf` (hinged, an angle; cantilevered, or hung from balance beams); `masonry` (one screen body with an arch notch
each, voussoir rings, cutwaters with hip caps, paving and parapets with coping); `curved_masonry` (straight runs of
`masonry` on an arc, joint blocks where two meet); `masonry_tower`, `gate_tower`; `box_girder`, `i_girders`;
`trestle_bents`; `covered_house` (boarded or open sides, a boarded ceiling on the ties -- without it the walk counts as a roof space and accesscheck skips it --, roof, gabled portals).

**Engineering sense, held by the checks.** Every bridge passes test/supportcheck.mjs: a hanger's top is inside its
cable and its foot in the deck's chord; a main cable's ends are inside the anchorage housings and its top inside the
saddle; stays end inside the pylon and the deck box; arch ribs end in springing blocks or abutment towers (Sydney's
bearing pins on the towers' faces); a cantilever arm's suspended span overlaps the arm's tip; Duluth's counterweights hang
from solid ropes into the sheave houses (a bar is a shell: nothing hangs from it). `cantilever` is set only on a raised
bascule leaf (generic-bascule, Erasmusbrug's, Tower Bridge's); Amsterdam's leaves are hung, not cantilevered. Moving
parts do not move (the engine has no hinge for architecture): bascules are built closed or at a fixed angle, Duluth's
span lowered, the swing span closed. The access walk sets out from the site's edge at the ground near 0 and climbs
.5 m a cell: where the banks are quays or a gorge too steep for it, `banks(..., fall=True)` (or a profile's own end
points) lets the land fall gently to .3 m at the margins so it comes in from there; a ballast bed stands only 10 cm
proud of the deck. test/accesscheck.mjs takes **CELL** now (the walk's grid, .25 m by default): a long
bridge at CELL=1 or .5 so it fits in memory -- a step is still .5 m up, so a coarser cell climbs slopes up to .5/CELL.
Checked (2026-12-22): every floor reached in all 37 -- at the default .25 the 13 small ones (the generic covered, timber
arch, bascule, swing, lift, masonry, truss and trestle bridges, Stari Most, Kapellbrücke, Ponte Vecchio, Magere Brug,
Kintai-kyo), at .5 the middle-sized, at 1 the long suspension, cable-stayed and cantilever ones. A raised lift span's
deck is not walked (out of reach). A deck must not run through masonry: inside a `wall` tower its top is a floor the
walk cannot reach (Széchenyi's deck and footways stop at the towers' faces, only the road passing under the arch;
Brooklyn's roadways run inside the arches' width; Stari Most's Tara tower has a solid core).

**The bridges** (SOURCED figures from Wikipedia; the rest ESTIMATED, said so in each `_about`):

| asset | type | key dimensions |
|---|---|---|
| charles-bridge | masonry, statues, towers | 16 segmental arches 16.6-23.4 m, 9.5 m wide, 30 statues, Old Town and Lesser Town towers |
| ponte-vecchio | masonry with houses | arches 27 + 30 + 27 m (rise 3.5-4.4 m), shops on brackets, Vasari Corridor |
| stari-most | humped single arch | 28.7 m span, crown ~21 m over the river (hump eased to .6), Halebija and Tara towers (Tara's body solid) |
| generic-masonry | masonry | 5 arches 14-18 m |
| generic-viaduct | curved masonry viaduct | 9 x 14 m arches, R 160 m, 32 m high |
| glenfinnan-viaduct | curved viaduct | 21 x 15.24 m arches, R 241 m, 380 m, 30 m high |
| landwasser-viaduct | curved viaduct into a tunnel | 6 x 20 m arches, R 100 m, 65 m high |
| europabruecke | box girder, tall piers | main span 198 m, deck 190 m up, piers to 146.5 m |
| generic-girder | haunched box girder | 5 x 40 m, twin columns |
| hohenzollern-bridge | tied arch trusses x 3 | 118.6 + 167.8 + 118.6 m, equestrian statues |
| river-kwai-bridge | truss spans | 11 x 22 m: curved-chord spans and the two angular ones |
| generic-truss | Pratt through truss | 3 spans 65/70/65 m |
| forth-bridge | cantilever | 2 x 521.3 m spans, towers 110 m, arms 207.3 m, suspended spans 106.7 m, rail 47.8 m |
| quebec-bridge | cantilever | 549 m span, arms 177 m, suspended 195 m, anchor arms 157 m |
| generic-cantilever | cantilever | 300 m main span |
| sydney-harbour-bridge | steel through arch | 503 m span, top 134 m, deck 48.8 m wide, pylons 89 m |
| garabit-viaduct | iron crescent deck arch | 165 m span, 52 m rise, rail 122 m up, 565 m long |
| generic-arch | concrete deck arch | 140 m span, 35 m rise, box ribs |
| generic-through-arch | steel tied arch | 110 m span, 18 m rise, lattice ribs |
| brooklyn-bridge | suspension + stays | 486.3 m span, towers 84.3 m, 41 m clearance, promenade over the roadways |
| akashi-kaikyo | suspension | 1,991 m span, towers 298.3 m, stiffening truss |
| szechenyi-chain-bridge | chain suspension | 202 m span, two chains a side, lions |
| generic-suspension | suspension | 400 m span, towers 110 m, sag 46 m |
| millau-viaduct | multi-span cable-stayed | 204 + 6 x 342 + 204 m, masts 87 m over the deck, 3 % fall |
| russky-bridge | cable-stayed, A pylons | 1,104 m span, pylons 320.9 m |
| erasmusbrug | cable-stayed, pylon of two legs astride the deck + bascule | 284 m span, 139 m pylon with a knee at 80 m, 60 m leaf |
| generic-cable-stayed | cable-stayed, H pylons, harp | 300 m span, pylons 130 m |
| magere-brug | timber double bascule | balance beams on gantries, timber arches |
| aerial-lift-bridge | lift | 118 m span, towers 69 m |
| generic-bascule | trunnion bascule, raised 72 deg | 30 m leaf |
| generic-swing | swing | 72 m truss on a pivot pier |
| generic-lift | vertical lift, raised 18 m | 60 m span |
| kapellbruecke | covered timber, kinked | 204.7 m, Wasserturm 34.5 m |
| kintaikyo | Japanese timber arches | 5 spans, 3 arches of 35.1 m, 193.3 m |
| generic-covered | covered, Town lattice | 46 m |
| generic-timber-arch | Japanese timber arches | 18 + 22 + 18 m |
| generic-trestle | timber trestle | 150 m, 32 m high |

The older Tower Bridge and Golden Gate Bridge (assets/architecture/) are kept as they were; they were not rebuilt with the library.

## The coffered barrel and the triumphal arch (2026-12-22)

**`coffered-barrel`** (assemble.js `part_cofferedBarrel`): a half-round vault SHELL, `radius` inside, `thickness` to its
back, `length` along local z, placed by the middle of its springing line; its soffit cut into `nu` coffers round by `nv`
along (build.js `cofferedSurface`, `ku` facets across each, `steps` rings, `depth`, `frame`); `nu: 0` a plain soffit of
`ku` facets. It LINES a round-headed opening cut `thickness` wider: its back meets the opening's reveal (hidden), its
ends sit in the opening's hole on the faces, its feet are the impost ledge seen from below -- so a wall keeps its
passages as openings and they get coffered vaults without being rebuilt as piers and barrels. Kind "ceiling".
**tools/archgen/triumphal.py** builds a Roman triumphal arch from the pieces (body + lined passages, archivolts, keystones,
the order on pedestals, ressauts, attic hollow or solid with plinths and panels, a newel stair in an end pier to the
attic); the Arch of Constantine is the first built on it (constantine.py: 25.9 x 7.4 x 21 m, OSM orientation and fence).

## The older landmarks brought up to the newer ones (2026-12-26)

The first generation's landmarks were shells: right outside, one wallpaper or bare white inside. What was shared first, then
building by building.

- **Carved columns** (`code/js/arch/capital.js`): `colonnade` of the four orders draws a real Attic base, a shaft with entasis, the Ionic
  scroll and the Corinthian bell with its two rows of leaves, from `detail` 4 and radius .15 up (`carving`). The parts' names are as
  before, so finishes hold. `"carved": false` keeps the plain drum -- for the buildings whose leaves are made by hand
  (khazneh, palais-garnier).
- **A church's furnishing** (`code/tools/archgen/church.py`): six pieces in `assets/architecture/furniture/` (winged-altar, choir-stall,
  pulpit, font, crown-light, triumph-cross), `furnish` to set them out on a z axis, `finish` to put their materials and the vaults'
  before a church's own rules. Used by cologne, notre-dame, regensburg (through `gothic`), stephansdom and ulm (whose choir had no
  vault: it has now). They are the KIND such a church has, not copies of its own pieces.
- `church.dress(name, rules)` puts a building's inside rules before the finish it had; the finish counts them (`_inside`, `_church`),
  so a generator run again replaces its own and leaves the rest.
- `code/tools/archgen/lettering.py`: inscriptions in raised letters, as `bars`. `code/tools/archgen/paintkit.py`: `add_patterns`, which writes
  a building's own patterns into a family's file and leaves every other line as it was.
- **Pantheon**: round walls set out in 72 bays, the entablature in its members, niche pilasters, alternating pediments, Agrippa's
  inscription, dentils, its marbles (`pantheon_paint.py`), its forecourt. **Taj Mahal**: it was one hall 47 m across; now the octagon
  and its inner dome, eight rooms, the screen and the two cenotaphs. **Sheikh Zayed**: chandeliers, palm capitals, qibla wall,
  mihrab, minbar. **Berliner Dom**: altar, pulpit, organ, pews, columns before the piers, its walls. Interiors' measures are
  ESTIMATED where the generator says so.
- **Pisa's cathedral, Sacre-Coeur, Karlskirche, Frauenkirche, Melk, St Paul's**: `code/tools/archgen/interiors.py`, called last by each
  generator (`interiors.apply(name)`): `storey` designs a wall bay (dado, pilaster, panels, entablature) as one pattern from a
  palette, `coffers` and `sky` a ceiling, `retable` a columned altarpiece. Pisa's transept and choir arches were glazed shut: open now.
- **St Peter's** was one white hall 44 m high: now the nave's arcades and coffered barrel vault, four piers and their pendentives
  under the dome, the arms open to their apses (a blank wall stood there), the baldachin, the Chair's altar. **US Capitol**: the
  rotunda (its ring left out four bays where the doors belong; whole now), the Senate's and House's chambers. **Parliament**: the
  dome hall, two chambers, its rooms marked as interiors. **Versailles**: the Hall of Mirrors' vault, the royal chapel (it had no
  floor and no door). **Schwerin**, **Fulda**, **Munich's Frauenkirche**, **Jeronimos**, **Meissen** beside the Albrechtsburg: walls,
  altars, pulpits, pews. All in `interiors.py`; a building with a `base.height` counts y from its floor, not from the ground.
- **Surroundings**: only real parts of the monument (its court, precinct, pool, causeway) or a small monument that stands by it;
  no ordinary buildings round it. Done so: the Pantheon's forecourt, the Temple of Heaven's court, the Forbidden City's court with its
  walls and two gates, the Colosseum's pavement, boundary stones and Meta Sudans, the altar of Hephaestus, Minin and Pozharsky.
- **Topkapi** (the Holy Mantle's and the Treasury's domed rooms, the pages' halls, and in the Harem, reached from the Second Court through the Carriage Gate and along the Golden Road,
  the Imperial Hall, the Valide Sultan's court and hall and Murad III's Privy Chamber), **Drachenburg**, the
  **Zwinger**, the **Grand Palace**: shells marked as rooms (`rooms_of`) and finished. **Milan**: choir, altars, pulpit. By finish alone:
  the **Hassan II** hall's zellige and plaster, **Borobudur**'s and **Angkor**'s reliefs, **Didyma**'s paint. **Sultan Qaboos**: the chandelier.
- **Florence** (the dome's Last Judgement, the octagonal choir, pietra forte), **Maria Laach** (the ciborium, stalls, the apse's mosaic), **St Mark's**
  (the iconostasis, the Pala d'Oro, the pavement), the **Matthias Church** in Fisherman's Bastion (its painted walls, vaults, altar), **Byodo-in**
  (the Amida, the bodhisattvas on clouds), **Caerphilly**'s hall, **Djenne** (mats, the mihrab), the **Erechtheion** (Callimachus' lamp, the
  altars, coffers). The **Potala**'s top storey is hollow now (`potala.py`): the hall of the tomb stupas; and so is
  the White Palace's great east hall (sixty-four pillars, the throne), its door on the stair tower's landing at 78.8, and the
  entrance hall on its porch.
- Looked at and left as they were: Notre-Dame de la Garde, Chenonceau, the Belvedere, Cordoba, Moritzburg, Hohenzollern, Hagia Sophia, St Isaac's,
  El Pilar, the Imam Mosque, Alexander Nevsky, Dendera, Prambanan (its cellas stand open, the gods in them).
- **Abu Simbel** (its halls' painted walls), **Kandariya** (the linga, ceiling, lamps), **Tikal** and **Chichen Itza** (stucco rooms; the jaguar throne and the
  chac mool shown from the older temple inside), the arena's stonework. **Teotihuacan**: chinked volcanic stone instead of one grey, the Palace of
  Quetzalpapalotl's painted patio (its pillars stand on multiples of 5 m: a pattern is laid from the building's zero, not from each pillar).
- **Ways through**: every block had walls of its own and often no door in them, so rooms nobody could enter. `interiors.doorway(parts, name, face, x, z, y)`
  cuts one (call it in the generator, before `apply`, once for each of the two walls that touch); `interiors.unpaned(parts)` takes the glass out of
  doors in a wall with `glass`. Done for the Parliament (porch, ceremonial hall, dome hall, chambers and their galleries), Versailles (both upper
  storeys, its gallery stair) and the US Capitol. `accesscheck` lists what is not reached; at a coarse `CELL` steep old stairs count as blocked, look
  again at .22. Stairs that must be walked: riser .135, run .245 (`interiors.steps`).
- Seen as open sites and left: Knossos, Djoser, Ur, Samarra, Park Guell, the Eiffel Tower, the Pont du Gard.
- **Tower Bridge**: a stair in each tower from the road to the high walkways (34 m), three floors on a steel frame, brick lining; the walkways stand at z +-4 now,
  clear of the corner turrets that shut their ends. `accesscheck` starts at the river and cannot reach the deck, so it lists the whole bridge.
- Massing still, by choice: the Harem's service ranges, and the Potala's hundreds of small rooms round its three halls.
- A palette name that isn't in `palettes.json` stops the WHOLE building from loading ("no palette"): `finishcheck` and `asmcheck` catch it, run them after a new rule.
- `acropolis.py` rewrites `acropolis.json` without its hand-placed offerings: `git checkout` that file after running it.
- `temples.py` rewrites `parthenon.json` without the `corner` triglyphs that file has: restore the file after running it.

`DETAIL=2 node test/supportcheck.mjs <name>` checks a building with plain columns, many times faster (it can report floating finials that full detail does not, and it
names a building whose shallow domes it cannot build).

## Loading a building faster, and landmarks added (2026-12-26)

**Where the time went** (Firefox, `assets.html`): one processor did the finishing (which rule each triangle takes), drew the patterns'
tiles and built the meshes, and the page's start read every building's JSON to make its list. Before -> after: the page 9.4 -> 4.2 s; Aachen 51.5 -> ~9 s, Trevi
33.2 -> 4.7, Versailles 13.6 -> 3.8, Cologne 3.0, St Basil .8.
- `finishpool.js` + `finish_worker.js`: a building's parts are shared out among up to eight workers and joined in the parts' order: the same groups, float for
  float. A small building (< 15,000 triangles) is done on the page; so is all of it in node, or when a worker fails (it says so on the console).
- `archmat.js` `drawTilesNow` / `dropTileWorkers`: the tiles a finish names are drawn by workers too. `architecture.js` `archReady`: a building shown once
  its finish is there, not twice.
- `creatures.js` `BUILDINGS_WHEN_ASKED`: `assets.html` reads a building's JSON when it is picked. The game still reads what it needs at its start.
- `patterns.js` tests a point only against the shapes near it.
- Checked: `test/archtextcheck.mjs` (557 buildings), `asmcheck`, `linkcheck`, `materialcheck`, and the game's page started in Firefox.

**The generators** (`code/tools/archgen/monument.py` is what they share: `Site(key, name)` writes building, finish and index in one):
`antiquity.py` (tomb-of-cyrus, pyramid-of-cestius, samanid-mausoleum), `arches.py` (arch-of-titus, arch-of-septimius-severus, arc-du-carrousel),
`greek_west.py` (temple-of-concordia, -segesta, -hera-ii, -poseidon, as they stand), `washington.py` (lincoln-memorial, jefferson-memorial,
washington-monument), `passage_tombs.py` (newgrange, treasury-of-atreus), `roman_works.py` (maison-carree, library-of-celsus, porta-nigra).
`ravenna.py` (mausoleum-of-theodoric, san-vitale, basilica-cistern), `belem.py` (belem-tower), `cathedrals.py` (reims, amiens, chartres, strasbourg: `gothic()`
of `notre_dame.py` with their measures), `bridge_assets.py` (anji-bridge, ponte-di-rialto, ponte-sant-angelo), `dahshur.py` (bent-pyramid, red-pyramid,
full size, their passages 2 m high so that they can be walked), `pula.py` (pula-arena, on the Colosseum's four-centre oval), `lion_gate.py` (lion-gate), `towers.py` (flatiron-building, empire-state-building,
transamerica-pyramid, the-gherkin, turning-torso: a hall, a lift, storeys high up to walk), `memorials.py` (walhalla, mazar-e-quaid, niteroi-museum; walhalla's way up after an aerial photograph: one flight, a pair outward, a pair inward, one flight over the terraces),
`obelisks.py` (the four of Rome's squares and the Pantheon's, Paris, London, New York, Istanbul; `shaft()` draws one with its signs).
`greek_ruins.py` (temple-of-aphaia, olympian-zeus, temple-of-apollo-bassae, tholos-of-delphi, meroe-pyramids; `column`, `beams`, `rubble` for any ruin),
`cathedrals_more.py` (burgos, leon, st-vitus), `amphitheatres.py` (verona-, nimes-, arles-arena: `arena()`, whole seats with ways through them and two ring galleries),
`roman_temples.py` (temple-of-hercules-victor, -portunus, -saturn, -vespasian, -antoninus-and-faustina, -vesta, -venus-genetrix, -venus-and-roma, and temple-of-vesta-tivoli),
`ottoman_mosques.py` (selimiye, suleymaniye, sehzade, fatih-mosque, bayezid-mosque, mihrimah-edirnekapi, nuruosmaniye: `Mosque.hall`, a half dome or a wall of windows on any side).
`eastern_domes.py` (ahmad-sanjar, gur-e-amir, bibi-khanym, itimad-ud-daulah, badshahi-mosque, humayun-tomb, bibi-ka-maqbara, qutb-minar, giralda: `onion(A, name, R, y, H)` finds the neck that gives a bulbous dome its height, `drum`, `well` a slab with a round opening).
`towers_east.py` (oriental-pearl, tokyo-skytree, shanghai-tower, burj-al-arab, marina-bay-sands, einstein-tower: `turned` a closed outline turned round the axis -- a body with the lift's well up its middle --, `tube` along a path, `order` the parts by their lowest corner).
`maya_nile.py` (temple-of-edfu, luxor-temple, temple-of-the-inscriptions, pyramid-of-the-magician: `pylon`, `cols` papyrus columns, masonry and stair tunnels cut out of a `meshkit.Solid`).
`bridges_more.py` (32 famous bridges on `bridges.py`: `susp` and `stayed` build one from a table row, `half_through` an arch through its deck; Most SNP's saucer, Alamillo, Rio-Antirrio, Royal Albert, Gateshead by hand; walk check with `CELL=1`, the spans are kilometres).
`cathedrals_gothic.py` (bourges, laon, rouen, salisbury, lincoln, york-minster, votivkirche, st-patricks, zagreb on `notre_dame.gothic`: `noTransept`, `westTowers: False`, `crossing_tower`, `east_end`). A `basilica` with `apse: 0` leaves the wall under the arcade's springing and the aisles' ends OPEN: the caller closes them (`east_end`), and `eastWindow` [{to, openings}] puts the great window in the wall above. A `flight` with `soffit: 0` is solid.
`romanesque.py` (speyer-cathedral, worms-cathedral, trier-cathedral: class `Church` -- `nave`, `crossing`, `arms`, `choir`, `octagon`, `square_tower`, `round_tower`, `gallery` the dwarf gallery, `inside`; `finish(...)` its rules).
`tuscan.py` (siena-cathedral on `Church`, orvieto-cathedral on round pillars; `front` the three-gabled front with mosaics). `early_mosques.py` (ibn-tulun, umayyad-mosque: `row` an arcade, `crest`, `mihrab`, `minbar`, `lamps`; pattern `mosaic/barada`).
`paris_domes.py` (pantheon-paris: one arm placed four times by `turn`; invalides: rotunda, four arms, four round chapels, the open crypt).
`romanesque_late.py` (bamberg-cathedral, naumburg-cathedral, durham-cathedral: `figure` a robed standing figure, `choir_bay`, `tower_feet`; `Church.spired`, `Church.polygon` a choir's end of five sides).

THE SLOW TILES KEPT (2026-12-26, `tilestore.js`): in the asset viewer a pattern that took over .25 s to draw (a mosaic laid stone by stone, a story window) stays in the browser's IndexedDB, compressed for the GPU, under a hash of its definition and of all the code that draws it: Aachen opens in 13 s the first time and in 4-5 s after. `?tilestore=0` skips it.

THE SHORT FORM (2026-12-26, the user: a building short in its file, large only when drawn). The buildings and the bridges are kept a line to a part, their meshes as `solids` -- `round`, `loft`, `rings`, or carved points packed as text -- each with the places it stands at (`code/tools/archgen/solids.py` says the format and writes it, `code/js/arch/solids.js` draws it); long `lines` of bars and `heights` of ground are packed too. 153 MB became 38, and 27 on 2026-12-27: carved solids are walked triangle by triangle (`code/tools/archgen/carved.py`, `code/js/arch/carved.js`), evenly spaced places are said as a run or a grid, and a value that comes twice in a definition stands once in its `shared` (`code/tools/archgen/folded.py`; `code/js/arch/folded.js` spells it all out again when the file is read, so nothing else needs to know; a Python tool reads a building with `folded.read(path)`). `kit.write_json` does it for every generator that uses it; after one that writes its file itself: `python3 code/tools/archgen/solids.py NAME`. The old form (`verts`, `faces`, indented) still loads. Nothing moves by more than about a millimetre, a repeated solid by 4 at most.
A `dome` of `thickness` 0 has a flat disc across its foot: over an inner dome or a tall conch whose crown stands higher give it `cap: false`, or the disc cuts the crown off (seen from below as a hole). A `gallery-apse` whose spring + R - T passes floor + galH needs its roof made so (`Church.choir`).
AACHEN's houses, shops and cafes and Saint Foillan's were taken away on 2026-12-26 at the user's wish; the cloister, the baptistery and the fountains stayed.
Each has over it what is MEASURED (and by whom), ESTIMATED and NOT BUILT. Around a monument only what belongs to it stands, no ordinary buildings.
- Not faults: the Tomb of Cyrus's steps cannot be climbed (a metre each); `accesscheck` lists wall and parapet tops wide enough to stand on
  (Lincoln, Jefferson, Celsus); Severus's attic is reached at the default `CELL` only.
- A semidome's (`sweep` .5) `cap: false` leaves its foot open to the room below; it opens toward -z, so `yaw` pi for an apse at the -z end.
- A wall opening that ends less than a hand under the wall's top leaves a lintel nobody passes under: build a parapet with gaps from boxes.
- `gothic()` takes `aisles`, `aisleWin` and, in `front`, `wall` (whole storeys between the towers), `sidePortal`, `towerFoot`, `towerMid`, `parapets`.
- `accesscheck` lists the cathedrals' organ lofts and Pula's podium ends and tower floors (no stair is built to them): not faults.
- An `oval` ring's openings are glazed unless the ring says `"glass": false`.
- `towers.py` `Tower`: `slab` (a solid storey with the lift's well through it), `room` (a walked storey), `elevator(stops, speed)`; in its `write` a rule's part
  name stands for its numbered fellows too. A roof of type `roof` has a flat ceiling at its foot: a hall going up under it needs slopes of its own (walhalla).
- `meshkit.Solid` works without numpy as well (the same faces, slower).
- `gothic()`: the vault's height comes from `spring`, `clerSpring` and the nave's width, not from `vaultY` (which hangs the lamps): compare the two (`leon` at first stood 1.7 m too high).
- A `wall`'s openings are measured from its left end, but from its middle when they stand in `tiers`.
- `tiers` of an `enclosure` take no `faces`: a storey with a door on one side only is an enclosure of its own under them (`giralda`, "shaft foot").
- The coarse access grid misses a door 2.4 m wide through a wall 4 m thick now and then: walk it in .1 m cells before calling the room shut (`bibi-khanym`).

SHORTER STILL (2026-12-29; the buildings and bridges 27.5 -> 19 MB, nothing moved by more than 1.4 mm, building them as fast as before):
- **Solids of one make said together** (`alike.py`; read by code/js/arch/solids.js `addRods`, `apart`): square struts as `{"rods": half thickness, "lines"}`, foot and head instead of eight corners -- the Gherkin 508 -> 78 KB; carved solids walked the same way share one `walk`, their points one after the other in `many`.
- **Rhythm** (`solids.py packed`, `rowsOf`): a long list of bars or places says each row as its step from the last, less the step `back` rows ago. Hangers, trusses, balusters repeat every few rows, so what is left is noughts, and those are counted. The lists of bars went from 1.8 to .5 MB. A list in the older form (no `back`) is no longer read.
- **`cased-pyramid`** (code/js/arch/casedpyramid.js; `dahshur.py shell`): a pyramid's core in courses and what is left of its casing, from a profile, a course height and a slow wave of damage; `layer` says which of the two a part is. The Bent Pyramid 357 -> 6 KB, the Red 270 -> 7.5. Blocks now close against each other and at the corners (they showed their backs).
- **`inscription`** (code/js/arch/inscription.js; `obelisks.py shaft`): eleven signs, drawn down an obelisk's shaft from its widths, `columns` and a `seed`. The Lateran obelisk 123 -> 5 KB; any shaft can carry it.
- **Built in the order they are written** (`folded.py in_order`): the parts stand in the file in the order they are built in, and `build` says how many of them are (`"build": 57`: the first 57). It named every part a second time: .85 MB of 21.5. `unfold` gives the names back.
- **Any list of rows of numbers** (`folded.py rows`): outlines, paths, profiles, a loft's own numbers are packed like the places where that is shorter, 1.4 MB. `unfold` spells them out; code reads and writes plain lists. `shared`, even empty, says that a file has something to unfold.
- **`soils`** (code/js/arch/soils.js; `great_zimbabwe.py soils`): the ground's kinds from one lattice of heights and the outlines of what lies in it, each kind a part by its `layer`. Great Zimbabwe 836 -> 394 KB.
- **`uncut-stones`** (code/js/arch/uncutstones.js; `matsumoto_site.py battered`): a castle's rampart of uncut stones from its faces, a stone's `size`, `bulge` and a `seed`. Matsumoto 718 -> 450 KB.
- **A turned outline** (`solids.py as_turned`, `"step": "turn"`): one outline, at each height moved, scaled and turned, found by itself in a mesh of rings; `solids.hoops` puts a rod round each level. Shanghai Tower 108 -> 29 KB.
- **The shared pieces too** (2026-12-29): `components/`, `elements/` and `furniture/` are written in the short form like the buildings (`solids.py brief`), 2.3 -> .8 MB; a tool reads them with `folded.read`, never `json.load`. The village and the dwellings, edited by hand, stay spelled out.
- Left as stored triangles: the Trevi's statues (.7 MB). They are carved from thousands of limbs and folds and thinned, which takes minutes (`TREVI_CACHE=folder` keeps the pieces between two runs of trevi.py).
- **Never clean a building's file as text.** Eight generators took the ".0" off whole numbers with a regular expression, and it also took two characters out of a packed string that held "2.0,": one cornice of Aachen flew. `solids.write` says whole numbers without ".0" itself.

`icons.py` (space-needle, lotus-temple, hallgrimskirkja): `petal` a leaf from its middle line, its half widths, `bow` and `cup`; `along` a smooth curve through points; Hallgrimskirkja's `sweep` runs one cross section down the nave and round the choir, so roof, vaults and arcade meet there by themselves.

`icons2.py` (guggenheim-new-york, cn-tower, taipei-101; 2026-12-29): the Guggenheim's ramp, parapet, leaning shell and strip of light are four `sweep`s along one `path: { helix: { r, y, turns, from } }` (sweep.js `pathPoints`; `walked` on a sweep makes it a floor), six turns in a few dozen bytes; its first turn starts just past the doors, so one walks in under its end. The CN Tower's shaft is one section of twelve corners drawn in with the height; Taipei 101's eight pods are one mesh placed eight times. `node test/accesscheck.mjs` walks all three.

A polygonal tiered tower's stairs (tiered.js) are 1.1-1.4 m wide by the storey's size: at .9 m their own railings left .5 m, and the Foxiang Ge's upper storeys could not be reached.

**Two faults the support check let pass (2026-12-27, seen by the user).** `node test/supportcheck.mjs` and `archcheck.py` find them now; `QUICK=1` runs the two alone, `SHARD=0/8` an eighth of the buildings.
- `footings` (check.js), "foot in air": Durham's west towers were 9.4 m wide on feet of 7 m. `overhang` weighs only a part's middle, and took the crown standing on the tower for something that holds it.
  Each point of a high wall's foot must lie inside the outline of what reaches up to it from below, give or take a metre, unless it hangs inside the building or says `cantilever`. `tower_feet(..., W=)` makes the feet as wide as the tower; Lincoln's west towers had none.
- `roofJoins` (check.js), "roof step" / "roof gap": the roof over a choir's end stopped .7 to 1.1 m under the choir's ridge (Naumburg, Bamberg, Ulm). `Church.polygon` takes the ridge's height itself now; give it a `rise` only for a lower roof against a gable.


**Faces that were not there (2026-12-27).** `earClip` (code/js/arch/build.js) stopped, without a word, at an outline with a doubled point or a bridge to a hole: whole end faces and floors were missing (the Escorial's, El Pilar's and the Registan's pendentive blocks, Sultan Hasan's drum, Anji's spandrels, every cavetto cornice's end in the Egyptian temples). It takes them now. An outline that runs ACROSS ITSELF, or whose well reaches over its edge, still has no inside there: `node test/outlinecheck.mjs [names]` (`SHARD=0/8`) compares each outline's area with its triangles'. Found and put right: St Basil's gallery roof, the Spilled Blood's west deck, Topkapi's mint yard, Moritzburg's stair landings, the backing of Krak's east wall, Florence's lantern buttresses, the Chrysler's 43rd Street glass and others; `geom.uncross` takes the loops out of a surveyed outline, `geom.hull` goes round a landing's corners. (Albrechtsburg's rock is listed for its underside, which nobody sees.) A rectangular well takes a `chamfer`.

**The feet in the air** the support check listed in fifteen landmarks are down on something: the Central Tower at Westminster goes up as the octagon it is, from the lobby's own walls; towers and halls at the edge of a rock have a foot below it (`hall(foot=)` in alhambra.py); gables stand on their walls.

**`code/tools/archgen/revival.py`** is the kit Neuschwanstein, Mont-Saint-Michel, Christ the Redeemer and Hatshepsut are written with (`crag`, `newel_tower`, `corbel_turret` ..). It had been overwritten by the Romanesque cathedrals' module of the same name, so those four could not be written again.

**Faces wound inside out (2026-12-29).** `node test/windcheck.mjs [words]` weighs every closed body of every part: one whose faces all look in, or whose neighbours disagree, is a hole one looks through. The suite asks it in `asmcheck.mjs`. It found a fault in 170 buildings, most of them in the engine: both ends of every bar (truss.js `barMesh`), the crockets and gablets of every pinnacle (pinnacle.js `hull`), the stalks of every Corinthian capital (capital.js), blocks let down by a negative height, as bridges' abutments are (assemble.js `letDown`), a handrail wound round a newel. `solids.py outward` turns a mesh's closed solids by itself.
Open shells are not asked: a window's surround has no back, and two of them may touch.

**The ambulatory's roof at Aachen** runs on over the three eastern bays up to the choir's wall (`aachen_core.py`, `before(P, m)` cuts a roof at a line); there was sky between the two.

**A shallow dome at a low detail** lay flat, or did not build at all: an arc of one segment has no crown. `domeCurve` (assemble.js) gives it two.

**Keys nothing reads (2026-12-29).** `node test/keycheck.mjs [words]` (in the suite: `key`) assembles every building with its definitions watched and names what is said of a part and never asked for. It found some forty kinds: Belem's terrace had its `well` beside its plan, not in it, and lay over the open cloister like a lid; Angkor's ruined towers said `crown: false` and wore crowns; panes said to be glass were stone. So now a part's own `kind` holds for a box, a prism, a loft, a wall and a column (`KINDLESS`, assemble.js: it says what the shape is -- "glass", "moulding", "water"), its own `railing` (`{ type, height }` or false) for every kind of stair and well, and a shikhara's `crown`. A dome's height is its `head`'s `rise`, never the dome's.

**The reach check looks at decks too (2026-12-29).** A slab marked `flatRoof` AND `walked` -- a terrace, a tower's deck, a paved court -- used to be passed over by `accesscheck`; it is a floor now. What nobody could get to, and can: Belem's whole tower (its footbridge stood 1.9 m beside its own rails and gate, its posts came up through the deck), Krivoklat's castle (the gatehouse stands askew behind the gate tower and their arches did not meet), the church under the dome of the Invalides (the plinth ran on across the door). `FROM=x,z,y` starts the walk at a point as well: the landing of an island, where the edge is water (Burj Al Arab).

**A thing across a door** is the usual cause: a plinth, a string course, a base moulding carried round a body in one piece. Break it at the opening.

**Two more (2026-12-29).** `arches.py arc-de-triomphe`: one great vault and one across it, so no `triumphal_arch` -- four piers, the masonry over the vaults as `screen`s with the arch cut out of their outline, `newel()` a stair whose step and turn follow from where its foot and its landing must look. `stepwell.py` (chand-baori): the whole well is one stepped section swept round three sides and one pair of flights (a `screen`, its outline stepped up and down again) set 127 times, each storey half a pitch aside of the one above -- the pattern of diamonds comes of itself, and whoever comes down a flight stands at the head of the next.

**The Eiffel Tower can be climbed (2026-12-29).** `eiffel_tower.py climb`: flights there and back up a leaning leg, those that climb inwards with deeper treads, so that every landing is met on its edge and all of a
kind stand in one line -- a stair of 22 flights is two flights, two landings and their places. A lift from the second floor to the third, a stair to the deck. The second floor's pavilions had closed every way to its middle.

**The way over a bridge (2026-12-29).** `test/waycheck.mjs` drives every bridge from end to end along each of its paths and gives the narrowest place, with a walker's headroom. `accesscheck` cannot see it: a deck with a truss across it is reached from both its banks.
Found: the bracing between the arch's ribs where they pass the road (Bayonne, Tyne, the generic through arch: `arch_ribs(way=)` leaves those heights free), the low struts at a curved truss's ends (Kwai), lattice across the road in the lift bridge's towers (`lattice_pier(portal=)`),
Gateshead's arch standing on its own footpath (its feet stand beside the way now, the stays go to the deck's inner edge).
Two more questions it asks of every bridge: the RAILS (`deck rails`, `tram rails`, `metro rails`) are free for 4 m over them all their length (the Erasmusbrug's
mast stood on its tram tracks with a way left on either side; Hohenzollern's tracks ran into its ribs: `deck(track_z=)` lays them between the arches; the Forth
Bridge's suspended spans were braced 4 m over the rails), and no PLATFORM at the deck's level beside it is left shut (the Kapellbruecke's link to its tower: `covered_house(gaps=)` opens the parapet).

**Villa Savoye (2026-12-29).** `savoye.py`: ramps as thin sloped slabs in one mesh (`Slopes`), curved walls as `sweep`s with a wall's profile (`screen`), one `enclosure` for the box with its strip window, unglazed along the garden.

**A keep is climbed (2026-12-29).** `tiered`: the square towers' stairs were .9 m wide, their two railings left a hand's breadth between them, and the well went on 5 cm past the top step, a slit one fell a storey through. Now 1.2 to 1.4 m, and the floor meets the step. Himeji: every floor reached (some 1400 m2 were not), a door from the court to each corridor turret -- not where its stair stands.

**Habitat 67 (2026-12-29).** `code/tools/archgen/habitat.py`: one box 354 times, piled by a rule (`pile`: a lattice of cells, each box on at least one below), and every window, garden and doorway read off which neighbours a box has; 41 kB. The homes on the ground and along the two streets in the air are entered; the storeys between are not.

**The support check, three times as fast (2026-12-29).** `check.js floating`: a cell's triangles are kept highest first and the search stops at the first wholly below the point; each knows its part's key. The findings are the same.

**Fallingwater (2026-12-29).** `fallingwater.py`: y 0 is the pool, the house 9.7 m up on beds of rock (`ledges`: slabs with a `ragged` edge each, so a bank is five numbers and a seed). A floor and its parapet are one tray, a `sweep` with round edges; `panes` fills a glass front between its doors. Live trees (`role: plant`) stand at y 0 only; those up on the banks are the kit's.

**Rows at equal steps (2026-12-29).** A railing's posts, balusters and the panels of a truss are bars at equal steps, but rounded to a millimetre each, so their steps never quite came back and were stored one by one. `solids.py runs` says a row as its first, its last and how many (and how many such rows go side by side: a bar left, a bar right, ...); `code/js/arch/solids.js rowsOf` works out those between, a millimetre off at most. Bars whose ends met still meet (`meets`), else they are said exactly; a turn is always exact. `paths` of bars become lines. The writer does this by itself. Bars 1028 to about 600 kB.

**Badshahi's minarets (2026-12-29)** are climbed: `climb` takes several towers, and a kiosk (`components/chhatri`, `hatch: yes`) that a stair comes up into.

**Qutb Minar's stair (2026-12-29).** The tower was closed: a painted door, and the caps of its script bands as discs through it. `eastern_domes.py climb` puts a stair into any tapering tower: an octagonal core from floor to floor, a newel stair that comes to each floor behind a door toward +z, a passage through the wall to the skin. The skin is open rings, its faces before a door left out.

**Borgund stave church (2026-12-29).** `borgund.py`: everything is laid off the walls' line (`outline(d)`, carried out by `d`): plinth, gallery, and the roofs between two such lines (`Shapes.skirt`); dragons and spires are `Shapes.tube`. Boards stand upright by the finish rule's `turn: 90`; a roof's underside is its `ceiling` surface, a gable's end its `wall`.

**Steep stairs in the reach check (2026-12-29).** `archAccess` takes a stride that is barred again in paces of 10 cm, as the walker's feet do: at a coarse cell the pyramids' stairs (Tikal, Borobudur) had counted as walls.

**Doorways and furniture that are as set out (2026-12-30).** A door marker's `data.panel: 0` is a doorway without a leaf (a stoa, a temple's
opening). A definition with `"fit": false` keeps its furniture as it is set out: room.js leaves none out for touching another (the outskirts' yards).

**The crossing of a gabled church (2026-12-30).** Bamberg's and Naumburg's roofs left the square where nave and transept meet open from above; it is roofed now.

**Famous bridges as monuments (2026-12-30).** `architecture.js` registers `bridges/<name>` as a landmark too (all but the `generic-` ones), under its name
without hyphens (`?monument=starimost`); a period lists those up to about 900 m long (`landmarks`). The longer ones would need a world wider than the river map grows.

## The Belvedere's lower half; a palace as blocks; roofs over any outline (2026-12-31)

- **The Lower Belvedere** (`archgen/belvedere_lower.py`): from the upper cascade's court down to the Rennweg gate: the middle garden, the
  lower cascade, four hornbeam bosquets round the great basins, the twelve Months and eight Muses, the palace (Marble Hall, state rooms,
  end pavilions, court wings) and its cour d'honneur. It adds and replaces its own parts only (`lower ...`), so it can be run again;
  belvedere.py wrote the upper half, and later passes have worked on the JSON since: do not run that one over it. Compressed as the
  upper garden is; heights, bays and rooms are estimated. Everything lies in the ground (`site.dig`), 3.6 and 4.8 m down.
- **`archgen/blocks.py`**: a palace as outlined blocks with storeys, bays, doorways and party walls, shared by both Belvedere scripts.
- **A flight's `base` counts on top of its `at`** height: a stair standing at y -3.6 has `base` 0. The Belvedere's court stairs had both
  and lay a storey too deep.
- **Doors: `from: [x, z]`** (assets/doors): the middle the doors look away from, for a landmark of several houses. Without it the site's middle.
- **Walls below the ground** take a finish with `align: "part"`; otherwise the splash of dirt at a wall's foot is drawn at height 0, halfway up.
- **Roof `outline`** (`arch/outlineroof.js`): a roof over any convex plan, one slope from every wall, `gables` naming the walls without one.
  For wings that taper or stand skew (Melk).
