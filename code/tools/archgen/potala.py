# THE POTALA PALACE, Lhasa -- the White Palace (Potrang Karpo, 1645-48, the Fifth Dalai Lama) and the Red Palace (Potrang
# Marpo, 1690-94), on the Marpo Ri, the Red Hill, over the valley of Lhasa; the Shol, the walled village of the palace's
# printers, officials and servants, at its south foot.
# THIRD LAYER (2026-12-22, arch pass): rebuilt on SURVEYS -- the footprint, the Shol and its walls from OpenStreetMap
# (code/tools/archgen/osm/potala.json: the palace outline (way 31475419), the Shol's walls (barrier=city_wall), its gate (Shol
# Gate, 宫门), corner towers, east and west gates, printing house and the other houses with their outlines; the visitors'
# way up the south front and to the east gate), the hill from the AWS Terrain Tiles (code/tools/archgen/osm/potala-dem.json,
# shared code/tools/archgen/dem.py) -- and on the Tibetan parts made shared in code/tools/archgen/tibetan.py (battered masses, the
# trapezoid windows in black frames, the penbu band, parapets, gyaltsen, the gilt roofs).
# SOURCES: OSM (c) OpenStreetMap contributors, ODbL 1.0; Wikipedia (Potala Palace: 400 m east-west, 350 m north-south with
# the foot; 13 storeys; walls 3 m thick, 5 m at the foot; Deyangshar: the White Palace's east court, ~1600 m2); the
# ground from the AWS Terrain Tiles (Mapzen; SRTM): a SURFACE model, so it carries the palace too -- the rock under it is
# made here (`rock`): the DEM where it is lower (the bare north slope, the ends), a designed hill under the buildings
# (its crest along the palace's back, 63 m over the Shol under the Red Palace, falling to both ends), cut down where the
# stairways climb. Heights over the Shol's lowest ground: the DEM's top (smoothed by its 30 m cells) is 88 m; the Red
# Palace's parapet is set at 100 m, its gilt finials ~114 m (the "117 m" of the guides, from the foot).
# ESTIMATED: each block's height and set-back (from photographs of the south front: the Red Palace highest in the middle,
# crimson over its white base; the yellow building on its east; the White Palace east, lower, with the Deyang Shar court
# on its east halfway up the hill; the monks' quarters (Namgyal, the Zhasha) west of the Red Palace and the west wing
# stepping down to the round west bastion, the tall blank wall low on the west where the great thangkas were hung; the
# east wing stepping down to the round east bastion); the rows of windows; the lower white walls the zigzag stairways
# climb along (their course from OSM's way, laid out as four legs on four walls); the gilt roofs' number and places.
# NOT BUILT: the rooms (over a thousand), the chapels' interiors, the courts inside the Red Palace (the light wells),
# the curtains' stripes, the north kora wall at the hill's foot.
# WALKED: the zigzag stairways from the Shol to the terrace before the White Palace and along it into the Deyang Shar;
# the east stairway from the Shol's east side to the court's east gate; from the court the triple stair to the White
# Palace's porch, the stair tower inside its corner to the White Palace's roof, and stairs over the yellow building's
# roof to the Red Palace's roof terrace and its top storey with the gilt roofs.
# Frame: x east, z south, y up from the Shol's lowest ground; origin 29.65778 N, 91.11694 E.
#     python3 code/tools/archgen/potala.py
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add
from osmplan import Site, ATTRIBUTION
from dem import Dem, Grid, CREDIT as DEM_CREDIT
from stairs import flight_foot, switchback
from tibetan import Block, battered, windows, penbu as penbu_, parapet, gyaltsen, golden_roof, rhythm


def penbu(*a, **k):
    """the penbu, its band let only a little into the wall (no false rooms under it where it overhangs a roof or the rock)"""
    k.setdefault("inner", .3)
    return penbu_(*a, **k)

NAME = "potala"
D = Doc(); A = D.add
ORIGIN = (29.65778, 91.11694)
S = Site(NAME, origin=ORIGIN)
DSM = Dem(NAME)
BASE = 3652.4                                    # (the Shol's lowest ground, metres over the sea: y 0)
WIN = []                                         # every window: [x, y, z, yaw] on its face
WINL = []                                        # the main fronts' windows, with their lintels


def lerp(tab, v):
    if v <= tab[0][0]: return tab[0][1]
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if v <= b: return p + (q - p) * (v - a) / (b - a)
    return tab[-1][1]


# ---------------------------------------------------------------- THE ROCK
# the crest along the palace's back (its height, where it runs), the slopes as shares of it, south and north
HC = [(-230, 0.0), (-190, 8.0), (-150, 20.0), (-110, 33.0), (-60, 48.0), (-20, 52.0), (20, 52.0), (60, 50.0), (110, 44.0), (160, 34.0),
      (200, 26.0), (240, 14.0), (285, 0.0)]
ZC = [(-150, 10.0), (-100, -10.0), (-60, -30.0), (-20, -40.0), (20, -42.0), (80, -50.0), (150, -50.0), (240, -45.0)]
GS = [(0, 1.0), (30, .86), (60, .47), (80, .27), (100, .13), (130, .04), (160, 0.0)]
GN = [(0, 1.0), (50, .72), (90, .44), (110, .24), (130, .12), (150, .04), (175, 0.0)]
CAPS = []                                        # (x0, x1, z0, z1, the most the rock may stand there: under a terrace)
CUTS = []                                        # stairways: (x, z, y of the treads, half width) every metre along them


def hill(x, z):
    h, zc = lerp(HC, x), lerp(ZC, x)
    return h * (lerp(GS, z - zc) if z > zc else lerp(GN, zc - z))


def rock(x, z):
    r = min(hill(x, z), max(0.0, DSM(x, z) - BASE))
    for cx, cz, cy, hw in CUTS:
        d = math.hypot(x - cx, z - cz)
        if d < 40: r = min(r, cy - 1.6 + .65 * max(0.0, d - hw - 1.5))
    r *= min(1.0, max(0.0, (x + 215.0) / 70.0), max(0.0, (290.0 - x) / 50.0))   # (the hill's tails trimmed: not the west hills' DEM)
    for x0, x1, z0, z1, cap in CAPS:
        if x0 <= x <= x1 and z0 <= z <= z1: r = min(r, cap)
    if 20.0 <= x <= 60.0 and 26.0 <= z <= 66.0:                # (the knob west of the zigzag's foot: let down below its first wall)
        r = min(r, 8.0 + .6 * max(0.0, 36.0 - x) + .5 * max(0.0, 30.0 - z) + .25 * max(0.0, z - 56.0))
    return max(0.0, r)


# ---------------------------------------------------------------- THE STAIRWAYS' COURSES (first: the rock is cut for them)
RISE = .18
# THE ZIGZAG on the south front (OSM's way 51869413 climbs the slope in front of the White Palace in four long legs, back
# and forth; here each leg climbs along the face of a white wall, arriving on its top at a landing, turning onto the
# terrace and climbing along the next wall): the walls' fronts (z), their tops (y)
ZW = [(46.0, 11.0), (35.0, 22.0), (24.0, 33.0), (13.0, 44.0)]      # the fourth wall is the terrace's front (T44)
ZX0, ZX1 = 50.0, 94.0                                              # the legs run between these
LW = 3.4                                                           # the legs' width
LEGS = []                                                          # (x0, x1, z, y0, y1): from x0 to x1
for k, (zf, yt) in enumerate(ZW):
    y0 = ZW[k - 1][1] if k else None
    z = zf + 1.2 + LW / 2 + (0.0 if k else 0.4)                     # (clear of the wall's battered foot)
    xa, xb = (ZX1, ZX0) if k % 2 == 0 else (ZX0, ZX1)
    LEGS.append([xa, xb, z, y0, yt])
# the east stairway (OSM: up the Shol's east side, then along the slope to the court's east gate): legs (a, b, y0, y1)
EAST = [((181.0, 57.0), (181.0, 18.0), None, 17.0), ((185.0, 8.0), (214.0, 8.0), 17.0, 30.0), ((214.0, -2.0), (182.0, -26.5), 30.0, 44.0)]


