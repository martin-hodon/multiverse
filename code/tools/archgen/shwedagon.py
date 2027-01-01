# THE SHWEDAGON PAGODA, Yangon: the gilded stupa on Singuttara Hill, by tradition 2,600 years old, raised to its present
# height under Queen Shin Sawbu (15th century) and Hsinbyushin (1774-75), covered in gold plate; round it the marble
# platform on the hill's top with its ring of shrines, halls and lesser stupas, and the four covered stairways
# (zaungdan) climbing the hill to it from the cardinal gates.
# SECOND LAYER (2026-12-22, arch pass): rebuilt on SURVEYS -- the plan from OpenStreetMap (code/tools/archgen/osm/shwedagon.json,
# (c) OpenStreetMap contributors, ODbL 1.0): the platform (way 117388457, 58,100 m2 -- Fergusson's "900 by 685 feet",
# 274 x 209 m), the stupa's plinth (way 117379705: the square with its chamfered corners and the four bays at the
# cardinal points, 10,070 m2, its perimeter 433 m as the published circumference), the 64 small stupas round its top
# and the four larger at the cardinal bays (building:part, their heights tagged: 6.13 m to the terrace, 10.5 m and
# 14.5 m to their tips), the 70 small shrines round its foot (6.1 m), the railings, the four cardinal shrine halls and
# the ~45 other halls and ~30 lesser stupas on the platform as mapped, the planetary posts, King Singu's and King
# Tharrawaddy's bells, the Bodhi trees, the four stairways' courses (highway=steps: southern, eastern, western, northern)
# and the trees of the hill; the hill from the AWS Terrain Tiles (code/tools/archgen/osm/shwedagon-dem.json, dem.py: a
# surface model, so its trees and roofs are in it -- taken down by a canopy allowance away from the platform).
# Numbers: the stupa 99 m from the platform to the diamond orb (Wikipedia); the platform 51 m over the plain by
# Wikipedia (58 m over the sea in its source); the DEM gives the platform ~65 m and the stairways' feet 40-47 m: the
# feet set at 20-27 m under the platform. Bells: Maha Gandha (Singu, 1779, 23 t), Maha Tisada Gandha (Tharrawaddy,
# 1841, 42 t) -- their sizes estimated. ESTIMATED: the stupa's section between the plinth and the bud's tip (the
# terraces, rings, bell, bowl, petals, bud by the usual Burmese zedi as photographs show it, to the 99 m), the hti's
# height (11 m); every hall's height and roofs (red posts, a tiered roof, a gilt pyatthat over the larger), the lesser
# stupas' heights (1.5x their plinth, Naung Taw Gyi 36 m), the stairways' widths and their roofs' rhythm.
# NOT BUILT: the halls' carved fronts and murals, the stalls inside the stairways, the lifts, the 4,000-odd bells and
# the diamonds, the hill's monasteries.
# WALKED: from the foot of every stairway up its flights and landings to the platform, round the stupa on the marble.
# Frame: the complex's own axes (the plinth's grid), turned 17 degrees from the compass -- OSM taken with yaw 17: +x is
# 17 degrees north of east, +z 17 degrees east of south; the stupa's axis at the origin, y 0 the platform's top;
# origin 16.79834 N, 96.14960 E.
#     python3 code/tools/archgen/shwedagon.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, plant
from osmplan import Site, ATTRIBUTION
from dem import Dem, Grid, CREDIT as DEM_CREDIT
from geom import inside, seg_d, min_rect, rect_cover
from burmese import zedi, body_sections, petal_ring, hti, pyatthat, tazaung, zaungdan, to_world, ZEDI_BODY, ZEDI_PETALS

NAME = "shwedagon"
D = Doc(); add = D.add
ORIGIN, YAW = (16.79834167, 96.14960173), 17.0
S = Site(NAME, origin=ORIGIN, yaw=YAW)
DSM = Dem(NAME)
M = {}                                                     # material -> part names (the finish's rules)
def mat(k, n): M.setdefault(k, []).append(n); return n
_c, _s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
Y_DEM = 65.0                                               # (the platform in the DEM: y 0)


