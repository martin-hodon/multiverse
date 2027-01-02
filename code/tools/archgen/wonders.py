# TWO TEMPLES COUNTED AMONG THE SEVEN WONDERS, whole, as they were finished (2027-01-01):
#   temple-of-artemis       Ephesus, the later temple, begun c. 323 BC -- 127 Ionic columns, 36 of them carved, a court open to the sky
#   temple-of-zeus-olympia  Olympia, c. 472-456 BC -- Doric, six by thirteen; within it the seated ZEUS of Phidias, gold and ivory, c. 435 BC
#     python3 code/tools/archgen/wonders.py [name...]
# What is MEASURED, WELL KNOWN, ESTIMATED and NOT BUILT stands over each.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure import Figure
from greek_west import apron, peripteral
from hellenistic import marble_figure
from kit import FLAT, at, index_add, op, r4, tiles, wall_at, write_json
from meshkit import Mesh, Solid, band, rect_contour
from monument import Site, box
from statuary import FACE_NZ, FACE_PZ, statue
from temples import pediment_figures

Q = math.pi / 2
MARBLE = ["#e9e2d3", "#d6cdb9", "#f3eee3", "#b3a78f"]; STUCCO = ["#ebe4d4", "#ddd4c0", "#f4efe4", "#b9ae98"]


def doors(key, title, about, entries):
    write_json(f"assets/doors/{key}.json", {"name": f"{title}: doors", "building": key, "_about": about, "doors": entries}, indent=2)
    index_add(("Doors", f"doors/{key}"))


def lathe_at(prof, pts, n=16, **kw):
    """one turned piece, its foot at each of `pts`"""
    return Mesh().lathe(prof, n).part(at=[at(*p) for p in pts], **kw)


def slope(M, x0, x1, z0, z1, top, t):
    """a slab of roof from x0 to x1 (the eave and the ridge, either way), its upper face at top(x), t thick"""
    return M.rings([[(x0, top(x0) - t, z), (x1, top(x1) - t, z), (x1, top(x1), z), (x0, top(x0), z)] for z in (z0, z1)])


