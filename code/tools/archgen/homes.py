#!/usr/bin/env python3
"""HOUSES OF THE PERIODS, BUILT AGAIN ROOM BY ROOM (2026-11-24): dwellings.py made each period's town house as a shell --
walls, a roof, a floor, a hearth marker. Here they are built as they were lived in: the rooms and what divides them,
the frame that carries them, the hearth, the beds, the places people sit, the store and the work.

    python3 code/tools/archgen/homes.py [minka ...]

writes, for each house (all without arguments)
  assets/architecture/dwellings/<key>.json   the definition (dwellings.py's REBUILT skips these keys)
  assets/finishes/<key>.json                 its finish, by part name

It speaks modern.py's words (House: `box`, `item`, `part_x`/`part_z` partitions with doorways, `floors`, `door`) and
keeps dwellings.py's conventions: the street front +z, the door on it, the house's footprint as before (the towns and
ports.json lay plots by it). An enclosure's openings are given by where they are, not by face and offset:
`front(x, ...)`, `back(x, ...)`, `east(z, ...)`, `west(z, ...)` -- the faces run front +x, east -z, back -x, west +z,
each `at` from its middle.

THE MINKA (Japan, Edo farmhouse, 1600-1900), 10 x 7 m under a hip-and-gable (irimoya: code/js/arch/build.js `gablet`) thatch:
  the DOMA       the earthen east third: the wide sliding entrance, the clay range (kamado) on the back wall with its
                 pot and kettle, the water jar, the woodpile, a back door to the well; a step stone up to the floor
  the HIROMA     the raised board floor's main room open to the doma, the sunken hearth (irori) in it with the kettle on
                 its pot-hook (jizai-kagi) from the beam, three places on the floor round it
  the ZASHIKI    the guest room at the front west, matted, its alcove (tokonoma) with flowers, a low table, a screen
  the NANDO      the sleeping room behind it, matted: two futons, the clothes chest
  the frame      the great post (daikoku-bashira) where the floor meets the doma, the beams across under the roof, the
                 walls' posts and ties in their plaster (timber/shinkabe), the veranda (engawa) along the front, the
                 slatted windows (renji) to the back

THE IZBA (Russia, 900-1900), 6.4 x 7.6 m of round logs, its plank gable to the street:
  the SENI       the cold entry down the west side from the street door: the bench with the water buckets, the
                 firewood stacked, the ladder up to the loft; doors off it to the warm room and the store
  the WARM ROOM  the great whitewashed stove (pech) in the corner by its door -- the mouth (chelo) over the hearth ledge
                 (shestok) to the street windows, a sleeper's place on top, the chimney up through the roof --, the
                 polati shelf from the stove across to the wall, the chest and the cradle under it; before the stove's
                 mouth the women's corner (cupboard, churn, spinning wheel); diagonally across, the RED CORNER: the icon
                 on its shelf with its lamp, the table, the fixed benches (lavki) along both walls and a loose one
  the STORE      (klet) behind: barrels, sacks, the quern, the cloth chest
  outside        the carved, painted window frames (nalichniki) with their shutters open, the ridge log (konek)

THE GREEK HOUSE (Olynthos, -600--100), 12 x 14 m of limewashed mud brick on a stone socle round a paved court:
  the street     the ANDRON (men's dining room: pebble mosaic, three couches round the walls, a table before each, the
                 door off-centre so they fit), the passage in from the house door, the STORE of great jars, the SHOP
                 open to the street behind its counter
  the court      the altar of Zeus Herkeios, the cistern's mouth; the PASTAS along its back: columns, the loom
  the back       the OIKOS round its hearth (eschara), the KITCHEN (hearth under its flue, quern, jars) with the BATH in
                 its corner, the THALAMOS (couch, chest)
  the roofs      two tiled lean-tos falling into the court

THE EGYPTIAN HOUSE (Deir el-Medina, -2000--500), 8 x 10 m of whitewashed mud brick, its rooms one behind the other:
  the FIRST ROOM off the lane: the household shrine on its brick platform (the lit clos) with its stela and offering bowl
  the MAIN ROOM  the red palm column under the beam, the brick divan (mastaba) with its cushions, the ancestors' false
                 door, a low table; the BEDROOM behind (two beds, the chest)
  the KITCHEN    open to the sky, a reed shade at the back: the bread oven, the hearth and its pot, the quern, the water
                 jar; the stair up along its front wall to the flat roof -- the parapet, the reed shelter and the mat
                 where the family slept in summer

THE MAYA HOUSE (na; Yucatan, -1000-1900), 7.2 x 4.2 m with rounded ends on a stone platform under a steep palm thatch:
  doors in the middle of both long sides, facing; the KITCHEN END round the three hearth stones and the griddle (comal),
  the grinding stone, the water jar, baskets, the maize loft (tapanco) overhead; the SLEEPING END with its hammocks slung
  across from wall to wall, the house altar (cross, candle, flowers) at the end

THE NORSE LONGHOUSE (Scandinavia, Iceland, 800-1100), 20 x 6 m of turf on stone, a turf roof on two rows of carved posts:
  the HALL       the long fire in its kerb of stones down the middle, the cauldron on its chain from a tie beam; the
                 raised platforms (set) along both walls -- bedding, chests, the high seat between its carved pillars --,
                 the front one stopping short of the door; panelled inside (the `hall interior` part tells the finishes
                 which face of the turf is in)
  the BYRE       west of a plank screen: the stalls either side of the dung channel, straw
  the STORE      east of another: barrels, sacks, the quern

THE BLACKHOUSE (the Hebrides, 1700-1900), dry stone two metres thick with turf on the wall heads, the thatch on their
inner edge; one door for people and cattle:
  the BYRE       the stalls along the back wall, the dung channel, straw, the peat stack by the screen
  the KITCHEN    the peat fire on the floor in its stones, no chimney, the pot; the box bed, the cupboard, the settle
                 with its back to the door's draught, the spinning wheel, a stool
  the CLOSET     the second box bed, the kist, the churn

THE IROQUOIS LONGHOUSE (the Haudenosaunee, 1100-1800), 18 x 6 m, a barrel of bent poles in elm bark -- a thin arc swept
down the length, its ends closed by half-disc screens:
  the AISLE      down the middle, a fire every few metres in its ring of stones, each with its pot
  COMPARTMENTS   four a side: the bunk platform, bark screens between families, the shelf over for baskets and corn;
                 each family's place on the bunk's edge facing the shared fire
  VESTIBULES     at both ends behind screens: sheaves, baskets, the firewood

THE ROUNDHOUSE (Iron Age Britain and Gaul, -800-100), 8 m across, wattle and daub under a steep cone of thatch on eight
posts and their ring beam, the door toward the sunrise between two of them:
  the HEARTH     in the middle in its kerb, the cauldron on its chain from the beam across from post to post, stools
  the BEDS       in the outer ring at the back, between wattle screens running from each post to the wall
  WORK           the loom in the light inside the posts on one side; the quern, the jars, the basket, the sheaves

THE GER (the steppe, -500-1900), 6 m across, felt over a lattice wall and roof poles to a crown on two painted posts,
the door to the south:
  the STOVE      in the middle, its pipe up through the crown, the kettle; the low table for tea behind it, stools
  the KHOIMOR    at the back facing the door: the painted chest with the shrine's candles, chests either side
  the BEDS       along the wall east and west, the cradle by the east one
  the KITCHEN    on the east, the women's side: cupboard, churn, the bucket by the door

THE TIPI (the Great Plains, 1500-1900), buffalo hide round a cone of lodgepoles, the door to the east (+x) a hide flap
(assets/doors/dwellings/tipi.json):
  the LINER      painted, to shoulder height, open at the door
  the FIRE       in its stones in the middle, the kettle; the earth altar between it and the place of honour
  the BEDS       of robes round the liner, the place of honour at the back facing the door, each with its willow
                 backrest leaning on the liner; the painted parfleches stacked between

THE PIT HOUSE (Anglo-Saxon England, the Slavic lands, 400-1100), a plank-lined pit half a metre deep under a gable of
thatch on two ridge posts, open at the east end where the steps come down -- a weaving shed as often as a home: the
loom across the west end, the straw bed along the north side, the hearth (clear of the way in from the steps), the
stool, the quern, the jar and the basket of wool

THE CRANNOG (Ireland and Scotland, -800-1600), the roundhouse (round_house, shared) on a round platform of logs on piles
out in a loch, its door turned to the walkway to the shore, a fence of hurdles round the edge; no loom in its smaller ring

THE STILT HOUSE (Southeast Asia, 500-1900), one room of planks two metres up on posts under steep thatch, the veranda and
its ladder before the door: the hearth -- a box of clay on the floorboards -- in the back corner with the pot and the
jar, the sleeping mats along the east end, the chest, the low table with the places round it on the floor; the water
jars, a basket and the rice on the veranda

THE RONDAVEL (Southern Africa, 1000-1900), a round limewashed wall of mud brick under a thatched cone, the door and two
small windows: the hearth in its ring of stones in the middle with the pot and the stools; the clay bench round the
back -- the umsamo, the ancestors' place -- with the beer pots on it and places on its edge; the sleeping mats either
side, the quern, the water pot and the basket by the door

THE SIHEYUAN (China, Ming and Qing, 1400-1900), four halls round a court behind grey brick blind to the lane, each hall
its own gable of tube tiles, their fronts to the court lattice and paper lacquered red (part_x/part_z with windows):
  the GATE       at the south-east corner, the spirit screen facing it across the front yard, the festooned gate
                 (chuihuamen) under its little painted roof in the cross wall into the inner court
  the MAIN HALL  north, facing south: the altar table with the candles and the scroll, the square table between the
                 master's and the mistress's armchairs, guests' chairs down the sides; the master's room east (the
                 kang under the windows, its table, the canopy bed), the study west (desk, books, the screen)
  the WINGS      the sons' room and the kitchen (the stove, the jars) east; the daughters' kang and the store west
  the SOUTH ROW  the guest room (table and four chairs), the servants' room, the gate passage

THE DOMUS (the Roman world, -200-400), as at Pompeii: plastered walls blind to the street but for the door and the two
shops let out on either side of the fauces:
  the ATRIUM     under its compluviate roof falling in to the opening over the impluvium (the roof form `compluvium`):
                 the marble table behind the basin, the strongbox, the lararium in the west ala, the cupboard of the
                 masks in the east; two cubicula either side, each its bed and its lamp on a tripod
  the BACK RANGE the tablinum open through from the atrium to the peristyle (the master's chair, table, scrolls), the
                 triclinium of three couches round their table (the middle one facing the door), the kitchen's
                 masonry hearth, the amphorae and the quern
  the PERISTYLE  the garden with its fountain and pots under the open middle of a second compluvium on columns, the
                 table and chairs in the east walk
  the SHOPS      a thermopolium (the counter, the jars) and a bakery (the querns, the sacks)

THE COURTYARD HOUSE (the Islamic world: Damascus, Cairo, Fez, 700-1900), two storeys blind to the lane round a court:
  the WAY IN     bent -- the door at the corner, the vestibule with the doorkeeper's bench, west into the passage,
                 north into the court -- so the lane never sees in
  the COURT      marble flags, the tiled fountain, the roses in pots; its walls tiled to the dado, a carved band above
  the QA'A       north, the reception room: divans round three walls, the tray with the kettle; the store and the bath
                 at its ends (the bath off the kitchen)
  the IWAN       south, open to the court in the shade: divans and a tray; the guest room beside it
  the KITCHEN    east: the hearth against the outer wall, jars, table, quern; the STAIR west up onto the terraces
  UPSTAIRS       the family's rooms over the qa'a (mattresses, chests, the cradle), their doors off the flat roofs
                 walked on in the evening behind their parapets

THE HAVELI (North India: Rajasthan, Gujarat, Delhi, 1400-1900), a merchant's house of two storeys round its chowk, plain
and rose-plastered to the lane but for the jharokhas over the gate:
  the DALANS     pillared verandahs round the court on both floors, the jali railing round the gallery; the tulsi in
                 its altar in the middle of the court
  BELOW (men's)  the gate hall; the baithak (divans, the tray); the merchant's office (his low desk, the strongbox);
                 the puja room on the axis at the back, the kitchen's chulha and its water pots, the stores, the bath
  ABOVE (women's) the long room behind the jharokhas; the bedrooms of charpais, the chests, the cradle; charpais out in
                 the gallery for the hot nights; the dog-leg stair on up to the roof terrace

THE PUEBLO (the Southwest, 900-1900), adobe rooms stacked in three terraces stepping back east, each roof the next one's
yard, the vigas out through the walls, ladders up the west face:
  BELOW          the living room round its fire pit, the mealing bins (querns), the jars and bedding; the storerooms
                 and the granary behind it, dark, stacked with corn
  THE TERRACE    the horno (the beehive oven), the corn drying; the living room with its corner fireplace, the
                 sleeping room behind it
  THE TOP ROOM   the weaver's loom, his bedding

THE HOGAN (the Southwest, Navajo, 1500-1900), eight walls of logs, the roof corbelled in rings out over a jutting first
course and earthed over, the door east, the smoke hole over the fire:
  the sheepskins round the walls, the head of the family's at the west facing the door; the women's side south (the
  upright loom and its rug, the water jars, the flour), the men's north (the trunk); the cradleboard by the door

THE IGLOO (the Arctic, Inuit, 1000-1900), snow blocks spiralled into a dome, the tunnel east on its banked walls:
  the sleeping platform (the back half of the floor built up out of the cold) under the caribou skins; the qulliq,
  the soapstone lamp, on its snow stand with the pot hung over it from the rack; the bench of stores; the harpoon

THE WIGWAM (the Eastern Woodlands, Algonquian, -1000-1850), bent saplings, reed mats round the foot, bark lapped over:
  the mat-covered platforms round the wall but at the door, the furs on them; the fire under the smoke hole and the
  trade kettle; the corn mortar with its pestle, the baskets and the pot by the door

THE BEEHIVE HUT (Southern Africa, Zulu iqhugwane, 1000-1900), a woven dome thatched to the ground, the low door east:
  the two posts and the hearth in its clay rim between them; the men's side right as you come in (the stool), the
  women's left (the grinding stone); the sleeping mats; the umsamo ledge at the back with the beer pots

THE BEDOUIN TENT (Arabia, the Sahara, the Levant), the beit al-sha'ar: goat hair over three rows of poles, open in front:
  the qata' curtain parting the men's side (the cushions, the camel saddle, the coffee hearth, the dallah and the
  mortar) from the women's (the cooking hearth, the grain and water skins, the bedding piled, the hand mill, the cradle)

THE CAMP TENTS, furnished as they were lived in (round_tent() the bell tent's and the pavilion's body):
  BELL TENT      the bedrolls with their feet to the pole, the knapsacks, the muskets stood round the pole, the lantern
  PAVILION       the knight's: his bed, chest, table and chair, candlestand and shield on his carpet; valance, pennant
  MARQUEE        the officers': the map table and chairs to one side of the door, the curtain, the cots and chests behind
  WEDGE TENT     two bedrolls, the packs, a musket
  ROMAN TENT     the contubernium's beds at the back, the scuta and pila by the walls, its hand mill and grain
"""
import math
import fcntl, json, math, os, sys
from kit import Q, op, FLAT, at, tiles, write_json, ROOT
from modern import House, flight, hole_len

PI = math.pi


def opening(at_, w, sill, head, **k):
    return op(at_, w, sill, head, FLAT, glass=False, **k)


def front(x, *a, **k): return ("0", opening(x, *a, **k))
def east(z, *a, **k): return ("1", opening(-z, *a, **k))
def back(x, *a, **k): return ("2", opening(-x, *a, **k))
def west(z, *a, **k): return ("3", opening(z, *a, **k))


def faces(*ops):
    out = {}
    for f, o in ops: out.setdefault(f, []).append(o)
    return out


def sit(h, name, x, y, z, face):
    """a place to sit on the floor (a cushion): `face` the heading sat facing (0 +x, pi/2 -z)"""
    h.add(name, {"type": "marker", "role": "spot", "at": [at(x, y, z)], "data": {"pose": "sit", "face": round(face, 7)}})


# =====================================================================================================================
def minka():
    W, D, T, H = 10.0, 7.0, 0.15, 2.7
    xi, zi = W / 2 - T, D / 2 - T                     # 4.85, 3.35 inside
    F = 0.5                                           # the raised floor's top
    xd = 1.0                                          # where the floor ends and the doma begins
    xp = -2.0                                         # the screens between the hiroma and the matted rooms
    h = House(items="items/")
    # -- the floors: the boards (one solid deck on its stones), the doma's beaten earth; the veranda outside
    h.box("raised floor", -W / 2, -D / 2, xd, D / 2, 0, F)
    h.box("earth floor", xd, -D / 2, W / 2, D / 2, 0, 0.05)
    h.box("engawa", -W / 2 + 0.1, D / 2, xd - 0.1, D / 2 + 0.8, 0, F - 0.05)
    h.box("agarikamachi", xd - 0.12, -zi, xd, zi, 0, F + 0.02)                         # the dark edge beam of the floor
    h.box("step stone", xd, -0.45, xd + 0.6, 0.35, 0, 0.25)
    # -- the walls: the frame's posts and ties in white plaster; the doma's sliding entrance, the floor's wide front
    #    opening onto the veranda (its shoji slid back), the slatted windows behind
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(2.7, 1.8, 0, 2.0), front(-2.0, 4.4, F, 2.3),
                                   east(0.0, 1.2, 1.0, 1.8), back(2.5, 1.2, 1.0, 1.8), back(4.1, 0.85, 0, 1.8),
                                   back(-3.5, 1.6, F + 0.75, 2.2), west(-1.7, 0.9, F + 0.8, 2.2))},
          about="the frame and its plaster: the doma's door, the veranda's opening, the kitchen's slats, the back door, the rooms' windows")
    # -- the matted rooms: their fusuma (sliding screens, two pulled back) and their tatami
    pH = H - F
    h.part_x(xp, -zi, zi, F, pH, doors=[(-1.7, 1.8), (1.7, 1.8)], name="fusuma")
    h.part_z(0.0, -xi, xp - 0.06, F, pH, doors=[(-3.5, 1.8)], name="fusuma 2")
    h.floors({"tatami": [(-xi, -zi, xp - 0.06, -0.06), (-xi, 0.06, xp - 0.06, zi)]}, F, 0.03)
    h.box("tokonoma", -xi, 1.0, -xi + 0.6, 2.8, F, 0.15)
    h.item("tools/flowerpot", -xi + 0.3, F + 0.15, 1.9, 0, 1)
    # -- the frame inside: the great post, two more on the floor's edge, the beams across under the roof
    h.add("daikoku-bashira", {"type": "box", "width": 0.3, "length": 0.3, "height": H, "at": [at(xd - 0.06, 0, 0.0)]})
    h.add("posts", {"type": "box", "width": 0.18, "length": 0.18, "height": H, "at": [at(xd - 0.06, 0, -2.3), at(xd - 0.06, 0, 2.3)]})
    h.add("beams", {"type": "box", "width": 0.26, "length": D - 2 * T, "height": 0.32, "at": [at(x, H - 0.32, 0) for x in (xp, xd - 0.06, 3.1)]})
    # -- the irori: a sunk hearth in the hiroma's floor, framed; the kettle on its pot-hook; three places round it
    ix, iz = -0.5, -0.9
    h.box("irori", ix - 0.48, iz - 0.48, ix + 0.48, iz + 0.48, F, 0.035)
    h.box("irori ash", ix - 0.38, iz - 0.38, ix + 0.38, iz + 0.38, F, 0.04)
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(ix, F + 0.04, iz)], "data": {"r": 0.28, "h": 0.3}})
    # (the hook hangs from a tie beam across the hiroma, between the beams over the screens and the floor's edge --
    #  the frame's own beams run front to back and none passes over the hearth)
    h.box("tie beam", xp + 0.13, iz - 0.1, xd - 0.19, iz + 0.1, H - 0.32 - 0.2, 0.2)
    h.box("jizai-kagi", ix - 0.02, iz - 0.02, ix + 0.02, iz + 0.02, F + 0.95, H - 0.52 - F - 0.95)
    h.item("tableware/kettle", ix, F + 0.68, iz, 0, 1, solid=False)
    sit(h, "place 1", ix - 0.95, F, iz, 0)
    sit(h, "place 2", ix + 0.95, F, iz, PI)
    sit(h, "place 3", ix, F, iz + 0.95, Q)
    # -- the zashiki: a low table, a folding screen by the back screens
    h.item("furniture/low-table", -3.5, F + 0.03, 1.8, 0, 1, params={"r": 0.45, "h": 0.33})
    sit(h, "place 4", -3.5, F + 0.03, 2.6, Q)
    h.item("furniture/folding-screen", -2.9, F + 0.03, 0.35, 0, 1, params={"n": 4, "h": 1.4})
    # -- the nando: two futons side by side, their heads to the west; the clothes chest by the door
    h.item("furniture/pallet", -3.75, F + 0.03, -2.45, 0, 1, params={"l": 1.9, "w": 0.8})
    h.item("furniture/pallet", -3.75, F + 0.03, -1.4, 0, 2, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", xp - 0.38, F + 0.03, -2.85, -Q, 1)               # (its back to the screens)
    # -- the doma: the clay range with its pot and kettle, the water jar and bucket, the woodpile by the door, a broom
    h.box("kamado", 1.75, -zi, 3.35, -zi + 0.75, 0.05, 0.72)
    h.add("kamado fire", {"type": "marker", "role": "fire", "at": [at(2.55, 0.05, -zi + 0.4)], "data": {"r": 0.2, "h": 0.25}})
    h.item("tableware/cooking-pot", 2.15, 0.77, -zi + 0.37, 0, 1, solid=False)
    h.item("tableware/kettle", 2.95, 0.77, -zi + 0.37, 0, 2, solid=False)
    h.item("tools/storage-jar", 4.45, 0.05, -2.2, 0, 1)
    h.item("tools/bucket", 3.85, 0.05, -2.3, 0, 1)
    h.item("furniture/woodpile", xi - 0.55, 0.05, 1.6, Q, 1)
    h.item("tools/broom", xd + 0.45, 0.05, 3.0, 0, 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(2.7, 0.05, D / 2 - T / 2)], "data": {"w": 1.8, "h": 2.0}})
    h.add("roof", {"type": "roof", "form": "gablet", "width": D, "length": W, "pitch": 50, "hipH": 0.7, "overhang": 0.9,
                   "at": [at(0, H, 0, Q)], "shell": 0.45})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch", "surface": "roof"},
        {"parts": "walls", "pattern": "timber/shinkabe", "palette": "frame-dark"},
        {"parts": ["raised floor", "engawa"], "pattern": "timber/boards", "palette": "pine"},
        {"parts": ["tatami"], "pattern": "floors/basketweave", "palette": "straw"},
        {"parts": ["earth floor", "irori ash"], "pattern": "stone/sand", "palette": "earth"},
        {"parts": ["fusuma", "fusuma 2"], "pattern": "stone/plaster", "palette": "linen"},
        {"parts": ["daikoku-bashira", "posts", "beams", "tie beam", "agarikamachi", "irori", "jizai-kagi", "tokonoma"], "pattern": "timber/wood", "palette": "chestnut"},
        {"parts": ["kamado"], "pattern": "stone/plaster", "palette": "mud"},
        {"parts": ["step stone"], "pattern": "stone/granite", "palette": "granite"},
    ]
    return h, rules, dict(name="Minka", era="1600-1900", region="Japan (Edo farmhouse)",
                          about="the Japanese farmhouse: a timber frame on stones under a great hip-and-gable thatch -- the earthen "
                                "doma with its clay range, the raised hiroma round its sunk hearth, the matted guest and sleeping rooms "
                                "behind sliding screens, a veranda along the front")


# =====================================================================================================================
def indian_hut():
    W, D, T, H = 5.6, 4.2, 0.35, 2.3
    xi, zi = W / 2 - T, D / 2 - T                     # 2.45, 1.75 inside
    P = 0.4                                           # the plinth's top: the floor
    xk = 0.9                                          # the mud partition: the living room west of it, the kitchen east
    h = House(items="items/")
    h.box("plinth", -3.2, -2.6, 3.2, 3.2, 0, P)
    h.box("step", -1.25, 3.2, -0.35, 3.55, 0, 0.2)
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, P, 0)], "glass": False,
                    "faces": faces(front(-0.8, 0.9, 0, 1.75), front(-2.0, 0.5, 1.0, 1.6), east(0.0, 0.5, 1.1, 1.6),
                                   back(-1.3, 0.6, 1.1, 1.6), west(-0.6, 0.5, 1.2, 1.6))},
          about="mud walls, plastered and limewashed: the low door, small windows high in the wall")
    h.part_x(xk, -zi, zi, P, H, doors=[(-0.9, 0.8)], name="partition")
    h.add("rafters", {"type": "box", "width": 0.12, "length": D - 2 * T, "height": 0.12, "at": [at(x, P + H - 0.12, 0) for x in (-1.6, 0.0, 1.7)]})
    h.add("posts", {"type": "column", "radius": 0.07, "height": 1.6, "sides": 6, "at": [at(-2.6, P, 2.9), at(0, P, 2.9), at(2.6, P, 2.9)]})
    h.add("roof", {"type": "roof", "form": "hip", "width": W, "length": D, "pitch": 32, "overhang": 1.0, "at": [at(0, P + H, 0)], "shell": 0.25})
    h.add("door", {"type": "marker", "role": "door", "at": [at(-0.8, P, D / 2 - T / 2)], "data": {"w": 0.9, "h": 1.75}})
    # -- the living room: a charpai along the back wall and one along the west, the low table between two stools, the
    #    lamp's ledge
    h.item("furniture/charpai", -1.3, P, -zi + 0.48, 0, 1)
    h.item("furniture/charpai", -xi + 0.48, P, 0.55, Q, 2)
    h.item("furniture/low-table", -0.7, P, 0.1, 0, 1, params={"r": 0.35})
    for i, (x, yaw, face) in enumerate(((-1.3, Q, 0.0), (-0.1, -Q, PI))):
        h.item("furniture/stool", x, P, 0.1, yaw, i + 1, params={"h": 0.35}, markers=["seat"])
        sit(h, f"stool {i + 1} place", x, P + 0.35, 0.1, face)
    h.box("lamp ledge", -2.2, -zi, -1.4, -zi + 0.2, P + 1.25, 0.05)
    h.item("tools/lantern", -1.8, P + 1.3, -zi + 0.1, 0, 1, solid=False)
    # -- the kitchen: the clay chulha against the east wall, its pot, the cook's low stool before it; the water pots;
    #    the tall grain bin (kothi) in the corner; the pot shelf over the hearth's end of the back wall
    h.box("chulha", 1.95, -zi, xi, -1.0, P, 0.25)
    h.add("chulha fire", {"type": "marker", "role": "fire", "at": [at(2.2, P, -1.38)], "data": {"r": 0.2, "h": 0.25}})
    h.item("tableware/cooking-pot", 2.2, P + 0.25, -1.38, 0, 1, solid=False)
    h.item("furniture/stool", 1.45, P, -1.38, Q, 3, params={"h": 0.2}, markers=["seat"])
    sit(h, "cook's place", 1.45, P + 0.2, -1.38, 0.0)
    h.item("tools/storage-jar", 2.18, P, 1.45, 0, 1)
    h.item("tools/storage-jar", 2.18, P, 0.95, 0, 2)
    h.box("kothi", xk + 0.06, 1.1, 1.6, zi, P, 1.5)
    h.box("pot shelf", xk + 0.06, -zi, 1.85, -zi + 0.22, P + 1.15, 0.05)
    h.item("tableware/bowl", 1.2, P + 1.2, -zi + 0.11, 0, 1, solid=False)
    h.item("tableware/plate", 1.55, P + 1.2, -zi + 0.11, 0, 1, solid=False)
    # -- the veranda: a charpai by the wall, the tulsi altar at the corner
    h.item("furniture/charpai", 1.4, P, 2.6, 0, 3)
    h.box("tulsi altar", -2.85, 2.45, -2.35, 2.95, P, 0.7)
    h.item("tools/flowerpot", -2.6, P + 0.7, 2.7, 0, 2)
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch"},
        {"parts": "walls", "pattern": "stone/plaster", "palette": "earth", "below": 1.2},
        {"parts": "walls", "pattern": "stone/plaster", "palette": "plaster-ochre"},
        {"parts": ["partition", "kothi", "tulsi altar"], "pattern": "stone/plaster", "palette": "plaster-ochre"},
        {"parts": ["plinth", "step", "chulha"], "pattern": "stone/plaster", "palette": "earth"},
        {"parts": ["posts", "rafters"], "pattern": "timber/bark", "palette": "chestnut"},
        {"parts": ["lamp ledge", "pot shelf"], "pattern": "timber/wood", "palette": "chestnut"},
    ]
    return h, rules, dict(name="Village hut", era="-500-1900", region="India",
                          about="the Indian village house: mud walls on a raised plinth, plastered and limewashed, a hipped thatch "
                                "over a veranda on posts -- the living room with its charpais, the kitchen behind a mud partition "
                                "with the clay hearth (chulha), the water pots and the tall grain bin (kothi), the tulsi altar outside")


