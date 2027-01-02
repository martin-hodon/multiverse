#!/usr/bin/env python3
"""HEIDELBERGER SCHLOSS AS THE RUIN IT IS: assets/architecture/heidelberg-castle.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/heidelberg-castle.json): every building, tower and wall of the inner castle on its outline, and the heights tagged there (the gate tower 52 m, the Friedrichsbau 34, the Dicker Turm 30,
the English Building 28, the walls left of the Ludwigsbau 16 and of the Ottheinrichsbau 26). WELL KNOWN: the Ottheinrichsbau (1556-1559), three storeys of paired windows between half columns, sixteen statues in
niches, roofless since the lightning of 1764; the Friedrichsbau (1601-1607) with sixteen princes, rebuilt 1897-1903; the Great Tun (1751), 7 m high and 8.5 long, in the cellar house; the Dicker Turm, 28 m across
with walls of 7 m, and the Krautturm with walls of 6.5 m, both blown up by the French in 1689 and 1693, a third of the Krautturm lying whole in the moat; the columns of the well hall from Charlemagne's palace at Ingelheim.
ESTIMATED: storeys, bays, the broken walls' tops, the moat's depth (16 m). NOT BUILT: the rooms of the roofed houses but for the cellar house, the Zeughaus and the Karlsschanze on the slope, the garden's terraces.

THE FRAME: the survey's (x east, z south) moved 60 m west; y 0 the moat's bed, the court at 16.   python3 code/tools/archgen/heidelberg.py"""
import math, random
from castlekit import PI, Q, ngon, ptd, seg
from geom import inside_pt
from kit import Doc, FLAT, ROUND, r4
from massing import Mass, edges, fine, ground, line_dist, on_path, poly_dist, row, statue
from meshkit import Mesh

NAME = "heidelberg-castle"; C = 16.0
D = Doc(); K = Mass(D, lambda x, z: (x - 60, z))

# ------------------------------------------------------------------------------------------------ the ground: the castle's spur, the moat, the gun garden, the garden side
COURT = [(25, -2), (22, -27), (-3, -22.5), (-4.5, -36), (16, -49.5), (25, -54.5), (24, -62), (57, -79.5), (66, -62), (94, -71), (106.5, -66), (123, -37), (124, -23), (128, -20), (136, 15), (122, 27), (77, 43), (77, 53), (62, 53), (62, 47), (40, 47), (38, 41), (32, 14)]
GUNS = [(-27, -15), (-.5, -14.5), (21, 90), (-23, 90), (-25, 40), (-25, 20)]                            # the Stueckgarten
WAY = [(-45, 128, 0), (-10, 122, 3.6), (30, 113, 8.2), (58, 103, 12.2), (68, 92, 14.8), (68.6, 82, 16), (69, 72, 16)]
GARDEN = [(-23, 74), (19, 74), (47, 72), (82, 71), (90, 62), (140, 56), (140, 84), (60, 90), (-23, 90)]
RIM = 4.3                                                                                              # (the court's ground keeps more than a cell's diagonal back from the walls that hold it; paving and floors cover the step)
deep = lambda p, P: inside_pt(p, P) and min(line_dist(p, [a, b]) for a, b in edges(P)) > RIM
def hill(x, z):
    p = (x, z)
    if deep(p, COURT) or deep(p, GUNS): return C
    w = math.sin(x * .13 + z * .11) + .6 * math.sin(z * .21 - x * .17); d, g, s = poly_dist(p, COURT), poly_dist(p, GUNS), poly_dist(p, GARDEN); r, yr = on_path(p, WAY)
    y = max(1.0 if 0 < x < 62 and z > -20 and d < 30 else 0, 6.5 * math.exp(-d / 12) * (z < 0 or x > 125), 7 * math.exp(-g / 9) * (x < 3 or z > 79))
    y = max(y, (C - .9 * s) if z > 71 or x > 84 and z > 55 else C - 3.2 * s, 0) + .5 * w * min(1, s / 6) * (y > .5)
    return max(0, min(max(y, yr - .7 * max(0, r - 3.2)), yr + .8 * max(0, r - 3.2)) if r < 14 else y)
def kind(x, z, steep):
    p = (x, z); return "court" if inside_pt(p, COURT) and min(line_dist(p, [a, b]) for a, b in edges(COURT)) > RIM - 1 else "rock" if steep > 1.15 and z < 62 else "grass"
G = ground(K, "hill", (-51, -111, 174, 141), 3.0, hill, kind, ledge=1.8, abouts={"grass": "the moat's bed and the slopes of the Koenigstuhl's foot", "court": "the castle's court"})
for n, p in D.parts.items():
    if p.get("type") == "terrain": p["origin"] = [p["origin"][0] - 60, p["origin"][1]]                 # (the grid is laid in the survey's frame)
K.ribbon("garden way", fine(WAY, 3.5), 4.6, .1, about="the way up to the castle garden")

