# WESTMINSTER ABBEY (the Collegiate Church of St Peter), London: Henry III's church of 1245-69, its nave carried on in the same manner until 1517, Henry VII's Lady
# Chapel (1503-16), the west towers by Nicholas Hawksmoor (1722-45) -- on notre_dame.py's `gothic` and the helpers of the other cathedrals.
#     python3 code/tools/archgen/westminster_abbey.py
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south.
# PLAN from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0; osm/westminster-abbey.json): the bays of 5.86 m, the body 25.9 m wide, the transept 68 m from end to end
# and three vessels wide, the ring of chapels, the Lady Chapel, the cloister, the chapter house. MEASURED (the Abbey's own figures): the nave's vault 31 m, the nave 10.6 m wide,
# the west towers 68.6 m, 161.5 m long outside. ESTIMATED: the storeys' heights, thicknesses, openings, the furniture's places and sizes.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, at, comp, index_add, parts_build, r4, wall_at, write_json
from notre_dame import _gothic, NOTRE_DAME
import cathedrals as C, church
from cathedrals import Front, lancets, rose, kings
from cathedrals_more import pins, zcross
from cathedrals_gothic import W, crossing_tower, enc, flat, ring, win
from close import chapter_house, cloister
from perpgothic import clock_face, perp
from statuary import capped, row
Q = math.pi / 2
KEY, NAME = "westminster-abbey", "Westminster Abbey"

P = {**NOTRE_DAME, "chapels": {"deep": 3.2, "skip": [2], "open": [2]}, "armAisles": 3, "aisles": 1, "vaultY": 31.1, "bays": 18, "bayLen": 5.86, "naveW": 10.6, "aisleW": 5.05, "pierT": 1.2, "aisleT": 1.4, "spring": 10.4, "aisleWin": 2.5,
     "arcadeH": 13.7, "clearH": 18.5, "frontH": 34.0, "towerW": 9.2, "towerH": 25.0, "roofPitch": 52, "towerBays": 2, "crossA": 13, "clerSpring": 5.2, "flyerStages": 1, "portalGables": False, "arm": 20.5, "pierR": .8,
     "pinnacleKinds": [{"h": 2.0, "s": 3.0, "gablets": .5, "crockets": 2}],
     "front": {"h": [13.0, 14.6], "portal": [4.4, 5.0], "sidePortal": [0, 0], "towerFoot": [win(2.6, 3.4, 8.6)], "towerOut": 3.6, "mid": {**win(7.8, .8, 7.4), "tracery": perp(7)}, "towerMid": {**win(3.0, 1.6, 9.6), "tracery": perp(3)}, "gallery": [],
               "belfry": {"width": 2.0, "gap": 1.1, "pier": 1.4}, "buttress": [[0, 13, 1.9], [13, 34, 1.4], [34, 50, .8]], "courses": [13.0, 27.6, 34.0], "gable": 6.0, "doors": {"below": 1.7}}}
F = Front(P); ZC = zcross(P); BL = P["bayLen"]; L = F.L; XE = F.body / 2 + P["arm"]; ZA, ZB = ZC + BL, ZC - BL
U = "furniture/"