# =====================================================================================================================
def izba():
    W, D, T, H = 6.4, 7.6, 0.24, 2.9
    xi, zi = W / 2 - T, D / 2 - T                     # 2.96, 3.56 inside
    F = 0.12                                          # the plank floor's top
    xs = -1.6                                         # the log wall between the seni (west) and the rooms
    zk = -1.2                                         # the wall between the warm room (front) and the store (back)
    h = House(items="items/")
    h.box("floor", -xi, -zi, xi, zi, 0, F)
    h.box("door step", -2.85, D / 2, -1.75, D / 2 + 0.45, 0, 0.14)
    # -- the walls: round logs notched at the corners; the street gable's three windows into the warm room, two more in
    #    the east wall either side of the red corner; the seni's door and its slit; the store's small back window
    wins = [-0.75, 0.75, 2.25]
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(-2.3, 0.9, 0, 1.9), *[front(x, 0.6, 1.0, 1.75) for x in wins],
                                   east(2.4, 0.6, 1.0, 1.75), east(0.9, 0.6, 1.0, 1.75),
                                   west(-1.0, 0.3, 1.2, 1.6), back(1.0, 0.45, 1.2, 1.6))},
          about="round logs, notched at the corners: the gable's three windows, two in the east wall, the seni's door")
    h.add("log ends", {"type": "column", "radius": 0.13, "height": H, "sides": 8,
                       "at": [at(sx * (W / 2 + 0.12), 0, sz * (D / 2 + 0.12)) for sx in (-1, 1) for sz in (-1, 1)]})
    h.part_x(xs, -zi, zi, F, H - F, doors=[(1.2, 0.8), (-2.4, 0.8)], name="seni wall")
    h.part_z(zk, xs + 0.05, xi, F, H - F, name="store wall")
    h.add("matitsa", {"type": "box", "width": W - 2 * T, "length": 0.26, "height": 0.24, "at": [at(0, H - 0.24, 1.2)]})
    # -- the carved frames (nalichniki) round each window outside: posts, the sill board, the painted head; the shutters
    #    open against the logs either side
    wf = [(x, D / 2 + 0.03, 0) for x in wins] + [(W / 2 + 0.03, z, Q) for z in (2.4, 0.9)]
    def beside(x, z, yaw, d, y):   # (d along the wall from a window's middle -- the wall's run is its local +x)
        return at(x + d * math.cos(yaw), y, z - d * math.sin(yaw), yaw)
    h.add("frames", {"type": "box", "width": 0.1, "length": 0.06, "height": 0.85, "at": [beside(x, z, y, s * 0.35, 0.95) for x, z, y in wf for s in (-1, 1)]})
    h.add("frame sills", {"type": "box", "width": 0.9, "length": 0.12, "height": 0.08, "at": [at(x, 0.9, z, y) for x, z, y in wf]})
    h.add("frame heads", {"type": "box", "width": 1.0, "length": 0.1, "height": 0.32, "at": [at(x, 1.76, z, y) for x, z, y in wf]})
    h.add("shutters", {"type": "box", "width": 0.3, "length": 0.04, "height": 0.72, "at": [beside(x, z, y, s * 0.57, 1.02) for x, z, y in wf for s in (-1, 1)]})
    # -- the roof: planks on a gable to the street, the ridge log (konek) running out over the gable; the stove's chimney
    rise = (W / 2) * math.tan(math.radians(42))
    h.add("roof", {"type": "roof", "form": "gable", "width": W, "length": D, "pitch": 42, "overhang": 0.45, "at": [at(0, H, 0)], "shell": 0.12})
    h.box("konek", -0.13, -D / 2 - 0.4, 0.13, D / 2 + 0.75, H + rise - 0.06, 0.26)
    # -- THE WARM ROOM. The great stove (pech) in the corner by the door, its mouth (chelo) to the street windows over the
    #    hearth ledge (shestok), the sleeper's place on top; the chimney up through the roof
    sx0, sx1, sz0, sz1 = xs + 0.05, 0.25, zk + 0.05, 0.75
    h.box("pech", sx0, sz0, sx1, sz1, F, 1.6)
    h.box("shestok", -1.15, sz1, -0.15, sz1 + 0.28, F, 0.62)
    h.box("chelo", -0.95, sz1, -0.35, sz1 + 0.03, F + 0.62, 0.48)
    h.add("stove fire", {"type": "marker", "role": "fire", "at": [at(-0.65, F + 0.62, sz1 + 0.14)], "data": {"r": 0.13, "h": 0.2}})
    h.box("chimney", -0.25, sz0 + 0.05, 0.2, sz0 + 0.5, F + 1.6, H + rise + 0.6 - (F + 1.6))
    h.item("furniture/pallet", (sx0 + sx1) / 2 - 0.4, F + 1.6, (sz0 + sz1) / 2, Q, 1, params={"l": 1.8, "w": 0.8})
    h.item("tableware/cooking-pot", -0.4, F + 0.62, sz1 + 0.14, 0, 1, solid=False)
    h.item("tools/oven-peel", sx1 + 0.2, F, sz1 - 0.1, 0, 1)
    # -- the polati: the sleeping shelf from the stove across to the east wall under the ceiling, on its beam
    h.box("polati", sx1, zk + 0.05, xi, 0.3, F + 1.72, 0.08)
    h.box("voronets", sx1, 0.3, xi, 0.42, F + 1.6, 0.2)
    h.item("furniture/pallet", 1.6, F + 1.8, -0.45, 0, 2, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", 2.3, F, zk + 0.36, 0, 1)
    h.item("furniture/cradle", 1.0, F, -0.55, 0, 1)
    # -- the babiy kut: the women's corner before the stove's mouth -- the dish cupboard, the churn, the spinning wheel
    h.item("furniture/cupboard", xs + 0.3, F, 2.9, Q, 1)
    h.item("tools/butter-churn", xs + 0.25, F, 2.15, 0, 1)
    h.item("furniture/spinning-wheel", -0.5, F, 2.75, -Q, 1)
    # -- the red corner (krasny ugol), diagonally across from the stove: the icon shelf and its lamp, the table under it,
    #    the fixed benches (lavki) along both walls, a loose bench across from them
    h.box("lavka front", -0.2, zi - 0.38, xi, zi, F, 0.33)
    h.box("lavka east", xi - 0.38, 0.45, xi, zi - 0.38, F, 0.33)
    h.box("bozhnitsa", xi - 0.4, zi - 0.4, xi, zi, F + 1.85, 0.05)
    h.add("icon", {"type": "box", "width": 0.26, "length": 0.03, "height": 0.34, "at": [at(xi - 0.14, F + 1.9, zi - 0.14, -Q / 2 + PI)]})
    h.item("tools/candlestick", xi - 0.3, F + 1.9, zi - 0.3, 0, 1, solid=False)
    h.item("furniture/kitchen-table", 2.1, F, 2.45, Q, 1)
    h.item("furniture/bench", 1.4, F, 2.45, Q, 1, markers=["seat"])
    for i, (x, z, f) in enumerate(((xi - 0.19, 2.1, PI), (xi - 0.19, 2.8, PI), (2.1, zi - 0.19, Q))):
        sit(h, f"lavka place {i + 1}", x, F + 0.45, z, f)
    # -- THE STORE (klet) behind: barrels, sacks, the quern, the chest of the household's cloth
    for i, x in enumerate((2.5, 1.7)): h.item("furniture/barrel", x, F, -zi + 0.4, 0, i + 1)
    for i, x in enumerate((0.85, 0.3)): h.item("tools/sack-standing", x, F, -zi + 0.32, 0, i + 1)
    h.item("tools/quern", 1.6, F, zk - 0.55, 0, 1)
    h.item("furniture/plank-chest", xi - 0.3, F, -2.1, -Q, 2)
    h.item("tools/tub", -0.6, F, -zi + 0.3, 0, 1)
    # -- THE SENI: the cold entry -- a bench with the water buckets, the yoke above, the woodpile, the ladder to the loft
    h.item("furniture/bench", -xi + 0.17, F, 0.2, Q, 2)
    h.item("tools/bucket", -xi + 0.17, F + 0.45, -0.2, 0, 1, solid=False)
    h.item("tools/bucket", -xi + 0.17, F + 0.45, 0.4, 0, 2, solid=False)
    h.box("firewood", -xi, -3.1, -xi + 0.4, -1.4, F, 1.1)
    h.item("tools/ladder", -2.25, F, -zi + 0.1, 0, 1)
    h.item("tools/broom", xs - 0.15, F, 2.4, 0, 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(-2.3, 0, D / 2 - T / 2)], "data": {"w": 0.9, "h": 1.9}})
    rules = [
        {"parts": "roof", "pattern": "timber/planks", "palette": "oak-grey", "surface": "roof"},
        {"parts": "roof", "pattern": "timber/weatherboard", "palette": "oak-grey"},
        {"parts": ["walls", "log ends", "seni wall", "store wall"], "pattern": "timber/logs", "palette": "oak-grey"},
        {"parts": ["floor", "door step", "polati", "lavka front", "lavka east", "bozhnitsa"], "pattern": "timber/boards", "palette": "pine"},
        {"parts": ["matitsa", "voronets", "konek"], "pattern": "timber/wood", "palette": "oak-grey"},
        {"parts": ["frames", "frame sills"], "pattern": "materials/paint", "palette": "plaster-white"},
        {"parts": ["frame heads", "icon"], "pattern": "painted/russian floral", "palette": "russian"},
        {"parts": "shutters", "pattern": "materials/paint", "palette": "onion-blue"},
        {"parts": ["pech", "shestok"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "chelo", "pattern": "stone/plaster", "palette": "ash"},
        {"parts": "chimney", "pattern": "stone/brick", "palette": "brick"},
        {"parts": "firewood", "pattern": "timber/logs", "palette": "birch"},
    ]
    return h, rules, dict(name="Izba", era="900-1900", region="Russia",
                          about="the Russian izba: a box of round logs notched at the corners, its gable to the street with three "
                                "windows in carved and painted frames between open shutters -- the cold entry (seni) down its side "
                                "with the water and the wood, the store behind; in the warm room the great whitewashed stove by the "
                                "door with its sleeping place on top, the polati shelf beside it, the women's corner before its "
                                "mouth, and diagonally across the red corner: the icon and its lamp over the table and the benches")


# =====================================================================================================================
def greek_house():
    W, D, T, H = 12.0, 14.0, 0.5, 3.0
    xi, zi = W / 2 - T, D / 2 - T                     # 5.5, 6.5 inside
    zb, zc, zf = -3.0, -1.2, 2.9                      # the back range's court wall, the pastas' columns, the front range's
    xa, xs, xh = -1.6, 0.0, 2.4                       # the front range: andron | passage | store | shop
    xk, xt = -2.0, 2.0                                # the back range: kitchen | oikos | thalamos
    h = House(items="items/")
    # -- the walls: mud brick on a stone socle, limewashed; to the street the house door, the shop's wide one, slits high
    #    up; a few small windows high in the back wall
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(-0.8, 1.2, 0, 2.4), front(3.95, 1.8, 0, 2.4), front(-3.55, 0.6, 1.9, 2.5), front(1.2, 0.3, 2.0, 2.5),
                                   back(0.0, 0.5, 2.0, 2.6), back(3.75, 0.5, 2.0, 2.6), west(-4.0, 0.4, 1.9, 2.5))},
          about="mud brick on a stone socle, limewashed: the house door and the shop's to the street, slits and small windows high up")
    # -- the court walls and the rooms' partitions, each room's door off the court (or the pastas)
    h.part_z(zb, -xi, xi, 0, H, doors=[(-2.8, 0.9), (0.0, 1.4), (2.8, 0.8)], name="back court wall")
    h.part_z(zf, -xi, xi, 0, H, doors=[(-3.5, 0.9), (-0.8, 1.4), (1.2, 0.8), (3.9, 0.9)], name="front court wall")
    h.part_x(xa, zf, zi, 0, H, name="andron wall")
    h.part_x(xs, zf, zi, 0, H, name="passage wall")
    h.part_x(xh, zf, zi, 0, H, name="shop wall")
    h.part_x(xk, -zi, zb, 0, H, doors=[(-4.2, 0.8)], name="kitchen wall")
    h.part_x(xt, -zi, zb, 0, H, name="thalamos wall")
    h.part_x(-3.9, -zi, -4.9, 0, H, doors=[(-5.7, 0.7)], name="bath wall")
    h.part_z(-4.9, -xi, -3.9, 0, H, name="bath wall 2")
    # -- the floors: the court paved, the andron's pebble mosaic, beaten and plastered earth elsewhere
    h.floors({"court": [(-xi, zc, xi, zf)], "andron floor": [(-xi, zf, xa, zi)],
              "floors": [(-xi, -zi, xi, zc), (xa, zf, xi, zi)]}, 0, 0.05)
    # -- the pastas: the portico along the back range, its columns and beam toward the court
    h.add("pastas columns", {"type": "column", "radius": 0.17, "height": H - 0.3, "sides": 12, "at": [at(x, 0, zc + 0.17) for x in (-4.2, -1.4, 1.4, 4.2)]})
    h.box("pastas beam", -xi, zc, xi, zc + 0.34, H - 0.3, 0.3)
    # -- the roofs: tiles on two lean-tos falling into the court -- the back range's over the pastas, the front range's
    #    (a shed rises to its local +x, code/js/arch/build.js roofLevels: turned Q its high side is the back, -Q the street)
    h.add("roof back", {"type": "roof", "form": "shed", "width": zc - (-D / 2), "length": W, "pitch": 14, "overhang": 0.35,
                        "at": [at(0, H, (zc - D / 2) / 2, Q)], "shell": 0.12})
    h.add("roof front", {"type": "roof", "form": "shed", "width": D / 2 - zf, "length": W, "pitch": 14, "overhang": 0.35,
                         "at": [at(0, H, (zf + D / 2) / 2, -Q)], "shell": 0.12})
    # -- THE COURT: the altar of Zeus Herkeios, the cistern's mouth with a hydria, a pot of herbs
    h.box("altar", 1.2, 0.5, 2.0, 1.3, 0.05, 0.9)
    h.add("cistern", {"type": "column", "radius": 0.36, "height": 0.75, "sides": 14, "at": [at(-3.6, 0.05, 0.9)]})
    h.item("tableware/hydria", -3.0, 0.05, 1.3, 1.57, 1, solid=False)
    h.item("tools/flowerpot", 4.9, 0.05, 2.4, 0, 1)
    # -- THE PASTAS: the loom where the women weave in the light, two chairs by the kitchen door
    h.item("furniture/floor-loom", 3.6, 0.05, -2.1, 0, 1)
    for i, x in enumerate((-4.7, -3.9)):
        h.item("furniture/klismos", x, 0.05, -2.3, 0, i + 1, markers=["seat"])
        sit(h, f"pastas place {i + 1}", x, 0.5, -2.3, -Q)
    # -- THE OIKOS: the hearth (eschara) in the middle, chairs either side, the chest against the back wall
    h.box("eschara", -0.45, -5.2, 0.45, -4.3, 0.05, 0.12)
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(0, 0.17, -4.75)], "data": {"r": 0.25, "h": 0.3}})
    h.item("furniture/klismos", -1.2, 0.05, -4.75, Q, 3, markers=["seat"])
    sit(h, "oikos place 1", -1.2, 0.5, -4.75, 0)
    h.item("furniture/klismos", 1.2, 0.05, -4.75, -Q, 4, markers=["seat"])
    sit(h, "oikos place 2", 1.2, 0.5, -4.75, PI)
    h.item("furniture/cassone", 0.0, 0.05, -zi + 0.36, 0, 1)
    h.item("tableware/amphora", -1.6, 0.05, -6.2, 0, 1, solid=False)
    # -- THE KITCHEN: the hearth against the oikos wall under its flue, the pot on it; the quern, the jars; the bath in the
    #    corner room
    h.box("kitchen hearth", -2.9, -zi, xk - 0.05, -5.4, 0.05, 0.5)
    h.add("kitchen fire", {"type": "marker", "role": "fire", "at": [at(-2.5, 0.55, -5.95)], "data": {"r": 0.18, "h": 0.25}})
    h.box("flue", -2.75, -zi, -2.25, -6.0, 0.55, H + 1.95 - 0.55)
    h.item("tableware/cooking-pot", -2.45, 0.55, -5.75, 0, 1, solid=False)
    h.item("tools/quern", -3.55, 0.05, -4.25, 0, 1)
    for i, z in enumerate((-4.5, -4.0, -3.5)): h.item("tools/transport-amphora", -xi + 0.22, 0.05, z, 0, i + 1)
    h.box("bath", -5.35, -6.4, -4.25, -5.55, 0.05, 0.5)
    h.item("tableware/hydria", -4.5, 0.05, -5.15, 0, 2, solid=False)
    # -- THE THALAMOS: the couch, the chest
    h.item("furniture/roman-couch", xi - 0.6, 0.05, -5.15, -Q, 1)
    h.item("furniture/plank-chest", 3.1, 0.05, -zi + 0.32, 0, 1)
    # -- THE ANDRON: the men's dining room on its mosaic, the door off-centre so the couches fit round the walls, a
    #    table before each couch
    h.item("furniture/roman-couch", -xi + 0.6, 0.05, 4.35, Q, 2)
    h.item("furniture/roman-couch", -3.9, 0.05, zi - 0.6, PI, 3)
    h.item("furniture/roman-couch", xa - 0.6, 0.05, 4.2, -Q, 4)
    for i, (x, z) in enumerate(((-4.05, 4.3), (-3.75, 5.0), (-3.1, 4.15))):
        h.item("furniture/roman-table", x, 0.05, z, 0, i + 1, params={"r": 0.3})
    h.item("tableware/krater", -3.55, 0.05, 3.3, 0, 1, solid=False)
    # -- THE STORE: the great jars, the transport jars
    for i, x in enumerate((0.6, 1.75)): h.item("tools/pithos", x, 0.05, zi - 0.55, 0, i + 1)
    for i, z in enumerate((4.3, 4.75)): h.item("tools/transport-amphora", xs + 0.25, 0.05, z, 0, i + 4)
    # -- THE SHOP: open to the street, its counter across behind the door, wine jars on it and against the wall
    h.box("counter", 3.0, 4.6, 4.9, 5.0, 0.05, 0.95)
    for i, x in enumerate((3.4, 4.4)): h.item("tableware/amphora", x, 1.0, 4.8, 0, i + 2, solid=False)
    for i, z in enumerate((3.4, 3.8)): h.item("tools/transport-amphora", xi - 0.22, 0.05, z, 0, i + 7)
    h.item("furniture/stool", 4.0, 0.05, 4.0, 0, 1, params={"h": 0.44}, markers=["seat"])
    sit(h, "shopkeeper", 4.0, 0.49, 4.0, -Q)
    h.add("door", {"type": "marker", "role": "door", "at": [at(-0.8, 0, D / 2 - T / 2)], "data": {"w": 1.2, "h": 2.4}})
    andron = (-xi, zf, xa, zi)
    rules = [
        {"parts": ["roof back", "roof front"], "pattern": "roofs/coppi", "palette": "terracotta", "surface": "roof"},
        {"parts": ["roof back", "roof front"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "walls", "pattern": "stone/rubble", "palette": "limestone", "below": 0.6},
        {"parts": "walls", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "andron floor", "surface": "floor", "at": [(andron[0] + andron[2]) / 2, (andron[1] + andron[3]) / 2], "pattern": "mosaic/emblem centaurs", "scale": 1.0,
         "_about": "the pebble mosaic's picture in the middle of the andron"},
        {"parts": "andron floor", "pattern": "mosaic/bw wave"},
        {"parts": "court", "pattern": "floors/flagstones", "palette": "limestone"},
        {"parts": "floors", "pattern": "stone/plaster", "palette": "earth"},
        {"parts": ["altar", "cistern", "pastas columns", "pastas beam"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["kitchen hearth", "flue", "eschara", "bath"], "pattern": "stone/plaster", "palette": "terracotta"},
        {"parts": "counter", "pattern": "stone/plaster", "palette": "plaster-ochre"},
        {"parts": ["back court wall", "front court wall", "andron wall", "passage wall", "shop wall", "kitchen wall", "thalamos wall", "bath wall", "bath wall 2"],
         "pattern": "stone/plaster", "palette": "plaster-white"},
    ]
    return h, rules, dict(name="Greek house", era="-600--100", region="Greece",
                          about="the Greek town house as at Olynthos: plain limewashed walls to the street round a paved court with "
                                "the household's altar and the cistern -- the men's dining room (andron) on its pebble mosaic with "
                                "three couches, the passage in, the store of great jars and the shop on the street; the columned "
                                "pastas where the loom stands, the living room (oikos) round its hearth, the kitchen with its flue "
                                "and the bath, the bedroom; tiled roofs falling into the court")


# =====================================================================================================================
def egyptian_house():
    W, D, T, H = 8.0, 10.0, 0.5, 3.2
    xi, zi = W / 2 - T, D / 2 - T                     # 3.5, 4.5 inside
    R = H + 0.3                                       # the roof's top, walked on
    z1, z2 = 2.1, -1.4                                # the first room | the main room | the back rooms
    xb = -0.4                                         # the bedroom | the kitchen
    h = House(items="items/")
    # -- the walls: mud brick, plastered and whitewashed; the door to the lane, small windows high up
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(0.0, 1.0, 0, 2.1), front(-2.5, 0.5, 2.3, 2.8), front(2.5, 0.5, 2.3, 2.8),
                                   west(0.4, 0.5, 2.4, 2.9), east(0.4, 0.5, 2.4, 2.9), west(-3.0, 0.5, 2.3, 2.8))},
          about="mud brick, plastered and whitewashed: the door to the lane, small windows high under the roof")
    h.part_z(z1, -xi, xi, 0, H, doors=[(-2.0, 0.9)], name="first wall")
    h.part_z(z2, -xi, xi, 0, H, doors=[(-2.0, 0.8), (0.15, 0.8)], name="back wall")
    h.part_x(xb, -zi, z2, 0, H, name="kitchen wall")
    h.floors({"floors": [(-xi, -zi, xi, zi)]}, 0, 0.05)
    # -- the roof: palm trunks and matting under packed mud, a flat top walked on -- over all but the kitchen, which is
    #    open to the sky; the parapet round it; a reed shelter where the family sleeps in summer
    h.floors({"roof": [(-W / 2, z2 - 0.06, W / 2, D / 2), (-W / 2, -D / 2, xb + 0.06, z2 - 0.06)]}, H, 0.3)
    h.add("parapet", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": 0.15, "height": 0.6, "openings": [], "at": [at(0, R, 0)], "glass": False})
    # (the stair arrives from the kitchen beside the main roof, at its south-east corner: a low wall along the roof's
    #  open edges but there, the stair's landing on the wall's top)
    h.box("roof edge", xb + 0.06, z2 - 0.06, 2.95, z2 + 0.09, R, 0.6)
    h.box("roof edge 2", xb - 0.09, -D / 2 + 0.15, xb + 0.06, z2 - 0.06, R, 0.6)
    h.box("landing", 3.38, -2.25, W / 2 - 0.15, z2 - 0.06, H, 0.3)
    h.add("shelter posts", {"type": "column", "radius": 0.08, "height": 1.9, "sides": 6, "at": [at(x, R, z) for x in (-3.0, -0.5) for z in (0.4, 3.4)]})
    h.box("shelter roof", -3.25, 0.15, -0.25, 3.65, R + 1.9, 0.1)
    h.box("sleeping mat", -2.75, 1.0, -0.75, 2.0, R, 0.04)
    # -- THE FIRST ROOM, off the lane: the household's shrine on its brick platform (the lit clos) with its stela and the
    #    offering bowl, a stool and the basket by the door
    h.box("lit clos", 1.7, 3.0, xi, zi, 0.05, 0.8)
    h.box("lit clos steps", 2.25, 2.6, 2.85, 3.0, 0.05, 0.4)
    h.box("stela", 2.4, zi - 0.1, 3.1, zi, 0.85, 0.9)
    h.item("tableware/bowl", 2.75, 0.85, 4.0, 0, 1, solid=False)
    h.item("furniture/stool", -2.9, 0.05, 3.9, 0, 1, params={"h": 0.4}, markers=["seat"])
    sit(h, "first room place", -2.9, 0.45, 3.9, -Q)
    h.item("tools/basket", -1.0, 0.05, 4.1, 0, 1)
    # -- THE MAIN ROOM: the palm column under the roof's beam, the brick divan (mastaba) along the east wall, the false
    #    door of the ancestors in the west wall, a low table and stools; the jars
    h.add("column", {"type": "column", "radius": 0.18, "height": H - 0.25, "sides": 12, "at": [at(0, 0.25, 0.35)]})
    h.add("column base", {"type": "column", "radius": 0.3, "height": 0.2, "sides": 12, "at": [at(0, 0.05, 0.35)]})
    h.box("beam", -xi, 0.2, xi, 0.5, H - 0.25, 0.25)
    h.box("mastaba", xi - 0.85, -1.0, xi, 1.8, 0.05, 0.4)
    h.box("cushions", xi - 0.8, -0.9, xi - 0.05, 1.7, 0.45, 0.08)
    for i, z in enumerate((-0.4, 0.4, 1.2)): sit(h, f"mastaba place {i + 1}", xi - 0.42, 0.53, z, PI)
    h.box("false door", -xi, -0.2, -xi + 0.12, 0.9, 0.3, 1.7)
    h.item("furniture/low-table", 1.7, 0.05, 0.4, 0, 1, params={"r": 0.38, "h": 0.5})
    h.item("furniture/stool", 1.0, 0.05, 0.4, Q, 2, params={"h": 0.38}, markers=["seat"])
    sit(h, "stool place", 1.0, 0.43, 0.4, 0)
    for i, (x, z) in enumerate(((-3.15, 1.65), (-3.15, -1.0))): h.item("tools/storage-jar", x, 0.05, z, 0, i + 1)
    # -- THE BEDROOM: two beds, the chest
    h.item("furniture/egyptian-bed", -2.45, 0.05, -zi + 0.53, 0, 1)
    h.item("furniture/egyptian-bed", -xi + 0.53, 0.05, -2.4, Q, 2)
    h.item("furniture/strongbox", -1.05, 0.05, -zi + 0.3, 0, 1)
    # -- THE KITCHEN, open to the sky under a reed shade at the back: the bread oven, the hearth and its pot, the quern,
    #    the water jar; the stair up to the roof along its front wall, from beside its door
    h.add("oven", {"type": "column", "radius": 0.45, "height": 1.0, "sides": 14, "at": [at(2.9, 0.05, -3.9)]})
    h.box("hearth", 1.6, -zi, 2.3, -3.9, 0.05, 0.25)
    h.add("kitchen fire", {"type": "marker", "role": "fire", "at": [at(1.95, 0.3, -4.2)], "data": {"r": 0.18, "h": 0.25}})
    h.item("tableware/cooking-pot", 1.95, 0.3, -4.2, 0, 1, solid=False)
    h.item("tools/quern", 1.0, 0.05, -3.1, 0, 2)
    h.item("tools/storage-jar", 3.15, 0.05, -2.95, 0, 3)
    h.box("reed shade", xb, -zi, xi, -3.3, H, 0.08)
    h.add("stair", {"type": "flight", "run": 0.22, "rise": 0.29, "width": 0.75, "base": 0.05, "top": R, "landing": 0, "steep": True,
                    "at": [at(0.75, 0, z2 - 0.1, 0)]})
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, 0, D / 2 - T / 2)], "data": {"w": 1.0, "h": 2.1}})
    rules = [
        {"parts": ["walls", "parapet", "roof edge", "roof edge 2", "landing"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "roof", "surface": "floor", "pattern": "stone/plaster", "palette": "mud"},
        {"parts": "roof", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["first wall", "back wall", "kitchen wall", "lit clos", "lit clos steps", "mastaba", "stair"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "floors", "pattern": "stone/plaster", "palette": "earth"},
        {"parts": ["stela", "false door"], "pattern": "hieroglyphs/painted columns", "palette": "sandstone"},
        {"parts": ["column", "beam"], "pattern": "stone/plaster", "palette": "plaster-red"},
        {"parts": "column base", "pattern": "stone/ashlar", "palette": "limestone"},
        {"parts": ["oven", "hearth"], "pattern": "stone/plaster", "palette": "mud"},
        {"parts": ["shelter roof", "reed shade", "sleeping mat"], "pattern": "roofs/thatch", "palette": "straw"},
        {"parts": "shelter posts", "pattern": "timber/bark", "palette": "chestnut"},
        {"parts": "cushions", "pattern": "materials/paint", "palette": "linen"},
    ]
    return h, rules, dict(name="Egyptian house", era="-2000--500", region="Egypt",
                          about="the mud-brick house of Egypt, as the workmen's at Deir el-Medina: rooms one behind the other -- "
                                "the first with the household shrine on its brick platform, the main room under its palm column "
                                "with the brick divan and the ancestors' false door, the bedroom and the kitchen open to the sky "
                                "behind (bread oven, hearth, quern), a stair up from it to the flat roof with its parapet and the "
                                "reed shelter where the family slept in summer")


# =====================================================================================================================
def maya_house():
    W, D, T, H, C = 7.2, 4.2, 0.18, 2.3, 1.3          # (C: the rounded ends' chamfer)
    F = 0.45                                          # the platform's top: the floor
    xi, zi = W / 2 - T, D / 2 - T                     # 3.42, 1.92 inside
    h = House(items="items/")
    h.box("platform", -4.3, -2.8, 4.3, 2.8, 0, F)
    h.box("front step", -0.6, 2.8, 0.6, 3.2, 0, 0.22)
    h.box("back step", -0.6, -3.2, 0.6, -2.8, 0, 0.22)
    # -- the walls: poles daubed with mud and limewashed on a footing of stones, the ends rounded; a door in the middle
    #    of each long side, facing each other for the breeze (a chamfered plan's faces, as built: 2 the front, 6 the back,
    #    0 and 4 the rounded ends' flats)
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D], "chamfer": C}, "thickness": T, "height": H, "openings": [], "at": [at(0, F, 0)], "glass": False,
                    "faces": {"2": [opening(0.0, 0.9, 0, 1.8)], "6": [opening(0.0, 0.9, 0, 1.8)]}},
          about="poles daubed with mud and limewashed on a stone footing, the ends rounded: a door in each long side")
    h.add("roof", {"type": "roof", "form": "hip", "width": D, "length": W, "pitch": 62, "overhang": 0.35, "at": [at(0, F + H, 0, Q)], "chamfer": C, "shell": 0.3})
    h.add("tie beams", {"type": "box", "width": 0.12, "length": 2 * zi, "height": 0.12, "at": [at(x, F + H - 0.15, 0) for x in (-1.2, 0.0, 1.35)]})
    # -- THE KITCHEN END (west): the three hearth stones with the griddle (comal) on them, the fire between; the grinding
    #    stone (metate), the water jar, baskets of maize; low stools round the fire; the maize loft (tapanco) overhead
    hx = -2.2
    h.add("hearth stones", {"type": "box", "width": 0.22, "length": 0.22, "height": 0.2,
                            "at": [at(hx + 0.24 * math.cos(a), F, 0.24 * math.sin(a)) for a in (0.3, 0.3 + 2 * PI / 3, 0.3 + 4 * PI / 3)]})
    h.add("comal", {"type": "column", "radius": 0.3, "height": 0.02, "sides": 16, "at": [at(hx, F + 0.2, 0)]})
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(hx, F, 0)], "data": {"r": 0.18, "h": 0.18}})
    h.item("tableware/cooking-pot", hx + 0.55, F, -0.55, 0, 1, solid=False)
    for i, (x, z, f) in enumerate(((hx + 0.75, 0.15, PI), (hx - 0.1, 0.8, -Q), (hx - 0.1, -0.8, Q))):
        h.item("furniture/stool", x, F, z, 0, i + 1, params={"h": 0.25}, markers=["seat"])
        sit(h, f"fire place {i + 1}", x, F + 0.25, z, f)
    h.item("tools/quern", -1.1, F, -1.45, 0, 1)
    h.item("tools/storage-jar", -1.15, F, 1.5, 0, 1)
    for i, (x, z) in enumerate(((-2.95, 0.9), (-2.95, -0.7))): h.item("tools/basket", x, F, z, 0, i + 1)
    h.box("tapanco", -xi + 0.3, -1.5, -1.25, 1.5, F + 2.0, 0.06)
    for i, z in enumerate((-0.8, 0.0, 0.8)): h.item("tools/sheaf", -2.3, F + 2.06, z, Q, i + 1, solid=False)
    # -- THE SLEEPING END (east): the hammocks slung across the house from wall to wall, the house altar at the end -- its
    #    cross and candle and flowers on a low table -- and a chest
    for i, x in enumerate((1.2, 2.0)): h.item("furniture/hammock", x, F, 0, Q, i + 1, params={"span": 2.9})
    h.item("furniture/low-table", 2.85, F, 0, 0, 1, params={"r": 0.35, "h": 0.6})
    h.add("altar cross", {"type": "box", "width": 0.04, "length": 0.04, "height": 0.45, "at": [at(3.05, F + 0.6, 0)]})
    h.add("altar crossbar", {"type": "box", "width": 0.04, "length": 0.24, "height": 0.04, "at": [at(3.05, F + 0.92, 0)]})
    h.item("tools/candlestick", 2.75, F + 0.6, 0.15, 0, 1, solid=False)
    h.item("tools/flowerpot", 2.75, F + 0.6, -0.17, 0, 1, solid=False)
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, F, D / 2 - T / 2)], "data": {"w": 0.9, "h": 1.8}})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch"},
        {"parts": "walls", "pattern": "stone/rubble", "palette": "maya", "below": 0.4},
        {"parts": "walls", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "platform", "surface": "floor", "within": [-xi + 0.55, -zi, xi - 0.55, zi], "pattern": "stone/plaster", "palette": "earth", "_about": "the floor within: beaten earth"},
        {"parts": ["platform", "front step", "back step"], "pattern": "stone/rubble", "palette": "maya"},
        {"parts": "hearth stones", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "comal", "pattern": "stone/plaster", "palette": "fired-clay"},
        {"parts": ["tie beams", "tapanco", "altar cross", "altar crossbar"], "pattern": "timber/bark", "palette": "chestnut"},
    ]
    return h, rules, dict(name="Maya house", era="-1000-1900", region="Yucatan, Guatemala",
                          about="the Maya na: one long room with rounded ends on a platform of stones, poles daubed with mud and "
                                "limewashed, a door in each long side facing the other, a tall steep palm thatch -- the kitchen end "
                                "round the three hearth stones with the griddle on them, the grinding stone, the water jar and the "
                                "maize in the loft overhead; the hammocks slung across the sleeping end and the house altar")


