# STEEL ARCHES AND GREAT TRUSSES (2027-01-01): the arches that stand through or on their decks, and the continuous trusses whose depth
# follows the load, on bridges.py and bridges_more.py (half_through, gorge, shore).
#     python3 code/tools/archgen/bridges_arches.py             # every one
#     python3 code/tools/archgen/bridges_arches.py tokyo hart  # those whose name holds a word
# SOURCED numbers are Wikipedia's (read 2027-01-01) and of the papers a search led to, shapes and colours from the photographs there; what was
# set by eye each asset's _about says.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridges import *
from bridges_more import RED, SEA, W_, gorge, half_through, in_order, paint, shore

BRIDGES = {}; BY = "bridges_arches.py"
def bridge(fn): BRIDGES[fn.__name__.replace("_", "-")] = fn; return fn
def begin(key, title, era, region, mats, facts):
    return Bridge("bridges/" + key, title, era, region, "", mats={"water": SEA, **mats}, facts={k: W_(list(v) if isinstance(v, tuple) else v) for k, v in facts.items()})
def finish(B, about, top, length):
    B.about = about; B.view(c=[0, top * .4, 0], L=length); B.write(by=BY)
WHITE = {"concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}}


# ================================================================ THE BLOCKS
def smooth(pts):
    """y(x) through [(x, y), ...] without overshooting: flat at every turn (a truss's chord drawn in one sweep)"""
    d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:])]
    m = [0.0] + [0.0 if u * v <= 0 else 2 * u * v / (u + v) for u, v in zip(d, d[1:])] + [0.0]
    def f(x):
        i = next((k for k in range(len(pts) - 1) if x <= pts[k + 1][0]), len(pts) - 2)
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]; h = xb - xa; t = min(1.0, max(0.0, (x - xa) / h))
        return (2 * t ** 3 - 3 * t * t + 1) * ya + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * yb + (t ** 3 - t * t) * h * m[i + 1]
    return f

def mirrored(pts): return [(-x, y) for x, y in pts[::-1] if x] + pts

def chorded(B, name, x0, x1, n, yb, yt, zs, dy, dep, sizes, about, pattern="warren-v", clear=5.5, hanger=.4):
    """a truss of any outline in planes `zs`, from x0 to x1 in n panels between the chords yb(x) and yt(x), the deck (its top at dy,
    `dep` deep) hung from it where it is over the road, standing on it where it is under, no bracing across the way in between"""
    T = Lines(); xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; za, zb = min(zs), max(zs)
    for z in zs: truss_face(T, [[x, yb(x), z] for x in xs], [[x, yt(x), z] for x in xs], pattern)
    free = lambda *ys: max(ys) < dy - dep or min(ys) > dy + clear
    for y in (yb, yt):
        for a, b in zip(xs, xs[1:]):
            if free(y(a)): T.add("bracing", [a, y(a), za], [a, y(a), zb])
            if free(y(a), y(b)): T.add("bracing", [a, y(a), za], [b, y(b), zb]); T.add("bracing", [a, y(a), zb], [b, y(b), za])
    T.flush(B, name, sizes, "steel", about)
    low = dy - dep
    H = [[x, low - 1.0, z, x, yb(x) + .2, z] for x in xs for z in zs if yb(x) > dy + 1.0]; P = [[x, yt(x) - .3, z, x, low - .5, z] for x in xs for z in zs if yt(x) < low - 1.6]
    if H: B.add(f"{name} hangers", bars(H, hanger), "steel", "the hangers that hold the deck under the arch")
    if P: B.add(f"{name} posts", bars(P, hanger * 2), "steel")
    B.add(f"{name} cross girders", box(sizes["web"], zb - za + sizes["web"], 1.3, [at1(x, low - 1.25, 0) for x in xs]), "steel", "the cross girders under the deck")

def piers(B, name, xs, g, top, w, d, mat="concrete", nose=None, about=None):
    """solid river piers up to one height"""
    for k, x in enumerate(xs):
        y0 = min(foot(g, x, w / 2), top - 2.5); plan = cutwater_plan(w, d, nose or w * .4, "round")
        B.add(f"{name} {k + 1}", prism(plan, top - y0, [at1(x, y0, 0)]), mat, about if k == 0 else None)

def approaches(B, xe, xend, dy, dep, width, g, every=45.0, mat="concrete", beams=(-.34, 0, .34)):
    """plate girders on twin columns from the arch's ends out to the banks, abutments there"""
    for s in (-1, 1):
        a, b = (xe if isinstance(xe, tuple) else (-xe, xe))[s > 0], (xend if isinstance(xend, tuple) else (-xend, xend))[s > 0]; L = abs(b - a); n = max(1, round(L / every))
        i_girders(B, f"approach girders {s + 2}", min(a, b), max(a, b), dy - dep, 2.6, [width * f for f in beams])
        for k in range(1, n):
            x = a + s * L * k / n; f = foot(g, x, 2.0)
            if dy - dep - 2.6 - f > 3: pier_column(B, f"approach pier {s + 2} {k}", x, f, dy - dep - 2.55, "twin", w=2.4, d=2.4, gap=width * .55, cap=(1.8, 3.0, width * .85), mat=mat)
        abutment(B, f"abutment {s + 2}", b, s, dy - dep - 2.6, width, g=g, mat=mat)


