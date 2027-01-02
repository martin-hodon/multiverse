#!/usr/bin/env python3
"""THE ROMAN BATHS AT BATH, Aquae Sulis, as they were under their vaults about AD 200: assets/architecture/roman-baths.json.

MEASURED (C. E. Davis' account of his digging, 1884, in feet): the hall 110 ft 4 by 68 ft 5 in; the Great Bath 82 ft 10 by 40 ft 11 at the top, 73 ft 2 by 29 ft 6 on its lead floor, 6 ft 8 deep, six steps on all sides, the
water 5 ft 10; the walk round it 13 ft 9; six piers a side, seven bays; the arcade's arches some 17 ft high, its eaves 22, the walk's vault 23, the great vault's crown 48 ft over the bath's floor; a square recess
17 by 7 ft in the middle of each long side and a round one on either hand; the eastern bath 43 by 34 ft; the two heated rooms beyond it 39 by 22 ft each, on pillars of brick. WELL KNOWN: lead sheets on the floor; the
round cold bath in the west; three windows from there upon the sacred spring, which was walled in and vaulted; hollow bricks in the vaults for lightness. ESTIMATED: the western hall and the spring's chamber (sizes and heights), all roofs
but the great hall's, doors (the one the priests had to the spring among them), windows. NOT BUILT: the temple of Sulis Minerva and its court, the furnaces, the small plunge baths beside the eastern one, the Victorian terrace and Pump Room of today.

x east, +z south, y 0 the walk round the bath.
    python3 code/tools/archgen/roman_baths.py
"""
import math
from castlekit import Keep, Q
from kit import Doc, ROUND, op, r4
from meshkit import Mesh

D = Doc(); K = Keep(D); PI = math.pi
HX, HZ, BX, BZ, TE, TP = 16.82, 10.43, 12.62, 6.235, 1.0, .86                    # the hall's half length and width inside, the bath's; the walls, the arcades
arch = lambda at, w, spr, sill=0, glass=False: op(at, w, sill, spr, ROUND, glass=glass)
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
barrel = lambda nm, c, w, l, spr, top, yaw=0.0, about=None: K.add(nm, {"type": "barrel", "width": r4(w), "length": r4(l), "springing": spr, "top": top, "head": ROUND, "at": [[r4(c[0] + l / 2 * math.sin(yaw)), 0, r4(c[1] + l / 2 * math.cos(yaw)), r4(yaw)]]}, about, "vault")   # (a barrel runs from its place along its -z)
DIGS = []


def bath(nm, x0, z0, x1, z1, depth, n, run, water, about=None, floor="lead"):
    """a pool with n steps down on all sides"""
    DIGS.append([x0, z0, x1, z1]); h = depth / n
    for k in range(1, n):
        a, b = run * (k - 1), run * k; r, i = (x0 + a, z0 + a, x1 - a, z1 - a), (x0 + b, z0 + b, x1 - b, z1 - b)
        for j, q in enumerate(((r[0], r[1], r[2], i[1]), (r[0], i[3], r[2], r[3]), (r[0], i[1], i[0], i[3]), (i[2], i[1], r[2], i[3]))): K.mass(f"{nm} step {k} {j + 1}", rect(*q), -depth - .1, -h * k, about if k == 1 and not j else None, walked=True, railing=False)
    e = run * (n - 1); K.mass(f"{nm} floor", rect(x0 + e, z0 + e, x1 - e, z1 - e), -depth - .1, -depth, role=floor, walked=True, railing=False)
    c = run * math.floor((depth - water) / h); K.mass(f"{nm} water", rect(x0 + c, z0 + c, x1 - c, z1 - c), water - depth - .02, water - depth, role="water", railing=False)


