# FRANCE'S OTHER GOTHIC CATHEDRALS (2027-01-01), a table on minster.py (the great ones: notre_dame.py, cathedrals.py, cathedrals_gothic.py):
#   beauvais-cathedral  the tallest vault ever built, 48 m -- over a choir that never got its nave      coutances-cathedral  a spire on every tower, a lantern of eight sides
#   bayeux-cathedral    Norman towers under Gothic spires, a copper crown      orleans-cathedral  Gothic begun in 1601: two towers ending in round crowns
#   troyes-cathedral    five aisles and one tower         tours-cathedral   Gothic below, Renaissance domes on top        bordeaux-cathedral  one broad nave, its spires at the side, its tower apart
#   poitiers-cathedral  a hall of three even naves, a flat east end      saint-ouen   Rouen's abbey: the crowned lantern    sees-cathedral  two spires on props
#   vannes-cathedral    granite, a round chapel of the Renaissance       quimper-cathedral  granite spires, King Gradlon between them, a choir that bends
#     python3 code/tools/archgen/french_cathedrals.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south. MEASURED, WELL KNOWN and ESTIMATED: in each `about`.
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from minster import *
from monument import rails
import greatchurch as GC
T = lambda w, s, h, x=0, n=4, **k: {**win(w, s, h, x, **k), "tracery": n}
D0 = lambda w, s: win(w, 0, s, glass=False); ARC = lambda w, s, h, x=0, **k: {"at": x, "width": w, "sill": s, "springing": h, "head": SEMI, **k}
corners = lambda F, P, a=.9: [(s * F.side + p * (P["towerW"] / 2 - a), F.top, F.tz + q * ((P["towerBays"] * P["bayLen"] + 3) / 2 - a)) for s in (-1, 1) for p in (-1, 1) for q in (-1, 1)]
two = lambda F: [(s * F.side, F.tz) for s in (-1, 1)]


# ================================================================ BEAUVAIS
BV = flatfront(fit(47.5, 20.0, bays=5, bayLen=8.2, naveW=13.6, aisleW=12.6, aisles=2, flyerStages=2, pierT=1.8, aisleT=1.6, crossA=0, arm=7.0, roofPitch=56, apse=7, chapels={"deep": 2.2}, transeptRose=True, aisleWin=3.6, pierR=1.1, lights=4, shaft=.3,
               pinnacleKinds=[{"h": 4.0, "s": 5.6, "gablets": .5, "crockets": 3}]), D0(3.4, 4.0), T(5.0, 24.0, 34.0))
def beauvais(add, P, A):
    F = Front(BV); V = levels(BV); zc = zcross(BV); end_wall(add, BV, 1, [], about="WHERE THE NAVE SHOULD BEGIN: the crossing walled up, for good as it turned out", buttress=False); A["parts"].pop("west gable"); A["build"].remove("west gable")
    # the one bay of the nave that was begun, and the wall put before it
    w, d, h = 18.8, 7.0, V["wall"] - .1; z = F.z + d / 2 - .02; add("stump of the nave", {"type": "enclosure", "plan": {"rect": [w, d]}, "thickness": 1.5, "height": r4(h), "openings": [], "interior": True, "faces": {"0": [{"h": 30.0, "openings": [D0(2.8, 3.6) | {"at": 5.0}]}, {"openings": [T(3.2, 2.0, 11.0)]}], "2": [D0(3.4, 4.0)]}, "at": [at(0, 0, z)], "_about": "THE ONE BAY of the nave ever begun, shut with a bare wall in 1605: behind it the tallest choir there is, before it nothing"})
    add("stump roof", {"type": "roof", "form": "gable", "width": w, "length": d, "pitch": 54, "overhang": .2, "at": [at(0, r4(h), z)]}); M = Mesh()
    for q in (-1, 1): M.box(q * (w / 2 + .9), z + d / 2 - 1.2, 2.0, 2.4, 0, h * .55, 1.0, .9).box(q * (w / 2 + .7), z + d / 2 - 1.2, 1.6, 2.0, h * .55 - .02, h * .9).lathe([(1.2, h * .9 - .02), (0, h * .9 + 4.0)], 4, q * (w / 2 + .7), z + d / 2 - 1.2)
    add("stump buttresses", M.part())
    # the Basse-Oeuvre, the old cathedral, standing on in the nave's place, a little to the north
    w, l, h, x0, z = 9.8, 30.0, 14.6, -10.0, F.z + d + .6 + 15.0; aw = 5.2; us = (-12, -7.2, -2.4, 2.4, 7.2, 12); up = [{"h": 6.6, "openings": [ARC(3.0, 0, 3.4, x, glass=False) for x in us]}, {"openings": [ARC(1.1, 2.6, 4.6, x) for x in us]}]; B = lambda q: x0 + q * (w / 2 + aw / 2 - .02)
    add("Basse-Oeuvre", {"type": "enclosure", "plan": {"rect": [w, l]}, "thickness": .9, "height": h, "openings": [], "interior": True, "faces": {"0": [{"h": 6.0, "openings": [ARC(2.0, 0, 2.8, glass=False)]}, {"openings": [ARC(1.9, .8, 3.8)]}], "1": up, "3": up}, "at": [at(x0, 0, z)], "_about": "THE BASSE-OEUVRE, the cathedral of about 990, small stones and brick: three bays of it stand where the nave was to come, and now never will"})
    add("Basse-Oeuvre roof", {"type": "roof", "form": "gable", "width": w, "length": l, "pitch": 46, "overhang": .2, "at": [at(x0, h, z)]}); g = Mesh(); GC.bars(g, [(-w / 2, h), (0, h + w / 2 * 1.04), (w / 2, h)], .5, l / 2 - .2, l / 2 + .3); GC.bars(g, [(0, h + .6), (0, h + 3.2)], .3, l / 2, l / 2 + .2); GC.bars(g, [(-.8, h + 2.3), (.8, h + 2.3)], .3, l / 2, l / 2 + .2); add("Basse-Oeuvre gable cross", g.part(at=[at(x0, 0, z)]))
    for s, n in ((-1, "north"), (1, "south")):
        add(f"Basse-Oeuvre {n} aisle", {"type": "enclosure", "plan": {"rect": [aw, l - .4]}, "thickness": .8, "height": 6.4, "openings": [], "interior": True, "faces": {"1" if s > 0 else "3": [ARC(1.0, 2.4, 4.2, x) for x in us], "3" if s > 0 else "1": [ARC(3.0, 0, 3.4, x, glass=False) for x in us], "0": [ARC(1.0, 2.2, 3.8)]}, "at": [at(B(s), 0, z)]})
        add(f"Basse-Oeuvre {n} aisle roof", {"type": "roof", "form": "shed", "width": r4(aw + .2), "length": l - .4, "pitch": 24, "at": [at(B(s), 6.4, z, 0 if s < 0 else math.pi)]})
    add("Basse-Oeuvre altar", {"type": "box", "width": 2.0, "length": .9, "height": 1.0, "at": [at(x0, 0, z - l / 2 + 3.0)]}); add("Basse-Oeuvre benches", {"type": "box", "width": 3.0, "length": .45, "height": .48, "at": [at(x0 + q * 2.1, 0, z - 6 + k * 1.5) for q in (-1, 1) for k in range(10)]})
    cloister(add, -34.6, z, 25.0, 28.0, walk=3.0, h=3.8, bay=3.2, door=[(0, 6.0)], tracery=2, about="THE CANONS' CLOISTER on the north of the old church")
    b = F.body / 2 + BV["arm"]; turrets(add, "transept turrets", [(s * (b + .6), zc + q * (BV["bayLen"] + 1.2)) for s in (-1, 1) for q in (-1, 1)], 2.0, V["wall"] + 2.0, 7.0, "the stair turrets of Martin Chambiges's transept fronts (1500-48)")
    for q in (-1, 1): GC.arm_front(add, BV, V, q, zc, n=4, about="THE SOUTH FRONT, Martin Chambiges's, where the nave should have had one: the way in, Flamboyant from the doorstep to the gable" if q > 0 else None)
    # the iron ties that hold the choir's piers together: from pier to pier round the choir, at two heights, and across the aisles under the flyers
    B_ = []; zE = -BV["bays"] * BV["bayLen"] / 2; a = (BV["naveW"] + BV["pierT"]) / 2; r1 = a + (BV["aisleW"] + (BV["pierT"] + BV["aisleT"]) / 2) / 2; r2 = 2 * r1 - a + 1.5
    at_ = lambda r: [(-r, zE + 8.2 * k) for k in (2, 1)] + [(-r * math.cos(t), zE - r * math.sin(t)) for t in (math.pi * k / 7 for k in range(8))] + [(r, zE + 8.2 * k) for k in (1, 2)]
    for r, ys in ((r1, (33.0, 37.4)), (r2, (27.0, 32.8))): L = at_(r); B_ += [[a_[0], y, a_[1], b_[0], y, b_[1]] for a_, b_ in zip(L, L[1:]) for y in ys]
    for p, q in zip(at_(r1), at_(r2)): B_.append([p[0], 32.0, p[1], q[0], 32.0, q[1]])
    add("iron ties", {**rails(B_, .05), "_about": "THE IRON TIES from pier to pier round the choir, part of it since the Middle Ages: taken off in the 1960s, put back in haste when the piers began to swing in the gales"})
    fleche(add, A, 9.0, 15.0, 2.2, 4.3, about="a small fleche of lead. The stone and timber tower of 153 m put up here in 1569 was the tallest thing on earth for four years; it came down on Ascension Day 1573")


