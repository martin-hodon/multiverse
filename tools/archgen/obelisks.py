# EGYPT'S OBELISKS where they stand today (2026-12-26), each with its own base, fountain, lions or sphinxes and nothing else round it:
#   lateran-obelisk, vatican-obelisk, flaminio-obelisk, montecitorio-obelisk, pantheon-obelisk (Rome), luxor-obelisk (Place de la Concorde, Paris),
#   cleopatras-needle-london, cleopatras-needle-new-york, obelisk-of-theodosius (Istanbul)
#     python3 tools/archgen/obelisks.py [name...]
# MEASURED (Wikipedia; shaft, and the whole with its base): Lateran 32.18 m, 45.7; Vatican 25.5, 41; Flaminio 24, 36.5; Montecitorio 21.79, 33.97; Pantheon 6.34, 14.52; Paris 23 (22.83); the Needles 21 m each;
# Theodosius 18.54 (19.6), 25.6. ESTIMATED: the shafts' widths (a tenth of their height at the foot, by the best known: 2.7-3 m Lateran and Vatican, 2.4 the others), each base's divisions.
# THE SIGNS are drawn one by one (sun, reed, water, falcon, ankh, eye...) in the columns each shaft has, not copied: they do not read. NOT BUILT: the squares and streets round them.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box
from meshkit import Mesh
from passage_tombs import Skin
from ravenna import rails
from egypt import sphinx_lofts, place

Q = math.pi / 2; G = .12
arc = lambda cx, cy, r, a0=0, a1=2 * math.pi, n=12, k=1.0: [(cx + r * k * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n if abs(a1 - a0) > 6 else n + 1)]
bar = lambda x0, y0, x1, y1, t=.05: (lambda l: [(x0 - (y1 - y0) / l * t, y0 + (x1 - x0) / l * t), (x0 + (y1 - y0) / l * t, y0 - (x1 - x0) / l * t), (x1 + (y1 - y0) / l * t, y1 - (x1 - x0) / l * t), (x1 - (y1 - y0) / l * t, y1 + (x1 - x0) / l * t)])(math.hypot(x1 - x0, y1 - y0))
# a sign: its height (in column widths) and its convex pieces, x -.5 .. .5
SIGNS = [
    (.62, [arc(0, .3, .27)]), (.3, [bar(-.42 + .14 * i, .08 + .14 * (i % 2), -.28 + .14 * i, .08 + .14 * ((i + 1) % 2), .035) for i in range(6)]), (.95, [[(-.06, 0), (.06, 0), (.16, .5), (.1, .88), (-.02, .92), (-.12, .5)]]),
    (.95, [bar(0, 0, 0, .5, .055), bar(-.25, .48, .25, .48, .05), *[bar(*a, *b, .04) for a, b in zip(arc(0, .7, .19, -Q, 1.5 * math.pi, 10, .75), arc(0, .7, .19, -Q, 1.5 * math.pi, 10, .75)[1:])]]),
    (1.0, [[(-.3, .1), (.05, .22), (.25, .62), (.1, .85), (-.1, .7)], arc(.08, .84, .13), [(.18, .88), (.33, .78), (.18, .78)], bar(-.05, 0, .0, .25, .03), bar(-.12, .02, .2, .02, .03), [(-.3, .1), (-.42, -.02), (-.2, .15)]]),
    (.42, [[(-.4, .2), (-.1, .34), (.2, .32), (.42, .2), (.1, .1), (-.15, .1)], bar(-.05, .1, -.12, .0, .03)]), (.32, [arc(0, .28, .4, math.pi, 2 * math.pi, 10)[:11]]), (.55, [bar(-.34, .03, .34, .03, .04), bar(-.34, .03, -.34, .5, .04), bar(.34, .03, .34, .5, .04), bar(-.34, .5, .1, .5, .04)]),
    (.5, [arc(0, .24, .2, k=.85), arc(0, .44, .1), *[bar(s * .12, .2 + d, s * .34, .14 + 1.6 * d, .025) for s in (-1, 1) for d in (0, .1)]]), (.36, [bar(-.42, .12, -.1, .1, .05), bar(-.1, .1, .15, .22, .05), bar(.15, .22, .4, .1, .045), bar(-.42, .12, -.46, .28, .05)]), (.85, [bar(0, 0, 0, .6, .04), [(-.2, .55), (.2, .55), (.26, .8), (0, .72), (-.26, .8)]])]