# ------------------------------------------------------------------------------------------------ the great hall
bath("great bath", -BX, -BZ, BX, BZ, 2.03, 6, .32, 1.78, "THE GREAT BATH, filled by the hot spring at 46 degrees, steps on all four sides down to a floor of lead sheets that is still tight")
K.floor("walk", (-HX, -HZ, HX, HZ), 0, t=.25, holes=[(-BX, -BZ, BX, BZ)], role="paving", about="the walk round it")
HV, EA = 13.2, 7.3; bays = [3.607 * k for k in range(-3, 4)]
for s, nm in ((1, "south"), (-1, "north")):
    z = s * (BZ + TP / 2); a, b = ((-HX, z), (HX, z)) if s > 0 else ((HX, z), (-HX, z)); K.wall(f"{nm} arcade", a, b, TP, 0, HV, [arch(c, 2.73, 3.6) for c in bays], "THE HALL: seven arches a side, and over them a vault of hollow bricks nearly 13 m above the walk" if s > 0 else None)
    K.add(f"{nm} pilasters", {"type": "box", "width": .62, "length": .28, "height": 6.1, "at": [[r4(3.607 * (k - 3) - 1.8035), 0, r4(s * (BZ + .1)), 0] for k in range(8)]}, None, "trim"); K.add(f"{nm} pilaster heads", {"type": "box", "width": .8, "length": .42, "height": .3, "at": [[r4(3.607 * (k - 3) - 1.8035), 6.1, r4(s * (BZ + .1)), 0] for k in range(8)]}, None, "trim")
    z = s * (HZ + TE / 2); a, b = ((-HX - TE, z), (HX + TE, z)) if s > 0 else ((HX + TE, z), (-HX - TE, z)); K.wall(f"{nm} wall", a, b, TE, 0, EA, [arch(c, 4.9, 3.0) for c in (-10.3, 0, 10.3)] + [arch(c, 1.1, 5.2, 3.8, True) for c in (-15, -5.15, 5.15, 15)])
    barrel(f"{nm} walk vault", (0, s * (BZ + TP + 1.67)), 3.34, 2 * HX, 5.2, EA, Q)
    K.shed(f"{nm} walk roof", *(((HX + TE, z_ := s * (BZ + TP)), (-HX - TE, z_)) if s < 0 else ((-HX - TE, z_ := s * (BZ + TP)), (HX + TE, z_))), HZ + TE - BZ - TP + .3, EA, 9.3, shell=.3)
    o = s * (HZ + TE); y = 5.9
    for k, (x, ro) in enumerate(((-10.3, 1), (0, 0), (10.3, 1))):
        arc = [(r * math.cos(t), r * math.sin(t)) for r, ts in ((2.6, range(13)), (3.3, range(12, -1, -1))) for t in (PI * j / 12 for j in ts)] if ro else [(2.6, 0), (2.6, 2.1), (-2.6, 2.1), (-2.6, 0), (-3.3, 0), (-3.3, 2.8), (3.3, 2.8), (3.3, 0)]
        disc = [(3.3 * math.cos(PI * j / 12), 3.3 * math.sin(PI * j / 12)) for j in range(13)] if ro else [(3.3, 0), (3.3, 2.8), (-3.3, 2.8), (-3.3, 0)]; put = lambda P: [(x + u, o + s * v) for u, v in P]
        K.mass(f"{nm} recess {k + 1}", put(arc), 0, y, "the recesses, round and square, where one sat out of the steam" if s > 0 and not k else None); K.mass(f"{nm} recess roof {k + 1}", put(disc), y, y + .35, role="trim"); K.mass(f"{nm} recess floor {k + 1}", put([(u * .99, v * .99) for u, v in disc]), 0, .05, role="paving", walked=True, railing=False)
        K.mass(f"{nm} recess sill {k + 1}", rect(*((x - 2.45, o - TE, x + 2.45, o) if s > 0 else (x - 2.45, o, x + 2.45, o + TE))), 0, .05, role="paving", walked=True, railing=False)