# ------------------------------------------------------------------------------------------------ the gate: bridge, tower, the south wall
foot = C + 1
K.mass("bridge", [(65.9, 53), (72.3, 53), (72.3, 73), (65.9, 73)], 10.2, C + .05, "the stone bridge over the moat", "dressed", walked=True)
for z in (58.5, 66.5): K.mass(f"bridge pier {int(z)}", [(66.1, z - 1.3), (72.1, z - 1.3), (72.1, z + 1.3), (66.1, z + 1.3)], 0, 10.4)
for s, x in (("west", 66.05), ("east", 72.15)): K.mass(f"bridge parapet {s}", [(x - .2, 53), (x + .2, 53), (x + .2, 73), (x - .2, 73)], C, C + 1.05, role="dressed")
T = [(61.8, 40), (76.9, 40), (76.9, 53), (61.8, 53)]
for s, a, b in (("west", 61.8, 67.3), ("east", 71, 76.9)): K.mass(f"gate tower {s}", [(a, 40), (b, 40), (b, 53), (a, 53)], 0, C + 7, "THE GATE TOWER (1531-1541), the one tower the French could not blow up, 52 m high" if s == "west" else None)
for z, nm in ((52, "front"), (41, "back")): K.wall(f"gate arch {nm}", (67.3, z), (71, z), 2.0, C - 3, C + 7, [dict(at=0, width=3.2, sill=3.05, springing=6.0, head=ROUND, glass=False)])
K.mass("gate passage", [(67.2, 39.5), (71.1, 39.5), (71.1, 53.2), (67.2, 53.2)], C - 2.5, C + .05, role="floor", walked=True)
K.portcullis("portcullis", (67.3, 49.5), (71, 49.5), C + 3.9)
slit = row(.9, 2.2, 1.7, every=6.5, end=2.6, surround={"head": False})
K.house("gate tower", T, C + 7, [8, 9, 9, 8], [None, slit, slit, row(1.3, 2, 2.6, ROUND, 4.4, 2.2, surround={"head": False})], foot=0, t=1.2, roof=("hip", 50), over=.5)
K.add("gate giants", statue(3.0).part(at=K.spots((61.8, 53), (76.9, 53), [-3.1, 3.1], C + 3.6, .55)), "the two giants in armour over the gate, and the lions between", "dressed"); K.add("gate giants' corbels", Mesh().box(0, -.1, 1.2, 1.3, -.5, 0).part(at=K.spots((61.8, 53), (76.9, 53), [-3.1, 3.1], C + 3.6, .5)), None, "dressed")
K.add("gate tower lantern", Mesh().lathe([(1.5, 0), (1.5, 2.4), (2.0, 2.5), (1.5, 3.4), (.5, 4.4), (.12, 5.6), (.05, 7.2)], 8).part(at=[[r4(69.35 - 60), C + 7 + 34 + 6.4, 46.5, 0]]), "the lantern on its roof", "roof")
inner = lambda *a, **k: K.rampart(*a, **{"t": 1.6, "breast": 1.1, "strip": 7.6, **k})
inner("south wall east", [(77, 42.6), (121.5, 27)], C, 0, COURT, about="the walls over the moat"); inner("south wall west", [(61.8, 47.5), (40, 47)], C, 0, COURT); inner("west zwinger wall", [(32.5, 42), (30.5, 14.5), (25, -2), (21.5, -27)], C, 0, COURT)
inner("east zwinger wall", [(127.6, -20), (136, 15)], C, 0, COURT)
inner("gun garden wall", [(-22.5, 78), (-24.5, 40), (-25, 20), (-26.5, -14)], C, 2, GUNS, guns=6, about="the STUECKGARTEN, where the electors' cannon stood"); inner("gun garden east wall", [(-1, -14), (18.5, 77)], C, 0, GUNS)

# ------------------------------------------------------------------------------------------------ the towers
def tower(name, c, r, top, n=20, t=3.0, y0=0.0, win=None, about=None, ruin=None, roof=("flat",), foot=0, **kw):
    P = ngon(c, r, n); st = kw.pop("st", None) or [top - y0]; K.house(name, P, y0, st, win or [None] * len(st), foot=foot, t=t, roof=roof, about=about, courses=True, **kw)
    if ruin: K.raise_houses(); K.jagged(f"{name} broken top", ngon(c, r - t / 2, n), t * .96, top, *ruin, closed=True, seed=n)
tower("bell tower", (94.3, -80), 8.4, C + 7, t=3, st=[11, 12], win=[row(.5, 7, .7, us=[0]), row(1.0, 6, 1.6, us=[0])], about="the GLOCKENTURM on the north-east corner, heightened four times")
tower("bell tower crown", (94.3, -80), 7.7, C + 19, n=8, t=1.6, y0=C + 7, st=[6, 6], win=[row(1.5, 1.6, 2.8, us=[-1.5, 1.5], surround={"head": False})] * 2, ruin=(.2, 1.6))
tower("apothecary tower", (130.6, -29.6), 9.4, C + 1, t=3, st=[17], win=[row(.6, 8, .9, us=[0])], about="the APOTHEKERTURM: a gun tower below, rooms of 1600 above")
tower("apothecary tower rooms", (130.6, -29.6), 8.8, C + 14.5, n=8, t=1.4, y0=C + 1, st=[4.7, 4.5, 4.3], win=[row(1.2, 1.2, 2.1, us=[-1.7, 1.7], surround={"head": False})] * 3, ruin=(.2, 1.4))
tower("seltenleer", (36.2, 47), 5.2, C + 6, t=2.4, st=[C + 6], about="SELTENLEER, 'seldom empty': the prison tower", ruin=(.2, 1.8))