# =====================================================================================================================
def viking_longhouse():
    W, D, T, H, C = 20.0, 6.0, 1.0, 1.5, 1.2
    xi, zi = W / 2 - T, D / 2 - T                     # 9, 2 inside
    xb, xs = -4.5, 6.0                                # the byre | the hall | the store
    P = 0.4                                           # the side platforms' top
    h = House(items="items/")
    # -- the walls: turf on a stone footing, a metre thick, panelled inside; the door in the long side between the byre and
    #    the hall (a chamfered plan's faces as built: 2 the front); the gable roof of turf on two rows of posts
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D], "chamfer": C}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": {"2": [opening(-4.0, 1.1, 0, 1.4)]}},
          about="turf on a stone footing, panelled inside: the door in the long side between the byre and the hall")
    h.add("roof", {"type": "roof", "form": "gable", "width": D + 0.6, "length": W + 0.6, "pitch": 45, "overhang": 0.2, "at": [at(0, H, 0, Q)], "shell": 0.4})
    h.add("posts", {"type": "column", "radius": 0.15, "height": 3.35, "sides": 6, "at": [at(x, 0, z) for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5) for z in (-1.3, 1.3)]})
    # (the space within, so the finishes know the walls' inner faces from their outer: the panelling inside)
    h.add("hall interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * zi], "chamfer": C - 0.5}, "height": 3.0, "at": [at(0, 0, 0)]})
    h.floors({"floor": [(-xi, -zi, xi, zi)]}, 0, 0.04)
    h.part_x(xb, -zi, zi, 0, 2.4, doors=[(0.0, 1.0)], name="byre screen")
    h.part_x(xs, -zi, zi, 0, 2.4, doors=[(0.0, 0.9)], name="store screen")
    # -- THE HALL: the long fire down its middle in a kerb of stones, the cauldron on its chain from a tie beam over it; the raised
    #    platforms (set) along both walls where the household sat by day and slept by night -- bedding, chests, the high
    #    seat between its carved pillars on the back one; the front one stops short of the door
    h.box("long fire", -2.0, -0.45, 2.0, 0.45, 0.04, 0.12)
    for i, x in enumerate((-1.0, 1.4)):
        h.add(f"fire {i + 1}", {"type": "marker", "role": "fire", "at": [at(x, 0.16, 0)], "data": {"r": 0.35, "h": 0.4}})
    h.box("tie beam", 1.4, -1.45, 1.6, 1.45, 3.1, 0.2)
    h.box("pot chain", 1.48, -0.02, 1.52, 0.02, 1.05, 2.05)
    h.item("tableware/cauldron", 1.5, 0.55, 0, 0, 1, solid=False)
    h.box("platform back", xb + 0.1, -zi, xs - 0.1, -1.05, 0.04, P - 0.04)
    h.box("platform front", -3.2, 1.05, xs - 0.1, zi, 0.04, P - 0.04)
    for i, (x, z) in enumerate(((-3.0, -1.55), (3.0, -1.55), (3.0, 1.55))):
        h.item("furniture/pallet", x, P, z, 0, i + 1, params={"l": 1.9, "w": 0.8})
    h.add("high seat pillars", {"type": "column", "radius": 0.09, "height": 1.7, "sides": 8, "at": [at(x, P, -1.12) for x in (-0.55, 0.55)]})
    h.box("high seat", -0.45, -1.95, 0.45, -1.15, P, 0.06)
    for i, (x, z, f) in enumerate(((0.0, -1.5, -Q), (-0.9, 1.4, Q), (0.4, 1.4, Q), (1.7, -1.4, -Q), (-1.6, -1.4, -Q))):
        sit(h, f"hall place {i + 1}", x, P + (0.06 if i == 0 else 0), z, f)
    h.item("furniture/plank-chest", 5.25, P, 1.55, PI, 1)
    h.item("furniture/plank-chest", 5.25, P, -1.55, 0, 2)
    # -- THE BYRE: the cattle's stalls either side of the dung channel, straw in them
    h.add("stall boards", {"type": "box", "width": 0.06, "length": 1.0, "height": 1.2, "at": [at(x, 0, s * 1.5) for x in (-7.9, -6.7, -5.5) for s in (-1, 1)]})
    h.box("dung channel", -xi + 1.0, -0.18, xb - 0.1, 0.18, 0.04, 0.02)
    for i, z in enumerate((-1.6, 1.6)): h.item("tools/straw-bale", -6.1, 0.04, z, 0, i + 1)
    # -- THE STORE at the east end: barrels of ale and whey, sacks of grain, the quern
    for i, z in enumerate((-1.3, 1.3)): h.item("furniture/barrel", 6.6, 0.04, z, 0, i + 1)
    for i, z in enumerate((-0.25, 0.45)): h.item("tools/sack-standing", 7.9, 0.04, z, 0, i + 1)
    h.item("tools/quern", 7.3, 0.04, -0.75, 0, 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(-4.0, 0, D / 2 - T / 2)], "data": {"w": 1.1, "h": 1.4}})
    rules = [
        {"parts": "posts", "pattern": "ornament/viking", "palette": "oak", "scale": 0.6, "_about": "carved posts"},
        {"parts": "high seat pillars", "pattern": "ornament/viking", "palette": "oak", "scale": 0.4},
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "green", "surface": "roof"},
        {"parts": "roof", "side": "in", "pattern": "timber/bark", "palette": "oak-grey", "_about": "the rafters under the turf"},
        {"parts": "walls", "surface": "wall", "side": "in", "pattern": "timber/planks", "palette": "oak-grey", "_about": "the panelling inside"},
        {"parts": "walls", "pattern": "stone/rubble", "palette": "stone"},
        {"parts": ["tie beam", "platform back", "platform front", "high seat", "byre screen", "store screen", "stall boards"], "pattern": "timber/planks", "palette": "oak-grey"},
        {"parts": ["long fire", "dung channel"], "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "floor", "pattern": "stone/plaster", "palette": "earth"},
        {"parts": "pot chain", "pattern": "materials/paint", "palette": "iron"},
    ]
    return h, rules, dict(name="Norse longhouse", era="800-1100", region="Scandinavia, Iceland",
                          about="the Norse longhouse: thick walls of turf on stone, panelled inside, a turf roof on two rows of "
                                "carved posts -- the hall with the long fire down its middle and the cauldron over it, the raised "
                                "platforms along both walls where the household sat and slept, the high seat between its pillars; "
                                "the byre at the west end with the cattle's stalls, the store at the east")


# =====================================================================================================================
def blackhouse():
    W, D, T, H, C = 14.0, 6.5, 1.5, 1.8, 1.8
    xi, zi = W / 2 - T, D / 2 - T                     # 5.5, 1.75 inside
    xb, xc = -1.7, 2.6                                # the byre | the kitchen | the closet
    h = House(items="items/")
    # -- the walls: dry stone two metres thick, rounded at the corners, earth-cored; one door for people and beasts
    #    (a chamfered plan's faces as built: 2 the front, its `at` from its middle running +x), a small window
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D], "chamfer": C}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": {"2": [opening(-1.0, 0.9, 0, 1.6), opening(0.0, 0.4, 1.0, 1.5), opening(3.8, 0.4, 1.0, 1.5)]}},
          about="dry stone two metres thick, rounded at the corners: the one door, two small windows")
    h.add("roof", {"type": "roof", "form": "hip", "width": 3.8, "length": 11.2, "pitch": 40, "overhang": 0.3, "at": [at(0, H, 0, Q)], "shell": 0.35})
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * zi], "chamfer": 0.6}, "height": 2.6, "at": [at(0, 0, 0)]})
    h.floors({"floor": [(-xi, -zi, xi, zi)]}, 0, 0.04)
    # (the screens as boards with a gap for a way through: the walls are too low under the thatch for a door's frame)
    h.box("byre screen", xb - 0.04, -zi, xb + 0.04, -0.55, 0, H)
    h.box("byre screen 2", xb - 0.04, 0.55, xb + 0.04, zi, 0, H)
    h.box("closet wall", xc - 0.04, -zi, xc + 0.04, -0.95, 0, H)
    h.box("closet wall 2", xc - 0.04, -0.05, xc + 0.04, zi, 0, H)
    # -- THE KITCHEN: the peat fire on the floor in its ring of stones, no chimney -- the smoke finds its way out through
    #    the thatch --, the pot on it; the box bed against the back wall, the cupboard, the settle by the fire with its
    #    back to the door's draught, the spinning wheel, a stool, the churn
    fx = 0.9
    h.box("hearth stones", fx - 0.45, -0.45, fx + 0.45, 0.45, 0.04, 0.08)
    h.add("peat fire", {"type": "marker", "role": "fire", "at": [at(fx, 0.12, 0)], "data": {"r": 0.3, "h": 0.3}})
    h.item("tableware/cooking-pot", fx + 0.2, 0.12, 0.15, 0, 1, solid=False)
    h.item("furniture/box-bed", -0.6, 0.04, -zi + 0.69, 0, 1, params={"H": 1.7})
    h.item("furniture/cupboard", 1.9, 0.04, -zi + 0.25, 0, 1)
    h.item("furniture/settle", 1.2, 0.04, zi - 0.26, PI, 1)
    h.item("furniture/spinning-wheel", 1.9, 0.04, 1.05, 0, 1)
    h.item("furniture/joint-stool", fx + 0.95, 0.04, -0.15, Q, 1, markers=["seat"])
    sit(h, "stool place", fx + 0.95, 0.56, -0.15, -Q)
    h.item("tools/butter-churn", 3.1, 0.04, 1.4, 0, 1)
    # -- THE CLOSET at the east end: the second box bed, the kist
    h.item("furniture/box-bed", 3.65, 0.04, -zi + 0.69, 0, 2, params={"H": 1.7})
    h.item("furniture/plank-chest", 4.0, 0.04, zi - 0.3, PI, 1)
    # -- THE BYRE: the cattle's stalls along the back wall, the dung channel to the end, straw; the peat stack by the
    #    screen, dry under the same roof
    h.add("stall boards", {"type": "box", "width": 0.06, "length": 0.85, "height": 1.1, "at": [at(x, 0, -zi + 0.43) for x in (-4.6, -3.4)]})
    h.box("dung channel", -4.9, 0.25, xb - 0.15, 0.55, 0.04, 0.02)
    for i, x in enumerate((-4.0, -2.8)): h.item("tools/straw-bale", x, 0.04, -zi + 0.3, 0, i + 1)
    h.box("peat stack", -2.6, 0.95, xb - 0.1, zi, 0.04, 1.0)
    h.add("door", {"type": "marker", "role": "door", "at": [at(-1.0, 0, D / 2 - T / 2)], "data": {"w": 0.9, "h": 1.6}})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch-grey", "surface": "roof"},
        {"parts": "walls", "surface": "floor", "above": 1.5, "pattern": "materials/grass", "palette": "lawn", "_about": "turf on the wall heads, the thatch's foot sits in it"},
        {"parts": "walls", "pattern": "stone/rubble", "palette": "stone"},
        {"parts": "floor", "pattern": "stone/plaster", "palette": "earth"},
        {"parts": ["byre screen", "byre screen 2", "closet wall", "closet wall 2", "stall boards"], "pattern": "timber/planks", "palette": "oak-grey"},
        {"parts": ["hearth stones", "dung channel"], "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "peat stack", "pattern": "stone/sand", "palette": "earth"},
    ]
    return h, rules, dict(name="Blackhouse", era="1700-1900", region="the Hebrides, the Highlands",
                          about="the blackhouse: walls of dry stone two metres thick, rounded at the corners, the thatch sitting "
                                "on their inner edge -- one door for people and cattle: the byre at one end with its stalls, the "
                                "dung channel and the peat stack, the kitchen round the peat fire on the floor with no chimney, "
                                "the box bed, the settle and the spinning wheel, the closet with the second box bed and the churn at the other")


# =====================================================================================================================
def iroquois_longhouse():
    L, D, H, TOP = 18.0, 6.0, 1.6, 4.6
    xi, zi = L / 2 - 0.06, D / 2 - 0.12               # inside the bark
    xv = L / 2 - 1.7                                  # the vestibules' screens
    A, P, S = 0.9, 0.45, 1.55                         # the aisle's half width, the bunks' top, the shelf's
    bays = [-xv + (2 * i + 1) * xv / 4 for i in range(4)]   # four compartments a side, a fire to each pair across the aisle
    h = House(items="items/")
    # -- the frame: bent poles sheathed in elm bark, a barrel down the length, a door at each end
    h.add("side walls", {"type": "box", "width": L, "length": 0.12, "height": H, "at": [at(0, 0, D / 2 - 0.06), at(0, 0, -D / 2 + 0.06)]})
    h.add("ends", {"type": "wall", "width": D, "height": H, "thickness": 0.12, "openings": [opening(D / 2, 1.0, 0, 1.5)],
                   "at": [at(-L / 2, 0, 0, -Q), at(L / 2, 0, 0, Q)]})
    # (the vault a thin arc swept down the length -- round outside, as bent poles are, where a `barrel` is a masonry
    #  block with the arch cut from it -- and each end closed over its wall by a half-disc `screen`)
    R, N = D / 2, 10
    arc = lambda r: [[round(r * math.cos(PI * k / N), 4), round(H + r * math.sin(PI * k / N), 4)] for k in range(N + 1)]
    h.add("vault", {"type": "sweep", "path": [[-L / 2, 0], [L / 2, 0]], "step": L / 2, "profile": arc(R) + arc(R - 0.1)[::-1], "kind": "roof"})
    h.add("gables", {"type": "screen", "outline": arc(R), "t": 0.1, "at": [at(-L / 2, 0, 0, -Q), at(L / 2, 0, 0, Q)]})
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * zi]}, "height": TOP - 0.3, "at": [at(0, 0, 0)]})
    h.floors({"floor": [(-xi, -zi, xi, zi)]}, 0, 0.04)
    for s_, end in ((-1, "west"), (1, "east")):
        h.box(f"{end} screen", s_ * xv - 0.03, -zi, s_ * xv + 0.03, -0.6, 0, 2.2)
        h.box(f"{end} screen 2", s_ * xv - 0.03, 0.6, s_ * xv + 0.03, zi, 0, 2.2)
    # -- THE FAMILIES' COMPARTMENTS: the bunk platform along each wall, a bark screen between one family's and the next, the
    #    shelf over it for the baskets and the braided corn; a fire in the aisle for each pair facing across it, the pot
    for side, sz in (("north", -1), ("south", 1)):
        z0, z1 = (A, zi) if sz > 0 else (-zi, -A)
        h.box(f"bunks {side}", -xv + 0.05, z0, xv - 0.05, z1, 0.04, P - 0.04)
        h.box(f"shelf {side}", -xv + 0.05, (1.9 if sz > 0 else -zi), xv - 0.05, (zi if sz > 0 else -1.9), S, 0.06)
        h.add(f"stalls {side}", {"type": "box", "width": 0.05, "length": z1 - A, "height": S - P, "at": [at(x, P, sz * (A + z1 * sz) / 2) for x in (-xv / 2, 0, xv / 2)]})
        for i, x in enumerate(bays):
            h.item("furniture/pallet", x, P, sz * 2.0, 0, i + 1 + (4 if sz > 0 else 0), params={"l": 1.9, "w": 0.9})
            sit(h, f"place {side} {i + 1}", x + 0.75, P, sz * (A + 0.3), PI if sz > 0 else 0)     # (facing the aisle and the fire)
            h.item("tools/basket", x - 0.5, S + 0.06, sz * 2.4, 0, i + 1)
            h.item("food/corn", x + 0.4, S + 0.06, sz * 2.4, Q, i + 1, solid=False)
    for i, x in enumerate(bays):
        h.add(f"fire {i + 1}", {"type": "marker", "role": "fire", "at": [at(x, 0.04, 0)], "data": {"r": 0.25, "h": 0.5}})
        h.box(f"fire ring {i + 1}", x - 0.35, -0.35, x + 0.35, 0.35, 0.04, 0.06)
        h.item("tableware/cooking-pot", x + 0.15, 0.1, 0.1, 0, i + 1, solid=False)
    # -- THE VESTIBULES at the ends: the store -- sheaves, baskets of corn, the firewood --, the bow by the door
    for s_, end in ((-1, "west"), (1, "east")):
        h.item("tools/sheaf", s_ * (xv + 0.85), 0.04, -2.3, 0, 1 if s_ < 0 else 2)
        h.item("tools/sheaf", s_ * (xv + 0.85), 0.04, -1.9, 0, 3 if s_ < 0 else 4)
        h.item("tools/basket", s_ * (xv + 0.95), 0.04, 2.3, 0, 7 if s_ < 0 else 8)
        h.item("tools/basket", s_ * (xv + 1.4), 0.04, 2.45, 0, 9 if s_ < 0 else 10)
        h.box(f"firewood {end}", s_ * (xv + 0.25) - 0.2, 1.4, s_ * (xv + 0.25) + 0.2, 2.6, 0.04, 0.7)
    h.add("doors", {"type": "marker", "role": "door", "at": [at(-L / 2, 0, 0, -Q), at(L / 2, 0, 0, Q)], "data": {"w": 1.0, "h": 1.5}})
    rules = [
        {"parts": ["vault", "gables", "side walls", "ends"], "side": "in", "pattern": "timber/bark", "palette": "pine", "_about": "the poles and the bark's inner face"},
        {"parts": ["vault", "gables", "side walls", "ends"], "pattern": "timber/boards", "palette": "birch", "_about": "the elm bark sheets"},
        {"parts": "floor", "pattern": "stone/plaster", "palette": "earth"},
        {"parts": ["bunks north", "bunks south", "shelf north", "shelf south", "stalls north", "stalls south",
                   "west screen", "west screen 2", "east screen", "east screen 2"], "pattern": "timber/bark", "palette": "pine"},
        {"parts": ["fire ring 1", "fire ring 2", "fire ring 3", "fire ring 4"], "pattern": "stone/rubble", "palette": "granite"},
        {"parts": ["firewood west", "firewood east"], "pattern": "timber/logs", "palette": "birch"},
    ]
    return h, rules, dict(name="Iroquois longhouse", era="1100-1800", region="the Northeast (Haudenosaunee)",
                          about="the longhouse of the Haudenosaunee: a barrel of bent poles sheathed in elm bark, a door at each "
                                "end into a vestibule of stores -- sheaves, baskets, firewood; down the middle the aisle with a "
                                "fire every few metres, each shared by the two families facing across it, their compartments of "
                                "bunk platform, bark screens and the shelf over for baskets and braided corn")


# =====================================================================================================================
def round_house(h, *, RO, RI, H, RP, roof_r, roof_rise, Y=0.0, turn=0.0, loom=True):
    """THE ROUND HOUSE'S BODY AND ITS FURNISHING, shared by the roundhouse and the crannog: a wattle-and-daub ring wall
    (RO, RI, H) on the floor at Y, the thatched cone seated on it, eight posts on the ring RP with their ring beam, the door
    in bay 0 turned `turn` degrees from +z (90: +x); inside the hearth with the cauldron, the beds between screens at the
    back, the loom (if `loom` and there is room), the stores -- every place given by its bearing from the door, so the whole turns with it"""
    T = math.radians(turn)
    on = lambda r, deg: (round(r * math.sin(math.radians(deg + turn)), 4), round(r * math.cos(math.radians(deg + turn)), 4))
    rot = lambda x, z: (round(x * math.cos(T) + z * math.sin(T), 4), round(-x * math.sin(T) + z * math.cos(T), 4))
    ring = lambda **k: {"type": "ring", "count": 16, "y": 0, "place": [at(0, Y, 0, T)], "solid": True, "glass": False, **k}
    POSTS = [22.5 + 45 * i for i in range(8)]          # (the door between two of them)
    F = Y + 0.05                                       # (the floor's top)
    # -- the frame: the wall, the steep cone of thatch down over it on the posts and their ring beam
    h.add("wall", ring(rOuter=RO, rInner=RI, height=H, at=list(range(1, 16))))
    h.add("door", ring(rOuter=RO, rInner=RI, height=H, at=[0], opening={"at": 0, "width": 1.1, "sill": 0, "springing": 1.5 if H > 1.55 else H - 0.1, "head": {"profile": "flat"}}))
    h.add("floor", ring(rOuter=RI, rInner=0.05, height=0.05))
    h.add("posts", {"type": "column", "radius": 0.12, "height": round(H + 0.95, 4), "sides": 6, "at": [at(*on(RP, a)[:1], Y, on(RP, a)[1]) for a in POSTS]})
    h.add("ring beam", ring(rOuter=round(RP + 0.1, 4), rInner=round(RP - 0.1, 4), height=0.15, y=round(H + 0.8, 4)))
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.05, a)) for a in range(0, 360, 360 // 16)]}, "height": 3.0, "at": [at(0, Y, 0)]})
    # -- THE HEARTH in the middle: its kerb of stones, the cauldron on a chain from the cross-beam over it; the places round it
    h.add("hearth kerb", {"type": "box", "width": 1.1, "length": 1.1, "height": 0.08, "at": [at(0, F, 0, T)]})
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(0, F + 0.08, 0)], "data": {"r": 0.25, "h": 0.5}})
    h.add("cross beam", {"type": "box", "width": 0.16, "length": 2 * RP, "height": 0.15, "at": [at(0, round(Y + H + 0.8, 4), 0, math.radians(67.5 + turn))]})   # (post to post)
    cx, cz = on(0.2, 67.5)
    h.box("pot chain", cx - 0.02, cz - 0.02, cx + 0.02, cz + 0.02, round(F + 0.93, 4), round(H - 0.18, 4))
    h.item("tableware/cauldron", cx, F + 0.43, cz, 0, 1, solid=False)
    for i, a in enumerate((150, 210, 290)):
        x, z = on(1.15, a)
        h.item("furniture/stool", x, F, z, 0, i + 1, markers=False)
        sit(h, f"hearth place {i + 1}", x, F + 0.38, z, math.radians(a + turn) + PI)
    # -- THE BEDS in the outer ring at the back, between the posts and the wall, wattle screens running from each post to
    #    the wall between them; the loom in the light inside the posts on one side, the quern and the stores on the other
    for i, a in enumerate((135, 180, 225)):
        x, z = on(RI - 0.6, a)
        h.item("furniture/pallet", x, F, z, math.radians(a + turn), i + 1, params={"l": 1.8, "w": 0.75})
    r0, r1 = RP + 0.15, RI - 0.05
    h.add("bay screens", {"type": "box", "width": 0.04, "length": round(r1 - r0, 4), "height": 1.4,
                          "at": [at(on((r0 + r1) / 2, a)[0], F, on((r0 + r1) / 2, a)[1], math.radians(a + turn)) for a in (112.5, 157.5, 202.5, 247.5)]})
    # (the cone last of the frame: in a tight ring it comes down onto the ring beam and the screens' heads too)
    h.add("roof", {"type": "dome", "sides": 16, "radius": roof_r, "thickness": 0.3, "head": {"profile": "trigonal", "rise": roof_rise}, "cap": False,
                   "at": [at(0, 0.2, 0, T)], "seat": "wall"})   # (0.2 over its seat -- the wall's corners, not only its faces' middles, under the thatch;
                                                            #  a seat's lift is from the ground, so not Y + 0.2)
    if loom:   # (a ring of 2.6 m and more has room for it inside the posts)
        h.item("furniture/floor-loom", *rot(RP - 0.85, -0.1)[:1], F, rot(RP - 0.85, -0.1)[1], Q + T, 1)
    h.item("tools/quern", on(RP - 0.5, 295)[0], F, on(RP - 0.5, 295)[1], 0, 1)
    for i, a in enumerate((285, 300, 315)):
        x, z = on(RI - 0.45, a)
        h.item("tools/storage-jar", x, F, z, 0, i + 1)
    h.item("tools/basket", on(RI - 0.4, 330)[0], F, on(RI - 0.4, 330)[1], 0, 1)
    for i, a in enumerate((48, 82)):
        x, z = on(RI - 0.5, a)
        h.item("tools/sheaf", x, F, z, math.radians(a + turn), i + 1)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(*on((RO + RI) / 2, 0)[:1], Y, on((RO + RI) / 2, 0)[1], T)], "data": {"w": 1.1, "h": 1.5}})
    return [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch", "surface": "roof"},
        {"parts": "roof", "side": "in", "pattern": "timber/bark", "palette": "oak", "_about": "the rafters and the underside of the thatch"},
        {"parts": ["wall", "door"], "pattern": "stone/plaster", "palette": "plaster-ochre"},
        {"parts": "floor", "pattern": "stone/sand", "palette": "earth"},
        {"parts": ["posts", "ring beam", "cross beam"], "pattern": "timber/bark", "palette": "oak"},
        {"parts": "bay screens", "pattern": "timber/bark", "palette": "pine", "_about": "wattle"},
        {"parts": "hearth kerb", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "pot chain", "pattern": "materials/paint", "palette": "iron"},
    ]


