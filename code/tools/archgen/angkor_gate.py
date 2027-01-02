#!/usr/bin/env python3
"""THE SOUTH GATE OF ANGKOR THOM with its causeway over the moat (about 1200): assets/architecture/angkor-thom-gate.json.

MEASURED (published): the gate 23 m high, its way 3.5 m wide and 7 m high; the wall 8 m; the moat 100 m across; fifty-four gods on the left of whoever comes, fifty-four demons on the right;
the causeway's width, some 15 m, from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0).
WELL KNOWN: a corbelled way between two side towers under a middle one; a face on each of the four sides; three-headed elephants in the corners, their trunks down in lotus stalks; an earth bank
against the wall's inner side; the serpent seven-headed. ESTIMATED: the block's plan, the towers' tiers, the faces' size (about 5 and 4 m), the figures' height (2.4 m). NOT BUILT: the rest of the
wall's 3 km a side, the guards' benches in the side rooms, the worshippers carved about the foot of the faces.

+z the way out over the moat (true south).     python3 code/tools/archgen/angkor_gate.py
"""
import math, random
import numpy as np
from burmese import flames
from castlekit import Keep, pool
from chola_carve import person
from konark_carve import beast_elephant, chain
from kit import Doc, r4
from meshkit import Mesh, Solid, thin
from sanssouci_carve import ball, skin

Q = math.pi / 2; K = Keep(Doc()); A = K.add
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
Y0 = .5; WALL = 8.0; ZM0, ZM1, XM = 16.0, 116.0, 70.0; CW = 7.6                     # the road; the wall's head; the moat's two banks, how much of it is built; half the causeway's width
WHO = np.reshape
carve = lambda L, cell, n: thin(*(np.reshape(v, (-1, 3)) for v in skin(L, cell)), n)


# ------------------------------------------------------------------------------------------------ the carving
def visage(cell=.022, n=5200):
    """THE FACE: 1 from chin to brow, looking along +z from a block whose face is z 0: broad, the eyes let down, the lips thick, turned up at the corners; a band and its leaf over the brow"""
    L = [((0, .4, -.12), .36, (0, .74, -.12), .38, .12), ((-.18, .5, -.06), .3, (.18, .5, -.06), .3, .12), ((-.2, .78, -.08), .28, (.2, .78, -.08), .28, .12), ((-.1, .17, .06), .13, (.1, .17, .06), .13, .09), ball((0, .13, .16), .075, .08)]
    for s in (-1, 1):
        L += [ball((s * .22, .4, .1), .13, .1), ((s * .035, .7, .235), .028, (s * .17, .735, .225), .03, .035), ((s * .17, .735, .225), .03, (s * .34, .675, .09), .026, .035),                     # cheek, brow
              ((s * .11, .595, .2), .05, (s * .24, .6, .165), .052, .02), ((s * .07, .555, .222), .014, (s * .17, .54, .222), .016, .008), ((s * .17, .54, .222), .016, (s * .31, .575, .13), .012, .008),                # the lid, its edge
              ball((s * .068, .42, .275), .042, .025), ((s * .0, .31, .292), .03, (s * .1, .305, .265), .03, .012), ((s * .1, .305, .265), .03, (s * .225, .345, .175), .014, .015),                                     # nostril, upper lip
              ((s * .0, .25, .282), .036, (s * .09, .258, .258), .034, .012), ((s * .09, .258, .258), .034, (s * .2, .325, .18), .014, .015),                                                                  # lower lip
              ((s * .46, .75, -.06), .05, (s * .5, .55, -.05), .05, .03), ((s * .5, .55, -.05), .035, (s * .49, .3, -.03), .045, .03), ((s * .46, .72, .0), .025, (s * .455, .45, .02), .025, .02), ((s * .49, .28, -.03), .05, (s * .48, .12, -.03), .06, .02)]   # ear and its jewel
    L += [((0, .66, .24), .04, (0, .5, .3), .05, .035), ((0, .5, .3), .048, (0, .43, .325), .058, .03)]                                                                                             # nose
    for y, r, z in ((.87, .035, .19), (.94, .05, .18), (1.01, .035, .165)):
        P = [(.47 * math.sin(a), y, -.1 + (z + .1) * math.cos(a)) for a in np.linspace(-1.5, 1.5, 11)]; L += chain(P, r, r, .008)
    L += [ball((.47 * math.sin(a), .94, -.08 + .3 * math.cos(a)), .045, .012) for a in np.linspace(-1.2, 1.2, 9)] + [((0, .95, .22), .07, (0, 1.17, .14), .02, .02)]
    V, T = carve(L, cell, n); return V, T


