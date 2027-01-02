#!/usr/bin/env python3
"""EDINBURGH CASTLE ON ITS ROCK, as it stands: assets/architecture/edinburgh-castle.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/edinburgh-castle.json): every wall, battery and house on its outline, most houses' heights, the Lang Stairs, the esplanade's edges.
WELL KNOWN: the rock's top 130 m above the sea and some 80 over the ground round it, sheer on three sides, the way up by the tail on the east; the Half Moon Battery of 1588
over David's Tower; the Portcullis Gate (1577) under the Argyle Tower; St Margaret's Chapel (about 1130); the Great Hall (1511) with its open oak roof; the Royal Palace, altered 1617;
the Governor's House 1742, the New Barracks 1799, the gatehouse 1888, the National War Memorial 1927; Mons Meg (1449), 4 m long with a bore of half a metre.
ESTIMATED: the courts' levels, the walls' height over the rock, windows; the rock is 56 m here (its foot stands at 74 m). NOT BUILT: the vaults, rooms but for the chapel, the Great Hall and the
Memorial's Hall of Honour, the low defence under the Argyle Battery, the esplanade's eastern half with its monuments, the Flodden Wall's spur, the town.

THE FRAME: metres, x east, z south, y 0 = 74 m above the sea.   python3 code/tools/archgen/edinburgh.py"""
import math
from castlekit import PI, Q, ptd
from curtain import simplify
from kit import Doc, FLAT, ROUND, r4
from massing import Mass, blend, edges, fine, ground, line_dist, on_path, poly_dist, row, squared
from geom import inside_pt
from meshkit import Mesh
from osmplan import Site
from stairs import flights_along

NAME = "edinburgh-castle"; TOP = 54.0
S = Site(NAME, origin=(55.94841, -3.199844)); OF = {f.id: f.outer for f in S.find()}
D = Doc(); K = Mass(D)
hit = lambda p, P: inside_pt(p, P)

# ------------------------------------------------------------------------------------------------ the courts and their levels
CASTLE = [p for p in simplify([tuple(p) for p in OF[4301292]], .8, True) if not (-55 < p[0] < -14 and p[1] < -76)]; i = next(i for i, p in enumerate(CASTLE) if p[1] > -76.5 and -18 < p[0] < -12); CASTLE[i:i] = [(-49, -73)]   # (without the low defence)
EAST = [(8, -41), (21, -28), (34, -18), (39, -16), (45, -12), (51, -6), (56, 0), (59, 8), (59, 13), (56, 20), (52, 22.5), (43, 25)]      # the Forewall and the Half Moon Battery
NORTH = [(-21, -33), (-27, -41), (-28, -46), (-14, -48), (-1.5, -39.5)]
UPPER = NORTH + [(3, -36)] + EAST + [(44, 31), (44, 42), (40, 51), (22, 53), (-4, 55), (-20.7, 54), (-25.5, 16), (-27, 7), (-27, -2), (-33, -4), (-26, -14)]
OUTER = [(8.9, -58.6), (14, -52), (21, -57), (28, -50), (29, -46), (55, -41), (56, -37), (62, -40), (74, -42), (86, -45), (87, -41), (85, -37), (76, -25), (78, -16), (80, 0), (97, 13), (79, 16), (65, 19), (52, 23)] + EAST[:-2][::-1] + [(4.6, -41.8)]
WEST = [(-92, -91), (-136, -86), (-144, -76), (-142, -60), (-138.5, -58), (-135, -21), (-146, -15)]                                      # the inner line of the western defences
LOW = WEST + [(-148, -14), (-169.5, -55), (-151, -93), (-151, -102), (-130.5, -114), (-108, -104), (-104, -107), (-90, -99)]
DITCH = [(76, -25), (87, -41), (101, -40), (92, -24), (93, -7), (106, 4), (97, 13), (80, 0), (78, -16)]
SQUARE = [(92, -24), (101, -40), (105, -50), (150, -55.5), (150, -4.5), (109, 5), (106, 4), (93, -7)]                                    # the esplanade, its western half
ROAD = [(160, -22, 32.2), (92, -17.6, 34.5), (78, -16, 34.6), (66, -15, 34.8), (56, -20.5, 35.6), (47, -27.5, 36.6), (32, -34, 38), (19, -40, 39.2), (9.5, -47.3, 40.1), (2, -54, 40.9), (-8, -62.5, 41.4), (-17, -64, 41.5), (-35, -62, 41.8),
        (-45, -58, 42.2), (-51, -48, 43.2), (-55, -35, 44.8), (-59, -20, 46.6), (-61, -5, 48.4), (-57, 4, 49.6), (-49, 6.5, 50.8), (-41.5, 2.5, 52.1), (-35.2, -3.6, 53.3), (-30, -9, 54), (-22, -18, 54), (-15, -25, 54)]
TERRACE = [(-190, 140, .2), (-150, 126, 2), (-100, 112, 6), (-40, 104, 11), (20, 95, 16), (75, 78, 21), (125, 52, 26), (160, 26, 29.5), (172, 8, 31), (171, -10, 32), (162, -20, 32.2), (150, -21.3, 32.3)]      # Johnston Terrace, up the south side
middle = blend([(x, z, y) for x, z, y in ROAD[9:22]] + [(-50, -75, 41.5), (-14, -72, 41.5), (-62, -80, 41.5), (-80, -90, 40), (-88, -50, 41.5), (-97, -66, 39), (-118, -52, 38), (-128, -78, 37), (-128, -24, 38), (-104, -18, 40), (-120, -2, 37), (-100, 22, 40),
                 (-88, 42, 41), (-70, 50, 43), (-62, 10, 47.5), (-52, 28, 48), (-45, 40, 48), (-30, 40, 50), (-80, -15, 44.5), (-72, -35, 43.5)], 3.5)
