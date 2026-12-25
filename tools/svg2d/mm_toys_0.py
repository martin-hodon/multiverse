"""mm_toys_0.py -- toys and games (objects/toys-games/...), sports gear (objects/sports/...) and the boomerang
(objects/arms-armour/...). Toys stand front-on on the ground; rocking/pull toys, trains and sledges side-on facing right;
boards lie in a gentle perspective (toyslib.checker / grid_q over a quadrilateral); balls show their real seams
(toyslib.ball). Everything generic: no characters, brands, logos, text or numerals (dice / card / domino pips only)."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import capsule_d, vessel, lathe_d, placed, _ell
from householdlib import rod, eo, dashed, seg, hatch, quad_pt, quad_cell, rpoly_d, dots_d, speckle
from vehiclelib import compact
from toyslib import (shaded, symbol, face, ball, football, rugby, star_d, pip_pts, pip_uv, pips, die, checker, grid_q, counter, string_bed,
                     wood_wheel, cord, glint, gore_d, SKIN, SKIN_D, CHEEK, WHITE, BLACK, RED, BLUE, YELLOW, GREEN, ORANGE,
                     PURPLE, WOOD, WOOD_D, WOOD_L, GOLD, SILVER, BRONZE, LEATHER, FELT)

TG, SP, AA = "objects/toys-games/", "objects/sports/", "objects/arms-armour/"


def A(gid, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    def wrap(fn):
        def run(p):
            k = FIT.get(gid.rsplit("/", 1)[1])
            if k: p.out.append('<g transform="translate(%s %s) scale(%s) translate(%s %s)">' % (f(k[1]), f(k[2]), f(k[0]), f(-k[1]), f(-k[2])))
            fn(p)
            if k: p.out.append("</g>")
            compact(p)
        run.__name__ = fn.__name__
        run.__module__ = __name__
        return asset(gid, title, **meta)(run)
    return wrap


# pictures shrunk about a point to keep a margin from the frame: id -> (scale, cx, cy)
FIT = {"jack-in-the-box": (.92, 128, 232), "knucklebones": (.92, 128, 232), "sledge": (.93, 128, 232), "barbell": (.92, 128, 150), "tent": (.95, 128, 232)}


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


def dots(p, pts, col, d):
    p.stroke(dots_d(pts), col, d)


# ======================================================================================================================
# dolls, soft toys, puppets
# ======================================================================================================================


@A(TG + "doll", "Doll", word="doll", note="dressed doll, front view")
def doll(p):
    p.shadow(128, 110)
    dress, hair, sock = "#e2718f", "#7a4a2a", WHITE
    # legs, shoes
    for sx in (-1, 1):
        p.path(capsule_d((128 + sx * 13, 180), (128 + sx * 14, 218), 13, 12), SKIN, line=outline(SKIN_D))
        p.path(rect_d(128 + sx * 14 - 7, 202, 14, 14, 4), sock, line=outline("#b9bec6"))
        p.path(smooth([(128 + sx * 14 - 10, 230, 0), (128 + sx * 14 - 9, 218), (128 + sx * 14 + 9, 218), (128 + sx * 14 + 10, 230, 0)], t=.6), "#2d2a33")
        p.stroke(seg(128 + sx * 14 - 7, 221, 128 + sx * 14 + 7, 221), shade("#2d2a33", .4), 2)
    # arms behind the dress sleeves
    for sx in (-1, 1):
        p.path(capsule_d((128 + sx * 30, 108), (128 + sx * 46, 160), 13, 11), SKIN, line=outline(SKIN_D))
        p.circle(128 + sx * 46, 162, 7.5, SKIN, line=outline(SKIN_D))
    d = smooth([(110, 98), (146, 98), (154, 130), (172, 184, 0), (128, 192), (84, 184, 0), (102, 130)], t=.8)
    p.path(d, dress)
    with p.clip(d):
        p.path(smooth([(140, 100), (170, 190), (180, 200), (150, 200)]), shade(dress, -.15), line=False)
        p.rect(80, 128, 100, 8, WHITE, line=False, opacity=.9)
        dots(p, [(98 + i * 12 + (j % 2) * 6, 146 + j * 12) for j in range(4) for i in range(7)], WHITE, 3)
    # hem frill
    p.path(smooth([(84, 184), (106, 196), (128, 198), (150, 196), (172, 184), (174, 192), (150, 204), (128, 206), (106, 204), (82, 192)], t=.7), WHITE,
           line=outline("#b9bec6"), width=2.2)
    # puffed sleeves
    for sx in (-1, 1):
        p.oval(128 + sx * 28, 108, 13, 11, dress)
    # collar
    for sx in (-1, 1):
        p.path(smooth([(128, 100), (128 + sx * 16, 96), (128 + sx * 18, 106), (128 + sx * 6, 110)], t=.8), WHITE, line=outline("#b9bec6"), width=2)
    # head: hair back, face, fringe, bow
    p.path(smooth([(96, 66), (100, 36), (128, 22), (156, 36), (160, 66), (162, 96), (150, 100), (106, 100), (94, 96)], t=.9), hair)
    p.circle(128, 62, 28, SKIN, line=outline(SKIN_D))
    p.path(smooth([(99, 60, 0), (104, 40), (128, 30), (152, 40), (157, 60, 0), (146, 50), (132, 54), (118, 46), (108, 54)], t=.8), hair)
    face(p, 128, 66, 26, eyes="lash")
    p.path(poly([(150, 36), (166, 26), (168, 46)]) + " " + poly([(150, 36), (140, 22), (156, 20)]), "#e24a6a")
    p.circle(151, 36, 4.5, "#e24a6a")


@A(TG + "rag-doll", "Rag doll", "items/toys/rag-doll", "doll", note="cloth doll, front view")
def rag_doll(p):
    p.shadow(128, 130)
    cloth, yarn, dress, patch = "#f2dcc0", "#d9542e", "#4f86c6", "#e9b93c"
    # striped legs, felt shoes
    for sx in (-1, 1):
        leg = capsule_d((128 + sx * 14, 176), (128 + sx * 20, 220), 15, 14)
        p.path(leg, WHITE, line=outline("#c43c3c"))
        with p.clip(leg):
            p.stroke(" ".join(seg(90, y, 170, y + 3) for y in range(180, 224, 9)), "#d6453c", 4.5)
        p.path(leg, "none", line=outline("#c43c3c"))
        p.oval(128 + sx * 22, 224, 12, 8, "#3c3a48")
    # floppy arms
    for sx in (-1, 1):
        a = smooth([(128 + sx * 26, 104), (128 + sx * 48, 120), (128 + sx * 58, 150), (128 + sx * 52, 154), (128 + sx * 40, 130), (128 + sx * 24, 120)], t=.8)
        p.path(a, cloth, line=outline("#b98d5e"))
        dashed(p, smooth([(128 + sx * 30, 112), (128 + sx * 47, 126), (128 + sx * 54, 148)], closed=False), shade(cloth, -.4), 1.2, "3 3")
    d = smooth([(108, 100), (148, 100), (156, 130), (170, 186, 0), (86, 186, 0), (100, 130)], t=.7)
    p.path(d, dress)
    with p.clip(d):
        p.path(smooth([(140, 100), (176, 190), (180, 200), (150, 200)]), shade(dress, -.15), line=False)
        p.stroke(" ".join(seg(70, y, 190, y) for y in range(110, 190, 12)), shade(dress, .25), 1.6, .8)
    pd = rect_d(132, 148, 22, 20, 2)
    p.path(pd, patch, line=outline(patch), width=2)
    dashed(p, rect_d(135, 151, 16, 14), shade(patch, -.5), 1.3, "3 2.5")
    # apron bib
    p.path(rect_d(114, 104, 28, 26, 3), "#f6f1e6", line=outline("#c0b8a8"), width=2)
    # head with yarn loops
    loops = []
    for i in range(15):
        a = math.radians(-200 + i * 220 / 14)
        loops.append((128 + 32 * math.cos(a), 64 + 32 * math.sin(a)))
    for x, y in loops:
        p.circle(x, y, 8.5, yarn, width=2)
    for x, y in loops[2:-2]:
        p.stroke("M%s,%s h0" % (f(x - 2), f(y - 2)), shade(yarn, .3), 3)
    p.circle(128, 66, 27, cloth, line=outline("#b98d5e"))
    # yarn fringe
    for i in range(6):
        p.circle(108 + i * 8, 44 + abs(i - 2.5) * 1.6, 7, yarn, width=2)
    face(p, 128, 70, 25, cloth, eyes="button", mouth=None, eye_col="#2c2f3a")
    dashed(p, "M117,78 Q128,86 139,78", "#c0392b", 2, "3 2.5")
    dashed(p, arc_d(128, 66, 27, 27, 30, 150), shade(cloth, -.4), 1.1, "3 3")


def matryoshka_body(p, cx, base, h, col, scarf, apron, s=1.0):
    w = h * .62
    hr = h * .24
    top = base - h
    d = smooth([(cx, top), (cx + hr * 1.05, top + hr * .35), (cx + hr * 1.0, top + hr * 1.6), (cx + w * .5, top + h * .62),
                (cx + w * .44, base - 2, 0), (cx - w * .44, base - 2, 0), (cx - w * .5, top + h * .62), (cx - hr * 1.0, top + hr * 1.6),
                (cx - hr * 1.05, top + hr * .35)], t=.9)
    with shaded(p, d, col):
        p.path(smooth([(cx + w * .2, top - 10), (cx + w, top), (cx + w, base + 10), (cx + w * .3, base + 10)]), shade(col, -.15), line=False)
        # the headscarf frames the face; the apron's oval with a flower
        p.oval(cx, top + hr * 1.15, hr * .78, hr * .82, scarf, line=outline(scarf), width=2)
        p.oval(cx, base - h * .3, w * .3, h * .26, apron, line=outline(apron), width=2)
        fc = (cx, base - h * .3)
        for i in range(5):
            a = math.radians(i * 72)
            p.circle(fc[0] + h * .07 * math.sin(a), fc[1] - h * .07 * math.cos(a), h * .05, RED if col != RED else "#2f5fae", width=1.4)
        p.circle(*fc, h * .04, YELLOW, width=1.2)
        p.path(leaf_pair(fc[0], fc[1] + h * .12, h * .09), GREEN, line=outline(GREEN), width=1.4)
        p.stroke("M%s,%s H%s" % (f(cx - w), f(base - h * .58), f(cx + w)), shade(col, -.35), 1.6)
    fr = hr * .55
    p.oval(cx, top + hr * 1.2, fr, fr * 1.05, SKIN, line=outline(SKIN_D), width=2)
    p.path(smooth([(cx - fr, top + hr * 1.1), (cx - fr * .6, top + hr * .55), (cx, top + hr * .5), (cx + fr * .6, top + hr * .55),
                   (cx + fr, top + hr * 1.1), (cx, top + hr * .8)], t=.9), "#6b3f22", line=False)
    face(p, cx, top + hr * 1.28, fr, eyes="dot", s=1.1)


def leaf_pair(cx, cy, s):
    return (smooth([(cx, cy, 0), (cx - s * .6, cy - s * .5), (cx - s * 1.3, cy - s * .2, 0), (cx - s * .6, cy + s * .2)]) + " " +
            smooth([(cx, cy, 0), (cx + s * .6, cy - s * .5), (cx + s * 1.3, cy - s * .2, 0), (cx + s * .6, cy + s * .2)]))


@A(TG + "matryoshka", "Nesting dolls", word="doll", note="painted wooden dolls")
def matryoshka(p):
    p.shadow(124, 230, h=12)
    matryoshka_body(p, 200, GROUND, 74, "#2f6fb5", "#f2c33a", "#f8efd8")
    matryoshka_body(p, 150, GROUND, 110, "#e0a52a", "#d94a3a", "#f8efd8")
    matryoshka_body(p, 74, GROUND, 160, "#c9302a", "#f2c33a", "#f8efd8")


@A(TG + "teddy-bear", "Teddy bear", word="toy", note="plush bear, front view")
def teddy_bear(p):
    fur, pale, dark = "#b97a43", "#ecc999", "#3a2618"
    p.shadow(128, 190, h=12)
    # legs forward, sitting
    for sx in (-1, 1):
        p.oval(128 + sx * 40, 208, 28, 22, fur)
        p.oval(128 + sx * 46, 212, 15, 13, pale)
    body = oval_d(128, 168, 50, 52)
    p.path(body, fur)
    with p.clip(body):
        p.oval(128, 178, 30, 34, pale, line=False)
    for sx in (-1, 1):
        arm = capsule_d((128 + sx * 40, 140), (128 + sx * 70, 174), 26, 24)
        p.path(arm, fur)
        p.oval(128 + sx * 70, 175, 10, 9, pale, line=False)
    # head
    for sx in (-1, 1):
        p.circle(128 + sx * 36, 44, 17, fur)
        p.circle(128 + sx * 36, 45, 9, pale)
    p.oval(128, 76, 46, 42, fur)
    p.oval(128, 92, 21, 16, pale)
    p.path(smooth([(119, 84), (137, 84), (132, 93, 0), (124, 93, 0)], t=.8), dark, width=2)
    p.stroke("M128,93 V100 M128,100 Q122,104 117,101 M128,100 Q134,104 139,101", dark, 2.2)
    p.eye(112, 70, 5, iris=dark)
    p.eye(144, 70, 5, iris=dark)
    # bow
    bow = "#d23c4a"
    p.path(smooth([(128, 120, 0), (104, 108), (100, 124), (106, 134, 0)], t=.8) + " " + smooth([(128, 120, 0), (152, 108), (156, 124), (150, 134, 0)], t=.8), bow)
    p.oval(128, 121, 7, 7, bow)


@A(TG + "puppet", "Hand puppet", word="puppet", note="glove puppet on a hand, front view")
def puppet(p):
    p.shadow(128, 90, h=6)
    sleeve, felt = "#3d8a62", "#e6a23a"
    # the wrist and forearm come up from below
    p.path(rect_d(104, 196, 48, 40, 4), SKIN, line=outline(SKIN_D))
    p.stroke("M112,232 V214 M144,232 V214", SKIN_D, 1.6, .7)
    # the glove: a flared gown, frilled hem
    gown = smooth([(110, 104), (146, 104), (160, 150), (170, 198, 0), (86, 198, 0), (96, 150)], t=.8)
    p.path(gown, sleeve)
    with p.clip(gown):
        p.path(smooth([(140, 100), (176, 200), (190, 210), (150, 210)]), shade(sleeve, -.18), line=False)
        for y in (150, 172):
            p.stroke(smooth([(80, y), (128, y + 6), (180, y)], closed=False), shade(sleeve, .3), 2.2, .8)
        dots(p, [(128, 124), (128, 140), (128, 156)], YELLOW, 6)
    zig = [(86, 196)] + [(90 + i * 8, 202 + (i % 2) * 6) for i in range(11)] + [(170, 196)]
    p.path(poly(zig + [(170, 190), (86, 190)]), felt, width=2)
    # little arms (the thumb and middle finger) with mitten hands
    for sx in (-1, 1):
        p.path(capsule_d((128 + sx * 18, 112), (128 + sx * 52, 104), 20, 16), sleeve)
        p.circle(128 + sx * 56, 102, 10, SKIN, line=outline(SKIN_D))
    # ruff, head, pointed cap with a bobble
    p.path(smooth([(98, 98, 0), (158, 98, 0)] + [(158 - i * 7.5, 110 + (i % 2) * 5, 0 if i % 2 == 0 else 1) for i in range(9)], t=.9), WHITE,
           line=outline("#b9bec6"), width=2)
    p.circle(128, 74, 27, SKIN, line=outline(SKIN_D))
    p.oval(128, 80, 6, 5, "#e0765e", width=1.6)
    face(p, 128, 76, 24, eyes="dot", cheeks=True)
    cap = smooth([(98, 62, 0), (110, 38), (138, 20), (170, 26, 0), (156, 40), (158, 62, 0)], t=.8)
    p.path(cap, "#c9343a")
    p.path(rect_d(96, 56, 64, 10, 5), felt, width=2.2)
    p.circle(172, 28, 8, WHITE, line=outline("#b9bec6"))


@A(TG + "marionette", "Marionette", word="marionette", note="string puppet hanging from its wooden cross")
def marionette(p):
    wood, coat = "#d5a46a", "#3f6db0"
    p.shadow(128, 70, h=5, opacity=.12)
    # the control: a cross bar seen from the front
    rod(p, (72, 22), (184, 22), 10, WOOD_D)
    rod(p, (128, 8), (128, 38), 10, WOOD_D)
    # body joints
    head = (128, 66); sh_l, sh_r = (108, 92), (148, 92)
    hand_l, hand_r = (78, 118), (186, 104)
    hip = (128, 150)
    knee_l, knee_r, foot_l, foot_r = (114, 178), (148, 170), (110, 214), (168, 196)
    S = "#5a5a5a"
    # strings
    p.stroke(" ".join(seg(*a, *b) for a, b in (((76, 22), hand_l), ((180, 22), hand_r), ((128, 34), (128, 42)),
                                                ((96, 22), knee_l), ((160, 22), knee_r), ((116, 22), (110, 56)), ((140, 22), (146, 56)))), S, 1.1, .85)
    # limbs as wooden segments with ball joints
    def seg_(a, b, w, col):
        p.path(capsule_d(a, b, w, w * .9), col, width=2.2)
    seg_((112, 154), knee_l, 12, "#2f3a52"); seg_(knee_l, foot_l, 11, "#2f3a52")
    seg_((144, 154), knee_r, 12, "#2f3a52"); seg_(knee_r, foot_r, 11, "#2f3a52")
    p.path(smooth([(foot_l[0] - 8, foot_l[1] - 4), (foot_l[0] + 12, foot_l[1] - 6), (foot_l[0] + 14, foot_l[1] + 4, 0), (foot_l[0] - 8, foot_l[1] + 5, 0)], t=.6), "#4a2c1c", width=2)
    p.path(smooth([(foot_r[0] - 6, foot_r[1] - 5), (foot_r[0] + 14, foot_r[1] - 6), (foot_r[0] + 16, foot_r[1] + 3, 0), (foot_r[0] - 6, foot_r[1] + 4, 0)], t=.6), "#4a2c1c", width=2)
    for k in (knee_l, knee_r):
        p.circle(*k, 6, wood, width=1.8)
    seg_(sh_l, (90, 108), 12, coat); seg_((90, 108), hand_l, 10, coat)
    seg_(sh_r, (170, 100), 12, coat); seg_((170, 100), hand_r, 10, coat)
    for h in (hand_l, hand_r):
        p.circle(*h, 7, wood, width=1.8)
    torso = smooth([(106, 88), (150, 88), (146, 150, 0), (110, 150, 0)], t=.6)
    p.path(torso, coat)
    with p.clip(torso):
        p.path(rect_d(104, 136, 50, 16), "#2f3a52", line=False)
        dots(p, [(128, 102), (128, 116), (128, 128)], GOLD, 5)
        p.path(rect_d(138, 88, 20, 70), shade(coat, -.18), line=False)
    p.path(torso, "none", line=outline(coat))
    p.circle(128, 86, 6, wood, width=1.8)
    p.circle(*head, 21, wood)
    p.circle(118, 62, 3, BLACK, line=False); p.circle(138, 62, 3, BLACK, line=False)
    p.oval(128, 70, 4.5, 3.5, "#c9563e", line=False)
    p.stroke("M120,77 Q128,82 136,77", shade(wood, -.5), 2)
    p.oval(117, 71, 4, 2.5, CHEEK, line=False, opacity=.7); p.oval(139, 71, 4, 2.5, CHEEK, line=False, opacity=.7)
    p.path(smooth([(106, 60), (110, 44), (128, 40), (146, 44), (150, 60), (128, 52)], t=.8), "#c8392f", width=2.2)
    p.stroke(seg(128, 34, 128, 42), S, 1.1)


# ======================================================================================================================
# wooden toys
# ======================================================================================================================


def horse_side(p, col, mane, x0=0, y0=0, s=1.0, legs=True, saddle=None, dapple=None, pose="rock"):
    """a toy horse side-on facing right, its back at y0 + 100*s; returns the body path"""
    P = lambda x, y, *k: (x0 + x * s, y0 + y * s, *k)
    if legs:
        L = (((60, 120), (34, 182)), ((80, 122), (66, 184)), ((150, 118), (178, 182)), ((168, 116), (198, 178)))
        for i, (a, b) in enumerate(L):
            c = shade(col, -.2) if i in (1, 2) else col
            p.path(capsule_d(P(*a), P(*b), 20 * s, 14 * s), c)
            p.path(capsule_d(P(b[0] - (b[0] - a[0]) * .12, b[1] - 8), P(*b), 12 * s, 12 * s), "#3a2b25")
    tail = smooth([P(52, 96), P(34, 100), P(20, 120), P(16, 146), P(26, 140), P(34, 124), P(48, 110)], t=.9)
    p.path(tail, mane)
    body = smooth([P(50, 104), P(76, 92), P(130, 92), P(160, 88), P(170, 70), P(180, 50), P(194, 34), P(208, 28), P(222, 36), P(234, 52),
                   P(240, 64, 0), P(232, 74), P(216, 72), P(204, 80), P(196, 100), P(186, 120), P(160, 134), P(100, 136), P(60, 128)], t=.8)
    p.path(body, col)
    with p.clip(body):
        p.path(smooth([P(40, 124), P(120, 120), P(200, 112), P(220, 150), P(40, 150)]), shade(col, -.14), line=False)
        if dapple:
            R = random.Random(4)
            pts = [(P(R.uniform(50, 200), R.uniform(90, 132))) for _ in range(30)]
            dots(p, pts, dapple, 7 * s)
        if saddle:
            p.path(smooth([P(98, 86), P(132, 86), P(136, 112, 0), P(96, 112, 0)], t=.6), saddle, line=outline(saddle))
            p.path(rect_d(*P(108, 106), 12 * s, 26 * s, 3), GOLD, line=outline(GOLD), width=2)
    p.path(body, "none", line=outline(col))
    mn = smooth([P(164, 88), P(168, 66), P(180, 46), P(196, 30), P(204, 36), P(190, 52), P(182, 72), P(176, 92)], t=.8)
    p.path(mn, mane)
    p.path(smooth([P(200, 32), P(204, 14, 0), P(212, 30)], t=.8), col)
    p.eye(*P(214, 44), 3.8 * s)
    p.circle(*P(234, 62), 2.4 * s, shade(col, -.5), line=False)
    p.stroke("M%s,%s L%s,%s L%s,%s" % (*map(f, P(204, 36)), *map(f, P(222, 72)), *map(f, P(236, 56))), "#7a2a24", 2.6 * s)
    return body


@A(TG + "rocking-horse", "Rocking horse", note="dapple-grey horse on bow rockers, side view facing right")
def rocking_horse(p):
    p.shadow(128, 220, h=8)
    rocker = "#a8442e"
    # far rocker, legs, near rocker
    rk = lambda dy: smooth([(10, 180 + dy), (60, 208 + dy), (128, 218 + dy), (196, 208 + dy), (246, 180 + dy), (244, 190 + dy),
                            (196, 220 + dy), (128, 230 + dy), (60, 220 + dy), (12, 190 + dy)], t=.8)
    p.path(rk(-6), shade(rocker, -.25))
    horse_side(p, "#eceae6", "#6b6b72", -6, 26, 1.0, saddle="#b8322c", dapple="#b8bcc4")
    p.path(rk(0), rocker)
    p.stroke(smooth([(24, 186), (70, 211), (128, 220), (186, 211), (232, 186)], closed=False), shade(rocker, .3), 2.2, .8)
    # stretchers on the rocker under the hooves
    for x in (34, 186):
        p.path(rect_d(x - 10, 204 if x < 100 else 202, 30, 8, 3), WOOD_D, width=2)


@A(TG + "pull-horse", "Pull-along horse", "items/toys/pull-horse", "toy", note="wooden horse on a wheeled board, pull string")
def pull_horse(p):
    p.shadow(128, 210, h=8)
    wood = "#e3b57a"
    # pull string
    p.stroke(smooth([(212, 206), (230, 214), (242, 200), (246, 176), (238, 150)], closed=False), "#c6463a", 2.4)
    p.circle(238, 148, 6, "#c6463a")
    # board on wheels
    for x in (66, 186):
        p.circle(x + 6, 214, 15, shade(RED, -.28))
    p.path(rect_d(40, 194, 172, 14, 3), WOOD_D)
    p.stroke(seg(46, 198, 206, 198), shade(WOOD_D, .35), 2, .8)
    for x in (66, 186):
        wood_wheel(p, x, 216, 15, RED)
    # the horse, flat painted wood, sawn shape
    P = lambda x, y: (x, y)
    for x0, c in ((70, shade(wood, -.18)), (164, shade(wood, -.18))):
        p.path(rect_d(x0 + 8, 150, 14, 46, 2), c)
    body = smooth([(56, 118), (80, 104), (150, 104), (168, 86), (176, 56), (190, 40), (206, 42), (224, 62), (226, 74, 0), (210, 78), (200, 74),
                   (188, 96), (184, 130), (170, 150), (70, 152), (54, 140)], t=.75)
    for x0 in (60, 154):
        p.path(rect_d(x0, 146, 15, 50, 2), wood)
    p.path(body, wood)
    with p.clip(body):
        p.path(smooth([(110, 98), (142, 98), (144, 136, 0), (108, 136, 0)], t=.6), "#2f6fb5", line=outline("#2f6fb5"), width=2)
        dots(p, [(118 + i * 8, 112 + j * 9) for i in range(3) for j in range(3)], "#f2c12e", 3.4)
        p.stroke(smooth([(60, 140), (120, 146), (180, 140)], closed=False), shade(wood, -.25), 1.6, .6)
    p.path(body, "none", line=outline(wood))
    p.path(smooth([(170, 88), (178, 58), (196, 40), (200, 50), (186, 70), (182, 98)], t=.8), "#3a2b25")
    p.path(smooth([(52, 122), (30, 134), (26, 158), (40, 148), (56, 132)], t=.8), "#3a2b25")
    p.path(smooth([(194, 44), (196, 28, 0), (206, 42)], t=.8), wood)
    p.circle(206, 54, 3.6, BLACK, line=False)
    p.circle(222, 70, 2, shade(wood, -.5), line=False)


@A(TG + "toy-train", "Toy train", word="toy", note="wooden engine pulling two wagons, side view facing right")
def toy_train(p):
    p.shadow(128, 244, h=8)
    beech = "#e6c08a"
    y = 196
    # couplings
    for x in (82, 150):
        p.path(rect_d(x - 8, y - 2, 18, 6, 3), "#4a4d53", width=1.8)
    # wagon 1: open with blocks, wagon 2: tanker? -- an open wagon and a log wagon
    p.path(rect_d(14, 162, 70, 38, 4), "#3f9a4f")
    p.path(rect_d(14, 162, 70, 8, 3), shade("#3f9a4f", .25))
    p.stroke(seg(18, 182, 80, 182), shade("#3f9a4f", -.3), 1.6)
    for i, c in enumerate((RED, YELLOW, BLUE)):
        p.box(18 + i * 21, 142, 17, 17, 5, 4, c)
    p.path(rect_d(90, 168, 60, 32, 4), "#f2c12e")
    for i in range(3):
        rod(p, (94 + i * 0, 158 - i * 10 + 4), (146, 158 - i * 10 + 4), 11, beech)
        p.circle(146, 162 - i * 10, 5.5, WOOD_L, width=2)
        p.circle(146, 162 - i * 10, 2.5, WOOD_D, line=False)
    p.path(rect_d(92, 140, 6, 30, 2), WOOD_D, width=2); p.path(rect_d(140, 140, 6, 30, 2), WOOD_D, width=2)
    # engine: cab, boiler, chimney, dome, buffer
    p.path(rect_d(156, 170, 90, 30, 4), "#2f6fb5")
    p.path(rect_d(156, 112, 40, 60, 4), RED)
    p.path(rect_d(152, 106, 48, 10, 4), "#2f3a52")
    p.path(rect_d(164, 122, 22, 20, 4), "#cfe4ec", width=2.4)
    p.oval(170, 128, 4, 2.5, WHITE, line=False, rot=-30, opacity=.8)
    boiler = rect_d(194, 136, 48, 36, (2, 16, 16, 2))
    p.path(boiler, "#2f6fb5")
    p.sheen(boiler, 200, 210, opacity=.35)
    p.path(capsule_d((224, 104), (224, 138), 14, 12), "#2f3a52")
    p.path(rect_d(214, 96, 20, 10, 3), "#2f3a52")
    p.oval(206, 134, 8, 6, YELLOW, width=2)
    p.circle(244, 164, 5, YELLOW, width=2)
    for x in (30, 68, 104, 136, 174, 222):
        wood_wheel(p, x, 206, 13 if x < 160 else 15, "#d23f31" if x > 160 else "#2f3a52", hub=YELLOW)


@A(TG + "tin-soldier", "Toy soldier", word="soldier", note="painted tin soldier with shouldered rifle, front view")
def tin_soldier(p):
    p.shadow(128, 100, h=8)
    red, navy, black, gold = "#c8302c", "#2b3a66", "#26262c", GOLD
    p.path(rect_d(84, 212, 88, 16, 8), "#3f8a4f")
    p.oval(128, 214, 44, 7, shade("#3f8a4f", .2), width=2)
    # legs
    for sx in (-1, 1):
        p.path(rect_d(128 + sx * 10 - 8, 148, 16, 62, 3), navy)
        p.path(rect_d(128 + sx * 10 - 9, 196, 18, 16, (3, 3, 6, 6)), black)
    p.stroke("M118,150 V196 M138,150 V196", "#d63c36", 2.2)
    # rifle on the right shoulder
    rod(p, (156, 32), (160, 150), 6, "#6b4a2a")
    p.path(rect_d(154, 18, 4, 18, 1), SILVER, width=1.6)
    # tunic
    tun = smooth([(104, 92), (152, 92), (156, 150, 0), (100, 150, 0)], t=.6)
    p.path(tun, red)
    with p.clip(tun):
        p.stroke("M104,92 L152,148 M152,92 L104,148", WHITE, 6)
        p.path(rect_d(96, 138, 64, 10), WHITE, line=False)
        dots(p, [(128, 102), (128, 114), (128, 126)], gold, 4)
    p.path(tun, "none", line=outline(red))
    p.path(rect_d(102, 88, 52, 8, 3), gold, width=2)
    # arms
    p.path(capsule_d((104, 98), (98, 144), 14, 12), red)
    p.circle(98, 146, 7, SKIN, line=outline(SKIN_D), width=2)
    p.path(capsule_d((152, 98), (162, 120), 14, 12), red)
    p.circle(160, 122, 7, SKIN, line=outline(SKIN_D), width=2)
    # head and busby
    p.circle(128, 76, 15, SKIN, line=outline(SKIN_D))
    p.stroke("M120,74h0 M136,74h0", BLACK, 4)
    p.oval(120, 80, 3, 2, CHEEK, line=False); p.oval(136, 80, 3, 2, CHEEK, line=False)
    p.stroke("M122,84 Q128,87 134,84", shade(SKIN, -.5), 1.6)
    p.stroke("M112,76 Q128,94 144,76", gold, 2)
    busby = smooth([(110, 70, 0), (108, 40), (114, 22), (128, 16), (142, 22), (148, 40), (146, 70, 0)], t=.8)
    p.path(busby, black)
    with p.clip(busby):
        p.stroke(" ".join(seg(104, y, 152, y - 2) for y in range(26, 70, 7)), shade(black, .25), 1.5, .8)
    p.path(rect_d(108, 64, 40, 7, 3), red, width=2)
    p.path(rect_d(141, 26, 6, 22, 3), WHITE, width=1.8)


@A(TG + "building-blocks", "Building blocks", word="block", note="stacked wooden blocks with raised shapes (no letters)")
def building_blocks(p):
    p.shadow(128, 220, h=10)
    beech = "#e8c48e"
    def block(x, y, s, col, mark):
        dx, dy = s * .32, s * .26
        fd, td, sd = p.box(x, y, s, s, dx, dy, beech, top=shade(beech, .2), side=shade(beech, -.18))
        inset = s * .14
        p.path(rect_d(x + inset, y + inset, s - 2 * inset, s - 2 * inset, 4), col, line=outline(col), width=2)
        cx, cy, r = x + s / 2, y + s / 2, s * .22
        m = shade(col, .55)
        if mark == "star": p.path(star_d(cx, cy, r * 1.15, r * .5), m, line=outline(col), width=1.6)
        elif mark == "circle": p.circle(cx, cy, r, m, line=outline(col), width=1.6)
        elif mark == "tri": p.path(regular_d(cx, cy + r * .2, r * 1.2, 3), m, line=outline(col), width=1.6)
        elif mark == "heart":
            p.path(smooth([(cx, cy + r, 0), (cx - r * 1.1, cy - r * .1), (cx - r * .6, cy - r * .9), (cx, cy - r * .4, 0), (cx + r * .6, cy - r * .9),
                           (cx + r * 1.1, cy - r * .1)], t=.8), m, line=outline(col), width=1.6)
        # the top's own small coloured square
        Q = [(x, y), (x + s, y), (x + s + dx, y - dy), (x + dx, y - dy)]
        tq = [quad_pt(Q, .2, .2), quad_pt(Q, .8, .2), quad_pt(Q, .8, .8), quad_pt(Q, .2, .8)]
        p.poly(tq, shade(col, .15), width=1.6)
        Q2 = [(x + s, y + s), (x + s + dx, y + s - dy), (x + s + dx, y - dy), (x + s, y)]
        sq = [quad_pt(Q2, .2, .16), quad_pt(Q2, .8, .16), quad_pt(Q2, .8, .84), quad_pt(Q2, .2, .84)]
        p.poly(sq, shade(col, -.15), width=1.6)
    s = 62
    block(30, GROUND - s, s, RED, "star")
    block(98, GROUND - s, s, BLUE, "circle")
    block(64, GROUND - 2 * s - 4, s, YELLOW, "tri")
    with rot(p, 196, 200, 14):
        block(166, GROUND - 52, 50, GREEN, "heart")


@A(TG + "spinning-top", "Spinning top", "items/toys/spinning-top", note="striped tin top on its point, front view")
def spinning_top(p):
    p.shadow(128, 70, h=5)
    # handle plunger
    p.path(rect_d(122, 22, 12, 40, 3), "#9aa3ad")
    p.sheen(rect_d(122, 22, 12, 40, 3), 124, 127, opacity=.6)
    p.circle(128, 22, 10, RED)
    body = smooth([(128, 228, 0), (110, 212), (64, 166), (40, 128), (44, 98), (70, 72), (106, 62), (150, 62), (186, 72), (212, 98), (216, 128),
                   (192, 166), (146, 212)], t=.85)
    p.path(body, YELLOW)
    with p.clip(body):
        cols = [RED, YELLOW, BLUE, YELLOW, RED, GREEN]
        for i, c in enumerate(cols):
            y = 72 + i * 22
            p.path(smooth([(20, y), (128, y + 14), (236, y), (236, y + 22), (128, y + 36), (20, y + 22)], t=.6), c, line=False)
        p.path(smooth([(150, 40), (240, 90), (240, 240), (140, 240), (190, 140)]), "#000", line=False, opacity=.12)
        p.path(smooth([(64, 92), (80, 78), (88, 84), (70, 140), (58, 120)]), WHITE, line=False, opacity=.45)
    p.path(body, "none", line=outline(BLUE))
    p.oval(128, 64, 34, 8, "#c9ced4")
    p.path(rect_d(124, 222, 8, 10, 2), "#6b7078", width=2)
    # spin lines
    p.stroke("M22,120 Q14,140 22,160 M234,120 Q242,140 234,160", "#8a8f96", 2.2, .7)


@A(TG + "yo-yo", "Yo-yo", note="yo-yo hanging on its string, a finger loop at the top")
def yo_yo(p):
    cord(p, [(128, 30), (128, 132)], "#8a7a62", 2.2)
    p.stroke(oval_d(128, 22, 8, 10), "#8a7a62", 2.2)
    # 3/4: the far disc, the axle gap, the near disc
    c = "#d6392f"
    p.circle(140, 166, 52, shade(c, -.3))
    p.path(rect_d(122, 156, 18, 22, 4), "#e9e2cf", line=outline("#b9b2a0"))
    near = oval_d(124, 166, 52, 52)
    p.path(near, c)
    with p.clip(near):
        p.path(smooth([(140, 110), (190, 150), (180, 230), (120, 230)]), shade(c, -.15), line=False)
    p.oval(124, 166, 38, 38, shade(c, .15), line=shade(c, -.3), width=2)
    p.oval(124, 166, 14, 14, "#f2f2f2", line=outline("#b9bec6"), width=2)
    p.oval(124, 166, 5, 5, "#9aa3ad", line=False)
    glint(p, 98, 136, 12, 6, op=.55)
    p.path(near, "none", line=outline(c))
    cord(p, [(128, 128), (124, 152)], "#8a7a62", 2.2)


@A(TG + "hoop", "Hoop and stick", "items/toys/hoop", "hoop", note="wooden hoop rolling, its driving stick")
def hoop(p):
    p.shadow(128, 150, h=6)
    wood = "#c9935a"
    ring = oval_d(122, 136, 92, 92) + " " + oval_d(122, 136, 82, 82)
    eo(p, ring, wood)
    # shading on the band only: a darker stroke along the lower right of the rim, the grain dashes
    p.stroke(arc_d(122, 136, 87, 87, -20, 110), shade(wood, -.2), 8, .8)
    dashed(p, oval_d(122, 136, 87, 87), shade(wood, -.3), 1.2, "14 10")
    p.stroke(arc_d(122, 136, 87, 87, 200, 250), shade(wood, .35), 2.4, .8)
    eo(p, ring, "none", line=outline(wood))
    rod(p, (238, 228), (196, 112), 8, "#8f5a2d")


@A(TG + "kite", "Kite", "items/toys/kite", "kite", note="diamond kite with a bow tail, flying")
def kite(p):
    T, Lf, Rt, B = (134, 14), (70, 76), (198, 76), (134, 182)
    c1, c2 = "#d6392f", "#f2c12e"
    p.stroke(smooth([(134, 182), (118, 200), (132, 218), (112, 234), (96, 246)], closed=False), "#8a7a62", 1.8)
    p.stroke(smooth([(134, 96), (190, 160), (226, 210), (250, 252)], closed=False), "#8a7a62", 1.2, .7)
    cx = 134; cy = 76
    p.poly([T, (cx, cy), Lf], c1, line=False); p.poly([T, (cx, cy), Rt], c2, line=False)
    p.poly([Lf, (cx, cy), B], c2, line=False); p.poly([Rt, (cx, cy), B], c1, line=False)
    p.stroke(seg(*T, *B) + " " + seg(*Lf, *Rt), "#7a5a3a", 3)
    p.poly([T, Rt, B, Lf], "none", line=outline(c1))
    for (x, y), c in (((122, 204), "#2f6fc0"), ((122, 222), "#3f9a4f"), ((104, 238), "#d6392f")):
        p.path(poly([(x - 9, y - 6), (x, y), (x - 9, y + 6)]) + " " + poly([(x + 9, y - 6), (x, y), (x + 9, y + 6)]), c, width=1.8)


@A(TG + "balloon", "Balloon", word="balloon", note="balloon on a string, floating")
def balloon(p):
    c = "#e0333f"
    p.stroke(smooth([(128, 172), (122, 190), (134, 208), (124, 226), (130, 246)], closed=False), "#8a8f96", 1.8)
    b = smooth([(128, 172, 0), (102, 156), (74, 116), (70, 70), (92, 30), (128, 16), (164, 30), (186, 70), (182, 116), (154, 156)], t=.9)
    p.path(b, c)
    with p.clip(b):
        p.path(smooth([(150, 20), (200, 80), (180, 160), (128, 180), (170, 110)]), shade(c, -.18), line=False)
        p.path(smooth([(90, 52), (104, 34), (114, 40), (98, 80), (88, 76)]), WHITE, line=False, opacity=.55)
    p.path(b, "none", line=outline(c))
    p.path(poly([(120, 180), (128, 170), (136, 180)]), c)


@A(TG + "ball", "Ball", "items/tools/ball", "ball", note="striped beach ball")
def beach_ball(p):
    p.shadow(128, 160, h=10)
    ball(p, 128, 148, 80, "beach", rot=-18)


@A(TG + "marbles", "Marbles", note="glass marbles with coloured twists")
def marbles(p):
    p.shadow(128, 210, h=10)
    M = [(70, 196, 30, "#3f8fd6", "#f2c12e"), (182, 200, 26, "#3f9a4f", "#e0333f"), (128, 186, 38, "#d6e6ee", "#2f6fc0"),
         (40, 220, 14, "#e0333f", WHITE), (214, 222, 12, "#f2c12e", "#2f6fc0"), (100, 224, 11, "#7c4fa8", WHITE), (158, 226, 10, "#d6e6ee", ORANGE)]
    for x, y, r, glass, twist in sorted(M, key=lambda m: m[1] - m[2] * 0):
        d = oval_d(x, y - r + r, r, r)
        p.path(d, mix(glass, WHITE, .35), line=outline(glass))
        with p.clip(d):
            from core import leaf_d
            def vane(a0):
                c, s_ = math.cos(math.radians(a0)), math.sin(math.radians(a0))
                tx, ty = x + r * .85 * c, y + r * .85 * s_
                k1 = (x + r * .5 * c - r * .3 * s_, y + r * .5 * s_ + r * .3 * c)
                k2 = (x + r * .62 * c + r * .05 * s_, y + r * .62 * s_ - r * .05 * c)
                return "M%s,%s Q%s,%s %s,%s Q%s,%s %s,%sZ" % (f(x), f(y), f(k1[0]), f(k1[1]), f(tx), f(ty), f(k2[0]), f(k2[1]), f(x), f(y))
            vanes = " ".join(vane(a0) for a0 in (-20, 70, 160, 250))
            p.path(vanes, twist, line=shade(twist, -.3), width=1.2, opacity=.95)
            p.path(smooth([(x + r * .2, y + r * 1.2), (x + r * 1.2, y + r * .1), (x + r * 1.3, y + r * 1.3)]), shade(glass, -.3), line=False, opacity=.35)
            glint(p, x - r * .4, y - r * .45, r * .25, r * .14, op=.85)
        p.path(d, "none", line=outline(glass))


@A(TG + "skipping-rope", "Skipping rope", word="skipping rope", note="rope with wooden handles")
def skipping_rope(p):
    p.shadow(128, 220, h=8)
    rope = "#e5484d"
    d = smooth([(70, 76), (52, 120), (44, 176), (66, 216), (120, 224), (176, 212), (214, 180), (210, 128), (186, 78)], closed=False)
    p.tube(d, rope, 6, width=2)
    p.stroke(d, shade(rope, .35), 1.4, .6)
    for (x, y), a in (((70, 76), 18), ((186, 78), -18)):
        with rot(p, x, y, a):
            h = capsule_d((x, y - 48), (x, y), 18, 14)
            p.path(h, "#c9935a")
            p.sheen(h, x - 6, x - 2, opacity=.4)
            p.path(rect_d(x - 9, y - 6, 18, 8, 3), "#2f6fc0", width=2)
            p.path(rect_d(x - 10, y - 52, 20, 8, 4), "#2f6fc0", width=2)


@A(TG + "jack-in-the-box", "Jack-in-the-box", note="clown popping out of a box on its spring")
def jack_in_the_box(p):
    p.shadow(120, 190, h=10)
    x, y, w, h, dx, dy = 52, 150, 120, 80, 34, 26
    fd, td, sd = p.box(x, y, w, h, dx, dy, "#2f6fc0", top="#1e3f78", side=shade("#2f6fc0", -.2))
    with p.clip(fd):
        p.rect(x + 12, y + 12, w - 24, h - 24, YELLOW, r=4, line=outline(YELLOW), width=2)
        p.path(star_d(x + w / 2, y + h / 2, 22, 10), RED, line=outline(RED), width=2)
    with p.clip(sd):
        p.path(oval_d(x + w + dx / 2, y + h / 2 - dy / 2, 8, 18), RED, line=False)
    # crank on the side
    p.path(capsule_d((x + w + dx / 2, y + h / 2 - dy / 2), (x + w + dx + 14, y + h / 2 - dy / 2 - 6), 6, 6), SILVER, width=2)
    p.path(rect_d(x + w + dx + 10, y + h / 2 - dy / 2 - 22, 9, 18, 4), RED, width=2)
    # the lid open, hinged at the back, standing up
    lid = poly([(x + dx, y - dy), (x + w + dx, y - dy), (x + w + dx + 4, y - dy - 70), (x + dx + 4, y - dy - 70)])
    p.path(lid, "#2f6fc0")
    p.path(rect_d(x + dx + 14, y - dy - 58, w - 24, 46, 4), RED, line=outline(RED), width=2)
    # spring rising out of the box
    sx = x + w / 2 + dx / 2
    coils = []
    for i in range(7):
        yy = y - dy / 2 - 4 - i * 9
        coils.append(oval_d(sx, yy, 16, 4.5))
    p.stroke(" ".join(coils), "#6b7078", 4.4)
    p.stroke(" ".join(coils), "#c9ced4", 2.2)
    # the clown: ruff, face, hat
    cy = 66
    p.path(" ".join(oval_d(sx + 22 * math.cos(math.radians(a)), cy + 26 + 7 * math.sin(math.radians(a)), 10, 7) for a in range(0, 360, 40)), WHITE,
           line=outline("#b9bec6"), width=2)
    p.circle(sx, cy, 24, "#fbefe5", line=outline(SKIN_D))
    p.circle(sx, cy + 4, 6, RED)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(sx - 12), f(cy + 12), f(sx), f(cy + 22), f(sx + 12), f(cy + 12)), RED, 3)
    p.stroke("M%s,%sh0 M%s,%sh0" % (f(sx - 9), f(cy - 6), f(sx + 9), f(cy - 6)), BLACK, 5)
    for k in (-1, 1):
        p.path(smooth([(sx + k * 22, cy - 4), (sx + k * 32, cy - 14), (sx + k * 34, cy + 4), (sx + k * 26, cy + 10)], t=.8), ORANGE, width=2)
    hat = poly([(sx - 18, cy - 18), (sx + 4, cy - 62), (sx + 20, cy - 16)])
    p.path(hat, GREEN)
    with p.clip(hat):
        dots(p, [(sx - 4, cy - 30), (sx + 8, cy - 40), (sx + 6, cy - 24)], YELLOW, 5)
    p.circle(sx + 4, cy - 62, 6, RED)


@A(TG + "dummy", "Dummy", word="dummy", note="baby soother: shield, button and ring, front view")
def dummy(p):
    p.shadow(128, 110, h=6, opacity=.12)
    sh = "#9ccbe8"
    # the ring hangs below
    ring = oval_d(128, 172, 36, 36) + " " + oval_d(128, 172, 27, 27)
    eo(p, ring, "#f2a3bd")
    d = smooth([(128, 86), (156, 70), (190, 74), (206, 100), (196, 130), (164, 140), (128, 132), (92, 140), (60, 130), (50, 100), (66, 74), (100, 70)], t=.9)
    p.path(d, sh, line=outline(sh))
    with p.clip(d):
        p.path(smooth([(60, 124), (128, 116), (200, 124), (200, 160), (60, 160)]), shade(sh, -.15), line=False)
        glint(p, 82, 86, 12, 5, rot=-20, op=.6)
    for x in (84, 172):
        p.oval(x, 104, 9, 7, shade(sh, -.4), width=2)
    p.circle(128, 106, 22, "#f2a3bd")
    p.circle(128, 106, 12, shade("#f2a3bd", .3), line=shade("#f2a3bd", -.2), width=2)
    glint(p, 120, 98, 5, 3, op=.7)
    # the ring's hinge over the button
    p.path(rect_d(122, 124, 12, 20, 4), "#f2a3bd", width=2)


@A(TG + "stilts", "Stilts", word="stilt", note="a pair of wooden stilts with foot blocks, front view")
def stilts(p):
    p.shadow(128, 150, h=8)
    for x, lean in ((92, -4), (164, 4)):
        top, bot = (x + lean, 16), (x - lean * .2, 230)
        rod(p, top, bot, 14, "#c9935a")
        p.path(rect_d(x - 2 + (-24 if x < 128 else 8), 150, 26, 12, 3), "#8f5a2d")
        p.path(poly([(x + (-22 if x < 128 else 30), 162), (x + (-6 if x < 128 else 14), 162), (x + (-6 if x < 128 else 14), 186)]), "#8f5a2d", width=2.2)
        p.path(rect_d(x - 2 + (-24 if x < 128 else 8), 150, 26, 4, 2), "#3a3a40", line=False)
        p.path(rect_d(top[0] - 9, 40, 18, 26, 4), "#3a3a40", width=2)
        p.path(rect_d(bot[0] - 9, 222, 18, 10, 3), "#3a3a40", width=2)


@A(TG + "swing", "Swing", "items/modern/garden/swing-set", "swing", note="seat on two ropes from an A-frame, front view")
def swing(p):
    p.shadow(128, 236, h=8)
    pipe = "#2f6fc0"
    for x0, x1 in ((22, 44), (66, 44), (234, 212), (190, 212)):
        rod(p, (x0, GROUND), (x1, 30), 10, pipe)
    rod(p, (34, 34), (222, 34), 12, pipe)
    for x in (44, 212):
        p.circle(x, 34, 9, shade(pipe, -.15))
    for x in (100, 156):
        p.stroke(seg(x, 38, x, 172), "#8a6a44", 3)
        dashed(p, seg(x, 40, x, 170), "#c9a46a", 1.6, "4 4")
        p.circle(x, 40, 3.5, SILVER, width=1.5)
    seat = rect_d(86, 170, 84, 12, 4)
    p.path(seat, RED)
    p.stroke(seg(92, 173, 164, 173), shade(RED, .35), 2, .8)


@A(TG + "seesaw", "Seesaw", "items/toys/seesaw", note="plank on a pivot with handles, one end down")
def seesaw(p):
    p.shadow(128, 226, h=10)
    # the pivot stand: a red A frame
    p.path(poly([(104, GROUND), (128, 150), (152, GROUND), (140, GROUND), (128, 172), (116, GROUND)]), "#d6392f")
    p.circle(128, 150, 9, SILVER)
    with rot(p, 128, 150, -14):
        plank = rect_d(16, 140, 224, 14, 4)
        p.path(plank, "#e6b86e")
        p.stroke(seg(22, 145, 234, 145), shade("#e6b86e", .35), 2, .8)
        for x in (30, 196):
            p.path(rect_d(x, 132, 32, 10, 4), "#2f6fc0", width=2)
        for x in (72, 176):
            rod(p, (x, 140), (x, 110), 6, SILVER, light=False)
            rod(p, (x - 14, 110), (x + 14, 110), 8, "#2f3a52")
    p.circle(128, 150, 4, "#6b7078", line=False)


@A(TG + "slide", "Slide", "items/toys/slide", note="playground slide, side view: ladder, platform, chute")
def slide(p):
    p.shadow(128, 240, h=8)
    steel, chute = "#9aa3ad", "#f2a12e"
    # ladder
    for x0, x1 in ((24, 48), (44, 68)):
        rod(p, (x0, GROUND), (x1, 66), 7, steel)
    for i in range(6):
        y = 214 - i * 26
        t = (GROUND - y) / (GROUND - 66)
        p.stroke(seg(24 + 24 * t, y, 44 + 24 * t, y), outline(steel), 6)
        p.stroke(seg(24 + 24 * t, y, 44 + 24 * t, y), steel, 3.5)
    # handrails over the top
    p.tube(smooth([(56, 70), (62, 40), (82, 36), (90, 64)], closed=False), steel, 6)
    p.path(rect_d(52, 62, 56, 10, 3), "#3f9a4f")
    rod(p, (100, 72), (100, GROUND), 8, steel)
    # the chute
    ch = smooth([(96, 62, 0), (112, 66), (160, 130), (208, 206), (226, 220), (248, 222, 0), (248, 232, 0), (222, 232), (196, 220), (150, 146),
                 (100, 80, 0)], t=.7)
    p.path(ch, chute)
    side = smooth([(96, 62, 0), (112, 66), (160, 130), (208, 206), (226, 220), (248, 222, 0)], closed=False)
    p.stroke(side, shade(chute, .35), 3)
    with p.clip(ch):
        p.path(smooth([(100, 90), (150, 150), (196, 226), (250, 240), (250, 260), (100, 260)]), shade(chute, -.2), line=False)
    p.path(ch, "none", line=outline(chute))
    rod(p, (196, 210), (196, GROUND), 7, steel)


# ======================================================================================================================
# games: dice, cards, boards and tiles
# ======================================================================================================================


@A(TG + "dice", "Dice", word="die", note="a pair of dice")
def dice(p):
    p.shadow(128, 220, h=10)
    die(p, 30, 146, 80, 30, 24, nums=(5, 1, 3), one="#d23f31")
    with rot(p, 180, 190, -12):
        die(p, 132, 150, 72, 26, 20, fill="#d23f31", pip=WHITE, nums=(6, 2, 4))


def suit_d(kind, cx, cy, s):
    """a card suit symbol of half height s"""
    if kind == "heart":
        return smooth([(cx, cy + s, 0), (cx - s * 1.05, cy - s * .05), (cx - s * .85, cy - s * .8), (cx - s * .3, cy - s * .9), (cx, cy - s * .45, 0),
                       (cx + s * .3, cy - s * .9), (cx + s * .85, cy - s * .8), (cx + s * 1.05, cy - s * .05)], t=.8)
    if kind == "diamond":
        return poly([(cx, cy - s), (cx + s * .72, cy), (cx, cy + s), (cx - s * .72, cy)])
    if kind == "spade":
        top = smooth([(cx, cy - s, 0), (cx + s * 1.0, cy + s * .05), (cx + s * .75, cy + s * .6), (cx + s * .2, cy + s * .55), (cx, cy + s * .25, 0),
                      (cx - s * .2, cy + s * .55), (cx - s * .75, cy + s * .6), (cx - s * 1.0, cy + s * .05)], t=.8)
        return top + " " + poly([(cx, cy + s * .2), (cx + s * .35, cy + s), (cx - s * .35, cy + s)])
    # club: three balls and a foot
    r = s * .42
    return (oval_d(cx, cy - s * .5, r, r) + " " + oval_d(cx - s * .5, cy + s * .1, r, r) + " " + oval_d(cx + s * .5, cy + s * .1, r, r) + " " +
            poly([(cx - s * .12, cy - s * .2), (cx + s * .12, cy - s * .2), (cx + s * .35, cy + s), (cx - s * .35, cy + s)]))


@A(TG + "playing-cards", "Playing cards", word="playing card", note="a fan of cards with pips (no court cards)")
def playing_cards(p):
    p.shadow(128, 180, y=236, h=8, opacity=.12)
    hands = [("club", 4), ("diamond", 3), ("spade", 1), ("heart", 2), ("heart", 5)]
    W, H = 80, 116
    piv = (128, 228)
    for i, (suit, n) in enumerate(hands):
        a = -36 + i * 18
        with rot(p, *piv, a):
            x, y = piv[0] - W / 2, piv[1] - H - 24
            p.rect(x, y, W, H, WHITE, r=8, line=outline("#9aa3ad"))
            col = "#d0303a" if suit in ("heart", "diamond") else "#26262c"
            p.path(suit_d(suit, x + 11, y + 14, 6), col, line=False)
            with p.group("rotate(180 %s %s)" % (f(x + W - 11), f(y + H - 14))):
                p.path(suit_d(suit, x + W - 11, y + H - 14, 6), col, line=False)
            cx, cy = x + W / 2, y + H / 2
            lay = {1: [(0, 0)], 2: [(0, -32), (0, 32)], 3: [(0, -34), (0, 0), (0, 34)], 4: [(-16, -30), (16, -30), (-16, 30), (16, 30)],
                   5: [(-16, -30), (16, -30), (0, 0), (-16, 30), (16, 30)]}[n]
            for dx, dy in lay:
                s = 24 if n == 1 else 11
                if dy > 0:
                    with p.group("rotate(180 %s %s)" % (f(cx + dx), f(cy + dy))):
                        p.path(suit_d(suit, cx + dx, cy + dy, s), col, line=False)
                else:
                    p.path(suit_d(suit, cx + dx, cy + dy, s), col, line=False)


def board_q(x0, x1, y0, xb0, xb1, yb):
    return [(x0, y0), (x1, y0), (xb1, yb), (xb0, yb)]


def board_slab(p, Q, t, fill, top=None):
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = Q
    p.poly([(ax, ay), (bx, by), (bx, by + t), (ax, ay + t)], shade(fill, -.25))
    p.poly([(bx, by), (cx, cy), (cx, cy + t * .4), (bx, by + t)], shade(fill, -.4)) if cx > bx else None
    p.poly(Q, top or fill)


# chess pieces as lathe profiles (y from the top 0 to the base 1, half widths), the knight its own outline
_PIECES = {
    "pawn": [(0, 0), (.04, .17), (.2, .22), (.36, .17), (.42, .1), (.46, .2), (.5, .11), (.76, .14), (.88, .28), (1, .3)],
    "rook": [(0, .25), (.16, .25), (.2, .2), (.6, .17), (.8, .24), (.88, .3), (1, .32)],
    "bishop": [(-.08, 0), (0, .06), (.08, .14), (.24, .17), (.38, .12), (.44, .2), (.5, .1), (.8, .16), (.9, .29), (1, .31)],
    "queen": [(0, .07), (.06, .22), (.14, .14), (.3, .1), (.6, .13), (.7, .22), (.78, .16), (.9, .3), (1, .32)],
    "king": [(0, .2), (.1, .21), (.22, .12), (.6, .14), (.7, .23), (.78, .16), (.9, .31), (1, .33)],
}
_HEIGHT = {"pawn": 46, "rook": 54, "bishop": 66, "queen": 76, "king": 80, "knight": 60}


def _rnd(d):
    import re
    return re.sub(r"-?\d+\.\d+", lambda mo: str(int(round(float(mo.group())))), d)


def chess_piece(p, kind, x, y, s, col):
    """a piece standing with its base centre at (x, y), s its scale (1 at the front row)"""
    H = _HEIGHT[kind] * s
    ln = outline(col) if col != "#f3e8d2" else "#6a5a44"
    if kind == "knight":
        P = lambda u, v, *k: (x + u * H, y - H + v * H, *k)
        d = smooth([P(-.3, 1, 0), P(-.3, .88, 0), P(-.2, .78), P(-.18, .6), P(-.26, .44), P(-.24, .2), P(-.12, .06), P(-.02, 0), P(.02, -.06, 0),
                    P(.08, .02), P(.24, .12), P(.36, .26), P(.4, .36, 0), P(.34, .42), P(.2, .38), P(.08, .38), P(.16, .54), P(.2, .7), P(.26, .8),
                    P(.3, .88, 0), P(.3, 1, 0)], t=.8); d = _rnd(d)
        with shaded(p, d, col, line=ln):
            p.path(poly([P(.08, .3), P(.6, .3), P(.6, 1.1), P(.12, 1.1)]), shade(col, -.15), line=False)
        p.circle(*P(.08, .2), 1.8 * s + .6, ln, line=False)
        return
    prof = [(y - H + v * H, r * H) for v, r in _PIECES[kind]]
    if kind == "bishop": prof = [(y - H, .001)] + prof[1:]
    d = _rnd(lathe_d(prof, x, tilt=.22))
    with shaded(p, d, col, line=ln):
        p.path(rect_d(x + H * .08, y - H - 10, H, H + 20), shade(col, -.15), line=False)
        p.path(rect_d(x - H * .2, y - H, H * .07, H), shade(col, .35), line=False, opacity=.6)
    if kind == "rook":
        for u in (-.12, .12):
            p.path(rect_d(x + u * H - 2, y - H - 1, 4, H * .08), shade(col, -.3), line=False)
    if kind == "king":
        cx, ty = x, y - H
        p.path(poly([(cx - 2.5 * s, ty - 15 * s), (cx + 2.5 * s, ty - 15 * s), (cx + 2.5 * s, ty - 11 * s), (cx + 7 * s, ty - 11 * s), (cx + 7 * s, ty - 7 * s),
                     (cx + 2.5 * s, ty - 7 * s), (cx + 2.5 * s, ty), (cx - 2.5 * s, ty), (cx - 2.5 * s, ty - 7 * s), (cx - 7 * s, ty - 7 * s),
                     (cx - 7 * s, ty - 11 * s), (cx - 2.5 * s, ty - 11 * s)]), col, line=ln, width=2)
    if kind == "queen":
        cx, ty = x, y - H
        p.path(" ".join(oval_d(cx + u * H, ty - 3 * s + abs(u) * 12 * s, 3 * s, 3 * s) for u in (-.18, -.08, 0, .08, .18)), col, line=ln, width=1.6)
    if kind == "bishop":
        p.stroke("M%s,%s L%s,%s" % (f(x + H * .03), f(y - H * .9), f(x + H * .1), f(y - H * .78)), ln, 1.6)


@A(TG + "chessboard", "Chess set", word="chessboard", note="board in perspective with pieces")
def chessboard(p):
    p.shadow(128, 240, y=226, h=10)
    Q = board_q(14, 242, 206, 54, 202, 120)
    wood = "#8a5532"
    (ax, ay), (bx, by) = Q[0], Q[1]
    p.poly([(ax, ay), (bx, by), (bx, by + 14), (ax, ay + 14)], shade(wood, -.15))
    p.poly(Q, wood)
    inner = [quad_pt(Q, .04, .05), quad_pt(Q, .96, .05), quad_pt(Q, .96, .95), quad_pt(Q, .04, .95)]
    checker(p, inner, 8, 8, "#f1dfbd", "#9c6a3e")
    p.poly(inner, "none", line=shade(wood, -.4), width=1.6)
    W, B = "#f3e8d2", "#3a3236"
    pieces = [("rook", 0, 7, B), ("king", 4, 7, B), ("knight", 5, 6, B),
              ("knight", 5, 2, W), ("pawn", 3, 3, W), ("queen", 3, 0, W), ("king", 4, 0, W), ("rook", 7, 0, W)]
    for kind, i, j, col in sorted(pieces, key=lambda t: -t[2]):
        u, v = .04 + .92 * (i + .5) / 8, .05 + .9 * (j + .5) / 8
        x, y = quad_pt(Q, u, v)
        s = 1 - .3 * v
        sc = round(s * .5 / .04) * .04
        def draw(kind=kind, sc=sc, col=col):
            p.oval(0, 1, 14 * sc, 5 * sc, "#000", line=False, opacity=.18)
            chess_piece(p, kind, 0, 0, sc, col)
        symbol(p, (kind, col, sc), draw, x, y)


@A(TG + "draughts", "Draughts", word="board game", note="checkered board with red and white counters")
def draughts(p):
    p.shadow(128, 240, y=226, h=10)
    Q = board_q(14, 242, 206, 50, 206, 106)
    wood = "#5a3a26"
    (ax, ay), (bx, by) = Q[0], Q[1]
    p.poly([(ax, ay), (bx, by), (bx, by + 12), (ax, ay + 12)], shade(wood, -.15))
    p.poly(Q, wood)
    inner = [quad_pt(Q, .04, .05), quad_pt(Q, .96, .05), quad_pt(Q, .96, .95), quad_pt(Q, .04, .95)]
    checker(p, inner, 8, 8, "#2b2b30", "#f0e2c4")
    W, R = "#f3ebdc", "#c8302c"
    cells = [(1, 0, W), (3, 0, W), (5, 0, W), (7, 0, W), (0, 1, W), (4, 1, W), (6, 1, W), (3, 2, W), (5, 2, W),
             (2, 5, R), (6, 5, R), (1, 6, R), (3, 6, R), (5, 6, R), (7, 6, R), (0, 7, R), (2, 7, R), (6, 7, R), (4, 3, R)]
    for i, j, col in sorted(cells, key=lambda t: -t[1]):
        u, v = .04 + .92 * (i + .5) / 8, .05 + .9 * (j + .5) / 8
        counter(p, inner, u, v, .042, col, h=5 - 2 * v, ring=shade(col, -.25))
    # a crowned king: a second counter stacked
    u, v = .04 + .92 * 4.5 / 8, .05 + .9 * 3.5 / 8
    counter(p, inner, u, v, .042, R, h=5)
    counter(p, [(x, y - 6) for x, y in inner], u, v, .042, R, h=5, ring=shade(R, -.25))


@A(TG + "backgammon", "Backgammon", word="board game", note="open board: points, bar, checkers and dice")
def backgammon(p):
    p.shadow(128, 246, y=224, h=10)
    Q = board_q(6, 250, 204, 30, 226, 76)
    wood = "#8a5532"
    (ax, ay), (bx, by) = Q[0], Q[1]
    p.poly([(ax, ay), (bx, by), (bx, by + 12), (ax, ay + 12)], shade(wood, -.15))
    p.poly(Q, wood)
    felt = "#2f6e4a"
    for u0, u1 in ((.04, .47), (.53, .96)):
        F = [quad_pt(Q, u0, .06), quad_pt(Q, u1, .06), quad_pt(Q, u1, .94), quad_pt(Q, u0, .94)]
        p.poly(F, felt, line=shade(felt, -.4), width=1.6)
        # six points from the front edge, six from the back
        for k in range(6):
            a, b = k / 6, (k + 1) / 6
            for v0, v1, alt in ((0, .42, 0), (1, .58, 1)):
                col = "#e9dcc0" if (k + alt) % 2 == 0 else "#b8322c"
                p.poly([quad_pt(F, a, v0), quad_pt(F, b, v0), quad_pt(F, (a + b) / 2, v1)], col, line=False)
    p.poly([quad_pt(Q, .47, 0), quad_pt(Q, .53, 0), quad_pt(Q, .53, 1), quad_pt(Q, .47, 1)], shade(wood, -.2), line=False)
    W, Bk = "#f3ebdc", "#2b2b30"
    # checkers stacked on a few points (point k of the left field, front row = v 0)
    def field(u0, u1, k, v):
        return u0 + (u1 - u0) * (k + .5) / 6, v
    stacks = [((.04, .47), 0, 0, W, 5), ((.04, .47), 4, 0, Bk, 3), ((.53, .96), 0, 0, Bk, 5), ((.53, .96), 5, 0, W, 2),
              ((.04, .47), 0, 1, Bk, 2), ((.53, .96), 1, 1, W, 4), ((.53, .96), 5, 1, Bk, 3), ((.04, .47), 4, 1, W, 3)]
    for (u0, u1), k, back, col, n in sorted(stacks, key=lambda s: -s[2]):
        u = u0 + (u1 - u0) * (k + .5) / 6
        for j in range(n):
            v = .06 + .88 * (j * .085 + .05) if not back else .94 - .88 * (j * .085 + .05)
            counter(p, Q, u, v, .028, col, h=3)
    die(p, 150, 128, 18, 6, 5, nums=(6, 1, 2), r=4)
    die(p, 176, 136, 18, 6, 5, nums=(3, 1, 2), r=4)


@A(TG + "board-game", "Board game", "items/games/board-game", "board game", note="race board with a track, die and pawns")
def board_game(p):
    p.shadow(128, 240, y=226, h=10)
    Q = board_q(14, 242, 206, 50, 206, 100)
    (ax, ay), (bx, by) = Q[0], Q[1]
    p.poly([(ax, ay), (bx, by), (bx, by + 10), (ax, ay + 10)], "#2f4f7a")
    p.poly(Q, "#f4ecd8", line=outline("#2f4f7a"))
    cols = [RED, YELLOW, GREEN, BLUE]
    n = 9
    cells = []
    for i in range(n):
        cells += [(i, 0), (n - 1, i), (n - 1 - i, n - 1), (0, n - 1 - i)]
    seen = []
    for c in cells:
        if c not in seen: seen.append(c)
    for k, (i, j) in enumerate(seen):
        col = cols[k % 4] if (i, j) not in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)) else "#f2a12e"
        p.path(quad_cell(Q, .04 + .92 * i / n, .05 + .9 * j / n, .04 + .92 * (i + 1) / n, .05 + .9 * (j + 1) / n), col, line=shade("#2f4f7a", -.2), width=1.2)
    # the centre: a compass star
    c = quad_pt(Q, .5, .5)
    p.path(star_d(c[0], c[1], 30, 10, n=4, rot=0).replace("", ""), "none", line=False)
    with p.group("translate(%s %s) scale(1 .55) translate(%s %s)" % (f(c[0]), f(c[1]), f(-c[0]), f(-c[1]))):
        p.path(star_d(c[0], c[1], 44, 14, n=8), "#e9b93c", width=2)
        p.circle(c[0], c[1], 10, RED, width=2)
    # pawns and a die
    for (u, v), col in (((.1, .16), RED), ((.3, .1), BLUE), ((.9, .5), GREEN)):
        x, y = quad_pt(Q, u, v)
        s = 1 - .3 * v
        p.oval(x, y, 9 * s, 3 * s, "#000", line=False, opacity=.2)
        d = smooth([(x - 9 * s, y, 0), (x - 6 * s, y - 10 * s), (x - 3 * s, y - 22 * s), (x - 6 * s, y - 28 * s), (x, y - 36 * s), (x + 6 * s, y - 28 * s),
                    (x + 3 * s, y - 22 * s), (x + 6 * s, y - 10 * s), (x + 9 * s, y, 0)], t=.8)
        p.path(d, col)
        with p.clip(d):
            p.path(rect_d(x + 2 * s, y - 40 * s, 12 * s, 42 * s), shade(col, -.2), line=False)
        p.path(d, "none", line=outline(col))
    die(p, 150, 152, 30, 10, 8, nums=(4, 1, 2), r=6)


@A(TG + "senet", "Senet", word="board game", note="Egyptian game box: 3 x 10 squares, cone and spool pieces, throw sticks")
def senet(p):
    p.shadow(128, 240, h=10)
    ebony, ivory, wood = "#3b2c26", "#ead9b2", "#b0763e"
    x, y, w, h, dx, dy = 22, 132, 176, 56, 40, 46
    # lion-paw feet under the box
    for fx in (34, 176):
        p.path(smooth([(fx - 10, y + h), (fx + 10, y + h), (fx + 12, GROUND - 8), (fx + 20, GROUND, 0), (fx - 12, GROUND, 0)], t=.6), "#c9a14a")
    fd, td, sd = p.box(x, y, w, h, dx, dy, wood, top=ebony, side=shade(wood, -.25))
    Q = [(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)]
    inner = [quad_pt(Q, .03, .08), quad_pt(Q, .97, .08), quad_pt(Q, .97, .92), quad_pt(Q, .03, .92)]
    for i in range(10):
        for j in range(3):
            p.path(quad_cell(inner, (i + .06) / 10, (j + .08) / 3, (i + .94) / 10, (j + .92) / 3), ivory, line=False)
    # a few marked squares
    for i, j in ((5, 1), (9, 0), (8, 0), (7, 0)):
        c = quad_pt(inner, (i + .5) / 10, (j + .5) / 3)
        p.stroke(seg(c[0] - 4, c[1], c[0] + 4, c[1]), ebony, 1.6)
    # the drawer
    with p.clip(fd):
        p.path(rect_d(x + 20, y + 14, w - 40, h - 26, 2), shade(wood, -.12), line=outline(wood), width=2)
        p.stroke(" ".join(seg(x + 4, y + k, x + w - 4, y + k) for k in (6, h - 6)), ivory, 2.4)
    p.circle(x + w / 2, y + h / 2 + 2, 5, ivory, width=2)
    # pieces: spools (one side) and cones (the other)
    def piece(i, j, kind):
        cx, cy = quad_pt(inner, (i + .5) / 10, (j + .5) / 3)
        if kind == "cone":
            p.path(smooth([(cx - 6, cy, 0), (cx - 2, cy - 16), (cx, cy - 18), (cx + 2, cy - 16), (cx + 6, cy, 0)], t=.6), "#2f8fb0", width=2)
        else:
            p.path(poly([(cx - 6, cy), (cx - 6, cy - 4), (cx - 3, cy - 8), (cx - 6, cy - 12), (cx - 6, cy - 15), (cx + 6, cy - 15), (cx + 6, cy - 12),
                         (cx + 3, cy - 8), (cx + 6, cy - 4), (cx + 6, cy)]), ivory, line=outline(ivory), width=1.8)
            p.oval(cx, cy - 15, 6, 2, shade(ivory, .3), width=1.4)
    for i, j, k in sorted([(1, 2, "cone"), (3, 2, "cone"), (6, 1, "cone"), (2, 0, "spool"), (4, 1, "spool"), (8, 2, "spool"), (0, 0, "cone"), (5, 0, "spool")],
                          key=lambda t: -t[1]):
        piece(i, j, k)
    # throwing sticks in front
    for i in range(4):
        with rot(p, 160, 220, -8 + i * 5):
            p.path(rect_d(110 + i * 6, 214 + i * 4, 110, 7, 3.5), ivory if i % 2 else wood, width=2)


@A(TG + "go-board", "Go board", word="board game", note="goban on feet, 13 x 13 grid, black and white stones on the points")
def go_board(p):
    p.shadow(128, 236, h=8)
    kaya = "#e6bf7a"
    Q = board_q(20, 236, 178, 54, 202, 88)
    t = 30
    (ax, ay), (bx, by) = Q[0], Q[1]
    for x in (40, 216):
        p.path(smooth([(x - 14, ay + t - 2), (x + 14, ay + t - 2), (x + 10, GROUND - 4), (x + 12, GROUND, 0), (x - 12, GROUND, 0), (x - 10, GROUND - 4)], t=.7),
               shade(kaya, -.3))
    front = poly([(ax, ay), (bx, by), (bx, by + t), (ax, ay + t)])
    p.path(front, shade(kaya, -.12))
    hatch(p, front, [(ax, ay + k, bx, by + k + 1) for k in (8, 15, 22)], shade(kaya, -.32), 1.2, .6)
    p.poly(Q, kaya)
    inner = [quad_pt(Q, .06, .07), quad_pt(Q, .94, .07), quad_pt(Q, .94, .93), quad_pt(Q, .06, .93)]
    n = 12
    grid_q(p, inner, n, n, "#3b2c1e", 1.1)
    for i, j in ((3, 3), (3, 9), (9, 3), (9, 9), (6, 6)):
        x, y = quad_pt(inner, i / n, j / n)
        p.oval(x, y, 2.4, 1.5, "#3b2c1e", line=False)
    stones = [(3, 3, 0), (4, 3, 1), (9, 9, 0), (6, 6, 1), (7, 6, 0), (6, 7, 0), (3, 9, 1), (9, 3, 1), (10, 4, 0), (4, 8, 0), (7, 8, 1),
              (5, 4, 0), (8, 9, 1), (5, 5, 1), (3, 5, 1), (4, 5, 0), (2, 4, 1), (9, 5, 0), (8, 4, 1), (10, 9, 1), (9, 8, 0), (6, 2, 0), (7, 3, 1)]
    for i, j, black in sorted(stones, key=lambda s: -s[1]):
        x, y = quad_pt(inner, i / n, j / n)
        (x0, _), (x1, _) = quad_pt(inner, (i - .5) / n, j / n), quad_pt(inner, (i + .5) / n, j / n)
        (_, y0), (_, y1) = quad_pt(inner, i / n, (j - .5) / n), quad_pt(inner, i / n, (j + .5) / n)
        rx, ry = round((x1 - x0) * .48 * 2) / 2, round(abs(y1 - y0) * .62 * 2) / 2
        col = "#26262a" if black else "#f6f4ee"
        def draw(rx=rx, ry=ry, col=col, black=black):
            p.oval(1, 1.5, rx, ry * .9, "#000", line=False, opacity=.2)
            p.oval(0, 0, rx, ry, col, line=outline(col) if black else "#8f8a80", width=1.4)
            p.oval(-rx * .3, -ry * .3, rx * .3, ry * .25, WHITE, line=False, opacity=.5 if black else .9)
        symbol(p, ("stone", rx, ry, black), draw, x, y)


def mj_tile(p, x, y, w, h, kind, back="#2f8a5a"):
    t = 8
    p.path(rect_d(x + t * .6, y + t * .5, w, h, 7), back)
    p.path(rect_d(x + t * .25, y + t * .2, w, h, 7), "#f6efe0", line=outline("#c7bfa8"))
    d = rect_d(x, y, w, h, 7)
    p.path(d, "#fbf6ea", line=outline("#c7bfa8"))
    cx, cy = x + w / 2, y + h / 2
    def ring(X, Y, c, rr=w * .16):
        p.circle(X, Y, rr, c, width=1.6)
        p.circle(X, Y, rr * .5, WHITE, line=False)
        p.circle(X, Y, rr * .22, c, line=False)
    if kind == "dots":
        for (u, v), c in zip(((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)), ("#2f6fc0", "#3f9a4f", "#d23f31", "#3f9a4f", "#2f6fc0")):
            ring(cx + u * w * .26, cy + v * h * .3, c)
    elif kind == "three":
        for (u, v), c in zip(((-1, -1), (0, 0), (1, 1)), ("#2f6fc0", "#d23f31", "#3f9a4f")):
            ring(cx + u * w * .24, cy + v * h * .28, c, w * .17)
    elif kind in ("bamboo", "bamboo9"):
        cols = (-1, 0, 1)
        rows = (-1, 1) if kind == "bamboo" else (-1, 0, 1)
        for v in rows:
            for u in cols:
                X, Y = cx + u * w * .26, cy + v * h * (.22 if kind == "bamboo" else .29)
                c = "#3f9a4f" if (u or kind == "bamboo9") and not (kind == "bamboo9" and v == 0) else "#d23f31"
                hh = h * (.32 if kind == "bamboo" else .22)
                p.path(rect_d(X - 3.5, Y - hh / 2, 7, hh, 3), c, width=1.4)
                p.stroke(seg(X - 3.5, Y, X + 3.5, Y), shade(c, -.4), 1.4)
    elif kind == "white":
        p.raw('<path d="%s" fill="#2f6fc0" fill-rule="evenodd"/>' % (rect_d(x + w * .18, y + h * .14, w * .64, h * .72, 3) + " " +
                                                                    rect_d(x + w * .28, y + h * .24, w * .44, h * .52, 2)))
    elif kind == "flower":
        for i in range(6):
            a = math.radians(i * 60)
            p.oval(cx + w * .16 * math.sin(a), cy - h * .12 - h * .1 * math.cos(a), w * .1, w * .1, "#d23f31", width=1.4)
        p.circle(cx, cy - h * .12, w * .07, YELLOW, width=1.2)
        p.stroke(smooth([(cx, cy), (cx - 3, cy + h * .2), (cx + 2, cy + h * .36)], closed=False), "#3f9a4f", 2.4)
        p.path(leaf_d_((cx, cy + h * .2), (cx + w * .24, cy + h * .12), 8), "#3f9a4f", width=1.4)


def leaf_d_(a, b, w):
    from core import leaf_d
    return leaf_d(a, b, w)


@A(TG + "mahjong", "Mahjong tiles", note="carved tiles standing in a wall, two more on top: dots, bamboo, white dragon, flower")
def mahjong(p):
    p.shadow(128, 236, h=8)
    w, h = 50, 70
    for i, k in enumerate(("dots", "bamboo", "white", "flower")):
        mj_tile(p, 12 + i * 58, 150, w, h, k)
    mj_tile(p, 66, 76, w, h, "three")
    mj_tile(p, 130, 76, w, h, "bamboo9")


def domino(p, cx, cy, w, a, b, ang=0, body="#26262c", pip=WHITE, t=6):
    h = w * 2
    with rot(p, cx, cy, ang):
        p.path(rect_d(cx - w / 2 + t, cy - h / 2 + t * .7, w, h, 7), shade(body, .25))
        d = rect_d(cx - w / 2, cy - h / 2, w, h, 7)
        p.path(d, body, line=outline("#55555c"))
        p.stroke(seg(cx - w * .36, cy, cx + w * .36, cy), shade(body, .45), 2.2)
        p.circle(cx, cy, 2.6, GOLD, line=False)
        pips(p, pip_pts(a, cx, cy - h / 4, w * .36), w * .075, pip)
        pips(p, pip_pts(b, cx, cy + h / 4, w * .36), w * .075, pip)


@A(TG + "dominoes", "Dominoes", note="domino tiles, front view")
def dominoes(p):
    p.shadow(128, 220, h=8)
    domino(p, 64, 150, 52, 6, 4, -8)
    domino(p, 128, 140, 52, 3, 5, 0)
    domino(p, 192, 150, 52, 2, 6, 10)
    domino(p, 128, 206, 40, 1, 2, 90)


def piece_d(x, y, s, e):
    """a jigsaw piece s square at (x, y); e = (top, right, bottom, left): 1 a tab out, -1 a blank in, 0 a flat edge"""
    pts = []
    def edge(p0, p1, k):
        (x0, y0), (x1, y1) = p0, p1
        ux, uy = (x1 - x0) / s, (y1 - y0) / s
        nx, ny = uy, -ux          # outward for a clockwise square
        P = lambda u, v, *c: (x0 + ux * u * s + nx * v * s * k, y0 + uy * u * s + ny * v * s * k, *c)
        out = [(x0, y0, 0)]
        if k:
            out += [P(.36, 0, 0), P(.4, .06), P(.34, .18), P(.42, .3), P(.5, .32), P(.58, .3), P(.66, .18), P(.6, .06), P(.64, 0, 0)]
        return out
    c = [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
    for i in range(4):
        pts += edge(c[i], c[(i + 1) % 4], e[i])
    return smooth(pts, t=.9)


@A(TG + "jigsaw", "Jigsaw puzzle", note="four interlocking pieces of a picture, one lifted out")
def jigsaw(p):
    p.shadow(128, 220, h=8, opacity=.12)
    s = 76
    x0, y0 = 40, 60
    pieces = [((0, 0), (0, 1, -1, 0)), ((1, 0), (0, 0, 1, -1)), ((0, 1), (1, -1, 0, 0))]
    def picture(ox=0, oy=0):
        p.rect(0, 0, 256, 256, "#8fc7ea", line=False)
        p.circle(x0 + s * 1.5 + ox, y0 + s * .4 + oy, 22, "#f6c445", line=False)
        p.path(smooth([(0, y0 + s * 1.2 + oy), (x0 + s * .6 + ox, y0 + s * .9 + oy), (x0 + s * 1.4 + ox, y0 + s * 1.25 + oy), (256, y0 + s * 1.0 + oy),
                       (256, 256), (0, 256)]), "#5fae4f", line=False)
        p.path(smooth([(0, y0 + s * 1.6 + oy), (x0 + s + ox, y0 + s * 1.4 + oy), (256, y0 + s * 1.7 + oy), (256, 256), (0, 256)]), "#3f8a3f", line=False)
        for k in range(3):
            p.path(regular_d(x0 + s * (.3 + k * .35) + ox, y0 + s * .8 + oy, 14, 3), "#2f6e3a", line=False)
    for (i, j), e in pieces:
        d = piece_d(x0 + i * s, y0 + j * s, s, e)
        with p.clip(d):
            picture()
        p.path(d, "none", line="#3a5a6a", width=2.4)
    # the fourth piece lifted, turned, lying apart
    with rot(p, 186, 190, 18):
        ox, oy = 150 - (x0 + s), 150 - (y0 + s)
        d = piece_d(150, 150, s, (-1, 0, 0, 1))
        p.path(d, "#000", line=False, opacity=.15)
        with p.group("translate(-4 -6)"):
            with p.clip(d):
                picture(ox, oy)
            p.path(d, "none", line="#3a5a6a", width=2.4)


@A(TG + "puzzle-cube", "Puzzle cube", word="cube", note="a scrambled 3 x 3 rotating cube (non-standard colours)")
def puzzle_cube(p):
    p.shadow(128, 200, h=10)
    cols = ["#e85d9a", "#2bb3a6", "#8fd14f", "#7b5fd1", "#f2a33a", "#5fb3ef"]
    R = random.Random(11)
    x, y, s, dx, dy = 44, 104, 120, 56, 46
    body = "#26262c"
    p.box(x, y, s, s, dx, dy, body, top=body, side=body)
    F = [(x, y + s), (x + s, y + s), (x + s, y), (x, y)]
    T = [(x, y), (x + s, y), (x + s + dx, y - dy), (x + dx, y - dy)]
    S = [(x + s, y + s), (x + s + dx, y + s - dy), (x + s + dx, y - dy), (x + s, y)]
    for Q, k in ((F, 0), (T, .1), (S, -.18)):
        for i in range(3):
            for j in range(3):
                c = shade(R.choice(cols), k)
                cell = [quad_pt(Q, (i + .1) / 3, (j + .1) / 3), quad_pt(Q, (i + .9) / 3, (j + .1) / 3), quad_pt(Q, (i + .9) / 3, (j + .9) / 3),
                        quad_pt(Q, (i + .1) / 3, (j + .9) / 3)]
                p.path(rpoly_d(cell, 4), c, line=False)
                if Q is F:
                    a, b = cell[3], cell[2]
                    p.stroke(seg(a[0] + 5, a[1] + 6, a[0] + 14, a[1] + 6), WHITE, 2.2, .45)


@A(TG + "dartboard", "Dartboard", "items/games/dartboard", "darts", note="board with segments and rings, three darts in it")
def dartboard(p):
    cx, cy, R = 122, 124, 104
    p.shadow(128, 120, y=GROUND + 2, h=6, opacity=.1)
    p.circle(cx, cy, R, "#2a2622")
    p.circle(cx, cy, R * .78, "#e6dcc0", line=False)
    def wedge(r0, r1, a0, a1):
        A = lambda r, a: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
        p0, p1, p2, p3 = A(r1, a0), A(r1, a1), A(r0, a1), A(r0, a0)
        return "M%s,%s A%s,%s 0 0 1 %s,%s L%s,%s A%s,%s 0 0 0 %s,%s Z" % (f(p0[0]), f(p0[1]), f(r1), f(r1), f(p1[0]), f(p1[1]), f(p2[0]), f(p2[1]),
                                                                           f(r0), f(r0), f(p3[0]), f(p3[1]))
    dark, rings = [], {0: [], 1: []}
    for i in range(20):
        a0, a1 = -9 + i * 18, 9 + i * 18
        if i % 2: dark.append(wedge(R * .1, R * .78, a0, a1))
        rings[i % 2].append(wedge(R * .72, R * .78, a0, a1))
        rings[i % 2].append(wedge(R * .44, R * .5, a0, a1))
    p.path(" ".join(dark), "#2a2622", line=False)
    p.path(" ".join(rings[0]), "#b3202a", line=False)
    p.path(" ".join(rings[1]), "#2f6e3a", line=False)
    p.stroke(" ".join(oval_d(cx, cy, r, r) for r in (R * .78, R * .72, R * .5, R * .44)), "#c9ced4", 1.2)
    p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx + R * .1 * math.sin(math.radians(a))), f(cy - R * .1 * math.cos(math.radians(a))),
                                         f(cx + R * .78 * math.sin(math.radians(a))), f(cy - R * .78 * math.cos(math.radians(a)))) for a in range(-9, 351, 18)),
             "#c9ced4", 1.2)
    p.circle(cx, cy, R * .1, "#2f6e3a", line="#c9ced4", width=1.2)
    p.circle(cx, cy, R * .045, "#b3202a", line="#c9ced4", width=1.2)
    # darts: point in the board, the barrel and flights standing out toward the viewer (down-right)
    for (x, y), c in (((cx + 18, cy - 40), "#d23f31"), ((cx - 30, cy + 10), "#2f6fc0"), ((cx + 6, cy + 4), "#f2c12e")):
        tip = (x, y)
        end = (x + 52, y + 30)
        p.path(capsule_d(tip, (x + 18, y + 10.4), 3, 7), SILVER, width=1.6)
        p.path(capsule_d((x + 16, y + 9), (x + 32, y + 18.5), 7, 5), "#6b7078", width=1.6)
        p.stroke(seg(x + 32, y + 18.5, x + 48, y + 27.7), "#2b2b30", 3)
        for k in (-1, 1):
            p.path(poly([(x + 38, y + 21), (x + 56 + k * 4, y + 26 - k * 12), (x + 56, y + 32), (x + 48, y + 28)]), c if k > 0 else shade(c, -.2), width=1.6)


def skittle(p, x, base, H, col="#e8cfa2", band=RED):
    prof = [(base - H, .001), (base - H * .96, H * .07), (base - H * .86, H * .1), (base - H * .74, H * .08), (base - H * .62, H * .07),
            (base - H * .45, H * .13), (base - H * .25, H * .17), (base - H * .08, H * .13), (base, H * .1)]
    def draw():
        d = lathe_d([(yy - base, r) for yy, r in prof], 0, tilt=.2)
        with shaded(p, d, col):
            p.rect(-H * .3, -H * .7, H * .6, H * .045, band, line=False)
            p.rect(-H * .3, -H * .62, H * .6, H * .03, band, line=False)
            p.path(rect_d(H * .04, -H - 4, H * .3, H + 8), shade(col, -.15), line=False)
            p.path(rect_d(-H * .1, -H, H * .03, H), WHITE, line=False, opacity=.5)
    symbol(p, ("skittle", H, col, band), draw, x, base)


@A(TG + "skittles", "Skittles", "items/games/skittles", "bowling", note="wooden pins and a wooden ball")
def skittles(p):
    p.shadow(132, 236, h=10)
    for x, b, H in ((92, 176, 88), (132, 176, 88), (172, 176, 88)):
        skittle(p, x, b, H)
    for x, b, H in ((72, 204, 100), (112, 206, 100), (152, 206, 100), (192, 204, 100)):
        skittle(p, x, b, H)
    for x, b, H in ((94, 230, 110), (170, 230, 110)):
        skittle(p, x, b, H)
    bc = "#8f5a2d"
    p.circle(42, 206, 26, bc)
    p.stroke(" ".join(oval_d(42, 206, r, r * .4) for r in (12, 20)), shade(bc, -.3), 1.6, .7)
    glint(p, 32, 194, 7, 4)


def knuckle(p, cx, base, s, face="pit", col="#ece2c8", tilt=0):
    """a sheep's astragalus resting on the ground at base: a squat knobbly block, waisted along its long sides;
    face: 'pit' (the broad face with its deep hollow), 'ridge' (the other broad face, an S-curved ridge), 'end' (a narrow
    end, nearly square), 'side' (a narrow long side, a groove along it)"""
    w = .62 if face == "end" else 1.0
    hh = 1.0 if face in ("pit", "ridge") else .82
    P = lambda x, y: (cx + x * s * w, base - y * s * hh)
    pts = [P(-1, .12), P(-.97, .62), P(-.62, .96), P(-.22, .86), P(0, .78), P(.26, .88), P(.66, .98), P(.98, .68), P(1, .2),
           P(.86, .02), P(.32, 0), P(0, .07), P(-.38, 0), P(-.86, .02)]
    with rot(p, cx, base, tilt):
        p.oval(cx, base, s * w * .95, s * .12, "#000", line=False, opacity=.16)
        d = smooth(pts, t=.9)
        ln = outline("#a89670") if col == "#ece2c8" else outline(col)
        with shaded(p, d, col, line=ln):
            p.path(smooth([P(-1.3, .4), P(0, .3), P(1.3, .42), P(1.3, -.3), P(-1.3, -.3)]), shade(col, -.17), line=False)
            for x in (-.62, .64):
                p.oval(*P(x, .78), s * w * .2, s * .12, shade(col, .45), line=False, opacity=.8)
            if face == "pit":
                p.oval(*P(.04, .5), s * .36, s * .22, shade(col, -.32), line=shade(col, -.5), width=1.8)
                p.oval(*P(.1, .46), s * .22, s * .12, shade(col, -.5), line=False)
                p.stroke(arc_d(*P(.04, .5), s * .36, s * .22, 200, 340), shade(col, .45), 2, .9)
            elif face == "ridge":
                S = smooth([P(-.62, .3), P(-.28, .62), P(.08, .4), P(.42, .68), P(.7, .52)], closed=False)
                p.stroke(S, shade(col, -.4), 5)
                p.stroke(S, shade(col, .4), 2)
            elif face == "end":
                p.oval(*P(0, .48), s * w * .32, s * .2, shade(col, -.25), line=False)
            else:
                p.stroke(smooth([P(-.8, .5), P(-.3, .42), P(.3, .52), P(.8, .44)], closed=False), shade(col, -.38), 3)


@A(TG + "knucklebones", "Knucklebones", "items/games/knucklebones", note="five sheep's knucklebones on the ground, each showing a different face")
def knucklebones(p):
    p.shadow(128, 236, h=8, opacity=.08)
    bone, red = "#ece2c8", "#c8443a"
    for x, base, s, face, c, t in ((184, 178, 36, "end", bone, 4), (92, 180, 40, "side", bone, -3), (56, 226, 44, "pit", bone, -2),
                                   (150, 230, 48, "ridge", bone, 2), (222, 222, 30, "pit", red, 5)):
        knuckle(p, x, base, s, face, c, t)


@A(TG + "pinball", "Pinball machine", word="pinball machine", note="machine on legs: lit back box, sloping playfield, flippers")
def pinball(p):
    p.shadow(128, 200, h=8)
    body, trim = "#2f3a7a", "#e2b33a"
    # legs
    for x0, x1, yb in ((70, 62, GROUND), (186, 194, GROUND), (82, 80, 210), (174, 176, 210)):
        p.path(capsule_d((x0, 176 if yb == GROUND else 150), (x1, yb), 9, 8), SILVER, width=2)
        p.path(rect_d(x1 - 8, yb - 4, 16, 6, 2), "#6b7078", width=2)
    # cabinet front and sides
    p.poly([(60, 160), (196, 160), (190, 192), (66, 192)], body)
    p.path(rect_d(110, 168, 36, 18, 2), "#26262c", width=2)
    for x in (118, 136):
        p.path(rect_d(x - 3, 172, 6, 8, 1), "#d23f31", line=False)
    # the playfield in perspective, under glass
    Q = [(60, 160), (196, 160), (176, 96), (80, 96)]
    p.poly([(56, 160), (60, 160), (80, 96), (76, 98)], shade(body, -.3))
    p.poly([(200, 160), (196, 160), (176, 96), (180, 98)], shade(body, -.3))
    p.poly(Q, "#f2e1b0")
    with p.clip(poly(Q)):
        p.poly([quad_pt(Q, 0, .55), quad_pt(Q, 1, .55), quad_pt(Q, 1, 1), quad_pt(Q, 0, 1)], "#6fb3e0", line=False)
        p.path(star_d(*quad_pt(Q, .5, .4), 16, 6, n=8), "#e86a3a", line=False)
        for u, v, c in ((.3, .78, "#d23f31"), (.5, .88, "#2f9a4f"), (.7, .78, "#d23f31")):
            x, y = quad_pt(Q, u, v)
            p.oval(x, y, 9, 6, c, line=outline(c), width=1.6)
            p.oval(x, y - 1, 4, 2.5, WHITE, line=False)
        for u in (.2, .8):
            a, b, c = quad_pt(Q, u, .18), quad_pt(Q, u, .42), quad_pt(Q, u + (.12 if u < .5 else -.12), .2)
            p.poly([a, b, c], "#e2b33a", width=1.6)
        for u, ang in ((.36, 1), (.64, -1)):
            x, y = quad_pt(Q, u, .06)
            p.path(capsule_d((x - ang * 12, y - 4), (x + ang * 4, y), 7, 4), "#f6f6f6", width=1.6)
        p.circle(*quad_pt(Q, .56, .3), 3.5, SILVER, width=1.2)
        glint(p, 100, 120, 20, 3, rot=-60, op=.35)
    p.poly(Q, "none", line=outline(body))
    # the back box with lights
    bb = rect_d(76, 20, 104, 78, 4)
    p.path(bb, body)
    p.path(rect_d(84, 28, 88, 60, 3), "#1e1e3a", line=outline(trim), width=2)
    with p.clip(rect_d(84, 28, 88, 60, 3)):
        p.path(star_d(128, 58, 34, 12, n=12), "#e2b33a", line=False)
        p.circle(128, 58, 12, "#d23f31", line=False)
        dots(p, [(90 + i * 8.5, 32) for i in range(10)] + [(90 + i * 8.5, 84) for i in range(10)], "#f6e27a", 3.6)
    p.path(rect_d(72, 14, 112, 10, 3), trim)
    p.path(rect_d(86, 96, 84, 6, 2), "#26262c", width=2)


# ======================================================================================================================
# sports: balls
# ======================================================================================================================


@A(SP + "football", "Football", word="football", note="black-and-white panelled ball (truncated icosahedron)")
def football_(p):
    p.shadow(128, 160, h=10)
    football(p, 128, 148, 80)


@A(SP + "basketball", "Basketball", word="basketball", note="orange ball with its black ribs")
def basketball(p):
    p.shadow(128, 160, h=10)
    ball(p, 128, 148, 80, "basketball", rot=-20)


@A(SP + "volleyball", "Volleyball", word="volleyball", note="three groups of curved panels")
def volleyball(p):
    p.shadow(128, 160, h=10)
    ball(p, 128, 148, 80, "volleyball", rot=10)


@A(SP + "rugby-ball", "Rugby ball", word="ball", note="oval ball with four seams and the lace")
def rugby_ball(p):
    p.shadow(128, 190, h=10)
    rugby(p, 128, 150, 206, 128, rot=-16)


# ======================================================================================================================
# rackets, bats, sticks, clubs (a local frame: the business end at the top, rotated into place)
# ======================================================================================================================


def racket(p, cx, cy, ang, rx, ry, frame, grip, L, shaft_w=10, throat=True, strings="#f1efe6", step=7, fw=8):
    """a racket, its head's centre at (cx, cy), the handle running out at ang degrees from straight down; L the length
    from the head's centre to the butt"""
    with rot(p, cx, cy, ang):
        y_neck = cy + ry
        if throat:
            for sx in (-1, 1):
                p.path(capsule_d((cx + sx * rx * .55, cy + ry * .8), (cx + sx * shaft_w * .3, y_neck + ry * .5), fw, fw * .8), frame)
            p.path(capsule_d((cx, y_neck + ry * .45), (cx, cy + L * .62), shaft_w, shaft_w * 1.1), frame)
        else:
            p.path(capsule_d((cx, y_neck - 2), (cx, cy + L * .66), shaft_w, shaft_w), frame)
        # the grip with a spiral wrap
        g = capsule_d((cx, cy + L * .6), (cx, cy + L), shaft_w * 2.2 if throat else shaft_w * 2.6, shaft_w * 2.4 if throat else shaft_w * 2.6)
        p.path(g, grip)
        hatch(p, g, [(cx - 20, cy + L * .6 + k, cx + 20, cy + L * .6 + k + 8) for k in range(0, int(L * .42), 8)], shade(grip, -.3), 1.6, .8)
        p.sheen(g, cx - shaft_w * .7, cx - shaft_w * .3, opacity=.3)
        ring = oval_d(cx, cy, rx, ry) + " " + oval_d(cx, cy, rx - fw, ry - fw)
        inner = oval_d(cx, cy, rx - fw, ry - fw)
        p.path(inner, strings, line=False, opacity=.25)
        string_bed(p, inner, (cx - rx, cy - ry, cx + rx, cy + ry), step, shade(strings, -.35), 1.3)
        eo(p, ring, frame)
        p.stroke(arc_d(cx, cy, rx - fw / 2, ry - fw / 2, 190, 260), shade(frame, .45), max(1.5, fw * .3), .8)