def roundhouse():
    h = House(items="items/")
    rules = round_house(h, RO=4.0, RI=3.75, H=1.6, RP=2.6, roof_r=4.6, roof_rise=4.6)   # (the door toward the sunrise: +z)
    return h, rules, dict(name="Roundhouse", era="-800-100", region="Iron Age Britain and Gaul",
                          about="the Iron Age roundhouse: a wattle-and-daub wall in a ring of posts and their ring beam, a steep "
                                "thatched cone down over it, the door toward the sunrise; the hearth in the middle with the "
                                "cauldron on its chain and the stools round it, the beds in the outer ring at the back between "
                                "wattle screens, the loom in the light on one side, the quern, the jars and the sheaves on the other")


def crannog():
    YP = 1.75                                          # the platform's top
    h = House(items="items/")
    # -- the piles driven into the loch's bed, the round platform on them, the walkway to the shore (+x)
    h.add("piles", {"type": "column", "radius": 0.12, "height": 1.6, "sides": 6, "at": [at(round(5.0 * math.cos(2 * PI * k / 14), 4), 0, round(5.0 * math.sin(2 * PI * k / 14), 4)) for k in range(14)]})
    h.add("platform", {"type": "ring", "count": 20, "rOuter": 5.5, "rInner": 0.05, "height": 0.25, "y": 1.5, "place": [at(0, 0, 0)], "solid": True, "glass": False})
    h.add("walkway piles", {"type": "column", "radius": 0.1, "height": 1.6, "sides": 6, "at": [at(x, 0, z) for x in (7.5, 10.5, 13.5) for z in (-0.5, 0.5)]})
    h.add("walkway", {"type": "box", "width": 10.0, "length": 1.2, "height": 0.15, "at": [at(10.5, 1.6, 0)]})
    # -- the roundhouse on it, its door turned to the walkway; a palisade of hurdles round the platform's edge but there
    rules = round_house(h, RO=3.5, RI=3.3, H=1.5, RP=2.2, roof_r=4.1, roof_rise=4.0, Y=YP, turn=90, loom=False)
    h.add("hurdles", {"type": "ring", "count": 20, "rOuter": 5.45, "rInner": 5.38, "height": 0.9, "y": 0, "place": [at(0, YP, 0, Q)], "at": list(range(1, 20)), "solid": True, "glass": False})
    rules += [
        {"parts": ["piles", "walkway piles", "platform", "walkway"], "pattern": "timber/logs", "palette": "oak"},
        {"parts": "hurdles", "pattern": "timber/bark", "palette": "pine", "_about": "wattle hurdles"},
    ]
    return h, rules, dict(name="Crannog", era="-800-1600", region="Ireland and Scotland",
                          about="the crannog: a roundhouse on a timber platform out in a loch, on piles driven into the bed, a "
                                "walkway to the shore and a fence of hurdles round the edge -- inside, as on land, the hearth with "
                                "the cauldron, the beds between wattle screens at the back, the quern and the stores")


# =====================================================================================================================
def yurt():
    RO, RI, H = 3.0, 2.88, 1.5
    ring = lambda **k: {"type": "ring", "count": 12, "y": 0, "place": [at(0, 0, 0)], "solid": True, "glass": False, **k}
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))  # (0 deg the door, south)
    face_in = lambda deg: math.radians(deg) + PI
    h = House(items="items/")
    # -- the frame: the lattice wall wrapped in felt, the roof poles to the crown ring held up on its two painted posts, the
    #    painted door to the south (+z); felt carpets over the floor
    h.add("wall", ring(rOuter=RO, rInner=RI, height=H, at=list(range(1, 12))))
    h.add("door", ring(rOuter=RO, rInner=RI, height=H, at=[0], opening={"at": 0, "width": 0.9, "sill": 0, "springing": 1.35, "head": {"profile": "flat"}}))
    h.add("roof", {"type": "dome", "sides": 12, "radius": 3.1, "thickness": 0.05, "head": {"profile": "trigonal", "rise": 1.2}, "cap": False, "at": [at(0, H, 0)], "oculus": 0.6})   # (a skin with an inside: the poles)
    h.add("crown", ring(count=8, rOuter=0.62, rInner=0.54, height=0.12, y=2.46))
    h.add("posts", {"type": "column", "radius": 0.06, "height": 2.45, "sides": 6, "at": [at(x, 0, -0.35) for x in (-0.4, 0.4)]})
    h.add("floor", ring(rOuter=RI, rInner=0.05, height=0.04))
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.04, a)) for a in range(0, 360, 30)]}, "height": 2.4, "at": [at(0, 0, 0)]})
    # -- THE STOVE in the middle, its pipe up through the crown, the kettle on it; the low table behind it for tea, stools
    h.box("stove", -0.27, -0.12, 0.27, 0.42, 0.04, 0.48)
    h.add("stove fire", {"type": "marker", "role": "fire", "at": [at(0, 0.06, 0.15)], "data": {"r": 0.18, "h": 0.3}})
    h.add("stove pipe", {"type": "column", "radius": 0.07, "height": 2.55, "sides": 8, "at": [at(0, 0.52, 0.0)]})
    h.item("tableware/kettle", 0.1, 0.52, 0.25, 0, 1, solid=False)
    h.item("furniture/low-table", 0, 0.04, -1.15, 0, 1, params={"r": 0.4, "h": 0.36})
    for i, x in enumerate((-0.75, 0.75)):
        h.item("furniture/stool", x, 0.04, -1.3, 0, i + 1, markers=False)
        sit(h, f"tea place {i + 1}", x, 0.42, -1.3, Q if x < 0 else -Q)
    # -- THE KHOIMOR, the place of honour at the back facing the door: the painted chests, the candles of the shrine on the
    #    middle one; the beds along the wall on either side, the cradle by the east one
    h.item("furniture/cassone", on(2.35, 180)[0], 0.04, on(2.35, 180)[1], face_in(180), 1)
    for i, dx in enumerate((-0.45, 0.45)):
        h.item("tools/candlestick", dx, 0.72, on(2.35, 180)[1], 0, i + 1, solid=False)
    for i, a in enumerate((216, 300)):
        h.item("furniture/plank-chest", on(2.45, a)[0], 0.04, on(2.45, a)[1], face_in(a), i + 1)
    for side, a in (("east", 102), ("west", 258)):
        x, z = on(2.25, a)
        h.add(f"bed {side}", {"type": "box", "width": 1.9, "length": 0.8, "height": 0.34, "at": [at(x, 0.04, z, math.radians(a))]})
        h.item("furniture/pallet", x, 0.38, z, math.radians(a), 1 if side == "east" else 2, params={"l": 1.85, "w": 0.75})
    h.item("furniture/cradle", on(2.3, 143)[0], 0.04, on(2.3, 143)[1], face_in(143), 1)
    # -- THE EAST (the women's side, the kitchen): the cupboard, the churn, the bucket by the door
    h.item("furniture/cupboard", on(2.45, 62)[0], 0.04, on(2.45, 62)[1], face_in(62), 1)
    h.item("tools/butter-churn", on(2.45, 40)[0], 0.04, on(2.45, 40)[1], 0, 1)
    h.item("tools/bucket", on(2.45, 28)[0], 0.04, on(2.45, 28)[1], 0, 1)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(0, 0, (RO + RI) / 2)], "data": {"w": 0.9, "h": 1.35}})
    rules = [
        {"parts": ["roof", "wall"], "side": "in", "pattern": "timber/renji", "palette": "lacquer-red", "_about": "the lattice and the roof poles, painted"},
        {"parts": ["roof", "wall"], "pattern": "fabrics/plain", "palette": "wool-white", "_about": "the felt's white canvas cover"},
        {"parts": ["door", "crown", "posts", "bed east", "bed west"], "pattern": "materials/lacquer", "palette": "lacquer-red"},
        {"parts": "floor", "pattern": "carpets/kilim", "_about": "felt carpets"},
        {"parts": ["stove", "stove pipe"], "pattern": "materials/paint", "palette": "iron"},
    ]
    return h, rules, dict(name="Ger (yurt)", era="-500-1900", region="the steppe (Mongolia, Central Asia)",
                          about="the ger: a lattice wall wrapped in felt, roof poles to a crown ring on two painted posts that lets "
                                "the stove's pipe and the smoke out, the painted door to the south; the khoimor at the back facing "
                                "it with the painted chests and the shrine's candles, the beds along the wall either side, the "
                                "kitchen on the east -- cupboard, churn, bucket --, the low table for tea behind the stove")


# =====================================================================================================================
def tipi():
    R, RISE, RL = 2.6, 5.6, 2.0                       # the cover's foot, its height, the liner's
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))  # (90 deg the door, east)
    face_in = lambda deg: math.radians(deg) + PI
    h = House(items="items/")
    # -- the cover of buffalo hide round its cone of lodgepoles, the door to the east (+x); the painted liner inside to
    #    shoulder height, open at the door, keeping the draught off the beds and drawing the smoke up
    h.add("cover", {"type": "dome", "sides": 14, "radius": R, "thickness": 0.03, "head": {"profile": "trigonal", "rise": RISE}, "cap": False, "at": [at(0, 0, 0)],
                    "door": {"width": 0.8, "height": 1.2}})
    h.add("poles", {"type": "item", "item": "items/components/tent-poles", "params": {"n": 12, "r": 2.5, "h": 5.4, "over": 1.0}, "solid": False, "at": [at(0, 0, 0, math.radians(15))]})   # (half a spacing round: none in the door)
    h.add("liner", {"type": "ring", "count": 12, "rOuter": RL, "rInner": RL - 0.03, "height": 1.2, "y": 0, "place": [at(0, 0, 0, Q)], "at": list(range(1, 12)), "solid": True, "glass": False})   # (bay 0, left out, turned to the door)
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RL - 0.05, a)) for a in range(0, 360, 30)]}, "height": 1.8, "at": [at(0, 0, 0)]})
    h.add("floor", {"type": "ring", "count": 14, "rOuter": R - 0.15, "rInner": 0.05, "height": 0.02, "y": 0, "place": [at(0, 0, 0)], "solid": True, "glass": False})
    # -- THE FIRE in the middle in its ring of stones, the kettle by it; the earth altar between it and the place of honour
    h.box("fire stones", -0.4, -0.4, 0.4, 0.4, 0, 0.1)
    h.add("fire", {"type": "marker", "role": "fire", "at": [at(0, 0.1, 0)], "data": {"r": 0.22, "h": 0.45}})
    h.item("tableware/kettle", 0.3, 0.1, 0.25, 0, 1, solid=False)
    h.box("earth altar", -0.85, -0.22, -0.6, 0.22, 0, 0.05)
    # -- THE BEDS of robes round the liner -- the place of honour at the back facing the door, the others either side --,
    #    each with its willow backrest leaning against the liner; the parfleches, painted rawhide cases, stacked between
    for i, a in enumerate((180, 270, 0)):   # (south, west -- the back --, north)
        x, z = on(1.35, a)
        h.item("furniture/pallet", x, 0, z, math.radians(a), i + 1, params={"l": 1.7, "w": 0.7})
        bx, bz = on(1.78, a)
        h.add(f"backrest {i + 1}", {"type": "box", "width": 0.7, "length": 0.03, "height": 1.0, "at": [at(bx, 0, bz, math.radians(a))],
                                    "lean": {"deg": 22, "toward": [round(math.sin(math.radians(a)), 4), round(math.cos(math.radians(a)), 4)], "at": [bx, 0, bz]}})
        sx, sz = on(1.0, a)
        sit(h, f"place {i + 1}", sx, 0.12, sz, face_in(a))
    for i, a in enumerate((225, 315, 128)):
        x, z = on(1.6, a)
        h.add(f"parfleches {i + 1}", {"type": "box", "width": 0.55, "length": 0.32, "height": 0.28, "at": [at(x, 0, z, math.radians(a))]})
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(R - 0.1, 0, 0, Q)], "data": {"w": 0.8, "h": 1.2}})
    rules = [
        {"parts": "cover", "side": "in", "pattern": "fabrics/leather", "palette": "leather", "_about": "the hide's flesh side"},
        {"parts": "cover", "pattern": "fabrics/leather", "palette": "leather"},
        {"parts": "poles", "pattern": "timber/bark", "palette": "pine"},
        {"parts": "liner", "pattern": "fabrics/stripes", "palette": "kilim", "_about": "the painted liner"},
        {"parts": ["parfleches 1", "parfleches 2", "parfleches 3"], "pattern": "carpets/kilim", "_about": "painted rawhide"},
        {"parts": ["backrest 1", "backrest 2", "backrest 3"], "pattern": "timber/renji", "palette": "pine", "_about": "willow rods"},
        {"parts": "fire stones", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": ["earth altar", "floor"], "pattern": "stone/sand", "palette": "earth"},
    ]
    return h, rules, dict(name="Tipi", era="1500-1900", region="the Great Plains",
                          about="the Plains tipi: buffalo hide sewn round a cone of lodgepoles crossing above the smoke hole, the "
                                "door to the east; inside the painted liner, the fire in its stones with the earth altar behind, "
                                "the beds of robes round it with their willow backrests -- the place of honour at the back facing "
                                "the door --, the painted parfleches stacked between")


# =====================================================================================================================
def pit_house():
    Y = -0.55                                         # the pit's floor
    h = House(items="items/")
    # -- the pit half a metre deep, lined with planks, the gable of thatch down almost to the ground over it on its two
    #    ridge posts, open at the east end where the steps come down
    h.add("pit floor", {"type": "box", "width": 4.0, "length": 3.0, "height": 0.05, "at": [at(0, Y, 0)]})
    h.add("pit lining", {"type": "enclosure", "plan": {"rect": [4.4, 3.4]}, "thickness": 0.2, "height": 0.75, "openings": [], "at": [at(0, Y, 0)], "glass": False,
                         "faces": {"1": [opening(-0.65, 0.9, 0, 0.75)]}})
    h.add("roof", {"type": "roof", "form": "gable", "width": 4.8, "length": 5.0, "pitch": 52, "overhang": 0.3, "at": [at(0, 0.2, 0, Q)], "open": "front", "shell": 0.25})
    h.add("steps", {"type": "flight", "run": 0.28, "rise": 0.18, "width": 0.9, "base": 0, "top": 0.55, "landing": 0, "at": [at(1.36, Y, 1.1, 0)],
                    "_about": "down into the pit at the open end"})
    h.add("ridge posts", {"type": "column", "radius": 0.1, "height": 3.4, "sides": 6, "at": [at(-2.0, Y, 0), at(2.0, Y, 0)]})
    h.add("interior", {"type": "interior", "plan": {"rect": [4.0, 3.0]}, "height": 3.6, "at": [at(0, Y, 0)]})
    F = Y + 0.05
    # -- a weaving shed as often as a dwelling: the loom across the west end in the light from the door; the bed of
    #    straw along the north side, the hearth in its stones, the quern, the jar and the basket of wool by the south wall
    h.item("furniture/floor-loom", -1.2, F, 0, Q, 1)
    h.item("furniture/pallet", 0.75, F, -1.05, 0, 1, params={"l": 1.8, "w": 0.75})
    h.box("hearth stones", -0.15, -0.45, 0.45, 0.15, F, 0.06)      # (clear of the way in from the steps' foot)
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(0.15, F + 0.06, -0.15)], "data": {"r": 0.2, "h": 0.35}})
    h.item("tableware/cooking-pot", 0.3, F + 0.06, -0.05, 0, 1, solid=False)
    h.item("furniture/stool", 0.15, F, 0.55, 0, 1, markers=False)
    sit(h, "stool place", 0.15, F + 0.38, 0.55, PI)
    h.item("tools/quern", 0.15, F, 1.15, 0, 1)
    h.item("tools/storage-jar", -0.35, F, 1.2, 0, 1)
    h.item("tools/basket", -0.85, F, 1.2, 0, 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(2.1, Y, 0.65, Q)], "data": {"w": 0.9, "h": 0.75}})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch", "surface": "roof"},
        {"parts": "roof", "side": "in", "pattern": "timber/bark", "palette": "oak", "_about": "the rafters under the thatch (first: a roof's inside is a `wall` surface too)"},
        {"parts": "roof", "surface": "wall", "pattern": "timber/planks", "palette": "oak-grey", "_about": "the closed gable at the west end"},
        {"parts": ["pit lining", "steps"], "pattern": "timber/planks", "palette": "oak-grey"},
        {"parts": "ridge posts", "pattern": "timber/bark", "palette": "oak"},
        {"parts": "pit floor", "pattern": "stone/sand", "palette": "earth"},
        {"parts": "hearth stones", "pattern": "stone/rubble", "palette": "granite"},
    ]
    return h, rules, dict(name="Pit house", era="400-1100", region="Anglo-Saxon England, the Slavic lands (Grubenhaus)",
                          about="the sunken-floored house: a pit half a metre deep lined with planks, a gable of thatch down almost "
                                "to the ground over it on two ridge posts, open at the east end where the steps come down -- a "
                                "weaving shed as often as a home: the loom across the west end, the straw bed, the hearth in its "
                                "stones with the pot, the quern, the jar and the basket of wool")


# =====================================================================================================================
def stilt_house():
    W, D, YF = 6.0, 4.0, 2.15                         # the room, its floor's top
    xi, zi = W / 2 - 0.06, D / 2 - 0.06
    h = House(items="items/")
    # -- the frame: the floor two metres up on its posts clear of the floods and the damp, plank walls with a window in
    #    each side but the front's door, the steep thatch with deep eaves; the veranda before the door, the ladder up to it
    h.add("posts", {"type": "column", "radius": 0.12, "height": 2.1, "sides": 6, "at": [at(x, 0, z) for x in (-2.8, -0.9, 0.9, 2.8) for z in (-1.9, 0, 1.9)]})
    h.add("floor", {"type": "box", "width": W, "length": D, "height": 0.15, "at": [at(0, 2.0, 0)]})
    h.add("veranda", {"type": "box", "width": W, "length": 1.5, "height": 0.12, "at": [at(0, 2.0, 2.75)]})
    h.add("veranda posts", {"type": "column", "radius": 0.1, "height": 2.0, "sides": 6, "at": [at(x, 0, 3.4) for x in (-2.8, 2.8)]})
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": 0.06, "height": 2.4, "at": [at(0, YF, 0)], "glass": False,
                    "openings": {"pattern": "1", "width": 0.8, "sill": 0.8, "springing": 1.6, "head": {"profile": "flat"}},
                    "faces": {"0": [opening(0, 0.9, 0, 1.9)]}})
    h.add("roof", {"type": "roof", "form": "gable", "width": 4.2, "length": 6.2, "pitch": 50, "overhang": 0.7, "at": [at(0, 4.55, 0, Q)], "shell": 0.2})
    h.add("ladder", {"type": "flight", "steep": True, "run": 0.22, "rise": 0.27, "width": 0.8, "base": 0, "top": 2.12, "landing": 0, "at": [at(0.4, 0, 5.26, Q)]})
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * zi]}, "height": 3.2, "at": [at(0, YF, 0)]})
    # -- THE ONE ROOM: the hearth in the back corner -- a box of clay on the floorboards, the pot on it --, the sleeping
    #    mats rolled out along the east end, the chest; the low table and the mats round it where the household eats
    h.box("hearth box", -2.75, -1.85, -1.85, -0.95, YF, 0.15)
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(-2.3, YF + 0.15, -1.4)], "data": {"r": 0.2, "h": 0.35}})
    h.item("tableware/cooking-pot", -2.15, YF + 0.15, -1.3, 0, 1, solid=False)
    h.item("tools/storage-jar", -2.6, YF, -0.5, 0, 1)
    for i, z in enumerate((-1.35, -0.45)):
        h.item("furniture/pallet", 1.85, YF, z, 0, i + 1, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", 2.35, YF, 1.6, PI, 1)
    h.item("furniture/low-table", -0.9, YF, 0.5, 0, 1, params={"r": 0.4, "h": 0.3})
    for i, (x, z, f) in enumerate(((-0.9, -0.15, 0), (-1.55, 0.5, Q), (-0.25, 0.5, -Q))):
        sit(h, f"meal place {i + 1}", x, YF, z, f)
    h.item("tools/basket", -2.6, YF, 1.6, 0, 1)
    # -- THE VERANDA: the water jars, the basket, the rice drying
    for i, x in enumerate((2.2, 2.65)):
        h.item("tools/storage-jar", x, 2.12, 2.4, 0, i + 2)
    h.item("tools/basket", -2.5, 2.12, 2.5, 0, 2)
    h.item("tools/sheaf", -1.6, 2.12, 3.1, 0, 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, YF, D / 2 - 0.03)], "data": {"w": 0.9, "h": 1.9}})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch", "surface": "roof"},
        {"parts": "roof", "side": "in", "pattern": "timber/bark", "palette": "oak", "_about": "the rafters and the thatch's underside"},
        {"parts": ["walls", "roof"], "surface": "wall", "pattern": "timber/boards", "palette": "pine", "_about": "the walls, and the gables over them"},
        {"parts": ["floor", "veranda", "posts", "veranda posts", "ladder"], "pattern": "timber/bark", "palette": "oak"},
        {"parts": "hearth box", "pattern": "stone/sand", "palette": "earth", "_about": "clay in a box of boards"},
    ]
    return h, rules, dict(name="Stilt house", era="500-1900", region="Southeast Asia (Malay rumah panggung, Thai, Filipino bahay kubo)",
                          about="the house on posts: a floor raised two metres clear of the floods and the damp, plank walls, a "
                                "steep thatched roof with deep eaves, a veranda and a ladder -- one room: the hearth of clay in "
                                "its box in the back corner, the sleeping mats along the east end, the chest, the low table with "
                                "the mats round it; the water jars and the rice on the veranda")


# =====================================================================================================================
def rondavel():
    RO, RI, H = 2.8, 2.55, 2.0
    ring = lambda **k: {"type": "ring", "count": 12, "y": 0, "place": [at(0, 0, 0)], "solid": True, "glass": False, **k}
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))  # (0 deg the door, +z)
    F, B = 0.05, 0.45                                 # the floor's top, the bench's
    h = House(items="items/")
    # -- the round wall of mud brick, plastered and limewashed, the door and two small windows, the thatched cone on it
    h.add("wall", ring(rOuter=RO, rInner=RI, height=H, at=[1, 2, 4, 5, 6, 7, 8, 10, 11]))
    h.add("door", ring(rOuter=RO, rInner=RI, height=H, at=[0], opening={"at": 0, "width": 0.9, "sill": 0, "springing": 1.8, "head": {"profile": "flat"}}))
    h.add("windows", ring(rOuter=RO, rInner=RI, height=H, at=[3, 9], opening={"width": 0.6, "sill": 0.9, "springing": 1.5, "head": {"profile": "flat"}}))
    h.add("floor", ring(rOuter=RI, rInner=0.05, height=F))
    h.add("bench", ring(rOuter=RI, rInner=RI - 0.6, height=B - F, y=F, at=[4, 5, 6, 7, 8], walked=True))
    h.add("roof", {"type": "dome", "sides": 12, "radius": 3.3, "thickness": 0.2, "head": {"profile": "trigonal", "rise": 2.6}, "cap": False, "at": [at(0, 0.15, 0)], "seat": "wall"})
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.04, a)) for a in range(0, 360, 30)]}, "height": 2.6, "at": [at(0, 0, 0)]})
    # -- THE HEARTH in the middle in its stones, the pot on it, stools by it
    h.add("hearth stones", {"type": "ring", "count": 8, "rOuter": 0.45, "rInner": 0.3, "height": 0.1, "y": F, "place": [at(0, 0, 0)], "solid": True, "glass": False})
    h.add("hearth", {"type": "marker", "role": "fire", "at": [at(0, F, 0)], "data": {"r": 0.22, "h": 0.45}})
    h.item("tableware/cooking-pot", 0.12, F + 0.05, 0.08, 0, 1, solid=False)
    for i, a in enumerate((135, 225)):
        x, z = on(1.0, a)
        h.item("furniture/stool", x, F, z, 0, i + 1, markers=False)
        sit(h, f"hearth place {i + 1}", x, F + 0.38, z, math.radians(a) + PI)
    # -- THE UMSAMO at the back, the ancestors' place: the clay bench round the wall with the beer pots and the stored grain
    #    on it, places to sit on its edge; the sleeping mats rolled out on either side, the quern under the east window, the
    #    water pot and the basket by the door
    for i, a in enumerate((150, 180, 210)):
        x, z = on(RI - 0.32, a)   # (in from the faceted bench's edges, nearest at its faces' middles; turned square to them)
        h.item("tools/storage-jar", x, B, z, math.radians(a), i + 1)
    for i, a in enumerate((128, 232)):
        x, z = on(RI - 0.35, a)
        sit(h, f"bench place {i + 1}", x, B, z, math.radians(a) + PI)
    for i, a in enumerate((60, 300)):
        x, z = on(1.9, a)
        h.item("furniture/pallet", x, F, z, math.radians(a), i + 1, params={"l": 1.8, "w": 0.7})
    h.item("tools/quern", on(1.15, 100)[0], F, on(1.15, 100)[1], 0, 1)
    h.item("tools/storage-jar", on(2.15, 22)[0], F, on(2.15, 22)[1], 0, 4)
    h.item("tools/basket", on(2.2, 338)[0], F, on(2.2, 338)[1], 0, 1)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(0, 0, (RO + RI) / 2)], "data": {"w": 0.9, "h": 1.8}})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch", "surface": "roof"},
        {"parts": "roof", "side": "in", "pattern": "timber/bark", "palette": "pine", "_about": "the rafters and the thatch's underside"},
        {"parts": ["wall", "door", "windows"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["floor", "bench"], "pattern": "stone/sand", "palette": "earth", "_about": "dung-polished clay"},
        {"parts": "hearth stones", "pattern": "stone/rubble", "palette": "granite"},
    ]
    return h, rules, dict(name="Rondavel", era="1000-1900", region="Southern Africa",
                          about="the rondavel: a round wall of mud brick, plastered and limewashed, a thatched cone on top, a door "
                                "and two small windows -- the hearth in the middle with the pot and the stools, the clay bench "
                                "round the back with the beer pots and the grain on it (the umsamo, the ancestors' place), the "
                                "sleeping mats on either side, the quern, the water pot by the door")