# ================================================================ ARCHES THROUGH THEIR DECKS
@bridge
def fort_pitt_bridge():
    B = begin("fort-pitt-bridge", "Fort Pitt Bridge", "1959-today", "United States", {"steel": paint(["#d9a81e", "#c89916", "#e7b934", "#a47c12"]), "stone": "granite"}, {"main span": 228.6, "length": 367.9, "clearance": 14.4})
    DY = 24.5; A = 114.3; XE = 184.0; W = 26.0; g = shore(B, -XE, XE, DY, 90.0, 70.0, about="the Monongahela at Pittsburgh: Mount Washington to the south (-x), the Point to the north (+x)")
    half_through(B, g, span=2 * A, foot_y=17.5, crown=64.0, dc=6.5, ds=7.5, zt=14.4, dy=DY, width=W, n=22, sizes={"chords": 1.2, "web": .7, "bracing": .5}, x0=-XE - 20, x1=XE + 20, deck_dep=1.2,
                 about="the ARCH: two trussed bowstrings, the first bridge of its kind designed by computer")
    B.add("lower deck", box(2 * XE, W - 1.0, .9, [at1(0, DY - 7.6, 0)]), "road", "the LOWER DECK: the other way's four lanes, under the first")
    B.add("ties", box(2 * A, 1.3, 2.4, [at1(0, DY - 8.6, z) for z in (-14.4, 14.4)]), "steel", "the TIES that hold the arch's feet together")
    B.add("deck posts", bars([[x, DY - 7.0, z, x, DY - 1.0, z] for x in [-XE + 2 * XE * k / 36 for k in range(37)] for z in (-12.2, 12.2)], .5), "steel")
    piers(B, "pier", [-A, A], g, 14.0, 9.0, 36.0, "stone", about="the river piers")
    B.add("bearings", box(3.0, 2.2, 3.0, [at1(s * A, 13.0, z) for s in (-1, 1) for z in (-14.4, 14.4)]), "steel")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DY - 8.6, W, g=g, mat="stone")
    in_order(B, "ties", "arch", "hangers", "cross girders", "lower deck", "deck")
    finish(B, "FORT PITT BRIDGE, Pittsburgh, over the Monongahela at the Point, George Richardson, 1956-59: SOURCED -- span 750 ft (228.6 m), 1,207 ft in all, 47 ft clearance, two decks. WELL KNOWN: the city's yellow, a trussed bowstring arch with "
           "one road over the other; from the tunnel one comes out upon the skyline all at once. ESTIMATED: the arch's rise and depth, the decks' levels and width, the piers. NOT BUILT: the ramps, the tunnel.", 64, 420)

@bridge
def qingchuan_bridge():
    B = begin("qingchuan-bridge", "Qingchuan Bridge", "2000-today", "China", {"steel": paint(RED)}, {"main span": 280, "length": 989.75})
    DY = 19.0; A = 140.0; XE = 190.0; g = shore(B, -XE, XE, DY, 90.0, 70.0, about="the Han at Wuhan, a little over its mouth: Hanyang (-x), Hankou (+x)")
    half_through(B, g, span=280, foot_y=14.0, crown=70.0, dc=5.0, ds=5.0, zt=11.6, dy=DY, width=20.5, n=34, sizes={"chords": 1.1, "web": .5, "bracing": .45}, x0=-XE - 20, x1=XE + 20, deck_dep=1.6, walks=2.5,
                 about="the ARCH: two ribs of four steel tubes each, filled with concrete")
    B.add("ties", box(280, .9, 1.4, [at1(0, DY - 3.0, z) for z in (-11.6, 11.6)]), "steel", "the ties, steel ropes in a box under the deck's edges")
    piers(B, "pier", [-A, A], g, 11.4, 8.0, 32.0); B.add("bearings", box(4.5, 3.6, 2.4, [at1(s * A, 11.3, z) for s in (-1, 1) for z in (-11.6, 11.6)]), "concrete")
    approaches(B, A, XE, DY, 1.6, 20.5, g, 30.0); in_order(B, "arch", "hangers", "cross girders", "ties", "deck")
    finish(B, "QINGCHUAN BRIDGE, Wuhan, over the mouth of the Han beside the Qingchuan pavilion, 1997-2000: SOURCED -- span 280 m, 989.75 m in all. WELL KNOWN: the 'rainbow bridge', one red trussed arch over the whole river, seen from the Yellow Crane "
           "Tower's side. ESTIMATED: the rise (56 m, a fifth of the span), the deck's level and width, the ribs' depth. NOT BUILT: the approach viaducts.", 70, 420)

@bridge
def wushan_yangtze_bridge():
    B = begin("wushan-yangtze-bridge", "Wushan Yangtze River Bridge", "2005-today", "China", {"steel": paint(RED), "ground": {"pattern": "materials/grass", "palette": "andes-slope"}}, {"main span": 460, "length": 612, "arch": 130, "deck width": 19})
    DY = 72.0; A = 230.0; XE = 306.0
    g = site(B, -XE - 130, XE + 130, [(-XE - 130, DY + 40), (-XE - 10, DY - .3), (-XE, DY - .3), (-A - 12, 16), (-A + 22, 4), (-A + 45, -1.5), (A - 45, -1.5), (A - 22, 4), (A + 12, 16), (XE, DY - .3), (XE + 10, DY - .3), (XE + 130, DY + 40)], 130.0,
             rock=.8, wobble=6.0, z_profile=lambda x, z, y: min(y, DY - .3) if abs(z) < 24 else min(y, DY - .3) + max(0, y - DY) * min(1, (abs(z) - 24) / 40), about="the mouth of the Wu Gorge, steep to the Yangtze")
    half_through(B, g, span=460, foot_y=9.0, crown=136.0, dc=7.0, ds=14.0, zt=11.0, dy=DY, width=19.0, n=40, sizes={"chords": 1.5, "web": .7, "bracing": .55}, x0=-XE - 14, x1=XE + 14, deck_dep=1.5, about="the ARCH: two ribs of steel tubes filled with concrete, 130 m high, the longest of their kind when built")
    for s in (-1, 1): B.add(f"springing {s + 2}", box(22.0, 34.0, 24.0, [at1(s * (A + 5.0), foot(g, s * (A + 5), 11.0) - 4.0, 0)]), "concrete", "the blocks the arch springs from, in the rock" if s < 0 else None)
    approaches(B, A - 12, XE, DY, 1.5, 19.0, g, 28.0); in_order(B, "arch", "hangers", "cross girders", "deck")
    finish(B, "WUSHAN YANGTZE RIVER BRIDGE, at the mouth of the Wu Gorge, 2001-05: SOURCED -- span 460 m (492 m between the springings in another count), 612 m in all, the arch 130 m high, the roadway 19 m. WELL KNOWN: a red arch before the "
           "gorge's rock, the deck at half its height; the Three Gorges reservoir has risen under it. ESTIMATED: the deck's level over the full reservoir, the ribs' depth, the slopes. NOT BUILT: the gorge itself beyond.", 136, 760)