def puller(god, cell=.026, n=900):
    """one of the hundred and eight: on one knee and leaning back, both arms under the serpent at his lap, looking along +z across the way; a god's tall crown, a demon's crest and bulging eyes; 1 high"""
    legs = [(-.24, .3, .2), (-.24, .03, .16)], [(.25, .3, .22), (.22, .04, .2)]
    arms = [(-.27, .5, .08), (-.17, .36, .26)], [(.27, .5, .08), (.17, .36, .26)]
    ex = [((0, .25, -.1), .17, (0, .2, .1), .15, .05), ((-.15, .18, .02), .13, (.15, .18, .02), .13, .05)]
    up = lambda y: y - .17                                                          # (person's head, for a hip at .47, let down with this one's)
    ex += [((0, up(.74), 0), .075, (0, up(.86), .005), .06, .02)]
    if god: ex += [((0, up(.95), 0), .07, (0, up(1.1), -.01), .018, .01)]
    else: ex += [((0, up(.93) + .05 * math.cos(a), .08 * math.sin(a)), .04, (0, up(1.0) + .05 * math.cos(a), .09 * math.sin(a)), .022, .01) for a in (-1.2, -.4, .4, 1.2)] + [ball((s * .035, up(.865), .085), .024, .006) for s in (-1, 1)]
    ex += [ball((s * .09, up(.81), 0), .032, .01) for s in (-1, 1)]
    V, T = (np.reshape(v, (-1, 3)) for v in person(legs, arms, hip=.3, stout=1.55, crown="tall" if god else "low", sash=False, cell=cell, extra=ex)); lo = V[:, 1].min(); V = V - [0, lo, 0]
    return thin(V / V[:, 1].max(), T, n)


def serpent(cell=.024, n=7000):
    """the naga's seven heads spread in a hood, rearing at the causeway's end, looking along +z; 1 high, its neck's root at z -.5"""
    L = [((0, .2, -.55), .11, (0, .22, -.25), .12, .05), ((0, .22, -.25), .12, (0, .42, -.02), .13, .06), ((0, .42, -.02), .15, (0, .62, 0), .17, .08)]
    for i in range(-3, 4):
        a = i * .36; r = .42 - .035 * abs(i); hx, hy = r * 1.02 * math.sin(a), .5 + r * math.cos(a)
        L += [((0, .5, 0), .12, (hx * .8, .5 + (hy - .5) * .8, .0), .075, .05), ((hx * .8, .5 + (hy - .5) * .8, .0), .07, (hx, hy, .07), .05, .03), ((hx, hy, .05), .05, (hx * 1.04, hy - .02, .14), .03, .02), ((hx, hy + .04, .02), .035, (hx * 1.12, hy + .1, -.02), .01, .01)]
    return carve(L, cell, n)


