"""PAGODAS OF BRICK AND OF WOOD, and a pavilion over a river (2027-01-01).
One generator, `brick`, makes China's close-eaved and storeyed towers from a table of their sides, storeys, heights and the curve they draw in by:
#   small-wild-goose   Xi'an, 707: square, thirteen eaves left of fifteen, the top broken off
#   dali-pagodas       Dali, 9th and 10th c.: one square tower of sixteen eaves, two of eight sides and ten
#   liaodi-pagoda      Dingzhou, 1055: eight sides, eleven storeys, 84 m, the highest old one in China
#   white-horse-temple Luoyang: the Qiyun pagoda of 1175 (square, thirteen eaves), the gate with its two horses, the first hall
`tiered` (docs/arch.md) makes the wooden ones:
#   negoro-daito       Negoro-ji, 1547: the largest tahoto, a round storey on a square one
#   tengwang-pavilion  Nanchang, 1989
    python3 code/tools/archgen/pagodas_more.py [name ...]
MEASURED and ESTIMATED stand in each _about; outlines from OpenStreetMap (ODbL)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box, rails
from precinct import Grounds, IRON, LAWN, block_of, flow, pierce, rocks, shaft_of, turret
from meshkit import Mesh
from stairs import flight_foot
PI, Q = math.pi, math.pi / 2
RD, FLAT = "semicircular", {"profile": "flat"}
SRC = " (code/tools/archgen/pagodas_more.py)"
GOLD = lambda *p: {"parts": list(p), "pattern": "roofs/gold leaf"}


def brick(A, nm, x, z, n, w0, H, storeys, h1, w1, bulge=1.6, eave=.75, k=6, y0=0.0, arch=.9, last=0, doors=True, every=1, about=None):
    """a brick tower of `n` sides (4 or 8), w0 across its faces at the foot and w1 at the top, `H` high to its last eave from y0, `h1` its first storey, then `storeys` eaves, each of `k` courses corbelled out to `eave` and as many
    in again; it draws in as t ** bulge. `arch`: how wide the windows are; `last`: courses of a broken top. Returns the height reached"""
    ap = math.cos(PI / n); W = lambda t: w0 + (w1 - w0) * t ** bulge; M = Mesh(); R = lambda w: w / 2 / ap; hh = [h1] + [(H - h1) / (storeys - 1) * (1.16 - .32 * i / max(1, storeys - 2)) for i in range(storeys - 1)]; y = y0 + h1; wins = {}; yr = y - .02
    prof, w = [(R(w0) * .5, yr), (R(w0), yr)], w0
    for i in range(storeys):
        t = (i + 1) / storeys; nw = W(t); e = eave * (1 - .35 * i / storeys); st = e / k; c = min(.11, hh[min(i + 1, storeys - 1)] * .3 / k)
        for j in range(k): prof += [(R(w + 2 * st * (j + 1)), y), (R(w + 2 * st * (j + 1)), y + c)]; y += c
        y += .06; prof.append((R(w + 2 * e), y)); m = max(2, k - 2)
        for j in range(m): q = w + 2 * e + (nw - w - 2 * e) * (j + 1) / m; prof += [(R(q), y), (R(q), y + c * .8)]; y += c * .8
        if i < storeys - 1: h = hh[i + 1] - (2 * k - 2) * c * .9; prof.append((R(nw), y + h)); wins.setdefault(r4(min(arch, nw * .3)), []).append((y, h, nw)); y += h
        w = nw
    for j in range(last): prof += [(R(w * (1 - .16 * (j + 1))), y), (R(w * (1 - .16 * (j + 1))), y + .3 + .2 * (j % 2))]; y += .3 + .2 * (j % 2)
    M.lathe([p for i, p in enumerate(prof) if not i or p != prof[i - 1]], n, x, z)
    rect = {"rect": [w0, w0]} if n == 4 else {"sides": n, "radius": r4(R(w0))}; T = r4(w0 * .26); f = ("0", "2") if n == 4 else ("7", "3"); dr = [{"at": 0, "width": r4(min(2.2, w0 * .2)), "sill": 0, "springing": 2.4, "head": RD}]
    A(nm + " foot", {"type": "enclosure", "plan": rect, "thickness": T, "height": r4(h1), "glass": False, "interior": True, "openings": [], "faces": {f[0]: dr, f[1]: dr} if doors else {}, "at": [at(x, y0, z)]}); A(nm + " vault", {"type": "prism", "plan": {"rect": [r4(w0 * .6)] * 2} if n == 4 else {"sides": n, "radius": r4(R(w0 * .6))}, "height": .5, "flatRoof": True, "at": [at(x, y0 + h1 - .5, z)]}); A(nm, M.part(), about=about)
    yaw = [2 * PI * i / n for i in range(n)]
    for i, (aw, L) in enumerate(wins.items()):
        for j, (yy, h, nw) in enumerate(L):
            hi = min(h * .72, aw * 2.2); s = aw / 2; out = [[-s, 0], [s, 0]] + [[r4(s * math.cos(PI * q / 8)), r4(hi - s + s * math.sin(PI * q / 8))] for q in range(9)]; out = [[r4(u), r4(v)] for u, v in out if v > -1e-6]
            A(f"{nm} windows {i * 20 + j + 1}", {"type": "screen", "outline": out, "t": .07, "at": [at(x + (nw / 2 + .02) * math.sin(a), yy + .12, z + (nw / 2 + .02) * math.cos(a), a) for a in yaw[::every]]})
    return y


def sorin(A, nm, x, z, y, h, r, n=9):
    """the spire: an upturned bowl, rings, the jewel"""
    P = [(r, y - .05), (r, y + .02 * h), (r * .9, y + .07 * h), (r * .3, y + .12 * h)]; [P.extend([(r * (.62 - .03 * i), y + h * (.16 + .06 * i)), (r * (.62 - .03 * i), y + h * (.18 + .06 * i)), (.09, y + h * (.185 + .06 * i)), (.09, y + h * (.218 + .06 * i))]) for i in range(n)]
    A(nm, Mesh().lathe(P + [(.3 * r, y + h * .76), (.42 * r, y + h * .82), (.2 * r, y + h * .88), (.3 * r, y + h * .93), (.02, y + h)], 16, x, z).part(), about="the gilt spire" if nm == "spire" else None)


def stair(A, nm, x, z, d, half, w, h, y0=0.0, run=.3, rise=.165):
    """a flight up to the edge, `half` from (x, z), of a platform h high, climbing against the unit direction d"""
    n = math.ceil(h / rise - 1e-6); fx, fz, yaw = flight_foot((x + d[0] * (half + n * run - .01), z + d[1] * (half + n * run - .01)), (-d[0], -d[1]), w); A(nm, {"type": "flight", "steps": n, "run": run, "top": h, "width": w, "landing": 0, "at": [at(fx, y0, fz, yaw)]})


QING = {"pattern": "stone/brick", "palette": "xian-brick"}
DARK = lambda P, *n: {"parts": [p for p in P if any(p.startswith(q + " windows") for q in n)], "color": "#3a332b", "accent": "#2c2620", "pat": "plain"}


PAVE, TILES, REDWALL, TIMBER = ("floors/flagstones", "qing-brick"), ("roofs/tube tiles", "slate"), ("stone/plaster", ["#a8432f", "#963a28", "#b85440", "#7f2f20"]), {"color": "#8f2a1e", "accent": "#7a2118", "pat": "plaster"}
LATTICE = lambda P, *n: {"parts": [p for p in P if any(p.startswith(q + " windows") for q in n)], "pattern": "painted/lattice", "palette": ["#5a4630", "#2b2118", "#6e583e"]}


def court(S, x0, z0, x1, z1, gate=True, gx=0, wall=REDWALL, h=3.2, about="the temple's red wall under its tiles", gw=5.5, caps=TILES):
    """a temple's precinct: its wall, the gate hall in the front (+z) side between two lions"""
    S.wall("temple wall", [(gx - gw, z1), (x0, z1), (x0, z0), (x1, z0), (x1, z1), (gx + gw, z1)], h, .5, 0, wall, caplook=caps, about=about)
    if gate: S.temple_hall("gate hall", gx, z1, 3, 2, about="THE GATE", bd=3.2, backSill=0, backSteps=1); lions(S, [(gx + s * 5.6, 0, z1 + 7.4) for s in (-1, 1)])


def lions(S, at_): S.D.add("gate lions", {"type": "component", "use": "components/couchant-lion", "params": {}, "at": [at(*p) for p in at_]}, about="a pair of lions before the gate"); S.rules.append({"parts": ["gate lions"], "pattern": "stone/granite", "palette": "granite"})


def belfry(S, nm, x, z, drum=False, y=0):
    """an open pavilion with the temple's bell in it, or its drum"""
    S.D.add(nm, {"type": "tiered", "storeys": [{"w": 6, "l": 6, "h": 4.4}], "wall": {"t": .25}, "windows": False, "roof": {"pitch": 30, "overhang": 1.6, "upturn": .4, "flare": .3}, "top": {"form": "hip", "pitch": 34, "overhang": 1.6}, "floors": False, "door": [{"side": s, "width": 3.6, "height": 3.3} for s in "nsew"], "at": [at(x, y, z)]}, about="the drum, struck at dusk" if drum else "the bell, rung at dawn")
    S.rules += [{"parts": [nm], "surface": "roof", "pattern": TILES[0], "palette": TILES[1]}, {"parts": [nm], **TIMBER}]
    if drum: S.put(nm + " stand", box(1.5, 1.5, 1.02, [at(x, y, z)]), ("timber/planks", "walnut")); S.put(nm + "'s drum", {"type": "column", "radius": .95, "height": 1.5, "sides": 24, "at": [at(x, y + 1.0, z)]}, "#8a2f22")
    else: S.put(nm + " frame", Mesh().box(x, z, 3.0, .3, y + 3.3, y + 3.62).box(x - 1.35, z, .3, .3, y, y + 3.32).box(x + 1.35, z, .3, .3, y, y + 3.32).part(), ("materials/lacquer", "chinese-red")); S.put(nm + "'s bell", Mesh().lathe([(1.0, y + 1.0), (1.02, y + 1.2), (.86, y + 1.5), (.8, y + 2.6), (.62, y + 2.95), (.2, y + 3.05), (.12, y + 3.35), (.02, y + 3.4)], 20, x, z).part(), ("materials/hammered", "iron"))


