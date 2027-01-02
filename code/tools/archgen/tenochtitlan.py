#!/usr/bin/env python3
"""THE SACRED PRECINCT OF TENOCHTITLAN about 1519, its heart: assets/architecture/tenochtitlan.json.

MEASURED (published excavations): the Great Temple's foot about 82 m by 78, its double stair to the west, two shrines on top, some 45 m in all;
the round wind temple with its back to the west, opposite the rain god's shrine, its platform 34 m long; the ball court 6.45 m south of it, its
side platforms 9 m wide; the great skull rack 35 m long and 12 to 14 wide with a round tower of skulls at either end of its front. ESTIMATED: every height
above the excavated feet, the shrines (after the Codex Ixtlilxochitl and Duran), the court's length (50 m), the distances between the temples. LEFT OUT: the
precinct was some 400 m square with dozens of buildings: this is the middle of it, its serpent wall drawn in closer.

x east, z south, metres.
    python3 code/tools/archgen/tenochtitlan.py
"""
import math
from ancient import Place, Q, skull, sockets, ngon
from kit import Doc, FLAT, op, r4
from mesoamerica import frame, stair, talud_bodies, yaw_facing
from meshkit import Mesh

K = Place(Doc()); A = K.D.add
for r, c, a in (("red", "#a5402c", "#8c3222"), ("blue", "#3f7f96", "#326a80"), ("white", "#ece4d2", "#ddd3bd"), ("ochre", "#cf9a3e", "#b9852f"), ("black", "#2e2926", "#3b3430"),
                ("bone", "#e6dcc4", "#cfc2a4"), ("sockets", "#3a2f28", "#2a211c"), ("relief", "#c9bda6", "#b3a68d"), ("green", "#3f7d63", "#336a53")): K.paint(r, c, a)
role = lambda names, r: K.roles.setdefault(r, []).extend([names] if isinstance(names, str) else names)
W, E, N, S = -150.0, 122.0, -84.0, 84.0
K.ground("court", (W, N, E, S), "the court, paved with stone slabs", "paving")


def pyramid(nm, X, Z, yaw, w, d, bodies, y0, stairs, sw, about, al=2.2, rise=.29, run=.27, role_="stucco"):
    """a stepped pyramid and its stairs (at the local x in `stairs`): the frame on its middle, its top's height and half sizes"""
    top = talud_bodies(A, nm, X, y0, Z, yaw, w, d, bodies, about); H, tw, td, _ = top[-1]
    for k in range(len(bodies) - 1): K.D.parts[f"{nm} {k + 1}"].pop("walked")          # (its terraces are ledges, not ways)
    role([f"{nm} {k + 1}" for k in range(len(bodies))], role_)
    c, s = math.cos(yaw), math.sin(yaw)
    for k, u in enumerate(stairs):
        n, foot = stair(A, f"{nm} stair{f' {k + 1}' if k else ''}", X + u * c, y0, Z - u * s, yaw, H, td / 2, sw, rise=rise, run=run, alfarda=al); role(n, role_)
    return K.turned(X, Z, yaw), y0 + H, tw / 2, td / 2, foot


def wall_run(nm, pts, t, h, role_): [K.wall(f"{nm} {k + 1}", a, b, t, 0, h, role=role_) for k, (a, b) in enumerate(pts)]


# ------------------------------------------------------------------------------------------------ THE GREAT TEMPLE
Y0 = 1.6; TX = 59.0
K.mass("great platform", [(2, -49), (106, -49), (106, 49), (2, 49)], 0, Y0, "the broad platform under the Great Temple", "stucco", walked=True)
K.flight("platform steps", (2 - 8 * .36, 0), (20, 0), 44, 0, Y0, run=.36, rise=.2, role="stucco")
T, YT, hw, hd, foot = pyramid("great temple", TX, 0, yaw_facing(-1, 0), 82, 78, [(7.1, 2.6, 2.6)] * 4, Y0, (-8.6, 8.6), 12.4,
                              "THE GREAT TEMPLE, two temples on one pyramid: the war god's hill on the south, the rain god's on the north, each with its own stair; rebuilt over the older one seven times")
