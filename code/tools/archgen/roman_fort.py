#!/usr/bin/env python3
"""THE ROMAN FORT (of the Saalburg's type, upper Germany, about 220): assets/architecture/roman-fort.json.

MEASURED (the Saalburg, a cohort's stone fort on the limes): 147 by 221 m over the walls, rounded corners, a wall 4.8 m high with an earth bank behind it, two V ditches, four gates between
square towers, the front gate with two passages; in the middle the principia, 41 by 58 m, its drill hall lying across the front, a court with a portico, the apsed shrine of the standards behind;
the granary with its raised floor and buttresses by the front road, the commander's house on the other side, barracks of ten bays with a porch. ESTIMATED: what stood in the
ranges where only posts were found, the heights, the roofs. LEFT OUT: the bath and the village outside the walls.

x east, z south (the front gate), metres.
    python3 code/tools/archgen/roman_fort.py
"""
import math
from ancient import Blockwork, PI, Place, Q
from kit import Doc, op, r4
from meshkit import Mesh
from monument import heightfield, lines

SEMI = {"profile": "semicircular"}
WALK = 3.6                                                                       # the wall walk over the ground


def along(path, section, M=None):
    """a section [(out, y) ...] led along a path [(x, z, nx, nz) ...], n the way out"""
    return (M or Mesh()).rings([[(x + nx * v, y, z + nz * v) for v, y in section] for x, z, nx, nz in path])


def merlons(path, step=3.0, back=.275):
    """places for merlons along a path, turned with it"""
    out = []
    for (x0, z0, a, b), (x1, z1, c, d) in zip(path, path[1:]):
        L = math.dist((x0, z0), (x1, z1)); n = int(L / step + .5)
        for i in range(n): t = (i + .5) / n; out.append((x0 + (x1 - x0) * t - (a + c) / 2 * back, z0 + (z1 - z0) * t - (b + d) / 2 * back, math.atan2(a + c, b + d)))
    return out


def stand(K, n, places):
    """the parts set down since part n, which stand about the middle, put at each of the places (x, z, yaw)"""
    for p in list(K.D.parts.values())[n:]:
        p["at"] = [[r4(X + x * math.cos(w) + z * math.sin(w)), y, r4(Z - x * math.sin(w) + z * math.cos(w)), r4(a + w)] for X, Z, w in places for x, y, z, a in p["at"]]


