"""FIVE MONUMENTS OF THE OPEN AIR (2027-01-01):
#   lions-mound        Waterloo, 1820-26: a cone of earth, a stair straight up it, a lion
#   prato-della-valle  Padua, 1775: an island in a ring of water, 78 statues on its banks
#   deutsches-eck      Koblenz, 1897 (again 1993): the emperor on horseback where the Mosel meets the Rhine
#   niederwald         over Ruedesheim, 1883: Germania and her watch on the Rhine
#   cadiz-cortes       Cadiz, 1912-29: the monument to the constitution of 1812
    python3 code/tools/archgen/monuments_west.py [name ...]
MEASURED and ESTIMATED stand over each; outlines from OpenStreetMap (ODbL)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from greatchurch import _figure
from kit import r4, at
from monument import Site, add_patterns, box, rails
from meshkit import Mesh
from stairs import flight_foot
from statuary import statue, FACE_PZ
from lettering import raised
from precinct import Grounds, crowd, FLOWERS, GOLD, GRAVEL, GREEN, IRON, LAWN
from relief import band, relief
PI, Q = math.pi, math.pi / 2
VERDIGRIS = ("materials/hammered", ["#5f8f80", "#6d9c8c", "#4f7d70", "#7dab9a"])
GRASS = {"color": "#6a8a42", "accent": "#55743a", "pat": "plain"}
STONE = lambda *p, pal="limestone": {"parts": list(p), "pattern": "stone/ashlar", "palette": pal}
flow = lambda at_, **d: {"type": "marker", "role": "flow", "at": [[r4(v) for v in q] for q in at_], "data": d}
comp = lambda use, params, pl: {"type": "component", "use": f"components/{use}", "params": params, "at": pl}


def steps(A, nm, foot, toward, w, h, rise=.17, run=.3, **k):
    """a flight h high from the middle of its foot; where its top edge is"""
    L = math.dist(foot, toward); d = ((toward[0] - foot[0]) / L, (toward[1] - foot[1]) / L); n = math.ceil(h / rise - 1e-6); x, z, y = flight_foot(foot, d, w)
    A(nm, {"type": "flight", "steps": n, "run": run, "top": h, "width": w, "landing": 0, "at": [at(x, k.pop("y0", 0), z, y)], **{a: b for a, b in k.items() if a != "about"}}, about=k.get("about")); return foot[0] + d[0] * n * run, foot[1] + d[1] * n * run


# MEASURED (Wikipedia): 43 m high, 169 m across, 520 m round, 226 steps; the lion 4.45 m high and 4.5 long, 28 tonnes of cast iron; the Panorama 35 m across and 15 m high under a cone (Franz van Ophem, 1911-12).
# ESTIMATED: the platform, the pedestal, the Panorama's bays and porch, where it stands beside the stair.
def lions_mound():
    S = Grounds("lions-mound", "Lion's Mound, Waterloo"); A = S.D.add; R, H, T, n = 84.5, 40.7, 6.6, 226; cx, cz = 36.0, R + 13
    S.put("ground", {"type": "prism", "plan": {"points": [[-98, -98], [-98, 134], [98, 134], [98, -98]]}, "height": .3, "flatRoof": True, "walked": True, "at": [at(0, -.3, 0)]}, LAWN, "the field of Waterloo, in grass")
    M = Mesh(); M.lathe([(R + (T - R) * k / 8, .01 + H * k / 8) for k in range(9)], 72)
    S.put("mound", M.part(walked=True), ("materials/grass", ["#5f7d3b", "#6b8a42", "#54713a", "#7d9a4e"]), "THE MOUND: 300,000 cubic metres of the battlefield itself, carried up in baskets: 'they have spoiled my battlefield', said Wellington")
    S.gravel("paths", [(-60, R + 3, 14, R + 8), (-4, R + 8, 4, 121), (-98, 121, 98, 127), (cx - 3, 120, cx + 3, 121)], about="the forecourt, the way from it and the lane past the Panorama")
    battle(); mound_stair(S, R, H, T, n); mound_top(S, H, T); panorama(S, cx, cz, 17.5)
    S.hedge("hedges", [(5, R + 9, 6.2, 120), (-6.2, R + 9, -5, 120)]); S.grow("limes", "linden", [(-11, R + 14 + 9 * i) for i in range(3)] + [(s * x, 131) for s in (-1, 1) for x in (12, 24, 36, 48, 60, 72, 84)] + [(x, R + 13) for x in (-24, -36, -48, 72, 84)], 12, "limes along the way")
    S.things("benches", "modern/street/bench", [(-7.6, 0, R + 14 + 9 * i, 0) for i in range(3)]); S.things("lamps", "modern/street/heritage-lamp", [(s * 4.6, 0, z, 0) for s in (-1, 1) for z in (R + 11, R + 30)] + [(x, 0, 128, 0) for x in (-60, -30, 15, 60)])
    S.write("THE LION'S MOUND, Waterloo, Belgium (Charles Vander Straeten, 1820-26), which the king of the Netherlands had thrown up where his son, the Prince of Orange, was hit by a musket ball on 18 June 1815. One climbs it for the whole field at a glance; at its foot stands the white rotunda of the Panorama, where Louis Dumoulin's painted battle hangs all round one. +z the stair, north. "
            "MEASURED (Wikipedia): 43 m high, 169 m across, 226 steps, the lion 4.45 m high; the Panorama 35 m across, 15 m high; (OpenStreetMap, ODbL) where it stands beside the stair. ESTIMATED: the platform, the pedestal, the Panorama's bays. CHANGED: the painting is much simplified. NOT BUILT: the Memorial of 2015, wholly under the ground. (code/tools/archgen/monuments_west.py)",
            [{"parts": ["lion"], "pattern": "materials/hammered", "palette": ["#3f4643", "#4a524e", "#353b39", "#59625d"]}], {"color": "#b3aea2", "accent": "#98938a", "pat": "ashlar"},
            era="1826-today", region="Belgium (Waterloo)", facts={"height": {"value": 43, "src": "Wikipedia"}, "diameter": {"value": 169, "src": "Wikipedia"}, "steps": {"value": 226, "src": "Wikipedia"}, "panorama": {"value": 35, "src": "Wikipedia"}})


def mound_stair(S, R, H, T, n):
    """the stair up the cone between stone kerbs, an iron rail on either side"""
    run = (R - T) / n; x, z, y = flight_foot((0, R + .15), (0, -1), 2.4); up = lambda q: max(0, (R + .15 - q) * H / (R - T)); blue = ("stone/ashlar", "msm-granite")
    S.put("stair", {"type": "flight", "steps": n, "run": r4(run), "top": H, "width": 2.4, "landing": 0, "at": [at(x, 0, z, y)]}, blue, "THE STAIR, 226 steps without a turn"); K, b = Mesh(), []
    for s in (-1, 1):
        K.rings([[(s * 1.4 + e, up(q) + v, q) for e, v in ((-.18, -.6), (.18, -.6), (.18, .28), (-.18, .28))] for q in (R + .4, T + .2)]); Q = [T + .4 + (R - T - .4) * i / 44 for i in range(45)]
        b += [[s * 1.4, up(a) + 1.1, a, s * 1.4, up(c) + 1.1, c] for a, c in zip(Q, Q[1:])] + [[s * 1.4, up(q) + .2, q, s * 1.4, up(q) + 1.1, q] for q in Q]
    S.put("stair kerbs", K.part(), blue); S.put("stair rails", {**rails(b, .03), "cantilever": True}, IRON, "a handrail on either side")


def mound_top(S, H, T):
    """the look-out, and the lion on its pedestal"""
    S.put("platform", {"type": "prism", "plan": {"sides": 24, "radius": T + .1}, "height": .5, "flatRoof": True, "railing": False, "walked": True, "at": [at(0, H - .47, 0)]}, ("floors/flagstones", "granite")); a0 = 1.5 / T; b = []
    P = [(6.3 * math.sin(a), 6.3 * math.cos(a)) for a in [a0 + (2 * PI - 2 * a0) * i / 40 for i in range(41)]]
    for i, (x, z) in enumerate(P): b.append([x, H - .02, z, x, H + 1.05, z]); b += [[x, y, z, P[i + 1][0], y, P[i + 1][1]] for y in (H + .3, H + .66, H + 1.02) if i < 40]
    S.put("railing", rails(b, .03), IRON, "the rail round the look-out"); S.put("pedestal", Mesh().box(0, 0, 4.4, 6.4, H - .02, H + .5).box(0, 0, 3.6, 5.6, H + .48, H + 1.0).box(0, 0, 2.9, 4.9, H + .98, H + 3.4).box(0, 0, 3.3, 5.3, H + 3.38, H + 3.75).part(), ("stone/ashlar", ["#8f9aa0", "#818c92", "#9da7ac", "#6f7a80"]), "its pedestal of blue stone")
    S.put("date", raised("XVIII·JUNI·MDCCCXV", .24, H + 2.1, 2.47, 2.6), GOLD, "18 June 1815"); S.D.add("lion", comp("standing-lion", {"S": 4.5, "baseH": .35}, [at(0, H + 3.73, 0)]), about="THE LION (Jean-Louis Van Geel), 28 tonnes of cast iron, one paw on the globe, looking toward France")


def panorama(S, cx, cz, R):
    """a white drum of sixteen bays, blind arches between pilasters over a rusticated foot, a porch of four columns to the north, a cone for a roof with a glass ring that lights the picture"""
    white, trim, n = ("stone/plaster", "plaster-white"), ("stone/ashlar fine", "limestone"), 16; p = lambda r, a, y=0: at(cx + r * math.sin(a), y, cz + r * math.cos(a), a); bays = [2 * PI * i / n for i in range(n)]; turn = lambda prof, k=64: Mesh().lathe(prof, k, cx, cz).part()
    S.put("panorama", {"type": "enclosure", "plan": {"sides": n, "radius": r4(R / math.cos(PI / n))}, "thickness": .6, "height": 11.4, "interior": True, "glass": False, "openings": [], "faces": {"0": [{"at": 0, "width": 2.2, "sill": 0, "springing": 3.6, "head": {"profile": "flat"}}]}, "at": [at(cx, 0, cz, -PI / n)]}, white, "THE PANORAMA (Franz van Ophem, 1911-12): inside hangs the battle, 110 m round and 12 m high", surface="wall", side="out")
    S.rules.insert(0, {"parts": ["panorama"], "side": "in", "surface": "wall", "pattern": "painted/waterloo", "align": "part", "_about": "the painted round"})
    ringy = lambda a, b, y0, y1, k=64: Mesh().rings([[(cx + r * math.sin(2 * PI * i / k), y, cz + r * math.cos(2 * PI * i / k)) for i in range(k)] for r, y in ((a, y0), (b, y0), (b, y1), (a, y1))], loop=True)
    M = ringy(R - .1, R + .55, 10.2, 10.75); M2 = ringy(R - .1, R + .95, 10.73, 11.15); M.put([v for v in M2.V], M2.F); S.put("panorama cornice", M.part(), trim); S.put("panorama parapet", ringy(R - .1, R + .4, 11.13, 12.1).part(), white)
    S.put("panorama pilasters", Mesh().box(0, 0, 1.15, .7, 0, .9).box(0, 0, .9, .5, .88, 9.5).box(0, 0, 1.2, .66, 9.48, 10.22).part(at=[p((R + .05) / math.cos(PI / n), a + PI / n) for a in bays]), trim)
    F = Mesh()
    for s in (-1, 1): F.box(s * 1.9, 0, .32, .3, 1.5, 6.4)
    F.rings([[(r * math.cos(t), 6.4 + r * math.sin(t), z) for r, z in ((1.74, -.15), (2.06, -.15), (2.06, .15), (1.74, .15))] for t in [PI * i / 10 for i in range(11)]]); F.box(0, 0, 4.6, .36, 1.1, 1.5)
    S.put("panorama blind arches", F.part(at=[p(R + .05, a) for a in bays[1:]]), trim, "blind arches, a bay each"); S.put("panorama fields", Mesh().plate([(-1.75, 1.45), (1.75, 1.45)] + [(1.75 * math.cos(t), 6.4 + 1.75 * math.sin(t)) for t in [PI * i / 10 for i in range(11)]], -.1, .04).part(at=[p(R + .01, a) for a in bays[1:]]), ("stone/plaster", "ivory"))
    zinc = ("roofs/sheet metal", ["#8d979c", "#7f898e", "#9ba5a9", "#6d767b"]); S.put("panorama roof", turn([(R - .1, 11.3), (R - .1, 11.6), (5.2, 13.9), (.02, 13.9), (.02, 13.6), (5.0, 13.6), (R - .8, 11.3)]), zinc, "the cone of its roof")
    S.put("panorama skylight", turn([(4.9, 13.85), (4.9, 14.6), (.02, 15.6)], 24), "#a9bcc4"); stage(S, cx, cz, R); porch(S, cx, cz + R)


def battle():
    """the painted round as a tile 28 m wide: a sky with smoke, the ridges, the squares of infantry in red and blue, the cavalry between"""
    hill = lambda y, a, col, k: {"shape": "spline", "points": [[-14.5, -6.5], *[[-14 + 3.5 * i, r4(y + a * math.sin(i * PI / 4 * k))] for i in range(9)], [14.5, -6.5]], "fill": col}; L = [{"shape": "rect", "w": 28.2, "h": 7.4, "at": [0, 3.0], "fill": "#a9b7bd"}, {"shape": "rect", "w": 28.2, "h": 2.2, "at": [0, .1], "fill": "#d8cba8", "alpha": .7}]
    L += [{"shape": "circle", "r": r, "at": [[x, y] for x, y in pts], "fill": "#d9d4c6", "alpha": .35} for r, pts in ((1.1, ((-9, .6), (-7.6, 1.2), (4, .8), (5.4, 1.5), (11, .5))), (.7, ((-10.4, .3), (-6.4, .5), (2.8, .4), (6.6, .7), (12.2, .9))))] + [hill(-.5, .25, "#8d9a76", 2), hill(-1.5, .35, "#7f8a52", 1)]
    for y, col, n, s in ((-1.35, "#8e2f2a", 9, .16), (-1.9, "#34466e", 8, .2), (-2.6, "#a33a30", 7, .27), (-3.3, "#2f4068", 6, .34)): L += [{"shape": "rect", "w": r4(s * 7), "h": r4(s * 1.9), "at": [[r4(-13 + 26 * i / n + y), r4(y + .1 * (i % 3))] for i in range(n)], "fill": col}, {"shape": "rect", "w": r4(s * 7), "h": r4(s * .5), "at": [[r4(-13 + 26 * i / n + y), r4(y + .1 * (i % 3) + s * 1.3)] for i in range(n)], "fill": "#22201e"}]
    L += [hill(-3.9, .3, "#8a7d45", 1), *[{"shape": "circle", "r": r, "at": [[r4(-12.6 + 3.6 * i + dx), r4(-4.15 + dy)] for i in range(8)], "fill": c} for r, dx, dy, c in ((.34, 0, 0, "#4a3020"), (.3, .42, .05, "#4a3020"), (.17, .8, .42, "#3a2618"), (.2, .2, .55, "#8e2f2a"), (.11, .2, .85, "#c9a27e"))], hill(-4.9, .2, "#6c6336", 2)]
    add_patterns("painted", {"waterloo": {"size": [28, 12.4], "palette": ["#a9b7bd", "#8a7d45"], "res": 1024, "ground": 0, "_about": "the painted round of the Waterloo Panorama (Louis Dumoulin, 1912), much simplified: smoke over the ridges, squares of red and blue, cavalry", "layers": L}})


def stage(S, cx, cz, R):
    """the look-out in the middle of the round, as in every panorama: one stands on a mound of boards and the picture begins where the false ground ends"""
    S.put("panorama floor", {"type": "prism", "plan": {"sides": 32, "radius": R - .5}, "height": .1, "walked": True, "flatRoof": True, "at": [at(cx, -.04, cz)]}, ("timber/planks", "oak")); S.put("panorama stage", {"type": "prism", "plan": {"sides": 20, "radius": 5.0}, "height": .6, "walked": True, "railing": False, "flatRoof": True, "at": [at(cx, 0, cz)]}, ("timber/planks", "oak"))
    S.put("panorama stage step", {"type": "prism", "plan": {"sides": 20, "radius": 5.4}, "height": .32, "walked": True, "railing": False, "flatRoof": True, "at": [at(cx, 0, cz)]}, ("timber/planks", "oak"))


def porch(S, x, z):
    """the porch of the Panorama, looking north to the lane: four Tuscan columns, a gable, its name; beside it the low house where one pays"""
    trim = ("stone/ashlar fine", "limestone"); S.put("porch floor", box(9.4, 4.4, .14, [at(x, 0, z + 2.2)], walked=True), ("floors/flagstones", "granite"))
    S.put("porch columns", {"type": "colonnade", "order": "tuscan", "count": 1, "spacing": 1, "columnR": .34, "height": 5.4, "sides": 16, "at": [at(x + v, .13, z + 3.6) for v in (-3.9, -1.7, 1.7, 3.9)]}, trim)
    S.put("porch beam", Mesh().box(x, z + 1.75, 9.0, 4.5, 5.5, 6.5).box(x, z + 1.9, 9.5, 4.8, 6.48, 6.8).part(), trim); S.put("porch gable", Mesh().plate([(-4.7, 0), (4.7, 0), (0, 1.8)], z - .4, z + 4.2, x, 6.78).part(), trim)
    S.put("porch name", raised("PANORAMA", .5, 5.74, z + 4.03, 5.2, x), "#3c3a36"); S.leaf("bronze", x, .12, z - .2, 0, 2.2, 3.5); hx, hz = x + 21.5, z - 8
    S.put("ticket house", {"type": "enclosure", "plan": {"rect": [10, 7]}, "thickness": .35, "height": 4.2, "interior": True, "openings": [], "faces": {"0": [{"at": a, "width": w, "sill": s, "springing": h, "head": {"profile": "flat"}, **({"glass": False} if not s else {})} for a, w, s, h in ((-3.2, 1.3, .9, 2.9), (0, 1.5, 0, 2.5), (3.2, 1.3, .9, 2.9))]}, "at": [at(hx, 0, hz)]}, ("stone/plaster", "plaster-white"))
    S.put("ticket house cornice", Mesh().box(hx, hz, 10.5, 7.5, 4.18, 4.5).part(), trim); S.put("ticket house roof", Mesh().rings([[(hx + a * 5.2, 4.48, hz + b * 3.7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(hx + a * 2.6, 6.4, hz + b * .1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]).part(), ("roofs/slate", "slate")); S.leaves("classical", "ticket house")


def ring_pts(a, b, n, k0=0.0):
    """n points evenly along an ellipse, with the outward yaw at each"""
    N = 2880; P = [(a * math.sin(2 * PI * i / N), b * math.cos(2 * PI * i / N)) for i in range(N + 1)]; s = [0]
    for p, q in zip(P, P[1:]): s.append(s[-1] + math.dist(p, q))
    out, i = [], 0
    for k in range(n):
        t = s[-1] * ((k + k0) % n) / n; i = next(j for j in range(N) if s[j + 1] >= t); x, z = P[i]; out.append((x, z, math.atan2(x / a ** 2, z / b ** 2)))
    return out, s[-1]


# MEASURED (OpenStreetMap; Wikipedia): the island 190 by 116 m, its canal's outer bank 213 by 139, four bridges, 78 statues, the whole square 90,000 m2. ESTIMATED: water's depth, pedestals, bridges, obelisks. CHANGED: the outer ring's 38 statues are plain robed figures (fifty carved ones at most in a building).
def worthy(k, h=2.45):
    """a carved man of Padua, `h` tall, facing +z: 0-2 greatchurch.py's prophet with a scroll, bishop with a staff, saint; 3 a captain in boots and cloak, his hand on the sword; 4 an orator with a book, one arm out"""
    if k < 3: M = _figure(k)
    else:
        M = Mesh(); el = lambda x, z, rx, rz, y, n=10: [(x + rx * math.cos(2 * PI * i / n), y, z + rz * math.sin(2 * PI * i / n)) for i in range(n)]; limb = lambda *P: M.rings([el(x, z, r, r * .9, y, 6) for x, y, z, r in P])
        if k == 3: limb((.075, 0, .05, .05), (.07, .26, .03, .042), (.05, .52, 0, .066)); limb((-.08, 0, -.02, .05), (-.07, .26, -.01, .042), (-.05, .52, 0, .066)); M.rings([el(0, 0, .15, .11, .44), el(0, 0, .12, .09, .58), el(0, 0, .155, .095, .78), el(0, 0, .06, .05, .84)]); M.rings([el(0, -.1, .17, .03, .1), el(0, -.09, .16, .035, .5), el(0, -.05, .13, .05, .82)]); limb((.2, .28, -.16, .01), (.14, .56, .1, .012)); M.rings([el(0, 0, .115, .1, .965), el(0, 0, .05, .05, 1.03)])
        else: M.rings([el(0, 0, .17, .13, 0), el(.01, 0, .13, .1, .34), el(-.01, 0, .12, .085, .58), el(0, 0, .15, .09, .78), el(0, 0, .06, .05, .84)]); M.box(-.14, .17, .11, .04, .56, .7)
        M.rings([el(0, 0, .045, .045, .83), el(0, .006, .062, .07, .9), el(0, .004, .062, .07, .945), el(0, 0, .02, .02, 1.0)]); limb((-.15, .78, 0, .036), (-.19, .62, .02, .036), (-.1, .6, .14, .03))
        limb((.15, .78, 0, .036), *([(.2, .6, 0, .034), (.14, .56, .1, .03)] if k == 3 else [(.25, .68, .1, .034), (.3, .8, .24, .028)]))
    M.V = [(x * h, y * h, z * h) for x, y, z in M.V]; return M


