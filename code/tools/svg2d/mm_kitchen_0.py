"""mm_kitchen_0.py -- kitchen and table things (objects/kitchen/...): tableware, cutlery, pots and pans, utensils,
appliances, old grinding stones. Vessels are lathe profiles seen a little from above (kitchenlib.vessel); cutlery and
small tools lie at a slant (kitchenlib.placed); appliances stand in a gentle 3/4 view (Pic.box)."""
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d as ellipse_d
from kitchenlib import (TILT, STEEL, STEEL_D, IRON, COPPER, BRASS, WOOD, WOOD_D, WOOD_L, CLAY, CERAMIC, BLUE, GLASS, BLACK,
                        WHITE, lathe_d, band_d, ring, vessel, rim_ellipse, lid, handle_d, flat_ellipse, placed, knife_l, fork_l,
                        spoon_l, handle_l, holes, flame, r_at, _ell, capsule_d, spout)

K = "objects/kitchen/"


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(K + id_, title, **meta)


# ---- tableware -------------------------------------------------------------------------------------------------------
@A("plate", "Plate", "items/tableware/plate", "plate")
def plate(p):
    p.shadow(128, 220, y=196, h=14)
    e = flat_ellipse(p, 128, 150, 110, 50, CERAMIC, thick=9)
    with p.clip(e):
        p.oval(128, 156, 70, 30, shade(CERAMIC, -.08), line=False)
        p.oval(128, 150, 70, 30, shade(CERAMIC, -.03), line=outline(CERAMIC), width=1.5)
    p.path(ellipse_d(128, 150, 98, 43), "none", line=BLUE, width=3)
    p.path(ellipse_d(128, 150, 92, 39), "none", line=BLUE, width=1.5)
    p.oval(70, 132, 14, 5, WHITE, rot=-20, line=False, opacity=.9)


@A("bowl", "Bowl", "items/tableware/bowl", "bowl")
def bowl(p):
    p.shadow(128, 150)
    vessel(p, [(GROUND - 10, 40), (GROUND, 38)], CERAMIC, open_=False, sheen=False)
    prof = [(110, 100), (140, 96), (178, 80), (206, 56), (GROUND - 8, 42)]
    v = vessel(p, prof, "#e7d6b8", contents="#e9c45a", depth=.5)
    ring(p, prof, 150, 162, "#b5503b", v["d"])
    ring(p, prof, 168, 172, "#b5503b", v["d"])
    rim_ellipse(p, 128, 110, 100, 30, "#e7d6b8", contents="#e9c45a", depth=.45)


@A("cup-saucer", "Cup and saucer", word="saucer")
def cup_saucer(p):
    p.shadow(128, 220, y=220, h=12)
    flat_ellipse(p, 128, 206, 110, 26, CERAMIC, thick=8)
    p.oval(128, 206, 52, 13, shade(CERAMIC, -.08), line=outline(CERAMIC), width=1.5)
    prof = [(112, 76), (140, 72), (176, 56), (200, 42), (206, 36)]
    p.tube(handle_d(186, 132, 176, 180, 44), CERAMIC, 12)
    v = vessel(p, prof, CERAMIC, contents="#8a4f2a", depth=.5, light=.6)
    ring(p, prof, 126, 132, BLUE, v["d"]); ring(p, prof, 182, 186, BLUE, v["d"])
    rim_ellipse(p, 128, 112, 76, 23, CERAMIC, contents="#8a4f2a", depth=.5)


@A("mug", "Mug", "items/tableware/mug", "mug")
def mug(p):
    p.shadow(118, 140)
    col = "#d2553a"
    p.tube(handle_d(170, 104, 170, 196, 48, .45), col, 20)
    prof = [(84, 64), (150, 64), (GROUND - 2, 62)]
    v = vessel(p, prof, col, inside=CERAMIC, cx=112, contents="#6b3b1e", depth=.35)
    rim_ellipse(p, 112, 84, 64, 19, col, inside=shade(CERAMIC, -.1), contents="#6b3b1e", depth=.35)
    with p.clip(v["d"]):
        p.oval(112, 160, 26, 26, shade(col, .35), line=False)
        p.oval(112, 160, 14, 14, col, line=False)


@A("drinking-glass", "Glass", word="glass")
def drinking_glass(p):
    p.shadow(128, 140)
    prof = [(62, 60), (140, 54), (GROUND - 4, 48)]
    d = lathe_d(prof)
    p.path(d, GLASS, line="#7fa2ae")
    with p.clip(d):
        p.path(lathe_d([(110, 60), (GROUND - 22, 50)]), "#b5dbe8", line=False)
        p.path(ellipse_d(128, 110, 60, 15), "#c7e6ef", line="#8db8c6", width=2)
        p.path(lathe_d([(GROUND - 20, 52), (GROUND - 4, 48)]), "#c2dee6", line=False)
        p.path(band_d(prof, 128, -.78, -.6), WHITE, line=False, opacity=.8)
        p.path(band_d(prof, 128, -.5, -.42), WHITE, line=False, opacity=.6)
        p.path(band_d(prof, 128, .6, .9), "#aacbd5", line=False)
    p.path(ellipse_d(128, 62, 60, 16), "none", line="#7fa2ae", width=3)
    p.path(arc_d(128, 62, 54, 12, 200, 340), "none", line=WHITE, width=2, opacity=.8)


@A("wine-glass", "Wine glass", word="glass")
def wine_glass(p):
    p.shadow(128, 120)
    ln = "#7fa2ae"
    flat_ellipse(p, 128, 222, 52, 11, GLASS, thick=5, edge="#b7d5de")
    p.path(smooth([(122, 222, 0), (124, 160), (122, 148, 0), (134, 148, 0), (132, 160), (134, 222, 0)]), GLASS, line=ln)
    prof = [(42, 52), (70, 58), (110, 54), (136, 36), (148, 10)]
    d = lathe_d(prof)
    p.path(d, GLASS, line=ln)
    with p.clip(d):
        p.path(lathe_d([(96, 57), (110, 54), (136, 36), (148, 10)]), "#9b1c33", line=False)
        p.path(ellipse_d(128, 96, 57, 13), "#b8304a", line="#6a1222", width=2)
        p.path(band_d(prof, 128, -.8, -.6), WHITE, line=False, opacity=.75)
        p.path(band_d(prof, 128, .55, .85), "#aacbd5", line=False, opacity=.6)
    p.path(ellipse_d(128, 42, 52, 13), "none", line=ln, width=3)


@A("beer-stein", "Beer stein")
def beer_stein(p):
    p.shadow(120, 150)
    st = "#9aa8b6"
    pew = "#b8bcc0"
    p.tube(handle_d(168, 96, 168, 196, 42, .4), st, 18)
    prof = [(80, 50), (GROUND - 16, 56), (GROUND - 2, 60)]
    v = vessel(p, prof, st, cx=116, open_=False, sheen=(-.75, -.6))
    for y0, y1 in ((96, 102), (196, 202)):
        ring(p, prof, y0, y1, "#3d5c8c", v["d"], cx=116)
    with p.clip(v["d"]):
        for x in (88, 116, 144):
            p.path(regular_d(x, 150, 14, 4), "#3d5c8c", line=False)
            p.circle(x, 150, 4, st, line=False)
    p.path(smooth([(66, 80, 0), (166, 80, 0), (166, 72), (150, 56), (116, 50), (82, 56), (66, 72)]), pew)
    p.oval(116, 48, 10, 6, pew)
    p.path(smooth([(160, 64, 0), (178, 48), (190, 40), (196, 50), (178, 66), (170, 82, 0)]), pew)
    p.sheen(smooth([(66, 80, 0), (166, 80, 0), (166, 72), (150, 56), (116, 50), (82, 56), (66, 72)]), 82, 92, WHITE, .6)


@A("goblet", "Goblet", "items/tableware/goblet", "goblet")
def goblet(p):
    p.shadow(128, 130)
    au = "#d4ad4c"
    flat_ellipse(p, 128, 218, 54, 14, au, thick=8)
    p.path(smooth([(118, 218, 0), (120, 196), (116, 168), (122, 150, 0), (134, 150, 0), (140, 168), (136, 196), (138, 218, 0)]), au)
    p.oval(128, 172, 14, 9, shade(au, -.1))
    prof = [(46, 66), (80, 62), (118, 44), (146, 20), (152, 8)]
    v = vessel(p, prof, au, contents="#7d1a2a", depth=.4, light=.5)
    ring(p, prof, 64, 72, shade(au, -.25), v["d"])
    with p.clip(v["d"]):
        for x, c in ((128, "#c23a3a"), (96, "#2f6fb0"), (160, "#2f8f5a")):
            p.oval(x, 96, 8, 10, c, line=outline(c), width=1.5)
    rim_ellipse(p, 128, 46, 66, 20, au, contents="#7d1a2a", depth=.4)


# ---- cutlery ---------------------------------------------------------------------------------------------------------
@A("knife", "Knife", word="knife")
def knife(p):
    with placed(p, 128, 128, 45, 250):
        knife_l(p, 250)


@A("fork", "Fork", word="fork")
def fork(p):
    with placed(p, 128, 128, 45, 250):
        fork_l(p, 250)


@A("spoon", "Spoon", word="spoon")
def spoon(p):
    with placed(p, 128, 128, 45, 250):
        spoon_l(p, 250)


@A("teaspoon", "Teaspoon", word="teaspoon", note="smaller than the table spoon, with a decorated end")
def teaspoon(p):
    with placed(p, 128, 128, 45, 180):
        spoon_l(p, 180, w=30, k=.28)


@A("chopsticks", "Chopsticks")
def chopsticks(p):
    p.shadow(128, 210, y=200, h=10)
    lac, gold = "#a8322c", "#e2b84a"
    # the rest: a small ceramic pillow under the thick ends
    rest = smooth([(44, 192), (52, 180), (70, 178), (88, 182), (94, 194), (82, 202), (54, 202)])
    p.path(rest, "#7fa8c9")
    p.sheen(rest, 52, 60, WHITE, .5)
    for dx, dy, col in ((0, 0, shade(lac, -.15)), (16, 14, lac)):
        x0, y0, x1, y1 = 20 + dx, 176 + dy, 236 + dx * .3, 44 + dy * .6
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        w0, w1 = 6.5, 2.2
        stick = poly([(x0 + nx * w0, y0 + ny * w0), (x1 + nx * w1, y1 + ny * w1), (x1 - nx * w1, y1 - ny * w1), (x0 - nx * w0, y0 - ny * w0)])
        p.path(stick, col)
        with p.clip(stick):
            for t, c in ((.16, gold), (.19, col), (.22, gold)):
                cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                p.path(poly([(cx - nx * 12, cy - ny * 12), (cx + nx * 12, cy + ny * 12),
                             (cx + nx * 12 + (x1 - x0) * .02, cy + ny * 12 + (y1 - y0) * .02),
                             (cx - nx * 12 + (x1 - x0) * .02, cy - ny * 12 + (y1 - y0) * .02)]), c, line=False)
            p.path(poly([(x0 + nx * 3, y0 + ny * 3), (x1 + nx, y1 + ny), (x1 + nx * 2, y1 + ny * 2), (x0 + nx * 5, y0 + ny * 5)]),
                   shade(col, .35), line=False)
        p.path(stick, "none", line=outline(lac))


@A("cutlery-set", "Cutlery set", word="cutlery")
def cutlery_set(p):
    p.shadow(128, 200, y=236, h=8)
    with placed(p, 66, 128, -8, 220):
        fork_l(p, 220)
    with placed(p, 128, 126, 0, 226):
        knife_l(p, 226)
    with placed(p, 192, 128, 8, 220):
        spoon_l(p, 220)