def shaft(A, y, h, w0, w1=None, cols=1, seed=1, cap=None, name="shaft", about=None, crop=0.0, plain=False, turn=0.0):
    """an obelisk's shaft on y, h high with its pyramidion, w0 wide at the foot; its signs in `cols` columns a face"""
    w1 = w1 or w0 * .68; hp = w1 * 1.35; hs = h - hp; W = lambda v: w0 + (w1 - w0) * v / hs; M = Mesh()
    M.rings([[(sx * w / 2, v, sz * w / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, w in ((0, w0), (hs, w1), (h, .02))]); A(name, M.part(at=[at(0, y, 0, turn)]), about=about)
    if plain: return
    R = random.Random(seed); K = Skin()
    for f in range(4):
        c, s = math.cos(f * Q), math.sin(f * Q); put = lambda u, v: (lambda d: (u * c + d * s, v, -u * s + d * c))(W(v) / 2 + .012)
        flat = lambda P: K.poly(*[put(u, v) for u, v in (P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1])])
        cw = .56 / cols * W(hs * .5) * (1.25 if cols == 1 else 1.3)
        for k in range(cols):
            u0 = (k - (cols - 1) / 2) * cw * 1.12; v = hs - .35 * w0
            for e in (-1, 1): flat(bar(u0 + e * cw * .54, crop + .3, u0 + e * cw * .54 * .8, hs - .2 * w0, .018 * w0 ** .5))
            while v > crop + .6 + cw:
                g = R.choice(SIGNS); sc = cw * .82 * (W(v) / W(hs * .5)) ** .5; v -= g[0] * sc
                for P in g[1]: flat([(u0 + x * sc, v + yy * sc) for x, yy in P])
                v -= .16 * sc
    A(name + " signs", K.part(at=[at(0, y, 0, turn)]), about="the signs, cut in deep, a column or three to a face")


def steps(A, r, n, h=.22, out=.42, y=G, sides=4):
    """n square steps, the lowest half width r"""
    for k in range(n): A(f"step {k + 1}", box(2 * (r - out * k), 2 * (r - out * k), h, [at(0, y + h * k, 0)], walked=True) if sides == 4 else {"type": "column", "radius": r4(r - out * k), "height": h, "sides": sides, "at": [at(0, y + h * k, 0)], "walked": True})
    return y + n * h
def pedestal(A, y, w, h, name="pedestal", about=None, bh=.12, ch=.12):
    """a pedestal: a moulded foot, the die, a cornice"""
    M = Mesh(); sq = lambda v, q: [(-q, v, -q), (q, v, -q), (q, v, q), (-q, v, q)]; a = w / 2
    M.rings([sq(y, a * 1.18), sq(y + h * bh * .5, a * 1.18), sq(y + h * bh * .8, a * 1.06), sq(y + h * bh, a), sq(y + h * (1 - ch), a), sq(y + h * (1 - ch * .6), a * 1.08), sq(y + h * (1 - ch * .5), a * 1.2), sq(y + h * (1 - ch * .1), a * 1.2), sq(y + h, a * 1.1)]); A(name, M.part(), about=about); return y + h
def sunk(A, y, w, h, name="pedestal panels", e=.06):
    A(name, box(w * .74, .05, h, [at((w / 2 + .005) * math.sin(k * Q), y, (w / 2 + .005) * math.cos(k * Q), k * Q) for k in range(4)]))
def cross(A, y, h, mounts=False, w=.9):
    """the pope's crown on the tip: hills and star, and a cross (bronze)"""
    M = Mesh(); M.lathe([(w * .55, 0), (w * .5, h * .06), (w * .2, h * .12)], 10)
    for x, r, v in ((0, w * .32, h * .2), (-w * .3, w * .22, h * .13), (w * .3, w * .22, h * .13)): M.lathe([(.01, v - r), (r * .75, v - r * .7), (r, v), (r * .7, v + r * .7), (.01, v + r)], 10, x)
    pts = [((w * .42 if i % 2 == 0 else w * .17) * math.sin(i * math.pi / 8), h * .47 + (w * .42 if i % 2 == 0 else w * .17) * math.cos(i * math.pi / 8)) for i in range(16)]
    for i in range(16): a, b = pts[i], pts[(i + 1) % 16]; M.rings([[(0, h * .47, z), (a[0], a[1], z), (b[0], b[1], z)] for z in (-.05, .05)])
    t = h * .022
    for x0, x1, v0, v1 in ((-t, t, h * .25, h), (-h * .16, h * .16, h * .76, h * .76 + 2 * t)): M.rings([[(x, v, z) for x, z in ((x0, -t), (x1, -t), (x1, t), (x0, t))] for v in (v0, v1)])
    A("cross", M.part(at=[at(0, y - .15, 0)]), about="a pope's hills, his star and the cross on the tip")
def basin(A, x, z, r, h, y=G, name="basin", about=None):
    A(name, {"type": "ring", "rInner": r4(r - .35), "rOuter": r, "height": h, "y": r4(y), "solid": True, "count": 24, "at": list(range(24))} if (x, z) == (0, 0) else {"type": "mesh", **{k: v for k, v in (lambda M: (M.rings([[((r + e) * math.cos(2 * math.pi * i / 24), v, (r + e) * math.sin(2 * math.pi * i / 24)) for i in range(24)] for e, v in ((-.35, .05), (-.35, h), (0, h), (.06, h - .12), (-.05, 0))], caps=False), M)[1])(Mesh()).part().items() if k != "type"}, "at": [at(a, y, b) for a in ((x, -x) if x else (0,)) for b in ((z, -z) if z else (0,))]}, about=about)
def stage(S, r, about="the paving round it"): S.D.add("paving", {"type": "column", "radius": r, "height": G, "sides": 48, "at": [at(0, 0, 0)], "walked": True}, about=about)


RED = {"pattern": "stone/granite", "palette": ["#b0705a", "#9a5f4b", "#c38a72", "#6e4437"], "scale": .8, "moss": False}; SIGN = {"color": "#75463a", "accent": "#683c31", "pat": "plaster"}
MARB = {"pattern": "stone/marble", "palette": ["#e4dfd3", "#d5cfc1", "#efebe1", "#b3ab9b"]}; TRAV = {"pattern": "stone/travertine", "palette": "travertine"}; BRZ = {"color": "#66553a", "accent": "#4f4a38", "pat": "plaster"}; GOLD = {"pattern": "materials/metal", "palette": "gold"}; WATER = {"color": "#5e96a6", "accent": "#4f8495", "pat": "plaster"}
PAVE = {"parts": ["paving"], "pattern": "floors/sampietrini", "palette": ["#6d6a66", "#5f5c58", "#7b7874", "#45423f"]}


def finish(S, about, rules, era, region, h, whole):
    for r in rules: r["parts"] = [p for p in r["parts"] if p in S.D.parts] if "parts" in r else None
    rules = [r for r in rules if r.get("parts")]
    S.write(about + " The signs are drawn, not copied. (tools/archgen/obelisks.py)", [PAVE, {"parts": [p for p in ("shaft signs",) if p in S.D.parts], **SIGN}, {"parts": ["shaft"], **RED}, *rules, TRAV] if "shaft signs" in S.D.parts else [PAVE, {"parts": ["shaft"], **RED}, *rules, TRAV],
            {"color": "#b0705a", "accent": "#8a5644", "pat": "granite"}, era=era, region=region, facts={"shaft": {"value": h, "src": "Wikipedia"}, "height": {"value": whole, "src": "Wikipedia"}})


def lateran():
    S = Site("lateran-obelisk", "Lateran Obelisk"); A = S.D.add; stage(S, 13); y = steps(A, 6.2, 4)
    y = pedestal(A, y, 5.6, 2.9, about="Fontana's pedestal of 1588"); y = pedestal(A, y, 4.3, 5.2, "upper pedestal"); sunk(A, y - 4.0, 4.3, 2.7); y = pedestal(A, y, 3.4, 1.1, "socle")
    shaft(A, y, 32.18, 2.95, 1.9, 3, 1, about="THE LATERAN OBELISK, the tallest that stands and the greatest of all: set up by Thutmose III and IV at Karnak, brought to the Circus Maximus in 357, found in three pieces in 1587"); cross(A, y + 32.1, 45.7 - y - 32.0, w=1.3)
    A("fountain bowl", box(4.0, 1.5, .8, [at(0, G, 6.9)])); A("water", box(3.6, 1.1, .03, [at(0, G + .78, 6.9)]))
    finish(S, "THE LATERAN OBELISK, Rome (Karnak, 15th century BC; here since 1588), of red granite. MEASURED (Wikipedia): 32.18 m, 45.7 with its base, some 300 tonnes; it was once 4 m longer. ESTIMATED: the pedestals' divisions. NOT BUILT: the square, the basilica.", [{"parts": ["cross"], **BRZ}, {"parts": ["water"], **WATER}, {"parts": ["pedestal panels"], **MARB}], "-1400", "Italy", 32.18, 45.7)
def vatican():
    S = Site("vatican-obelisk", "Vatican Obelisk"); A = S.D.add; stage(S, 19, "the square's stones: a compass rose of the winds, a white line for the shadow at noon"); y = steps(A, 5.4, 3); y = pedestal(A, y, 4.9, 2.2); y = pedestal(A, y, 3.9, 5.0, "upper pedestal", "Fontana's pedestal of 1586, the lion of Judah's words on it"); sunk(A, y - 3.9, 3.9, 2.6); yl = y
    S.D.comp("lions", "components/couchant-lion", {"S": .62, "plinthH": .05}, [at(s * 1.15, y, t * 1.15, math.atan2(s, t)) for s in (-1, 1) for t in (-1, 1)], about="four bronze lions carry it")
    A("lion blocks", box(.55, .55, .72, [at(s * 1.0, y, t * 1.0) for s in (-1, 1) for t in (-1, 1)])); y += .7
    shaft(A, y, 25.5, 2.7, 1.8, plain=True, about="THE VATICAN OBELISK, the only one without a sign on it, and the only one in Rome that never fell: Caligula's, from Alexandria; 900 men and 140 horses moved it here in 1586"); cross(A, y + 25.4, 41 - y - 25.3, w=1.3)
    A("bollards", {"type": "column", "radius": .28, "height": 1.15, "sides": 10, "taper": .8, "at": [at(8.2 * math.sin(k * math.pi / 8), G, 8.2 * math.cos(k * math.pi / 8)) for k in range(16)]}); A("chains", rails([[8.2 * math.sin(k * math.pi / 8), G + .85, 8.2 * math.cos(k * math.pi / 8), 8.2 * math.sin((k + 1) * math.pi / 8), G + .85, 8.2 * math.cos((k + 1) * math.pi / 8)] for k in range(16)], .025))
    A("wind stones", {"type": "column", "radius": .7, "height": .02, "sides": 20, "at": [at(13.5 * math.sin(k * math.pi / 8), G, 13.5 * math.cos(k * math.pi / 8)) for k in range(16)]}, about="the winds, carved on ovals of white marble"); A("meridian", box(.25, 9.0, .015, [at(0, G, -13.5)]), about="the line on which its shadow tells noon, since 1817")
    finish(S, "THE VATICAN OBELISK in St Peter's Square (Egypt; Rome AD 37; here since 1586), red granite without a sign. MEASURED (Wikipedia): 25.5 m, 41 to the tip of its cross. ESTIMATED: the pedestal's divisions. NOT BUILT here: the square and its colonnades (st-peters has them).", [{"parts": ["cross", "chains", *[p for p in S.D.parts if p.startswith("lions")]], **BRZ}, {"parts": ["lion blocks"], **BRZ}, {"parts": ["wind stones", "meridian", "pedestal panels"], **MARB}, {"parts": ["bollards"], "pattern": "stone/granite", "palette": ["#8f8c88", "#7d7a76", "#a19e9a", "#5c5955"]}], "-1200", "Italy", 25.5, 41)
def flaminio():
    S = Site("flaminio-obelisk", "Flaminio Obelisk"); A = S.D.add; stage(S, 18); y = steps(A, 6.6, 5, .24, .5); y = pedestal(A, y, 4.9, 3.0); y = pedestal(A, y, 3.4, 5.0, "upper pedestal", "Sixtus V's pedestal of 1589; Augustus's own words to the Sun on the block over it"); sunk(A, y - 3.9, 3.4, 2.6); y = pedestal(A, y, 2.9, .9, "socle")
    shaft(A, y, 24.0, 2.4, 1.6, 3, 7, about="THE FLAMINIO OBELISK of Seti I and Ramesses II from Heliopolis, the first that Augustus brought to Rome, in 10 BC"); cross(A, y + 23.9, 36.5 - y - 23.8, w=1.1); d = 8.6
    M = Mesh(); M.rings([[(q * x, v, q * z) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, q in ((0, 1.7), (.4, 1.7), (.4, 1.35), (.8, 1.35), (.8, 1.0), (1.2, 1.0))]); c4 = [at(s * d, G, t * d) for s in (-1, 1) for t in (-1, 1)]; A("lion bases", M.part(at=c4), about="Valadier's four stepped bases of 1823")
    S.D.comp("lions", "components/couchant-lion", {"S": 1.0, "plinthH": .08}, [at(s * d, G + 1.2, t * d, math.atan2(s, t)) for s in (-1, 1) for t in (-1, 1)], about="LIONS in the Egyptian manner, water fanning from their mouths")
    o = 2.6 / math.sqrt(2) + 1.6; B = Mesh(); B.rings([[((2.3 + e) * math.cos(2 * math.pi * i / 24), v, (2.3 + e) * math.sin(2 * math.pi * i / 24)) for i in range(24)] for e, v in ((-.3, .06), (-.3, .55), (.05, .55), (0, .1), (-.1, 0))], caps=False); pb = [at(s * (d + o * .75), G, t * (d + o * .75)) for s in (-1, 1) for t in (-1, 1)]
    A("basins", B.part(at=pb), about="four round basins"); A("water", {"type": "column", "radius": 2.02, "height": .38, "sides": 24, "at": pb})
    finish(S, "THE FLAMINIO OBELISK in the Piazza del Popolo, Rome (Heliopolis, c. 1280 BC; the Circus Maximus 10 BC; here since 1589). MEASURED (Wikipedia): 24 m, 36.5 with base and cross; Valadier's four round basins and lions of 1823. ESTIMATED: the base's divisions. NOT BUILT: the square, its churches.", [{"parts": ["cross"], **BRZ}, {"parts": ["water"], **WATER}, {"parts": ["pedestal panels", "basins", "lion bases", *[p for p in S.D.parts if p.startswith("lions")]], **MARB}], "-1280", "Italy", 24, 36.5)
def montecitorio():
    S = Site("montecitorio-obelisk", "Obelisk of Montecitorio"); A = S.D.add; stage(S, 16, "the square, a line of brass across it to the palace: where the shadow falls at noon"); y = steps(A, 5.0, 3); y = pedestal(A, y, 4.2, 2.6); y = pedestal(A, y, 3.1, 5.2, "upper pedestal", "its pedestal of red granite, Augustus's words to the Sun still on it"); sunk(A, y - 4.1, 3.1, 2.8)
    shaft(A, y, 21.79, 2.4, 1.55, 1, 11, about="THE SOLARIUM'S OBELISK, Psamtik II's, from Heliopolis: from 10 BC the pointer of Augustus's great sundial on the Campus Martius"); yt = y + 21.7; r = .62; A("globe", {"type": "loft", "axis": "y", "sides": 20, "smooth": 2, "sections": [{"s": r4(r + r * math.sin(t)), "u": 0, "v": 0, "a": r4(max(.02, r * math.cos(t))), "b": r4(max(.02, r * math.cos(t))), "n": 2} for t in [-Q + math.pi * i / 10 for i in range(11)]], "at": [at(0, yt - .1, 0)]}, about="the bronze globe, a slit in it for a ray of the noon sun"); A("globe rod", {"type": "column", "radius": .06, "height": r4(33.97 - yt - 1.1), "sides": 8, "taper": .4, "at": [at(0, yt + 1.1, 0)]})
    A("meridian", box(.3, 10.5, .015, [at(0, G, -10.3)])); A("meridian marks", box(1.5, .22, .02, [at(0, G, -5.6 - 1.55 * i) for i in range(7)]))
    A("bollards", {"type": "column", "radius": .22, "height": .9, "sides": 10, "taper": .8, "at": [at(6.6 * math.sin((k + .5) * math.pi / 6), G, 6.6 * math.cos((k + .5) * math.pi / 6)) for k in range(12)]})
    finish(S, "THE OBELISK OF MONTECITORIO, Rome (Heliopolis, c. 590 BC; Augustus's sundial 10 BC; here since 1792). MEASURED (Wikipedia): 21.79 m, 33.97 with base and globe. ESTIMATED: the base's divisions. NOT BUILT: the square, the palace.", [{"parts": ["globe", "globe rod"], **BRZ}, {"parts": ["meridian", "meridian marks"], "pattern": "materials/metal", "palette": "brass"}, {"parts": ["upper pedestal"], **RED}, {"parts": ["pedestal panels"], **SIGN}], "-590", "Italy", 21.79, 33.97)
def pantheon():
    S = Site("pantheon-obelisk", "Pantheon Obelisk (Macuteo)"); A = S.D.add; stage(S, 10); y = steps(A, 5.6, 5, .19, .42, sides=8); basin(A, 0, 0, 3.4, .95, y, about="Della Porta's fountain of 1575, a basin with four lobes"); A("water", {"type": "column", "radius": 3.1, "height": .7, "sides": 24, "at": [at(0, y, 0)]}); yb = y
    M = Mesh(); M.rings([[(q * (1 + .16 * math.cos(6 * t)) * math.cos(t), v, q * (1 + .16 * math.cos(6 * t + v)) * math.sin(t)) for t in [2 * math.pi * i / 24 for i in range(24)]] for v, q in ((.4, 1.75), (1.1, 1.5), (1.7, 1.55), (2.2, 1.1))]); A("rock", M.part(at=[at(0, y, 0)]), about="the rock")
    y = pedestal(A, y + 2.1, 1.7, 2.5, about="Barigioni's pedestal of 1711, Clement XI's arms on it"); sunk(A, y - 2.0, 1.7, 1.2); F = Mesh()
    F.rings([[(x + r * math.cos(q), v, .0 + z + r * .8 * math.sin(q)) for q in [2 * math.pi * i / 8 for i in range(8)]] for v, x, z, r in ((0, 0, .45, .1), (.12, 0, .62, .26), (.35, 0, .5, .3), (.62, 0, .28, .22), (.95, 0, .1, .13), (1.2, 0, .12, .07))]); [F.rings([[(s * .04, 1.15, .06), (s * .4, 1.42, .08), (s * .05, 1.28, .16)], [(s * .04, 1.15, .14), (s * .4, 1.42, .12), (s * .05, 1.28, .2)]]) for s in (-1, 1)]
    A("dolphins", F.part(at=[at(1.25 * math.sin(k * Q + Q / 2), yb + .75, 1.25 * math.cos(k * Q + Q / 2), k * Q + Q / 2) for k in range(4)]), about="four dolphins"); yw = 14.52 - y - 6.34
    shaft(A, y, 6.34, .82, .55, 1, 13, about="the little OBELISK of Ramesses II from Heliopolis, one of a pair (the other stands in the Villa Celimontana)"); cross(A, y + 6.3, yw + .05, w=.42)
    finish(S, "THE PANTHEON OBELISK (Macuteo) in the Piazza della Rotonda, Rome: Ramesses II's, on the fountain before the Pantheon since 1711. MEASURED (Wikipedia): 6.34 m, 14.52 with its base. ESTIMATED: the fountain's sizes. NOT BUILT here: the Pantheon (pantheon).", [{"parts": ["cross"], **BRZ}, {"parts": ["water"], **WATER}, {"parts": ["dolphins", "pedestal", "pedestal panels", "basin"], **MARB}], "-1250", "Italy", 6.34, 14.52)
def luxor():
    S = Site("luxor-obelisk", "Luxor Obelisk (Place de la Concorde)"); A = S.D.add; stage(S, 17, "the square's paving: the obelisk is the pointer of a sundial"); y = steps(A, 6.4, 2, .25, .5); y = pedestal(A, y, 4.6, 1.8, bh=.3, ch=.25); y0 = y; y = pedestal(A, y, 3.6, 5.6, "upper pedestal", "Hittorff's pedestal of Breton granite, 1836"); g = []
    w = 3.6 / 2 + .02                                                              # the engraved, gilded engines that took it down and set it up
    for k in range(4):
        c, s = math.cos(k * Q), math.sin(k * Q); P = lambda u, v: (u * c + w * s, y0 + v, -u * s + w * c); L = lambda *q: [g.append([*P(*a), *P(*b)]) for a, b in zip(q, q[1:])]
        if k % 2 == 0: L((-1.4, 1.2), (1.4, 1.2)); L((-1.2, 1.2), (.5, 4.3), (.75, 4.2), (-.8, 1.2)); L((.5, 4.3), (1.35, 1.2)); [L((.5 - .17 * i, 4.3 - .3 * i), (1.35 - .06 * i, 1.2)) for i in range(1, 5)]
        else: [L((-1.2, 4.2 - .42 * i), (1.2 - .5 * (i % 3), 4.2 - .42 * i)) for i in range(7)]
    A("gilded drawings", rails(g, .022), about="in gold on it: the ropes and masts that brought it from Luxor and set it up")
    shaft(A, y, 22.83, 2.42, 1.55, 3, 17, about="THE LUXOR OBELISK, the western of the pair of Ramesses II before the temple of Luxor (its sister is still there), a present of 1830"); M = Mesh(); hp = 1.55 * 1.35; M.rings([[(sx * r, v, sz * r) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, r in ((0, 1.55 / 2 + .02), (hp + .9, .01))]); A("gold cap", M.part(at=[at(0, y + 22.83 - hp, 0)]), about="its cap of gold leaf, given back in 1998")
    R = 5.6; A("railing", rails([[a[0], G + .25 + h, a[1], b[0], G + .25 + h, b[1]] for h in (.15, 1.2) for a, b in zip([(-R, -R), (R, -R), (R, R), (-R, R)], [(R, -R), (R, R), (-R, R), (-R, -R)])] + [[x, G + .2, z, x, G + 1.65, z] for i in range(45) for q in (-R + i * R / 22.5,) for x, z in ((q, -R), (q, R), (-R, q), (R, q))], .018))
    finish(S, "THE LUXOR OBELISK in the Place de la Concorde, Paris (Luxor, c. 1250 BC; here since 1836). MEASURED (Wikipedia): 23 m. WELL KNOWN: the gilt engravings of its journey, the gold cap of 1998. ESTIMATED: the pedestal's divisions (9 m in all). NOT BUILT: the square, its fountains.", [{"parts": ["gilded drawings", "gold cap"], **GOLD}, {"parts": ["railing"], "pattern": "materials/metal", "palette": "gold"}, {"parts": ["pedestal", "upper pedestal"], "pattern": "stone/granite", "palette": ["#b58d78", "#a37c68", "#c5a18d", "#7b5b4b"]}], "-1250", "France", 22.83, 32.3)
def needle(key, name, base, about, era_about):
    S = Site(key, name); A = S.D.add
    if base == "london":
        A("paving", box(30, 15, G, [at(0, 0, 0)], walked=True), about="the embankment"); A("river wall", box(30, .7, 1.0, [at(0, G, -7.0)])); y = steps(A, 4.4, 3, .3, .5); y = pedestal(A, y, 3.9, 2.4); y = pedestal(A, y, 3.0, 2.6, "upper pedestal"); sunk(A, y - 2.1, 3.0, 1.3); w = 2.36
        place(sphinx_lofts(5.4, sides=10), "sphinxes", [(s * 8.6, G + 1.7, 0, s * -Q) for s in (-1, 1)], A, about="two bronze SPHINXES by Vulliamy, looking the wrong way: at it, not away from it"); A("sphinx plinths", box(5.8, 2.3, 1.7, [at(s * 8.6, G, 0) for s in (-1, 1)]))
    else:
        stage(S, 13, "Greywacke Knoll in the park"); y = steps(A, 5.6, 3, .3, .6); A("limestone steps", box(5.4, 5.4, .5, [at(0, y, 0)])); A("limestone steps 2", box(4.4, 4.4, .5, [at(0, y + .5, 0)])); y += 1.0; y = pedestal(A, y, 2.75, 2.05, about="its Roman pedestal, brought with it"); w = 2.36
        C = Mesh(); C.rings([[(r * math.cos(t), v, r * .75 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]] for v, r in ((0, .3), (.12, .42), (.3, .38), (.4, .2))])
        for s in (-1, 1):
            for e in (-.25, 0, .25): C.rings([[(s * (.3 + .3 * i) + q, .2 - .1 * i + p, e * (1 + i * .5) + r) for q, p, r in ((0, .05, 0), (0, -.04, .05), (0, -.04, -.05))] for i in range(3)])
        A("crabs", C.part(at=[at(s * .85, y - .02, t * .85, math.atan2(s, t)) for s in (-1, 1) for t in (-1, 1)]), about="bronze CRABS that the Romans put under its broken corners"); A("foot blocks", box(1.7, 1.7, .42, [at(0, y - .02, 0)])); y += .38
    shaft(A, y, 21.0, w, 1.55, 3, 19 if base == "london" else 23, about=about)
    finish(S, era_about, [{"parts": ["crabs", *[p for p in S.D.parts if p.startswith("sphinxes")]], **BRZ}, {"parts": ["river wall", "pedestal", "upper pedestal", "sphinx plinths", "pedestal panels"], "pattern": "stone/granite", "palette": ["#a39f98", "#928e87", "#b4b0a9", "#6f6b65"]}], "-1450", "United Kingdom" if base == "london" else "United States", 21, 21)
def london(): needle("cleopatras-needle-london", "Cleopatra's Needle, London", "london", "CLEOPATRA'S NEEDLE, Thutmose III's, from Heliopolis by way of Alexandria: lost at sea in its iron cylinder on the way in 1877, and found again", "CLEOPATRA'S NEEDLE on the Victoria Embankment, London (Heliopolis, c. 1450 BC; here since 1878), red granite. MEASURED (Wikipedia): about 21 m. ESTIMATED: the pedestal, the sphinxes' size. NOT BUILT: the embankment beyond, the river.")
def new_york(): needle("cleopatras-needle-new-york", "Cleopatra's Needle, New York", "ny", "THE OBELISK in Central Park, the London needle's twin", "CLEOPATRA'S NEEDLE in Central Park, New York (Heliopolis, c. 1450 BC; here since 1881), red granite, the twin of London's. MEASURED (Wikipedia): about 21 m. ESTIMATED: the steps, the pedestal; the bronze crabs at its corners by their copies. NOT BUILT: the park.")
def theodosius():
    S = Site("obelisk-of-theodosius", "Obelisk of Theodosius"); A = S.D.add; stage(S, 10, "the Hippodrome's ground, today 4 m higher: it stands in a pit with a railing"); y = G; A("foot", box(5.2, 5.2, .5, [at(0, y, 0)])); y += .5
    A("lower block", box(3.6, 3.6, 2.4, [at(0, y, 0)]), about="THE MARBLE BASE of 390: below, how it was raised in 32 days and the chariot race; above, Theodosius in his box, a wreath in his hand, barbarians kneeling"); yl = y; y += 2.4; A("upper block", box(3.05, 3.05, 2.35, [at(0, y, 0)])); yu = y; y += 2.35; F = Mesh()
    def man(x, v, h, d=.07): F.rings([[(x + r * math.cos(t) * .9, v + q * h, d * .4 + r * .6 * math.sin(t)) for t in [2 * math.pi * i / 7 for i in range(7)]] for q, r in ((0, .13 * h), (.3, .15 * h), (.66, .16 * h), (.78, .08 * h), (.8, .07 * h), (.88, .1 * h), (1, .04 * h))])
    for i in range(9): man(-1.2 + .3 * i, .12, .5)
    for i in range(9): man(-1.2 + .3 * i, .74, .5)
    for i, h in enumerate((.6, .62, .72, .8, .72, .62, .6)): man(-.78 + .26 * i, 1.42, h)
    F.rings([[(x, v, z) for x, z in ((-1.42, 0), (1.42, 0), (1.42, .1), (-1.42, .1))] for v in (.66, .72)]); F.rings([[(x, v, z) for x, z in ((-1.42, 0), (1.42, 0), (1.42, .12), (-1.42, .12))] for v in (1.32, 1.4)]); [F.rings([[(x + a, v, z) for a, z in ((-.05, 0), (.05, 0), (.05, .13), (-.05, .13))] for v in (1.4, 2.3)]) for x in (-.98, .98)]
    A("reliefs", F.part(at=[at(1.52 * math.sin(k * Q), yu, 1.52 * math.cos(k * Q), k * Q) for k in range(4)]), about="the emperor's box and the crowd, on all four sides")
    H = Mesh()
    for i in range(5): x = -1.3 + .62 * i; H.rings([[(x + a, .9 + b, z) for a, b in ((0, 0), (.42, .02), (.5, .2), (.4, .26), (.04, .22))] for z in (.0, .09)]); H.rings([[(x + .36 + a, 1.08 + b, z) for a, b in ((0, 0), (.1, -.02), (.24, .2), (.14, .26))] for z in (0, .08)]); [H.rings([[(x + q + a, v, z) for a, z in ((0, 0), (.05, 0), (.05, .07), (0, .07))] for v in (.6, .93)]) for q in (.05, .15, .34)]
    H.rings([[(x, v, z) for x, z in ((-1.6, 0), (1.6, 0), (1.6, .07), (-1.6, .07))] for v in (.52, .6)]); H.rings([[(x, v, z) for x, z in ((-1.6, 0), (1.6, 0), (1.6, .07), (-1.6, .07))] for v in (1.55, 1.62)]); A("lower reliefs", H.part(at=[at(1.8 * math.sin(k * Q), yl, 1.8 * math.cos(k * Q), k * Q) for k in (0, 2)])); A("inscriptions", rails([[-1.4 * math.cos(k * Q) + 1.815 * math.sin(k * Q), yl + .5 + .3 * j, 1.4 * math.sin(k * Q) + 1.815 * math.cos(k * Q), 1.4 * math.cos(k * Q) + 1.815 * math.sin(k * Q), yl + .5 + .3 * j, -1.4 * math.sin(k * Q) + 1.815 * math.cos(k * Q)] for k in (1, 3) for j in range(5)], .03), about="its story in Latin and in Greek")
    A("bronze cubes", box(.42, .42, .5, [at(s * .8, y, t * .8) for s in (-1, 1) for t in (-1, 1)]), about="four cubes of bronze, all that it stands on"); y += .48; shaft(A, y, 19.6, 2.25, 1.6, 1, 29, about="THE OBELISK of Thutmose III from Karnak, its lower third broken off on the way")
    R = 6.6; A("railing", rails([[R * math.sin(k * math.pi / 12), G + h, R * math.cos(k * math.pi / 12), R * math.sin((k + 1) * math.pi / 12), G + h, R * math.cos((k + 1) * math.pi / 12)] for k in range(24) for h in (.15, 1.0)] + [[R * math.sin(k * math.pi / 60), G, R * math.cos(k * math.pi / 60), R * math.sin(k * math.pi / 60), G + 1.1, R * math.cos(k * math.pi / 60)] for k in range(120)], .016))
    finish(S, "THE OBELISK OF THEODOSIUS on the Hippodrome, Istanbul (Karnak, c. 1450 BC; here since 390). MEASURED (Wikipedia): 18.54 m (or 19.6), 25.6 with its base; once about 30. ESTIMATED: the base's sizes; its reliefs are drawn small and in short. NOT BUILT: the Hippodrome, the Serpent Column (serpent-column).", [{"parts": ["bronze cubes"], **BRZ}, {"parts": ["railing"], "pattern": "materials/metal", "palette": "iron"}, {"parts": ["foot", "lower block", "upper block", "reliefs", "lower reliefs"], **MARB}, {"parts": ["inscriptions"], "color": "#8b8375", "accent": "#7a7265", "pat": "plaster"}], "-1450", "Turkey", 19.6, 25.6)


ALL = {"lateran-obelisk": lateran, "vatican-obelisk": vatican, "flaminio-obelisk": flaminio, "montecitorio-obelisk": montecitorio, "pantheon-obelisk": pantheon, "luxor-obelisk": luxor, "cleopatras-needle-london": london, "cleopatras-needle-new-york": new_york, "obelisk-of-theodosius": theodosius}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
