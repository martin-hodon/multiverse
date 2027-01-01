# THE TAJ MAHAL (Agra, 1632-53) from components: the tomb is walls round a chamfered plan whose openings are its
# iwans (the reveal of a 5m wall IS the recess), an `iwan` component closing each at the back; on its roof a drum,
# the onion and four `chhatri`s; on the plinth's corners four `minaret`s.
import os, json, math
from kit import parts_build, write_json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
W, C, T, H = 56.9, 9.5, 5.0, 29.0          # the tomb: width, chamfer, wall (= iwan depth), height to the roof
PL, PH = 95.0, 6.7                          # the plinth
MAIN = [9.0, 19.9, 9.0]                     # a main face: flank, the great iwan's bay, flank
big = {"w": 10.4, "s": 19.0}                # the great iwan
small = {"w": 4.6, "s": 9.0}                # the flanks' iwans, two storeys
cham = {"w": 6.0, "s": 9.0}                 # the chamfers' iwans, two storeys
TIER = H / 2
SPREAD = 0.3
parts, build, add = parts_build()
iw = lambda o, sill: {"at": 0, "width": o["w"], "sill": sill, "springing": sill + o["s"], "head": {"profile": "pointed", "spread": SPREAD}}
two = lambda o: [{"h": TIER, "openings": [iw(o, 0)]}, {"openings": [iw(o, 1.2)]}]
add("plinth", {"type": "prism", "plan": {"rect": [PL, PL]}, "height": PH, "at": [[0, 0, 0, 0]], "_about": "the marble plinth, 95m square"})
add("tomb", {"type": "enclosure", "glass": False, "plan": {"rect": [W, W], "chamfer": C, "split": {"main": MAIN}}, "thickness": T, "height": H,
             "faces": {"main:1": [iw(big, 0)], "main:0": two(small), "main:2": two(small), "chamfer": two(cham)},
             "at": [[0, PH, 0, 0]],
             "_about": "the tomb's walls on its chamfered square, 5m thick: every iwan is an opening, its reveal the recess, its pointed head the recess's vault"})
# the iwans' backs, each at the inner end of its opening, facing out
faces = []                                  # (centre of the outer face, outward normal, length) for the eight faces
a, c = W / 2, C
for k in range(4):
    ang = k * math.pi / 2
    n = (math.sin(ang), math.cos(ang))      # a main face's outward normal
    faces.append(("main", (n[0] * a, n[1] * a), n))
    ang2 = ang + math.pi / 4
    n2 = (math.sin(ang2), math.cos(ang2)); dist = (a - c / 2) * math.sqrt(2) / math.sqrt(2) * math.sqrt(2) / math.sqrt(2)
    # the chamfer's middle: halfway between (a - c, a) and (a, a - c), rotated with the face
    mx, mz = (a - c / 2), (a - c / 2)
    cx, cz = mx * math.cos(-ang) - 0 * 0, 0
    faces.append(("chamfer", None, n2))
backs = {}
def place(key, o, y, pos, n):
    yaw = math.atan2(n[0], n[1])
    backs.setdefault(key, {"o": o, "at": []})["at"].append([round(pos[0], 4), round(y, 4), round(pos[1], 4), round(yaw, 6)])
for k in range(4):
    ang = k * math.pi / 2
    n = (math.sin(ang), math.cos(ang)); tdir = (math.cos(ang), -math.sin(ang))
    centre = (n[0] * (a - T), n[1] * (a - T))                   # the inner face's middle
    place("great", big, PH, centre, n)
    off = MAIN[1] / 2 + MAIN[0] / 2
    for s in (-1, 1):
        p = (centre[0] + tdir[0] * s * off, centre[1] + tdir[1] * s * off)
        place("flank", small, PH, p, n); place("flank upper", small, PH + TIER + 1.2, p, n)
    ang2 = ang + math.pi / 4
    n2 = (math.sin(ang2), math.cos(ang2))
    # the chamfer's middle on the outer face is (a - c/2) along both axes of this quadrant; inner: T in along n2
    q = [(a - c / 2) * v for v in (n[0] + tdir[0] * -1, n[1] + tdir[1] * -1)]
    mid = ((a - c / 2) * (n[0] + n2[0] * 0) , 0)
    om = ((a - c / 2) * (math.sin(ang) + math.cos(ang)), (a - c / 2) * (math.cos(ang) - math.sin(ang)))
    im = (om[0] - n2[0] * T, om[1] - n2[1] * T)
    place("chamfer", cham, PH, im, n2); place("chamfer upper", cham, PH + TIER + 1.2, im, n2)
