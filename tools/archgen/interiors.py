"""interiors.py -- THE OLDER CHURCHES' INSIDES (2026-12-26): walls set out in storeys instead of one wallpaper from floor to vault,
and what stood in none of them. A generator calls `apply(name)` last: the parts go into the definition it wrote, the rules before
the finish's own (`_inside` in both says what is ours, so a second run replaces it). Colours and furniture are ESTIMATED, after
each church's own scheme; the furniture is its kind, not a copy of its pieces.    python3 tools/archgen/interiors.py [name ...]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, write_json
from church import M, dress
from paintkit import add_patterns, R, veins, slab
Q, PI = math.pi / 2, math.pi
r3 = lambda v: round(v, 3)


def storey(w, h, pal, pil=.7, dado=1.5, about="", flutes=0, rosette=True, slabs=True):
    """one bay of a classical wall, `w` by `h`: dado, a pilaster on its left edge with base and capital, a tall panel and a
    short one over it, an entablature with dentils. pal: field, its vein, panel, its vein, gilt, dado, light, shade, pilaster, its vein"""
    b, ent = -h / 2, h * .1; x = -w / 2 + pil * .75; cx = pil * .75; pw = w - pil * 1.5 - .7; top = h / 2 - ent
    sh = top - (b + dado) - 1.1; tall, short = sh * .64, sh * .27; y1 = b + dado + .5 + tall / 2; y2 = y1 + tall / 2 + .45 + short / 2
    L = [veins(0, 1, .5, .3), R(w, dado, 0, b + dado / 2, 5), R(w, .14, 0, b + dado + .02, 6), R(w, .1, 0, b + .25, 7)]
    if pil: L += [*slab(pil, h - dado - ent - 1.0, x, b + dado + .35 + (h - dado - ent - 1.0) / 2, 8, 9, .9, .7, edge=7, t=.03), R(pil * 1.35, .32, x, b + dado + .2, 6), R(pil * 1.4, .62, x, top - .33, 4), R(pil * 1.55, .12, x, top - .03, 6)]
    if flutes: L += [R(.05, h - dado - ent - 1.1, x + (k - (flutes - 1) / 2) * pil / flutes, b + dado + .35 + (h - dado - ent - 1.1) / 2, 7) for k in range(flutes)]
    if slabs: L += [*slab(pw, tall, cx, y1, 6, 7, .5, .4, edge=4, t=.06), *slab(pw - .5, tall - .5, cx, y1, 2, 3, .5, .6, edge=7, t=.04), *slab(pw, short, cx, y2, 6, 7, .5, .4, edge=4, t=.06)]
    if rosette: L += [{"shape": "petals", "n": 8, "r": short * .3, "inner": .06, "w": short * .12, "fill": 4, "at": [r3(cx), r3(y2)]}, {"shape": "circle", "r": short * .07, "fill": 2, "at": [r3(cx), r3(y2)]}]
    L += [R(w, ent * .4, 0, top + ent * .2, 6), R(w, ent * .28, 0, top + ent * .54, 2), R(w, ent * .3, 0, h / 2 - ent * .15, 6), R(w, ent * .06, 0, top + ent * .4, 4)]
    n = int(w / .4); L += [R(.2, ent * .12, (k + .5) * w / n - w / 2, top + ent * .74, 4) for k in range(n)]
    return {"size": [r3(w), r3(h)], "palette": pal, "ground": 0, "res": 1536, "_about": about, "layers": [{k: ([r3(c) for c in v] if k == "at" else r3(v) if isinstance(v, float) else v) for k, v in q.items()} for q in L]}


def coffers(c, pal, about):
    """a flat ceiling of square coffers `c` across, a gilt rose in each"""
    F = lambda w, t, f: {"shape": "frame", "w": w, "h": w, "t": t, "fill": f}
    return {"size": [c, c], "palette": pal, "ground": 0, "_about": about, "layers": [F(c, c * .07, 1), F(c * .84, c * .025, 2), F(c * .7, c * .04, 1), F(c * .6, c * .015, 2),
            {"shape": "petals", "n": 8, "r": c * .2, "inner": .03, "w": c * .08, "fill": 2, "at": [0, 0]}, {"shape": "circle", "r": c * .05, "fill": 1, "at": [0, 0]}]}


def sky(about):
    """a baroque fresco from below: warm light in the middle of clouds, small figures on them"""
    pal = ["#9db4c4", "#e8d9bd", "#f3e6c6", "#c9b8a8", "#a8574a", "#5d7596", "#d8b48c", "#c79a45"]
    E = lambda x, y, a, b, f, r=0: {"shape": "ellipse", "rx": a, "ry": b, "at": [x, y], "rot": r, "fill": f}
    L = [E(0, 0, 3.4, 3.0, 1), E(.1, .2, 2.4, 2.0, 2)]
    for k in range(14):
        t = 2 * PI * k / 14; x, y = 3.7 * math.cos(t), 3.7 * math.sin(t); d = math.degrees(t) + 90
        L += [E(r3(x), r3(y), 1.05, .5, 3, r3(d)), E(r3(x * .93), r3(y * .93), .8, .33, 1, r3(d))]
        if k % 2: L += [E(r3(x * .8), r3(y * .8), .2, .42, 4 if k % 4 == 1 else 5, r3(d - 90)), {"shape": "circle", "r": .12, "at": [r3(x * .68), r3(y * .68)], "fill": 6}]
    return {"size": [9.6, 9.6], "palette": pal, "ground": 0, "res": 1536, "_about": about, "layers": L}


comp = lambda use, at, params=None, **kw: {"type": "component", "use": "furniture/" + use, "params": params or {}, "at": at, **kw}
zone = lambda z, w, d, at, h=12: {"type": "zone", "zone": z, "w": w, "d": d, "h": h, "at": [at]}


def retable(w, h, d=1.0):
    """a columned altarpiece standing on y 0, its back at z 0: mensa, two pairs of columns, entablature, a broken pediment
    and rays: the marble, the gilt, the painting"""
    m, g, p = M(), M(), M(); b = h * .16; c = h * .56; k = w * .5
    m.box(-k, k, 0, b, 0, d).box(-w * .3, w * .3, 0, 1.05, d, d + .9).box(-k * .94, k * .94, b, b + c, 0, d * .3).box(-k * 1.04, k * 1.04, b + c, b + c + h * .06, 0, d * 1.05)
    for s in (-1, 1): m.plate([(s * k * 1.04, b + c + h * .06), (s * k * .4, b + c + h * .16), (s * k * .4, b + c + h * .06)], 0, d * .9)
    r = w * .035
    for x in (-.44, -.33, .33, .44):
        m.lathe([(r * 1.4, b), (r * 1.4, b + r), (r, b + r * 1.5), (r * .86, b + c - r * 3)], 12, x * w, d * .68); g.lathe([(r * .86, b + c - r * 3), (r * 1.2, b + c - r * 1.6), (r * 1.6, b + c - r * .4), (r * 1.6, b + c)], 12, x * w, d * .68)
    pw, ph = w * .24, c * .43
    for x0, x1, y0, y1 in ((-pw - .1, -pw, -ph - .1, ph + .1), (pw, pw + .1, -ph - .1, ph + .1), (-pw, pw, ph, ph + .1), (-pw, pw, -ph - .1, -ph)): g.box(x0, x1, b + c / 2 + y0, b + c / 2 + y1, d * .3, d * .3 + .12)
    p.box(-pw, pw, b + c / 2 - ph, b + c / 2 + ph, d * .3, d * .3 + .05); y = b + c + h * .16
    for i in range(16):
        t = 2 * PI * i / 16; L_ = h * (.12 if i % 2 else .16); q = lambda r_, e: (r_ * math.cos(t + e), y + r_ * math.sin(t + e)); g.plate([q(h * .03, -.2), q(L_, 0), q(h * .03, .2)], d * .3, d * .3 + .08)
    g.plate([(h * .045 * math.cos(2 * PI * i / 16), y + h * .045 * math.sin(2 * PI * i / 16)) for i in range(16)], d * .25, d * .3 + .16)
    return m, g, p


TALL = {}                                  # an altarpiece's height, for its painting's scale (retable: the frame is .4816 of it, the pattern 6.6 m)
def altar(add, name, at, w, h):
    TALL[name] = h; m, g, p = retable(w, h); add(name + " marble", m.part(at=[at])); add(name + " gilt", g.part(at=[at])); add(name + " painting", p.part(at=[at]))


GILT = {"pattern": "roofs/gold leaf"}
WOOD = {"parts": ["pulpit sounding board", "font cover"], "color": "#4f3420", "accent": "#b48a3c", "pat": "wood"}
MARB = lambda *p: {"parts": list(p), "pattern": "stone/marble", "palette": "carrara"}
PAINT = lambda n: {"parts": [n + " painting"], "pattern": "panels/dom altarpiece", "align": "part", "whole": True, "scale": r3(TALL[n] * .4816 / 6.6)}
wall = lambda parts, pat, **kw: {"parts": parts, "surface": "wall", "side": "in", "pattern": pat, "align": "part", **kw}
ALTAR = lambda n, red: [{**PAINT(n), "_about": "INSIDE (tools/archgen/interiors.py)"}, {"parts": [n + " gilt"], **GILT}, {"parts": [n + " marble"], "pattern": "stone/marble", "palette": red}]
RED = ["#8d463c", "#74352f", "#a35a4d", "#d2b7a4"]


def pisa(add):
    altar(add, "high altar", [0, .12, -37.4, 0], 6.4, 9.0)
    add("pulpit", comp("pulpit", [[4.6, 0, 1.6, -.5]])); add("font", comp("font", [[0, 0, 44.0, 0]]))
    add("seating", zone("seating", 10.0, 30.0, [0, 0, 20.0, r3(Q)])); add("choir stalls", comp("choir-stall", [[s * 6.05, .12, r3(-35.4 + .72 * k), r3(-s * Q)] for s in (-1, 1) for k in range(12)]))
    return [*ALTAR("high altar", "marble-grey"), WOOD, MARB("pulpit stone", "font stone"), {"parts": ["choir stall oak", "choir stall desk"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood"},
            {"parts": ["conch"], "side": "in", "pattern": "mosaic/gold ground", "_about": "the apses' mosaic"},
            {"parts": ["nave ceiling", "choir ceiling", "north arm ceiling", "south arm ceiling"], "surface": "ceiling", "pattern": "panels/pisa coffers", "_about": "the gilt coffered ceiling (after 1595)"},
            {"parts": ["arcade"], "surface": "wall", "below": 7.6, "pattern": "stone/granite", "palette": "granite", "_about": "the nave's granite supports"},
            {"parts": ["arcade", "clerestory", "crossing", "choir", "north arm", "south arm", "walls"], "surface": "wall", "side": "in", "pattern": "stone/striped marble", "palette": ["#ece7dc", "#4f5a57", "#d9d3c6", "#3f4947"], "_about": "white and grey-green marble in bands"},
            {"surface": "floor", "side": "in", "within": [-8, -23, 8, 49], "pattern": "floors/cosmati"}]


def sacre_coeur(add):
    F = 5.5
    altar(add, "high altar", [0, F, -34.0, 0], 6.0, 7.5); add("pulpit", comp("pulpit", [[-6.3, F, 9.0, .5]])); add("seating", zone("seating", 13.0, 14.0, [0, F, 19.5, r3(Q)]))
    add("crossing seating", zone("seating", 12.0, 12.0, [0, F, 0, r3(Q)])); add("choir stalls", comp("choir-stall", [[s * 7.2, F, r3(-27.5 + .72 * k), r3(-s * Q)] for s in (-1, 1) for k in range(18)]))
    return [*ALTAR("high altar", "carrara"), WOOD, MARB("pulpit stone"), {"parts": ["choir stall oak", "choir stall desk"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood"},
            wall(["crossing piers", "nave east wall", "nave west wall", "choir east wall", "choir west wall", "transept south walls", "transept south walls west", "transept north walls", "transept north walls west", "front wall"], "panels/sacre wall", above=F, below=F + 13.5, _about="the walls: pale stone, engaged shafts, bands of inlay"),
            {"parts": ["pendentives"], "side": "in", "pattern": "mosaic/gold ground", "_about": "the pendentives' angels on gold: their ground"}]


def karlskirche(add):
    m = M(); g = M()                                      # Rottmayr's age: a gilt sunburst over the high altar
    for i in range(24): t = 2 * PI * i / 24; L_ = 1.9 if i % 2 else 2.7; q = lambda r_, e: (r_ * math.cos(t + e), r_ * math.sin(t + e)); g.plate([q(.45, -.12), q(L_, 0), q(.45, .12)], 0, .14)
    g.plate([(.5 * math.cos(2 * PI * i / 16), .5 * math.sin(2 * PI * i / 16)) for i in range(16)], -.02, .3); add("sunburst", g.part(at=[[0, 9.2, -13.68, 0]]))
    add("pulpit", comp("pulpit", [[8.2, 0, -6.2, -.7]])); add("font", comp("font", [[-8.2, 0, -6.4, 0]]))
    return [{"parts": ["sunburst"], "color": "#f0cf6a", "accent": "#c4933a", "pat": "metal", "_about": "INSIDE (tools/archgen/interiors.py)"}, WOOD, MARB("pulpit stone", "font stone"),
            {"parts": "high altar retable", "pattern": "stone/marble", "palette": RED}, {"parts": ["interior pilasters"], "pattern": "stone/marble", "palette": RED, "_about": "the giant pilasters of red-brown scagliola"},
            wall(["church"], "panels/karls wall"), {"parts": "dome/dome", "side": "in", "surface": ["wall", "ceiling"], "pattern": "panels/baroque sky", "_about": "Rottmayr's fresco in the dome: its kind"}]


def frauenkirche(add):
    altar(add, "high altar", [27.2, 0, 0, -r3(Q)], 7.6, 13.0); add("pulpit", comp("pulpit", [[13.2, 0, 3.0, r3(-Q)]])); add("font", comp("font", [[13.4, 0, -3.4, 0]]))
    add("seating", zone("seating", 14.0, 14.0, [-1.0, 0, 0, 0]))
    return [*ALTAR("high altar", ["#e3cfa6", "#c9ad7c", "#efe0c0", "#a88f63"]), WOOD, MARB("pulpit stone", "font stone"),
            {"parts": ["dome piers"], "surface": "wall", "pattern": "stone/marble", "palette": ["#a9b89f", "#8fa187", "#c0ccb5", "#d9c79a"], "_about": "the eight piers, marbled pale green"},
            wall(["church", "choir", "corner towers/tower"], "panels/frauen wall"), {"parts": ["dome", "vaults"], "side": "in", "pattern": "panels/baroque sky", "_about": "the inner dome's painting: its kind"},
            {"parts": ["galleries"], "surface": "wall", "color": "#efe3c4", "accent": "#c9a04a", "pat": "ornament"}]


def melk(add):
    add("pulpit", comp("pulpit", [[-10.6, 0, 6.0, r3(PI - .6)]]))
    return [{"parts": ["pulpit stone"], "pattern": "stone/marble", "palette": RED, "_about": "INSIDE (tools/archgen/interiors.py)"}, {"parts": ["pulpit sounding board"], **GILT},
            wall(["nave aisles", "nave piers", "nave clerestory", "transept", "presbytery", "monks choir", "crossing piers"], "panels/melk wall", _about="red-brown scagliola and gilding"),
            {"parts": ["nave vault", "pendentives", "dome/dome", "crossing arches", "nave arcade"], "side": "in", "surface": "ceiling", "pattern": "panels/baroque sky", "_about": "Rottmayr's frescoes: their kind"}]


def st_pauls(add):
    F = 4.0
    add("pulpit", comp("pulpit", [[10.5, F, -10.5, -r3(PI / 4)]])); add("font", comp("font", [[0, F, 61.5, 0]]))
    return [{**WOOD, "_about": "INSIDE (tools/archgen/interiors.py)"}, MARB("pulpit stone", "font stone"),
            {k: v for k, v in wall(["transverse arch 4.7", "transverse arch 3.2", "transverse arch 5.2", "nave arcade south", "nave arcade north", "choir arcade south", "choir arcade north", "south transept arcade west", "south transept arcade east", "north transept arcade west", "north transept arcade east", "crossing"], "panels/wren wall", above=F, below=F + 15.0, _about="Wren's order: fluted pilasters, panels between").items() if k != "side"},   # (both faces of an arcade are inside up to the aisles' roofs)
            {"parts": ["vessel pendentives", "west bay pendentives", "vessel saucer domes", "west bay saucer dome", "aisle saucer domes"], "side": "in", "pattern": "panels/wren coffers", "_about": "the saucer domes' stone wreaths and coffers"}]


def versailles(add):
    # THE HALL OF MIRRORS: the garden half of the corps' first floor, 98 x 12 m, had a flat white ceiling. Le Brun's painted
    # vault, gilt torcheres between the windows, two more rows of chandeliers
    x0, x1, z0, z1, ys, rise = -49.0, 44.8, -32.0, -19.7, 11.0, 1.7; w = z1 - z0; zc = (z0 + z1) / 2; rr = (w * w / 4 + rise * rise) / (2 * rise); a = math.asin(w / 2 / rr)
    arc = [(zc + rr * math.sin(-a + 2 * a * k / 12), ys + rr * math.cos(-a + 2 * a * k / 12) - rr * math.cos(a)) for k in range(13)]; v, g = M(), M()
    for (za, ya), (zb, yb) in zip(arc, arc[1:]): v.rings([[(x, ya, za), (x, yb, zb), (x, yb + .14, zb), (x, ya + .14, za)] for x in (x0, x1)])
    for z, s in ((z0, 1), (z1, -1)): g.box(x0, x1, ys - .42, ys - .1, *sorted((z, z + s * .28))).box(x0, x1, ys - .1, ys + .06, *sorted((z, z + s * .42)))
    v.box(x1, x1 + .25, ys - .1, 12.98, z0, z1)              # (it ends at a beam before the stair to the attic, whose well the end bay is)
    add("mirrors cornice", g.part()); add("mirrors vault", v.part(_about="the painted vault of the Hall of Mirrors"))
    t = M(); t.lathe([(.3, 0), (.3, .12), (.12, .2), (.09, .5), (.16, .75), (.08, 1.0), (.1, 1.35), (.3, 1.5), (.3, 1.56)], 10)
    for k in range(8):
        q = 2 * PI * k / 8
        for r_, y_ in ((.26, 1.56), (.13, 1.95)): t.lathe([(.05, y_), (.05, y_ + .06), (.022, y_ + .08), (.022, y_ + .32), (.003, y_ + .37)], 6, r_ * math.cos(q), r_ * math.sin(q))
    t.lathe([(.05, 1.5), (.04, 2.4), (.09, 2.5), (.01, 2.7)], 8)
    add("torcheres", t.part(at=[[r3(-44.5 + 11.0 * k), 5.5, z, 0] for k in range(9) for z in (-31.3, -20.6)], _about="gilt torcheres along both sides"))
    add("gallery chandeliers", {"type": "item", "item": "items/furniture/chandelier", "at": [[r3(-39.0 + 11.0 * k), 12.5, z, 0] for k in range(8) for z in (-28.5, -23.2)], "solid": False})
    # THE ROYAL CHAPEL: it had no floor. An arcade below, Corinthian columns on the royal gallery over it, a painted barrel vault
    X, Za, Zb, NW = -60.0, 24.2, 63.8, 4.9; LEN = 5.2 * 7; ZE = Za + 1.2 + LEN; zp = [r3(Za + 1.2 + 5.2 * k) for k in range(8)]
    add("chapel floor", {"type": "box", "width": 15.8, "length": r3(Zb - Za + .2), "height": .1, "at": [[X, 0, 44.0, 0]], "walked": True, "_about": "the chapel's marble floor"})
    aw = {"type": "wall", "width": r3(LEN + .9), "height": 7.4, "thickness": .9, "tiers": [{"openings": [{"at": r3((k - 3) * 5.2), "width": 3.6, "sill": 0, "springing": 4.6, "head": {"profile": "semicircular"}, "glass": False} for k in range(7)]}]}
    add("chapel arcade", {**aw, "at": [[r3(X + s * NW + .45), .1, r3(Za + 1.2 + LEN / 2), r3(Q)] for s in (-1, 1)], "_about": "the arcade under the gallery"})
    add("chapel gallery", {"type": "box", "width": 3.35, "length": r3(Zb - Za), "height": .4, "at": [[r3(X + 6.13), 7.5, 44.0, 0]], "_about": "the royal gallery"})
    gs = M(); ze = steps(gs, X - 7.8, X - 6.75, 60.0, -1, .1, 7.9); holed(gs, X - 7.805, X - 4.455, 7.5, 7.9, Za, Zb, X - 7.805, X - 6.7, ze, ze + 5.4); gs.box(X - 6.7, X - 6.62, 7.9, 8.8, ze, ze + 5.4).box(X - 7.8, X - 6.62, 7.9, 8.8, ze + 5.4, ze + 5.48)
    add("chapel gallery stair", gs.part(_about="the royal gallery's other side, a stair up to it and so to the King's tribune"))
    add("chapel gallery west", {"type": "box", "width": 8.94, "length": 3.6, "height": .4, "at": [[X, 7.5, r3(Za + 1.8), 0]], "_about": "the King's tribune, over the door"})
    add("chapel tribune posts", {"type": "box", "width": .5, "length": .5, "height": 7.4, "at": [[r3(X + s * 2.4), .1, r3(Za + 3.3), 0] for s in (-1, 1)]})
    add("chapel columns", {"type": "colonnade", "order": "corinthian", "count": 1, "spacing": 1, "columnR": .42, "height": 7.6, "at": [[r3(X + s * NW), 7.9, z, 0] for s in (-1, 1) for z in zp], "_about": "the gallery's free Corinthian columns"})
    add("chapel entablature", {"type": "box", "width": 1.1, "length": r3(Zb - Za), "height": 1.3, "at": [[r3(X + s * NW), 15.5, 44.0, 0] for s in (-1, 1)]})
    add("chapel vault", {"type": "barrel", "width": 8.9, "length": r3(Zb - Za), "springing": 16.8, "top": 21.8, "head": {"profile": "semicircular"}, "at": [[X, 0, Zb, 0]], "_about": "the painted vault"})
    b = M()
    for s in (-1, 1):
        b.box(X + s * NW - .1, X + s * NW + .1, 8.7, 8.85, Za + 3.5, Zb)       # (the tribune is open to the galleries on both sides)
        for i in range(9, 98): b.lathe([(.05, 7.9), (.075, 8.1), (.035, 8.45), (.06, 8.7)], 5, X + s * NW, Za + .3 + .4 * i)
    b.box(X - NW, X + NW, 8.7, 8.85, Za + 3.4, Za + 3.6)
    for i in range(24): b.lathe([(.05, 7.9), (.075, 8.1), (.035, 8.45), (.06, 8.7)], 5, X - 4.6 + .4 * i, Za + 3.5)
    add("chapel balusters", b.part(_about="the gallery's balustrade"))
    altar(add, "chapel altar", [X, .1, r3(Zb - .1), r3(PI)], 5.6, 7.2)
    add("chapel seating", zone("seating", 7.6, 20.0, [X, .1, 44.0, r3(-Q)]))
    return [*ALTAR("chapel altar", "carrara"), {"parts": ["torcheres", "mirrors cornice", "chapel balusters", "chapel columns capitals"], **GILT},
            {"parts": ["mirrors vault", "chapel vault"], "surface": "ceiling", "pattern": "panels/baroque sky", "_about": "painted vaults: their kind"},
            {"parts": ["gallery wall"], "surface": "wall", "pattern": "panels/mirrors wall", "align": "part", "_about": "Rance marble pilasters, gilt capitals, green marble"},
            {"parts": ["corps"], "surface": "wall", "side": "in", "within": [-49.6, -33, 49.6, -19.4], "above": 5.3, "below": 13.0, "pattern": "panels/mirrors wall", "scale": 1},
            {"parts": ["chapel floor"], "surface": "floor", "pattern": "floors/octagon and dot", "palette": ["#e6dfd0", "#6d3a34", "#f1ebde", "#59605e"]},
            {"parts": ["chapel", "chapel arcade"], "surface": "wall", "side": "in", "pattern": "panels/chapel wall", "align": "part"},
            {"parts": ["chapel columns shafts", "chapel entablature", "chapel gallery", "chapel gallery stair", "chapel gallery west", "chapel tribune posts", "chapel columns bases", "chapel columns abaci"], "pattern": "stone/ashlar fine", "palette": "limestone"},
            {"parts": ["corps", "north arm", "south arm", "north court wing", "south court wing", "north wing", "south wing", "north ministers", "south ministers"], "surface": "wall", "side": "in", "above": 5.3, "below": 13.0, "pattern": "panels/wainscot", "palette": "baroque", "_about": "the rooms' outer walls panelled like their partitions (they were bare plaster)"}]


def schwerin(add):
    return [{**wall(["ring/outer walls", "ring/court walls"], "panels/schwerin state", above=5.0, below=9.4), "_about": "INSIDE (tools/archgen/interiors.py): the state floor, crimson and gilding"},
            wall(["ring/outer walls", "ring/court walls", "front top storey", "west top storey", "south top storey"], "panels/schwerin room"),
            {"parts": ["ring/floor 1", "ring/floor 2", "ring/floor 3", "ring/floor 4", "ring/floor 5", "ring/floor 6", "ring/floor 7", "ring/floor 8", "ring/floor 9"], "surface": "ceiling", "pattern": "panels/schwerin coffers", "_about": "gilt coffered ceilings"},
            {"surface": "floor", "side": "in", "above": 4.0, "pattern": "timber/basket parquet", "palette": "oak", "_about": "inlaid parquet upstairs"}]


def fulda(add):
    altar(add, "high altar", [0, 0, -45.4, 0], 9.0, 15.0)
    for i, (x, z, a) in enumerate(((-20.6, -3.35, Q), (20.6, -3.35, -Q))): altar(add, f"side altar {i + 1}", [x, 0, z, r3(a)], 5.2, 9.0)
    add("pulpit", comp("pulpit", [[-5.6, 0, 12.9, 0]])); add("font", comp("font", [[11.6, 0, 24.0, 0]]))
    add("choir stalls", comp("choir-stall", [[r3(s * 6.0), 0, r3(-32.0 - .72 * k), r3(-s * Q)] for s in (-1, 1) for k in range(10)]))
    add("seating", zone("seating", 9.6, 17.0, [0, 0, 18.4, r3(Q)]))
    return [*ALTAR("high altar", RED), *ALTAR("side altar 1", RED), *ALTAR("side altar 2", RED), WOOD, MARB("pulpit stone", "font stone"), {"parts": ["choir stall oak", "choir stall desk"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood"},
            {"parts": ["nave piers", "choir piers", "crossing piers", "front/centre", "transept", "nave aisles", "choir aisles", "high choir"], "surface": "wall", "side": "in", "pattern": "panels/fulda wall", "align": "part", "_about": "Dientzenhofer's white stucco: pilasters, panels, a little gold"},
            {"parts": ["dome/dome"], "side": "in", "pattern": "panels/baroque sky"}, {"parts": ["nave vault", "choir vault"], "surface": "ceiling", "pattern": "panels/fulda vault", "_about": "stucco frames on the vaults"},
            {"surface": "floor", "side": "in", "below": 1.5, "pattern": "floors/octagon and dot", "palette": ["#d9d3c6", "#8a7f74", "#e6e1d6", "#6d645c"]}]


def munich(add):
    import church
    church.furnish(add, lambda use, params, at, **kw: {"type": "component", "use": use, "params": params, "at": at, **kw}, naveW=12.6, zAltar=-44.0, stalls=(-38.0, -24.0, 5.6), pulpit=(-4.9, 3.7, 0), font=(9.6, 27.0),
                   cross=(-20.5, 14.0, 11.4))
    add("seating", zone("seating", 9.6, 34.0, [0, 0, 8.0, r3(Q)]))
    return [*church.FINISH]


def jeronimos(add):
    altar(add, "high altar", [142.6, 0, 38.7, -r3(Q)], 7.2, 12.0); add("pulpit", comp("pulpit", [[103.0, 0, 33.4, r3(-Q)]])); add("font", comp("font", [[57.5, 0, 45.5, 0]]))
    for i, z in enumerate((26.4, 51.6)): altar(add, f"transept altar {i + 1}", [112.5, 0, z, 0 if i == 0 else r3(PI)], 4.6, 7.6)
    return [*ALTAR("high altar", ["#d8c9a6", "#bfae88", "#e6dabd", "#a4926c"]), *ALTAR("transept altar 1", RED), *ALTAR("transept altar 2", RED), WOOD, {"parts": ["pulpit stone", "font stone"], "pattern": "stone/ashlar fine", "palette": "lioz"}]


def st_peters(add):
    """the shell was one white hall 44 m high. The real one inside it: the nave's arcades and coffered barrel vault, four piers
    and their pendentives under the dome, the three arms vaulted to the apses, Bernini's baldachin, the Chair in its glory"""
    Y, NW, SP, ZC, RD = 3.0, 12.5, 33.0, -323.0, 20.75; TH = 3.5
    trim, pil, caps = M(), M(), M(); walls = {}
    def run(ax, c0, u0, u1, n):
        """an arcade each side of an arm: along `ax` from u0 to u1, its middle line at c0; pilasters in pairs, the great cornice"""
        L = u1 - u0; bay = L / n; w = min(11.0, bay - 3.4)
        for s in (-1, 1):
            f = c0 + s * NW; o = f + s * TH; yaw = Q if ax == "z" else 0; hi = max(f, o); mid = (u0 + u1) / 2
            walls.setdefault((r3(L), n, r3(w)), []).append([r3(hi) if ax == "z" else r3(mid), Y, r3(mid) if ax == "z" else r3(hi), r3(yaw)])
            def bx(m, a, b, y0, y1, d0, d1):
                lo, up = sorted((f + s * d0, f - s * d1)); (m.box(lo, up, y0, y1, a, b) if ax == "z" else m.box(a, b, y0, y1, lo, up))
            bx(trim, u0, u1, 28.6, 29.8, .05, .5); bx(trim, u0, u1, 29.8, 31.6, .05, .42); bx(trim, u0, u1, 31.6, 33.0, .05, 1.3)
            for k in range(n + 1):
                c = u0 + k * bay; e = [c + 1.0] if k == 0 else [c - 1.0] if k == n else [c - .95, c + .95]
                for q in e: bx(pil, q - .62, q + .62, Y, Y + 1.4, .05, .62); bx(pil, q - .5, q + .5, Y + 1.4, 26.2, .05, .4); bx(caps, q - .56, q + .56, 26.2, 27.6, .05, .5); bx(caps, q - .75, q + .75, 27.6, 28.6, .05, .7)
    run("z", 0, -244.6, -200.4, 3); run("z", 0, -267.6, -249.4, 1); run("z", 0, -296.0, -273.0, 1); run("z", 0, -374.5, -350.0, 1)
    run("x", ZC, 27.0, 52.0, 1); run("x", ZC, -52.0, -27.0, 1)
    for i, ((L, n, w), at) in enumerate(walls.items()):
        add(f"great arcade {i + 1}", {"type": "wall", "width": L, "height": SP - Y, "thickness": TH, "tiers": [{"openings": [{"at": r3((k - (n - 1) / 2) * L / n), "width": w, "sill": 0, "springing": 13.0, "head": {"profile": "semicircular"}, "glass": False} for k in range(n)]}], "at": at, "_about": "the arcades to the aisles"})
    P = [(NW, RD), (RD, NW), (27.0, NW), (27.0, 27.0), (NW, 27.0)]
    add("great piers", {"type": "prism", "plan": {"points": [[x, z] for x, z in P]}, "height": 44.0, "at": [[0, Y, ZC, r3(k * Q)] for k in range(4)], "_about": "the four piers that carry the dome"})
    pn = M(); RT = 20.5                                    # the pendentives: from the arches' line and the piers' cut corners in to the dome's ring
    for k in range(4):
        for loops in ([],):
            for i in range(25):
                th = -PI / 4 + (PI / 2) * i / 24; c, s_ = math.cos(th), math.sin(th); x = RD; z = RD * math.tan(th)
                if abs(z) > NW: t = (RD + NW) / (abs(c) + abs(s_)); x, z = t * c, t * s_; y = SP
                else: y = SP + math.sqrt(max(0, NW * NW - z * z))
                rb = math.hypot(x, z); sec = []
                for j in range(4): v = j / 3; rr = rb + (RT - rb) * math.sin(v * Q); sec.append((rr, y + (47.5 - y) * v))
                sec += [(max(rb, RT) + .7, 47.5), (rb + .7, y)]
                loops.append([(r_ * math.cos(th + k * Q), yy, ZC + r_ * math.sin(th + k * Q)) for r_, yy in sec])
            for A, B in zip(loops, loops[1:]): pn.rings([A, B])
    add("great pendentives", pn.part(_about="the pendentives, gold ground"))
    bar = lambda L: {"type": "barrel", "width": 25.0, "length": r3(L), "springing": SP, "top": 47.0, "head": {"profile": "semicircular"}}
    add("great vault nave", {**bar(44.2), "at": [[0, 0, -200.4, 0]], "_about": "the coffered barrel vault, 46 m up"}); add("great vault chapels", {**bar(18.2), "at": [[0, 0, -249.4, 0]]})
    add("great vault east", {**bar(-273.0 - (ZC + RD)), "at": [[0, 0, -273.0, 0]]}); add("great vault west", {**bar(ZC - RD + 374.5), "at": [[0, 0, r3(ZC - RD), 0]]})
    add("great vault arms", {**bar(52.0 - RD), "at": [[52.0, 0, ZC, r3(Q)], [-52.0, 0, ZC, -r3(Q)]]})
    add("apse arches", {"type": "wall", "width": 57.0, "height": 43.9, "thickness": 1.5, "tiers": [{"openings": [{"at": 0, "width": 25.0, "sill": 0, "springing": 30.0, "head": {"profile": "semicircular"}, "glass": False}]}], "at": [[0, Y, -374.5, 0], [53.5, Y, ZC, r3(Q)], [-53.5, Y, ZC, -r3(Q)]], "_about": "the arch from each arm into its apse"})
    sh = M(); R0, H0 = 20.3, 13.2                                # the apses' half domes: a shell from the wall's head to under the roof
    for cx, cz, t0 in ((0, -376.0, PI), (53.5, ZC, -Q), (-53.5, ZC, Q)):
        for i in range(16):
            for j in range(6):
                q = lambda u, v, e: (cx + (R0 + e) * math.cos(v) * math.cos(u), 33.5 + (H0 + e * .5) * math.sin(v), cz + (R0 + e) * math.cos(v) * math.sin(u))
                u0, u1 = (t0 + PI * a / 16 for a in (i, i + 1)); v0, v1 = (Q * .999 * b / 6 for b in (j, j + 1))
                sh.rings([[q(u0, v0, e), q(u1, v0, e), q(u1, v1, e), q(u0, v1, e)] for e in (0, .3)])
    add("apse shells", sh.part(_about="the apses' half domes"))
    add("great cornice", trim.part(_about="the entablature round the whole church, white and gold")); add("great pilasters", pil.part()); add("great capitals", caps.part())
    # Bernini's baldachin over the papal altar, 28.7 m to its cross
    b, bg = M(), M(); T = 2 * PI
    for sx in (-1, 1):
        for sz in (-1, 1):
            X, Z = sx * 4.4, ZC + sz * 4.0
            b.box(X - 1.15, X + 1.15, Y + 2.4, Y + 2.9, Z - 1.15, Z + 1.15)
            b.rings([[(X + .24 * math.cos(y * 1.05 * sx) + r_ * math.cos(T * k / 12), Y + 2.9 + y, Z + .24 * math.sin(y * 1.05 * sx) + r_ * math.sin(T * k / 12)) for k in range(12)] for y, r_ in [(0, .95), (.3, .95), (.6, .72)] + [(.9 + i * .3, .66 + .07 * math.cos(i * 1.4)) for i in range(36)]])
            bg.lathe([(.6, Y + 14.5), (.7, Y + 14.9), (1.05, Y + 15.8), (1.1, Y + 16.0)], 12, X, Z); b.box(X - 1.1, X + 1.1, Y + 16.0, Y + 18.2, Z - 1.1, Z + 1.1)
            path = [(1 - v, 18.2 + 5.6 * math.sin(v * Q) + 1.0 * math.sin(v * PI)) for v in [i / 8 for i in range(9)]]
            for (p0, y0), (p1, y1) in zip(path, path[1:]): b.rings([[(X * p + d, Y + y + e, Z + (Z - ZC) * (p - 1) + d) for d, e in ((-.3, 0), (.3, 0), (.3, .6), (-.3, .6))] for p, y in ((p0 + .02, y0), (max(.02, p1), y1))])
    for x0, x1, z0, z1 in ((-3.3, 3.3, -5.0, -4.2), (-3.3, 3.3, 4.2, 5.0), (-5.4, -4.6, -3.0, 3.0), (4.6, 5.4, -3.0, 3.0)):
        b.box(x0, x1, Y + 16.6, Y + 18.0, ZC + z0, ZC + z1); bg.box(x0, x1, Y + 18.0, Y + 18.25, ZC + z0 - .1, ZC + z1 + .1)
        n = 8
        for k in range(n):                                     # the bronze hangings, a tassel to each
            a = (k + .5) / n; cx, cz = (x0 + (x1 - x0) * a, (z0 + z1) / 2) if x1 - x0 > 2 else ((x0 + x1) / 2, z0 + (z1 - z0) * a); w_ = .36
            b.box(cx - w_, cx + w_, Y + 15.5, Y + 16.6, ZC + cz - w_, ZC + cz + w_); bg.lathe([(.16, Y + 15.2), (.2, Y + 15.35), (.06, Y + 15.5)], 6, cx, ZC + cz)
    bg.lathe([(.7, Y + 24.3), (.9, Y + 24.7), (.9, Y + 25.3), (.3, Y + 25.7)], 12, 0, ZC).box(-.13, .13, Y + 25.7, Y + 28.7, ZC - .13, ZC + .13).box(-.85, .85, Y + 27.3, Y + 27.56, ZC - .13, ZC + .13); b.box(-4.9, 4.9, Y + 18.2, Y + 18.35, ZC - 4.5, ZC + 4.5).lathe([(1.0, Y + 23.6), (1.2, Y + 24.0), (.7, Y + 24.3)], 12, 0, ZC)
    m = M()
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * 4.4 - 1.35, sx * 4.4 + 1.35, Y, Y + 2.4, ZC + sz * 4.0 - 1.35, ZC + sz * 4.0 + 1.35)
    for i in range(4): m.box(-3.0, 3.0, Y + i * .17, Y + (i + 1) * .17, ZC - 2.6 + i * .32, ZC + 2.6 - i * .32)
    m.box(-2.2, 2.2, Y + .68, Y + 1.75, ZC - .8, ZC + .8)
    add("baldachin marble", m.part(_about="the papal altar and the four plinths")); add("baldachin bronze", b.part(_about="Bernini's baldachin: four twisted columns of bronze")); add("baldachin gilt", bg.part())
    altar(add, "chair altar", [0, Y, -394.4, 0], 12.0, 19.0)
    add("saints plinths", {"type": "prism", "plan": {"rect": [3.0, 2.0]}, "height": 3.4, "at": [[r3(sx * 15.7), Y, r3(ZC + sz * 15.7), r3(math.atan2(-sx, -sz))] for sx in (-1, 1) for sz in (-1, 1)]})
    from statuary import row
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
        for k, v in row(f"pier saint {i + 1}", [(r3(sx * 15.7), Y + 3.4, r3(ZC + sz * 15.7))], kind="woman" if i in (1, 3) else "man", style="roman", stone="limestone", scale=2.8, face=r3(math.atan2(-sz, -sx)), seed=60 + i).items(): add(k, v)
    ALL = [f"great arcade {i + 1}" for i in range(len(walls))]; WARM = ["#e9e1d0", "#d6c9b0", "#f3ede0", "#bfae90"]
    return [*ALTAR("chair altar", ["#6d5a3a", "#54452c", "#8a7348", "#b0935a"]), {"parts": ["baldachin gilt", "great capitals"], **GILT}, {"parts": ["baldachin bronze"], "color": "#4a3823", "accent": "#a07a34", "pat": "metal", "_about": "dark bronze, gold on it"},
            MARB("baldachin marble", "saints plinths"), {"parts": ["great pilasters", "great cornice"], "pattern": "stone/marble", "palette": WARM},
            {"parts": ["great vault nave", "great vault chapels", "great vault east", "great vault west", "great vault arms", "nave", "nave chapels", "cross"], "surface": "ceiling", "pattern": "panels/peters coffers", "_about": "white and gold coffers"},
            {"parts": ["great pendentives", "apse shells"], "pattern": "painted/gold mosaic", "_about": "gold mosaic"},
            {"parts": [*ALL, "apse arches", "great piers"], "surface": "wall", "pattern": "panels/peters wall", "align": "part"},
            wall(["nave", "nave chapels", "cross", "north apse", "south apse", "west apse"], "panels/peters wall"),
            {"parts": ["dome/drum a", "dome/drum b", "dome base", "dome"], "surface": "wall", "side": "in", "pattern": "panels/peters drum", "align": "part"}]


