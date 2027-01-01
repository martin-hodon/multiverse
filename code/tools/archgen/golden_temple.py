# THE GOLDEN TEMPLE (Sri Harmandir Sahib), Amritsar -- founded by Guru Arjan (1581-1604), rebuilt 1764 and clad in gilded
# copper under Maharaja Ranjit Singh (1809-30): the gurdwara standing in the middle of its pool, the Amrit Sarovar.
# SURVEYED (OpenStreetMap, code/tools/archgen/osm/golden-temple.json, (c) OpenStreetMap contributors, ODbL 1.0; the frame turned
# 31.75 degrees so the complex's own axes are x and z): the pool about 151 m square (a slight parallelogram, drawn square),
# the Harmandir in its middle; the platform's half-hexagonal projection on the east (Har ki Pauri); the courtyard (the
# parikrama) about 12.5 m wide round the pool, the ring of buildings 14-17 m deep behind it; the Darshani Deori standing
# out into the parikrama at the causeway's head; the Akal Takht 45 m beyond it, its front 22 m wide, a little north of
# the axis; the court round the Akal Takht a bulge of the complex 60 m out and 80 m across; the clock-tower gate (Ghanta
# Ghar Deori) the projection in the middle of the north range; the passage out at the north-east corner.
# SOURCED (Wikipedia, Golden Temple): the sanctum 12.25 m square, two storeys (a ground floor and a gallery round its open
# middle, "one and a half floors") and the Sheesh Mahal over them; the platform 19.7 m square; the causeway about 60 m
# with lanterns and marble balustrades; the lower walls white marble, the upper gilded copper; four doors; the Guru Granth
# Sahib on the ground floor, the floor a few steps over the causeway; the upper floor a gallery reached by stairs; Har
# ki Pauri a half-hexagonal shelter with steps down to the water; the dome low and fluted, a lotus at its foot; the
# temple lower than the parikrama (steps down to the causeway); the Darshani Deori's arch about 6 m wide and 6.2 m high
# (designingbuildings); the Akal Takht 33.2 m tall, five storeys; the two Nishan Sahibs of unequal height; the Ramgarhia
# Bunga's two red sandstone towers (156 ft, one source) on the south-east.
# ESTIMATED: every other height (the dome's top 19.7 m over the platform, "19.5 m" in one list), the storeys, the stairs'
# places (a newel stair in the north-west corner, a straight flight along the east gallery), the ring buildings'
# height, the Nishan Sahibs' height (40 and 38 m), the lamps' spacing, the Ramgarhia towers' place.
# NOT BUILT: the langar halls, the Guru Ram Das Sarai, the ber trees but the one by the parikrama, the inlay's flowers,
# the Ath Sath Tirath canopy.
# Frame: the sanctum on the origin, +x the complex's east (the causeway runs west to the Darshani Deori), +z south, y 0
# the parikrama.
#     python3 code/tools/archgen/golden_temple.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, arch_outline, plant, finial, lobed, op
from shapes import onion_height
from stairs import top_flight

NAME = "golden-temple"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
onion = lambda r, at, bulge=1.12, neck=.45, sides=12, **kw: {"type": "dome", "radius": r4(r), "thickness": 0, "sides": sides,
                                                            "head": {"profile": "onion", "bulge": bulge, "neck": neck}, "at": at, **kw}
SIDES = ((0, 1), (1, 0), (0, -1), (-1, 0))      # the faces of a rect enclosure in planPoints' order: south, east, north, west


def panels(name, outline, places, depth=.12, about=None):
    """flat dark panels (doorways, windows, arches) proud of a face: `outline` [u, v] points, each place's yaw its face's"""
    return A(name, {"type": "sweep", "profile": outline, "path": [[0, 0, -depth], [0, 0, .04]], "step": 1.0, "at": places}, about=about)


def face_places(cx, cz, hw, hd, y, us, faces=(0, 1, 2, 3), out=0.0, frac=True):
    """places on the faces of a box (centre cx cz, half sizes hw along x, hd along z) at height y, `us` along each face"""
    pl = []
    for f in faces:
        nx, nz = SIDES[f]
        half = hw if nz else hd
        for u in us:
            uu = u * half if frac and abs(u) <= 1 else u
            x = cx + nx * (hw + out) + (uu if nz else 0) * (1 if nz > 0 else -1)
            z = cz + nz * (hd + out) + (uu if nx else 0) * (-1 if nx > 0 else 1)
            pl.append(P_(x, y, z, math.atan2(nx, nz)))
    return pl


def rail_lines(pts, y, h=.95, posts=1.2, closed=True):
    """a light railing along the polyline `pts` (x, z) at floor height y: three rails and posts every `posts` metres"""
    out = []
    segs = list(zip(pts, pts[1:] + pts[:1])) if closed else list(zip(pts, pts[1:]))
    for (ax, az), (bx, bz) in segs:
        for hh in (h, h * .55, .1):
            out.append([r4(ax), r4(y + hh), r4(az), r4(bx), r4(y + hh), r4(bz)])
        n = max(1, round(math.hypot(bx - ax, bz - az) / posts))
        for j in range(n + (0 if closed else 1)):
            x, z = ax + (bx - ax) * j / n, az + (bz - az) * j / n
            out.append([r4(x), r4(y), r4(z), r4(x), r4(y + h + .05), r4(z)])
    return out


# ---------------------------------------------------------------- THE POOL AND THE PARIKRAMA
PW = 75.5                                       # the pool's half width (151 m, OSM)
G = -1.2                                        # the parikrama: below the streets round the complex, stairs down at every gate
WY = G - 1.9                                    # the water's surface
PK = 12.5                                       # the parikrama's width (OSM: 12-13 m between the pool and the ring)
OUT = PW + PK                                   # its outer edge, the ring buildings' face (88 m)
A("pool water", box(2 * PW, 2 * PW, WY + 7.0, [P_(0, -7.0, 0)]), about="the AMRIT SAROVAR, the pool of nectar, about 151 m square (OSM; 5.1 m deep)")
for k, (x, z, w, l) in enumerate(((0, -(PW + PK / 2), 2 * OUT, PK), (0, PW + PK / 2, 2 * OUT, PK), (-(PW + PK / 2), 0, PK, 2 * PW), (PW + PK / 2, 0, PK, 2 * PW))):
    A(f"parikrama {k + 1}", box(w, l, 7.0 + G, [P_(x, -7.0, z)], walked=True),
      about="the PARIKRAMA, the white marble walkway round the pool, walked barefoot clockwise" if k == 0 else None)
# the bathing steps down into the water on every side
st = []
for f in range(4):
    nx, nz = SIDES[f]
    for u in (-45.0, 45.0):
        for i in range(8):
            d = PW - .45 - i * .9
            st.append(P_(nx * d + (u if nz else 0), G - .32 * (i + 1), nz * d + (u if nx else 0), 0 if nz else Q))
