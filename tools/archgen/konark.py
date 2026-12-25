# THE SUN TEMPLE OF KONARK (Narasimha I of the Eastern Gangas, about 1250), COMPLETE AS BUILT: the whole temple as the Sun's chariot.
#
# SURVEYED: the Archaeological Survey's site plan (the board at the temple, scale of metres) for the shape of the platform, the walls, the stairs and the lesser
#   buildings; OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (tools/archgen/osm/konark.json) for where they stand. The two agree within a metre or two
#   but for the east stair, which OSM draws short: the board's 19 m is used.
# PUBLISHED (ASI's guide "Konarak"; K. S. Behera, "Konark: The Black Pagoda"): compound 261.2 x 164.6 m; platform "over 4 m"; 24 wheels of 2.9 m; seven horses, four on
#   the south and three on the north of the east stair; the porch 39 m high, 30.5 m square, its hall 18.2 m; pabhaga 2.7 m; roof tiers of 6, 6 and 5 pidhas, 16 players
#   on each terrace; navagraha slab 6.1 x 1.1 m; the tower's body 20 m square, its cell 10 m; throne 3.8 x 2.2 x 1.2 m; Surya 3.38 and 3.45 m; the dance hall's platform 23.8 m
#   square, 3.6 m high, its plinth 1.4 m, its hall 12 m, doors 3 m; Aruna's pillar 10.5 m, sixteen-sided.
# RECONSTRUCTED: the TOWER, after the measurement of 1628 (69 m from the ground), Fergusson's drawing of 1837 of the corner then standing and Behera's reading of it: ten
#   storeys on the corner ribs, four small towers one over the other on the next, a lion on an elephant leaping from the middle one, the ribbed amalaka on lions.
#   The roofs of the dance hall, the image shrines, the Chhaya Devi temple, the brick temple, the gates and the pavilions; the kalashas; the hall's ceiling.
# INVENTED: which figure stands where, the thickness of what is not drawn on the plan, the wall's height, the kitchen's roof, the trees.
# LEFT OUT: the erotic sculpture (musicians, women, nagas, kings and beasts stand in its places); the interior stair to the chamber over the passage; iron cramps.
# FRAME: +x east, the entrance; +z south; the temple's axis z 0; the origin the middle of the compound; y 0 the ground.
#     python3 tools/archgen/konark.py
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, write_json, index_add, tiles, split
from osmplan import ATTRIBUTION
from konark_kit import *
import konark_paint as paint

JX, DX, NX = 16.0, -12.0, 86.0                         # the middles of the porch, the tower, the dance hall
G0, PF, FL = .1, 4.3, 4.9                              # the paving; the platform; the floors of porch and sanctum
AX0, AX1, AZ0, AZ1 = -130.6, 130.6, -81.0, 83.6        # the compound


def flip(L): return [(x, -z) for x, z in reversed(L)]


# ================================================================ THE PLATFORM, a chariot's body
B, K_ = Solid(), Solid()
for r in ((-2.8, 34.8, -18, 18), (JX - 9, JX + 9, -24.4, 24.4), (30, 40, -9, 9), (-27, 3, -14.3, 14.3), (-22.5, -1.5, -28, 28), (-40, -12, -10, 10)): B.add(*r, 0, PF)
for s in S2:                                            # the banks beside the three stairs, stepping down with them
    B.add(40, 47, s * 4.05, s * 7.35, 0, PF); [K_.add(x0, x1, s * 4.05, s * 7.35, 0, h) for x0, x1, h in ((47, 53, 3.3), (53, 59, 2.1))]
    for t in S2:
        B.add(JX + t * 3.6, JX + t * 6, s * 24.4, s * 28.4, 0, PF); [K_.add(JX + t * 3.6, JX + t * 6, s * z0, s * z1, 0, h) for z0, z1, h in ((28.4, 32.4, 3.1), (32.4, 36, 1.9))]
P, T = Plan(JX, 0, 15.25, .30, 18.5 / 15.25), Plan(DX, 0, 10.0, .34, 1.12)
NECK, NISHA = (-3, 4, -5.6, 5.6), {d: T.rect(d, -6, 6, 10.4, 22.4) for d in "swn"}
class Hole:                                             # (no floor is left under the walls: they go down to the ground)
    add = staticmethod(B.cut)
for V in (P, T): V.fill(Hole, 0, PF, 1 + .2 / V.a)
for r in (NECK, *NISHA.values()): B.cut(*r, 0, PF)
part("stair banks", K_.part(), "the banks beside the stairs, stepping down with them", "core")
part("platform", B.part(walked=True), "THE PLATFORM, 4.3 m: the body of the Sun's chariot, under porch and tower alike, following their ribs", "core")
LV = [0, .45, 1.35, 2.45, 2.8, 3.55, 4.3]
WN = [(-17.2, -28), (-6.8, -28), (-22.5, -20.3), (-1.5, -23.0), (-36.4, -10), (-30.6, -10), (1.05, -18), (4.75, -18), (27.5, -18), (32.4, -18), (42.0, -7.35), (45.3, -7.35)]   # twelve on the north side, twelve on the south
NE = [(JX + 6, -24.4), (25, -24.4), (25, -18), (34.8, -18), (34.8, -9), (40, -9), (40, -7.35)]
NW = [(-40, 0), (-40, -10), (-27, -10), (-27, -14.3), (-22.5, -14.3), (-22.5, -28), (-1.5, -28), (-1.5, -18), (7, -18), (7, -24.4), (JX - 6, -24.4)]
WH = WN + [(x, -z) for x, z in WN]
for nm, L in (("platform north-east", NE), ("platform north-west", NW), ("platform south-east", flip(NE)), ("platform south-west", flip(NW))):
    terrace(nm, L, LV, .8, 3.1, WH, "the platform's face: the ledge with its march of elephants, the foot mouldings, little shrines and pilasters, the girdle, the cornice" if nm.endswith("north-east") else None)
for s in S2:                                            # the banks: the chariot's shafts, two wheels and the horses before them
    nm = "chariot side north" if s < 0 else "chariot side south"; L = [(40, -7.35), (47, -7.35)]; L2 = [(47, -7.35), (59, -7.35), (59, -4.05)]
    terrace(nm, L if s < 0 else flip(L), LV, .8, 3.1, WH, ledge=1.5); terrace(nm + " fore", L2 if s < 0 else flip(L2), [0, .45, 1.1, 1.5, 1.7, 1.75, 2.1], .7, deco=False, ledge=1.5)
    for t in S2:
        x = JX + t * 6; L = [(x, s * 24.4), (x, s * 36), (x - t * 2.4, s * 36)]; L = L if s * t > 0 else L[::-1]
        terrace(f"side stair bank {'n' if s < 0 else 's'}{'e' if t > 0 else 'w'}", L, [0, .45, 1.1, 1.4, 1.6, 1.62, 1.9], .6, deco=False, ledge=.5)
stair("east stair", (59, 0), (-1, 0), 8.1, G0, PF, 19 / 20, n=20, about="THE EAST STAIR, 19 m from the foot of the chariot's shafts to the platform")
for s in S2: stair(f"{'north' if s < 0 else 'south'} stair", (JX, s * 36), (0, -s), 7.2, G0, PF, 11.6 / 20, n=20)
W0 = wheel().part()
part("chariot wheel", {**W0, "at": rnd([[x, 1.925, z + (.32 if z > 0 else -.32), 0 if z > 0 else PI] if abs(z) not in (20.3, 23.0) else [x + (-.32 if x < -10 else .32), 1.925, z, -Q if x < -10 else Q] for x, z in WH])}, "THE TWENTY-FOUR WHEELS, 2.95 m: twelve pairs, a month each; six on either side of the tower's platform, four of the porch's, two of the east stair", "wheel")
for i, x in enumerate((48.6, 51.5, 54.4, 57.3)): fig("chariot horse", 2.45, [x, .45, 8.1, 0], "horses")
for i, x in enumerate((49.0, 52.8, 56.6)): fig("chariot horse", 2.45, [x, .45, -8.1, 0], "horses")

box("horse props", .4, .4, 1.0, [[x, .45, z, 0] for z, X in ((8.1, (48.5, 51.4, 54.3, 57.2)), (-8.1, (48.9, 52.7, 56.5))) for x in X], "the block of stone left under each horse's belly", "stone")

# ================================================================ THE PORCH (jagamohana)
J = Solid()
PIT = lambda nm, P, y0, y1, W, k: (P.fill(W, 0, y1, 1 + .2 / P.a), part(nm, closed(lambda e: P.ring(e), prof(PISTHA, y0, y1 - y0, k)).part(), role="carved"))
PIT("porch plinth", P, PF, FL, J, .8)
bada("porch", P, J, [FL, FL, 7.6, 10.9, 11.9, 14.9, 18.1], 1.0, "THE PORCH's wall in its five parts: foot, lower wall, girdle, upper wall, eaves courses")
P.fill(J, PF, 18.1, raha="ens")
J.add(*NECK, 0, 18.0)                 # the neck to the tower
TI = [(16.4, 13.2, 6, .72, 2.2, 11.0), (12.4, 9.7, 6, .62, 1.9, 8.0), (8.9, 6.9, 5, .54, 0, 0)]
y = pidha_roof("porch", P, J, 18.1, TI, "THE STEPPED ROOF: tiers of six, six and five slabs, armies and elephants marching along their edges, a terrace of players between", crests=True)
# the hall and its four doorways
H = 9.1
YC = 13.9                                              # the ceiling, borne on the iron beams
J.cut(JX - H, JX + H, -H, H, FL, YC)
for i in range(8): h = 2.5 - .22 * i; J.cut(JX - h, JX + h, -h, h, YC + .45 * i, YC + .45 * (i + 1))
for d in "ens":
    J.cut(*P.rect(d, -1.4, 1.4, H - .1, 17.4), FL, 10.0); J.cut(*P.rect(d, -2.9, 2.9, 17.3, 18.7), FL, 12.2)
    for i in range(7): w = 2.9 - .37 * i; J.cut(*P.rect(d, -w, w, 17.3, 18.7), 12.2 + .38 * i, 12.58 + .38 * i)
    f = lambda u, y, o, turn=0.0: [*P.at(d, u, y, o)[:3], P.at(d, u, y, o)[3] + turn]
    frame(2.4, 4.8, 7, .24, .62, f(0, FL, 17.3), "chlorite")
    piece("nine planets slab", lambda w: boxes((0, .5, w, 1.0, 0, 1.1), *((-w / 2 + w * (i + .5) / 9 + t * .27, 1.02, .07, .1, .08, .82) for i in range(9) for t in S2), (0, 1.03, w * .98, .14, .86, 1.0)), (6.1,), f(0, 11.1, 17.6), "chlorite")
    for i in range(9): fig("sitter", .66, f(-3.05 + 6.1 * (i + .5) / 9, 11.2, 18.58), "chlorite")
    fig("seated Surya", 1.75, f(0, 12.08, 18.0), "chlorite"); fig("sitter", .5, f(0, FL + 4.86, 17.62), "chlorite")
    for s in S2:
        fig("door guard", 1.5, f(s * 2.3, FL + .02, 17.85), "chlorite")
        piece("portal pilaster", lambda h: boxes((0, .5, 1.3, 1.0, 0, .45), (0, .45, 1.15, .9, .45, .8), (0, .5, 1.3, 1.0, .8, 1.15), (0, .4, .9, .8, 1.15, h - 1.2), (0, .42, .5, .95, 1.5, h - 1.6), (0, .45, 1.2, .9, h - 1.2, h - .85), (0, .45, 1.0, .9, h - .85, h - .5), (0, .5, 1.4, 1.0, h - .5, h)), (6.4,), f(s * 3.75, FL, 18.5), "carved")
        fig("naga", 2.6, f(s * 3.75, FL + 1.3, 19.42)); fig("vidala", 2.2, f(s * 4.58, 13.4, 18.7, -Q)) if d == "e" else None
    M = Mesh(); arch = []
    for i in range(57):
        t = PI * i / 56; c = abs(math.sin(t * 7)); r = 2.95 + .42 * c; arch.append([(r * math.cos(t), r * math.sin(t), .0), (3.75 * math.cos(t), 3.75 * math.sin(t), .0), (3.75 * math.cos(t), 3.75 * math.sin(t), .5), (r * math.cos(t), r * math.sin(t), .42)])
    piece("portal arch", lambda _: Mesh().rings(arch), (1,), f(0, 11.3, 18.5), "carved")
    piece("portal arch crest", lambda w: crest(w, 1.0, .3), (1.6,), f(0, 14.9, 18.6), "carved")
    part(f"porch portal cornice {d}", opened(lambda e: P.raha(d, e), prof(CORN, 16.5, 1.6, 1.4)).part(), role="carved"); part(f"porch portal foot {d}", opened(lambda e: P.raha(d, e)[:2] + [P.at(d, -2.95, 0, P.R[1] * P.a + e)[::2]], prof(PABHAGA, FL, 1.2, .3), opened(lambda e: [P.at(d, 2.95, 0, P.R[1] * P.a + e)[::2]] + P.raha(d, e)[2:], prof(PABHAGA, FL, 1.2, .3))).part(), role="carved")
    x, z = OUT[d]; stair(f"porch steps {d}", P.at(d, 0, 0, 20.3)[::2], (-x, -z), 5.0, PF, FL, .4, n=3)
    p = P.at(d, 0, FL, 17.2); door(p[0], FL, p[2], p[3], 2.4, 4.8)
