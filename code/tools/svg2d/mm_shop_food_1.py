"""mm_shop_food_1.py -- shop goods for the supermarket game: groceries (food/groceries/...) and drinks (food/drinks/...).

Packaged things in front view (a slight 3/4 for boxes), standing on GROUND, each with its own colour identity and a
simple label picture, never lettering or a real brand's look. Parts in packlib.py (bottles, tins, cartons, bags,
pictograms) and kitchenlib.py (lathe profiles)."""
import math
from producelib import stamp
from core import GROUND, asset, shade, outline, mix, smooth, poly, rect_d, oval_d, f
from kitchenlib import TILT, lathe_d, band_d, ring, vessel, r_at, flat_ellipse, GLASS, STEEL, STEEL_D, WOOD, WOOD_D, CERAMIC
from packlib import (lathe, even, cached_clips, WHITE, TOMATO, LEAF, GOLD, CREAM, KRAFT, sit, bottle, glass_bottle, cap, tin, band, carton, pillow_d,
                     crimp, pouch_d, sack_d, tomato, orange, wheat, fish, bowl, paw, bean, bubble, steam, frost, shine)

G, D = "food/groceries/", "food/drinks/"


def A(gr, id_, title, word="-", note=""):
    meta = {}
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    def wrap(fn):
        asset(gr + id_, title, **meta)(lambda p: fn(cached_clips(p)))
        return fn
    return wrap


def frost_pts(x0, y0, x1, y1, n=10, seed=3):
    """frost fleck positions spread over a box (deterministic)"""
    out = []
    for i in range(n):
        a = (i * 0.618 + seed * .13) % 1; b = (i * 0.382 + seed * .29 + i * i * .07) % 1
        out.append((x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, 4 + (i % 3) * 2))
    return out


# ---- groceries: boxes ---------------------------------------------------------------------------------------------------
@A(G, "cereal-box", "Cereal box", "cereal", "tall 3/4 box, yellow, a bowl of flakes as its picture, no text")
def cereal_box(p):
    p.shadow(138, 170)
    col = "#f4c21f"
    fd, td, sd = carton(p, 62, 50, 112, 182, 30, 18, col)
    with p.clip(fd):
        p.rect(50, 40, 140, 34, "#e0452f", line=False)
        p.oval(118, 142, 58, 50, "#3f8fd2", line=False)
        bowl(p, 118, 160, 44, WHITE, "#e8a43a")
        for x, y, r in ((96, 118, 9), (112, 108, 10), (130, 112, 9), (144, 122, 8), (104, 128, 8), (124, 124, 9)):
            p.oval(x, y, r, r * .7, "#f0b84a", rot=x - 120, width=1.6)
        p.circle(136, 96, 6, "#d43b4a", width=1.6)
        p.rect(50, 206, 140, 30, "#e0452f", line=False)
    with p.clip(sd):
        p.rect(170, 20, 40, 50, shade("#e0452f", -.2), line=False)
        p.rect(170, 196, 40, 50, shade("#e0452f", -.2), line=False)
    p.path(fd, "none", line=outline(col))
    p.path(sd, "none", line=outline(col))


@A(G, "sugar-pack", "Sugar", "sugar", "small white box of sugar cubes, pink band, cubes stacked in front")
def sugar_pack(p):
    p.shadow(128, 200)
    col = "#f7f3ee"
    fd, td, sd = carton(p, 50, 92, 120, 140, 34, 22, col, side="#dcd5cc", top="#ffffff")
    pink = "#e2557f"
    with p.clip(fd):
        p.rect(40, 92, 150, 40, pink, line=False)
        p.rect(40, 214, 150, 20, pink, line=False)
        for x, y in ((84, 176), (112, 176), (98, 150)):
            p.box(x, y, 24, 24, 8, 6, WHITE, "#ffffff", "#d9d2c8", width=1.8)
    with p.clip(sd):
        p.rect(160, 60, 60, 52, shade(pink, -.2), line=False)
    p.path(fd, "none", line=outline("#cfc4b6")); p.path(sd, "none", line=outline("#cfc4b6")); p.path(td, "none", line=outline("#cfc4b6"))
    for x, y in ((176, 200), (204, 200), (190, 172)):
        p.box(x, y, 26, 26, 9, 7, WHITE, "#ffffff", "#d6cfc4", width=2.2)


@A(G, "tea-box", "Tea", "tea", "low green box of tea bags, a bag hangs over the front on its string")
def tea_box(p):
    p.shadow(130, 216)
    col = "#3f9a5a"
    fd, td, sd = carton(p, 30, 112, 160, 120, 40, 28, col)
    with p.clip(fd):
        p.rect(20, 112, 180, 22, "#e9d9a8", line=False)
        p.rect(20, 210, 180, 24, "#e9d9a8", line=False)
        p.oval(88, 172, 30, 26, "#f3ecd8", line=False)
        p.leaf((74, 186), (102, 152), 22, "#2f7a44", width=2)
        p.leaf((92, 190), (112, 166), 16, "#57b06a", width=2)
    p.path(fd, "none", line=outline(col))
    # the bag: string from the open top, over the front edge, tag and bag hanging on the front
    p.stroke("M150,100 C154,108 156,118 156,128 L156,146", "#f1ece0", 2.6)
    p.stroke("M150,100 C154,108 156,118 156,128 L156,146", "#8a7a5a", 1)
    p.rect(140, 146, 32, 46, "#f1e6c8", r=3, width=2.4)
    p.path(poly([(140, 158), (172, 158)]), "none", line="#c9b88e", width=2)
    p.oval(156, 176, 9, 9, "#9a6a34", line=False, opacity=.6)
    p.rect(166, 92, 20, 14, "#e4473a", r=2, width=2)
    p.stroke("M150,100 L168,99", "#8a7a5a", 1.2)


@A(G, "washing-powder", "Washing powder", "detergent", "big blue box with a carry handle on top, bubbles and a shirt")
def washing_powder(p):
    p.shadow(132, 196)
    col = "#2f82d6"
    # the handle first (behind the top edge)
    fd, td, sd = carton(p, 46, 70, 150, 162, 32, 20, col)
    p.tube("M96,61 C98,20 172,20 174,61", "#f4f4f2", 11, line="#7d8a96", width=2.6)
    p.rect(88, 56, 16, 8, "#e2e4e6", r=3, line="#7d8a96", width=2)
    p.rect(166, 56, 16, 8, "#e2e4e6", r=3, line="#7d8a96", width=2)
    with p.clip(fd):
        p.rect(40, 186, 170, 50, "#f0c430", line=False)
        p.path(smooth([(40, 190), (90, 176), (140, 188), (200, 176), (200, 200), (40, 200)], t=.7), "#f0c430", line=False)
        shirt = poly([(98, 104), (110, 98), (126, 104), (142, 98), (154, 104), (168, 122), (156, 130), (150, 122), (150, 168),
                      (104, 168), (104, 122), (98, 130), (86, 122)])
        p.path(shirt, WHITE, width=2.4)
        p.path(poly([(114, 100), (126, 112), (138, 100)]), "#d9e7f4", width=1.8)
        for x, y, r in ((74, 104, 11), (66, 134, 8), (182, 104, 9), (184, 146, 12), (80, 158, 7)):
            bubble(p, x, y, r)
    with p.clip(sd):
        p.rect(190, 150, 50, 90, shade("#f0c430", -.2), line=False)
    p.path(fd, "none", line=outline(col)); p.path(sd, "none", line=outline(col))