# WELL KNOWN (Pliny, Natural History 36.95-97): 425 by 225 feet, 127 columns 60 feet high, 36 of them carved, one by Skopas; its front to the west. PUBLISHED: eight columns
# across the front in three rows, nine across the back in two, twenty-one down each side, the sides double, the others in the porches; columns 17.65 m high; some 105 by 55 m over the
# columns; three openings in the pediment (on the city's coins). MEASURED (the drum in the British Museum): a carved drum 1.84 m high. HERE the count comes out: 24 + 18 + 64 round the
# outside, 12 in the front porch and 9 in the back one are 127; the front's three rows and the front porch are 36, and those are carved.
# ESTIMATED: which way Pliny's feet are read (here the lowest step: 125.8 by 66.6 m), the thirteen steps, the bays (8.6 m the middle one), the walls, the porches' depth, the entablature,
# the slope of the roof, the shrine. NOT BUILT: the altar's court before the front. THE FRAME: +z the west, the front.
def artemis():
    S = Site("temple-of-artemis", "Temple of Artemis, Ephesus"); D = S.D; A = D.add
    n, rise = 13, .206; b = r4(n * rise); W, L = 52.6, 111.8; R, H = .92, 17.65
    A("pavement", box(78, 138, .1, [at(0, -.1 + .02, 0)], walked=True), about="the precinct's floor on its marsh, over the charcoal and fleeces the first builders laid")
    A("platform", {"type": "crepidoma", "width": W, "length": L, "steps": n, "stepH": rise, "stepOut": .583, "at": [at(0, 0, 0)]}, about="THE PLATFORM, thirteen steps all round, 425 by 225 Roman feet at its foot")
    row = lambda j: 52.0 - 5.2 * j
    FX = [-23.7, -17.6, -11.6, -4.3, 4.3, 11.6, 17.6, 23.7]; BX = [-23.7, -17.6, -11.6, -5.8, 0, 5.8, 11.6, 17.6, 23.7]; side = (-23.7, -17.6, 17.6, 23.7)
    front = [(x, row(j)) for j in range(3) for x in FX]; porch = [(x, row(j)) for j in range(3, 9) for x in (-4.3, 4.3)]
    back = [(x, row(j)) for j in (19, 20) for x in BX]; rear = [(x, row(j)) for j in (16, 17, 18) for x in (-5.8, 0, 5.8)]; flank = [(x, row(j)) for j in range(3, 19) for x in side]
    carved = front + porch; plain = back + rear + flank; assert (len(carved), len(carved) + len(plain)) == (36, 127)
    C = lambda name, pts, about: A(name, {"type": "colonnade", "count": 1, "spacing": 1, "order": "ionic", "columnR": R, "height": H, "sides": 20, "at": [at(x, b, z) for x, z in pts]}, about=about)
    C("columns", plain, "the columns of the sides and the back, 17.65 m high, IONIC, one for each king, it was said")
    C("carved columns", carved, "the THIRTY-SIX CARVED COLUMNS, the front's three rows and the porch's two")
    y0, dr = b + 1.0, R + .1
    A("carved drums", lathe_at([(dr + .06, 0), (dr + .06, .1), (dr, .14), (dr, 1.72), (dr + .05, 1.76), (dr + .05, 1.84)], [(x, y0, z) for x, z in carved], 20), about="their lowest DRUM, 1.84 m high, the gods and heroes on it life-size")
    for k in range(2):
        marble_figure(D, f"drum figures {k + 1}", [at(x + (dr + .02) * math.sin(a), y0 + .1, z + (dr + .02) * math.cos(a), a) for x, z in carved for i in range(3) for a in (2 * math.pi * (i + k / 2) / 3 + x + z,)], 1.58, "draped", seed=3 + 4 * k)

    # the entablature: three fasciae, dentils, cornice; beams over every row
    yb = b + H; ya = yb + 1.7; yc = ya + 1.1; ex, ez = 23.7 + .8, 52 + .8
    A("architrave", band(rect_contour(-ex, ex, -ez, ez), [(-1.6, yb), (0, yb), (0, yb + .5), (.07, yb + .5), (.07, yb + 1.05), (.14, yb + 1.05), (.14, yb + 1.55), (.3, ya), (-1.6, ya)]).part(), about="the ARCHITRAVE in three bands; in the manner of Ionia no frieze over it")
    A("cornice", band(rect_contour(-ex, ex, -ez, ez), [(-1.6, ya), (.2, ya), (.2, ya + .42), (.85, ya + .5), (.85, ya + .8), (1.1, yc), (-1.6, yc)]).part(), about="the cornice over its dentils")
    dent = lambda e, l: [(-l + .3 + (2 * l - .6) * i / round(2 * l / .62), e) for i in range(round(2 * l / .62) + 1)]
    A("dentils", box(.34, .36, .36, [at(u, ya + .02, s * (v + .36)) for u, v in dent(ez, ex) for s in (-1, 1)] + [at(s * (v + .36), ya + .02, u, Q) for u, v in dent(ex, ez) for s in (-1, 1)]), about="the DENTILS, beam ends turned to stone")
    zd, zb = 6.0, -27.6; CW = 11.6; t = 1.2                                            # the door wall, the court's back wall, the long walls' middle
    beam = lambda x, za, zb_: (za - zb_, at(x, yb, (za + zb_) / 2, Q))
    runs = [beam(s * 17.6, 52 - .8, -52 + .8) for s in (-1, 1)] + [beam(s * 4.3, 51.2, zd + .8) for s in (-1, 1)] + [beam(s * 11.6, 51.2, 37.0) for s in (-1, 1)] + [beam(s * 11.6, -42.2, -51.2) for s in (-1, 1)] + [beam(x, zb - .8, -51.2) for x in (-5.8, 0, 5.8)]
    for k, l in enumerate(sorted({r4(q[0]) for q in runs})): A(f"beams {k + 1}", box(l, 1.5, 1.7, [p for m, p in runs if r4(m) == l]), about="the beams from the front to the walls" if not k else None)
    M = Mesh()
    for a_, c, d, e in tiles(-ex + 1.6, -ez + 1.6, ex - 1.6, ez - 1.6, [(-CW - t / 2, zb - .8, CW + t / 2, zd + .8)]): M.box((a_ + d) / 2, (c + e) / 2, d - a_, e - c, ya, ya + .4)
    A("ceiling", M.part(), about="the ceiling of cedar over the columns")

    # the roof: whole over both porches, and two slopes down the sides of the open court
    xe, zg = ex + 1.3, ez + 1.1; tan = math.tan(math.radians(13)); top = lambda x: yc + .5 + (ex + 1.1 - abs(x)) * tan; T = .5; M = Mesh()
    for s in (-1, 1):
        for z0, z1, xi in ((zd - .9, zg, 0), (-zg, zb + .9, 0), (zb + .9, zd - .9, CW - t / 2)): slope(M, s * xe, s * xi, z0, z1, top, T)
    A("roof", M.part(), about="THE ROOF of marble tiles; over the court there is none")
    M = Mesh(); under = lambda x: top(x) - T + .03; win = [(-8.9, -7.1, 1.1, 2.9), (-1.5, 1.5, .7, 4.1), (7.1, 8.9, 1.1, 2.9)]
    xs = sorted({-24.2, 24.2, 0, *[v for w in win for v in w[:2]], -16, 16})
    for zf in (ez - .55, -ez + .05):
        for x0, x1 in zip(xs, xs[1:]):
            w = next((w for w in win if w[0] - .01 <= x0 and x1 <= w[1] + .01), None)
            for f, g in (((lambda x: ya + .4, lambda x: ya + .4 + w[2]), (lambda x: ya + .4 + w[3], under)) if w else ((lambda x: ya + .4, under),)): M.rings([[(x0, f(x0), z), (x1, f(x1), z), (x1, g(x1), z), (x0, g(x0), z)] for z in (zf, zf + .5)])
    A("pediments", M.part(), about="THE PEDIMENTS, with the three openings the coins show: to lighten the middle bay, or for the goddess to be seen in")
    A("window frames", Mesh().rings([[(x, y, z) for x, y in ((-1.9, 0), (1.9, 0), (1.9, .25), (-1.9, .25))] for z in (-.1, .75)]).part(at=[at(0, ya + .4 + 4.1, ez - .55), at(0, ya + .4 + 4.1, -ez + .55, 2 * Q)]), about="the lintel over the great one")
    for i, x in enumerate((-12.2, -4.3, 4.3, 12.2)):
        A(f"amazon {i + 1}", statue((x, yc, ez + .35), kind="woman", style="greek", pose="stand", stone="painted", scale=1.55 if abs(x) < 9 else 1.3, seed=21 + i, hold={"R": "items/weapons/spear"}, face=FACE_PZ), about="AMAZONS, who were given refuge here" if not i else None)
    A("acroteria", {"type": "item", "item": "items/ornaments/acroterion", "params": {"h": 2.6}, "solid": False, "at": [at(0, top(0) - .06, s * (zg - .6)) for s in (-1, 1)]})

    # the walls: two porches and between them the court
    hw = top(CW + t / 2) - .25; Z0, Z1 = row(18) - .6, row(3) + .6; M = Solid()
    for s in (-1, 1): M.add(s * (CW - t / 2), s * (CW + t / 2), Z0, Z1, b, ya); M.add(s * (CW - t / 2), s * (CW + t / 2), zb - .8, zd + .8, ya, hw)
    M.add(-CW + t / 2, CW - t / 2, zb - .8, zb + .8, b, ya); A("walls", M.part(), about="THE WALLS, whose court was never roofed: too wide")
    iw = 2 * CW - t
    A("door wall", {"type": "wall", "width": r4(iw), "height": r4(ya - b), "thickness": 1.6, "openings": [op(iw / 2, 5.2, 0, 11.0, FLAT)], "beam": 6.2, "at": [at(0, b, zd + .8)]}, about="the wall of the GREAT DOOR, whose lintel, says Pliny, the goddess herself laid straight")
    M = Mesh(); g = CW - t / 2
    for z0, z1 in ((zd - .8, zd + .8), (zb - .8, zb + .8)): M.rings([[(-g, ya, z), (g, ya, z), (g, under(g), z), (0, under(0), z), (-g, under(g), z)] for z in (z0, z1)])
    A("court gables", M.part(), about="the gables either end of the court")
    dw = 5.2; A("door frame", Mesh().box(-dw / 2 - .35, 0, .7, .3, 0, 11.0).box(dw / 2 + .35, 0, .7, .3, 0, 11.0).box(0, 0, dw + 2.0, .45, 11.0, 11.9).part(at=[at(0, b, zd + .9)]), about="its frame, of marble, as its leaves were of cypress")
    pz = [zd - .8 - 3.2 - 5.1 * i for i in range(6)]
    A("court pilasters", box(.45, 1.5, 15.0, [at(s * (g - .2), b, z) for s in (-1, 1) for z in pz]), about="pilasters down the court")
    A("court band", box(.5, zd - zb - 1.6, .9, [at(s * (g - .22), b + 15.0, (zd + zb) / 2) for s in (-1, 1)]))

    # the shrine
    nz = -19.5; f = b + .54
    A("shrine steps", {"type": "crepidoma", "width": 7.4, "length": 9.4, "steps": 3, "stepH": .18, "stepOut": .36, "at": [at(0, b, nz)]}, about="THE SHRINE in the court, a small temple of its own")
    M = Solid(); M.add(-3.2, 3.2, nz - 4.3, nz + 1.4, f, f + 6.0); M.cut(-2.7, 2.7, nz - 3.8, nz + 1.4, f, f + 6.0); A("shrine walls", M.part())
    A("shrine columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "ionic", "columnR": .33, "height": 6.0, "sides": 20, "at": [at(x, f, nz + 3.95) for x in (-2.9, -1.45, 1.45, 2.9)]})
    A("shrine beams", band(rect_contour(-3.3, 3.3, nz - 4.4, nz + 4.35), [(-.75, f + 6.0), (0, f + 6.0), (.05, f + 6.5), (.05, f + 6.8), (.4, f + 6.95), (.4, f + 7.2), (-.75, f + 7.2)]).part())
    A("shrine ceiling", box(5.2, 7.35, .2, [at(0, f + 6.95, nz - .02)]))
    A("shrine roof", {"type": "roof", "form": "gable", "width": 7.5, "length": 9.45, "pitch": 15, "rake": {"h": .22, "out": .18}, "at": [at(0, f + 7.2, nz - .02)]})
    A("goddess base", box(1.9, 1.9, .9, [at(0, f, nz - 2.0)])); ephesia(D, (0, f + .9, nz - 2.0), 1.75)
    A("altar of the court", box(2.6, 1.5, 1.1, [at(0, b, -7.0)]), about="an altar for incense"); A("altar top", box(3.0, 1.9, .18, [at(0, b + 1.1, -7.0)]))

    everyone = [f"{q} {p}" for q in ("columns", "carved columns") for p in ("shafts",)]
    S.write("THE TEMPLE OF ARTEMIS AT EPHESUS, one of the Seven Wonders: the later temple, begun c. 323 BC on the ashes of the one Herostratos burned for fame, wrecked by the Goths in the 260s AD. +z the west, its front. WELL KNOWN (Pliny): 425 by 225 feet, 127 IONIC COLUMNS 60 feet high, 36 of them carved. Published: eight across the front in three rows, nine across the back, twenty-one a side; three openings in the pediment; the court within open to the sky. ESTIMATED: how the other columns fill the porches, the bays, the walls, the entablature, the roof, the shrine. NOT BUILT: the altar's court before it.",
            [{"parts": everyone + ["shrine columns shafts"], "count": 24, "pattern": "stone/fluted", "palette": MARBLE},
             {"parts": ["columns volutes", "carved columns volutes", "shrine columns volutes"], "color": "#ddcfae", "accent": "#b8923a", "pat": "grooves", "_about": "gilt, as the building accounts of Ionia say"},
             {"parts": ["columns capitals", "carved columns capitals", "shrine columns capitals"], "color": "#9a3826", "accent": "#2b4479", "pat": "grooves"},
             {"parts": ["carved drums"], "color": "#4d6791", "accent": "#3c537a", "pat": "plain", "_about": "the drums' ground, painted"},
             {"parts": ["pavement"], "pattern": "floors/flagstones", "palette": "limestone"},
             {"parts": ["goddess base", "altar top"], "color": "#3a3d42", "accent": "#2c2e32", "pat": "marble"},
             *EPHESIA,
             {"parts": ["dentils"], "color": "#f3eee3", "accent": "#d6cdb9", "pat": "marble"},
             {"parts": ["cornice"], "below": r4(ya + .43), "color": "#35558c", "accent": "#2b4479"},
             {"parts": ["pediments"], "surface": "wall", "color": "#2b5592", "accent": "#24497e"},
             {"parts": ["ceiling", "shrine ceiling"], "surface": "ceiling", "pattern": "panels/greek coffers", "scale": 1.3},
             {"parts": ["roof", "shrine roof"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "carrara"},
             {"parts": ["platform"], "pattern": "stone/ashlar fine", "palette": MARBLE, "scale": 1.6},
             {"surface": "floor", "pattern": "stone/marble", "palette": "carrara"}, {"surface": "wall", "pattern": "stone/ashlar fine", "palette": MARBLE, "scale": 1.5}],
            {"color": MARBLE[0], "accent": MARBLE[1], "pat": "marble"}, era="-323-268", region="Ionia", facts={"length": {"value": 125.8, "src": "Pliny, 425 Roman feet"}, "columns": {"value": 127, "src": "Pliny"}})
    doors("temple-of-artemis", "Temple of Artemis", "the great door of cypress between the front porch and the court, polished and fitted after four years in the glue", [{"part": "door wall", "style": "greek"}])


EPHESIA = [{"parts": ["goddess face", "goddess hand", "goddess feet"], "color": "#2a1d16", "accent": "#1c1410", "pat": "plain", "_about": "black wood, oiled with nard"},
           {"parts": ["goddess eggs", "goddess nimbus", "goddess beasts", "goddess crown", "goddess staves", "goddess zodiac"], "color": "#d6a93c", "accent": "#a87c22", "pat": "plain"},
           {"parts": ["goddess body", "goddess left sleeve", "goddess right sleeve"], "color": "#c99a34", "accent": "#8a6a1f", "pat": "plain"}]


def ephesia(D, p, k):
    """ARTEMIS OF THE EPHESIANS, k times a woman's height, looking along +z: a pillar of a body in a sheath of beasts, the rows of eggs, the forearms held out, the crown of walls"""
    F = Figure(D.add, p, k, prefix="goddess ")
    F.body("feet", [(0, 0, .05, .13, .13), (.05, 0, .05, .12, .13), (.08, 0, .04, .1, .1)], sides=12)
    F.body("body", [(.06, 0, 0, .15, .13), (.5, 0, 0, .165, .14), (.95, 0, 0, .19, .15), (1.15, 0, 0, .175, .14), (1.36, 0, 0, .21, .14), (1.46, 0, 0, .19, .11), (1.53, 0, 0, .07, .07)], sides=14, about="THE EPHESIAN ARTEMIS: not the huntress but the old goddess of the place")
    F.blob("beasts", [(x * .115, .16 + .14 * j, .135 - abs(x) * .035) for j in range(6) for x in (-1, 0, 1)], .035, .045, .035, sides=6, about="lions, bulls, griffins, bees, row over row down her skirt")
    F.blob("eggs", [(r * .062 * (1 + .06 * j), 1.02 + .09 * j, .15 - abs(r) * .014) for j in range(3) for r in (-2, -1, 0, 1, 2)], .036, .052, .038, sides=8, about="the eggs on her breast -- or dates, or bulls' stones: nobody knows")
    F.blob("zodiac", [(x * .05, 1.37 - .02 * (2 - abs(x)), .135) for x in (-2, -1, 0, 1, 2)], .024, .024, .02, sides=6)
    for s, n in ((-1, "left"), (1, "right")):
        D.add(f"goddess {n} sleeve", F_tube(F, [(s * .19, 1.38, 0, .055), (s * .225, 1.14, .05, .05), (s * .25, 1.1, .26, .035)])); F.names.append(f"goddess {n} sleeve")
    F.blob("hand", [(s * .25, 1.1, .3) for s in (-1, 1)], .03, .025, .05, sides=6)
    F.blob("face", [(0, 1.63, .02)], .082, .11, .09, sides=12)
    D.add("goddess nimbus", Mesh().plate([(.2 * k * math.cos(2 * math.pi * i / 24), .2 * k * math.sin(2 * math.pi * i / 24)) for i in range(24)], -.03 * k, 0).part(at=[at(p[0], p[1] + 1.66 * k, p[2] - .03 * k)]))
    D.add("goddess crown", lathe_at([(.095 * k, 0), (.095 * k, .07 * k), (.11 * k, .08 * k), (.11 * k, .16 * k), (.125 * k, .17 * k), (.125 * k, .25 * k), (.1 * k, .25 * k), (.1 * k, .2 * k)], [(p[0], p[1] + 1.7 * k, p[2])], 12), about="the city's walls on her head")
    D.add("goddess staves", {"type": "column", "radius": r4(.014 * k), "height": r4(1.14 * k), "sides": 8, "at": [at(p[0] + s * .25 * k, p[1], p[2] + .33 * k) for s in (-1, 1)]})


def F_tube(F, pts):
    """a bent arm as one part: two lofts' worth of rings along its path"""
    M = Mesh(); R = []
    for i, (x, y, z, r) in enumerate(pts):
        a, c = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = [c[j] - a[j] for j in range(3)]; l = math.hypot(*d); d = [v / l for v in d]
        u = (d[1], -d[0], 0) if abs(d[2]) < .9 else (1, 0, 0); m = math.hypot(*u); u = [v / m for v in u]; w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
        R.append([F.world(*[q + r * (math.cos(t) * e + math.sin(t) * g) for q, e, g in zip((x, y, z), u, w)]) for t in [2 * math.pi * j / 8 for j in range(8)]])
    return M.rings(R).part()


# PUBLISHED (Doerpfeld's survey; Pausanias 5.10-11; Wikipedia): 27.68 by 64.12 m on the top step, three steps, six by thirteen columns 10.43 m high and 2.25 thick, 20.25 m to the top of the gable; the naos 13.26 by
# 28.74 m in three aisles, seven columns a side in two storeys; a ramp at the east front; the ZEUS some 12.4 m high on a base 6.65 by 9.93 m and 1.09 high, a basin of black stone before him for the oil
# that kept the ivory; galleries, by which one came near his face, and a winding stair; on the gable a gilt Victory, gilt cauldrons on the corners; Mummius's twenty-one gilt shields over the columns.
# ESTIMATED: the inner columns' measures, the galleries' width, the stair's place (both sides of the door), the throne's carving, the porch's columns, the steps (equal here; they were .48, .48 and .56).
# NOT BUILT: the twenty-one marble figures of each pediment as they are in the museum (thirteen of our own stand for them), the bronze doors between the porch's columns. THE FRAME: +z the east, the front.
def olympia():
    S = Site("temple-of-zeus-olympia", "Temple of Zeus, Olympia"); D = S.D; A = D.add; W, L, DM = 27.68, 64.12, 2.25
    g = apron(S, W + 8, L + 26, "the Altis, the grove of Zeus", m=8.0, drop=.3, seed=7); y0 = g - .1; st = .5
    b, yc = peripteral(S, W, L, 6, 13, DM, 10.43, 3.51, .66, 3, st, .52, y0, inset=1.2, cornOut=.62, gables=False); yt = yc - .66; yb = b + 10.43
    rw, run = 6.4, 11.0; z0 = L / 2
    A("ramp", Mesh().rings([[(x, g - .2, z0 + run), (x, g, z0 + run), (x, b - .002, z0 - .01), (x, g - .2, z0 - .01)] for x in (-rw / 2, rw / 2)]).part(walked=True), about="THE RAMP up to the east front")

    # porch, naos, back porch
    cw, t = 16.03, 1.385; ci = cw / 2 - t; zp, zi, zq, ze = 23.42, 14.0, -14.74, -23.42; dt = 1.6; f = b; hw = yt - f; M = Solid()
    for s in (-1, 1): M.add(s * ci, s * cw / 2, ze, zp, f, yt)
    M.add(-ci, ci, zq - dt, zq, f, yt); A("naos walls", M.part(), about="THE NAOS, its long walls run out to make a porch either end")
    A("naos front", {"type": "wall", "width": r4(2 * ci), "height": r4(hw), "thickness": dt, "openings": [op(ci, 4.8, 0, 8.6, FLAT)], "beam": 6.0, "at": [at(0, f, zi + dt)]}, about="the wall with the great door")
    A("porch columns", {"type": "colonnade", "count": 2, "spacing": 5.3, "order": "doric", "columnR": .98, "height": 10.43, "sides": 20, "at": [at(0, f, s * (zp - 1.05)) for s in (-1, 1)]}, about="two columns between the walls' ends, before and behind")
    A("porch beams", box(2 * ci, 1.7, 1.77, [at(0, yb, s * (zp - .87)) for s in (-1, 1)]))
    A("porch frieze", box(2 * ci + .02, 1.56, yt - yb - 1.77, [at(0, yb + 1.77, s * (zp - .87)) for s in (-1, 1)]), about="THE LABOURS OF HERAKLES, twelve metopes of Parian marble, six over each porch")
    A("porch triglyphs", box(.8, .1, yt - yb - 1.77, [at(u, yb + 1.77, s * (zp - .05)) for u in [(-3 + k) * 2.1 for k in range(7)] for s in (-1, 1)]))
    ring = DM * .56; A("ceiling", {"type": "coffered-ceiling", "width": r4(W - 2.4 - 2 * ring), "length": r4(L - 2.4 - 2 * ring), "thickness": .66, "nx": 12, "nz": 28, "depth": .25, "steps": 1, "at": [at(0, yt, 0)]}, about="the ceiling, close over his head: if he stood up, said Strabo, he would take the roof off")
    w = W - 2.4 + 2 * ring + 1.24; l = L - 2.4 + 2 * ring + 1.24; rec = 1.15; pitch = 13.3; ridge = w / 2 * math.tan(math.radians(pitch))
    A("roof", {"type": "roof", "form": "gable", "width": r4(w), "length": r4(l - 2 * rec), "pitch": pitch, "rake": {"h": .6, "out": rec}, "at": [at(0, yc, 0)]}, about="THE ROOF, its tiles of marble sawn so thin that light came through")
    n = 51; A("lion heads", Mesh().rings([[(r * math.cos(q), .2 + r * math.sin(q), z) for q in [2 * math.pi * i / 8 for i in range(8)]] for r, z in ((.24, -.05), (.25, .1), (.15, .27), (.09, .36))]).part(at=[at(s * w / 2, yc - .42, -l / 2 + l * (k + .5) / n, s * Q) for s in (-1, 1) for k in range(n)]), about="the 102 LION HEADS that spouted the rain")
    fx = W / 2 - 1.2 + ring + .02; fz = L / 2 - 1.2 + ring + .02; fr = yb + 3.51 * .75
    bayx = [(-4.5 + k) * (W - 2.4) / 10 for k in range(10)]; bayz = [(L - 2.4) / 2 - (k + .5) * (L - 2.4) / 24 for k in range(11)]
    A("shields", Mesh().rings([[(r * math.cos(q), r * math.sin(q), z) for q in [2 * math.pi * i / 20 for i in range(20)]] for r, z in ((.56, -.03), (.56, .05), (.42, .1), (.1, .17))]).part(at=[at(x, fr, fz) for x in bayx] + [at(fx, fr, z, Q) for z in bayz]), about="twenty-one GILT SHIELDS on the metopes, a Roman's: Mummius gave them when he had burned Corinth")
    zl = L / 2 - 1.2 + ring + .1
    for k, v in {**pediment_figures(zl, yc, w / 2 - .6, ridge - .5, FACE_PZ, 13, 5, stone="painted"), **pediment_figures(-zl, yc, w / 2 - .6, ridge - .5, FACE_NZ, 13, 8, stone="painted")}.items(): A(k, v)
    D.parts["pediment east 6"]["_about"] = "THE EAST PEDIMENT: Pelops and Oinomaos before their race; the west, the Lapiths' fight with the centaurs, Apollo over it"
    ap = yc + ridge + .6 / math.cos(math.radians(pitch)); ac = l / 2 - .45
    A("victory base", box(.9, .8, .75, [at(0, ap - .5, s * ac) for s in (-1, 1)]))
    for s, nm in ((1, "victory"), (-1, "victory west")): A(nm, statue((0, ap + .25, s * ac), kind="woman", style="greek", pose="stand", wings="raised", stone="gold", scale=1.25, seed=3, hold={"R": "items/tools/victor-wreath"}, face=FACE_PZ if s > 0 else FACE_NZ), about="the gilt VICTORY of Paionios on the gable" if s > 0 else None)
    A("cauldron blocks", box(.8, .8, .62, [at(sx * (w / 2 - .45), yc, sz * (l / 2 - .5)) for sx in (-1, 1) for sz in (-1, 1)]))
    A("cauldrons", lathe_at([(.28, 0), (.3, .1), (.12, .18), (.12, .5), (.42, .68), (.58, .95), (.52, 1.2), (.6, 1.3), (.5, 1.3)], [(sx * (w / 2 - .45), yc + .6, sz * (l / 2 - .5)) for sx in (-1, 1) for sz in (-1, 1)]), about="gilt cauldrons on the four corners")

    # inside: two storeys of columns, the galleries over the aisles, a winding stair to each
    xc, rl, ru = 4.08, .72, .5; zs = [(zi + zq) / 2 + (k - 3) * 3.6 for k in range(7)]; hl, al = 6.9, .75; fg = f + hl + al; hu = 5.3
    for nm, y, r, h, e, ze_ in (("inner columns", f, rl, hl, al, zs[-1] + .72), ("inner columns upper", fg, ru, hu, yt - fg - hu, zi)):
        A(nm, {"type": "colonnade", "count": 1, "spacing": 1, "order": "doric", "columnR": r, "height": h, "sides": 20, "at": [at(s * xc, y, z) for s in (-1, 1) for z in zs]}, about="seven columns a side in TWO STOREYS" if y == f else None)
        A(nm.replace("columns", "beams"), box(1.44 if y == f else 1.0, r4(ze_ - zq), e, [at(s * xc, y + h, (ze_ + zq) / 2) for s in (-1, 1)]))
    ge = xc + .72; rs = 1.15; sx, sz = ci - .05 - rs, zi - .1 - rs; front = sz - rs + .03; M = Mesh()
    for s in (-1, 1): M.box(s * (ge + ci) / 2, (zq + front) / 2, ci - ge, front - zq, fg - .32, fg)
    A("galleries", M.part(walked=True), about="THE GALLERIES over the aisles, from which one came near the god")
    for s, hand in ((-1, "right"), (1, "left")):
        A(f"gallery stair {'north' if s < 0 else 'south'}", {"type": "spiral-stair", "radius": rs, "newel": .12, "turn": 25, "rise": .191, "top": r4(fg - f), "landing": 0, "soffit": .2, "hand": hand, "postAbove": .9, "at": [at(s * sx, f, sz, r4(math.pi - (1 if hand == "right" else -1) * math.radians(39.1 * 25)))]}, about="the WINDING STAIR beside the door" if s < 0 else None)
    A("gallery rails", Solid_rails([(s * xc, z0_, z1_) for s in (-1, 1) for z0_, z1_ in zip([zq] + [z + ru - .03 for z in zs], [z - ru + .03 for z in zs])], fg).part(), about="a parapet between the upper columns")

    # THE GOD
    bz = zq + 1.75 + 9.93 / 2; yb0 = f + 1.09
    A("god's base", box(6.65, 9.93, 1.09, [at(0, f, bz)]), about="THE BASE, of black Eleusinian stone, the birth of Aphrodite along it in gold")
    A("base reliefs", box(.5, .12, .62, [at(-2.7 + .6 * k, f + .25, bz + 9.93 / 2) for k in range(10)]))
    A("oil basin", box(6.6, 6.4, .03, [at(0, f, bz + 9.93 / 2 + 3.25)], walked=True), about="the floor before him, black, a rim of white marble round it, where the oil stood that kept the ivory from cracking")
    A("oil rim", band(rect_contour(-3.3, 3.3, bz + 4.975, bz + 11.4), [(-.3, f - .05), (0, f - .05), (0, f + .1), (-.3, f + .1)]).part())
    figures = zeus(S, yb0, bz)

    sh = ["peristyle shafts", "porch columns shafts", "inner columns shafts", "inner columns upper shafts"]; blue = {"color": "#2b4479", "accent": "#233866"}; red = {"color": "#9a3826", "accent": "#86301f"}; gold = {"color": "#d6a93c", "accent": "#a87c22", "pat": "plain"}
    herakles = [{"parts": ["porch frieze"], "surface": "wall", "within": [-6.7, a, 6.7, c], "pattern": f"greek/brandenburg-herakles-{k}", "params": {"W": 2.1, "H": 1.74}, "palette": MARBLE, "align": "above", "above": r4(yb + 1.77)} for k, a, c in ((1, zp - .2, zp), (3, -zp, -zp + .2))]
    S.write("THE TEMPLE OF ZEUS AT OLYMPIA (c. 472-456 BC, by Libon of Elis), the pattern of the Doric temple, and in it one of the Seven Wonders: the ZEUS of Phidias (c. 435 BC), seated, of gold and ivory. +z the east, its front. PUBLISHED: 27.68 by 64.12 m, six by thirteen columns 10.43 m high, 20.25 m to the gable's top; seven columns a side within, in two storeys; the god 12.4 m high, a Victory in his right hand, a sceptre with an eagle in his left, a basin of oil before him, galleries beside him. ESTIMATED: the inner columns, the stairs' place, the throne. Burned in AD 425, thrown down by earthquakes in the sixth century.",
            [{"parts": ["ground"], "pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.3}, {"parts": sh, "count": 20, "pattern": "stone/fluted", "palette": STUCCO, "_about": "shell limestone under fine white stucco"},
             {"parts": ["peristyle triglyphs", "porch triglyphs"], "color": "#1c2538", "accent": "#2f4166", "pat": "grooves"}, *herakles,
             {"parts": ["peristyle entablature"], "above": r4(yb + 1.75), "color": "#ddd4c0", "accent": "#cfc4ac", "_about": "the outer metopes were plain"}, {"parts": ["peristyle entablature"], "above": r4(yb + 1.58), **red},
             {"parts": ["peristyle cornice"], "surface": "ceiling", **blue, "pat": "grooves"}, {"parts": ["roof"], "surface": "wall", **blue}, {"parts": ["roof"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "carrara"},
             {"parts": ["lion heads"], "color": "#e9e2d3", "accent": "#c9bfa8", "pat": "marble"}, {"parts": ["shields", "cauldrons", "base reliefs"], **gold},
             *ZEUS, {"parts": figures, **gold}, {"parts": ["god's base", "oil basin"], "color": "#25272b", "accent": "#1b1d20", "pat": "marble"}, {"parts": ["oil rim"], "color": "#f3eee3", "accent": "#d6cdb9", "pat": "marble"},
             {"parts": ["ceiling"], "pattern": "panels/greek coffers", "scale": 1.2},
             {"surface": "floor", "pattern": "floors/flagstones", "palette": STUCCO}, {"surface": "wall", "pattern": "stone/ashlar fine", "palette": STUCCO, "scale": 1.4}],
            {"color": STUCCO[0], "accent": STUCCO[1], "pat": "marble"}, era="-456-425", region="Greece", facts={"length": {"value": 64.12, "src": "the top step, Doerpfeld"}, "height": {"value": 20.25, "src": "Doerpfeld"}})
    doors("temple-of-zeus-olympia", "Temple of Zeus, Olympia", "the great doors of the naos, sheathed in bronze", [{"part": "naos front", "style": "greek"}])


def Solid_rails(runs, y):
    """parapets along z: (x, z0, z1) each, a base, a slab and a cap"""
    M = Mesh()
    for x, z0, z1 in runs:
        for w, a, b in ((.3, 0, .14), (.16, .14, .88), (.3, .88, 1.0)): M.box(x, (z0 + z1) / 2, w, z1 - z0, y + a, y + b)
    return M


ZEUS = [{"parts": ["throne seat", "throne back", "footstool"], "color": "#2a201a", "accent": "#1c1512", "pat": "plain", "_about": "ebony and cedar"},
        {"parts": ["throne screens"], "color": "#27477a", "accent": "#1d3763", "pat": "plain", "_about": "the barriers Panainos painted, blue before the god"},
        {"parts": ["throne trim", "throne legs", "throne arms", "sceptre", "eagle"], "color": "#d6a93c", "accent": "#a87c22", "pat": "plain"}]


def zeus(S, y, bz):
    """ZEUS ENTHRONED: the throne's masses in metres on the base's top `y`, its back to -z; the god a statue marker `k` times a man's size; returns the names of the gilt figures on it"""
    D = S.D; A = D.add; k = GOD["k"]; seat = y + GOD["seat"]; zb = bz - 4.1; zf = zb + 5.0; hw = 2.75; back = y + 9.9
    A("throne legs", Mesh().box(-hw + .3, zb + .3, .6, .6, y, seat + 2.3).box(hw - .3, zb + .3, .6, .6, y, seat + 2.3).box(-hw + .3, zf - .3, .6, .6, y, seat + 2.3).box(hw - .3, zf - .3, .6, .6, y, seat + 2.3).part(), about="THE THRONE: gold, ebony, ivory and stones, a Victory dancing at each leg")
    A("throne screens", Mesh().box(0, zf - .3, 2 * hw - 1.2, .2, y, seat - .5).box(-hw + .3, zb + 2.5, .2, 3.8, y, seat - .5).box(hw - .3, zb + 2.5, .2, 3.8, y, seat - .5).box(0, zb + .3, 2 * hw - 1.2, .2, y, seat - .5).part(), about="painted barriers between the legs")
    A("throne seat", box(2 * hw - .1, 4.9, .5, [at(0, seat - .5, zb + 2.5)]))
    A("throne arms", Mesh().box(-hw + .25, zb + 2.5, .5, 5.2, seat + 2.3, seat + 2.65).box(hw - .25, zb + 2.5, .5, 5.2, seat + 2.3, seat + 2.65).part())
    A("throne back", box(2 * hw - .6, .4, back - seat, [at(0, seat, zb + .25)]))
    A("throne trim", Mesh().box(-hw + .2, zb + .25, .4, .6, seat + 2.65, back).box(hw - .2, zb + .25, .4, .6, seat + 2.65, back).box(0, zb + .25, 2 * hw + .4, .7, back, back + .35).part())
    gilt = marble_figure(D, "back figures", [at(x, back + .35, zb + .25) for x in (-2.3, -1.75, -1.2, 1.2, 1.75, 2.3)], 1.5, "draped", seed=4, about="the three Graces and the three Seasons on its back")
    gilt += marble_figure(D, "throne victories", [at(x, y, z, q) for x, z, q in ((-hw + .9, zf + .25, 0), (hw - .9, zf + .25, 0), (-hw - .2, zf - .9, -Q), (hw + .2, zf - .9, Q), (-hw - .2, zb + .9, -Q), (hw + .2, zb + .9, Q))], 1.7, "draped", seed=6)
    A("footstool", box(3.3, 1.9, GOD["stool"], [at(0, y, zf + 1.15)]), about="the footstool, the Amazons' battle on it")
    A("god", statue((0, seat, zb + GOD["z"]), kind="man", style="greek", pose=GOD["pose"], stone="chryselephantine", scale=k, seed=2, wear=["jewelry/head/laurel-wreath"], face=FACE_PZ), about="ZEUS, ivory and gold, a crown of olive on his head")
    hx, hy, hz = GOD["sceptre"]; A("sceptre", lathe_at([(.1, 0), (.1, hy - y), (.2, hy - y + .1), (.2, hy - y + .25), (.07, hy - y + .35)], [(hx, y, hz)], 10), about="his sceptre, of many metals, the eagle on it")
    A("eagle", Mesh().rings([[(r * math.cos(q), v + .3 * r * math.sin(q), u + r * math.sin(q)) for q in [2 * math.pi * i / 8 for i in range(8)]] for r, v, u in ((.03, 0, -.1), (.17, .15, -.04), (.2, .4, 0), (.1, .62, .05), (.09, .74, .1), (.02, .8, .2))])
      .plate([(.1, .5), (.55, .75), (.62, .5), (.45, .1), (.15, .12)], -.05, .03).plate([(-.1, .5), (-.55, .75), (-.62, .5), (-.45, .1), (-.15, .12)], -.05, .03).part(at=[at(hx, hy + .3, hz)]))
    A("victory in his hand", statue(GOD["nike"], kind="woman", style="greek", pose="stand", wings="raised", stone="chryselephantine", scale=1.0, seed=9, hold={"R": "items/tools/victor-wreath"}, face=FACE_PZ), about="a VICTORY, as tall as a woman, on his right hand")
    return gilt


GOD = {"k": 8.9, "seat": 3.75, "stool": .7, "z": 2.4, "pose": "enthroned left", "sceptre": (3.17, 14.1, -6.75), "nike": (-2.2, 9.25, -6.1)}

ALL = {"temple-of-artemis": artemis, "temple-of-zeus-olympia": olympia}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