def beauvais_court(S):
    """the paved court before the south front, its planes and benches"""
    x1 = S.x1; z = 12.3; S.pave("south court", [(x1 - 3, z - 15), (x1 - 3, z + 15), (S.sx1, z + 15), (S.sx1, z - 15)], "sand", about="the paved court before the south front"); S.cut([(x1 - 6, z - 9), (x1 - 6, z + 9), (x1, z + 9), (x1, z - 9)])
    S.trees("court planes", "plane", 11, [(x1 + 20, z + u) for u in (-13, 13)], pits=1.7); S.benches([(x1 + 17, z + u, -Q) for u in (-9, 9)]); S.lamps([(x1 + 12, z + u, 0) for u in (-8, 8)])


# ================================================================ COUTANCES
CO = fit(21.8, 9.8, bays=10, bayLen=6.6, naveW=9.6, aisleW=9.9, aisles=2, flyerStages=1, pierT=1.5, aisleT=1.3, crossA=6, arm=5.8, roofPitch=48, apse=7, chapels={"deep": 1.4}, transeptRose=False, aisleWin=2.6, pierR=.9, frontH=25.0, towerW=10.4, towerH=17.0, lantern=5.95,
         front={"h": [10.4, 9.4], "portal": [4.4, 4.4], "sidePortal": [2.4, 3.4], "towerOut": .3, "mid": T(6.0, .9, 4.2, n=6), "towerMid": lancets(2, 1.5, 1.6, 1.0, 6.0, glass=False), "gallery": lancets(7, .8, .45, .7, 3.2), "towerGallery": lancets(2, 1.5, 1.6, .7, 3.0), "belfry": {"width": 1.6, "gap": 1.5, "pier": 1.3}, "buttress": [[0, 10.4, 1.7], [10.4, 25, 1.2], [25, 42, .8]], "courses": [10.4, 19.8, 25.0], "doors": {"below": 1.4}})
def coutances(add, P, A):
    F = Front(CO); V = levels(CO); z = F.z; zc = zcross(CO); hw = CO["towerW"] / 2; L = F.L / 2; y = F.top; D2 = (CO["bayLen"] + 3) / 2; xo = F.body / 2
    octagon(add, "north octagon", -F.side, y, F.tz, 4.0, 9.0, "THE WEST TOWERS, 78 m, drawn up in shafts like organ pipes", w=1.5); octagon(add, "south octagon", F.side, y, F.tz, 4.0, 9.0, w=1.5); add("west spires", spire(3.9, 25.5, y + 9.0, two(F), None, .2, (.8, 2.0, 3.0)))
    tq = corners(F, CO, 1.1); turrets(add, "spire turrets", [(x, v) for x, _, v in tq], 1.05, 12.0, 10.0, "the slender turrets round each spire's foot, the stairs in them", y=y); S_ = Mesh(); [S_.lathe([(.1, y + .3), (.1, y + 11.6)], 5, x + 1.1 * math.cos(a), v + 1.1 * math.sin(a)) for x, _, v in tq for a in (math.pi * k / 4 for k in range(8))]; add("turret shafts", S_.part())
    for nm, x, w, sp, n, g in (("north door", -F.side, 2.4, 3.4, 2, (6.0, 4.8)), ("middle door", 0, 4.4, 4.4, 4, (9.0, 9.0)), ("south door", F.side, 2.4, 3.4, 2, (6.0, 4.8))): GC.portal(add, nm, x, z, w, sp, n, .4, gable=g, curved=False, saints=False, about="the great door under its gable, its figures gone since the Revolution" if not x else None)
    M = Mesh(); N = Mesh()                                                                          # all upright: lancets and shafts from the ground to the belfries, a gallery across
    for q in (-1, 1):
        GC.lights(M, *sorted((q * 3.5, q * (F.inner - .15))), 11.0, 19.4, z, 2, .18, .5, False)
        for y0, y1, n in ((7.9, 10.0, 7), (20.0, 24.7, 7)): GC.lights(M, q * F.side - 3.1, q * F.side + 3.1, y0, y1, z, n, .16, .45, False)
        for dx, dz, yaw, hw_, rows in ((0, D2, 0, 3.0, ((25.4, 41.0),)), (q * hw, 0, q * Q, D2 - 1.0, ((1.0, 9.8), (10.9, 19.3), (20.2, 24.7), (25.4, 41.0))), (-q * hw, 0, -q * Q, D2 - 1.2, ((27.0, 41.0),)), (0, -D2, math.pi, hw - 1.2, ((27.0, 41.0),))):
            for y0, y1 in rows:
                m = Mesh(); k = max(4, round(hw_ * 2 / .8))
                for i in range(k + 1): u = -hw_ + 2 * hw_ * i / k; (abs(u) > 2.9 or y1 < 40 or abs(u) < .5) and m.lathe([(.17, y0), (.11, y0 + .3), (.11, y1 - .5), (.19, y1 - .15)], 6, u, .12)
                GC.bars(m, [(-hw_, y1), (hw_, y1)], .3, -.03, .35); GC.onto(N, m, q * F.side + dx, F.tz + dz, yaw)
    GC.lights(M, -F.inner + .15, F.inner - .15, 20.2, 24.7, z + .1, 11, .16, .5, False); add("west front lace", {**M.part(), "_about": "the gallery across the front between the towers, and lancets under it"}); add("west towers' shafts", {**N.part(), "_about": "shaft beside shaft up every side: the verticals Normandy loved"}); GC.openrail(add, "front rail", [[(-F.inner, z - .3), (F.inner, z - .3)]], 25.0, 1.2)
    for q in (-1, 1): GC.arm_front(add, CO, V, q, zc, n=3, flame=False, saints=False)
    y = V["wall"] - .4; octagon(add, "lantern", 0, y, zc, 7.2, 13.0, "THE LANTERN ('le Plomb'), 57 m: eight sides of windows over the crossing, open to the floor. 'Who was the sublime madman who dared to throw such a monument into the air?' said Vauban", g=1, w=2.1); octagon(add, "lantern crown", 0, y + 13.0, zc, 6.4, 9.0, w=1.9, g=1); A["parts"]["lantern"]["build"] = ["walls"]; A["parts"]["lantern crown"]["build"] = ["walls"]; K, N8 = Mesh(), lambda r, y_, o=math.pi / 8: [(r * math.cos(o + k * Q / 2), y_, zc + r * math.sin(o + k * Q / 2)) for k in range(8)]
    K.rings([N8(r, v) for r, v in ((6.95, y + 12.6), (6.95, y + 13.02), (5.3, y + 13.02), (5.3, y + 12.6))], caps=False, loop=True); add("lantern gallery", {**K.part(), "_about": "the ring between the lantern's two storeys"})
    VL, RB = Mesh(), Mesh(); arc = [(5.75 * math.cos(u * Q / 6), y + 18.6 + 3.3 * math.sin(u * Q / 6)) for u in range(6)] + [(.25, y + 21.95)]; VL.rings([N8(r, v) for r, v in arc] + [N8(.25, y + 22.3), N8(6.0, y + 22.3), N8(6.0, y + 18.6)]); add("lantern vault", {**VL.part(kind="vault"), "_about": "THE LANTERN'S VAULT of eight cells, 41 m over the floor"})
    for k in range(8):
        a = math.pi / 8 + k * Q / 2; c_, s_ = math.cos(a), math.sin(a); RB.rings([[((r + e) * c_ - v * s_, h_, zc + (r + e) * s_ + v * c_) for e, v, h_ in ((.02, -.14, yy + .05), (.02, .14, yy + .05), (-.22, .1, yy - .2), (-.22, -.1, yy - .2))] for r, yy in arc[:-1] + [(.5, y + 21.9)]]); RB.lathe([(.2, y + 13.0), (.13, y + 13.4), (.13, y + 18.2), (.24, y + 18.6)], 6, 5.62 * c_, zc + 5.62 * s_)
        RB.lathe([(.22, V["crown"] - 3.0), (.14, V["crown"] - 2.5), (.14, y + 12.4), (.24, y + 12.7)], 6, 6.22 * c_, zc + 6.22 * s_)
    add("lantern ribs", RB.part())
    tl = [(a * 6.1, zc + b * 6.1) for a in (-1, 1) for b in (-1, 1)]; turrets(add, "lantern turrets", tl, 1.5, 22.5, 6.0, "its four stair turrets", y=r4(y)); add("lantern roof", {"type": "dome", "sides": 8, "radius": 6.5, "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": 5.5}, "at": [at(0, y + 22.0, zc, math.pi / 8)], "standsOn": ["lantern crown"]})
    R = Mesh(); [R.lathe([(.2, y0), (.13, y0 + .4), (.13, y1 - .5), (.22, y1)], 6, r * math.cos(a) , zc + r * math.sin(a)) for y0, y1, r in ((y + 1, y + 12.8, 7.3), (y + 13.4, y + 21.8, 6.5)) for k in range(8) for a in (math.pi / 8 + k * Q / 2 - .09, math.pi / 8 + k * Q / 2, math.pi / 8 + k * Q / 2 + .09)]; add("lantern shafts", R.part())
    GC.openrail(add, "lantern rail", [[(6.5 * math.cos(a), zc + 6.5 * math.sin(a)) for a in (math.pi / 8 + k * Q / 2 for k in range(9))]], y + 21.95, 1.1); turrets(add, "choir turrets", [(q * (CO["naveW"] / 2 + 1.3), -L - .8) for q in (-1, 1)], 1.3, V["wall"] + 3.0, 6.5, "the two turrets at the choir's round end")
    zl = -L - xo - 1.2; pl = [(-4.6, zl + 2.4), (-4.6, zl - 8.0), (-2.2, zl - 11.4), (2.2, zl - 11.4), (4.6, zl - 8.0), (4.6, zl + 2.4)]; w_ = [T(1.9, 3.0, 7.0, n=2)]                     # the axial chapel
    add("Lady chapel", {"type": "enclosure", "plan": {"points": [[r4(a), r4(b)] for a, b in pl]}, "thickness": .9, "height": 10.0, "openings": [], "glass": True, "interior": True, "faces": {"5": [D0(5.0, 5.0)], "0": [*(T(1.9, 3.0, 7.0, u, 2) for u in (-3.0, 1.2)), win(1.1, 0, 2.1, 3.6, glass=False)], "1": w_, "2": w_, "3": w_, "4": [T(1.9, 3.0, 7.0, u, 2) for u in (-1.2, 3.0)]}, "at": [at(0, 0, 0)], "_about": "THE LADY CHAPEL, built out behind the choir in the 14th century"})
    add("Lady chapel roof", {"type": "roof", "outline": [[r4(a), r4(b)] for a, b in pl[::-1]], "pitch": 50, "overhang": .2, "at": [at(0, 10.0, 0)]}); B_ = Mesh(); [B_.box(q * x, v, 1.1, 1.1, 0, 8.6).lathe([(.75, 8.55), (0, 11.4)], 4, q * x, v) for q in (-1, 1) for x, v in ((4.9, zl - 3.0), (4.9, zl - 8.2), (2.4, zl - 11.7))]; add("Lady chapel buttresses", B_.part())


