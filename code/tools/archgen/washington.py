# THE THREE PRESIDENTS' MEMORIALS IN WASHINGTON (2026-12-26):
#   lincoln-memorial     Henry Bacon, 1914-1922; the statue Daniel Chester French's
#   jefferson-memorial   John Russell Pope, 1939-1943; the statue Rudulph Evans's
#   washington-monument  Robert Mills and Thomas Lincoln Casey, 1848-1884
#     python3 code/tools/archgen/washington.py [name...]
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, FLAT, wall_at
from lettering import raised
from monument import Site, box, lean, add_patterns, R, FR
from statuary import statue, FACE_PZ

Q = math.pi / 2; FT = .3048
YULE = ["#ece8df", "#ddd7ca", "#bcb5a6", "#f7f4ed"]        # Colorado Yule marble, the Lincoln Memorial's
VERMONT = ["#e9e8e4", "#d9d8d3", "#b4b3ae", "#f5f4f1"]     # Vermont's, Jefferson's
INDIANA = ["#d8cdb6", "#c9bca2", "#a99c84", "#e6ddc9"]     # Indiana limestone, the walls inside
PINK = ["#c3a79a", "#b1948a", "#92776d", "#d5bdb1"]        # pink Tennessee marble, the floors


COAT = {"outfit": {"bare": True, "hair": "short"}, "wear": ["clothes/shoes", "clothes/trousers", "clothes/dress-shirt", "clothes/waistcoat", "clothes/suit-jacket"]}   # (a statesman without his hat)


def stairs(A, name, z, w, y0, y1, run=.36, rise=.155, about=None, x=0.0):
    """steps climbing toward -z, their top edge at `z`, their middle at `x`; returns the foot's z"""
    n = max(1, round((y1 - y0) / rise)); L = n * run
    A(name, {"type": "flight", "width": r4(w), "run": run, "rise": r4((y1 - y0) / n), "base": r4(y0), "top": r4(y1), "ground": 0, "landing": 0, "railing": False, "at": [at(x + w / 2, 0, z + L, Q)]}, about=about)
    return z + L


def merged(items):
    """several raised texts as one part"""
    out = dict(items[0]); out["lines"] = [l for i in items for l in i["lines"]]; return out


def book(seed, w, h, rows, pal, about, head=.0):
    """a wall of cut text seen from the floor: its lines and words set out, not its letters"""
    G = random.Random(seed); L = [{"field": "cloud", "colors": [0, 3], "freq": .7, "amount": .45}, FR(w * .98, h * .985, .07, 0, 0, 2)]; ph = h * .86 / rows
    for i in range(rows):
        x, y = -w * .43, h * .43 - (i + .5) * ph; end = w * .43 if i % 7 != 6 else G.uniform(-.1, .3) * w
        while x < end:
            k = G.randint(2, 9)
            for _ in range(k):
                if x > end: break
                t = G.random(); u = ph * .36
                L.append(R(ph * .07, ph * .52, x, y, 1)) if t < .75 else None
                if t > .3: L.append(R(u * .62, ph * .07, x + u * .3, y + G.choice((-.23, 0, .23)) * ph, 1))
                if t > .55: L.append(R(ph * .07, ph * .52, x + u * .62, y, 1))
                x += u
            x += ph * .34
    return {"size": [w, h], "res": 1536, "palette": pal, "ground": 0, "_about": about, "layers": L}


def guerin(pal, about):
    """Jules Guerin's murals: groups in antique dress before cypresses, on gold and dusk blue"""
    G = random.Random(4); L = [{"field": "cloud", "colors": [0, 1], "freq": .35, "amount": .9}, R(18.3, .75, 0, -1.48, 5)]
    for k in range(16): x = -8.7 + k * 1.16 + G.uniform(-.2, .2); h = G.uniform(1.4, 2.6); L.append({"shape": "ellipse", "rx": .26, "ry": r4(h / 2), "at": [r4(x), r4(-1.1 + h / 2)], "fill": 2})
    for c, n in ((-6.4, 5), (-2.7, 4), (0, 7), (2.9, 4), (6.5, 5)):
        for k in range(n):
            x = c + (k - (n - 1) / 2) * .44; h = 1.45 + (.35 if c == 0 and k == 3 else 0) + G.uniform(-.1, .1); f = G.choice((3, 4, 6))
            if c == 0 and k == 3: L += [{"shape": "ellipse", "rx": .34, "ry": .95, "at": [r4(x + s * .42), .1], "rot": s * -18, "fill": 7} for s in (-1, 1)]; f = 7
            L += [{"shape": "points", "points": [[-.12, h / 2], [.12, h / 2], [.24, -h / 2], [-.24, -h / 2]], "at": [r4(x), r4(-1.3 + h / 2)], "fill": f}, {"shape": "circle", "r": .12, "at": [r4(x), r4(-1.3 + h + .1)], "fill": 8}]
    L += [FR(18.3, 3.7, .08, 0, 0, 7)]
    return {"size": [18.3, 3.7], "res": 2048, "palette": pal, "ground": 0, "_about": about, "layers": L}


# ---- THE LINCOLN MEMORIAL -------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; HABS DC-3; NPS): the colonnade's platform 57.8 by 36.1 m; 36 fluted Doric columns 13.4 m high and 2.26 thick at the
# foot (12 by 8), two more in the entrance; the whole 30 m over the ground; the granite terrace 57 by 78 m... of 14 ft (4.27 m) walls;
# inside three chambers parted by two rows of four Ionic columns 15.2 m high and 1.68 thick, the middle one 18.3 wide, 22.6 deep, 18.3 high; the
# statue 5.8 m high and as wide, on a pedestal 3.35 m high; the murals 18.3 by 3.7 m; tripods 3.4 m high on the stair's buttresses.
# Frame: +z the east, the Reflecting Pool; +x the north. ESTIMATED: how the 58 steps divide (28 to the terrace, 21 and 9 more), the attic's
# set-back, the side chambers' width (11.6 m), the wreaths' and garlands' carving (left out). The addresses' walls are texture, not legible letters.
STATES36 = "DELAWARE PENNSYLVANIA NEW·JERSEY GEORGIA CONNECTICUT MASSACHUSETTS MARYLAND SOUTH·CAROLINA NEW·HAMPSHIRE VIRGINIA NEW·YORK NORTH·CAROLINA RHODE·ISLAND VERMONT KENTUCKY TENNESSEE OHIO LOUISIANA INDIANA MISSISSIPPI ILLINOIS ALABAMA MAINE MISSOURI ARKANSAS MICHIGAN FLORIDA TEXAS IOWA WISCONSIN CALIFORNIA MINNESOTA OREGON KANSAS WEST·VIRGINIA NEVADA".split()


