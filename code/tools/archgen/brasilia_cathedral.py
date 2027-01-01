# THE CATHEDRAL OF BRASILIA (Catedral Metropolitana Nossa Senhora Aparecida; Oscar Niemeyer, engineer Joaquim Cardozo,
# structure 1958-60, consecrated 1970): SIXTEEN boomerang-shaped concrete columns (about 90 t each) standing on a ring
# 60 m across, drawn in to the ring at the waist where they meet and flaring out above it like raised hands -- a
# hyperboloid of revolution. Between them the glass (Marianne Peretti's stained glass, 1990: waves of blue, green, white
# and brown, about 2,000 m2). Most of the church is UNDER the ground: the nave floor sunk about 3 m, entered down a dark
# ramp and through a tunnel under the reflecting pool (12 m wide, 40 cm deep) into the light. On the plaza before the
# ramp the FOUR EVANGELISTS in bronze (Alfredo Ceschiatti and Dante Croce), about 3 m tall; to the right of the entrance
# the free-standing BELL TOWER, 20 m, its four Spanish bells (0.7-3.2 t) under a crossbar; to the left the BAPTISTERY,
# its round white dome rising out of the paving, reached under ground from the nave (Athos Bulcao's tiles inside).
# Inside: the ring of the 60 m tie visible round the nave, the altar on its dais, pews, and Ceschiatti's THREE ANGELS
# (2.22, 3.4 and 4.25 m) hanging on steel cables from the ring at the waist. The sacristy under the pool behind the altar.
#
# PLAN (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/brasilia-cathedral.json, fetched 2026-12-22): the
# cathedral way 66379902 is a 16-gon through the columns' feet, radius 29.2 m, a foot at bearing 6.2 deg from east
# (columns at 6.2 + k * 22.5); the pool (Espelho d'Agua, way 745149216) a disc ~40 m round it; the baptistery the round
# "monument" 118055726, 21 m across, 62.5 m out to the east-north-east; the bell tower ("Sino", node 5401286211) 55 m
# out to the north-north-west; the entrance square north of the pool. The ramp runs out NNE between them, in the gap
# between two columns (bearing -72.55 deg: 17.5 deg east of north).
# NUMBERS: Wikipedia (en, pt): 16 columns of 90 t; ground ring ~60 m, upper ring ~6.8 m across (hidden, in compression);
# base sunk ~3 m; pool 12 m wide, 40 cm deep; Evangelists 2.5-3 m; bell tower 20 m, 4 bells; angels 2.22/3.4/4.25 m.
# Height 40-42 m (sources differ: 42 here). The columns' curve and sections, the waist's height (~70 % up) and the
# crown's spread from photographs: NOT SURVEYED.
#     python3 code/tools/archgen/brasilia_cathedral.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, yaw_along
from geom import holed_rect, annulus_arcs
from shapes import waisted_r, rib_sections, bay_panel_sections

D = Doc(); add = D.add
NAME = "brasilia-cathedral"
N = 16
PHI0 = math.radians(6.2)                 # a column's foot (OSM)
COLS = [PHI0 + 2 * math.pi * k / N for k in range(N)]
AE = PHI0 - math.radians(78.75)          # the entrance: the gap between two columns, NNE (-72.55 deg)
AS = AE + math.pi                        # the sacristy, behind the altar
BX, BZ, BR = 57.9, -23.6, 10.5           # the baptistery (OSM circle)
AB = math.atan2(BZ, BX); BD = math.hypot(BX, BZ)
TX, TZ = -25.0, -50.0                    # the bell tower (OSM "Sino")
G = .4                                   # the plaza's top (its slab on the ground, 0)
FL = -2.8                                # the nave's floor, sunk 3.2 m under the plaza
YF = 1.0                                 # the ring beam's top: the columns' feet
RF, RW, YW, RT, HT = 29.2, 5.0, 28.5, 14.0, 41.0   # foot radius, waist radius and height, tip radius, tip height (over YF)
mer = lambda y: waisted_r(y, RF, RW, YW, RT, HT, 1.45, 1.25)
ex, ez = math.cos(AE), math.sin(AE)      # out along the entrance
nx, nz = -ez, ex                         # across it
P = lambda s, t, y=0.0: [r4(s * ex + t * nx), r4(y), r4(s * ez + t * nz)]
YE = yaw_along(ex, ez)                   # a part's local +x out along the entrance
def at(x, y, z, yaw=0.0): return [r4(x), r4(y), r4(z), r4(yaw)]
def on(a, s, t=0.0):                     # a point s out along bearing a, t across it
    c, sn = math.cos(a), math.sin(a); return (s * c - t * sn, s * sn + t * c)