# ================================================================ BAYEUX
BY = fit(22.6, 9.6, bays=12, bayLen=6.5, naveW=10.4, aisleW=5.8, pierT=1.7, aisleT=1.4, crossA=7, arm=6.0, roofPitch=52, apse=5, chapels={"deep": 2.2}, transeptRose=False, aisleWin=2.8, pierR=.95, arcadeRise=2.075, frontH=22.0, towerW=9.0, towerH=19.5,
         front={"h": [10.4, 9.0], "portal": [4.6, 4.4], "sidePortal": [3.2, 4.2], "towerOut": 2.5, "mid": T(5.6, .9, 4.0, n=6), "towerMid": [], "gallery": [], "belfry": {"width": 1.7, "gap": 1.0, "pier": 1.1}, "buttress": [[0, 10.4, 1.7], [10.4, 22, 1.1], [22, 41.5, .7]], "courses": [10.4, 19.4, 22.0], "gable": 7.0, "doors": {"below": 1.4}})
BY["front"]["towerMid"] = lancets(2, 1.3, 1.1, 1.6, 6.0, glass=False)
def bayeux(add, P, A):
    F = Front(BY); V = levels(BY); y = F.top; z = F.z; zc = zcross(BY); hw = BY["towerW"] / 2; L = F.L / 2; xo = F.body / 2
    add("west spires", spire(4.1, 33.5, y, two(F), "THE WEST TOWERS, Norman (c. 1070) up to the bells, their spires and the eight pinnacles at their feet of the 13th century, 75 m", .2, (1.1, 3.4, 4.6))); pins(add, "west tower pinnacles", 1.6, 4.4, 6.4, corners(F, BY, .8))
    # five gabled doors before the Norman front: three that open, two blind ones between them
    for nm, x, w, sp, n, g in (("north door", -F.side, 3.2, 4.2, 3, (7.6, 6.9)), ("middle door", 0, 4.6, 4.4, 4, (9.4, 9.2)), ("south door", F.side, 3.2, 4.2, 3, (7.6, 6.9))):
        GC.portal(add, nm, x, z, w, sp, n, .38, gable=g, curved=False, about={"north door": "THE FIVE GABLED DOORS (13th century) set before the Norman front: over this one the Passion, over the south one the Last Judgement", "middle door": "the great door, its saints hacked off in 1562 and never put back"}.get(nm), saints=nm != "middle door", h=1.6)
    B_ = Mesh(); [(GC.lights(B_, x - .62, x + .62, .5, 6.4, z, 1, .22, .5, False), GC.wimperg(B_, x, 5.9, 2.5, 3.4, z + .3, curved=False, crockets=4, foot=True)) for x in (-5.95, 5.95)]; add("blind doors' gables", B_.part())
    M = Mesh(); [GC.lights(M, *sorted((q * 3.3, q * (F.inner - .2))), 11.0, 19.0, z, 2, .18, .4) for q in (-1, 1)]; GC.lights(M, -F.inner + .2, F.inner - .2, 19.7, 21.7, z, 12, .15, .45, False); add("west front lace", {**M.part(), "_about": "the gallery of saints, bishops of Bayeux, over the great window"}); figs = [(-F.inner + 1 + (2 * F.inner - 2) * i / 9, 19.8, z + .25) for i in range(10)]; GC.figures(add, "bishops", figs, 1.45)
    N = Mesh(); D2 = (BY["bayLen"] + 3) / 2                                                         # the towers' Norman skin: blind round arches in rows, taller storey on storey
    for s in (-1, 1):
        for w_, dx, dz, yaw, rows in ((hw, 0, D2, 0, ((22.4, 27.4, 5), (27.9, 32.9, 4))), (D2, s * hw, 0, s * Q, ((11.0, 15.4, 7), (15.9, 20.6, 6), (22.4, 27.4, 5), (27.9, 32.9, 4))), (D2, -s * hw, 0, -s * Q, ((27.9, 32.9, 4),)), (hw, 0, -D2, math.pi, ((22.4, 27.4, 5), (27.9, 32.9, 4)))):
            for y0, y1, n in rows: GC.onto(N, GC.arcading(-w_ + 1.3, w_ - 1.3, y0, y1, n, .12), s * F.side + dx, F.tz + dz, yaw)
    add("west towers' arcades", {**N.part(), "_about": "the towers of Bishop Odo, William the Conqueror's half-brother: blind arches in rows"})
    for q in (-1, 1): GC.arm_front(add, BY, V, q, zc, n=4, flame=False, about="THE SOUTH DOOR, the life and murder of Thomas Becket of Canterbury over it" if q > 0 else "the north arm's front")
    c = crossing_tower(add, BY, V["wall"] - .6, [(13.0, lancets(3, 1.5, .8, 3.4, 10.0))], w=13.4, pin=(1.5, 4.4, 5.0), about="THE MIDDLE TOWER (1478), Flamboyant over Norman piers"); o = Mesh()
    for k in range(4): m = Mesh(); GC.lights(m, -5.9, 5.9, V["ridge"] + .3, c - 1.0, 6.7, 9, .16, .3); GC.onto(o, m, 0, 0, k * Q)
    octagon(add, "middle octagon", 0, c, zc, 5.6, 10.5, "its eight-sided storey", w=2.0); octagon(add, "middle crown", 0, c + 10.5, zc, 4.4, 7.0, w=1.5); g = c + 17.5; add("middle tower lace", o.part(at=[at(0, 0, zc)]))
    GC.openrail(add, "middle tower rail", [[(5.7 * math.cos(a), zc + 5.7 * math.sin(a)) for a in (math.pi / 8 + k * Q / 2 for k in range(9))]], c + 10.45, 1.1); pins(add, "middle tower pinnacles", 1.0, 2.4, 3.6, [(5.8 * math.cos(a), c + 9.6, zc + 5.8 * math.sin(a)) for a in (math.pi / 8 + k * Q / 2 for k in range(8))])
    add("middle dome", {"type": "dome", "sides": 8, "radius": 4.6, "thickness": .3, "head": {"profile": "pointed", "spread": .1}, "at": [at(0, g, zc, math.pi / 8)], "standsOn": ["middle crown"], "_about": "THE COPPER CAP of 1859, 77 m: an engineer, Flachat, first held the whole tower up on a frame while its four piers were built anew under it"}); octagon(add, "middle lantern", 0, g + 5.0, zc, 1.5, 3.6, w=.6); add("middle spirelet", spire(1.4, 6.0, g + 8.6, [(0, zc)], None, .1, (.4, .9, 1.4)))
    turrets(add, "choir turrets", [(q * (BY["naveW"] / 2 + 1.5), -L - .6) for q in (-1, 1)], 1.25, V["wall"] + 4.0, 7.0, "the two stair turrets that flank the choir's round end")
    # the chapter house beside the north tower, the old library of the chapter behind it, the sacristy by the north arm
    low = lambda nm, x0, x1, z0, z1, h, pitch, faces, about=None, along=False: (add(nm, {"type": "enclosure", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "thickness": .9, "height": h, "openings": [], "glass": True, "interior": False, "faces": faces, "at": [at((x0 + x1) / 2, 0, (z0 + z1) / 2)], **({"_about": about} if about else {})}),
        add(f"{nm} roof", {"type": "roof", "form": "gable", "width": r4(z1 - z0 if along else x1 - x0), "length": r4(x1 - x0 if along else z1 - z0), "pitch": pitch, "overhang": .2, "at": [at((x0 + x1) / 2, h, (z0 + z1) / 2, Q if along else 0)]}))
    x1 = -F.side - hw + .05; low("chapter house", x1 - 13.2, x1, z - 11.0, z - .6, 13.0, 50, {"0": [T(1.9, 7.2, 10.4, u, 2) for u in (-3.6, 0, 3.6)], "3": [T(1.9, 7.2, 10.4, u, 2) for u in (-2.6, 2.6)], "2": [T(1.9, 7.2, 10.4, u, 2) for u in (-3.6, 3.6)]}, "THE CHAPTER HOUSE (13th century), a maze in the tiles of its floor", True)
    CH = Mesh(); xm = x1 - 6.6; GC.lights(CH, x1 - 12.6, x1 - .8, 1.0, 5.8, z - .6, 7, .18, .35, False); add("chapter house blind arcade", CH.part()); add("chapter house buttresses", {"type": "box", "width": 1.0, "length": 1.1, "height": 11.4, "at": [at(x1 - 13.2 + u, 0, v) for u in (.5, 4.8, 8.4) for v in (z - .1, z - 11.5)]})
    low("sacristy", -xo - 14.8, -xo - 1.6, zc + 7.4, zc + 16.0, 11.0, 50, {"0": [win(1.6, 2.4, 5.6, u) for u in (-4, 0, 4)], "3": [T(2.2, 3.0, 7.0, 0, 3)]}, "the sacristy and treasury (13th century)", True); low("library of the chapter", -xo - 18.0, -xo - 5.0, zc + 24.0, zc + 32.4, 7.6, 48, {"0": [win(1.1, 1.6, 3.0, u) for u in (-4, 0, 4)], "2": [win(1.1, 1.6, 3.0, u) for u in (-4, 0, 4)]}, "the old library of the chapter", True)