@bridge
def pentele_bridge():
    B = begin("pentele-bridge", "Pentele Bridge", "2007-today", "Hungary", {"steel": "bridge-white"}, {"main span": 308, "length": 1682, "arch over the road": 47.6, "deck width": 41})
    DY = 17.0; A = 153.9; XE = 214.0; W = 40.0; g = shore(B, -XE, XE, DY, 100.0, 80.0, about="the Danube at Dunaujvaros (-x)")
    half_through(B, g, span=2 * A, foot_y=DY - 1.6, crown=DY + 47.0, dc=3.8, ds=4.4, zt=8.0, z_spread=14.2, dy=DY, width=W, n=30, rib="box", sizes=1.0, x0=-XE - 20, x1=XE + 20, deck_dep=1.4, in_plane=True,
                 about="the ARCH: a basket handle, two white boxes leaning 16.5 degrees toward each other")
    B.add("arch ties", box(2.0, 2 * 10.5, 1.8, [at1(x, DY + 46.4 - 48.6 * (x / A) ** 2, 0) for x in (-60, -36, -12, 12, 36, 60)]), "steel", "the boxes that tie the two ribs, high over the road")
    B.add("ties", box(2 * A + 3, 1.6, 3.4, [at1(0, DY - 3.6, z) for z in (-22.2, 22.2)]), "steel", "the tie girders along the deck's edges")
    piers(B, "pier", [-A, A], g, DY - 3.4, 6.0, 48.0); approaches(B, A, XE, DY, 1.4, W, g, 36.0, beams=(-.4, -.13, .13, .4)); in_order(B, "ties", "arch", "hangers", "cross girders", "deck")
    finish(B, "PENTELE BRIDGE, over the Danube between Dunaujvaros (-x) and Dunavecse (+x), 2004-07: SOURCED -- the tied arch 307.8 m, 1,682 m in all, the arches 47.6 m over the road and leaning 16.5 degrees, 41 m wide with its paths. WELL KNOWN: a basket handle, "
           "one of the longest of its kind, floated in whole. ESTIMATED: the ribs' boxes, the deck's level. NOT BUILT: the viaducts over the flood plain (the land rises instead), the paths outside the arches.", 64, 480)

@bridge
def apollo_bridge():
    B = begin("apollo-bridge", "Apollo Bridge", "2005-today", "Slovakia", {"steel": "bridge-white", "steel2": "erasmus-blue"}, {"main span": 231, "length": 517.5})
    DY = 16.0; A = 115.0; XL, XR = -292.0, 185.0; W = 28.0; g = shore(B, XL, XR, DY, 90.0, 70.0, about="the Danube at Bratislava: the left bank (-x), Petrzalka's woods (+x)")
    half_through(B, g, span=2 * A, foot_y=DY - 1.2, crown=DY + 36.0, dc=2.6, ds=3.2, zt=6.0, z_spread=10.0, dy=DY, width=W, n=24, rib="box", sizes=.75, x0=XL - 20, x1=XR + 20, deck_dep=1.4, in_plane=True,
                 about="the ARCH: two slender white boxes leaning together, set nearer the right bank, out of the bridge's middle")
    B.add("arch ties", box(1.3, 2 * 7.2, 1.2, [at1(x, DY + 35.4 - 37.2 * (x / A) ** 2, 0) for x in (-45, -27, -9, 9, 27, 45)]), "steel")
    B.add("ties", box(XR - XL, 1.2, 2.8, [at1((XL + XR) / 2, DY - 3.8, z) for z in (-16.0, 16.0)]), "steel2", "the girders along both edges, which are the arch's ties")
    B.add("footways", box(XR - XL, 3.0, .4, [at1((XL + XR) / 2, DY - 1.0, s * 18.0) for s in (-1, 1)]), "walk", "the paths outside the arch")
    piers(B, "pier", [-A - 122.0, -A - 61.0, -A, A], g, DY - 3.6, 5.0, 36.0)
    for s, x in ((-1, XL), (1, XR)): abutment(B, f"abutment {s + 2}", x, s, DY - 3.8, W + 8, g=g, mat="concrete")
    in_order(B, "ties", "arch", "hangers", "cross girders", "deck", "footways")
    finish(B, "MOST APOLLO, Bratislava, over the Danube, Miroslav Mat'ascik, 2003-05: SOURCED -- the arch 231 m, 517.5 m in all; built on the left bank and turned over the river onto a pier 40 m from the right bank. WELL KNOWN: a low white basket handle out of the "
           "middle, blue girders under it. ESTIMATED: the arch's rise (36 m), the other spans, the width. NOT BUILT: the slight bend of its ends, railings of the outer paths.", 52, 560)

