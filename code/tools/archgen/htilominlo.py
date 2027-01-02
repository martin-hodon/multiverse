#!/usr/bin/env python3
"""HTILOMINLO, a brick temple of Pagan (Bagan, 1218): assets/architecture/htilominlo.json.

MEASURED (published): 46 m high, 43 m a side; the great wall round it from OpenStreetMap (some 125 m a side, a gate in the middle of each), the eastern porch's reach by the same outline.
WELL KNOWN: two storeys, one on the other, each a block with a vaulted walk round a solid core and a Buddha on each face of it; three narrow terraces over each; the curved tower;
true pointed vaults in brick; stairs in the thick of the walls; flaming gables over every door and window; small green glazed plaques. ESTIMATED: the walls' and the walks' widths, the storeys'
heights, the stairs' course. CHANGED: the stairs are wider. NOT BUILT: the paintings, the plaques' scenes, the monastery beside it.
One mould, many copies: shrine() builds a storey of any size.

+x the front (true east); data (c) OpenStreetMap contributors, ODbL 1.0.
    python3 code/tools/archgen/htilominlo.py
"""
import math
from burmese import flames
from castlekit import Keep
from kit import Doc, op, r4, comp, pointed_h
from meshkit import Mesh, Solid, band, rect_contour

Q = math.pi / 2; K = Keep(Doc()); A = K.add
PT = {"profile": "pointed", "spread": .55}; rise = lambda w: pointed_h(w / 2, .55)
SIDES = [(1, 0), (0, 1), (-1, 0), (0, -1)]                                          # east, south, west, north
put = lambda d, u, v: (d[0] * u - d[1] * v, d[1] * u + d[0] * v)                     # u out along a side, v along it
face = lambda d: math.atan2(d[0], d[1])
GY, W1, CORR, Y1 = .6, 21.5, 3.4, 11.2                                             # the plinth, the lower block's half width, its walk, its head


def box(S, d, u0, u1, v0, v1, y0, y1, on=True):
    (xa, za), (xb, zb) = put(d, u0, v0), put(d, u1, v1); S.add(xa, xb, za, zb, y0, y1, on)


def arch(name, places, w, h, depth, about=None, role="brick"):
    """a way or window cut square through brick is arched by this: a block in its head and sides, `places` (d, u its outer face, v, y its foot)"""
    sp = h - .25 - rise(w - .2)
    A(name, {"type": "wall", "width": r4(w), "height": r4(h), "thickness": r4(depth), "glass": False, "tiers": [{"openings": [op(0, w - .2, 0, sp, PT, glass=False)]}],
             "at": [[*map(r4, (put(d, u, v)[0], y, put(d, u, v)[1])), r4(face(d))] for d, u, v, y in places]}, about, role)


def gable(name, places, w, hp, h, t=.3, about=None):
    """a door's or window's frame in stucco: a pilaster either side, hp high, and the flaming gable on them"""
    M = Mesh()
    for s in (-1, 1): M.box(s * (w / 2 + .3), .12, .55, .5, 0, hp).box(s * (w / 2 + .3), .14, .75, .62, 0, .35, .92).box(s * (w / 2 + .3), .14, .6, .62, hp - .35, hp, 1.3)
    F = flames(w + .9, h, t); M.put([(x, y + hp - .02, z) for x, y, z in F.V], F.F)
    A(name, M.part(at=[[*map(r4, (put(d, u, v)[0], y, put(d, u, v)[1])), r4(face(d))] for d, u, v, y in places]), about, "stucco")


def cornice(name, W, y, prof, about=None):
    """a moulding round a square block of half width W: prof [(out, up) ...] a loop"""
    A(name, band(rect_contour(-W, W, -W, W), [(e, y + v) for e, v in prof]).part(), about, "stucco")


def banded(name, W, y, prof, gaps, about=None):
    """the same moulding as four corner pieces, left open in the middle of each side: gaps (half width) by side"""
    M = Mesh()
    for i, d in enumerate(SIDES):
        e = SIDES[(i + 1) % 4]; R = []
        for u, v in (("a", gaps[i]), ("c", None), ("b", -gaps[(i + 1) % 4])):
            ring = []
            for o, up in prof:
                p = put(d, W + o, gaps[i]) if u == "a" else (d[0] * (W + o) + e[0] * (W + o), d[1] * (W + o) + e[1] * (W + o)) if u == "c" else put(e, W + o, -gaps[(i + 1) % 4])
                ring.append((p[0], y + up, p[1]))
            R.append(ring)
        M.rings(R)
    A(name, M.part(), about, "stucco")