def burst(name, c, R, r, a0, a1, top, seed, about, gaps=(), n=26):
    """a round tower torn open: its wall from the angle a0 to a1 (degrees from +z toward +x), its top broken; the two ends ragged"""
    q = random.Random(seed); M = Mesh(); h = 0
    for i in range(n):
        u, v = (math.radians(a0 + (a1 - a0) * (i + k) / n) for k in (0, 1)); e = min(i, n - 1 - i) / 5; h = h + q.uniform(-1.6, 1.6); h = max(-4, min(1.0, h)); y = top + h - max(0, 1 - e) ** 1.3 * top * .55; ri = r + q.uniform(0, 1.2) * (e < 1)
        f = lambda a, d: (c[0] - 60 + d * math.sin(a), c[1] + d * math.cos(a))
        M.rings([[(f(a, d)[0], yy, f(a, d)[1]) for a, d in ((u, R), (v, R), (v, ri), (u, ri))] for yy in (-.5, y)])
    K.add(name, M.part(), about)
    return lambda a, d, y: [r4(c[0] - 60 + d * math.sin(math.radians(a))), y, r4(c[1] + d * math.cos(math.radians(a))), r4(math.radians(a))]
W1 = burst("dicker turm", (-19, -27.2), 14.3, 7.4, -62, 115, 29, 5, "the DICKER TURM (1533), 28 m across, its walls 7 m thick, blown up in 1689: the half toward the town is gone")
W2 = burst("krautturm", (132.4, 27), 12.4, 6.0, 78, 352, 24, 8, "the KRAUTTURM, the 'burst tower', its vaults laid open by the French mine of 1693", n=34)
hole = Mesh().box(0, 0, 1.3, .5, 0, 2.0); K.add("gun tower holes", hole.part(at=[W1(a, 14.15, y) for a in (-40, -10, 20, 50, 80) for y in (9.0, 18.5)] + [W2(a, 12.25, y) for a in (100, 135, 170, 205) for y in (7, 14.5)]), "their windows and gun holes", "dark")
fr = Mesh().box(-.8, 0, .28, .6, -.2, 2.2).box(.8, 0, .28, .6, -.2, 2.2).box(0, 0, 1.9, .6, 2.2, 2.5).box(0, 0, 1.9, .7, -.45, -.2); K.add("gun tower frames", fr.part(at=[W1(a, 14.15, y) for a in (-40, -10, 20, 50, 80) for y in (9.0, 18.5)] + [W2(a, 12.25, y) for a in (100, 135, 170, 205) for y in (7, 14.5)]), None, "dressed")
M = Mesh(); p = lambda a, d, y: (d * math.sin(a), y, d * math.cos(a))                                   # the fragment: its wall fallen outward as one piece
M.rings([[p(a, d, y + .5 * math.sin(a * 9 + d)) for d, y in ((12.4, -1), (6.2, -1), (6.2, 12.5), (12.4, 14.5))] for a in [math.radians(-5 + 10 * k) for k in range(8)]])
V = M.V; k = math.radians(24); ax = math.radians(30); u = (math.sin(ax), math.cos(ax)); M.V = [(x + u[0] * (4.5 + y * math.sin(k)), y * math.cos(k) - ((x * u[0] + z * u[1]) - 12) * math.sin(k) * .55 - 1.0, z + u[1] * (4.5 + y * math.sin(k))) for x, y, z in V]
K.add("krautturm fragment", M.part(at=[[72.4, 0, 27, 0]], cantilever=True), "a third of its wall, slid into the moat in one piece")

# ------------------------------------------------------------------------------------------------ the roofed houses
sur = {"head": False}; two = {"tracery": {"style": "bars", "cols": 2, "rows": 2, "bar": .12}}
FA, FB = (51.3, -37.2), (73, -48.5); FP = [(44.4, -50.2), (66, -61.5), FB, FA]                          # the Friedrichsbau: front FA-FB to the court, its back over the terrace
pair = [-9.6, -7.4, -3.2, -1.0, 1.0, 3.2, 7.4, 9.6]; lit = lambda w, s, h, hd=FLAT, **k: row(w, s, h, hd, us=pair, **{**two, "surround": {"pediment": "alternate"}, **k})
fr_ = [row(1.9, 1.9, 4.4, ptd(.55), us=[-8.5, -2.1, 2.1, 8.5], tracery=2, surround=sur), lit(1.25, 1.1, 2.9), lit(1.25, 1.0, 2.7), lit(1.2, .9, 2.3)]
K.house("friedrichsbau", FP, C, [7.0, 5.0, 4.7, 4.3], fr_, foot=foot, t=1.2, roof=("hip", 52, (1, 3)), about="THE FRIEDRICHSBAU (1607) of Johannes Schoch: the electors' forefathers, sixteen of them, in four rows on its front, the chapel below; burnt in 1764, its rooms made new in 1900")
PIER = [-5.3, 0, 5.3]; PIER4 = [-11.3, -5.3, 5.3, 11.3]; out = [FA, FB]; back = [FP[1], FP[0]]
def gable(w, h):
    """a Renaissance gable in three storeys, scrolled at its edges"""
    M = Mesh(); y = 0
    for k, (a, b) in enumerate(((1, .78), (.66, .5), (.38, .16))):
        hh = h * (.38, .34, .28)[k]; M.rings([[(-w * f / 2, yy, d), (w * f / 2, yy, d), (w * g / 2, yy + hh * .55, d), (w * g / 2, yy + hh, d), (-w * g / 2, yy + hh, d), (-w * g / 2, yy + hh * .55, d)] for d in (-.35, .35) for f, g, yy in ((a, b, y),)])
        M.box(0, 0, w * b + .5, 1.0, y + hh - .28, y + hh)
        for s in (-1, 1): M.lathe([(.22, y + hh), (.12, y + hh + .5), (.2, y + hh + .7), (.02, y + hh + 1.9)], 6, x=s * w * b / 2)
        y += hh
    return M