@bridge
def fremont_bridge():
    B = begin("fremont-bridge", "Fremont Bridge", "1973-today", "United States", {"steel": "bridge-white", "flag": paint(["#3a4a7c", "#b0343a", "#e6e6e2", "#2e3b66"])}, {"main span": 382.5, "length": 656.5, "height": 116})
    DY = 62.0; A = 191.3; XE = 328.0; W = 21.0; ZT = 11.6; g = shore(B, -XE, XE, DY, 110.0, 90.0, about="the Willamette at Portland, the docks along it")
    half_through(B, g, span=2 * A, foot_y=17.0, crown=114.0, dc=1.9, ds=3.2, zt=ZT, dy=DY, width=W, n=36, rib="box", sizes=.7, x0=-XE - 30, x1=XE + 30, deck_dep=1.4, about="the ARCH: two slender steel boxes that pass the decks' ends and go down to the river piers")
    R = lambda x: 17.0 + 97.0 * (1 - (x / A) ** 2)
    B.add("arch struts", box(1.0, 2 * ZT, 1.4, [at1(x, R(x) - .7, 0) for x in [-110 + 20.0 * k for k in range(12)]]), "steel")
    B.add("tie girders", box(2 * XE, 1.3, 5.5, [at1(0, DY - 7.6, z) for z in (-ZT, ZT)]), "steel", "the TIE GIRDERS, 5.5 m deep, one each side, the two roads over and under")
    B.add("lower deck", box(2 * XE, W, .9, [at1(0, DY - 7.4, 0)]), "road", "the LOWER DECK, four lanes the other way")
    T = Lines()
    for s in (-1, 1):
        # outside the piers the arch goes on as half of another, up to the girders, and both halves are braced
        side = lambda x: 17.0 + (DY - 8.0 - 17.0) * (1 - (1 - min(1, max(0, (abs(x) - A) / 112.0))) ** 2)
        xs = [s * (A + 14.0 * k) for k in range(9)]; inn = [s * (A - 14.0 * k) for k in range(5)]
        for z in (-ZT, ZT):
            for a, b in zip(xs, xs[1:]): T.add("ribs", [a, side(a), z], [b, side(b), z])
            for k, x in enumerate(xs[:-1]): T.add("posts", [x, side(x), z], [x, DY - 7.4, z]); T.add("posts", [x, side(x), z], [xs[k + 1], DY - 7.4, z])
            for k, x in enumerate(inn[1:]): T.add("posts", [x, R(x), z], [inn[k], DY - 7.4, z])
        for x in xs[:-1]: T.add("struts", [x, side(x), -ZT], [x, side(x), ZT])
        pier_column(B, f"end pier {s + 2}", s * (A + 112.0), foot(g, s * (A + 112.0), 3), DY - 7.5, "twin", w=3.6, d=3.6, gap=2 * ZT, cap=(2.4, 4.4, 2 * ZT + 4))
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 7.6, W + 4, g=g, mat="concrete")
    T.flush(B, "side arms", {"ribs": 2.0, "posts": .9, "struts": .9}, "steel", "the side arms, the arch's other halves")
    B.add("river piers", box(12.0, 32.0, 19.0, [at1(s * A, -2.0, 0) for s in (-1, 1)]), "concrete")
    B.add("flagpoles", {"type": "column", "radius": .18, "height": 15.0, "sides": 8, "at": [at1(0, 114.4, z) for z in (-ZT, ZT)]}, "steel", "the two flags on the crown, a country's and a state's, on 15 m poles")
    B.add("flags", box(7.6, .08, 4.6, [at1(3.8, 124.6, z) for z in (-ZT, ZT)], cantilever=True), "flag")
    in_order(B, "side arms", "tie girders", "lower deck", "arch", "hangers", "cross girders", "deck", "flagpoles", "flags")
    finish(B, "FREMONT BRIDGE, Portland, Oregon, over the Willamette, 1968-73: SOURCED -- main span 1,255 ft (382.5 m), 2,154 ft in all, 381 ft high, a tie girder 18 ft deep, two decks of four lanes; its middle was lifted 170 ft in one piece. WELL KNOWN: the thinnest of white arches, two flags on "
           "its crown. ESTIMATED: the decks' level, the boxes' size, the side arms' line. NOT BUILT: the ramps.", 116, 760)

