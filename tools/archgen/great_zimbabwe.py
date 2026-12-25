"""GREAT ZIMBABWE (Masvingo, Zimbabwe), inhabited, in the 14th century: assets/architecture/great-zimbabwe.json and its finish.

The capital of a Shona state, about 1100-1450: built, lived in and ruled by the ancestors of the Shona -- on that the archaeology (MacIver 1905, Caton-Thompson
1929, Garlake, Huffman, Chirikure, Pikirayi) is of one mind. PUBLISHED: the Great Enclosure's outline and gates from OpenStreetMap (c OpenStreetMap contributors,
ODbL 1.0: osm/great-zimbabwe.json); inside it Franklin White's measured plan of 1903 laid over that outline (they agree to .3 m); the hill's walls and boulders from
the plan in R. N. Hall, "Great Zimbabwe" (1905), whose tables give every wall's height, width and batter in feet -- his measurements are used, not his theories (he
denied the place to Africans, wrongly); the ground from the AWS Terrain Tiles (SRTM). OURS: which houses stood where between the excavated floors, their furniture
and paint, the walls' lost tops, the valley enclosures' closing stretches, trees, kraal and paths.
Frame: metres, x east, z south, y = 0 the floor of the Great Enclosure (1128 m above the sea). The hill's enclosures lie at 60, 67 m above the valley.

    stone    a dry-stone wall along any line, battered, its ends rounded, cut by gates; its top follows the ground
    House    a round house of daga under thatch, with its bench, hearth, pot stand and goods; every house of a kind is one set of instanced parts
    boulder  a granite boulder on an elliptical plan, drawn back where a path passes it
"""
import itertools, math, os, random, re, json
from collections import defaultdict
from dem import Dem, Grid, nested, CREDIT
from osmplan import Site
from kit import Doc, r4, comp, write_json, index_add, rough_stone, horn_loft, ROOT, FLAT
from geom import inside, seg_d

NAME = "great-zimbabwe"
PI, Q = math.pi, math.pi / 2
D = Doc(); A = D.add
R = random.Random(1350)
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(clamp(t))
FT = .3048
OSM = Site(NAME, origin=(-20.2710, 30.9343))
way_ = lambda i: next(f for f in OSM.features if f.id == i).outer


# ------------------------------------------------------------------------------------------------------------ the two plans, laid on the ground
def G(p, th=-0.0244433, k=.1863694):
    """a point of White's plan (pixels of the 1903 sheet) -> the site: the similarity that fits its outer wall on OpenStreetMap's (mean .28 m, worst .74 m)"""
    x, y = p[0] - 330, p[1] - 250; c, s = math.cos(th), math.sin(th)
    return 4.9124 + k * (x * c - y * s), 218.378 + k * (x * s + y * c)


def H(p, k=.2942, c=math.cos(math.radians(19.9)), s=math.sin(math.radians(19.9))):
    """a point of Hall's hill plan -> the site: its own scale (100 ft) and true north, the Western Enclosure's wall on OpenStreetMap's outline"""
    x, y = p[0] - 107.5, p[1] - 280
    return -80 + k * (x * c + y * s), -380 + k * (y * c - x * s)


Gs, Hs = (lambda *P: [G(p) for p in P]), (lambda *P: [H(p) for p in P])