# =====================================================================================================================
def siheyuan():
    W, D, T, H = 18.0, 22.0, 0.5, 3.4
    xi, zi = W / 2 - T, D / 2 - T                     # 8.5, 10.5 inside
    zm, xw, zw, zx, zs = -5.5, 5.0, -4.6, 4.0, 7.0    # the main hall's front, the wings' fronts and north ends, the cross wall, the south row's
    xg, F, TF = 6.0, 0.05, 0.2                        # the gate passage's west wall, the floors' top, the lattice fronts' thickness
    LAT = (0.9, 2.4)                                  # a lattice window's sill and top
    h = House(items="items/")
    # -- the outer walls: grey brick, blind to the lane but for the gate at the south-east corner (wind and water: the
    #    corner of the trigram xun) and the south row's small high windows
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(xg + (xi - xg) / 2, 1.8, 0, 2.6), front(-6.0, 0.6, 2.0, 2.6), front(-3.0, 0.6, 2.0, 2.6), front(3.5, 0.6, 2.0, 2.6))},
          about="grey brick, blind to the lane: the gate at the south-east corner, small windows high in the south row")
    # -- THE HALLS' FRONTS to the court: lattice and paper -- the main hall (zhengfang) to the north facing south, the
    #    wings (xiangfang) east and west, the south row (daozuofang) facing north; a door in each room's front
    lat = lambda *ms, w=1.3: [(m, w, *LAT) for m in ms]
    h.part_z(zm, -xi, xi, 0, H, doors=[(0.0, 1.4)], windows=lat(-1.7, 1.7, -7.2, -4.6, 4.6, 7.2), t=TF, glass=True, name="main front")
    h.part_x(-3.0, -zi, zm, 0, H, doors=[-6.4], name="hall wall west")
    h.part_x(3.0, -zi, zm, 0, H, doors=[-6.4], name="hall wall east")
    for sx, side in ((1, "east"), (-1, "west")):
        h.part_x(sx * xw, zw, zx, 0, H, doors=[-2.4, 1.0], windows=lat(-3.75, -0.95, 2.6, w=1.1), t=TF, glass=True, name=f"{side} wing front")
        h.part_z(zw, *sorted((sx * xw, sx * xi)), 0, H, name=f"{side} wing end")
        h.part_z(0.0, *sorted((sx * xw, sx * xi)), 0, H, name=f"{side} wing wall")
    h.part_z(zs, -xi, xi, 0, H, doors=[-1.0, 3.0, (xg + (xi - xg) / 2, 1.8)], windows=lat(-6.0, -3.5, 4.8), t=TF, glass=True, name="south front")
    h.part_x(1.0, zs, zi, 0, H, name="south row wall")
    h.part_x(xg, zs, zi, 0, H, name="gate passage wall")
    # -- the cross wall between the front yard and the inner court, the festooned gate (chuihuamen) through its middle
    #    under its own little roof; the spirit screen (yingbi) facing the gate across the front yard, so no straight line
    #    -- nor any evil spirit -- runs in from the lane
    h.part_z(zx, -xi, -xw, 0, H, name="cross wall west")
    h.part_z(zx, -xw, xw, 0, 2.8, doors=[(0.0, 1.6)], t=0.3, name="cross wall")
    h.part_z(zx, xw, xi, 0, H, name="cross wall east")
    h.add("chuihuamen roof", {"type": "roof", "form": "gable", "width": 1.6, "length": 2.8, "pitch": 32, "overhang": 0.3, "at": [at(0, 2.8, zx, Q)], "shell": 0.1})
    h.add("chuihuamen posts", {"type": "column", "radius": 0.1, "height": 2.8, "sides": 8, "at": [at(x, 0, zx + z) for x in (-0.95, 0.95) for z in (-0.6, 0.6)]})
    h.box("spirit screen", xg + 0.15, zx + 0.07, xi - 0.1, zx + 0.37, 0, 2.9)
    # -- the floors: the court paved in brick, the halls in square grey tiles
    h.floors({"court": [(-xw, zm, xw, zx), (xw, zm, xi, zw), (-xi, zm, -xw, zw), (-xi, zx, xi, zs)], "hall floor": [(-3.0, -zi, 3.0, zm)],
              "floors": [(-xi, -zi, -3.0, zm), (3.0, -zi, xi, zm), (xw, zw, xi, zx), (-xi, zw, -xw, zx), (-xi, zs, xi, zi)]}, 0, F)
    # -- the red columns at the fronts' ends and between their rooms, the roofs of grey tube tiles: each hall its own
    #    gable, the main hall's the widest and highest, the wings' clear of it at the corners
    h.add("columns", {"type": "column", "radius": 0.14, "height": H, "sides": 12,
                      "at": [at(x, 0, zm) for x in (-8.35, -3.0, 3.0, 8.35)] + [at(sx * xw, 0, z) for sx in (1, -1) for z in (zw + 0.1, 0.0, zx - 0.1)]
                            + [at(x, 0, zs) for x in (-8.35, 1.0, xg, 8.35)]})
    h.add("main roof", {"type": "roof", "form": "gable", "width": zm + D / 2 + 0.1, "length": W, "pitch": 30, "overhang": 0.55, "at": [at(0, H, (zm - D / 2) / 2 + 0.05, Q)], "shell": 0.15})
    for sx in (1, -1):
        h.add(f"wing roof {'east' if sx > 0 else 'west'}", {"type": "roof", "form": "gable", "width": W / 2 - xw + 0.1, "length": zx - zw, "pitch": 28, "overhang": 0.4,
                                                              "at": [at(sx * ((xw + W / 2) / 2 - 0.05), H, (zw + zx) / 2)], "shell": 0.15})
    h.add("south roof", {"type": "roof", "form": "gable", "width": D / 2 - zs + 0.1, "length": W, "pitch": 28, "overhang": 0.4, "at": [at(0, H, (zs + D / 2) / 2 - 0.05, Q)], "shell": 0.15})
    for name, (x0, z0, x1, z1) in (("main interior", (-xi, -zi, xi, zm)), ("east interior", (xw, zw, xi, zx)), ("west interior", (-xi, zw, -xw, zx)), ("south interior", (-xi, zs, xi, zi))):
        h.add(name, {"type": "interior", "plan": {"rect": [x1 - x0, z1 - z0]}, "height": 5.0, "at": [at((x0 + x1) / 2, 0, (z0 + z1) / 2)]})
    # -- THE HALL (tangwu): the long altar table against the back wall with the ancestors' tablets and a scroll over it,
    #    the square table before it between the two armchairs of the master and the mistress, chairs down either side for
    #    guests, the cabinets
    h.item("furniture/altar-table", 0, F, -zi + 0.25, 0, 1)
    h.item("tools/scroll", 0, F + 0.94, -zi + 0.25, 0, 1, solid=False)
    for i, x in enumerate((-0.6, 0.6)): h.item("tools/candlestick", x, F + 0.94, -zi + 0.25, 0, i + 1, solid=False)
    h.item("furniture/plain-table", 0, F, -9.35, 0, 1, materials={"wood": "lacquer-red"})
    for i, x in enumerate((-1.25, 1.25)):
        h.item("furniture/horseshoe-chair", x, F, -9.35, 0, i + 1, markers=["seat"])
        sit(h, f"hall seat {i + 1}", x, F + 0.45, -9.35, -Q)
    for i, (x, z, yaw) in enumerate(((-2.55, -8.4, Q), (-2.55, -7.5, Q), (2.55, -8.4, -Q), (2.55, -7.5, -Q))):
        h.item("furniture/horseshoe-chair", x, F, z, yaw, i + 3, markers=["seat"])
        sit(h, f"guest seat {i + 1}", x, F + 0.45, z, yaw - Q)
    for i, x in enumerate((-2.35, 2.35)): h.item("furniture/chinese-cabinet", x, F, -zi + 0.3, 0, i + 1)
    # -- THE MASTER'S ROOM (east, the side of honour): the kang -- the brick bed warmed by the stove's flue -- under the
    #    lattice windows, the kang table on it; the canopy bed, the cabinets
    K = 0.6
    h.box("kang", 4.3, zm - 1.8, xi, zm - 0.1, F, K - F)
    h.item("furniture/low-table", 6.4, K, zm - 0.95, 0, 1, params={"r": 0.35, "h": 0.3})
    sit(h, "kang place 1", 5.6, K, zm - 0.95, 0)
    sit(h, "kang place 2", 7.2, K, zm - 0.95, PI)
    h.item("furniture/chinese-bed", xi - 0.72, F, -9.15, -Q, 1)
    for i, x in enumerate((4.15, 5.25)): h.item("furniture/chinese-cabinet", x, F, -zi + 0.3, 0, i + 3)
    # -- THE STUDY (west): the desk under the window, the chair behind it, the cabinets of books, the screen
    h.item("furniture/plain-table", -6.0, F, zm - 0.65, PI, 2)
    h.item("furniture/horseshoe-chair", -6.0, F, zm - 1.55, 0, 7, markers=["seat"])
    sit(h, "study seat", -6.0, F + 0.45, zm - 1.55, -Q)
    for i, x in enumerate((-6.4, -5.5)): h.item("tools/book", x, F + 0.79, zm - 0.7, 0, i + 1, solid=False)
    for i, x in enumerate((-4.5, -5.6, -6.7)): h.item("furniture/chinese-cabinet", x, F, -zi + 0.3, 0, i + 5)
    h.item("furniture/folding-screen", -xi + 0.2, F, -8.3, Q, 1)
    # -- THE EAST WING: the elder son's room (bed, cabinet, a low table and stool); the kitchen -- the stove against
    #    the outer wall, the pot on it, the table, the water jars and the bucket
    h.item("furniture/chinese-bed", xi - 0.72, F, -3.1, -Q, 2)
    h.item("furniture/chinese-cabinet", xi - 0.3, F, -0.55, -Q, 8)
    h.item("furniture/low-table", 6.3, F, -0.75, 0, 2, params={"r": 0.35})
    h.item("furniture/stool", 6.3, F, -1.35, 0, 1, markers=["seat"])
    sit(h, "east room seat", 6.3, F + 0.38, -1.35, -Q)
    h.box("stove", xi - 1.0, 0.6, xi, 2.2, F, 0.8)
    h.add("stove fire", {"type": "marker", "role": "fire", "at": [at(xi - 0.5, 0.85, 1.4)], "data": {"r": 0.2, "h": 0.25}})
    h.item("tableware/cooking-pot", xi - 0.5, 0.85, 1.1, 0, 1, solid=False)
    h.item("furniture/kitchen-table", 6.5, F, zx - 0.5, 0, 1)
    for i, x in enumerate((xi - 0.3, xi - 0.8)): h.item("tools/storage-jar", x, F, zx - 0.35, 0, i + 1)
    h.item("tools/bucket", xi - 0.3, F, 2.6, 0, 1)
    # -- THE WEST WING: the daughters' room (the kang along the outer wall, its table, a cabinet); the store
    h.box("kang 2", -xi, zw + 0.1, -xi + 1.7, -0.1, F, K - F)
    h.item("furniture/low-table", -xi + 0.85, K, -2.3, 0, 3, params={"r": 0.35, "h": 0.3})
    sit(h, "west kang place", -xi + 0.85, K, -3.1, -Q)
    h.item("furniture/chinese-cabinet", -6.1, F, -0.4, PI, 9)
    for i, z in enumerate((0.5, 1.0, 1.5, 2.0)): h.item("tools/storage-jar", -xi + 0.3, F, z + 0.3, 0, i + 3)
    for i, x in enumerate((-7.6, -7.0)): h.item("tools/sack-standing", x, F, zx - 0.35, 0, i + 1)
    h.item("tools/basket", -6.2, F, zx - 0.35, 0, 1)
    h.item("tools/crate", -6.3, F, 0.45, 0, 1)
    # -- THE SOUTH ROW: the guest room (the table and its four chairs, a cabinet), the servants' room (their beds, a
    #    chest); the gate passage
    h.item("furniture/plain-table", -4.25, F, 8.8, 0, 3, materials={"wood": "lacquer-red"})
    for i, (x, z, yaw) in enumerate(((-4.75, 7.9, 0), (-3.75, 7.9, 0), (-4.75, 9.7, PI), (-3.75, 9.7, PI))):
        h.item("furniture/horseshoe-chair", x, F, z, yaw, i + 9, markers=["seat"])
        sit(h, f"guest room seat {i + 1}", x, F + 0.45, z, yaw - Q)
    h.item("furniture/chinese-cabinet", -xi + 0.3, F, 8.8, Q, 10)
    for i, x in enumerate((2.3, 4.6)): h.item("furniture/pallet", x, F, zi - 0.45, 0, i + 1, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", xg - 0.4, F, 8.3, -Q, 1)
    # -- THE COURT: the fish jar, the pots of pomegranate and oleander at the corners of the paths
    h.item("tools/storage-jar", 2.4, F, -1.6, 0, 9)
    for i, (x, z) in enumerate(((-1.6, -3.4), (1.6, -3.4), (-1.6, 2.4), (1.6, 2.4))): h.item("tools/flowerpot", x, F, z, 0, i + 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(xg + (xi - xg) / 2, 0, D / 2 - T / 2)], "data": {"w": 1.8, "h": 2.6}})
    rules = [
        {"parts": "kind:glass", "pattern": "painted/lattice", "palette": "chinese-lattice", "scale": 3, "_about": "the lattice windows, papered"},
        {"parts": ["main roof", "wing roof east", "wing roof west", "south roof", "chuihuamen roof"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "slate"},
        {"parts": ["main roof", "wing roof east", "wing roof west", "south roof"], "side": "in", "pattern": "timber/boards", "palette": "pine", "_about": "the rafters and the boards under the tiles"},
        {"parts": ["main front", "east wing front", "west wing front", "south front"], "pattern": "materials/lacquer", "palette": "lacquer-red", "_about": "the timber fronts, lacquered"},
        {"parts": ["columns", "chuihuamen posts"], "pattern": "materials/lacquer", "palette": "lacquer-red"},
        {"parts": ["chuihuamen roof"], "pattern": "painted/caihua", "palette": "caihua", "_about": "the festooned gate, painted"},
        {"parts": "spirit screen", "pattern": "painted/cloud scroll", "palette": "marble-grey", "scale": 2, "_about": "the screen's carved brick"},
        {"parts": ["walls", "cross wall", "cross wall west", "cross wall east", "main roof", "wing roof east", "wing roof west", "south roof"], "surface": "wall", "side": "out", "pattern": "stone/brick", "palette": "hutong-brick", "_about": "grey brick to the lane and the gables"},
        {"parts": ["walls", "cross wall", "cross wall west", "cross wall east"], "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the rooms' side, plastered"},
        {"parts": "court", "pattern": "floors/basketweave", "palette": "hutong-brick", "_about": "grey brick paving"},
        {"parts": ["hall floor", "floors"], "pattern": "floors/flagstones", "palette": "slate", "_about": "square grey tiles"},
        {"parts": ["kang", "kang 2", "stove"], "pattern": "stone/brick", "palette": "hutong-brick"},
        {"parts": ["hall wall west", "hall wall east", "east wing end", "west wing end", "east wing wall", "west wing wall", "south row wall", "gate passage wall"],
         "pattern": "stone/plaster", "palette": "plaster-white"},
    ]
    return h, rules, dict(name="Siheyuan", era="1400-1900", region="China (Ming and Qing)",
                          about="the courtyard house of the north: four halls round a court behind grey walls blind to the lane, "
                                "the gate at the south-east corner, the spirit screen across the front yard, the festooned gate "
                                "into the inner court -- the main hall to the north with the ancestors' altar, the master's "
                                "room with its kang and the study either side; the sons' room and the kitchen in the east wing, "
                                "the daughters' room and the store in the west; the guest room and the servants' in the south "
                                "row; lattice fronts lacquered red, grey tube-tiled gables")


# =====================================================================================================================
def domus():
    W, D, T, H, HP = 14.0, 24.0, 0.45, 4.4, 3.0      # the walls' height, the front block's partitions' (under its sloping roof)
    xi, zi = W / 2 - T, D / 2 - T                     # 6.55, 11.55 inside
    xa, xf, zs, zb, zr = 3.5, 1.0, 8.5, -1.5, -5.0    # the atrium's sides, the fauces', the shops' backs, the atrium's back, the peristyle's front
    zc = (2.5, 5.5)                                   # the cubicula's and the alae's partitions
    IMP = (-1.5, 2.0, 1.5, 6.0)                       # the impluvium, under the compluvium
    PER = (-4.6, -10.25, 4.6, -6.75)                  # the peristyle's garden, under its opening
    F = 0.05
    h = House(items="items/")
    # -- the walls: blind to the street but for the fauces' door and the two shops' wide openings; plaster over rubble
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(0.0, 1.3, 0, 2.9), front(-3.8, 3.0, 0, 2.9), front(3.8, 3.0, 0, 2.9))},
          about="rubble faced in plaster, blind to the street: the fauces' door, the shops' wide openings")
    # -- THE FRONT BLOCK: the fauces between the two shops (each open only to the street), the atrium, a cubiculum on
    #    either side twice over, the alae open to it at the back
    h.part_x(-xf, zs, zi, 0, HP, name="fauces wall west")
    h.part_x(xf, zs, zi, 0, HP, name="fauces wall east")
    h.part_z(zs, -xi, -xf, 0, HP, name="shop wall west")
    h.part_z(zs, xf, xi, 0, HP, name="shop wall east")
    for sx, side in ((1, "east"), (-1, "west")):
        h.part_x(sx * xa, zc[0], zs, 0, HP, doors=[(zc[1] + zs) / 2, sum(zc) / 2], name=f"atrium wall {side}")
        for i, z in enumerate(zc): h.part_z(z, *sorted((sx * xa, sx * xi)), 0, HP, name=f"cubiculum wall {side} {i + 1}")
    # -- THE BACK RANGE: the tablinum open both to the atrium and to the peristyle, the triclinium west, the kitchen east
    h.part_z(zb, -xi, xi, 0, H, windows=[(0.0, 3.6, 0, 3.4)], doors=[(-4.3, 0.9)], name="tablinum front")
    h.part_z(zr, -xi, xi, 0, H, windows=[(0.0, 3.0, 0, 3.2), (-4.3, 2.0, 0, 2.8)], doors=[(4.3, 0.9)], name="peristyle front")
    h.part_x(-2.0, zr, zb, 0, H, name="triclinium wall")
    h.part_x(2.0, zr, zb, 0, H, name="kitchen wall")
    # -- the floors
    h.floors({"atrium floor": [(-xa, zb, xa, zs), (xa, zb, xi, zc[0]), (-xi, zb, -xa, zc[0]), (-xf, zs, xf, zi)],
              "cubicula floors": [(xa, zc[0], xi, zs), (-xi, zc[0], -xa, zs)],
              "tablinum floor": [(-2.0, zr, 2.0, zb)], "triclinium floor": [(-xi, zr, -2.0, zb)],
              "floors": [(2.0, zr, xi, zb), (-xi, zs, -xf, zi), (xf, zs, xi, zi)],
              "portico floor": [(-xi, -zi, xi, PER[1]), (-xi, PER[3], xi, zr), (-xi, PER[1], PER[0], PER[3]), (PER[2], PER[1], xi, PER[3])]}, 0, F)
    # -- THE ROOFS: the atrium's compluviate -- falling in from the walls to its opening, the rain into the impluvium --,
    #    the back range's tiled gable, the peristyle's portico compluviate too, its opening's edge on columns
    h.add("atrium roof", {"type": "roof", "form": "compluvium", "width": W, "length": zi + T - zb, "pitch": 25, "thickness": 0.25,
                          "top": [IMP[2] - IMP[0], IMP[3] - IMP[1]], "opening": [0, (IMP[1] + IMP[3]) / 2 - (zi + T + zb) / 2], "at": [at(0, H, (zi + T + zb) / 2)]})
    h.add("back roof", {"type": "roof", "form": "gable", "width": zb - zr + 0.12, "length": W, "pitch": 25, "overhang": 0.3, "at": [at(0, H, (zb + zr) / 2, Q)], "shell": 0.12})
    PT, PP = 0.2, 22
    drop = min(PER[1] + zi + T, zr - PER[3], PER[0] + W / 2) * math.tan(math.radians(PP))
    h.add("peristyle columns", {"type": "column", "radius": 0.15, "height": round(H - drop - PT, 3), "sides": 12,
                                "at": [at(x, 0, z) for x in (-4.6, -1.53, 1.53, 4.6) for z in (PER[1], PER[3])] + [at(x, 0, (PER[1] + PER[3]) / 2) for x in (PER[0], PER[2])]})
    h.add("peristyle roof", {"type": "roof", "form": "compluvium", "width": W, "length": zr + zi + T, "pitch": PP, "thickness": PT,
                             "top": [PER[2] - PER[0], PER[3] - PER[1]], "opening": [0, (PER[1] + PER[3]) / 2 - (zr - zi - T) / 2], "at": [at(0, H, (zr - zi - T) / 2)]})
    for name, (x0, z0, x1, z1) in (("front interior", (-xi, zb, xi, zi)), ("back interior", (-xi, zr, xi, zb))):
        h.add(name, {"type": "interior", "plan": {"rect": [x1 - x0, z1 - z0]}, "height": H, "at": [at((x0 + x1) / 2, 0, (z0 + z1) / 2)]})
    # -- THE ATRIUM: the impluvium -- its marble kerb and the water in it --, the marble table (cartibulum) behind it, the
    #    strongbox (arca) by the tablinum; the household shrine (lararium) in the west ala, the cupboard of the
    #    ancestors' masks in the east
    x0, z0, x1, z1 = IMP
    h.box("impluvium water", x0, z0, x1, z1, F, 0.08)
    h.add("impluvium kerb", {"type": "box", "width": x1 - x0, "length": 0.2, "height": 0.25, "at": [at(0, F, z0 + 0.1), at(0, F, z1 - 0.1)]})
    h.add("impluvium kerb 2", {"type": "box", "width": 0.2, "length": z1 - z0 - 0.4, "height": 0.25, "at": [at(x0 + 0.1, F, (z0 + z1) / 2), at(x1 - 0.1, F, (z0 + z1) / 2)]})
    h.item("furniture/roman-table", 0, F, 1.0, 0, 1)
    h.item("tableware/krater", 0, F + 0.7, 1.0, 0, 1, solid=False)
    h.item("furniture/strongbox", 2.8, F, zb + 0.35, 0, 1)
    h.box("lararium", -xi, 0.1, -xi + 0.5, 1.1, F, 1.0)
    h.item("tools/frog-lamp", -xi + 0.25, F + 1.0, 0.6, Q, 1, solid=False)
    h.item("tools/patera", -xi + 0.25, F + 1.0, 0.25, Q, 1, solid=False)
    h.item("furniture/cupboard", xi - 0.28, F, 0.5, -Q, 1)
    # -- THE CUBICULA: a bed against the outer wall, a lamp on its tripod by the door
    for sx in (1, -1):
        for i, z in enumerate(((zc[1] + zs) / 2, sum(zc) / 2)):
            k = (2 if sx < 0 else 0) + i + 1
            h.item("furniture/roman-couch", sx * (xi - 0.55), F, z, -sx * Q, k)
            zt = zc[1] + 0.45 if i == 0 else zc[0] + 0.45
            h.item("furniture/tripod-table", sx * (xa + 0.5), F, zt, 0, k, params={"r": 0.25})
            h.item("tools/frog-lamp", sx * (xa + 0.5), F + 0.72, zt, 0, k + 1, solid=False)
    # -- THE TABLINUM: the master's office between the two courts -- his curule chair at the table, the cupboard of scrolls
    h.item("furniture/roman-table", 1.2, F, -3.3, 0, 2)
    h.item("tools/scroll", 1.2, F + 0.7, -3.3, 0, 1, solid=False)
    h.item("furniture/curule-seat", 1.2, F, -2.6, PI, 1, markers=["seat"])
    sit(h, "tablinum seat", 1.2, F + 0.55, -2.6, Q)
    h.item("furniture/cupboard", -1.7, F, -3.3, Q, 2)
    # -- THE TRICLINIUM: the three couches round the table, open to the peristyle -- the middle one (the place of
    #    honour) facing the door
    h.item("furniture/roman-couch", -4.3, F, zb - 0.6, PI, 5)
    h.item("furniture/roman-couch", -xi + 0.55, F, -3.6, Q, 6)
    h.item("furniture/roman-couch", -2.6, F, -3.6, -Q, 7)
    h.item("furniture/roman-table", -4.3, F, -3.45, 0, 3)
    h.item("tableware/krater", -4.3, F + 0.7, -3.45, 0, 2, solid=False)
    # -- THE KITCHEN: the masonry hearth bench against the outer wall, the pot on it; the amphorae, the quern, the table
    h.box("kitchen hearth", xi - 0.9, -4.6, xi, -2.0, F, 0.8)
    h.add("kitchen fire", {"type": "marker", "role": "fire", "at": [at(xi - 0.45, 0.85, -3.3)], "data": {"r": 0.2, "h": 0.25}})
    h.item("tableware/cooking-pot", xi - 0.45, 0.85, -3.0, 0, 1, solid=False)
    for i, z in enumerate((-4.5, -4.0, -3.5, -3.0)): h.item("tools/transport-amphora", 2.3, F, z, 0, i + 1)
    h.item("tools/quern", 3.2, F, -4.4, 0, 1)
    h.item("furniture/roman-table", 3.8, F, -2.2, 0, 4)
    # -- THE SHOPS: a thermopolium west -- the counter across behind its opening, the jars behind --, a bakery east
    h.box("counter", -5.6, 9.6, -2.0, 10.1, F, 0.95)
    for i, x in enumerate((-5.6, -5.1, -4.6, -4.1)): h.item("tools/transport-amphora", x, F, zs + 0.3, 0, i + 5)
    h.item("furniture/stool", -3.0, F, 9.1, 0, 1, markers=["seat"])
    sit(h, "shopkeeper", -3.0, F + 0.38, 9.1, -Q)
    for i, x in enumerate((2.6, 4.2)): h.item("tools/quern", x, F, 9.4, 0, i + 2)
    for i, x in enumerate((5.6, 6.1)): h.item("tools/sack-standing", x, F, zs + 0.45, 0, i + 1)
    h.item("furniture/kitchen-table", 3.4, F, zi - 0.9, 0, 1)
    # -- THE PERISTYLE: the garden in the middle, its fountain and its pots; the table and chairs in the east walk
    h.box("garden", PER[0] + 0.15, PER[1] + 0.15, PER[2] - 0.15, PER[3] - 0.15, F, 0.15)
    h.add("fountain", {"type": "column", "radius": 0.55, "height": 0.45, "sides": 16, "at": [at(0, F + 0.15, (PER[1] + PER[3]) / 2)]})
    for i, (x, z) in enumerate(((-3.6, -9.6), (3.6, -9.6), (-3.6, -7.4), (3.6, -7.4))): h.item("tools/flowerpot", x, F + 0.15, z, 0, i + 1)
    h.item("furniture/roman-table", 5.6, F, -8.5, 0, 5)
    for i, (z, yaw) in enumerate(((-7.85, PI), (-9.15, 0))):
        h.item("furniture/curule-seat", 5.6, F, z, yaw, i + 2, markers=["seat"])
        sit(h, f"peristyle seat {i + 1}", 5.6, F + 0.55, z, yaw - Q)
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, 0, D / 2 - T / 2)], "data": {"w": 1.3, "h": 2.9}})
    trib = ["fauces wall west", "fauces wall east", "shop wall west", "shop wall east", "atrium wall east", "atrium wall west",
            *[f"cubiculum wall {s} {i}" for s in ("east", "west") for i in (1, 2)], "tablinum front", "peristyle front", "triclinium wall", "kitchen wall"]
    rules = [
        {"parts": ["atrium roof", "back roof", "peristyle roof"], "surface": "roof", "pattern": "roofs/coppi", "palette": "terracotta"},
        {"parts": ["atrium roof", "peristyle roof", "back roof"], "pattern": "timber/boards", "palette": "oak", "_about": "the rafters under the tiles"},
        {"parts": "walls", "side": "out", "pattern": "stone/plaster", "palette": "plaster-white", "_about": "to the street"},
        {"parts": ["walls", *trib], "surface": "wall", "above": 2.2, "below": 2.6, "pattern": "ornament/guilloche", "palette": "marble-bw", "scale": 2.667, "align": "above", "_about": "a painted guilloche"},
        {"parts": ["walls", *trib], "surface": "wall", "below": 0.9, "pattern": "stone/plaster", "palette": "plaster-ochre", "_about": "the dado"},
        {"parts": ["walls", *trib], "pattern": "stone/plaster", "palette": "plaster-red", "_about": "Pompeian red"},
        {"parts": "tablinum floor", "surface": "floor", "at": [0, (zr + zb) / 2], "pattern": "mosaic/emblem lions", "scale": 1.0},
        {"parts": "tablinum floor", "pattern": "mosaic/bw meander"},
        {"parts": "triclinium floor", "surface": "floor", "at": [-4.3, -3.45], "pattern": "mosaic/emblem nemean", "scale": 1.1, "_about": "an emblema under the table"},
        {"parts": "triclinium floor", "pattern": "mosaic/bw scales"},
        {"parts": "atrium floor", "pattern": "mosaic/tessellatum plain"},
        {"parts": "cubicula floors", "pattern": "mosaic/bw hexagons"},
        {"parts": "portico floor", "pattern": "mosaic/bw chequer"},
        {"parts": "floors", "pattern": "floors/terracotta", "palette": "terracotta", "_about": "opus signinum"},
        {"parts": "garden", "surface": "floor", "above": 0.15, "pattern": "materials/grass", "palette": "lawn"},
        {"parts": ["garden", "lararium", "counter", "kitchen hearth"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["impluvium kerb", "impluvium kerb 2", "fountain", "peristyle columns"], "pattern": "stone/marble", "palette": "carrara"},
        {"parts": "impluvium water", "color": "#4d7d8c", "accent": "#3f6c7a"},
    ]
    return h, rules, dict(name="Domus", era="-200-400", region="the Roman world",
                          about="the Roman town house as at Pompeii: blind to the street but for its door and the two shops let "
                                "out on either side, the fauces into the atrium -- its roof falling in to the compluvium, the "
                                "rain into the impluvium; the marble table, the strongbox, the household shrine, the "
                                "cubicula -- the tablinum open through to the peristyle, the triclinium of three couches "
                                "round their table, the kitchen; the colonnaded garden behind with its fountain")


# =====================================================================================================================
def courtyard_house():
    W, T, F, SL = 14.0, 0.5, 0.05, 0.2
    xi = W / 2 - T                                    # 6.5 inside, both ways
    C, TC = 3.5, 0.3                                  # the court's walls' line (+-C), their thickness
    c = C - TC / 2                                    # 3.35: the court's own edge
    run, steps = 0.26, 18
    Y1 = F + steps * 0.19                             # 3.47: the terraces' and the upper rooms' floor
    PH = Y1 - SL - F                                  # the ground storey's walls under the slab
    TOP = 7.0                                         # the upper rooms' roof slab
    sx, sz0 = -5.45, 2.55                             # the stair against the west wall: x -6.45..-5.45, climbing -z
    sz1 = sz0 - steps * run
    hz = sz1 + hole_len(SL, run)                      # the terrace open over it from sz1 to hz
    xp, xv, zv = 2.0, 3.5, 5.6                        # the passage's west wall, the vestibule's, the door between them
    xw = -2.5                                         # the iwan's west wall
    h = House(items="items/")
    # -- the outer walls: plain and blind to the lane but for the door and a slit high up, plastered ochre; the upper
    #    storey over the north range only, the flat roofs of the other three walked on in the evening behind parapets
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, W]}, "thickness": T, "height": Y1, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(5.0, 1.1, 0, 2.3), front(-4.5, 0.4, 2.0, 2.6))},
          about="blind to the lane: the door off-centre at the corner, a slit high in the guest room")
    h.add("upper walls", {"type": "enclosure", "plan": {"rect": [W, xi + T - C]}, "thickness": T, "height": TOP + 0.2 + 0.8 - Y1, "openings": [], "glass": False,
                          "at": [at(0, Y1, -(xi + T + C) / 2)],
                          "faces": faces(front(-5.0, 0.9, 0, 2.1), front(5.0, 0.9, 0, 2.1), front(-2.4, 1.2, 0.9, 2.4), front(2.4, 1.2, 0.9, 2.4),
                                         back(-3.0, 0.5, 1.5, 2.2), back(3.0, 0.5, 1.5, 2.2))},
          about="the upper rooms over the north range: their doors off the terraces, windows on the court, small ones on the lane")
    # -- the ground floors (first: the walls below stand on them)
    h.floors({"court floor": [(-c, -c, c, c)], "qa'a floor": [(-C, -xi, C, -C)], "iwan floor": [(xw, C, xp, xi)],
              "floors": [(-xi, -xi, -C, C), (C, -xi, xi, C), (-xi, C, xw, xi), (xp, C, xi, xi)]}, 0, F)
    # -- THE COURT'S WALLS, tiled to the dado: the qa'a's door and windows north, the iwan's great opening south between
    #    the guest room's door and the passage's, the kitchen's east, the stair hall's west
    h.part_z(-C, -xi, xi, F, PH, doors=[(0.0, 1.2), (-4.5, 0.9), (5.0, 0.9)], windows=[(-2.2, 1.2, 0.9, 2.4), (2.2, 1.2, 0.9, 2.4)], t=TC, name="north court wall")
    h.part_z(C, -C, C, F, PH, doors=[(-3.0, 0.9), (2.75, 1.1)], windows=[((xw + xp) / 2, 4.0, 0, 3.0)], t=TC, name="south court wall")
    h.part_x(C, -C, C, F, PH, doors=[0.8], windows=[(-2.0, 1.2, 0.9, 2.4)], t=TC, name="east court wall")
    h.part_x(-C, -C, C, F, PH, doors=[2.0], windows=[(-1.0, 1.2, 0.9, 2.4)], t=TC, name="west court wall")
    # -- the partitions: the qa'a between the store and the bath; the guest room, the iwan, the passage and the vestibule
    #    along the south -- the bent way in: the door, the vestibule, a turn west into the passage, a turn north into the
    #    court, so that no one in the lane sees in
    h.part_x(-C, -xi, -C, F, PH, name="qa'a wall west")
    h.part_x(C, -xi, -C, F, PH, name="qa'a wall east")
    h.part_x(xw, C, xi, F, PH, name="iwan wall")
    h.part_x(xp, C, xi, F, PH, name="passage wall")
    h.part_x(xv, C, xi, F, PH, doors=[zv], name="vestibule wall")
    h.part_z(C, xv, xi, F, PH, name="kitchen end wall")
    h.part_z(C, -xi, -C, F, PH, name="stair hall end wall")
    h.part_x(0.0, -xi, -C - 0.5, Y1, TOP - Y1, doors=[-5.25], name="upper wall")
    # -- the slab over the ground storey -- the upper rooms' floor and the terraces, open over the court and
    #    the flight; the upper rooms' roof
    h.floors({"upper floor": [(-xi, -xi, xi, -C - 0.5)], "terrace": tiles(-xi, -C - 0.5, xi, xi, [(-c, -c, c, c), (sx - 1.0, sz1, sx, hz)])}, Y1 - SL, SL)
    h.box("roof", -xi, -xi, xi, -C - 0.5, TOP, 0.2)
    h.add("flight", flight(sx, F, sz0, Q, 1.0, Y1 - F, run), about="one straight flight up the west range, onto the terrace")
    PA = 1.0
    h.box("parapet south", -W / 2, xi, W / 2, W / 2, Y1, PA)
    for s_, name in ((1, "east"), (-1, "west")): h.box(f"parapet {name}", min(s_ * xi, s_ * W / 2), -C, max(s_ * xi, s_ * W / 2), xi, Y1, PA)
    h.box("court parapet south", -C - TC / 2, c, C + TC / 2, C + TC / 2, Y1, PA)
    h.box("court parapet east", c, -C, C + TC / 2, c, Y1, PA)
    h.box("court parapet west", -C - TC / 2, -C, -c, c, Y1, PA)
    h.box("stair guard", sx, sz1, sx + 0.06, hz, Y1, PA)
    h.box("stair guard end", sx - 1.0, hz, sx + 0.06, hz + 0.06, Y1, PA)
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * xi]}, "hole": {"rect": [2 * c, 2 * c]}, "height": Y1, "at": [at(0, 0, 0)]})
    h.add("upper interior", {"type": "interior", "plan": {"rect": [2 * xi, xi - C - 0.5]}, "height": TOP - Y1, "at": [at(0, Y1, -(xi + C + 0.5) / 2)]})
    # -- THE COURT: the fountain in the middle in its tiled basin, the roses in their pots at the corners
    h.add("fountain", {"type": "column", "radius": 0.8, "height": 0.45, "sides": 8, "at": [at(0, F, 0)]})
    h.add("jet", {"type": "column", "radius": 0.12, "height": 0.5, "sides": 8, "at": [at(0, F + 0.45, 0)]})
    for i, (x, z) in enumerate(((-2.6, -2.6), (2.6, -2.6), (-2.6, 2.4), (2.6, 2.4))):
        h.item("tools/flowerpot", x, F, z, 0, i + 1, params={"plant": "items/flowers/rose"})   # (the damask rose)
    # -- THE QA'A: the reception room, divans round three walls, the tray on its stand before the middle one
    h.item("furniture/divan", 0, F, -xi + 0.42, 0, 1, params={"L": 2.4})
    sit(h, "qa'a place 1", 0, F + 0.36, -xi + 0.45, -Q)
    for i, s_ in enumerate((1, -1)):
        h.item("furniture/divan", s_ * (C - 0.48), F, -5.0, -s_ * Q, i + 2, params={"L": 1.8})
        sit(h, f"qa'a place {i + 2}", s_ * (C - 0.48), F + 0.36, -5.0, PI if s_ > 0 else 0)
    h.item("furniture/low-table", 0, F, -5.05, 0, 1, params={"r": 0.4})
    h.item("tableware/kettle", 0, F + 0.4, -5.05, 0, 1, solid=False)
    # -- THE IWAN: open to the court on the south, in the shade -- the summer sitting room, its divans and its tray
    xm = (xw + xp) / 2
    h.item("furniture/divan", xm, F, xi - 0.42, PI, 4, params={"L": 2.4})
    sit(h, "iwan place 1", xm, F + 0.36, xi - 0.45, Q)
    h.item("furniture/divan", xw + 0.48, F, 5.2, Q, 5, params={"L": 1.8})
    sit(h, "iwan place 2", xw + 0.48, F + 0.36, 5.2, 0)
    h.item("furniture/low-table", xm + 0.2, F, 5.15, 0, 2, params={"r": 0.4})
    # -- THE GUEST ROOM (south-west): two beds of mattresses, the chest, the hamper; THE VESTIBULE: the stone bench
    for i, x in enumerate((-5.4, -3.5)): h.item("furniture/pallet", x, F, xi - 0.45, 0, i + 1, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", -xi + 0.3, F, 4.4, Q, 1)
    h.box("bench", xi - 0.5, 3.7, xi, 5.0, F, 0.45)
    sit(h, "doorkeeper", xi - 0.25, F + 0.45, 4.3, PI)
    # -- THE KITCHEN (east): the hearth against the outer wall, the pot on it, the jars, the table, the quern; THE BATH
    #    off it: the basin of hot water, the bucket and the jug
    h.box("kitchen hearth", xi - 0.8, -3.2, xi, -1.4, F, 0.8)
    h.add("kitchen fire", {"type": "marker", "role": "fire", "at": [at(xi - 0.4, F + 0.8, -2.3)], "data": {"r": 0.2, "h": 0.25}})
    h.item("tableware/cooking-pot", xi - 0.4, F + 0.8, -2.0, 0, 1, solid=False)
    for i, z in enumerate((0.0, 0.6, 1.2)): h.item("tools/storage-jar", xi - 0.3, F, z, 0, i + 1)
    h.item("furniture/kitchen-table", 4.8, F, 2.6, 0, 1)
    h.item("tools/quern", 4.3, F, -1.0, 0, 1)
    h.box("bath basin", xi - 0.9, -xi, xi, -5.4, F, 0.6)
    h.item("tools/bucket", 4.3, F, -6.1, 0, 1)
    h.item("tableware/jug", 4.9, F, -6.15, 0, 1)
    # -- THE STAIR HALL (west) and the store behind it: the jars under the flight's head, the sacks
    for i, z in enumerate((-2.9, -2.3)): h.item("tools/storage-jar", -xi + 0.3, F, z, 0, i + 4)
    for i, x in enumerate((-6.1, -5.5)): h.item("tools/sack-standing", x, F, -6.1, 0, i + 1)
    h.item("tools/storage-jar", -4.0, F, -6.1, 0, 6)
    # -- THE UPPER ROOMS: the family's, over the qa'a -- the mattresses, the chests, the cradle
    for i, x in enumerate((-4.0, -1.8, 1.8, 4.0)): h.item("furniture/pallet", x, Y1, -xi + 0.45, 0, i + 3, params={"l": 1.9, "w": 0.8})
    h.item("furniture/cassone", -xi + 0.36, Y1, -5.2, Q, 1)
    h.item("furniture/plank-chest", xi - 0.3, Y1, -5.4, -Q, 2)
    h.item("furniture/cradle", 2.4, Y1, -4.65, 0, 1)
    h.ways([(sx - 0.5, F, sz0 + 0.45, 0), (sx - 0.5, Y1, sz1 - 0.45, 0), (-5.0, Y1, -4.6, 1), (5.0, Y1, -4.6, 1)])
    h.add("door", {"type": "marker", "role": "door", "at": [at(5.0, 0, W / 2 - T / 2)], "data": {"w": 1.1, "h": 2.3}})
    court_walls = ["north court wall", "south court wall", "east court wall", "west court wall"]
    parapets = ["parapet south", "parapet east", "parapet west", "court parapet south", "court parapet east", "court parapet west", "stair guard", "stair guard end"]
    rules = [
        {"parts": ["walls", "upper walls"], "side": "out", "pattern": "stone/plaster", "palette": "plaster-ochre"},
        {"parts": court_walls, "surface": "wall", "below": 1.2, "pattern": "tiles/zellige star", "palette": "zellige", "_about": "the dado of zellige round the court"},
        {"parts": court_walls, "surface": "wall", "above": 2.8, "pattern": "ornament/arabesque border", "_about": "the carved plaster band under the eaves"},
        {"parts": "fountain", "pattern": "ornament/zellige 8", "palette": "zellige"},
        {"parts": "court floor", "pattern": "floors/checker", "palette": "marble-bw", "_about": "marble flags"},
        {"parts": ["qa'a floor", "iwan floor", "upper floor"], "pattern": "carpets/medallion", "palette": "kashan"},
        {"parts": ["floors", "terrace"], "pattern": "floors/terracotta", "palette": "terracotta"},
        {"parts": "flight", "pattern": "stone/ashlar fine", "palette": "limestone"},
        {"parts": ["walls", "upper walls", *court_walls, *parapets, "roof"], "pattern": "stone/plaster", "palette": "plaster-ochre"},
        {"parts": ["kitchen hearth", "bath basin", "bench", "jet"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["qa'a wall west", "qa'a wall east", "iwan wall", "passage wall", "vestibule wall", "kitchen end wall", "stair hall end wall", "upper wall"],
         "pattern": "stone/plaster", "palette": "plaster-white"},
    ]
    return h, rules, dict(name="Courtyard house", era="700-1900", region="the Islamic world: Damascus, Cairo, Fez",
                          about="the courtyard house: blind walls to the lane, the bent way in -- the vestibule with its bench, the "
                                "passage, the turn into the court -- and the court with its fountain and its roses, its "
                                "walls tiled to the dado: the qa'a of divans round the tray to the north, the iwan open to the "
                                "court in the shade to the south, the kitchen and the bath to the east, the stair and the store to "
                                "the west; the family's rooms up over the qa'a, and the flat roofs walked on in the evening behind "
                                "their parapets")


# =====================================================================================================================
def haveli():
    W, T, F, SL = 15.0, 0.5, 0.05, 0.2
    xi = W / 2 - T                                    # 7.0 inside, both ways
    c, R, TR = 3.0, 4.5, 0.25                         # the court's edge (the columns' line), the rooms' walls behind the dalans, their thickness
    run, steps = 0.26, 18
    Y1 = F + steps * 0.19                             # 3.47: the upper floor
    Y2 = Y1 + steps * 0.19                            # 6.89: the roof terrace
    PH = Y1 - SL - F                                  # a storey's walls under the slab over them (both storeys the same)
    cA, cB, cE = -xi + 0.05, -xi + 1.05, -xi + 2.05   # the stair's two columns against the west wall
    f0 = 2.4; f1 = f0 - steps * run                   # flight 0 in A climbs -z from f0 to f1; flight 1 in B climbs back +z
    hl = hole_len(SL, run)
    h = House(items="items/")
    # -- the outer walls, two storeys and the roof's parapet: plain and rose-plastered, blind to the lane on the ground
    #    but for the gate, small windows above, the jharokhas -- carved oriels of red sandstone on their brackets -- out
    #    over the street either side of the gate
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, W]}, "thickness": T, "height": Y2 + 1.0, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(0.0, 1.8, 0, 2.8), front(-1.9, 0.7, Y1 + 0.9, Y1 + 2.3), front(1.9, 0.7, Y1 + 0.9, Y1 + 2.3),
                                   east(-3.0, 0.6, Y1 + 1.0, Y1 + 2.2), east(3.0, 0.6, Y1 + 1.0, Y1 + 2.2), west(0.0, 0.6, Y1 + 1.0, Y1 + 2.2),
                                   back(-4.0, 0.6, Y1 + 1.0, Y1 + 2.2), back(3.0, 0.6, Y1 + 1.0, Y1 + 2.2))},
          about="two storeys and the parapet: the gate, small windows on the upper floor")
    for i, x in enumerate((-3.6, 3.6)):
        h.add(f"jharokha {i + 1}", {"type": "box", "width": 1.8, "length": 0.7, "height": 2.2, "at": [at(x, Y1 + 0.75, W / 2 + 0.35)]})
        h.add(f"jharokha {i + 1} brackets", {"type": "box", "width": 0.25, "length": 0.6, "height": 0.5, "at": [at(x - 0.7, Y1 + 0.25, W / 2 + 0.3), at(x + 0.7, Y1 + 0.25, W / 2 + 0.3)]})
        h.add(f"jharokha {i + 1} roof", {"type": "roof", "form": "hip", "width": 2.2, "length": 1.0, "pitch": 30, "overhang": 0.05, "at": [at(x, Y1 + 2.95, W / 2 + 0.4)]})
    # -- the floors, then the walls on them
    h.floors({"court floor": [(-c, -c, c, c)], "dalan floor": tiles(-R, -R, R, R, [(-c, -c, c, c)]),
              "floors": [(-xi, R, xi, xi), (-xi, -xi, xi, -R), (R, -R, xi, R), (-xi, -R, -R, R)]}, 0, F)
    h.floors({"upper dalan": tiles(-R, -R, R, R, [(-c, -c, c, c)]),
              "upper floors": [(-xi, R, xi, xi), (-xi, -xi, xi, -R), (R, -R, xi, R), *tiles(-xi, -R, -R, R, [(cA, f1, cB, f1 + hl)])]}, Y1 - SL, SL)
    h.floors({"terrace": tiles(-xi, -xi, xi, xi, [(-c, -c, c, c), (cB, f0 - hl, cE, f0)])}, Y2 - SL, SL)
    # -- THE DALANS: the pillared verandahs round the court on both floors, the rooms behind them; the gallery's railing
    #    of jali round the court upstairs, the terrace's parapet over it
    cols = [at(x, 0, z) for x in (-c, c) for z in (-3.0, -1.0, 1.0, 3.0)] + [at(x, 0, z) for x in (-1.0, 1.0) for z in (-c, c)]
    h.add("columns", {"type": "column", "radius": 0.15, "height": PH, "sides": 12, "at": [[x, F, z, a] for x, _, z, a in cols]})
    h.add("upper columns", {"type": "column", "radius": 0.15, "height": PH, "sides": 12, "at": [[x, Y1, z, a] for x, _, z, a in cols]})
    for y, name, hh in ((Y1, "railing", 0.85), (Y2, "court parapet", 0.9)):
        h.add(name, {"type": "box", "width": 2 * c + 0.15, "length": 0.12, "height": hh, "at": [at(0, y, c + 0.06), at(0, y, -c - 0.06)]})
        h.add(f"{name} 2", {"type": "box", "width": 0.12, "length": 2 * c - 0.09, "height": hh, "at": [at(c + 0.06, y, 0), at(-c - 0.06, y, 0)]})
    for y, sto in ((F, ""), (Y1, "upper ")):
        up = sto != ""
        h.part_z(R, -xi, xi, y, PH, doors=[(0.0, 1.0)] if up else [(0.0, 1.6), -3.5, 3.5], windows=[(-4.5, 1.0, 0.9, 2.4), (4.5, 1.0, 0.9, 2.4)] if up else [(-5.6, 1.0, 0.9, 2.4), (5.6, 1.0, 0.9, 2.4)], t=TR, name=f"{sto}south range wall")
        h.part_z(-R, -xi, xi, y, PH, doors=[-4.0, 3.0] if up else [-4.0, 0.0, 4.0], windows=[(-1.0, 1.0, 0.9, 2.4), (5.5, 1.0, 0.9, 2.4)] if up else [(-2.2, 1.0, 0.9, 2.4), (2.2, 1.0, 0.9, 2.4)], t=TR, name=f"{sto}north range wall")
        h.part_x(R, -R, R, y, PH, doors=[0.0] if up else [2.2, -2.2], windows=[(-2.6, 1.0, 0.9, 2.4), (2.6, 1.0, 0.9, 2.4)] if up else [], t=TR, name=f"{sto}east range wall")
        h.part_x(-R, -R, R, y, PH, doors=[-3.4] if up else [3.4], t=TR, name=f"{sto}west range wall")
    h.part_x(-1.2, R, xi, F, PH, name="deorhi wall west")
    h.part_x(1.2, R, xi, F, PH, name="deorhi wall east")
    h.part_x(-1.5, -xi, -R, F, PH, name="puja wall west")
    h.part_x(1.5, -xi, -R, F, PH, name="puja wall east")
    h.part_z(0.0, R, xi, F, PH, name="east range divider")
    h.part_x(-1.5, -xi, -R, Y1, PH, name="upper bedroom wall")
    # -- the stair: a dog-leg up the west range, to the upper floor and on to the roof
    h.add("flight 0", flight(cB, F, f0, Q, 1.0, Y1 - F, run), about="a dog-leg stair: up column A toward the north...")
    h.add("flight 1", flight(cB, Y1, f1, -Q, 1.0, Y2 - Y1, run), about="...and back up column B onto the roof")
    h.box("guard", cB - 0.025, f0 - hl, cB + 0.025, f0, Y2, 1.0)
    h.box("guard end", cB, f0 - hl - 0.05, cE, f0 - hl, Y2, 1.0)
    h.box("guard 1", cA, f1 + hl, cB - 0.025, f1 + hl + 0.05, Y1, 1.0)
    h.ways([(cA + 0.5, F, f0 + 0.45, 0), (cA + 0.5, Y1, f1 - 0.45, 1), (cB + 0.5, Y1, f1 - 0.45, 1), (cB + 0.5, Y2, f0 + 0.55, 2)])
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * xi]}, "hole": {"rect": [2 * c, 2 * c]}, "height": Y2, "at": [at(0, 0, 0)]})
    # -- THE COURT (chowk): the tulsi in its altar in the middle, the water pots by the kitchen's door
    h.box("tulsi altar", -0.45, -0.45, 0.45, 0.45, F, 0.9)
    h.item("tools/flowerpot", 0, F + 0.9, 0, 0, 1, params={"plant": "items/flowers/lavender"}, solid=False)
    # -- THE GROUND FLOOR, the men's: the gate hall (deorhi); the baithak west -- the white mattress spread on the floor,
    #    the bolsters, the hookah's tray --; the merchant's office east (his low desk, the strongbox); the puja room on the
    #    axis at the back, the kitchen east of it and the store west; the grain store and the bath in the east range
    for i, x in enumerate((-5.6, -3.2)): h.item("furniture/divan", x, F, xi - 0.42, PI, i + 1, params={"L": 2.2})
    for i, x in enumerate((-5.6, -3.2)): sit(h, f"baithak place {i + 1}", x, F + 0.36, xi - 0.45, Q)
    h.item("furniture/low-table", -4.4, F, 5.6, 0, 1, params={"r": 0.35})
    h.item("furniture/low-table", 4.4, F, xi - 0.55, 0, 2, params={"r": 0.4, "h": 0.32})
    h.item("tools/book", 4.4, F + 0.32, xi - 0.55, 0, 1, solid=False)
    sit(h, "merchant's place", 4.4, F, 5.6, -Q)
    h.item("furniture/strongbox", 6.5, F, 5.6, -Q, 1)
    h.box("puja shelf", -1.3, -xi, 1.3, -xi + 0.45, F, 0.9)
    for i, x in enumerate((-0.6, 0.6)): h.item("tools/candlestick", x, F + 0.9, -xi + 0.22, 0, i + 1, solid=False)
    h.item("tools/flowerpot", 0, F + 0.9, -xi + 0.22, 0, 2, params={"plant": "items/flowers/rose"}, solid=False)
    sit(h, "puja place", 0, F, -5.6, Q)
    h.box("chulha", xi - 0.9, -6.6, xi, -5.4, F, 0.4)
    h.add("kitchen fire", {"type": "marker", "role": "fire", "at": [at(xi - 0.45, F + 0.4, -6.0)], "data": {"r": 0.18, "h": 0.2}})
    h.item("tableware/cooking-pot", xi - 0.45, F + 0.4, -5.75, 0, 1, solid=False)
    for i, x in enumerate((2.0, 2.5, 3.0)): h.item("tools/storage-jar", x, F, -xi + 0.3, 0, i + 1)
    h.item("tools/quern", 3.0, F, -5.2, 0, 1)
    for i, x in enumerate((2.6, 3.1)): h.item("tools/storage-jar", x, F, -3.95, 0, i + 4)
    for i, x in enumerate((-6.4, -5.8, -5.2)): h.item("tools/sack-standing", x, F, -xi + 0.3, 0, i + 1)
    h.item("tools/basket", -3.0, F, -xi + 0.3, 0, 1)
    for i, z in enumerate((1.0, 1.6, 2.2, 2.8, 3.4)): h.item("tools/sack-standing", xi - 0.3, F, z, 0, i + 4)
    h.box("bath basin", xi - 0.9, -R + 0.1, xi, -3.2, F, 0.5)
    h.item("tools/bucket", 5.8, F, -0.7, 0, 1)
    # -- THE UPPER FLOOR, the women's (zenana): the long room over the gate behind the jharokhas, its divans; the
    #    bedrooms -- the charpais, the chests, the cradle; charpais out in the gallery for the hot nights
    for i, x in enumerate((-3.6, 3.6)): h.item("furniture/divan", x, Y1, xi - 0.42, PI, i + 3, params={"L": 2.2})
    for i, x in enumerate((-3.6, 3.6)): sit(h, f"zenana place {i + 1}", x, Y1 + 0.36, xi - 0.45, Q)
    for i, x in enumerate((-5.6, -3.4, 0.0, 2.3, 4.6)):
        h.item("furniture/charpai", x, Y1, -xi + 0.5, 0, i + 1)
    for i, z in enumerate((-2.4, 2.0)): h.item("furniture/charpai", xi - 0.5, Y1, z, Q, i + 6)
    h.item("furniture/plank-chest", -xi + 0.3, Y1, -5.3, Q, 1)
    h.item("furniture/plank-chest", 6.6, Y1, -0.3, -Q, 2)
    h.item("furniture/cradle", 0.0, Y1, -5.25, 0, 1)
    h.item("furniture/charpai", 0.0, Y1, -3.75, 0, 8)
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, 0, W / 2 - T / 2)], "data": {"w": 1.8, "h": 2.8}})
    jh = [f"jharokha {i}" for i in (1, 2)]
    walls_in = [f"{s_}{n} range wall" for s_ in ("", "upper ") for n in ("south", "north", "east", "west")]
    rules = [
        {"parts": jh, "side": "out", "pattern": "panels/jali", "palette": "red-sandstone"},
        {"parts": [*jh, *[f"{j} brackets" for j in jh], *[f"{j} roof" for j in jh]], "pattern": "stone/ashlar fine", "palette": "red-sandstone"},
        {"parts": ["railing", "railing 2", "court parapet", "court parapet 2"], "pattern": "panels/jali", "palette": "red-sandstone", "_about": "the gallery's jali"},
        {"parts": ["columns", "upper columns"], "pattern": "stone/fluted", "palette": "red-sandstone"},
        {"parts": walls_in, "surface": "wall", "above": 2.6, "pattern": "painted/russian floral", "palette": "plaster-rose", "_about": "the painted band round the dalans"},
        {"parts": ["walls", *walls_in], "pattern": "stone/plaster", "palette": "plaster-rose"},
        {"parts": ["upper dalan", "upper floors", "terrace"], "surface": "ceiling", "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the slabs' undersides: the ceilings below"},
        {"parts": "court floor", "pattern": "floors/flagstones", "palette": "red-sandstone"},
        {"parts": ["dalan floor", "upper dalan"], "pattern": "floors/checker", "palette": "marble-bw"},
        {"parts": ["floors", "upper floors"], "pattern": "stone/plaster", "palette": "earth", "_about": "lime and earth"},
        {"parts": "terrace", "pattern": "floors/terracotta", "palette": "terracotta"},
        {"parts": ["flight 0", "flight 1"], "pattern": "stone/ashlar fine", "palette": "red-sandstone"},
        {"parts": ["tulsi altar", "puja shelf", "chulha", "bath basin"], "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["deorhi wall west", "deorhi wall east", "puja wall west", "puja wall east", "east range divider", "upper bedroom wall", "guard", "guard end", "guard 1"],
         "pattern": "stone/plaster", "palette": "plaster-white"},
    ]
    return h, rules, dict(name="Haveli", era="1400-1900", region="North India (Rajasthan, Gujarat, Delhi)",
                          about="the haveli: a merchant's house of two storeys round an open court (chowk), blind and plain to "
                                "the lane but for its carved oriels (jharokhas) over the gate -- the pillared verandahs (dalans) "
                                "round the court on both floors, the tulsi in its altar in the middle; the men's floor below "
                                "(the gate hall, the baithak's mattresses, the merchant's office and strongbox, the puja room, the "
                                "kitchen's chulha, the stores, the bath), the women's above (the room behind the jharokhas, the "
                                "bedrooms and their charpais), the dog-leg stair on up to the roof terrace walked on in the evening")


