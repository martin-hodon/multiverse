# ENGLAND'S OTHER GOTHIC CATHEDRALS AND GREAT CHURCHES (2027-01-01), a table on minster.py (the five first ones: cathedrals_gothic.py, romanesque_late.py):
#   lichfield-cathedral  the only one with three spires           beverley-minster     two west towers, two pairs of transepts, no tower over the crossing
#   exeter-cathedral     towers over its transepts, one vault end to end, the image screen      gloucester-cathedral  the lace-crowned tower, the fan-vaulted cloister
#   hereford-cathedral   a broad low tower set all over with ball-flower       bristol-cathedral    a hall: aisles as high as the nave; three towers
#   chichester-cathedral  a spire seen from the sea, a bell tower of its own   bath-abbey           walls of glass; angels on ladders      st-mary-redcliffe    one great spire over the docks
#     python3 code/tools/archgen/english_cathedrals.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south. MEASURED, WELL KNOWN and ESTIMATED: in each `about`.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from minster import *
import greatchurch as GC
from setting import flat as flat_plan
T = lambda w, s, h, x=0, n=4, **k: {**win(w, s, h, x, **k), "tracery": n}              # a traceried window

D0 = lambda w, s: win(w, 0, s, glass=False); door = D0(2.2, 2.4)


# ================================================================ LICHFIELD
LI = fit(17.6, 8.6, bays=21, bayLen=5.2, naveW=8.8, aisleW=4.4, pierT=1.3, aisleT=1.3, crossA=8, arm=12.6, roofPitch=48, apse=5, ambulatory=False, chancelBays=2, sideApse=0, transeptRose=False, aisleWin=2.6, lights=2, frontH=21.0, towerW=9.0, towerH=12.6, pierR=.8, aisleDoors=[{"bay": 14, "x": -1, "w": 2.0, "h": 3.4}],
         front={"h": [11.9, 8.8], "portal": [4.2, 3.6], "sidePortal": [2.4, 3.2], "towerOut": 2.6, "mid": T(5.4, .5, 3.4, n=6), "towerMid": win(1.0, 1.0, 5.0), "gallery": [], "belfry": {"width": 1.7, "gap": 1.1, "pier": 1.2}, "buttress": [], "courses": [8.5, 11.8, 20.7], "gable": 7.6, "doors": {"below": .9}})
def lichfield(add, P, A):
    F = Front(LI); y = F.top; z = F.z; V = levels(LI); zc = zcross(LI); b = LI["bayLen"]; h = LI["towerW"] / 2; xo = F.body / 2; TW = A["parts"]["towers"]; TW["faces"]["0"][1]["openings"] = []; [t[-1].update(openings={**t[-1]["openings"], "sill": 1.2, "springing": 7.4}) for t in (TW["tiers"], *TW["faces"].values())]
    for nm, x, w, sp, n in (("north door", -F.side, 2.4, 3.2, 3), ("middle door", 0, 4.2, 3.6, 4), ("south door", F.side, 2.4, 3.2, 3)): GC.portal(add, nm, x, z, w, sp, n, .34, saints=x == 0, h=1.7, plinth=.7, deep=1.5 if x == 0 else 0, about="THE THREE DOORS, the middle one a deep porch with the apostles in it" if x < 0 else None)
    # THE WALL OF SAINTS: rows of niches from side to side, a hundred and more figures
    for i, (x0, x1, y0, hh, n) in enumerate(((-F.half + .5, F.half - .5, 8.95, 2.5, 25), (-F.half + .5, -F.inner - .1, 12.25, 2.5, 7), (F.inner + .1, F.half - .5, 12.25, 2.5, 7), (-F.half + .5, -F.inner - .1, 15.2, 2.5, 7), (F.inner + .1, F.half - .5, 15.2, 2.5, 7), (-F.half + .5, -F.inner - .1, 18.1, 2.2, 7), (F.inner + .1, F.half - .5, 18.1, 2.2, 7),
                                             (-F.half + .5, -F.side - 2.9, 5.2, 2.6, 1), (-F.side + 2.9, -F.inner + .9, 5.2, 2.6, 1), (F.inner - .9, F.side - 2.9, 5.2, 2.6, 1), (F.side + 2.9, F.half - .5, 5.2, 2.6, 1))): GC.image_wall(add, f"saints {i + 1}", x0, x1, y0, z, n, hh, .5, about="THE WALL OF SAINTS: in the long row over the doors the kings of England from Edgar to Henry I, about them prophets, apostles and bishops, 113 figures, most of them carved anew in 1877-84" if not i else None)
    GC.image_wall(add, "gable saints", -2.6, 2.6, 21.5, z - .05, 5, 2.0, .5); GC.image_wall(add, "gable Christ", -.7, .7, 24.2, z - .05, 1, 2.3, .5); M = Mesh(); [GC.lights(M, *sorted((q * 2.9, q * (F.inner - .1))), 12.2, 20.4, z, 1, .14, .34) for q in (-1, 1)]; add("west window lace", M.part())
    O = Mesh(); [O.lathe([(1.2, 0), (1.2, .8), (1.0, 1.0), (1.0, y + 1.0), (1.25, y + 1.2), (1.25, y + 1.8), (0, y + 6.2)], 8, q * (F.half - .1), z - .5) for q in (-1, 1)]; add("front stair turrets", {**O.part(), "_about": "the slim stair turrets at the front's corners"})
    add("west spires", spire(3.9, 58.0 - y - 1.0, y, [(q * F.side, F.tz) for q in (-1, 1)], "THE WEST SPIRES, 58 m", .2, (1.0, 2.6, 3.8)))
    SL_ = Mesh()                                                                                     # the spires' little gabled lights, tier over tier
    for X, Z, R0, y0, H in ((-F.side, F.tz, 3.9, y, 58.0 - y - 1.0), (F.side, F.tz, 3.9, y, 58.0 - y - 1.0), (0, zc, 5.0, 35.1, 41.0)):
        for t in (.22, .4, .57, .72):
            r = R0 * (1 - t) * .93; yy = y0 + H * t; w_ = .9 * (1 - t) + .25
            for k in range(4): an = k * Q; cx, cz = X + r * math.sin(an), Z + r * math.cos(an); (SL_.box(cx, cz, w_ if k % 2 == 0 else .5, .5 if k % 2 == 0 else w_, yy - .3, yy + w_ * 1.5), SL_.lathe([(w_ * .75, yy + w_ * 1.5 - .02), (0, yy + w_ * 3.0)], 4, cx, cz))
    add("spire lights canopies", SL_.part())
    c = crossing_tower(add, LI, 18.6, [(7.0, lancets(3, 1.2, .8, 1.6, 4.4)), (9.5, lancets(2, 2.0, 1.4, 1.2, 6.0))], w=11.4, pin=(1.6, 3.2, 4.6), about="THE MIDDLE TOWER, its spire shot down in the siege of 1646 and built anew"); add("middle spire", spire(5.0, 77.0 - c - 1.0, c, [(0, zc)], "THE MIDDLE SPIRE, 77 m: with the two in the west the LADIES OF THE VALE, the only three medieval spires on one church in England", .25, (1.0, 3.0, 4.4)))
    for q, n in ((-1, "north"), (1, "south")):                                                      # the arms' ends, and the low chapels along their east sides
        GC.arm_front(add, LI, V, q, zc, flame=False, n=3, about="THE ARMS' DOORS, the south one with its saints" if q > 0 else None); x0, x1 = xo + 1.0, xo + LI["arm"] - .3; d = 4.6; ops = [T(2.2, 2.6, 6.0, u, 3) for u in (-3.6, 0, 3.6)]
        add(f"{n} arm chapels", {**enc(x1 - x0, d, 10.6, q * (x0 + x1) / 2, 0, zc - b - d / 2 - .6, [], .9), "glass": True, "interior": True, "faces": {"2": ops, "1" if q > 0 else "3": [win(1.1, 0, 2.1, glass=False)]}}); add(f"{n} arm chapels top", flat(x1 - x0 - .3, d - .3, q * (x0 + x1) / 2, 10.2, zc - b - d / 2 - .6)); GC.openrail(add, f"{n} arm chapels rail", [[(q * (x0 + .2), zc - b - d - .5), (q * (x1 - .1), zc - b - d - .5), (q * (x1 - .1), zc - b - .9)]], 10.58, 1.0)
    # the chapter house beyond its little passage, on the north
    R = 6.6; L = F.L / 2; cz = L - 14.5 * b; ap = R * math.cos(math.pi / 8); cx = -(xo + 2.6 + ap); chapter_house(add, cx, cz, R, 8, h=11.5, rise=5.0, door=0, turn=Q, about="THE CHAPTER HOUSE (1249), two storeys, the upper one the library with the Gospels of St Chad")
    xm = (-(xo) + cx + ap) / 2; wl = -xo - cx - ap + .5; add("chapter house passage", {"type": "box", "width": r4(wl), "length": .7, "height": 4.6, "at": [at(xm, 0, cz + q * 1.75) for q in (-1, 1)]}); add("chapter house passage top", flat(wl, 4.2, xm, 4.55, cz))