A("bathing steps", box(10.0, .9, .32, st), about="the steps down into the water, where pilgrims bathe")

# ---------------------------------------------------------------- THE PLATFORM AND THE CAUSEWAY
PL = 9.85                                       # the platform's half width (19.7 m)
PY = G - 1.0                                    # its deck, and the causeway's: a metre under the parikrama
HX = PL + 6.4                                   # the Har ki Pauri projection's east face (OSM: the pool's hole out to 16 m)
HZ = 3.4
plat_pts = [[-PL, -PL], [PL, -PL], [HX, -HZ], [HX, HZ], [PL, PL], [-PL, PL]]
A("platform", {"type": "prism", "plan": {"points": plat_pts}, "height": r4(PY - WY + 2.0), "walked": True, "at": [P_(0, WY - 2.0, 0)]},
  about="the PLATFORM in the middle of the pool, 19.7 m square, with the half-hexagonal projection of Har ki Pauri on the east")
CW = 6.4                                        # the causeway's width
rails = [box(2 * PL, .3, .85, [P_(0, PY, s * (PL - .15)) for s in (-1, 1)]),
         box(.3, PL - CW / 2 - .3, .85, [P_(-(PL - .15), PY, s * (PL + CW / 2 - .3) / 2) for s in (-1, 1)])]
A("platform rail", rails[0], about="its marble railing, open to the causeway")
A("platform rail 2", rails[1])
dx, dz = HX - PL, PL - HZ
ang = math.atan2(dz, dx); Ld = math.hypot(dx, dz)
A("platform rail 3", box(Ld, .3, .85, [P_(PL + dx / 2, PY, s * (PL - dz / 2), s * ang) for s in (-1, 1)]))
A("har ki pauri", box(.8, 2 * HZ - .8, .3, [P_(HX + .4 + .8 * i, PY - .3 * (i + 1), 0) for i in range(8)]),
  about="HAR KI PAURI, the steps down into the water at the back, on the east")
CX0 = -PW + 1.8                                 # the causeway's deck from here to the platform; the steps down to it over the last 1.8 m
A("causeway", box(-PL + .4 - CX0, CW, PY - WY + 2.0, [P_((CX0 - PL - .4) / 2, WY - 2.0, 0)], walked=True),
  about="the CAUSEWAY (the Guru's bridge), about 60 m of white marble from the Darshani Deori to the sanctum")
A("causeway footing", box(1.8, CW, PY - WY + 2.0, [P_(-PW + .9, WY - 2.0, 0)]))
fl, _ = top_flight(-PW, 0, "-x", PY, G, CW, run=.3, rise=.17, about="the steps down from the parikrama to the causeway: the temple stands lower")
A("causeway steps", fl)
CR = CW / 2 - .18
A("causeway rails", box(-PL - CX0 - 2.05, .35, .95, [P_((CX0 + 2.05 - PL) / 2, PY, s * CR) for s in (-1, 1)]), about="its marble balustrades, pierced")
lamps = [P_(-(PL + 2.0 + 5.1 * i), PY, s * CR) for i in range(13) for s in (-1, 1)]
A("lamp standards", {"type": "column", "radius": .09, "height": 3.2, "sides": 6, "at": [P_(p[0], p[1] + .95, p[2]) for p in lamps]},
  about="the gilded LAMP STANDARDS along both sides of the causeway")
A("lamp lanterns", {"type": "column", "radius": .2, "height": .55, "sides": 6, "taper": .7, "at": [P_(p[0], p[1] + 4.15, p[2]) for p in lamps]})
A("lamp caps", onion(.22, [P_(p[0], p[1] + 4.7, p[2]) for p in lamps], 1.1, .4, 8))

# ---------------------------------------------------------------- THE HARMANDIR SAHIB
S = 6.125                                       # the sanctum's half width (12.25 m)
T = 1.025                                       # its walls (the inner face at 5.1)
SI = S - T
Y0 = PY + .5                                    # the ground floor, a few steps over the causeway
YM = Y0 + 3.9                                   # the marble's top
Y1 = Y0 + 6.4                                   # the ground storey's top, the chhajja
YG = Y0 + 6.0                                   # the gallery's floor
Y2 = Y1 + 4.6                                   # the roof's top
RT = .35
A("sanctum plinth", box(2 * S + .8, 2 * S + .8, Y0 - PY, [P_(0, PY, 0)], walked=True))
DOOR = op(0, 2.0, 0, 2.8, lobed(5), glass=False)
for f in (0, 2, 3):
    nx, nz = SIDES[f]
    fl, _ = top_flight(nx * (S + .4), nz * (S + .4), {0: "-z", 1: "-x", 2: "+z", 3: "+x"}[f], PY, Y0, 2.4, run=.3, rise=.17)
    A(f"door steps {f + 1}", fl, about="the steps up to the four doors" if f == 0 else None)
A("sanctum marble", {"type": "enclosure", "plan": {"rect": [2 * S, 2 * S]}, "thickness": T, "height": r4(YM - Y0), "faces": {"side": [DOOR]},
                     "interior": False, "at": [P_(0, Y0, 0)]},
  about="THE HARMANDIR SAHIB, 12.25 m square: the lower walls white marble inlaid with flowers in coloured stone (pietra dura), "
        "a DOOR on every side, open to all four castes")
GWIN = [op(u, .9, .2, .9, lobed(3)) for u in (-3.3, 3.3)]
A("sanctum gilt", {"type": "enclosure", "plan": {"rect": [2 * S, 2 * S]}, "thickness": T, "height": r4(Y1 - YM), "faces": {"side": GWIN},
                   "interior": False, "at": [P_(0, YM, 0)]},
  about="the walls from there up sheathed in GILDED COPPER plates, beaten in relief with flowers and verses (Ranjit Singh's gilding, 1830)")
A("sanctum band", {"type": "enclosure", "plan": {"rect": [2 * S + .2, 2 * S + .2]}, "thickness": .1, "height": .25, "at": [P_(0, YM - .1, 0)]}, about="the band between marble and gold")
A("door frames", box(.32, .16, YM - Y0 - .1, face_places(0, 0, S, S, Y0, (-1.16, 1.16), out=.08)), about="the gilt frames of the four doors")
A("door frame heads", box(2.64, .16, .35, face_places(0, 0, S, S, YM - .45, (0,), out=.08)))
A("sanctum corners", {"type": "column", "radius": .55, "height": r4(Y2 - RT - Y0), "sides": 12, "at": [P_(sx * S, Y0, sz * S) for sx in (-1, 1) for sz in (-1, 1)]},
  about="the round buttresses on the corners")
# the chhajja: the deep gilded eave between the storeys, on brackets
A("eave 1", {"type": "enclosure", "plan": {"rect": [2 * S + 2.4, 2 * S + 2.4]}, "thickness": 1.2, "height": .45, "at": [P_(0, Y1, 0)]},
  about="the chhajja, the deep gilded eave over the ground storey")