for d in "ens": J.add(*P.rect(d, -1.4, -1.2, 16.9, 17.35), FL, 10.0); J.add(*P.rect(d, 1.2, 1.4, 16.9, 17.35), FL, 10.0); J.add(*P.rect(d, -1.4, 1.4, 16.9, 17.35), FL + 4.8, 10.0)
# the players' terraces: a woman over each rib, the dancing Bhairavas at the ends of the middle ones, women and little shrines on the wall behind
yk = 18.1
for ti, (a0, a1, n, pt, kh, ka) in enumerate(TI[:2]):
    yk += n * pt; s1, s2 = a1 / P.a, ka / P.a
    for si, d in enumerate("snew"):
        for t in S2:
            for m, (u, o) in enumerate((((P.A[0] + P.A[1]) / 2, 1.0), ((P.K[0] + P.K[1]) / 2, P.K[1]))): fig(f"player {(si * 3 + m * 2 + ti * 2 + (t > 0)) % 5}", (2.1, 1.9)[ti], P.at(d, t * u * a1, yk - .05, o * a1 - 1.05 * (1, .85)[ti]), "players")
            if ti == 0: fig("bhairava", 2.2, P.at(d, t * (P.R[0] * a1 - .5), yk - .05, P.R[1] * a1 - 1.0), "players")
            for (u0, u1), o in ((P.A, 1.0), (P.K, P.K[1])):
                w = (u1 - u0) * ka
                for v in (.2, .8): piece("wall pilaster", pilaster, (kh, .22, .14), P.at(d, t * (u0 * ka + w * v), yk, o * ka))
                piece("wagon-roofed shrine", mundi, (w * .36, kh * .95, .2), P.at(d, t * (u0 + u1) / 2 * ka, yk, o * ka)); fig("sitter", kh * .28, P.at(d, t * (u0 + u1) / 2 * ka, yk + .1 * kh, o * ka + .06))
        part(f"porch bell of the middle rib {ti + 1}{d}", (lambda M, r: amla(M.lathe([(r * .8, -.2), (r * .8, .15 * r)], 16) and fluted(M, [(r * .8, .1 * r), (r, .18 * r), (r, .32 * r), (r * .7, .62 * r), (r * .5, .7 * r)], 14, .08), r * .56, .7 * r, .22 * r, 14).lathe([(r * .4, .9 * r), (r * .1, 1.02 * r), (0, 1.1 * r)], 12))(Mesh(), (2.5, 2.0)[ti]).part(at=rnd([P.at(d, 0, yk, P.R[1] * a1 - (3.0, 2.4)[ti])])), "the bells that crown each tier's middle rib" if ti == 0 and d == "s" else None, "ribs")
    yk += kh
tipj = crown("porch", JX, 0, y, 6.0, 39.0 - y, 60, "THE PORCH'S CROWN: the fluted bell in two rolls borne by eight lions, the amalaka by seated figures, the cap at 39 m; the pot over it is restored", role="ribs", lions=8)
for i in range(8): t = PI * i / 4; fig("sitter", 1.05, [JX + 2.95 * math.cos(t), y + .5 * (39 - y), 2.95 * math.sin(t), Q - t])
# inside: four piers, the iron beams, the ceiling over the aisles; the nave open to the corbelled vault
piece("hall pier", lambda h: boxes((0, 0, 2.6, 2.6, 0, .5), (0, 0, 2.35, 2.35, .5, .9), (0, 0, 2.1, 2.1, .9, h - 1.2), (0, 0, 2.4, 2.4, h - 1.2, h - .8), (0, 0, 2.7, 2.7, h - .8, h)), (8.58,), [JX - 3.6, FL, -3.6, 0], "plaster")
for x, z in ((3.6, -3.6), (3.6, 3.6), (-3.6, 3.6)): next(v for k, v in KIT.items() if k[0] == "hall pier")[1].append([JX + x, FL, z, 0])
cap = YC - .42
box("hall iron beams", 2 * H + .3, .34, .42, [[JX, cap, s * z, 0] for z in (2.85, 4.35) for s in S2], "THE IRON BEAMS, forged of short bars, borne by the piers' capitals and let into the walls, the ceiling's slabs upon them; several still lie in the court", "iron")
box("hall cross irons", .34, 5.36, .42, [[JX + s * x, cap, 0, 0] for x in (2.85, 4.35) for s in S2], None, "iron"); box("hall aisle irons", .34, H - 4.52 + .15, .42, [[JX + s * x, cap, t * (4.52 + (H - 4.37) / 2), 0] for x in (2.85, 4.35) for s in S2 for t in S2], None, "iron")
part("hall ceiling lotus", Mesh().rings([[(r * (1 + (.12 if k % 2 else 0)) * math.cos(PI * k / 12), yy, r * (1 + (.12 if k % 2 else 0)) * math.sin(PI * k / 12)) for k in range(24)] for r, yy in ((.8, .0), (.74, -.12), (.45, -.14), (.4, -.3), (.1, -.36))]).part(at=[[JX, YC + 3.6, 0, 0]]), "the vault of the middle bay: corbelled courses closed by a lotus slab (the hall's own ceiling has fallen; its form here is a guess)", "plaster")
for s in S2:
    for sd in "snew": piece("hall wall moulding", lambda w: boxes((0, .08, w, .2, 0, .18), (0, .05, w, .14, .18, .34)), (7.6 if sd != "w" else 6.7,), dv.off([JX, 0, 0, YAW[sd]], s * (5.3 if sd != "w" else 5.75), FL + 1.5, -H, PI), "plaster")
LAMP = lambda: Mesh().lathe([(.26, 0), (.26, .06), (.1, .14), (.05, .3), (.09, .5), (.04, .62), (.045, .95), (.21, 1.02), (.23, 1.07), (.05, 1.05), (.04, 1.3), (.15, 1.35), (.17, 1.4), (.04, 1.38), (.05, 1.55), (0, 1.7)], 8).part()
part("lamp stands", {**LAMP(), "at": rnd([[JX + x, FL, z, 0] for x in (-6.4, 6.4) for z in (-2.2, 2.2)])}, "brass lamps of oil", "brass")

# ================================================================ THE TOWER (rekha deul)
E = Solid()
PIT("tower plinth", T, PF, FL, E, .8)
bada("tower", T, E, [FL, FL, 8.8, 12.9, 14.1, 18.0, 22.0], 1.05, "THE TOWER's wall, lost above the first few metres; its five parts after what is left of it")
T.fill(E, PF, 22.0)
yt = rekha("tower", T, E, 22.0, 32.0, .62, 10, "THE TOWER, lost since the 17th to 19th centuries, RECONSTRUCTED: ribs rising unbroken, ten storeys of courses on the corners, each closed by a ribbed disc, 69 m to its lotus as measured in 1628", minis=4)
for d in "snew":
    part(f"tower rib courses {d}", opened(lambda e: T.raha(d, e), prof(BARANDA, 18.0, 4.0, .9)).part(), role="carved") if d != "e" else None
    M = Mesh(); hs = lambda w, h: [(-w * .3, 0), (w * .3, 0)] + [(w / 2 * math.cos(math.radians(-40 + 260 * k / 14)), h * .45 + h * .5 * math.sin(math.radians(-40 + 260 * k / 14))) for k in range(15)]
    M.plate(hs(5.2, 5.0), -.8, .35, k=.95).plate(hs(3.4, 3.2), .3, .6, 0, .7, k=.9).box(0, .2, 6.2, 1.0, -.7, 0).box(0, .2, 5.4, .8, -1.1, -.7)
    part(f"tower great window {d}", M.part(at=rnd([T.at(d, 0, 24.0, T.R[1] * 9.93)])), "the great chaitya window on each middle rib" if d == "s" else None, "carved"); fig("sitter", 1.7, T.at(d, 0, 25.4, T.R[1] * 9.93 + .55))
    yl, k = (37.5, 5.4) if d == "e" else (32.4, 4.4); fr = lambda yy: T.R[1] * 10 * (1 - .38 * ((yy - 22) / 32) ** 2.7)
    part(f"tower lion bracket {d}", boxes((0, 0, 2.6, 4.2, -.9, -.45, 1.05), (0, 0, 3.0, 4.6, -.45, 0)).part(at=rnd([T.at(d, 0, yl, fr(yl) + .2)])), None, "carved"); p = T.at(d, 0, yl - .05, fr(yl) + .9); fig("leaping lion", k, [*p[:3], p[3] - Q])