def dem(x, z):
    """the DEM in the frame (it is sampled in the compass frame)"""
    return DSM(x * _c + z * _s, -x * _s + z * _c) - Y_DEM


def feat(i):
    return next(f for f in S.features if f.id == i)


# ======================================================================= THE PLATFORM
PL = feat(117388457).outer                                 # the platform's outline


def out_d(x, z):
    """how far (x, z) lies outside the platform (0 inside)"""
    if inside(x, z, PL): return 0.0
    return min(seg_d((x, z), PL[i], PL[(i + 1) % len(PL)]) for i in range(len(PL)))


add("platform", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in PL]}, "height": 3.0, "flatRoof": True, "walked": True,
                 "at": [[0, -3.0, 0, 0]]},
    about="the PLATFORM on Singuttara Hill's top (OSM): marble flags, 274 x 209 m, the stupa south of its middle; its edge a 3 m retaining wall")
mat("marble", "platform")

# ======================================================================= THE STUPA
# the plinth's terrace (OSM's outline), 6.13 m (the small stupas' min_height); the terraces over it; the octagons
T1 = [[r4(x), r4(z)] for x, z in feat(117379705).outer]
Y1 = 6.13
add("plinth", {"type": "prism", "plan": {"points": T1}, "height": Y1, "flatRoof": True, "at": [[0, 0, 0, 0]]},
    about="the stupa's PLINTH (OSM): the square with its corners cut and a bay at each cardinal point, 6.1 m to the terrace where the small stupas stand")
mat("gold", "plinth")
Y = Y1
for k, (w, c, h) in enumerate(((84.0, 16.0, 2.4), (74.0, 14.0, 2.2))):
    add(f"terrace {k + 1}", {"type": "prism", "plan": {"rect": [w, w], "chamfer": c}, "height": r4(h + .02), "flatRoof": True, "at": [[0, r4(Y - .01), 0, 0]]},
        about="the two square terraces over it, their corners cut" if k == 0 else None)
    mat("gold", f"terrace {k + 1}"); Y += h
C8 = math.cos(math.pi / 8)
for k, (ap, h) in enumerate(((32.0, 1.9), (29.6, 1.8), (27.6, 1.6))):
    add(f"octagon {k + 1}", {"type": "prism", "plan": {"sides": 8, "radius": r4(ap / C8)}, "height": r4(h + .02), "flatRoof": True,
                             "at": [[0, r4(Y - .01), 0, r4(math.pi / 8)]]},
        about="the three OCTAGONAL terraces (pichaya), set in one over another" if k == 0 else None)
    mat("gold", f"octagon {k + 1}"); Y += h
YB = Y                                                     # the bell's foot rings: 16.0
R = 26.0                                                   # the lowest ring's radius
HB = 69.0                                                  # from the rings' foot (16 m) to the bud's tip (85 m)
CUT = 1.0
prof = ZEDI_BODY
add("stupa", {"type": "loft", "axis": "y", "sides": 64, "sections": [{"s": r4(s * HB), "a": r4(r * R), "b": r4(r * R), "n": 2.0} for s, r in prof],
              "at": [[0, r4(YB), 0, 0]]},
    about="the STUPA in gold plate: the three rings at the bell's foot (baung-yit), the BELL (khaung-laung-bon), the band, the "
          "INVERTED ALMS BOWL (thabeik), the moulding, the lotus petals turned down and up, the BANANA BUD (hnget-pyaw-bu)")
mat("gold", "stupa")
for k, (s, rr, hh) in enumerate(ZEDI_PETALS):
    dn = k == 0
    petal_ring(add, "petals down" if dn else "petals up", YB + s * HB + (hh * HB if dn else 0), rr * R, hh * HB, 56, dn,
               [[0, 0, 0, 0]], M)
