# BRIDGES WITH A FORM OF THEIR OWN (2027-01-01): a covered bridge of pavilions, a bridge of saints, an arch across a road that runs along its river,
# a leaning needle, a waved walk, Morandi's trestles, and New York's and San Francisco's suspension bridges, whose towers and anchorages no table row says.
#     python3 code/tools/archgen/bridges_singular.py            # every one
#     python3 code/tools/archgen/bridges_singular.py ruyi bay   # those whose name holds a word
# On bridges.py and bridges_more.py. SOURCED numbers are Wikipedia's (read 2027-01-01) and of the papers a search led to, shapes and colours from the photographs there.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridges import *
from bridges_more import RED, W_, gorge, in_order, paint, shore, susp, truss_deck, twin_deck
from bridges_arches import WHITE, begin, mirrored, piers
from statuary import statue, FACE_NZ, FACE_PZ

BRIDGES = {}; BY = "bridges_singular.py"
def bridge(fn): BRIDGES[fn.__name__.replace("_", "-")] = fn; return fn
def finish(B, about, top, length, **view):
    B.about = about; B.view(c=[0, top * .4, 0], L=length, **view); B.write(by=BY)


# ================================================================ STONE
@bridge
def anshun_bridge():
    B = begin("anshun-bridge", "Anshun Bridge", "2003-today", "China", {"stone": "sandstone-grey", "voussoir": "sandstone-grey", "column": paint("lacquer-red"), "beam": {"pattern": "painted/cloud scroll", "palette": "glazed-blue"}, "lattice": {"pattern": "painted/lattice", "palette": "chinese-lattice"},
              "tiles": {"pattern": "roofs/tube tiles", "palette": "glazed-yellow"}, "ridge": paint("glazed-yellow")}, {"length": 81, "width": 6})
    DY, W, XE = 7.6, 8.4, 40.5; spans = [19.0, 25.0, 19.0]
    g = site(B, -XE - 40, XE + 40, banks(-XE, XE, DY - .2, slope=.7, margin=40, fall=True), 30.0, cell=1.5, wobble=1.0, about="the Jin river at Chengdu, between its quays")
    masonry(B, "bridge", -XE, spans, 4.0, 1.2, "segmental", [4.2, 5.2, 4.2], W, DY, ends=5.0, g=g, ring=.7, parapet_kind="balustrade", cutwaters={"w": 4.0, "nose": 1.6, "h": .8, "back": "pointed"}, about="three arches, the middle one the widest")
    zc = 3.25; xs = [-33.0 + 3.3 * k for k in range(21)]
    B.add("columns", {"type": "column", "radius": .2, "height": 4.0, "sides": 12, "at": [at1(x, DY - .05, s * zc) for x in xs for s in (-1, 1)]}, "column", "the red COLUMNS of the covered walk, 6 m clear between them")
    B.add("column feet", {"type": "column", "radius": .32, "height": .3, "sides": 12, "at": [at1(x, DY - .05, s * zc) for x in xs for s in (-1, 1)]}, "stone")
    B.add("architraves", box(66.6, .3, .55, [at1(0, DY + 3.6, s * zc) for s in (-1, 1)]), "beam", "painted beams along the column heads"); B.add("cross beams", box(.3, 2 * zc + .5, .45, [at1(x, DY + 3.7, 0) for x in xs]), "beam")
    roof = lambda w, l, pitch, y, form, x=0.0, over=1.1: {"type": "roof", "form": form, "width": w, "length": l, "pitch": pitch, "hipH": .5, "overhang": over, "lo": .3, "hi": .9, "upturn": .7, "flare": .5, "at": [at1(x, y, 0, PI / 2)]}
    top = DY + 4.15; rise = lambda w, p: w / 2 * math.tan(math.radians(p)); eave = lambda p, over=1.1: over * math.tan(math.radians(p))
    # the walk's roofs, the middle and the ends raised a storey over them
    for s, nm in ((-1, "left"), (1, "right")): B.add(f"{nm} walk roof", roof(6.9, 13.0, 32, top, "gable", s * 18.0, .9), "tiles", "the roofs of the walk, glazed tiles" if s < 0 else None)
    for nm, x, l, h, say in (("middle", 0.0, 23.4, 3.6, "the great PAVILION over the middle arch, two roofs one over the other"), ("left end", -29.7, 9.6, 2.6, "the pavilions at the ends"), ("right end", 29.7, 9.6, 2.6, None)):
        B.add(f"{nm} lower roof", roof(7.1, l, 26, top, "hip", x, 1.5), "tiles", say)
        B.add(f"{nm} upper storey", box(l - 4.4, 3.6, h, [at1(x, top - .1, 0)]), "lattice"); y = top - .1 + h; B.add(f"{nm} upper beams", box(l - 4.0, 4.0, .4, [at1(x, y - .05, 0)]), "beam")
        B.add(f"{nm} upper roof", roof(4.2, l - 3.8, 36, y + .35, "gablet", x, 1.5), "tiles"); B.add(f"{nm} ridge", box(l - 6.2, .35, .5, [at1(x, y + .25 + rise(4.2, 36), 0)]), "ridge")
        B.add(f"{nm} ridge ends", box(.5, .35, 1.1, [at1(x + s * (l / 2 - 3.2), y + .3 + rise(4.2, 36), 0) for s in (-1, 1)]), "ridge", "the horned beasts at the ridge's ends" if l > 20 else None)
    finish(B, "ANSHUN BRIDGE (Anshun Langqiao), Chengdu, over the Jin river: SOURCED -- 81 m long, 6 m wide, rebuilt in 2003 a little way from the old one, which a flood took in the 1980s; a bridge of that name was here in Marco Polo's time. WELL KNOWN: three arches under a covered walk with a great pavilion over the middle and smaller ones at "
           "its ends, yellow roofs turned up at the corners, gold in the water at night. ESTIMATED: the arches' spans, the columns, the roofs' pitch. NOT BUILT: the restaurant inside, which shuts the real walk.", 18, 130)

