#!/usr/bin/env python3
"""KARLSTEJN CASTLE: assets/architecture/karlstejn-castle.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/karlstejn.json): every tower, palace, gate and wall on its outline, the heights tagged there (the Great Tower 53 m with a roof of 13, the burgrave's house 15, the clock gate 17, the well tower 15);
the ridge (osm/karlstejn-dem.json). WELL KNOWN: founded 1348 by Charles IV for the crown jewels; built in steps by rank, from the well tower up past the burgrave's court, the palace and the Marian Tower to the Great Tower with the
Chapel of the Holy Cross; the steep slate roofs and the battlements under them are Josef Mocker's, 1887-1899. ESTIMATED: storeys, windows, the courts' exact levels. NOT BUILT: the rooms, the chapel among them.

THE FRAME: the survey's (x east, z south) moved to (70, -115); y 0 = 262 m above the sea.   python3 code/tools/archgen/karlstejn.py"""
import math, random
from castlekit import PI, ngon, ptd
from dem import Dem
from geom import inside_pt
from kit import Doc, FLAT, ROUND, plant, r4
from massing import Mass, blend, edges, fine, ground, line_dist, on_path, poly_dist, row
from meshkit import Mesh

NAME = "karlstejn-castle"
D = Doc(); K = Mass(D, lambda x, z: (x + 70, z - 115)); E = Dem("karlstejn")