def prato():
    S = Grounds("prato-della-valle", "Prato della Valle, Padua"); A = S.D.add; ai, bi, ao, bo = 95.0, 57.8, 106.8, 69.6; EL = lambda a, b, y, n=144: [(a * math.sin(2 * PI * i / n), y, b * math.cos(2 * PI * i / n)) for i in range(n)]
    M = Mesh(); M.rings([EL(ao + 14, bo + 14, -2.1), EL(ao + 14, bo + 14, 0), EL(ao, bo, 0), EL(ao, bo, -1.8), EL(ai, bi, -1.8), EL(ai, bi, 0), EL(8, 8, 0)], caps=True); A("ground", M.part(walked=True), about="THE ISLAND (Isola Memmia) in its ring of water, and the square round it")
    A("water", flow([(0, -.75, 0)], kind="basin", pts=[r4(v) for x, _, z in EL(ao - .05, bo - .05, 0, 96) for v in (x, z)], run=[.02, .05])); W = Mesh(); W.rings([EL(ao - .02, bo - .02, -.9), EL(ai + .02, bi + .02, -.9)], caps=False); A("canal", W.part(), about="the canal, fed by the Alicorno since the amphitheatre's stones were fished out of the marsh here")
    for s in (1, -1):                                                                # four lawns between the crossing walks
        for u in (1, -1):
            arc = [(s * (ai - 9) * math.sin(t), u * (bi - 9) * math.cos(t)) for t in [.07 + (Q - .14) * i / 20 for i in range(21)]]; p = [(s * 22 * math.sin(t), u * 22 * math.cos(t)) for t in [Q - .18 - (Q - .36) * i / 8 for i in range(9)]]; L = arc + p; L = L if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(L, L[1:] + L[:1])) < 0 else L[::-1]; A(f"lawn {('right', 'left')[s < 0]} {('front', 'back')[u < 0]}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in L]}, "height": .1, "flatRoof": True, "walked": True, "at": [at(0, -.02, 0)]})
    gap = lambda p: min(abs(p[0]), abs(p[1])) < 3.6                                   # (the bridges stand on the axes)
    inner, Li = ring_pts(ai - 1.0, bi - 1.0, 40, .5); outer, Lo = ring_pts(ao + 1.0, bo + 1.0, 40, .5)
    PED = Mesh().box(0, 0, 1.5, 1.5, 0, .35).box(0, 0, 1.15, 1.15, .33, 1.75).box(0, 0, 1.4, 1.4, 1.73, 2.0); A("pedestals", PED.part(at=[at(*p[:1], 0, *p[1:]) for p in inner + outer]), about="the pedestals along both banks")
    dress = ["roman", "gothic", "greek"]; pose = ["orator", "contrapposto", "offering", "hand on hip", "blessing", "striding"]
    for i, (x, z, y) in enumerate(inner): A(f"worthy {i + 1}", statue((x, 2.0, z), kind="man", style=dress[i % 3], pose=pose[i % 6], stone="limestone", scale=1.35, seed=20 + i, face=r4(y - Q)), about="THE WORTHIES of Padua: its bishops, captains, professors and students, Galileo and Petrarch among them" if i == 0 else None)
    for k in range(5): A(f"figures {'abcde'[k]}", worthy(k).part(at=[at(x, 2.0, z, y) for i, (x, z, y) in enumerate(outer) if i % 5 == k and i not in (13, 14)]), about="the outer bank's figures in turn: scholar, bishop, saint, captain, orator; two pedestals empty since the French broke the doges on them in 1797" if not k else None)
    for nm, a, b, P, L in (("inner", ai - 1.0, bi - 1.0, inner, Li), ("outer", ao + 1.0, bo + 1.0, outer, Lo)):
        pts, _ = ring_pts(a, b, 176, .5); seg = L / 176; A(f"{nm} kerb", box(r4(seg + .02), .42, .62, [at(x, 0, z, y) for x, z, y in pts if not gap((x, z)) and all(math.dist((x, z), p[:2]) > seg * .5 + .62 for p in P)]), about="a low wall to sit on between the pedestals" if nm == "inner" else None)
    br = [(0, (bi + bo) / 2, 0), (0, -(bi + bo) / 2, 0), ((ai + ao) / 2, 0, Q), (-(ai + ao) / 2, 0, Q)]; LB = ao - ai; A("bridges", bridge(LB + .6, 6.0), about="THE FOUR BRIDGES"); S.D.parts["bridges"]["at"] = [at(x, 0, z, y) for x, z, y in br]
    A("bridge parapets", box(.4, LB + 3.0, .95, [at(x + s * 2.9 * math.cos(y), .04, z - s * 2.9 * math.sin(y), y) for x, z, y in br for s in (-1, 1)])); ob = [(x + s * 3.0 * math.cos(y) + o * 7.9 * math.sin(y), z - s * 3.0 * math.sin(y) + o * 7.9 * math.cos(y)) for x, z, y in br for s in (-1, 1) for o in (1, -1)]
    A("obelisk feet", Mesh().box(0, 0, 1.3, 1.3, 0, .4).box(0, 0, 1.0, 1.0, .38, 1.9).box(0, 0, 1.25, 1.25, 1.88, 2.1).part(at=[at(x, 0, z) for x, z in ob])); A("obelisks", Mesh().rings([[(d * sx, y, d * sz) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for d, y in ((.38, 2.08), (.24, 6.6), (.02, 7.1))]).part(at=[at(x, 0, z) for x, z in ob[:8]]), about="obelisks at the heads of two bridges, vases at the others'"); A("vases", Mesh().lathe([(.3, 2.08), (.14, 2.3), (.4, 2.7), (.46, 3.0), (.3, 3.3), (.36, 3.42), (.1, 3.44)], 12).part(at=[at(x, 0, z) for x, z in ob[8:]]))
    A("fountain rim", {"type": "ring", "count": 36, "rOuter": 7.6, "rInner": 7.0, "height": .6, "solid": True, "place": [at(0, 0, 0)]}); A("fountain bed", {"type": "prism", "plan": {"sides": 36, "radius": 7.1}, "height": .3, "flatRoof": True, "at": [at(0, 0, 0)]}, about="the fountain in the middle, 1926"); A("fountain jets", flow([(0, .42, 0)], kind="spray", r=.1, h=6, n=7, spread=1.0, play=[3, 0, 0])); A("fountain ring", flow([(0, .42, 0)], kind="ring", r=5.6, rz=5.6, h=1.8, count=16, out=-1.6, wide=.05))
    prato_green(S, ai, bi, ao, bo)
    S.write("PRATO DELLA VALLE, Padua, one of the largest squares in Europe: a marsh over the Roman theatre, drained in 1775 by Andrea Memmo, who had an elliptical canal dug round an island and sold the places on its banks to anyone who would pay for a statue -- of a dead man with a tie to Padua, and no saint. +z the south. "
            "MEASURED (OpenStreetMap, ODbL; Wikipedia): the island 190 by 116 m, the canal 12 m wide, four bridges, 78 statues. ESTIMATED: depth, pedestals, bridges, obelisks. CHANGED: the outer bank's figures are five shapes in turn, no portraits. (code/tools/archgen/monuments_west.py)",
            [{"parts": [f"lawn {a} {b}" for a in ("right", "left") for b in ("front", "back")], **GRASS}, {"parts": ["canal"], "color": "#5d7c6c", "accent": "#4c695b", "pat": "plain"}, {"parts": ["ground"], "surface": "floor", "pattern": "floors/flagstones", "palette": "stone"}, {"parts": ["bridges"], "pattern": "stone/brick", "palette": ["#a8604a", "#b56f56", "#96523f", "#8a7a68"]}], {"color": "#dcd6c6", "accent": "#c2bba9", "pat": "ashlar"},
            era="1775-today", region="Italy (Padua)", facts={"island": {"value": "190 x 116", "src": "OpenStreetMap"}, "statues": {"value": 78, "src": "Wikipedia"}})


def prato_green(S, ai, bi, ao, bo):
    """the island's trees and gravel, its lamps and benches, the beds about the fountain, the chains and trees of the outer bank"""
    ring = lambda a, b, n, k=.5: [(a * math.sin(2 * PI * (i + k) / n), b * math.cos(2 * PI * (i + k) / n)) for i in range(n)]; face = lambda p: math.atan2(-p[0] / ai ** 2, -p[1] / bi ** 2); free = lambda p, g=5: min(abs(p[0]), abs(p[1])) > g; S.gravel("island walk", [(-ai + 9, -3.2, -22.5, 3.2), (22.5, -3.2, ai - 9, 3.2), (-3.2, -bi + 9, 3.2, -22.5), (-3.2, 22.5, 3.2, bi - 9)], about="the two walks that cross in the middle")
    S.border("fountain bed of flowers", ring(13, 13, 48), 0, 1.6, FLOWERS, 0, .34, "flowers round the fountain"); S.border("fountain hedge", ring(13.5, 13.5, 48), 0, .45, GREEN, 0, .5); S.grow("planes", "plane", [p for p in ring(ai - 20, bi - 17, 20) if free(p, 9)], 15, "planes on the island's lawns"); S.grow("limes", "linden", [p for p in ring(50, 30, 12) if free(p, 9)], 12, "limes"); S.grow("magnolias", "magnolia", [(s * 27, t * 17) for s in (-1, 1) for t in (-1, 1)], 6)
    S.things("lamps", "modern/street/heritage-lamp", [(x, 0, z, 0) for x, z in ring(ai - 6.6, bi - 6.6, 28) + ring(ao + 5, bo + 5, 32) if free((x, z), 4.5)] + [(s * 4.0, 0, t * 34, 0) for s in (-1, 1) for t in (-1, 1)] + [(s * u, 0, t * 4.0, 0) for s in (-1, 1) for t in (-1, 1) for u in (36, 62)], "iron lamps"); S.things("benches", "modern/street/bench", [(x, 0, z, face((x, z)) + PI) for x, z in ring(ai - 7.4, bi - 7.4, 36, 0) if free((x, z), 4.5)] + [(17 * math.sin(a), 0, 17 * math.cos(a), a + PI) for a in [PI / 4 * (k + .5) for k in range(8)]], "benches")


def bridge(L, w, t=.55, sag=1.35):
    """a low arched bridge along z, its deck level with the banks"""
    M = Mesh(); n = 16; P = [(-L / 2 + L * i / n, -t - sag * (2 * i / n - 1) ** 2) for i in range(n + 1)]
    for (a, ya), (b, yb) in zip(P, P[1:]): M.rings([[(-w / 2, ya, a), (w / 2, ya, a), (w / 2, yb, b), (-w / 2, yb, b)][::-1], [(-w / 2, .04, a), (w / 2, .04, a), (w / 2, .04, b), (-w / 2, .04, b)][::-1]])
    return M.part(walked=True)


# MEASURED (Wikipedia): 37 m high, the rider's group 14 m; (OpenStreetMap) its tower 18 by 15 m; 107 steps. WELL KNOWN: a stepped base of rough granite with a hall of square pillars in it, an eagle and two serpents in relief, a genius with the imperial crown beside the horse; "Nimmer wird das Reich zerstoeret, wenn ihr einig seid und treu" cut over the hall; granite bollards with lions' heads at its foot; the flags of the sixteen states and the republic down both quays; planes and lawns; the spit walled in basalt, steps down to the water at its point. ESTIMATED: all else.
def deutsches_eck():
    S = Grounds("deutsches-eck", "Deutsches Eck, Koblenz"); A = S.D.add; rough = ("stone/rusticated", ["#8f8b82", "#827e76", "#9c978d", "#6f6b64"]); fine = ("stone/ashlar", ["#9a968c", "#8d8980", "#a6a196", "#7c786f"]); spit = [(-50, -60), (-46, 0), (-37, 38), (-31, 46), (31, 46), (39, 38), (52, 0), (54, -60)]
    S.put("ground", {"type": "prism", "plan": {"points": [[x, z] for x, z in spit]}, "height": .4, "flatRoof": True, "walked": True, "at": [at(0, -.4, 0)]}, ("floors/flagstones", "granite"), "THE CORNER where the Mosel meets the Rhine")
    t1, t2, t3 = 4.2, 8.4, 12.0; S.put("terrace 1", box(44, 30, t1, [at(0, 0, -12)], walked=True), rough, "the stepped base of rough granite"); S.put("terrace 2", box(34, 17, t2 - t1, [at(0, t1, -17)], walked=True), rough)
    S.put("terrace copings", Mesh().box(0, -12, 44.5, 30.5, t1 - .5, t1 - .12).box(0, -17, 34.5, 17.5, t2 - .5, t2 - .12).part(), fine); steps(A, "stair 1", (0, 3 + .32 * 25), (0, 0), 16.0, t1, run=.32, about="the stairs up to it, 107 steps in all"); steps(A, "stair 2", (0, -8.5 + .32 * 25 - .02), (0, -20), 12.0, t2 - t1, run=.32, y0=t1)
    S.put("stair cheeks", Mesh().box(-8.9, 7.0, 1.7, 8.6, 0, 1.5).box(8.9, 7.0, 1.7, 8.6, 0, 1.5).box(-8.9, 4.4, 1.7, 3.4, 1.48, 3.1).box(8.9, 4.4, 1.7, 3.4, 1.48, 3.1).box(-6.8, -5.4, 1.5, 6.0, t1, t1 + 1.4).box(6.8, -5.4, 1.5, 6.0, t1, t1 + 1.4).part(), rough)
    rail1 = [((-21.7, -26.6), (-21.7, 2.6)), ((21.7, 2.6), (21.7, -26.6)), ((-21.4, 2.7), (-10, 2.7)), ((10, 2.7), (21.4, 2.7)), ((21.4, -26.7), (-21.4, -26.7))]; rail2 = [((-16.7, -25.1), (-16.7, -8.9)), ((16.7, -8.9), (16.7, -25.1)), ((-16.4, -8.8), (-7.6, -8.8)), ((7.6, -8.8), (16.4, -8.8)), ((16.4, -25.2), (-16.4, -25.2))]
    P = Mesh(); [P.box((a + c) / 2, (b + d) / 2, abs(c - a) + .5, abs(d - b) + .5, y - .02, y + .95) for y, L in ((t1, rail1), (t2, rail2)) for (a, b), (c, d) in L]; S.put("parapets", P.part(), fine)
    eck_tower(S, -18.0, t2, rough, fine); eck_grounds(S, spit, rough, fine)
    S.D.first(["quay", "point", "land stair"]); S.write("THE DEUTSCHES ECK, Koblenz (Bruno Schmitz, 1897): on the spit where the Mosel runs into the Rhine, and where the Teutonic knights had their first house on it, Emperor William I rides over a mountain of granite. An American shell brought him down in 1945; for 37 years only a flag stood there, a monument to unity; since 1993 he rides again. Over the hall: 'never will the realm be destroyed if you are one and true'. +z the point, downstream; the Mosel to the left, the Rhine to the right of who looks that way. "
            "MEASURED (Wikipedia): 37 m high, horse and rider 14 m; (OpenStreetMap, ODbL) the tower 18 by 15 m, the square and the point before it, the curved walk behind. ESTIMATED: terraces, hall, pillars, the trees' places. CHANGED: a strip of either river only. (code/tools/archgen/monuments_west.py)",
            [{"parts": ["stair 1", "stair 2"], "pattern": "stone/ashlar", "palette": "granite"}], {"color": "#8f8b82", "accent": "#6f6b64", "pat": "ashlar"},
            era="1897-1945, 1993-today", region="Germany (Koblenz)", facts={"height": {"value": 37, "src": "Wikipedia"}, "rider": {"value": 14, "src": "Wikipedia"}})


def eck_tower(S, zc, t2, rough, fine):
    """the hall of pillars, the words over it, the block with the eagle, the emperor and his genius"""
    S.put("hall pillars", Mesh().box(0, 0, 1.7, 1.7, 0, 5.2).box(0, 0, 2.0, 2.0, 0, .5).box(0, 0, 2.0, 2.0, 4.6, 5.2).part(at=[at(x, t2, zc + z) for x in (-5.6, -1.9, 1.9, 5.6) for z in (-5.2, 5.2)] + [at(x, t2, zc + z) for x in (-5.6, 5.6) for z in (-1.75, 1.75)]), rough, "the hall of pillars round the core"); S.put("core", box(7.4, 6.6, 5.2, [at(0, t2, zc)]), fine)
    S.leaf("bronze", 0, t2 + .02, zc + 3.34, 0, 1.6, 3.2); y = t2 + 5.18; S.put("lintel", box(13.6, 12.6, 2.2, [at(0, y, zc)]), fine); S.put("cornice", Mesh().box(0, zc, 14.0, 13.0, y + 2.18, y + 2.5).box(0, zc, 14.6, 13.6, y + 2.48, y + 2.98).part(), rough)
    for s, w, v in (("NIMMER·WIRD·DAS·REICH·ZERSTOERET", 12.6, 1.25), ("WENN·IHR·EINIG·SEID·UND·TREU", 11.0, .4)): S.put("words " + s[:4], raised(s, .48, y + v, zc + 6.32, w), GOLD, "'never will the realm be destroyed if you are one and true' (Max von Schenkendorf)" if s[0] == "N" else None)
    S.put("attic", Mesh().box(0, zc, 12.0, 11.0, y + 2.96, y + 4.6).box(0, zc, 9.6, 10.0, y + 4.58, y + 8.6).part(), rough, "the block under the horse"); S.put("attic cap", Mesh().box(0, zc, 10.6, 10.8, y + 8.58, y + 9.3).box(0, zc, 10.0, 10.3, y + 8.3, y + 8.6).part(), fine); top = y + 9.28
    S.put("eagle", Mesh().plate([(-3.4, 1.2), (-2.6, .2), (-1.1, .5), (-.5, -1.0), (0, -1.5), (.5, -1.0), (1.1, .5), (2.6, .2), (3.4, 1.2), (2.2, 1.5), (.7, 1.3), (.35, 2.1), (-.35, 2.1), (-.7, 1.3), (-2.2, 1.5)], 0, .3).part(at=[at(0, y + 6.3, zc + 4.98)]), fine, "the eagle over two serpents")
    coil = [(.5 + .42 * i, .5 * math.sin(i * 1.15)) for i in range(9)]; snake = relief(*[q for s in (1, -1) for q in band([(s * u, v) for u, v in coil], .3, .2)]); S.put("serpents", snake.part(at=[at(0, y + 5.15, zc + 5.0)]), fine)
    S.put("emperor", comp("equestrian", {"S": 5.0, "kind": "man", "style": "roman", "stone": "copper", "pose": "enthroned", "holdR": ""}, [at(-.9, top, zc)]), VERDIGRIS, "WILLIAM I on horseback, 14 m with his company, cast again in 1993 after an American shell of 1945")
    S.D.add("genius", statue((3.3, top, zc + 1.4), kind="woman", style="greek", pose="standard bearer", wings="folded", stone="copper", scale=4.6, seed=5, face=FACE_PZ, hold={"R": "items/jewelry/head/laurel-wreath"}), about="the genius who carries his crown")


def eck_grounds(S, spit, rough, fine):
    """the curved walk of pillars behind, bollards, flags, lawns and planes; then the basalt quay under all, and the rivers"""
    R = 31.0; an = [s * (1.75 + .15 * i) for s in (-1, 1) for i in range(9)]; p = lambda a, y: at(R * math.sin(a), y, -18 + R * math.cos(a), a)
    S.put("pergola pillars", Mesh().box(0, 0, 1.4, 1.4, 0, .6).box(0, 0, 1.1, 1.1, .58, 5.0).part(at=[p(a, 0) for a in an]), rough, "THE PERGOLA, a walk of pillars in a half ring behind"); S.put("pergola beams", box(4.8, 1.3, .9, [p(a, 4.98) for a in [s * (1.825 + .15 * i) for s in (-1, 1) for i in range(8)]]), fine)
    head = Mesh().box(0, 0, 1.2, 1.2, 0, .5).lathe([(.48, .48), (.44, 1.3), (.56, 1.4), (.5, 1.7), (.02, 1.95)], 16); S.put("bollards", head.part(at=[at(x, 0, z) for x, z in [(s * (11 + 3.4 * i), 12.5) for s in (-1, 1) for i in range(4)]]), rough, "thick bollards of granite, a lion's head on each"); S.D.add("lion heads", comp("fountain-mask", {"S": .5}, [at(s * (11 + 3.4 * i), .9, 12.93) for s in (-1, 1) for i in range(4)]))
    fp = [(s * (27.5 + 1.25 * i), 43 - 6.2 * i) for s in (-1, 1) for i in range(9)]; S.put("flagpoles", Mesh().lathe([(.2, 0), (.2, .3), (.09, .35), (.055, 10), (.12, 10.02), (.02, 10.2)], 8).part(at=[at(x, 0, z) for x, z in fp]), ("materials/metal", "silver"), "the flags of the sixteen states, the republic and Europe")
    cloth = [("#1c1c1e", "#c8202a", "#f0c030"), ("#1c1c1e", "#f0c030"), ("#f4f4f0", "#3a7fc4"), ("#c8202a", "#f4f4f0"), ("#2c6b3a", "#f4f4f0", "#c8202a"), ("#f4f4f0", "#2c6b3a"), ("#2a5aa8", "#f4f4f0", "#c8202a"), ("#f0c030", "#c8202a"), ("#c8202a", "#f4f4f0", "#1c1c1e")]; cols = sorted({c for f in cloth for c in f})
    for c in cols:
        M = Mesh()
        for k, (x, z) in enumerate(fp):
            f = cloth[k % 9]; q = 1.5 / len(f)
            for j, d in enumerate(f):
                if d == c: M.rings([[(x + .05 + .49 * i, v, z + .12 * math.sin(i * 1.3) + e) for e, v in ((-.012, 9.8 - q * j), (.012, 9.8 - q * j), (.012, 9.8 - q * j - q), (-.012, 9.8 - q * j - q))] for i in range(6)])
        S.put("flags " + {"#1c": "black", "#c8": "red", "#f0": "gold", "#f4": "white", "#3a": "light blue", "#2c": "green", "#2a": "blue"}[c[:3]], M.part(), c)
    S.lawn("lawns", [(s * 33 if s > 0 else -46, -52, 46 if s > 0 else -33, 2) for s in (-1, 1)]); S.lawn("point lawns", [(s * 15 - 7, 20, s * 15 + 7, 36) for s in (-1, 1)]); S.bed("point flowers", [(s * 15 - 4.5, 26, s * 15 + 4.5, 30) for s in (-1, 1)], .1, .2)
    S.grow("planes", "plane", [(s * x, z) for s in (-1, 1) for x in (36.5, 43) for z in (-46, -34, -22, -8)], 14, "planes on the lawns"); S.things("lamps", "modern/street/heritage-lamp", [(s * 25.5, 0, z, 0) for s in (-1, 1) for z in (-4, 8)] + [(s * 5, 0, z, 0) for s in (-1, 1) for z in (20, 38)]); S.things("benches", "modern/street/bench", [(s * 26.3, 0, z, PI if s > 0 else 0) for s in (-1, 1) for z in (0, 4)])
    b = []
    for (x, z), (u, w) in zip(spit, spit[1:]):
        if z == w == 46: continue
        k = .985; n = round(math.hypot(u - x, w - z) / 2.2); q = [((x + (u - x) * i / n) * k, (z + (w - z) * i / n) * k) for i in range(n + 1)]; b += [[a, 0, c, a, 1.05, c] for a, c in q] + [[*a[:1], h, a[1], e[0], h, e[1]] for a, e in zip(q, q[1:]) for h in (.55, 1.03)]
    S.put("rail", rails(b, .035), IRON, "the rail along the quays"); H, low = 3.2, 1.1; S.raise_by(H); bas = ("stone/rubble", "basalt"); wall = lambda P, e, y0, y1: Mesh().rings([[(x + (a if x > 0 else -a), y, z) for x, z in P] for y, a in ((y0, e), (y1, .25))])
    point = [(-31, 45), (-4, 100), (0, 102), (4, 100), (31, 45)]; S.put("quay", wall(spit, 1.3, -.3, H - .38).part(), bas, "the quay walls of basalt"); S.put("point", wall(point, 1.0, -.3, low).part(walked=True), ("floors/flagstones", "granite"), "THE POINT itself, a step over the water", surface="floor"); S.rules.append({"parts": ["point"], "pattern": bas[0], "palette": bas[1]})
    n = math.ceil(H / .17); steps(S.D.add, "land stair", (0, -60 - n * .34 + .02), (0, 0), 40, H, run=.34, about="the broad steps up from the town's side"); steps(S.D.add, "point stair", (0, 46.3 + .32 * 13), (0, 0), 44, H - low - .02, rise=.17, run=.32, y0=low, about="steps down to the point where the rivers meet"); S.put("point rail", rails([[s * (29.5 - 27 * i / 24), low - .1, 53 + 47 * i / 24, s * (29.5 - 27 * i / 24), low + 1.05, 53 + 47 * i / 24] for s in (-1, 1) for i in range(1, 25)] + [[s * (29.5 - 27 / 24), low + h, 53 + 47 / 24, s * 2.5, low + h, 100] for s in (-1, 1) for h in (.55, 1.03)] + [[-2.5, low + h, 100, 2.5, low + h, 100] for h in (.55, 1.03)], .035), IRON)
    out = [(-80, -60), (-76, 10), (-62, 56), (-24, 118), (24, 118), (62, 56), (76, 10), (80, -60)]; S.put("river bed", Mesh().rings([[(x, y, z) for x, z in out] for y in (-.35, -.02)]).part(), ("stone/sand", ["#5f6a58", "#54604f", "#6b7563", "#485244"]))
    for s, nm, run in ((-1, "Mosel", [.1, .5]), (1, "Rhine", [-.15, .8])): S.D.add(f"the {nm}", flow([(0, .12, 0)], kind="basin", pts=[r4(v) for x, z in [(0, 102.5)] + [(s * 4.9, 100), (s * 31.9, 47)] + [(s * (abs(x) + .9), z) for x, z in (spit[4:] if s > 0 else spit[3::-1])][:-1] + [(s * (55 if s > 0 else 51), -59.9), (s * 79.9, -59.9), (s * 75.9, 10), (s * 61.9, 56), (s * 24, 117.9), (0, 117.9)] for v in (x, z)], run=run), about=f"the {nm}")


# MEASURED (Wikipedia): 38 m high with its base, Germania 12.5 m. WELL KNOWN: she stands before her throne, the crown held up in the right hand, the sword wreathed in laurel in the left; War with his trumpet to the one side, Peace with her horn of plenty to the other; the great relief of the princes with the king on horseback, the five verses of the Watch on the Rhine under it; on the sides the soldiers' farewell and their coming home; Father Rhine handing his horn to the Moselle at the foot; below it the vineyards of Ruedesheim in terraces, behind it the wood. ESTIMATED: all divisions, the slope.
def niederwald():
    S = Grounds("niederwald", "Niederwald Monument, Rüdesheim"); h1, h2, z = 3.4, 7.0, -10.5; sand = ("stone/ashlar", ["#c9b291", "#bda583", "#d4bfa0", "#a89070"]); pale = ("stone/ashlar fine", ["#d6c4a6", "#cab694", "#dfd0b5", "#b9a582"])
    S.put("ground", box(64, 46, .4, [at(0, -.4, 1)], walked=True), GRAVEL, "the look-out over the Rhine"); S.put("terrace 1", box(44, 24, h1, [at(0, 0, -6)], walked=True), sand, "the terrace over the vineyards", surface="wall"); S.put("terrace 2", box(30, 16, h2 - h1, [at(0, h1, -9)], walked=True), sand, surface="wall")
    steps(S.D.add, "stair 1", (0, 6 + .33 * 20 - .01), (0, 0), 14, h1, run=.33); steps(S.D.add, "stair 2", (0, -1 + .31 * 22 - .01), (0, -9), 10, h2 - h1, run=.31, y0=h1)
    S.put("stair cheeks", Mesh().box(-7.7, 9.3, 1.3, 6.8, 0, 1.3).box(7.7, 9.3, 1.3, 6.8, 0, 1.3).box(-5.7, 2.4, 1.3, 7.0, h1, h1 + 1.3).box(5.7, 2.4, 1.3, 7.0, h1, h1 + 1.3).part(), pale)
    S.put("cheek globes", Mesh().lathe([(.3, 0), (.2, .25), (.5, .5), (.62, .85), (.5, 1.2), (.05, 1.45)], 14).part(at=[at(s * 7.7, 1.28, 12.0) for s in (-1, 1)] + [at(s * 5.7, h1 + 1.28, 5.1) for s in (-1, 1)]), VERDIGRIS)
    S.balustrade("balustrades", [((s * a, c), (s * b, d)) for s in (-1, 1) for a, c, b, d in ((8.6, 5.6, 21.6, 5.6), (21.6, 5.3, 21.6, -17.5))] + [((21.3, -17.6), (-21.3, -17.6))], h1, look=pale); S.balustrade("upper balustrades", [((s * 6.5, -1.3), (s * 14.6, -1.3)) for s in (-1, 1)], h2, look=pale)
    nieder_tower(S, h2, z, sand, pale); nieder_slope(S, sand)
    S.D.first(["hill"]); S.write("THE NIEDERWALD MONUMENT over Ruedesheim on the Rhine (Johannes Schilling and Karl Weissbach, 1877-83), for the founding of the German Empire and the war of 1870-71: Germania looks out over the river, and the song of the Watch on the Rhine is cut beneath her. At its unveiling a bomb meant for the emperor failed in the rain. +z the river; the vineyards fall away before it, the wood stands behind. "
            "MEASURED (Wikipedia): 38 m high, Germania 12.5 m. ESTIMATED: terraces, pedestal, the slope (the real one falls 225 m to the river). CHANGED: the reliefs' portraits are crowds of plain figures. (code/tools/archgen/monuments_west.py)",
            [{"surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone"}], {"color": "#c9b291", "accent": "#a89070", "pat": "ashlar"},
            era="1883-today", region="Germany (Rüdesheim am Rhein)", facts={"height": {"value": 38, "src": "Wikipedia"}, "Germania": {"value": 12.5, "src": "Wikipedia"}})


def nieder_tower(S, y, z, sand, pale):
    """the base with its reliefs and words, Germania before her throne, War and Peace, Rhine and Moselle"""
    B, C = Mesh(), Mesh(); [B.box(0, z, w, d, y + a - .02, y + b) for w, d, a, b in ((17.5, 11.5, 0, .9), (14.5, 9.5, .9, 7.2), (9.4, 8.2, 8.0, 9.0), (8.0, 7.0, 9.0, 15.6))]; [C.box(0, z, w, d, y + a - .02, y + b) for w, d, a, b in ((14.9, 9.9, .9, 1.4), (15.0, 9.9, 6.7, 7.2), (15.6, 10.4, 7.2, 8.0), (8.4, 7.4, 9.0, 9.5), (8.8, 7.8, 15.6, 16.4), (8.4, 7.4, 15.2, 15.6), (7.0, 6.2, 16.4, 17.4))]
    S.put("pedestal", B.part(), sand, "the base, 25 m of sandstone with the names of the battles"); S.put("pedestal mouldings", C.part(), pale); yt = y + 17.38
    S.put("throne", Mesh().box(0, z - 1.5, 3.6, 1.6, yt, yt + 4.0).box(-1.55, z - .2, .5, 1.5, yt, yt + 2.6).box(1.55, z - .2, .5, 1.5, yt, yt + 2.6).box(0, z - .6, 2.6, .5, yt, yt + 1.9).plate([(-1.8, 4.0), (-1.2, 5.0), (0, 5.5), (1.2, 5.0), (1.8, 4.0)], z - 2.2, z - .9, 0, yt - .02).part(), VERDIGRIS, "her throne, eagles on its arms")
    S.D.add("Germania", statue((0, yt, z + 1.3), kind="woman", style="greek", outfit="peplos", pose="aloft", stone="copper", scale=5.75, seed=7, face=FACE_PZ, hold={"R": "items/jewelry/head/laurel-wreath", "L": "items/weapons/longsword"}, grip={"L": "point down"}), about="GERMANIA (Johannes Schilling), 12.5 m of bronze: the crown in her raised right hand, the sword wreathed in laurel")
    for s, nm, kw, ab in ((-1, "War", dict(kind="man", style="roman", pose="calling", wings="raised"), "WAR, winged, with his trumpet"), (1, "Peace", dict(kind="woman", style="greek", pose="offering", wings="folded"), "PEACE, with her horn of plenty")):
        S.put(f"{nm}'s block", Mesh().box(s * 10.2, z + 2.2, 3.5, 3.5, y, y + .5).box(s * 10.2, z + 2.2, 3.0, 3.0, y + .48, y + 3.2).box(s * 10.2, z + 2.2, 3.4, 3.4, y + 3.18, y + 3.62).part(), pale); S.D.add(nm, statue((s * 10.2, y + 3.62, z + 2.2), stone="copper", scale=3.1, seed=30 + s, face=FACE_PZ, **kw), about=ab)
    fr = z + 4.75; S.put("relief", crowd(13.6, 3.1, 17, 2, riders=(0,), robe=.2).part(at=[at(0, y + 2.5, fr)]), VERDIGRIS, "THE GREAT RELIEF: the king on horseback among 133 princes and soldiers, life-size")
    for s, nm, ab in ((-1, "farewell", "the soldiers' farewell"), (1, "return", "their coming home")): S.put(f"{nm} relief", crowd(8.6, 2.8, 11, 4 + s, robe=.5).part(at=[at(s * 7.25, y + 2.5, z, s * Q)]), VERDIGRIS, ab)
    for i, t in enumerate(("ES·BRAUST·EIN·RUF·WIE·DONNERHALL", "LIEB·VATERLAND·MAGST·RUHIG·SEIN")): S.put(f"song {i + 1}", raised(t, .26, y + 2.02 - .42 * i, fr + .02, 9.5 - .6 * i), VERDIGRIS, "the Watch on the Rhine" if not i else None)
    for i, t in enumerate(("ZUM·ANDENKEN·AN·DIE·EINMUETHIGE", "SIEGREICHE·ERHEBUNG·DES·DEUTSCHEN", "VOLKES·UND·AN·DIE", "WIEDERAUFRICHTUNG·DES", "DEUTSCHEN·REICHES", "1870-1871")): S.put(f"dedication {i + 1}", raised(t, .25, y + 14.6 - .43 * i, z + 3.52, max(2.2, .225 * len(t))), "#5a3f22", "the words that say what it is for" if not i else None)
    S.put("eagle", Mesh().plate([(-3.2, 1.2), (-2.4, .2), (-1.0, .5), (-.4, -1.0), (0, -1.5), (.4, -1.0), (1.0, .5), (2.4, .2), (3.2, 1.2), (2.0, 1.5), (.6, 1.3), (.3, 2.1), (-.3, 2.1), (-.6, 1.3), (-2.0, 1.5)], 0, .3, k=.9).part(at=[at(0, y + 9.95, z + 3.48)]), VERDIGRIS, "the eagle under her")
    S.put("river block", Mesh().box(0, z + 7.2, 9.6, 1.9, y, y + .5).box(0, z + 7.1, 8.8, 1.5, y + .48, y + 1.1).part(), pale)
    for s, nm, k, sc in ((-1, "Father Rhine", "man", 1.9), (1, "the Moselle", "woman", 1.7)): S.D.add(nm, statue((s * 2.3, y + 1.1, z + 7.1), kind=k, style="greek", pose="reclining", stone="copper", scale=sc, seed=50 + s, face=FACE_PZ), about="FATHER RHINE hands his horn of the watch to his daughter" if s < 0 else "THE MOSELLE")
    S.things("lamps", "modern/street/heritage-lamp", [(s * x, 3.4, 4.6, 0) for s in (-1, 1) for x in (9.6, 20.4)])


def nieder_slope(S, sand):
    """the vineyards in four terraces with a stair down the middle, the wood behind and beside"""
    S.grow("wood", "oak", [(s * x, zz) for s in (-1, 1) for x, zz in ((27, -14), (29, -3), (26, 8))] + [(x, -20.4) for x in (-24, -12, 0, 12, 24)], 15, "the wood of the Niederwald"); n, dz, dh = 4, 9.0, 2.5; H = n * dh; S.raise_by(H); dry = ("stone/rubble", "fieldstone"); rows = []
    S.put("hill", Mesh().rings([[(a * x, y, b) for a, b in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for x, z0, z1, y in ((50, -38, 24.2, 0), (32.2, -22.2, 24.0, H - .38))]).part(), ("materials/grass", "lawn"), "the hill")
    for k in range(n):
        y, z0 = H - dh * (k + 1), 24 + dz * k; w = 32 + 3 * k
        S.put(f"vineyard {k + 1}", box(2 * w + 6, dz + .2, max(y, .0) + .4, [at(0, -.4, z0 + dz / 2)], walked=True), ("stone/sand", ["#8a6f52", "#7b6248", "#99805f", "#6a533c"]), surface="floor"); S.rules.append({"parts": [f"vineyard {k + 1}"], "pattern": dry[0], "palette": dry[1]})
        S.wall(f"vineyard wall {k + 1}", [(-w - 3, z0 + .25), (-2.6, z0 + .25)], dh - .1, .5, y, dry); S.wall(f"vineyard wall {k + 1} east", [(2.6, z0 + .25), (w + 3, z0 + .25)], dh - .1, .5, y, dry)
        rows += [(s * (4.2 + 2.0 * i), y, z0 + 5.6) for s in (-1, 1) for i in range(int((w - 3) / 2.0) + 1)]; steps(S.D.add, f"vineyard stair {k + 1}", (0, z0 + .3 * 15 - .01), (0, 0), 4.4, dh, rise=.17, y0=y, about="the way down through the vines" if not k else None)
    S.put("vine posts", Mesh().box(0, -2.4, .1, .1, -.1, 1.9).box(0, 0, .1, .1, -.1, 1.9).box(0, 2.4, .1, .1, -.1, 1.9).box(0, 0, .03, 5.2, .9, .94).box(0, 0, .03, 5.2, 1.6, 1.64).part(at=[at(*p) for p in rows]), ("timber/planks", "oak-grey"))
    V = Mesh(); [V.rings([[(r * math.cos(t) * .9, 1.15 + r * 1.25 * math.sin(t), c + e) for t in [2 * PI * i / 7 for i in range(7)]] for e, r in ((-.75, .18), (-.4, .42), (.1, .36), (.5, .45), (.78, .2))]) for c in (-1.7, 0, 1.7)]; S.put("vines", V.part(at=[at(*p) for p in rows]), ("materials/grass", ["#5d7d34", "#4b6a2a", "#7a9440", "#3c5622"]), "Riesling on its wires")


# WELL KNOWN (photographs): a half ring of a parliament's wall and columns with the president's empty chair, a tall square pillar of four shafts behind it carrying the book of the constitution on allegories' heads, Peace and War on horseback at the ends, Spain with the sword at the pillar's foot, groups of Agriculture and Citizenship at its sides, reliefs of the war, a stair up to all; the square a garden of lawns, hedges and palms whose walks meet before it. ESTIMATED: every measure (32 m high).
def cadiz():
    S = Grounds("cadiz-cortes", "Monument to the Constitution of 1812, Cádiz"); h, n, R, zp = 2.1, 40, 17.0, -21.5; yb = h + 2.4; white = ("stone/ashlar", "limestone"); marble = ("stone/marble", "ivory")
    S.put("ground", box(104, 104, .4, [at(0, -.4, 6)], walked=True), ("floors/flagstones", ["#cbb994", "#bfae8a", "#d6c6a4", "#a99a79"]), "the Plaza de Espana")
    half = lambda r, m=36: [[r4(r * math.cos(a)), r4(-r * math.sin(a))] for a in [PI * i / m for i in range(m + 1)]]; S.put("platform", {"type": "prism", "plan": {"points": (half(R + 3.4) + [[-(R + 3.4), 5.0], [R + 3.4, 5.0]])[::-1]}, "height": h, "flatRoof": True, "railing": False, "walked": True, "at": [at(0, 0, 0)]}, white, "the chamber of a parliament, open to the sky", surface="wall")
    steps(S.D.add, "stair", (0, 5 + .32 * 13 - .01), (0, 0), 2 * R + 4, h, run=.32); HB = list(range(11, 30)); ring = lambda **k: {"type": "ring", "count": n, "solid": True, "place": [at(0, 0, 0)], "at": HB, **k}; S.put("bench", ring(rOuter=R - .6, rInner=R - 1.5, height=.5, y=h), marble, "the deputies' bench")
    S.put("chamber wall", ring(rOuter=R + 1.6, rInner=R + .9, height=7.6, y=h), ("stone/ashlar", "travertine"), "the curved wall"); cols = [2 * PI * (i + .5) / n for i in range(11, 29)]
    S.put("columns", {"type": "colonnade", "order": "ionic", "count": 1, "spacing": 1, "columnR": .42, "height": 7.2, "sides": 20, "at": [at(R * math.sin(a), h, R * math.cos(a), a) for a in cols]}, marble, "eighteen columns along it")
    S.put("entablature", ring(rOuter=R + 1.8, rInner=R - .7, height=1.5, y=h + 7.18), white); S.put("chamber cornice", ring(rOuter=R + 2.2, rInner=R - 1.1, height=.45, y=h + 8.66), white); S.put("chamber attic", ring(rOuter=R + 1.5, rInner=R - .3, height=.8, y=h + 9.1), white)
    scene = crowd(1.9, 1.5, 4, 3).part(at=[at((R + .92) * math.sin(a), h + 1.9, (R + .92) * math.cos(a), a + PI) for a in [2 * PI * i / n for i in range(12, 29)]]); S.put("chamber reliefs", scene, marble, "the siege and the war carved between the columns")
    S.put("president's chair", Mesh().box(0, -13.6, 2.4, 1.4, h, h + .5).box(0, -13.9, 1.3, .8, h + .48, h + 1.1).box(0, -14.25, 1.3, .18, h + 1.08, h + 2.6).box(-.6, -13.9, .12, .8, h + 1.08, h + 1.6).box(.6, -13.9, .12, .8, h + 1.08, h + 1.6).part(), marble, "THE EMPTY CHAIR of the president: sovereignty is the nation's")
    S.put("chamber floor", {"type": "prism", "plan": {"points": half(R - 1.6)[::-1]}, "height": .07, "flatRoof": True, "walked": True, "railing": False, "at": [at(0, h - .02, 0)]}, ("floors/checker diagonal", "marble-bw"))
    cadiz_pillar(S, zp, yb, white, marble); cadiz_figures(S, zp, h, R, marble); cadiz_garden(S)
    S.write("THE MONUMENT TO THE CONSTITUTION OF 1812, Plaza de Espana, Cadiz (Modesto Lopez Otero and Aniceto Marinas, 1912-29). Besieged by Napoleon and with the sea at its back, Cadiz wrote Spain its first constitution, 'la Pepa', proclaimed on St Joseph's day; here is its chamber in stone, the chair empty, Spain with her sword before the pillar, and round all the palms of the square. +z the square. "
            "ESTIMATED: every measure, after photographs (some 32 m high), and the garden's beds. CHANGED: the reliefs are crowds of plain figures. (code/tools/archgen/monuments_west.py)",
            [{"surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"}], {"color": "#dbd0b8", "accent": "#bfb296", "pat": "ashlar"}, era="1929-today", region="Spain (Cádiz)", facts={})


def cadiz_pillar(S, zp, yb, white, marble):
    """the great pillar of four shafts, its foot with reliefs all round, four women on it who carry the book"""
    S.put("pylon foot", Mesh().box(0, zp, 11, 9.0, 0, yb).box(0, zp, 11.5, 9.5, 0, .5).box(0, zp, 9.0, 7.4, yb - .02, yb + 1.0).part(), white); four = [(a * 2.3, zp + b * 1.7) for a in (-1, 1) for b in (-1, 1)]; M = Mesh(); [M.box(x, z, 1.9, 1.9, yb + .98, 25.0) for x, z in four]; S.put("pylon", M.part(), ("stone/ashlar", "limestone"), "THE GREAT PILLAR, 32 m")
    S.put("pylon core", Mesh().box(0, zp, 5.2, 4.0, yb + .98, 24.4).part(), ("stone/ashlar", "travertine")); B = Mesh(); [B.box(x, z, 2.3, 2.3, a, b) for x, z in four for a, b in ((yb + .98, yb + 1.7), (23.3, 23.7), (24.2, 24.99))]; S.put("pylon mouldings", B.part(), marble)
    S.put("pylon head", Mesh().box(0, zp, 7.6, 6.4, 24.98, 26.0).box(0, zp, 8.0, 6.8, 25.5, 25.8).box(0, zp, 6.6, 5.4, 25.98, 26.8).part(), marble)
    for i, (x, z) in enumerate(((-2.0, 1.5), (2.0, 1.5), (2.0, -1.5), (-2.0, -1.5))): S.D.add(f"bearer {i + 1}", statue((x, 26.8, zp + z), kind="woman", style="greek", pose="atlas", stone="limestone", scale=2.0, seed=60 + i, face=r4(FACE_PZ + (0 if z > 0 else PI))), about="four women who carry the book" if i == 0 else None)
    S.put("book post", Mesh().lathe([(.9, 26.78), (.9, 27.3), (.5, 27.5), (.42, 30.0), (.8, 30.3), (.8, 30.52)], 16, 0, zp).part(), marble); S.put("book slab", box(5.6, 4.4, .5, [at(0, 30.5, zp)]), marble); S.put("book", Mesh().plate([(-1.7, 0), (1.7, 0), (1.65, .55), (.85, .75), (0, .55), (-.85, .75), (-1.65, .55)], zp - 1.3, zp + 1.3, 0, 30.98).part(), ("materials/hammered", "bronze"), "THE BOOK of the constitution, 1812")
    S.put("pylon scenes", crowd(7.4, 1.9, 9, 5, riders=(2.2,)).part(at=[at(0, 1.3, zp - 4.5, PI), at(5.5, 1.3, zp, Q), at(-5.5, 1.3, zp, -Q)]), marble, "reliefs of the war of independence round its foot")
    for s, t, y, w in ((.46, "CORTES", 21.2, 2.35), (.46, "1812", 20.3, 1.5)): S.put("words " + t, raised(t, s, y, zp + 2.0, w), "#5a4524")
    S.put("words below", raised("A·LAS·CORTES·DE·CADIZ", .5, yb + .2, zp + 3.72, 7.8), GOLD, "to the Cortes of Cadiz")


def cadiz_figures(S, zp, h, R, marble):
    """Spain before the pillar; Agriculture and Citizenship at its sides; Peace and War on horseback"""
    S.put("Spain's block", Mesh().box(0, -18.9 + 2.6, 3.4, 1.9, h - .02, h + 1.0).box(0, -16.3, 2.8, 1.5, h + .98, h + 2.0).part(), marble); S.D.add("Spain", statue((0, h + 2.0, -16.3), kind="woman", style="greek", pose="victor", stone="limestone", scale=2.3, seed=12, face=FACE_PZ, hold={"R": "items/weapons/longsword"}), about="SPAIN at the pillar's foot, the sword in her hand")
    for s, nm, kinds, hold in ((-1, "Agriculture", ("woman", "man", "woman"), "items/tools/sickle"), (1, "Citizenship", ("woman", "man", "man"), None)):
        S.put(nm + "'s block", Mesh().box(s * 7.6, zp, 3.4, 7.6, 0, .6).box(s * 7.4, zp, 2.6, 6.6, .58, 2.4).part(), marble)
        for i, k in enumerate(kinds): S.D.add(f"{nm} {i + 1}", statue((s * 7.4, 2.4, zp + (i - 1) * 2.1), kind=k, style="greek", pose=("offering", "orator", "hand on hip")[i], stone="limestone", scale=1.5 if i != 1 else 1.75, seed=40 + 3 * i + s, face=0 if s > 0 else PI, **({"hold": {"R": hold}} if hold and i == 0 else {})), about=f"{nm.upper()}, a group at the pillar's side" if i == 0 else None)
    S.put("horse blocks", Mesh().box(0, 0, 3.0, 5.4, 0, 3.6).box(0, 0, 3.4, 5.8, 0, .5).box(0, 0, 3.4, 5.8, 3.3, 3.62).part(at=[at(s * (R + 1.2), h, 2.1) for s in (-1, 1)]), marble); S.put("horse block scenes", crowd(4.4, 1.9, 6, 8).part(at=[at(s * (R + 1.2) + t * 1.5, h + .7, 2.1, t * Q) for s in (-1, 1) for t in (-1, 1)]), marble)
    for s, nm in ((-1, "Peace"), (1, "War")): S.put(nm, comp("equestrian", {"S": 1.7, "kind": "man", "style": "greek", "stone": "bronze", "pose": "aloft" if s < 0 else "enthroned", "holdR": ""}, [at(s * (R + 1.2), h + 3.62, 2.1)]), ("materials/hammered", "bronze"), nm.upper() + " on horseback"); S.put(f"word {nm}", raised({"Peace": "PAZ", "War": "GUERRA"}[nm], .4, h + 2.75, 4.83, 1.6, s * (R + 1.2)), GOLD)


def cadiz_garden(S):
    """the square's garden: eight plots of lawn in box hedges, flowers, palms and orange trees, lamps and benches on the walks that meet before the stair"""
    for i, (x0, z0, x1, z1) in enumerate([(s * a if s > 0 else -b, z0, s * b if s > 0 else -a, z1) for s in (1, -1) for a, b, z0, z1 in ((5, 23, 16, 32), (5, 23, 37, 53), (28, 48, 16, 32), (28, 48, 37, 53), (28, 48, -12, 10), (28, 48, -40, -18))]): S.parterre(f"plot {i + 1}", x0, z0, x1, z1)
    S.parterre("back plot", -20, -42, 20, -31); sides = [(s * x, z) for s in (-1, 1) for x in (31, 45) for z in (-36, -22, -8, 6)]
    S.grow("palms", "palm", [(s * x, z) for s in (-1, 1) for x in (8.5, 19.5) for z in (19.5, 28.5, 40.5, 49.5)] + sides, 13, "the square's date palms"); S.grow("orange trees", "citrus", [(s * x, z) for s in (-1, 1) for x in (14, 38) for z in (24, 45)] + [(s * 38, z) for s in (-1, 1) for z in (-29, -1)] + [(x, -36.5) for x in (-12, 0, 12)], 4.5)
    S.things("lamps", "modern/street/heritage-lamp", [(s * x, 0, z, 0) for s in (-1, 1) for x in (4.3, 25.5) for z in (16, 34.5, 53)]); S.things("benches", "modern/street/bench", [(s * 4.2, 0, z, 0 if s < 0 else PI) for s in (-1, 1) for z in (21, 27, 42, 48)])


ALL = {"lions-mound": lions_mound, "prato-della-valle": prato, "deutsches-eck": deutsches_eck, "niederwald": niederwald, "cadiz-cortes": cadiz}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
