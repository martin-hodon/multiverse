"""MAYA PALACES AND PYRAMIDS BEYOND THE FIRST ONES, AND SEWU (2027-01-01).
`puuc`: the long houses of Yucatan: plain walls below, above them a broad frieze of lattice and masks of Chaac. `mesoamerica.talud_bodies` and `stair`: the pyramids. components/candi (javanese.py): Sewu.
#   uxmal-nunnery       four long houses round a court, about 900          uxmal-governor     the longest facade of the Maya, 98 m, on three terraces
#   xunantunich-castillo   Belize, 40 m, its stucco frieze              caracol-caana      'sky palace', 43 m, a palace of pyramids on a pyramid
#   sewu                Java, 792: 249 temples
    python3 code/tools/archgen/maya_sewu.py [name ...]
MEASURED and ESTIMATED stand in each _about. Plans after OpenStreetMap (ODbL)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from javanese import candi, finish_rules
from meshkit import Mesh
from mesoamerica import stair as mstair, talud_bodies
from precinct import Grounds, relief, rocks
from monument import Site, box, heightfield
from pagodas_more import stair
PI, Q = math.pi, math.pi / 2; SRC = " (code/tools/archgen/maya_sewu.py)"; FL = {"profile": "flat"}; FR = (0, Q, PI, -Q)
o = lambda u, w, s, p: {"at": r4(u), "width": r4(w), "sill": s, "springing": p, "head": FL, "glass": False}
LIME = ["#cfc4ab", "#c0b499", "#ddd3bd", "#a3977c"]; GROUND = {"parts": ["ground"], "pattern": "materials/meadow", "palette": "meadow"}


def mask(w=1.9, h=1.5):
    """CHAAC: two eyes in square sockets, a hook of a nose, teeth, ears with rings"""
    M = Mesh().box(0, .1, w, .2, 0, h); [M.box(s * w * .24, .25, w * .3, .14, h * .45, h * .85).box(s * w * .24, .36, w * .13, .12, h * .56, h * .74).box(s * w * .44, .24, w * .1, .14, h * .1, h * .92) for s in (-1, 1)]; M.box(0, .25, w * .6, .14, h * .1, h * .22); [M.box(x * w * .1, .29, w * .05, .12, h * .18, h * .32) for x in (-2, -1, 0, 1, 2)]
    M.rings([[(x, h * y, z) for x in (-.1, .1) for y, z in (((a, b), (a2, b2)) if x < 0 else ((a2, b2), (a, b)))] for a, b, a2, b2 in ((.38, .28, .62, .28), (.34, .65, .56, .68), (.45, .92, .6, .8), (.66, .98, .66, .82))]); return M


def lattice(M, a, b, y, h, z, w=.11):
    """the stone lattice of a Puuc frieze between `a` and `b` along a front whose face is `z`: crossed bars of cut stone in square fields"""
    n = max(1, round((b - a) / h)); s = (b - a) / n; k = 3
    for i in range(n):
        for c in range(1 - k, k):
            lo, hi = max(0, -c / k), min(1, 1 - c / k)
            for e, d in ((1, .1), (-1, .07)):
                P = [(a + s * (i + (t if e > 0 else 1 - t)), y + h * (t + c / k)) for t in (lo, hi)]; q = w * .7; M.rings([[(u + (q if j in (1, 2) else -q), v, z + (d if j > 1 else -.02)) for j in (0, 1, 2, 3)] for u, v in P])


def puuc(A, nm, cx, cz, yaw, L, D, y, n, hw=3.0, hf=2.9, dw=1.7, stacks=(), corner=3, about=None, pitch=None, two=True, crest=0):
    """a long house L by D, its front (`n` doors) along its +z: two rows of rooms under a corbelled vault, the frieze a hand proud of the wall between two mouldings, masks over the doors `stacks` and up the corners"""
    f = lambda u, v, yy, a=0: at(cx + u * math.cos(yaw) + v * math.sin(yaw), yy, cz - u * math.sin(yaw) + v * math.cos(yaw), yaw + a); p = pitch or L / n; us = [(i - (n - 1) / 2) * p for i in range(n)]; T = .85
    A(nm, {"type": "enclosure", "plan": {"rect": [L, D]}, "thickness": T, "height": hw + hf, "interior": True, "glass": False, "openings": [], "faces": {"0": [o(u, dw, 0, 2.5) for u in us]}, "at": [f(0, 0, y)]}, about=about)
    if two: A(f"{nm} middle wall", {"type": "wall", "width": r4(L - 2 * T), "height": hw + hf - .1, "thickness": .8, "glass": False, "openings": [o(u + L / 2 - T, dw * .8, 0, 2.2) for u in us], "at": [f(0, .4, y)]})
    if n > 1: A(f"{nm} cross walls", box(.7, D - 2 * T, hw + hf - .1, [f((a + b) / 2, 0, y) for a, b in zip(us, us[1:])]))
    V = Mesh(); zs = [(-D / 2 + T, -.02), (.42, D / 2 - T)] if two else [(-D / 2 + T, D / 2 - T)]                                     # the corbelled vaults: stones stepping in from either wall to a slab
    for z0, z1 in zs:
        for k in range(6): e = (z1 - z0) * .42 * (k + 1) / 6; yy = hw - .3 + (hf + .2) * k / 6; [V.box(0, z_, L - 2 * T + .02, e, yy, yy + (hf + .2) / 6 + .01) for z_ in (z0 + e / 2 - .01, z1 - e / 2 + .01)]
    A(f"{nm} vaults", V.part(at=[f(0, 0, y)]))
    A(f"{nm} roof", box(L - .1, D - .1, .5, [f(0, 0, y + hw + hf - .02)])); E = lambda e, h: {"type": "enclosure", "plan": {"rect": [r4(L + 2 * e), r4(D + 2 * e)]}, "thickness": r4(e + .3), "height": h, "openings": []}
    A(f"{nm} frieze", {**E(.16, hf - .7), "at": [f(0, 0, y + hw + .3)]}); A(f"{nm} mouldings", {**E(.42, .36), "at": [f(0, 0, y + hw), f(0, 0, y + hw + hf - .42)]}); A(f"{nm} plinth", {**E(.2, .4), "faces": {"0": [o(u, dw + .2, 0, .4) for u in us]}, "at": [f(0, 0, y)]})
    w, h = 1.5, (hf - .72) / 2; ks = [f(u, D / 2 + .14, y + hw + .34 + j * h) for u in (us[i] for i in stacks) for j in range(2)]
    if corner: ks += [f(s * (L / 2 - .9), D / 2 + .14, y + hw + .34 + j * h) for s in (-1, 1) for j in range(2)] + [f(s * (L / 2 + .14), D / 2 - .9, y + hw + .34 + j * h, s * Q) for s in (-1, 1) for j in range(2)]
    edge = L / 2 + .15 - (1.7 if corner else .2); at_ = [-edge, *[us[i] + e * (w / 2 + .06) for i in stacks for e in (-1, 1)], edge]; R = Mesh(); [lattice(R, a, b, y + hw + .37, hf - .84, D / 2 + .16) for a, b in zip(at_[::2], at_[1::2]) if b - a > .5]; A(f"{nm} lattice", R.part(at=[f(0, 0, 0)]), about="the frieze of crossed stones, thousands of them cut to one measure" if about else None)
    if ks: A(f"{nm} masks", mask(w, h - .03).part(at=ks), about="Chaac, the rain, with the long nose: there is no river in Yucatan" if about else None)
    if crest: A(f"{nm} crest", box(3.0, 1.0, 2.6, [f(us[i], D / 2 - .6, y + hw + hf + .4) for i in stacks])); A(f"{nm} crest masks", mask(2.2, 1.2).part(at=[f(us[i], D / 2 - .12, y + hw + hf + .45 + 1.25 * j) for i in stacks for j in range(2)]))
    return [f"{nm} frieze"]


WARM = ["#dcc095", "#cdae80", "#e8d1a8", "#b2956a"]


def finish(S, A, about, lat, extra=(), **k):
    S.write(about + SRC, [GROUND, *extra, {"parts": lat, "pattern": "stone/ashlar fine", "palette": ["#ad8f63", "#9f8257", "#b99b70", "#87693f"]}, {"side": "in", "color": "#d9cfb8", "accent": "#c3b79c", "pat": "plaster"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"}, {"pattern": "stone/ashlar", "palette": WARM}], {"color": WARM[0], "accent": WARM[3], "pat": "ashlar"}, **k)


def nunnery():
    S = Grounds("uxmal-nunnery", "Nunnery Quadrangle, Uxmal"); A = S.D.add; P = 2.0; A("platform", box(98, 88, P, [at(0, 0, 0)], walked=True), about="the platform"); mstair(A, "way up", 0, 0, 0, 0, P, 44, 20, about="the steps up to the gate", steep=False, rise=.2, run=.32, alfarda=0); L = []
    hs = P + 1.2; A("south terrace", Mesh().box(-22.4, 35.5, 40.4, 12, P - .02, hs).box(22.4, 35.5, 40.4, 12, P - .02, hs).part(walked=True)); [mstair(A, f"south stair {i + 1}", s * 22.6, P, 35.5, PI, 1.18, 6, 18, rise=.2, run=.32, steep=False, alfarda=0) for i, s in enumerate((-1, 1))]
    for s, nm in ((-1, "south-west house"), (1, "south-east house")): L += puuc(A, nm, s * 22.6, 35.5, PI, 36.4, 8.6, hs, 8, 2.8, 2.3, 1.4, corner=0, about="THE SOUTH HOUSE, the way in through its middle; eight doors, over each the picture of a hut like those still built" if s < 0 else None)
    A("huts", Mesh().box(0, .1, 1.5, .24, 0, .8).rings([[(-.95, .8, z), (.95, .8, z), (.35, 1.5, z), (-.35, 1.5, z)] for z in (0, .3)]).part(at=[at(s * 22.6 + (i - 3.5) * 4.55, hs + 3.2, 35.5 - 4.3 - .14, PI) for s in (-1, 1) for i in range(8)]))
    A("gate lintel", {"type": "wall", "width": 9.0, "height": 6.4, "thickness": 8.4, "glass": False, "openings": [{"at": 4.5, "width": 3.4, "sill": 0, "springing": 2.6, "head": {"profile": "pointed", "spread": .8}, "glass": False}], "at": [at(0, P, 39.7)]}, about="THE GATE, a corbelled arch")
    hn = P + 5.5; A("north terrace", box(92, 15, 5.5, [at(0, P - .02, -35.5)], walked=True), about="the north house's terrace"); mstair(A, "north stair", 0, P, 0, 0, 5.48, -28.0, 28, about="its great stair, 28 m wide", rise=.24, run=.3); L += puuc(A, "north house", 0, -36.2, 0, 81.5, 10.0, hn, 11, 3.2, 3.6, 1.9, (0, 2, 5, 8, 10), crest=1, about="THE NORTH HOUSE, the oldest and highest, masks stacked up past its roof")
    for s, nm, D_, hh, ab in ((1, "east house", 10.5, 1.5, "THE EAST HOUSE, its lattice broken by trapezes of two-headed snakes"), (-1, "west house", 10.5, 2.4, "THE WEST HOUSE, two feathered snakes winding along its whole front")):
        A(f"{nm} terrace", box(16, 52, hh, [at(s * 38.5, P - .02, 1)], walked=True)); mstair(A, f"{nm} stair", s * 38.5, P, 1, -s * Q, hh - .02, 8, 22, rise=.22, run=.32, steep=False, alfarda=0); L += puuc(A, nm, s * 39.5, 1, -s * Q, 48.0 if s > 0 else 50.0, D_, P + hh, 5 if s > 0 else 7, 3.0, 3.2, 1.9, (2,) if s > 0 else (1, 3, 5), pitch=9.4 if s > 0 else 7.0, about=ab)
    tr = Mesh(); [tr.box(0, .08, .6 + .36 * j, .16, .3 * j, .3 * j + .16) for j in range(7)]; A("snake trapezes", tr.part(at=[at(39.5 - 5.25 - .16, P + 1.5 + 3.5, 1 + u, -Q) for u in (-18, -11.5, -5, 5, 11.5, 18)]))
    sn = Mesh(); seg = 90
    for ph in (0, PI): P_ = [(-23.5 + 47 * i / seg, 1.15 + .75 * math.sin(2 * PI * i / 15 + ph)) for i in range(seg + 1)]; sn.rings([[(u, v + a, z) for a, z in ((-.13, 0), (.13, 0), (.1, .26 if ph else .2), (-.1, .26 if ph else .2))] for u, v in P_])
    A("feathered snakes", sn.part(at=[at(-39.5 + 5.25 + .14, P + 2.4 + 3.45, 1, Q)])); A("court stone", Mesh().lathe([(.55, P - .02), (.45, P + 1.6), (.3, P + 2.3), (.02, P + 2.5)], 12, 0, 2).part(), about="a round stone in the court's middle")
    nunnery_court(S, P, hs, hn)
    finish(S, A, "THE NUNNERY QUADRANGLE, Uxmal, Yucatan, Mexico (about 900-907, King Chan Chak K'ak'nal Ahaw); the Spanish thought of a convent's cells. Four houses on four levels round a court, heaven to the north, all joined by a hair's turn out of the square: its friezes are the richest the Maya made. +z the south, the gate. MEASURED (OpenStreetMap): 97 by 87 m. WELL KNOWN: the doors (11 north, 5 east, 7 west, 8 south). ESTIMATED: heights, terraces. CHANGED: squared.", L, [{"parts": ["feathered snakes", "snake trapezes"], "pattern": "stone/ashlar fine", "palette": WARM}], era="907", region="Mexico (Uxmal, Yucatán)")


def nunnery_court(S, P, hs, hn):
    """the figures on the friezes, the throne and the stone of the court, its grass, the small temples at the north stair's foot, scrub and trees round it"""
    dry, lime, old = ("materials/meadow", ["#7f8a4c", "#6f7a41", "#929a5c", "#5d6835"]), ("stone/ashlar", WARM), ("stone/rubble", ["#b0966c", "#9f855c", "#c0a67c", "#836b47"]); S.put("ground", box(140, 130, .4, [at(0, -.4, 4)], walked=True), ("materials/meadow", "meadow")); S.sheet("court grass", [(-28, -24, 28, -1.2), (-28, 5.2, 28, 26), (-28, -1.2, -3, 5.2), (3, -1.2, 28, 5.2)], dry, .07, P, "the court's grass")
    S.put("frieze lords", lord(2.0).part(at=[at(-39.5 + 5.25 + .32, P + 2.4 + 3.5, 1 + u, Q) for u in (-14, 0, 14)] + [at(u, hn + 3.75, -36.2 + 5.1) for u in (-22.2, -7.4, 7.4, 22.2)]), lime, "lords under crowns of feathers, one in the jaws of each snake: on the north house captives stood among them"); O = Mesh().box(0, .12, .66, .24, 0, .75).box(0, .26, .3, .1, .12, .5); [O.lathe([(.01, .5), (.15, .52), (.15, .6), (.01, .62)], 10, s * .17, .3).box(s * .27, .12, .16, .22, .7, .95) for s in (-1, 1)]; S.put("owls", O.part(at=[at(39.5 - 5.25 - .3, P + 1.5 + 5.25, 1 + u, -Q) for u in (-18, -11.5, -5, 5, 11.5, 18)]), lime, "the heads of owls, birds of the underworld, over the snakes")
    S.put("jaguar stand", Mesh().box(0, 12, 3.6, 3.6, P - .02, P + .6).part(), old); J = Mesh().box(0, 0, 1.7, .55, .45, .95); [J.box(s * .95, 0, .5, .6, .6, 1.2).box(s * .65, .15, .17, .17, 0, .5).box(s * .65, -.15, .17, .17, 0, .5) for s in (-1, 1)]; S.put("jaguar throne", J.part(at=[at(0, P + .58, 12)]), lime, "a throne of two jaguars")
    for s, nm in ((-1, "temple of Venus"), (1, "small temple")): S.put(nm, Mesh().box(s * 24, -25.4, 15, 3.2, P - .02, P + .8).box(s * 24, -26.4, 15, .8, P + .78, P + 4.4).box(s * 24, -24.9, 15.2, 4.0, P + 4.38, P + 5.1).box(s * (24 - 7.1), -24.9, .8, 2.3, P + .78, P + 4.4).box(s * (24 + 7.1), -24.9, .8, 2.3, P + .78, P + 4.4).part(walked=True), lime, "THE TEMPLE OF VENUS, a porch of four pillars at the foot of the north stair" if s < 0 else None); S.put(nm + " pillars", box(.75, .75, 3.62, [at(s * 24 + u, P + .78, -23.5) for u in (-3.9, -1.3, 1.3, 3.9)]), lime); S.put(nm + " steps", Mesh().box(s * 24, -23.4, 6, .9, P - .01, P + .4).part(walked=True), old)
    S.put("fallen stones", rocks([(-46 + 7.1 * i, 0, 50 + 2.4 * (i * 5 % 4), .35 + .1 * (i % 4)) for i in range(14) if abs(-46 + 7.1 * i) > 14], 5).part(), lime, "cut stones laid out in the grass"); scrub(S, "scrub", [(s * (54 + 3 * (i % 3)), -46 + 9 * i) for s in (-1, 1) for i in range(12)] + [(-46 + 8.5 * i, -52 - 2 * (i % 2)) for i in range(12)]); S.grow("ramon trees", "laurel", [(s * 62, z) for s in (-1, 1) for z in (-44, -22, 0, 22, 44)] + [(s * x, 60) for s in (-1, 1) for x in (26, 44)], 8, "the low forest of Yucatan"); S.grow("flame trees", "delonix", [(-20, P, 20), (21, P, -14)], 6, "flame trees in the court"); S.sheet("way", [(-3.5, 46, 3.5, 68)], ("stone/sand", "limestone"), .05)