YH = YB + CUT * HB                                         # the hti's foot: 85 m
HTI_H = 11.0
top = hti(add, "hti", YH - .3, 2.2, HTI_H, [[0, 0, 0, 0]], tiers=7, mat=M,
          about="the HTI (umbrella): seven gilt iron rings diminishing up its mast, hung with bells (King Mindon's, 1871; renewed 1999)")
add("vane", {"type": "screen", "outline": [[0, 0], [1.5, .25], [1.75, .9], [1.4, 1.5], [0, 1.25]], "t": .1, "cantilever": 1.8, "at": [[.1, r4(top - .2), 0, 0]]},
    about="the VANE (hngetmana), the flag of gold set with gems")
mat("gold", "vane")
add("orb stalk", {"type": "column", "radius": .12, "height": 1.6, "sides": 8, "at": [[0, r4(top - .1), 0, 0]]})
mat("gold", "orb stalk")
add("orb", {"type": "loft", "axis": "y", "sides": 16, "at": [[0, r4(top + 1.4), 0, 0]],
            "sections": [{"s": 0, "a": .05, "b": .05}, {"s": .12, "a": .3, "b": .3}, {"s": .34, "a": .38, "b": .38}, {"s": .56, "a": .3, "b": .3}, {"s": .74, "a": .08, "b": .08}, {"s": r4(99.0 - top - 1.4), "a": .01, "b": .01}]},
    about="the DIAMOND ORB (seinbu) at the top, 99 m over the platform, its tip the 76-carat diamond")
mat("diamond", "orb")
TOP = 99.0

# the small stupas on the plinth's terrace (OSM: 64 of them, ~3.7 m square, their tips at 10.5 m) and the four larger at
# the cardinal bays (8.4 m, their tips at 14.5 m)
small, big = [], []
for f in S.features:
    if f.tags.get("building:part") == "yes" and f.tags.get("man_made") == "stupa":
        cx, cz, w, l, ya = min_rect(f.outer)
        if math.hypot(cx, cz) < 62: (big if f.area > 30 else small).append((cx, cz, (w + l) / 2, ya))
ring_yaw = lambda x, z: r4(math.atan2(x, z))
zedi(add, "small stupas", 3.4, 4.4, [[r4(x), Y1, r4(z), ring_yaw(x, z)] for x, z, w, ya in small], M, sides=6, steps=1, lite=True,
     about=f"the {len(small)} SMALL STUPAS round the plinth's terrace (OSM)")
zedi(add, "bay stupas", 7.0, 8.4, [[r4(x), Y1, r4(z), ring_yaw(x, z)] for x, z, w, ya in big], M, sides=12, steps=2, petals=True,
     about="the four larger stupas over the cardinal bays (OSM)")

# the small shrines round the plinth's foot (OSM building=shrine, 6.1 m): a gilt cell under a little pyatthat, set out
# from the plinth's face where the survey has them in it
SHR = []
for f in S.features:
    if f.tags.get("building") == "shrine":
        cx, cz, w, l, ya = min_rect(f.outer)
        if math.hypot(cx, cz) > 90: continue
        n = 0
        while inside(cx, cz, T1) or any(math.hypot(cx - x, cz - z) < 1.8 for x, z, _ in SHR):
            cx, cz = cx * 1.015, cz * 1.015; n += 1
            if n > 40: break
        if not inside(cx * .97, cz * .97, T1):                     # (back to the plinth's face)
            while not inside(cx * .985, cz * .985, T1) and math.hypot(cx, cz) > 50: cx, cz = cx * .985, cz * .985
        SHR.append((cx, cz, math.atan2(cx, cz)))
add("shrines", {"type": "box", "width": 2.6, "length": 2.6, "height": 3.6, "at": [[r4(x), 0, r4(z), r4(ya)] for x, z, ya in SHR]},
    about=f"the {len(SHR)} SMALL SHRINES round the plinth's foot (OSM), each with its image, under a little pyatthat")
mat("gold", "shrines")
pyatthat(add, "shrine pyatthat", 1.9, 2.5, 3, [[r4(x), 3.55, r4(z), r4(ya)] for x, z, ya in SHR], M, gables=False, lite=True)