def lincoln():
    S = Site("lincoln-memorial", "Lincoln Memorial"); A = S.D.add
    add_patterns("panels", {
        "gettysburg address": book(7, 11.0, 9.2, 20, [INDIANA[0], "#8d7f68", INDIANA[1], INDIANA[3]], "the Gettysburg Address, cut in the south chamber's wall: its lines and words, not its letters"),
        "second inaugural": book(9, 21.0, 9.2, 22, [INDIANA[0], "#8d7f68", INDIANA[1], INDIANA[3]], "Lincoln's Second Inaugural, cut in the north chamber's wall: its lines and words, not its letters"),
        "guerin emancipation": guerin(["#7f7a63", "#a08c5e", "#33403a", "#b39a78", "#7a4a3a", "#4d4a3c", "#59696c", "#d8c58c", "#b98f70"], "Jules Guerin's Emancipation, over the Gettysburg Address: the Angel of Truth frees a slave, groups for Justice, Immortality, the Law"),
        "guerin unity": guerin(["#5f6f78", "#93886a", "#2f3d3d", "#a98d70", "#6c5a6a", "#474b46", "#7d5c44", "#d6cba4", "#b98f70"], "Jules Guerin's Unity, over the Second Inaugural: the Angel of Truth joins the hands of North and South, groups for the arts")})
    TW, TD, TH = 78.0, 57.0, 4.27                        # the terrace: long along the front
    W, L, ST = 57.8, 36.1, .42; F = TH + 3 * ST
    A("lawn", box(TW + 14, TD + 40, .1, [at(0, 0, 12)], walked=True), about="the circle's lawn")
    A("terrace", {"type": "prism", "plan": {"rect": [TW, TD]}, "height": TH - .1, "at": [at(0, .1, 0)], "walked": True, "railing": False}, about="the TERRACE in its granite retaining wall")
    A("terrace coping", {"type": "prism", "plan": {"rect": [TW + .5, TD + .5], "well": {"rect": [TW - 1.1, TD - 1.1]}}, "height": .3, "at": [at(0, TH - .3, 0)], "railing": False})
    A("crepidoma", {"type": "crepidoma", "width": W, "length": L, "steps": 3, "stepH": ST, "stepOut": .8, "at": [at(0, TH, 0)]}, about="the three great steps of the temple itself")
    sw = 39.6; zt = TD / 2
    foot = stairs(A, "great stair", zt, sw, .1, TH, about="THE GREAT STAIR up from the plaza and the Reflecting Pool: fifty-eight steps to the statue's floor in all")
    stairs(A, "upper stair", L / 2 + .0, 16.0, TH, F, run=.42, about="steps let into the temple's own")
    A("buttress heads", box(3.8, 4.2, .9, [at(s * (sw / 2 + 1.9), TH, zt - 2.1) for s in (-1, 1)]))
    for s in (-1, 1):
        A(f"buttress {'north' if s > 0 else 'south'}", {"type": "mesh", **wedge(s * (sw / 2 + 1.9), 3.8, zt, foot + .6, TH + .9)}, about="the BUTTRESSES either side of the stair" if s > 0 else None)
        A(f"tripod foot {'north' if s > 0 else 'south'}", box(2.0, 2.0, .5, [at(s * (sw / 2 + 1.9), TH + .9, zt - 1.7)]))
    tx = [at(s * (sw / 2 + 1.9), TH + 1.4, zt - 1.7) for s in (-1, 1)]
    A("tripods", {"type": "column", "radius": .42, "height": 2.35, "taper": .7, "sides": 12, "at": tx}, about="the TRIPODS on them, 3.4 m, each cut by the Piccirilli brothers from one block of pink Tennessee marble")
    A("tripod legs", {"type": "column", "radius": .15, "height": 2.5, "taper": .8, "sides": 8, "at": [at(p[0] + .72 * math.sin(a), p[1], p[2] + .72 * math.cos(a)) for p in tx for a in (0, 2.0944, 4.1888)]})
    A("tripod bowls", {"type": "loft", "axis": "y", "sides": 20, "sections": [{"s": 2.4, "a": .5, "b": .5}, {"s": 2.75, "a": .95, "b": .95}, {"s": 2.95, "a": 1.0, "b": 1.0}], "at": tx})
    # the peristyle
    D, cH, ins, eH, cc = 2.26, 13.41, 1.45, 2.55, .75
    A("peristyle", {"type": "colonnade", "plan": "peristyle", "order": "doric", "front": 12, "side": 8, "width": r4(W - 2 * ins), "length": r4(L - 2 * ins), "columnR": D / 2, "height": cH, "sides": 24,
                    "entablature": {"h": eH, "depth": 2.3, "cornice": {"h": cc, "out": .75}}, "at": [at(0, F, 0)]}, about="THE THIRTY-SIX COLUMNS, one for each state of the Union when Lincoln died, leaning a little inward in truth, upright here")
    zf, xf = L / 2 - ins + 1.15, W / 2 - ins + 1.15
    sp, sq = (W - 2 * ins) / 11, (L - 2 * ins) / 7; yn = F + cH + 1.45
    def names(ks, z, step, sx): return merged([raised(STATES36[k], h=.52, y=yn, z=z, x=r4((i - (len(ks) - 1) / 2) * step * sx), sx=sx, gap=.12, stroke=.07) for i, k in enumerate(ks)])
    A("states east", names(range(0, 12), zf + .01, sp, 1), about="the THIRTY-SIX STATES on the frieze, in the order they joined the Union")
    A("states west", names(range(18, 30), -zf - .01, sp, -1))
    turn = lambda s: (lambda x, y, z: (s * z, y, -s * x))
    A("states north", lean(names(range(12, 18), xf + .01, sq * 1.12, 1), turn(1))); A("states south", lean(names(range(30, 36), xf + .01, sq * 1.12, 1), turn(-1)))
    # the cella: three chambers
    CW, CD, T, HI = 47.0, 25.4, 1.4, 18.29
    A("cella", {"type": "enclosure", "plan": {"rect": [CW, CD]}, "thickness": T, "height": r4(HI + 1.2), "glass": False, "beam": 20,
                "faces": {"0": [op(0, 13.7, 0, 13.41, FLAT, glass=False)]}, "at": [at(0, F, 0)]}, about="the walls of the three CHAMBERS, the entrance as tall as the columns")
    A("entrance columns", {"type": "colonnade", "order": "doric", "count": 2, "spacing": 5.0, "columnR": D / 2, "height": cH, "sides": 24, "at": [at(0, F, CD / 2 - T / 2)]}, about="two more columns in the entrance")
    YC = F + cH + eH + cc
    A("ambulatory ceiling", {"type": "prism", "plan": {"rect": [r4(W - 2 * ins + .6), r4(L - 2 * ins + .6)], "well": {"rect": [r4(CW - .2), r4(CD - .2)]}}, "height": 1.4, "at": [at(0, YC - 1.5, 0)], "railing": False})
    AT = 28.9
    A("attic", {"type": "enclosure", "plan": {"rect": [CW - .4, CD - .4]}, "thickness": 1.0, "height": r4(AT - (F + HI + 1.2)), "glass": False, "at": [at(0, F + HI + 1.2, 0)]}, about="the ATTIC over them, the forty-eight states of 1922 round it")
    A("attic cornice", {"type": "prism", "plan": {"rect": [CW + .5, CD + .5], "well": {"rect": [CW - 3.0, CD - 3.0]}}, "height": .7, "at": [at(0, AT - 1.6, 0)], "railing": False})
    A("roof", box(CW - 2.2, CD - 2.2, .5, [at(0, F + HI + 1.25, 0)]), about="the skylights' roof, behind the attic")
    ze = (CW - .4) / 2; more = STATES36 + "NEBRASKA COLORADO NORTH·DAKOTA SOUTH·DAKOTA MONTANA WASHINGTON IDAHO WYOMING UTAH OKLAHOMA NEW·MEXICO ARIZONA".split()
    row = lambda ks, z, step, sx: merged([raised(more[k], h=.55, y=AT - 3.0, z=z, x=r4((i - (len(ks) - 1) / 2) * step * sx), sx=sx, gap=.1, stroke=.07) for i, k in enumerate(ks)])
    za = (CD - .4) / 2
    A("attic states east", row(range(0, 9), za + .01, 5.05, 1)); A("attic states west", row(range(24, 33), -za - .01, 5.05, -1))
    A("attic states north", lean(row(range(12, 17), ze + .01, 4.75, 1), turn(1))); A("attic states south", lean(row(range(36, 41), ze + .01, 4.75, 1), turn(-1)))
    A("attic discs", {"type": "loft", "axis": "z", "sides": 18, "sections": [{"s": 0, "a": .8, "b": .8}, {"s": .12, "a": .72, "b": .72}],
                      "at": [at((i - 4.5) * 4.6, YC + 1.9, s * za, 0 if s > 0 else math.pi) for i in range(10) for s in (-1, 1)]}, about="wreaths of the garlands under the names")
    # inside
    ID = CD - 2 * T; IX = CW / 2 - T; xr = 9.15 + .95
    A("ionic rows", {"type": "colonnade", "order": "ionic", "count": 4, "spacing": 5.1, "columnR": .84, "height": 15.24, "sides": 24, "entablature": {"h": r4(HI - 15.24), "depth": 1.7}, "at": [at(s * xr, F, 0, Q) for s in (-1, 1)]},
      about="two rows of four IONIC columns, 15.2 m, part the middle chamber from the side ones")
    A("row ends", box(1.7, (ID - 17.0) / 2, HI - 15.24, [at(s * xr, F + 15.24, t * (ID / 2 - (ID - 17.0) / 4)) for s in (-1, 1) for t in (-1, 1)]))
    A("ceiling", {"type": "coffered-ceiling", "width": r4(CW - 2 * T + .2), "length": r4(ID + .2), "thickness": .7, "nx": 21, "nz": 11, "depth": .4, "steps": 1, "at": [at(0, F + HI, 0)]}, about="the CEILING: bronze girders carved with laurel and oak, and between them panels of Alabama marble soaked in paraffin to let the light through")
    A("chambers", {"type": "interior", "plan": {"rect": [r4(CW - 2 * T + .1), r4(ID + .1)]}, "height": HI, "at": [at(0, F, 0)]})
    A("gettysburg address", box(.08, 11.0, 9.2, [at(-IX + .04, F + 2.6, 0)]), about="THE GETTYSBURG ADDRESS on the south chamber's wall")
    A("second inaugural", box(.08, 21.0, 9.2, [at(IX - .04, F + 2.6, 0)]), about="THE SECOND INAUGURAL on the north chamber's")
    A("mural emancipation", box(.08, 18.3, 3.7, [at(-IX + .04, F + 12.6, 0)]), about="over each a mural by Jules Guerin, 18.3 by 3.7 m"); A("mural unity", box(.08, 18.3, 3.7, [at(IX - .04, F + 12.6, 0)]))
    # the statue in its niche of light
    zs = -ID / 2 + 4.1; PH = 3.35; s_ = 4.15; seat = .45 * s_
    A("pedestal", box(5.2, 5.4, PH - .35, [at(0, F, zs)]), about="its PEDESTAL of Tennessee marble"); A("pedestal cap", box(5.5, 5.7, .35, [at(0, F + PH - .35, zs)]))
    A("chair seat", box(2.5, 3.3, seat, [at(0, F + PH, zs - .55)])); A("chair back", box(3.5, .55, seat + 2.15, [at(0, F + PH, zs - 2.05)]))
    A("chair arms", box(.78, 3.9, seat + 1.0, [at(s * 1.65, F + PH, zs - .3) for s in (-1, 1)]), about="the curule chair, FASCES on the fronts of its arms")
    A("fasces", {"type": "column", "radius": .34, "height": r4(seat + .95), "taper": 1.0, "sides": 14, "at": [at(s * 1.65, F + PH, zs + 1.62) for s in (-1, 1)]})
    A("lincoln", statue((0, r4(F + PH + seat), r4(zs - .1)), kind="man", pose="seated", style="industrial", stone="marble", scale=s_, seed=16, face=FACE_PZ, outfit={**COAT["outfit"], "beard": "full"}, wear=COAT["wear"]), about="ABRAHAM LINCOLN, 5.8 m high seated, of twenty-eight blocks of white Georgia marble the Piccirilli brothers carved after French's model")
    TXT = ["IN THIS TEMPLE", "AS IN THE HEARTS OF THE PEOPLE", "FOR WHOM HE SAVED THE UNION", "THE MEMORY OF ABRAHAM LINCOLN", "IS ENSHRINED FOREVER"]
    A("epitaph", merged([raised(t.replace(" ", "·"), h=.36, y=r4(F + 14.4 - .55 * i), z=-ID / 2 + .01, gap=.18, stroke=.045) for i, t in enumerate(TXT)]), about="IN THIS TEMPLE, AS IN THE HEARTS OF THE PEOPLE FOR WHOM HE SAVED THE UNION, THE MEMORY OF ABRAHAM LINCOLN IS ENSHRINED FOREVER")
    let = [n for n in S.D.parts if n.startswith(("states ", "attic states", "epitaph"))]
    S.write("THE LINCOLN MEMORIAL, Washington (1914-1922, Henry Bacon; +z the east, toward the Reflecting Pool; +x north): a DORIC temple turned with its long side to the front, 57.8 by 36.1 m, "
            "ringed by THIRTY-SIX columns for the thirty-six states Lincoln held together, their names on the frieze and the forty-eight of 1922 round the ATTIC. A great STAIR climbs between buttresses with marble TRIPODS over the granite terrace. "
            "Inside, three CHAMBERS parted by Ionic columns under a ceiling of bronze and translucent marble: in the middle Daniel Chester French's seated LINCOLN, 5.8 m high; on the south wall the Gettysburg Address, on the north "
            "the Second Inaugural, a mural by Jules Guerin over each. On these steps Marian Anderson sang in 1939 and Martin Luther King spoke in 1963. (code/tools/archgen/washington.py)",
            [{"parts": ["lawn"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": let, "color": "#8c8475", "accent": "#726b5e", "pat": "marble"},
             {"parts": ["gettysburg address"], "pattern": "panels/gettysburg address", "map": "face", "align": "part"},
             {"parts": ["second inaugural"], "pattern": "panels/second inaugural", "map": "face", "align": "part"},
             {"parts": ["mural emancipation"], "pattern": "panels/guerin emancipation", "map": "face", "align": "part"},
             {"parts": ["mural unity"], "pattern": "panels/guerin unity", "map": "face", "align": "part"},
             {"parts": ["terrace"], "surface": "wall", "pattern": "stone/ashlar", "palette": "granite", "scale": 1.6},
             {"parts": ["terrace", "great stair", "upper stair", "terrace coping"], "pattern": "stone/ashlar", "palette": ["#c9c4ba", "#b8b2a6", "#989286", "#d8d3c9"], "scale": 1.6, "_about": "pink-grey Milford granite"},
             {"parts": ["tripods", "tripod legs", "tripod bowls"], "pattern": "stone/marble", "palette": PINK},
             {"parts": ["attic discs"], "pattern": "ornament/rosette 16", "palette": YULE, "map": "face", "whole": True, "align": "part", "scale": 1.1},
             {"parts": ["peristyle shafts", "entrance columns shafts", "ionic rows shafts"], "count": 20, "pattern": "stone/fluted", "palette": YULE},
             {"parts": ["ceiling"], "pattern": "panels/capitol coffers", "palette": ["#e3d6b8", "#7a6641", "#9b8250"], "_about": "bronze girders, marble panels glowing"},
             {"parts": ["cella"], "surface": "wall", "within": [-22.15, -11.35, 22.15, 11.35], "pattern": "stone/ashlar", "palette": INDIANA, "scale": 1.6, "_about": "Indiana limestone inside"},
             {"parts": ["cella"], "surface": "floor", "pattern": "stone/marble", "palette": PINK},
             {"parts": ["crepidoma"], "surface": "floor", "within": [-22.2, -11.4, 22.2, 11.4], "pattern": "floors/flagstones", "palette": PINK, "scale": 1.3, "_about": "the floor of pink Tennessee marble"},
             {"parts": ["ionic rows bases", "ionic rows capitals", "ionic rows abaci", "ionic rows entablature", "row ends"], "pattern": "stone/marble", "palette": INDIANA},
             {"parts": ["pedestal", "pedestal cap"], "pattern": "stone/marble", "palette": PINK},
             {"parts": ["chair seat", "chair back", "chair arms", "fasces"], "pattern": "stone/marble", "palette": "carrara"},
             {"pattern": "stone/ashlar", "palette": YULE, "scale": 1.6, "_about": "white Colorado Yule marble"}],
            {"color": YULE[0], "accent": YULE[2], "pat": "ashlar"}, era="1922-today", region="United States")


def wedge(x, w, z0, z1, h):
    """a block w wide from z0 out to z1, as high as h behind and stepping down in three to its foot"""
    m_v, m_f = [], []
    n = 3
    for k in range(n):
        a, b, t = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n, h * (n - k) / n + .25
        o = len(m_v) // 3
        for y in (0.0, t):
            for X, Z in ((x - w / 2, a), (x + w / 2, a), (x + w / 2, b), (x - w / 2, b)): m_v += [r4(X), r4(y), r4(Z)]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)): m_f += [o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]]
    return {"verts": m_v, "faces": m_f}