@A(SP + "tennis-racket", "Tennis racket", word="racket", note="racket with a string bed, a tennis ball")
def tennis_racket(p):
    p.shadow(128, 200, h=8, opacity=.12)
    racket(p, 112, 82, -40, 48, 62, "#2f3a52", "#e9e2cf", 190, shaft_w=10, fw=9, strings="#dfe6ea")
    p.shadow(62, 50, y=GROUND, h=4)
    ball(p, 62, 206, 25, "tennis", rot=20)


def shuttlecock(p, x, y, ang, s=1.0):
    with rot(p, x, y, ang):
        L, w0, w1 = 64 * s, 12 * s, 34 * s
        skirt = poly([(x - w0, y), (x + w0, y), (x + w1, y - L), (x - w1, y - L)])
        p.path(skirt, "#f7f7f2", line=outline("#b9bec6"))
        with p.clip(skirt):
            p.stroke(" ".join(seg(x + w0 * k / 4, y, x + w1 * k / 4, y - L) for k in range(-4, 5, 2)), "#c9ced4", 1.4)
            p.stroke(" ".join(seg(x - 40, y - L * t, x + 40, y - L * t) for t in (.35, .5)), "#c43c3c", 2.2)
            p.path(smooth([(x - w1, y - L - 6), (x - w1 * .5, y - L + 8), (x, y - L - 4), (x + w1 * .5, y - L + 8), (x + w1, y - L - 6), (x + w1, y - L - 20),
                           (x - w1, y - L - 20)], t=.8), "#f4f1ea", line=False, opacity=0)
        p.stroke(smooth([(x - w1, y - L), (x - w1 * .66, y - L + 6), (x - w1 * .33, y - L), (x, y - L + 6), (x + w1 * .33, y - L), (x + w1 * .66, y - L + 6), (x + w1, y - L)],
                        closed=False), outline("#b9bec6"), 2)
        cork = smooth([(x - w0 - 2, y, 0), (x + w0 + 2, y, 0), (x + w0, y + 10 * s), (x, y + 15 * s), (x - w0, y + 10 * s)], t=.9)
        p.path(rect_d(x - w0 - 2, y - 5, 2 * w0 + 4, 7, 2), "#2f6fc0", width=1.8)
        p.path(cork, WHITE, line=outline("#b9bec6"))