class Line:
    """a polyline by its length"""
    def __init__(s, P, closed=False):
        s.P = [tuple(p) for p in P] + ([tuple(P[0])] if closed else []); s.S = [0.0]
        for a, b in zip(s.P, s.P[1:]): s.S.append(s.S[-1] + math.dist(a[:2], b[:2]))
        s.L = s.S[-1]
    def at(s, q):
        q = clamp(q, 0, s.L); i = next((i for i in range(len(s.S) - 1) if s.S[i + 1] >= q), len(s.S) - 2); t = (q - s.S[i]) / ((s.S[i + 1] - s.S[i]) or 1)
        return tuple(lerp(a, b, t) for a, b in zip(s.P[i], s.P[i + 1]))
    def dir(s, q, e=.3): a, b = s.at(q - e), s.at(q + e); l = math.dist(a[:2], b[:2]) or 1; return (b[0] - a[0]) / l, (b[1] - a[1]) / l
    def near(s, p):
        """(length along, distance) of the point nearest p"""
        best = (0, 1e9)
        for i, (a, b) in enumerate(zip(s.P, s.P[1:])):
            L = s.S[i + 1] - s.S[i]
            if not L: continue
            t = clamp(((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L / L); d = math.hypot(p[0] - lerp(a[0], b[0], t), p[1] - lerp(a[1], b[1], t))
            if d < best[1]: best = (s.S[i] + t * L, d)
        return best
    def cut(s, a, b, step): n = max(1, math.ceil((b - a) / step)); return [s.at(lerp(a, b, k / n)) for k in range(n + 1)]


def curve(P, step=1.0, closed=False):
    """a smooth line through the points"""
    n = len(P); at = (lambda i: P[i % n]) if closed else (lambda i: P[clamp(i, 0, n - 1)]); out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2); k = max(1, round(math.dist(b, c) / step))
        for j in range(k): t = j / k; out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out if closed else out + [tuple(P[-1])]


# ------------------------------------------------------------------------------------------------------------ the great wall's line
OUT = Gs((377, 66), (400, 81), (420, 95), (440, 110), (460, 126), (480, 147), (500, 168), (516, 186), (528, 205), (537, 228), (542, 250), (545, 275), (546, 300), (545, 325), (541, 345), (535, 365), (527, 385), (514, 405), (500, 423),
         (484, 440), (466, 453), (447, 463), (425, 470), (405, 473), (380, 472), (355, 467), (330, 458), (305, 450), (280, 441), (260, 428), (240, 416), (220, 396), (200, 379), (180, 352), (163, 331), (150, 314), (140, 298), (132, 280), (125, 265),
         (121, 252), (117, 235), (115, 215), (116, 195), (120, 178), (126, 160), (136, 137), (148, 118), (160, 98), (180, 75), (200, 57), (220, 43), (233, 36), (250, 35), (275, 30), (300, 26), (320, 23), (340, 36), (360, 51), (368, 58))
OL = Line(curve(OUT, 1.0, True), True)
GN, GW, GNW = G((371, 66)), G((124, 258)), G((242, 40))                       # its three gates
TOTAL = OL.L; sN = OL.near(GN)[0]; sN -= TOTAL * (sN > TOTAL / 2)
feet = lambda s: ((TOTAL - (s - sW)) % TOTAL) / TOTAL * 831.75                 # Hall's measure: feet from the west gate, going south (the other way round)
sW = OL.near(GW)[0]; sNW = OL.near(GNW)[0]
TOPS = [(0, 6.6), (100, 6.8), (150, 6.9), (200, 7.6), (250, 8.2), (300, 9.2), (350, 9.4), (400, 9.7), (450, 10.3), (500, 10.8), (560, 10.8), (585, 10.0), (620, 7.6), (656, 6.7), (700, 6.6), (832, 6.6)]
SCALE = [[6.6, .5], [8.0, .64], [9.3, .72], [10.8, 1.0]]
BAT, HW, DEEP = .079, 1.85, 15.0                                               # the section at its greatest: 3.7 m over the top, 5.4 at the ground
table = lambda T, q: next((lerp(a[1], b[1], (q - a[0]) / (b[0] - a[0])) for a, b in zip(T, T[1:]) if a[0] <= q <= b[0]), T[0][1] if q < T[0][0] else T[-1][1])
gtop = lambda s: table(TOPS, feet(s))
ghalf = lambda s, y: table(SCALE, gtop(s)) * HW + BAT * (gtop(s) - y)          # half its thickness at the height y


def gmid(s):
    """the wall's middle line at s: in from the outer face by half its thickness at the ground"""
    (x, z), (ex, ez) = OL.at(s % TOTAL), OL.dir(clamp(s % TOTAL, .4, TOTAL - .4)); h = ghalf(s, 0); return x - ez * h, z + ex * h


INNER = [gmid(TOTAL * k / 160) for k in range(160)]                            # (the floor's edge, under the wall)

# ------------------------------------------------------------------------------------------------------------ the ways one walks
ASC = Hs((118, 462), (100, 447), (85, 431), (72, 419), (66, 404), (63, 385), (62, 372), (65, 361), (61, 350), (61, 341), (68, 331), (74, 322), (69, 308), (66, 299), (62, 285), (53, 268), (42, 258), (31, 247))
HIGH = Hs((31, 247), (38, 241), (46, 246), (60, 257), (80, 269), (100, 281), (113, 290), (123, 294))
al, hl = Line(ASC), Line(HIGH)
ASCENT = [(*al.at(q), lerp(16.5, 57.4, q / al.L)) for q in [al.L * k / 60 for k in range(61)]] + [(*hl.at(q), lerp(57.4, 60, q / hl.L)) for q in [hl.L * k / 24 for k in range(1, 25)]]
MAIN = curve([GN, G((383, 52)), G((377, 28)), (25, 166), (33, 152), (38, 138), (34, 118), (24, 95), (14, 62), (4, 20), (-8, -40), (-18, -100), (-30, -165), (-40, -225), (-48, -275), (-53, -306), ASC[0]], 4)
VISIT = curve([*Hs((123, 294), (150, 288), (190, 292), (228, 297), (243, 304), (252, 309), (263, 317), (272, 326), (283, 342), (296, 350), (315, 352), (332, 350), (345, 351), (356, 355), (368, 353), (379, 350), (387, 350), (393, 346.5), (403, 354), (415, 358))], 1.5)
NORTHW = curve([(-168, -300), (-160, -350), (-150, -395), (-139, -430), *Hs((58, 91), (75, 95), (90, 108), (100, 128), (105, 142), (118, 160), (140, 180), (160, 190), (178, 190), (200, 182), (228, 174), (236, 178), (237, 190), (228, 203), (215, 235), (205, 270), (215, 293))], 3)
CENTRE = curve(Hs((231, 200), (248, 199), (262, 210), (272, 228), (290, 238), (312, 240), (328, 252), (340, 264), (350, 277), (359, 291), (371, 301), (382, 313), (389, 327), (393, 339), (393, 346)), 1.5)
BALC = curve(Hs((415, 358), (425, 345), (433, 330), (441, 319), (449, 306), (452, 292), (456, 276), (452, 262), (440, 258), (428, 262), (421, 268)), 1.5)
WATER = curve([(38, 138), (54, 136), (70, 120), (80, 80), (100, 45), (130, 5), (165, -30), (205, -50)], 5)
KRAAL = curve([(-8, -40), (-50, -52), (-92, -62), (-118, -66)], 5)
WESTW = curve([GW, (-46, 222), (-62, 205), (-66, 170), (-58, 140), (-30, 142), (0, 136), (20, 126), (34, 118)], 4)
WAYS = [(MAIN, 1.7), (WATER, 1.1), (KRAAL, 1.3), (WESTW, 1.1)]
HILLWAYS = [ASCENT, VISIT, NORTHW, CENTRE, BALC]
ALLWAYS = [Line([p[:2] for p in w]) for w in (MAIN, WATER, KRAAL, WESTW, *HILLWAYS)]
wayd = lambda x, z: min(L.near((x, z))[1] for L in ALLWAYS)

# ------------------------------------------------------------------------------------------------------------ the ground
dem = Dem(NAME); SEA = 1128.0
CLIFF = Line(Hs((26, 246), (40, 249), (60, 263), (105, 292), (128, 307), (150, 320), (175, 331), (200, 338), (245, 346), (275, 352), (305, 368), (350, 376), (372, 392), (402, 398), (425, 424), (470, 454), (545, 474)))
TOPP = Hs((26, 246), (40, 249), (60, 263), (105, 292), (128, 307), (150, 320), (175, 331), (200, 338), (245, 346), (275, 352), (305, 368), (350, 376), (372, 392), (402, 398), (425, 424), (470, 454), (545, 474), (600, 400), (595, 215), (500, 178), (400, 175),
          (383, 120), (330, 75), (270, 48), (205, 32), (170, 38), (165, 95), (120, 120), (95, 165), (60, 200), (26, 236))
TL = Line(TOPP, True)
NWL, BL = Line([p[:2] for p in NORTHW]), Line([p[:2] for p in BALC])


def plateau(x, z):
    """the made ground of the hill's enclosures"""
    c, s = math.cos(math.radians(19.9)), math.sin(math.radians(19.9)); u, v = (x + 80) / .2942, (z + 380) / .2942; px, py = 107.5 + u * c - v * s, 280 + u * s + v * c
    y = 60 - 2.4 * smooth((104 - px) / 45) * (py < 300) - 4.5 * clamp((150 - py) / 110)
    return y


def hill(x, z):
    b = dem(x, z) - SEA; d = TL.near((x, z))[1]
    if inside(x, z, TOPP): return plateau(x, z)
    q, dc = CLIFF.near((x, z))
    if dc < d + .5 and .5 < q < CLIFF.L - .5:                                  # below the precipice: 27 m of bare rock, then the slope to the valley
        foot = lerp(min(b, 33 - .32 * max(0, dc - 8)), b, smooth((dc - 45) / 40))
        return max(plateau(*CLIFF.at(q)[:2]) - 3.4 * dc, foot)
    return lerp(plateau(x, z), b, smooth(d / 42))


COURTS = [(46, 92, 13), (70, 18, 15), (140, 28, 15), (212, -13, 14), (-37, 114, 9.5), (104, 153, 14)]    # the valley enclosures: centre, half width; each a levelled court
def valley(x, z, level=True):
    b = dem(x, z) - SEA
    if inside(x, z, INNER): return -.06
    if level:
        for cx, cz, cr in COURTS:
            e = math.dist((x, z), (cx, cz)) - cr
            if e < 7: return lerp(valley(cx, cz, False), valley(x, z, False), smooth(e / 7))
    d = OL.near((x, z))[1]
    return lerp(-.35 - .65 * clamp((.5 * x - .5 * (z - 217) + 10) / 40), b, smooth((d - 7) / 45))


GRADED = [(Line([p[:2] for p in ASCENT]), Line([(p[2], 0) for p in ASCENT]), ASCENT)]


def ground(x, z):
    y = lerp(hill(x, z), valley(x, z), smooth((z + 262) / 45)) if -262 < z < -217 else hill(x, z) if z <= -262 else valley(x, z)
    if z < -215:
        L, _, W = GRADED[0]; q, d = L.near((x, z))
        if d < 12:
            i = next((i for i in range(len(L.S) - 1) if L.S[i + 1] >= q), len(L.S) - 2); wy = lerp(W[i][2], W[i + 1][2], (q - L.S[i]) / ((L.S[i + 1] - L.S[i]) or 1))
            y = lerp(wy - .1, y, smooth((d - 2.2) / 6)) if not inside(x, z, TOPP) else lerp(wy - .1, y, smooth((d - 1.4) / 2.5))
    return y


coarse = Grid((-260, -540, 280, 320), 20, ground)
BOXES = [((-140, -500, 120, -280), 2.5), ((-100, 60, 140, 280), 2.5)]
fine, gy = nested(coarse, BOXES, ground)
for g_ in (coarse, *fine): g_.H = [[round(v, 2) for v in row] for row in g_.H]
slope = lambda x, z, e=2.0: math.hypot(gy(x + e, z) - gy(x - e, z), gy(x, z + e) - gy(x, z - e)) / 2 / e

# ------------------------------------------------------------------------------------------------------------ dry stone
STONE, OBST = defaultdict(lambda: [{}, {}, {}]), []                            # group -> (sweeps by section, rounded ends by size, about); (line, half width) of every wall
ROLE = defaultdict(list)


def stone(group, P, h, w, gates=(), bat=.07, ends=(True, True), floor=None, closed=False, about=None, top=None, sunk=.9, step=2.2, lintel=None):
    """a wall w wide at its top and h over the ground along P; gates [(point, clear width at the foot[, lintel height])]; `floor` the ground's height where it is not the terrain's"""
    f = floor if callable(floor) else (lambda x, z: floor) if floor is not None else gy
    L = Line(P, closed); half = lambda dy: w / 2 + bat * dy; marks = []
    for g in gates:
        q, wd = L.near(g[0])[0], g[1]; r = half(h); marks.append((q - wd / 2 - r, q + wd / 2 + r, g, q))
    marks.sort(key=lambda m: m[0]); spans, a = [], 0.0
    for m in marks:
        if m[0] - a > .15: spans.append((a, m[0], a > 0 or ends[0], True))
        a = m[1]
    if L.L - a > .15: spans.append((a, L.L, a > 0 or ends[0], ends[1] if not (closed and not marks) else False))
    STONE[group][2].setdefault("about", about)
    if closed and marks and spans and spans[0][0] == 0 and spans[-1][1] == L.L:  # (round the start of a ring with a gate in it: one run)
        s0, s1 = spans[0], spans.pop(); spans[0] = (s1[0] - L.L, s0[1], s1[2], s0[3])
    at = lambda q: L.at(q % L.L if closed and q < 0 else q)
    for a, b, e0, e1 in spans:
        n = max(1, math.ceil((b - a) / step)); pts = [at(lerp(a, b, k / n)) for k in range(n + 1)]
        ys = [f(*p[:2]) for p in pts]; low = ys if floor is not None else [min(gy(p[0] + u, p[1] + v) for u, v in ((0, 0), (1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3))) for p in pts]; tops = [(top(p) if callable(top) else top) if top is not None else max(ys[max(0, i - 1):i + 2]) + h for i, p in enumerate(pts)]
        deep = math.ceil((max(t - y for t, y in zip(tops, low)) + sunk) * 2) / 2
        STONE[group][0].setdefault((w, deep, bat), []).append([[r4(p[0]), r4(t), r4(p[1])] for p, t in zip(pts, tops)])
        for on, i in ((e0, 0), (e1, -1)):
            if on: STONE[group][1].setdefault((w, deep, bat), []).append([r4(pts[i][0]), r4(tops[i] - deep), r4(pts[i][1]), 0])
        OBST.append((Line(pts), half(h)))
    for m in marks:
        if len(m[2]) > 2 and m[2][2]:                                          # a doorway under lintels, the wall carried on over it
            p, e = at(m[3]), L.dir(m[3]); y = f(*p[:2]); wd, lh = m[2][1], m[2][2]; r = half(h); yaw = math.atan2(-e[1], e[0]); ln = wd + 2 * r + .1; tp = y + h
            ROLE["lintels"].append((r4(ln), r4(2 * half(h - lh) - .05), [r4(p[0]), r4(y + lh), r4(p[1]), r4(yaw)]))
            if tp - y - lh - .22 > .2: STONE[group][0].setdefault((w, r4(tp - y - lh - .22), bat), []).append([[r4(p[0] + e[0] * d), r4(tp), r4(p[1] + e[1] * d)] for d in (-ln / 2, ln / 2)])
    return L


def masonry():
    for g, (S, C, ab) in STONE.items():
        i = 0
        for (w, deep, bat), paths in S.items():
            i += 1; b = w / 2 + bat * deep
            ROLE["daga" if g.startswith("daga") else "stone"].append(A(f"{g} wall {i}", {"type": "sweep", "sharp": True, "step": 400, "profile": [[-w / 2, 0], [w / 2, 0], [r4(b), -deep], [r4(-b), -deep]], "paths": paths}, ab["about"] if i == 1 else None))
        for j, ((w, deep, bat), at) in enumerate(C.items()):
            b = w / 2 + bat * deep; ROLE["stone"].append(A(f"{g} rounded ends {j + 1}", {"type": "column", "radius": r4(b * 1.02), "taper": r4(w / 2 / b), "height": deep, "sides": 12, "at": at}))
    by = defaultdict(list)
    for ln, dp, at in ROLE.pop("lintels", []): by[(ln, dp)].append(at)
    for i, ((ln, dp), at) in enumerate(by.items()): A(f"lintels {i + 1}", {"type": "box", "width": ln, "length": dp, "height": .22, "at": at}, "hardwood lintels over the covered doorways" if not i else None); ROLE["wood"].append(f"lintels {i + 1}")


# ============================================================================================================ THE GREAT ENCLOSURE (Imba Huru, the Great House)
ge = lambda s: [r4(gmid(s)[0]), r4(gtop(s)), r4(gmid(s)[1])]
clear = {"N": (sN, 2.5), "W": (sW, 1.35), "NW": (sNW, .95)}
cutof = lambda k: clear[k][1] / 2 + ghalf(clear[k][0], .3)
sF1, sF0 = [next(q for q in [TOTAL * i / 4000 for i in range(4000)] if q > 5 and abs(feet(q) - f) < .4) for f in (189, 455.5)]          # the frieze, feet 189 to 455.5
hw = lambda v: r4(HW + BAT * -v)
SOLID = [[-hw(0), 0], [hw(0), 0], [hw(-DEEP), -DEEP], [-hw(-DEEP), -DEEP]]
F0, F1, FD = -.62, -1.78, .16                                                  # the frieze's bed in the outer face
GROOVE = [[-hw(0), 0], [hw(0), 0], [hw(-DEEP), -DEEP], [-hw(-DEEP), -DEEP], [-hw(F1), F1], [-hw(F1) + FD, F1], [-hw(F0) + FD, F0], [-hw(F0), F0]]
runs = [("great wall north-east", sN + cutof("N"), sF0, SOLID, "the OUTER WALL of the Great Enclosure, 250 m round, 5.4 m thick at the ground and 10.8 m high here: a million granite blocks laid dry, each course set back a little"),
        ("great wall south-east", sF0, sF1, GROOVE, "the wall's south-east quarter, with the double chevron frieze round its top"), ("great wall south-west", sF1, sW - cutof("W"), SOLID, None),
        ("great wall west", sW + cutof("W"), sNW - cutof("NW"), SOLID, None), ("great wall north", sNW + cutof("NW"), sN + TOTAL - cutof("N"), SOLID, None)]
for nm, a, b, prof, ab in runs:
    n = math.ceil((b - a) / 1.6); P = [ge(lerp(a, b, k / n)) for k in range(n + 1)]
    ROLE["stone"].append(A(nm, {"type": "sweep", "sharp": True, "step": 400, "scale": SCALE, "profile": prof, "path": P}, ab)); OBST.append((Line([(p[0], p[2]) for p in P]), 2.6))
for nm, a, b in (("north gate", runs[0][1], runs[4][2]), ("west gate", runs[2][2], runs[3][1]), ("north-west gate", runs[3][2], runs[4][1])):
    for i, s in enumerate((a, b)):
        y0 = -1.8; r = ghalf(s, y0) * 1.015; t = ghalf(s, gtop(s)); (x, z) = gmid(s)
        ROLE["stone"].append(A(f"{nm} rounded end {i + 1}", {"type": "column", "radius": r4(r), "taper": r4(t / r), "height": r4(gtop(s) - y0), "sides": 20, "at": [[r4(x), y0, r4(z), 0]]}, "the gates' sides are the wall's own rounded ends" if nm[0] == "n" and i == 0 and "west" not in nm else None))

# the frieze: two rows of blocks set aslant, leaning on each other, between level courses
L_ = sF1 - sF0; n = round(L_ / .56); mod = .56
def slab(x0, x1, y0, y1, t, d):
    a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a) * t / 2, math.cos(a) * t / 2
    return [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
V, F = [], []
for x0, x1 in ((-.265, -.03), (.265, .03)):
    q = slab(x0, x1, .05, .43, .13, FD); q = q if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0 else q[::-1]
    k = len(V); V += [(x, y, z) for z in (-.02, FD - .01) for x, y in q]; F += [(k + a, k + b, k + c) for a, b, c in ((4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7))]
at, band = [], []
for i in range(n):
    s = sF0 + (i + .5) * L_ / n; (x, z), (ex, ez) = gmid(s), OL.dir(s); k = table(SCALE, gtop(s)); o = (ez, -ex)
    for v in (F1 + .02, F1 + .64):
        u = (HW - BAT * (v + .25) - FD) * k; at.append([r4(x + o[0] * u), r4(gtop(s) + v * k), r4(z + o[1] * u), r4(math.atan2(o[0], o[1]))])
ROLE["frieze"].append(A("chevron frieze", {"type": "mesh", "verts": [r4(c) for p in V for c in p], "faces": [i for f in F for i in f], "at": at}, "the DOUBLE CHEVRON FRIEZE, 81 m of it, along the top of the wall's south-east quarter (feet 189 to 455 of Hall's measure)"))
bp = [[-hw(F1 + .5), F1 + .5], [-hw(F1 + .62), F1 + .62], [-hw(F1 + .62) + FD + .02, F1 + .62], [-hw(F1 + .5) + FD + .02, F1 + .5]]
m = math.ceil(L_ / 1.6); ROLE["stone"].append(A("frieze middle course", {"type": "sweep", "sharp": True, "step": 400, "scale": SCALE, "profile": [[r4(a), r4(b)] for a, b in bp], "path": [ge(lerp(sF0, sF1, k / m)) for k in range(m + 1)]}))

# monoliths on the wall: slim slabs of granite and slate, along the frieze
MONO = defaultdict(list)
for k in range(21):
    s = lerp(sF0 + 1.5, sF1 - 6, k / 20); (x, z), (ex, ez) = gmid(s), OL.dir(s); MONO[k % 4].append([r4(x + ez * .35), r4(gtop(s)), r4(z - ex * .35), r4(math.atan2(-ez, ex) + R.uniform(-.2, .2))])

GEH = lambda x, z: 0.0
geg = lambda nm, P, h, w, gates=(), **k: stone(nm, curve(Gs(*P), 1.0), h, w, [(G(g[0]), *g[1:]) for g in gates], floor=0.0, **k)
# the inner parallel wall: its line drawn in till the passage is .95 m clear at the ground
IP = curve(Gs((371, 100), (380, 118), (400, 136), (420, 149), (440, 159), (460, 171), (480, 186), (500, 207), (510, 222), (514, 240), (517, 255), (519, 280), (519, 300), (516, 322), (508, 342), (497, 357), (480, 369), (462, 381)), 1.0)
def clearof(P, half, gap):
    out = []
    for p in P:
        q, d = OL.near(p); need = 2 * ghalf(q, 0) + gap + half; (x, z), (ex, ez) = OL.at(q), OL.dir(clamp(q, .4, TOTAL - .4))
        out.append((x - ez * need, z + ex * need) if d < need else p)
    return out
IPL = clearof(IP, .75 + .07 * 5.2, .95)
stone("parallel passage", IPL, 5.2, 1.5, floor=0.0, about="the INNER WALL: the older wall that the outer one was built round; between them the PARALLEL PASSAGE, 67 m long and at its narrowest under a metre wide, leads from the north gate to the Conical Tower")
geg("inner passage", ((365, 157), (369, 147), (380, 144), (400, 156), (420, 167), (435, 180), (450, 194)), 3.2, 1.1, about="the inner parallel passage's south wall")
geg("enclosure one", ((311, 102), (330, 102), (342, 103), (348, 112), (353, 125), (353, 140), (355, 155), (352, 170), (340, 184), (325, 197), (300, 205), (280, 204), (265, 198), (256, 180), (251, 160), (250, 140), (251, 122), (258, 110), (270, 105), (290, 103), (311, 102)), 3.6, 1.2,
    [((308, 102), 1.0, 2.0), ((354, 163), 1.0)], ends=(False, False), about="ENCLOSURE ONE, the oldest walls of the Great Enclosure")
geg("west passage", ((236, 160), (235, 180), (235, 200), (240, 222), (247, 243), (257, 264)), 3.0, 1.2, about="the wall of the west passage")
geg("cross walls", ((136, 194), (178, 195), (190, 194), (231, 190)), 2.4, .9, [((184, 195), 1.3)], ends=(False, False)); geg("cross walls", ((182, 100), (205, 111), (247, 131)), 2.4, .9, [((195, 106), 1.3)], ends=(False, False))
geg("north passage", ((290, 44), (297, 52), (310, 62), (325, 67), (338, 69)), 2.8, .9, ends=(False, True)); geg("north passage", ((342, 98), (348, 87)), 2.8, .8, ends=(False, True))
geg("south passage", ((365, 176), (343, 208)), 2.6, 1.0)
geg("enclosure seven", ((326, 312), (320, 317), (300, 328), (287, 340), (282, 355), (285, 370), (295, 384), (309, 393), (325, 400), (345, 404), (360, 404), (380, 401), (400, 397), (410, 396)), 3.6, 1.2, [((303, 390), 1.0, 2.0), ((373, 403), 1.0)], ends=(False, False), about="ENCLOSURE SEVEN, before the Conical Tower")
geg("enclosure seven", ((326, 312), (353, 335), (355, 362), (361, 402)), 3.0, .9, [((338, 322), .95, 2.0)], ends=(False, False)); geg("enclosure ten", ((326, 312), (345, 303), (359, 289)), 2.4, .8, ends=(False, True))
geg("enclosure ten", ((381, 285), (380, 316), (372, 340), (366, 357)), 2.4, .8); geg("tower court", ((357, 409), (357, 432), (355, 449)), 2.8, 1.1, [((356, 432), .95)], ends=(False, False), about="the west wall of the tower's court")
geg("east door", ((511, 356), (505, 350)), 2.4, .8, ends=(True, False))

# the Conical Tower: solid, its girth measured every five feet up (Hall)
GIRTH = [(-1.0, 58.5), (0, 57.5), (5, 53.7), (10, 50.3), (15, 46.1), (20, 39.0), (25, 32.0), (27.5, 27.5), (31, 18.5), (33, 13.2)]
def cone(nm, c, k, kh, ab, sides=28):
    x, z = G(c); ROLE["stone"].append(A(nm, {"type": "loft", "axis": "y", "sides": sides, "sections": [{"s": r4(h * FT * kh), "a": r4(g * FT / 2 / PI * k), "b": r4(g * FT / 2 / PI * k)} for h, g in GIRTH], "at": [[r4(x), 0, r4(z), 0]]}, ab)); OBST.append((Line([(x, z), (x + .01, z)]), 2.8 * k))
cone("conical tower", (458, 408), 1.0, 1.0, "the CONICAL TOWER, 10 m high and 5.6 m through at its foot, solid stone all through: most read it as a grain bin, the ruler's bounty, in stone")
cone("small tower", (477, 386), .36, .3, "the SMALL TOWER beside it", 18)

# the platform before the tower: an oval of wall round steps
PC = G((424, 391)); pl = lambda a, r=1.0: (PC[0] + 3.0 * r * math.sin(a), PC[1] + 2.5 * r * math.cos(a))
stone("platform", [pl(2 * PI * k / 28) for k in range(28)], 3.3, .6, [(pl(2.3), 1.1)], bat=.05, floor=0.0, closed=True, about="the PLATFORM in front of the tower: an oval of wall round steps of stone and daga")
for k in range(6):
    a = 2.3; e = (math.sin(a), math.cos(a)); P = [pl(2 * PI * j / 24, .84) for j in range(24)]; cut_ = 1.55 - k * .58
    q = []                                                                     # (each step the oval's part behind a line across it)
    for u, v in zip(P, P[1:] + P[:1]):
        du, dv = [(p[0] - PC[0]) * e[0] + (p[1] - PC[1]) * e[1] - cut_ for p in (u, v)]
        if du <= 0: q.append(u)
        if du * dv < 0: t = du / (du - dv); q.append((lerp(u[0], v[0], t), lerp(u[1], v[1], t)))
    ROLE["daga"].append(A(f"platform step {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in q]}, "height": r4(.42 * (k + 1)), "at": [[0, 0, 0, 0]], "walked": True}))

# floors, and the steps at the gates
def poly(nm, P, y0, y1, about=None, role="earth", **k): ROLE[role].append(A(nm, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]], "walked": True, **k}, about))
poly("great enclosure floor", INNER, -1.4, 0.0, "the floor of the Great Enclosure, beaten daga")
def gatesteps(nm, s, w, n, y0, deep, out=0.0, rise=.178):
    """curved steps between a gate's rounded ends, the courses of the wall carried across and drawn in"""
    (x, z), (ex, ez) = gmid(s), OL.dir(s); o = (ez, -ex); f = ghalf(s, 0) + out
    for k in range(n):
        d = f - .3 * k; P = [(u * w / 2, d - .35 * (1 - u * u)) for u in [-1 + j / 4 for j in range(9)]] + [(w / 2, d - deep), (-w / 2, d - deep)]
        ROLE["paving"].append(A(f"{nm} step {k + 1}", {"type": "prism", "plan": {"points": [[r4(x + ex * u + o[0] * v), r4(z + ez * u + o[1] * v)] for u, v in P]}, "height": r4(rise * (k + 1) + 1.0), "at": [[0, r4(y0 - 1.0), 0, 0]], "walked": True}, "the steps of the gate, the wall's own courses carried across it in curves" if not k else None))