# the railing round the foot (OSM barrier=wall, 1 m), between the cardinal halls
rails = {}
for f in S.features:
    if f.tags.get("barrier") == "wall" and f.tags.get("height") == "1":
        P = f.outer
        for p, q in zip(P, P[1:]):
            L = math.dist(p, q)
            rails.setdefault(r4(L + .3), []).append([r4((p[0] + q[0]) / 2), 0, r4((p[1] + q[1]) / 2), r4(math.atan2(-(q[1] - p[1]), q[0] - p[0]))])
for k, (L, at) in enumerate(sorted(rails.items())):
    add(f"railing {k + 1}", {"type": "box", "width": L, "length": .35, "height": 1.0, "at": at}, "the low railing round the plinth's foot (OSM)" if k == 0 else None)
    mat("white", f"railing {k + 1}")

# the chinthe (leogryphs) at the plinth's cut corners, facing out
CH = []
for p, q in zip(T1, T1[1:] + T1[:1]):
    mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    if abs(abs(mx) - abs(mz)) < 12 and math.dist(p, q) > 15:
        n = math.hypot(mx, mz); CH.append((mx + mx / n * 3.2, mz + mz / n * 3.2, math.atan2(mx, mz)))
add("corner chinthe", {"type": "component", "use": "components/shishi", "params": {"S": 4.5, "baseH": 1.6},
                       "at": [[r4(x), 0, r4(z), r4(ya)] for x, z, ya in CH]},
    about="the CHINTHE (leogryphs) guarding the plinth's four cut corners")
mat("chinthe", "corner chinthe")
for _p in ("mane", "curls", "ball", "tail"): mat("chgold", f"corner chinthe/{_p}")     # gilt mane and curls

# the planetary posts (OSM: eight days, Wednesday split and Rahu; some mapped twice): a marble post, the day's Buddha on it
PP = []
for f in sorted(S.features, key=lambda f: f.id):                # (a post a day: those OSM maps twice, once)
    if "Planetary Post" in f.name and (f.name.startswith("Wednesday") or f.name not in [p[2] for p in PP]): PP.append((f.outer[0][0], f.outer[0][1], f.name))
add("planetary posts", {"type": "box", "width": 1.4, "length": 1.4, "height": 1.1, "at": [[r4(x), 0, r4(z), r4(math.atan2(x, z))] for x, z, _ in PP]},
    about="the PLANETARY POSTS at the plinth's corners and sides (OSM: Sunday to Saturday, Wednesday morning and afternoon, Rahu): "
          "where one pours water over the Buddha of the day one was born")
mat("marble", "planetary posts")
add("planetary buddhas", {"type": "component", "use": "components/seated-buddha", "params": {"S": 1.0, "detail": 2},
                          "at": [[r4(x), 1.1, r4(z), r4(math.atan2(x, z))] for x, z, _ in PP]})
mat("buddha", "planetary buddhas")
add("planetary basins", {"type": "box", "width": 1.2, "length": .7, "height": .5,
                         "at": [[r4(x + 1.1 * math.sin(math.atan2(x, z))), 0, r4(z + 1.1 * math.cos(math.atan2(x, z))), r4(math.atan2(x, z))] for x, z, _ in PP]})
mat("marble", "planetary basins")

# ======================================================================= THE HALLS AND THE LESSER STUPAS ON THE PLATFORM
BELLS = {444334683: ("King Singu's bell (Maha Gandha, 1779, 23 t)", 2.1, 2.4), 444334667: ("King Tharrawaddy's bell (Maha Tisada Gandha, 1841, 42 t)", 2.5, 2.7)}
CARD = {444334658, 444334659, 444334650, 444334660}
HALLS, LESSER = [], []
for f in sorted(S.features, key=lambda f: f.id):
    if "building" not in f.tags or f.area < 20 or f.tags.get("building") == "shrine" or f.id == 117379705: continue
    c = f.centre
    if not inside(c[0], c[1], PL): continue
    if f.tags.get("man_made") == "stupa": LESSER.append(f)
    else: HALLS.append(f)