def cut_line(a, b, y0, y1, hw):
    L = math.dist(a, b); n = max(2, int(L))
    for i in range(n + 1):
        t = i / n
        CUTS.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, y0 + (y1 - y0) * t, hw))


# (the lowest leg's foot: the ground there before the cut)
LEGS[0][3] = round(min(hill(LEGS[0][0], LEGS[0][2]), max(0.0, DSM(LEGS[0][0], LEGS[0][2]) - BASE)) - .3, 2)
EAST[0] = (EAST[0][0], EAST[0][1], round(min(hill(*EAST[0][0]), max(0.0, DSM(*EAST[0][0]) - BASE)) - .3, 2), EAST[0][3])
for k, (zf, yt) in enumerate(ZW[:-1]): CAPS.append((34.0, 110.0, ZW[k + 1][0] - 1.0, zf + 7.0, yt - 1.5))
LEGS[0][0] = ZX0 + max(8.0, round((LEGS[0][4] - LEGS[0][3]) / RISE) * .75)
for xa, xb, z, y0, y1 in LEGS: cut_line((xa, z), (xb, z), y0, y1, LW / 2)
for a, b, y0, y1 in EAST: cut_line(a, b, y0, y1, LW / 2)

# the ground's grid: its triangles are what every foot reads
GX0, GZ0, GX1, GZ1, CELL = -270.0, -228.0, 300.0, 252.0, 6.0
G = Grid((GX0, GZ0, GX1, GZ1), CELL, rock)


def soften_rim(G, fade=15.0, land=1.2):
    """the hill's foot faded into the plain: the land mask (rock >= `land`) blurred, the heights scaled down by it over
    ~`fade` m from the outline and never raised -- the outline a smooth contour, not the DEM's raster steps"""
    nx, nz = G.nx, G.nz
    def blur(A, k):
        for _ in range(3):                                           # (three box passes ~ a gaussian)
            B = [[0.0] * nx for _ in range(nz)]
            for j in range(nz):
                for i in range(nx):
                    a, b = max(0, i - k), min(nx - 1, i + k)
                    B[j][i] = sum(A[j][a:b + 1]) / (2 * k + 1)
            A = [[0.0] * nx for _ in range(nz)]
            for j in range(nz):
                for i in range(nx):
                    a, b = max(0, j - k), min(nz - 1, j + k)
                    A[j][i] = sum(B[jj][i] for jj in range(a, b + 1)) / (2 * k + 1)
        return A
    k = max(1, round(fade / G.c / 3))
    M = blur([[1.0 if h >= land else 0.0 for h in row] for row in G.H], k)
    S = blur([row[:] for row in G.H], k)
    for j in range(nz):
        for i in range(nx):
            m = M[j][i]
            f = min(1.0, max(0.0, (m - .3) / .5), max(0.0, (min(i, nx - 1 - i, j, nz - 1 - j) * G.c - 4.0) / 20.0))   # (and at the grid's edge)
            f = f * f * (3 - 2 * f)
            G.H[j][i] = min(G.H[j][i], S[j][i] if m < .97 else G.H[j][i]) * f


soften_rim(G)
gy = G.y


def foot_rect(x0, x1, z0, z1, out=0.0):
    """a metre under the lowest ground round a mass's foot (its plan grown by its batter)"""
    x0, x1, z0, z1 = x0 - out, x1 + out, z0 - out, z1 + out
    pts = [(x0 + (x1 - x0) * k / 16, z) for k in range(17) for z in (z0, z1)] + [(x, z0 + (z1 - z0) * k / 16) for k in range(17) for x in (x0, x1)]
    return math.floor(min(gy(x, z) for x, z in pts) - 1.0)


def top_rect(x0, x1, z0, z1):
    return max(gy(x0 + (x1 - x0) * i / 10, z0 + (z1 - z0) * j / 10) for i in range(11) for j in range(11))


SOLID = []                                       # the blocks' top plans (the ground under them is not drawn)


def mass(name, x0, x1, z0, z1, top, lean=.07, about=None, y0=None, walked=False):
    """a battered block from its foot on the rock (or y0: standing on another's roof, set .3 into it) to `top`: its
    Block; `walked`: its roof is walked on (the stairways' way, the terraces, the court)"""
    if y0 is not None: y0 -= .3
    if y0 is None:
        y0 = foot_rect(x0, x1, z0, z1, lean * 60)
        y0 = foot_rect(x0, x1, z0, z1, lean * (top - y0))
    hr = top_rect(x0, x1, z0, z1)
    if hr > top - .3: print(f"  !! the rock ({hr:.1f}) comes through {name}'s top ({top})")
    B = battered(D, name, x0, x1, z0, z1, y0, top - y0, round(lean * (top - y0), 2), about, **({"walked": True} if walked else {}))
    SOLID.append((x0, x1, z0, z1))
    return B


def rows(a, b, step=3.4):
    """window rows from a to b"""
    n = int((b - a) / step + 1e-6)
    return [round(a + step * k, 2) for k in range(n + 1)]


# ================================================================ THE RED PALACE (Potrang Marpo), in the middle, highest
RP = mass("red palace", -38.0, 30.0, -62.0, -6.0, 100.0, .05, y0=58.0,
          about="the RED PALACE (Potrang Marpo, 1690-94) in the middle, highest: crimson, the chapels and the Dalai Lamas' gilt stupa tombs", walked=True)
WINL += RP.windows(rows(60.6, 95.0), every=3.4, faces="s", margin=2.5, blank={"s": [(-15.5, 7.5)]})
WIN += RP.windows(rows(87.0, 95.0), every=3.6, faces="w")
WIN += RP.windows(rows(62.0, 83.6), every=3.8, faces="w", blank={"w": [(-30.0, 0.0)]})        # (behind the monks' quarters: none)
WIN += RP.windows(rows(93.0, 95.0), every=3.6, faces="e", blank={"e": [(-57.0, -50.0)]})
WIN += RP.windows(rows(61.5, 95.0, 3.6), every=4.0, faces="n", keep=rhythm(2))
# its north side: the white base the crimson stands on (as on the south), on a level plinth on the rock
RNB = mass("red palace north base", -42.0, 34.0, -66.0, -6.0, 58.2, .07, about="the Red Palace's white base on its north side, over a level plinth on the rock")
WIN += RNB.windows(rows(RNB.y0 + 4.0, 55.0, 3.6), every=4.2, faces="nw", margin=3.0, keep=rhythm(1))
RNP = mass("red palace north plinth", -46.0, 38.0, -75.0, -67.6, round(max(46.0, top_rect(-46.0, 38.0, -75.0, -67.6) + 1.0), 1), .04,
           about="the level plinth along the north foot")
parapet(D, "red palace north plinth parapet", RNP, gaps={"s": [(-99, 999)]})
RPC = mass("red palace centre", -15.0, 7.0, -8.0, -3.0, 100.0, .05, y0=56.0,
           about="its middle bay standing forward, darker, the great curtains hung over its upper windows", walked=True)
WINL += RPC.windows(rows(60.6, 81.0), every=3.4, faces="s", margin=2.0)
A("red palace curtains", {"type": "box", "width": 19.0, "length": .5, "height": 11.0, "at": [[-4.0, 84.6, r4(-3.0 + RPC.off(90) + .2), 0]]},
  about="the great curtains of black yak hair hung over the middle bay's top storeys")
pR = penbu(D, "red palace penbu", RP, h=3.2, mirrors="s", every=6.0, gaps={"e": [(-55.6, -51.6)], "s": [(-14.4, 6.4)]})   # (behind the centre bay: its roof one with this)
pRC = penbu(D, "red palace centre penbu", RPC, h=3.2, mirrors="s", every=5.0, coping=0, gaps={"n": [(-16.0, 8.0)]})
RT = mass("red palace top storey", -30.0, 22.0, -56.0, -16.0, 105.5, .0, y0=100.0, about="its top storey over the roof terrace, carrying the gilt roofs", walked=True)
# the top storey is hollow: the chapel hall, its door on the south between two windows, its flat roof a slab
D.parts["red palace top storey"] = {"type": "enclosure", "plan": {"rect": [52.0, 40.0]}, "thickness": 1.1, "height": 5.0, "glass": False, "interior": True, "at": [[-4.0, 100.0, -36.0, 0]],
    "faces": {"0": [{"at": -1.915, "width": 2.0, "sill": 0, "springing": 2.8, "head": {"profile": "flat"}, "glass": False}]}, "_about": "its top storey over the roof terrace, carrying the gilt roofs: the chapel hall inside"}