tip = crown("tower", DX, 0, 54.0, 7.1, 9.2, 48, "the great AMALAKA on its neck, lions at the corners and the Sun's four seated forms between, the cap and the pot", pot=4.4, bell=False, role="ribs")
for sx in S2:
    for sz in S2: fig("roof lion", 2.0, [DX + sx * 4.75, 53.95, sz * 4.75, math.atan2(-sz, sx)])
for d in "snew": fig("sitter", 2.0, T.at(d, 0, 53.95, 5.75))
part("tower lotus", Mesh().lathe([(.09, 0), (.08, .45), (.3, .55), (.52, .95), (.3, 1.0), (.2, 1.05), (.12, 1.35), (0, 1.55)], 12).part(at=[[DX, r4(tip - .15), 0, 0]]), "the lotus on the iron rod that held it", "gold")
part("tower banner", Mesh().rings([[(x, y0 + dy, .02 + zz + t) for dy, t in ((0, 0), (h, 0), (h, .03), (0, .03))] for x, y0, h, zz in ((.1, 0, 1.1, 0), (-.6, -.1, .95, .12), (-1.2, -.25, .7, -.08), (-1.8, -.45, .4, .08), (-2.3, -.6, .1, 0))]).box(0, 0, .5, .5, -.8, 1.0).part(at=[[DX, r4(tip - 1.4), 0, 0]]), "the banner of the spire", "banner")
# the sanctum: the cell, its corbels, the way in from the porch
E.cut(DX - 5, DX + 5, -5, 5, FL - .04, 14.0)
for i in range(14): h = 5 - 2.6 * (i + 1) / 14; E.cut(DX - h, DX + h, -h, h, 14 + .5 * i, 14.5 + .5 * i)
E.add(-3, 1.2, -5.6, 5.6, 0, 18.0)
for W in (J, E): W.cut(DX + 4.9, JX - 9.0, -1.4, 1.4, FL - .04, 9.6); W.cut(1.6, JX - 9.0, -2.3, 2.3, FL, 10.0)
E.add(.9, 1.6, -5.6, 5.6, FL, 18.0); E.cut(.8, 1.7, -1.2, 1.2, FL - .04, FL + 4.5); J.cut(.85, 1.65, -1.2, 1.2, FL - .04, FL + 4.5); J.cut(-3, .95, -1.4, 1.4, FL - .04, 9.6)
frame(2.4, 4.5, 5, .2, .5, [1.6, FL, 0, Q], "chlorite"); door(1.25, FL, 0, Q, 2.4, 4.5)
box("passage iron beams", .22, 3.2, .24, [[x, 9.36, 0, 0] for x in (-5.2, -3.2, -1.2)], "the three iron beams under the passage's stone ceiling", "iron")
box("passage floor", 13.92, 2.8, .04, [[-.04, FL - .04, 0, 0]], "the passage and the cell, floored in chlorite", "chlorite floor"); box("cell floor", 10, 10, .04, [[DX, FL - .04, 0, 0]], None, "chlorite floor")
KA = Solid(); KA.add(-3, 1.2, -5.9, 5.9, 18.0, 18.5); KA.add(-2.6, .9, -5.0, 5.0, 18.5, 19.4); KA.add(-2.4, .7, -3.8, 3.8, 19.4, 20.3); KA.add(-2.4, .5, -2.4, 2.4, 20.3, 21.2); part("neck roof", KA.part(), "the roof of the neck between porch and tower")
for s in S2: fig("leaping lion", 3.4, [-.55, PF, s * 6.9, -s * Q]); fig("maiden 0", 2.4, [-.55, 13.0, s * 5.62, 0 if s > 0 else PI])
# the throne and the image
TH = DX - 2.6
def thronefoot():
    M = boxes((0, 0, 4.1, 2.5, .1, .3), (0, 0, 3.8, 2.2, .3, .42), (0, 0, 3.4, 1.8, .42, .86), (0, 0, 3.7, 2.1, .86, .98), (0, 0, 3.8, 2.2, .98, 1.2))
    for u in (-1.6, -.95, -.32, .32, .95, 1.6): M.box(u, 1.0, .12, .3, .42, .86)
    for v in (-.9, -.3, .3, .9):
        for s in S2: M.box(s * 1.75, v, .2, .1, .42, .86)
    return M
part("throne", thronefoot().part(at=[[r4(TH), FL, 0, r4(Q)]]), "THE THRONE of the Sun, 3.8 by 2.2 by 1.2 m, of chlorite: a frieze of elephants, pillared bays with the king and his court; empty today", "chlorite")
box("throne frieze", 4.3, 2.7, .2, [[TH, FL, 0, Q]], None, "chlorite")
for i, u in enumerate((-1.28, -.64, 0, .64, 1.28)): fig("sitter" if i == 2 else ("maiden 4" if u < 0 else "maiden 3"), .4, dv.off([TH, FL, 0, Q], u, .43, .87), "chlorite")


def image(nm, at, kind="surya", h=2.7, w=1.8, H_=3.4, role="chlorite", att=True):
    """an image of the Sun on its slab: the halo's flames, the four women, the seven horses on the pedestal's face"""
    M = Mesh().plate([(-w / 2, 0), (w / 2, 0), (w / 2, H_ * .74), (w * .36, H_ * .9), (0, H_), (-w * .36, H_ * .9), (-w / 2, H_ * .74)], -.35, 0, k=.97)
    hy = .1 + h * .86 if kind == "surya" else H_ * .8
    M.rings([[(r * math.cos(t), hy + r * math.sin(t), z) for r, z in ((.2 * w, .0), (.3 * w * (1 + .1 * (k % 2)), .0), (.29 * w, .1), (.2 * w, .08))] for k, t in ((k, 2 * PI * k / 32) for k in range(32))], loop=True)
    part(nm, M.part(at=rnd([at])), None, role); fig(kind, h, dv.off(at, 0, .1, .12), role)
    if att:
        for u, k in ((-.4, 4), (-.27, 3), (.27, 2), (.4, 4)): fig(f"maiden {k}", .3 * h, dv.off(at, u * w, -.01, .14), role)
        for i in range(7): p = dv.off(at, (i - 3) * w * .13, -.42, .12); fig("frieze horse", .42, [*p[:3], p[3] - Q], role)


FIG["frieze horse"] = (lambda: carve.horse("gallop", False, .045), 56)
box("image pedestal", 1.7, 1.2, .5, [[TH, FL + 1.2, 0, Q]], None, "chlorite")
image("image of the Sun", [TH, FL + 1.7, 0, Q], "surya", 2.5, 1.9, 3.3)
part("cell lamps", {**LAMP(), "at": rnd([[DX + 1.2, FL, s * 2.9, 0] for s in S2])}, None, "brass")

def sun_throne(at):
    """the Sun seated on a lotus, before a throne's back: two posts, a beam with makaras' heads, the round halo with its flames"""
    M = Mesh()
    for i, (r, y) in enumerate(((.5, 0), (.5, .09))): M.rings([[(q * (1 + (.12 if k % 2 else 0)) * math.cos(PI * k / 14), y + yy, .1 + .8 * q * (1 + (.12 if k % 2 else 0)) * math.sin(PI * k / 14)) for k in range(28)] for q, yy in ((r * .8, 0), (r * (1.08 - .08 * i), .09 if i else .05), (r * .84, .13 if i else .1))])
    for s in S2: M.box(s * .52, -.36, .13, .14, 0, .92, .85).box(s * .52, -.36, .2, .18, 0, .1).box(s * .6, -.36, .34, .16, .9, 1.04, .8)
    M.box(0, -.4, .95, .07, 0, .92).box(0, -.36, 1.05, .15, .9, 1.02)
    M.rings([[(r * f * math.cos(t), 1.02 + r * f * math.sin(t), z) for r, z in ((.0001, -.42), (.46, -.42), (.46, -.33), (.36, -.33), (.33, -.36), (.0001, -.36))] for k in range(33) for t, f in ((PI * k / 32, 1 + (.13 if k % 2 else 0)),)])
    part(f"lotus throne {len(D.parts)}", M.part(at=rnd([at])), None, "chlorite"); fig("seated Surya", 1.2, dv.off(at, 0, .2, .05), "chlorite")


