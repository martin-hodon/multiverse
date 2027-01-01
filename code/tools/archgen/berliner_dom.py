# BERLINER DOM, Berlin (Raschdorff, 1894-1905), neo-Renaissance/Baroque Revival, from components: the square
# preaching church under a flat roof walked on; inside, four piers and great arches carry pendentives and their deck;
# over the roof a round stylobate, and on it the `drum-dome` -- a PERISTYLE of 32 columns round the tall drum, the
# green copper dome, the lantern and its cross (~97m); at the four corners of the roof a square tower stage, each under
# a small copper dome on a colonnaded drum with its lantern; the main front (+z, the Lustgarten) with a deep
# round-arched portal niche in a projecting centre, framed by paired giant Corinthian columns, the attic over it with
# its pediment and statues; the lower side wings (the Tauf- und Traukirche and the Denkmalskirche) either side.
# A `tower-stair` climbs from the church to the roof in the +x +z corner tower, whose stage opens onto the roof walk;
# a flight goes on from the roof to the gallery round the drum, inside the colonnade, which visitors walk.
#   Numbers are worked here and written as numbers.
import os, json, math
from kit import parts_build, write_json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
parts, build, add = parts_build()
comp = lambda use, params, at, **kw: {"type": "component", "use": use, "params": params, "at": at, **kw}
Q = math.pi / 2

BW, BL, T, BH = 72.0, 72.0, 2.5, 30.0      # the church: across (x), along (z), walls, the roof's underside
RT = BH + 0.4                              # the roof walk's top (and the body walls' top)
IX, IZ = BW / 2 - T, BL / 2 - T            # its inside, half
TW, TP = 13.0, 0.3                         # the corner towers: square, rising from the ground, standing TP proud of the fronts
TX, TZ = BW / 2 + TP - TW / 2, BL / 2 + TP - TW / 2    # a corner tower's middle (+x +z)
SW = TW - 2 * T                            # its inside (the stair's square in the front east one)
IN = BW / 2 + TP - TW                      # where the towers begin, from the middle (the roof is cut round them)
win1 = {"width": 2.4, "sill": 4.5, "springing": 11.0, "head": {"profile": "semicircular"}}
win2 = {"width": 2.2, "sill": 3.0, "springing": 9.5, "head": {"profile": "semicircular"}}
side = lambda door: [{"h": 15, "openings": {"pattern": "7", "gap": 5.4, **win1, **({"middle": {"width": 4.0, "sill": 0, "springing": 7.0, "glass": False}} if door else {})}},
                     {"openings": {"pattern": "7", "gap": 5.6, **win2}}]
FW, FD = 30.0, 4.0                         # the projecting centre of the front: its width, how far it stands out
fx = [16.0, 22.0]                          # the front's windows either side of the centre
add("body", {"type": "enclosure", "plan": {"rect": [BW, BL]}, "thickness": T, "height": RT,
             "faces": {"0": [{"h": 15, "openings": [{"at": s, "width": 4.0 if s else 5.0, "sill": 0, "springing": 5.5 if s else 7.0, "head": {"profile": "semicircular"}, "glass": False} for s in (-5.5, 0, 5.5)]
                                                     + [{"at": s * x, **win1} for x in fx for s in (-1, 1)]},
                             {"openings": [{"at": 0, "width": 11.0, "sill": 0.6, "springing": 5.5, "head": {"profile": "semicircular"}}] + [{"at": s * x, **win2} for x in fx for s in (-1, 1)]}],
                       "1": side(True), "3": side(True), "2": side(False)},
             # (its COURSES -- code/js/arch/courses.js: the plinth, the floor line between the storeys, the cornice under the parapet --
             #  stopping at the corner towers' sides, which carry their own)
             "courses": {"clear": {str(f): [[0, TW - TP], [L - (TW - TP), L]] for f, L in ((0, BW), (1, BL), (2, BW), (3, BL))}},
             # (and over the floor line a Corinthian order -- code/js/arch/order.js: pilasters on the piers between the upper
             #  windows, sized from the storey, its entablature the crowning cornice)
             "orders": [{"tier": 1, "kind": "corinthian", "ends": False}],
             # (its space, up to the roof's underside: finish.js reads which side of every surface is in from the interiors)
             "interior": BH,
             "at": [[0, 0, 0, 0]], "_about": "the preaching church: two storeys of round-headed windows, the great door behind the portal niche, a door into either wing"})