gyN = gy(*G((383, 52))); gatesteps("north gate", sN, 5.4, 5, gyN, 5.0, 0, r4(-gyN / 5) if gyN < -.3 else .17)
gatesteps("west gate", sW, 3.2, 2, -.36, 3.4, 0, .18); gatesteps("north-west gate", sNW, 2.8, 2, -.36, 3.4, 0, .18)
for c, r, h in (((148, 263), 1.55, 2.7), ((134, 245), 1.15, 2.4)): x, z = G(c); ROLE["stone"].append(A(f"west gate buttress {r}", {"type": "column", "radius": r, "taper": .86, "height": h + .5, "sides": 16, "at": [[r4(x), -.5, r4(z), 0]]})); OBST.append((Line([(x, z), (x + .01, z)]), r))
poly("tower court floor", Gs((365, 410), (400, 402), (425, 412), (445, 390), (470, 378), (500, 360), (518, 345), (524, 350), (515, 385), (495, 405), (470, 428), (445, 443), (415, 450), (385, 449), (363, 444)), -.3, .05, "the court of the tower, floored with smooth daga", "daga")

# outside the north gate: two walls lead down toward the hill
gate_out = lambda nm, P, h, w, gates=(), **k: stone(nm, curve(Gs(*P), 1.2), h, w, [(G(g[0]), *g[1:]) for g in gates], **k)
gate_out("north-east passage", ((347, 38), (356, 29), (366, 20), (372, 8), (376, -12)), 2.6, .8, ends=(False, True), about="the walls of the north-east passage, from the north gate toward the hill")
gate_out("north-east passage", ((392, -12), (386, 10), (386, 30), (390, 47), (400, 63), (420, 82), (440, 96), (470, 118), (485, 128), (500, 134), (520, 150), (537, 162)), 2.6, .9, [((409, 72), 1.2, 2.2)])
gate_out("west wall", ((176, 74), (167, 60), (157, 45), (148, 24), (146, -2)), 2.3, 1.1, ends=(False, True))

# ============================================================================================================ THE HILL
hs = lambda nm, P, h, w, gates=(), **k: stone(nm, curve(Hs(*P), 1.0), h, w, [(H(g[0]), *g[1:]) for g in gates], **k)
WW = curve(Hs((116, 289), (113, 275), (114, 258), (118, 242), (126, 230), (138, 216), (153, 206), (168, 200), (187, 193), (210, 186), (228, 181)), 1.0)
stone("western enclosure", WW, 7.0, 3.4, bat=.08, top=67.0, about="the WESTERN ENCLOSURE's great west wall, the thickest of the hill: 3.4 m over its top, set with turrets and monoliths", sunk=1.5)
wl = Line(WW)
for k in range(14):                                                            # turrets and monoliths by turns (Hall: every six feet)
    q = 3.5 + k * (wl.L - 7) / 13; (x, z), e = wl.at(q), wl.dir(q); o = (-e[1], e[0])
    ROLE["_turret"].append([r4(x - o[0] * -.9), 66.95, r4(z - o[1] * -.9), 0]) if k % 2 == 0 else MONO[k % 4].append([r4(x + o[0] * .9), 67.0, r4(z + o[1] * .9), r4(math.atan2(-e[1], e[0]))])
hs("western enclosure", ((124, 303), (150, 316), (175, 326), (200, 331), (225, 331), (243, 327), (254, 323)), 5.4, 1.7, bat=.07, ends=(True, True))
hs("western parallel passage", ((134, 289), (139, 295), (150, 302), (165, 308), (185, 316), (205, 320), (225, 319), (240, 314)), 3.4, .9, ends=(True, True))
hs("western enclosure east side", ((250, 262), (254, 278), (252, 291), (245, 299)), 4.6, 1.3, ends=(False, True)); hs("western enclosure east side", ((243, 313), (250, 318), (257, 322)), 4.6, 1.3)
hs("western courts", ((168, 211), (174, 215), (177, 222)), 1.9, .7, ends=(False, True)); hs("western courts", ((194, 205), (203, 207), (209, 213), (214, 222)), 1.9, .7)
hs("platform enclosure", ((237, 248), (228, 230), (219, 214), (224, 206), (234, 203), (243, 208), (254, 215), (259, 225), (255, 233), (246, 232)), 2.4, .7, [((229, 204), 1.1)], ends=(False, True))
hs("cleft rock enclosure", ((280, 208), (284, 231), (303, 228), (304, 218)), 2.4, .7, [((284, 226), 1.0)]); hs("cleft rock enclosure", ((308, 218), (310, 227), (335, 221)), 2.4, .7, [((331, 222), 1.2)])
hs("south enclosures", ((300, 327), (320, 333), (338, 341), (344, 346)), 2.6, .8); hs("south enclosures", ((275, 349), (290, 359), (305, 363), (320, 363), (335, 361), (346, 358)), 2.2, .9, about="the south enclosures, along the edge of the precipice")
hs("south enclosures", ((349, 361), (355, 365), (365, 366), (375, 362), (381, 357)), 2.4, .9); hs("south enclosures", ((318, 328), (340, 330), (355, 337), (361, 338)), 2.4, .7)
hs("south enclosures", ((368, 384), (382, 388), (397, 385), (403, 379), (394, 370)), 2.4, .8)
hs("central passage", ((345, 261), (354, 272), (361, 283), (367, 289), (377, 298), (388, 309), (395, 320), (399, 332), (400, 340)), 2.8, .8, ends=(True, True)); hs("central passage", ((337, 270), (345, 280), (351, 289)), 2.6, .8)
E_FLOOR = lambda x, z: 60.0
EW = curve(Hs((389, 353), (391, 361), (397, 368), (410, 375), (428, 378), (445, 376), (456, 369), (462, 363)), .8)
stone("eastern enclosure", EW, 4.0, 1.5, bat=.08, top=64.0, sunk=2.5, about="the EASTERN ENCLOSURE's wall, the finest masonry of the hill, a frieze of blocks set cornerwise along its top")
hs("eastern enclosure", ((465, 357), (471, 351)), 3.0, 1.4, ends=(True, False))
hs("eastern enclosure", ((409, 338), (413, 330), (424, 319), (432, 311)), 1.8, .8, ends=(False, True))
hs("pattern passage", ((404, 386), (410, 395), (413, 406), (430, 419), (450, 436), (465, 447)), 2.0, .9)
hs("balcony parapet", ((410, 290), (420, 292.5), (434, 287), (443, 280)), .75, .5, floor=66.4)
hs("plateau wall", ((468, 255), (500, 247), (540, 237), (587, 226)), 2.0, .9)
hs("north wall", ((214, 44), (235, 48), (261, 56)), 1.8, .9, ends=(True, True), sunk=1.5, step=1.2); hs("north wall", ((284, 66), (300, 76)), 2.2, .9, ends=(True, True)); hs("north wall", ((345, 114), (360, 128), (372, 150), (379, 170), (378, 186), (372, 205)), 2.2, .9, [((378, 185), 1.2)], ends=(True, True), about="the outer wall of the hill's north side, from boulder to boulder")
hs("north courts", ((184, 94), (184, 72), (190, 66), (245, 64), (249, 70), (249, 102)), 1.6, .7, [((249, 89), 1.2)]); hs("north courts", ((265, 112), (260, 143)), 1.9, .7, ends=(True, True)); hs("north courts", ((312, 124), (302, 155)), 1.9, .7, [((306, 143), 1.0)], ends=(True, True))
hs("terrace walls", ((108, 138), (140, 118), (172, 103)), 1.0, .7); hs("terrace walls", ((142, 173), (165, 155), (193, 142)), 1.0, .7)
# the walls that shut in the two ascents
def beside(group, W, off, h, w, q0, q1, about=None, skip=()):
    L = Line([p[:2] for p in W]); P = []
    for k in range(int((q1 - q0) / 1.2) + 1):
        q = q0 + k * 1.2; (x, z), (ex, ez) = L.at(q), L.dir(q, 1.2); P.append((x - ez * off, z + ex * off))
    P = [p for p in P if min(Line([p2[:2] for p2 in W]).near(p)[1], 99) > abs(off) - .25]
    if len(P) > 2: stone(group, P, h, w, step=1.6, about=about, sunk=1.4)
la = al.L
beside("ancient ascent", ASCENT, -1.35, 1.5, .7, 2, la * .52, "the ANCIENT ASCENT: a stair a metre wide between walls and boulders, up the hill's south-west side to the precipice's edge"); beside("ancient ascent", ASCENT, -1.35, 1.3, .7, la * .56, la - 4); beside("ancient ascent", ASCENT, 1.45, 1.9, .7, la * .3, la * .5); beside("ancient ascent", ASCENT, 1.45, 1.9, .7, la * .55, la * .74)
beside("ancient ascent", ASCENT, 1.3, 1.0, .6, la + 5, la + hl.L - 4)
nl = NWL.L; qa = NWL.near(H((58, 91)))[0]; qb = NWL.near(H((160, 190)))[0]; qc = NWL.near(H((228, 174)))[0]
beside("terrace ascent", NORTHW, -1.4, 1.7, .7, qa, qc - 1, "the TERRACE ASCENT, from the north-west between walls up to the Western Enclosure"); beside("terrace ascent", NORTHW, 1.4, 1.7, .7, qa, qb)

# ------------------------------------------------------------------------------------------------------------ granite: the kopje's boulders
WAYL = [Line([p[:2] for p in w]) for w in HILLWAYS]
ROCKS = []
def granite(nm, at, rx, rz, h, r_, rest=False, cleft=0, sides=18, flat=False, about=None):
    """a rounded mass of granite, lumpy, with a few flat joint faces: widest at two fifths of its height, tucked in at the foot; `rest` its underside round too (it lies on another), `flat` its top broad enough to carry one, `cleft` -1 or 1 the half left or right of a split"""
    c = h * r_.uniform(.34, .5); F = (.12, .4, .7, .98, 1.22, 1.42) if sides > 11 else (.2, .7, 1.15); e = .45 if flat else r_.uniform(.62, .85)
    prof = ([(0, .42), (.09 * h, .74), (.22 * h, .93)] if rest else [(-1.5, .86), (0, .93), (.2 * h, .985)]) + [(c + (h - c) * math.sin(f), math.cos(f) ** e) for f in F]; n = r_.uniform(2.1, 3.2)
    ph = [(r_.uniform(0, 6.3), r_.uniform(-1, 1) * k * 1.3, k) for k in (2, 3, 3, 4)]; cuts = [(r_.uniform(0, 6.3), r_.uniform(.1, 1.1), r_.uniform(.8, .95)) for _ in range(3)]
    def pt(s, g, a):
        ca, sa = math.cos(a), math.sin(a); q = g * (abs(ca) ** n + abs(sa) ** n) ** (-1 / n); w = sum(v * math.sin(k * a + p_ + b * 2 * s / h) for v, (p_, b, k) in zip((.05, *(min(1, 3.5 / max(rx, rz)) * q_ for q_ in (.035, .03, .015))), ph)); q *= 1 + w - .06
        x, y, z = q * ca, s / h * 1.2 - .5, q * sa
        for d, up, far in cuts:
            nx, nz = math.cos(d), math.sin(d); over = x * nx + z * nz + y * up * .5 - far
            if over > 0: x, z = x - .8 * over * nx, z - .8 * over * nz
        x *= rx; z *= rz; m = .14 + .32 * max(0, s) / h
        if cleft: x = cleft * max(cleft * x, m)
        return x, s, z
    V = [pt(s, g, 2 * PI * k / sides) for s, g in prof for k in range(sides)]; m = len(prof); mid = lambda j, y: tuple(sum(V[j * sides + k][i] for k in range(sides)) / sides if i != 1 else y for i in range(3)); V += [mid(0, prof[0][0]), mid(m - 1, h * 1.003)]; F = []
    for j in range(m - 1):
        for k in range(sides): a, b = j * sides + k, j * sides + (k + 1) % sides; F += [a, a + sides, b, b, a + sides, b + sides]
    for k in range(sides): F += [m * sides, k, (k + 1) % sides, m * sides + 1, (m - 1) * sides + (k + 1) % sides, (m - 1) * sides + k]
    ROCKS.append(A(nm, {"type": "mesh", "verts": [r4(round(c, 3)) for v in V for c in v], "faces": F, "at": at}, about))


BASES = []                                                                     # (each boulder's ellipse on the ground: the rock lies bare round it)
def boulder(c, rx, rz, h, rot=0.0, raw=False, clear=.85, split=False):
    """a boulder on the ellipse rx x rz (plan pixels) round c, h m over the ground, drawn in till a way past it has `clear` m free; a tall one is two, the upper resting on the lower; `split` cleft in two"""
    (x, z) = c if raw else H(c); k = 1 if raw else .2942; rx, rz = rx * k, rz * k; r_ = random.Random(len(BASES) + 7); yaw = -math.radians(rot) + (0 if raw else math.radians(19.9)); ca, sa = math.cos(yaw), math.sin(yaw)
    f = 1.0
    for L in WAYL:
        for q in range(int(L.L * 2)):
            p = L.at(q / 2); u, v = p[0] - x, p[1] - z; a, b = u * ca - v * sa, u * sa + v * ca; d = math.hypot(a, b)
            if d > max(rx, rz) + 2: continue
            q_ = d / (math.hypot(a / rx, b / rz) or 1e-6); f = min(f, max(.2, (d - clear) / (q_ * 1.08)))
    if f < .3: print("boulder", c, "on a way: left out", round(f, 2)); return
    rx, rz = rx * f, rz * f; y0 = min(gy(x + u, z + v) for u in (-rx * .7, rx * .7) for v in (-rz * .7, rz * .7)); nm = f"great boulder {len(BASES) + 1}"
    BASES.append((x, z, rx, rz, yaw)); ab = "the KOPJE's own granite: boulders as big as houses, some split, some lying on others, the walls built from one to the next" if len(BASES) == 1 else None; at = lambda y, da=0, du=0, dv=0: [[r4(x + du), r4(y), r4(z + dv), r4(yaw + da)]]
    m = min(rx, rz)
    if split:
        for sg in (-1, 1): granite(f"{nm} half {(sg + 3) // 2}", at(y0), rx, rz, h * (1 if sg < 0 else .88), r_, cleft=sg, about=ab if sg < 0 else None)
    elif h > 1.3 * m and not raw and (u := r_.random()) < .62:
        if u < .3:                                                             # (cleft by a joint, the halves a hand apart)
            for sg in (-1, 1): granite(f"{nm} half {(sg + 3) // 2}", at(y0), rx, rz, h * (1 if sg < 0 else r_.uniform(.72, .95)), r_, cleft=sg, about=ab if sg < 0 else None)
        else:                                                                  # (a flatter one lying on a tall one)
            h1 = h * r_.uniform(.66, .78); granite(nm, at(y0), rx, rz, h1, r_, flat=True, about=ab); g = r_.uniform(.78, 1.0); e = r_.uniform(0, 6.28); granite(f"{nm} upper", at(y0 + h1 - min(.8, .1 * h1 + .2), r_.uniform(-.7, .7), .16 * m * math.cos(e), .16 * m * math.sin(e)), rx * g, rz * g * .9, h - h1 + .6, r_, rest=True, sides=16)
    else: granite(nm, at(y0), rx, rz, h, r_, sides=22 if m > 6 else 16, about=ab)
    OBST.append((Line([(x - ca * max(0, rx - rz), z + sa * max(0, rx - rz)), (x + ca * max(0, rx - rz) + .01, z - sa * max(0, rx - rz))]), min(rx, rz) if rx >= rz else rz))