def steles(S, places, h=3.4, about="inscribed stones on their plinths"): S.put("steles", Mesh().box(0, 0, 1.9, 1.1, 0, .7).box(0, 0, 1.2, .34, .68, h).box(0, 0, 1.4, .44, h - .02, h + .8).part(at=[at(*p) for p in places]), ("stone/granite", "basalt"), about)
def censer(S, places): S.put("censer", Mesh().box(0, 0, 2.0, 1.6, 0, .5).lathe([(.5, .49), (.34, .7), (.34, 1.1), (.85, 1.3), (.95, 1.9), (.8, 2.1), (.6, 1.6), (.02, 1.6)], 20).part(at=[at(*p) for p in places]), ("materials/hammered", "iron"), "an iron censer for the incense")


def small_goose():
    S = Grounds("small-wild-goose", "Small Wild Goose Pagoda"); A = S.D.add; A("platform", box(23.4, 23.4, 3.2, [at(0, 0, 0)], walked=True), about="its platform of brick"); [stair(A, f"stair {i + 1}", 0, 0, (0, s), 11.7, 3.0, 3.2) for i, s in enumerate((1, -1))]
    brick(A, "tower", 0, 0, 4, 11.38, 38.2, 13, 7.6, 5.2, bulge=2.1, eave=.85, k=7, y0=3.2, arch=1.0, last=3, every=2, about="THE TOWER: thirteen close eaves of fifteen, swelling and drawn in like a cone of sugar; the earthquakes of 1487 and 1556 split it, shut it again and threw down its head")
    A("lintels", box(3.2, .16, .75, [at(0, 6.9, s * 5.72) for s in (-1, 1)]), about="the door lintels, engraved with worshippers"); bx, bz = 41, 97
    A("bell pavilion", {"type": "tiered", "storeys": [{"w": 6, "l": 6, "h": 4.4}], "wall": {"t": .25}, "windows": False, "roof": {"pitch": 30, "overhang": 1.6, "upturn": .4, "flare": .3}, "top": {"form": "hip", "pitch": 34, "overhang": 1.6}, "floors": False, "door": [{"side": s, "width": 3.6, "height": 3.3} for s in "nsew"], "at": [at(bx, 0, bz)]}, about="the bell of 1192, rung at dawn: one of the eight views of the plain"); A("bell stand", box(3.0, .3, .32, [at(bx, 3.3, bz)])); A("bell posts", box(.3, .3, 3.32, [at(bx + s * 1.35, 0, bz) for s in (-1, 1)])); A("bell", Mesh().lathe([(1.0, 1.0), (1.02, 1.2), (.86, 1.5), (.8, 2.6), (.62, 2.95), (.2, 3.05), (.12, 3.35), (.02, 3.4)], 20, bx, bz).part())
    P = S.D.parts; jianfu(S); [S.leaves("chinese-gate", "tower foot", (0, s)) for s in (-1, 1)]
    S.D.first(["ground", "bell posts", "drum stand"]); S.write("THE SMALL WILD GOOSE PAGODA, Jianfu Temple, Xi'an, China (707-10), for the scriptures the monk Yijing brought from India by sea: the model of all close-eaved towers, next to its storeyed elder, the Great Wild Goose. +z the south. "
            "MEASURED (Wikipedia, a survey of 1989): 43.4 m high, the foot 11.38 m square, thirteen of fifteen eaves. (OpenStreetMap, ODbL) the places and sizes of halls, towers and corridors on the axis. ESTIMATED: storeys, curve, platform, the halls' forms. NOT BUILT: the wooden stairs inside, the museum's new houses to the west." + SRC,
            [DARK(P, "tower"), {"parts": ["lintels"], "pattern": "stone/ashlar fine", "palette": "granite"}, {"parts": ["bell"], "pattern": "materials/hammered", "palette": "iron"}, {"parts": ["bell posts", "bell stand"], "pattern": "materials/lacquer", "palette": "chinese-red"}, {"parts": ["bell pavilion"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "slate"}, {"parts": ["bell pavilion"], "color": "#8f2a1e", "accent": "#7a2118", "pat": "plaster"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "qing-brick"}, QING], {"color": "#b39f80", "accent": "#94825f", "pat": "brick"},
            era="710-today", region="China (Xi'an)", facts={"height": {"value": 43.4, "src": "Wikipedia"}, "side": {"value": 11.38, "src": "Wikipedia"}})


def jianfu(S):
    """the Jianfu temple round the pagoda, on its axis from the south: gate, bell and drum, corridors, the Buddha's hall, the library, the pagoda, the White-robed Guanyin's pavilion; old scholar trees and ginkgos"""
    pave, wall = ("floors/flagstones", "qing-brick"), ("stone/plaster", ["#a8432f", "#963a28", "#b85440", "#7f2f20"]); S.put("ground", box(116, 226, .3, [at(2, -.3, 50)], walked=True), ("materials/grass", "lawn")); tiles = ("roofs/tube tiles", "slate"); S.sheet("axis", [(-4, -57, 4, -11.8), (-4, 15.5, 4, 162), (-20, 11.9, 20, 15.4), (-20, -15.4, 20, -11.9), (-52, 42, -4.1, 46), (4.1, 42, 52, 46), (-30, 84, -4.1, 99), (4.1, 84, 34, 99), (-31, 130, -4.1, 140), (4.1, 130, 36, 140), (-19, -11.8, -13, 11.8), (13, -11.8, 19, 11.8)], pave, .05, about="the temple's way, from the gate to the tower")
    for nm, x, z, nx, nz, k, ab in (("gate hall", 2, 154, 5, 2, {"backSill": 0, "backSteps": 1}, "THE GATE"), ("Buddha hall", 2, 75, 5, 2, {"bw": 4.2, "bd": 5.2, "H": 5.4}, "THE GREAT HALL of the Buddha"), ("library", 1, 34, 5, 2, {"backSill": 0, "backSteps": 1}, "THE SUTRA LIBRARY"), ("abbot hall", -27, 34, 3, 2, {"bd": 3.4}, "the abbot's hall"), ("guest hall", 29, 34, 3, 2, {"bd": 3.4}, None), ("Guanyin pavilion", 0, -40, 3, 2, {}, "the pavilion of the White-robed Guanyin")): S.temple_hall(nm, x, z, nx, nz, about=ab, **k)
    for s, nm in ((1, "east"), (-1, "west")):
        x = 43 if s > 0 else -40; S.temple_hall(f"{nm} corridor", x, 124, 11, 1, yaw=-s * Q, about="THE CORRIDORS at the sides of the front court, 43 m" if s > 0 else None, bd=4.6, H=3.6, plat=.5)
    S.D.add("drum tower", {**S.D.parts["bell pavilion"], "at": [at(-41, 0, 97)]}, about="the drum, struck at dusk"); S.rules += [{"parts": ["drum tower"], "surface": "roof", "pattern": tiles[0], "palette": tiles[1]}, {"parts": ["drum tower"], "color": "#8f2a1e", "accent": "#7a2118", "pat": "plaster"}]; S.put("drum", {"type": "column", "radius": .95, "height": 1.5, "sides": 24, "at": [at(-41, 1.0, 97)]}, "#8a2f22"); S.put("drum stand", box(1.5, 1.5, 1.02, [at(-41, 0, 97)]), ("timber/planks", "walnut"))
    S.wall("temple wall", [(-7.5, 154), (-54, 154), (-54, -60), (58, -60), (58, 154), (11.5, 154)], 3.2, .5, 0, wall, caplook=tiles, about="the temple's red wall under its tiles"); S.D.add("gate lions", {"type": "component", "use": "components/couchant-lion", "params": {}, "at": [at(2 + s * 5.4, 0, 161.0) for s in (-1, 1)]}, about="a pair of lions before the gate"); S.rules.append({"parts": ["gate lions"], "pattern": "stone/granite", "palette": "granite"})
    T = Mesh().box(0, 0, 1.9, 1.1, 0, .7).box(0, 0, 1.2, .34, .68, 3.3).box(0, 0, 1.4, .44, 3.28, 4.1); S.put("steles", T.part(at=[at(x, 0, z) for x, z in ((-9, 62), (13, 62), (-9, 22), (11, 22), (-17, 20), (19, 20))]), ("stone/granite", "basalt"), "inscribed stones that tell of the repairs"); D = Mesh().box(0, 0, 2.0, 1.6, 0, .5).lathe([(.5, .49), (.34, .7), (.34, 1.1), (.85, 1.3), (.95, 1.9), (.8, 2.1), (.6, 1.6), (.02, 1.6)], 20); S.put("censer", D.part(at=[at(2, 0, 90), at(0, 0, 21)]), ("materials/hammered", "iron"), "iron censers before the hall and the tower")
    S.bed("peonies", [(s * 11 - 4 + 1, 52, s * 11 + 4 + 1, 58) for s in (-1, 1)] + [(s * 24 - 4, -28, s * 24 + 4, -22) for s in (-1, 1)], 0, .45, about="peonies, the flower of Xi'an"); S.hedge("hedges", [(s * 11 - 4.6 + 1, 51.3, s * 11 + 4.6 + 1, 51.9) for s in (-1, 1)] + [(s * 11 - 4.6 + 1, 58.1, s * 11 + 4.6 + 1, 58.7) for s in (-1, 1)], 0, .6)
    S.grow("scholar trees", "robinia", [(s * x + 1, z) for s in (-1, 1) for x, z in ((24, 4), (24, -8), (34, 16), (42, 60), (30, 62), (14, 112), (14, 124), (44, -24), (36, -44), (48, 6))], 13, "scholar trees, some of a thousand years"); S.grow("ginkgos", "ginkgo", [(s * 22 + 1, z) for s in (-1, 1) for z in (74, 112, 124, -50)], 14); S.grow("pines", "pine", [(s * 50 + 2, z) for s in (-1, 1) for z in (-50, -10, 24, 78)], 9)
    S.things("lanterns", "modern/street/heritage-lamp", [(s * 5.2, 0, z, 0) for s in (-1, 1) for z in (-30, 24, 56, 104, 120, 136)]); S.things("benches", "modern/street/bench", [(s * 20.4, 0, z, -s * Q) for s in (-1, 1) for z in (-4, 8)])


def dali():
    S = Grounds("dali-pagodas", "Three Pagodas of Dali"); A = S.D.add; A("platform", box(33, 33, 1.3, [at(0, 0, 0)], walked=True), about="the double platform"); A("upper platform", box(21, 21, 1.5, [at(0, 1.3, 0)], walked=True)); stair(A, "stair 1", 0, 0, (0, 1), 16.5, 5, 1.3); stair(A, "stair 2", 0, 0, (0, 1), 10.5, 4, 1.5, y0=1.3)
    y = brick(A, "Qianxun", 0, 0, 4, 9.9, 59.0, 16, 12.0, 4.6, bulge=2.6, eave=.8, k=5, y0=2.8, arch=.9, every=1, about="QIANXUN, 69 m, sixteen close eaves, by masters from Chang'an for the king of Nanzhao (823-40)"); sorin(A, "spire", 0, 0, y, max(4, 71.9 - y), 1.9, 7)
    for s, nm in ((-1, "north tower"), (1, "south tower")):
        x, z = s * 48.5, -52.0; A(nm + " platform", {"type": "prism", "plan": {"sides": 8, "radius": 7.4}, "height": .9, "flatRoof": True, "walked": True, "at": [at(x, 0, z)]}); stair(A, nm + " stair", x, z, (0, 1), 7.4 * math.cos(PI / 8), 3, .9); yt = brick(A, nm, x, z, 8, 7.0, 35.5, 10, 6.6, 3.0, bulge=1.5, eave=.6, k=5, y0=.9, arch=.7, doors=False, every=2, about="the two smaller, 42 m, of eight sides and ten storeys, a century younger and solid; they lean a little to each other"); sorin(A, nm + " spire", x, z, yt, max(3, 43.1 - yt), 1.2, 5)
    dali_park(S)
    sp = ["spire", "north tower spire", "south tower spire"]; S.write("THE THREE PAGODAS of Chongsheng Temple, Dali, Yunnan, China: at the foot of the Cangshan, white with lime, since the kingdom of Nanzhao. They have outlived the temple, its rebuildings and some thirty earthquakes. +z the east, the lake. "
            "MEASURED (Wikipedia): 69.1 m with sixteen eaves and 42.2 m with ten; they stand some 70 m apart in a triangle. ESTIMATED: sides, curve, platforms. LEFT OUT: the new temple behind them (2005). NOT BUILT: the stairs inside. CHANGED: the pool stands nearer." + SRC,
            [GOLD(*sp), LATTICE(S.D.parts, "Qianxun", "north tower", "south tower"), {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": ["platform", "upper platform", "stair 1", "stair 2"], "pattern": "stone/ashlar", "palette": "granite"}, {"pattern": "stone/plaster", "palette": ["#eae4d4", "#ddd5c1", "#f1ece0", "#c9bfa8"]}], {"color": "#eae4d4", "accent": "#c9bfa8", "pat": "plaster"},
            era="840-today", region="China (Dali, Yunnan)", facts={"Qianxun": {"value": 69.1, "src": "Wikipedia"}, "the others": {"value": 42.2, "src": "Wikipedia"}})


def dali_park(S):
    """the terraces' white rails, the wall with the four great characters' panels, the bell pavilion, the pool that doubles the towers, the garden under the Cangshan"""
    white = ("stone/marble", "carrara"); e = 16.1; f = 10.2; S.balustrade("terrace rails", [((-e, e), (-2.9, e)), ((2.9, e), (e, e)), ((e, e), (e, -e)), ((e, -e), (-e, -e)), ((-e, -e), (-e, e))], 1.3, look=white, about="rails of Dali's own marble, the stone that bears the town's name"); S.balustrade("upper rails", [((-f, f), (-2.4, f)), ((2.4, f), (f, f)), ((f, f), (f, -f)), ((f, -f), (-f, -f)), ((-f, -f), (-f, f))], 2.8, look=white)
    S.put("ground", box(134, 146, .3, [at(0, -.3, -28)], walked=True), LAWN); S.sheet("ways", [(-5, 20, 5, 44), (-26, 16.6, 26, 20), (-62, -36, 62, -32), (-26, -32, -21, 16.6), (21, -32, 26, 16.6), (-50.5, -44.4, -46.5, -36), (46.5, -44.4, 50.5, -36)], ("floors/flagstones", "granite"), .05, about="the flagged ways")
    S.put("character wall", Mesh().box(0, 31, 17, 1.4, 0, .9).box(0, 31, 16, .8, .88, 4.2).part(), ("stone/ashlar fine", "granite"), "THE WALL of four marble panels: 'for ever guarding hills and rivers', written by a duke of the Ming against earthquakes"); S.put("character wall tiles", {"type": "roof", "form": "gable", "width": 1.2, "length": 16, "pitch": 34, "overhang": .3, "at": [at(0, 4.18, 31, Q)]}, TILES)
    S.put("marble panels", box(2.6, .1, 2.6, [at(-5.7 + 3.8 * i, 1.25, 31.38) for i in range(4)]), white); M = Mesh()
    for i in range(4):
        for k, (u, v, a, b) in enumerate(((-.6, .5, 1.2, .16), (-.7, -.2, 1.4, .16), (-.08, -.9, .16, 1.8), (-.6, -.85, .5, .14), (.1, -.75, .6, .14), (.35 - .2 * (i % 2), -.1, .14, .8))): x = -5.7 + 3.8 * i + u * (1 if (i + k) % 3 else -1) * .9 + (0 if (i + k) % 3 else 0); w = a if (i + k) % 3 else -a; M.box(x + w / 2 * .9, 31.44, abs(a) * .9, .06, 2.55 + v, 2.55 + v + b)
    S.put("characters", M.part(), "#2f3a5a"); S.water("mirror pool", -46, -94, 46, -72, .12, about="THE POOL that doubles the towers"); S.wall("pool kerb", [(-46, -72), (46, -72), (46, -94), (-46, -94), (-46, -72)], .32, .6, 0, ("stone/ashlar fine", "granite")); belfry(S, "bell pavilion", 40, 18); belfry(S, "drum pavilion", -40, 18, True); steles(S, [(s * 12, 0, 26, 0) for s in (-1, 1)]); lions(S, [(s * 7, 0, 38) for s in (-1, 1)])
    S.bed("camellias", [(s * 36 - 7, -4, s * 36 + 7, 1) for s in (-1, 1)] + [(s * 20 - 6, -48, s * 20 + 6, -42) for s in (-1, 1)], 0, .6, "camellias and azaleas, Dali's flowers"); S.hedge("hedges", [(s * 36 - 7.7, z, s * 36 + 7.7, z + .5) for s in (-1, 1) for z in (-4.7, 1.2)], 0, .7); S.grow("cypresses", "cypress", [(s * x, z) for s in (-1, 1) for x, z in ((30, 30), (48, 36), (58, 22), (58, 4), (58, -14), (33, -14), (30, -50), (62, -50), (62, -66), (14, -60))], 12); S.grow("camellia trees", "magnolia", [(s * x, z) for s in (-1, 1) for x, z in ((34, 8), (48, -8), (26, -62))], 6); S.grow("willows", "willow", [(s * 52, z) for s in (-1, 1) for z in (-76, -90)], 9)
    S.things("lanterns", "modern/street/heritage-lamp", [(s * 6.4, 0, z, 0) for s in (-1, 1) for z in (24, 40)]); [S.leaves("chinese-gate", "Qianxun foot", (0, s)) for s in (-1, 1)]


def liaodi():
    S = Grounds("liaodi-pagoda", "Liaodi Pagoda"); A = S.D.add; w = 24.0; oc = lambda r: {"sides": 8, "radius": r4(r / math.cos(PI / 8))}; A("platform", {"type": "prism", "plan": oc(17.0), "height": 1.8, "walked": True, "railing": False, "at": [at(0, 0, 0)]}, about="the eight-sided platform"); stair(A, "stair", 0, 0, (0, 1), 17.0, 5, 1.8)
    y = brick(A, "tower", 0, 0, 8, w, 74.0, 11, 9.8, 13.2, bulge=1.25, eave=1.1, k=7, y0=1.8, arch=1.5, every=2, about="THE TOWER, 84 m in eleven storeys, 54 years building: the highest old pagoda in China")
    sorin(A, "spire", 0, 0, y + 1.9, max(4, 83.6 - y), 1.6, 6); A("roof", Mesh().lathe([(7.6, y - .2), (7.9, y), (4.6, y + .8), (1.5, y + 2.0)], 8).part(), about="its tiled roof")
    A("first gallery", Mesh().lathe([(w / 2 / math.cos(PI / 8) - .1, 7.3), (w / 2 / math.cos(PI / 8) + 1.5, 6.5), (w / 2 / math.cos(PI / 8) + 1.5, 6.3), (w / 2 / math.cos(PI / 8) - .1, 6.5)], 8).part(), about="the eave round the ground floor")
    FW = [p for p in S.D.parts if p.startswith("tower windows")]; f2 = []                                             # false lattice windows on the slanting sides
    for p in FW:
        q = S.D.parts[p]; r, y_ = q["at"][0][2], q["at"][0][1]; nm = p.replace("windows", "false windows"); A(nm, {"type": "box", "width": 1.5, "length": .08, "height": 1.5, "at": [at(r * math.sin(a), y_ + .5, r * math.cos(a), a) for a in [PI / 4 + Q * i for i in range(4)]]}); f2.append(nm)
    liaodi_court(S, w)
    S.write("THE LIAODI PAGODA, Kaiyuan Temple, Dingzhou, Hebei, China (1001-55). A monk's relics from India are its reason in the books; its name, 'watching the Liao', gives the other: from its top the Song army looked out over the border. One side fell in 1884 and was built up again a century later. +z the south. "
            "MEASURED (Wikipedia): 84 m, eleven storeys, eight sides, doors on four and false windows on the other four. ESTIMATED: the width (24 m), storeys. NOT BUILT: the stair and the painted galleries above the first." + SRC,
            [GOLD("spire"), LATTICE(S.D.parts, "tower"), {"parts": f2, "pattern": "painted/lattice", "palette": ["#9c8f78", "#6e6350", "#b3a68e"]}, {"parts": ["roof", "first gallery"], "pattern": "roofs/tube tiles", "palette": "slate"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "qing-brick"}, {"parts": ["platform", "stair", "cross stairs 1", "cross stairs 2"], "pattern": "stone/ashlar", "palette": "granite"}, {"pattern": "stone/brick", "palette": ["#cfc4ae", "#c2b69e", "#dbd1bd", "#a99d85"]}], {"color": "#cfc4ae", "accent": "#a99d85", "pat": "brick"},
            era="1055-today", region="China (Dingzhou, Hebei)", facts={"height": {"value": 84, "src": "Wikipedia"}, "storeys": {"value": 11, "src": "Wikipedia"}})


def liaodi_gallery(S, y0, w):
    """the stair in the inner tower and the first gallery over it: a brick room round the well, a passage through the thick wall to a window on each of the four straight sides"""
    brk = ("stone/brick", ["#cbbd9f", "#bdae8e", "#d8ccb2", "#a3946f"]); W_ = S.D.parts["tower windows 1"]["at"]; yw, zw = W_[0][1], W_[0][2]; top = r4(yw - .1); a, b, hh = 5.9, 7.0, 4.2; ap = math.cos(PI / 8); S.D.parts.pop("tower windows 1"); S.D.build.remove("tower windows 1")
    turret(S, "inner stair", 2.2, y0, top, PI / 2, (2.1, 3.0), look=brk, h=2.3, about="THE STAIR in the inner tower, up to the first gallery; those above are shut"); S.leaf("chinese-gate", 0, y0, 2.95, 0, 1.3, 2.3); slab = lambda y, t, hole: {"type": "prism", "plan": {"sides": 8, "radius": r4(b / ap)} | ({"well": {"radius": 2.28, "sides": 24}} if hole else {}), "height": t, "flatRoof": True, "railing": False, "walked": hole, "at": [at(0, y, 0)]}
    S.D.parts["tower vault"] = slab(y0 + 9.3, r4(top - y0 - 9.3), True); S.put("gallery ceiling", slab(top + hh - .02, .4, False), brk); o_ = [{"at": 0, "width": 1.3, "sill": 0, "springing": 1.7, "head": RD}]
    S.put("gallery walls", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(b / ap)}, "thickness": b - a, "height": hh, "glass": False, "interior": True, "openings": [], "faces": {f: o_ for f in "1357"}, "at": [at(0, top - .01, 0)]}, brk, "THE FIRST GALLERY"); P, tw = Mesh(), Mesh(); tw.V, tw.F = [tuple(S.D.parts["tower"]["verts"][i:i + 3]) for i in range(0, len(S.D.parts["tower"]["verts"]), 3)], [tuple(S.D.parts["tower"]["faces"][i:i + 3]) for i in range(0, len(S.D.parts["tower"]["faces"]), 3)]
    L = zw - b + .3; [P.box(x, b + L / 2 - .35, .3, L, top - .3, top + 2.7) for x in (-.8, .8)]; P.box(0, b + L / 2 - .35, 1.32, L, top - .3, top - .005).box(0, b + L / 2 - .35, 1.32, L, top + 2.3, top + 2.7)
    for k in range(4): pierce(tw, [((n[0] * math.cos(k * Q) + n[2] * math.sin(k * Q), n[1], n[2] * math.cos(k * Q) - n[0] * math.sin(k * Q)), d) for n, d in block_of(-.65, .65, top, top + 2.3, b, 14)])
    S.D.parts["tower"] |= {k: v for k, v in tw.part().items() if k != "type"}; S.put("window passages", P.part(at=[at(0, 0, 0, k * Q) for k in range(4)]), brk, "passages through five metres of brick to the windows"); S.put("window bars", rails([[x * .6, top + e, zw - .25, .6, top + e, zw - .25] for e in (.5, .95) for x in (-1,)], .03) | {"at": [at(0, 0, 0, k * Q) for k in range(4)]}, IRON)
    S.D.add("gallery Buddhas", {"type": "component", "use": "components/seated-buddha", "params": {"S": .5}, "at": [at(5.2 * math.sin(t), top, 5.2 * math.cos(t), t + PI) for t in [PI / 4 + Q * k for k in range(4)]]}); S.rules.append({"parts": ["gallery Buddhas"], "pattern": "roofs/gold leaf", "palette": "gold"})


def liaodi_court(S, w):
    """the tower's ground floor, a tower within the tower; the court of the Kaiyuan temple about it, its gate, its bell and its stones"""
    y = 1.8; S.put("inner tower", pierce(pierce(Mesh().lathe([(3.3, y - .02), (3.3, y + .5), (3.0, y + .6), (3.0, y + 7.6), (3.5, y + 8.1), (4.6, y + 9.4)], 8), shaft_of(2.3, y - 1, 12)), block_of(-.65, .65, y - 1, y + 2.3, 1.5, 4)).part(), ("stone/brick", ["#cbbd9f", "#bdae8e", "#d8ccb2", "#a3946f"]), "A TOWER WITHIN THE TOWER, its stair inside, bracketed out to carry the floors"); liaodi_gallery(S, y, w); [S.leaves("chinese-gate", "tower foot", (0, s)) for s in (-1, 1)]
    S.put("niches", {"type": "screen", "outline": [[-.8, 0], [.8, 0], [.8, 1.7], [.55, 2.2], [0, 2.5], [-.55, 2.2], [-.8, 1.7]], "t": .1, "at": [at(2.8 * math.sin(a), y + 1.3, 2.8 * math.cos(a), a) for a in [PI / 4 * k for k in (1, 2, 3, 5, 6, 7)]]}, ("painted/cloud scroll", ["#b5543c", "#d9b36a", "#4f7a78", "#e8d9b8"]), "painted niches round it")
    for i, d in enumerate(((1, 0), (-1, 0))): stair(S.D.add, f"cross stairs {i + 1}", 0, 0, d, 17.0, 4, 1.8)
    S.balustrade("platform rail", [((a * 16.6, b * 16.6), (c * 16.6, d * 16.6)) for a, b, c, d in ((.414, 1, .16, 1), (-.16, 1, -.414, 1), (-.414, -1, .414, -1), (1, .414, 1, .13), (1, -.13, 1, -.414), (-1, .414, -1, .13), (-1, -.13, -1, -.414), (.414, 1, 1, .414), (1, -.414, .414, -1), (-.414, -1, -1, -.414), (-1, .414, -.414, 1))], y, look=("stone/ashlar fine", "granite"))
    S.put("ground", box(84, 104, .3, [at(0, -.3, 8)], walked=True), LAWN); court(S, -40, -42, 40, 52); S.sheet("ways", [(-4, 21.5, 4, 46.5), (-4, 57.5, 4, 60), (-26, -26, 26, -21), (-26, 21.4, -4.1, 26), (4.1, 21.4, 26, 26), (-26, -21, -20.9, 21.4), (20.9, -21, 26, 21.4)], PAVE, .05, about="the brick-paved ways about the tower")
    belfry(S, "bell pavilion", 29, 36); belfry(S, "drum pavilion", -29, 36, True); steles(S, [(s * 8, 0, z) for s in (-1, 1) for z in (34, 29)], about="stones that tell how often it was mended, last in 1986"); censer(S, [(0, .05, 36)])
    S.grow("scholar trees", "robinia", [(s * x, z) for s in (-1, 1) for x, z in ((33, 22), (33, 2), (33, -18), (14, 42), (16, -34), (33, -35))], 12, "scholar trees"); S.grow("cypresses", "cypress", [(s * 12, z) for s in (-1, 1) for z in (30, 36)], 7); S.bed("peonies", [(s * 21 - 3, 29, s * 21 + 3, 33) for s in (-1, 1)], 0, .4); S.things("lanterns", "modern/street/heritage-lamp", [(s * 5, 0, z, 0) for s in (-1, 1) for z in (26, 42)])


HALL = {"roof": {"pitch": 30, "overhang": 1.9, "lo": .4, "hi": 1.1, "upturn": .5, "flare": .3}, "wall": {"t": .4}, "floors": False, "brackets": {"s": .6, "every": 1.7}}


def white_horse():
    S = Grounds("white-horse-temple", "White Horse Temple"); A = S.D.add; S.put("ground", Mesh().box(-1, -28, 78, 158, -.3, 0).box(57, 4, 38.02, 94, -.3, 0).part(walked=True), LAWN)
    A("gate", {"type": "wall", "width": 29, "height": 6.4, "thickness": 5.0, "glass": False, "openings": [{"at": 14.5 + x, "width": 3.2, "sill": 0, "springing": 2.6, "head": RD} for x in (-8.5, 0, 8.5)], "at": [at(0, 0, 36.5)]}, about="THE MOUNTAIN GATE, three arches"); A("gate roof", {"type": "roof", "form": "hip", "width": 29, "length": 5, "pitch": 32, "overhang": 1.3, "lo": .9, "hi": 1.05, "upturn": .5, "flare": .3, "at": [at(0, 6.38, 34.0)]})
    A("front walls", box(18, .8, 4.2, [at(s * 23.5, 0, 34.0) for s in (-1, 1)])); A("front wall caps", {"type": "roof", "form": "gable", "width": 1.3, "length": 18, "pitch": 34, "overhang": .1, "at": [at(s * 23.5, 4.18, 34.0, Q) for s in (-1, 1)]})
    A("horses' plinths", box(1.5, 3.0, .7, [at(s * 15.5, 0, 42.5) for s in (-1, 1)])); A("white horses", {"type": "component", "use": "components/equestrian", "params": {"S": 1.1, "stone": "limestone"}, "build": ["__"], "at": [at(s * 15.5, .7, 42.5) for s in (-1, 1)]}, about="THE WHITE HORSES that carried the scriptures, Song stone")
    eq = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/architecture/components/equestrian.json"), encoding="utf-8"))["parts"]; S.D.parts["white horses"]["build"] = [k for k, v in eq.items() if v["type"] == "loft" and not any(w in k for w in ("rider", "leg of", "boot", "thigh", "shin", "rein", "stirrup"))]
    A("hall platform", box(27, 19, 1.0, [at(0, 0, -6)], walked=True)); stair(A, "hall stair", 0, -6, (0, 1), 9.5, 6, 1.0); A("great hall", {"type": "tiered", "storeys": [{"w": 20.5, "l": 13, "h": 5.4}], "windows": {"every": 2.6, "width": 1.9, "end": 1.2, "sill": 1.0, "springing": 3.4, "head": FLAT}, "door": [{"side": "s", "width": 2.8, "height": 3.3}, {"side": "n", "width": 2.2, "height": 3.1}], **HALL, "at": [at(0, 1.0, -6)]}, about="the Great Hall of the Ming")
    A("buddha", {"type": "component", "use": "components/seated-buddha", "params": {}, "at": [at(0, 1.0, -8.5)]}, about="the Buddha within")
    px, pz = 52, -22; A("pagoda platform", box(15, 15, 1.4, [at(px, 0, pz)], walked=True)); stair(A, "pagoda stair", px, pz, (0, 1), 7.5, 3, 1.4); y = brick(A, "Qiyun pagoda", px, pz, 4, 7.8, 21.0, 13, 5.2, 3.4, bulge=2.4, eave=.62, k=5, y0=1.4, arch=.6, every=2, about="THE QIYUN PAGODA (1175), thirteen close eaves: clap your hands at it and frogs answer"); sorin(A, "spire", px, pz, y, 3.6, .9, 5)
    white_horse_line(S, px, pz)
    S.write("THE WHITE HORSE TEMPLE, Luoyang, China, by tradition the first Buddhist temple in the land (AD 68): the emperor Ming dreamt of a golden man, sent west, and two monks came back with the scriptures on white horses. +z the south. "
            "MEASURED (Wikipedia): the Qiyun pagoda 25 m and thirteen eaves. ESTIMATED: gate, hall, platforms, distances (the pagoda stands 200 m off, drawn nearer). LEFT OUT: the new Indian, Thai and Burmese temples beside it. CHANGED: the line of halls is drawn closer together." + SRC,
            [GOLD("spire", "buddha"), LATTICE(S.D.parts, "Qiyun pagoda"), {"parts": ["hall platform", "pagoda platform", "hall stair", "pagoda stair"], "surface": "wall", "pattern": "stone/ashlar fine", "palette": "granite"}, {"parts": ["white horses", "horses' plinths"], "pattern": "stone/ashlar fine", "palette": "limestone"}, {"parts": ["gate roof", "front wall caps"], "pattern": "roofs/tube tiles", "palette": "slate"}, {"parts": ["great hall"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "slate"}, {"parts": ["great hall/brackets"], "color": "#2f6f78", "accent": "#275c64", "pat": "plaster"}, {"parts": ["gate", "front walls", "great hall"], "surface": "wall", "color": "#a33b2a", "accent": "#8a2f21", "pat": "plaster"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "qing-brick"}, QING], {"color": "#b39f80", "accent": "#94825f", "pat": "brick"},
            era="68; 1175-today", region="China (Luoyang)", facts={"pagoda": {"value": 25, "src": "Wikipedia"}})


def white_horse_line(S, px, pz):
    """the line of halls behind the gate, the two monks' graves, the terrace where they worked; the wall about all; the pagoda's own yard"""
    hall = lambda nm, z, nx, ab, **k: S.temple_hall(nm, 0, z, nx, 2, about=ab, **{"backSill": 0, "backSteps": 1, **k}); hall("kings' hall", 15, 5, "THE HALL OF THE HEAVENLY KINGS, the laughing Buddha in it", bw=3.4, bd=4.2); hall("Mahavira hall", -34, 5, "THE MAHAVIRA HALL, its Buddhas of dry lacquer from the Yuan", bw=4.0, bd=5.0, H=4.8); hall("reception hall", -57, 3, "THE HALL OF RECEPTION, burnt and built again in the 1870s", bd=3.8)
    S.block("cool terrace", -17, -98, 17, -74, 0, 6.0, ("stone/brick", "qing-brick"), PAVE, "THE COOL TERRACE, where the two monks from India put the scriptures into Chinese"); stair(S.D.add, "terrace stair", 0, -86, (0, 1), 12, 5, 6.0, run=.3, rise=.18); S.rules.append({"parts": ["terrace stair"], "pattern": "stone/ashlar fine", "palette": "granite"}); S.balustrade("terrace rail", [((-16.7, -74.3), (-2.6, -74.3)), ((2.6, -74.3), (16.7, -74.3)), ((16.7, -74.3), (16.7, -97.7)), ((16.7, -97.7), (-16.7, -97.7)), ((-16.7, -97.7), (-16.7, -74.3))], 6.0, look=("stone/ashlar fine", "granite")); S.temple_hall("Vairocana hall", 0, -87, 5, 2, 6.0, about="THE HALL OF VAIROCANA over it", bw=3.8, bd=4.6, roofForm="hip")
    S.put("graves", Mesh().lathe([(4.2, 0), (4.2, 1.2), (3.7, 1.25), (3.2, 2.5), (2.0, 3.5), (.02, 3.9)], 32).part(at=[at(s * 25, 0, 20) for s in (-1, 1)]), ("materials/meadow", "meadow"), "the graves of the two monks, She Moteng and Zhu Falan"); S.put("grave kerbs", Mesh().lathe([(4.15, 0), (4.5, 0), (4.5, 1.3), (4.15, 1.3)], 32).part(at=[at(s * 25, 0, 20) for s in (-1, 1)]), ("stone/brick", "qing-brick"))
    belfry(S, "bell tower", 26, 4); belfry(S, "drum tower", -26, 4, True); W = [(-14.5, 34), (-36, 34), (-36, -106), (36, -106), (36, 34), (32.5, 34)]; S.wall("temple wall", [(-32.5, 34), *W[1:5], (32.5, 34)], 3.2, .5, 0, REDWALL, caplook=TILES, about="the temple's red wall"); S.sheet("axis", [(-4, 22.5, 4, 30.5), (-16, 37.2, 16, 46.5), (-4, 6.5, 4, 9), (-12, -28, 12, -16.6), (-3, -50, 3, -41), (-3, -70, 3, -62.5), (-24, 6.5, -13, 9), (13, 6.5, 24, 9), (-30, -28, -12.1, -24), (12.1, -28, 30, -24)], PAVE, .05, about="the way from the gate to the terrace")
    steles(S, [(s * 9, 0, 27, 0) for s in (-1, 1)], about="stones with the temple's story, one of the Yuan in Zhao Mengfu's hand"); censer(S, [(0, .05, 7.7), (0, .05, -22)]); S.things("lanterns", "modern/street/heritage-lamp", [(s * 6, 0, z, 0) for s in (-1, 1) for z in (25, -22, -46, -68)]); S.bed("peonies", [(s * 20 - 5, -20, s * 20 + 5, -13) for s in (-1, 1)] + [(s * 17 - 5, -52, s * 17 + 5, -46) for s in (-1, 1)], 0, .45, "Luoyang's peonies"); S.hedge("hedges", [(s * 20 - 5.6, z, s * 20 + 5.6, z + .5) for s in (-1, 1) for z in (-20.7, -12.8)], 0, .6)
    S.grow("cypresses", "cypress", [(s * x, z) for s in (-1, 1) for x, z in ((19, 28), (31, 28), (19, 12), (31, -8), (18, -34), (18, -62), (25, -72), (30, -98), (30, -40))], 11, "old cypresses"); S.grow("scholar trees", "robinia", [(s * 29, z) for s in (-1, 1) for z in (-18, -56, -84)], 11)
    S.wall("pagoda yard", [(px - 3, pz + 24), (px - 14, pz + 24), (px - 14, pz - 16), (px + 20, pz - 16), (px + 20, pz + 24), (px + 3, pz + 24)], 2.2, .45, 0, REDWALL, caplook=TILES, about="the pagoda's yard; it stands apart, to the south-east"); S.sheet("gate floor", [(x - 1.7, 33.5, x + 1.7, 39.5) for x in (-8.5, 0, 8.5)], PAVE, .05); S.sheet("pagoda way", [(px - 2, pz + 10.3, px + 2, 46), (16.1, 41, px - 2.1, 45)], PAVE, .05); S.grow("pagoda cypresses", "cypress", [(px + u, pz + v) for u in (-11, 15) for v in (18, 4, -12)], 9); [S.leaves("chinese-gate", "Qiyun pagoda foot", (px, pz + 4)), S.tiered_leaves("chinese-hall", "great hall"), S.leaves("chinese-gate", "gate")]


def negoro():
    S = Grounds("negoro-daito", "Great Pagoda of Negoro-ji"); A = S.D.add; w = 14.85; A("platform", box(23, 23, 1.5, [at(0, 0, 0)], walked=True), about="the stone platform"); [stair(A, f"stair {i + 1}", 0, 0, d, 11.5, 3.2, 1.5) for i, d in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0)))]
    RF = {"pitch": 24, "overhang": 3.5, "lo": .4, "hi": 1.05, "upturn": .45, "flare": .3}; A("lower storey", {"type": "tiered", "storeys": [{"w": w, "l": w, "h": 7.4}], "wall": {"t": .35}, "windows": {"every": 2.97, "width": 1.7, "end": 1.0, "sill": 1.3, "springing": 3.6, "head": FLAT}, "roof": RF, "top": {**RF, "form": "hip"}, "floors": False, "brackets": {"s": .95, "every": 2.47}, "door": [{"side": s, "width": 2.3, "height": 3.9} for s in "nsew"], "at": [at(0, 1.5, 0)]}, about="THE LOWER STOREY, 15 m square in five bays; within, twelve pillars in a ring round the Buddha of light")
    yb = 1.5 + 7.4 + .6; A("turtle belly", Mesh().lathe([(6.6, yb - .9), (6.6, yb + .4), (6.5, yb + 1.3), (6.0, yb + 2.1), (5.3, yb + 2.7), (4.7, yb + 2.95), (4.5, yb + 3.0)], 48).part(), about="THE TURTLE'S BELLY, the white mound of plaster that is what is left of the Indian stupa"); yr = yb + 2.96
    A("gallery", Mesh().lathe([(4.2, yr), (5.6, yr), (5.6, yr + .25), (4.2, yr + .25)], 24).part()); p = [(5.45 * math.sin(a), 5.45 * math.cos(a)) for a in [2 * PI * i / 24 for i in range(24)]]; A("gallery rail", rails([[*p[i][:1], yr + h, p[i][1], p[(i + 1) % 24][0], yr + h, p[(i + 1) % 24][1]] for i in range(24) for h in (.55, .95)] + [[x, yr + .2, z, x, yr + 1.05, z] for x, z in p], .05)); h2 = 5.6
    A("round storey", {"type": "ring", "count": 12, "rOuter": 4.35, "rInner": 4.05, "height": h2, "y": yr + .2, "solid": True, "place": [at(0, 0, 0)]}, about="THE ROUND STOREY on twelve posts"); A("round posts", {"type": "column", "radius": .24, "height": h2, "sides": 12, "at": [at(4.4 * math.sin(a), yr + .2, 4.4 * math.cos(a)) for a in [2 * PI * i / 12 for i in range(12)]]}); A("round ties", {"type": "ring", "count": 48, "rOuter": 4.5, "rInner": 4.3, "height": .28, "y": yr + 1.6, "solid": True, "place": [at(0, 0, 0)]}); A("round head", {"type": "ring", "count": 48, "rOuter": 4.55, "rInner": 4.3, "height": .32, "y": yr + 3.3, "solid": True, "place": [at(0, 0, 0)]})
    yt = yr + .2 + h2 - .02; B = Mesh(); N = 16
    for i in range(N):                                                               # four arms of brackets from the round out to the square eave
        a = 2 * PI * i / N; sq = 1 / max(abs(math.sin(a)), abs(math.cos(a)))
        for j in range(4):
            r0, r1, y = 4.2, 4.8 + .48 * j * (.7 + .3 * sq), yt - 1.15 + .42 * j; c, s = math.sin(a), math.cos(a); q = lambda r, u, y_: (r * c + u * s, y_, r * s - u * c); B.rings([[q(r0, -.13, y), q(r0, .13, y), q(r0, .13, y + .26), q(r0, -.13, y + .26)], [q(r1, -.13, y), q(r1, .13, y), q(r1, .13, y + .26), q(r1, -.13, y + .26)]]); m = [q(r1 - .2, u, y + v) for u, v in ((-.5, .24), (.5, .24), (.5, .42), (-.5, .42))]; n_ = [q(r1 + .02, u, y + v) for u, v in ((-.5, .24), (.5, .24), (.5, .42), (-.5, .42))]; B.rings([m, n_])
    A("brackets", B.part(), about="four steps of bracket arms, fanned from the round to the square"); A("upper beams", {"type": "enclosure", "plan": {"rect": [11.6, 11.6]}, "thickness": .4, "height": .4, "openings": [], "at": [at(0, yt - .02, 0)]}); A("upper ceiling", box(11.4, 11.4, .2, [at(0, yt - .01, 0)]))
    A("upper roof", {"type": "roof", "form": "hip", "width": 12.4, "length": 12.4, "pitch": 42, "overhang": 3.1, "lo": .45, "hi": 1.2, "upturn": .5, "flare": .3, "at": [at(0, yt + .95, 0)]}, about="the upper roof, square again"); yp = yt + .8 + 6.2 * math.tan(math.radians(42)); sorin(A, "spire", 0, 0, yp - .5, 41.5 - yp, 1.05, 9)
    A("dais", {"type": "prism", "plan": {"sides": 8, "radius": 3.0}, "height": .9, "flatRoof": True, "at": [at(0, 1.5, 0)]}); A("Dainichi", {"type": "component", "use": "components/seated-buddha", "params": {}, "at": [at(0, 2.4, 0)]}, about="Dainichi, the Buddha who is the universe"); A("inner pillars", {"type": "column", "radius": .3, "height": 7.2, "sides": 14, "at": [at(4.9 * math.sin(a), 1.5, 4.9 * math.cos(a)) for a in [2 * PI * (i + .5) / 12 for i in range(12)]]}, about="the twelve pillars in a ring")
    negoro_precinct(S, w)
    S.write("THE GREAT PAGODA (daito) of Negoro-ji, Wakayama, Japan (begun about 1480, done 1547): the largest and only old one of its kind, the full plan of the 'many-treasured' pagoda of the esoteric schools -- a round storey on a square one, earth and heaven. Hideyoshi burnt the temple of warrior monks about it in 1585; bullet holes of that day are in its door. +z the south. "
            "MEASURED (Wikipedia): 40 m high, 15 m wide. ESTIMATED: storeys, roofs, brackets." + SRC,
            [{"parts": ["spire"], "pattern": "materials/hammered", "palette": "bronze"}, GOLD("Dainichi"), {"parts": ["turtle belly", "round storey"], "pattern": "stone/plaster", "palette": "plaster-white"}, {"parts": ["lower storey", "upper roof"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "kawara"}, {"parts": ["lower storey"], "surface": "wall", "pattern": "timber/shinkabe", "palette": ["#efeadd", "#6b5138", "#e5dfce", "#5a432d"]}, {"parts": ["platform", "stair 1", "stair 2", "stair 3", "stair 4", "dais"], "pattern": "stone/ashlar", "palette": "granite"}, {"pattern": "timber/planks", "palette": ["#6b5138", "#5a432d", "#7c6044", "#4b3724"]}], {"color": "#6b5138", "accent": "#4b3724", "pat": "wood"},
            era="1547-today", region="Japan (Iwade, Wakayama)", facts={"height": {"value": 40, "src": "Wikipedia"}, "width": {"value": 15, "src": "Wikipedia"}})


def negoro_precinct(S, w):
    """the temple's ground: raked gravel and moss, the great hall of transmission beside the pagoda, lanterns, cherries, maples and old cedars, the pond; the four Buddhas about Dainichi, the doors"""
    wood, tile, moss, gran = ("timber/planks", ["#6b5138", "#5a432d", "#7c6044", "#4b3724"]), ("roofs/tube tiles", "kawara"), ("materials/grass", ["#5f7a3c", "#526c33", "#6f8a4a", "#445c2a"]), ("stone/ashlar", "granite"); x0, hx, hz = -14, -38, -2; S.put("ground", box(96, 78, .3, [at(x0, -.3, 3)], walked=True), ("stone/sand", "gravel"), "the gravel, raked every morning")
    S.sheet("paved ways", [(-2, 13.5, 2, 42), (hx - 2, 17, hx + 2, 24), (hx - 2, 24, -2.1, 28), (-24, -2, -14, 2)], ("floors/flagstones", "granite"), .07); S.sheet("moss", [(-22, 30, -4, 40), (4, 14, 32, 40), (-60, 30, -42, 40), (-60, -34, 32, -24), (22, -22, 32, 12)], moss, .09, about="moss under the trees")
    L, D, h = 22.0, 20.0, 1.2; S.put("hall platform", Mesh().box(hx, hz, L + 5, D + 5, 0, h).part(walked=True), gran, "DAIDENPO-DO, the hall of the great transmission (rebuilt 1826), beside the pagoda"); stair(S.D.add, "hall stair", hx, hz, (0, 1), D / 2 + 2.5, 6.0, h); RF = {"pitch": 31, "overhang": 3.2, "lo": .4, "hi": 1.1, "upturn": .45, "flare": .3}
    S.D.add("great hall", {"type": "tiered", "storeys": [{"w": L, "l": D, "h": 6.4}], "wall": {"t": .35}, "windows": {"every": 3.1, "width": 1.9, "end": 1.0, "sill": 1.1, "springing": 3.2, "head": FLAT}, "roof": RF, "top": {**RF, "form": "hip"}, "floors": False, "brackets": {"s": .9, "every": 2.4}, "door": [{"side": "s", "width": 3.0, "height": 3.8}, {"side": "n", "width": 2.2, "height": 3.6}], "at": [at(hx, h, hz)]}); S.rules += [{"parts": ["great hall"], "surface": "roof", "pattern": tile[0], "palette": tile[1]}, {"parts": ["great hall"], "surface": "wall", "pattern": "timber/shinkabe", "palette": ["#efeadd", "#6b5138", "#e5dfce", "#5a432d"]}, {"parts": ["hall stair"], "pattern": gran[0], "palette": gran[1]}]
    S.put("hall altar", Mesh().box(hx, hz - 3, 10, 4, h - .01, h + .9).part(), wood); B = lambda pts, s: {"type": "component", "use": "components/seated-buddha", "params": {"S": s}, "at": pts}; S.D.add("hall Buddhas", B([at(hx + u, h + .88, hz - 3) for u in (-3.3, 0, 3.3)], .9), about="Dainichi between two guardians of the law, carved 1387-1405"); S.D.add("four Buddhas", B([at(2.05 * math.sin(a), 2.38, 2.05 * math.cos(a), a) for a in (PI / 4, 3 * PI / 4, -3 * PI / 4, -PI / 4)], .45), about="the Buddhas of the four quarters about him"); S.rules.append({"parts": ["hall Buddhas", "four Buddhas"], "pattern": "roofs/gold leaf"})
    lamp = Mesh().lathe([(.62, 0), (.62, .2), (.4, .32), (.2, .42), (.17, 1.3), (.3, 1.42), (.46, 1.55), (.46, 1.68)], 6).lathe([(.28, 1.67), (.28, 2.1)], 6).lathe([(.66, 2.08), (.62, 2.2), (.22, 2.5), (.1, 2.52), (.15, 2.68), (.02, 2.86)], 6); S.put("stone lanterns", lamp.part(at=[at(x, 0, z) for x, z in ((-3.4, 17), (3.4, 17), (-3.4, 27.5 + 2), (3.4, 29.5), (hx - 3.6, 15.5), (hx + 3.6, 15.5), (hx - 3.6, 22), (hx + 3.6, 22))]), ("stone/granite", "granite"), "stone lanterns")
    S.put("incense burner", Mesh().lathe([(.75, 0), (.75, .5), (.3, .55), (.3, .8), (.65, 1.0), (.75, 1.35), (.68, 1.35), (.55, 1.1), (.02, 1.05)], 20, 0, 19.5).part(), ("materials/hammered", "bronze")); P = [(x + 17, z + 29) for x, z in ((-7, -2), (-3, -5), (2, -4), (6, -6), (9, -1), (6, 4), (1, 3), (-4, 6), (-8, 3))]; S.sheet("pond bed", P, ("stone/sand", "gravel"), .03, .08, walked=False); S.D.add("pond", flow([(0, .2, 0)], kind="pool", pts=[r4(v) for p in P for v in p]), about="the pond below the pagoda"); n = len(P); S.put("pond stones", rocks([(P[i][0] * (1 - t) + P[(i + 1) % n][0] * t, .02, P[i][1] * (1 - t) + P[(i + 1) % n][1] * t, .5 + .16 * ((i * 3 + k) % 4)) for i in range(n) for k, t in enumerate((0, .25, .5, .75))], 4).part(), ("stone/granite", "basalt"), "the stones on its edge")
    S.grow("cherries", "cherry", [(-20, 33), (-12, 36), (28, 18), (27, 6), (-48, 35), (8, 38.5), (-56, 34)], 7, "seven thousand cherry trees stand in the temple's woods"); S.grow("maples", "maple", [(6, 17), (30, 36), (-7, 32.5), (26, -8)], 6, "maples, red in November"); S.grow("cedars", "cryptomeria", [(-54, -29), (-44, -31), (-32, -28), (-20, -30), (-8, -28), (6, -31), (18, -28), (28, -30), (29, -16)], 16, "old cedars behind"); S.grow("azaleas", "rhododendron", [(8, 24), (10, 36.5), (22, 36), (27, 26), (-18, 38), (20, 20)], 1.3, kind="bush"); [S.tiered_leaves("chinese-hall", nm) for nm in ("lower storey", "great hall")]


def tengwang():
    S = Grounds("tengwang-pavilion", "Pavilion of Prince Teng"); A = S.D.add; h1, h2 = 6.0, 6.0; A("lower terrace", box(96, 46, h1, [at(0, 0, 1)], walked=True), about="THE TERRACE in two steps, 12 m, like a city's wall"); A("upper terrace", box(66, 28, h2, [at(0, h1, -4)], walked=True)); [stair(A, f"stair {i + 1}", x, 0, (0, 1), 24, 7.0, h1, run=.31) for i, x in enumerate((-20, 20))]; stair(A, "upper stair", 0, -4, (0, 1), 14, 9.0, h2, y0=h1, run=.3, rise=.182)
    y = h1 + h2; W = {"every": 2.4, "width": 1.7, "end": .9, "sill": .8, "springing": 2.9, "head": FLAT}; RF = {"pitch": 30, "overhang": 2.5, "lo": .35, "hi": 1.1, "upturn": .6, "flare": .4}; A("pavilion", {"type": "tiered", "storeys": [{"w": 34, "l": 20, "h": 9.0}, {"w": 30, "l": 16.5, "h": 8.6}, {"w": 26, "l": 13, "h": 8.2}], "wall": {"t": .45}, "windows": W, "roof": RF, "top": {"pitch": 36, "hipH": 1.6, "overhang": 2.5}, "brackets": {"s": .95, "every": 1.9}, "door": [{"side": "s", "width": 3.6, "height": 4.0}, {"side": "n", "width": 3.0, "height": 3.6}, {"side": "e", "width": 2.4, "height": 3.4}, {"side": "w", "width": 2.4, "height": 3.4}], "at": [at(0, y, -5)]}, about="THE PAVILION: three storeys outside, seven within, in the fashion of the Song")
    A("porch", {"type": "roof", "form": "gable", "width": 11, "length": 7, "pitch": 34, "overhang": 1.0, "lo": .4, "hi": 1.1, "upturn": .6, "flare": .3, "at": [at(0, y + 6.3, 5.9)]}, about="the porch before the door"); A("porch posts", {"type": "column", "radius": .36, "height": 6.32, "sides": 14, "at": [at(s * u, y, 8.7) for s in (-1, 1) for u in (1.9, 5.0)]}); A("porch beam", box(11.2, .5, .7, [at(0, y + 5.65, 8.7)]))
    for s, nm in ((-1, "south pavilion"), (1, "north pavilion")):
        x = s * 40.5; A(nm, {"type": "tiered", "storeys": [{"w": 9, "l": 9, "h": 5.0}], "wall": {"t": .3}, "windows": False, "roof": {**RF, "overhang": 1.8}, "top": {"form": "hip", "pitch": 38, "overhang": 1.8}, "floors": False, "brackets": {"s": .6, "every": 1.6}, "door": [{"side": q, "width": 4.4, "height": 2.95} for q in "nsew"], "at": [at(x, h1, -2)]}, about="the two lesser pavilions, 'laying the river by' and 'drawing the green near'")
    e = 47.8; rl = [((-e, 23.8), (-23.7, 23.8)), ((-16.3, 23.8), (16.3, 23.8)), ((23.7, 23.8), (e, 23.8)), ((e, 23.8), (e, -21.8)), ((e, -21.8), (-e, -21.8)), ((-e, -21.8), (-e, 23.8))]; r2 = [((-32.8, 9.8), (-4.7, 9.8)), ((4.7, 9.8), (32.8, 9.8)), ((32.8, 9.8), (32.8, -17.8)), ((32.8, -17.8), (-32.8, -17.8)), ((-32.8, -17.8), (-32.8, 9.8))]
    for k, (L, yy) in enumerate(((rl, h1), (r2, y))): M = Mesh(); [M.rings([[(p[0] + nx * .12, yy + v, p[1] + nz * .12), (p[0] - nx * .12, yy + v, p[1] - nz * .12), (q[0] - nx * .12, yy + v, q[1] - nz * .12), (q[0] + nx * .12, yy + v, q[1] + nz * .12)] for v in (-.02, 1.05)]) for p, q in L for d in [math.dist(p, q)] for nx, nz in [((q[1] - p[1]) / d, -(q[0] - p[0]) / d)]]; A(f"rail {k + 1}", M.part(), about="white stone rails" if k == 0 else None)
    tengwang_garden(S, h1, y)
    RED = {"color": "#8f2a1e", "accent": "#7a2118", "pat": "plaster"}; roofs = ["pavilion", "south pavilion", "north pavilion"]
    S.write("THE PAVILION OF PRINCE TENG, Nanchang, China: first built in 653 by a brother of the emperor Taizong for his parties over the Gan River, famous by the young Wang Bo's preface written at one of them -- 'the setting clouds fly with the lone duck; the autumn water is one colour with the long sky'. Burnt and built again twenty-eight times; this is the twenty-ninth, of 1989, after Liang Sicheng's drawings of a Song painting. +z the east, the town. "
            "MEASURED (guides): 57.5 m high, the terrace 12 m. ESTIMATED: all lengths and storeys. NOT BUILT: the upper floors' rooms." + SRC,
            [{"parts": roofs + ["porch"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "glazed-green"}, {"parts": ["pavilion/brackets", "south pavilion/brackets", "north pavilion/brackets", "porch beam"], "pattern": "painted/caihua", "palette": "caihua"}, {"parts": ["kind:glass"], "pattern": "painted/lattice", "palette": ["#e3cf9c", "#6b1c12", "#c9b27a", "#4f140c"]}, {"parts": roofs + ["porch posts", "porch"], **RED}, {"parts": ["rail 1", "rail 2"], "surface": "wall", "pattern": "panels/balustrade", "palette": "carrara"}, {"parts": ["rail 1", "rail 2"], "pattern": "stone/marble", "palette": "carrara"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"pattern": "stone/ashlar", "palette": ["#b8b2a6", "#aaa498", "#c6c1b6", "#938d82"]}], {"color": "#b8b2a6", "accent": "#938d82", "pat": "ashlar"},
            era="653; 1989-today", region="China (Nanchang)", facts={"height": {"value": 57.5, "src": "guides"}})


def walk(S, nm, x, z0, z1, y, w=3.2, h=3.1, about=None):
    """a covered walk along z: posts, a bench rail between them, a painted beam, its tiled roof"""
    n = round((z1 - z0) / 2.8); zz = [z0 + .3 + (z1 - z0 - .6) * i / n for i in range(n + 1)]; M = Mesh(); [M.lathe([(.16, y - .02), (.16, y + h)], 10, x + s * (w / 2 - .2), z) for s in (-1, 1) for z in zz]; S.put(nm + " posts", M.part(), "#8f2a1e", about)
    S.put(nm + " beams", Mesh().box(x - w / 2 + .2, (z0 + z1) / 2, .2, z1 - z0, y + h - .36, y + h + .02).box(x + w / 2 - .2, (z0 + z1) / 2, .2, z1 - z0, y + h - .36, y + h + .02).part(), ("painted/caihua", "caihua")); S.put(nm + " roof", {"type": "roof", "form": "gable", "width": w, "length": r4(z1 - z0), "pitch": 32, "overhang": .8, "lo": .2, "hi": .6, "upturn": .2, "flare": .1, "at": [at(x, y + h, (z0 + z1) / 2)]}, ("roofs/tube tiles", "glazed-green")); S.put(nm + " rail", rails([[x + s * (w / 2 - .2), y + e, a, x + s * (w / 2 - .2), y + e, b] for s in (-1, 1) for a, b in zip(zz, zz[1:]) for e in (.45, .8) if not (s == (1 if x < 0 else -1) and abs((a + b) / 2 - (z0 + z1) / 2) < 1.5)], .05), "#8f2a1e")


def dress(S, y, cz, storeys):
    """a timber pavilion's storeys from near by: red posts along every wall, a painted beam over them, lattice panels above the windows, the name on its board"""
    P, B, L = Mesh(), Mesh(), Mesh()
    for w, l, h in storeys:
        for a, b, turned in ((w, l, 0), (l, w, 1)):
            n = round(a / 3.8)
            for s in (-1, 1):
                put = lambda M, u, d, du, dd, y0, y1: M.box(*((u, cz + s * (b / 2 + d)) if not turned else (s * (b / 2 + d), cz + u)), *((du, dd) if not turned else (dd, du)), y0, y1)
                for i in range(n + 1): put(P, -a / 2 + a * i / n, .1, .5, .34, y, y + h - 2.2)
                put(B, 0, .12, a + .5, .3, y + h - 2.9, y + h - 2.15)
                for i in range(n): put(L, -a / 2 + a * (i + .5) / n, .03, a / n - .7, .1, y + 3.9, y + h - 3.0)
        y += h
    S.put("posts", P.part(), "#8f2a1e"); S.put("painted beams", B.part(), ("painted/caihua", "caihua")); S.put("lattices", L.part(), ("painted/lattice", ["#e3cf9c", "#6b1c12", "#c9b27a", "#4f140c"]), "lattices over the windows")
    w, l, h = storeys[-1]; S.put("name board frame", Mesh().box(0, cz + l / 2 + .36, 5.0, .2, y - h + 3.4, y - h + 5.4).part(), ("roofs/gold leaf", "gold")); S.put("name board", Mesh().box(0, cz + l / 2 + .42, 4.6, .24, y - h + 3.6, y - h + 5.2).part(), "#1f3a5a", "the board with its name, in Su Dongpo's hand")


def tengwang_garden(S, h1, y):
    """the covered walks on the terrace, the hall's own things, the two lotus ponds at its foot and the garden"""
    for s, nm in ((-1, "south"), (1, "north")): walk(S, nm + " walk front", s * 42, 3.4, 20, h1, about="THE COVERED WALKS from the lesser pavilions along the terrace" if s < 0 else None); walk(S, nm + " walk back", s * 42, -20, -7.2, h1); S.tiered_leaves("chinese-gate", nm + " pavilion")
    S.tiered_leaves("chinese-hall", "pavilion"); S.put("balcony rail", rails([[-1.9, 21 + e, 2.72, 1.9, 21 + e, 2.72] for e in (.3, .65, 1.0)] + [[x, 21, 2.72, x, 22.0, 2.72] for x in (-1.9, -.95, 0, .95, 1.9)], .05), "#8f2a1e"); dress(S, y, -5, ((34, 20, 9.0), (30, 16.5, 8.6), (26, 13, 8.2))); S.put("hall columns", Mesh().lathe([(.5, 0), (.5, .25), (.38, .3), (.38, 7.0)], 16).part(at=[at(x, y, z) for x in (-11, -5.5, 5.5, 11) for z in (-9.5, -.5)]), "#8f2a1e", "the hall's pillars"); S.put("Wang Bo's wall", Mesh().box(0, -10.5, 9.4, .5, y, y + 4.6).box(0, -10.5, 10.0, .9, y - .01, y + .7).part(), ("stone/marble", "carrara")); from precinct import crowd; S.put("Wang Bo's voyage", crowd(8.6, 2.2, 13, 4, riders=(-2.6, 3.0)).part(at=[at(0, y + 1.3, -10.25)]), ("stone/marble", "carrara"), "a relief in white marble: the winds bring Wang Bo to the feast")
    S.put("ground", box(140, 104, .3, [at(0, -.3, 6)], walked=True), LAWN); S.sheet("square", [(-46, 32, 46, 58), (-24.5, 24.1, -15.5, 32), (15.5, 24.1, 24.5, 32)], ("floors/flagstones", "granite"), .05, about="the square before it")
    for s in (-1, 1): S.pool(f"lotus pond {(s + 3) // 2}", s * 58, 0, 14, 40, rim=.5, h=.5, look=("stone/ashlar fine", "granite"), about="the two lotus ponds at the terrace's ends" if s < 0 else None); S.put(f"lotus {(s + 3) // 2}", Mesh().lathe([(.03, .03), (.03, .36), (.55, .36), (.62, .44), (.02, .42)], 9).part(at=[at(s * 58 + 5.6 * math.sin(k * 2.4) * (k / 34) ** .5, 0, 17 * math.cos(k * 2.4) * (k / 34) ** .5, k) for k in range(34)]), ("materials/grass", ["#4f7a45", "#3f6a3a", "#628c52", "#2f5230"]))
    S.parterre("east garden 1", -45, 36, -12, 54); S.parterre("east garden 2", 12, 36, 45, 54); lions(S, [(s * 9, 0, 34) for s in (-1, 1)]); censer(S, [(0, .05, 44)]); steles(S, [(s * 9, 0, 50, 0) for s in (-1, 1)]); S.grow("camphor trees", "laurel", [(s * x, z) for s in (-1, 1) for x, z in ((60, 30), (60, 48), (34, 45), (22, 45), (60, -32), (40, -36), (20, -36), (0, -36))], 10, "camphor trees, the city's"); S.things("lanterns", "modern/street/heritage-lamp", [(s * x, 0, 33.2, 0) for s in (-1, 1) for x in (13, 27, 44)])


ALL = {"small-wild-goose": small_goose, "dali-pagodas": dali, "liaodi-pagoda": liaodi, "white-horse-temple": white_horse, "negoro-daito": negoro, "tengwang-pavilion": tengwang}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