@bridge
def alte_mainbruecke():
    B = begin("alte-mainbruecke", "Alte Mainbrücke", "1543-today", "Franconia", {"stone": "sandstone-grey", "voussoir": "sandstone-grey", "statue": {"pattern": "stone/ashlar", "palette": "sandstone"}, "paving": {"pattern": "floors/sampietrini", "palette": "granite"}}, {"length": 185, "statues": 12})
    DY, W, XE = 9.0, 7.6, 92.5; spans = [14.5, 15.5, 16.5, 17.0, 17.0, 16.5, 15.5, 14.5]; pier = 6.6
    yd = lambda x: DY + .8 * math.cos(PI * x / 220)
    g = site(B, -XE - 50, XE + 50, banks(-XE, XE, DY - .1, slope=.5, margin=50, fall=True), 50.0, cell=2.0, wobble=1.5, about="the Main at Wuerzburg: the old town (-x), the Marienberg's side (+x)")
    _, pm, _, _ = masonry(B, "bridge", -XE, spans, pier, 2.6, "segmental", [s * .33 for s in spans], W, yd, ends=(185 - sum(spans) - 7 * pier) / 2, g=g, ring=.8, cutwaters={"w": pier, "nose": 4.6, "h": 5.6, "back": "pointed"}, about="eight arches on stout piers, grey-brown stone")
    spots = [(x, s) for x in pm[1:7] for s in (-1, 1)]; z = W / 2 + 1.1; y = lambda x: yd(x) - .2
    B.add("bays", box(3.4, 2.6, DY - 5.0, [at1(x, 5.3, s * z) for x, s in spots]), "stone", "the piers carried up beside the road"); B.add("pedestals", box(1.9, 1.5, 2.2, [at1(x, 4.3 + DY - 4.1, s * z) for x, s in spots]), "statue", "the SAINTS' pedestals")
    names = ["Totnan", "Kilian", "Mary", "Colman", "Burkard", "Bruno", "Charles Borromeo", "Joseph", "John of Nepomuk", "Pepin", "Frederick", "Charlemagne"]
    for k, (x, s) in enumerate(spots): B.add(f"saint {k + 1}", statue((x, DY + 2.35, s * z), kind="woman" if k == 2 else "man", style="gothic", stone="sandstone", scale=1.9, seed=k * 7 + 2, face=FACE_PZ if s < 0 else FACE_NZ), "statue", "twelve SAINTS and kings of 1730, more than life size, facing the road" if not k else None)
    finish(B, "ALTE MAINBRUECKE, Wuerzburg, 1473-1543 in place of a Romanesque bridge of about 1120: SOURCED -- about 185 m long, twelve statues of saints and Frankish kings set up from 1730. WELL KNOWN: eight broad stone arches on heavy pointed piers, the baroque figures over them, the Marienberg above, wine drunk on it at evening. ESTIMATED: the "
           "arches' spans, the road's height and width, the piers; the statues are generic baroque figures, not portraits (" + ", ".join(names) + "). NOT BUILT: the mill and the lock at its ends, the weir.", 14, 240)


@bridge
def margaret_bridge():
    B = begin("margaret-bridge", "Margaret Bridge", "1876-today", "Hungary", {"steel": paint(["#c9b067", "#b99f58", "#d8c17c", "#978045"]), "stone": "granite", "statue": {"pattern": "stone/ashlar", "palette": "sandstone"}}, {"length": 607.5, "width": 25, "largest arch": 87.9, "angle": 165})
    DY, W, XE, TH = 15.5, 24.6, 303.0, math.radians(7.5); spans, pw = [82.7, 87.9, 73.5], 6.4
    g = site(B, -XE - 60, XE + 60, [(-XE - 60, DY - .3), (-262, DY - .3), (-250, 6.0), (-236, -1.5), (236, -1.5), (250, 6.0), (262, DY - .3), (XE + 60, DY - .3)], 150.0, cell=4.0, wobble=2.0,
             z_profile=lambda x, z, y: max(y, min(7.5, (z - 74 - abs(x) * .55) * .5 - 1.5)), about="the Danube at Budapest: Buda (-x), Pest (+x), the tip of Margaret Island where the branch goes (+z)")
    def arch(nm, a, b, zs, dy, rise, dep, about=None):
        f = lambda x: 1 - (2 * (x - a) / (b - a) - 1) ** 2; n = 24; P, V = [], []
        mid = lambda x: dy - 2.4 - rise + rise * f(x)
        for z in zs: B.add(f"{nm} rib {int(z * 10)}", girder_loft([(a + (b - a) * k / n, mid(a + (b - a) * k / n) + dep / 2, z, .45, dep) for k in range(n + 1)], n=4), "steel", about if z == zs[0] else None)
        xs = [a + (b - a) * k / n for k in range(n + 1)]
        V = [[x, mid(x) + dep / 2 - .1, z, x, dy - 1.25, z] for x in xs[1:-1] for z in zs if dy - 1.25 - mid(x) - dep / 2 > .2]
        B.add(f"{nm} posts", bars(V, .3), "steel"); B.add(f"{nm} beams", bars([[a, dy - 1.2, z, b, dy - 1.2, z] for z in zs], .5), "steel")
        B.add(f"{nm} cross beams", bars([[x, dy - 1.1, zs[0], x, dy - 1.1, zs[-1]] for x in xs[1:-1:2]], .4), "steel")
    for s, nm in ((-1, "buda"), (1, "pest")):
        with B.frame(0, 0, s * TH):
            x = pw / 2
            for k, L in enumerate(spans):
                a, b = sorted((s * x, s * (x + L))); arch(f"{nm} arch {k + 1}", a + .1, b - .1, [-10.8, -6.5, -2.2, 2.2, 6.5, 10.8], DY, 7.0, 1.3, "six iron ARCHES, three to each half, of plate girders with upright posts" if s < 0 and k == 0 else None)
                x += L + pw / 2; B.add(f"{nm} pier {k + 1}", prism(cutwater_plan(pw, W, 5.0), DY - .95 + 3.0, [at1(s * x, -3.0, 0)], batter={"out": .4}), "stone", "the PIERS, pointed both ways" if s < 0 and k == 0 else None); last = x; x += pw / 2
            B.add(f"{nm} approach", box(XE - last - 2, W + 1, DY - .95 + 2.0, [at1(s * (last + 2 + XE) / 2, -2.0, 0)]), "stone", "the stone approach")
            z = W / 2 + 2.6
            for k in range(2):
                px = s * (pw / 2 + sum(spans[:k + 1]) + pw * (k + .5))
                B.add(f"{nm} pedestals {k + 1}", box(2.4, 2.4, 2.2, [at1(px, DY - 1.0, t * z) for t in (-1, 1)]), "stone")
                for t in (-1, 1): B.add(f"{nm} statue {k + 1} {t + 2}", statue((px, DY + 1.2, t * z), kind="woman", style="roman", wings="raised", stone="sandstone", scale=2.2, seed=11 * k + t + 3, face=FACE_PZ if t > 0 else FACE_NZ), "statue", "winged women of stone, like figures at a ship's bow, on the pillars" if s < 0 and k == 0 and t < 0 else None)
            a, b = sorted((s * 3.4, s * (XE + 30))); deck(B, f"{nm} deck", a, b, DY, W, depth=1.0, walks=2.6, rail="iron", tracks=2, lamp=38.0)
    # the middle pillar and the wedge between the two halves, from which the branch goes off
    C, D = math.cos(TH), math.sin(TH); edge = lambda s, z: (s * 3.6 * C + s * z * D, -3.6 * D + z * C); h = W / 2 + .2
    wedge = [edge(-1, h), edge(-1, -h), edge(1, -h), edge(1, h)]
    B.add("middle pier", prism([(-5, -14), (0, -21), (5, -14), (6.5, 15), (-6.5, 15)], DY - .95 + 3.0, [at1(0, -3.0, 0)], batter={"out": .4}), "stone", "the MIDDLE PILLAR, where the halves meet at 165 degrees")
    B.add("middle deck", prism(wedge, 1.0, [at1(0, DY - 1.03, 0)], walked=True), "road")
    with B.frame(0, 0, -PI / 2):
        arch("branch arch 1", 15.1, 70.0, [-4.2, 0.0, 4.2], DY, 6.0, 1.0); B.add("branch pier", box(5.0, 13.0, DY - .95 + 3.0, [at1(72.4, -3.0, 0)]), "stone")
        B.add("branch approach", box(40.0, 11.0, DY - 1.0, [at1(94.8, 0, 0)]), "stone"); deck(B, "branch deck", h * C - 3.6 * D + .05, 150, DY - .04, 11.0, depth=.96, walks=1.5, rail="iron", lamp=30.0, about="the BRANCH to Margaret Island, added in 1900")
    in_order(B, "buda arch", "pest arch", "branch arch", "middle deck", "buda deck", "pest deck", "branch deck", "buda statue", "pest statue")
    finish(B, "MARGARET BRIDGE (Margit hid), Budapest, Ernest Gouin, 1872-76, the branch 1900; blown up in 1944, rebuilt by 1948, restored 2011: SOURCED -- 607.5 m long, 25 m wide, six arches of up to 87.9 m rising 7.3 m on seven pillars, its halves at 165 degrees so that each crosses its arm of the river squarely. WELL KNOWN: a yellow bridge bent in "
           "the middle, winged figures on its pillars, trams 4 and 6. ESTIMATED: the other spans (82.7 and 73.5 m) and their order, the road's height, the branch, the figures. NOT BUILT: the stairs to the quays, the crown over the coat of arms.", 20, 680)