A("red palace top roof", {"type": "box", "width": 52.0, "length": 40.0, "height": .5, "at": [[-4.0, 105.0, -36.0, 0]], "walked": True}, about="the top storey's flat roof")
WIN += RT.windows([102.0], every=3.6, faces="sew", blank={"w": [(-35.0, -28.0)]})
penbu(D, "red palace top penbu", RT, h=1.6, mirrors="s", every=5.0, gaps={"w": [(-33.6, -29.8)]})
# the white base under the Red Palace: its lower storeys whitewashed, stepping down to the rock
RB = mass("red palace base", -42.0, 40.0, -8.0, 10.0, 58.0, .08, about="the WHITE BASE under the Red Palace: its lower storeys, whitewashed")
WIN += RB.windows(rows(RB.y0 + 5.0, 55.0), every=4.0, faces="s", margin=2.5)
parapet(D, "red palace base parapet", RB)
RL = mass("red palace lower base", -39.0, 40.0, 11.0, 20.0, 44.0, .1, walked=True)   # (from where the base's batter meets its top)
WIN += RL.windows(rows(RL.y0 + 5.0, 41.0, 4.0), every=5.0, faces="s", margin=3.0)
parapet(D, "red palace lower base parapet", RL, gaps={"e": [(-99, 99)]})
# the yellow building on the Red Palace's east
YB = mass("yellow building", 30.0, 46.0, -56.0, -14.0, 92.0, .05,
          about="the YELLOW BUILDING (the Zhacang) between the Red and the White Palace, where the great thangkas were kept", walked=True)
WINL += YB.windows(rows(87.5, 89.0, 3.0), every=3.6, faces="s")
WIN += YB.windows([89.0], every=4.0, faces="e", blank={"e": [(-42.5, -37.5)]})
penbu(D, "yellow building penbu", YB, h=2.0, mirrors="s", every=5.0, gaps={"e": [(-41.6, -38.4)]})
# (the corner between the Red Palace's base, the White Palace and the yellow building: built up solid)
A("white palace corner", {"type": "box", "width": 7.0, "length": 6.0, "height": r4(52.0 - 40.0), "at": [[43.5, 40.0, -6.0, 0]]})

# ================================================================ THE WHITE PALACE (Potrang Karpo), east
WP = mass("white palace", 46.0, 112.0, -60.0, -8.0, 86.0, .055,
          about="the WHITE PALACE (Potrang Karpo, 1645-48), east: the Dalai Lamas' quarters and the government's halls, whitewashed", walked=True)
WINL += WP.windows(rows(47.5, 83.0), every=3.6, faces="s", margin=3.0, keep=rhythm(0))
WIN += WP.windows(rows(47.5, 76.0), every=3.8, faces="e", margin=3.0, blank={"e": [(-47.0, -16.0)]}, keep=rhythm(4))
WIN += WP.windows(rows(62.0, 83.0, 4.0), every=4.2, faces="n", margin=3.0)
pW = penbu(D, "white palace penbu", WP, h=2.6, mirrors="se", every=6.0, gaps={"e": [(-41.6, -38.0)]})
# THE GREAT EAST HALL (Tsomchen Shar) in its top storeys: the mass stops at the hall's floor, the walls go on round the hall with
# the same batter, a slab over them; its door from the stair tower's landing
from church import M
HF, HC, HX0, HX1, HZ0, HZ1, HD = 78.8, 85.2, 82.0, 110.4, -53.8, -25.8, -39.8          # (floor, ceiling, the hall's sides, its door's middle)
_o = lambda y: WP.off(y); _full = D.parts["white palace"]
D.parts["white palace"] = {**_full, "plan": {"rect": [r4(66.0 + 2 * _o(HF)), r4(52.0 + 2 * _o(HF))]}, "height": r4(HF - WP.y0), "batter": {"out": r4(_o(WP.y0) - _o(HF))}}
_w = M()
def _wall(x0, x1, z0, z1, y0=HF, y1=HC, lean=""):
    """a piece of the walls, the sides named in `lean` on the outer face"""
    _w.rings([[(x0 - (_o(y) if "w" in lean else 0), y, z0 - (_o(y) if "n" in lean else 0)), (x1 + (_o(y) if "e" in lean else 0), y, z0 - (_o(y) if "n" in lean else 0)),
               (x1 + (_o(y) if "e" in lean else 0), y, z1 + (_o(y) if "s" in lean else 0)), (x0 - (_o(y) if "w" in lean else 0), y, z1 + (_o(y) if "s" in lean else 0))] for y in (y0, y1)])
_wall(46.0, HX0, -60.0, -8.0, lean="wns"); _wall(HX0, 112.0, -60.0, HZ0, lean="en"); _wall(HX0, 112.0, HZ1, -8.0, lean="es")
_wall(HX1, 112.0, HZ0, HD - 1.0, lean="e"); _wall(HX1, 112.0, HD + 1.0, HZ1, lean="e"); _wall(HX1, 112.0, HD - 1.0, HD + 1.0, HF + 2.4, HC, "e")
A("white palace hall walls", _w.part(), about="the White Palace's top storeys round the great east hall")
A("white palace hall roof", {"type": "box", "width": 66.0, "length": 52.0, "height": .8, "at": [[79.0, HC, -34.0, 0]], "walked": True})
T44 = mass("white palace terrace", 40.0, 118.0, -5.6, 13.0, 44.0, .08,
           about="the terrace before the White Palace, on the great white walls the zigzag stairways climb", walked=True)
WIN += T44.windows(rows(T44.y0 + 6.0, 40.0, 4.0), every=6.0, faces="s", margin=6.0, blank={"s": [(86.0, 100.0)]})
parapet(D, "white palace terrace parapet", T44, gaps={"s": [(ZX1 - 3.0, ZX1 + 5.0)], "e": [(-8.0, 13.0)], "w": [(-8.0, 13.0)], "n": [(-99.0, 999.0)]})

# ---------------------------------------------------------------- THE DEYANG SHAR, the White Palace's east court
DS = mass("deyang shar", 106.0, 172.0, -52.0, 4.0, 44.0, .07,
          about="the DEYANG SHAR, the White Palace's east court halfway up the hill (~1600 m2), on its battered platform", walked=True)
WIN += DS.windows(rows(DS.y0 + 5.0, 40.0, 4.0), every=6.0, faces="se", margin=4.0)
RN = mass("deyang shar north range", 106.0, 172.0, -64.0, -46.0, 58.0, .06, about="the ranges round the court: monks' schools and offices, two and three storeys")
WIN += RN.windows([47.0, 50.4, 53.8], every=3.6, faces="s", margin=8.0)
WIN += RN.windows(rows(RN.y0 + 5, 54.0), every=4.0, faces="n", margin=3.0)
penbu(D, "deyang shar north range penbu", RN, h=1.6, mirrors=None)
RS_ = mass("deyang shar south range", 118.0, 160.0, -12.0, 4.0, 52.0, .0, y0=44.0)
WIN += RS_.windows([46.0, 49.4], every=3.6, faces="sn", margin=2.5)
penbu(D, "deyang shar south range penbu", RS_, h=1.4, mirrors=None, inner=.1)
RE1 = mass("deyang shar east range", 160.0, 172.0, -46.0, -34.0, 54.0, .0, y0=44.0)
RE2 = mass("deyang shar east range south", 160.0, 172.0, -26.0, 4.0, 54.0, .0, y0=44.0)
for B_, nm in ((RE1, "east range"), (RE2, "east range south")):
    WIN += B_.windows([46.5, 50.0], every=3.6, faces="we", margin=2.0)
    penbu(D, f"deyang shar {nm} penbu", B_, h=1.4, mirrors=None, inner=.1)