HEAD = [(-.2, 0), (.12, 0), (.12, .25), (.3, .4), (.3, .62), (.5, .8), (.5, 1.05), (-.2, 1.05)]; FOOT = [(-.2, 0), (.5, 0), (.5, .35), (.3, .55), (.3, .8), (.42, .9), (.42, 1.1), (.1, 1.35), (-.2, 1.35)]


def shrine(nm, W, t, c, y0, y1, door, win, about):
    """ONE STOREY: a square block of half width W, walls t thick round a walk c wide, a solid core; a door in the middle of each side and windows beside it; the walk vaulted, a
    great niche for a Buddha in each face of the core. Returns (the masonry, the core's half width)"""
    S = Solid(); S.add(-W, W, -W, W, y0, y1); CR = W - t - c; w, h = door
    for d in SIDES:
        box(S, d, CR, W - t, -(W - t), W - t, y0, y1, False)
        box(S, d, W - t, W, -w / 2, w / 2, y0, y0 + h, False)
        for v in win[2]:
            if (d, v) not in win[3]: box(S, d, W - t, W, v - win[0] / 2, v + win[0] / 2, y0 + 1.6, y0 + 1.6 + win[1], False)
        nw = min(5.0, CR * .8); box(S, d, CR - 3.2 * min(1, CR / 9), CR, -nw / 2, nw / 2, y0 + .0, y0 + (y1 - y0) * .74, False)
    arch(f"{nm} door arches", [(d, W, 0, y0) for d in SIDES], w, h, t)
    arch(f"{nm} windows", [(d, W, v, y0 + 1.6) for d in SIDES for v in win[2] if (d, v) not in win[3]], win[0], win[1], t)
    nh = (y1 - y0) * .74; arch(f"{nm} niches", [(d, CR, 0, y0) for d in SIDES], nw, nh, 1.0, "the great niches in the core's four faces")
    top = y1 - .05; spr = top - .35 - rise(c); mid = W - t - c / 2
    for k, d in enumerate(SIDES):
        x, z = (d[0] * mid, CR) if d[0] else (CR, d[1] * mid)                       # (a barrel runs back from its place)
        A(f"{nm} vault {k + 1}", {"type": "barrel", "width": r4(c), "springing": r4(spr), "top": top, "length": r4(2 * CR), "head": PT, "at": [[r4(x), 0, r4(z), 0 if d[0] else Q]]}, about if not k else None, "plaster")
    A(f"{nm} corner vaults", {"type": "groin", "width": r4(c), "length": r4(c), "springing": r4(spr), "top": top, "across": PT, "along": PT, "at": [[sx * mid, 0, sz * mid, 0] for sx in (-1, 1) for sz in (-1, 1)]}, None, "plaster")
    A(f"{nm} walk", {"type": "interior", "plan": {"rect": [r4(2 * (W - t / 2)), r4(2 * (W - t / 2))]}, "height": r4(y1 - y0 - .2), "at": [[0, y0, 0, 0]]})
    return S, CR


# ------------------------------------------------------------------------------------------------ the ground, the lower storey
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
PX, PW = 31.5, 6.5                                                                  # the eastern hall: its front, its half width
K.mass("plinth", [(W1 + .9, -W1 - .9), (W1 + .9, -PW - .9), (PX + .9, -PW - .9), (PX + .9, PW + .9), (W1 + .9, PW + .9), (W1 + .9, W1 + .9), (PW + .1, W1 + .9), (PW + .1, W1 + 3.2), (-PW - .1, W1 + 3.2), (-PW - .1, W1 + .9), (-W1 - .9, W1 + .9), (-W1 - .9, PW + .1), (-W1 - 3.2, PW + .1),
                  (-W1 - 3.2, -PW - .1), (-W1 - .9, -PW - .1), (-W1 - .9, -W1 - .9), (-PW - .1, -W1 - .9), (-PW - .1, -W1 - 3.2), (PW + .1, -W1 - 3.2), (PW + .1, -W1 - .9)], 0, GY, "the low plinth, paved with brick", role="paving", walked=True, railing=False)