# ---- THE JEFFERSON MEMORIAL -------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; NPS; HABS DC-4): 129 ft 4 in (39.4 m) from the road to the dome's top; the memorial room 86 ft 3 in (26.3 m) across and 91 ft 8 in
# (27.9 m) from its floor to the crown, walls 4 ft thick, the dome too; 26 Ionic columns round it, 12 more in the portico (eight across the front), 16 more in
# the four openings: 54, those outside 41 ft (12.5 m) high, 5 ft 3 in (1.60) thick; the whole about 165 ft (50 m) across; the statue 19 ft (5.8 m) on a
# pedestal of black Minnesota granite 6 ft high. Frame: +z the north-west, the portico and the Tidal Basin.
# ESTIMATED: the ring's radius (17.7 m, from the columns' spacing), the steps' division, the room floor 10.0 m up, the rings under the dome. The four
# panels' words are texture, not legible letters; the pediment's group is five statues (Jefferson and the Declaration's committee).
def jefferson():
    S = Site("jefferson-memorial", "Jefferson Memorial"); A = S.D.add
    add_patterns("panels", {"jefferson panel": book(21, 6.4, 7.6, 17, [VERMONT[0], "#7f6a3f", VERMONT[1], VERMONT[3]], "one of the four quotation panels, bronze letters on white marble: WE HOLD THESE TRUTHS TO BE SELF-EVIDENT ... -- its lines and words, not its letters")})
    F, G = 10.0, .1; RC, D, cH, eH, cc = 17.7, 1.6, 12.5, 2.3, .7; RI, T = 13.14, 1.22; RO = RI + T
    A("lawn", {"type": "prism", "plan": {"sides": 48, "radius": 47}, "height": G, "at": [at(0, 0, 3)], "walked": True}, about="the lawn on the Tidal Basin's shore")
    disc = lambda r, y0, y1, **k: {"type": "prism", "plan": {"sides": 64, "radius": r}, "height": r4(y1 - y0), "at": [at(0, y0, 0)], "railing": False, **k}
    A("terrace 1", disc(32.0, G, 3.0, walked=True), about="the round TERRACES it stands on, granite walls and lawns"); A("terrace 2", disc(26.2, 3.0, 6.0, walked=True))
    A("podium", disc(20.6, 6.0, F, walked=True), about="the marble podium")
    pw, zf = 27.6, 23.2                                  # the portico's floor
    A("portico podium", box(pw + 1.2, zf + 1.6 - 10, F - 6.0 + 3.0 - .3, [at(0, 3.3, (zf + 1.6 + 10) / 2)], walked=True))
    A("portico floor", box(pw + 1.2, zf + 1.6 - 10, .02, [at(0, F, (zf + 1.6 + 10) / 2)], walked=True))
    z1 = stairs(A, "portico steps", zf + 1.6, pw + 1.2, 6.0, F, about="the steps up from the Basin, in three flights")
    A("landing", box(pw + 5, 5.0, 5.9, [at(0, G, z1 + 2.4)], walked=True)); z2 = stairs(A, "middle steps", z1 + 4.9, pw + 5, 3.0, 6.0)
    A("landing fill", box(pw + 5, z1 - 24, 5.9, [at(0, G, (z1 + 24) / 2)]))
    A("lower landing", box(pw + 9, 4.2, 2.9, [at(0, G, z2 + 2.0)], walked=True)); stairs(A, "lower steps", z2 + 4.1, pw + 9, G, 3.0)
    A("lower fill", box(pw + 9, z2 - 28, 2.9, [at(0, G, (z2 + 28) / 2)]))
    ring_a = 2 * math.degrees(math.asin(12.95 / RC))      # (the arc the portico takes)
    ent = {"h": eH, "depth": 1.6, "cornice": {"h": cc, "out": .6}}
    A("ring", {"type": "colonnade", "plan": "round", "order": "ionic", "count": 26, "radius": RC, "arc": r4(360 - ring_a), "columnR": D / 2, "height": cH, "sides": 24, "entablature": ent, "at": [at(0, F, 0, math.pi)]}, about="TWENTY-SIX IONIC COLUMNS round the room")
    A("portico front", {"type": "colonnade", "order": "ionic", "count": 8, "spacing": 3.7, "columnR": D / 2, "height": cH, "sides": 24, "entablature": ent, "at": [at(0, F, zf)]}, about="THE PORTICO: eight columns across, two more down each side")
    for s in (-1, 1): A(f"portico side {'right' if s > 0 else 'left'}", {"type": "colonnade", "order": "ionic", "count": 2, "spacing": 3.7, "columnR": D / 2, "height": cH, "sides": 24, "entablature": {"h": eH, "depth": 1.6}, "at": [at(s * 12.95, F, zf - 5.55, s * Q)]})
    YE = F + cH + eH + cc; ye = F + cH
    A("portico beams", box(1.6, 3.6, eH, [at(s * 12.95, ye, z) for s in (-1, 1) for z in (zf - 1.6, 13.3)])); A("portico cornices", box(.6, zf - 10.5, cc, [at(s * 14.05, ye + eH, (zf + 10.5) / 2) for s in (-1, 1)]))
    A("portico ceiling", box(25.0, zf - 12.6, 1.0, [at(0, ye + 1.0, (zf + 12.6) / 2)]))
    A("portico roof", {"type": "roof", "form": "gable", "width": 28.7, "length": r4(zf - 9.0), "pitch": 14.5, "rake": {"h": .6, "out": .9}, "at": [at(0, YE, (zf + 9.0) / 2 - .35)]}, about="its pediment, set back behind the figures")
    # the room: a wall with four openings, two columns' pairs in each
    n = 48; per = 2 * RI * math.sin(math.pi / n)
    oa = [0, 90, 180, 270]; half = 20.0
    for k in range(4):
        a0 = math.radians(45 + 90 * k)
        A(f"wall {k + 1}", {"type": "mesh", **arcwall(RI, RO, a0 - math.radians(45 - half), a0 + math.radians(45 - half), 0, 16.4)}, about="THE MEMORIAL ROOM's wall, 1.2 m of marble, open on four sides" if k == 0 else None)
        S.D.parts[f"wall {k + 1}"]["at"] = [at(0, F, 0)]
    A("wall head", {"type": "prism", "plan": {"sides": 48, "radius": RO, "well": {"radius": RI, "sides": 48, "turn": .5}}, "height": 3.0, "at": [at(0, F + 13.4, 0)], "railing": False}, about="the wall over the openings, the frieze round it inside")
    A("opening columns", {"type": "colonnade", "plan": "round", "order": "ionic", "count": 4, "radius": r4((RI + RO) / 2), "arc": r4(2 * half - 11), "columnR": .58, "height": 12.6, "sides": 20, "entablature": {"h": .8, "depth": 1.15}, "at": [at(0, F, 0, math.radians(a)) for a in oa]}, about="four columns in each opening: the four sides look out on the White House, the Potomac, the Lincoln Memorial")
    A("opening piers", {"type": "mesh", **arcwalls([(math.radians(a) + s * math.radians(half - 1.6), .055) for a in oa for s in (-1, 1)], RI + .02, RO - .02, 12.6, 13.4), "at": [at(0, F, 0)]})
    A("room", {"type": "interior", "plan": {"sides": 48, "radius": r4(RI + .1)}, "height": 16.4, "at": [at(0, F, 0)]})
    A("dome", {"type": "dome", "radius": r4(RO), "thickness": T, "head": {"profile": "semicircular"}, "sides": 48, "coffers": {"count": 24, "rows": 5, "from": .04, "to": .7, "depth": .45, "steps": 2, "frame": .16}, "at": [at(0, F + 14.76, 0)]}, about="THE DOME, a hemisphere, coffered inside, 27.9 m from the floor")
    # outside: the ambulatory's roof and the rings round the dome's foot
    for i, (r, y0, y1) in enumerate(((RC + .9, YE - 1.2, YE + .1), (17.0, YE + .1, YE + 2.1), (15.9, YE + 2.1, YE + 3.1), (15.3, YE + 3.1, YE + 4.0))):
        A(f"dome ring {i + 1}", {"type": "prism", "plan": {"sides": 64, "radius": r, "well": {"radius": (RO - .3, RO - .5, 13.7, 12.9)[i], "sides": 64}}, "height": r4(y1 - y0), "at": [at(0, y0, 0)], "railing": False}, about="the roof round it and the stepped rings of the dome's foot, as the Pantheon's" if i == 0 else None)
    A("crown", disc(2.2, F + 14.76 + 14.05, F + 14.76 + 14.55))
    # the frieze inside, the panels, the statue
    TXT = "I·HAVE·SWORN·UPON·THE·ALTAR·OF·GOD·ETERNAL·HOSTILITY·AGAINST·EVERY·FORM·OF·TYRANNY·OVER·THE·MIND·OF·MAN"
    flat = raised(TXT, h=.6, y=F + 14.6, z=0, width=2 * math.pi * RI * .965, stroke=.075, depth=.05)
    A("frieze words", lean(flat, lambda x, y, z: (-(RI - .06) * math.sin(-x / RI), y, -(RI - .06) * math.cos(x / RI))), about="round the frieze: I HAVE SWORN UPON THE ALTAR OF GOD ETERNAL HOSTILITY AGAINST EVERY FORM OF TYRANNY OVER THE MIND OF MAN")
    P = [at((RI - .32) * math.sin(math.radians(a)), F + 3.2, (RI - .32) * math.cos(math.radians(a)), math.radians(a + 180)) for a in (45, 135, 225, 315)]
    A("quotations", {"type": "box", "width": 6.4, "length": .1, "height": 7.6, "at": P}, about="FOUR PANELS of his words: the Declaration of Independence, the freedom of worship, slavery and education, the laws' change with the times")
    A("room floor", {"type": "prism", "plan": {"sides": 48, "radius": RI}, "height": .02, "at": [at(0, F, 0)], "walked": True, "railing": False}, about="its floor of pink and grey Tennessee marble")
    A("pedestal", {"type": "prism", "plan": {"sides": 8, "radius": 1.9}, "height": 1.83, "at": [at(0, F, 0)], "railing": False}, about="the pedestal of black Minnesota granite")
    A("pedestal foot", {"type": "prism", "plan": {"sides": 8, "radius": 2.4}, "height": .3, "at": [at(0, F, 0)], "railing": False, "walked": True})
    A("jefferson", statue((0, r4(F + 1.83), 0), kind="man", pose="contrapposto", style="industrial", stone="bronze", scale=3.25, seed=43, face=FACE_PZ, **COAT), about="THOMAS JEFFERSON, 5.8 m of bronze, a scroll in his hand, looking out to the White House")
    for i, (x, sc, ps) in enumerate(((0, 1.35, "contrapposto"), (-2.1, 1.0, "seated"), (2.1, 1.0, "seated"), (-4.2, .72, "seated"), (4.2, .72, "seated"))):
        zz = zf + .75
        if ps == "seated": A(f"pediment seat {i}", box(.5 * sc, .5 * sc, .45 * sc, [at(x, YE, zz)]))
        A(f"pediment figure {i}", statue((x, r4(YE + (.45 * sc if ps == "seated" else 0)), zz), kind="man", pose=ps, style="industrial", stone="marble", scale=sc, seed=50 + i, face=FACE_PZ, **COAT), about="Adolph Weinman's group in the pediment: JEFFERSON reads the Declaration to Franklin, Adams, Sherman and Livingston" if i == 0 else None)
    GE = ["#cfc8bd", "#beb6a9", "#9d9588", "#ded8cd"]
    S.write("THE JEFFERSON MEMORIAL, Washington (1939-1943, John Russell Pope; +z the north-west, the portico over the Tidal Basin): the Pantheon as Jefferson himself had built it at Monticello and Charlottesville -- a round ROOM 26.3 m across under a "
            "coffered DOME, ringed by twenty-six IONIC columns, with a portico of eight under a pediment, all white Vermont marble. The room stands open on four sides; between them four PANELS of his words, and round the frieze his oath "
            "AGAINST EVERY FORM OF TYRANNY OVER THE MIND OF MAN. In the middle Rudulph Evans's bronze JEFFERSON, 5.8 m: plaster until 1947, for the war had taken the metal. (code/tools/archgen/washington.py)",
            [{"parts": ["lawn"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["terrace 1", "terrace 2"], "surface": "floor", "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["frieze words"], "color": "#8a7446", "accent": "#6d5b36", "pat": "marble", "_about": "bronze letters"},
             {"parts": ["quotations"], "pattern": "panels/jefferson panel", "map": "face", "align": "part"},
             {"parts": ["pedestal", "pedestal foot"], "pattern": "stone/granite", "palette": ["#2c2d30", "#1f2022", "#3b3d41", "#141516"]},
             {"parts": ["terrace 1", "terrace 2", "landing", "lower landing", "landing fill", "lower fill", "lower steps", "middle steps"], "pattern": "stone/ashlar", "palette": GE, "scale": 1.5, "_about": "Georgia marble and granite"},
             {"parts": ["room floor"], "pattern": "floors/flagstones", "palette": PINK, "scale": 1.3},
             {"parts": [f"wall {k}" for k in (1, 2, 3, 4)] + ["wall head"], "side": "out", "pattern": "stone/ashlar", "palette": VERMONT, "scale": 1.6},
             {"parts": ["dome"], "side": "in", "pattern": "stone/ashlar fine", "palette": INDIANA, "_about": "Indiana limestone"},
             {"parts": ["ring shafts", "portico front shafts", "portico side right shafts", "portico side left shafts", "opening columns shafts"], "count": 24, "pattern": "stone/fluted", "palette": VERMONT},
             {"pattern": "stone/ashlar", "palette": VERMONT, "scale": 1.6, "_about": "white Imperial Danby marble from Vermont"}],
            {"color": VERMONT[0], "accent": VERMONT[2], "pat": "ashlar"}, era="1943-today", region="United States")


def arcwall(r0, r1, a0, a1, y0, y1, n=12):
    """a piece of round wall between two radii and two bearings (0 = +z, clockwise from above toward +x)"""
    V, F = [], []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n; s, c = math.sin(a), math.cos(a)
        for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1)): V += [r4(r * s), r4(y), r4(r * c)]
    def q(a, b, c, d): F.extend([a, b, c, a, c, d])
    for k in range(n):
        o = 4 * k
        for i in range(4): j = (i + 1) % 4; q(o + i, o + j, o + 4 + j, o + 4 + i)
    q(3, 2, 1, 0); o = 4 * n; q(o, o + 1, o + 2, o + 3)
    F = [F[i + d] for i in range(0, len(F), 3) for d in (0, 1, 2)]
    return outward(V, F)