outer = blend([(x, z, y) for x, z, y in ROAD[2:10]] + [(70, 12, 34.5), (25, -50, 38), (50, -38, 36.5), (72, -36, 34.8), (60, 5, 35)], 3.5)


WALLED = [CASTLE + CASTLE[:1], NORTH[1:], WEST]                                                           # (the ground keeps a cell back from a rampart's face: its paved strip covers the step)
def court(x, z, rim=True):
    """the ground inside the walls"""
    p = (x, z); near = rim and min(line_dist(p, L) for L in WALLED) < 3.1; r, yr = on_path(p, ROAD); k = min(1, max(0, (r - 2.9) / 3)); on = lambda y: yr * (1 - k) + y * k
    if hit(p, UPPER): return max(36.0, outer(x, z)) if rim and line_dist(p, EAST) < 3.1 else (38 if x > 38 else TOP - 11) if near else TOP
    if hit(p, OUTER): return max(on(outer(x, z)), (42 - 2.2 * line_dist(p, EAST[:3])) if r > 3.4 else 0) - 2.3 * near
    if x > 54 and z > 8: return 33.0                                                                # (a sliver of the survey's outline outside the outer ward's south wall)
    if hit(p, LOW): return 30.0 - 2.3 * near
    d = min(line_dist(p, [(-44, -21)] + NORTH[1:] + [(3, -36)]), line_dist(p, [(-47, -14), (-44, -21)])); y = on(middle(x, z))
    return max(y, min(51.5 - 2.4 * d, y + 2.5 * max(0, r - 3.2))) - 2.3 * (near and r > 3)                                         # (the crag under the chapel)


RIM = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for a, b in edges(CASTLE) for n in [max(1, round(math.dist(a, b) / 4))] for i in range(n)]
MID = (-50, -25)
def edge_level(q):
    k = 2.5 / math.dist(q, MID); p = (q[0] + (MID[0] - q[0]) * k, q[1] + (MID[1] - q[1]) * k)
    if line_dist(q, EAST) < 6: return 35
    if q[0] > 38 and q[1] > 0: return 38
    return TOP - 11 if poly_dist(p, UPPER) < 3 else court(*p, False) - 5
RIMY = [edge_level(q) for q in RIM]
def slope(t):
    for (a, u), (b, v) in zip(FALL, FALL[1:]):
        if t <= b: return u + (v - u) * (t - a) / (b - a)
    return 0.0
FALL = [(0, 1), (4, .86), (9, .62), (16, .43), (27, .25), (42, .1), (60, 0)]


def hill(x, z):
    p = (x, z)
    if hit(p, DITCH): return 30.0
    if hit(p, SQUARE): return 34.4 - max(0, x - 92) * .036
    if hit(p, CASTLE): return court(x, z)
    i = min(range(len(RIM)), key=lambda i: math.dist(p, RIM[i])); d = poly_dist(p, CASTLE); w = math.sin(x * .17 + z * .09) + .7 * math.sin(z * .23 - x * .13)
    y = RIMY[i] * slope(d * (1 + .13 * w)) + .5 * w * (3 < d < 45); ds = poly_dist(p, SQUARE); y = max(y, (34.4 - max(0, min(x, 160) - 92) * .036) - .4 - .62 * max(0, ds - 1) if ds < 60 else 0)
    r, yr = on_path(p, TERRACE); y = max(min(y, yr - .1 + 1.1 * max(0, r - 4.4)), yr - .1 - .62 * max(0, r - 4.6)); r2, _ = on_path(p, TERRACE[-2:])
    return max(0.0, y if r2 > 6 else max(y, 32.1))


def kind(x, z, steep):
    p = (x, z)
    if hit(p, SQUARE): return "esplanade"
    if hit(p, CASTLE) and not hit(p, DITCH): return "rock" if steep > .9 else "court" if not hit(p, LOW) else "grass"
    return "rock" if steep > .78 and poly_dist(p, CASTLE) < 40 and x < 88 or poly_dist(p, CASTLE) < 2.5 else "grass"


G = ground(K, "hill", (-216, -180, 231, 171), 3.0, hill, kind, ledge=2.6, abouts={"rock": "CASTLE ROCK: the plug of a volcano, basalt, bare and sheer on three sides", "grass": "the slopes round its foot, and the tail the ice left behind it on the east", "court": "the wards' paving"})
K.ribbon("way up", fine(TERRACE, 6), 8.4, .1, about="Johnston Terrace, climbing the south side to the esplanade")
K.ribbon("castle road", fine([(149.5, -21.3, 32.35)] + ROAD[1:], 3), 4.6, .1, about="the one way in: over the ditch, through the gatehouse, under the Portcullis Gate, round to Foog's Gate")
K.mass("ditch bridge", [(76, -19.5), (76, -12.5), (94, -14.2), (94, -21.2)], 28, 34.5, "the causeway over the dry ditch", "rampart", walked=True)