SPLIT = {(322, 309), (310, 88), (568, 350), (306, 107), (249, 337)}
for q in [((272, 250), 13, 11, 7), ((295, 247), 8, 7, 6), ((283, 286), 29, 25, 13), ((322, 309), 22, 19, 11), ((325, 276), 8, 6, 3.5), ((280, 157), 26, 13, 9, 12), ((277, 178), 11, 10, 8), ((305, 167), 10, 10, 7), ((295, 188), 9, 9, 6), ((248, 180), 8, 6, 3),
          ((337, 200), 28, 17, 12, 50), ((203, 48), 10, 10, 5), ((272, 62), 11, 10, 5.5), ((310, 88), 14, 11, 7), ((328, 107), 16, 16, 9), ((306, 107), 8, 7, 5), ((314, 130), 7, 9, 5), ((358, 238), 27, 18, 14, -55), ((386, 230), 20, 20, 15), ((408, 230), 17, 20, 13),
          ((441, 230), 30, 20, 16, -25), ((482, 232), 10, 15, 8), ((490, 197), 12, 13, 6), ((365, 255), 9, 5, 4, -30), ((374, 273), 13, 13, 10), ((389, 279), 5, 11, 6, 20), ((400, 300), 15, 15, 8), ((360, 303), 9, 8, 5), ((373, 326), 13, 14, 10), ((408, 337), 6, 12, 5.5, 25),
          ((468, 303), 17, 18, 17), ((474, 335), 17, 17, 18), ((500, 318), 26, 32, 21.5), ((531, 315), 20, 34, 20), ((510, 346), 22, 13, 15, -8), ((569, 294), 15, 18, 9), ((568, 350), 21, 31, 12), ((532, 378), 11, 14, 6), ((488, 387), 28, 11, 6, 36),
          ((468, 417), 30, 17, 8, 32), ((249, 337), 10, 8, 4), ((267, 343), 7, 6, 3.5), ((440, 300), 10, 7, 6, -20)]: boulder(*q, split=q[0] in SPLIT)
# the balcony: two boulders lying level across others, a lookout over the Eastern Enclosure
ROCKS.append(A("balcony boulder", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in curve(Hs((406, 283), (411, 272), (418, 267), (424, 269), (433, 273), (443, 275), (446, 280), (436, 289), (420, 295), (410, 293)), 1.2, True)][::-1]}, "height": 9.4, "batter": {"out": -.5, "power": 1}, "at": [[0, 57.0, 0, 0]], "walked": True}, "the BALCONY: level boulder tops with a parapet, looking down into the Eastern Enclosure"))

# ------------------------------------------------------------------------------------------------------------ steps and paths
STEPS = defaultdict(list)
def climb(W, w, solid=False, rise=.18):
    """a step wherever the way has risen `rise`: a block as long as the tread and the next"""
    P = [(p[0], p[1], p[2] if len(p) > 2 else None) for p in W]; L = Line([p[:2] for p in P]); Y = [p[2] for p in P]
    def yat(q): i = next((i for i in range(len(L.S) - 1) if L.S[i + 1] >= q), len(L.S) - 2); return lerp(Y[i], Y[i + 1], (q - L.S[i]) / ((L.S[i + 1] - L.S[i]) or 1))
    qs, q = [], 0.0
    while q < L.L:
        q += .02
        if yat(q) >= yat(0) + rise * (len(qs) + 1) - 1e-6: qs.append(q)
    for k, q in enumerate(qs):
        run, y = (qs[k + 1] if k + 1 < len(qs) else q + .6) - q, yat(0) + rise * (k + 1); (x, z), (ex, ez) = L.at(q), L.dir(q + min(run, 1) / 2, .4)
        ln = math.ceil(min(run, 2.2) * 5 + 1) / 5 if solid else .62 if run < .5 else .9; hh = math.ceil((y - gy(x, z) + .3) * 2) / 2 if solid else .75
        STEPS[(w, ln, hh)].append([r4(x + ex * (ln / 2 - .05)), r4(y - hh), r4(z + ez * (ln / 2 - .05)), r4(math.atan2(ex, ez))])
climb(ASCENT, 1.7)
balY = [60.06, 60.06, 60.06, 60.8, 61.6, 62.4, 63.2, 64.0, 64.7, 65.5, 66.4]
bk = Line(Hs((415, 358), (425, 345), (433, 330), (441, 319), (449, 306), (452, 292), (456, 276), (452, 262), (440, 258), (428, 262), (421, 268)))
def by_(p): q = bk.near(p)[0]; i = next((i for i in range(len(bk.S) - 1) if bk.S[i + 1] >= q), len(bk.S) - 2); return lerp(balY[i], balY[i + 1], (q - bk.S[i]) / (bk.S[i + 1] - bk.S[i]))
BALC3 = [(*p, by_(p)) for p in BALC] + [(*H((424, 276)), 66.4)]
climb(BALC3, 1.4, True)
for i, ((w, ln, hh), at) in enumerate(STEPS.items()): ROLE["paving"].append(A(f"stair stones {i + 1}", {"type": "box", "width": w, "length": ln, "height": hh, "at": at, "walked": True}, "the ascent's steps: granite slabs from wall to wall" if not i else None))

# ------------------------------------------------------------------------------------------------------------ the Eastern Enclosure: terraces, birds
def terr(nm, P, y): poly(nm, Hs(*P), 58.5, y, None, "daga")
terr("eastern terrace 1", ((411, 341), (418, 329), (428, 321), (431, 326), (424, 338), (418, 349), (408, 352)), 60.45); terr("eastern terrace 2", ((446, 332), (452, 326), (463, 330), (466, 348), (459, 354), (450, 346)), 60.45); terr("eastern terrace 3", ((452, 333), (463, 334), (465, 346), (460, 350), (453, 344)), 60.9)
poly("eastern enclosure floor", Hs((393, 352), (410, 339), (430, 318), (450, 318), (468, 345), (463, 362), (452, 371), (440, 375), (425, 377), (408, 373), (396, 365)), 59.0, 60.06, "the floor of the Eastern Enclosure, the most sacred place of the hill", "daga")
S_ = defaultdict(lambda: ([], []))
class Lofts:
    """a small carved thing of several lofts, all of one stuff, placed together"""
    def __init__(s, nm, about=None, role=None): s.nm, s.about, s.parts, s.role = nm, about, [], role or nm
    def l(s, axis, secs, sides=8, sm=1): s.parts.append(({"type": "loft", "axis": axis, "sides": sides, "smooth": sm, "sections": [dict(zip(("s", "u", "v", "a", "b"), map(r4, q))) for q in secs]}, 0, 0, 0)); return s
    def at(s, places):
        for i, (p, *_) in enumerate(s.parts): ROLE[s.role].append(A(f"{s.nm} {i + 1}", {**p, "at": [[r4(c) for c in q] for q in places]}, s.about if not i else None))
bird = Lofts("soapstone bird", "the ZIMBABWE BIRDS: eight were found, carved in soapstone, part eagle and part man (lips for a beak, toes for talons), wings folded, legs on a ring; ancestors' messengers, perhaps the ancestors", "soapstone")
bird.l("y", [(.1, 0, -.02, .045, .045), (.15, 0, -.005, .076, .07), (.22, 0, .01, .09, .084), (.285, 0, .012, .083, .076), (.33, 0, .012, .058, .056), (.36, 0, .016, .041, .044), (.39, 0, .026, .042, .05), (.42, 0, .032, .045, .057), (.445, 0, .03, .037, .047), (.462, 0, .024, .012, .016)], 14, 1)
bird.l("z", [(.066, 0, .421, .028, .017), (.1, 0, .417, .022, .015), (.126, 0, .406, .011, .011), (.134, 0, .394, .004, .005)], 8); bird.l("z", [(.066, 0, .396, .025, .011), (.1, 0, .393, .018, .009), (.112, 0, .392, .006, .004)], 8)
bird.l("y", [(-.08, 0, -.112, .034, .01), (.02, 0, -.103, .046, .015), (.14, 0, -.075, .05, .02), (.2, 0, -.055, .03, .012)], 8)
WING = [(-.045, .026, -.108, .007, .012), (.05, .054, -.09, .013, .032), (.15, .086, -.05, .017, .054), (.25, .096, -.012, .017, .062), (.31, .08, .002, .013, .045), (.335, .06, .004, .006, .02)]
for sx in (-1, 1):
    bird.l("y", [(s, sx * u, v, a, b) for s, u, v, a, b in WING], 8); bird.l("y", [(.02, sx * .036, .018, .018, .02), (.08, sx * .038, .012, .02, .023), (.13, sx * .042, .004, .03, .036), (.17, sx * .04, 0, .02, .03)], 8)
    for k in (-1, 0, 1): bird.l("z", [(.02, sx * .036 + k * .013, .036, .006, .009), (.062, sx * .038 + k * .017, .033, .006, .008), (.078, sx * .038 + k * .018, .03, .003, .004)], 5)
lines = Lofts("bird feathers", "the wings' feathers, cut in bands, and the eyes", "soapdark")
for sx in (-1, 1):
    for f in (-.55, -.1, .35): lines.l("y", [(s + .01, sx * (u + a * .82), v + f * b, .004, .004) for s, u, v, a, b in WING[:5]], 4)
    lines.l("x", [(sx * .037 - .004, .05, .428, .008, .008), (sx * .037 + .004, .05, .428, .006, .006)], 6)
BIRDS = [((415, 335), 60.45, 1.05), ((420, 332), 60.45, 1.25), ((425, 327), 60.45, .95), ((455, 338), 60.9, 1.2), ((460, 343), 60.9, 1.0), ((459, 336), 60.9, 1.35)]
place = []
for i, (p, y, h) in enumerate(BIRDS): x, z = H(p); cx, cz = H((430, 352)); place.append((x, y, z, math.atan2(cx - x, cz - z), h))
x, z = H((150, 268)); place.append((x, 60, z, Q, 1.1)); place.append((138, None, 24, 2.6, 1.15))
for i, (x, y, z, a, h) in enumerate(place):
    y = gy(x, z) if y is None else y; ROLE["soapstone"].append(A(f"bird pillar {i + 1}", {**rough_stone(.24 if i == 1 else .19, .19, h, seed=40 + i, sink=.4, n=3.2, taper=.8, top=.95, rough=.03, sides=8), "at": [[r4(x), r4(y), r4(z), r4(a)]]}, "their pillars, a metre and more tall" if not i else None))
ON = [(x, (gy(x, z) if y is None else y) + h - .02, z, a) for x, y, z, a, h in place]; bird.at(ON); lines.at(ON); ROLE["soapstone"].append(A("bird rings", {"type": "ring", "count": 14, "rOuter": .088, "rInner": .05, "height": .036, "y": 0, "place": [[r4(c) for c in q] for q in ON], "solid": True, "glass": False}, "the ring under the birds' feet"))
x, y, z, a, h = place[1]; croc = Lofts("crocodile", "a crocodile climbs the best-known pillar toward its bird", "soapstone")
croc.l("y", [(.16, .03, .088, .006, .012), (.32, -.012, .092, .013, .02), (.46, 0, .094, .024, .026), (.6, 0, .096, .038, .034), (.76, 0, .095, .035, .032), (.86, 0, .092, .022, .026), (.92, 0, .092, .031, .028), (.99, 0, .088, .018, .02), (1.07, 0, .085, .012, .013)], 10)
for sx in (-1, 1):
    for q, d in ((.55, -.035), (.79, .035)): croc.l("x", [(min(sx * .03, sx * .1) + e * .07, .092, q + d * ((e if sx > 0 else 1 - e)), .013, .011) for e in (0, .5, 1)], 6)
croc.at([(x, y, z, a)])

# the frieze of the Eastern Enclosure: blocks set cornerwise; more on the ascent and the platform
el = Line(EW); at = []
for k in range(int(9.2 / .2)):
    q = el.L - 1.2 - k * .2; (x, z), (ex, ez) = el.at(q), el.dir(q); o = (-ez, ex); u = .75 + .08 * .5 - .02
    at += [[r4(x - o[0] * -u), r4(63.3 + j * .17), r4(z - o[1] * -u), r4(math.atan2(o[0], o[1]) + PI / 4)] for j in range(2)]
ROLE["frieze"].append(A("dentelle frieze", {"type": "box", "width": .15, "length": .15, "height": .155, "at": at}, "blocks set with a corner outward, in two courses"))
for p in ((398, 365), (408, 371), (420, 375), (434, 375), (447, 372), (456, 366)): x, z = H(p); q = el.near((x, z))[0]; (x, z) = el.at(q); MONO[R.randrange(4)].append([r4(x), 64.0, r4(z), r4(R.uniform(0, 3))])
for p in ((185, 215), (190, 225)): MONO[1].append([*(lambda q: [r4(q[0]), 0, r4(q[1])])(G(p)), .4])
for k, at in MONO.items(): ROLE["monolith"].append(A(f"monoliths {k + 1}", {**rough_stone((.42, .34, .5, .38)[k], (.18, .15, .17, .22)[k], (1.9, 1.3, 2.5, 1.6)[k], seed=k + 3, sink=.5, taper=.75, top=.7, rough=.09, sides=8), "at": at}, "MONOLITHS: unhewn slabs of granite and slate set upright in the wall tops" if not k else None))
ROLE["stone"].append(A("wall turrets", {"type": "column", "radius": .52, "taper": .62, "height": 1.35, "sides": 12, "at": ROLE.pop("_turret")}, "small solid turrets on the western wall, between the monoliths"))

# ============================================================================================================ THE VALLEY: enclosures of the ruler's kin and officers
osm_wall = lambda i, h=1.7, w=.8, rev=False: valleywall("valley walls", way_(i), h, w)
def valleywall(group, P, h, w, gates=(), closed=False, **k):
    """a wall of the valley, open wherever one of the ways goes through it"""
    L = Line(P, closed); g = list(gates); q = 0
    while q < L.L:
        p = L.at(q)
        if any(W.near(p)[1] < .35 for W in ALLWAYS) and not any(math.dist(p, x[0]) < 4 for x in g): g.append((p, 2.6))
        q += .3
    return stone(group, P, h, w, g, closed=closed, **k)
RINGS = []
def compound(nm, c, r, gates, h=2.0, w=.85, sq=.82, about=None):
    P = [(c[0] + r * math.sin(a) * (1 + .07 * math.sin(3 * a + c[0])), c[1] + sq * r * math.cos(a) * (1 + .07 * math.cos(2 * a + c[1]))) for a in [2 * PI * k / 40 for k in range(40)]]
    valleywall(nm, P, h, w, [((c[0] + r * math.sin(g), c[1] + sq * r * math.cos(g)), 1.3) for g in gates], closed=True, about=about); RINGS.append((nm, c, r, P))
MAUCH = [*way_(335664990)[:-1], (90.2, 146.7), (90.4, 142.9), (91.8, 140.9), (94, 139), (97.4, 138.1), *way_(335665010)[1:]]
valleywall("mauch enclosure", MAUCH, 2.0, .9, [((95.7, 138.5), 1.4), ((90.2, 150.5), 1.3)], closed=True, about="the MAUCH enclosure, its walls as found (OpenStreetMap)"); RINGS.append(("mauch enclosure", (104, 153), 14, MAUCH))
compound("renders enclosure", (46, 92), 13, (3.9, 1.2), about="the RENDERS enclosure, where in 1902 a hoard lay together: iron gongs, coils of wire, glass beads by the thousand, a Persian bowl and Chinese celadon")
compound("posselt enclosure", (70, 18), 15, (4.6, .9)); compound("philips enclosure", (140, 28), 15, (4.4, 1.4)); compound("maund enclosure", (212, -13), 14, (4.9, 2.2)); compound("enclosure number one", (-37, 114), 9.5, (2.0,))
for i in (335664993, 335664995, 335664997, 335664999, 335665004, 335665006, 335665007, 335665008, 335665012): osm_wall(i)

# ============================================================================================================ THE HOUSES
HOUSES, FEET = defaultdict(list), []
on = lambda r, deg: (r4(r * math.sin(math.radians(deg))), r4(r * math.cos(math.radians(deg))))
KIND = {"great house": (4.2, 3.0, 20), "kitchen house": (3.0, 2.2, 14), "sleeping house": (2.6, 2.15, 12), "small house": (2.15, 2.1, 9)}


def house(kind, p, face, y=None, slack=.9):
    """a house at p, its door toward the bearing `face` (0 south, pi/2 east); on the highest ground it touches"""
    r = KIND[kind][0] + (1.1 if kind == "great house" else .55); g = [gy(p[0] + r * math.sin(a), p[1] + r * math.cos(a)) for a in [k * PI / 6 for k in range(12)]]
    top = max(g) if y is None else y
    drop = lambda b: top + .1 - gy(p[0] + (r + .35) * math.sin(b), p[1] + (r + .35) * math.cos(b))
    if y is None: face = next((b for d in (0, .4, -.4, .8, -.8, 1.2, -1.2, 1.7, -1.7, 2.3, -2.3, PI) for b in [face + d] if drop(b) < .4), face)   # (the door where one step is enough)
    HOUSES[kind].append([r4(p[0]), r4(top + .3), r4(p[1]), r4(face)]); FEET.append((p[0], p[1], r)); return top


def fits(x, z, r, gap=.6, way=1.0):
    return all(math.dist((x, z), f[:2]) > r + f[2] + gap for f in FEET) and all(L.near((x, z))[1] > r + way for L in ALLWAYS) and all(L.near((x, z))[1] > r + h + gap for L, h in OBST)