for s, nm in ((1, "east"), (-1, "west")):
    x = s * (HX + TE / 2); a, b = ((x, HZ), (x, -HZ)) if s > 0 else ((x, -HZ), (x, HZ)); K.wall(f"{nm} end", a, b, TE, 0, HV, [arch(c, 1.5, 2.2) for c in (-8.4, 8.4)] + [arch(0, 5.0, 9.0, 7.9, True)])
    for c in (-8.4, 8.4): K.door(a, b, c, 0, 1.5, 2.95, "tower", spring=2.2, head=ROUND)
barrel("great vault", (0, 0), 2 * BZ, 2 * HX, 6.45, HV, Q); K.gable("great roof", (-HX - TE, 0), (HX + TE, 0), 2 * (BZ + TP), HV, 24, shell=.3)
K.mass("fountain", rect(-1.2, -BZ, 1.2, -BZ + .55), -.34, .55, "a slab over the lead pipe by which the water came in", "trim")

# ------------------------------------------------------------------------------------------------ the eastern bath and the heated rooms
XE0, XE1, ZE, H2, T2 = HX + TE, 31.0, 9.0, 7.0, .8
bath("east bath", 19.2, -6.55, 29.6, 6.55, 1.6, 5, .32, 1.35, "THE EASTERN BATH, lukewarm, fed from the great one"); K.floor("east floor", (XE0, -ZE, XE1, ZE), 0, t=.25, holes=[(19.2, -6.55, 29.6, 6.55)], role="paving")
def outer(nm, a, b, y1, ops=(), t=T2, about=None): K.wall(nm, a, b, t, 0, y1, ops, about)
high = lambda *cs: [arch(c, 1.3, 5.2, 3.6, True) for c in cs]
outer("east hall south", (XE0, ZE + .4), (XE1 + .8, ZE + .4), H2, [arch(0, 1.6, 2.2), *high(-4, 4)]); K.door((XE0, ZE + .4), (XE1 + .8, ZE + .4), 0, 0, 1.6, 3.0, "tower", spring=2.2, head=ROUND); outer("east hall north", (XE1 + .8, -ZE - .4), (XE0, -ZE - .4), H2, high(-4, 0, 4))
outer("east hall end", (XE1 + .4, ZE), (XE1 + .4, -ZE), H2, [arch(c, 1.2, 2.1, .0) for c in (-3.75, 3.75)])
XH0, XH1, ZH = XE1 + .8, XE1 + .8 + 11.9, 7.1; outer("heated rooms south", (XH0, ZH + .4), (XH1 + .8, ZH + .4), 5.2, [arch(c, .9, 3.6, 2.5, True) for c in (-3, 3)]); outer("heated rooms north", (XH1 + .8, -ZH - .4), (XH0, -ZH - .4), 5.2, [arch(c, .9, 3.6, 2.5, True) for c in (-3, 3)]); outer("heated rooms end", (XH1 + .4, ZH), (XH1 + .4, -ZH), 5.2); outer("heated rooms middle", (XH0, 0), (XH1, 0), 5.2, [op(3.6, 1.0, .0, 2.5, ROUND, glass=False)])
K.mass("south hypocaust floor", rect(XH0, .4, XH1, ZH), 0, .1, role="mosaic", walked=True, railing=False)
DIGS.append([XH0, -ZH, XH1, -.4]); K.mass("hypocaust bed", rect(XH0, -ZH, XH1, -.4), -.85, -.75, role="brick", walked=True, railing=False); cut = XH0 + 7.6
K.add("hypocaust pillars", {"type": "box", "width": .23, "length": .23, "height": .58, "at": [[r4(XH0 + .5 + .68 * i), -.75, r4(-ZH + .45 + .64 * j), 0] for i in range(17) for j in range(10)]}, "THE HEATED ROOMS: a floor on a hundred and seventy little pillars of brick with the furnace's hot air running between them; here a part of it is taken up to show them", "brick")
K.mass("hypocaust floor", rect(XH0, -ZH, cut, -.4), -.17, .1, role="mosaic", walked=True, railing=False); K.add("hypocaust rail", Mesh().box(cut - .08, (-ZH - .4) / 2, .07, ZH - .42, .95, 1.02).box(cut - .08, -ZH + .06, .07, .07, .1, .95).box(cut - .08, -.46, .07, .07, .1, .95).box(cut - .08, (-ZH - .4) / 2, .07, .07, .1, .95).part(), None, "timber")
K.gable("east hall roof", ((XE0 + XE1 + .8) / 2, -ZE - .8), ((XE0 + XE1 + .8) / 2, ZE + .8), XE1 + .8 - XE0, H2, 24, shell=.3); K.gable("heated rooms roof", (XH0, 0), (XH1 + .8, 0), 2 * ZH + 1.6, 5.2, 18, shell=.3)
K.floor("east ceiling", (XE0, -ZE, XE1, ZE), H2, t=.2, role="timber")