def coutances_court(S):
    """two pollarded limes by the doors, a hedged lawn and old trees on the bishop's side"""
    S.trees("parvis limes", "linden", 9, [(q * 24, S.z1 + v) for q in (-1, 1) for v in (8, 17)], pits=1.7); S.benches([(q * 21.5, S.z1 + 12, -q * Q) for q in (-1, 1)]); S.lamps([(q * 11, S.z1 + 13, 0) for q in (-1, 1)]); S.trees("garden chestnuts", "chestnut", 12, [(S.sx1 - 8, S.sz0 + 10), (S.sx1 - 9, S.z0 + 22)]); S.trees("garden cedar", "cedar", 14, [(S.sx0 + 9, S.sz0 + 11)]); S.trees("garden hollies", "laurel", 4, [(S.sx0 + 7, S.z0 + 34), (S.sx0 + 7, S.z0 + 39)])


def bayeux_court(S):
    """the court north of the choir with its plane of 1797, the Tree of Liberty; lawns and yews behind the choir"""
    x, z = S.x0 - 1.0, S.z0 + 20.0; S.trees("Tree of Liberty", "plane", 24, [(x, z)], about="THE TREE OF LIBERTY, a plane set here in 1797, taller than the nave"); S.railing("tree's railing", [[(x + 2.6 * math.sin(a), z + 2.6 * math.cos(a)) for a in (math.pi * k / 6 for k in range(1, 13))]]); S.cut([(x + 3.4 * math.sin(math.pi * k / 6), z + 3.4 * math.cos(math.pi * k / 6)) for k in range(12)])
    S.benches([(x + 4.4 * math.sin(a), z + 4.4 * math.cos(a), a) for a in (.6, 2.2, 3.8, 5.4)]); S.trees("garden yews", "yew", 5, [(S.sx1 - 8, S.sz0 + 9), (S.sx1 - 13, S.sz0 + 7)]); S.trees("garden limes", "linden", 11, [(S.sx1 - 8, S.z0 + 30), (S.sx1 - 8, S.z0 + 42), (S.sx1 - 8, S.z0 + 54)])


# ================================================================ ORLEANS
OR = fit(31.6, 15.0, bays=16, bayLen=7.2, naveW=12.6, aisleW=11.4, aisles=2, flyerStages=2, pierT=1.6, aisleT=1.5, crossA=7, arm=5.0, roofPitch=54, apse=5, chapels={"deep": 2.4}, transeptRose=True, aisleWin=3.4, pierR=1.0, frontH=38.0, towerW=14.0, towerH=23.0,
         front={"h": [16.0, 14.0], "portal": [5.6, 7.4], "sidePortal": [4.8, 7.0], "towerOut": 0, "mid": rose(7.6, 6.8), "towerMid": rose(7.0, 6.8), "gallery": lancets(6, 1.1, .7, 1.0, 5.0), "towerGallery": lancets(5, 1.1, .8, 1.0, 5.0), "belfry": {"width": 2.6, "gap": 1.8, "pier": 1.5}, "buttress": [[0, 16, 2.2], [16, 38, 1.5], [38, 58, 1.0]], "courses": [16.0, 30.0, 38.0], "doors": {"below": 2.0}})
def orleans(add, P, A):
    F = Front(OR); y = F.top; jambs(add, F, [(0, 2.8), (-F.side, 2.4), (F.side, 2.4)], n=2, step=.8, scale=1.15); tw = two(F)
    [octagon(add, f"second storey {i + 1}", x, y, z, 5.9, 12.0, None if i else "THE TOWERS (finished 1793-1829), each storey slighter than the last", w=2.3) for i, (x, z) in enumerate(tw)]; add("storeys' turrets", {"type": "column", "radius": 1.25, "height": 13.0, "sides": 8, "at": [at(x + a * 5.2, y, z + b * 4.9, math.pi / 8) for x, z in tw for a in (-1, 1) for b in (-1, 1)]}); pins(add, "turret pinnacles", 1.5, 1.4, 2.4, [(x + a * 5.2, y + 12.98, z + b * 4.9) for x, z in tw for a in (-1, 1) for b in (-1, 1)])
    m = Mesh(); n = 16; R = 5.0                                                                     # the crowns: a round open colonnade with a cornice and finials
    for k in range(n): a = 2 * math.pi * k / n; m.lathe([(.34, 0), (.28, .3), (.26, 6.4), (.4, 6.9), (.4, 7.1)], 8, R * math.cos(a), R * math.sin(a)); m.lathe([(.3, 8.4), (.2, 9.2), (.0, 11.0)], 6, R * math.cos(a), R * math.sin(a))
    m.rings([[((R + d) * math.cos(2 * math.pi * i / 32), v, (R + d) * math.sin(2 * math.pi * i / 32)) for d, v in ((-.5, 7.0), (.5, 7.0), (.7, 7.9), (.7, 8.4), (-.5, 8.4))] for i in range(32)], caps=False, loop=True); m.lathe([(3.1, 0), (3.1, 7.5), (0, 7.5)], 16)
    add("crowns", {**m.part(at=[at(x, y + 12.45, z) for x, z in tw]), "_about": "THE CROWNS: two round open colonnades, such as no other Gothic towers wear"})
    fleche(add, A, 18.0, 46.0, 3.0, 5.0, about="THE FLECHE of 1858, 114 m, a copy of Amiens's made taller")


# ================================================================ TROYES
TR = fit(28.8, 12.6, bays=13, bayLen=6.6, naveW=11.6, aisleW=12.4, aisles=2, flyerStages=1, pierT=1.5, aisleT=1.4, crossA=8, arm=6.6, roofPitch=54, apse=5, chapels={"deep": 2.2}, transeptRose=True, aisleWin=3.2, pierR=.95, frontH=34.0, towerW=13.0, towerH=24.0,
         front={"h": [15.0, 13.4], "portal": [5.8, 6.6], "sidePortal": [4.8, 6.2], "towerOut": 1.4, "mid": rose(9.8, 7.0), "towerMid": lancets(2, 2.2, 1.0, 2.6, 7.4, glass=False), "gallery": [], "belfry": {"width": 2.4, "gap": 1.7, "pier": 1.5}, "buttress": [[0, 15, 2.6], [15, 28.4, 2.0], [28.4, 34, 1.3]], "courses": [15.0, 28.4, 34.0], "doors": {"below": 1.8}})