# =====================================================================================================================
def pueblo():
    D = 8.0
    L0, L1, L2 = (-6.0, 6.0), (-2.0, 6.0), (1.5, 6.0)            # the three levels' spans along x, stepping back eastward
    Y = (0.0, 2.85, 5.5)                                         # their floors: each roof the next one's yard
    HS = (2.6, 2.4, 2.2)                                         # their walls
    TS = (0.45, 0.4, 0.4)
    h = House(items="items/")
    # -- THE LEVELS: rooms of adobe stacked in terraces, each set back so its roof is the next one's yard and work place,
    #    the vigas -- the roof beams -- run out through the walls; small doors, the upper ones off the terraces
    ops = {0: faces(front(-4.0, 0.7, 0, 1.5), front(0.0, 0.4, 1.2, 1.6), west(1.8, 0.4, 1.2, 1.6)),
           1: faces(west(1.5, 0.7, 0, 1.5), west(-1.0, 0.4, 1.1, 1.5), front(-2.0, 0.4, 1.1, 1.5)),
           2: faces(west(0.0, 0.7, 0, 1.4), front(0.0, 0.4, 1.0, 1.4))}
    for k, ((x0, x1), y, hh, t) in enumerate(zip((L0, L1, L2), Y, HS, TS)):
        xm, w = (x0 + x1) / 2, x1 - x0
        h.add(f"level {k}", {"type": "enclosure", "plan": {"rect": [w, D]}, "thickness": t, "height": hh, "openings": [], "at": [at(xm, y, 0)], "glass": False, "faces": ops[k]})
        h.add(f"roof {k}", {"type": "roof", "form": "flat", "width": w, "length": D, "pitch": 0, "overhang": 0.0, "thickness": 0.25, "at": [at(xm, y + hh, 0)]})
        n = int((w - 2 * t) // 1.1)
        h.add(f"vigas {k}", {"type": "box", "width": 0.18, "length": D + 0.7, "height": 0.18, "solid": False,
                             "at": [at(round(x0 + t + 0.4 + i * (w - 2 * t - 0.8) / max(1, n - 1), 3), y + hh - 0.18, 0) for i in range(n)]})
        h.add(f"interior {k}", {"type": "interior", "plan": {"rect": [w - 2 * t, D - 2 * t]}, "height": hh, "at": [at(xm, y, 0)]})
    zi = D / 2 - TS[0]
    # -- THE GROUND FLOOR: the living room at the front -- the fire pit, the mealing bins where the corn is ground, the
    #    jars, the bedding --; the storerooms behind and the granary under the terraces, dark, reached through it
    h.part_z(0.0, L0[0] + TS[0], -2.0, 0, HS[0], doors=[-4.0], name="store wall")
    h.part_x(-2.0, -zi, zi, 0, HS[0], doors=[2.0], name="granary wall")
    h.part_x(2.0, -zi, zi, 0, HS[0], doors=[0.0], name="back store wall")
    h.floors({"floors": [(L0[0] + TS[0], -zi, L0[1] - TS[0], zi)]}, 0, 0.04)
    F = 0.04
    h.box("fire pit", -4.1, 1.4, -3.5, 2.0, F, 0.06)
    h.add("fire", {"type": "marker", "role": "fire", "at": [at(-3.8, F + 0.06, 1.7)], "data": {"r": 0.2, "h": 0.25}})
    for i, z in enumerate((0.8, 1.45, 2.1)): h.item("tools/quern", -5.15, F, z, 0, i + 1)
    sit(h, "grinding place", -4.6, F, 1.45, PI)
    for i, z in enumerate((3.15, 2.6)): h.item("tools/storage-jar", -2.45, F, z, 0, i + 1)
    h.item("furniture/pallet", -2.75, F, 0.45, 0, 1, params={"l": 1.4, "w": 0.7})
    for i, (x, z) in enumerate(((-5.0, -3.0), (-3.9, -3.0), (-3.2, -1.0))): h.item("tools/sheaf", x, F, z, 0, i + 1)
    for i, (x, z) in enumerate(((-2.5, -3.15), (-2.5, -2.55), (-5.2, -0.6))): h.item("tools/storage-jar", x, F, z, 0, i + 3)
    h.item("tools/basket", -3.0, F, -3.2, 0, 1)
    for i, z in enumerate((-3.15, -2.8, -2.45, -2.1)): h.item("tools/sheaf", -0.8, F, z, 0, i + 4)   # (the corn in rows, as it was stacked)
    for i, z in enumerate((-3.15, -2.8)): h.item("tools/sheaf", 0.9, F, z, 0, i + 8)
    for i, z in enumerate((2.6, 3.15)): h.item("tools/storage-jar", 1.5, F, z, 0, i + 6)
    for i, (x, z) in enumerate(((5.2, -3.15), (5.2, -2.55), (5.2, 3.15))): h.item("tools/storage-jar", x, F, z, 0, i + 8)
    h.item("tools/basket", 4.0, F, -3.2, 0, 2)
    # -- THE TERRACES: the beehive oven (horno) and the corn drying on the first; the ladders up the west face, from the
    #    plaza to the first and from it to the second
    y1 = Y[1]
    h.add("horno", {"type": "dome", "sides": 12, "radius": 0.6, "thickness": 0.12, "head": {"profile": "semicircular"}, "door": {"width": 0.35, "height": 0.35},
                    "at": [at(-5.1, y1, -2.9, PI)]})
    for i, z in enumerate((3.3, 2.95)): h.item("tools/sheaf", -4.0, y1, z, 0, i + 10)
    h.item("tools/storage-jar", -2.6, y1, 3.3, 0, 11)
    h.add("ladder 0", {"type": "flight", "steep": True, "run": 0.22, "rise": 0.285, "width": 0.5, "base": 0, "top": y1, "landing": 0, "at": [at(L0[0] - 2.2, 0, 2.6, 0)]})
    h.add("ladder 1", {"type": "flight", "steep": True, "run": 0.22, "rise": 0.295, "width": 0.5, "base": 0, "top": Y[2] - y1, "landing": 0, "at": [at(L1[0] - 1.98, y1, -1.6, 0)]})
    # -- THE ROOMS ON THE FIRST TERRACE: the living room -- the corner fireplace, the mealing bins, the bedding rolled
    #    against the wall, the pots --, the sleeping room behind it
    zi1 = D / 2 - TS[1]
    h.part_x(2.0, -zi1, zi1, y1, HS[1], doors=[0.0], name="upper wall")
    h.box("fireplace", 1.25, -zi1, 2.0 - 0.06, -zi1 + 0.7, y1, 0.5)
    h.add("upper fire", {"type": "marker", "role": "fire", "at": [at(1.6, y1 + 0.5, -zi1 + 0.35)], "data": {"r": 0.15, "h": 0.2}})
    for i, x in enumerate((-1.05, -0.4)): h.item("tools/quern", x, y1, -zi1 + 0.35, 0, i + 4)
    h.item("furniture/pallet", -0.3, y1, 3.2, 0, 2, params={"l": 1.6, "w": 0.7})
    h.item("tableware/cooking-pot", 1.6, y1 + 0.5, -zi1 + 0.15, 0, 1, solid=False)
    sit(h, "hearth place", 0.6, y1, -2.0, Q)
    for i, z in enumerate((-2.7, 0.9)): h.item("furniture/pallet", 4.6, y1, z, Q, i + 3, params={"l": 1.8, "w": 0.75})
    h.item("tools/basket", 5.3, y1, 3.2, 0, 3)
    # -- THE TOP ROOM: the man's -- the upright loom where he weaves the blankets, the bedding, the wool
    y2 = Y[2]
    h.item("furniture/floor-loom", 4.4, y2, -2.4, 0, 1)
    h.item("furniture/pallet", 4.5, y2, 2.9, 0, 5, params={"l": 1.8, "w": 0.75})
    h.item("tools/basket", 2.4, y2, -3.2, 0, 4)
    h.add("door", {"type": "marker", "role": "door", "at": [at(-4.0, 0, D / 2 - TS[0] / 2)], "data": {"w": 0.7, "h": 1.5}})
    lv = ["level 0", "level 1", "level 2"]
    rules = [
        {"parts": ["roof 0", "roof 1", "roof 2"], "surface": "ceiling", "pattern": "timber/bark", "palette": "pine", "_about": "the latillas laid across the vigas"},
        {"parts": lv, "side": "in", "pattern": "stone/plaster", "palette": "plaster-white", "_about": "whitewashed within"},
        {"parts": [*lv, "roof 0", "roof 1", "roof 2", "horno"], "pattern": "stone/plaster", "palette": "plaster-ochre", "_about": "adobe, mud-plastered"},
        {"parts": ["vigas 0", "vigas 1", "vigas 2", "ladder 0", "ladder 1"], "pattern": "timber/bark", "palette": "pine"},
        {"parts": "floors", "pattern": "stone/sand", "palette": "earth"},
        {"parts": ["store wall", "granary wall", "back store wall", "upper wall", "fireplace", "fire pit"], "pattern": "stone/plaster", "palette": "plaster-white"},
    ]
    return h, rules, dict(name="Pueblo", era="900-1900", region="the Southwest (Ancestral Puebloans, Taos, Acoma)",
                          about="the pueblo: rooms of adobe stacked in terraces, each storey set back so its roof is the next one's "
                                "yard, the vigas run out through the walls, ladders between the terraces, small doors -- below, the "
                                "living room round its fire pit with the mealing bins where the corn is ground, the storerooms and "
                                "the granary behind it; the beehive oven and the corn drying on the first terrace; the living room "
                                "with its corner fireplace and the sleeping room on it; the weaver's loom in the top room")


# =====================================================================================================================
def hogan():
    RO, RI, H = 3.0, 2.65, 1.6
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))  # (90 deg the door, east)
    face_in = lambda deg: math.radians(deg) + PI
    ring = lambda **k: {"type": "ring", "count": 8, "y": 0, "place": [at(0, 0, 0, Q)], "solid": True, "glass": False, **k}   # (bay 0 east)
    h = House(items="items/")
    # -- the eight walls of logs laid up crib-fashion, the door to the east to meet the dawn; the roof corbelled inward
    #    in rings of logs and covered thick with earth, the smoke hole over the fire
    h.add("walls", ring(rOuter=RO, rInner=RI, height=H, at=list(range(1, 8))))
    h.add("door", ring(rOuter=RO, rInner=RI, height=H, at=[0], opening={"at": 0, "width": 0.9, "sill": 0, "springing": 1.45, "head": {"profile": "flat"}}))
    h.add("floor", ring(rOuter=RI, rInner=0.05, height=0.03))
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.05, a)) for a in range(0, 360, 45)]}, "height": 2.6, "at": [at(0, 0, 0)]})
    h.add("corbel course", ring(rOuter=3.45, rInner=RI, height=0.2, y=H), about="the first course of the roof's logs, jutting out over the walls")
    h.add("roof", {"type": "dome", "sides": 8, "radius": 3.45, "thickness": 0.18, "head": {"profile": "segmental", "rise": 2.1, "seg": 6}, "cap": False,
                   "oculus": 0.35, "at": [at(0, H + 0.2, 0, Q)]})
    F = 0.03
    # -- THE FIRE in the middle under the smoke hole, the coffee pot and the cooking pot by it; the places round it
    h.box("fire stones", -0.4, -0.4, 0.4, 0.4, F, 0.1)
    h.add("fire", {"type": "marker", "role": "fire", "at": [at(0, F + 0.1, 0)], "data": {"r": 0.22, "h": 0.45}})
    h.item("tableware/kettle", 0.28, F + 0.1, -0.22, 0, 1, solid=False)
    h.item("tableware/cooking-pot", -0.62, F, -0.35, 0, 1)
    for i, a in enumerate((200, 270, 340)):
        x, z = on(1.05, a)
        sit(h, f"place {i + 1}", x, F + 0.05, z, face_in(a))
    # -- THE SHEEPSKINS round the walls -- the head of the family's at the west, facing the door, the others north
    for i, a in enumerate((272, 328, 20)):
        x, z = on(1.85, a)
        h.item("furniture/pallet", x, F, z, math.radians(a), i + 1, params={"l": 1.5, "w": 0.7})
    # -- THE WOMEN'S SIDE: the upright loom with the rug on it, the wool in its basket; the water jar, the flour sacks
    a, r = 215, 1.75
    lx, lz = on(r * math.cos(math.radians(24)), a)          # (the beams on the chord between the posts)
    h.add("loom posts", {"type": "column", "radius": 0.05, "height": 1.95, "sides": 6, "at": [at(*on(r, a - 24)[:1], F, on(r, a - 24)[1]), at(*on(r, a + 24)[:1], F, on(r, a + 24)[1])]})
    h.add("loom beams", {"type": "box", "width": 1.55, "length": 0.07, "height": 0.07, "at": [at(lx, F + 0.12, lz, math.radians(a)), at(lx, F + 1.8, lz, math.radians(a))]})
    h.add("rug on the loom", {"type": "box", "width": 1.3, "length": 0.02, "height": 1.45, "at": [at(lx, F + 0.19, lz, math.radians(a))], "solid": False})
    sit(h, "weaver's place", *on(r - 0.6, a)[:1], F, on(r - 0.6, a)[1], face_in(a) + PI)
    h.item("tools/basket", *on(1.35, 245)[:1], F, on(1.35, 245)[1], 0, 1)
    for i, a2 in enumerate((127, 144)): h.item("tools/storage-jar", *on(2.15, a2)[:1], F, on(2.15, a2)[1], 0, i + 1)
    h.item("tools/sack-standing", *on(2.1, 158)[:1], F, on(2.1, 158)[1], 0, 1)
    # -- THE MEN'S SIDE: the trunk; the cradleboard leaning by the wall south of the door
    tx, tz = on(2.0, 58)
    h.item("furniture/plank-chest", tx, F, tz, face_in(58), 1)
    cx, cz = on(2.35, 110)
    h.add("cradleboard", {"type": "box", "width": 0.4, "length": 0.04, "height": 0.95, "at": [at(cx, F, cz, math.radians(110))],
                          "lean": {"deg": 15, "toward": [round(math.sin(math.radians(110)), 4), round(math.cos(math.radians(110)), 4)], "at": [cx, F, cz]}})
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(*on((RO + RI) / 2, 90)[:1], 0, on((RO + RI) / 2, 90)[1], Q)], "data": {"w": 0.9, "h": 1.45}})
    rules = [
        {"parts": "roof", "side": "in", "pattern": "timber/logs", "palette": "pine", "_about": "the corbelled logs under the earth"},
        {"parts": "roof", "pattern": "stone/sand", "palette": "earth", "_about": "the earth covering"},
        {"parts": ["walls", "door", "corbel course"], "pattern": "timber/logs", "palette": "pine"},
        {"parts": "floor", "pattern": "stone/sand", "palette": "earth"},
        {"parts": "fire stones", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": ["loom posts", "loom beams", "cradleboard"], "pattern": "timber/wood", "palette": "pine"},
        {"parts": "rug on the loom", "pattern": "carpets/kilim", "_about": "a Two Grey Hills rug half woven"},
    ]
    return h, rules, dict(name="Hogan", era="1500-1900", region="the Southwest (Navajo)",
                          about="the Navajo hogan: eight walls of logs laid up crib-fashion, the roof corbelled inward in rings "
                                "and covered thick with earth, the door to the east to meet the dawn, the smoke hole over the "
                                "fire -- the sheepskins round the walls, the head of the family's at the west facing the door; "
                                "the women's side south with the upright loom and the rug on it, the water jars, the flour; "
                                "the men's side north with the trunk and the cradleboard")


# =====================================================================================================================
def igloo():
    R, T = 1.9, 0.3
    ring = lambda **k: {"type": "ring", "count": 14, "y": 0, "place": [at(0, 0, 0, Q)], "solid": True, "glass": False, **k}
    h = House(items="items/")
    # -- the snow house: blocks laid in a rising spiral into a dome, glazed inside by the lamp's heat; entered by a
    #    low tunnel, its door to the east (+x), that keeps the cold out
    h.add("floor", ring(rOuter=R - T + 0.05, rInner=0.05, height=0.03))
    h.add("dome", {"type": "dome", "sides": 14, "radius": R, "thickness": T, "head": {"profile": "semicircular", "rise": R, "seg": 6}, "cap": False,
                   "at": [at(0, 0, 0, -PI / 14)], "door": {"width": 0.8, "height": 0.75}})   # (turned half a side: the door in face 0 lies at +x)
    h.add("tunnel walls", {"type": "box", "width": 1.6, "length": 0.3, "height": 0.7, "at": [at(R + 0.5, 0, 0.5), at(R + 0.5, 0, -0.5)]},
          about="the blocks banked along the tunnel, up past the vault's springing to take its thrust")
    h.add("tunnel", {"type": "barrel", "width": 0.9, "length": 1.6, "springing": 0.45, "top": 0.95, "head": {"profile": "semicircular", "seg": 6}, "at": [at(R + 1.3, 0, 0, Q)]})
    #   (a barrel is the vault alone, from its springing up, run back along -x from its `at` at yaw Q: its walls are the boxes)
    h.add("interior", {"type": "interior", "plan": {"points": [[round((R - T - 0.05) * math.cos(a * PI / 7), 4), round((R - T - 0.05) * math.sin(a * PI / 7), 4)] for a in range(14)]},
                       "height": 1.5, "at": [at(0, 0, 0)]})
    F = 0.03
    # -- THE SLEEPING PLATFORM: the back half of the floor built up in snow above the cold that pools at the door, the
    #    caribou skins spread on it; the family sit on its edge facing the lamp
    PH = 0.55
    h.add("platform", ring(rOuter=1.45, rInner=0.05, height=PH, y=F, at=list(range(4, 11))))   # (bays 4-10: the half away from the door)
    h.item("furniture/pallet", -0.7, F + PH, 0, Q, 1, params={"l": 1.3, "w": 0.9})
    for i, z in enumerate((-0.5, 0.5)): sit(h, f"place {i + 1}", -0.15, F + PH, z, 0)
    # -- THE LAMP (qulliq): the soapstone dish of seal oil on its stand of snow, its flame the house's only fire -- light,
    #    heat and the cooking; the pot hung over it from the rack of sticks, the mittens drying on it
    lx, lz = 0.55, -1.05
    h.box("lamp stand", 0.35, -1.25, 0.75, -0.85, F, 0.47)
    h.box("qulliq", lx - 0.15, lz - 0.09, lx + 0.15, lz + 0.09, F + 0.47, 0.05)
    h.add("lamp", {"type": "marker", "role": "fire", "at": [at(lx, F + 0.52, lz)], "data": {"r": 0.1, "h": 0.1}})
    h.add("rack sticks", {"type": "column", "radius": 0.015, "height": 0.75, "sides": 5, "at": [at(0.38, F + 0.47, lz), at(0.72, F + 0.47, lz)]})
    h.box("rack bar", 0.36, lz - 0.015, 0.74, lz + 0.015, F + 1.22, 0.03)
    h.box("pot cord", lx - 0.005, lz - 0.005, lx + 0.005, lz + 0.005, F + 0.95, 0.27)
    h.item("tableware/cooking-pot", lx, F + 0.75, lz, 0, 1, solid=False)
    # -- THE STORES across from it: a bench of snow, the skin bags of meat and blubber; the harpoon laid in the tunnel
    h.box("snow bench", 0.35, 0.85, 0.75, 1.25, F, 0.45)
    h.item("tools/sack-standing", 1.0, F, 0.6, 0, 1)
    h.item("tools/sack", 0.55, F + 0.45, 1.05, 0, 1, solid=False)
    h.box("harpoon", R - 0.1, -0.02, R + 1.1, 0.02, 0, 0.04)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(R + 1.2, 0, 0, Q)], "data": {"w": 0.8, "h": 0.9}})
    snow = ["dome", "tunnel", "tunnel walls"]
    rules = [
        {"parts": "dome", "side": "in", "pattern": "stone/plaster", "palette": "snow", "_about": "glazed to ice by the lamp's heat"},
        {"parts": snow, "pattern": "stone/ashlar", "palette": "snow", "_about": "the blocks, cut with the snow knife"},
        {"parts": ["floor", "platform", "lamp stand", "snow bench"], "pattern": "stone/plaster", "palette": "snow"},
        {"parts": "qulliq", "pattern": "stone/plaster", "palette": "sandstone-grey", "_about": "soapstone"},
        {"parts": ["rack sticks", "rack bar", "harpoon"], "pattern": "timber/wood", "palette": "oak-grey", "_about": "driftwood and bone"},
        {"parts": "pot cord", "pattern": "fabrics/leather", "palette": "leather-dark"},
    ]
    return h, rules, dict(name="Igloo", era="1000-1900", region="the Arctic (Inuit)",
                          about="the snow house: blocks laid in a rising spiral into a dome, glazed to ice inside by the lamp's "
                                "heat, entered by a low tunnel that keeps the cold out -- the back half of the floor built up into "
                                "the sleeping platform under the caribou skins; the qulliq, the soapstone lamp of seal oil, on its "
                                "stand of snow, the pot hung over it from the rack; the bench of stores across from it, the "
                                "harpoon laid in the tunnel")