def outside(add, P_, A):
    y = F.top
    # THE WEST FRONT: ten martyrs of the twentieth century over the door (1998); Hawksmoor's Gothic -- a clock, belfries, four pinnacles to a tower
    kings(add, F, 10, 9.7, -F.inner + .5, F.inner - .5, "martyrs", 2.5, 1.2)
    clock_face(add, comp, "clock", [at(-F.side, 30.9, F.z + .02)], R=1.5, side=4.0, about="THE CLOCK on the north-west tower (1738)")
    pins(add, "tower pinnacles", 1.5, 3.6, 5.6, [(s * F.side + a * (P["towerW"] / 2 - .8), y, F.tz + b * ((2 * BL + 3) / 2 - .8)) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)], "THE WEST TOWERS (Nicholas Hawksmoor, done 1745), 68.6 m, Gothic from a hand trained in the Baroque")
    add("tower cornices", {"type": "enclosure", "plan": {"rect": [r4(P["towerW"] + .9), r4(2 * BL + 3.9)]}, "thickness": .9, "height": .6, "openings": [], "at": [at(s * F.side, yy, F.tz) for s in (-1, 1) for yy in (33.6, 41.0 - .4, y - .8)], "_about": "their broad classical cornices"})
    # THE NORTH FRONT, three portals under a rose between octagonal turrets; the south one the same, the cloister and the chapter house against it
    t = [(s * (XE + .1), z) for s in (-1, 1) for z in (ZA, ZB)]
    add("transept turrets", {"type": "column", "radius": 1.5, "height": 36.0, "sides": 8, "at": [at(x, 0, z, math.pi / 8) for x, z in t], "_about": "the turrets that flank the transept's fronts, stairs in them"})
    add("transept turret heads", {"type": "column", "radius": 1.75, "height": .5, "sides": 8, "at": [at(x, 35.5, z, math.pi / 8) for x, z in t]})
    add("transept turret caps", {"type": "dome", "sides": 8, "radius": 1.7, "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": 7.0}, "at": [at(x, 35.98, z) for x, z in t], "standsOn": ["transept turret heads"]})
    g, h = BL + .6, (BL + .6) * math.tan(math.radians(52)) + .9
    add("transept gables", {"type": "screen", "outline": [[r4(-g), 0], [r4(g), 0], [0, r4(h)]], "t": 1.0, "at": [at(s * (XE + .75), 31.85, ZC, s * Q) for s in (-1, 1)], "_about": "the gables over the roses"})
    bars = []                                                    # (a blind arcade between the portal and the rose, a gable over the portal)
    for s in (-1, 1):
        x = s * (XE + .08); n, w = 8, 1.1; z = lambda k: ZC + (k - n / 2) * w
        bars += [[x, 15.2, z(k), x, 18.0, z(k)] for k in range(n + 1)] + [[x, 15.2, z(0), x, 15.2, z(n)], [x, 19.3, z(0), x, 19.3, z(n)]] + [[x, 18.0, z(k + e), x, 19.0, z(k + .5)] for k in range(n) for e in (0, 1)]
        bars += [[x + s * .1, 9.6, ZC + e * 3.2, x + s * .1, 14.9, ZC] for e in (-1, 1)]
    add("transept blind arcades", {**C.rails(bars, .13), "_about": "the blind arcade under the rose, the gable over the middle door"})
    pins(add, "transept gable pinnacles", 1.0, 1.4, 2.6, [(s * (XE + .25), 31.7 + h, ZC) for s in (-1, 1)])
    # THE LANTERN: no tower was ever raised on the crossing, only this stump and its low roof
    ty = crossing_tower(add, P, 31.4, [(10.6, lancets(3, 1.5, 1.2, 5.6, 8.0))], w=13.0, pin=(1.3, .9, 1.6), name="lantern", about="THE LANTERN over the crossing, low and square: a tower was meant and never built")
    add("lantern cap", {"type": "roof", "form": "pyramid", "width": 12.2, "length": 12.2, "pitch": 22, "overhang": 0, "at": [at(0, ty, ZC)]})
    # THE CLOISTER against the nave's south side, a passage from its east walk to the chapter house
    x0, x1, z0, z1 = 16.3, 55.5, ZA + BL + 1.0, 24.6; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; hx, hz = 40.2, -50.3; door = z0 + .4
    cloister(add, cx, cz, x1 - x0, z1 - z0, walk=4.6, h=6.0, bay=4.6, door=[(2, cx - hx), (1, 10.0)], tracery=4, about="THE GREAT CLOISTER (13th-14th century), where the monks of St Peter's wrote, washed and walked; the nave's flyers come down over its north walk")
    chapter_house(add, hx, hz, 10.9, 8, h=15.6, rise=8.4, door=0, turn=0, about="THE CHAPTER HOUSE (1250s): 'incomparable', Matthew Paris wrote; eight sides of glass round one shaft of Purbeck marble, a floor of tiles still as it was laid. The King's Great Council and then the Commons sat here")
    ze = hz + 10.9 * math.cos(math.pi / 8) - .1; l = z0 + .1 - ze
    add("vestibule", {**enc(6.0, l, 6.4, hx, 0, (z0 + ze) / 2, [], .9), "faces": {"0": [win(2.0, 0, 2.3)], "2": [win(2.4, 0, 2.6)], "1": lancets(4, 1.3, 1.6, 2.2, 4.0, glass=True), "3": lancets(4, 1.3, 1.6, 2.2, 4.0, glass=True)}, "interior": True, "_about": "the vestibule from the cloister's east walk to the chapter house"})
    add("vestibule roof", {"type": "roof", "form": "gable", "width": 6.0, "length": r4(l), "pitch": 30, "overhang": .2, "at": [at(hx, 6.4, (z0 + ze) / 2)]})