@bridge
def caiyuanba_bridge():
    B = begin("caiyuanba-bridge", "Caiyuanba Bridge", "2007-today", "China", {"steel": paint(RED), "steel2": "bridge-grey", **WHITE}, {"main span": 420, "length": 800, "deck width": 36.5})
    DY = 56.0; TR = 11.0; A = 210.0; AT = 160.0; XE = 312.0; W = 30.5; low = DY - 1.1 - TR; g = shore(B, -XE, XE, DY, 110.0, 90.0, about="the Yangtze at Chongqing: the old town (-x), Nan'an (+x)")
    half_through(B, g, span=2 * AT, foot_y=DY - 3.0, crown=DY + 54.0, dc=3.0, ds=3.0, zt=9.0, z_spread=12.5, dy=DY, width=W, n=28, rib="box", sizes=1.1, x0=-XE - 30, x1=XE + 30, deck_dep=1.1, in_plane=True, about="the ARCH: two thin red boxes leaning together, springing from the tips of the piers' arms")
    B.add("arch ties", box(1.6, 2 * 10.6, 1.6, [at1(x, DY + 53.2 - 57.0 * (x / AT) ** 2, 0) for x in (-70, -42, -14, 14, 42, 70)]), "steel")
    T = Lines(); truss_span(T, -XE + 1, XE - 1, 52, low, TR, 12.6, "warren-v", inclined=False)
    T.flush(B, "deck truss", {"chords": 1.1, "web": .7, "floor beams": .6, "bracing": .3}, "steel2", "the TRUSS, 11 m deep: six lanes on it, the monorail's two tracks inside")
    for s in (-1, 1):
        x = s * A; y0 = foot(g, x, 9.0); up = max(0, g(x)); n2 = "right" if s > 0 else "left"
        B.add(f"{n2} footing", box(24.0, 50.0, 9.0 + up - y0, [at1(x, y0, 0)]), "concrete")
        for sz in (-1, 1):
            yj = 9 + up + 5
            for d, tip, nm in ((-s, s * (AT - 2), "arch arm"), (s, s * (A + 50), "shore arm")):
                top = DY - .6 if nm == "arch arm" else low + .1
                B.add(f"{n2} {nm} {sz + 2}", leg_loft([(8.9 + up, x + d * 3.0, sz * 15.0, 5.0, 3.2), (top, tip, sz * (21.0 if nm == "arch arm" else 15.0), 3.4, 2.2)]), "concrete", "the Y-SHAPED PIERS: an arm to the arch, an arm to the shore" if s < 0 and sz < 0 and nm == "arch arm" else None)
        B.add(f"{n2} arm beams", box(4.0, 32.0, 3.0, [at1(s * (A + 47.5), low - 3.0, 0)]), "concrete"); B.add(f"{n2} tip beam", box(4.0, 40.0, 3.0, [at1(s * (AT + 12.0), low - 3.0, 0)]), "concrete")
        abutment(B, f"{n2} abutment", s * XE, s, low, W, g=g, mat="concrete")
    in_order(B, "deck truss", "arch", "hangers", "cross girders", "deck")
    finish(B, "CAIYUANBA BRIDGE, Chongqing, over the Yangtze, T. Y. Lin, 2003-07: SOURCED -- main span 420 m, 800 m the bridge, 36.5 m wide; six lanes over two tracks. WELL KNOWN: a thin red arch lifted out of white Y-shaped piers, which shorten it by a quarter. ESTIMATED: the steel arch "
           "(320 m between the arms' tips), its rise (56 m), the side spans (102 m), the truss's depth, the deck's level. NOT BUILT: the monorail, the paths outside, the approaches.", 110, 760)


# ================================================================ CONTINUOUS TRUSSES
@bridge
def silver_jubilee_bridge():
    B = begin("silver-jubilee-bridge", "Silver Jubilee Bridge", "1961-today", "England", {"steel": paint(["#a3c4b2", "#94b5a3", "#b5d2c2", "#7b9a89"]), "stone2": "granite"}, {"main span": 330, "length": 482, "height": 86.9, "deck width": 16.5})
    DY = 29.0; XE = 241.0; g = shore(B, -XE, XE, DY, 100.0, 80.0, about="the Runcorn Gap of the Mersey: Runcorn (-x), Widnes (+x)")
    arc = lambda c, e: lambda x: e + (c - e) * (1 - min(1, abs(x) / 165) ** 2)
    yt = smooth(mirrored([(0, 86.5), (55, 80.5), (110, 62.0), (165, DY + 15.0), (205, DY + 8.5), (241, DY + 8.0)]))
    yb = smooth(mirrored([(0, 78.5), (55, 71.0), (110, 47.5), (165, 8.5), (190, 19.0), (241, DY - 2.4)]))
    chorded(B, "arch", -XE, XE, 50, yb, yt, (-8.9, 8.9), DY, 1.2, {"chords": 1.1, "web": .55, "bracing": .4}, "the ARCH and its side spans in one truss, its top chord sweeping down over the piers and out again")
    deck(B, "deck", -XE - 30, XE + 30, DY, 16.4, depth=1.2, walks=1.8, rail="iron", lamp=40.0); piers(B, "pier", [-165, 165], g, 7.4, 12.0, 30.0, "stone2", about="the piers, the estuary on one side, the Ship Canal on the other")
    B.add("bearings", box(3.4, 2.4, 1.8, [at1(x, 6.9, z) for x in (-165, 165) for z in (-8.9, 8.9)]), "steel")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DY - 2.9, 20.0, g=g, mat="concrete")
    in_order(B, "arch", "deck")
    finish(B, "SILVER JUBILEE BRIDGE (Runcorn-Widnes Bridge), over the Mersey and the Manchester Ship Canal, Mott, Hay and Anderson, 1956-61: SOURCED -- main arch 330 m, 482 m in all, 285 ft high, the roadway and its walks 16.5 m, a light green. WELL KNOWN: the arch's truss runs on over the "
           "piers into the side spans, Sydney's lesson in a softer line; the old railway bridge beside it. ESTIMATED: the chords' lines, the road's level. NOT BUILT: the railway bridge, the viaducts.", 87, 560)

@bridge
def hernando_de_soto_bridge():
    B = begin("hernando-de-soto-bridge", "Hernando de Soto Bridge", "1973-today", "United States", {"steel": paint(["#a9bab0", "#9aaca1", "#b9c8bf", "#7d8f84"])}, {"main spans": (274.3, 274.3), "length": 2875, "deck width": 27.4, "clearance": 33.2})
    DY = 38.0; S = 274.3; XE = 410.0; g = shore(B, -XE, XE, DY, 110.0, 90.0, about="the Mississippi at Memphis: Arkansas (-x), Tennessee (+x)")
    u = lambda x: 1 - (2 * ((abs(x) % S) / S) - 1) ** 2
    for s, nm in ((-1, "west"), (1, "east")):
        chorded(B, f"{nm} arch", min(0, s * S) + .6, max(0, s * S) - .6, 22, lambda x: DY - 1.9 + 41.0 * u(x), lambda x: DY + 12.0 + 38.0 * u(x), (-15.0, 15.0), DY, 1.2, {"chords": 1.2, "web": .6, "bracing": .5}, "two equal ARCHES side by side, a great M over the river" if s < 0 else None, pattern="pratt")
    B.add("ties", box(2 * S, 1.3, 2.2, [at1(0, DY - 3.1, z) for z in (-15.0, 15.0)]), "steel", "the tie girders (one cracked in 2021 and shut the road for a summer)")
    deck(B, "deck", -XE - 30, XE + 30, DY, 27.4, depth=1.2, rail="mesh", rail_h=1.2, lamp=50.0); piers(B, "pier", [-S, 0, S], g, DY - 3.0, 8.0, 38.0, about="the piers")
    approaches(B, S, XE, DY, 1.2, 27.4, g, 46.0); in_order(B, "ties", "west arch", "east arch", "deck")
    finish(B, "HERNANDO DE SOTO BRIDGE, Memphis, over the Mississippi, 1967-73: SOURCED -- two arch spans of 900 ft (274.3 m), 9,432 ft in all, 90 ft wide, 109 ft clearance. WELL KNOWN: the 'M bridge', two trussed arches side by side with upright end posts, lit at night. ESTIMATED: the arches' rise and depth, the "
           "road's level. NOT BUILT: the viaducts over the flood plain (the land rises instead).", 88, 900)