# ================================================================ BEVERLEY
BE = fit(20.4, 9.6, bays=18, bayLen=5.3, naveW=8.9, aisleW=4.6, pierT=1.3, aisleT=1.2, crossA=10, arm=11.0, armAisles=2, roofPitch=54, apse=0, eastWindow=[{"openings": [T(6.6, 6.4, 13.4)]}], transeptRose=True, aisleWin=2.4, frontH=27.0, towerW=8.4, towerH=23.0, pierR=.8,
         front={"h": [8.6, 15.4], "portal": [4.0, 3.4], "sidePortal": [2.2, 3.4], "towerOut": .8, "mid": T(6.2, .9, 8.4), "towerMid": lancets(1, 2.6, .7, 2.0, 9.6), "gallery": [], "belfry": {"width": 1.8, "gap": 1.1, "pier": 1.0}, "buttress": [[0, 8.6, 1.7], [8.6, 27, 1.3], [27, 44, .8]], "courses": [8.6, 24.0, 27.0], "gable": 8.0, "doors": {"below": .8}})
def beverley(add, P, A):
    F = Front(BE); y = F.top; jambs(add, F, [(0, 2.0)], n=2, step=.7, scale=.95, y=1.2); end_wall(add, BE, -1, aisle=[win(2.0, 2.6, 6.0)]); pins(add, "west tower pinnacles", 1.3, 3.2, 4.0, [(s * F.side + a * 3.7, y, F.tz + b * 3.6) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)], "THE TWO WEST TOWERS (c. 1390-1420), the finest Perpendicular pair in England; Hawksmoor drew on them for Westminster")
    arms2(add, BE, r4(-F.L / 2 + 3.5 * 5.3), 20.5, 9.0, 6.5, lancets(3, 1.3, .9, 3.0, 13.0), "THE LESSER TRANSEPTS, east of the great ones", pitch=54)
    z = zcross(BE); V = levels(BE); add("crossing turret", {**enc(6.0, 6.0, 7.0, 0, V["ridge"] - 4.0, z, lancets(2, 1.2, .8, 4.0, 5.4), .6), "_about": "the low lantern over the crossing, where no tower was ever risked again after the first fell in 1213"}); add("crossing turret cap", {"type": "roof", "form": "hip", "width": 6.0, "length": 6.0, "pitch": 42, "overhang": .2, "at": [at(0, V["ridge"] + 3.0, z)]})


# ================================================================ EXETER
EX = fit(20.7, 10.4, bays=15, bayLen=6.1, naveW=9.6, aisleW=4.3, pierT=1.5, aisleT=1.3, crossA=6, noTransept=True, arm=0.0, roofPitch=40, apse=0, eastWindow=[{"openings": [T(7.0, 7.4, 13.0, n=6)]}], aisleWin=3.6, pierR=.95,
         aisleDoors=[{"bay": 3, "x": -1, "w": 2.4, "h": 3.8}])
flatfront(EX, D0(3.2, 3.6), T(8.0, 10.6, 12.4, n=6))
def exeter(add, P, A):
    F = Front(EX); z = F.z; V = levels(EX); xi = EX["naveW"] / 2 + EX["pierT"]; b = EX["bayLen"]; L = F.L / 2; xo = F.body / 2
    end_wall(add, EX, 1, [win(2.0, 0, 2.8, glass=False)], about="THE WEST END above and behind the screen: a great window with a wheel of tracery", buttress=False); end_wall(add, EX, -1, [win(2.2, 3.0, 7.0)], door=door)
    # THE IMAGE SCREEN before it: three doors in a wall of angels, kings and apostles, a battlement over them
    x1 = xo + 1.0; d = 1.7; xs = xi + EX["aisleW"] / 2; out = [(-x1, 0), (-x1, 8.4), (x1, 8.4), (x1, 0)]
    arch = lambda x, w, s: [(x + w / 2, 0)] + [(x + w / 2 - w * (1 - math.cos(a)), s + w * math.sin(a)) for a in (math.radians(7.5 * k) for k in range(9))] + [(x - w / 2 + w * (1 - math.cos(a)), s + w * math.sin(a)) for a in (math.radians(7.5 * k) for k in range(7, -1, -1))] + [(x - w / 2, 0)]
    for x, w, s in ((xs, 1.9, 2.3), (0, 2.8, 2.8), (-xs, 1.9, 2.3)): out += arch(x, w, s)
    add("image screen", {"type": "screen", "outline": [[r4(a), r4(b_)] for a, b_ in out[::-1]], "t": d, "at": [at(0, 0, z + d)], "_about": "THE IMAGE SCREEN (1342-c. 1470), three doors in a wall of angels, kings, apostles and prophets, the largest gathering of 14th-century figures in England"}); zs = z + d
    for nm, x, w, s in (("north door", -xs, 1.9, 2.3), ("middle door", 0, 2.8, 2.8), ("south door", xs, 1.9, 2.3)): GC.portal(add, nm, x, zs, w, s, 2, .2, saints=False, deep=0, plinth=.5)
    runs = [(-x1 + .35, -xs - 1.55, 2), (-xs + 1.55, -2.1, 3), (2.1, xs - 1.55, 3), (xs + 1.55, x1 - .35, 2)]
    for i, (a, c, _) in enumerate(runs): n = max(1, round((c - a) / .85)); GC.image_wall(add, f"angels and kings {i + 1}", a, c, 1.5, zs, n, 3.0, .7, about="kings of Judah and England, seated, an angel bearing each" if not i else None)
    GC.image_wall(add, "apostles", -x1 + .35, x1 - .35, 5.55, zs, 28, 2.35, .6, about="the apostles, prophets and evangelists, and in the middle a king and a bishop"); B_ = Mesh(); k = 21; s = 2 * x1 / k
    for i in range(k):
        if i % 2 == 0: B_.box(-x1 + s * (i + .5), zs - .25, s * .9, .5, 9.1, 9.9)
    B_.box(0, zs - .2, 2 * x1 + .3, .8, 8.38, 8.7).box(0, zs - .25, 2 * x1, .5, 8.68, 9.15); add("screen parapet", B_.part()); [add(f"{n} screen pier", {"type": "box", "width": 1.5, "length": d + 1.0, "height": 9.6, "at": [at(q * (x1 + .5), 0, z + d / 2 + .3)]}) for q, n in ((-1, "north"), (1, "south"))]
    pins(add, "screen pinnacles", 1.2, 1.4, 2.6, [(q * (x1 + .5), 9.55, z + d / 2 + .5) for q in (-1, 1)])
    # the gable over the great window: its own window, Saint Peter in a niche, panels beside
    M = Mesh(); GC.lights(M, -5.4, -4.3, 9.2, V["wall"] - .2, z, 1, .14, .3); GC.lights(M, 4.3, 5.4, 9.2, V["wall"] - .2, z, 1, .14, .3); GC.lights(M, -3.0, 3.0, V["wall"] + .3, V["wall"] + 2.9, z, 7, .14, .34, False); add("west gable lace", M.part()); GC.image_wall(add, "gable saint", -.75, .75, V["wall"] + 3.2, z - .05, 1, 2.2, .6)
    O = Mesh(); h = V["wall"] + 1.5; [O.box(q * (xi - .5), z + .5, 1.7, 1.5, 0, h).lathe([(1.0, h - .05), (.8, h + 1.4), (0, h + 5.6)], 8, q * (xi - .5), z + .5) for q in (-1, 1)]; add("west buttresses", O.part())
    # the two Norman towers that stand where the transepts are
    w = 11.4; h0 = 20.0; x = xo + w / 2 - .5; zt = zcross(EX) - 1.0; blind = lancets(4, .9, .7, 1.0, 3.6); tw = [(s * x, zt) for s in (-1, 1)]
    y = sq_tower(add, "transept towers", tw, w, 0, [(h0, []), (6.0, blind), (6.0, blind), (6.0, lancets(2, 1.7, 1.2, 1.2, 3.4))], pin=(1.9, 2.4, 2.4), t=1.4, door={"0": [D0(1.6, 2.4)]}, about="THE TRANSEPT TOWERS (Norman, c. 1114-1200), 38 m, one over either arm where other churches have one in the middle; the north one holds Peter, a bell of four tonnes"); N = Mesh()
    for s in (-1, 1):                                                                               # blind arcades round them, and a great window let into each in 1300
        for f in range(4):
            if f == (3 if s > 0 else 1): continue
            m = Mesh()
            for y0, y1 in ((h0 + .3, h0 + 5.4), (h0 + 6.3, h0 + 11.4)):
                for i in range(8): u = -w / 2 + 1.0 + (w - 2.0) * i / 7; m.lathe([(.16, y0), (.11, y0 + .3), (.11, y1 - 1.0), (.18, y1 - .7)], 6, u, w / 2 + .12)
                for i in range(7): u = -w / 2 + 1.0 + (w - 2.0) * (i + .5) / 7; GC.bars(m, [(u + (w - 2) / 14 * math.cos(t), y1 - .7 + (w - 2) / 14 * math.sin(t)) for t in (math.pi * j / 8 for j in range(9))], .22, w / 2 - .05, w / 2 + .3)
            c_, s_ = math.cos(f * Q), math.sin(f * Q); o = len(N.V); N.V += [(a * c_ + e * s_ + s * x, b_, -a * s_ + e * c_ + zt) for a, b_, e in m.V]; N.F += [tuple(i + o for i in t) for t in m.F]
    add("tower arcades lace", N.part()); G_ = Mesh(); GC.lights(G_, -2.0, 2.0, 7.0, 15.0, .02, 4, .2, .34); add("transept windows lace", G_.part(at=[at(s * (x + w / 2), 0, zt, s * Q) for s in (-1, 1)]))
    for s, n in ((-1, "north"), (1, "south")): add(f"{n} tower window", {"type": "screen", "outline": [[-1.95, 7.1], [-1.95, 14.8], [1.95, 14.8], [1.95, 7.1]], "t": .12, "at": [at(s * (x + w / 2 + .06), 0, zt, s * Q)]})
    # the low east end: side chapels, and the Lady chapel between and beyond them
    chapel(add, EX, 11.0, 22.8, 11.6, side=[T(3.0, 2.4, 7.0, q, 4) for q in (-5.8, -1.6)], end=[T(6.0, 2.6, 6.2, n=6)], pitch=26, about="THE LADY CHAPEL"); ze = -L - EX["pierT"] / 2
    A["parts"]["Lady chapel"]["faces"]["3"] = [T(3.0, 2.4, 7.0, q, 4) for q in (5.8, 1.6)]
    for q, n in ((-1, "north"), (1, "south")):
        w_ = xo - 5.5 + .05; add(f"{n} east chapel", {**enc(w_, 11.2, 11.4, q * (5.5 + w_ / 2 - .05), 0, ze - 5.55, [], .9), "glass": True, "interior": True, "faces": {"1" if q > 0 else "3": [*(T(3.0, 2.6, 6.6, u, 3) for u in (-2.6, 2.6)), win(1.1, 0, 2.1, glass=False)], "2": [T(3.2, 2.6, 6.6, n=4)]}}); add(f"{n} east chapel top", flat(w_ - .3, 10.9, q * (5.5 + w_ / 2 - .05), 11.0, ze - 5.55)); GC.openrail(add, f"{n} east chapel rail", [[(q * (xo - .1), ze - .2), (q * (xo - .1), ze - 11.0), (q * 5.7, ze - 11.0)]], 11.38, 1.1)
    # the north porch to the green, and the chapter house beyond the south tower
    GC.porch(add, "north porch", -xo - .3, L - 3.5 * b, -Q, 7.0, 5.6, 11.4, (3.0, 3.2), (5, 1), "THE NORTH PORCH, to the green")
    hx, hz = x + w / 2 + 4.0 + 5.5, zt - 3.0; side = [T(2.6, 4.4, 8.4, u, 3) for u in (-7.2, -2.4, 2.4, 7.2)]
    add("chapter house", {"type": "enclosure", "plan": {"rect": [11.0, 20.0]}, "thickness": 1.1, "height": 12.4, "openings": [], "interior": True, "faces": {"0": [win(2.2, 0, 2.6, glass=False)], "1": side, "3": side, "2": [T(5.6, 4.0, 7.4, n=5)]}, "at": [at(hx, 0, hz)], "_about": "THE CHAPTER HOUSE (1225-1412), a painted wooden roof over it"})
    add("chapter house roof", {"type": "roof", "form": "gable", "width": 11.0, "length": 20.0, "pitch": 24, "overhang": .2, "at": [at(hx, 12.4, hz)]}); add("chapter house buttresses", {"type": "box", "width": 1.3, "length": .9, "height": 11.0, "at": [at(hx + q * 5.9, 0, hz + u) for q in (-1, 1) for u in (-9.4, -4.8, 0, 4.8, 9.4)]}); add("chapter house benches", {"type": "box", "width": .6, "length": 15, "height": .5, "at": [at(hx + q * 4.1, 0, hz) for q in (-1, 1)]})


