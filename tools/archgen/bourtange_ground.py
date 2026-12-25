"""BOURTANGE'S EARTHWORKS (bourtange.py's ground): the five-bastioned fort, its ravelins, crownwork and envelope and the
far bank of the outer moat, on OpenStreetMap's water's edge (c OpenStreetMap contributors, ODbL 1.0) and with the
cross sections measured in AHN, the height model of the Netherlands (osm/bourtange-ground.json). Heights: NAP - 3.7."""
import json, math, os
import osmplan
from geom import area2, seg_d
from earthwork import Land, sharpen, lerp, meet

NAP = 3.7
PLACE = 47753352                                       # OSM's place node, in the middle of the market square: the origin
_raw = {e["id"]: e for e in json.load(open(osmplan.DIR + "/bourtange.json"))["elements"]}
SITE = osmplan.Site("bourtange", origin=tuple(_raw[PLACE]["pts"][0]))
FEAT = {f.id: f for f in SITE.features}
TOWN, WATER = 3.2, .6                                  # the town's floor (6.9 m NAP), the moats' water
WAY = 2.1                                              # the outworks' ground and the bridges' decks (5.8 m NAP)

_nodes = [tuple(p) for i in (1463037, 1463044) for r in FEAT[i].rings for p in r]
snap = lambda P: [min(_nodes, key=lambda q: math.dist(q, p)) for p in P]
cw = lambda P: P if area2(P) > 0 else P[::-1]          # (walked with the land on the right)

FORT = sharpen(snap([(-54, -79), (-69, -92), (-42, -160), (16, -113), (10, -97), (53, -80), (60, -93), (139, -90), (112, -19), (93, -20), (91, 29), (109, 31), (130, 105), (57, 100), (49, 79),
                     (-1, 96), (4, 113), (-58, 156), (-78, 83), (-63, 73), (-88, 31), (-106, 42), (-165, -6), (-105, -46), (-87, -36)]), 10)
CURTAIN = {"nw": 24, "n": 4, "e": 9, "s": 14, "sw": 19}  # the edges between the bastions

# (d in from the water's edge, height)
S_FORT = [(-1.4, 0), (0, .95), (1.5, 1.6), (3.5, 1.9), (10.3, 7.65), (10.6, 7.8), (12.5, 7.8), (14.2, 6.6)]
S_OUT = [(-1.4, 0), (0, .8), (1.5, 1.7), (3.2, 1.9), (6.5, 4.3), (9, 4.7), (11.5, 3.3), (15, WAY)]
S_CROWN = [(-1.4, 0), (0, .8), (1.5, 1.8), (3, 1.9), (8, 5.6), (11.5, 5.9), (13.3, 4.7), (19, WAY)]
S_ENV = [(-1.4, 0), (0, 1.0), (2, 3.2), (5, 3.7), (8, 4.1), (9.4, 4.1), (11.4, 2.5), (12.4, WAY)]
S_LOW = [(-1.4, 0), (0, .8), (1.5, 1.7), (2.0, WAY), (2.1, WAY), (2.2, WAY), (2.3, WAY), (2.4, WAY)]


def facing(P, high, low, near):
    """an outwork's sections: `high` on the edges that look away from the fort, `low` on those toward it (`near`: a test
    of an edge's middle and outward normal)"""
    out = []
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b)
        n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
        out.append(low if near(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), n) else high)
    return out


# ---- the fort: gaps for its two gates, the postern and the casemates, the bastions' surveyed ground
_g = json.load(open(osmplan.DIR + "/bourtange-ground.json"))
_G = [[int(v) / 10 for v in r.split()] for r in _g["rows"]]
fort = Land(FORT, S_FORT)
road = lambda d: WAY + (TOWN - WAY) * min(1, max(0, (d - 4) / 15))                # a gate's roadway, rising to the town
door_ = lambda d: 1.6 + (TOWN - 1.6) * min(1, max(0, (d - 2.5) / 6))
pit = lambda d: TOWN if d > 10.4 else None
HW, HP, PIT = 2.05, .8, (10.35, 17.0)                    # half the gates' and the postern's slots; the casemates' depth
N_U = fort.locate(CURTAIN["n"], 28.4, -75.4)[0]
S_U = fort.locate(CURTAIN["s"], 20.7, 75.5)[0]
P_U = fort.locate(CURTAIN["nw"], -56.1, -63.2)[0]
CASE = [("e", -9.8), ("e", 28.4), ("sw", -9.1)]          # six casemates in a row from u, 2.95 m each
CW_ = 17.7
GAPS = [("n", N_U - HW, N_U + HW, road), ("s", S_U - HW, S_U + HW, road), ("nw", P_U - HP, P_U + HP, door_), *[(c, u, u + CW_, pit) for c, u in CASE]]
for c, a, b, f in GAPS: fort.gap(CURTAIN[c], a, b, f)
# the gangways to the two latrines over the moat, through the breastwork
gang = lambda d: 5.7 + (d - 10.3) * .2 if d > 10.2 else None
SECRET = [("e", fort.locate(CURTAIN["e"], 95.9, 5.2)[0]), ("sw", fort.locate(CURTAIN["sw"], -80.7, 54.2)[0])]
for c, u in SECRET: fort.gap(CURTAIN[c], u - .8, u + .8, gang, .4)
# the guns: (edge, along it) -- OpenStreetMap's on the south-east, north-east, mill and south-west bastions, the rest set to match
GUNS = [(12, 24.6), (12, 28.9), (12, 34.8), (11, 46.9), (11, 41.0), (11, 14.5), (6, 38.9), (1, 49.7), (16, 51.3), (2, 36.0), (7, 40.0), (17, 40.0), (21, 38.0), (22, 34.0)]
sill = lambda d: 6.75 if d > 10 else None
for i, u in GUNS: fort.gap(i, u - .5, u + .5, sill, .45)


