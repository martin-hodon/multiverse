"""rock_cut.py -- PLACES CUT INTO THE ROCK, AND A TOMB UNDER ITS MOUND (2027-01-01):
  taq-e-bostan        Kermanshah, 4th-7th century: the Sasanian kings' two vaults       royal-tombs-of-aigai  Vergina, 336 BC: Philip's painted front under the earth
  derinkuyu           Cappadocia: eighteen storeys down, six of them here               kaymakli              its neighbour, low and wide, four storeys
MEASURED, WELL KNOWN and ESTIMATED: in each one's text. +z the front.
    python3 code/tools/archgen/rock_cut.py [name...]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruinkit import *
from nabataean import eroded_figure, relief_horse
ROCK = lambda *c, s=1.0: {"pattern": "stone/rock face", "palette": list(c), "scale": s, "moss": False}


def vaulted(w, h, holes, seg=18):
    """a face w by h, round-headed openings (x, width, crown) cut from its foot"""
    o = [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)]
    for x, b, c in holes: r = b / 2; o += [(x - r, 0)] + [(x - r * math.cos(math.pi * i / seg), c - r + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)] + [(x + r, 0)]
    return [[r4(a), r4(b)] for a, b in o]


def bostan():
    T = Hall("taq-e-bostan", "Taq-e Bostan"); A = T.A; T.lid("ground", rect(-30, -22, 30, 34), 0, G, walked=True, about="the terrace before the springs"); R = random.Random(7); g = G; xb, xs = 2.0, -7.6; Db, Ds = 7.0, 3.6; H = 12.4; w = 26.0
    A("dressed front", {"type": "screen", "outline": vaulted(w, H, [(xs, 5.8, 5.3), (xb, 7.65, 9.1)]), "t": Ds, "at": [at(0, g, 0)]}, about="THE DRESSED FRONT, cut back into the cliff"); A("great vault", {"type": "screen", "outline": vaulted(w, H, [(xb, 7.65, 9.1)]), "t": Db - Ds + .02, "at": [at(0, g, -Ds + .01)]}, about="THE GREAT VAULT of Khosrow II, 7.65 m wide and 9 high"); A("back wall", box(w, 1.5, H, [at(0, g - .01, -Db - .74)]))
    A("vault floors", Mesh_box([(xb, -Db / 2, 7.7, Db, g - .02, g + .25), (xs, -Ds / 2, 5.85, Ds, g - .02, g + .25)]).part(walked=True))
    # the cliff
    xsn = lines(-30, 30, 1.7, -13, 13); pr = []
    for i, x in enumerate(xsn): a = max(0, abs(x) - 13) / 17; top = 27 + 2.6 * math.sin(x * .16 + 1) + 1.1 * math.sin(x * .47); pr.append([(x, g - .1, -.35 + .9 * a + (.9 * a) * math.sin(x * 1.7)) if abs(x) > 13.01 else (x, H - .1, -.35)] + [(x, yy, z_ + (R.uniform(-.7, .5) if abs(x) > 13.01 or yy > H + 1 else 0)) for yy, z_ in ((H + .0, -.35), (H + 2.2, -1.2), (17, -2.6), (top, -6.0))] + [(x, top + 1.5, -12), (x, top - 2, -20), (x, g - .1, -21), (x, g - .1, -9.2)])
    A("cliff", Mesh().rings(pr).part(at=O), about="THE CLIFF of the Zagros, a spring coming out from under it"); M = Mesh(); k = 9
    for i in range(k): x = xb - 4.8 + 9.6 * i / (k - 1); [M.box(x, -.35, .86 * q, .9, g + H - .05 + .42 * j, g + H + .42 * (j + 1)) for j, q in enumerate((1, .66, .33))]
    A("battlements", M.part(), about="stepped battlements over the great vault, as on a palace"); ar = Mesh()
    for x, r, c in ((xb, 3.83, 9.1), (xs, 2.9, 5.3)): ar.rings([[(x + q * math.cos(u), g + c - r + q * math.sin(u), e) for q, e in ((r, -.05), (r + .5, -.05), (r + .5, .12), (r, .12))] for u in [math.pi * i / 20 for i in range(21)]])
    A("archivolts", ar.part(at=O)); A("ribbon", Mesh().rings([[(xb + a, g + b, e) for a, b in ((-.75, 9.75), (0, 9.3), (.75, 9.75), (.5, 10.1), (0, 9.75), (-.5, 10.1))] for e in (-.05, .2)]).part(at=O), about="the royal ribbon, and over it a crescent"); tr = Mesh()
    for s in (-1, 1):
        x = xb + s * 4.55; tr.box(x, .05, .22, .3, g + .2, g + 5.0)
        for j in range(6): y = g + .8 + .75 * j; tr.rings([[(x + u, y + v, e) for u, v in ((0, 0), (.42, .25), (.5, .62), (.2, .5), (0, .7), (-.2, .5), (-.5, .62), (-.42, .25))] for e in (-.05, .22)])
    A("trees of life", tr.part(at=O), about="a tree of life up either side, acanthus and flowers"); eroded_figure(T.D, "victory", [[xb - 3.6, g + 7.35, .1, 0], [xb + 3.6, g + 7.35, .1, 0]], 2.1, pose="nike", seed=3, about="THE VICTORIES in the corners, holding out a ring and a bowl of pearls: Greek girls in a Persian king's service")
    zb = -Db + .15; A("relief shelf", box(7.5, .7, .45, [at(xb, g + 4.55, zb + .1)])); eroded_figure(T.D, "investiture", [[xb - 2.1, g + 5.0, zb + .05, .1], [xb, g + 5.0, zb + .05, 0], [xb + 2.1, g + 5.0, zb + .05, -.1]], 2.9, pose="stand", seed=5, about="ABOVE: the king between Anahita, who pours water, and Ahura Mazda, who gives him the ring of rule"); relief_horse(T.D, "Shabdiz", [[xb - .8, g + .25, zb + .55, Q]], 1.75, about="BELOW: the king in chain mail on SHABDIZ, 'midnight', the horse no one dared to tell him had died"); eroded_figure(T.D, "rider", [[xb - .75, g + 2.35, zb + .5, Q]], 2.2, pose="stand", seed=8)
    hunt = Mesh()
    for s in (-1, 1):                                                                                            # the two hunts: boats, reeds, boars in flat relief
        x = xb + s * 3.80; hunt.rings([[(x - s * e, g + yy, z) for yy, z in ((.9, -6.3), (4.0, -6.3), (4.0, -.9), (.9, -.9))] for e in (-.05, .06)])
        for j in range(18): y = g + 1.15 + .9 * (j % 3); z = -5.9 + (j // 3) * .88; hunt.rings([[(x - s * e, y + v, z + u) for u, v in ((-.3, .1), (-.24, 0), (-.14, .16), (.14, .16), (.2, 0), (.28, .2), (.36, .34), (.2, .48), (-.2, .46))] for e in (.05, .12)])
    A("hunts", hunt.part(at=O), about="THE HUNTS on the side walls, boar in the reeds and deer in a park, elephants driving them, the king in a boat with harpers: some seventy-five animals, one of the richest reliefs of the age"); eroded_figure(T.D, "Shapur", [[xs - .8, g + .9, -Ds + .12, .1], [xs + .8, g + .9, -Ds + .12, -.1]], 2.75, pose="stand", seed=11, about="THE SMALL VAULT: Shapur II and Shapur III side by side, hands on their swords, their names beside them in Pahlavi"); A("small shelf", box(5.7, .6, .7, [at(xs, g + .24, -Ds + .25)]))
    A("pool kerb", T_ring(0, 17, 17, 8.6, .9, g - .02, .55).part(at=O), about="the pool the springs fill, the cliff upside down in it"); A("pool water", {"type": "box", "width": 32.4, "length": 15.6, "height": .3, "at": [at(0, g - .02, 17)]}); A("walk", box(28, 7.5, .02, [at(0, g, 4.0)], walked=True))
    LST = ["#c7bda6", "#b8ae97", "#d5ccb7", "#978d76"]; fig = ["back wall"] + [n for n in T.D.parts if n.startswith(("victory", "investiture", "Shabdiz", "rider", "Shapur"))]
    T.finish("TAQ-E BOSTAN near Kermanshah, 'the arch of the garden', where the Sasanian kings cut their crowning into the foot of the Zagros: a small vault of Shapur III (about 385) and the great one of KHOSROW II (about 600), a pool of cold springs before them. MEASURED (Iranica; Wikipedia): the great vault 7.65 m wide and 6.7 deep, 9 high; the small one 5.8 by 3.6. WELL KNOWN: what the reliefs show. ESTIMATED: the figures, worn soft here. NOT BUILT: the relief of Ardashir II beside them, the Qajar prince's painted panel over the hunt.",
        [{"parts": ["pool water"], **WATER_}, {"parts": ["ground", "walk"], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"}, {"parts": ["cliff"], **ROCK("#a89c86", "#978b75", "#b9ae99", "#7d725e", s=2.0)}, {"parts": fig + ["hunts", "trees of life", "ribbon", "archivolts"], "pattern": "stone/plaster", "palette": LST}, {"pattern": "stone/plaster", "palette": LST}], ("#c7bda6", "#978d76"), "385-today", "Iran", last=("great vault", "back wall", "cliff", *[n for k in ("relief shelf", "Shabdiz foreleg left", "Shabdiz hindleg", "Shabdiz body", "Shabdiz foreleg right", "Shabdiz neck", "Shabdiz head", "Shabdiz mane", "Shabdiz tail", "investiture", "rider", "victory", "Shapur", "ribbon", "archiv", "battle") for n in T.D.parts if n.startswith(k)]), tool="rock_cut.py", width=7.65)
WATER_ = {"color": "#3f6b6a", "accent": "#2f5756", "pat": "plain", "moss": False}
def T_ring(x, z, a, b, t, y, h):
    """a low kerb round a rectangle 2a by 2b"""
    return Mesh().rings([[(x + u * (a - e), v, z + w_ * (b - e)) for u, w_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, v in ((0, y), (0, y + h), (t, y + h), (t, y))], loop=True)


def aigai():
    T = Hall("royal-tombs-of-aigai", "Royal Tombs of Aigai (Vergina)"); A = T.A; W2, D1, D2 = 2.23, 4.46, 3.36; t = .75; hw = W2 + t; R = 21.0; Hm = 7.6; zf = 6.5; cutw = 4.6
    f = lambda x, z: 0.0 if math.hypot(x, z) > R else Hm * (1 - (math.hypot(x, z) / R) ** 2) ** .9
    # the mound with a way cut into it; the front stands at the way's end
    xs = lines(-26, 26, 2.2, -cutw, cutw, -hw - .1, hw + .1); zs = lines(-26, 30, 2.2, zf - .5, zf); A("ground", {"type": "column", "radius": 31, "height": G, "sides": 48, "walked": True, "at": [at(0, -.02, 2)]}, about="the plain of Aigai, the old kings' seat")
    A("mound", heightfield(xs, zs, lambda x, z: max(f(x, z), 0) + .09, holes=lambda x, z: (abs(x) < cutw and z > zf) or math.hypot(x, z) > R + 1.6), about="THE GREAT MOUND: 110 m across in truth and 13 high, the earth heaped over four tombs to hide them, as it did until November 1977"); zz = [zf + (R - zf + .5) * i / 8 for i in range(9)]
    A("cut walls", Mesh().rings([[(-cutw - .4, 0, z), (-cutw + .02, 0, z), (-cutw + .02, f(-cutw, z) + .3, z), (-cutw - .4, f(-cutw, z) + .3, z)] for z in zz]).rings([[(cutw - .02, 0, z), (cutw + .4, 0, z), (cutw + .4, f(cutw, z) + .3, z), (cutw - .02, f(cutw, z) + .3, z)] for z in zz]).part(at=O)); A("way", box(2 * cutw, R - zf + 4, .1, [at(0, G - .08, zf + (R - zf + 4) / 2)], walked=True), about="the way down to the doors")
    A("earth face", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in [(hw - .05, 0), (cutw + .3, 0), (cutw + .3, f(cutw, zf) + .35), (0, f(0, zf) + .4), (-cutw - .3, f(cutw, zf) + .35), (-cutw - .3, 0), (-hw + .05, 0), (-hw + .05, 5.3), (hw - .05, 5.3)]], "t": .5, "at": [at(0, 0, zf + .02)]}); g = G
    # the front: a Doric gate and over it the painted hunt instead of a pediment
    A("front", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in [(hw, 0), (hw, 3.45), (-hw, 3.45), (-hw, 0), (-.95, 0), (-.9, 2.55), (.9, 2.55), (.95, 0)]], "t": t, "at": [at(0, g, zf + .3)]}, about="THE FRONT, white stucco, blue and red: a Doric gate standing for a palace's")
    M = Mesh(); [M.lathe([(.27, 0), (.25, 1.6), (.22, 2.85), (.24, 2.9), (.36, 3.05), (.36, 3.1)], 20, s * 1.42, zf + .33) for s in (-1, 1)]; A("half columns", M.part(at=[at(0, g, 0)])); A("corner piers", box(.5, .35, 3.1, [at(s * (hw - .28), g, zf + .35) for s in (-1, 1)])); A("architrave", box(2 * hw + .1, .95, .42, [at(0, g + 3.09, zf + .1)])); A("frieze", box(2 * hw, .85, .5, [at(0, g + 3.5, zf + .1)])); n = 9; A("triglyphs", box(.26, .1, .5, [at(-hw + .2 + (2 * hw - .4) * i / (n - 1), g + 3.5, zf + .56) for i in range(n)]), about="blue triglyphs"); A("cornice", box(2 * hw + .5, 1.3, .16, [at(0, g + 3.98, zf + .1)])); A("hunt", box(5.56, .7, 1.16, [at(0, g + 4.13, zf + .1)]), about="THE HUNT, painted 5.56 m long over the gate: ten men, three of them on horses, a lion, a boar, deer and a bear in a winter wood, and among them, it is thought, Philip and the young Alexander"); A("upper cornice", box(2 * hw + .5, 1.3, .2, [at(0, g + 5.28, zf + .1)]))
    A("door leaves", box(.9, .12, 2.5, [at(s * .98, g + .06, zf - .85, s * 1.25) for s in (-1, 1)]), about="the marble doors, here standing open: they were never forced, the robbers missed this one")
    # the two rooms under their barrel
    zA = zf - t + .31; z1, z2 = zA - D2, zA - D2 - .6; z3 = z2 - D1; prof = lambda e: [(-W2 - e, g - .02), (-W2 - e, g + 3.1)] + [(-(W2 + e) * math.cos(math.pi * i / 16), g + 3.1 + (W2 + e) * math.sin(math.pi * i / 16)) for i in range(1, 16)] + [(W2 + e, g + 3.1), (W2 + e, g - .02)]; P = prof(t * .9) + prof(0)[::-1]
    A("chambers", Mesh().rings([[(x, y, z) for x, y in P] for z in (zA, z3)]).part(at=O), about="THE TWO ROOMS under one barrel of poros blocks, 5.3 m to the crown"); A("back wall", box(2 * W2 + 1.2, .7, 5.9, [at(0, g - .02, z3 - .33)])); T.lid("chamber floor", rect(-W2 - .1, z3 - .1, W2 + .1, zf + .3), g - .06, g + .06, walked=True)
    A("inner wall", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in [(W2 + .05, 0), (W2 + .05, 3.1)] + [((W2 + .05) * math.cos(math.pi * i / 16), 3.1 + (W2 + .05) * math.sin(math.pi * i / 16)) for i in range(1, 16)] + [(-W2 - .05, 3.1), (-W2 - .05, 0), (-.8, 0), (-.76, 2.5), (.76, 2.5), (.8, 0)]], "t": .6, "at": [at(0, g, z1)]}, about="the wall to the king's own room")
    zc = z3 + 1.0; A("sarcophagus", box(1.15, .95, .62, [at(0, g + .05, zc)]), about="THE MARBLE CHEST"); A("gold chest", Mesh().box(0, 0, .41, .34, 0, .17).box(0, 0, .44, .37, .17, .2).part(at=[at(0, g + .67, zc)]), about="THE GOLD CHEST with the sun of sixteen rays on its lid, eleven kilos; in it burnt bones in purple, and a wreath of 313 golden oak leaves"); A("gold wreath", Mesh().rings([[(r * math.sin(u), y, r * math.cos(u)) for r, y in ((.09, 0), (.12, .0), (.12, .035), (.09, .035))] for u in [T2 * i / 20 for i in range(20)]], loop=True).part(at=[at(0, g + .87, zc)]))
    A("couch", Mesh().box(0, 0, 2.2, .9, .42, .55).box(-.98, -.35, .12, .12, 0, .42).box(.98, -.35, .12, .12, 0, .42).box(-.98, .35, .12, .12, 0, .42).box(.98, .35, .12, .12, 0, .42).part(at=[at(-.9, g + .05, z3 + 2.7, Q)]), about="the couch of gold and ivory, little heads carved on it"); A("armour", Mesh().lathe([(.05, 0), (.32, 0), (.36, .02), (.05, .07)], 20).part(at=[at(1.9, g + .05, z3 + .55)])); A("shield", Mesh().rings([[(r * math.cos(u), .46 + r * math.sin(u), e) for u in [T2 * i / 24 for i in range(24)]] for r, e in ((.44, 0), (.44, .04), (.1, .1))]).part(at=[at(1.75, g + .06, z3 + .25)]), about="his shield, his iron breastplate, the bronze tripods")
    M = Mesh(); M.lathe([(.16, 0), (.2, .1), (.22, .3), (.12, .42), (.16, .5)], 14); A("bronze vessels", M.part(at=[at(-1.9 + .45 * i, g + .05, z3 + .35) for i in range(3)]))
    T.finish("THE ROYAL TOMBS OF AIGAI, Vergina in Macedonia: TOMB II, where Manolis Andronikos in 1977 looked through a hole in the vault and saw it as it had been shut, most likely for PHILIP II, murdered in the theatre next to it in 336 BC; World Heritage. MEASURED (Andronikos; Wikipedia): the king's room 4.46 m square, 5.3 m high, the ante-room 3.36 m deep, the painted hunt 5.56 by 1.16 m, the mound 110 m across and 13 high. The mound here is made small, 42 m across; its museum inside is NOT BUILT, nor the three other tombs. ESTIMATED: the front's order.",
        [GOLD("gold chest", "gold wreath"), {"parts": ["ground", "mound"], **SCRUB}, {"parts": ["cut walls", "earth face"], "pattern": "stone/rubble", "palette": ["#9a8260", "#8a7351", "#ab9370", "#6f5b3e"]}, {"parts": ["way"], "pattern": "stone/pebbles"}, {"parts": ["hunt"], "pattern": "painted/vergina hunt", "map": "face", "align": "part"}, {"parts": ["triglyphs"], "color": "#2f5aa0", "accent": "#244880", "pat": "plain"}, {"parts": ["architrave", "upper cornice"], "color": "#b8412f", "accent": "#2f5aa0", "pat": "plain"}, {"parts": ["couch", "sarcophagus", "door leaves"], "pattern": "stone/marble", "palette": "carrara"},
         {"parts": ["shield", "armour", "bronze vessels"], "color": "#8f6a34", "accent": "#6b4e25", "pat": "metal"}, PLAIN([], "#efe9dc", "#dcd5c5")], ("#efe9dc", "#cfc6b2"), "-336-today", "Greece (Macedonia)", tool="rock_cut.py", room=4.46, hunt=5.56)
def hunt_picture():
    """the frieze over Philip's door, a little picture: bare trees, riders, a lion, dogs"""
    from monument import add_patterns
    L = [{"shape": "rect", "w": 5.6, "h": .3, "fill": 1, "at": [[0, -.45]]}]; R = random.Random(2); poly = lambda p, c, x=0, y=0, k=1.0, s=1: {"shape": "points", "points": [[r4(s * a * k), r4(b * k)] for a, b in p], "fill": c, "at": [[r4(x), r4(y)]]}
    for i in range(7): x = -2.55 + .85 * i + R.uniform(-.1, .1); L += [poly([(-.03, -.5), (.03, -.5), (.02, .1), (-.02, .1)], 2, x, 0), poly([(-.02, .05), (.02, 0), (.26, .38), (.22, .4)], 2, x, 0), poly([(.02, .0), (-.02, -.05), (-.24, .3), (-.2, .33)], 2, x, 0)]
    horse = [(-.34, .05), (-.3, .14), (.1, .14), (.24, .3), (.3, .36), (.4, .28), (.38, .22), (.28, .2), (.2, .02), (.3, -.2), (.25, -.22), (.12, -.04), (-.18, -.04), (-.3, -.26), (-.35, -.25), (-.28, 0)]; man = [(-.06, 0), (-.07, .2), (-.16, .3), (-.14, .34), (-.03, .26), (-.03, .33), (.03, .33), (.03, .26), (.16, .22), (.15, .18), (.06, .17), (.07, 0)]; beast = [(-.3, .06), (-.22, .12), (.1, .12), (.24, .18), (.32, .1), (.24, .02), (.2, -.14), (.15, -.14), (.1, 0), (-.16, 0), (-.22, -.14), (-.27, -.14), (-.26, .02), (-.4, .12)]
    for x, c, s in ((-1.2, 5, 1), (.35, 7, 1), (1.95, 5, -1)): L += [poly(horse, c, x, -.12, 1, s), poly(man, 3, x, .02, 1, s)]
    for x, c in ((-2.2, 3), (-1.75, 4), (-.35, 6), (1.15, 4), (2.5, 3)): L += [poly([(a, b - .36) for a, b in man] , c, x, .02), poly([(-.06, -.3), (-.12, -.66), (-.07, -.66), (0, -.32), (.08, -.66), (.13, -.66), (.06, -.3)], 3, x, .02)]
    L += [poly(beast, 8, 1.45, -.3, 1.1, -1), poly(beast, 2, -2.0, -.36, .8), poly(beast, 7, .9, -.4, .5), poly(beast, 7, -.75, -.42, .5), {"shape": "frame", "w": 5.56, "h": 1.16, "t": .03, "at": [[0, 0]], "fill": 6}]
    add_patterns("painted", {"vergina hunt": {"size": [5.56, 1.16], "res": 1024, "palette": ["#cfc7b4", "#a89a7c", "#6f5f4a", "#b9805c", "#8f3f34", "#7a4a32", "#5a3f6a", "#d8d0c0", "#b98a45"], "ground": 0, "_about": "the hunt over the door of Philip's tomb at Aigai, 336 BC, redrawn small: riders and men on foot after a lion, a boar and deer among bare trees", "layers": L}})