def scrub(S, nm, pts, y=0): S.grow(nm, None, [(x, y, z) for x, z in pts], 1.4, kind="bush")


def lord(h):
    """a ruler of the Maya in relief, seated, `h` tall, a fan of feathers about his head"""
    t = lambda P, d: ([(x * h, y * h) for x, y in P], d * h); out = []
    for i in range(13): a = math.radians(-82 + 164 * i / 12); u, v = math.sin(a), math.cos(a); out.append(t([(.1 * u - .035 * v, .66 + .1 * v + .035 * u), (.1 * u + .035 * v, .66 + .1 * v - .035 * u), (.48 * u + .05 * v, .66 + .48 * v - .05 * u), (.48 * u - .05 * v, .66 + .48 * v + .05 * u)], .05 + .02 * (i % 2)))
    out += [t(P, d) for P, d in (([(-.3, 0), (.3, 0), (.32, .12), (-.32, .12)], .2), ([(-.3, .1), (-.06, .1), (-.06, .22), (-.24, .22)], .28), ([(.06, .1), (.3, .1), (.24, .22), (.06, .22)], .28), ([(-.13, .2), (.13, .2), (.16, .5), (-.16, .5)], .18), ([(-.2, .42), (.2, .42), (.16, .52), (-.16, .52)], .23), ([(-.26, .24), (-.19, .24), (-.14, .46), (-.22, .46)], .24), ([(.19, .24), (.26, .24), (.22, .46), (.14, .46)], .24), ([(-.08, .5), (.08, .5), (.09, .62), (.06, .7), (-.06, .7), (-.09, .62)], .22), ([(-.13, .68), (.13, .68), (.1, .8), (-.1, .8)], .26))]; return relief(*out)