for nm, L in (("court", out), ("river", back)):
    K.add(f"friedrichsbau gables {nm}", gable(8.6, 10.5).part(at=K.spots(*L, [-6.1, 6.1], C + 21, -.55)), "its double gables, strapwork and obelisks" if nm == "court" else None, "dressed")
    K.add(f"friedrichsbau gable windows {nm}", Mesh().box(0, 0, 1.1, .3, 1.2, 3.1).box(-1.9, 0, 1.0, .3, 1.2, 3.1).box(1.9, 0, 1.0, .3, 1.2, 3.1).box(0, 0, 1.0, .3, 5.0, 6.7).part(at=K.spots(*L, [-6.1, 6.1], C + 21, -.27)), None, "dark")
    K.add(f"friedrichsbau dormers {nm}", Mesh().box(0, 0, 8.0, 6.0, 0, 1.0, .98, .9).rings([[(-3.6, .5, d), (3.6, .5, d), (.5, 9.3, d), (-.5, 9.3, d)] for d in (-3.2, 3.2)]).part(at=K.spots(*L, [-6.1, 6.1], C + 20.95, -4.1)), None, "roof")
    for k, (y, h) in enumerate(((C + .0, 7.0), (C + 7, 5.0), (C + 12, 4.7), (C + 16.7, 4.3))):
        K.add(f"friedrichsbau piers {nm} {k + 1}", Mesh().box(0, 0, 1.5, .7, 0, .9).box(0, -.05, 1.2, .5, .9, h - .7).box(0, 0, 1.5, .8, h - .7, h - .1).part(at=K.spots(*L, PIER4, y, .22)), "pilasters of the orders, storey over storey" if k == 0 and nm == "court" else None, "dressed")
for k, y in enumerate((C + 1.9, C + 8.3, C + 13.2, C + 17.8)):
    K.add(f"ancestors {k + 1}", statue(2.15).part(at=K.spots(*out, PIER4, y, .95)), "THE SIXTEEN ANCESTORS from Charlemagne to Friedrich IV" if k == 0 else None, "statue"); K.add(f"ancestors' brackets {k + 1}", Mesh().box(0, -.1, .95, 1.0, -.35, 0).part(at=K.spots(*out, PIER4, y, .8)), None, "dressed")
K.add("friedrichsbau cornices", Mesh().box(0, 0, 24.6, .9, 0, .35).part(at=K.spots(*out, [0], C + 6.95, .2) + K.spots(*out, [0], C + 11.95, .2) + K.spots(*out, [0], C + 16.65, .2) + K.spots(*out, [0], C + 20.75, .25) + K.spots(*back, [0], C + 20.75, .25)), None, "dressed")
K.wall("altan gate", (47.6, -35.3), (51.3, -37.2), 1.0, C, C + 5, [dict(at=0, width=2.6, sill=.05, springing=2.4, head=ROUND, glass=False, surround=sur)], "the passage through to the terrace", "dressed")