for d, u in zip(SIDES, (PX + .9, W1 + 3.2, W1 + 3.2, W1 + 3.2)): K.flight("steps " + "east south west north".split()[SIDES.index(d)], put(d, u + .9, 0), (0, 0), 4.0, 0, GY, run=.3, rise=.2, role="paving", railing=False)
T = W1 - CORR - 14.5; E = SIDES[0]
S, CR1 = shrine("lower", W1, T, CORR, GY, Y1, (3.0, 6.4), (1.3, 3.4, (-14.5, -8.5, 8.5, 14.5), {(E, v) for v in (-14.5, -8.5, 8.5, 14.5)}), "the walk round the core, under a true pointed vault of brick")
# the two stairs in the thick of the eastern wall, from the walk up to the first terrace
N = math.ceil((Y1 - GY) / .2); RUN, RS = .26, (Y1 - GY) / N; SU = W1 - 1.45          # (the passage's middle)
for s in (-1, 1):
    v0 = s * 3.2; lo = v0 - s * 1.3; box(S, E, W1 - T, SU + .6, min(lo, v0), max(lo, v0), GY, GY + 2.4, False)
    for i in range(0, N, 3):
        a, b = v0 + s * i * RUN, v0 + s * min(N, i + 3) * RUN; y = GY + i * RS; box(S, E, SU - .6, SU + .6, min(a, b), max(a, b), y, min(Y1, y + 3 * RS + 2.5), False)
    K.flight(f"stair in the wall {'north' if s < 0 else 'south'}", (SU, v0), (SU, s * 30), 1.2, GY, Y1, run=RUN, rise=RS + 1e-6, role="plaster", railing=False, about="two stairs in the thick of the wall, as dark as they were meant to be" if s < 0 else None)
# the porches: a hall before the east door, a shallow bay on the other three sides
S.add(W1, PX, -PW, PW, GY, 9.4); S.cut(W1, PX - 1.8, -PW + 1.8, PW - 1.8, GY, 8.6); S.cut(PX - 1.8, PX, -1.5, 1.5, GY, GY + 6.4)
for s in (-1, 1): S.cut(25.0, 27.4, min(s * PW, s * (PW - 1.8)), max(s * PW, s * (PW - 1.8)), GY, GY + 4.6)
for d in SIDES[1:]: box(S, d, W1, W1 + 2.3, -4.6, 4.6, GY, 9.4); box(S, d, W1, W1 + 2.3, -1.5, 1.5, GY, GY + 6.4, False)
A("lower storey", S.part(), "THE LOWER STOREY: 43 m a side, brick laid so close that a needle does not go between", "brick")
arch("porch arches", [(d, W1 + 2.3, 0, GY) for d in SIDES[1:]], 3.0, 6.4, 2.3); arch("hall door arch", [(E, PX, 0, GY)], 3.0, 6.4, 1.8)
arch("hall side arches", [(SIDES[1], PW, -26.2, GY), (SIDES[3], PW, 26.2, GY)], 2.4, 4.6, 1.8)
HV = 2 * (PW - 1.8); A("hall vault", {"type": "barrel", "width": r4(HV), "springing": r4(8.55 - .35 - HV / 2 * .78), "top": 8.55, "length": r4(PX - 1.8 - W1), "head": {"profile": "segmental", "rise": r4(HV / 2 * .78)}, "at": [[PX - 1.8, 0, 0, Q]]},
                      "the eastern hall, where those stood who came to worship", "plaster")