def governor():
    S = Grounds("uxmal-governor", "Governor's Palace, Uxmal"); A = S.D.add; h1, h2 = 6.0, 4.6; talud_bodies(A, "great platform", 0, 0, 8, 0, 152, 112, [(h1, 1.6, 0)], about="the great platform, half a million tons of fill"); mstair(A, "great stair", 0, 0, 8, 0, h1, 56 - 1.6, 24, about="the stair up")
    talud_bodies(A, "upper platform", 0, h1 - .02, -12, 0, 122, 27, [(h2, 1.0, 0)]); mstair(A, "upper stair", 0, h1 - .02, -12, 0, h2 - .02, 13.5 - 1.0, 40, rise=.24, run=.3); y = h1 + h2 - .04; L = puuc(A, "middle house", 0, -12, 0, 55.0, 12.0, y, 7, 3.4, 4.0, 2.2, (0, 1, 2, 3, 4, 5, 6), about="THE GOVERNOR'S PALACE: 98 m long, 24 rooms, a frieze of twenty thousand cut stones fitted without one being alike in place")
    for s, nm in ((-1, "north wing"), (1, "south wing")): L += puuc(A, nm, s * 41.2, -12, 0, 15.6, 12.0, y, 2, 3.4, 4.0, 2.0, (0, 1))
    for s in (-1, 1): A(f"arch {1 if s < 0 else 2}", {"type": "wall", "width": 5.96, "height": 7.2, "thickness": 7.0, "glass": False, "openings": [{"at": 2.98, "width": 3.2, "sill": 0, "springing": 2.2, "head": {"profile": "pointed", "spread": 1.6}, "glass": False}], "at": [at(s * 30.45, y, -12 + 3.5)]}, about="two high arches between the houses, later walled up" if s < 0 else None)
    fr = Mesh(); [fr.box(0, .1, .5, .2, .42 * j, .42 * j + .4).box(.45, .1, .42, .2, .42 * j, .42 * j + .2) for j in range(5)]; us = [u for u in [-25.5 + 3.0 * i for i in range(18)] if min(abs(u - (i - 3) * 55 / 7) for i in range(7)) > 1.5]; A("key frets", fr.part(at=[at(u, y + 3.9, -12 + 6.14) for u in us]), about="stepped keys among the lattice"); A("king", lord(2.6).part(at=[at(0, y + 4.1, -12 + 6.4)]), about="the lord Chan Chaak on his throne, in a headdress of quetzal feathers, over the middle door")
    A("jaguar stand", box(5, 5, .8, [at(0, h1 - .02, 24)])); J = Mesh().box(0, 0, 2.6, .7, .55, 1.2); [J.box(s * 1.35, 0, .7, .75, .8, 1.6).box(s * .95, .2, .22, .22, 0, .6).box(s * .95, -.2, .22, .22, 0, .6) for s in (-1, 1)]; A("jaguar throne", J.part(at=[at(0, h1 + .76, 24)]), about="THE THRONE, a jaguar with two heads, in line with the door and with Venus' southernmost rising over a pyramid 5 km off"); L += puuc(A, "house of turtles", -58, 34, 0, 28.0, 10.0, h1, 3, 3.0, 2.4, 1.9, (), 0, about="THE HOUSE OF THE TURTLES: no masks, a row of little columns and turtles along the cornice"); tt = Mesh().lathe([(.01, 0), (.34, 0), (.3, .16), (.12, .26), (.01, .28)], 10).box(0, .38, .16, .2, .04, .18); A("turtles", tt.part(at=[at(-58 + 3.0 * (i - 4), h1 + 5.38, 34 + 5.3) for i in range(9)])); A("turtles' columns", {"type": "column", "radius": .16, "height": 1.7, "sides": 8, "at": [at(-58 + .5 * (i - 27), h1 + 3.3, 34 + 5.2) for i in range(55)]})
    governor_terraces(S, h1, y)
    finish(S, A, "THE GOVERNOR'S PALACE, Uxmal, Yucatan, Mexico (about 900-910): many hold it for the finest building of old America. It stands askew to all the others, turned to Venus. +z the south-east, the front. MEASURED (OpenStreetMap, Wikipedia): the house 98 by 12 m and 8 m high, its platform 112 by 38 m and the great one below. ESTIMATED: heights of the platforms, doors. The house of the turtles stands nearer. LEFT OUT: the great pyramid behind, a building of its own.", L, [{"parts": ["great platform 1", "upper platform 1", "great stair", "upper stair"], "surface": "wall", "pattern": "stone/rubble", "palette": ["#b5aa90", "#a3987d", "#c4b9a0", "#8a7f67"]}, {"parts": [f"{n} roof" for n in ("middle house", "north wing", "south wing", "house of turtles")], "pattern": "stone/rubble", "palette": ["#a89d84", "#968b72", "#b8ad94", "#7e745d"]}, {"parts": ["great stair", "upper stair"], "pattern": "stone/ashlar", "palette": ["#beb398", "#aea389", "#cdc3aa", "#928870"]}, {"parts": ["middle house frieze", "north wing frieze", "south wing frieze"], "surface": "wall", "pattern": "painted/lattice", "palette": ["#d8caa6", "#9a8a68", "#e6dabb", "#83744f"]}], era="910", region="Mexico (Uxmal, Yucatán)", facts={"length": {"value": 98, "src": "Wikipedia"}})