K.house("koenigssaal", [(26, -38), (41, -46), (59, -14), (43.5, -6.3)], C, [9.0], [row(2.2, 2.0, 4.6, every=5.2, end=2.2, **two, surround=sur)], foot=foot, t=1.2, roof=("hip", 48), doors=[((53.5, -23.8), 2.2, 3.4, ROUND, None)], about="the FRAUENZIMMERBAU, of which the King's Hall on the ground floor is left, roofed again in 1934")
K.house("library building", [(25, -1.5), (45.5, -7), (49.3, 9), (31, 14.8)], C, [6.5, 5.5, 5.5], [row(2.0, 1.6, 3.4, every=5.6, end=2, **two, surround=sur)] * 3, foot=foot, t=1.2, roof=("hip", 24), about="the BIBLIOTHEKSBAU, its walls out on the moat")
K.add("library oriel", Mesh().lathe([(.3, 4.2), (1.0, 5.2), (1.9, 6.4), (1.9, 12.4), (2.1, 12.5), (2.1, 12.8), (.05, 15.4)], 8).part(at=K.spots((49.3, 9), (45.5, -7), [0], C, .3)), "its Gothic oriel on the court", "dressed"); K.add("library oriel windows", Mesh().box(0, 0, .9, .1, 8.0, 11.4).part(at=[[a[0] + 1.77 * math.sin(a[3] + d), a[1], a[2] + 1.77 * math.cos(a[3] + d), r4(a[3] + d)] for a in K.spots((49.3, 9), (45.5, -7), [0], C, .3) for d in (-PI / 4, 0, PI / 4)]), None, "dark")
K.house("ruprechtsbau", [(49.3, 6.5), (61, 3), (68, 34.8), (55.3, 37)], C, [5.6, 5.0], [row(1.7, 1.5, 2.6, every=4.6, end=1.8, **two, surround=sur), row(1.7, 1.2, 2.5, every=4.6, end=1.8, **two, surround=sur)], foot=foot, t=1.2, roof=("hip", 50), doors=[((64.4, 18.5), 2.0, 3.6, ptd(.5), None)], about="the RUPRECHTSBAU (about 1400), the oldest house of the court, two angels with a wreath over its door")
K.house("oekonomiebau", [(83.4, 13.2), (124, 2.2), (126.2, 16), (88, 29.6)], C, [4.0, 3.6], [row(1.5, 1.2, 2.1, every=4.4, end=1.6, **two, surround=sur)] * 2, foot=foot, roof=("hip", 46), doors=[((102, 8.2), 1.8, 2.8, ROUND, None)], about="the OEKONOMIEBAU: bakehouse, butchery and kitchen")
K.house("soldatenbau", [(79.2, 19), (84, 18), (87, 29), (82.3, 30.2)], C, [3.8, 3.4], [row(1.0, 1.1, 1.7, every=3.4)] * 2, foot=3, roof=("hip", 44))
bh = K.sub((80.4, 14.9), K.line((77.3, 11.2), (82.3, 10.1))[2]); bh.mass("well hall floor", [(-3, -4), (3, -4), (3, 4), (-3, 4)], C - .5, C + .1, "THE WELL HALL: its granite columns stood in Charlemagne's palace at Ingelheim", "floor", walked=True)
K.add("well hall columns", Mesh().lathe([(.38, 0), (.38, .2), (.28, .3), (.25, 3.0), (.4, 3.35), (.4, 3.5)], 10).part(at=[[r4(bh.m(x, z)[0]), C + .1, r4(bh.m(x, z)[1]), 0] for x, z in ((-2.6, -3.6), (2.6, -3.6), (-2.6, 0), (2.6, 0), (-2.6, 3.4), (2.6, 3.4))]), None, "dressed"); bh.mass("well hall beam", [(-3, -4), (3, -4), (3, 4), (-3, 4)], C + 3.6, C + 4.3, role="dressed")
bh.gable("well hall roof", (0, -4), (0, 4), 6.2, C + 4.3, 42); K.add("well", {"type": "prism", "plan": {"sides": 12, "radius": 1.15, "well": {"radius": .85, "sides": 12}}, "height": .95, "railing": False, "at": [[r4(bh.m(0, 0)[0]), C + .1, r4(bh.m(0, 0)[1]), 0]]}, None, "dressed")

# ------------------------------------------------------------------------------------------------ the burnt houses, open to the sky
bare = dict(glass=False); O4, O1 = (88, -56), (104.5, -25.5); OP = [O4, (106.8, -65.6), (123, -36.8), O1]; FL = C + 1.5
ways = [-13.9, -11.0, -7.4, -4.5, 4.5, 7.4, 11.0, 13.9]; ten = [-13.9, -11.0, -7.4, -4.5, -1.45, 1.45, 4.5, 7.4, 11.0, 13.9]
cross = lambda w, s, h, us, ped: row(w, s, h, us=us, glass=False, tracery={"style": "bars", "cols": 2, "rows": 2, "bar": .16}, surround={"pediment": ped} if ped else {"head": "cornice"})
K.house("ottheinrichsbau", OP, FL, [6.2, 5.6, 5.0], [row(1.5, 1.6, 2.8, every=5, end=2.6, glass=False, surround=sur)] * 3, foot=18.5, t=1.3, hall=True, roof=("none",), blind={0}, faces={3: [cross(1.5, 1.3, 3.1, ways, "triangular"), cross(1.5, 1.0, 2.9, ten, None), cross(1.4, .9, 2.6, ten, None)]}, doors=[(((O4[0] + O1[0]) / 2, (O4[1] + O1[1]) / 2), 2.4, 4.0, ROUND, None)],
        about="THE OTTHEINRICHSBAU (1556-1559), the first great palace of the Renaissance north of the Alps: struck by lightning in 1764 and roofless since, the sky in its windows")
front = [O4, O1]; cols = [-16.3, -9.2, -2.75, 2.75, 9.2, 16.3]; nich = [-12.45, -5.95, 5.95, 12.45]
for k, (y, h) in enumerate(((FL, 6.2), (FL + 6.2, 5.6), (FL + 11.8, 5.0))):
    K.add(f"ottheinrichsbau pilasters {k + 1}", (Mesh().box(0, 0, 1.0, .6, 0, 1.0).box(0, -.06, .78, .48, 1.0, h - .95).box(0, 0, 1.05, .6, h - .95, h - .55) if k == 0 else Mesh().box(0, 0, 1.0, .6, 0, .9).lathe([(.4, .9), (.34, 1.1), (.3, h - 1.3), (.46, h - .7), (.46, h - .55)], 10, z=.02)).part(at=K.spots(*front, cols, y, .25)), "its front: rusticated pilasters, then half columns, an entablature to each storey" if k == 0 else None, "facade")
    K.add(f"ottheinrichsbau entablature {k + 1}", Mesh().box(0, 0, 34.0, .7, h - .55, h - .2).box(0, .1, 34.3, 1.0, h - .2, h + .02).part(at=K.spots(*front, [0], y, .2)), None, "facade")
    K.add(f"virtues {k + 1}", statue(1.8).part(at=K.spots(*front, nich, y + 1.7, .42)), "the statues in its niches: Joshua, Samson, Hercules and David, the Virtues, and the planets over them" if k == 0 else None, "statue")
    K.add(f"niches {k + 1}", Mesh().box(0, 0, .95, .8, 1.35, 1.7).box(-.5, -.1, .14, .5, 1.7, 3.7).box(.5, -.1, .14, .5, 1.7, 3.7).box(0, 0, 1.2, .8, 3.7, 4.0).part(at=K.spots(*front, nich, y, .3)), None, "facade")