def under(key, name, floors, W, D, H_, seed, about, year, text, cols=5, big=None):
    """an underground city as a block of tuff cut open along its front: on every storey a row of rooms at the cut, a passage behind, rooms at the back; a stair from storey to storey, rolling stones, a shaft"""
    T = Hall(key, name); A = T.A; R = random.Random(seed); S = Solid(); N = floors; top = N * H_ + 1.6; X = W / 2; Yf = lambda k: .3 + k * H_; rm, wp = 2.25, 1.5; zc0, zc1 = -6.2, -4.7
    S.add(-X, X, -D, -.6, 0, top + .3); T.lid("ground", rect(-X - 11, -D - 7, X + 11, 14), 0, .28, walked=True, about="the valley's floor, lowered here to the city's deepest storey so that one may look in"); bays = [(-X + 1.2 + (W - 2.4 - 8.2) * i / cols, -X + 1.2 + (W - 2.4 - 8.2) * (i + 1) / cols) for i in range(cols)]; sx0, sx1 = X - 8.0, X - .9; RUN = (sx1 - sx0 - 1.9); disc, tab, jars, steps_, mouths = [], [], [], [], [[] for _ in range(N)]
    for k in range(N):
        y = Yf(k); S.cut(-X + 1.0, X - .9, zc0, zc1, y, y + 2.05)                                                  # the passage, and the rooms
        e = [bays[0][0]] + [b + R.uniform(-.9, .9) for a, b in bays[:-1]] + [bays[-1][1]]
        for i, (a, b) in enumerate(zip(e, e[1:])):
            if k == 0 or R.random() < .86: mouths[k].append(((a + b) / 2 + R.uniform(-.3, .3), (b - a) * R.uniform(.52, .74), R.uniform(1.8, 2.15)))
            hh = y + R.uniform(2.1, 2.45); d0 = R.uniform(.25, .45); S.cut(a + d0, b - .3, -3.9, .5, y, hh); m = (a + b) / 2; S.cut(m - .6, m + .6, zc1 - .1, -3.8, y, y + 1.98)
            dp = R.uniform(4.0, min(7.0, D - 8.2)); S.cut(a + .4, b - R.uniform(.3, .7), zc0 - .9 - dp, zc0 - .9, y, hh - .05); S.cut(m - .58, m + .58, zc0 - 1.0, zc0 + .1, y, y + 1.98)
            if (i + k) % 3 == 0: disc.append(at(m + 1.25, y, zc1 - .28, 0))
            if (i * 2 + k) % 4 == 1: S.cut(a + .8, a + 2.0, -3.95, -3.4, y + .8, y + 1.5)                            # a niche
            if (i + k) % 2: jars += [at(a + d0 + .5, y - .01, -3.3 + .7 * j) for j in range(3)]
            if (i + k) % 4 == 2: tab.append(at(m, y - .01, zc0 - .9 - dp / 2))
        if k < N - 1:                                                                                            # the stair, turn about: to the right on even storeys, in the slot at the front of the last bay
            zq = (-3.6, -2.4) if k % 2 == 0 else (-2.0, -.8); n = round(H_ / .19); run = RUN / n; S.cut(sx0, sx1, -3.7, -.7, y, y + 2.3); S.cut(sx0 + .8, sx1 - .8, -.75, .5, y + 1.05, y + 2.2); mouths[k].append(((sx0 + sx1) / 2, (sx1 - sx0) * .7, 2.1)) if k else None; e = k % 2; S.cut(sx0 + (.9 if e else .85), sx1 - (.85 if e else .9), zq[0], zq[1], y + 2.2, y + H_ + .01); steps_.append((k, y, zq, n, run))
        else: S.cut(sx0, sx1, -3.7, -.7, y, y + 2.3)
        S.cut(*((sx1 - 1.1, sx1) if k % 2 else (sx0, sx0 + 1.1)), zc1 - .05, -3.6, y, y + 2.0)                       # the door at the foot of the next one
    vx = -X + 2.0; vz = -D + 1.9; S.cut(vx - .5, vx + .5, vz - .5, vz + .5, .3, top + .4); [S.cut(vx - .45, vx + .45, vz, zc0 + .1, Yf(k), Yf(k) + 1.98) for k in range(N)]
    if big: k, a, b = big; y = Yf(k); S.cut(a, b, -D + 1.2, zc0 - .6, y, y + 2.75); [S.cut((a + b) / 2 - 3.0, (a + b) / 2 + 3.0, -D + 1.2, -D + 3.0, y, y + 2.75)]
    A("tuff", S.part(walked=True, at=O), about=about)
    for k in range(N):                                                                                           # the face, storey over storey, each strip standing on the sills of its own mouths
        foot = Yf(k) + (.8 if k else -.3); o = [(X - .02, 0), (X - .02, (Yf(k + 1) + .8 if k < N - 1 else top + .3) - foot), (-X + .02, (Yf(k + 1) + .8 if k < N - 1 else top + .3) - foot), (-X + .02, 0)]
        for c, w, h in mouths[k]: o += [(c + w / 2 * a * (1 if b == 0 else R.uniform(.92, 1.06)), b * (h + (.3 if k == 0 else -.8)) * (R.uniform(.96, 1.04) if b else 1)) for a, b in ((-1, 0), (-1.02, .45), (-.95, .8), (-.7, .96), (0, 1), (.7, .97), (.95, .78), (1.02, .4), (1, 0))]
        A(f"cut face{'' if not k else f' {k + 1}'}", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in o], "t": .75, "at": [at(0, foot, .12)]}, about="the face of the cut, the rooms' mouths in it as a pick leaves them" if not k else None)
    for s, nm in ((-1, "west"), (1, "east")):                                                                    # the hill going on at either side, falling away
        n = 9; rg = []
        for i in range(n + 1):
            u = i / n; x = s * (X - .1 + 8.6 * u); hh = (top + .25) * (1 - u) ** .7 * (1 if i in (0, n) else R.uniform(.93, 1.05)) + .3; zf = .05 + 1.5 * u * R.uniform(.6, 1.3) - (3.5 if i == n else 0); rg.append([(x, .1, zf), (x, hh * .45 + .05, zf - .5 * u), (x, hh, zf - 1.2 * u - .05), (x, hh + .12, -D / 2), (x, hh, -D + .1 - .6 * u), (x, .1, -D - 1.2 * u)])
        A(f"hill, {nm}", Mesh().rings(rg).part(at=O))
    for k, y, zq, n, run in steps_:
        A(f"stair {k + 1}", stairs(sx1 - .9 if k % 2 else sx0 + .9, y, (zq[0] + zq[1]) / 2, (-1 if k % 2 else 1, 0), 1.16, n, H_ / n, run), about="the stair down, one man wide, so that one man could hold it" if not k else None)
    A("rolling stones", Mesh().rings([[(q * math.cos(u), .88 + q * math.sin(u), e) for q, e in ((.16, -.15), (.88, -.15), (.88, .15), (.16, .15))] for u in [T2 * i / 24 for i in range(24)]], loop=True).part(at=disc), about="THE ROLLING STONES: half a tonne each, rolled across a passage from within, a hole in the middle for a spear"); A("jars", Mesh().lathe([(.12, 0), (.26, .25), (.3, .5), (.2, .75), (.1, .85), (.13, .92)], 12).part(at=jars), about="jars for wine, oil and grain"); A("tables", box(1.1, 2.6, .55, tab), about="long tables left standing in the rock") if tab else None
    A("well head", Mesh().rings([[(vx + a * q, yy, vz + b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, yy in ((.52, top + .28), (.85, top + .28), (.85, top + 1.05), (.52, top + 1.05))], loop=True).part(at=O), about="the shaft, well and chimney in one, down to the water"); A("grass", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in cw([(-X + .02, -D + .02), (X - .02, -D + .02), (X - .02, -.02), (-X + .02, -.02)])[::-1]], "well": {"radius": .75, "sides": 20, "at": [vx, vz]}}, "height": .1, "flatRoof": True, "railing": False, "at": [at(0, top + .28, 0)]})
    for d in range(2): hx = 3 + 7 * d; hh = top + .36; A(f"house{'' if not d else ' 2'}", {"type": "enclosure", "plan": {"rect": [5.2, 4.4]}, "thickness": .5, "height": 2.7, "openings": [], "faces": {"0": [{"at": 0, "width": 1.0, "sill": 0, "springing": 2.0, "head": FLAT, "glass": False}]}, "glass": False, "at": [at(hx, hh, -D / 2)]}, about="a house of the village above, with the way down in its yard" if not d else None); A(f"house{'' if not d else ' 2'} roof", box(5.6, 4.8, .3, [at(hx, hh + 2.68, -D / 2)]))
    TU = ["#d9c7a2", "#ccb991", "#e5d5b4", "#b7a37b"]; T.finish(text, [{"parts": ["grass", "hill, west", "hill, east"], **SCRUB}, {"parts": ["rolling stones", "tables"], "pattern": "stone/granite", "palette": ["#8d8676", "#7c7565", "#9e9787", "#676152"]}, {"parts": ["jars"], "color": "#a8643f", "accent": "#8a4f30", "pat": "plaster"}, {"parts": ["ground"], "pattern": "stone/sand", "palette": TU}, ROCK(*TU, s=1.3)], (TU[0], TU[3]), year, "Turkey (Cappadocia)", tool="rock_cut.py")