# ---- the three image shrines (nisha) before the tower's south, west and north faces: a cell below, a terrace up a double stair, the Sun in his niche
TR = 7.7
for d, kind, about in (("s", "surya", "THE SHRINE OF THE MORNING SUN, south: a cell below, a double stair, the Sun 3.4 m high in his niche; its roof is restored"), ("w", "surya", None), ("n", "surya riding", None)):
    nm = {"s": "south", "w": "west", "n": "north"}[d]; S = Solid(); r = lambda *a: T.rect(d, *a)
    S.add(*NISHA[d], 0, TR); S.cut(*r(-2, 2, 15, 19.6), PF + .05, 7.2); S.cut(*r(-.7, .7, 19.5, 22.6), PF + .05, 6.7); S.add(*r(-1.3, 1.3, 22.3, 24.2), 7.35, TR)
    c = T.at(d, 0, 0, 15.7); V = Plan(c[0], c[2], 4.6, .34, 1.02, .97)
    S.add(*r(-4.45, 4.45, 11.0, 20.15), TR, 12.2); S.cut(*r(-3.55, 3.55, 11.1, 19.25), TR, 12.0); S.cut(*r(-.9, .9, 19, 21), TR, 10.9); S.cut(*r(-5, 5, 14.9, 16.5), TR, 10.9)
    E.cut(*r(-1.35, 1.35, 9.3, 11.4), TR, 12.0); S.cut(*r(-1.35, 1.35, 9.3, 11.2), TR, 12.0)
    top = pidha_roof(f"{nm} shrine", V, S, 12.2, [(5.3, 3.5, 5, .42, .7, 2.9), (3.3, 2.2, 4, .38, 0, 0)]); crown(f"{nm} shrine", c[0], c[2], top, 1.9, 2.5, 20, role="ribs")
    part(f"{nm} shrine walls", S.part(), about, "wall")
    for L in ([(-6, 22.4), (-6, 11.6)], [(6, 11.6), (6, 22.4)]): terrace(f"{nm} shrine {'west' if L[0][0] < 0 else 'east'} flank", T.turn(L, "swne".index(d)), [PF, PF + .12, PF + .8, PF + 1.75, PF + 2.05, PF + 2.8, TR], .55, 3.0, ledge=.35)
    part(f"{nm} shrine foot", Mesh().put(*(lambda M: (M.V, M.F))(opened(lambda e: shift(T.turn([(4.45, 16.9), (4.45, 20.15), (1.2, 20.15)][::1], "swne".index(d)), e), prof(PABHAGA_S, TR, .9, .4)))).put(*(lambda M: (M.V, M.F))(opened(lambda e: shift(T.turn([(-1.2, 20.15), (-4.45, 20.15), (-4.45, 16.9)], "swne".index(d)), e), prof(PABHAGA_S, TR, .9, .4)))).part(), role="carved")
    part(f"{nm} shrine eaves", closed(lambda e: V.turn([(-4.45 - e, -4.7), (-4.45 - e, 4.45 + e), (4.45 + e, 4.45 + e), (4.45 + e, -4.7)], "swne".index(d)), prof(CORN, 11.2, 1.0, .8)).part(), role="carved")
    for s in S2:
        p = T.at(d, s * (1.3 + 16 * .285), 0, 23.3); q = T.at(d, 0, 0, 23.3); l = math.hypot(q[0] - p[0], q[2] - p[2])
        stair(f"{nm} shrine stair {'a' if s < 0 else 'b'}", (p[0], p[2]), ((q[0] - p[0]) / l, (q[2] - p[2]) / l), 1.8, PF, TR, .285, n=16)
        for v in (.36, .7):
            piece("shrine pilaster", pilaster, (3.4, .4, .2), T.at(d, s * 4.45 * (v + .24), TR, 20.15), "carved")
        piece("wagon-roofed shrine", mundi, (1.3, 3.2, .2), T.at(d, s * 3.3, TR, 20.15)); fig("sitter", .95, T.at(d, s * 3.3, TR + .33, 20.2))
    piece("image shrine lintel", lambda w: boxes((0, .15, w, .3, 0, .35), (0, .2, w * .8, .4, .35, .55), (0, .15, w * .5, .3, .55, .8)), (2.6,), T.at(d, 0, 10.95, 20.15), "chlorite")
    box(f"{nm} image pedestal", 2.3, 1.35, .72, [T.at(d, 0, TR, 10.35)], None, "chlorite")
    image(f"{nm} image of the Sun", T.at(d, 0, TR + .72, 10.1), kind, 2.6 if kind == "surya" else 2.2, 1.8 if kind == "surya" else 2.3, 3.4)
    p = T.at(d, 0, PF, 17.3); box(f"{nm} cell altar", 1.6, .9, .7, [T.at(d, 0, PF + .05, 15.6)], None, "chlorite"); sun_throne(T.at(d, 0, PF + .75, 15.6))
    p, q = r(-3.55, 3.55, 11.2, 19.25)[:2], r(-3.55, 3.55, 11.2, 19.25)[2:]; air(f"{nm} shrine air", min(p), max(p), min(q), max(q), TR, 12.0)
    q = r(-1.35, 1.35, 9.3, 11.2); air(f"{nm} niche air", min(q[:2]), max(q[:2]), min(q[2:]), max(q[2:]), TR, 12.0); q = r(-2, 2, 15, 19.6); air(f"{nm} cell air", min(q[:2]), max(q[:2]), min(q[2:]), max(q[2:]), PF + .05, 7.2)
    p = T.at(d, 0, PF, 22.3); door(p[0], PF + .05, p[2], p[3], 1.4, 2.3); p = T.at(d, 0, TR, 19.7); door(p[0], TR, p[2], p[3], 1.8, 3.2)
part("porch walls", J.part(), "THE PORCH (jagamohana), 30.5 m square and 39 m high: the part that stands today", "wall")
part("tower walls", E.part(), "THE TOWER's masonry, 20 m square, round a cell of 10 m", "wall")
air("hall air", JX - H, JX + H, -H, H, FL, YC); air("vault air", JX - 2.5, JX + 2.5, -2.5, 2.5, YC, 17.5); air("cell air", DX - 5, DX + 5, -5, 5, FL, 21); air("passage air", DX + 5, JX - 9.1, -2.3, 2.3, FL, 9.8)
for d in "ens": q = P.rect(d, -1.4, 1.4, H, 17.1); air(f"doorway air {d}", min(q[:2]), max(q[:2]), min(q[2:]), max(q[2:]), FL, 10)

# ================================================================ THE BEASTS AT THE STAIRS, ARUNA'S PILLAR
ped = lambda L, w, h: boxes((0, 0, L, w, 0, .25), (0, 0, L - .2, w - .2, .25, .5), (0, 0, L - .5, w - .5, .5, h - .3), (0, 0, L - .25, w - .25, h - .3, h - .15), (0, 0, L, w, h - .15, h))
for s in S2:
    for t in S2:
        fig("war elephant" if s < 0 else "war horse", 3.3, [JX + t * 8.6, 1.25, s * 38.4, -s * Q], "beasts"); piece("beast pedestal", ped, (4.0, 2.9, 1.25), [JX + t * 8.6, 0, s * 38.4, Q], "carved")
    fig("gajasimha", 2.95, [62.6, 1.6, s * 6.6, 0], "beasts"); piece("beast pedestal", ped, (3.2, 2.0, 1.6), [62.6, 0, s * 6.6, 0], "carved")
AR = 66.0
M = boxes((0, 0, 3.6, 3.6, 0, .35), (0, 0, 2.7, 2.7, .35, .6), (0, 0, 2.5, 2.5, .6, .85), (0, 0, 2.2, 2.2, .85, 1.25), (0, 0, 2.5, 2.5, 1.25, 1.55))
M.lathe([(1.05, 1.55), (1.1, 1.75), (.75, 1.95), (.42, 2.05)], 16).lathe([(.33, 2.0), (.3, 8.6)], 16).lathe([(.34, 8.55), (.36, 8.7), (.31, 8.75), (.36, 8.85), (.33, 8.95), (.62, 9.3), (.58, 9.4)], 16).box(0, 0, 1.05, 1.05, 9.4, 9.55).box(0, 0, .8, .8, 9.55, 9.7)
part("Aruna's pillar", M.part(at=[[AR, G0, 0, 0]]), "ARUNA'S PILLAR, a sixteen-sided shaft of one chlorite stone, the Sun's charioteer kneeling at its head, his face to his master: 10.5 m; at Puri, before Jagannatha's gate, since the 18th century", "chlorite")
fig("aruna", .95, [AR, G0 + 9.56, 0, -Q], "chlorite")
for x in S2:
    for z in S2: fig("vidala", .75, [AR + x * 1.0, G0 + 1.5, z * 1.0, math.atan2(-z, x)], "chlorite")

# ================================================================ THE DANCE HALL (nata mandira)
NP, NF, N, NB = 3.9, 5.3, Solid(), Solid()
NB.add(NX - 11.9, NX + 11.9, -11.9, 11.9, 0, NP); NB.add(NX - 8.9, NX + 8.9, -8.9, 8.9, NP, NF); NB.add(72.1, 74.2, -1.6, 1.6, 0, NP); NB.cut(NX - 8.2, NX + 8.2, -8.2, 8.2, 0, NF)
part("dance hall platform", NB.part(walked=True), None, "wall")
V = Plan(NX, 0, 8.2, .42, 1.04)
N.add(NX - 8.2, NX + 8.2, -8.2, 8.2, 0, 11.6)
top = pidha_roof("dance hall", V, N, 11.6, [(9.3, 6.6, 5, .5, 1.3, 5.4), (5.9, 4.0, 4, .46, 0, 0)], "the DANCE HALL'S ROOF, restored as a stepped one of two tiers (pieces of it were found in 1906)")
N.cut(NX - 6, NX + 6, -6, 6, NF, 11.42)
for i in range(6): h = 1.75 - .1 * i; N.cut(NX - h, NX + h, -h, h, 11.42 + .35 * i, 11.77 + .35 * i)
for d in "snew":
    N.cut(*V.rect(d, -1.5, 1.5, 5.9, 8.9), NF, 9.9)
    for s in S2:
        if d != "n": N.cut(*V.rect(d, s * 2.9, s * 4.8, 5.9, 8.9), NF, 9.9)
        N.add(*V.rect(d, s * 1.5, s * 2.9, 6.0, 8.45), NF, 9.95)
        piece("dance hall pillar face", lambda w, h: boxes((0, .1, w * 1.15, .3, 0, .3), (0, .08, w, .24, .3, .55), (0, .1, w * 1.15, .3, .55, .85), (0, .05, w * .5, .26, .85, h - 1.0), (0, .1, w * 1.1, .3, h - 1.0, h - .7), (0, .12, w * 1.3, .4, h - .7, h - .4), (0, .18, w * 1.5, .55, h - .4, h)), (1.4, 4.7), V.at(d, s * 2.2, NF, 8.45), "carved")
        fig(f"maiden {(5, 0, 3, 5)[('snew'.index(d) + (s > 0)) % 4]}", 2.3, V.at(d, s * 2.2, NF + 1.0, 8.6))
        piece("wagon-roofed shrine", mundi, (1.35, 2.3, .22), V.at(d, s * 6.5, NF + 1.0, 8.2)); fig("sitter", .7, V.at(d, s * 6.5, NF + 1.25, 8.26))
        piece("stepped shrine", pidha_mundi, (1.25, 2.0, .22), V.at(d, s * 6.5, NF + 3.4, 8.2)); fig(f"maiden {('snew'.index(d) * 2 + (s > 0)) % 6}", .82, V.at(d, s * 6.5, NF + 3.58, 8.26))
        for t in S2: piece("wall pilaster", pilaster, (4.6, .3, .2), V.at(d, s * 6.5 + t * 1.2, NF + .9, 8.2))
        if d == "n": piece("stepped shrine", pidha_mundi, (1.3, 3.6, .22), V.at(d, s * 3.85, NF + .5, 8.2)); fig("maiden 5", 1.5, V.at(d, s * 3.85, NF + .82, 8.26))
    q = "swne".index(d); foot = Mesh()
    opened(lambda e: shift(V.turn([(2.95, 8.2), (8.2, 8.2), (8.2, 2.95)][::-1], q), e), prof(PABHAGA_S, NF, .95, .35), foot) if d == "n" else opened(lambda e: shift(V.turn([(8.2, 4.85), (8.2, 8.2), (4.85, 8.2)], q), -e), prof(PABHAGA_S, NF, .95, .35), foot)
    part(f"dance hall foot {d}", foot.part(), role="carved")
    x, z = OUT[d]
    stair(f"dance hall steps {d}", V.at(d, 0, 0, 10.8)[::2], (-x, -z), 3.4, NP, NF, .27, n=7)
    piece("dance hall lotus lintel", lambda w: boxes((0, .2, w, .5, 0, .4), (0, .25, w * .9, .6, .4, .7)), (3.0,), V.at(d, 0, 9.85, 8.15), "carved"); fig("sitter", .62, V.at(d, 0, 10.5, 8.4))
sq = lambda a: (lambda e: [(NX - a - e, -a - e), (NX - a - e, a + e), (NX + a + e, a + e), (NX + a + e, -a - e)])
part("dance hall eaves", closed(sq(8.2), prof(CORN, 10.4, 1.2, 1.6)).part(), role="carved")
for d in "snew":
    q = "swne".index(d); part(f"dance hall plinth {d}", opened(lambda e: shift(V.turn([(8.9, 1.75), (8.9, 8.9), (1.75, 8.9)], q), -e), prof(CORN, NP, NF - NP, .5)).part(), role="carved")