# ================================================================ ONE ARCH, ONE NEEDLE
@bridge
def zhivopisny_bridge():
    B = begin("zhivopisny-bridge", "Zhivopisny Bridge", "2007-today", "Russia", {"steel": paint(RED), "cable": paint(RED), "box": "bridge-grey", "steel2": "bridge-grey", **WHITE}, {"main section": 409.5, "arch": 105, "deck width": 47, "deck over the river": 30})
    B.mats["box"] = B.mats["steel2"]; DY, W, XE, H, Z = 30.0, 47.0, 272.0, 105.0, 74.0
    g = site(B, -XE - 120, XE + 120, banks(-XE, XE, DY - .3, slope=.42, margin=110), 130.0, cell=4.0, wobble=3.0, z_profile=lambda x, z, y: max(y, min(5.0, (abs(z) - 66.0) * .5 - 1.5)), about="the Moskva at Serebryany Bor, flowing ALONG under the road")
    R = lambda z: H * (1 - (z / Z) ** 2) + 2.0; n = 40
    with B.frame(0, 0, PI / 2):
        secs = [(-Z + 2 * Z * i / n, R(-Z + 2 * Z * i / n), 0, 2.7 * min(4, math.hypot(1, 2 * H / Z * (2 * i / n - 1))), 2.4) for i in range(n + 1)]
        B.add("arch", girder_loft(secs, n=12), "steel", "the ARCH, 105 m high, standing ACROSS the road from bank to bank and carrying it from its crown")
    B.add("arch feet", box(16.0, 16.0, 12.0, [at1(0, -3.0, s * Z) for s in (-1, 1)]), "concrete")
    L = [[0, R(z) - 1.5, s * z, sx * (22.0 + 9.6 * k), DY - .4, s * (W / 2 - .6)] for k in range(19) for s in (-1, 1) for sx in (-1, 1) for z in [52.0 - 2.55 * k]]
    B.add("stays", bars(L, .24), "cable", "the red STAYS, a saddle-shaped web from the arch down to both edges of the road")
    B.add("capsule", leg_loft([(H - 21 + 6.0 - 6.0 * math.cos(PI * k / 10), 0, 0, max(.5, 11.0 * math.sin(PI * k / 10)), max(.7, 16.5 * math.sin(PI * k / 10))) for k in range(11)], sides=28, n=2), "glass", "the CAPSULE hung under the crown, an ellipsoid meant for a restaurant that never opened")
    B.add("capsule hangers", bars([[0, R(z) - 1.0, z, 0, H - 15.0, z * .7] for z in (-11.0, -5.5, 5.5, 11.0)], .5), "steel")
    B.add("capsule mast", box(1.4, 1.4, 11.5, [at1(0, H - 10.2, 0)]), "steel")
    for s in (-1, 1):
        for k, x in enumerate((204.7, 240.0)):
            f = foot(g, s * x, 3.0); pier_column(B, f"pier {s + 2} {k + 1}", s * x, f, DY - 3.15, "twin", w=3.4, d=3.4, gap=26.0, cap=(2.2, 4.2, 36.0))
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 3.2, W, g=g, mat="concrete")
    stayed_deck(B, "deck", -XE - 30, XE + 30, lambda x: DY, W, 3.2, mat="box", about="the DECK, 47 m wide, running above the river and along it"); railing(B, "deck railing", -XE - 30, XE + 30, DY, [W / 2 - .3, -W / 2 + .3], "mesh", 1.3)
    in_order(B, "arch", "capsule mast", "capsule hangers", "stays", "deck"); B.last(["capsule"])
    finish(B, "ZHIVOPISNY BRIDGE, Moscow, over the Moskva at Serebryany Bor, 2004-07: SOURCED -- the main section 409.5 m long and 47 m wide, 30 m over the river and along its middle line, the arch 105 m high, 78 cables. WELL KNOWN: a red arch astride the road, for the road could not cross the river straight where the nature park lies, and goes along it; "
           "the glass capsule under the crown. ESTIMATED: the arch's spread (148 m), 76 stays, the capsule 33 by 22 m. NOT BUILT: the S-shaped ends (the land rises to the road instead).", 107, 640)