def governor_terraces(S, h1, y):
    """grass on the platforms, the leaning column and the round altars on the way from the stair to the door, the cistern, scrub and trees at the foot"""
    lime, old = ("stone/ashlar", WARM), ("stone/rubble", ["#b0966c", "#9f855c", "#c0a67c", "#836b47"]); dry = ("materials/meadow", ["#7f8a4c", "#6f7a41", "#929a5c", "#5d6835"]); S.put("ground", box(176, 150, .4, [at(0, -.4, 14)], walked=True), ("materials/meadow", "meadow"))
    S.sheet("platform grass", [(-72, 10, -14, 26), (-42, 26, -14, 60), (14, 10, 72, 60), (-13.9, 29, -4, 60), (4, 29, 13.9, 60)], dry, .07, h1, "the grass on the great platform"); S.put("leaning column", Mesh().rings([[(r * math.cos(2 * PI * k / 16) + .09 * v, v, r * math.sin(2 * PI * k / 16)) for k in range(16)] for v, r in ((-.05, .62), (1.4, .6), (2.7, .58), (3.2, .5), (3.25, .05))]).part(at=[at(0, h1, 38)]), old, "LA PICOTA, the leaning column, a great phallus of stone on a round altar"); S.put("column's altar", Mesh().lathe([(2.3, -.02), (2.3, .42), (2.1, .5), (.5, .5)], 28).part(at=[at(0, h1, 38)]), lime)
    S.put("round altars", Mesh().lathe([(1.0, -.02), (1.05, .5), (.95, .62), (.02, .64)], 24).part(at=[at(x, h1, z) for x, z in ((-8, 31), (8, 31), (-10, 46), (10, 46))]), lime, "round altars, their carving worn off"); S.put("cistern", Mesh().lathe([(4.2, -.04), (4.2, .12), (.9, .03), (.9, .35), (.6, .35), (.6, -.02)], 32).part(at=[at(-30, h1, 42)]), old, "a chultun: the paved saucer runs the rain into a cistern under it; there is no other water at Uxmal")
    S.put("fallen stones", rocks([(x, h1, z, .35 + .1 * (k % 4)) for k, (x, z) in enumerate([(-50 + 7.3 * i, 19 + 3 * (i * 5 % 4)) for i in range(15) if abs(-50 + 7.3 * i) > 12])], 3).part(), lime, "cut stones of the frieze laid out in the grass"); scrub(S, "scrub", [(s * (77.5 + 3 * (i % 3)), -46 + 9 * i) for s in (-1, 1) for i in range(12)] + [(-70 + 8.5 * i, -52 - 2 * (i % 2)) for i in range(17)])
    S.grow("ramon trees", "laurel", [(s * 83, z) for s in (-1, 1) for z in (-44, -24, -2, 20, 44, 66)] + [(s * x, 84) for s in (-1, 1) for x in (32, 52, 72)], 9, "the low forest of Yucatan"); S.grow("flame trees", "ash", [(-60, h1, 20), (50, h1, 44), (30, h1, 18)], 7); S.sheet("way", [(-5, 62, 5, 89)], ("stone/sand", "limestone"), .05)