A("eave 1 brackets", box(.25, 1.1, .6, face_places(0, 0, S, S, Y1 - .6, [-.8 + .2 * i for i in range(9)], out=.55)))
# the upper storey: three cusped windows a side, each a jharokha on its balcony under its own chhajja
UWIN = [op(u, 1.3, .8, 2.6, lobed(5)) for u in (-2.6, 0, 2.6)]
A("upper storey", {"type": "enclosure", "plan": {"rect": [2 * S, 2 * S]}, "thickness": T, "height": r4(Y2 - RT - Y1), "faces": {"side": UWIN},
                   "interior": False, "at": [P_(0, Y1, 0)]}, about="the UPPER STOREY, all gilded, its cusped windows open on the gallery inside")
JU = (-2.6, 0.0, 2.6)
A("jharokha balconies", box(1.9, .7, .25, face_places(0, 0, S, S, Y1 + .55, JU, out=.35)), about="the JHAROKHAS: a balcony under every window")
A("jharokha rails", box(1.9, .12, .6, face_places(0, 0, S, S, Y1 + .8, JU, out=.64)))
A("jharokha posts", {"type": "column", "radius": .08, "height": 2.95, "sides": 8, "at": face_places(0, 0, S, S, Y1 + .8, [u + d for u in JU for d in (-.85, .85)], out=.55, frac=False)})
A("jharokha eaves", box(2.1, .8, .2, face_places(0, 0, S, S, Y1 + 3.75, JU, out=.4)), about="their little chhajjas")
A("eave 2", {"type": "enclosure", "plan": {"rect": [2 * S + 1.4, 2 * S + 1.4]}, "thickness": .7, "height": .35, "at": [P_(0, Y2 - RT, 0)]}, about="the upper eave")
# the gallery: a floor round the open middle, the Guru Granth Sahib below seen over its railing; the newel stair up to
# it in the north-west corner, a flight on up to the roof along the east side
WH = 2.4                                        # the open middle's half width
D.slabs("gallery floor", [(-WH, -SI, SI, -WH), (WH, -WH, SI, SI), (-SI, WH, WH, SI), (-SI, -WH, -WH, WH)], YG - .4, h=.4, walked=True,
        about="the UPPER FLOOR: a gallery round the open middle, its ceiling gilded")
A("gallery rail", {"type": "bars", "w": .07, "h": .07, "kind": "moulding", "caps": False, "flatRoof": True,
                   "lines": rail_lines([[-WH, -WH], [WH, -WH], [WH, WH], [-WH, WH]], YG)}, about="the gilded railing round it")
SR = (SI - WH) / 2                              # the newel stair's radius: it fills the corner square the gallery leaves open
A("ground stair", {"type": "spiral-stair", "radius": r4(SR - .02), "newel": .2, "turn": 24, "top": r4(YG - Y0), "rise": .19, "soffit": .25,
                   "at": [P_(-(WH + SR), Y0, -(WH + SR))]}, about="the newel stair up to the gallery in the north-west corner")
FW = 1.1
fl2, L2 = top_flight(SI - FW / 2, 3.25, "+z", YG, Y2, FW, run=.25, rise=.19, about="the flight up to the roof along the east side of the gallery")
A("roof stair", fl2)
A("hall", {"type": "interior", "plan": {"rect": [2 * SI, 2 * SI]}, "height": r4(Y2 - RT - Y0), "at": [P_(0, Y0, 0)]})
# the Guru Granth Sahib under its canopy (the palki) in the middle
A("palki dais", box(3.0, 3.0, .35, [P_(0, Y0, 0)], walked=True), about="the dais of the Guru Granth Sahib")
A("palki columns", {"type": "column", "radius": .1, "height": 2.6, "sides": 8, "at": [P_(sx * 1.25, Y0 + .35, sz * 1.25) for sx in (-1, 1) for sz in (-1, 1)]},
  about="the PALKI, the jewelled canopy over it")
A("palki canopy", box(2.9, 2.9, .25, [P_(0, Y0 + 2.95, 0)]))
A("palki dome", onion(1.0, [P_(0, Y0 + 3.2, 0)], 1.15, .5, 12))
A("palki finial", {"type": "column", "radius": .05, "height": .6, "sides": 6, "at": [P_(0, Y0 + 3.15 + onion_height(1.0, 1.15, .5), 0)]})
A("guru granth sahib", box(1.0, .7, .75, [P_(0, Y0 + .35, 0)]), about="the GURU GRANTH SAHIB on its manji, under rumalas")
# the roof: the parapet, its row of little domes, the four chhatris
A("roof", {"type": "prism", "plan": {"rect": [2 * S, 2 * S], "well": {"rect": [r4(FW + .1), r4(L2 + .1)], "at": [r4(SI - FW / 2), r4(3.25 - L2 / 2 - .05)]}},
           "height": RT, "walked": True, "at": [P_(0, Y2 - RT, 0)]}, about="the roof, walked, inside its parapet")
A("parapet", {"type": "enclosure", "plan": {"rect": [2 * S, 2 * S]}, "thickness": .35, "height": 1.1, "at": [P_(0, Y2, 0)]}, about="the parapet round the roof")
YP = Y2 + 1.1
dl = []
for f in range(4):
    nx, nz = SIDES[f]
    for i in range(5):
        u = -3.6 + 1.8 * i
        dl.append(P_(nx * (S - .17) + (u if nz else 0), YP, nz * (S - .17) + (u if nx else 0)))
A("parapet kiosk posts", {"type": "column", "radius": .14, "height": .6, "sides": 6, "at": dl})
A("parapet domes", onion(.3, [P_(p[0], p[1] + .6, p[2]) for p in dl], 1.15, .5, 10), about="the row of small gilded domes along the parapet")
CH = S - 1.05
A("chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": 1.0, "floor": 0, "bulge": 1.12, "neck": .5, "n": 8},
               "at": [P_(sx * CH, Y2, sz * CH) for sx in (-1, 1) for sz in (-1, 1)]},
  about="the four CHHATRIS on the roof's corners, gilded kiosks")
# the Sheesh Mahal: the small square pavilion on the roof under the great dome, its walls set with mirrors
S3 = 2.9; Y3 = Y2 + 3.2
SMW = [op(u, .9, .6, 1.6, lobed(3)) for u in (-1.5, 1.5)]
A("sheesh mahal", {"type": "enclosure", "plan": {"rect": [2 * S3, 2 * S3]}, "thickness": .45, "height": r4(Y3 - Y2), "interior": True,
                   "faces": {"side": SMW, "3": [op(0, 1.2, 0, 2.0, lobed(5), glass=False)] + SMW}, "at": [P_(0, Y2, 0)]},
  about="the SHEESH MAHAL, the little hall of mirrors on the roof, under the dome; its door toward the causeway")
