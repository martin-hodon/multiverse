# GOTHIC CHURCHES FROM SPAIN TO THE BALTIC, and three of the 19th century that took after them (2027-01-01), a table on minster.py:
#   st-barbara                 the miners' church of Kutna Hora: no towers, three tents over a hedge of flyers      palma-cathedral     over the sea, buttress by buttress
#   barcelona-cathedral        low roofs, two bell towers of eight sides, a pierced spire over the door            kosice-cathedral    the easternmost of the great ones
#   st-johns-s-hertogenbosch   Brabant's, with a brick tower                                                        uppsala-cathedral   as tall as it is long, in brick
#   frombork-cathedral         Copernicus's, a brick hall between four turrets                                      neuer-dom-linz      Austria's largest, its tower a hand lower than Vienna's
#   marktkirche-wiesbaden      five towers of moulded brick                                                         notre-dame-nice     Angers's front on the Riviera
#     python3 code/tools/archgen/gothic_europe.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south. Lengths and breadths MEASURED on (c) OpenStreetMap contributors, ODbL 1.0 (osm/<name>.json); WELL KNOWN and ESTIMATED: in each `about`.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from minster import *
from annex import ground
from gothic_grounds import AROUND
T = lambda w, s, h, x=0, n=4, **k: {**win(w, s, h, x, **k), "tracery": n}; D0 = lambda w, s, x=0: win(w, 0, s, x, glass=False)
STAIR = dict(ambulatory=False, sideApse=0); LAN = lambda h, n=2, w=1.5: lancets(n, w, 1.1, 1.6, h - 3.2)
OSM = " Plan after (c) OpenStreetMap contributors, ODbL 1.0."