def castillo():
    S = Grounds("xunantunich-castillo", "El Castillo, Xunantunich"); A = S.D.add; T = talud_bodies(A, "pyramid", 0, 0, 0, 0, 73, 62, [(6.5, 2.4, 3.9), (6.0, 2.2, 3.9), (6.0, 2.0, 3.6), (5.5, 1.8, 0)], about="EL CASTILLO, 40 m, layer upon layer of older temples"); y = 0
    for k, (yt, tw, td, ins) in enumerate(T): mstair(A, f"stair {k + 1}", 0, y, 0, 0, yt - y, 31 - ins, 15 - 1.6 * k, about="the stair up its north face, flight by flight" if not k else None, rise=.24, run=.225, alfarda=0); y = yt
    tw, td = T[-1][1:3]; L = []; L += puuc(A, "lower temple", 0, 0, 0, 30, 13, y, 3, 3.4, 3.4, 1.9, (), 0, two=True, about="the temple"); zt = y + 6.8 + .46; A("upper base", box(17, 9.5, 1.6, [at(0, zt, -.8)])); L += puuc(A, "upper temple", 0, -.8, 0, 14, 7.5, zt + 1.58, 3, 3.0, 2.2, 1.5, (), 0, two=False); A("roof comb", Mesh().box(0, -1.2, 9.5, 1.4, zt + 7.0, zt + 9.6).part(), about="what is left of its roof comb")
    st = Mesh(); [st.box(8 - .26 * (k + .5), -7.35, .26, 1.9, y - .02, y + 7.26 / 30 * (k + 1)) for k in range(30)]; st.box(-.9, -7.35, 1.82, 1.9, y - .02, y + 7.26); [st.box(0, 3.96 + .3 * (6 - k) - .15, 3.0, .3, zt - .02, zt + 1.58 / 7 * (k + 1)) for k in range(6)]; A("temple stairs", st.part(walked=True), about="the stair behind the temple up to its roof, and to the little temple on it"); castillo_friezes(S, T); castillo_back(S, T); A("stelae", box(1.3, .4, 2.5, [at(x, 0, 45) for x in (-8, 0, 8)])); S.put("stelae figures", lord(2.0).part(at=[at(x, .25, 45.15) for x in (-8, 0, 8)]), ("stone/rubble", ["#b5aa92", "#a89d84", "#c2b8a0", "#948970"]), "rulers carved on the stones")
    finish(S, A, "EL CASTILLO, Xunantunich, Belize (about 600-900): the town's great pyramid on a ridge over the Mopan river; the name, 'maiden of the rock', is from the ghost of a white woman with fire in her eyes that is said to climb it. +z the plaza. MEASURED (OpenStreetMap, guides): 73 by 62 m, 40 m high. ESTIMATED: the terraces, temples, the frieze's size and figures (after drawings).", L, [{"parts": [f"pyramid {i}" for i in range(1, 5)], "surface": "floor", "pattern": "materials/meadow", "palette": ["#7f8a4c", "#6f7a41", "#929a5c", "#5d6835"]}, {"parts": [f"pyramid {i}" for i in range(1, 5)], "pattern": "stone/rubble", "palette": ["#b9ae95", "#a59a80", "#c9bfa6", "#8b8069"]}, {"parts": ["roof comb", "stelae", "lower temple roof", "upper temple roof", "west house roof", "east house roof"], "pattern": "stone/rubble", "palette": ["#a89d84", "#968b72", "#b8ad94", "#7e745d"]}], era="900", region="Belize (Xunantunich)", facts={"height": {"value": 40, "src": "guides"}})


def castillo_friezes(S, T):
    """the two friezes of stucco on the upper body, east and west: a band of sky signs, gods seated in it between masks, a skirting of knots"""
    st = ("stone/plaster", ["#e2d8c2", "#d0c5ab", "#efe6d3", "#b9ae94"]); e, y = 36.5 - T[2][3] - 2.4, T[2][0]                                        # (against the foot of the topmost body, 3.6 m in from the terrace's edge)
    for s, nm in ((1, "east"), (-1, "west")):
        f = lambda u, v, out: at(s * (e + out), y + v, -s * u, s * Q); S.put(f"{nm} frieze wall", box(24, 2.0, 3.9, [f(0, -.02, -1.9)]), ("stone/rubble", LIME)); S.put(f"{nm} frieze bands", Mesh().box(0, .1, 24.4, .5, 3.1, 3.75).box(0, .1, 24.4, .5, 0, .45).part(at=[f(0, 0, -.9)]), st); S.put(f"{nm} sky signs", Mesh().box(0, 0, .9, .12, 0, .44).box(-.2, .1, .22, .1, .1, .34).box(.2, .1, .22, .1, .1, .34).part(at=[f(-11.2 + 1.4 * k, 3.2, -.56) for k in range(17)]), ("stone/plaster", ["#b5563f", "#a24835", "#c76a52", "#8a3b2a"]))
        S.put(f"{nm} frieze gods", lord(2.5).part(at=[f(u, .46, -.9) for u in (-8, 0, 8)]), st, "THE EAST FRIEZE of stucco: the gods who hold up the sky, the sun and the moon between them (a cast of fibreglass over the real one)" if s > 0 else None); S.put(f"{nm} frieze masks", mask(2.6, 2.4).part(at=[f(u, .55, -1.0) for u in (-4, 4)]), st)