K.add("ottheinrichsbau portal", Mesh().box(-1.75, 0, .7, .8, 0, 4.1).box(1.75, 0, .7, .8, 0, 4.1).box(0, 0, 4.6, 1.0, 4.35, 4.9).box(0, -.1, 2.6, .7, 4.9, 6.9).box(0, 0, 3.0, .9, 6.9, 7.15).part(at=K.spots(*front, [0], FL, .3)), "its portal, a triumphal arch with the builder's portrait over it", "facade"); K.add("portal atlantes", statue(3.0).part(at=K.spots(*front, [-1.75, 1.75], FL + 1.1, .85)), None, "statue"); K.add("portal plinths", Mesh().box(0, 0, 1.0, 1.1, 0, 1.1).part(at=K.spots(*front, [-1.75, 1.75], FL, .75)), None, "facade")
f = K.sub(((O4[0] + O1[0]) / 2, (O4[1] + O1[1]) / 2), K.line(O4, O1)[2])                               # (x along the front, z out to the court)
f.mass("portal landing", [(-2.2, 0), (2.2, 0), (2.2, 3.0), (-2.2, 3.0)], C - 1, FL + .05, "the double stair to the portal", "dressed", walked=True)
for s in (-1, 1): f.flight(f"portal stair {'south' if s > 0 else 'north'}", (s * (2.2 + 9 * .32), 1.7), (0, 1.7), 2.6, C, FL + .05, run=.32, rise=.175, role="dressed")
mid = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
K.wall("ottheinrichsbau inner wall", mid(mid(O4, O1, .04), mid(OP[1], OP[2], .04), .55), mid(mid(O4, O1, .96), mid(OP[1], OP[2], .96), .55), .9, FL, FL + 7.5, [dict(at=a, width=1.8, sill=.05, springing=2.6, head=ROUND, glass=False) for a in (-10, 0, 10)])

ES = [(-4.3, -36), (16, -49.5), (24.6, -34.3), (-3, -23)]
K.house("english building", ES, C, [7.6, 6.6], [row(1.7, 1.6, 4.4, every=3.6, end=1.8, glass=False, tracery={"style": "bars", "cols": 2, "rows": 3, "bar": .16}, surround=sur)] * 2, foot=foot, t=1.5, hall=True, roof=("none",), blind={3}, doors=[((20.3, -41.9), 2.0, 3.0, ROUND, None)], about="the ENGLISH BUILDING (1612-1619), built for Elizabeth Stuart on the old rampart, two rows of tall windows and nothing behind them")
K.house("hall of mirrors", [(73.1, -52.3), (69.4, -60), (100, -73.6), (105.6, -66.2)], C, [5.8, 5.6, 4.6], [row(1.6, 1.2, 2.9, every=5, end=2.2, glass=False, surround=sur)] * 3, foot=foot, t=1.2, hall=True, roof=("none",), blind={0, 2}, doors=[((80, -55.3), 2.0, 3.2, ROUND, None)], about="the GLAESERNER SAALBAU (1549), named for the Venetian mirrors of its hall")
LG = [(74.2, -48.2), (87.3, -54.1)]; e = K.line(*LG)[3]
for k in range(3):
    y = C + [0, 5.0, 9.6][k]; h = [5.0, 4.6, 4.2][k]; K.wall(f"loggia {k + 1}", LG[1], LG[0], .9, y, y + h, [dict(at=a, width=2.5, sill=.05 if k == 0 else 1.0, springing=2.7 if k == 0 else 2.3, head=ROUND, glass=False, surround=sur) for a in (-5.0, -1.7, 1.7, 5.0)], "its arcades on the court, three storeys" if k == 0 else None, "dressed")
    if k: a, b = LG; n = (e[1], -e[0]); K.mass(f"loggia floor {k}", [a, b, (b[0] + n[0] * 3.4, b[1] + n[1] * 3.4), (a[0] + n[0] * 3.4, a[1] + n[1] * 3.4)], y - .35, y - .02, role="floor")
LU = [(106.3, -21), (117.6, -26.6), (124.4, 1.8), (113.2, 4.2)]
K.house("ludwigsbau", LU, C, [5.2, 5.0, 4.6], [row(1.6, 1.2, 2.7, every=4.8, end=2, glass=False, surround=sur)] * 3, foot=foot, t=1.2, hall=True, roof=("none",), blind={0, 2}, doors=[((109.5, -9), 1.9, 3.0, ptd(.4), None), ((121, -12.4), 1.5, 2.6, ROUND, None)], about="the LUDWIGSBAU (1524), half of it pulled down for the Ottheinrichsbau")
K.house("ludwigsbau stair tower", ngon((104.6, -23.6), 3.3, 8), C, [5.4, 5.4, 5.4, 5.0], [row(.8, 1.5, 1.8, us=[0])] * 4, foot=foot, t=.7, roof=("hip", 58), about="the eight-sided stair tower in the court's corner")