def tents(add, nm, x, z, w, y, rise, about, flare=.16, tip=1.2):
    """tent roofs over squares and oblongs: [(z middle, depth)], `w` broad, hollow at their foot, a short ridge along the church and a spirelet at either end of it"""
    m = Mesh(); k = []
    for c, d in z:
        R = lambda f, h: [(x + a * (w / 2 * f + (.25 if h == 0 else 0)), y + h, c + b * (d / 2 * f + (.25 if h == 0 else 0))) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        m.rings([R(1.0, 0), R(1.0, .25), R(.74, rise * flare * 1.4), R(.42, rise * .52), [(x + a * .12, y + rise, c + b * tip) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]]); k += [(x, c + b * tip) for b in (-1, 1)]
    add(nm, {**m.part(kind="roof"), "_about": about}); s = Mesh(); s.lathe([(.5, -1.2), (.5, .9), (.75, 1.0), (.0, 4.4)], 8); add(f"{nm} tips", s.part(kind="roof", at=[at(a, y + rise, b) for a, b in k]))


# ================================================================ KUTNA HORA
BA = flatfront(fit(30.0, 13.0, bays=7, bayLen=6.2, naveW=11.0, aisleW=11.4, aisles=2, flyerStages=2, pierT=1.3, aisleT=1.3, noTransept=True, crossA=3, arm=0.0, roofPitch=18, apse=5, chapels={"deep": 1.6}, aisleWin=2.8, pierR=.8, pinnacleKinds=[{"h": 3.0, "s": 4.4, "gablets": .5, "crockets": 3}]), D0(3.6, 4.6), T(6.0, 11.6, 18.0, n=5))
def barbara(add, P, A):
    F = Front(BA); V = levels(BA); L = F.L; end_wall(add, BA, 1, [T(2.4, 4.0, 8.0, n=2)], about="THE WEST FRONT of 1884-1905, where the money of the mines had run out in 1558")
    w = BA["naveW"] + 2 * BA["pierT"] + .8; d = (L + 7.6) / 3; z0 = L / 2 + 1.8; tents(add, "tent roofs", 0, [(z0 - d * (k + .5), d - .1) for k in range(3)], w, V["wall"] - .1, 25.0, "THE THREE TENTS over the nave (Benedikt Ried, 1532-58), what makes this church like no other; under them his vault, whose ribs draw flowers of six petals", tip=1.8)


# ================================================================ PALMA
PM = flatfront(fit(43.0, 25.0, vaultRise=11.0, bays=8, bayLen=8.4, naveW=18.6, aisleW=8.8, pierT=1.3, aisleT=2.0, noTransept=True, crossA=4, arm=0.0, roofPitch=9, aislePitch=7, apse=0, aisleWin=2.0, aisleSill=12.0, pierR=.8, shaft=.18, lights=2, eastWindow=[{"openings": [{"at": 0, "width": 12.6, "sill": 31.0, "springing": 31.0, "head": SEMI, "foot": SEMI, "tracery": True}]}],
               pinnacleKinds=[{"h": 2.4, "s": 4.0, "gablets": .5, "crockets": 2}]), D0(4.6, 6.6), {**win(9.0, 22.0, 22.0), "head": SEMI, "foot": SEMI, "tracery": True})
def palma(add, P, A):
    F = Front(PM); V = levels(PM); L = F.L; b = F.body / 2; xi = PM["naveW"] / 2 + PM["pierT"]; n = PM["bays"]
    end_wall(add, PM, 1, [T(2.0, 12.0, 18.0, n=2)], about="THE WEST FRONT, built again after the earthquake of 1851 between two turrets"); turrets(add, "west turrets", [(q * (xi + .6), F.z + .8) for q in (-1, 1)], 2.1, V["wall"] + 6.0, 13.0, "the west front's two turrets, 67 m")
    # the flank to the sea: a fin at every pier and one more between, a chapel's wall behind them
    zs = [L / 2 - k * PM["bayLen"] / 2 for k in range(1, 2 * n)]; fin = [(q * (b + 3.0), z) for q in (-1, 1) for k, z in enumerate(zs) if k % 2 == 0 and not (q < 0 and abs(z - 2.1) < 9)]
    add("fins", {"type": "box", "width": 6.4, "length": 1.5, "height": 27.0, "at": [at(x, 0, z) for x, z in fin], "_about": "THE FINS between the buttresses: from the harbour the south side is a comb of stone, and the sun on it changes by the hour"}); pins(add, "fin pinnacles", 1.3, 3.0, 4.6, [(x + (2.3 if x > 0 else -2.3), 26.95, z) for x, z in fin])
    piers = [(q * (b + 3.2), L / 2 - k * PM["bayLen"]) for q in (-1, 1) for k in range(1, n) if not (q < 0 and abs(L / 2 - k * PM["bayLen"] - 2.1) < 9)]; add("great fins", {"type": "box", "width": 7.0, "length": 1.9, "height": 17.0, "at": [at(x, 0, z) for x, z in piers]}); pins(add, "great fin pinnacles", 1.5, 2.6, 4.0, [(x + (2.5 if x > 0 else -2.5), 16.95, z) for x, z in piers])
    sq_tower(add, "bell tower", [(-(b + 6.6), 2.1)], 13.2, 0, [(14.0, []), (12.0, LAN(12.0, 1)), (12.0, LAN(12.0)), (12.0, LAN(12.0))], t=2.2, pin=(1.4, 2.6, 3.6), about="THE BELL TOWER (to 1498) on the landward side; its great bell Eloi takes twelve men")
    z = -L / 2 - PM["pierT"] / 2 - 10.9; end_wall(add, PM, -1, [T(2.0, 12.0, 18.0, n=2)], buttress=False, door=win(9.0, 0, 9.5, glass=False)); add("royal chapel", {"type": "enclosure", "plan": {"rect": [17.0, 22.0]}, "thickness": 1.6, "height": 20.0, "openings": [], "interior": True, "faces": {"0": [win(9.0, 0, 9.5, glass=False)], "1": [T(2.2, 7.0, 14.0, x, n=2) for x in (-6, 0, 6)], "3": [T(2.2, 7.0, 14.0, x, n=2) for x in (-6, 0, 6)], "2": [T(2.2, 7.0, 14.0, n=2)]}, "at": [at(0, 0, z)], "_about": "THE ROYAL CHAPEL, the oldest part (1306-27): over it the rose of 12.6 m looks east; Gaudi worked inside from 1904 to 1914"})
    add("royal chapel roof", {**flat(16.9, 21.9, 0, 19.95, z)}); pins(add, "royal chapel pinnacles", 1.3, 2.6, 3.8, [(q * 7.9, 20.2, z + d) for q in (-1, 1) for d in (-10.4, -3.5, 3.5)]); add("royal altar", {"type": "box", "width": 3.0, "length": 1.1, "height": 1.05, "at": [at(0, 0, z - 4)]})


# ================================================================ BARCELONA
BC = flatfront(fit(25.6, 17.0, bays=8, bayLen=7.4, naveW=12.4, aisleW=11.4, aisles=2, pierT=1.3, aisleT=1.5, noTransept=True, crossA=5, arm=0.0, roofPitch=10, aislePitch=5, apse=7, chapels={"deep": 1.4}, aisleWin=2.2, aisleSill=8.0, pierR=.85, lights=2), D0(4.4, 6.0), T(5.0, 12.4, 18.6, n=5))
def barcelona(add, P, A):
    F = Front(BC); V = levels(BC); L = F.L; b = F.body / 2; end_wall(add, BC, 1, [T(2.0, 9.0, 13.6, x, n=2) for x in (-3.4, 3.4)], about="THE WEST FRONT (1887-1913), after a drawing of 1408 by the master Carles Galtes de Ruan", gable=V["wall"] + 10.0)
    pts = [(q * (BC["naveW"] / 2 + BC["pierT"] + .5), F.z + 1.0) for q in (-1, 1)]; turrets(add, "front turrets", pts, 1.9, V["wall"] + 4.0, 1.0); add("front spires", spire(1.9, 15.0, V["wall"] + 3.9, pts, None, .1, (.6, 1.6, 2.2)))
    z = L / 2 - BC["bayLen"] / 2; y = V["wall"] - .6; octagon(add, "lantern 1", 0, y, z, 6.0, 13.0, "THE LANTERN over the first bay, open to the nave below; its pierced spire was finished in 1913, 70 m with Saint Helena and the cross", w=2.2); octagon(add, "lantern 2", 0, y + 13.0, z, 4.4, 8.0, w=1.7); add("lantern spire", {"type": "open-spire", "R": 4.0, "rise": 19.0, "topR": .25, "rows": 6, "rib": .36, "bar": .14, "finial": 2.4, "at": [at(0, y + 20.95, z)]}); pins(add, "lantern pinnacles", 1.1, 2.6, 3.6, [(5.7 * math.cos(k * Q / 2 + Q / 4), y + 12.95, z + 5.7 * math.sin(k * Q / 2 + Q / 4)) for k in range(8)])
    zt = L / 2 - 6.5 * BC["bayLen"]; tw = [(q * (b - .4), zt) for q in (-1, 1)]
    for (x, c), n in zip(tw, ("north", "south")): add(f"{n} bell tower", {"type": "enclosure", "plan": {"sides": 8, "radius": 5.0}, "thickness": 1.5, "height": 40.0, "openings": [], "at": [at(x, 0, c, Q / 4)], **({"_about": "THE TWO BELL TOWERS of eight sides (1386-93), 53 m, standing where arms would be"} if n == "north" else {})}); octagon(add, f"{n} bell stage", x, 40.0, c, 4.9, 12.0, w=1.7)
    add("bell frame", {"type": "enclosure", "plan": {"sides": 8, "radius": 1.7}, "thickness": .3, "height": 5.0, "openings": [{"at": 0, "width": .8, "sill": .5, "springing": 3.8, "glass": False}], "at": [at(x, 51.8, c, Q / 4) for x, c in tw]})


# ================================================================ KOSICE
KO = flatfront(fit(24.0, 10.4, vaultRise=5.6, aislePitch=14, bays=5, bayLen=7.0, naveW=11.0, aisleW=10.4, aisles=2, flyerStages=2, pierT=1.3, aisleT=1.3, crossA=1, arm=2.4, roofPitch=56, apse=5, chancelBays=2, transeptRose=False, aisleWin=2.8, pierR=.85, **STAIR), D0(4.0, 4.6), T(5.0, 10.6, 16.4, n=5))
def kosice(add, P, A):
    F = Front(KO); V = levels(KO); end_wall(add, KO, 1, [T(2.4, 4.0, 7.4, n=2)], about="THE WEST FRONT between its two unlike towers"); x = F.body / 2 - 3.4; z = F.z + 1.4
    y = sq_tower(add, "Sigismund's tower", [(-x, z)], 8.4, 0, [(13.0, []), (11.0, LAN(11.0, 1)), (10.0, LAN(10.0))], t=1.5, pin=(1.2, 2.4, 3.2), about="SIGISMUND'S TOWER (north), 59 m, under a rococo helm"); m = Mesh(); m.lathe([(4.6 * a, y + 20.0 * h) for a, h in ((1.0, 0), (1.0, .03), (.9, .1), (.98, .2), (.8, .32), (.5, .4), (.44, .44), (.44, .62), (.56, .64), (.5, .7), (.3, .78), (.12, .88), (.05, 1))], 8, -x, z); add("Sigismund's helm", m.part(kind="roof"))
    y = sq_tower(add, "Matthias's tower", [(x, z)], 8.4, 0, [(13.0, []), (11.0, LAN(11.0, 1))], t=1.5, pin=None, about="MATTHIAS'S TOWER (south), left at the height of 1477"); add("Matthias's tower roof", {"type": "roof", "form": "pyramid", "width": 8.4, "length": 8.4, "pitch": 40, "overhang": .2, "at": [at(x, y + .03, z)]})
    b = F.body / 2 + KO["arm"]; zc = zcross(KO); turrets(add, "royal stair", [(b + .4, zc + KO["bayLen"] + 1.4)], 1.7, V["wall"] - 2.0, 6.0, "the turret of the ROYAL STAIR, a double spiral one can go up without meeting who comes down"); fleche(add, A, 6.0, 14.0, 1.8, 4.0)


# ================================================================ 'S-HERTOGENBOSCH
HB = flatfront(fit(27.4, 11.0, vaultRise=7.6, aislePitch=14, bays=12, bayLen=6.4, naveW=11.6, aisleW=11.6, aisles=2, flyerStages=2, pierT=1.4, aisleT=1.4, crossA=6, arm=8.0, roofPitch=54, apse=5, chapels={"deep": 2.0}, transeptRose=False, aisleWin=3.2, pierR=.9, lights=4, pinnacleKinds=[{"h": 3.0, "s": 4.0, "gablets": .5, "crockets": 3}]), D0(3.4, 4.0), T(4.0, 12.0, 17.0))
def hertogenbosch(add, P, A):
    F = Front(HB); V = levels(HB); w = 13.0; z = F.z + w / 2 - .1; end_wall(add, HB, 1, [T(2.6, 3.0, 7.0, x, n=2) for x in (-3.2, 3.2)], buttress=False)
    y = sq_tower(add, "west tower", [(0, z)], w, 0, [(14.0, []), (13.0, LAN(13.0, 2, 1.2)), (12.0, LAN(12.0, 2, 1.7)), (9.0, LAN(9.0, 3, 1.4))], t=2.2, pin=(1.2, 2.0, 2.8), door={"0": [D0(3.4, 4.4)], "2": [D0(3.0, 3.4)], "1": [D0(2.6, 3.4)], "3": [D0(2.6, 3.4)]}, about="THE WEST TOWER of brick, from the Romanesque church before (13th century), 73 m with its cap; a carillon of fifty bells in it")
    m = Mesh(); m.lathe([(6.4 * a, y + 24.0 * h) for a, h in ((1.0, 0), (1.0, .02), (.84, .12), (.72, .24), (.5, .32), (.46, .34), (.46, .54), (.56, .56), (.5, .62), (.26, .72), (.1, .82), (.05, 1))], 8, 0, z); add("west tower cap", m.part(kind="roof"))
    crossing_tower(add, HB, V["wall"] - .6, [(15.0, lancets(3, 1.6, .9, 4.0, 10.6))], w=13.6, pin=(1.6, 3.0, 4.2), about="THE CROSSING TOWER, a lantern over the middle"); zc = zcross(HB); m = Mesh(); yy = V["wall"] + 14.4; m.lathe([(5.4, yy), (5.4, yy + .3), (3.2, yy + 4.0), (1.5, yy + 6.5), (1.5, yy + 9.5), (1.8, yy + 9.8), (.0, yy + 15.0)], 8, 0, zc); add("crossing cap", m.part(kind="roof"))
    a = [(q * (F.body / 2 + HB["arm"] + .5), zc + r * (HB["bayLen"] + 1.3)) for q in (-1, 1) for r in (-1, 1)]; turrets(add, "transept turrets", a, 1.5, V["wall"] + 2.0, 6.0, "the turrets of the two transept fronts")


# ================================================================ UPPSALA
UP = fit(26.6, 12.0, bays=13, bayLen=6.4, naveW=11.4, aisleW=8.4, pierT=1.5, aisleT=1.4, crossA=6, arm=7.0, roofPitch=58, apse=5, chapels={"deep": 1.6}, transeptRose=True, aisleWin=2.8, pierR=1.0, frontH=34.0, towerW=13.0, towerH=24.0, towerBays=1, pinnacleKinds=[{"h": 1.6, "s": 2.2, "gablets": .5, "crockets": 0}],
         front={"h": [13.0, 14.0], "portal": [5.0, 6.0], "sidePortal": [0, 0], "towerOut": 1.6, "mid": rose(8.6, 6.8), "towerMid": lancets(2, 1.9, 1.4, 2.4, 9.6), "gallery": lancets(3, 1.4, .9, 1.2, 4.2), "towerGallery": lancets(3, 1.3, .9, 1.2, 4.2), "belfry": {"width": 2.0, "gap": 1.5, "pier": 1.6}, "buttress": [[0, 27, 2.0], [27, 50, 1.3]], "courses": [13.0, 27.0, 34.0], "gable": 9.0, "doors": {"below": 2.2}})
def uppsala(add, P, A):
    F = Front(UP); tents(add, "west spires", F.side, [(F.tz, UP["bayLen"] + 3.2)], UP["towerW"], F.top + .05, 60.0, "THE TWO SPIRES under copper: the church is 118.7 m high and 118.7 m long", flare=.1, tip=.12); tents(add, "west spires north", -F.side, [(F.tz, UP["bayLen"] + 3.2)], UP["towerW"], F.top + .05, 60.0, None, flare=.1, tip=.12); fleche(add, A, 8.0, 24.0, 2.4, 4.6, about="the fleche over the crossing, copper")


# ================================================================ FROMBORK
FB = flatfront(fit(16.6, hall=True, noTransept=True, bays=12, bayLen=7.0, naveW=8.0, aisleW=5.2, pierT=1.1, aisleT=1.4, crossA=6, arm=0.0, roofPitch=54, apse=0, clerSpring=0, vaultRise=6.0, eastWindow=[{"openings": [T(4.0, 5.0, 11.0, n=3)]}], aisleWin=2.2, pierR=.75), D0(2.6, 3.4), T(3.4, 8.2, 12.0, n=3))
def frombork(add, P, A):
    F = Front(FB); V = levels(FB); L = F.L / 2; b = F.body / 2; end_wall(add, FB, 1, [T(2.0, 4.0, 10.0, n=2)], buttress=False, about="THE WEST FRONT with its gable"); end_wall(add, FB, -1, [T(2.0, 4.0, 10.0, n=2)], buttress=False); z = L + 2.95; h = V["ridge"] + 1.0
    turrets(add, "corner turrets", [(q * (b + .2), c) for q in (-1, 1) for c in (z - .6, -L - .4)], 1.6, V["wall"] + 9.0, 7.0, "THE FOUR TURRETS at the corners, which make the church look like a castle; it stood in one, with a wall and towers round it")
    for s, n, c in ((1, "west", z + .1), (-1, "east", -L - 1.0)):
        add(f"{n} brick gable", {"type": "screen", "outline": [[r4(-b + .3), r4(V["wall"] - .05)], [r4(b - .3), r4(V["wall"] - .05)], [0, r4(h + .5)]], "t": 1.1, "at": [at(0, 0, c + .1)]}); k = [x for x in (-7.2, -4.8, -2.4, 0, 2.4, 4.8, 7.2)]; top = lambda x: V["wall"] + (h - V["wall"]) * (1 - abs(x) / b) + .6
        m = Mesh(); [m.box(x, c + (.1 if s > 0 else -1.0) + s * .12, .7, .7, V["wall"] + .3, top(x)) and m.lathe([(.5, top(x)), (.0, top(x) + 2.4)], 4, x, c + (.1 if s > 0 else -1.0) + s * .12) for x in k]; add(f"{n} gable piers", {**m.part(), **({"_about": "the piers and pinnacles of the gables, blind arches between them"} if s > 0 else {})})
    fleche(add, A, 5.0, 12.0, 1.6, 4.0)
    px = b + 2.6; add("south porch", {"type": "enclosure", "plan": {"rect": [5.2, 7.0]}, "thickness": .9, "height": 6.4, "openings": [], "faces": {"1": [D0(2.6, 3.0)]}, "at": [at(px, 0, L - 17.5)]}); add("south porch roof", {"type": "roof", "form": "gable", "width": 7.0, "length": 5.2, "pitch": 52, "overhang": .2, "at": [at(px, 6.4, L - 17.5, Q)]})


# ================================================================ LINZ
LZ = flatfront(fit(30.0, 13.4, bays=14, bayLen=6.8, naveW=13.0, aisleW=6.8, pierT=1.5, aisleT=1.4, crossA=7, arm=11.0, roofPitch=56, apse=7, chapels={"deep": 2.4}, transeptRose=True, aisleWin=3.2, pierR=1.0, lights=4, pinnacleKinds=[{"h": 3.0, "s": 4.4, "gablets": .5, "crockets": 2}]), D0(4.0, 4.6), T(4.6, 15.0, 20.0))
def linz(add, P, A):
    F = Front(LZ); V = levels(LZ); w = 15.0; z = F.z + w / 2 - .1; end_wall(add, LZ, 1, [T(2.8, 3.0, 8.0, n=2)], buttress=False)
    y = sq_tower(add, "west tower", [(0, z)], w, 0, [(18.0, []), (16.0, lancets(1, 4.0, 1.1, 1.6, 11.0)), (20.0, LAN(20.0, 2, 2.2))], t=2.4, pin=(2.0, 7.0, 9.0), door={"0": [D0(5.0, 6.6)], "2": [D0(3.6, 4.0)], "1": [D0(3.2, 4.4)], "3": [D0(3.2, 4.4)]}, about="THE TOWER, 134.8 m: none in Austria-Hungary was allowed to overtop St Stephen's in Vienna, and so it stops two metres short")
    add("tower buttresses", {"type": "box", "width": 2.0, "length": 2.0, "height": 44.0, "at": [at(a * (w / 2 + .4), 0, z + b * (w / 2 + .4)) for a in (-1, 1) for b in (-1, 1)]}); pins(add, "buttress pinnacles", 1.6, 5.0, 6.0, [(a * (w / 2 + .4), 43.95, z + b * (w / 2 + .4)) for a in (-1, 1) for b in (-1, 1)])
    octagon(add, "tower octagon", 0, y, z, 5.7, 20.0, "its eight sides", w=2.3); add("tower spire", spire(5.5, 134.8 - y - 22.0, y + 19.95, [(0, z)], None, .2, (1.1, 3.6, 5.0))); fleche(add, A, 9.0, 22.0, 2.4, 4.4)
    a = [(q * (F.body / 2 + LZ["arm"] + .5), zcross(LZ) + r * (LZ["bayLen"] + 1.3)) for q in (-1, 1) for r in (-1, 1)]; turrets(add, "transept turrets", a, 1.7, V["wall"] + 3.0, 8.0)


# ================================================================ WIESBADEN
MW = flatfront(fit(20.0, 9.6, bays=8, bayLen=5.4, naveW=10.4, aisleW=4.4, pierT=1.2, aisleT=1.2, noTransept=True, crossA=4, arm=0.0, roofPitch=54, apse=5, aisleWin=2.4, pierR=.8, pinnacleKinds=[{"h": 2.4, "s": 3.4, "gablets": .5, "crockets": 2}], **STAIR), D0(3.2, 3.8), T(3.4, 11.0, 14.6))
def wiesbaden(add, P, A):
    F = Front(MW); V = levels(MW); w = 10.4; z = F.z + w / 2 - .1; b = F.body / 2; end_wall(add, MW, 1, [], buttress=False)
    y = sq_tower(add, "west tower", [(0, z)], w, 0, [(15.0, []), (13.0, LAN(13.0, 1, 3.0)), (15.0, LAN(15.0, 2, 1.7))], t=1.8, pin=(1.4, 5.0, 6.0), door={"0": [D0(3.8, 4.8)], "2": [D0(3.0, 3.4)]}, about="THE GREAT TOWER, 98 m, the tallest building of Wiesbaden to this day"); octagon(add, "west octagon", 0, y, z, 4.0, 11.0, w=1.6); add("west spire", spire(3.9, 98.0 - y - 13.0, y + 10.95, [(0, z)], None, .15, (.8, 2.6, 3.8)))
    tw = [(q * (b + .2), F.z - 2.2) for q in (-1, 1)]; y = sq_tower(add, "front side towers", tw, 6.2, 0, [(14.0, LAN(14.0, 1, 1.4)), (12.0, LAN(12.0, 1, 1.6)), (9.0, LAN(9.0, 2, 1.0))], t=1.1, pin=(.9, 2.6, 3.4), about="FIVE TOWERS in all: two lesser ones beside the great one"); add("front side spires", spire(2.7, 20.0, y, tw, None, .12, (.6, 1.8, 2.6)))
    zc = -F.L / 2 + 1.4; tw = [(q * (b + .2), zc) for q in (-1, 1)]; y = sq_tower(add, "choir towers", tw, 6.2, 0, [(14.0, LAN(14.0, 1, 1.4)), (12.0, LAN(12.0, 1, 1.6)), (11.0, LAN(11.0, 2, 1.0))], t=1.1, pin=(.9, 2.6, 3.4), about="and two beside the choir"); add("choir spires", spire(2.7, 22.0, y, tw, None, .12, (.6, 1.8, 2.6)))


# ================================================================ NICE
NC = fit(21.0, 9.6, bays=7, bayLen=6.0, naveW=10.0, aisleW=4.8, pierT=1.3, aisleT=1.2, crossA=4, arm=3.0, roofPitch=54, apse=5, transeptRose=True, aisleWin=2.4, pierR=.85, frontH=25.0, towerW=8.2, towerH=16.5, towerBays=1, pinnacleKinds=[{"h": 2.0, "s": 3.0, "gablets": .5, "crockets": 2}], portalGables=True, **STAIR,
         front={"h": [9.6, 10.6], "portal": [3.6, 4.0], "sidePortal": [2.4, 3.4], "towerOut": .6, "mid": rose(8.4, 5.3), "towerMid": lancets(2, 1.3, .9, 1.6, 6.6), "gallery": lancets(5, .8, .5, .8, 2.8), "towerGallery": lancets(3, 1.0, .6, .8, 2.8), "belfry": {"width": 1.5, "gap": 1.0, "pier": 1.1}, "buttress": [[0, 20, 1.3], [20, 38, .8]], "courses": [9.6, 20.2, 25.0], "gable": 8.0, "doors": {"below": 2.0}})
def nice(add, P, A):
    F = Front(NC); pins(add, "tower pinnacles", 1.6, 6.0, 7.0, [(s * F.side + a * 3.3, F.top, F.tz + b * 3.5) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)]); fleche(add, A, 5.0, 14.0, 1.6, 3.6)