@A(G, "frozen-pizza", "Frozen pizza", "pizza", "thin square box standing up, deep red with frost, a round pizza as its picture")
def frozen_pizza(p):
    p.shadow(130, 200)
    col = "#a8282e"
    fd, td, sd = carton(p, 40, 70, 160, 162, 16, 12, col)
    with p.clip(fd):
        p.rect(30, 70, 180, 14, "#1f2b4a", line=False)
        p.rect(30, 218, 180, 16, "#1f2b4a", line=False)
        p.circle(120, 152, 60, "#e2a24a", width=2.6)
        p.circle(120, 152, 50, "#d8432c", line=False)
        for x, y in ((100, 130), (138, 128), (120, 152), (96, 166), (144, 168), (122, 182)):
            p.circle(x, y, 9, "#b52a2a", width=1.6)
        for x, y in ((112, 140), (132, 150), (106, 152), (146, 144), (128, 168), (110, 178)):
            p.path(oval_d(x, y, 6, 3.5, x * 7 % 180), "#fff4c4", line=False)
        for x, y in ((90, 146), (150, 156), (118, 120)):
            p.leaf((x, y), (x + 8, y - 6), 6, "#3f8a3a", width=1.2)
        frost(p, fd, frost_pts(44, 74, 200, 232, 12))
        p.path(poly([(30, 70), (90, 70), (30, 126)]), WHITE, line=False, opacity=.35)
    p.path(fd, "none", line=outline(col))


# ---- groceries: bags ---------------------------------------------------------------------------------------------------
@A(G, "crisps", "Crisps", "crisps", "puffy yellow bag with crimped seals and a chip picture, a few chips in front")
def crisps(p):
    p.shadow(128, 210)
    col = "#f4c62a"
    d = pillow_d(128, 52, 212, 140, .12)
    p.path(d, col)
    with p.clip(d):
        p.rect(40, 40, 180, 40, "#e0452f", line=False)
        p.path(smooth([(40, 196), (100, 182), (160, 194), (220, 180), (220, 230), (40, 230)], t=.8), "#e0452f", line=False)
        p.path(band_d([(52, 70), (212, 70)], 128, .55, 1.4), "#000", line=False, opacity=.12)
        p.path(band_d([(52, 70), (212, 70)], 128, -.78, -.6), WHITE, line=False, opacity=.45)
        for x, y, r in ((112, 136, 0), (142, 128, 20), (126, 154, -15)):
            p.path(smooth([(x - 22, y), (x - 8, y - 14), (x + 18, y - 10), (x + 22, y + 4), (x + 4, y + 14), (x - 16, y + 10)]),
                   "#f6dc8a", width=2.2)
    p.path(d, "none", line=outline(col))
    crimp(p, 128, 56, 140, 10, "#e0452f", up=True)
    crimp(p, 128, 208, 140, 10, "#e0452f", up=False)
    for x, y, rot in ((52, 224, -14), (198, 222, 10), (176, 228, -4)):
        p.path(oval_d(x, y, 16, 8, rot), "#f2d27a", width=2.2)


@A(G, "frozen-peas", "Frozen peas", note="frosty pale blue bag of green peas, a pod as its picture")
def frozen_peas(p):
    p.shadow(128, 200)
    col = "#bfe3ef"
    d = pillow_d(128, 50, 214, 132, .1)
    p.path(d, col)
    with p.clip(d):
        p.rect(40, 40, 180, 30, "#2f8a4a", line=False)
        p.path(band_d([(52, 66), (212, 66)], 128, .5, 1.4), "#5a8aa0", line=False, opacity=.25)
        pod = smooth([(80, 160, 0), (112, 126), (160, 112), (182, 104, 0), (164, 132), (120, 156)])
        p.path(pod, "#58ad3e", width=2.4)
        for i in range(4):
            p.circle(108 + i * 18, 145 - i * 9, 9.5, "#7cc94e", width=2)
        for x, y in ((90, 196), (112, 190), (138, 198), (164, 188), (100, 176), (176, 174)):
            p.circle(x, y, 8, "#6dbd45", width=2)
        frost(p, d, frost_pts(60, 70, 200, 214, 14, 5))
        p.path(band_d([(52, 66), (212, 66)], 128, -.78, -.6), WHITE, line=False, opacity=.55)
    p.path(d, "none", line=outline("#7fb3c6"))
    crimp(p, 128, 54, 132, 9, "#2f8a4a", up=True)
    crimp(p, 128, 210, 132, 9, "#cfe9f2", up=False)


def _penne(p, cx, cy, ang, col, L=34, w=13):
    """a penne quill: a slanted-cut tube, its pale cut face and dark hole at the right end, two ridges"""
    h = w / 2
    with p.group("translate(%s %s) rotate(%s)" % (f(cx), f(cy), f(ang))):
        p.poly([(-L / 2 + 5, -h), (L / 2 + 5, -h), (L / 2 - 5, h), (-L / 2 - 5, h)], col, width=2.4)
        p.oval(L / 2, 0, h * 1.05, 4.2, shade(col, .25), rot=-62, line=outline(col), width=2)
        p.oval(L / 2, 0, h * .55, 2.2, "#7a4e12", rot=-62, line=False)


@A(G, "pasta", "Pasta", "pasta", "clear bag of penne with a blue header, a few spaghetti lying in front")
def pasta(p):
    p.shadow(128, 210)
    film = "#e9f1f4"
    d = smooth([(64, 70, 0), (192, 70, 0), (198, 150), (194, 216, 0), (62, 216, 0), (58, 150)], t=.7)
    p.path(d, film, line=False)
    pen = "#efc65a"
    with p.clip(d):
        pieces = [(84, 92, 30), (128, 86, -28), (172, 94, 24), (98, 118, -22), (146, 116, 34), (186, 128, -30), (72, 136, 18),
                  (116, 140, -35), (160, 140, 20), (84, 200, -26), (128, 198, 28), (172, 202, -20), (100, 214, 12), (150, 216, -32)]
        for i, (x, y, a) in enumerate(pieces):
            _penne(p, x, y, a, pen if i % 3 else shade(pen, -.1))
        p.rect(40, 150, 180, 36, "#2f6fb8", line=False)
        wheat(p, 128, 168, 15, "#f2d16a", rot=90)
        p.path(poly([(66, 80), (82, 80), (74, 214), (64, 214)]), WHITE, line=False, opacity=.5)
    p.path(d, "none", line="#8fa9b4")
    p.rect(58, 52, 140, 22, "#2f6fb8", r=3)
    p.circle(128, 62, 5, "#ffffff", line=outline("#2f6fb8"), width=2)
    for i, (x0, y0, x1, y1) in enumerate(((24, 230, 120, 214), (34, 232, 136, 220), (30, 226, 116, 208))):
        p.tube("M%d,%d L%d,%d" % (x0, y0, x1, y1), "#efcf72", 3, line=outline("#efc65a"), width=1.2)


@A(G, "rice-bag", "Rice", "rice", "cloth sack of rice tied with a string, a deep green label with a bowl of rice, grains spilling in front")
def rice_bag(p):
    p.shadow(128, 200)
    col = "#efe4cb"
    d = sack_d(128, 40, 222, 150)
    p.path(smooth([(104, 54), (92, 34), (112, 40), (128, 28), (144, 40), (164, 34), (152, 54)], t=.9), shade(col, -.06))
    p.path(d, col)
    with p.clip(d):
        p.path(band_d([(60, 70), (222, 70)], 128, .5, 1.4), shade(col, -.15), line=False)
        for y in range(60, 222, 14):
            p.stroke("M40,%d L220,%d" % (y, y + 2), shade(col, -.1), 1.2, opacity=.7)
        p.rect(40, 104, 180, 8, "#2f7a3e", line=False)
        p.rect(40, 200, 180, 8, "#2f7a3e", line=False)
        p.rect(72, 118, 112, 76, "#2f7a3e", r=10, width=2.6)
        p.path(smooth([(96, 156, 0), (160, 156, 0), (152, 174), (128, 182), (104, 174)], t=.8), WHITE, line="#3a4a3a", width=2.4)
        p.path(smooth([(98, 156, 0), (106, 140), (128, 134), (150, 140), (158, 156, 0)], t=.8), "#f8f6ee", line="#3a4a3a", width=2.2)
        for x, y, r in ((114, 146, 20), (128, 142, -10), (142, 148, 30), (122, 151, -30), (136, 152, 10)):
            p.path(oval_d(x, y, 5, 2.6, r), WHITE, line="#6a6a5a", width=1.4)
    p.path(d, "none", line=outline(col))
    p.tube("M100,56 C114,62 142,62 156,56", "#9a6b3a", 4, width=1.5)
    for i in range(16):
        x = 150 + (i * 37 % 60); y = 226 + (i * 13 % 8)
        p.path(oval_d(x, y, 6, 3.2, i * 40 % 180), WHITE, line="#6a5a3e", width=1.8)


