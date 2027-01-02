#!/usr/bin/env python3
"""A PERSIAN FIRE TEMPLE, a chahar taq (Iran, about 500): assets/architecture/fire-temple.json.

No one ruin but the kind: the CHAHAR TAQ ("four arches"), a cube of rubble in gypsum mortar, 11.6 m a side, open by an arch in each side, squinches and a dome over it (the one at Niasar
stands so to this day), the fire on its altar in the middle; beside it the small closed house where the fire burned all year, and the court wall with its gate. ESTIMATED: the court and the
closed house (dug ones differ), the plaster. Whether such a pavilion stood open or had a vaulted walk round it is argued; here it is open.

x east, z south, metres.
    python3 code/tools/archgen/fire_temple.py
"""
import math
from ancient import PI, Place, Q
from antiquity import hoods, side
from kit import Doc, op, r4
from meshkit import Mesh

K = Place(Doc()); K.paint("white", "#e2d8c3", "#d2c6ac"); K.paint("bronze", "#8a6a3a", "#6f5429")
SEMI = {"profile": "semicircular"}; G = .9                                       # the platform's top


def dome_house(nm, X, Z, W, T, yw, ways, g, about):
    """a square house under a dome on squinches: W outside, walls T thick and yw high, `ways` [(side, width, spring)]"""
    k = (W / 2 - T) / 3.6; U = K.turned(X, Z, 0); h = W / 2; at = lambda *p: U.at(*p)          # (k: its size by the great one's)
    y1 = g + yw - 2.0 * k; r = 3.6 * k
    L = [((-h, h - T / 2), (h, h - T / 2)), ((h - T / 2, h - T), (h - T / 2, T - h)), ((h, T / 2 - h), (-h, T / 2 - h)), ((T / 2 - h, T - h), (T / 2 - h, h - T))]
    for s, (a, b) in enumerate(L): U.wall(f"{nm} wall {s + 1}", a, b, T, g, g + yw, [op(0, w, 0, sp, SEMI, glass=False) for q, w, sp in ways if q == s], about if not s else None, "rubble")
    U.add(f"{nm} squinch arches", {"type": "arch", "width": r4(2.5 * k), "depth": r4(.34 * k), "thickness": r4(.5 * k), "head": SEMI, "at": [at(s * (r - .95 * k), y1, c * (r - .95 * k), math.atan2(-s, -c)) for s in (-1, 1) for c in (-1, 1)]}, "the squinches, small arches over the corners that turn the square to a round", "white")
    H = hoods(3.6, 0, 1.45); U.add(f"{nm} squinch hoods", {"type": "mesh", "verts": [r4(v * k) for v in H["verts"]], "faces": H["faces"], "at": [at(0, y1, 0)]}, None, "white")
    U.add(f"{nm} roof", {"type": "prism", "plan": {"rect": [W + .2, W + .2], "well": {"radius": r4(3.52 * k), "sides": 16}}, "height": .4, "at": [at(0, g + yw, 0)], "railing": False, "flatRoof": True}, None, "rubble")
    yd = g + yw + .4
    for j, (ro, hh, n) in enumerate(((4.75, .75, 8), (4.3, .6, 16))): U.add(f"{nm} drum {j + 1}", {"type": "ring", "count": n, "rOuter": r4(ro * k), "rInner": r4(3.5 * k), "height": r4(hh * k), "y": 0, "solid": True, "place": [at(0, yd + .75 * k * j, 0)]}, None, "rubble")
    U.add(f"{nm} dome", {"type": "dome", "radius": r4(4.0 * k), "thickness": r4(.5 * k), "head": SEMI, "sides": 40, "at": [at(0, yd + 1.3 * k, 0)]}, "the DOME, laid without centring in rings of rubble and quick gypsum" if k == 1 else None, "dome")
    U.room(f"{nm} inside", (-r, -r, r, r), g, yw)


K.ground("court", (-21, -25, 21, 27), "the court of beaten earth", "earth", top=.06, holes=[(-10.2, -10.2, 10.2, 10.2)])
K.blocks("platform step", 20.8, 20.8, .5, [(0, -.1, 0)], role="paving", walked=True); K.blocks("platform", 19.0, 19.0, G - .4, [(0, .4, 0)], "the platform", "paving", walked=True)
for f in range(4):
    K.blocks(f"steps {f + 1}", 5.0, .34, .2, [side(f, 0, 10.57, 0)[:3] + (side(f, 0, 0, 0)[3],)], "a step before each arch" if not f else None, "paving", walked=True)
    K.blocks(f"upper steps {f + 1}", 5.0, .34, .25, [side(f, 0, 9.67, .4)[:3] + (side(f, 0, 0, 0)[3],)], None, "paving", walked=True)
