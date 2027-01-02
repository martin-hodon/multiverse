#!/usr/bin/env python3
"""THE DOMBERG AT ERFURT, the cathedral and St Severus's side by side on their hill over the square: assets/architecture/erfurt-cathedral.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/erfurt-cathedral.json): every outline, the eaves and ridges, the towers' stages, the buttresses, the retaining walls, the run of the steps. WELL KNOWN: 70 steps; three
towers in a row, the middle one 81.3 m (over the square: 68 m over the hill); the choir's fifteen windows of four lights, 18.6 m high and 2.6 m wide; its substructures, the Kavaten; the Triangel
with a portal in each free side (the apostles; the wise and the foolish virgins); St Severus's five aisles under one great roof. ESTIMATED: the hill's height (11.6 m, 70 risers of 16.5 cm), the nave's windows,
the vaults, all ornament. NOT BUILT: the canons' houses, the stairs up the hill's west and south, the obelisk farther out on the square.

THE FRAME: metres, x east, z south, y 0 = the square.   python3 code/tools/archgen/erfurt.py"""
import math
from functools import partial
import greatchurch as GC
from castlekit import PI, Q, ngon, pool, ptd
from church import FINISH
from greatchurch import splay
from geom import inside_pt
from kit import Doc, FLAT, ROUND, comp, r4
from massing import Mass, edges, fine, ground, line_dist, poly_dist, row, squared
from meshkit import Mesh
from osmplan import Site
from statuary import statue
from waters import flow