for s in (-1, 1): T.add(f"serpent heads {'south' if s > 0 else 'north'}", {"type": "component", "use": "components/serpent-head", "params": {"W": 1.9}, "at": [T.at(s * 8.6 + q * 7.3, Y0, foot + .95) for q in (-1, 1)]},
                         "the serpents' heads at the feet of the balustrades" if s < 0 else None, "green" if s < 0 else "ochre")


def merlons(nm, rect, y, step, shape, role_):
    """the roof crest: a shape set along a rectangle's edge"""
    x0, z0, x1, z1 = rect; P = []
    for a, b, yw in (((x0, z1), (x1, z1), 0), ((x1, z1), (x1, z0), Q), ((x1, z0), (x0, z0), 0), ((x0, z0), (x0, z1), Q)):
        n = max(2, round(math.dist(a, b) / step)); P += [(a[0] + (b[0] - a[0]) * (i + .5) / n, y, a[1] + (b[1] - a[1]) * (i + .5) / n, yw) for i in range(n)]
    T.mesh(nm, shape, P, role=role_)


shell = Mesh().plate([(-.28, 0), (.28, 0), (.62, .5), (.5, 1.0), (.16, 1.35), (-.16, 1.35), (-.5, 1.0), (-.62, .5)], -.2, .2)      # a cut shell, the rain god's
fly = Mesh().plate([(-.3, 0), (.3, 0), (.22, .35), (.75, .55), (.75, 1.15), (.25, .9), (.0, 1.35), (-.25, .9), (-.75, 1.15), (-.75, .55), (-.22, .35)], -.2, .2)   # a butterfly, the war god's
SW, SD, ZF = 14.4, 13.0, 9.5                         # a shrine: its width, depth, and its front's place on the top
T.mass("shrines plinth", [(-hw + 4, ZF - SD - 1.2), (hw - 4, ZF - SD - 1.2), (hw - 4, ZF + 1.0), (-hw + 4, ZF + 1.0)], YT, YT + .4, role="stucco", walked=True)
YS = YT + .4
for s, nm, body, band, shape, crest in ((1, "war shrine", "red", "white", fly, "ochre"), (-1, "rain shrine", "white", "blue", shell, "blue")):
    u = s * 8.6; rect = (u - SW / 2, ZF - SD, u + SW / 2, ZF)
    T.house(nm, rect, YS, 5.2, 1.1, doors=[(0, u, 4.2, 3.4)], role=body, about="THE SHRINE OF HUITZILOPOCHTLI, the sun and war, red, set with skulls" if s > 0 else "THE SHRINE OF TLALOC, the rain, white and blue")
    T.wall(f"{nm} inner wall", (u - SW / 2 + 1.1, ZF - 6.4), (u + SW / 2 - 1.1, ZF - 6.4), .7, YS, YS + 5.2, [op(0, 2.4, 0, 2.9, FLAT, glass=False)], role=body)
    for q in (-1, 1): T.room(f"{nm} room {1 if q < 0 else 2}", (rect[0] + 1.1, ZF - 6.05, rect[2] - 1.1, ZF - 1.1) if q < 0 else (rect[0] + 1.1, ZF - SD + 1.1, rect[2] - 1.1, ZF - 6.75), YS, 5.2)
    T.add(f"{nm} eave", {"type": "box", "width": r4(SW + .7), "length": r4(SD + .7), "height": .8, "flatRoof": True, "at": [T.at(u, YS + 5.2, ZF - SD / 2)]}, None, "ochre" if s > 0 else "blue")
    T.add(f"{nm} roof", {"type": "prism", "plan": {"rect": [r4(SW - 3.4), r4(SD - 3.6)]}, "height": 6.6, "batter": {"out": 1.6}, "flatRoof": True, "at": [T.at(u, YS + 6.0, ZF - SD / 2)]},
          "the tall roof, which made the shrines seen from across the lake", body)
    yr = YS + 12.6; T.blocks(f"{nm} roof head", SW - 2.9, SD - 3.1, .6, [(u, yr, ZF - SD / 2)], role=band, flatRoof=True)
    merlons(f"{nm} crest", (u - SW / 2 + 1.7, ZF - SD + 1.8, u + SW / 2 - 1.7, ZF - 1.8), yr + .6, 1.75, shape, crest)
    if s < 0: T.blocks("rain stripes", .62, .16, 4.4, [(u + (i - 4.5) * 1.42, YS + .8, ZF + .03) for i in range(10) if abs((i - 4.5) * 1.42) > 2.6], "upright stripes of blue, falling rain", "blue")