A("hall air", {"type": "interior", "plan": {"rect": [r4(PX - W1), r4(2 * PW - 1.8)]}, "height": 7.8, "at": [[r4((PX + W1) / 2 - .5), GY, 0, 0]]})
gable("porch gables", [(d, W1 + 2.3, 0, GY) for d in SIDES[1:]] + [(E, PX, 0, GY)], 3.0, 5.0, 5.4, .4, "THE FLAMING GABLES: a pointed arch with tongues of fire along its back, the mark of Pagan")
gable("window gables", [(d, W1, v, GY + 1.2) for d in SIDES[1:] for v in (-14.5, -8.5, 8.5, 14.5)] + [(E, W1, v, GY + 1.2) for v in (-17.5, -11, 11, 17.5)], 1.3, 2.8, 3.0, .25)
gable("hall side gables", [(SIDES[1], PW, -26.2, GY), (SIDES[3], PW, 26.2, GY)], 2.4, 3.4, 3.6, .3)
A("blind windows", {"type": "box", "width": 1.1, "length": .1, "height": 3.1, "at": [[W1, GY + 1.6, v, Q] for v in (-17.5, -11, 11, 17.5)]}, None, "shade")
K.mass("hall attic", rect(W1 - .2, -PW - .2, PX + .25, PW + .2), 9.4, 10.0, None, "stucco", flatRoof=True)
K.mass("hall attic upper", rect(W1 - .2, -PW + 1.0, PX - 1.2, PW - 1.0), 10.0, 10.7, None, "brick", flatRoof=True)
for k, d in enumerate(SIDES[1:]):
    P = [put(d, a, b) for a, b in ((W1 - .2, -4.9), (W1 + 2.6, -4.9), (W1 + 2.6, 4.9), (W1 - .2, 4.9))]; K.mass(f"porch attic {k + 1}", P, 9.4, 10.0, None, "stucco", flatRoof=True)
banded("lower foot", W1, GY, FOOT, (PW, 4.6, 4.6, 4.6)); cornice("lower head", W1, Y1 - 1.05, HEAD)
K.battlement("terrace parapet 1", rect(-W1, -W1, W1, W1), Y1, t=.4, breast=.75, h=.35, step=1.1, wide=.6, about="the terraces' low parapets")

# ------------------------------------------------------------------------------------------------ the terraces, the upper storey
TS = [(19.1, 12.6), (17.0, 14.0), (14.9, 15.4)]; W2, Y2, Y3 = 11.5, 15.4, 23.6; y = Y1
for k, (w, y_) in enumerate(TS):
    K.mass(f"terrace {k + 1}", rect(-w, -w, w, w), y, y_, "three narrow terraces, a small stupa on every corner" if not k else None, walked=True, flatRoof=True, railing=False); banded(f"terrace head {k + 1}", w, y_ - .5, [(-.2, 0), (.1, .05), (.1, .2), (.28, .3), (.28, .48), (-.2, .48)], (.95,) * 4); y = y_
STUP = Mesh().box(0, 0, 1.5, 1.5, 0, .35).box(0, 0, 1.2, 1.2, .35, .65).lathe([(.58, .65), (.6, .8), (.46, .95), (.42, 1.5), (.3, 1.75), (.2, 1.85), (.24, 2.0), (.12, 2.3), (.03, 3.1)], 12)
corner = lambda w, y_: [[sx * w, y_, sz * w, 0] for sx in (-1, 1) for sz in (-1, 1)]
A("corner stupas", STUP.part(at=corner(18.0, 12.6) + corner(15.95, 14.0) + corner(13.6, 15.4)), None, "stucco")
nT = math.ceil((Y2 - Y1) / .2)
for d in SIDES: K.flight("terrace stair " + "east south west north".split()[SIDES.index(d)], put(d, 14.9 + nT * .25, 0), (0, 0), 1.8, Y1, Y2, run=.25, rise=.2001, role="brick", railing=False, about="a steep stair up the middle of each side to the upper shrine" if d == E else None)
U, CR2 = shrine("upper", W2, 2.7, 2.6, Y2, Y3, (2.2, 4.8), (1.0, 2.6, (-7.2, 7.2), set()), "the upper walk, like the lower one and lighter")
A("upper storey", U.part(), "THE UPPER STOREY, the lower one again in small", "brick")
gable("upper door gables", [(d, W2, 0, Y2) for d in SIDES], 2.2, 3.8, 4.4, .35); gable("upper window gables", [(d, W2, v, Y2 + 1.2) for d in SIDES for v in (-7.2, 7.2)], 1.0, 2.1, 2.4, .22)
banded("upper foot", W2, Y2, [(e * .7, v * .7) for e, v in FOOT], (1.9,) * 4); cornice("upper head", W2, Y3 - .9, [(e * .85, v * .85) for e, v in HEAD])
y = Y3
for k, (w, y_) in enumerate(((10.4, 24.8), (9.0, 26.0), (7.6, 27.2))):
    K.mass(f"upper terrace {k + 1}", rect(-w, -w, w, w), y, y_, None, flatRoof=True); cornice(f"upper terrace head {k + 1}", w, y_ - .45, [(-.2, 0), (.1, .05), (.1, .18), (.25, .28), (.25, .43), (-.2, .43)]); y = y_