part("dance hall walls", N.part(), "THE DANCE HALL on its platform of 23.8 m: sixteen carved pillars and piers round a hall of 12 m, open on three sides", "wall")
LN = [0, .35, 1.15, 2.25, 2.6, 3.3, 3.9]
for nm, L in (("dance platform north-east", [(NX + 2.5, -11.9), (NX + 11.9, -11.9), (NX + 11.9, -2.5)]), ("dance platform north-west", [(NX - 11.9, -6.9), (NX - 11.9, -11.9), (NX - 2.5, -11.9)])): terrace(nm, L, LN, .7, 2.3, ledge=.45); terrace(nm.replace("north", "south"), flip(L), LN, .7, 2.3, ledge=.45)
stair("dance hall east stair", (NX + 11.9 + 18 * .42, 0), (-1, 0), 3.8, G0, NP, .42, n=18, about="the stairs to the dance hall: straight on three sides, a double one toward the temple, where Aruna's pillar stood in the way")
for s in S2:
    stair(f"dance hall {'north' if s < 0 else 'south'} stair", (NX, s * (11.9 + 18 * .3)), (0, -s), 3.6, G0, NP, .3, n=18); stair(f"dance hall west stair {'a' if s < 0 else 'b'}", (73.1, s * (1.6 + 18 * .28)), (0, -s), 2.0, G0, NP, .28, n=18)
    for (x, z, L, yaw) in ((NX + 11.9 + 3.78, s * 2.2, 7.6, 0), (NX - 2.1, s * (11.9 + 2.7), 5.4, Q), (NX + 2.1, s * (11.9 + 2.7), 5.4, Q)):   # their parapets
        up = 1 if yaw == 0 else s; e0, e1 = -L / 2, L / 2
        part(f"dance stair parapet {len(D.parts)}", Mesh().rings([[(x + (e if yaw == 0 else w), yy, z + (w if yaw == 0 else e)) for e, yy in ((up * e0, 0), (up * e1, 0), (up * e1, .75), (up * (e1 - .9), .75), (up * e0, NP + .55))] for w in (-.2, .2)]).part())
    for u in (-1.15, 0, 1.15) if s > 0 else (): fig(f"player {int(u + 2)}", 1.7, [72.08, .95, u, -Q])
crown("dance hall", NX, 0, top, 3.2, 3.6, 26, role="ribs")
for x in S2:
    for z in S2:
        piece("dance hall pier", lambda h: boxes((0, 0, 1.9, 1.9, 0, .4), (0, 0, 1.7, 1.7, .4, .7), (0, 0, 1.4, 1.4, .7, h - 1.1), (0, 0, 1.65, .8, 1.0, h - 1.4), (0, 0, .8, 1.65, 1.0, h - 1.4), (0, 0, 1.6, 1.6, h - 1.1, h - .7), (0, 0, 1.9, 1.9, h - .7, h)), (5.4,), [NX + x * 2.2, NF, z * 2.2, 0], "carved")
        for i, d in enumerate("snew"): o = [NX + x * 2.2, 0, z * 2.2, YAW[d]]; fig(f"maiden {(i + (x > 0) * 2 + (z > 0)) % 6}", 2.2, dv.off(o, 0, NF + 1.0, .82))
box("dance hall beams", 11.9, .9, .72, [[NX, NF + 5.4, s * 2.2, 0] for s in S2], "beams on the four piers", "carved"); box("dance hall cross beams", .88, 3.5, .7, [[NX + s * 2.2, NF + 5.4, 0, 0] for s in S2] + [[NX + x * 2.2, NF + 5.4, s * 4.33, 0] for x in S2 for s in S2], None, "carved")
part("dance hall lotus", (lambda M: [M.rings([[(r * (1 + (.12 if k % 2 else 0)) * math.cos(PI * k / n), yy, r * (1 + (.12 if k % 2 else 0)) * math.sin(PI * k / n)) for k in range(2 * n)] for r, yy in ((r0, .0), (r0, -d0), (r0 * .8, -d0 - .06), (r0 * .75, -.02))]) for r0, d0, n in ((1.1, .08, 16), (.68, .2, 8))] and M.lathe([(.36, 0), (.36, -.3), (.27, -.36), (0, -.38)], 16))(Mesh()).part(at=[[NX, 13.53, 0, 0]]), "the ceiling's keystone: a full lotus of two rings of petals, the Sun in its middle (the stone is in the museum)", "chlorite")
air("dance hall air", NX - 6.4, NX + 6.4, -6.4, 6.4, NF, 11.42); air("dance hall vault air", NX - 1.75, NX + 1.75, -1.75, 1.75, 11.42, 13.5)

# ================================================================ THE TEMPLE OF CHHAYA DEVI, older than the great one
MX, MD, MZ, MP, MF = -72.4, -89.4, 30.4, 1.3, 1.6
M1, M2, Y = Plan(MX, MZ, 7.4, .30, 1.1), Plan(MD, MZ, 5.3, .34, 1.1), Solid()
for r in ((-82.4, -62.5, MZ - 9.6, MZ + 9.6), (-96.8, -82, MZ - 7.2, MZ + 7.2), (-63, -56.3, MZ - 3.7, MZ + 3.7)): Y.add(*r, 0, MP)
L = [(-62.5, MZ + 9.6), (-82.4, MZ + 9.6), (-82.4, MZ + 7.2), (-96.8, MZ + 7.2), (-96.8, MZ - 7.2), (-82.4, MZ - 7.2), (-82.4, MZ - 9.6), (-62.5, MZ - 9.6)]
L = [(-56.3, MZ + 1.5), (-56.3, MZ + 3.7), (-62.5, MZ + 3.7)] + L + [(-62.5, MZ - 3.7), (-56.3, MZ - 3.7), (-56.3, MZ - 1.5)]
for i, F, a, b, k in ((1, PLAT, 0, .75, .8), (2, CORN, .75, MP, .7)): part(f"Chhaya platform {('foot', 'cornice')[i - 1]}", opened(lambda e: shift(L, e), prof(F, a, b - a, k)).part(), role="carved")
bada("Chhaya porch", M1, Y, [MP, MF, 3.1, 4.7, 5.2, 6.7, 8.0], .6, "THE TEMPLE OF CHHAYA DEVI (or Mayadevi), the Sun's wife: a Sun temple of the 11th century, older than the great one; standing to its eaves, the rest restored")
bada("Chhaya tower", M2, Y, [MP, MF, 3.4, 5.4, 5.9, 7.7, 9.3], .6)
M1.fill(Y, MP, 8.0); M2.fill(Y, MP, 9.3); Y.add(MD, MX, MZ - 2.5, MZ + 2.5, MP, 7.6)
top = pidha_roof("Chhaya porch", M1, Y, 8.0, [(8.2, 6.0, 5, .45, .9, 5.0), (5.5, 3.6, 4, .42, 0, 0)]); crown("Chhaya porch", MX, MZ, top, 3.0, 3.3, 24, role="ribs")
top = rekha("Chhaya tower", M2, Y, 9.3, 13.0, .62, 5); crown("Chhaya tower", MD, MZ, top, 3.75, 4.6, 26, bell=False, pot=2.2, role="ribs")
for d in "swn": part(f"Chhaya tower rib courses {d}", opened(lambda e: M2.raha(d, e), prof(BARANDA_S, 7.7, 1.6, .5)).part(), role="carved"); fig("vidala", 2.1, (lambda p: [*p[:3], p[3] - Q])(M2.at(d, 0, 13.6, 5.75))); piece("lion bracket", lambda w: boxes((0, 0, w, 2.4, -.35, 0)), (1.3,), M2.at(d, 0, 13.65, 5.5), "carved")
for d in "sen": part(f"Chhaya porch rib courses {d}", opened(lambda e: M1.raha(d, e), prof(BARANDA_S, 6.7, 1.3, .5)).part(), role="carved")
Y.cut(MX - 4, MX + 4, MZ - 4, MZ + 4, MF, 7.4)
for i in range(9): h = 4 - 2.4 * (i + 1) / 9; Y.cut(MX - h, MX + h, MZ - h, MZ + h, 7.4 + .45 * i, 7.85 + .45 * i)
Y.cut(MD - 2.4, MD + 2.4, MZ - 2.4, MZ + 2.4, MF, 6.6)
for i in range(6): h = 2.4 - 1.5 * (i + 1) / 6; Y.cut(MD - h, MD + h, MZ - h, MZ + h, 6.6 + .4 * i, 7.0 + .4 * i)
Y.cut(MD + 2.3, MX - 3.9, MZ - .75, MZ + .75, MF, 4.3); Y.cut(MX + 3.9, MX + 9, MZ - .9, MZ + .9, MF, 4.8)
for d in "sn":                                           # the porch's balustered windows, the tower's niches
    Y.cut(*M1.rect(d, -1.5, 1.5, 7.3, 8.6), 3.0, 5.6); piece("balustered window", lambda w, h: boxes(*((-w / 2 + w * (i + .5) / 5, 0, .26, .26, 0, h) for i in range(5)), (0, .05, w + .5, .4, -.25, 0), (0, .05, w + .5, .4, h, h + .3)), (3.0, 2.6), M1.at(d, 0, 3.0, 7.85), "carved")
for d in "swn":
    Y.cut(*M2.rect(d, -.7, .7, 5.1, 6.2), 3.2, 6.0); frame(1.4, 2.8, 2, .18, .3, M2.at(d, 0, 3.2, 5.83), "carved")
    p = M2.at(d, 0, 3.2, 5.2); fig("surya" if d != "n" else "surya riding", 2.1, p, "chlorite")
frame(1.8, 3.2, 5, .18, .3, M1.at("e", 0, MF, 8.14), "chlorite"); frame(1.5, 2.7, 3, .16, .25, [MX - 4.05, MF, MZ, Q], "chlorite")
door(MX + 7.6, MF, MZ, Q, 1.8, 3.2); door(MX - 5.2, MF, MZ, Q, 1.5, 2.7)
part("Chhaya walls", Y.part(walked=True), None, "wall")
stair("Chhaya stair", (-54.7, MZ), (-1, 0), 2.8, .0, MP, .27, n=6); stair("Chhaya door step", (MX + 9.3, MZ), (-1, 0), 2.2, MP, MF, .35, n=2)
box("Chhaya pedestal", 1.6, 1.1, .7, [[MD - 1.5, MF, MZ, Q]], None, "chlorite"); image("Chhaya Devi's image", [MD - 1.55, MF + .7, MZ, Q], "maiden 3", 1.4, 1.0, 1.9, att=False)
air("Chhaya porch air", MX - 4, MX + 4, MZ - 4, MZ + 4, MF, 11.4); air("Chhaya cell air", MD - 2.4, MD + 2.4, MZ - 2.4, MZ + 2.4, MF, 9)