# ---- jugs, pots for drinks -------------------------------------------------------------------------------------------
@A("jug", "Jug", "items/tableware/jug", "jug", note="a tall glazed jug, bellied, with a pinched pouring lip; the pitcher is the round earthenware one")
def jug(p):
    p.shadow(124, 140)
    col = "#f1ead8"
    p.tube(handle_d(160, 64, 170, 176, 40, .35), col, 16)
    prof = [(44, 44), (64, 40), (110, 54), (160, 60), (204, 52), (GROUND - 2, 46)]
    v = vessel(p, prof, col, cx=124, open_=False)
    ring(p, prof, 120, 130, BLUE, v["d"], cx=124); ring(p, prof, 136, 140, BLUE, v["d"], cx=124)
    rim_ellipse(p, 124, 44, 44, 13, col)
    spout(p, 124, 44, 44, 13, col, body_r=41, reach=22, lift=10)


@A("pitcher", "Pitcher", "items/tools/pitcher", "jug", note="round-bellied earthenware with a narrow neck and pinched spout")
def pitcher(p):
    p.shadow(124, 140)
    col = CLAY
    p.tube(handle_d(144, 70, 160, 150, 44, .3), col, 16)
    prof = [(54, 30), (72, 26), (96, 40), (140, 68), (186, 60), (214, 42), (GROUND - 2, 38)]
    v = vessel(p, prof, col, open_=False, sheen=(-.72, -.55))
    with p.clip(v["d"]):
        p.path(ring_wave(128, 132, 80, 8), "none", line="#f2e2c4", width=3)
        p.path(ring_wave(128, 148, 80, 8), "none", line="#3b2418", width=3)
    rim_ellipse(p, 128, 54, 30, 9, col)
    spout(p, 128, 54, 30, 9, col, body_r=27, reach=20, lift=12, dy=20)


def ring_wave(cx, y, r, n):
    pts = [(cx - r + 2 * r * i / (n * 4), y + 6 * (r * r - (2 * r * i / (n * 4) - r) ** 2) ** .5 / r * .5
            + 5 * (1 if i % 4 == 1 else -1 if i % 4 == 3 else 0)) for i in range(n * 4 + 1)]
    return smooth(pts, closed=False)


@A("teapot", "Teapot", word="teapot")
def teapot(p):
    p.shadow(128, 190)
    col = "#5e8fc4"
    p.tube(handle_d(70, 100, 66, 176, -46, .4), col, 16)
    p.path(smooth([(170, 170), (196, 150), (212, 108), (222, 94, 0), (234, 100, 0), (218, 120), (210, 156), (188, 196)]), col)
    prof = [(96, 48), (110, 68), (150, 82), (190, 70), (GROUND - 4, 50)]
    v = vessel(p, prof, col, open_=False)
    with p.clip(v["d"]):
        for x, y in ((104, 156), (150, 150), (128, 176)):
            p.circle(x, y, 9, WHITE, line=False)
            p.circle(x, y, 4, "#f2c84b", line=False)
    lid(p, 128, 98, 50, 24, col, knob=col)


@A("kettle-stove", "Stovetop kettle", "items/tableware/kettle", "kettle", note="a whistling kettle: wide base, top handle, a whistle cap on the spout")
def kettle_stove(p):
    p.shadow(128, 200)
    col = "#d64236"
    p.path(smooth([(174, 176), (200, 150), (220, 112), (228, 104, 0), (236, 112, 0), (216, 158), (196, 198)]), col)
    p.rect(222, 94, 18, 14, BLACK, r=4)
    prof = [(96, 44), (130, 62), (190, 88), (GROUND - 6, 92)]
    v = vessel(p, prof, col, open_=False)
    ring(p, prof, GROUND - 22, GROUND - 14, shade(col, -.3), v["d"])
    lid(p, 128, 96, 44, 18, STEEL, knob=None)
    p.tube(smooth([(96, 104), (98, 66), (128, 52), (158, 66), (160, 104)], closed=False), BLACK, 11)
    p.oval(128, 79, 8, 5, BLACK)


@A("samovar", "Samovar", "items/tableware/samovar", note="brass urn with a tap at +x, a teapot on the crown")
def samovar(p):
    p.shadow(128, 170)
    br = BRASS
    vessel(p, [(212, 30), (GROUND - 2, 56)], br, open_=False)
    p.path(smooth([(114, 214, 0), (112, 196), (144, 196), (142, 214, 0)], t=.5), shade(br, -.1))
    prof = [(92, 44), (110, 64), (150, 72), (184, 62), (200, 40)]
    v = vessel(p, prof, br, open_=False)
    ring(p, prof, 108, 114, shade(br, -.3), v["d"])
    for s in (-1, 1):
        p.tube(smooth([(128 + s * 68, 116), (128 + s * 90, 112), (128 + s * 92, 128), (128 + s * 70, 132)], closed=False), BLACK, 8)
    # the tap low on the front, clear of the handle, its little brass key on top
    p.rect(160, 166, 36, 10, shade(br, -.1), r=4)
    p.path(smooth([(188, 172, 0), (198, 172), (200, 190, 0), (190, 190, 0)], t=.4), br)
    p.tube("M178,166 L178,156", br, 4)
    p.tube("M170,154 L186,154", br, 5)
    # crown and teapot
    vessel(p, [(84, 34), (96, 42)], shade(br, -.08), open_=False, sheen=False)
    tp = "#f2f0ea"
    p.path(smooth([(150, 58), (164, 50), (174, 36, 0), (178, 40, 0), (166, 60), (152, 72)]), tp)
    p.tube(handle_d(104, 46, 104, 72, -18), tp, 7)
    tv = vessel(p, [(40, 18), (50, 28), (66, 30), (80, 22)], tp, open_=False)
    with p.clip(tv["d"]):
        p.circle(128, 62, 8, BLUE, line=False)
    lid(p, 128, 40, 18, 8, tp, knob=BLUE, knob_r=4)


@A("moka-pot", "Moka pot", note="eight-sided aluminium stovetop espresso maker, black handle")
def moka_pot(p):
    p.shadow(124, 140)
    al = "#bfc4c9"

    def facets(top, bot, ra, rb):
        # an eight-sided frustum seen from the side: four faces visible, light to dark
        xs = [-1, -.71, 0, .71, 1]
        cols = [shade(al, .3), shade(al, .1), shade(al, -.1), shade(al, -.28)]
        out = poly([(124 - ra, top), (124 + ra, top), (124 + rb, bot), (124 - rb, bot)])
        p.path(out, al)
        for i in range(4):
            p.path(poly([(124 + xs[i] * ra, top), (124 + xs[i + 1] * ra, top), (124 + xs[i + 1] * rb, bot), (124 + xs[i] * rb, bot)]),
                   cols[i], line=outline(al), width=1.5)
        p.path(out, "none", line=outline(al))
    p.tube(smooth([(166, 84), (198, 92), (200, 138), (176, 146)], closed=False), BLACK, 14)
    facets(148, GROUND - 2, 34, 54)                # the water chamber, wide at the base
    p.rect(84, 138, 80, 14, shade(al, -.15), r=3)  # the waist
    facets(138, 70, 32, 46)                        # the top chamber, wide at the top
    p.path(smooth([(76, 70, 0), (172, 70, 0), (166, 58), (148, 50), (100, 50), (82, 58)]), shade(al, .12))
    p.oval(124, 46, 10, 6, BLACK)
    p.poly([(80, 70), (52, 58), (84, 84)], shade(al, .3))
    p.poly([(52, 58), (84, 84), (86, 98)], shade(al, -.3))


@A("tray", "Tray", word="tray")
def tray(p):
    p.shadow(128, 236, y=190, h=16)
    col = "#c9ccd0"
    e = flat_ellipse(p, 128, 150, 116, 46, col, thick=12)
    with p.clip(e):
        p.oval(128, 156, 100, 38, shade(col, -.15), line=outline(col), width=2)
        p.oval(84, 146, 30, 8, WHITE, rot=-8, line=False, opacity=.6)
    for s in (-1, 1):
        x = 128 + s * 104
        p.path(smooth([(x - s * 6, 134), (x + s * 18, 128), (x + s * 22, 150), (x + s * 16, 168), (x - s * 4, 166)]), col)
        p.oval(x + s * 8, 149, 5, 10, shade(col, -.45), line=False)


@A("napkin", "Napkin", word="napkin", note="a cloth napkin folded corner to corner, the two layers slightly apart, stitched hem")
def napkin(p):
    p.shadow(128, 230, y=200, h=14)
    col = "#8fb8de"
    def tri(pts, c):
        d = smooth([(x, y) for x, y in pts], t=.25)
        p.path(d, c)
        return d
    # the under layer peeks out at the apex and right corner, soft creases on the cloth
    under = tri([(14, 194), (20, 186), (122, 74), (134, 70), (140, 78), (240, 178), (244, 188), (232, 194)], shade(col, -.18))
    top = [(12, 196), (16, 186), (110, 84), (120, 80), (128, 86), (218, 186), (216, 196)]
    d = tri(top, col)
    with p.clip(d):
        inner = smooth([(34, 186), (116, 98), (198, 186)], t=.25)
        p.stroke(inner, WHITE, 2.2)
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="5 4"/>' % (smooth([(44, 180), (116, 108), (188, 180)], closed=False, t=.25), WHITE))
        p.stroke("M70,190 Q110,150 116,100", shade(col, -.12), 2.5)
        p.stroke("M160,190 Q140,160 124,116", shade(col, -.12), 2)
        p.path(smooth([(30, 196), (110, 90), (60, 196)]), shade(col, .18), line=False, opacity=.6)
    p.path(d, "none", line=outline(col))
    # a little embroidered flower near the near edge
    for k in range(5):
        import math
        a = k * 2 * math.pi / 5
        p.circle(116 + 7 * math.cos(a), 170 + 5 * math.sin(a), 4, "#f2f2f2", line=False)
    p.circle(116, 170, 3, "#f2c84b", line=False)


@A("tablecloth", "Tablecloth", word="tablecloth", note="a gingham cloth over a small round table")
def tablecloth(p):
    p.shadow(128, 210)
    red = "#d0433b"
    for x in (82, 174):
        p.rect(x - 5, 180, 10, 52, WOOD_D, r=2)
    hem = [(22, 200), (40, 210), (58, 200), (78, 212), (102, 202), (128, 214), (154, 202), (178, 212), (198, 200), (216, 210), (234, 200)]
    drape = smooth([(36, 110, 0), (220, 110, 0), (234, 200, 0)] + hem[::-1][1:-1] + [(22, 200, 0)], t=.8)
    p.path(drape, "#f6f2ea")
    with p.clip(drape):
        for i in range(-2, 14):
            x = 28 + i * 18
            p.path(poly([(x, 100), (x + 9, 100), (x + 9 + (x - 128) * .12, 220), (x + (x - 128) * .12, 220)]), red, line=False, opacity=.55)
        for j in range(6):
            y = 112 + j * 18
            p.rect(0, y, 256, 9, red, line=False, opacity=.55)
        for x in (58, 102, 154, 198):
            p.path(poly([(x - 2, 150), (x + 2, 150), (x + 5, 214), (x - 5, 214)]), "#000", line=False, opacity=.12)
    p.path(drape, "none", line=outline(red))
    top = ellipse_d(128, 110, 94, 22)
    p.path(top, "#f6f2ea", line=outline(red))
    with p.clip(top):
        for i in range(-6, 7):
            p.path(poly([(128 + i * 15, 80), (128 + i * 15 + 7, 80), (128 + i * 17 + 7, 140), (128 + i * 17, 140)]), red, line=False, opacity=.55)
        for y in (92, 104, 116, 128):
            p.rect(0, y, 256, 5, red, line=False, opacity=.55)
    p.path(top, "none", line=outline(red))