def lady_chapel(add):
    """Henry VII's: Perpendicular Gothic at its end, a wall of bay windows between domed turrets, and inside it the vault that hangs"""
    zw, bl, n, a, w = -72.8, 5.0, 4, 5.8, 4.6; zm = zw - n * bl / 2; ze = zw - n * bl; top = 18.9
    add("lady chapel", {"type": "basilica", "bays": n, "bayLen": bl, "naveW": 2 * a, "aisleW": w, "aisles": 1, "t": 1.0, "aisleT": .9, "apse": 5, "spring": 7.2, "pierR": .5, "shaft": .16, "clerSpring": 2.4, "vaultRise": 3.3, "pitch": 9, "aislePitch": 6,
                        "aisleWin": 3.5, "aisleSill": 1.8, "buttressW": 1.1, "buttressD": 1.5, "flyW": .5, "ribW": .2, "ribD": .2, "lights": 0, "overhang": .3, "pinnacles": False, "at": [at(0, 0, zm)],
                        "_about": "THE LADY CHAPEL (1503-16), 'the wonder of the world' to Leland; aisles run round its end where the real one has five little chapels"})
    R = a + w + .45; nodes = [(s * R, zw - k * bl, 0) for s in (-1, 1) for k in range(1, n + 1)] + [(R * math.cos(q), ze - R * math.sin(q), 0) for q in (math.pi - k * math.pi / 5 for k in range(1, 5))]
    out = [(x + (.9 if x > 0 else -.9), z) if z >= ze - .01 else (x * (1 + .9 / R), ze + (z - ze) * (1 + .9 / R)) for x, z, _ in nodes]
    add("lady turrets", {"type": "column", "radius": 1.15, "height": 14.4, "sides": 8, "at": [at(x, 0, z, math.pi / 8) for x, z in out], "_about": "the TURRETS between its bay windows, niches for saints on every face and a little dome of stone on each: the buttresses, dressed"})
    add("lady turret courses", {"type": "column", "radius": 1.3, "height": .3, "sides": 8, "at": [at(x, yy, z, math.pi / 8) for x, z in out for yy in (4.6, 9.6, 14.2)]})
    add("lady turret domes", {"type": "dome", "sides": 8, "radius": 1.2, "thickness": 0, "cap": False, "head": {"profile": "onion", "bulge": 1.05, "neck": .5}, "at": [at(x, 14.48, z) for x, z in out], "standsOn": ["lady turret courses"]})
    # the parapet over the clerestory, and the west wall with its three doorways of bronze
    for s, nm in ((-1, "north"), (1, "south")): add(f"lady {nm} parapet", {"type": "box", "width": .4, "length": r4(n * bl + .6), "height": 1.5, "at": [at(s * (a + .7), top - .1, zm)]})
    q = math.pi / 5; ap = (a + .55) * math.cos(q / 2) + .15
    add("lady apse parapet", {"type": "box", "width": r4(2 * (a + .9) * math.sin(q / 2)), "length": .4, "height": 1.5, "at": [at(ap * math.cos(u), top - .1, ze - ap * math.sin(u), Q + u) for u in ((k + .5) * q for k in range(5))]})
    add("lady west wall", {"type": "wall", "width": r4(2 * a + 1.0), "height": r4(top + 1.4), "thickness": 1.0, "openings": [win(3.4, 0, 4.0, a + .5, glass=False)], "at": [wall_at(0, 0, zw, math.pi, 1.0)], "_about": "three doorways, their gates of bronze set with the Tudor rose and the portcullis"})
    add("lady west aisle walls", {"type": "wall", "width": r4(w + .45 - .5), "height": 12.2, "thickness": 1.0, "openings": [win(1.5, 0, 2.6, (w - .05) / 2, glass=False)], "at": [wall_at(s * (a + .5 + (w - .05) / 2), 0, zw, math.pi, 1.0) for s in (-1, 1)]})
    add("lady vestibule", {**enc(21.0, 7.6, 9.4, 0, 0, zw + .5 + 3.8, [], .9), "plan": {"rect": [9.0, 7.6]}, "faces": {"0": [win(5.0, 0, 4.0)], "2": [win(3.6, 0, 4.0)]}, "interior": True, "_about": "the way up from the ambulatory, past the Confessor's shrine"})
    add("lady vestibule roof", flat(9.4, 7.8, 0, 9.38, zw + 4.3, .4))
    # THE PENDANT FAN VAULT: fans spread from the walls, and between them cones of stone hang free from the crown
    m = church.M(); prof = [(.16, 11.6), (.3, 12.8), (.62, 14.4), (1.15, 15.9), (1.9, 17.0), (2.35, 17.5)]
    for s in (-1, 1):
        for k in range(n + 1):
            m.rings([[(s * (a - .42 - r * math.cos(u)), yy, zw - k * bl + r * math.sin(u)) for u in ((j / 8 - .5) * math.pi for j in range(9 if k else 5))   # (the first against the west wall: a quarter)
                    ] for r, yy in prof])
    hang = [(.1, 14.0), (.26, 14.3), (.4, 15.0), (.85, 16.2), (1.5, 17.1), (1.75, 17.5)]
    for s in (-1, 1):
        for k in range(1, n + 1): m.lathe(hang, 12, s * 2.1, zw - k * bl)
    add("lady fans", {**m.part(), "_about": "THE PENDANT FAN VAULT: cones of stone that hang from the crown, each the keystone of an arch hidden over the vault"})
    zs = [zw - 2.4 - .74 * k for k in range(24)]
    add("lady stalls", comp(U + "choir-stall", {}, [at(s * (a - 1.35), 0, z, -s * Q) for s in (-1, 1) for z in zs], _about="the stalls of the KNIGHTS OF THE BATH (1725), a banner over each"))
    cloth, pole = {k: church.M() for k in ("red", "blue", "gold")}, church.M()
    for s in (-1, 1):
        for k in range(12):
            z = zw - 2.9 - 1.5 * k; x = s * (a - 2.2); pole.bar((s * (a - .4), 8.9, z), (x - s * .5, 9.5, z), .05, .05)
            list(cloth.values())[(k + (s > 0)) % 3].box(x - .55, x + .55, 7.4, 9.3, z - .012, z + .012)
    add("banner poles", {**pole.part(), "cantilever": True})
    for k, v in cloth.items(): add(f"banners {k}", {**v.part(), "cantilever": True})
    # THE TOMB OF HENRY VII and Elizabeth of York (Pietro Torrigiano, 1512-18) within its screen of bronze
    zt = ze - .9; g, b = church.M(), church.M(); b.box(-1.0, 1.0, 0, 1.2, zt - 1.5, zt + 1.5)
    for x in (-.45, .45):                                        # (the two effigies, robed, their heads to the west)
        lie = lambda hw, hh, z, y0=1.19: [(x + hw * math.cos(j * math.pi / 8), y0 + hh * math.sin(j * math.pi / 8), z) for j in range(9)]
        g.rings([lie(.2, .16, zt - 1.0), lie(.24, .3, zt - .92), lie(.25, .2, zt - .8), lie(.27, .24, zt - .2), lie(.24, .26, zt + .2), lie(.3, .3, zt + .5), lie(.27, .24, zt + .72), lie(.1, .18, zt + .78)])
        g.box(x - .28, x + .28, 1.19, 1.3, zt + .74, zt + 1.16); g.rings([[(x + r * math.cos(j * math.pi / 4), 1.42 + r * 1.1 * math.sin(j * math.pi / 4), z) for j in range(8)] for r, z in ((.05, zt + .78), (.11, zt + .84), (.12, zt + .94), (.13, zt + 1.0), (.08, zt + 1.04))])
        g.box(x - .03, x + .03, 1.42, 1.62, zt + .34, zt + .5)   # (hands folded)
    for s in (-1, 1):
        for k in range(8): g.box(s * 1.75 - .05, s * 1.75 + .05, 0, 2.3, zt - 2.3 + 4.6 * k / 7 - .05, zt - 2.3 + 4.6 * k / 7 + .05)
        for k in range(1, 6): g.box(-1.75 + .583 * k - .05, -1.75 + .583 * k + .05, 0, 2.3, zt + s * 2.3 - .05, zt + s * 2.3 + .05)
        for yy in (.0, 1.1, 2.2): g.box(s * 1.75 - .09, s * 1.75 + .09, yy, yy + .16, zt - 2.39, zt + 2.39); g.box(-1.66, 1.66, yy, yy + .16, zt + s * 2.3 - .09, zt + s * 2.3 + .09)
    add("royal tomb", {**b.part(), "_about": "THE TOMB OF HENRY VII and Elizabeth of York (Pietro Torrigiano, 1512-18), the first work of the Renaissance in England, behind its grate"}); add("royal tomb bronze", g.part())