@bridge
def puente_de_la_mujer():
    B = begin("puente-de-la-mujer", "Puente de la Mujer", "2001-today", "Argentina", {"steel": "bridge-white", "cable": "bridge-white", "deckwood": {"pattern": "timber/boards", "palette": "oak"}, **WHITE}, {"length": 170, "turning span": 102.5, "width": 6.2, "height": 34})
    DY, W = 5.6, 6.2; XL, XR = -85.0, 85.0; XP = 21.0; g = site(B, XL - 34, XR + 34, [(XL - 34, .3), (XL - 14, DY - .2), (XL + 1, DY - .2), (XL + 2, -1.5), (XR - 2, -1.5), (XR - 1, DY - .2), (XR + 14, DY - .2), (XR + 34, .3)], 45.0, cell=1.0, wobble=0.0, about="Dock 3 of Puerto Madero, its brick-edged quays")
    B.add("pivot pier", leg_loft([(-2.0, XP, 1.2, 3.2, 3.6), (2.6, XP, 1.2, 3.2, 3.6), (DY - .9, XP, 1.2, 5.2, 5.4)], sides=24, n=2), "concrete", "the white pier the middle span TURNS on, a quarter round, to let boats by")
    ZM = W / 2 + 1.1; tip = (XP - 44.0, DY + 33.4)
    B.add("needle", leg_loft([(DY - 1.3, XP + 3.0, ZM, 10.5, 1.0), (DY + 1.4, XP + .5, ZM, 7.4, 1.0), (DY + 5.0, XP - 5.0, ZM, 4.0, .9), (DY + 11.0, XP - 13.6, ZM, 2.6, .75), (DY + 22.0, XP - 28.6, ZM, 1.5, .5), (tip[1], tip[0], ZM, .35, .2)]), "steel", "the NEEDLE, 39 degrees over the level, leaning out over the span it holds: a couple dancing the tango, its architect said")
    on = lambda t: (XP - 9.0 + (tip[0] - XP + 9.0) * t, DY + 7.6 + (tip[1] - DY - 7.6) * t)
    B.add("stays", bars([[on(t)[0], on(t)[1] - .3, ZM, XP - 16.0 - 56.0 * t, DY - .2, W / 2 + .1] for t in [.04 + .94 * k / 18 for k in range(19)]], .07), "cable", "nineteen STAYS from the needle to the deck's edge")
    a, b = XP - 70.0 - 5.0, XP + 32.5 - 5.0
    for nm, x0, x1 in (("west", XL - 4, a - .05), ("turning", a, b), ("east", b + .05, XR + 4)):
        B.add(f"{nm} deck", box(x1 - x0, W, .25, [at1((x0 + x1) / 2, DY - .25, 0)], walked=True), "deckwood", "the DECK, boards on a steel spine" if nm == "turning" else None)
        B.add(f"{nm} spine", girder_loft([(x0 + .1, DY - .7, .6, .48, 2.0), (x1 - .1, DY - .7, .6, .48, 2.0)]), "steel"); railing(B, f"{nm} railing", x0, x1, DY, [W / 2 - .1, -W / 2 + .1], "mesh", 1.1)
    for k, x in enumerate((a, b)): B.add(f"rest pier {k + 1}", box(2.2, 4.0, DY - 1.1 + 2.0, [at1(x, -2.0, .4)]), "concrete")
    for s, x in ((-1, XL), (1, XR)): B.add(f"quay {s + 2}", box(3.0, 90.0, DY + 1.8, [at1(x + s * .6, -2.05, 0)]), "brick", "the dock's brick quays" if s < 0 else None)
    in_order(B, "needle", "stays", "west spine", "turning spine", "east spine", *(f"{nm} {part}" for nm in ("west", "turning", "east") for part in ("deck", "railing")))
    finish(B, "PUENTE DE LA MUJER, Buenos Aires, Santiago Calatrava, 1998-2001: SOURCED -- a footbridge 170 m long, 6.2 m wide, 34 m high; fixed parts of 25 and 32.5 m, the 102.5 m between them turning on a white pier; the needle inclined 39 degrees. WELL KNOWN: the needle leans the way it holds, over its span, where the Alamillo's leans away; "
           "the old brick docks behind. ESTIMATED: the pier's place, the stays' number, the needle beside the way and not over it. BUILT closed to boats.", 38, 200)