SL, LEAD, TIL, CU = ("roofs/slate", "slate"), ("roofs/sheet metal", "lead"), ("roofs/beaver tail", "tile-red"), ("roofs/sheet metal", "copper"); INS = W("#ddd4be", "#cfc6af", "#e7dfcd", "#b4aa91"); BR, RED = W("#a55f45", "#95533b", "#b67156", "#7a412c"), W("#b0684c", "#a05a40", "#c07a5d", "#854832"); WHT = W("#e5dfd2", "#d9d2c3", "#eeeae0", "#c5bdac")
GOLD, GREY = W("#d8bc86", "#c9ac76", "#e4cb99", "#b0945f"), W("#c6bda6", "#b7ae97", "#d4ccb7", "#9a917b"); brick = lambda P, *own: [{"parts": ["church", "west front", "west gable", "west aisle walls", "towers", *own], "side": "out", "surface": "wall", "pattern": "stone/brick", "palette": P}]
ALL = {
    "st-barbara": ("St Barbara's Church, Kutna Hora", BA, barbara, fin(GREY, INS, roof=SL, ground=ground(w=18, e=10, n=6, s=6, wide=7), glass="paris", rules=[{"parts": ["tent roofs", "tent roofs tips"], "pattern": "roofs/slate", "palette": "slate"}]),
        "ST BARBARA'S at Kutna Hora in Bohemia (1388-1905), paid for by the silver miners, whose saint she is, and outside the abbey's leave: Peter Parler's son Jan began it, Matthias Rejsek vaulted the choir, Benedikt Ried the nave; miners and minters are painted on the chapel walls. World Heritage. WELL KNOWN: five aisles, no transept, no towers, two rows of flyers round the choir, three tents. ESTIMATED: bays of 6.2 m, the vault (30 m), the tents' height. NOT BUILT: the upper church over the inner aisles." + OSM),
    "palma-cathedral": ("Palma Cathedral (La Seu)", PM, palma, fin(GOLD, W("#dcc79c", "#cdb78b", "#e7d5af", "#b59f74"), roof=LEAD, glass="chartres"),
        "LA SEU, the cathedral of Palma on Mallorca (1229-1601), on the sea wall over the harbour, in the golden stone of Santanyi. James I vowed it in a storm on the way to conquer the island. WELL KNOWN: the nave 44 m high, one of the highest of all Gothic, on pillars so thin that nave and aisles are one room; the rose over the royal chapel, 12.6 m across (in February and November the morning sun throws it onto the west wall under the other one). ESTIMATED: bays of 8.4 m, the aisles' height, the fins. NOT BUILT: the chapels between the fins, Gaudi's canopy, Barcelo's wall of clay." + OSM),
    "barcelona-cathedral": ("Barcelona Cathedral", BC, barcelona, fin(GREY, W("#b9ab8d", "#aa9c7e", "#c8bb9f", "#938668"), roof=LEAD, ground=ground(w=12, e=3, n=5, s=2), glass="paris"),
        "THE CATHEDRAL OF BARCELONA (1298-1420), of the Holy Cross and Saint Eulalia, martyred at thirteen, for whom thirteen white geese live in its cloister. Catalan Gothic: broad, low-roofed, its aisles nearly as high as the nave. WELL KNOWN: the two bell towers of 53 m, the front and the lantern's spire (70 m) of 1887-1913. ESTIMATED: bays of 7.4 m, the vault (26 m). NOT BUILT: the cloister and its geese, the choir stalls with the arms of the Golden Fleece." + OSM),
    "kosice-cathedral": ("St Elisabeth's Cathedral, Kosice", KO, kosice, fin(GREY, INS, roof=("roofs/beaver tail", ["#a5553a", "#c79a45", "#5d6e4c", "#8a4631", "#b8643f"]), glass="cologne", rules=[{"parts": ["Sigismund's helm"], "pattern": "roofs/sheet metal", "palette": "copper"}]),
        "ST ELISABETH'S, the cathedral of Kosice in Slovakia (c. 1380-1508), one of the easternmost great churches of the Gothic, under a roof of coloured tiles. WELL KNOWN: Sigismund's tower of 59 m and Matthias's, never finished; the royal double stair; the prince Ferenc Rakoczi buried in the crypt. MEASURED: 60 by 36 m. ESTIMATED: bays of 7 m, the vault (24 m), the storeys. NOT BUILT: the high altar of 48 panels, St Michael's chapel and Urban's tower beside it." + OSM),
    "st-johns-s-hertogenbosch": ("St John's Cathedral, 's-Hertogenbosch", HB, hertogenbosch, fin(W("#cfc6b0", "#c0b7a0", "#dcd4c0", "#a39a84"), INS, roof=SL, glass="cologne", rules=[{"parts": ["west tower", "west tower 2", "west tower 3"], "side": "out", "surface": "wall", "pattern": "stone/brick", "palette": BR}]),
        "ST JOHN'S at 's-Hertogenbosch (c. 1380-1525), the richest Gothic church of the Netherlands; Hieronymus Bosch belonged to the brotherhood that met in it and lived round the corner. Ninety-six little stone men ride astride its flying buttresses, and since 2010 one of them, an angel, has a mobile telephone. WELL KNOWN: 115 m long, five aisles, the brick west tower of 73 m. ESTIMATED: bays of 6.4 m, the vault (27 m), the storeys. NOT BUILT: the riders on the flyers, the tower's carillon. (Plan from printed measures.)"),
    "uppsala-cathedral": ("Uppsala Cathedral", UP, uppsala, fin(BR, WHT, roof=CU, glass="chartres", rules=[{"parts": ["west spires", "west spires tips", "west spires north", "west spires north tips"], "pattern": "roofs/sheet metal", "palette": "copper"}, *brick(BR)]),
        "UPPSALA CATHEDRAL (c. 1272-1435), the tallest church of the Nordic countries: French in plan, Baltic in its brick. Etienne de Bonneuil came from Paris in 1287 to work on it with his companions. Kings of Sweden were crowned here; Eric the Saint, Gustav Vasa and Linnaeus lie in it. WELL KNOWN: 118.7 m long and as high. ESTIMATED: bays of 6.4 m, the vault (27 m), the towers' storeys; the spires as Helgo Zettervall left them in the 1880s. NOT BUILT: the Vasa chapel." + OSM),
    "frombork-cathedral": ("Frombork Cathedral", FB, frombork, fin(RED, WHT, roof=TIL, ground=ground(w=12, e=10, n=8, s=8), glass="cologne", rules=brick(RED, "west brick gable", "east brick gable", "west gable piers", "east gable piers", "corner turrets", "east aisle walls", "east wall", "south porch")),
        "FROMBORK CATHEDRAL on the Vistula Lagoon (1329-88), on a hill with a wall round it: Nicolaus Copernicus was a canon here from 1510, wrote the book that set the earth turning, and was buried under the floor in 1543; his bones were found in 2005. WELL KNOWN: a brick hall about 90 m long with a turret at every corner. ESTIMATED: bays of 7 m, the vault (16.6 m); nave and choir are made one length, the real choir is narrower. NOT BUILT: the walled hill, the bell tower with its pendulum." + OSM),
    "neuer-dom-linz": ("New Cathedral, Linz", LZ, linz, fin(GREY, INS, roof=SL, ground=ground(w=12, e=8, n=5, s=4), glass="cologne"),
        "THE NEW CATHEDRAL OF LINZ (St Mary's, 1862-1924), by Vincenz Statz of the cathedral works at Cologne: the largest church of Austria by the people it holds, 20,000. In it the windows tell the history of Upper Austria. WELL KNOWN: 130 m long, the tower 134.8 m. ESTIMATED: bays of 6.8 m, the vault (30 m), the storeys. NOT BUILT: the crypt, the chapels' altars." + OSM),
    "marktkirche-wiesbaden": ("Market Church, Wiesbaden", MW, wiesbaden, fin(W("#a8553f", "#984a35", "#b86650", "#7c3a28"), W("#e0d3bb", "#d2c5ac", "#eadfca", "#bbae94"), roof=SL, glass="cologne", rules=brick(W("#a8553f", "#984a35", "#b86650", "#7c3a28"), "west tower", "west tower 2", "west tower 3", "west octagon", "front side towers", "front side towers 2", "front side towers 3", "choir towers", "choir towers 2", "choir towers 3")),
        "THE MARKET CHURCH in Wiesbaden (Carl Boos, 1853-62), the cathedral of Nassau's Protestants: the first building in the duchy all of bare brick, every pinnacle moulded and burnt, and so red that it glows. WELL KNOWN: five towers, the great one 98 m. ESTIMATED: bays of 5.4 m, the vault (20 m), the lesser towers. NOT BUILT: the white marble Christ and evangelists in the choir." + OSM),
    "notre-dame-nice": ("Basilica of Notre-Dame, Nice", NC, nice, fin(WHT, W("#e6ddca", "#d8cfbb", "#f0e9d9", "#c1b7a1"), roof=SL, glass="paris"),
        "NOTRE-DAME DE NICE (Louis Lenormand, 1864-68), the town's largest church, put up just after Nice came to France, in a Gothic that says so: after Angers, in white stone among palms and Italian shutters. WELL KNOWN: two square towers of 65 m, the rose of the Assumption. ESTIMATED: bays of 6 m, the vault (21 m), the storeys." + OSM),
}
if __name__ == "__main__":
    run(ALL, "gothic_europe.py"); [AROUND[k]() for k in sys.argv[1:] or ALL if k in AROUND]