def derinkuyu(): under("derinkuyu", "Derinkuyu Underground City", 6, 34, 15, 3.5, 4, "THE ROCK, soft volcanic tuff that a pick cuts like cheese and the air then hardens", "-700-1923",
    "DERINKUYU, 'deep well', Cappadocia: a city for twenty thousand dug under a village, begun perhaps by the Phrygians in the 8th or 7th century BC, grown by Christians hiding from Arab raids, last used in 1909 and left in 1923; found again in 1963 when a man knocked through his cellar wall. MEASURED (Wikipedia): 85 m deep, eighteen storeys, eight open. HERE SIX storeys, each of 3.5 m, in a block cut open at the front so that one can walk in at the bottom and climb; stables and presses above, chapel and school in the middle, wells below. INVENTED: which room lies where. NOT BUILT: the tunnel of eight kilometres to Kaymakli.", big=(3, -12, -4))
def kaymakli(): under("kaymakli", "Kaymakli Underground City", 4, 52, 17, 3.3, 9, "THE ROCK, tuff, worked low and wide about the shafts that gave it air", "-700-1923",
    "KAYMAKLI, Cappadocia: lower, narrower and wider than its neighbour Derinkuyu, its rooms set about the air shafts; people keep their potatoes in the nearer ones to this day. WELL KNOWN: eight storeys, four open, a stable, a church with two apses, a stone for grinding copper. HERE its four open storeys, 3.3 m each, in a block cut open at the front. INVENTED: which room lies where.", cols=8, big=(1, -18, -9))


ALL = {"taq-e-bostan": bostan, "royal-tombs-of-aigai": aigai, "derinkuyu": derinkuyu, "kaymakli": kaymakli}
if __name__ == "__main__":
    hunt_picture()
    for k in sys.argv[1:] or ALL: ALL[k](); print(k)