NAME = "erfurt-cathedral"; TOP = 11.6; STEPS = 70
OF = {f.id % 100000: f.outer for f in Site(NAME, origin=(50.97588, 11.02325)).find() if f.rings}
D = Doc(); K = Mass(D); hit = inside_pt; rect = lambda u0, u1, v0, v1: [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
SURR = {"surround": {"head": False}}

# ------------------------------------------------------------------------------------------------ the hill, its walls, the steps
EAST = [(-.4, -22.8), (8.9, -27.2), (14.7, -29.2), (27.7, -31.4), (30, -23.6), (36.4, -24.4), (40.4, -23.3), (43.9, -21), (46, -18.9), (47.5, -14.9), (48.6, -10.9), (48.9, -7.7), (47.5, -3.7), (46.6, -1.6), (52.6, 3.5), (58.9, 8.2), (52.3, 16.1), (42.9, 21.9), (28.3, 38.6), (22.9, 50.4)]
HILL = EAST + [(12.3, 55), (-26, 60), (-33, 57), (-34, 46), (-43, 37), (-54, 31), (-66, 27), (-72, 18), (-68, 8), (-77, 2), (-91, -18), (-86, -40), (-74, -46), (-50, -58), (-38, -60), (-22, -52), (-12, -40), (-5.9, -30.2)]
LEFT, RIGHT = [(17.8, -51.9), (10.1, -44.7), (-5.9, -30.2)], [(37.7, -37.8), (27.7, -31.4), (-.4, -22.8)]
SQUARE = [(17.8, -52), (37.7, -37.8), (50, -26), (88, -26), (88, -70), (34, -70)]


def along(L, t):
    d = [math.dist(a, b) for a, b in zip(L, L[1:])]; s = t * sum(d)
    for (a, b), l in zip(zip(L, L[1:]), d):
        if s <= l + 1e-6: return mix(a, b, s / l)
        s -= l
    return L[-1]


def stair_line(run=.34, rest=1.35):
    """(share of the way, height) at every edge of the seventy steps, a landing after each ten"""
    P, s = [(0, 0)], 0
    for k in range(STEPS):
        P += [(s, TOP * (k + 1) / STEPS)]; s += run + (rest if k % 10 == 9 and k < STEPS - 1 else 0); P += [(s, P[-1][1])]
    return [(a / s, y) for a, y in P]


LINE = stair_line(); STAIR = LEFT + RIGHT[::-1]
def stair_y(p):
    f = min(range(101), key=lambda i: math.dist(p, mix(along(LEFT, i / 100), along(RIGHT, i / 100), .5)) if i else 1e9) / 100
    return TOP * f


def hill(x, z):
    p = (x, z)
    if hit(p, STAIR): return max(0, stair_y(p) - 1.6)
    if line_dist(p, EAST) < 2.0: return 0.0                                  # (the wall and its paved strip stand over the step)
    if hit(p, HILL): return TOP
    if hit(p, SQUARE): return 0.0
    w = math.sin(x * .19 + z * .11) * .5; d = poly_dist(p, HILL); east = min(1, max(0, line_dist(p, EAST[:-1]) / 14)) if x > 20 else 1
    return max(0.0, (TOP - .1 - .62 * max(0, d - .6) + w * (2 < d < 16)) * east)


def kind(x, z, steep):
    p = (x, z)
    if hit(p, SQUARE): return "square"
    if hit(p, STAIR): return "square"
    if hit(p, HILL): return "court" if (x < -4 and z < 12 and poly_dist(p, N.lawn) > 0) or x > 0 and z < 12 else "grass"
    return "grass"


N = K.sub((-23.8, 10.1), math.radians(17.1)); N.lawn = [(-17, 27), (2, 22), (6, 35), (-15, 38)]                   # the nave's frame: x along the church to the east, z to its south
S = K.sub((-54.9, -26.0), math.radians(37.3)); T = K.sub((6.25, 0), math.radians(17.1)); C = K.sub((10.3, -1.05), math.radians(19.6))  # St Severus's; the towers'; the choir's
G = ground(K, "domberg", (-114, -82, 92, 81), 1.6, hill, kind, rocks=(), abouts={"grass": "THE DOMBERG, the hill both churches stand on", "court": "the paving between the churches, the Graden", "square": "the Domplatz at its foot"})
K.rampart("domberg wall", EAST, TOP, -1.0, HILL, t=1.4, strip=4.4, batter=.05, about="the walls that hold the hill where it was widened eastward for the new choir (1329)")
flat = [(along(LEFT, t), along(RIGHT, t), y) for t, y in LINE]
K.add("domstufen", Mesh().rings([[(f[s][0], f[2], f[s][1]) for f in flat] + [(flat[-1][s][0], -.6, flat[-1][s][1]), (flat[0][s][0], -.6, flat[0][s][1])] for s in (0, 1)], caps=False).part(walked=True), "THE DOMSTUFEN: seventy steps from the square, 24 m wide at the foot and narrowing to nine between the churches", "steps")
for nm, L, o in (("left", LEFT, -.5), ("right", RIGHT[:2], .5)):
    R = [[(x, yy, z) for x, yy, z in ((a[0], y - 3, a[1]), (a[0], y + .95, a[1]), (b[0], y + .95, b[1]), (b[0], y - 3, b[1]))] for a, b, y in ((along(L, t / 12), mix(along(L, t / 12), along(RIGHT if L is LEFT else LEFT, t / 12), -.03), TOP * (t / 12 if L is LEFT else t / 12 * .3)) for t in range(13))]
    K.add(f"domstufen cheek {nm}", Mesh().rings(R).part(), None, "rampart")
rails = []
for f in (.34, .67):
    q = [(*mix(a, b, f), y) for a, b, y in flat[1::2]]; ends = [q[i] for i in range(0, len(q), 10)] + [q[-1]]
    rails += [[a[0], a[2] + h, a[1], b[0], b[2] + h, b[1]] for a, b in zip(ends, ends[1:]) for h in (.9, .5)] + [[a[0], a[2] - .05, a[1], a[0], a[2] + .95, a[1]] for a in ends]
K.add("domstufen rails", {"type": "bars", "w": .06, "h": .06, "lines": [[r4(v) for v in l] for l in rails], "kind": "iron", "caps": False}, None, "iron")
KAV = [(30.6, -25.6), (36.6, -26.3), (41.2, -25.1), (45.2, -22.4), (47.8, -19.8), (49.4, -15.5), (50.6, -11.2), (50.9, -7.2)]
for i, (a, b) in enumerate(zip(KAV, KAV[1:])):
    w = math.dist(a, b) - 1.5; K.wall(f"kavate {i + 1}", a, b, 1.5, -.5, TOP - .9, [dict(at=0, width=r4(w), sill=0, springing=r4(6.4 - w * .2), head=ptd(.4), glass=False, **SURR)], "THE KAVATEN: the deep arches the choir stands on, where houses once stood under the church" if i == 0 else None, "rampart")
K.mass("kavaten back", [*KAV, (47.2, -7), (47.0, -11), (45.9, -14.9), (44.6, -18.2), (43, -20), (39.9, -22.2), (36.2, -23.2), (30.6, -22.6)], TOP - .95, TOP, None, "paving", flatRoof=True)

# ------------------------------------------------------------------------------------------------ what both churches are made of
buttress, helm, dormers, arcade = partial(GC.buttress, K, y=TOP), partial(GC.helm, K, yaw=math.radians(17.1)), partial(GC.dormers, K), partial(GC.arcade, K)
TR = lambda w, sill, h, us, n=4, **k: row(w, sill, h, ptd(.5), us=us, tracery=n, **SURR, **k)


# ------------------------------------------------------------------------------------------------ the cathedral
big = lambda us: [TR(4.3, 5.2, 14.2, us)]
N.house("nave", rect(-22, 22, -14.85, 14.85), TOP, [23.0], [None], hall=True, t=1.5, roof=("hip", 53.4), over=.5, foot=1.5, faces={0: [[*big([-16.6, -9.1, 17.2])] + [TR(4.3, 12.4, 7.0, [-1.5, 6.8])]], 2: [big([18.0, 10.0, -.4])], 3: [[TR(4.6, 6.0, 13.0, [0], 4), TR(2.8, 6.0, 11.0, [-9.8, 9.8], 3)]]},
        doors=[((8.6, -14.85), 3.0, 4.6, ptd(.5), "tower"), ((22, 0), 7.0, 15.0, ptd(.5), None), ((-22, 5.4), 1.8, 3.2, ptd(.5), "tower"), ((13.2, 14.85), 1.5, 2.8, ptd(.5), "tower")], about="THE NAVE (1455-65): a hall of three aisles all of one height, as broad as it is long, under one vast roof")
buttress(N, "nave buttresses", [(u, -14.85, 0, -1) for u in (-14.4, -5.9)] + [(u, 14.85, 0, 1) for u in (-12.8, -5.5, 2.5, 11.1)] + [(-22, v, -1, 0) for v in (-5.5, 5.0 + 3.6)] + [(-21.4, -14.3, -.7, -.7), (-21.4, 14.3, -.7, .7)], 19.5, pin=False)
dormers("nave dormers", N, TOP + 23.0, 14.85, 53.4, [-9, -3, 3, 9], [2.6]); dormers("nave upper dormers", N, TOP + 23.0, 14.85, 53.4, [-6, 0, 6], [8.0])
arcade(N, "nave", -20.5, 20.5, 5, [(-13.35, -5.2), (-5.2, 5.2), (5.2, 13.35)], TOP, 15.4, .8, "its net of ribs on eight-sided pillars")
T.house("transept", rect(-9.9, 4.05, -17.2, 15.4), TOP, [14.0], [None], hall=True, t=1.5, roof=("gable", 36, 1), foot=1.5, role="old stone", faces={1: [[TR(2.6, 6.2, 6.6, [-10.6], 3)]], 2: [[TR(3.2, 6.6, 6.2, [0], 3)]], 0: [[row(1.3, 7.0, 4.0, ROUND, us=[-3, 3], **SURR)]]},
        doors=[((-9.9, 0), 7.0, 11.4, ptd(.5), None), ((4.05, 0), 6.4, 11.4, ptd(.5), None)], about="what is left of the church of 1154: the transept, round-arched, under the towers")
V3 = [("north", -8.2), ("south", 8.3)]
for nm, v in V3:
    T.house(f"{nm} tower base", rect(-4.1, 4.1, v - 4.1, v + 4.1), TOP + 14.0, [10.0], [[row(1.0, 4.4, 3.6, ROUND, us=[-1.7, 1.7], **SURR)]], foot=2.0, t=1.2, roof=("flat",), role="old stone", about="the two outer towers' square feet (1201, 1237)" if v < 0 else None)
    T.house(f"{nm} tower", ngon((0, v), 4.35, 8), TOP + 24.0, [10.0, 9.0], [[TR(1.35, 2.0, 6.4, [0], 2)], [TR(1.35, 1.4, 6.0, [0], 2)]], foot=.3, t=.9, roof=("flat",), about="their eight-sided storeys, tall windows in every side" if v < 0 else None)
T.house("middle tower base", rect(-4.6, 4.6, -4.2, 4.2), TOP + 14.0, [14.0], [[row(1.1, 8.0, 4.0, ROUND, us=[-1.6, 1.6], **SURR)]], foot=2.0, t=1.2, roof=("flat",), role="old stone")
T.house("middle tower", ngon((0, 0), 4.9, 8), TOP + 28.0, [11.0, 11.0], [[TR(1.6, 2.2, 7.6, [0], 2)], [TR(1.6, 1.6, 8.0, [0], 2)]], foot=.3, t=1.0, roof=("flat",), about="THE MIDDLE TOWER (before 1307, its top after the fire of 1717 and of 1854), where the Gloriosa hangs, a bell of eleven tons cast in 1497")
nc, mc, sc = (T.up((0, v)) for v in (-8.2, 0, 8.3))
for nm, c, r, y in (("north", nc, 4.35, 43.0), ("south", sc, 4.35, 43.0), ("middle", mc, 4.9, 50.0)):
    K.add(f"{nm} tower parapet", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(r + .5)}, "thickness": .4, "height": 1.3, "openings": [], "at": [[r4(c[0]), r4(TOP + y - .1), r4(c[1]), r4(math.radians(17.1))]]}, None, "dressed")
    K.add(f"{nm} tower gables", Mesh().rings([[(-.9, 0, a), (.9, 0, a), (0, 2.9, a)] for a in (-.25, .25)]).part(at=[[r4(c[0] + math.sin(w) * (r * .9)), r4(TOP + y + 1.0), r4(c[1] + math.cos(w) * (r * .9)), r4(w)] for w in (math.radians(17.1) + k * PI / 4 for k in range(8))]), None, "dressed")
    K.add(f"{nm} tower pinnacles", comp("components/pinnacle", {"w": .5, "h": 1.5, "s": 2.4}, [[r4(c[0] + math.sin(w) * (r + .25)), r4(TOP + y + 1.1), r4(c[1] + math.cos(w) * (r + .25)), r4(w)] for w in (math.radians(17.1) + (k + .5) * PI / 4 for k in range(8))]), None, "dressed")