@A(SP + "badminton", "Badminton racket and shuttlecock", word="racket", note="light racket on a thin shaft, a feathered shuttle")
def badminton(p):
    p.shadow(128, 200, h=8, opacity=.12)
    racket(p, 92, 62, -32, 30, 38, "#c8302c", "#2b2b30", 194, shaft_w=4, throat=False, step=5, fw=5, strings="#dfe6ea")
    shuttlecock(p, 44, 212, 62, 1.0)


@A(SP + "table-tennis", "Table tennis bat", word="table tennis", note="red-rubber paddle and a ball")
def table_tennis(p):
    p.shadow(128, 190, h=8, opacity=.12)
    wood = "#d9a86a"
    with rot(p, 108, 100, -30):
        # handle: flared wood with a cork strip
        hd = smooth([(96, 150, 0), (120, 150, 0), (118, 176), (124, 222), (120, 232, 0), (96, 232, 0), (92, 222), (98, 176)], t=.7)
        p.path(hd, wood)
        p.path(rect_d(104, 152, 8, 78, 2), "#b8743a", width=1.6)
        p.circle(108, 100, 64, wood)
        p.circle(108, 98, 60, "#c8302c")
        with p.clip(oval_d(108, 98, 60, 60)):
            p.path(oval_d(130, 120, 70, 70), shade("#c8302c", -.12), line=False)
            speckle(p, oval_d(108, 98, 60, 60), (48, 38, 168, 158), 40, 1.2, shade("#c8302c", -.25), seed=3)
        glint(p, 80, 66, 14, 6)
    p.shadow(206, 30, y=GROUND, h=3)
    p.circle(206, 210, 14, WHITE, line=outline("#b9bec6"))
    glint(p, 201, 205, 4, 2.5, op=.9)
    p.oval(206, 214, 10, 7, "#000", line=False, opacity=.05)