@bridge
def dashengguan_bridge():
    B = begin("dashengguan-bridge", "Dashengguan Yangtze River Bridge", "2011-today", "China", {"steel": "erasmus-blue"}, {"main spans": (336, 336), "side spans": (108, 192), "length": 1615})
    DY = 44.0; XE = 636.0; Z = 15.0; g = shore(B, -XE, XE, DY, 130.0, 110.0, about="the Yangtze at Nanjing")
    yt = smooth(mirrored([(0, DY + 17.0), (40, DY + 24.0), (104, DY + 50.0), (168, DY + 62.0), (232, DY + 50.0), (296, DY + 24.0), (336, DY + 17.0), (400, DY + 15.0), (636, DY + 15.0)]))
    yb = smooth(mirrored([(0, 20.5), (40, DY + .5), (104, DY + 37.0), (168, DY + 50.0), (232, DY + 37.0), (296, DY + .5), (336, 20.5), (372, DY - 4.6), (400, DY - 2.9), (636, DY - 2.9)]))
    chorded(B, "trusses", -XE, XE, 106, yb, yt, (-Z, 0, Z), DY, 1.6, {"chords": 1.3, "web": .8, "bracing": .5}, "two ARCHES and their side spans, one truss of three planes, 1,272 m long", clear=8.0)
    deck(B, "deck", -XE - 30, XE + 30, DY, 2 * Z - 1.8, depth=1.6, rail="iron", track_z=[-10.2, -5.0, 5.0, 10.2], mat="concrete")
    piers(B, "main pier", [-336, 0, 336], g, 19.0, 15.0, 46.0, about="the piers"); piers(B, "side pier", [-528, 528], g, DY - 4.4, 7.0, 36.0)
    B.add("bearings", box(4.0, 3.0, 2.2, [at1(x, 18.6, z) for x in (-336, 0, 336) for z in (-Z, 0, Z)] + [at1(x, DY - 4.8, z) for x in (-528, 528) for z in (-Z, 0, Z)]), "steel")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DY - 3.4, 32.0, g=g, mat="concrete")
    in_order(B, "trusses", "deck")
    finish(B, "DASHENGGUAN YANGTZE RIVER BRIDGE, Nanjing, the railway bridge of the Beijing-Shanghai high-speed line, 2006-11: SOURCED -- two arch spans of 336 m, side spans of 108 and 192 m, 1,615 m the steel bridge, three planes of trusses, six tracks at up to 300 km/h. WELL KNOWN: a pale blue wave of "
           "steel over the river. ESTIMATED: the arches' rise and depth, the rails' level. NOT BUILT: the metro's two tracks outside the trusses (four tracks here), the smaller spans at the ends.", 106, 1400)

@bridge
def ikitsuki_bridge():
    B = begin("ikitsuki-bridge", "Ikitsuki Bridge", "1991-today", "Japan", {"steel": "akashi-grey", "concrete": paint(["#b98a68", "#a87b5b", "#c99a78", "#8c654a"])}, {"main span": 400, "deck width": 6.5})
    DY = 33.0; XE = 400.0; g = shore(B, -XE, XE, DY, 110.0, 90.0, about="the Tatsunoseto strait between Hirado (-x) and Ikitsuki (+x)")
    yt = smooth(mirrored([(0, DY + 12.0), (70, DY + 15.0), (150, DY + 29.0), (200, DY + 39.0), (250, DY + 28.0), (330, DY + 13.0), (400, DY + 10.0)]))
    chorded(B, "truss", -XE, XE, 64, lambda x: DY - 1.9, yt, (-5.2, 5.2), DY, 1.0, {"chords": .9, "web": .5, "bracing": .35}, "the longest CONTINUOUS TRUSS in the world, deep over its two piers and shallow between", clear=6.0)
    deck(B, "deck", -XE - 30, XE + 30, DY, 8.6, depth=1.0, walks=1.0, rail="iron", lamp=None); piers(B, "pier", [-200, 200], g, DY - 2.6, 10.0, 18.0, about="the two river piers")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DY - 2.4, 14.0, g=g, mat="concrete")
    B.add("bearings", box(3.0, 1.8, .9, [at1(x, DY - 2.7, z) for x in (-200, 200) for z in (-5.2, 5.2)]), "steel"); in_order(B, "truss", "deck")
    finish(B, "IKITSUKI BRIDGE, Nagasaki, between Hirado and Ikitsuki island, 1983-91: SOURCED -- main span 400 m, the longest continuous truss of the world, a roadway of 6.5 m. WELL KNOWN: pale steel rising to a peak over each pier, a narrow island road through it, in a strait of whales and hidden Christians. "
           "ESTIMATED: side spans 200 m, the truss's depth (12 to 41 m), the road's level.", 72, 900)

