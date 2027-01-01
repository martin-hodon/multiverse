"""mm_clothing_0.py -- clothing (objects/clothing/...), first batch: everyday tops, coats, suits, trousers, dresses,
night and swim wear, underwear and accessories, then historical and regional garments. Garments lie flat, front view,
like a shop icon (or hang on an invisible body for draped things) -- no person; built from clothinglib."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, oval_d, regular_d, f
from householdlib import dashed, seg, dots_d, eo, fringe, rod
from furniturelib import ribbon_d
from clothinglib import (M, full, sym_d, both, sleeve_pts, sleeves, rib_q, top_half, top, neckline, trousers_half, skirt_half,
                         band, buttons, placket, zipper, stitch, pocket, collar, lapels, creases, stripes, checks, tartan, knit,
                         rib, dots, pants, reoutline, Mx, sheer, fur_d, fur_tufts, scallop_d, ruffle, silk, lace_band, resample,
                         CX, COTTON_W, LINEN, DENIM, DENIM_L, LEATHER, LEATHER_D, SUEDE, CAMEL, KHAKI, NAVY, BLACK,
                         CHARCOAL, BURGUNDY, FOREST, RED, YELLOW, GOLD, SILVER, WHITE, IVORY, CREAM, PINK, SKY, BTN)

G = "objects/clothing/"


# the lowest edge of each picture (its soft ground shadow sits just under it); 228 when not listed
BOTTOM = {"wedding-dress": 234, "t-shirt": 216, "shirt": 220, "dress-shirt": 220, "blouse": 212, "sweater": 214, "cardigan": 214, "hoodie": 212,
          "jacket": 210, "raincoat": 216, "fur-coat": 226, "waistcoat": 218, "shorts": 188, "lederhosen": 224, "skirt": 224,
          "nightdress": 230, "swimsuit": 222, "bikini": 214, "swimming-trunks": 190, "underpants": 184, "bra": 160, "corset": 200,
          "socks": 188, "gloves": 222, "mittens": 226, "scarf": 226, "bow-tie": 182, "belt": 212, "braces": 238,
          "handkerchief": 222, "nappy": 222, "uniform": 218, "loincloth": 226, "kilt": 210, "ruff": 186, "doublet": 192,
          "hose-breeches": 228, "flapper-dress": 236, "kimono": 230, "tabard": 226, "tie": 230}


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    reg = asset(G + id_, title, **meta)

    def wrap(fn):
        def draw(p):
            p.shadow(128, 150, y=min(BOTTOM.get(id_, 228) + 3, 240), h=9, opacity=.15)
            fn(p)
        reg(draw)
        return fn
    return wrap


def dk(c, k=-.22): return shade(c, k)


def hem_stitch(p, x0, x1, y, col, dip=0):
    stitch(p, smooth([(x0, y), ((x0 + x1) / 2, y + dip), (x1, y)], closed=False), col)


# ---- everyday tops ------------------------------------------------------------------------------------------------------
@A("t-shirt", "T-shirt", "clothes/t-shirt", "T-shirt")
def t_shirt(p):
    c = "#3f8fb0"
    g = top(p, c, neck=(19, 40, 5), shoulder=(60, 50), pit=(50, 100), hem=(55, 216), sleeve=(46, 28, 44), cuff_h=7)
    neckline(p, CX, 19, 40, 17, 5, dk(c, -.4), band=c, bw=6, body=g["body"])
    hem_stitch(p, 76, 180, 208, dk(c, -.35))
    creases(p, [[(96, 130), (104, 160), (100, 190)], [(160, 120), (152, 150)], [(78, 104), (92, 112)], [(178, 104), (166, 112)]], dk(c, -.18))


@A("shirt", "Shirt", "clothes/shirt", "shirt")
def shirt(p):
    c = "#7fa7d6"
    g = top(p, c, neck=(17, 40, 4), shoulder=(56, 50), pit=(48, 104), hem=(52, 212), sleeve=(104, 66, 28), cuff_h=15, hem_dip=8)
    for d in (g["body"],) + g["sleeves"]:
        checks(p, d, (20, 20, 240, 240), 5, "#ffffff", .35)
    reoutline(p, [(d, c) for d in (g["body"],) + g["sleeves"]])
    p.path(rect_d(111, 30, 34, 14, 4), dk(c, -.12))
    placket(p, CX, 48, 220, 12, c, n=6, r=3.4)
    pocket(p, "patch", 146, 96, 26, 28, c)
    collar(p, "point", CX, 42, 50, c, depth=26)


@A("dress-shirt", "Dress shirt with tie", "clothes/dress-shirt", "tie")
def dress_shirt(p):
    c = "#f4f6f8"
    g = top(p, c, neck=(17, 40, 4), shoulder=(56, 50), pit=(48, 104), hem=(52, 212), sleeve=(104, 66, 28), cuff_h=17, hem_dip=8)
    creases(p, [[(92, 130), (98, 170), (94, 200)], [(164, 130), (158, 170)]], "#c7ced6")
    p.path(rect_d(111, 30, 34, 14, 4), "#dde3e9")
    placket(p, CX, 48, 220, 12, c, n=6, r=3.2, stitch_=False)
    # cufflinks
    for P in (sleeve_pts(g["sh"], g["pit"], 104, 66, 28, cuff_h=17)[0], ):
        pass
    necktie(p, CX, 44, 150, 30, "#a8263a", stripe="#e2b444")
    collar(p, "point", CX, 42, 50, c, depth=26)
    p.path(knot_d(CX, 46), "#a8263a", width=2.4)


def knot_d(cx, y, w=16, h=16):
    return poly([(cx - w / 2, y - 2), (cx + w / 2, y - 2), (cx + w * .32, y + h), (cx - w * .32, y + h)])


def necktie(p, cx, y, L, w, fill, stripe=None, knot=True):
    """a necktie hanging from its knot at (cx, y): the blade widens to w and ends in a point L below"""
    bl = poly([(cx - 5, y + 14), (cx + 5, y + 14), (cx + w / 2, y + L - w * .55), (cx, y + L), (cx - w / 2, y + L - w * .55)])
    d = p.path(bl, fill)
    if stripe:
        stripes(p, d, (cx - w, y, cx + w, y + L), 3.5, 9, stripe, -38)
        p.path(d, "none")
    p.stroke(seg(cx + 3, y + 22, cx + w * .32, y + L - w * .7), shade(fill, .3), 2, .6)
    if knot:
        p.path(knot_d(cx, y), fill, width=2.4)
    return d


@A("blouse", "Blouse", word="blouse", note="frilled front and collar, puffed sleeves gathered at the cuff")
def blouse(p):
    c = "#f3cdd5"
    g = top(p, c, neck=(18, 42, 4), shoulder=(52, 52), pit=(46, 102), hem=(50, 206), waist=(44, 160), sleeve=(98, 64, 22),
            cuff_h=12, flare=1.45, bend=.05, hem_dip=6)
    for s in g["sleeves"]:
        silk(p, s, [[(70, 70), (40, 150)], [(186, 70), (216, 150)]], WHITE, 6, .3)
    creases(p, [[(66, 120), (52, 150)], [(190, 120), (204, 150)], [(84, 130), (88, 180)], [(172, 130), (168, 180)]], dk(c, -.2))
    neckline(p, CX, 18, 42, 14, 4, dk(c, -.35))
    ruffle(p, [(CX - 24, 44), (CX - 10, 58), (CX, 60), (CX + 10, 58), (CX + 24, 44)], 10, shade(c, .3))
    for s in (-1, 1):
        ruffle(p, [(CX + s * 7, 64), (CX + s * 9, 110), (CX + s * 8, 150)], 12, shade(c, .25))
    buttons(p, [(CX, 70 + 20 * i) for i in range(6)], 3, "#ffffff", holes=False)


@A("sweater", "Jumper", "clothes/sweater", "pullover", note="knitted pullover, crew neck, ribbed cuffs and hem")
def sweater(p):
    c = "#a63a44"
    g = top(p, c, neck=(20, 40, 5), shoulder=(60, 52), pit=(52, 104), hem=(54, 206), sleeve=(104, 68, 30), cuff_h=16,
            cuff_rib=True)
    knit(p, g["body"], None, dk(c, -.3), row=11, wid=11)
    for s in g["sleeves"]:
        knit(p, s, None, dk(c, -.3), row=11, wid=11)
    hem = p.path(rect_d(72, 196, 112, 18, 4), c)
    rib(p, hem, 72, 184, 196, 214, 5, dk(c, -.35))
    # a cable down the front
    for x in (106, 150):
        d = "".join("M%s,%s q7,6 0,12 q-7,6 0,12" % (f(x), f(y)) for y in range(64, 190, 24))
        p.stroke(d, dk(c, -.35), 5, .5); p.stroke(d, shade(c, .2), 2.4, .7)
    nd = neckline(p, CX, 20, 40, 16, 5, dk(c, -.45), band=c, bw=9)
    p.stroke(nd, dk(c, -.35), 1, .6)


@A("cardigan", "Cardigan", word="cardigan", note="V-neck, buttoned front bands, ribbed cuffs and pockets")
def cardigan(p):
    c = "#d8b56a"
    g = top(p, c, neck=(18, 40, 5), shoulder=(58, 52), pit=(50, 104), hem=(54, 210), sleeve=(102, 68, 28), cuff_h=15,
            cuff_rib=True)
    knit(p, g["body"], None, dk(c, -.3), row=11, wid=11)
    for s in g["sleeves"]:
        knit(p, s, None, dk(c, -.3), row=11, wid=11)
    p.path(poly([(CX - 18, 40), (CX + 18, 40), (CX + 2, 110), (CX - 2, 110)]), "#6b5838")
    # front bands
    for s in (-1, 1):
        d = p.path(poly([(CX + s * 18, 38), (CX + s * 26, 40), (CX + s * 8, 112), (CX + s * 8, 214), (CX, 214), (CX, 112)]), c)
        rib(p, d, 90, 170, 30, 220, 3, dk(c, -.35))
    hem = p.path(rect_d(74, 200, 108, 14, 4), c)
    rib(p, hem, 74, 182, 200, 214, 4.5, dk(c, -.35))
    p.stroke(seg(CX, 112, CX, 214), outline(c), 2)
    for x in (82, 146):
        d = p.path(rect_d(x, 150, 28, 30, 3), c)
        rib(p, d, x, x + 28, 150, 156, 2.5, dk(c, -.3)); p.stroke(seg(x + 1, 156, x + 27, 156), dk(c, -.3), 1.2)
    buttons(p, [(CX - 4, 118 + 18 * i) for i in range(5)], 4, "#7a5a32")


@A("hoodie", "Hoodie", "clothes/hoodie", "sweatshirt", note="hood behind the neck, drawstrings, kangaroo pocket")
def hoodie(p):
    c = "#8d949c"
    g = top(p, c, neck=(20, 52, 5), shoulder=(60, 60), pit=(52, 108), hem=(54, 208), sleeve=(98, 68, 28), cuff_h=15,
            cuff_rib=True)
    # the hood lies behind the neck: its outer shell, then the lined opening
    hood = sym_d([(0, 16), (26, 18), (42, 36), (44, 58, 0), (0, 74)], t=.9)
    p.path(hood, c)
    p.path(sym_d([(0, 32), (18, 34), (28, 52), (22, 64, 0), (0, 72)], t=.9), dk(c, -.3))
    p.path(sym_d([(0, 62), (22, 52, 0), (34, 58), (24, 74), (0, 80)], t=.9), shade(c, .06))
    hem = p.path(rect_d(74, 194, 108, 18, 4), c)
    rib(p, hem, 74, 182, 194, 212, 5, dk(c, -.3))
    kp = p.path(poly([(92, 146), (164, 146), (178, 192, 0), (78, 192, 0)]), c)
    stitch(p, poly([(95, 149), (161, 149), (174, 189), (82, 189)]), dk(c, -.3))
    for s in (-1, 1):
        p.stroke(seg(CX + s * 36, 146, CX + s * 50, 190), outline(c), 2)
        p.tube(smooth([(CX + s * 10, 74), (CX + s * 12, 100), (CX + s * 9, 124)], closed=False), WHITE, 3.5, width=1.6)
        p.oval(CX + s * 9, 126, 2.4, 4, "#c9ced4", width=1.4)


@A("jacket", "Jacket", word="jacket", note="zipped bomber: ribbed collar, cuffs and hem, slanted pockets, satin sheen")
def jacket(p):
    c = "#556b3e"
    g = top(p, c, neck=(18, 42, 4), shoulder=(60, 52), pit=(52, 104), hem=(58, 196), sleeve=(98, 66, 30), cuff_h=16,
            cuff_rib=True, cuff_fill="#3a3c40", flare=1.15)
    for d in (g["body"],) + g["sleeves"]:
        silk(p, d, [[(96, 60), (90, 120), (96, 180)], [(52, 90), (40, 140)], [(204, 90), (216, 140)]], WHITE, 6, .2)
    hem = p.path(rect_d(70, 190, 116, 20, 5), "#3a3c40")
    rib(p, hem, 70, 186, 190, 210, 4.5, "#202226")
    p.path(sym_d([(0, 40), (22, 36, 0), (28, 44, 0), (8, 54, 0), (0, 54)], t=.5), "#3a3c40")
    rib(p, sym_d([(0, 40), (22, 36, 0), (28, 44, 0), (8, 54, 0), (0, 54)], t=.5), 100, 156, 34, 56, 4, "#202226")
    zipper(p, CX, 52, 190, "#2e3328", SILVER)
    for s in (-1, 1):
        x = CX + s * 34
        p.path(poly([(x - 4 * s, 124), (x, 122), (x + 18 * s, 158), (x + 14 * s, 160)]), dk(c, -.25), width=2)
    p.rect(156, 80, 18, 6, dk(c, -.25), r=1, width=1.6)


def long_coat(p, c, hem_y=226, hem_w=62, neck=(18, 32, 4), shoulder=(58, 44), pit=(50, 96), sleeve=(104, 70, 30), waist=None,
              cuff_h=0, cuff_fill=None):
    return top(p, c, neck=neck, shoulder=shoulder, pit=pit, hem=(hem_w, hem_y), waist=waist or (48, 140), sleeve=sleeve,
               cuff_h=cuff_h, cuff_fill=cuff_fill)


@A("coat", "Coat", word="coat", note="knee-length wool overcoat, notch lapels, flap pockets")
def coat(p):
    c = "#5d6268"
    g = long_coat(p, c, hem_w=64)
    tweed = dk(c, -.18)
    for d in (g["body"],) + g["sleeves"]:
        stripes(p, d, (0, 0, 256, 256), 1.1, 3.4, tweed, 45, .45)
    p.path(poly([(CX - 18, 32), (CX + 18, 32), (CX, 104)]), "#9a3a3a")
    p.stroke(seg(CX + 4, 100, CX + 4, 226), outline(c), 2.2)
    lapels(p, CX, 34, 18, 104, 24, shade(c, .05))
    buttons(p, [(CX - 4, 114 + 30 * i) for i in range(3)], 5, "#2b2b2e")
    for x in (80, 152):
        pocket(p, "flap", x, 154, 26, 10, c)
    pocket(p, "welt", 150, 86, 22, 4, c)
    with p.clip(g["body"]):
        stitch(p, smooth([(68, 220), (128, 222), (190, 220)], closed=False), dk(c, -.3))


@A("trench-coat", "Trench coat", "clothes/trench-coat", "raincoat", note="double-breasted, belted, epaulettes, storm flap")
def trench_coat(p):
    c = "#c9a876"
    g = long_coat(p, c, hem_w=66, waist=(46, 138))
    for s in g["sleeves"]:
        # cuff straps
        pass
    pts, _ = sleeve_pts(g["sh"], g["pit"], 104, 70, 30)
    for P in (pts, M(pts)):
        a, b = P[2], P[3]
        k = .82
        q = [(a[0] + (P[0][0] - a[0]) * .14, a[1] + (P[0][1] - a[1]) * .14), (b[0] + (P[5][0] - b[0]) * .14, b[1] + (P[5][1] - b[1]) * .14)]
        p.tube(seg(*q[0], *q[1]), dk(c, -.08), 7, width=2)
    p.path(poly([(CX - 18, 32), (CX + 18, 32), (CX, 96)]), "#8a6a4a")
    # storm flap on the right shoulder
    p.path(poly([(CX + 8, 46), (CX + 50, 46), (CX + 52, 84), (CX + 14, 92)]), shade(c, .04), width=2.2)
    lapels(p, CX, 34, 18, 96, 28, shade(c, .06))
    for s in (-1, 1):
        p.rect(CX + s * 46 - 9, 40 + (s < 0) * 2, 18, 8, shade(c, .04), r=2, width=2)
    p.stroke(seg(CX + 18, 96, CX + 18, 226), outline(c), 2.2)
    buttons(p, [(CX + s * 13, y) for y in (108, 158, 186) for s in (-1, 1)], 4.4, "#5a4632")
    band(p, [(66, 136), (128, 140), (190, 136)], 12, shade(c, -.06), t=.8)
    p.rect(117, 130, 20, 18, "none", r=2, width=2.6)
    p.rect(117, 130, 20, 18, "none", line=GOLD, width=1.4, r=2)
    p.tube(smooth([(138, 138), (148, 150), (146, 170)], closed=False), shade(c, -.06), 9, width=2)
    for s in (-1, 1):
        p.path(poly([(CX + s * 30, 160), (CX + s * 36, 158), (CX + s * 50, 192), (CX + s * 44, 194)]), dk(c, -.12), width=2)
    stitch(p, smooth([(66, 220), (128, 228), (190, 220)], closed=False), dk(c, -.35))


@A("raincoat", "Raincoat", word="raincoat", note="yellow oilskin: hood, press studs, storm flaps, a wet sheen")
def raincoat(p):
    c = "#f2c230"
    hood = sym_d([(0, 10), (28, 12), (44, 30), (46, 56, 0), (0, 66)], t=.9)
    p.path(hood, c)
    silk(p, hood, [[(CX - 30, 22), (CX - 40, 50)], [(CX + 18, 14), (CX + 30, 22)]], WHITE, 6, .4)
    p.path(sym_d([(0, 24), (20, 26), (32, 44), (24, 58, 0), (0, 62)], t=.9), dk(c, -.3))
    g = long_coat(p, c, hem_y=214, hem_w=64, neck=(20, 44, 4), shoulder=(60, 54), pit=(52, 104), sleeve=(96, 68, 32),
                  waist=(54, 150), cuff_h=10)
    silk(p, g["body"], [[(100, 60), (92, 120), (98, 210)], [(156, 70), (160, 120)]], WHITE, 7, .4)
    silk(p, g["sleeves"][0], [[(200, 110), (216, 170)]], WHITE, 7, .4)
    silk(p, g["sleeves"][1], [[(56, 110), (40, 170)]], WHITE, 7, .4)
    p.path(rect_d(CX - 9, 60, 18, 156, (2, 2, 4, 4)), shade(c, .04), width=2.2)
    for y in (76, 106, 136, 166, 196):
        p.circle(CX, y, 3.6, SILVER, width=1.6)
    for x in (78, 152):
        pocket(p, "flap", x, 150, 28, 30, c)
    p.path(sym_d([(0, 58), (22, 48, 0), (32, 56), (20, 68), (0, 64)], t=.8), c)


def raincoat(p):
    c = "#f2c230"
    g = long_coat(p, c, hem_y=214, hem_w=64, neck=(20, 44, 4), shoulder=(60, 54), pit=(52, 104), sleeve=(96, 68, 32),
                  waist=(54, 150), cuff_h=10)
    hood = sym_d([(0, 10), (28, 12), (44, 30), (46, 56, 0), (0, 66)], t=.9)
    p.path(hood, c)
    p.path(sym_d([(0, 24), (20, 26), (32, 44), (24, 58, 0), (0, 62)], t=.9), dk(c, -.3))
    p.path(g["body"], "none")
    for d in (g["body"], hood) + g["sleeves"]:
        silk(p, d, [[(100, 20), (92, 100), (98, 200)], [(56, 110), (40, 170)], [(200, 110), (216, 170)], [(150, 70), (156, 120)]],
             WHITE, 7, .4)
    p.path(rect_d(CX - 9, 60, 18, 156, (2, 2, 4, 4)), shade(c, .04), width=2.2)
    for y in (76, 106, 136, 166, 196):
        p.circle(CX, y, 3.6, SILVER, width=1.6)
    for x in (78, 152):
        pocket(p, "flap", x, 150, 28, 30, c)
    p.path(sym_d([(0, 58), (22, 48, 0), (32, 56), (20, 68), (0, 64)], t=.8), c)


@A("fur-coat", "Fur coat", word="fur coat", note="long fur coat with a deep shawl collar and fur cuffs")
def fur_coat(p):
    c = "#8a5b3a"
    g = long_coat(p, c, hem_y=222, hem_w=70, neck=(18, 34, 4), shoulder=(58, 46), pit=(52, 98), sleeve=(98, 70, 36), waist=(52, 140))
    for d in (g["body"],) + g["sleeves"]:
        fur_tufts(p, d, None, dk(c, -.3), n=40 if d == g["body"] else 16, L=9, seed=len(d))
        fur_tufts(p, d, None, shade(c, .25), n=25 if d == g["body"] else 10, L=7, seed=3)
    # ragged hem and front
    p.path(fur_d([(56, 222), (128, 226), (200, 222)], 12, 4, seed=2), c, line=dk(c, -.45))
    p.path(fur_d([(CX + 2, 96), (CX + 4, 160), (CX + 4, 222)], 10, 3, seed=4), shade(c, .06), line=dk(c, -.45))
    for P in (sleeve_pts(g["sh"], g["pit"], 98, 70, 36)[0], M(sleeve_pts(g["sh"], g["pit"], 98, 70, 36)[0])):
        p.path(fur_d([P[2][:2], P[3][:2]], 14, 4, seed=int(P[2][0])), shade(c, .08), line=dk(c, -.45))
    for s in (-1, 1):
        p.path(fur_d([(CX + s * 20, 30), (CX + s * 40, 56), (CX + s * 30, 86), (CX + s * 4, 106)], 26, 5, seed=7 + s), shade(c, .12),
               line=dk(c, -.45))
    buttons(p, [(CX - 6, 120), (CX - 6, 150)], 5, "#3b2a1e", holes=False)


# ---- suits and trousers -------------------------------------------------------------------------------------------------
def small_jacket(p, c, lapel=None, shawl=False, hem=134, buttons_=2, pinstripe=None, pockets=True, shirt=WHITE, inside=None):
    """a jacket worn over trousers (the upper part of a suit): shoulders at y 28, hem at `hem`"""
    g = top(p, c, neck=(13, 24, 3), shoulder=(44, 30), pit=(37, 70), hem=(44, hem), waist=(36, 100), sleeve=(80, 77, 22), cuff_h=0)
    if pinstripe:
        for d in (g["body"],) + g["sleeves"]:
            stripes(p, d, (0, 0, 256, 256), 1, 6, pinstripe, 90, .6)
        reoutline(p, [(d, c) for d in (g["body"],) + g["sleeves"]])
    p.path(poly([(CX - 13, 24), (CX + 13, 24), (CX, 86)]), shirt)
    p.stroke(seg(CX + 3, 86, CX + 3, hem), outline(c), 2)
    lapels(p, CX, 25, 13, 86, 18, lapel or shade(c, .06), shawl=shawl)
    buttons(p, [(CX - 2, 94 + 14 * i) for i in range(buttons_)], 3.8, dk(c, -.5) if c != BLACK else "#1a1a1c")
    if pockets:
        for x in (CX - 38, CX + 16):
            p.path(rect_d(x, 112, 22, 5, 1.5), dk(c, -.2), width=1.8)
        p.path(rect_d(CX + 16, 64, 16, 4, 1), dk(c, -.2), width=1.6)
    return g


def suit_trousers(p, c, stripe=None, pin=None):
    g = pants(p, c, waist=(32, 116), hip=(36, 140), crotch=(3, 162), hem_out=(34, 230), hem_in=(5, 230), band_h=0, fly=False)
    if pin:
        stripes(p, g["body"], (0, 100, 256, 256), 1, 6, pin, 90, .6)
        p.path(g["body"], "none", line=outline(c))
    if stripe:
        for s in (-1, 1):
            p.path(poly([(CX + s * 35, 140), (CX + s * 32, 140), (CX + s * 31, 230), (CX + s * 34.5, 230)]), stripe, line=False)
    return g


@A("suit", "Suit", "clothes/suit-jacket", "suit", note="single-breasted pinstripe jacket and trousers, on an invisible body")
def suit(p):
    c = "#3c4658"
    suit_trousers(p, c, pin="#8d97ab")
    small_jacket(p, c, pinstripe="#8d97ab")
    p.path(knot_d(CX, 26, 10, 9), "#5a7fb5", width=2)
    p.path(poly([(CX - 3, 34), (CX + 3, 34), (CX + 7, 76), (CX, 84), (CX - 7, 76)]), "#5a7fb5", width=2)
    p.path(poly([(CX + 20, 62), (CX + 24, 56), (CX + 28, 62)]), WHITE, width=1.4)


@A("tuxedo", "Dinner jacket", word="dinner jacket", note="black tie: satin shawl lapels, bow tie, braided trousers")
def tuxedo(p):
    c = "#26282d"
    suit_trousers(p, c, stripe="#45474e")
    small_jacket(p, c, lapel="#3d3f46", shawl=True, buttons_=1, pockets=False)
    for d in ([(CX + 14, 26), (CX + 22, 60), (CX + 6, 84)], [(CX - 14, 26), (CX - 22, 60), (CX - 6, 84)]):
        p.stroke(smooth(d, closed=False), WHITE, 3, .25)
    for y in (46, 58, 70):
        p.circle(CX, y, 1.8, "#26282d", line=False)
    bowtie(p, CX, 30, 34, 12, "#1d1e22")
    p.path(rect_d(CX - 38, 112, 22, 4, 1.5), "#3d3f46", width=1.6)


def bowtie(p, cx, cy, w, h, fill):
    for s in (-1, 1):
        p.path(smooth([(cx, cy - 2, 0), (cx + s * w * .45, cy - h / 2 - 1), (cx + s * w / 2, cy, 0), (cx + s * w * .45, cy + h / 2 + 1),
                       (cx, cy + 2, 0)], t=.7), fill, width=2)
        p.stroke(smooth([(cx + s * 4, cy - 1), (cx + s * w * .3, cy - 2), (cx + s * w * .42, cy)], closed=False), shade(fill, .35), 1.2, .6)
    p.rect(cx - w * .12, cy - h * .38, w * .24, h * .76, shade(fill, -.1), r=2, width=2)


@A("waistcoat", "Waistcoat", "clothes/waistcoat", "waistcoat", note="buttoned vest with welt pockets and a watch chain")
def waistcoat(p):
    c = "#6c2c36"
    back = "#bcae96"
    body = sym_d([(0, 28), (20, 30, 0), (44, 40, 0), (52, 50), (48, 104, 0), (58, 120), (62, 196, 0), (30, 206), (0, 218, 0)], t=.7)
    p.path(body, back)
    fr = sym_d([(0, 112, 0), (20, 30, 0), (34, 34, 0), (40, 64), (48, 104, 0), (56, 122), (60, 192, 0), (28, 204), (4, 218, 0)], t=.6)
    p.path(fr, c)
    tweed = dk(c, -.15)
    stripes(p, fr, (0, 0, 256, 256), 1.1, 3.4, tweed, 45, .35); stripes(p, fr, (0, 0, 256, 256), 1.1, 3.4, tweed, -45, .35)
    p.path(fr, "none", line=outline(c))
    p.stroke(seg(CX, 112, CX, 218), outline(c), 2.2)
    buttons(p, [(CX - 1, 122 + 17 * i) for i in range(5)], 4, GOLD, holes=False)
    for s in (-1, 1):
        p.path(poly([(CX + s * 22, 150), (CX + s * 46, 148), (CX + s * 46, 153), (CX + s * 22, 155)]), dk(c, -.25), width=1.8)
        p.path(poly([(CX + s * 24, 104), (CX + s * 44, 100), (CX + s * 44, 105), (CX + s * 24, 109)]), dk(c, -.25), width=1.8)
    chain = smooth([(CX + 2, 156), (CX + 14, 172), (CX + 34, 151)], closed=False)
    dashed(p, chain, "#8a6a1f", 4, "1 3"); dashed(p, chain, GOLD, 2.6, "2 2")
    p.stroke(seg(CX - 2, 140, CX - 22, 156), GOLD, 2.4)


@A("trousers", "Trousers", "clothes/trousers", "trousers", note="pleated wool trousers with pressed creases, belt loops")
def trousers(p):
    c = "#7c838c"
    g = pants(p, c, waist=(46, 22), hip=(52, 70), crotch=(4, 104), hem_out=(48, 232), hem_in=(8, 232), band_h=14, loops=3)
    for s in (-1, 1):
        pocket(p, "jean", CX + s * 30 - (s < 0) * 0, 36, s * 18, 30, c)
        p.stroke(seg(CX + s * 22, 36, CX + s * 23, 60), shade(c, -.2), 1.4, .8)
    p.circle(CX + 6, 29, 2.6, "#3a3c40", line=False)
    creases(p, [[(92, 200), (86, 214)], [(166, 200), (172, 214)]], dk(c, -.2))


@A("jeans", "Jeans", "clothes/jeans", "jeans", note="blue denim: orange top stitching, coin pocket, copper rivets")
def jeans(p):
    c = DENIM
    g = pants(p, c, waist=(46, 22), hip=(52, 70), crotch=(4, 104), hem_out=(48, 232), hem_in=(10, 232), band_h=14, loops=3,
              crease=False)
    stripes(p, g["body"], (0, 0, 256, 256), 1, 3, shade(c, -.12), 60, .6)
    for s in (-1, 1):
        silk(p, g["body"], [[(CX + s * 30, 60), (CX + s * 28, 110), (CX + s * 32, 160)], [(CX + s * 28, 190), (CX + s * 30, 220)]], DENIM_L, 12, .3)
    p.path(g["body"], "none")
    p.path(g["band"], "none")
    orange = "#e2973a"
    stitch(p, seg(84, 32, 172, 32), orange); stitch(p, smooth([(CX + 10, 38), (CX + 10, 82), (CX + 1, 94)], closed=False), orange)
    for s in (-1, 1):
        pocket(p, "jean", CX + s * 26, 36, s * 22, 30, c, stitch_col=orange)
        p.circle(CX + s * 26, 39, 2.2, "#c07a3d", width=1.2)
        stitch(p, seg(CX + s * 22, 225, CX + s * 46, 225), orange)
    p.path(rect_d(150, 40, 14, 14, (0, 0, 3, 3)), c, width=1.6); stitch(p, seg(151, 43, 163, 43), orange)
    p.circle(CX + 6, 29, 3.2, "#b8875a", width=1.4)
    creases(p, [[(86, 104), (100, 110)], [(170, 104), (156, 110)], [(84, 200), (98, 204)], [(172, 200), (158, 204)]], dk(c, -.3))


@A("shorts", "Shorts", "clothes/shorts", "shorts", note="chino shorts with turned-up hems")
def shorts(p):
    c = "#cdbb8c"
    g = pants(p, c, waist=(54, 62), hip=(60, 96), crotch=(5, 130), hem_out=(66, 182), hem_in=(12, 184), band_h=14, loops=3, crease=False)
    for s in (-1, 1):
        p.path(poly([(CX + s * 12, 174), (CX + s * 66, 172), (CX + s * 68, 186), (CX + s * 12, 188)]), shade(c, -.05), width=2.4)
        pocket(p, "jean", CX + s * 36, 76, s * 22, 30, c)
    p.circle(CX + 6, 69, 2.6, "#6b5838", line=False)
    creases(p, [[(98, 150), (90, 170)], [(158, 150), (166, 170)]], dk(c, -.2))


@A("lederhosen", "Lederhosen", word="traditional costume", note="Alpine leather shorts with a drop front and braces with a breast bar")
def lederhosen(p):
    c, cl = "#7a5232", "#a8794e"
    for s in (-1, 1):
        p.path(ribbon_d([(CX + s * 40, 110), (CX + s * 34, 60), (CX + s * 30, 14)], 14), c)
    pt = pants(p, c, waist=(52, 104), hip=(58, 132), crotch=(5, 162), hem_out=(62, 222), hem_in=(14, 224), band_h=12, fly=False, crease=False)
    fall = p.path(rect_d(CX - 30, 118, 60, 40, (2, 2, 8, 8)), shade(c, .04), width=2.4)
    stitch(p, rect_d(CX - 26, 122, 52, 32, (1, 1, 6, 6)), "#e6d3a6")
    p.path(smooth([(CX - 18, 128), (CX - 8, 122), (CX, 132), (CX + 8, 122), (CX + 18, 128), (CX, 148)]), "none", line="#dfe8c2", width=1.6)
    for s in (-1, 1):
        stitch(p, seg(CX + s * 14, 216, CX + s * 60, 214), "#e6d3a6")
        p.circle(CX + s * 34, 122, 3.6, "#e8dcc2", width=1.6)
        p.circle(CX + s * 34, 152, 3.6, "#e8dcc2", width=1.6)
        p.stroke(seg(CX + s * 48, 110, CX + s * 34, 60), "#e6d3a6", 1.2, .7)
    # the breast bar with a light embroidered sprig
    bar = p.path(rect_d(CX - 40, 44, 80, 22, 4), cl, width=2.4)
    stitch(p, rect_d(CX - 36, 47, 72, 16, 3), "#5e3a20")
    for k in (-18, 0, 18):
        p.stroke(regular_star(CX + k, 55, 5), "#f0ead8", 1.6)
    p.path(pt["body"], "none")
    creases(p, [[(86, 180), (80, 200)], [(170, 180), (176, 200)]], dk(c, -.25))


def regular_star(x, y, r, n=6):
    return "".join("M%s,%s L%s,%s" % (f(x), f(y), f(x + r * math.cos(2 * math.pi * i / n)), f(y + r * math.sin(2 * math.pi * i / n))) for i in range(n))


@A("overalls", "Overalls", word="overalls", note="bib and brace: denim with a bib pocket and buckled straps")
def overalls(p):
    c = "#5b7fb0"
    for s in (-1, 1):
        p.path(ribbon_d([(CX + s * 28, 62), (CX + s * 40, 34), (CX + s * 52, 12)], 14), shade(c, -.06))
    g = pants(p, c, waist=(46, 104), hip=(50, 126), crotch=(4, 156), hem_out=(46, 232), hem_in=(10, 232), band_h=0, fly=False, crease=False)
    bib = p.path(poly([(CX - 34, 56), (CX + 34, 56), (CX + 38, 112), (CX - 38, 112)]), c)
    stitch(p, poly([(CX - 30, 60), (CX + 30, 60), (CX + 34, 108), (CX - 34, 108)]), "#e2973a")
    pocket(p, "jeanpatch", CX - 16, 68, 32, 30, c, stitch_col="#e2973a")
    p.rect(CX - 46, 108, 92, 10, c, r=2, width=2.4)
    for s in (-1, 1):
        p.rect(CX + s * 28 - 7, 50, 14, 12, GOLD, r=3, width=2)
        p.circle(CX + s * 28, 56, 2.5, "#8a6a1f", line=False)
        p.circle(CX + s * 46, 114, 3.6, GOLD, width=1.6)
        pocket(p, "jean", CX + s * 28, 118, s * 18, 26, c, stitch_col="#e2973a")
        stitch(p, seg(CX + s * 12, 224, CX + s * 44, 224), "#e2973a")
    p.path(poly([(CX + 34, 150), (CX + 46, 150), (CX + 46, 176), (CX + 34, 176)]), c, width=2)
    creases(p, [[(92, 180), (88, 200)], [(164, 180), (168, 200)]], dk(c, -.25))


# ---- skirts and dresses -------------------------------------------------------------------------------------------------
@A("skirt", "Skirt", "clothes/a-line-skirt", "skirt", note="A-line skirt with a waistband and a side button")
def skirt(p):
    c = "#3f6db0"
    d = p.path(sym_d(skirt_half((42, 44), (90, 214), (54, 90), 10), t=.8), c)
    for x0, x1 in ((110, 96), (146, 160), (82, 60), (174, 196), (128, 128)):
        p.stroke(seg(x0, 70, x1, 218), shade(c, -.18), 1.6, .7)
    silk(p, d, [[(100, 60), (84, 220)], [(160, 60), (178, 220)]], WHITE, 8, .15)
    p.rect(CX - 43, 36, 86, 14, shade(c, -.06), r=2, width=2.4)
    p.circle(CX + 36, 43, 3.4, BTN, width=1.6)
    stitch(p, smooth([(42, 206), (128, 216), (214, 206)], closed=False), dk(c, -.35))


@A("dress", "Dress", "clothes/dress", "dress", note="summer sundress: thin straps, fitted bodice, flared polka-dot skirt")
def dress(p):
    c = "#e6614f"
    for s in (-1, 1):
        p.stroke(seg(CX + s * 20, 64, CX + s * 28, 30), outline(c), 6); p.stroke(seg(CX + s * 20, 64, CX + s * 28, 30), c, 3)
    body = sym_d([(0, 70), (14, 58), (32, 60, 0), (36, 96), (32, 122, 0), (56, 168), (84, 222, 0), (44, 228), (0, 230)], t=.8)
    d = p.path(body, c)
    dots(p, d, (40, 40, 220, 236), 18, 3.4, WHITE)
    p.path(d, "none")
    p.path(sym_d([(0, 118), (32, 118, 0), (33, 126, 0), (0, 126)], t=.5), shade(c, -.1), width=2)
    for x0, x1 in ((112, 96), (144, 160), (96, 62), (160, 194)):
        p.stroke(seg(x0, 132, x1, 224), shade(c, -.22), 1.6, .7)
    bowtie(p, CX, 122, 22, 10, shade(c, -.1))


@A("evening-gown", "Evening gown", word="evening gown", note="floor-length satin gown: V neck, thin straps, fitted to the knee, flared hem")
def evening_gown(p):
    c = "#1f6b5a"
    for s_ in (-1, 1):
        p.stroke(seg(CX + s_ * 16, 54, CX + s_ * 22, 20), outline(c), 5); p.stroke(seg(CX + s_ * 16, 54, CX + s_ * 22, 20), c, 2.4)
    half = [(0, 70, 0), (14, 50), (26, 52, 0), (28, 80), (20, 108), (30, 140), (24, 176), (40, 206), (70, 232, 0), (0, 232)]
    d = p.path(sym_d(half, t=.85), c)
    silk(p, d, [[(CX - 14, 60), (CX - 10, 110), (CX - 16, 160), (CX - 30, 232)], [(CX + 20, 66), (CX + 18, 104), (CX + 24, 150)],
                [(CX + 8, 180), (CX + 30, 232)]], WHITE, 7, .28)
    creases(p, [[(CX - 4, 176), (CX - 20, 230)], [(CX + 10, 186), (CX + 40, 230)], [(CX - 16, 190), (CX - 50, 230)],
                [(CX + 2, 188), (CX + 6, 230)]], dk(c, -.25))
    p.stroke(smooth([(CX - 20, 108), (CX, 113), (CX + 20, 108)], closed=False), dk(c, -.25), 1.6, .8)
    p.path(regular_d(CX + 12, 108, 7, 6), "#e6e9ee", width=1.6)
    p.circle(CX + 12, 108, 2.4, "#a7d3e6", line=False)


@A("wedding-dress", "Wedding dress", word="wedding", note="white gown with a long veil, lace bodice and a full skirt, on an invisible body")
def wedding_dress(p):
    c = "#fbfbf8"
    veil = sym_d([(0, 10), (16, 12), (40, 50), (68, 140), (86, 222, 0), (0, 228)], t=.9)
    p.path(veil, "#eef2f6", line="#b7c2cc", opacity=.85)
    body = sym_d([(0, 54), (16, 46), (28, 50, 0), (30, 88), (24, 112, 0), (60, 160), (92, 230, 0), (40, 232), (0, 232)], t=.85)
    d = p.path(body, c, line="#9aa5b0")
    bod = sym_d([(0, 54), (16, 46), (28, 50, 0), (30, 88), (24, 112, 0), (0, 116)], t=.85)
    with p.clip(bod):
        dots(p, bod, (90, 40, 170, 120), 7, 1.6, "#d3d9e0")
    for s in (-1, 1):
        lace_band(p, [(CX + s * 2, 56), (CX + s * 14, 48), (CX + s * 28, 52)], "#e3e8ee", 3)
    p.path(sym_d([(0, 108), (25, 108, 0), (24, 116, 0), (0, 118)], t=.5), "#eaeef2", line="#9aa5b0", width=2)
    for x0, x1 in ((118, 104), (138, 152), (104, 66), (152, 190), (128, 128)):
        p.stroke(seg(x0, 124, x1, 226), "#c9d1da", 1.6, .8)
    lace_band(p, [(40, 228), (128, 234), (216, 228)], "#e3e8ee", 5)
    p.path(veil, "none", line="#b7c2cc")
    for x in (-10, 0, 10):
        p.circle(CX + x, 14, 2.6, "#f2e6c8", line="#b8a77a", width=1.2)


@A("dirndl", "Dirndl", word="traditional costume", note="Alpine dress: laced bodice over a puff-sleeved blouse, full skirt and apron")
def dirndl(p):
    c, sk, ap = "#2f6a4f", "#b23a3a", "#f0d7a8"
    sl = sleeves(p, (CX + 36, 46), (CX + 30, 74), 26, 30, 30, WHITE, flare=1.5)
    blouse_ = sym_d([(0, 52), (20, 38, 0), (38, 44, 0), (30, 80, 0), (0, 82)], t=.7)
    p.path(blouse_, WHITE, line="#8d97a3")
    skirt_ = p.path(sym_d(skirt_half((32, 112), (86, 230), (54, 160), 6), t=.8), sk)
    for x0, x1 in ((106, 80), (150, 176), (92, 56), (164, 200)):
        p.stroke(seg(x0, 118, x1, 226), dk(sk, -.2), 1.6, .7)
    bod = sym_d([(0, 62), (14, 56), (22, 42, 0), (32, 46, 0), (30, 82), (34, 114, 0), (0, 118)], t=.7)
    p.path(bod, c)
    p.path(sym_d([(0, 60), (12, 56), (14, 112, 0), (0, 114)], t=.7), shade(c, .12), width=2)
    lace = []
    for i in range(5):
        y = 64 + i * 10
        lace.append(seg(CX - 10, y, CX + 10, y + 8)); lace.append(seg(CX + 10, y, CX - 10, y + 8))
    p.stroke("".join(lace), "#f2e6c8", 1.6)
    for y in range(64, 116, 10):
        for s in (-1, 1): p.circle(CX + s * 11, y, 1.6, SILVER, line=False)
    apron = p.path(sym_d([(0, 116), (24, 116, 0), (36, 210, 0), (0, 214)], t=.6), ap)
    stripes(p, apron, (90, 110, 170, 220), 1.4, 5, dk(ap, -.15), 90, .5)
    p.path(apron, "none")
    p.rect(CX - 34, 108, 68, 9, ap, r=2, width=2)
    bowtie(p, CX + 30, 114, 22, 10, ap)
    p.stroke(smooth([(CX + 28, 118), (CX + 34, 140), (CX + 30, 156)], closed=False), outline(ap), 5); p.stroke(smooth([(CX + 28, 118), (CX + 34, 140), (CX + 30, 156)], closed=False), ap, 3)
    stitch(p, smooth([(46, 222), (128, 228), (210, 222)], closed=False), dk(sk, -.35))


@A("apron", "Apron", "clothes/apron", "apron", note="striped canvas bib apron: neck loop, waist ties, a front pocket")
def apron(p):
    c = "#f2efe6"
    p.stroke(smooth([(CX - 26, 52), (CX - 30, 22), (CX, 12), (CX + 30, 22), (CX + 26, 52)], closed=False), outline("#2f5d8a"), 9)
    p.stroke(smooth([(CX - 26, 52), (CX - 30, 22), (CX, 12), (CX + 30, 22), (CX + 26, 52)], closed=False), "#2f5d8a", 6)
    for s in (-1, 1):
        d = smooth([(CX + s * 50, 108), (CX + s * 74, 116), (CX + s * 90, 150), (CX + s * 84, 180)], closed=False)
        p.stroke(d, outline("#2f5d8a"), 9); p.stroke(d, "#2f5d8a", 6)
    body = sym_d([(0, 46), (30, 46, 0), (32, 72), (48, 104, 0), (62, 118), (66, 226, 0), (0, 228)], t=.6)
    d = p.path(body, c, line="#8d97a3")
    stripes(p, d, (40, 40, 220, 240), 5, 9, "#2f5d8a", 90, .9)
    p.path(d, "none", line="#4a5560")
    stitch(p, sym_d([(0, 50), (26, 50, 0), (28, 72), (44, 106, 0), (58, 120), (62, 222, 0), (0, 224)], t=.6), "#2f5d8a")
    pk = p.path(rect_d(CX - 32, 140, 64, 38, (2, 2, 6, 6)), c, line="#4a5560")
    stripes(p, pk, (90, 130, 170, 180), 5, 9, "#2f5d8a", 90, .9)
    p.path(pk, "none", line="#4a5560")
    p.stroke(seg(CX, 140, CX, 178), "#4a5560", 1.6)


# ---- night wear -------------------------------------------------------------------------------------------------------------
@A("pyjamas", "Pyjamas", word="pyjamas", note="striped pyjama set: piped collar top over drawstring trousers")
def pyjamas(p):
    c, st, pip = "#e7ecf4", "#4e6ea6", "#2d3b5a"
    g = pants(p, c, waist=(34, 120), hip=(38, 140), crotch=(3, 166), hem_out=(38, 232), hem_in=(6, 232), band_h=0, fly=False, crease=False)
    stripes(p, g["body"], (0, 100, 256, 256), 4, 7, st, 90)
    p.path(g["body"], "none", line=outline(st))
    t = top(p, c, neck=(13, 26, 3), shoulder=(46, 32), pit=(38, 70), hem=(46, 140), sleeve=(80, 74, 24), cuff_h=6)
    for d in (t["body"],) + t["sleeves"]:
        stripes(p, d, (0, 0, 256, 256), 4, 7, st, 90)
    reoutline(p, [(d, st) for d in (t["body"],) + t["sleeves"]])
    p.path(poly([(CX - 13, 26), (CX + 13, 26), (CX, 70)]), dk(c, -.3))
    lapels(p, CX, 27, 13, 70, 18, c)
    for P in (lapels.__defaults__,):
        pass
    p.stroke(seg(CX + 3, 70, CX + 3, 140), pip, 2.4)
    buttons(p, [(CX - 2, 80 + 18 * i) for i in range(4)], 3.4, WHITE)
    pocket(p, "patch", CX + 16, 60, 18, 18, c, stitch_col=pip)


@A("nightdress", "Nightdress", word="nightdress", note="long cotton nightgown: lace yoke, little sleeves, buttoned placket")
def nightdress(p):
    c = "#e6dcf0"
    g = top(p, c, neck=(18, 30, 4), shoulder=(44, 36), pit=(38, 70), hem=(80, 228), waist=(40, 100), sleeve=(26, 30, 30), flare=1.3,
            cuff_h=0, t=.9)
    neckline(p, CX, 18, 30, 16, 4, dk(c, -.3), body=g["body"])
    yoke = sym_d([(0, 44), (16, 32, 0), (34, 36, 0), (36, 64), (0, 70)], t=.8)
    p.path(yoke, WHITE, line="#8d97a3", width=2)
    dots(p, yoke, (90, 28, 170, 72), 7, 1.4, "#c9cfd8")
    lace_band(p, [(CX - 36, 64), (CX, 72), (CX + 36, 64)], WHITE, 3.5)
    for P in (sleeve_pts(g["sh"], g["pit"], 26, 30, 30, 1.3)[0], ):
        pass
    buttons(p, [(CX, 50 + 12 * i) for i in range(3)], 2.8, WHITE, holes=False)
    for x0, x1 in ((110, 92), (146, 164), (92, 64), (164, 192)):
        p.stroke(seg(x0, 100, x1, 222), dk(c, -.15), 1.6, .8)
    lace_band(p, [(50, 226), (128, 232), (206, 226)], WHITE, 4)
    p.path(g["body"], "none")


@A("dressing-gown", "Dressing gown", word="dressing gown", note="plush robe: shawl collar, piped edges, a tied sash with hanging ends")
def dressing_gown(p):
    c, pip = "#7a2f3e", "#e2c47a"
    g = long_coat(p, c, hem_y=226, hem_w=70, neck=(16, 30, 4), shoulder=(56, 40), pit=(50, 94), sleeve=(98, 70, 38), waist=(52, 140),
                  cuff_h=16, cuff_fill=shade(c, .06))
    p.path(poly([(CX - 16, 30), (CX + 16, 30), (CX + 10, 124)]), dk(c, -.3))
    # the wrap: the right front tucks under, the left front crosses over it; shawl collars along their edges
    p.stroke(smooth([(CX + 20, 132), (CX + 16, 180), (CX + 18, 226)], closed=False), pip, 2.2)
    p.stroke(smooth([(CX + 20, 132), (CX + 16, 180), (CX + 18, 226)], closed=False), outline(c), 1, .6)
    band(p, [(CX + 17, 26), (CX + 26, 60), (CX + 22, 100), (CX + 20, 134)], [8, 13, 11, 9], shade(c, .08))
    p.stroke(smooth([(CX + 22, 28), (CX + 32, 60), (CX + 28, 100), (CX + 26, 134)], closed=False), pip, 2)
    lb = [(CX - 17, 26), (CX - 26, 60), (CX - 8, 100), (CX + 22, 132)]
    band(p, lb, [8, 14, 13, 9], shade(c, .08))
    p.stroke(smooth([(CX - 22, 28), (CX - 32, 60), (CX - 12, 104), (CX + 20, 137)], closed=False), pip, 2)
    p.rect(CX - 58, 134, 116, 12, shade(c, .08), r=3, width=2.4)
    p.oval(CX + 14, 140, 9, 8, shade(c, .08))
    for k, s_ in ((0, -1), (1, 1)):
        d = smooth([(CX + 14, 146), (CX + 14 + s_ * 10, 172), (CX + 14 + s_ * 6, 194 + k * 8)], closed=False)
        p.tube(d, shade(c, .08), 9, width=2.4)
        fringe(p, (CX + 9 + s_ * 6, 196 + k * 8), (CX + 19 + s_ * 6, 196 + k * 8), 4, 9, pip, w=2)
    for x in (70, 162):
        pocket(p, "patch", x, 160, 26, 28, c, stitch_col=pip)


# ---- swim and underwear ---------------------------------------------------------------------------------------------------
@A("swimsuit", "Swimsuit", word="swimsuit", note="one-piece: scoop neck, racer straps, high-cut legs, a side panel")
def swimsuit(p):
    c, c2 = "#2a6fb8", "#5fc0d8"
    half = [(0, 74), (14, 66), (22, 34, 0), (32, 36, 0), (40, 76), (34, 120), (40, 160), (52, 188, 0), (18, 214), (14, 220, 0), (0, 222)]
    d = p.path(sym_d(half, t=.8), c)
    with p.clip(d):
        p.path(smooth([(170, 40), (150, 120), (176, 220), (240, 220), (240, 40)]), c2, line=False)
        p.path(smooth([(86, 40), (106, 120), (80, 220), (16, 220), (16, 40)]), c2, line=False)
    silk(p, d, [[(CX - 10, 90), (CX - 14, 150)], [(CX + 18, 90), (CX + 16, 130)]], WHITE, 6, .3)
    p.path(d, "none")
    for s_ in (-1, 1):
        p.stroke(smooth([(CX + s_ * 16, 70), (CX + s_ * 24, 38)], closed=False), shade(c, .25), 1.4, .7)
    p.stroke(smooth([(CX - 14, 66), (CX, 74), (CX + 14, 66)], closed=False), shade(c, .3), 1.6, .8)
    creases(p, [[(CX - 6, 196), (CX, 206), (CX + 6, 196)]], dk(c, -.25))


@A("bikini", "Bikini", word="bikini", note="two-piece: triangle top with ties, tie-side briefs")
def bikini(p):
    c = "#f0584f"
    tie = lambda d: (p.stroke(d, outline(c), 5.4), p.stroke(d, c, 2.6))
    tie(smooth([(CX - 52, 96), (CX - 40, 52), (CX - 20, 22), (CX, 14), (CX + 20, 22), (CX + 40, 52), (CX + 52, 96)], closed=False))
    tie(seg(CX - 92, 104, CX + 92, 104))
    for s_ in (-1, 1):
        tri = p.path(smooth([(CX + s_ * 4, 104, 0), (CX + s_ * 46, 56, 0), (CX + s_ * 66, 102, 0), (CX + s_ * 40, 112)], t=.6), c)
        dots(p, tri, (CX - 80, 50, CX + 80, 116), 12, 2.4, WHITE)
        p.path(tri, "none")
        tie(smooth([(CX + s_ * 92, 104), (CX + s_ * 100, 116), (CX + s_ * 96, 128)], closed=False))
    p.path(regular_d(CX, 104, 5, 4, 45), GOLD, width=1.6)
    br = sym_d([(0, 160), (50, 154, 0), (54, 166, 0), (20, 204), (12, 214, 0), (0, 214)], t=.7)
    d = p.path(br, c)
    dots(p, d, (60, 150, 200, 216), 12, 2.4, WHITE)
    p.path(d, "none")
    for s_ in (-1, 1):
        x = CX + s_ * 54
        tie(smooth([(x, 160), (x + s_ * 10, 176), (x + s_ * 6, 194)], closed=False))
        tie(smooth([(x, 160), (x + s_ * 18, 170), (x + s_ * 22, 186)], closed=False))
        p.oval(x, 160, 5, 5, c)


@A("swimming-trunks", "Swimming trunks", word="swimming trunks", note="swim shorts: drawstring waist, side stripe, mesh-lined legs")
def swimming_trunks(p):
    c = "#f08a2a"
    g = pants(p, c, waist=(60, 62), hip=(64, 98), crotch=(5, 140), hem_out=(70, 188), hem_in=(14, 190), band_h=16, fly=False, crease=False,
              band_fill=shade(c, .04))
    with p.clip(g["body"]):
        for s_ in (-1, 1):
            p.path(poly([(CX + s_ * 52, 70), (CX + s_ * 62, 70), (CX + s_ * 70, 200), (CX + s_ * 60, 200)]), NAVY, line=False)
        stripes(p, g["body"], (40, 60, 220, 200), 2, 12, shade(c, .3), 90, .5)
    p.path(g["body"], "none")
    rib(p, g["band"], 68, 188, 62, 78, 4, dk(c, -.15))
    p.path(g["band"], "none")
    for s_ in (-1, 1):
        d = smooth([(CX + s_ * 3, 72), (CX + s_ * 10, 96), (CX + s_ * 6, 116)], closed=False)
        p.tube(d, WHITE, 3.4, width=1.6)
        p.circle(CX + s_ * 3, 72, 2.6, SILVER, width=1.4)
    p.stroke(seg(CX, 78, CX, 120), outline(c), 1.8)
    creases(p, [[(98, 156), (92, 180)], [(158, 156), (164, 180)]], dk(c, -.2))


@A("underpants", "Underpants", word="underpants", note="cotton briefs with an elastic waistband")
def underpants(p):
    c = "#e9edf2"
    half = [(0, 76), (66, 74, 0), (68, 96), (38, 150), (24, 182, 0), (0, 184)]
    d = p.path(sym_d(half, t=.75), c, line="#5d6a78")
    p.path(rect_d(CX - 67, 70, 134, 18, 3), "#2f4f7a", width=2.4)
    rib(p, rect_d(CX - 67, 70, 134, 18, 3), 62, 194, 70, 88, 3.5, "#1c3150")
    for s_ in (-1, 1):
        p.stroke(smooth([(CX + s_ * 66, 98), (CX + s_ * 38, 140), (CX + s_ * 24, 176)], closed=False), "#9aa6b3", 1.4, .8)
        stitch(p, smooth([(CX + s_ * 62, 100), (CX + s_ * 34, 146), (CX + s_ * 20, 178)], closed=False), "#9aa6b3")
    p.stroke(smooth([(CX - 22, 96), (CX - 6, 110), (CX, 150)], closed=False), "#9aa6b3", 1.6)
    p.stroke(smooth([(CX + 22, 96), (CX + 6, 110), (CX, 150)], closed=False), "#9aa6b3", 1.6)
    creases(p, [[(CX - 30, 110), (CX - 20, 126)], [(CX + 30, 110), (CX + 20, 126)]], "#c3ccd6")


@A("bra", "Bra", word="bra", note="underwired cups with a lace trim, adjustable straps, a hook band")
def bra(p):
    c = "#e7a2b8"
    for s_ in (-1, 1):
        d = smooth([(CX + s_ * 46, 84), (CX + s_ * 56, 50), (CX + s_ * 62, 34)], closed=False)
        p.stroke(d, outline(c), 7); p.stroke(d, shade(c, .1), 4)
        p.rect(CX + s_ * 56 - 4, 56, 8, 5, SILVER, r=1.5, width=1.2)
    p.path(sym_d([(0, 140), (60, 132, 0), (110, 132, 0), (112, 154, 0), (0, 160)], t=.6), c)
    stripes(p, sym_d([(0, 140), (60, 132, 0), (110, 132, 0), (112, 154, 0), (0, 160)], t=.6), (0, 120, 256, 170), 1, 4, dk(c, -.2), 90, .6)
    for s_ in (-1, 1):
        cup = p.path(smooth([(CX + s_ * 3, 134, 0), (CX + s_ * 8, 100), (CX + s_ * 46, 80, 0), (CX + s_ * 74, 118), (CX + s_ * 62, 146, 0),
                             (CX + s_ * 30, 152)], t=.8), c)
        p.stroke(smooth([(CX + s_ * 10, 108), (CX + s_ * 36, 96), (CX + s_ * 60, 110)], closed=False), shade(c, .3), 4, .6)
        lace_band(p, [(CX + s_ * 6, 100), (CX + s_ * 26, 88), (CX + s_ * 46, 80)], "#f7dbe4", 3)
        p.stroke(smooth([(CX + s_ * 6, 140), (CX + s_ * 34, 156), (CX + s_ * 64, 144)], closed=False), dk(c, -.25), 1.6, .8)
        for k in range(3):
            p.rect(CX + s_ * 104 - 2, 137 + k * 6, 4, 4, SILVER, line=False)
    bowtie(p, CX, 132, 14, 6, shade(c, .2))


@A("corset", "Corset", word="corset", note="boned satin corset laced up the front, with lace edging")
def corset(p):
    c = "#3b2a4a"
    half = [(0, 64, 0), (20, 46), (40, 40, 0), (50, 60), (38, 116), (52, 176, 0), (30, 192), (0, 200, 0)]
    d = p.path(sym_d(half, t=.75), c)
    # boning channels
    for k in (-1, 1):
        for x0, x1, x2 in ((14, 14, 12), (30, 26, 30), (44, 34, 46)):
            p.stroke(smooth([(CX + k * x0, 52 + (x0 > 20) * 2), (CX + k * x1, 116), (CX + k * x2, 186)], closed=False), shade(c, .2), 1.6, .8)
    silk(p, d, [[(CX - 24, 50), (CX - 18, 116), (CX - 26, 180)], [(CX + 36, 60), (CX + 28, 116)]], WHITE, 6, .22)
    p.path(d, "none")
    lace_band(p, [(CX - 40, 42), (CX - 20, 48), (CX, 62), (CX + 20, 48), (CX + 40, 42)], "#ead9c8", 3.5)
    p.path(rect_d(CX - 6, 64, 12, 136, 2), dk(c, -.25), width=1.8)
    lace = []
    for i in range(9):
        y = 72 + i * 14
        lace.append(seg(CX - 8, y, CX + 8, y + 12)); lace.append(seg(CX + 8, y, CX - 8, y + 12))
    p.stroke("".join(lace), "#e9dcc4", 1.8)
    for y in range(72, 200, 14):
        for s_ in (-1, 1): p.circle(CX + s_ * 9, y, 2.1, SILVER, line=False)
    bowtie(p, CX, 66, 18, 7, "#e9dcc4")


# ---- legwear and small things -------------------------------------------------------------------------------------------------
def sock_d(x, y, L, foot, w, toe=None, heel=True):
    """a sock / stocking side view: leg from the cuff (x .. x + w, y) down L, the foot pointing +x foot long"""
    yb = y + L
    pts = [(x, y, 0), (x + w, y, 0), (x + w, yb - w * .6), (x + w + foot * .7, yb - w * .52), (x + w + foot, yb - w * .2),
           (x + w + foot * .9, yb + w * .3), (x + w + foot * .4, yb + w * .38), (x + w * .2, yb + w * .3), (x - w * .12, yb - w * .2),
           (x, yb - w * .9)]
    return smooth(pts, t=.8)


@A("socks", "Socks", word="sock", note="a pair of striped wool socks: ribbed cuffs, contrast heels and toes")
def socks(p):
    for k, (x, y, c) in enumerate(((56, 30, "#4f7d5a"), (112, 50, "#c8413a"))):
        d = p.path(sock_d(x, y, 124, 50, 40), c)
        with p.clip(d):
            yb = y + 124
            p.path(oval_d(x + 2, yb + 4, 24, 24), "#f0e6cf", line=outline("#f0e6cf"))
            p.path(oval_d(x + 40 + 50, yb + 2, 20, 26), "#f0e6cf", line=outline("#f0e6cf"))
            stripes(p, d, (x - 10, y + 22, x + 50, yb - 30), 6, 8, "#f0e6cf", 0)
            p.rect(x - 2, y - 2, 44, 18, shade(c, .06), line=outline(c), width=2)
        rib(p, rect_d(x, y, 40, 16), x, x + 40, y, y + 16, 4, dk(c, -.3))
        knit(p, d, (x - 6, y + 16, x + 100, y + 164), dk(c, -.3), row=9, wid=9, w=1, opacity=.4)
        p.path(d, "none")


@A("tights", "Tights", word="tights", note="sheer knit tights laid flat: darker at the edges, lighter down the shins, a wide waistband, reinforced toes")
def tights(p):
    c = "#5a3c5e"
    d = p.path(sym_d([(0, 40), (46, 40, 0), (46, 70), (40, 130), (34, 192), (42, 214), (34, 230), (14, 228), (12, 192), (8, 120),
                      (0, 96, 0)], t=.8), c)
    sheer(p, d, c, 16, .55, lines=[[(CX - 26, 70), (CX - 24, 130), (CX - 22, 196)], [(CX + 26, 70), (CX + 24, 130), (CX + 22, 196)]])
    with p.clip(d):
        for s_ in (-1, 1):
            p.path(oval_d(CX + s_ * 30, 226, 16, 13), shade(c, -.3), line=False)
        p.rect(0, 52, 256, 30, shade(c, -.12), line=False)
    p.path(d, "none")
    wb = sym_d([(0, 40), (46, 40, 0), (46, 54, 0), (0, 54)], t=.5)
    p.path(wb, shade(c, .08))
    rib(p, wb, 80, 176, 38, 56, 3.5, dk(c, -.3))
    p.path(regular_d(CX, 84, 10, 4), dk(c, -.08), width=2)


def tights(p):
    c = "#4d3550"
    d = p.path(sym_d([(0, 40), (46, 40, 0), (46, 70), (40, 130), (34, 192), (42, 214), (34, 230), (14, 228), (12, 192), (8, 120),
                      (0, 96, 0)], t=.8), c)
    silk(p, d, [[(CX - 30, 60), (CX - 26, 130), (CX - 24, 200)], [(CX + 30, 60), (CX + 26, 130), (CX + 24, 200)]], WHITE, 5, .18)
    stripes(p, d, (CX - 60, 30, CX + 60, 232), 1, 5, dk(c, -.15), 90, .5)
    p.path(d, "none")
    p.path(regular_d(CX, 84, 10, 4), dk(c, -.08), width=2)


def stocking_d(x, y):
    """a thigh-high stocking, side view, the foot pointing +x: leg ~200 tall tapering to a narrow ankle, a slim foot"""
    pts = [(x, y, 0), (x + 40, y, 0), (x + 37, y + 60), (x + 31, y + 120), (x + 26, y + 176), (x + 30, y + 186), (x + 48, y + 190),
           (x + 60, y + 196), (x + 57, y + 203), (x + 36, y + 205), (x + 14, y + 205), (x + 8, y + 196), (x + 10, y + 178),
           (x + 4, y + 124), (x + 1, y + 60)]
    return smooth(pts, t=.8)


@A("stockings", "Stockings", word="stocking", note="a pair of sheer, seamed thigh-high stockings: lace welts, a back seam ending in a reinforced heel")
def stockings(p):
    c = "#d6ad94"
    for k, (x, y) in enumerate(((64, 22), (104, 26))):
        d = p.path(stocking_d(x, y), c, line=shade(c, -.45))
        sheer(p, d, c, 12, .45, lines=[[(x + 22, y + 30), (x + 20, y + 120), (x + 18, y + 170)]])
        heel = smooth([(x + 8, y + 186), (x + 10, y + 176, 0), (x + 20, y + 180), (x + 22, y + 205, 0), (x + 12, y + 205), (x + 8, y + 198)], t=.8)
        with p.clip(d):
            p.path(heel, shade(c, -.25), line=False)
            p.path(oval_d(x + 58, y + 200, 9, 8), shade(c, -.2), line=False)
        p.path(d, "none", line=shade(c, -.45))
        p.stroke(smooth([(x + 5, y + 22), (x + 7, y + 90), (x + 10, y + 150), (x + 14, y + 180)], closed=False), "#5a3a2a", 1.8)
        top_ = p.path(rect_d(x, y, 40, 24, 2), "#f2e6dc", line="#9a7a68", width=2)
        dots(p, top_, (x, y, x + 40, y + 24), 6, 1.2, "#c9a898")
        p.stroke(scallop_d([(x, y + 24), (x + 40, y + 24)], 3, -1), "#9a7a68", 1.8)


def stockings(p):
    c = "#c59b80"
    for k, x in enumerate((60, 116)):
        y = 22 + k * 10
        d = p.path(sock_d(x, y, 150, 44, 34), c, opacity=1)
        silk(p, d, [[(x + 10, y + 20), (x + 12, y + 140)]], WHITE, 5, .3)
        with p.clip(d):
            p.path(oval_d(x + 34 + 44 - 2, y + 150, 13, 15), shade(c, -.12), line=False)
            p.path(oval_d(x + 2, y + 152, 13, 16), shade(c, -.12), line=False)
        p.path(d, "none")
        p.stroke(seg(x + 4, y + 26, x + 6, y + 150), dk(c, -.4), 1.6)
        top_ = p.path(rect_d(x - 1, y, 36, 22, 2), "#2e2a30", width=2)
        p.stroke(scallop_d([(x - 1, y + 22), (x + 35, y + 22)], 3, -1), "#2e2a30", 2)
        dots(p, top_, (x, y, x + 36, y + 22), 6, 1.2, "#7a6c78")


def glove_pts(cx, by, w, L, fingers=True, thumb_side=1):
    """a glove (palm up, fingers up): cuff bottom centre (cx, by), palm w wide, L tall"""
    hw = w / 2
    y_palm = by - L * .55
    pts = [(cx - hw * .85, by, 0), (cx - hw, by - L * .35)]
    if fingers:
        fx = [cx - hw * .78, cx - hw * .26, cx + hw * .26, cx + hw * .78]
        fl = [L * .3, L * .43, L * .45, L * .38]
        fw = w * .25
        for x, l in zip(fx, fl):
            pts += [(x - fw / 2, y_palm - 2), (x - fw / 2 + 1, y_palm - l + fw * .4), (x, y_palm - l), (x + fw / 2 - 1, y_palm - l + fw * .4),
                    (x + fw / 2, y_palm - 2, 0)]
    else:
        pts += [(cx - hw * .9, y_palm - L * .2), (cx - hw * .4, y_palm - L * .36), (cx + hw * .3, y_palm - L * .34), (cx + hw * .8, y_palm - L * .16)]
    pts += [(cx + hw, by - L * .45), (cx + hw * 1.1, by - L * .42), (cx + hw * 1.6, by - L * .62), (cx + hw * 1.75, by - L * .56),
            (cx + hw * 1.3, by - L * .3), (cx + hw * .85, by, 0)]
    if thumb_side < 0:
        pts = [(2 * cx - x, y, *c) for x, y, *c in pts]
    return pts


@A("gloves", "Gloves", word="glove", note="a pair of leather gloves with stitched backs and a press-stud cuff")
def gloves(p):
    c = "#6e4026"
    for cx, by, s_, rot in ((82, 220, -1, -10), (170, 214, 1, 10)):
        with p.group("rotate(%s %s %s)" % (rot, cx, by)):
            d = p.shape(glove_pts(cx, by, 52, 170, True, s_), c, t=.7)
            silk(p, d, [[(cx - 14, by - 150), (cx - 16, by - 40)]], WHITE, 6, .25)
            p.path(d, "none")
            for k in (-1, 0, 1):
                stitch(p, seg(cx + k * 12, by - 100, cx + k * 9, by - 60), shade(c, .35))
            p.path(rect_d(cx - 23, by - 28, 46, 28, 3), shade(c, -.1), width=2.4)
            p.circle(cx + s_ * 14, by - 14, 3.4, GOLD, width=1.4)
            stitch(p, seg(cx - 20, by - 24, cx + 20, by - 24), shade(c, .35))


@A("mittens", "Mittens", word="mitten", note="knitted mittens with a snowflake band, ribbed cuffs and a joining cord")
def mittens(p):
    c, c2 = "#c8413a", "#f4efe2"
    p.stroke(smooth([(82, 214), (100, 236), (128, 240), (156, 236), (172, 210)], closed=False), "#8e2c27", 2.6)
    for cx, by, s_, rot in ((82, 214, -1, -8), (172, 210, 1, 8)):
        with p.group("rotate(%s %s %s)" % (rot, cx, by)):
            d = p.shape(glove_pts(cx, by, 62, 160, False, s_), c, t=.85)
            knit(p, d, (cx - 60, by - 170, cx + 70, by), dk(c, -.3), row=11, wid=11, w=1.1, opacity=.5)
            with p.clip(d):
                p.rect(cx - 50, by - 104, 100, 26, c2, line=False)
                for k in (-20, 0, 20):
                    p.stroke(regular_star(cx + k, by - 91, 7), c, 2)
                p.stroke("".join(seg(cx - 50 + i * 6, by - 104, cx - 47 + i * 6, by - 99) for i in range(17)), c2, 2)
            p.path(d, "none")
            cuff = p.path(rect_d(cx - 31, by - 30, 62, 30, 4), c2)
            rib(p, cuff, cx - 31, cx + 31, by - 30, by, 5, dk(c2, -.25))


@A("scarf", "Scarf", word="scarf", note="striped wool scarf, looped once, fringed ends")
def scarf(p):
    c, st = "#2e5e8c", "#e8d27a"
    loop = smooth([(70, 50), (128, 24), (186, 50), (190, 96), (128, 112), (66, 96)], t=.9)
    p.path(loop, "none", line=outline(c), width=24)
    p.path(loop, "none", line=c, width=18)
    dashed(p, loop, st, 18, "7 34", cap="butt")
    def tail(pts, w, seed):
        d = p.path(ribbon_d(pts, w), c)
        knit(p, d, None, dk(c, -.3), row=7, wid=7, w=1, opacity=.4)
        with p.clip(d):
            P = pts
            for t in (.3, .5, .7):
                i = int(t * (len(P) - 1))
                p.stroke(seg(P[i][0] - 30, P[i][1] - 2, P[i][0] + 30, P[i][1] + 2), st, 7)
        p.path(d, "none")
        (xa, ya), (xb, yb) = pts[-1], pts[-2]
        fringe(p, (pts[-1][0] - w / 2 + 3, pts[-1][1]), (pts[-1][0] + w / 2 - 3, pts[-1][1]), 7, 16, st, w=2.2, seed=seed)
    tail([(116, 100), (112, 140), (104, 180), (100, 210)], 34, 1)
    tail([(142, 94), (150, 120), (154, 160), (152, 190)], 34, 2)
    p.path(oval_d(128, 96, 24, 14), shade(c, .06))
    knit(p, oval_d(128, 96, 24, 14), (100, 80, 160, 112), dk(c, -.3), row=7, wid=7, w=1, opacity=.4)


@A("tie", "Tie", "clothes/tie", "tie", note="silk necktie, knotted, diagonal stripes")
def tie(p):
    c = "#2d4a7a"
    p.stroke(smooth([(CX - 14, 28), (CX - 30, 16), (CX, 8), (CX + 30, 16), (CX + 14, 28)], closed=False), outline(c), 7)
    p.stroke(smooth([(CX - 14, 28), (CX - 30, 16), (CX, 8), (CX + 30, 16), (CX + 14, 28)], closed=False), c, 4)
    d = necktie(p, CX, 24, 206, 50, c, stripe="#c9a23a", knot=False)
    p.path(knot_d(CX, 24, 26, 26), c, width=2.6)
    stripes(p, knot_d(CX, 24, 26, 26), (100, 20, 160, 52), 3.5, 9, "#c9a23a", -38)
    p.path(knot_d(CX, 24, 26, 26), "none")
    p.stroke(seg(CX - 4, 50, CX, 60), outline(c), 1.6)


@A("bow-tie", "Bow tie", word="bow", note="silk bow tie, tied, with its neckband")
def bow_tie(p):
    c = "#a8263a"
    band(p, [(46, 150), (60, 168), (128, 176), (196, 168), (210, 150)], 10, shade(c, -.15), t=.9)
    for s_ in (-1, 1):
        w = p.path(smooth([(CX, 118, 0), (CX + s_ * 40, 82), (CX + s_ * 92, 74), (CX + s_ * 100, 128, 0), (CX + s_ * 92, 180),
                           (CX + s_ * 40, 174), (CX, 138, 0)], t=.8), c)
        dots(p, w, (20, 60, 236, 200), 14, 2.4, "#f2d6dc")
        p.path(w, "none")
        creases(p, [[(CX + s_ * 22, 118), (CX + s_ * 56, 100), (CX + s_ * 86, 96)], [(CX + s_ * 22, 138), (CX + s_ * 56, 156), (CX + s_ * 86, 160)]],
                dk(c, -.25), 2)
    k = p.path(rect_d(CX - 16, 108, 32, 40, 8), shade(c, -.06), width=2.6)
    creases(p, [[(CX - 8, 112), (CX - 6, 128), (CX - 8, 144)], [(CX + 8, 112), (CX + 6, 128), (CX + 8, 144)]], dk(c, -.3))


@A("belt", "Belt", "clothes/belt", "belt", note="leather belt with a brass buckle, coiled")
def belt(p):
    c = LEATHER
    # a coiled belt: the back loop, then the front strap through the buckle
    p.path(oval_d(128, 132, 92, 66), "none", line=outline(c), width=30)
    p.path(oval_d(128, 132, 92, 66), "none", line=dk(c, -.15), width=24)
    p.stroke(arc_d(128, 132, 92, 66, 200, 340), c, 24)
    p.stroke(arc_d(128, 132, 92, 66, 200, 340), shade(c, .25), 2, .6)
    stitch(p, arc_d(128, 132, 82, 56, 200, 340), "#e3c18e"); stitch(p, arc_d(128, 132, 102, 76, 200, 340), "#e3c18e")
    strap = smooth([(36, 140), (60, 196), (128, 204), (196, 196)], closed=False)
    p.tube(strap, c, 24, width=3)
    stitch(p, smooth([(46, 140), (66, 186), (128, 194), (188, 186)], closed=False), "#e3c18e")
    for x in (82, 98, 114):
        p.oval(x, 200, 2.6, 3.2, LEATHER_D, line=False)
    p.path(rect_d(188, 186, 22, 26, 3), "none", line=outline(GOLD), width=9)
    p.path(rect_d(188, 186, 22, 26, 3), "none", line=GOLD, width=5)
    p.tube(seg(194, 199, 216, 199), "#c0922f", 3, width=1.6)
    p.rect(212, 183, 12, 32, c, r=3)


@A("braces", "Braces", word="braces", note="elastic trouser braces: Y back, adjusters, leather button tabs")
def braces(p):
    c = "#b0303c"
    st = lambda d: (p.stroke(d, outline(c), 16), p.stroke(d, c, 12), stripes_line(p, d))
    def stripes_line(p, d):
        p.stroke(d, shade(c, .3), 1.5, .8)
    st(smooth([(70, 222), (78, 140), (100, 70), (128, 36)], closed=False))
    st(smooth([(186, 222), (178, 140), (156, 70), (128, 36)], closed=False))
    st(seg(128, 36, 128, 18))
    p.path(regular_d(128, 40, 11, 3, 180), SILVER, width=2)
    for x, y in ((80, 120), (176, 120)):
        p.rect(x - 11, y - 7, 22, 14, SILVER, r=2, width=2)
        p.stroke(seg(x - 6, y, x + 6, y), "#8a9199", 2)
    for x in (70, 186, 128):
        y = 222 if x != 128 else 18
        tab = p.path(rect_d(x - 10, y - 4, 20, 22, 6) if x != 128 else rect_d(x - 10, y - 16, 20, 20, 6), LEATHER)
        p.circle(x, y + 10 if x != 128 else y - 8, 2.8, "#f1e6d0", width=1.2)


@A("handkerchief", "Handkerchief", word="handkerchief", note="a folded cotton handkerchief with a hemmed, embroidered corner")
def handkerchief(p):
    c, b = WHITE, "#4a7ab8"
    for k, dy in ((-.14, 14), (-.07, 7)):
        p.path(rect_d(52, 56 + dy, 152, 152, 4), shade("#eef1f5", k), line="#8d97a3")
    d = p.path(rect_d(52, 56, 152, 152, 4), c, line="#8d97a3")
    checks(p, d, (52, 56, 204, 208), 1.6, b, .25)
    p.path(rect_d(60, 64, 136, 136, 2), "none", line=b, width=3)
    stitch(p, rect_d(56, 60, 144, 144, 3), "#9aa6b3")
    for k in range(5):
        a = k * 72
        p.path(leaf_d_((172, 176), a, 10), "#e48aa0", width=1.4)
    p.circle(172, 176, 3, GOLD, width=1.2)
    p.stroke(seg(52, 132, 204, 132), "#c9d1da", 1.4, .8)
    p.stroke(seg(128, 56, 128, 208), "#c9d1da", 1.4, .8)


def leaf_d_(c, ang, L):
    a = math.radians(ang)
    tip = (c[0] + L * math.cos(a), c[1] + L * math.sin(a))
    from core import leaf_d
    return leaf_d(c, tip, L * .7)


@A("nappy", "Nappy", word="nappy", note="a disposable baby nappy, opened flat: tabs, leg cuffs, a padded core")
def nappy(p):
    c = "#f7f9fb"
    half = [(0, 40), (64, 42, 0), (70, 70), (34, 128), (36, 180), (60, 214, 0), (0, 222)]
    d = p.path(sym_d(half, t=.7), c, line="#7d8a98")
    core = p.path(sym_d([(0, 60), (26, 62), (20, 128), (24, 196), (0, 206)], t=.8), "#e6eef6", line="#b0bcc8", width=2)
    dots(p, core, (100, 60, 156, 206), 9, 1.4, "#c5d3e0")
    for s_ in (-1, 1):
        p.stroke(smooth([(CX + s_ * 32, 70), (CX + s_ * 26, 128), (CX + s_ * 30, 190)], closed=False), "#9fc5e8", 3)
        p.stroke(smooth([(CX + s_ * 36, 74), (CX + s_ * 30, 128), (CX + s_ * 34, 186)], closed=False), "#9fc5e8", 1.4, .8)
        p.path(rect_d(CX + s_ * 72 - 12, 48, 24, 20, 4), "#8fd0b8", width=2)
        p.path(rect_d(CX + s_ * 76 - 6, 52, 12, 12, 3), WHITE, line=False)
    p.path(rect_d(CX - 40, 196, 80, 14, 4), "#b9dcf2", width=2)
    dots(p, rect_d(CX - 40, 196, 80, 14, 4), (CX - 40, 196, CX + 40, 210), 10, 2, "#f2c434")
    stitch(p, sym_d([(0, 46), (60, 47, 0), (64, 70), (0, 66)], t=.7), "#b0bcc8")


# ---- uniforms and protective suits ---------------------------------------------------------------------------------------------
@A("uniform", "Uniform", word="uniform", note="a generic military parade tunic: stand collar, epaulettes, braid, brass buttons; no insignia of a real army")
def uniform(p):
    c, gold = "#2f3f6a", GOLD
    g = top(p, c, neck=(18, 36, 3), shoulder=(60, 46), pit=(52, 98), hem=(56, 214), waist=(46, 160), sleeve=(104, 70, 30), cuff_h=22,
            cuff_fill="#a8263a")
    for P in (sleeve_pts(g["sh"], g["pit"], 104, 70, 30, cuff_h=22)[1], Mx(sleeve_pts(g["sh"], g["pit"], 104, 70, 30, cuff_h=22)[1])):
        p.stroke(seg(*P[0], *P[3]), gold, 2.4)
    p.path(sym_d([(0, 28), (20, 28, 0), (22, 40, 0), (0, 42)], t=.5), "#a8263a")
    p.stroke(seg(CX - 20, 38, CX + 20, 38), gold, 2)
    p.stroke(seg(CX, 42, CX, 214), outline(c), 2.2)
    p.rect(CX - 48, 150, 96, 14, "#f1ede2", r=2, width=2.4)
    p.rect(CX - 8, 148, 16, 18, gold, r=2, width=2)
    buttons(p, [(CX - 4, 54 + 16 * i) for i in range(6)], 4, gold, holes=False)
    for s_ in (-1, 1):
        p.path(rect_d(CX + s_ * 40 - 13, 42, 26, 12, 5), gold, width=2)
        fringe(p, (CX + s_ * 40 - 12, 54), (CX + s_ * 40 + 12, 54), 6, 8, gold, w=2)
        pocket(p, "flap", CX + s_ * 30 - 12, 72, 24, 24, c)
    d = smooth([(CX + 22, 46), (CX + 34, 80), (CX + 46, 70)], closed=False)
    p.stroke(d, outline(gold), 5); p.stroke(d, gold, 3)
    creases(p, [[(86, 180), (90, 208)], [(170, 180), (166, 208)]], dk(c, -.3))


@A("spacesuit", "Spacesuit", word="astronaut", note="a white EVA suit standing empty: helmet with a gold visor, backpack, chest unit, joints")
def spacesuit(p):
    w, g_ = "#eef0f2", "#c9ced4"
    p.path(rect_d(70, 52, 116, 112, 14), "#d6dade", line="#6d7680")
    for s_ in (-1, 1):
        leg = p.path(ribbon_d([(CX + s_ * 22, 150), (CX + s_ * 26, 190), (CX + s_ * 28, 214)], [36, 32, 30]), w, line="#6d7680")
        p.path(rect_d(CX + s_ * 28 - 20, 210, 40, 22, (8, 8, 4, 4)), "#9aa3ad", line="#4e5660")
        for y in (180, 196):
            p.stroke(seg(CX + s_ * 25 - 16, y, CX + s_ * 27 + 16, y), "#9aa3ad", 2)
        arm = p.path(ribbon_d([(CX + s_ * 44, 76), (CX + s_ * 62, 112), (CX + s_ * 66, 150)], [30, 28, 26]), w, line="#6d7680")
        for y in (102, 116):
            p.stroke(seg(CX + s_ * 46, y, CX + s_ * 78, y + 4), "#9aa3ad", 2)
        p.oval(CX + s_ * 67, 162, 14, 14, "#9aa3ad", line="#4e5660")
    torso = p.path(rect_d(CX - 42, 64, 84, 100, (18, 18, 10, 10)), w, line="#6d7680")
    p.path(rect_d(CX - 26, 96, 52, 34, 4), g_, line="#6d7680")
    for k, col in enumerate(("#c8413a", "#2a6fb8", "#f2c434")):
        p.rect(CX - 20 + k * 14, 102, 10, 8, col, r=1.5, width=1.4)
    p.rect(CX - 20, 116, 40, 8, "#9aa3ad", r=2, width=1.4)
    p.path(rect_d(CX - 40, 150, 80, 12, 3), g_, line="#6d7680")
    p.circle(CX, 44, 34, w, line="#6d7680")
    p.path(oval_d(CX, 46, 25, 21), "#d8a73c", line="#7a5a1f")
    p.path(oval_d(CX - 9, 38, 8, 5, -30), "#f6e3a8", line=False)
    p.path(rect_d(CX - 30, 70, 60, 8, 3), g_, line="#6d7680", width=2)


@A("diving-suit", "Diving suit (helmet)", note="a standard (hard-hat) diving dress: brass helmet with round ports, canvas suit, lead boots; standing empty")
def diving_suit(p):
    brass, can = "#c99a3a", "#b9a98a"
    for s_ in (-1, 1):
        p.path(ribbon_d([(CX + s_ * 24, 146), (CX + s_ * 26, 186), (CX + s_ * 28, 212)], [40, 36, 34]), can)
        p.path(rect_d(CX + s_ * 28 - 22, 206, 44, 26, (6, 6, 3, 3)), "#5a5e64")
        p.rect(CX + s_ * 28 - 22, 222, 44, 10, "#a87b40", r=2, width=2)
        p.path(ribbon_d([(CX + s_ * 46, 84), (CX + s_ * 62, 118), (CX + s_ * 64, 152)], [32, 30, 28]), can)
        p.oval(CX + s_ * 64, 162, 12, 12, "#8a6a4a")
        p.rect(CX + s_ * 64 - 13, 146, 26, 9, "#4a4d53", r=2, width=1.8)
        creases(p, [[(CX + s_ * 20, 170), (CX + s_ * 32, 176)], [(CX + s_ * 52, 104), (CX + s_ * 70, 110)]], dk(can, -.25))
    torso = p.path(rect_d(CX - 44, 70, 88, 92, (20, 20, 10, 10)), can)
    p.rect(CX - 40, 150, 80, 12, "#6b4a2e", r=2, width=2.4)
    p.rect(CX - 8, 148, 16, 16, brass, r=2, width=2)
    # the breastplate (corselet) and helmet
    p.path(sym_d([(0, 54), (40, 58, 0), (54, 82, 0), (34, 100), (0, 104)], t=.8), brass)
    for x in range(-40, 41, 16):
        p.circle(CX + x, 78 + abs(x) * .3, 2.4, "#7a5a1f", line=False)
    h = p.circle(CX, 40, 34, brass)
    p.sheen(oval_d(CX, 40, 34, 34), CX - 26, CX - 16, opacity=.45)
    p.circle(CX, 42, 15, "#2b4a5a", line="#7a5a1f", width=5)
    p.path(oval_d(CX - 5, 37, 5, 3, -30), "#8fbcd0", line=False)
    for s_ in (-1, 1):
        p.circle(CX + s_ * 27, 46, 8, "#2b4a5a", line="#7a5a1f", width=4)
    for k in range(4):
        p.stroke(seg(CX - 13 + k * 8.7, 28, CX - 13 + k * 8.7, 56), "#7a5a1f", 1.8)
    p.rect(CX + 22, 14, 14, 9, brass, r=2, width=2)


# ---- antiquity ------------------------------------------------------------------------------------------------------------
def gown(p, c, half, t=.85):
    return p.path(sym_d(half, t=t), c)


@A("toga", "Toga", "clothes/toga", note="Roman toga on an invisible body: white wool over a tunic, the right arm free, a great curved sinus fold across the front up to the left shoulder, a small umbo at the waist, a purple border along the sinus edge")
def toga(p):
    c, tun, pur, ln = "#f3efe4", "#e2d9c3", "#7a3a7a", "#8a7f6c"
    fo = "#cfc6b2"
    P = lambda d, col: p.path(d, col, line=ln, width=2.6)
    # the tunic, its right (viewer's left) short sleeve and shoulder free
    P(smooth([(CX - 14, 30, 0), (CX - 44, 36, 0), (CX - 62, 66, 0), (CX - 44, 76, 0), (CX - 40, 120), (CX, 124), (CX + 10, 30, 0)], t=.7), tun)
    p.stroke(smooth([(CX - 14, 30), (CX - 4, 38), (CX + 8, 32)], closed=False), shade(tun, -.25), 2)
    # the wrapped body of the toga down to a curved, uneven hem
    low = P(smooth([(CX - 48, 108), (CX - 54, 170), (CX - 50, 224, 0), (CX - 20, 230), (CX + 20, 226), (CX + 52, 222, 0), (CX + 58, 160),
                    (CX + 50, 104)], t=.8), c)
    p.stroke(smooth([(CX - 34, 150), (CX - 30, 226)], closed=False) + smooth([(CX + 4, 176), (CX + 6, 228)], closed=False) +
             smooth([(CX + 36, 150), (CX + 40, 222)], closed=False), fo, 1.8)
    # the mass over the left shoulder, falling over the left arm
    P(smooth([(CX + 4, 30, 0), (CX + 44, 32), (CX + 64, 60), (CX + 70, 130), (CX + 66, 186, 0), (CX + 50, 180), (CX + 40, 120), (CX + 12, 70)], t=.8), c)
    p.stroke(smooth([(CX + 50, 56), (CX + 58, 120), (CX + 58, 176)], closed=False), fo, 1.8)
    # the sinus: slung from under the right arm across the front up to the left shoulder
    sinus = smooth([(CX - 46, 92, 0), (CX - 10, 76), (CX + 20, 40, 0), (CX + 50, 70), (CX + 48, 120), (CX + 18, 160), (CX - 18, 172),
                    (CX - 50, 150), (CX - 54, 110)], t=.8)
    sd = P(sinus, c)
    with p.clip(sd):
        p.stroke(smooth([(CX + 40, 60), (CX + 30, 110), (CX - 10, 140), (CX - 50, 130)], closed=False) +
                 smooth([(CX + 44, 90), (CX + 24, 136), (CX - 20, 156), (CX - 52, 146)], closed=False) +
                 smooth([(CX + 30, 56), (CX + 12, 96), (CX - 30, 116)], closed=False) +
                 smooth([(CX + 22, 52), (CX + 2, 84), (CX - 40, 104)], closed=False), fo, 1.8)
        p.stroke(smooth([(CX - 52, 94), (CX - 10, 80), (CX + 20, 42)], closed=False), pur, 9)
    p.path(sd, "none", line=ln, width=2.6)
    # the umbo: a little pouch of the toga pulled up over the sinus at the waist
    P(smooth([(CX - 16, 98), (CX - 4, 90), (CX + 8, 96), (CX + 6, 112), (CX - 8, 116)], t=.9), shade(c, -.03))
    p.stroke(smooth([(CX - 10, 104), (CX, 100), (CX + 4, 108)], closed=False), fo, 1.6)


def toga(p):
    c, tun, pur = "#f2eee2", "#e4dcc6", "#7a3a7a"
    g = top(p, tun, neck=(14, 30, 3), shoulder=(44, 36), pit=(38, 70), hem=(44, 226), waist=(38, 120), sleeve=(26, 40, 26))
    # the drape: the body of the toga wraps from the ankles up round the back, over the wearer's left shoulder (the viewer's
    # right) and down the front; the sinus is the deep curved fold slung across the front under the right arm
    dr = smooth([(CX + 4, 30, 0), (CX + 46, 34), (CX + 58, 70), (CX + 58, 140), (CX + 62, 210), (CX + 54, 228, 0), (CX - 46, 228, 0),
                 (CX - 50, 170), (CX - 48, 118), (CX - 30, 124), (CX + 2, 86)], t=.8)
    d = p.path(dr, c)
    creases(p, [[(CX + 40, 50), (CX + 44, 130)], [(CX + 50, 140), (CX + 54, 224)], [(CX + 30, 170), (CX + 32, 226)], [(CX + 6, 180), (CX + 4, 226)],
                [(CX - 20, 176), (CX - 26, 226)], [(CX - 40, 168), (CX - 40, 224)]], dk(c, -.2), 1.8)
    sinus = smooth([(CX - 50, 116), (CX - 30, 122), (CX + 6, 88), (CX + 22, 40), (CX + 40, 44), (CX + 46, 110), (CX + 30, 150), (CX - 10, 168),
                    (CX - 44, 164)], t=.8)
    sd = p.path(sinus, shade(c, .03))
    creases(p, [[(CX + 30, 50), (CX + 16, 100), (CX - 20, 136)], [(CX + 38, 70), (CX + 26, 120), (CX - 30, 150)], [(CX + 42, 100), (CX + 10, 150)]],
            dk(c, -.22), 1.8)
    with p.clip(sd):
        p.stroke(smooth([(CX - 50, 120), (CX - 26, 128), (CX + 8, 94), (CX + 26, 40)], closed=False), pur, 10)
    p.path(sd, "none")


@A("tunic", "Tunic", "clothes/tunic", "tunic", note="a plain wool T-shaped tunic to the knee, short sleeves, a leather belt")
def tunic(p):
    c = "#b0553a"
    g = top(p, c, neck=(14, 34, 3), shoulder=(58, 40), pit=(52, 90), hem=(66, 214), waist=(50, 132), sleeve=(48, 18, 46), t=.6)
    p.path(poly([(CX - 12, 34), (CX + 12, 34), (CX, 62)]), dk(c, -.35))
    p.stroke(smooth([(CX - 14, 33), (CX, 40), (CX + 14, 33)], closed=False), dk(c, -.3), 1.6)
    band(p, [(CX - 52, 132), (CX, 136), (CX + 52, 132)], 10, LEATHER, t=.6)
    p.rect(CX - 7, 129, 14, 13, "#c9ced4", r=2, width=2)
    p.tube(smooth([(CX + 4, 138), (CX + 8, 156), (CX + 4, 172)], closed=False), LEATHER, 6, width=2)
    creases(p, [[(CX - 30, 140), (CX - 40, 210)], [(CX - 6, 142), (CX - 10, 212)], [(CX + 20, 142), (CX + 30, 210)],
                [(CX + 46, 140), (CX + 58, 208)], [(CX - 30, 128), (CX - 26, 100)], [(CX + 30, 128), (CX + 26, 100)]], dk(c, -.25))
    for s_ in (-1, 1):
        stitch(p, seg(CX + s_ * 60, 206, CX + s_ * 6, 210), "#e8c27a")


@A("chiton", "Chiton", "clothes/chiton", "tunic", note="Greek linen chiton, ankle length, fine pleats, pinned along the arms, a high girdle")
def chiton(p):
    c = "#f1ece0"
    half = [(0, 38), (24, 30, 0), (72, 36, 0), (70, 58), (40, 76, 0), (46, 120), (52, 228, 0), (0, 230)]
    d = gown(p, c, half, t=.7)
    with p.clip(d):
        p.stroke(" ".join(seg(CX + x, 40, CX + x * 1.15, 230) for x in range(-64, 66, 6)), dk(c, -.18), 1.2, .8)
    p.path(d, "none")
    p.path(sym_d([(0, 38), (24, 30, 0), (10, 48), (0, 52)], t=.8), dk(c, -.3), width=2)
    for x in (30, 46, 60):
        for s_ in (-1, 1):
            p.circle(CX + s_ * x, 34 + x * .05, 3.2, GOLD, width=1.4)
    for s_ in (-1, 1):
        creases(p, [[(CX + s_ * 66, 50), (CX + s_ * 44, 70)], [(CX + s_ * 54, 40), (CX + s_ * 42, 62)]], dk(c, -.25))
    band(p, [(CX - 42, 94), (CX, 98), (CX + 42, 94)], 6, "#4a6fa5", t=.7)
    for P in ([(CX - 52, 226), (CX - 20, 230), (CX + 20, 230), (CX + 52, 226)],):
        stitch(p, smooth(P, closed=False), "#4a6fa5")


@A("peplos", "Peplos", "clothes/peplos", note="Greek woollen peplos: a folded-over top (apoptygma) belted at the waist, two shoulder pins, a woven border")
def peplos(p):
    c, bd = "#c9853a", "#5a2f22"
    d = gown(p, c, [(0, 36), (24, 30, 0), (44, 36, 0), (40, 62), (36, 110), (50, 228, 0), (0, 230)], t=.7)
    creases(p, [[(CX - 30, 130), (CX - 40, 226)], [(CX - 8, 132), (CX - 10, 228)], [(CX + 14, 132), (CX + 18, 228)], [(CX + 34, 130), (CX + 42, 226)]],
            dk(c, -.25), 1.8)
    p.path(rect_d(CX - 48, 214, 96, 10, 2), bd, line=False)
    with p.clip(d):
        p.rect(CX - 60, 212, 120, 12, bd, line=False)
        p.stroke(" ".join("M%s,216 v5 h5 v-3" % f(CX - 60 + i * 9) for i in range(14)), "#e8c27a", 1.4)
    p.path(d, "none")
    over = p.path(sym_d([(0, 36), (24, 30, 0), (46, 36, 0), (52, 80), (56, 118, 0), (30, 122), (0, 120)], t=.7), shade(c, .06))
    with p.clip(over):
        p.rect(0, 108, 256, 12, bd, line=False)
        p.stroke(" ".join("M%s,112 v5 h5 v-3" % f(CX - 60 + i * 9) for i in range(14)), "#e8c27a", 1.4)
    p.path(over, "none")
    p.path(sym_d([(0, 36), (24, 30, 0), (10, 48), (0, 50)], t=.8), dk(c, -.35), width=2)
    creases(p, [[(CX - 30, 50), (CX - 34, 104)], [(CX + 30, 50), (CX + 34, 104)], [(CX, 56), (CX, 106)]], dk(c, -.22))
    band(p, [(CX - 38, 96), (CX, 100), (CX + 38, 96)], 6, bd, t=.7)
    for s_ in (-1, 1):
        rod(p, (CX + s_ * 32, 26), (CX + s_ * 36, 46), 4, GOLD, light=False, width=1.6)
        p.circle(CX + s_ * 32, 27, 4.5, GOLD, width=1.6)


@A("loincloth", "Loincloth", "clothes/loincloth", note="a strip of linen wrapped round the hips: a knotted waist cord and a front flap, laid flat")
def loincloth(p):
    c = "#e6d7b4"
    back = p.path(sym_d([(0, 92), (70, 86, 0), (66, 112), (30, 140), (20, 150, 0), (0, 152)], t=.7), shade(c, -.12))
    p.stroke(smooth([(48, 90), (128, 96), (208, 90)], closed=False), outline("#8a6a42"), 9)
    p.stroke(smooth([(48, 90), (128, 96), (208, 90)], closed=False), "#8a6a42", 6)
    for s_ in (-1, 1):
        p.tube(smooth([(CX + s_ * 80, 90), (CX + s_ * 92, 108), (CX + s_ * 88, 130)], closed=False), "#8a6a42", 5, width=2)
        p.oval(CX + s_ * 80, 90, 7, 6, "#8a6a42")
    flap = p.path(smooth([(CX - 30, 92, 0), (CX + 30, 92, 0), (CX + 34, 160), (CX + 30, 214, 0), (CX - 30, 214, 0), (CX - 34, 160)], t=.6), c)
    creases(p, [[(CX - 14, 100), (CX - 18, 160), (CX - 14, 210)], [(CX + 12, 100), (CX + 16, 150), (CX + 10, 210)]], dk(c, -.25), 1.8)
    fringe(p, (CX - 28, 214), (CX + 28, 214), 9, 10, shade(c, -.1), w=2.2)
    p.path(flap, "none")


# ---- the British Isles, medieval and later --------------------------------------------------------------------------------
TARTAN = [(0, 18, "#2c5a3a"), (24, 10, "#22325a"), (40, 3, "#c8413a"), (48, 2, "#f2c434")]


@A("kilt", "Kilt", "clothes/kilt", note="a pleated wool kilt in a made-up tartan: a flat front apron with a fringed edge, pleats round the side, a kilt pin, a leather strap")
def kilt(p):
    c = "#2e5a46"
    d = p.path(sym_d(skirt_half((58, 54), (72, 206), (62, 120), 4), t=.6), c)
    tartan(p, d, None, TARTAN, period=56, opacity=.75)
    with p.clip(d):
        for i in range(9):
            x0, x1 = CX - 60 + i * 7.6, CX - 76 + i * 9.6
            p.path(poly([(x0, 50), (x0 + 7.6, 50), (x1 + 9.6, 212), (x1, 212)]), "#000000" if i % 2 else "#ffffff", line=False,
                   opacity=.3 if i % 2 else .12)
            p.stroke(seg(x0, 50, x1, 212), dk(c, -.45), 1.2, .8)
    p.path(d, "none")
    apd = smooth([(CX - 8, 54, 0), (CX + 58, 54, 0), (CX + 62, 120), (CX + 72, 206, 0), (CX + 30, 209), (CX - 12, 207, 0)], t=.6)
    ap = p.path(apd, c)
    tartan(p, ap, None, TARTAN, period=56, opacity=.75)
    p.path(ap, "none")
    p.stroke(smooth([(CX - 12, 58), (CX - 14, 206)], closed=False), "#000000", 7, .3)
    p.path(ap, "none")
    Rf = random.Random(4)
    fr = "".join("M%s,%s q%s,%s %s,%s" % (f(CX - 9 - (y - 60) * .03), y, -4, Rf.uniform(-2, 3), -Rf.uniform(7, 13), Rf.uniform(0, 5))
                 for y in range(62, 204, 5))
    p.stroke(fr, outline(c), 3.2); p.stroke(fr, "#c9b88a", 1.5)
    p.rect(CX - 62, 48, 124, 10, LEATHER, r=2, width=2)
    p.rect(CX + 40, 46, 10, 14, SILVER, r=2, width=1.6)
    # the kilt pin near the apron's lower free corner
    rod(p, (CX + 4, 150), (CX + 10, 194), 6, SILVER, width=1.8)
    p.stroke(smooth([(CX + 4, 152), (CX - 2, 172), (CX + 9, 192)], closed=False), outline(SILVER), 4); p.stroke(smooth([(CX + 4, 152), (CX - 2, 172), (CX + 9, 192)], closed=False), SILVER, 2)
    p.circle(CX + 4, 148, 5, SILVER, width=1.8)
    p.circle(CX + 11, 198, 4.5, "#c8413a", width=1.6)


def kilt(p):
    c = "#2e5a46"
    d = p.path(sym_d(skirt_half((58, 54), (74, 196), (64, 120), 4), t=.6), c)
    tartan(p, d, (40, 40, 220, 210), TARTAN, period=56, opacity=.75)
    with p.clip(d):
        for x in range(-70, 72, 9):
            p.stroke(seg(CX + x, 120, CX + x * 1.08, 200), dk(c, -.4), 1.4, .7)
    p.path(d, "none")
    ap = p.path(sym_d([(0, 54), (28, 54, 0), (32, 196, 0), (0, 198)], cx=CX - 6, t=.6), c)
    tartan(p, ap, (80, 40, 170, 210), TARTAN, period=56, opacity=.75)
    p.path(ap, "none")
    fringe(p, (CX + 24, 120), (CX + 26, 196), 1, 0, c)
    p.stroke(smooth([(CX + 26, 60), (CX + 28, 196)], closed=False), outline(c), 2)
    fr = smooth([(CX + 26, 120), (CX + 27, 196)], closed=False)
    p.rect(CX - 62, 50, 124, 10, LEATHER, r=2, width=2)
    p.rect(CX + 30, 48, 10, 14, SILVER, r=2, width=1.6)
    rod(p, (CX + 14, 150), (CX + 18, 186), 4, SILVER, light=False, width=1.6)
    p.circle(CX + 14, 150, 3.6, SILVER, width=1.4)
    p.circle(CX + 18, 188, 3, "#c8413a", width=1.2)
    stitch(p, smooth([(60, 190), (128, 196), (196, 190)], closed=False), "#f2c434")


@A("cloak", "Cloak", "clothes/cloak", "cloak", note="a full hooded wool cloak laid flat, a clasp at the throat")
def cloak(p):
    c = "#3e5f43"
    lin = "#8a2b3a"
    d = p.path(smooth([(CX - 30, 52), (CX - 64, 76), (CX - 98, 180), (CX - 104, 226, 0), (CX + 104, 226, 0), (CX + 98, 180), (CX + 64, 76),
                       (CX + 30, 52)], t=.8), c)
    with p.clip(d):
        p.path(smooth([(CX - 8, 60), (CX - 30, 140), (CX - 40, 230), (CX + 40, 230), (CX + 30, 140), (CX + 8, 60)], t=.8), lin, line=outline(lin))
    p.path(d, "none")
    creases(p, [[(CX - 40, 90), (CX - 64, 160), (CX - 70, 224)], [(CX + 40, 90), (CX + 64, 160), (CX + 70, 224)],
                [(CX - 60, 100), (CX - 90, 210)], [(CX + 60, 100), (CX + 90, 210)]], dk(c, -.3), 2)
    hood = p.path(smooth([(CX - 40, 64), (CX - 46, 30), (CX - 20, 8), (CX + 20, 8), (CX + 46, 30), (CX + 40, 64), (CX, 72)], t=.9), c)
    p.path(smooth([(CX - 30, 62), (CX - 30, 34), (CX, 20), (CX + 30, 34), (CX + 30, 62), (CX, 66)], t=.9), dk(c, -.35))
    p.stroke(smooth([(CX - 34, 60), (CX, 70), (CX + 34, 60)], closed=False), outline(c), 2)
    for s_ in (-1, 1):
        p.circle(CX + s_ * 12, 74, 7, GOLD, width=1.8)
        p.circle(CX + s_ * 12, 74, 2.6, "#8a6a1f", line=False)
    p.stroke(seg(CX - 6, 74, CX + 6, 74), "#8a6a1f", 2.2)


@A("doublet", "Doublet", "clothes/doublet", note="Renaissance padded doublet: high collar, a pointed waist, slashed puffed sleeves, a row of small buttons, short tabs")
def doublet(p):
    c, sl, pu = "#6a2a3a", "#7a3446", "#e8c27a"
    g = top(p, c, neck=(14, 34, 3), shoulder=(48, 42), pit=(40, 86), hem=(44, 174), waist=(36, 150), sleeve=(96, 70, 22), cuff_h=10,
            sleeve_fill=sl, flare=1.25, t=.8)
    for s_ in g["sleeves"]:
        with p.clip(s_):
            for k in (range(-6, -1) if s_ == g["sleeves"][1] else range(2, 7)):
                x = CX + k * 18
                p.path(smooth([(x, 40), (x + 3, 100), (x - 2, 190)], closed=False) + " L%s,190 L%s,40 Z" % (f(x + 4), f(x + 6)), pu, line=False)
        p.path(s_, "none")
    for s_ in (-1, 1):
        p.path(smooth([(CX + s_ * 34, 40), (CX + s_ * 54, 36), (CX + s_ * 62, 52), (CX + s_ * 50, 62), (CX + s_ * 38, 56)], t=.9), sl)
    tabs = []
    for i in range(-3, 4):
        x = CX + i * 14
        tabs.append(p.path(rect_d(x - 7, 166, 14, 26, (1, 1, 4, 4)), shade(c, -.06), width=2))
    bd = p.path(sym_d([(0, 36), (14, 34, 0), (48, 42, 0), (40, 86, 0), (36, 150), (26, 168), (0, 190, 0)], t=.7), c)
    stripes(p, bd, (60, 30, 200, 200), 1.2, 9, dk(c, -.25), 90, .6)
    p.path(bd, "none")
    p.stroke(seg(CX, 40, CX, 188), pu, 2)
    buttons(p, [(CX, 48 + i * 11) for i in range(13)], 2.8, GOLD, holes=False)
    p.path(sym_d([(0, 24), (16, 22, 0), (16, 36, 0), (0, 38)], t=.5), c)
    lace_band(p, [(CX - 16, 22), (CX, 18), (CX + 16, 22)], "#f6f2e8", 3)
    band(p, [(CX - 36, 150), (CX, 176), (CX + 36, 150)], 5, pu, t=.8)


@A("hose-breeches", "Breeches and hose", "clothes/breeches", note="18th-c. knee breeches with a fall front and buttoned knee bands, over white stockings")
def hose_breeches(p):
    c, st = "#3e4f7a", "#f3f1ea"
    for s_ in (-1, 1):
        leg = p.path(smooth([(CX + s_ * 12, 140), (CX + s_ * 40, 140), (CX + s_ * 36, 180), (CX + s_ * 30, 214), (CX + s_ * 34, 226, 0),
                             (CX + s_ * 12, 226, 0), (CX + s_ * 12, 190)], t=.7), st, line="#8d97a3")
        stitch(p, seg(CX + s_ * 28, 150, CX + s_ * 24, 222), "#c3ccd6")
        p.path(rect_d(CX + s_ * 24 - 12, 216, 24, 12, 3), "#2e3035", width=2)
        p.path(rect_d(CX + s_ * 24 - 6, 214, 12, 8, 1.5), SILVER, width=1.6)
    g = pants(p, c, waist=(46, 26), hip=(52, 72), crotch=(4, 104), hem_out=(42, 152), hem_in=(10, 152), band_h=12, fly=False, crease=False)
    silk(p, g["body"], [[(CX - 30, 60), (CX - 30, 140)], [(CX + 32, 60), (CX + 30, 140)]], WHITE, 8, .18)
    p.path(g["body"], "none")
    p.path(sym_d([(0, 38), (32, 38, 0), (32, 76, 0), (0, 78)], t=.4), shade(c, .05), width=2.2)
    buttons(p, [(CX - 26, 44), (CX + 26, 44), (CX - 26, 70), (CX + 26, 70)], 3.4, SILVER, holes=False)
    for s_ in (-1, 1):
        p.path(poly([(CX + s_ * 9, 144), (CX + s_ * 43, 144), (CX + s_ * 43, 156), (CX + s_ * 9, 156)]), shade(c, -.08), width=2)
        p.path(rect_d(CX + s_ * 38 - 5, 146, 10, 8, 1.5), SILVER, width=1.4)
        buttons(p, [(CX + s_ * 41, y) for y in (122, 132)], 2.4, SILVER, holes=False)
        creases(p, [[(CX + s_ * 20, 100), (CX + s_ * 30, 130)]], dk(c, -.25))


@A("ruff", "Ruff", word="collar", note="a starched, pleated linen neck ruff seen from a little above: a tilted ring of deep figure-of-eight pleats round a small neck opening")
def ruff(p):
    c, sh, ln, dark = "#f8f7f2", "#d9e0e8", "#8794a6", "#66748a"
    cx, cy, rot = 128, 116, -6
    R0, R1, n = (30, 12), (100, 44), 34
    r_ = math.radians(rot)
    def at(a, R, k=1.0, dy=0):
        x, y = R[0] * k * math.cos(a), R[1] * k * math.sin(a)
        return cx + x * math.cos(r_) - y * math.sin(r_), cy + dy + x * math.sin(r_) + y * math.cos(r_)
    p.path(oval_d(cx, cy + 16, R1[0], R1[1], rot), sh, line=ln)
    eo(p, oval_d(cx, cy, R1[0], R1[1], rot) + " " + oval_d(cx, cy, R0[0], R0[1], rot), c, line=ln)
    # every other pleat tube in shadow, running from the neck out to the rim
    tubes = []
    for i in range(0, n, 2):
        a, da = 2 * math.pi * i / n, math.pi / n
        tubes.append(poly([at(a - da * .5, R0, 1.1), at(a + da * .5, R0, 1.1), at(a + da * .8, R1, .95), at(a - da * .8, R1, .95)]))
    with p.clip(oval_d(cx, cy, R1[0], R1[1], rot)):
        p.path(" ".join(tubes), sh, line=False)
    # the outer and inner edges: chains of loops (the open ends of the pleat tubes), back ones first
    def chain(R, k, rx, ry0, ry1, drop, w):
        order = sorted(range(n), key=lambda i: math.sin(2 * math.pi * i / n))
        loops, holes = [], []
        for i in order:
            a = 2 * math.pi * i / n
            fr = (math.sin(a) + 1) / 2
            x, y = at(a, R, k, drop * fr)
            ang = math.degrees(a) + rot + 90
            loops.append(oval_d(x, y, rx, ry0 + ry1 * fr, ang))
            holes.append(oval_d(x, y + 1, rx * .42, (ry0 + ry1 * fr) * .55, ang))
        p.raw('<g fill="%s" stroke="%s" stroke-width="2">%s</g>' % (c, ln, "".join('<path d="%s"/>' % d for d in loops)))
        p.path(" ".join(holes), dark, line=False)
    chain(R1, 1.0, 11, 7, 8, 8, 2)
    chain(R0, 1.12, 5, 3.5, 3, 0, 1.6)
    p.path(oval_d(cx, cy, R0[0] * .82, R0[1] * .72, rot), "#5d6573", line=ln, width=2)
    p.stroke(arc_d(cx, cy + 1, R0[0] * .8, R0[1] * .6, 200, 340), "#3b414c", 3)


def ruff(p):
    c, sh, ln, dark = "#f8f7f2", "#dde3ea", "#8794a6", "#6f7d92"
    cx, cy, rot = 128, 118, -6
    R0, R1 = (34, 15), (98, 46)                   # inner (neck) and outer ellipse radii
    def at(a, R, k=1.0):
        x, y = R[0] * k * math.cos(a), R[1] * k * math.sin(a)
        r = math.radians(rot)
        return cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)
    ring = oval_d(cx, cy, R1[0], R1[1], rot) + " " + oval_d(cx, cy, R0[0], R0[1], rot)
    # the depth of the ruff: its front rim is a band below the ring
    p.path(oval_d(cx, cy + 14, R1[0], R1[1], rot), sh, line=ln)
    eo(p, ring, c, line=ln)
    n = 30
    with p.clip(oval_d(cx, cy, R1[0], R1[1], rot)):
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n
            p.stroke(seg(*at(a, R0, 1.05), *at(a, R1, .92)), sh if i % 2 else ln, 3 if i % 2 else 1.2, .9 if i % 2 else .5)
    # the outer and inner edges: chains of loops, each the open end of a pleat tube with its dark inside; back first
    order = sorted(range(n), key=lambda i: math.sin(2 * math.pi * i / n))
    for i in order:
        a = 2 * math.pi * i / n
        fr = (math.sin(a) + 1) / 2
        x, y = at(a, R1)
        ang = math.degrees(a) + rot + 90
        p.path(oval_d(x, y + 7 * fr, 9.5, 8 + 7 * fr, ang), c if fr > .3 else shade(c, -.04), line=ln, width=2)
        p.path(oval_d(x, y + 7 * fr, 4.5, 3 + 4 * fr, ang), dark, line=False)
    for i in order:
        a = 2 * math.pi * (i + .5) / n
        x, y = at(a, R0, 1.08)
        p.path(oval_d(x, y, 5, 4, math.degrees(a) + rot + 90), c, line=ln, width=1.6)
    p.path(oval_d(cx, cy, R0[0] * .82, R0[1] * .72, rot), "#5d6573", line=ln, width=2)
    p.stroke(arc_d(cx, cy + 1, R0[0] * .8, R0[1] * .6, 200, 340), "#3b414c", 3)


def ruff(p):
    c = "#f7f5ee"
    R = random.Random(2)
    # the ruff's pleats (figure-of-eight sets) round an ellipse, the back half first, then the front
    cx, cy, rx, ry = 128, 132, 92, 52
    n = 28
    order = sorted(range(n), key=lambda i: math.sin(2 * math.pi * i / n))
    for i in order:
        a = 2 * math.pi * i / n
        x, y = cx + rx * .78 * math.cos(a), cy + ry * .78 * math.sin(a)
        k = (math.sin(a) + 1) / 2
        col = shade(c, -.12 + .12 * k)
        p.path(oval_d(x, y + 6, 16, 22, math.degrees(a) + 90), col, line="#9aa5b0", width=2)
        p.path(oval_d(x, y + 6, 8, 12, math.degrees(a) + 90), shade(col, -.12), line="#b7c2cc", width=1.4)
    p.path(oval_d(cx, cy - 4, 32, 17), "#ece8dc", line="#9aa5b0")
    p.path(oval_d(cx, cy - 7, 26, 11), "#6b6458", line="#4a4438", width=2)
    p.stroke(arc_d(cx, cy - 7, 26, 11, 200, 340), "#4a4438", 3)


@A("frock-coat", "Frock coat", "clothes/frock-coat", "coat", note="19th-c. frock coat: fitted waist seam, knee-length full skirts, double-breasted, velvet collar")
def frock_coat(p):
    c, vel = "#2b2e3a", "#3c2a2f"
    sh, pt = (CX + 46, 40), (CX + 38, 84)
    sleeves(p, sh, pt, 102, 76, 24, c, cuff_h=0)
    sk = p.path(sym_d([(0, 124), (36, 124, 0), (52, 170), (66, 228, 0), (30, 232), (0, 232)], t=.7), c)
    p.stroke(seg(CX + 2, 124, CX + 2, 232), outline(c), 2.2)
    creases(p, [[(CX + 30, 140), (CX + 44, 226)], [(CX - 30, 140), (CX - 44, 226)], [(CX + 14, 140), (CX + 20, 228)], [(CX - 14, 140), (CX - 20, 228)]],
            shade(c, .2), 1.6)
    bd = p.path(sym_d([(0, 30), (14, 28, 0), (46, 40, 0), (38, 84, 0), (34, 124, 0), (0, 128)], t=.7), c)
    p.path(poly([(CX - 14, 28), (CX + 14, 28), (CX, 74)]), WHITE)
    p.path(poly([(CX - 6, 34), (CX + 6, 34), (CX + 3, 60), (CX - 3, 60)]), "#4a3a5a", width=1.6)
    lapels(p, CX, 29, 14, 76, 20, vel)
    p.path(sym_d([(0, 120), (36, 120, 0), (36, 128, 0), (0, 130)], t=.4), shade(c, .06), width=2)
    buttons(p, [(CX + s_ * 14, y) for y in (84, 98, 112) for s_ in (-1, 1)], 3.2, "#1f2128", holes=False)
    for s_ in (-1, 1):
        p.circle(CX + s_ * 26, 136, 3.2, "#1f2128", width=1.4)


@A("crinoline", "Crinoline dress", word="dress", note="1860s gown over a hooped crinoline: off-shoulder bodice, a huge bell skirt with flounces")
def crinoline(p):
    c = "#9aa6d6"
    sk = p.path(smooth([(CX - 22, 98), (CX - 60, 128), (CX - 106, 206), (CX - 110, 228, 0), (CX + 110, 228, 0), (CX + 106, 206), (CX + 60, 128),
                        (CX + 22, 98)], t=.8), c)
    for k, (y, w) in enumerate(((140, 70), (172, 92), (204, 108))):
        fl = smooth([(CX - w, y), (CX - w - 6, y + 22), (CX - w * .5, y + 28), (CX, y + 30), (CX + w * .5, y + 28), (CX + w + 6, y + 22), (CX + w, y)],
                    closed=False)
        with p.clip(sk):
            p.path(fl + " L%s,%s Z" % (f(CX + w), f(y - 4)), shade(c, .08 - k * .04), line=outline(c), width=2.4)
            p.stroke(scallop_d([(CX - w - 6, y + 22), (CX, y + 30), (CX + w + 6, y + 22)], 4), WHITE, 2, .8)
    creases(p, [[(CX - 14, 104), (CX - 30, 140)], [(CX + 14, 104), (CX + 30, 140)], [(CX, 104), (CX, 140)]], dk(c, -.2))
    p.path(sk, "none")
    bod = p.path(sym_d([(0, 62), (16, 56), (44, 50, 0), (40, 62), (26, 82), (22, 100, 0), (0, 112, 0)], t=.8), shade(c, .04))
    for s_ in (-1, 1):
        p.path(smooth([(CX + s_ * 40, 50), (CX + s_ * 54, 52), (CX + s_ * 54, 66), (CX + s_ * 38, 64)], t=.9), shade(c, .1))
    lace_band(p, [(CX - 44, 52), (CX - 20, 58), (CX, 64), (CX + 20, 58), (CX + 44, 52)], WHITE, 3)
    for s_ in (-1, 1):
        p.stroke(seg(CX + s_ * 4, 66, CX + s_ * 2, 106), dk(c, -.2), 1.4)
    bowtie(p, CX, 100, 24, 10, "#6a74b8")


@A("flapper-dress", "Flapper dress", word="dress", note="1920s drop-waist shift: sleeveless, beaded, rows of swinging fringe")
def flapper_dress(p):
    c, fr = "#2c2b35", "#d9b350"
    for s_ in (-1, 1):
        p.stroke(seg(CX + s_ * 18, 46, CX + s_ * 24, 26), outline(c), 6); p.stroke(seg(CX + s_ * 18, 46, CX + s_ * 24, 26), fr, 3)
    d = p.path(sym_d([(0, 60), (16, 46, 0), (36, 48, 0), (40, 80), (40, 150), (46, 210, 0), (0, 212)], t=.7), c)
    dots(p, d, (80, 40, 180, 150), 9, 1.4, fr, opacity=.7)
    for y in (150, 178, 206):
        x0 = 40 + (y - 150) * .1
        fringe(p, (CX - x0 - 2, y), (CX + x0 + 2, y), 22, 26, fr, w=1.8, seed=y)
    p.path(sym_d([(0, 140), (40, 136, 0), (40, 148, 0), (0, 152)], t=.4), fr, width=2)
    p.path(regular_d(CX, 144, 9, 8), "#e9eef5", width=1.6)
    p.stroke(smooth([(CX - 16, 48), (CX, 60), (CX + 16, 48)], closed=False), fr, 2, .9)


@A("houppelande", "Houppelande", "clothes/houppelande", "robe", note="a late-medieval gown: a high collar, a belt high on the chest, huge funnel sleeves with dagged edges, fur trim")
def houppelande(p):
    c, fur = "#2f4f8a", "#d9c7a6"
    for s_ in (-1, 1):
        sl = smooth([(CX + s_ * 30, 42), (CX + s_ * 62, 56), (CX + s_ * 100, 150), (CX + s_ * 108, 200, 0), (CX + s_ * 70, 210, 0), (CX + s_ * 54, 150),
                     (CX + s_ * 36, 100)], t=.8)
        p.path(sl, shade(c, -.08))
        pts = resample([(CX + s_ * 108, 200), (CX + s_ * 70, 210)], 9)
        dag = "M%s,%s" % (f(pts[0][0]), f(pts[0][1])) + "".join(" Q%s,%s %s,%s" % (f((a[0] + b[0]) / 2), f((a[1] + b[1]) / 2 + 14), f(b[0]), f(b[1]))
                                                              for a, b in zip(pts, pts[1:]))
        p.path(dag + " Z", shade(c, -.08))
        creases(p, [[(CX + s_ * 50, 70), (CX + s_ * 84, 180)], [(CX + s_ * 44, 90), (CX + s_ * 64, 170)]], dk(c, -.3), 1.8)
    d = gown(p, c, [(0, 34), (18, 30, 0), (34, 42, 0), (32, 90), (44, 150), (66, 228, 0), (0, 232)], t=.75)
    creases(p, [[(CX - 8, 104), (CX - 24, 228)], [(CX + 8, 104), (CX + 24, 228)], [(CX - 24, 104), (CX - 50, 226)], [(CX + 24, 104), (CX + 50, 226)]],
            dk(c, -.3), 1.8)
    p.path(fur_d([(CX - 62, 226), (CX, 232), (CX + 62, 226)], 10, 3, seed=4), fur, line=dk(fur, -.4))
    p.path(fur_d([(CX - 20, 28), (CX, 24), (CX + 20, 28)], 14, 3, seed=5), fur, line=dk(fur, -.4))
    band(p, [(CX - 32, 90), (CX, 94), (CX + 32, 90)], 8, "#8a2b3a", t=.7)
    p.circle(CX, 93, 5, GOLD, width=1.6)


HERALD = ("#c8413a", "#f2c434")


@A("tabard", "Tabard", "clothes/tabard", note="a herald's tabard: front panel and short cape sleeves in made-up quartered arms (no real coat of arms)")
def tabard(p):
    a, b = HERALD
    for s_ in (-1, 1):
        col = a if s_ < 0 else b
        p.path(smooth([(CX + s_ * 30, 30, 0), (CX + s_ * 64, 34), (CX + s_ * 82, 46), (CX + s_ * 84, 96, 0), (CX + s_ * 40, 100, 0)], t=.7), col)
        p.path(regular_d(CX + s_ * 64, 70, 10, 5), b if s_ < 0 else a, width=2)
        stitch(p, smooth([(CX + s_ * 80, 50), (CX + s_ * 80, 92), (CX + s_ * 44, 96)], closed=False), GOLD)
    d = p.path(rect_d(CX - 42, 30, 84, 196, (10, 10, 4, 4)), a)
    with p.clip(d):
        p.rect(CX, 30, 42, 98, b, line=False)
        p.rect(CX - 42, 128, 42, 98, b, line=False)
    p.path(d, "none")
    for x, y, col in ((CX - 21, 78, b), (CX + 21, 176, a), (CX + 21, 78, a), (CX - 21, 176, b)):
        p.path(poly([(x - 12, y + 8), (x, y - 10), (x + 12, y + 8), (x + 6, y + 8), (x, y - 1), (x - 6, y + 8)]), col, width=1.8)
    p.path(sym_d([(0, 31), (14, 30, 0), (8, 40), (0, 44)], t=.8), dk(a, -.35), width=2)
    stitch(p, rect_d(CX - 38, 34, 76, 188, (8, 8, 3, 3)), GOLD)


@A("surcoat", "Surcoat", "clothes/surcoat", note="a knight's long sleeveless surcoat with a made-up chevron charge, belted over a mail shirt (mail sleeves and hem show)")
def surcoat(p):
    c, mail = "#f1ede2", "#9aa3ad"
    ms = sleeves(p, (CX + 40, 40), (CX + 34, 84), 96, 76, 24, mail)
    hem = p.path(rect_d(CX - 46, 168, 92, 30, (0, 0, 6, 6)), mail)
    for d in ms + (hem,):
        with p.clip(d):
            p.raw('<path d="%s" fill="none" stroke="#5d646b" stroke-width="1.2" stroke-dasharray="3 3" opacity=".8"/>' %
                  " ".join(seg(0, y, 256, y) for y in range(30, 232, 4)))
        p.path(d, "none")
    d = gown(p, c, [(0, 36), (16, 30, 0), (38, 38, 0), (36, 90, 0), (44, 150), (56, 228, 0), (10, 230, 0), (6, 160, 0), (0, 160, 0)], t=.6)
    creases(p, [[(CX - 20, 150), (CX - 34, 226)], [(CX + 20, 150), (CX + 34, 226)]], dk(c, -.2), 1.8)
    p.path(poly([(CX - 30, 112), (CX, 70), (CX + 30, 112), (CX + 20, 120), (CX, 92), (CX - 20, 120)]), "#3a5a9a", width=2.2)
    band(p, [(CX - 40, 132), (CX, 136), (CX + 40, 132)], 9, LEATHER, t=.6)
    p.rect(CX - 6, 130, 12, 12, SILVER, r=2, width=1.8)
    p.path(sym_d([(0, 38), (16, 30, 0), (6, 44), (0, 46)], t=.7), mail)


# ---- Asia, the Middle East, India -----------------------------------------------------------------------------------------
def flowers(p, d, box, step, col, r=4.5, seed=0, centre=GOLD):
    """small five-petal blossoms (each petal a round dot) in a staggered grid, clipped to d"""
    from clothinglib import clipbox
    x0, y0, x1, y1 = clipbox(d, box)
    R = random.Random(seed)
    pet, cs = [], []
    j, y = 0, y0 + step * .4
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0) + step * .3
        while x < x1:
            px, py = round(x + R.uniform(-3, 3)), round(y + R.uniform(-3, 3))
            a0 = R.uniform(0, 72)
            for k in range(5):
                a = math.radians(k * 72 + a0)
                pet.append((px + r * .6 * math.cos(a), py + r * .6 * math.sin(a)))
            cs.append((px, py))
            x += step
        y += step * .87; j += 1
    with p.clip(d):
        p.stroke(dots_d([(round(x), round(y)) for x, y in pet]), col, r)
        p.stroke(dots_d(cs), centre, r * .5)


@A("kimono", "Kimono", word="kimono", note="a T-shaped silk kimono, left panel over the right, long hanging sleeves, a wide obi with a cord")
def kimono(p):
    c, lin, obi = "#2c4a7a", "#c8413a", "#d9b350"
    for s_ in (-1, 1):
        sl = p.path(rect_d(CX + (s_ > 0) * 44 - (s_ < 0) * 112, 38, 68, 112, (2, 2, 14, 14) if s_ > 0 else (2, 2, 14, 14)), c)
        flowers(p, sl, (0, 30, 256, 160), 33, "#f2b8c6", seed=1 + s_)
        p.path(sl, "none")
        p.stroke(seg(CX + s_ * 46, 100, CX + s_ * 46, 148), outline(c), 2)
    d = gown(p, c, [(0, 34), (16, 30, 0), (46, 38, 0), (48, 120), (56, 228, 0), (0, 230)], t=.5)
    flowers(p, d, (60, 30, 200, 232), 33, "#f2b8c6", seed=3)
    p.path(d, "none")
    # the right panel under, the left panel over it: their collar bands make a 'y'
    p.path(poly([(CX - 16, 30), (CX + 16, 30), (CX, 76)]), "#f3efe6")
    p.path(ribbon_d([(CX + 14, 26), (CX + 2, 60), (CX - 22, 104)], 10), lin)
    p.path(ribbon_d([(CX - 14, 26), (CX - 4, 56), (CX + 4, 72)], 10), lin)
    p.path(ribbon_d([(CX + 14, 26), (CX + 2, 60), (CX - 22, 104), (CX - 30, 228)], 2), outline(c))
    ob = p.path(rect_d(CX - 49, 104, 98, 40, 3), obi)
    stripes(p, ob, (CX - 50, 104, CX + 50, 144), 1.4, 6, dk(obi, -.2), 0, .6)
    p.path(ob, "none")
    p.stroke(seg(CX - 49, 124, CX + 49, 124), "#8a2b3a", 4)
    p.oval(CX, 124, 6, 5, "#8a2b3a")


@A("hanbok", "Hanbok", word="traditional costume", note="Korean hanbok: a short jeogori jacket with curved sleeves, white collar band and a long tie ribbon, over a full high-waisted chima skirt")
def hanbok(p):
    jc, sk, rb = "#f2d06a", "#c8384e", "#8a2b3a"
    skirt_ = p.path(smooth([(CX - 30, 74), (CX - 70, 140), (CX - 96, 228, 0), (CX + 96, 228, 0), (CX + 70, 140), (CX + 30, 74)], t=.8), sk)
    for x0, x1 in ((CX - 10, CX - 22), (CX + 10, CX + 22), (CX - 26, CX - 60), (CX + 26, CX + 60), (CX - 20, CX - 84), (CX + 20, CX + 84)):
        p.stroke(seg(x0, 100, x1, 224), dk(sk, -.22), 1.6, .7)
    silk(p, skirt_, [[(CX - 40, 100), (CX - 64, 224)], [(CX + 30, 100), (CX + 54, 224)]], WHITE, 8, .2)
    for s_ in (-1, 1):
        sl = p.path(smooth([(CX + s_ * 30, 42, 0), (CX + s_ * 70, 54), (CX + s_ * 102, 70), (CX + s_ * 106, 104), (CX + s_ * 90, 108, 0),
                            (CX + s_ * 60, 96), (CX + s_ * 30, 86, 0)], t=.8), jc)
        p.path(smooth([(CX + s_ * 92, 66), (CX + s_ * 104, 68), (CX + s_ * 108, 104), (CX + s_ * 92, 108)], t=.6), "#5a8ad0")
    jk = p.path(sym_d([(0, 36), (16, 32, 0), (34, 40, 0), (36, 86, 0), (20, 92), (0, 90)], t=.7), jc)
    p.path(poly([(CX - 16, 32), (CX + 16, 32), (CX - 4, 72)]), "#f3efe6")
    p.path(ribbon_d([(CX + 16, 30), (CX + 2, 56), (CX - 14, 84)], 9), "#8a5aa8")
    p.path(ribbon_d([(CX + 16, 30), (CX + 6, 48)], 5), WHITE, line="#8d97a3")
    p.path(ribbon_d([(CX - 16, 30), (CX - 6, 46)], 5), WHITE, line="#8d97a3")
    # the goreum: a bow and two long ribbons
    for pts in ([(CX - 4, 72), (CX - 2, 110), (CX - 10, 150)], [(CX + 2, 72), (CX + 8, 118), (CX + 4, 160)]):
        p.path(ribbon_d(pts, 9), rb)
    p.path(smooth([(CX, 70), (CX - 22, 62), (CX - 22, 78)], t=.9), rb)
    p.oval(CX, 72, 5, 5, rb)


@A("hanfu", "Hanfu", "clothes/ruqun", "robe", note="Chinese ruqun-style hanfu: a cross-collared top with wide flowing sleeves and broad borders, a high-tied long skirt and a sash")
def hanfu(p):
    c, bd, sk, sash = "#bfd8e6", "#2f4f7a", "#e8a8b8", "#8a2b3a"
    skirt_ = p.path(smooth([(CX - 44, 96), (CX - 58, 160), (CX - 74, 228, 0), (CX + 74, 228, 0), (CX + 58, 160), (CX + 44, 96)], t=.8), sk)
    for x0, x1 in ((CX - 10, CX - 16), (CX + 10, CX + 16), (CX - 26, CX - 44), (CX + 26, CX + 44), (CX - 38, CX - 62), (CX + 38, CX + 62)):
        p.stroke(seg(x0, 108, x1, 224), dk(sk, -.2), 1.6, .7)
    p.path(rect_d(CX - 70, 214, 140, 14, (0, 0, 6, 6)), shade(sk, -.12), line=False)
    p.path(skirt_, "none")
    for s_ in (-1, 1):
        sl = p.path(smooth([(CX + s_ * 30, 38, 0), (CX + s_ * 70, 52), (CX + s_ * 104, 72), (CX + s_ * 116, 140), (CX + s_ * 96, 176),
                            (CX + s_ * 70, 160), (CX + s_ * 46, 116), (CX + s_ * 32, 100, 0)], t=.8), c)
        with p.clip(sl):
            p.path(smooth([(CX + s_ * 104, 70), (CX + s_ * 124, 70), (CX + s_ * 124, 190), (CX + s_ * 90, 190), (CX + s_ * 104, 160), (CX + s_ * 110, 130)],
                          t=.8), bd, line=False)
        p.path(sl, "none")
        creases(p, [[(CX + s_ * 50, 62), (CX + s_ * 70, 130)], [(CX + s_ * 70, 66), (CX + s_ * 92, 150)]], dk(c, -.25))
    tp = p.path(sym_d([(0, 32), (16, 30, 0), (34, 38, 0), (40, 108, 0), (0, 110)], t=.6), c)
    p.path(poly([(CX - 16, 30), (CX + 16, 30), (CX, 62)]), "#f3efe6")
    p.path(ribbon_d([(CX + 16, 28), (CX + 4, 62), (CX - 26, 108)], 11), bd)
    p.path(ribbon_d([(CX - 16, 28), (CX - 4, 56)], 11), bd)
    p.path(rect_d(CX - 46, 94, 92, 14, 3), sash)
    for pts in ([(CX - 6, 106), (CX - 10, 150), (CX - 6, 190)], [(CX + 6, 106), (CX + 12, 150), (CX + 8, 196)]):
        p.path(ribbon_d(pts, 8), sash)
    p.oval(CX, 101, 7, 6, sash)


@A("qipao", "Qipao", word="dress", note="a fitted silk qipao: mandarin collar, a curved flap opening with frog fastenings, cap sleeves, side slits")
def qipao(p):
    c, pip = "#b8283a", "#e2b444"
    d = p.path(sym_d([(0, 30), (14, 28, 0), (34, 40, 0), (46, 54, 0), (40, 72, 0), (32, 102), (38, 150), (36, 190), (30, 228, 0), (0, 230)], t=.8), c)
    with p.clip(d):
        for x, y in ((CX - 18, 120), (CX + 14, 170), (CX - 10, 204), (CX + 20, 96), (CX - 22, 70)):
            p.circle(x, y, 9, "none", line=pip, width=1.6)
            p.stroke(regular_star(x, y, 6, 8), pip, 1.2)
    p.path(d, "none")
    silk(p, d, [[(CX - 22, 70), (CX - 16, 140), (CX - 22, 220)], [(CX + 24, 110), (CX + 20, 170)]], WHITE, 6, .25)
    for s_ in (-1, 1):
        p.stroke(seg(CX + s_ * 33, 196, CX + s_ * 31, 228), outline(c), 2.2)
        p.stroke(seg(CX + s_ * 36, 196, CX + s_ * 34, 228), pip, 1.4)
    fl = smooth([(CX - 4, 32), (CX + 10, 48), (CX + 30, 52), (CX + 34, 60)], closed=False)
    p.stroke(fl, pip, 2.2)
    p.stroke(seg(CX + 34, 60, CX + 32, 104), pip, 2.2)
    p.path(sym_d([(0, 18), (14, 18, 0), (15, 32, 0), (0, 34)], t=.5), c)
    p.stroke(smooth([(CX - 14, 31), (CX, 33), (CX + 14, 31)], closed=False), pip, 1.6)
    for x, y in ((CX + 2, 26), (CX + 22, 50), (CX + 34, 72), (CX + 33, 90)):
        p.stroke(seg(x - 6, y, x + 6, y), outline(pip), 5); p.stroke(seg(x - 6, y, x + 6, y), pip, 3)
        p.circle(x - 6, y, 2.4, pip, width=1.2)


@A("sari", "Sari", "clothes/sari", note="a silk sari on an invisible body: pleats tucked at the front, the pallu drawn across and over the left shoulder, a short-sleeved choli, gold borders")
def sari(p):
    c, gd, ch = "#c2306a", "#e2b444", "#7a2a6a"
    # skirt part with the front pleats
    sk = p.path(smooth([(CX - 36, 104), (CX - 46, 160), (CX - 54, 228, 0), (CX + 56, 228, 0), (CX + 46, 160), (CX + 36, 104)], t=.8), c)
    with p.clip(sk):
        p.rect(0, 216, 256, 14, gd, line=False)
        for i in range(-3, 4):
            x = CX - 14 + i * 7
            p.stroke(seg(x, 120, x + i * 4, 228), dk(c, -.3), 1.6)
    p.path(sk, "none")
    pl = p.path(poly([(CX - 30, 120), (CX + 2, 120), (CX + 14, 228), (CX - 40, 228)]), shade(c, .05))
    with p.clip(pl):
        for i in range(8):
            x = CX - 34 + i * 6
            p.stroke(seg(x + 4, 120, x + i * 1.2 - 4, 228), dk(c, -.3), 1.4, .9)
        p.rect(0, 214, 256, 14, gd, line=False)
    p.path(pl, "none")
    # the choli
    for s_ in (-1, 1):
        p.path(smooth([(CX + s_ * 28, 42, 0), (CX + s_ * 46, 48), (CX + s_ * 54, 66), (CX + s_ * 40, 70, 0), (CX + s_ * 30, 62)], t=.8), ch)
    p.path(sym_d([(0, 46), (16, 36, 0), (30, 40, 0), (32, 84, 0), (0, 88)], t=.7), ch)
    p.path(sym_d([(0, 88), (32, 84, 0), (34, 104, 0), (0, 106)], t=.6), "#d9a080", line="#9a6a50")
    # the pallu: from the right hip across the chest and over the left shoulder, hanging behind
    pal = p.path(smooth([(CX - 38, 106), (CX - 20, 98), (CX + 10, 70), (CX + 22, 36), (CX + 40, 36), (CX + 62, 70), (CX + 74, 190, 0),
                         (CX + 50, 200, 0), (CX + 44, 110), (CX + 30, 86), (CX - 10, 116), (CX - 38, 122)], t=.8), c)
    with p.clip(pal):
        p.path(smooth([(CX + 60, 60), (CX + 80, 190), (CX + 70, 210), (CX + 52, 210), (CX + 46, 170)], t=.8), gd, line=False)
        p.stroke(" ".join("M%s,%s h0" % (f(CX + 58 + (y - 120) * .1), f(y)) for y in range(120, 200, 10)), c, 3)
        creases(p, [[(CX - 20, 108), (CX + 14, 82), (CX + 28, 50)], [(CX + 36, 60), (CX + 52, 130)]], dk(c, -.3))
    p.path(pal, "none")
    p.stroke(smooth([(CX - 38, 110), (CX - 6, 96), (CX + 18, 50)], closed=False), gd, 3)


@A("salwar-kameez", "Salwar kameez", "clothes/salwar", note="a long kameez tunic with side slits and an embroidered neck, over loose salwar trousers gathered at the ankle; a dupatta over the shoulders")
def salwar_kameez(p):
    c, sw, du, gd = "#2a8a8a", "#f0e0c0", "#e88aa8", "#e2b444"
    for s_ in (-1, 1):
        leg = p.path(smooth([(CX + s_ * 4, 160), (CX + s_ * 40, 160), (CX + s_ * 46, 196), (CX + s_ * 30, 218), (CX + s_ * 30, 230, 0), (CX + s_ * 8, 230, 0),
                             (CX + s_ * 8, 214), (CX + s_ * 2, 190)], t=.8), sw)
        p.rect(CX + s_ * 19 - 12, 220, 24, 10, shade(sw, -.08), r=2, width=2)
        creases(p, [[(CX + s_ * 14, 176), (CX + s_ * 22, 210)], [(CX + s_ * 30, 172), (CX + s_ * 34, 206)]], dk(sw, -.2))
    for s_ in (-1, 1):
        p.path(ribbon_d([(CX + s_ * 30, 40), (CX + s_ * 40, 90), (CX + s_ * 44, 170)], [14, 26, 26]), shade(du, -.12))
        fringe(p, (CX + s_ * 44 - 12, 170), (CX + s_ * 44 + 12, 170), 6, 8, gd, w=1.8)
    g = top(p, c, neck=(14, 34, 3), shoulder=(44, 40), pit=(38, 80), hem=(46, 198), waist=(36, 118), sleeve=(84, 74, 20), cuff_h=8,
            cuff_fill=gd)
    with p.clip(g["body"]):
        for s_ in (-1, 1):
            p.path(poly([(CX + s_ * 39, 150), (CX + s_ * 43, 150), (CX + s_ * 50, 200), (CX + s_ * 40, 200)]), sw, line=outline(c), width=2)
    p.path(g["body"], "none")
    p.path(sym_d([(0, 70), (14, 34, 0), (20, 36, 0), (8, 76), (0, 80)], t=.7), gd)
    p.path(poly([(CX - 12, 34), (CX + 12, 34), (CX, 64)]), dk(c, -.35))
    dots(p, rect_d(CX - 40, 184, 80, 12), (CX - 40, 184, CX + 40, 196), 8, 1.8, gd)
    p.stroke(seg(CX - 44, 184, CX + 44, 184), gd, 2)
    # the dupatta: a light scarf slung across the chest from shoulder to shoulder, its ends falling behind
    sw_ = smooth([(CX - 44, 42), (CX - 30, 84), (CX, 100), (CX + 30, 84), (CX + 44, 42)], closed=False)
    p.stroke(sw_, outline(du), 17); p.stroke(sw_, du, 14)
    p.stroke(smooth([(CX - 38, 54), (CX - 24, 84), (CX, 94), (CX + 24, 84), (CX + 38, 54)], closed=False), shade(du, -.15), 1.4, .8)
    p.stroke(smooth([(CX - 50, 46), (CX - 34, 90), (CX, 108), (CX + 34, 90), (CX + 50, 46)], closed=False), gd, 2)


@A("dhoti", "Dhoti", "clothes/dhoti", note="a white cotton dhoti on an invisible body: one unstitched cloth wrapped at the waist, a fan of pleats tucked at the centre front, curved drapes to the inside of the knees, uneven hems, a gold border")
def dhoti(p):
    c, gd, ln, fo = "#f6f3ea", "#d9a64a", "#8a7a64", "#c9bfae"
    body = smooth([(CX - 50, 64, 0), (CX + 50, 64, 0), (CX + 58, 100), (CX + 60, 150), (CX + 52, 200), (CX + 48, 222, 0), (CX + 14, 226, 0),
                   (CX + 10, 190), (CX + 6, 156), (CX, 150, 0), (CX - 6, 156), (CX - 10, 184), (CX - 14, 208, 0), (CX - 50, 204, 0),
                   (CX - 56, 166), (CX - 60, 118), (CX - 56, 86)], t=.8)
    d = p.path(body, c, line=ln)
    with p.clip(d):
        # the U-drapes from the waist down to the inside of each knee
        for s_ in (-1, 1):
            p.path(smooth([(CX + s_ * 46, 72), (CX + s_ * 40, 130), (CX + s_ * 14, 156), (CX + s_ * 6, 120), (CX + s_ * 8, 72)], t=.9),
                   "#ece6d8", line=False)
            for k in (1.0, .8, .6):
                p.stroke(smooth([(CX + s_ * (8 + 40 * k), 72), (CX + s_ * (10 + 30 * k), 72 + 64 * k), (CX + s_ * 12, 74 + 84 * k),
                                 (CX + s_ * 6, 72 + 40 * k)], closed=False), fo, 1.8)
        # the gold border along the uneven hems
        p.path(poly([(CX + 10, 214), (CX + 60, 210), (CX + 60, 232), (CX + 10, 232)]), gd, line=False)
        p.path(poly([(CX - 60, 192), (CX - 10, 196), (CX - 10, 232), (CX - 60, 232)]), gd, line=False)
    p.path(d, "none", line=ln)
    # the fan of pleats tucked in at the centre front, its edge bordered in gold
    pl = smooth([(CX - 6, 68, 0), (CX + 8, 68, 0), (CX + 22, 212, 0), (CX + 10, 220), (CX - 4, 214), (CX - 18, 218, 0)], t=.5)
    p.path(pl, c, line=ln)
    with p.clip(pl):
        for i in range(6):
            t0, t1 = i / 6, (i + .5) / 6
            p.path(poly([(CX - 6 + 14 * t0, 68), (CX - 6 + 14 * t1, 68), (CX - 18 + 40 * t1, 220), (CX - 18 + 40 * t0, 220)]), "#e4ddcd", line=False)
        p.stroke(seg(CX + 8, 68, CX + 22, 214), gd, 7)
        p.path(poly([(CX - 30, 206), (CX + 30, 202), (CX + 30, 230), (CX - 30, 230)]), gd, line=False)
    p.path(pl, "none", line=ln)
    # the rolled waist with the tuck
    wb = p.path(rect_d(CX - 52, 56, 104, 14, 6), c, line=ln)
    p.stroke(seg(CX - 50, 63, CX + 50, 63), fo, 1.6)
    p.path(oval_d(CX + 2, 66, 9, 6), "#efe9dc", line=ln, width=2)


def dhoti(p):
    c, gd = "#f6f3ea", "#d9a64a"
    for s_ in (-1, 1):
        leg = p.path(smooth([(CX + s_ * 2, 120), (CX + s_ * 50, 70), (CX + s_ * 56, 140), (CX + s_ * 46, 218), (CX + s_ * 44, 228, 0), (CX + s_ * 10, 228, 0),
                             (CX + s_ * 12, 180), (CX + s_ * 6, 140)], t=.8), c, line="#7d8a98")
        with p.clip(leg):
            p.rect(0, 220, 256, 10, gd, line=False)
        p.path(leg, "none", line="#7d8a98")
        creases(p, [[(CX + s_ * 46, 90), (CX + s_ * 30, 140), (CX + s_ * 22, 200)], [(CX + s_ * 52, 140), (CX + s_ * 40, 210)]], "#c9cfd6")
    p.path(sym_d([(0, 62), (50, 62, 0), (52, 76, 0), (0, 78)], t=.5), c, line="#7d8a98")
    p.stroke(smooth([(CX - 50, 70), (CX, 74), (CX + 50, 70)], closed=False), "#c9cfd6", 1.6)
    # the front pleats tucked in at the waist, falling in a fan
    pl = p.path(poly([(CX - 6, 72), (CX + 10, 72), (CX + 22, 216, 0), (CX - 14, 220)]), shade(c, -.03), line="#7d8a98")
    with p.clip(pl):
        for i in range(6):
            p.stroke(seg(CX - 4 + i * 2.6, 74, CX - 12 + i * 6.5, 222), "#aab4bf", 1.3)
        p.rect(0, 206, 256, 16, gd, line=False)
    p.path(pl, "none", line="#7d8a98")


@A("kaftan", "Kaftan", "clothes/kaftan", note="a long, loose kaftan laid flat to the ankles: long wide sleeves, an embroidered neck slit, embroidered cuffs and hem")
def kaftan(p):
    c, em = "#2f7a8a", "#e2b444"
    g = top(p, c, neck=(13, 22, 3), shoulder=(42, 28), pit=(40, 84), hem=(56, 230), sleeve=(110, 78, 46), cuff_h=11, cuff_fill=em, t=.6)
    creases(p, [[(CX - 30, 100), (CX - 40, 222)], [(CX + 30, 100), (CX + 40, 222)], [(CX - 2, 130), (CX - 4, 220)]], dk(c, -.25), 1.8)
    for s_ in g["sleeves"]:
        creases(p, [[(CX + 56, 60), (CX + 70, 150)], [(CX - 56, 60), (CX - 70, 150)]], dk(c, -.25), 1.8)
    p.path(sym_d([(0, 20), (13, 22, 0), (17, 28, 0), (6, 84, 0), (0, 88)], t=.6), em)
    p.path(poly([(CX - 9, 26), (CX + 9, 26), (CX + 2, 78), (CX - 2, 78)]), dk(c, -.35))
    for y in (36, 50, 64):
        for s_ in (-1, 1):
            p.circle(CX + s_ * (12 - (y - 30) * .1), y, 1.8, "#c8413a", line=False)
    with p.clip(g["body"]):
        p.rect(0, 214, 256, 16, em)
        p.stroke(" ".join("M%s,222 h0" % f(x) for x in range(CX - 56, CX + 60, 8)), "#c8413a", 4)


def kaftan(p):
    c, em = "#2f7a8a", "#e2b444"
    g = top(p, c, neck=(14, 30, 3), shoulder=(48, 36), pit=(46, 100), hem=(62, 228), sleeve=(70, 34, 66), cuff_h=10, cuff_fill=em, t=.6)
    p.path(poly([(CX - 12, 30), (CX + 12, 30), (CX, 76)]), dk(c, -.35))
    eb = p.path(sym_d([(0, 26), (14, 28, 0), (16, 36, 0), (6, 80), (8, 228, 0), (0, 228)], t=.6), em)
    p.path(poly([(CX - 10, 34), (CX + 10, 34), (CX, 72)]), dk(c, -.35))
    for y in range(90, 222, 14):
        p.path(regular_d(CX, y, 5, 4), "#c8413a", width=1.2)
    p.rect(CX - 62, 214, 124, 14, em, r=2)
    p.stroke(" ".join("M%s,221 h0" % f(x) for x in range(CX - 56, CX + 60, 8)), "#c8413a", 4)
    creases(p, [[(CX - 30, 110), (CX - 42, 210)], [(CX + 30, 110), (CX + 42, 210)]], dk(c, -.25), 1.8)


@A("abaya", "Abaya", "clothes/abaya", "robe", note="a plain matte black abaya laid flat: floor length, loose and straight, long wide sleeves, edge-to-edge front with a thin tone-on-tone trim")
def abaya(p):
    c, c2, c3 = "#2a2b30", "#1c1d21", "#3b3c43"
    g = top(p, c, neck=(13, 22, 3), shoulder=(40, 28), pit=(36, 80), hem=(52, 230), sleeve=(114, 74, 32), cuff_h=9, cuff_fill=c3, t=.7)
    with p.clip(g["body"]):
        for s_ in (-1, 1):
            p.path(poly([(CX + s_ * 30, 80), (CX + s_ * 60, 80), (CX + s_ * 60, 232), (CX + s_ * 40, 232)]), c2, line=False)
    for d, k in ((g["sleeves"][0], 1), (g["sleeves"][1], -1)):
        with p.clip(d):
            p.path(poly([(CX + k * 40, 20), (CX + k * 52, 20), (CX + k * 74, 180), (CX + k * 62, 180)]), c2, line=False)
        p.path(d, "none")
    p.path(g["body"], "none")
    creases(p, [[(CX - 20, 100), (CX - 24, 224)], [(CX + 20, 100), (CX + 24, 224)]], c2, 2)
    p.path(sym_d([(0, 26), (13, 22, 0), (7, 34), (0, 38)], t=.8), c2)
    p.stroke(smooth([(CX - 13, 22), (CX - 5, 34), (CX, 38), (CX + 5, 34), (CX + 13, 22)], closed=False), c3, 3)
    p.stroke(seg(CX - 2.5, 38, CX - 2.5, 230) + seg(CX + 2.5, 38, CX + 2.5, 230), c3, 3)
    p.stroke(seg(CX, 38, CX, 230), "#151619", 1.4)


def abaya(p):
    c = "#26272c"
    g = top(p, c, neck=(14, 28, 3), shoulder=(52, 34), pit=(46, 88), hem=(66, 230), sleeve=(98, 60, 46), cuff_h=10, cuff_fill="#33343a",
            flare=1.1, t=.7)
    silk(p, g["body"], [[(CX - 30, 50), (CX - 34, 220)], [(CX + 36, 60), (CX + 42, 220)]], WHITE, 7, .1)
    p.path(g["body"], "none")
    p.path(poly([(CX - 12, 28), (CX + 12, 28), (CX, 50)]), "#121316")
    p.stroke(seg(CX, 50, CX, 230), "#5a5c66", 1.6)
    p.stroke(seg(CX - 3, 50, CX - 3, 230), "#121316", 1.4)
    for P in (sleeve_pts(g["sh"], g["pit"], 98, 60, 46, 1.1, 0, 10)[1], Mx(sleeve_pts(g["sh"], g["pit"], 98, 60, 46, 1.1, 0, 10)[1])):
        p.stroke(seg(*P[0], *P[3]), "#9aa0b0", 1.6, .8)
    stitch(p, smooth([(CX - 14, 30), (CX - 4, 48), (CX, 52), (CX + 4, 48), (CX + 14, 30)], closed=False), "#9aa0b0")
    creases(p, [[(CX - 28, 120), (CX - 40, 224)], [(CX + 28, 120), (CX + 40, 224)], [(CX - 52, 84), (CX - 70, 140)], [(CX + 52, 84), (CX + 70, 140)]],
            "#4a4c55", 1.8)
