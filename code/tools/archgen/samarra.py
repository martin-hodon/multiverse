# THE GREAT MOSQUE OF SAMARRA and its MALWIYA, Iraq -- built for the Abbasid caliph al-Mutawakkil, 848-52: for two
# centuries the largest mosque in the world, a rectangle of baked-brick walls with half-round towers, and north of it the
# spiral minaret, a cone climbed by a ramp winding round its outside. As it stands now: the minaret whole, the walls
# standing (restored), the court empty but for the traces of the prayer hall's piers, the outer enclosure a low bank.
# SOURCED (Wikipedia, Great Mosque of Samarra; islamic-architecture.info WA-IQ-002; Archnet, Jami' al-Mutawakkil, after
# Creswell): the enclosure about 240 by 156 m, the walls 10 m high and 2.65 m thick of baked brick, 44 semicircular towers
# with the four at the corners; SIXTEEN DOORS -- six on the east, five on the west, three on the north, two on the qibla
# side flanking the mihrab; 28 windows, 24 of them on the qibla side, one an aisle but the mihrab's; the prayer hall 24
# rows of nine piers (25 aisles), the north riwaq three rows, the side riwaqs 22 rows of four -- 464 piers, baked-brick
# octagons; the mihrab a rectangular recess in the south wall; the outer ziyada 376 by 444 m. THE MALWIYA: 52 m high, its
# spiral 33 m across at the foot, the ramp winding five times anticlockwise; a square socle about 3 m high with recessed
# panels, nine a side and seven on the south (where the ramp comes up); 27.25 m north of the mosque's wall on its axis; a
# round pavilion on top with eight pointed-arched openings.
# OSM (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/samarra.json): the mosque's outline 237 by 156 m, its
# long axis 18 degrees east of north (the model is set square: +z is the qibla, south-south-west); the minaret's socle
# 38 m square, its middle 43 m off the north wall on the axis; the fence round the ziyada 376 by 444 m, the mosque in its
# south part, 53 m off its south side.
# WELL KNOWN, NOT RE-CHECKED: the ramp without a parapet, about 2.3 m wide; the straight ramp up to the socle on its
# south side; the walls' crowns worn round; the mihrab's projection on the south wall's outside.
# ESTIMATED: the towers' radius (2.1 m) and their places (on the qibla side on every third pier line, so the windows fall
# on the aisles between; the other sides at the same rhythm), which bays the doors are in, the four windows not on the
# qibla side (two each on the east and west by the prayer hall), the openings' sizes, the bays' depth (6 m), the ramp's
# batter, the pavilion's size and the narrow stair inside it to the top.
# NOT BUILT: the inner ziyada, the minaret's bridge to the mosque (gone), the fountain, the excavated houses.
# Frame: +x east, +z south (the qibla); y up from the desert.
#     python3 code/tools/archgen/samarra.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, wall_at, at
from stairs import outer_spiral, spiral_core

NAME = "samarra"
D = Doc(); A = D.add
box = lambda w, l, h, at_, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at_, **kw}
pointed = {"profile": "pointed", "spread": .5}

W, L = 156.0, 240.0                              # the enclosure (outer faces), x by z
WH, WT = 10.0, 2.65
IW, IL = W / 2 - WT, L / 2 - WT                  # the inner faces' half-sizes
A("desert", box(420, 470, .5, [[0, -.5, -50.0, 0]], walked=True), about="the plain of Samarra on the Tigris")
A("court", box(2 * IW, 2 * IL, .1, [[0, 0, 0, 0]], walked=True), about="the court and the prayer hall's floor, open to the sky now")

# ---------------------------------------------------------------- THE PLAN'S RHYTHM: aisles and pier lines
NA = 25                                          # aisles across the prayer hall (24 rows of piers)
AW = 2 * IW / NA                                 # 6.03 m
pier_x = [-IW + AW * k for k in range(1, NA)]    # the 24 pier lines
aisle_x = [-IW + AW * (i + .5) for i in range(NA)]
# the towers: on the qibla side on every third pier line, symmetric about the axis (k = 2, 5, ... 23): eight a side
TX = [pier_x[k - 1] for k in range(2, 24, 3)]
TZ = [-L / 2 + L * k / 13 for k in range(1, 13)]  # twelve a side on the long sides, ~18.5 m apart
TR, CR = 2.1, 3.0