def airavata(cell=.026, n=5000):
    """Indra's three-headed elephant standing out of a corner, looking along +z: three brows, three trunks straight down into tufts of lotus, the god on his neck between two women; 1 to the brows"""
    L = [((0, .45, -.3), .3, (0, .5, .0), .3, .1)]
    for s in (-1, 1): L += [((s * .2, .4, .1), .11, (s * .21, .05, .16), .085, .03)]
    for t in (-.75, 0, .75):
        R = lambda x, y, z: (x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t) - .05)
        L += [(R(0, .72, .22), .15, R(0, .62, .36), .12, .05), (R(0, .6, .4), .085, R(0, .3, .47), .058, .03), (R(0, .3, .47), .058, R(0, .08, .47), .055, .02), *[ball(R(.08 * math.cos(a), .05, .47 + .08 * math.sin(a)), .05, .02) for a in np.linspace(0, 6.28, 7)[:-1]]]
        for s in (-1, 1): L += [ball(R(s * .07, .84, .22), .08, .03), (R(s * .09, .55, .42), .024, R(s * .1, .45, .56), .01, .01), (R(s * .14, .75, .16), .03, R(s * .22, .55, .14), .07, .03)]
    for x, h in ((0, 1.0), (-.22, .88), (.22, .88)): L += [((x, h - .1, .0), .1, (x, h + .1, 0), .075, .04), ball((x, h + .24, .02), .055, .02), ((x, h + .29, 0), .04, (x, h + .38, 0), .012, .01)]
    return carve(L, cell, n)


turned = lambda V, yaw, s, o: (lambda p: (o[0] + s * (p[0] * math.cos(yaw) + p[2] * math.sin(yaw)), o[1] + s * p[1], o[2] + s * (-p[0] * math.sin(yaw) + p[2] * math.cos(yaw))))


def petals(M, r, y, h, n, x, z, lean=.25, sq=.35):
    """a ring of lotus petals standing round a tower's head"""
    for k in range(n):
        a = 2 * math.pi * k / n; f = 1 - sq + sq / max(abs(math.cos(a)), abs(math.sin(a))); rr = r * f; w = math.pi * r / n * 1.05; e = (math.cos(a), -math.sin(a)); o = (math.sin(a), math.cos(a))
        ring = lambda q, d: [(x + e[0] * u + o[0] * (rr + d + lean * h * (v / h) ** 2), y + v, z + e[1] * u + o[1] * (rr + d + lean * h * (v / h) ** 2)) for u, v in q]
        out = [(-w, 0), (w, 0), (w * .8, h * .6), (0, h), (-w * .8, h * .6)]; M.rings([ring(out, -.12), ring(out, .1)])


# ------------------------------------------------------------------------------------------------ the gate
S = Solid(); HP = 1.75
S.add(-8.6, 8.6, -4.6, 4.6, 0, 8.4); S.add(-4.3, 4.3, -8.2, 8.2, 0, 8.8); S.add(-5.6, 5.6, -6.6, 6.6, 0, 8.4); S.add(-9.6, 9.6, -3.4, 3.4, 0, 8.0)
for a, b, y0, y1 in ((4.9, 9.2, 8.4, 9.3), (4.9, 9.0, 9.3, 9.9)): S.add(-b, b, -a + .3, a - .3, y0, y1)
S.add(-3.7, 3.7, -7.3, 7.3, 8.8, 9.9)
S.cut(-HP, HP, -9, 9, Y0, 4.6)
for i in range(8): w = HP * (1 - (i / 8) ** 1.6); S.cut(-w, w, -9, 9, 4.6 + .36 * i, 4.6 + .36 * (i + 1))    # (the corbelled head, course over course, to 7 m over the road)
for s in (-1, 1):                                                                   # the guards' rooms either side, a doorway in from the way
    S.cut(s * HP, s * 3.4, -.9, .9, Y0, 3.2); S.cut(s * 3.4, s * 7.4, -2.2, 2.2, Y0, 4.0); [S.cut(s * 3.4, s * 7.4, -2.2 + .32 * i, 2.2 - .32 * i, 4.0 + .36 * (i - 1), 4.0 + .36 * i) for i in range(1, 6)]
    S.cut(s * 9.7, s * 7.4, -.35, .35, 2.0, 3.0)