toward = lambda p, q: math.atan2(q[0] - p[0], q[1] - p[1])
# inside the Great Enclosure: on the floors the diggers found or where the courts leave room
for kind, p, q in (("kitchen house", (292, 172), (308, 110)), ("sleeping house", (320, 128), (308, 170)), ("kitchen house", (318, 362), (345, 380)), ("great house", (300, 262), (345, 240)), ("kitchen house", (186, 262), (215, 300)), ("sleeping house", (212, 325), (240, 290)),
                   ("sleeping house", (243, 375), (265, 340)), ("kitchen house", (190, 152), (222, 170)), ("sleeping house", (228, 85), (255, 80)), ("kitchen house", (470, 255), (425, 270)), ("sleeping house", (430, 215), (415, 250)), ("sleeping house", (462, 322), (420, 330)), ("sleeping house", (160, 225), (190, 225))):
    house(kind, G(p), toward(G(p), G(q)), 0.0)
# on the hill
for kind, p, q in (("great house", (182, 262), (215, 280)), ("sleeping house", (150, 245), (170, 262)), ("sleeping house", (222, 258), (210, 275)), ("kitchen house", (318, 344), (332, 352)), ("small house", (212, 88), (235, 95)), ("small house", (225, 118), (240, 100)), ("small house", (346, 158), (330, 170)), ("small house", (520, 262), (500, 262))):
    house(kind, H(p), toward(H(p), H(q)))
# the enclosures of the valley: one large house and three or four about a court, linked to the wall
for nm, c, r, P in RINGS:
    big = nm not in ("enclosure number one",); k0 = c[0]
    if big: house("great house", (c[0] - 1.5, c[1] - .28 * r), 0)
    for k in range(9):
        a = k0 + k * 2 * PI / 9
        for f in (.6, .52):
            p = (c[0] + f * r * math.sin(a), c[1] + f * .85 * r * math.cos(a)); kd = ("kitchen house", "sleeping house", "small house")[k % 3]
            if fits(*p, KIND[kd][0] + .5, .7, .6): house(kd, p, toward(p, c)); break
# the town: small houses close together, in yards
def scatter(n, box, kinds, gap, ok=lambda x, z: True, tries=9000):
    k = 0
    for _ in range(tries):
        if k >= n: break
        x, z = R.uniform(box[0], box[2]), R.uniform(box[1], box[3]); kd = R.choice(kinds); r = KIND[kd][0] + .55
        if slope(x, z, 3) > .115 or not ok(x, z) or not fits(x, z, r, gap) or OL.near((x, z))[1] < r + 7 or inside(x, z, OUTP): continue
        near = min(FEET, key=lambda f: math.dist((x, z), f[:2])); house(kd, (x, z), toward((x, z), near) if math.dist((x, z), near[:2]) < 14 else R.uniform(0, 6)); k += 1
    return k
OUTP = [OL.at(q) for q in range(0, int(TOTAL), 2)]
TOWN = [scatter(34, (-120, 95, 22, 262), ("small house", "small house", "kitchen house"), .9), scatter(28, (-40, 20, 130, 135), ("small house", "sleeping house", "kitchen house"), 1.2), scatter(20, (55, 130, 175, 255), ("small house", "small house", "sleeping house"), 1.0),
        scatter(16, (-90, -160, 60, 20), ("small house", "sleeping house"), 2.0), scatter(10, (150, -60, 255, 60), ("small house", "kitchen house"), 1.5)]
print("houses", {k: len(v) for k, v in HOUSES.items()}, TOWN)