# ---- inside: the crossing -- four piers, four great arches, the pendentives and their deck
S, PR = 34.0, 3.0                          # the square under the dome, the piers
SPR = BH - S / 2
add("piers", {"type": "box", "width": PR, "length": PR, "height": SPR,
              "at": [[sx * (S / 2 + PR / 2), 0, sz * (S / 2 + PR / 2), 0] for sx in (-1, 1) for sz in (-1, 1)],
              "_about": "the four great piers under the dome"})
add("great arches", {"type": "barrel", "width": S, "length": PR, "springing": SPR, "top": RT, "head": {"profile": "semicircular"},
                     "at": [[0, 0, -S / 2, 0], [0, 0, S / 2 + PR, 0], [-S / 2, 0, 0, Q], [S / 2 + PR, 0, 0, Q]],
                     "_about": "the arches from pier to pier"})
N = 32
add("pendentives", {"type": "pendentives", "span": S, "springing": SPR, "sides": N, "at": [[0, 0, 0, 0]], "deck": {"thickness": 0.4, "out": PR},
                    "_about": "the pendentives, and the roof round the drum's foot"})

# ---- the roof, walked on, round the crossing's deck and between the four corner towers
R0 = S / 2 + PR
add("roof", {"walked": True, "type": "box", "width": 2 * IX, "length": IN - R0, "height": 0.4, "at": [[0, BH, sz * (IN + R0) / 2, 0] for sz in (-1, 1)],
             "_about": "the flat roof, walked on: round the dome's deck, between the corner towers"})
add("roof ends", {"walked": True, "type": "box", "width": 2 * IN, "length": IZ - IN, "height": 0.4, "at": [[0, BH, sz * (IZ + IN) / 2, 0] for sz in (-1, 1)]})
add("roof sides", {"walked": True, "type": "box", "width": IX - R0, "length": 2 * R0, "height": 0.4, "at": [[sx * (IX + R0) / 2, BH, 0, 0] for sx in (-1, 1)]})
add("parapet", {"type": "enclosure", "plan": {"rect": [BW, BL]}, "thickness": 0.6, "height": 1.1, "at": [[0, RT, 0, 0]],
                "_about": "the parapet round the roof walk"})

# ---- the four corner towers, from the ground: open to the church by arches, a floor at the roof's level with doors onto the
# roof walk, windows over it; the front east one holds the stair (`tower-stair`, its turret in the corner toward the church)
TH = 14.0
arch = [{"at": 0, "width": 4.0, "sill": 0, "springing": 6.0, "head": {"profile": "semicircular"}, "glass": False}]
tdoor = [{"at": 0, "width": 1.4, "sill": 0, "springing": 2.4, "head": {"profile": "semicircular"}, "glass": False}]
twin = [{"at": 0, "width": 1.8, "sill": 1.6, "springing": 6.0, "head": {"profile": "semicircular"}}]
lwin = [{"at": 0, "width": 2.2, "sill": 5.0, "springing": 11.0, "head": {"profile": "semicircular"}}]
towers = []
for sx in (-1, 1):
    for sz in (-1, 1):
        inner = {"1" if sx < 0 else "3", "2" if sz > 0 else "0"}   # the faces toward the church (0 +z, 1 +x, 2 -z, 3 -x)
        faces = {str(f): [{"h": RT, "openings": arch if str(f) in inner else lwin}, {"h": 3.2, "openings": tdoor if str(f) in inner else []},
                          {"openings": twin}] for f in range(4)}
        name = "corner tower " + ("front" if sz > 0 else "back") + (" east" if sx > 0 else " west")
        add(name, {"type": "enclosure", "plan": {"rect": [TW, TW]}, "thickness": T, "height": RT + TH, "faces": faces,
                   "courses": {"strings": [15, RT], "skip": sorted(int(f) for f in inner)}, "interior": True,
                   "at": [[sx * TX, 0, sz * TZ, 0]], "_about": "a corner tower from the ground: arches into the church, a door onto the roof walk, windows over"})
        towers.append([sx * TX, sz * TZ])
        if not (sx > 0 and sz > 0):
            add(name + " floor", {"type": "box", "width": SW, "length": SW, "height": 0.4, "at": [[sx * TX, BH, sz * TZ, 0]],
                                  "_about": "the tower's floor at the roof's level, its doors onto the roof walk"})