# ------------------------------------------------------------------------------------------------ the walls
below = lambda d: lambda x, z: G(x, z) - d
foot = lambda out=3.0, d=2.0: (lambda x, z: min(G(x + a, z + b) for a in (-out, 0, out) for b in (-out, 0, out)) - d)
K.rampart("argyle battery", [(9, -58.8), (0, -67), (-13, -75), (-49, -73), (-56.5, -81), (-67.5, -89.5)], 41.6, foot(), CASTLE, guns=5.2, about="the ARGYLE BATTERY and Mills Mount, over the town on the north")
K.rampart("north-west wall", [(-67.5, -89.5), (-76, -93), (-90, -99)], lambda x, z: court(x, z + 3), foot(), CASTLE)
K.rampart("western defences", [(-90, -99), (-104, -107), (-108, -104), (-130.5, -114), (-151, -102), (-151, -93), (-170, -55), (-148, -14), (-146, -13)], 30.0, foot(), LOW, about="the WESTERN DEFENCES, low on the rock")
K.rampart("hospital terrace", WEST, lambda x, z: 37.6, 28.0, (-118, -50))
K.rampart("south wall", [(-146, -13), (-110, 26.5), (-103, 37), (-88, 48), (-74, 53), (-65, 52), (-49, 44), (-38.5, 44), (-19, 56)], lambda x, z: middle(x + 1, z - 3), foot(), CASTLE, about="the south wall, behind the New Barracks")
K.rampart("chapel rampart", NORTH[1:], TOP, lambda x, z: 41.0, UPPER, guns=5.0, about="the rampart before the chapel, over the crag")
K.rampart("forewall battery", EAST[:3] + [(36, -16.6)], TOP, lambda x, z: 37.0, UPPER, guns=4.2, about="the FOREWALL BATTERY")
K.rampart("half moon battery", [(36, -16.6)] + EAST[3:], TOP, lambda x, z: 31.5, UPPER, t=2.2, guns=3.6, batter=.05, strip=7.0, about="the HALF MOON BATTERY (1588), built round the stump of David's Tower")
K.rampart("outer ward north wall", [(13, -52), (21, -57), (28, -50), (29, -46), (55, -41), (56, -37), (62, -40), (74, -42), (86.5, -45), (87.5, -41), (85, -37), (76.5, -25.5)], lambda x, z: outer(x, z), foot(), OUTER, guns=4.5)
K.rampart("outer ward south wall", [(80, 1), (97, 13), (79, 16), (65, 19), (53, 22.5)], lambda x, z: outer(x, z), foot(), OUTER)
K.rampart("outer ward inner wall", [(6.2, -42.8), (19, -36), (29, -31), (38.5, -25.5), (42, -25), (48, -17.5)], lambda x, z: G(x - 2.2, z - 2.2) if x < 0 else outer(x, z) + 1.6, lambda x, z: outer(x, z) - 1.5, (25, -28), strip=1.5)
K.rampart("esplanade wall north", [(101, -41), (105, -50), (150, -55.5)], lambda x, z: 34.4 - max(0, x - 92) * .036, foot(2), SQUARE, t=.6, strip=2)
K.rampart("esplanade wall south", [(150, -4.5), (109, 5), (106, 4)], lambda x, z: 34.4 - max(0, x - 92) * .036, foot(2), SQUARE, t=.6, strip=2)
K.garita("sentry turrets", [(-170, -55, 30), (-130.5, -114.5, 30), (-146.5, -13.5, 33.5), (-68, -89.5, 41.3)])

# ------------------------------------------------------------------------------------------------ the gates
T = K.sub((72.5, -15.6), math.atan2(-.995, -.1)+PI)                                                      # (its x along the front, its z to the field)
Y = 34.55; W_ = 1.75
for s, nm in ((-1, "south"), (1, "north")):
    T.mass(f"gatehouse {nm} foot", [(s * W_, -6), (s * 7.2, -6), (s * 7.2, 6), (s * W_, 6)], 29, Y, role="dressed")
    T.mass(f"gatehouse {nm}", [(s * W_, -6), (s * 7.2, -6), (s * 7.2, 6), (s * W_, 6)], Y, Y + 4.6, "the GATEHOUSE of 1888: Bruce and Wallace in its niches" if s < 0 else None, "dressed")
    T.add(f"gatehouse niche {nm}", Mesh().box(0, 0, 1.5, .5, 0, .35).box(-.62, 0, .22, .4, .35, 2.9).box(.62, 0, .22, .4, .35, 2.9).box(0, 0, 1.5, .55, 2.9, 3.2).lathe([(.34, .35), (.3, 1.2), (.36, 1.75), (.13, 1.95), (.18, 2.1), (.15, 2.35), (.02, 2.45)], 8).part(at=[[r4(T.m(s * 3.4, 6.15)[0]), Y + 1.2, r4(T.m(s * 3.4, 6.15)[1]), r4(T.line((0, 0), (1, 0))[2])]]), None, "dressed")