A("sheesh mahal ceiling", box(2 * S3, 2 * S3, .35, [P_(0, Y3, 0)]))
A("sheesh mahal eave", box(2 * S3 + 1.0, 2 * S3 + 1.0, .25, [P_(0, Y3 + .35, 0)]))
YSE = Y3 + .6
A("sheesh mahal domes", onion(.34, [P_(sx * (S3 + .1), YSE, sz * (S3 + .1)) for sx in (-1, 1) for sz in (-1, 1)], 1.15, .5, 10))
# the great dome: a drum, a ring of upturned lotus petals, the fluted dome, the kalash and its umbrella
DR = 2.8; YD = YSE
A("dome drum", {"type": "prism", "plan": {"sides": 24, "radius": DR + .1}, "height": .7, "at": [P_(0, YD, 0)]})
petals = [P_(0, YD + .4, 0, 2 * math.pi * k / 24) for k in range(24)]
A("lotus petals", {"type": "loft", "axis": "z", "sides": 6, "at": petals,
                   "sections": [{"s": r4(DR - .9), "v": 0, "a": .1, "b": .08}, {"s": r4(DR - .2), "v": .25, "a": .38, "b": .11},
                                {"s": r4(DR + .2), "v": .7, "a": .27, "b": .09}, {"s": r4(DR + .26), "v": 1.05, "a": .02, "b": .04}]},
  about="the ring of LOTUS PETALS the dome rises from")
BULGE, NECK = 1.1, .42
A("dome", onion(DR, [P_(0, YD + .7, 0)], BULGE, NECK, 24), about="the DOME, low and fluted, an inverted lotus, gilded")
A("dome ribs", {"type": "ribs", "on": "dome", "count": 24, "width": r4(2 * math.pi * DR / 24 * .45), "depth": .13})
TOPD = YD + .7 + onion_height(DR, BULGE, NECK)
A("kalash", {"type": "loft", "axis": "y", "sides": 12, "at": [P_(0, TOPD - .25, 0)],
             "sections": [{"s": 0, "a": .2, "b": .2}, {"s": .32, "a": .42, "b": .42}, {"s": .65, "a": .28, "b": .28}, {"s": .9, "a": .13, "b": .13},
                          {"s": 1.25, "a": .24, "b": .24}, {"s": 1.5, "a": .1, "b": .1}]}, about="the KALASH, the finial's vase")
A("chhatra", onion(.65, [P_(0, TOPD + 1.23, 0)], 1.0, .3, 12, stretch=[1, .45, 1]), about="the little umbrella (chhatra) over it")
YCH = TOPD + 1.23 + onion_height(.65, 1.0, .3) * .45 - .05
finial(A, "spire", 0, YCH, 0, 1.3)
TOP = YCH + 1.3
# Har ki Pauri: the half-hexagonal shelter on the east, over the steps down to the water
hk = [[S, -3.2], [S + 3.0, -1.7], [S + 3.0, 1.7], [S, 3.2]]
A("har ki pauri floor", {"type": "prism", "plan": {"points": [[S - .2, -3.2], [S + 3.0, -1.7], [S + 3.0, 1.7], [S - .2, 3.2]]}, "height": r4(Y0 - PY),
                         "walked": True, "at": [P_(0, PY, 0)]})
A("har ki pauri columns", {"type": "column", "radius": .16, "height": 3.6, "sides": 8, "at": [P_(x - (.2 if x > S else -.2), Y0, z * .9) for x, z in hk[1:3]] +
                           [P_(S + 1.5, Y0, s * 2.45) for s in (-1, 1)]}, about="HAR KI PAURI's shelter, half a hexagon against the east wall")
A("har ki pauri roof", {"type": "prism", "plan": {"points": [[S - .2, -3.4], [S + 3.2, -1.85], [S + 3.2, 1.85], [S - .2, 3.4]]}, "height": .3, "at": [P_(0, Y0 + 3.6, 0)]})
A("har ki pauri dome", onion(1.0, [P_(S + 1.5, Y0 + 3.9, 0)], 1.12, .45, 12))

# ---------------------------------------------------------------- THE DARSHANI DEORI
DX = -(OUT + 1.0)                               # its middle: it stands 4 m out into the parikrama (OSM)
DD, DWZ, DH1, DH2 = 10.0, 20.0, 7.5, 5.6
DGATE = [op(0, 4.0, 0, 4.0, lobed(5), glass=False)] + [op(u, 1.8, 1.2, 3.0, lobed(3), glass=False) for u in (-6.0, 6.0)]
A("deori", {"type": "enclosure", "plan": {"rect": [DD, DWZ]}, "thickness": 1.6, "height": DH1, "interior": True,
            "faces": {"side": [], "1": DGATE, "3": DGATE}, "at": [P_(DX, G, 0)]},
  about="the DARSHANI DEORI, the gateway at the causeway's head: one great cusped archway through it on the axis, its silver doors, "
        "windows either side into the treasury's halls")
DE = [(DX + DD / 2, Q), (DX - DD / 2, -Q)]      # its two faces: x, yaw
A("deori arch frames", box(.45, .2, 6.2, [P_(x + .1 * math.sin(yw), G, u, yw) for x, yw in DE for u in (-2.25, 2.25)]), about="the gilt frame round the archway")
A("deori arch heads", box(4.95, .2, .5, [P_(x + .1 * math.sin(yw), G + 6.2, 0, yw) for x, yw in DE]))
A("deori doors", box(2.0, .1, 4.4, [P_(DX + DD / 2 - 1.6 - 1.0, G, s * 1.95) for s in (-1, 1)]), about="the SILVER DOORS, standing open against the passage")
A("deori floor", box(DD - 3.2, DWZ - 3.2, .05, [P_(DX, G, 0)], walked=True))
A("deori ceiling", box(DD, DWZ, .4, [P_(DX, G + DH1, 0)]))
A("deori eave", box(DD + 2.4, DWZ + 2.4, .3, [P_(DX, G + DH1 + .4, 0)], flatRoof=True), about="the chhajja over the ground storey")
A("deori eave brackets", box(.25, 1.1, .6, [P_(x + .55 * math.sin(yw), G + DH1 - .2, u, yw) for x, yw in DE for u in (-9.0, -6.0, -3.0, 3.0, 6.0, 9.0)]))
A("deori upper", box(DD - 1.6, DWZ - 4.0, DH2, [P_(DX, G + DH1 + .7, 0)]), about="its gilded upper storey")
panels("deori windows", arch_outline(1.4, 2.8, n=8), [P_(DX + (DD - 1.6) / 2, G + DH1 + 1.8, u, Q) for u in (-5.0, -2.5, 0, 2.5, 5.0)] +
       [P_(DX - (DD - 1.6) / 2, G + DH1 + 1.8, u, -Q) for u in (-5.0, -2.5, 0, 2.5, 5.0)])