def turned(frame, rects):
    """the frame turned a quarter at a time until its local +v points away from the stupa (a hall's image faces out)"""
    cx, cz, w, l, yaw = frame
    best = None
    for k in range(4):
        y = yaw + k * Q
        dv = (math.sin(y), math.cos(y)); score = dv[0] * cx + dv[1] * cz
        if best is None or score > best[0]: best = (score, k)
    rs = rects
    for _ in range(best[1]): rs = [(-v1, u0, -v0, u1) for u0, v0, u1, v1 in rs]
    return (cx, cz, w, l, yaw + best[1] * Q), rs


for k, f in enumerate(HALLS):
    fr, rects = rect_cover(f.outer, cell=1.0, min_side=3.0, keep=.86)
    fr, rects = turned(fr, rects)
    area = f.area
    card = f.id in CARD
    spire = (6.0, 24.0, 7) if card else ((min(7.0, .3 * math.sqrt(area)), min(20.0, max(9.0, .75 * math.sqrt(area))), 5) if area >= 150 else None)
    nm = f"hall {k + 1}" if not card else f"cardinal hall {'ESWN'[[444334658, 444334650, 444334659, 444334660].index(f.id)]}"
    bell = BELLS.get(f.id)
    ph = 5.0 if area > 400 or card else 4.2
    tazaung(add, nm, fr, rects, 0.0, M, post_h=ph, spire=spire, buddha=not bell and (card or area >= 400), flames=card, every=5.0,
            about=("the four CARDINAL SHRINE HALLS (OSM) against the plinth's bays, each before a Buddha of this age (Kakusanda east, "
                   "Konagamana south, Kassapa west, Gautama north) under a seven-tiered pyatthat" if nm == "cardinal hall E" else
                   "the HALLS (tazaung) on the platform as OSM maps them: marble plinths, red posts, tiered roofs, gilt pyatthat over the larger"
                   if k == 0 else None))
    if bell:
        about, dia, h = bell
        X, Z = to_world(fr, 0, 0)
        yc = .3 + ph
        add(nm + " bell", {"type": "loft", "axis": "y", "sides": 20, "at": [[r4(X), r4(yc - h - .35), r4(Z), 0]],
                           "sections": [{"s": 0, "a": r4(dia / 2), "b": r4(dia / 2)}, {"s": r4(h * .08), "a": r4(dia * .47), "b": r4(dia * .47)},
                                        {"s": r4(h * .3), "a": r4(dia * .4), "b": r4(dia * .4)}, {"s": r4(h * .75), "a": r4(dia * .36), "b": r4(dia * .36)},
                                        {"s": r4(h * .92), "a": r4(dia * .3), "b": r4(dia * .3)}, {"s": r4(h), "a": r4(dia * .12), "b": r4(dia * .12)},
                                        {"s": r4(h + .35), "a": .15, "b": .15}]},
            about=f"{about}: the bronze bell hung from the hall's ceiling")
        mat("bronze", nm + " bell")

for k, f in enumerate(LESSER):
    cx, cz, w, l, ya = min_rect(f.outer)
    W = min(w, l) * .95
    H = 36.0 if f.id == 117389465 else max(4.5, min(30.0, 1.5 * W))
    zedi(add, f"lesser stupa {k + 1}" if f.id != 117389465 else "naung taw gyi", r4(W), r4(H), [[r4(cx), 0, r4(cz), r4(ya)]], M,
         sides=16 if H > 20 else 8, steps=3 if W > 6 else 2, petals=H > 20, lite=H <= 20,
         about=("NAUNG TAW GYI, the 'elder brother' pagoda (OSM) at the platform's north-east" if f.id == 117389465 else
                "the LESSER STUPAS round the platform (OSM)" if k == 0 else None))