T.wall("gatehouse arch front", (-W_, 5.2), (W_, 5.2), 1.6, Y, Y + 4.6, [dict(at=0, width=3.0, sill=0, springing=2.5, head=ROUND, glass=False, surround={"head": False})], role="dressed"); T.wall("gatehouse arch back", (-W_, -5.2), (W_, -5.2), 1.6, Y, Y + 4.6, [dict(at=0, width=3.0, sill=0, springing=2.5, head=ROUND, glass=False)], role="dressed")
T.door((-W_, 5.2), (W_, 5.2), 0, Y, 3.0, 4.0, "castle", 2)
T.house("gatehouse upper", [(-7.2, -6), (7.2, -6), (7.2, 6), (-7.2, 6)], Y + 4.6, [3.6], [row(.8, 1.0, 1.7, every=3.2, end=1.6, surround={"head": False})], foot=0, roof=("flat", {"breast": .7, "h": .7, "step": 1.7, "wide": 1.0}), role="dressed")
T.house("gatehouse north wing", [(7.2, -5), (14, -5), (14, 3.5), (7.2, 3.5)], Y, [4.4], [row(.7, 1.4, 1.5, every=3)], roof=("flat", {"breast": .5, "h": .5, "step": 1.7, "wide": 1.0}), role="dressed"); T.house("gatehouse south wing", [(-7.2, -5), (-21, -5), (-21, 3.5), (-7.2, 3.5)], Y, [4.4], [row(.7, 1.4, 1.5, every=3)], roof=("flat", {"breast": .5, "h": .5, "step": 1.7, "wide": 1.0}), role="dressed")

P = K.sub((6.5, -50.2), math.atan2(.73, .69)); Y2 = 40.5                                                 # the Portcullis Gate: x along its front, z to the field
for s, a, b in ((-1, -7.2, -1.7), (1, 1.7, 7.2)):
    P.mass(f"portcullis gate {'south' if s < 0 else 'north'}", [(a, -4.25), (b, -4.25), (b, 4.25), (a, 4.25)], 33, Y2 + 4.6, "the PORTCULLIS GATE (1577), three doors and a portcullis in a passage cut through the rock" if s < 0 else None)
for z_, nm in ((3.65, "front"), (-3.65, "back")): P.wall(f"portcullis arch {nm}", (-1.7, z_), (1.7, z_), 1.2, 39.2, Y2 + 4.6, [dict(at=0, width=2.9, sill=0, springing=3.6, head=ROUND, glass=False, **({"surround": {"head": False}} if z_ > 0 else {}))])
P.portcullis("portcullis", (-1.7, 2.3), (1.7, 2.3), Y2 + 2.9)
P.add("portcullis gate pilasters", Mesh().box(-2.2, 0, .55, .4, 0, 4.3).box(2.2, 0, .55, .4, 0, 4.3).box(0, 0, 5.4, .55, 4.3, 4.75).box(0, 0, 3.0, .3, 4.75, 6.1).part(at=[[r4(P.m(0, 4.4)[0]), 40.2, r4(P.m(0, 4.4)[1]), r4(P.line((0, 0), (1, 0))[2])]]), "its Renaissance front", "dressed")
P.house("argyle tower", [(-7.2, -4.25), (7.2, -4.25), (7.2, 4.25), (-7.2, 4.25)], Y2 + 4.6, [3.6, 3.4], [row(.8, 1.1, 1.6, every=3.4, surround={"head": False}), row(.8, 1.0, 1.5, every=3.4, surround={"head": False})], foot=0, roof=("gable", 48), crow=True, stacks=2, about="the ARGYLE TOWER over it, its upper storeys of 1887")

# ------------------------------------------------------------------------------------------------ the summit: the chapel, Crown Square
win = lambda w, sill, h, every=4.2, head=FLAT, **kw: row(w, sill, h, head, every, surround={"head": False}, **kw)
CH = squared(OF[41299985]); K.house("st margaret's chapel", CH, TOP + .1, [4.1], [None], hall=True, roof=("gable", 44), t=.7, faces={k: [win(.32, 1.9, .95, 2.6, ROUND)] for k in range(4)}, courses=False, about="ST MARGARET'S CHAPEL (about 1130), the oldest house here: one small nave, a round apse walled into its square end", role="old stone",
        doors=[(((CH[2][0] * .72 + CH[3][0] * .28), (CH[2][1] * .72 + CH[3][1] * .28)), 1.0, 2.1, ROUND, "romanesque")] if CH[2][1] < CH[0][1] else [(((CH[0][0] * .72 + CH[1][0] * .28), (CH[0][1] * .72 + CH[1][1] * .28)), 1.0, 2.1, ROUND, "romanesque")])