# ------------------------------------------------------------------------------------------------ the four wards and the ridge they climb
HW = [(-74.8, 56), (-75.1, 66.2), (-76.3, 94.4), (-75, 109.7), (-73.5, 123.9), (-73, 128.7), (-73.6, 136.7), (-75.2, 143.2), (-83.2, 152)]       # the high ward's west wall ...
HE = [(-55.3, 47.5), (-51.2, 60.2), (-46.2, 77.2), (-41.9, 89.6), (-41.9, 96.8), (-40, 106.8), (-36.5, 115.5), (-32.5, 121.5), (-25, 133.5)]       # ... and its east wall
HIGH = HW[::-1] + HE + [(-27.9, 140), (-28.5, 151.2), (-68.2, 166.3), (-75.2, 170.4), (-83, 161.4), (-86.8, 157.5)]
OW = [(-118.9, 51.9), (-117.5, 58.6), (-112.3, 67.1), (-106.5, 75.3), (-99.8, 88.8), (-94.7, 111.6), (-91, 111.5), (-89.5, 119.9), (-89.1, 132.6), (-89.6, 149)]
WEST = OW + [(-83.7, 151.7)] + HW[-2::-1] + [(-78.2, 56.1), (-97.8, 50), (-108.8, 50), (-111.7, 48.7)]
LN = [(-92.9, 154.9), (-106.8, 164), (-118.6, 170.3), (-126.8, 176.7), (-127, 178.8), (-135.6, 181), (-152.1, 184.3)]; LS = [(-157.3, 186.7), (-153.8, 197), (-149.5, 196.4), (-136.6, 191.2), (-124.9, 189.2)]
LOW = LN + LS + [(-115.2, 187.8), (-94.7, 188), (-75, 179.5), (-75.2, 170.4), (-83, 161.4), (-86.8, 157.5)]
OE = [(-50.2, 52.9), (-42.8, 67.4), (-34.9, 101.5), (-32.3, 112.3), (-28.7, 124.1), (-23.2, 136), (-19.9, 138.7), (-16.9, 141.5), (-14.9, 145.6), (-14.9, 147.2), (-15.8, 149.8), (-18.9, 152.8), (-24.1, 155.8), (-33.7, 160.1), (-59.3, 171.3), (-67.7, 176.1), (-75, 179.5)]
ZWING = OE + [(-75.2, 170.4), (-68.2, 166.3), (-28.5, 151.2), (-27.9, 140)] + HE[::-1]
WAY = [(-160, 8, 27), (-135, 20, 30.5), (-112, 34, 33), (-101.2, 44, 34), (-100.8, 53, 34), (-101, 64, 34), (-91, 84, 33), (-83.5, 112, 32), (-82, 138, 30.5), (-86.5, 150, 29.6), (-89.8, 156, 29.2), (-97, 167, 28), (-110, 173.5, 26), (-117.8, 176, 25), (-126, 183.6, 23.4), (-137, 187, 21.5), (-146, 189.5, 20.5)]
UP = [(-91, 158.5, 29), (-85, 164, 29.3), (-79.1, 165.9, 30.5), (-75.5, 161, 32), (-75.5, 153, 34.5), (-69.5, 143, 37), (-69, 128, 40), (-69.6, 112, 43), (-67.6, 102, 44), (-67.4, 97, 44)]
road = lambda p: min(on_path(p, WAY), on_path(p, UP))
at = lambda path: lambda x, z: on_path((x, z), path)[1]
spots = blend([(-65, 155, 32.5), (-50, 151, 33.5), (-50, 141, 36), (-41, 145, 34), (-36, 125, 37), (-42, 112, 41), (-45, 104, 43), (-60, 104, 44), (-60, 60, 44), (-50, 90, 44), (-70, 80, 44), (-30, 137, 35)] + [p for p in fine(UP[3:], 6)], 4)
high = lambda x, z: spots(x, z)
west = at(WAY[4:10]); low = blend(fine(WAY[10:], 5) + [(-80, 171, 27.6), (-88, 173, 27.3), (-98, 177, 26.8), (-110, 178.5, 25.8), (-84, 164, 29.2)], 4); zwing = at([(-52, 50, 40), (-45, 72, 39), (-38, 101, 36), (-29, 127, 32), (-18, 146, 28.5), (-33, 157, 27.5), (-72, 175, 26.5)])
WARDS = [(HIGH, high, [HW, HE, [HW[0], HE[0]], [(-28.5, 151.2), (-68.2, 166.3), (-75.2, 170.4), (-80, 164.7)]]), (WEST, west, [OW, [(-118.9, 52), (-111.7, 48.7), (-106, 50)], [(-96, 50), (-78.2, 56.1), (-74.8, 56)]]), (LOW, low, [LN, LS, [(-157.3, 186.7), (-152.1, 184.3)], [(-124.9, 189.2), (-115.2, 187.8), (-94.7, 188), (-75, 179.5)]]), (ZWING, zwing, [OE, [(-50.2, 52.9), (-55.3, 47.5)]])]
ALL = HW[:1] + [(-78.2, 56.1), (-97.8, 50), (-108.8, 50), (-111.7, 48.7)] + OW + LN + LS + [(-115.2, 187.8), (-94.7, 188)] + OE[::-1] + [(-55.3, 47.5)]
ring = blend([(x, z, 37) for x, z in ((-75, 50), (-55, 44), (-85, 47))] + [(-95, 46, 33), (-100, 44, 33), (-108, 45, 32), (-116, 46, 30)] + [(-122, 62, 30), (-108, 90, 26), (-98, 120, 24), (-98, 145, 22), (-112, 162, 20), (-132, 176, 16), (-160, 180, 13), (-160, 200, 11), (-135, 200, 13), (-105, 196, 17), (-70, 186, 19), (-35, 166, 20), (-8, 150, 21), (-20, 125, 26), (-28, 100, 30), (-36, 70, 34)], 4)
RIM = 3.9
def hill(x, z):
    p = (x, z); r, yr = road(p)
    for k, (P, f, held) in enumerate(WARDS):
        if inside_pt(p, P):
            if min(line_dist(p, L) for L in held) > RIM or k == 0 and r < 3.6 and z > 158: return f(x, z)
            if k == 0: return west(x, z) - 1 if line_dist(p, HW) < RIM else low(x, z) - 1 if x < -72 else ring(x, z) + 3 if z < 62 else zwing(x, z) - 1
            return ring(x, z)
    d = poly_dist(p, ALL); k = min(1, d / 55); w = math.sin(x * .17 + z * .09) + .7 * math.sin(z * .23 - x * .12); y = ring(x, z) * (1 - k) + (E(x, z) - 262) * k + .8 * w * min(1, d / 10)
    return y if z > 52 or r > 14 else yr + (y - yr) * max(0, min(1, (r - 3.3) / 8))
def kind(x, z, steep):
    p = (x, z)
    for P, f, held in WARDS:
        if inside_pt(p, P) and min(line_dist(p, L) for L in held) > RIM - 1: return "court" if f is not zwing else "grass"
    return "rock" if steep > 1.25 or poly_dist(p, ALL) < 4.5 else "grass"