# ---- the small brick temple of Vishnu behind it
BX, BZ, K = -119.0, 52.5, Solid()
B1, B2 = Plan(BX + 3.2, BZ, 2.7, .32, 1.08), Plan(BX - 2.9, BZ, 2.5, .34, 1.08)
K.add(BX - 6.4, BX + 7.0, BZ - 3.6, BZ + 3.6, 0, .4)
bada("brick porch", B1, K, [.4, .4, 1.1, 1.9, 2.1, 2.7, 3.4], .28, "the small BRICK TEMPLE of Vishnu, its porch and tower restored over the walls that are left", False, role="brick"); bada("brick tower", B2, K, [.4, .4, 1.2, 2.1, 2.3, 3.0, 3.8], .28, None, False, role="brick")
B1.fill(K, .4, 3.4); B2.fill(K, .4, 3.8); K.add(BX - 2.9, BX + 3, BZ - 1.2, BZ + 1.2, .4, 3.2)
top = pidha_roof("brick porch", B1, K, 3.4, [(3.1, 1.5, 6, .3, 0, 0)], role="brick"); crown("brick porch", BX + 3.2, BZ, top, 1.1, 1.3, 14, role="brick")
top = rekha("brick tower", B2, K, 3.8, 5.4, .62, 4, role="brick"); crown("brick tower", BX - 2.9, BZ, top, 1.75, 1.9, 16, bell=False, pot=.9, role="brick")
K.cut(BX + 1.6, BX + 4.8, BZ - 1.6, BZ + 1.6, .4, 3.0); K.cut(BX - 4.2, BX - 1.6, BZ - 1.3, BZ + 1.3, .4, 3.0); K.cut(BX - 1.7, BX + 1.7, BZ - .5, BZ + .5, .4, 2.4); K.cut(BX + 4.7, BX + 7, BZ - .6, BZ + .6, .4, 2.5)
part("brick temple walls", K.part(), None, "brick"); box("brick temple altar", 1.5, .6, .7, [[BX - 3.85, .4, BZ, Q]], None, "plaster"); fig("door guard", 1.0, [BX - 3.8, 1.08, BZ, Q], "chlorite")
door(BX + 5.4, .4, BZ, Q, 1.2, 2.1); air("brick porch air", BX + 1.6, BX + 4.8, BZ - 1.6, BZ + 1.6, .4, 3); air("brick cell air", BX - 4.2, BX - 1.6, BZ - 1.3, BZ + 1.3, .4, 3)

# ================================================================ THE WALL AND ITS GATES
WH_, wt = 4.8, 1.7
about = "THE COMPOUND WALL, 261.2 by 164.6 m, laterite faced with khondalite, battlemented; its height is ours"
for i, (x0, x1, z0, z1) in enumerate(((AX0, AX0 + wt, AZ0, AZ1), (AX0 + wt, AX1, AZ0, AZ0 + wt), (AX0 + wt, 25.1, AZ1 - wt, AZ1), (32.9, AX1, AZ1 - wt, AZ1), (AX1 - wt, AX1, AZ0 + wt, -3.9), (AX1 - wt, AX1, 3.9, AZ1 - wt))):
    box(f"compound wall {i + 1}", x1 - x0, z1 - z0, WH_, [[(x0 + x1) / 2, 0, (z0 + z1) / 2, 0]], about if not i else None, "laterite")
walls = [([(25.1, AZ1), (AX0, AZ1), (AX0, AZ0), (AX1, AZ0), (AX1, -3.9)], "a"), ([(AX1, 3.9), (AX1, AZ1), (32.9, AZ1)], "b")]
for L, q in walls: part(f"wall foot {q}", opened(lambda e: shift(L, e), prof(PLAT, 0, .9, .5)).part(), role="coping"); part(f"wall coping {q}", opened(lambda e: shift([(x - math.copysign(.85, x) if abs(x) > 100 else x, z - math.copysign(.85, z) if abs(z) > 50 else z) for x, z in L], e), [(-1.05, WH_ - .02), (1.05, WH_ - .02), (1.05, WH_ + .16), (.8, WH_ + .3), (-.8, WH_ + .3), (-1.05, WH_ + .16)]).part(), role="coping")
mer = []
for L, q in walls:
    for c, l, yaw in edges(L):
        m = round((l - 1.6) / 2.6)
        for i in range(m): mer.append(dv.off([c[0], 0, c[1], yaw], -l / 2 + .8 + (l - 1.6) * (i + .5) / m, WH_ + .26, -.45))
part("battlements", Mesh().plate([(-.72, 0), (.72, 0), (.42, 1.2), (-.42, 1.2)], -.28, .28).part(at=rnd(mer)), "the battlements, of which some stones were found", "coping")
def gate(nm, x, z, d, about):
    """a gate-house in the wall under a stepped roof, a way through it toward d"""
    G = Solid(); V = Plan(x, z, 4.0, .46, 1.12); s0, s1 = {"e": "ew", "s": "sn"}[d]
    V.fill(G, 0, 5.8); top = pidha_roof(nm, V, G, 5.8, [(4.9, 3.1, 5, .42, .6, 2.6), (2.9, 1.8, 4, .36, 0, 0)]); crown(nm, x, z, top, 1.7, 2.2, 18, role="ribs")
    G.cut(*V.rect(d, -1.6, 1.6, -6, 6), G0, 4.4); part(f"{nm} walls", G.part(), about, "wall")
    F, E_ = Mesh(), Mesh()
    for q in range(4): opened(lambda e: V.corners(e)[q], prof(PABHAGA_S, 0, 1.2, .4), F); opened(lambda e: V.corners(e)[q], prof(BARANDA_S, 4.6, 1.2, .5), E_)
    part(f"{nm} foot", F.part(), role="carved"); part(f"{nm} eaves", E_.part(), role="carved")
    for sd in (s0, s1):
        frame(3.2, 4.3, 3, .2, .3, V.at(sd, 0, G0, V.R[1] * V.a - .02), "chlorite"); fig("sitter", .5, V.at(sd, 0, 4.62, 4.55), "chlorite")
        for s in S2: piece("stepped shrine", pidha_mundi, (1.1, 3.0, .2), V.at(sd, s * 2.95, 1.25, V.a)); fig("door guard", 1.25, V.at(sd, s * 2.95, 1.5, V.a + .06))
    p = V.at(d, 0, G0, 1.2); door(p[0], G0, p[2], p[3], 3.2, 4.3); q = V.rect(d, -1.6, 1.6, -4, 4); air(f"{nm} air", min(q[:2]), max(q[:2]), min(q[2:]), max(q[2:]), 0, 4.4)
gate("east gate", AX1 - .9, 0, "e", "THE EAST GATE, the main way in, a pair of small lions-on-elephants before it; its stepped roof is restored")
gate("south gate", 29.0, AZ1 - .9, "s", "the south gate")
for s in S2: fig("leaping lion", 1.9, [AX1 + 6.2, .7, s * 3.4, 0], "beasts"); piece("beast pedestal", ped, (2.2, 1.3, .7), [AX1 + 6.2, 0, s * 3.4, 0], "carved")

# ================================================================ THE KITCHEN, THE WELLS, THE PAVILIONS
KX0, KX1, KZ0, KZ1, KF = 69.4, 100.0, 48.3, 74.0, .5
CX0, CX1, CZ0, CZ1 = 74.0, 96.0, 55.7, 64.8
Z = Solid(); Z.add(KX0, KX1, KZ0, KZ1, 0, 3.6); Z.cut(KX0 + .9, KX1 - .9, KZ0 + .9, KZ1 - .9, KF, 9); Z.cut(CX0, CX1, CZ0, CZ1, .12, 9); Z.cut(83.8, 86.2, KZ0 - 1, KZ0 + 2, KF, 3.0)
for x in (71.5, 77, 82, 88, 93, 98): Z.cut(x - .35, x + .35, KZ1 - 2, KZ1 + 1, 1.7, 2.6)
part("kitchen walls", Z.part(walked=True), "THE KITCHEN of the temple's offerings: four wings of pillars round a court, of laterite; its roof is restored", "laterite")
Z = Solid(); Z.add(KX0 - .5, KX1 + .5, KZ0 - .5, KZ1 + .5, 3.6, 3.85); Z.add(KX0 + .4, KX1 - .4, KZ0 + .4, KZ1 - .4, 3.85, 4.15); Z.add(KX0 + 1.5, KX1 - 1.5, KZ0 + 1.5, KZ1 - 1.5, 4.15, 4.45); Z.cut(CX0 + .3, CX1 - .3, CZ0 + .3, CZ1 - .3, 3, 5); part("kitchen roof", Z.part(), None, "coping")
KP = [(x, z) for z in (51.6, 55.1, 65.4, 68.4, 71.3) for x in (70.9 + 1.0, 75.3, 79.0, 82.7, 87.3, 91.0, 94.7, 98.1)] + [(73.4, z) for z in (57.6, 60.2, 62.8)] + [(96.6, z) for z in (57.6, 60.2, 62.8)]
part("kitchen pillars", boxes((0, 0, .75, .75, 0, .25), (0, 0, .55, .55, .25, 2.7), (0, 0, .8, .8, 2.7, 3.12)).part(at=rnd([[x, KF, z, 0] for x, z in KP])), None, "laterite")
stair("kitchen step", (85, KZ0 - .8), (0, 1), 2.4, 0, KF, .3, n=3); door(85, KF, KZ0 + .45, PI, 2.4, 2.5); stair("kitchen court step", (85, CZ0 + .8), (0, -1), 2.4, .12, KF, .3, n=2)
M = Solid(); M.add(76, 80.6, 66.3, 67.6, KF, KF + .5); [M.cut(76.4 + 1.5 * i, 77.3 + 1.5 * i, 66.5, 67.4, KF + .1, KF + 1) for i in range(3)]; M.add(88.6, 92.4, 66.2, 67.6, KF, KF + .3); M.cut(88.75, 92.25, 66.35, 67.45, KF + .2, KF + 1); part("ovens and straining stone", M.part(), "the triple oven, and the rimmed stone where the rice was strained", "steps")
part("cooking pots", Mesh().lathe([(.2, .0), (.42, .15), (.5, .4), (.36, .62), (.28, .68), (.38, .78), (.3, .78), (.2, .7)], 8).part(at=rnd([[76.85 + 1.5 * i, KF + .1, 66.95, 0] for i in range(3)] + [[x, KF, z, 0] for x, z in ((72.0, 53.0), (72.1, 54.1), (73.2, 53.4), (97.6, 69.6), (97.8, 70.6))])), None, "clay")
M = Solid()
for x in (90.2, 92.6): M.add(x, x + 1.9, 52.6, 53.8, KF, KF + .8); M.cut(x + .2, x + 1.7, 52.8, 53.6, KF + .5, KF + 1)
part("cisterns", M.part(), "two stone cisterns", "steps")