K.raise_houses()
gh = squared(OF[467503846]); hx = lambda u, v: (gh[0][0] + (gh[1][0] - gh[0][0]) * u + (gh[3][0] - gh[0][0]) * v, gh[0][1] + (gh[1][1] - gh[0][1]) * u + (gh[3][1] - gh[0][1]) * v)
N_ = 0 if gh[0][1] + gh[1][1] < gh[2][1] + gh[3][1] else 2; nside = lambda u: hx(u, 0 if N_ == 0 else 1)
big = [row(1.5, 2.6, 3.6, every=4.6, end=1.6, tracery={"style": "bars", "cols": 2, "rows": 3, "bar": .1}, surround={"head": False})]
K.house("great hall", gh, TOP + .1, [8.0], [None], hall=True, foot=13, roof=("gable", 42), crow=True, faces={0: big, 2: big}, blind={1, 3}, doors=[(nside(.5), 2.0, 3.2, ROUND, "castle")], about="THE GREAT HALL (1511) of James IV: an open roof of oak on carved corbels, later a barracks, restored 1886")
qa = [(-25.3, 16.2), (-16.6, 15.3), (-12.6, 52.9), (-20.7, 53.6)]; qb = [(-16.6, 15.3), (-9.0, 14.5), (-5.2, 52.2), (-12.6, 52.9)]
for nm, P_ in (("queen anne building west", qa), ("queen anne building east", qb)): K.house(nm, P_, TOP, [3.6, 3.4, 3.2], [win(1.05, 1, 1.7), win(1.05, .9, 1.6), win(1.0, .9, 1.4)], foot=13, roof=("gable", 36), stacks=2, doors=[((-8.3, 21), 1.5, 2.6, FLAT, None)] if "east" in nm else [], about="the QUEEN ANNE BUILDING (1708), the west side of Crown Square" if "east" in nm else None)
# the Royal Palace: the long east range, its square turrets, the clock tower over Crown Square
pal = [(23.8, 14.6), (41, 12.7), (43.6, 31.1), (26, 33.1)]
three = [win(1.1, 1.2, 1.5, 4.4), win(1.3, .9, 2.5, 4.4), win(1.3, .9, 2.5, 4.4), win(1.0, 1.0, 1.5, 4.4)]
K.house("royal palace", pal, TOP, [3.4, 4.3, 4.3, 3.4], three, foot=14, roof=("flat", {"breast": .8, "h": .7, "step": 1.9, "wide": 1.1}), doors=[((24.9, 24.4), 1.3, 2.5, FLAT, None)], about="THE ROYAL PALACE, where James VI was born in 1566 and the Honours of Scotland are kept; its top storey and turrets of 1617")
K.house("royal palace south", [(26, 33.1), (43.6, 31.1), (44.5, 41), (26.5, 42.5)], TOP, [3.4, 4.3, 4.3], three, foot=16, roof=("gable", 44), crow=True, stacks=2)
K.house("royal palace end", [(21.5, 42.9), (44.3, 41), (40.3, 51), (22.4, 52.6)], TOP, [3.4, 4.0, 3.6], three, foot=16, roof=("gable", 42), crow=True, stacks=1)
K.raise_houses()
turret = Mesh().box(0, 0, 3.6, 3.6, -5.5, 3.4).box(0, 0, 4.0, 4.0, 3.4, 3.8); ogee = Mesh().lathe([(2.1, 3.8), (2.0, 4.6), (1.5, 5.3), (.9, 5.8), (.45, 6.5), (.18, 7.4), (.05, 8.6)], 8, sq=.9)
pts = [(40.6, 14.4), (42.9, 30.2), (25.6, 15.9)]
for nm, M, role in (("palace turrets", turret, "stone"), ("palace turrets' caps", ogee, "lead")): K.add(nm, M.part(at=[[x, TOP + 15.4, z, .11] for x, z in pts]), "the palace's square turrets with their ogee caps of lead" if role == "stone" else None, role)
K.add("clock tower", Mesh().lathe([(2.35, -1), (2.35, 19.6), (2.6, 19.7), (2.6, 20.2)], 8, turn=PI / 8).part(at=[[25.0, TOP, 25.0, 0]]), "the eight-sided stair tower, a clock and the flag on it", "stone")
K.add("clock tower crown", Mesh().lathe([(2.0, 20.1), (1.9, 21.6), (1.2, 22.3), (.2, 22.8)], 8, turn=PI / 8).part(at=[[25.0, TOP, 25.0, 0]]), None, "lead")
K.add("flagstaff", Mesh().lathe([(.09, 0), (.05, 11), (.12, 11.1), (.02, 11.3)], 6).part(at=[[25.0, TOP + 22.6, 25.0, 0]]), None, "white"); K.add("flag", Mesh().rings([[(x, 8.6 + .12 * math.sin(x * 1.6), .25 * math.sin(x * 1.9) - .02), (x, 10.9 + .12 * math.sin(x * 1.6), .25 * math.sin(x * 1.9) - .02), (x, 10.9 + .12 * math.sin(x * 1.6), .25 * math.sin(x * 1.9) + .02), (x, 8.6 + .12 * math.sin(x * 1.6), .25 * math.sin(x * 1.9) + .02)] for x in [.05 + .4 * i for i in range(10)]]).part(cantilever=True, at=[[25.0, TOP + 22.6, 25.0, .5]]), "the Union Flag's place", "flag")
# the National War Memorial: the long hall on the north of Crown Square, its wings, the shrine standing out on the highest rock
wm = K.sub((5.45, -2.05), math.atan2(4.8, 36.1)); zf = 7.2
wm.house("war memorial", [(-18, 0), (18, 0), (18, zf), (-18, zf)], TOP + .1, [9.0], [None], hall=True, foot=3, t=.9, roof=("gable", 40), crow=True, faces={2: [win(1.5, 3.4, 4.2, 4.0, ptd(.5), tracery=2)]}, blind={0, 1, 3}, doors=[((0, zf), 2.2, 3.6, ROUND, "bronze"), ((0, 0), 3.6, 5.6, ptd(.5), None)], about="the SCOTTISH NATIONAL WAR MEMORIAL (1927), made out of a barrack block: the Hall of Honour")
oct_ = [(5.3 * math.sin(PI / 4 * (k + .5)), -4.9 + 5.3 * math.cos(PI / 4 * (k + .5))) for k in range(8)]
wm.house("shrine", oct_, TOP + .1, [12.2], [win(1.6, 5.0, 5.4, 4.0, ptd(.8), tracery=2)], hall=True, foot=3, t=.8, roof=("hip", 48), doors=[((0, 0), 3.6, 5.6, ptd(.5), None)], about="THE SHRINE, on the highest point of the rock, tall windows of coloured glass round it")
for s in (-1, 1): wm.house(f"war memorial {'west' if s < 0 else 'east'} wing", [(s * 9.6, zf), (s * 18, zf), (s * 18, zf + 6.4), (s * 9.6, zf + 6.4)], TOP, [7.8], [win(1.3, 3.2, 3.4, 3.0, ptd(.5), tracery=2)], roof=("gable", 42, 1), crow=True)
K.raise_houses()