@A(G, "flour-bag", "Flour", "flour", "paper bag of flour, top folded over into a flap, red bands, ears of wheat")
def flour_bag(p):
    p.shadow(130, 170)
    col = "#f6f1e4"
    red = "#b8432f"
    # folded paper top: the gusset pinched into a flat fin, folded over toward the front
    p.poly([(174, 62), (196, 48), (192, 36), (176, 44)], "#d6cbb2")
    p.poly([(68, 62), (174, 62), (176, 44), (72, 44)], "#fbf8ef")
    fd = rect_d(68, 62, 106, 170)
    sd2 = poly([(174, 62), (196, 48), (196, 218), (174, 232)])
    p.path(sd2, "#ddd3bd")
    p.poly([(174, 62), (196, 48), (186, 74)], "#c9bc9f", width=2)
    p.path(fd, col)
    flap = poly([(66, 60), (176, 60), (176, 82), (161, 86), (147, 82), (134, 86), (121, 82), (108, 86), (95, 82), (81, 86), (66, 82)])
    p.path(flap, "#f0e8d4", line=outline("#cfc3a8"), width=2.6)
    p.stroke("M70,52 L174,52", "#d8ceb8", 2)
    sd = sd2
    with p.clip(fd):
        p.rect(60, 96, 130, 16, red, line=False)
        p.oval(121, 160, 34, 34, "#f2d98a", line=False)
        wheat(p, 112, 162, 30, "#d6a43a", rot=-12)
        wheat(p, 132, 166, 26, "#e0b44a", rot=14)
        p.rect(60, 212, 130, 22, red, line=False)
        for x, y in ((80, 76), (150, 132), (90, 200)):
            p.oval(x, y, 3, 2, "#e6dcc4", line=False)
    p.path(fd, "none", line=outline("#cfc3a8")); p.path(sd, "none", line=outline("#cfc3a8"))
    p.path(smooth([(176, 232), (196, 222), (220, 222), (232, 232)], t=.8), WHITE, line="#d8cdb4", width=2)


@A(G, "coffee-pack", "Coffee", "coffee", "hard vacuum brick of ground coffee, dark brown with a gold band, beans in front")
def coffee_pack(p):
    p.shadow(122, 176)
    col = "#4a2c1d"
    fd, td, sd = carton(p, 64, 66, 96, 166, 26, 16, col)
    with p.clip(fd):
        p.rect(56, 140, 120, 30, GOLD, line=False)
        p.stroke("M56,144 L176,144 M56,166 L176,166", shade(GOLD, -.3), 2)
        p.path(smooth([(72, 72), (90, 90), (80, 110), (96, 130)], closed=False), "none", line=shade(col, .18), width=2)
        p.path(smooth([(140, 200), (124, 214), (148, 226)], closed=False), "none", line=shade(col, .18), width=2)
        p.oval(112, 108, 16, 11, "#8b5a34", rot=-30, width=2)
        p.stroke("M100,114 C108,106 116,110 124,102", "#3a2014", 2)
        shine(p, fd, 70, 80, .25)
    with p.clip(td):
        for x in range(68, 190, 12):
            p.stroke("M%d,66 L%d,50" % (x, x + 20), shade(col, .1), 1.4)
    p.path(fd, "none", line=outline(col))
    for x, y, r in ((176, 222, -20), (198, 226, 25), (186, 208, 70), (210, 212, -40), (60, 228, 10)):
        bean(p, x, y, 10, r)


@A(G, "breakfast-muesli", "Muesli", "muesli", "kraft-paper stand-up pouch with a window of oats and raisins, a few oats spilled")
def breakfast_muesli(p):
    p.shadow(128, 190)
    col = KRAFT
    d = pouch_d(128, 46, 228, 130)
    p.path(d, col)
    with p.clip(d):
        p.path(band_d([(46, 70), (228, 70)], 128, .5, 1.4), shade(col, -.15), line=False)
        p.rect(50, 46, 160, 16, shade(col, -.12), line=False)
        for y in range(48, 62, 4): p.stroke("M50,%d L210,%d" % (y, y), shade(col, -.28), 1)
        win = rect_d(84, 112, 88, 84, 24)
        p.path(win, "#f3e6c8", line=False)
        with p.clip(win):
            for i in range(42):
                x = 84 + (i * 29 % 88); y = 112 + (i * 17 % 84)
                if i % 5 == 0: p.oval(x, y, 5, 4, "#6a2a3a", line=False)
                elif i % 7 == 0: p.oval(x, y, 4, 3, "#c4903a", line=False)
                else: p.path(oval_d(x, y, 6, 4, i * 33 % 180), "#e8cf96", line="#b9965a", width=1.2)
        p.path(win, "none", line=shade(col, -.35), width=2.5)
        p.rect(84, 206, 88, 10, "#d8472f", r=3, line=False)
    p.path(d, "none", line=outline(col))
    for x, y, r in ((196, 226, 20), (210, 230, -30), (54, 230, 60)):
        p.path(oval_d(x, y, 7, 4, r), "#e8cf96", line="#b9965a", width=1.4)
    p.oval(222, 226, 5, 4, "#6a2a3a", line=False)


# ---- groceries: tins and jars -------------------------------------------------------------------------------------------
@A(G, "tinned-tomatoes", "Tinned tomatoes", note="short wide tin with a green label of chopped tomatoes, ring pull; unlike the tall red tin can")
def tinned_tomatoes(p):
    p.shadow(128, 160)
    r = 64
    d, prof = tin(p, 128, 96, sit(r), r, "#2f8a3e", ring_pull=True)
    band(p, prof, 116, 136, "#f3ecd6", d)
    band(p, prof, 196, 206, "#f3ecd6", d)
    with p.clip(d):
        tomato(p, 116, 168, 22)
        p.path(smooth([(138, 176), (150, 160), (164, 170), (158, 186)]), "#d23a2a", width=2)
        p.path(smooth([(144, 172), (152, 166), (158, 176)]), "#f07a5a", line=False)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.15)
        p.path(band_d(prof, 128, -.78, -.58), WHITE, line=False, opacity=.3)
    p.path(d, "none", line=outline("#2f8a3e"))


@A(G, "tinned-fish", "Tinned fish", "sardine", "flat oblong tin opened, lid rolled back on its key, sardines in oil")
def tinned_fish(p):
    p.shadow(128, 220, y=GROUND - 2)
    tinc = "#c7ced6"
    x0, x1, y0, y1 = 30, 226, 130, 210
    side = rect_d(x0, y0 + 14, x1 - x0, y1 - y0, 30)
    p.path(side, shade(tinc, -.22))
    top = rect_d(x0, y0, x1 - x0, y1 - y0, 30)
    p.path(top, tinc)
    inner = rect_d(x0 + 10, y0 + 8, x1 - x0 - 20, y1 - y0 - 16, 22)
    p.path(inner, "#d9b456", line=STEEL_D, width=2)
    with p.clip(inner):
        for i in range(4):
            cy = 150 + i * 15
            fish(p, 126 + (i % 2) * 6, cy, 54, "#9fb2c0", face=1 if i % 2 else -1)
        p.rect(0, 120, 256, 10, "#c69a3a", line=False, opacity=.5)
    # lid rolled back at the far edge, on its key
    lid = smooth([(x0 + 22, y0 + 4, 0), (x0 + 30, 96), (x0 + 60, 70), (x1 - 40, 66), (x1 - 18, 88), (x1 - 22, y0 + 4, 0)], t=.8)
    p.path(lid, "#e2463a")
    with p.clip(lid):
        p.path(lid, "#d9dee4", line=False, opacity=0)
        p.path(smooth([(60, 74), (200, 70), (200, 110), (60, 116)]), shade("#e2463a", .2), line=False)
        fish(p, 128, 96, 30, "#f3ecd6")
    p.path(lid, "none", line=outline("#e2463a"))
    p.tube("M%d,%d L%d,%d" % (x0 + 22, y0 + 4, x1 - 22, y0 + 4), STEEL, 10, line=STEEL_D, width=2)
    p.tube("M%d,%d L%d,%d" % (x1 - 22, y0 + 4, x1 + 6, y0 - 4), STEEL, 4, line=STEEL_D, width=2)
    p.oval(x1 + 12, y0 - 6, 9, 6, STEEL, line=STEEL_D, width=2.4)
    p.oval(x1 + 12, y0 - 6, 4, 2.5, shade(STEEL, -.3), line=False)