# ---------------------------------------------------------------- THE WALLS: bays between the towers, with their openings
DOOR = lambda s, w=3.0: ("door", s, w)
WIN = lambda s: ("win", s, 1.4)
bayN = lambda k: ((([-W / 2] + TX + [W / 2])[k]), (([-W / 2] + TX + [W / 2])[k + 1]))
bayE = lambda k: ((([-L / 2] + TZ + [L / 2])[k]), (([-L / 2] + TZ + [L / 2])[k + 1]))
mid = lambda ab: (ab[0] + ab[1]) / 2
SIDES = {   # side: (outer line, along x or z, yaw (outward normal (sin, cos)), the stations, the openings)
    "s": (L / 2, "x", 0.0, TX, [WIN(x) for x in aisle_x if abs(x) > 1] + [DOOR(-4.2, 2.2), DOOR(4.2, 2.2), ("mihrab", 0.0, 3.0)]),
    "n": (-L / 2, "x", math.pi, TX, [DOOR(mid(bayN(k))) for k in (2, 4, 6)]),
    "e": (W / 2, "z", Q, TZ, [DOOR(mid(bayE(k))) for k in (1, 3, 5, 7, 9, 11)] + [WIN(mid(bayE(k))) for k in (10, 12)]),
    "w": (-W / 2, "z", -Q, TZ, [DOOR(mid(bayE(k))) for k in (1, 3, 6, 9, 11)] + [WIN(mid(bayE(k))) for k in (10, 12)]),
}
def opening(kind, at_, w):
    if kind == "door": return {"at": r4(at_), "width": w, "sill": 0, "springing": 4.2, "head": pointed, "glass": False}
    if kind == "win": return {"at": r4(at_), "width": w, "sill": 6.2, "springing": 8.0, "head": pointed, "glass": False}
    return {"at": r4(at_), "width": w, "sill": 0, "springing": 5.0, "head": pointed, "glass": False}      # the mihrab's arch
groups = {}
counts = {"door": 0, "win": 0}
for side, (line, along, yaw, st, ops) in SIDES.items():
    ends = [-(W if along == "x" else L) / 2] + st + [(W if along == "x" else L) / 2]
    xd = (math.cos(yaw), -math.sin(yaw))                     # (the wall's local +x in plan)
    for a, b in zip(ends, ends[1:]):
        c = (a + b) / 2; w = b - a
        cx, cz = (c, line) if along == "x" else (line, c)
        cl = (cx - WT / 2 * math.sin(yaw), cz - WT / 2 * math.cos(yaw))   # (the wall's centre line)
        mine = []
        for kind, s, ow in ops:
            if not a < s < b: continue
            px, pz = (s, line) if along == "x" else (line, s)
            u = (px - cx) * xd[0] + (pz - cz) * xd[1] + w / 2
            mine.append(opening(kind, u, ow)); counts[kind if kind != "mihrab" else "door"] += 0 if kind == "mihrab" else 1
        key = (r4(w), tuple(sorted((o["at"], o["width"], o["sill"]) for o in mine)))
        g = groups.setdefault(key, {"w": w, "ops": sorted(mine, key=lambda o: o["at"]), "at": []})
        g["at"].append(wall_at(cl[0], 0, cl[1], yaw, WT))
assert counts == {"door": 16, "win": 28}, counts
for k, g in enumerate(sorted(groups.values(), key=lambda g: (-len(g["at"]), g["w"]))):
    A(f"walls {k + 1}", {"type": "wall", "width": r4(g["w"] + .02), "height": WH, "thickness": WT, "glass": False, "openings": g["ops"], "at": g["at"]},
      about="the ENCLOSURE WALLS, baked brick, 10 m high and 2.65 m thick round a rectangle of 240 by 156 m: sixteen doors (six east, "
            "five west, three north, two flanking the mihrab) and 28 windows high up, 24 on the qibla side, one to each aisle" if k == 0 else None)
cw, cl_ = W / 2 - WT / 2, L / 2 - WT / 2
A("wall crown", {"type": "sweep", "sharp": True, "closed": True, "step": 100.0,
                 "path": [[r4(x), WH, r4(z)] for x, z in ((-cw, -cl_), (cw, -cl_), (cw, cl_), (-cw, cl_))],
                 "profile": [[r4(-WT / 2), 0], [r4(WT / 2), 0], [r4(WT / 2 - .35), .3], [.45, .5], [-.45, .5], [r4(-WT / 2 + .35), .3]]},
  about="the crown, worn round")