# ------------------------------------------------------------------------------------------------ the middle ward and the lower houses
def osm(name, i, y, st, rows, **kw): K.house(name, squared(OF[i]), y, st, rows, **kw)
w1 = win(1.05, .95, 1.8, 3.4)
osm("new barracks", 934778550, 44.4, [3.6, 3.5, 3.4], [win(1.1, 1, 2, 3.4), w1, win(1.05, .95, 1.4, 3.4)], foot=10, roof=("gable", 20), stacks=2, doors=[((-76, 3.5), 2.0, 2.8, FLAT, None)], about="the NEW BARRACKS (1799), six storeys on the cliff side")
gov = squared(OF[41299983]); g1, g2 = squared(OF[934778554]), squared(OF[934778553])
K.house("governor's house west", g1, 43.8, [3.5, 3.4, 3.2], [w1, w1, win(1, .9, 1.4, 3.4)], roof=("gable", 46), crow=True, stacks=2); K.house("governor's house", g2, 43.8, [3.5, 3.4, 3.2], [w1, w1, win(1, .9, 1.4, 3.4)], roof=("gable", 46), crow=True, stacks=2, doors=[((-75, -29.2), 1.4, 2.6, FLAT, None)], about="the GOVERNOR'S HOUSE (1742), crow-stepped")
osm("hospital", 934552941, 38.0, [3.8, 3.8, 3.6], [w1, w1, w1], foot=5, roof=("gable", 44), crow=True, stacks=2); osm("war museum", 934552937, 38.0, [3.6, 3.4], [w1, w1], foot=5, roof=("gable", 46), crow=True, stacks=2, about="the hospital's court (1897), now the National War Museum"); osm("hospital west range", 934552936, 38.0, [3.6, 3.4], [w1, w1], foot=5, roof=("gable", 36))
for k, i in enumerate((934593229, 934593230, 934593233, 934593232, 934593231)): osm(f"cart shed {k + 1}", i, 41.7, [3.4], [win(1.6, 1.0, 1.6, 3)], foot=2, roof=("gable", 32), about="the CART SHEDS (1746), five roofs side by side" if not k else None)
osm("gun house", 41299980, 41.6, [3.6, 3.4], [w1, w1], roof=("gable", 46), crow=True, stacks=1); osm("military prison", 41299988, 48.2, [3.0, 2.8], [win(.6, 1.6, .9, 2.4), win(.6, 1.4, .9, 2.4)], foot=5, roof=("gable", 34), about="the military prison (1842)"); osm("prison lodge", 304973502, 48.0, [3.2], [w1], foot=5, roof=("gable", 34))
osm("drill hall", 934778549, 50.0, [4.4], [win(1.2, 1.4, 2.2, 3.6)], foot=5, roof=("gable", 36)); K.house("regimental museum", [(-33.6, 17.1), (-26.4, 16.6), (-23.8, 28.6), (-31.8, 29.6)], 51.0, [4.4], [win(1.2, 1.4, 2.2, 3.6)], foot=7, roof=("gable", 36))
osm("main guard", 258095233, 40.6, [3.4], [w1], roof=("gable", 30)); osm("barrack stores", 41299984, 38.6, [3.2], [win(.9, 1, 1.3, 3.6)], foot=5, roof=("gable", 26)); K.house("fore well", squared(OF[305011964]), TOP, [3.0], [win(.7, 1, 1.2, 3)], foot=8, roof=("gable", 40), crow=True, doors=[((33, -13.5), 1.1, 2.1, FLAT, None)], about="the Fore Well's house")
osm("cistern house", 934778547, 50.4, [5.4], [win(.9, 2.2, 1.5, 3)], foot=9, roof=("gable", 40), crow=True)
K.raise_houses()
K.mass("cisterns", [(-45, -37), (-38.6, -41), (-32, -32), (-34, -20), (-32.5, -15), (-34.6, -7.6), (-43.5, -7), (-47, -13), (-45.5, -20), (-42.5, -33)], 42, TOP + 2.2, "the cisterns that Foog's Gate leads round", "rampart")
for s, a, b in ((0, (-33.6, -4.6), (-27, -1.9)),): K.wall("foog's gate wall", a, b, 1.1, 50, TOP + 3.4, [])
K.wall("foog's gate", (-37.4, -7.3), (-32.9, -4.0), 1.1, 52.2, TOP + 4.6, [dict(at=-.1, width=3.2, sill=0, springing=3.2, head=ROUND, glass=False, surround={"head": False})], "FOOG'S GATE, into the upper ward")
K.rampart("museum wall", [(-27, -2), (-27, 7), (-25.8, 15.5)], TOP, 46, UPPER, strip=1.5, t=.8)