# the White Palace's east porch and the triple stair up to it from the court; the stair tower to the roof
PO = mass("white palace porch", 112.0, 124.0, -45.6, -18.0, 53.6, .0, y0=44.0, about="the White Palace's porch on its east face, over the court", walked=True)
WIN += PO.windows([47.5, 50.5], every=3.0, faces="s", margin=1.8)
A("white palace porch columns", {"type": "column", "radius": .32, "height": 9.6, "sides": 8, "at": [[124.3, 44.0, r4(z), 0] for z in (-41.0, -37.5, -22.5, -19.0)]})
POR = 53.6
A("white palace sunlight gallery", {"type": "box", "width": .7, "length": 21.4, "height": 6.4, "at": [[112.35, 77.6, -26.7, 0]]},
  about="the White Palace's top storeys over the court: the Sunlight Halls' gallery, dark under its curtains")
A("white palace sunlight gallery trim", {"type": "box", "width": .9, "length": 31.0, "height": .5, "at": [[112.4, 84.0, -31.0, 0]]})
PH = mass("white palace porch hall", 112.0, 119.0, -35.0, -21.0, 60.6, .0, y0=POR, about="the entrance hall on the porch, two storeys, its front on red columns behind a black curtain")
D.parts["white palace porch hall"] = {"type": "enclosure", "plan": {"rect": [7.0, 14.0]}, "thickness": .8, "height": 7.0, "glass": False, "interior": True, "at": [[115.5, POR, -28.0, 0]],
    "faces": {"0": [], "2": [], "3": [], "1": [{"at": 0, "width": 2.4, "sill": 0, "springing": 2.5, "head": {"profile": "flat"}, "glass": False}]}, "_about": "the entrance hall on the porch, two storeys, its front on red columns behind a black curtain: hollow, painted"}
A("white palace porch hall roof", {"type": "box", "width": 5.4, "length": 12.4, "height": .5, "at": [[115.5, POR + 6.5, -28.0, 0]], "walked": True})
A("white palace porch hall columns", {"type": "column", "radius": .3, "height": 7.0, "sides": 8, "at": [[119.7, POR, r4(z), 0] for z in (-34.4, -30.2, -25.8, -21.6)]})
penbu(D, "white palace porch hall penbu", PH, h=1.2, mirrors="e", every=3.5, coping=.2)
A("white palace porch curtain", {"type": "box", "width": .4, "length": 12.0, "height": 2.9, "at": [[119.25, 56.5, -28.0, 0]]})
TRI = []
nT = round((POR - 44.0) / .2); rT = (POR - 44.0) / nT; runT = .28
for z in (-35.0, -30.0, -25.0):
    px, pz, yw = flight_foot((124.0 + nT * runT + .2, z), (-1.0, 0.0), 1.8)
    TRI.append([r4(px), 44.0, r4(pz), r4(yw)])
A("white palace triple stair", {"type": "flight", "steps": nT, "run": runT, "top": r4(nT * rT), "width": 1.8, "landing": .4, "railing": False, "at": TRI},
  about="the triple stair from the court to the White Palace's porch (the steep ladders of its east front)")
# the stair tower: a switchback from the porch to the White Palace's roof, in walls of its own
TX0, TX1, TZ0, TZ1 = 113.6, 121.4, -42.0, -37.6
nTot = round((86.0 - POR) / RISE); nF = nTot // 10; FL = [10] * nF + ([nTot - 10 * nF] if nTot - 10 * nF else [])
if FL[-1] < 3: FL[-2] += FL[-1]; FL.pop()
RZ = (86.0 - POR) / sum(FL)
SW, SG, SD, SR = 1.5, .2, 1.3, .27
assert len(FL) % 2 == 0, FL                      # (an even count arrives at the foot's end: the west wall's door)
lane = TX0 + .45 + SD
A("white palace stair tower", {"type": "enclosure", "plan": {"rect": [r4(TX1 - TX0), r4(TZ1 - TZ0)]}, "thickness": .45, "height": r4(86.0 - POR),
                               "at": [[r4((TX0 + TX1) / 2), POR, r4((TZ0 + TZ1) / 2), 0]],
                               "faces": {"0": [{"at": -2.4, "width": 1.4, "sill": 0, "springing": 2.3, "head": {"profile": "flat"}}],
                                         "3": [{"at": 0, "width": 1.5, "sill": r4(HF - POR), "springing": r4(HF - POR + 2.2), "head": {"profile": "flat"}, "glass": False}]}},   # (3: into the great east hall)
  about="the stair tower in the court's corner, up the White Palace's east face to its roof (its walls' heads level with the roof: stepped over onto it)")
TB = Block(TX0, TX1, TZ0, TZ1, POR, 86.0 - POR, 0.0)
WIN += TB.windows(rows(62.6, 81.0, 4.6), every=2.4, faces="es", margin=1.4)
penbu(D, "white palace stair tower penbu", TB, h=1.6, t=.55, mirrors=None, gaps={"w": [(-43.0, -37.0)]})
A("white palace stair", switchback(FL, RZ, SR, SW, SG, SD, [r4(lane), POR, r4(TZ0 + .45 + SW / 2 + .05), 0.0]))
_v = M()
_v.box(111.9, TX0 + .05, HF - .4, HF, HD - 1.3, HD + 1.3).box(111.9, TX0, HF + 2.4, HF + 2.8, HD - 1.3, HD + 1.3)
for _q in (-1, 1): _v.box(111.9, TX0, HF, HF + 2.4, min(HD + _q, HD + _q * 1.3), max(HD + _q, HD + _q * 1.3))
A("white palace hall passage", _v.part(), about="the covered way from the stair's landing into the great east hall")
A("white palace stair bridge", {"type": "box", "width": 4.0, "length": 2.8, "height": 1.0, "at": [[112.9, 85.0, -39.8, 0]], "walked": True})

# ================================================================ WEST: the monks' quarters, the west wing, the bastion
NG = mass("namgyal", -66.0, -42.0, -26.0, 22.0, 84.0, .07,
          about="the monks' quarters west of the Red Palace (the Namgyal college, the Zhasha), whitewashed")
WINL += NG.windows(rows(NG.y0 + 8.0, 81.0), every=3.8, faces="s", margin=2.5, keep=rhythm(3, 9))
WIN += NG.windows(rows(50.0, 81.0, 3.8), every=4.0, faces="w", margin=3.0, blank={"w": [(-9.0, 23.0)]})   # (over the west wing's roof: blind)
penbu(D, "namgyal penbu", NG, h=2.2, mirrors="s", every=6.0)
WW = mass("west wing", -100.0, -64.0, -8.0, 40.0, 66.0, .08, about="the west wing stepping down the hill")
WIN += WW.windows(rows(WW.y0 + 6.0, 63.0), every=4.0, faces="s", margin=3.0, blank={"s": [(-98.0, -74.0)]}, keep=rhythm(5))
WIN += WW.windows(rows(40.0, 63.0, 3.8), every=4.2, faces="w", margin=3.0, blank={"w": [(13.0, 45.0)]})   # (over the west end's roof: blind)
penbu(D, "west wing penbu", WW, h=1.8, mirrors="s", every=7.0)
TW = mass("thangka wall", -98.0, -74.0, 36.0, 48.0, 58.0, .09,
          about="the tall blank wall low on the west of the south front, where the great thangkas were hung at the festivals")