A("gate", S.part(), "THE GATE: a corbelled way, no true arch in it, each course of stone out over the one below")
M = Mesh()
for z in (-8.2, 8.2):
    d = 1 if z > 0 else -1
    for s in (-1, 1): M.box(s * (HP + .62), z + d * .2, 1.0, .7, 0, 4.4).box(s * (HP + .62), z + d * .24, 1.25, .8, 0, .9, .92).box(s * (HP + .62), z + d * .24, 1.1, .8, 4.0, 4.45, 1.12)
    G = flames(2 * HP + .7, 5.6, .5, 11); M.put([(x, 4.4 + y * (1.28 if y < 2.4 else 1) + (.67 if y >= 2.4 else 0), d * (abs(z) + w)) for x, y, w in G.V], [t[::d] for t in G.F])
A("gate frames", M.part(), "pillars and a flaming gable before the way, on either side")
M = Mesh()
for w, l, y, h, o in ((8.6, 4.6, .0, .55, .5), (8.6, 4.6, .55, .4, .3), (8.6, 4.6, 7.5, .35, .25), (8.6, 4.6, 7.85, .5, .45)):
    for s in (-1, 1):
        for z0, z1 in ((-l - o, -l + .1), (l - .1, l + o)): M.box(s * (w + 5.55) / 2, (z0 + z1) / 2, w - 5.55 + o, abs(z1 - z0), y, y + h)
A("gate mouldings", M.part(), None)
V, T = visage(); towers = [(0, 0, 9.9, 2.75, 4.9, 23.0), (-6.0, 0, 9.9, 2.15, 3.8, 18.6), (6.0, 0, 9.9, 2.15, 3.8, 18.6)]   # x, z, foot, half width, the face's height, tip
looks = [[0, 2 * Q], [-Q], [Q]]; B, F, C = Mesh(), Mesh(), Mesh()
for (x, z, y, a, h, tip), lk in zip(towers, looks):
    yb = y + .9; B.box(x, z, 2 * a + 1.0, 2 * a + 1.0, y - .05, y + .45).box(x, z, 2 * a + .5, 2 * a + .5, y + .45, yb)
    yh = yb + h * 1.06; k = .78 * a
    B.rings([[(x + u, v, z + w) for u, w in ((-a, -k), (-k, -a), (k, -a), (a, -k), (a, k), (k, a), (-k, a), (-a, k))] for v in (yb - .05, yh)])
    for w in lk: F.put(V, T, turned(V, w, h, (x + (a - .25) * math.sin(w), yb + .05, z + (a - .25) * math.cos(w))))
    for j in range(4):                                                              # (on the sides without a face, pilasters and a niche)
        w = j * Q
        if any(abs((w - q + math.pi) % (2 * math.pi) - math.pi) < .1 for q in lk): continue
        e, o = (math.cos(w), -math.sin(w)), (math.sin(w), math.cos(w)); at = lambda u, d: (x + e[0] * u + o[0] * d, z + e[1] * u + o[1] * d)
        for u, ww, hh in ((-k * .8, .5, h * .9), (k * .8, .5, h * .9), (0, k * .8, h * .66)): px, pz = at(u, a + .05); B.box(px, pz, ww if j % 2 == 0 else .5, .5 if j % 2 == 0 else ww, yb, yb + hh, .9)
    top, n, r, yy = tip - .2, 5, a * 1.22, yh
    hs = [(top - yh) * q for q in (.2, .18, .15, .12, .1)]
    for i, hh in enumerate(hs):                                                     # the crown of lotus flowers, tier over tier to the bud
        C.lathe([(r * 1.06, yy - .05), (r * 1.1, yy + .25 * hh), (r * .92, yy + .4 * hh), (r * .84, yy + hh + .05)], 16, x, z, sq=.45 * (1 - i / 5), turn=math.pi / 16)
        petals(C, r * .92, yy + .3 * hh, hh * .95, (16, 16, 12, 12, 8)[i], x, z, sq=.45 * (1 - i / 5)); yy += hh; r *= .78
    C.lathe([(r * .9, yy - .05), (r * 1.15, yy + .3 * (top - yy)), (r * .85, yy + .6 * (top - yy)), (.1, tip)], 12, x, z)