def _gingham(p, d, red="#d8343a", step=12, x0=40, x1=220, y0=20, y1=140):
    with p.clip(d):
        for x in range(x0, x1, step * 2):
            p.rect(x, y0, step, y1 - y0, red, line=False, opacity=.55)
        for y in range(y0, y1, step * 2):
            p.rect(x0, y, x1 - x0, step, red, line=False, opacity=.55)


@A(G, "jam-jar", "Jam", "jam", "squat jar of red jam, a gingham cloth over the lid tied with a string, strawberry label")
def jam_jar(p):
    p.shadow(128, 160)
    ln = "#7fa2ae"
    prof = [(104, 52), (114, 60), (128, 70), (200, 70), (sit(64), 64)]
    d = lathe(prof)
    p.path(d, GLASS, line=False)
    with p.clip(d):
        p.path(lathe([(118, 64), (200, 68), (sit(62), 62)]), "#c21f36", line=False)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.18)
        p.path(band_d(prof, 128, -.8, -.62), WHITE, line=False, opacity=.55)
        p.oval(128, 170, 38, 30, "#f6efdc", width=2.4)
        p.path(smooth([(116, 160), (140, 160), (136, 180), (128, 188, 0), (120, 180)]), "#e23a3a", width=2)
        p.leaf((128, 160), (116, 152), 8, LEAF, width=1.4); p.leaf((128, 160), (140, 152), 8, LEAF, width=1.4)
    p.path(d, "none", line=ln)
    # the cloth: a dome over the lid with a scalloped skirt
    sk = [(48, 112, 0)]
    for i in range(8):
        x = 48 + i * 20
        sk += [(x + 10, 128 if i % 2 else 124), (x + 20, 114, 0)]
    cloth = smooth([(54, 104), (70, 80), (100, 68), (156, 68), (186, 80), (202, 104)] + list(reversed(sk)), t=.8)
    p.path(cloth, "#fbf5ee")
    _gingham(p, cloth)
    with p.clip(cloth): p.path(smooth([(150, 60), (220, 80), (220, 140), (170, 140)]), "#000", line=False, opacity=.1)
    p.path(cloth, "none", line="#8a2a2e")
    p.tube("M58,106 C90,116 166,116 198,106", "#b98a4a", 4, width=1.4)
    p.tube("M186,110 C196,124 186,136 192,146", "#b98a4a", 3, width=1.2)


@A(G, "honey-jar", "Honey", "honey", "hexagonal jar of golden honey, a wooden honey dipper leaning on it")
def honey_jar(p):
    p.shadow(124, 190)
    gold = "#eba52a"
    # hex jar seen face on: a wide centre face and two narrow side faces
    xl, xm0, xm1, xr = 50, 76, 156, 182
    yt, yb = 92, 228
    left = poly([(xl, yt + 8), (xm0, yt), (xm0, yb), (xl, yb - 6)])
    mid = poly([(xm0, yt), (xm1, yt), (xm1, yb), (xm0, yb)])
    right = poly([(xm1, yt), (xr, yt + 8), (xr, yb - 6), (xm1, yb)])
    p.path(left, shade(gold, .1)); p.path(right, shade(gold, -.2)); p.path(mid, gold)
    with p.clip(mid):
        p.rect(80, 98, 12, 130, WHITE, line=False, opacity=.35)
        p.rect(xm0, 138, 80, 52, "#f6efdc", line=False)
        hexes = [(104, 156), (120, 156), (112, 170), (128, 170), (136, 156)]
        for x, y in hexes: p.path(poly([(x - 8, y), (x - 4, y - 7), (x + 4, y - 7), (x + 8, y), (x + 4, y + 7), (x - 4, y + 7)]), "#f2c24a", width=1.6)
        p.oval(98, 180, 8, 5, "#e0a72a", line=False)
    p.path(mid, "none", line=outline(gold))
    # lid
    p.path(poly([(xl + 2, yt + 4), (xm0, yt - 2), (xm1, yt - 2), (xr - 2, yt + 4), (xr - 2, yt - 18), (xm1, yt - 24),
                 (xm0, yt - 24), (xl + 2, yt - 18)]), "#8a5a2a")
    p.path(poly([(xl + 2, yt - 18), (xm0, yt - 24), (xm1, yt - 24), (xr - 2, yt - 18), (xm1, yt - 12), (xm0, yt - 12)]), "#a8743a", width=2)
    # the dipper leaning on the right
    p.path(smooth([(204, 228), (222, 220), (240, 226), (226, 232)]), gold, width=2)
    with p.group("rotate(-20 222 212)"):
        p.rect(217, 104, 10, 84, WOOD, r=5)
        for y in (184, 196, 208):
            p.oval(222, y, 16, 6.5, WOOD_D if y % 8 else WOOD)
        p.oval(222, 216, 11, 8, WOOD)
        p.path(smooth([(212, 184), (232, 184), (234, 206), (222, 224), (210, 206)]), gold, line=outline(gold), width=2, opacity=.85)


@A(G, "spice-jars", "Spices", "spice", "three small glass spice jars, red paprika, yellow curry and brown cinnamon, black lids")
def spice_jars(p):
    p.shadow(128, 216)
    def jar(cx, top, h, r, spice):
        yb = sit(r) if top else 0
        prof = [(top, r), (yb, r)]
        d = lathe(prof, cx)
        p.path(d, GLASS, line=False)
        with p.clip(d):
            p.rect(0, top + 16, 256, 256, spice, line=False)
            for i in range(10):
                p.circle(cx - r + (i * 17 % (2 * r)), top + 30 + (i * 23 % (yb - top - 40)), 2, shade(spice, -.25), line=False)
            p.rect(cx - r, top + h * .42, 2 * r, h * .3, "#f6efdc", line=False)
            p.circle(cx, top + h * .57, r * .3, spice, width=1.8)
            p.path(band_d(prof, cx, .5, 1.3), "#000", line=False, opacity=.16)
            p.path(band_d(prof, cx, -.8, -.6), WHITE, line=False, opacity=.55)
        p.path(d, "none", line="#6f8f99")
        cap(p, cx, top + 2, r + 2, 22, "#2f3236", ribs=6)
    jar(62, 96, sit(36) - 96, 36, "#c8361f")
    jar(194, 96, sit(36) - 96, 36, "#7a4423")
    jar(128, 76, sit(40) - 76, 40, "#e8b21f")


@A(G, "olive-oil", "Olive oil", "oil", "tall slender dark green glass bottle of golden oil, olive sprig label, gold cap")
def olive_oil(p):
    p.shadow(128, 100)
    prof = [(44, 11), (54, 12), (70, 14), (96, 30), (112, 34), (sit(34), 34)]
    glass = "#3f6a2a"
    d = glass_bottle(p, prof, glass, "#a8a83a", 74)
    with p.clip(d):
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.2)
        p.rect(80, 140, 96, 56, "#f6efdc", line=False)
        p.stroke("M110,184 C120,170 134,160 150,152", "#5d6a2a", 2.4)
        for x, y, a in ((118, 172, 1), (128, 164, -1), (140, 158, 1)):
            p.leaf((x, y), (x + 10 * a, y - 12), 7, "#6f8a3a", width=1.4)
        p.oval(124, 180, 6, 8, "#4a5a20", line=False); p.oval(140, 172, 6, 8, "#4a5a20", line=False)
        p.rect(80, 140, 96, 4, GOLD, line=False); p.rect(80, 192, 96, 4, GOLD, line=False)
    p.path(d, "none", line=outline(glass))
    cap(p, 128, 50, 14, 22, GOLD, ribs=7)