def exeter_green(S):
    """Cathedral Green on the north: Richard Hooker in marble, sitting among the trees"""
    S.doorways(mix("#c4b595", .22), also=("west aisle walls",)); x, z = S.x0 - 15, S.z1 - 12; S.pave("Hooker's court", [(x - 3, z - 3), (x - 3, z + 3), (x + 3, z + 3), (x + 3, z - 3)], "grey"); S.figure("Richard Hooker", x, z, about="RICHARD HOOKER (1554-1600), who was born in Exeter, in marble on the green", pose="seated", of="marble")


# ================================================================ GLOUCESTER
GL = fit(20.7, 11.0, bays=16, bayLen=5.9, naveW=10.3, aisleW=5.0, pierT=1.6, aisleT=1.4, crossA=9, arm=9.0, roofPitch=34, apse=0, eastWindow=[{"openings": [T(9.4, 7.0, 13.0, n=7)]}], transeptRose=False, aisleWin=2.8, pierR=.86, vaultRise=6.0, arcadeRise=1.865,
         aisleDoors=[{"bay": 1, "x": 1, "w": 2.6, "h": 4.0}, {"bay": 1, "x": -1, "w": 1.8, "h": 3.2}, {"bay": 7, "x": -1, "w": 1.8, "h": 3.2}])
flatfront(GL, D0(2.6, 2.6), T(8.0, 6.6, 13.4, n=6))
def lace(add, nm, x, y, z, w, h=5.0, about=None):
    """the pierced crown of a Perpendicular tower: open parapet, four openwork pinnacles"""
    m = Mesh(); k = int(w / 1.25) * 2 + 1; s = w / k
    for q in (-1, 1):
        for a in range(k):
            u = -w / 2 + s * (a + .5)
            if a % 2 == 0: m.box(u, q * (w / 2 - .2), s * .5, .35, y, y + 2.2); m.box(q * (w / 2 - .2), u, .35, s * .5, y, y + 2.2)
        m.box(0, q * (w / 2 - .2), w, .45, y + 1.35, y + 1.6); m.box(q * (w / 2 - .2), 0, .45, w, y + 1.35, y + 1.6)
    for a in (-1, 1):
        for b in (-1, 1):
            X, Z, r = a * (w / 2 - .5), b * (w / 2 - .5), .85
            for c in (-1, 1):
                for d in (-1, 1): m.box(X + c * r, Z + d * r, .42, .42, y, y + h); m.lathe([(.32, y + h + .5), (.0, y + h + 2.6)], 4, X + c * r, Z + d * r)
            for yy in (y + h * .5, y + h): m.box(X, Z, 2 * r + .6, 2 * r + .6, yy, yy + .5)
            m.lathe([(r * .95, y + h + .5), (.0, y + h + 5.0)], 8, X, Z)
    add(nm, {**m.part(at=[at(x, 0, z)]), **({"_about": about} if about else {})})