helm("tower helms", [nc, sc], 3.75, TOP + 43.2, TOP + 59.0, "the helms, sheathed in copper")
helm("middle helm", mc, 4.2, TOP + 50.2, TOP + 68.0 + 1.6, "the middle helm, 81 m over the square")
CH = [(0, 8.3), (28.94, 8.3), (33.8, 3.44), (33.8, -3.44), (28.94, -8.3), (0, -8.3)]; light = lambda us: [TR(2.6, 6.3, 18.6, us, 4)]; bay = 28.94 / 6; side = [(k - 2.5) * bay for k in range(6)]
C.house("choir", CH, TOP, [30.0], [None], hall=True, t=1.4, roof=("hip", 57.4, [5]), over=.3, foot=1.5, faces={0: [light(side)], 1: [light([0])], 2: [light([0])], 3: [light([0])], 4: [light(side)]}, doors=[((0, 0), 6.4, 11.4, ptd(.5), None)], about="THE HIGH CHOIR (1349-70): hardly any wall, fifteen windows of four lights, 18.6 m high, thirteen of them with their glass of 1370 to 1420")
BU = [(k * bay, s * 8.3, 0, s) for k in range(1, 6) for s in (-1, 1)] + [(28.94, s * 8.3, .38, s * .92) for s in (-1, 1)] + [(33.8, s * 3.44, .92, s * .38) for s in (-1, 1)]
buttress(C, "choir buttresses", BU, 27.0, w=1.5, d=2.5, about="its buttresses, saints before them under canopies")
P = [C.up(p) for p in CH]; K.battlement("choir balustrade", [P[5], P[4], P[3], P[2], P[1], P[0]], TOP + 30.0, t=.35, breast=1.1, h=0, closed=False, about="the pierced parapet on the wall's top (19th century)")
for i, (u, v, du, dv) in enumerate(BU[2:]):
    q, f = C.up((u + du * 2.75, v + dv * 2.75)), C.up((u + du * 9, v + dv * 9)); q = K.m(*q); a = -math.atan2(f[1] - q[1], f[0] - q[0]); y = TOP + 9.0
    K.add(f"choir saint {i + 1}", statue((q[0], y, q[1]), kind="woman" if i % 4 == 1 else "man", style="gothic", stone="limestone", scale=1.35, face=r4(a), seed=60 + i)); K.add(f"choir saint {i + 1} bracket", Mesh().lathe([(.1, -1.0), (.5, -.25), (.5, 0)], 6).lathe([(.55, 2.9), (.55, 3.2), (.05, 5.2)], 6).part(at=[[r4(q[0]), y, r4(q[1]), 0]]), None, "dressed")