c = SW / 2 - 2.1 - 0.05
add("roof stair", comp("components/tower-stair", {"W": SW, "H": RT, "tR": 2.1, "tx": -c, "tz": -c}, [[TX, 0, TZ, 0]],
                       _about="the stair in the front east tower: its turret in the corner toward the church, the spiral to the roof's level and the tower's floor round its head"))
HD = 0.6
add("tower heads", {"type": "box", "width": TW, "length": TW, "height": HD, "flatRoof": True,
                    "at": [[x, RT + TH, z, 0] for x, z in towers], "_about": "the slab over each tower, the small dome's floor"})
add("tower domes", comp("components/drum-dome", {"R": 3.6, "dt": 0.6, "H": 6.5, "n": 8, "every": 2, "winW": 1.0, "winSill": 1.0, "winH": 2.8,
                                                 "profile": "pointed", "spread": 0.5, "domeT": 0.3, "colN": 8, "colR": 0.32, "colH": 5.4, "pw": 1.3,
                                                 "lanternR": 1.1, "lanternH": 3.8},
                        [[x, RT + TH + HD, z, 0] for x, z in towers], build=["drum", "drum piers", "peristyle", "peristyle deck", "dome", "lantern"],
                        _about="on each corner tower a copper dome on a colonnaded drum, and its lantern"))

# ---- the great dome: the stylobate over the roof, the drum-dome with its peristyle, the lantern and the cross
SB = 6.0                                   # the stylobate: the drum's own base, only a walk's width round its colonnade
DR, DT, DH, LR, LH = S / 2, 1.5, 23.5, 4.0, 14.0
DA = 6.0                                   # the attic over the peristyle, under the dome: the drum's second, smaller-windowed storey
PW = 1.4                                   # (the columns close against the drum, in the real one's paired rhythm: no broad deck over them)
BR = DR + DT + PW + 2.8                     # (a 2m walk round the outside of the colonnade, at its foot)
add("stylobate", {"walked": True, "type": "ring", "count": N, "rOuter": BR, "rInner": S / 2, "height": SB, "y": BH, "turn": 0.5, "solid": True, "place": [[0, 0, 0, 0]],
                  "_about": "the round base the colonnade stands on: its top is the gallery walked round the drum"})
steps = round((BH + SB - RT) / 0.16)
add("dome well", {"type": "interior", "plan": {"sides": N, "radius": DR + DT / 2}, "height": SB, "at": [[0, BH, 0, 0]],
                  "_about": "the church's space on up through the stylobate, from the pendentives' ring to the drum's (whose space is `drum-dome`'s)"})
add("gallery stair", {"type": "flight", "width": 3.0, "run": 0.3, "rise": 0.16, "base": RT, "top": BH + SB, "landing": 0,
                      "at": [[1.5, 0, BR + steps * 0.3, Q]], "_about": "the flight from the roof walk up onto the gallery round the drum"})