penbu(D, "thangka wall penbu", TW, h=1.2, mirrors=None, coping=0)
WE = mass("west end", -126.0, -98.0, 14.0, 44.0, 48.0, .08)
WIN += WE.windows(rows(WE.y0 + 5.0, 45.0, 3.8), every=4.2, faces="sw", margin=3.0)
penbu(D, "west end penbu", WE, h=1.4, mirrors=None)
for nm, (cx, cz, r, top) in (("west", (-126.0, 36.0, 8.5, 40.0)), ("east", (236.0, -40.0, 8.5, 34.0))):
    y0 = math.floor(min(gy(cx + (r + 2) * math.cos(a / 8 * math.pi), cz + (r + 2) * math.sin(a / 8 * math.pi)) for a in range(16)) - 1.0)
    out = round(.09 * (top - y0), 2)
    A(f"{nm} bastion", {"type": "prism", "plan": {"sides": 20, "radius": r}, "height": r4(top - y0), "batter": {"out": out}, "at": [[cx, y0, cz, 0]]},
      about="the round BASTIONS at the palace's west and east ends" if nm == "west" else None)
    A(f"{nm} bastion penbu", {"type": "prism", "plan": {"sides": 20, "radius": r4(r + .2)}, "height": 1.4, "at": [[cx, r4(top - 1.0), cz, 0]]})
    SOLID.append((cx - r * .7, cx + r * .7, cz - r * .7, cz + r * .7))
    WIN += [[r4(cx + (r + out * (top - y_) / (top - y0)) * math.sin(a)), r4(y_), r4(cz + (r + out * (top - y_) / (top - y0)) * math.cos(a)), r4(a)]
            for y_ in (top - 6.0, top - 2.8) for a in ((-.9, -.3, .3, .9) if nm == "west" else (-.3, .3, .9, 1.5))]

# ================================================================ EAST WING to the east bastion
EW = mass("east wing", 172.0, 206.0, -58.0, -32.0, 48.0, .08, about="the east wing stepping down along the ridge to the east bastion")
WIN += EW.windows(rows(EW.y0 + 5.0, 45.0, 3.6), every=4.0, faces="sn", margin=3.0)
penbu(D, "east wing penbu", EW, h=1.6, mirrors="s", every=7.0)
EE = mass("east wing end", 206.0, 230.0, -54.0, -34.0, 40.0, .08)
WIN += EE.windows(rows(EE.y0 + 5.0, 37.0, 3.6), every=4.0, faces="s", margin=3.0)
penbu(D, "east wing end penbu", EE, h=1.4, mirrors=None)

# ================================================================ THE LOWER WHITE WALLS on the south slope
# the zigzag's walls (their tops the terraces the legs arrive on), and in the west the walls stepping down below the
# Red Palace's base and the monks' quarters
ZWB = []
for k, (zf, yt) in enumerate(ZW[:-1]):
    zb = ZW[k + 1][0] if k + 1 < len(ZW) else zf - 10.0
    ZWB.append(mass(f"zigzag wall {k + 1}", 40.0, 104.0, zb, zf, yt, .1, walked=True,
                    about="the LOWER WHITE WALLS the zigzag stairways climb along, each leg onto the next wall's top" if k == 0 else None))
    WIN += ZWB[-1].windows([yt - 3.2], every=7.0, faces="s", margin=8.0)
    parapet(D, f"zigzag wall {k + 1} parapet", ZWB[-1], gaps={"s": [(ZX0 - 5.0, ZX0 + 2.0)] if k % 2 == 0 else [(ZX1 - 2.0, ZX1 + 5.0)], "w": [(-99, 99)], "e": [(-99, 99)]})
LOWS = [("lower wall west 1", -64.0, 36.0, 20.0, 30.0, 26.0), ("lower wall west 2", -88.0, 30.0, 30.0, 42.0, 14.0),
        ("lower wall west 3", -126.0, -100.0, 44.0, 52.0, 22.0)]
for nm, x0, x1, z0, z1, top in LOWS:
    tr = top_rect(x0, x1, z0, z1)
    if tr > top - .5: top = math.ceil(tr + .6)
    B_ = mass(nm, x0, x1, z0, z1, top, .1, about="lower white walls stepping down the slope in the west" if nm.endswith("1") else None)
    WIN += B_.windows([top - 3.0], every=6.0, faces="s", margin=5.0)
    parapet(D, nm + " parapet", B_)

# ================================================================ THE STAIRWAYS
def flight_leg(name, a, b, y0, y1, w=LW, landing=1.6, about=None, on=None, rise=RISE, side=None, enclosed=False):
    """one straight flight from a to b (x, z), y0 to y1, on its own masonry down to the rock; a white parapet along its
    downhill side (a prism whose top slopes with the treads)"""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    n = max(2, round((y1 - y0) / rise)); run = (L - landing) / n
    x, z, yaw = flight_foot(a, d, w)
    lo = on if on is not None else min(gy(a[0] + (b[0] - a[0]) * t / 20 + s * w / 2 * -d[1], a[1] + (b[1] - a[1]) * t / 20 + s * w / 2 * d[0]) for t in range(21) for s in (-1, 1))
    for t in range(21):
        px, pz = a[0] + (b[0] - a[0]) * t / 20, a[1] + (b[1] - a[1]) * t / 20
        ty = y0 + (y1 - y0) * min(1.0, t / 20 * L / max(.1, L - landing))
        if on is None and gy(px, pz) > ty - .15: print(f"  !! {name}: the rock ({gy(px, pz):.2f}) over its treads ({ty:.2f}) at {px:.0f},{pz:.0f}")
    A(name, {"type": "flight", "steps": n, "run": r4(run), "top": r4(y1 - y0), "width": w, "landing": r4(landing) if landing else 0, "railing": False,
             "ground": r4(min(0.0, lo - (.6 if on is None else 0.0) - y0)), "at": [[r4(x), r4(y0), r4(z), r4(yaw)]]}, about)
    if enclosed: return                                        # (in a stair house's walls: no parapet of its own)
    # the parapet on the side away from the hill (south for the legs along x; the outer side for the rest)
    nx, nz = -d[1], d[0]                                       # (left of the way up)
    if nz < 0 or (abs(nz) < .2 and nx < 0): nx, nz = -nx, -nz
    if side: nx, nz = side                                     # (a roof stair's parapet on the side away from the fronts)
    t_ = .45; e0 = (a[0] + nx * (w / 2 + t_ / 2), a[1] + nz * (w / 2 + t_ / 2)); e1 = (b[0] + nx * (w / 2 + t_ / 2), b[1] + nz * (w / 2 + t_ / 2))
    pl = [[e0[0] - nx * t_ / 2 - e0[0], e0[1] - nz * t_ / 2 - e0[1]], [e1[0] - nx * t_ / 2 - e0[0], e1[1] - nz * t_ / 2 - e0[1]],
          [e1[0] + nx * t_ / 2 - e0[0], e1[1] + nz * t_ / 2 - e0[1]], [e0[0] + nx * t_ / 2 - e0[0], e0[1] + nz * t_ / 2 - e0[1]]]
    s = (y1 - y0) / (L - landing) if L > landing else 0.0
    plo = on if on is not None else min(gy(e0[0] + (e1[0] - e0[0]) * t / 20, e0[1] + (e1[1] - e0[1]) * t / 20) for t in range(21)) - .6
    A(name + " parapet", {"type": "prism", "plan": {"points": [[r4(u), r4(v)] for u, v in pl]}, "height": r4(y0 + 1.0 - plo), "slope": [r4(s * d[0]), r4(s * d[1])],
                          "at": [[r4(e0[0]), r4(plo), r4(e0[1]), 0]]})
    # (its coping: a dark rounded bar along its sloping top -- a loft along the axis the leg runs most along)
    ya, yb = y0 + 1.0 + .1, y0 + 1.0 + .1 + s * (L - landing)
    ends = [(e0[0], e0[1], ya), (e0[0] + d[0] * (L - landing), e0[1] + d[1] * (L - landing), yb), (e1[0], e1[1], yb)]
    ax = "x" if abs(d[0]) >= abs(d[1]) else "z"
    secs = [{"s": r4(px if ax == "x" else pz), "u": r4(pz if ax == "x" else px), "v": r4(py), "a": .3, "b": .14, "n": 6} for px, pz, py in ends]
    secs = [q for q in sorted(secs, key=lambda q: q["s"])]
    secs = [q for i, q in enumerate(secs) if i == 0 or q["s"] > secs[i - 1]["s"] + .05]
    A(name + " parapet coping", {"type": "loft", "axis": ax, "sides": 8, "at": [[0, 0, 0, 0]], "sections": secs})
    return x, z, yaw