YDT = G + DH1 + .7 + DH2
A("deori roof", box(DD - .6, DWZ - 3.0, .35, [P_(DX, YDT, 0)]))
A("deori domes", onion(1.4, [P_(DX, YDT + .35, s * 5.0) for s in (-1, 1)], sides=16), about="its gilded domes")
A("deori dome ribs", {"type": "ribs", "on": "deori domes", "count": 16, "width": .25, "depth": .07})
A("deori middle dome", onion(2.0, [P_(DX, YDT + .35, 0)], sides=16))
A("deori middle dome ribs", {"type": "ribs", "on": "deori middle dome", "count": 16, "width": .35, "depth": .09})
A("deori chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": .75, "floor": 0, "n": 6},
                     "at": [P_(DX + sx * 3.4, YDT + .35, sz * 7.4) for sx in (-1, 1) for sz in (-1, 1)]})

# ---------------------------------------------------------------- THE AKAL TAKHT AND THE NISHAN SAHIBS
AXF, AZ = -121.0, -2.0                          # its front (OSM) and its axis, 2 m north of the causeway's
STO = ((22.0, 22.0, 6.5), (22.0, 22.0, 5.5), (22.0, 20.0, 5.0), (20.0, 17.0, 4.5), (16.0, 14.0, 4.0))   # width, depth, height: the front one plane
y0 = G
AKF = []
for k, (w, dpt, h) in enumerate(STO):
    A(f"akal takht {k + 1}", box(dpt, w, h, [P_(AXF - dpt / 2, y0, AZ)]),
      about="the AKAL TAKHT, the throne of the timeless, facing the Harmandir across the court: five storeys, 33 m, its front one plane, the upper storeys gilded" if k == 0 else None)
    n = 5 if k == 0 else (6 if k < 4 else 4)
    us = [-(w / 2 - 2.2) + (w - 4.4) * i / (n - 1) for i in range(n)]
    if k in (1, 2): us = [u for u in us if abs(u) > 4.0]        # (the gilded bay in the middle)
    panels(f"akal takht arches {k + 1}", arch_outline(2.6 if k == 0 else 1.6, h * .72, n=8), [P_(AXF + .05, y0 + .3, AZ + u, Q) for u in us])
    if k in (1, 2):                             # a gallery on thin columns under its bracketed chhajja
        A(f"akal takht gallery {k + 1}", box(1.4, w - 1.0, .25, [P_(AXF + .7, y0, AZ)], cantilever=1.4, flatRoof=True),
          about="its galleries on thin columns, each under a bracketed chhajja" if k == 1 else None)
        A(f"akal takht gallery brackets {k + 1}", box(1.3, .25, .5, [P_(AXF + .65, y0 - .5, AZ + u) for u in (-9.5, -6.5, 6.5, 9.5)]))
        A(f"akal takht gallery columns {k + 1}", {"type": "column", "radius": .09, "height": r4(h - .25 - .6), "sides": 8,
                                                  "at": [P_(AXF + 1.2, y0 + .25, AZ + u) for u in (-10.0, -7.0, -4.6, 4.6, 7.0, 10.0)]})
        A(f"akal takht chhajja {k + 1}", box(1.7, w, .22, [P_(AXF + .85, y0 + h - .6, AZ)], cantilever=1.7, flatRoof=True))
    y0 += h
YB0, YB1 = G + STO[0][2], G + STO[0][2] + STO[1][2] + STO[2][2]
A("akal takht bay", box(1.6, 7.6, YB1 - YB0 - .4, [P_(AXF + .8, YB0, AZ)], cantilever=1.6), about="the gilded bay standing out over the second and third storeys")
A("akal takht bay corbels", box(1.5, .4, .6, [P_(AXF + .75, YB0 - .6, AZ + u) for u in (-3.4, -1.1, 1.1, 3.4)]))
panels("akal takht bay windows", arch_outline(1.3, 2.6, n=8), [P_(AXF + 1.65, yb, AZ + u, Q) for yb in (YB0 + 1.2, YB0 + STO[1][2] + 1.0) for u in (-2.2, 0, 2.2)])
A("akal takht bay eave", box(2.2, 8.4, .25, [P_(AXF + .9, YB1 - .4, AZ)], cantilever=2.2))
AKY = y0
AKX = AXF - STO[4][1] / 2
A("akal takht drum", {"type": "prism", "plan": {"sides": 20, "radius": 3.6}, "height": 1.0, "at": [P_(AKX, AKY, AZ)]})
A("akal takht dome", onion(3.3, [P_(AKX, AKY + 1.0, AZ)], sides=20), about="its fluted gilded dome on a drum")
A("akal takht dome ribs", {"type": "ribs", "on": "akal takht dome", "count": 20, "width": .5, "depth": .1})
finial(A, "akal takht finial", AKX, AKY + 1.0 + onion_height(3.3, 1.12, .45) - .2, AZ, 1.4)
A("akal takht chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": .85, "floor": 0, "n": 6},
                          "at": [P_(AKX + sx * 5.2, AKY, AZ + sz * 6.2) for sx in (-1, 1) for sz in (-1, 1)]})
A("akal takht steps", box(2.0, 16.0, .4, [P_(AXF + 1.0, G, AZ)]))
NSX = -109.0
NS = [P_(NSX, G, -13.0), P_(NSX, G, -18.5)]
NH = (40.0, 38.0)
for k, (p, h) in enumerate(zip(NS, NH)):
    A(f"nishan sahib {k + 1}", {"type": "column", "radius": .3, "height": h, "sides": 8, "taper": .4, "at": [p]},
      about="the two NISHAN SAHIBS, the flagstaffs of the Sikh faith, clothed in saffron, of unequal height (miri and piri)" if k == 0 else None)
    A(f"nishan sahib {k + 1} khanda", {"type": "column", "radius": .35, "height": 1.6, "sides": 6, "taper": .1, "at": [P_(p[0], G + h, p[2])]})
    A(f"nishan sahib {k + 1} flag", box(4.2, .06, 2.8, [P_(p[0] + 2.15, G + h - 4.6, p[2])], cantilever=True),
      about="the triangular saffron flags, standing out from their staffs" if k == 0 else None)
A("nishan sahib bases", box(2.6, 2.6, 1.2, NS))

# ---------------------------------------------------------------- THE COURT AND THE RING OF BUILDINGS ROUND THE PARIKRAMA
RD, RH = 15.0, 9.0                              # the ring's depth (OSM 14-17 m) and height over the streets
RO = OUT + RD                                   # its back (103 m)
BX0, BX1, BZ0, BZ1 = -166.0, -RO, -46.0, 33.0   # the court round the Akal Takht, a bulge of the complex (OSM)
A("court", box(BX1 - BX0 + 1.0, BZ1 - BZ0, 7.0 + G, [P_((BX0 + BX1 + 1.0) / 2, -7.0, (BZ0 + BZ1) / 2)], walked=True),
  about="the court of the Akal Takht between it and the Darshani Deori, on the parikrama's level")