def gloucester(add, P, A):
    F = Front(GL); V = levels(GL); b = GL["bayLen"]; L = F.L / 2; zc = zcross(GL); xi = GL["naveW"] / 2 + GL["pierT"]; z = F.z
    end_wall(add, GL, 1, [T(2.6, 2.6, 5.6, n=3)], about="the WEST END (c. 1420), a great window of nine lights and turrets"); end_wall(add, GL, -1, [win(2.2, 3.0, 7.0)], door=door, about="THE GREAT EAST WINDOW over this wall (c. 1350), 22 m by 12: glass in memory of the bowmen of Crecy")
    D_ = Mesh(); h = GL["spring"]; xp = (GL["naveW"] + GL["pierT"]) / 2; D_.lathe([(1.36, 0), (1.36, .3), (1.22, .42), (1.12, .5), (1.12, h - .62), (1.2, h - .6), (1.2, h - .48), (1.14, h - .44), (1.34, h - .14), (1.34, h - .02), (.9, h - .02)], 28)
    add("nave drums", {**D_.part(at=[at(q * xp, 0, L - b * k) for k in range(1, GL["crossA"]) for q in (-1, 1)]), "_about": "THE NORMAN DRUMS of the nave (from 1089), plain round piers 9 m high and over 2 m thick, round arches on them, their stone still red from the fire of 1122"})
    # the west front's own: panels over the whole wall, two openwork turrets, battlements up the gable
    M = Mesh(); [GC.lights(M, *sorted((q * 4.3, q * (xi - 1.6))), y0, y1, z, 1, .14, .3, False) for q in (-1, 1) for y0, y1 in ((.6, 5.6), (5.8, 11.0), (11.2, 16.4), (16.6, V["wall"]))]; GC.bars(M, [(-4.6, 5.7), (4.6, 5.7)], .35, z, z + .5); GC.lights(M, -3.2, 3.2, V["wall"] + .4, V["wall"] + 2.6, z - .05, 7, .14, .32, False); add("west panels lace", M.part())
    GC.portal(add, "west door", 0, z, 2.6, 2.6, 2, .36, saints=False, deep=0, plinth=.6); R = V["ridge"]; GC.openrail(add, "west gable rail", [[(-xi + 1.0, z - .7), (xi - 1.0, z - .7)]], V["wall"] - .1, 1.2)
    O = Mesh()
    for q in (-1, 1):
        x = q * (xi - .75); h = V["sill"] + 3.0
        for dx in (-.55, .55):
            for dz in (-.55, .55): O.box(x + dx, z + .9 + dz, .28, .28, h - .1, h + 7.0).lathe([(.26, h + 6.9), (0, h + 9.0)], 4, x + dx, z + .9 + dz)
        O.box(x, z + .9, 1.5, 1.5, h + 3.4, h + 3.7).box(x, z + .9, 1.5, 1.5, h + 6.6, h + 6.95).lathe([(.7, h + 6.9), (.5, h + 8.2), (0, h + 12.0)], 8, x, z + .9)
    add("west turrets lace", {**O.part(), "_about": "the two openwork turrets of the west front"}); A["parts"].pop("west pinnacles"); A["build"].remove("west pinnacles")
    GC.raised(add, "choir clerestory", xi + .6, -L - GL["pierT"] - .3, zc - b + .3, V["wall"] - 1.2, 28.6, b, 1.6, "THE CHOIR, taller than the nave: its Norman walls cut open and cased from 1337 on in a cage of stone and glass up to 29 m")
    chapel(add, GL, 9.6, 27.0, 13.0, side=[T(3.6, 2.6, 8.2, x, 4) for x in (-9.6, -4.8, 0, 4.8, 9.6)], end=[T(6.2, 2.6, 7.0, n=5)], pitch=24, about="THE LADY CHAPEL (c. 1470), a lantern of glass"); ze = -L - GL["pierT"] / 2
    GC.openrail(add, "Lady chapel rail", [[(q * 4.9, ze - .6), (q * 4.9, ze - 26.8)] for q in (-1, 1)], 12.95, 1.1)
    for q, n in ((-1, "north"), (1, "south")): add(f"{n} chantry", {**enc(4.4, 6.2, 9.4, q * (4.8 + 1.9), 0, ze - 13.2, [], .7), "faces": {"1" if q > 0 else "3": [T(3.2, 2.2, 5.6, n=3)], "2": [win(1.1, 0, 2.1, glass=False)]}, "glass": True, "interior": True}); add(f"{n} chantry top", flat(4.2, 6.0, q * 6.7, 9.0, ze - 13.2)); GC.openrail(add, f"{n} chantry rail", [[(q * 4.9, ze - 10.2), (q * 8.8, ze - 10.2), (q * 8.8, ze - 16.2), (q * 4.9, ze - 16.2)]], 9.38, 1.0)
    # the tower: panels on every storey, a crown one sees through
    bl = lancets(2, 2.3, 1.5, 3.0, 11.0); y = crossing_tower(add, GL, V["wall"], [(17.2, bl), (18.3, bl)], w=13.6, pin=(.9, .1, .2), about="THE GREAT TOWER (c. 1450), 57 m to its crown and 69 to its pinnacles, its panelling the same from storey to storey"); lace(add, "tower crown", 0, y, zc, 13.8, 6.8, about="its CROWN, pierced through and through"); TM = Mesh(); w = 6.8
    for k in range(4):
        N = Mesh(); y0 = V["ridge"] - 2.0
        for a, c in ((y0, V["wall"] + 16.6), (V["wall"] + 17.5, y - .6)):
            GC.lights(N, -w + 1.3, -4.1, a, c, w, 2, .16, .3); GC.lights(N, 4.1, w - 1.3, a, c, w, 2, .16, .3); GC.lights(N, -.75, .75, a, c, w, 1, .16, .3); GC.bars(N, [(-w + 1.3, a + (c - a) * .5), (-4.1, a + (c - a) * .5)], .2, w, w + .34); GC.bars(N, [(4.1, a + (c - a) * .5), (w - 1.3, a + (c - a) * .5)], .2, w, w + .34)
        N.box(w - .3, w - .3, 1.5, 1.5, V["wall"], y - .1); c_, s_ = math.cos(k * Q), math.sin(k * Q); o = len(TM.V); TM.V += [(a * c_ + d * s_, b_, -a * s_ + d * c_) for a, b_, d in N.V]; TM.F += [tuple(i + o for i in f) for f in N.F]
    add("tower panels lace", TM.part(at=[at(0, 0, zc)]))
    # the south porch, the monks' cloister and their chapter house, where the map has them
    xo = F.body / 2; GC.porch(add, "south porch", xo + .3, L - 1.5 * b, Q, 7.4, 7.6, 12.0, (3.2, 3.4), (7, 2), "THE SOUTH PORCH (c. 1420), the way in: over its arch the saints set up in 1871")
    cw = 45.0; cx, cz = -(xo + 2.8 + cw / 2), zc + b + 2.0 + cw / 2; cloister(add, cx, cz, cw, cw, walk=4.0, h=5.2, bay=4.2, door=[(1, L - 1.5 * b - cz), (1, L - 7.5 * b - cz), (2, 5.0)], tracery=4, about="THE CLOISTER (c. 1351-1412), the first great FAN VAULTS anywhere over its walks; twenty carrels for the monks' desks in the south one")
    hx, hw, hl = cx + 5.0, 11.0, 21.0; hz = cz - cw / 2 - hl / 2 + .1; small = [win(1.4, 3.4, 6.4, u) for u in (-7, -2.4, 2.4, 7)]
    add("chapter house", {"type": "enclosure", "plan": {"rect": [hw, hl]}, "thickness": 1.1, "height": 9.0, "openings": [], "interior": True, "faces": {"0": [win(2.0, 0, 2.4, glass=False)], "1": small, "3": small, "2": [T(4.2, 2.6, 4.9, n=5)]}, "at": [at(hx, 0, hz)], "_about": "THE CHAPTER HOUSE (11th century), where William the Conqueror ordered Domesday Book at Christmas 1085"})
    add("chapter house roof", {"type": "roof", "form": "gable", "width": hw, "length": hl, "pitch": 40, "overhang": .2, "at": [at(hx, 9.0, hz)]}); add("chapter house benches", {"type": "box", "width": .6, "length": hl - 3, "height": .5, "at": [at(hx + q * (hw / 2 - 1.4), 0, hz) for q in (-1, 1)]})
    for q, n in ((-1, "north"), (1, "south")):                                                      # a turret at each corner of the arms
        xa = xo + GL["arm"]; turrets(add, f"{n} arm turrets", [(q * (xa - .2), zc + s * (b + .6)) for s in (-1, 1)], .9, V["wall"] + 3.0, 4.0)


# ================================================================ HEREFORD
HE = fit(19.5, 9.4, bays=15, bayLen=5.6, naveW=9.6, aisleW=4.8, pierT=1.5, aisleT=1.3, crossA=7, arm=9.0, roofPitch=40, apse=0, eastWindow=[{"openings": [win(1.5, 7.0, 13.4, -2.7), win(1.8, 7.0, 14.6), win(1.5, 7.0, 13.4, 2.7)]}], transeptRose=False, aisleWin=2.6, pierR=1.0)
flatfront(HE, D0(3.2, 3.0), T(6.4, 7.6, 12.6, n=5))
def hereford(add, P, A):
    F = Front(HE); V = levels(HE); z = F.z
    end_wall(add, HE, 1, [T(2.6, 3.0, 5.6, n=3)], about="the WEST FRONT of 1904-08, in place of one that came down with its tower in 1786"); end_wall(add, HE, -1, [win(2.0, 3.0, 6.0)], door=door); arms2(add, HE, r4(-F.L / 2 + 2 * 5.6), 11.0, 9.6, 6.0, lancets(2, 1.5, 1.2, 3.0, 7.2), "the eastern transepts")
    chapel(add, HE, 10.0, 24.0, 12.0, side=[win(1.5, 4.0, 8.0, x) for x in (-9, -4.5, 0, 4.5, 9)], end=[win(1.2, 3.6, 7.4, x) for x in (-3.2, -1.6, 0, 1.6, 3.2)], pitch=48, about="THE LADY CHAPEL (c. 1220-40), lancets in a row")
    b = lancets(4, 1.25, .75, 2.0, 8.4); y = crossing_tower(add, HE, V["wall"], [(13.0, b), (13.6, b)], w=13.6, pin=(2.2, 3.2, 3.4), about="THE TOWER (c. 1310), 50 m, once with a spire of lead; fifteen hundred ball-flowers are cut round its windows"); c = 6.8
    bf = Mesh(); zc = zcross(HE)
    for q in (-1, 1):
        for k in range(23):
            for yy in (V["wall"] + .9, V["wall"] + 14.0, y - .8): u = -6.2 + 12.4 * k / 22; bf.box(u, zc + q * (c + .1), .22, .3, yy, yy + .22); bf.box(q * (c + .1), zc + u, .3, .22, yy, yy + .22)
    add("ball-flowers", {**bf.part(at=[at(0, 0, 0)]), "_about": "BALL-FLOWER, the ornament of its day, run along every edge"})
    cw = 32.0; cloister(add, F.body / 2 + 3.4 + cw / 2, zcross(HE) + 7.6 + cw / 2, cw, cw, walk=3.8, h=4.6, door=[(3, cw / 2 - 7)], about="the Bishop's Cloister; the library beyond it keeps 1,500 books on their chains and the MAPPA MUNDI")
    add("north porch", {"type": "enclosure", "plan": {"rect": [7.0, 7.4]}, "thickness": 1.1, "height": 9.4, "openings": [], "interior": True, "faces": {"3": [win(3.4, 0, 3.0, glass=False)]}, "at": [at(-(F.body / 2 + 3.1), 0, z - 20.0)], "_about": "THE NORTH PORCH of Bishop Booth (1519)"}); add("north porch roof", {**flat(7.6, 8.0, -(F.body / 2 + 3.1), 9.4, z - 20.0)})


# ================================================================ BRISTOL
BR = fit(16.0, hall=True, noTransept=True, bays=17, bayLen=5.4, naveW=9.2, aisleW=5.0, pierT=1.3, aisleT=1.3, crossA=7, arm=0.0, roofPitch=30, apse=0, eastWindow=[{"openings": [T(7.0, 3.6, 8.8, n=6)]}], transeptRose=False, aisleWin=3.2, pierR=.85, frontH=20.0, towerW=8.6, towerH=17.0, clerSpring=0, vaultRise=6.4,
         front={"h": [8.0, 9.6], "portal": [3.8, 3.2], "sidePortal": [0, 0], "towerFoot": [win(1.8, 2.6, 5.4)], "towerOut": 1.0, "mid": rose(6.4, 4.8), "towerMid": lancets(2, 1.4, .9, 1.6, 6.0), "gallery": [], "belfry": {"width": 1.6, "gap": 1.1, "pier": 1.1}, "buttress": [[0, 8, 1.6], [8, 20, 1.2], [20, 33, .8]], "courses": [8.0, 17.6, 20.0], "gable": 6.0, "doors": {"below": .8}})