def pier(name, x0, x1, z0, z1, top, about=None):
    lo = foot_rect(x0, x1, z0, z1) + .4
    A(name, {"type": "box", "width": r4(x1 - x0), "length": r4(z1 - z0), "height": r4(top - lo), "at": [[r4((x0 + x1) / 2), r4(lo), r4((z0 + z1) / 2), 0]]}, about)


# the zigzag: four legs, each onto a landing (a pier) at its head from which the next wall's top is stepped onto
for k, (xa, xb, z, y0, y1) in enumerate(LEGS):
    flight_leg(f"zigzag stair {k + 1}", (xa, z), (xb, z), y0, y1,
               about="the ZIGZAG STAIRWAYS: four long legs climbing back and forth along the great white walls of the south front" if k == 0 else None)
    zt = ZW[k][0]
    xe = xb + (-2.0 if xb < xa else 2.0)
    pier(f"zigzag landing {k + 1}", min(xb, xe) - 1.6, max(xb, xe) + 1.6, zt - 2.0, z + LW / 2, y1)
# (the feet: a pad before each lowest flight, the rock under it cut away)
for nm, (px, pz), (dx, dz), y0 in (("zigzag stair foot", (LEGS[0][0], LEGS[0][2]), (1.0, 0.0), LEGS[0][3]), ("east stair foot", EAST[0][0], (0.0, 1.0), EAST[0][2])):
    cx, cz = px + dx * 1.5, pz + dz * 1.5; hx, hz = (1.5, LW / 2 + .3) if dx else (LW / 2 + .3, 1.5)
    pier(nm, cx - hx, cx + hx, cz - hz, cz + hz, y0)
# the east stairway
for k, (a, b, y0, y1) in enumerate(EAST):
    flight_leg(f"east stair {k + 1}", a, b, y0, y1, about="the EAST STAIRWAY up the hill to the Deyang Shar's east gate" if k == 0 else None)
pier("east stair landing 1", 177.0, 187.0, 4.0, 18.0, 17.0)
pier("east stair landing 2", 213.0, 219.0, -4.0, 10.0, 30.0)
pier("east stair landing 3", 172.0, 182.0, -34.0, -24.0, 44.0)
# over the roofs: the White Palace's roof (86) onto the yellow building's (92), that onto the Red Palace's terrace (100), and
# up onto its top storey (105.5) among the gilt roofs
# (at the back, out of sight of the south and east fronts: second round)
def stair_house(name, x0, x1, zc, y0, y1, w=2.2, about=None, side=None):
    """walls round a roof stair along x (up westward, x1 -> x0), open-topped: a door at its foot (east), its head open
    onto the roof it climbs to (west, against that building's face) -- the stair hidden from the fronts, the house
    reading as a part of the building it stands on. side +1: the door instead in the south wall at the foot's end (the
    east end shut)"""
    H = r4(y1 - y0 + 2.4); W = w + .9; t = .3; jw = (W - 1.8) / 2
    if side:
        zs = zc + (W - t) / 2; dx0 = x1 - t - 1.7                   # (the door: the last 1.7 m of the south wall)
        A(name, {"type": "box", "width": r4(x1 - x0), "length": t, "height": H, "at": [[r4((x0 + x1) / 2), y0, r4(zc - (W - t) / 2), 0]]}, about)
        A(name + " south", {"type": "box", "width": r4(dx0 - x0), "length": t, "height": H, "at": [[r4((x0 + dx0) / 2), y0, r4(zs), 0]]})
        A(name + " end", {"type": "box", "width": t, "length": r4(W), "height": H, "at": [[r4(x1 - t / 2), y0, zc, 0]]})
        A(name + " lintel", {"type": "box", "width": 1.7, "length": t, "height": r4(H - 2.3), "at": [[r4(dx0 + .85), r4(y0 + 2.3), r4(zs), 0]]})
        return
    A(name, {"type": "box", "width": r4(x1 - x0), "length": t, "height": H,
             "at": [[r4((x0 + x1) / 2), y0, r4(zc + s * (W - t) / 2), 0] for s in (-1, 1)]}, about)
    A(name + " end", {"type": "box", "width": t, "length": r4(jw), "height": H,
                      "at": [[r4(x1 - t / 2), y0, r4(zc + s * (W - jw) / 2), 0] for s in (-1, 1)]})
    A(name + " lintel", {"type": "box", "width": t, "length": 1.8, "height": r4(H - 2.3), "at": [[r4(x1 - t / 2), r4(y0 + 2.3), zc, 0]]})


stair_house("roof stair 1 house", 45.0, 59.0, -40.0, 86.0, 92.0, about="the stair houses: the roof stairs in walls of their own, out of sight of the fronts")
flight_leg("roof stair 1", (58.0, -40.0), (46.6, -40.0), 86.0, 92.0, w=2.2, on=86.0, enclosed=True)
A("roof stair 1 head", {"type": "box", "width": 3.0, "length": 3.0, "height": 6.0, "at": [[45.8, 86.0, -40.0, 0]], "walked": True})
stair_house("yellow building stair house", 30.6, 45.3, -53.6, 92.0, 100.0, side=1)
# (its top as the yellow building's: the dark band, a coping -- one with the building, not a tower stood on it)
penbu(D, "yellow building stair house penbu", Block(30.6, 45.3, -53.6 - 1.55, -53.6 + 1.55, 92.0, 11.4, 0.0), h=1.0, parapet=.25, t=.3, coping=.15,
      mirrors=None, inner=.3)                         # (on the walls' heads: over the way out west, 2.4 m clear)
flight_leg("roof stair 2", (43.3, -53.6), (32.45, -53.6), 92.0, 100.0, w=2.2, on=92.0, rise=.216, landing=1.3, enclosed=True)
A("roof stair 2 head", {"type": "box", "width": 4.0, "length": 3.0, "height": 8.0, "at": [[31.2, 92.0, -53.6, 0]], "walked": True})
flight_leg("roof stair 3", (-34.0, -20.0), (-34.0, -30.28), 100.0, 105.5, w=2.0, on=100.0)
A("roof stair 3 head", {"type": "box", "width": 5.6, "length": 3.2, "height": 5.5, "at": [[-32.2, 100.0, -31.9, 0]], "walked": True})

# ================================================================ THE TOPS: gilt roofs, banners
GR = [(-15.0, 105.5, -40.0, 14.0, 12.0, 2), (8.0, 105.5, -42.0, 11.0, 10.0, 1), (-21.0, 105.5, -24.0, 8.0, 8.0, 1), (11.0, 105.5, -24.0, 8.0, 8.0, 1),
      (-26.0, 100.0, -10.5, 7.0, 6.5, 1), (16.0, 100.0, -10.5, 7.0, 6.5, 1), (-34.0, 100.0, -52.0, 6.0, 8.0, 1)]
golden_roof(D, "gilt roof", GR, drop=.3, about="the GILT ROOFS (gyaphib) over the chapels of the Dalai Lamas' stupa tombs, Chinese-style, on the Red Palace's top")
G_ = [(x, RP.top + .85, z) for x in (pR[0] + .4, pR[1] - .4) for z in (pR[2] + .4, pR[3] - .4)] + \
     [(x, RT.top + .85, z) for x in (RT.x0 + .3, RT.x1 - .3) for z in (RT.z0 + .3, RT.z1 - .3)] + \
     [(x, WP.top + .85, z) for x in (pW[0] + .4, pW[1] - .4) for z in (pW[2] + .4, pW[3] - .4)] + \
     [(x, YB.top + .85, YB.z1 + .3) for x in (YB.x0 + .3, YB.x1 - .3)] + [(x, NG.top + .85, NG.z1 + .5) for x in (NG.x0 + .3, NG.x1 - .3)]
gyaltsen(D, "gyaltsen", G_)

# ================================================================ THE SHOL: its walls, gates, towers and houses (OSM)
def ring_of(f):
    P = [tuple(p) for p in f.outer]
    return P