# =====================================================================================================================
def wigwam():
    RO, RI, H = 2.4, 2.34, 1.0
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))  # (90 deg the door, east)
    ring = lambda **k: {"type": "ring", "count": 12, "y": 0, "place": [at(0, 0, 0, Q)], "solid": True, "glass": False, **k}   # (bay 0 east)
    F, B = 0.03, 0.4                                  # the floor's top, the platforms'
    h = House(items="items/")
    # -- saplings set in a circle and bent over into a dome, lashed; the reed mats round the foot of it, the sheets of
    #    elm and birch bark over the top lapped like shingles, the smoke hole open over the fire, the door east
    h.add("wall", ring(rOuter=RO, rInner=RI, height=H, at=list(range(1, 12))), about="the reed mats round the foot")
    h.add("door", ring(rOuter=RO, rInner=RI, height=H, at=[0], opening={"at": 0, "width": 0.8, "sill": 0, "springing": 0.95, "head": {"profile": "flat"}}))
    h.add("floor", ring(rOuter=RI, rInner=0.05, height=F))
    h.add("dome", {"type": "dome", "sides": 12, "radius": RO, "thickness": 0.05, "head": {"profile": "segmental", "rise": 1.4, "seg": 6}, "cap": False,
                   "at": [at(0, H, 0, Q)], "oculus": 0.3}, about="the bark over the bent saplings")
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.05, a)) for a in range(0, 360, 30)]}, "height": 2.2, "at": [at(0, 0, 0)]})
    # -- THE PLATFORMS round the wall but at the door, poles on forked stakes, covered with mats and the furs slept on;
    #    the places on their edges round the fire
    h.add("platforms", ring(rOuter=RI, rInner=1.55, height=B - F, y=F, at=list(range(2, 11)), walked=True))
    for i, a in enumerate((0, 315, 270, 225, 180)):
        x, z = on(1.85, a)   # (in from the faceted platform's edges; turned square to its radius)
        h.item("furniture/pallet", x, B, z, math.radians(a), i + 1, params={"l": 1.1, "w": 0.55})
    for i, a in enumerate((200, 270, 340)):
        x, z = on(1.45, a)
        sit(h, f"place {i + 1}", x, B, z, math.radians(a) + PI)
    # -- THE FIRE in its ring of stones under the smoke hole, the brass trade kettle by it
    h.box("fire stones", -0.35, -0.35, 0.35, 0.35, F, 0.08)
    h.add("fire", {"type": "marker", "role": "fire", "at": [at(0, F + 0.08, 0)], "data": {"r": 0.2, "h": 0.4}})
    h.item("tableware/kettle", 0.25, F + 0.08, -0.22, 0, 1, solid=False)
    # -- BY THE DOOR: the corn mortar, a hollowed log with its pestle standing in it; the baskets and the pots
    mx, mz = on(1.15, 135)
    h.add("corn mortar", {"type": "column", "radius": 0.2, "height": 0.55, "sides": 10, "at": [at(mx, F, mz)]})
    h.add("pestle", {"type": "column", "radius": 0.035, "height": 1.0, "sides": 6, "at": [at(mx, F + 0.55, mz)]})
    h.item("tools/basket", *on(1.25, 55)[:1], F, on(1.25, 55)[1], 0, 1)
    h.item("tools/storage-jar", *on(1.0, 30)[:1], F, on(1.0, 30)[1], 0, 1)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(*on((RO + RI) / 2, 90)[:1], 0, on((RO + RI) / 2, 90)[1], Q)], "data": {"w": 0.8, "h": 0.95}})
    rules = [
        {"parts": "dome", "side": "in", "pattern": "timber/bark", "palette": "pine", "_about": "the bent saplings and the bark's inner face"},
        {"parts": "dome", "pattern": "timber/boards", "palette": "birch", "_about": "sheets of bark lapped like shingles"},
        {"parts": ["wall", "door"], "pattern": "fabrics/straw", "palette": "straw", "_about": "the reed mats"},
        {"parts": ["floor", "platforms"], "pattern": "fabrics/straw", "palette": "straw", "_about": "the mats on the floor and the platforms"},
        {"parts": "fire stones", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": ["corn mortar", "pestle"], "pattern": "timber/wood", "palette": "oak"},
    ]
    return h, rules, dict(name="Wigwam", era="-1000-1850", region="the Eastern Woodlands (Algonquian peoples)",
                          about="the wigwam: saplings bent into a dome and lashed, reed mats round its foot and sheets of bark "
                                "lapped over the top, a low door to the east, the smoke hole over the fire -- the platforms "
                                "round the wall covered with mats and the furs slept on, the brass trade kettle by the fire, "
                                "the corn mortar and its pestle, the baskets and pots by the door")


# =====================================================================================================================
def beehive_hut():
    R, T = 2.4, 0.2
    RI = R - T
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))  # (90 deg the door, east)
    ring = lambda n, **k: {"type": "ring", "count": n, "y": 0, "place": [at(0, 0, 0, Q)], "solid": True, "glass": False, **k}   # (bay 0 east)
    F = 0.04
    h = House(items="items/")
    # -- saplings bent and woven into a dome, the grass thatched over it right down to the ground and roped, the low
    #    arched door to the east that a grown man stoops through; the floor of earth and dung, polished
    h.add("floor", ring(14, rOuter=RI, rInner=0.05, height=F))
    h.add("dome", {"type": "dome", "sides": 14, "radius": R, "thickness": T, "head": {"profile": "semicircular", "rise": R, "seg": 6}, "cap": False,
                   "at": [at(0, 0, 0, -PI / 14)], "door": {"width": 0.7, "height": 0.85}, "stretch": [1, 1.15, 1]})   # (a little taller than round)   # (turned half a side: the door in face 0 lies at +x)
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.1, a)) for a in range(0, 360, 30)]}, "height": 2.2, "at": [at(0, 0, 0)]})
    h.add("posts", {"type": "column", "radius": 0.06, "height": 2.3, "sides": 6, "at": [at(-0.55, F, 0), at(0.55, F, 0)]}, about="the two posts up the middle")
    # -- THE HEARTH between the posts, its raised clay rim; the places round it -- the men's on the right as you come in,
    #    the women's on the left
    h.add("hearth rim", ring(10, rOuter=0.42, rInner=0.3, height=0.08, y=F, place=[at(0, 0, 0)]))
    h.add("fire", {"type": "marker", "role": "fire", "at": [at(0, F, 0)], "data": {"r": 0.22, "h": 0.4}})
    h.item("tableware/cooking-pot", 0.0, F, 0.55, 0, 1)
    for i, a in enumerate((150, 210, 330, 30)):
        x, z = on(1.05, a)
        sit(h, f"place {i + 1}", x, F, z, math.radians(a) + PI)
    # -- THE UMSAMO at the back, the ancestors' place: the raised clay ledge with the beer pots and the stored grain
    h.add("umsamo", ring(14, rOuter=RI - 0.1, rInner=RI - 0.65, height=0.3, y=F, at=[6, 7, 8], walked=True))
    for i, a in enumerate((250, 270, 290)):
        x, z = on(RI - 0.42, a)   # (in from the faceted ledge's edges)
        h.item("tools/storage-jar", x, F + 0.3, z, math.radians(a), i + 1)
    # -- THE SLEEPING MATS by the walls, rolled by day, either side; the men's side: the stool, the women's: the grinding stone
    for i, a in enumerate((180, 0)):
        x, z = on(1.6, a)
        h.item("furniture/pallet", x, F, z, math.radians(a), i + 1, params={"l": 1.5, "w": 0.7})
    h.item("furniture/stool", *on(1.6, 145)[:1], F, on(1.6, 145)[1], 0, 1)
    h.item("tools/quern", *on(1.3, 52)[:1], F, on(1.3, 52)[1], 0, 1)
    h.item("tools/basket", *on(1.3, 122)[:1], F, on(1.3, 122)[1], 0, 1)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(R - T / 2, 0, 0, Q)], "data": {"w": 0.7, "h": 0.85}})
    rules = [
        {"parts": "dome", "side": "in", "pattern": "timber/renji", "palette": "pine", "_about": "the woven saplings"},
        {"parts": "dome", "pattern": "roofs/thatch", "palette": "thatch"},
        {"parts": ["floor", "umsamo", "hearth rim"], "pattern": "stone/plaster", "palette": "earth", "_about": "earth and dung, polished"},
        {"parts": "posts", "pattern": "timber/bark", "palette": "pine"},
    ]
    return h, rules, dict(name="Beehive hut", era="1000-1900", region="Southern Africa (Zulu iqhugwane)",
                          about="the iqhugwane: saplings bent and woven into a dome, the grass thatched over it right down to "
                                "the ground, the low arched door to the east; the floor of earth and dung polished, two posts up "
                                "the middle and the hearth between them in its clay rim -- the men's side on the right as you come "
                                "in, the women's on the left with the grinding stone; the sleeping mats by the walls; the umsamo "
                                "at the back, the ancestors' place, with the beer pots")