def inside(parts, build, add):
    """the Abbey's own order of things: the quire west of the crossing behind its screen, the sanctuary open to the people, the shrine behind the altar"""
    for k in ("choir stalls", "triumph cross", "west gallery", "gallery parapet", "organ", "high altar"): parts.pop(k); build.remove(k)
    zs, ze = ZA + 4 * BL, -L / 2; parts["altar"]["at"] = [at(0, 0, ze + 2.2, Q)]
    a, b = zs + 4.0, L / 2 - 9.0; parts["seating"].update(d=r4(b - a), at=[at(0, 0, (a + b) / 2, Q)])
    n = int((4 * BL - 3.0) / .74); xs = P["naveW"] / 2 - .55
    add("quire stalls", comp(U + "choir-stall", {}, [at(s * (xs - d), 0, ZA + 1.8 + .74 * k, -s * Q) for s in (-1, 1) for d in (0, 1.5) for k in range(n)], _about="THE QUIRE, west of the crossing, where the monks sang and the choir sings; its stalls of 1848"))
    w = P["naveW"] + .2
    add("quire screen", {"type": "wall", "width": r4(w), "height": 5.0, "thickness": 2.0, "openings": [win(2.4, 0, 2.5, w / 2, glass=False)], "at": [wall_at(0, 0, zs + .4, 0, 2.0)], "_about": "THE QUIRE SCREEN (Edward Blore, 1834), gilt and painted; Newton lies before it to the north, and the organ stands on it"})
    o, p = church.M(), church.M()
    for s in (-1, 1):
        x = s * (P["naveW"] / 2 - 1.3); o.box(x - 1.2, x + 1.2, 5.0, 7.4, zs - .4, zs + 1.2); o.box(x - 1.3, x + 1.3, 7.4, 7.6, zs - .5, zs + 1.3); m = o
        for zz in (zs - .5, zs + 1.3):
            for k in range(9): hh = 4.2 - abs(k - 4) * .45; p.lathe([(.11, 7.6), (.11, 7.6 + hh)], 8, x - 1.08 + .27 * k, zz + (.14 if zz < zs else -.14))
        o.pinnacle(x, 7.6, zs + .4, .9, 5.0)
    add("organ cases", {**o.part(), "_about": "the ORGAN in two cases on the screen (Harrison, 1937; Pearson's cases)"}); add("organ pipes", p.part())
    add("cosmati pavement", {"type": "box", "width": 7.5, "length": 7.5, "height": .04, "walked": True, "at": [at(0, 0, ze + 8.3)], "_about": "THE COSMATI PAVEMENT (1268), porphyry, glass and onyx laid by Odoricus of Rome: every king and queen since is crowned on it"})
    add("reredos", {"type": "wall", "width": r4(w), "height": 4.6, "thickness": .8, "openings": [win(1.3, 0, 2.0, q, glass=False) for q in (1.7, w - 1.7)], "at": [wall_at(0, 0, ze + .4, 0, .8)], "_about": "the high altar's screen (Sir George Gilbert Scott, 1867), a mosaic of the Last Supper on it; two doors to the shrine"})
    add("reredos mosaic", {"type": "box", "width": 3.0, "length": .06, "height": 1.3, "at": [at(0, 1.5, ze + .82)]})
    add("high altar", {"type": "box", "width": 3.0, "length": 1.1, "height": 1.05, "at": [at(0, .0, ze + 2.0)]})
    add("altar plate", {"type": "item", "item": "items/tools/candlestick", "at": [at(s * 1.2, 1.05, ze + 2.0) for s in (-1, 1)], "solid": False})
    # THE SHRINE of the Confessor in the apse; the CORONATION CHAIR by the west door; the WARRIOR's slab in the nave
    z = ze - 2.1; m, t = church.M(), church.M(); m.box(-.9, .9, 0, .35, z - 1.6, z + 1.6)
    for s in (-1, 1):
        for k in range(4): m.box(s * .52 - .2, s * .52 + .2, .35, 2.1, z - 1.3 + .8667 * k - .1, z - 1.3 + .8667 * k + .1)
    m.box(-.3, .3, .35, 2.1, z - 1.35, z + 1.35); m.box(-.8, .8, 2.1, 2.45, z - 1.5, z + 1.5)
    t.box(-.55, .55, 2.45, 3.4, z - 1.2, z + 1.2); t.rings([[(-.65, yy, q), (.65, yy, q), (0, yy + .7, q)] for yy, q in ((3.4, z - 1.3), (3.4, z + 1.3))])
    add("confessor's shrine", {**m.part(), "_about": "THE SHRINE OF EDWARD THE CONFESSOR (1269), the heart of the church and the only English shrine with its saint still in it; pilgrims knelt in its niches"}); add("shrine feretory", t.part())
    c, l, x, z = church.M(), church.M(), F.side, L / 2 + .1
    for s in (-1, 1):
        c.box(x + s * .36 - .04, x + s * .36 + .04, .32, 1.15, z - .32, z + .32); c.box(x + s * .36 - .05, x + s * .36 + .05, 1.15, 2.05, z + .28, z + .36)
        for q in (-1, 1): l.box(x + s * .36 - .1, x + s * .36 + .1, .12, .32, z + q * .2 - .12, z + q * .2 + .12)
    c.box(x - .36, x + .36, .7, .78, z - .32, z + .32); c.box(x - .36, x + .36, .32, .38, z - .32, z + .32); c.plate([(x - .36, .78), (x + .36, .78), (x + .36, 1.5), (x, 2.2), (x - .36, 1.5)], z + .29, z + .35)
    add("coronation chair step", {"type": "box", "width": 2.0, "length": 2.0, "height": .12, "at": [at(x, 0, z)]})
    add("coronation chair lions", l.part())
    add("coronation chair", {**c.part(), "_about": "THE CORONATION CHAIR (Walter of Durham, 1300), oak once gilt all over, made to hold the Stone of Scone under its seat; St George's Chapel, in the south tower's foot"})
    add("unknown warrior", {"type": "box", "width": 1.1, "length": 2.1, "height": .03, "walked": True, "at": [at(0, 0, L / 2 - 6.4)], "_about": "THE GRAVE OF THE UNKNOWN WARRIOR (11 November 1920), black Belgian marble, the one stone in the Abbey nobody steps on"})
    pop = [(s * .68, L / 2 - 6.4 + .24 * k) for s in (-1, 1) for k in range(-5, 6)] + [(.24 * k, L / 2 - 6.4 + s * 1.2) for s in (-1, 1) for k in range(-2, 3)]
    add("poppies", {"type": "column", "radius": .12, "height": .07, "sides": 7, "at": [at(a, 0, b) for a, b in pop]})