@A("salt-pepper", "Salt and pepper shakers", word="salt", note="salt (white grains) left, pepper (dark) right")
def salt_pepper(p):
    p.shadow(128, 200)
    for cx, fillc, speck in ((86, "#ffffff", "#d9d9d9"), (170, "#5a4a3c", "#2a221c")):
        prof = [(92, 34), (110, 38), (200, 40), (GROUND - 2, 38)]
        d = lathe_d(prof, cx)
        p.path(d, GLASS, line="#7fa2ae")
        with p.clip(d):
            p.path(lathe_d([(124, 38), (GROUND - 4, 38)], cx), fillc, line=False)
            p.path(ellipse_d(cx, 124, 38, 10), shade(fillc, .1) if fillc != "#ffffff" else "#f1f1f1", line=outline(fillc), width=1.5)
            for i in range(30):
                p.circle(cx - 30 + (i * 37) % 60, 132 + (i * 53) % 90, 1.6, speck, line=False)
            p.path(band_d(prof, cx, -.8, -.6), WHITE, line=False, opacity=.7)
        p.path(d, "none", line="#7fa2ae")
        lid(p, cx, 94, 36, 30, STEEL)
        for i, (dx, dy) in enumerate(((-12, -14), (0, -18), (12, -14), (-6, -8), (6, -8))):
            p.circle(cx + dx, 94 + dy, 2.2, BLACK, line=False)


@A("egg-cup", "Egg cup")
def egg_cup(p):
    p.shadow(128, 120)
    col = "#e5b33a"
    vessel(p, [(208, 26), (GROUND - 2, 46)], col, open_=False)
    p.rect(116, 176, 24, 34, col, line=True)
    egg = smooth([(128, 40), (160, 60), (174, 110), (168, 150), (128, 170), (88, 150), (82, 110), (96, 60)])
    p.path(egg, "#e9c49a")
    with p.clip(egg):
        p.oval(160, 120, 26, 60, "#d4a877", line=False)
        p.oval(108, 84, 8, 16, WHITE, rot=20, line=False, opacity=.9)
    prof = [(126, 56), (150, 50), (176, 30), (186, 14)]
    v = vessel(p, prof, col, open_=False)
    with p.clip(v["d"]):
        for x in (100, 128, 156):
            p.circle(x, 144, 6, "#c2472f", line=False)
    p.path(arc_d(128, 126, 56, 17, 0, 180), "none", line=outline(col))


@A("drinking-straw", "Drinking straw", word="straw", note="a striped bendy straw, its ribbed bend")
def drinking_straw(p):
    import math
    path = smooth([(92, 236), (100, 110), (104, 90), (118, 74), (178, 30)], closed=False, t=.6)
    p.stroke(path, outline("#d83a3a"), 26)
    p.stroke(path, WHITE, 20)
    p.raw('<path d="%s" fill="none" stroke="#d83a3a" stroke-width="20" stroke-dasharray="9 9"/>' % path)
    # the corrugated bend: thin rings across the tube
    for k in range(6):
        t = .12 + k * .15
        a = (1 - t) ** 2; b = 2 * t * (1 - t); c = t * t
        x, y = a * 100 + b * 103 + c * 124, a * 112 + b * 80 + c * 66
        dx, dy = 2 * (1 - t) * (103 - 100) + 2 * t * (124 - 103), 2 * (1 - t) * (80 - 112) + 2 * t * (66 - 80)
        L = math.hypot(dx, dy); nx, ny = -dy / L * 10, dx / L * 10
        p.stroke("M%.1f,%.1f L%.1f,%.1f" % (x - nx, y - ny, x + nx, y + ny), shade("#d83a3a", -.45), 1.8)
    p.oval(179, 30, 11, 6, shade("#d83a3a", -.4), rot=-35, line=outline("#d83a3a"), width=2)


@A("vacuum-flask", "Vacuum flask", note="a green flask with its cup screwed on as the lid")
def vacuum_flask(p):
    p.shadow(128, 120)
    col = "#4f8a52"
    prof = [(78, 46), (GROUND - 2, 48)]
    v = vessel(p, prof, col, open_=False, sheen=(-.8, -.6))
    ring(p, prof, GROUND - 26, GROUND - 16, STEEL, v["d"])
    ring(p, prof, 92, 100, STEEL, v["d"])
    p.tube(smooth([(176, 112), (186, 120), (186, 176), (176, 184)], closed=False), BLACK, 10)
    cup = [(26, 46), (70, 46), (78, 44)]
    cv = vessel(p, cup, shade(col, -.12), open_=False)
    p.oval(128, 24, 16, 5, BLACK)
    ring(p, cup, 64, 72, STEEL, cv["d"])


@A("tiffin", "Tiffin carrier", note="three stacked steel tins held by side clamps, a carrying handle on top")
def tiffin(p):
    p.shadow(128, 150)
    for i, y in enumerate((172, 120, 68)):
        prof = [(y, 55), (y + 56, 55)]
        v = vessel(p, prof, STEEL, open_=False, sheen=(-.75, -.5), light=.6)
        ring(p, prof, y + 8, y + 12, STEEL_D, v["d"])
    lid(p, 128, 68, 54, 14, STEEL)
    for s in (-1, 1):
        p.rect(128 + s * 60 - 4, 70, 8, 160, STEEL_D, r=3)
    p.tube(smooth([(68, 72), (72, 30), (128, 18), (184, 30), (188, 72)], closed=False), STEEL_D, 8)
    p.rect(108, 14, 40, 10, BLACK, r=5)


@A("thali", "Thali", "items/tableware/thali", note="brass platter with katori bowls of dal, curry and raita, rice and a roti")
def thali(p):
    p.shadow(128, 236, y=196, h=16)
    e = flat_ellipse(p, 128, 150, 116, 52, BRASS, thick=10)
    with p.clip(e):
        p.oval(128, 154, 102, 44, shade(BRASS, -.1), line=outline(BRASS), width=2)
    # roti and rice first (the back), then the bowls
    p.oval(78, 160, 40, 18, "#e4bb7a")
    for x, y in ((66, 156), (84, 166), (90, 154)):
        p.oval(x, y, 4, 2, "#b0702e", line=False)
    p.path(smooth([(116, 180), (126, 160), (150, 156), (170, 168), (166, 184), (140, 190)]), "#fbf8f0")
    for i, (cx, cy, food) in enumerate(((96, 126, "#e8a32a"), (140, 118, "#c7462a"), (184, 134, "#7aa53c"), (192, 172, "#f3ece0"))):
        prof = [(cy, 22), (cy + 12, 18)]
        vessel(p, prof, BRASS, cx=cx, contents=food, depth=.25, tilt=.4)


@A("saucepan", "Saucepan", word="saucepan", note="steel pan, one long handle")
def saucepan(p):
    p.shadow(116, 200)
    p.path(smooth([(160, 140, 0), (236, 118), (246, 124), (240, 132), (166, 160, 0)], t=.5), BLACK)
    p.sheen(smooth([(160, 140, 0), (236, 118), (246, 124), (240, 132), (166, 160, 0)], t=.5), 0, 256, WHITE, 0)
    p.circle(238, 125, 3, shade(BLACK, .3), line=False)
    prof = [(120, 66), (GROUND - 2, 64)]
    vessel(p, prof, STEEL, cx=104, inside=STEEL_D, contents="#d9a066", depth=.5, light=.6)
    p.rect(162, 136, 14, 16, STEEL_D, r=3)


@A("cooking-pot", "Cooking pot", "items/tableware/cooking-pot", "pot", note="enamel pot with two side handles and a lid")
def cooking_pot(p):
    p.shadow(128, 210)
    col = "#2f6fae"
    for s in (-1, 1):
        p.path(smooth([(128 + s * 76, 112), (128 + s * 100, 106), (128 + s * 104, 118), (128 + s * 76, 126)]), BLACK)
    prof = [(104, 80), (GROUND - 2, 78)]
    v = vessel(p, prof, col, open_=False)
    with p.clip(v["d"]):
        p.circle(108, 168, 6, WHITE, line=False, opacity=.8)
        p.circle(124, 160, 4, WHITE, line=False, opacity=.8)
        p.circle(122, 176, 3, WHITE, line=False, opacity=.8)
    ring(p, prof, 104, 110, STEEL_D, v["d"])
    lid(p, 128, 104, 84, 26, col, knob=BLACK, knob_r=11)


@A("frying-pan", "Frying pan", "items/tableware/frying-pan", "frying pan")
def frying_pan(p):
    p.shadow(110, 200, y=200, h=14)
    p.path(smooth([(170, 162, 0), (244, 116), (252, 122), (248, 132), (178, 178, 0)], t=.5), BLACK)
    p.circle(244, 123, 3, shade(BLACK, .3), line=False)
    prof = [(150, 96), (178, 84)]
    vessel(p, prof, IRON, cx=100, tilt=.42, inside="#2b2c30", light=.4)
    p.oval(100, 160, 72, 26, "#35373c", line=False)
    p.oval(70, 150, 18, 4, WHITE, rot=-8, line=False, opacity=.3)


@A("wok", "Wok", note="round-bottomed carbon steel, a long wooden handle and a helper loop")
def wok(p):
    p.shadow(120, 120)
    with p.group("translate(0,34)"):
        st = "#5f6268"
        p.tube(handle_d(52, 118, 52, 134, -20), BLACK, 7)
        p.path(smooth([(190, 116, 0), (224, 96), (250, 86), (254, 96), (230, 108), (196, 128, 0)], t=.6), WOOD)
        p.rect(186, 114, 16, 14, st, r=3)
        prof = [(112, 74), (136, 68), (160, 54), (180, 36), (190, 22)]
        vessel(p, prof, st, cx=120, inside="#3d3f44", light=.35, contents="#b8783a", depth=.6)
        for x, y, c in ((104, 124, "#e85a30"), (130, 120, "#f2d04a"), (146, 126, "#e85a30"), (116, 130, "#f2d04a")):
            p.oval(x, y, 6, 3, c, line=outline(c), width=1)


@A("cauldron", "Cauldron", "items/tableware/cauldron", note="iron pot on three legs over a fire, a bail handle")
def cauldron(p):
    p.shadow(128, 200)
    for x, k in ((84, -1), (172, 1), (128, 0)):
        p.path(smooth([(x - 7, 160, 0), (x + 7, 160, 0), (x + 4 + k * 8, GROUND, 0), (x - 6 + k * 8, GROUND, 0)], t=.3), IRON)
    flame(p, 128, GROUND, 110, 62)
    p.tube(smooth([(56, 86), (64, 26), (128, 10), (192, 26), (200, 86)], closed=False), IRON, 6)
    prof = [(80, 62), (94, 76), (130, 88), (162, 74), (180, 40)]
    vessel(p, prof, IRON, contents="#6c9a3c", depth=.5, light=.3)
    for s in (-1, 1):
        p.circle(128 + s * 72, 86, 7, IRON)
    for x, y, r in ((116, 58, 7), (138, 48, 5), (150, 64, 4)):
        p.circle(x, y, r, "#9ccc5c", line=outline("#6c9a3c"), width=1.5)