G = ground(K, "hill", (-205, -2, 41, 244), 3.0, hill, kind, ledge=1.3, abouts={"rock": "the limestone of the ridge, bare under the walls", "grass": "the ridge over the Berounka's side valley", "court": "the wards' paving"})
for n, p in D.parts.items():
    if p.get("type") == "terrain": p["origin"] = [p["origin"][0] + 70, p["origin"][1] - 115]                                                     # (the grid is laid in the survey's frame)
K.ribbon("castle way", fine(WAY[:4] + [(-100.9, 49.2, 34)], 3.5), 3.6, .1, about="the way in from the north, through two gates, down to the burgrave's court and the well")
K.ribbon("ward way", fine([(-100.8, 56.6, 34)] + WAY[5:9] + [(-85.8, 149, 29.7)], 3), 3.2, .1); K.ribbon("upper way", fine(UP, 3), 3.0, .1, about="the way up, ward by ward, to the Great Tower")

# ------------------------------------------------------------------------------------------------ the walls
ft = lambda inside: lambda x, z: min(G(x + dx, z + dz) for dx in (-2.5, 0, 2.5) for dz in (-2.5, 0, 2.5)) - 1.5
W = lambda name, L, lev, ins, guns=2.0, strip=7.2, **k: K.rampart(name, L, lev, ft(0), ins, guns=guns, breast=1.7, t=1.5, strip=strip, **k)
W("high wall west", HW, high, HIGH, about="the walls of the high ward, battlemented, on the rock"); W("high wall east", HE, high, HIGH, strip=5.4); W("high wall north", [HW[0], HE[0]], high, HIGH)
W("ward wall", OW[:-1] + [(-89.6, 148)], west, WEST, about="the wall of the outer ward, over the village's gorge"); W("ward wall north", [(-97.2, 50), (-78.2, 56.1), (-76, 56)], west, WEST)
W("burgrave's wall", [(-93.5, 155.4)] + LN[1:3] + [(-120.5, 171.7)], low, LOW); W("well ward north wall", LN[3:], low, LOW, strip=4.4); W("well ward south wall", [(-155.5, 192)] + LS[1:-1] + [(-125.5, 189.3)], low, LOW, strip=4.4)
W("zwinger wall", OE[:-1] + [(-74, 179)], zwing, ZWING, strip=5.2, about="the narrow outer ward under the palace"); W("zwinger wall north", [(-54.6, 47.9), (-50.6, 52.6)], zwing, ZWING, strip=5.2)
K.wall("upper gate", (-82.9, 161.5), (-75.3, 170.3), 1.5, 24, 36.5, [dict(at=0, width=2.6, sill=6.55, springing=8.4, head=ROUND, glass=False)], "the gate from the burgrave's court to the palace")
K.wall("court wall", (-87.3, 156.9), (-82.5, 161.9), 1.3, 22, 36.5); K.wall("zwinger gate", (-75.2, 170.6), (-78.2, 173.0), 1.0, 22, 32.5, [dict(at=0, width=1.5, sill=low(-79, 172) - 22 + .05, springing=low(-79, 172) - 22 + 1.6, head=ROUND, glass=False)])
K.wall("great tower's gate", (-70.3, 99.8), (-62.6, 99.3), 1.0, 41, 48.5, [dict(at=-1.1, width=2.4, sill=3.05, springing=5.0, head=ROUND, glass=False)], "the gate of the innermost ward, before the Great Tower"); K.wall("great tower's ward wall", (-57, 99), (-44.5, 97.3), 1.0, 40, 48.5)

# ------------------------------------------------------------------------------------------------ the towers and houses, from the top down
sur = {"head": False}; slot = dict(surround=sur); two = dict(tracery={"style": "bars", "cols": 2, "rows": 2, "bar": .12}, surround=sur)
fight = row(.95, .75, 1.2, every=2.15, end=1.0, glass=False, **slot)                                     # the battlements under a roof
K.house("great tower", [(-70.6, 69.8), (-54.1, 67.5), (-51.1, 92.6), (-67.1, 94.6)], 44, [9.5, 9, 9, 9.4, 3.1], [row(.8, 5, 1.6, every=8, end=4, **slot), row(1.1, 3, 2.3, every=7.2, end=3.2, **two), row(1.5, 2.6, 3.4, ptd(.5), 6.4, 3, tracery=2, surround=sur), row(1.1, 3, 2.2, every=7.2, end=3.2, **two), fight], foot=10, t=1.4, roof=("hip", 57), over=.5,
        doors=[((-69.0, 81), 1.6, 2.7, ptd(.5), None)], about="THE GREAT TOWER: 53 m with its roof, walls up to 6 m thick, and on its second floor the Chapel of the Holy Cross, its walls set with gems and 129 panels by Master Theodoric, where the crown jewels lay")