T.mesh("rain roof bands", Mesh().rings([[(x + q * .32, y, (SD - 3.6) / 2 + 1.6 * (1 - y / 6.6) + o) for q, o in ((-1, -.1), (1, -.1), (1, .1), (-1, .1))] for x in (-3.9,) for y in (.05, 6.55)]), [(-8.6 + 1.56 * i, YS + 6.0, ZF - SD / 2) for i in range(6)], "blue bands up the rain god's roof", "blue")
# skulls of stone on the war god's roof, in rows up its slope
M, D_ = Mesh(), Mesh()
for j in range(4):
    for i in range(7 - j % 2): x, y = (i - 3 + j % 2 * .5) * 1.5, .7 + 1.45 * j; z = (SD - 3.6) / 2 + 1.6 * (1 - y / 6.6) - .1; skull(M, x, y, z, 3.6); sockets(D_, x, y, z, 3.6)
for m, nm, r in ((M, "roof skulls", "bone"), (D_, "roof skulls' eyes", "sockets")): T.mesh(nm, m, [(8.6, YS + 6.0, ZF - SD / 2)], "skulls carved in stone, set into the war god's roof" if r == "bone" else None, r)
T.mesh("war god", Mesh().box(0, 0, 2.6, 1.6, 0, .9).box(0, 0, 1.5, 1.1, .9, 2.6, .8).box(0, .1, .9, .9, 2.6, 3.4, .9).box(0, 0, 1.5, .5, 3.4, 4.1, 1.25), [(8.6, YS, ZF - SD + 2.2)], "the war god's image, made of amaranth dough and dressed for his feast", "ochre")
T.mesh("rain god", Mesh().box(0, 0, 2.6, 1.6, 0, .9).box(0, 0, 1.5, 1.1, .9, 2.6, .8).box(0, .1, .9, .9, 2.6, 3.4, .9).box(0, 0, 1.5, .5, 3.4, 4.1, 1.25), [(-8.6, YS, ZF - SD + 2.2)], "the rain god's image", "blue")
T.mesh("sacrificial stone", Mesh().box(0, 0, .5, .45, 0, .62, .7), [(8.6, YT, hd - 4.2)], "the stone of sacrifice before the war god", "black")
cm = Mesh().box(0, 0, 1.3, .62, 0, .28).box(-.42, 0, .42, .5, .28, .8, .85).box(-.5, .1, .3, .36, .8, 1.16, .9).box(.02, 0, .6, .46, .28, .56).box(.02, 0, .34, .34, .56, .66).box(.5, 0, .26, .46, .28, .86, .7)
T.mesh("chac mool", cm, [(-8.6, YT, hd - 4.2)], "the reclining figure before the rain god, a bowl on his belly for the offerings", "red")
T.rounds("braziers", .55, 1.15, [(s * 17.6, YT, hd - 2.0) for s in (-1, 1)], "braziers that were never let go out", "ochre", sides=14, taper=1.15)
T.fire("temple fires", *[(s * 17.6, YT + 1.15, hd - 2.0) for s in (-1, 1)], r=.4, h=.8)
T.add("moon goddess stone", {"type": "column", "radius": 1.63, "height": .2, "sides": 28, "at": [T.at(8.6, Y0, foot + 3.6)]}, "the round stone of Coyolxauhqui, the moon goddess thrown down from the hill, at the foot of the war god's stair", "relief")
T.mesh("moon goddess", Mesh().box(0, -.1, .5, .8, .0, .06).box(.05, -.85, .5, .45, 0, .07).box(-.75, -.35, .7, .2, 0, .06).box(.8, -.3, .7, .2, 0, .06).box(-.6, .6, .28, .8, 0, .06).box(.65, .55, .28, .85, 0, .06).box(0, .55, .7, .16, 0, .08), [(8.6, Y0 + .2, foot + 3.6)], None, "red")