@A(G, "ketchup", "Ketchup", "ketchup", "red squeeze bottle standing upside down on its white flip cap, tomato on a cream label")
def ketchup(p):
    p.shadow(128, 110)
    red = "#d22a24"
    # upside down: the round end up, tapering to the cap at the bottom
    prof = [(44, 30), (60, 46), (110, 50), (160, 46), (186, 30), (196, 22)]
    d = bottle(p, prof, red, sheen=(-.7, -.48), light=.4)
    p.oval(128, 44, 30, 9, shade(red, .1), line=outline(red))
    with p.clip(d):
        p.oval(128, 118, 36, 34, "#f6efdc", width=2.4)
        tomato(p, 128, 122, 20)
    p.path(d, "none", line=outline(red))
    cp = [(192, 24), (204, 27), (sit(28), 28)]
    cd = bottle(p, cp, "#f6f4ef", side=-.14, sheen=(-.7, -.5), line="#8f897e")
    with p.clip(cd):
        p.stroke("M96,212 C112,%s 144,%s 160,212" % (212 + 8, 212 + 8), "#a39c90", 2.4)


@A(G, "noodles", "Instant noodles", "noodle", "orange cup-noodle pot, foil lid peeled back over wavy noodles, a noodle bowl with chopsticks on the label, steam")
def noodles(p):
    p.shadow(128, 150)
    col = "#f08a24"
    prof = [(98, 66), (sit(46), 46)]
    v = vessel(p, even(prof), col, open_=True, inside="#f2d98a", contents="#f2c45a", depth=.25)
    with p.clip(v["d"]):
        p.rect(40, 138, 180, 40, WHITE, line=False)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.12)
        p.path(smooth([(104, 154), (128, 148), (152, 154)], closed=False), "none", line="#e2a52a", width=1)
        p.path(smooth([(102, 154, 0), (154, 154, 0), (146, 168), (128, 173), (110, 168)], t=.8), "#c8402a", line=outline("#c8402a"), width=2)
        for k in range(3):
            p.stroke("M%d,%d c4,-5 8,5 12,0 s8,5 12,0" % (108 + k * 4, 150 - k * 3 + 1, ), "#f2c23a", 2.4)
        p.stroke("M138,152 L160,136 M142,154 L166,140", "#5a3a22", 2.6)
    rx, ry = 66, 66 * TILT
    with p.clip(oval_d(128, 98, rx - 2, ry - 1)):
        for row, y in enumerate((88, 100, 112)):
            for k in range(7):
                x = 62 + k * 20 + row * 8
                p.stroke("M%d,%d c5,-7 10,7 15,0" % (x, y), "#e3a72e", 3)
    # foil lid peeled back over the far rim
    lid = smooth([(86, 84, 0), (170, 84, 0), (178, 58), (158, 30), (112, 26), (88, 48)], t=.8)
    p.path(lid, "#d9dee4", line=STEEL_D)
    p.path(smooth([(102, 44), (152, 38), (162, 60), (106, 66)]), "#e04a2a", line=False)
    p.stroke("M86,84 L170,84", STEEL_D, 3)
    steam(p, 196, 92, 52, 2, 18)


@A(G, "salt-pack", "Salt", "salt", "round salt canister, white with a navy top band and a metal pouring spout, a salt shaker and a heap of grains on its label")
def salt_pack(p):
    p.shadow(128, 140)
    col = "#f4f6f8"
    r = 52
    prof = [(62, r), (sit(r), r)]
    d = bottle(p, prof, col, side=-.12)
    band(p, prof, 62, 98, "#24407a", d)
    band(p, prof, 206, 240, "#24407a", d)
    with p.clip(d):
        p.oval(128, 156, 34, 40, "#d3e3f4", line=False)
        p.path(smooth([(104, 176, 0), (106, 154), (114, 144), (142, 144), (150, 154), (152, 176, 0)], t=.8), WHITE, line="#5a6f8e", width=2.2)
        p.path(smooth([(108, 146, 0), (110, 132), (128, 124), (146, 132), (148, 146, 0)], t=.8), "#aeb8c4", line="#5a6f8e", width=2.2)
        for hx, hy in ((120, 134), (128, 131), (136, 134)): p.circle(hx, hy, 1.8, "#4a5566", line=False)
        p.path(smooth([(94, 192, 0), (110, 182), (128, 179), (146, 182), (162, 192, 0)], t=.8), WHITE, line="#5a6f8e", width=2)
        for gx, gy in ((100, 120), (94, 130), (104, 110), (90, 118)): p.circle(gx, gy, 1.8, "#5a6f8e", line=False)
        p.path(band_d(prof, 128, .5, 1.3), "#7a8aa0", line=False, opacity=.15)
    p.path(d, "none", line=outline("#9aa6b4"))
    p.oval(128, 62, r, r * TILT, "#2f4f8e", line=outline("#24407a"))
    p.oval(128, 62, r * .8, r * TILT * .75, "#3a5c9e", line=False)
    p.path(poly([(132, 60), (160, 54), (166, 40), (140, 46)]), STEEL, line=STEEL_D, width=2.4)
    p.stroke("M140,46 L166,40", shade(STEEL, .3), 2)


# ---- groceries: household -------------------------------------------------------------------------------------------
@A(G, "dish-soap", "Washing-up liquid", note="green squeeze bottle with a push-pull cap, soap bubbles round it")
def dish_soap(p):
    p.shadow(128, 110)
    col = "#4fb83a"
    prof = [(66, 22), (78, 40), (100, 46), (150, 40), (200, 48), (sit(46), 44)]
    d = bottle(p, prof, col, light=.5)
    p.oval(128, 66, 22, 6.6, shade(col, .1), line=outline(col))
    with p.clip(d):
        p.path(smooth([(80, 160), (110, 140), (150, 140), (176, 160), (176, 196), (80, 196)], t=.8), "#e9f6c8", line=False)
        p.oval(128, 170, 14, 14, "#f2d43a", width=2)
        p.leaf((128, 158), (140, 148), 8, LEAF, width=1.4)
    p.path(d, "none", line=outline(col))
    cap(p, 128, 66, 12, 14, "#f2f2ee")
    cap(p, 128, 52, 6, 12, "#e8e4da")
    for x, y, r in ((58, 92, 14), (72, 62, 9), (196, 110, 12), (204, 80, 7), (50, 130, 7), (188, 54, 6)):
        bubble(p, x, y, r)