@A("tagine", "Tagine", note="glazed clay dish with a broad conical lid sitting on its rim")
def tagine(p):
    p.shadow(128, 224)
    col, lc = "#2f7f86", "#c9663a"
    vessel(p, [(192, 110), (GROUND - 2, 80)], col, open_=False)
    lidd = smooth([(28, 192, 0), (52, 164), (80, 128), (104, 94), (118, 74), (124, 68, 0), (132, 68, 0), (138, 74), (152, 94), (176, 128),
                   (204, 164), (228, 192, 0)] + _ell(128, 192, 100, 30, 0, 180)[1:-1], t=.8)
    p.path(lidd, lc)
    with p.clip(lidd):
        p.path(poly([(128, 60), (160, 60), (250, 230), (150, 230)]), shade(lc, -.2), line=False)
        for dy, c in ((-16, "#f1d27a"), (-6, col)):
            p.stroke(arc_d(128, 192 + dy, 100, 30, 20, 160), c, 5)
        p.stroke(arc_d(128, 150, 66, 20, 30, 150), "#f1d27a", 3)
        p.path(poly([(112, 80), (118, 80), (64, 200), (52, 200)]), shade(lc, .4), line=False, opacity=.6)
    p.path(lidd, "none", line=outline(lc))
    p.oval(128, 64, 10, 7, lc)