def bristol(add, P, A):
    F = Front(BR); V = levels(BR); y = F.top; jambs(add, F, [(0, 1.9)], n=1, step=.7, scale=.9, y=1.2); pins(add, "west tower pinnacles", 1.6, 2.6, 4.0, [(s * F.side + a * 3.8, y, F.tz + b * 3.6) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)], "THE WEST TOWERS of J. L. Pearson (1888), after G. E. Street's nave of 1868-77")
    end_wall(add, BR, -1, aisle=[]); arms2(add, BR, zcross(BR), V["wall"] - 1.0, 10.8, 7.0, [T(5.0, 3.0, 9.0, n=5)], "the transepts", nm="transept", pitch=34); b = lancets(5, .95, .55, 2.0, 7.4); crossing_tower(add, BR, V["wall"] + 1.2, [(10.5, b), (10.5, b)], w=12.4, pin=(1.7, 2.6, 4.2), about="THE MIDDLE TOWER (c. 1470), its storeys one long row of narrow lights")


# ================================================================ CHICHESTER
CI = fit(18.6, 8.8, bays=18, bayLen=5.3, naveW=8.6, aisleW=8.6, aisles=2, pierT=1.4, aisleT=1.2, aislePitch=12, flyerStages=2, crossA=8, arm=5.0, roofPitch=48, apse=0, eastWindow=[{"openings": [win(1.3, 6.2, 11.4, -2.3), win(1.5, 6.2, 12.2), win(1.3, 6.2, 11.4, 2.3), rose(3.4, 15.2)][:3]}], transeptRose=False, aisleWin=2.4, pierR=.9, frontH=19.4, towerW=9.4, towerH=14.0,
         front={"h": [8.0, 11.0], "portal": [4.0, 3.2], "sidePortal": [0, 0], "towerFoot": [win(1.6, 2.6, 5.0)], "towerOut": -1.4, "mid": T(4.6, .9, 5.4), "towerMid": lancets(2, 1.2, 1.0, 2.0, 6.4), "gallery": [], "belfry": {"width": 1.3, "gap": 1.0, "pier": 1.0}, "buttress": [[0, 8, 1.5], [8, 19, 1.0]], "courses": [8.0, 19.0], "gable": 7.4, "doors": {"below": .7}})
def chichester(add, P, A):
    F = Front(CI); V = levels(CI); end_wall(add, CI, -1, aisle=[]); c = crossing_tower(add, CI, V["wall"] - .6, [(6.0, lancets(4, .9, .7, 1.2, 3.8)), (13.0, lancets(2, 2.0, 1.4, 1.4, 8.6))], w=11.4, pin=(1.9, 4.6, 5.0), about="THE TOWER: with its spire it sank straight down into the church on 21 February 1861; Gilbert Scott had it up again in five years")
    add("great spire", spire(5.0, 45.0, c, [(0, zcross(CI))], "THE SPIRE, 84 m, the only one on an English cathedral that can be seen from the sea", .25, (1.1, 3.4, 5.0)))
    bx, bz = -(F.body / 2 + 16.0), F.z - 6.0; yb = sq_tower(add, "bell tower", [(bx, bz)], 12.0, 0, [(9.0, []), (9.0, lancets(1, 1.6, 1, 2.6, 5.4)), (7.5, lancets(2, 1.9, 1.4, 1.6, 4.4))], t=1.8, pin=(1.5, 1.8, 2.4), door={"1": [win(2.0, 0, 2.6, glass=False)]}, about="THE BELL TOWER (c. 1375-1440), standing by itself: the only one left to an English cathedral; its eight bells would have been too much for the piers")
    octagon(add, "bell tower lantern", bx, yb, bz, 4.9, 9.0, "its eight-sided lantern", w=1.7); pins(add, "bell tower lantern pinnacles", .9, 1.2, 1.8, [(bx + 4.6 * math.cos(k * math.pi / 4 + .39), yb + 8.95, bz + 4.6 * math.sin(k * math.pi / 4 + .39)) for k in range(8)])
    cw = 34.0; cloister(add, F.body / 2 + 3.4 + cw / 2 + 2, zcross(CI) + 3.0, cw, 40.0, walk=3.6, h=4.2, door=[(3, 15), (3, -15)], about="THE CLOISTER (c. 1400), which goes round the south transept and no monks ever walked in")


# ================================================================ BATH
BA = fit(22.4, 9.0, bays=10, bayLen=6.2, naveW=9.0, aisleW=5.0, pierT=1.2, aisleT=1.2, aislePitch=10, crossA=5, arm=9.6, roofPitch=24, apse=0, eastWindow=[{"openings": [T(7.4, 5.8, 15.4, n=7)]}], transeptRose=False, aisleWin=3.9, pierR=.8, lights=0, vaultRise=4.6,
         pinnacleKinds=[{"sides": 8, "h": 2.6, "s": 3.4, "gablets": .5, "crockets": 2}])
flatfront(BA, D0(3.0, 2.8), T(7.6, 6.8, 15.2, n=7))
def bath(add, P, A):
    F = Front(BA); V = levels(BA); z = F.z; xi = BA["naveW"] / 2 + BA["pierT"]; zw = BA["bays"] * BA["bayLen"] / 2 + BA["pierT"]
    end_wall(add, BA, 1, [T(3.0, 2.6, 5.4, n=4)], about="THE WEST FRONT (Oliver King, from 1499), the bishop's dream in stone"); end_wall(add, BA, -1, aisle=[T(3.0, 2.6, 5.4, n=4)])
    tx = xi - .1; turrets(add, "ladder turrets", [(s * tx, zw + 1.0 + 1.9) for s in (-1, 1)], 1.35, 27.0, 3.6, "THE LADDER TURRETS: angels climb to heaven and some come down, head first, as the bishop saw them in his sleep"); lad, ang = [], Mesh()
    zl = zw + 2.9 + 1.35
    for s in (-1, 1):
        lad += [[s * tx - .5, 3.0, zl, s * tx - .5, 24.0, zl], [s * tx + .5, 3.0, zl, s * tx + .5, 24.0, zl]] + [[s * tx - .5, 3.4 + .8 * k, zl, s * tx + .5, 3.4 + .8 * k, zl] for k in range(26)]
        for k in range(7):
            y = 4.0 + 2.9 * k; d = -1 if k in (2, 5) else 1; X = s * tx
            ang.rings([[(X + a * math.cos(Q * i / 2), y + .75 + d * v, zl + .1 + b * math.sin(Q * i / 2)) for i in range(8)] for v, a, b in ((-.75, .26, .2), (-.2, .2, .17), (.3, .24, .17), (.5, .08, .08), (.6, .13, .14), (.85, .05, .05))])
            for q in (-1, 1): ang.rings([[(X + q * (.15 + e), y + .75 + d * v, zl + w) for e, v in ((0, .35), (.45, .75), (.5, .1), (.12, -.45))] for w in (-.02, .06)])
    add("ladders", {**C.rails(lad, .12), "_about": "the ladders"}); add("angels", ang.part(at=[at(0, 0, 0)]))
    b = T(3.0, 1.6, 8.0, n=4); y = V["wall"] - .6; zc = zcross(BA); w, d = 11.0, 9.4
    sq_tower(add, "crossing tower", [(0, zc)], w, y, [(12.0, lancets(2, 2.1, 1.4, 2.0, 7.6)), (12.6, lancets(2, 2.1, 1.4, 1.6, 8.2))], d=d, pin=None, fill="louvres", about="THE TOWER, 49 m, broader than it is deep: it stands on the Norman church's narrower crossing"); turrets(add, "tower turrets", [(a * w / 2, zc + c * d / 2) for a in (-1, 1) for c in (-1, 1)], 1.25, 27.4, 3.4, y=r4(y))
    # the front's own: the door of 1617 with Peter and Paul beside it, Christ among the angels over the window, King Henry in the battlements
    zf = F.z; GC.portal(add, "west door", 0, zf, 3.0, 2.8, 2, .34, saints=False, deep=0, plinth=.6, about="THE WEST DOOR, its oak leaves of 1617 carved with the arms of Bishop Montagu"); M = Mesh()
    for q in (-1, 1): M.box(q * 3.1, zf + .45, 1.0, .9, .9, 1.5).box(q * 3.1, zf + .5, 1.1, 1.0, 3.75, 3.95).lathe([(.55, 3.95), (.3, 4.6), (0, 5.6)], 6, q * 3.1, zf + .5); [GC.bars(M, [(q * 4.0, y0), (q * 4.0, y1)], .22, zf - .05, zf + .3) for y0, y1 in ((.6, 6.0), (6.4, V["wall"]))]
    hw = xi - 1.5; top = V["wall"]; GC.bars(M, [(-hw, 6.2), (hw, 6.2)], .35, zf - .05, zf + .35); M.box(0, zf + .3, .9, .8, top + 1.0, top + 1.6); [M.box(u * .95, zf + .2, .5, .5, top - 3.15 + .25 * (3 - abs(u)), top - 2.9 + .25 * (3 - abs(u))) for u in range(-4, 5)]; add("west front lace", M.part()); GC.figures(add, "Saint Peter and Saint Paul", [(q * 3.1, 1.5, zf + .5) for q in (-1, 1)], 2.1, kinds=(1,), about="Peter and Paul, worn by four centuries of rain"); GC.figures(add, "angels of the choir", [(u * .95, top - 2.9 + .25 * (3 - abs(u)), zf + .25) for u in range(-4, 5)], 1.1, kinds=(0, 2), about="the heavenly choir over the great window"); GC.figures(add, "King Henry VII", [(0, top + 1.6, zf + .35)], 1.9, kinds=(1,)); GC.openrail(add, "west battlements", [[(-hw - .4, zf - .1), (hw + .4, zf - .1)]], top - .1, 1.3, step=.6)
    xo = F.body / 2; L = F.L / 2; t_ = BA["pierT"]
    for q, n in ((-1, "north"), (1, "south")):
        GC.openrail(add, f"{n} aisle battlements", [[(q * (xo - .1), L), (q * (xo - .1), zc + BA["bayLen"])], [(q * (xo - .1), zc - BA["bayLen"]), (q * (xo - .1), -L)]], V["eave"] + .05, 1.2, step=.7); GC.openrail(add, f"{n} high battlements", [[(q * (xi + .1), L), (q * (xi + .1), zc + d / 2 + 1.0)], [(q * (xi + .1), zc - d / 2 - 1.0), (q * (xi + .1), -L)]], V["wall"] + .05, 1.2, step=.7)
    add("east turrets", {"type": "box", "width": 2.6, "length": 2.6, "height": r4(V["wall"] + 3.0), "at": [at(q * (xi - .2), 0, -L - t_ - .2) for q in (-1, 1)], "_about": "THE EAST END, its window squared between two square turrets"}); pins(add, "east turret pinnacles", 1.8, 2.0, 3.4, [(q * (xi - .2), V["wall"] + 2.98, -L - t_ - .2) for q in (-1, 1)])
    # south of the nave the low range of the 1920s, and the vestries by the choir
    for nm, x0, x1, z0, z1, h, ops in (("choristers' range", xo + 1.3, xo + 7.2, -2.2, 27.0, 5.6, [T(2.6, 1.6, 3.2, u, 3) for u in (-12, -7.2, -2.4, 2.4, 7.2, 12)] + [win(1.3, 0, 2.1, glass=False)]), ("vestry", xo + 1.3, xo + 6.8, -18.4, zc - 6.4, 5.2, [T(1.6, 1.6, 3.0, -1.1, n=2), win(1.1, 0, 2.1, 1.3, glass=False)])):
        add(nm, {"type": "enclosure", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "thickness": .7, "height": h, "openings": [], "glass": True, "faces": {"1": ops, "0": [T(1.8, 1.6, 3.2, n=2)]}, "at": [at((x0 + x1) / 2, 0, (z0 + z1) / 2)], **({"_about": "the low range along the south side (Thomas Jackson, 1923), for a cloister that never was"} if nm[0] == "c" else {})}); add(f"{nm} leads", {"type": "box", "width": r4(x1 - x0 - .4), "length": r4(z1 - z0 - .4), "height": .3, "flatRoof": True, "at": [at((x0 + x1) / 2, h - .3, (z0 + z1) / 2)]}); GC.openrail(add, f"{nm} battlements", [[(x0 + .2, z1 - .15), (x1 - .15, z1 - .15), (x1 - .15, z0 + .15), (x0 + .2, z0 + .15)]], h - .02, .9, step=.7)