@A(G, "kitchen-roll", "Kitchen roll", note="two rolls of white paper towel, embossed and with a blue print, cores showing")
def kitchen_roll(p):
    p.shadow(128, 216)
    col = "#fbfbf8"
    def roll(cx, top, r):
        prof = [(top, r), (sit(r), r)]
        d = bottle(p, prof, col, cx=cx, side=-.1, sheen=None)
        with p.clip(d):
            for y in range(top + 18, int(sit(r)) + 10, 22):
                p.stroke(smooth([(cx - r - 4, y), (cx, y + r * TILT * 1.1), (cx + r + 4, y)], closed=False), "#d8dde2", 1.6)
            for i in range(12):
                x = cx - r * .7 + (i % 4) * r * .45; y = top + 34 + (i // 4) * 44
                p.path(poly([(x, y - 6), (x + 5, y), (x, y + 6), (x - 5, y)]), "#8fc4e6", line=False)
            p.path(band_d(prof, cx, .55, 1.3), "#9aa6b4", line=False, opacity=.18)
        p.path(d, "none", line="#9aa3ac")
        p.oval(cx, top, r, r * TILT, "#f4f4f0", line="#9aa3ac")
        p.oval(cx, top, r * .3, r * TILT * .3, "#b88a5a", line=outline("#b88a5a"), width=2)
        p.oval(cx, top + 1, r * .2, r * TILT * .18, "#6a4a2a", line=False)
        return d
    roll(170, 48, 46)
    roll(88, 70, 50)


@A(G, "shampoo", "Shampoo", "shampoo", "violet pump bottle with a white pump head and nozzle")
def shampoo(p):
    p.shadow(128, 120)
    col = "#8a5ac8"
    prof = [(92, 40), (104, 50), (200, 54), (sit(52), 50)]
    d = bottle(p, prof, col, light=.5)
    with p.clip(d):
        p.oval(128, 160, 34, 40, "#f2e8fb", line=False)
        p.leaf((118, 182), (128, 134), 22, "#c27ad8", width=2)
        p.leaf((136, 182), (148, 148), 16, "#9adf9a", width=2)
    p.path(d, "none", line=outline(col))
    p.oval(128, 92, 40, 12, shade(col, .1), line=outline(col))
    cap(p, 128, 96, 20, 16, "#f4f2ee", ribs=5)
    p.rect(124, 52, 8, 30, "#e8e4dc", line="#9a948a")
    p.path(smooth([(114, 54, 0), (114, 40), (128, 34), (170, 36), (178, 42, 0), (172, 48), (142, 48), (142, 54, 0)], t=.6), "#f4f2ee", line="#9a948a")


@A(G, "nappies", "Nappies", "nappy", "soft plastic pack of nappies, pale blue, a nappy picture, a handle slot on top")
def nappies(p):
    p.shadow(128, 210)
    col = "#9fd2f0"
    d = smooth([(46, 66), (128, 56), (210, 66), (218, 150), (212, 228, 0), (44, 228, 0), (38, 150)], t=.8)
    p.path(d, col)
    with p.clip(d):
        for x in range(56, 210, 26):
            p.stroke("M%d,62 C%d,120 %d,180 %d,230" % (x, x - 4, x + 4, x), shade(col, -.1), 6, opacity=.5)
        p.path(band_d([(60, 90), (228, 90)], 128, .55, 1.4), "#000", line=False, opacity=.1)
        p.path(rect_d(96, 74, 64, 18, 9), shade(col, -.3), line=outline(col), width=2.4)
        p.oval(128, 162, 50, 44, "#fffbe8", line=False)
        nap = smooth([(90, 134, 0), (166, 134, 0), (160, 154), (140, 168), (134, 190, 0), (122, 190, 0), (116, 168), (96, 154)], t=.8)
        p.path(nap, WHITE, line="#8aa6c0", width=2.4)
        p.rect(88, 132, 18, 10, "#f2c43a", r=3, width=1.6); p.rect(150, 132, 18, 10, "#f2c43a", r=3, width=1.6)
        for x, y in ((80, 116), (182, 190), (70, 196), (186, 116)):
            p.path(regular_star(x, y, 7), "#fff1a0", line=False)
        p.rect(36, 214, 190, 20, "#2f7ac0", line=False)
    p.path(d, "none", line=outline(col))


def regular_star(cx, cy, r, n=5):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * .45
        a = math.radians(-90 + i * 180 / n)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts)


@A(G, "pet-food", "Pet food", note="a bag of kibble with a paw mark and a low tin of pet food in front, kibble bits")
def pet_food(p):
    p.shadow(132, 220)
    col = "#e86a2a"
    d = pouch_d(152, 44, 216, 112)
    p.path(d, col)
    with p.clip(d):
        p.path(band_d([(40, 64), (214, 64)], 150, .5, 1.4), "#000", line=False, opacity=.12)
        p.circle(164, 120, 30, "#fbe6c4", line=False)
        paw(p, 164, 122, 26, "#6a3a20")
        p.rect(80, 176, 150, 14, "#f4c43a", line=False)
    p.path(d, "none", line=outline(col))
    crimp(p, 152, 48, 112, 10, shade(col, -.15), teeth=9)
    r = 44
    t, prof = tin(p, 84, 168, sit(r), r, "#2f7ac0")
    with p.clip(t):
        paw(p, 84, 198, 13, WHITE)
    p.path(t, "none", line=outline("#2f7ac0"))
    for i, (x, y) in enumerate(((186, 226), (200, 222), (214, 228), (194, 232), (226, 222))):
        p.path(regular_d6(x, y, 5), "#9a5a2a", line=outline("#9a5a2a"), width=1.4)


def regular_d6(cx, cy, r):
    return poly([(cx + r * math.cos(math.radians(a)), cy + r * .8 * math.sin(math.radians(a))) for a in range(0, 360, 60)])


# ---- drinks ------------------------------------------------------------------------------------------------------------
PET = "#dceffa"


def pet_bottle(p, cx, top, r, base, drink=None, level=None, capc="#2f7ad1", label=None, ridges=(), scale=1.0):
    """a plastic drinks bottle: neck at top (screw cap), round shoulder, body radius r down to base"""
    nr = r * .36
    prof = [(top, nr), (top + 10 * scale, nr), (top + 24 * scale, r * .7), (top + 40 * scale, r * .97), (top + 52 * scale, r),
            (base - 16 * scale, r), (base, r * .92)]
    d = glass_bottle(p, prof, PET if drink is None else mix(PET, drink, .25), drink, level, cx=cx)
    with p.clip(d):
        for y in ridges:
            p.stroke(smooth([(cx - r - 2, y), (cx, y + r * TILT), (cx + r + 2, y)], closed=False), "#9fc4d8", 2)
        if label:
            y0, y1, col = label
            ring(p, prof, y0, y1, col, d, cx=cx)
            p.path(band_d(prof, cx, .5, 1.3), "#000", line=False, opacity=.12)
            p.path(band_d(prof, cx, -.75, -.55), WHITE, line=False, opacity=.4)
    p.path(d, "none", line="#7f9fb2")
    cap(p, cx, top + 2, nr + 2 * scale, 12 * scale, capc, ribs=5)
    p.oval(cx, top + 10 * scale, nr * 1.5, nr * .45, capc, line=outline(capc), width=1.6)
    return d, prof


@A(D, "water-bottle", "Bottled water", "water", "clear plastic bottle with ridges, a pale blue label and a blue cap")
def water_bottle(p):
    p.shadow(128, 100)
    d, prof = pet_bottle(p, 128, 42, 40, sit(36), "#c4e4f6", 76, ridges=(112, 124, 200, 212), label=(140, 186, "#5ab0e6"))
    with p.clip(d):
        p.path(smooth([(104, 168), (116, 154), (128, 164), (140, 152), (152, 166), (152, 176), (104, 176)], t=.7), WHITE, line=False, opacity=.85)


def _mini_bottle(p, cx, top, r, base, detail=True):
    """a small water bottle for the six-pack: body, water, label, glint, cap -- flat rects clipped to the body"""
    prof = [(top, r * .38), (top + 8, r * .38), (top + 18, r * .75), (top + 30, r), (base - 10, r), (base, r * .9)]
    d = lathe(prof, cx)
    p.path(d, "#d2ebf8", line=False)
    if detail:
        with p.clip(d):
            p.rect(cx - r - 2, top + 26, 2 * r + 4, base, "#c0e2f6", line=False)
            p.rect(cx - r - 2, top + 58, 2 * r + 4, 30, "#5ab0e6", line=False)
            p.rect(cx + r * .45, top - 10, r, base, "#000", line=False, opacity=.12)
            p.rect(cx - r * .75, top + 10, r * .22, base, WHITE, line=False, opacity=.6)
    p.path(d, "none", line="#4f7286", width=3.2)
    p.rect(cx - r * .45, top - 10, r * .9, 12, "#2f7ad1", r=2, width=2.6)
    p.oval(cx, top + 2, r * .6, r * .17, "#2f7ad1", width=2.2)


@A(D, "water-six-pack", "Water six-pack", note="six water bottles in clear shrink wrap, a carry strap on top")
def water_six_pack(p):
    p.shadow(128, 230)
    for cx in (84, 142, 200):
        _mini_bottle(p, cx, 80, 27, sit(27) - 14, detail=False)
    for cx in (62, 120, 178):
        _mini_bottle(p, cx, 94, 27, sit(27))
    wrap = rect_d(30, 116, 196, 116, 16)
    p.path(wrap, "#eaf6fc", line=False, opacity=.3)
    p.path(poly([(42, 126), (52, 126), (46, 222), (36, 222)]), WHITE, line=False, opacity=.7)
    p.path(wrap, "none", line="#4f7286", width=3.2)
    p.tube("M88,118 C96,72 168,72 176,118", "#ffffff", 10, line="#4f7286", width=2.6)