def gate(T, nm, n, w=2.8, about=None, walk=WALK):
    """a gate between two square towers in the frame T (+z the field, z 0 the wall's face): n passages w wide; returns its half width"""
    c = n * w / 2 + (n - 1) * .55 + .7; W, z0, z1, top = 5.6, -5.4, 1.0, walk + 3.9; deck = walk + .6; A = c + W
    S = Blockwork()
    for s in (-1, 1):
        q = lambda a, b: sorted((s * (c + a), s * (c + b)))                       # (a, b from the passage's side out)
        S.add(*q(0, W), z0, z1, -1, top + .95); S.cut(*q(.5, W - .5), z0 + .5, z1 - .5, top, top + 2)
        for lo, hi in ((.08, walk - .25), (walk, top - .25)): S.cut(*q(.9, W - .9), z0 + .9, z1 - .9, lo, hi)
        S.cut(*q(W / 2 - .5, W / 2 + .5), z0 - 1, z0 + 1, .08, 2.15)                # the door to the fort
        S.cut(*q(W - 1, W + 1), -4.02, -3.08, walk, walk + 2.05); S.cut(*q(-1, 1), -4.02, -3.08, deck, deck + 2.05)   # the doors to the wall and to the deck over the way
        for k in (1, 2): S.add(*q(.9, 1.8 - .3 * k), -4.02, -3.08, walk, walk + .2 * k)
        S.cut(*q(W - 2.2, W - .9), -3.1, -.97, walk - .3, walk + .01); S.cut(*q(.9, 2.2), -4.07, -1.8, top - .3, top + .01)          # the wells of the two ladders
        for u in (1.5, W - 1.5): S.cut(*q(u - .3, u + .3), z1 - 1, z1 + 1, walk + 1.1, walk + 2.3)
        S.cut(*q(W / 2 - .3, W / 2 + .3), z0 - 1, z0 + 1, walk + 1.1, walk + 2.3)
        for u in (.55, W / 2, W - .55): S.add(*q(u - .55, u + .55), z1 - .5, z1, top + .9, top + 1.7); S.add(*q(u - .55, u + .55), z0, z0 + .5, top + .9, top + 1.7)
        for z in (-3.1, -1.3): S.add(*q(W - .5, W), z - .55, z + .55, top + .9, top + 1.7); S.add(*q(0, .5), z - .55, z + .55, top + .9, top + 1.7)
    T.add(f"{nm} towers", S.part(walked=True, at=[T.at(0, 0, 0)]), about)
    xs = [(i - (n - 1) / 2) * (w + 1.1) for i in range(n)]
    T.wall(f"{nm} passage", (-c, -2.0), (c, -2.0), 5.2, -.3, deck, [op(x, w, .38, walk - .8 - w / 2 + .3, SEMI, glass=False) for x in xs], None, walked=True)
    for z, k in ((.35, 1), (-4.35, 2)): T.blocks(f"{nm} parapet {k}", 2 * c, .5, 1.0, [(0, deck, z)])
    m = round(2 * c / 2.4); T.blocks(f"{nm} merlons", 1.2, .5, .8, [((i - (m - 1) / 2) * 2 * c / m, deck + 1.0, .35) for i in range(m)])
    for s in (-1, 1):
        T.ladder(f"{nm} ladder {'we'[s > 0]}", (s * (c + W - 1.35), -4.25), (s * (c + W - 1.35), 9), .08, walk, w=.85); T.ladder(f"{nm} upper ladder {'we'[s > 0]}", (s * (c + 1.35), -.35), (s * (c + 1.35), -9), walk, top, w=.85)
    T.blocks(f"{nm} leaves", .12, w / 2 - .08, walk - 1.6, [(x + s * (w / 2 - .09), .1, -3.6 + .1) for x in xs for s in (-1, 1)], "the oak leaves, standing open" if about else None, "oak")
    for s in (-1, 1): T.room(f"{nm} tower room {'we'[s > 0]}", tuple(sorted((s * (c + .9), s * (c + W - .9)))[:1]) + (z0 + .9,) + tuple(sorted((s * (c + .9), s * (c + W - .9)))[1:]) + (z1 - .9,), .08, top - .4)
    return A


def barrack(K, nm, n, places, about=None, bay=3.6, D=7.6, end=7.2, h=2.9):
    """a barrack of n bays of two rooms, an officer's end house and a porch to +z, put at each of the places"""
    k0 = len(K.D.parts); L = n * bay + end; x0 = -L / 2; x1 = L / 2; e = x1 - end; zf, zm, zb = D / 2 - 1.0, .9, -D / 2 - 1.0; t = .3; G = .16
    S = Blockwork()
    for z in (zf, zb): S.line((x0, z), (x1, z), t, -.2, h)
    S.line((x0, zm), (e, zm), .2, -.2, h); S.line((e, zm - 1.4), (x1, zm - 1.4), .2, -.2, h)
    for i in range(n + 2): x = x1 if i > n else x0 + bay * i; S.line((x, zb), (x, zf), t if i in (0, n, n + 1) else .2, -.2, h)
    for i in range(n): x = x0 + bay * (i + .5); S.way(x + .7, zf, .95, G, G + 2.1); S.way(x + .7, zm, .9, G, G + 2.05); S.way(x - .8, zf, .5, 1.4, 2.0); S.way(x, zb, .5, 1.9, 2.4)
    S.way(e + 2, zf, 1.0, G, G + 2.1); S.way(e + 4, zm - 1.4, .9, G, G + 2.05); S.way(e + 5, zf, .7, 1.2, 2.1); S.way(e + 2, zb, .7, 1.2, 2.1)
    K.mesh(f"{nm} walls", S, about=about, role="daub")
    K.blocks(f"{nm} floor", L + .6, D + 2.4, G + .2, [(0, -.2, .1)], role="earth", walked=True)
    K.gable(f"{nm} roof", (x0, (zf + zb) / 2), (x1, (zf + zb) / 2), D + .3, h, 26, role="shingle"); K.shed(f"{nm} porch roof", (x1 + .2, zf + .3), (x0 - .2, zf + .3), 1.75, h - .75, h - .12, role="shingle", shell=.1)
    m = n + 3; K.blocks(f"{nm} porch posts", .18, .18, h - .9, [(x0 + .2 + (L - .4) * i / (m - 1), G, zf + 1.65) for i in range(m)], role="oak"); K.blocks(f"{nm} porch beam", L, .18, .2, [(0, G + h - .98, zf + 1.65)], role="oak")
    K.blocks(f"{nm} beds", .85, 1.9, .42, [(x0 + bay * i + .68 + .95 * j, G, zb + 1.15) for i in range(n) for j in (0, 1)], "beds of boards and straw, eight men to a bay" if about else None, "oak"); K.blocks(f"{nm} hearths", .8, .8, .2, [(x0 + bay * (i + 1) - .7, G, zb + .65) for i in range(n)], role="stone")
    K.room(f"{nm} rooms", (x0 + t, zb + t / 2, x1 - t, zf - t / 2), G, h); stand(K, k0, places)