A("upper corner stupas", STUP.part(at=corner(10.9, Y3) + corner(9.7, 24.8) + corner(8.3, 26.0)), None, "stucco")

# ------------------------------------------------------------------------------------------------ the tower
A("tower", {"type": "shikhara", "width": 12.4, "height": 11.6, "rathas": 5, "step": .42, "bhadra": .42, "top": .4, "bend": 2.1, "bhumis": 7, "band": .09, "bandH": .4, "crown": False, "at": [[0, 27.2, 0, 0]]}, "THE TOWER, a square mitre of brick bending in, after the towers of Bengal and Orissa", "stucco")
for k in range(3): gable(f"tower gables {k + 1}", [(d, 7.5 - .3 * k - .2 * k * k, 0, 27.2 + 2.9 * k) for d in SIDES], 1.8 - .3 * k, 1.6 - .2 * k, 2.3 - .3 * k, .5)
A("bell", Mesh().lathe([(2.6, 38.6), (3.0, 38.75), (3.0, 39.0), (2.5, 39.15), (2.55, 39.35), (2.2, 39.5), (2.1, 40.3), (1.6, 41.0), (1.2, 41.2), (1.25, 41.4), (.95, 41.5)] + [(r, yy) for i in range(5) for r, yy in ((.98 - .14 * i, 41.55 + .42 * i), (.8 - .14 * i, 41.75 + .42 * i))] + [(.42, 43.7), (.5, 44.0), (.2, 44.6)], 24).part(), "the bell and the ringed spire", "stucco")
A("hti", Mesh().lathe([(.1, 44.4), (.62, 44.5), (.55, 44.75), (.12, 44.8), (.45, 44.95), (.38, 45.15), (.1, 45.2), (.28, 45.3), (.06, 45.5), (.03, 46.0)], 16).part(), "the gilt umbrella on its tip", "gold")

# ------------------------------------------------------------------------------------------------ the Buddhas, the plaques, the wall
for nm, CR, y0, s, du in (("lower", CR1, GY, 4.6, 1.5), ("upper", CR2, Y2, 2.9, .95)):
    A(f"{nm} thrones", Mesh().box(0, 0, s * .95, du * 1.35, 0, s * .1, .96).box(0, 0, s * .85, du * 1.2, s * .1, s * .2, 1.05).part(at=[[*map(r4, (put(d, CR - du, 0)[0], y0, put(d, CR - du, 0)[1])), r4(face(d))] for d in SIDES]), None, "stucco")
    K.D.comp(f"{nm} buddhas", "components/seated-buddha", {"S": r4(s * .82)}, [[*map(r4, (put(d, CR - du, 0)[0], y0 + s * .2, put(d, CR - du, 0)[1])), r4(face(d))] for d in SIDES], about="four Buddhas, one to each wind" if nm == "lower" else None)
pl = []
for w, y_, gap in ((W1, GY + 1.45, (PW + .6, 5.2, 5.2, 5.2)), (19.1, 11.5, (1.5,) * 4), (17.0, 12.9, (1.5,) * 4), (14.9, 14.3, (1.5,) * 4)):
    for d, g in zip(SIDES, gap):
        n = int((w - .6 - g) / 1.15); pl += [[*map(r4, (put(d, w, s * (g + .5 + 1.15 * i))[0], y_, put(d, w, s * (g + .5 + 1.15 * i))[1])), r4(face(d))] for s in (-1, 1) for i in range(n)]