tw = [[r4(x), 0, r4(z), 0] for x in TX for z in (-L / 2, L / 2)] + [[r4(x), 0, r4(z), 0] for z in TZ for x in (-W / 2, W / 2)]
assert len(tw) + 4 == 44
A("towers", {"type": "column", "radius": TR, "height": WH + .7, "sides": 12, "at": tw},
  about="the HALF-ROUND TOWERS buttressing the walls, 40 of them (44 with the corners'): on the qibla side on every third pier line")
A("corner towers", {"type": "column", "radius": CR, "height": WH + .9, "sides": 16, "at": [[r4(sx * W / 2), 0, r4(sz * L / 2), 0] for sx in (-1, 1) for sz in (-1, 1)]},
  about="the round towers at the corners")
# the frieze: a row of shallow square panels just under the crown on the outer faces, between the towers
fr = []
for side, (line, along, yaw, st, ops) in SIDES.items():
    n = (math.sin(yaw), math.cos(yaw)); Ls = W if along == "x" else L
    stations = [-Ls / 2] + st + [Ls / 2]
    for a_, b_ in zip(stations, stations[1:]):
        lo, hi = a_ + (CR if a_ == -Ls / 2 else TR) + .6, b_ - (CR if b_ == Ls / 2 else TR) - .6
        k = max(1, int((hi - lo) / 2.6))
        for i in range(k + 1):
            u = lo + (hi - lo) * i / k
            x, z = (u, line) if along == "x" else (line, u)
            fr.append([r4(x + n[0] * .02), 8.85, r4(z + n[1] * .02), r4(yaw)])
A("frieze panels", box(1.0, .06, .8, fr), about="the FRIEZE: shallow recessed square panels in a row under the crown, all round the outside")
A("mihrab", box(7.0, 4.0, WH - 1.0, [[0, 0, r4(L / 2 + 2.0), 0]]), about="the MIHRAB's projection out of the qibla wall, closing its recess")
A("mihrab back", box(3.0, .05, 5.6, [[0, 0, r4(L / 2 - .03), 0]]), about="the mihrab recess's back, in shadow")
A("mihrab columns", {"type": "column", "radius": .2, "height": 4.6, "sides": 8, "at": [[r4(s * x), 0, r4(IL - .25), 0] for s in (-1, 1) for x in (1.75, 2.25)]},
  about="the mihrab's marble columns, two a side")

# ---------------------------------------------------------------- THE PRAYER HALL AND THE RIWAQS: their piers' traces
BD = 6.0
san = [[r4(x), 0, r4(IL - BD * j), 0] for x in pier_x for j in range(1, 10)]                 # 24 rows of nine
north = [[r4(x), 0, r4(-IL + BD * j), 0] for x in pier_x for j in range(1, 4)]               # three rows
z0, z1 = -IL + 3 * BD, IL - 9 * BD
sides = [[r4(s * (IW - BD * j)), 0, r4(z0 + (z1 - z0) * m / 23), 0] for s in (-1, 1) for j in range(1, 5) for m in range(1, 23)]   # 22 rows of four
assert len(san) + len(north) + len(sides) == 464
A("pier bases", box(1.9, 1.9, .45, san + north + sides),
  about="the traces of the 464 piers -- baked-brick octagons, marble columns at their corners -- that bore the flat roof 11 m up: "
        "the prayer hall's 24 rows of nine, the north riwaq's three rows, the side riwaqs' 22 rows of four; the court between")

# ---------------------------------------------------------------- THE ZIYADA: the outer enclosure's bank (OSM)
ZX0, ZX1, ZZ0, ZZ1 = -188.0, 188.0, -272.0, 172.0
A("ziyada", {"type": "sweep", "sharp": True, "closed": True, "step": 100.0,
             "path": [[x, 0, z] for x, z in ((ZX0, ZZ0), (ZX1, ZZ0), (ZX1, ZZ1), (ZX0, ZZ1))],
             "profile": [[-3.0, 0], [3.0, 0], [1.4, .6], [-1.4, .6]]},
  about="the ZIYADA, the outer enclosure 376 by 444 m, now a low bank in the desert (its line from OSM)")