def troyes(add, P, A):
    F = Front(TR); y = F.top; z = F.z; q = TR["towerW"] / 2 - 1.1; bx = [-F.side - q, -F.side + q, F.side - q, F.side + q]
    for nm, x, w, sp, n, g in (("north door", -F.side, 4.8, 6.2, 3, (8.6, 8.6)), ("middle door", 0, 5.8, 6.6, 4, (10.6, 10.6)), ("south door", F.side, 4.8, 6.2, 3, (8.6, 8.6))):
        GC.portal(add, nm, x, z, w, sp, n, .4, gable=g, saints=False, deep=0, about="THE THREE DOORS (1507-46) by Martin Chambiges, a tall openwork gable drawn in like a flame over each. Their saints went in the Revolution: the niches stand empty" if x < 0 else None)
    M = Mesh(); N = Mesh()                                                                          # the panelling: flames over the whole wall, niches up the four buttresses
    for x in (-F.side, F.side):
        GC.lights(M, x - 4.2, x + 4.2, 15.4, 27.9, z, 7, .16, .45)
        for s in (-1, 1): GC.bars(M, [(x + s * 1.7, 15.4), (x + s * 1.7, 27.9)], .5, z + .1, z + .8)
    for s in (-1, 1): GC.lights(M, *sorted((s * 5.3, s * (F.inner - .1))), 15.4, 27.9, z, 2, .16, .4)
    for x0, x1, n in ((-F.side - 4.3, -F.side + 4.3, 9), (-F.inner + .1, F.inner - .1, 15), (F.side - 4.3, F.side + 4.3, 9)): GC.lights(M, x0, x1, 28.8, 33.7, z, n, .15, .5)
    for x, k in ((x, k) for x in bx for k in range(3)):
        d = (2.6, 2.0, 1.3)[k]; y0, y1 = ((1.6, 14.4), (15.6, 27.8), (28.8, 33.6))[k]; h = (y1 - y0) / (2 if k < 2 else 1); hw = (2.2 - .3 * k) / 2 - .12
        for i in range(2 if k < 2 else 1): GC.lights(N, x - hw, x + hw, y0 + h * i, y0 + h * i + h - .35, z + d - .1, 1 if i + k else 2, .16, .34); N.box(x, z + d + .1, .8, .7, y0 + h * i + .5, y0 + h * i + .85); N.lathe([(.1, y0 + h * i + h * .55), (.5, y0 + h * i + h * .6), (.5, y0 + h * i + h * .65), (.03, y0 + h * i + h * .9)], 6, x, z + d + .1)
    add("front lace", {**M.part(), "_about": "the front's own skin: flames and mullions laid over the wall from course to course"}); add("front niches lace", {**N.part(), "_about": "brackets and canopies of the lost saints, up the four great buttresses"})
    GC.flame_rose(add, "front rose lace", 0, 22.0, z, 5.0, about="THE GREAT ROSE, Flamboyant: every petal bent as if the wind stood in it"); pins(add, "front buttress pinnacles", 1.3, 2.2, 3.6, [(x, 33.9, z + .5) for x in bx[2:]] + [(x + s * .0, 14.9, z + 2.2) for x in bx for s in (0,)])
    GC.openrail(add, "front rail", [[(-F.inner, z - .35), (F.half - .3, z - .35), (F.half - .3, z - 8.6)]], 34.3, about="the pierced rail over the front, lilies in it; the arms of the town in its middle"); S_ = Mesh(); S_.plate([(-1.3, 34.3), (-1.3, 36.0), (-1.0, 36.9), (1.0, 36.9), (1.3, 36.0), (1.3, 34.3), (0, 33.4)], z - .1, z + .25); add("town arms", S_.part())
    C_ = Mesh(); tz = F.tz; hw, hd = TR["towerW"] / 2, (TR["bayLen"] + 3) / 2                         # Saint Peter's tower, of the Renaissance: columns in two orders, a cornice on each
    for s, e in ((1, hd), (-1, hd)):
        for u in (-5.6, -4.9, -.35, .35, 4.9, 5.6):
            for y0, y1 in ((35.0, 45.2), (46.4, 56.4)): C_.lathe([(.42, y0), (.42, y0 + .5), (.3, y0 + .7), (.26, y1 - .8), (.46, y1 - .2), (.46, y1)], 8, -F.side + u, tz + s * (e + .3))
    for s in (1, -1):
        for v in (-4.1, 4.1):
            for y0, y1 in ((35.0, 45.2), (46.4, 56.4)): C_.lathe([(.42, y0), (.42, y0 + .5), (.3, y0 + .7), (.26, y1 - .8), (.46, y1 - .2), (.46, y1)], 8, -F.side + s * (hw + .3), tz + v)
    for yy in (34.3, 45.2, 56.4):
        for e, h in ((.75, .5), (1.1, .4)):
            yb = yy + (0 if e < 1 else .5)
            for s in (-1, 1):                                                                       # (the upper one weathered: its top falls outward)
                for across in (0, 1):
                    l, i_ = (hd, hw + e) if not across else (hw, hd); cut = .97 * e if e > 1 else 0; R4 = []
                    for y_, c in ((yb, 0), (yb + h * (.2 if cut else .9), 0), (yb + h * (1.25 if cut else 1), cut)):
                        lo, hi = sorted((s * l, s * (l + e - c))); q_ = [(-i_, lo), (i_, lo), (i_, hi), (-i_, hi)] if not across else [(lo, -i_), (hi, -i_), (hi, i_), (lo, i_)]; R4.append([(-F.side + a, y_, tz + b) for a, b in q_])
                    C_.rings(R4)
    add("tower orders", {**C_.part(), "_about": "SAINT PETER'S TOWER, finished in 1634 in another age's dress: two orders of columns and their cornices"}); GC.openrail(add, "tower rail", [[(-F.side - hw - .6, tz - hd - .6), (-F.side + hw + .6, tz - hd - .6), (-F.side + hw + .6, tz + hd + .6), (-F.side - hw - .6, tz + hd + .6), (-F.side - hw - .6, tz - hd - .6)]], 57.3)
    R = Mesh(); L_ = [(-F.side + a * 4.2, tz + 2.6) for a in (-1, 1)]
    for x, v in L_: R.lathe([(2.2, y), (2.2, y + .5), (1.9, y + .6), (1.9, y + 3.9), (2.3, y + 4.1), (2.3, y + 4.5)], 8, x, v); [R.lathe([(.2, y + .5), (.2, y + 4.0)], 6, x + 2.0 * math.cos(t), v + 2.0 * math.sin(t)) for t in (math.pi * k / 4 for k in range(8))]
    add("tower lanterns", {**R.part(), "_about": "the two little domed lanterns (1634), 62.3 m: Saint Paul's tower, to the south, was never begun above the front"}); D_ = Mesh(); [D_.lathe([(2.3, y + 4.45), (2.15, y + 5.3), (1.6, y + 6.2), (.7, y + 6.9), (.3, y + 7.1), (.3, y + 7.8), (.0, y + 8.6)], 12, x, v) for x, v in L_]; add("tower lantern roofs", D_.part(kind="roof"))
    for q in (-1, 1): GC.arm_front(add, TR, levels(TR), q, zcross(TR), n=3, saints=False, about="THE ARMS' FRONTS, the north one's rose 10 m across" if q < 0 else None)
    fleche(add, A, 8.0, 14.0, 2.0, 3.6); one_tower(A["parts"], A["build"])


def one_tower(parts, build):
    """the south tower stops at the front's head"""
    t = parts["towers"]; s = json.loads(json.dumps(t)); t["at"], s["at"] = t["at"][:1], t["at"][1:]; s["height"] = "frontH"; s["interior"] = "frontH - 1"; s["_about"] = "the south tower's foot, all there ever was of it"; cut = lambda v: [{k: q for k, q in x.items() if k != "h"} if i == 2 else x for i, x in enumerate(v[:3])]
    s["tiers"] = cut(s["tiers"]); s["faces"] = {k: cut(v) for k, v in s["faces"].items()}; parts["south tower"] = s; build.insert(build.index("towers") + 1, "south tower"); parts["tower stairs"]["at"], parts["tower parapets"]["at"] = parts["tower stairs"]["at"][:1], parts["tower parapets"]["at"][:1]
    parts["south tower roof"] = {"type": "roof", "form": "hip", "width": "towerW + 0.2", "length": "towerD + 0.2", "pitch": 30, "overhang": .1, "at": [[*s["at"][0][:1], "frontH - 0.02", *s["at"][0][2:]]]}; build.append("south tower roof")


# ================================================================ TOURS
TO = fit(28.6, 12.4, bays=13, bayLen=6.0, naveW=10.0, aisleW=5.4, pierT=1.4, aisleT=1.4, crossA=6, arm=8.0, roofPitch=56, apse=5, chapels={"deep": 2.0}, transeptRose=True, aisleWin=3.0, pierR=.9, frontH=34.0, towerW=10.4, towerH=14.5,
         front={"h": [14.6, 14.6], "portal": [5.4, 6.6], "sidePortal": [4.0, 6.0], "towerOut": 2.2, "mid": T(6.4, .9, 7.0, n=6), "towerMid": lancets(1, 3.0, 1.0, 1.4, 8.4), "gallery": [], "belfry": {"width": 1.9, "gap": 1.2, "pier": 1.2}, "buttress": [[0, 14.6, 2.0], [14.6, 34, 1.5], [34, 46, 1.0]], "courses": [14.6, 29.2, 34.0], "gable": 7.0, "doors": {"below": 1.8}})
def tours(add, P, A):
    F = Front(TO); y = F.top; jambs(add, F, [(0, 2.7), (-F.side, 2.0), (F.side, 2.0)], n=2, step=.75, scale=1.1); pins(add, "west tower pinnacles", 1.5, 4.0, 5.0, corners(F, TO))
    for s, n in ((-1, "north"), (1, "south")):
        x = s * F.side; octagon(add, f"{n} octagon", x, y, F.tz, 4.3, 7.0, "THE TOWERS' TOPS (1507-47): the Renaissance sitting on the Gothic" if s < 0 else None, w=1.5); add(f"{n} dome", {"type": "dome", "sides": 8, "radius": 4.3, "thickness": .4, "head": {"profile": "pointed", "spread": .15}, "at": [at(x, y + 7.0, F.tz, math.pi / 8)], "standsOn": [f"{n} octagon"]})
        octagon(add, f"{n} lantern", x, y + 10.6, F.tz, 2.3, 5.4, w=.9); add(f"{n} cupola", {"type": "dome", "sides": 8, "radius": 2.3, "thickness": .25, "head": SEMI, "at": [at(x, y + 16.0, F.tz, math.pi / 8)], "standsOn": [f"{n} lantern"]})