def us_capitol(add):
    """the rotunda's painted walls and coffered dome; the two chambers of Congress, which were empty floors"""
    F = 12.5
    def chamber(tag, X, rows, r0, step, seat):
        hw, hd, zc = 17.0, 14.0, -6.5; door = lambda at: {"at": at, "width": 1.8, "sill": 0, "springing": 2.7, "head": {"profile": "flat"}, "glass": False}
        for k, (w, yaw, at) in enumerate(((2 * hw, 0, [X, zc - hd]), (2 * hw, PI, [X, zc + hd]), (2 * hd, Q, [X - hw, zc]), (2 * hd, -Q, [X + hw, zc]))):
            add(f"{tag} chamber wall {k + 1}", {"type": "wall", "width": r3(w + .6), "height": 12.95, "thickness": .5, "tiers": [{"h": 5.5, "openings": [door(-7.0), door(7.0)]}, {"openings": [{**door(0), "springing": 2.4}] if k == 2 else []}], "at": [[at[0], F, at[1], r3(yaw)]]})
        a, s, g = M(), M(), M(); z0 = zc - hd + 5.0            # the desks in half rounds before the rostrum
        for i in range(rows):
            r = r0 + i * step; n = max(6, int(PI * r / 1.0))
            for k in range(n):
                t0, t1 = PI * (k + .06) / n + .0, PI * (k + .94) / n; tm = (t0 + t1) / 2
                if any(abs(tm - c) * r < .75 for c in (PI * .25, PI * .5, PI * .75)): continue
                q = lambda rr, t: (X + rr * math.cos(t), z0 + rr * math.sin(t))
                if r * math.sin(tm) + z0 > zc + hd - 2.0 or abs(r * math.cos(tm)) > hw - 1.6: continue
                blk = lambda m, ra, rb, y0, y1: m.rings([[(q(rr, t)[0], F + y, q(rr, t)[1]) for rr, t in ((ra, t0), (rb, t0), (rb, t1), (ra, t1))] for y in (y0, y1)])
                if seat == "desk": blk(a, r, r + .5, .68, .76); blk(a, r, r + .06, 0, .68)
                blk(s, r + .72, r + 1.15, 0, .46); blk(s, r + 1.12, r + 1.2, .46, 1.0)
        zb = zc - hd
        a.box(X - 4.2, X + 4.2, F, F + .5, zb, zb + 3.4).box(X - 2.6, X + 2.6, F + .5, F + 1.0, zb, zb + 2.2).box(X - 1.9, X + 1.9, F + 1.0, F + 2.0, zb + 1.5, zb + 2.1).box(X - 3.6, X + 3.6, F + .5, F + 1.3, zb + 2.7, zb + 3.3)
        a.box(X - .5, X + .5, F + 1.0, F + 2.5, zb + .3, zb + .5)
        ga = M()                                                # the visitors' gallery round three sides
        for x0, x1, za, zz in ((X - hw, X - hw + 3.0, zc - hd, zc + hd), (X + hw - 3.0, X + hw, zc - hd, zc + hd), (X - hw + 3.0, X + hw - 3.0, zc + hd - 3.0, zc + hd)): ga.box(x0, x1, F + 5.2, F + 5.5, za, zz)
        for x0, x1, za, zz in ((X - hw + 2.85, X - hw + 3.0, zc - hd, zc + hd - 2.85), (X + hw - 3.0, X + hw - 2.85, zc - hd, zc + hd - 2.85), (X - hw + 2.85, X + hw - 2.85, zc + hd - 3.0, zc + hd - 2.85)): ga.box(x0, x1, F + 5.5, F + 6.4, za, zz); g.box(x0 - .03, x1 + .03, F + 6.4, F + 6.48, za - .03, zz + .03)
        for x, z in [(X + s_ * (hw - 2.8), zc - hd + 2.5 + 7.6 * k) for s_ in (-1, 1) for k in range(4)] + [(X + 5.6 * k, zc + hd - 2.8) for k in (-1, 0, 1)]: ga.lathe([(.32, F), (.32, F + .3), (.22, F + .4), (.19, F + 4.7), (.32, F + 5.0), (.32, F + 5.2)], 10, x, z)
        xs = X - hw - 1.95; ze = steps(ga, xs - .65, xs + .65, 4.75, -1, F, F + 5.5)                       # the stair up to it, in the corridor behind the wall
        ga.box(xs - .65, X - hw, F + 5.2, F + 5.5, ze - 2.3, ze)
        for x, z in ((xs - .5, ze - 2.15), (xs - .5, ze - .15), (X - hw - .4, ze - 2.15)): ga.box(x - .12, x + .12, F, F + 5.2, z - .12, z + .12)
        for x0, x1, za, zz in ((xs - .65, xs - .59, ze - 2.3, ze), (xs - .65, X - hw - .4, ze - 2.3, ze - 2.24), (xs + .65, X - hw - .4, ze - .06, ze)): ga.box(x0, x1, F + 5.5, F + 6.5, za, zz)
        add(tag + " desks", a.part(_about="the members' desks and the rostrum")); add(tag + " seats", s.part()); add(tag + " gallery", ga.part(_about="the visitors' gallery")); add(tag + " gilt", g.part())
        add(tag + " carpet", {"type": "box", "width": 2 * hw - .5, "length": 2 * hd - .5, "height": .02, "at": [[X, F, zc, 0]]})
    chamber("senate", 87.75, 4, 4.2, 2.1, "desk"); chamber("house", -87.75, 8, 4.0, 1.45, "bench")
    C = ["senate chamber wall", "house chamber wall"]
    g = M()                                                     # the rotunda's cornices, under and over the painted frieze
    for y0, y1, r0 in ((F + 8.8, F + 9.4, 14.0), (F + 12.4, F + 13.2, 13.7)):
        for k in range(36):
            q = lambda r_, a: (r_ * math.cos(a), r_ * math.sin(a)); a0, a1 = 2 * PI * (k + .0) / 36, 2 * PI * (k + 1) / 36
            g.rings([[(q(r_, a)[0], y, q(r_, a)[1]) for r_, a in ((r0, a0), (14.75, a0), (14.75, a1), (r0, a1))] for y in (y0, y1)])
    add("rotunda cornices", g.part())
    return [{"parts": ["senate desks", "house desks"], "color": "#5a3520", "accent": "#3a2114", "pat": "wood", "_about": "INSIDE (tools/archgen/interiors.py): mahogany"}, {"parts": ["senate seats", "house seats"], "color": "#5b2f22", "accent": "#432016", "pat": "plain", "_about": "leather"},
            {"parts": ["senate gilt", "house gilt"], **GILT}, {"parts": ["senate gallery", "house gallery", "rotunda cornices"], "pattern": "stone/marble", "palette": "carrara"},
            {"parts": ["senate carpet"], "pattern": "panels/capitol carpet", "palette": ["#27406e", "#1d3157", "#b99a4e"]}, {"parts": ["house carpet"], "pattern": "panels/capitol carpet"},
            {"parts": ["senate extension", "house extension", "central block", "senate connector", "house connector", "west projection"], "surface": "ceiling", "pattern": "panels/capitol coffers"},
            {"parts": ["senate extension roof", "house extension roof", "central block roof", "senate connector roof", "house connector roof"], "surface": "ceiling", "pattern": "panels/capitol coffers"},
            {"parts": C, "surface": "wall", "pattern": "panels/capitol chamber", "align": "part"},
            {"parts": ["rotunda", "rotunda doors"], "surface": "wall", "pattern": "panels/capitol rotunda", "align": "part", "_about": "sandstone pilasters, the great history paintings, the frieze over them"},
            {"parts": ["dome/dome"], "side": "in", "above": 72.0, "pattern": "panels/baroque sky", "_about": "Brumidi's Apotheosis: its kind"},
            {"parts": ["dome/dome", "dome/attic", "dome/drum"], "side": "in", "pattern": "panels/capitol coffers"},
            {"parts": ["dome skirt base", "dome skirt", "dome skirt band", "dome skirt base cornice"], "surface": "wall", "within": [-14.9, -14.9, 14.9, 14.9], "pattern": "panels/capitol frieze", "_about": "the frieze of American history round the drum's foot: its kind"},
            {"surface": "wall", "side": "in", "above": 12.4, "below": 25.6, "pattern": "panels/capitol chamber", "align": "above"}]