# ---------------------------------------------------------------- THE MALWIYA
MZ = -L / 2 - 27.25 - 16.5                       # its middle: the spiral's foot 27.25 m off the north wall, on the axis
BASE, SQ = 3.0, 38.0                             # the socle: 3 m high, 38 m square (OSM)
PW = 1.2; NW = (SQ - 10 * PW) / 9
A("socle footing", box(SQ - .8, SQ - .8, 2.0, [[0, 0, r4(MZ), 0]]), about="(its lower courses: the first turn's foot stands in the socle)")
A("minaret socle", box(SQ - .8, SQ - .8, 1.0, [[0, 2.0, r4(MZ), 0]], walked=True),
  about="the MALWIYA: its square socle, 3 m high, its faces in recessed panels, nine a side and seven on the south")
piers = []
for k in range(10):
    s = -SQ / 2 + PW / 2 + k * (PW + NW)
    piers += [[r4(s), 0, r4(MZ + o * (SQ / 2 - .2)), 0] for o in (-1, 1)]
    piers += [[r4(o * (SQ / 2 - .2)), 0, r4(MZ + s), r4(Q)] for o in (-1, 1)]
A("socle piers", box(PW, .4, BASE, piers))
A("socle fills", box(r4(NW), .4, BASE, [[r4(-SQ / 2 + PW + NW / 2 + k * (PW + NW)), 0, r4(MZ + SQ / 2 - .2), 0] for k in (3, 5)]),
  about="the panels either side of the ramp's landing left flush")
RL = 14.4
A("approach ramp", {"type": "prism", "plan": {"rect": [3.0, RL]}, "height": BASE / 2, "slope": [0, r4(-BASE / RL)], "flatRoof": True, "walked": True,
                    "at": [[0, 0, r4(MZ + SQ / 2 - .4 + RL / 2), 0]]}, about="the straight ramp up to the socle on its south side")
# the spiral: five turns anticlockwise from the south, 33 m across at its foot, its outer face leaning in a little a turn
Y5 = 45.5                                        # the ramp's top, at the pavilion's door (the pavilion 6.5 m more: 52 m)
PITCH = [11.0, 9.75, 8.5, 7.25, 6.0]             # (the turns shorter as they rise: the narrow top turns no steeper than 1 in 4)
ramps, sp = outer_spiral(0.0, MZ, BASE, 16.5, 5, Y5 - BASE, 2.3, batter=.15, ccw=True, start=0.0, step=1.0, pitches=PITCH, strips=2, landing=.07)
for suf, d in ramps:
    A(("ramp " + suf).strip(), d, about=None if suf else "the RAMP winding five times anticlockwise round the outside, 2.3 m wide, without a "
      "parapet, rising 11 m in the first turn and 6 m in the last: each turn's wall stands on the turn below, so the cone climbs in a spiral step")
Y4 = sp.y(4)
for k, (y_, h_, r_, tp_) in enumerate(spiral_core(sp, BASE, Y4)):
    A(f"core {k + 1}", {"type": "column", "radius": r4(r_), "height": r4(h_), "taper": r4(tp_), "sides": 16, "at": [[0, r4(y_), r4(MZ), 0]]},
      about="the solid brick core the ramp winds round (in drums)" if k == 0 else None)
RC = sp.ro(5) - 1.2                              # the top storey: the last tread's end still 1.2 m wide
A("top storey", {"type": "column", "radius": r4(sp.core(Y4)), "height": r4(Y5 - Y4), "taper": r4(RC / sp.core(Y4)), "sides": 32,
                 "at": [[0, r4(Y4), r4(MZ), 0]]}, about="above the last turn's start the round top storey the pavilion stands on")