c = C.m(10.5, 0); K.add("choir turret", Mesh().lathe([(.9, 0), (.9, 3.4), (1.15, 3.5), (.55, 5.6), (.06, 10.5)], 8).part(at=[[r4(c[0]), r4(TOP + 42.2), r4(c[1]), 0]]), "the little bell turret on the choir's ridge", "copper")
arcade(C, "choir", 1.4, 25.4, 5, [(-6.9, 6.9)], TOP, 20.4); d = C.m(25.5, 0); K.add("choir apse vault", {"type": "dome", "sides": 8, "radius": 7.5, "thickness": .4, "head": ROUND, "at": [[r4(d[0]), r4(TOP + 20.4), r4(d[1]), r4(math.radians(19.6) + PI / 8)]]}, None, "vault")

# the Triangel: a three-cornered porch before the north door
TRI = [(-20.1, -6.9), (-6.6, -11.0), (-5.0, -15.2), (-16.6, -21.6), (-20.6, -11.0)]
K.house("triangel", TRI, TOP, [12.0, 9.5], [None, [row(1.3, 2.4, 5.4, ptd(.5), 3.6, 1.6, tracery=2, **SURR)]], hall=True, t=1.1, roof=("flat",), foot=1.5, blind=(0, 1), doors=[((-10.8, -18.4), 3.4, 6.4, ptd(.6), "tower"), ((-18.6, -16.3), 3.4, 6.4, ptd(.6), "tower"), ((-13.4, -8.95), 3.2, 5.0, ptd(.5), None)],
        about="THE TRIANGEL (about 1330): a porch on three corners, so that both who come up the steps and who come from St Severus's find a portal before them")