# the Bodhi trees (OSM) in their round marble planters
BT = [(f.outer[0][0], f.outer[0][1]) for f in S.features if f.name == "Bodhi Tree" and inside(f.outer[0][0], f.outer[0][1], PL)]
add("bodhi planters", {"type": "prism", "plan": {"sides": 12, "radius": 3.6}, "height": .9, "flatRoof": True, "at": [[r4(x), 0, r4(z), 0] for x, z in BT]},
    about="the BODHI TREES (OSM), grown from the tree of Bodh Gaya, in their marble planters")
mat("marble", "bodhi planters")
plant(D, "broadleaf", [(x, .85, z) for x, z in BT], name="bodhi")
mat("trunk", "bodhi trunks"); mat("leaves", "bodhi crowns")

# ======================================================================= THE HILL
CANOPY = 4.0


def hill0(x, z):
    """the hill as the DEM has it, its trees taken off away from the platform, never over the platform's foot"""
    d = out_d(x, z)
    return min(dem(x, z) - min(CANOPY, d * .08), -1.4 - .06 * d)


# the stairways: (name, the foot on the plain, the head on the platform's edge, width, side (stalls), gate spire)
STAIRS = [("south stairway", (-6.8, 300.0), (-1.8, 102.6), 9.0, 4.0, (7.0, 26.0, 7)),
          ("east stairway", (232.0, 19.4), (109.4, 9.0), 9.0, 4.0, (6.0, 21.0, 7)),
          ("west stairway", (-285.0, -11.5), (-101.2, -3.6), 8.0, 2.5, (6.0, 21.0, 7)),
          ("north stairway", (30.0, -278.0), (17.6, -174.6), 8.0, 2.5, (6.0, 21.0, 7))]
CORR = []                                                   # (stair_y, a, d, n, L, half width of the cut, foot zone)
GATE = 12.0
for nm, a, b, w, side, sp in STAIRS:
    ya = r4(hill0(*a))
    sy, segs, d, n, yaw_s, L = zaungdan(add, nm, a, b, ya, 0.0, w, M, side=side,
                                        about=f"the {nm.upper()} (zaungdan, OSM's course): {round(math.dist(a, b))} m and {-ya:.0f} m up the hill, "
                                              "flights between landings under a stepped run of tiered roofs on red posts")
    print(nm, "foot", ya, "length", round(math.dist(a, b), 1), "segments", len(segs))
    # the gate at its foot: a hall across the way with its pyatthat; the chinthe either side
    g0 = (a[0] - d[0] * GATE / 2, a[1] - d[1] * GATE / 2)
    fr = (g0[0], g0[1], 0, 0, yaw_s)
    gw = w + 2 * side
    tazaung(add, nm + " gate", fr, [(-gw / 2, -GATE / 2, gw / 2, GATE / 2)], ya - .3, M, post_h=5.5, plinth=.3, spire=sp, buddha=False, flames=True,
            about=f"the {nm}'s GATE at its foot, under its pyatthat")
    big_ch = nm.startswith("south")
    if not big_ch: CORR.append((sy, a, d, n, math.dist(a, b), w / 2 + side + 1.0, ya)); continue     # (the other gates' chinthe not drawn)
    cs, cb = (9.5, 2.4) if big_ch else (3.4, 1.4)
    pos = []
    for sd in (-1, 1):
        q = gw / 2 + (7.0 if big_ch else 3.0)
        pos.append([r4(a[0] - d[0] * (GATE + (4.5 if big_ch else 1.5)) + sd * n[0] * q), r4(ya - .3), r4(a[1] - d[1] * (GATE + (4.5 if big_ch else 1.5)) + sd * n[1] * q),
                    r4(math.atan2(-d[0], -d[1]))])
    add(nm + " chinthe", {"type": "component", "use": "components/shishi", "params": {"S": cs, "baseH": cb, **({} if big_ch else {"detail": 2})}, "at": pos},
        about=("the GIANT CHINTHE pair guarding the south gate" if big_ch else f"the chinthe pair at the {nm}'s gate"))
    mat("chinthe", nm + " chinthe")
    for _p in ("mane", "curls", "ball", "tail"): mat("chgold", f"{nm} chinthe/{_p}")
    mat("red", f"{nm} chinthe/base")
    CORR.append((sy, a, d, n, math.dist(a, b), w / 2 + side + 1.0, ya))