# ------------------------------------------------------------------------------------------------ THE GREAT SKULL RACK
RX, RZ, RL, RW = -46.0, 14.0, 35.0, 13.0
K.mass("skull rack platform", [(RX - RW / 2, RZ - RL / 2), (RX + RW / 2, RZ - RL / 2), (RX + RW / 2, RZ + RL / 2), (RX - RW / 2, RZ + RL / 2)], 0, 1.5, "THE GREAT SKULL RACK: the heads of the sacrificed, on poles through the temples", "stucco", walked=True)
K.flight("skull rack steps", (RX + RW / 2 + 7 * .34, RZ), (RX, RZ), 7, 0, 1.5, run=.34, rise=.215, role="stucco")
ps = [RZ - 11.7 + 2.6 * i for i in range(10)]; rows = (-1.6, 1.2)
K.rounds("rack posts", .15, 5.2, [(RX + x, 1.5, z) for x in rows for z in ps], "posts of whole trunks", "timber", sides=7)
M, D_ = Mesh(), Mesh()
for i in range(8): skull(M, (i - 3.5) * .3, -.1, 0, 1.1); sockets(D_, (i - 3.5) * .3, -.1, 0, 1.1)
lv = [1.5 + .45 + .47 * j for j in range(10)]; spans = [(RX + x, y, (a + b) / 2, Q) for x in rows for y in lv for a, b in zip(ps, ps[1:])]
K.blocks("rack poles", .06, 23.9, .06, [(RX + x, y - .02, RZ) for x in rows for y in lv], None, "timber")
K.mesh("rack skulls", M, spans, None, "bone"); K.mesh("rack skulls' eyes", D_, [p for p in spans if p[0] > RX + 1], None, "sockets")
# the towers: skulls set in lime round a drum
tr = 2.35
tw = [(RX + 3.6, z) for z in (RZ - 15.0, RZ + 15.0)]
K.rounds("skull towers", tr, 2.9, [(x, 1.5, z) for x, z in tw], "the round towers, built of skulls and lime", "bone", sides=24)
ring = Mesh(); eyes = Mesh(); n = 44
for i in range(n):
    a = 2 * math.pi * i / n; m, e = Mesh(), Mesh(); skull(m, 0, 0, tr + .0, 1.35); sockets(e, 0, 0, tr + .0, 1.35); c, s_ = math.cos(a), math.sin(a)
    turn = lambda p: (p[0] * c + p[2] * s_, p[1], -p[0] * s_ + p[2] * c)
    ring.put(m.V, m.F, turn); eyes.put(e.V, e.F, turn)
at = [(x, 1.6 + .34 * j, z, .07 * (j % 2)) for x, z in tw for j in range(8)]
K.mesh("tower skulls", ring, at, None, "bone"); K.mesh("tower skulls' eyes", eyes, at, None, "sockets")

# ------------------------------------------------------------------------------------------------ THE WIND TEMPLE, round, facing the Great Temple
EZ, EX, YE = -9.0, -101.0, 4.2                         # (its platform 34 m north to south, its round back to the west)
F = K.turned(EX, EZ, yaw_facing(1, 0))
F.mass("wind platform", [(-17, -4), (17, -4), (17, 11), (-17, 11)], 0, YE, "THE TEMPLE OF EHECATL, the feathered serpent as the wind: round, so that the wind meets no corner", "stucco", walked=True)
n, ft = stair(A, "wind stair", *F.at(0, 0, 0)[:3], F.yaw, YE, 11, 12, rise=.28, run=.28, alfarda=1.6); role(n, "stucco")
for k, (r, y0, h) in enumerate(((9.9, 0, YE), (8.3, YE, 2.3), (7.0, YE + 2.3, 2.3))):
    F.add(f"wind drum {k + 1}", {"type": "prism", "plan": {"sides": 40, "radius": r - .5}, "height": r4(h), "batter": {"out": .5}, "walked": True, "at": [F.at(0, y0, -4)]}, "its round stages" if not k else None, "stucco" if k != 1 else "red")