# =====================================================================================================================
def bedouin_tent():
    L, D, EAVE, PITCH = 9.0, 5.0, 1.7, 12
    RIDGE = round(EAVE + D / 2 * math.tan(math.radians(PITCH)), 3)   # the middle poles' height
    XC = 1.5                                            # the curtain (qata'): the men's side east of it, the women's west
    F = 0.02
    h = House(items="items/")
    # -- the house of hair: strips of black goat hair woven on the ground loom and sewn into one roof, stretched over
    #    three rows of poles by the guy ropes; the back wall pegged down against the wind, the ends hung, the front open
    #    to the shade and the guests
    h.box("men's rugs", XC, -D / 2 + 0.05, L / 2 - 0.05, D / 2 - 0.05, 0, F)
    h.box("women's rugs", -L / 2 + 0.05, -D / 2 + 0.05, XC, D / 2 - 0.05, 0, F)
    h.add("poles", {"type": "column", "radius": 0.05, "height": RIDGE, "sides": 6, "at": [at(x, F, 0) for x in (-3.0, 0.0, 3.0)]})
    h.add("front poles", {"type": "column", "radius": 0.04, "height": EAVE - F, "sides": 6, "at": [at(x, F, D / 2 - 0.05) for x in (-4.4, -1.5, 1.5, 4.4)]})
    h.add("back wall", {"type": "box", "width": L, "length": 0.03, "height": EAVE, "at": [at(0, 0, -D / 2 + 0.015)]})
    h.add("end curtains", {"type": "box", "width": 0.03, "length": D - 0.03, "height": EAVE, "at": [at(-L / 2 + 0.015, 0, 0.015), at(L / 2 - 0.015, 0, 0.015)]})
    h.add("qata'", {"type": "box", "width": 0.03, "length": D - 0.6, "height": EAVE, "at": [at(XC, F, -0.27)]}, about="the curtain: the men's side from the women's")
    h.add("roof", {"type": "roof", "form": "gable", "width": D, "length": L, "pitch": PITCH, "overhang": 0.0, "at": [at(0, EAVE, 0, Q)], "shell": 0.03})
    h.add("interior", {"type": "interior", "plan": {"rect": [L - 0.1, D - 0.1]}, "height": EAVE, "at": [at(0, 0, 0)]})
    # -- THE MAG'AD, the men's side, where the guests are received: the cushions along the back wall, the camel saddle
    #    to lean on, the coffee hearth in the sand at the front -- the dallah, the roasting pan, the mortar the beans
    #    are pounded in, its ring calling the neighbours
    for i, x in enumerate((2.55, 3.85)):
        h.item("furniture/pallet", x, F, -D / 2 + 0.4, 0, i + 1, params={"l": 1.2, "w": 0.55})
        sit(h, f"guest place {i + 1}", x, F, -D / 2 + 0.75, -Q)
    h.box("camel saddle", L / 2 - 0.7, -0.9, L / 2 - 0.2, -0.3, F, 0.45)
    h.box("coffee hearth", 2.6, 0.75, 3.3, 1.35, F, 0.06)
    h.add("coffee fire", {"type": "marker", "role": "fire", "at": [at(2.95, F + 0.06, 1.05)], "data": {"r": 0.15, "h": 0.25}})
    h.item("tableware/kettle", 3.45, F, 0.85, 0, 1, solid=False)
    h.add("coffee mortar", {"type": "column", "radius": 0.12, "height": 0.3, "sides": 10, "at": [at(2.35, F, 1.6)]})
    h.add("pestle", {"type": "column", "radius": 0.025, "height": 0.55, "sides": 6, "at": [at(2.35, F + 0.3, 1.6)]})
    sit(h, "host's place", 3.0, F, 0.35, -Q)
    # -- THE MAHARAM, the women's side: the cooking hearth and its pot, the grain and the water skins against the back
    #    wall, the bedding folded and piled by the curtain, the hand mill, the cradle
    h.box("cooking hearth", -3.3, 0.8, -2.7, 1.4, F, 0.1)
    h.add("cooking fire", {"type": "marker", "role": "fire", "at": [at(-3.0, F + 0.1, 1.1)], "data": {"r": 0.18, "h": 0.3}})
    h.item("tableware/cooking-pot", -3.0, F + 0.1, 1.1, 0, 1, solid=False)
    for i, x in enumerate((-4.1, -3.55, -3.0)): h.item("tools/sack-standing", x, F, -D / 2 + 0.3, 0, i + 1)
    h.item("tools/sack", -2.2, F, -D / 2 + 0.35, 0, 1, solid=False)
    h.box("bedding", -0.2, -D / 2 + 0.1, XC - 0.15, -D / 2 + 0.7, F, 0.6)
    h.item("tools/quern", -1.8, F, 0.3, 0, 1)
    sit(h, "mill place", -1.8, F, 0.85, Q)
    h.item("furniture/cradle", 0.3, F, 0.4, 0, 1)
    h.item("tools/storage-jar", -4.15, F, 0.4, 0, 1)
    #   (no door marker: the whole front is the way in, and a marker hangs a leaf)
    rules = [
        {"parts": "roof", "pattern": "fabrics/stripes", "palette": "black", "_about": "the goat-hair strips"},
        {"parts": ["back wall", "end curtains"], "pattern": "fabrics/stripes", "palette": "black"},
        {"parts": "qata'", "pattern": "carpets/kilim", "_about": "the woven curtain, the best weaving in the tent"},
        {"parts": "men's rugs", "pattern": "carpets/medallion"},
        {"parts": "women's rugs", "pattern": "carpets/herati"},
        {"parts": ["bedding", "camel saddle"], "pattern": "fabrics/stripes", "palette": "kilim"},
        {"parts": ["poles", "front poles", "coffee mortar", "pestle"], "pattern": "timber/wood", "palette": "oak"},
        {"parts": ["coffee hearth", "cooking hearth"], "pattern": "stone/rubble", "palette": "granite"},
    ]
    return h, rules, dict(name="Bedouin tent", era="-1000-1900", region="Arabia, the Sahara, the Levant",
                          about="the beit al-sha'ar, the house of hair: strips of black goat hair sewn into one roof over three "
                                "rows of poles, the back wall pegged down, the front open to the shade; the woven curtain dividing "
                                "the men's side, where the guests are received -- the cushions, the camel saddle, the coffee hearth "
                                "with the dallah and the mortar -- from the women's, with the cooking hearth, the grain and the water "
                                "skins, the bedding piled by the curtain, the hand mill and the cradle")


# =====================================================================================================================
# THE CAMP TENTS: canvas and leather on poles, struck and carried with the army or the tourney -- furnished as they
# were lived in: the soldiers' bedrolls and arms, the officers' table and cots, the knight's bed and chest
def round_tent(h, *, R, WH, RISE, POLE, door_w, sides=12):
    """A ROUND TENT'S BODY, shared by the bell tent and the pavilion: the canvas wall on its ring (WH high, the door in
    bay 0 to the east), the cone over it on the centre pole, the floor; returns on(r, deg) -- 90 deg the door"""
    on = lambda r, deg: (round(r * math.sin(math.radians(deg)), 4), round(r * math.cos(math.radians(deg)), 4))
    ring = lambda **k: {"type": "ring", "count": sides, "y": 0, "place": [at(0, 0, 0, Q)], "solid": True, "glass": False, **k}
    RI = R - 0.03
    h.add("wall", ring(rOuter=R, rInner=RI, height=WH, at=list(range(1, sides))))
    h.add("door", ring(rOuter=R, rInner=RI, height=WH, at=[0], opening={"at": 0, "width": door_w, "sill": 0, "springing": WH - 0.05, "head": {"profile": "flat"}}))
    h.add("floor", ring(rOuter=RI, rInner=0.05, height=0.02))
    h.add("pole", {"type": "column", "radius": 0.05, "height": round(WH + RISE + 0.1, 3), "sides": 6, "at": [at(0, 0, 0)]})
    h.add("roof", {"type": "dome", "sides": sides, "radius": R, "thickness": 0.03, "head": {"profile": "trigonal", "rise": RISE}, "cap": False, "at": [at(0, WH, 0, Q)]})
    h.add("interior", {"type": "interior", "plan": {"points": [list(on(RI - 0.05, a)) for a in range(0, 360, 360 // sides)]}, "height": WH, "at": [at(0, 0, 0)]})
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(R - 0.015, 0, 0, Q)], "data": {"w": door_w, "h": WH - 0.05}})
    return on


def bell_tent():
    R, F = 2.2, 0.02
    h = House(items="items/")
    # -- the soldier's bell tent: a short canvas wall and a tall cone on one pole; the men sleep with their feet to the
    #    pole like the spokes of a wheel, their knapsacks at their heads, the muskets stood round the pole
    on = round_tent(h, R=R, WH=0.7, RISE=2.6, POLE=3.4, door_w=0.8)
    for i, a in enumerate((150, 210, 270, 330, 30)):
        x, z = on(1.33, a)
        h.item("furniture/pallet", x, F, z, math.radians(a) + Q, i + 1, params={"l": 1.45, "w": 0.6})   # (radial: feet to the pole)
    h.add("knapsacks", {"type": "box", "width": 0.35, "length": 0.2, "height": 0.4,
                        "at": [at(*on(1.85, a)[:1], F, on(1.85, a)[1], math.radians(a)) for a in (180, 240, 300, 0)]})
    for i, a in enumerate((60, 132, 204, 276, 348)):
        x, z = on(0.17, a)
        h.item("weapons/musket", x, F, z, math.radians(a), i + 1, solid=False)
    h.item("tools/lantern", *on(1.0, 115)[:1], F, on(1.0, 115)[1], 0, 1)
    rules = [
        {"parts": ["roof", "wall", "door"], "pattern": "fabrics/linen", "palette": "canvas"},
        {"parts": "floor", "pattern": "fabrics/straw", "palette": "straw", "_about": "straw on the ground"},
        {"parts": "pole", "pattern": "timber/bark", "palette": "pine"},
        {"parts": "knapsacks", "pattern": "fabrics/leather", "palette": "leather-dark"},
    ]
    return h, rules, dict(name="Bell tent", era="1300-1900", region="Europe",
                          about="the soldier's bell tent: a short canvas wall and a tall cone on one pole, straw on the ground; "
                                "the men asleep with their feet to the pole like the spokes of a wheel, their knapsacks at their "
                                "heads, the muskets stood round the pole, the lantern")


def pavilion():
    R, F = 2.5, 0.02
    h = House(items="items/")
    # -- the knight's round pavilion of the tourney and the camp: the striped wall and cone on the centre pole, the
    #    valance round the eave, the pennant at the top; inside his bed, his chest, the table and chair, the carpet
    on = round_tent(h, R=R, WH=2.0, RISE=2.3, POLE=4.9, door_w=1.1)
    h.add("valance", {"type": "ring", "count": 12, "rOuter": R + 0.03, "rInner": R, "height": 0.35, "y": 2.0 - 0.35, "place": [at(0, 0, 0, Q)], "solid": True, "glass": False,
                      "_about": "hung from the roof's foot, over the wall's head"})
    h.add("pennant", {"type": "box", "width": 0.6, "length": 0.02, "height": 0.35, "at": [at(0.3, 2.0 + 2.3 + 0.05, 0)], "solid": False})
    h.item("furniture/plain-bed", -1.25, F, 0, 0, 1)
    h.item("furniture/gothic-chest", 0.0, F, 1.95, PI, 1)
    h.item("furniture/trestle-table", 0.2, F, -1.6, 0, 1)
    h.item("furniture/savonarola-chair", 0.2, F, -0.95, PI, 1)
    sit(h, "the knight's place", 0.2, F + 0.45, -0.95, Q)
    h.item("tools/scroll", 0.0, F + 0.74 + 0.02, -1.6, 0, 1, solid=False)
    h.item("furniture/candlestand", -1.0, F, -1.5, 0, 1)
    h.item("shields/heater", 0.95, F + 0.37, 1.6, PI, 1, solid=False)
    rules = [
        {"parts": ["roof", "wall", "door"], "pattern": "fabrics/stripes", "palette": "stripe-madder"},
        {"parts": ["valance", "pennant"], "pattern": "fabrics/plain", "palette": "or-gules"},
        {"parts": "floor", "pattern": "carpets/medallion", "_about": "his carpet"},
        {"parts": "pole", "pattern": "timber/bark", "palette": "oak"},
    ]
    return h, rules, dict(name="Pavilion", era="1250-1600", region="Europe",
                          about="the knight's round pavilion of the tourney and the camp: a striped canvas wall on a ring, a "
                                "conical roof over a centre pole, the valance round its eave, a pennant at its top; inside on his "
                                "carpet his bed, his chest, the table with the letters and the chair, the candlestand, the shield")


def marquee():
    W, D, WH = 6.0, 4.0, 2.0
    xi, zi = W / 2 - 0.03, D / 2 - 0.03
    F = 0.02
    h = House(items="items/")
    # -- the officers' marquee: a long canvas room under a hipped roof on two poles, the door in the long side; the
    #    front room the office -- the map table and its chairs --, a curtain across behind the poles, the cots behind it
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": 0.03, "height": WH, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(0.0, 1.6, 0, 1.9))})
    h.add("roof", {"type": "roof", "form": "hip", "width": D, "length": W, "pitch": 35, "overhang": 0.2, "at": [at(0, WH + 0.015, 0, Q)], "shell": 0.03})
    h.add("poles", {"type": "column", "radius": 0.06, "height": 3.4, "sides": 6, "at": [at(-1.0, 0, 0), at(1.0, 0, 0)]})
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * xi, 2 * zi]}, "height": WH, "at": [at(0, 0, 0)]})
    h.box("floor", -xi, -zi, xi, zi, 0, F)
    h.box("curtain", -xi, -0.63, -0.5, -0.6, F, WH - F, about="the curtain across, drawn back from the middle")
    h.box("curtain 2", 0.5, -0.63, xi, -0.6, F, WH - F)
    # the office
    tx = -1.95                                         # (the table to one side of the door, the way to the curtain clear)
    h.item("furniture/trestle-table", tx, F, 0.95, 0, 1)
    h.item("tools/scroll", tx - 0.3, F + 0.76, 0.95, Q, 1, solid=False)
    h.item("tools/lantern", tx + 0.55, F + 0.74, 0.95, 0, 1, solid=False)
    for i, x in enumerate((tx - 0.5, tx + 0.5)):
        h.item("furniture/savonarola-chair", x, F, 0.3, 0, i + 1)
        sit(h, f"officer's place {i + 1}", x, F + 0.45, 0.3, -Q)
    h.item("furniture/plain-chair", tx, F, 1.62, PI, 1)
    sit(h, "visitor's place", tx, F + 0.45, 1.62, Q)
    h.item("furniture/washstand", 1.9, F, 1.7, PI, 1)
    h.item("furniture/candlestand", 2.65, F, 1.0, 0, 1)
    h.item("furniture/plank-chest", 2.55, F, -0.1, -Q, 1)
    # the cots behind the curtain, the chest
    for i, x in enumerate((-1.75, 1.15)):
        h.item("furniture/pallet", x, F, -1.4, 0, i + 1, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", 2.6, F, -1.3, -Q, 2)
    h.add("door marker", {"type": "marker", "role": "door", "at": [at(0, 0, zi + 0.015)], "data": {"w": 1.6, "h": 1.9}})
    rules = [
        {"parts": "roof", "pattern": "fabrics/stripes", "palette": "stripe-woad"},
        {"parts": "walls", "pattern": "fabrics/linen", "palette": "canvas"},
        {"parts": ["curtain", "curtain 2"], "pattern": "fabrics/linen", "palette": "stripe-woad"},
        {"parts": "floor", "pattern": "timber/boards", "palette": "pine", "_about": "a floor of boards, carried with it"},
        {"parts": "poles", "pattern": "timber/bark", "palette": "oak"},
    ]
    return h, rules, dict(name="Marquee", era="1450-1800", region="Europe",
                          about="the officers' marquee: a long canvas room under a hipped roof on two poles, a floor of boards; the "
                                "office at the front -- the table with the map and the lantern, the chairs --, the curtain across "
                                "behind the poles, the cots and the chests behind it")


def wedge_tent():
    F = 0.0
    h = House(items="items/")
    # -- the ridge (wedge) tent of the line regiments: canvas over a ridge pole on two uprights, the ends laced shut;
    #    two men to it, their bedrolls either side, the packs at their feet, a musket by the upright
    h.add("uprights", {"type": "column", "radius": 0.035, "height": 1.95, "sides": 6, "at": [at(-1.25, 0, 0), at(1.25, 0, 0)]})
    h.add("ridge pole", {"type": "box", "width": 2.7, "length": 0.06, "height": 0.06, "at": [at(0, 1.89, 0)]})
    h.add("roof", {"type": "roof", "form": "gable", "width": 2.2, "length": 2.6, "pitch": 60, "overhang": 0.0, "at": [at(0, 0, 0, Q)], "open": "front", "shell": 0.03})
    for i, z in enumerate((-0.42, 0.42)):
        h.item("furniture/pallet", -0.15, F, z, 0, i + 1, params={"l": 1.8, "w": 0.6})
    h.add("packs", {"type": "box", "width": 0.22, "length": 0.32, "height": 0.35, "at": [at(1.0, F, -0.42), at(1.0, F, 0.42)]})
    h.item("weapons/musket", -1.15, F, 0.12, 0, 1, solid=False)
    rules = [
        {"parts": "roof", "pattern": "fabrics/linen", "palette": "canvas"},
        {"parts": ["uprights", "ridge pole"], "pattern": "timber/bark", "palette": "pine"},
        {"parts": "packs", "pattern": "fabrics/leather", "palette": "leather-dark"},
    ]
    return h, rules, dict(name="Wedge tent", era="1600-1900", region="Europe, the Americas",
                          about="the ridge (wedge) tent of the line regiments: canvas over a ridge pole on two uprights, the ends "
                                "laced shut; two men to it, their bedrolls either side, the packs at their feet, a musket by the upright")


def roman_tent():
    S, WH = 3.0, 0.6
    si = S / 2 - 0.03
    F = 0.02
    h = House(items="items/")
    # -- the legion's leather tent (papilio), a contubernium's eight men under it: a ridge roof of goatskin panels on low
    #    side walls; the beds of hides side by side at the back -- half the men on watch --, the shields and the pila
    #    stood by the walls, the hand mill each contubernium carried to grind its ration of grain
    h.add("walls", {"type": "enclosure", "plan": {"rect": [S, S]}, "thickness": 0.03, "height": WH, "openings": [], "at": [at(0, 0, 0)], "glass": False,
                    "faces": faces(front(0.0, 1.2, 0, WH))})
    h.add("poles", {"type": "column", "radius": 0.04, "height": 2.0, "sides": 6, "at": [at(0, 0, -1.45), at(0, 0, 1.45)]})
    h.add("roof", {"type": "roof", "form": "gable", "width": S, "length": S, "pitch": 42, "overhang": 0.05, "at": [at(0, WH, 0)], "open": "front", "shell": 0.03})
    h.add("interior", {"type": "interior", "plan": {"rect": [2 * si, 2 * si]}, "height": WH, "at": [at(0, 0, 0)]})
    h.box("floor", -si, -si, si, si, 0, F)
    for i, x in enumerate((-1.15, -0.5, 0.5, 1.15)):
        h.item("furniture/pallet", x, F, -0.55, Q, i + 1, params={"l": 1.8, "w": 0.55})
    for i, (x, z, a) in enumerate(((-1.33, 0.55, Q), (-1.33, 1.15, Q), (1.33, 0.55, -Q), (1.33, 1.15, -Q))):
        h.item("shields/scutum", x, F + 0.537, z, a, i + 1, solid=False)
    for i, x in enumerate((-0.92, 0.92)): h.item("weapons/pilum", x, F, 1.35, 0, i + 1, solid=False)
    h.item("tools/quern", -0.7, F, 0.75, 0, 1)
    sit(h, "mill place", -0.7, F, 0.25, -Q)
    h.item("tools/sack-standing", 0.75, F, 0.7, 0, 1)
    rules = [
        {"parts": ["roof", "walls"], "pattern": "fabrics/leather", "palette": "leather"},
        {"parts": "floor", "pattern": "stone/sand", "palette": "earth"},
        {"parts": "poles", "pattern": "timber/bark", "palette": "oak"},
    ]
    return h, rules, dict(name="Roman tent", era="-100-400", region="the Roman Empire",
                          about="the legion's leather tent, a contubernium's eight men under it: a ridge roof on low side walls, "
                                "laced from goatskin panels; the beds of hides side by side at the back -- half the men on watch --, "
                                "the shields and the pila stood by the walls, the hand mill each contubernium carried, the grain")


# =====================================================================================================================
def inca_house():
    W, D, T, H = 8.0, 5.2, 0.6, 2.4
    xi, zi = W / 2 - T, D / 2 - T                     # 3.4, 2 inside
    h = House(items="items/")
    h.box("terrace", -4.6, -3.2, 4.6, 3.6, 0, 0.12)
    F = 0.12                                          # the floor
    # -- the walls: fieldstone in clay mortar, one door in the middle of the long side and a small window either side of it
    #    (a chamfered plan's faces as built: 2 the front), under a steep gable of ichu grass
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D], "chamfer": 0.12}, "thickness": T, "height": H, "openings": [], "at": [at(0, F, 0)], "glass": False,
                    "faces": {"2": [opening(0.0, 0.95, 0, 1.8), opening(-2.2, 0.4, 1.1, 1.6), opening(2.2, 0.4, 1.1, 1.6)]}},
          about="fieldstone in clay mortar: the one door in the long side, a small window either side")
    h.add("roof", {"type": "roof", "form": "gable", "width": D, "length": W, "pitch": 52, "overhang": 0.4, "at": [at(0, F + H, 0, Q)], "shell": 0.35})
    h.add("tie beams", {"type": "box", "width": 0.12, "length": 2 * zi, "height": 0.12, "at": [at(x, F + H - 0.15, 0) for x in (-1.6, 0.0, 1.6)]})
    # -- the niches in the back wall, each a shelf's stone frame with a jar in it
    for i, x in enumerate((-2.2, -0.7, 0.8, 2.3)):
        h.box(f"niche shelf {i + 1}", x - 0.25, -zi, x + 0.25, -zi + 0.22, F + 1.1, 0.06)
        h.item("tableware/jug", x, F + 1.16, -zi + 0.11, 0, i + 1, solid=False)
    # -- THE KITCHEN END (west): the clay hearth and its pot, the grinding stone, the big chicha jars, the maize
    h.box("hearth", -2.9, -0.4, -2.2, 0.4, F, 0.25)
    h.add("fire", {"type": "marker", "role": "fire", "at": [at(-2.55, F + 0.25, 0)], "data": {"r": 0.2, "h": 0.2}})
    h.item("tableware/cooking-pot", -2.35, F + 0.25, 0.2, 0, 1, solid=False)
    h.item("tools/quern", -1.4, F, -0.9, 0, 1)
    for i, z in enumerate((1.0, 1.6)): h.item("tools/storage-jar", -3.0, F, z, 0, i + 1)
    h.item("tools/basket", -3.0, F, -1.3, 0, 1)
    h.item("tools/sack-standing", -2.3, F, -1.5, 0, 1)
    # -- THE SLEEPING END (east): the pallets of llama skins along the wall, the cloth folded in its chest
    for i, z in enumerate((-1.2, 0.2)): h.item("furniture/pallet", 2.3, F, z, 0, i + 1, params={"l": 1.9, "w": 0.8})
    h.item("furniture/plank-chest", 2.7, F, zi - 0.3, PI, 1)
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, F, D / 2 - T / 2)], "data": {"w": 0.95, "h": 1.8, "panel": 0}})
    rules = [
        {"parts": "roof", "pattern": "roofs/thatch", "palette": "thatch-grey", "surface": "roof"},
        {"parts": "roof", "pattern": "stone/rubble", "palette": "stone", "surface": "wall"},
        {"parts": "roof", "pattern": "timber/bark", "palette": "chestnut"},
        {"parts": "walls", "surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "earth"},
        {"parts": "walls", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "terrace", "surface": "floor", "within": [-xi, -zi, xi, zi], "pattern": "stone/plaster", "palette": "earth", "_about": "the floor within: beaten earth"},
        {"parts": "terrace", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "niche shelf", "pattern": "stone/rubble", "palette": "granite"},
        {"parts": "hearth", "pattern": "stone/plaster", "palette": "fired-clay"},
        {"parts": "tie beams", "pattern": "timber/bark", "palette": "chestnut"},
    ]
    return h, rules, dict(name="Inca house", era="1200-1572", region="the Andes (Peru, Bolivia)",
                          about="the wasi: one room of fieldstone laid in clay on a low terrace, its one doorway hung with a cloth, "
                                "a small window either side, a steep gable of ichu grass -- the clay hearth, the grinding stone "
                                "and the jars at one end, the pallets of llama skins at the other, a row of niches along the back wall")


HOUSES = {"inca-house": inca_house, "minka": minka, "indian-hut": indian_hut, "izba": izba, "greek-house": greek_house, "egyptian-house": egyptian_house, "maya-house": maya_house, "viking-longhouse": viking_longhouse, "blackhouse": blackhouse, "iroquois-longhouse": iroquois_longhouse, "roundhouse": roundhouse, "yurt": yurt, "tipi": tipi, "pit-house": pit_house, "crannog": crannog, "stilt-house": stilt_house, "rondavel": rondavel, "siheyuan": siheyuan, "domus": domus, "courtyard-house": courtyard_house, "haveli": haveli, "pueblo": pueblo, "hogan": hogan, "igloo": igloo, "wigwam": wigwam, "beehive-hut": beehive_hut, "bedouin-tent": bedouin_tent, "bell-tent": bell_tent, "pavilion": pavilion, "marquee": marquee, "wedge-tent": wedge_tent, "roman-tent": roman_tent}


def main(keys):
    for key in keys or HOUSES:
        h, rules, K = HOUSES[key]()
        about = K["about"][:1].upper() + K["about"][1:] + f" ({K['region']}, {K['era']})"
        h.write(f"assets/architecture/dwellings/{key}.json", K["name"], about, era=K["era"], region=K["region"])
        write_json(f"assets/finishes/{key}.json", {"name": K["name"], "building": "architecture/dwellings/" + key,
                                                   "_about": f"{K['name']}: as it was built ({K['region']})",
                                                   "stone": {"color": "#c8b89a", "accent": "#a89878", "pat": "ashlar"}, "rules": rules})
    # (the catalogue already lists every key here: dwellings.py put them there)


if __name__ == "__main__":
    main(sys.argv[1:])