tc = (-13.55, -13.5); helm("triangel helm", tc, 3.9, TOP + 22.0, TOP + 38.0, "its eight-sided helm", skirt=(5.2, TOP + 21.5))
buttress(K, "triangel buttresses", [(-16.9, -21.6, -.35, -.94), (-5.2, -15.3, .88, -.3)], 19.0, w=1.3, d=1.5)
for side_, a, b, who in (("steps", (-5.0, -15.2), (-16.6, -21.6), "THE TWELVE APOSTLES in the jambs of the north-east portal"), ("severi", (-16.6, -21.6), (-20.6, -11.0), "THE WISE AND THE FOOLISH VIRGINS in the jambs of the north-west portal, the Church and the Synagogue beside them")):
    c0 = (-10.8, -18.4) if side_ == "steps" else (-18.6, -16.3); e = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); n = (-e[1], e[0]); n = n if (c0[0] + n[0] - tc[0]) ** 2 + (c0[1] + n[1] - tc[1]) ** 2 > (c0[0] - tc[0]) ** 2 + (c0[1] - tc[1]) ** 2 else (-n[0], -n[1]); M = Mesh(); yaw = math.atan2(n[0], n[1])
    splay(M, 1.95, 4.3)                                                      # the splayed jambs, order by order, and their arches
    M.rings([[(-3.6, 8.2, d_), (3.6, 8.2, d_), (0, 13.4, d_)] for d_ in (.0, .35)]); K.add(f"triangel portal {side_}", M.part(at=[[r4(c0[0]), TOP, r4(c0[1]), r4(yaw)]]), who, "dressed")
    for k in range(6):
        sg = -1 if k < 3 else 1; i = k % 3; lx, lz = sg * (2.5 + .42 * i), .5 + .42 * i + .25; X, Z_ = c0[0] + lx * math.cos(yaw) + lz * math.sin(yaw), c0[1] - lx * math.sin(yaw) + lz * math.cos(yaw)
        K.add(f"triangel {side_} figure {k + 1}", statue((X, TOP + 1.9, Z_), kind="man" if side_ == "steps" else "woman", style="gothic", stone="limestone", scale=.95, face=r4(yaw - Q), seed=90 + k + (10 if side_ == "severi" else 0)))

# inside: the altar, the stalls, the font
yw = math.radians(19.6); west = math.atan2(-math.cos(yw), math.sin(yw)); pl = lambda F, u, v, w=0.0: [r4(F.m(u, v)[0]), r4(TOP + .05), r4(F.m(u, v)[1]), r4(west + w)]
K.add("high altar", comp("furniture/winged-altar", {}, [pl(C, 27.0, 0)], _about="the high altar")); K.add("choir stalls", comp("furniture/choir-stall", {}, [pl(C, 7.0 + .72 * k, s * 5.9, s * Q) for k in range(14) for s in (-1, 1)], _about="the stalls of about 1360"))
K.add("pulpit", comp("furniture/pulpit", {}, [pl(N, 11.5, -4.2)])); K.add("font", comp("furniture/font", {}, [pl(N, -15, 0)])); K.item("pews", "items/furniture/bench", *[(*N.up((-10 + 1.25 * k, v)), TOP + .05, math.radians(17.1) + Q) for k in range(14) for v in (-3.0, -1.1, 1.1, 3.0)])