DOORS = []
HOUSES = []                                      # (their outlines: the Shol's wall runs into them, not through)


def poly_mass(name, P, h, lean=.3, about=None, rows_=None, door=True):
    lo = math.floor(min(gy(x, z) for x, z in P) - .6); hi = max(gy(x, z) for x, z in P)
    top = hi + h
    A(name, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": r4(top - lo), "batter": {"out": lean}, "at": [[0, r4(lo), 0, 0]]}, about)
    HOUSES.append(P)
    # the band and parapet round its top (penbu)
    cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    sc = 1 + .5 / max(6.0, max(math.hypot(x - cx, z - cz) for x, z in P))
    A(name + " penbu", {"type": "prism", "plan": {"points": [[r4(cx + (x - cx) * sc), r4(cz + (z - cz) * sc)] for x, z in P]}, "height": 1.3,
                        "batter": {"out": .12}, "at": [[0, r4(top - .9), 0, 0]]})
    # windows on its south-facing sides, a door in the longest
    n = len(P); area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    best = back = None                                # (the street side's door, and one on the court behind)
    for i in range(n):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % n]
        L = math.hypot(x1 - x0, z1 - z0)
        nx, nz = (z1 - z0) / L, -(x1 - x0) / L
        if area > 0: nx, nz = -nx, -nz
        if nz > .5 and L > 4 and (best is None or L > best[0]): best = (L, (x0 + x1) / 2, (z0 + z1) / 2, nx, nz)
        if nz < -.5 and L > 6 and (back is None or L > back[0]): back = (L, (x0 + x1) / 2 + (x1 - x0) * .2, (z0 + z1) / 2 + (z1 - z0) * .2, nx, nz)
    for b_ in ((best, back) if door else ()):
        if not b_: continue
        L, mx, mz, nx, nz = b_; g = gy(mx, mz)
        o = lean * (top - g - 1.2) / (top - lo) + .1
        DOORS.append([r4(mx + nx * o), r4(g), r4(mz + nz * o), r4(math.atan2(nx, nz))])
    for i in range(n):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % n]
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 6: continue
        nx, nz = (z1 - z0) / L, -(x1 - x0) / L
        if area > 0: nx, nz = -nx, -nz
        court = door and nz < .6 and L >= 10                      # (the other sides, on the courts and lanes: one row, wider apart)
        if nz < .6 and not court: continue
        yaw = math.atan2(nx, nz); sp = 8.0 if court else 3.6; m = int((L - 3.0) / sp)
        for j in range(m):
            t = (1.5 + sp * (j + .5)) / L
            for y in ((top - 2.6,) if court else (rows_ or (lo + (top - lo) - 5.6, lo + (top - lo) - 2.6))):
                if y < gy(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) + 1.0: continue
                WIN.append([r4(x0 + (x1 - x0) * t + nx * lean * (top - y) / (top - lo)), r4(y), r4(z0 + (z1 - z0) * t + nz * lean * (top - y) / (top - lo)), r4(yaw)])
    return top


SHOL = {176772033: 9.5, 1046687454: 10.5, 176772032: 10.5, 176772021: 9.0, 1046687460: 9.0, 1046687459: 7.5, 176772019: 8.0, 1046687461: 7.5,
        176772034: 9.0, 176772031: 8.0, 1046687458: 9.0, 2362564: 8.0, 176772029: 7.5, 176772028: 7.5, 1046687463: 7.5, 2362563: 7.5,
        176772024: 9.0, 127607794: 12.0, 127607795: 12.0, 176772030: 11.0, 176772027: 10.0}
first = True
for f in S.find():
    if f.id not in SHOL: continue
    P = ring_of(f)
    nm = {127607796: "shol gate", 127607794: "shol southwest tower", 127607795: "shol southeast tower", 176772030: "shol east gate",
          176772027: "shol west gate", 1046687454: "shol printing house"}.get(f.id, f"shol house {f.id}")
    poly_mass(nm, P, SHOL[f.id], door=f.id not in (127607794, 127607795), about=("the SHOL's houses below the palace: the printing house, the offices, the prison, the mint -- "
                                       "whitewashed, flat-roofed, the dark band under their parapets (OSM outlines)") if first else None)
    first = False
A("shol doors", {"type": "box", "width": 1.6, "length": .4, "height": 2.5, "at": DOORS}, about="the houses' doors on the street side, dark")
# THE SHOL GATE (OSM's outline, way 127607796): a gatehouse of three storeys, two towers and the storeys over a passage
# that runs through it from the plain into the Shol
GYW = math.atan2(3.0, 17.0); GU, GV = (math.cos(GYW), -math.sin(GYW)), (math.sin(GYW), math.cos(GYW)); GC = (104.3, 209.0)
gpt = lambda u, v: (GC[0] + GU[0] * u + GV[0] * v, GC[1] + GU[1] * u + GV[1] * v)
g0 = math.floor(min(gy(*gpt(u, v)) for u in (-18, 0, 18) for v in (-10, 10)) - .6); GT = 13.0
for k, (u0, u1) in enumerate(((-18.0, -2.6), (2.6, 18.0))):
    c = gpt((u0 + u1) / 2, 0.0)
    A(f"shol gate {'west' if k == 0 else 'east'}", {"type": "prism", "plan": {"rect": [r4(u1 - u0), 20.0]}, "height": r4(GT - g0), "batter": {"out": .6},
                                                  "at": [[r4(c[0]), r4(g0), r4(c[1]), r4(GYW)]]},
      about="the SHOL GATE: a gatehouse of three storeys over the passage into the village" if k == 0 else None)
c = gpt(0.0, 0.0)
A("shol gate passage roof", {"type": "box", "width": 6.2, "length": 20.0, "height": r4(GT - 6.5), "at": [[r4(c[0]), 6.5, r4(c[1]), r4(GYW)]]})
A("shol gate penbu", {"type": "box", "width": 37.4, "length": 21.4, "height": 1.8, "at": [[r4(c[0]), r4(GT - 1.2), r4(c[1]), r4(GYW)]]})
for v in (10.0, -10.0):
    for u in [a for a in range(-16, 17, 4) if abs(a) > 4]:
        for y in (8.0, 10.8):
            o = .6 * (GT - y) / (GT - g0)
            q = gpt(u, (v + o) if v > 0 else (v - o))
            WIN.append([r4(q[0]), y, r4(q[1]), r4(GYW if v > 0 else GYW + math.pi)])
# the walls (OSM barrier=city_wall): battered, stepping up the slope where they climb to the palace's ends
WALLS = [[(-44, 230), (87, 211)], [(121, 206), (241, 187), (245, 186)], [(-58, 222), (-65, 182)], [(-70, 161), (-74, 147), (-80, 125), (-88, 92), (-91, 81), (-90, 50)],
         [(262, 174), (251, 110)], [(246, 87), (236, 31), (232, 11), (233, -27)]]
WT, WH = 4.0, 7.0


def inside(P, q, grow=0.0):
    """q in polygon P, or within `grow` of its sides"""
    c = False; n = len(P)
    for i in range(n):
        (ax, az), (bx, bz) = P[i], P[(i + 1) % n]
        if (az > q[1]) != (bz > q[1]) and q[0] < ax + (q[1] - az) * (bx - ax) / (bz - az): c = not c
        L2 = (bx - ax) ** 2 + (bz - az) ** 2 or 1e-9
        t = max(0.0, min(1.0, ((q[0] - ax) * (bx - ax) + (q[1] - az) * (bz - az)) / L2))
        if math.hypot(q[0] - ax - t * (bx - ax), q[1] - az - t * (bz - az)) < grow: return True
    return c