def ground(x, z):
    """the hill, cut (or banked up) along each stairway to just under its treads, the gate's forecourt level with its foot"""
    h = hill0(x, z)
    for sy, a, d, n, L, hw, ya in CORR:
        s = (x - a[0]) * d[0] + (z - a[1]) * d[1]
        t = abs((x - a[0]) * n[0] + (z - a[1]) * n[1])
        core = hw + CELL * 1.5
        if s < -GATE - 30 or s > L + 2 or t > core + 16: continue
        if s < 0: ys = ya
        else:
            ys = sy(x - d[0] * min(s, CELL * 1.5), z - d[1] * min(s, CELL * 1.5))   # (the lowest tread within a cell below)
            if ys is None: ys = ya
        k = max(0.0, min(1.0, (t - core) / 16), min(1.0, (-GATE - 6 - s) / 16))
        h = (ys - .45) * (1 - k) + h * k
    return h


# the paving: a darker band of flags from each stairway's head to the stupa's terraces (colour; 2 cm proud of the marble)
for nm, a, b, w, side, sp in STAIRS:
    L0 = math.hypot(*b); ux, uz = -b[0] / L0, -b[1] / L0; ln = L0 - 46.0
    add(nm + " path", {"type": "box", "width": ln, "length": w + 2.0, "height": .02, "flatRoof": True, "walked": True,
                       "at": [[r4(b[0] + ux * ln / 2), 0, r4(b[1] + uz * ln / 2), r4(math.degrees(math.atan2(-uz, ux)))]]},
        about=f"the {nm}'s path across the platform, darker flags")
    mat("paths", nm + " path")
CELL = 8.0                                                 # (10 left a walkable pocket under the south stair's head)
GX0, GZ0, GX1, GZ1 = -318.0, -312.0, 270.0, 330.0
G = Grid((GX0, GZ0, GX1, GZ1), CELL, ground)
rows = []
for j in range(G.nz):
    r = []
    for i in range(G.nx):
        x, z = GX0 + i * CELL, GZ0 + j * CELL
        # (the cells wholly under the platform left out: nodes deep inside it)
        if inside(x, z, PL) and all(inside(x + a * CELL, z + b * CELL, PL) for a in (-1, 1) for b in (-1, 1)): r.append("-")
        else: r.append(str(round(G.H[j][i] * 10)))
    rows.append(" ".join(r))
add("hill", {"type": "terrain", "origin": [GX0, GZ0], "cell": CELL, "scale": .1, "base": 0, "bottom": False, "heights": rows},
    about=f"SINGUTTARA HILL from the DEM ({DEM_CREDIT}), its trees taken off, cut for the stairways")
mat("grass", "hill")

# the hill's trees (OSM's on its slopes, and a wood between them)
import random
rnd = random.Random(7)
TR = [(f.outer[0][0], f.outer[0][1]) for f in S.features if f.tags.get("natural") == "tree" and len(f.outer) == 1 and f.name != "Bodhi Tree"]
TR = [(x, z) for x, z in TR if GX0 < x < GX1 and GZ0 < z < GZ1 and out_d(x, z) > 4][::4]
for _ in range(400):
    x, z = rnd.uniform(GX0 + 10, GX1 - 10), rnd.uniform(GZ0 + 10, GZ1 - 10)
    if out_d(x, z) < 8 or any(abs((x - a[0]) * n[0] + (z - a[1]) * n[1]) < hw + 4 and -GATE - 10 < (x - a[0]) * d[0] + (z - a[1]) * d[1] < L + 4
                              for sy, a, d, n, L, hw, ya in CORR):
        continue
    if all(math.hypot(x - p, z - q) > 9 for p, q in TR): TR.append((x, z))
    if len(TR) > 32: break