n, _ = stair(A, "wind upper stair", *[F.at(0, 0, -4)[i] for i in (0,)], YE, F.at(0, 0, -4)[2], F.yaw, 4.6, 6.3, 5, rise=.27, run=.28, alfarda=.8); role(n, "stucco")
YR = YE + 4.6; rr = 5.2
ring_ = [(rr * math.sin(2 * math.pi * (k + .5) / 16), -4 + rr * math.cos(2 * math.pi * (k + .5) / 16)) for k in range(16)]
for k in range(16):
    a, b = ring_[k - 1], ring_[k]; F.wall(f"wind house {k + 1}", a, b, .5, YR, YR + 3.4, [op(0, 1.5, 0, 2.5, FLAT, glass=False)] if k == 0 else (), "the round house of the god" if not k else None, "white" if k % 2 else "red")
F.add("wind roof", {"type": "column", "radius": rr + 1.0, "height": 7.2, "sides": 28, "taper": .05, "at": [F.at(0, YR + 3.3, -4)]}, "its tall cone of thatch", "thatch")
F.add("wind mouth", {"type": "component", "use": "components/serpent-head", "params": {"W": .9}, "at": [F.at(s * 1.5, YR, 1.75) for s in (-1, 1)]}, "serpents either side of the door, which was a serpent's open mouth", "green")

# ------------------------------------------------------------------------------------------------ THE BALL COURT
BZ0 = EZ + 17 + 6.45; BL = 50.0; BX = -101.0; AL = 9.0; zc = BZ0 + 9 + AL / 2                 # (its alley runs east and west)
for s, nm in ((-1, "north"), (1, "south")):
    z = zc + s * (AL / 2 + 4.5)
    z0, z1 = sorted((zc + s * (AL / 2 + 2.6), zc + s * (AL / 2 + 9)))
    K.mass(f"court {nm} platform", [(BX - BL / 2 + 7, z0), (BX + BL / 2 - 7, z0), (BX + BL / 2 - 7, z1), (BX - BL / 2 + 7, z1)], 0, 3.6,
           "THE BALL COURT: a solid rubber ball kept up with the hips, the goal a ring of stone" if s < 0 else None, "stucco", walked=True)
    lo, hi = AL / 2, AL / 2 + 2.6; w = BL / 2 - 7
    K.mesh(f"court {nm} slope", Mesh().rings([[(x, 0, zc + s * lo), (x, .9, zc + s * lo), (x, 1.05, zc + s * (lo + .9)), (x, 3.0, zc + s * (hi + .0)), (x, 0, zc + s * (hi + .0))] for x in (BX - w, BX + w)]), about="the sloping side the ball came back from" if s < 0 else None, role="red")
    K.flight(f"court {nm} steps", (BX, z + s * (4.5 + 13 * .28)), (BX, z), 5, 0, 3.6, run=.28, rise=.28, role="stucco", railing=False, steep=True)
    K.wall(f"court end {nm} 1", (BX - BL / 2, zc + s * 11.5), (BX - BL / 2 + 7, zc + s * 11.5), 1.2, 0, 2.2, role="stucco"); K.wall(f"court end {nm} 2", (BX + BL / 2 - 7, zc + s * 11.5), (BX + BL / 2, zc + s * 11.5), 1.2, 0, 2.2, role="stucco")
K.wall("court head 1", (BX - BL / 2 - .6, zc - 12.1), (BX - BL / 2 - .6, zc + 12.1), 1.2, 0, 2.2, role="stucco")
for k, q in enumerate((-1, 1)): K.wall(f"court head {2 + k}", (BX + BL / 2 + .6, zc + q * 2.0), (BX + BL / 2 + .6, zc + q * 12.1), 1.2, 0, 2.2, role="stucco")
ringm = Mesh(); k_ = 16
ringm.rings([[(r * math.cos(2 * math.pi * i / k_) , .62 + r * math.sin(2 * math.pi * i / k_), z) for r, z in ((.3, -.14), (.62, -.14), (.62, .14), (.3, .14))] for i in range(k_)], loop=True).box(0, 0, .3, .3, -1.25, .05)
K.mesh("court rings", ringm, [(BX, 2.3, zc + s * (AL / 2 + 1.05), Q) for s in (-1, 1)], "the stone rings", "green")
K.blocks("court line", .4, AL, .03, [(BX, .08, zc)], "the line across the middle", "green")
K.spots("players", (BX - 6, .08, zc + 1, Q), (BX + 6, .08, zc - 1, -Q), (BX - 11, .08, zc - 2, Q), (BX + 11, .08, zc + 2, -Q), pose="stand", work=1)