def bat_d(x0, y0, x1, y1, w_knob, w_handle, w_barrel):
    """a baseball bat from the knob (x0, y0) to the end cap (x1, y1)"""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    prof = [(0, w_knob), (.03, w_knob), (.05, w_handle * .9), (.1, w_handle), (.38, w_handle * 1.05), (.62, w_barrel * .82), (.8, w_barrel), (.97, w_barrel * .98)]
    P = lambda t, o, *k: (x0 + ux * L * t + nx * o, y0 + uy * L * t + ny * o, *k)
    left = [P(t, w / 2) for t, w in prof]
    right = [P(t, -w / 2) for t, w in reversed(prof)]
    return smooth(left + [P(1, w_barrel * .32)] + [P(1.0, -w_barrel * .32)] + right, t=.7)


@A(SP + "baseball-bat", "Baseball bat and ball", word="bat", note="ash bat and a stitched ball")
def baseball_bat(p):
    p.shadow(128, 210, h=8, opacity=.12)
    wood = "#e0b77e"
    d = bat_d(40, 222, 214, 26, 22, 12, 34)
    p.path(d, wood)
    with p.clip(d):
        p.path(poly([(40, 236), (230, 40), (240, 50), (50, 246)]), shade(wood, -.18), line=False)
        p.stroke(" ".join(seg(30 + k, 228 + k * .2, 230 + k * .5, 20 + k) for k in (-6, 4, 12)), shade(wood, -.25), 1.2, .5)
        L = math.hypot(174, 196); ux, uy = 174 / L, -196 / L; nx, ny = -uy, ux
        B = lambda t, o: (40 + ux * L * t + nx * o, 222 + uy * L * t + ny * o)
        p.path(poly([B(.06, 20), B(.3, 20), B(.3, -20), B(.06, -20)]), "#2b2b30", line=False)
        p.stroke(" ".join(seg(*B(.07 + k * .028, 20), *B(.085 + k * .028, -20)) for k in range(8)), "#4a4a52", 2)
        p.sheen(d, 0, 0, opacity=0)
    p.path(d, "none", line=outline(wood))
    p.shadow(196, 56, h=4)
    ball(p, 196, 202, 28, "baseball", rot=30)


