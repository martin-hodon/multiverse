# GERMANY'S OTHER GOTHIC CHURCHES (2027-01-01), a table on minster.py (the great ones: cologne.py, ulm.py, regensburg.py, frauenkirche_munich.py; Limburg: romanesque_more.py):
#   frankfurt-cathedral     where emperors were chosen and crowned: one tower under a dome of stone     st-martin-landshut  the tallest brick tower in the world
#   (Erfurt: erfurt.py; the Liebfrauenkirche in Trier, a rose and no nave: romanesque_more.py)
#     python3 code/tools/archgen/german_cathedrals.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south. MEASURED, WELL KNOWN and ESTIMATED: in each `about`.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from minster import *
import greatchurch as GC
T = lambda w, s, h, x=0, n=4, **k: {**win(w, s, h, x, **k), "tracery": n}; D0 = lambda w, s, x=0: win(w, 0, s, x, glass=False)
STAIR = dict(ambulatory=False, sideApse=0)


# ================================================================ FRANKFURT
FR = flatfront(fit(21.6, 11.0, bays=6, bayLen=7.5, naveW=9.8, aisleW=5.0, pierT=1.3, aisleT=1.3, crossA=2, arm=19.4, roofPitch=52, apse=5, chancelBays=2, transeptRose=False, aisleWin=3.4, pierR=.9, skipOuter=[[0, 1]], **STAIR), D0(3.4, 3.4), T(4.0, 11.0, 15.0))
def frankfurt(add, P, A):
    F = Front(FR); V = levels(FR); L = F.L / 2; zf = F.z; w = 13.5; z = zf + w / 2 - .2; xo = F.body / 2; xi = FR["naveW"] / 2 + FR["pierT"]; top = V["wall"]; zc = zcross(FR); zn = zc + FR["bayLen"]; end_wall(add, FR, 1, [], buttress=False)
    # the nave, a short hall: its aisles as high as itself, a roof across every bay with a gable at either end
    n = 3; W = zf - .05 - zn; s = W / n; g = s / 2 * math.tan(math.radians(58)); M = Mesh(); R = Mesh()
    for q, nm in ((-1, "north"), (1, "south")):
        add(f"{nm} hall wall", {"type": "wall", "width": r4(W), "height": r4(top), "thickness": 1.1, "tiers": [{"openings": [T(3.2, 5.0, 15.6, s * (i + .5) - W / 2, 3) for i in range(n)]}], "at": [at(q * (xo - .05), 0, zn + W / 2, q * Q)], **({"_about": "THE NAVE, a hall: aisles as high as the middle, three steep roofs laid across it with a stepped gable at every end"} if q < 0 else {})})
        for i in range(n + 1): v = zn + s * i; v += (.6 if not i else -.6 if i == n else 0); M.box(q * (xo + .75), v, 1.5, 1.2, 0, top - 4.5, 1, .7); M.lathe([(.55, top - 4.6), (.4, top - 3.2), (0, top - .6)], 4, q * (xo + .5), v)
        add(f"{nm} hall gables", {"type": "screen", "outline": [[r4(-s / 2), r4(top - .05)], [r4(s / 2), r4(top - .05)], [0, r4(top + g + .7)]], "t": .8, "at": [at(q * (xo - .1), 0, zn + s * (i + .5), q * Q) for i in range(n)]}); m = Mesh()
        for i in range(n):
            k = Mesh(); GC.lights(k, -1.3, 1.3, top + .5, top + 2.3, -.05, 3, .13, .3, False); [k.box(u * s / 2 * .94 * (1 - v), .02, .5, .7, top + g * v, top + g * v + .9) for u in (-1, 1) for v in (.1, .3, .5, .7)]; GC.onto(m, k, q * (xo - .1), zn + s * (i + .5), q * Q)
        add(f"{nm} hall gable lace", m.part())
    add("hall buttresses", M.part()); add("hall cross roofs", {"type": "roof", "form": "gable", "width": r4(s), "length": r4(2 * xo - 1.2), "pitch": 58, "at": [at(0, top, zn + s * (i + .5), Q) for i in range(n)]}); add("hall aisles' ends", {"type": "wall", "width": r4(xo - xi), "height": r4(top), "thickness": 1.1, "tiers": [{"openings": [T(2.4, 8.0, 15.0, n=2)]}], "at": [at(q * (xo + xi) / 2, 0, zf - 1.6) for q in (-1, 1)]})
    # the tower: two square storeys, its eight sides, the stone dome, a lantern on it
    foot = {"0": [D0(4.2, 5.4)], "2": [D0(3.4, 3.4)], "1": [T(3.4, 5.0, 11.0, n=3)], "3": [T(3.4, 5.0, 11.0, n=3)]}; zt = z + w / 2
    y = sq_tower(add, "west tower", [(0, z)], w, 0, [(16.0, []), (22.0, lancets(2, 2.4, 1.5, 2.4, 15.6))], t=2.4, pin=None, fill="louvres", door=foot, about="THE WEST TOWER (Madern Gerthener, from 1415), red Main sandstone, 94 m"); B, Y = Mesh(), Mesh()
    for a in (-1, 1):
        for c in (-1, 1): X, Z = a * (w / 2 + .1), z + c * (w / 2 + .1); B.box(X, Z, 3.0, 3.0, 0, 16.4, 1, .86).box(X, Z, 2.3, 2.3, 16.3, 38.6, 1, .8).box(X, Z, 1.5, 1.5, 38.5, 45.0).lathe([(1.0, 44.9), (.7, 47.0), (0, 53.0)], 4, X, Z)
    add("tower buttresses", {**B.part(), "_about": "a pinnacle on every corner, free of the eight sides behind it"})
    for k in range(4):
        m = Mesh(); o = w / 2
        for u in (-1.95, 1.95): GC.bars(m, [(u - 1.45, 18.4), (u - 1.45, 31.6), (u, 34.4), (u + 1.45, 31.6), (u + 1.45, 18.4)], .25, o - .05, o + .3); GC.wimperg(m, u, 32.6, 3.3, 4.2, o + .05, t=.22, d=.3, fill=False, crockets=5)
        GC.lights(m, -4.6, 4.6, 14.0, 15.7, o - .05, 9, .13, .3, False); [GC.bars(m, [(u, y0), (u, y1)], .22, o - .05, o + .3) for u in (-4.5, 0, 4.5) for y0, y1 in ((16.8, 37.4),)]; GC.onto(Y, m, 0, z, k * Q)
    add("tower lace", Y.part()); A["parts"]["west tower"]["glass"] = True; r = w / 2 - .2; GC.openrail(add, "tower gallery", [[(-r, z + r), (r, z + r), (r, z - r), (-r, z - r), (-r, z + r)]], y - .1, 1.3)
    octagon(add, "tower octagon", 0, y, z, 5.7, 26.8, "its eight sides, all tall windows", w=2.5); O = Mesh(); ap = 5.7 * math.cos(Q / 4)
    for k in range(8):
        m = Mesh(); GC.wimperg(m, 0, y + 20.6, 3.6, 6.6, ap, t=.24, d=.35, fill=False, crockets=5); GC.bars(m, [(-1.5, y + 11.6), (1.5, y + 11.6)], .4, ap - .3, ap + .15); GC.onto(O, m, 0, z, k * Q / 2); c = k * Q / 2 + Q / 4; O.box(5.9 * math.sin(c), z + 5.9 * math.cos(c), .95, .95, y, y + 27.0).lathe([(.62, y + 26.9), (.45, y + 28.6), (0, y + 32.6)], 4, 5.9 * math.sin(c), z + 5.9 * math.cos(c))
    add("octagon lace", O.part()); y += 26.8; GC.openrail(add, "octagon gallery", [[(5.5 * math.sin(k * Q / 2 + Q / 4), z + 5.5 * math.cos(k * Q / 2 + Q / 4)) for k in range(9)]], y - .1, 1.2)
    add("stone dome", {"type": "dome", "sides": 8, "radius": 5.1, "thickness": .6, "head": {"profile": "pointed", "spread": .35}, "at": [at(0, y, z, Q / 4)], "standsOn": ["tower octagon"], "_about": "THE CUPOLA: where others have a spire, a steep dome of stone ribs, as Gerthener drew it; it was only closed after the fire of 1867"}); D = Mesh()
    for k in range(8):                                                                              # the dome's ribs, and crockets up them
        c = k * Q / 2 + Q / 4; f = lambda v: (5.25 * math.cos(v) ** .9, y + 7.0 * math.sin(v)); pts = [f(Q * .84 * i / 9) for i in range(10)]
        D.rings([[((rr + e) * math.sin(c) + u * math.cos(c), yy, z + (rr + e) * math.cos(c) - u * math.sin(c)) for e, u in ((-.3, -.2), (.3, -.2), (.3, .2), (-.3, .2))] for rr, yy in pts]); [D.lathe([(.3, yy), (.34, yy + .25), (0, yy + .7)], 5, (rr + .3) * math.sin(c), z + (rr + .3) * math.cos(c)) for rr, yy in pts[1:-1:2]]
    add("dome ribs", D.part()); octagon(add, "lantern", 0, y + 5.9, z, 1.9, 8.0, w=.8); G = Mesh()
    for k in range(8): c = k * Q / 2 + Q / 4; G.box(2.2 * math.sin(c), z + 2.2 * math.cos(c), .4, .4, y + 5.6, y + 13.6).lathe([(.3, y + 13.5), (0, y + 15.8)], 4, 2.2 * math.sin(c), z + 2.2 * math.cos(c))
    add("lantern pinnacles", G.part()); add("lantern spire", spire(1.8, 94.0 - y - 13.9 - 1.2, y + 13.9, [(0, z)], None, .1, (.5, 1.2, 1.8)))
    GC.portal(add, "west door", 0, zt, 4.2, 5.4, 4, .36, gable=(8.4, 6.4), h=1.6, deep=0, about="THE TOWER'S DOOR"); fleche(add, A, 15.0, 3.0, 1.5, 2.0, about="the little spire over the crossing, 44 m")
    for q, nm, ab in ((-1, "north", "THE NORTH DOOR of the long transept (c. 1350)"), (1, "south", "the SOUTH DOOR, Christ's birth over it")): GC.arm_front(add, FR, V, q, zc, flame=False, about=ab)
    # low rooms: chapels along the choir, the old cloister and the great porch of 1879 on the north, chapels in the south corner
    zb = zc - FR["bayLen"]; ze = -L - 6.4
    def low(nm, x0, x1, z0, z1, h, faces, pitch=38, form="shed", yaw=0, about=None, **k):
        add(nm, {"type": "enclosure", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "thickness": .8, "height": h, "openings": [], "glass": True, "faces": faces, "at": [at((x0 + x1) / 2, 0, (z0 + z1) / 2)], **({"_about": about} if about else {}), **k}); sw = abs(yaw) in (0, math.pi); add(f"{nm} roof", {"type": "roof", "form": form, "width": r4((x1 - x0 if sw else z1 - z0) + .3), "length": r4(z1 - z0 if sw else x1 - x0), "pitch": pitch, "at": [at((x0 + x1) / 2, h, (z0 + z1) / 2, yaw)]})
    ops = [T(2.4, 3.0, 7.0, u, 3) for u in (-6.6, -2.2, 2.2, 6.6)]
    low("north choir chapels", -12.4, -xi + .3, ze, zb - .6, 10.0, {"3": ops, "2": [T(2.2, 3.0, 7.0, n=2)]}, about="the sacristies north of the choir"); low("election chapel", xi - .3, 12.4, ze, zb - .6, 10.0, {"1": ops, "2": [T(2.2, 3.0, 7.0, n=2)]}, yaw=math.pi, about="THE ELECTION CHAPEL (1425-38): seven electors shut themselves into this small room to choose a king")
    low("south corner chapels", xo + 1.7, 29.4, zn + .6, zn + 6.6, 7.5, {"0": [T(2.2, 2.4, 5.0, u, 2) for u in (-4.6, 0, 4.6)], "1": [T(2.2, 2.4, 5.0, 0, 2)]}, yaw=-Q)
    low("cloister range", -31.6, -25.0, zn + .6, zn + 22.0, 6.4, {"3": [T(2.2, 1.8, 3.8, u, 3) for u in (-8, -4, 0, 4, 8)], "0": [T(2.0, 1.8, 3.8, -.9, n=3), D0(1.2, 2.2, 1.4)], "1": [*(T(2.2, 1.8, 3.8, u, 3) for u in (-8,)), D0(1.3, 2.2, 8.2)]}, form="gable", pitch=44, about="the cloister's west range, the cathedral's treasury in it")
    low("great porch", -24.6, -xo - 1.7, zn + 5.6, zn + 15.6, 9.0, {"0": [D0(3.0, 4.2)], "1": [D0(2.6, 3.0)], "2": [T(2.4, 2.6, 5.6, u, 3) for u in (-3, 3)]}, form="gable", pitch=50, yaw=Q, about="THE GREAT PORCH (1879), where everyone goes in", interior=True); X = GC.turned(add, -24.6 + (24.6 - xo - 1.7) / 2, zn + 15.6, 0); GC.portal(X, "porch door", 0, .02, 3.0, 4.2, 3, .34, gable=(6.4, 5.0), h=1.3, deep=0)