A("tower bodies", B.part(), "the three towers over the way"); A("faces", F.part(), "THE FACES, one to each wind, chin to brow as high as two men: Lokeshvara, or the king who built the city, or both", role="face"); A("tower crowns", C.part(), "lotus over lotus to a bud")
V, T = airavata(); M = Mesh()
for sx in (-1, 1):
    for sz in (-1, 1): w = math.atan2(sx, sz); M.put(V, T, turned(V, w, 3.0, (sx * 5.55, .0, sz * 6.55)))
A("elephants", M.part(), "THREE-HEADED ELEPHANTS in the corners, Indra between two women on their necks, the trunks plucking lotuses")
M = Mesh(); [M.box(sx * 5.6, sz * 6.6, 3.0, 3.0, 0, .55) for sx in (-1, 1) for sz in (-1, 1)]

# ------------------------------------------------------------------------------------------------ the wall, its bank, the roads
M = Mesh(); BK = Mesh()
for s in (-1, 1):
    x0, x1 = 9.3 * s, XM * s; prof = lambda P: [[(x, y, z) for z, y in P] for x in (x0, x1)]
    M.rings(prof([(-1.0, 0), (1.3, 0), (1.1, WALL - .9), (1.5, WALL - .8), (1.5, WALL - .35), (1.05, WALL), (-1.0, WALL)]))
    xa = x0 + s * 1.6; BK.rings([[(x, y, z) for z, y in ((-19.0, 0), (-.9, 0), (-.9, WALL - 1.0), (-4.5, WALL - 1.0))] for x in (xa, x1)])
A("city wall", M.part(), "THE CITY'S WALL of laterite, eight metres high", role="laterite"); A("earth bank", BK.part(walked=True), "the bank of earth heaped against its inner side", role="earth")
K.mass("road in the gate", rect(-HP, -8.3, HP, 8.3), 0, Y0, None, role="road", walked=True, railing=False)
K.mass("road in", rect(-3.2, -24, 3.2, -8.3), 0, Y0 - .1, None, role="road", walked=True, railing=False); K.flight("road end", (0, -25.0), (0, 0), 6.4, 0, Y0 - .1, run=.45, rise=.2, role="road", railing=False)
K.mass("causeway", rect(-CW, 8.3, CW, ZM1 + 3), 0, Y0 - .1, "THE CAUSEWAY over the moat", role="road", walked=True, railing=False); K.flight("causeway end", (0, ZM1 + 4.0), (0, 0), 10.0, 0, Y0 - .1, run=.45, rise=.2, role="road", railing=False)