# ================================================================ BORDEAUX
BO = flatfront(fit(28.4, 12.6, bays=15, bayLen=7.0, naveW=13.0, aisleW=5.6, pierT=1.7, aisleT=1.5, crossA=7, arm=10.0, roofPitch=42, apse=7, chapels={"deep": 2.2}, transeptRose=True, aisleWin=3.2, pierR=1.05), D0(3.0, 4.0), ARC(3.0, 15.0, 20.0))
def bordeaux(add, P, A):
    F = Front(BO); V = levels(BO); end_wall(add, BO, 1, [], about="THE WEST END, a bare wall: it stood against the town's ramparts and never got a front")
    z = zcross(BO); b = F.body / 2 + BO["arm"]; w = 7.4; yb = V["wall"] - 1.0
    y = sq_tower(add, "north towers", [(-(b - w / 2 + 2.0), z + q * (BO["bayLen"] + w / 2 + .6)) for q in (-1, 1)], w, 0, [(r4(yb), []), (11.0, lancets(2, 1.5, 1.0, 1.4, 6.8))], t=1.2, pin=(1.3, 3.4, 4.2), about="THE NORTH TRANSEPT'S TOWERS, 81 m with their spires: here is the cathedral's real front, towards the town"); add("north spires", spire(3.4, 81 - y - 1.0, y, [(-(b - w / 2 + 2.0), z + q * (BO["bayLen"] + w / 2 + .6)) for q in (-1, 1)], None, .2, (.9, 2.4, 3.4)))
    sq_tower(add, "south towers", [(b - w / 2 + 2.0, z + q * (BO["bayLen"] + w / 2 + .6)) for q in (-1, 1)], w, 0, [(r4(yb), []), (11.0, lancets(2, 1.5, 1.0, 1.4, 6.8))], t=1.2, pin=(1.3, 2.4, 3.0), about="the south transept's towers, their spires never built")
    px, pz = 6.0, -F.L / 2 - 52.0; yp = sq_tower(add, "Pey-Berland tower", [(px, pz)], 10.0, 0, [(13.0, lancets(1, 2.2, 1, 4.0, 8.4)), (12.0, lancets(1, 2.6, 1, 2.0, 7.6)), (9.0, lancets(2, 1.9, 1.3, 1.4, 5.6))], t=1.7, pin=(2.0, 4.0, 4.6), door={"0": [D0(1.8, 2.6)]}, about="THE PEY-BERLAND TOWER (1440-1500), the bell tower, built well away to spare the cathedral the shaking; its bells only came in 1853")
    octagon(add, "Pey-Berland octagon", px, yp, pz, 3.9, 7.0, w=1.4); add("Pey-Berland spire", spire(3.8, 14.0, yp + 7.0, [(px, pz)], "its spire, cut short by a storm", .5, (.9, 1.8, 2.6)))
    lady = Mesh(); h = yp + 19.7; lady.lathe([(1.3, h - .9), (1.3, h + .2), (.9, h + .5), (1.05, h + .7), (.8, h + 2.4), (.95, h + 4.0), (.35, h + 4.6), (.42, h + 5.1), (.3, h + 5.5), (.5, h + 5.6), (.0, h + 5.9)], 14, px, pz); add("Our Lady of Aquitaine", {**lady.part(at=[at(0, 0, 0)]), "_about": "OUR LADY OF AQUITAINE in gilt copper (1862), looking out from the top"})


# ================================================================ POITIERS
PO = fit(26.0, hall=True, noTransept=True, bays=10, bayLen=8.4, naveW=10.4, aisleW=8.2, pierT=1.6, aisleT=1.7, crossA=5, arm=0.0, roofPitch=34, apse=0, clerSpring=0, vaultRise=8.0, eastWindow=[{"openings": [ARC(2.0, 9.0, 15.6, x) for x in (-3.4, 0, 3.4)]}], aisleWin=2.6, pierR=1.05, frontH=27.5, towerW=12.0, towerH=12.5,
         front={"h": [13.4, 12.6], "portal": [6.0, 5.6], "sidePortal": [4.8, 5.6], "towerOut": 6.0, "mid": rose(9.0, 6.0), "towerMid": lancets(2, 1.6, 1.4, 1.6, 7.0, glass=False), "gallery": [], "belfry": {"width": 1.8, "gap": 1.6, "pier": 1.5}, "buttress": [[0, 13.4, 2.0], [13.4, 27.5, 1.3]], "courses": [13.4, 26.0], "gable": 9.0, "doors": {"below": 1.6}})
def poitiers(add, P, A):
    F = Front(PO); y = F.top; jambs(add, F, [(0, 3.0), (-F.side, 2.4), (F.side, 2.4)], n=2, step=.8, scale=1.1); end_wall(add, PO, -1, [ARC(1.8, 7.0, 14.0)], about="THE FLAT EAST END, 49 m from the lane to its top in the real one, where the hill falls away: the window over it shows the Crucifixion, glass of about 1165, among the oldest anywhere", buttress=False)
    octagon(add, "north octagon", -F.side, y, F.tz, 5.0, 9.0, "the north tower's octagon; the two towers were never made alike", w=1.7); add("tower roofs", {"type": "dome", "sides": 8, "radius": 5.05, "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": 2.6}, "at": [at(-F.side, y + 9.0, F.tz, math.pi / 8)], "standsOn": ["north octagon"]}); pins(add, "west tower pinnacles", 1.5, 1.8, 2.6, corners(F, PO))


# ================================================================ SAINT-OUEN
SO = fit(32.4, 13.4, bays=18, bayLen=6.4, naveW=10.6, aisleW=5.4, pierT=1.4, aisleT=1.4, crossA=10, arm=8.0, roofPitch=56, apse=5, chapels={"deep": 2.0, "long": {"2": 3.0}}, transeptRose=True, aisleWin=3.4, pierR=.9, frontH=35.0, towerW=10.0, towerH=17.0,
         front={"h": [15.0, 16.0], "portal": [5.4, 7.0], "sidePortal": [3.8, 6.2], "towerOut": 1.8, "mid": rose(9.4, 8.0), "towerMid": lancets(1, 3.2, 1.0, 1.6, 9.6), "gallery": lancets(7, .8, .45, .7, 2.2), "belfry": {"width": 1.9, "gap": 1.2, "pier": 1.2}, "buttress": [[0, 15, 1.9], [15, 35, 1.4], [35, 50, .8]], "courses": [15.0, 31.0, 35.0], "gable": 8.0, "doors": {"below": 1.8}})
def ouen(add, P, A):
    F = Front(SO); V = levels(SO); y = F.top; jambs(add, F, [(0, 2.7), (-F.side, 1.9), (F.side, 1.9)], n=2, step=.75, scale=1.1)
    for s, n in ((-1, "north"), (1, "south")): octagon(add, f"{n} octagon", s * F.side, y, F.tz, 4.2, 9.0, w=1.6)
    add("west spires", spire(4.1, 24.0, y + 9.0, two(F), "THE WEST FRONT with its spires is of 1846-52: the medieval one, never finished, was pulled down for it", .2, (.9, 2.4, 3.6))); pins(add, "west tower pinnacles", 1.4, 4.4, 5.4, corners(F, SO))
    z = zcross(SO); c = crossing_tower(add, SO, V["wall"] - .6, [(17.0, lancets(2, 3.0, 1.6, 3.0, 10.4))], w=12.6, pin=(2.0, 6.0, 7.0), about="THE CROWNED TOWER over the crossing (c. 1440-1500), 82 m"); octagon(add, "crown octagon", 0, c, z, 5.3, 12.0, "its octagon on flying braces", w=2.0); q = [(5.0 * math.cos(k * math.pi / 4 + math.pi / 8), c + 11.95, z + 5.0 * math.sin(k * math.pi / 4 + math.pi / 8)) for k in range(8)]
    pins(add, "crown", 1.3, 3.4, 5.2, q, "the CROWN OF NORMANDY, eight pinnacles in a ring"); octagon(add, "crown lace", 0, c + 12.0, z, 4.4, 5.6, w=1.5)


# ================================================================ SEES
SE = fit(23.6, 10.0, bays=14, bayLen=5.6, naveW=9.4, aisleW=4.8, pierT=1.3, aisleT=1.2, crossA=6, arm=7.0, roofPitch=52, apse=5, chapels={"deep": 2.4}, transeptRose=True, aisleWin=2.8, pierR=.85, frontH=24.0, towerW=9.4, towerH=16.0,
         front={"h": [11.6, 9.4], "portal": [5.4, 5.0], "sidePortal": [3.0, 4.6], "towerOut": 1.6, "mid": T(5.0, .9, 4.2), "towerMid": lancets(2, 1.4, 1.0, 1.2, 6.0, glass=False), "gallery": [], "belfry": {"width": 1.6, "gap": 1.2, "pier": 1.2}, "buttress": [[0, 11.6, 1.5], [11.6, 24, 1.1]], "courses": [11.6, 21.0, 24.0], "gable": 7.0, "doors": {"below": 1.8}})