@A(D, "juice-carton", "Orange juice", "juice", "orange gable-top carton with an orange on it, a glass of juice beside it")
def juice_carton(p):
    p.shadow(132, 210)
    col = "#f59a1e"
    x, y, w, h, dx, dy = 52, 96, 96, 136, 34, 20
    H = 34
    fd, td, sd = carton(p, x, y, w, h, dx, dy, col)
    roof = poly([(x, y), (x + w, y), (x + w + dx / 2, y - H), (x + dx / 2, y - H)])
    gable = poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx / 2, y - H)])
    p.path(gable, shade(col, -.32)); p.path(roof, shade(col, .2))
    p.path(rect_d(x + dx / 2, y - H - 12, w, 12, 2), shade(col, .3))
    with p.clip(fd):
        p.rect(40, 96, 140, 20, WHITE, line=False)
        orange(p, 100, 168, 30)
        p.circle(100, 168, 18, "#fbd06a", line=False, opacity=0)
        p.rect(40, 214, 140, 20, "#3f9a3a", line=False)
    p.path(fd, "none", line=outline(col))
    # glass of juice in front, right
    gp = [(150, 34), (sit(28), 28)]
    gd = lathe(gp, 196)
    p.path(gd, "#e7f2f6", line=False)
    with p.clip(gd):
        p.rect(150, 166, 80, 80, "#f8a52a", line=False)
        p.oval(196, 166, 32, 9, "#fbc25a", line=False)
        p.path(band_d(gp, 196, -.8, -.6), WHITE, line=False, opacity=.55)
    p.path(gd, "none", line="#7f9fb2")
    p.oval(196, 150, 34, 34 * TILT, "none", line="#7f9fb2", width=2.4)
    citrus = "#f5c02a"
    p.path("M196,150 A20,20 0 0 1 236,150 Z", citrus, line=outline(citrus), width=2)


@A(D, "soda-can", "Soda can", note="generic drinks can, red with a straight blue band between thin white stripes, a few bubbles, ring pull, no logo")
def soda_can(p):
    p.shadow(128, 110)
    r = 44
    red = "#d8302f"
    base = sit(r * .86)
    prof = [(62, r * .82), (66, r * .9), (71, r * .97), (76, r), (base - 16, r), (base - 9, r * .97), (base - 4, r * .91), (base, r * .86)]
    d = bottle(p, prof, red, sheen=(-.8, -.6), light=.5)
    with p.clip(d):
        ring(p, prof, 128, 182, WHITE, d)
        ring(p, prof, 134, 176, "#2f5fb8", d)
        for x, y, rr in ((112, 108, 7), (134, 96, 5), (146, 116, 4)):
            p.circle(x, y, rr, "none", line=WHITE, width=2.4)
        ring(p, prof, 62, 78, "#c9ced4", d)
        ring(p, prof, base - 10, base + 10, "#c9ced4", d)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.15)
        p.path(band_d(prof, 128, -.8, -.6), WHITE, line=False, opacity=.4)
    p.path(d, "none", line=outline(red))
    rt = r * .82
    p.oval(128, 62, rt, rt * TILT, "#d4d9de", line=STEEL_D)
    p.oval(128, 63, rt * .82, rt * TILT * .72, "#bfc5cc", line=False)
    p.oval(136, 62, 9, 4, "#e6eaee", line=STEEL_D, width=1.8)
    p.oval(122, 63, 6, 2.5, "#6a737c", line=False)


@A(D, "energy-drink", "Energy drink", note="slim tall can, lime green and silver with a chevron, no logo")
def energy_drink(p):
    p.shadow(128, 76)
    r = 30
    col = "#6fd23a"
    base = sit(r * .88)
    prof = [(34, r * .85), (38, r * .93), (42, r * .98), (46, r), (base - 12, r), (base - 6, r * .97), (base, r * .88)]
    d = bottle(p, prof, col, sheen=(-.8, -.6), light=.5)
    with p.clip(d):
        p.rect(80, 150, 100, 90, "#c3cad1", line=False)
        p.path(poly([(90, 150), (128, 112), (166, 150), (166, 170), (128, 132), (90, 170)]), "#2b2f33", line=False)
        p.path(poly([(90, 182), (128, 144), (166, 182), (166, 194), (128, 156), (90, 194)]), col, line=False)
        ring(p, prof, 34, 48, "#c3cad1", d)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.18)
        p.path(band_d(prof, 128, -.8, -.55), WHITE, line=False, opacity=.45)
    p.path(d, "none", line=outline(col))
    rt = r * .85
    p.oval(128, 34, rt, rt * TILT, "#d4d9de", line=STEEL_D)
    p.oval(133, 34, 6, 3, "#e6eaee", line=STEEL_D, width=1.6)


@A(D, "soda-bottle", "Lemonade", "lemonade", "plastic bottle of pale yellow lemonade, green label with a lemon, green cap")
def soda_bottle(p):
    p.shadow(128, 100)
    d, prof = pet_bottle(p, 128, 38, 38, sit(36), "#f2e26a", 70, capc="#3f9a3a", label=(118, 172, "#3f9a3a"),
                         ridges=(196, 206))
    with p.clip(d):
        p.oval(128, 145, 18, 13, "#f6dc2a", width=2)
        p.leaf((140, 136), (154, 128), 9, "#8ad84a", width=1.4)
        for x, y in ((112, 196), (140, 188), (122, 210), (146, 214), (104, 100), (150, 98)):
            p.circle(x, y, 3, WHITE, line=False, opacity=.7)


@A(D, "cola-bottle", "Cola", "cola", "plastic bottle of dark brown cola, a plain silver and black label, black cap")
def cola_bottle(p):
    p.shadow(128, 104)
    d, prof = pet_bottle(p, 128, 36, 40, sit(38), "#3a1a10", 64, capc="#2b2b2b", label=(124, 168, "#c3cad1"),
                         ridges=(186, 198))
    with p.clip(d):
        p.rect(60, 140, 140, 10, "#2b2b2b", line=False)
        for x, y in ((110, 90), (146, 100), (124, 200), (150, 214)):
            p.circle(x, y, 2.5, "#8a5a3a", line=False)


def _wine_glass(p, cx, top, r, wine):
    bowl_prof = [(top, r * .86), (top + 20, r), (top + 46, r * .78), (top + 62, r * .2)]
    gd = lathe(bowl_prof, cx)
    p.path(gd, "#e7f2f6", line=False)
    with p.clip(gd):
        p.rect(cx - r - 4, top + 28, 2 * r + 8, 60, wine, line=False)
        p.oval(cx, top + 28, r * .96, r * .96 * TILT, shade(wine, .2), line=False)
        p.path(band_d(bowl_prof, cx, -.8, -.55), WHITE, line=False, opacity=.6)
    p.path(gd, "none", line="#7f9fb2")
    p.oval(cx, top, r * .86, r * .86 * TILT, "none", line="#7f9fb2", width=2)
    p.rect(cx - 3, top + 60, 6, sit(r * .8) - top - 62, "#e7f2f6", line="#7f9fb2", width=2)
    p.oval(cx, sit(r * .8), r * .8, r * .8 * TILT, "#e7f2f6", line="#7f9fb2", width=2.4)