@A(SP + "baseball-glove", "Baseball glove", word="baseball", note="leather mitt, pocket toward the viewer, laced web")
def baseball_glove(p):
    p.shadow(128, 170, h=10)
    lea, lace = "#b8743a", "#6b3a1e"
    # fingers fanned up, the thumb out to the left, the web between them
    fingers = [((132, 140), (104, 36), 34), ((150, 140), (142, 30), 34), ((166, 146), (178, 40), 32), ((178, 158), (208, 66), 30)]
    web = smooth([(70, 120), (56, 84), (78, 58), (106, 60), (116, 110)], t=.8)
    p.path(web, shade(lea, -.15))
    with p.clip(web):
        p.stroke(" ".join(seg(50 + k * 12, 60, 70 + k * 12, 130) for k in range(6)) + " " + " ".join(seg(50, 66 + k * 12, 120, 60 + k * 12) for k in range(6)),
                 lace, 3)
    p.path(web, "none", line=outline(lea))
    ds = [capsule_d(a, b, w, w * .9) for a, b, w in fingers]
    thumb = capsule_d((112, 182), (52, 110), 40, 32)
    palm = smooth([(80, 150), (100, 112), (150, 112), (196, 126), (206, 170), (186, 206), (140, 218), (100, 210), (78, 186)], t=.9)
    for d in ds + [thumb, palm]:
        p.path(d, "none", line=outline(lea), width=6)
    for d in ds + [thumb, palm]:
        p.path(d, lea, line=False)
    # finger seams, the pocket, lacing along the edges
    for (a, b, w) in fingers:
        p.stroke(seg(a[0], a[1] - 20, b[0] + (a[0] - b[0]) * .1, b[1] + 10), shade(lea, -.3), 1.6, .8)
    pocket = oval_d(142, 158, 44, 38, -10)
    p.path(pocket, shade(lea, -.12), line=False)
    with p.clip(pocket):
        p.path(oval_d(160, 176, 40, 34), shade(lea, -.22), line=False)
    dashed(p, smooth([(72, 120), (56, 98), (60, 80)], closed=False), lace, 3.2, "4 5")
    dashed(p, smooth([(110, 30), (140, 20), (176, 30), (210, 56)], closed=False), lace, 3, "4 6")
    # wrist strap and the padded cuff
    p.path(rect_d(104, 200, 80, 22, 8), shade(lea, -.25))
    p.path(rect_d(150, 202, 26, 18, 4), lace, width=2)
    p.circle(162, 211, 4, GOLD, width=1.4)
    glint(p, 120, 132, 16, 5, rot=-40, op=.35)