PADS = [(-37.92, -56.98, 6.63, 29.2, 2.4631), (67.1, 47.1, 7.9, 12.87, .9186), (35.6, 58.6, 6.6, 13.6, 1.8429), (-75.58, 6.42, 8.63, 12.1, .5715), (-28.855, -73.275, 8.18, 9.53, .9229)]


def pads(pts, y=TOWN - .02):
    """the rampart's foot cut away for the houses that stand in it (x, z, span, length, yaw)"""
    for x, z, w, l, a in PADS:
        c, s = math.cos(a), math.sin(a)
        loc = lambda p: ((p[0] - x) * c - (p[2] - z) * s, (p[0] - x) * s + (p[2] - z) * c)
        pts = [p for p in pts if not (abs(loc(p)[0]) < w / 2 + .55 and abs(loc(p)[1]) < l / 2 + .55)]
        n = round(l / 1.6)
        for u, v in [(i * (w / 2 + .12), (l / 2 + .12) * (2 * k / n - 1)) for i in (-1, 0, 1) for k in range(n + 1)] + [(w * j / 4, k * (l / 2 + .12)) for j in (-1, 1) for k in (-1, 1)]:
            pts.append((x + u * c + v * s, y, z - u * s + v * c))
    return pts


def _inner():
    pts = []
    keep = lambda x, z, r: all((p[0] - x) ** 2 + (p[2] - z) ** 2 > r * r for p in pts)
    foot = lambda d: 6.6 - .2 * (d - 14.2) / 2.8 if d <= 17 else 6.4 - 3.2 * min(1, (d - 17) / 3.3)
    bands = []
    for c, e in CURTAIN.items():
        L = fort.dir[e][2]
        pits = [(a, b) for q, a, b, f in GAPS if q == c and f is pit]
        slots = [(a, b, f) for q, a, b, f in GAPS if q == c and f is not pit]
        bands.append((e, L))
        for a, b, f in slots:                              # the slot's edges, high and low
            for d in (15.0, 15.8, 16.6, 17.4, 18.2, 19, 19.8, 20.3):
                for u, y in ((a - .1, foot(d)), (a, f(d)), (b, f(d)), (b + .1, foot(d))): pts.append((*fort.at(e, u, d), y))
        for a, b in pits:
            for u, y in ((a - .1, None), (a, TOWN), (b, TOWN), (b + .1, None)):
                for d in (14.9, 15.6, 16.3, 17.0, 17.9, 18.8, 19.6): pts.append((*fort.at(e, u, d), foot(d) if y is None else y))
        turn = lambda i: math.tan(.5 * math.acos(sum(a * b for a, b in zip(fort.dir[i - 1][:2], fort.dir[i][:2])))) * 20.3
        ua, ub = max(12, turn(e)), max(12, turn((e + 1) % len(FORT)))      # (as far as the flanks' own slopes)
        n = round((L + ua + ub) / 2.2)
        for d in (17.0, 20.3):
            for k in range(n + 1):
                u = -ua + (L + ua + ub) * k / n
                x, z = fort.at(e, u, d)
                D = max(d, *(fort.locate(j, x, z)[1] for j, on in ((e - 1, u < 0), ((e + 1) % len(FORT), u > L)) if on), 0)      # (past the curtain's end the flank's walk goes on)
                y = TOWN if any(a - .2 < u < b + .2 for a, b in pits) else foot(D)
                if any(a - 1 < u < b + 1 for a, b, _ in slots) or any(min(abs(u - a), abs(u - b)) < 1 for a, b in pits): continue
                pts.append((x, z, y))
    pts = [(x, y, z) for x, z, y in pts]
    flank = [(i, fort.dir[i][2]) for i in range(len(FORT)) if i not in CURTAIN.values()]
    for i, L in flank:                                     # the walk behind the bastions' parapets
        a, b = fort.span(i, fort.K - 1)
        for k in range(1, int((b - a) / 3)):
            x, z = fort.at(i, a + (b - a) * k / int((b - a) / 3), 17.2)
            d = min(seg_d((x, z), FORT[j], FORT[(j + 1) % len(FORT)]) for j in range(len(FORT)))
            if d > 16.9 and keep(x, z, 1.7): pts.append((x, 6.4, z))
    knees = [(i, FORT[i]) for e in CURTAIN.values() for i in (e, (e + 1) % len(FORT))]      # where curtain and flank meet: the walk rounds the outside of the bend
    for i, _ in knees:
        for d in (15.6, 17.0, 18.6, 20.3):
            (x, z) = meet(fort.at(i - 1, 0, d), fort.at(i - 1, 1, d), fort.at(i, 0, d), fort.at(i, 1, d))
            pts = [p for p in pts if math.dist((x, z), p[::2]) > 1.2] + [(x, foot(d), z)]
    (x0, z0), c = _g["origin"], _g["cell"]
    H = {}
    for j, r in enumerate(_G):
        for i, v in enumerate(r):
            x, z = x0 + c * i, z0 + c * j
            H[i, j] = y = TOWN if v < 7.45 else min(v - NAP, 6.45 if math.dist((x, z), (-28, -103)) > 13 else 9)
    from geom import inside
    n = 0
    for (i, j), y in H.items():
        x, z = x0 + c * i, z0 + c * j
        if not inside(x, z, FORT) or min(seg_d((x, z), FORT[k], FORT[(k + 1) % len(FORT)]) for k in range(len(FORT))) < 15.6: continue
        for i, p in knees:
            D = max(fort.locate(k, x, z)[1] for k in (i - 1, i))
            if math.dist(p, (x, z)) < 32 and D > 14.2: y = max(y, foot(D))
        if any(-14 < fort.locate(e, x, z)[0] < L + 14 and fort.locate(e, x, z)[1] < 21.5 for e, L in bands): continue
        if y == TOWN and all(H.get((i + a, j + b)) == TOWN for a in (-1, 0, 1) for b in (-1, 0, 1)) and (i % 4 or j % 4): continue
        if keep(x, z, 1.7): pts.append((x, y, z))
    return pts