@A(D, "red-wine", "Red wine", "wine", "dark green bordeaux bottle with a burgundy capsule and a cream label, a glass of red beside it")
def red_wine(p):
    p.shadow(132, 200)
    cx = 98
    glass = "#24301f"
    prof = [(34, 10), (40, 11), (84, 12), (104, 30), (116, 34), (sit(34), 34)]
    d = glass_bottle(p, prof, glass, None, None, cx=cx)
    with p.clip(d):
        p.path(band_d(prof, cx, .5, 1.3), "#000", line=False, opacity=.3)
        p.path(band_d(prof, cx, -.75, -.55), WHITE, line=False, opacity=.25)
        p.rect(60, 148, 80, 52, "#f3ead2", line=False)
        for gx, gy in ((88, 164), (100, 164), (112, 164), (94, 174), (106, 174), (100, 184)):
            p.circle(gx, gy, 5.5, "#6a1a3a", line=False)
        p.leaf((100, 160), (112, 152), 7, "#5a7a3a", line=False)
        p.rect(60, 148, 80, 4, "#7a1f2e", line=False)
    p.path(d, "none", line=outline(glass))
    p.path(lathe([(30, 12), (72, 13)], cx), "#7a1f2e", line=outline("#7a1f2e"))
    p.oval(cx, 30, 12, 3.6, shade("#7a1f2e", .2), line=outline("#7a1f2e"), width=2)
    _wine_glass(p, 186, 116, 32, "#8a1a2e")


@A(D, "sparkling-wine", "Sparkling wine", "champagne", "heavy green bottle with gold foil over neck and shoulder, wire cage on the cork")
def sparkling_wine(p):
    p.shadow(128, 110)
    glass = "#2f5a2a"
    prof = [(44, 13), (58, 14), (88, 18), (120, 34), (146, 40), (sit(40), 40)]
    d = glass_bottle(p, prof, glass, None, None)
    foil = "#d9b13a"
    with p.clip(d):
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.25)
        p.path(smooth([(80, 30), (176, 30), (176, 110), (128, 124), (80, 110)], t=.4), foil, line=False)
        p.path(smooth([(80, 106), (128, 120), (176, 106), (176, 114), (128, 128), (80, 114)], t=.4), shade(foil, -.25), line=False)
        p.path(band_d(prof, 128, .45, 1.3), "#000", line=False, opacity=.15)
        p.path(band_d(prof, 128, -.75, -.55), WHITE, line=False, opacity=.35)
        p.oval(128, 178, 30, 24, "#f6efdc", width=2.4)
        p.path(regular_star(128, 178, 12), foil, line=outline(foil), width=1.4)
    p.path(d, "none", line=outline(glass))
    # cork mushroom + wire cage
    p.path(smooth([(116, 46, 0), (114, 32), (120, 22), (136, 22), (142, 32), (140, 46, 0)], t=.7), "#d8b07a")
    p.stroke("M114,34 L142,34 M120,24 L126,46 M136,24 L130,46", "#8a8f96", 2)
    p.oval(128, 46, 16, 5, foil, line=outline(foil), width=2)


@A(D, "beer-bottle", "Beer bottle", "beer", "brown glass longneck bottle with a gold crown cap, plain cream label and neck label")
def beer_bottle(p):
    p.shadow(128, 90)
    glass = "#7a3f14"
    prof = [(42, 11), (48, 12), (96, 13), (128, 30), (146, 34), (sit(34), 34)]
    d = glass_bottle(p, prof, glass, None, None)
    with p.clip(d):
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.22)
        p.rect(80, 158, 96, 50, "#f3e6c4", line=False)
        wheat(p, 128, 184, 16, "#c48a2a", rot=0)
        p.rect(80, 158, 96, 4, "#2f6a3a", line=False); p.rect(80, 204, 96, 4, "#2f6a3a", line=False)
        ring(p, prof, 80, 96, "#f3e6c4", d)
        p.path(band_d(prof, 128, -.78, -.58), WHITE, line=False, opacity=.4)
    p.path(d, "none", line=outline(glass))
    cap(p, 128, 44, 13, 8, GOLD, ribs=8)


@A(D, "beer-crate", "Beer crate", note="green plastic crate of twenty brown bottles (4 x 5), crown caps showing, a hand hole")
def beer_crate(p):
    p.shadow(132, 230)
    col = "#2f9a4a"
    x, y, w, h, dx, dy = 24, 118, 170, 114, 40, 34
    top = poly([(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)])
    side = poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)])
    p.path(top, shade(col, -.45))
    # necks, back row first: 4 rows deep, 5 across
    for j in range(3, -1, -1):
        for i in range(5):
            t = (j + .5) / 4
            bx = x + 18 + i * (w - 36) / 4 + dx * t
            by = y - dy * t
            p.path(rect_d(bx - 6, by - 34, 12, 34, (5, 5, 0, 0)), "#7a3f14", line=outline("#7a3f14"), width=2)
            p.rect(bx - 2, by - 30, 3, 22, "#c88a54", line=False, opacity=.6)
            p.oval(bx, by - 36, 7.5, 3.5, GOLD, line=outline(GOLD), width=1.8)
    p.path(side, shade(col, -.2))
    fd = rect_d(x, y, w, h)
    p.path(fd, col)
    with p.clip(fd):
        p.rect(x, y, w, 12, shade(col, .15), line=False)
        p.path(rect_d(x + w / 2 - 30, y + 20, 60, 18, 9), shade(col, -.5), line=outline(col), width=2.4)
        for k in range(1, 5):
            p.stroke("M%s,%d L%s,%d" % (f(x + k * w / 5), y + 50, f(x + k * w / 5), y + h - 8), shade(col, -.15), 3)
        p.stroke("M%d,%d L%d,%d" % (x + 6, y + 50, x + w - 6, y + 50), shade(col, -.15), 3)
    p.path(fd, "none", line=outline(col))
    with p.clip(side):
        p.path(rect_d(x + w + 10, y - 2, 20, 14, 6), shade(col, -.5), line=False)


@A(D, "coffee-to-go", "Coffee to go", note="paper cup with a white plastic lid and a brown card sleeve, steam rising")
def coffee_to_go(p):
    p.shadow(128, 110)
    col = "#f4efe6"
    prof = [(76, 48), (sit(34), 34)]
    d = bottle(p, prof, col, side=-.1)
    with p.clip(d):
        p.path(ring_d2(prof, 128, 128, 182), KRAFT, line=outline(KRAFT), width=2)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.12)
        p.circle(124, 156, 10, "#7a4a2a", line=False, opacity=.6)
    p.path(d, "none", line=outline("#cfc3a8"))
    # lid: a rim, a raised top with a sip hole
    p.path(lathe([(66, 46), (78, 52)]), WHITE, line="#a8a29a")
    p.path(lathe([(56, 40), (66, 46)]), "#f6f6f4", line="#a8a29a")
    p.oval(128, 56, 40, 12, "#fbfbfa", line="#a8a29a", width=2.4)
    p.oval(144, 56, 8, 3, "#5a4a3a", line=False)
    steam(p, 132, 40, 34, 3, 14)


def ring_d2(prof, cx, y0, y1):
    from kitchenlib import ring_d
    return ring_d(prof, cx, y0, y1)


@A(D, "tea-cup", "Cup of tea", note="cup of amber tea on a saucer, a tea bag's string and tag hanging over the rim")
def tea_cup(p):
    p.shadow(128, 220)
    flat_ellipse(p, 128, 208, 104, 24, CERAMIC, thick=8)
    p.oval(128, 208, 64, 15, shade(CERAMIC, -.08), line=False)
    blue = "#3f7ab8"
    prof = [(116, 64), (150, 60), (182, 48), (sit(36) - 10, 36)]
    p.tube("M186,136 C222,126 226,176 178,176", CERAMIC, 12)
    v = vessel(p, even(prof), CERAMIC, open_=True, contents="#b86a1f", depth=.45)
    ring(p, prof, 140, 150, blue, v["d"])
    p.oval(128, 116, 64, 64 * TILT, "none", line=blue, width=2)
    # tea bag string over the rim, tag hanging outside
    p.stroke("M100,128 C96,118 88,114 82,118 L78,150", "#f4f0e6", 3)
    p.stroke("M100,128 C96,118 88,114 82,118 L78,150", "#8a7a5a", 1.2)
    p.rect(66, 150, 24, 20, "#f2c43a", r=2, width=2.2)
    steam(p, 128, 100, 40, 2, 22)