A("court 2", box(RD - 1.0, BZ1 - BZ0, 7.0 + G, [P_(-OUT - (RD - 1.0) / 2, -7.0, (BZ0 + BZ1) / 2)], walked=True))
GW = 16.0                                       # the south and east gates' width
ring = []                                       # (x0, z0, x1, z1, side): the ring's ranges, gaps for the ways in
for f in range(4):
    nx, nz = SIDES[f]
    gaps = {0: [(-GW / 2, GW / 2)], 1: [(-GW / 2, GW / 2)], 2: [(-13.0, 9.0)], 3: [(BZ0, BZ1)]}[f]
    cuts = [-RO] + [c for g in gaps for c in g] + [RO]
    if f == 1: cuts = [-OUT + 8.0] + cuts[1:]   # (the passage out at the north-east corner, OSM)
    for a, b in zip(cuts[::2], cuts[1::2]):
        if nz: ring.append((a, OUT if nz > 0 else -RO, b, RO if nz > 0 else -OUT, f))
        else: ring.append((OUT if nx > 0 else -RO, a, RO if nx > 0 else -OUT, b, f))
ring += [(BX0, BZ0, BX1, BZ0 + 10.0, 4), (BX0, BZ1 - 10.0, BX1, BZ1, 4), (BX0, BZ0 + 10.0, BX0 + 10.0, BZ1 - 10.0, 4)]
for k, (x0, z0, x1, z1, f) in enumerate(ring):
    A(f"bunga {k + 1}", box(x1 - x0, z1 - z0, RH - G, [P_((x0 + x1) / 2, G, (z0 + z1) / 2)]),
      about="the RING OF WHITE BUILDINGS round the parikrama (bungas, the halls of the Sikh orders and the museum), arcaded on the pool, "
            "windowed on the streets" if k == 0 else None)
RG0, RG1 = 38.0, 78.0                           # the Ramgarhia Bunga against the east range's back
arc_lo, arc_hi, chh, par, ow_lo, ow_hi, odoor, obal = [], [], [], [], [], [], [], []
def street(x0, z0, x1, z1, nx, nz, skip=None):
    """windows in two rows on a range's face looking (nx, nz) away from the pool: a door now and then, a balcony on some"""
    L = (x1 - x0) if nz else (z1 - z0); m = ((x0 + x1) / 2) if nz else ((z0 + z1) / 2)
    fc = (z1 if nz > 0 else z0) if nz else (x1 if nx > 0 else x0)
    n = int(L // 4.2); yw = math.atan2(nx, nz)
    for i in range(n):
        u = m - L / 2 + L * (i + .5) / n
        if skip and skip[0] < u < skip[1]: continue
        px, pz = (u, fc + nz * .05) if nz else (fc + nx * .05, u)
        (odoor if i % 6 == 3 else ow_lo).append(P_(px, 0 if i % 6 == 3 else 1.1, pz, yw))
        ow_hi.append(P_(px, 4.9, pz, yw))
        if i % 4 == 1: obal.append(P_(px + nx * .25, 4.55, pz + nz * .25, yw))
for (x0, z0, x1, z1, f) in ring:
    if f == 4:
        if z1 - z0 > 20: street(x0, z0, x1, z1, -1, 0)
        else: street(x0, z0, x1, z1, 0, -1 if z0 == BZ0 else 1)
        continue
    nx, nz = SIDES[f]
    street(x0, z0, x1, z1, nx, nz, skip=(RG0 - 1.0, RG1 + 1.0) if f == 1 else None)
    L = (x1 - x0) if nz else (z1 - z0)
    m = ((x0 + x1) / 2) if nz else ((z0 + z1) / 2)
    n = int(L // 4.2)
    for i in range(n):
        u = m - L / 2 + L * (i + .5) / n
        fx = u if nz else nx * (OUT - .05)
        fz = nz * (OUT - .05) if nz else u
        arc_lo.append(P_(fx, G + .3, fz, math.atan2(-nx, -nz))); arc_hi.append(P_(fx, 4.9, fz, math.atan2(-nx, -nz)))
        # (on the roof, behind the parapet, and none in a corner square, where the next range's parapet runs across)
        if i % 4 == 2 and abs(u) < OUT - 1.4: chh.append(P_(fx + nx * 2.05, RH, fz + nz * 2.05))
    par.append(box(L, .4, .9, [P_(m, RH, nz * (OUT + .2))]) if nz else box(.4, L, .9, [P_(nx * (OUT + .2), RH, m)]))
panels("bunga arches", arch_outline(2.6, 3.8, n=8), arc_lo, about="their arcades facing the pool")
panels("bunga windows", arch_outline(2.0, 2.8, n=8), arc_hi)
panels("bunga street windows", arch_outline(1.4, 2.4, n=4), ow_lo + ow_hi, about="their windows on the streets outside")
panels("bunga street doors", arch_outline(1.8, 3.0, n=4), odoor)
A("bunga balconies", box(2.0, .6, .2, obal, cantilever=.6, flatRoof=True), about="a balcony here and there")
A("bunga balcony rails", box(2.0, .08, .7, [P_(p[0] + .27 * math.sin(p[3]), p[1] + .2, p[2] + .27 * math.cos(p[3]), p[3]) for p in obal]))
for k, d in enumerate(par): A(f"bunga parapet {k + 1}", d)
A("bunga chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": 1.2, "floor": 0, "n": 8}, "at": chh},
  about="white chhatris along their roofs")
# the gates: down steps from the streets to the parikrama, which lies lower
def gate(nm, cx, cz, wx, wz, out, h, arch, about=None):
    """a gate building over a passage from the street (outside, y 0) down to the parikrama (G): its walls, a cusped
    arch in each end, the passage's floor and a flight down from the street through the outer arch"""
    ox, oz = out
    ends = ("0", "2") if oz else ("1", "3")
    A(nm, {"type": "enclosure", "plan": {"rect": [wx, wz]}, "thickness": 1.5, "height": r4(h - G), "interior": True,
           "faces": {"side": [], ends[0]: [arch], ends[1]: [arch]}, "at": [P_(cx, G, cz)]}, about=about)
    A(f"{nm} floor", box(wx - 3.0 + .01, wz, 7.0 + G, [P_(cx, -7.0, cz)], walked=True))
    A(f"{nm} ceiling", box(wx, wz, .5, [P_(cx, h, cz)], flatRoof=True))
    ex, ez = cx + ox * wx / 2, cz + oz * wz / 2
    fl, _ = top_flight(ex, ez, {(1, 0): "+x", (-1, 0): "-x", (0, 1): "+z", (0, -1): "-z"}[(ox, oz)], G, 0.0, arch["width"] - .2, run=.3, rise=.16)
    A(f"{nm} steps", fl, about="the steps down from the street to the parikrama" if about else None)