A("plaques", {"type": "box", "width": .42, "length": .1, "height": .42, "at": pl}, "plaques of baked clay under a green glaze, sunk in a row", "green")
B = 62.5; GW = 3.2
for k, d in enumerate(SIDES):
    L = B - GW
    for s in (-1, 1): a, b = put(d, B, s * GW), put(d, B, s * (B + (.6 if k % 2 else -.6))); K.wall(f"enclosure wall {k + 1}{'ab'[s > 0]}", a, b, 1.2, 0, 2.3, about="the wall round its ground" if not k and s < 0 else None, role="brick"); K.wall(f"enclosure coping {k + 1}{'ab'[s > 0]}", a, b, 1.5, 2.3, 2.6, role="stucco")
G = Solid(); G.add(-1.6, 1.6, -GW, GW, 0, 5.0); G.cut(-1.6, 1.6, -1.5, 1.5, 0, 4.0)
A("gates", G.part(at=[[*map(r4, (put(d, B, 0)[0], 0, put(d, B, 0)[1])), r4(face(d) - Q)] for d in SIDES]), "a gate to each wind", "brick"); arch("gate arches", [(d, B + 1.6, 0, 0) for d in SIDES], 3.0, 4.0, 3.2)
A("gate heads", Mesh().box(0, 0, 3.7, 6.9, 5.0, 5.5).box(0, 0, 2.7, 5.4, 5.5, 6.2).box(0, 0, 1.9, 4.0, 6.2, 6.8).lathe([(.8, 6.8), (.85, 7.0), (.6, 7.4), (.3, 7.7), (.1, 8.6), (.03, 9.2)], 12).part(at=[[*map(r4, (put(d, B, 0)[0], 0, put(d, B, 0)[1])), r4(face(d) - Q)] for d in SIDES]), None, "stucco")
gable("gate gables", [(d, B + 1.6, 0, 0) for d in SIDES] + [((-d[0], -d[1]), -B + 1.6, 0, 0) for d in SIDES], 3.0, 2.8, 3.2, .25)

B_ = K.D.build
for n, before in (("lower storey", "lower door arches"), ("upper storey", "upper door arches")): B_.remove(n); B_.insert(B_.index(before), n)   # (the masonry first, then what stands in it)
KR = K.roles; BRK = ["#b9a58e", "#96523a", "#84462f", "#a66045"]
K.write("htilominlo", "Htilominlo Temple", era="1218 - today", region="Burma (Pagan, Bagan)", railing=False, signature=["lower storey", "porch gables", "upper storey", "tower", "hti"],
        about=("HTILOMINLO, one of the last great temples of Pagan, finished about 1218 by King Htilominlo on the spot where a white umbrella, they say, had leant toward him and made him the heir. In two and a half centuries the kings and the rich of Pagan set more than ten thousand temples and stupas on one dry bend of the Irrawaddy, and this is their mould: "
               "a block of red brick, a vaulted walk inside it round a solid heart, a Buddha on each of its four faces, terraces, and a curved tower with a gilt umbrella; here twice, one storey on the other, 46 m high. The stucco round its doors, flames and monsters, is among the best left. Builders elsewhere in the Indian world laid stones out over one another; these built true pointed vaults. "
               "The walls' and storeys' measures inside are estimated. Plan of its great wall: OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/htilominlo.py)"),
        finish_about="Red brick, the stucco left round doors, mouldings and tower; whitewashed vaults.", stone={"color": BRK[1], "accent": BRK[2], "pat": "brick"},
        rules=[{"parts": KR["gold"] + ["lower buddhas", "upper buddhas"], "pattern": "roofs/gold leaf"}, {"parts": KR["green"], "color": "#4f7a5c", "accent": "#3f6449", "pat": "plaster"}, {"parts": KR["shade"], "color": "#5a3526", "accent": "#4b2b1f", "pat": "brick"},
               {"parts": KR["paving"], "pattern": "floors/basketweave", "palette": BRK}, {"parts": KR["stucco"], "pattern": "stone/plaster", "palette": ["#c4a98c", "#b2957a", "#a08068", "#d0b89c"]}, {"parts": KR["plaster"], "pattern": "stone/plaster", "palette": "plaster-white"},
               {"side": "in", "surface": "floor", "pattern": "floors/basketweave", "palette": BRK}, {"side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": "plaster-white"}, {"pattern": "stone/brick", "palette": BRK}])