K.house("great tower stair", [(-62.8, 95), (-56.9, 94.3), (-56.6, 97), (-62.6, 97.4)], 44, [6, 6, 6, 4.5], [row(.5, 2.5, 1.3, every=3, **slot)] * 4, foot=8, t=.6, roof=("hip", 60), about="the stair tower, its wall once painted with the lives of Wenceslas and Ludmila")
K.house("marian tower", [(-65.8, 117.8), (-49, 114.5), (-44.3, 137.3), (-61.1, 140.7)], 38.5, [7.5, 6.5, 6.5, 2.9], [row(1.0, 3.5, 1.9, every=6.5, end=3, **slot), row(1.3, 2, 2.9, ptd(.5), 5.6, 2.6, tracery=2, surround=sur), row(1.3, 2, 2.6, every=5.6, end=2.6, **two), fight], foot=10, t=1.4, roof=("hip", 54), over=.5,
        doors=[((-63.6, 127), 1.5, 2.5, ptd(.5), None)], about="THE MARIAN TOWER: the chapter church of Our Lady, and the emperor's closet of St Catherine in its wall")
K.house("imperial palace", [(-72.4, 155.4), (-27.9, 140), (-26.2, 150.3), (-68.2, 166.3)], 33.2, [5.6, 5.2, 5.2], [row(.9, 2.2, 1.7, every=4.6, end=2, **slot), row(1.4, 1.2, 2.7, every=4.1, end=2, **two), row(1.4, 1.2, 2.7, every=4.1, end=2, **two)], foot=11, t=1.3, roof=("hip", 52), stacks=2, over=.4,
        doors=[((-59, 150.8), 1.8, 3.0, ROUND, None)], about="THE IMPERIAL PALACE, 46 m long: below the stables, then the knights' hall and the emperor's rooms, the empress's over them")