def frankfurt_square(S):
    """the cathedral square: red and grey setts, planes on the north, the Calvary of 1509 by the north door"""
    S.trees("square's planes", "plane", 13, [(S.sx0 + 5, z) for z in (-30, -19, -8)] + [(S.sx1 - 5, z) for z in (-26, -13, 14)], pits=1.7); S.trees("corner chestnut", "chestnut", 11, [(S.sx1 - 12, S.sz1 - 20)], clear=3.0); S.benches([(S.sx0 + 5, z, Q) for z in (-24.5, -13.5)] + [(S.sx1 - 5, z, -Q) for z in (-20, 20)])
    x, z = -20.0, S.z0 + 8; M = Mesh(); M.box(x, z, 8.4, 3.4, -.02, .5).box(x, z, 7.8, 2.8, .48, 1.0)
    for u, h in ((-2.7, 5.2), (0, 6.2), (2.7, 5.2)): M.box(x + u, z - .5, .26, .26, .95, h).box(x + u, z - .5, 1.9, .22, h - 1.3, h - 1.05)
    S.put("Calvary", M.part(at=[at(0, 0, 0)]), "THE CALVARY of Hans Backoffen (1509), Jakob Heller's gift: the two thieves, Mary, John, the captain and Mary Magdalene round the Cross; the first one stands indoors, a copy in the open"); S.look(["Calvary"], pattern="stone/ashlar fine", palette=REDM)
    F = Mesh(); [F.box(x + u, z - .32, .34, .22, h - 2.9, h - 1.5).box(x + u, z - .32, 1.5, .14, h - 1.35, h - 1.2).lathe([(.13, h - 1.25), (.15, h - 1.05), (.02, h - .9)], 8, x + u, z - .32) for u, h in ((-2.7, 5.2), (0, 6.2), (2.7, 5.2))]; S.put("crucified", F.part(at=[at(0, 0, 0)])); S.look(["crucified"], pattern="stone/ashlar fine", palette=W("#b98a74", "#a97a65", "#c89b86", "#8f6552")); GC.figures(S.put, "Calvary mourners", [(x + u, 1.0, z + .5) for u in (-3.0, -1.3, 1.3, 3.0)], 1.9); S.look(["Calvary mourners"], pattern="stone/ashlar fine", palette=W("#b98a74", "#a97a65", "#c89b86", "#8f6552"))