def castillo_back(S, T):
    """the forest that has kept the back of the pyramid; the lower platform before it with its two long houses; the plaza"""
    P = [(0, 0)]
    for yt, tw, td, ins in T[:3]: P += [(ins, yt)]
    def rise(d): return next((a[1] + (b[1] - a[1]) * (d - a[0]) / max(1e-6, b[0] - a[0]) for a, b in zip(P, P[1:]) if d <= b[0]), P[-1][1])
    def f(x, z): d = min(36.5 - abs(x), z + 31); n = math.sin(x * .41 + z * .3) + .5 * math.sin(x * .93 - z * .7); g = min(1, max(0, (-7 - z) / 6)) * min(1, max(0, (34 - abs(x)) / 3) + max(0, (-18 - z) / 9)); return rise(max(0, d)) + (1.9 + .35 * n) * g - 1.0 if d > 0 else max(-.1, .9 + d * .35 + .2 * n)
    X = [x for x in range(-40, 41, 2)]; Z = [-37 + 1.5 * k for k in range(21)]; S.put("overgrown back", heightfield(X, Z, f, holes=lambda x, z: f(x, z) > T[2][0] + .5 or min(36.5 - abs(x), z + 31) > T[2][3] + .5), ("materials/meadow", ["#5f7a3a", "#4f6a30", "#6f8a48", "#7d7a48"]), "its back, never cleared: earth, roots and trees over the terraces")
    tr = [(x, f(x, z) - .2, z) for x, z in ((-30, -24), (-21, -27), (-12, -24), (-3, -28), (7, -25), (16, -27), (26, -24), (32, -14), (-33, -13), (-24, -17), (22, -18))]; S.grow("trees on the back", "laurel", tr, 8); lime = ("stone/ashlar", LIME); rub = ("stone/rubble", ["#b9ae95", "#a59a80", "#c9bfa6", "#8b8069"]); grass = ("materials/meadow", ["#7f8a4c", "#6f7a41", "#929a5c", "#5d6835"])
    for s, nm in ((-1, "west house"), (1, "east house")):
        x = s * 25; S.block(nm + " base", x - 9.5, 36, x + 9.5, 46, 0, 1.0, rub, grass, "the low houses at the foot of the stair, one on either side" if s < 0 else None); puuc(S.D.add, nm, x, 40.4, 0, 16, 6.0, 1.0, 3, 2.4, 1.2, 1.5, (), 0, two=False); stair(S.D.add, nm + " steps", x, 41, (0, 1), 5, 6, 1.0)
    S.put("ground", box(120, 116, .4, [at(0, -.4, 14)], walked=True), ("materials/meadow", "meadow")); S.lawn("plaza", [(-50, 50, 50, 70)], about="the plaza's lawn"); S.put("stelae shelter posts", Mesh().lathe([(.12, 0), (.12, 3.4)], 8).part(at=[at(x, 0, z) for x in (-10.5, 0, 10.5) for z in (42.6, 47.4)]), ("timber/planks", "walnut")); S.put("stelae shelter", {"type": "roof", "form": "gable", "width": 5.0, "length": 22, "pitch": 32, "overhang": .8, "at": [at(0, 3.38, 45, Q)]}, ("roofs/thatch", "thatch"), "a thatched shelter over the carved stones"); scrub(S, "scrub", [(s * (41 + 3 * (i % 3)), -34 + 7 * i) for s in (-1, 1) for i in range(11)]); S.grow("ceibas", "laurel", [(s * x, z) for s in (-1, 1) for x, z in ((52, -32), (52, -8), (52, 16), (54, 38))], 13, "ceibas and mahoganies round the plaza"); S.grow("cohune palms", "palm", [(s * x, z) for s in (-1, 1) for x, z in ((46, 26), (56, 58), (46, -40))], 9)


def caana():
    S = Grounds("caracol-caana", "Caana, Caracol"); A = S.D.add; W, D = 101.0, 92.0; T = talud_bodies(A, "base", 0, 0, 0, 0, W, D, [(9.0, 3.0, 7.3), (9.0, 2.6, 6.3), (7.0, 2.0, 0)], about="CAANA, 'sky place', the highest thing people have built in Belize: a hundred rooms and four palaces on it"); y = 0; L = []
    for k, (yt, tw, td, ins) in enumerate(T): mstair(A, f"stair {k + 1}", 0, y, 0, 0, yt - y, D / 2 - ins, 24 - 4 * k, rise=.24, run=(.29, .225, .225)[k], alfarda=1.6 if not k else 0, about="THE STAIR" if not k else None); y = yt
    for k in (0, 1):
        yt, tw, td, ins = T[k]
        for s in (-1, 1): L += puuc(A, f"tier {k + 1} rooms {1 if s < 0 else 2}", s * (26 - 3 * k), D / 2 - ins - 3.2 + .4, 0, 26, 3.6, yt, 5, 2.5, 1.0, 1.3, (), 0, two=False, about="long rows of rooms half way up" if k == 0 and s < 0 else None)
    top = y; tw, td = T[-1][1:3]; B = [("north temple", 0, -td / 2 + 15, 0, 30, 26, 11.0, 17), ("east temple", tw / 2 - 11.5, 4, -Q, 26, 21, 7.0, 13), ("west temple", -tw / 2 + 11.5, 4, Q, 26, 21, 7.0, 13)]
    for nm, x, z, yaw, w, d, h, tl in B:
        e = talud_bodies(A, nm + " base", x, top - .02, z, yaw, w, d, [(h / 2, 1.2, 1.2), (h / 2, 1.2, 0)], about="THE NORTH PYRAMID on the palace's top, 43 m over the ground" if nm[0] == "n" else None)[-1][3]; mstair(A, nm + " stair", x, top - .02, z, yaw, h, d / 2 - e, 7.0, rise=.24, run=.225, alfarda=0)
        L += puuc(A, nm, x, z, yaw, tl, 7.0, top + h - .04, 3, 2.9, 2.0 if nm[0] != "n" else 2.1, 1.5, (), 0, two=False)
        A(nm + " stair masks", mask(2.4, 2.2).part(at=[at(x + s * 6.0 * math.cos(yaw) + (d / 2 - .55) * math.sin(yaw), top + .3, z - s * 6.0 * math.sin(yaw) + (d / 2 - .55) * math.cos(yaw), yaw) for s in (-1, 1)]))
    caana_forest(S, top)
    for p in S.D.parts.values():                                                     # (one quarter turn, as the stairs write it)
        for q in p.get("at", []):
            if abs(q[3]) == 1.5708: q[3] = math.copysign(1.570796, q[3])
    finish(S, A, "CAANA, 'sky palace', Caracol, Belize (from about 650): in 562 this town beat Tikal, and for a hundred years was the greater. Lost in the forest until a man looking for mahogany found it in 1937. +z the south, the plaza. MEASURED (Wikipedia, OpenStreetMap): 43 m high, 98 by 101 m. ESTIMATED: the tiers, rooms, temples. NOT BUILT: the tombs within.", L, [{"parts": [f"base {i}" for i in (1, 2, 3)], "pattern": "stone/rubble", "palette": LIME}], era="650-900", region="Belize (Caracol)", facts={"height": {"value": 43, "src": "Wikipedia"}})