K.house("palace round tower", ngon((-25.4, 145.8), 6.0, 14), 30, [8.8, 5.2, 5.2, 2.7], [None] + [row(1.1, 1.5, 2.4, us=[0], **two)] * 2 + [row(.9, .7, 1.1, us=[0], glass=False, **slot)], foot=8, t=1.1, roof=("hip", 58), over=.4, about="the round tower at its end")
K.house("palace north wing", [(-40.4, 128.2), (-33.6, 125.9), (-28.5, 139.9), (-35.1, 142.3)], 35, [5, 4.4], [row(.9, 1.6, 1.7, every=4, **slot), row(1.1, 1.3, 2, every=3.6, **two)], foot=9, t=.9, roof=("hip", 48))
K.house("palace link", [(-52.2, 138.9), (-48.6, 138.2), (-45.4, 146.2), (-51.0, 148.3)], 46, [4.5], [row(1.0, 1.4, 2, every=3, end=.9, **two)], foot=0, t=.6, roof=("gable", 50), role="timber", over=.4, about="the covered bridge from the palace to the Marian Tower"); K.add("palace link beams", Mesh().box(0, 0, 3.4, 9.5, -.5, .02).part(at=[[r4(-49.4 + 70), 46, r4(143.3 - 115), -.36]], cantilever=True), None, "timber")
K.house("timber bridge", [(-60.6, 97.3), (-58.3, 97.0), (-55.5, 115.9), (-57.8, 116.3)], 51, [3.0], [row(.9, 1.1, 1.2, every=3.1, end=1.5, **slot)], foot=0, t=.3, roof=("gable", 48), role="timber", over=.35, courses=False, about="the covered wooden bridge, the only way to the Great Tower's door in its second storey: it could be dropped")
K.add("timber bridge beams", Mesh().box(0, 0, 2.3, 19.2, -.55, .02).part(at=[[r4(-58 + 70), 51, r4(106.6 - 115), -.147]], cantilever=True), None, "timber"); K.add("timber bridge trestles", Mesh().box(-.95, 0, .3, .3, -11, -.5).box(.95, 0, .3, .3, -11, -.5).box(0, 0, 2.2, .3, -5.4, -5.1).part(at=[[r4(x + 70), 51, r4(z - 115), -.147] for x, z in ((-58.9, 103), (-57.9, 109.8))]), None, "timber")
K.gate("clock gate", [(-89.6, 149.2), (-83.9, 151.9), (-86.9, 157.5), (-92.7, 154.9)], 29.65, 3.0, 4.0, [4.6, 3.2], [row(.9, 1.3, 1.6, us=[0], **slot), fight], yout=29.25, roof=("hip", 60), foot=9, about="the clock gate, from the outer ward to the burgrave's court")
K.add("clock", Mesh().box(0, 0, 1.9, .12, -.95, .95).part(at=K.spots((-83.9, 151.9), (-89.6, 149.2), [0], 39.4, .1)), "the clock over the gate", "gilt")
K.gate("first gate", [(-97.8, 50), (-103.8, 50.3), (-103.7, 55.8), (-97.7, 55.6)], 34, 3.0, 4.0, [3.8, 2.6], [row(.8, 1.2, 1.5, us=[0], **slot), fight], roof=("hip", 46), foot=9, about="the first gate")
K.house("vorsila tower", [(-117, 45.5), (-111.2, 47.3), (-112.5, 53.2), (-118.9, 52)], 33.5, [5.5, 5, 4, 2.8], [None, row(.9, 2, 1.6, us=[0], **slot), row(.9, 1.4, 1.6, us=[0], **slot), fight], foot=10, t=1.0, roof=("hip", 56), over=.4, about="the VORSILA TOWER beside the first gate")
bur = [row(1.0, 1.3, 1.8, every=3.7, end=1.5, **two), row(1.1, 1.0, 1.9, every=3.7, end=1.5, **two)]
K.house("burgrave's house", [(-116.6, 179.9), (-95.9, 180.3), (-94.7, 188), (-115.2, 187.8)], 26, [4.2, 3.8], bur, foot=10, t=.8, roof=("hip", 52), stacks=2, doors=[((-103, 180.1), 1.5, 2.5, ROUND, None)], about="THE BURGRAVE'S HOUSE, over his own court")
K.house("burgrave's east house", [(-95.9, 180.3), (-78.6, 172.9), (-75, 179.5), (-94.7, 188)], 26.6, [4.0, 3.6], bur, foot=10, t=.8, roof=("hip", 50), stacks=1)
low_ = lambda P, n, y0, y1: K.mass(f"lower gate {n}", P, y0, y1, "the gate house between the burgrave's court and the well ward" if n == "north" else None)
low_([(-126.9, 181.2), (-126.8, 176.7), (-124.5, 173.8), (-118.6, 170.3), (-118.1, 173.4)], "north", 13, 29.6); low_([(-117, 178.1), (-115.2, 187.8), (-124.9, 189.2), (-126.0, 186)], "south", 13, 29.6)
K.mass("lower gate ceiling", [(-126.8, 178.2), (-118.5, 170.7), (-115.4, 187.6), (-124.8, 189)], 29.3, 29.61, role="timber", cantilever=True)
K.ribbon("lower gate passage", [(-116.6, 174.9, 25.3), (-121.5, 179.7, 24.3), (-128, 184.6, 23.1)], 4.6, .09)
K.house("lower gate house", [(-127, 178), (-118.4, 170.4), (-115.2, 187.8), (-124.9, 189.2)], 29.6, [3.6], [row(1.0, 1.1, 1.6, every=3.3, **two)], foot=0, t=.7, roof=("hip", 48))
K.house("well tower", ngon((-156.9, 181.7), 5.1, 12), 20.3, [4.8, 4.6, 2.6], [None, row(.8, 1.6, 1.4, us=[0], **slot), row(.9, .7, 1.1, us=[0], glass=False, **slot)], foot=12, t=1.1, roof=("hip", 52), over=.4, doors=[((-152.1, 183.3), 1.3, 2.3, ROUND, None)], about="THE WELL TOWER, the lowest and oldest: 78 m down with no spring, a stream led into it by a secret tunnel, the water wound up by a treadwheel")
K.house("well house", [(-153.9, 177.6), (-144, 176.6), (-142.8, 181.4), (-152, 183.8)], 20.3, [3.4], [row(.9, 1.1, 1.4, every=3, **slot)], foot=10, t=.6, roof=("hip", 46))
for k, (P, y) in enumerate(((((-76.9, 104.5), (-77.6, 99.9), (-71.3, 99.3), (-70.7, 103.7)), 43.6), (((-46.2, 92.9), (-40.9, 92.1), (-40.3, 97.2), (-45.8, 97.8)), 43.5), (((-55.6, 58.6), (-50.3, 57.9), (-49.4, 63.2), (-54.7, 63.9)), 43.9), (((-77, 62), (-72, 61.5), (-71.6, 66.2), (-76.8, 66.6)), 43.9))):
    K.house(f"wall turret {k + 1}", list(P), y, [3.2, 2.5], [row(.6, 1.1, 1.2, us=[0], **slot), fight], foot=11, t=.6, roof=("hip", 56), over=.35, about="the turrets on the high wall" if not k else None)