@A(SP + "cricket-bat", "Cricket bat", word="bat", note="flat willow blade with a sprung handle, a red ball")
def cricket_bat(p):
    p.shadow(128, 200, h=8, opacity=.12)
    willow = "#ecd29e"
    with rot(p, 112, 128, 28):
        blade = smooth([(88, 104, 0), (100, 92), (124, 92), (136, 104, 0), (138, 226), (132, 238), (92, 238), (86, 226)], t=.6)
        p.path(blade, willow)
        with p.clip(blade):
            p.path(rect_d(122, 80, 30, 170), shade(willow, -.15), line=False)
            p.stroke(" ".join(seg(94 + k * 6, 96, 94 + k * 6, 240) for k in range(7)), shade(willow, -.22), 1, .5)
            p.path(rect_d(80, 120, 70, 16), "#2f3a52", line=False)
        p.path(blade, "none", line=outline(willow))
        g = capsule_d((112, 18), (112, 96), 15, 14)
        p.path(g, "#2b2b30")
        hatch(p, g, [(100, 20 + k, 124, 26 + k) for k in range(0, 80, 6)], "#4a4a52", 2, .9)
    p.shadow(206, 40, h=4)
    c = "#b3202a"
    p.circle(206, 212, 20, c)
    p.stroke(smooth([(190, 200), (206, 212), (222, 224)], closed=False), "#f1efe6", 2.4)
    dashed(p, smooth([(190, 204), (204, 216), (220, 228)], closed=False), "#f1efe6", 1.4, "2 3")
    glint(p, 199, 204, 5, 3)


@A(SP + "hockey-stick", "Hockey stick", word="hockey", note="ice hockey stick with taped blade, a puck")
def hockey_stick(p):
    p.shadow(128, 220, h=8, opacity=.12)
    shaft = "#2f3a52"
    d = poly([(70, 16), (84, 14), (174, 204), (164, 210)])
    blade = smooth([(160, 200, 0), (176, 200), (214, 214), (240, 216), (244, 228, 0), (236, 232), (196, 230), (168, 222), (158, 212)], t=.7)
    p.path(blade, shade(shaft, .1))
    with p.clip(blade):
        p.stroke(" ".join(seg(184 + k * 7, 200, 180 + k * 7, 236) for k in range(9)), "#f2f2f2", 6)
        p.stroke(" ".join(seg(184 + k * 7, 200, 180 + k * 7, 236) for k in range(9)), "#c9ced4", 1, .6)
    p.path(blade, "none", line=outline(shaft))
    p.path(d, shaft)
    p.sheen(d, 0, 0, opacity=0)
    p.stroke(seg(74, 22, 166, 204), shade(shaft, .4), 2, .8)
    g = poly([(70, 16), (84, 14), (98, 44), (84, 46)])
    p.path(g, "#2b2b30")
    hatch(p, g, [(60, 20 + k * 6, 110, 10 + k * 6) for k in range(6)], "#4a4a52", 1.6)
    # the puck
    p.path(smooth([(52, 214, 0), (52, 224, 0), (60, 230), (84, 232), (108, 230), (116, 224, 0), (116, 214, 0)], t=.7), "#2b2b30")
    p.oval(84, 214, 32, 9, "#3c3c44", line=outline("#2b2b30"))


@A(SP + "golf-club", "Golf club", note="iron leaning to a ball on a tee")
def golf_club(p):
    p.shadow(150, 150, h=6, opacity=.12)
    steel = "#c3cad1"
    rod(p, (68, 20), (166, 206), 5, steel, light=False)
    p.stroke(seg(70, 24, 164, 202), WHITE, 1.4, .6)
    g = capsule_d((64, 12), (90, 62), 13, 11)
    p.path(g, "#2b2b30")
    hatch(p, g, [(50, 20 + k * 5, 100, 10 + k * 5) for k in range(10)], "#4a4a52", 1.4)
    head = smooth([(160, 196, 0), (176, 200), (198, 210), (214, 218), (216, 230, 0), (164, 230, 0), (156, 214)], t=.6)
    p.path(head, steel)
    with p.clip(head):
        p.path(rect_d(150, 222, 80, 12), shade(steel, -.2), line=False)
        p.stroke(" ".join(seg(166, 214 + k * 3.2, 208, 220 + k * 3.2) for k in range(3)), shade(steel, -.35), 1.2)
    p.path(head, "none", line=outline(steel))
    # tee and ball
    p.path(poly([(226, 210), (236, 210), (232, 232), (230, 232)]), "#e7cfa0")
    p.oval(231, 210, 7, 2, "#e7cfa0", width=1.6)
    p.circle(231, 196, 13, WHITE, line=outline("#b9bec6"))
    dots(p, [(226 + i * 4, 192 + j * 4) for i in range(3) for j in range(3)], "#c9ced4", 2)