GARCH = op(0, 4.4, 0, 4.2, lobed(5), glass=False)
gate("south gate", 0, OUT + RD / 2, GW, RD, (0, 1), 10.0, GARCH, about="the GATES on the south and east, each a cusped archway at both ends, steps down")
gate("east gate", OUT + RD / 2, 0, RD, GW, (1, 0), 10.0, GARCH)
A("gate domes", onion(2.2, [P_(0, 10.5, OUT + RD / 2), P_(OUT + RD / 2, 10.5, 0)], sides=16))
A("gate chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": .9, "floor": 0, "n": 6},
                    "at": [P_(sx * 5.8, 10.5, OUT + RD / 2 + sz * 5.0) for sx in (-1, 1) for sz in (-1, 1)] +
                          [P_(OUT + RD / 2 + sz * 5.0, 10.5, sx * 5.8) for sx in (-1, 1) for sz in (-1, 1)]})
# the passage out at the north-east corner: open to the sky, steps down from the street
A("north-east passage", box(RD, 8.0, 7.0 + G, [P_(OUT + RD / 2, -7.0, -OUT + 4.0)], walked=True))
fl, _ = top_flight(RO, -OUT + 4.0, "+x", G, 0.0, 6.0, run=.3, rise=.16)
A("north-east passage steps", fl)
# the Ghanta Ghar Deori: the clock-tower gate on the north, the main way in (OSM: the projection at x -2)
GX, GZ = -2.0, -(OUT + RD / 2) - 2.0
gate("clock gate", GX, GZ, 22.0, RD + 4.0, (0, -1), 11.0, op(0, 4.6, 0, 5.0, lobed(5), glass=False),
     about="the GHANTA GHAR DEORI, the main gate on the north, under its clock tower, the museum upstairs; steps down to the parikrama")
A("clock tower", box(8.0, 8.0, 11.0, [P_(GX, 11.5, GZ)]), about="the clock tower over it")
A("clock faces", {"type": "loft", "axis": "z", "sides": 16, "at": [P_(GX, 18.5, GZ, 0)], "sections": [{"s": 3.95, "a": 1.6, "b": 1.6}, {"s": 4.15, "a": 1.5, "b": 1.5}]})
A("clock faces north", {"type": "loft", "axis": "z", "sides": 16, "at": [P_(GX, 18.5, GZ, 0)], "sections": [{"s": -4.15, "a": 1.5, "b": 1.5}, {"s": -3.95, "a": 1.6, "b": 1.6}]})
A("clock tower eave", box(9.6, 9.6, .4, [P_(GX, 22.5, GZ)], flatRoof=True))
A("clock stage", {"type": "enclosure", "plan": {"rect": [7.0, 7.0]}, "thickness": .7, "height": 4.5, "faces": {"side": [op(0, 2.2, 0, 2.6, lobed(5), glass=False)]},
                  "at": [P_(GX, 22.9, GZ)]}, about="the open belfry stage over the clock, cusped arches on every side")
A("clock stage roof", box(7.8, 7.8, .35, [P_(GX, 27.4, GZ)]))
A("clock tower dome", onion(3.0, [P_(GX, 27.75, GZ)], 1.04, .95, 16), about="its pointed dome")
finial(A, "clock tower finial", GX, 27.75 + onion_height(3.0, 1.04, .95) - .2, GZ, 1.4)
A("clock stage chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": .55, "floor": 0, "n": 6},
                           "at": [P_(GX + sx * 3.35, 27.75, GZ + sz * 3.35) for sx in (-1, 1) for sz in (-1, 1)]})
A("clock gate chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": 1.1, "floor": 0, "n": 6},
                          "at": [P_(GX + sx * 9.0, 11.5, GZ + sz * 7.0) for sx in (-1, 1) for sz in (-1, 1)]})
# the Ramgarhia Bunga: a red sandstone fort-house against the back of the east range, its two towers on its corners
RX0, RX1 = RO, RO + 18.0
RGH = 13.0
A("ramgarhia bunga", box(RX1 - RX0, RG1 - RG0, RGH, [P_((RX0 + RX1) / 2, 0, (RG0 + RG1) / 2)], flatRoof=True),
  about="the RAMGARHIA BUNGA, the red sandstone watch-house of three storeys against the back of the east range")
rw = [P_(RX1 + .05, y, z, Q) for y in (1.2, 5.4, 9.4) for z in (RG0 + 7.0 + 4.3 * i for i in range(7))]
rw += [P_(x, y, z, yw) for y in (5.4, 9.4) for x in (RX0 + 4.0, RX0 + 9.0, RX0 + 14.0) for z, yw in ((RG0 - .05, math.pi), (RG1 + .05, 0.0))]
panels("ramgarhia windows", arch_outline(1.4, 2.6, n=8), rw, about="its arched windows, three storeys")
A("ramgarhia parapet", {"type": "enclosure", "plan": {"rect": [RX1 - RX0, RG1 - RG0]}, "thickness": .6, "height": 1.3, "at": [P_((RX0 + RX1) / 2, RGH, (RG0 + RG1) / 2)]})
A("ramgarhia string course", {"type": "enclosure", "plan": {"rect": [RX1 - RX0 + .3, RG1 - RG0 + .3]}, "thickness": .15, "height": .3,
                              "at": [P_((RX0 + RX1) / 2, y, (RG0 + RG1) / 2) for y in (4.4, 8.6)]})
for k, z in enumerate((RG0 + 2.6, RG1 - 2.6)):
    nm = f"ramgarhia tower {k + 1}"
    A(nm, {"type": "column", "radius": 2.6, "height": 38.0, "sides": 8, "taper": .78, "at": [P_(RX1 - 2.6, 0, z)]},
      about="its two TOWERS, minarets of red sandstone rising from its corners, about 47 m (156 ft)" if k == 0 else None)
    for j, yb in enumerate((20.0, 30.0)):
        rr = 2.6 * (1 - (1 - .78) * yb / 38.0)
        A(f"{nm} corbel {j + 1}", {"type": "column", "radius": r4(rr), "height": .8, "sides": 8, "taper": 1.35, "at": [P_(RX1 - 2.6, yb - .8, z)]})
        A(f"{nm} gallery {j + 1}", {"type": "prism", "plan": {"sides": 8, "radius": r4(rr * 1.35 + .1)}, "height": .35, "flatRoof": True, "at": [P_(RX1 - 2.6, yb, z)]})
    A(f"{nm} top", {"type": "component", "use": "components/chhatri", "params": {"r": 1.6, "floor": 0, "n": 8}, "at": [P_(RX1 - 2.6, 38.0, z)]})
# the ber tree by the parikrama (Dukh Bhanjani Ber)
plant(D, "orange", [(PW + 6.0, G, 30.0), (PW + 6.0, G, 38.0)], name="ber tree", about="the old BER TREES by the parikrama (the Dukh Bhanjani Ber)")