for key, b in backs.items():
    o = b["o"]
    add(f"iwan backs ({key})", {"type": "component", "use": "components/iwan", "params": {"w": o["w"], "s": o["s"], "spread": SPREAD, "t": 0.5, "door": 2.4},
                                 "at": b["at"], **({"build": ["back", "back door", "hood"]} if key == "great" else {}),
                                 **({"_about": "the great iwans' backs have the doors into the tomb chamber"} if key == "great" else {})})
add("plinth stair", {"type": "flight", "width": 4.0, "run": 0.3, "rise": 0.18, "top": PH, "landing": 0, "at": [[2.0, 0, PL / 2 + 37 * 0.3, 1.5707963]],
                     "_about": "the flight up the plinth's front, onto the terrace the tomb stands on"})
add("roof", {"flatRoof": True, "type": "prism", "plan": {"rect": [W - 2 * T + 0.2, W - 2 * T + 0.2], "chamfer": C - T * 0.4}, "height": 1.5, "at": [[0, PH + H - 1.5, 0, 0]],
             "_about": "the roof over the chambers"})
add("parapet", {"type": "enclosure", "plan": {"rect": [W, W], "chamfer": C}, "thickness": 0.7, "height": 1.6, "openings": [], "at": [[0, PH + H, 0, 0]]})
# the chamber: the tomb's space, on the walls' INNER face (every opening of them is an iwan's recess, out in the air to
# its back), less the half round of each iwan's back standing into it, up to the roof
L = a - c - T * math.sqrt(2) + T                    # half a main face's inner length
def notched(p0, u, m, half, iwans):
    """a face of the inner octagon from its middle p0 along u (half each way), notched inward (m) by the iwans' backs
    (along, radius), each on its back's middle"""
    pt = lambda al, d: [round(p0[0] + u[0] * al + m[0] * d, 4), round(p0[1] + u[1] * al + m[1] * d, 4)]
    out = [pt(-half, 0)]
    for c0, r in sorted(iwans):
        out += [pt(max(-half, min(half, c0 - r * math.cos(math.pi * i / 8))), r * math.sin(math.pi * i / 8)) for i in range(9)]
    return out
chamber = []
for k in range(4):
    ang = k * math.pi / 2
    n = (math.sin(ang), math.cos(ang)); tdir = (math.cos(ang), -math.sin(ang))
    off = MAIN[1] / 2 + MAIN[0] / 2
    chamber += notched((n[0] * (a - T), n[1] * (a - T)), tdir, (-n[0], -n[1]), L,
                       [(0, big["w"] / 2 + 0.25), (-off, small["w"] / 2 + 0.25), (off, small["w"] / 2 + 0.25)])
    n2 = (math.sin(ang + math.pi / 4), math.cos(ang + math.pi / 4))
    om = ((a - c / 2) * (math.sin(ang) + math.cos(ang)), (a - c / 2) * (math.cos(ang) - math.sin(ang)))
    u2 = (n2[1], -n2[0])
    chamber += notched((om[0] - n2[0] * T, om[1] - n2[1] * T), u2, (-n2[0], -n2[1]), (a - T - L) / math.sqrt(2),
                       [(0, cham["w"] / 2 + 0.25)])
parts["chamber"] = {"type": "interior", "plan": {"points": chamber}, "height": H - 1.5, "at": [[0, PH, 0, 0]],
                    "_about": "the tomb chamber, up to the roof: on the walls' inner face, where the iwans' recesses end, and round the backs that close them"}
add("pishtaq crowns", {"type": "box", "width": MAIN[1], "length": 1.6, "height": 4.2,
                       "spiral": {"count": 4, "radius": a - 0.8, "turn": 0, "y": PH + H},
                       "_about": "each great iwan's frame, the pishtaq, rising above the parapet"})