# ------------------------------------------------------------------------------------------------ the Lang Stairs, guns, Mons Meg, the hall's roof
LS = [(-10.5, -60.6), (-6.2, -53.6), (.4, -42.9), (1.0, -36)]
for k, (at, n, run, rise, land) in enumerate(flights_along(LS, 41.55, TOP, 2.0, rise=.185, run_min=.25, landing=1.3)): K.add("lang stairs" + (f" {k + 1}" if k else ""), {"type": "flight", "steps": n, "run": run, "rise": rise, "width": 2.0, "landing": land, "at": [at]}, "THE LANG STAIRS, seventy steps, the first way up to the summit" if not k else None, "stairs")
gun = lambda nm, L: K.item(nm, "items/components/fortress-gun", *L)
def battery(L, y, back, every, skip=()):
    out = []
    for a, b in zip(L, L[1:]):
        n = int(math.dist(a, b) / every); e = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); nrm = (e[1], -e[0]); nrm = nrm if math.dist((a[0] + nrm[0] * 9, a[1] + nrm[1] * 9), (10, -5)) > math.dist(a, (10, -5)) else (-nrm[0], -nrm[1])
        for i in range(n): q = (i + .5) / n; out.append((a[0] + (b[0] - a[0]) * q - nrm[0] * back, a[1] + (b[1] - a[1]) * q - nrm[1] * back, y, math.atan2(-nrm[1], nrm[0])))
    return out
gun("argyle guns", battery([(-14, -74.9), (-48, -73.1)], 41.65, 3.0, 5.6)); gun("half moon guns", battery([(51, -6), (56, 0), (59, 8), (59, 13), (56, 20)], TOP + .05, 3.9, 5.5)); gun("forewall guns", battery([(9, -40), (33, -18.8)], TOP + .05, 3.0, 5.6))
K.add("mons meg's bed", Mesh().box(0, .3, 1.1, 3.0, .35, .62).box(-.65, -.6, .14, 1.2, 0, 1.2).box(.65, -.6, .14, 1.2, 0, 1.2).box(-.65, 1.3, .14, .9, 0, .9).box(.65, 1.3, .14, .9, 0, .9).part(at=[[-20.5, TOP + .05, -41.3, .15]]), None, "timber")
K.add("mons meg", Mesh().lathe([(.2, 0), (.27, .05), (.27, 1.15), (.38, 1.2), (.4, 4.0), (.43, 4.06), (.26, 4.08), (.25, 3.0), (.02, 2.95)], 16).part(at=[[0, 0, 0, 0]]), "MONS MEG (1449), hooped iron, 4 m long, half a metre in the bore", "iron")
m = D.parts["mons meg"]; m["verts"] = [c for i in range(0, len(m["verts"]), 3) for c in (m["verts"][i] + 0.0, r4(m["verts"][i + 2] + .95), r4(-m["verts"][i + 1] + 2.0))]; m["at"] = [[-20.5, TOP + .05, -41.3, .15]]      # (laid down, its mouth to the north)
H = K.sub(hx(.5, .5), K.line(gh[0], gh[1])[2]); Lh, Wh = math.dist(gh[0], gh[1]), math.dist(gh[1], gh[2]); eave = TOP + 8.1; M = Mesh(); beams = Mesh(); pit = math.tan(math.radians(42)); hw = Wh / 2 - .8
for i in range(8):
    x = -Lh / 2 + Lh * (i + .5) / 8
    for s in (-1, 1):
        for a, b, w in (((hw, -.1), (hw - 2.2, -.1), .3), ((hw, -1.9), (hw - 2.0, -.2), .24), ((hw - 2.1, -.1), (hw - 2.1, 2.1 * pit - .1), .26), ((hw - 2.1, .5), (.3, (hw - .4) * pit - 1.4), .22)):
            d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d); n = (-d[1] / l * w / 2, d[0] / l * w / 2); beams.rings([[(x + q * .14, a[1] - n[1], s * (a[0] - n[0])), (x + q * .14, a[1] + n[1], s * (a[0] + n[0])), (x + q * .14, b[1] + n[1], s * (b[0] + n[0])), (x + q * .14, b[1] - n[1], s * (b[0] - n[0]))] for q in (-1, 1)])
    beams.box(x, 0, .28, 2 * (hw - 2.1) - .1, (2.1) * pit - .3, 2.1 * pit)