def fort():
    K = Place(Doc()); HX, HZ, R, ZV, E = 73.5, 110.5, 12.0, 36.0, 18.0
    # ------------------------------------------------------------------------- the ground and the two ditches
    GATES = [("front gate", 0, HZ, 0, 2), ("east gate", HX, ZV, Q, 1), ("rear gate", 0, -HZ, PI, 1), ("west gate", -HX, ZV, -Q, 1)]
    def out(x, z): a, b = abs(x) - HX + R, abs(z) - HZ + R; return math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) - R
    def land(x, z):
        v = out(x, z); u = abs(x) if abs(z) > HZ - 1 else abs(z - ZV) if abs(x) > HX - 1 else 99
        y = -max(0, 2.6 - abs(v - 5.2) * .7, 2.1 - abs(v - 12.8) * .62); return .05 + y * max(0, min(1, (u - 5) / 2.5))
    def rim(H, *gates): return sorted({r4(s * v) for s in (-1, 1) for v in (H - R, H - R * .8, H - R * .6, H - R * .4, H - R * .2, H - 1.9, H - .5, H + 1.5, H + 3.3, H + 5.2, H + 7.1, H + 8.9, H + 9.5, H + 11.1, H + 12.8, H + 14.5, H + 16.2, H + E)} | {r4(g + d) for g in gates for d in (-15, -7.5, -5, 0, 5, 7.5, 15)} | {r4(v) for v in lines(-H + R, H - R, 14)})
    K.add("field", heightfield(rim(HX, 0), rim(HZ, ZV), land, lambda x, z: out(x, z) < -1.1), "the two DITCHES, cut to a V, and the strip before the wall", "grass")
    arc = lambda r, n=6: [(sx * (HX - R) + r * math.sin(a), sz * (HZ - R) + r * math.cos(a)) for sx, sz, o in ((1, 1, 0), (1, -1, Q), (-1, -1, PI), (-1, 1, PI + Q)) for a in (o + Q * i / n for i in range(n + 1))]
    K.mass("ground", arc(R - .5), -.5, .08, "the ground inside", "earth", walked=True)
    # ------------------------------------------------------------------------- the wall, its bank and the gates
    half = {}
    for nm, x, z, yaw, n in GATES: half[nm] = gate(K.turned(x, z, yaw), nm, n, about="THE FRONT GATE, the porta praetoria, two ways through between its towers" if n == 2 else None)
    cor = lambda sx, sz: [(sx * (HX - R + R * math.sin(a)), sz * (HZ - R + R * math.cos(a)), sx * math.sin(a), sz * math.cos(a)) for a in (Q * i / 8 for i in range(9))]
    runs = []
    for sx, g in ((1, "east gate"), (-1, "west gate")):
        runs.append([(sx * (half["front gate"] - .1), HZ, 0, 1)] + cor(sx, 1) + [(sx * HX, ZV + half[g] - .1, sx, 0)]); runs.append([(sx * (half["rear gate"] - .1), -HZ, 0, -1)] + cor(sx, -1) + [(sx * HX, ZV - half[g] + .1, sx, 0)])
    for k, r in enumerate(runs):
        r = r if (k in (1, 2)) else r[::-1]
        along_w = along(r, [(0, -1), (0, WALK + 1), (-.55, WALK + 1), (-.55, WALK), (-1, WALK), (-1, -1)]); bank = along(r, [(-1, -.3), (-1, WALK), (-4.2, WALK), (-8.0, .05), (-8.0, -.3)])
        K.mesh(f"wall {k + 1}", along_w, about="THE WALL, mortared stone, once plastered white with red lines for joints" if not k else None, walked=True); K.mesh(f"bank {k + 1}", bank, about="the earth bank behind it, its top the walk" if not k else None, role="grass", walked=True)
    K.blocks("merlons", 1.5, .55, .8, [(x, WALK + 1, z, w) for r in runs for x, z, w in merlons(r)])
    for nm, x, z, yaw, n in GATES:
        T = K.turned(x, z, yaw)
        for s in (-1, 1): T.flight(f"{nm} bank steps {'we'[s > 0]}", (s * (half[nm] + 7), -9.55), (s * (half[nm] + 7), 0), 2.0, .08, WALK + .02, run=.285, rise=.19, role="logs", railing=False)
    # ------------------------------------------------------------------------- the roads
    road = lambda nm, r, ab=None, top=.13: K.ground(nm, r, ab, "gravel", top=top, foot=-.2)
    road("main road", (-HX + .6, ZV - 4, HX - .6, ZV + 4), "THE VIA PRINCIPALIS, from side gate to side gate before the headquarters"); road("front road", (-4, ZV + 4, 4, HZ - .6), "the via praetoria, to the front gate"); road("rear road", (-4, -HZ + .6, 4, -29.5))
    # ------------------------------------------------------------------------- THE HEADQUARTERS
    G = .3; S = Blockwork(); HH = 8.2
    S.line((-20, 31), (20, 31), .9, -.3, HH); S.line((-20, 19.5), (20, 19.5), .9, -.3, HH)
    for s in (-1, 1): S.line((s * 20, 19.5), (s * 20, 31), .9, -.3, HH); S.line((s * 20.2, -23.5), (s * 20.2, 19.05), .7, -.3, 3.6); S.line((s * 15.3, -12), (s * 15.3, 19.05), .5, -.3, 3.6)
    S.line((-20.2, -23.5), (20.2, -23.5), .7, -.3, 3.6); S.line((-20.2, -12), (20.2, -12), .6, -.3, 3.6)
    for s in (-1, 1):
        for x in (4.4, 10): S.line((s * x, -23.5), (s * x, -12), .5, -.3, 3.6)
        S.way(s * 20, 25.2, 3.4, G, 4.2, "z"); S.way(s * 13, 31, 2.2, G, 3.4); S.way(s * 14, 19.5, 2.0, G, 2.9)
        for x in (6, 12, 17): S.way(s * x, 31, 1.3, 5.2, 7.2); S.way(s * x, 19.5, 1.3, 6.1, 7.4)
        for x in (7.2, 12.8): S.way(s * x, -12, 1.3, G, 2.5); S.way(s * x, -23.5, .8, 1.7, 2.8)
        for z in (-4.2, 1.2, 6.6): S.line((s * 15.5, z), (s * 20, z), .4, -.3, 3.6)
        for z in (-8, -1.5, 3.9, 12.5): S.way(s * 15.3, z, 1.3, G, 2.5, "z"); S.way(s * 20.2, z, .8, 1.7, 2.8, "z")
    S.way(0, 31, 4.2, G, 5.0); S.way(0, 19.5, 4.2, G, 4.4); S.way(0, -12, 5.2, G, 3.4); S.cut(-3.3, 3.3, -24, -23, G + .6, 3.5)
    K.add("headquarters", S.part(), "THE HEADQUARTERS, the principia: the drill hall in front, the court behind it, armouries along its sides, offices and the shrine at the back", "plaster")
    K.ground("headquarters floor", (-20.6, -24, 20.6, 31.6), None, "paving", top=G, holes=[(-11.6, -8.2, 11.6, 18.9)]); K.ground("court", (-11.6, -8.2, 11.6, 18.9), "the court, where orders were given out", "gravel", top=.22)
    K.blocks("front step", 5.2, .34, .24, [(0, -.02, 31.75)], role="paving", walked=True)
    K.blocks("side steps", .34, 3.6, .22, [(s * 20.77, -.02, 25.2) for s in (-1, 1)], role="paving", walked=True)
    K.gable("drill hall roof", (-20.3, 25.25), (20.3, 25.25), 12.4, HH, 27, "the roof of the drill hall, forty metres by eleven: under it the cohort drilled in the rain", "tile", over=.5)
    K.blocks("drill hall ties", .3, 11, .35, [(-16 + 4 * i, HH - .5, 25.25) for i in range(9)], role="oak")
    for s in (-1, 1): K.gable(f"side range roof {'we'[s > 0]}", (s * 16.1, -14), (s * 16.1, 19.0), 9.0, 3.6, 22, role="tile", over=.3)
    K.gable("rear range roof", (-20.5, -16), (20.5, -16), 15.8, 3.6, 22, role="tile", over=.3)
    col = [(s * 12, z) for s in (-1, 1) for z in (-5.2, -1.6, 2.0, 5.6, 9.2, 12.8, 16.4)] + [(-12 + 4 * i, -8.6) for i in range(7)]
    K.blocks("column feet", .56, .56, .24, [(x, G, z) for x, z in col]); K.add("court columns", {"type": "column", "radius": .2, "height": 2.78, "sides": 12, "taper": .88, "at": [K.at(x, G + .22, z) for x, z in col]}, "the portico's columns", "stone"); K.blocks("column heads", .56, .56, .18, [(x, G + 2.98, z) for x, z in col])
    for s in (-1, 1): K.blocks(f"portico beam {'we'[s > 0]}", .34, 27.6, .2, [(s * 12, 3.44, 5.2)], role="oak")
    K.blocks("portico beam", 24.3, .34, .2, [(0, 3.44, -8.6)], role="oak")
    arc2 = lambda r, a=PI: [(r * math.cos(a * i / 10), -23.5 - r * math.sin(a * i / 10)) for i in range(11)]
    K.mass("shrine apse", arc2(4.3) + arc2(3.5)[::-1], -.3, 3.9, "THE SHRINE OF THE STANDARDS, its apse behind the rear wall", "plaster"); K.mass("shrine dais", arc2(3.55), -.2, G + .6, role="stone", walked=True)
    K.mesh("shrine roof", Mesh().rings([[(x, 3.9, z) for x, z in arc2(4.6)], [(.06 * x, 5.4, -23.45 + .06 * (z + 23.45)) for x, z in arc2(4.6)]]), role="tile"); K.blocks("shrine steps", 5.0, .32, .2, [(0, G, -22.55), ], role="stone", walked=True); K.blocks("shrine steps 2", 5.0, .5, .4, [(0, G, -22.96)], role="stone", walked=True)
    sx = (-2.1, -1.4, -.7, .7, 1.4, 2.1); y = G + .6
    K.rounds("standard poles", .03, 2.6, [(x, y, -25.6 + .12 * abs(x)) for x in sx], "the standards of the cohort, sacred to it", "oak", sides=6); K.mesh("standard discs", Mesh().plate([(.17 * math.cos(2 * PI * i / 12), .17 * math.sin(2 * PI * i / 12)) for i in range(12)], -.05, .05), [(x, y + h, -25.6 + .12 * abs(x)) for x in sx for h in (1.1, 1.5, 1.9)], role="gold"); K.blocks("standard banners", .5, .04, .5, [(x, y + 2.15, -25.6 + .12 * abs(x)) for x in sx[1::3]], role="red")
    K.mesh("emperor's base", Mesh().box(0, 0, .8, .8, 0, 1.0), [(0, y, -25.9)]); E_ = Mesh().lathe([(.2, 0), (.26, .5), (.2, .95), (.25, 1.35), (.09, 1.5), (.08, 1.55)], 12).lathe([(.05, 1.52), (.11, 1.62), (.1, 1.76), (0, 1.84)], 10); K.mesh("emperor", E_.box(.3, .1, .11, .11, .85, 1.35), [(0, y + 1.0, -25.9)], "the emperor's image", "gold")
    K.mesh("court altar", Mesh().box(0, 0, 1.0, .8, 0, .2).box(0, 0, .75, .6, .2, 1.0).box(0, 0, .95, .78, 1.0, 1.2), [(0, .22, 3)], "an altar to Jupiter"); K.rounds("well kerb", .95, .8, [(7, .2, 10), (-9, .08, -33.5), (10, .08, 99)], "a well", sides=14); K.rounds("well water", .7, .04, [(7, 1.0, 10), (-9, .88, -33.5), (10, .88, 99)], role="dark", sides=14)
    for k, (a, b, c, d, h) in enumerate(((-19.5, 20, 19.5, 30.5, HH), (-4.1, -23, 4.1, -12.3, 3.2), *((s * 15 - 4.5, -23, s * 15 + 4.5, -12.3, 3.2) for s in (-1, 1)), *((min(s * 15.6, s * 19.8), -11.7, max(s * 15.6, s * 19.8), 19, 3.2) for s in (-1, 1)))): K.room(f"headquarters room {k + 1}", (a, b, c, d), G, h)
    K.blocks("weapon racks", .5, 3.4, 1.5, [(s * 19.55, G, z) for s in (-1, 1) for z in (-1.5, 9.5, 15.5)], "racks in the armoury", "oak"); K.thing("desks", "items/furniture/roman-table", (-7.2, G, -18), (7.2, G, -18), (-14, G, -18), (14, G, -18))
    # ------------------------------------------------------------------------- THE GRANARY
    S = Blockwork(); F = 1.1; Z0, Z1 = 46.0, 73.0; X = (-29.5, -20.5, -11.5)
    for x in X: S.line((x, Z0), (x, Z1), 1.0, -.3, 5.2)
    for z in (Z0, Z1): S.line((X[0], z), (X[2], z), 1.0, -.3, 5.2)
    for x, s in ((X[0], -1), (X[2], 1)):
        for i in range(8): z = Z0 + .2 + 3.77 * i; S.add(x + s * .4, x + s * 1.3, z - .4, z + .4, -.3, 4.0)
        for i in range(7): z = Z0 + 2.1 + 3.77 * i; S.way(x, z, .22, .3, .9, "z"); S.way(x, z, .3, 3.5, 4.3, "z")
    for x in (-25, -16): S.way(x, Z0, 2.0, F - .3, F + 2.5)
    K.blocks("granary floor", 8.04, Z1 - Z0 - .96, F + .2, [(x, -.2, (Z0 + Z1) / 2) for x in (-25, -16)], role="paving", walked=True); K.blocks("granary sills", 1.98, 1.02, .3, [(x, F - .3, Z0) for x in (-25, -16)], role="paving", walked=True)
    K.add("granary", S.part(), "THE GRANARY: thick walls with buttresses against the push of the grain, the floor raised so that air passes under it", "stone")
    K.blocks("granary platform", 19, 3.2, F + .2, [(-20.5, -.2, Z0 - 2.1)], "the loading platform", "stone", walked=True)
    for x in (-25, -16): K.flight(f"granary steps {1 if x < -20 else 2}", (x, Z0 - 5.55), (x, Z0), 2.4, .08, F, run=.3, rise=.172, railing=False)
    for k, x in enumerate((-25, -16)): K.gable(f"granary roof {k + 1}", (x, Z0 - .5), (x, Z1 + .5), 9.0, 5.2, 27, role="tile", over=.35); K.room(f"granary hall {k + 1}", (x - 4, Z0 + .5, x + 4, Z1 - .5), F, 4.1)
    K.blocks("grain bins", 2.4, 3.4, 1.5, [(x + s * 2.7, F, Z0 + 6 + 3.9 * i) for x in (-25, -16) for s in (-1, 1) for i in range(5)], "bins for a year's wheat and barley", "oak"); K.blocks("grain", 2.1, 3.1, .06, [(x + s * 2.7, F + 1.5, Z0 + 6 + 3.9 * i) for x in (-25, -16) for s in (-1, 1) for i in range(5)], role="wheat")
    K.thing("sacks", "items/tools/sack-standing", *[(x + d, F, Z0 + 2 + .6 * (i % 2)) for x in (-25, -16) for i, d in enumerate((-3.1, -2.5, 2.4, 3.0))], (-28.5, F, Z0 - 1.3), (-27.9, F, Z0 - 1.2)); K.thing("amphorae", "items/tools/transport-amphora", (-13.2, F, Z0 - 1.0), (-12.7, F, Z0 - 1.1))
    # ------------------------------------------------------------------------- THE COMMANDER'S HOUSE, the workshop, the barracks
    S = Blockwork(); A, B, C, D = -65, -33, -22, 22; d = 7.0; h = 3.4; g = .25
    for x in (A, B): S.line((x, C), (x, D), .6, -.3, h)
    for z in (C, D): S.line((A, z), (B, z), .6, -.3, h)
    for x in (A + d, B - d): S.line((x, C + d), (x, D - d), .45, -.3, h)
    for z in (C + d, D - d): S.line((A, z), (B, z), .45, -.3, h)
    for z in (-7, 0, 7):
        for x, s in ((A, 1), (B - d, 1)): S.line((x, z), (x + d, z), .35, -.3, h)
    for x in (-54, -44):
        for z in (C, D - d): S.line((x, z), (x, z + d), .35, -.3, h)
    for z in (-11, -3.5, 3.5, 11): S.way(A + d, z, 1.1, g, 2.4, "z"); S.way(A, z, .8, 1.5, 2.6, "z"); S.way(B, z, .8, 1.5, 2.6, "z"); S.way(B - d, z, 1.1, g, 2.4, "z")
    for x in (-49,): S.way(x, C + d, 2.4, g, 2.6); S.way(x, D - d, 2.4, g, 2.6); S.way(x, C, 1.2, 1.3, 2.6)
    for x in (-61, -38): S.way(x, C, .8, 1.5, 2.6); S.way(x, D, .8, 1.5, 2.6)
    for x in (-54, -44): S.way(x, C + d / 2, 1.1, g, 2.4, "z"); S.way(x, D - d / 2, 1.1, g, 2.4, "z")
    S.way(-49, D, 2.2, g, 2.8)
    K.add("commander's house", S.part(), "THE COMMANDER'S HOUSE, the praetorium, where he lived with his family round a garden court as at home in the south", "plaster"); K.ground("commander's floor", (A - .2, C - .2, B + .2, D + .2), None, "paving", top=g, holes=[(A + d + .2, C + d + .2, B - d - .2, D - d - .2)]); K.ground("garden court", (A + d + .2, C + d + .2, B - d - .2, D - d - .2), None, "grass", top=.16)
    for k, (a, b) in enumerate((((A + d / 2, C - .3), (A + d / 2, D + .3)), ((B - d / 2, C - .3), (B - d / 2, D + .3)), ((A - .3, C + d / 2), (B + .3, C + d / 2)), ((A - .3, D - d / 2), (B + .3, D - d / 2)))): K.gable(f"commander's roof {k + 1}", a, b, d + .7, h, 25 if k < 2 else 24.6, role="tile", over=.35)
    for k, r in enumerate(((A + .3, C + .3, A + d - .25, D - .3), (B - d + .25, C + .3, B - .3, D - .3), (A + d + .25, C + .3, B - d - .25, C + d - .25), (A + d + .25, D - d + .25, B - d - .25, D - .3))): K.room(f"commander's rooms {k + 1}", r, g, h)
    K.blocks("garden pool", 3, 6, .4, [(-49, -.1, 0)]); K.D.add("garden water", {"type": "marker", "role": "flow", "at": [K.at(-49, .33, 0)], "data": {"kind": "sheet", "r": 1.25, "h": 2.75}}); K.thing("couches", "items/furniture/roman-couch", (-47, g, 19), (-51, g, 19.6)); K.thing("tables", "items/furniture/roman-table", (-49, g, 19.2), (-36.5, g, 10.5))
    WR = (30, -20, 62, -6); K.house("workshop", WR, -.2, 4.0, .6, doors=[(0, 38, 3, 3.2), (0, 54, 3, 3.2), (3, -13, 1.2, 2.4)], wins=[(2, x, 1.0, 1.8, 3.0) for x in (35, 42, 49, 56)], role="plaster", about="THE WORKSHOP, where arms and tools were mended"); K.ground("workshop floor", (30.2, -19.8, 61.8, -6.1), None, "earth", top=.15); K.gable("workshop roof", (30, -13), (62, -13), 14.3, 3.8, 24, role="tile"); K.room("workshop room", (30.6, -19.4, 61.4, -6.6), .15, 3.7)
    K.blocks("workshop posts", .28, .28, 3.9, [(x, .1, -13) for x in (36, 42, 48, 54)], role="oak"); K.blocks("forge", 1.6, 1.2, .8, [(46, .1, -18.4)]); K.fire("forge fire", (46, .92, -18.4), r=.25, h=.3); K.thing("anvil", "items/furniture/anvil", (46, .15, -16.6)); K.thing("workbench", "items/furniture/workbench", (35, .15, -18.4), (55, .15, -18.4)); K.thing("catapults", "items/siege/ballista", (37, .08, 4, 0), (44, .08, 4, 0))
    row = [(s * 29.5, z, 0) for s in (-1, 1) for z in (-46, -64, -82)] + [(x, 70, Q) for x in (18, 37)] + [(-46, 70, -Q)]
    barrack(K, "barrack", 10, row, "THE BARRACKS, ten bays of two rooms, arms in front and beds behind, the centurion's house at the end")
    K.rounds("ovens", 1.0, .9, [(s * 63.5, .08, z) for s in (-1, 1) for z in (-70, -40)], "bread ovens along the bank", "daub", sides=14); K.blocks("oven mouths", .5, .5, .45, [(s * 62.65, .1, z) for s in (-1, 1) for z in (-70, -40)], role="dark")
    K.spots("guards", (3.9, .13, HZ + 3, 0), (-3.9, .13, HZ + 3, 0), (HX + 3, .06, ZV + 2.6, Q), (0, 4.2, HZ - 1, 0), (-2.9, G, 32.6, 0), pose="stand"); K.spots("soldiers", (1.5, .22, 6, PI), (-5, .22, 8, 1), (22, .13, 38, 1), (10, .1, -74, 0), (-16, F, Z0 - 2, PI), pose="stand")
    K.write("roman-fort", "Roman Fort (Saalburg type)", era="90-260", region="Roman Empire (the Rhine and Danube frontier)", railing=False, site={"dig": [[-HX - E, HZ - R, HX + E, HZ + E], [-HX - E, -HZ - E, HX + E, -HZ + R], [-HX - E, -HZ + R, -HX + R, HZ - R], [HX - R, -HZ + R, HX + E, HZ - R]]},
            about=("A ROMAN COHORT'S FORT on the frontier, about 220, after the Saalburg in the Taunus hills, which was dug up and built again on its own foundations about 1900. Five hundred men held it, each fort laid out to one scheme so that a soldier from Syria found his way in Britain: a playing card of a plan, rounded at the corners, 147 by 221 metres, two ditches, a wall with an earth bank, "
                   "four gates between towers. From the front gate the via praetoria runs to the headquarters, with its drill hall, its court and the shrine of the standards, under which the pay chest was kept; on one side stand the commander's house and the granary on its airy raised floor, all about are the long barracks, eight men to a bay. When the frontier fell back to the Rhine about 260 the forts were given up. "
                   "Heights, roofs and the lesser buildings are estimated. (code/tools/archgen/roman_fort.py)"),
            finish_about="Plastered walls with a red foot, grey field stone, red tiles and shingles.", stone={"color": "#a39a8a", "accent": "#8b8273", "pat": "rubble"}, rules=roman_rules(K))