add("dome", comp("components/drum-dome", {"R": DR, "dt": DT, "H": DH, "n": N, "every": 2, "winW": 2.2, "winSill": 4.0, "winH": 9.0,
                                          "profile": "pointed", "spread": 0.7, "domeT": 1.2, "colN": N, "colR": 0.8, "colH": 21.0, "pw": PW,
                                          "attic": "yes", "atticH": DA, "atticWin": 1.8, "lanternR": LR, "lanternH": LH},
                 [[0, BH + SB, 0, 0]], build=["drum", "drum piers", "peristyle", "peristyle deck", "attic", "attic piers", "dome", "ribs", "lantern"],
                 _about="the drum and its peristyle of 32 columns, the windowed attic over them, the copper dome and its ribs, the lantern"))
# ---- the main front: the portal niche in the projecting centre, paired giant columns, the attic, pediment, statues
FZ = BL / 2 + FD
AW, AS = 16.0, 20.0                        # the great arch: its width, its springing: three doors and the great window stand behind it, in the niche
add("frontispiece", {"type": "wall", "width": FW, "thickness": FD, "height": RT,
                     "tiers": [{"h": RT, "openings": [{"at": 0, "width": AW, "sill": 0, "springing": AS, "head": {"profile": "semicircular"}, "glass": False, "surround": {"band": 1.3, "depth": 0.6, "head": False}}]}],
                     "at": [[0, 0, FZ, 0]], "_about": "the projecting centre of the front, the great round-arched portal niche through it"})
CR, CH, EH = 1.05, 22.0, 2.5
for s, n in ((-1, "west"), (1, "east")):
    add("paired columns " + n, {"type": "colonnade", "order": "corinthian", "count": 2, "spacing": 3.0, "columnR": CR, "height": CH, "taper": 0.86,
                                "entablature": {"h": EH, "depth": CR * 2.6}, "at": [[s * 11.0, 0, FZ + CR * 1.3, 0]],
                                "_about": "a pair of giant Corinthian columns beside the portal niche"})
    add("frontispiece cornice " + n, {"type": "box", "width": 15.0 - 8.0, "length": 1.2, "height": 1.3, "at": [[s * 11.5, CH + EH - 1.3, FZ + 0.6, 0]],
                                      "_about": "the order's cornice carried on along the front, to the great arch"})
AH = 5.0
add("attic", {"type": "box", "width": FW, "length": FD, "height": AH, "flatRoof": True, "at": [[0, RT, BL / 2 + FD / 2, 0]],
              "_about": "the attic over the portal"})
add("pediment", {"type": "roof", "form": "gable", "width": 18.0, "length": FD, "pitch": 20, "overhang": 0.3, "at": [[0, RT + AH, BL / 2 + FD / 2, 0]],
                 "_about": "the pediment crowning the attic"})
ped = [[s * x, RT + AH, BL / 2 + FD / 2, 0] for x in (11.8, 14.0) for s in (-1, 1)] + [[s * 11.0, CH + EH, FZ + CR * 1.3, 0] for s in (-1, 1)]
# the statues, each on its pedestal (components/pedestal): the evangelists along the attic, a figure over each pair of columns
for i, (group, seed) in enumerate(((ped[0:2], 21), (ped[2:4], 34), (ped[4:6], 55))):
    add(f"statues {i + 1}", comp("components/pedestal", {"W": 1.0, "L": 1.0, "H": 1.2, "scale": 1.5, "stone": "limestone", "style": "roman", "seed": seed},
                                 group, **({"_about": "statues on pedestals, on the attic and over each pair of columns"} if i == 0 else {})))