def bath_yard(S):
    """the Abbey Churchyard: pale flags from wall to wall, benches against the church; on the north a strip of lawn under planes, and a girl with a pitcher"""
    S.trees("north planes", "plane", 15, [(S.x0 - 11, z) for z in (-22, 4, 20)]); S.trees("churchyard maple", "maple", 9, [(S.x1 + 8.5, S.z0 - 3)], pits=1.7); S.benches([(a * 9.5, S.z1 + 3.0, 0) for a in (-1, 1)] + [(S.x0 - 5.4, z, Q) for z in (-14, 12)] + [(a * 13, S.sz1 - 4, math.pi) for a in (-1, 1)])
    S.fountain("Rebecca fountain", S.x0 - 11, S.z1 + 6, R=1.5, h=2.2, stone=STONES["sand"], figure=dict(of="marble", kind="woman", scale=1.0), about="THE REBECCA FOUNTAIN (1861) of the Bath Temperance Association: 'Water is best', says its stone"); S.figure("angel of peace", S.x0 - 11, S.z0 + 2, h=2.4, w=1.5, of="bronze", about="the Angel of Peace for Edward VII (1914), from the Parade Gardens by the river")


# ================================================================ REDCLIFFE
RE = fit(16.8, 7.6, bays=14, bayLen=4.1, naveW=7.2, aisleW=4.7, pierT=1.1, aisleT=1.1, aislePitch=10, crossA=7, arm=8.2, armAisles=2, roofPitch=24, apse=0, eastWindow=[{"openings": [T(5.6, 5.2, 10.6, n=5)]}], transeptRose=False, aisleWin=2.1, aisleSill=2.4, pierR=.62, lights=0,
         pinnacleKinds=[{"h": 2.0, "s": 2.8, "gablets": .5, "crockets": 2}])