D.first(["pool water"])
ABOUT = ("THE GOLDEN TEMPLE, Sri Harmandir Sahib, Amritsar (Guru Arjan, 1604; rebuilt 1764, gilded 1830; the complex's axes, +x its east): the "
         "gurdwara in the middle of the Amrit Sarovar, the 151 m pool, on its 19.7 m platform with Har ki Pauri's half-hexagonal shelter and "
         "steps on the east -- the lower walls white marble, the rest sheathed in gilded copper, four doors open on four sides; inside, the "
         "Guru Granth Sahib under its canopy in the hall, the gallery round the open middle up a newel stair, a flight on to the roof; the "
         "upper storey's cusped windows and jharokhas, the parapet's row of little domes and its corner chhatris, the Sheesh Mahal, the low "
         "fluted dome on its ring of lotus petals with kalash and umbrella, %.1f m over the parikrama; the 60 m causeway with its gilded lamps, "
         "down steps from the Darshani Deori's gateway; across the court the five storeys of the Akal Takht and the two Nishan Sahibs; the "
         "marble parikrama round the pool, the ring of white buildings with the clock-tower gate on the north and the Ramgarhia Bunga's red "
         "towers on the south-east. Plan from OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/golden_temple.py)" % TOP)
D.write(f"assets/architecture/{NAME}.json", name="Golden Temple", about=ABOUT, params={"detail": 4}, era="1604-today", region="India (Punjab)")

CHG = lambda n: [f"{n}/{p}" for p in ("platform", "columns shafts", "columns bases", "columns capitals", "chhajja", "drum", "dome", "finial")]
GOLD = ["door frames", "door frame heads", "sanctum gilt", "sanctum corners", "eave 1", "eave 1 brackets", "upper storey", "eave 2", "parapet", "jharokha balconies", "jharokha rails", "jharokha eaves", "jharokha posts",
        "parapet kiosk posts", "parapet domes", *CHG("chhatris"), "gallery rail", "palki columns", "palki canopy", "palki dome", "palki finial",
        "sheesh mahal", "sheesh mahal ceiling", "sheesh mahal eave", "sheesh mahal domes", "dome drum", "lotus petals", "dome", "dome ribs", "kalash", "chhatra", "spire", "spire ball",
        "lamp standards", "lamp lanterns", "lamp caps", "deori upper", "deori domes", "deori dome ribs", "deori middle dome", "deori middle dome ribs",
        "har ki pauri columns", "har ki pauri roof", "har ki pauri dome",
        "akal takht dome", "akal takht dome ribs", "akal takht drum", "akal takht finial", "akal takht finial ball", "akal takht bay", "akal takht bay corbels", "akal takht bay eave", "akal takht 4", "akal takht 5",
        "deori arch frames", "deori arch heads", "gate domes", "clock tower finial", "clock tower finial ball", "nishan sahib 1 khanda", "nishan sahib 2 khanda",
        "deori chhatris/dome", "deori chhatris/finial", "deori chhatris/drum", "akal takht chhatris/dome", "akal takht chhatris/drum", "akal takht chhatris/finial"]
DARK = ["deori windows", "bunga arches", "bunga windows", "bunga street windows", "bunga street doors", "ramgarhia windows", "akal takht bay windows"] + [n for n in D.build if n.startswith("akal takht arches")]
RED = [n for n in D.build if n.startswith("ramgarhia")]
rules = [
    {"parts": ["pool water"], "color": "#3d6466", "accent": "#35585a", "pat": "plaster", "_about": "the green water of the pool, the temple mirrored in it"},
    {"parts": DARK, "color": "#3a2c22", "accent": "#2e231b", "pat": "plaster", "_about": "the windows' and arcades' shade"},
    {"parts": ["deori", "deori ceiling", "south gate", "east gate", "clock gate", "south gate ceiling", "east gate ceiling", "clock gate ceiling"], "side": "in",
     "surface": ["wall", "ceiling"], "color": "#7a5a3a", "accent": "#5e4329", "pat": "plaster", "_about": "the gate passages' painted walls and ceilings, in shade"},
    {"parts": ["deori doors"], "color": "#c9cdd2", "accent": "#a9aeb5", "pat": "plaster", "_about": "the Darshani Deori's silver doors"},
    {"parts": ["clock faces", "clock faces north"], "color": "#f4f0e4", "accent": "#2a2a2a", "pat": "plaster", "_about": "the clock's faces"},
    {"parts": GOLD, "pattern": "roofs/gold leaf", "_about": "the gilded copper plates, the domes, the lamps"},
    {"parts": ["nishan sahib 1", "nishan sahib 2", "nishan sahib 1 flag", "nishan sahib 2 flag"], "color": "#e8892a", "accent": "#d2761c", "pat": "plaster",
     "_about": "the saffron cloth on the Nishan Sahibs"},
    {"parts": ["guru granth sahib"], "color": "#b8323a", "accent": "#d9a441", "pat": "plaster", "_about": "the rumalas, the cloths over the Guru Granth Sahib"},
    {"parts": RED, "color": "#a65a3e", "accent": "#8e4a32", "pat": "ashlar", "_about": "the Ramgarhia Bunga's red sandstone"},
    {"parts": [n for n in D.build if n.startswith("parikrama")] + ["court", "court 2", "platform", "causeway", "sanctum plinth", "gallery floor", "gallery floor 2", "south gate floor", "east gate floor", "north-east passage",
                                                                   "palki dais", "har ki pauri floor", "deori floor", "clock gate floor", "roof"],
     "surface": "floor", "pattern": "floors/checker", "palette": "marble-bw", "_about": "the parikrama's and the causeway's white marble, laid in a pattern with dark stone"},
    {"parts": ["ber tree trunks"], "color": "#5a4632", "accent": "#4a3a29", "pat": "plaster"},
    {"parts": ["ber tree crowns"], "color": "#56703a", "accent": "#475f2f", "pat": "plaster"},
    {"parts": ["sanctum marble"], "pattern": "panels/pietra dura", "palette": "mughal", "_about": "the white marble of the lower walls, inlaid with flowers"},
    {"pattern": "stone/ashlar fine", "palette": "golden-temple-marble", "moss": False, "_about": "white marble and whitewashed brick"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Golden Temple", "building": f"architecture/{NAME}",
           "_about": "The Golden Temple (code/tools/archgen/golden_temple.py): the sanctum's lower walls white marble inlaid with flowers, the rest gilded copper inside and out; the white marble of the causeway, platform and parikrama laid with dark stone; the ring of white buildings, the Akal Takht's gilded upper storeys and dome, the saffron Nishan Sahibs, the Ramgarhia Bunga's red sandstone, the green water.",
           "stone": {"color": "#efebe3", "accent": "#ddd8ce", "pat": "ashlar"}, "rules": rules})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
