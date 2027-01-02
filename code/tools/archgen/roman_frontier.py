#!/usr/bin/env python3
"""THE ROMAN FRONTIERS, a stretch of each: assets/architecture/{limes,hadrians-wall}.json.

limes           upper Germany about 200, 96 m of it. MEASURED (excavated): a palisade of halved oak trunks up to 3 m high, behind it a V ditch some 2 m deep and 7 wide, a bank of the earth from it, the
                patrol way, and every 300 to 800 m a stone tower 6 m square, entered by a ladder to its first floor. ESTIMATED: the tower's height, 10 m, its gallery and its roof (after Trajan's Column).
hadrians-wall   northern Britain about 130, 120 m of it with a MILECASTLE. MEASURED: the wall ten Roman feet thick (3 m), a berm of 6 m, the ditch 8.5 m wide and 2.7 deep; the milecastle 15.2 by
                17.6 m inside, its south corners round, a gate in each end, two small barracks, an oven, a stair in the north-east corner up to the walk. ESTIMATED: the walk at 4.4 m, the breastwork
                (whether the wall had a walk at all is argued), the tower over the north gate, the roofs. LEFT OUT: the turrets, which stood a third of a mile apart, and the vallum to the south.

x east, z south (the enemy to the north, -z), metres.
    python3 code/tools/archgen/roman_frontier.py [limes | hadrians-wall]
"""
import math, random, sys
from ancient import Blockwork, PI, Place, Q
from kit import Doc, op, r4
from meshkit import Mesh
from monument import heightfield, lines
from roman_fort import SEMI, along, merlons, roman_rules