FS = [(16.3, -49.6), (25.4, -54.4), (33.4, -41.8), (24.7, -34.8)]
K.house("cellar house", FS, C, [8.6, 4.2], [None, row(1.3, 1.1, 1.9, every=3.4, **two)], foot=foot, t=1.0, hall=True, roof=("gable", 50), crow=True, blind={2, 3}, faces={0: [row(1.9, 2.4, 4.6, ptd(.5), us=[-2.4, 2.4], tracery=2)]}, doors=[((30.2, -46.8), 2.2, 3.2, ROUND, "castle"), ((20.5, -42.2), 2.0, 3.0, ROUND, None)], about="the FASSBAU, the cellar house, for the Great Tun")
K.raise_houses()
J = lambda n, P, t, y, s, lo=.3, hi=2.6: K.jagged(f"{n} broken top", [(a[0] + (G_[0] - a[0]) * t / 2 / math.dist(a, G_) * 1.35, a[1] + (G_[1] - a[1]) * t / 2 / math.dist(a, G_) * 1.35) for G_ in [(sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4)] for a in P], t * .9, y, lo, hi, closed=True, seed=s)
J("ottheinrichsbau", OP, 1.3, FL + 16.8, 3, .1, 1.5); J("english building", ES, 1.5, C + 14.2, 4); J("hall of mirrors", [(73.1, -52.3), (69.4, -60), (100, -73.6), (105.6, -66.2)], 1.2, C + 16, 5); J("ludwigsbau", LU, 1.2, C + 14.8, 6, .2, 3.4)

# ------------------------------------------------------------------------------------------------ the terrace over the town, the Great Tun, the court's basin
AL = [(24.3, -62), (57, -79.3), (66, -62), (41, -48.9), (33.6, -41.8), (25.1, -54.6)]
K.mass("altan", AL, -1, C + .05, "THE ALTAN, the terrace over the town and the Neckar, on vaults", walked=True); K.add("altan arches", Mesh().box(0, 0, 3.6, .3, 0, 7.5).lathe([(1.8, 0), (1.8, .01)], 8).part(at=K.spots((57, -79.3), (24.3, -62), [-14, -8.4, -2.8, 2.8, 8.4, 14], 3.0, .0)), None, "dark")
for nm, L in (("north", [(25.5, -61.9), (55.8, -78)]), ("east", [(57, -77.6), (64.6, -62.9)]), ("west", [(24.8, -60.5), (25.9, -56)])): K.battlement(f"altan parapet {nm}", L, C + .05, closed=False, h=0, t=.5, breast=1.1)
K.add("altan kiosks", Mesh().box(0, 0, 3.4, 3.4, -17, .2).box(0, 0, 3.0, 3.0, .2, 4.2).box(0, 0, 3.6, 3.6, 4.2, 4.6).part(at=[[r4(x - 60), C, z, .49] for x, z in ((24.3, -62.6), (57.4, -80))]), "the two oriel kiosks on its corners", "dressed"); K.add("altan kiosks' caps", Mesh().lathe([(1.9, 4.6), (2.1, 5.4), (1.5, 6.5), (.6, 7.2), (.5, 8.0), (.75, 8.4), (.1, 9.6), (.04, 11)], 8).part(at=[[r4(x - 60), C, z, .49] for x, z in ((24.3, -62.6), (57.4, -80))]), None, "roof")
K.add("altan kiosks' windows", Mesh().box(0, 1.5, .9, .12, 1.3, 3.2).box(0, -1.5, .9, .12, 1.3, 3.2).box(1.5, 0, .12, .9, 1.3, 3.2).box(-1.5, 0, .12, .9, 1.3, 3.2).part(at=[[r4(x - 60), C, z, .49] for x, z in ((24.3, -62.6), (57.4, -80))]), None, "dark")
t = K.sub(mid(mid(FS[0], FS[1], .5), mid(FS[3], FS[2], .5), .50), K.line(FS[0], FS[1])[2]); a = K.line(mid(FS[0], FS[1], .5), mid(FS[3], FS[2], .5))[2]; c = t.m(0, 0); B = Mesh()
n = 28; rr = [(-4.1, 2.75), (-4.1, 2.95), (-3.2, 3.15), (-1.5, 3.3), (0, 3.35), (1.5, 3.3), (3.2, 3.15), (4.1, 2.95), (4.1, 2.75)]
B.rings([[(x, 4.1 + r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)] for x, r in [(-3.9, 2.7)] + rr + [(3.9, 2.7)]]); tun = [[r4(c[0]), C + .05, r4(c[1]), r4(a)]]
K.add("great tun's bed", Mesh().box(-2.8, 0, .6, 5.2, 0, 1.3).box(0, 0, .6, 5.2, 0, 1.1).box(2.8, 0, .6, 5.2, 0, 1.3).part(at=tun), None, "timber")
K.add("great tun", B.part(at=tun), "THE GREAT TUN (1751): 130 oaks, 220,000 litres, 8.5 m long and 7 high, a dancing floor on its back", "timber"); H = Mesh()
for x, r in ((-3.9, 3.02), (-3.3, 3.16), (-2.6, 3.24), (-1.7, 3.31), (1.7, 3.31), (2.6, 3.24), (3.3, 3.16), (3.9, 3.02)): H.rings([[(x + d, 4.1 + (r + q) * math.cos(2 * PI * i / n), (r + q) * math.sin(2 * PI * i / n)) for i in range(n)] for d, q in ((-.12, -.05), (-.12, .07), (.12, .07), (.12, -.05))], caps=False, loop=True)
K.add("great tun's hoops", H.part(at=tun), None, "iron"); K.add("great tun's arms", Mesh().box(3.96, 0, .16, 2.4, 3.2, 5.4).box(3.96, 0, .18, 1.5, 5.4, 6.1).part(at=tun), "the elector Karl Theodor's monogram on its front", "gilt")
K.add("dancing floor", Mesh().box(0, 0, 6.4, 4.6, 7.42, 7.6).part(at=tun), None, "timber")
K.add("court basin", {"type": "prism", "plan": {"sides": 8, "radius": 4.9, "well": {"radius": 4.4, "sides": 8}}, "height": .75, "railing": False, "at": [[31.5, C - .3, -8.3, 0]]}, "the octagonal basin in the court", "dressed"); K.add("court basin water", {"type": "prism", "plan": {"sides": 8, "radius": 4.45}, "height": .3, "railing": False, "at": [[31.5, C - .1, -8.3, 0]]}, None, "water")