# the pavilion: round, eight pointed arches -- the door at the ramp's end (south), seven windows -- a narrow stair to the top
RP, PT, PH = 3.1, .6, 5.6
def face_of(n, want):
    """the face of a regular n-gon plan whose outward normal points `want` (radians from +z toward +x), planPoints' order"""
    pts = [(math.sin((k + .5) * 2 * math.pi / n), math.cos((k + .5) * 2 * math.pi / n)) for k in range(n)]
    if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0: pts = pts[::-1]
    return max(range(n), key=lambda i: math.cos(math.atan2((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) - want))
faces = {str(face_of(16, 0.0)): [{"h": PH, "openings": [{"at": 0, "width": 1.0, "sill": 0, "springing": 2.2, "head": pointed, "glass": False}]}]}
for k in range(1, 8):
    faces[str(face_of(16, k * math.pi / 4))] = [{"h": PH, "openings": [{"at": 0, "width": .9, "sill": .9, "springing": 2.6, "head": pointed, "glass": False}]}]
A("pavilion", {"type": "ring", "count": 8, "rOuter": RP, "rInner": r4(RP - PT), "height": PH, "y": 0, "turn": 0,
               "opening": {"width": 1.6, "sill": 0, "springing": 3.7, "head": pointed}, "place": [[0, r4(Y5), r4(MZ), 0]], "glass": False},
  about="the round PAVILION on top: eight pointed arches, the ramp ending at the southern one")
A("pavilion floor", {"type": "prism", "plan": {"sides": 16, "radius": r4(RP - PT + .05)}, "height": .15, "walked": True, "at": [[0, r4(Y5), r4(MZ), 0]]})
SZ, SR = -.65, 1.8                               # the stair north of the middle, the floor free by the door
A("pavilion stair", {"type": "spiral-stair", "radius": SR, "newel": .2, "turn": 18, "top": r4(PH + .5 - .15), "landing": 1.0, "soffit": .2,
                     "at": [[0, r4(Y5 + .15), r4(MZ + SZ), 0]]}, about="a narrow stair inside up to the top")
A("top platform", {"type": "prism", "plan": {"sides": 16, "radius": r4(RP + .1), "well": {"radius": r4(SR + .1), "sides": 16, "at": [0, SZ]}},
                   "height": .5, "walked": True, "at": [[0, r4(Y5 + PH), r4(MZ), 0]]}, about="the small platform on top, 52 m up")
A("top rim", {"type": "enclosure", "plan": {"sides": 16, "radius": r4(RP + .1)}, "thickness": .3, "height": .35, "openings": [], "at": [[0, r4(Y5 + PH + .5), r4(MZ), 0]]})
TOP = Y5 + PH + .85

D.first(["desert"])
ABOUT = ("THE GREAT MOSQUE OF SAMARRA (al-Mutawakkil, 848-52; +z south, the qibla), as it stands: its baked-brick enclosure of 240 by "
         "156 m, the walls 10 m high and 2.65 m thick with 44 half-round towers, the sixteen doors, the 28 windows high up (24 on the "
         "qibla side, one to each aisle), the mihrab's recess and projection; inside, the open court and the traces of the 464 piers "
         "of the prayer hall and riwaqs; round it the ziyada's bank; north of it on the axis the MALWIYA, %.0f m: its square socle "
         "in recessed panels, the straight ramp up to it and the spiral ramp turning five times anticlockwise round the stepped "
         "brick cone to the round pavilion with its pointed arches, a narrow stair inside to the top. Plan and orientation "
         "checked on OpenStreetMap -- (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/samarra.py)" % TOP)
D.write(f"assets/architecture/{NAME}.json", name="Great Mosque of Samarra", about=ABOUT, params={"detail": 4}, era="852-today", region="Iraq")
rules = [
    {"parts": ["desert", "ziyada"], "surface": "floor", "pattern": "stone/sand", "palette": "djoser-sand", "_about": "the desert"},
    {"parts": ["court"], "surface": "floor", "pattern": "stone/sand", "palette": "djoser-court"},
    {"parts": ["frieze panels"], "color": "#8a6644", "accent": "#7a5a3c", "pat": "plaster", "_about": "the frieze panels' shadowed backs"},
    {"parts": ["pavilion"], "color": "#a87e56", "accent": "#93704c", "pat": "brick", "_about": "the pavilion's brick a shade darker, its arches' reveals in shadow"},
    {"parts": ["mihrab back"], "color": "#6e5136", "accent": "#5e452e", "pat": "plaster", "_about": "the mihrab's shadowed back"},
    {"parts": ["mihrab columns"], "color": "#d8d0c0", "accent": "#c4bba8", "pat": "plaster", "_about": "the mihrab's marble"},
    {"parts": [n for n in D.parts if n.startswith("ramp")] + ["minaret socle", "approach ramp", "pavilion floor", "top platform"], "surface": "floor", "pattern": "stone/brick", "palette": "samarra-brick"},
    {"pattern": "stone/brick", "palette": "samarra-brick", "moss": False, "_about": "the Abbasid baked brick, tawny"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Great Mosque of Samarra", "building": f"architecture/{NAME}",
           "_about": "The Great Mosque of Samarra (code/tools/archgen/samarra.py): all baked brick, tawny and sun-faded, on the desert.",
           "stone": {"color": "#c49a6c", "accent": "#b08658", "pat": "brick"}, "rules": rules})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