def caana_forest(S, top):
    """the court on the top with its low palaces, the plaza with its stelae and altars, the forest about it and on its back"""
    dry, lime, old = ("materials/meadow", ["#7f8a4c", "#6f7a41", "#929a5c", "#5d6835"]), ("stone/ashlar", WARM), ("stone/rubble", ["#b0966c", "#9f855c", "#c0a67c", "#836b47"]); S.put("ground", box(150, 158, .4, [at(0, -.4, 12)], walked=True), ("materials/meadow", "meadow")); S.lawn("plaza", [(-44, 52, -4, 86), (4, 52, 44, 86)], about="the plaza's lawn"); S.sheet("plaza way", [(-3.9, 52, 3.9, 91)], ("stone/sand", "limestone"), .05); S.sheet("top court grass", [(-9, -4, 9, 12)], dry, .07, top, "the court on the top, where the kings lived")
    S.put("stelae", Mesh().rings([[(x * k, y, z) for x, z in ((-.62, -.2), (.62, -.2), (.62, .2), (-.62, .2))] for k, y in ((1, -.1), (1.04, 2.1), (.8, 2.6), (.35, 2.8))]).part(at=[at(x, 0, 55) for x in (-15, -8.5, 8.5, 15)]), lime, "STELAE, a king on each in low relief, and before them round altars with the giant sign of a day"); S.put("stelae lords", lord(1.7).part(at=[at(x, .45, 55.2) for x in (-15, -8.5, 8.5, 15)]), lime); S.put("altars", Mesh().lathe([(.95, -.02), (1.0, .4), (.92, .46), (.7, .46), (.66, .4), (.02, .4)], 24).part(at=[at(x, 0, 58) for x in (-15, -8.5, 8.5, 15)]), old)
    S.put("fallen stones", rocks([(s * (20 + 5.3 * i), 0, 49.5 + 1.1 * (i * 3 % 3), .4 + .12 * (i % 4)) for s in (-1, 1) for i in range(6)], 9).part(), lime, "stones come down from the terraces"); S.grow("ceibas", "fig", [(s * x, z) for s in (-1, 1) for x, z in ((62, -52), (60, -24), (63, 4), (60, 32), (62, 62), (40, 80), (30, -58))], 16, "ceibas and mahoganies: the forest had it until 1937"); S.grow("cohune palms", "palm", [(s * x, z) for s in (-1, 1) for x, z in ((56, -38), (57, 18), (56, 48), (48, 68), (12, -60))], 9, "cohune palms")
    scrub(S, "scrub", [(s * (55 + 3 * (i % 3)), -44 + 8 * i) for s in (-1, 1) for i in range(12)] + [(-44 + 8 * i, -50.5 - 2 * (i % 2)) for i in range(12)]); S.grow("trees on the back", "laurel", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((40.5, 9.0, -16), (40.5, 9.0, 10), (31.5, 18.0, -24), (31.5, 18.0, 4))] + [(x, 9.0, -36.8) for x in (-24, -8, 10, 26)], 7, "trees on its ledges")


def sewu():
    def stupas(p):                                                                             # (the Buddhist roof: every ledge ringed with bells, a great one on the top -- two fifths of the roof)
        roof = p["t1"] * 2.19 + p["ch"]; ch = roof * .4; t1 = (roof - ch) / 2.19; tw3 = p["bw"] * .92 * .49; return {**p, "ch": r4(ch), "t1": r4(t1), "rr": r4(t1 * .62), "rk": .07, "ck": r4(ch * .31 / tw3), "cn": 12, "ratna": "bell", "crownform": "bell"}
    S = Grounds("sewu", "Sewu"); A = S.D.add; C = lambda p, pl, **k: {"type": "component", "use": "components/candi", "params": p, "at": pl, **k}; E = Q; MAIN = stupas(candi(28, 30, stairs="four", gallery=True, cella="open", tiers=3, ratnas="seven")); AP = stupas(candi(8.4, 13, stairs="one", gallery=False, cella="open", tiers=3, ratnas="three", dw=.95, dh=1.95)); SM = stupas(candi(5.2, 8.6, stairs="none", gallery=False, cella="solid", tiers=3, ratnas="corners"))
    A("inner court", box(41, 41, .8, [at(0, 0, 0)], walked=True)); [stair(A, f"court stair {i + 1}", 0, 0, d, 20.5, 5, .8) for i, d in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]; A("main temple", C(MAIN, [at(0, .8, 0, E)]), about="THE TEMPLE OF MANJUSRI, a cross of five rooms, 30 m high")
    def ring(hx, hz, nx, nz):
        P = [(-hx + 2 * hx * i / (nx - 1), s * hz, 0 if s > 0 else PI) for i in range(nx) for s in (-1, 1)] + [(s * hx, -hz + 2 * hz * i / (nz - 1), s * Q) for i in range(1, nz - 1) for s in (-1, 1)]; g = lambda u, h: math.copysign(1.0 + abs(u) * (1 - 1.0 / h), u) if abs(u) < h - .1 else u; return [(g(x, hx), g(z, hz), w) for x, z, w in P]
    R = [(25.6, 25.8, 8, 8), (39, 40.5, 12, 12), (66.6, 74, 20, 22), (74.8, 82, 22, 24)]; pts = [p for r in R for p in ring(*r)]; near = lambda p: min(abs(p[0]), abs(p[1])) < 10; FAR = {**SM, "mould": "no", "cn": 8}; A("small temples by the ways", C(SM, [at(x, 0, z, y) for x, z, y in pts if near((x, z))])); A("small temples", C(FAR, [at(x, 0, z, y) for x, z, y in pts if not near((x, z))]), about=f"THE THOUSAND TEMPLES, as the name says; really {len(pts)}, in four rings")
    ap = [(52.5, s * 12) for s in (-1, 1)] + [(-52.5, s * 12) for s in (-1, 1)] + [(s * 11, 57) for s in (-1, 1)] + [(s * 11, -57) for s in (-1, 1)]; A("flank temples", C(AP, [at(x, 0, z, (PI if z > 0 else 0) if abs(x) > 20 else (-Q if x > 0 else Q)) for x, z in ap]), about="pairs of larger temples facing each other across the ways")
    W, L = 165.0, 185.0; A("wall", {"type": "enclosure", "plan": {"rect": [W, L]}, "thickness": 1.0, "height": 1.6, "openings": [], "glass": False, "faces": {f: [o(0, 7.0, 0, 1.6)] for f in "0123"}, "at": [at(0, 0, 0)]}, about="the wall, 185 by 165 m"); gd = [(W / 2 + 5, s * 5.2, 0) for s in (-1, 1)] + [(-W / 2 - 5, s * 5.2, PI) for s in (-1, 1)] + [(s * 5.2, L / 2 + 5, -Q) for s in (-1, 1)] + [(s * 5.2, -L / 2 - 5, Q) for s in (-1, 1)]
    A("giants' plinths", box(1.9, 1.9, .9, [at(x, 0, z) for x, z, _ in gd])); A("giants", guardian(2.5).part(at=[at(x, .88, z, f + Q) for x, z, f in gd]), about="THE GUARDIANS, two at each gate, on one knee, with clubs"); sewu_ground(S, ap)
    PL = ["#8f887c", "#7f786c", "#a0998c", "#67614f"]; S.write("CANDI SEWU, Central Java, Indonesia (782-792), the 'thousand temples' of a princess who asked for them in a single night and was turned to stone for cheating; a great Buddhist mandala, older than Borobudur's finish and its neighbour Prambanan. +x the east, the main gate. "
            "MEASURED (Wikipedia): 185 by 165 m, the main temple 29 m wide and 30 m high, 240 small temples in four rings, guardians at four gates. ESTIMATED: the small temples' heights (8.6 m). CHANGED: all whole, as they were before the earthquakes. MEASURED (OpenStreetMap, ODbL): the rings' places." + SRC,
            finish_rules("main temple", MAIN, PL) + finish_rules("flank temples", AP, PL) + [{**r, "parts": r["parts"] + [f"{p} plain" for p in r["parts"] if p.split()[0] in ("body", "roof")] + (["base plain"] if "base" in r["parts"] else [])} for n in ("small temples", "small temples by the ways") for r in finish_rules(n, SM, ["#9a9386", "#8a8376", "#aba498", "#6f695d"])] + [GROUND, {"surface": "floor", "pattern": "floors/flagstones", "palette": PL}, {"pattern": "stone/ashlar", "palette": PL}], {"color": PL[0], "accent": PL[3], "pat": "ashlar"}, era="792", region="Indonesia (Central Java)", facts={"height": {"value": 30, "src": "Wikipedia"}})