# ------------------------------------------------------------------------------------------------ THE SMALLER TEMPLES BESIDE THE GREAT ONE
# the House of the Eagles, north
K.mass("eagles' platform", [(20, -78), (70, -78), (70, -60), (20, -60)], 0, 1.5, "THE HOUSE OF THE EAGLES, where the ruler kept vigil and the eagle warriors met", "stucco", walked=True)
K.flight("eagles' steps", (20 - 7 * .36, -69), (30, -69), 9, 0, 1.5, run=.36, rise=.215, role="stucco")
H = (28, -76.5, 68, -61.5); K.house("eagles' house", H, 1.5, 4.4, .9, doors=[(3, -69, 3.0, 2.9)], wins=[(0, 40, 1.4, 1.2, 2.8), (0, 56, 1.4, 1.2, 2.8)], role="white")
for k, x in enumerate((41.0, 55.0)): K.wall(f"eagles' inner wall {k + 1}", (x, -75.6), (x, -62.4), .7, 1.5, 5.9, [op(0, 2.0, 0, 2.7, FLAT, glass=False)], role="red")
K.mass("eagles' roof", [(H[0] - .3, H[1] - .3), (H[2] + .3, H[1] - .3), (H[2] + .3, H[3] + .3), (H[0] - .3, H[3] + .3)], 5.9, 6.5, role="stucco", flatRoof=True)
K.room("eagles' rooms", (29, -75.6, 67, -62.4), 1.5, 4.4)
for s, z in ((1, -75.1), (-1, -62.9)): K.mass(f"eagles' bench {1 if s > 0 else 2}", [(29, z - .5), (40.5, z - .5), (40.5, z + .5), (29, z + .5)], 1.5, 2.0, role="red")
mer = Mesh().box(0, 0, 1.0, .4, 0, .45).box(0, 0, .6, .4, .45, .85).box(0, 0, .25, .4, .85, 1.15)
K.mesh("eagles' crest", mer, [(x, 6.5, z) for z in (H[1], H[3]) for x in [H[0] + .6 + 1.94 * i for i in range(21)]] + [(x, 6.5, H[1] + 1.5 + 2 * i, Q) for x in (H[0], H[2]) for i in range(7)], role="red")
eagle = Mesh().box(0, 0, .55, .6, 0, .6, .9).box(0, .42, .26, .45, .22, .5, .7).box(0, .6, .2, .16, .05, .25, .6)
K.mesh("eagle heads", eagle, [(17.0, .08, z, -Q) for z in (-74.0, -64.0)], "eagles' heads at the steps", "ochre")
# the altar of skulls, and the red temple
K.mass("altar of skulls", [(84, -66), (96, -66), (96, -58), (84, -58)], 0, 2.6, "the altar faced with two hundred and forty skulls of stone", "stucco", walked=True)
M, D_ = Mesh(), Mesh()
for i in range(6): skull(M, (i - 2.5) * .78, 0, 0, 2.2); sockets(D_, (i - 2.5) * .78, 0, 0, 2.2)
at = [(x, .35 + .55 * j, -57.95) for j in range(4) for x in (87.4, 92.6)] + [(x, .35 + .55 * j, -66.05, math.pi) for j in range(4) for x in (87.4, 92.6)] + [(96.05, .35 + .55 * j, -62, Q) for j in range(4)]
K.mesh("altar skulls", M, at, None, "bone"); K.mesh("altar skulls' eyes", D_, at, None, "sockets")
K.flight("altar steps", (84 - 13 * .28, -62), (90, -62), 4, 0, 2.6, run=.28, rise=.2, role="stucco")
K.mass("red temple", [(44, 60), (56, 60), (56, 72), (44, 72)], 0, 2.2, "THE RED TEMPLE, built in the manner of Teotihuacan, a city a thousand years dead", "red", walked=True)
K.flight("red temple steps", (56 + 11 * .3, 66), (50, 66), 5, 0, 2.2, run=.3, rise=.2, role="red")
K.blocks("red temple rims", 12.5, 12.5, .3, [(50, 1.0, 66)], role="white"); K.blocks("red temple discs", 1.0, .1, .5, [(50 + 1.8 * i, .35, 72.03) for i in range(-3, 4)], role="blue")
K.house("red temple house", (45, 61.5, 51, 70.5), 2.2, 3.2, .7, doors=[(1, 66, 2.2, 2.4)], role="white"); K.mass("red temple roof", [(44.7, 61.2), (51.3, 61.2), (51.3, 70.8), (44.7, 70.8)], 5.4, 6.0, role="red", flatRoof=True); K.room("red temple room", (45.7, 62.2, 50.3, 69.8), 2.2, 3.2)
K.rounds("sun stone", 1.8, .9, [(-12, .08, 0)], "the round stone on which a captive fought for his life", "relief", sides=28)