def limes():
    K = Place(Doc()); RND = random.Random(200); X = 48.0; Z0, Z1 = -24.0, 24.0
    prof = [(-24, .04), (-13, .04), (-11.4, .04), (-8.0, -2.1), (-7.6, -2.1), (-4.4, .1), (-3.6, .15), (-1.2, 1.85), (.6, 1.9), (3.6, .1), (4.4, .04), (24, .04)]
    def land(x, z):
        for (a, p), (b, q) in zip(prof, prof[1:]):
            if a <= z <= b: return p + (q - p) * (z - a) / (b - a)
    zs = sorted({r4(a) for a, _ in prof} | {-18.0, 8.0, 14.0, 19.0}); K.add("land", heightfield(lines(-X, X, 6), zs, lambda x, z: land(x, z) + (.18 * math.sin(.31 * x + z) if -3 < z < 1 else 0)), "THE DITCH and the bank thrown up from it", "grass")
    K.ground("patrol way", (-X, 5.0, X, 7.4), "the patrol way along the line, from tower to tower", "gravel", top=.1)
    # the palisade
    M = [Mesh().rings([[(r * math.cos(PI * i / 4), y, -r * math.sin(PI * i / 4)) for i in range(5)] for r, y in ((.17, -.8), (.165, h), (.02, h + .25))]) for h in (2.7, 2.85, 2.55)]
    n = int(2 * X / .345)
    for k in range(3): K.mesh("palisade" if not k else f"palisade {k + 1}", M[k], [(-X + .2 + .345 * i, 0, -15, RND.uniform(-.06, .06)) for i in range(n) if i % 3 == k], "THE PALISADE of halved oak trunks, their round side to the enemy" if not k else None, "posts")
    K.blocks("palisade rails", 2 * X / 8, .12, .2, [(-X + 2 * X / 8 * (i + .5), y, -14.94) for i in range(8) for y in (.9, 2.1)], role="oak")
    # the tower
    TZ = 14.0; T = K.turned(0, TZ, 0); S = Blockwork(); F1, F2, H = 3.2, 6.2, 8.9
    S.add(-3, 3, -3, 3, -.8, H)
    for a, b in ((.1, F1 - .25), (F1, F2 - .25), (F2, H + 1)): S.cut(-2.2, 2.2, -2.2, 2.2, a, b)
    S.cut(-.5, .5, 2, 4, F1, F1 + 2.05); S.cut(-2.2, -.95, -1.1, 1.2, F1 - .3, F1 + .01); S.cut(.95, 2.2, -1.08, 1.1, F2 - .3, F2 + .01)
    for s in (-1, 1): S.cut(-.5, .5, s * 2 if s > 0 else -4, 4 if s > 0 else -2, F2, F2 + 2.0); S.cut(*sorted((s * 2, s * 4)), -.45, .45, F2 + .9, F2 + 1.9); S.cut(*sorted((s * 2, s * 4)), -.15, .15, F1 + 1, F1 + 1.9)
    S.cut(-.15, .15, -4, -2, F1 + 1, F1 + 1.9)
    K.add("watchtower", S.part(walked=True, at=[K.at(0, 0, TZ)]), "THE WATCHTOWER, stone plastered white with red lines for joints, four or five men to each", "plaster")
    T.blocks("painted joints", 6.04, .05, .12, [(k * v * 3, F1 - .5 - .01 * k, (1 - k) * v * 3, Q * k) for k in (0, 1) for v in (-1, 1)], role="red")
    T.ladder("lower ladder", (-1.6, -1.85), (-1.6, 9), .1, F1, w=.85); T.ladder("upper ladder", (1.6, 1.75), (1.6, -9), F1, F2, w=.85)
    T.ladder("outer ladder", (-4.0, 3.55), (9, 3.55), .06, F1, w=.9); T.blocks("ladder landing", 1.94, 1.15, .15, [(-.03, F1 - .15, 3.57)], "the ladder to the door on the first floor", "oak", walked=True); T.blocks("landing posts", .16, .16, F1 - .15, [(s * .8, 0, 4.0) for s in (-1, 1)], role="oak")
    gw = 4.3; T.floor("gallery", (-gw, -gw, gw, gw), F2, .16, [(-2.98, -2.98, 2.98, 2.98)], "oak", "THE GALLERY, from which torches and horns passed the alarm from tower to tower")
    J = [-2.8, -1.4, 0, 1.4, 2.8]; T.blocks("gallery joists", .18, 1.5, .2, [(u, F2 - .36, s * 3.6) for u in J for s in (-1, 1)] + [(s * 3.6, F2 - .36, u, Q) for u in J for s in (-1, 1)], role="oak")
    st = Mesh().rings([[(x, F2 - .36 - 1.25 + y, z) for x in (-.07, .07) for z, y in (((0, 0), (0, .2)) if x < 0 else ((0, .2), (0, 0)))], [(x, F2 - .36 + y, z) for x in (-.07, .07) for z, y in (((1.15, -.1), (1.15, 0)) if x < 0 else ((1.15, 0), (1.15, -.1)))]])
    T.mesh("gallery struts", st, [(u, 0, 2.95) for u in J[::4]] + [(u, 0, -2.95, PI) for u in J[::4]] + [(2.95, 0, u, Q) for u in J[::4]] + [(-2.95, 0, u, -Q) for u in J[::4]], role="oak")
    P = [(a, b) for a in (-4.2, -2.1, 0, 2.1, 4.2) for b in (-4.2, 4.2)] + [(b, a) for a in (-2.1, 0, 2.1) for b in (-4.2, 4.2)]
    T.blocks("gallery posts", .12, .12, 1.05, [(a, F2, b) for a, b in P], role="oak"); T.blocks("gallery rails", 8.5, .1, .1, [(0, F2 + y, s * 4.2) for s in (-1, 1) for y in (.5, 1.0)] + [(s * 4.2, F2 + y, 0, Q) for s in (-1, 1) for y in (.49, .99)], role="oak")
    T.gable("tower roof", (-3, 0), (3, 0), 6.0, H, 34, "a tent of shingles", "shingle", over=.9, form="hip"); T.room("tower room", (-2.2, -2.2, 2.2, 2.2), .1, H - .2)
    T.blocks("beds", .8, 1.9, .4, [(-.35, .1, -1.2), (.55, .1, -1.2)], role="oak"); K.thing("amphorae", "items/tools/transport-amphora", (1.8, .1, TZ + 1.8), (1.3, .1, TZ + 1.9)); K.thing("sacks", "items/tools/sack-standing", (1.75, .1, TZ - 1.8), (-.9, F1, TZ - 1.8))
    K.blocks("gallery torch", .07, .9, .07, [(0, F2 + 1.05, TZ - 4.5)], role="oak"); K.fire("torch", (0, F2 + 1.1, TZ - 5.0), r=.1, h=.3)
    K.blocks("beacon", 3.0, .26, .26, [(13 + (0 if k % 2 else -1.1 + .73 * i), .06 + .26 * k, 13.5 + (-1.1 + .73 * i if k % 2 else 0), 0 if k % 2 else Q) for k in range(7) for i in range(4)], "the BEACON, logs stacked crosswise, ready to be lit", "logs")
    K.mesh("hay", Mesh().lathe([(1.3, 0), (1.55, .8), (1.3, 1.9), (.5, 2.9), (.08, 3.1)], 14), [(-13, .04, 14)], "hay, for smoke by day", "straw"); K.rounds("hay pole", .07, 3.8, [(-13, .04, 14)], role="oak", sides=6)
    K.spots("sentries", (-7, .1, 6.2, Q), (.6, .05, 20, 0), (-1.5, F2, TZ - 3.6, PI), pose="stand")
    K.write("limes", "The Limes", era="160-260", region="Germany (the upper German and Raetian frontier)", railing=False, site={"dig": [[-X, -24, X, 4.4]]},
            about=("THE LIMES, the Roman frontier across Germany from the Rhine to the Danube, 550 kilometres long, about 200: a stretch of it in the upper German part. From the enemy's side come the palisade of halved oak trunks, a ditch, a bank, then the way the patrols walked, and a watchtower in sight of the next on either hand. Four or five men lived in it; its door is on the first floor, its ladder "
                   "drawn up at night, and by torch, smoke or horn word ran along the line to the nearest fort. It would not have stopped an army; it watched and taxed who crossed. Shown on level ground; the tower's height, gallery and roof are estimated. (code/tools/archgen/roman_frontier.py)"),
            finish_about="Grey oak, white plaster with red lines, grass.", stone={"color": "#a39a8a", "accent": "#8b8273", "pat": "rubble"}, rules=[{"parts": ["watchtower"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"}, *frontier_rules(K)])


def hadrian():
    K = Place(Doc()); X, W, PAR = 60.0, 4.4, 5.75; BX, BZ, T = 10.2, 23.2, 2.6                         # half its length, the walk, the breastwork; the milecastle's outer half width, its south face, its walls
    prof = [(-26, .04), (-19, .7), (-15.6, .1), (-11.5, -2.6), (-10.7, -2.6), (-6.4, .04), (30, .04)]
    def land(x, z):
        y = next(p + (q - p) * (z - a) / (b - a) for (a, p), (b, q) in zip(prof, prof[1:]) if a <= z <= b)
        return .04 + (y - .04) * min(1, max(0, abs(x) - 4) / 3)
    zs = sorted({a for a, _ in prof} | {-22, -17.5, -9, -3, 3, 10, 17, 24}); K.add("land", heightfield(lines(-X, X, 8, -7, -4, 4, 7), zs, land), "THE DITCH on the enemy's side and the low mound beyond it, a way left across before the gate", "grass")
    side = lambda s: [(s * BX, 2.9, s, 0)] + [(s * (BX - 4 + 4 * math.cos(a)), BZ - 4 + 4 * math.sin(a), s * math.cos(a), math.sin(a)) for a in (Q * i / 6 for i in range(7))] + [(s * 2.9, BZ, 0, 1)]
    wall = [(0, -1), (0, PAR), (-.6, PAR), (-.6, W), (-3, W), (-3, -1)]; ring = [(0, -1), (0, PAR), (-.6, PAR), (-.6, W), (-T, W), (-T, -1)]
    N = [[(-X, 0, 0, -1), (-3.7, 0, 0, -1)], [(3.7, 0, 0, -1), (X, 0, 0, -1)]]
    for k, r in enumerate(N): K.mesh(f"wall {'we'[k]}", along(r, wall), about="THE WALL, faced stone about a core of rubble and mortar, ten Roman feet thick" if not k else None, walked=True)
    E, B = side(1), side(-1)[::-1]; K.mesh("milecastle wall e", along(E, ring), about="THE MILECASTLE's walls: one stood at every Roman mile, a small fort with a gate through the wall", walked=True); K.mesh("milecastle wall w", along(B, ring), walked=True)
    K.blocks("merlons", 1.5, .6, .75, [(x, PAR, z, w) for r in [*N, E, B] for x, z, w in merlons(r, 2.9, .3)])
    K.blocks("foot course", X - 3.75, .16, .35, [(s * (X + 3.65) / 2, -.1, -.05) for s in (-1, 1)], role="stone")
    # the north gate and its tower, the south gate
    arch = [op(0, 3.0, .35, 2.0, SEMI, glass=False)]
    K.wall("north gate", (-3.8, 2.0), (3.8, 2.0), 4.8, -.3, W, arch, "THE NORTH GATE, its arch of great blocks, a tower over it", walked=True)
    S = Blockwork(); S.add(-3.8, 3.8, -.4, 4.4, W, 7.9); S.cut(-3.1, 3.1, .3, 3.7, W, 9)
    for s in (-1, 1): S.cut(*sorted((s * 3, s * 4)), 1.3, 2.3, W, W + 2.05); S.cut(s * 1.6 - .3, s * 1.6 + .3, -1, 1, W + 1.1, W + 2.3)
    S.cut(-.3, .3, 3, 5, W + 1.1, W + 2.2); K.add("gate tower", S.part()); K.gable("gate tower roof", (-3.8, 2.0), (3.8, 2.0), 4.8, 7.9, 30, role="slab", over=.35); K.room("gate tower room", (-3.1, .3, 3.1, 3.7), W, 3.4)
    K.wall("south gate", (-3.0, BZ - 1.3), (3.0, BZ - 1.3), T + .3, -.3, W, arch, "the south gate, to the province", walked=True); K.blocks("south gate parapet", 6.0, .6, PAR - W, [(0, W, BZ - .3)]); K.blocks("south gate merlons", 1.5, .6, .75, [(x, PAR, BZ - .3) for x in (-2.0, 0, 2.0)])
    K.blocks("gate leaves", .12, 1.42, 2.3, [(s * 1.41, .1, z) for s in (-1, 1) for z in (2.9, BZ - 1.75)], "oak leaves standing open", "oak")
    K.ground("yard", (-BX + T - .1, 2.9, BX - T + .1, BZ - T + .1), None, "gravel", top=.08); K.ground("road", (-1.6, -5, 1.6, 30), "the road through", "paving", top=.13)
    K.flight("stair", (6.95, 9.15), (6.95, 0), 1.25, .08, W, run=.28, rise=.2, railing=False, about="the stair to the walk, in the north-east corner")
    # the two barracks
    for nm, r, drs, wn, ps in (("west barrack", (-7.2, 6.0, -2.7, 17.4), (7.7, 11.5, 15.5), (9.6, 13.5), (9.6, 13.6)), ("east barrack", (2.7, 10.4, 7.2, 18.4), (12.2, 16.6), (14.4,), (14.4,))):
        s = 1 if r[0] < 0 else 3; K.house(nm, r, -.2, 2.7, .55, doors=[(s, z, 1.0, 2.35) for z in drs], wins=[(s, z, .5, 1.6, 2.2) for z in wn], role="stone", about="small barracks for twenty or thirty men" if s == 1 else None)
        for k, z in enumerate(ps): K.wall(f"{nm} partition {k + 1}", (r[0] + .55, z), (r[2] - .55, z), .4, -.2, 2.5)
        K.ground(f"{nm} floor", (r[0] + .1, r[1] + .1, r[2] - .1, r[3] - .1), None, "paving", top=.15); c = (r[0] + r[2]) / 2; K.gable(f"{nm} roof", (c, r[1]), (c, r[3]), 4.5, 2.5, 38, role="thatch", over=.3)
        for k, (a, b) in enumerate(zip((r[1] + .35, *ps), (*ps, r[3] - .35))): K.room(f"{nm} room {k + 1}", (r[0] + .55, a + .2, r[2] - .55, b - .2), .15, 2.3)
        K.blocks(f"{nm} beds", 1.9, .8, .4, [((r[0] + 1.55) if s == 1 else (r[2] - 1.55), .15, z + d) for z in drs for d in (-.95, .05)], role="oak")
    K.mesh("oven", Mesh().lathe([(1.0, 0), (1.0, .5), (.8, 1.0), (.4, 1.3), (0, 1.35)], 14), [(-6.3, .06, 4.2)], "the bread oven in the north-west corner", "daub"); K.blocks("oven mouth", .4, .5, .4, [(-5.45, .25, 4.2)], role="dark"); K.blocks("firewood", 1.0, .6, .6, [(-4.3, .06, 3.5)], role="logs")
    K.thing("sacks", "items/tools/sack-standing", (-3.5, .15, 6.9), (-4.1, .15, 6.9), (3.5, .15, 17.5)); K.thing("amphorae", "items/tools/transport-amphora", (3.5, .15, 11.3), (4.0, .15, 11.2))
    K.spots("soldiers", (-2.1, .08, 19.2, PI), (1.0, .13, -3, PI), (-20, W, 1.4, PI), (28, W, 1.4, PI), (4.5, .08, 9.6, 0), pose="stand")
    K.write("hadrians-wall", "Hadrian's Wall with a Milecastle", era="122-400", region="Northern Britain", railing=False, site={"dig": [[-X, -26, X, -6.4]]},
            about=("HADRIAN'S WALL, a stretch of its stone part with a MILECASTLE, about 130: begun in 122 when the emperor Hadrian came to Britain, it ran 117 kilometres from sea to sea, three metres thick here and with a ditch before it. At every Roman mile stood a small fort like this one, its north gate opening on the land beyond, two little barracks in it, an oven and a stair to the top, and between each two of them "
                   "a pair of turrets. So who crossed could be watched and counted, and taxed. The great forts with their thousands of men were set along it soon after. The plan follows the dug milecastles; the wall's height, its walk and breastwork and the gate's tower are estimated, and the country is shown level. (code/tools/archgen/roman_frontier.py)"),
            finish_about="Grey sandstone in small blocks, thatch and stone slabs.", stone={"color": "#a19a88", "accent": "#8b8472", "pat": "ashlar"}, rules=[{"parts": [n for n in K.roles["stone"] if "barrack" not in n and n != "stair"], "surface": "wall", "pattern": "stone/ashlar", "palette": ["#a39b88", "#928a78", "#b3ab98", "#736c5d"], "scale": .55}, *frontier_rules(K)])


def frontier_rules(K):
    return [{"parts": K.roles[r], "pattern": p, "palette": c} for r, p, c in (("slab", "roofs/slate", ["#8f897b", "#7f7a6d", "#9f998a", "#625d52"]), ("thatch", "roofs/thatch", "thatch-grey"), ("straw", "roofs/thatch", "thatch")) if r in K.roles] + roman_rules(K)


ALL = {"limes": limes, "hadrians-wall": hadrian}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