@bridge
def ruyi_bridge():
    B = begin("ruyi-bridge", "Ruyi Bridge", "2020-today", "China", {"steel": "bridge-white", "floor": {"color": "#7fa3ab", "accent": "#6c919a", "pat": "plaster"}, "rock": {"pattern": "stone/rock face", "palette": "andes-rock"}}, {"length": 100, "height over the ground": 140})
    DY, XE, w = 140.0, 50.0, 2.1
    prof = gentle([(-XE - 60, DY + 1), (-XE - 9, DY - .05), (-XE + 1, DY - .05), (-XE + 9, 96), (-22, 34), (-6, 3), (6, 2), (24, 40), (XE - 9, 100), (XE - 1, DY - .05), (XE + 9, DY - .05), (XE + 60, DY + 1)], 6.0, 1.0)
    site(B, -XE - 60, XE + 60, prof, 48.0, water=False, cell=3.0, wobble=0.0, rock=.7, about="a cleft between two cliffs of the Shenxianju mountains")
    A, LAM, SIDE = 3.3, 50.0, 3.6; n = 80; X = [-XE + 2 * XE * i / n for i in range(n + 1)]; ph = lambda x: 2 * PI * (x + XE) / LAM
    ends = lambda x: min(1.0, (XE - abs(x)) / 8.0); ends2 = lambda x: ends(x) ** 2 * (3 - 2 * ends(x))
    ways = {"first wave": lambda x: (x, DY + A * math.sin(ph(x)) * ends2(x), SIDE * math.cos(ph(x))), "second wave": lambda x: (x, DY - A * math.sin(ph(x)) * ends2(x), -SIDE * math.cos(ph(x))), "middle way": lambda x: (x, DY, 0.0)}
    say = {"first wave": "three WAYS of glass and steel: two of them rise and sink and change sides, over and under the third, like the head of a ruyi sceptre", "middle way": "the level way through the middle"}
    S = Lines()
    for nm, f in ways.items():
        path = [f(x) for x in X]; path = [(-XE - 3.0, *path[0][1:])] + path + [(XE + 3.0, *path[-1][1:])]
        B.add(f"{nm} beam", sweep(path, [[-w / 2, -.42], [w / 2, -.42], [w / 2, -.06], [-w / 2, -.06]], step=2.5), "steel"); B.add(nm, sweep(path, [[-w / 2 + .05, -.1], [w / 2 - .05, -.1], [w / 2 - .05, 0], [-w / 2 + .05, 0]], step=2.5, walked=True), "floor", say.get(nm))
        for s in (-1, 1):
            e = [(x, y, z + s * (w / 2 - .06)) for x, y, z in path]
            for p, q in zip(e, e[1:]):
                S.add("rails", [p[0], p[1] + 1.15, p[2]], [q[0], q[1] + 1.15, q[2]]); S.add("rails", [p[0], p[1] + .6, p[2]], [q[0], q[1] + .6, q[2]])
            for p in e[::2]: S.add("posts", [p[0], p[1] - .2, p[2]], [p[0], p[1] + 1.18, p[2]])
    S.flush(B, "railings", {"rails": .05, "posts": .07}, "steel")
    T = Lines(); bot = lambda x: DY - 1.6 - 3.0 * (1 - (x / XE) ** 2) - A
    xs = [-XE + 2 * XE * k / 16 for k in range(17)]
    for a, b in zip(xs, xs[1:]): T.add("chords", [a, bot(a), 0], [b, bot(b), 0])
    for x in xs[1:-1]:
        sides = [ways[nm](x) for nm in ("first wave", "second wave")]
        if abs(sides[0][2]) < 1:                                # (the three one over the other: each hung from the next at its edges)
            lo, hi = sorted(p[1] for p in sides); T.add("web", [x, bot(x), 0], [x, lo - .3, 0])
            for s in (-1, 1): T.add("web", [x, lo - .3, s * (w / 2 + .1)], [x, hi - .1, s * (w / 2 + .1)])
        else:
            T.add("web", [x, bot(x), 0], [x, DY - .3, 0])
            for p in sides: T.add("web", [x, bot(x), 0], [x, p[1] - .3, p[2]])
    T.flush(B, "spine", {"chords": .7, "web": .24}, "steel", "the steel spine under them, and the props from it to each way")
    for s in (-1, 1):
        B.add(f"landing {s + 2}", box(9.0, 10.5, .5, [at1(s * (XE + 4.0), DY - .5, 0)], walked=True), "paving", "the landings on the cliffs' edges" if s < 0 else None); B.add(f"bearing {s + 2}", box(7.0, 10.0, 8.5, [at1(s * (XE + 2.8), DY - 8.9, 0)]), "concrete")
    in_order(B, "spine", "middle way beam", "first wave beam", "second wave beam", "middle way", "first wave", "second wave", "railings")
    finish(B, "RUYI BRIDGE, in the Shenxianju mountains, Zhejiang, He Yunchang, 2017-20: SOURCED -- about 100 m long, 140 m over the ground, three separate ways, parts of them glass. WELL KNOWN: two waves and a level way plaited into one another, after the jade sceptre of good fortune; in pictures it looks made up. ESTIMATED: the waves (3.3 m up "
           "and down, 50 m long), the ways' width (2.1 m), the spine beneath, the cleft.", 140, 150, deck=[-XE - 4, DY + 1.7, 0], deck_to=[0, DY, 0])