def well(nm, x, z, half, h, about=None, step=None):
    """a well in its square kerb: a laterite ring breast high, dark water within"""
    W = Solid(); W.add(x - half, x + half, z - half, z + half, 0, .3); part(f"{nm} kerb", W.part(walked=True), about, "laterite")
    M = Mesh().rings([[(r * math.cos(t), yy, r * math.sin(t)) for r, yy in ((1.35, .28), (2.0, .28), (2.0, .95), (2.08, 1.0), (2.08, 1.15), (1.35, 1.15))] for t in (2 * PI * k / 28 for k in range(28))], loop=True); part(f"{nm} ring", M.part(at=[[x, 0, z, 0]]), None, "laterite")
    part(f"{nm} water", Mesh().lathe([(1.36, .3), (1.36, .4)], 20).part(at=[[x, 0, z, 0]]), None, "water")


well("kitchen well", 98.2, 38.7, 4.6, .3, "THE WELLS: the kitchen's, and the pilgrims' to the north"); well("north well", 16.6, -50.8, 3.6, .3)


def pavilion(nm, x, z, w, l, y, nx, nz, roof, about=None, d=None, h=3.0):
    """a pillared hall on a plinth: w by l, nx by nz pillars, a slab roof, over it `roof` steps; its steps toward d"""
    box(f"{nm} plinth", w, l, y, [[x, 0, z, 0]], about, "wall", walked=True)
    part(f"{nm} plinth moulding", closed(lambda e: [(x - w / 2 - e, z - l / 2 - e), (x - w / 2 - e, z + l / 2 + e), (x + w / 2 + e, z + l / 2 + e), (x + w / 2 + e, z - l / 2 - e)], prof(PLAT, 0, y - .02, .35)).part(), role="carved") if y > .5 else None
    for i in range(nx):
        for j in range(nz): piece("pavilion pillar", lambda h: boxes((0, 0, .8, .8, 0, .3), (0, 0, .55, .55, .3, h - .5), (0, 0, 1.0, 1.0, h - .4, h)), (h,), [x - w / 2 + .8 + (w - 1.6) * i / max(1, nx - 1), y, z - l / 2 + .8 + (l - 1.6) * j / max(1, nz - 1), 0], "stone")
    M = Mesh(); n = roof
    for i in range(n): k = .55 * i; M.box(0, 0, w + .7 - 2 * k, l + .7 - 2 * k, y + h + .34 * i, y + h + .34 * i + .24).box(0, 0, w - .3 - 2 * k, l - .3 - 2 * k, y + h + .34 * i + .2, y + h + .34 * (i + 1) + .01)
    part(f"{nm} roof", M.part(at=[[x, 0, z, 0]]), None, "coping")
    if d: ox, oz = OUT[d]; m = math.ceil(y / .2); hs = w / 2 if ox else l / 2; stair(f"{nm} steps", (x + ox * (hs + m * .3), z + oz * (hs + m * .3)), (-ox, -oz), 2.4, 0, y, .3, n=m)


pavilion("pilgrims' hall", 59.8, -50.6, 27, 9.4, .9, 8, 4, 4, "THE PAVILIONS north and south of the dance hall, plinths and sockets today: their roofs are restored", "s")
pavilion("south hall", 61.8, 39.6, 18, 8.4, .9, 6, 3, 4, None, "n"); pavilion("four-pillared pavilion", 65.8, 24.4, 5.4, 5.2, .4, 2, 2, 4); pavilion("six-pillared pavilion", 100.6, 28.2, 6.8, 4.6, .4, 3, 2, 3)
pavilion("bathing pavilion", 70.0, -34.0, 5.6, 6.6, .6, 2, 2, 4, "the pavilion for the image's bath, a channel in its floor", "n"); pavilion("north-west hall", 1.2, -48, 13.0, 14.6, .9, 4, 4, 5, None, "e")

# ================================================================ THE GROUND
holes = [(-39.7, -9.7, -27, 9.7), (-27, -14, -1.5, 14), (-22.2, -27.7, -1.8, -14), (-22.2, 14, -1.8, 27.7), (-1.5, -17.7, 34.5, 17.7), (7.3, -24.1, 24.7, -17.7), (7.3, 17.7, 24.7, 24.1), (34.5, -8.7, 39.7, 8.7), (74.4, -11.6, 97.6, 11.6), (-96.5, 23.5, -82.4, 37.3), (-82.4, 21.1, -62.8, 39.7), (-62.8, 27, -56.6, 33.8), (KX0 + .3, KZ0 + .3, KX1 - .3, KZ1 - .3)]
inside = (AX0 + 1.6, AZ0 + 1.6, AX1 - 1.6, AZ1 - 1.6)
pave = [(-44, -32, 62, 32), (62, -16, 105.8, 16)]        # the laterite pavement round temple and dance hall, and the way to the gate
ROLE["pavement"] = D.slabs("pavement", split([q for r in pave for q in tiles(*r, holes)] + [(105.8, -3.4, AX1 - 5.2, 3.4), (JX - 13, 32, JX + 13, 42), (JX - 13, -42, JX + 13, -32), (26.4, 42, 31.6, AZ1 - 5.3)], 20), 0, h=G0, about="THE PAVEMENT of laterite round the temple and the dance hall, the ways to the gates", walked=True)
used = [(-44, -32, 62, 32), (62, -16, 105.8, 16), (105.8, -3.4, AX1 - 5.2, 3.4), (JX - 13, 32, JX + 13, 42), (JX - 13, -42, JX + 13, -32), (26.4, 42, 31.6, AZ1 - 5.3)]
ROLE["sand"] = D.slabs("court sand", split(tiles(*inside, used + holes[9:]), 40), 0, h=.03, about="the court: sand, trodden and swept", walked=True)
ROLE["dune"] = D.slabs("outer sand", split(tiles(-170, -122, 196, 124, [(AX0 + .3, AZ0 + .3, AX1 - .3, AZ1 - .3), (AX1, -3.4, 196, 3.4)]), 70), 0, h=.03, about="THE SAND outside the wall: the sea is three kilometres off", walked=True)
ROLE["pavement"] += D.slabs("gate way", split([(AX1 + .2, -3.4, 196, 3.4)], 24), 0, h=G0, walked=True)
part("sand drifts", Mesh().rings([[(r * math.cos(t) * (1 + .12 * math.sin(3 * t)), yy, .55 * r * math.sin(t)) for t in (2 * PI * k / 16 for k in range(16))] for r, yy in ((9, -.2), (6.6, .32), (3.6, .72), (1.0, .9))]).part(at=rnd([[x, 0, z, a] for x, z, a in ((-150, -60, .4), (-148, 10, 1.9), (-152, 80, 2.6), (-90, -104, .2), (-20, -106, 3.0), (60, -103, .5), (160, -70, 1.2), (168, 60, .7), (100, 106, .1), (-50, 107, 2.9), (150, 104, .5))])), "low drifts", "dune")


PATHS = [([(85.0, 15.5), (84.2, 24), (84.0, 34), (85, 47)], 2.4), ([(84.0, 33), (88, 36.5), (93.4, 38.4)], 1.7), ([(80, -15.5), (77, -26), (75.6, -36), (70, -43), (60, -44.6)], 1.9), ([(15, -41.5), (12.5, -45.5), (9.6, -48)], 1.8), ([(16.5, -41.5), (16.8, -47)], 1.6),
         ([(-43.5, 27), (-49, 29.5), (-54.5, 30.4)], 2.4), ([(-52, 30.6), (-57, 41), (-70, 45.5), (-92, 48), (-111.8, 52.4)], 1.7), ([(-43.5, -20), (-60, -34), (-86, -30), (-104, 8), (-108, 30), (-112, 49)], 1.3), ([(28, 45), (44, 41), (52.5, 39.6)], 1.5)]


def trail(P, w):
    """a trodden path over the sand: its line bent and its edges ragged"""
    L = []
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 2.2)); L += [(x0 + (x1 - x0) * i / n + R_.uniform(-.35, .35), z0 + (z1 - z0) * i / n + R_.uniform(-.35, .35)) for i in range(n)]
    L.append(P[-1]); C = []
    for i, (x, z) in enumerate(L):
        (a, b), (c, d) = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; l = math.hypot(c - a, d - b); nx, nz = -(d - b) / l, (c - a) / l; u, v = w / 2 * R_.uniform(.7, 1.25), w / 2 * R_.uniform(.7, 1.25)
        C.append([(x + nx * e, y, z + nz * e) for e, y in ((-u, 0), (-u * .85, .05), (v * .85, .05), (v, 0))]); SPOTS.append((x, z, w / 2 + .9))
    return Mesh().rings(C)


SPOTS = []
for i, (P_, w) in enumerate(PATHS): part(f"worn path {i + 1}", trail(P_, w).part(walked=True), "the ways worn in the sand between the lesser buildings" if not i else None, "trail")
BUILT = [(x0 - 2, z0 - 2, x1 + 2, z1 + 2) for x0, z0, x1, z1 in used + holes[9:] + [(45, -57, 75, -43), (51, 33, 73, 46), (62, 21, 69, 28), (96, 25, 105, 44), (66, -38, 74, -29), (-7, -57, 9, -39), (12, -56, 22, -46), (-127, 47, -110, 58), (-60, 25, -52, 36), (122, -10, 131, 10), (20, 74, 38, 84)]]
free = lambda x, z, m=0: not any(a - m < x < c + m and b - m < z < d + m for a, b, c, d in BUILT) and all(math.hypot(x - a, z - b) > r + m for a, b, r in SPOTS)


def strew(n, m=0, out=0):
    """n places on the open sand, in drifts rather than evenly; `out` of them beyond the wall"""
    P_ = []
    while len(P_) < n:
        x, z = R_.uniform(AX0 + 4, AX1 - 4), R_.uniform(AZ0 + 4, AZ1 - 4)
        for _ in range(R_.randrange(1, 6)):
            a, b = x + R_.gauss(0, 2.6), z + R_.gauss(0, 2.6)
            if AX0 + 3 < a < AX1 - 3 and AZ0 + 3 < b < AZ1 - 3 and free(a, b, m): P_.append((a, b))
    return P_[:n]


# the paving's broken edge: flags lying out over the sand, others sunk at its rim
EDGE = []
for r in used:
    x0, z0, x1, z1 = r
    for (ax, az), (bx, bz), (ox, oz) in (((x0, z0), (x1, z0), (0, -1)), ((x0, z1), (x1, z1), (0, 1)), ((x0, z0), (x0, z1), (-1, 0)), ((x1, z0), (x1, z1), (1, 0))):
        l = math.hypot(bx - ax, bz - az); u = R_.uniform(.3, 1)
        while u < l - .4:
            x, z = ax + (bx - ax) * u / l, az + (bz - az) * u / l; e = R_.uniform(.0, .75); u += R_.uniform(1.2, 2.4)
            if any(a - .3 < x + ox * .6 < c + .3 and b - .3 < z + oz * .6 < d + .3 for a, b, c, d in used if (a, b, c, d) != r) or abs(x) > 124 or z > 77: continue
            EDGE.append([x + ox * e, -.02, z + oz * e, R_.uniform(-.14, .14) + (Q if R_.random() < .3 else 0)])