wparts = []
for wl in WALLS:
    for a, b in zip(wl, wl[1:]):
        L = math.dist(a, b); n = max(1, math.ceil(L / 12.0))
        for i in range(n):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
            ux, uz = (q[0] - p[0]) / (L / n), (q[1] - p[1]) / (L / n); nx, nz = -uz * WT / 2, ux * WT / 2
            p2 = p; q2 = (q[0] + ux * .9, q[1] + uz * .9)              # (a little past its end: no crack at a bend)
            pts = [(p2[0] + nx, p2[1] + nz), (q2[0] + nx, q2[1] + nz), (q2[0] - nx, q2[1] - nz), (p2[0] - nx, p2[1] - nz)]
            if any(inside(H, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 1.5) for H in HOUSES): continue
            lo = math.floor(min(gy(x, z) for x, z in pts) - .8); hi = max(gy(p[0] + (q[0] - p[0]) * t / 6, p[1] + (q[1] - p[1]) * t / 6) for t in range(7))
            wparts.append((pts, lo, hi + WH))
for k, (pts, lo, top) in enumerate(wparts):
    A(f"shol wall {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in pts]}, "height": r4(top - lo), "batter": {"out": .5}, "at": [[0, r4(lo), 0, 0]]},
      about="the SHOL's WALL (OSM): round the village on the plain, climbing the slope to the palace's west and east ends" if k == 0 else None)

# ================================================================ THE WINDOWS, THE GROUND
windows(D, "windows", WIN, lintel=False)
windows(D, "main windows", WINL, about="the windows of the palaces' fronts, each under its lintel")
# the ground: the rock's grid less what lies under the masses (never seen) and the plain (the world's own ground)
def under(x, z):
    return any(x0 + CELL <= x <= x1 - CELL and z0 + CELL <= z <= z1 - CELL for x0, x1, z0, z1 in SOLID)
rowsH = []
for j in range(G.nz):
    r = []
    for i in range(G.nx):
        x, z = GX0 + i * CELL, GZ0 + j * CELL
        h = G.H[j][i]
        land = lambda jj, ii: 0 <= jj < G.nz and 0 <= ii < G.nx and G.H[jj][ii] >= .05
        if under(x, z): r.append("-")
        elif h >= .05: r.append(str(round(h * 10)))
        elif any(land(j + a, i + b) for a in (-1, 0, 1) for b in (-1, 0, 1)): r.append("-3")
        else: r.append("-")
    rowsH.append(" ".join(r))
# (the rim's cells with three corners: drawn as half cells, the outline chamfered, not a staircase)
NODE = [row.split(" ") for row in rowsH]
TRIS = []
for j in range(G.nz - 1):
    for i in range(G.nx - 1):
        c = [NODE[j][i], NODE[j][i + 1], NODE[j + 1][i + 1], NODE[j + 1][i]]
        miss = [k for k in range(4) if c[k] == "-"]
        if len(miss) == 1 and not under(GX0 + (i + (miss[0] in (1, 2))) * CELL, GZ0 + (j + (miss[0] in (2, 3))) * CELL): TRIS.append([i, j, miss[0]])
A("marpo ri", {"type": "terrain", "origin": [GX0, GZ0], "cell": CELL, "scale": .1, "base": 0, "bottom": False, "heights": rowsH, "tris": TRIS},
  about="the MARPO RI, the Red Hill: the DEM's bare slopes north and at the ends, the rock under the palace made to carry it, cut where the stairways climb")
D.first(["red palace north plinth", "red palace north base", "red palace base"])     # (the Red Palace stands on them)
D.first(["marpo ri"])

ABOUT = ("THE POTALA PALACE, Lhasa (1645-94; x east, z south): on the MARPO RI the crimson RED PALACE in the middle, highest (its "
         "parapet 100 m over the Shol, the gilt Chinese-style roofs of the Dalai Lamas' tomb chapels on its top to ~114 m), over its white "
         "base; the yellow building on its east; the whitewashed WHITE PALACE east, its terrace and the DEYANG SHAR court on its east "
         "halfway up the hill, the east wing to the round east bastion; west the monks' quarters, the west wing stepping down to the round "
         "west bastion, the tall blank thangka wall -- every wall battered, rows of small windows in black trapezoid frames, the dark PENBU "
         "band with gilt mirrors under every parapet, gilt victory banners on the corners. The ZIGZAG STAIRWAYS climb the great white "
         "walls of the south front to the terrace and the court; the east stairway to the court's east gate; stairs on to the White "
         "Palace's and the Red Palace's roofs. At the foot the walled SHOL with its gate, corner towers and houses. "
         f"Plan and the Shol {ATTRIBUTION} (OpenStreetMap contributors); {DEM_CREDIT}. (code/tools/archgen/potala.py, code/tools/archgen/tibetan.py)")
D.write("assets/architecture/potala.json", name="Potala Palace", about=ABOUT, params={"detail": 4}, era="1694-today", region="Tibet",
        railing={"type": "stone", "height": 1.0})

P_ = D.parts
PEN = [n for n in P_ if n.endswith(("penbu", "penbu parapet")) or (" penbu parapet " in n)]
COP = [n for n in P_ if " coping" in n and "stair" not in n]
SCOP = [n for n in P_ if n.endswith("parapet coping") and "stair" in n]
RED = [n for n in P_ if n.startswith(("red palace", "gilt roof halls", "gilt roof upper halls")) and "penbu" not in n and "base" not in n and "plinth" not in n and "curtains" not in n
       and "stair" not in n]
YEL = [n for n in P_ if n.startswith("yellow building") and "penbu" not in n]
GOLD = [n for n in P_ if n.startswith("gilt roof") and not n.startswith(("gilt roof halls", "gilt roof upper halls", "gilt roof brackets"))] + \
       [n for n in P_ if n.startswith("gyaltsen") or n.endswith("mirrors")]
rules = [
    {"parts": ["windows", "main windows", "shol doors", "white palace porch curtain"], "color": "#1f1a18", "_about": "the black window frames"},
    {"parts": ["main windows lintels"], "color": "#4a2018", "_about": "the lintels over the windows, dark red"},
    {"parts": ["red palace curtains", "white palace sunlight gallery"], "color": "#3b2b24", "_about": "the yak-hair curtains"},
    {"parts": SCOP, "pattern": "materials/paint", "palette": "penbe", "_about": "the stairways' parapets' dark copings"},
    {"parts": PEN, "surface": "wall", "pattern": "materials/paint", "palette": "penbe", "_about": "the penbu: tamarisk twigs, dark red-brown (the roofs inside them: the floor rule)"},
    {"parts": GOLD, "pattern": "roofs/gold leaf", "palette": "gold", "_about": "the gilt roofs, banners, mirrors"},
    {"parts": [n for n in P_ if n.startswith("gilt roof brackets")] + ["white palace porch columns", "white palace porch hall columns", "white palace sunlight gallery trim"], "color": "#7a2a1e"},
    {"parts": ["marpo ri"], "surface": "wall", "pattern": "stone/rock face", "palette": "marpori-rock-cut", "_about": "the rock's steep and cut faces, darker"},
    {"parts": ["marpo ri"], "pattern": "stone/rock face", "palette": "marpori-rock", "_about": "the hill's rock, red-brown grey"},
    {"parts": YEL, "pattern": "stone/plaster", "palette": "plaster-ochre", "_about": "the yellow building"},
    {"parts": RED, "surface": "wall", "pattern": "stone/plaster", "palette": "potala-red", "_about": "the Red Palace's crimson"},
    {"parts": RED, "pattern": "stone/plaster", "palette": "plaster-white"},
    {"parts": COP, "pattern": "stone/plaster", "palette": "plaster-white"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey", "_about": "the roofs and terraces: beaten arga earth, grey"},
    {"pattern": "stone/plaster", "palette": "plaster-white", "_about": "the whitewash"}]
write_json("assets/finishes/potala.json", {"name": "Potala Palace", "building": "architecture/potala",
           "_about": "The Potala (written by code/tools/archgen/potala.py): whitewashed walls, the Red Palace crimson, the yellow building ochre, dark penbu bands, black window frames, gilt roofs, the hill's grey-brown rock.",
           "stone": {"color": "#f3eee2", "accent": "#e4ddcd", "pat": "plaster"}, "rules": rules})
index_add(("Architecture", "architecture/potala"), ("Finishes", "finishes/potala"))
print(f"windows {len(WIN)} + {len(WINL)} with lintels")
import interiors; interiors.apply("potala")   # the chapel hall in the top storey (interiors.py)