# ================================================================ LANDSHUT
LA = flatfront(fit(28.8, hall=True, noTransept=True, bays=12, bayLen=6.2, naveW=10.2, aisleW=6.2, pierT=.9, aisleT=1.3, crossA=8, arm=0.0, roofPitch=54, apse=5, chancelBays=3, aisleWin=2.8, pierR=.5, clerSpring=0, vaultRise=6.6, **STAIR), D0(3.0, 3.6), T(3.0, 12.0, 20.0))
def landshut(add, P, A):
    F = Front(LA); V = levels(LA); d = 11.0; z = F.z + d / 2 - .1; zf = z + d / 2; xo = F.body / 2; L = F.L / 2; end_wall(add, LA, 1, [], buttress=False, gable=V["ridge"] + .6)
    # the tower: three square storeys, each drawn in a little, four of eight sides, the spire; white limestone in the brick at every edge
    foot = {"0": [D0(3.6, 5.0)], "2": [D0(3.0, 3.6)], "1": [T(2.2, 9.0, 17.0, n=2)], "3": [T(2.2, 9.0, 17.0, n=2)]}
    y = sq_tower(add, "brick tower", [(0, z)], 14.4, 0, [(25.0, [])], t=1.3, pin=None, parapet=False, d=11.0, door=foot, about="THE TOWER (1445-1500), 130.1 m: the tallest of brick in the world. The dukes up in Trausnitz Castle, the story goes, were to be looked down on from it")
    y = sq_tower(add, "brick tower, second storey", [(0, z)], 13.2, y, [(15.0, lancets(2, 2.0, 2.4, 2.6, 10.4))], t=1.3, pin=None, fill="panels", parapet=False, d=10.7); y = sq_tower(add, "brick tower, third storey", [(0, z)], 12.4, y, [(15.0, lancets(2, 1.9, 2.3, 2.6, 10.6))], t=1.3, fill="panels", pin=(1.3, 3.0, 5.0), d=10.3)
    on = y
    for k, (h, r) in enumerate(((15.0, 5.5), (13.0, 5.2), (11.0, 4.9), (10.0, 4.5))): octagon(add, f"tower octagon {k + 1}", 0, y, z, r, h, "the storeys of eight sides" if not k else None, w=1.8 - .15 * k); y += h
    add("tower spire", spire(4.1, 130.1 - y - 2.0, y, [(0, z)], None, .15, (.9, 2.6, 3.8))); q = [(a * 4.9, z + c * 4.3) for a in (-1, 1) for c in (-1, 1)]; turrets(add, "corner turrets", q, .95, 15.0, 5.0, "the four stair turrets beside the first of them", y=on); m = Mesh()
    for a, c in q: m.lathe([(1.2, on + 14.6), (1.2, on + 15.05), (0, on + 20.1)], 8, a, c)
    add("corner turret caps", m.part(kind="roof")); W_ = Mesh(); yy = on
    for h, r in ((15.0, 5.5), (13.0, 5.2), (11.0, 4.9), (10.0, 4.5)):                              # slender shafts up every edge, a crown of gables on every storey
        for k in range(8): t = math.pi / 8 + k * Q / 2; W_.lathe([(.28, yy), (.2, yy + .5), (.2, yy + h - .4), (.34, yy + h), (.3, yy + h + .8), (0, yy + h + 2.6)], 6, (r + .12) * math.cos(t), z + (r + .12) * math.sin(t))
        for k in range(8): m = Mesh(); GC.wimperg(m, 0, yy + h - 3.4, r * .68, 3.6, 0, t=.22, d=.3, fill=False, crockets=3); t = k * Q / 2; GC.onto(W_, m, r * .93 * math.sin(t), z + r * .93 * math.cos(t), t)
        yy += h
    add("tower's white gables", {**W_.part(), "_about": "every storey ends in a crown of little gables of white limestone"})
    for s, (w_, d_, y0, y1) in enumerate(((14.4, 11.0, 0, 24.4), (13.2, 10.7, 25.2, 39.5), (12.4, 10.3, 40.2, 54.5))):
        for k in range(4):
            a, o = ((w_, d_) if k % 2 == 0 else (d_, w_)); m = Mesh(); hw = a / 2
            if k == 2 and y0 < 40: continue
            for u in (-hw + .45, hw - .45): m.box(u, o / 2 + .12, .9, .5, y0, y1)
            if s: m.box(0, o / 2 + .1, .5, .4, y0, y1)
            if s: [GC.bars(m, [(u - 1.15, y0 + 2.4), (u - 1.15, y0 + 10.4), (u, y0 + 12.6), (u + 1.15, y0 + 10.4), (u + 1.15, y0 + 2.4)], .28, o / 2 - .05, o / 2 + .25) for u in ((-2.2, 2.2))]
            GC.onto(P_ := Mesh(), m, 0, z, k * Q); add(f"tower limestone {s + 1}{'abcd'[k]}", P_.part())
    # the doors: the great west one in the tower's foot, two on either side of the nave, all of limestone with figures
    GC.portal(add, "west door", 0, zf, 3.6, 5.0, 5, .36, gable=(10.5, 9.4), h=1.7, rows=3, deep=1.4, field=True, about="THE WEST DOOR (1432), the Sacrifice of Isaac and the Man of Sorrows over it, prophets in its jambs")
    for s, n in ((-1, "north"), (1, "south")):
        for i, b in enumerate((2, 7)):
            X = GC.turned(add, s * xo, L - (b + .5) * LA["bayLen"], s * Q); nm = f"{n} door {i + 1}"; GC.portal(X, nm, 0, -.02, 2.2, 3.2, 3, .34, gable=(6.4, 5.4), h=1.4, saints=True, deep=0, about="THE FOUR SIDE DOORS: the bride's door, the mill's, the lords' and the magistrate's, as the town calls them" if s < 0 and not i else None); M = Mesh(); M.rings([[(u, yy_, e) for u, yy_ in ((-1.12, 0), (1.12, 0), (1.12, 3.2), (.75, 4.25), (0, 5.05), (-.75, 4.25), (-1.12, 3.2))] for e in (-.1, .05)]); X(f"{nm} leaves", M.part())
    # the low chapels beside the tower and beside the choir; the graves of the builders set in the walls
    for s, n in ((-1, "north"), (1, "south")):
        for nm, x0, x1, z0, z1, h in ((f"{n} tower chapel", 7.1, 13.4, F.z - .05, F.z + 7.6, 8.2), (f"{n} choir chapel", 7.4, 12.4, -L + 2.4, -L + 18.5, 8.2)):
            z1 = min(z1, -L + 3 * LA["bayLen"] - .05) if "choir" in nm else z1; add(nm, {"type": "enclosure", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "thickness": .9, "height": h, "openings": [], "glass": True, "faces": {"1" if s > 0 else "3": [T(1.9, 2.6, 5.4, n=2)], **({"0": [T(1.9, 2.6, 5.4, n=2)]} if "tower" in nm else {"2": [T(1.7, 2.6, 5.4, n=2)]})}, "at": [at(s * (x0 + x1) / 2, 0, (z0 + z1) / 2)]}); add(f"{nm} roof", {"type": "roof", "form": "shed", "width": r4(x1 - x0 + .2), "length": r4(z1 - z0), "pitch": 20, "at": [at(s * (x0 + x1 + .2) / 2, h, (z0 + z1) / 2, 0 if s < 0 else math.pi)]})
    E = Mesh()
    for s in (-1, 1):
        for b in (0, 1, 3, 4, 5, 6): zz = L - (b + .5) * LA["bayLen"]; E.box(s * (xo + .06), zz, .2, 1.3, 1.1, 3.3).box(s * (xo + .1), zz, .3, 1.5, 3.3, 3.5)
    add("grave slabs", {**E.part(), "_about": "gravestones of red marble in the walls, among them Hans von Burghausen's, the master builder's (1432), his own face under it"})