@bridge
def hart_bridge():
    B = begin("hart-bridge", "Hart Bridge", "1967-today", "United States", {"steel": "bridge-green"}, {"main span": 331.6, "length": 1171.7, "deck width": 19.7, "clearance": 42.9})
    DY = 50.0; P = 165.8; XE = 330.0; g = shore(B, -XE, XE, DY, 110.0, 90.0, about="the St. Johns at Jacksonville")
    yt = smooth(mirrored([(0, DY + 42.0), (60, DY + 36.0), (115, DY + 14.0), (P - 12, DY - 1.7), (P + 20, DY - 1.7), (330, DY - 1.7)]))
    yb = smooth(mirrored([(0, DY + 30.0), (55, DY + 22.5), (105, DY - 4.0), (P, DY - 31.0), (215, DY - 17.0), (330, DY - 11.0)]))
    chorded(B, "truss", -XE, XE, 54, yb, yt, (-10.6, 10.6), DY, 1.2, {"chords": 1.1, "web": .6, "bracing": .4}, "the TRUSS: under the road ashore, through it and high over it in mid-river, the road hung from it there")
    deck(B, "deck", -XE - 30, XE + 30, DY, 19.7, depth=1.2, rail="iron", lamp=50.0); piers(B, "pier", [-P, P], g, DY - 32.5, 9.0, 30.0, about="the river piers")
    B.add("bearings", box(3.0, 2.4, 1.6, [at1(x, DY - 32.7, z) for x in (-P, P) for z in (-10.6, 10.6)]), "steel"); piers(B, "side pier", [-XE + 2, XE - 2], g, DY - 11.4, 4.0, 26.0)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DY - 11.4, 24.0, g=g, mat="concrete")
    in_order(B, "truss", "deck")
    finish(B, "HART BRIDGE, Jacksonville, Florida, over the St. Johns River, 1965-67: SOURCED -- main span 331.6 m, 1,171.7 m in all, 19.7 m wide, 42.9 m clearance. WELL KNOWN: 'the Green Monster', a cantilevered truss whose middle rises over the road like an arch and carries it on hangers. ESTIMATED: the chords' "
           "lines, side spans of 164 m (the rest of the trusses left out). NOT BUILT: the approaches.", 92, 760)

@bridge
def tokyo_gate_bridge():
    B = begin("tokyo-gate-bridge", "Tokyo Gate Bridge", "2012-today", "Japan", {"steel": "bridge-white", **WHITE}, {"main span": 440, "side spans": 160, "length": 2618, "height": 87.8, "deck width": 21})
    DY = 61.0; P = 220.0; XE = 380.0; g = shore(B, -XE, XE, DY, 120.0, 100.0, about="the sea lane into Tokyo's harbour, landfill on both sides")
    flat, low = DY - 1.3, DY - 7.0
    yt = lambda x: interp(mirrored([(0, flat), (78, flat), (P - 26, 87.6), (P + 26, 87.6), (P + 108, flat), (XE, flat)]), x); yb = lambda x: interp(mirrored([(0, low), (78, low), (P - 30, DY - 24.0), (P, DY - 31.0), (P + 30, DY - 24.0), (P + 108, low), (XE, low)]), x)
    chorded(B, "trusses", -XE, XE, 58, yb, yt, (-12.4, 12.4), DY, .9, {"chords": 1.5, "web": .9, "bracing": .5}, "the two 'DINOSAURS': trusses deep under the road and high over it at the piers, meeting head to head in a slim box", pattern="warren", clear=6.0)
    deck(B, "deck", -XE - 30, XE + 30, DY, 21.0, depth=.9, walks=3.0, rail="mesh", rail_h=1.5, lamp=40.0); piers(B, "pier", [-P, P], g, DY - 32.4, 16.0, 36.0, about="the piers, kept low for the ships"); piers(B, "end pier", [-XE + 3, XE - 3], g, low - .6, 6.0, 28.0)
    B.add("bearings", box(4.0, 3.0, 1.8, [at1(x, DY - 32.6, z) for x in (-P, P) for z in (-12.4, 12.4)]), "steel")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, low - .6, 28.0, g=g, mat="concrete")
    in_order(B, "trusses", "deck")
    finish(B, "TOKYO GATE BRIDGE, over the harbour's sea lane between two landfill islands, 2002-12: SOURCED -- main span 440 m, side spans 160 m, 2,618 m in all with the approaches, 87.8 m high, 21 m wide. WELL KNOWN: two white trusses like dinosaurs facing each other: no tower could be built, for the planes of Haneda fly over "
           "it, and no lower road, for the ships pass under. ESTIMATED: the trusses' outline, the road's level. NOT BUILT: the approach viaducts and the lift towers.", 88, 900)