def box(name, w, l, h, places, about=None, **kw):
    return add(name, {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": places, **kw}, about)
def prisms(name, plans, y, h, about=None, **kw):
    for k, p in enumerate(plans):
        add(f"{name} {k + 1}" if k else name, {"type": "prism", "plan": {"points": p}, "height": r4(h), "at": [[0, r4(y), 0, 0]], **kw},
            about if k == 0 else None)
    return [f"{name} {k + 1}" if k else name for k in range(len(plans))]

# ---------------------------------------------------------------- THE PLAZA, THE POOL, THE RAMP'S CUT
SLOT_HW = 2.6                                 # the ramp's cut, half across (2.2 clear + its wall)
RAMP0, RAMP1 = 46.0, 72.0                     # the cut, out along the entrance (the tunnel runs in from RAMP0)
RPW = 36.4                                    # the water's outer edge (OSM: ~74 m across)
RP = 37.0                                     # the pool kerb's outer edge: the paving's hole
plaza = prisms("plaza", holed_rect((-62, -92, 86, 62), RP, [AE, AE + math.pi, AB, AB + math.pi],
                                   [{"ray": AE, "slot": (RAMP0, RAMP1, SLOT_HW)}, {"ray": AB, "disc": (BD, BR + .2)}]),
               0, G, about="the paved plaza round the pool (the Esplanada's end), cut for the ramp and round the baptistery's dome",
               walked=True)
add("pool basin", {"type": "prism", "plan": {"sides": 64, "radius": RPW, "well": {"radius": 30.1, "sides": 64}}, "height": .35, "at": [[0, -.3, 0, 0]]},
    about="the pool's basin: its slab is the tunnel's ceiling where the way in passes under it")
add("pool", {"type": "prism", "plan": {"sides": 64, "radius": RPW, "well": {"radius": 30.1, "sides": 64}}, "height": .25, "flatRoof": True, "at": [[0, .05, 0, 0]]},
    about="the reflecting pool, 40 cm deep, all round the nave (OSM: about 74 m across; Wikipedia gives 12 m wide)")
add("pool kerb", {"type": "prism", "plan": {"sides": 64, "radius": RP, "well": {"radius": RPW, "sides": 64}}, "height": .55, "at": [[0, 0, 0, 0]]})

# ---------------------------------------------------------------- THE NAVE SUNK IN THE GROUND
add("nave floor", {"type": "prism", "plan": {"sides": 64, "radius": 29.0}, "height": .3, "walked": True, "at": [[0, r4(FL - .3), 0, 0]]},
    about="the nave's marble floor, 3.2 m under the plaza")
GAPS = [(AE, 4.4), (AS, 2.4), (AB, 3.0)]
prisms("nave wall", annulus_arcs(28.6, 29.9, GAPS, n=64), FL, G - FL,
       about="the round wall of the sunk nave, under the ring: open to the tunnel, the sacristy and the baptistery's passage")
ring = prisms("ring beam", annulus_arcs(28.5, 30.1, n=64), G, YF - G,
              about="the lower ring, 60 m across: the tie the sixteen columns stand on, seen inside over the nave's wall")

# ---------------------------------------------------------------- THE SIXTEEN COLUMNS, THE GLASS, THE WAIST
# the rib: (height over its foot, depth outward of its line, inward, half its width round) -- thin at the foot ("barely
# touching the ground"), about 3 m across the face at mid-height and under the ring, deepest at the elbow where they meet at the waist, tapering to a point at the tip
HW = lambda y, w: min(w, math.pi * mer(y) / N - .12)    # (half width, short of the neighbours' by a sliver of glass)
RIB = [(0.0, .3, .35, .35), (3.0, .38, .5, .65), (8.0, .45, .75, 1.15), (14.0, .5, 1.05, HW(14.0, 1.45)), (20.0, .55, 1.4, HW(20.0, 1.5)),
       (23.0, .58, 1.6, HW(23.0, 1.5)), (25.0, .6, 1.75, HW(25.0, 1.5)), (27.0, .6, 1.8, HW(27.0, 1.5)), (YW, .6, 1.85, 1.0), (31.5, .55, 1.5, .9), (34.5, .45, 1.05, .75), (37.5, .32, .65, .55),
       (39.8, .18, .3, .3), (40.7, .07, .1, .1), (HT, .02, .02, .02)]
add("columns", {"type": "loft", "axis": "y", "sides": 8, "smooth": 2, "sections": rib_sections(mer, RIB, n=1.35),
                "at": [at(0, YF, 0, -p) for p in COLS], "cantilever": True},
    about="the sixteen boomerang columns of white concrete, 90 t each: drawn in to the waist where they meet, flaring out above "
          "it; they lean on one another through the ring there (a self-balanced crown: cantilever)")
GY = [0.0, 3.0, 7.0, 11.0, 15.0, 19.0, 22.5, 25.5, 27.5, YW]
add("glass", {"type": "loft", "axis": "y", "sides": 4, "smooth": 2, "sections": bay_panel_sections(mer, GY, N, t=.05, trim=.1),
              "at": [at(0, YF, 0, -(p + math.pi / N)) for p in COLS]},
    about="the glass between the columns, Marianne Peretti's stained glass (1990): pale blue, free swirls of white and green, a little brown")
YR = YF + YW
add("waist ring", {"type": "prism", "plan": {"sides": 32, "radius": 4.3, "well": {"radius": 3.0, "sides": 32}}, "height": 1.0, "at": [[0, r4(YR - .5), 0, 0]]},
    about="the upper ring, 6.8 m across inside: the compression ring at the waist where the columns meet")
add("roof glass", {"type": "column", "radius": 3.05, "height": .15, "sides": 32, "at": [[0, r4(YR + .3), 0, 0]]}, about="the glass over the waist")
for k, a in enumerate((AE + math.pi / 4, AE - math.pi / 4)):
    box("roof beams" if k == 0 else f"roof beams {k + 1}", 8.4, .3, .3, [at(0, YR + .5, 0, -a)],
        about="the two beams across the ring the cross stands on" if k == 0 else None)
box("cross post", .28, .28, r4(YF + HT - .3 - (YR + .8)), [at(0, YR + .8, 0, 0)], about="the light metal cross over the crown, its head at the tips' height")
box("cross arm", 3.0, .24, .24, [at(0, YF + HT - 2.6, 0, YE + math.pi / 2)])

# ---------------------------------------------------------------- THE WAY IN: RAMP, TUNNEL
SL = RAMP1 - RAMP0
add("ramp", {"type": "prism", "plan": {"rect": [SL, 4.4]}, "height": r4((G + FL) / 2 - (FL - .3)), "slope": [r4((G - FL) / SL), 0],
             "at": [P((RAMP0 + RAMP1) / 2, 0, FL - .3)[:3] + [r4(YE)]]},
    about="the ramp down from the plaza, 26 m at about 1 in 8, into the dark tunnel")
for k, ((s0, s1), y1) in enumerate((((RAMP0, RAMP1), G + 1.0), ((RPW, RAMP0), 0.0), ((29.9, RPW), -.3))):
    nm = ["ramp walls", "tunnel walls", "tunnel walls 2"][k]
    box(nm, s1 - s0, .4, y1 - (FL - .3), [P((s0 + s1) / 2, sd * 2.4, FL - .3)[:3] + [r4(YE)] for sd in (-1, 1)],
        about=["the ramp's cut: retaining walls rising 1 m over the plaza as its parapets", "the tunnel under the plaza's edge and the pool: dark", None][k])
box("tunnel floor", 46.0 - 28.6, 4.4, .3, [P((28.6 + 46.0) / 2, 0, FL - .3)[:3] + [r4(YE)]], walked=True)
box("tunnel ceiling", 46.0 - 29.9, 4.4, .05, [P((29.9 + 46.0) / 2, 0, -.35)[:3] + [r4(YE)]], about="the tunnel's dark ceiling")
box("tunnel lintel", .5, 5.2, .6, [P(RAMP0 - .25, 0, -.6)[:3] + [r4(YE)]], about="the dark mouth's lintel under the plaza's edge")

# ---------------------------------------------------------------- THE SACRISTY UNDER THE POOL
SA, SB = 29.6, 35.8
sx, sz = math.cos(AS), math.sin(AS)
Ps = lambda s, t, y: [r4(s * sx - t * sz), r4(y), r4(s * sz + t * sx)]
YS = yaw_along(sx, sz)
box("sacristy floor", SB + .2 - 28.6, 12.0, .3, [Ps((SB + .2 + 28.6) / 2, 0, FL - .3) + [r4(YS)]], walked=True,
    about="the sacristy, under the pool behind the altar (its slab the ceiling)")
box("sacristy walls", SB - SA + .4, .4, -.3 - (FL - .3), [Ps((SA + SB) / 2, sd * 6.2, FL - .3) + [r4(YS)] for sd in (-1, 1)])
box("sacristy back wall", .4, 12.8, -.3 - (FL - .3), [Ps(SB + .2, 0, FL - .3) + [r4(YS)]])
box("vestment chests", .9, 3.0, .95, [Ps(SB - .5, t, FL) + [r4(YS)] for t in (-3.5, 0, 3.5)], about="the vestment chests along its back wall")
box("sacristy table", 1.2, 3.2, .85, [Ps((SA + SB) / 2 + 1.0, 0, FL) + [r4(YS)]])

# ---------------------------------------------------------------- THE BAPTISTERY
PL = 52.0 - .2
for k, ((s0, s1), y1) in enumerate((((29.9, RPW), -.3), ((RPW, BD - BR + .5), 0.0))):
    mids = [on(AB, (s0 + s1) / 2, sd * 1.7) for sd in (-1, 1)]
    box("passage walls" if k == 0 else "passage walls 2", s1 - s0, .4, y1 - (FL - .3), [at(x, FL - .3, z, -AB) for x, z in mids],
        about="the passage from the nave under the pool to the baptistery" if k == 0 else None)
mx, mz = on(AB, (28.6 + BD - BR + 1.0) / 2)
box("passage floor", BD - BR + 1.0 - 28.6, 3.0, .3, [at(mx, FL - .3, mz, -AB)], walked=True)
prisms("baptistery wall", annulus_arcs(BR - .9, BR, [(AB + math.pi, 3.0)], n=40, cx=BX, cz=BZ), FL - .3, G - FL + .3,
       about="the baptistery's round wall under the plaza, Athos Bulcao's tiles inside (1977)")
add("baptistery floor", {"type": "column", "radius": BR - .85, "height": .3, "sides": 32, "walked": True, "at": [at(BX, FL - .3, BZ)]})
add("baptistery dome", {"type": "dome", "radius": BR, "head": {"profile": "segmental", "rise": 4.6}, "thickness": .3, "at": [at(BX, G, BZ)]},
    about="the baptistery's white dome, rising out of the paving: all of it that shows above ground")
add("font", {"type": "loft", "axis": "y", "sides": 16, "smooth": 2, "sections": [{"s": 0, "a": .55, "b": .55}, {"s": .5, "a": .35, "b": .35},
                                                                                  {"s": .8, "a": .8, "b": .8}, {"s": 1.0, "a": .9, "b": .9}],
             "at": [at(BX, FL, BZ)]}, about="the font")

# ---------------------------------------------------------------- INSIDE: DAIS, ALTAR, PEWS, THE ANGELS
DS = -7.0                                    # the dais's middle, out along the entrance (behind the middle)
add("dais", {"type": "column", "radius": 6.4, "height": .3, "sides": 32, "walked": True, "at": [P(DS, 0, FL)[:3] + [0]]},
    about="the sanctuary's round dais, two steps up")
add("dais top", {"type": "column", "radius": 5.4, "height": .3, "sides": 32, "walked": True, "at": [P(DS, 0, FL + .3)[:3] + [0]]})
box("altar", 1.2, 3.2, 1.0, [P(DS, 0, FL + .6)[:3] + [r4(YE)]], about="the altar (a gift of Paul VI)")
box("crucifix", .25, .25, 6.5, [P(DS - 3.6, 0, FL + .6)[:3] + [r4(YE)]], about="the crucifix behind the altar")
box("crucifix arm", .22, 2.6, .25, [P(DS - 3.6, 0, FL + 5.3)[:3] + [r4(YE)]])
box("ambo", .7, .7, 1.2, [P(DS + 2.2, 3.5, FL + .6)[:3] + [r4(YE)]])
# pews in rows facing the altar, two blocks either side of the aisle from the tunnel
PW, rows = 4.2, []
for i in range(17):
    s = 1.0 + 1.15 * i
    half = math.sqrt(max(0, 26.8 ** 2 - (s + .5) ** 2))
    for sd in (-1, 1):
        k = 0
        while 1.6 + (k + 1) * (PW + .5) <= half:
            rows.append((s, sd * (1.6 + .5 * k + PW * (k + .5) + .5 * k)))
            k += 1
box("pews", .45, PW, .45, [P(s, t, FL)[:3] + [r4(YE)] for s, t in rows], about="the pews in rows facing the altar")
box("pew backs", .08, PW, .45, [P(s + .2, t, FL + .45)[:3] + [r4(YE)] for s, t in rows])
# the three angels hanging on cables from the ring at the waist, each a long robed figure flying head up at TILT: (length,
# the height of its middle over the floor, bearing). A loft up y whose sections slide out along u: its horizontal cuts
# through a slanting body are 1/sin(TILT) longer along it.
YB = YR - .5
TILT = math.radians(28)
ANGEL = [(0, .015, .025), (.05, .055, .075), (.16, .08, .1), (.3, .06, .08), (.45, .055, .07), (.6, .062, .082), (.7, .07, .095),
         (.76, .036, .04), (.8, .04, .045), (.86, .046, .05), (.93, .04, .042), (1.0, .006, .006)]   # (along it from the feet, depth, width) x L
for k, (L, h, a) in enumerate(((4.25, 14.0, AE + math.radians(200)), (3.4, 11.0, AE + math.radians(320)), (2.22, 17.5, AE + math.radians(80)))):
    nm = f"angel {k + 1}"
    run, rise = L * math.cos(TILT), L * math.sin(TILT)
    cut = 1 / math.sin(TILT)
    hang = (.3, .7)                                          # where the two cables take it, along it
    rr = math.sqrt(3.65 ** 2 - ((hang[1] - hang[0]) * run / 2) ** 2)
    tx, tz = -math.sin(a), math.cos(a)                       # along the chord
    mx_, mz_ = on(a, rr)
    off = (hang[0] + hang[1]) / 2 * run
    fx, fz = mx_ - tx * off, mz_ - tz * off                  # its feet
    ya = yaw_along(tx, tz)
    y0 = FL + h - rise / 2
    add(nm, {"type": "loft", "axis": "y", "sides": 10, "smooth": 2,
             "sections": [{"s": r4(q * rise), "u": r4(q * run), "a": r4(d * L * cut), "b": r4(w * L)} for q, d, w in ANGEL],
             "at": [at(fx, y0, fz, ya)]},
        about="Ceschiatti's three angels (with Dante Croce, 1970), 2.22, 3.4 and 4.25 m long: long robed figures in cast metal flying head "
              "up over the nave, small wings at the shoulders, each on two steel cables from the ring" if k == 0 else None)
    q = .7                                                   # the shoulders
    add(nm + " wings", {"type": "loft", "axis": "z", "sides": 6, "smooth": 2,
                        "sections": [{"s": r4(sd * L * f), "u": r4(q * run - L * b_), "v": r4(q * rise + L * v_), "a": r4(L * c_), "b": .03}
                                     for sd, f, b_, v_, c_ in ((-1, .17, .26, .12, .025), (-1, .09, .12, .05, .05), (1, 0, .03, .02, .06), (1, .09, .12, .05, .05), (1, .17, .26, .12, .025))],
                        "at": [at(fx, y0, fz, ya)]})
    ends = [(fx + tx * hq * run, y0 + hq * rise, fz + tz * hq * run) for hq in hang]
    for j_, (x, y, z) in enumerate(ends):
        add(nm + (" cables" if j_ == 0 else " cables 2"), {"type": "column", "radius": .015, "height": r4(YB - y), "sides": 4, "at": [at(x, y, z)]})

# ---------------------------------------------------------------- THE FOUR EVANGELISTS
EV = [(73.5, -7.4), (73.5, -4.2), (73.5, 4.2), (73.5, 7.4)]
FIG = [(0, .36, .26), (.25, .34, .25), (1.0, .27, .2), (1.6, .24, .18), (2.1, .3, .2), (2.3, .2, .16), (2.4, .08, .08),
       (2.46, .11, .12), (2.66, .13, .15), (2.86, .11, .12), (2.96, .02, .02)]
add("evangelists", {"type": "loft", "axis": "y", "sides": 10, "smooth": 2, "sections": [{"s": s, "a": a, "b": b} for s, a, b in FIG],
                    "at": [P(s, t, G + .5)[:3] + [r4(YE + (t / 40))] for s, t in EV]},
    about="the Four Evangelists in bronze (Ceschiatti and Dante Croce, 1968-70): tall gaunt robed figures, about 3 m, at the ramp's head")
add("evangelists' arms", {"type": "loft", "axis": "y", "sides": 6, "smooth": 1,
                         "sections": [{"s": 0, "u": .3, "a": .075, "b": .075}, {"s": .3, "u": .22, "a": .07, "b": .07}, {"s": .55, "u": .1, "a": .085, "b": .085}],
                         "at": [P(s, t + .14, G + .5 + 1.62)[:3] + [r4(YE + (t / 40))] for s, t in EV]},
    about="an arm bent across each, holding the book to the chest")
box("evangelists' books", .12, .36, .48, [P(s + .3, t + .02, G + 1.85)[:3] + [r4(YE)] for s, t in EV])
box("evangelists' plinths", 1.1, 1.1, .5, [P(s, t, G)[:3] + [r4(YE)] for s, t in EV])

# ---------------------------------------------------------------- THE BELL TOWER
ty = yaw_along(ex, ez) + math.pi / 2         # its crossbar across the way to the cathedral
add("bell tower fins", {"type": "prism", "plan": {"points": [[0, -.35], [6.5, -.12], [6.5, .12], [0, .35]]}, "height": 2.4,
                        "slope": [-.33, 0], "at": [at(TX, G, TZ, ty + q * math.pi / 2 + math.pi / 4) for q in range(4)]},
    about="the bell tower (1977, 20 m): four low fins splaying from its foot (the OSM outline's star), the pier, the crossbar and its four Spanish bells")
add("bell tower", {"type": "loft", "axis": "y", "sides": 4, "smooth": 1, "sections": [{"s": 0, "a": .8, "b": 1.6, "n": 3}, {"s": 17.2, "a": .45, "b": .8, "n": 3}],
                   "at": [at(TX, G, TZ, ty)]})
box("bell bar", 10.4, 1.0, .8, [at(TX, G + 17.2, TZ, ty)])
BELL = [(0, 1.0), (.12, 1.0), (.55, .78), (1.1, .62), (1.3, .5), (1.42, .2), (1.48, .05)]
xb = [(-4.4, .88), (-1.5, .72), (1.5, .62), (4.4, .5)]   # (along the bar, its scale: 3.2 t down to 0.7 t)
ca, sa = math.cos(ty), -math.sin(ty)
for k, (u, sc) in enumerate(xb):
    hb = 1.48 * sc
    add(f"bell {k + 1}", {"type": "loft", "axis": "y", "sides": 14, "smooth": 2, "sections": [{"s": r4(s * sc), "a": r4(a * sc), "b": r4(a * sc)} for s, a in BELL],
                          "at": [at(TX + u * ca, G + 17.2 - .25 - hb, TZ + u * sa)]}, about="the four bells" if k == 0 else None)
    box(f"bell {k + 1} yoke", .15, .3, .25, [at(TX + u * ca, G + 17.2 - .25, TZ + u * sa, ty)])
box("tower cross", .3, .3, 3.0, [at(TX, G + 18.0, TZ, ty)], about="the cross on top")
box("tower cross arm", 1.6, .3, .3, [at(TX, G + 20.0, TZ, ty)])

# ---------------------------------------------------------------- ORDER, WRITE
D.build.sort(key=lambda n: min(p[1] for p in D.parts[n]["at"]))
D.first(["nave floor", "tunnel floor", "sacristy floor", "passage floor", "baptistery floor"])
for n in ring + ["columns", "waist ring", "glass", "roof glass", "roof beams", "roof beams 2", "cross post", "cross arm"] + \
         [f"angel {k}{x}" for k in (1, 2, 3) for x in (" cables", " cables 2", "", " wings")] + ["bell tower", "bell bar"] + \
         [f"bell {k}{x}" for k in (1, 2, 3, 4) for x in (" yoke", "")] + \
         ["tower cross", "tower cross arm"]:
    D.build.remove(n); D.build.append(n)
D.write(f"assets/architecture/{NAME}.json", "Cathedral of Brasilia",
        "THE CATHEDRAL OF BRASILIA (Oscar Niemeyer, engineer Joaquim Cardozo, 1958-70): sixteen boomerang columns of white concrete "
        "on a ring 60 m across, drawn in to the ring at the waist where they meet and flaring above it, 42 m high, a hyperboloid crown; "
        "Peretti's glass between them; the nave sunk 3.2 m in the ground, entered down a ramp and through a dark tunnel under the "
        "reflecting pool; the altar, pews and three hanging angels inside; the sacristy under the pool; the Four Evangelists at "
        "the ramp's head, the bell tower with its four bells to the right and the baptistery's dome to the left, reached under ground. "
        "Plan: (c) OpenStreetMap contributors, ODbL (columns' ring and bearing, pool, baptistery, bell tower). "
        "(code/tools/archgen/brasilia_cathedral.py)", era="1958-1970", region="Brazil")
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Cathedral of Brasilia", "building": f"architecture/{NAME}",
    "_about": "The Cathedral of Brasilia (code/tools/archgen/brasilia_cathedral.py): white concrete, the stained glass in free swirls of pale blue, white, green and a little brown, the dark tunnel, white marble inside, Bulcao's blue tiles in the baptistery, bronze evangelists and bells, the pool's water.",
    "stone": {"color": "#e9e7e1", "accent": "#d8d5cd", "pat": "plaster"},
    "rules": [
        {"parts": ["pool"], "color": "#3f7f96", "accent": "#346c80", "pat": "plaster", "_about": "the pool's water"},
        {"parts": ["glass", "roof glass"], "pattern": "glass/peretti", "palette": "brasilia-peretti", "scale": 2, "moss": False, "_about": "Peretti's glass: pale blue clouded with white, free swirls of white and green metres across, a few brown"},
        {"parts": ["tunnel walls", "tunnel walls 2", "tunnel ceiling", "tunnel lintel", "tunnel floor", "ramp"], "color": "#2a2b2e", "accent": "#202124", "pat": "plaster", "moss": False, "_about": "the dark way in"},
        {"parts": ["ramp walls"], "side": "in", "color": "#3a3b3e", "accent": "#2e2f31", "pat": "plaster", "moss": False},
        {"parts": ["baptistery wall", "baptistery wall 2", "baptistery wall 3", "baptistery wall 4"], "pattern": "tiles/azulejo", "palette": "azulejo", "moss": False, "_about": "Bulcao's tiles"},
        {"parts": ["evangelists", "evangelists' books", "bell 1", "bell 2", "bell 3", "bell 4", "bell 1 yoke", "bell 2 yoke", "bell 3 yoke", "bell 4 yoke",
                   "evangelists' arms"],
         "pattern": "materials/metal", "palette": "bronze", "moss": False, "_about": "the bronze"},
        {"parts": ["angel 1", "angel 2", "angel 3", "angel 1 wings", "angel 2 wings", "angel 3 wings"], "pattern": "materials/metal", "palette": "pewter", "moss": False, "_about": "the angels: grey cast metal"},
        {"parts": ["cross post", "cross arm"], "pattern": "materials/metal", "palette": "steel", "moss": False, "_about": "the cross: light grey metal"},
        {"parts": ["angel 1 cables", "angel 2 cables", "angel 3 cables", "angel 1 cables 2", "angel 2 cables 2", "angel 3 cables 2"], "color": "#9a9ea3", "accent": "#7d8186", "pat": "plaster", "moss": False},
        {"parts": ["pews", "pew backs", "ambo", "vestment chests", "sacristy table", "crucifix", "crucifix arm"], "pattern": "timber/planks", "palette": "oak", "moss": False, "_about": "the woodwork"},
        {"parts": ["nave floor", "dais", "dais top", "altar", "passage floor", "baptistery floor", "sacristy floor", "font"], "pattern": "stone/marble", "palette": "marble-grey", "moss": False, "_about": "white marble inside"},
        {"parts": plaza + ["evangelists' plinths"], "surface": "floor", "pattern": "floors/flagstones", "palette": "concrete-white", "_about": "the plaza's pale paving"},
        {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False, "_about": "white concrete"}]})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