fort.build(pads(_inner()), step=2.4)

# ---- the outworks
def outwork(P, high, near, gaps=(), short=13, step=9, ends=9.0):
    P = sharpen(cw(snap(P)), short)
    L = Land(P, facing(P, high, S_LOW, near))
    for (x, z), hw, side in gaps:                          # (a way through its rampart, by the point where it crosses the edge)
        i = min(range(len(P)), key=lambda k: seg_d((x, z), P[k], P[(k + 1) % len(P)]))
        u = L.locate(i, x, z)[0]
        L.gap(i, u - hw, u + hw, lambda d: WAY if d > 1.8 else None, side)
    return L.build(step=step, ends=ends)


toward = lambda c, lim=0.0: (lambda m, n: (n[0] * (c[0] - m[0]) + n[1] * (c[1] - m[1])) / math.dist(c, m) > lim)
OUTWORKS = {
    "north ravelin": outwork([(61, -185), (79, -132), (78, -115), (41, -117), (14, -139), (19, -145), (33, -165)], S_OUT, lambda m, n: n[1] > .3, ends=22.0),
    "west ravelin": outwork([(-163, -121), (-145, -72), (-132, -56), (-97, -77), (-85, -110), (-103, -121)], S_OUT, lambda m, n: n[0] > .3 and n[1] > -.5),
    "south ravelin": outwork([(69, 200), (121, 248), (154, 195), (110, 186)], S_OUT, lambda m, n: n[1] < 0),
    "east ravelin": outwork([(222, 110), (274, 78), (228, 36), (208, 67)], S_OUT, lambda m, n: n[0] < 0),
    "crownwork": outwork([(126, 11), (141, -29), (231, -6), (207, 39), (191, 37), (182, 89), (202, 92), (228, 188), (146, 177), (144, 158), (107, 163), (73, 168), (73, 188), (29, 208), (0, 141), (20, 126),
                          (30, 115), (39, 113), (48, 118), (155, 122), (155, 114)], S_CROWN, lambda m, n: m[1] < 134 and m[0] < 50 or n[1] < -.85 and m[1] > 100 or n[0] < -.5 and m[0] > 100 and m[1] < 125, gaps=[((110.5, 162.5), 2.6, 3.0)], short=8.5),
}