def goods(nm, secs, sides=8, col="pot", about=None): return lambda at: ROLE[col].append(A(nm, {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": [{"s": s, "a": a, "b": a} for s, a in secs], "at": at}, about))
def spots(kind, L):
    """the places of a thing in every house of a kind: L [(x, y, z, yaw)] in the house's own frame"""
    out = []
    for X, Y, Z, w in HOUSES[kind]:
        c, s = math.cos(w), math.sin(w); out += [[r4(X + x * c + z * s), r4(Y + y), r4(Z - x * s + z * c), r4(w + a)] for x, y, z, a in L]
    return out
SP = lambda f: [q for k in KIND for q in spots(k, f(k))]
item = lambda nm, it, at, **k: A(nm, {"type": "item", "item": "items/" + it, "at": at, "solid": False, "markers": False, **k})
for i, (kind, (r, h, n)) in enumerate(KIND.items()):
    P = HOUSES[kind]; ri = r - .24; big = kind == "great house"; ring = lambda **k: {"type": "ring", "count": n, "y": 0, "place": P, "solid": True, "glass": False, **k}
    disc = lambda R_, y0, y1, **k: {"type": "prism", "plan": {"sides": 24, "radius": R_}, "height": r4(y1 - y0), "at": [[x, r4(y + y0), z, a] for x, y, z, a in P], "walked": True, **k}
    ROLE["daga"] += [A(f"{kind} step", disc(r + (1.1 if big else .5), -1.7, -.2), "a doorstep all round: the houses stood on daga plinths" if not i else None), A(f"{kind} floor", disc(r + (.75 if big else .12), -1.2, 0), None)]
    ROLE["wall" if i % 2 == 0 else "wall two"] += [A(f"{kind} wall", ring(rOuter=r, rInner=ri, height=h, at=list(range(1, n))), "solid DAGA walls a span thick: granite sand and clay, smoothed while wet" if not i else None),
        A(f"{kind} door", ring(rOuter=r, rInner=ri, height=h, at=[0], solid=False, opening={"at": 0, "width": 1.12, "sill": 0, "springing": 1.72, "head": {"profile": "flat"}}))]
    ROLE["incised"].append(A(f"{kind} band", ring(rOuter=r + .02, rInner=r - .06, height=.42, y=.95, at=list(range(1, n))), "a band of chevrons and lozenges, pressed and painted in the daga" if not i else None))
    ROLE["bench"].append(A(f"{kind} bench", ring(rOuter=ri + .02, rInner=ri - .55, height=.38, at=[k for k in range(n) if n * .14 < k < n * .36], walked=True), "moulded benches along the wall" if not i else None))
    q = 0
    for w, d, y in ((1.7, .8, .16), (1.35, .55, .32), (1.0, .32, .5)):         # the pot stand opposite the door
        q += 1; ROLE["bench"].append(A(f"{kind} pot stand {q}", {"type": "box", "width": w, "length": d, "height": y, "at": spots(kind, [(0, 0, -(ri - .2 - d / 2), 0)])}, "the stepped POT STAND opposite the door (the chikuva, where a family still speaks to its ancestors)" if not i and q == 1 else None))
    ROLE["bench"].append(A(f"{kind} hearth", {"type": "ring", "count": 10, "rOuter": .46, "rInner": .34, "height": .1, "y": 0, "place": P, "solid": True, "glass": False}, "the hearth's daga kerb" if not i else None))
    rr, sd, th = 5.75 if big else r + .46, 20 if big else 16, .18; rise = rr * .92
    soffit = lambda q: (rise - th) * (1 - q / math.cos(PI / sd) / (rr - th)); eave = h - .09 - soffit(r)  # (the cone's underside meets the wall's outer edge)
    roof = {"type": "dome", "sides": sd, "radius": rr, "thickness": th, "head": {"profile": "trigonal", "rise": r4(rise)}, "cap": False, "at": [[x, r4(y + eave), z, a] for x, y, z, a in P]}
    if big: ROLE["wood"].append(A("verandah posts", {"type": "column", "radius": .07, "height": r4(eave + soffit(4.75) + .04), "sides": 7, "at": spots(kind, [(on(4.75, a)[0], 0, on(4.75, a)[1], 0) for a in range(12, 360, 24)])}, "posts carry the great houses' eaves round a verandah"))
    ROLE["roof"].append(A(f"{kind} roof", roof, "THATCH of dry grass on a cone of poles" if not i else None))
    A(f"{kind} room", {"type": "interior", "plan": {"points": [list(on(ri - .04, a)) for a in range(0, 360, 30)]}, "height": 2.6, "at": P})
    A(f"{kind} door marker", {"type": "marker", "role": "door", "at": spots(kind, [(0, 0, r - .12, 0)]), "data": {"w": 1.12, "h": 1.72}}); x, z = on(r - .75, 260); A(f"{kind} sleepers", {"type": "marker", "role": "bed", "at": spots(kind, [(x, .06, z, math.radians(260))])})
    if big: A("hearth fires", {"type": "marker", "role": "fire", "at": P, "data": {"r": .2, "h": .4}})
RI = {k: v[0] - .24 for k, v in KIND.items()}
pol = lambda k, inn, deg, y=0, a=0: (on(RI[k] - inn, deg)[0], y, on(RI[k] - inn, deg)[1], math.radians(deg) + a)
STAND = [(-.32, .5), (.02, .5), (.34, .5), (-.55, .32), (.56, .32)]
goods("beer pots", [(0, .08), (.13, .175), (.25, .155), (.31, .085), (.36, .1)], 6, about="burnished black graphite pots, in three sizes, on the stand")(SP(lambda k: [(x, .5, -(RI[k] - .36), 0) for x, y in STAND[:3]]))
goods("small pots", [(0, .06), (.09, .115), (.16, .075), (.2, .085)], 6)(SP(lambda k: [(x, .32, -(RI[k] - .56), 0) for x in (-.4, .4)] + [(-.1, 0, .02, 0)]))
goods("water jars", [(0, .12), (.22, .29), (.42, .23), (.54, .11), (.62, .14)], 8, "jar")(SP(lambda k: [pol(k, .42, 30)] + ([pol(k, .42, 335)] if k != "small house" else [])))
ROLE["mat"].append(A("sleeping mats", {"type": "box", "width": .8, "length": 1.75, "height": .03, "at": SP(lambda k: [pol(k, .75, 262, 0, Q)] + ([pol(k, .8, 300, 0, Q)] if k in ("great house",) else []))}, "sleeping mats of reed"))
ROLE["wood"].append(A("headrests", {"type": "box", "width": .22, "length": .08, "height": .13, "at": SP(lambda k: [(lambda q: (q[0], .03, q[2], q[3]))(pol(k, .75, 262, 0, Q))])}, "wooden headrests"))
ROLE["wood"].append(A("stools", {"type": "column", "radius": .17, "taper": .88, "height": .3, "sides": 9, "at": SP(lambda k: [(.75, 0, .35, 0)] + ([(-.8, 0, .3, 0), (.9, 0, -.5, 0)] if k == "great house" else []))}, "stools, cut from one block"))
ROLE["stonegoods"].append(A("grindstones", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": .17, "b": .27}, {"s": .12, "a": .19, "b": .3}, {"s": .16, "a": .14, "b": .24}], "at": SP(lambda k: [(-.8, 0, .55, .5)] if k != "great house" else [(-1.6, 0, 1.9, .5)])}, "grindstones for millet and sorghum"))
gr = HOUSES["great house"]; SG = lambda L: spots("great house", L)
item("spears", "weapons/spear", SG([(-3.2, .0, 1.9, 0)])[:6]); item("baskets", "tools/basket", SP(lambda k: [pol(k, .4, 48)] if k == "great house" else [])); item("hoes", "tools/hoe", SP(lambda k: [pol(k, .22, 318)] if k == "small house" else []))
item("trade bowls", "tableware/bowl", SG([pol("great house", .28, a, .38) for a in (72, 84)])[:14]); item("celadon", "tableware/tea-bowl", SG([pol("great house", .28, 96, .38)])[:7])
gong = Lofts("iron gongs", "double iron gongs, a ruler's sign from the Congo to the Limpopo", "iron")
for sx in (-1, 1): gong.l("y", [(0, sx * .085, 0, .075, .045), (.12, sx * .08, 0, .06, .035), (.26, sx * .06, 0, .03, .02), (.31, sx * .04, 0, .014, .012)], 8)
gong.l("y", [(.28, 0, 0, .045, .012), (.36, 0, 0, .014, .012), (.5, 0, 0, .012, .012)], 6); gong.at(SG([pol("great house", .3, 60, .38)]))
ROLE["beads"].append(A("bead strings", {"type": "ring", "count": 12, "rOuter": .09, "rInner": .072, "height": .018, "y": 0, "place": SG([pol("great house", .2, 108, .38), pol("great house", .4, 112, .38)]), "solid": True, "glass": False}, "glass beads from India, come up from Sofala and Kilwa on the coast"))
ROLE["copper"].append(A("copper ingots", {"type": "box", "width": .24, "length": .05, "height": .04, "at": [q for a in (0, Q) for q in SG([pol("great house", .3, 120, .38, a)])]}, "copper ingots cast as crosses")); ROLE["wood"].append(A("spindles", {"type": "column", "radius": .008, "height": .3, "sides": 5, "at": SG([(1.35, 0, -.9, 0)])[:4] + SP(lambda k: [(.5, 0, -.75, 0)] if k == "sleeping house" else [])}))
ROLE["pot"].append(A("spindle whorls", {"type": "column", "radius": .025, "height": .012, "sides": 10, "at": [[x, y, z, a] for x, y, z, a in SG([(1.35, 0, -.9, 0)])[:4] + SP(lambda k: [(.5, 0, -.75, 0)] if k == "sleeping house" else [])]}, "spindle whorls cut from potsherds: cotton was spun and woven here"))
# daga walls and stone links between house and enclosure wall, as excavated
def link(p, r):
    L, h = min(((L, h) for L, h in OBST if L.L > 1), key=lambda o: o[0].near(p)[1] - o[1]); q, d = L.near(p); x, z = L.at(q)[:2]
    if r + .4 < d - h < r + 3.2 and all(W.near(((x + p[0]) / 2, (z + p[1]) / 2))[1] > 1.4 for W in ALLWAYS):
        u = ((x - p[0]) / d, (z - p[1]) / d); stone("daga links", [(p[0] + u[0] * (r - .1), p[1] + u[1] * (r - .1)), (p[0] + u[0] * (d - h + .1), p[1] + u[1] * (d - h + .1))], 1.7, .28, bat=.02, ends=(False, False), about="low daga walls join the houses to the stone, making courts of the gaps")
base = [(q[0], q[2], KIND[k][0]) for k in KIND for q in HOUSES[k] if k != "great house"]
for x, z, r in base[:]:
    if inside(x, z, INNER) or any(inside(x, z, P) for *_, P in RINGS): link((x, z), r)

# grain bins on stones, a drying floor, the cattle kraal
BIN = []
for _ in range(4000):
    if len(BIN) > 26: break
    f = R.choice(FEET[21:]); a = R.uniform(0, 6.3); p = (f[0] + (f[2] + 1.6) * math.sin(a), f[1] + (f[2] + 1.6) * math.cos(a))
    if fits(*p, .95, .4) and slope(*p, 2) < .13 and not inside(*p, INNER): BIN.append([r4(p[0]), r4(gy(*p)), r4(p[1]), r4(a)]); FEET.append((*p, .95))
ROLE["stone"].append(A("bin stones", {"type": "column", "radius": .8, "height": .75, "sides": 10, "at": [[x, r4(y - .4), z, a] for x, y, z, a in BIN]}, "grain bins stand on stones, clear of the damp"))
ROLE["wall"].append(A("grain bins", {"type": "loft", "axis": "y", "sides": 12, "smooth": 1, "sections": [{"s": 0, "a": .68, "b": .68}, {"s": .6, "a": .78, "b": .78}, {"s": 1.2, "a": .7, "b": .7}, {"s": 1.45, "a": .55, "b": .55}], "at": [[x, r4(y + .34), z, a] for x, y, z, a in BIN]}))
ROLE["roof"].append(A("bin roofs", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "a": 1.05, "b": 1.05}, {"s": .12, "a": 1.0, "b": 1.0}, {"s": .95, "a": .06, "b": .06}], "at": [[x, r4(y + 1.72), z, a] for x, y, z, a in BIN]}))
KC, KR = (-138, -74), 17
gyk = lambda a, r: (KC[0] + r * math.sin(a), KC[1] + r * math.cos(a)); ka = toward(KC, (-118, -66)); m = int(2 * PI * KR / .32)
for j, hh in enumerate((1.75, 2.05)):
    at = []
    for k in range(j, m, 2):
        a = 2 * PI * k / m
        if abs((a - ka + PI) % (2 * PI) - PI) < 1.6 / KR: continue
        x, z = gyk(a, KR + R.uniform(-.06, .06)); at.append([r4(x), r4(gy(x, z) - .5), r4(z), r4(a)])
    ROLE["pole"].append(A(f"kraal poles {j + 1}", {"type": "column", "radius": .085, "taper": .75, "height": hh, "sides": 5, "at": at}, "the CATTLE KRAAL: herds were the state's wealth, more of it than gold" if not j else None))
P = [gyk(ka + (1.7 + k * (2 * PI * KR - 3.4) / 60) / KR, KR + .02) for k in range(61)]
for j, y in enumerate((.55, 1.1)): ROLE["pole"].append(A(f"kraal rails {j + 1}", {"type": "sweep", "sharp": True, "step": 400, "closed": False, "caps": True, "profile": [[-.05, 0], [.05, 0], [.05, .1], [-.05, .1]], "path": [[r4(x), r4(gy(x, z) + y), r4(z)] for x, z in P]}))
cow = Lofts("cattle", "Sanga cattle, long-horned", "cow"); cow.l("z", [(-.78, 0, 1.0, .08, .12), (-.66, 0, .98, .24, .3), (-.2, 0, .93, .29, .36), (.3, 0, .98, .27, .36), (.55, 0, 1.12, .2, .32), (.85, 0, 1.22, .11, .17), (1.0, 0, 1.28, .11, .14), (1.2, 0, 1.18, .09, .1), (1.36, 0, 1.08, .06, .07)], 10)
for sx in (-1, 1):
    for z in (-.58, .42): cow.l("y", [(0, sx * .16, z, .05, .06), (.45, sx * .16, z, .045, .055), (.85, sx * .15, z, .09, .13)], 6)
horns = Lofts("cattle horns", None, "horn")
for sx in (-1, 1): horns.l("y", [(1.34, sx * .08, 1.02, .03, .03), (1.42, sx * .27, 1.02, .027, .027), (1.62, sx * .38, 1.05, .02, .02), (1.86, sx * .34, 1.0, .006, .006)], 5)
CO = []
while len(CO) < 17:
    x, z = gyk(R.uniform(0, 6.3), R.uniform(2, 14))
    if all(math.dist((x, z), (c[0], c[2])) > 2.9 for c in CO): CO.append((x, gy(x, z) - .03, z, R.uniform(0, 6.3)))
cow.at(CO); horns.at(CO)

# ------------------------------------------------------------------------------------------------------------ the courts lived in
OUTSIDE = defaultdict(list)                                                    # piece -> its places
SETS = {"hearth": (1.0, [("ash", 0, -.01, 0, 0), *[("hearth stone", .36 * math.sin(a), 0, .36 * math.cos(a), a) for a in (0, 2.1, 4.2)], ("beer pots", 0, .03, 0, 0), ("small pots", .75, 0, .3, 0), ("stools", -.8, 0, .2, 0)]),
        "firewood": (.95, [*[("log", .02 * i, .045 + .11 * j, -.3 + .14 * i + .07 * j, .03 * (i - 2)) for j in range(3) for i in range(5 - j)], ("log", .1, .02, .55, .5)]),
        "grinding": (.95, [("grindstones", 0, 0, 0, .3), ("yard basket", .62, 0, .25, 0), ("grain heap", .62, .2, .25, 0), ("small pots", -.55, 0, .35, 0)]),
        "drying": (1.15, [("drying mat", 0, 0, 0, 0), ("spread grain", 0, .03, .03, .04), ("yard basket", 1.0, 0, .3, 0)]),
        "pots": (.85, [("water jars", 0, 0, 0, 0), ("water jars", .62, 0, .15, 1), ("beer pots", .2, 0, .6, 0), ("beer pots", -.42, 0, .45, 0)]),
        "mortar": (.75, [("yard mortar", 0, 0, 0, 0), ("pestle", .03, .14, 0, 0), ("yard basket", .55, 0, .3, 0), ("grain heap", .55, .2, .3, 0)]),
        "cotton": (.8, [("yard basket", 0, 0, 0, 0), ("cotton heap", 0, .2, 0, 0), ("yard basket", .5, 0, .2, 0), ("cotton heap", .5, .2, .2, 0), ("stools", -.3, 0, .6, 0), ("spindles", -.05, 0, .55, 0), ("spindle whorls", -.05, 0, .55, 0)]),
        "loom": (1.7, [*[("loom peg", x, -.12, z, 0) for x in (-.48, .48) for z in (-1.21, 1.21)], ("loom beam", 0, .16, -1.2, 0), ("loom beam", 0, .16, 1.2, 0), ("warp", 0, .2, 0, 0), ("woven cloth", 0, .195, .8, 0), ("loom beam", 0, .215, .15, 0), *[("hearth stone", x, 0, .15, 1) for x in (-.6, .6)], ("yard basket", 1.05, 0, .6, 0), ("cotton heap", 1.05, .2, .6, 0)])}
DOORWAYS = [Line([(q[0], q[2]), (q[0] + (KIND[k][0] + 2.6) * math.sin(q[3]), q[2] + (KIND[k][0] + 2.6) * math.cos(q[3]))]) for k in KIND for q in HOUSES[k]]
floor_ = lambda x, z: 0.0 if inside(x, z, INNER) else gy(x, z)
def setout(kind, p, a, way=.7):
    """one of the SETS at p if it stands clear of walls, houses, doors, gates and ways"""
    r = SETS[kind][0]
    if not fits(*p, r, .25, way) or any(L.near(p)[1] < r + .55 for L in DOORWAYS) or slope(*p, 1.5) > (.05 if kind in ("firewood", "drying", "loom") else .2) or inside(*p, CT): return False
    for nm, x, y, z, b in SETS[kind][1]:
        c, s = math.cos(a), math.sin(a); X, Z = p[0] + x * c + z * s, p[1] - x * s + z * c; OUTSIDE[nm].append([r4(X), r4(floor_(X, Z) + y - .015), r4(Z), r4(a + b)])
    FEET.append((*p, r)); return True
CT = Gs((365, 410), (400, 402), (425, 412), (445, 390), (470, 378), (500, 360), (524, 350), (495, 405), (445, 443), (385, 449), (363, 444))       # (the tower's court is left bare)
WAYIN = [G((371, 66)), G((395, 150)), G((380, 230)), G((420, 340)), G((455, 380))], [G((124, 258)), G((210, 300)), G((275, 300)), G((380, 260))], [G((242, 40)), G((245, 100)), G((215, 145)), G((183, 195)), G((180, 235)), G((160, 262))]
ALLWAYS += [Line(w) for w in WAYIN]                                            # (inside, the walks between the gates and the tower stay free)
rl = random.Random(77)
for p, a in ((G((395, 290)), .4), (G((255, 330)), 1.2), ((100, 160), 0), ((50, 97), 1), ((78, 22), 2)):
    for k in range(60):
        if setout("loom", (p[0] + rl.uniform(-1, 1) * k * .12, p[1] + rl.uniform(-1, 1) * k * .12), a): break
def around(c, spread, kinds, n, tries=300):
    k = 0
    for _ in range(tries):
        if k >= n: break
        a, d = rl.uniform(0, 6.28), spread * math.sqrt(rl.random())
        if setout(kinds[k % len(kinds)], (c[0] + d * math.sin(a), c[1] + d * math.cos(a)), rl.uniform(0, 6.28)): k += 1
    return k
EVERY = ["hearth", "pots", "grinding", "firewood", "drying", "mortar", "cotton"]
got = [around(G(p), s, rl.sample(EVERY, 7), n) for p, s, n in (((400, 270), 9, 6), ((300, 300), 8, 4), ((200, 290), 8, 4), ((180, 160), 7, 4), ((310, 145), 7, 4), ((330, 360), 7, 3), ((450, 260), 8, 4), ((240, 100), 7, 3))]
got += [around(H(p), s, rl.sample(EVERY, 7), n) for p, s, n in (((185, 280), 13, 8), ((150, 250), 8, 3), ((318, 345), 7, 4), ((215, 100), 9, 4), ((335, 165), 8, 2), ((205, 215), 5, 1))]
got += [around(c, r * .8, rl.sample(EVERY, 7), 5) for _, c, r, _ in RINGS]
for k in ("kitchen house", "small house", "sleeping house"):
    for q in HOUSES[k]:
        if gy(q[0], q[2]) < 40 and not inside(q[0], q[2], INNER) and rl.random() < .6: got.append(around((q[0], q[2]), KIND[k][0] + 3, rl.sample(EVERY, 3), 1 + (rl.random() < .4), 40))
print("things set out in the courts and yards:", sum(got))
goat = Lofts("goats", "goats", "goat"); goat.l("z", [(-.4, 0, .5, .06, .08), (-.32, 0, .5, .12, .15), (0, 0, .47, .15, .18), (.26, 0, .5, .12, .17), (.36, 0, .6, .07, .11), (.44, 0, .7, .055, .07), (.56, 0, .69, .05, .055), (.67, 0, .63, .03, .035)], 7)
for sx in (-1, 1):
    for z in (-.27, .22): goat.l("y", [(0, sx * .08, z, .022, .025), (.42, sx * .08, z, .04, .055)], 4)
    goat.l("y", [(.74, sx * .025, .5, .014, .014), (.86, sx * .04, .44, .01, .01), (.9, sx * .05, .37, .003, .003)], 4)
hen = Lofts("hens", "hens", "hen"); hen.l("z", [(-.2, 0, .27, .012, .05), (-.12, 0, .2, .045, .05), (0, 0, .165, .075, .075), (.08, 0, .19, .05, .06), (.12, 0, .26, .028, .035), (.16, 0, .29, .022, .026), (.205, 0, .28, .005, .006)], 7); hen.l("y", [(0, 0, 0, .035, .01), (.12, 0, 0, .03, .012)], 4)
GO, HE = [], []
for c, s, n, L, r in ((G((400, 270)), 9, 3, GO, .6), ((104, 153), 9, 3, GO, .6), ((-37, 114), 7, 4, GO, .6), ((140, 32), 10, 3, GO, .6), ((-60, 120), 18, 5, GO, .6), (H((205, 110)), 9, 3, GO, .6), (G((200, 290)), 7, 4, HE, .25), (G((290, 300)), 8, 4, HE, .25), ((46, 92), 10, 5, HE, .25), ((70, 18), 11, 4, HE, .25), (H((190, 290)), 9, 4, HE, .25), ((104, 153), 9, 3, HE, .25), ((-85, 215), 20, 6, HE, .25)):
    k = 0
    for _ in range(300):
        p = (c[0] + rl.uniform(-s, s), c[1] + rl.uniform(-s, s))
        if k < n and fits(*p, r, .1, .5) and all(D_.near(p)[1] > r + .5 for D_ in DOORWAYS) and slope(*p, 1.5) < .25: L.append((*p[:1], floor_(*p) - .02, p[1], rl.uniform(0, 6.28))); FEET.append((*p, r)); k += 1
goat.at(GO[::2]); hen.at(HE)
for n_ in [n_ for n_ in ROLE["goat"]]: ROLE["goat two"].append(A(n_.replace("goats", "brown goats"), {**{k: v for k, v in D.parts[n_].items() if k != "_about"}, "at": [[r4(c) for c in q] for q in GO[1::2]]}))
for nm in ("beer pots", "small pots", "water jars", "stools", "grindstones", "spindles", "spindle whorls"): D.parts[nm]["at"] += OUTSIDE.pop(nm, [])
cyl = lambda rr, sides=8: {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": [{"s": s, "a": a, "b": a} for s, a in rr]}
NEW = {"ash": ("ash", {"type": "prism", "plan": {"sides": 10, "radius": .5}, "height": .035}, "outdoor hearths"), "hearth stone": ("stonegoods", cyl([(-.05, .1), (.09, .13), (.2, .07)], 6), None), "log": ("log", {"type": "loft", "axis": "x", "sides": 5, "sections": [{"s": -.6, "a": .055, "b": .055}, {"s": .6, "a": .045, "b": .045}]}, "firewood"),
       "yard basket": ("basket", cyl([(0, .14), (.12, .2), (.22, .23)], 9), "baskets of grain and of raw cotton"), "grain heap": ("grain", cyl([(-.02, .2), (.04, .19), (.1, .05)], 8), None), "cotton heap": ("cotton", cyl([(-.02, .2), (.06, .2), (.13, .12), (.16, .03)], 8), None),
       "drying mat": ("mat", {"type": "box", "width": 1.5, "length": 1.15, "height": .035}, "grain drying on mats"), "spread grain": ("grain", {"type": "box", "width": 1.2, "length": .85, "height": .025}, None), "yard mortar": ("wood", cyl([(0, .17), (.08, .13), (.2, .15), (.48, .19)], 9), "mortars for pounding grain"), "pestle": ("wood", {"type": "column", "radius": .032, "height": 1.15, "sides": 6}, None),
       "loom peg": ("wood", {"type": "column", "radius": .035, "height": .42, "sides": 6}, "low GROUND LOOMS, two beams between pegs: a guess -- spindle whorls prove the spinning, no loom was found"), "loom beam": ("wood", {"type": "loft", "axis": "x", "sides": 6, "sections": [{"s": s, "a": .03, "b": .03} for s in (-.62, -.48, .48, .62)]}, None), "warp": ("cotton", {"type": "box", "width": .66, "length": 2.4, "height": .008}, None), "woven cloth": ("cloth", {"type": "box", "width": .7, "length": .8, "height": .02}, None)}
for nm, (role, part, ab) in NEW.items():
    if OUTSIDE[nm]: ROLE[role].append(A(nm, {**part, "at": OUTSIDE[nm]}, ab))

# ------------------------------------------------------------------------------------------------------------ granite domes, trees, aloes
for c, rx, rz, h, rot in (((-175, 215), 26, 17, 6, 20), ((215, 190), 30, 20, 7.5, -30), ((-200, -170), 24, 15, 6, 60), ((90, -205), 26, 17, 6.5, -15), ((-110, -200), 13, 9, 4, 0), ((236, 95), 14, 10, 5, 40), ((150, -390), 20, 15, 9, 15)): boulder(c, rx, rz, h, rot, raw=True)
SMALL = defaultdict(list)
def free(x, z, r): return fits(x, z, r, .3, .5) and not inside(x, z, INNER) and math.dist((x, z), KC) > KR + r + 1
k = 0
while k < 95:
    a = R.random(); x, z = (R.uniform(-110, 95), R.uniform(-490, -285)) if a < .72 else (R.uniform(-240, 260), R.uniform(-260, 300)); i = R.randrange(4)
    if inside(x, z, TOPP) or not free(x, z, 2.6) or (a < .72 and slope(x, z, 3) < .12): continue
    y = min(gy(x + u, z + v) for u in (-1, 1) for v in (-1, 1)); SMALL[i].append([r4(x), r4(y - .25), r4(z), r4(R.uniform(0, 6.3))]); FEET.append((x, z, 1.4)); k += 1
for i, at in SMALL.items():
    a, b, h = ((1.7, 1.3, 1.8), (2.5, 1.8, 2.5), (1.2, 1.0, 1.0), (2.0, 2.2, 3.0))[i]; granite(f"boulders {i + 1}", at, a, b, h, random.Random(i + 40), sides=9)
TREES = defaultdict(list)
def grow(n, box, kinds, r, ok=lambda x, z: True):
    k = t = 0
    while k < n and t < 20000:
        t += 1; x, z = R.uniform(box[0], box[2]), R.uniform(box[1], box[3])
        if not ok(x, z) or not free(x, z, r) or slope(x, z, 2) > 1.0: continue
        i = R.choice(kinds); TREES[i].append((x, gy(x, z) - .15, z, R.uniform(0, 6.3))); FEET.append((x, z, r * .8)); k += 1
grow(70, (-255, -530, 275, -190), (0, 1, 2), 2.4, lambda x, z: not inside(x, z, TOPP)); grow(75, (-250, -190, 270, 312), (0, 1, 2), 2.6, lambda x, z: OL.near((x, z))[1] > 8); grow(9, (-80, -440, 90, -340), (2,), 1.0, lambda x, z: inside(x, z, TOPP) and math.dist((x, z), H((432, 345))) > 14)
grow(42, (-120, -470, 90, -290), (3,), .5); grow(30, (-120, -100, 200, 290), (3,), .5)
for p in ((404, 300), (275, 78), (152, 200)): x, z = G(p); TREES[2].append((x, -.05, z, 1.0)) if fits(x, z, .5, .1, .3) else None
for i, (H_, W_, seed) in enumerate(((7.2, 3.6, 5), (5.6, 2.9, 6), (4.4, 2.1, 7))):
    rr = random.Random(seed); tr, cr = Lofts(f"msasa {i + 1} trunk", None, "trunk"), Lofts(f"msasa {i + 1} crown", "MSASA trees (Brachystegia), flat spreading crowns, flushed red in spring" if not i else None, "crown" if i != 1 else "crown red")
    tr.l("y", [(-.4, 0, 0, .24, .24), (.3, .03, 0, .17, .17), (H_ * .33, .12, .05, .13, .13)], 7)
    for k in range(4):
        a = k * Q + rr.uniform(-.4, .4); d = W_ * rr.uniform(.42, .62); y = H_ * rr.uniform(.66, .84); ux, uz = d * math.cos(a), d * math.sin(a); tr.l("y", [(H_ * .3, .11, .04, .1, .1), (H_ * .5, .1 + ux * .5, uz * .5, .07, .07), (y, ux, uz, .03, .03)], 4)
        cw = W_ * rr.uniform(.5, .66); cr.l("y", [(y - .35, ux, uz, cw * .45, cw * .4), (y - .1, ux, uz, cw * .95, cw * .85), (y + .3, ux * 1.05, uz, cw * .9, cw * .95), (y + .75, ux, uz, cw * .3, cw * .35)], 8)
    cr.l("y", [(H_ * .78, .1, 0, W_ * .3, W_ * .3), (H_ * .82, .1, 0, W_ * .62, W_ * .6), (H_ * .9, 0, .1, W_ * .55, W_ * .6), (H_, 0, 0, W_ * .15, W_ * .18)], 9); tr.at(TREES[i]); cr.at(TREES[i])
V, F = [], []
for k in range(17):
    a = k * 2.4; up = .25 + .75 * (k / 17); L_ = .62; c, s = math.cos(a), math.sin(a); y0 = 1.15 + .012 * k; b = len(V)
    for t, w, y in ((.04, .055, 0), (.5, .045, .3 * up), (1, .004, .3 * up + (.32 * up - .18))):
        for o in (-1, 1): V.append((c * L_ * t - s * w * o, y0 + y, s * L_ * t + c * w * o))
        V.append((c * L_ * t, y0 + y - .035 * (1.05 - t), s * L_ * t))
    for q in (0, 3): F += [(b + i, b + j, b + l) for i, j, l in ((q, q + 1, q + 4), (q, q + 4, q + 3), (q + 1, q + 2, q + 5), (q + 1, q + 5, q + 4), (q + 2, q, q + 3), (q + 2, q + 3, q + 5))]
AL = [[r4(c) for c in q] for q in TREES[3]]
ROLE["trunk"].append(A("aloe stems", {"type": "column", "radius": .1, "taper": 1.2, "height": 1.5, "sides": 6, "at": [[x, r4(y - .1), z, a] for x, y, z, a in AL]}))
ROLE["aloe"].append(A("aloe leaves", {"type": "mesh", "verts": [r4(c) for p in V for c in p], "faces": [i for f in F for i in f], "at": AL, "cantilever": True}, "ALOES among the rocks"))
ROLE["flower"].append(A("aloe flowers", {"type": "loft", "axis": "y", "sides": 5, "sections": [{"s": 1.3, "a": .012, "b": .012}, {"s": 1.72, "a": .014, "b": .014}, {"s": 1.76, "a": .05, "b": .05}, {"s": 2.1, "a": .008, "b": .008}], "at": AL}))

masonry()
# ------------------------------------------------------------------------------------------------------------ the ground's kinds
CELLS = defaultdict(list)                                                     # (what wears the grass, by 12 m squares: discs and strips, each (distance inside its edge) as a function)
def wear(P, r):
    """ground worn to `r` m round a point or a line"""
    L = Line(P if len(P) > 1 else [P[0], (P[0][0] + .01, P[0][1])]); xs, zs = [p[0] for p in L.P], [p[1] for p in L.P]
    for a, b in zip(L.P, L.P[1:]):
        for i in range(int((min(a[0], b[0]) - r - 5) // 12), int((max(a[0], b[0]) + r + 5) // 12) + 1):
            for j in range(int((min(a[1], b[1]) - r - 5) // 12), int((max(a[1], b[1]) + r + 5) // 12) + 1): CELLS[(i, j)].append((a, b, r))
for k in KIND:
    for q in HOUSES[k]: wear([(q[0], q[2])], KIND[k][0] + (3.4 if k == "great house" else 2.7))
for W, w in [*WAYS, (ASCENT, 1.1), (VISIT, 1.7), (NORTHW, 1.2), (CENTRE, 1.6)]: wear([p[:2] for p in W], w / 2 + 1.5)
wear([KC], KR + 2.2)
# footpaths: every house joined to the nearest way or house already joined, never through a wall
def open_(a, b): L = Line([a, b]); return all(W.near(L.at(q * .8))[1] > h + .5 for q in range(int(L.L / .8) + 1) for W, h in OBST if W.L > .5 and W.near(a)[1] < 45)
todo = [((q[0], q[2]), KIND[k][0]) for k in KIND for q in HOUSES[k] if not inside(q[0], q[2], INNER) and not any(inside(q[0], q[2], P) for *_, P in RINGS)]; done = []; tracks = 0
def reach(p):
    c = [(d, L.at(q)[:2]) for L in ALLWAYS for q, d in (L.near(p),)] + [(math.dist(p, o), o) for o, _ in done]
    return sorted(c)[:4]
todo.sort(key=lambda h: reach(h[0])[0][0])
for p, rad in todo:
    g = next((o for d, o in reach(p) if d < 45 and (d < 4 or open_(p, o))), None); done.append((p, rad))
    if g: m_ = ((p[0] + g[0]) / 2 + R.uniform(-.09, .09) * (g[1] - p[1]), (p[1] + g[1]) / 2 + R.uniform(-.09, .09) * (p[0] - g[0])); wear(curve([p, m_, g], 3), 1.3); tracks += 1
wob = lambda x, z: .42 * math.sin(.47 * x + 1.5 * math.sin(.23 * z)) + .38 * math.sin(.58 * z + 1.3 * math.sin(.31 * x))
COURT = [(P, .1) for *_, P in RINGS] + [(Hs((116, 289), (113, 275), (114, 258), (118, 242), (126, 230), (138, 216), (153, 206), (168, 200), (187, 193), (210, 186), (228, 185), (236, 205), (225, 215), (240, 248), (252, 262), (254, 290), (257, 322), (225, 331), (200, 331), (175, 326), (150, 316), (124, 303)), 0),
         (Hs((389, 353), (397, 368), (410, 375), (428, 378), (445, 376), (462, 363), (470, 345), (455, 315), (432, 311), (409, 338)), 1.0)]
COURT = [(Line(P, True), P, e, (min(p[0] for p in P) - 6, min(p[1] for p in P) - 6, max(p[0] for p in P) + 6, max(p[1] for p in P) + 6)) for P, e in COURT]
def worn(x, z):
    """how far inside the worn ground (metres, about): near shapes flow together"""
    s = 0.0
    for a, b, r in CELLS.get((int(x // 12), int(z // 12)), ()): s += math.exp(clamp((r - seg_d((x, z), a, b)) / 1.1, -30, 30))
    v = 1.1 * math.log(s) if s > 1e-12 else -9.0
    v += wob(x, z)
    for L, P, e, bx in COURT:
        if bx[0] < x < bx[2] and bx[1] < z < bx[3]: d = L.near((x, z))[1]; v = max(v, 1.4 + e + (d if inside(x, z, P) else -d))
    return max(v, -9.0)
SL = {}
def steep(x, z):
    """the slope, evened out over a 5 m lattice"""
    i, j = math.floor(x / 5), math.floor(z / 5); u, v = x / 5 - i, z / 5 - j
    def at(i, j):
        if (i, j) not in SL: SL[(i, j)] = slope(clamp(i * 5, -255, 275), clamp(j * 5, -535, 315), 4.0)
        return SL[(i, j)]
    return lerp(lerp(at(i, j), at(i + 1, j), u), lerp(at(i, j + 1), at(i + 1, j + 1), u), v)
rs = random.Random(5); SLABS = [(x, z, rx + 1.3, rz + 1.3, y) for x, z, rx, rz, y in BASES]
while len(SLABS) < len(BASES) + 34:                                            # (bare granite lying level with the grass: whalebacks)
    x, z = (rs.uniform(-150, 100), rs.uniform(-485, -285)) if len(SLABS) < len(BASES) + 20 else (rs.uniform(-240, 260), rs.uniform(-260, 300)); a = rs.uniform(3, 9)
    if OL.near((x, z))[1] > 14 and wayd(x, z) > a + 2 and all(math.dist((x, z), f[:2]) > a + f[2] for f in FEET if f[2] > 1.5): SLABS.append((x, z, a, a * rs.uniform(.4, .8), rs.uniform(0, 3)))
def bare(x, z):
    """how far inside bare rock"""
    v = clamp((steep(x, z) - .6) * 11, -9, 9) if z < -250 else -9.0
    for X, Z, a, b, y in SLABS:
        if abs(x - X) < a + b + 6 and abs(z - Z) < a + b + 6:
            u, w = x - X, z - Z; c, s = math.cos(y), math.sin(y); p, q = u * c - w * s, u * s + w * c; k = math.hypot(p / a, q / b); v = max(v, (1 - k) * (math.hypot(p, q) / k if k > 1e-3 else b))
    return max(-9.0, v + 1.2 * wob(x * .6 + 3, z * .6))
FM = {}
def fields(x, z):
    k = (round(x, 3), round(z, 3))
    if k not in FM: w = worn(x, z); b = bare(x, z); c = 9 * (slope(x, z, 1.2) - .95) if z < -250 else -9.0; w = min(w, -c) if c > -2 else w; FM[k] = (w - 1.35, max(b, min(c, 9.0)), w)   # (a cut bank beside the way is rock)
    return FM[k]
CLASS = ("earth", "rock", "yard")                                              # (in order: what is first wins)


def clip(poly, i, sign):
    """the part of a polygon [(point, fields)] where field i is over (or under) nought: cut along the line where it is"""
    out = []
    for (p, f), (q, g) in zip(poly, poly[1:] + poly[:1]):
        a, b = f[i] * sign, g[i] * sign
        if a >= 0: out.append((p, f))
        if (a >= 0) != (b >= 0):                                               # (the true crossing, found from either end alike: neighbours meet in one point)
            lo, hi = (p, q) if a >= 0 else (q, p)
            for _ in range(9):
                m = tuple((u + v) / 2 for u, v in zip(lo, hi))
                if fields(m[0], m[2])[i] * sign >= 0: lo = m
                else: hi = m
            m = tuple((u + v) / 2 for u, v in zip(lo, hi)); w = list(fields(m[0], m[2])); w[i] = 0.0; out.append((m, w))
    return out if len(out) > 2 else []


def split(T, L):
    """a triangle of the ground into its kinds [(kind, polygon)], halved along its edges near an outline till `FINE` m"""
    F_ = [fields(p[0], p[2]) for p in T]; a, b, c = T; ab, bc, ca = [tuple((u + v) / 2 for u, v in zip(p, q)) for p, q in ((a, b), (b, c), (c, a))]
    M_ = [fields(p[0], p[2]) for p in (ab, bc, ca)]; tol = .4 if L < 3.5 else .3
    def bent(i):
        """does outline i run through here, and not as a straight line?"""
        v = [f[i] for f in F_]; m = [f[i] for f in M_]
        if L > 4 and min(abs(q) for q in v + m) < L * .5: return True
        return min(v + m) < 0 <= max(v + m) and any(abs(m[k] - (v[k] + v[(k + 1) % 3]) / 2) > tol for k in range(3))
    if L > 1.9 and any(bent(i) for i in range(3)):
        out = [split(t, L / 2) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))]
        if all(len(o) == 1 and o[0][0] == out[0][0][0] and o[0][2] for o in out): return [(out[0][0][0], list(T), True)]
        return [q for o in out for q in o]
    P = [list(zip(T, F_))]; out = []; poly = P[0]
    for i, k in enumerate(CLASS):
        got = clip(poly, i, 1); poly = clip(poly, i, -1)
        if got: out.append((k, [p for p, _ in got], len(got) == 3 and not poly))
        if not poly: break
    if poly: out.append(("grass", [p for p, _ in poly], len(out) == 0))
    return out


def soils():
    """the ground: whole cells of one kind as terrain, the cells an outline runs through as triangles cut along it -- one surface, so nothing lies on anything"""
    GR, M = defaultdict(list), defaultdict(list)
    for gi, g in enumerate([coarse, *fine]):
        whole, cutc = {}, {}
        for j in range(g.nz - 1):
            for i in range(g.nx - 1):
                x, z = g.x0 + i * g.c, g.z0 + j * g.c
                if gi == 0 and any(f.has(x + g.c / 2, z + g.c / 2) for f in fine): continue
                if inside(x + g.c / 2, z + g.c / 2, INNER) and OL.near((x + g.c / 2, z + g.c / 2))[1] > 7: continue      # (under the Great Enclosure's floor)
                a, b, c, d = [(x + u * g.c, g.H[j + v][i + u], z + v * g.c) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
                TT = [(a, c, b), (a, d, c)] if abs(a[1] - c[1]) <= abs(b[1] - d[1]) else [(a, d, b), (b, d, c)]; S = [q for T in TT for q in split(T, g.c * 1.2)]
                if len({q[0] for q in S}) == 1 and len(S) == 2 and S[0][2] and S[1][2]: whole[(i, j)] = S[0][0]
                else: cutc[(i, j)] = S
                if (i, j) in whole: M.setdefault("_", []); cutc[(i, j, 0)] = S
        spare = {k[:2]: v for k, v in cutc.items() if len(k) == 3}; cutc = {k: v for k, v in cutc.items() if len(k) == 2}
        while True:                                                            # (terrain fills every cell whose corners it holds: one that is not its own gives a neighbour back)
            hold = defaultdict(set)
            for (i, j), k in whole.items(): hold[k] |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
            bad = [((i, j), k) for (i, j) in itertools.product(range(g.nx - 1), range(g.nz - 1)) for k in hold if whole.get((i, j)) != k and {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)} <= hold[k]]
            if not bad: break
            for (i, j), k in bad:
                for a, b in itertools.product((-1, 0, 1), (-1, 0, 1)):
                    if (a and b) and whole.get((i + a, j + b)) == k: cutc[(i + a, j + b)] = spare[(i + a, j + b)]; del whole[(i + a, j + b)]
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if whole.get((i + a, j + b)) == k: cutc[(i + a, j + b)] = spare[(i + a, j + b)]; del whole[(i + a, j + b)]
        for k, N in sorted(hold.items()):
            GR[k].append(A(f"ground {k} {gi + 1}", {"type": "terrain", "origin": [g.x0, g.z0], "cell": g.c, "scale": .01, "base": -60, "bottom": False, "skirt": .05, "walked": True, "at": [[0, 0, 0, 0]], "heights": [" ".join(str(round(g.H[j][i] * 100)) if (i, j) in N else "-" for i in range(g.nx)) for j in range(g.nz)]}, "the ground of the valley and the hill" if gi == 0 and k == "grass" else None))
        for S in cutc.values():
            for k, P, _ in S: M[k].append(P)
    for k, L in M.items():
        ix, V, F = {}, [], []
        for P in L:
            I = []
            for p in P:
                q = tuple(round(c, 3) for c in p)
                if q not in ix: ix[q] = len(V) // 3; V += q
                if not I or I[-1] != ix[q]: I.append(ix[q])
            for a, b in zip(I[1:], I[2:]):
                if len({I[0], a, b}) == 3: F += [I[0], a, b]
        if F: GR[k].append(A(f"ground {k} outline", {"type": "mesh", "verts": V, "faces": F, "walked": True}, "the ground cut along the edges of paths, yards and rock" if k == "earth" else None))
    print("ground", {k: len(v) for k, v in GR.items()}, "cut", {k: sum(len(P) - 2 for P in v) for k, v in M.items()}, "footpaths", tracks); return GR


GR = soils()
seam = lambda a, b: [[r4(lerp(a[0], b[0], k / n)), r4(gy(lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n))), r4(lerp(a[1], b[1], k / n))] for n in [round(math.dist(a, b) / 20)] for k in range(n + 1)]
GR["grass"].append(A("ground seams", {"type": "sweep", "sharp": True, "step": 400, "profile": [[-.5, -.05], [.5, -.05], [.5, -.8], [-.5, -.8]], "paths": [seam(a, b) for (x0, z0, x1, z1), _ in BOXES for c in [[(x0, z0), (x1, z0), (x1, z1), (x0, z1)]] for a, b in zip(c, c[1:] + c[:1])]}, "earth under the joints between the fine ground and the coarse"))
GROUND = [n for k in ("grass", "rock", "yard", "earth") for n in GR.get(k, [])]
first = {n: i for i, r in enumerate((GROUND, ROLE["earth"], ROLE["path"], ROCKS, ROLE["stone"], ROLE["paving"])) for n in r}
D.build.sort(key=lambda n: (9 if n == "wall turrets" else first.get(n, 9), GROUND.index(n) if n in GROUND else 0))                                    # what carries is built before what it carries

# ------------------------------------------------------------------------------------------------------------ patterns, finish, file
def courses(seed, W, rows, lengths, joint, wave):
    """dry-stone coursing as six paths, one a stone colour: `rows` the courses' heights, blocks of the `lengths`, each bed swinging `wave` m, joints `joint` wide"""
    r = random.Random(seed); T = sum(rows); y, d = -T / 2, ["", "", "", "", "", ""]; ph = [(r.uniform(0, 6.3), r.uniform(0, 6.3)) for _ in rows]; ph.append(ph[0])
    bed = lambda k, x: wave * (.6 * math.sin(2 * PI * x / W + ph[k][0]) + .4 * math.sin(6 * PI * x / W + ph[k][1])); f = lambda v: f"{v:.4f}".rstrip("0").rstrip(".")
    for k, h in enumerate(rows):
        ws = []
        while W - sum(ws) > max(lengths) + min(lengths): ws.append(r.choice(lengths) * r.uniform(.92, 1.08))
        rest = W - sum(ws); ws += [rest] if rest < max(lengths) * 1.1 else [rest * .55, rest * .45]; x = r.uniform(-W / 2, -W / 2 + .3)
        for w in ws:
            g = joint / 2; e = lambda s=1.0: r.uniform(0, joint * .55 * s); top, bot = y + h, y; x0, x1 = x + g + e(), x + w - g - e(); c = joint * .8
            P = [(x0, bot + g + bed(k, x0) + e() + c), (x0 + c, bot + g + bed(k, x0) + e()), (x1 - c, bot + g + bed(k, x1) + e()), (x1, bot + g + bed(k, x1) + e() + c), (x1 - e(), top - g + bed(k + 1, x1) - e() - c), (x1 - c - e(), top - g + bed(k + 1, x1) - e()), (x0 + c + e(), top - g + bed(k + 1, x0) - e()), (x0 + e(), top - g + bed(k + 1, x0) - e() - c)]
            d[r.choice((0, 0, 1, 1, 2, 3, 4, 5))] += "M" + "L".join(f"{f(a)} {f(b)}" for a, b in P) + "Z"; x += w
        y += h
    return {"size": [W, r4(T)], "layers": [{"shape": "path", "d": s, "fill": i} for i, s in enumerate(d) if s]}


def patterns():
    """dry granite walling at its true size, the bare rock, and the daga's painted band: written into assets/patterns/stone.json, a line each, an old one replaced"""
    r = random.Random(11); grain = [{"field": "speckle", "colors": [2, 4], "grain": .007, "amount": .35, "alpha": .35}, {"field": "cloud", "colors": [1, 2], "freq": 3, "amount": 1.0, "alpha": .22}]
    best = courses(3, 1.8, [.12, .115, .125, .12, .11, .125, .12, .115, .13, .12, .11, .12, .125, .115], (.18, .21, .24, .27, .3), .0045, .003)
    wild = courses(8, 1.8, [.1, .14, .115, .155, .09, .13, .12, .16, .1, .135, .11, .145, .125], (.12, .17, .22, .28, .34, .4), .0042, .014)
    P = {"dry granite courses": {**best, "palette": ["#97948b", "#8b867c", "#a5a196", "#918b82", "#9e988c", "#86827a", "#625d54"], "ground": 6, "res": 1024, "_about": "Great Zimbabwe's best walling: granite blocks 18-30 cm long laid dry in level courses 11-13 cm high, the joints tight", "layers": best["layers"] + grain},
         "dry granite rough": {**wild, "palette": ["#97948b", "#857f74", "#aaa598", "#8b8377", "#a19a8c", "#7c776d", "#504b43"], "ground": 6, "res": 1024, "_about": "Great Zimbabwe's older and rougher walling: granite blocks 12-40 cm long in wavering courses 9-16 cm high, laid dry", "layers": wild["layers"] + grain},
         "bare granite": {"size": [6.0, 6.0], "palette": ["#a19b90", "#8f897f", "#b3ada1", "#6f6a62", "#a89a7e"], "ground": 0, "_about": "a granite dome's skin: grey, blotched with lichen and rust, thin level lips where a sheet has scaled off", "layers": [{"field": "cloud", "colors": [0, 1], "freq": 2, "amount": 1}, {"field": "cloud", "colors": [0, 2], "freq": 5, "amount": .9, "alpha": .4}, {"field": "cloud", "colors": [0, 4], "freq": 3, "amount": 1.6, "alpha": .28, "seed": 9},
            *[{"shape": "path", "d": "M" + "L".join(f"{r4(x + k * .2)} {r4(y + .05 * math.sin(k * .7 + x) + (.03 if k % 3 else 0))}" for k in range(n)), "stroke": 3, "line": .022, "alpha": .4} for x, y, n in [(r.uniform(-3, 3), r.uniform(-3, 3), r.randrange(5, 13)) for _ in range(9)]], {"field": "speckle", "colors": [1, 2, 3], "grain": .014, "amount": .5, "alpha": .3}]},
         "daga band": {"size": [.6, .42], "palette": ["#9c6a48", "#3a2a22", "#d8c4a0", "#7d4a34"], "ground": 0, "_about": "chevrons and lozenges pressed into the wet daga, filled with black and white earth",
            "layers": [{"shape": "rect", "w": .6, "h": .03, "at": [[0, .17], [0, -.17]], "fill": 1}, {"shape": "path", "d": "M -0.14 -0.13 L 0 0.12 L 0.14 -0.13 Z", "at": [[-.15, 0], [.15, 0]], "fill": 1}, {"shape": "path", "d": "M -0.075 -0.115 L 0 0.025 L 0.075 -0.115 Z", "at": [[-.15, 0], [.15, 0]], "fill": 2}, {"shape": "path", "d": "M -0.05 0.13 L 0 0.045 L 0.05 0.13 Z", "at": [[0, 0], [.3, 0]], "fill": 3}]}}
    path = os.path.join(ROOT, "assets/patterns/stone.json"); text = open(path).read()
    for k in P: P[k] = {"size": P[k]["size"], **P[k]}
    for k in P: text = re.sub(r',\n"%s": \{"size".*' % k, lambda m: "," if m.group().endswith(",") else "", text)
    end = re.search(r"\s*\}\s*\}\s*$", text); text = text[:end.start()] + "".join(f",\n{json.dumps(k)}: {json.dumps(d)}" for k, d in P.items()) + text[end.start():]; json.loads(text); open(path, "w").write(text)


patterns()
GRAN, EARLY = ["#9c988e", "#949086", "#a5a196", "#989288", "#a09a8f", "#918d83", "#6f6a60"], ["#949083", "#8b8579", "#9d9789", "#90887b", "#989183", "#868074", "#645f55"]
WILD = ["#918d83", "#868177", "#9e998d", "#8b8378", "#979084", "#807b71", "#605b52"]
STILL = {"offset": [.01, 0]}                                                   # (a moved pattern has no splash line at the site's nought, which runs across every wall here)
rule = lambda parts, pattern, palette, scale=1.0, **k: {"parts": parts, "pattern": pattern, "palette": palette, **({"scale": scale} if scale != 1 else {}), **k}
flat = lambda role, c, a: {"parts": ROLE[role], "color": c, "accent": a, "pat": "plaster"}
DAGA, DAGA2, FLOOR = ["#b0825c", "#a07350", "#c0946d", "#855d40"], ["#a5694a", "#935b3f", "#b67b5a", "#774831"], ["#96714f", "#876444", "#a6805c", "#6f5138"]
write_json(f"assets/finishes/{NAME}.json", {"name": "Great Zimbabwe", "building": f"architecture/{NAME}", "_about": "granite laid dry, tight and level in the great wall, rougher on the hill, bare granite rock, red and brown daga with a painted band, grass thatch, beaten earth, dry-season grass", "stone": {"color": GRAN[0], "accent": GRAN[1], "pat": "ashlar"}, "rules": [
    rule(GR.get("grass", []), "materials/grass", ["#a59a5c", "#8f8a4e", "#b8aa6c", "#77773f"], 2.4, _about="highveld grass, going gold"), rule(GR.get("rock", []) + ROCKS, "stone/bare granite", ["#a19b90", "#8f897f", "#b3ada1", "#6f6a62", "#a89a7e"], **STILL, _about="the bare granite, blotched with lichen"),
    rule(GR.get("yard", []), "stone/sand", ["#a8935c", "#99854f", "#b8a26c", "#877444"], 1.6, _about="worn grass round the houses"), rule(GR.get("earth", []), "stone/sand", ["#b08d66", "#a07e58", "#bf9d76", "#8a6b4a"], 1.6, _about="trodden granite earth"),
    rule(ROLE["earth"], "stone/sand", ["#b08d68", "#a07d59", "#c09f79", "#8a6a4a"], 1.4), rule(ROLE["wall"], "stone/plaster", DAGA, **STILL, _about="daga, brown"), rule(ROLE["wall two"], "stone/plaster", DAGA2, **STILL, _about="daga, red"),
    rule(ROLE["incised"], "stone/daga band", ["#9c6a48", "#3a2a22", "#d8c4a0", "#7d4a34"]), rule(ROLE["bench"], "stone/plaster", ["#8a5f43", "#7a5239", "#9b6e50", "#64422d"], _about="burnished daga"), rule(ROLE["daga"], "stone/plaster", FLOOR, **STILL),
    rule(ROLE["roof"], "roofs/thatch", ["#a8925e", "#8a7547", "#bfa974", "#5f4f30"], surface="roof"), rule(ROLE["roof"], "timber/bark", ["#7d6340", "#6a5335", "#907550", "#4e3c25"]),
    rule(ROLE["wood"], "timber/planks", ["#6b4d33", "#5b4029", "#7c5c40", "#47311f"]), rule(ROLE["pole"], "timber/bark", ["#7a674f", "#67563f", "#8d795f", "#4f4130"]), rule(ROLE["mat"], "stone/sand", ["#cbb179", "#b89d66", "#dac492", "#9c8350"]),
    flat("pot", "#33302e", "#4a4541"), flat("jar", "#8d4f35", "#6f3c28"), flat("iron", "#3c3a3a", "#55504d"), flat("copper", "#b56a3c", "#8f4f2b"), flat("beads", "#2f5f9e", "#c9a23a"), flat("stonegoods", "#8d877c", "#76716a"), flat("soapstone", "#7f8a7c", "#6b766a"),
    flat("cow", "#7a4a2f", "#e4d7c2"), flat("horn", "#d9cfb8", "#8f8571"), rule(ROLE["trunk"], "timber/bark", ["#7b6b57", "#695a48", "#8d7d69", "#54483a"]), rule(ROLE["crown"], "materials/grass", ["#6c7d3c", "#5a6b31", "#80904c", "#465527"], 1.4), rule(ROLE["crown red"], "materials/grass", ["#8f6a3a", "#7d7437", "#a5703f", "#5f5a2a"], 1.4),
    flat("aloe", "#72866a", "#8a9a7c"), flat("flower", "#d2532a", "#e08a3a"), rule(ROLE["monolith"], "stone/granite", ["#7f7d78", "#6d6b67", "#93918b", "#55534f"]), rule(ROLE["frieze"], "stone/granite", ["#c0bcb0", "#b0ac9f", "#cfcbbf", "#8f8b80"]), rule(ROLE["paving"], "stone/granite", ["#9f998c", "#8d877b", "#b0aa9d", "#6d685f"]),
    flat("grain", "#c9a659", "#b08c45"), flat("cotton", "#ece6d8", "#d5cdbb"), flat("ash", "#6b655d", "#504b45"), flat("basket", "#b0905a", "#8a6e40"), flat("soapdark", "#55604f", "#465042"), flat("goat", "#d8cdb8", "#5b4636"), flat("goat two", "#6b4630", "#3d2b20"), flat("hen", "#8b5a34", "#3d3029"), flat("cloth", "#e6dcc4", "#8b4a35"), rule(ROLE["log"], "timber/bark", ["#7d6a52", "#6a5943", "#907c62", "#524434"]),
    rule([n for n in ROLE["stone"] if n.startswith(("parallel", "inner passage", "eastern enclosure", "enclosure one"))], "stone/dry granite courses", EARLY, **STILL, _about="the older walls, well coursed"),
    rule([n for n in ROLE["stone"] if n.startswith(("great wall", "frieze", "conical", "small tower", "north gate", "west gate", "north-west gate"))], "stone/dry granite courses", GRAN, **STILL, _about="the outer wall and the tower: the best work, tight and level"), {"pattern": "stone/dry granite rough", "palette": WILD, **STILL, "_about": "the hill's and the valley's walls, rougher"}]})
SIGN = ["great wall south-east", "great wall north-east", "chevron frieze", "conical tower", "small tower", "parallel passage wall 1", "western enclosure wall 1", "wall turrets", "eastern enclosure wall 1", "soapstone bird 1", "monoliths 1", "great house roof", "great boulder 1"]
assert all(n in D.parts for n in SIGN), [n for n in SIGN if n not in D.parts]
D.write(f"assets/architecture/{NAME}.json", "Great Zimbabwe",
        "GREAT ZIMBABWE near Masvingo, the capital of a Shona state from about 1100 to 1450, inhabited, in the 14th century. Ancestors of the Shona built it, lived in it and ruled from it; colonial writers who gave it to Phoenicians or Arabs were wrong, and the digs have said so since 1905. "
        "In the valley the Great Enclosure (Imba Huru): 250 m of dry-laid granite wall up to 10.8 m high and 5.4 m thick, a double chevron frieze on the south-east, three gates with rounded ends, the narrow Parallel Passage to the solid Conical Tower, courts with thatched daga houses. On the kopje, 67 m above the "
        "valley, the Hill Complex: walls from boulder to boulder, the Western Enclosure with turrets and monoliths, the Eastern Enclosure with the soapstone birds, reached by the Ancient Ascent and the Terrace Ascent. Between them the valley enclosures and the crowded town, granaries, and the cattle kraal. "
        "PUBLISHED: outlines from OpenStreetMap (c OpenStreetMap contributors, ODbL 1.0), F. White's plan of 1903, the measurements (not the theories) in R. N. Hall, Great Zimbabwe, 1905; " + CREDIT + ". INVENTED: where each house stood and what is in it, its paint, the lost tops of walls, lintels, the valley enclosures' closing walls, the Balcony's stair, trees, kraal, cattle, paths; the ground looms (spindle whorls prove spinning, no loom was found: a guess from later Shona weaving), goats and hens and the work in the courts; what the tower and the birds meant is not known.",
        era="1300 - 1400", region="Zimbabwe", signature=SIGN,
        facts={"built": "about 1100-1450, by ancestors of the Shona", "great wall": "250 m round, 10.8 m high, 5.4 m thick at most", "conical tower": "10 m high, 5.6 m wide, solid", "hill": "enclosures 67 m above the valley", "birds": "eight, of soapstone"})
p = os.path.join(ROOT, f"assets/architecture/{NAME}.json"); s = open(p).read()
s = re.sub(r'"(verts|faces)": \[([^\]]*)\]', lambda m: f'"{m[1]}": [' + re.sub(r"\s+", "", m[2]) + "]", s)
s = re.sub(r'\[\s*(-?[\d.e-]+(?:,\s*-?[\d.e-]+)*)\s*\]', lambda m: "[" + re.sub(r"\s+", "", m[1]) + "]", s); open(p, "w").write(s)
write_json(f"assets/doors/{NAME}.json", {"name": "Great Zimbabwe", "building": f"architecture/{NAME}", "_about": "doors of split poles in the houses' daga doorways", "doors": [{"markers": True, "style": "tower", "color": "#6b4d33", "accent": "#4a3524"}]})
index_add(("Doors", f"doors/{NAME}"), ("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}"))