def sees(add, P, A):
    F = Front(SE); y = F.top; jambs(add, F, [(0, 2.7)], n=2, step=.75, scale=1.1); add("west spires", spire(4.2, 30.0, y, two(F), "THE SPIRES, 70 m, far too much for the sand they stand on", .2, (1.2, 3.8, 5.0))); pins(add, "west tower pinnacles", 1.4, 3.4, 4.4, corners(F, SE))
    m = Mesh(); z0 = F.z                                                                              # the props of the 16th century, each in two steps
    for s in (-1, 1):
        for x in (s * (F.side - SE["towerW"] / 2 + .2), s * (F.side + SE["towerW"] / 2 - 1.1)): m.rings([[(x + e, v, z0 + w) for w, v in ((1.2, 0), (6.6, 0), (6.4, 9.5), (4.2, 11.4), (4.0, 16.0), (1.2, 20.5))] for e in (-1.15, 1.15)])
    add("props", {**m.part(at=[at(0, 0, 0)]), "_about": "THE PROPS: four huge buttresses set against the front after 1500, when it began to lean; they have been holding it up since"})


# ================================================================ VANNES
VA = fit(18.6, 9.0, bays=13, bayLen=6.4, naveW=11.0, aisleW=4.6, pierT=1.7, aisleT=1.4, crossA=6, arm=6.0, roofPitch=50, apse=5, chapels={"deep": 1.6, "long": {"2": 6.0}}, transeptRose=False, aisleWin=2.4, pierR=1.05, frontH=21.0, towerW=8.8, towerH=15.0,
         front={"h": [10.0, 8.0], "portal": [4.6, 4.2], "sidePortal": [0, 0], "towerFoot": [win(1.4, 3.0, 5.6)], "towerOut": 1.4, "mid": T(4.8, .8, 3.2), "towerMid": lancets(2, 1.1, 1.0, 1.4, 4.8, glass=False), "gallery": [], "belfry": {"width": 1.5, "gap": 1.3, "pier": 1.2}, "buttress": [[0, 10, 1.3], [10, 21, .9]], "courses": [10.0, 18.0, 21.0], "gable": 9.0, "doors": {"below": 1.4}})
def vannes(add, P, A):
    F = Front(VA); y = F.top; jambs(add, F, [(0, 2.3)], n=3, step=.7, scale=1.0, y=1.3); add("north spire", spire(4.0, 21.0, y, [(-F.side, F.tz)], "the NORTH TOWER of the 13th century, its spire of 1824", .2, (.9, 2.2, 3.2))); x, z = -(F.body / 2 + 4.6), F.L / 2 - 4.5 * VA["bayLen"]; n = 16; R = 5.6
    add("rotunda", {"type": "enclosure", "plan": {"sides": n, "radius": R}, "thickness": 1.1, "height": 10.0, "openings": [], "faces": {str(k): [ARC(1.1, 5.6, 7.6)] for k in range(8, 16, 2)}, "courses": [{"y": 4.6, "h": .35, "out": .2, "profile": "band"}, {"y": 9.5, "h": .5, "out": .35, "profile": "band"}], "at": [at(x, 0, z)], "_about": "THE ROUND CHAPEL of the Holy Sacrament (Jean Danielo, 1537), the first Renaissance building in Brittany, put against the Gothic nave"})
    add("rotunda columns", {"type": "column", "radius": .26, "height": 4.4, "sides": 10, "at": [at(x + (R + .25) * math.cos(a), y_, z + (R + .25) * math.sin(a)) for y_ in (0.1, 5.0) for a in (math.pi / 2 + (k + .5) * math.pi / 8 for k in range(8))]}); add("rotunda plinth", {"type": "prism", "plan": {"sides": 24, "radius": R + .8}, "height": .12, "at": [at(x, 0, z)], "railing": False}); add("rotunda roof", {"type": "dome", "sides": n, "radius": R + .5, "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": 4.6}, "at": [at(x, 10.0, z)], "standsOn": ["rotunda"]})


# ================================================================ QUIMPER
QU = fit(20.0, 9.2, bays=14, bayLen=5.4, naveW=9.0, aisleW=4.8, pierT=1.4, aisleT=1.3, crossA=7, arm=6.0, roofPitch=54, apse=5, chapels={"deep": 2.0, "long": {"2": 3.6}}, transeptRose=False, aisleWin=2.7, pierR=.9, frontH=24.0, towerW=9.0, towerH=17.0,
         front={"h": [10.6, 10.0], "portal": [4.6, 4.8], "sidePortal": [2.8, 4.4], "towerOut": 1.6, "mid": T(5.2, .9, 4.4), "towerMid": lancets(1, 2.2, 1.0, 1.4, 6.4), "gallery": lancets(5, .8, .5, .6, 2.0), "belfry": {"width": 1.4, "gap": 1.1, "pier": 1.2, "wimperg": {"pitch": 62, "coping": .3, "depth": .25}}, "buttress": [[0, 10.6, 1.6], [10.6, 24, 1.2], [24, 39, .7]], "courses": [10.6, 20.6, 24.0], "gable": 8.0, "doors": {"below": 1.4}})
def quimper(add, P, A):
    F = Front(QU); y = F.top; jambs(add, F, [(0, 2.3)], n=2, step=.7, scale=1.0, y=1.3); add("west spires", spire(4.1, 34.0, y, two(F), "THE SPIRES (1854-56, after Pont-Croix's), 76 m, paid for with a sou from every soul in the diocese five years running", .2, (1.1, 4.4, 5.4))); pins(add, "west tower pinnacles", 1.3, 4.6, 5.6, corners(F, QU))