def guardian(h):
    """a dvarapala, `h` tall on one knee: fat and curly-haired, round eyes, a snake about him, a club in his hand, looking along +z"""
    M = Mesh(); k = h / 2.5; e = lambda x, y, z, a, b, c, n=14: M.rings([[(k * (x + a * math.cos(v) * math.cos(2 * PI * i / n)), k * (y + b * math.sin(v)), k * (z + c * math.cos(v) * math.sin(2 * PI * i / n))) for i in range(n)][::-1] for v in [PI * (j / 7 - .5) * .98 for j in range(8)]])
    def limb(*p):
        for a, b in zip(p, p[1:]): M.rings([[tuple(k * (c + (q * math.cos(2 * PI * i / 8) * .9 if ax == 0 else q * math.sin(2 * PI * i / 8) if ax == (2 if abs(a[1] - b[1]) > abs(a[2] - b[2]) else 1) else 0)) for ax, c in enumerate(P)) for i in range(8)] for P, q in ((a[:3], a[3]), (b[:3], b[3]))])
    e(0, .95, 0, .62, .62, .5); e(0, 1.45, 0, .6, .4, .42); e(0, 2.02, .06, .34, .36, .34); [e(.3 * math.cos(a), 2.2 + .12 * math.sin(3 * a), -.02 + .3 * math.sin(a), .13, .13, .13, 8) for a in [2 * PI * i / 10 for i in range(10)]]; [e(s * .13, 2.08, .36, .08, .08, .06, 8) for s in (-1, 1)]; e(0, 1.95, .4, .07, .1, .1, 8); e(0, 1.82, .34, .16, .05, .08, 8)
    limb((-.3, .6, .1, .3), (-.42, .55, .75, .24), (-.42, .05, .72, .17)); limb((.3, .55, 0, .3), (.5, .2, .5, .22), (.45, .12, -.35, .16)); limb((-.55, 1.6, 0, .2), (-.78, 1.1, .2, .16), (-.45, .8, .72, .13)); limb((.55, 1.6, 0, .2), (.85, 1.15, .1, .16), (.72, .95, .6, .14)); limb((.72, .05, .66, .14), (.72, 1.0, .62, .1), (.72, 1.7, .58, .17)); M.box(0, 0, 1.5 * k, 1.5 * k, 0, .1 * k)
    for q in (0, 1): M.rings([[(k * (.64 * math.cos(2 * PI * i / 18)), k * (1.38 + .22 * math.cos(2 * PI * i / 18) + v), k * (.05 + (.46 + u) * math.sin(2 * PI * i / 18))) for i in range(18)] for u, v in (((0, -.06), (.06, 0), (0, .06)) if q else ((.0, .05), (-.02, 0), (0, -.05)))])
    return M


def sewu_ground(S, ap):
    """grass and gravel ways from the four gates, the Buddhas of the niches in their rows, palms and a few great trees by the wall"""
    PL = ["#8f887c", "#7f786c", "#a0998c", "#67614f"]; S.put("ground", box(196, 214, .4, [at(0, -.4, 0)], walked=True), ("materials/meadow", ["#6a7f42", "#5c7138", "#7b8f50", "#4d602e"])); S.sheet("ways", [(-3, 23, 3, 106), (-3, -106, 3, -23), (23, -3, 97, 3), (-97, -3, -23, 3), (-35, 31, -3.1, 35), (3.1, 31, 35, 35), (-35, -35, -3.1, -31), (3.1, -35, 35, -31), (-35, -30.9, -31, 30.9), (31, -30.9, 35, 30.9)], ("stone/pebbles", ["#8f8778", "#7f7768", "#a19988", "#6b6455"]), .05, about="gravel ways from the four gates")
    pts = [(s * (5 + 2.4 * i), .8, t * 19.6, 0 if t > 0 else PI) for s in (-1, 1) for t in (-1, 1) for i in range(5)] + [(t * 19.6, .8, s * (5 + 2.4 * i), t * Q) for s in (-1, 1) for t in (-1, 1) for i in range(5)]
    S.D.add("Buddhas", {"type": "component", "use": "components/seated-buddha", "params": {"S": .5}, "at": [at(*p) for p in pts]}, about="Buddhas from the niches of the small temples, set round the middle court"); S.rules.append({"parts": ["Buddhas", "giants"], "pattern": "stone/granite", "palette": ["#857e71", "#756e62", "#989184", "#5e584c"]})
    S.grow("trees", "laurel", [(s * x, z) for s in (-1, 1) for x, z in ((92, -98), (92, -50), (92, 50), (92, 98), (46, 101), (46, -101))], 12, "great trees along the wall"); S.grow("palms", "palm", [(s * x, z) for s in (-1, 1) for x, z in ((92, 24), (92, -24), (22, 101), (22, -101), (70, 101))], 11); S.grow("frangipani", "magnolia", [(s * 47, t * 48) for s in (-1, 1) for t in (-1, 1)], 5)


ALL = {"uxmal-nunnery": nunnery, "uxmal-governor": governor, "xunantunich-castillo": castillo, "caracol-caana": caana, "sewu": sewu}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