def landshut_yard(S):
    """the churchyard that became a square: setts, two rows of limes on the north, a stone cross, benches"""
    S.trees("yard limes", "linden", 11, [(S.sx0 + 4, z) for z in (-34, -22, -10, 2, 14)], pits=1.7); S.trees("choir chestnut", "chestnut", 13, [(9, S.sz0 + 6)], clear=3.0); S.benches([(S.sx0 + 4, z, Q) for z in (-28, -4, 8)]); S.cross("churchyard cross", S.sx1 - 6, S.sz0 + 9, h=4.6, steps=2, about="a cross where the churchyard was")


SL = ("roofs/slate", "slate"); INS = W("#ddd4be", "#cfc6af", "#e7dfcd", "#b4aa91"); REDM = W("#a8604c", "#99543f", "#b97362", "#7d4232"); LIME = W("#d9d0bb", "#cbc1aa", "#e4dccb", "#b3a98f"); BR = W("#b27558", "#a3684c", "#c2886a", "#8a563e")
ALL = {
    "frankfurt-cathedral": ("Frankfurt Cathedral", FR, frankfurt, fin(REDM, W("#b9705c", "#aa634f", "#c98574", "#8f5040"), roof=("roofs/slate", W("#5b6270", "#4f5663", "#6a7180", "#3f4551")), glass="cologne", webs=W("#d8b9a9", "#cbab9a", "#e3c8ba", "#b89685"), ribs=REDM, dress=W("#b8705b", "#a8624e", "#c7826d", "#8c4d3c"), foot=W("#7c4638", "#6d3b2f", "#8c5344", "#593025"), ledge=W("#7f4a3c", "#703f32", "#905848", "#5c3328"), carve={"west tower": "virgin", "transept ends": "virgin", "porch": "majesty"}, ground=lambda S, P: platz(S, P, w=22, e=16, n=16, s=16, stone="grey", rows=False, own=frankfurt_square), rules=[{"parts": ["stone dome"], "surface": "roof", "pattern": "stone/ashlar", "palette": W("#9c5745", "#8d4b3b", "#ac6855", "#74392c")}]),
        "FRANKFURT CATHEDRAL (the imperial collegiate church of St Bartholomew, c. 1250-1514, the tower closed 1867-77), no bishop's seat ever, yet kings of the Romans were chosen here from 1356 and emperors crowned from 1562 to 1792. MEASURED (map: (c) OpenStreetMap contributors, ODbL, with its parts): a cross 64 m broad and 77 m long with the tower, walls 23 m and ridges 32 m high, the nave's three cross roofs, the tower's storeys at 16, 38, 65 and 72 m and its tip at 94 m, the low chapels round it. WELL KNOWN: a short hall for a nave, the ribbed cupola. ESTIMATED: bays of 7.5 m, the vault (21.6 m), the low rooms' heights, all ornament. NOT BUILT: the low rooms are seen from outside only; Van Dyck's Lamentation, the Maria Sleep altar."),
    "st-martin-landshut": ("St Martin's Church, Landshut", LA, landshut, fin(BR, W("#e5dfd2", "#d9d2c3", "#eeeae0", "#c5bdac"), roof=("roofs/beaver tail", W("#84443a", "#743a31", "#955246", "#5f2d26")), glass="cologne", webs=W("#ece6d9", "#e0d9ca", "#f3efe5", "#cfc7b6"), ribs=W("#c9a08a", "#bb917b", "#d6b09b", "#a37a65"), spires=("stone/brick", BR), dress=LIME, foot=W("#8a5543", "#7b4939", "#9a6453", "#65392c"), ledge=LIME, ground=lambda S, P: platz(S, P, w=20, e=14, n=14, s=14, rows=False, own=landshut_yard),
            rules=[{"parts": [*(f"tower limestone {s}{k}" for s in (1, 2, 3) for k in "abcd" if (s, k) not in ((1, "c"), (2, "c"))), "tower's white gables", "west door", "west door tympanum bands", "west door gable", *(f"{d} saints {k}" for d in ("west door", "north door 1", "north door 2", "south door 1", "south door 2") for k in "abc"), *(f"{n} door {i}{k}" for n in ("north", "south") for i in (1, 2) for k in ("", " gable"))], "pattern": "stone/ashlar fine", "palette": LIME}, {"parts": ["grave slabs"], "pattern": "stone/marble", "palette": W("#8d4c42", "#7c4037", "#9c5b50", "#683229")}, {"parts": [f"{n} door {i} leaves" for n in ("north", "south") for i in (1, 2)], "pattern": "timber/boards", "palette": "oak"}, {"parts": ["corner turret caps"], "pattern": "roofs/sheet metal", "palette": "copper"},
                {"parts": [*(f"brick tower{k}" for k in ("", ", second storey", ", third storey")), *(f"tower octagon {k}" for k in (1, 2, 3, 4)), "west front", "west aisle walls", "west gable", "corner turrets", "north tower chapel", "south tower chapel", "north choir chapel", "south choir chapel"], "surface": "wall", "pattern": "stone/brick", "palette": BR}, {"parts": ["brick tower, second storey panels", "brick tower, third storey panels"], "pattern": "stone/brick", "palette": BR}, {"parts": ["church/high roof"], "surface": "wall", "pattern": "stone/brick", "palette": BR}, {"parts": ["church"], "side": "out", "surface": "wall", "pattern": "stone/brick", "palette": BR}, {"parts": ["church/buttresses"], "side": "out", "pattern": "stone/brick", "palette": BR}]),
        "ST MARTIN'S, Landshut (Hans von Burghausen, from c. 1385-1500), a brick hall on pillars barely a metre thick. MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 91 m long, the nave 28 m broad, the eaves at 30 m and the ridges at 50 and 46, the tower's three square storeys to 25, 40 and 55 m, its eight sides above them, the low chapels; the tower 130.1 m (Wikipedia; 130.6 in older books), THE TALLEST OF BRICK IN THE WORLD. WELL KNOWN: the vault 28.8 m over pillars 1 m across and 22 m high; five stone doors; the market folk of 1475, in a window of 1946, with faces of the Nazis among the torturers. ESTIMATED: bays of 6.2 m, the storeys of the octagon, all ornament. NOT BUILT: Hans Leinberger's Madonna; the four side doors stand shut."),
}
if __name__ == "__main__": run(ALL, "german_cathedrals.py")