# ------------------------------------------------------------------------------------------------ THE SERPENT WALL
GW = 9.0; wl = []
for a, b in (((W + 1, N + 1), (W + 1, -GW / 2)), ((W + 1, GW / 2), (W + 1, S - 1)), ((W + 1, N + 1), (-12 - GW / 2, N + 1)), ((-12 + GW / 2, N + 1), (E - 1, N + 1)), ((W + 1, S - 1), (-12 - GW / 2, S - 1)), ((-12 + GW / 2, S - 1), (E - 1, S - 1)), ((E - 1, N + 1), (E - 1, S - 1))): wl.append((a, b))
wall_run("serpent wall", wl, 1.8, 2.9, "stucco")
heads = []
for (a, b) in wl:
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = int(L / 6)
    out = (-1, 0) if abs(a[0] - W - 1) < .1 and abs(b[0] - W - 1) < .1 else (1, 0) if abs(a[0] - E + 1) < .1 and abs(b[0] - E + 1) < .1 else (0, -1) if a[1] < 0 else (0, 1)
    heads += [[r4(a[0] + e[0] * L * (i + .5) / n + out[0] * .0), 2.9, r4(a[1] + e[1] * L * (i + .5) / n), r4(math.atan2(*out))] for i in range(n)]
K.add("serpents on the wall", {"type": "component", "use": "components/serpent-head", "params": {"W": .9}, "at": heads}, "the serpents' heads that gave the wall its name", "green")
K.spots("priests", (4.5, Y0, 12, -Q), (4.5, Y0, -12, -Q), (-30, .08, -4, Q), (-70, .08, 10, 0), pose="stand")

K.write("tenochtitlan", "Templo Mayor, Tenochtitlan", era="1325-1521", region="Mexico", railing={"type": "stone", "height": .5},
        about=("THE HEART OF TENOCHTITLAN, the Mexica (Aztec) capital on its island in Lake Texcoco, about 1519. The Great Temple is two temples on one pyramid, with a double stair: the red shrine of Huitzilopochtli, sun and war, on the south, the white and blue one of Tlaloc, the rain, on the north, "
               "so that the sun rose between them at the equinox; at the foot of the war god's stair lies the round stone of his sister Coyolxauhqui, thrown down the hill. Before it stand the great skull rack with its towers of skulls, the round temple of the wind and the ball court; beside it the House of the Eagles, "
               "the altar of skulls and the Red Temple. Pulled down in 1521, found again under Mexico City. The temples' plans follow the excavations; heights and shrines follow the painted books and are estimated. The precinct was some 400 m square: this is its middle, the serpent wall drawn closer. (code/tools/archgen/tenochtitlan.py)"),
        finish_about="Lime stucco over volcanic stone, painted red, blue, white and ochre.", stone={"color": "#d9ccb2", "accent": "#c4b698", "pat": "plaster"},
        rules=K.rules(("paving", "floors/flagstones", "andesite"), ("timber", "timber/wood", "oak"), ("thatch", "roofs/thatch", "thatch"), {"surface": "floor", "pattern": "stone/plaster", "palette": ["#d3c6ab", "#c5b799", "#ded2ba", "#a89a7e"]}, {"pattern": "stone/plaster", "palette": ["#ddd0b6", "#cfc1a4", "#e6dbc4", "#b3a58a"]}))