add("drum", {"type": "ring", "count": 32, "rOuter": 9.3, "rInner": 8.6, "height": 10, "y": PH + H, "solid": True, "place": [[0, 0, 0, 0]]})
DB, DN = 1.2, .32                           # the bulb: nearly a ball, swelling well past the drum, drawn up only at the very tip (not the long neck of an onion)
DTIP = 9.3 * (math.sqrt(DB * DB - 1) + math.sqrt(DB * DB + 2 * DB * DN))
add("dome", {"type": "dome", "radius": 9.3, "thickness": 0, "head": {"profile": "onion", "bulge": DB, "neck": DN}, "at": [[0, PH + H + 10, 0, 0]],
             "_about": "the great bulb, swelling past the drum, its tip short"})
add("finial", {"type": "column", "radius": 0.28, "height": 5.0, "sides": 8, "taper": 0.45, "at": [[0, round(PH + H + 10 + DTIP - .2, 3), 0, 0]], "_about": "the gilt finial, to 73m"})
# the frame of black calligraphy round each great iwan, and the slender guldastas that rise from the pishtaqs' and the chamfers' corners
FW, FH, FB = 8.4, 27.6, .85
fr = []
for k, (nx, nz) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
    for u, y, ww, hh in ((-FW, 0, FB, FH), (FW, 0, FB, FH), (0, FH - FB, 2 * FW + FB, FB)):
        fr.append(([round(nx * (W / 2 + .03) + nz * u, 3), PH + y, round(nz * (W / 2 + .03) + nx * u, 3), 0], (ww, .06, hh) if nz else (.06, ww, hh)))
for j, (a_, b_, c_) in enumerate(sorted({sz for _, sz in fr})):
    add(f"iwan frame {j + 1}", {"type": "box", "width": a_, "length": b_, "height": c_, "at": [p_ for p_, sz in fr if sz == (a_, b_, c_)], **({"_about": "the calligraphic frame"} if j == 0 else {})})
pc = W / 2 - .2
gu = [[sx * pc, sz * round(pc - C, 2)] for sx in (-1, 1) for sz in (-1, 1)] + [[sx * round(pc - C, 2), sz * pc] for sx in (-1, 1) for sz in (-1, 1)]
gu += [[sx * 9.95, sz * pc] for sx in (-1, 1) for sz in (-1, 1)] + [[sx * pc, sz * 9.95] for sx in (-1, 1) for sz in (-1, 1)]
add("guldastas", {"type": "pinnacle", "w": .75, "sides": 8, "h": 2.6, "s": 2.6, "at": [[x, PH + H + .2, z, 0] for x, z in gu], "_about": "the slender shafts with little cupolas"})
add("chhatris", {"type": "component", "use": "components/chhatri", "params": {"r": 3.2, "floor": 0},
                 "at": [[s * 16.5, PH + H, t * 16.5, 0] for s, t in ((1, 1), (1, -1), (-1, -1), (-1, 1))],
                 "_about": "the four chhatris round the dome, over the corner chambers"})
add("minarets", {"type": "component", "use": "components/minaret", "params": {"h": 33, "r": 2.6, "balconies": 3},
                 "at": [[s * (PL / 2 - 4), PH, t * (PL / 2 - 4), 0] for s, t in ((1, 1), (1, -1), (-1, -1), (-1, 1))],
                 "_about": "the four minarets on the plinth's corners, three balconies each and a chhatri on top"})