dome_house("pavilion", 0, 0, 11.6, 2.2, 7.2, [(s, 4.1, 2.9) for s in range(4)], G, "THE CHAHAR TAQ: rubble in gypsum mortar, open to the four winds by an arch in each side")
# the altar and its fire
M = Mesh()
for w, a, b in ((2.0, 0, .18), (1.6, .18, .36), (1.2, .36, .52), (1.0, 1.28, 1.42), (1.25, 1.42, 1.58), (1.5, 1.58, 1.76)): M.box(0, 0, w, w, a, b)
M.lathe([(.44, .5), (.33, .68), (.3, .9), (.33, 1.12), (.46, 1.3)], 16)
K.mesh("altar", M, [(0, G, 0)], "THE FIRE ALTAR, stepped below and above as on the kings' coins", "stone"); K.rounds("ash bowl", .5, .16, [(0, G + 1.76, 0)], role="bronze", sides=18); K.fire("sacred fire", (0, G + 1.92, 0), r=.34, h=.75)
K.rounds("fire tongs", .02, 1.1, [(1.25, G, -.75)], role="bronze", sides=6); K.blocks("wood", .9, .5, .45, [(2.9, G, -2.9, .5)], "dry clean wood for it", "timber")
# the closed house of the fire
AX, AZ = 13.5, -17.5; K.ground("fire house floor", (AX - 3.6, AZ - 3.6, AX + 3.6, AZ + 3.6), None, "paving", top=.16)
dome_house("fire house", AX, AZ, 6.4, 1.1, 3.9, [(0, 1.1, 1.75)], .16, "the closed house where the fire was kept all the year, seen only by its priests")
K.mesh("small altar", Mesh().box(0, 0, 1.0, 1.0, 0, .2).lathe([(.3, .2), (.2, .5), (.32, .8)], 12).box(0, 0, .8, .8, .8, .95), [(AX, .16, AZ - .3)], role="stone"); K.fire("kept fire", (AX, 1.11, AZ - .3), r=.22, h=.45)
# the priests' room by it, and the court's wall and gate
P = (-18.6, -22.6, -6.2, -16.4); K.ground("priests' floor", P, None, "paving", top=.14)
K.house("priests' house", P, .14, 3.2, .7, doors=[(0, -15.2, 1.0, 2.1), (0, -9.4, 1.0, 2.1)], wins=[(0, -12.4, .5, 1.5, 2.2)], role="rubble", about="two rooms for the priests, where the hom was pressed and the service read")
K.wall("priests' partition", (-12.4, -21.9), (-12.4, -17.1), .5, .14, 3.34, role="rubble"); K.mass("priests' roof", [(P[0] - .15, P[1] - .15), (P[2] + .15, P[1] - .15), (P[2] + .15, P[3] + .15), (P[0] - .15, P[3] + .15)], 3.34, 3.7, role="earth", flatRoof=True)
K.room("priests' room 1", (P[0] + .7, P[1] + .7, -12.65, P[3] - .7), .14, 3.2); K.room("priests' room 2", (-12.15, P[1] + .7, P[2] - .7, P[3] - .7), .14, 3.2)
K.blocks("priests' bench", 3.2, .7, .45, [(-15.8, .14, -21.5)], role="white"); K.thing("jars", "items/tools/storage-jar", (-7.5, .14, -21.3), (-8.3, .14, -21.4), (-11.5, .14, -21.3))
C = (-22, -26, 22, 28); K.house("court", C, -.3, 3.1, .9, doors=[(0, 0, 5.0, 3.1)], role="rubble", about="the wall round the court, that nothing unclean come near")
K.wall("gate", (-4.2, 27.0), (4.2, 27.0), 2.6, -.3, 5.4, [op(0, 3.0, .36, 2.6, SEMI, glass=False)], "THE GATE, a deep arch", "rubble"); K.blocks("gate head", 8.7, 2.9, .3, [(0, 5.4, 27.0)], role="white"); K.ground("gate sill", (-1.5, 25.7, 1.5, 28.6), None, "paving", top=.07)
K.ground("outside", (-26, 28, 26, 34), None, "earth", top=.04, holes=[(-1.5, 28, 1.5, 28.6)])
K.blocks("basin", 3.2, 3.2, .45, [(-9.5, -.1, 18.5)], "water to wash before the fire", "stone"); K.D.add("water", {"type": "marker", "role": "flow", "at": [K.at(-9.5, .39, 18.5)], "data": {"kind": "sheet", "r": 1.3, "h": 1.3}})
K.spots("priests", (-1.7, G, 1.2, 2.2), (1.9, G, 1.6, -2.3), (-9.5, .06, 21.2, PI), (0, .07, 24, PI), pose="stand")

K.write("fire-temple", "Fire Temple (Chahar Taq)", era="224-700", region="Persia", railing=False,
        about=("A PERSIAN FIRE TEMPLE of the Sasanian kings' time, about 500: a CHAHAR TAQ, \"four arches\", a cube of rough stone laid in quick gypsum mortar, open on all four sides, squinches in its corners and a dome over it, one of the first kinds of building to set a round dome on a square room. On a stepped altar in the middle burns the fire "
               "that stood for truth and purity before Ahura Mazda; priests fed it with clean dry wood, their mouths veiled so that no breath touched it. Beside it is the small closed house where the fire was kept. Dozens of such pavilions still stand in the hills of Iran, and the square domed hall with four arches went on into the mosque. "
               "No one ruin but the kind; the court and the houses in it are estimated. (code/tools/archgen/fire_temple.py)"),
        finish_about="Rubble in gypsum outside, white plaster within.", stone={"color": "#b6a284", "accent": "#a18d6f", "pat": "plaster"},
        rules=K.rules({"parts": [n for n in K.roles["rubble"] if n.startswith(("pavilion", "fire house", "priests"))], "side": "in", "surface": "wall", "color": "#e2d8c3", "accent": "#d2c6ac", "pat": "plaster"}, ("rubble", "stone/field rubble", ["#b6a284", "#a18d6f", "#c7b596", "#857257"], {"scale": .5}),
                      ("dome", "stone/plaster", ["#c4b292", "#b19e7e", "#d2c2a4", "#9a8768"]), ("earth", "stone/sand", ["#b29a74", "#a38b66", "#c1ab86", "#8a7453"]), ("paving", "floors/flagstones", ["#b9a88b", "#a8967a", "#c8b89c", "#8d7c62"]), ("stone", "stone/plaster", ["#c9bda4", "#b9ac91", "#d6ccb6", "#a39678"]), ("timber", "timber/bark", "oak")))