@A("bundt-tin", "Bundt tin", word="Bundt cake", note="fluted ring mould seen from above at a slant, the tube in its middle")
def bundt_tin(p):
    import math
    p.shadow(128, 220, y=214, h=14)
    col = "#c9ccd0"
    n = 16
    # the fluted outer wall: a scalloped top edge, scallops on the side going down to a smaller base
    top = []
    for i in range(n * 2):
        a = math.pi * 2 * i / (n * 2)
        r = 1 if i % 2 == 0 else .93
        top.append((128 + 110 * r * math.cos(a), 120 + 46 * r * math.sin(a)))
    side = [(128 + 84 * math.cos(math.pi * i / n), 196 + 30 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    body = smooth([(238, 120, 0)] + side + [(18, 120, 0)] + [q for q in top if q[1] < 120], t=.8)
    p.path(body, col)
    fl = []
    with p.clip(body):
        for i in range(n):
            a0 = math.pi * (i + .5) / n
            x0 = 128 + 108 * math.cos(a0)
            x1 = 128 + 84 * math.cos(a0)
            c = shade(col, -.25) if math.cos(a0) < 0 else shade(col, .25)
            if i % 2: fl.append(poly([(x0 - 7, 130), (x0 + 7, 130), (x1 + 5, 230), (x1 - 5, 230)]))
        p.path(" ".join(fl), shade(col, -.15), line=False)
        p.path(band_d([(120, 110), (196, 84)], 128, .55, 1.3, tilt=.42), shade(col, -.2), line=False)
    p.path(body, "none", line=outline(col))
    t = smooth(top, t=.8)
    p.path(t, col)
    with p.clip(t):
        p.stroke(" ".join("M%.0f,%.0f L%.0f,%.0f" % (128 + 108 * math.cos(a), 120 + 45 * math.sin(a), 128 + 40 * math.cos(a), 128 + 16 * math.sin(a))
                          for a in (math.pi * 2 * i / (n * 2) for i in range(n * 2))), shade(col, -.3), 2)
        p.oval(128, 128, 84, 34, shade(col, -.15), line=False, opacity=.6)
    p.path(t, "none", line=outline(col))
    vessel(p, [(92, 18), (124, 22)], col, open_=True, inside="#3a3c40", tilt=.42)


@A("spit", "Roasting spit", word="spit", note="a fowl on an iron rod over a fire, turned by a crank")
def spit(p):
    p.shadow(128, 220)
    flame(p, 128, GROUND, 110, 60)
    for x in (34, 222):
        p.tube("M%d,%d L%d,%d" % (x - 18, GROUND, x, 116), IRON, 6)
        p.tube("M%d,%d L%d,%d" % (x + 18, GROUND, x, 116), IRON, 6)
    for x in (34, 222):
        p.tube("M%d,104 L%d,124" % (x - 8, x), IRON, 5); p.tube("M%d,104 L%d,124" % (x + 8, x), IRON, 5)
    bird = smooth([(78, 118), (96, 92), (136, 84), (170, 96), (182, 120), (166, 142), (124, 150), (88, 142)])
    p.path(bird, "#c0742f")
    with p.clip(bird):
        p.oval(140, 140, 50, 18, shade("#c0742f", -.25), line=False)
        p.oval(108, 98, 22, 8, "#e9a85a", line=False, opacity=.8)
    p.path(capsule_d((168, 112), (196, 98), 16, 12), "#c0742f")
    p.path(capsule_d((90, 128), (64, 140), 14, 10), "#c0742f")
    p.tube("M20,120 L232,120", STEEL_D, 6)
    p.tube("M232,120 L242,120 L242,146 L250,146", IRON, 5)
    p.circle(250, 146, 4, WOOD)


@A("ladle", "Ladle", "items/tools/ladle", "ladle", note="deep round bowl, long handle with a hanging hook")
def ladle(p):
    p.shadow(114, 110)
    with p.group("translate(0,12)"):
        p.tube(smooth([(160, 150), (176, 110), (196, 50), (204, 28), (212, 22), (218, 30)], closed=False), STEEL, 9)
        prof = [(150, 58), (178, 54), (200, 38), (212, 16)]
        vessel(p, prof, STEEL, cx=110, inside=STEEL_D, light=.6, tilt=.35)
        p.circle(213, 24, 2, STEEL_D, line=False)


@A("wooden-spoon", "Wooden spoon", "items/tools/wooden-spoon", "wooden spoon")
def wooden_spoon(p):
    with placed(p, 128, 128, 45, 250):
        hd = rect_d(-8, 70, 16, 180, 8)
        p.path(hd, WOOD)
        bowl = smooth([(0, 0), (22, 10), (26, 40), (16, 70), (6, 86), (-6, 86), (-16, 70), (-26, 40), (-22, 10)])
        p.path(bowl, WOOD)
        p.rect(-6.5, 70, 13, 24, WOOD, line=False)
        with p.clip(bowl):
            p.oval(0, 40, 17, 28, shade(WOOD, -.15), line=False)
            p.stroke("M-10,30 Q-4,50 -8,70", WOOD_L, 2)
        with p.clip(hd):
            for x in (-3, 3):
                p.stroke("M%d,100 L%d,240" % (x, x + 1), WOOD_D, 1.2, opacity=.6)
            p.rect(3, 60, 8, 200, shade(WOOD, -.15), line=False)


@A("spatula", "Spatula", word="spatula", note="slotted turner")
def spatula(p):
    with placed(p, 128, 128, 40, 250):
        blade = rect_d(-30, 0, 60, 78, (12, 12, 6, 6))
        p.path(smooth([(-8, 74, 0), (8, 74, 0), (6, 110, 0), (-6, 110, 0)], t=0), STEEL)
        p.path(blade, STEEL)
        with p.clip(blade):
            p.path(rect_d(10, -4, 30, 90), shade(STEEL, -.15), line=False)
        for x in (-16, -5, 6, 17):
            p.rect(x - 3, 12, 6, 48, "#f4f1ea", r=3, line=outline(STEEL), width=2)
        handle_l(p, 108, 250, 20, BLACK)


@A("whisk", "Whisk", word="whisk", note="balloon whisk of steel wire loops")
def whisk(p):
    with placed(p, 128, 128, -35, 240):
        for w, a in ((60, 1), (40, .8), (18, .6), (0, .5)):
            d = smooth([(0, 140), (-w * .6, 100), (-w, 40), (-w * .7, 6), (0, 0), (w * .7, 6), (w, 40), (w * .6, 100)], t=.9)
            p.path(d, "none", line=outline(STEEL), width=6)
            p.path(d, "none", line=STEEL, width=3)
        handle_l(p, 132, 240, 22, STEEL, rivets=0)
        p.circle(0, 228, 5, "#f4f1ea", line=STEEL_D, width=2)
        p.rect(-14, 130, 28, 10, STEEL_D, r=3)


@A("rolling-pin", "Rolling pin", word="rolling pin")
def rolling_pin(p):
    p.shadow(128, 220, y=176, h=10)
    with p.group("rotate(-12 128 128)"):
        for x0, x1 in ((14, 50), (206, 242)):
            p.rect(x0, 114, x1 - x0, 24, WOOD_D, r=11)
        body = rect_d(48, 98, 160, 56, 10)
        p.path(body, WOOD)
        with p.clip(body):
            p.rect(40, 136, 180, 20, shade(WOOD, -.18), line=False)
            p.rect(40, 106, 180, 8, WOOD_L, line=False, opacity=.8)
            for y in (122, 130):
                p.stroke("M60,%d Q120,%d 200,%d" % (y, y - 4, y + 2), WOOD_D, 1.2, opacity=.5)
        p.path(body, "none", line=outline(WOOD))
        for x in (48, 208):
            p.oval(x, 126, 6, 28, shade(WOOD, .1))


@A("grater", "Grater", word="grater", note="four-sided box grater with a handle on top")
def grater(p):
    p.shadow(128, 150)
    col = STEEL
    fd = poly([(80, 76), (156, 76), (168, GROUND), (68, GROUND)])
    sd = poly([(156, 76), (184, 66), (198, GROUND - 10), (168, GROUND)])
    p.path(sd, shade(col, -.2))
    p.path(fd, col)
    with p.clip(fd):
        for r in range(9):
            cut = lift = ""
            for c in range(5):
                x, y = 86 + c * 17 + (r % 2) * 8, 94 + r * 15
                cut += "M%d,%d Q%d,%d %d,%d Z " % (x - 5, y + 3, x, y - 7, x + 5, y + 3)
                lift += "M%d,%d Q%d,%d %d,%d " % (x - 5, y + 3, x, y - 7, x + 5, y + 3)
            p.path(cut, "#3d4047", line=False)
            p.stroke(lift, WHITE, 1.5)
        p.path(poly([(84, 70), (92, 70), (82, 240), (74, 240)]), WHITE, line=False, opacity=.4)
    with p.clip(sd):
        p.path(" ".join(ellipse_d(164 + c * 12 + r * .8, 86 + r * 12 - c * 4, 2.2, 2.2) for r in range(12) for c in range(2)), "#3d4047", line=False)
    p.path(fd, "none", line=outline(col)); p.path(sd, "none", line=outline(col))
    p.poly([(80, 76), (156, 76), (184, 66), (108, 66)], shade(col, .2))
    p.tube(smooth([(104, 70), (110, 36), (160, 30), (166, 66)], closed=False), BLACK, 10)


@A("colander", "Colander", word="colander", note="perforated steel bowl on a foot ring, two handles")
def colander(p):
    p.shadow(128, 200)
    col = "#d1d5da"
    vessel(p, [(GROUND - 14, 46), (GROUND - 2, 50)], col, open_=False)
    for s in (-1, 1):
        p.path(smooth([(128 + s * 88, 98), (128 + s * 114, 92), (128 + s * 116, 104), (128 + s * 88, 114)]), col)
        p.oval(128 + s * 106, 100, 4, 3, shade(col, -.5), line=False)
    prof = [(96, 98), (130, 92), (170, 76), (206, 52), (GROUND - 12, 44)]
    v = vessel(p, prof, col, inside=shade(col, -.25))
    import math
    pts = []
    for row, y in enumerate((124, 144, 164, 186, 204)):
        r = r_at(prof, y)
        for k in range(-5, 6):
            a = k / 6.0 + (row % 2) * .08
            if abs(a) < .74: pts.append((128 + r * math.sin(a * math.pi / 2), y + 10 * math.cos(a * math.pi / 2) * .6))
    holes(p, v["d"], pts, 3.2, "#5b6068")
    rim_ellipse(p, 128, 96, 98, 29, col, inside=shade(col, -.25))
    with p.clip(ellipse_d(128, 96, 98, 29)):
        for k in range(-4, 5):
            p.circle(128 + k * 18, 112, 2.6, "#7c828b", line=False)


@A("sieve", "Sieve", word="sieve", note="mesh bowl on a long handle, a hook on the far rim")
def sieve(p):
    p.shadow(104, 120)
    with p.group("translate(0,36)"):
        mesh = "#c6cbd0"
        p.tube(smooth([(170, 110), (210, 96), (248, 84)], closed=False), BLACK, 10)
        p.tube("M36,112 L18,114", STEEL, 5)
        prof = [(110, 74), (134, 70), (166, 50), (188, 20)]
        d = lathe_d(prof, 104)
        p.path(d, mesh)
        with p.clip(d):
            p.stroke(" ".join("M%d,100 l30,110 M%d,100 l-30,110" % (104 + i * 7, 104 + i * 7) for i in range(-14, 14)), "#8d949b", 1)
            p.path(band_d(prof, 104, .45, 1.3), "#000", line=False, opacity=.15)
        p.path(d, "none", line=outline(mesh))
        rim_ellipse(p, 104, 110, 74, 22, mesh, inside="#a9afb6")
        with p.clip(ellipse_d(104, 110, 74, 22)):
            p.stroke(" ".join("M%d,80 l20,60" % (104 + i * 7) for i in range(-12, 12)), "#8d949b", 1)
        p.path(ellipse_d(104, 110, 74, 22), "none", line=STEEL_D, width=5)


@A("skimmer", "Skimmer", word="skimmer", note="a flat perforated disc on a long handle")
def skimmer(p):
    import math
    with placed(p, 128, 128, 45, 250):
        p.tube("M0,88 L0,244", STEEL, 10)
        d = ellipse_d(0, 46, 46, 46)
        p.path(d, STEEL)
        pts = [(0, 46)] + [(r * math.cos(a), 46 + r * math.sin(a)) for r, n in ((16, 6), (32, 12)) for a in (2 * math.pi * k / n for k in range(n))]
        holes(p, d, pts, 4, "#f4f1ea", line=STEEL_D)
        p.oval(-22, 30, 6, 12, WHITE, rot=40, line=False, opacity=.6)
        p.circle(0, 236, 4, "#f4f1ea", line=STEEL_D, width=2)


@A("peeler", "Peeler", word="peeler", note="swivel peeler: a slotted blade in a U frame on a handle")
def peeler(p):
    with placed(p, 128, 128, 40, 236):
        frame = "M-16,104 L-18,16 Q-18,0 0,0 Q18,0 18,16 L16,104"
        p.tube(frame, STEEL, 6)
        blade = rect_d(-8, 12, 16, 84, 6)
        p.path(blade, shade(STEEL, .1))
        p.rect(-2, 22, 4, 64, "#3d4047", r=2, line=False)
        p.tube("M0,4 L0,12 M0,96 L0,102", STEEL_D, 4)
        handle_l(p, 98, 236, 30, "#e36a2d", rivets=0)
        p.circle(0, 220, 6, "#f4f1ea", line=outline("#e36a2d"), width=2)


@A("kitchen-knife", "Kitchen knife", "items/tools/kitchen-knife", "kitchen knife", note="chef's knife: wide pointed blade, riveted handle")
def kitchen_knife(p):
    with placed(p, 128, 128, 45, 256):
        # spine straight on the left, the edge deepest at the heel, curving up to the point
        blade = smooth([(-6, 0, 0), (-10, 60), (-10, 152, 0), (34, 152, 0), (32, 104), (22, 50), (6, 14)], t=.7)
        p.path(blade, STEEL)
        with p.clip(blade):
            p.path(smooth([(40, 160), (36, 104), (26, 50), (8, 10), (14, 0), (60, 0), (60, 160)]), shade(STEEL, .35), line=False)
            p.path(poly([(-14, 0), (-4, 0), (-4, 160), (-14, 160)]), shade(STEEL, -.12), line=False)
        p.path(blade, "none", line=outline(STEEL))
        p.rect(-12, 148, 26, 12, STEEL_D, r=4)
        hd = smooth([(-11, 158, 0), (13, 158, 0), (12, 220), (16, 250), (6, 256), (-12, 254), (-10, 220)], t=.6)
        p.path(hd, BLACK)
        p.sheen(hd, -8, -4, WHITE, .2)
        for y in (180, 210, 238):
            p.circle(1, y, 3, STEEL, line=STEEL_D, width=1.2)


@A("cleaver", "Cleaver", "items/tools/cleaver", note="wide rectangular blade with a hanging hole, wooden handle")
def cleaver(p):
    with p.group("rotate(-30 128 128)"):
        blade = rect_d(20, 70, 140, 88, (4, 10, 4, 4))
        p.path(blade, STEEL)
        with p.clip(blade):
            p.rect(10, 144, 160, 20, shade(STEEL, .35), line=False)
            p.rect(10, 60, 160, 14, STEEL_D, line=False)
        p.path(blade, "none", line=outline(STEEL))
        p.circle(40, 92, 8, "#f4f1ea", line=outline(STEEL))
        p.rect(156, 82, 14, 20, STEEL_D, r=3)
        hd = rect_d(166, 80, 76, 24, (3, 11, 11, 3))
        p.path(hd, WOOD)
        with p.clip(hd):
            p.rect(160, 96, 90, 10, WOOD_D, line=False)
        p.path(hd, "none", line=outline(WOOD))
        for x in (186, 220):
            p.circle(x, 91, 3.2, STEEL, line=STEEL_D, width=1.2)


@A("chopping-board", "Chopping board", word="chopping board", note="a thick board with a handle hole, a few grain lines")
def chopping_board(p):
    p.shadow(140, 220, y=180, h=14)
    M = "matrix(.8,-.12,.42,.55,%d,%d)"
    def board(fill, line=True):
        body, tab = rect_d(0, 0, 176, 150, 16), rect_d(166, 50, 48, 50, (0, 22, 22, 0))
        p.path(tab, fill, line=line); p.path(body, fill, line=line)
        p.rect(160, 53, 20, 44, fill, line=False)
        return body
    with p.group(M % (14, 112)):
        board(shade(WOOD, -.25))
    with p.group(M % (14, 98)):
        body = board(WOOD)
        with p.clip(body):
            for k in range(7):
                p.stroke("M0,%d Q90,%d 180,%d" % (14 + k * 20, 8 + k * 20, 18 + k * 20), WOOD_D, 1.6, opacity=.45)
            p.oval(40, 30, 26, 9, WOOD_L, line=False, opacity=.7)
        p.oval(196, 75, 9, 9, "#4a2e16")


# ---- small tools ----------------------------------------------------------------------------------------------------
@A("tin-opener", "Tin opener", word="tin opener", note="butterfly opener: two handles hinged in the head, drive wheel and cutter, the winged key at the side")
def tin_opener(p):
    import math
    p.shadow(128, 150)
    red = "#c8392f"
    with p.group("rotate(-18 128 130)"):
        # the far handle (darker) and the near one, meeting at the hinge in the head
        p.path(smooth([(132, 96, 0), (146, 108), (160, 200), (156, 226), (144, 228), (136, 204), (124, 110)], t=.8), shade(red, -.28))
        p.path(smooth([(124, 96, 0), (132, 110), (122, 204), (112, 228), (100, 226), (98, 200), (110, 108)], t=.8), red)
        head = rect_d(96, 58, 64, 52, 12)
        p.path(head, STEEL)
        p.sheen(head, 102, 110, WHITE, .5)
        p.circle(128, 84, 6, STEEL_D)
        # toothed drive wheel and the small sharp cutter disc, side by side at the hinge
        teeth = [(112 + (12 if i % 2 == 0 else 9) * math.cos(math.pi * i / 10), 116 + (12 if i % 2 == 0 else 9) * math.sin(math.pi * i / 10)) for i in range(20)]
        p.poly(teeth, STEEL_D, width=2)
        p.circle(112, 116, 3, STEEL, line=False)
        p.circle(142, 116, 8, shade(STEEL, .25), width=2)
        p.circle(142, 116, 2.5, STEEL_D, line=False)
        # the butterfly key out of the head's side
        p.rect(158, 78, 16, 12, STEEL, r=3)
        p.path(smooth([(172, 84, 0), (196, 56), (212, 58), (210, 78), (182, 84, 0), (210, 90), (212, 110), (196, 112)]), STEEL)
        p.oval(200, 68, 5, 3, WHITE, rot=-40, line=False, opacity=.6)


@A("bottle-opener", "Bottle opener", word="bottle opener", note="steel head with a crown-cap lip on a wooden handle, a cap beside it")
def bottle_opener(p):
    p.shadow(128, 200, y=200, h=12)
    with p.group("rotate(-30 128 128)"):
        head = smooth([(24, 128), (30, 94), (62, 80), (94, 90), (112, 116, 0), (112, 140, 0), (94, 166), (62, 176), (30, 162)])
        hole = rect_d(44, 110, 40, 30, (3, 3, 15, 15))     # the flat top edge is the lip that lifts the cap
        p.raw('<path d="%s %s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="3" stroke-linejoin="round"/>'
              % (head, hole, STEEL, outline(STEEL)))
        p.oval(40, 108, 6, 12, WHITE, rot=20, line=False, opacity=.6)
        hd = rect_d(104, 112, 130, 32, (4, 16, 16, 4))
        p.path(hd, WOOD)
        with p.clip(hd):
            p.rect(100, 134, 140, 12, WOOD_D, line=False)
            p.stroke("M120,122 Q170,118 220,124", WOOD_L, 2)
        p.path(hd, "none", line=outline(WOOD))
        p.circle(220, 128, 5, "#f4f1ea", line=WOOD_D, width=2)
    cap = "#d8463a"
    import math
    pts = [(196 + (22 if i % 2 == 0 else 19) * math.cos(math.pi * i / 12), 196 + (9 if i % 2 == 0 else 8) * math.sin(math.pi * i / 12)) for i in range(24)]
    p.path(poly(pts), shade(cap, -.2))
    p.oval(196, 192, 19, 7, cap)


@A("corkscrew", "Corkscrew", word="corkscrew", note="T-handle with a steel spiral worm")
def corkscrew(p):
    p.shadow(128, 60)
    # the worm: a spiral as alternating front and back strokes
    top, bot, r = 104, 226, 14
    n = 6
    pts = []
    import math
    for i in range(n * 8 + 1):
        t = i / (n * 8)
        pts.append((128 + r * math.sin(t * n * 2 * math.pi) * (1 - .4 * t * t), top + (bot - top) * t))
    d = smooth(pts, closed=False)
    p.stroke(d, outline(STEEL), 9)
    p.stroke(d, STEEL, 5)
    p.stroke(d, WHITE, 1.5, opacity=.5)
    p.rect(122, 70, 12, 40, STEEL, r=3)
    hd = smooth([(36, 54), (128, 46), (220, 54), (226, 66), (220, 78), (128, 74), (36, 78), (30, 66)])
    p.path(hd, WOOD)
    with p.clip(hd):
        p.rect(20, 66, 220, 14, WOOD_D, line=False)
        p.stroke("M50,56 Q128,52 206,56", WOOD_L, 2.5)
    p.path(hd, "none", line=outline(WOOD))
    p.oval(128, 62, 9, 6, BRASS)


@A("nutcracker", "Nutcracker", word="nutcracker", note="hinged steel cracker, a walnut between its jaws")
def nutcracker(p):
    p.shadow(128, 200)
    for s, c in ((1, shade(STEEL, -.12)), (-1, STEEL)):
        d = smooth([(128 + s * 4, 40), (128 + s * 20, 52), (128 + s * 26, 98), (128 + s * 60, 204), (128 + s * 64, 222),
                    (128 + s * 50, 226), (128 + s * 44, 210), (128 + s * 10, 104), (128 + s * 2, 56)], t=.8)
        p.path(d, c)
        with p.clip(d):
            for k in range(5):
                y = 70 + k * 7
                p.stroke("M%d,%d L%d,%d" % (128 + s * 6, y, 128 + s * 30, y), shade(STEEL, -.4), 2)
    p.circle(128, 44, 10, STEEL_D)
    p.circle(128, 44, 4, STEEL)
    nut = smooth([(128, 74), (148, 80), (156, 98), (148, 118), (128, 124), (108, 118), (100, 98), (108, 80)])
    p.path(nut, "#b47c45")
    with p.clip(nut):
        p.stroke("M128,74 Q120,98 128,124", "#6e4320", 2.5)
        p.stroke("M112,86 Q118,98 110,112 M144,86 Q138,98 146,112", "#6e4320", 1.6)
        p.oval(144, 108, 10, 12, shade("#b47c45", -.2), line=False, opacity=.6)
    p.path(nut, "none", line=outline("#b47c45"))
    for x, y in ((180, 220), (204, 222)):
        p.oval(x, y, 11, 9, "#b47c45")
        p.stroke("M%d,%d Q%d,%d %d,%d" % (x, y - 9, x - 3, y, x, y + 9), "#6e4320", 2)


@A("nutcracker-soldier", "Nutcracker doll", word="nutcracker", note="painted wooden soldier, front view")
def nutcracker_soldier(p):
    p.shadow(128, 110)
    red, blk, gold, skin, wh = "#c9343a", "#2c2a30", "#e2b84a", "#f1cfa8", "#f4f1ea"
    p.rect(84, 218, 88, 14, "#3c7a4a", r=3)
    for x in (110, 146):
        p.rect(x - 12, 160, 24, 46, WHITE)
        p.rect(x - 13, 196, 26, 24, blk, r=(2, 2, 6, 6))
    for s in (-1, 1):
        p.rect(128 + s * 44 - 9, 104, 18, 62, red, r=8)
        p.circle(128 + s * 44, 170, 8, wh)
    body = rect_d(94, 100, 68, 68, (10, 10, 4, 4))
    p.path(body, red)
    with p.clip(body):
        p.rect(90, 150, 80, 12, blk, line=False)
        p.rect(122, 150, 12, 12, gold, line=False)
        for y in (112, 124, 136):
            p.stroke("M108,%d L148,%d" % (y, y), gold, 3)
    p.path(body, "none", line=outline(red))
    for s in (-1, 1):
        p.rect(128 + s * 38 - 12, 98, 24, 10, gold, r=4)
    # head: face, white beard and big jaw, eyes, moustache
    p.rect(104, 58, 48, 44, skin, r=10)
    p.path(smooth([(102, 76), (154, 76), (156, 98), (140, 112), (116, 112), (100, 98)]), wh)
    p.rect(114, 82, 28, 14, "#7a2a22", r=3)
    p.rect(116, 84, 24, 5, wh, r=1, line=False)
    p.path(smooth([(104, 80), (114, 74), (128, 78), (142, 74), (152, 80), (142, 84), (128, 82), (114, 84)]), wh)
    for x in (118, 138):
        p.eye(x, 68, 3)
    p.oval(128, 74, 4, 3, "#e8a08a", line=False)
    hat = rect_d(102, 18, 52, 44, (6, 6, 2, 2))
    p.path(hat, blk)
    with p.clip(hat):
        p.rect(98, 50, 60, 6, gold, line=False)
        p.path(regular_d(128, 34, 9, 5), gold, line=False)
    p.path(hat, "none", line=outline(blk))
    p.path(capsule_d((128, 20), (128, 8), 8, 5), wh)


@A("measuring-jug", "Measuring jug", word="measuring jug", note="glass jug with scale marks (no numbers), a pour spout")
def measuring_jug(p):
    p.shadow(120, 150)
    ln = "#7fa2ae"
    p.tube(handle_d(170, 80, 168, 196, 40, .4), GLASS, 18)
    prof = [(64, 62), (GROUND - 2, 56)]
    d = lathe_d(prof, 118)
    p.path(d, GLASS, line=ln)
    with p.clip(d):
        p.path(lathe_d([(140, 64), (GROUND - 2, 56)], 118), "#f0a646", line=False)
        p.path(ellipse_d(118, 140, 62, 18), "#f7c06a", line="#c47a22", width=2)
        for k in range(8):
            y = 90 + k * 16
            p.stroke("M136,%d L%d,%d" % (y, 160 if k % 2 == 0 else 150, y + 2), "#d04040", 2.5)
        p.path(band_d(prof, 118, -.8, -.62), WHITE, line=False, opacity=.7)
    p.path(d, "none", line=ln)
    p.path(ellipse_d(118, 64, 62, 18), "#e6f2f5", line=ln, width=3)
    spout(p, 118, 64, 62, 18, GLASS, inside="#e6f2f5", body_r=62, reach=20, lift=10, line=ln)


@A("mortar-pestle", "Mortar and pestle", "items/tools/mortar", note="granite bowl with a pestle resting in it")
def mortar_pestle(p):
    p.shadow(128, 190)
    st = "#9a9894"
    prof = [(110, 88), (140, 86), (190, 70), (GROUND - 2, 54)]
    v = vessel(p, prof, st, inside=shade(st, -.35), light=.25)
    with p.clip(v["d"]):
        import random
        R = random.Random(4)
        for i in range(50):
            p.circle(R.uniform(40, 216), R.uniform(118, 232), R.uniform(1, 2.2), shade(st, R.choice((-.35, .35))), line=False)
    with p.clip(ellipse_d(128, 110, 88, 26)):
        p.oval(124, 122, 50, 12, "#e8d9a8", line=False)
        for x, y in ((104, 118), (120, 124), (140, 120), (150, 126)):
            p.circle(x, y, 3, "#6b4a2b", line=False)
    # the pestle: seen only above the bowl's front lip
    above = "M0,0 L256,0 L256,110 L216,110 " + " ".join(arc_d(128, 110, 88, 26, 0, 180).split(" ")[1:]) + " L0,110 Z"
    with p.clip(above):
        pe = capsule_d((128, 128), (180, 30), 24, 32)
        p.path(pe, shade(st, .2))
        p.sheen(pe, 0, 0, WHITE, 0)
        with p.clip(pe):
            p.path(capsule_d((120, 128), (170, 30), 4, 6), WHITE, line=False, opacity=.4)


@A("oven-glove", "Oven glove", word="oven glove", note="quilted mitten with a hanging loop")
def oven_glove(p):
    col = "#d64a3c"
    p.tube("M118,200 Q106,236 130,232", "#e9e2d0", 4)
    mit = smooth([(84, 200, 0), (78, 140), (58, 112), (44, 86), (54, 72), (74, 84), (90, 104), (92, 60), (110, 26), (140, 20), (166, 36),
                  (176, 80), (172, 150), (168, 200, 0)], t=.9)
    p.path(mit, col)
    with p.clip(mit):
        for k in range(-10, 12):
            p.stroke("M%d,0 L%d,256" % (k * 22, k * 22 + 120), shade(col, -.25), 1.8)
            p.stroke("M%d,0 L%d,256" % (k * 22 + 120, k * 22), shade(col, -.25), 1.8)
        p.path(smooth([(150, 30), (178, 60), (178, 200), (150, 200)]), shade(col, -.15), line=False, opacity=.7)
    p.path(mit, "none", line=outline(col))
    p.rect(78, 190, 96, 30, "#f1ead8", r=6)
    with p.clip(rect_d(78, 190, 96, 30, 6)):
        for x in range(80, 176, 12):
            p.rect(x, 190, 6, 30, "#e0d4b8", line=False)
    p.rect(78, 190, 96, 30, "none", r=6, line=outline("#f1ead8"))


@A("juicer", "Citrus juicer", word="juicer", note="glass reamer: a ribbed cone in a dish with a spout, half a lemon by it")
def juicer(p):
    p.shadow(118, 200)
    ln = "#7fa2ae"
    p.shape([(46, 168), (24, 156, 0), (40, 176)], GLASS, line=ln)
    prof = [(160, 92), (200, 84), (GROUND - 4, 70)]
    v = vessel(p, prof, GLASS, cx=118, inside="#e6f2f5", side=-.08, light=.5, line=ln)
    with p.clip(ellipse_d(118, 160, 92, 28)):
        p.oval(118, 170, 70, 18, "#f7e27a", line=False, opacity=.8)
    cone = smooth([(78, 168, 0), (92, 136), (106, 98), (114, 80), (122, 80), (130, 98), (144, 136), (158, 168, 0), (118, 178)])
    p.path(cone, GLASS, line=ln)
    with p.clip(cone):
        for x in (-30, -16, -4, 8, 20, 32):
            p.stroke("M%s,80 L%d,178" % (118 + x * .12, 118 + x), ln, 1.6)
    p.path(cone, "none", line=ln)
    lem = "#f2d43a"
    p.oval(204, 206, 38, 24, lem)
    p.oval(204, 200, 32, 18, "#fbeea0", line=outline(lem), width=2)
    import math
    for k in range(8):
        a = k * math.pi / 4
        p.stroke("M204,200 L%s,%s" % (204 + 26 * math.cos(a), 200 + 14 * math.sin(a)), "#f2d43a", 1.6)


@A("can", "Tin can", word="can", note="a food tin with a plain picture label (tomato), no lettering")
def can(p):
    p.shadow(128, 140)
    prof = [(62, 63), (GROUND - 2, 63)]
    v = vessel(p, prof, STEEL, open_=False, sheen=(-.75, -.55), light=.6)
    ring(p, prof, 82, GROUND - 22, "#cf3b2f", v["d"])
    ring(p, prof, 82, 92, "#f2d24a", v["d"]); ring(p, prof, GROUND - 32, GROUND - 22, "#f2d24a", v["d"])
    with p.clip(v["d"]):
        p.oval(122, 154, 30, 26, "#e8473a", line=outline("#e8473a"), width=2)
        p.oval(112, 146, 8, 6, WHITE, line=False, opacity=.6)
        p.leaf((122, 132), (104, 124), 10, "#4c8a3a"); p.leaf((122, 132), (140, 122), 10, "#4c8a3a")
        p.path(band_d(prof, 128, .55, 1.3), "#000", line=False, opacity=.15)
    for k in (0, 1, 2):
        p.path(ellipse_d(128, 62, 56 - k * 14, 17 - k * 4.4), shade(STEEL, .1 - k * .05), line=STEEL_D, width=1.5)
    p.path(ellipse_d(128, 62, 62, 19), "none", line=outline(STEEL))


@A("jar", "Jar", word="jar", note="glass jar of jam with a screw lid")
def jar(p):
    p.shadow(128, 150)
    ln = "#7fa2ae"
    prof = [(76, 48), (92, 62), (112, 70), (GROUND - 2, 68)]
    d = lathe_d(prof)
    p.path(d, GLASS, line=ln)
    with p.clip(d):
        p.path(lathe_d([(104, 68), (GROUND - 4, 66)]), "#b52a3a", line=False)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.15)
        p.path(band_d(prof, 128, -.78, -.6), WHITE, line=False, opacity=.6)
        p.rect(80, 140, 96, 50, "#f4ecd6", r=4, line="#b9a77e", width=2)
        p.path(smooth([(116, 168), (128, 152), (140, 168), (128, 180)]), "#b52a3a", line=False)
    p.path(d, "none", line=ln)
    prof2 = [(56, 50), (82, 50)]
    v = vessel(p, prof2, "#d2a640", open_=False)
    with p.clip(v["d"]):
        for x in range(80, 180, 8):
            p.stroke("M%d,60 L%d,100" % (x, x), shade("#d2a640", -.25), 2)


# ---- appliances (3/4 view) ------------------------------------------------------------------------------------------
@A("toaster", "Toaster", "items/modern/household/toaster", "toaster", note="two-slot pop-up toaster, toast rising, lever at the side")
def toaster(p):
    p.shadow(124, 210)
    ch = "#c9ced4"
    for x in (92, 140):
        p.path(rect_d(x - 2, 52, 40, 60, (8, 8, 0, 0)), "#d9a35c")
        p.path(rect_d(x + 2, 56, 32, 52, (6, 6, 0, 0)), "#f0d4a0", line=False)
    body = smooth([(40, 226, 0), (36, 120), (44, 90), (70, 80), (180, 80), (204, 90), (212, 120), (208, 226, 0)], t=.7)
    p.path(smooth([(204, 90), (220, 84), (230, 100), (232, 216), (208, 226, 0), (212, 120)], t=.7), shade(ch, -.25))
    p.path(body, ch)
    with p.clip(body):
        p.path(poly([(62, 60), (80, 60), (72, 240), (54, 240)]), WHITE, line=False, opacity=.6)
        p.rect(30, 200, 200, 30, BLACK, line=False)
        p.path(poly([(180, 60), (230, 60), (230, 240), (194, 240)]), shade(ch, -.12), line=False)
    p.path(body, "none", line=outline(ch))
    for x in (92, 140):
        p.rect(x, 84, 36, 8, "#2a2c30", r=3)
        p.path(rect_d(x + 4, 52, 28, 36, (6, 6, 0, 0)), "#d9a35c", line=False) if False else None
    p.rect(212, 128, 18, 30, BLACK, r=3)
    p.rect(212, 132, 26, 8, BLACK, r=3)
    p.circle(222, 180, 7, BLACK)


@A("electric-kettle", "Electric kettle", "items/modern/household/electric-kettle", "kettle", note="jug kettle on its power base, a water window")
def electric_kettle(p):
    p.shadow(124, 170)
    col = "#f2f2f0"
    vessel(p, [(GROUND - 18, 74), (GROUND - 2, 76)], BLACK, open_=False, sheen=False)
    p.path(smooth([(166, 62, 0), (206, 64), (214, 120), (204, 200), (180, 204, 0), (186, 180), (192, 122), (184, 84), (166, 84, 0)], t=.8), shade(col, -.1))
    prof = [(66, 54), (90, 60), (150, 66), (GROUND - 22, 68)]
    v = vessel(p, prof, col, open_=False, side=-.14)
    with p.clip(v["d"]):
        p.rect(80, 96, 14, 104, "#9cc8e0", r=6, line="#5a87a3", width=2)
        p.rect(80, 150, 14, 50, "#6fa7cc", r=0, line=False)
    # the short wide lip moulded into the top's left, then the lid
    spout(p, 128, 66, 54, 16, col, inside="#3a3d42", body_r=56, reach=18, lift=4, a_front=140, a_back=218, dy=20)
    lid(p, 132, 68, 46, 10, col, knob=None)
    p.rect(192, 196, 10, 8, "#3c8ade", r=2)


@A("coffee-machine", "Coffee machine", "items/modern/household/coffee-machine", "coffee machine", note="espresso machine: group head, portafilter, a cup on the drip tray")
def coffee_machine(p):
    p.shadow(124, 220)
    ch = "#c3c8ce"
    fd, td, sd = p.box(30, 56, 168, 176, 22, 14, ch)
    with p.clip(fd):
        p.rect(30, 56, 168, 40, shade(ch, -.05), line=False)
        p.path(poly([(30, 140), (198, 140), (198, 216), (30, 216)]), "#3a3d42", line=outline(ch), width=2)
        p.path(poly([(46, 60), (60, 60), (60, 232), (46, 232)]), WHITE, line=False, opacity=.4)
    p.path(fd, "none", line=outline(ch))
    for x, c in ((60, "#e14b3c"), (84, "#3fae5a")):
        p.circle(x, 76, 6, c)
    p.circle(170, 76, 14, BLACK); p.circle(170, 76, 6, STEEL)
    # group head + portafilter
    p.rect(98, 96, 44, 22, STEEL_D, r=3)
    p.rect(92, 116, 56, 12, STEEL, r=4)
    p.tube("M146,122 L196,136", BLACK, 11)
    # steam wand
    p.tube("M176,104 L182,104 L184,160", STEEL, 5)
    # drip tray and cup
    p.rect(52, 210, 130, 14, STEEL, r=3)
    p.tube(handle_d(140, 178, 140, 200, 14), WHITE, 6)
    v = vessel(p, [(174, 22), (196, 18), (208, 14)], WHITE, cx=120, contents="#5a3018", depth=.5, light=.5)
    p.stroke("M114,130 L114,168 M126,130 L126,168", "#5a3018", 3)


@A("blender", "Blender", word="blender", note="glass jug on a motor base, a smoothie inside")
def blender(p):
    p.shadow(128, 150)
    base = smooth([(70, 230, 0), (78, 160, 0), (178, 160, 0), (186, 230, 0)], t=0)
    p.path(base, "#3a3d42")
    p.sheen(base, 86, 100, WHITE, .25)
    p.circle(128, 198, 14, STEEL); p.circle(128, 198, 5, "#3a3d42")
    p.circle(100, 210, 4, "#e14b3c", line=False)
    p.rect(92, 150, 72, 16, "#2a2c30", r=3)
    ln = "#7fa2ae"
    p.tube(smooth([(174, 60), (204, 64), (204, 132), (172, 140)], closed=False), "#3a3d42", 14)
    jug = smooth([(78, 44, 0), (182, 44, 0), (166, 150, 0), (90, 150, 0)], t=0)
    p.path(jug, GLASS, line=ln)
    with p.clip(jug):
        p.path(poly([(70, 96), (190, 96), (190, 160), (70, 160)]), "#e8687f", line=False)
        p.path(ellipse_d(128, 96, 56, 8), "#f08ea0", line="#b8475d", width=2)
        p.path(poly([(92, 40), (104, 40), (98, 152), (86, 152)]), WHITE, line=False, opacity=.6)
    p.path(jug, "none", line=ln)
    p.poly([(106, 144), (150, 138), (128, 148)], STEEL, width=2)
    p.rect(72, 32, 116, 16, "#3a3d42", r=4)
    p.rect(116, 22, 28, 12, "#3a3d42", r=3)


@A("microwave", "Microwave", "items/modern/electronics/microwave", "microwave", note="a box with a dark glass door, a dish inside, buttons at the right")
def microwave(p):
    p.shadow(128, 230)
    col = "#e9eaec"
    fd, td, sd = p.box(20, 80, 196, 132, 22, 16, col)
    door = rect_d(30, 90, 140, 112, 6)
    p.path(door, "#2e3238", line=outline(col))
    win = rect_d(42, 102, 116, 88, 4)
    p.path(win, "#4a5560")
    with p.clip(win):
        p.oval(100, 176, 42, 10, "#c9cbce", line=False)
        p.oval(100, 168, 24, 10, "#e3a24a", line="#9a6324", width=1.5)
        p.path(poly([(60, 100), (90, 100), (56, 200), (40, 200)]), WHITE, line=False, opacity=.15)
    p.rect(176, 92, 32, 108, shade(col, -.06), r=3, line=outline(col), width=2)
    p.rect(180, 98, 24, 12, "#2e3238", r=2)
    for r_ in range(4):
        for c_ in range(2):
            p.rect(181 + c_ * 12, 118 + r_ * 12, 9, 8, shade(col, -.2), r=2, width=1.5)
    p.circle(192, 182, 9, shade(col, -.15))
    p.rect(160, 120, 6, 50, STEEL_D, r=3)


@A("fridge", "Fridge", "items/modern/electronics/fridge-freezer", "fridge", note="tall white fridge-freezer, freezer door below")
def fridge(p):
    p.shadow(122, 150)
    col = "#f1f2f2"
    fd, td, sd = p.box(62, 22, 112, 206, 26, 12, col)
    p.stroke("M62,150 L174,150", outline(col), 3)
    with p.clip(fd):
        p.path(poly([(70, 20), (84, 20), (84, 232), (70, 232)]), WHITE, line=False, opacity=.9)
    for y0, y1 in ((96, 140), (158, 196)):
        p.rect(154, y0, 8, y1 - y0, STEEL, r=4)
    p.rect(66, 226, 104, 6, "#3a3d42", r=2)
    p.rect(94, 46, 26, 20, "#f2c84b", r=2, line=outline("#f2c84b"), width=1.5)
    p.rect(120, 52, 18, 22, "#6fb4e0", r=2, line=outline("#6fb4e0"), width=1.5)


@A("stove-cooker", "Cooker", "items/modern/electronics/cooker", "stove", note="four rings on top, knobs, an oven with a window")
def stove_cooker(p):
    p.shadow(122, 230)
    col = "#eeeeec"
    fd, td, sd = p.box(30, 100, 176, 132, 34, 40, col, top="#2e3238")
    for (x, y, r) in ((70, 92, 22), (130, 92, 18), (88, 74, 16), (148, 72, 20)):
        p.path(ellipse_d(x + 10, y + 2, r, r * .38), "#45494f", line="#1c1e22", width=2)
        p.path(ellipse_d(x + 10, y + 2, r * .55, r * .2), "#d8452b", line=False, opacity=.0 if r != 22 else .9)
    p.rect(30, 100, 176, 26, shade(col, -.08), line=outline(col), width=2)
    for x in (50, 78, 106, 134):
        p.circle(x, 113, 7, "#3a3d42")
    p.rect(160, 107, 32, 12, "#2e3238", r=2)
    door = rect_d(42, 134, 152, 86, 4)
    p.path(door, col, line=outline(col), width=2)
    p.rect(56, 156, 124, 54, "#2e3238", r=4)
    with p.clip(rect_d(56, 156, 124, 54, 4)):
        p.rect(56, 186, 124, 3, STEEL, line=False)
        p.oval(118, 184, 34, 8, "#c97a3a", line=False)
        p.path(poly([(70, 150), (92, 150), (74, 214), (52, 214)]), WHITE, line=False, opacity=.15)
    p.rect(62, 140, 112, 8, STEEL, r=4)


@A("wood-stove", "Wood-burning stove", word="stove", note="cast-iron kitchen range on legs: fire door, oven, hot plates, flue pipe")
def wood_stove(p):
    p.shadow(122, 220)
    ir = "#3f4247"
    p.rect(176, 10, 22, 62, ir)
    p.rect(172, 46, 30, 8, shade(ir, -.2), r=2)
    for x in (40, 188):
        p.path(smooth([(x - 6, 200, 0), (x + 10, 200, 0), (x + 6, GROUND, 0), (x - 4, GROUND, 0)], t=.3), ir)
    fd, td, sd = p.box(30, 92, 170, 112, 26, 22, ir, top=shade(ir, .12))
    for x, y in ((70, 82), (120, 80), (164, 80)):
        p.path(ellipse_d(x, y, 18, 6), shade(ir, -.15), line="#1c1e22", width=2)
    p.rect(26, 88, 178, 8, shade(ir, .2), r=2, line=outline(ir), width=2)
    # fire door with a glowing window, oven door, brass rail
    p.rect(42, 106, 62, 50, shade(ir, .08), r=4)
    win = rect_d(50, 114, 46, 34, 3)
    p.path(win, "#2a1c16")
    with p.clip(win):
        flame(p, 73, 150, 40, 32)
    p.rect(116, 106, 72, 76, shade(ir, .08), r=4)
    p.rect(124, 114, 56, 6, BRASS, r=2, width=2)
    p.circle(176, 146, 5, BRASS, width=2)
    p.rect(42, 166, 62, 26, shade(ir, .08), r=3)
    p.rect(60, 176, 26, 5, BRASS, r=2, width=1.5)
    p.tube("M30,200 L200,200", BRASS, 4)


@A("dishwasher", "Dishwasher", "items/modern/household/dishwasher", "dishwasher", note="front view with the door down, plates and cups in the racks")
def dishwasher(p):
    p.shadow(128, 220)
    col = "#e9eaec"
    fd, td, sd = p.box(40, 40, 168, 150, 18, 12, col)
    p.rect(40, 40, 168, 22, shade(col, -.06), line=outline(col), width=2)
    for x in (60, 76): p.circle(x, 51, 4, "#3a3d42", line=False)
    p.rect(150, 46, 46, 10, "#2e3238", r=2)
    inside = rect_d(50, 66, 148, 120, 3)
    p.path(inside, "#7d858f")
    with p.clip(inside):
        p.rect(50, 66, 148, 120, "#b9c0c7", line=False)
        # upper rack: cups and glasses upside down
        for x in range(64, 192, 24):
            p.path(smooth([(x - 9, 112, 0), (x - 7, 90), (x + 7, 90), (x + 9, 112, 0)], t=.4), "#f4f4f4" if x % 48 else "#9ac8e8", width=2)
        p.stroke("M50,116 L198,116", STEEL_D, 3)
        # lower rack: plates standing on edge
        for x in range(62, 196, 13):
            p.oval(x, 150, 5, 24, "#f7f6f2", width=2)
            p.oval(x, 150, 2, 14, "#5f8fc8", line=False)
        p.stroke("M50,176 L198,176", STEEL_D, 3)
    p.path(inside, "none", line=outline(col))
    # the door lowered toward us
    p.poly([(40, 190), (208, 190), (226, 226), (22, 226)], shade(col, -.1))
    p.poly([(52, 194), (196, 194), (208, 218), (40, 218)], "#9aa2ab", width=2)


@A("bread-oven", "Clay bread oven", word="oven", note="domed clay oven on a stone base, fire glowing in its arched mouth")
def bread_oven(p):
    p.shadow(128, 236)
    stone = "#a8a196"
    base = rect_d(14, 176, 228, 56, 4)
    p.path(base, stone)
    with p.clip(base):
        tones = {0: [], 1: [], 2: []}
        for row, y in enumerate((176, 194, 212)):
            for k in range(-1, 9):
                tones[(k + row) % 3].append(rect_d(14 + k * 32 + (row % 2) * 16, y, 30, 16, 3))
        for t, ds in tones.items():
            p.path(" ".join(ds), shade(stone, (-.1, .08, 0)[t]), line=outline(stone), width=1.5)
    p.path(base, "none", line=outline(stone))
    clay = "#c98a5a"
    dome = smooth([(28, 178, 0), (34, 120), (70, 64), (128, 46), (186, 64), (222, 120), (228, 178, 0)])
    p.path(dome, clay)
    with p.clip(dome):
        p.oval(186, 140, 70, 90, shade(clay, -.18), line=False)
        p.oval(84, 92, 28, 14, shade(clay, .25), rot=-30, line=False)
        p.stroke(arc_d(128, 178, 100, 84, 200, 340), shade(clay, -.3), 2)
    p.path(dome, "none", line=outline(clay))
    mouth = smooth([(96, 178, 0), (98, 140), (128, 118), (158, 140), (160, 178, 0)])
    p.path(mouth, "#2a1a14")
    with p.clip(mouth):
        flame(p, 128, 180, 56, 50)
    p.path(arc_d(128, 178, 40, 66, 180, 360), "none", line=shade(clay, -.4), width=6)
    p.rect(146, 34, 18, 18, clay, r=3)


@A("barbecue", "Kettle barbecue", "items/modern/garden/kettle-barbecue", "grill", note="black kettle grill on three legs, lid on, wheels")
def barbecue(p):
    p.shadow(128, 210)
    blk = "#2e3034"
    for x0, x1 in ((86, 70), (170, 186)):
        p.tube("M%d,150 L%d,224" % (x0, x1), STEEL, 6)
    p.tube("M128,160 L128,214", STEEL, 6)
    p.tube("M74,196 L182,196", STEEL, 3)
    p.oval(128, 200, 30, 7, STEEL_D)
    p.circle(186, 224, 9, BLACK); p.circle(186, 224, 3, STEEL, line=False)
    prof = [(116, 82), (140, 74), (164, 46), (172, 20)]
    bowl = vessel(p, prof, blk, open_=False, light=.3)
    lidd = smooth([(42, 118, 0), (52, 76), (90, 50), (128, 44), (166, 50), (204, 76), (214, 118, 0), (128, 126)])
    p.path(lidd, blk)
    with p.clip(lidd):
        p.oval(176, 90, 50, 50, shade(blk, -.2), line=False)
        p.oval(80, 70, 18, 7, WHITE, rot=-30, line=False, opacity=.35)
    p.path(lidd, "none", line=outline(blk))
    p.path(arc_d(128, 116, 86, 12, 0, 180), "none", line=STEEL, width=3)
    p.rect(110, 30, 36, 10, WOOD, r=5)
    p.tube("M114,40 L114,48 M142,40 L142,48", STEEL, 3)
    for k in range(3): p.rect(100 + k * 10, 62, 6, 10, STEEL_D, r=2, width=1.5)
    p.tube("M50,128 Q36,128 40,140 L54,138", STEEL, 3)


# ---- old ways ---------------------------------------------------------------------------------------------------------
@A("butter-churn", "Butter churn", "items/tools/butter-churn", note="tall wooden staved churn with iron hoops, the dasher handle up through the lid")
def butter_churn(p):
    p.shadow(128, 150)
    prof = [(70, 42), (GROUND - 2, 62)]
    v = vessel(p, prof, WOOD, open_=False, sheen=(-.7, -.5), light=.3)
    with p.clip(v["d"]):
        for k in range(-5, 6):
            p.stroke("M%d,60 L%d,240" % (128 + k * 8, 128 + k * 12), WOOD_D, 1.6)
    for y in (90, 150, 206):
        ring(p, prof, y, y + 8, IRON, v["d"])
    lid(p, 128, 70, 44, 10, WOOD_D)
    p.rect(122, 14, 12, 52, WOOD_L)
    p.oval(128, 14, 9, 6, WOOD_L)


@A("quern", "Quern", "items/tools/quern", note="rotary hand quern: runner stone with its eye and peg handle over the bed stone, meal spilt round")
def quern(p):
    p.shadow(128, 236)
    st = "#9b958b"
    p.oval(128, 214, 124, 26, "#e9dcc0")
    vessel(p, [(156, 98), (GROUND - 18, 102)], shade(st, -.08), open_=False)
    for x, y, w in ((40, 214, 26), (214, 216, 22), (128, 236, 30)):
        p.path(smooth([(x - w, y + 4, 0), (x - w * .4, y - 6), (x + w * .3, y - 7), (x + w, y + 4, 0)]), "#f6f0e0", line=shade("#e9dcc0", -.3), width=2)
    v = vessel(p, [(132, 92), (158, 94)], st, open_=False, light=.3)
    p.oval(128, 132, 92, 28, shade(st, .1))
    p.oval(128, 132, 16, 6, "#3a342c")
    p.oval(128, 128, 6, 3, "#e8c45a", line=False)
    p.tube("M108,126 L148,138", IRON, 4)
    p.oval(197, 136, 10, 4, shade(st, -.3))
    p.rect(190, 64, 14, 72, WOOD, r=6)
    with p.clip(v["d"]):
        import random
        R = random.Random(7)
        for i in range(40):
            p.circle(R.uniform(36, 220), R.uniform(136, 170), 1.6, shade(st, -.3), line=False)


@A("metate", "Metate", "items/tools/metate", note="Mesoamerican basalt grinding slab on three stubby legs, sloping down to the kneeling grinder's end, the mano across it")
def metate(p):
    import random
    R = random.Random(3)
    p.shadow(134, 236, y=224, h=14)
    with p.group("translate(0,18)"):
        st = "#57534f"
        B1, B2, F2, F1 = (20, 138), (206, 86), (240, 132), (54, 184)
        th = 20
        # three stubby legs: two under the high end, one under the low end
        for (x, y, h) in ((196, 120, 52), (62, 196, 10), (222, 146, 44)):
            p.path(poly([(x - 13, y), (x + 13, y), (x + 9, y + h), (x - 9, y + h)]), shade(st, -.2))
        front = poly([F1, F2, (F2[0], F2[1] + th), (F1[0], F1[1] + th)])
        end = poly([B1, F1, (F1[0], F1[1] + th), (B1[0], B1[1] + th)])
        top = poly([B1, B2, F2, F1])
        p.path(end, shade(st, -.3)); p.path(front, shade(st, -.15))
        p.path(top, st)
        with p.clip(top):
            p.oval(130, 136, 96, 22, shade(st, -.14), rot=-17, line=False)   # the worn hollow
        for d, k in ((top, .3), (front, .2), (end, .1)):
            with p.clip(d):
                for i in range(40):
                    p.circle(R.uniform(16, 244), R.uniform(80, 210), R.uniform(1, 2.2), shade(st, R.choice((-.4, k))), line=False)
        p.path(top, "none", line=outline(st))
        # meal at the low end, a heap of maize kernels at the high end
        meal = "#efe3b8"
        p.path(smooth([(40, 160), (56, 148), (80, 150), (90, 164), (70, 176), (46, 174)]), meal, line=shade(meal, -.35), width=2)
        p.path(smooth([(44, 210), (58, 200), (74, 208), (62, 216)]), meal, line=shade(meal, -.35), width=2)
        for i in range(26):
            x, y = 194 + R.uniform(-18, 18), 106 + R.uniform(-6, 7)
            p.oval(x, y - (6 - abs(x - 196) * .35) * .6, 3.6, 2.6, "#e8b830", rot=R.uniform(0, 180), width=1.2)
        # the mano across the slab, from the back edge to the front edge
        m = capsule_d((120, 112), (154, 160), 24, 24)
        p.path(m, "#77726b")
        with p.clip(m):
            p.path(capsule_d((112, 114), (144, 160), 5, 5), shade("#77726b", .3), line=False)
            for i in range(10):
                p.circle(R.uniform(110, 166), R.uniform(100, 172), 1.3, shade("#77726b", -.35), line=False)