# ------------------------------------------------------------------------------------------------ the cloister
red = dict(roof=("gable", 48)); cw = lambda sill, h, e=3.4, w=1.4, n=2: row(w, sill, h, ptd(.5), e, tracery=n, **SURR); two = [cw(.9, 3.9, w=2.2, n=3), row(.9, 1.2, 1.8, FLAT, 3.4, **SURR)]
K.house("cloister east", [(1.2, 18.1), (11.7, 14.9), (17.1, 34.4), (6.2, 35.9)], TOP, [6.0, 5.0], two, about="THE CLOISTER's east range, the two-aisled hall of St Cunigunde (about 1235)", **red); K.house("cloister west", [(-32.6, 29.2), (-19.3, 27.0), (-14.6, 53.8), (-27.9, 56.1)], TOP, [6.0, 5.0], two, **red); K.house("cloister south", [(-17.0, 40.0), (9.3, 35.3), (11.8, 49.1), (-14.6, 53.8)], TOP, [6.0, 5.0], two, **red)
K.house("st kilian's chapel", [(12.3, 17.4), (19.6, 15.3), (23.0, 19.0), (21.6, 23.4), (14.5, 25.5)], TOP, [11.0], [[row(1.6, 3.0, 6.4, ptd(.5), 3.6, 1.0, tracery=2, **SURR)]], roof=("hip", 50), about="St Kilian's chapel, its end to the east")
K.house("cathedral school", squared(OF[40083]), TOP, [4.0, 4.0], [row(1.0, 1.2, 1.8, FLAT, 2.8, **SURR)] * 2, role="plaster", **red)
buttress(K, "cloister buttresses", [(*mix((-27.6, 57.0), (11.0, 50.2), t), .18, .98) for t in (.12, .3, .48, .66, .84)] + [(*mix((-32.4, 31), (-28.2, 54.5), t), -.985, .17) for t in (.1, .38, .66, .94)], 8.0, w=1.1, d=1.5, pin=False)
K.mass("cloister well", ngon((-6, 30), .95, 10), TOP, TOP + .95, "the well in the cloister's garden")

# ------------------------------------------------------------------------------------------------ St Severus's
sv = lambda us, w=3.2: [TR(w, 4.6, 12.4, us, 4)]
S.house("severi", rect(-22.45, 22.45, -14.45, 14.45), TOP, [20.0], [None], hall=True, t=1.4, roof=("hip", 46), over=.4, foot=1.5, role="severi stone", faces={0: [[TR(3.2, 9.0, 8.6, [-18.0, -10.0, -2.0], 4), *sv([7.0])]], 2: [sv([19.0, 3.2, -10.6, -18.0])], 3: [[TR(3.6, 6.5, 10.5, [0]), TR(2.4, 5.0, 8.0, [-9, 9], 3)]]},
        doors=[((14.5, 14.45), 2.6, 4.6, ptd(.5), "tower"), ((22.45, 0), 7.0, 12.0, ptd(.5), None)], about="ST SEVERUS'S (about 1278-1400): five aisles of one height under a single hipped roof of 1473, one of the largest of its time")
dormers("severi dormers", S, TOP + 20.0, 14.45, 46, [-9, -3, 3, 9], [2.4], "roof"); dormers("severi upper dormers", S, TOP + 20.0, 14.45, 46, [-6, 0, 6], [6.6], "roof")
arcade(S, "severi", -21, 21, 5, [(-13.05, -8.2), (-8.2, -3.4), (-3.4, 3.4), (3.4, 8.2), (8.2, 13.05)], TOP, 13.7, .55)
S.house("severi choir", [(22.45, 6.6), (30.0, 6.6), (34.2, 2.8), (34.2, -2.8), (30.0, -6.6), (22.45, -6.6)], TOP, [21.0], [[TR(1.9, 6.0, 12.2, None, 3)]], hall=True, t=1.1, roof=("hip", 52), foot=1.5, role="severi stone", blind=(5,), doors=[((22.45, 0), 7.0, 12.0, ptd(.5), None)], faces={k: [[TR(1.9, 6.0, 12.2, [1.6 if k == 0 else -1.6 if k == 4 else 0], 3)]] for k in range(5)})
for nm, v, h in (("north", -7.2, 30.0), ("middle", 0, 36.0), ("south", 7.2, 30.0)):
    lo = 0 if v else 20.0
    S.house(f"severi {nm} tower", rect(22.45 - .2, 29.4, v - 3.45, v + 3.45) if v else rect(22.45, 29.3, -3.4, 3.4), TOP + lo, [20.0, h - 20.0] if v else [h - 20.0], [[row(.9, 9.0, 3.2, ptd(.5), us=[0], **SURR)], [TR(1.5, 3.0, 5.4, [-1.4, 1.4], 2)]] if v else [[TR(1.5, 5.0, 8.0, [-1.4, 1.4], 2)]], foot=1.5 if v else 1.0, t=1.0, roof=("flat",), role="severi stone", about="THE THREE TOWERS over the choir, close together, their needle helms kinked out of a broad foot (1494-95)" if v < 0 else None)