for i, (w, l, h) in enumerate(((1.5, 1.0, .145), (1.05, .8, .135), (1.9, .85, .13))): box(f"loose flags {i + 1}", w, l, h, EDGE[i::3], "flags lying out over the sand at the paving's broken edge" if not i else None, "pavement", walked=True)
stone = lambda a: Mesh().rings([[(x * k * a[0], y * a[1], z * k * a[2]) for x, z in ((-.5, -.42), (.46, -.5), (.5, .4), (-.42, .5))] for y, k in ((0, 1), (.8, .96), (1, .84))])
for i, a in enumerate(((1.1, .5, .7), (.7, .4, .6), (1.6, .45, .6))): part(f"strewn stones {i + 1}", stone(a).part(at=rnd([[x, -.06, z, R_.uniform(0, 6)] for x, z in strew(18, .6)])), "dressed stones lying about the masons' yard" if not i else None, "stones")
def tuft(n, h):
    M = Mesh()
    for i in range(n):
        a = i * 2.4; r, l = .05 + .02 * i, h * R_.uniform(.6, 1); c, s = math.cos(a), math.sin(a); o = len(M.V)
        M.V += [(r * c - .03 * s, 0, r * s + .03 * c), (r * c + .03 * s, 0, r * s - .03 * c), (r * c + .03 * c, 0, r * s + .03 * s), ((r + .5 * l) * c, l, (r + .5 * l) * s)]; M.F += [(o, o + 3, o + 1), (o + 1, o + 3, o + 2), (o + 2, o + 3, o)]
    return M
for i, (n, h) in enumerate(((7, .5), (5, .32))): part(f"tufts {i + 1}", tuft(n, h).part(at=rnd([[x, 0, z, R_.uniform(0, 6)] for x, z in strew(85)])), "tufts of dry grass in the sand" if not i else None, "tuft")


def casuarina(seed):
    """a casuarina, thirteen metres: a straight bole, its boughs in feathery masses that rise and hang at their tips, thinner to the top"""
    R, M = random.Random(seed), Mesh().box(0, 0, .1, .1, 0, 12)
    for i in range(10):
        t = i / 9; a = i * 2.4 + R.uniform(-.3, .3); r = (1.45 - .85 * t) * R.uniform(.85, 1.15); o = (1.5 * (1 - t) ** .8 + .1) * R.uniform(.8, 1.1); y = 3.0 + 8.6 * t; cx, cz = o * math.cos(a), o * math.sin(a)
        M.rings([[(cx * f + r * k * q * math.cos(b), y + dy * r + (g if j % 2 else 0) * r, cz * f + r * k * q * math.sin(b)) for j in range(6) for b, q in ((2 * PI * j / 6 + a, R.uniform(.8, 1.15)),)] for k, dy, f, g in ((.45, -.75, 1.25, -.55), (1.0, -.1, 1.1, -.3), (.62, .75, .95, .2), (.05, 1.45, .85, 0))])
    return M


GROVES = [(-146, -58, 3), (-143, -12, 2), (-147, 38, 3), (-140, 76, 2), (-96, -97, 3), (-52, -101, 2), (-6, -96, 3), (52, -99, 2), (108, -96, 3), (-88, 100, 3), (-34, 97, 2), (66, 99, 2), (116, 98, 3)]
CS = [(x + (3.2 + 1.1 * k) * math.cos(2.1 * k + i), z + (3.0 + .9 * k) * math.sin(2.1 * k + i), 5 * i + k) for i, (x, z, n) in enumerate(GROVES) for k in range(n)]
CS = [q for q in CS if abs(q[0]) > 133 or q[1] < -84 or q[1] > 87]
part("casuarina boles", Mesh().lathe([(.26, 0), (.17, 6), (.08, 12)], 6).part(at=rnd([[x, 0, z, i * 2.4] for x, z, i in CS])), None, "bark")
for k in range(2): part(f"casuarina boughs {k + 1}", casuarina(k).part(at=rnd([[x, 0, z, i * 2.4] for x, z, i in CS[k::2]])), "CASUARINAS in groves on the sand behind the wall" if not k else None, "leaves" if k else "leaves dark")


def palm():
    """a coconut palm's head: eleven arching fronds, each a folded blade"""
    M = Mesh().box(0, 0, .3, .3, -.5, .25)
    for i in range(8):
        a, up, l = i * 2.4, (.9, .35, -.15)[i % 3], 2.9 - .2 * (i % 2); c, n = math.cos(a), math.sin(a); C = []
        for t, w in ((0, .1), (.3, .5), (.65, .42), (1, .05)):
            r, y = l * t, l * (up * t - (.45 + .35 * up) * t * t) * 1.1; C.append([(r * c - v * n, y + dy, r * n + v * c) for v, dy in ((-w, -.55 * w), (0, 0), (w, -.55 * w), (0, -.05))])
        M.rings(C)
    return M


PM = [(142 + 6.5 * (i % 3), 0, -72 + 12.5 * i) for i in range(5)] + [(141 + 7 * (i % 2), 0, 22 + 13 * i) for i in range(6)] + [(-104 + 9 * (i % 2), 0, -58 + 14 * i) for i in range(5)] + [(-60, 0, -62), (-44, 0, -68), (-30, 0, 62), (-50, 0, 66), (44, 0, 62), (112, 0, -58), (118, 0, -40), (114, 0, 46), (-10, 0, 68)]
part("palm trunks", Mesh().lathe([(.3, 0), (.19, .8), (.16, 4), (.14, 8.2)], 7).part(at=rnd([[x, 0, z, 0] for x, _, z in PM])), None, "bark"); part("palm fronds", palm().part(at=rnd([[x, 8.1, z, i * 1.7] for i, (x, _, z) in enumerate(PM)])), "COCONUT PALMS", "fronds")

D.add("temple doors", {"type": "marker", "role": "door", "at": rnd([[x, y, z, yaw] for x, y, z, yaw, w, h in DOORS]), "data": {"w": [d[4] for d in DOORS], "h": [d[5] for d in DOORS]}})
emit({"wagon-roofed shrine": "KHAKHARA MUNDIS, the little wagon-roofed shrines of the lower walls", "stepped shrine": "PIDHA MUNDIS, the stepped-roofed ones of the upper", "platform shrine": "the little shrines all along the platform's face", "corner disc": "a ribbed disc on the tower's corners at each storey",
      "small tower on the rib": "four small towers one over the other on the ribs beside the middle one", "roof crest": "the upturned crests along the roof slabs", "hall pier": "THE FOUR PIERS of the hall, fallen between 1837 and 1868", "door jambs": "the door frames of chlorite, seven bands one within another",
      "nine planets slab": "the slab of the nine planets over each door, 6.1 m long", "player 0": "THE PLAYERS on the roof's terraces: drum, vina, cymbals, flute, sticks", "chariot horse": "THE SEVEN HORSES of the chariot, four on the south, three on the north", "war elephant": "the colossal WAR ELEPHANTS of the north stair", "war horse": "the colossal WAR HORSES of the south stair",
      "gajasimha": "LIONS ON ELEPHANTS, at the east stair as first set up", "leaping lion": "the lions on elephants that leap from the tower's middle ribs", "bhairava": "Martanda Bhairava, dancing at the ends of the middle ribs", "naga": "NAGAS wound about the pilasters", "roof lion": "lions under the bell and the amalaka"})


def foot(p):
    """how low a part begins: what stands lower is built first"""
    y = min(p["verts"][1::3]) if p["type"] == "mesh" else 0
    return y + min((a[1] for a in p.get("at", []) if not isinstance(a[1], str)), default=0)


HUNG = {n for r in ("figures", "chlorite", "players", "beasts") for n in ROLE.get(r, [])} 
FREE = {n for n in D.parts if re.match("Aruna's pillar|throne|.*(pedestal|altar|jambs|head|image of the Sun|image|lotus throne) *\\d*$", n)}
D.build.sort(key=lambda n: (2 if n in HUNG and n not in FREE else 1 if re.match("platform (pilaster|shrine|panel)", n) else 0, bool(re.search(r"crest|lintel|arch", n)), round(foot(D.parts[n]), 1)))
D.first(ROLE["dune"] + ROLE["sand"] + ROLE["pavement"] + ROLE["trail"])
print("tower tip", round(tip + 1.4, 2), "porch", round(tipj, 2), "wheels", len(WH), "merlons", len(mer))
SIGN = ["platform", "chariot wheel", "porch walls", "porch crown", "tower tower", "tower crown", "throne", "dance hall walls", "Aruna's pillar", "Chhaya walls", "chariot horse 1", "compound wall 1"]
assert all(n in D.parts for n in SIGN), [n for n in SIGN if n not in D.parts]
D.write("assets/architecture/konark.json", "Sun Temple, Konark",
        f"THE SUN TEMPLE OF KONARK, Odisha, built by Narasimha I about 1250, shown COMPLETE: the Sun's chariot of stone on 24 wheels, drawn by seven horses. SURVIVING today: the platform with its wheels, the porch (39 m) to its amalaka, the tower's wall to a few metres, the dance hall's platform and pillars, "
        f"the beasts, the foot of the Chhaya Devi temple. RECONSTRUCTED: the great tower, 69 m as measured in 1628, after Fergusson's drawing of 1837 and K. S. Behera's reading of it; the roofs of the dance hall, the image shrines, the lesser temples, the gates and pavilions; the pots on the summits. The porch, filled with sand since 1903, is shown empty as built. "
        f"Aruna's pillar stands where it did before it went to Puri. Plan: the Archaeological Survey's board and OpenStreetMap {ATTRIBUTION}. The erotic sculpture is left out. (tools/archgen/konark.py)",
        era="1243-1255", region="India, Odisha", signature=SIGN,
        facts={"tower": {"parts": ["tower lotus"], "top": 69.0, "src": "measured in 1628: about 69 m from the ground (Behera); Ganguly 69.5 m"}, "wheels": {"parts": ["chariot wheel"], "count": 24, "src": "ASI, Behera: 24 of 2.9 m"}, "compound": {"parts": ["compound wall 2"], "length": 259.5, "src": "Behera: 261.2 m, with the 1.7 m of the west wall"},
               "Aruna's pillar": {"parts": ["aruna 1"], "top": 10.6, "src": "about 10.5 m"}, "horses": {"parts": ["chariot horse 1"], "count": 7, "src": "four on the south, three on the north"}})
path = os.path.join(ROOT, "assets/architecture/konark.json")   # (meshes: their numbers on one line)
text = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(path).read())
open(path, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", text))
paint.write()
write_json("assets/finishes/konark.json", paint.finish(ROLE, dict(H=(JX - H, -H, JX + H, H), CELL=(DX - 5, -5, DX + 5, 5), FL=FL)))
index_add(("Architecture", "architecture/konark"), ("Finishes", "finishes/konark"))