flatfront(RE, D0(2.8, 2.8), T(5.2, 6.4, 11.2, n=5))
def redcliffe(add, P, A):
    F = Front(RE); V = levels(RE); z = F.z; L = F.L / 2; xo = F.body / 2; xi = RE["naveW"] / 2 + RE["pierT"]; end_wall(add, RE, 1, [win(1.5, 2.6, 4.6)]); end_wall(add, RE, -1, [T(2.4, 2.4, 4.6, n=3)], door=door)
    chapel(add, RE, 9.0, 12.0, 9.2, door=(2.0, 2.3), side=[T(2.9, 2.2, 5.4, x, 3) for x in (-3.4, 1.9)], end=[T(5.0, 2.2, 4.6, n=5)], pitch=18, about="THE LADY CHAPEL, as broad as the nave"); ze = -L - RE["pierT"] / 2 + .05; GC.openrail(add, "Lady chapel rail", [[(-4.3, ze - .3), (-4.3, ze - 11.8), (4.3, ze - 11.8), (4.3, ze - .3)]], 9.15, 1.0)
    # the tower stands on the north aisle's west end and carries its walls on upward
    D_ = A["parts"]; D_["west aisle walls"]["at"] = [p for p in D_["west aisle walls"]["at"] if p[0] > 0]; D_.pop("west north aisle rake"); A["build"].remove("west north aisle rake")      # (the tower's own walls close it)
    w = 9.4; x = -(xo - RE["aisleT"] + 1.5 - w / 2 + 1.9); zt = z + .3 - w / 2; stages = [(12.6, []), (10.6, lancets(3, 1.2, .9, 1.6, 6.8)), (13.6, lancets(3, 1.5, .8, 1.6, 9.2))]
    y = sq_tower(add, "great tower", [(x, zt)], w, 0, stages, t=1.2, fill="louvres", pin=(1.9, 4.6, 5.4), door={"0": [{**T(3.2, 4.4, 8.2), "glass": True}], "3": [{**T(3.2, 4.4, 8.2), "glass": True}], "1": [win(3.6, 0, 4.2, -2.2, glass=False), win(3.6, 0, 4.2, 2.2, glass=False)], "2": [win(4.0, 0, 4.4, 1.4, glass=False)]}, about="THE TOWER at the north-west corner, c. 1294 and after, panelled all over")
    add("great spire", spire(4.3, 89.0 - y - 1.0, y, [(x, zt)], "THE SPIRE, 89 m to its vane: cut short by lightning in 1446 and only made whole in 1872", .25, (1.0, 2.8, 4.0))); O = Mesh()
    for k in range(4):                                                                              # its panels, its gables over the bells, its corners
        m = Mesh()
        for u in (-w / 2 + .6, w / 2 - .6): m.box(u, w / 2 + .35, 1.3, 1.0, 0, 22.8, 1, .75).box(u, w / 2 + .2, 1.0, .6, 22.8, y - .3)
        for y0, y1 in ((13.0, 22.6), (23.6, y - .5)): [GC.bars(m, [(u, y0), (u, y1)], .2, w / 2 - .05, w / 2 + .28) for u in (-3.1, -1.05, 1.05, 3.1)]; GC.lights(m, -3.3, 3.3, y1 - 1.7, y1 - .2, w / 2 - .05, 9, .12, .26, False)
        if k in (0, 3): GC.lights(m, -3.4, -1.9, 1.0, 12.0, w / 2 - .05, 1, .14, .28, False); GC.lights(m, 1.9, 3.4, 1.0, 12.0, w / 2 - .05, 1, .14, .28, False)
        if k in (1, 2): m = Mesh(); [GC.bars(m, [(u, y0), (u, y1)], .2, w / 2 - .05, w / 2 + .28) for y0, y1 in ((V["wall"] + 1, 22.6), (23.6, y - .5)) for u in (-3.9, -1.05, 1.05, 3.9)]
        GC.onto(O, m, x, zt, k * Q)
    add("tower lace", O.part()); GC.openrail(add, "tower rail", [[(x - w / 2 + 1, zt + w / 2), (x + w / 2 - 1, zt + w / 2)], [(x - w / 2, zt - w / 2 + 1), (x - w / 2, zt + w / 2 - 1)], [(x - w / 2 + 1, zt - w / 2), (x + w / 2 - 1, zt - w / 2)], [(x + w / 2, zt - w / 2 + 1), (x + w / 2, zt + w / 2 - 1)]], y - .1, 1.2)
    # the porches: the famous one of six sides on the north, before an older square one; a plainer one on the south
    hz = z - 15.0; hx = -xo - 4.9; R = 4.0; add("inner porch", {"type": "enclosure", "plan": {"rect": [2.6, 5.4]}, "thickness": .8, "height": 7.4, "openings": [], "interior": True, "faces": {"3": [win(2.0, 0, 2.6, glass=False)]}, "at": [at(-xo - .9, 0, hz)], "_about": "THE INNER PORCH (c. 1200), black marble shafts under round and pointed arches"}); add("inner porch roof", {"type": "box", "width": 2.6, "length": 5.4, "height": .35, "flatRoof": True, "at": [at(-xo - .9, 7.4, hz)]})
    add("north porch", {"type": "enclosure", "plan": {"sides": 6, "radius": R}, "thickness": .7, "height": 11.0, "openings": [T(2.0, 4.2, 7.0, n=3)], "interior": True, "faces": {"4": [win(2.3, 0, 2.9, glass=False)], "1": [win(2.0, 0, 2.6, glass=False)]}, "at": [at(hx, 0, hz)], "_about": "THE NORTH PORCH (c. 1325), six-sided, its door edged with seaweed and beasts as if carved in Gujarat: the port's sailors prayed here before they went"}); add("north porch leads", {"type": "prism", "plan": flat_plan([(hx + (R - .3) * math.sin(k * math.pi / 3 + math.pi / 6), hz + (R - .3) * math.cos(k * math.pi / 3 + math.pi / 6)) for k in range(6)]), "height": .35, "flatRoof": True, "at": [at(0, 10.7, 0)]}); M = Mesh(); q6 = [(hx + (R + .15) * math.sin(k * math.pi / 3 + math.pi / 6), hz + (R + .15) * math.cos(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
    for a, c in q6: M.box(a, c, .95, .95, 0, 11.6, 1, .8).lathe([(.55, 11.55), (.42, 12.6), (0, 15.0)], 4, a, c)
    add("north porch buttresses", M.part()); N = Mesh(); ap = R * math.cos(math.pi / 6)
    for k in range(6):
        m = Mesh(); yaw = k * math.pi / 3
        if k != 1: GC.lights(m, -1.5, 1.5, 9.1, 10.7, ap, 5, .1, .2, False); GC.wimperg(m, 0, 7.2, 2.6, 2.2, ap, t=.18, d=.3, fill=False, crockets=4)
        if k not in (1, 4): GC.lights(m, -1.5, 1.5, .5, 3.9, ap, 4, .12, .24)
        GC.onto(N, m, hx, hz, yaw + Q)
    add("north porch lace", N.part()); X = GC.turned(add, hx - ap, hz, -Q); GC.portal(X, "north porch door", 0, .02, 2.3, 2.9, 3, .3, gable=None, h=.9, saints=False, deep=0, plinth=.5); GC.figures(X, "porch kings", [(u, 4.9, .45) for u in (-1.5, 1.5)], 1.3); GC.openrail(add, "north porch rail", [q6 + q6[:1]], 10.95, 1.0, step=.6)
    zs = z - 13.4; add("south porch", {"type": "enclosure", "plan": {"rect": [5.0, 6.2]}, "thickness": .8, "height": 6.6, "openings": [], "interior": True, "faces": {"1": [win(2.4, 0, 2.8, glass=False)], "0": [T(1.6, 1.8, 3.6, n=2)], "2": [T(1.6, 1.8, 3.6, n=2)]}, "at": [at(xo + 2.4, 0, zs)], "_about": "the south porch"}); add("south porch leads", {"type": "box", "width": 4.8, "length": 6.0, "height": .3, "flatRoof": True, "at": [at(xo + 2.4, 6.35, zs)]}); GC.openrail(add, "south porch rail", [[(xo + .3, zs + 3.0), (xo + 4.8, zs + 3.0), (xo + 4.8, zs - 3.0), (xo + .3, zs - 3.0)]], 6.55, 1.0)
    # the front's and the sides' lace: three-sided openings in the parapets, the door, the king's beasts
    GC.portal(add, "west door", 0, z, 2.8, 2.8, 2, .34, saints=False, deep=0, plinth=.6); G = Mesh(); GC.wimperg(G, 0, 3.6, 4.6, 2.6, z + .7, fill=False, crockets=5); [GC.lights(G, *sorted((q * 3.0, q * (xi + .2))), y0, y1, z - .03, 1, .14, .3, False) for q in (1,) for y0, y1 in ((.7, 6.0), (6.4, V["wall"]))]; add("west lace", G.part()); GC.openrail(add, "west rail", [[(-xi + .6, z - .4), (xi + .6, z - .4)]], V["wall"] - .1, 1.1)
    zc = zcross(RE); b2 = 2 * RE["bayLen"]
    for q, n in ((-1, "north"), (1, "south")):
        GC.openrail(add, f"{n} aisle rail", [[(q * (xo - .1), L if q > 0 else zt - w / 2), (q * (xo - .1), zc + b2)], [(q * (xo - .1), zc - b2), (q * (xo - .1), -L)]], V["eave"] + .05, 1.0, step=.7); GC.openrail(add, f"{n} high rail", [[(q * (xi + .1), L if q > 0 else zt - w / 2), (q * (xi + .1), zc + b2 / 2 + .6)], [(q * (xi + .1), zc - b2 / 2 - .6), (q * (xi + .1), -L)]], V["wall"] + .05, 1.0, step=.7)


def redcliffe_yard(S):
    """the churchyard over the old harbour: a lawn on its own low wall, a few great trees, a tram rail"""
    x, z = S.x1 + 12, S.z1 - 24; M = Mesh(); M.rings([[(.07 * a, y, .09 * b + .55 * max(0, y / 2.6) ** 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (-.6, .6, 1.2, 1.8, 2.6)]); S.put("tram rail", {**M.part(at=[at(x, 0, z, .6)]), "_about": "THE TRAM RAIL: on 11 April 1941 a bomb in the next street threw it over the houses, and it has stood in the grass where it fell ever since"}); S.look(["tram rail"], color="#6a4a37", accent="#4a3226", pat="metal")
    M = Mesh(); M.box(x + 1.2, z, .9, .25, -.02, .7); S.put("rail's stone", M.part(at=[at(0, 0, 0)])); S.look(["rail's stone"], pattern="stone/granite", palette=STONES["dark"]); S.cross("churchyard cross", S.x0 - 9, S.z1 - 2, h=5.2, about="a cross on the north lawn")


BROWN = W("#a98a72", "#9a7b64", "#b99b83", "#7d6350"); CREAM = W("#ddd2b6", "#cfc3a5", "#e9dfc8", "#b2a586"); GREY = W("#c3baa6", "#b4ab96", "#d2cab8", "#968d79"); BATHST = W("#dcc08c", "#cfb17b", "#e8d0a2", "#b09360"); PINK = W("#b59a88", "#a78b79", "#c4ab9a", "#8a7062"); INS = W("#dad1bb", "#ccc3ac", "#e5decb", "#b0a68e")
ALL = {
    "lichfield-cathedral": ("Lichfield Cathedral", LI, lichfield, fin(BROWN, W("#c9b39e", "#bba48e", "#d6c3b0", "#9f8a75"), carve={"west front": "majesty", "transept ends": "majesty", "towers": "virgin"}, ground=lambda S, P: close_(S, P, w=32, stone=W("#b39a86", "#a48b77", "#c2aa97", "#8d7562"), yews=[(-24, S.z1 + 12)], graves=24,
            trees=lambda S: [("old limes", "linden", 15, [(S.sx0 + 8, S.sz1 - 15), (S.sx0 + 17, S.sz1 - 12), (S.sx0 + 9, S.z1 - 8)]), ("copper beech", "beech", 16, [(S.sx1 - 11, S.z1 - 16)]), ("birches", "birch", 10, [(S.sx1 - 9, S.sz0 + 13), (S.sx1 - 14, S.sz0 + 17), (S.sx1 - 8, S.sz0 + 20)])])),
        "LICHFIELD CATHEDRAL (St Mary and St Chad, c. 1195-1330), red sandstone, the only medieval cathedral of England with THREE SPIRES. MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 118 m from the front to the Lady Chapel's tip, the transept 48 m across, the ridge 25 m, the middle tower 34 and its spire 77, the west spires 58, the chapter house. WELL KNOWN: the front's rows of kings and saints (113 figures, most of 1877-84), the Lady Chapel as high as the choir. ESTIMATED: bays of 5.2 m, the vault (17.5 m), the storeys, which saint stands where. NOT BUILT: the Herkenrode glass by its own pictures, the Lichfield Angel."),
    "beverley-minster": ("Beverley Minster", BE, beverley, fin(CREAM),
        "BEVERLEY MINSTER (St John, c. 1220-1420), a parish church larger than most cathedrals. MEASURED (its own pages): 102 m long. WELL KNOWN: twin west towers of 50 m, two pairs of transepts, a flat east end, the vault at about 20 m. ESTIMATED: bays of 5.3 m, the storeys. NOT BUILT: the Percy tomb, the sixty-eight misericords, the seventy carved musicians."),
    "exeter-cathedral": ("Exeter Cathedral", EX, exeter, fin(W("#c4b595", "#b5a685", "#d2c5a9", "#988a6a"), glass="cologne", carve={"north porch": "virgin"}, ground=lambda S, P: close_(S, P, w=38, n=34, graves=0, own=exeter_green,
            trees=lambda S: [("green's planes", "plane", 17, [(S.sx0 + 9, S.sz1 - 16), (S.sx0 + 10, S.z1 - 2)]), ("green's limes", "linden", 13, [(S.sx0 + 8, S.z1 - u) for u in (34, 45, 56)]), ("cedar", "cedar", 15, [(S.sx0 + 14, S.sz0 + 14)]), ("garden magnolias", "magnolia", 7, [(S.sx1 - 9, S.z1 - 30), (S.sx1 - 13, S.z1 - 42)])])),
        "EXETER CATHEDRAL (St Peter, c. 1114-1400). MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 120 m from the image screen to the Lady Chapel, the ridge 27 m, the two Norman towers of 38 m over the transepts, the screen 8 m, the north porch, the chapter house. WELL KNOWN: ONE VAULT of 96 m from end to end, the longest medieval one in the world, for no tower stands in the middle; the image screen's three rows of figures. ESTIMATED: bays of 6.1 m, the vault (20.7 m), the storeys. NOT BUILT: the towers' insides, the bishop's throne 18 m high, the astronomical clock with the hole for the cat, the bishop's palace."),
    "gloucester-cathedral": ("Gloucester Cathedral", GL, gloucester, fin(W("#cdb98d", "#bca97d", "#dac9a1", "#9d8b62"), W("#dccdaa", "#cebf9b", "#e7dabb", "#b3a47f"), glass="cologne", roof=("roofs/sheet metal", W("#a3a9ac", "#969c9f", "#b1b7b9", "#82888b")), dress=W("#d6c69f", "#c5b58d", "#e2d5b3", "#a89970"), foot=W("#93856a", "#82755b", "#a29479", "#6d6149"), ledge=W("#a0937a", "#8e826a", "#afa389", "#786d56"),
            rules=[{"parts": ["nave drums"], "below": 5.5, "pattern": "stone/ashlar", "palette": W("#cf9f82", "#c08f72", "#dbb096", "#a87a5f")}, {"parts": ["nave drums"], "pattern": "stone/ashlar", "palette": W("#d9c19d", "#caae8a", "#e5d0b0", "#b39a76")}], ground=lambda S, P: close_(S, P, yews=[(24, S.z1 + 15)], stone=W("#b3a07a", "#a3906b", "#c2b18e", "#87754f"),
            trees=lambda S: [("green's cedar", "cedar", 16, [(S.sx1 - 13, S.z1 + 14)]), ("green's limes", "linden", 14, [(-44, S.z1 + 16), (-55, S.z1 + 12), (-66, S.z1 + 17)]), ("garden walnut", "walnut", 12, [(S.sx0 + 12, S.sz0 + 16)]), ("hawthorns", "hawthorn", 6, [(S.sx1 - 9, S.sz0 + 12), (S.sx1 - 15, S.sz0 + 9)])])),
        "GLOUCESTER CATHEDRAL (St Peter's Abbey, 1089-1499), a Norman church put into a Perpendicular cage. MEASURED (map: (c) OpenStreetMap contributors, ODbL): the plan, 125 m long, the arms' place and reach, the ridge 26 m, the choir 29, the tower 57 and with its crown 69, the south porch, the cloister 45 m square, the chapter house. WELL KNOWN: the nave's vault 20.7 m, the pierced crown, the east window 22 m by 12, the Lady Chapel, THE CLOISTER with the first fan vaults. ESTIMATED: bays of 5.9 m, the storeys. WELL KNOWN: the nave's round arches on drums of 9 m. NOT BUILT: Edward II's tomb, the fans rib by rib, the library."),
    "hereford-cathedral": ("Hereford Cathedral", HE, hereford, fin(PINK),
        "HEREFORD CATHEDRAL (St Mary and St Ethelbert, 1079-1535). MEASURED (Structurae): 104.2 m long, the nave 48.2 m, its vault 19.5 m, the tower 50.3 m. WELL KNOWN: the ball-flower, the Early English Lady Chapel, the front of 1908. ESTIMATED: bays of 5.6 m, the storeys. NOT BUILT: the Norman drums of the nave, the chained library, the Mappa Mundi."),
    "bristol-cathedral": ("Bristol Cathedral", BR, bristol, fin(W("#b8a98e", "#a99a7f", "#c8baa1", "#8c7d63")),
        "BRISTOL CATHEDRAL (St Augustine's Abbey, 1140; the choir from 1298, nave 1868-77, towers 1888), a HALL CHURCH: aisles as high as the nave, as nowhere else among England's cathedrals. WELL KNOWN: that, and two west towers after the crossing's. ESTIMATED: bays of 5.4 m, the vault (16 m), the towers (37 and 38 m), the storeys. NOT BUILT: the bridges across the choir's aisles, the Norman chapter house and gatehouse."),
    "chichester-cathedral": ("Chichester Cathedral", CI, chichester, fin(W("#c6bda3", "#b7ae94", "#d4ccb5", "#9a9177"), roof=("roofs/sheet metal", "copper")),
        "CHICHESTER CATHEDRAL (Holy Trinity, 1075-c. 1300; the spire 1866). WELL KNOWN: the spire 84 m, TWO AISLES on either side of the nave, the bell tower standing free, the copper roofs. ESTIMATED: bays of 5.3 m, the vault (18.6 m), the storeys, the double aisles going on round the choir. NOT BUILT: the Lady Chapel, the Arundel tomb, Chagall's window."),
    "bath-abbey": ("Bath Abbey", BA, bath, fin(BATHST, W("#e2cda2", "#d5be90", "#ecdbb8", "#bba377"), glass="grisaille", dress=W("#e6d0a2", "#d9c190", "#efddb8", "#bda677"), foot=W("#9c865c", "#8b764e", "#ad976c", "#73603d"), ledge=W("#a48e66", "#937d56", "#b59f76", "#7a6644"), roof=("roofs/sheet metal", W("#8b9196", "#7e848a", "#999fa4", "#6b7176")), ground=lambda S, P: platz(S, P, w=24, e=14, n=20, s=14, stone="sand", pat="floors/flagstones", rows=False, own=bath_yard, green=[(S.x0 - 16, S.z0 - 2, S.x0 - 6.5, S.z1 - 2)]),
            rules=[{"parts": ["west door"], "pattern": "stone/ashlar fine", "palette": W("#d2b683", "#c3a772", "#dfc698", "#a68b58")}]),
        "BATH ABBEY (St Peter and St Paul, 1499-1611), the last great church begun before the monasteries fell. MEASURED (map: (c) OpenStreetMap contributors, ODbL, which has the outline and the tower's 49 m but no parts): 69 m long, 43 m across the arms, the low range south of the nave. WELL KNOWN: the vault about 22 m; fifty-two windows take up four fifths of its walls: the LANTERN OF THE WEST; JACOB'S LADDERS on the front; fan vaults by Robert and William Vertue. ESTIMATED: bays of 6.2 m, the storeys, the low ranges' height. NOT BUILT: the vaults' fans rib by rib (cross vaults here), the six hundred tablets on its walls."),
    "st-mary-redcliffe": ("St Mary Redcliffe", RE, redcliffe, fin(W("#cbbfa4", "#bcb094", "#d9ceb6", "#a09477"), W("#dacfb6", "#ccc0a5", "#e6ddc8", "#b2a688"), dress=W("#d8ccb0", "#cabd9f", "#e4dac2", "#ada081"), foot=W("#857a63", "#756b55", "#968b73", "#605742"), ledge=W("#8f846c", "#7f745d", "#a0957c", "#685e49"), roof=("roofs/sheet metal", W("#7f868c", "#737a80", "#8d949a", "#61686e")), ground=lambda S, P: close_(S, P, w=18, e=14, n=20, s=20, graves=26, west=7.0, gate=True, wall="rails", own=redcliffe_yard,
            trees=lambda S: [("churchyard planes", "plane", 17, [(S.sx0 + 9, S.z0 + 6), (S.sx0 + 10, S.z0 + 26)]), ("churchyard limes", "linden", 12, [(S.sx1 - 8, S.sz0 + 11), (S.sx1 - 13, S.sz0 + 16)]), ("churchyard laurel", "laurel", 5, [(S.sx1 - 8, S.z1 - 8)])], yard=lambda S: [(S.x1 + 3, S.z0 + 14, S.sx1 - 7, S.z1 - 28)])),
        "ST MARY REDCLIFFE, Bristol (c. 1185-1480), 'the fairest, goodliest and most famous parish church in England', as Elizabeth I is said to have said. MEASURED (map: (c) OpenStreetMap contributors, ODbL, which has the outline and the spire's 89 m but no other parts): 76 m long with its Lady chapel, the aisled arms 39 m across and 15 deep, the tower over the north aisle's end, the six-sided porch. WELL KNOWN: 1,200 gilt bosses, the tram rail in the grass. ESTIMATED: bays of 4.1 m, the vault (16.8 m), the storeys. NOT BUILT: Handel's organ loft, the whale's rib Cabot brought."),
}
if __name__ == "__main__": run(ALL, "english_cathedrals.py")
