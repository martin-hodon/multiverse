# THE ELBPHILHARMONIE in Hamburg (Herzog & de Meuron, 2003-2016, opened 11 January 2017) on the Kaispeicher A (Werner Kallmorgen, 1963-66).
#
# DRAWN (Herzog & de Meuron: section E-E 1:50 of 2010, plan of level 17, plan of level 16 in Nagata Acoustics' sheet; HamburgMusik's plan of the ground
#   floor and the Plaza, 2019, and its seating plan): the axes of 4.30 m, every storey's height, the hall's walls and rows, the reflector, the roof's peaks.
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (tools/archgen/osm/elbphilharmonie.json): outline, quay, bridge, square, neighbours,
#   the lines of the escalators.  PUBLISHED: 110 m at the western tip, the Plaza at 37 m, the Tube 82 m long for 21 m of height, 23 degrees at its foot
#   and 11 at its head, 1,100 panes, 2,100 and 550 seats, organ 15 x 15 m with 4,765 pipes, the hall 25 m high.
# ESTIMATED from photographs: the peaks on the south side, the arches of the Plaza, the pattern of the facade's openings, the cranes, the recital hall's plan.
# SIMPLIFIED: the terraces' heights are drawn together into five doors' levels (51.4, 56.4, 62.0, 64.8, 67.2); the foyers' stairs are two dog-legs in the
#   places of the two winding cascades; flats, hotel rooms, car park, back stage are closed shells.
# FRAME: metres, +x along the north front (it looks 4.4 degrees west of north), +z to the river, y = height above sea level (NN); the street lies at 8.54.
#     python3 tools/archgen/elbphilharmonie.py
import json, math, os, re as rx, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, write_json, index_add, plant, ROOT
from osmplan import ATTRIBUTION
from meshkit import Mesh, Solid, r3
from elbphilharmonie_kit import Region, Skin, Terrace, clip, grid, halves, offset, part_line, rounded, at_s, lengths, seg_d

NAME = "elbphilharmonie"; D = Doc(); A = D.add
PI, sin, cos, hyp = math.pi, math.sin, math.cos, math.hypot
pt3 = lambda P: [[r3(c) for c in p] for p in P]
rnd = lambda a, b=0: (sin(a * 127.1 + b * 311.7) * 43758.5453) % 1
LOOK = {}                                              # finish -> the parts that take it


def put(look, name, part, about=None): LOOK.setdefault(look, []).append(A(name, part, about)); return name


box = lambda w, l, h, at, **kw: {"type": "box", "width": r3(w), "length": r3(l), "height": r3(h), "at": pt3(at), **kw}
bars = lambda w, paths, h=None, **kw: {"type": "bars", "w": w, "h": h or w, "paths": [pt3(p) for p in paths], **kw}
slab = lambda R, y0, y1, **kw: Skin().flat(R, y1).flat(R, y0, -1).sides(R, y0, y1).part(**kw)
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
disc = lambda x, z, r, n=32: [(x + r * cos(2 * PI * i / n), z + r * sin(2 * PI * i / n)) for i in range(n)]
yawd = lambda dx, dz: math.atan2(-dz, dx)               # local +x along (dx, dz)
item = lambda name, path, pts, about=None: A(name, {"type": "item", "item": "items/modern/" + path, "at": pt3(pts)}, about)
DOORS = []


def wall(look, name, a, b, y0, y1, t=.3, holes=(), about=None, side=0, **kw):
    """a wall a -> b (`side` 0 on its line, 1 to its right, -1 to its left) with rectangular holes (from, to, foot, head) measured from a"""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); S = Solid(); z0 = {0: -t / 2, 1: 0, -1: -t}[side]
    S.add(0, L, z0, z0 + t, y0, y1)
    for u, v, p, q in holes: S.cut(u, v, z0 - .01, z0 + t + .01, p, q)
    return put(look, name, S.part(at=pt3([(a[0], 0, a[1], yawd(*d))]), **kw), about)


def door(a, b, s, y, w=1.8, h=2.4):
    """a doorway s along a wall: its hole; its mark is set"""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); DOORS.append((a[0] + d[0] * s, y, a[1] + d[1] * s, yawd(*d), w, h, "flush" if h == 2.12 else None)); return (s - w / 2, s + w / 2, y, y + h)


def rail(name, paths, about=None, h=1.05, look="steel"):
    """slim dark railings along lines (x, y, z) at the floor"""
    up = lambda p, dy: (p[0], p[1] + dy, p[2]); B = [[up(p, dy) for p in q] for q in paths for dy in (h, h * .72, h * .42)]
    for q in paths:
        for a, b in zip(q, q[1:]):
            n = max(1, round(math.dist(a, b) / 1.5)); B += [[up(m, 0), up(m, h)] for i in range(n + 1) for m in [tuple(u + (v - u) * i / n for u, v in zip(a, b))]]
    put(look, name, bars(.045, B), about)