# ================================================================ ARCHES UNDER THEIR DECKS, TALL PIERS
@bridge
def shuangbao_bridge():
    B = begin("shuangbao-bridge", "Shuangbao Bridge", "2024-today", "China", {"steel": paint(RED), **WHITE}, {"main spans": (405, 405), "length": 1620, "deck over the valley": 320, "deck width": 32})
    DY = 320.0; S = 405.0; XE = 500.0; RISE = 72.0; GT = DY - .5; YS = GT - 4.0 - RISE - 5.0
    prof = [(-XE - 120, DY - .3), (-XE, DY - .3), (-S - 14, YS + 4), (-S + 20, YS - 8), (-210, 120), (-90, YS - 60), (-16, YS - 2), (16, YS - 2), (80, 130), (165, 30), (188, -1.5), (214, -1.5), (238, 30), (320, 130), (S - 20, YS - 8), (S + 14, YS + 4), (XE, DY - .3), (XE + 120, DY - .3)]
    g = site(B, -XE - 120, XE + 120, prof, 240.0, cell=10.0, wobble=12.0, rock=.8, about="two ravines and the spur between them, in the hills of Chongqing")
    xs = [-XE + 25.0 * k for k in range(1, 40)]; cols = {}
    for k, xa in enumerate((-S, 0.0)):
        yb, yt = arch_ribs(B, f"arch {k + 1}", xa + 3, xa + S - 3, YS, RISE, 7.0, 12.0, 12.0, kind="truss", n=34, mat="steel", sizes={"chords": 1.3, "web": .6, "bracing": .5}, about="two ARCHES in a row, the longest such pair in the world: red trusses of steel tubes filled with concrete" if k == 0 else None)
        for x in xs:
            if xa + 8 < x < xa + S - 8 and GT - 3.0 - yt(x) > 1.0: cols[x] = yt(x) - .5
    for x in xs:
        y0 = cols.get(x, None if -S + 8 < x < S - 8 and abs(x) > 8 else (YS + 6.0 if abs(x) < 8 else foot(g, x, 2.0) - 12.0))
        if y0 is not None and GT - 3.0 - y0 > (.8 if x in cols else 14.0): pier_column(B, f"column {int(x)}", x, y0, GT - 2.95, "twin", w=2.0, d=2.6, gap=24.0, cap=(1.5, 2.6, 29.0))
    for x in (-S, 0.0, S): B.add(f"springing {int(x)}", box(24.0, 36.0, YS + 7.0 - foot(g, x, 12.0) + 4.0, [at1(x, foot(g, x, 12.0) - 4.0, 0)]), "concrete", "the blocks the arches spring from; the middle one stands on the spur" if x < 0 else None)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, GT - 3.0, 32.0, g=g, mat="concrete")
    i_girders(B, "girders", -XE, XE, GT, 3.0, [-13.5, -8, -2.7, 2.7, 8, 13.5], mat="concrete", flange=1.4, web=.5); deck(B, "deck", -XE - 20, XE + 20, DY, 32.0, depth=.5, rail="parapet", lamp=None)
    in_order(B, "arch", "column", "girders", "deck")
    finish(B, "SHUANGBAO BRIDGE, Chongqing, on the Wulong expressway, 2020-24: SOURCED -- two arches of 405 m one after the other, 1,620 m in all, the road 320 m over the valley, two carriageways of 16 m; the Gustav Lindenthal Medal of 2025. WELL KNOWN: two red bows under a pale road, springing from one block on the spur between two "
           "ravines. ESTIMATED: the arches' rise (72 m) and depth, the columns' spacing, the ground. NOT BUILT: the approach spans beyond 95 m a side.", 320, 1150)

@bridge
def italia_viaduct():
    B = begin("italia-viaduct", "Italia Viaduct", "1974-today", "Italy", {"steel": paint(["#7c4a38", "#6e4131", "#8d5744", "#573226"]), "concrete": "gg-concrete"}, {"length": 1120, "height": 260, "main span": 175})
    DY = 260.0; GT = DY - .25; XE = 560.0; W = 20.0
    ST = [-XE, -515, -470, -425, -380, -335, -290, -245, -200, -87.5 - 125.0 + 12.5, -87.5, 87.5, 212.5, 257.5, 302.5, 347.5, 392.5, 437.5, 482.5, XE]; ST = sorted(set(ST))
    prof = gentle([(-XE - 120, DY - .3), (-XE - 4, DY - .3), (-470, 210), (-230, 165), (-120, 60), (-30, -1.5), (-6, -1.5), (60, 30), (212, 150), (420, 215), (XE + 4, DY - .3), (XE + 120, DY - .3)], 1.5)
    g = site(B, -XE - 120, XE + 120, prof, 200.0, cell=10.0, wobble=10.0, rock=.85, about="the gorge of the Lao in Calabria")
    box_girder(B, "steel girder", [(-212.5, GT, 6.0), (-87.5, GT, 8.0), (0, GT, 6.0), (87.5, GT, 8.0), (212.5, GT, 6.0)], 11.0, about="the steel girder of the three middle spans, 175 m the longest")
    for s in (-1, 1): box_girder(B, f"girder {s + 2}", [(min(s * 212.4, s * (XE + 4)), GT, 3.0), (max(s * 212.4, s * (XE + 4)), GT, 3.0)], 11.0, mat="concrete")
    for i, x in enumerate(ST[1:-1]):
        y0 = foot(g, x, 6.0); tall = abs(x) < 100; top = GT - (8.0 if tall else 6.0 if abs(x) < 213 else 3.0); H = top - y0
        B.add(f"pier {i + 1}", leg_loft([(y0, x, 0, 2.6 + H * .012, 5.5 + H * .012), (top + .05, x, 0, 2.6, 5.5)]), "concrete", "the PIERS, plain hollow shafts, the tallest in the gorge" if i == 0 else None)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * (XE - 2), s, GT - 3.0, W, g=g, mat="concrete", depth=12.0)
    deck(B, "deck", -XE - 14, XE + 14, DY, W, depth=.3, rail="iron", lamp=None, about="the motorway to Reggio, four lanes"); in_order(B, "girder", "steel girder", "deck")
    finish(B, "VIADOTTO ITALIA, Laino Borgo, Calabria, on the motorway from Salerno to Reggio, 1964-74: SOURCED -- 1,120 m long, 260 m over the Lao, the highest bridge of Europe until Millau; main span 175 m. WELL KNOWN: a rust-brown girder on bare shafts over a limestone gorge. ESTIMATED: the other spans "
           "(125 m beside it, 45 m ashore), the girders' depth, the gorge's profile. NOT BUILT: the southern part's new piers of 2015.", 260, 1250)


if __name__ == "__main__":
    ensure_setup(); bad = []
    for k, fn in BRIDGES.items():
        if not sys.argv[1:] or any(w in k for w in sys.argv[1:]):
            try: fn()
            except ValueError as e: bad.append(k); print(k, "FAILED:", e)
    if bad: sys.exit(1)