# ---- the side wings, lower, against the church's flanks: a door from the church and one from outside
WW, WL, WH, WT = 16.0, 40.0, 14.0, 1.5
wwin = {"width": 2.2, "sill": 2.5, "springing": 8.0, "head": {"profile": "semicircular"}}
for s, n in ((1, "south"), (-1, "north")):
    x0 = s * BW / 2
    add(n + " wing outer wall", {"type": "wall", "width": WL, "thickness": WT, "height": WH,
                                 "openings": {"pattern": "7", "gap": 3.2, **wwin, "middle": {"width": 3.0, "sill": 0, "springing": 5.0, "glass": False}},
                                 "at": [[x0 + s * WW, 0, 0, Q if s > 0 else -Q]], "_about": "the wing's outer wall, a door in its middle"})
    ew = WW - WT
    add(n + " wing end walls", {"type": "wall", "width": ew, "thickness": WT, "height": WH, "openings": {"pattern": "2", "gap": 5.0, **wwin},
                                "at": [[x0 + s * ew / 2, 0, WL / 2, 0], [x0 + s * ew / 2, 0, -WL / 2, math.pi]], "_about": "its front and back walls"})
    add(n + " wing roof", {"type": "box", "width": WW, "length": WL, "height": 0.6, "flatRoof": True, "at": [[x0 + s * WW / 2, WH, 0, 0]],
                           "_about": "the wing's flat roof"})
    add(n + " wing interior", {"type": "interior", "plan": {"rect": [WW + T / 2 - WT / 2, WL - WT]}, "height": WH,
                               "at": [[s * (BW / 2 - T / 2 + (WW + T / 2 - WT / 2) / 2), 0, 0, 0]],
                               **({"_about": "the wing's space: from the church wall's middle to its own walls', up to its roof"} if s > 0 else {})})
    add(n + " wing parapet", {"type": "enclosure", "plan": {"rect": [WW, WL]}, "thickness": 0.5, "height": 1.0, "at": [[x0 + s * WW / 2, WH + 0.6, 0, 0]],
                              "_about": "its parapet"})