def flight(L, R, y0, y1, n, under=.28, **kw):
    """n risers from y0 up to y1 between the lines L and R of n + 1 points each (foot first); its landing's edge at the last"""
    S, r = Skin(), (y1 - y0) / n
    for i in range(n):
        a, b, c, d = L[i], R[i], R[i + 1], L[i + 1]; y = y0 + r * (i + 1); f = (a[0] - d[0], 0, a[1] - d[1])
        S.face([(p[0], y, p[1]) for p in (a, b, c, d)], (0, 1, 0)).face([(a[0], y - r, a[1]), (b[0], y - r, b[1]), (b[0], y, b[1]), (a[0], y, a[1])], f)
        lo = lambda k: max(y0, y0 + r * k - under)
        for p, q, o in ((a, d, (a[0] - b[0], 0, a[1] - b[1])), (b, c, (b[0] - a[0], 0, b[1] - a[1]))): S.face([(p[0], lo(i), p[1]), (q[0], lo(i + 1), q[1]), (q[0], y, q[1]), (p[0], y, p[1])], o)
        S.face([(a[0], lo(i), a[1]), (b[0], lo(i), b[1]), (c[0], lo(i + 1), c[1]), (d[0], lo(i + 1), d[1])], (0, -1, 0))
    a, b = L[-1], R[-1]; e = max(y0, y1 - under); S.face([(a[0], e, a[1]), (b[0], e, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (a[0] - L[-2][0], 0, a[1] - L[-2][1]))
    return S.part(walked=True, **kw)


line = lambda a, b, n: [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]

def inset(P, d): n = len(P); return [offset([P[i - 1], P[i], P[(i + 1) % n]], d)[1] for i in range(n)]


SPOT = []                                               # the ceilings' small round lights: (x, y, z)
def spots(y, x0, z0, x1, z1, n, seed=0, ok=lambda x, z: True):
    """n lights strewn in loose clusters under a ceiling"""
    C = [(x0 + (x1 - x0) * rnd(seed + 3, k), z0 + (z1 - z0) * rnd(seed + 5, k + 9)) for k in range(max(1, n // 7))]
    for i in range(n):
        c = C[i % len(C)]; a, q = 2.4 * i + seed, .35 + .33 * math.sqrt(i // len(C)) * (1 + rnd(i, seed)); x, z = c[0] + q * cos(a) * 1.3, c[1] + q * sin(a)
        if x0 + .2 < x < x1 - .2 and z0 + .2 < z < z1 - .2 and ok(x, z): SPOT.append((x, (y(x, z) if callable(y) else y) - .015, z))


COVE = Skin()
def cove(P, y, q=.7, closed=False):
    """a room's walls swept into its ceiling: a quarter round of radius q along the line P, the room on its right"""
    P = P + P[:1] if closed else P; O = (lambda d: (lambda I: I + I[:1])(inset(P[:-1], d))) if closed else (lambda d: offset(P, d)); T = [i / 4 * PI / 2 for i in range(5)]
    R = [[(x, y - q * (1 - sin(t)), z) for x, z in O(q * (1 - cos(t)) + .01)] for t in T]; C = O(q * 2)
    for a, b in zip(R, R[1:]):
        for i in range(len(P) - 1): COVE.face([a[i], a[i + 1], b[i + 1], b[i]], ((C[i][0] + C[i + 1][0] - P[i][0] - P[i + 1][0]), -1.2 * q, (C[i][1] + C[i + 1][1] - P[i][1] - P[i + 1][1])))


GLYPH = {"A": "010/101/111/101/101", "B": "110/101/110/101/110", "D": "110/101/101/101/110", "E": "111/100/110/100/111", "F": "111/100/110/100/100", "G": "0111/1000/1011/1001/0111", "H": "101/101/111/101/101", "I": "1/1/1/1/1", "K": "101/101/110/101/101", "L": "100/100/100/100/111", "M": "10001/11011/10101/10001/10001", "N": "1001/1101/1011/1001/1001", "O": "0110/1001/1001/1001/0110", "P": "110/101/110/100/100", "R": "110/101/110/101/101", "S": "0111/1000/0110/0001/1110", "T": "111/010/010/010/010", "U": "1001/1001/1001/1001/0110", "W": "10001/10001/10101/11011/10001", "Z": "1111/0001/0110/1000/1111", "0": "0110/1001/1001/1001/0110", "1": "01/11/01/01/01", "2": "1110/0001/0110/1000/1111", "3": "1110/0001/0110/0001/1110", "5": "1111/1000/1110/0001/1110", "6": "0110/1000/1110/1001/0110", "7": "1111/0001/0010/0100/0100", " ": "00/00/00/00/00", "-": "00/00/11/00/00", ">": "100/010/001/010/100"}
SIGNS = {}
def sign(text, x, y, z, yaw, h=.42, look="ink"):
    """lettering painted on a wall: its middle's foot at (x, y, z), read from local +z"""
    c = h / 5; Q, u = [], 0
    for ch in text:
        G = GLYPH[ch].split("/")
        for j, row in enumerate(G):
            for g in rx.finditer("1+", row): Q.append((u + g.start() * c, h - (j + 1) * c, u + g.end() * c, h - j * c))
        u += (len(G[0]) + .9) * c
    S = SIGNS.setdefault((look, y // 6, x // 12), Skin()); w = lambda a, b: (x + (a - u / 2) * cos(yaw), y + b, z - (a - u / 2) * sin(yaw))
    for a, b, a1, b1 in Q: S.face([w(a, b), w(a1, b), w(a1, b1), w(a, b1)], (sin(yaw), 0, cos(yaw)))


PANEL = {}
def poster(x, y, z, yaw, look, w=1.1, h=1.6, text=None):
    """a poster: a coloured sheet, a disc or two and a paper band with its word"""
    PANEL.setdefault(look, []).append((x, y, z, yaw, w, h)); k = int(look[-1]); q = lambda a, b, o: (x + a * cos(yaw) + o * sin(yaw), y + b, z - a * sin(yaw) + o * cos(yaw)); n = (sin(yaw), 0, cos(yaw)); S = lambda l: SIGNS.setdefault((l, y // 6, x // 12), Skin())
    S("paper").face([q(-.55, 0, .045), q(.55, 0, .045), q(.55, .4, .045), q(-.55, .4, .045)], n)
    for l, a, b, r_, o in (("paper", -.12 + .1 * k, 1.05, .34, .045), (("amber", "ink", "brass", "poster0")[k], .08 + .05 * k, .9, .22, .05)): S(l).face([q(a + r_ * cos(PI * i / 5), b + r_ * sin(PI * i / 5), o) for i in range(10)], n)
    sign(text, *q(0, .13, .05), yaw, .15)


# ================================================================ THE NUMBERS
XW, XE, ZN = -53.75, 53.75, -30.0; T30 = math.tan(math.radians(29.85))
zs = lambda x: -8.95 + (x - XW) * T30                   # the south front's line
NW, NE, SE, SW = (XW, ZN), (XE, ZN), (XE, zs(XE)), (XW, zs(XW)); TRAP = [NW, NE, SE, SW]
def inner(d): c = d / cos(math.radians(29.85)); return [(XW + d, ZN + d), (XE - d, ZN + d), (XE - d, zs(XE - d) - c), (XW + d, zs(XW + d) - c)]
Y0, YV, YP = 8.54, 30.18, 37.26                         # the street, the panorama window's landing, the Plaza
F10, F12, F13, F15, F16, F17 = 44.71, 51.41, 56.43, 62.01, 64.81, 67.24
YG, SH = 41.36, 3.35                                    # the glass body's foot, a storey

# ================================================================ THE SITE
QS = [(-87.2, -13.7), (57.0, 70.2)]                     # the southern quay's edge
QUAY = [(-88, -29.6), (132, -30.4), (132, 84), (115.7, 87.4), (85.3, 87.4), (74.2, 80.6), (57, 70.2), (-87.2, -13.7)]
UP = Region([(-88, -29.6), (76, -30.2), (76, 13), (66, 38), (57, 66.2), (57, 70.2), (-87.2, -13.7)], [(76, -30.2), (132, -30.4), (132, 13), (76, 13)])
put("water", "harbour", box(240, 206, 1.0, [(12, -1.5, -15, 0)]), "the Norderelbe to the south, the Sandtorhafen to the north")
put("quay", "quay", slab(Region(QUAY), -1.5, 5.14, walked=True), "the point of the Grasbrook: its quay walls and the lower promenade")
put("paving", "upper quay", slab(UP, 5.14, Y0, walked=True), "the quay round the warehouse, the forecourt and Am Kaiserkai, raised above the floods")
S_ = [(76, 13), (66, 38), (57, 66.2)]; Lt, Lb = [at_s(S_, lengths(S_)[-1] * i / 12)[0] for i in range(13)], [at_s([(83.2, 13), (73.4, 40.6), (64.2, 69.2)], lengths([(83.2, 13), (73.4, 40.6), (64.2, 69.2)])[-1] * i / 12)[0] for i in range(13)]
tr = Skin()
for i in range(20):
    y = Y0 - .17 * (i + 1); f, g = i / 20, (i + 1) / 20; p, q = ([tuple(a + (b - a) * w for a, b in zip(u, v)) for u, v in zip(Lt, Lb)] for w in (f, g))
    for j in range(12): tr.face([(p[j][0], y, p[j][1]), (p[j + 1][0], y, p[j + 1][1]), (q[j + 1][0], y, q[j + 1][1]), (q[j][0], y, q[j][1])], (0, 1, 0)).face([(p[j][0], y, p[j][1]), (p[j + 1][0], y, p[j + 1][1]), (p[j + 1][0], y + .17, p[j + 1][1]), (p[j][0], y + .17, p[j][1])], (1, 0, .3))
    tr.face([(p[-1][0], 5.1, p[-1][1]), (q[-1][0], 5.1, q[-1][1]), (q[-1][0], y, q[-1][1]), (p[-1][0], y, p[-1][1])], (0, 0, 1))
put("quay", "forecourt steps", tr.part(walked=True), "the broad steps from the Platz der Deutschen Einheit down to the promenade")
put("quay", "city steps", flight(line((149, 0), (132, 0), 53), line((149, 13), (132, 13), 53), 0, Y0, 53, under=9), "the way up from the land: a stand-in for the street's rise")
BR = [(67.8, -30.1), (86.4, -30.1), (84.9, -104), (66.0, -104)]
put("paving", "bridge", slab(Region(BR), 7.5, Y0, walked=True), "the Mahatma-Gandhi-Bruecke over the Sandtorhafen")
put("quay", "bridge piers", box(17, 1.6, 9.0, [(76.5, -1.5, -48, 0), (76, -1.5, -67, 0), (75.5, -1.5, -86, 0)]))
put("paving", "north bank", slab(Region(rect(-108, -119, 132, -104)), -1.5, Y0, walked=True), "the Kehrwieder's quay across the basin")
edge = [[(-88, -29.4), (67.6, -29.9)], [(86.6, -30.0), (131.8, -30.2)], [(-87.9, -29.4), (-87.1, -13.9)], [(-87.0, -13.8), (56.8, 69.9)]]
rail("quay rails", [[(x, Y0, z) for x, z in p] for p in edge] + [[(76.3, Y0, 12.8), (131.8, Y0, 12.8)], [(68.1, Y0, -30.2), (66.3, Y0, -103.8)], [(86.1, Y0, -30.2), (84.6, Y0, -103.8)], [(-107.8, Y0, -104.2), (66, Y0, -104.2)], [(85, Y0, -104.2), (131.8, Y0, -104.2)]] + [[(x, 5.14, z) for x, z in [(57.2, 70), (74.2, 80.3), (85.3, 87.1), (115.7, 87.1), (131.8, 83.8)]]], "railings along the quays and the bridge")
DOL = [(-70, -46), (-52, -47), (-30, -47.5), (-6, -48), (18, -48), (42, -47), (-98, -20), (-100, -6), (-62, 14), (-30, 33), (4, 53), (30, 68)]
pile = Mesh(); [pile.lathe([(.42, -1.5), (.42, 9.6 + .5 * (k % 2)), (.05, 10.2)], 10, x=.95 * cos(2.1 * k), z=.95 * sin(2.1 * k)) for k in range(3)]; pile.box(0, 0, 2.6, .3, 6.4, 6.8)
put("pile", "dolphins", pile.part(at=pt3([(x, 0, z, rnd(i)) for i, (x, z) in enumerate(DOL)])), "dolphins: steel piles in threes")
for k, (x0, z0, x1, z1) in enumerate(((-74, -96, -43.6, -90), (-40.7, -97, 21.9, -91.5), (24.2, -98.5, 54.2, -91.5))): put("pile", f"pontoon {k + 1}", box(x1 - x0, z1 - z0, 2.3, [((x0 + x1) / 2, -1.5, (z0 + z1) / 2, 0)]), "pontoons of the Sandtorhafen" if not k else None)
NB = {"red house": ([rect(-69, -117.6, -50, -105.5), rect(-48, -117.6, -26, -107), rect(-24, -117.6, 11, -106), rect(13, -117.6, 49, -107)], 36), "round tower foot": ([rect(-107, -117.6, -71, -105)], 42), "white house": ([[(94.6, -29.6), (112.2, -30.0), (112.8, .9), (95.4, 1.3)], [(115.4, -18.1), (131.8, -18.4), (131.8, -.3), (115.4, -.3)]], 33), "square house": ([[(112.5, 19), (127.1, 18), (128.3, 67.9), (110.2, 68.5)]], 32)}
for nm, (P, h) in NB.items():                           # (dark glass set back between storey bands and piers)
    y0 = 5.14 if nm == "square house" else Y0; put("nbglass", nm + " glass", slab(Region(*[inset(q, .38) for q in P]), y0, h - .3), "simplified neighbours: storey bands and piers before set-back glass"); S = Skin(); st = (h - y0) / round((h - y0) / 3.5)
    for k in range(round((h - y0) / 3.5) + 1):
        a, b = max(y0, y0 + k * st - 1.0), min(h, y0 + k * st + .75)
        if k == 0: b = y0 + .5
        S.flat(Region(*P), b).flat(Region(*P), a, -1).sides(Region(*P), a, b)
    put(nm, nm, S.part()); pr = []
    for q in P:
        for a, b in zip(q, q[1:] + q[:1]):
            n = max(1, round(math.dist(a, b) / 4.2)); d = yawd(b[0] - a[0], b[1] - a[1]); e = ((b[1] - a[1]) / math.dist(a, b) * -.2, (b[0] - a[0]) / math.dist(a, b) * .2)
            pr += [(a[0] + (b[0] - a[0]) * i / n + e[0], y0, a[1] + (b[1] - a[1]) * i / n + e[1], d) for i in range(n)]
    put(nm, nm + " piers", box(1.0, .4, h - y0 - .02, pr))
put("nbglass", "round tower glass", {"type": "column", "radius": 11.1, "height": 44.7, "sides": 28, "at": [[-88, 42, -111.5, 0]]}, "the Hanseatic Trade Center's round tower, in outline")
put("round", "round tower", {"type": "column", "radius": 11.5, "height": 1.7, "sides": 28, "at": pt3([(-88, 42 + 3.58 * k, -111.5, 0) for k in range(13)])}); put("round", "round tower piers", box(1.0, .5, 44.6, [(-88 + 11.25 * sin(t), 42, -111.5 + 11.25 * cos(t), t) for t in [2 * PI * i / 16 for i in range(16)]]))
# the quay's gear: bollards, ladders, fenders, the cranes' rails
qp = lambda x, o=0.0: (x, -13.7 + (x + 87.2) * 83.9 / 144.2 + o)
boll = Mesh().lathe([(.3, 0), (.24, .1), (.2, .42), (.33, .5), (.3, .62), (.1, .66)], 7); put("rubber", "bollards", boll.part(at=pt3([(x, Y0, -28.6, 0) for x in range(-80, 60, 14)] + [(*[qp(x, -1.9)[0], Y0, qp(x, -1.9)[1]], 0) for x in range(-76, 54, 14)])), "mooring bollards")
put("timber", "fenders", box(.35, .3, 8.6, [(x, -.4, -29.9 - .12, 0) for x in range(-84, 66, 6)] + [(qp(x)[0] - .12, -.4, qp(x)[1] + .16, -.527) for x in range(-83, 56, 6)]), "timber fenders down the quay walls")
LAD = []
for x, z, e in [(x, -30.15, (1, 0)) for x in (-66, -30, 6, 42)] + [(*qp(x, .22), (.864, .503)) for x in (-60, -24, 12, 48)]: LAD += [[(x + s * .24 * e[0], -.4, z + s * .24 * e[1]), (x + s * .24 * e[0], Y0 + .05, z + s * .24 * e[1])] for s in (-1, 1)] + [[(x - .24 * e[0], y, z - .24 * e[1]), (x + .24 * e[0], y, z + .24 * e[1])] for y in [.2 + .6 * k for k in range(14)]]
put("steel", "quay ladders", bars(.05, LAD), "iron ladders to the water"); put("steel", "crane rails", bars(.1, [[(qp(x0, o)[0], Y0 + .04, qp(x0, o)[1]), (qp(x1, o)[0], Y0 + .04, qp(x1, o)[1])] for x0, x1 in ((-50, 54),) for o in (-3.4, -13.4 + .3)]), "the cranes' rails in the paving")
# the three half-portal cranes
cr = Mesh()
def beam(p, q, w, v=None, M=cr):
    v = v or w; e = [b - a for a, b in zip(p, q)]; l = hyp(*e); e = [c / l for c in e]; g = (e[2], 0, -e[0]) if hyp(e[0], e[2]) > .05 else (1, 0, 0); l = hyp(*g); g = [c / l for c in g]; u = [e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]]
    M.rings([[tuple(c[k] + a * w / 2 * g[k] + b * v / 2 * u[k] for k in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (p, q)])
for s in (-1, 1):
    for t in (-1, 1): beam((3.1 * s, 0, 4.2 * t), (1.5 * s, 5.4, 1.6 * t), .7, .9)
    beam((3.1 * s, .5, -4.6), (3.1 * s, .5, 4.6), .5, .8); beam((-.5, 43.4, 12.5), (.5, 43.4, 12.5), .3) if s > 0 else None; beam((1.0 * s, 17.4, .9), (.55 * s, 24.5, -1.2), .3); beam((1.0 * s, 17.4, -1.3), (.55 * s, 24.5, -1.2), .3); beam((.9 * s, 17.2, 1.5), (.35 * s, 43.5, 12.5), .34); beam((.55 * s, 24.5, -1.2), (.4 * s, 33.5, 8.2), .12)
cr.box(0, 0, 3.6, 3.8, 5.2, 6.4); cr.box(0, 0, 2.7, 2.9, 6.4, 14.2, .8); cr.box(0, -.7, 3.0, 5.0, 14.2, 17.4)
for k in range(9): f = k / 9; beam((-.9 + .55 * f, 17.2 + 26.3 * f, 1.5 + 11 * f), (.9 - .55 * f, 17.2 + 26.3 * (f + .1), 1.5 + 11 * (f + .1)), .12)
CR = [(33.5, 48.4), (41.5, 53.0), (49.5, 57.6)]; cy = [(x, Y0, z, .52) for x, z in CR]
put("crane", "cranes", cr.part(at=pt3(cy)), "the three half-portal cranes kept from the old quay")
put("cab", "crane cabs", Mesh().box(1.9, 1.2, 1.5, 1.9, 13.6, 16.2).part(at=pt3(cy), cantilever=True)); put("steel", "crane ropes", bars(.05, [[(x + 12.5 * sin(.52), Y0 + 43.4, z + 12.5 * cos(.52)), (x + 12.5 * sin(.52), Y0 + 20, z + 12.5 * cos(.52))] for x, z in CR], cantilever=True))
plant(D, "broadleaf", [(x, 5.14, z) for x, z in ((88, 34), (96, 44), (84, 52), (93, 62), (104, 74), (82, 68))] + [(121, Y0, 8)], about="the trees of the forecourt")
item("benches", "infra/bench.json"[:-5], [(90, 5.14, 40, 1.2), (87, 5.14, 58, 1.2), (99, 5.14, 68, 1.2), (62, Y0, 4, PI / 2), (62, Y0, 22, PI / 2)])
item("street lamps", "street/street-lamp", [(60, Y0, -27.5, 0), (90, Y0, -25, 0)] + [(70, Y0, 8, 0), (62, Y0, 34, 0)]) if os.path.exists(f"{ROOT}/assets/items/modern/street/street-lamp.json") else None

# ================================================================ THE WAREHOUSE
STRIPN, STRIPS = [21.5, 43, 64.5, 86], [24.8, 49.6, 74.4, 99.2]


def brick_front(name, a, b, cuts, wins, about=None):
    """a brick front from a to b seen from outside (it runs with the outside on its right): the tall strips are slits in it"""
    L = math.dist(a, b); H = [(c - 1.35, c + 1.35, 11.2, 35.6) for c in cuts]
    small = [(s - .36, s + .36, y, y + .72) for y, ds, o in ((13.6, 6.1, .3), (18.0, 5.4, .1), (22.6, 5.4, .55), (27.2, 5.4, .25)) for k in range(int(L / ds)) for s in [ds * (k + .5 + .2 * (o - .3))] if 1 < s < L - 1] + [(s - .3, s + .3, 32.0, 32.7) for k in range(int(L / 2.15)) for s in [2.15 * (k + .5)] if 1 < s < L - 1]
    small = [h for h in small if all(h[1] < c - 1.9 or h[0] > c + 1.9 for c in cuts) and all(h[1] < w[0] - .3 or h[0] > w[1] + .3 or h[3] < w[2] - .3 or h[2] > w[3] + .3 for w in wins)]
    wall("brick", name, a, b, Y0, YP, .7, H + small + list(wins), about, side=-1)
    P = lambda s, d: (a[0] + (b[0] - a[0]) * s / L + (b[1] - a[1]) / L * d, a[1] + (b[1] - a[1]) * s / L - (b[0] - a[0]) / L * d); yw = yawd(b[0] - a[0], b[1] - a[1])
    S = Solid(); [S.add(u, v, -.48, -.42, p, q) for u, v, p, q in small]; at = pt3([(a[0], 0, a[1], yw)]); put("dark", name + " back", S.part(at=at))
    put("sill", name + " sills", box(.94, .14, .11, [(*P((u + v) / 2, -.03)[:1], p - .11, P((u + v) / 2, -.03)[1], yw) for u, v, p, q in small]), "concrete sills under the small openings" if cuts else None)
    J = [s for s in [8.6 * k for k in range(1, int(L / 8.6) + 1)] if s < L - 2 and all(abs(s - c) > 2 for c in cuts) and all(s < w[0] - .2 or s > w[1] + .2 for w in wins) and all(abs(s - (h[0] + h[1]) / 2) > .5 for h in small)]; put("dark", name + " joints", bars(.05, [[(P(s, 0)[0], Y0 + .1, P(s, 0)[1]), (P(s, 0)[0], YP - .1, P(s, 0)[1])] for s in J]))
    if not cuts: return
    gate, fr, sl, hs = Mesh(), Mesh(), Mesh(), Mesh()     # the loading bays: at every floor a pair of iron gates between its sill and the next, a hoist over the topmost
    for c in cuts:
        for k in range(7):
            y0, y1 = 11.2 + 3.486 * k, 11.2 + 3.486 * (k + 1); sl.box(c, -.2, 2.7, .6, y0, y0 + .28)
            for s in (-1, 1): gate.box(c + s * .64, -.46, 1.2, .06, y0 + .28, y1); fr.box(c + s * .64, -.41, 1.2, .05, y0 + 1.1, y0 + 1.2); fr.box(c + s * .64, -.41, 1.2, .05, y0 + 2.5, y0 + 2.6); fr.box(c + s * 1.29, -.36, .12, .14, y0 + .28, y1)
        hs.box(c, .45, .26, 2.0, 36.0, 36.3); hs.box(c, 1.2, .4, .5, 35.7, 36.0); hs.box(c, .25, .2, .25, 35.6, 36.0); hs.box(c, 1.2, .05, .05, 33.2, 35.7); hs.box(c, 1.2, .16, .16, 32.9, 33.2)
    put("shutter", name + " gates", gate.part(at=at), "the loading bays' iron gates"); put("gateframe", name + " gate frames", fr.part(at=at)); put("sill", name + " bay sills", sl.part(at=at)); put("steel", name + " hoists", hs.part(at=at, cantilever=True), "the hoists' beams over the bays")


ENT = (6.6, 15.4, Y0, 11.7)                             # the entrance in the east front, from the north corner
brick_front("north front", NE, NW, [XE - XW - s for s in STRIPN], [], "Kaispeicher A: Kallmorgen's brick walls, small square openings, the tall slits of the loading bays")
brick_front("west front", NW, SW, [], [(4.0, 11.6, 30.3, 35.3)])
brick_front("south front", SW, SE, STRIPS, [])
L_E = SE[1] - NE[1]; eas = [(L_E - v, L_E - u, p, q) for u, v, p, q in [ENT] + [(20 + 2.6 * k, 21.7 + 2.6 * k, 10.3, 11.6) for k in range(12)]]
brick_front("east front", SE, NE, [], eas, "the city front with the entrance")
put("dark", "east windows", box(.06, 33, 1.3, [(XE - .45, 10.3, ZN + 36.2, 0)]))
F5 = {"E": "111/1/111/1/111", "L": "1/1/1/1/111", "B": "110/101/110/101/110", "P": "110/101/110/1/1", "H": "101/101/111/101/101", "I": "1/1/1/1/1", "A": "010/101/111/101/101", "R": "110/101/110/101/101", "M": "10001/11011/10101/10001/10001", "O": "111/101/101/101/111", "N": "1001/1101/1011/1001/1001"}
let = Mesh(); u = 0
for ch in "ELBPHILHARMONIE":
    R_ = F5[ch].split("/"); w = max(map(len, R_))
    for j, r in enumerate(R_):
        for i, c in enumerate(r.ljust(w, "0")):
            if c == "1": let.box(u + (i + .5) * .24, .06, .25, .12, 1.2 - .24 * (j + 1), 1.2 - .24 * j + .01)
    u += w * .24 + .2
put("letters", "lettering", let.part(at=[[XE + .005, 15.8, 48.0, r3(PI / 2)]]), "ELBPHILHARMONIE on the city front")
rail("plaza rails", [[(x, YP, z) for x, z in inner(.35) + inner(.35)[:1]]], "the railing on the warehouse's wall-head, all round the outdoor walk")

# ---------------------------------------------------------------- the entrance hall, the box office, the lifts' hall (ground floor)
G0, G1 = Y0, 12.4; TX, TZ, TW = 44.6, -23.75, 1.9      # (the street floor; the Tube's foot, its axis, half its width)
EH = [rect(45.6, -28.6, 53.05, -13.6), rect(4, -28.6, 45.6, -25.9), rect(20.4, -25.9, 27.2, -8.0), rect(4, -25.9, 20.4, -15.4)]
put("stonefloor", "ground floor", slab(Region(*EH), G0 - .02, G0 + .02, walked=True), "the entrance hall, the passage along the north side, the box office, the Plaza lifts' hall")
put("plaster", "ground ceiling", slab(Region(*EH), G1, G1 + .3, flatRoof=True))
wall("plaster", "ground north wall", (4, -28.6), (53.05, -28.6), G0, G1, .2, side=-1)
wall("plaster", "ground west wall", (4, -15.4), (4, -28.6), G0, G1, .2, side=-1)
wall("plaster", "box office south", (20.4, -15.4), (4, -15.4), G0, G1, .2, side=-1); wall("plaster", "lift hall west", (20.4, -8), (20.4, -15.4), G0, G1, .2, side=-1); wall("plaster", "lift hall south", (27.2, -8), (20.4, -8), G0, G1, .2, side=-1)
a, b = (20.4, -25.9), (4, -25.9); wall("steel", "box office front", a, b, G0, G1, .16, [door(a, b, 8.2, G0, 2.4, 2.5), (.3, 6.8, .9 + G0, 11.6), (9.6, 16.1, .9 + G0, 11.6)], "Konzertkasse")
put("glass", "box office glass", box(6.5, .03, 2.2, [(16.85, G0 + .9, -25.9, 0), (7.55, G0 + .9, -25.9, 0)], kind="glass"))
wall("plaster", "passage south wall", (45.6, -25.9), (27.2, -25.9), G0, G1, .2, side=-1)
wall("tube", "hall west wall", (45.6, -13.6), (45.6, -25.9), G0, G1, .2, [(-13.6 - TZ - 1.72 * 1.9, -13.6 - TZ + 1.04 * 1.9, G0, G0 + 3.78)], "the mouth of the Tube", side=-1); wall("plaster", "hall south wall", (53.05, -13.6), (45.6, -13.6), G0, G1, .2, side=-1)
a, b = (53.0, -14.55), (53.0, -23.45); wall("steel", "entrance doors", a, b, G0, 11.75, .12, [door(a, b, s, G0, 1.9, 2.3) for s in (1.3, 3.4, 5.5, 7.6)], "the main entrance: glass doors in the east front")
put("glass", "entrance glass", box(.03, 8.9, .75, [(53.0, 10.95, -19, 0)], kind="glass"))
put("counter", "infopoint", box(3.6, .9, 1.1, [(48.2, G0, -14.6, 0)])); put("counter", "box office desks", box(.9, 7.5, 1.05, [(9, G0, -20.4, 0)], flatRoof=True)); item("ticket machines", "infra/ticket-machine", [(52.4, G0, -27.2, PI), (50.9, G0, -28.0, 0), (49.6, G0, -28.0, 0)])
GZ = [-25.2 + 1.22 * k for k in range(5)]; gb = Mesh().box(0, 0, 1.5, .2, 0, .92).box(0, 0, 1.56, .24, .92, .98); [gb.box(s * .68, 0, .14, .24, 0, .98) for s in (-1, 1)]
put("steel", "ticket gates", gb.part(at=pt3([(48.2, G0, z, 0) for z in GZ])), "the ticket gates before the Tube: slim cases, glass wings, a reader on each"); put("glass", "ticket gate wings", box(.03, .38, .95, [(48.2, G0 + .25, z + s * .3, 0) for z in GZ for s in (-1, 1) if (z, s) not in ((GZ[0], -1), (GZ[-1], 1))][::2] + [], kind="glass")); put("go", "ticket readers", box(.2, .1, .03, [(48.75, G0 + .98, z, 0) for z in GZ])); put("go", "ticket gate lights", box(.02, .12, .3, [(48.97, G0 + .5, z, 0) for z in GZ]))
sign("PLAZA", 45.63, 10.1, -17.6, PI / 2, .62); sign("ELBPHILHARMONIE", 45.63, 11.1, -17.6, PI / 2, .3); sign("KASSE", 20.0, 11.9, -25.79, 0, .3) if 0 else sign("KASSE", 12.2, 11.68, -25.99, PI, .3, "paper"); sign("PLAZA >", 38, 10.4, -25.99, PI, .42); sign("LIFT", 23.8, 11.1, -8.02, PI, .4)
for k, (x, tx) in enumerate(((43.4, "KONZERT"), (34.5, "PLAZA"), (32.8, "ORGEL"), (31.1, "SAAL"), (29.4, "HAFEN"))): poster(x, G0 + .75, -26.0, PI, f"poster{k % 4}", text=tx)
put("counter", "infopoint back", box(4.2, .12, 2.4, [(48.2, G0, -13.75, 0)])); sign("INFO", 48.2, G0 + 1.7, -13.83, PI, .34); put("walnut", "entrance benches", box(.5, 2.2, .45, [(46.5, G0, -16.6, 0), (24.0, G0, -11, 0), (21.2, G0, -13, 0)])); put("light", "box office screens", box(.05, .5, .34, [(9.2, G0 + 1.05, z, 0) for z in (-23.3, -21.2, -19.2, -17.5)])); item("box office chairs", "furniture/office-chair", [(7.9, G0, z, PI / 2) for z in (-23, -21, -19)])
spots(G1, 45.8, -28.4, 52.8, -13.8, 54, 1); spots(G1, 6, -28.4, 45, -26.1, 70, 2); spots(G1, 4.4, -25, 20, -15.8, 28, 3); spots(G1, 20.8, -25, 27, -8.4, 28, 4)
[poster(x, G0 + .75, -15.44, PI, f"poster{k % 4}", text=tx) for k, (x, tx) in enumerate(((18.4, "KONZERT"), (16.9, "ORGEL"), (15.4, "HAFEN"), (13.9, "SAAL")))]; sign("KASSE", 9.6, 10.9, -15.44, PI, .5); put("walnut", "box office bench", box(3.2, .5, .45, [(16.2, G0, -16.1, 0)]))
cove([(53.05, -13.6), (45.6, -13.6)][::1], G1, .8); cove([(4.1, -28.6), (52.9, -28.6)], G1, .6); cove([(20.4, -15.4), (4, -15.4)], G1, .8); cove([(4, -15.4), (4, -25.9)], G1, .8)


# ---------------------------------------------------------------- THE TUBE
NS = 190; tp = [(TX, G0)]; th0, th1 = math.radians(23.6), math.radians(11.0)
for i in range(NS):                                     # (82 m; the steep part, a clear brow about a third of the way up, the gentle part)
    f = min(1, max(0, (i / NS - .1) / .42)); t = th0 + (th1 - th0) * f * f * (3 - 2 * f); tp.append((tp[-1][0] - .43 * cos(t), tp[-1][1] + .43 * sin(t)))
k = (YV - G0) / (tp[-1][1] - G0); print(f"  tube: heights scaled by {k:.3f}, head at x {tp[-1][0]:.1f}"); tp = [(x, G0 + (y - G0) * k) for x, y in tp]; TE = tp[-1][0]
bend = lambda x: 1.1 * sin(PI * min(1, max(0, (TX - x) / (TX - TE))))   # (it draws a slow curve in plan, too, so that its end stays hidden)
tz = lambda x, o=0.0: TZ + bend(x) + o


def escalator(name, P, zf, about=None, w=1.0, m=38):
    """moving stairs along P [(x, y)] about the lines zf(x) given as offsets: the steps, ribbed; balustrades with lit skirts and black handrails"""
    if len(P) > m + 1:                                  # (in lengths, so that each stands over its own piece of the plan)
        for k in range(0, len(P) - 1, m): escalator(f"{name} {k // m + 1}", P[k:k + m + 1], zf, about if not k else None, w, m)
        return
    st, sk, hr, lg = Skin(), Skin(), [], []
    for o in zf[1]:
        z = lambda x, d: zf[0](x) + o + d
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            st.face([(x0, y1, z(x0, -w / 2)), (x0, y1, z(x0, w / 2)), (x1, y1, z(x1, w / 2)), (x1, y1, z(x1, -w / 2))], (0, 1, 0)).face([(x0, y0, z(x0, -w / 2)), (x0, y0, z(x0, w / 2)), (x0, y1, z(x0, w / 2)), (x0, y1, z(x0, -w / 2))], (P[0][0] - P[-1][0], 0, 0))
        Q = P[::6] + ([P[-1]] if (len(P) - 1) % 6 else [])
        for s in (-1, 1):
            for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
                c = [[(x, y + h, z(x, s * (w / 2 + d))) for d, h in ((.0, -.3), (.0, .92), (.2, .92), (.2, -.3))] for x, y in ((x0, y0), (x1, y1))]
                for i in range(4): j = (i + 1) % 4; sk.face([c[0][i], c[0][j], c[1][j], c[1][i]], [(0, 0, -s), (0, 1, 0), (0, 0, s), (0, -1, 0)][i])
            hr.append([(x, y + .97, z(x, s * (w / 2 + .1))) for x, y in Q]); lg.append([(x, y + .12, z(x, s * (w / 2 - .01))) for x, y in Q])
    put("stepmetal", name, st.part(walked=True), about); put("steel", name + " balustrades", sk.part(flatRoof=True)); put("rubber", name + " handrails", bars(.09, hr)); put("light", name + " lights", bars(.03, lg))


escalator("tube escalators", tp, (tz, (-.75, .75)), "the TUBE: 82 m of moving stairs, 21.6 m up through the warehouse, 23 degrees at the foot and 11 at the head, bowed so that the head cannot be seen from the foot")
prof = [(-TW, -.35), (-TW, 1.0), (-TW + .02, 2.2), (-TW + .28, 3.0), (-TW + .8, 3.45), (-.6, 3.62), (.6, 3.62), (TW - .8, 3.45), (TW - .28, 3.0), (TW - .02, 2.2), (TW, 1.0), (TW, -.35)]
def flare(x, d):                                        # (both mouths swept wide, the white skin running out of the Tube on to the walls)
    a, b = (min(1, max(0, v)) for v in ((x - 43.2) / 2.4, (TE + 2.4 - x) / 2.4)); g = lambda v: 1 - math.sqrt(1 - v * v); return d * (1 + g(a) * (.72 if d > 0 else .04) + g(b) * .5)
ST = sorted({(45.62, G0), *tp[::7], *tp[:9], *tp[-7:]}, key=lambda q: -q[0]); ring = lambda x, y: [(x, y + h, tz(x, flare(x, d))) for d, h in prof]; near = lambda m: min(ST, key=lambda p: abs(p[0] - m[0]))[1]; q_ = [0, *[round(len(ST) * k / 5) for k in range(1, 5)], len(ST) - 1]
for k, (a, b) in enumerate(zip(q_, q_[1:])):
    tu = Skin().rings([ring(x, y) for x, y in ST[a:b + 1]], out=lambda m: (0, near(m) + 1.4 - m[1], tz(m[0]) - m[2]))
    for i, s_ in ((0, 1), (-1, -1)):                    # (from the vault's rim up to the wall's opening)
        if k == (0 if s_ > 0 else 4): x, y = ST[i]; A1 = ring(x, y); [tu.face([p, q, (x, y + 3.78, q[2]), (x, y + 3.78, p[2])], (s_, 0, 0)) for p, q in zip(A1[1:], A1[2:-1])]
    put("tube", f"tube {k + 1}", tu.part(cantilever=True), "its vault of white plaster set with thousands of glass discs" if not k else None)
    put("dark", f"tube bed {k + 1}", Skin().rings([[(x, y - .33, tz(x, flare(x, d))) for d in (-TW, TW)] for x, y in ST[a:b + 1]], out=lambda m: (0, 1, 0)).part(cantilever=True, flatRoof=True))

# ---------------------------------------------------------------- the landing at the panorama window, the second escalator, the ramp
VR = [rect(XW + .7, -29.2, TE, -20.4), [(XW + .7, -20.4), (-21, -20.4), (-21, zs(-21) - 1.3), (XW + .7, zs(XW + .7) - 1.3)]]
put("brickfloor", "window hall floor", slab(Region(*VR), YV - .4, YV, walked=True), "the hall behind the panorama window, at the Tube's head")
put("dark", "window hall piers", box(.8, .8, YV - .4 - Y0, [(x, Y0, z, 0) for x, z in ((-50, -26), (-36, -26), (-50, -12.5), (-36, -12.5), (-24, -14), (-24, 3))]))
wall("plaster", "window hall north", (XW + .7, -29.2), (TE, -29.2), YV - .4, 36.76, .2, side=-1); wall("tube", "tube head wall", (TE, -29.2), (TE, -20.4), YV - .4, 36.76, .2, [(29.2 + tz(TE) - TW * 1.5, 29.2 + tz(TE) + TW * 1.5, YV - .4, YV + 3.78)], side=-1)
wall("plaster", "window hall north east", (TE, -20.4), (-21, -20.4), YV - .4, 36.76, .2, side=-1); wall("plaster", "window hall south", (-21, zs(-21) - 1.3), (XW + .7, zs(XW + .7) - 1.3), YV - .4, 36.76, .2, side=-1)
put("glass", "panorama window", box(.05, 7.6, 5.0, [(XW + .3, 30.3, ZN + 7.8, 0)], kind="glass"), "the great window over the harbour"); put("steel", "panorama bars", bars(.1, [[(XW + .3, 30.3, ZN + 4 + 1.9 * k), (XW + .3, 35.3, ZN + 4 + 1.9 * k)] for k in range(5)]))
RA, RB, RY = (-21.0, -1.2), (.5, 4.0), 34.68; rd = math.dist(RA, RB); re = ((RB[0] - RA[0]) / rd, (RB[1] - RA[1]) / rd); rn = (-re[1], re[0]); RW = 3.3
WS_ = zs(XW + .7) - 1.3; cove([(XW + .7, WS_), (XW + .7, -29.2), (TE, -29.2), (TE, -20.4), (-21, -20.4)], 36.76, 1.3); cove([(-21, zs(-21) - 1.3), (XW + .7, WS_)], 36.76, 1.3)
spots(36.76, XW + 2, -28, TE - 1, -21, 60, 6); spots(36.76, XW + 2, -20, -22, -9, 70, 7, lambda x, z: z < zs(x) - 3)
put("walnut", "window hall benches", box(.6, 3.4, .45, [(-48.6, YV, -25.2, 0), (-48.6, YV, -19.4, 0), (-44.8, YV, -22.3, 0)]), "long benches before the great window"); rail("window rail", [[(XW + .95, YV, ZN + 4), (XW + .95, YV, ZN + 11.6)]])
sign("PLAZA >", -29.6, YV + 2.2, -20.63 + .41, 0, .5); sign("ELBPHILHARMONIE", -45, YV + 2.6, -29.17, 0, .42); [poster(x, YV + .8, -29.19, 0, f"poster{k}", text=tx) for k, (x, tx) in enumerate(((-38.6, "HAFEN"), (-37.1, "TANZ")))]; sign("PLAZA >", -21.03, YV + 2.7, -15.5, -PI / 2, .6); [poster(-21.01, YV + .8, z, -PI / 2, f"poster{k + 1}", text=tx) for k, (z, tx) in enumerate(((-18.6, "SAAL"), (-17.2, "KONZERT"), (-12.2, "ORGEL")))]; put("walnut", "escalator hall bench", box(.55, 3.2, .45, [(-21.8, YV, -9.4, 0)])); [poster(x, YV + .8, -20.18, 0, f"poster{k}", text=tx) for k, (x, tx) in enumerate(((-25.4, "KONZERT"), (-23.7, "ORGEL")))]
along = lambda s, d: (RA[0] + re[0] * s + rn[0] * d, RA[1] + re[1] * s + rn[1] * d)
class _E:   # (the second escalator runs along the ramp's own line)
    st, sk, hr, lg = Skin(), Skin(), [], []
for o in (-.75, .75):
    q = lambda s, y, d: (along(s, o + d)[0], y, along(s, o + d)[1])
    n = 24; P = [(-17.2 + 14.4 * k / n, YV + (RY - YV) * k / n) for k in range(n + 1)]
    for (s0, y0), (s1, y1) in zip(P, P[1:]): _E.st.face([q(s0, y1, -.5), q(s0, y1, .5), q(s1, y1, .5), q(s1, y1, -.5)], (0, 1, 0)).face([q(s0, y0, -.5), q(s0, y0, .5), q(s0, y1, .5), q(s0, y1, -.5)], (-1, 0, 0))
    for s in (-1, 1):
        c = [[q(u, y + h, s * (.5 + d)) for d, h in ((0, -.3), (0, .92), (.2, .92), (.2, -.3))] for u, y in (P[0], P[-1])]
        for i in range(4): j = (i + 1) % 4; _E.sk.face([c[0][i], c[0][j], c[1][j], c[1][i]], [(-rn[0] * s, 0, -rn[1] * s), (0, 1, 0), (rn[0] * s, 0, rn[1] * s), (0, -1, 0)][i])
        _E.hr.append([q(u, y + .97, s * .6) for u, y in P[::12]]); _E.lg.append([q(u, y + .12, s * .49) for u, y in P[::12]])
put("stepmetal", "second escalator", _E.st.part(walked=True), "the short escalator on to the Plaza"); put("steel", "second escalator balustrades", _E.sk.part()); put("rubber", "second escalator handrails", bars(.09, _E.hr)); put("light", "second escalator lights", bars(.03, _E.lg))
LD = [along(-2.9, -RW), along(0.3, -RW), along(.3, RW), along(-2.9, RW)]; put("brickfloor", "escalator landing", slab(Region(LD), RY - .4, RY, walked=True)); put("plaster", "escalator landing wall", slab(Region([along(-2.7, -RW), along(-2.4, -RW), along(-2.4, RW), along(-2.7, RW)]), YV, RY - .4))
rail("escalator landing rails", [[(*along(-2.85, d0)[:1], RY, along(-2.85, d0)[1]), (*along(-2.85, d1)[:1], RY, along(-2.85, d1)[1])] for d0, d1 in ((-RW, -1.5), (1.5, RW))] + [[(along(-2.8, d)[0], RY, along(-2.8, d)[1]), (along(0, d)[0], RY, along(0, d)[1])] for d in (-RW, RW)])
ramp = [along(0, -RW), along(rd, -RW), along(rd, RW), along(0, RW)]; ry = lambda x, z: RY + (YP - RY) * max(0, min(1, ((x - RA[0]) * re[0] + (z - RA[1]) * re[1]) / rd))
put("brickfloor", "ramp", Skin().flat(Region(ramp), ry).flat(Region(ramp), lambda x, z: ry(x, z) - .4, -1).sides(Region(ramp), lambda x, z: ry(x, z) - .4, ry).part(walked=True), "the brick ramp that rises to the Plaza (12 in a hundred)")
HOLE = [along(-3.2, -RW), along(rd - .02, -RW), along(rd - .02, RW), along(-3.2, RW)]
for s in (-1, 1):
    a, b = along(-3.2, s * RW), along(rd, s * RW); w = Skin(); n_ = (rn[0] * s, 0, rn[1] * s)
    for o in (0, .2): p, q = along(0, s * (RW + o)), along(rd, s * (RW + o)); w.face([(p[0], RY - .4, p[1]), (q[0], YP - .4, q[1]), (q[0], YP, q[1]), (p[0], YP, p[1])], [c * (1 if o else -1) for c in n_])
    put("plaster", f"ramp side {'north' if s < 0 else 'south'}", w.part())
wall("plaster", "window hall east", (-21, -20.4), (-21, zs(-21) - 1.3), YV - .4, 36.76, .2, [(-1.2 + 20.4 - RW * 1.03, -1.2 + 20.4 + RW * 1.03, RY - .4, 36.76)], side=-1)

# ================================================================ THE PLAZA
PLZ = Region(inner(.7)).minus(HOLE); LIFTA = [(29.1, z) for z in (-17.2, -14.2, -11.2)]; SHA = rect(27.9, -18.6, 30.3, -9.8); LIFTC = (37.0, -25.8); SHC = rect(35.7, -26.95, 38.1, -24.65)
S1, S2 = (2.6, -10.2, 4.0, 7.9), (24.0, -1.6, 2.7, 5.9)   # the two curved stairs: middle, inner and outer radius
CB, CB2, CE, CH = [(-42, -23.4), (-18.2, -23.4), (-18.2, -9.6), (-29.6, -9.6), (-42, -16.6)], [(-21.6, 2.4), (-.5, 8.6), (-4.2, 16.1), (-24.8, 4.1)], rect(27.3, -19.4, 45.5, -8.3), [(24.6, 21.6), (45.4, 21.6), (45.4, 30.8), (41.4, 37.4), (22.0, 26.4)]   # (the closed cores)
NBL = Region(rect(-5.7, -28.2, 14.9, -21.0)).minus([(9.0, -28.3), (15, -28.3), (15, -20.9), (12.2, -20.9), (11.6, -24)])
put("brickfloor", "plaza", slab(PLZ.minus(CB, CB2, CE, CH, *NBL.C, disc(*S1[:2], S1[2] - .75, 24)), YP - .5, YP, walked=True), "the PLAZA, 37 m up: one brick floor from edge to edge of the old warehouse, inside and out")
rail("ramp rails", [[(*along(-3.2, -RW)[:1], YP, along(-3.2, -RW)[1]), (*along(-3.2, RW)[:1], YP, along(-3.2, RW)[1])]] + [[(along(-3.2, s * RW)[0], YP, along(-3.2, s * RW)[1]), (along(16.5, s * RW)[0], YP, along(16.5, s * RW)[1])] for s in (-1, 1)])
# its ceiling: a white vaulted skin, drawn up into two great arches in the glass
ARCHN, ARCHS = (12.9, 25.8, 49.4), (-3.0, 19.35, 47.6)
arch = lambda x, A_: YG + (A_[2] - YG) * math.sqrt(max(0, 1 - ((x - (A_[0] + A_[1]) / 2) / ((A_[1] - A_[0]) / 2)) ** 2))
VLT = [(-46, -20), (-33, -25), (-35, -10), (-20, -19), (-21, -1), (-8, -25), (-7, -4), (7, -13), (6, 2), (19.3, -23), (19, -8), (17, 6), (8.2, 13), (-6, 12), (33, -24), (33, -11), (38, -1), (33, 11), (47, -20), (47, -6), (46.5, 9), (34, 25), (47, 24), (47, 40), (24, 20)]   # (the middles of its shallow vaults, which meet in soft creases)
def ceil(x, z):
    t = [z - ZN, (zs(x) - z) * cos(math.radians(29.85)), x - XW, XE - x]; d = max(0, min(t)); e = min(1, d / 6.5); y = 43.95 - 2.59 * (1 - e) ** 2 - e * min(1.35, min((x - a) ** 2 + (z - b) ** 2 for a, b in VLT) / 46)
    for d_, A_ in ((t[0], ARCHN), (t[1], ARCHS)): y = max(y, y + (arch(x, A_) - YG) * max(0, 1 - max(0, d_) / 8) ** 6)
    return y
WELL1, WELL2 = disc(*S1[:2], S1[3] + .15, 40), disc(*S2[:2], S2[3] + .15, 36)
CR_ = grid(Region(TRAP), 1.6).minus(WELL1, WELL2, SHC, SHA)
for a_ in (ARCHN, ARCHS):
    for x in (a_[0], a_[1]): CR_ = Region(*[q for c in CR_.C for q in halves(c, (x, 0), (x, 1)) if q])
CV = [Skin() for _ in range(5)]
for c in CR_.C:                                         # (its curves are too shallow for the light to tell: five near whites do)
    m = (sum(q[0] for q in c) / len(c), sum(q[1] for q in c) / len(c)); e = .2; sl = (ceil(m[0] + e, m[1]) - ceil(m[0] - e, m[1])) * .8 / (2 * e) + (ceil(m[0], m[1] + e) - ceil(m[0], m[1] - e)) * .6 / (2 * e); CV[max(0, min(4, int(2.5 + sl * 7)))].face([(x, ceil(x, z), z) for x, z in c], (0, -1, 0))
for k in (0, 1, 3, 4): put(f"vault{k}", f"plaza ceiling {k + 1}", CV[k].part(cantilever=True))
put("vault", "plaza ceiling", CV[2].part(cantilever=True), "the Plaza's white ceiling, swept up to two arches that frame the city and the river")
put("vault", "stair well skins", Skin().sides(Region(WELL1), ceil, F10).sides(Region(WELL2), ceil, F10).part(cantilever=True))
# glass: the straight screens, the waves
WN = [(14.9, -28.2), (14.6, -26.2), (13.7, -24.6), (14.3, -22.7), (13.9, -20.6), (14.6, -19.2), (13.6, -17.6), (15.3, -16.9), (16.8, -15.4), (18.4, -15.3), (20.0, -15.4), (21.6, -16.8), (23.6, -17.0), (24.0, -19.1), (25.9, -20.4), (25.2, -22.6), (26.6, -24.4), (26.3, -28.2)]
WS = [(-.4, 7.6), (-1.0, 10.6), (1.0, 11.9), (2.2, 13.6), (4.2, 12.2), (6.3, 13.4), (8.4, 11.8), (10.4, 13.2), (12.4, 12.4), (14.0, 14.4), (15.9, 14.2), (17.0, 16.4), (19.3, 17.7)]
def wave(P, k=5):
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        out += [tuple(.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)) for t in [j / k for j in range(k)]]
    return out + [P[-1]]
def screen(name, P, gaps=(), about=None, post=2, top=ceil, y=YP):
    """a glass wall along a line, from the floor to the ceiling, a doorway 2.3 m high left in it at each gap (from, to along it)"""
    S = lengths(P); cut = sorted({0.0, S[-1], *S, *[g for q in gaps for g in q]}); G, B, F = Skin(), [], []; pts = [at_s(P, s)[0] for s in cut]
    for i, (s, t) in enumerate(zip(cut, cut[1:])):
        if t - s < 1e-4: continue
        a, b = pts[i], pts[i + 1]; g = any(u - 1e-4 <= s and t <= v + 1e-4 for u, v in gaps); y0 = y + (2.35 if g else 0); G.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], top(*b), b[1]), (a[0], top(*a), a[1])], (b[1] - a[1], 0, a[0] - b[0]))
        F.append([(a[0], y0 + .04, a[1]), (b[0], y0 + .04, b[1])])
        if (i % post == 0 and not any(u + 1e-3 < s < v - 1e-3 for u, v in gaps)) or any(abs(s - g_) < 1e-4 for q in gaps for g_ in q): B.append([(a[0], y, a[1]), (a[0], top(*a), a[1])])
    B.append([(pts[-1][0], y, pts[-1][1]), (pts[-1][0], top(*pts[-1]), pts[-1][1])])
    put("clear", name, G.part(kind="glass"), about); put("steel", name + " joints", bars(.035, B + F))
    for u, v in gaps: p, d = at_s(P, (u + v) / 2); DOORS.append((p[0], y, p[1], yawd(*d), v - u, 2.3))
gap = lambda P, x, z, w=2.4: (lambda s: (s - w / 2, s + w / 2))(min((lengths(P)[-1] * i / 800 for i in range(801)), key=lambda s: math.dist(at_s(P, s)[0], (x, z))))
Wn, Ws = wave(WN), wave(WS)
screen("wave north", Wn, [gap(Wn, 18.4, -15.3)], "the wind screens: floor-high sheets of bent glass set in deep waves", 1); screen("wave south", Ws, [gap(Ws, 8.4, 12.0)], None, 1)
LW = [(-49, -28.2), (-44.4, -7.6)]; screen("west screen", LW, [gap(LW, -46.2, -15.6)], "the glass wall to the western walk", 1)
put("plaster", "north block", slab(NBL, YP - .5, 44.21), "stores: closed")
put("plaster", "west core", slab(Region(CB), YP - .5, 44.21), "stairs and lifts of the flats: closed"); put("plaster", "south core", slab(Region(CB2), YP - .5, 44.21, flatRoof=True))
SHOPF = [(-33.2, -21.1), (-5.7, -21.1)]; screen("shop front", SHOPF, [gap(SHOPF, -13.0, -21.1)], "the Elbphilharmonie shop", 1)
for nm, a, b in (("shop north glass", (-49, -28.2), (14.9, -28.2)), ("east north glass", (26.3, -28.2), (51.3, -28.2))): screen(nm, line(a, b, round(math.dist(a, b) / 2.6)), [gap([a, b], 29.5, -28.2)] if "east" in nm else [gap([a, b], -40.0, -28.2), gap([a, b], 12.2, -28.2, 2.0)], None, 1)
wall("plaster", "shop west wall", (-33.2, -28.2), (-33.2, -21.1), YP, 43.9, .15); BI = [(-37.6, -9.2), (-21.7, .2), (-24.8, 4.1), (-40.2, -4.6)]
wall("plaster", "bistro west wall", BI[3], BI[0], YP, 43.4, .15); screen("bistro front", [BI[0], BI[1]], [gap(BI[:2], -31.5, -5.6)], "the cafe Deck & Deli", 1); screen("bistro window", line(BI[3], BI[2], 7), [], None, 1); LINK = [(-44.4, -7.6), (-40.2, -4.6)]; screen("bistro corner", LINK, [], None, 1)
LB = [(27.4, -8.4), (29.9, -6.6), (31.4, .5), (30.1, 6.9), (21.0, 10.9), (19.3, 18.9), (18.4, 29.4)]; LB = LB[:5] + [(19.3, 17.7)]; screen("lobby screen", LB, [gap(LB, 30.8, 3.6, 2.8)], "the way into the hotel's lobby", 1)
LO = [(19.3, 17.7), (18.6, zs(18.6) - 3.4), (51.3, zs(51.3) - 3.4), (51.3, -28.2)]; LOf = [p for a, b in zip(LO, LO[1:]) for p in line(a, b, max(2, round(math.dist(a, b) / 2.6)))[:-1]] + [LO[-1]]; screen("lobby windows", LOf, [gap(LOf, 51.3, 24.0)], None, 1)
LN = [(45.5, -28.2), (45.5, -19.4)]; screen("lobby north screen", LN, [], None, 1)
CORE = Region(CE).minus(SHA); put("plaster", "east core", slab(CORE, YP - .5, 44.21), "the lifts from the street, the hotel's stairs")
put("walnut", "hotel core", slab(Region(CH), YP - .5, 44.21), "the hotel's offices and lifts: closed")
col = [((9.0, 17.5), (11.0, 16.2)), ((18.0, -25.5), (20.5, -24.6)), ((-16.5, -17.5), (-15.0, -16.2)), ((13.2, 4.6), (15.4, 3.4)), ((-46.5, -25.4), (-45.5, -24.6)), ((36, 14.0), (35.0, 13.0)), ((37, 2), (38.4, 2.6)), ((48.6, 30), (47.6, 29)), ((48.3, -8), (47.3, -8))]
PC = Mesh()
for a, b in col:
    ax = (b[0] - a[0], b[1] - a[1]); PC.rings([[(p[0] + .46 * cos(2 * PI * k / 16), y, p[1] + .46 * sin(2 * PI * k / 16)) for k in range(16)] for p, y in ((a, YP - .3), (b, 44.4))])
put("concrete", "plaza columns", PC.part(), "the leaning columns that carry the hall")
# the lamps, in fields under the ceiling
globe = Mesh().lathe([(.03, 0), (.15, .08), (.15, .2), (.04, .33), (.035, .42)], 6)
LMP = [(x, ceil(x, z) - .40, z) for cx, cz, m in ((-9, -17.6, 14), (-34, -26.6, 10), (14, 7, 14), (20, -20.5, 9), (-30, -7.6, 8), (30, -23, 10), (40, 7, 14), (4, 9.8, 9), (-46.6, -22, 8)) for i in range(m) for x, z in [(cx + .62 * (i % 5 - 2) + .3 * (i // 5 % 2), cz + .62 * (i // 5 - 1))]]
put("lamp", "plaza lamps", globe.part(at=pt3([(*p, 0) for p in LMP]), cantilever=True), "globes of blown glass")
SOLID = Region(CB, CB2, CE, CH, *NBL.C, WELL1, WELL2); [spots(ceil, x0, z0, x1, z1, n, 10 + k, lambda x, z: not SOLID.has(x, z) and Region(inner(5)).has(x, z)) for k, (x0, z0, x1, z1, n) in enumerate(((-46, -26, -20, 0, 60), (-20, -20, 14, 8, 110), (10, -14, 26, 16, 70), (30, -7, 50, 40, 110), (28, -26, 50, -20, 30), (-33, -27, -6, -22, 40)))]
sign("GROSSER SAAL", 2.6 + 3.28 * cos(.78), YP + 2.4, -10.2 + 3.28 * sin(.78), PI / 2 - .78, .36); sign("KLEINER SAAL >", 27.27, YP + 2.6, -13.6, -PI / 2, .42) if 0 else None
sign("SHOP", -3.2, YP + 2.6, -20.97, 0, .5); sign("PLAZA", 4.6, YP + 2.6, -20.97, 0, .5); sign("WESTIN", 34, YP + 3.0, 21.57, PI, .5, "brass"); sign("LIFT", 45.53, YP + 2.6, -14, PI / 2, .42); sign("DECK DELI", *[(BIs[0] + BIs[2]) / 2 - .06, YP + 3.0, (BIs[1] + BIs[3]) / 2 + .1], .53 * -1, .0001) if 0 else None
[poster(x, YP + .8, -20.93, 0, f"poster{k}", text=tx) for k, (x, tx) in enumerate(((.4, "KONZERT"), (1.9, "ORGEL"), (7.6, "SAAL"), (9.1, "TANZ")))]
put("walnut", "plaza benches", box(2.4, .55, .45, [(-1.0, YP, -19.6, 0), (6.4, YP, -19.6, 0), (-13.2, YP, -8, PI / 2), (22.6, YP, 6.5, .9)]), "oak benches"); item("planters", "../plants/flowers/monstera", []) if 0 else None
# furnishing: shop, cafe, lobby
item("shop shelves", "furniture/shop-shelves", [(-31 + 2.6 * k, YP, -27.4, 0) for k in range(9)]); item("shop counter", "furniture/shop-counter", [(-9.0, YP, -24.6, -PI / 2)]); put("walnut", "shop tables", box(1.8, .9, .8, [(-28 + 4.6 * k, YP, -24.2, 0) for k in range(4)]))
BK = lambda u, v: (BI[0][0] + (BI[1][0] - BI[0][0]) * u + (BI[3][0] - BI[0][0]) * v, YP, BI[0][1] + (BI[1][1] - BI[0][1]) * u + (BI[3][1] - BI[0][1]) * v); cyaw = yawd(BI[1][0] - BI[0][0], BI[1][1] - BI[0][1])
item("cafe counter", "furniture/cafe-counter", [(*BK(.84, .55), cyaw - PI / 2)]); TBL = [(*BK(u, v), cyaw) for u, v in ((.12, .72), (.26, .72), (.4, .72), (.54, .72), (.12, .3), (.26, .3))]
item("cafe tables", "furniture/cafe-table", TBL); item("cafe chairs", "furniture/dining-chair", [(x + s * .75 * cos(cyaw), y, z - s * .75 * sin(cyaw), cyaw - s * PI / 2) for x, y, z, _ in TBL for s in (-1, 1)])
item("lobby sofas", "furniture/sofa", [(38, YP, -4.5, 0), (38, YP, 9.5, PI), (43.5, YP, 2.5, -PI / 2), (49.6, YP, 14, -PI / 2), (49.6, YP, 34, -PI / 2)]); item("lobby tables", "furniture/coffee-table", [(38, YP, 2.5 - 4.4, 0), (38, YP, 7.0, 0), (47.6, YP, 14, PI / 2)]); item("lobby armchairs", "furniture/armchair", [(34.2, YP, -1.6, PI / 2), (34.2, YP, 7.2, PI / 2), (47.0, YP, 16.6, PI), (47.0, YP, 11.4, 0)])
LF = Skin()
for i in range(15):                                     # (long arching leaves out of one pot)
    a = 2.4 * i; l, h = .35 + .3 * rnd(i, 4), .75 + .75 * rnd(i, 8); c, s = cos(a), sin(a); q = lambda r_, y, w: [(r_ * c - s * w, y, r_ * s + c * w), (r_ * c + s * w, y, r_ * s - c * w)]
    R_ = [q(.05, .5, .012), q(l * .45, .5 + h * .8, .07), q(l * .8, .5 + h, .1), q(l * 1.15, .5 + h * .86, .01)]; [LF.face([A_[0], A_[1], B_[1], B_[0]], o) for A_, B_ in zip(R_, R_[1:]) for o in ((-c * .4, 1, -s * .4), (c * .4, -1, s * .4))]
PLT = pt3([(50.4, YP, -4, 0), (50.4, YP, 20, 1), (30.6, YP, 9.6, 2), (39.9, YP, 19.4, 3)]); put("dark", "lobby plant pots", Mesh().lathe([(.2, 0), (.27, .5), (.24, .5), (.02, .46)], 12).part(at=PLT), "pot plants in the hotel's lobby"); put("leaf", "lobby plant leaves", LF.part(at=PLT, cantilever=True))
put("walnut", "hotel reception", box(7, .8, 1.1, [(34, YP, 18.6, 0)]), "the Westin's reception"); item("reception lamps", "furniture/desk-lamp", [(31.6, YP + 1.1, 18.6, 0), (36.4, YP + 1.1, 18.6, 0)])

# ================================================================ FOYERS
H = [(-10.75, -27.6), (16.8, -27.6), (30.97, -15.7), (30.97, 8.1), (14.4, 23.0), (2.0, 22.0), (-17.6, 10.5), (-23.2, -8.1), (-19.2, -21.1)]   # the hall's outer shell
HI = inset(H, 2.05)
def stair(name, C, y0, y1, a0, turn, n, about):
    """a stair curving round its middle: its flight, a white breast on either side with a handrail"""
    x, z, ri, ro = C; T = [a0 + turn * i / n for i in range(n + 1)]; P = lambda r, t: (x + r * cos(t), z + r * sin(t)); put("oak", name, flight([P(ri, t) for t in T], [P(ro, t) for t in T], y0, y1, n, .35), about)
    for nm, r, s in (("inner", ri, -1), ("outer", ro, 1)):
        S = Skin(); k = [*range(0, n, 2), n]; h = lambda i: y0 + (y1 - y0) * i / n
        for i, j in zip(k, k[1:]):
            for r_, o in ((r, -s), (r + .14 * s, s)): p, q = P(r_, T[i]), P(r_, T[j]); S.face([(p[0], max(y0, h(i) - .5), p[1]), (q[0], max(y0, h(j) - .5), q[1]), (q[0], h(j) + 1.0, q[1]), (p[0], h(i) + 1.0, p[1])], (o * cos(T[i]), 0, o * sin(T[i])))
            p, q, u, v = P(r, T[i]), P(r, T[j]), P(r + .14 * s, T[j]), P(r + .14 * s, T[i]); S.face([(p[0], h(i) + 1.0, p[1]), (q[0], h(j) + 1.0, q[1]), (u[0], h(j) + 1.0, u[1]), (v[0], h(i) + 1.0, v[1])], (0, 1, 0))
        put("vault", f"{name} {nm} breast", S.part(cantilever=True)); put("steel", f"{name} {nm} handrail", bars(.05, [[(P(r - .07 * s, T[i])[0], h(i) + .92, P(r - .07 * s, T[i])[1]) for i in k]]))
    return P, T


P1_, T1_ = stair("hall stair", S1, YP, F10, .55, 2.45, 47, "from the Plaza up to the Grand Hall: broad oak steps winding between white walls")
P2_, T2_ = stair("recital stair", S2, YP, F10, 1.95, 3.1, 47, "the stair to the Recital Hall")
put("vault", "hall stair drum", slab(Region(disc(*S1[:2], S1[2] - .75, 24)), YP - .5, F10 + 1.0, flatRoof=True), "the white drum the stair winds round")
WELLS = lambda C, T: [[(C[0], C[1])] + [(C[0] + (C[3] + .16) * cos(t), C[1] + (C[3] + .16) * sin(t)) for t in T[i:i + 12]] for i in range(0, len(T) - 1, 11)]
zN = -29.8; F10P = Region(rect(-14, zN, 31.1, 14), [(31.1, zN), (35, zN), (35, -8.7), (31.1, -8.7)], [(-14, 14), (31.1, 14), (31.1, zs(31.1) - .25), (-14, 14.01)], [(31.1, 19.2), (35, 19.2), (35, zs(35) - .25), (31.1, zs(31.1) - .25)])
F10R = F10P.within([(-14, -40), (35, -40), (35, zs(35) - .25), (-14, zs(-14) - .25)]).minus(*WELLS(S1, T1_), *WELLS(S2, T2_), rect(12.6, -30.1, 26.1, -28.1), [(-3.2, zs(-3.2) - 2.6), (19.5, zs(19.5) - 2.6), (19.5, 40), (-3.2, 40)], SHC)
put("oak", "foyer 10 floor", slab(F10R, F10 - .5, F10, walked=True), "the lower foyer under the hall's hull: oak floors")
for nm, C, T, P in (("hall stair", S1, T1_, P1_), ("recital stair", S2, T2_, P2_)):
    R_ = [C[3] + .1]; pts = [P(C[3] + .12, t) for t in T[:-6]]; end = [P(C[2] - .1, T[-1]), P(C[2] - .1, T[-1])][:1]
    rail(nm + " well rail", [[(x, F10, z) for x, z in pts[::3] + pts[-1:]], [(P(r, T[0])[0], F10, P(r, T[0])[1]) for r in (0.05, C[3] + .1)], [(P(r, T[-1])[0], F10, P(r, T[-1])[1]) for r in (0.05, C[2] - .15)]])
# the two stairs beside the hall: north-east and south-east, dog-legs climbing west and back
NEF = [rect(31.5, zN, 35, -22.8), [(22.5, -22.8), (35, -22.8), (35, -15.7), (30.97, -15.7)]]; SEF = [[(14.4, 23.0), (30.97, 8.1), (35, 8.1), (35, 24.4), (14.4, 24.4)], [(25.5, 24.4), (35, 24.4), (35, zs(35) - .25), (25.5, zs(25.5) - .25)]]
STRIP = rect(30.97, -15.7, 35, 8.1); BAR = rect(35, -15.7, 45.6, 19.2); NEX = [(16.8, -27.6), (22.5, -22.8), (22.5, zN), (16.8, zN)]; SEX = [(14.4, 23.0), (19.5, 18.41), (19.5, 24.4), (14.4, 24.4)]
for y, cells, nm in ((F12, NEF + SEF, "12"), (F13, NEF + SEF + [STRIP, BAR], "13"), (F15, NEF + SEF + [STRIP], "15"), (F17, NEF + SEF + [STRIP], "17")): put("oak", f"foyer {nm} floor", slab(Region(*cells).minus(*([rect(31.1, -8.7, 45.6, 19.2)] if y == F12 else []), SHC), y - .3, y, walked=True), f"the foyer at the {nm}th floor's doors")
put("oak", "foyer 16 landings", slab(Region(NEX, SEX), F16 - .25, F16, walked=True), "half-landings with doors of their own")
LEV = [(F10, F12, 21, 21), (F12, F13, 16, 15), (F13, F15, 17, 17), (F15, F17, 17, 15)]
for nm, x0, z0 in (("north-east", 22.5, zN), ("south-east", 16.5, 24.4)):
    W_ = 3.1; za, zb = (z0, z0 + 3.4) if nm[0] == "n" else (z0 + 3.4, z0)   # (the first flight on the outer side, the second beside the hall)
    if nm[0] == "s": W_ = 3.0
    xa, xb = x0 + 3, x0 + 9; rl = []
    for y0, y1, n1, n2 in LEV:
        ym = y0 + (y1 - y0) * n1 / (n1 + n2) if y1 < F17 else F16; k = f"{nm} stair {round(y0)}"
        put("oak", k + " a", flight(line((xb, za), (xa, za), n1), line((xb, za + W_), (xa, za + W_), n1), y0, ym, n1), "the grand foyer's oak stairs beside the hall" if y0 == F10 else None)
        put("oak", k + " b", flight(line((xa, zb), (xb, zb), n2), line((xa, zb + W_), (xb, zb + W_), n2), ym, y1, n2)); put("oak", k + " landing", box(3, 6.5, .28, [(x0 + 1.5, ym - .28, z0 + 3.25, 0)], walked=True))
        for z in (za + .08, za + W_ - .08): rl.append([(xb, y0, z), (xa, ym, z)])
        for z in (zb + .08, zb + W_ - .08): rl.append([(xa, ym, z), (xb, y1, z)])
        rl.append([(x0 + .08, ym, z0 + .1), (x0 + .08, ym, z0 + 6.4)]) if ym != F16 else None
        rl.append([(x0 + .1, ym, za + (.08 if nm[0] == "n" else W_ - .08)), (xa, ym, za + (.08 if nm[0] == "n" else W_ - .08))])
        if ym != F16: rl.append([(x0 + .1, ym, zb + (W_ - .02 if nm[0] == "n" else .02)), (xa, ym, zb + (W_ - .02 if nm[0] == "n" else .02))])
        rl.append([(xb + .05, y1, za + .1), (xb + .05, y1, za + W_ - .1)]) if y1 == F17 else None
        e = z0 + 6.55 if nm[0] == "n" else z0 - .05; rl.append([(x0 + .2, y1, e), (xb, y1, e)])
    rail(nm + " stair rails", rl, "slender steel rails with an oak handrail")
rail("foyer edge rails", [[(25.6, y, 31.0), (25.6, y, zs(25.6) - 1.0)] for y in (F12, F13, F15, F17)] + [[(14.5, y, 23.1), (14.5, y, 24.3)] for y in (F12, F13, F15, F16, F17)] + [[(14.5, F16, 24.35), (16.5, F16, 24.35)], [(16.9, F16, -27.8), (16.9, F16, zN + .1), (22.5, F16, zN + .1)]])
# walls round the foyers
wall("plaster", "foyer east wall", (35, zN), (35, zs(35) - .25), F10 - .5, 70.4, .3, [(-26.75 - zN, -24.85 - zN, y, y + 2.35) for y in (F10, F12, F13, F15, F17)] + [(-9 - zN, 13 - zN, F13, F13 + 3.9), (-8.7 - zN, 19.2 - zN, F10 - .6, 55.6)] , "the hotel's flank: white plaster", side=-1)
wall("plaster", "recital west wall", (31.1, -8.7), (31.1, 19.2), F10 - .5, 55.6, .3, [(22.6, 24.6, F10, F10 + 2.4)], "the Recital Hall's box", side=-1); [DOORS.append((31.25, F10, z, PI / 2, 2.0, 2.4, "flush")) for z in (14.9,)]
for nm, a, b in (("recital north wall", (45.6, -8.7), (31.1, -8.7)), ("recital east wall", (45.6, 19.2), (45.6, -8.7)), ("recital south wall", (31.1, 19.2), (45.6, 19.2))): wall("plaster", nm, a, b, F10 - .5, 55.6, .3, side=-1)
wall("plaster", "foyer west wall", (-14, zs(-14) - .25), (-14, zN), F10 - .5, 47.9, .3, side=-1)
put("plaster", "foyer roof", slab(Region(*NEF, *SEF, STRIP, NEX, SEX, rect(22.5, zN, 31.5, -22.8), [(16.5, 24.4), (25.5, 24.4), (25.5, zs(25.5) - .25), (16.5, zs(16.5) - .25)]).minus(SHC), 70.4, 70.8, flatRoof=True))
for nm, a, b in (("bar north wall", (45.6, -15.7), (35, -15.7)), ("bar east wall", (45.6, 19.2), (45.6, -15.7)), ("bar south wall", (35, 19.2), (45.6, 19.2))): wall("plaster", nm, a, b, 55.6, 60.6, .3, side=-1)
put("plaster", "bar ceiling", slab(Region(BAR), 60.6, 60.9, flatRoof=True)); put("counter", "foyer bar", box(1.0, 9, 1.12, [(41.5, F13, 1.8, 0)], flatRoof=True), "the Greve foyer's bar"); put("walnut", "foyer bar back", box(.5, 9, 2.3, [(44.9, F13, 1.8, 0)]))
item("foyer tables", "furniture/cafe-table", [(x, F13, z, 0) for x, z in ((37.4, -12), (37.4, -8.4), (37.4, 13), (41, 14.8), (41, -12.8))] + [(33.4, F10, z, 0) for z in (-14, -11.4)] + [(20, F10, 20, 0), (24, F10, 17, 0)])
item("bar stools", "furniture/bar-stool", [(40.5, F13, -2 + 1.3 * k, 0) for k in range(7)])
FL = [(x + dx * .7, y - .75, z + dz * .7) for y, spots in ((47.9, ((14, -23), (18, -7), (12, 8), (22, 13), (-8, 0), (26, 22))), (F13 - .3, ((28, -20), (29, 14), (30, 28))), (F15 - .3, ((28, -20), (29, 14), (30, 28), (33, -4), (40, -11))), (60.6, ((37.4, -9), (41.5, 13), (43, -5))), (F17 - .3, ((28, -20), (29, 14), (30, 28), (33, -4))), (70.4, ((28, -20), (29, 14), (30, 28), (33, -4)))) for x, z in spots for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
put("lamp", "foyer lamps", globe.part(at=pt3([(*p, 0) for p in FL]), cantilever=True)); put("steel", "foyer lamp rods", bars(.012, [[(x, y + .4, z), (x, y + .75, z)] for x, y, z in FL]))

[spots(y, x0, z0, x1, z1, n, 30 + k, ok) for k, (y, x0, z0, x1, z1, n, ok) in enumerate(((47.9, -10, -26, 30, 20, 190, lambda x, z: Region(H).has(x, z)), (60.6, 35.4, -15.4, 45.4, 19, 90, lambda x, z: True), *[(y - .3, 31.2, -15, 34.8, 8, 26, lambda x, z: True) for y in (F15, F17, 70.7)], *[(y - .3, 26.2, 24.6, 34.8, 33, 22, lambda x, z: z < zs(x) - .5) for y in (F12, F13, F15, F17, 70.7)], *[(y - .3, 23, -22.6, 34.8, -16, 22, lambda x, z: x > 31.4) for y in (F12, F13, F15, F17, 70.7)]))]
SPOT[:] = [s for s in SPOT if not (35.6 < s[0] < 38.3 and -27.1 < s[2] < -24.5)]
cove([(45.3, 18.9), (35.3, 18.9)], 60.6, .8); cove([(35.3, -15.4), (45.3, -15.4), (45.3, 18.9)], 60.6, .8)
# the bar: shelves and bottles; the cloakrooms; seats and posters
SHV = [F13 + .95 + .42 * k for k in range(4)]; put("walnut", "bar shelves", box(.32, 8.6, .04, [(44.5, y, 1.8, 0) for y in SHV])); bott = Mesh().lathe([(.04, 0), (.04, .19), (.014, .25), (.014, .31)], 6); BT = [(44.5 + .06 * (i % 2), y + .04, -2.3 + .19 * i + .04 * rnd(i, k), 0) for k, y in enumerate(SHV) for i in range(44) if rnd(i, k + 3) > .22]
for k in range(3): put(("bottle", "amber", "paper")[k], f"bar bottles {k + 1}", bott.part(at=pt3(BT[k::3])), "bottles behind the bar" if not k else None)
put("steel", "bar taps", bars(.05, [[(41.5, F13 + 1.12, z), (41.5, F13 + 1.5, z), (41.75, F13 + 1.5, z)] for z in (-1, .2, 4)])); sign("BAR", 45.27, F13 + 2.75, 1.8, -PI / 2, .5, "brass")
item("bar sofas", "furniture/sofa", [(36.2, F13, 16.4, PI / 2), (43.9, F13, -9.6, -PI / 2), (43.9, F13, -12.4, -PI / 2)]); item("bar tables 2", "furniture/cafe-table", [(39.4, F13, z, 0) for z in (-9.4, 10.6, 16.4)] + [(43.6, F13, 11.4, 0)]); item("bar chairs", "furniture/dining-chair", [(39.4 + s * .75, F13, z, s * -PI / 2) for z in (-9.4, 10.6, 16.4) for s in (-1, 1)])
put("counter", "cloakroom counters", box(.8, 9, 1.05, [(-9.6, F10, -14.5, 0), (-9.6, F10, -2.0, 0)], flatRoof=True), "the cloakrooms along the lower foyer's west wall"); put("steel", "cloakroom rails", bars(.045, [[(x, F10 + 1.75, z0), (x, F10 + 1.75, z1)] for x in (-12.8, -11.8) for z0, z1 in ((-18.8, -10.2), (-6.3, 2.3))] + [[(x, F10, z), (x, F10 + 1.75, z)] for x in (-12.8, -11.8) for z in (-18.8, -14.5, -10.2, -6.3, -2, 2.3)]))
coat = Mesh().box(0, 0, .12, .42, .75, 1.7); CT = [(x, F10, z0 + .3 + .24 * i, 0) for x in (-12.8, -11.8) for z0 in (-18.8, -6.3) for i in range(34) if rnd(i, z0 * x) > .45]; [put(lk, f"coats {k + 1}", coat.part(at=pt3(CT[k::3]), cantilever=True)) for k, lk in enumerate(("dark", "coat", "shutter"))]
sign("GARDEROBE", -13.68, F10 + 2.35, -14.5, PI / 2, .34); sign("GARDEROBE", -13.68, F10 + 2.35, -2, PI / 2, .34); sign("KLEINER SAAL", 31.07, F10 + 2.7, 14.9, -PI / 2, .36); put("walnut", "foyer benches", box(.6, 3, .45, [(30.2, F10, 8, 0), (30.2, F10, 2, 0)] + [(34.4, y, z, 0) for y in (F15, F17) for z in (-10, 2)]), "oak benches")
for k, tx in enumerate(("KONZERT", "ORGEL", "TANZ")): poster(31.1, F10 + .8, 10.6 - 1.5 * k, -PI / 2, f"poster{k}", text=tx)
for y, n in ((F12, "12"), (F13, "13"), (F15, "15"), (F17, "17")): sign(n, 34.96, y + 1.6, 29.0, -PI / 2, .8); sign(n, 34.96, y + 1.6, -20.6, -PI / 2, .8)

# ================================================================ THE GRAND HALL
m = lambda px, py: ((px - 686) / 26.28, -27.6 + (py - 102) / 26.28)      # (read off the plan of level 16)
hc = Region(H); put("hull", "hall hull", slab(hc, 47.9, 50.01, flatRoof=True), "the hall's own floor, on springs: its hull is the lower foyer's ceiling")
edges = lambda P: list(zip(P, P[1:] + P[:1])); eN, eNE, eE, eSE, eS1, eS, eW1, eW, eNW = range(9)
HOLO = {eNE: [(10.6, y) for y in (F10 + 99, F12, F13, F15, F17)][1:] + [(3.6, F16)], eE: [(11.7, F13), (11.7, F15), (11.7, F17)], eSE: [(9.0, y) for y in (F12, F13, F15, F17)] + [(19.0, F16)]}
for i, (a, b) in enumerate(edges(H)): wall("plaster", f"hall outer wall {i + 1}", a, b, 50.01, 72.4, .3, [door(a, b, s, y, 1.8, 2.12) for s, y in HOLO.get(i, ())], "the hall's outer shell, white, with its doors to the foyers" if not i else None, side=1)
def on(i, x):
    """how far along the hall's inner wall i the point nearest x lies"""
    a, b = edges(HI)[i]; l = math.dist(a, b); return ((x[0] - a[0]) * (b[0] - a[0]) + (x[1] - a[1]) * (b[1] - a[1])) / l
sf = (1.35, 8.0); sn = (-.522, .853); s_in = (sf[0] + sn[0] * 9.8, sf[1] + sn[1] * 9.8)
HOLI = {eN: [(on(eN, (5.3, 0)), F12, 2.0), (on(eN, (-2, 0)), F13, 2.0), (on(eN, (1, 0)), F15, 2.0), (on(eN, (-3, 0)), F16, 1.8), (on(eN, (-7.4, 0)), F17, 1.8)], eNE: [(8.4, F15, 2.0), (8.4, F17, 1.8)], eE: [(9.8, F13, 2.4), (9.8, F15, 2.0), (9.8, F17, 1.8)], eSE: [(8.6, F15, 2.0), (8.6, F17, 1.8)],
        eS: [(on(eS, s_in), F12, 2.0), (on(eS, (-7, 15)), F13, 2.0), (on(eS, (-9, 14)), F15, 2.0), (on(eS, (-6, 16)), F16, 1.8), (on(eS, (-1, 18)), F17, 1.8)], eW1: [(7, F16, 1.8), (9.5, F17, 1.8)]}
for i, (a, b) in enumerate(edges(HI)): wall("milled", f"hall wall {i + 1}", a, b, 50.01, 72.4, .25, [door(a, b, s, y, w, 2.12) for s, y, w in HOLI.get(i, ())], "the white skin: ten thousand gypsum-fibre panels milled in a pattern of shells" if not i else None, side=-1)
RG = Region(inset(H, .3)).minus(inset(HI, -.25))
for y, nm in ((F12, "12"), (F13, "13"), (F15, "15"), (F16, "16"), (F17, "17")): put("oak", f"hall gallery {nm}", slab(RG, y - .2, y, walked=True), "the passage round the hall between its two shells" if nm == "12" else None)
put("dark", "hall gallery lid", slab(RG, 69.6, 69.8, flatRoof=True))
CX, CZ = 2.0, -4.9                                      # under the reflector
# ---- the stage
P1 = rounded([m(1115, 418), m(500, 418), m(392, 560), m(362, 690), m(400, 840), m(850, 1115)], 3.4, 5); FRONT = [(3.1, -15.7), (4.6, -11), (4.9, -6), (3.9, -.5), (1.2, 5.0), (-.6, 7.3)]
SP = Region(*[t for p, q in zip([*P1], [*P1[1:], P1[0]]) for t in [clip([(CX - 4, CZ), p, q], [(-14, -16), (3.1, -15.7), (4.6, -11), (4.9, -6), (3.9, -.5), (1.2, 5.0), (-.6, 7.3), (-14, 4)])] if t])
Yst = 50.46; put("stage", "stage", slab(SP, 50.01, Yst, walked=True), "the stage of Oregon pine, nearly in the middle")
for k in range(4):
    r0, r1 = 5.6 + 1.5 * k, 5.6 + 1.5 * (k + 1) if k < 3 else 16; sec = [[(CX - 1.0 + r * cos(t), CZ + r * sin(t)) for r, t in ((r0, t0), (r1, t0), (r1, t0 + .165), (r0, t0 + .165))] for t0 in [1.95 + .165 * i for i in range(15)]]
    put("stage", f"stage tier {k + 1}", slab(Region(*[q for c in SP.C for s in sec for q in [clip(s, c)] if q]), Yst + .02, Yst + .26 * (k + 1), walked=True), "the orchestra's rising tiers" if not k else None)
put("stage", "stage step", slab(Region(*[clip([a, b, (b[0] + .45, b[1] + .05), (a[0] + .45, a[1] + .05)], rect(-14, -15.6, 9, 9)) for a, b in zip(FRONT[1:-1], FRONT[2:-1])]), 50.01, 50.24, walked=True))
# ---- the terraces
cutby = lambda K, a, b, keep: next(q for q in halves([tuple(p) for p in Region(K).C[0]], a, b) if q and Region(q).has(*keep))
Jl, Ml = [m(1010, 298), m(1200, 510)], [m(822, 1176), m(1068, 1020)]
AB = [m(866, 300), m(858, 440), m(842, 565), m(770, 830), m(690, 1010), m(655, 1090)]
BOWL = cutby(cutby(cutby(HI, m(1115, 418), m(500, 418), (6, -5)), m(400, 840), m(850, 1115), (6, -5)), *Jl, (6, -5)); BOWL = cutby(BOWL, *Ml, (6, -5))
Rl = [m(890, 190), m(1215, 442), m(1262, 540), m(1262, 770), m(1228, 935), m(1135, 1100), m(1010, 1222)]; RING = rounded(Rl, 2.4)
Qr = [m(960, 268), m(880, 280), m(620, 312), m(410, 352), m(330, 430), m(258, 640), m(258, 700), m(325, 870), m(400, 1000), m(800, 1165), m(1010, 1240)]
Tl = [m(790, 222), m(560, 285), m(345, 345), m(292, 420), m(212, 660), m(214, 720), m(275, 870), m(372, 1040), m(520, 1130), m(780, 1228), m(1040, 1290)]
far = lambda P, d: rounded(inset(P, d), 1.6)
HF = cutby(HI, *Jl, (0, 0)); I13 = cutby(HI, *Ml, (0, 0)); Ksq = cutby(HI, m(890, 190), m(1215, 442), (0, 0)); Kn = cutby(HI, m(1010, 1222), m(1052, 1290), (0, 5))
US = inset(HI, 4.05); UP_ = [((US[0][0] + US[1][0]) / 2 + 5.5, US[1][1]), US[1], US[2], US[3], US[4], ((US[4][0]) - 1.2, US[4][1] - .1)]; WL = inset(HI, 2.25); XWl = [(1.2, WL[0][1]), WL[0], WL[8], WL[7], WL[6], (WL[5][0] - .8, WL[5][1] - .45)]
def way_gap(L, *P, w=1.02, h=F12 + 2.22):
    """where the ways in pass under a terrace's front"""
    T = lengths(L)[-1]; return [(s - w, s + w, h) for p in P for s in [min((T * i / 2000 for i in range(2001)), key=lambda s: math.dist(at_s(L, s)[0], p))]]


sX = lambda d: (sf[0] + sn[0] * d, sf[1] + sn[1] * d); LF, LI = offset([m(1115, 418), m(480, 418)], .924 * 4), offset([m(415, 849), m(850, 1115)], .924 * 4)
TER = {                                                 # name: (terrace, wall down to, gap in it, ends closed, aisles, parapet from..to, about)
    "stalls": (Terrace(AB, 11, 50.01, .3, BOWL, side=-1, gang=.924, top=53.31, t=0), None, None, (0, 0), (.42, .70), None, "blocks A and B, the stalls"),
    "block E": (Terrace(offset(AB, -.924 * 12), 4, 53.76, .45, BOWL, side=-1, top=55.71, t=.6), 50.01, None, (0, 0), (.42, .70), None, "block E behind them; its gangway leads out under block K"),
    "block C": (Terrace(rounded([m(905, 418), m(925, 470), m(1045, 625)], 1.5), 5, 52.3, .42, BOWL, side=-1, gang=.3), 50.01, None, (1, 1), (), (0, None), "block C, a raised prow"),
    "block D": (Terrace(rounded([m(735, 1010), m(780, 985), m(955, 880)], 1.2), 5, 52.0, .42, BOWL, side=1, gang=.3), 50.01, None, (1, 1), (), (0, None), "block D, a raised prow"),
    "ring 13": (Terrace(P1, 4, 54.0, .405, HI, gang=.02), 50.01, way_gap(P1, (5.3, -15.6), sf), (0, 0), (.16, .335, .5, .635, .82), (0, None), "blocks F, G and I round the stage"),
    "block F": (Terrace(LF, 2, 55.62, .405, HF), 50.4, way_gap(LF, (5.3, LF[0][1])), (0, 1), (.40,), None, None),
    "block I": (Terrace(LI, 2, 55.62, .405, I13), 50.4, way_gap(LI, sX(3.7)), (1, 0), (.40,), None, None),
    "block J": (Terrace(Jl, 3, 56.43, .4, HI, side=-1, gang=.3), 50.01, None, (0, 1), (.5,), (2.6, None), "block J"),
    "block M": (Terrace(Ml, 3, 56.43, .4, HI, side=1, gang=.3), 50.01, None, (0, 1), (.5,), (2.4, None), "block M"),
    "block K": (Terrace(offset(rounded([m(1216, 470), m(1262, 545), m(1262, 770), m(1228, 935), m(1200, 985)], 2.0), .924 * 2), 2, 59.31, .45, HI, side=-1, gang=.02), None, None, (1, 1), (.3, .68), (0, None), "block K's front rows"),
    "ring 15 east": (Terrace(RING, 4, 60.21, .45, HI, side=-1), None, None, (1, 1), (.13, .3, .46, .62, .78, .92), (0, None), "blocks R, K and L"),
    "ring 15 west": (Terrace(rounded(Qr, 1.8), 3, 60.0, .45, Kn and clip(Kn, Ksq)), None, None, (1, 1), (.09, .27, .42, .56, .7, .86), (0, None), "blocks Q, P and N"),
    "ring 16": (Terrace(rounded(Tl, 1.6), 2, 63.91, .45, HI, t=.24), None, None, (1, 1), (.2, .4, .56, .74), (0, None), "blocks T, O and V"),
    "ring 17 east": (Terrace(rounded(UP_, 2.4), 3, 65.89, .45, HI, side=-1), None, None, (1, 1), (.17, .37, .6, .82), (0, None), "blocks U, S and Y"),
    "ring 17 west": (Terrace(rounded(XWl, 1.8), 1, F17, 0, HI, t=.28), None, None, (1, 1), (.18, .5, .8), (0, None), "blocks X, W and Z, one row under the ceiling"),
}
SEATS, TRD = [], []
for nm, (T, down, gp, ends, ais, par, about) in TER.items():
    put("oakhall", nm + " floor", T.floor().part(walked=True, cantilever=True), about)
    if nm != "stalls": put("milled", nm + " shell", T.body(down, gp, ends).part(cantilever=True))
    if par: L_ = lengths(T.L)[-1]; put("milled", nm + " parapet", T.parapet(lo=par[0], hi=par[1] or L_).part(cantilever=True)); q = offset(part_line(T.L, *par) if par[0] or par[1] else T.L, -T.s * .16)
    if par:
        ql = lengths(q)[-1]; np_ = 28 if nm == "ring 17 west" else 1
        for c in range(np_):
            u = part_line(q, ql * c / np_, ql * (c + 1) / np_); ul = lengths(u)[-1]; k = max(1, round(ul / 1.8)); put("steel", nm + " rail" + (f" {c + 1}" if np_ > 1 else ""), bars(.04, [[(x, T.y0 + 1.02, z) for x, z in u]] + [[(x, T.y0 + .78, z), (x, T.y0 + 1.02, z)] for x, z in [at_s(u, ul * i / k)[0] for i in range(1 + k)]]))
    if par and nm.startswith(("ring 15", "ring 16", "ring 17", "block K")):       # (its open ends railed)
        rail(nm + " ends", [[(p[0], T.y[k], p[1]) for k in range(T.n + 1) for p in (T.O[k][i], T.O[k + 1][i]) if Region(T.K).has(*p)] for i in (0, -1)], h=1.0)
KPX = {"stalls": lambda x, z: Region([m(870, 380), m(925, 470), m(1045, 625), m(1190, 470), m(1100, 300)], [m(700, 1050), m(780, 960), m(955, 880), m(1010, 990), m(850, 1120)]).has(x, z), "block E": lambda x, z: False, "ring 17 west": lambda x, z: hyp(x + 18.6, z) < 1.6,}
for nm, (T, down, gp, ends, ais, par, about) in TER.items():
    s = T.seats(ais, w=.62, skip=KPX.get(nm)); SEATS += s; TRD += [q for q in T.treads(ais) if (not T.K or Region(T.K).has(q[0], q[2])) and not (KPX.get(nm) and KPX[nm](q[0], q[2]))] if T.rise > .35 else []
    print(f"  {nm}: {len(s)} seats")
put("oakhall", "aisle steps", box(1.05, .32, .21, [(x, y, z, a) for x, y, z, a in TRD], walked=True), "half steps in the aisles"); put("light", "aisle lights", box(.9, .02, .03, [(x + 0, y + .155, z, a) for x, y, z, a in TRD]))
# ---- the ways in at the 12th floor, under the terraces, and out of block E
def way(name, a, b, w, y0, y1, h, n=9, run=.32):
    """a passage a -> b of width w between two walls under a ceiling, going down n steps from y0 to y1 at its far end"""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n_ = (-d[1], d[0]); P = lambda s, o: (a[0] + d[0] * s + n_[0] * o, a[1] + d[1] * s + n_[1] * o); s0 = L - n * run - .5
    put("oak", name + " floor", slab(Region([P(0, -w / 2), P(s0, -w / 2), P(s0, w / 2), P(0, w / 2)]), 50.01, y0, walked=True), "the way to the stalls, under the terraces")
    put("oak", name + " steps", flight([P(s0 + run * (n - i), -w / 2) for i in range(n + 1)], [P(s0 + run * (n - i), w / 2) for i in range(n + 1)], y1, y0, n, 9))
    for s in (-1, 1): k = math.ceil(L / .7); put("plaster", f"{name} wall {'left' if s < 0 else 'right'}", box(L / k, .12, y0 + h - 50.01, [(P(L * (i + .5) / k, 0)[0] + n_[0] * s * (w / 2 + .06), 50.01, P(L * (i + .5) / k, 0)[1] + n_[1] * s * (w / 2 + .06), yawd(*d)) for i in range(k)]))
    put("plaster", name + " ceiling", slab(Region([P(0, -w / 2 - .12), P(L, -w / 2 - .12), P(L, w / 2 + .12), P(0, w / 2 + .12)]), y0 + h, y0 + h + .1, flatRoof=True))


way("way north", (5.3, HI[0][1]), (5.3, -15.62), 2.0, F12, 50.01, 2.15); way("way south", s_in, sf, 2.0, F12, 50.01, 2.15)
a, b = edges(HI)[eE]; put("oak", "block K lobby steps", flight(line((a[0] - 1.6, a[1] + 8.4), (a[0], a[1] + 8.4), 4), line((a[0] - 1.6, a[1] + 11.2), (a[0], a[1] + 11.2), 4), 55.71, F13, 4, .7))
for i, s, y in ((eN, on(eN, (1, 0)), F15), (eS, on(eS, (-9, 14)), F15)): a, b = edges(HI)[i]; p, d = at_s([a, b], s); put("oak", f"ring 15 step {i}", {**box(2.2, .6, .33, [(p[0] - d[1] * .3, y - .66, p[1] + d[0] * .3, yawd(*d))]), "walked": True})
for nm, L_, y1 in (("J", Jl, 60.0), ("M", Ml, 60.0)):         # behind J and M the hull is closed up to the terraces over them, and beside them to the hall's wall
    d = -1 if nm == "J" else 1; q = offset(L_, d * (.924 * 3 + .3)); e = ((L_[1][0] - L_[0][0]) / math.dist(*L_), (L_[1][1] - L_[0][1]) / math.dist(*L_)); wall("milled", f"block {nm} back", (q[0][0] - e[0] * .2, q[0][1] - e[1] * .2), (q[1][0], q[1][1]), 55.6, 59.7, .2)
    t = L_[1]; wall("milled", f"block {nm} flank", t, (HI[3][0], t[1]), 50.01, 59.7, .2)
put("oakhall", "block K lobby", slab(Region([Jl[1], (HI[2][0], Jl[1][1]), (HI[3][0], Ml[1][1]), Ml[1]]).minus(BOWL), 50.01, 55.71, walked=True), "the lobby behind block E, under block K")
# ---- one seat, two thousand times
def strut(M, x, z, w, l, y0, y1, top=False):
    """a box without its foot, or its top either"""
    n = len(M.V); M.F += [(n + 4, n + 7, n + 6), (n + 4, n + 6, n + 5)] if top else []; M.V += [(x + sx * w / 2, y, z + sz * l / 2) for y in (y0, y1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M.F += [f for i in range(4) for j in [(i + 1) % 4] for f in ((n + i, n + 4 + i, n + 4 + j), (n + i, n + 4 + j, n + j))]
seat = Mesh(); strut(seat, 0, .02, .47, .46, .38, .49, True); seat.rings([[(sx * w, y, z + sz * .045) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, w in ((.40, -.22, .23), (.82, -.27, .235), (.96, -.3, .15))]); strut(seat, 0, -.02, .34, .1, 0, .38)
arms = Mesh(); strut(arms, .3, .0, .045, .42, .02, .61, True)
put("seat", "hall seats", seat.part(at=pt3(SEATS)), f"{len(SEATS)} seats in grey-beige wool"); put("walnut", "hall seat arms", arms.part(at=pt3(SEATS)))
# ---- the ceiling: a tent drawn up to a stalk, the reflector hanging from it
prf = [(1.3, 77.7), (1.9, 78.2), (2.7, 77.9), (3.8, 76.7), (5.4, 74.7), (7.6, 72.9), (10.2, 71.5), (13.2, 70.6), (15.6, 70.25)]; N_ = 48
circ = lambda r, y: [(CX + r * cos(2 * PI * i / N_), y, CZ + r * sin(2 * PI * i / N_)) for i in range(N_)]
def hit(t):
    for a, b in edges(HI):
        dx, dz, ex, ez = cos(t), sin(t), b[0] - a[0], b[1] - a[1]; D_ = dx * -ez + ex * dz
        if abs(D_) > 1e-9:
            rx, rz = a[0] - CX, a[1] - CZ; s = (rx * -ez + ex * rz) / D_; u = (dx * rz - dz * rx) / D_
            if s > 0 and -1e-6 <= u <= 1 + 1e-6: return s
rim = [(CX + (hit(2 * PI * i / N_) + .1) * cos(2 * PI * i / N_), 70.2, CZ + (hit(2 * PI * i / N_) + .1) * sin(2 * PI * i / N_)) for i in range(N_)]
put("milled", "hall ceiling", Skin().rings([circ(*p) for p in prf] + [rim], out=lambda p: (0, -1, 0) if hyp(p[0] - CX, p[2] - CZ) > 2 else (CX - p[0], 0, CZ - p[2]), loop=True).part(cantilever=True), "the ceiling, drawn up like a tent round the reflector's stalk")
rfl = [(1.3, 77.7), (1.25, 74.5), (1.4, 72.2), (1.9, 70.3), (3.0, 68.7), (4.9, 67.5), (7.0, 66.85), (7.5, 66.6), (7.3, 66.4), (5.2, 65.9), (2.6, 65.55), (.02, 65.45)]
put("milled", "reflector", Skin().rings([circ(*p) for p in rfl], out=lambda p: (p[0] - CX, .8 if p[1] > 66.6 else -3, p[2] - CZ), loop=True).part(cantilever=True, flatRoof=True), "the great reflector, 15 m across, with the organ's echo division in it")
put("light", "reflector lights", Mesh().lathe([(.16, -.02), (.16, .06)], 12).part(at=pt3([(CX + r * cos(t), 65.46 + .0095 * r * r, CZ + r * sin(t), 0) for r, n in ((2.4, 5), (5.0, 9)) for t in [2 * PI * i / n + r for i in range(n)]]), cantilever=True))
HL = [(x, y, z) for r, n, yy in ((9.2, 26, 71.0), (12.0, 32, 69.9), (15.0, 40, 69.3)) for i in range(n) for t in [2 * PI * i / n + r] for x, z, y in [(CX + r * cos(t) * 1.05, CZ + r * sin(t), yy)] if Region(inset(HI, .6)).has(x, z)]
UL = [(x, T.under(x, z) - .55 if nm != "ring 17 west" else F17 - .85, z) for nm in ("ring 15 east", "ring 15 west", "ring 16", "ring 17 east") for T in [TER[nm][0]] for L_ in [offset(T.L, T.s * 1.7)] for s in [i * 2.6 + .8 for i in range(int(lengths(L_)[-1] / 2.6))] for x, z in [at_s(L_, s)[0]] if Region(inset(HI, .4)).has(x, z)]
put("lamp", "hall lamps", globe.part(at=pt3([(*p, 0) for p in HL + UL]), cantilever=True), "a thousand hand-blown globes (a few hundred here)"); put("steel", "hall lamp rods", bars(.012, [[(x, y + .4, z), (x, y + 2.2, z)] for x, y, z in HL], caps=False))
# ---- the organ
PR = ((.06, 1.9), (.075, 2.6), (.09, 3.4), (.11, 4.4), (.135, 5.6), (.165, 7.0), (.2, 8.6)); pipe = []
for r_, h in PR:                                        # (a conical foot, the body; before it the mouth, dark under its lip)
    hexa = lambda q, y: [(q * cos(PI * i / 3), y, q * sin(PI * i / 3)) for i in range(6)]; P_ = Skin().rings([hexa(.02, 0), hexa(r_, .8), hexa(r_, h)], out=lambda m: (m[0], 0, m[2]), loop=True); P_.face(hexa(r_, h), (0, 1, 0)); w = r_ * .42; f = r_ * .866 + .006
    pipe.append((P_, Skin().face([(-w, .85, f), (w, .85, f), (w * .8, .85 + r_ * 1.7, f), (-w * .8, .85 + r_ * 1.7, f)], (0, 0, 1))))
PIP = [[] for _ in PR]; MOUTH = []; ORG = inset(HI, .3); OL = [(ORG[0][0] + 5.5, ORG[0][1]), ORG[0], ORG[8], ORG[7], tuple(u + .3 * (v - u) for u, v in zip(ORG[7], ORG[6]))]
def ranks(L, y, lo, hi, period=1.9, top=None):
    """pipes shoulder to shoulder along a line, their heights swinging up and down in fields, a second row of smaller ones in the gaps behind"""
    T, s, i = lengths(L)[-1], .1, 0
    while s < T - .15:
        v = abs(((s / period + .5) % 1) - .5) * 2; k = round(lo + (hi - lo) * (1 - v) ** .8); r_ = PR[k][0]; p, d = at_s(L, s + r_); a_ = math.atan2(-d[1], d[0]); PIP[k].append((p[0], y, p[1], a_)); s += 2 * r_ + .025; i += 1
        if i % 2: p, d = at_s(L, min(T, s)); PIP[max(0, k - 2)].append((p[0] + d[1] * .2, y, p[1] - d[0] * .2, a_))
ranks(OL, 61.36, 2, 6, 3.6)                                  # (up the back wall, past the upper terraces, to under the ceiling)
qb = offset(part_line(rounded(Qr, 1.8), 6.5, lengths(rounded(Qr, 1.8))[-1] * .62), .55)
HIT = [s for s in [.2 * i for i in range(int(lengths(qb)[-1] / .2))] if any(abs(q[1] - 55.68) < 1 and math.dist(at_s(qb, s)[0], (q[0], q[2])) < .5 for q in SEATS)]; qb = part_line(qb, max(HIT) + .3)   # (it begins where the rows of seats leave the wall)
ql, qr = offset(qb, -.4), offset(qb, .25); put("milled", "organ chest", slab(Region(*[[ql[i], ql[i + 1], qr[i + 1], qr[i]] for i in range(len(qb) - 1)]), 50.01, 55.5, flatRoof=True), "the wind chest behind the last row, on which the lower front stands"); ranks(qb, 55.5, 0, 2, 3.8)   # (the lower front, between the last row round the stage and the terrace over it)
ranks([(p[0], p[1]) for p in OL], 66.1, 0, 3, 3.6)
PIP = [[p for p in P if not any(math.hypot(p[0] - d[0], p[2] - d[2]) < d[4] / 2 + .75 and p[1] < d[1] + d[5] and p[1] + h > d[1] - .1 for d in DOORS) and not any(abs(p[1] - s[1]) < 1 and math.hypot(p[0] - s[0], p[2] - s[2]) < .42 for s in SEATS)] for P, (_, h) in zip(PIP, PR)]   # (none before a door or through a seat)
for k, P in enumerate(PIP): put("tin2" if k % 2 else "tin", f"organ pipes {k + 1}", pipe[k][0].part(at=pt3(P), cantilever=True), f"the organ (Klais, Bonn: 69 stops, 4,765 pipes): {sum(map(len, PIP))} of them, in ranks behind and among the terraces" if not k else None); put("dark", f"organ mouths {k + 1}", pipe[k][1].part(at=pt3(P), cantilever=True))
con = Mesh().box(0, 0, 1.9, .8, 0, 1.0).box(0, -.2, 1.9, .35, 1.0, 1.55).box(0, .9, 1.3, .35, 0, .55); put("rubber", "organ console", con.part(at=pt3([(-4.2, Yst, 1.4, 2.4)])), "the movable console"); put("letters", "organ manuals", Mesh().box(0, .28, 1.2, .1, 1.0, 1.03).box(0, .16, 1.2, .1, 1.05, 1.1).box(0, .06, 1.2, .08, 1.12, 1.17).part(at=pt3([(-4.2, Yst, 1.4, 2.4)])))
# ---- the orchestra's chairs, a grand piano, the podium
chair = Mesh().box(0, 0, .42, .42, .42, .46).box(0, -.2, .4, .04, .46, .85); [chair.box(sx * .18, sz * .18, .03, .03, 0, .42) for sx in (-1, 1) for sz in (-1, 1)]
stand = Mesh().box(0, 0, .04, .04, 0, 1.0).box(0, 0, .5, .05, 1.0, 1.32).box(0, 0, .4, .4, 0, .03)
OC = [(CX - 1 + r * cos(t), Yst + dy, CZ + r * sin(t), math.atan2(-cos(t), -sin(t))) for r, dy, n in ((3.0, 0, 7), (4.6, 0, 10), (6.3, .26, 13), (7.8, .52, 15), (9.3, .78, 16)) for t in [2.05 + 2.2 * (i + .5) / n for i in range(n)]]
put("rubber", "orchestra chairs", chair.part(at=pt3(OC))); put("rubber", "music stands", stand.part(at=pt3([(x + .75 * sin(a), y, z + .75 * cos(a), a) for x, y, z, a in OC[::2]])))
put("stage", "podium", box(1.5, 1.3, .3, [(CX + .4, Yst, CZ, .2)])); PNO = [(-.75, .75), (.75, .75), (.75, -.4), (.5, -1.2), (0, -1.6), (-.5, -1.55), (-.75, -.9)]
put("rubber", "grand piano", {**slab(Region(PNO), .68, 1.0), "at": pt3([(2.4, Yst, -12.6, .5)])}, "a concert grand"); put("rubber", "piano legs", box(.1, .1, .68, [(2.4 + u * cos(.5) + v * sin(.5), Yst, -12.6 - u * sin(.5) + v * cos(.5), 0) for u, v in ((-.6, .6), (.6, .6), (0, -1.3))])); put("letters", "piano keys", box(1.2, .14, .02, [(2.4 + .68 * sin(.5), Yst + 1.0, -12.6 + .68 * cos(.5), .5)]))

# ================================================================ THE RECITAL HALL
RX0, RX1, RZ0, RZ1 = 31.42, 45.28, -8.38, 18.88; put("oak", "recital floor", slab(Region(rect(31.1, -8.7, 45.6, 19.2)), F10 - .5, F10, walked=True), "the RECITAL HALL: its floor, stage to the south")
put("dark", "recital ceiling", slab(Region(rect(31.1, -8.7, 45.6, 19.2)), 54.6, 55.6, flatRoof=True)); put("steel", "recital grid", bars(.1, [[(RX0, 54.1, z), (RX1, 54.1, z)] for z in range(-7, 19, 2)] + [[(x, 54.0, RZ0), (x, 54.0, RZ1)] for x in (33, 36, 40, 43)]))
def waves(a, b, y0, y1, n, holes=()):
    """a wall of oak milled in slow waves, before the line a -> b"""
    S = Skin(); L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); q = (-d[1], d[0]); mm = max(2, round(L / .8)); rows = 40
    def P(i, j): s, y = L * i / mm, y0 + (y1 - y0) * j / rows; f = .17 + .11 * sin(y * 5.2 + 1.3 * sin(s * .42 + y * .3)) * (.65 + .35 * sin(s * .55 - y * .5)) + .05 * sin(s * .9 + y * .8); return (a[0] + d[0] * s + q[0] * f, y, a[1] + d[1] * s + q[1] * f)
    for i in range(mm):
        for j in range(rows):
            if any(u < L * (i + .5) / mm < v and y0 + (y1 - y0) * (j + .2) / rows < h for u, v, h in holes): continue
            S.face([P(i, j), P(i + 1, j), P(i + 1, j + 1)], (q[0], 0, q[1])).face([P(i, j), P(i + 1, j + 1), P(i, j + 1)], (q[0], 0, q[1]))
    return S
RQ = [(RX0, RZ1 + 0), (RX0, RZ0), (RX1, RZ0), (RX1, RZ1)]; lin = [(RQ[0], RQ[1], [(2.75, 5.2, 47.3)]), (RQ[1], RQ[2], []), (RQ[2], RQ[3], []), (RQ[3], RQ[0], [])]
for i, (a, b, h_) in enumerate(lin): put("waveoak", f"recital lining {i + 1}", waves(a, b, F10, 54.6, 0, h_).part(cantilever=True), "walls of French oak milled in waves that run along them" if not i else None)
put("stage", "recital stage", box(11.6, 3.2, .45, [(39.2, F10, 17.2, 0)], walked=True)); put("stage", "recital stage step", box(3, .35, .22, [(38.5, F10, 15.43, 0)], walked=True)); RS = []
for k in range(27):                                     # (27 rows of 21, .82 m apart, all but the first five on platforms; the desk of light and sound in the last)
    z1, y = 13.72 - .82 * k, F10 + .2 * max(0, k - 4)
    if k > 4: put("oak", f"recital tier {k - 4}", box(13.7, .82 if k < 26 else .9, y - F10, [(38.35, F10, z1 - (.41 if k < 26 else .45), 0)], walked=True))
    RS += [(32.07 + .53 * j + (j > 5) + (j > 14), y, z1 - .42, 0) for j in range(21) if k < 26 or j in (0, 1, 19, 20)]
put("dark", "recital desk", box(7.0, .55, .95, [(38.35, F10 + 4.4, -8.0 + .1, 0)], flatRoof=True), "the desk of light and sound"); put("seat", "recital seats", seat.part(at=pt3(RS)), f"{len(RS)} seats"); put("walnut", "recital seat arms", arms.part(at=pt3([(x - .035, y, z, a) for x, y, z, a in RS]))); put("lamp", "recital lamps", globe.part(at=pt3([(x, 53.4, z, 0) for x in (32.6, 35.3, 38, 40.7, 43.3) for z in range(-6, 18, 3)]), cantilever=True)); put("steel", "recital lamp rods", bars(.012, [[(x, 53.8, z), (x, 54.6, z)] for x in (32.6, 35.3, 38, 40.7, 43.3) for z in range(-6, 18, 3)]))
put("rubber", "recital piano", {**slab(Region(PNO), .68, 1.0), "at": pt3([(38.5, F10 + .45, 17.0, -1.4)])}); put("rubber", "recital piano legs", box(.1, .1, .68, [(38.0, F10 + .45, 16.6, 0), (39.0, F10 + .45, 17.4, 0), (39.6, F10 + .45, 17.0, 0)]))

# ================================================================ THE LIFTS
def lift(name, x, z, yaw, ys, about=None, wl=.12): A(name, {"type": "marker", "role": "elevator", "at": [[r3(x), ys[0], r3(z), round(yaw, 5)]], "data": {"ys": ys, "door": 1.12, "wall": wl, "shaft": [-1.0, 1.0, -1.05, 1.05], "speed": 5}}, about)


def shaft(name, x0, x1, z0, z1, y0, y1, doors, wx):
    """a lift shaft's four walls, open at its landing doors in the wall x = wx"""
    S = Solid(); S.add(x0, x1, z0, z1, y0, y1); S.cut(x0 + .12, x1 - .12, z0 + .1, z1 - .1, y0 - 1, y1 + 1)
    for z, y in doors: S.cut(wx - .2, wx + .2, z - .5, z + .5, y, y + 2.3)
    put("plaster", name, S.part())


for k, (x, z) in enumerate(LIFTA): shaft(f"plaza lift shaft {k + 1}", x - 1.2, x + 1.2, z - 1.4, z + 1.4, Y0, YP + 3.4, [(z, Y0), (z, YP)], x - 1.2); lift(f"plaza lift {k + 1}", x, z, PI, [Y0 + .02, YP], "the lifts from the street to the Plaza" if not k else None)
shaft("concert lift shaft", 35.8, 38.2, -26.9, -24.7, YP, 70.4, [(LIFTC[1], y) for y in (YP, F10, F12, F13, F15, F17)], 35.8); lift("concert lift", *LIFTC, PI, [YP, F10, F12, F13, F15, F17], "the concert lifts, from the Plaza to every foyer")

# ================================================================ THE GLASS BODY
PK = [(NW, 103.0), ((-22.3, ZN), 100.6), ((24.8, ZN), 89.0), (NE, 85.0), ((XE, 13.7), 87.9), (SE, 92.0), (SW, 110.0), ((-22.0, zs(-22.0)), 98.5), ((16.0, zs(16.0)), 94.0), ((1.5, -3.0), 95.06), ((-40, -14), 101.6)]


def fit_roof(R=30.0):
    """eight hollow spheres (paraboloids of one curvature), the lowest of them the roof: their middles and depths fitted to the peaks they meet in"""
    import numpy as np
    C0 = np.array([(-48, -17, 98), (-37, -27, 98), (-31, -4, 97), (-17, -12, 94), (2, -20, 89), (0, 10, 91), (34, -12, 80), (38, 28, 84)], float)
    S = [(0, (0,)), (1, (1, 4)), (2, (4, 6)), (3, (6,)), (4, (6, 7)), (5, (7,)), (6, (0,)), (7, (2, 5)), (8, (5, 7)), (9, (3, 4, 5)), (10, (0, 1, 2))]
    def res(v):
        c = v.reshape(-1, 3); out = []
        for k, I in S:
            (x, z), h = PK[k]; out += [(c[i, 2] + ((x - c[i, 0]) ** 2 + (z - c[i, 1]) ** 2) / (2 * R) - h) * (1 if k in (0, 6) else .7) for i in I]; out += [min(0, c[i, 2] + ((x - c[i, 0]) ** 2 + (z - c[i, 1]) ** 2) / (2 * R) - h - .3) * .7 for i in range(8) if i not in I]
        return np.array(out + list((c - C0)[:, :2].ravel() * .03) + list((c - C0)[:, 2] * .01))
    v = C0.ravel().copy()
    for _ in range(150):
        r = res(v); J = np.array([(res(v + e) - r) / 1e-4 for e in np.eye(len(v)) * 1e-4]).T; v = v - .4 * np.linalg.lstsq(J, r, rcond=None)[0]
    return [tuple(map(float, c)) for c in v.reshape(-1, 3)], R


DISH, RAD = fit_roof(); bowl = lambda c, x, z: c[2] + ((x - c[0]) ** 2 + (z - c[1]) ** 2) / (2 * RAD); roof = lambda x, z: min(bowl(c, x, z) for c in DISH)
print("  roof at the peaks:", ", ".join(f"{roof(*p):.1f} ({h})" for p, h in PK))
SAIL = Skin()
for i, c in enumerate(DISH):
    R_ = Region(TRAP)
    for j, d in enumerate(DISH):                        # (two equal paraboloids meet over a straight line)
        if j == i: continue
        n = (d[0] - c[0], d[1] - c[1]); k = ((d[0] ** 2 + d[1] ** 2 - c[0] ** 2 - c[1] ** 2) / (2 * RAD) + d[2] - c[2]) * RAD; l2 = n[0] ** 2 + n[1] ** 2; p = (n[0] * k / l2, n[1] * k / l2); q = (p[0] - n[1], p[1] + n[0])
        R_ = Region(*[h for e in R_.C for h in halves(e, p, q) if h and all(bowl(c, *w) <= bowl(d, *w) + 1e-3 for w in h)])
    SAIL.flat(grid(R_, 2.15), lambda x, z, c=c: bowl(c, x, z))
put("sail", "roof", SAIL.part(cantilever=True, flatRoof=True), "the roof: eight hollow sails meeting in ridges and peaks, 110 m at the western tip, set with white aluminium discs")

# ---------------------------------------------------------------- the glass: its fronts, axis by axis, storey by storey
FR = {"n": (NE, NW, 25, ARCHN), "w": (NW, SW, 5, None), "s": (SW, SE, 29, ARCHS), "e": (SE, NE, 19, None)}   # (each runs with the outside on its right as it runs)
FOY = (-14.0, 35.0, F10, 70.8)                          # behind these the foyers: clear glass, no dark rooms
W, HP = 4.26, SH - .09
def outside(a, b): l = math.dist(a, b); return (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)


def pane(kind):
    """one pane (its middle at 0, x along the front, y up from its foot, z out): the printed glass, the clear glass, the black frame, the white reveal"""
    pr, cl, fr, wh = Skin(), Skin(), Skin(), Skin(); w, h = W / 2, HP; N = 20; o = (0, 0, 1)
    def bulge(x, y):
        if kind != "gill": return 0
        s = max(0, min(1, (x + w) / (1.45 * w))); v = max(0, sin(PI * y / h)); return .62 * v ** 1.4 * s * s * (3 - 2 * s) * (1 if x < .45 * w else max(0, 1 - ((x - .45 * w) / (.55 * w)) ** 2 * .35))
    f = lambda x, y: (x, y, bulge(x, y))
    for (x0, y0, x1, y1) in ((-w, 0, w, .05), (-w, h - .05, w, h), (-w, 0, -w + .05, h), (w - .05, 0, w, h)): fr.face([(x0, y0, .02), (x1, y0, .02), (x1, y1, .02), (x0, y1, .02)], o)
    def holed(P, half=N):
        """the printed field round an opening P (its points going round), out to the pane's edge"""
        cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); E_ = []
        for x, y in P:
            dx, dy = x - cx, y - cy; t = min((w - cx * (1 if dx > 0 else -1)) / abs(dx) if abs(dx) > 1e-6 else 9e9, ((h - cy) if dy > 0 else cy) / abs(dy) if abs(dy) > 1e-6 else 9e9); E_.append((cx + dx * t, cy + dy * t))
        for i in range(len(P)):
            j = (i + 1) % len(P); a, b, c, d = P[i], P[j], E_[j], E_[i]; q = [a, b, c, d]
            if abs(c[0] - d[0]) > 1e-3 and abs(c[1] - d[1]) > 1e-3: q = [a, b, c, (w if cx < (c[0] + d[0]) / 2 else -w, h if cy < (c[1] + d[1]) / 2 else 0), d]
            m = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
            if kind == "gill" and len(q) == 4: e, g = m(a, d), m(b, c); pr.face([f(*p) for p in (a, b, g)], o).face([f(*p) for p in (a, g, e)], o).face([f(*p) for p in (e, g, c)], o).face([f(*p) for p in (e, c, d)], o)
            else: pr.face([f(*p) for p in q], o)
    if kind == "flat": P = [(1.62 * cos(2 * PI * i / N), h / 2 + 1.12 * sin(2 * PI * i / N)) for i in range(N)]; holed(P); cl.face([f(*p) for p in P], o)
    elif kind == "wide":                                # (nearly all clear, the dots only at its rim)
        g = lambda c, e: math.copysign(abs(c) ** e, c); P = [(1.93 * g(cos(2 * PI * i / N), .45), h / 2 + 1.42 * g(sin(2 * PI * i / N), .45)) for i in range(N)]; holed(P); cl.face([f(*p) for p in P], o)
    elif kind == "gill":                                # (bulged like a fish's gill: a clear oval, and the open lens at the swollen side)
        P = [(-.35 + 1.15 * cos(2 * PI * i / N), h / 2 + 1.0 * sin(2 * PI * i / N)) for i in range(N)]; holed(P); m = (-.35, h / 2)
        for i in range(N): cl.face([f(*m), f(*P[i]), f(*P[(i + 1) % N])], o)
        Y = [h * i / 10 for i in range(11)]
        for y0, y1 in zip(Y, Y[1:]): fr.face([(w, y0, 0), (w, y1, 0), (w, y1, bulge(w, y1)), (w, y0, bulge(w, y0))], (1, 0, 0))
    elif kind == "shoe":                                # (a loggia behind a horseshoe: open above its white lip)
        P = [(1.5 * cos(t), 1.62 + 1.25 * sin(t)) for t in [PI * i / 10 for i in range(11)]] + [(1.5 * cos(t), 1.62 + .72 * sin(t)) for t in [PI + PI * i / 9 for i in range(1, 9)]]; holed(P); q = lambda p, z: (p[0] * (1 - .05 * abs(z)), p[1], z)
        for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; wh.face([q(a, .06), q(b, .06), q(b, -.75), q(a, -.75)], (-a[0], 1.62 - a[1], 0)).face([(a[0], a[1], .06), (b[0], b[1], .06), (b[0] * 1.07, 1.62 + (b[1] - 1.62) * 1.1, .05), (a[0] * 1.07, 1.62 + (a[1] - 1.62) * 1.1, .05)], o)
        fr.face([(p[0], p[1], -.76) for p in P], o)
    else: cl.face([(-w, 0, 0), (w, 0, 0), (w, h, 0), (-w, h, 0)], o)
    return pr, cl, fr, wh


def tone(x, y, z, q):
    """the piece of sky a pane throws back: fields of a few panes each, their edges loosened"""
    v = sin(x * .17 + y * .13 + 1.7 * sin(z * .11)) + .8 * sin(y * .29 - x * .07 + z * .13 + 2) + .5 * (q - .5); return max(0, min(4, int((v + 1.75) / .7)))


KINDS = {k: pane(k) for k in ("flat", "wide", "gill", "shoe", "clear")}; PUT, CUT, ROOM, VB, TOPS = {}, [Skin(), Skin()], [Skin() for _ in range(4)], [], []; levels = [YG + SH * k for k in range(22)]
for fr_, (a, b, n, A_) in FR.items():
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = outside(a, b); bay = L / n; yw = math.atan2(o[0], o[1]); P = lambda s, e=0.0: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e)
    lo = lambda s: arch(P(s)[0], A_) if A_ and A_[0] < P(s)[0] < A_[1] else YG
    foy = lambda s: A_ and FOY[0] < P(s)[0] < FOY[1]
    top = lambda s: roof(*P(min(L - .01, max(.01, s))))
    TOPS.append([(*P(L * i / (n * 4), .02)[:1], top(L * i / (n * 4)) - .12, P(L * i / (n * 4), .02)[1]) for i in range(n * 4 + 1)])
    for i in range(n + 1): s = i * bay; q = P(s, .03); VB.append([(q[0], lo(s), q[1]), (q[0], top(s) - .1, q[1])])
    for y in levels:                                    # the storeys' bars, as far as the front goes
        run = []
        for i in range(n * 4 + 1):
            s = i * bay / 4; ok = lo(s) - .01 <= y < top(s) - .35
            if ok: run.append(s)
            if (not ok or i == n * 4) and run:
                if len(run) > 1: VB.append([(P(run[0], .03)[0], y, P(run[0], .03)[1]), (P(run[-1], .03)[0], y, P(run[-1], .03)[1])])
                run = []
    if A_:
        xs = [A_[0] + (A_[1] - A_[0]) * (1 - cos(PI * i / 24)) / 2 for i in range(25)]; VB.append([(x, arch(x, A_), (ZN if fr_ == "n" else zs(x)) + o[1] * .03) for x in xs])
    for i in range(n):
        for k, y in enumerate(levels):
            s0, s1 = i * bay, (i + 1) * bay; ss = [s0 + bay * j / 6 for j in range(7)]; lows, highs = [max(y, lo(s)) for s in ss], [min(y + SH, top(s) - .1) for s in ss]
            if max(h - l for h, l in zip(highs, lows)) < .15: continue
            whole = max(lows) - y < 1e-6 and y + SH - min(highs) < 1e-6; m = P((s0 + s1) / 2); r = rnd(i * 3 + ord(fr_), k); fo = foy((s0 + s1) / 2) and FOY[2] - 1 < y < FOY[3]
            west = m[0] < -14; kind = "clear" if fo and r < .72 else "wide" if fo else ("shoe" if (i % 3 == 1 and 1 < k and r < .85) else "gill" if r > .6 else "wide" if r > .3 else "flat") if west else ("gill" if (i + 2 * k) % 5 in (0, 3) else "wide" if r > .62 else "flat")
            if whole: q = P((s0 + s1) / 2); PUT.setdefault((kind, tone(m[0], y, m[1], rnd(i + 7 * ord(fr_), k + 31))), []).append((q[0], y + .045, q[1], yw))
            else:
                for u, v, l0, l1, h0, h1 in zip(ss, ss[1:], lows, lows[1:], highs, highs[1:]):
                    if h0 - l0 > .02 or h1 - l1 > .02: p, q = P(u), P(v); CUT[0 if not fo else 1].face([(p[0], l0, p[1]), (q[0], l1, q[1]), (q[0], max(l1, h1), q[1]), (p[0], max(l0, h0), p[1])], (o[0], 0, o[1]))
            if not (fo or (foy((s0 + s1) / 2) and y < 49.6 and A_[0] - bay < m[0] < A_[1] + bay)):   # the rooms' backs: curtains, dark, lamps lit
                e, R4 = -1.0, ROOM[min(3, int(rnd(i + 11 * ord(fr_), k + 5) * 4))]; u0, u1 = max(s0, .5), min(s1, L - .5)
                for j in range(4):
                    a_, b_ = P(u0 + (u1 - u0) * j / 4, e), P(u0 + (u1 - u0) * (j + 1) / 4, e); f0, f1 = (max(y, ceil(*q) + .1) if k == 0 else y for q in (a_, b_)); g0, g1 = (min(y + SH, roof(*q) - .35) for q in (a_, b_))
                    if g0 > f0 + .02 and g1 > f1 + .02: R4.face([(a_[0], f0, a_[1]), (b_[0], f1, b_[1]), (b_[0], g1, b_[1]), (a_[0], g0, a_[1])], (o[0], 0, o[1]))
for (kind, tone), at in sorted(PUT.items()):
    pr, cl, fr, wh = KINDS[kind]; nm = f"panes {kind} {tone + 1}"
    if pr.F: put(f"print{tone}", nm + " printed", pr.part(at=pt3(at), kind="glass"), {"flat": "the curtain wall, 4.30 m by a storey of 3.35: glass printed with dots round a clear oval", "gill": "panes bent outward like a fish's gill, their opening at the swollen side", "shoe": "the loggias of the flats behind horseshoes of white fibreglass"}.get(kind) if not tone else None)
    if cl.F: put(f"pane{tone}", nm + " clear", cl.part(at=pt3(at), kind="glass"))
    put("frame", nm + " frames", fr.part(at=pt3(at), kind="glass"))
    if wh.F: put("vault", nm + " horseshoes", wh.part(at=pt3(at), kind="glass"))
for k, S in enumerate(CUT):
    if S.F: put(("print2", "pane1")[k], f"cut panes {k + 1}", S.part(kind="glass"), "the panes cut by the roof's line and the arches" if not k else None)
put("frame", "facade bars", bars(.09, VB)); put("vault", "roof rim", bars(.32, TOPS), "the roof's white edge")
for k, S in enumerate(ROOM):
    if S.F: put(("dusk", "curtain", "dusk", "lamplit")[k], f"rooms {k + 1}", S.part(cantilever=True), "behind the glass: closed shells of hotel and flats, curtained, dark or lit" if not k else None)
FB = [rect(FOY[0], -31, FOY[1], -28), [(FOY[0], zs(FOY[0]) - 3), (FOY[1], zs(FOY[1]) - 3), (FOY[1], zs(FOY[1]) + 3), (FOY[0], zs(FOY[0]) + 3)]]; SLB = Skin()
for y in levels[1:-1]:
    R_ = Region(TRAP).minus(inner(1.05)).within(inner(.14)); R_ = R_.minus(*FB) if FOY[2] - 1 < y < FOY[3] else R_
    R_ = grid(R_, 8.6); R_ = Region(*[c for c in R_.C if min(roof(*p) for p in c) > y + .5]); SLB.flat(R_, y + .1).flat(R_, y - .22, -1).sides(R_, y - .22, y + .1)
put("concrete", "slab edges", SLB.part(cantilever=True, flatRoof=True), "the storeys' floors behind the glass")
# over the arches the foyer is closed off by glass
for nm, P, o in (("north", [(12.6, -29.8), (12.6, -28.1), (26.1, -28.1), (26.1, -29.8)], 1), ("south", [(-3.2, zs(-3.2) - .25), (-3.2, zs(-3.2) - 2.6), (19.5, zs(19.5) - 2.6), (19.5, zs(19.5) - .25)], -1)):
    screen(f"arch glass {nm}", [P[0], *line(P[1], P[2], 6), P[3]], [], "glass between the lower foyer and the arch" if o > 0 else None, 1, top=lambda x, z: 49.6, y=F10 - .5); put("plaster", f"arch lid {nm}", slab(Region(P), 49.6, 49.8, cantilever=True, flatRoof=True))

# ================================================================ THE CEILINGS' LIGHTS, THE LETTERING, THE POSTERS
ds = Skin(); ds.face([(.1 * cos(2 * PI * i / 6), 0, .1 * sin(2 * PI * i / 6)) for i in range(6)], (0, -1, 0)); put("spot", "ceiling spots", ds.part(at=pt3([(*q, 0) for q in SPOT]), cantilever=True), "small round lights strewn over the white ceilings")
put("vault", "coves", COVE.part(cantilever=True), "walls swept into the ceilings")
for i, ((lk, *_), S) in enumerate(SIGNS.items()): put(lk, f"{lk} lettering {i + 1}", S.part(cantilever=True), "the house's plain capitals on its walls" if not i else None)
for lk, Q in PANEL.items(): put(lk, lk, box(1.1, .04, 1.6, [(x + .02 * sin(a), y, z + .02 * cos(a), a) for x, y, z, a, w, h in Q], cantilever=True), "posters" if lk == "poster0" else None)

# ================================================================ THE DOORS' MARKS, THE ROOMS' AIR
for i, (x, y, z, yw, w, h, *_) in enumerate(DOORS): A(f"door {i + 1}", {"type": "marker", "role": "door", "at": [[r3(x), r3(y), r3(z), round(yw, 5)]], "data": {"w": r3(w), "h": r3(h)}})
from geom import area2
cw = lambda P: [[r3(c) for c in p] for p in (P if area2(P) < 0 else P[::-1])]
for nm, P, y, h in (("grand hall", inset(HI, .2), 50.1, 19), ("recital hall", rect(RX0, RZ0, RX1, RZ1), F10 + .05, 9), ("entrance hall", EH[0], G0 + .05, 3.7), ("greve foyer", BAR, F13 + .05, 4)): A(nm + " air", {"type": "interior", "plan": {"points": cw(P)}, "height": h, "at": [[0, y, 0, 0]]})


# ================================================================ BUILT FROM THE GROUND UP
def low(n):
    d = D.parts[n]; ys = [a[1] for a in d["at"]] if "at" in d else [0]
    if "verts" in d: return min(ys) + min(d["verts"][1::3])
    P = d.get("paths") or []; h = [p[1] for q in P for p in q]
    return min(ys) + (min(h) if h else 0)


LATE = [("lamp rods", 29), *[(f"{b} rail", 4) for b in ("block C", "block D", "block J", "block M", "block K", "ring 13", "ring 15 west", "ring 15 east", "ring 16", "ring 17 west", "ring 17 east")], ("inner handrail", 9), ("outer handrail", 9), ("foyer tables", 13), ("foyer lamps", 30), ("hall seat", 20), ("music stands", 1), ("podium", 1), ("recital lamps", 30), ("aisle", 20), ("hall lamps", 30), ("organ pipes", 14), ("organ mouths", 14), ("poster", 40), ("lettering", 41), ("foyer benches", 23), ("parapet", 2.5), ("reflector lights", 14), ("crane ropes", 25), ("coves", 40), ("ceiling spots", 70), ("bar bottles", 2), ("box office screens", 2)]   # (what hangs on, or stands on, something that begins higher)
order = {n: i for i, n in enumerate(D.build)}; D.build.sort(key=lambda n: (n != "harbour", n != "quay", round(low(n) + next((v for k, v in LATE if k in n), 0), 1), order[n]))
D.write(f"assets/architecture/{NAME}.json", "Elbphilharmonie",
        f"The Elbphilharmonie in Hamburg (Herzog & de Meuron, opened 2017) on the Kaispeicher A (Werner Kallmorgen, 1963-66), as it stands in 2026. Levels and axes after the architects' section and plans, HamburgMusik's plans of 2019 and Nagata Acoustics' sheet; the outline and its surroundings {ATTRIBUTION}. Heights are metres above sea level. "
        "Walked: entrance hall, the Tube, the panorama window, the second escalator, the Plaza inside and out, shop, cafe, hotel lobby, foyers, the Grand Hall on all its levels, the Recital Hall; lifts beside. The moving stairs stand still. Closed shells: flats, hotel rooms, car park, back stage. "
        "Estimated: the south side's roof heights, the arches, the pattern of the panes, the Recital Hall's plan; simplified: the foyers' cascades of stairs, the neighbours.", era="modern", region="europe", railing={"type": "none"})

# ================================================================ FINISHES
grid_ = lambda sx, sy, nx, ny, f: [[r3(-sx / 2 + sx / nx * (i + .5 + .5 * (j % 2))), r3(-sy / 2 + sy / ny * (j + .5))] for j in range(ny) for i in range(nx) if f(i, j)]
PATTERNS = {"materials": {
    "harbour water": {"size": [24, 24], "palette": ["#4f5f5c", "#5f706b", "#42514f", "#7f908b"], "res": 1024, "ground": 0, "_about": "a tidal harbour's water, grey green, ruffled", "layers": [{"field": "cloud", "colors": [2, 1], "freq": 5, "amount": .9, "alpha": .6}, {"field": "cloud", "colors": [0, 3], "freq": 26, "amount": .8, "alpha": .35}, {"field": "grain", "colors": [2, 3], "freq": 9, "turns": 5, "amount": .5, "alpha": .28}]},
    "printed glass": {"size": [.6, .6], "palette": ["#9fb4c0", "#dde5e8", "#7e98a8"], "res": 512, "ground": 0, "_about": "glass printed with a screen of small light dots, thicker and thinner (the Elbphilharmonie's curtain wall)", "layers": [{"field": "cloud", "colors": [0, 2], "freq": 2, "amount": .8, "alpha": .5}, {"shape": "circle", "r": .021, "fill": 1, "grid": {"n": [10, 10], "offset": .5}}, {"shape": "circle", "r": .009, "fill": 1, "at": [[r3(-.27 + .06 * i + .03 * ((j + 1) % 2)), r3(-.27 + .06 * j)] for i in range(10) for j in range(10)]}]},
    "roof discs": {"size": [9.6, 9.6], "palette": ["#dfe1df", "#f6f7f5", "#c3c7c7", "#eceeec"], "res": 1024, "ground": 0, "_about": "round white aluminium plates on a pale skin, like sequins", "layers": [{"field": "cloud", "colors": [0, 2], "freq": 4, "amount": .6, "alpha": .3}, {"shape": "circle", "r": .47, "fill": 1, "stroke": 2, "line": .035, "vary": .05, "grid": {"n": [8, 8], "offset": .5}}]},
    "milled shells": {"size": [1.8, 1.8], "palette": ["#d9d4c9", "#ece8df", "#bdb6aa", "#f6f3ec"], "res": 1024, "ground": 0, "_about": "gypsum-fibre panels milled with shallow shells of many sizes, each with a lit and a shaded rim (the Grand Hall's white skin)", "layers": [{"kind": "shards", "n": [26, 26], "jitter": .85, "gap": .008, "round": .024, "fills": [1, 1, 3, 1, 0], "vary": .06, "seed": 11}, {"field": "speckle", "colors": [2, 3], "grain": .03, "amount": .35, "alpha": .25},
                      {"shape": "rect", "w": 1.8, "h": .008, "fill": 2, "alpha": .5, "at": [[0, 0]]}, {"shape": "rect", "w": .008, "h": 1.8, "fill": 2, "alpha": .5, "at": [[0, 0]]}]},
    "tube sequins": {"size": [2.4, 2.4], "palette": ["#e9e7e1", "#fbfbf8", "#c9cdcd", "#f3f1ec"], "res": 1024, "ground": 0, "_about": "white plaster set with round panes of glass (the Tube)", "layers": [{"field": "cloud", "colors": [0, 3], "freq": 5, "amount": .5, "alpha": .5}, {"shape": "ellipse", "rx": .135, "ry": .1, "fill": 1, "stroke": 2, "line": .014, "vary": .05, "grid": {"n": [6, 6], "offset": .5}}]}},
 "stone": {"kaispeicher brick": {"size": [7.2, 3.888], "palette": ["#857a71", "#8d675a", "#75564d", "#a17d6d", "#5f4d47"], "res": 1024, "ground": 0, "_about": "the Kaispeicher A's brick in running bond, 24 by 7 cm: a muted red brown, some burnt nearly black, some paler, in broad cloudy patches and a few darker courses", "layers": [
    {"shape": "rect", "w": .234, "h": .068, "fill": 1, "vary": .1, "grid": {"n": [30, 48], "offset": .5}}, *[{"shape": "rect", "w": .234, "h": .068, "fill": c, "vary": .08, "at": grid_(7.2, 3.888, 30, 48, lambda i, j, k=k: int(rnd(i * 5 + k, j * 3) * 100) < s + (14 if k == 0 and j % 12 in (2, 3) else 0))} for k, (c, s) in enumerate(((2, 20), (3, 12), (4, 6)))], {"field": "cloud", "colors": [4, 3], "freq": 2, "amount": 1.1, "alpha": .5}, {"field": "cloud", "colors": [2, 3], "freq": 3, "amount": .5, "alpha": .16}]}}}


def put_patterns():
    """each pattern on a line of its own at the end of its family's file (petronas.py's way)"""
    for fam, pats in PATTERNS.items():
        path = os.path.join(ROOT, f"assets/patterns/{fam}.json"); text = open(path).read()
        for k in pats: text = rx.sub(r',\n    "%s": \{"size".*' % rx.escape(k), lambda m: "," if m.group().endswith(",") else "", text)
        text = rx.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text); end = rx.search(r"\s*\}\s*\}\s*$", text)
        text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
        json.loads(text); open(path, "w").write(text)


put_patterns()
plain = lambda c, a=None: {"color": c, "accent": a or c, "pat": "plaster", "moss": False}
pat = lambda p, pal=None, **kw: {"pattern": p, "moss": False, **({"palette": pal} if pal else {}), **kw}
SKY = [["#7d95a5", "#c3d0d7", "#6d8697"], ["#8ea5b3", "#cdd9de", "#7f97a6"], ["#a0b4bf", "#d7e0e4", "#92a7b3"], ["#b1c1c8", "#e0e7e9", "#a4b5bd"], ["#c0cccf", "#e8ecec", "#b4c1c5"]]
OAK = ["#c8a673", "#bf9b67", "#d2b381", "#ab8755"]; WHITE = pat("stone/plaster", ["#eceae4", "#dfdcd4", "#f5f3ee", "#d9d5cc"])
FIN = {"water": pat("materials/harbour water"), "quay": pat("stone/granite", ["#a39e94", "#928d83", "#b3aea4", "#7d786f"]), "paving": pat("floors/flagstones", ["#8a867e", "#a8a49b", "#bbb7ae", "#5d5a54"], scale=1.0), "pile": plain("#4a4642", "#3b3835"),
       "red house": plain("#8c766d", "#80695f"), "round tower foot": plain("#887067", "#7b645b"), "white house": plain("#c9c7c1", "#bbb8b1"), "square house": plain("#97837b", "#8a766e"), "round": plain("#887067", "#7b645b"),
       "crane": plain("#e4e4df", "#d2d2cc"), "cab": plain("#3f5a6b", "#33495a"), "steel": plain("#3a3b3c", "#4a4b4c"), "rubber": plain("#17181a", "#222326"), "dark": plain("#23211f", "#2c2a28"), "shutter": plain("#3b3835", "#45413d"), "gateframe": plain("#5d5751", "#504a45"), "timber": pat("timber/planks", ["#5b4d40", "#4e4237", "#68594a", "#3b322a"], turn=90), "nbglass": plain("#747b7f", "#7d8589"), "ink": plain("#2a2b2d"), "paper": plain("#efece4"), "brass": plain("#8a7446", "#a08a5a"), "go": plain("#5fae7a"), "bottle": plain("#3f5a45", "#4c6b52"), "amber": plain("#8a5a2c", "#9c6a38"), "leaf": plain("#3f6a3a", "#4f7d45"), "coat": plain("#56606b", "#485059"), "poster0": plain("#27516b"), "poster1": plain("#a4452f"), "poster2": plain("#2f5d50"), "poster3": plain("#b98a3a"), "brick": pat("stone/kaispeicher brick"), "letters": plain("#f1f0ec"), "stonefloor": pat("floors/flagstones", ["#77736c", "#8f8b83", "#a19d95", "#54514c"], scale=1.0),
       "plaster": WHITE, "vault": pat("stone/plaster", ["#efeeea", "#e4e3de", "#f7f6f3", "#dddcd6"]), "glass": pat("materials/paint", ["#cddde2", "#bfd1d8", "#dbe7ea", "#bfd1d8"], opacity=.22), "clear": pat("materials/paint", ["#c6dadd", "#b5cdd2", "#d6e5e7", "#b5cdd2"], opacity=.27), "counter": plain("#d8d2c6", "#c9c2b4"), "stepmetal": pat("materials/metal", ["#54565a", "#45474b", "#66686c", "#35373a"]), "light": plain("#fff6df"), "spot": plain("#ffffff"), "vault0": plain("#e7e6e2", "#e3e2de"), "vault1": plain("#ebeae6", "#e7e6e2"), "vault3": plain("#f1f0ed", "#edece8"), "vault4": plain("#f4f3f0", "#f0efec"), "sill": plain("#84776d", "#776b62"), "tin2": pat("materials/metal", ["#7d8081", "#6b6e70", "#8f9292", "#5a5d5f"]), "tube": pat("materials/tube sequins"),
       "brickfloor": pat("stone/kaispeicher brick", ["#93857b", "#9c6655", "#8a5748", "#aa7664", "#774f44"]), "walnut": pat("timber/planks", "walnut", scale=.8), "concrete": pat("stone/plaster", ["#c9c7c1", "#bab8b1", "#d6d4ce", "#aeaca5"]), "lamp": plain("#fff3d6", "#ffe9bd"), "oak": pat("timber/planks", OAK, scale=.6), "oakhall": pat("timber/planks", OAK, scale=.5), "waveoak": pat("timber/planks", ["#a5764a", "#956840", "#b38556", "#7f5733"], scale=1.0), "stage": pat("timber/planks", ["#d9ba88", "#cfae7b", "#e2c697", "#bd9a68"], scale=.5),
       "milled": pat("materials/milled shells"), "hull": WHITE, "seat": pat("fabrics/plain", ["#8f887c", "#847d72", "#9b9488", "#766f65"]), "tin": pat("materials/metal", ["#989a98", "#868886", "#adafac", "#6f7170"]), "sail": pat("materials/roof discs"), "frame": plain("#1d2023", "#292d31"), "dusk": plain("#5a666f", "#66727a"), "curtain": plain("#aab0b2", "#9fa6a8"), "lamplit": plain("#8f918c", "#858883"),
       **{f"print{k}": pat("materials/printed glass", q, opacity=.88) for k, q in enumerate(SKY)}, **{f"pane{k}": pat("materials/paint", [q[2], q[0], q[0], q[2]], opacity=.62) for k, q in enumerate(SKY)}}
for k in ("plaster", "vault", "concrete", "milled", "hull", "tube", "oak", "oakhall", "waveoak", "walnut", "stage", "tin", "tin2", "seat", "steel", "timber"): FIN[k].setdefault("offset", [0, 0])   # (a wall within, or a clean one: no rain has run down it)
WHITE.setdefault("offset", [0, 0]); miss = set(LOOK) - set(FIN); assert not miss, miss
write_json(f"assets/finishes/{NAME}.json", {"name": "Elbphilharmonie", "building": f"architecture/{NAME}", "_about": "Deep red brick below, printed and bent glass in black frames above, white discs on the roof; inside white plaster, brick floors, oak, milled white gypsum.",
    "stone": {"color": "#eeece7", "accent": "#e4e1da", "pat": "plaster"},
    "rules": [{"parts": ["broadleaf crowns"], "pattern": "materials/grass", "palette": ["#4a7434", "#3b5f2a", "#5a8742", "#2e4c20"]}, {"parts": ["broadleaf trunks"], "pattern": "timber/bark"},
              {"parts": LOOK["oak"] + LOOK["oakhall"] + LOOK["brickfloor"], "surface": "ceiling", **WHITE}, {"parts": [n for n in LOOK["oak"] if n.startswith("foyer") or n.startswith("hall gallery")], "surface": "wall", **WHITE}, {"parts": ["hall hull"], "surface": "floor", **FIN["oakhall"]}, {"parts": LOOK["quay"][:1] + LOOK["paving"], "surface": "wall", **pat("stone/granite", ["#a39e94", "#928d83", "#b3aea4", "#7d786f"])}, *[{"parts": [n], "surface": "floor", **plain("#8f8c86", "#827f79")} for n in ("red house", "round tower foot", "white house", "square house", "round tower")],
              *[{"parts": n, **FIN[k]} for k, n in LOOK.items()], WHITE]})
write_json(f"assets/doors/{NAME}.json", {"name": "Elbphilharmonie: doors", "building": NAME, "_about": "glass doors in steel frames, two leaves; the halls' doors are white and flush ", "doors": [{"markers": True, "look": "flush", "color": "#d9d5cc", "accent": "#8d8f90", "leaves": 2}, {"markers": True, "near": [[r3(q[0]), r3(q[2])] for q in DOORS if len(q) < 7 or not q[6]], "style": "shopfront", "leaves": 2}]})
index_add(("Architecture", f"architecture/{NAME}"), ("Doors", f"doors/{NAME}"), ("Finishes", f"finishes/{NAME}"))
tri = lambda d: len(d["faces"]) // 3 * len(d.get("at", [0])) if d["type"] == "mesh" else 0
print(NAME, "parts", len(D.parts), "seats", len(SEATS), "+", len(RS), "mesh triangles", sum(tri(d) for d in D.parts.values()), "json", os.path.getsize(os.path.join(ROOT, f"assets/architecture/{NAME}.json")) // 1000, "kB")
for n, d in sorted(D.parts.items(), key=lambda q: -tri(q[1]))[:12]: print("   ", tri(d), n)