# ------------------------------------------------------------------------------------------------ the gods, the demons, the serpent
ZA, ZB, XN = ZM0 + 3.0, ZM1 - 2.4, 5.0; H = 2.45; P0 = Y0 - .1
for s, god in ((1, False), (-1, True)):                                             # (coming in, looking north: gods on the left, west; the map's west is -x)
    nm = "gods" if god else "demons"
    K.mass(f"plinth of the {nm}", rect(s * XN - 1.35, ZM0 + 1.5, s * XN + 1.35, ZM1 - .2), P0, P0 + .35, None, role="stone")
    V, T = puller(god); at = [[r4(s * (XN + .15)), r4(P0 + .33), r4(ZA + (ZB - ZA) * i / 53), r4(s * Q)] for i in range(54)]
    A(nm, Mesh().put(V, T, lambda p: (p[0] * H, p[1] * H, p[2] * H)).part(at=at), ("FIFTY-FOUR GODS on the left" if god else "FIFTY-FOUR DEMONS on the right") + " of whoever comes in, hauling on the serpent to churn the sea of milk")
    xb = s * (XN + .15 + .31 * H); yb = P0 + .33 + .36 * H
    M = Mesh().rings([[(xb + .3 * math.cos(t), yb + .06 * math.sin(z * .9) + .3 * math.sin(t), z) for t in (2 * math.pi * k / 8 for k in range(8))] for z in np.linspace(ZM0 + 2.0, ZM1 - 1.2, 60)])
    V, T = serpent(); SH = 3.9; M.put(V, T, lambda p: (xb + p[0] * SH, P0 + .33 + p[1] * SH + (yb - P0 - .33 - .2 * SH) * max(0, min(1, -p[2] / .5)), ZM1 - .2 + p[2] * SH * .7))
    K.mass(f"{nm}' serpent's foot", rect(xb - .5, ZM1 - 1.1, xb + .5, ZM1 - .25), P0 + .3, P0 + 1.5); A(f"{nm}' serpent", M.part(), "THE SERPENT Vasuki, its seven heads reared at the causeway's far end, its body the railing" if god else None)

site = {"moat": pool([(-XM, ZM0), (XM, ZM0), (XM, ZM1), (-XM, ZM1)], [[(-CW - .6, ZM0 - 2), (CW + .6, ZM0 - 2), (CW + .6, ZM1 + 2), (-CW - .6, ZM1 + 2)]], depth=2.6, surface=-.9)}
GREY = ["#8f8b7e", "#7c786c", "#a29d8e", "#66645b"]; LAT = ["#7d5a44", "#6c4c39", "#8e6a50", "#553c2e"]; R_ = K.roles
K.write("angkor-thom-gate", "Angkor Thom South Gate", era="1190 - today", region="Cambodia (Angkor)", railing=False, site=site, signature=["faces", "gate", "elephants", "gods", "demons", "gods' serpent"],
        about=("THE SOUTH GATE OF ANGKOR THOM, the last great city of the Khmer, which Jayavarman VII walled about 1190 after the Cham had sacked the one before: 3 km a side, a moat 100 m wide, five such gates. Over a way just wide enough for an elephant rise three towers with four faces, calm and half smiling, looking to the four winds. "
               "On the causeway gods and demons, fifty-four a side, pull on the body of a seven-headed serpent, as they churned the sea of milk to win the drink of the undying: whoever walks in passes along the rainbow from the world of men to that of the gods. Many of the heads have been stolen or are copies; here they are whole. "
               "A stretch of the wall and of the moat stands with it. The block's plan, the faces' and the figures' sizes are estimated. The causeway's width: OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/angkor_gate.py)"),
        finish_about="Grey sandstone with lichen; the wall brown laterite.", stone={"color": GREY[0], "accent": GREY[1], "pat": "ashlar"},
        rules=[{"parts": R_["earth"], "pattern": "materials/grass", "palette": "lawn"}, {"parts": R_["laterite"], "pattern": "stone/ashlar", "palette": LAT}, {"parts": R_["road"], "surface": "floor", "pattern": "stone/sand", "palette": ["#a58263", "#957355", "#b59375", "#876749"]}, {"parts": R_["road"], "pattern": "stone/ashlar", "palette": LAT},
               {"parts": R_["face"], "pattern": "stone/ashlar fine", "palette": ["#9a9587", "#8c8779", "#a6a192", "#807b6e"]}, {"parts": ["gods", "demons", "elephants", "gods' serpent", "demons' serpent"], "pattern": "stone/granite", "palette": GREY}, {"side": "out", "parts": ["gate"], "surface": "wall", "below": 7.4, "pattern": "panels/khmer devatas", "palette": GREY}, {"pattern": "stone/ashlar fine", "palette": GREY}])