def glove_d(cx, cy, s=1.0, flip=1):
    P = lambda x, y, *k: (cx + flip * x * s, cy + y * s, *k)
    return smooth([P(-46, 40), P(-54, 0), P(-44, -40), P(-10, -62), P(34, -58), P(58, -30), P(60, 4), P(46, 34), P(30, 46), P(-20, 50)], t=.9)


@A(SP + "boxing-gloves", "Boxing gloves", word="boxing", note="a pair of red gloves: one standing on its cuff, one lying with its opening toward the viewer")
def boxing_gloves(p):
    p.shadow(132, 230, h=10)
    red = "#cf2a2e"
    boxing_glove(p, 168, GROUND - 84, 6, shade(red, -.12), s=.8)
    boxing_glove(p, 128, GROUND - 46, 96, red, lying=True, s=.8)


@A(SP + "dumbbell", "Dumbbell", word="dumbbell", note="hex dumbbell lying, side view: rubber hex heads, knurled chrome grip")
def dumbbell(p):
    p.shadow(128, 220, h=10)
    rub = "#34373c"
    h = rect_d(84, 140, 88, 18, 3)
    p.path(h, "#c3cad1")
    hatch(p, h, [(84 + k * 4, 140, 92 + k * 4, 158) for k in range(-2, 22)] + [(92 + k * 4, 140, 84 + k * 4, 158) for k in range(-2, 22)], "#8d969f", 1, .7)
    p.sheen(h, 0, 0, opacity=0)
    p.stroke(seg(88, 144, 168, 144), WHITE, 2, .6)
    for x0, k in ((26, 1), (172, -1)):
        x, w = x0, 58
        # a hexagonal prism lying on a flat: three faces of its side, the end hexagon toward the outside
        hy, H = 108, 96
        p.path(rect_d(x, hy, w, H, 3), rub)
        p.rect(x, hy, w, H * .25, shade(rub, .25), line=False)
        p.rect(x, hy + H * .75, w, H * .25, shade(rub, -.2), line=False)
        p.stroke(seg(x, hy + H * .25, x + w, hy + H * .25) + seg(x, hy + H * .75, x + w, hy + H * .75), "#1e1e22", 1.6)
        p.path(rect_d(x, hy, w, H, 3), "none", line=outline(rub))
        p.path(rect_d(x + (w - 10 if k > 0 else 0), hy + 6, 10, H - 12, 2), "#c3cad1", width=2)
        ex = x if k > 0 else x + w
        p.path(poly([(ex, hy), (ex - k * 14, hy + H * .25), (ex - k * 14, hy + H * .75), (ex, hy + H)]), shade(rub, .12))
        p.stroke(seg(x + 8, hy + 6, x + w - 8, hy + 6), shade(rub, .5), 2, .5)


@A(SP + "barbell", "Barbell", word="barbell", note="long bar with bumper plates and collars, 3/4 view")
def barbell(p):
    p.shadow(128, 250, h=10)
    rod(p, (6, 150), (250, 150), 8, "#c3cad1")
    for cx, side in ((54, -1), (202, 1)):
        for i, (ry, c) in enumerate(((70, "#2f6fc0"), (70, "#c8302c"), (52, "#f2c12e"))):
            x = cx + side * i * 14
            p.oval(x + side * 6, 150, 13, ry, shade(c, -.3))
            p.oval(x, 150, 13, ry, c)
            p.oval(x, 150, 7, ry * .45, shade(c, -.2), width=2)
            p.oval(x, 150, 3, 5, "#c3cad1", width=1.4)
        col_x = cx - side * 16
        p.path(rect_d(col_x - 6, 140, 12, 20, 3), "#8d969f")
    hatch(p, rect_d(96, 146, 64, 8), [(96 + k * 3, 146, 100 + k * 3, 154) for k in range(22)], "#8d969f", .9, .8)


@A(SP + "exercise-mat", "Exercise mat", word="exercise mat", note="foam mat, rolled up, partly unrolled, side view")
def exercise_mat(p):
    p.shadow(128, 240, h=8)
    c = "#7c5fc4"
    # the unrolled tongue lying flat
    p.poly([(96, 214), (246, 214), (246, 224), (96, 224)], shade(c, -.25))
    p.poly([(96, 214), (246, 214), (232, 196), (100, 196)], c)
    # the roll, its spiral end to the viewer
    cx, cy, R = 72, 166, 58
    p.path(rect_d(cx, cy - R, 40, 2 * R), shade(c, -.1), line=outline(c))
    p.circle(cx, cy, R, shade(c, .15))
    sp = []
    for i in range(80):
        t = i / 79
        a = t * 4.4 * 2 * math.pi
        r = R * (1 - t * .9)
        sp.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    p.stroke(smooth(sp, closed=False), outline(c), 2.2)
    p.circle(cx, cy, R * .1, shade(c, -.4), line=False)
    # a strap
    p.path(rect_d(cx + 14, cy - R - 2, 10, 2 * R + 4, 2), "#2b2b30", width=2)


@A(SP + "skis", "Skis", word="ski", note="a pair of skis standing, two poles")
def skis(p):
    p.shadow(128, 160, h=8)
    for x, c in ((96, "#d23f31"), (128, "#d23f31")):
        d = smooth([(x - 9, 230, 0), (x - 10, 60), (x - 8, 30), (x, 14), (x + 8, 30), (x + 10, 60), (x + 9, 230, 0)], t=.8)
        p.path(d, c)
        with p.clip(d):
            p.path(rect_d(x + 2, 0, 12, 240), shade(c, -.15), line=False)
            p.path(rect_d(x - 12, 76, 24, 16), WHITE, line=False)
            p.path(rect_d(x - 12, 92, 24, 6), "#2b2b30", line=False)
        p.path(d, "none", line=outline(c))
        p.path(rect_d(x - 11, 140, 22, 34, 4), "#3a3d44")
        p.path(rect_d(x - 8, 146, 16, 10, 3), "#c3cad1", width=2)
    for x0, x1 in ((166, 152), (188, 206)):
        rod(p, (x1, 30), (x0, 226), 5, "#8d969f", light=False)
        p.path(capsule_d((x1 + (x0 - x1) * .02, 24), (x1 + (x0 - x1) * .17, 64), 11, 10), "#2b2b30")
        p.stroke(smooth([(x1 - 6, 24), (x1 - 14, 40), (x1 - 4, 54)], closed=False), "#2b2b30", 2)
        bx = x0 + (x1 - x0) * .08
        p.oval(bx, 210, 14, 4.5, "#2b2b30")


@A(SP + "snowboard", "Snowboard", note="board seen from above, two bindings")
def snowboard(p):
    p.shadow(128, 200, h=8, opacity=.12)
    c = "#2bb3a6"
    with rot(p, 128, 128, 52):
        d = smooth([(98, 22), (128, 12), (158, 22), (152, 128), (158, 234), (128, 244), (98, 234), (104, 128)], t=.9)
        p.path(d, c)
        with p.clip(d):
            p.path(rect_d(140, 0, 30, 256), shade(c, -.15), line=False)
            for y, k in ((48, "#f2c12e"), (64, "#e85d9a"), (192, "#e85d9a"), (208, "#f2c12e")):
                p.path(poly([(90, y), (170, y - 20), (170, y - 12), (90, y + 8)]), k, line=False)
        p.path(d, "none", line=outline(c))
        for y in (94, 162):
            p.path(rect_d(108, y - 18, 40, 36, 10), "#2b2b30")
            p.path(rect_d(112, y - 14, 32, 8, 3), "#4a4d55", line=False)
            p.path(smooth([(108, y + 18), (106, y + 26), (128, y + 30), (150, y + 26), (148, y + 18)], t=.8), "#2b2b30", width=2)
            p.path(rect_d(104, y - 6, 48, 9, 4), "#9aa3ad", width=1.8)
            p.path(rect_d(104, y + 7, 48, 7, 3), "#9aa3ad", width=1.8)


@A(SP + "sledge", "Sledge", word="sledge", note="wooden sledge with curled runners, side view facing right")
def sledge(p):
    p.shadow(128, 230, h=8)
    wood = "#c88f55"
    # far runner, struts, slatted seat, near runner
    run = lambda dx, dy: smooth([(18 + dx, 222 + dy), (190 + dx, 222 + dy), (222 + dx, 210 + dy), (234 + dx, 186 + dy), (222 + dx, 172 + dy), (210 + dx, 180 + dy),
                                 (216 + dx, 194 + dy), (206 + dx, 208 + dy), (188 + dx, 212 + dy), (18 + dx, 212 + dy)], t=.8)
    p.path(run(10, -8), shade(wood, -.3))
    p.path(rect_d(24, 160, 188, 14, 3), shade(wood, -.15))
    p.path(rect_d(20, 150, 194, 14, 3), wood)
    p.stroke(seg(26, 154, 208, 154), shade(wood, .35), 2, .8)
    for x in (40, 104, 168):
        p.path(poly([(x - 8, 172), (x + 8, 172), (x + 10, 216), (x - 10, 216)]), wood)
        p.stroke(seg(x - 6, 180, x + 6, 206), shade(wood, -.3), 1.2)
    p.path(run(0, 0), "#9aa3ad")
    p.path(smooth([(18, 216), (190, 216), (222, 204), (232, 186), (222, 176), (212, 182), (218, 194), (206, 204), (188, 208), (18, 208)], t=.8), wood, line=False)
    p.path(run(0, 0), "none", line=outline("#9aa3ad"))
    p.stroke(seg(22, 220, 188, 220), "#dfe3e8", 2)
    p.stroke(smooth([(226, 186), (240, 160), (232, 130), (218, 120)], closed=False), "#c6463a", 2.6)


@A(SP + "bobsleigh", "Bobsleigh", word="sledge", note="streamlined bob on runners, push bars, side view facing right")
def bobsleigh(p):
    p.shadow(128, 240, h=8)
    shell = "#c8302c"
    for x in (52, 196):
        p.path(rect_d(x - 6, 192, 12, 22, 2), "#4a4d53")
        p.path(rect_d(x - 30, 212, 60, 8, 4), "#c3cad1")
    b = smooth([(16, 150, 0), (30, 128), (90, 120), (150, 118), (200, 122), (236, 140), (248, 166), (240, 188), (200, 198), (60, 200), (20, 196), (12, 176)], t=.8)
    p.path(b, shell)
    with p.clip(b):
        p.path(smooth([(0, 176), (128, 182), (256, 172), (256, 210), (0, 210)]), shade(shell, -.2), line=False)
        p.path(smooth([(0, 162), (128, 166), (256, 158), (256, 168), (128, 176), (0, 172)], t=.6), WHITE, line=False)
        # the open cockpit
        p.path(smooth([(40, 128), (60, 120, 0), (172, 118, 0), (186, 124), (176, 134), (52, 136)], t=.6), "#26262c", line=False)
    p.path(b, "none", line=outline(shell))
    p.path(smooth([(180, 124), (214, 126), (238, 142), (220, 138), (190, 132)], t=.8), "#cfe4ec", width=2)
    # push bars at the back and side
    p.path(capsule_d((14, 140), (38, 140), 7, 7), "#c3cad1", width=2)
    p.path(capsule_d((14, 140), (8, 120), 7, 7), "#c3cad1", width=2)
    p.path(capsule_d((150, 128), (176, 104), 6, 6), "#c3cad1", width=2)
    p.path(capsule_d((170, 104), (184, 104), 6, 6), "#c3cad1", width=2)


@A(SP + "skateboard", "Skateboard", word="skateboard", note="side view from a little above: kicked nose and tail, plywood deck, trucks, wheels")
def skateboard(p):
    p.shadow(128, 196, h=8)
    wheel, truck = "#f2e2b8", "#b8bfc7"
    gy, r = GROUND, 16
    X = lambda x: 128 + (x - 128) * .86
    dy = 28
    T = lambda pts: [(X(x), y + dy, *k) for x, y, *k in pts]
    under = 167 + dy - 2
    wy = gy - r
    for x in (78, 178):
        p.circle(x + 6, wy - 4, r, shade(wheel, -.3))
    for x in (78, 178):
        # a low wide baseplate under the deck, the hanger and axle just below it
        p.path(poly([(x - 20, under), (x + 20, under), (x + 14, under + 6), (x - 14, under + 6)]), shade(truck, -.15), width=2)
        p.path(poly([(x - 8, under + 5), (x + 8, under + 5), (x + 16, wy - 3), (x - 16, wy - 3)]), truck, width=2)
        p.path(rect_d(x - 24, wy - 4, 48, 7, 3), shade(truck, -.25), width=2)
    top = T([(18, 132), (32, 148), (60, 156), (196, 156), (224, 148), (238, 132)])
    bot = T([(240, 141), (226, 158), (198, 167), (58, 167), (30, 158), (16, 141)])
    edge = smooth([(*top[0], 0)] + top[1:-1] + [(*top[-1], 0), (*bot[0], 0)] + bot[1:-1] + [(*bot[-1], 0)], t=.7)
    with shaded(p, edge, "#d9aa6a"):
        for k, c in ((3.5, "#b9824a"), (6.5, "#2f6fc0"), (9, "#b9824a")):
            p.stroke(smooth([(x, y + k) for x, y in top], closed=False), c, 1.6)
    tape = smooth(T([(16, 128, 0), (30, 141), (60, 149), (196, 149), (226, 141), (240, 128, 0), (238, 133, 0), (224, 148), (196, 156), (60, 156),
                     (32, 148), (18, 133, 0)]), t=.7)
    p.path(tape, "#2b2b30", width=2)
    speckle(p, tape, (16, 126 + dy, 240, 158 + dy), 18, .9, "#55555c", seed=2)
    for x in (78, 178):
        p.circle(x - 3, wy, r, wheel)
        p.circle(x - 3, wy, r * .45, shade(wheel, -.18), line=False)
        p.circle(x - 3, wy, 3, "#8d969f", width=1.4)


@A(SP + "bow-archery", "Archery bow and target", note="ringed target on an easel with arrows, a recurve bow")
def bow_archery(p):
    p.shadow(146, 180, h=8)
    cx, cy = 150, 106
    # easel legs
    for a, b in (((110, 170), (88, GROUND)), ((190, 170), (212, GROUND)), ((150, 150), (166, GROUND - 14))):
        rod(p, a, b, 8, "#a8743e")
    p.circle(cx, cy, 84, "#e6dcc0")
    for r, c in ((76, WHITE), (62, "#2b2b30"), (48, "#2f8fd0"), (34, "#d23f31"), (20, "#f2c12e")):
        p.circle(cx, cy, r, c, line=outline(c) if c != WHITE else "#9aa3ad", width=1.6)
    p.stroke("M%s,%sh0" % (f(cx), f(cy)), "#3a3a3a", 3)
    for (x, y), (dx, dy) in (((cx + 8, cy - 6), (40, -30)), ((cx - 22, cy + 14), (46, -16)), ((cx + 26, cy + 30), (44, -6))):
        ex, ey = x + dx, y + dy
        p.stroke(seg(x, y, ex, ey), "#5a3a22", 3.4)
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        for k in (-1, 1):
            p.path(poly([(ex - ux * 18, ey - uy * 18), (ex - ux * 2 + nx * 7 * k, ey - uy * 2 + ny * 7 * k), (ex + ux * 2 + nx * 7 * k, ey + uy * 2 + ny * 7 * k),
                         (ex, ey)]), "#d23f31" if k > 0 else "#f2f2f2", width=1.4)
    # the bow, standing at the left: a recurve limb pair, the riser, the string
    bow = "#2b2b30"
    p.stroke(seg(46, 34, 46, 222), "#7d828a", 1.6)
    top = smooth([(62, 128), (66, 96), (58, 58), (48, 36), (40, 30)], closed=False)
    bot = smooth([(62, 128), (66, 160), (58, 198), (48, 220), (40, 226)], closed=False)
    p.tube(top, bow, 6); p.tube(bot, bow, 6)
    p.path(capsule_d((64, 108), (64, 150), 12, 12), "#8a5532")


@A(SP + "discus", "Discus", note="throwing disc tilted toward the viewer: metal rim, centre plate")
def discus(p):
    cx, cy, rx, ry = 128, 166, 88, 50
    body = "#2f3a52"
    p.shadow(132, 190, y=cy + ry + 8, h=9)
    # the edge: the lower ellipse and the band joining it to the face, outlined as one
    edge = oval_d(cx, cy + 10, rx, ry) + " " + rect_d(cx - rx, cy, 2 * rx, 10)
    p.path(edge, "none", line=outline("#8d969f"), width=6)
    p.path(edge, "#8d969f", line=False)
    p.oval(cx, cy, rx, ry, "#c3cad1")
    p.oval(cx, cy, rx * .86, ry * .86, body, line=outline(body), width=2)
    with p.clip(oval_d(cx, cy, rx * .86, ry * .86)):
        p.oval(cx + 10, cy + 8, rx * .7, ry * .7, shade(body, -.2), line=False)
        glint(p, cx - rx * .4, cy - ry * .45, 22, 6, rot=-12, op=.35)
    p.oval(cx, cy, rx * .3, ry * .3, "#dfe3e8")
    p.oval(cx, cy, rx * .18, ry * .18, "#c3cad1", width=1.6)
    p.path(oval_d(cx - rx * .55, cy - ry * .5, rx * .2, ry * .07, -18), WHITE, line=False, opacity=.6)


@A(SP + "trophy", "Trophy", word="trophy", note="gold two-handled cup on a plinth, side view")
def trophy(p):
    p.shadow(128, 150, h=8)
    p.path(rect_d(66, 196, 124, 34, 3), "#2b2b30")
    p.path(rect_d(60, 192, 136, 8, 3), "#3a3a42")
    p.path(rect_d(100, 206, 56, 14, 2), GOLD, width=2)
    prof = [(36, 64), (56, 62), (88, 52), (110, 34), (124, 16), (132, 10), (150, 10), (162, 18), (176, 32), (186, 40), (192, 40)]
    for sx in (-1, 1):
        p.tube(smooth([(128 + sx * 58, 58), (128 + sx * 88, 56), (128 + sx * 92, 82), (128 + sx * 70, 106), (128 + sx * 40, 116)], closed=False), GOLD, 9)
    v = vessel(p, prof, GOLD, sheen=(-.7, -.4), light=.6, inside=shade(GOLD, -.35))
    p.path(star_d(128, 78, 16, 7), shade(GOLD, .4), line=outline(GOLD), width=1.8)