SQ = [(3.75 * a, 3.75 * b) for a, b in ((1, .41), (.999, 1), (.41, 1), (-.41, 1), (-1, .999), (-1, .41), (-1, -.41), (-.999, -1), (-.41, -1), (.41, -1), (1, -.999), (1, -.41))]; OC = [(3.75 * math.cos(t), 3.75 * math.sin(t)) for t in (math.radians(w) for w in (22.5, 45, 67.5, 112.5, 135, 157.5, 202.5, 225, 247.5, 292.5, 315, 337.5))]
for nm, v, h in (("north", -7.2, 30.0), ("middle", 0, 36.0), ("south", 7.2, 30.0)):
    c = S.up((25.9, v)); K.add(f"severi {nm} helm", Mesh().rings([[(x * r, TOP + h + y, z * r) for x, z in q] for r, y, q in ((1, -.15, SQ), (1, .1, SQ), (.8, 1.7, SQ), (.52, 3.2, OC), (.44, 5.0, OC), (.012, 20.0, OC))]).part(at=[[r4(c[0]), 0, r4(c[1]), r4(math.radians(37.3))]]), None, "copper")
    K.add(f"severi {nm} finial", Mesh().lathe([(.05, -.6), (.06, .4), (.26, .6), (.26, .85), (.05, 1.05), (.03, 2.2), (0, 2.25)], 8).part(at=[[r4(c[0]), r4(TOP + h + 20), r4(c[1]), 0]]), None, "gilt")
for nm, i, h, k in (("lady chapel", 60967, [6.6, 6.4], None), ("north porch", 60964, [13.0], None)): K.house(f"severi {nm}", squared(OF[i]), TOP, h, [[row(1.6, 2.0, 3.8, ptd(.5), 3.8, tracery=2, **SURR)]] * len(h), roof=("gable", 46), role="severi stone", ends=True)
S.house("severi blasius chapel", rect(-22, 2, 14.45, 20.0), TOP, [7.6], [[TR(2.2, 2.0, 4.6, [-7.5, 0, 7.5], 3)]], roof=("flat", {"breast": .9, "h": 0}), role="severi stone", about="St Blaise's chapel along the south side"); S.house("severi west range", rect(-29.0, -22.45, -9, 12), TOP, [7.6], [[row(1.2, 2.2, 3.4, ptd(.5), 4.0, tracery=2, **SURR)]], roof=("flat", {"breast": .9, "h": 0}), role="severi stone")
buttress(S, "severi buttresses", [(u, 14.45, 0, 1) for u in (5.9 + 1, 21.6)] + [(u, -14.45, 0, -1) for u in (-9.5, 1.8, 10.5, 21.6)] + [(-22.0, -14.1, -.7, -.7), (-22, 14.1, -.7, .7)], 17.0, w=1.4, d=1.9, pin=False, role="severi stone"); buttress(S, "severi choir buttresses", [(30.0, s * 6.6, .4, s * .9) for s in (-1, 1)] + [(34.2, s * 2.8, .9, s * .4) for s in (-1, 1)], 17.5, w=1.1, d=1.5, pin=False, role="severi stone")

# ------------------------------------------------------------------------------------------------ the square: Minerva's fountain
mx, mz = 74.6, -42.5; ring = lambda r, k=8: [(r * math.cos(PI / 8 + t * 2 * PI / k), r * math.sin(PI / 8 + t * 2 * PI / k)) for t in range(k)]
K.add("minerva fountain basin", {"type": "enclosure", "plan": {"sides": 8, "radius": 3.6}, "thickness": .4, "height": 1.0, "openings": [], "at": [[mx, 0, mz, 0]]}, "MINERVA'S FOUNTAIN on the square (1784)", "dressed"); K.add("minerva fountain step", {"type": "prism", "plan": {"sides": 8, "radius": 4.5}, "height": .18, "at": [[mx, 0, mz, 0]]}, None, "dressed")
K.add("minerva fountain column", Mesh().box(0, 0, 1.5, 1.5, .1, 1.5).box(0, 0, 1.15, 1.15, 1.5, 3.3).box(0, 0, 1.45, 1.45, 3.3, 3.6).part(at=[[mx, 0, mz, 0]]), None, "dressed"); K.add("minerva", statue((mx, 3.6, mz), kind="woman", style="roman", stone="limestone", scale=1.25, face=r4(PI), seed=7, hold={"R": "spear"}))
K.add("minerva fountain water", flow([(mx, .78, mz)], kind="pool", r=3.1)); K.add("minerva fountain jets", flow([(mx + .8 * a, 1.25, mz + .8 * b, w) for a, b, w in ((1, 0, Q), (-1, 0, -Q), (0, 1, 0), (0, -1, PI))], kind="jet", h=.1, r=1.3))