plant(D, "broadleaf", [(x, G.y(x, z) - .3, z) for x, z in TR], name="trees")
mat("trunk", "trees trunks"); mat("leaves", "trees crowns")

D.first(["hill", "platform"])
D.write(f"assets/architecture/{NAME}.json", "Shwedagon Pagoda",
        "THE SHWEDAGON PAGODA, Yangon, on Singuttara Hill: the gilded stupa as raised in the 15th and 18th centuries -- the plinth "
        "with its cut corners and cardinal bays, 64 small stupas and four larger round its terrace, the square and octagonal "
        "terraces, the three rings, the bell, the inverted alms bowl, the lotus petals, the banana bud, the hti, the vane and "
        f"the diamond orb, {TOP:.0f} m over the platform; round its foot the small shrines, the planetary posts, the chinthe; the "
        "marble platform with its halls under tiered roofs and gilt pyatthat, the lesser stupas, the bells and the Bodhi trees; "
        "the four covered stairways climbing the hill from their gates, the giant chinthe at the south. Plan from OpenStreetMap "
        f"({ATTRIBUTION}); the hill from the {DEM_CREDIT}. (code/tools/archgen/shwedagon.py, burmese.py)",
        era="1453-1900", region="Myanmar")
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Shwedagon Pagoda", "building": f"architecture/{NAME}",
    "_about": "The Shwedagon (code/tools/archgen/shwedagon.py): the stupa, the spires and the roofs' upper tiers in gold plate and leaf; "
              "the halls' posts, ceilings and clerestories red lacquer; their lower roofs red; the platform and plinths white marble; "
              "the hill's grass and trees.",
    "stone": {"color": "#d9a92e", "accent": "#b88a1c", "pat": "plaster"},
    "rules": [
        {"parts": M.get("diamond", []), "color": "#eef2f4", "accent": "#c9d2d8", "pat": "plaster", "_about": "the diamond orb"},
        {"parts": M.get("grass", []), "pattern": "materials/grass", "palette": "lawn", "scale": 6.0, "_about": "the hill's grass"},
        {"parts": M.get("leaves", []), "pattern": "materials/grass", "palette": "cloud-forest", "_about": "the trees' crowns"},
        {"parts": M.get("trunk", []), "pattern": "timber/bark", "_about": "their bark"},
        {"parts": M.get("bronze", []), "pattern": "materials/metal", "palette": "gold", "_about": "the bells' bronze"},
        {"parts": M.get("posts", []) + M.get("red", []), "pattern": "materials/lacquer", "palette": "lacquer-red", "_about": "the red lacquer of the posts and ceilings"},
        {"parts": M.get("roof", []), "pattern": "roofs/sheet metal", "palette": "silk-red", "_about": "the halls' lower roofs, red and gold"},
        {"parts": M.get("white", []), "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the whitewash"},
        {"parts": M.get("marble", []), "pattern": "floors/flagstones", "palette": "carrara", "_about": "the marble"},
        {"parts": M.get("paths", []), "pattern": "floors/flagstones", "palette": "marble-grey", "_about": "the darker paths to the stairs"},
        {"parts": M.get("chgold", []), "pattern": "roofs/gold leaf", "palette": "shwedagon-gold", "_about": "the chinthe's gilt mane, curls and ball"},
        {"parts": M.get("chinthe", []), "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the chinthe, whitewashed"},
        {"parts": M.get("buddha", []), "pattern": "roofs/gold leaf", "palette": "shwedagon-gold", "_about": "the Buddha images, gilt"},
        {"parts": M.get("gold", []), "pattern": "roofs/gold leaf", "palette": "shwedagon-gold", "_about": "the gold plate"},
        {"pattern": "roofs/gold leaf", "palette": "shwedagon-gold"}]})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "halls", len(HALLS), "lesser", len(LESSER), "shrines", len(SHR), "small", len(small), "big", len(big),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