# ================================================================ STAYS
@bridge
def seri_wawasan_bridge():
    B = begin("seri-wawasan-bridge", "Seri Wawasan Bridge", "2003-today", "Malaysia", {"steel": "bridge-white", "cable": "bridge-white", **WHITE}, {"main span": 168.5, "length": 240, "pylon": 96, "deck width": 37.2})
    DY, W, PX, XR = 11.0, 37.2, -48.5, 120.0; XL = -120.0; lean = math.tan(math.radians(15)); TOP = DY + 90.0
    g = shore(B, XL, XR, DY, 80.0, 50.0, cell=3.0, about="Putrajaya's lake")
    X = lambda y: PX + (y - DY) * lean; J = DY + 40.0
    for s in (-1, 1): B.add(f"pylon leg {s + 2}", leg_loft([(1.0, X(1.0), s * 24.0, 3.2, 2.4), (DY, X(DY), s * 22.6, 2.8, 2.1), (J, X(J), s * 1.6, 2.2, 1.7)]), "concrete", "the PYLON, an inverted Y leaning 15 degrees forward over the span, like a mast with its sail" if s < 0 else None)
    B.add("pylon mast", leg_loft([(J - 4.0, X(J - 4.0), 0, 2.5, 3.4), (TOP, X(TOP), 0, 1.0, .9)]), "concrete"); B.add("pylon footings", box(13.0, 10.0, 6.0, [at1(X(1.0), -3.0, s * 24.0) for s in (-1, 1)]), "concrete")
    m = lambda t: (X(J + 6 + (TOP - J - 9) * t), J + 6 + (TOP - J - 9) * t)
    B.add("fore stays", bars([[*m(k / 29), 0, PX + 26.0 + 4.55 * k, DY - .3, s * (W / 2 - .6)] for k in range(30) for s in (-1, 1)], .12), "cable", "thirty pairs of STAYS to the deck's outer edges, a fan seen from the side")
    B.add("back stays", bars([[*m(1 - k / 20), 0, PX - 24.0 - 2.05 * k, DY + .3, s * (24.0 + 3.0 * math.sin(PI * k / 20))] for k in range(21) for s in (-1, 1)], .12), "cable", "twenty-one pairs of back stays, the highest to the nearest anchor, so they cross")
    for s in (-1, 1):
        arc = [(X(TOP - 2) + (PX - 70.0 - X(TOP - 2)) * math.sin(PI / 2 * t), DY - .5 + (TOP - 1.5 - DY) * (1 - t) ** .62 if t < 1 else DY - .5, s * (.6 + 23.4 * t)) for t in [k / 24 for k in range(25)]]
        B.add(f"tie back {s + 2}", sweep(arc, round_profile(.75, 10), step=3.0, cantilever=3.0), "steel", "the curved steel TIE, a bow from the mast's head down behind it" if s < 0 else None)
        B.add(f"anchor wall {s + 2}", box(52.0, 8.0, 3.4, [at1(PX - 46.0, DY - 3.0, s * 25.4)]), "concrete", "the back stays' anchorage, beside the road" if s < 0 else None); abutment(B, f"abutment {s + 2}", s * 120.0, s, DY - 2.6, W, g=g, mat="concrete")
    pier_column(B, "back pier", PX - 34.0, foot(g, PX - 34.0, 2.0), DY - 2.55, "twin", w=2.6, d=2.6, gap=20.0, cap=(1.8, 3.2, 28.0)); B.add("deck beam", box(3.4, 45.0, 3.0, [at1(PX - 1.0, DY - 5.4, 0)]), "concrete")
    stayed_deck(B, "deck", XL - 25, XR + 25, lambda x: DY, W, 2.6, about="the DECK, three lanes each way and a walk"); railing(B, "deck railing", XL - 25, XR + 25, DY, [W / 2 - .3, -W / 2 + .3], "iron", 1.2)
    in_order(B, "back stays", "fore stays", "tie back")
    finish(B, "SERI WAWASAN BRIDGE, Putrajaya, 2000-03: SOURCED -- main span 168.5 m, 240 m in all, 37.2 m wide, an inverted-Y pylon 96 m high inclined 75 degrees forward, thirty pairs of fore stays to the deck's edges, twenty-one of back stays that cross, a steel tie back. WELL KNOWN: a white ship under sail on the lake. ESTIMATED: where the legs "
           "join, the tie's curve, the anchors' places.", 101, 320)

@bridge
def rafael_urdaneta_bridge():
    B = begin("rafael-urdaneta-bridge", "General Rafael Urdaneta Bridge", "1962-today", "Venezuela", {"concrete": "gg-concrete", "cable": "kwai-black"}, {"main spans": (235,) * 5, "length": 8678, "towers": 92, "clearance": 46})
    DY, W, TOP, S = 51.0, 17.4, 92.0, 235.0; P = [S * (k - 2.5) for k in range(6)]; XE = P[-1] + 160 + 2 * 85.0; GD = 5.0
    g = shore(B, -XE, XE, DY, 110.0, 100.0, about="the narrows of Lake Maracaibo"); zt = W / 2 + 1.7
    for i, x in enumerate(P):
        B.add(f"pile cap {i + 1}", box(36.0, 40.0, 5.0, [at1(x, -1.5, 0)]), "concrete")
        for sx in (-1, 1):
            for sz in (-1, 1):
                B.add(f"tower {i + 1} leg {sx + 2} {sz + 2}", leg_loft([(3.4, x + sx * 10.5, sz * (zt + 3.0), 1.9, 1.5), (TOP, x + sx * 1.9, sz * (zt - .4), 1.5, 1.2)]), "concrete", "the TOWERS: two A-shaped frames either side of the road, tied at the head" if i == 0 and sx == sz == -1 else None)
                B.add(f"trestle {i + 1} leg {sx + 2} {sz + 2}", leg_loft([(3.4, x - sx * 9.0, sz * (4.6 + sx * .9), 1.7, .85), (DY - GD + .1, x + sx * 16.0, sz * (4.6 + sx * .9), 1.3, .85)]), "concrete", "the X-shaped TRESTLES under the road" if i == 0 and sx == sz == -1 else None)
        B.add(f"tower {i + 1} head", box(7.0, 2 * zt + 1.8, 3.0, [at1(x, TOP - 3.0, 0)]), "concrete"); B.add(f"trestle {i + 1} ties", box(2.4, 13.6, 2.0, [at1(x + s * 15.6, DY - GD - 1.95, 0) for s in (-1, 1)]), "concrete")
        B.add(f"stay beams {i + 1}", box(2.6, 2 * zt + 2.4, 2.2, [at1(x + s * 79.0, DY - GD + .6, 0) for s in (-1, 1)]), "concrete", "the cross beams the stays take hold of" if i == 0 else None)
    L = [[x, TOP - .8, sz * (zt + dz), x + s * 79.0, DY - 3.4, sz * (zt + dz)] for x in P for s in (-1, 1) for sz in (-1, 1) for dz in (-.5, .5)]
    B.add("stays", bars(L, .42), "cable", "the STAYS: one thick bundle a side of each tower and no more, Morandi's way")
    for s in (-1, 1):
        for k in range(1, 4):
            x = s * (P[-1] + 75.0 + 85.0 * k - 20); f = foot(g, x, 3.0)
            if abs(x) < XE - 8 and DY - GD - f > 4:
                for sz in (-1, 1): B.add(f"approach pier {s + 2} {k} {sz + 2}", leg_loft([(f, x, sz * 7.5, 1.8, 1.4), (DY - GD + .05, x, sz * 4.6, 1.5, 1.1)]), "concrete")
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - GD, W, g=g, mat="concrete")
    box_girder(B, "girder", [(-XE - 4, DY - .3, GD - .3), (XE + 4, DY - .3, GD - .3)], 13.4, mat="concrete", about="the GIRDER: cantilevers out to the stays, short spans hung between them"); deck(B, "deck", -XE - 30, XE + 30, DY, W, depth=.35, rail="parapet", lamp=60.0)
    in_order(B, "stays", "stay beams", "girder", "deck")
    finish(B, "GENERAL RAFAEL URDANETA BRIDGE, over the mouth of Lake Maracaibo, Riccardo Morandi, 1957-62: SOURCED -- five spans of 235 m between towers of 92 m, 46 m over the water, 8,678 m in all on 135 spans. WELL KNOWN: one of the first great concrete bridges with stays, one cable a side; elder sister of the bridge at Genoa that fell in 2018. "
           "ESTIMATED: the legs' sections and spread, the girder 5 m deep, 17.4 m wide, the approach spans. NOT BUILT: the rest of the 8 km.", 92, 1500)