def parliament(add):
    """Budapest: the sixteen-sided dome hall with its pillars, kings and star vault round the Holy Crown; the two chambers"""
    F, T = 0.0, 2 * PI; st, gi, ri = M(), M(), M(); from statuary import row
    P = lambda r_, a: (r_ * math.cos(a), r_ * math.sin(a))
    for k in range(16):
        a = T * (k + .5) / 16; x, z = P(13.6, a)
        st.lathe([(1.15, F), (1.15, F + 1.0), (.8, F + 1.3), (.72, F + 15.6)], 12, x, z); gi.lathe([(.72, F + 15.6), (.95, F + 16.0), (.85, F + 16.4), (1.25, F + 17.4), (1.25, F + 17.8)], 12, x, z)
        for r1, y1, n in ((0.4, 25.3, 10), (19.0, 23.8, 5)):               # the star vault's ribs, in to the crown and out to the wall
            pts = [(13.6 + (r1 - 13.6) * i / n, F + 17.7 + (y1 - F - 17.7) * math.sin(Q * i / n)) for i in range(n + 1)]; ca, sa = math.cos(a), math.sin(a)
            ri.rings([[(r_ * ca - e * sa, y + d, r_ * sa + e * ca) for e, d in ((-.17, 0), (.17, 0), (.17, .45), (-.17, .45))] for r_, y in pts])
        for v in row(f"dome king {k + 1}", [(r3(12.2 * math.cos(a)), F + 5.6, r3(12.2 * math.sin(a)))], kind="man", style="gothic", stone="gold", scale=1.35, face=r3(math.atan2(-math.sin(a), -math.cos(a))), seed=120 + k).items(): add(*v)
        st.lathe([(.12, F + 4.6), (.62, F + 5.2), (.62, F + 5.6)], 8, *P(12.2, a)); st.rings([[(r_ * math.cos(a) - e * math.sin(a), y, r_ * math.sin(a) + e * math.cos(a)) for r_, e in ((12.0, -.2), (13.2, -.2), (13.2, .2), (12.0, .2))] for y in (F + 5.2, F + 5.55)])
    PLAN = json.load(open(os.path.join(ROOT, "assets/architecture/parliament.json")))["parts"]          # (the shells had no rooms marked in them: their walls took the outside's stone)
    for k, v in PLAN.items():
        if v.get("type") == "enclosure" and (k == "dome hall" or k.endswith(("range walls", "spine walls", "risalit walls", "chamber walls", "pavilion walls", "link walls", "stair hall walls", "land front walls", "frontispiece walls", "river centre walls"))):
            add(k + " room", {"type": "interior", "plan": v["plan"], "height": v["height"], "at": v["at"]})
    add("dome hall pillars", st.part(_about="the sixteen pillars, a gilt king on each")); add("dome hall gilt", gi.part()); add("dome hall ribs", ri.part(_about="the star vault's gilt ribs"))
    c, cg = M(), M(); c.lathe([(2.0, F), (2.0, F + .18), (1.7, F + .18), (1.7, F + .36), (.75, F + .36), (.75, F + 1.15)], 16); cg.lathe([(.2, F + 1.2), (.24, F + 1.3), (.24, F + 1.45), (.14, F + 1.6), (.03, F + 1.66)], 12).box(-.02, .02, F + 1.62, F + 1.82, -.02, .02)
    cg.lathe([(.3, F + 1.15), (.3, F + 1.2)], 12); add("crown stand", c.part(_about="the Holy Crown's stand under the dome")); add("holy crown", cg.part())
    w_, s_, g_, cp = M(), M(), M(), M()
    for X in (60.0, -60.0):
        H = 13.6; zb = -H                                         # benches in a horseshoe toward the speaker's rostrum, a gallery on three sides
        for i in range(6):
            r = 4.2 + 1.45 * i; n = max(8, int(PI * r / 1.0))
            for k in range(n):
                t0, t1 = PI * (k + .05) / n, PI * (k + .95) / n; tm = (t0 + t1) / 2
                if any(abs(tm - q) * r < .65 for q in (PI * .2, PI * .5, PI * .8)): continue
                blk = lambda m, ra, rb, y0, y1: m.rings([[(X + rr * math.cos(t), F + y, -4.2 + rr * math.sin(t)) for rr, t in ((ra, t0), (rb, t0), (rb, t1), (ra, t1))] for y in (y0, y1)])
                blk(w_, r, r + .42, .72, .8); blk(w_, r, r + .06, 0, .72); blk(s_, r + .66, r + 1.05, 0, .46); blk(s_, r + 1.02, r + 1.1, .46, 1.0)
        w_.box(X - 4, X + 4, F, F + .6, zb, zb + 3.6).box(X - 2.4, X + 2.4, F + .6, F + 1.2, zb, zb + 2.2).box(X - 1.8, X + 1.8, F + 1.2, F + 2.2, zb + 1.6, zb + 2.2).box(X - 3.4, X + 3.4, F + .6, F + 1.5, zb + 2.9, zb + 3.5).box(X - 2.6, X + 2.6, F + 1.2, F + 6.4, zb, zb + .35)
        g_.box(X - 2.8, X + 2.8, F + 6.4, F + 6.8, zb, zb + .5)
        ZT = -7.85                                                # (the corner turrets stand in the hall: the side galleries run from the back pair through the front pair, whose doors parliament.py opens)
        for y in (6.0, 11.4):
            for x0, x1, z0, z1 in ((X + H - 2.8, X + H, ZT, H), (X - H + 2.8, X + H - 2.8, H - 2.8, H)): cp.box(x0, x1, F + y, F + y + .3, z0, z1)
            W0 = X - H; hx = W0 + 1.25; f0, f1 = F + y + .3, F + y + 1.2       # the stairs: up along the wall, then back up on the inner side; each opening railed
            if y < 7: ze = steps(cp, W0, hx - .05, -7.2, 1, F, F + 6.3); holed(cp, W0, W0 + 2.8, F + y, f0, ZT, H, W0, hx, ze - 5.2, ze); cp.box(hx, hx + .08, f0, f1, ze - 5.2, ze).box(W0, hx + .08, f0, f1, ze - 5.28, ze - 5.2)
            else: ze = steps(cp, hx + .1, W0 + 2.35, 7.0, -1, F + 6.3, F + 11.7); holed(cp, W0, W0 + 2.8, F + y, f0, ZT, H, hx, W0 + 2.65, ze, ze + 5.2); cp.box(hx - .08, hx, f0, f1, ze, ze + 5.2).box(hx - .08, W0 + 2.65, f0, f1, ze + 5.2, ze + 5.28)
            for x0, x1, z0, z1 in ((W0 + 2.65, W0 + 2.8, ZT, H - 2.65), (X + H - 2.8, X + H - 2.65, ZT, H - 2.65), (W0 + 2.65, X + H - 2.65, H - 2.8, H - 2.65)): cp.box(x0, x1, f0, f1, z0, z1); g_.box(x0 - .04, x1 + .04, f1, f1 + .1, z0 - .04, z1 + .04)
        for x, z in [(X + q * (H - 2.6), z) for q in (-1, 1) for z in (-7.4, -2.7, 2.0, 6.9)] + [(X + 4.4 * k, H - 2.6) for k in (-1, 1)]:
            for y0, y1 in ((0, 6.0), (6.3, 11.4)): st_ = (.3, .2); cp.lathe([(st_[0], F + y0), (st_[0], F + y0 + .3), (st_[1], F + y0 + .4), (st_[1], F + y1 - .7)], 10, x, z); g_.lathe([(st_[1], F + y1 - .7), (.34, F + y1 - .15), (.34, F + y1)], 10, x, z)
    sm, sg, sc = M(), M(), M()                                    # the ceremonial hall between the porch and the dome: marble columns, gilt lamps, the red carpet
    for k in range(6):
        for q in (-1, 1): x, z = q * 5.4, -56.5 + 5.6 * k; sm.lathe([(.75, F), (.75, F + .9), (.55, F + 1.1), (.5, F + 8.2)], 14, x, z); sg.lathe([(.5, F + 8.2), (.62, F + 8.5), (.58, F + 8.8), (.85, F + 9.5), (.85, F + 9.8)], 14, x, z)
    for q in (-1, 1): sm.box(q * 5.4 - .6, q * 5.4 + .6, F + 9.8, F + 10.7, -59.0, -25.5); sg.box(q * 5.4 - .7, q * 5.4 + .7, F + 10.7, F + 10.95, -59.0, -25.5)
    for k in range(5):
        for q in (-1, 1): x, z = q * 4.0, -53.7 + 5.6 * k; sg.lathe([(.3, F), (.26, F + .15), (.06, F + .4), (.05, F + 2.4), (.12, F + 2.5), (.28, F + 2.9), (.22, F + 3.3), (.02, F + 3.5)], 10, x, z)
    sc.box(-1.6, 1.6, F, F + .02, -73.0, -14.6); [sc.box(min(a, b), max(a, b), F, F + .02, -1.3, 1.3) for a, b in ((-44.4, -20.8), (20.8, 44.4))]
    add("stair hall columns", sm.part(_about="the ceremonial hall's marble columns")); add("stair hall gilt", sg.part()); add("stair hall carpet", sc.part())
    add("chamber desks", w_.part(_about="the horseshoes of oak benches and the speaker's rostrum")); add("chamber seats", s_.part()); add("chamber galleries", cp.part(_about="two tiers of galleries")); add("chamber gilt", g_.part())
    RM = ["#8d463c", "#74352f", "#a35a4d", "#d2b7a4"]
    return [{"parts": ["dome hall gilt", "dome hall ribs", "chamber gilt", "holy crown", "stair hall gilt"], **GILT}, {"parts": ["stair hall carpet"], "color": "#8c1f26", "accent": "#c79a45"}, {"parts": ["stair hall roof", "land front roof", "land link roof", "river link roof"], "surface": "ceiling", "pattern": "painted/starry vault"}, {"parts": ["dome hall pillars", "crown stand", "stair hall columns"], "pattern": "stone/marble", "palette": ["#cdb596", "#b0967a", "#e2d0b6", "#8d7158"]},
            {"parts": ["chamber desks"], "color": "#6a4526", "accent": "#402813", "pat": "wood"}, {"parts": ["chamber seats"], "color": "#6e2a28", "accent": "#521d1c", "pat": "plain"}, {"parts": ["chamber galleries"], "pattern": "stone/marble", "palette": RM},
            {"parts": ["dome hall", "dome hall roof"], "surface": "ceiling", "pattern": "panels/parliament stars", "_about": "blue and gold star vault"}, {"parts": ["south chamber roof", "north chamber roof"], "surface": "ceiling", "pattern": "panels/schwerin coffers"},
            wall(["dome hall"], "panels/parliament hall"), wall(["south chamber walls", "north chamber walls"], "panels/parliament chamber"),
            wall(["south river range walls", "south river risalit walls", "south land range walls", "south spine walls", "south cross range walls", "north river range walls", "north river risalit walls", "north land range walls", "north spine walls", "north cross range walls", "south end pavilion walls", "north end pavilion walls"], "panels/parliament hall")]


def albrechtsburg(add):
    CASTLE = ["elbe wing north", "elbe wing middle", "elbe wing south", "west wing", "projection", "south wing", "north block"]; D = json.load(open(os.path.join(ROOT, "assets/architecture/albrechtsburg.json")))["parts"]
    for k in CASTLE: add(k + " room", {"type": "interior", "plan": D[k]["plan"], "height": D[k]["height"], "at": D[k]["at"]})
    yaw = -1.2549; ox, oz = -8.9633, 43.8029; c, s = math.cos(yaw), math.sin(yaw); L = lambda x, z: (r3(ox + x * c + z * s), r3(oz - x * s + z * c)); Y = 32.0      # (Meissen Cathedral stands askew: x across, -z toward the choir)
    at = lambda x, z, a=0: [L(x, z)[0], Y, L(x, z)[1], r3(yaw + a)]
    altar(add, "cathedral altar", at(0, -16.3), 4.6, 7.6); add("cathedral pulpit", comp("pulpit", [at(-3.6, -7.3)])); add("cathedral font", comp("font", [at(0, 14.0)]))
    add("cathedral seating", zone("seating", 7.0, 17.0, at(0, 2.5, Q)))   # (the lay altar, before the rood screen that closes the choir)
    return [*ALTAR("cathedral altar", ["#a08a68", "#84704f", "#c2ad8a", "#6d5a3e"]), WOOD, {"parts": ["pulpit stone", "font stone"], "pattern": "stone/ashlar fine", "palette": "sandstone"},
            {"parts": ["elbe wing north", "elbe wing middle", "elbe wing south", "west wing", "projection", "south wing", "north block"], "surface": "wall", "side": "in", "pattern": "panels/schwerin room", "scale": 1.2, "_about": "the castle's painted rooms"}]


def topkapi(add):
    """the pavilions of the Third and Fourth Courts were empty shells finished in the outside's stone: the Holy Mantle's four
    domed rooms, the Treasury's, tiled and painted; the pages' halls; the library's sofas and book cupboards"""
    D = json.load(open(os.path.join(ROOT, "assets/architecture/topkapi.json")))["parts"]; Y = 8.0
    HALLS = ["has oda dorm", "dorm ne1", "dorm ne2", "seferli", "dorm se", "sofa kiosk", "mecidiye kiosk", "sofa mosque", "agas mosque"]; FINE = ["holy mantle", "treasury pavilion"]
    for k in HALLS + FINE:
        if not D[k].get("interior"): add(k + " room", {"type": "interior", "plan": D[k]["plan"], "height": D[k]["height"], "at": D[k]["at"]})
    arch = lambda at, w=3.4: {"at": at, "width": w, "sill": 0, "springing": 3.6, "head": {"profile": "pointed", "spread": .6}, "glass": False}
    part = lambda L, h, ops, at: {"type": "wall", "width": L, "height": h, "thickness": .9, "tiers": [{"openings": [arch(o) for o in ops]}], "at": at}
    add("mantle walls", part(33.6, 9.9, (-8.4, 8.4), [[280.15, Y, -24.35, 0], [280.6, Y, -24.8, r3(Q)]]) | {"_about": "the walls between the four domed rooms, an arch in each"})
    add("treasury walls", part(22.2, 10.9, (0,), [[r3(x + .45), Y, 83.4, r3(Q)] for x in (244.0, 258.0, 272.0)]))
    w, g, c, gl = M(), M(), M(), M()
    X, Z = 289.5, -34.0                                        # the relics' room: the silver canopy over the casket
    for sx in (-1, 1):
        for sz in (-1, 1): g.lathe([(.16, Y), (.16, Y + .2), (.08, Y + .3), (.08, Y + 3.0), (.14, Y + 3.1)], 8, X + sx * 1.5, Z + sz * 1.5)
    g.box(X - 1.7, X + 1.7, Y + 3.1, Y + 3.35, Z - 1.7, Z + 1.7).lathe([(1.6, Y + 3.35), (1.45, Y + 3.9), (.9, Y + 4.4), (.12, Y + 4.7), (.2, Y + 4.9), (.02, Y + 5.3)], 16, X, Z); w.box(X - 1.2, X + 1.2, Y, Y + .5, Z - 1.2, Z + 1.2); g.box(X - .6, X + .6, Y + .5, Y + 1.0, Z - .4, Z + .4)
    def sofa(x0, x1, z0, z1, y): w.box(x0, x1, y, y + .32, z0, z1); c.box(x0 + .05, x1 - .05, y + .32, y + .5, z0 + .05, z1 - .05)
    def case(x, z, y, L=1.8):
        w.box(x - L / 2, x + L / 2, y, y + .85, z - .4, z + .4); gl.box(x - L / 2 + .05, x + L / 2 - .05, y + .85, y + 1.5, z - .35, z + .35); g.box(x - .22, x + .22, y + .85, y + 1.15, z - .12, z + .12)
    sofa(264.0, 279.0, -8.9, -8.1, Y); sofa(263.4, 264.2, -23.5, -9.2, Y)
    for x in (237.4, 251.0, 265.0, 278.4):
        for dx in (-3.2, 3.2): case(x + dx, 78.6, Y); case(x + dx, 88.4, Y)
    w.box(249.9, 252.1, Y, Y + .5, 82.4, 84.4); g.box(250.2, 251.8, Y + .5, Y + .95, 82.7, 84.1).box(250.2, 251.8, Y + .95, Y + 1.9, 84.0, 84.15)      # a throne, gilt
    LY = 9.6
    for x0, x1, z0, z1 in ((219.2, 220.1, 21.6, 23.4), (225.8, 226.8, 21.9, 23.4), (225.8, 226.8, 16.6, 18.2)): sofa(x0, x1, z0, z1, LY)
    add("palace woodwork", w.part(_about="platforms, cases: walnut inlaid with mother of pearl")); add("palace gilt", g.part()); add("palace cushions", c.part()); add("palace glass", gl.part())
    add("mantle lamps", {"type": "item", "item": "items/furniture/chandelier", "at": [[271.6, r3(Y + 9.8), -16.4, 0], [288.6, r3(Y + 9.8), -16.4, 0], [271.6, r3(Y + 9.8), -33.4, 0]], "solid": False})
    ROOF = [k + " roof" for k in HALLS + FINE] + FINE + HALLS; IZ = ["holy mantle", "mantle walls", "sofa mosque", "agas mosque", "library arm north", "library arm south", "library arm east"]
    return [{"parts": ["palace gilt"], **GILT}, {"parts": ["palace woodwork"], "color": "#5a3a22", "accent": "#b9a27a", "pat": "wood"}, {"parts": ["palace cushions"], "pattern": "panels/ottoman brocade"}, {"parts": ["palace glass"], "color": "#a9c3c6", "accent": "#94b0b4", "pat": "plain"},
            {"parts": IZ, "surface": "wall", "side": "in", "below": 13.0, "pattern": "tiles/iznik carnation", "palette": "iznik"}, {"parts": IZ, "surface": "wall", "side": "in", "above": 13.0, "pattern": "painted/kalemisi", "palette": "iznik"},
            {"parts": ["library", "treasury pavilion", "treasury walls"], "surface": "wall", "side": "in", "above": 11.6, "pattern": "painted/kalemisi", "palette": "iznik"}, {"parts": ["library", "treasury pavilion", "treasury walls"], "surface": "wall", "side": "in", "below": 11.6, "pattern": "panels/ottoman marble", "align": "part"},
            {"parts": ["mecidiye kiosk", "sofa kiosk"], "surface": "wall", "side": "in", "pattern": "panels/schwerin room"}, {"parts": HALLS, "surface": "wall", "side": "in", "pattern": "panels/ottoman hall", "align": "part"},
            {"parts": ["library dome"], "side": "in", "pattern": "painted/kalemisi", "palette": "iznik"},
            {"parts": ROOF, "surface": "ceiling", "pattern": "painted/caisson", "palette": "divan-green"},
            {"surface": "floor", "above": 7.5, "below": 9.0, "within": [262.4, -42.5, 297.9, -7.1], "pattern": "panels/ottoman carpet"}, {"surface": "floor", "above": 7.5, "below": 9.0, "within": [229.8, 71.4, 284.5, 95.4], "pattern": "floors/octagon and dot", "palette": ["#dcd4c4", "#7d3a34", "#e9e2d4", "#5d6f66"]}]