@A(SP + "medal", "Medal", word="medal", note="gold medal on a ribbon")
def medal(p):
    rib, rib2 = "#2f5fae", "#d23f31"
    # the ribbon: a V from the top
    for pts, c in (([(64, 10), (104, 10), (148, 150), (120, 160)], rib), ([(192, 10), (152, 10), (108, 150), (136, 160)], shade(rib, -.15))):
        d = poly(pts)
        p.path(d, c)
        with p.clip(d):
            xs = (pts[0][0] + pts[1][0]) / 2
            p.path(poly([(xs - 5, 0), (xs + 5, 0), ((pts[2][0] + pts[3][0]) / 2 + 5, 170), ((pts[2][0] + pts[3][0]) / 2 - 5, 170)]), rib2, line=False)
        p.path(d, "none", line=outline(c))
    p.path(rect_d(112, 146, 32, 16, 4), GOLD, width=2.2)
    from officelib import coin
    coin(p, 128, 194, 52, GOLD, thick=0, beads=True)
    d = star_d(128, 196, 30, 13)
    p.path(d, shade(GOLD, .35), line=shade(GOLD, -.3), width=2)
    for sx in (-1, 1):
        for i in range(4):
            a = math.radians(200 + i * 22) if sx < 0 else math.radians(-20 - i * 22)
            x, y = 128 + 40 * math.cos(a), 194 - 40 * math.sin(a) * -1
            p.oval(x, y, 5, 2.6, shade(GOLD, -.15), rot=math.degrees(a) + 90, line=False)


@A(SP + "stopwatch", "Stopwatch", note="round stopwatch: crown with button and ring, side button, plain dial")
def stopwatch(p):
    p.shadow(128, 150, h=8)
    case = "#c3cad1"
    p.oval(128, 30, 18, 14, "none", line=outline(case), width=8)
    p.oval(128, 30, 18, 14, "none", line=case, width=5)
    p.path(rect_d(118, 40, 20, 18, 3), case)
    p.path(rect_d(114, 34, 28, 10, 3), "#8d969f")
    with rot(p, 128, 142, 40):
        p.path(rect_d(120, 46, 16, 14, 3), "#8d969f")
    p.circle(128, 142, 86, case)
    p.sheen(oval_d(128, 142, 86, 86), 60, 78, opacity=.5)
    p.circle(128, 142, 72, WHITE, line=outline("#9aa3ad"))
    from electronicslib import dial_ticks
    dial_ticks(p, 128, 142, 64, 70, -90, 270, 60, col="#3a3a3a", w=1.2, every=5, r2=58)
    p.circle(128, 178, 16, "#f4f4f0", line=outline("#c3cad1"), width=1.6)
    p.stroke("M128,178 L136,168", "#3a3a3a", 1.8)
    p.stroke("M128,142 L128,82", "#d23f31", 2.6)
    p.stroke("M128,142 L128,154", "#d23f31", 2.6)
    p.circle(128, 142, 5, "#d23f31", width=1.4)


@A(SP + "goal", "Football goal", word="goal", note="posts, crossbar and net, 3/4 view")
def goal(p):
    p.shadow(128, 250, h=8, opacity=.1)
    net = "#9aa3ad"
    # front frame, back frame on the ground, the net between
    F = [(24, 230), (24, 80), (214, 80), (214, 230)]
    B = [(62, 206), (62, 120), (236, 120), (236, 206)]
    roof = [(24, 80), (214, 80), (236, 120), (62, 120)]
    back = [(62, 206), (62, 120), (236, 120), (236, 206)]
    side = [(214, 80), (236, 120), (236, 206), (214, 230)]
    for Q, nx, ny in ((back, 16, 8), (roof, 14, 4), (side, 3, 12)):
        lines = []
        for i in range(nx + 1):
            t = i / nx
            (x0, y0), (x1, y1) = (Q[0][0] + (Q[3][0] - Q[0][0]) * t, Q[0][1] + (Q[3][1] - Q[0][1]) * t), (Q[1][0] + (Q[2][0] - Q[1][0]) * t, Q[1][1] + (Q[2][1] - Q[1][1]) * t)
            lines.append(seg(x0, y0, x1, y1))
        for j in range(ny + 1):
            t = j / ny
            (x0, y0), (x1, y1) = (Q[0][0] + (Q[1][0] - Q[0][0]) * t, Q[0][1] + (Q[1][1] - Q[0][1]) * t), (Q[3][0] + (Q[2][0] - Q[3][0]) * t, Q[3][1] + (Q[2][1] - Q[3][1]) * t)
            lines.append(seg(x0, y0, x1, y1))
        p.stroke(" ".join(lines), net, 1.2, .9)
    for a, b in (((62, 206), (62, 120)), ((62, 120), (236, 120)), ((236, 120), (236, 206)), ((62, 206), (24, 230)), ((236, 206), (214, 230)),
                 ((62, 120), (24, 80)), ((236, 120), (214, 80))):
        p.stroke(seg(*a, *b), "#6b7078", 2.4)
    for a, b in (((24, 232), (24, 76)), ((24, 78), (214, 78)), ((214, 76), (214, 232))):
        rod(p, a, b, 10, WHITE, line=outline("#9aa3ad"))


@A(SP + "basketball-hoop", "Basketball hoop", word="basketball", note="backboard, orange rim and net on a pole")
def basketball_hoop(p):
    p.shadow(150, 120, h=8)
    rod(p, (196, 70), (196, GROUND), 14, "#3a3d44")
    p.path(rect_d(184, 224, 24, 8, 2), "#3a3d44")
    p.path(poly([(170, 86), (196, 70), (196, 90)]), "#3a3d44")
    p.rect(30, 22, 172, 112, WHITE, r=4, line=outline("#9aa3ad"))
    p.rect(36, 28, 160, 100, "#cfe4ec", r=2, line=False, opacity=.6)
    p.rect(86, 66, 60, 46, "none", line="#d23f31", width=4)
    p.path(rect_d(112, 112, 8, 12, 2), "#e0782c", width=2)
    # net: a tapering diamond mesh
    top, bot = (116, 124, 34), (116, 186, 22)
    left = [(top[0] - top[2] + (top[2] - bot[2]) * t, top[1] + (bot[1] - top[1]) * t) for t in (0, 1)]
    nl = []
    n = 8
    for i in range(n + 1):
        a = top[0] - top[2] + 2 * top[2] * i / n
        b = bot[0] - bot[2] + 2 * bot[2] * i / n
        nl.append(smooth([(a, top[1]), ((a + b) / 2 + 4, (top[1] + bot[1]) / 2), (b - 4, bot[1])], closed=False))
        nl.append(smooth([(a, top[1]), ((a + b) / 2 - 4, (top[1] + bot[1]) / 2), (b + 4, bot[1])], closed=False))
    p.stroke(" ".join(nl), "#f6f6f2", 2.4)
    p.stroke(" ".join(nl), "#9aa3ad", .8, .8)
    p.oval(116, 124, 36, 8, "none", line=outline("#e0782c"), width=8)
    p.oval(116, 124, 36, 8, "none", line="#e0782c", width=5)
    p.path(rect_d(150, 120, 16, 10, 2), "#e0782c", width=2)


@A(SP + "fencing-foil", "Fencing foil", note="foil with bell guard, a mesh mask with its bib")
def fencing_foil(p):
    p.shadow(128, 220, h=8, opacity=.12)
    cx, cy = 92, 104
    # the mask: white trim, black mesh, the white bib below the chin
    p.path(smooth([(cx - 46, cy + 50), (cx + 46, cy + 50), (cx + 40, cy + 88), (cx, cy + 100), (cx - 40, cy + 88)], t=.7), WHITE, line=outline("#b9bec6"))
    p.stroke(smooth([(cx - 36, cy + 70), (cx, cy + 82), (cx + 36, cy + 70)], closed=False), "#d4d8dc", 1.6)
    trim = oval_d(cx, cy, 58, 70)
    p.path(trim, WHITE, line=outline("#b9bec6"))
    m = oval_d(cx, cy, 48, 60)
    p.path(m, "#3a3d44")
    with p.clip(m):
        p.stroke(" ".join(seg(cx - 60 + k * 6, cy - 70, cx - 60 + k * 6, cy + 70) for k in range(21)), "#80858d", 1.1)
        p.stroke(" ".join(seg(cx - 60, cy - 66 + k * 6, cx + 60, cy - 66 + k * 6) for k in range(23)), "#80858d", 1.1)
        p.path(oval_d(cx + 24, cy + 12, 40, 60), "#000", line=False, opacity=.22)
        glint(p, cx - 24, cy - 30, 10, 18, rot=10, op=.25)
    p.path(m, "none", line="#26262c", width=3)
    # the foil lying across: tip top right, bell guard and grip bottom right
    tip, gd = (244, 20), (176, 176)
    p.stroke(seg(*tip, *gd), outline("#c3cad1"), 5)
    p.stroke(seg(*tip, *gd), "#dfe3e8", 3)
    p.circle(*tip, 3.4, "#2b2b30", line=False)
    with rot(p, gd[0], gd[1], 23):
        x, y = gd
        p.path(smooth([(x - 26, y + 4, 0), (x - 20, y - 8), (x, y - 13), (x + 20, y - 8), (x + 26, y + 4, 0)], t=.8), "#dfe3e8")
        p.sheen(smooth([(x - 26, y + 4, 0), (x - 20, y - 8), (x, y - 13), (x + 20, y - 8), (x + 26, y + 4, 0)], t=.8), x - 16, x - 8, opacity=.6)
        p.path(rect_d(x - 4, y + 4, 8, 6, 1), "#8d969f", width=1.4)
        g = rect_d(x - 7, y + 10, 14, 44, 5)
        p.path(g, "#2b2b30")
        hatch(p, g, [(x - 8, y + 12 + k * 5, x + 8, y + 16 + k * 5) for k in range(9)], "#4a4a52", 1.4)
        p.circle(x, y + 60, 8, "#c3cad1")


def carabiner(p, cx, cy, s, ang, col):
    with rot(p, cx, cy, ang):
        outer = smooth([(cx - 18 * s, cy - 30 * s), (cx + 4 * s, cy - 40 * s), (cx + 18 * s, cy - 26 * s), (cx + 20 * s, cy + 24 * s), (cx + 4 * s, cy + 40 * s),
                        (cx - 18 * s, cy + 30 * s)], t=.9)
        inner = smooth([(cx - 11 * s, cy - 24 * s), (cx + 4 * s, cy - 31 * s), (cx + 11 * s, cy - 22 * s), (cx + 12 * s, cy + 20 * s), (cx + 4 * s, cy + 31 * s),
                        (cx - 11 * s, cy + 24 * s)], t=.9)
        eo(p, outer + " " + inner, col)
        p.path(rect_d(cx - 18 * s, cy - 22 * s, 7 * s, 44 * s, 3), shade(col, -.25), width=1.8)
        p.path(rect_d(cx - 19 * s, cy + 8 * s, 9 * s, 12 * s, 2), "#c3cad1", width=1.6)


@A(SP + "climbing-gear", "Climbing harness and carabiner", word="climbing", note="harness lying on the ground: padded waist belt, leg loops, belay loop and carabiner; a rope coil")
def climbing_gear(p):
    p.shadow(128, 240, h=10)
    rope, web, pad = "#2bb3a6", "#d23f31", "#3a3d44"
    for i in range(5):
        p.oval(188, 166 + i * 3, 58 - i * 2, 62 - i * 2, "none", line=outline(rope), width=7.5)
        p.oval(188, 166 + i * 3, 58 - i * 2, 62 - i * 2, "none", line=rope, width=5)
    dashed(p, oval_d(188, 174, 52, 56), "#f2f2f2", 1.4, "3 6")
    p.tube(smooth([(146, 214), (160, 230), (196, 232), (236, 228)], closed=False), rope, 5)
    dy = 34
    p.tube(arc_d(96, 70 + dy, 72, 20, 190, 350), shade(web, -.25), 6)
    band = smooth([(24, 72 + dy), (30, 92 + dy), (60, 108 + dy), (96, 112 + dy), (132, 108 + dy), (162, 92 + dy), (168, 72 + dy), (154, 84 + dy),
                   (128, 94 + dy), (96, 98 + dy), (64, 94 + dy), (38, 84 + dy)], t=.8)
    p.path(band, pad)
    p.stroke(smooth([(30, 82 + dy), (62, 100 + dy), (96, 105 + dy), (130, 100 + dy), (162, 82 + dy)], closed=False), web, 4)
    p.path(rect_d(86, 98 + dy, 20, 16, 3), "#c3cad1", width=2)
    p.path(rect_d(91, 102 + dy, 10, 8, 1), shade("#c3cad1", -.3), line=False)
    for x in (62, 130):
        y = 206
        p.tube(arc_d(x, y, 32, 10, 190, 350), shade(web, -.25), 5)
        loop = smooth([(x - 34, y), (x - 28, y + 12), (x, y + 20), (x + 28, y + 12), (x + 34, y), (x + 26, y + 6), (x, y + 12), (x - 26, y + 6)], t=.8)
        p.path(loop, pad)
        p.stroke(smooth([(x - 30, y + 4), (x, y + 16), (x + 30, y + 4)], closed=False), web, 3)
        p.tube(smooth([(x + (12 if x < 96 else -12), 112 + dy), (x + (8 if x < 96 else -8), 170), (x, y - 8)], closed=False), web, 5)
    p.tube(smooth([(90, 112 + dy), (86, 160), (96, 174), (106, 160), (102, 112 + dy)], closed=False), "#f2a12e", 6)
    carabiner(p, 96, 192, .78, 0, "#7c5fc4")


@A(SP + "tent", "Tent", "architecture/dwellings/wedge-tent", "tent", note="ridge tent, 3/4 view: door flap, front and rear poles, guy ropes, pegs")
def tent(p):
    p.shadow(132, 244, y=216, h=14)
    fly, inner = "#f28a2e", "#f6d36a"
    rope = "#8a7a62"
    with p.group("translate(0 14)"):
        a, b, c = (26, 214), (110, 214), (68, 92)
        dx, dy = 118, 26
        rc = (c[0] + dx, c[1] - dy)
        # the rear pole: its spike above the far end of the ridge, a guy rope back to a peg
        p.path(rect_d(rc[0] - 3, rc[1] - 12, 6, 20, 2), "#8d969f", width=1.6)
        roof = poly([c, rc, (b[0] + dx, b[1] - dy), b])
        p.stroke(seg(rc[0], rc[1] - 10, 248, 170) + seg(b[0] + dx * .5, b[1] - dy * .5 - 60, 240, 214) + seg(c[0], c[1] - 8, 10, 206), rope, 1.4)
        p.path(roof, shade(fly, -.12))
        with p.clip(roof):
            for t in (.33, .66):
                p.stroke(seg(c[0] + dx * t, c[1] - dy * t, b[0] + dx * t, b[1] - dy * t), shade(fly, -.3), 1.6)
        # the back gable's edge showing past the roof at the far right
        p.path(poly([(b[0] + dx, b[1] - dy), rc, (b[0] + dx + 8, b[1] - dy - 6)]), shade(fly, -.3))
        front = poly([a, b, c])
        p.path(front, fly)
        with p.clip(front):
            p.path(poly([(46, 214), (68, 120), (90, 214)]), "#4a3a2e", line=False)
            p.path(poly([(68, 120), (90, 214), (106, 214), (98, 172)]), inner, line=outline(inner), width=2)
            p.stroke(seg(68, 120, 68, 214), shade(fly, -.35), 1.6)
        p.path(front, "none", line=outline(fly))
        p.path(rect_d(65, 80, 6, 136, 2), "#8d969f", width=1.6)
        p.stroke(seg(b[0], b[1], b[0] + dx, b[1] - dy), outline(fly), 3)
        # pegs: their tips in the ground where the ropes end
        for x, y in ((10, 206), (248, 170), (240, 214)):
            p.path(rect_d(x - 3, y - 5, 6, 6, 1), "#8d969f", width=1.2)
            p.stroke(seg(x - 5, y + 1, x + 5, y + 1), "#8a7a62", 1.2, .6)


@A(AA + "boomerang", "Boomerang", note="bent wooden throwing stick, flat")
def boomerang(p):
    p.shadow(128, 200, h=8, opacity=.12)
    wood = "#b8743a"
    d = smooth([(26, 196), (20, 180), (60, 150), (110, 106), (128, 72), (144, 60), (162, 70), (190, 110), (232, 162), (238, 182), (222, 188), (180, 150),
                (148, 114), (132, 110), (112, 132), (62, 184), (40, 200)], t=.8)
    p.path(d, wood)
    with p.clip(d):
        p.path(smooth([(20, 200), (130, 116), (240, 190), (240, 220), (20, 220)]), shade(wood, -.2), line=False)
        for k in (-6, 0, 6):
            p.stroke(smooth([(30, 186 + k), (90, 140 + k), (136, 82 + k), (190, 124 + k), (230, 172 + k)], closed=False), shade(wood, -.3), 1.2, .55)
        p.stroke(smooth([(34, 178), (96, 128), (138, 70), (190, 104)], closed=False), shade(wood, .35), 3, .7)
    p.path(d, "none", line=outline(wood))


def glove_pts(s=1.0):
    """a boxing glove's one outline, fist round (0, 0), the thumb along its left (-x) side, the cuff down +y"""
    return [(0, -52), (34, -46), (54, -20), (56, 18), (44, 44), (32, 58), (31, 92), (28, 104, 0), (-28, 104, 0), (-31, 92), (-32, 58),
            (-46, 40), (-58, 4), (-52, -30), (-28, -50)]


def boxing_glove(p, cx, cy, ang, col, lying=False, s=1.0):
    with p.group("translate(%s %s) rotate(%s) scale(%s) translate(%s %s)" % (f(cx), f(cy), f(ang), f(s), f(-cx), f(-cy))):
        P = lambda x, y, *k: (cx + x, cy + y, *k)
        d = smooth([P(*q) for q in glove_pts()], t=.85)
        with shaded(p, d, col):
            p.path(smooth([P(-70, 20), P(0, 38), P(70, 10), P(70, 120), P(-70, 120)]), shade(col, -.18), line=False)
            p.path(rect_d(cx - 40, cy + 84, 80, 30), WHITE, line=False)
            p.stroke(seg(*P(-40, 84), *P(40, 84)), outline(col), 2)
            p.stroke(seg(*P(-40, 60), *P(40, 60)), shade(col, -.35), 1.6, .8)
            glint(p, *P(14, -32), 18, 7, rot=-15, op=.45)
        th = smooth([P(-36, 42), P(-58, 6), P(-52, -22), P(-34, -20), P(-24, 8), P(-24, 38)], t=.9)
        p.path(th, shade(col, .08))
        p.stroke(smooth([P(-34, -16), P(-28, 8), P(-28, 36)], closed=False), shade(col, -.35), 1.8)
        if lying:
            p.oval(*P(0, 104), 28, 9, "#f2f2f2", line=outline("#b9bec6"), width=2)
            p.oval(*P(0, 105), 21, 5.5, "#2b2224", line=False)