standing = list(D.build); K.raise_houses(); built = [n for n in D.build if n not in set(standing)]
g = lambda r: K.roles.get(r, []); COP = ["#6f7f74", "#5f6f65", "#7f8f83", "#4f5c54"]; ST = ["#c6b797", "#b7a785", "#d3c6a8", "#9c8d6d"]; OLD = ["#b3a382", "#a39372", "#c0b191", "#8a7b5e"]; SEV = ["#bfae8c", "#af9e7c", "#ccbd9e", "#948464"]; IN = ["#e4dccb", "#d9d0bd", "#ede7d9", "#c6bca7"]
copper = [n for n in ("nave roof", "transept roof") if n in D.parts] + g("copper"); slate = ["choir roof", "severi choir roof"]
D.first(g("ground grass") + g("ground court") + g("ground square") + g("rampart") + built)
K.write(NAME, "Erfurt Cathedral and St Severus's", era="1154-today", region="Thuringia",
        about=("ERFURT'S DOMBERG: the cathedral of St Mary and the church of St Severus side by side on their hill, and seventy steps down to the square between them. Here Martin Luther was ordained priest in 1507. The cathedral has its square tower feet from the church of 1154, a choir of 1349-70 that is hardly more than glass, standing on deep arches, the Kavaten, because the hill was too small for it; "
               "a three-cornered porch of about 1330, the Triangel; a hall nave of 1455-65; in the middle tower (81 m over the square) the Gloriosa of 1497. St Severus's has five aisles under one roof and three needle spires. MEASURED: outlines, eaves, ridges and stages from the survey; the choir's windows 18.6 by 2.6 m. ESTIMATED: the hill's height, the nave's windows, the vaults, all ornament. "
               "NOT BUILT: the canons' houses, the stairs on the hill's west and south. Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/erfurt.py, on massing.py)"),
        signature=["domstufen", "choir", "tower helms", "middle helm", "triangel", "severi", "kavate 1"], railing={"type": "stone", "height": .95},
        finish_about="Erfurt's Domberg: Seeberg sandstone, darker and older under the towers, weathered copper, slate over the choirs, red tiles over St Severus's and the cloister.", stone={"color": ST[0], "accent": ST[1], "pat": "ashlar"},
        rules=[*FINISH, {"parts": g("ground grass"), "pattern": "materials/grass", "palette": "lawn", "scale": 3}, {"parts": g("ground court") + g("paving"), "pattern": "floors/sampietrini", "palette": ["#9a9182", "#8b8273", "#a89f90", "#786f61"], "scale": 1.6, "moss": False}, {"parts": g("ground square"), "pattern": "floors/sampietrini", "palette": ["#8d877c", "#7e786d", "#9b958a", "#6c665c"], "scale": 1.8, "moss": False},
               {"parts": g("steps"), "pattern": "stone/ashlar fine", "palette": ["#b9ae98", "#aaa089", "#c6bca7", "#958b75"], "moss": False}, {"parts": g("rampart"), "pattern": "stone/rubble", "palette": ["#a99c81", "#9a8d72", "#b7ab91", "#83775e"], "scale": 1.3, "moss": True},
               {"parts": copper, "pattern": "roofs/sheet metal", "palette": COP}, {"parts": slate, "pattern": "roofs/slate", "palette": "slate"}, {"parts": g("roof"), "pattern": "roofs/beaver tail", "palette": "tile-red"}, {"parts": g("lead"), "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": g("gilt"), "color": "#c9a13c", "accent": "#8f6f22", "pat": "metal"},
               {"parts": ["kind:glass"], "opening": "head", "map": "opening", "pattern": "glass/tracery diaper", "palette": "chartres"}, *[{"parts": ["kind:glass"], "opening": "tall", "nth": [4, i], "map": "opening", "turn": 90, "pattern": f"glass/{p}", "palette": "chartres"} for i, p in enumerate(("saint peter", "medallion stack", "saint bishop", "saint king"))], {"parts": ["kind:glass"], "pattern": "painted/stained glass", "palette": "stained"},
               {"parts": g("dark"), "color": "#2b2825", "accent": "#211f1d", "pat": "plain"}, {"parts": g("timber"), "pattern": "timber/boards", "palette": "oak"}, {"parts": g("iron"), "color": "#2f3133", "accent": "#222426", "pat": "plain"}, {"parts": g("plaster"), "surface": "wall", "side": "out", "pattern": "stone/plaster", "palette": ["#e2d6b8", "#d7caaa", "#ebe1c8", "#c8ba98"]},
               {"parts": g("vault"), "pattern": "stone/plaster", "palette": IN}, {"parts": g("ribs") + g("inside"), "pattern": "stone/ashlar fine", "palette": ST}, {"parts": g("floor"), "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"}, {"side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": IN},
               {"parts": g("dressed"), "pattern": "stone/ashlar fine", "palette": ["#d2c5a6", "#c4b696", "#ddd2b7", "#aa9c7b"]}, {"parts": g("old stone"), "pattern": "stone/ashlar", "palette": OLD}, {"parts": g("severi stone"), "pattern": "stone/ashlar", "palette": SEV}, {"pattern": "stone/ashlar", "palette": ST}])