# ---- INSIDE (2026-12-26): it was one empty hall 47 m across. Now its plan: the OCTAGON of the cenotaphs in the middle, 17.7 m
# across, arches in two storeys and an inner dome of its own; round it four halls on the axes and four rooms in the corners,
# parted by walls from the octagon's corners, a doorway in each. Measures: the octagon's from the survey, the rest ESTIMATED
from church import M
from kit import wall_at
from paintkit import add_patterns, R, veins
HI, T8 = H - 1.5, math.cos(math.pi / 8)          # the height under the roof; an octagon's apothem over its corner radius
OI, OO = round(8.85 / T8, 3), round(10.65 / T8, 3)
arch = lambda w, s: {"width": w, "sill": 0, "springing": s, "head": {"profile": "pointed", "spread": SPREAD}}
OY1, OY2 = 9.2, 16.6
add("octagon lower", {"type": "ring", "count": 8, "rOuter": OO, "rInner": OI, "height": OY1, "y": PH, "opening": arch(4.2, 4.8), "place": [[0, 0, 0, 0]], "_about": "the octagon round the cenotaphs: eight arches, onto the halls and the corner rooms"})
add("octagon band", {"type": "ring", "count": 8, "rOuter": OO, "rInner": OI - .18, "height": .55, "y": PH + OY1, "solid": True, "place": [[0, 0, 0, 0]], "_about": "the band of inscription between the storeys"})
add("octagon upper", {"type": "ring", "count": 8, "rOuter": OO, "rInner": OI, "height": round(OY2 - OY1 - .55, 3), "y": round(PH + OY1 + .55, 3), "opening": arch(3.4, 3.2), "place": [[0, 0, 0, 0]], "_about": "the upper storey's arches"})
add("octagon cornice", {"type": "ring", "count": 8, "rOuter": OO, "rInner": OI - .3, "height": .4, "y": PH + OY2, "solid": True, "place": [[0, 0, 0, 0]], "_about": "the cornice the inner dome springs from"})
add("inner dome", {"type": "dome", "radius": OI + .2, "thickness": .4, "head": {"profile": "semicircular"}, "at": [[0, PH + OY2 + .4, 0, 0]], "_about": "the inner dome, far under the great bulb"})
rad = [math.pi / 8 + k * math.pi / 4 for k in range(8)]; r0, r1 = OO - .35, (a - T) / T8 + .25
add("room walls", {"type": "wall", "width": round(r1 - r0, 3), "height": HI, "thickness": 1.0, "tiers": [{"openings": [{"at": 0, **arch(2.4, 3.0)}]}],
                   "at": [wall_at((r0 + r1) / 2 * math.sin(q), PH, (r0 + r1) / 2 * math.cos(q), q - math.pi / 2, 1.0) for q in rad], "_about": "the walls between the halls and the corner rooms, a doorway in each"})
# the screen of pierced marble round the cenotaphs, its gate to the south
SR = round(3.7 / T8, 3)
add("screen foot", {"type": "ring", "count": 8, "rOuter": SR + .06, "rInner": SR - .2, "height": .3, "y": PH, "at": list(range(1, 8)), "solid": True, "place": [[0, 0, 0, 0]], "_about": "the screen Shah Jahan had carved in place of one of gold (1643)"})
add("screen jali", {"type": "ring", "count": 8, "rOuter": SR - .03, "rInner": SR - .11, "height": 1.55, "y": PH + .3, "at": list(range(1, 8)), "solid": True, "place": [[0, 0, 0, 0]]})
add("screen rail", {"type": "ring", "count": 8, "rOuter": SR + .04, "rInner": SR - .18, "height": .2, "y": PH + 1.85, "at": list(range(1, 8)), "solid": True, "place": [[0, 0, 0, 0]]})
post = M(); post.box(-.13, .13, 0, 2.12, -.13, .13).lathe([(.15, 2.12), (.15, 2.18), (.08, 2.22), (.12, 2.32), (.02, 2.48)], 8)
add("screen posts", post.part(at=[[round((SR - .07) * math.sin(q), 3), PH, round((SR - .07) * math.cos(q), 3), round(q, 6)] for q in rad]))
def cenotaph(w, l, h):
    """steps, a die drawn in and out, the coffer with its ridge: its head to the north (-z)"""
    m = M(); y = 0
    for out, up in ((.55, .14), (.38, .14)): m.box(-w / 2 - out, w / 2 + out, y, y + up, -l / 2 - out, l / 2 + out); y += up
    rg = lambda k, y: [(-w / 2 * k, y, -l / 2 * k), (w / 2 * k, y, -l / 2 * k), (w / 2 * k, y, l / 2 * k), (-w / 2 * k, y, l / 2 * k)]
    return m.rings([rg(1.16, y), rg(1.16, y + .1), rg(.98, y + .2), rg(.98, y + h * .5), rg(1.14, y + h * .6), rg(1.14, y + h * .68), rg(.86, y + h * .74), rg(.84, y + h)])