# ---- INSIDE, FURNISHED (2026-12-26): giant gilt-capped columns before the piers, the altar under its aedicula at the back,
# the pulpit, the great organ in the west arm, pews. The real plan's apses are not built: ESTIMATED, after its kind
from church import M, dress
from paintkit import add_patterns, R, veins, slab
CH, CR = SPR - 1.6, .62
pc = [(sx * a, sz * b) for sx in (-1, 1) for sz in (-1, 1) for a, b in ((S / 2 - .85, S / 2 + 1.5), (S / 2 + 1.5, S / 2 - .85))]
add("pier columns", {"type": "colonnade", "order": "corinthian", "count": 1, "spacing": 1, "columnR": CR, "height": CH, "at": [[x, 0, z, 0] for x, z in pc], "_about": "giant Corinthian columns before the piers"})
add("pier entablature", {"type": "box", "width": 1.75, "length": 1.75, "height": 1.6, "at": [[x, CH, z, 0] for x, z in pc], "_about": "a block of entablature over each, the arches springing beside it"})
AZ = -IZ + 2.6
al, ag, st = M(), M(), M()
for k in range(5): st.box(-9 + .4 * k, 9 - .4 * k, .15 * k, .15 * (k + 1), -2.6, 5.0 - .4 * k)
al.box(-4.6, 4.6, .75, 2.6, -2.5, -.5).box(-4.2, 4.2, 2.6, 10.6, -2.5, -1.7).box(-4.8, 4.8, 10.6, 11.2, -2.5, -.35).box(-4.9, 4.9, 11.7, 12.0, -2.5, -.2)
al.plate([(-4.9, 12.0), (4.9, 12.0), (0, 14.3)], -2.4, -.5); al.box(-1.9, 1.9, .75, 1.75, .3, 1.5)
ag.box(-4.7, 4.7, 11.2, 11.7, -2.45, -.4).box(-2.1, 2.1, 1.75, 1.9, .2, 1.6)
for x0, x1, y0, y1 in ((-2.5, -2.2, 3.0, 9.6), (2.2, 2.5, 3.0, 9.6), (-2.5, 2.5, 9.6, 9.9), (-2.5, 2.5, 2.7, 3.0)): ag.box(x0, x1, y0, y1, -1.7, -1.5)
ag.box(-.07, .07, 14.3, 16.0, -1.5, -1.36).box(-.5, .5, 15.2, 15.34, -1.5, -1.36)
add("altar steps", st.part(at=[[0, 0, AZ, 0]], walked=True)); add("altar aedicula", al.part(at=[[0, 0, AZ, 0]], _about="the altar and the columned frame over it")); add("altar gilt", ag.part(at=[[0, 0, AZ, 0]]))
add("altar columns", {"type": "colonnade", "order": "corinthian", "count": 1, "spacing": 1, "columnR": .38, "height": 8.0, "at": [[x, 2.6, round(AZ - 1.05, 3), 0] for x in (-3.9, -3.0, 3.0, 3.9)]})
add("altar painting", {"type": "box", "width": 4.4, "length": .08, "height": 6.6, "at": [[0, 3.0, round(AZ - 1.66, 3), 0]], "_about": "the altarpiece"})
add("pulpit", comp("furniture/pulpit", {}, [[12.6, 0, -12.6, round(-math.pi / 4, 6)]], _about="the pulpit by the crossing's pier"))
add("font", comp("furniture/font", {}, [[-10.5, 0, -14.5, 0]]))
add("seating", {"type": "zone", "zone": "seating", "w": 26.0, "d": 24.0, "h": 12, "at": [[0, 0, 5.0, round(Q, 7)]], "_about": "the preaching church's pews"})
add("organ", {"type": "zone", "zone": "organ", "w": 12.0, "d": 3.0, "h": 17.0, "at": [[round(-IX + 2.0, 3), 0, 0, 0]], "_about": "the great organ (Sauer, 1905)"})
DP = ["#e8dcc2", "#cdbb97", "#8a3f38", "#6d2c2a", "#c39a48", "#50665a", "#f2ead8", "#b9a582"]
add_patterns("panels", {
    "dom wall": {"size": [6.4, 15.0], "palette": DP, "ground": 0, "res": 2048, "_about": "a wall of a Wilhelmine church: a dado of green marble, red marble pilasters with gilt capitals, stucco panels, a gilt cornice at each storey",
                 "layers": [veins(0, 7, .5, .35), R(6.4, 1.5, 0, -6.75, 5), R(6.4, .16, 0, -5.95, 6), *slab(.7, 11.0, -2.85, -.4, 2, 3, .9, .7, edge=6, t=.07), R(1.0, .8, -2.85, 5.5, 4), R(1.0, .35, -2.85, -5.7, 6),
                            *slab(4.2, 6.0, .35, -1.9, 6, 7, .5, .5, edge=4, t=.08), *slab(3.6, 5.4, .35, -1.9, 2, 3, .5, .6, edge=6, t=.05), *slab(4.2, 2.8, .35, 3.2, 6, 1, .5, .5, edge=4, t=.08),
                            {"shape": "petals", "n": 8, "r": .8, "inner": .1, "w": .3, "fill": 4, "at": [.35, 3.2]}, {"shape": "circle", "r": .2, "fill": 2, "at": [.35, 3.2]}, R(6.4, .5, 0, 6.35, 6), R(6.4, .14, 0, 6.75, 4), R(6.4, .5, 0, 7.15, 1), *[R(.2, .22, k * .4 - 3.0, 6.98, 6) for k in range(16)]]},
    "dom altarpiece": {"size": [4.4, 6.6], "palette": ["#2c3a52", "#b98f3f", "#d8b98f", "#7d2f2b", "#e9dfc6", "#4a5a44", "#54402c", "#9fb0bd"], "ground": 0, "res": 1024, "_about": "an altarpiece: Christ standing in light between two kneeling figures (the kind, no one painting)",
                       "layers": [{"shape": "ellipse", "rx": 2.0, "ry": 2.7, "at": [0, .6], "fill": 7}, {"shape": "ellipse", "rx": 1.4, "ry": 2.1, "at": [0, .7], "fill": 1}, {"shape": "ellipse", "rx": .95, "ry": 1.6, "at": [0, .8], "fill": 4}, R(4.4, 1.3, 0, -2.65, 5),
                                  {"shape": "points", "points": [[-.62, -2.1], [.62, -2.1], [.42, 1.0], [.3, 1.5], [-.3, 1.5], [-.42, 1.0]], "fill": 3}, {"shape": "points", "points": [[-.3, -2.1], [.35, -2.1], [.2, 1.45], [-.15, 1.45]], "fill": 4}, {"shape": "circle", "r": .27, "at": [0, 1.8], "fill": 2}, {"shape": "circle", "r": .42, "line": .05, "at": [0, 1.85], "stroke": 1},
                                  *[q for s in (-1, 1) for q in ({"shape": "points", "points": [[s * .95, -2.6], [s * 1.9, -2.6], [s * 1.75, -1.2], [s * 1.3, -.7], [s * 1.0, -1.2]], "fill": 5 if s > 0 else 0}, {"shape": "circle", "r": .2, "at": [s * 1.3, -.45], "fill": 2})]]}})
