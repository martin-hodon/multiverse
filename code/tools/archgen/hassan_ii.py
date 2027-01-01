"""THE HASSAN II MOSQUE, Casablanca (Michel Pinseau, 1986-93), rebuilt on its survey (2026-12-22).

Run: python3 code/tools/archgen/hassan_ii.py -- writes assets/architecture/hassan-ii-mosque.json and its finish.

WHAT IT IS. On a platform won from the Atlantic at the tip of El Hank -- the sea on the north, the west and in the cove
on the north-east -- the PRAYER HALL, 200 x 100 m for 25,000 at prayer, its three naves running to the qibla wall in
the east (unusually: across the hall's length, a basilican plan), the middle nave 40 m high and the side naves 27 m,
the women's MEZZANINES over the side naves, the middle of the roof (3,400 m2, 1,100 t) sliding open to the sky in two
halves; green tiled roofs, white marble walls with bronze-and-titanium doors under carved arches. Against its south
wall, set diagonally, the MINARET: 210 m, the shaft 25 m square to 172 m, its lantern to 190, a little dome and the
jamur to the top; carved stone below, green zellige above; lifts inside. Round the minaret's foot the COURT, closed by
tall galleries with pavilions at its corners; under the hall the ABLUTION HALL with its lotus fountains; on the qibla
side the half-round MADRASA with the mihrab's block rising through it; and round all of it the ESPLANADE, paved in
marble, with its fountains and, across it, the arcaded wings of the library and museum.

SOURCED. OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0 -- code/tools/archgen/osm/hassan-ii-mosque.json (fetched
2026-12-22): the mosque's multipolygon and its 3D building parts with their heights: the hall 27 m to the side naves'
eaves, the raised middle 27-40, the roofs 40-50, the sliding middle 50-60 (77 x 50 m) and the two silver bays either
side where its halves run (min 50); the MINARET square 25 m set at 45 degrees to the hall, its corner cut into the
hall's south wall, shaft to 172, lantern (16.6 m square) 172-190, dome 190-194, spire 195-210; the court's galleries
15 m and its three corner pavilions 17 m; the madrasa (15 m, half-round, 4,800 m2 with its basement on Wikipedia)
with the mihrab block 20 m through it and its octagonal head; the coastline round the platform; the esplanade's wings
and their arcades; the fountains. The frame: the hall's long axis is x (3.02 degrees off east: the qibla, toward
Mecca at about 93 degrees), +z south; 0 at the hall's middle; y 0 the platform's top (the esplanade, at the city's level), the sea 7 m under it.
Wikipedia: 200 x 100 m hall, naves 40 and 27 m, pillars, mezzanines for women, the roof 3,400 m2 opening in 5
minutes, minaret 210 m square (25 m), lotus fountains in the ablution hall, cedar from the Middle Atlas, titanium,
bronze, zellige; MIT (Aga Khan archive) captions: the semicircular school seen from the east, the minaret in front
of the entrance front.
ESTIMATED (stated so it can be checked): the platform 7 m over the sea; the bays of the facades (12 m), the doors'
size (5 m wide, 9.5 m to the springing) and which are open; the hall's inner structure -- arcades of pointed horseshoe
arches on massive piers along the middle nave's sides (bays 11 m, arches 7 m), the mezzanines 9 m up on arcades with
cedar screens, their stairs at the ends; the side naves' cedar ceilings at 26 m, the middle nave's at 40 (and the
sliding roof's at 50); the ablution hall's size (70 x 49 m under the hall's south-west) and its stair from the court;
the lift in a well through the shaft's core to the lantern; the minaret's faces (a carved stone panel with its sebka
to 70 m, twin windows, bands of green tile, the great zellige panel to 160 m) from photographs. LEFT OUT: the hammam,
the basement's rooms beyond the ablution hall, the madrasa's and the wings' insides (closed), the laser (a marker only),
the heated floor and the electric doors' gear.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, tiles
from geom import clip, inside
from osmplan import Site, ATTRIBUTION
from gaudi import balls
import maghreb as M
from maghreb import Face, brise, brise_crown, brise_outline
from stairs import top_flight

D = Doc(); add = D.add
NAME = "hassan-ii-mosque"
S = Site(NAME, origin=(33.608536, -7.632733), yaw=-3.02)
SEA = -7.0                                # the sea, 7 m under the platform
P = 0.0                                   # the platform's top: the esplanade, the ground the city meets
PB = -6.0                                 # the ablution hall's floor
BX0, BX1, BZ0, BZ1 = -230.0, 300.0, -150.0, 445.0      # the site's box


def pt(p): return [r4(p[0]), r4(p[1])]


# =====================================================================================================================
# 1. THE SEA AND THE PLATFORM
# =====================================================================================================================
coast = max(S.find(natural="coastline"), key=lambda f: f.length).outer          # east to west, the land on its south
land = [list(p) for p in coast] + [[-400.0, 600.0], [400.0, 600.0]]
for f in (lambda p: p[0] - BX0, lambda p: BX1 - p[0], lambda p: p[1] - BZ0, lambda p: BZ1 - p[1]):
    land = clip(land, f)
land = [pt(p) for p in land]
add("sea", {"type": "box", "width": BX1 - BX0, "length": BZ1 - BZ0, "height": .5,
            "at": [[r4((BX0 + BX1) / 2), r4(SEA - .5), r4((BZ0 + BZ1) / 2), 0]]}, "the Atlantic round the platform")
add("platform", {"type": "prism", "plan": {"points": land}, "height": r4(PB - SEA), "flatRoof": True, "at": [[0, SEA, 0, 0]]},
    "the platform won from the sea, on the coastline as surveyed (OpenStreetMap): the sea on the north, the west and in the cove")

# the upper layer, P over the sea: the esplanade, the court, the hall's floor -- all but the ablution hall and its stair
AB = (-90.0, 0.0, -20.0, 48.8)            # the ablution hall under the hall's south-west
WELL = (-45.0, 48.8, -39.0, 59.0)         # its stair, down from the court
pieces = [clip(land, lambda p: AB[1] - p[1]), clip(land, lambda p: p[1] - WELL[3]),
          clip(clip(clip(land, lambda p: p[1] - AB[1]), lambda p: WELL[3] - p[1]), lambda p: AB[0] - p[0]),
          clip(clip(clip(land, lambda p: p[1] - AB[1]), lambda p: WELL[3] - p[1]), lambda p: p[0] - AB[2])]
for k, pc in enumerate(pieces):
    add(f"esplanade {k + 1}", {"type": "prism", "plan": {"points": [pt(p) for p in pc]}, "height": P - PB, "walked": True, "at": [[0, PB, 0, 0]]},
        "the esplanade, the court and the hall's floor: the platform's top, paved in marble" if k == 0 else None)
D.slabs("esplanade by the stair", [r for r in tiles(AB[0], WELL[1], AB[2], WELL[3], [WELL])], PB, h=P - PB, walked=True)

# the sea wall's parapet and the breakwater along the platform's sea edge
SEA_RUN = [p for p in coast if p[0] < 262 and not (p[0] < -100 and p[1] > 150)]
SEA_RUN = [q for a, b in zip(SEA_RUN, SEA_RUN[1:]) for q in [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]
                                                       for n in [max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 8))] for k in range(n)]] + [SEA_RUN[-1]]
# (points every 8 m or so: the sweep's spline through a long run between short ones overshoots its corners)
add("sea parapet", {"type": "sweep", "profile": [[-.65, 0], [-.15, 0], [-.15, 1.0], [-.65, 1.0]], "path": [[r4(x), 0, r4(z)] for x, z in SEA_RUN],
                    "step": 3.0, "at": [[0, P, 0, 0]]}, "the parapet along the sea wall")
add("breakwater", {"type": "sweep", "profile": [[0, -.5], [9.0, -.5], [1.5, 3.2], [0, 3.2]], "path": [[r4(x), 0, r4(z)] for x, z in SEA_RUN],
                   "step": 4.0, "at": [[0, SEA, 0, 0]]}, "the breakwater of piled blocks at the sea wall's foot (it was built for 10 m waves)")


# =====================================================================================================================
# 2. THE PRAYER HALL
# =====================================================================================================================
HX0, HX1, HZ0, HZ1, T = -102.0, 102.0, -51.0, 51.0, 2.0     # its outside faces; the walls 2 m
H1, H2 = 16.0, 11.0                                          # the walls' two tiers: doors, windows: 27 m to the eave
EAVE = H1 + H2
MC, MW, MY = (-2.3, 59.5), 25.0, Q / 2                       # the minaret: its middle, side, yaw (45 degrees to the hall)
MH = MW / 2 * math.sqrt(2)                                   # its half-diagonal
DW, DS = 5.0, 9.5                                            # a door: its width, springing
WW, WS, WSILL = 3.0, 7.0, 3.5                                # a window in the upper tier


def wall(name, a, b, t, tiers, about=None, glass=False, head=None, **kw):
    """a `wall` from a to b (x, z), CENTRED on that line; tiers [(h, [(u along a->b, w, sill, spr, glass), ...])]"""
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); yaw = math.atan2(-dz, dx)
    sh = L / 2 if len(tiers) > 1 else 0.0          # (a tiered face measures its openings from its middle, a plain one from its start)
    tt = [{"h": r4(h), "openings": [{"at": r4(u - sh), "width": r4(w), "sill": r4(s), "springing": r4(sp), "head": head or brise(), **({"glass": True} if g else {})}
                                     for u, w, s, sp, g in ops]} for h, ops in tiers]
    d = {"type": "wall", "width": r4(L), "thickness": r4(t), "glass": glass,
         "height": r4(sum(h for h, _ in tiers)), **({"tiers": tt, "openings": []} if len(tt) > 1 else {"openings": tt[0]["openings"]}),
         "at": [[r4((a[0] + b[0]) / 2 + t / 2 * math.sin(yaw)), r4(kw.pop("y", P)), r4((a[1] + b[1]) / 2 + t / 2 * math.cos(yaw)), r4(yaw)]], **kw}
    return add(name, d, about)


# the facades' bays: (face, its run a -> b on the wall's middle line, the outside's normal, bays as positions along it)
xs = [-96.0 + 12 * k for k in range(17)]
zs = [-36.0 + 12 * k for k in range(7)]
SW_END = MC[0] - (MH - (MC[1] - (HZ1 - T)))              # the south wall's ends where the minaret's faces cross its inner face
SE_END = MC[0] + (MH - (MC[1] - (HZ1 - T)))
NORTH_PORCH = (-16.95, 10.6)              # the two porches on the sea front (OSM)
OPEN = {"north": {0.0}, "south": {-48.0, -36.0, -24.0, 24.0, 36.0, 48.0, -96.0, 96.0}, "west": {-24.0, 0.0, 24.0}}
BLIND = {"north": [x for x in xs if all(abs(x - p) > 9 for p in NORTH_PORCH) and x != 0.0],
         "south": [x for x in xs if not (-66.6 - 6 < x < -55.5 + 6 or 47.8 - 6 < x < 58.6 + 6 or SW_END - 6 < x < SE_END + 6) and x not in OPEN["south"]],
         "west": [z for z in zs if z not in OPEN["west"]]}
WIN = {"north": [x for x in xs if all(abs(x - p) > 6 for p in NORTH_PORCH)],
       "south": [x for x in xs if not (SW_END - 4 < x < SE_END + 4)],
       "west": zs}

# north wall (the sea front): runs east -> west so its outside (the right of the way... the engine's local +z) is north
def run_ops(vals, a_coord, sign, doors=True):
    return [(sign * (v - a_coord), DW, 0, DS, False) for v in vals]


cN = HZ0 + T / 2; cS = HZ1 - T / 2; cW = HX0 + T / 2; cE = HX1 - T / 2
wall("north wall", (HX1, cN), (HX0, cN), T,
     [(H1, run_ops(sorted(OPEN["north"] | set(NORTH_PORCH)), HX1, -1)),
      (H2, [(HX1 - x, WW, WSILL, WS, True) for x in WIN["north"]])],
     "the hall's walls, white marble: its doors below, its windows above, 27 m to the green-tiled eave")
wall("west wall", (cW, HZ0), (cW, HZ1), T,
     [(H1, run_ops(sorted(OPEN["west"]), HZ0, 1)), (H2, [(z - HZ0, WW, WSILL, WS, True) for z in WIN["west"]])])
wall("south wall west", (HX0, cS), (SW_END, cS), T,
     [(H1, run_ops(sorted(x for x in OPEN["south"] if x < 0), HX0, 1)), (H2, [(x - HX0, WW, WSILL, WS, True) for x in WIN["south"] if x < SW_END - 4])])
wall("south wall east", (SE_END, cS), (HX1, cS), T,
     [(H1, run_ops(sorted(x for x in OPEN["south"] if x > 0), SE_END, 1)), (H2, [(x - SE_END, WW, WSILL, WS, True) for x in WIN["south"] if x > SE_END + 4])])
wall("qibla wall", (cE, HZ1), (cE, HZ0), T, [(H1, [(HZ1 - 0.0, 6.0, 0, 10.0, False)]), (H2, [])],
     "the qibla wall, the mihrab's arch in its middle")

# the doors' dressing: alfiz, voussoirs, zellige spandrels, the tiled canopy; blind ones closed by their bronze leaves
FN = Face(0, HZ0, math.pi, P)             # the north front (its outside -z)
FS = Face(0, HZ1, 0.0, P)                 # the south front
FWf = Face(HX0, 0, -Q, P)                 # the west front
# (a Face's u runs along its local +x: north (yaw pi) toward -x, south toward +x, west (yaw -Q) toward +z)
open_spots = [(FN, -x) for x in OPEN["north"]] + [(FS, x) for x in OPEN["south"]] + [(FWf, z) for z in OPEN["west"] if z != 0.0]
blind_spots = [(FN, -x) for x in BLIND["north"]] + [(FS, x) for x in BLIND["south"]] + [(FWf, z) for z in BLIND["west"]]
M.portal(D, "doors", open_spots, DW, DS, about="the doorways' dressing: the carved alfiz round each arch, its voussoirs, zellige spandrels and a canopy of green tiles")
M.portal(D, "blind doors", blind_spots, DW, DS, leaf=True)
# the bronze leaves of the open doors stand folded back inside, against the reveal
leaves = []
for f, u in open_spots:
    for sg in (-1, 1):
        leaves.append(f.at(u + sg * (DW / 2 - .15), 0, -T - DW / 4, Q))
add("door leaves", {"type": "box", "width": r4(DW / 2), "length": .2, "height": r4(DS + 2.5), "at": leaves},
    "the doors: titanium-bronze leaves, standing open inside")
# the windows' frames: a carved stone band round each
wf = [(FN, -x) for x in WIN["north"]] + [(FS, x) for x in WIN["south"]] + [(FWf, z) for z in WIN["west"]]
add("window bands", {"type": "sweep", "profile": M.brise_band(WW, .35, H1 + WS), "path": [[0, 0, -.02], [0, 0, .14]], "step": 1.0,
                     "at": [f.at(u, 0, 0) for f, u in wf]}, "the windows' carved surrounds")
# the pilasters between the bays, to the eave
pil = [(FN, -x) for x in [-102 + 12 * k for k in range(1, 17)]] + [(FS, x) for x in [-102 + 12 * k for k in range(1, 17)] if not (SW_END - 3 < x < SE_END + 3)] + \
      [(FWf, z) for z in [-42.0 + 12 * k for k in range(8)]]
add("pilasters", {"type": "box", "width": 1.4, "length": .5, "height": r4(EAVE), "at": [f.at(u, 0, .25) for f, u in pil]},
    "the marble pilasters between the bays")
# the eave on the walls' heads, all round but the qibla side (the madrasa stands there)
M.tiled_eave(D, "hall eave", [(FN, HX1 - HX0, EAVE), (Face((HX0 + SW_END) / 2, HZ1, 0.0, P), r4(SW_END - HX0 - 2.0), EAVE),
                               (Face((SE_END + HX1) / 2 + 1.0, HZ1, 0.0, P), r4(HX1 - SE_END - 2.0), EAVE), (FWf, HZ1 - HZ0, EAVE)], depth=2.4)

# the north porches on the sea front (OSM: 3.7 m proud of the wall): two piers and a lintel round the doorway, dressed
# as the other doors -- alfiz, voussoirs, zellige spandrels -- with a green-tiled roof, the wall's own door behind
PD, PW, PH = 3.7, 9.5, 18.5
pp, pl, pr = [], [], []
for x in NORTH_PORCH:
    for sg in (-1, 1):
        pp.append([r4(x + sg * (DW / 2 + (PW - DW) / 4)), P, r4(HZ0 - PD / 2), 0])
    pl.append([r4(x), r4(P + 14.6), r4(HZ0 - PD / 2), 0])
    pr.append([r4(x), r4(P + PH), r4(HZ0 - PD / 2 - .2), 0])
add("north porch piers", {"type": "box", "width": r4((PW - DW) / 2), "length": PD, "height": PH, "at": pp},
    "the two porches on the sea front, 3.7 m out of the wall: piers, a lintel and a green-tiled roof round a doorway")
add("north porch lintel", {"type": "box", "width": DW, "length": PD, "height": r4(PH - 14.6), "at": pl})
add("north porch roof", {"type": "roof", "form": "hip", "width": r4(PW + .8), "length": r4(PD + .4), "pitch": 30, "overhang": 0, "at": pr})
M.portal(D, "porches", [(Face(0, HZ0 - PD, math.pi, P), -x) for x in NORTH_PORCH], DW, DS, frame=.9, canopy=.01, canopy_pitch=5, band=.55)
add("west portal", {"type": "component", "use": "components/bab", "params": {"W": 16.0, "H": 25.0, "D": 3.0, "dw": 7.0, "ds": 12.0, "over": .3, "bn": 7,
                                                                           "crest": "merlons", "vd": .9},
                    "at": [[HX0, P, 0, -Q]]}, "the great west portal on the hall's axis, facing the sea")

# ---- the hall inside: the middle nave's arcades, the mezzanines, the ceilings ---------------------------------------
NZ0, NZ1, NX0, NX1, NT = -31.0, 19.0, -92.0, 90.0, 2.5      # the middle nave between its arcades
NH = 33.0                                                    # its arcades' top (40 over the sea level ... 33 over the floor)
ops, _ = M.arcade_ops(NX1 - NX0, 11.0, 7.0, 16.0)
for nm, z in (("nave arcade north", NZ0), ("nave arcade south", NZ1)):
    wall(nm, (NX0, z), (NX1, z), NT, [(NH, [(o["at"], 7.0, 0, 16.0, False) for o in ops])],
         "the middle nave's arcades: pointed horseshoe arches 7 m wide on piers 4 m square, 33 m to the roof deck" if z == NZ0 else None, head=dict(brise(), per90=4))
ops2, _ = M.arcade_ops(NZ1 - NZ0 - NT, 11.0, 7.0, 16.0)
for nm, x in (("nave arcade west", NX0), ("nave arcade east", NX1)):
    wall(nm, (x, NZ0 + NT / 2), (x, NZ1 - NT / 2), NT, [(NH, [(o["at"], 7.0, 0, 16.0, False) for o in ops2])], head=dict(brise(), per90=4))
# the piers' marble bases and their capital bands at the arches' springing
def piers(ops, L):
    us = [o["at"] for o in ops]
    mids = [(us[i] + us[i + 1]) / 2 for i in range(len(us) - 1)]
    ends = [(us[0] - 3.5) / 2, (L + us[-1] + 3.5) / 2]
    return [(u, (us[1] - us[0]) - 7.0) for u in mids] + [(ends[0], us[0] - 3.5), (ends[1], L - us[-1] - 3.5)]
pb, pc = [], []
for z in (NZ0, NZ1):
    for u, pw in piers(ops, NX1 - NX0):
        pb.append(([r4(NX0 + u), P, z, 0], pw)); pc.append(([r4(NX0 + u), r4(P + 16.0 - .9), z, 0], pw))
for x in (NX0, NX1):
    for u, pw in piers(ops2, NZ1 - NZ0 - NT):
        pb.append(([x, P, r4(NZ0 + NT / 2 + u), Q], pw)); pc.append(([x, r4(P + 16.0 - .9), r4(NZ0 + NT / 2 + u), Q], pw))
for nm, lst, h, grow in (("nave pier bases", pb, 1.1, .6), ("nave pier capitals", pc, .9, .4)):
    by = {}
    for at, pw in lst: by.setdefault(r4(pw), []).append(at)
    for k, (pw, ats) in enumerate(sorted(by.items())):
        add(f"{nm} {k + 1}" if len(by) > 1 else nm, {"type": "box", "width": r4(pw + grow), "length": r4(NT + grow), "height": h, "flatRoof": True, "at": ats},
            {"nave pier bases": "the piers' marble bases", "nave pier capitals": "their carved capital bands at the springing"}[nm] if k == 0 else None)
# the mezzanines: decks 9 m up over the side naves, on arcades whose upper arches are screened in cedar
MZ = 9.0
for nm, z in (("mezzanine arcade north", -41.0), ("mezzanine arcade south", 37.0)):
    lo, n_lo = M.arcade_ops(HX1 - HX0 - 2 * T, 12.0, 6.0, 2.6)
    hi, n_hi = M.arcade_ops(HX1 - HX0 - 2 * T, 12.0, 7.0, 7.9)
    wall(nm, (HX0 + T, z), (HX1 - T, z), 1.6, [(MZ, [(o["at"], 6.0, 0, 2.6, False) for o in lo]), (EAVE - 1 - MZ, [(o["at"], 7.0, 1.1, 7.9, False) for o in hi])],
         "the arcades under the women's galleries: low arches below, tall arches above with a breast wall and cedar screens" if z < 0 else None)
    add(nm.replace("arcade", "screens"), {"type": "sweep", "profile": brise_outline(7.0, 7.9 - 1.1 + brise_crown(7.0)), "path": [[0, 0, -.06], [0, 0, .06]], "step": 1.0,
                                          "at": [[r4(HX0 + T + o["at"]), r4(P + MZ + 1.1), r4(z), 0] for o in hi]},
        "the mashrabiya: carved cedar screens in the galleries' arches" if z < 0 else None)
# the decks: the north one between the outer wall and its arcade; the south one round the minaret's corner
add("mezzanine north", {"type": "box", "width": 142.0, "length": r4(-41.0 - .8 - (HZ0 + T)), "height": .5,
                        "at": [[-1.0, r4(P + MZ - .5), r4((HZ0 + T + -41.8) / 2), 0]]}, "the women's galleries, 9 m over the floor")
y49 = HZ1 - T
add("mezzanine south", {"type": "prism", "plan": {"points": [[-72, 37.8], [70, 37.8], [70, y49], [r4(SE_END), y49], [MC[0], r4(MC[1] - MH)], [r4(SW_END), y49], [-72, y49]]},
                        "height": .5, "at": [[0, r4(P + MZ - .5), 0, 0]]})
# their stairs, at both ends of each
for k, (x, z, d) in enumerate(((-72.0, -47.5, "+x"), (70.0, -47.5, "-x"), (-72.0, 47.5, "+x"), (70.0, 47.5, "-x"))):
    fl, L = top_flight(x, z, d, P + .1, P + MZ, 3.0, run=.3, rise=.18)
    add(f"mezzanine stair {k + 1}", fl, "the galleries' stairs, straight flights along the outer walls at their ends" if k == 0 else None)
# the ceilings: carved and painted cedar -- the side naves' at 26 m (their tops the roof terraces at 27), the middle nave's at 40
rect = tiles(HX0 + T, HZ0 + T, HX1 - T, HZ1 - T, [(NX0 - NT / 2, NZ0 - NT / 2, NX1 + NT / 2, NZ1 + NT / 2)])
D.slabs("side ceiling", rect, P + EAVE - 1.0, h=1.0, flatRoof=True,
        about="the side naves' ceilings, carved and painted cedar, the roof terraces over them")
CX0, CX1, CZ0, CZ1 = -92.0, 90.0, -45.0, 38.0                 # the raised middle (OSM 27-40)
CH = 13.0
wall("clerestory north", (CX1, CZ0), (CX0, CZ0), 1.2, [(CH, [(u, 3.0, 3.0, 6.5, True) for u in [6.0 + 10 * k for k in range(18)]])],
     "the raised middle over the side naves, its windows over the roof terraces", y=P + EAVE)
wall("clerestory south", (CX0, CZ1), (CX1, CZ1), 1.2, [(CH, [(u, 3.0, 3.0, 6.5, True) for u in [6.0 + 10 * k for k in range(18)]])], y=P + EAVE)
wall("clerestory west", (CX0, CZ0 + .6), (CX0, CZ1 - .6), 1.2, [(CH, [(u, 3.0, 3.0, 6.5, True) for u in [6.5 + 10 * k for k in range(8)]])], y=P + EAVE)
wall("clerestory east", (CX1, CZ1 - .6), (CX1, CZ0 + .6), 1.2, [(CH, [(u, 3.0, 3.0, 6.5, True) for u in [6.5 + 10 * k for k in range(8)]])], y=P + EAVE)
fc = [Face((CX0 + CX1) / 2, CZ0 - .6, math.pi, P + EAVE), Face((CX0 + CX1) / 2, CZ1 + .6, 0, P + EAVE), Face(CX0 - .6, (CZ0 + CZ1) / 2, -Q, P + EAVE),
      Face(CX1 + .6, (CZ0 + CZ1) / 2, Q, P + EAVE)]
M.tiled_eave(D, "clerestory eave", [(fc[0], CX1 - CX0, CH), (fc[1], CX1 - CX0, CH), (fc[2], CZ1 - CZ0, CH), (fc[3], CZ1 - CZ0, CH)], depth=1.8)
YD = P + EAVE + CH                                            # 47 over the sea: 40 over the floor
SX0, SX1, SZ0, SZ1 = -36.6, 40.6, -31.0, 19.0                # the sliding roof's bay (OSM 50-60)
D.slabs("upper ceiling", tiles(CX0 - .6, CZ0 - .6, CX1 + .6, CZ1 + .6, [(SX0 + 1, SZ0 + 1, SX1 - 1, SZ1 - 1)]), YD - .6, h=.6, flatRoof=True,
        about="the middle nave's ceiling of carved cedar, 40 m up, and the roof deck over it")
add("upper roof", {"type": "roof", "form": "pent", "width": 169.0, "length": 69.0, "top": [151.0, 50.0], "pitch": 47, "overhang": .4, "at": [[-1.5, r4(YD), -6.0, 0]]},
    "the green-tiled roofs over the hall's middle, 40-50 m (OSM): a skirt round the block of the sliding roof and its rails")
# the sliding roof: its bay walled round, the two silver bays either side where its halves run on their rails
wall("roof bay north", (SX1, SZ0 + .5), (SX0, SZ0 + .5), 1.0, [(10.0, [(u, 3.0, 2.0, 5.0, True) for u in [5.0 + 7.6 * k for k in range(10)]])], y=YD,
     about="the walls of the sliding roof's bay, glazed, 40-50 m")
wall("roof bay south", (SX0, SZ1 - .5), (SX1, SZ1 - .5), 1.0, [(10.0, [(u, 3.0, 2.0, 5.0, True) for u in [5.0 + 7.6 * k for k in range(10)]])], y=YD)
wall("roof bay west", (SX0 + .5, SZ0 + 1), (SX0 + .5, SZ1 - 1), 1.0, [(10.0, [])], y=YD)
wall("roof bay east", (SX1 - .5, SZ1 - 1), (SX1 - .5, SZ0 + 1), 1.0, [(10.0, [])], y=YD)
add("roof rails", {"type": "box", "width": 40.0, "length": 50.0, "height": 10.0, "flatRoof": True, "at": [[-56.8, r4(YD), -6.0, 0], [57.2, r4(YD), -6.0, 0]]},
    "the silver bays either side of the opening: the sliding roof's two halves run out over them on rails")
add("sliding roof ceiling", {"type": "box", "width": r4(SX1 - SX0 - 2), "length": r4(SZ1 - SZ0 - 2), "height": .6, "flatRoof": True,
                             "at": [[r4((SX0 + SX1) / 2), r4(YD + 9.4), r4((SZ0 + SZ1) / 2), 0]]},
    "the sliding roof's underside: carved cedar, 50 m up (it opens in five minutes, 1,100 tonnes)")
add("sliding roof", {"type": "roof", "form": "hip", "width": r4(SX1 - SX0 + .6), "length": r4(SZ1 - SZ0 + .6), "pitch": 21.8, "overhang": .3,
                     "at": [[r4((SX0 + SX1) / 2), r4(YD + 10.0), r4((SZ0 + SZ1) / 2), 0]]},
    "the SLIDING ROOF, 3,400 m2 of green tiles in two halves, to 60 m")
add("sliding roof seam", {"type": "box", "width": .5, "length": r4(SZ1 - SZ0 + 1.2), "height": .5, "at": [[2.0, r4(YD + 10.0), r4((SZ0 + SZ1) / 2), 0]]})
add("roof rail tracks", {"type": "box", "width": 40.0, "length": .4, "height": .3, "at": [[x, r4(YD + 10.0), z, 0] for x in (-56.8, 57.2) for z in (-28.0, 16.0)]})
# the floor, the chandeliers, the mihrab
add("hall floor", {"type": "box", "width": r4(HX1 - HX0 - 2 * T), "length": r4(HZ1 - HZ0 - 2 * T - .2), "height": .1, "walked": True,
                   "at": [[0, P, -.1, 0]]}, "the hall's floor: marble, its prayer carpets in rows toward the qibla")
CH_PTS = [[x, z] for x in (-60.0, -30.0, 2.0, 34.0, 64.0) for z in (-6.0,)] + [[x, z] for x in (-50.0, 50.0) for z in (-40.0, 30.0)]
CH_Y = P + 15.0                                                              # their foot; each hangs on a rod from the ceiling over it
CHS = [(x, z) for x, z in CH_PTS if abs(z) < 20]
for nm, top, sel in (("chandeliers rods", YD - .6, lambda x: not (SX0 + 1 < x < SX1 - 1)), ("chandeliers rods high", YD + 9.4, lambda x: SX0 + 1 < x < SX1 - 1)):
    add(nm, {"type": "column", "radius": .08, "height": r4(top - CH_Y - 4.0), "sides": 6, "at": [[x, r4(CH_Y + 4.0), z, 0] for x, z in CHS if sel(x)]})
add("chandeliers", {"type": "loft", "axis": "y", "sides": 16, "sections": [{"s": 0, "a": .4, "b": .4}, {"s": .8, "a": 3.2, "b": 3.2}, {"s": 2.4, "a": 3.6, "b": 3.6},
                                                                         {"s": 3.4, "a": 1.4, "b": 1.4}, {"s": 4.0, "a": .3, "b": .3}],
                    "at": [[x, r4(CH_Y), z, 0] for x, z in CHS]},
    "the chandeliers of Murano glass down the middle nave (56 in the hall), each on its chain from the ceiling")

# the mihrab: its chamber behind the qibla wall, through the madrasa, under its own green roof
MX0, MX1, MZ0, MZ1 = HX1, 120.6, -9.0, 9.3
wall("mihrab north", (MX0, MZ0 + .5), (MX1, MZ0 + .5), 1.0, [(20.0, [])], "the mihrab's chamber behind the qibla wall, 20 m high")
wall("mihrab south", (MX1, MZ1 - .5), (MX0, MZ1 - .5), 1.0, [(20.0, [])])
wall("mihrab east", (MX1 - .5, MZ1), (MX1 - .5, MZ0), 1.0, [(20.0, [])])
add("mihrab ceiling", {"type": "box", "width": r4(MX1 - MX0 - 1), "length": r4(MZ1 - MZ0 - 2), "height": .6, "flatRoof": True,
                       "at": [[r4((MX0 + MX1 - 1) / 2), r4(P + 19.4), r4((MZ0 + MZ1) / 2), 0]]})
add("mihrab roof", {"type": "roof", "form": "hip", "width": r4(MX1 - MX0 + .6), "length": r4(MZ1 - MZ0 + .6), "pitch": 30, "overhang": .3,
                    "at": [[r4((MX0 + MX1) / 2), r4(P + 20.0), r4((MZ0 + MZ1) / 2), 0]]})
fm = Face(MX1 - 1.0, (MZ0 + MZ1) / 2, -Q, P)
add("mihrab niche", {"type": "sweep", "profile": brise_outline(5.0, 13.0), "path": [[0, 0, 0], [0, 0, .25]], "step": 1.0, "at": [fm.at(0, 1.0)]},
    "the mihrab: a niche of carved marble and zellige in the chamber's end")
add("mihrab frame", {"type": "box", "width": 9.0, "length": .15, "height": 16.0, "at": [fm.at(0, .5, -.05)]})
M.portal(D, "mihrab arch", [(Face(HX1 - T, (MZ0 + MZ1) / 2, -Q, P), 0.0)], 6.0, 10.0, canopy=.01, canopy_pitch=5,
         about="the mihrab's arch in the qibla wall, framed in carved marble and zellige")
add("hall", {"type": "interior", "plan": {"rect": [r4(HX1 - HX0 - 2 * T), r4(HZ1 - HZ0 - 2 * T)]}, "height": r4(EAVE - 1.0), "at": [[0, P, 0, 0]]},
    "the prayer hall's air")
add("nave", {"type": "interior", "plan": {"rect": [r4(NX1 - NX0 - NT), r4(NZ1 - NZ0 - NT)]}, "height": r4(EAVE + CH - .6), "at": [[r4((NX0 + NX1) / 2), P, r4((NZ0 + NZ1) / 2), 0]]})
add("mihrab room", {"type": "interior", "plan": {"rect": [r4(MX1 - MX0 - 1), r4(MZ1 - MZ0 - 2)]}, "height": 19.4,
                    "at": [[r4((MX0 + MX1 - 1) / 2), P, r4((MZ0 + MZ1) / 2), 0]]})

# =====================================================================================================================
# 3. THE ABLUTION HALL, under the hall's south-west
# =====================================================================================================================
add("ablution ceiling", {"type": "box", "width": r4(AB[2] - AB[0]), "length": r4(AB[3] - AB[1]), "height": .6, "flatRoof": True,
                         "at": [[r4((AB[0] + AB[2]) / 2), r4(P - .6), r4((AB[1] + AB[3]) / 2), 0]]},
    "the hall's floor over the ablution hall, on its columns")
cols = [[x, PB, z, 0] for x in (-80.0, -66.0, -52.0, -34.0) for z in (8.0, 20.0, 32.0, 44.0) if not (x == -34.0 and z == 44.0)]
add("ablution columns", {"type": "column", "radius": .7, "height": r4(P - .6 - PB), "sides": 12, "at": cols},
    "the ablution hall's columns of marble")
add("ablution capitals", {"type": "box", "width": 2.0, "length": 2.0, "height": .7, "at": [[c[0], r4(P - .6 - .7), c[2], 0] for c in cols]},
    "their carved impost blocks under the ceiling")
M.lotus_fountain(D, "lotus", [[x, PB, z, 0] for x in (-73.0, -59.0, -43.0, -27.0) for z in (14.0, 26.0, 38.0) if not (x == -43.0 and z == 38.0)], r=1.3, h=1.5, basin=2.2,
                 about="the LOTUS FOUNTAINS of the ablution hall: a stem out of a star basin, an open flower of stone")
fl, L = top_flight((WELL[0] + WELL[2]) / 2, WELL[3], "+z", PB, P, WELL[2] - WELL[0], run=.3, rise=.18)
add("ablution stair", fl, "the stair down to the ablution hall from the court")
add("ablution hall", {"type": "interior", "plan": {"rect": [r4(AB[2] - AB[0]), r4(AB[3] - AB[1])]}, "height": r4(P - .6 - PB),
                      "at": [[r4((AB[0] + AB[2]) / 2), PB, r4((AB[1] + AB[3]) / 2), 0]]})


# =====================================================================================================================
# 4. THE MINARET: 25 m square at 45 degrees, the shaft to 172, the lantern to 190, dome and jamur to 210
# =====================================================================================================================
SH, LW, LH = 172.0, 16.6, 18.0
WELL_W, MT = 4.0, (MW - 4.0) / 2                    # the lift's well through the core; the shaft's walls round it
c45, s45 = math.cos(MY), math.sin(MY)


def mat(lx, ly, lz, dyaw=0.0):
    """the minaret's frame (its local x, z; y over the platform) to the building's [x, y, z, yaw]"""
    return [r4(MC[0] + lx * c45 + lz * s45), r4(P + ly), r4(MC[1] - lx * s45 + lz * c45), r4(MY + dyaw)]


# the shaft: four walls round the well; the door into the court on its south-east face (local +z), a passage to the lift
for nm, (x0, z0, x1, z1), ops in (("minaret shaft south", (-MW / 2, MW / 2 - MT / 2, MW / 2, MW / 2 - MT / 2), [(MW / 2, 2.4, 0, 3.2, False)]),
                                  ("minaret shaft north", (MW / 2, -MW / 2 + MT / 2, -MW / 2, -MW / 2 + MT / 2), []),
                                  ("minaret shaft east", (MW / 2 - MT / 2, WELL_W / 2, MW / 2 - MT / 2, -WELL_W / 2), []),
                                  ("minaret shaft west", (-MW / 2 + MT / 2, -WELL_W / 2, -MW / 2 + MT / 2, WELL_W / 2), [])):
    a, b = mat(x0, 0, z0), mat(x1, 0, z1)
    wall(nm, (a[0], a[2]), (b[0], b[2]), MT, [(SH, ops)],
         "the MINARET's shaft, 25 m square and 172 m to its terrace: walls of concrete faced in stone and zellige round a "
         "well where the lift runs" if nm.endswith("south") else None)
# its faces' dressing, the same on all four
faces = [Face(*(lambda m: (m[0], m[2]))(mat(MW / 2 * math.sin(k * Q), 0, MW / 2 * math.cos(k * Q))), MY + k * Q, P) for k in range(4)]
add("minaret plinth", {"type": "box", "width": MW + .8, "length": .4, "height": 5.0, "at": [f.at(0, 0, .2) for f in faces[1:]]}, "the marble plinth")
add("minaret plinth by the door", {"type": "box", "width": r4((MW + .8) / 2 - 2.9), "length": .4, "height": 5.0,
                                   "at": [faces[0].at(sg * ((MW + .8) / 4 + 1.45), 0, .2) for sg in (-1, 1)]})
M.portal(D, "minaret door", [(faces[0], 0.0)], 2.4, 3.2, frame=.5, proud=.65, canopy=1.4, band=.3, about="the minaret's door on the court, to the lift")
for nm, v0, w, h in (("minaret lower panel", 12.0, 15.0, 56.0), ("minaret upper panel", 98.0, 18.0, 60.0)):
    add(nm + " frame", {"type": "sweep", "profile": [[-w / 2 - 1.2, -1.2], [w / 2 + 1.2, -1.2], [w / 2 + 1.2, h + 1.2], [-w / 2 - 1.2, h + 1.2]], "path": [[0, 0, -.1], [0, 0, .18]], "step": 1.0,
                        "at": [f.at(0, v0) for f in faces]}, "the alfiz framing each great panel")
    add(nm, {"type": "sweep", "profile": brise_outline(w, h - 2.0), "path": [[0, 0, -.1], [0, 0, .34]], "step": 1.0, "at": [f.at(0, v0 + 1.0) for f in faces]},
        {"minaret lower panel": "the lower panel of each face: a great blind arch in carved stone, its sebka of lozenges",
         "minaret upper panel": "the upper panel: a great blind arch in green and turquoise zellige over its sebka"}[nm])
    if nm == "minaret lower panel":
        M.sebka(D, nm + " sebka", [(f, 0.0, v0 + 6.0) for f in faces], w - 4.0, h - 16.0, cell=2.2, n0=.34)
    else:   # the upper: the interlaced net, raised stone strands over the zellige, up to the arch's springing; a zellige border in the alfiz
        M.sebka_net(D, nm + " sebka", [(f, 0.0, v0 + 4.0) for f in faces], w - 2.6, 37.0, a=2.1, t=.24, n0=.34)
        add(nm + " border", {"type": "box", "width": .55, "length": .3, "height": r4(h + 1.5), "at": [f.at(sg * (w / 2 + .75), v0 - .75, .3) for f in faces for sg in (-1, 1)]},
            "the alfiz's zellige border round the upper panel")
        add(nm + " border head", {"type": "box", "width": r4(w + 2.05), "length": .3, "height": .55, "at": [f.at(0, v, .3) for f in faces for v in (v0 - .75, v0 + h + .2)]})
add("minaret twin windows", {"type": "sweep", "profile": brise_outline(2.4, 9.0), "path": [[0, 0, -.2], [0, 0, .32]], "step": 1.0,
                             "at": [f.at(u, 76.0) for f in faces for u in (-3.6, 3.6)]},
    "the paired windows between the panels")
add("minaret window column", {"type": "column", "radius": .3, "height": 6.4, "sides": 8, "at": [f.at(0, 76.0, .3) for f in faces]})
add("minaret bands", {"type": "box", "width": MW + .6, "length": .5, "height": 2.4, "at": [f.at(0, v, .25) for f in faces for v in (6.0, 70.0, 90.0, 162.0)]},
    "the bands of green tile round the shaft")
add("minaret frieze", {"type": "box", "width": MW + .4, "length": .3, "height": 5.0, "at": [f.at(0, 166.0, .15) for f in faces]},
    "the frieze of zellige under the terrace")
# the terrace at 172, the lift's well open in it; its stepped merlons
tl = tiles(-MW / 2 - .6, -MW / 2 - .6, MW / 2 + .6, MW / 2 + .6, [(-WELL_W / 2, -WELL_W / 2, WELL_W / 2, WELL_W / 2)])
D.slabs("minaret terrace", tl, SH, h=.6, walked=True, cantilever=1.0, place=lambda x, y, z: mat(x, y, z),
        about="the terrace round the lantern, 172 m up (the lift arrives in the lantern)")
mr = [(Face(*(lambda m: (m[0], m[2]))(mat((MW / 2 + .35) * math.sin(k * Q), 0, (MW / 2 + .35) * math.cos(k * Q))), MY + k * Q, P), MW + .4, SH + .6, -.25) for k in range(4)]
M.stepped_merlons(D, "minaret merlons", mr, t=.6, h=1.1, step=2.6, mh=1.8, about="the stepped merlons round the terrace")
# the lantern, dressed like the shaft
add("lantern", {"type": "enclosure", "plan": {"rect": [LW, LW]}, "thickness": 1.0, "height": LH, "glass": False, "interior": True,
                "openings": [{"at": 0, "width": 3.6, "sill": 0, "springing": 6.0, "head": brise()}], "at": [mat(0, SH + .6, 0)]},
    "the LANTERN (the jamur's stage), 16.6 m square to 190 m: an arch out to the terrace in every face")
lfaces = [Face(*(lambda m: (m[0], m[2]))(mat(LW / 2 * math.sin(k * Q), 0, LW / 2 * math.cos(k * Q))), MY + k * Q, P + SH + .6) for k in range(4)]
add("lantern panels", {"type": "box", "width": 11.0, "length": .25, "height": 5.5, "at": [f.at(0, 11.0, .12) for f in lfaces]}, "its zellige panels over the arches")
M.portal(D, "lantern arches", [(f, 0.0) for f in lfaces], 3.6, 6.0, frame=.5, canopy=.01, canopy_pitch=5, band=.35)
add("lantern roof", {"type": "box", "width": r4(LW + .6), "length": r4(LW + .6), "height": .6, "flatRoof": True, "at": [mat(0, SH + .6 + LH, 0)]})
mr2 = [(Face(*(lambda m: (m[0], m[2]))(mat((LW / 2 + .1) * math.sin(k * Q), 0, (LW / 2 + .1) * math.cos(k * Q))), MY + k * Q, P), LW, SH + 1.2 + LH, -.3) for k in range(4)]
M.stepped_merlons(D, "lantern merlons", mr2, t=.5, h=.6, step=1.9, mh=1.4)
YL = SH + 1.2 + LH                                           # 190 over the platform... (OSM: the lantern 172-190)
add("lantern dome", {"type": "dome", "radius": 4.7, "thickness": 0, "sides": 16, "head": {"profile": "pointed", "spread": .5}, "at": [mat(0, YL, 0)]},
    "the little dome on the lantern, green tiles, 190-194 m")
yb = P + YL + 4.7 * math.sqrt(2)
add("jamur rod", {"type": "column", "radius": .2, "height": r4(P + 210.0 - yb + .3), "sides": 8, "at": [[MC[0], r4(yb - .3), MC[1], 0]]})
balls(add, "jamur", [[MC[0], yb + 1.6, MC[1]], [MC[0], yb + 4.6, MC[1]], [MC[0], yb + 7.0, MC[1]]], 1.2, about="the jamur: three gilded balls on their rod, to 210 m", sides=12)
add("jamur crescent", {"type": "column", "radius": .7, "height": .25, "sides": 12, "at": [[MC[0], r4(P + 209.0), MC[1], 0]]})
add("laser", {"type": "marker", "role": "light", "at": [[MC[0], r4(P + 210.2), MC[1], r4(math.radians(-90.0 + 93.0 - 3.02))]],
              "data": {"color": "#7cff7c", "range": 30000}},
    "the laser at the top that points toward Mecca at night (a marker: its bearing about 93 degrees)")
# the lift: the car in the well, its doors toward the passage; a head in the lantern round the well
add("lift head", {"type": "enclosure", "plan": {"rect": [4.6, 4.6]}, "thickness": .3, "height": 3.2, "glass": False,
                  "openings": [], "faces": {"0": [{"at": 0, "width": 1.6, "sill": 0, "springing": 2.4, "head": {"profile": "flat"}}]},
                  "at": [mat(0, SH + .6, 0)]})
add("elevator", {"type": "marker", "role": "elevator", "at": [mat(0, 0, 0, -Q)],
                 "data": {"ys": [P, r4(P + SH + .6)], "door": 2.0, "wall": .3, "shaft": [-1.8, 1.8, -1.8, 1.8]}},
    "the lift: from the minaret's door on the court to the lantern at 172 m (the real minaret has lifts)")
add("lantern room", {"type": "interior", "plan": {"rect": [r4(LW - 2), r4(LW - 2)]}, "height": LH, "at": [mat(0, SH + .6, 0)]})


# =====================================================================================================================
# 5. THE COURT round the minaret's foot: galleries and three pavilions (OSM: 15 and 17 m)
# =====================================================================================================================
CC = -3.5                                                    # its axis
GH = 15.0
inner = {"w": (-55.5, 51.0), "wb": (-55.5, 78.0), "tip": (CC, 108.5), "eb": (48.5, 78.0), "e": (48.5, 51.0)}
PAV = {"west": (-57.5, 87.0, 0.0), "south": (CC, 115.5, Q / 2), "east": (50.5, 87.0, 0.0)}
mid = (CC, 70.0)
# (the diagonal galleries stop where their back corner meets the pavilion's face; a solid corner pier fills the wedge
#  between: a gallery run on into a pavilion would leave its deck inside the pavilion, over ground nobody reaches)
def diag_end(a, b, xface, depth=13.0):
    """the end of the gallery a -> b moved along it so its back corner (depth out, away from the court) is on x = xface;
    with the wedge it leaves against that face"""
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L
    nx, nz = -uz, ux
    if (mid[0] - a[0]) * nx + (mid[1] - a[1]) * nz > 0: nx, nz = -nx, -nz
    t = (xface - a[0] - depth * nx) / ux
    e = (a[0] + ux * t, a[1] + uz * t)
    tc = (xface - a[0]) / ux
    return e, [[r4(xface), r4(a[1] + uz * tc)], [r4(e[0]), r4(e[1])], [r4(xface), r4(e[1] + depth * nz)]]
mid = (CC, 70.0)
SW0, wedge_w = diag_end((-47.0, 86.0), (-12.0, 104.0), -48.5)
SE1, wedge_e = diag_end((40.0, 86.0), (5.0, 104.0), 41.5)
for k, w in enumerate((wedge_w, wedge_e)):
    add(f"court corner {k + 1}", {"type": "prism", "plan": {"points": w}, "height": 15.0, "flatRoof": True, "at": [[0, P, 0, 0]]},
        "the solid corners where the diagonal galleries meet the pavilions" if k == 0 else None)
M.riwaq(D, "court west", (-55.5, HZ1), (-55.5, 77.0), mid, 11.0, GH, y0=P, doors=(.5,), ends=0.0,
        about="the court's galleries, 15 m tall: an arcade of pointed horseshoe arches to the court, doors out to the esplanade")
M.riwaq(D, "court east", (48.5, 77.0), (48.5, HZ1), mid, 10.0, GH, y0=P, doors=(.5,))
M.riwaq(D, "court south west", SW0, (-12.0, 104.0), mid, 13.0, GH, y0=P, doors=(.5,))
M.riwaq(D, "court south east", (5.0, 104.0), SE1, mid, 13.0, GH, y0=P, doors=(.5,))
for k, (nm, (x, z, yaw)) in enumerate(PAV.items()):
    w = 16.0 if nm == "south" else 18.0
    add(f"pavilion {nm}", {"type": "prism", "plan": {"rect": [w, w if nm == "south" else 22.0]}, "height": 17.0, "flatRoof": True, "at": [[x, P, z, r4(yaw)]]},
        "the court's corner pavilions, 17 m, under green pyramids" if k == 0 else None)
    add(f"pavilion {nm} roof", {"type": "roof", "form": "pyramid", "width": r4(w + 1.4), "length": r4((w if nm == "south" else 22.0) + 1.4), "pitch": 32, "overhang": 0,
                                "at": [[x, r4(P + 17.0), z, r4(yaw)]]})
# the pavilions' dressing: a zellige frieze under a green-tiled eave on every face, a tall blind arch in its alfiz on the
# faces toward the esplanade
pfr, pbl, pal, pev = [], [], [], []
for nm, (x, z, yaw) in PAV.items():
    w = 16.0 if nm == "south" else 18.0; l = w if nm == "south" else 22.0
    for k in range(4):
        ang = yaw + k * Q; hd = (l if k % 2 == 0 else w) / 2; L = w if k % 2 == 0 else l
        f = Face(x + math.sin(ang) * hd, z + math.cos(ang) * hd, ang, P, L)
        pfr.append(f.at(0, 13.4, .15)); pev.append((f, r4(L + .2), 16.6))
        if (nm == "south" and k in (0, 3)) or (nm != "south" and k == 0):
            pbl.append(f.at(0, 1.0)); pal.append(f.at(0, .5))
add("pavilion alfiz", {"type": "sweep", "profile": [[-4.6, 0], [4.6, 0], [4.6, 12.9], [-4.6, 12.9]], "path": [[0, 0, -.1], [0, 0, .16]], "step": 1.0, "at": pal})
add("pavilion blind arches", {"type": "sweep", "profile": brise_outline(7.0, 11.4), "path": [[0, 0, -.1], [0, 0, .3]], "step": 1.0, "at": pbl},
    "their tall blind arches of carved stone toward the esplanade")
add("pavilion frieze", {"type": "box", "width": 15.6, "length": .3, "height": 1.6, "at": pfr}, "the pavilions' zellige friezes")
M.tiled_eave(D, "pavilion eave", pev, depth=1.4)
# the pavilions' blind portals toward the esplanade
pv = [(Face(-57.5 - 9.0, 87.0, -Q, P), 0.0), (Face(50.5 + 9.0, 87.0, Q, P), 0.0)]
M.portal(D, "pavilion doors", pv, 4.0, 6.5, leaf=True)

# =====================================================================================================================
# 6. THE MADRASA: half round on the qibla side, the mihrab's block through it (OSM 15 m; the octagon 15-20)
# =====================================================================================================================
RC, RR = (125.0, 0.0), 43.0
arc = [[r4(RC[0] + RR * math.sin(math.pi * k / 16)), r4(RC[1] - RR * math.cos(math.pi * k / 16))] for k in range(17)]
dshape = [[HX1, -RR]] + arc + [[HX1, RR]]
north_half = clip(dshape, lambda p: MZ0 - p[1])
south_half = clip(dshape, lambda p: p[1] - MZ1)
middle = clip(clip(clip(dshape, lambda p: p[1] - MZ0), lambda p: MZ1 - p[1]), lambda p: p[0] - MX1)
for k, pc in enumerate((north_half, south_half, middle)):
    add(f"madrasa {k + 1}", {"type": "prism", "plan": {"points": [pt(p) for p in pc]}, "height": 15.0, "flatRoof": True, "at": [[0, P, 0, 0]]},
        "the MADRASA, the Koranic school: half round on the qibla side, two storeys, 15 m (its inside not built)" if k == 0 else None)
af = []
for k in range(16):
    a0, a1 = arc[k], arc[k + 1]
    af.append(M.face_on(a0, a1, P, toward=RC))
add("madrasa arcade", {"type": "sweep", "profile": brise_outline(4.2, 9.0), "path": [[0, 0, -.1], [0, 0, .3]], "step": 1.0, "at": [f.at(0, 1.0) for f in af]},
    "its arcade of blind arches round the curve")
add("madrasa windows", {"type": "sweep", "profile": brise_outline(2.0, 3.0), "path": [[0, 0, -.1], [0, 0, .25]], "step": 1.0, "at": [f.at(0, 10.8) for f in af]})
M.tiled_eave(D, "madrasa eave", [(f, r4(f.L + .25), 15.0 - .4) for f in af], depth=1.6)
add("mihrab octagon", {"type": "enclosure", "plan": {"sides": 8, "radius": 6.4}, "thickness": .8, "height": 4.0, "glass": False, "openings": [],
                       "at": [[127.0, r4(P + 15.0), .15, r4(math.pi / 8)]]}, "the octagonal lantern over the mihrab, on the madrasa's roof")
add("mihrab octagon roof", {"type": "dome", "radius": 6.6, "thickness": 0, "sides": 8, "head": {"profile": "pointed", "spread": .2},
                            "at": [[127.0, r4(P + 19.0), .15, r4(math.pi / 8)]]})
add("madrasa pavilion", {"type": "box", "width": 15.0, "length": 15.0, "height": 2.0, "flatRoof": True, "at": [[110.5, r4(P + 15.0), 32.7, 0]]})
add("madrasa pavilion roof", {"type": "roof", "form": "pyramid", "width": 15.6, "length": 15.6, "pitch": 22, "overhang": 0, "at": [[110.5, r4(P + 17.0), 32.7, 0]]},
    "a pavilion on the madrasa's roof under a green pyramid (OSM 20 m)")

# =====================================================================================================================
# 7. THE ESPLANADE: the arcaded wings of the library and museum, their covered walks, the fountains
# =====================================================================================================================
wings = [f for f in S.find(building="yes") if f.tags.get("building:levels") == "3"]
for k, f in enumerate(sorted(wings, key=lambda f: f.centre[0])):
    add(f"wing {k + 1}", {"type": "prism", "plan": {"points": [pt(p) for p in f.outer]}, "height": 12.5, "flatRoof": True, "at": [[0, P, 0, 0]]},
        "the esplanade's wings, three storeys of white concrete (the library and the museum; insides not built)" if k == 0 else None)
# their dressing: hip roofs of green tiles over the arms, the eave round them, and toward the plaza a ground storey of
# blind pointed-horseshoe arches with the upper storeys' windows over them
ARMS = [((27.3, 286.8), (103.6, 424.5), 22.0), ((91.2, 397.6), (147.0, 366.7), 17.6),
        ((183.56, 197.7), (259.1, 335.8), 21.1), ((192.6, 343.7), (244.6, 314.2), 18.8)]
for k, (m1, m2, W) in enumerate(ARMS):
    f = M.face_on(m1, m2, P)
    add(f"wing roof {k + 1}", {"type": "roof", "form": "hip", "width": r4(f.L + .6), "length": r4(W + .6), "pitch": 18, "overhang": 0,
                               "at": [[r4(f.cx), r4(P + 12.5), r4(f.cz), r4(f.yaw)]]}, "the wings' roofs of green tiles" if k == 0 else None)
PLAZA = (110.0, 260.0)
wa, ww, wev = [], [], []
for f0 in wings:
    pts = [pt(p) for p in f0.outer]
    for i in range(len(pts)):
        a0, a1 = pts[i], pts[(i + 1) % len(pts)]
        L = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
        if L < 4: continue
        f = M.face_on(a0, a1, P)
        ox, oz = f.xz(0, .5)
        if inside(ox, oz, pts): f = Face(f.cx, f.cz, f.yaw + math.pi, P, L)
        wev.append((f, float(math.ceil(L + .3)), 12.1))
        nx, nz = f.s, f.c
        if L < 9 or (PLAZA[0] - f.cx) * nx + (PLAZA[1] - f.cz) * nz <= 0: continue
        m = int((L - 2.0) // 4.2); u0 = -(m - 1) * 4.2 / 2
        wa += [f.at(u0 + 4.2 * i, 0) for i in range(m)]
        ww += [f.at(u0 + 4.2 * i, 8.0) for i in range(m)]
add("wing arches", {"type": "sweep", "profile": M.brise_outline(3.2, 6.6, n=3), "path": [[0, 0, -.1], [0, 0, .25]], "step": 1.0, "at": wa},
    "the wings' ground storey toward the plaza: blind pointed horseshoe arches")
add("wing windows", {"type": "sweep", "profile": M.brise_outline(1.5, 2.8, n=2), "path": [[0, 0, -.1], [0, 0, .12]], "step": 1.0, "at": ww},
    "their upper windows, grilled in bronze")
M.tiled_eave(D, "wing eave", [(f, L, v) for f, L, v in wev], depth=1.2)
WALK_A = [(2.9, 259.6), (39.2, 239.7), (92.5, 337.5), (120.0, 343.0), (133.0, 365.0)]
WALK_B = [(173.0, 164.0), (136.0, 185.0), (189.0, 279.0), (183.0, 309.0), (195.0, 331.0)]
M.colonnade(D, "arcade a", WALK_A, 5.8, 9.0, y0=P, about="the covered walks along the esplanade's wings: arcades of pointed horseshoe arches, green tiled")
M.colonnade(D, "arcade b", WALK_B, 5.8, 9.0, y0=P)
blocked = [f.outer for f in wings]
fpts = [f.centre for f in S.find(amenity="fountain") if BX0 < f.centre[0] < BX1 and BZ0 < f.centre[1] < BZ1]
fpts = [p for p in fpts if not any(inside(p[0], p[1], b) for b in blocked) and inside(p[0], p[1], land)
        and all(math.hypot(p[0] - q[0], p[1] - q[1]) > 3 for q in WALK_A + WALK_B)]
M.lotus_fountain(D, "fountain", [[r4(x), P, r4(z), 0] for x, z in fpts], r=1.4, h=1.8, basin=3.4, sides=8, petals=5,
                 about="the esplanade's fountains (OSM): a star basin, a flower of marble")

D.first(["sea", "platform"])
D.write(f"assets/architecture/{NAME}.json", "Hassan II Mosque",
        "THE HASSAN II MOSQUE, Casablanca (Michel Pinseau, 1986-93) on its survey: the platform out in the Atlantic (the sea on "
        "three sides), the prayer hall 204 x 102 m -- doors of bronze under carved arches, the eave of green tiles at 27 m, the "
        "raised middle to 40, the green roofs to 50 and the sliding roof to 60; inside, the middle nave's arcades of pointed "
        "horseshoe arches, the women's galleries 9 m up behind cedar screens (stairs at their ends), cedar ceilings, the "
        "chandeliers and the mihrab; the ablution hall under it with its lotus fountains; the minaret set at 45 degrees, 25 m "
        "square, 210 m: carved stone and zellige panels with their sebka, the terrace at 172 m with its stepped merlons (a lift "
        "in its core), the lantern, dome and jamur; the court round its foot with its galleries and pavilions; the half-round "
        "madrasa; the esplanade with its fountains and the arcaded wings. Plan and heights " + ATTRIBUTION + ". (code/tools/archgen/hassan_ii.py)",
        era="1986-1993", region="Morocco")

ZEL = ["minaret upper panel", "minaret door spandrels", "minaret frieze", "lantern panels", "doors spandrels", "blind doors spandrels", "mihrab niche",
       "lantern arches spandrels", "mihrab arch spandrels", "pavilion doors spandrels", "porches spandrels", "minaret upper panel border",
       "minaret upper panel border head", "pavilion frieze"]
GREEN = ["minaret bands", "lantern dome", "upper roof", "sliding roof", "mihrab roof", "mihrab octagon roof", "madrasa pavilion roof", "north porch roof"] + \
        [n for n in D.parts if n.endswith(" canopy") or (n.startswith(("hall eave", "clerestory eave", "madrasa eave", "pavilion eave", "wing eave")) and not n.endswith("beam"))
         or (n.startswith(("court ", "arcade ")) and n.endswith(" roof")) or (n.startswith(("pavilion", "wing roof")) and "roof" in n)]
CEDAR = [n for n in D.parts if n.endswith(" beam") or n.startswith(("side ceiling", "upper ceiling")) or n in ("sliding roof ceiling", "mihrab ceiling", "ablution ceiling")
         or (n.startswith(("court ", "arcade ")) and n.endswith(" deck"))]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Hassan II Mosque", "building": f"architecture/{NAME}",
    "_about": "The Hassan II Mosque (code/tools/archgen/hassan_ii.py): white marble and pale stone, zellige in green and turquoise, green glazed roof tiles, "
              "titanium-bronze doors, carved cedar ceilings and screens, gilded jamur, marble paving, the sea.",
    "stone": {"color": "#ece6da", "accent": "#d9d0bf", "pat": "ashlar"},
    "rules": [
        {"parts": ["sea"], "color": "#2f6f8a", "accent": "#285f77", "pat": "plaster", "_about": "the sea"},
        {"parts": ["breakwater"], "pattern": "stone/ashlar", "palette": "marble-grey", "scale": 3, "moss": False, "_about": "the breakwater's blocks"},
        {"parts": [n for n in ZEL if n != "minaret upper panel sebka"], "pattern": "tiles/zellige star", "palette": "glazed-green", "scale": 3, "moss": False, "_about": "zellige, green as the minaret's"},
        {"parts": GREEN, "pattern": "roofs/tube tiles", "palette": "glazed-green", "moss": False, "_about": "green glazed tiles"},
        {"parts": ["minaret lower panel", "minaret lower panel sebka", "minaret upper panel sebka", "window bands", "doors voussoirs", "blind doors voussoirs", "lantern arches voussoirs",
                   "mihrab arch voussoirs", "pavilion doors voussoirs", "minaret door voussoirs", "minaret twin windows", "madrasa arcade", "madrasa windows", "ablution capitals",
                   "porches voussoirs", "pavilion blind arches", "wing arches"] + [n for n in D.parts if n.startswith("nave pier capitals")]
                  + [n for n in D.parts if n.endswith(" blind arches")],
         "pattern": "ornament/star8 strap", "palette": "casablanca-carved", "scale": 3, "moss": False, "_about": "carved stone"},
        {"parts": ["blind doors leaves", "pavilion doors leaves", "door leaves", "wing windows", "roof rail tracks", "sliding roof seam"], "pattern": "materials/metal", "palette": "bronze",
         "moss": False, "_about": "the titanium-bronze doors"},
        {"parts": ["roof rails"], "surface": "floor", "pattern": "roofs/sheet metal", "palette": "marble-grey", "moss": False, "_about": "the silver bays the roof slides over"},
        {"parts": ["mezzanine screens north", "mezzanine screens south"], "pattern": "panels/jali", "palette": "cedar-shingle", "moss": False, "_about": "cedar mashrabiya"},
        {"parts": CEDAR, "surface": "ceiling", "pattern": "ornament/star8 strap", "palette": "cedar-shingle", "scale": 2, "moss": False, "_about": "carved cedar ceilings"},
        {"parts": [n for n in CEDAR if n.endswith(" beam")], "pattern": "timber/wood", "palette": "cedar-shingle", "moss": False},
        {"parts": ["jamur", "jamur rod", "jamur crescent", "chandeliers", "chandeliers rods", "chandeliers rods high"], "pattern": "roofs/gold leaf", "palette": "gold", "moss": False, "_about": "gilding"},
        {"parts": ["hall floor"], "surface": "floor", "pattern": "carpets/prayer rows", "palette": "carpet-green", "moss": False, "_about": "the prayer carpets"},
        {"parts": [n for n in D.parts if n.endswith(" frame") or n in ("pilasters", "minaret plinth", "minaret plinth by the door", "mihrab frame", "pavilion alfiz")]
                  + [n for n in D.parts if n.startswith("nave pier bases")] + [n for n in D.parts if n.endswith(" alfiz") or n.endswith(" alfiz head")],
         "pattern": "stone/marble", "palette": "travertine", "moss": False, "_about": "marble frames"},
        {"parts": [n for n in D.parts if n.startswith("esplanade")] + ["platform", "ablution ceiling", "mezzanine north", "mezzanine south"], "surface": "floor",
         "pattern": "floors/checker diagonal", "palette": "travertine", "scale": 6, "moss": False, "_about": "the marble paving"},
        {"parts": [n for n in D.parts if n.startswith(("lotus", "fountain"))], "pattern": "stone/marble", "palette": "travertine", "moss": False, "_about": "the fountains' marble"},
        {"pattern": "stone/ashlar", "palette": "casablanca-stone", "moss": False, "_about": "pale stone and marble"}]})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
import interiors; interiors.apply("hassan-ii-mosque")   # its carving and lights (interiors.py)