add("cenotaph of Mumtaz Mahal", cenotaph(1.1, 2.2, 1.0).part(at=[[0, PH, -.2, 0]]), )
add("cenotaph of Shah Jahan", cenotaph(1.3, 2.5, 1.25).part(at=[[-2.1, PH, -.2, 0]]))
lamp = M(); lamp.lathe([(.05, 0), (.34, .2), (.46, .5), (.4, .8), (.2, 1.05), (.3, 1.15), (.06, 1.4)], 12)
lt = PH + 6.0; crown = PH + OY2 + .4 + OI + .2
add("lamp chain", {"type": "box", "width": .04, "length": .04, "height": round(crown - lt - 1.35 + .2, 3), "at": [[0, lt + 1.35, 0, 0]]})
add("lamp", lamp.part(at=[[0, lt, 0, 0]], _about="the bronze lamp over the cenotaphs, on its chain from the inner dome"))
MU = ["#f1ece2", "#d9d2c5", "#8f2f2a", "#4c7048", "#c8963e", "#33312e", "#6d4f7d", "#e4ddd0"]
def plant(x, y0, h, f1, f2):
    """a flowering plant inlaid: a stem, leaves by pairs, three blooms"""
    ln = lambda a, b: {"shape": "line", "from": a, "to": b, "stroke": 3, "line": .016}
    lf = lambda px, py, rot: {"shape": "lens", "r": .1, "w": .036, "fill": 3, "at": [px, py], "rot": rot}
    bl = lambda px, py, f: [{"shape": "petals", "n": 6, "r": .085, "inner": .012, "w": .034, "fill": f, "at": [px, py]}, {"shape": "circle", "r": .02, "fill": 4, "at": [px, py]}]
    return [ln([x, y0], [x, y0 + h]), ln([x, y0 + h * .35], [x - .2, y0 + h * .72]), ln([x, y0 + h * .35], [x + .2, y0 + h * .72]), *[lf(x + s * .09, y0 + h * k, 90 - s * 50) for s in (-1, 1) for k in (.12, .28, .55)],
            *bl(x, y0 + h, f1), *bl(x - .22, y0 + h * .76, f2), *bl(x + .22, y0 + h * .76, f2)]
fr = lambda w, h, x, y, t, f: {"shape": "frame", "w": w, "h": h, "t": t, "at": [x, y], "fill": f}
add_patterns("panels", {
    "taj dado": {"size": [1.1, 1.7], "palette": MU, "ground": 0, "res": 1024, "_about": "the Taj's dado: a flowering plant in each panel, a border of inlaid scroll round it",
                 "layers": [veins(0, 1, 1, .15), fr(1.1, 1.7, 0, 0, .1, 7), *[{"shape": "petals", "n": 4, "r": .03, "inner": .005, "w": .014, "fill": 2 if (i + j) % 2 else 6, "at": [x, y]} for i, x in enumerate((-.5, .5)) for j, y in enumerate([k * .17 - .765 for k in range(10)])],
                            *[{"shape": "petals", "n": 4, "r": .03, "inner": .005, "w": .014, "fill": 4, "at": [k * .17 - .34, y]} for k in range(5) for y in (-.8, .8)], fr(.9, 1.5, 0, 0, .014, 5), fr(.82, 1.42, 0, 0, .008, 5), *plant(0, -.62, 1.1, 2, 6)]},
    "taj wall": {"size": [2.2, 3.2], "palette": MU, "ground": 0, "res": 1024, "_about": "the Taj's walls inside: tall marble panels framed in black inlay, a sprig at each corner",
                 "layers": [veins(0, 1, .7, .35), fr(2.06, 3.06, 0, 0, .03, 5), fr(1.9, 2.9, 0, 0, .012, 4), *[{"shape": "petals", "n": 6, "r": .1, "inner": .012, "w": .04, "fill": 2, "at": [sx * .8, sy * 1.3]} for sx in (-1, 1) for sy in (-1, 1)]]},
    "taj inscription": {"size": [1.6, .55], "palette": MU, "ground": 0, "res": 1024, "_about": "a band of black script on white between two fillets: the look of its lines, no text",
                        "layers": [R(1.6, .03, 0, .24, 5), R(1.6, .03, 0, -.24, 5), *[R(.022, h, x, y, 5) for x, h, y in ((-.7, .3, .02), (-.6, .3, .02), (-.33, .28, .03), (-.1, .32, .02), (-.03, .3, .02), (.28, .3, .02), (.5, .3, .02), (.6, .28, .03))],
                                   *[{"shape": "circle", "r": r, "line": .024, "stroke": 5, "at": [x, y]} for x, y, r in ((-.48, -.08, .06), (-.2, -.06, .07), (.1, -.08, .065), (.38, -.05, .07), (.72, -.08, .05))], R(.5, .022, -.45, -.13, 5), R(.6, .022, .22, -.13, 5)]}})