# ================================================================ NEW YORK AND SAN FRANCISCO
@bridge
def manhattan_bridge():
    def towers(B, g):
        for s, nm in ((-1, "left"), (1, "right")):
            x = s * 224.0
            B.add(f"{nm} stone foot", box(24.0, 46.0, 7.6, [at1(x, .2, 0)]), "stone", "the towers' masonry feet" if s < 0 else None)
            B.add(f"{nm} inner legs", box(5.0, 2.0, 92.0, [at1(x, 5.9, z) for z in (-6.2, 6.2)]), "steel", "the inner two of each tower's four posts" if s < 0 else None)
            ring = [(5.0 * math.cos(PI * k / 14), 5.0 * math.sin(PI * k / 14)) for k in range(15)]
            B.add(f"{nm} tower arch", screen([(5.6, 0), (5.6, 7.5), (-5.6, 7.5), (-5.6, 0)] + ring[::-1], 3.0, [at1(x + 1.5, 86.0, 0, PI / 2)]), "steel", "the arched head between them" if s < 0 else None)
            B.add(f"{nm} tower lattice", bars([v for z0, z1 in ((-13.0, -7.0), (7.0, 13.0)) for k in (0, 1, 2, 4, 5) for y in [7.7 + 14.2 * k] for v in ([x, y, z0, x, y + 13.0, z1], [x, y, z1, x, y + 13.0, z0])], .7), "steel")
            B.add(f"{nm} tower cornice", box(8.4, 32.0, 1.4, [at1(x, 97.2, 0)]), "steel"); B.add(f"{nm} finials", {"type": "column", "radius": .35, "height": 3.0, "sides": 8, "at": [at1(x, 101.5, z) for z in (-14.5, -6.2, 6.2, 14.5)]}, "steel")
            for k, z in enumerate((-14.5, -6.2, 6.2, 14.5)): B.add(f"{nm} globe {k + 1}", leg_loft([(104.2 + 1.25 - 1.25 * math.cos(PI * j / 8), x, z, max(.15, 1.25 * math.sin(PI * j / 8)), max(.15, 1.25 * math.sin(PI * j / 8))) for j in range(9)], sides=16, n=2), "steel", "the iron globes on top, copies now" if s < 0 and k == 0 else None)
    susp("manhattan-bridge", "Manhattan Bridge", "1909-today", "United States",
         "MANHATTAN BRIDGE, New York, over the East River between Manhattan (-x) and Brooklyn (+x), beside the Brooklyn Bridge, Leon Moisseiff, 1901-09: SOURCED -- main span 1,470 ft (448 m), side spans 725 ft (221 m), 120 ft wide, cables 330 ft and finials 350 ft over the water, 135 ft clearance, four cables. WELL KNOWN: blue steel towers, flat plates "
         "where Brooklyn's are stone, with iron globes on top; the first suspension bridge with a light Warren truss, two decks, the subway beside the lower road. ESTIMATED: the sag (44 m), the posts' sections, the bracing. NOT BUILT: the subway's tracks, the arch and colonnade of the Manhattan plaza.",
         main=448, sides=(221, 221), top=101.6, sag=44, dy=52.0, cz=14.5, zs=[-14.5, -6.2, 6.2, 14.5], width=36.6, stiff=("truss", 7.3), lower=True, leg=(5.0, 3.0), top_leg=(5.0, 2.6), struts=(), hanger=9.0, r=.27, pier=(16.0, 14.0), extra=towers, anchor=(36.0, 68.0),
         mats={"steel": paint(["#5d89ab", "#527c9d", "#6c98b9", "#41637e"]), "cable": paint(["#5d89ab", "#527c9d", "#6c98b9", "#41637e"]), "stone": "granite"}, facts={"main span": W_(448), "side spans": W_(221), "width": W_(36.6), "cables' height": W_(100.6), "clearance": W_(41)}, by=BY)

@bridge
def bay_bridge_west():
    B = begin("bay-bridge-west", "San Francisco–Oakland Bay Bridge (west spans)", "1936-today", "United States", {"steel": "bridge-grey"}, {"main spans": (704, 704), "length": 3141, "towers": 160, "deck width": 17.5, "clearance": 67})
    DY, W, CZ, DEP, TOP = 78.0, 20.0, 10.5, 9.0, 160.0; A, M = 352.0, 704.0; XE = 2 * A + M; TW = [-M / 2 - XE / 2, M / 2 - XE / 2]; T4 = [TW[0], TW[1], -TW[1], -TW[0]]; low = DY - 1.1 - DEP
    g = shore(B, -XE, XE, DY, 170.0, 160.0, about="the bay between San Francisco (-x) and Yerba Buena Island (+x)")
    for i, x in enumerate(T4):
        B.add(f"pier {i + 1}", box(26.0, 46.0, 13.0, [at1(x, -2.0, 0)]), "concrete", "the piers" if i == 0 else None)
        portal_tower(B, f"tower {i + 1}", x, 10.9, TOP - 3.0, [-CZ - 1.5, CZ + 1.5], leg=(9.0, 5.0), top_leg=(6.0, 4.0), struts=[(low - 4.0, low - 1.0), (TOP - 7.0, TOP - 3.0)], xbrace=[(14.0, 38.0), (38.0, 63.0), (DY + 8.0, DY + 29.0), (DY + 29.0, DY + 51.0), (DY + 51.0, TOP - 8.0)], about="four steel TOWERS, X-braced" if i == 0 else None)
    B.add("centre anchorage", prism([(-14, -28), (14, -28), (14, 28), (-14, 28)], low + 2.5, [at1(0, -2.5, 0)], batter={"out": 4.0}, flatRoof=True), "concrete", "the CENTRE ANCHORAGE, as big as a tower block: two whole suspension bridges stand end to end and pull against each other on it")
    for s in (-1, 1): anchorage(B, f"anchorage {s + 2}", s * XE, s, low, 46.0, 50.0, g=g, housings=([-CZ, CZ], DY + 8.0 - low, 5.0, 24.0), about="the anchorage ashore" if s < 0 else None)
    B.add("centre housings", box(20.0, 3.4, DY + 7.0 - low, [at1(0, low - .05, s * (CZ + .6)) for s in (-1, 1)]), "concrete")
    for nm, tw, an in (("west cable", T4[:2], ((-XE - 8, DY + 5.0), (-3.0, DY + 4.0))), ("east cable", T4[2:], ((3.0, DY + 4.0), (XE + 8, DY + 5.0)))):
        suspension(B, nm, tw, TOP - 1.6, 70.0, DY, [-CZ, CZ], anchors=list(an), side_sag=17.0, hanger=18.3, cable_r=.36, hanger_w=.22, hang_to=DY - 1.2, saddle=(7.5, 3.0, 4.0), about="the MAIN CABLES, a pair for each half" if nm == "west cable" else None)
    ends = [-XE - 2] + [x + d for x in T4[:2] for d in (-4.5, 4.5)] + [x + d for x in T4[2:] for d in (-4.5, 4.5)] + [XE + 2]
    truss_deck(B, list(zip(ends[::2], ends[1::2])), DY, W, DEP, lower=True)
    in_order(B, "west cable", "east cable", "stiffening truss", "lower deck", "deck")
    finish(B, "SAN FRANCISCO-OAKLAND BAY BRIDGE, WEST SPANS, Charles Purcell, 1933-36: SOURCED -- two suspension bridges end to end on one centre anchorage, main spans of 2,310 ft (704 m), 10,304 ft in all, towers 526 ft, 220 ft clearance, two decks of five lanes. WELL KNOWN: silver grey, four X-braced towers in a row from the city to Yerba Buena Island. "
           "ESTIMATED: side spans of 352 m, the sag, the bracing, the truss 9 m. NOT BUILT: the lights, the tunnel in the island; its eastern half is its own asset.", 160, 3100)