K.raise_houses()

R = random.Random(4); T = []                                                                              # the oaks and hornbeams of the slopes
while len(T) < 64:
    x, z = R.uniform(-200, 36), R.uniform(2, 240); p = (x, z)
    if poly_dist(p, ALL) > 15 and road(p)[0] > 9 and not (-175 < x < -70 and z > 190 and R.random() < .8) and min([math.dist(p, q[:2]) for q in T] + [99]) > 9: T.append((x, z))
plant(D, "broadleaf", [(x + 70, G(x, z) - .15, z - 115) for x, z in T], "ridge tree", "the wood that closes in on the castle")

r = K.roles; g = lambda k: r.get(k, []); STONE = ["#b3a68b", "#a4967b", "#c1b59a", "#8d8068"]
D.first(g("ground rock") + g("ground grass") + g("ground court"))
K.write(NAME, "Karlstejn Castle", era="1348-today", region="Czechia, Bohemia",
        about=("KARLSTEJN, the castle Charles IV, king of Bohemia and emperor, founded in 1348 in a side valley of the Berounka for the crown jewels and his relics. It climbs its ridge by rank: lowest the well tower, then the burgrave's court, the imperial palace with its round tower, the Marian Tower with the chapter's church, and on the top, behind a wall of its own, the Great Tower with the Chapel of the Holy Cross. "
               "A covered wooden bridge joins the last two. The steep slate roofs over the battlements are Josef Mocker's restoration of 1887-1899. One comes in from the north by two gates and walks up through all the wards; the houses are shut, the chapel is not built. Storeys and windows are estimated. Plan (c) OpenStreetMap contributors, ODbL 1.0; ground from the AWS Terrain Tiles (Mapzen; SRTM and others). (code/tools/archgen/karlstejn.py, on massing.py)"),
        signature=["great tower", "marian tower", "imperial palace", "palace round tower", "well tower", "clock gate"], railing={"type": "iron", "height": .95}, finish_about="Karlstejn Castle: pale limestone rubble, slate roofs, oak bridges.", stone={"color": STONE[0], "accent": STONE[1], "pat": "rubble"},
        rules=[{"parts": g("ground grass"), "pattern": "materials/grass", "palette": "lawn", "scale": 3}, {"parts": g("ground rock"), "pattern": "stone/rock face", "palette": ["#8f8876", "#7f7867", "#a09985", "#676152"], "scale": 2.4}, {"parts": g("ground court") + g("road"), "pattern": "floors/sampietrini", "palette": ["#98907f", "#888070", "#a69e8c", "#746d5f"], "scale": 1.6, "moss": False},
               {"parts": g("paving") + g("floor"), "pattern": "floors/flagstones", "palette": ["#a39b89", "#938b79", "#b1a996", "#7f7766"], "moss": False}, {"parts": ["ridge tree trunks"], "pattern": "timber/bark", "palette": "oak"}, {"parts": ["ridge tree crowns"], "color": "#4d6a35", "accent": "#3e5729", "pat": "leaves"},
               {"parts": g("roof"), "pattern": "roofs/slate", "palette": "slate"}, {"parts": g("lead"), "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": g("dark"), "color": "#26231f", "accent": "#1e1b18", "pat": "plain"}, {"parts": g("timber"), "pattern": "timber/boards", "palette": "oak"}, {"parts": g("gilt"), "color": "#b08d3c", "accent": "#8d6f2c", "pat": "plain"},
               {"parts": g("dressed"), "pattern": "stone/ashlar", "palette": "limestone"}, {"pattern": "stone/rubble", "palette": STONE, "moss": True}])