def rooms_of(add, name, keys):
    """marks the shells that are rooms as rooms, so that the inside's finishes reach them"""
    D = json.load(open(os.path.join(ROOT, f"assets/architecture/{name}.json")))["parts"]
    for k in keys:
        if not D[k].get("interior"): add(k + " room", {"type": "interior", "plan": D[k]["plan"], "height": D[k]["height"], "at": D[k]["at"]})
    return [*keys, *[k + " roof" for k in keys if k + " roof" in D]]


def drachenburg(add):
    K = ["house", "south wing", "corner wing", "gable bay", "stair hall", "kunsthalle", "kunsthalle risalit", "north wing", "vorburg"]; ALL = rooms_of(add, "drachenburg", K)
    return [wall(["kunsthalle", "kunsthalle risalit"], "panels/drachen gallery"), wall(["stair hall", "vorburg"], "panels/drachen stone"), wall(K, "panels/drachen oak"), {"surface": "wall", "side": "in", "above": 4.0, "pattern": "panels/drachen oak", "align": "part"}, {"surface": "ceiling", "side": "in", "pattern": "panels/oak coffers"},
            {"parts": ALL, "surface": "ceiling", "pattern": "panels/oak coffers", "_about": "carved oak ceilings"}, {"surface": "floor", "side": "in", "pattern": "timber/basket parquet", "palette": "oak"}]


def zwinger(add):
    P = ["mathematisch-physikalischer salon", "porzellanpavillon", "franzoesischer pavillon", "deutscher pavillon", "wallpavillon", "glockenspielpavillon"]; G = ["langgalerie west", "langgalerie east", "bogengalerie ws", "bogengalerie wn", "bogengalerie es", "bogengalerie en"]
    D = json.load(open(os.path.join(ROOT, "assets/architecture/zwinger.json")))["parts"]; P = [k for k in D if D[k].get("type") == "enclosure" and any(k.startswith(q.split(" ")[0]) for q in P)]
    ALL = rooms_of(add, "zwinger", P + G)
    return [wall(P, "panels/zwinger salon"), wall(G, "panels/zwinger gallery"), {"parts": ALL, "surface": "ceiling", "pattern": "panels/fulda vault", "_about": "stucco ceilings"}, {"surface": "ceiling", "side": "in", "pattern": "panels/fulda vault"},
            {"surface": "floor", "side": "in", "pattern": "floors/octagon and dot", "palette": ["#dfd6c6", "#8c5b4c", "#ece5d8", "#6f7f74"]}]


def grand_palace(add):
    K = ["chakri east pavilion", "chakri east wing", "chakri centre", "chakri west wing", "chakri west pavilion", "moon satharn", "sommuthi thevaraj", "boromphiman", "boromphiman wing", "boromphiman front"]
    ALL = rooms_of(add, "grand-palace", K)
    return [{"parts": ["mondop"], "surface": "wall", "side": "in", "pattern": "panels/thai murals", "align": "part"}, wall(["moon satharn", "sommuthi thevaraj"], "panels/thai murals"), wall(K, "panels/chakri hall"),
            {"parts": ALL, "surface": "ceiling", "pattern": "panels/thai ceiling", "_about": "red lacquer sown with gilt stars"}, {"surface": "ceiling", "side": "in", "pattern": "panels/thai ceiling"}]


def milan(add):
    import church
    church.furnish(add, lambda use, params, at, **kw: {"type": "component", "use": use, "params": params, "at": at, **kw}, naveW=16.7, zAltar=-57.0, stalls=(-53.0, -40.0, 7.2), pulpit=(-6.6, -17.6, 0), font=(17.0, 40.0), cross=(-38.6, 19.0, 15.6),
                   side=[(s * 39.4, -46.0, 0) for s in (-1, 1)])
    return [*church.FINISH]


def steps(m, x0, x1, z, dz, y0, y1, run=.245):
    """a straight stair as a mesh: from z in the direction dz (+-1), y0 to y1: the z where it arrives (no steeper: the walker takes the riser two steps on for a wall)"""
    n = max(1, round((y1 - y0) / .135)); h = (y1 - y0) / n
    for i in range(n): a, b = sorted((z + dz * run * i, z + dz * run * (i + 1))); m.box(x0, x1, max(y0, y0 + h * (i + 1) - .4), y0 + h * (i + 1), a, b)
    return z + dz * run * n


def holed(m, x0, x1, y0, y1, z0, z1, hx0, hx1, hz0, hz1):
    """a slab with a stair's opening in it"""
    for a, b, c, d in ((x0, x1, z0, hz0), (x0, x1, hz1, z1), (x0, hx0, hz0, hz1), (hx1, x1, hz0, hz1)):
        if b - a > .01 and d - c > .01: m.box(a, b, y0, y1, c, d)


def florence(add):
    Z, Y = -28.75, .3; m = M(); n = 8                          # Bandinelli's octagonal choir under the dome, the high altar in it
    for k in range(8):
        if k in (1, 2): continue                                 # (open toward the nave)
        a0, a1 = [PI / 8 + 2 * PI * j / 8 for j in (k, k + 1)]
        for r0, r1, y0, y1 in ((8.6, 9.0, 0, 1.3), (8.5, 9.1, 1.3, 1.5)): m.rings([[(r_ * math.cos(a), Y + y, Z + r_ * math.sin(a)) for r_, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))] for y in (y0, y1)])
    for i in range(3): m.box(-3.4 + i * .4, 3.4 - i * .4, Y + i * .17, Y + (i + 1) * .17, Z - 3.0 + i * .4, Z + 2.0 - i * .4)
    m.box(-1.9, 1.9, Y + .51, Y + 1.55, Z - 1.0, Z + .1); add("dome choir", m.part(_about="the octagonal choir under the dome, the high altar in the middle"))
    x = M(); x.box(-.07, .07, Y + 1.55, Y + 4.1, Z - .85, Z - .72).box(-.75, .75, Y + 3.2, Y + 3.34, Z - .85, Z - .72)
    for q in (-1.5, -1.0, 1.0, 1.5): x.lathe([(.12, Y + 1.55), (.03, Y + 1.7), (.03, Y + 2.3), (.07, Y + 2.35)], 6, q, Z - .6)
    add("altar gilt", x.part())
    return [MARB("dome choir"), {"parts": ["altar gilt"], **GILT}, {"parts": ["inner dome"], "side": "in", "pattern": "panels/last judgement", "align": "part", "_about": "Vasari's and Zuccari's Last Judgement, its tiers of figures (the kind)"},
            {"parts": ["nave arcade"], "surface": "wall", "side": "in", "below": 25.0, "pattern": "stone/ashlar fine", "palette": ["#a9a08b", "#978e79", "#b6ad98", "#857c68"], "_about": "the nave's arcades in grey-brown pietra forte"},
            {"parts": ["octagon", "octagon pier"], "surface": "wall", "side": "in", "below": 22.0, "pattern": "stone/ashlar fine", "palette": ["#a9a08b", "#978e79", "#b6ad98", "#857c68"]}]