# ---- ROUND THE TOMB (2026-12-31): the river terrace with the mosque to the west and its twin, the guest house, to the east (built only to
# balance it); south of it the garden, 296 m a side, a channel down its middle to a raised marble tank; the Great Gate. MEASURED (surveys, Wikipedia): the garden about 300 m
# square, the gate 30 m high, the whole on one axis. ESTIMATED: the terrace's depth, the mosque's heights, the pavilions of the side walls. +z is the south
from mughal import GRASS, RED, mosque3, walled
from monument import box as slab
from kit import at as at_
A = lambda n, d, about=None: add(n, {**d, **({"_about": about} if about else {})})
GD, TZ, TX = 296.0, 56.0, 150.0; GZ = TZ + GD / 2                                   # the garden, the terrace's half depth and half width, the garden's middle
A("river terrace", {**slab(2 * TX, 2 * TZ, .4, [at_(0, -.4, 0)]), "walked": True}, "THE RIVER TERRACE of red sandstone: the garden lies before the tomb, not round it")
mosque3(A, "mosque", -118.0, 0, math.pi / 2, "THE MOSQUE, on the west side, toward Mecca"); mosque3(A, "guest house", 118.0, 0, -math.pi / 2, "ITS TWIN, the guest house, built for the balance of the whole")
A("ground", {**slab(2 * TX, GD, .4, [at_(0, -.4, GZ)]), "walked": True}, "THE GARDEN in four parts, the garden of Paradise with its four rivers")
A("garden paths", {**slab(16.0, GD, .1, [at_(0, 0, GZ)]), "walked": True}); A("garden cross path", {**slab(2 * TX - 2, 16.0, .1, [at_(0, 0, GZ)]), "walked": True}); half = GD / 2 - 13.0
A("water 1", slab(5.0, half, .14, [at_(0, 0, GZ + s * (11.0 + half / 2)) for s in (-1, 1)]), "the long channel that holds the tomb upside down"); A("water 2", slab(TX - 13.0, 3.0, .14, [at_(s * (11.0 + (TX - 13.0) / 2), 0, GZ) for s in (-1, 1)]))
A("tank", {"type": "enclosure", "plan": {"rect": [20.0, 20.0]}, "thickness": 3.0, "height": 1.2, "openings": [], "at": [at_(0, 0, GZ)]}, "the raised tank of marble in the garden's middle"); A("water 3", slab(14.2, 14.2, .95, [at_(0, 0, GZ)]))
A("fountains", {"type": "column", "radius": .09, "height": .7, "sides": 8, "at": [at_(0, 0, GZ + s * (16.0 + 9.0 * i)) for s in (-1, 1) for i in range(14)]})
A("cypresses", {"type": "loft", "axis": "y", "sides": 9, "smooth": 2, "sections": [{"s": q, "u": 0, "v": 0, "a": k, "b": k, "n": 2} for q, k in ((0, .12), (.5, .14), (.6, .6), (1.8, .8), (3.2, .5), (4.4, .05))],
                "at": [at_(x, 0, GZ + s * (13.0 + 8.0 * i)) for x in (-9.6, 9.6) for s in (-1, 1) for i in range(17)]}, "cypresses along the channel")