def roman_rules(K):
    """the finishes the fort and the frontier share"""
    K.paint("red", "#9c3324", "#7f281c"); K.paint("gold", "#c79a3e", "#a87e2c"); K.paint("dark", "#25221f", "#1c1a18"); K.paint("wheat", "#cda85a", "#b89147")
    WALL = ["#a39a8a", "#91887a", "#b4ab9a", "#6f675b"]; WHITE = ["#ddd3bf", "#cec3ad", "#e8dfcd", "#b9ad96"]
    return K.rules({"parts": K.roles.get("plaster", []), "surface": "wall", "below": 1.0, "color": "#97392a", "accent": "#7f2f23", "pat": "plaster"}, {"parts": K.roles.get("plaster", []) + K.roles.get("daub", []), "pattern": "stone/plaster", "palette": WHITE},
                   ("grass", "materials/grass", "lawn"), ("tile", "roofs/coppi", "coppi-terracotta"), ("shingle", "roofs/beaver tail", "oak-grey"), ("earth", "stone/sand", ["#9a8765", "#8b7859", "#a99673", "#75644a"]), ("gravel", "stone/pebbles", "gravel"), ("paving", "floors/flagstones", ["#a89f8e", "#978e7d", "#b7ae9d", "#7c7467"]),
                   ("oak", "timber/boards", "oak"), ("logs", "timber/bark", "oak-grey"), ("timber", "timber/boards", "oak"), ("posts", "timber/bark", "oak-grey"), {"surface": "floor", "pattern": "floors/flagstones", "palette": ["#a89f8e", "#978e7d", "#b7ae9d", "#7c7467"]}, {"pattern": "stone/rubble", "palette": WALL})


if __name__ == "__main__": fort()