dress("berliner-dom", [
    {"parts": ["altar painting"], "pattern": "panels/dom altarpiece", "align": "part", "_about": "INSIDE: the altarpiece"},
    {"parts": ["altar gilt", "pier columns capitals", "altar columns capitals", "pier columns bases", "altar columns bases", "pier columns abaci", "altar columns abaci"], "pattern": "roofs/gold leaf", "_about": "gilt"},
    {"parts": ["pier columns shafts", "altar columns shafts"], "pattern": "stone/marble", "palette": ["#7d3a34", "#6a2e2a", "#8f4a42", "#c9b3a0"], "_about": "red marble"},
    {"parts": ["pulpit sounding board", "font cover"], "color": "#4f3420", "accent": "#b48a3c", "pat": "wood"},
    {"parts": ["altar aedicula", "altar steps", "pier entablature", "pulpit stone", "font stone"], "pattern": "stone/marble", "palette": "carrara"},
    {"parts": ["pendentives", "great arches"], "side": "in", "pattern": "painted/gold mosaic", "_about": "mosaic on the pendentives and arches"},
    {"surface": "ceiling", "side": "in", "pattern": "stone/stucco lines", "palette": ["#eee4cd", "#d9cba9", "#c39a48", "#cbbd9c"], "_about": "the flat ceilings of the arms"},
    {"parts": ["body", "piers", *[f"corner tower {u} {v}" for u in ("front", "back") for v in ("east", "west")]], "surface": "wall", "side": "in", "pattern": "panels/dom wall", "align": "part", "_about": "the walls, storey by storey"},
    {"surface": "floor", "side": "in", "pattern": "floors/octagon and dot", "palette": ["#d9cfba", "#6d3a34", "#efe7d6", "#4b5a52"]}])

doc = {"name": "Berliner Dom",
       "_about": "BERLINER DOM, Berlin (1894-1905), neo-Renaissance/Baroque Revival, from components: the square preaching church under a flat roof walked on; inside, four piers and great arches carrying pendentives; over the roof a round stylobate, and on it the `drum-dome` -- a PERISTYLE of 32 columns round the tall drum, the green copper dome with its ribs, the lantern and the cross (~97m); four corner tower stages on the roof, each under a small copper dome on a colonnaded drum; the Lustgarten front with its deep round-arched portal niche between paired giant Corinthian columns, the attic, pediment and statues; the lower side wings. A `tower-stair` in the +x +z corner tower climbs to the roof, and a flight on to the gallery round the drum.",
       "params": {"detail": 4}, "base": {"height": 0.8, "steps": 4, "stepOut": 0.5, "margin": 4}, "railing": {"type": "balusters"}, "build": build, "parts": parts}
write_json("assets/architecture/berliner-dom.json", doc, indent=2)