TUFF = W("#ddd3bf", "#cfc5b0", "#e9e1d0", "#b2a890"); CAEN = W("#dccfae", "#cdbf9d", "#e8ddc2", "#b0a07d"); GRAN = W("#a8a399", "#98938a", "#b8b3a9", "#7d786f"); SL = ("roofs/slate", "slate"); INS = W("#ddd4be", "#cfc6af", "#e7dfcd", "#b4aa91")
ALL = {
    "beauvais-cathedral": ("Beauvais Cathedral", BV, beauvais, fin(W("#d8d5cb", "#c9c5ba", "#e4e1d8", "#aeaa9e"), INS, roof=("roofs/slate", W("#53585e", "#474c52", "#61666c", "#383c42")), glass="chartres", spires=("roofs/sheet metal", "lead"), dress=W("#c4c0b4", "#b3aea1", "#d2cec3", "#979285"),
            foot=W("#9b968a", "#8a8579", "#aaa599", "#74705f"), ledge=W("#a29d91", "#918c80", "#b1aca0", "#7b776b"), rules=[{"parts": ["iron ties"], "color": "#33302d", "accent": "#26231f", "pat": "plain", "moss": False},
                {"parts": ["Basse-Oeuvre", "Basse-Oeuvre north aisle", "Basse-Oeuvre south aisle"], "side": "out", "surface": "wall", "pattern": "stone/rubble", "palette": W("#b3a586", "#a29475", "#c2b597", "#8a7c5f"), "scale": .6}, {"parts": ["Basse-Oeuvre roof", "Basse-Oeuvre north aisle roof", "Basse-Oeuvre south aisle roof"], "pattern": "roofs/beaver tail", "palette": W("#8d6a50", "#7d5c44", "#9c795f", "#66492f")}], ground=lambda S, P: parvis(S, P, w=20, s=26, n=14, rows=False, own=beauvais_court)),
        "BEAUVAIS CATHEDRAL (Saint-Pierre, 1225-1548), the Gothic that flew too high: a choir with the TALLEST VAULT of any cathedral, part of it down in 1284, a transept, a tower that stood four years -- and no nave. MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 77 m from the walled-up west end to the last chapel, the transept 59 m across, the ridge 61 m, the aisles, the old cathedral and the cloister beside it. WELL KNOWN: the vault 47 to 48 m, seven sides to the apse, the Flamboyant south front, the Basse-Oeuvre of about 990 in the nave's place. ESTIMATED: bays of 8.2 m, the storeys. NOT BUILT: the beams that brace the north arm within, the astronomical clock with its 90,000 pieces."),
    "coutances-cathedral": ("Coutances Cathedral", CO, coutances, fin(W("#c9bfa4", "#b8ae93", "#d6cdb5", "#9b9177"), INS, roof=("roofs/slate", W("#4f5a63", "#444e57", "#5d6871", "#36404a")), glass="paris", dress=W("#d3cab2", "#c2b9a0", "#dfd7c2", "#a59c83"), foot=W("#87806b", "#77705c", "#989079", "#636049"), ledge=W("#918a75", "#817a66", "#a29b86", "#6c6653"), carve={"west front": "virgin", "towers": "majesty", "great": "majesty"}, ground=lambda S, P: parvis(S, P, w=26, s=16, n=16, e=16, rows=False, railing=False, chestnuts=False, own=coutances_court)),
        "COUTANCES CATHEDRAL (Notre-Dame, c. 1210-74), Norman Gothic that is all upright lines. MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 97 m from the front to the end of the Lady Chapel, the arms' place and reach, the choir's round end and its chapels; the map has no heights. WELL KNOWN: the west spires 78 m, the octagon 57 m, chapels all along the nave, two aisles round the choir. ESTIMATED: bays of 6.6 m, the vault (21.8 m), the storeys; the front as broad as the body. NOT BUILT: the lantern's inner gallery, the choir's inner aisle standing higher than the outer; the Lady Chapel has its own door, for the choir aisle's wall is shut."),
    "bayeux-cathedral": ("Bayeux Cathedral", BY, bayeux, fin(W("#d2c5a0", "#c2b48e", "#ded3b4", "#a59772"), W("#e6dabb", "#d9ccab", "#efe5cb", "#beb08c"), roof=("roofs/slate", W("#67738a", "#5a667c", "#76829a", "#485367")), glass="paris", dress=W("#dccfab", "#ccbe98", "#e6dbbf", "#b0a27c"), foot=W("#968a6b", "#8c7f5e", "#aea07d", "#756a4d"), ledge=W("#a59876", "#948766", "#b5a987", "#7c7054"),
            carve={"towers": "judgement", "west front": "virgin", "great": "majesty"}, ground=lambda S, P: parvis(S, P, w=24, s=18, n=18, e=18, rows=False, railing=False, green=True, chestnuts=False, own=bayeux_court), rules=[{"parts": ["middle dome", "middle spirelet"], "pattern": "roofs/sheet metal", "palette": "copper"}, {"parts": ["church/arcade"], "side": "in", "above": 7.8, "below": 11.2, "pattern": "stone/samanid weave", "palette": W("#dccfa9", "#c3b48b", "#e8dcbb", "#a9996f"), "_about": "the Norman walls over the arches, carved all over like basketwork"}]),
        "BAYEUX CATHEDRAL (Notre-Dame, consecrated 1077, rebuilt c. 1230), for which the tapestry was made. MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 103 m from the front to the last chapel, the front 32 m broad, the arms' place and reach, the nave's ridge, the chapter house, the library and the sacristy beside it. WELL KNOWN: five gabled doors, the west spires about 75 m, the middle tower 77 m under its copper cap, Norman round arches in the nave with patterns like basketwork, the plane tree of 1797. ESTIMATED: bays of 6.5 m, the vault (22.6 m), the storeys, which door stands where. NOT BUILT: the crypt, the chapter house's maze within, the tapestry."),
    "orleans-cathedral": ("Orleans Cathedral", OR, orleans, fin(TUFF, INS, roof=SL, glass="paris"),
        "ORLEANS CATHEDRAL (Sainte-Croix, 1601-1829), built in Gothic when nobody else would: the Huguenots had blown the old one up in 1568, and Henri IV paid for the new. WELL KNOWN: two towers of some 80 m with round crowns, the fleche 114 m, double aisles, 140 m long. ESTIMATED: bays of 7.2 m, the vault (31.6 m), the storeys. NOT BUILT: Joan of Arc's windows picture by picture, the Sun King's emblem in the south rose."),
    "troyes-cathedral": ("Troyes Cathedral", TR, troyes, fin(W("#cdbd98", "#bcac87", "#dacca9", "#9f8f6b"), INS, roof=("roofs/slate", W("#5f6b7c", "#525e6f", "#6f7b8b", "#414b5b")), glass="chartres", ground=lambda S, P: parvis(S, P, w=36, chestnuts=False, own=lambda S: S.trees("garden chestnuts", "chestnut", 12, [(S.sx1 - 8, S.sz0 + 9), (S.sx1 - 18, S.sz0 + 8), (S.sx1 - 8, -6), (S.sx0 + 8, S.sz0 + 26), (S.sx0 + 9, 16)], clear=3.0)), spires=("roofs/sheet metal", W("#7f8c8a", "#717e7c", "#8f9b99", "#5f6b69")),
            dress=W("#b9ab8c", "#a79a7c", "#c8bb9e", "#8c8065"), foot=W("#8d816a", "#7c715b", "#9c907a", "#675d49"), ledge=W("#938974", "#827864", "#a29883", "#6d6452"), rules=[{"parts": ["front lace", "front niches lace", "front rose lace", "north door", "middle door", "south door"], "pattern": "stone/ashlar fine", "palette": W("#b3a588", "#a09377", "#c3b69a", "#857a60")}]),
        "TROYES CATHEDRAL (Saint-Pierre-et-Saint-Paul, c. 1208-1638), five aisles and 1,500 square metres of glass. MEASURED: its outline -- the front 50 m broad, the arms' place and reach, 117 m from the front to the last chapel (map: (c) OpenStreetMap contributors, ODbL); the map has no heights: the vault 29.5 m, the one tower 62.34 m, the front's four buttresses, gables and flaming rose (Wikipedia, Troyes Cathedral). ESTIMATED: bays of 6.6 m, the storeys, the tower's two orders. NOT BUILT: the chapels between the nave's buttresses as rooms of their own."),
    "tours-cathedral": ("Tours Cathedral", TO, tours, fin(TUFF, INS, roof=SL, glass="chartres"),
        "TOURS CATHEDRAL (Saint-Gatien, c. 1170-1547), white tufa on the Loire. WELL KNOWN: 100 m long, 28 m wide, the vault 29 m, the towers 68 and 69 m under Renaissance domes. ESTIMATED: bays of 6 m, the storeys. NOT BUILT: the cloister of the Psalette, the tomb of Charles VIII's children, the prop of the north transept."),
    "bordeaux-cathedral": ("Bordeaux Cathedral", BO, bordeaux, fin(W("#d8c9a6", "#c9b994", "#e4d8bc", "#ab9a74"), INS, roof=("roofs/tube tiles", "terracotta"), glass="paris", rules=[{"parts": ["Our Lady of Aquitaine"], "color": "#c9962f", "accent": "#8f6718", "pat": "metal"}]),
        "BORDEAUX CATHEDRAL (Saint-Andre, 1096-c. 1500), where Eleanor of Aquitaine married the King of France in 1137. WELL KNOWN: 124 m long, the spires of the north transept 81 m, the vault 29 m, the free-standing PEY-BERLAND TOWER with its gilt Virgin. ESTIMATED: bays of 7 m, aisles along the nave (it has none: one vessel 18 m wide), the tower's place. NOT BUILT: the Royal Door."),
    "poitiers-cathedral": ("Poitiers Cathedral", PO, poitiers, fin(W("#d6cbb0", "#c7bb9e", "#e2d9c2", "#a99d80"), INS, roof=SL, glass="chartres"),
        "POITIERS CATHEDRAL (Saint-Pierre, from 1162, given by Eleanor of Aquitaine and Henry II), THREE NAVES OF ONE HEIGHT, the Angevin hall. WELL KNOWN: 94 m long, three portals and a rose between two unlike towers, a flat east end, the Crucifixion window. ESTIMATED: bays of 8.4 m, the vault (26 m), the two vessels' narrowing towards the east (left straight). NOT BUILT: the 13th-century choir stalls, the earliest in France."),
    "saint-ouen": ("Saint-Ouen, Rouen", SO, ouen, fin(W("#d2cab7", "#c3baa6", "#dfd8c8", "#a59c88"), INS, roof=SL, glass="paris"),
        "SAINT-OUEN, Rouen (1318-1549), an abbey church larger than most cathedrals, Rayonnant to the end. WELL KNOWN: 137 m long, the vault 33 m, the crowned middle tower 82 m. ESTIMATED: bays of 6.4 m, the storeys. NOT BUILT: the great organ, the porch of the marmosets, the abbey beside it (now the town hall)."),
    "sees-cathedral": ("Sees Cathedral", SE, sees, fin(W("#d8ccb2", "#c9bca0", "#e4dac4", "#ab9e82"), INS, roof=SL, glass="paris"),
        "SEES CATHEDRAL (Notre-Dame, c. 1210-1310), Normandy's, on the sand that has brought down two before it. WELL KNOWN: 106 m long, spires of 70 m, the props before the front. ESTIMATED: bays of 5.6 m, the vault (23.6 m), the storeys."),
    "vannes-cathedral": ("Vannes Cathedral", VA, vannes, fin(GRAN, W("#c4beb2", "#b5afa3", "#d2ccc1", "#9a9488"), roof=SL, glass="cologne"),
        "VANNES CATHEDRAL (Saint-Pierre, 12th to 19th century), granite. WELL KNOWN: about 110 m long, a broad low nave, the spire on the north tower, the ROUND CHAPEL of 1537. ESTIMATED: bays of 6.4 m, the vault (18.6 m), the storeys; narrow aisles stand where the real one has chapels."),
    "quimper-cathedral": ("Quimper Cathedral", QU, quimper, fin(GRAN, W("#d0c9ba", "#c1baaa", "#ddd7ca", "#a59e8e"), roof=SL, glass="cologne"),
        "QUIMPER CATHEDRAL (Saint-Corentin, 1239-1515, spires 1856), the oldest Gothic one in Brittany. WELL KNOWN: 92 m long, the spires 76 m. ESTIMATED: bays of 5.4 m, the vault (20 m), the storeys. NOT BUILT: the bend of its choir to the left (straight here), King Gradlon on horseback between the spires."),
}
if __name__ == "__main__": run(ALL, "french_cathedrals.py")