def envelope(P, inner, gaps=()):
    """the C-shaped covered way: its rampart on the outer moat, low toward the ravelins (`inner`: the first and last points of that side)"""
    Q = snap(P)
    a, b = (min(range(len(P)), key=lambda k: math.dist(P[k], p)) for p in inner)
    tag = [S_LOW if a <= i < b else S_ENV for i in range(len(P))]
    # (sharpen each side by itself, so that the edges keep their side)
    pts = [(p, t) for p, t in zip(Q, tag)]
    while True:
        n = len(pts)
        L, i = min((math.dist(pts[k][0], pts[(k + 1) % n][0]), k) for k in range(n))
        if L >= 14: break
        w, x, y, z = (pts[(i + k) % n][0] for k in (-1, 0, 1, 2))
        q = meet(w, x, y, z); m = ((x[0] + y[0]) / 2, (x[1] + y[1]) / 2)
        pts[i] = (q if q and math.dist(q, m) < 14 else m, pts[(i + 1) % n][1]); pts.pop((i + 1) % n)
    if area2([p for p, _ in pts]) < 0: pts = [(pts[-k][0], pts[-k - 1][1]) for k in range(len(pts))]
    L = Land([p for p, _ in pts], [t for _, t in pts])
    for (x, z), hw, side in gaps:
        i = min(range(len(pts)), key=lambda k: seg_d((x, z), L.P[k], L.P[(k + 1) % len(pts)]))
        u = L.locate(i, x, z)[0]
        L.gap(i, u - hw, u + hw, lambda d: WAY if d > 1.2 else None, side)
    return L.build(step=12)


OUTWORKS["envelope"] = envelope(
    [(-183, -166), (-93, -163), (-68, -227), (-64, -229), (-11, -187), (-5, -187), (94, -253), (98, -251), (118, -139), (235, -126), (193, -66), (192, -60), (299, -36), (303, -32), (254, 42), (233, 24),
     (251, -10), (251, -15), (146, -43), (169, -108), (94, -114), (92, -135), (69, -202), (65, -203), (20, -174), (6, -155), (0, -150), (-52, -192), (-55, -190), (-79, -123), (-100, -136), (-177, -137),
     (-181, -135), (-158, -63), (-147, -46), (-201, -12), (-202, -2), (-199, 3), (-102, 70), (-73, 186), (-70, 189), (-66, 190), (-10, 151), (21, 219), (31, 221), (55, 209), (76, 228), (9, 265), (-24, 191),
     (-92, 236), (-126, 85), (-241, 5), (-245, 0), (-242, -8), (-182, -45), (-221, -153), (-220, -159), (-215, -165)], ((254, 42), (76, 228)), gaps=[((-180.8, -166), 2.4, 3.0)])
OUTWORKS["south-east envelope"] = envelope([(271, 170), (253, 104), (228, 118), (247, 187), (246, 199), (237, 206), (171, 195), (156, 221), (291, 242)], ((253, 104), (156, 221)), gaps=[((272.5, 176), 2.4, 3.0)])

# ---- the far bank of the outer moat (its two lakes, N and E, closed off here at the site's edge), and the land round it
BANK = sharpen([(-183, -174), (-97, -174), (-77, -231), (-66, -240), (-11, -201), (81, -263), (101, -269), (126, -147), (247, -134), (262, -118), (330, -72), (326, -51), (313, -30), (265, 46), (285, 71), (286, 78),
                (261, 99), (280, 168), (304, 253), (243, 242), (151, 226), (129, 263), (120, 263), (85, 234), (59, 248), (-18, 294), (-70, 331), (-93, 250), (-133, 94), (-156, 89), (-175, 65), (-254, 7), (-264, -6),
                (-253, -20), (-222, -30), (-203, -41), (-196, -68), (-236, -153), (-230, -167), (-217, -174)], 9)


def hull(P):
    """the convex outline round the points"""
    def half(Q):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) <= (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]): h.pop()
            h.append(p)
        return h[:-1]
    return half(sorted(P)) + half(sorted(P)[::-1])


def border(d, step):
    """the site's outline `d` out from the hull of the outer moat, a point every `step` metres"""
    L = Land(sharpen(cw(hull(BANK)), 25), [(-d, 0), (0, 0), (1, 0)])
    out = []
    for i in range(len(L.P)):
        a, b = L.corner(i, 0), L.corner((i + 1) % len(L.P), 0)
        n = max(1, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


far = Land(cw(BANK)[::-1], [(-1.2, 0), (0, .9), (2, 1.9), (3.5, WAY)], out=True).build([(x, WAY, z) for x, z in border(20, 24)], step=14, border=[(x, 0, z) for x, z in border(34, 24)])
OUTWORKS["far bank"] = far
EDGE_IN = border(16, 60)                              # the water's sheet ends under the far bank