# ------------------------------------------------------------------------------------------------ the western hall with the round bath, the spring
XW0, XW1, ZW, CX, CR = -31.0, -HX - TE, 7.2, -24.4, 4.6
n = 32; ang = [2 * PI * k / n for k in range(n)]; M = Mesh(); net = lambda a, b: [M.F.extend(((a + k, b + k, b + (k + 1) % n), (a + k, b + (k + 1) % n, a + (k + 1) % n))) for k in range(n)]
prof = [(CR, 0), (CR, -.3), (CR - .34, -.3), (CR - .34, -.6), (CR - .68, -.6), (CR - .68, -.9), (CR - 1.02, -.9), (CR - 1.02, -1.2), (.02, -1.2)]
for r, y in prof: M.V += [(CX + r * math.cos(t), y, r * math.sin(t)) for t in ang]
for k in range(len(prof) - 1): net(k * n, (k + 1) * n)
K.add("round bath", M.part(walked=True), "THE ROUND BATH, cold, for the plunge after the heat"); DIGS.append([CX - CR - .3, -CR - .3, CX + CR + .3, CR + .3])
sq = CR + .4; M = Mesh(); M.V = [(CX + r_ * math.cos(t), 0, r_ * math.sin(t)) for f in (0, 1) for t in ang for r_ in ((sq / max(abs(math.cos(t)), abs(math.sin(t))) if not f else CR),)]; net(0, n); K.add("round bath rim", M.part(walked=True), None, "paving")
K.floor("west floor", (XW0, -ZW, XW1, ZW), 0, t=.25, holes=[(CX - sq, -sq, CX + sq, sq)], role="paving"); K.mass("round bath water", [(CX + (CR - .01) * math.cos(t), (CR - .01) * math.sin(t)) for t in ang], -.24, -.22, role="water", railing=False)
outer("west hall south", (XW0 - .8, ZW + .4), (XW1, ZW + .4), H2, [arch(0, 1.6, 2.2), *high(-4, 4)]); K.door((XW0 - .8, ZW + .4), (XW1, ZW + .4), 0, 0, 1.6, 3.0, "tower", spring=2.2, head=ROUND); outer("west hall end", (XW0 - .4, -ZW), (XW0 - .4, ZW), H2, high(-4, 0, 4))
outer("spring windows", (XW1, -ZW - .4), (XW0 - .8, -ZW - .4), 11.8, [arch(c, 1.7, 2.6, 1.0) for c in (-3, 0, 3)], about="the three windows through which one looked at the sacred spring, and threw one's coin")
K.gable("west hall roof", ((XW0 - .8 + XW1) / 2, -ZW), ((XW0 - .8 + XW1) / 2, ZW + .8), XW1 - XW0 + .8, H2, 24, shell=.3); K.floor("west ceiling", (XW0, -ZW, XW1, ZW), H2, t=.2, role="timber")
ZS1, ZS0, XS1 = -ZW - .8, -ZW - .8 - 13.4, XW1 - .84; DIGS.append([XW0, ZS0, XS1, ZS1]); cx = (XW0 + XS1) / 2
K.mass("spring bed", rect(XW0, ZS0, XS1, ZS1), -1.7, -1.6, about="THE SACRED SPRING of Sulis Minerva, over a million litres a day of hot water from the rain of ten thousand years ago: people threw in some twelve thousand coins, and sheets of lead with curses on thieves", role="lead"); K.add("spring water", Mesh().box(cx, (ZS0 + ZS1) / 2, XS1 - XW0, ZS1 - ZS0, -.3, -.28).part(), None, "water")
for nm, a, b in (("west", (XW0 - .4, ZS0 - .8), (XW0 - .4, ZS1)), ("north", (XS1, ZS0 - .4), (XW0, ZS0 - .4)), ("east", (XS1 + .42, ZS1), (XS1 + .42, ZS0 - .8))): K.wall(f"spring {nm} wall", a, b, .8, -1.7, 11.8, [op(0, 1.4, 8.4, 9.6, ROUND), op(4.2, 1.0, 1.7, 3.7, ROUND, glass=False)] if nm == "north" else [])
K.door((XS1, ZS0 - .4), (XW0, ZS0 - .4), 4.2, 0, 1.0, 2.5, "tower", spring=2.0, head=ROUND)
barrel("spring vault", (r4(cx), r4((ZS0 + ZS1) / 2)), XS1 - XW0, ZS1 - ZS0, 5.0, 11.8); K.gable("spring roof", (cx, ZS0 - .8), (cx, ZS1 + .8), XS1 - XW0 + 1.6, 11.8, 24, shell=.3)
K.add("spring statue bases", {"type": "box", "width": .9, "length": .9, "height": 1.9, "at": [[r4(x), -1.6, r4(z), 0] for x, z in ((cx - 3, -14), (cx + 3.2, -16.5), (cx + .5, -18.8))]}, "bases of statues standing in the water", "trim")