STONE = W("#cfc8b6", "#c0b8a4", "#dcd6c7", "#a39b87"); INSIDE = W("#d3cbb6", "#c5bca6", "#dfd8c6", "#aaa18b"); PORTLAND = W("#d9d5c8", "#cbc6b8", "#e4e1d6", "#b0ab9c"); GILT = {"color": "#b98a35", "accent": "#7e5a1c", "pat": "metal"}
c = lambda parts, col, acc, pat="plain", **k: {"parts": parts, "color": col, "accent": acc, "pat": pat, **k}
RULES = [
    {"parts": ["cosmati pavement", "confessor's shrine"], "pattern": "floors/cosmati"}, {"parts": ["reredos mosaic"], "pattern": "mosaic/wall apostles"}, {"parts": ["lady fans"], "pattern": "stone/ashlar fine", "palette": INSIDE},
    {"parts": ["quire screen", "reredos"], "pattern": "stone/perpendicular panels", "palette": W("#c9a655", "#8f6a2c", "#dfc583", "#3d4f7a"), "_about": "gilt and painted"},
    {"parts": ["shrine feretory", "coronation chair lions", "organ pipes", "royal tomb bronze"], **GILT}, c(["coronation chair", "organ cases", "banner poles"], "#5b3d25", "#3b2616", "wood"),
    c(["royal tomb", "unknown warrior"], "#1f2022", "#3a3a3d"), c(["poppies"], "#b3221f", "#7c1513"), c(["high altar"], "#7d1f2b", "#c9a14a"), c(["banners red"], "#a3232b", "#e0c060"), c(["banners blue"], "#26407f", "#d8dbe4"), c(["banners gold"], "#d2a63c", "#8d2026"),
    c(["clock dials/dial", "clock dials/ring"], "#1f2f4f", "#16233c"), {"parts": ["clock dials/marks", "clock dials/hub", "clock dials/hands"], **GILT},
    {"parts": ["lady turrets", "lady apse parapet", "lady north parapet", "lady south parapet", "lady west wall"], "side": "out", "pattern": "stone/perpendicular panels", "palette": PORTLAND},
    {"parts": ["towers", "west front"], "surface": "wall", "side": "out", "pattern": "stone/perpendicular panels", "palette": PORTLAND, "_about": "the front's panelling, recased in Portland stone"},
    {"parts": ["lady turret domes", "transept turret caps"], "pattern": "stone/ashlar fine", "palette": PORTLAND},
    {"parts": ["lantern cap", "vestibule roof"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead"},
]
DOORS = [
    {"_about": "the Great West Door", "at": [0, .9, r4(F.z - 1.55), 0], "w": 4.3, "h": 3.3, "style": "gothic-great"},
    {"_about": "the doors of the transept's fronts", "part": "church/transept ends", "below": 2, "style": "gothic"},
    {"_about": "Henry VII's gates of bronze, rose and portcullis", "part": "lady west wall", "below": 2, "style": "bronze"}, {"part": "lady west aisle walls", "below": 2, "style": "bronze"},
    {"_about": "the chapter house's oak", "part": "chapter house", "below": 2, "style": "gothic"}]
ABOUT = ("WESTMINSTER ABBEY (the Collegiate Church of St Peter), London, where the kings and queens of England have been crowned since 1066 and thirty of them lie: Henry III's church of 1245-69, French in its height, its ring of "
         "chapels and its flyers, the nave carried on in the same manner until 1517; Henry VII's Lady Chapel (1503-16) with its hanging vault; the west towers of 1745. PLAN from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0): "
         "eighteen bays of 5.86 m, a transept of three vessels 67 m from end to end, the chapels, the cloister, the chapter house. MEASURED (the Abbey's own figures): the nave's vault 31 m, the highest Gothic vault in England, the nave 10.6 m wide, the towers 68.6 m, "
         "161.5 m long. ESTIMATED: the storeys' heights, the openings, the furniture's places. NOT BUILT: most of its six hundred tombs, the galleries over the aisles (the Jubilee Galleries; a shallow triforium stands for them), "
         "the cloister walk under the south transept's west aisle (the walk ends beside it here), the Little Cloister, the sacristy of 2024.")

if __name__ == "__main__":
    C.finish(KEY, NAME, f"{NAME} (code/tools/archgen/westminster_abbey.py): its stone, its roof, its glass.", stone=STONE, inside=INSIDE, webs=C.CREAM, ribs=W("#d9cba6", "#c9a14a", "#e2d6b4", "#b18f48"), roof=("roofs/sheet metal", "lead"), glass="paris", extra=RULES)
    path = os.path.join(ROOT, f"assets/architecture/{KEY}.json")
    if not os.path.exists(path): open(path, "w").write('{"parts":{}}')
    parts, build, add = parts_build()
    def more(add, P_, A): outside(add, P_, A); lady_chapel(add); inside(parts, build, add)
    _gothic(KEY, NAME, ABOUT, {**P, "front": dict(P["front"]), "pinnacleKinds": list(P["pinnacleKinds"])}, None, False, parts, build, add, False, more); church.finish(KEY); print(KEY, len(parts))
    write_json(f"assets/doors/{KEY}.json", {"name": f"{NAME}: doors", "building": KEY, "_about": "the Abbey's doors: oak in the west front and the transept, bronze before Henry VII's chapel", "doors": DOORS}, indent=2); index_add(("Doors", f"doors/{KEY}"))