@bridge
def bay_bridge_east():
    B = begin("bay-bridge-east", "San Francisco–Oakland Bay Bridge (east span)", "2013-today", "United States", {"steel": "bridge-white", "cable": "bridge-white", **WHITE}, {"main span": 385, "back span": 180, "tower": 160, "deck width": 78.74, "clearance": 58})
    DY, W, GAP, TOP, DEP = 64.0, 78.7, 21.0, 160.0, 5.5; XL, XR = -250.0, 545.0; g = shore(B, XL, XR, DY, 130.0, 130.0, about="the bay between Yerba Buena Island (-x) and Oakland (+x)")
    B.add("tower footing", box(30.0, 30.0, 9.0, [at1(0, -2.0, 0)]), "concrete")
    for sx in (-1, 1):
        for sz in (-1, 1): B.add(f"tower leg {sx + 2} {sz + 2}", leg_loft([(6.9, sx * 4.6, sz * 4.6, 2.9, 2.9), (TOP - 3.0, sx * 2.5, sz * 2.5, 1.7, 1.7)]), "steel", "the one TOWER, four slim shafts that may sway apart in an earthquake" if sx == sz == -1 else None)
    off = lambda y: 4.6 - 2.1 * (y - 7.0) / 150.0
    B.add("tower links", bars([v for y in range(20, 152, 11) for s in (-1, 1) for o in [off(y)] for v in ([-o, y, s * o, o, y, s * o], [s * o, y, -o, s * o, y, o])], 1.9), "steel", "the links between the shafts, made to give first and be replaced"); B.add("tower head", box(9.0, 9.0, 5.0, [at1(0, TOP - 4.0, 0)]), "steel")
    for s, nm in ((-1, "back"), (1, "main")):
        L, sag = (180.0, 11.0) if s < 0 else (385.0, 22.0); y = lambda d: cable_y(d, 0, TOP - 1.5, L, DY - .6, sag); zz = lambda d, sz: sz * (2.4 + (W / 2 - 2.5) * d / L)
        n = 26 if s > 0 else 14
        for sz in (-1, 1): cable(B, f"{nm} cable {sz + 2}", [(s * L * k / n, y(L * k / n), zz(L * k / n, sz)) for k in range(n + 1)], .39, about="the single CABLE, anchored in the deck itself and not in the ground, spreading from the tower's head to the deck's outer edges" if nm == "main" and sz < 0 else None)
        d = [10.0 * k for k in range(2, int(L / 10))]
        B.add(f"{nm} hangers", bars([[s * v, y(v), zz(v, sz), s * v, DY - .5, sz * (W / 2 - .2)] for v in d for sz in (-1, 1) if y(v) > DY + 1.5], .16), "cable")
    for k, x in enumerate((-180.0, 385.0, 465.0)):
        f = foot(g, x, 4.0)
        for s in (-1, 1): B.add(f"pier {k + 1} {s + 2}", leg_loft([(f, x, s * 25.0, 3.0, 4.0), (DY - DEP - 6.0, x, s * 25.0, 2.6, 4.0), (DY - DEP + .1, x, s * 25.0, 3.2, 8.5)]), "concrete")
    for s, x in ((-1, XL), (1, XR)): abutment(B, f"abutment {s + 2}", x, s, DY - DEP, W, g=g, mat="concrete")
    twin_deck(B, XL - 40, XR + 40, DY, W, DEP, GAP, every=30.0); in_order(B, "back cable", "main cable", "back hangers", "main hangers", "left deck", "right deck", "deck cross beams")
    finish(B, "SAN FRANCISCO-OAKLAND BAY BRIDGE, EAST SPAN, 2002-13, in place of the truss bridge the earthquake of 1989 broke: SOURCED -- main span 1,263 ft (385 m), tower 525 ft (160 m), 258 ft wide, the widest bridge of its day, 190 ft clearance. WELL KNOWN: one white tower out of the middle between two roads, a self-anchored suspension bridge, its "
           "cable tied into its own deck. ESTIMATED: the back span 180 m, the cables' curve, the links. NOT BUILT: the skyway to Oakland (the land rises instead), the cycle path, the curve toward the island.", 160, 900)


if __name__ == "__main__":
    ensure_setup(); bad = []
    for k, fn in BRIDGES.items():
        if not sys.argv[1:] or any(w in k for w in sys.argv[1:]):
            try: fn()
            except ValueError as e: bad.append(k); print(k, "FAILED:", e)
    if bad: sys.exit(1)