R = K.roles; BS = ["#cdb58a", "#bda479", "#dac49c", "#a48c64"]
K.write("roman-baths", "Roman Baths, Bath", era="70 - 450", region="England (Somerset)", railing=False, site={"dig": [[r4(v) for v in d] for d in DIGS]}, signature=["great bath water", "south arcade", "great vault", "round bath"],
        about=("THE ROMAN BATHS AT BATH, Aquae Sulis, as they stood about AD 200: round the only hot spring of Britain, holy to the goddess Sulis, whom the Romans took for their Minerva, lay one of the finest baths north of the Alps. In the middle is the Great Bath, 25 m long, in a hall once vaulted with hollow bricks; to the east a lukewarm bath and two rooms with heated floors, "
               "to the west the round cold plunge, and beside it, through three windows, the spring itself, walled in and dark. One can walk from one to the next and down the steps into the water. The vaults fell when the drains were no longer kept, in the fifth or sixth century; the bath was dug out again in the 1880s and has stood open to the sky since. "
               "The great hall is measured; the western hall, the spring's chamber and most heights are estimated. (code/tools/archgen/roman_baths.py)"),
        finish_about="Honey-coloured Bath stone, red tiles, green water.", stone={"color": BS[0], "accent": BS[3], "pat": "ashlar"},
        rules=[{"parts": R["water"], "color": "#6f8f63", "accent": "#5f7f56", "pat": "plaster"}, {"parts": R["roof"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "coppi-terracotta"}, {"parts": R["vault"], "pattern": "stone/plaster", "palette": ["#dccdaf", "#cdbd9d", "#e8dcc2", "#b3a384"]},
               {"parts": R["brick"], "pattern": "stone/brick", "palette": "roman-brick"}, {"parts": R["lead"], "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": R["mosaic"], "pattern": "floors/terracotta", "palette": "roman-brick"}, {"parts": R["timber"], "pattern": "timber/boards", "palette": ["#7d6548", "#6a543b", "#8d7453", "#4a3a29"]},
               {"parts": R["paving"], "pattern": "floors/flagstones", "palette": BS}, {"pattern": "stone/ashlar", "palette": BS}])