walled(A, 2 * TX, GD, [(0, 41.0, 30.0, 23.0, "THE GREAT GATE, 30 m high: the first sight of the tomb is through its arch"), (math.pi / 2, 18.0, 10.0, 13.0, "the pavilions of the side walls, where drums were beaten"), (-math.pi / 2, 18.0, 10.0, 13.0, None)],
       h=7.0, t=1.2, c=(0, GZ), sides=(0, math.pi / 2, -math.pi / 2))
A("gate little domes", {"type": "component", "use": "components/chhatri", "params": {"n": 4, "r": .95, "colH": 1.5}, "at": [at_(-6.0 + 1.2 * i, 23.9 + .4, GZ + GD / 2 + s * 14.6 + 13.8) for s in (-1, 1) for i in range(0, 11)]}, "eleven little domes in a row over each of its faces")
RED_ = {"pattern": "stone/ashlar fine", "palette": RED}
sand = [f"{m} {k}" for m in ("mosque", "guest house") for k in ("portal", "cross walls", "merlons", "towers", "roof")] + ["mosque", "guest house", "river terrace", "garden paths", "garden cross path"] + [f"garden {k}" for i in range(1, 4) for k in (f"wall {i}", f"wall coping {i}", f"gate {i}", f"gate {i} niches", f"gate {i} merlons", f"gate {i} roof", f"gate {i} ground")]
around = [*GRASS, {"parts": [p for p in sand if p in parts], **RED_, "_about": "ROUND THE TOMB: red sandstone, white marble only for domes and frames"}]
f = os.path.join(ROOT, "assets/finishes/taj-mahal.json"); fd = json.load(open(f))
own = [*({**r, "parts": [p for p in r["parts"] if p in parts]} for r in around), {"parts": ["screen jali"], "pattern": "panels/jali", "palette": "mughal", "_about": "INSIDE: the pierced screen"},
       {"parts": ["cenotaph of Mumtaz Mahal", "cenotaph of Shah Jahan", "screen foot", "screen rail", "screen posts"], "pattern": "panels/pietra dura", "palette": "mughal", "scale": .4, "_about": "the finest of the inlay"},
       {"parts": ["lamp", "lamp chain"], "color": "#7a5a2e", "accent": "#4f3a1d", "pat": "metal"},
       {"parts": ["octagon band"], "pattern": "panels/taj inscription", "align": "part"},
       {"parts": ["octagon lower", "octagon upper", "room walls", "tomb"], "surface": "wall", "side": "in", "below": round(PH + 1.7, 2), "pattern": "panels/taj dado", "align": "part", "_about": "the dado of flowering plants"},
       {"parts": ["inner dome"], "pattern": "stone/marble", "palette": "carrara"},
       {"parts": ["octagon lower", "octagon upper", "room walls", "tomb", "octagon cornice"], "surface": "wall", "side": "in", "pattern": "panels/taj wall"}]
fd["rules"] = [*own, *fd["rules"][fd.get("_inside", 0):]]; fd["_inside"] = len(own); write_json("assets/finishes/taj-mahal.json", fd)

doc = {"name": "Taj Mahal",
  "_about": "THE TAJ MAHAL, Agra (1632-53), from components at its real size. On a 95m plinth, the tomb: walls 5m thick round a chamfered square 57m across (`enclosure`, its main faces SPLIT into flank, great iwan and flank), every iwan an opening whose reveal is the recess and whose pointed head is its vault, closed at the back by the `iwan` component; two storeys of smaller iwans on the flanks and the chamfers (the faces' TIERS). On the roof the parapet, the pishtaq frames rising over the great iwans, the drum and the onion dome with its finial, and four `chhatri`s; on the plinth's corners the four `minaret`s, each with three balconies and a chhatri of its own. What is drawn for this building alone is its plinth, its roof slab, the drum and the dome -- the rest is components.",
  "params": {"detail": 4}, "railing": {"type": "stone"}, "build": build, "parts": parts}
write_json("assets/architecture/taj-mahal.json", doc, indent=2)