def maria_laach(add):
    m, g, w = M(), M(), M(); Z = -31.0; Y = CHOIR_Y              # the ciborium (c. 1270): six columns, an open canopy of ribs over the high altar
    m.box(-1.3, 1.3, Y, Y + 1.05, Z - .6, Z + .6)
    P = [(2.1 * math.cos(PI / 6 + PI * k / 3), Z + 1.9 * math.sin(PI / 6 + PI * k / 3)) for k in range(6)]
    for x, z in P: m.lathe([(.26, Y), (.26, Y + .2), (.14, Y + .35), (.13, Y + 3.0), (.26, Y + 3.35), (.28, Y + 3.5)], 10, x, z); m.pinnacle(x, Y + 4.3, z, .3, 1.3)
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        L = math.hypot(x1 - x0, z1 - z0); ux, uz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -uz * .14, ux * .14
        for i in range(8):                                        # an arch between each two columns, its spandrel filled to the cornice
            a, b = L * i / 8, L * (i + 1) / 8; f = lambda s_: Y + 3.5 + .62 * math.sin(PI * min(1, max(0, s_ / L)))
            c = [(a, f(a)), (b, f(b)), (b, Y + 4.4), (a, Y + 4.4)]; m.rings([[(x0 + ux * s_ + e * nx, y, z0 + uz * s_ + e * nz) for s_, y in c] for e in (-1, 1)])
    for x, z in P:
        pts = [(1 - v, Y + 4.4 + 1.7 * math.sin(v * Q)) for v in [i / 6 for i in range(7)]]; m.rings([[(x * q + d * .1, y + e, Z + (z - Z) * q + d * .1) for d, e in ((-1, 0), (1, 0), (1, .2), (-1, .2))] for q, y in pts[:-1] + [(.04, pts[-1][1])]])
    g.lathe([(.12, Y + 6.1), (.3, Y + 6.4), (.1, Y + 6.8), (.16, Y + 7.0), (.01, Y + 7.6)], 8, 0, Z); add("ciborium", m.part(_about="the ciborium over the high altar")); add("ciborium gilt", g.part())
    add("seating", zone("seating", 6.4, 20.0, [0, 0, 0, r3(Q)])); add("choir stalls", comp("choir-stall", [[r3(q * 3.7), 0, r3(-17.6 - .72 * k), r3(-q * Q)] for q in (-1, 1) for k in range(8)]))
    return [{"parts": ["ciborium gilt"], **GILT}, {"parts": ["ciborium"], "pattern": "stone/marble", "palette": ["#b9b2a4", "#978f80", "#d0c9ba", "#7c7466"]}, {"parts": ["choir stall oak", "choir stall desk"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood"},
            {"parts": ["apse"], "surface": "wall", "side": "in", "above": 9.5, "pattern": "painted/gold mosaic", "_about": "the apse's gold mosaic (1911)"}, 
            {"parts": ["nave"], "surface": "wall", "side": "in", "below": 3.2, "pattern": "stone/ashlar fine", "palette": "sandstone-grey", "_about": "the piers' tufa and basalt"}]


def matthias(add):
    yaw = -1.199; ox, oz = -36.9416, 14.4029; c, s = math.cos(yaw), math.sin(yaw); Y = 12.0; at = lambda x, z, a=0, y=0: [r3(ox + x * c + z * s), Y + y, r3(oz - x * s + z * c), r3(yaw + a)]
    U = lambda use, l, **kw: {"type": "component", "use": "furniture/" + use, "params": {}, "at": l, **kw}
    add("church high altar", U("winged-altar", [at(0, -25.6)], _about="the Matthias Church's neo-Gothic high altar")); add("church pulpit", U("pulpit", [at(-3.4, -9.6)])); add("church font", U("font", [at(3.2, 20.0)]))
    add("church seating", zone("seating", 7.0, 24.0, at(0, 5.5, Q))); add("church stalls", U("choir-stall", [at(q * 3.0, -17.4 - .72 * k, -q * Q) for q in (-1, 1) for k in range(7)]))
    import church
    IN = ["church/pier", "church/piers", "church/shafts", "church/arcade", "church/aisle wall"]
    return [*church.FINISH, {"parts": ["church/aisle wall", "church/arcade", "church west front"], "surface": "wall", "side": "in", "pattern": "panels/matthias wall", "align": "part", "_about": "Szekely's and Lotz's painted walls: ornament in ochre, red and green over every stone"},
            {"parts": ["church/piers", "church/pier", "church/arcade piers", "church/shafts"], "pattern": "panels/matthias pier"}, {"parts": ["church/high vault", "church/aisle vault", "church/vault", "church/webs", "church/high webs", "church/aisle webs"], "surface": "ceiling", "pattern": "panels/matthias vault"},
            {"surface": "ceiling", "side": "in", "pattern": "panels/matthias vault"}, {"surface": "floor", "side": "in", "pattern": "floors/octagon and dot", "palette": ["#c9b48e", "#7a3a2c", "#d8c7a4", "#3f5a4a"]}]


def st_marks(add):
    m, g, a = M(), M(), M(); Y, Z = .12, 13.2                     # the iconostasis (1394): eight columns, the architrave, the cross between the apostles
    m.box(-6.4, -1.4, Y, Y + 1.2, Z - .2, Z + .2).box(1.4, 6.4, Y, Y + 1.2, Z - .2, Z + .2).box(-6.5, 6.5, Y + 4.4, Y + 5.0, Z - .32, Z + .32)
    for x in (-6.1, -4.5, -3.0, -1.55, 1.55, 3.0, 4.5, 6.1): a.lathe([(.2, Y + 1.2), (.2, Y + 1.35), (.15, Y + 1.45), (.14, Y + 3.9)], 10, x, Z); g.lathe([(.14, Y + 3.9), (.24, Y + 4.25), (.24, Y + 4.4)], 8, x, Z)
    g.box(-.08, .08, Y + 5.0, Y + 7.6, Z - .06, Z + .06).box(-.8, .8, Y + 6.5, Y + 6.66, Z - .06, Z + .06)
    from statuary import row
    for k in range(12): x = (k - 5.5) * 1.02; x += .35 * (1 if x > 0 else -1); [add(*v) for v in row(f"iconostasis saint {k + 1}", [(r3(x), Y + 5.0, Z)], kind="man", style="roman", stone="marble", scale=.8, face=r3(-Q), seed=160 + k).items()]
    ZA = 24.0; m.box(-1.5, 1.5, Y, Y + 1.1, ZA - .7, ZA + .7).box(-2.4, 2.4, Y + 4.6, Y + 5.1, ZA - 2.0, ZA + 2.0)
    for x in (-2.1, 2.1):
        for z in (-1.7, 1.7): a.lathe([(.28, Y), (.28, Y + .3), (.2, Y + .45), (.18, Y + 4.1), (.3, Y + 4.4), (.3, Y + 4.6)], 12, x, ZA + z)
    m.lathe([(2.3, Y + 5.1), (1.2, Y + 6.2), (.1, Y + 6.9)], 4, 0, ZA, PI / 4); pala = M(); pala.box(-1.4, 1.4, Y + 1.1, Y + 3.2, ZA + .5, ZA + .62)
    add("iconostasis", m.part(_about="the choir screen and the ciborium over St Mark's altar")); add("iconostasis columns", a.part()); add("iconostasis gilt", g.part(_about="the screen's capitals and its cross")); add("pala d'oro", pala.part(_about="the Pala d'Oro on the high altar"))
    return [{"parts": ["pala d'oro", "iconostasis gilt"], **GILT}, {"parts": ["iconostasis columns"], "pattern": "stone/marble", "palette": ["#5d6f63", "#46574c", "#7f9184", "#33413a"]}, {"parts": ["iconostasis"], "pattern": "stone/marble", "palette": "marble-rose"},
            {"surface": "floor", "side": "in", "pattern": "floors/cosmati", "_about": "the mosaic pavement: wheels and lozenges of coloured marble"}]


def byodo_in(add):
    g, w, c = M(), M(), M(); Y, X = 1.17, -1.7                   # Jocho's Amida (1053), facing the pond (+x)
    w.box(X - 1.6, X + 1.6, Y, Y + .3, -1.9, 1.9).box(X - 1.45, X + 1.45, Y + .3, Y + .5, -1.75, 1.75)
    g.lathe([(1.15, Y + .5), (.95, Y + .62), (.72, Y + .75), (.72, Y + .9), (1.05, Y + 1.05), (1.38, Y + 1.3), (1.42, Y + 1.42), (1.2, Y + 1.44)], 24, X, 0)
    O = lambda x, y, rx, rz, z=0, n=16: [(x + rx * math.cos(2 * PI * i / n), y, z + rz * math.sin(2 * PI * i / n)) for i in range(n)]
    B = Y + 1.44
    g.rings([O(X + .15, B - .02, .8, 1.1), O(X + .18, B + .16, .9, 1.22), O(X + .12, B + .38, .74, 1.05), O(X, B + .5, .5, .7)])                       # the crossed legs
    g.rings([O(X - .1, B + .3, .4, .52), O(X - .1, B + .8, .36, .48), O(X - .1, B + 1.25, .38, .62), O(X - .1, B + 1.48, .3, .52), O(X - .1, B + 1.6, .14, .18), O(X - .08, B + 1.7, .13, .15)])   # the body
    for q in (-1, 1): g.rings([O(X - .1, B + 1.42, .16, .16, q * .52, 10), O(X - .05, B + .95, .15, .15, q * .68, 10), O(X + .12, B + .62, .14, .14, q * .6, 10), O(X + .4, B + .52, .12, .2, q * .24, 10), O(X + .42, B + .44, .06, .1, q * .2, 10)])
    g.rings([O(X - .05, B + 1.66, .14, .13), O(X - .04, B + 1.82, .25, .22), O(X - .05, B + 2.02, .27, .24), O(X - .07, B + 2.2, .22, .2), O(X - .08, B + 2.27, .13, .12), O(X - .08, B + 2.38, .1, .1), O(X - .08, B + 2.44, .02, .02)])
    def halo(cy, r, x0, x1): g.rings([[(x, cy + r * math.cos(2 * PI * i / 28) * (1.35 if math.cos(2 * PI * i / 28) > 0 else 1), r * math.sin(2 * PI * i / 28)) for i in range(28)] for x in (x0, x1)])
    halo(B + .9, 1.45, X - .85, X - .75); g.box(X - .95, X - .7, Y + .5, B + .1, -.35, .35)
    g.box(X - 1.5, X + 1.5, 6.35, 6.6, -1.7, 1.7).box(X - 1.35, X + 1.35, 6.15, 6.35, -1.55, 1.55); c.lathe([(.75, 6.12), (.9, 6.05), (.3, 6.0), (.05, 5.9)], 24, X, 0)
    for x in (X - 1.4, X + 1.4):
        for z in (-1.6, 1.6): c.box(x - .03, x + .03, 6.6, 7.78, z - .03, z + .03)
    add("amida dais", w.part(_about="the black-lacquered dais")); add("amida", g.part(_about="the Amida Nyorai on his lotus, the halo of flames behind, the square canopy over him")); add("amida canopy", c.part())
    return [{"parts": ["amida", "amida canopy"], **GILT}, {"parts": ["amida dais"], "color": "#1d1614", "accent": "#0f0b0a"},
            {"surface": "wall", "side": "in", "above": 4.35, "parts": ["chudo moya", "chudo"], "pattern": "panels/cloud bodhisattvas", "_about": "the bodhisattvas on clouds, carved and hung on the walls (52 of them)"}]


def caerphilly(add):
    w, s, g = M(), M(), M(); Y = .4                              # the great hall: the dais and high table at the west end, the hearth, the long tables
    s.box(-8.0, -5.4, Y, Y + .3, -12.4, -6.1).box(.1, 1.7, Y, Y + .18, -10.0, -8.4)
    def table(x0, x1, z, y, d=.42): w.box(x0, x1, y + .72, y + .8, z - d, z + d); [w.box(x - .05, x + .05, y, y + .72, z - d + .06, z + d - .06) for x in (x0 + .3, x1 - .3)]
    def bench(x0, x1, z, y): w.box(x0, x1, y + .42, y + .48, z - .15, z + .15); [w.box(x - .04, x + .04, y, y + .42, z - .12, z + .12) for x in (x0 + .3, x1 - .3)]
    w.box(-6.7, -5.9, Y + 1.02, Y + 1.1, -11.6, -7.0); [w.box(-6.6, -6.0, Y + .3, Y + 1.02, z - .05, z + .05) for z in (-11.2, -7.4)]
    for z in (-11.0, -9.3, -7.6): w.box(-7.6, -7.1, Y + .3, Y + .8, z - .3, z + .3).box(-7.7, -7.6, Y + .3, Y + 1.7, z - .3, z + .3)
    table(2.2, 5.4, -11.6, Y); bench(2.2, 5.4, -10.9, Y)
    for i, (lx, lz) in enumerate(((0, -.22), (0, .02), (0, .26), (-.24, 0), (.02, 0), (.27, 0))): u = Y + .18 + .15 * (i // 3); (g.box(.3, 1.5, u, u + .15, -9.28 + lz, -9.12 + lz) if i < 3 else g.box(.82 + lx, .98 + lx, u, u + .15, -9.75, -8.65))
    add("hall tables", w.part(_about="the high table on the dais, the lords' seats, a long table with its bench")); add("hall dais", s.part(_about="the dais and the open hearth")); add("hearth logs", g.part())
    I = [-8.05, -12.6, 6.05, -5.95]
    return [{"parts": ["hall tables"], "pattern": "timber/planks", "palette": "walnut"}, {"parts": ["hearth logs"], "color": "#3a2a20", "accent": "#d0622a", "pat": "wood"}, {"parts": ["hall dais"], "pattern": "stone/ashlar fine", "palette": "sandstone-grey"},
            {"parts": ["hall roof"], "surface": "ceiling", "pattern": "timber/boards", "palette": "walnut"}, {"surface": "floor", "within": I, "above": .3, "below": .5, "pattern": "floors/terracotta", "palette": "terracotta"},
            {"parts": ["hall front", "hall ends", "inner ward"], "surface": "wall", "within": I, "below": 6.0, "pattern": "panels/hall limewash", "align": "part", "_about": "limewash lined out as stones in red, a hanging's frieze above: how a 13th-century hall was painted"}]


def djenne(add):
    m, b, k = M(), M(), M(); Y = 3.0
    for i in range(8): z = 4.26 + 2.49 * i; m.box(-22.6, 26.7, Y, Y + .025, z - .62, z + .62)          # straw mats down each aisle between the piers
    F = 25.0; pts = [(-.95, 0), (-.95, 2.4), (-.75, 3.0), (-.4, 3.45), (0, 3.7), (.4, 3.45), (.75, 3.0), (.95, 2.4), (.95, 0)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): b.rings([[(2.05 + x * e, Y + y * (1 if e == 1 else 1.08), z) for x, y, e in ((x0, y0, 1), (x1, y1, 1), (x1, y1, 1.28), (x0, y0, 1.28))] for z in (F - .28, F)])
    k.rings([[(2.05 + x, Y + y, z) for x, y in pts] for z in (F - .06, F)]); b.box(4.6, 5.7, Y, Y + .5, F - 1.1, F).box(4.6, 5.7, Y + .5, Y + 1.0, F - .55, F)
    add("prayer mats", m.part(_about="woven straw mats over the sand")); add("mihrab", b.part(_about="the mihrab's moulded banco arch, the imam's steps beside it")); add("mihrab niche", k.part())
    return [{"parts": ["prayer mats"], "pattern": "panels/straw mat"}, {"parts": ["mihrab"], "pattern": "stone/plaster", "palette": "mud-plaster"}, {"parts": ["mihrab niche"], "color": "#e4d8bd", "accent": "#cfc09f"}]


def erechtheion(add):
    g, m = M(), M(); Y = .6                                       # Callimachus' golden lamp, never put out, its bronze palm to the roof
    g.lathe([(.35, Y), (.3, Y + .12), (.08, Y + .3), (.06, Y + 1.5), (.3, Y + 1.7), (.36, Y + 1.85), (.1, Y + 1.88)], 14, 2.2, 6.2)
    g.lathe([(.07, Y + 1.88), (.05, Y + 5.2), (.12, Y + 5.3)], 8, 2.2, 6.2)
    for i in range(8): a = i * PI / 4; g.rings([[(2.2 + r_ * math.cos(a) - e * math.sin(a), y + v, 6.2 + r_ * math.sin(a) + e * math.cos(a)) for e, v in ((-h, 0), (h, 0), (h, .03), (-h, .03))] for r_, y, h in ((.05, Y + 5.2, .05), (.5, Y + 5.6, .13), (.95, Y + 5.45, .1), (1.2, Y + 5.05, .02))])
    for x in (-4.1, -2.2, 3.4): m.box(x - .55, x + .55, Y, Y + .15, -.6, .35).box(x - .45, x + .45, Y + .15, Y + .95, -.5, .25).box(x - .53, x + .53, Y + .95, Y + 1.1, -.58, .33)
    add("golden lamp", g.part(_about="Callimachus' golden lamp with its bronze palm, before Athena Polias")); add("west altars", m.part(_about="the altars of Poseidon-Erechtheus, Boutes and Hephaistos in the west rooms"))
    return [{"parts": ["golden lamp"], **GILT}, {"parts": ["west altars"], "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["roof"], "surface": "ceiling", "pattern": "panels/greek coffers", "_about": "coffers, gilt stars on blue"},
            {"surface": "wall", "within": [-5.25, -10.8, 5.25, 10.8], "above": 7.6, "pattern": "panels/greek band", "align": "above"}]


def potala(add):
    Y, X0, X1, Z0, Z1 = 100.0, -28.9, 20.9, -54.9, -17.1; m, r, g, c, w = M(), M(), M(), M(), M()
    for i in range(7):
        for j in range(5):
            x, z = -4.0 + (i - 3) * 6.6, -48.0 + j * 6.4
            if i == 3: continue                                 # (the middle aisle is left clear from the door to the shrine)
            r.box(x - .28, x + .28, Y, Y + 3.7, z - .28, z + .28); w.box(x - .55, x + .55, Y + 3.7, Y + 4.0, z - .34, z + .34).box(x - 1.3, x + 1.3, Y + 4.0, Y + 4.4, z - .3, z + .3)
    for j in range(5): w.box(X0, X1, Y + 4.4, Y + 5.0, -48.0 + j * 6.4 - .25, -48.0 + j * 6.4 + .25)
    m.box(-24.5, 16.5, Y, Y + .5, -54.6, -51.0)
    for k, x in enumerate((-21.0, -12.5, -4.0, 4.5, 13.0)):      # the gilt tomb stupas (chorten): throne, steps, vase, thirteen rings, sun and moon
        s, b = (1.12 if k == 2 else .95), Y + .5; g.box(x - 1.35 * s, x + 1.35 * s, b, b + .9 * s, -52.8 - 1.35 * s, -52.8 + 1.35 * s)
        for i in range(3): q = (1.15 - i * .17) * s; g.box(x - q, x + q, b + (.9 + i * .17) * s, b + (1.07 + i * .17) * s, -52.8 - q, -52.8 + q)
        g.lathe([(r_ * s, b + y * s) for r_, y in ((.62, 1.41), (.86, 2.0), (.8, 2.25), (.3, 2.45), (.34, 2.6), (.28, 2.62), (.1, 3.35), (.34, 3.4), (.3, 3.47), (.05, 3.5), (.17, 3.62), (.02, 3.8))], 16, x, -52.8)
    for x in [-22.0 + 1.0 * i for i in range(37)]:                # butter lamps along the shrine's edge
        g.lathe([(.09, Y + .5), (.03, Y + .56), (.03, Y + .62), (.11, Y + .72), (.0, Y + .73)], 8, x, -51.25)
    for q in (-1, 1):
        for k in range(3): x = -4.0 + q * (1.9 + 1.0 * k); c.box(x - .35, x + .35, Y, Y + .22, -44.6, -22.0)       # the monks' long cushions either side of the aisle
    add("chapel pillars", r.part(_about="the hall's red pillars")); add("chapel brackets", w.part(_about="carved bracket capitals and beams")); add("chapel shrine", m.part()); add("chapel cushions", c.part())
    add("chapel stupas", g.part(_about="the Dalai Lamas' gilt tomb stupas, rows of butter lamps before them"))
    # THE GREAT EAST HALL of the White Palace: sixty-four pillars, the throne facing the door, the monks' cushions in rows
    F, HX, HZ = 78.8, (82.0, 110.4), (-53.8, -25.8); P, B, C, T, L = M(), M(), M(), M(), M(); zs = [-39.8 + (j - 3.5) * 3.1 for j in range(8)]; xs = [87.0 + i * 3.05 for i in range(8)]
    for z in zs:
        for x in xs: P.box(x - .24, x + .24, F, F + 4.5, z - .24, z + .24); B.box(x - .5, x + .5, F + 4.5, F + 4.8, z - .3, z + .3).box(x - 1.15, x + 1.15, F + 4.8, F + 5.2, z - .26, z + .26)
        B.box(HX[0], HX[1], F + 5.2, F + 5.75, z - .24, z + .24)
    for k in range(10): x = 83.6 + 2.8 * k; B.box(x - .1, x + .1, F + 5.75, F + 6.0, HZ[0], HZ[1])
    for z in (-50.65, -47.55, -44.45, -35.15, -32.05, -28.95): C.box(87.6, 107.8, F, F + .2, z - .5, z + .5)
    T.box(82.1, 85.6, F, F + .45, -42.6, -37.0).box(82.3, 84.6, F + .45, F + 1.5, -41.1, -38.5); L.box(82.25, 82.45, F + 1.5, F + 3.6, -41.0, -38.6).box(82.2, 84.7, F + 1.5, F + 1.6, -41.2, -38.4); C.box(82.6, 84.4, F + 1.6, F + 1.9, -40.8, -38.8)
    for q in (-1, 1):
        L.lathe([(.4, F + .45), (.3, F + .6), (.1, F + .8), (.09, F + 1.1), (.42, F + 1.5), (.45, F + 1.55), (.1, F + 1.56)], 14, 85.0, -39.8 + q * 2.1)
        for k in range(5): z = -39.8 + q * (4.4 + 1.9 * k); T.box(82.1, 83.5, F, F + 1.1, z - .7, z + .7); L.lathe([(.42, F + 1.1), (.5, F + 1.2), (.3, F + 1.45), (.36, F + 1.8), (.26, F + 2.1), (.13, F + 2.2), (.17, F + 2.4), (.1, F + 2.6), (.02, F + 2.75)], 12, 82.85, z)
    add("east hall pillars", P.part(_about="the White Palace's great east hall: its sixty-four red pillars")); add("east hall brackets", B.part()); add("east hall cushions", C.part()); add("east hall throne", T.part(_about="the Dalai Lamas' throne and the shrine tables beside it")); add("east hall gilt", L.part(_about="the throne's gilt back, images on the shrine, the great butter lamps"))
    hall = {"within": [HX[0] - .1, HZ[0] - .1, HX[1] + .1, HZ[1] + .1]}
    return [{"parts": ["east hall gilt"], **GILT}, {"parts": ["east hall pillars"], "color": "#9c2f22", "accent": "#7a2218"}, {"parts": ["east hall brackets"], "pattern": "panels/tibetan beam"}, {"parts": ["east hall cushions"], "color": "#8f2f2a", "accent": "#c98a2e"},
            {"parts": ["east hall throne"], "color": "#7a2a20", "accent": "#c79a45"}, {"parts": ["white palace hall walls"], "surface": "wall", **hall, "pattern": "panels/tibetan murals", "scale": 1.28, "align": "part"},
            {"parts": ["white palace hall roof"], "surface": "ceiling", "pattern": "timber/boards", "palette": "walnut"}, {"parts": ["white palace"], "surface": "floor", **hall, "pattern": "timber/planks", "palette": "walnut"},
            {"parts": ["white palace porch hall", "white palace"], "surface": "wall", "within": [112.8, -34.2, 118.25, -21.8], "above": 53.6, "below": 60.2, "pattern": "panels/tibetan murals", "scale": 1.28, "align": "above", "_about": "the entrance hall on the porch: its murals"},
            {"parts": ["white palace porch hall roof"], "surface": "ceiling", "pattern": "timber/boards", "palette": "walnut"},
            {"parts": ["white palace hall passage"], "color": "#8f3a2c", "accent": "#7a2f24"}, {"parts": ["chapel stupas"], **GILT}, {"parts": ["chapel pillars"], "color": "#9c2f22", "accent": "#7a2218"}, {"parts": ["chapel brackets"], "pattern": "panels/tibetan beam"}, {"parts": ["chapel shrine"], "color": "#7a2a20", "accent": "#c79a45"},
            {"parts": ["chapel cushions"], "color": "#8f2f2a", "accent": "#c98a2e"}, {"parts": ["red palace top storey"], "surface": "wall", "side": "in", "pattern": "panels/tibetan murals", "align": "part", "_about": "the murals: enthroned lamas in rows, the valance painted above"},
            {"parts": ["red palace top roof"], "surface": "ceiling", "pattern": "timber/boards", "palette": "walnut"}, {"surface": "floor", "within": [X0, Z0, X1, Z1], "above": 99.9, "below": 100.1, "pattern": "timber/planks", "palette": "walnut"}]


def harem_hall(add):
    """the Imperial Hall (Hünkâr Sofası) in the Harem's block on the Golden Road: tiles, the throne's canopy, the gallery"""
    Y, X0, X1, Z0, Z1 = 8.0, 213.2, 232.8, -61.0, -45.5; w, g, c, m = M(), M(), M(), M(); X = 223.0
    add("harem hall room", {"type": "interior", "plan": {"rect": [r3(X1 - X0), r3(Z1 - Z0)]}, "height": 11.0, "at": [[X, Y, r3((Z0 + Z1) / 2), 0]], "_about": "the Imperial Hall's inside"})
    m.box(X0, X1, Y, Y + .35, Z0, Z0 + 4.2)                      # the raised end: the Sultan's throne under its canopy, sofas either side
    w.box(X - 1.5, X + 1.5, Y + .35, Y + .8, Z0 + .3, Z0 + 2.3); c.box(X - 1.4, X + 1.4, Y + .8, Y + 1.0, Z0 + .4, Z0 + 2.2)
    for x in (X - 1.8, X + 1.8):
        for z in (Z0 + .3, Z0 + 2.6): g.lathe([(.14, Y + .35), (.14, Y + .6), (.07, Y + .7), (.07, Y + 3.6), (.13, Y + 3.75)], 8, x, z)
    g.box(X - 2.1, X + 2.1, Y + 3.75, Y + 4.05, Z0 + .05, Z0 + 2.9).lathe([(1.7, Y + 4.05), (1.5, Y + 4.6), (.8, Y + 5.1), (.12, Y + 5.4), (.18, Y + 5.6), (.02, Y + 6.0)], 14, X, Z0 + 1.45)
    for a, b in ((X0 + .1, X - 2.6), (X + 2.6, X1 - .1)): w.box(a, b, Y + .35, Y + .7, Z0 + .05, Z0 + 1.0); c.box(a + .05, b - .05, Y + .7, Y + .88, Z0 + .08, Z0 + .95)
    for q in (-1, 1):                                             # the marble columns and arches' beams under the gallery on both sides, the dome's lamp
        xs = X + q * 7.0; xe = X1 if q > 0 else X0; a, b = sorted((xs - q * .3, xe)); s0, s1 = sorted((xe, xe - q * 1.1)); h0, h1 = sorted((xe, xe - q * 1.2)); ze = steps(m, s0, s1, Z1 - .7, -1, Y, Y + 5.35); holed(m, a, b, Y + 5.0, Y + 5.35, Z0 + 4.2, Z1, h0, h1, ze, ze + 4.6); g.box(xe - q * 1.24 - .04, xe - q * 1.24 + .04, Y + 5.35, Y + 6.25, ze, ze + 4.6).box(h0, h1, Y + 5.35, Y + 6.25, ze + 4.6, ze + 4.66)
        for k in range(4): z = Z0 + 5.2 + k * 3.1; m.lathe([(.36, Y), (.36, Y + .25), (.24, Y + .4), (.22, Y + 4.4), (.4, Y + 4.8), (.42, Y + 5.0)], 12, xs, z)
        for k in range(12): z = Z0 + 4.5 + k * .95; g.box(xs - q * .25 - .04, xs - q * .25 + .04, Y + 5.35, Y + 6.2, z - .04, z + .04)
        g.box(xs - q * .25 - .05, xs - q * .25 + .05, Y + 6.2, Y + 6.3, Z0 + 4.2, Z1)
    g.box(X - .02, X + .02, Y + 5.0, Y + 14.0, -53.02, -52.98).box(X - 1.5, X + 1.5, Y + 4.95, Y + 5.05, -53.04, -52.96).box(X - .04, X + .04, Y + 4.95, Y + 5.05, -54.5, -51.5)
    for i in range(20):
        a0, a1 = 2 * PI * i / 20, 2 * PI * (i + 1) / 20; g.rings([[(X + r_ * math.cos(a), y, -53.0 + r_ * math.sin(a)) for r_, a in ((1.44, a0), (1.6, a0), (1.6, a1), (1.44, a1))] for y in (Y + 4.9, Y + 5.1)])
        g.lathe([(.03, Y + 5.1), (.09, Y + 5.2), (.09, Y + 5.3)], 6, X + 1.52 * math.cos(a0), -53.0 + 1.52 * math.sin(a0))
    c.box(X - 4.5, X + 4.5, Y, Y + .03, Z0 + 4.6, Z1 - 1.0)
    add("harem hall marble", m.part(_about="the raised end, the columns under the galleries")); add("harem hall wood", w.part(_about="the throne's seat and the sofas")); add("harem hall gilt", g.part(_about="the throne's canopy, the galleries' rails, the lamp ring")); add("harem hall cushions", c.part())
    I = [X0 - .15, Z0 - .15, X1 + .15, Z1 + .15]
    return [{"parts": ["harem hall gilt"], **GILT}, {"parts": ["harem hall wood"], "color": "#5a3b24", "accent": "#c79a45"}, {"parts": ["harem hall cushions"], "color": "#8a2430", "accent": "#c79a45"}, {"parts": ["harem hall marble"], "pattern": "stone/marble", "palette": "carrara"},
            {"parts": ["harem imperial hall", "harem hall front"], "surface": "wall", "within": I, "below": 12.6, "pattern": "tiles/iznik carnation", "scale": 2.0, "_about": "INSIDE: Iznik tiles to the galleries, painted plaster over them"},
            {"parts": ["harem imperial hall", "harem hall front"], "surface": "wall", "within": I, "above": 12.6, "below": 13.4, "pattern": "tiles/iznik frieze"},
            {"parts": ["harem imperial hall", "harem hall front", "harem hall ceiling"], "surface": "wall", "within": I, "above": 13.4, "pattern": "painted/kalemisi", "scale": 2.0},
            {"parts": ["harem hall ceiling", "harem hall dome"], "surface": "ceiling", "pattern": "painted/kalemisi"}]


def chinked():
    """Teotihuacan's walls as restored: volcanic stones laid in broken courses in pale clay, small dark stones pressed into the joints"""
    import random; g = random.Random(7); W, H, N = 2.4, 1.8, 6; h = H / N; big, small = [], []
    for j in range(N):
        n = 6 + j % 2; cuts = sorted(-W / 2 + W * (i + g.uniform(-.22, .22)) / n for i in range(1, n)); xs = [-W / 2, *cuts, W / 2]; y = -H / 2 + h * (j + .5)
        for a, b in zip(xs, xs[1:]): big.append({"shape": "rect", "r": .05, "w": r3(b - a - .07), "h": r3(h - g.uniform(.06, .1)), "at": [r3((a + b) / 2), r3(y)], "fill": g.choice((1, 1, 2, 2, 3)), "vary": .14})
        x = -W / 2 + .05
        while x < W / 2 - .05: small.append({"shape": "ellipse", "rx": r3(g.uniform(.016, .03)), "ry": r3(g.uniform(.012, .02)), "at": [r3(x), r3(min(H / 2 - .02, y + h / 2 - .005))], "fill": 4}); x += g.uniform(.07, .13)
    return {"size": [W, H], "res": 512, "palette": ["#a3957f", "#8b7c6c", "#7c6d60", "#7f6253", "#50453e"], "ground": 0, "_about": chinked.__doc__, "layers": big + small + [{"field": "cloud", "colors": [2, 0], "freq": 3, "amount": 1.1, "alpha": .16}]}


def teotihuacan(add):
    """the Palace of Quetzalpapalotl's patio, painted: red merlons, carved pillars, the portico's murals and beams"""
    X, Z, Y = -122.5, -677.5, 27.7; beams, floor, mer = M(), M(), M()
    for q in (-1, 1):
        for k in range(19): x = X - 13.05 + 1.45 * k; beams.box(x - .12, x + .12, Y + 4.42, Y + 4.7, Z + min(q * 6.9, q * 13.55), Z + max(q * 6.9, q * 13.55))
        for k in range(9): z = Z - 5.8 + 1.45 * k; beams.box(X + min(q * 6.9, q * 13.55), X + max(q * 6.9, q * 13.55), Y + 4.42, Y + 4.7, z - .12, z + .12)
    for a, b in ((-13.5, -6.8), (6.8, 13.5)): floor.box(X - 13.5, X + 13.5, Y, Y + .03, Z + a, Z + b); floor.box(X + a, X + b, Y, Y + .03, Z - 6.8, Z + 6.8)
    add("quetzalpapalotl beams", beams.part(_about="the portico's roof beams")); add("quetzalpapalotl portico floor", floor.part(_about="the portico's burnished red plaster floor"))
    return [{"parts": ["quetzalpapalotl beams"], "pattern": "timber/boards", "palette": "walnut"}, {"parts": ["quetzalpapalotl portico floor"], "color": "#a5503c", "accent": "#8f4232"},
            {"parts": ["quetzalpapalotl pillars"], "pattern": "panels/quetzal pillar", "align": "part"}, {"parts": ["quetzalpapalotl merlons"], "color": "#a8412f", "accent": "#8d3324"},
            {"parts": ["quetzalpapalotl walls"], "surface": "wall", "within": [X - 13.75, Z - 13.75, X + 13.75, Z + 13.75], "pattern": "panels/teotihuacan mural", "align": "part"},
            {"parts": ["quetzalpapalotl roof", "quetzalpapalotl roof 2"], "surface": "wall", "pattern": "panels/teotihuacan frieze", "align": "part"}]


def harem_rooms(add):
    """the Valide Sultan's hall and Murad III's Privy Chamber, off the Golden Road"""
    Y = 8.0; T, w, g, c, m = [M() for _ in range(5)]; R = []
    for tag, x0, x1, z0, z1, H, far in (("valide hall", 198.5, 210.8, -58.0, -45.5, 8.0, "z"), ("privy chamber", 235.0, 249.5, -45.2, -35.2, 7.0, "x")):
        X, Z = (x0 + x1) / 2, (z0 + z1) / 2; add(f"harem {tag} room", {"type": "interior", "plan": {"rect": [r3(x1 - x0), r3(z1 - z0)]}, "height": H, "at": [[r3(X), Y, r3(Z), 0]]})
        L = (x1 - x0) if far == "x" else (z1 - z0); W = (z1 - z0) if far == "x" else (x1 - x0)
        P = (lambda u, v: (x1 - u, Z + v)) if far == "x" else (lambda u, v: (X + v, z0 + u))       # (u from the far wall, v across)
        def bx(k, u0, u1, v0, v1, y0, y1): (a, b), (p, q) = P(u0, v0), P(u1, v1); k.box(min(a, p), max(a, p), Y + y0, Y + y1, min(b, q), max(b, q))
        bx(m, 0, 4.4, -W / 2, W / 2, 0, .35)                      # the raised end with its sofas, a canopied bed in either corner
        bx(w, .05, 1.0, -W / 2 + 2.9, W / 2 - 2.9, .35, .7); bx(c, .08, .95, -W / 2 + 3.0, W / 2 - 3.0, .7, .88)
        for q in (-1, 1):
            v = q * (W / 2 - 1.4); bx(w, .1, 2.5, v - 1.2, v + 1.2, .35, .8); bx(c, .15, 2.45, v - 1.15, v + 1.15, .8, 1.02)
            for u in (.2, 2.5):
                for e in (-1.15, 1.15): x, z = P(u, v + e); g.lathe([(.1, Y + .35), (.1, Y + .6), (.05, Y + .7), (.05, Y + 3.0), (.1, Y + 3.1)], 8, x, z)
            bx(g, .05, 2.65, v - 1.3, v + 1.3, 3.1, 3.35); x, z = P(1.35, v); g.lathe([(1.2, Y + 3.35), (1.0, Y + 3.8), (.5, Y + 4.2), (.08, Y + 4.4), (.12, Y + 4.55), (.02, Y + 4.8)], 12, x, z)
        v = W / 2                                                 # the fireplace under its tall gilt hood, on one side; the marble wall fountain on the other
        bx(m, 5.6, 7.8, v - .5, v, 0, 1.7); x, z = P(6.7, v - .06); a, b = (.95, .5) if far == "x" else (.5, .95)
        g.rings([[(x - a * k, Y + y, z - b * k), (x + a * k, Y + y, z - b * k), (x + a * k, Y + y, z + b * k), (x - a * k, Y + y, z + b * k)] for y, k in ((1.7, .95), (2.4, .8), (3.6, .35), (4.5, .06))])
        bx(m, 6.0, 7.6, -v, -v + .16, .3, 3.0)
        for k, y in enumerate((.7, 1.4, 2.1)): bx(m, 6.35 + .1 * k, 7.25 - .1 * k, -v + .16, -v + .5 - .07 * k, y, y + .12)
        bx(c, 4.8, L - 1.0, -W / 2 + 2.2, W / 2 - 2.2, 0, .03)
        x, z = P(L / 2 + .8, 0); g.box(x - .02, x + .02, Y + 3.1, Y + H, z - .02, z + .02).lathe([(.6, Y + 3.0), (.75, Y + 3.06), (.75, Y + 3.14), (.6, Y + 3.2)], 16, x, z)
        for k in range(12): t = 2 * PI * k / 12; g.lathe([(.03, Y + 3.14), (.07, Y + 3.25), (.06, Y + 3.4)], 6, x + .72 * math.cos(t), z + .72 * math.sin(t))
        I = [r3(x0 - .15), r3(z0 - .15), r3(x1 + .15), r3(z1 + .15)]; names = ["harem valide", "harem valide front"] if far == "z" else ["harem privy", "harem privy front"]
        R += [{"parts": names, "surface": "wall", "within": I, "below": 11.6, "pattern": "tiles/iznik carnation", "scale": 2.0}, {"parts": names, "surface": "wall", "within": I, "above": 11.6, "below": 12.4, "pattern": "tiles/iznik frieze"},
              {"parts": names, "surface": "wall", "within": I, "above": 12.4, "pattern": "painted/kalemisi", "scale": 2.0}, {"parts": [f"harem {tag} ceiling"], "surface": "ceiling", "pattern": "painted/kalemisi"}]
    add("harem rooms marble", m.part()); add("harem rooms wood", w.part()); add("harem rooms gilt", g.part(_about="canopies, the fireplaces' hoods, lamps")); add("harem rooms cushions", c.part())
    return [{"parts": ["harem rooms gilt"], **GILT}, {"parts": ["harem rooms wood"], "color": "#5a3b24", "accent": "#c79a45"}, {"parts": ["harem rooms cushions"], "color": "#8a2430", "accent": "#c79a45"}, {"parts": ["harem rooms marble"], "pattern": "stone/marble", "palette": "carrara"},
            {"parts": ["harem valide"], "surface": "wall", "within": [181.2, -62.0, 196.9, -47.8], "below": 11.2, "pattern": "tiles/iznik carnation", "scale": 2.0, "_about": "the Valide Sultan's court, tiled to the first storey"}, *R]


def abu_simbel(add):
    IN = {"side": "in", "surface": "wall"}
    return [{"parts": ["great hall ceiling"], "pattern": "panels/vulture ceiling", "_about": "INSIDE: the great hall's ceiling, Nekhbet's vultures between bands of stars"}, {"parts": ["second hall ceiling", "vestibule ceiling", "sanctuary ceiling"], "surface": "ceiling", "pattern": "panels/star ceiling"},
            {**IN, "within": [-9.2, -21.0, 9.2, -2.9], "above": 4.0, "pattern": "murals/gods-procession", "align": "above", "_about": "the great hall's painted reliefs over a plain foot"},
            {**IN, "within": [-9.2, -34.0, 9.2, -23.0], "above": 2.4, "pattern": "murals/adoration-of-ra", "align": "above"}, {**IN, "within": [-9.2, -61.0, 9.2, -34.0], "above": 2.4, "pattern": "murals/offering-to-osiris", "align": "above"},
            {"parts": ["hall pillars n", "hall pillars s", "second hall pillars"], "surface": "wall", "pattern": "hieroglyphs/painted columns"}]


def kandariya(add):
    s, b, c = M(), M(), M(); Y, Z = 5.2, -11.9                    # the linga of white marble on its yoni; the hall's corbelled ceiling; brass lamps
    s.lathe([(1.0, Y), (1.0, Y + .2), (.7, Y + .35), (.7, Y + .6), (1.05, Y + .75), (1.05, Y + .95), (.95, Y + .97)], 24, 0, Z); s.box(.8, 1.7, Y + .72, Y + .95, Z - .18, Z + .18); s.lathe([(.38, Y + .95), (.38, Y + 2.1), (.33, Y + 2.35), (.2, Y + 2.5), (.02, Y + 2.56)], 20, 0, Z)
    T = 11.2
    for r0, r1, d in ((2.05, 1.8, .16), (1.6, 1.38, .3), (1.2, 1.0, .44), (.82, .66, .58)):
        n = 24; q = lambda r_, y: [(r_ * math.cos(2 * PI * i / n), y, 2.1 + r_ * math.sin(2 * PI * i / n)) for i in range(n)]
        for i in range(n): j = (i + 1) % n; m0, m1 = q(r0, 0), q(r1, 0); c.rings([[(a[0], y, a[2]) for a in (m0[i], m0[j], m1[j], m1[i])] for y in (T - d, T)])
    c.lathe([(.02, T - 1.1), (.16, T - .95), (.1, T - .8), (.4, T - .55), (.45, T)], 12, 0, 2.1)
    for x, z in ((-1.7, 5.9), (1.7, 5.9), (-1.6, -1.8), (1.6, -1.8)): b.box(x - .015, x + .015, 8.0, T, z - .015, z + .015); b.lathe([(.03, 7.5), (.2, 7.65), (.24, 7.8), (.1, 7.84), (.04, 8.0)], 10, x, z)
    for x in (-1.5, 1.5): b.lathe([(.2, Y), (.18, Y + .08), (.05, Y + .15), (.04, Y + 1.1), (.18, Y + 1.2), (.2, Y + 1.26), (.0, Y + 1.27)], 10, x, Z + 1.4)
    add("linga", s.part(_about="Shiva's linga on its yoni in the garbhagriha, its spout to the side")); add("hall ceiling lotus", c.part(_about="the hall's corbelled ceiling, ring in ring to a pendant lotus")); add("temple lamps", b.part())
    return [{"parts": ["linga"], "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["temple lamps"], "color": "#b3873a", "accent": "#7d5b23"}, {"parts": ["hall ceiling lotus"], "pattern": "stone/ashlar fine", "palette": "sandstone"}]


def tikal(add):
    m = M(); m.box(-3.85, 3.85, 31.0, 31.45, -2.52, -1.95); add("shrine bench", m.part(_about="the bench at the back of the innermost room"))
    I = [-3.9, -2.56, 3.9, 4.56]
    return [{"parts": ["lintel"], "pattern": "panels/maya lintel", "_about": "the carved sapodilla lintels"}, {"parts": ["shrine", "cross wall 1", "cross wall 2", "shrine bench", "room 1 vault", "room 2 vault", "room 3 vault"], "surface": ["wall", "ceiling"], "within": I, "above": 30.8, "pattern": "panels/maya stucco", "align": "above", "_about": "INSIDE: lime stucco over a red dado"}]


def chichen_itza(add):
    j, s, k = M(), M(), M(); Y = 24.0; X, Z = 0.0, -2.3          # the red jaguar throne and the chac mool, found in the older temple inside this one; shown in the sanctuary and the portico
    O = lambda x, y, z, a, b, n=12: [(x + a * math.cos(2 * PI * i / n), y + b * math.sin(2 * PI * i / n), z) for i in range(n)]
    j.rings([O(X, Y + .55, Z - .5, .1, .1), O(X, Y + .55, Z - .42, .24, .2), O(X, Y + .56, Z, .27, .2), O(X, Y + .56, Z + .35, .25, .2), O(X, Y + .62, Z + .5, .16, .16)])
    j.rings([O(X, Y + .72, Z + .45, .14, .13), O(X, Y + .74, Z + .56, .2, .19), O(X, Y + .72, Z + .74, .18, .16), O(X, Y + .66, Z + .86, .1, .08)]); j.box(X - .24, X + .24, Y + .7, Y + .78, Z - .4, Z + .3)
    for q in (-1, 1): [j.box(X + q * .19 - .07, X + q * .19 + .07, Y, Y + .5, z - .08, z + .08) for z in (Z - .32, Z + .3)]; j.box(X + q * .15 - .04, X + q * .15 + .04, Y + .88, Y + 1.0, Z + .52, Z + .58); s.box(X + q * .09 - .03, X + q * .09 + .03, Y + .76, Y + .82, Z + .74, Z + .82)
    for i in range(5): [s.box(X + q * .25 - .02, X + q * .25 + .03, Y + .52 + .07 * (i % 2), Y + .59 + .07 * (i % 2), Z - .3 + .14 * i, Z - .23 + .14 * i) for q in (-1, 1)]
    X, Z = -2.1, 5.0; k.box(X - .75, X + .75, Y, Y + .22, Z - .3, Z + .3); k.box(X - .3, X + .3, Y + .22, Y + .5, Z - .22, Z + .22); k.box(X - .22, X + .2, Y + .5, Y + .6, Z - .2, Z + .2)
    k.rings([[(x, y, z) for y, z in ((Y + .22, Z - .24), (y1, Z - .24), (y1, Z + .24), (Y + .22, Z + .24))] for x, y1 in ((X - .7, Y + .5), (X - .5, Y + .85), (X - .3, Y + .55))]); k.rings([[(x, y, z) for y, z in ((Y + .22, Z - .2), (y1, Z - .2), (y1, Z + .2), (Y + .22, Z + .2))] for x, y1 in ((X + .25, Y + .5), (X + .45, Y + .82), (X + .7, Y + .3))])
    k.box(X - .66, X - .4, Y + .82, Y + 1.12, Z + .02, Z + .28); k.box(X - .7, X - .36, Y + 1.1, Y + 1.18, Z - .02, Z + .32)
    add("jaguar throne", j.part(_about="the RED JAGUAR throne: it stands in the older temple buried in this pyramid; shown here in the sanctuary")); add("jaguar jade", s.part(_about="its eyes and spots of jade")); add("chac mool", k.part(_about="the chac mool of the older temple, his bowl on his belly; shown here in the portico"))
    return [{"parts": ["jaguar throne"], "color": "#a8321f", "accent": "#7d2416"}, {"parts": ["jaguar jade"], "color": "#5f9a78", "accent": "#dfe6cf"}, {"parts": ["chac mool"], "pattern": "stone/ashlar fine", "palette": "maya"},
            {"surface": ["wall", "ceiling"], "within": [-6.05, -6.05, 6.05, 6.05], "above": 24.35, "below": 31.2, "pattern": "panels/maya stucco", "align": "above", "_about": "INSIDE: lime stucco over a red dado"}]


def arena(add):
    B = ["#a9654a", "#93533b", "#b97a5c", "#d8c3ac"]
    return [{"parts": ["ambulatory vault", "ambulatory vault II", "vomitorium tunnel", "vomitorium tunnel, level", "upper vomitorium tunnel", "upper vomitorium tunnel, level", "stair tunnel", "stair tunnel, second half"], "surface": ["wall", "ceiling"], "pattern": "stone/brick", "palette": B, "_about": "the vaults and passages in brick and rubble concrete"},
            {"parts": ["podium wall"], "surface": "wall", "pattern": "stone/marble", "palette": "marble-rose"}, {"parts": "kind:steps", "surface": "floor", "pattern": "stone/ashlar", "palette": ["#dccab8", "#cdb7a3", "#e8dac9", "#b79f8b"], "_about": "the seats, worn pale"},
            {"parts": "kind:steps", "surface": "wall", "pattern": "stone/ashlar fine", "palette": ["#c79c86", "#b68a74", "#d3ad98", "#9f7663"]}]


# ---- FINISHES ALONE: old shells whose stone was right and whose carving, tile or paint was missing
def hassan_ii(add):
    IN = ["nave arcade north", "nave arcade south", "nave arcade west", "nave arcade east", "nave pier bases 1", "nave pier bases 2", "nave pier bases 3", "mezzanine arcade north", "mezzanine arcade south", "clerestory north", "clerestory south", "clerestory west", "clerestory east", "mihrab north", "mihrab south", "mihrab east"]
    return [{"parts": IN, "surface": "wall", "side": "in", "below": 3.0, "pattern": "ornament/zellige 12", "palette": "zellige", "scale": 2.0, "_about": "INSIDE (tools/archgen/interiors.py): zellige to above a man's height"},
            {"parts": IN, "surface": "wall", "side": "in", "above": 3.0, "below": 3.5, "pattern": "panels/kufic band", "align": "above"},
            {"parts": IN, "surface": "wall", "side": "in", "above": 3.5, "pattern": "panels/carved stucco", "_about": "carved plaster"},
            {"surface": "wall", "side": "in", "below": 3.0, "pattern": "ornament/zellige 12", "palette": "zellige", "scale": 2.0}]


def sultan_qaboos(add):
    m, g = M(), M(); Z = -50.0; TOP = 57.4                      # the great chandelier: 14 m tall, 600,000 crystals, gilt frames
    g.lathe([(.06, 23.0), (.06, TOP)], 6, 0, Z)
    for r_, y0, y1 in ((4.0, 9.5, 11.5), (3.1, 12.0, 14.0), (2.3, 14.6, 16.6), (1.5, 17.2, 19.2)):
        n = 24
        for k in range(n):
            a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n; q = lambda rr, a: (rr * math.cos(a), Z + rr * math.sin(a))
            for ya, yb, e in ((y0, y0 + .18, .12), (y1 - .18, y1, .12)): g.rings([[(q(rr, a)[0], y, q(rr, a)[1]) for rr, a in ((r_ - e, a0), (r_ + e, a0), (r_ + e, a1), (r_ - e, a1))] for y in (ya, yb)])
            m.rings([[(q(rr, a)[0], y, q(rr, a)[1]) for rr, a in ((r_ - .05, a0 + .02), (r_ + .05, a0 + .02), (r_ + .05, a1 - .02), (r_ - .05, a1 - .02))] for y in (y0 + .18, y1 - .18)])
        for k in range(4):                                       # the frame's arms in to the middle rod
            a = Q * k; c, s = math.cos(a), math.sin(a); g.rings([[(rr * c - e * s, y, Z + rr * s + e * c) for e, y in ((-.05, y1 - .1), (.05, y1 - .1), (.05, y1), (-.05, y1))] for rr in (0.0, r_)])
    g.lathe([(.05, 8.0), (.45, 8.6), (.2, 9.2), (.12, 9.5), (.12, 23.0)], 12, 0, Z); m.lathe([(.1, 9.6), (1.6, 9.9), (2.2, 10.6), (.12, 11.4)], 16, 0, Z)
    add("great chandelier gilt", g.part(solid=False)); add("great chandelier crystal", m.part(solid=False, _about="the great chandelier under the dome, 14 m tall"))
    return [{"parts": ["great chandelier gilt"], **GILT}, {"parts": ["great chandelier crystal"], "color": "#f3ead0", "accent": "#e2d2a4", "pat": "plain", "_about": "crystal, lit"}]


def borobudur(add):
    D = json.load(open(os.path.join(ROOT, "assets/architecture/borobudur.json")))["parts"]; H = [D["foot"]["height"]] + [D[f"terrace {k}"]["height"] for k in range(1, 6)]; R_ = []
    for k in range(1, 6):                                       # 2.5 km of reliefs along the galleries, the wall over each floor
        y = H[k - 1] + .35; h = min(2.2, H[k] - y - .4); R_.append({"parts": [f"terrace {k}"], "surface": "wall", "above": r3(y), "below": r3(y + h), "pattern": "stone/candi reliefs", "palette": "trachyte", "scale": r3(h / 1.2), "align": "above", "_about": "the galleries' reliefs: the Lalitavistara, the Jatakas"})
    return R_ + [{"parts": [f"balustrade {k}" for k in range(1, 5)], "surface": "wall", "pattern": "stone/candi reliefs", "palette": "trachyte", "scale": 1.5, "align": "part"}]


def angkor_wat(add):
    return [{"parts": ["third gallery"], "surface": "wall", "side": "in", "above": 3.2, "within": [-113.9, -85.0, 87.4, 85.0], "pattern": "panels/khmer reliefs", "align": "part", "_about": "the great bas-reliefs of the third gallery: battle and procession (the kind)"},
            {"parts": ["west gopura", "east gopura", "north gopura", "south gopura", "bakan", "cloister gallery 1", "cloister gallery 2", "cloister gallery 3", "cloister gallery across"], "surface": "wall", "side": "out", "pattern": "panels/khmer devatas", "align": "part", "_about": "devatas between carved pilasters"}]


def didyma(add):
    C = ["peristyle", "inner peristyle", "pronaos", "opisthodomos"]; n = lambda w: [f"{c} {w}" for c in C]
    return [{"parts": n("volutes")[:2], "color": "#ddcfae", "accent": "#b8923a", "pat": "grooves", "_about": "painted and gilt as the Ionic order was"}, {"parts": n("capitals"), "color": "#9a3826", "accent": "#2b4479", "pat": "grooves"},
            {"parts": n("abaci"), "surface": "wall", "pattern": "fabrics/meander", "palette": "meander-red", "scale": 2.5, "align": "part"}, {"parts": n("entablature"), "surface": "wall", "pattern": "panels/didyma entablature", "align": "part", "_about": "fasciae, the frieze's scrolls on blue"},
            {"parts": ["cella sides", "cella back", "cella front"], "surface": "wall", "above": 17.0, "pattern": "panels/didyma entablature", "align": "above"}]


# ---- THE MONUMENTS' OWN GROUND: only what belongs to the monument (its court, its paving, its altar) or a small monument
# that stands by it -- no ordinary buildings round it. (Kinkaku-ji's pond is the game's `pool`, Giza stands on the terrain.)
def temple_of_heaven(add):
    add("court paving", {"type": "box", "width": 140.0, "length": 175.0, "height": .06, "at": [[0, -5.4, 7.2, 0]], "walked": True, "_about": "the walled court, paved in grey brick"})
    add("court way", {"type": "box", "width": 8.0, "length": 39.0, "height": .1, "at": [[0, -5.4, 68.6, 0]], "walked": True, "_about": "the marble way from the gate to the altar"})
    return [{"parts": ["court paving"], "surface": "floor", "pattern": "floors/basketweave", "palette": ["#8f8d87", "#7b7973", "#9d9b95"], "scale": 1.6}, {"parts": ["court way"], "pattern": "floors/flagstones", "palette": "carrara"}]


def forbidden_city(add):
    pw = lambda L, at: {"type": "component", "use": "components/palace-wall", "params": {"L": L, "T": 1.6, "H": 6.0}, "at": at}
    hall = lambda nx, at, **kw: {"type": "component", "use": "components/chinese-hall", "params": {"nx": nx, "bw": 6.0, "nz": 2, "bd": 6.0, "H": 6.4, "plat": 1.6, "platOut": 2.6, "backSill": 0, "s": .95, "over": 2.6, "pitch": 38}, "at": [at], **kw}
    add("court paving", {"type": "box", "width": 176.0, "length": 336.0, "height": .06, "at": [[0, 0, -40.0, 0]], "walked": True, "_about": "the great court, a sea of grey brick, without a tree"})
    add("court way", {"type": "box", "width": 9.0, "length": 46.0, "height": .1, "at": [[0, 0, 90.0, 0]], "walked": True, "_about": "the imperial way to the terrace"})
    add("court walls", pw(338.0, [[-88.0, 0, -40.0, 0], [88.0, 0, -40.0, 0]]) | {"_about": "the court's own red walls, tiled in yellow"})
    add("court walls south", pw(57.0, [[-59.5, 0, 129.0, r3(Q)], [59.5, 0, 129.0, r3(Q)]])); add("court walls north", pw(69.0, [[-53.5, 0, -209.0, r3(Q)], [53.5, 0, -209.0, r3(Q)]]))
    add("gate of supreme harmony", hall(9, [0, 0, 129.0, 0], _about="the Gate of Supreme Harmony, the court's south gate")); add("gate of heavenly purity", hall(5, [0, 0, -209.0, 0], _about="the gate on to the inner court"))
    return [{"parts": ["wall"], "surface": "wall", "pattern": "stone/plaster", "palette": "plaster-red"}, {"parts": ["court paving"], "surface": "floor", "pattern": "floors/basketweave", "palette": ["#8b8a86", "#777672", "#989792"], "scale": 1.6}, {"parts": ["court way"], "pattern": "floors/flagstones", "palette": "carrara"}]


def colosseum(add):
    c, d = 27.869, 26.784; h = math.hypot(c, d); a0 = math.atan2(d, c)
    add("outer paving", {"type": "ring", "oval": {"c": c, "d": d, "ends": 15, "sides": 25}, "rInner": 66.2, "rOuter": 79.8, "polygon": True, "height": .12, "y": 0, "solid": True, "walked": True, "_about": "the travertine pavement round it, out to the boundary stones"})
    r = 79.0; pts = []
    for sx in (-1, 1):
        for k in range(-7, 8): a = a0 * k / 7.5; pts.append((sx * (c + r * math.cos(a)), r * math.sin(a), -sx * a if sx > 0 else a + PI))
    for sz in (-1, 1):
        for k in range(12): a = a0 + (PI - 2 * a0) * (k + .5) / 12; pts.append(((r + h) * math.cos(a), sz * (-d + (r + h) * math.sin(a)), -sz * a))
    add("boundary stones", {"type": "prism", "plan": {"rect": [.55, .7]}, "height": 1.75, "at": [[r3(x), 0, r3(z), r3(y)] for x, z, y in pts], "_about": "the boundary stones that carried the barriers (five still stand on the Caelian side)"})
    m, w = M(), M(); X, Z = -126.0, 16.0                       # the Meta Sudans, the sweating cone: brick faced in marble, water down it
    m.lathe([(3.4, 0), (3.4, 2.2), (3.0, 2.5), (2.9, 4.8), (2.5, 5.2), (2.3, 9.0), (1.3, 15.0), (1.5, 15.3), (.8, 16.0), (.5, 16.6), (.75, 17.0), (0, 17.4)], 24, X, Z)
    for k in range(32):
        t0, t1 = 2 * PI * k / 32, 2 * PI * (k + 1) / 32
        m.rings([[(X + q * math.cos(t), y, Z + q * math.sin(t)) for q, t in ((7.2, t0), (8.0, t0), (8.0, t1), (7.2, t1))] for y in (0, .95)])
    w.lathe([(7.25, 0), (7.25, .7)], 32, X, Z); add("meta sudans", m.part(_about="the Meta Sudans, the fountain that stood beside it")); add("meta sudans water", w.part())
    return [{"parts": ["outer paving"], "pattern": "floors/flagstones", "palette": "travertine"}, {"parts": ["boundary stones"], "pattern": "stone/travertine", "palette": "travertine"}, {"parts": ["meta sudans"], "pattern": "stone/marble", "palette": "marble-grey"},
            {"parts": ["meta sudans water"], "color": "#5f8894", "accent": "#507884"}]


CHOIR_Y = 0.0
ZALT, MININ = 23.0, (0.0, -44.0)            # the altar before the temple's east front; the monument before the cathedral
def hephaestus(add):
    m = M(); z = ZALT
    m.box(-4.2, 4.2, 0, .3, z - 2.2, z + 2.2).box(-3.8, 3.8, .3, .6, z - 1.8, z + 1.8).box(-3.2, 3.2, .6, 1.75, z - 1.1, z + 1.1).box(-3.4, 3.4, 1.75, 1.95, z - 1.3, z + 1.3)
    for s in (-1, 1): m.box(s * 3.25 - .15, s * 3.25 + .15, 1.95, 2.45, z - 1.3, z + 1.3)
    add("altar", m.part(_about="the altar of burnt offerings before the east front"))
    return [{"parts": ["altar"], "pattern": "stone/marble", "palette": "carrara"}]


def st_basil(add):
    X, Zp = MININ; m = M()                                      # Martos's monument (1818), before the cathedral
    m.box(X - 3.4, X + 3.4, 0, .35, Zp - 2.6, Zp + 2.6).box(X - 3.0, X + 3.0, .35, .7, Zp - 2.2, Zp + 2.2).box(X - 2.6, X + 2.6, .7, 1.2, Zp - 1.8, Zp + 1.8).box(X - 2.35, X + 2.35, 1.2, 3.4, Zp - 1.55, Zp + 1.55).box(X - 2.6, X + 2.6, 3.4, 3.8, Zp - 1.8, Zp + 1.8)
    add("minin pedestal", m.part(_about="the granite pedestal of the monument to Minin and Pozharsky"))
    rl = M().box(X - 1.9, X + 1.9, 1.6, 3.0, Zp - 1.68, Zp - 1.5); add("minin relief", rl.part())
    from statuary import row
    for i, (dx, k_) in enumerate(((-.85, {"hold": {"R": "items/weapons/sword"}}), (.95, {"hold": {"L": "items/shields/round"}}))):
        for k, v in row(("minin", "pozharsky")[i], [(r3(X + dx), 3.8, Zp)], kind="man", style="roman", stone="bronze", scale=2.3, face=r3(-Q), seed=81 + i, **k_).items(): add(k, v)
    return [{"parts": ["minin pedestal"], "pattern": "stone/granite", "palette": "granite-rose"}, {"parts": ["minin relief"], "color": "#5a4a33", "accent": "#7a6238", "pat": "metal"}]


def khmer_reliefs():
    """one length of a Khmer battle relief: three registers of marching men with spears and shields, a chieftain on an elephant"""
    E = lambda x, y, a, b, f: {"shape": "ellipse", "rx": a, "ry": b, "at": [r3(x), r3(y)], "fill": f}; L = [R(4.0, .12, 0, -1.94, 2), R(4.0, .12, 0, 1.94, 2)]
    for reg, y in enumerate((-1.35, -.1, 1.25)):
        L += [R(4.0, .05, 0, y - .5, 2)]
        for k in range(8):
            x = -1.75 + .5 * k + .12 * (reg % 2)
            if reg == 1 and 2 <= k <= 4: continue
            L += [R(.03, 1.0, x + .15, y, 1), E(x, y - .02, .1, .2, 3), E(x, y + .27, .075, .09, 3), {"shape": "points", "points": [[r3(x - .07), r3(y + .34)], [r3(x + .07), r3(y + .34)], [r3(x), r3(y + .47)]], "fill": 3}, R(.06, .3, x - .06, y - .33, 3), R(.06, .3, x + .08, y - .33, 3), E(x - .1, y, .1, .14, 2)]
        if reg == 1: L += [E(-.25, y - .08, .5, .28, 3), E(.32, y + .02, .2, .2, 3), R(.07, .42, .5, y - .2, 3), *[R(.12, .28, q, y - .36, 3) for q in (-.6, -.3, 0, .2)], E(-.25, y + .3, .1, .15, 3), E(-.25, y + .48, .07, .08, 3), R(.03, .5, -.05, y + .4, 1), E(-.05, y + .62, .2, .06, 2)]
    return {"size": [4.0, 4.0], "palette": ["#a3977a", "#83795f", "#b3a789", "#c2b696"], "ground": 0, "res": 1536, "_about": "a Khmer bas-relief: marching ranks and a chieftain on his elephant (the kind of Angkor Wat's third gallery)", "layers": L}


def khmer_devatas():
    """a devata in her niche between carved pilasters"""
    E = lambda x, y, a, b, f: {"shape": "ellipse", "rx": a, "ry": b, "at": [r3(x), r3(y)], "fill": f}
    L = [R(2.4, .3, 0, -2.0, 2), R(2.4, .1, 0, -1.78, 1), R(2.4, .3, 0, 2.0, 2), R(2.4, .08, 0, 1.78, 1)]
    for x in (-1.2, 1.2): L += [R(.5, 3.5, x, 0, 2)] + [{"shape": "petals", "n": 6, "r": .1, "inner": .02, "w": .05, "fill": 1, "at": [x, r3(-1.5 + .33 * k)]} for k in range(10)]
    L += [R(1.1, 2.3, 0, -.35, 1), E(0, .8, .55, .5, 1), R(.24, .95, 0, -.95, 3), {"shape": "points", "points": [[-.12, -.5], [.12, -.5], [.26, -1.42], [-.26, -1.42]], "fill": 3}, E(0, -.12, .16, .36, 3), E(0, .38, .1, .13, 3), {"shape": "points", "points": [[-.14, .47], [.14, .47], [0, .85]], "fill": 3}, R(.06, .5, -.22, -.15, 3), R(.06, .45, .22, .1, 3), R(.5, .1, 0, -1.47, 2)]
    return {"size": [2.4, 4.3], "palette": ["#a89c7e", "#867b61", "#b8ac8d", "#c8bb9b"], "ground": 0, "res": 1024, "_about": "a devata in her niche between carved pilasters", "layers": L}


def last_judgement():
    """the Florence dome's fresco: tiers of figures on clouds between painted cornices, gold above, a dark tier at the foot"""
    E = lambda x, y, a, b, f: {"shape": "ellipse", "rx": a, "ry": b, "at": [r3(x), r3(y)], "fill": f}; L = []
    for i, (y0, h, sky_) in enumerate(((-12, 6, 5), (-6, 6, 0), (0, 6, 1), (6, 6, 2))):
        L += [R(8, h, 0, y0 + h / 2, sky_), R(8, .35, 0, y0 + .2, 3), R(8, .1, 0, y0 + .5, 4)]
        for k in range(8): x = -3.5 + k; L += [E(x, y0 + 1.5, .75, .4, 1 if i else 6), E(x, y0 + 2.7, .32, .95, (6, 7, 4, 3)[(k + i) % 4]), E(x, y0 + 3.85, .19, .24, 8), E(x + .5, y0 + 4.6, .5, .28, 1 if i else 5)]
    return {"size": [8, 24], "palette": ["#7f97a8", "#d9ccb0", "#e2bd6a", "#8a7355", "#c79a45", "#4a3630", "#9c4a3a", "#4f6b7e", "#d8b08c"], "ground": 0, "res": 1536, "_about": "a dome's Last Judgement in four tiers (the kind of Vasari's and Zuccari's)", "layers": L}


def patterns():
    add_patterns("panels", {
        "fulda wall": storey(5.28, 13.0, ["#f1ede3", "#e2dccd", "#f7f4ec", "#e9e3d5", "#c9a553", "#d5cdbc", "#fbf9f3", "#cdc4b1", "#ece6d9", "#d8d0bf"], pil=.8, dado=1.3, about="Fulda's white stucco walls: pilasters, framed panels, a little gold"),
        "fulda vault": coffers(2.64, ["#f4f0e6", "#dcd4c3", "#cfae62"], "white stucco frames on a vault, a gilt rose in each"),
        "peters wall": storey(6.2, 15.0, ["#ded3bf", "#c8b99f", "#b98f78", "#a07560", "#c79a45", "#a99a80", "#f0e9da", "#bfb096", "#e6dcc8", "#cfc1a8"], pil=1.1, dado=1.8, flutes=5, about="St Peter's walls: white fluted pilasters, rose marble in pale frames"),
        "peters drum": storey(8.1, 16.0, ["#e6dcc6", "#d0c3a8", "#7f93a8", "#6a7e94", "#c79a45", "#b9a98a", "#f2ebdb", "#c4b698", "#d9c9a0", "#c0ad80"], pil=1.3, dado=1.6, about="the drum of the dome inside: paired pilasters, blue-grey panels, gold"),
        "peters coffers": coffers(2.5, ["#ece5d6", "#cdbf9f", "#c9a04a"], "the nave vault's coffers: white stucco, gilt frames and roses"),
        "capitol coffers": coffers(1.9, ["#efece4", "#d3cdbf", "#c0a058"], "white coffers with a thin gilt line"),
        "capitol carpet": {"size": [1.2, 1.2], "palette": ["#5f2a30", "#4a1f25", "#b99a4e"], "ground": 0, "_about": "a chamber's carpet: small gilt stars", "layers": [{"shape": "frame", "w": 1.2, "h": 1.2, "t": .03, "fill": 1}, {"shape": "petals", "n": 5, "r": .13, "inner": .01, "w": .06, "fill": 2, "at": [0, 0]}, {"shape": "petals", "n": 5, "r": .07, "inner": .01, "w": .03, "fill": 1, "at": [.4, .4]}]},
        "capitol chamber": storey(4.6, 13.0, ["#e8dfcb", "#d8ccb2", "#c9b58e", "#b9a378", "#b8923f", "#7a6a55", "#f3ecdc", "#c8bb9e", "#8f7a66", "#766353"], pil=.55, dado=1.2, about="the chambers' walls: cream and buff panels between dark marble pilasters"),
        "capitol frieze": storey(3.8, 10.2, ["#cbbd9f", "#b5a583", "#a08c69", "#87744f", "#c39a45", "#a8977a", "#e6dbc2", "#a3926f", "#d8ccb0", "#bcab88"], pil=.4, dado=.9, about="the band under the rotunda's drum: stone panels"),
        "capitol rotunda": storey(5.7, 13.4, ["#d9ccb2", "#c6b696", "#5d6b5a", "#4b4538", "#c39a45", "#b5a37f", "#eee4cc", "#b3a27f", "#cbbb9a", "#b6a581"], pil=.9, dado=1.4, rosette=False, about="the rotunda: sandstone pilasters, great dark paintings in gilt frames"),
        "parliament hall": storey(4.1, 12.6, ["#e8dcc0", "#d4c5a2", "#8f5a4a", "#75473a", "#c79a45", "#6b5a48", "#f3ead4", "#c3b18a", "#a9784f", "#8f6240"], pil=.5, dado=1.4, about="Budapest's Parliament: brown marble shafts, gold on cream, deep red panels"),
        "parliament chamber": storey(3.45, 6.2, ["#8a5f34", "#6d4824", "#5a3b20", "#47301a", "#c9a04a", "#4a321c", "#b98d4f", "#59401f", "#a3743c", "#7f5828"], pil=.42, dado=.9, about="the chambers' walls: carved oak and gold"),
        "parliament stars": {"size": [2.4, 2.4], "palette": ["#29406f", "#1f3158", "#cfa347"], "ground": 0, "_about": "a blue vault sown with gilt stars", "layers": [{"shape": "petals", "n": 8, "r": .3, "inner": .02, "w": .09, "fill": 2, "at": [0, 0]}, {"shape": "petals", "n": 5, "r": .14, "inner": .01, "w": .05, "fill": 2, "at": [.8, .8]}, {"shape": "petals", "n": 5, "r": .14, "inner": .01, "w": .05, "fill": 2, "at": [-.8, .8]}]},
        "ottoman marble": storey(2.6, 3.6, ["#d9d5cb", "#c3beb2", "#b7b0a4", "#9f978a", "#b8924a", "#8d867a", "#ebe7de", "#b1ab9e", "#7a5a52", "#694b44"], pil=.3, dado=.7, rosette=False, about="a grey marble dado in framed slabs, red porphyry strips"),
        "ottoman hall": storey(3.6, 8.6, ["#efe9dc", "#dfd7c6", "#e4dccb", "#d2c8b3", "#3f7079", "#4f7f78", "#f6f2e8", "#cfc5b0", "#a8473c", "#8d3a31"], pil=.22, dado=1.5, about="the pages' halls: limewashed, painted lines in turquoise and red"),
        "ottoman brocade": {"size": [.8, .8], "palette": ["#8e2a2c", "#c9a04a", "#2f5a6b"], "ground": 0, "_about": "a sofa's brocade", "layers": [{"shape": "petals", "n": 6, "r": .24, "inner": .03, "w": .1, "fill": 1, "at": [0, 0]}, {"shape": "circle", "r": .06, "fill": 2, "at": [0, 0]}, {"shape": "petals", "n": 4, "r": .12, "inner": .02, "w": .05, "fill": 1, "at": [.4, .4]}]},
        "ottoman carpet": {"size": [2.4, 3.6], "palette": ["#8a2c2a", "#24405f", "#d0a65a", "#e3d6b8"], "ground": 0, "_about": "Ushak carpets laid edge to edge", "layers": [{"shape": "frame", "w": 2.4, "h": 3.6, "t": .3, "fill": 1}, {"shape": "frame", "w": 1.84, "h": 3.04, "t": .05, "fill": 2}, {"shape": "frame", "w": 2.3, "h": 3.5, "t": .04, "fill": 2}, {"shape": "ellipse", "rx": .6, "ry": 1.0, "fill": 1, "at": [0, 0]}, {"shape": "petals", "n": 12, "r": .5, "inner": .1, "w": .12, "fill": 2, "at": [0, 0]}, {"shape": "circle", "r": .16, "fill": 3, "at": [0, 0]}]},
        "drachen gallery": storey(4.2, 10.0, ["#d9c7a0", "#c4ae82", "#7a2f2c", "#632523", "#c09640", "#5a3b22", "#eadcba", "#b39a6c", "#6b4a2c", "#533820"], pil=.5, dado=1.6, about="Drachenburg's art hall: oak dado and shafts, dark red hangings, gold"),
        "drachen oak": storey(2.8, 4.2, ["#8a6238", "#6f4d2a", "#3f5a4c", "#33493e", "#b08a3c", "#4a3019", "#a87c4a", "#5e401f", "#75512c", "#5d3f20"], pil=.26, dado=1.1, rosette=False, about="Drachenburg's rooms: oak panelling, green hangings above it"),
        "drachen stone": storey(3.2, 6.0, ["#d8ceb8", "#c3b79e", "#cfc3aa", "#b8ab90", "#8e3c34", "#a3967c", "#e6decb", "#b0a386", "#7f5b3a", "#69492d"], pil=.3, dado=1.2, about="the stair hall: limewashed stone, painted red lines, oak shafts"),
        "oak coffers": coffers(1.4, ["#7a5530", "#573a1e", "#b48d3e"], "a coffered oak ceiling, gilt roses"),
        "zwinger salon": storey(4.4, 7.6, ["#efe8d8", "#ddd3bd", "#a9bcae", "#92a798", "#c6a04a", "#b59a80", "#faf6ea", "#cbbfa4", "#c98f7c", "#b2786a"], pil=.6, dado=1.0, about="the Zwinger's pavilions: rose scagliola pilasters, sea green panels, gilt lines"),
        "zwinger gallery": storey(4.0, 7.4, ["#eee6d3", "#dbd0b8", "#7f2f34", "#6a262b", "#c6a04a", "#a8977c", "#f8f2e3", "#c7ba9d", "#ddd2ba", "#c8bb9e"], pil=.5, dado=1.0, rosette=False, about="its galleries: crimson panels to hang the collections on"),
        "chakri hall": storey(4.2, 5.6, ["#efe9da", "#dcd3bf", "#dfe3dc", "#c8cfc6", "#c99f3f", "#b8ab92", "#fbf8ee", "#cdc3ac", "#d9b96a", "#c3a251"], pil=.45, dado=.9, about="the Chakri throne hall: white and pale green, gilt pilasters"),
        "thai murals": storey(3.4, 10.0, ["#8f2a22", "#762019", "#31515a", "#6c8a6a", "#d2a53c", "#5f1c17", "#c9862f", "#6d2019", "#b2352a", "#d2a53c"], pil=.34, dado=1.4, about="the throne halls: murals of the Ramakien (the kind) between red and gold pillars"),
        "thai ceiling": {"size": [2.0, 2.0], "palette": ["#8f241d", "#d2a53c", "#6d1a15"], "ground": 0, "_about": "red lacquer, gilt star clusters", "layers": [{"shape": "frame", "w": 2.0, "h": 2.0, "t": .1, "fill": 2}, {"shape": "petals", "n": 12, "r": .42, "inner": .08, "w": .09, "fill": 1, "at": [0, 0]}, {"shape": "circle", "r": .1, "fill": 1, "at": [0, 0]}] + [{"shape": "petals", "n": 6, "r": .13, "inner": .02, "w": .05, "fill": 1, "at": [x, y]} for x in (-.68, .68) for y in (-.68, .68)]},
        "kufic band": {"size": [1.0, .5], "palette": ["#1d4a3c", "#e9dfc3", "#c69a3f"], "ground": 0, "_about": "a band of carved script (the kind) between gilt lines", "layers": [R(1.0, .04, 0, .22, 2), R(1.0, .04, 0, -.22, 2), R(1.0, .04, 0, -.13, 1)] + [R(.045, h_, x, -.13 + h_ / 2, 1) for x, h_ in ((-.44, .3), (-.34, .16), (-.25, .3), (-.12, .12), (-.02, .3), (.05, .3), (.18, .14), (.28, .22), (.4, .3))] + [R(.14, .04, -.3, .03, 1), R(.16, .04, .22, .06, 1)]},
        "carved stucco": {"size": [1.2, 1.6], "palette": ["#efe6d3", "#d9ccb0", "#c7b792", "#f8f2e4"], "ground": 0, "_about": "a lozenge net (sebka) in carved plaster, a flower in each", "layers": [{"shape": "points", "points": [[0, .8], [.6, 0], [0, -.8], [-.6, 0]], "fill": 1}, {"shape": "points", "points": [[0, .68], [.51, 0], [0, -.68], [-.51, 0]], "fill": 3}, {"shape": "petals", "n": 8, "r": .26, "inner": .04, "w": .09, "fill": 2, "at": [0, 0]}] + [{"shape": "petals", "n": 8, "r": .22, "inner": .04, "w": .08, "fill": 2, "at": [x, y]} for x in (-.6, .6) for y in (-.8, .8)]},
        "khmer reliefs": khmer_reliefs(), "khmer devatas": khmer_devatas(),
        "didyma entablature": {"size": [1.6, 2.4], "palette": ["#ebe6da", "#cfc7b6", "#2b4f86", "#b23a2a", "#c79a45"], "ground": 0, "_about": "an Ionic entablature: three fasciae, a scroll frieze on blue, dentils, a painted egg-and-dart", "layers": [R(1.6, .03, 0, -.85, 1), R(1.6, .03, 0, -.5, 1), R(1.6, .1, 0, -.1, 4), R(1.6, .8, 0, .4, 2)] + [{"shape": "petals", "n": 7, "r": .28, "inner": .04, "w": .1, "fill": 0, "at": [x, .4]} for x in (-.4, .4)] + [{"shape": "circle", "r": .06, "fill": 4, "at": [x, .4]} for x in (-.8, -.4, 0, .4, .8)] + [R(.1, .16, -.7 + .2 * k, .95, 3) for k in range(8)] + [R(1.6, .05, 0, 1.1, 4)]},
        "last judgement": last_judgement(),
        "matthias wall": {"size": [2.0, 4.0], "palette": ["#d9b878", "#8f3a2a", "#3f5f4d", "#efdcb0", "#c08a3c", "#5b3a2a"], "ground": 0, "_about": "painted ornament over a wall: a dado of lozenges, a leaf net, bands", "layers": [R(2.0, 1.2, 0, -1.4, 1)] + [{"shape": "points", "points": [[x, -1.85], [x + .22, -1.4], [x, -.95], [x - .22, -1.4]], "fill": 4} for x in (-.75, -.25, .25, .75)] + [R(2.0, .16, 0, -.72, 5), R(2.0, .05, 0, -.72, 4), R(2.0, .1, 0, -1.95, 5)] + [{"shape": "petals", "n": 6, "r": .24, "inner": .04, "w": .1, "fill": 2 if (i + j) % 2 else 1, "at": [-.75 + .5 * i, -.3 + .5 * j]} for i in range(4) for j in range(4)] + [{"shape": "circle", "r": .05, "fill": 3, "at": [-.5 + .5 * i, -.05 + .5 * j]} for i in range(4) for j in range(4)] + [R(2.0, .3, 0, 1.78, 2)] + [{"shape": "circle", "r": .1, "fill": 4, "at": [-.8 + .4 * i, 1.78]} for i in range(5)]},
        "matthias pier": {"size": [.8, 1.6], "palette": ["#c9a562", "#8f3a2a", "#3f5f4d", "#e8d3a2"], "ground": 0, "_about": "a painted pier: chevrons and stars", "layers": [{"shape": "points", "points": [[-.4, y], [0, y + .3], [.4, y], [.4, y + .14], [0, y + .44], [-.4, y + .14]], "fill": f} for y, f in ((-.8, 1), (-.4, 2), (0, 1), (.4, 2))]},
        "matthias vault": {"size": [1.6, 1.6], "palette": ["#33506b", "#c99b45", "#8f3a2a"], "ground": 0, "_about": "a painted vault: gilt stars and small red flowers on blue", "layers": [{"shape": "petals", "n": 8, "r": .16, "inner": .02, "w": .06, "fill": 1, "at": [0, 0]}] + [{"shape": "petals", "n": 5, "r": .09, "inner": .01, "w": .05, "fill": 2, "at": [x, y]} for x in (-.4, .4) for y in (-.4, .4)]},
        "cloud bodhisattvas": {"size": [1.7, 1.5], "palette": ["#e6dcc6", "#c0913c", "#8f6a2c", "#dcb765"], "ground": 0, "_about": "gilt bodhisattvas playing on clouds, hung on a white wall", "layers": [{"shape": "ellipse", "rx": rx, "ry": ry, "at": [x, y], "fill": f} for x, y, rx, ry, f in ((0, -.42, .5, .11, 2), (-.3, -.34, .2, .1, 1), (.25, -.35, .24, .1, 1), (.5, -.28, .16, .06, 2), (0, .22, .24, .24, 2), (0, -.2, .27, .13, 1), (0, .0, .13, .22, 1), (.2, .02, .14, .05, 3), (0, .24, .09, .11, 3))]},
        "hall limewash": {"size": [2.4, 5.5], "palette": ["#ded3bb", "#a4503a", "#c79a45", "#3f5f4d", "#8f3a2a"], "ground": 0, "_about": "limewash lined out as stones in red, a painted hanging's frieze at the top", "layers": [R(2.4, .014, 0, -2.75 + .4 * i, 1) for i in range(11)] + [R(.014, .4, -1.2 + .8 * j + .4 * (i % 2), -2.55 + .4 * i, 1) for i in range(10) for j in range(3)] + [R(2.4, .7, 0, 1.75, 4), R(2.4, .07, 0, 1.43, 2), R(2.4, .07, 0, 2.07, 2)] + [{"shape": "petals", "n": 4, "r": .22, "inner": .03, "w": .12, "fill": (2, 0)[i % 2], "at": [-.9 + .6 * i, 1.75]} for i in range(4)]},
        "straw mat": {"size": [2.4, 1.24], "palette": ["#c9ab6e", "#b8985a", "#8a3b2a", "#5a4a2e"], "ground": 0, "_about": "woven straw mats, their dyed borders", "layers": [R(.1, 1.24, -1.15 + .2 * i, 0, 1) for i in range(12)] + [R(2.4, .07, 0, y, 2) for y in (-.52, .52)] + [R(.05, 1.24, 1.17, 0, 3)]},
        "greek coffers": {"size": [1.0, 1.0], "palette": ["#e8dfca", "#c79a45", "#27477a", "#b03a2c"], "ground": 0, "_about": "a marble coffer, painted: a gilt star on blue", "layers": [R(.76, .76, 0, 0, 3), R(.7, .7, 0, 0, 1), R(.62, .62, 0, 0, 2), {"shape": "petals", "n": 8, "r": .22, "inner": .02, "w": .07, "fill": 1, "at": [0, 0]}]},
        "greek band": {"size": [.6, 1.0], "palette": ["#27477a", "#c79a45", "#b03a2c", "#e8dfca"], "ground": 0, "_about": "a painted wall crown: palmettes between red fillets", "layers": [R(.6, .12, 0, -.44, 2), R(.6, .12, 0, .44, 2), R(.6, .04, 0, -.35, 1), R(.6, .04, 0, .35, 1), {"shape": "petals", "n": 9, "r": .24, "inner": .05, "w": .08, "fill": 3, "at": [0, 0]}, {"shape": "circle", "r": .06, "fill": 1, "at": [0, 0]}]},
        "tibetan murals": {"size": [2.0, 5.0], "palette": ["#7a2f26", "#2f5a5a", "#c79a45", "#d9b98a", "#2c4470", "#a8482f", "#e6d6b4", "#3a2420"], "ground": 0, "_about": "Tibetan murals: a dark dado, two rows of enthroned lamas in haloes, a pleated valance above", "layers": [R(2.0, .9, 0, -2.05, 7), R(2.0, .08, 0, -1.58, 2), R(2.0, .05, 0, .02, 2), R(2.0, .1, 0, 1.62, 2)] + [{"shape": "ellipse", "rx": rx, "ry": ry, "at": [round(x + dx, 3), round(y + dy, 3)], "fill": f if f != 9 else (5, 2)[k % 2]} for k, (x, y) in enumerate(((-.5, -.78), (.5, -.78), (-.5, .8), (.5, .8))) for dx, dy, rx, ry, f in ((0, .02, .44, .68, 1), (0, .0, .37, .56, 4), (0, -.42, .38, .12, 6), (0, -.25, .3, .16, 9), (0, .0, .17, .26, 9), (0, .33, .19, .19, 2), (0, .32, .1, .13, 3))] + [R(.2, .8, -.9 + .2 * i, 2.1, (4, 5, 2, 1, 6)[i % 5]) for i in range(10)]},
        "tibetan beam": {"size": [1.2, .6], "palette": ["#2c4470", "#c79a45", "#a8382a", "#3f7a5a", "#e6d6b4"], "ground": 0, "_about": "painted beams: lotus and jewels between gilt fillets", "layers": [R(1.2, .05, 0, -.27, 1), R(1.2, .05, 0, .27, 1), {"shape": "petals", "n": 8, "r": .19, "inner": .04, "w": .1, "fill": 2, "at": [-.3, 0]}, {"shape": "circle", "r": .06, "fill": 1, "at": [-.3, 0]}, {"shape": "petals", "n": 6, "r": .17, "inner": .04, "w": .1, "fill": 3, "at": [.3, 0]}, {"shape": "circle", "r": .05, "fill": 4, "at": [.3, 0]}]},
        "vulture ceiling": {"size": [6.0, 3.0], "palette": ["#2f5277", "#e8d9b0", "#b04a2e", "#4f8a7a", "#d7a545", "#23405f"], "ground": 0, "_about": "a temple ceiling: vultures with spread wings between bands of stars", "layers": [R(6.0, .5, 0, -1.25, 5), R(6.0, .06, 0, -.98, 4)] + [{"shape": "petals", "n": 5, "r": .14, "inner": .02, "w": .05, "fill": 1, "at": [round(-2.75 + .5 * i, 2), -1.25]} for i in range(12)] + [{"shape": "points", "points": [[q * .25, .35], [q * 2.7, .95], [q * 2.6, .3], [q * 1.8, -.35], [q * .3, -.15]], "fill": 1} for q in (-1, 1)] + [{"shape": "points", "points": [[q * (.45 + .38 * i), .4 + .09 * i], [q * (.6 + .38 * i), .43 + .09 * i], [q * (.58 + .36 * i), -.13 - .0 * i], [q * (.45 + .36 * i), -.13]], "fill": (2, 3, 4)[i % 3]} for q in (-1, 1) for i in range(5)] + [{"shape": "points", "points": [[-.3, -.75], [.3, -.75], [.14, -.1], [-.14, -.1]], "fill": 3}, {"shape": "ellipse", "rx": .3, "ry": .48, "at": [0, .15], "fill": 2}, {"shape": "circle", "r": .16, "fill": 4, "at": [0, .78]}]},
        "star ceiling": {"size": [1.0, 1.0], "palette": ["#264a70", "#e9d28a"], "ground": 0, "_about": "yellow five-pointed stars on blue", "layers": [{"shape": "petals", "n": 5, "r": .17, "inner": .02, "w": .06, "fill": 1, "at": [x, y]} for x, y in ((-.25, -.25), (.25, .25))]},
        "teotihuacan rubble": chinked(),
        "quetzal pillar": {"size": [5.0, 4.7], "res": 1024, "palette": ["#b3a48c", "#8f8069", "#a8412f", "#cbbd9f", "#3b3a3c", "#4f7a6c"], "ground": 0, "_about": "the patio's pillars: the quetzal-butterfly between bands of eyes and water, its obsidian eye inlaid",
            "layers": [{**L, "at": [L["at"][0] + q, L["at"][1]]} for q in (0,) for L in [L for y in (-1.5, 1.5) for L in (R(1.2, .3, 0, y - .62, 2), R(1.2, .3, 0, y + .62, 2), *({"shape": "circle", "r": .1, "fill": 3, "at": [x, y + q]} for x in (-.4, 0, .4) for q in (-.62, .62)), *({"shape": "circle", "r": .045, "fill": 4, "at": [x, y + q]} for x in (-.4, 0, .4) for q in (-.62, .62)))]
                    + [R(1.2, .06, 0, y, 1) for y in (-2.2, -.8, .8, 2.2)] + [{"shape": "ellipse", "rx": .5, "ry": .56, "at": [0, 0], "fill": 1}, {"shape": "petals", "n": 9, "r": .5, "inner": .16, "w": .13, "fill": 3, "at": [0, .06]}, {"shape": "ellipse", "rx": .2, "ry": .3, "at": [0, -.05], "fill": 5}, {"shape": "circle", "r": .13, "at": [0, .2], "fill": 3}, {"shape": "circle", "r": .06, "at": [0, .2], "fill": 4}]
                    + [{"shape": "petals", "n": 7, "r": .36, "inner": .1, "w": .1, "fill": 3, "at": [0, y]} for y in (-1.5, 1.5)]]},
        "teotihuacan mural": {"size": [3.2, 5.2], "palette": ["#9c3b2c", "#7f2c21", "#d8c9a6", "#c79a4a", "#4f7a6c", "#b8543e"], "ground": 0, "_about": "the palaces' murals: red on red, a border of green discs and stepped frets, a row of shells and feathered eyes",
            "layers": [R(3.2, .9, 0, -2.15, 1), R(3.2, .07, 0, -1.68, 2), R(3.2, .5, 0, -1.36, 5), R(3.2, .07, 0, -1.04, 2)] + [{"shape": "circle", "r": r, "fill": f, "at": [-1.2 + .8 * i, -1.36]} for r, f in ((.18, 4), (.11, 2), (.05, 1)) for i in range(4)]
                    + [R(w, .14, -1.2 + .8 * i, 1.72 + .14 * k, 3) for i in range(4) for k, w in enumerate((.68, .44, .2))] + [R(3.2, .06, 0, 1.6, 2), R(3.2, .06, 0, 2.24, 2)]
                    + [{"shape": "petals", "n": 10, "r": .52, "inner": .2, "w": .15, "fill": 4, "at": [x, .3]} for x in (-.8, .8)] + [{"shape": "circle", "r": r, "fill": f, "at": [x, .3]} for x in (-.8, .8) for r, f in ((.24, 3), (.15, 2), (.07, 1))]
                    + [{"field": "cloud", "colors": [2, 1], "freq": 2, "amount": 1.2, "alpha": .16}]},
        "teotihuacan frieze": {"size": [1.0, .5], "palette": ["#a8412f", "#d8c9a6", "#4f7a6c"], "ground": 0, "_about": "the portico's painted edge: green discs on red", "layers": [R(1.0, .06, 0, -.2, 1), R(1.0, .06, 0, .2, 1), {"shape": "circle", "r": .12, "fill": 2, "at": [-.25, 0]}, {"shape": "circle", "r": .12, "fill": 2, "at": [.25, 0]}, {"shape": "circle", "r": .05, "fill": 1, "at": [-.25, 0]}, {"shape": "circle", "r": .05, "fill": 1, "at": [.25, 0]}]},
        "maya stucco": {"size": [2.0, 6.4], "palette": ["#ddd0b4", "#9c3a28", "#7d2c1e", "#cdbd9e", "#3d6f72"], "ground": 0, "_about": "lime stucco: a red dado, a thin red line and a row of discs over it, clouded above", "layers": [R(2.0, 1.1, 0, -2.65, 1), R(2.0, .06, 0, -2.06, 2), R(2.0, .05, 0, -1.55, 1)] + [{"shape": "circle", "r": .11, "fill": 4, "at": [-.75 + .5 * i, -1.8]} for i in range(4)] + [{"shape": "ellipse", "rx": rx, "ry": ry, "at": [x, y], "fill": 3} for x, y, rx, ry in ((-.4, -.6, .4, .3), (.5, .5, .35, .5), (-.3, 1.7, .5, .3))]},
        "maya lintel": {"size": [.5, .5], "palette": ["#5c3d25", "#7b5534", "#452c1a"], "ground": 0, "_about": "glyph blocks carved in sapodilla wood", "layers": [R(.44, .44, 0, 0, 2), R(.38, .38, 0, 0, 1), {"shape": "ellipse", "rx": .13, "ry": .11, "at": [-.03, .03], "fill": 0}, {"shape": "circle", "r": .05, "fill": 1, "at": [-.03, .04]}, R(.28, .05, 0, -.13, 0)]},
        "schwerin state": storey(3.3, 4.1, ["#ead9b4", "#d6c193", "#8c2c33", "#74232a", "#c79a45", "#5a3b26", "#f2e6c8", "#c8b184", "#ddc48c", "#c4a768"], pil=.42, dado=.8, about="Schwerin's state rooms: crimson panels in gilt frames over a walnut dado"),
        "schwerin room": storey(3.3, 4.1, ["#e9e4d4", "#d8d1bd", "#a9b7ae", "#93a398", "#bb9a55", "#c9c0a9", "#f4f0e4", "#c6bda6", "#e0d9c6", "#cdc4ae"], pil=.36, dado=.8, rosette=False, about="Schwerin's other rooms: grey-green panels, thin gilt lines"),
        "schwerin coffers": coffers(1.1, ["#e6d8b6", "#b99a5c", "#c9a04a"], "a gilt coffered ceiling on cream"),
        "mirrors wall": storey(5.5, 5.5, ["#dcd0b8", "#c4b596", "#5f7a68", "#48614f", "#c79a45", "#7d4a42", "#efe6d2", "#b9a884", "#94453c", "#73322c"], pil=.7, dado=.9, about="the Hall of Mirrors' walls: Rance marble pilasters under gilt capitals, green marble between"),
        "chapel wall": storey(5.2, 7.4, ["#ece6d8", "#d8cfbc", "#e4dccb", "#d0c6b1", "#c8a558", "#d2c8b4", "#f5f0e5", "#c2b79f", "#e8e1d1", "#d3c9b5"], pil=.7, dado=1.0, about="the royal chapel's white stone, a gilt line round each relief panel"),
        "pisa coffers": coffers(1.7, ["#2f4a6b", "#7a5a2c", "#d0a043"], "a gilt coffered ceiling on blue"),
        "wren coffers": coffers(1.5, ["#ddd5c2", "#cbc2ad", "#b99a55"], "stone coffers, a gilt rose in each"),
        "baroque sky": sky("a baroque ceiling fresco: clouds round a golden light, saints on them (the kind)"),
        "karls wall": storey(5.7, 12.6, ["#ecdfca", "#d9c7ab", "#c08a78", "#a26c5c", "#c79a45", "#8a4a40", "#f3ead9", "#d3c2a5", "#a0564a", "#7f3f36"], pil=0, about="the Karlskirche's walls between its pilasters: rose scagliola panels in cream stucco"),
        "frauen wall": storey(4.6, 9.4, ["#f3e8cd", "#e4d4ae", "#e8c79c", "#d2a878", "#c9a04a", "#b9a27a", "#faf3e2", "#d9c9a2", "#a9b89f", "#8a9d84"], pil=.6, about="the Frauenkirche's walls: cream, pale yellow and green, gilt lines"),
        "melk wall": storey(4.0, 10.0, ["#c98f6e", "#b47756", "#a35243", "#863e33", "#d2a23f", "#7a3a30", "#e8cfa9", "#c6a071", "#9a4a3c", "#7a352b"], pil=.65, about="Melk's walls: red-brown and ochre scagliola, gilt capitals and mouldings"),
        "sacre wall": storey(4.6, 13.5, ["#e4ddcd", "#d3cab6", "#ddd4c0", "#c9bea6", "#b08f4e", "#a89f8c", "#ece6d8", "#c4baa5", "#d6ccb7", "#bfb39b"], pil=.7, dado=1.2, about="the Sacre-Coeur's walls: pale stone, engaged shafts, bands of inlay"),
        "wren wall": storey(5.4, 15.0, ["#e6dfcf", "#d6cdb9", "#ded6c3", "#cbc1ab", "#c9a865", "#cfc6b2", "#eee8da", "#bdb39d", "#e2dac8", "#cfc5b0"], pil=1.0, dado=1.4, flutes=6, about="St Paul's walls: fluted Corinthian pilasters on Portland stone, panels and a rose between")})


INSIDE = {"teotihuacan": teotihuacan, "pisa": pisa, "sacre-coeur": sacre_coeur, "karlskirche": karlskirche, "frauenkirche": frauenkirche, "melk": melk, "st-pauls": st_pauls, "versailles": versailles, "schwerin": schwerin,
          "fulda": fulda, "frauenkirche-munich": munich, "jeronimos": jeronimos, "st-peters": st_peters, "us-capitol": us_capitol, "parliament": parliament, "topkapi": lambda add: topkapi(add) + harem_hall(add) + harem_rooms(add), "drachenburg": drachenburg, "zwinger": zwinger, "grand-palace": grand_palace, "milan": milan, "hassan-ii-mosque": hassan_ii, "sultan-qaboos": sultan_qaboos, "borobudur": borobudur, "angkor-wat": angkor_wat, "didyma": didyma, "abu-simbel": abu_simbel, "kandariya": kandariya, "tikal": tikal, "chichen-itza": chichen_itza, "arena": arena, "potala": potala, "byodo-in": byodo_in, "caerphilly": caerphilly, "djenne": djenne, "erechtheion": erechtheion, "florence": florence, "maria-laach": maria_laach, "fishermans-bastion": matthias, "st-marks": st_marks, "albrechtsburg": albrechtsburg,
          "temple-of-heaven": temple_of_heaven, "forbidden-city": forbidden_city, "colosseum": colosseum, "hephaestus": hephaestus, "st-basil": st_basil}


def doorway(parts, name, face, x, z, y=0, w=2.2, spr=2.9, head="flat"):
    """a door cut in one face of the enclosure `name`, at x, z in the world and y over its foot (a generator's own step, before
    `apply`): where two blocks touch each has its own wall, so it takes one in each. A window in its way gives place to it"""
    v = parts[name]; cx, _, cz = v["at"][0][:3]; at = r3({"0": x - cx, "1": cz - z, "2": cx - x, "3": z - cz}[face]); base = 0
    for i, tier in enumerate(v["faces"][face]):
        if "h" not in tier or y < base + tier["h"]: break
        base += tier["h"]
    o = {"at": at, "width": w, "sill": r3(y - base), "springing": r3(y - base + spr), "head": {"profile": head}, "glass": False}
    v["faces"][face][i] = {**tier, "openings": [*(q for q in tier["openings"] if abs(q["at"] - at) > (q["width"] + w) / 2 + .3), o]}


def unpaned(parts):
    """no pane in an opening that reaches the floor: `glass` on a whole wall glazed its doors too, behind their leaves"""
    for v in parts.values():
        for spec in (v.get("faces") or {}).values():
            for tier in spec:
                for q in tier.get("openings") or []:
                    if q.get("sill") == 0: q["glass"] = False


def apply(name):
    path = os.path.join(ROOT, f"assets/architecture/{name}.json"); text = open(path).read(); d = json.loads(text)
    line = text.split("\n", 2)[1]; ind = len(line) - len(line.lstrip())
    for k in d.pop("_inside", []): d["parts"].pop(k, None); d["build"] = [b for b in d["build"] if b != k]
    mine = []
    def add(k, v):
        if k in d["parts"]: raise KeyError(f"{name}: part {k!r} is there already")
        d["parts"][k] = v; d["build"].append(k); mine.append(k)
    rules = INSIDE[name](add); d["_inside"] = mine
    write_json(path, d, indent=ind, ensure_ascii="\\u" in text or text.isascii()); dress(name, rules); print(f"{name}: inside, {len(mine)} parts, {len(rules)} rules")


if __name__ == "__main__":
    patterns()
    for n in sys.argv[1:] or INSIDE: apply(n)