c = H.m(0, 0); yw = H.line((0, 0), (1, 0))[2]; K.add("hall roof timbers", beams.part(at=[[r4(c[0]), eave, r4(c[1]), r4(yw)]]), "the hall's HAMMERBEAM ROOF", "timber")
it = lambda nm, p, *at: K.add(nm, {"type": "item", "item": p, "at": [[r4(H.m(x, z)[0]), TOP + .15, r4(H.m(x, z)[1]), r4(yw + w)] for x, z, w in at]})
it("hall tables", "items/furniture/refectory-table", (-6.5, 0, 0), (0, 2.2, 0), (6.5, 0, 0)); it("hall throne", "items/furniture/throne", (11.3, 0, -Q)); it("hall chests", "items/furniture/gothic-chest", (-11.4, 3, Q), (-11.4, -3, Q))
pan = Mesh(); [pan.box(s * 0 + x, s * (hw - .06), 2.9, .12, 0, 2.2) for s in (-1, 1) for x in (-10.3, -7.2, -4.1, 4.1, 7.2, 10.3)]; K.add("hall panelling", pan.part(at=[[r4(c[0]), TOP + .15, r4(c[1]), r4(yw)]]), None, "timber")
K.add("shrine casket", Mesh().box(0, 0, 2.4, 1.6, 0, .9).box(0, 0, 1.3, .7, .9, 1.7).part(at=[[r4(wm.m(0, -5.2)[0]), TOP + .15, r4(wm.m(0, -5.2)[1]), .13]]), "the casket with the Rolls of Honour, the bare rock breaking through the floor under it", "dressed")
cx = ((CH[0][0] + CH[2][0]) / 2, (CH[0][1] + CH[2][1]) / 2); ch = K.sub(cx, K.line(CH[0], CH[1])[2]); east = 1 if ch.m(1, 0)[0] > cx[0] else -1
ch.wall("chancel arch", (east * 1.5, -1.66), (east * 1.5, 1.66), .5, TOP + .1, TOP + 4.1, [dict(at=0, width=1.7, sill=0, springing=1.9, head=ROUND, glass=False, surround={"style": "romanesque"})], "its chancel arch, two rows of zigzag", "dressed"); ch.mass("chapel altar", [(east * 3.1, -.6), (east * 3.7, -.6), (east * 3.7, .6), (east * 3.1, .6)], TOP + .1, TOP + 1.0, role="dressed")

R = K.roles; A = ["#8b8273", "#776f61", "#9c9281", "#5f584d"]; B = ["#8a7f6c", "#7a705e", "#998e7b", "#655c4d"]; g = lambda r: R.get(r, [])
D.first(g("ground rock") + g("ground grass") + g("ground court") + g("ground esplanade"))
K.write(NAME, "Edinburgh Castle", era="1130-today", region="Scotland",
        about=("EDINBURGH CASTLE on its rock, the plug of a volcano with the town's ridge behind it as the ice left it: a fort since the Iron Age, a royal castle from about 1100, besieged more often than any other in Britain. One climbs Johnston Terrace to the esplanade, crosses the dry ditch to the gatehouse of 1888 and goes under the Portcullis Gate (1577), then either straight up the Lang Stairs or round by the road, past the Argyle Battery's guns, to Foog's Gate. "
               "On the summit stand St Margaret's Chapel (about 1130), Mons Meg before it, the Half Moon Battery (1588) over the town, and round Crown Square the Royal Palace, the Great Hall (1511) under its oak roof, the Queen Anne Building and the National War Memorial (1927). The chapel, the hall and the memorial can be entered. Courts' levels, windows and the walls' height over the rock are estimated, the rock 56 m high of its 80; left out: the vaults, the other houses' rooms, the esplanade's eastern half. "
               "Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/edinburgh.py, on massing.py)"),
        signature=["hill rock", "half moon battery", "royal palace", "st margaret's chapel", "argyle battery", "lang stairs"], railing={"type": "iron", "height": .95},
        finish_about="Edinburgh Castle: dark basalt, grey-brown sandstone and rubble, Scots slate.", stone={"color": B[0], "accent": B[1], "pat": "rubble"},
        rules=[{"parts": g("ground rock"), "pattern": "stone/rock face", "palette": ["#5c574f", "#4d4942", "#6c675c", "#3d3a35"], "scale": 2.4}, {"parts": g("ground grass"), "pattern": "materials/grass", "palette": "lawn", "scale": 3}, {"parts": g("ground court") + g("road"), "pattern": "floors/sampietrini", "palette": ["#7d776c", "#6f695f", "#8b8578", "#5d584f"], "scale": 1.6, "moss": False},
               {"parts": g("ground esplanade"), "pattern": "stone/sand", "palette": ["#77736b", "#6c6861", "#827e75", "#605d57"], "moss": False}, {"parts": g("paving"), "pattern": "floors/flagstones", "palette": ["#857f73", "#787267", "#938d80", "#67625a"], "moss": False}, {"parts": g("floor"), "surface": "floor", "pattern": "floors/flagstones", "palette": ["#9c9484", "#8d8576", "#aaa292", "#7b7467"]}, {"parts": g("stairs"), "pattern": "stone/ashlar", "palette": "sandstone-grey"},
               {"parts": g("roof"), "pattern": "roofs/slate", "palette": "slate"}, {"parts": g("lead"), "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": g("dark"), "color": "#2b2825", "accent": "#211f1d", "pat": "plain"}, {"parts": g("timber"), "pattern": "timber/boards", "palette": "oak"}, {"parts": g("iron"), "color": "#2f3133", "accent": "#222426", "pat": "plain"},
               {"parts": g("white"), "color": "#e8e6df", "pat": "plain"}, {"parts": g("flag"), "color": "#1f3f86", "accent": "#b3262e", "pat": "plain"}, {"parts": ["st margaret's chapel", "great hall", "war memorial", "shrine"], "side": "in", "surface": "wall", "pattern": "stone/ashlar fine", "palette": ["#c9bca2", "#b9ac92", "#d6cab2", "#a2967e"], "moss": False},
               {"parts": g("dressed"), "pattern": "stone/ashlar", "palette": ["#9a8b70", "#897b62", "#a99a7f", "#746850"]}, {"parts": g("rampart"), "pattern": "stone/rubble", "palette": A, "scale": 1.3, "moss": True}, {"pattern": "stone/rubble", "palette": B, "moss": True}])