R = K.roles; g = lambda r: R.get(r, []); RED = ["#96695a", "#845a4c", "#a67a69", "#704c40"]; FINE = ["#aa7767", "#9b6a5a", "#b88878", "#8a5d4f"]
D.first(g("ground rock") + g("ground grass") + g("ground court"))
K.write(NAME, "Heidelberg Castle", era="1693-today", region="Germany, Palatinate",
        about=("HEIDELBERGER SCHLOSS, the most famous ruin in Germany, red Neckar sandstone on the slope over the town: seat of the Counts Palatine from about 1300, blown up by the French in 1689 and 1693, struck by lightning in 1764 and then left. One comes over the bridge and through the gate tower (52 m) into the court. Round it: the Ruprechtsbau (about 1400), the library, the King's Hall, "
               "the Friedrichsbau (1607) with its sixteen forefathers, whole again; and roofless, the sky in their windows, the arcades of the Hall of Mirrors, the Ottheinrichsbau (1559), the Ludwigsbau and the English Building. At the corners the burst towers: the Dicker Turm with half its seven-metre wall, the Krautturm with a third of it lying in the moat. A passage leads to the Altan, the terrace over the Neckar, and to the cellar house with the Great Tun. "
               "The burnt houses and the cellar house can be entered. Storeys, bays and the broken edges are estimated; the other rooms, the slope's outworks and the garden are left out. Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/heidelberg.py, on massing.py)"),
        signature=["ottheinrichsbau", "friedrichsbau", "krautturm", "krautturm fragment", "dicker turm", "gate tower", "great tun", "altan"], railing={"type": "iron", "height": .95},
        finish_about="Heidelberg Castle: red Neckar sandstone, rough in the walls and dressed in the fronts, slate roofs.", stone={"color": RED[0], "accent": RED[1], "pat": "rubble"},
        rules=[{"parts": g("ground grass"), "pattern": "materials/grass", "palette": "lawn", "scale": 3}, {"parts": g("ground rock"), "pattern": "stone/rock face", "palette": ["#8a5b4a", "#77503f", "#9a6a57", "#5f4233"], "scale": 2.4}, {"parts": g("ground court") + g("road") + g("paving"), "pattern": "floors/sampietrini", "palette": ["#9d8f80", "#8c7f71", "#ab9d8e", "#786c60"], "scale": 1.6, "moss": False},
               {"parts": g("floor"), "surface": "floor", "pattern": "floors/flagstones", "palette": ["#a98a78", "#987a69", "#b89a88", "#84695a"]}, {"parts": g("roof"), "pattern": "roofs/slate", "palette": "slate"}, {"parts": g("lead"), "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": g("dark"), "color": "#2c2321", "accent": "#221b19", "pat": "plain"},
               {"parts": g("timber"), "pattern": "timber/boards", "palette": "oak"}, {"parts": g("iron"), "color": "#3a3836", "accent": "#2c2b29", "pat": "plain"}, {"parts": g("gilt"), "color": "#b08d3c", "accent": "#8d6f2c", "pat": "plain"}, {"parts": g("water"), "color": "#3c5a55", "accent": "#2f4a46", "pat": "plain"}, {"parts": g("statue"), "color": "#c9ab94", "accent": "#b3957f", "pat": "plain"},
               {"parts": ["cellar house"], "side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": "plaster-white", "moss": False},
               {"parts": g("facade") + g("dressed") + ["ottheinrichsbau", "friedrichsbau"], "pattern": "stone/ashlar", "palette": FINE}, {"pattern": "stone/rubble", "palette": RED, "moss": True}])
