"""mm_household_0.py -- household things (objects/household/...): cleaning, laundry, bathroom, keys and locks, door
furniture, sewing, smoking things, bedding. Tall things stand upright on the ground; small hand things lie at a slant
(a group rotation); boxes and folded cloth sit in a gentle 3/4 view (householdlib.soft_box / Pic.box)."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import (lathe_d, band_d, ring, vessel, rim_ellipse, lid, handle_d, flat_ellipse, capsule_d, flame, r_at, _ell)
from householdlib import (feather_d, dots_d, zigzag_d, plume_d, rod, eo, dashed, seg, hatch, weave, speckle, soft_box, quad_pt, quad_cell, fringe, bubble, smoke,
                          key_l, WOOD, WOOD_D, WOOD_L, STRAW, STEEL, CHROME, IRON, BRASS, WHITE, CORD, WICKER)

H = "objects/household/"
STEEL_D2 = "#8d969f"


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(H + id_, title, **meta)


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


# ---- cleaning ---------------------------------------------------------------------------------------------------------
@A("broom", "Broom", "items/tools/broom", "broom")
def broom(p):
    p.shadow(128, 150)
    rod(p, (128, 14), (128, 132), 13, WOOD)
    p.circle(128, 22, 3, WOOD_D, line=False)
    pts = [(110, 116, 0), (146, 116, 0), (152, 140), (176, 186), (190, 224, 0)]
    xs = [190 - i * 120 / 16 for i in range(17)]
    for i, x in enumerate(xs):
        pts.append((x, GROUND - (0 if i % 2 else 6), 0))
    pts += [(66, 224, 0), (80, 186), (104, 140)]
    head = smooth(pts, t=.7)
    p.path(head, STRAW)
    with p.clip(head):
        p.path(smooth([(150, 110), (200, 200), (200, 240), (160, 240), (140, 150)]), shade(STRAW, -.15), line=False)
        segs = []
        for i in range(-8, 9):
            segs.append((128 + i * 2.4, 116, 128 + i * 8.2, 236))
        p.stroke(" ".join(seg(*s) for s in segs), shade(STRAW, -.32), 1.4, .8)
        for y in (138, 152):
            p.rect(40, y, 180, 7, CORD, line=outline(CORD), width=2)
    p.path(head, "none", line=outline(STRAW))


@A("dustpan-brush", "Dustpan and brush")
def dustpan_brush(p):
    p.shadow(122, 210, h=10)
    pan = "#3d7ec2"
    hood = smooth([(40, 172, 0), (46, 118), (82, 98), (150, 96), (190, 112), (204, 166, 0)], t=.8)
    p.path(hood, shade(pan, -.12))
    p.path(smooth([(58, 160), (64, 122), (92, 108), (146, 106), (176, 118), (186, 160)], closed=False), "none", line=shade(pan, -.3), width=2)
    rod(p, (126, 104), (150, 30), 18, pan, w1=16)
    p.circle(147, 40, 4, shade(pan, -.45), line=False)
    floor = poly([(14, 226), (226, 226), (204, 160), (40, 160)])
    p.path(floor, shade(pan, .25))
    p.path(rect_d(10, 222, 220, 8, 3), shade(pan, .1))
    # the brush lies across the pan
    with rot(p, 136, 186, -14):
        wood = "#c48a4e"
        p.path(rect_d(34, 182, 104, 22, 3), "#4a4a4f")
        hatch(p, rect_d(34, 182, 104, 22, 3), [(38 + i * 4, 182, 38 + i * 4, 204) for i in range(26)], "#2b2b2f", 1.2, .8)
        p.path(rect_d(30, 166, 112, 18, 8), wood)
        rod(p, (138, 175), (232, 175), 16, wood, w1=14)
        p.circle(222, 175, 3.5, shade(wood, -.5), line=False)
        p.stroke(seg(40, 170, 132, 170), shade(wood, .4), 2.5, .8)


@A("mop", "Mop", word="mop")
def mop(p):
    p.shadow(128, 200, h=12)
    rod(p, (154, 12), (128, 150), 12, "#3f8fcf")
    cream = "#efe6cf"
    R = random.Random(5)
    ends = [(48 + i * 11, GROUND - R.uniform(0, 8)) for i in range(15)]
    for pass_, k in ((0, -.12), (1, 0)):
        for i, (ex, ey) in enumerate(ends):
            if i % 2 != pass_: continue
            mx = 128 + (ex - 128) * .45
            d = smooth([(126 + (i - 7) * 1.5, 154), (mx, 186 + R.uniform(-6, 6)), (ex - (ex - 128) * .06, ey - 16), (ex, ey)], closed=False)
            p.tube(d, shade(cream, k), 10)
    p.path(rect_d(110, 140, 36, 20, 4), STEEL)
    p.stroke(seg(114, 146, 142, 146), WHITE, 2, .7)


@A("feather-duster", "Feather duster", word="duster")
def feather_duster(p):
    p.shadow(120, 170, y=238, h=8)
    rod(p, (34, 232), (96, 170), 12, "#a0602f")
    for t in (.3, .55):
        x, y = 34 + 62 * t, 232 - 62 * t
        p.stroke(seg(x - 6, y - 6, x + 6, y + 6), shade("#a0602f", -.4), 2)
    p.path(capsule_d((28, 238), (40, 226), 15, 15), "#c9a14a")
    base = (106, 160)
    cols = ["#7c6c60", "#94826f", "#a8957f", "#bba892"]
    R = random.Random(3)
    fe = [(-100, 118, 0), (-12, 116, 0), (-86, 140, 1), (-28, 138, 1), (-70, 150, 2), (-44, 150, 2), (-57, 160, 3),
          (-80, 128, 3), (-34, 128, 3), (-60, 112, 2)]
    for i, (ang, L, k) in enumerate(fe):
        d, sh = feather_d(base, ang, L, 40 - k * 2, bend=R.uniform(-.07, .07), n=8, seed=i)
        cl = cols[k]
        p.path(d, cl, line=shade(cl, -.45), width=1.8)
        p.stroke(sh, shade(cl, .35), 2.2, .9)
    p.path(capsule_d((96, 172), (112, 156), 20, 18), "#c9a14a")
    p.stroke(seg(99, 165, 107, 157), shade("#c9a14a", .45), 2.5, .8)


@A("duster-cloth", "Duster cloth", word="rag")
def duster_cloth(p):
    p.shadow(130, 216, h=12)
    y = "#f2cb35"
    Q = [(24, 192), (196, 214), (234, 138), (72, 116)]
    soft = lambda P: [P[0], ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2 + 3), P[1], ((P[1][0] + P[2][0]) / 2 + 3, (P[1][1] + P[2][1]) / 2),
                      P[2], ((P[2][0] + P[3][0]) / 2, (P[2][1] + P[3][1]) / 2 - 2), P[3], ((P[3][0] + P[0][0]) / 2 - 3, (P[3][1] + P[0][1]) / 2)]
    for k, dy in ((-.3, 16), (-.16, 8)):
        p.shape(soft([(a, b + dy) for a, b in Q]), shade(y, k), t=.5)
    top = p.shape(soft(Q), y, t=.5)
    with p.clip(top):
        p.path(poly([(120, 230), (240, 130), (250, 230)]), shade(y, -.07), line=False)
        p.stroke(smooth([(60, 160), (110, 170), (150, 158), (200, 150)], closed=False), shade(y, -.22), 2.2, .7)
        p.stroke(smooth([(120, 128), (128, 150), (124, 190)], closed=False), shade(y, -.22), 2, .6)
    inner = [quad_pt(Q, .04, .07), quad_pt(Q, .96, .07), quad_pt(Q, .96, .93), quad_pt(Q, .04, .93)]
    p.stroke(zigzag_d(inner, 6, 2.6), CORD, 1.8)


@A("sponge", "Sponge", word="sponge")
def sponge(p):
    p.shadow(132, 200, h=12)
    yel, grn = "#f5c642", "#3f9a55"
    x, w, dx, dy = 44, 140, 44, 36
    fd, td, sd = p.box(x, 136, w, 74, dx, dy, yel, side=shade(yel, -.18))
    for d, c in ((fd, yel), (sd, shade(yel, -.18))):
        speckle(p, d, (x, 100, x + w + dx, 214), 24, 2, shade(c, -.28), seed=len(d))
    p.box(x, 118, w, 18, dx, dy, grn, top=shade(grn, .15))
    speckle(p, poly([(x, 118), (x + dx, 118 - dy), (x + w + dx, 118 - dy), (x + w, 118)]), (x, 80, x + w + dx, 120), 50, 1.4,
            shade(grn, -.3), seed=9)
    for bx, by, r in ((206, 64, 10), (190, 46, 6), (222, 44, 5)):
        bubble(p, bx, by, r)


# ---- laundry ----------------------------------------------------------------------------------------------------------
@A("washboard", "Washboard")
def washboard(p):
    p.shadow(128, 170)
    wood = WOOD
    metal = "#b9c0c6"
    pan = rect_d(70, 78, 116, 124)
    p.path(pan, metal)
    with p.clip(pan):
        for y in range(82, 202, 9):
            p.rect(60, y, 140, 4, shade(metal, .4), line=False)
            p.stroke(seg(60, y + 6, 200, y + 6), shade(metal, -.3), 2)
        p.rect(162, 70, 24, 140, shade(metal, -.12), line=False, opacity=.6)
    for x in (54, 186):
        p.rect(x, 22, 18, GROUND - 22, wood, r=(4, 4, 2, 2))
        p.stroke(seg(x + 5, 30, x + 5, 222), shade(wood, .35), 2.5, .8)
    p.rect(60, 18, 136, 60, wood, r=(10, 10, 0, 0))
    p.rect(74, 30, 108, 30, shade(wood, -.12), r=4)
    p.stroke(seg(80, 36, 176, 36), shade(wood, -.3), 1.4, .6)
    p.rect(60, 200, 136, 14, wood)
    for x, y in ((63, 70), (193, 70), (63, 206), (193, 206)):
        p.circle(x, y, 2.5, WOOD_D, line=False)


@A("washtub", "Washtub", "items/furniture/washtub", "tub")
def washtub(p):
    p.shadow(128, 220, h=14)
    for x in (24, 210):
        d = rect_d(x, 66, 22, 70, 6)
        p.path(d, shade(WOOD, -.12))
        p.oval(x + 11, 82, 5, 7, shade(WOOD, -.55), line=False)
    prof = [(112, 96), (150, 92), (GROUND - 6, 80)]
    v = vessel(p, prof, WOOD, contents="#8fb9cf", depth=.35)
    with p.clip(v["d"]):
        p.stroke(" ".join(seg(128 + k * 96, 110, 128 + k * 80, 240) for k in [i / 7 - 1 for i in range(1, 14)]), shade(WOOD, -.35), 1.6, .7)
    for y0 in (128, 196):
        ring(p, prof, y0, y0 + 9, IRON, v["d"])
    rim_ellipse(p, 128, 112, 96, 29, WOOD, contents="#8fb9cf", depth=.35)
    for bx, by, r in ((96, 116, 9), (112, 110, 6), (150, 118, 8), (166, 112, 5), (134, 120, 5)):
        p.circle(bx, by, r, "#f2f7fa", line="#9bb9c9", width=1.5)


@A("laundry-basket", "Laundry basket", "items/modern/household/laundry-basket", "basket")
def laundry_basket(p):
    p.shadow(128, 220, h=14)
    prof = [(118, 102), (GROUND - 6, 84)]
    body = lathe_d(prof)
    p.path(body, WICKER)
    weave(p, body, 20, 112, 236, 240, WICKER, 18, 10)
    with p.clip(body):
        p.path(band_d(prof, 128, .4, 1.3), "#000", line=False, opacity=.05)
        p.path(band_d(prof, 128, .62, 1.3), "#000", line=False, opacity=.05)
        p.path(band_d(prof, 128, .82, 1.3), "#000", line=False, opacity=.05)
    for x in (52, 204):
        p.oval(x, 146, 14, 7, shade(WICKER, -.6))
    p.path(body, "none", line=outline(WICKER))
    p.tube(oval_d(128, 118, 102, 31), WICKER, 9)
    p.oval(128, 118, 96, 26, shade(WICKER, -.55), line=False)
    top = "M0,0 L256,0 L256,118 L230,118 A102,31 0 0 1 26,118 L0,118 Z"
    with p.clip(top):
        p.shape([(36, 124), (52, 92), (92, 80), (112, 92), (140, 66), (180, 74), (210, 98), (222, 126)], "#e9edf2")
        p.shape([(116, 104), (136, 74), (176, 78), (198, 106), (172, 124), (130, 124)], "#d9534f")
        p.shape([(52, 116), (66, 92), (98, 88), (120, 108), (100, 128), (60, 128)], "#4a7cc0")
        p.stroke(smooth([(76, 100), (92, 108), (106, 104)], closed=False), shade("#4a7cc0", -.3), 2)
        p.stroke(smooth([(150, 84), (166, 96)], closed=False), shade("#d9534f", -.3), 2)
    p.tube(arc_d(128, 118, 102, 31, 0, 180), WICKER, 9)
    p.stroke(arc_d(128, 118, 102, 31, 20, 160), shade(WICKER, .35), 2.5, .8)


@A("clothes-peg", "Clothes peg", word="peg")
def clothes_peg(p):
    p.shadow(128, 190, y=200, h=8)
    wood = "#dcb07a"
    up_pts = [(18, 118, 0), (26, 106), (110, 96), (236, 80, 0), (242, 92, 0), (236, 104, 0), (112, 120), (86, 123, 0), (80, 113),
              (70, 110), (60, 114), (56, 124, 0), (24, 126, 0)]
    lo_pts = [(x, 252 - y, *r) for x, y, *r in up_pts]
    with rot(p, 128, 128, -20):
        p.shape(lo_pts, shade(wood, -.14), t=.6)
        p.shape(up_pts, wood, t=.6)
        p.stroke(seg(120, 102, 226, 88), shade(wood, .45), 3, .8)
        p.stroke(seg(120, 150, 226, 164), shade(wood, .25), 3, .6)
        for x in range(100, 128, 5):
            p.oval(x, 126, 3.5, 34, "none", line="#6d757c", width=5.5)
            p.oval(x, 126, 3.5, 34, "none", line=STEEL, width=3)
        for a, b in (((128, 98), (196, 88)), ((128, 154), (196, 166))):
            p.stroke(seg(*a, *b), "#6d757c", 5)
            p.stroke(seg(*a, *b), STEEL, 2.6)


@A("clothes-airer", "Clothes airer", "items/modern/household/clothes-airer")
def clothes_airer(p):
    p.shadow(128, 220, h=12)
    wire = "#e6eaee"
    ln = "#7e8790"
    for a, b in (((40, 120), (214, GROUND - 2)), ((216, 120), (42, GROUND - 2))):
        p.tube(seg(*a, *b), wire, 6, line=ln)
    p.tube(poly([(40, 120), (40, 52), (216, 52), (216, 120)], closed=False), wire, 6, line=ln)
    for y in (70, 88, 106):
        p.tube(seg(40, y, 216, y), wire, 4, line=ln, width=2.5)
    p.tube(seg(40, 120, 216, 120), wire, 6, line=ln)
    tw = "#3f9fb4"
    t = p.path(smooth([(56, 50, 0), (104, 50, 0), (106, 130), (102, 144, 0), (58, 146, 0), (54, 132)], t=.4), tw)
    with p.clip(t):
        for y in (116, 126):
            p.rect(40, y, 80, 4, WHITE, line=False)
        p.rect(90, 40, 20, 150, shade(tw, -.15), line=False)
    fringe(p, (60, 146), (100, 144), 8, 8, tw, w=2)
    sh = "#e2574c"
    p.shape([(128, 52, 0), (146, 50), (166, 50), (186, 52, 0), (202, 74, 0), (190, 82, 0), (184, 74), (184, 128, 0),
             (130, 128, 0), (130, 74), (124, 82, 0), (112, 74, 0)], sh, t=.5)
    p.path(arc_d(157, 51, 10, 6, 0, 180), "none", line=outline(sh), width=2)
    p.shape([(196, 50, 0), (206, 50, 0), (206, 80), (214, 88), (206, 94), (196, 86, 0)], "#7c5cbf", t=.5)
    for x in (62, 98, 136, 178, 201):
        p.rect(x - 3, 40, 6, 20, "#d9b07a", r=2, width=1.8)


@A("flat-iron", "Sad iron (flat iron)", word="iron", note="the solid cast-iron iron heated on the stove")
def flat_iron(p):
    p.shadow(130, 220, h=12)
    body = smooth([(30, 224, 0), (232, 224, 0), (210, 200), (160, 172), (100, 162), (48, 166), (32, 184)], t=.8)
    p.tube(smooth([(76, 170), (78, 120), (100, 100), (160, 100), (180, 120), (184, 178)], closed=False), IRON, 16)
    p.tube(smooth([(98, 102), (160, 102)], closed=False), shade(IRON, .3), 4, line=False)
    p.path(body, IRON)
    with p.clip(body):
        p.path(rect_d(20, 210, 220, 20), shade(IRON, -.35), line=False)
        p.path(smooth([(60, 176), (110, 168), (170, 180), (120, 182)]), shade(IRON, .45), line=False, opacity=.6)
    p.path(body, "none", line=outline(IRON))
    p.path(rect_d(28, 222, 208, 6, 2), "#9aa1a8", width=2)


@A("electric-iron", "Electric iron", word="iron", note="a plastic steam iron with a cord")
def electric_iron(p):
    p.shadow(130, 220, h=12)
    shell, accent = "#f1f3f5", "#2f9fb0"
    p.tube(smooth([(40, 160), (20, 186), (30, 214), (60, 220), (70, 204), (52, 200), (44, 222), (90, 232)], closed=False), "#555b63", 6)
    p.tube(smooth([(58, 112), (74, 70), (150, 66), (190, 100), (196, 160)], closed=False), accent, 18)
    sole = smooth([(34, 214, 0), (236, 214, 0), (226, 200, 0), (40, 196, 0)], t=.4)
    body = smooth([(36, 200, 0), (228, 200, 0), (200, 170), (150, 140), (96, 124), (50, 120), (34, 150)], t=.8)
    p.path(body, shell)
    with p.clip(body):
        p.path(smooth([(48, 180), (80, 140), (140, 150), (220, 200), (120, 200)]), accent, line=False)
        p.path(smooth([(46, 196), (230, 196), (230, 210), (46, 210)]), shade(shell, -.12), line=False)
        p.oval(70, 160, 18, 16, "#a8dbe6", line="#5c9eaf", width=2)
        p.stroke(smooth([(60, 130), (110, 128), (150, 144)], closed=False), WHITE, 4, .9)
    p.path(body, "none", line=outline(shell))
    p.path(sole, "#c1c8cf")
    p.circle(118, 140, 9, "#f2c94c")
    p.stroke(seg(118, 140, 122, 134), outline("#f2c94c"), 2)
    for x, y, r in ((236, 196, 9), (244, 180, 7), (232, 176, 6)):
        p.circle(x, y, r, "#f4f7f9", line="#b8c4cc", width=1.6, opacity=.9)


@A("ironing-board", "Ironing board", "items/modern/household/ironing-board")
def ironing_board(p):
    p.shadow(128, 200, h=10)
    leg = "#8c949c"
    for a, b in (((70, 118), (196, GROUND - 4)), ((190, 118), (66, GROUND - 4))):
        p.tube(seg(*a, *b), leg, 6)
    for x in (196, 66):
        p.path(capsule_d((x - 16, GROUND - 2), (x + 16, GROUND - 2), 7, 7), "#3b3f45")
    top = smooth([(12, 108, 0), (40, 92), (120, 86), (226, 88, 0), (240, 96, 0), (238, 110, 0), (120, 118), (40, 120)], t=.8)
    edge = smooth([(12, 108, 0), (40, 120), (120, 118), (238, 110, 0), (238, 120, 0), (120, 128), (40, 130), (14, 116, 0)], t=.8)
    p.path(edge, "#5f86b5")
    cover = "#8fb5df"
    p.path(top, cover)
    speckle(p, top, (10, 80, 244, 124), 40, 3, WHITE, seed=4, op=.8, rot=0)
    p.tube(poly([(214, 88), (248, 90), (248, 110), (238, 110)], closed=False), leg, 4)


@A("vacuum-cleaner", "Vacuum cleaner", "items/modern/household/vacuum-cleaner", "vacuum cleaner")
def vacuum_cleaner(p):
    p.shadow(128, 230, h=10)
    red = "#d2453b"
    grey = "#6b7279"
    # wand + floor head
    rod(p, (96, 90), (42, 210), 10, STEEL)
    p.path(smooth([(8, 230, 0), (14, 214), (40, 206), (80, 212), (86, 230, 0)], t=.7), "#3d4248")
    p.rect(10, 226, 74, 5, "#2a2d31", r=2, width=1.5)
    p.path(rect_d(84, 76, 34, 22, 8), grey)
    # hose
    hose = smooth([(112, 88), (130, 66), (150, 80), (150, 120), (148, 160)], closed=False)
    p.tube(hose, "#8d959c", 14)
    dashed(p, hose, "#5d646b", 10, "2 4", cap="butt")
    body = smooth([(140, 226, 0), (138, 186), (150, 156), (192, 142), (232, 160), (246, 200), (240, 226, 0)], t=.8)
    p.path(body, red)
    with p.clip(body):
        p.path(rect_d(130, 196, 130, 40), shade(red, -.22), line=False)
        p.oval(176, 162, 26, 6, shade(red, .4), rot=-10, line=False, opacity=.8)
    p.path(body, "none", line=outline(red))
    p.tube(smooth([(174, 150), (190, 128), (214, 132), (222, 152)], closed=False), "#3d4248", 9)
    p.circle(200, 210, 22, "#33373c")
    p.circle(200, 210, 10, "#9aa2aa")
    p.circle(150, 222, 8, "#33373c")
    p.circle(144, 168, 10, grey)


@A("dustbin", "Dustbin", word="dustbin")
def dustbin(p):
    p.shadow(128, 190)
    st = "#aab3ba"
    for x, s in ((38, -1), (218, 1)):
        p.tube(handle_d(x, 100, x, 122, 14 * s, .5), shade(st, -.1), 6)
    prof = [(92, 74), (GROUND - 6, 64)]
    v = vessel(p, prof, st, open_=False, sheen=(-.7, -.45), light=.5)
    for y in (126, 166, 204):
        ring(p, prof, y, y + 6, shade(st, .35), v["d"])
        ring(p, prof, y + 6, y + 10, shade(st, -.3), v["d"])
    lid(p, 128, 92, 82, 30, st)
    p.tube(smooth([(108, 64), (112, 50), (144, 50), (148, 64)], closed=False), shade(st, -.15), 8)


@A("pedal-bin", "Pedal bin", "items/modern/household/pedal-bin", "bin")
def pedal_bin(p):
    p.shadow(128, 160)
    body = "#f1ede4"
    prof = [(96, 62), (GROUND - 8, 56)]
    v = vessel(p, prof, body, open_=False, sheen=(-.72, -.5))
    ring(p, prof, 200, 230, "#5b6168", v["d"])
    lid(p, 128, 96, 66, 24, CHROME)
    pedal = smooth([(102, 214, 0), (154, 214, 0), (160, 226), (150, 232, 0), (106, 232, 0), (96, 226)], t=.6)
    p.path(pedal, "#2f3338")
    p.stroke(seg(110, 220, 146, 220), "#6b7178", 2)


@A("spray-bottle", "Spray bottle", word="spray")
def spray_bottle(p):
    p.shadow(122, 130)
    btl = "#cfe9f2"
    b = smooth([(70, 228, 0), (172, 228, 0), (176, 150), (162, 118), (144, 108, 0), (100, 108, 0), (82, 118), (68, 150)], t=.8)
    p.path(b, btl, line="#6f9fb0")
    with p.clip(b):
        p.rect(50, 150, 150, 90, "#59b7d6", line="#3a8aa8", width=2)
        p.rect(84, 120, 12, 120, WHITE, line=False, opacity=.6)
        p.rect(152, 120, 20, 120, "#000", line=False, opacity=.08)
    p.stroke(seg(130, 70, 130, 222), "#7fb7c9", 2.5)
    p.rect(98, 92, 48, 18, WHITE, r=3)
    for x in (106, 114, 122, 130, 138):
        p.stroke(seg(x, 95, x, 107), "#c0c6cc", 1.5)
    trig = "#e8564a"
    p.shape([(150, 64), (164, 70), (170, 110), (162, 128, 0), (154, 118), (148, 80)], trig, t=.7)
    head = smooth([(94, 92, 0), (96, 56), (110, 42), (180, 44, 0), (194, 46, 0), (194, 62, 0), (156, 66), (148, 92, 0)], t=.6)
    p.path(head, WHITE)
    p.rect(190, 46, 14, 14, trig, r=3)
    p.stroke(seg(108, 52, 170, 50), "#c8cfd5", 2)
    for x, y in ((214, 46), (222, 40), (224, 54), (232, 47), (230, 34), (238, 58)):
        p.circle(x, y, 2.2, "#9fd3e6", line=False)


# ---- bathroom ---------------------------------------------------------------------------------------------------------
@A("toothbrush", "Toothbrush", word="toothbrush")
def toothbrush(p):
    p.shadow(128, 180, y=226, h=8)
    blu = "#3d8fd1"
    with rot(p, 128, 128, 42):
        h = smooth([(120, 16, 0), (136, 16, 0), (138, 58), (132, 80), (134, 120), (140, 220), (128, 240), (116, 220), (122, 120), (124, 80), (118, 58)], t=.7)
        p.path(h, blu)
        with p.clip(h):
            p.path(smooth([(126, 130), (134, 128), (138, 210), (128, 228), (120, 210)]), WHITE, line=False, opacity=.85)
            p.rect(122, 10, 4, 220, shade(blu, .45), line=False, opacity=.6)
        for i, y in enumerate(range(20, 58, 7)):
            c = WHITE if i % 2 else "#7cc4ea"
            p.rect(96, y, 24, 6, c, r=2, line="#5a8db0", width=1.5)


@A("toothpaste", "Tube of toothpaste", word="toothpaste")
def toothpaste(p):
    p.shadow(130, 200, y=210, h=10)
    w = "#f5f6f8"
    with rot(p, 128, 128, -28):
        tube = smooth([(24, 100, 0), (60, 98), (90, 92), (170, 92), (192, 106, 0), (192, 150, 0), (170, 164), (90, 164), (70, 150),
                       (50, 158), (24, 156, 0)], t=.6)
        p.path(tube, w)
        with p.clip(tube):
            p.rect(100, 80, 70, 90, "#2f7fd1", line=False)
            p.path(smooth([(100, 160), (130, 124), (170, 112), (170, 100), (126, 112), (100, 140)]), "#e2463d", line=False)
            p.rect(20, 140, 180, 30, "#000", line=False, opacity=.07)
            p.stroke(seg(28, 108, 180, 104), WHITE, 3, .9)
        p.path(tube, "none", line="#8b96a1")
        p.path(rect_d(14, 96, 14, 64, 2), shade(w, -.08), line="#8b96a1")
        for y in range(100, 158, 6):
            p.stroke(seg(16, y, 26, y), "#a7b0b9", 1.4)
        p.path(poly([(192, 110), (206, 116), (206, 140), (192, 146)]), w, line="#8b96a1")
        cap = rect_d(204, 108, 34, 40, 5)
        p.path(cap, "#2f7fd1")
        hatch(p, cap, [(210 + i * 5, 108, 210 + i * 5, 148) for i in range(6)], shade("#2f7fd1", -.35), 1.4, .7)


@A("hairbrush", "Hairbrush", word="hairbrush")
def hairbrush(p):
    p.shadow(128, 170, y=230, h=8)
    wood = "#b5703c"
    with rot(p, 128, 128, 34):
        rod(p, (128, 140), (128, 240), 28, wood, w1=22)
        p.path(oval_d(128, 78, 58, 74), wood)
        pad = oval_d(128, 78, 46, 62)
        p.path(pad, "#3a3a40")
        pts = []
        for j in range(-5, 6):
            for i in range(-4, 5):
                x, y = 128 + i * 10 + (5 if j % 2 else 0), 78 + j * 11
                if ((x - 128) / 42) ** 2 + ((y - 78) / 58) ** 2 < 1: pts.append((x, y))
        with p.clip(pad):
            p.path(" ".join(oval_d(x, y, 3, 3) for x, y in pts), "#11131a", line=False)
            p.path(" ".join(oval_d(x - 1, y - 1, 1.6, 1.6) for x, y in pts), "#9aa3ad", line=False)
        p.stroke(arc_d(128, 78, 52, 68, 200, 250), shade(wood, .45), 3, .8)


@A("comb", "Comb", word="comb")
def comb(p):
    p.shadow(128, 200, y=200, h=8)
    col = "#9c5a33"
    with rot(p, 128, 128, -10):
        pts = [(24, 96), (232, 96), (232, 118)]
        x = 228
        while x > 126:
            pts += [(x, 118), (x, 174), (x - 3.5, 174), (x - 3.5, 118)]
            x -= 6.5
        x = 124
        while x > 30:
            pts += [(x, 118), (x, 178), (x - 7, 178), (x - 7, 118)]
            x -= 12
        pts += [(26, 118)]
        d = rect_d(24, 92, 208, 28, (8, 8, 2, 2)) + " " + poly(pts[3:])
        p.path(d, col, width=1.6)
        p.rect(24, 92, 208, 28, col, r=(8, 8, 2, 2), width=2.5)
        p.stroke(seg(32, 100, 224, 100), shade(col, .45), 2.5, .8)


@A("soap", "Bar of soap", word="soap")
def soap(p):
    p.shadow(130, 210, h=12)
    with p.group("translate(0,26)"):
        c = "#e7a1bc"
        fd, td, _ = soft_box(p, 46, 150, 140, 52, 40, 46, c, r=22, t=.6)
        p.oval(140, 128, 48, 14, shade(c, -.1), rot=-6, line=outline(c), width=1.6)
        p.oval(140, 126, 40, 10, shade(c, .2), rot=-6, line=False)
        for bx, by, r in ((60, 132, 14), (82, 118, 9), (48, 106, 7), (206, 92, 11), (222, 112, 7), (190, 70, 6), (100, 92, 5)):
            bubble(p, bx, by, r)


@A("straight-razor", "Straight razor", word="razor")
def straight_razor(p):
    p.shadow(128, 200, y=222, h=8)
    with p.group("translate(106,128) rotate(-20)"):
        with p.group("rotate(-40)"):
            hd = smooth([(-8, -11, 0), (-104, -14), (-116, -8), (-116, 8), (-104, 14), (-8, 11, 0)], t=.6)
            p.path(hd, "#2d2a2e")
            p.stroke(seg(-100, -6, -14, -5), "#6b6268", 2.5, .9)
            p.circle(-106, 0, 3.5, "#c7ccd1", line=False)
        tang = smooth([(-10, -10, 0), (22, -12, 0), (22, 12, 0), (6, 14), (-2, 22), (-10, 18), (-6, 10), (-12, 6, 0)], t=.5)
        p.path(tang, STEEL)
        p.stroke(" ".join(seg(x, -12, x, -7) for x in (4, 8, 12)), STEEL_D2, 1.4)
        blade = smooth([(18, -14, 0), (124, -14, 0), (132, -10, 0), (134, 22), (128, 30, 0), (60, 28), (18, 16, 0)], t=.5)
        p.path(blade, STEEL)
        with p.clip(blade):
            p.rect(10, -2, 130, 18, shade(STEEL, -.12), line=False)
            p.rect(10, 20, 130, 12, WHITE, line=False, opacity=.8)
            p.rect(10, -16, 130, 8, shade(STEEL, -.35), line=False)
        p.path(blade, "none", line=outline(STEEL))
        p.circle(0, 0, 5.5, BRASS, width=2)


@A("towel", "Towel", word="towel")
def towel(p):
    p.shadow(130, 220, h=12)
    with p.group("translate(0,18)"):
        c = "#3f9fb4"
        x, y, w, h, dx, dy = 28, 140, 176, 70, 32, 50
        fd, td, whole = soft_box(p, x, y, w, h, dx, dy, c, r=20, t=.6)
        with p.clip(fd):
            for yy in (163, 186):
                p.stroke(smooth([(x + 6, yy), (x + w / 2, yy + 2), (x + w - 6, yy)], closed=False), shade(c, -.3), 2)
        for sx in (54, 150):
            for k in (0, 1):
                a = sx + k * 14; bw = 7
                with p.clip(td):
                    p.path(poly([(a, y), (a + bw, y), (a + bw + dx, y - dy), (a + dx, y - dy)]), WHITE, line=False)
                with p.clip(fd):
                    p.rect(a, y - 2, bw, h + 4, WHITE, line=False)
        p.path(fd, "none", line=outline(c))
        with p.clip(whole):
            p.path(td, "none", line=outline(c), width=2)


@A("toilet-roll", "Toilet roll", word="toilet paper")
def toilet_roll(p):
    p.shadow(140, 210, h=12)
    w = "#f7f6f1"
    # the free end hangs down the right side
    flap = smooth([(176, 76, 0), (214, 84), (238, 96, 0), (232, 150), (240, 228, 0), (184, 228, 0)], t=.6)
    p.path(flap, shade(w, -.06))
    dashed(p, smooth([(224, 92), (220, 150), (226, 226)], closed=False), "#b9b6aa", 2, "3 4")
    prof = [(72, 78), (GROUND - 6, 78)]
    v = vessel(p, prof, w, cx=112, open_=False, sheen=(-.75, -.55), light=.6)
    speckle(p, v["d"], (34, 70, 190, 230), 70, 1.6, "#d9d6cb", seed=3, rot=0)
    e = oval_d(112, 72, 78, 23)
    p.path(e, w)
    for r in (64, 50, 38):
        p.path(oval_d(112, 72, r, r * .3), "none", line="#d6d2c4", width=1.4)
    p.oval(112, 72, 26, 8, "#c79a62")
    p.oval(112, 73, 20, 6, "#6b4a2a", line=False)


@A("shower-head", "Shower head", word="shower head")
def shower_head(p):
    p.shadow(150, 170, h=8)
    hose = smooth([(84, 176), (72, 214), (110, 230), (160, 212), (200, 218), (244, 228)], closed=False)
    p.tube(hose, "#a8b0b8", 12)
    dashed(p, hose, "#6c747c", 9, "2 3", cap="butt")
    rod(p, (86, 172), (142, 96), 24, CHROME, w1=20)
    p.path(capsule_d((80, 182), (92, 166), 26, 26), shade(CHROME, -.1))
    p.circle(166, 70, 58, CHROME)
    face = oval_d(166, 70, 46, 46)
    p.path(face, "#e8ecef", line="#97a0a8", width=2)
    pts = [(166 + r * math.cos(a * math.pi / 180), 70 + r * math.sin(a * math.pi / 180)) for r, n in ((14, 6), (26, 12), (37, 18))
           for a in [i * 360 / n for i in range(n)]] + [(166, 70)]
    p.path(" ".join(oval_d(x, y, 2.4, 2.4) for x, y in pts), "#4f5a64", line=False)
    p.stroke(arc_d(166, 70, 52, 52, 195, 255), WHITE, 4, .8)


@A("hot-water-bottle", "Hot-water bottle")
def hot_water_bottle(p):
    p.shadow(128, 170)
    red = "#d4483b"
    outer = smooth([(52, 228, 0), (204, 228, 0), (206, 104), (196, 84), (156, 78), (150, 54, 0), (106, 54, 0), (100, 78), (60, 84), (50, 104)], t=.7)
    p.path(outer, shade(red, -.15))
    inner = smooth([(64, 216, 0), (192, 216, 0), (194, 108), (186, 94), (150, 90), (140, 66, 0), (116, 66, 0), (106, 90), (70, 94), (62, 108)], t=.7)
    p.path(inner, red, line=shade(red, -.4), width=2)
    with p.clip(inner):
        segs = []
        for y in range(104, 240, 14):
            segs += [(56, y + 14, 128, y), (128, y, 200, y + 14)]
        p.stroke(" ".join(seg(*s) for s in segs), shade(red, .3), 3.5, .8)
        p.stroke(" ".join(seg(a, b + 4, c, d + 4) for a, b, c, d in segs), shade(red, -.3), 2, .7)
    p.rect(102, 26, 52, 30, "#2f3236", r=5)
    for x in range(108, 152, 7):
        p.stroke(seg(x, 30, x, 52), "#5b6066", 2)
    p.rect(98, 50, 60, 8, "#e9e4d8", r=3, width=2)


@A("chamber-pot", "Chamber pot")
def chamber_pot(p):
    p.shadow(128, 200)
    en = "#f2f2ee"
    blu = "#2f5f9e"
    p.tube(handle_d(212, 136, 204, 184, 32, .45), en, 14)
    prof = [(118, 96), (126, 88), (152, 100), (192, 94), (GROUND - 6, 64)]
    v = vessel(p, prof, en, inside=shade(en, -.25), sheen=(-.8, -.6), light=.8)
    ring(p, prof, 212, 220, blu, v["d"])
    p.path(oval_d(128, 118, 96, 29), "none", line=blu, width=6)
    p.path(oval_d(128, 118, 96, 29), "none", line=outline(blu), width=1.2)


@A("perfume-bottle", "Perfume bottle")
def perfume_bottle(p):
    p.shadow(116, 150)
    g = "#f2b9cf"
    pts = [(66, 228), (150, 228), (172, 204), (172, 140), (150, 116), (66, 116), (44, 140), (44, 204)]
    b = poly(pts)
    p.path(b, g, line="#b06a86")
    inn = [(84, 212), (132, 212), (152, 196), (152, 148), (132, 132), (84, 132), (64, 148), (64, 196)]
    with p.clip(b):
        p.path(poly(inn), shade(g, .3), line=False)
        p.stroke(" ".join(seg(*a, *c) for a, c in zip(pts, inn)), "#c77d9a", 1.6, .9)
        p.path(poly([(150, 116), (172, 140), (172, 204), (150, 228), (132, 212), (152, 196), (152, 148), (132, 132)]), shade(g, -.15), line=False)
        p.path(poly([(68, 130), (80, 130), (60, 210), (52, 200)]), WHITE, line=False, opacity=.7)
    p.path(poly(inn), "none", line="#c77d9a", width=1.6)
    p.rect(92, 96, 32, 22, BRASS, r=3)
    p.rect(98, 82, 20, 16, BRASS, r=2)
    p.stroke(seg(96, 104, 120, 104), shade(BRASS, -.35), 1.5)
    tube = smooth([(118, 88), (150, 74), (190, 84), (206, 122)], closed=False)
    p.tube(tube, "#c8a440", 5)
    bulb = oval_d(208, 154, 26, 32)
    p.path(bulb, "#c2304e")
    with p.clip(bulb):
        segs = [(170 + i * 10, 110, 210 + i * 10, 200) for i in range(-3, 6)] + [(210 + i * 10, 110, 170 + i * 10, 200) for i in range(-3, 6)]
        p.stroke(" ".join(seg(*s) for s in segs), "#e6c25a", 1.4, .9)
    p.path(bulb, "none", line=outline("#c2304e"))
    p.rect(202, 118, 12, 8, BRASS, r=2, width=2)
    p.tube(smooth([(208, 186), (210, 200)], closed=False), "#e6c25a", 4)
    p.shape([(204, 198, 0), (216, 198, 0), (222, 226, 0), (198, 226, 0)], "#e6c25a", t=.3, width=2)


# ---- keys, locks, doors -------------------------------------------------------------------------------------------------
@A("key", "Key", word="key")
def key(p):
    p.shadow(128, 150, y=226, h=8)
    with p.group("translate(62,50) rotate(-38)"):
        key_l(p, 236, "#c9ced3")


@A("padlock", "Padlock", word="lock")
def padlock(p):
    p.shadow(128, 170)
    sh = "M84,124 L84,80 A44,44 0 0 1 172,80 L172,124"
    p.tube(sh, STEEL, 20)
    p.stroke("M80,110 L80,80 A48,48 0 0 1 128,32", WHITE, 3, .6)
    body = rect_d(54, 112, 148, 116, 18)
    p.path(body, BRASS)
    p.sheen(body, 70, 88, WHITE, .45)
    with p.clip(body):
        p.rect(160, 100, 60, 140, shade(BRASS, -.18), line=False)
    p.path(body, "none", line=outline(BRASS))
    p.rect(54, 124, 148, 6, shade(BRASS, -.25), line=False)
    p.circle(128, 162, 12, "#3a2e1c")
    p.poly([(122, 166), (134, 166), (138, 196), (118, 196)], "#3a2e1c", line=False)
    p.path(oval_d(128, 172, 26, 30), "none", line=shade(BRASS, -.3), width=2)


@A("bunch-of-keys", "Bunch of keys", word="bunch of keys")
def bunch_of_keys(p):
    p.shadow(128, 190, y=238, h=8)
    rc, rr = (128, 56), 32
    keys = {-40: (132, "#d1a84a", "old", None), -13: (150, "#c9ced3", "modern", "#3d7fd1"),
            13: (156, "#c9ced3", "modern", None), 39: (128, "#d4b25a", "modern", "#d9534f")}
    for ang in (-40, 13, -13, 39):
        L, col, kind, cap = keys[ang]
        a = math.radians(ang)
        x, y = rc[0] - rr * math.sin(a), rc[1] + rr * math.cos(a)
        with p.group("translate(%s,%s) rotate(%s)" % (f(x), f(y), f(ang))):
            key_l(p, L, col, kind, cap, bow=.72)
    for r in (rr - 2.5, rr + 2.5):
        p.circle(*rc, r, "none", line="#6f777e", width=5)
        p.circle(*rc, r, "none", line="#d3d9de", width=2.4)
    p.stroke(arc_d(*rc, rr - 2.5, rr - 2.5, 200, 330), WHITE, 1.4, .8)


@A("doorknob", "Doorknob", word="doorknob")
def doorknob(p):
    p.shadow(150, 150, y=226, h=6, opacity=.1)
    b = "#d0a447"
    p.oval(80, 128, 30, 74, shade(b, -.25))
    p.oval(88, 128, 26, 70, b)
    p.oval(84, 96, 6, 22, shade(b, .45), line=False, opacity=.8)
    neck = poly([(96, 108), (140, 112), (140, 144), (96, 148)])
    p.path(neck, shade(b, -.1))
    p.stroke(seg(100, 116, 138, 118), shade(b, .4), 3, .8)
    ball = oval_d(176, 128, 56, 60)
    p.path(ball, b)
    with p.clip(ball):
        p.circle(196, 148, 52, shade(b, -.2), line=False)
    p.path(ball, "none", line=outline(b))
    p.oval(160, 104, 16, 12, shade(b, .6), rot=-30, line=False)


@A("door-handle", "Door handle", word="door handle")
def door_handle(p):
    p.shadow(140, 170, y=238, h=6, opacity=.1)
    s = "#b9c1c8"
    plate = rect_d(54, 18, 52, 214, 24)
    p.path(plate, s)
    p.sheen(plate, 62, 70, WHITE, .6)
    p.circle(80, 182, 9, "#2b2f33", line=False)
    p.poly([(76, 186), (84, 186), (87, 206), (73, 206)], "#2b2f33", line=False)
    for y in (32, 218):
        p.circle(80, y, 4, shade(s, -.25), width=1.5)
    lever = smooth([(76, 70, 0), (228, 66), (240, 74), (238, 92), (226, 96), (96, 96), (76, 98, 0)], t=.6)
    p.circle(80, 84, 22, shade(s, -.1))
    p.path(lever, CHROME)
    p.stroke(smooth([(96, 74), (226, 72)], closed=False), WHITE, 4, .8)
    p.circle(80, 84, 16, CHROME)


@A("doorbell", "Doorbell", word="doorbell")
def doorbell(p):
    p.shadow(128, 120, y=240, h=5, opacity=.1)
    plate = rect_d(76, 28, 104, 200, 16)
    p.path(plate, BRASS)
    p.sheen(plate, 86, 96, WHITE, .4)
    p.rect(90, 50, 76, 40, shade(BRASS, -.25), r=3)
    p.rect(95, 55, 66, 30, "#f6efdc", r=2, width=1.5)
    for y in (38, 216):
        p.circle(128, y, 4, shade(BRASS, -.3), width=1.5)
    p.circle(128, 156, 36, shade(BRASS, -.2))
    p.circle(128, 156, 24, "#f4f0e6")
    p.circle(122, 150, 7, WHITE, line=False)
    for r in (18, 30, 42):
        p.stroke(arc_d(188, 156, r, r, -40, 40), "#e0b04a", 4)


@A("doormat", "Doormat", word="doormat")
def doormat(p):
    coir = "#c99a58"
    Q = [(16, 210), (240, 210), (204, 120), (52, 120)]
    p.path(poly([(16, 210), (240, 210), (240, 222), (16, 222)]), shade(coir, -.3))
    top = poly(Q)
    p.path(top, coir)
    inner = [quad_pt(Q, .08, .12), quad_pt(Q, .92, .12), quad_pt(Q, .92, .88), quad_pt(Q, .08, .88)]
    p.path(poly(inner), "#6e4a2a", line=False)
    in2 = [quad_pt(Q, .14, .24), quad_pt(Q, .86, .24), quad_pt(Q, .86, .76), quad_pt(Q, .14, .76)]
    p.path(poly(in2), coir, line=False)
    p.path(poly([quad_pt(Q, .5, .36), quad_pt(Q, .64, .5), quad_pt(Q, .5, .64), quad_pt(Q, .36, .5)]), "#6e4a2a", line=False)
    R = random.Random(11)
    segs = []
    for _ in range(260):
        u, v = R.random(), R.random()
        x, y = quad_pt(Q, u, v)
        segs.append((x, y, x + R.uniform(-2, 2), y + 3))
    hatch(p, top, segs, shade(coir, -.35), 1.2, .55)
    p.path(top, "none", line=outline(coir))


@A("coat-hanger", "Coat hanger", word="coat hanger")
def coat_hanger(p):
    wd = "#b87a44"
    p.shadow(128, 200, y=236, h=6, opacity=.1)
    with p.group("translate(0,28)"):
        p.tube("M128,102 L128,66 C128,32 162,28 166,50 C168,62 156,70 148,64", "#b3bac1", 6)
        p.tube(seg(36, 172, 220, 172), shade(wd, -.1), 8)
        body = smooth([(18, 168, 0), (24, 154), (70, 124), (128, 98), (186, 124), (232, 154), (238, 168, 0), (226, 172), (186, 144),
                       (128, 118), (70, 144), (30, 172)], t=.8)
        p.path(body, wd)
        p.stroke(smooth([(40, 152), (90, 122), (128, 106), (166, 122), (216, 152)], closed=False), shade(wd, .4), 2.5, .8)
        p.rect(122, 96, 12, 10, "#b3bac1", r=2, width=2)


@A("umbrella", "Umbrella", word="umbrella")
def umbrella(p):
    p.shadow(128, 120, y=238, h=6)
    red, dark = "#d23b3b", "#8f2230"
    apex = (128, 38)
    ends = [(18, 136), (58, 150), (104, 156), (152, 156), (198, 150), (238, 136)]
    p.tube("M128,140 L128,206 C128,232 96,232 96,212", "#7b4a2a", 9)
    p.stroke(seg(128, 120, 128, 206), "#9aa2a9", 4)
    for i in range(5):
        a, b = ends[i], ends[i + 1]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 12
        top = apex
        d = smooth([(*top, 0), (a[0] + (top[0] - a[0]) * .45 - (6 if i < 2 else 0), a[1] + (top[1] - a[1]) * .55 - 14), (*a, 0), (mx, my), (*b, 0),
                    (b[0] + (top[0] - b[0]) * .45 + (6 if i > 2 else 0), b[1] + (top[1] - b[1]) * .55 - 14)], t=.6)
        p.path(d, red if i % 2 == 0 else dark)
    p.path(capsule_d((128, 22), (128, 40), 6, 6), "#9aa2a9")
    p.stroke(arc_d(100, 100, 60, 46, 200, 250), WHITE, 3, .5)


@A("walking-stick", "Walking stick", word="stick")
def walking_stick(p):
    p.shadow(146, 60, h=6)
    wd = "#6b3f22"
    d = "M146,222 L146,70 A34,34 0 0 0 78,70 L78,92"
    p.tube(d, wd, 16)
    p.stroke("M141,210 L141,72 A29,29 0 0 0 103,46", shade(wd, .45), 3, .8)
    p.rect(138, 210, 16, 22, "#2e2f33", r=4)
    p.stroke(seg(138, 214, 154, 214), "#a9b0b7", 3)


# ---- sewing -------------------------------------------------------------------------------------------------------------
@A("sewing-needle", "Needle and thread", word="needle")
def sewing_needle(p):
    th = "#d23a3a"
    a = math.atan2(40 - 222, 196 - 58)
    ux, uy = math.cos(a), math.sin(a)
    ex, ey = 196 - ux * 22, 40 - uy * 22
    p.tube(smooth([(ex, ey), (ex - 16, ey - 14), (ex - 34, ey - 16)], closed=False), th, 4.5, width=1.5)
    nd = capsule_d((58, 222), (196, 40), 2, 15)
    slot = oval_d(ex, ey, 15, 4.2, math.degrees(a))
    eo(p, nd + " " + slot, "#c3cad1", line="#59616a", width=2.2)
    p.path(slot, "none", line="#59616a", width=1.6)
    p.stroke(seg(70, 200, 150, 96), WHITE, 1.8, .8)
    long_ = smooth([(ex, ey), (ex + 22, ey + 4), (212, 96), (214, 140), (190, 176), (150, 196), (130, 226), (168, 236), (214, 222)], closed=False)
    p.tube(long_, th, 4.5, width=1.5)
    p.stroke(seg(ex - 3, ey - 2.5, ex + 3, ey + 2.5), th, 3.5)


@A("thimble", "Thimble", word="thimble")
def thimble(p):
    p.shadow(128, 160)
    s = "#c5cbd1"
    d = smooth([(58, 210, 0), (100, 222), (156, 222), (198, 210, 0), (196, 140), (186, 84), (152, 52), (104, 52), (70, 84), (60, 140)], t=.8)
    p.path(d, s)
    pts = [(x + (5 if (y // 13) % 2 else 0), y) for y in range(60, 196, 13) for x in range(40, 220, 11)]
    with p.clip(d):
        p.stroke(dots_d(pts), shade(s, -.25), 6.4)
        p.stroke(dots_d([(x + .8, y + .8) for x, y in pts]), shade(s, .35), 3)
        p.path(rect_d(150, 40, 60, 200), "#000", line=False, opacity=.1)
        p.path(rect_d(80, 40, 18, 200), WHITE, line=False, opacity=.35)
        p.path(smooth([(40, 190, 0), (128, 206), (216, 190, 0), (216, 240, 0), (40, 240, 0)], t=.8), s, line=False)
        p.stroke(arc_d(128, 186, 72, 16, 10, 170), shade(s, -.3), 4)
        p.stroke(arc_d(128, 198, 72, 16, 10, 170), WHITE, 3, .7)
    p.path(d, "none", line=outline(s))


@A("pin-cushion", "Pin cushion", word="pin")
def pin_cushion(p):
    p.shadow(124, 200)
    red = "#d83a35"
    for x0, y0, x1, y1, c in ((60, 100, 90, 60, "#3d7fd1"), (128, 102, 128, 52, "#f2c94c"), (176, 106, 214, 72, "#3aa76d"),
                              (96, 104, 104, 64, WHITE)):
        p.stroke(seg(x0, y0, x1, y1), "#8d959c", 3.5)
        p.circle(x1, y1, 8, c)
    body = oval_d(124, 158, 98, 68)
    p.path(body, red)
    with p.clip(body):
        for k in (-60, -24, 24, 60):
            p.stroke(smooth([(124 + k * .3, 92), (124 + k * 1.2, 158), (124 + k * .3, 226)], closed=False), shade(red, -.3), 2.5)
        p.path(oval_d(150, 186, 80, 40), shade(red, -.15), line=False)
    p.path(body, "none", line=outline(red))
    for x0, y0, x1, y1, c in ((50, 140, 26, 112, "#f2c94c"), (168, 120, 196, 90, "#7c5cbf"), (100, 130, 80, 92, "#3aa76d")):
        p.stroke(seg(x0, y0, x1, y1), "#8d959c", 3.5)
        p.circle(x1, y1, 8, c)
    grn = "#3d8a3f"
    for a in range(0, 360, 60):
        r = math.radians(a)
        p.leaf((124, 96), (124 + 26 * math.cos(r), 96 + 12 * math.sin(r)), 10, grn, width=2)
    p.circle(124, 94, 5, grn, width=2)
    p.stroke(smooth([(206, 142), (220, 170), (218, 196)], closed=False), grn, 2)
    sb = smooth([(208, 194), (228, 196), (220, 224, 0)], t=1)
    p.path(sb, red)
    p.leaf((218, 196), (210, 188), 6, grn, width=1.5)
    p.leaf((218, 196), (228, 190), 6, grn, width=1.5)


@A("spool-of-thread", "Spool of thread", word="thread")
def spool_of_thread(p):
    p.shadow(128, 190)
    wd = "#d9ac6e"
    th = "#3f74c9"
    p.tube(smooth([(180, 180), (212, 196), (220, 222), (244, 230)], closed=False), th, 4, width=1.5)
    flat_ellipse(p, 128, 210, 80, 24, wd, thick=12)
    prof = [(66, 62), (206, 62)]
    v = vessel(p, prof, th, open_=False, sheen=(-.7, -.5))
    with p.clip(v["d"]):
        p.stroke(" ".join(seg(60, y, 200, y + 6) for y in range(60, 220, 5)), shade(th, -.3), 1.2, .6)
    e = flat_ellipse(p, 128, 56, 80, 24, wd, thick=12)
    p.oval(128, 56, 52, 15, shade(wd, -.1), line=False)
    p.oval(128, 56, 12, 4.5, "#4a3420")
    p.stroke(arc_d(128, 56, 70, 20, 200, 260), shade(wd, .5), 3, .8)


@A("ball-of-yarn", "Ball of yarn", word="yarn")
def ball_of_yarn(p):
    p.shadow(124, 190)
    c = "#d9534f"
    p.tube(smooth([(176, 200), (200, 222), (230, 214), (246, 230)], closed=False), c, 5, width=1.5)
    ball = oval_d(120, 146, 84, 84)
    p.path(ball, c)
    with p.clip(ball):
        for ang, n, k in ((-30, 7, 0), (40, 6, .5), (95, 5, 1)):
            for i in range(n):
                p.path(oval_d(120 + (i - n / 2) * 9, 146, 30 + i * 9, 92, ang), "none", line=shade(c, -.3 + k * .1), width=2.2)
                p.path(oval_d(122 + (i - n / 2) * 9, 144, 30 + i * 9, 92, ang), "none", line=shade(c, .3), width=1.2)
        p.path(oval_d(150, 176, 80, 70), "#000", line=False, opacity=.12)
    p.path(ball, "none", line=outline(c))
    for a, b in (((40, 20), (100, 100)), ((220, 26), (150, 96))):
        rod(p, a, b, 8, "#c3cad1")
        p.circle(*a, 9, "#e2b84a")


@A("scissors", "Scissors", word="scissors")
def scissors(p):
    p.shadow(128, 170, y=232, h=8)
    org = "#f07b2a"
    with p.group("rotate(34 128 128)"):
        for s, col in ((-1, shade(org, -.1)), (1, org)):
            with p.group("rotate(%s 128 132)" % (6 * s)):
                p.path(capsule_d((128, 132), (128 - 5 * s, 180), 14, 11), col)
                lp = oval_d(128 - 13 * s, 205, 15, 22, -5 * s)
                p.path(lp, "none", line=outline(col), width=16)
                p.path(lp, "none", line=col, width=10)
                bl = smooth([(128 - 7 * s, 138, 0), (128 + 8 * s, 140), (128 + 7 * s, 60), (128, 8, 0), (128 - 5 * s, 70), (128 - 8 * s, 120)], t=.7)
                p.path(bl, STEEL)
                with p.clip(bl):
                    p.path(poly([(128 + 1 * s, 140), (128 + 6 * s, 140), (128 + 3 * s, 10), (128, 10)]), WHITE, line=False, opacity=.75)
                p.path(bl, "none", line=outline(STEEL))
        p.circle(128, 132, 6, "#8d959c", width=2)


@A("button", "Button", word="button")
def button(p):
    p.shadow(128, 150, y=226, h=8)
    c = "#3d7fc7"
    p.circle(128, 120, 98, c)
    p.circle(128, 120, 76, shade(c, -.15), line=shade(c, -.4), width=2)
    p.stroke(arc_d(128, 120, 88, 88, 200, 260), shade(c, .45), 5, .8)
    holes = [(108, 100), (148, 100), (108, 140), (148, 140)]
    p.stroke(seg(108, 100, 148, 140) + " " + seg(148, 100, 108, 140), "#f3eee2", 5)
    for x, y in holes:
        p.circle(x, y, 9, outline(c), line=False)
    p.stroke(seg(108, 100, 148, 140) + " " + seg(148, 100, 108, 140), "#f3eee2", 4)


@A("sewing-machine", "Treadle sewing machine", "items/modern/household/sewing-machine", "sewing machine",
   note="the old treadle machine on its iron stand (the 3-D one is a modern electric machine)")
def sewing_machine(p):
    p.shadow(128, 230, h=10)
    iron, blk, gold = "#3a3c40", "#26262b", "#d9b24a"
    for x in (34, 176):
        fr = poly([(x, 122), (x + 44, 122), (x + 40, 226), (x + 48, 232), (x - 4, 232), (x + 4, 226)])
        p.path(fr, iron)
        p.path(poly([(x + 10, 134), (x + 34, 134), (x + 31, 214), (x + 13, 214)]), "#00000000", line=False)
        p.stroke(seg(x + 10, 138, x + 32, 210) + " " + seg(x + 32, 138, x + 12, 210), shade(iron, .25), 3)
    p.path(poly([(70, 204), (190, 196), (192, 212), (72, 218)]), iron)
    hatch(p, poly([(70, 204), (190, 196), (192, 212), (72, 218)]), [(80 + i * 12, 196, 80 + i * 12, 220) for i in range(10)], shade(iron, .3), 2, .8)
    p.circle(200, 170, 30, "none", line=iron, width=8)
    p.stroke(seg(200, 140, 200, 200) + " " + seg(170, 170, 230, 170), iron, 4)
    p.circle(200, 170, 6, shade(iron, .3))
    p.box(20, 118, 210, 14, 16, 10, "#a4693a")
    p.stroke(seg(186, 142, 204, 50) + " " + seg(229, 166, 217, 88), "#1d1d20", 2.4)
    # the machine head
    p.path(rect_d(56, 104, 150, 14, 3), blk)
    arm = smooth([(62, 52, 0), (192, 48), (204, 60), (204, 104, 0), (166, 104, 0), (166, 74), (96, 74), (92, 100, 0), (62, 100, 0)], t=.5)
    p.path(arm, blk)
    p.stroke(smooth([(100, 60), (130, 56), (150, 64), (170, 56)], closed=False), gold, 3)
    p.stroke(smooth([(176, 70), (186, 80), (180, 92)], closed=False), gold, 2.5)
    p.circle(118, 62, 3, gold, line=False)
    p.oval(210, 72, 8, 24, STEEL)
    p.stroke(seg(76, 100, 76, 112), STEEL, 3)
    p.rect(68, 108, 18, 4, STEEL, width=1.5)
    p.stroke(seg(150, 48, 150, 34), STEEL, 3)
    p.rect(142, 26, 16, 12, "#d23a3a", r=2, width=2)


@A("hair-dryer", "Hair dryer")
def hair_dryer(p):
    p.shadow(128, 190, h=8)
    c = "#e2588f"
    p.tube(smooth([(98, 214), (110, 232), (150, 228), (190, 232), (240, 226)], closed=False), "#4c5157", 5)
    handle = smooth([(96, 118, 0), (134, 118, 0), (118, 206), (110, 216), (88, 214), (84, 204)], t=.6)
    p.path(handle, shade(c, -.12))
    p.rect(108, 140, 12, 20, "#f4f4f4", r=4, width=2)
    p.path(rect_d(196, 72, 40, 64, 8), "#4c5157")
    barrel = rect_d(40, 64, 166, 80, 40)
    p.path(barrel, c)
    with p.clip(barrel):
        p.rect(30, 116, 190, 40, shade(c, -.15), line=False)
        p.rect(60, 76, 120, 8, shade(c, .45), line=False, opacity=.8)
    p.path(barrel, "none", line=outline(c))
    grill = oval_d(52, 104, 14, 34)
    p.path(grill, "#4c5157")
    hatch(p, grill, [(38, y, 66, y) for y in range(76, 136, 7)], "#9aa1a8", 2, .9)
    for y in (88, 104, 120):
        p.stroke(smooth([(242, y), (250, y - 4), (256, y)], closed=False), "#9bc3d6", 2.5)


# ---- smoking things -----------------------------------------------------------------------------------------------------
@A("matches", "Box of matches")
def matches(p):
    p.shadow(128, 220, h=12)
    card = "#e9d9b4"
    x, y, dx, dy = 26, 150, 40, 34
    p.box(x, y, 120, 44, dx, dy, card)
    p.path(poly([(x + 4, y - 2), (x + dx + 2, y - dy + 2), (x + dx + 118, y - dy + 2), (x + 118, y - 2)]), shade(card, -.3), line=False)
    for k in range(6, -1, -1):
        t = (k + .6) / 7.5
        x0, y0 = x + 12 + dx * t, y - 4 - dy * t
        p.stroke(seg(x0, y0, x0 + 100, y0), outline("#e6c48a"), 6)
        p.stroke(seg(x0, y0, x0 + 100, y0), "#e6c48a", 3.6)
        p.oval(x0, y0, 6, 4.2, "#c8322e", width=1.6)
    sl = "#c8322e"
    fd, td, sd = p.box(96, 146, 120, 50, 36, 30, sl, side="#5a3a2e")
    speckle(p, sd, (210, 110, 260, 200), 30, 1.5, "#3a2620", seed=4)
    p.path(poly([(118, 141), (150, 120), (210, 120), (178, 141)]), "#f2c94c", line=False)
    p.circle(156, 172, 14, "#f2c94c", width=2)
    p.path(regular_d(156, 172, 8, 5), sl, line=False)
    with p.group("rotate(-12 100 218)"):
        rod(p, (40, 218), (150, 218), 6, "#e6c48a", light=False)
        p.oval(34, 218, 9, 7, "#c8322e")


@A("lighter", "Lighter", word="lighter")
def lighter(p):
    p.shadow(128, 150)
    ch = "#c9d0d6"
    flame(p, 112, 80, 38, 64)
    chim = rect_d(82, 76, 60, 50, 3)
    p.path(chim, ch)
    with p.clip(chim):
        p.path(" ".join(oval_d(92 + i * 14, 92 + j * 14, 3.5, 3.5) for i in range(4) for j in range(2)), "#3e444a", line=False)
    p.circle(146, 86, 10, "#8b939a")
    hatch(p, oval_d(146, 86, 10, 10), [(136 + i * 3, 76, 136 + i * 3, 96) for i in range(7)], "#4c5258", 1.2, .9)
    p.path(poly([(174, 124), (214, 110), (218, 54), (178, 66)]), ch)
    p.stroke(seg(184, 68, 182, 116), WHITE, 3, .7)
    p.rect(168, 112, 10, 16, shade(ch, -.15), r=3, width=2)
    case = rect_d(74, 122, 100, 106, 8)
    p.path(case, ch)
    p.sheen(case, 88, 104, WHITE, .6)
    with p.clip(case):
        p.rect(150, 110, 40, 130, "#000", line=False, opacity=.1)
    p.path(case, "none", line=outline(ch))
    p.stroke(seg(74, 134, 174, 134), shade(ch, -.3), 2)


@A("ashtray", "Ashtray", word="ashtray")
def ashtray(p):
    p.shadow(128, 230, h=14)
    g = "#b9dbe3"
    ln = "#6d9aa6"
    body = smooth([(20, 150, 0), (236, 150, 0), (228, 196), (180, 214), (76, 214), (28, 196)], t=.8)
    p.path(body, g, line=ln)
    with p.clip(body):
        p.path(rect_d(150, 140, 100, 90), shade(g, -.12), line=False)
        p.rect(44, 160, 16, 60, WHITE, line=False, opacity=.6)
    p.path(oval_d(128, 150, 108, 36), shade(g, .2), line=ln)
    well = oval_d(128, 154, 72, 22)
    p.path(well, shade(g, -.18), line=ln, width=2)
    speckle(p, well, (60, 136, 200, 176), 30, 3, "#8b8d90", seed=6)
    for x, y in ((128, 186), (30, 152), (226, 152)):
        p.path(oval_d(x, y - 2, 9, 5), shade(g, -.25), line=ln, width=2)
    rod(p, (150, 160), (230, 142), 9, "#f4f2ec", light=False)
    p.path(capsule_d((150, 160), (166, 157), 9, 9), "#d79a52")
    p.path(capsule_d((224, 143), (232, 141), 9, 9), "#9a9c9f")
    smoke(p, 236, 134, 90, 5, sway=14)


@A("cigarette", "Cigarette", word="cigarette")
def cigarette(p):
    with p.group("translate(0,-16) rotate(-24 128 176)"):
        p.path(rect_d(70, 166, 130, 20, 3), "#f6f4ef", line="#9a9690")
        flt = rect_d(20, 166, 52, 20, (8, 0, 0, 8))
        p.path(flt, "#d9934a")
        speckle(p, flt, (20, 166, 72, 186), 16, 1.5, "#a8652a", seed=2)
        p.stroke(seg(72, 166, 72, 186), "#c9c3b8", 2)
        p.path(rect_d(196, 166, 18, 20, (0, 8, 8, 0)), "#8f8f93")
        p.rect(194, 166, 6, 20, "#e8502e", line=False)
        p.stroke(seg(26, 170, 190, 170), WHITE, 2.5, .8)
    smoke(p, 206, 114, 100, 6, sway=16)
    smoke(p, 212, 108, 70, 3.5, sway=-10, op=.5)


@A("tobacco-pipe", "Tobacco pipe", word="pipe")
def tobacco_pipe(p):
    p.shadow(128, 200, h=10)
    br = "#8a4a24"
    p.tube(smooth([(120, 170), (84, 166), (50, 140), (22, 118)], closed=False), "#26252a", 11)
    p.tube(smooth([(170, 182), (140, 174), (112, 170)], closed=False), br, 20)
    p.rect(110, 160, 10, 20, "#c3cad1", r=2, width=2)
    bowl = smooth([(148, 88, 0), (220, 88, 0), (222, 150), (210, 196), (184, 214), (156, 200), (146, 150)], t=.8)
    p.path(bowl, br)
    with p.clip(bowl):
        p.path(rect_d(196, 80, 40, 150), shade(br, -.25), line=False)
        p.rect(160, 100, 10, 90, shade(br, .4), line=False, opacity=.7)
        p.stroke(" ".join(smooth([(150 + i * 12, 100), (156 + i * 12, 150), (150 + i * 12, 200)], closed=False) for i in range(6)),
                 shade(br, -.35), 1.2, .6)
    p.path(bowl, "none", line=outline(br))
    p.oval(184, 88, 36, 10, "#3a2416")
    p.oval(184, 90, 28, 6, "#d95a2a", line=False)
    smoke(p, 186, 80, 70, 6, sway=12)


@A("fan-folding", "Folding fan", note="a pleated paper fan spread open")
def fan_folding(p):
    cx, cy, R, r0 = 128, 196, 124, 40
    paper = ["#f3d9c4", "#e8c2a6"]
    n = 16
    a0, a1 = 198, 342
    ang = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    P = lambda a, r: (cx + r * math.cos(a), cy + r * math.sin(a))
    for i in range(n):
        p.poly([P(ang[i], r0 + 18), P(ang[i], R), P(ang[i + 1], R), P(ang[i + 1], r0 + 18)], paper[i % 2], line=False)
    whole = poly([P(a, R) for a in ang] + [P(a, r0 + 18) for a in reversed(ang)])
    with p.clip(whole):
        p.tube(smooth([(40, 160), (90, 120), (150, 110), (210, 90)], closed=False), "#6b4a2a", 4, width=1.5)
        for x, y in ((90, 120), (150, 110), (206, 90), (70, 140), (124, 104)):
            for k in range(5):
                a = math.radians(k * 72)
                p.circle(x + 5 * math.cos(a), y + 5 * math.sin(a), 4, "#e7718a", line=False)
            p.circle(x, y, 2.5, "#f2c94c", line=False)
    p.path(whole, "none", line="#a9714a")
    for a in ang:
        p.stroke(seg(*P(a, 10), *P(a, r0 + 22)), "#5e3a22", 5.5)
    for a in ang:
        p.stroke(seg(*P(a, 12), *P(a, r0 + 20)), "#9a6438", 3)
    for a in (ang[0], ang[-1]):
        p.tube(seg(*P(a, 6), *P(a, R + 2)), "#8a5530", 6)
    p.circle(cx, cy, 6, BRASS, width=2)
    p.stroke(smooth([(cx, cy), (cx + 4, cy + 18), (cx - 2, cy + 28)], closed=False), "#c8322e", 3)
    p.shape([(cx - 6, cy + 28, 0), (cx + 4, cy + 28, 0), (cx + 8, cy + 54, 0), (cx - 10, cy + 54, 0)], "#c8322e", t=.3, width=2)


# ---- bedding ----------------------------------------------------------------------------------------------------------
@A("pillow", "Pillow", word="pillow")
def pillow(p):
    p.shadow(128, 230, h=12)
    mid, light = "#dde3e8", "#fbfbf8"
    pts = [(20, 92, 0), (74, 104), (128, 100), (182, 102), (236, 88, 0), (226, 156), (238, 226, 0), (182, 214), (128, 218),
           (74, 216), (18, 228, 0), (30, 158)]
    d = p.shape(pts, mid, t=.9, line="#8d97a1")
    with p.clip(d):
        p.oval(122, 156, 96, 52, mix(mid, light, .55), line=False)
        p.oval(118, 150, 74, 38, light, line=False)
        p.oval(160, 190, 70, 20, shade(mid, -.06), line=False, opacity=.8)
    p.path(d, "none", line="#8d97a1")
    for a, b, c2 in (((24, 98), (58, 126), (46, 108)), ((230, 94), (200, 122), (210, 104)), ((22, 222), (56, 196), (44, 212)),
                     ((232, 220), (202, 196), (214, 210))):
        p.stroke(smooth([a, c2, b], closed=False), "#aab3bc", 2)


@A("duvet", "Duvet", word="duvet", note="a quilted duvet folded in three")
def duvet(p):
    p.shadow(128, 236, h=12)
    c = "#eef2f8"
    ln = "#8fa0b6"
    x, y, w, h, dx, dy = 24, 130, 178, 94, 32, 52
    fd, td, whole = soft_box(p, x, y, w, h, dx, dy, c, r=22, t=.7, line=ln, side="#d4dceb")
    for i in range(3):
        yy = y + i * h / 3
        p.path(rect_d(x, yy, w, h / 3, 15), c if i % 2 == 0 else "#e2e8f2", line=ln, width=2.4)
    Q = [(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)]
    with p.clip(td):
        for u in (.25, .5, .75):
            dashed(p, seg(*quad_pt(Q, u, 0), *quad_pt(Q, u, 1)), "#a7b6c9", 2, "5 4")
        dashed(p, seg(*quad_pt(Q, 0, .5), *quad_pt(Q, 1, .5)), "#a7b6c9", 2, "5 4")
    for i in range(3):
        yy = y + i * h / 3 + h / 6
        for u in (.25, .5, .75):
            p.circle(x + w * u, yy, 2, "#a7b6c9", line=False)
    with p.clip(whole):
        p.path(td, "none", line=ln, width=2.4)


@A("blanket", "Blanket", word="blanket")
def blanket(p):
    p.shadow(128, 236, h=12)
    with p.group("translate(0,18)"):
        c = "#b8383b"
        x, y, w, h, dx, dy = 26, 128, 170, 80, 34, 50
        fd, td, whole = soft_box(p, x, y, w, h, dx, dy, c, r=16, t=.6)
        Q = [(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)]
        plaid = shade(c, -.35)
        with p.clip(td):
            for u in (.15, .45, .75):
                p.path(quad_cell(Q, u, 0, u + .08, 1), plaid, line=False, opacity=.7)
            for v in (.2, .6):
                p.path(quad_cell(Q, 0, v, 1, v + .14), plaid, line=False, opacity=.6)
            for u in (.3, .6, .9):
                p.stroke(seg(*quad_pt(Q, u, 0), *quad_pt(Q, u, 1)), "#f2c94c", 1.6, .9)
        flap = smooth([(70, y, 0), (170, y, 0), (172, 160), (168, 194, 0), (72, 196, 0), (74, 170)], t=.5)
        with p.clip(fd):
            p.stroke(seg(x, y + 24, x + w, y + 24) + " " + seg(x, y + 50, x + w, y + 50), shade(c, -.3), 2)
        p.path(flap, c)
        with p.clip(flap):
            for xx in (86, 120, 154):
                p.rect(xx, y, 12, 100, plaid, line=False, opacity=.7)
            for yy in (150, 186):
                p.rect(60, yy, 120, 10, plaid, line=False, opacity=.6)
            for xx in (104, 138):
                p.stroke(seg(xx, y, xx, 220), "#f2c94c", 1.6, .9)
        p.path(flap, "none", line=outline(c))
        fringe(p, (74, 196), (168, 194), 16, 15, c, w=2.4)


@A("patchwork-quilt", "Patchwork quilt", word="quilt")
def patchwork_quilt(p):
    p.shadow(128, 240, h=10)
    cols = ["#d9534f", "#f2c94c", "#4a7cc0", "#3aa76d", "#e98bb0", "#f2ede0", "#7c5cbf", "#e8873a"]
    Q = [(14, 204), (226, 214), (214, 82), (52, 76)]
    A_, B_ = quad_pt(Q, .74, 0), quad_pt(Q, 1, .34)
    C = Q[1]
    ax, ay = A_; bx, by = B_
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    t = ((C[0] - ax) * (bx - ax) + (C[1] - ay) * (by - ay)) / L2
    fx, fy = ax + (bx - ax) * t, ay + (by - ay) * t
    C2 = (2 * fx - C[0], 2 * fy - C[1])
    p.path(poly([Q[0], A_, (A_[0], A_[1] + 10), (Q[0][0], Q[0][1] + 10)]), "#8a6a4a")
    p.path(poly([B_, Q[2], (Q[2][0] + 1, Q[2][1] + 4), (B_[0] + 1, B_[1] + 10)]), "#8a6a4a")
    top = poly([Q[0], A_, B_, Q[2], Q[3]])
    p.path(top, "#f2ede0")
    nu, nv = 6, 5
    with p.clip(top):
        for i in range(nu):
            for j in range(nv):
                c = cols[(i * 3 + j * 5) % len(cols)]
                p.path(quad_cell(Q, i / nu, j / nv, (i + 1) / nu, (j + 1) / nv), c, line=False)
                if (i + j) % 3 == 0:
                    cx, cy = quad_pt(Q, (i + .5) / nu, (j + .5) / nv)
                    p.path(regular_d(cx, cy, 7, 4), shade(c, .35), line=False)
        segs = [seg(*quad_pt(Q, i / nu, 0), *quad_pt(Q, i / nu, 1)) for i in range(1, nu)] + \
               [seg(*quad_pt(Q, 0, j / nv), *quad_pt(Q, 1, j / nv)) for j in range(1, nv)]
        dashed(p, " ".join(segs), "#ffffff", 1.6, "4 3", opacity=.9)
    p.path(top, "none", line="#6b5240")
    p.poly([A_, B_, C2], "#efe3c8", line="#8a6a4a")
    dashed(p, poly([quad_pt([A_, B_, C2, C2], .1, .15), quad_pt([A_, B_, C2, C2], .85, .15)], closed=False), "#c9b48c", 1.5, "4 3")