def outward(V, F):
    """the triangles turned, all together, so that they look out"""
    vol = 0
    for i in range(0, len(F), 3):
        a, b, c = (V[3 * j:3 * j + 3] for j in F[i:i + 3])
        vol += a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    return {"verts": V, "faces": F if vol > 0 else [F[i + d] for i in range(0, len(F), 3) for d in (0, 2, 1)]}


def arcwalls(spans, r0, r1, y0, y1):
    """several short pieces (bearing, half-angle) of one height as one mesh"""
    V, F = [], []
    for a, h in spans:
        m = arcwall(r0, r1, a - h, a + h, y0, y1, n=2); o = len(V) // 3; V += m["verts"]; F += [i + o for i in m["faces"]]
    return {"verts": V, "faces": F}


# ---- THE WASHINGTON MONUMENT --------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; NPS): 169.046 m high; the shaft 55 ft 1.5 in (16.80 m) square at its foot and 34 ft 5.5 in (10.50 m) at 500 ft (152.4 m), the pyramidion
# 55 ft (16.8 m) over it; walls 15 ft (4.57 m) thick at the foot, 18 in (0.46) at the top, the hollow 25 ft 1 in (7.65 m) square, widened over 150 ft to 9.6; the marble
# changes colour at 152 ft (46.3 m), where the money ran out in 1854; an iron stair of 897 steps and an elevator inside; the observation deck at 500 ft with two windows a side, a museum
# floor under it; fifty flags round the foot. Frame: +z the east, the door. ESTIMATED: the stair's arrangement (two flights a turn, 3.0 m each), the deck's fittings.
def monument():
    S = Site("washington-monument", "Washington Monument"); A = S.D.add
    G, H, B, T0, YT = .3, 152.4, 8.40, 5.25, 169.05
    A("plaza", {"type": "prism", "plan": {"sides": 48, "radius": 40}, "height": .1, "at": [at(0, 0, 0)], "walked": True}, about="the round plaza on its knoll, ringed by fifty flags")
    A("lawn", {"type": "prism", "plan": {"sides": 48, "radius": 47, "well": {"radius": 40, "sides": 48, "turn": .5}}, "height": .09, "at": [at(0, 0, 0)], "walked": True, "railing": False})
    A("platform", box(24, 24, G - .1, [at(0, .1, 0)], walked=True))
    hw = lambda y: B + (T0 - B) * y / H                       # the shaft's half width at a height over the platform
    I1, I2, YI = 3.82, 4.72, 46.3                             # the hollow: narrow below, wide above
    V, F = [], []
    def quad(*p):
        o = len(V) // 3
        for q in p: V.extend(r4(c) for c in q)
        F.extend([o, o + 1, o + 2, o, o + 2, o + 3])
    rot = lambda f, u, d, y: ((u, y, d), (d, y, -u), (-u, y, -d), (-d, y, u))[f]     # face f: u along, d out
    DW, DH = .95, 3.0                                         # the door: half its width, its height
    KY = [0, DH, YI, H]
    for f in range(4):
        for y0, y1 in zip(KY, KY[1:]):
            a, b = hw(y0), hw(y1)
            if f == 0 and y0 == 0:
                quad(rot(0, -a, a, y0), rot(0, -DW, a, y0), rot(0, -DW, b, y1), rot(0, -b, b, y1)); quad(rot(0, DW, a, y0), rot(0, a, a, y0), rot(0, b, b, y1), rot(0, DW, b, y1))
                quad(rot(0, -DW, a, y0), rot(0, -DW, I1, y0), rot(0, -DW, I1, y1), rot(0, -DW, b, y1)); quad(rot(0, DW, I1, y0), rot(0, DW, a, y0), rot(0, DW, b, y1), rot(0, DW, I1, y1)); quad(rot(0, -DW, I1, y1), rot(0, DW, I1, y1), rot(0, DW, b, y1), rot(0, -DW, b, y1))
            else: quad(rot(f, -a, a, y0), rot(f, a, a, y0), rot(f, b, b, y1), rot(f, -b, b, y1))
            i = I1 if y1 <= YI else I2
            if f == 0 and y0 == 0: quad(rot(0, -DW, i, y0), rot(0, -i, i, y0), rot(0, -i, i, y1), rot(0, -DW, i, y1)); quad(rot(0, i, i, y0), rot(0, DW, i, y0), rot(0, DW, i, y1), rot(0, i, i, y1))
            else: quad(rot(f, i, i, y0), rot(f, -i, i, y0), rot(f, -i, i, y1), rot(f, i, i, y1))
        quad(rot(f, -I1, I1, YI), rot(f, I1, I1, YI), rot(f, I2, I2, YI), rot(f, -I2, I2, YI))      # the ledge where the wall grows thinner
        quad(rot(f, -T0, T0, H), rot(f, T0, T0, H), rot(f, I2, I2, H), rot(f, -I2, I2, H))
    lo = [k for k in range(0, len(F), 3)]
    A("shaft", {"type": "mesh", "verts": V, "faces": F, "at": [at(0, G, 0)]}, about="THE SHAFT: marble outside, granite behind it, blue gneiss rubble in its foot, laid dry in iron-free courses, the tallest stone building in the world")
    A("backing", {"type": "prism", "plan": {"rect": [2 * 7.3, 7.3 - I1]}, "height": 45, "at": [at(0, G, -(7.3 + I1) / 2)], "railing": False}, about="the rubble masonry in the thickness of the wall")
    A("backing sides", box(7.3 - I1, 2 * I1, 45, [at(s * (7.3 + I1) / 2, G, 0) for s in (-1, 1)])); A("backing front", box(7.3 - DW - .02, 7.3 - I1, 45, [at(s * (7.3 + DW + .02) / 2, G, (7.3 + I1) / 2) for s in (-1, 1)]))
    # the pyramidion: its skin with two windows a side
    PY, PH = G + H, YT - G - H; pw = lambda y: T0 * (1 - y / PH)
    V, F = [], []; wy0, wy1, w0, w1 = 1.35, 2.1, .95, 1.85; tp = .3
    for inner in (0, 1):
        g = lambda y: max(.0, pw(y) - (tp if inner else 0))
        for f in range(4):
            ap = rot(f, 0, 0, PH - (.8 if inner else 0))
            rows = [(0, wy0, []), (wy0, wy1, [(-w1, -w0), (w0, w1)]), (wy1, 14.0, [])]
            for y0, y1, holes in rows:
                a, b = g(y0), g(y1); us = [-1.0] + [u for h in holes for u in h] + [1.0]
                for k in range(0, len(us), 2):
                    l0, r0, l1, r1 = (us[k] if us[k] != -1.0 else -a), (us[k + 1] if us[k + 1] != 1.0 else a), (us[k] if us[k] != -1.0 else -b), (us[k + 1] if us[k + 1] != 1.0 else b)
                    q = [rot(f, l0, a, y0), rot(f, r0, a, y0), rot(f, r1, b, y1), rot(f, l1, b, y1)]; quad(*(q[::-1] if inner else q))
            b = g(14.0); o = len(V) // 3
            for q in ((rot(f, -b, b, 14.0), rot(f, b, b, 14.0), ap)[:: -1 if inner else 1]): V.extend(r4(c) for c in q)
            F.extend([o, o + 1, o + 2])
            if not inner:
                for a_, b_ in ((-w1, -w0), (w0, w1)):         # the windows' reveals
                    O = [(a_, wy0), (b_, wy0), (b_, wy1), (a_, wy1)]
                    for (u, y), (u2, y2) in zip(O, O[1:] + O[:1]): quad(rot(f, u2, pw(y2), y2), rot(f, u, pw(y), y), rot(f, u, pw(y) - tp, y), rot(f, u2, pw(y2) - tp, y2))
    A("pyramidion", {"type": "mesh", "verts": V, "faces": F, "at": [at(0, PY, 0)]}, about="THE PYRAMIDION, slabs 18 cm thick on stone ribs, two windows a side")
    A("ribs", {"type": "bars", "w": .3, "h": .45, "caps": True, "lines": [[r4(sx * 3.72), r4(PY + 2.6), r4(sz * 3.72), r4(sx * .5), r4(PY + 13.0), r4(sz * .5)] for sx in (-1, 1) for sz in (-1, 1)]}, about="the marble ribs that carry it")
    A("capstone", {"type": "column", "radius": .09, "height": .23, "taper": .1, "sides": 4, "at": [at(0, YT - .1, 0)]}, about="the tip of ALUMINIUM, 2.85 kg, set on 6 December 1884, when it was as dear as silver")
    # the floors, the elevator's cage, the stair
    A("ground floor", box(2 * I1, 2 * I1, .02, [at(0, G, 0)], walked=True))
    YD, YM = PY - .02, PY - 3.4                               # the deck, the museum under it
    c = 1.35                                                  # the elevator's cage: half its side
    sw = 1.15; n = 17; rise = 0.0
    lev = []; y = G + .02; y1 = YM
    N = 2 * round((y1 - y) / 2 / 3.02); h = (y1 - y) / N; k_ = round(h / .178); run = .28; Lf = k_ * run
    zq = Lf / 2                                                # the flights run along z, one each side of the cage, landings across at the ends
    xo = I1 - .06 - sw / 2
    # (the landings first: the flights stand on them; above the thick marble the wall steps back, and beams across the shaft carry them)
    A("landing beams", {"type": "bars", "w": .12, "h": .16, "lines": [[r4(-I2 - .1), r4(y + (k + 1) * h - .2), r4(q), r4(I2 + .1), r4(y + (k + 1) * h - .2), r4(q)] for k in range(N - 1) if y + (k + 1) * h > 45.0 for q in ((-1 if k % 2 == 0 else 1) * (zq + .2), (-1 if k % 2 == 0 else 1) * (I1 - .15))]})
    for side in (0, 1):
        ks = list(range(side, N, 2)); s = 1 if side == 0 else -1
        A(f"landings {side}", box(2 * I1 + .1, I1 - zq + .05, .12, [at(0, y + (k + 1) * h - .12, -s * (zq + (I1 - zq) / 2 + .025)) for k in ks[:None if side == 0 else -1]], walked=True), about="the landings, the memorial stones of states, cities and nations in the walls beside them" if side == 0 else None)
    for side in (0, 1):
        ks = list(range(side, N, 2)); s = 1 if side == 0 else -1
        # side 0 climbs toward -z on +x; side 1 toward +z on -x
        A(f"stair {'up' if side == 0 else 'back'}", {"type": "flight", "width": sw, "run": run, "rise": r4(h / k_), "base": 0, "top": r4(h), "soffit": .12, "landing": 0, "railing": False, "at": [at(s * (xo + sw / 2), r4(y + k * h), s * zq, s * Q) for k in ks]},
          about=f"THE IRON STAIR, {N * k_} steps in {N} flights round the elevator to the museum floor (897 in truth); walked up until 1976" if side == 0 else None)
        A(f"stair rails {side}", {"type": "bars", "w": .05, "h": .05, "lines": [[r4(s * (xo - sw / 2 + .04)), r4(y + k * h + .95), r4(s * zq), r4(s * (xo - sw / 2 + .04)), r4(y + (k + 1) * h + .95), r4(-s * zq)] for k in ks] + [[r4(s * (xo - sw / 2 + .04)), r4(y + k * h + h * q), r4(s * zq * (1 - 2 * q)), r4(s * (xo - sw / 2 + .04)), r4(y + k * h + h * q + .95), r4(s * zq * (1 - 2 * q))] for k in ks for q in (.03, .5, .97)]})
    A("cage", {"type": "bars", "w": .12, "h": .12, "lines": [[sx * c, G, sz * c, sx * c, r4(PY + 2.4), sz * c] for sx in (-1, 1) for sz in (-1, 1)] + [[r4(a * c), r4(yy), r4(b * c), r4(a2 * c), r4(yy), r4(b2 * c)] for yy in [G + 2.6 + 6.04 * i for i in range(25)] for a, b, a2, b2 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]}, about="the ELEVATOR's cage: seventy seconds to the top")
    A("elevator", {"type": "marker", "role": "elevator", "at": [at(0, G + .02, 0, -Q)], "data": {"ys": [G + .02, r4(YD)], "door": 1.6614, "wall": .14, "shaft": [-1.2, 1.2, -.8, .8], "speed": 3.0}}, about="the elevator from the door to the observation deck")
    well = [2 * c + .1, 2 * c + .1]
    A("museum floor", {"type": "prism", "plan": {"rect": [2 * I2, 2 * I2], "well": {"rect": [2 * I1 - .1, 2 * zq + .02], "at": [0, 0]}}, "height": .25, "at": [at(0, YM - .25, 0)], "walked": True, "railing": False}, about="the museum floor under the deck")
    A("deck", {"type": "prism", "plan": {"rect": [2 * T0 - .3, 2 * T0 - .3], "well": {"rect": [2.6, 2.6], "at": [0, 0]}}, "height": .25, "at": [at(0, YD - .25, 0)], "walked": True, "railing": False}, about="THE OBSERVATION DECK at 500 feet")
    # flags
    R_ = 38.0; fl = [(R_ * math.sin(2 * math.pi * k / 50), R_ * math.cos(2 * math.pi * k / 50)) for k in range(50)]
    A("flagpoles", {"type": "column", "radius": .06, "height": 7.6, "taper": .6, "sides": 8, "at": [at(x, .1, z) for x, z in fl]}, about="FIFTY FLAGS, one for each state")
    A("flags", box(1.5, .02, .8, [at(x + .8, 6.6, z) for x, z in fl]))
    A("benches", box(5.0, .55, .45, [at(25 * math.sin(a), .1, 25 * math.cos(a), a) for a in [math.pi / 4 * k + math.pi / 8 for k in range(8)]]), about="the marble benches of the 2004 plaza")
    add_patterns("panels", {"stars and stripes": {"size": [1.5, .8], "palette": ["#f2efe8", "#a8232f", "#2b3a67"], "ground": 0, "_about": "the flag of the United States", "layers": [R(1.5, .8 / 13, 0, .4 - (k + .5) * .8 / 13, 1) for k in range(0, 13, 2)] + [R(.6, .8 * 7 / 13, -.45, .4 - .8 * 3.5 / 13, 2)]
        + [{"shape": "circle", "r": .013, "at": [r4(-.72 + (i + (j % 2) * .5) * .098), r4(.375 - j * .046)], "fill": 0} for j in range(9) for i in range(6 - j % 2)]}})
    MD, MA = ["#e4e1d9", "#d3cfc5", "#b2ada1", "#f1efe9"], ["#dcd3c1", "#cbc0ab", "#a89d88", "#e9e2d3"]
    S.write("THE WASHINGTON MONUMENT, Washington (1848-1884; +z the east, the door): an Egyptian OBELISK, hollow, 169.05 m high -- the tallest building in the world until the Eiffel Tower, and still the tallest of stone. The shaft is 16.8 m square at the foot, "
            "its walls 4.6 m thick there and 46 cm at the top. At 46 m the marble CHANGES COLOUR: the money ran out in 1854, a party stole the works, the war came, and when Casey took it up in 1879 the old quarry's stone was no longer to be had. "
            "Inside an iron STAIR winds round the elevator past 193 memorial stones to the OBSERVATION DECK in the pyramidion, two windows a side; the tip is aluminium. (code/tools/archgen/washington.py)",
            [{"parts": ["lawn"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["plaza"], "pattern": "floors/flagstones", "palette": "granite", "scale": 1.6},
             {"parts": ["flags"], "pattern": "panels/stars and stripes", "map": "face", "align": "part"},
             {"parts": ["flagpoles", "capstone"], "color": "#c9ccd0", "accent": "#a9adb2", "pat": "marble"},
             {"parts": ["shaft"], "surface": "wall", "within": [-4.8, -4.8, 4.8, 4.8], "pattern": "stone/ashlar", "palette": "granite", "scale": 1.3, "_about": "the granite lining inside"},
             {"parts": ["shaft"], "below": r4(G + YI), "pattern": "stone/ashlar", "palette": MD, "scale": 1.6, "_about": "the marble of 1848-1854, from Texas, Maryland"},
             {"parts": ["shaft", "pyramidion"], "pattern": "stone/ashlar", "palette": MA, "scale": 1.6, "_about": "that of 1879-1884, from Cockeysville, a shade browner"},
             {"parts": [n for n in S.D.parts if n.startswith(("stair", "landing", "cage"))], "color": "#4d5358", "accent": "#3a3f43", "pat": "marble", "_about": "painted iron"},
             {"parts": ["deck", "museum floor", "ground floor"], "surface": "floor", "pattern": "floors/checker", "palette": "marble-grey", "scale": .6},
             {"pattern": "stone/ashlar", "palette": "granite", "scale": 1.3}],
            {"color": MA[0], "accent": MA[2], "pat": "ashlar"}, era="1884-today", region="United States")


ALL = {"lincoln-memorial": lincoln, "jefferson-memorial": jefferson, "washington-monument": monument}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
