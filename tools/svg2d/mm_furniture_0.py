"""mm_furniture_0.py -- furniture (objects/furniture/...): seats, tables, case pieces, chests, beds, and the fixtures of a
room (mirror, screen, clock, radiator, stoves, bathroom). Most stand in a gentle oblique 3/4 view (furniturelib: front
true, top and right side receding); a few are best known side-on (rocking chair, klismos, deckchair, wheelchair,
chaise longue) or straight from the front (wardrobe, throne, mirror). Period pieces carry their era's shapes: sabre
legs, X-frames, cabriole legs, animal feet, carved crests."""
import math
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from furniturelib import (OAK, WALNUT, MAHOGANY, PINE, EBONY, CHERRY, BEECH, GILT, BRASS, IRON, STEEL, CHROME, PORCELAIN,
                          LINEN, WHITE, VELVET, GREEN, BLUE, MUSTARD, ROSE, GREY, GLASS, BLACK, TILE, ribbon_d, profile_d,
                          leg_d, leg, rail, seat, cushion, knob, pull, keyhole, grain, folds, tufts, books, pillow, table,
                          chair, feet, cabinet)
from kitchenlib import capsule_d
from vehiclelib import bike_wheel

K = "objects/furniture/"


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(K + id_, title, **meta)


def rod(p, a, b, w, fill, width=2.5):
    return p.tube("M%s,%s L%s,%s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])), fill, w, width=width)


# ---- seats ---------------------------------------------------------------------------------------------------------------
@A("chair", "Chair", "items/furniture/plain-chair", "chair")
def chair_(p):
    p.shadow(132, 150)
    chair(p, 74, 138, 88, 34, 22, PINE, leg_kind="square", lw=10, seat_t=9, back="slat", n=2, bh=92)


@A("dining-chair", "Dining chair", "items/modern/furniture/dining-chair", "chair")
def dining_chair(p):
    p.shadow(132, 150)
    chair(p, 74, 140, 88, 34, 22, WALNUT, leg_kind="tapered", lw=10, seat_t=10, seat_fill="#c9b48a", pad=True,
          back="bars", n=4, bh=96, tilt=6)


@A("armchair", "Armchair", "items/modern/furniture/armchair", "armchair")
def armchair(p):
    c = "#5f8a8b"
    p.shadow(130, 200)
    x, w, dx, dy = 36, 170, 26, 18
    # short legs
    for xx, yy, cc in ((x + 14, GROUND, WALNUT), (x + 156, GROUND, WALNUT)):
        p.poly([(xx - 5, yy - 18), (xx + 5, yy - 18), (xx + 3, yy), (xx - 3, yy)], cc)
    # back
    bd = p.path(smooth([(x + 18 + dx, 140, 0), (x + 16 + dx, 60), (x + 26 + dx, 42), (x + w / 2 + dx, 36), (x + w - 26 + dx, 42),
                        (x + w - 16 + dx, 60), (x + w - 18 + dx, 140, 0)], t=.9), c)
    with p.clip(bd):
        p.rect(x + w - 30 + dx, 20, 40, 140, shade(c, -.15), line=False)
    folds(p, [[(x + 60 + dx, 50), (x + 64 + dx, 70)], [(x + w - 60 + dx, 50), (x + w - 64 + dx, 70)]], shade(c, -.3))
    # seat cushion
    cushion(p, x + 34, 150, w - 68, 22, dx, dy, shade(c, .06), r=8)
    # front skirt
    p.rect(x + 30, 172, w - 60, 42, shade(c, -.08), r=4)
    # arms (rolled): left then right
    for ax in (x, x + w - 34):
        p.path(rect_d(ax + dx * .2, 112 - dy * .6, 34, 100, 14), shade(c, -.18))
        d = p.rect(ax, 112, 34, 102, c, r=(16, 16, 4, 4))
        p.oval(ax + 17, 122, 15, 11, shade(c, .12))
        p.circle(ax + 17, 122, 4, shade(c, -.2), line=False)
        folds(p, [[(ax + 8, 140), (ax + 9, 190)]], shade(c, -.25))


@A("rocking-chair", "Rocking chair", word="rocking chair", note="side view, facing right")
def rocking_chair(p):
    wood = "#a86a3a"
    p.shadow(132, 200)
    ox, oy = 30, -14
    far = shade(wood, -.25)
    def rocker(o, c):
        p.path(ribbon_d([(26 + o[0], 196 + o[1]), (76 + o[0], 222 + o[1]), (136 + o[0], 228 + o[1]), (192 + o[0], 218 + o[1]), (222 + o[0], 200 + o[1])], 9), c)
    post = [(82, 222), (84, 150), (74, 84), (62, 30)]
    # the far side: rocker, front leg, back post
    rocker((ox, oy), far)
    rod(p, (176 + ox, 216 + oy), (172 + ox, 142 + oy), 8, far)
    p.path(ribbon_d([(x + ox, y + oy) for x, y in post], 9), far)
    # the spindle back between the two posts, a shaped top rail
    for i in range(6):
        k = (i + 1) / 7
        rod(p, (84 + ox * k, 146 + oy * k), (66 + ox * k, 40 + oy * k), 3.8, shade(wood, -.1), width=2)
    p.path(ribbon_d([(56, 34), (62 + ox * .5, 24 + oy * .5), (66 + ox, 32 + oy)], 13), shade(wood, .05))
    # seat
    p.poly([(80, 140), (180, 135), (180 + ox, 135 + oy), (80 + ox, 140 + oy)], shade(wood, .15))
    p.poly([(80, 140), (180, 135), (180, 145), (80, 150)], wood)
    # the near side
    rocker((0, 0), wood)
    p.path(ribbon_d(post, [10, 9, 9, 9]), wood)
    rod(p, (176, 216), (174, 142), 9, wood)
    rail(p, 92, 170, 184, 5, shade(wood, -.05))
    p.path(ribbon_d([(76, 96), (130, 100), (198, 98)], 9), wood)
    rod(p, (182, 100), (180, 138), 7, wood, width=2)
    for i in range(3):
        rod(p, (110 + i * 22, 102), (110 + i * 22, 136), 3.5, shade(wood, -.05), width=2)


@A("windsor-chair", "Windsor chair", "items/furniture/windsor-chair", "chair")
def windsor_chair(p):
    wood = "#6f4428"
    p.shadow(130, 160)
    x, w, dx, dy, sy = 70, 100, 26, 30, 142
    bk = shade(wood, -.22)
    # back legs (splayed)
    leg(p, "splayed", x + 22 + dx, sy - dy + 12, GROUND - dy, 9, bk, flip=-1)
    leg(p, "splayed", x + w - 22 + dx, sy - dy + 12, GROUND - dy, 9, bk, flip=1)
    # bow back: a hoop rising from the back of the seat, with spindles
    cx, by = x + w / 2 + dx * .6, sy - dy * .55
    p.tube(arc_d(cx, by, 52, 108, 180, 360), wood, 9, width=2.5)
    for i in range(7):
        k = (i + 1) / 8
        xa = cx - 46 + 92 * k
        ang = math.radians(180 + 180 * k)
        rod(p, (xa, by), (cx + 52 * math.cos(ang) * .96, by + 108 * math.sin(ang) * .96), 4, shade(wood, .05), width=2)
    # saddle seat: a rounded slab
    top = smooth([(x, sy + 2), (x + 4, sy - 12), (x + dx * .7, sy - dy - 2), (x + w / 2 + dx, sy - dy - 6), (x + w + dx - 6, sy - dy),
                  (x + w + 4, sy - 8), (x + w, sy + 2), (x + w / 2, sy + 6)])
    p.path(smooth([(x, sy + 2), (x + w / 2, sy + 6), (x + w, sy + 2), (x + w + 6, sy + 6), (x + w, sy + 14), (x + w / 2, sy + 17),
                   (x, sy + 13), (x - 3, sy + 7)]), shade(wood, -.15))
    d = p.path(top, shade(wood, .1))
    p.oval(x + w / 2 + 6, sy - 12, 26, 7, shade(wood, .22), line=False)
    # front legs splayed + H stretcher
    leg(p, "splayed", x + 16, sy + 12, GROUND, 10, wood, flip=-1)
    leg(p, "splayed", x + w - 16, sy + 12, GROUND, 10, wood, flip=1)
    for xx, yy in ((x + 16, sy + 12), (x + w - 16, sy + 12)):
        pass
    rail(p, x + 6, x + w - 6, 198, 5, shade(wood, -.05))


@A("office-chair", "Office chair", "items/modern/furniture/office-chair", "chair")
def office_chair(p):
    fab, plas = "#3b4a5c", "#2e3136"
    p.shadow(128, 200)
    cx = 128
    # five-star base with castors (two behind first)
    arms = [(-80, 214), (-40, 222), (40, 222), (80, 214), (0, 206)]
    for ax, ay in sorted(arms, key=lambda a: a[1]):
        p.path(ribbon_d([(cx, 196), (cx + ax * .9, ay - 6)], 9), plas)
        p.oval(cx + ax, ay + 2, 8, 7, "#55595f")
    p.oval(cx, 196, 14, 7, plas)
    # gas column
    p.rect(cx - 6, 134, 12, 62, CHROME, width=2.5)
    p.sheen(rect_d(cx - 6, 134, 12, 62), cx - 4, cx - 1, opacity=.7)
    p.rect(cx - 10, 126, 20, 16, plas, r=3)
    # back support + backrest
    p.path(ribbon_d([(cx + 6, 134), (cx + 18, 116), (cx + 16, 90)], 10), plas)
    bd = p.path(smooth([(cx - 52, 92), (cx - 56, 50), (cx - 46, 22), (cx, 16), (cx + 46, 22), (cx + 56, 50), (cx + 52, 92), (cx, 100)], t=.9), fab)
    with p.clip(bd):
        p.rect(cx + 30, 10, 40, 100, shade(fab, -.2), line=False)
    folds(p, [[(cx - 40, 56), (cx, 62), (cx + 40, 56)]], shade(fab, .25))
    # seat
    cushion(p, cx - 60, 112, 112, 18, 16, 12, fab, r=9)
    # armrests
    for ax in (cx - 66, cx + 52):
        p.path(ribbon_d([(ax + 6, 130), (ax + 6, 102)], 7), plas)
        p.rect(ax - 4, 92, 26, 10, plas, r=5)


@A("deckchair", "Deckchair", note="seen from the side, a little from the front")
def deckchair(p):
    wood = "#d2a36a"
    p.shadow(128, 200)
    ox, oy = 26, -14                                        # the far frame's offset
    def frame(o, c):
        x, y = o
        rod(p, (198 + x, 228 + y), (70 + x, 40 + y), 9, c)       # canvas frame: front foot up to the head rail
        rod(p, (78 + x, 228 + y), (192 + x, 126 + y), 9, c)      # leg frame up to the seat-front rail
        rod(p, (96 + x, 212 + y), (118 + x, 110 + y), 7, c)      # rest bar into a notch
        p.circle(154 + x, 162 + y, 3.5, shade(c, -.3), line=False)
    frame((ox, oy), shade(wood, -.25))
    near = [(72, 42), (98, 96), (126, 146), (150, 166), (176, 156), (194, 128)]
    far = [(x + ox, y + oy) for x, y in near]
    d = p.path(smooth(near + far[::-1], t=.6), WHITE)
    with p.clip(d):
        for i in range(6):
            k0, k1 = i / 6, (i + .5) / 6
            A = [(x0 + (x1 - x0) * k0, y0 + (y1 - y0) * k0) for (x0, y0), (x1, y1) in zip(near, far)]
            B = [(x0 + (x1 - x0) * k1, y0 + (y1 - y0) * k1) for (x0, y0), (x1, y1) in zip(near, far)]
            p.path(smooth(A + B[::-1], t=.6), "#d8433a", line=False)
        p.path(smooth([(150, 166), (176, 156), (194, 128), (194 + ox, 128 + oy), (176 + ox, 156 + oy), (150 + ox, 166 + oy)], t=.6),
               "#000", line=False, opacity=.12)
    p.path(smooth(near + far[::-1], t=.6), "none", line=outline("#d8433a"))
    for (x, y) in (near[0], near[-1]):
        rod(p, (x, y), (x + ox, y + oy), 8, wood)
    frame((0, 0), wood)


@A("stool", "Stool", "items/furniture/stool", "stool")
def stool(p):
    wood = "#b37a45"
    p.shadow(128, 150)
    cx, sy = 128, 110
    leg(p, "splayed", cx + 4, sy + 14, GROUND - 16, 12, shade(wood, -.25), flip=0)  # back leg (behind)
    for fl, xx in ((-1, cx - 38), (1, cx + 38)):
        pass
    # seat: a thick round slab
    p.path(smooth([(cx - 64, sy, 0), (cx + 64, sy, 0), (cx + 64, sy + 14, 0), (cx, sy + 30), (cx - 64, sy + 14, 0)], t=.8),
           shade(wood, -.18))
    td = p.oval(cx, sy, 64, 20, shade(wood, .12))
    for r in (44, 26, 10):
        p.path(arc_d(cx, sy, r, r * .31, 200, 340), "none", line=shade(wood, -.12), width=1.4)
    leg(p, "splayed", cx - 38, sy + 18, GROUND, 13, wood, flip=-1)
    leg(p, "splayed", cx + 38, sy + 18, GROUND, 13, wood, flip=1)


@A("footstool", "Footstool", word="footstool")
def footstool(p):
    c, wood = "#9c3b3b", WALNUT
    p.shadow(130, 200)
    x, w, dx, dy = 40, 160, 30, 20
    for xx in (x + w - 12 + dx,):
        leg(p, "turned", xx, 178 - dy, GROUND - dy, 12, shade(wood, -.25))
    p.box(x, 170, w, 16, dx, dy, wood)
    fd, td = cushion(p, x - 4, 140, w + 8, 32, dx, dy, c, r=10)
    tufts(p, x + 30, 130 - dy * .4, x + w - 10, 136 - dy * .4, 4, 1, shade(c, -.35), diamonds=False)
    folds(p, [[(x + 10, 152), (x + 22, 160)], [(x + w - 10, 152), (x + w - 22, 160)]], shade(c, -.3))
    for xx in (x + 12, x + w - 12):
        leg(p, "turned", xx, 184, GROUND, 13, wood)


@A("pouffe", "Pouffe", word="pouffe")
def pouffe(p):
    c = "#b0703e"
    p.shadow(128, 190)
    cx, ty, by, rx, ry = 128, 110, 214, 86, 26
    body = smooth([(cx - rx, ty, 0), (cx - rx - 6, (ty + by) / 2), (cx - rx, by, 0), (cx - rx * .6, by + ry * .8), (cx, by + ry), (cx + rx * .6, by + ry * .8), (cx + rx, by, 0),
                   (cx + rx + 6, (ty + by) / 2), (cx + rx, ty, 0)], t=.9)
    d = p.path(body, c)
    with p.clip(d):
        p.path(smooth([(cx + 30, 60), (cx + 110, 60), (cx + 110, 250), (cx + 46, 250), (cx + 56, 160)]), shade(c, -.18), line=False)
        for k in (-.66, -.22, .22, .66):
            xx = cx + rx * k
            p.stroke(smooth([(xx, ty + ry * .9), (xx * 1 + k * 6, (ty + by) / 2 + 10), (xx, by + ry * .9)], closed=False),
                     shade(c, -.35), 1.6)
        p.path(arc_d(cx, (ty + by) / 2 + 6, rx + 6, ry, 0, 180), "none", line=shade(c, -.35), width=1.6)
    p.oval(cx, ty, rx, ry, shade(c, .14))
    p.oval(cx, ty, rx * .62, ry * .62, "none", line=shade(c, -.15), width=1.5)
    for i in range(8):
        a = math.radians(i * 45 + 22)
        p.stroke("M%s,%s L%s,%s" % (f(cx + rx * .62 * math.cos(a)), f(ty + ry * .62 * math.sin(a)), f(cx + rx * .95 * math.cos(a)),
                                    f(ty + ry * .95 * math.sin(a))), shade(c, -.15), 1.4)
    p.circle(cx, ty, 5, shade(c, -.2))


@A("bench", "Bench", "items/furniture/bench", "bench")
def bench(p):
    wood = "#b98652"
    p.shadow(128, 232)
    x, w, dx, dy, sy = 14, 210, 16, 9, 156
    bk = shade(wood, -.25)
    for i, xx in enumerate((x + 22 + dx, x + w - 22 + dx)):          # far legs
        leg(p, "splayed", xx, sy + 8 - dy, GROUND - dy, 10, bk, flip=-1 if i == 0 else 1)
    rail(p, x + 28 + dx * .5, x + w - 28 + dx * .5, 192 - dy * .5, 7, shade(wood, -.12))
    fd, td, sd = p.box(x, sy, w, 12, dx, dy, wood)
    grain(p, fd, x, sy, x + w, sy + 12, shade(wood, -.25), n=1)
    grain(p, td, x, sy - dy, x + w + dx, sy, shade(wood, -.2), n=2, seed=2)
    for i, xx in enumerate((x + 22, x + w - 22)):
        leg(p, "splayed", xx, sy + 12, GROUND, 11, wood, flip=-1 if i == 0 else 1)


@A("settle", "Settle", "items/furniture/settle", note="high-backed wooden bench with arms and a chest seat")
def settle(p):
    wood = "#7d4e2c"
    p.shadow(128, 230)
    x, w, dx, dy, sy = 24, 178, 30, 22, 140
    # high panelled back (on the back edge)
    bx, by = x + dx, sy - dy
    fd = p.rect(bx, 26, w, by - 26 + 2, shade(wood, -.06))
    p.rect(bx - 4, 18, w + 8, 12, wood, r=2)
    for i in range(3):
        pw = (w - 24) / 3
        pd = p.rect(bx + 8 + i * (pw + 4), 38, pw - 4, by - 50, shade(wood, -.16), r=2, width=2)
        grain(p, pd, bx + 8 + i * (pw + 4), 38, bx + 4 + (i + 1) * (pw + 4) - 4, by - 12, shade(wood, -.35), n=2, vertical=True, seed=i)
    # side box (the right end, seen) + chest seat
    p.box(x, sy, w, GROUND - sy, dx, dy, wood)
    for i in range(2):
        pw = (w - 24) / 2
        pd = p.rect(x + 8 + i * (pw + 8), sy + 18, pw, GROUND - sy - 26, shade(wood, -.1), r=2, width=2)
    p.rect(x - 2, sy - 2, w + 4, 12, shade(wood, .1))
    # arms: solid shaped ends
    for ax in (x - 4, x + w - 8):
        p.path(smooth([(ax, sy + 2, 0), (ax, sy - 50), (ax + 8, sy - 62), (ax + dx + 12, sy - 64 - dy), (ax + dx + 12, sy - dy, 0)], t=.7), wood)
        p.path(smooth([(ax - 2, sy - 52), (ax + 6, sy - 64), (ax + 18, sy - 60), (ax + 10, sy - 48)]), shade(wood, .12))


@A("sofa", "Sofa", "items/modern/furniture/sofa", "sofa")
def sofa(p):
    c = "#c06a3f"
    p.shadow(128, 240)
    x, w, dx, dy = 12, 214, 18, 12
    for xx, yy, cc in ((x + w - 14 + dx, GROUND - dy, shade(EBONY, -.1)), (x + 16, GROUND, EBONY), (x + w - 16, GROUND, EBONY)):
        p.poly([(xx - 4, yy - 16), (xx + 4, yy - 16), (xx + 2, yy), (xx - 2, yy)], cc)
    # back frame
    bd = p.rect(x + 14 + dx, 92 - dy, w - 28, 70, shade(c, -.12), r=10)
    # back cushions
    cw = (w - 56) / 3
    for i in range(3):
        p.rect(x + 28 + i * cw + dx * .6, 96 - dy * .6, cw - 2, 52, c, r=12)
        folds(p, [[(x + 40 + i * cw + dx * .6, 112), (x + 22 + (i + 1) * cw + dx * .6, 110)]], shade(c, -.25))
    # base
    p.rect(x + 14, 180, w - 28, 36, shade(c, -.1), r=4)
    # seat cushions
    cushion(p, x + 28, 158, w - 56, 24, dx * .5, dy, shade(c, .05), r=7)
    p.stroke(" ".join("M%s,%s L%s,%s L%s,%s" % (f(x + 28 + i * cw + dx * .5), f(158 - dy), f(x + 28 + i * cw), f(159), f(x + 28 + i * cw), f(180))
                      for i in (1, 2)), shade(c, -.25), 1.6)
    # arms
    for ax in (x, x + w - 30):
        p.rect(ax + dx * .5, 118 - dy * .5, 30, 96, shade(c, -.25), r=10)
        p.rect(ax, 120, 30, 96, c, r=(12, 12, 4, 4))
        p.oval(ax + 15, 128, 13, 7, shade(c, .15))


@A("chaise-longue", "Chaise longue", word="couch", note="side view")
def chaise_longue(p):
    c, wood = "#6c4f8c", "#8a5530"
    p.shadow(128, 220)
    # cabriole legs (far ones first)
    for xx in (62, 200):
        leg(p, "cabriole", xx + 10, 172, GROUND - 8, 10, shade(wood, -.25), flip=1 if xx > 128 else -1)
    # seat body: long, with a raised scrolled end at the left
    body = smooth([(30, 176, 0), (26, 120), (22, 82), (34, 62), (50, 68), (52, 92), (70, 132), (100, 144), (226, 142),
                   (234, 150), (232, 176, 0)], t=.9)
    d = p.path(body, c)
    with p.clip(d):
        p.rect(0, 160, 256, 30, shade(c, -.18), line=False)
        tufts(p, 80, 152, 220, 152, 6, 1, shade(c, -.35), diamonds=False)
    folds(p, [[(40, 80), (48, 120), (66, 140)]], shade(c, -.3))
    p.path(ribbon_d([(24, 66), (38, 58), (52, 66), (48, 80)], 6), wood)
    p.rect(26, 172, 210, 10, wood, r=3)
    for xx in (40, 220):
        leg(p, "cabriole", xx, 180, GROUND, 11, wood, flip=-1 if xx < 128 else 1)
    p.path(capsule_d((54, 118), (74, 138), 18, 18), shade(c, .12))   # a bolster against the raised end
    p.circle(56, 120, 4, GILT, width=1.5)


@A("throne", "Throne", "items/furniture/throne", "throne", note="straight front")
def throne(p):
    red = VELVET
    p.shadow(128, 230)
    # dais: two steps
    p.box(26, 212, 204, 18, 0, 0, "#8d7a6a")
    p.box(44, 198, 168, 15, 0, 0, "#a6927f")
    p.rect(64, 206, 128, 10, red, width=2)
    cx = 128
    # tall back with a pointed crest
    back = [(cx - 52, 160, 0), (cx - 52, 52, 0), (cx - 34, 30), (cx - 14, 22), (cx, 6, 0), (cx + 14, 22), (cx + 34, 30), (cx + 52, 52, 0), (cx + 52, 160, 0)]
    d = p.path(smooth(back, t=.8), GILT)
    p.path(smooth([(cx - 38, 156, 0), (cx - 38, 60, 0), (cx - 22, 42), (cx, 34, 0), (cx + 22, 42), (cx + 38, 60, 0), (cx + 38, 156, 0)], t=.8), red)
    tufts(p, cx - 24, 64, cx + 24, 140, 2, 4, shade(red, -.35))
    p.circle(cx, 18, 5, "#d33a3a", width=2)
    for xx in (cx - 52, cx + 52):
        p.circle(xx, 44, 8, GILT)
        p.circle(xx, 44, 4, "#3a7bd5", width=1.5)
    # posts and arms
    for s in (-1, 1):
        ax = cx + s * 62
        p.rect(ax - 9, 100, 18, 100, shade(GILT, -.1))
        p.rect(ax - 12 - (0 if s < 0 else 0), 98, 24, 10, GILT, r=4)
        p.circle(ax, 92, 9, GILT)
        p.circle(ax - 2, 89, 3, shade(GILT, .5), line=False)
    # seat cushion + apron
    p.rect(cx - 54, 140, 108, 22, red, r=8)
    p.rect(cx - 56, 160, 112, 38, GILT)
    p.path(smooth([(cx - 40, 166), (cx, 190), (cx + 40, 166)], closed=False), "none", line=shade(GILT, -.35), width=2)
    p.circle(cx, 178, 6, "#2f8f5a", width=2)
    p.sheen(rect_d(cx - 56, 160, 112, 38), cx - 50, cx - 38, opacity=.4)


@A("klismos", "Klismos", "items/furniture/klismos", "chair", note="side view, facing right; ancient Greek")
def klismos(p):
    wood = "#a6633a"
    p.shadow(132, 196)
    fl = lambda x0, s: [(x0, 146), (x0 + s * 8, 176), (x0 + s * 26, 206), (x0 + s * 56, 228)]
    # far pair of sabre legs first
    p.path(ribbon_d([(x + 12, y - 6) for x, y in fl(100, -1)], [12, 11, 9, 7]), shade(wood, -.25))
    p.path(ribbon_d([(x + 12, y - 6) for x, y in fl(178, 1)], [12, 11, 9, 7]), shade(wood, -.25))
    # seat rail with a plump cushion
    p.rect(94, 134, 94, 13, wood, r=3)
    p.path(smooth([(96, 136, 0), (94, 126), (110, 120), (176, 120), (190, 126), (188, 136, 0)], t=.8), "#d9c08e")
    p.stroke(smooth([(104, 128), (180, 127)], closed=False), shade("#d9c08e", -.2), 1.5)
    # near legs; the back leg sweeps up into the back post
    p.path(ribbon_d(fl(100, -1), [12, 11, 9, 7]), wood)
    p.path(ribbon_d(fl(180, 1), [12, 11, 9, 7]), wood)
    p.path(ribbon_d([(100, 146), (102, 104), (94, 78), (84, 62)], [11, 10, 10, 9]), wood)
    # the broad curved back board, seen edge-on
    d = p.path(ribbon_d([(56, 48), (76, 50), (96, 60), (110, 76)], [12, 20, 20, 12]), wood)
    p.path(ribbon_d([(62, 46), (80, 49), (98, 58)], 4), shade(wood, .25), line=False)


@A("curule-seat", "Curule seat", "items/furniture/curule-seat", note="Roman folding X-legged stool, front view")
def curule_seat(p):
    ivory, bronze = "#efe3c6", "#b98a3c"
    p.shadow(128, 210)
    # far pair (shaded), near pair; each pair two S-curved legs crossing
    def xpair(o, c):
        p.path(ribbon_d([(60 + o, 112), (88 + o, 150), (150 + o, 200), (200 + o, 226)], [12, 13, 11, 10]), c)
        p.path(ribbon_d([(196 + o, 112), (168 + o, 150), (106 + o, 200), (56 + o, 226)], [12, 13, 11, 10]), c)
        p.circle(128 + o, 172, 7, bronze)
        for xx in (56 + o, 200 + o):
            p.oval(xx, 228, 12, 4, bronze, width=2)
    xpair(10, shade(ivory, -.25))
    # seat: a leather sling with a cushion on top
    p.path(smooth([(54, 108, 0), (212, 108, 0), (210, 124), (132, 132), (56, 124)]), "#7a2d2d")
    p.rect(58, 92, 152, 18, VELVET, r=8)
    p.path(arc_d(134, 101, 74, 4, 200, 340), "none", line=shade(VELVET, .3), width=1.5)
    for xx in (60, 206):
        p.oval(xx, 110, 9, 7, bronze)
    xpair(0, ivory)


@A("fauteuil", "Fauteuil", "items/furniture/fauteuil", "armchair", note="French rococo armchair")
def fauteuil(p):
    frame, fab = "#e9dfc8", "#9fb8d2"
    p.shadow(130, 180)
    x, w, dx, dy, sy = 62, 116, 26, 18, 142
    bk = shade(frame, -.22)
    for i, xx in enumerate((x + 10 + dx, x + w - 10 + dx)):
        leg(p, "cabriole", xx, sy + 10 - dy, GROUND - dy, 10, bk, flip=-1 if i == 0 else 1)
    # medallion back: an upholstered cartouche in a carved frame
    cx, top = x + w / 2 + dx, 30
    fb = smooth([(cx - 52, sy - dy + 4, 0), (cx - 60, 80), (cx - 46, 44), (cx - 18, 34), (cx, top), (cx + 18, 34), (cx + 46, 44),
                 (cx + 60, 80), (cx + 52, sy - dy + 4, 0)], t=.9)
    p.path(fb, frame)
    inner = smooth([(cx - 42, sy - dy, 0), (cx - 48, 82), (cx - 38, 52), (cx, top + 12), (cx + 38, 52), (cx + 48, 82), (cx + 42, sy - dy, 0)], t=.9)
    d = p.path(inner, fab)
    with p.clip(d):
        for i in range(-3, 4):
            for j in range(4):
                xx, yy = cx + i * 22 + (11 if j % 2 else 0), 60 + j * 22
                p.path(regular_d(xx, yy, 4, 4), shade(fab, .35), line=False)
    p.path(ribbon_d([(cx - 12, top + 2), (cx, top - 6), (cx + 12, top + 2)], 6), GILT, width=2)
    cushion(p, x - 2, sy - 2, w + 4, 14, dx, dy, fab, r=6)
    p.path(smooth([(x, sy + 12, 0), (x + w, sy + 12, 0), (x + w - 2, sy + 22), (x + w / 2 + 12, sy + 20), (x + w / 2, sy + 28),
                   (x + w / 2 - 12, sy + 20), (x + 2, sy + 22)], t=.8), frame)
    for i, xx in enumerate((x + 8, x + w - 8)):
        leg(p, "cabriole", xx, sy + 14, GROUND, 11, frame, flip=-1 if i == 0 else 1)
    # curved open arms with pads
    for xx in (x + 4, x + w - 4):
        p.path(ribbon_d([(xx + dx * .8, 96), (xx + 2, 100), (xx - 4, 112), (xx + 4, sy + 2)], [8, 9, 9, 8]), frame)
        p.rect(xx - 4 + dx * .2, 98, 22, 8, fab, r=4, width=2)


@A("high-chair", "High chair", "items/modern/household/high-chair", "chair")
def high_chair(p):
    wood = "#e7c08a"
    p.shadow(128, 180)
    x, w, dx, dy, sy = 88, 66, 22, 14, 104
    bk = shade(wood, -.22)
    for i, xx in enumerate((x + 6 + dx, x + w - 6 + dx)):
        leg(p, "splayed", xx, sy + 8 - dy, GROUND - dy, 9, bk, flip=-1 if i == 0 else 1)
    # back
    for xx in (x + 6 + dx, x + w - 6 + dx):
        rod(p, (xx, sy - dy), (xx, 22), 9, shade(wood, -.08))
    p.rect(x + dx, 18, w, 16, wood, r=5)
    p.rect(x + dx + 6, 48, w - 12, 8, wood, r=3)
    seat(p, x, sy, w, 8, dx, dy, wood)
    for i, xx in enumerate((x + 6, x + w - 6)):
        leg(p, "splayed", xx, sy + 8, GROUND, 10, wood, flip=-1 if i == 0 else 1)
    p.rect(x - 22, 172, w + 44, 7, shade(wood, -.05))           # foot rest
    rail(p, x - 14, x + w + 14, 200, 5, shade(wood, -.08))
    # arms + tray in front
    for xx in (x + 2, x + w - 2):
        rod(p, (xx, sy), (xx, 88), 7, wood)
    p.box(x - 30, 88, w + 60, 8, dx, dy, "#f2efe8", top="#ffffff", side="#cfcac0")
    p.path(smooth([(x - 22, 86, 0), (x + w + 22 + dx * .7, 86 - dy * .7, 0)], closed=False), "none", line="#b8b2a6", width=2)
    p.oval(x + 70, 82, 10, 3, "#e06d4a", width=2)   # a cup on the tray


@A("wheelchair", "Wheelchair", "items/modern/furniture/wheelchair", "wheelchair", note="side view, facing right")
def wheelchair(p):
    frame, fab = "#5a8fc9", "#2f3a48"
    p.shadow(128, 200)
    bike_wheel(p, 104, 160, 68, tw=7, spokes=12)                # the far big wheel
    # frame: back post with push handle, seat rail, front post to the castor, leg rest to the footplate
    rod(p, (78, 22), (90, 96), 7, frame)
    rod(p, (66, 20), (82, 22), 8, "#2b2b30")
    rod(p, (90, 96), (116, 164), 6, frame)
    rod(p, (88, 96), (184, 96), 7, frame)
    rod(p, (178, 96), (188, 212), 6, frame)
    rod(p, (184, 98), (206, 196), 6, frame)
    p.rect(194, 196, 28, 6, "#2b2b30", r=2)
    # sling back and seat (above the wheel's rim), armrest
    p.poly([(82, 28), (94, 26), (98, 92), (88, 94)], fab)
    p.poly([(88, 84), (184, 84), (184, 98), (90, 98)], fab)
    rod(p, (164, 62), (166, 84), 5, frame)
    p.rect(96, 56, 72, 9, "#2b2b30", r=4)
    rod(p, (188, 206), (192, 216), 5, frame)
    p.circle(194, 220, 11, "#2f2e33", width=2.5)
    p.circle(194, 220, 4, CHROME, width=1.5)
    bike_wheel(p, 116, 164, 66, tw=7, spokes=16)                # the near big wheel with its hand rim
    p.circle(116, 164, 56, "none", line=CHROME, width=3)


# ---- tables and desks --------------------------------------------------------------------------------------------------
@A("table", "Table", "items/furniture/plain-table", "table")
def table_(p):
    p.shadow(132, 220)
    table(p, 40, 110, 164, 30, 22, OAK, top_t=11, leg_kind="square", lw=12, apron=14)


@A("dining-table", "Dining table", "items/modern/furniture/dining-table", "dining table")
def dining_table(p):
    wood = "#8a5432"
    p.shadow(128, 240)
    fd, td, sd = table(p, 22, 128, 196, 20, 16, wood, top_t=10, leg_kind="turned", lw=14, apron=14)
    # a runner and a fruit bowl on it
    p.poly([(96, 128), (136, 128), (156, 112), (116, 112)], "#e9e2d0", width=2)
    p.path(smooth([(104, 112, 0), (148, 112, 0), (142, 124), (110, 124)]), "#c9d8e2")
    for xx, yy, c in ((114, 108, "#d94b3b"), (126, 104, "#f0b43a"), (138, 108, "#7bb04a"), (124, 112, "#d94b3b")):
        p.circle(xx, yy, 7, c, width=2)
    for xx in (60, 186):
        p.rect(xx - 3, 92, 6, 24, "#f3ead2", r=2, width=2)
        p.oval(xx, 118, 8, 3, BRASS, width=2)
        p.path(smooth([(xx, 80), (xx + 3, 88), (xx, 92), (xx - 3, 88)]), "#f6b73c", width=1.5)


@A("coffee-table", "Coffee table", "items/modern/furniture/coffee-table", "table")
def coffee_table(p):
    wood = "#c08a5a"
    p.shadow(128, 236)
    x, w, dx, dy, y = 28, 180, 34, 26, 168
    bk = shade(wood, -.25)
    for i, xx in enumerate((x + 14 + dx, x + w - 14 + dx)):
        leg(p, "splayed", xx, y + 12 - dy, GROUND - dy, 9, bk, flip=-1 if i == 0 else 1)
    p.box(x + 14, 200, w - 28, 6, dx, dy, shade(wood, -.08))            # lower shelf
    p.rect(x + 40, 192, 34, 8, "#3f6aa3", width=2); p.rect(x + 44, 185, 30, 7, "#d9a233", width=2)
    fd, td, sd = p.box(x, y, w, 12, dx, dy, wood)
    grain(p, td, x, y - dy, x + w + dx, y, shade(wood, -.2), n=3)
    for i, xx in enumerate((x + 14, x + w - 14)):
        leg(p, "splayed", xx, y + 12, GROUND, 10, wood, flip=-1 if i == 0 else 1)
    # a mug and a magazine on top
    p.poly([(x + 104, y - 4), (x + 150, y - 4), (x + 166, y - 18), (x + 122, y - 18)], "#e9e2d0", width=2)
    p.rect(x + 56, y - 26, 18, 20, "#d2553a", r=3, width=2)
    p.oval(x + 65, y - 26, 9, 3, shade("#d2553a", -.4), width=2)


@A("bedside-table", "Bedside table", word="bedside table")
def bedside_table(p):
    wood = "#b07a4a"
    p.shadow(128, 160)
    x, w, h, dx, dy = 70, 104, 108, 28, 20
    y = GROUND - 22 - h
    for i, xx in enumerate((x + w - 8 + dx,)):
        leg(p, "tapered", xx, GROUND - 24 - dy, GROUND - dy, 9, shade(wood, -.25))
    cabinet(p, x, y, w, h, dx, dy, wood, [("drawer", .3), ("open", .7)], seed=3)
    books(p, x + 10, x + 50, y + h - 8, 26, seed=4, lean=False)
    for xx in (x + 8, x + w - 8):
        leg(p, "tapered", xx, y + h, GROUND, 10, wood)
    # a small lamp on top
    lx = x + w / 2 + dx * .55
    p.oval(lx, y - dy * .55, 16, 5, "#d8d2c4")
    p.rect(lx - 3, y - 46, 6, 40, BRASS, width=2)
    p.path(poly([(lx - 18, y - 46), (lx + 18, y - 46), (lx + 12, y - 78), (lx - 12, y - 78)]), "#f2d98c")


@A("desk", "Desk", "items/modern/furniture/desk", "desk")
def desk(p):
    wood = "#9a6038"
    p.shadow(128, 240)
    x, w, dx, dy, y = 18, 200, 24, 18, 108
    bk = shade(wood, -.25)
    # left: two legs; right: a pedestal of drawers
    leg(p, "square", x + 8 + dx, y + 10 - dy, GROUND - dy, 10, bk)
    p.rect(x + 14, y + 10, 140, 18, shade(wood, -.35), line=False)
    cabinet(p, x + w - 76, y + 10, 72, GROUND - y - 10, dx, 0, wood, [("drawer", .3), ("drawer", .3), ("drawer", .4)], frame=6, seed=1)
    p.box(x + 14, y + 10, w - 92, 16, 0, 0, shade(wood, -.04))
    pull(p, x + 14 + (w - 92) / 2, y + 18, 14)
    leg(p, "square", x + 10, y + 10, GROUND, 12, wood)
    fd, td, sd = p.box(x - 4, y, w + 8, 10, dx, dy, wood)
    grain(p, td, x, y - dy, x + w + dx, y, shade(wood, -.2), n=2)
    # a lamp and a book
    p.rect(x + 30, y - 8, 34, 8, "#3f6aa3", width=2)
    p.oval(x + 150, y - 6, 14, 4, "#3a3d42")
    p.tube("M%s,%s L%s,%s L%s,%s" % (f(x + 150), f(y - 8), f(x + 138), f(y - 48), f(x + 164), f(y - 66)), "#3a3d42", 4, width=2)
    p.path(poly([(x + 154, y - 74), (x + 180, y - 58), (x + 168, y - 46), (x + 158, y - 52)]), "#2f8f6a")


@A("writing-bureau", "Writing bureau", "items/furniture/bureau", "desk", note="slant front let down to show the pigeonholes")
def writing_bureau(p):
    wood = MAHOGANY
    p.shadow(128, 200)
    x, w, dx, dy = 42, 150, 26, 18
    fh = 10
    base_y = 128
    feet(p, "bracket", x, w, GROUND - fh, dx, dy, fh, wood)
    cabinet(p, x, base_y, w, GROUND - fh - base_y, dx, dy, wood, [("drawer", .3, 2), ("drawer", .35), ("drawer", .35)], seed=5)
    # the upper slant-front part: sides sloping, the inside with pigeonholes
    top_y = 54
    p.poly([(x + w, base_y), (x + w + dx, base_y - dy), (x + w + dx, top_y - dy), (x + w, top_y)], shade(wood, -.22))
    p.poly([(x, top_y), (x + w, top_y), (x + w + dx, top_y - dy), (x + dx, top_y - dy)], shade(wood, .15))
    p.rect(x, top_y, w, base_y - top_y, shade(wood, -.5))
    for i in range(6):
        for j in range(2):
            cx0, cy0 = x + 8 + i * 23, top_y + 6 + j * 22
            p.rect(cx0, cy0, 20, 18, shade(wood, -.15), width=1.6)
    for i in range(3):
        p.rect(x + 8 + i * 46, top_y + 52, 42, 14, shade(wood, .05), width=1.8)
        knob(p, x + 29 + i * 46, top_y + 59, 2.5)
    # the open writing flap, leaning out on its lopers
    p.poly([(x - 4, base_y), (x + w + 4, base_y), (x + w + 4, base_y + 8), (x - 4, base_y + 8)], shade(wood, -.1))
    p.poly([(x - 6, base_y - 22), (x + w + 6, base_y - 22), (x + w + 6, base_y), (x - 6, base_y)], wood)
    p.poly([(x + 24, base_y - 20), (x + w - 24, base_y - 20), (x + w - 24, base_y - 2), (x + 24, base_y - 2)], "#2f6a4a", width=2)
    p.poly([(x + 60, base_y - 16), (x + 96, base_y - 16), (x + 98, base_y - 6), (x + 58, base_y - 6)], "#f6f0e0", width=1.5)
    p.tube("M%s,%s L%s,%s" % (f(x + 104), f(base_y - 6), f(x + 118), f(base_y - 24)), "#e8e1d0", 2.5, width=1.4)


@A("school-desk", "School desk", word="school desk", note="Victorian combined desk: bench and sloped desk on cast-iron ends, seen from the side")
def school_desk(p):
    wood, box, iron = "#c08a52", "#7a4a2a", "#34373c"
    p.shadow(128, 236)
    ox, oy = 34, -22
    def frame(o, c, w=7, full=True):
        x, y = o
        t = lambda pts: [(px + x, py + y) for px, py in pts]
        p.tube(poly(t([(18, 228), (214, 228)]), closed=False), c, w, width=2)                            # the foot rail
        p.tube(smooth(t([(30, 228), (40, 206), (60, 186), (64, 152)]), closed=False), c, w, width=2)       # bench standard
        p.tube(smooth(t([(36, 154), (30, 124), (28, 86)]), closed=False), c, w - 1, width=2)              # back post
        p.tube(smooth(t([(200, 228), (188, 204), (176, 180), (172, 160)]), closed=False), c, w, width=2)  # desk standard
        if full:
            p.tube(smooth(t([(62, 186), (88, 204), (118, 198), (146, 172), (172, 166)]), closed=False), c, w - 1, width=2)  # the S-scroll
    frame((ox, oy), shade(iron, .25), full=False)
    def plank(x0, y0, x1, y1, t, c):
        p.poly([(x0, y0), (x1, y1), (x1 + ox, y1 + oy), (x0 + ox, y0 + oy)], shade(c, .12))
        p.poly([(x0, y0), (x1, y1), (x1, y1 + t), (x0, y0 + t)], shade(c, -.1))
    # bench: slatted back at the rear, the seat
    for yy in (88, 110):
        p.poly([(24, yy), (24, yy + 12), (24 + ox, yy + 12 + oy), (24 + ox, yy + oy)], shade(wood, -.05))
        p.poly([(24, yy), (32, yy), (32, yy + 12), (24, yy + 12)], shade(wood, -.2))
    plank(26, 146, 100, 146, 9, wood)
    # desk: a closed book box under a sloped lid, a flat strip with the inkwell
    p.poly([(120, 126), (196, 112), (196, 160), (120, 160)], box)
    p.poly([(128, 132), (188, 121), (188, 152), (128, 152)], shade(box, -.1), width=2)
    plank(116, 124, 176, 113, 7, wood)
    plank(176, 113, 206, 113, 7, wood)
    ix, iy = 190 + ox * .5, 113 + oy * .5
    p.circle(ix, iy, 6, "#e9eef2", width=2)
    p.circle(ix, iy, 2.5, "#22305a", line=False)
    p.tube("M%s,%s L%s,%s" % (f(150 + ox * .25), f(115 + oy * .25), f(170 + ox * .25), f(111 + oy * .25)), "#c9302c", 2.5, width=1.2)
    frame((0, 0), iron, 8)


@A("workbench", "Workbench", "items/furniture/workbench", note="with a vice on the front")
def workbench(p):
    wood = "#c89a62"
    p.shadow(128, 240)
    x, w, dx, dy, y = 18, 206, 22, 18, 112
    bk = shade(wood, -.25)
    for xx in (x + 12 + dx, x + w - 12 + dx):
        leg(p, "square", xx, y + 20 - dy, GROUND - dy, 16, bk)
    p.box(x + 10, 192, w - 20, 8, dx, dy, shade(wood, -.12))        # low shelf
    for i in range(3):
        p.box(x + 30 + i * 8, 180 - i * 6, 120, 6, 4, 3, "#d9b07a")
    p.box(x + 6, y + 18, w - 12, 12, dx, 0, shade(wood, -.08))
    for xx in (x + 12, x + w - 12):
        leg(p, "square", xx, y + 18, GROUND, 16, wood)
    rail(p, x + 20, x + w - 20, 196, 8, wood)
    fd, td, sd = p.box(x - 4, y, w + 8, 18, dx, dy, wood)
    for k in (.25, .5, .75):
        p.stroke("M%s,%s L%s,%s" % (f(x - 4 + dx * k), f(y - dy * k), f(x + w + 4 + dx * k), f(y - dy * k)), shade(wood, -.25), 1.4)
    # vice: a jaw block, a screw and a T-bar handle on the left front
    p.rect(x + 6, y + 2, 40, 34, "#9b6c3c")
    p.rect(x + 22, y + 16, 8, 30, STEEL, width=2)
    p.tube("M%s,%s L%s,%s" % (f(x + 10), f(y + 46), f(x + 44), f(y + 46)), STEEL, 4, width=2)
    p.circle(x + 26, y + 30, 6, IRON)
    # tools on top: a mallet and a plane
    p.box(x + 130, y - 14, 46, 10, 10, 6, "#9b5a2e")
    p.rect(x + 145, y - 22, 14, 8, "#5a3820", r=3, width=2)
    p.tube("M%s,%s L%s,%s" % (f(x + 70), f(y - 6), f(x + 112), f(y - 12)), "#d6b483", 5, width=2)
    p.rect(x + 58, y - 18, 16, 20, "#a0683a", r=3, width=2)


@A("lectern", "Lectern", "items/furniture/lectern", note="slanted reading stand with an open book")
def lectern(p):
    wood = "#7f4f2c"
    p.shadow(128, 140)
    cx = 128
    # base: a cross of feet, then a turned column
    p.path(ribbon_d([(cx - 34, 214), (cx + 34, 214)], 10), shade(wood, -.25))
    p.path(ribbon_d([(cx - 56, 229), (cx + 56, 229)], 12), wood)
    p.oval(cx, 222, 22, 8, shade(wood, -.05))
    p.path(profile_d(cx, 96, 222, [(0, 10), (.08, 14), (.14, 8), (.4, 9), (.55, 13), (.7, 8), (.92, 9), (1, 16)]), wood)
    # the slanted desk with a ledge and an open book
    top = [(cx - 72, 96), (cx + 72, 96), (cx + 58, 44), (cx - 58, 44)]
    p.poly([(cx - 72, 96), (cx + 72, 96), (cx + 72, 104), (cx - 72, 104)], shade(wood, -.2))
    p.poly(top, shade(wood, .1))
    p.rect(cx - 74, 92, 148, 8, wood, r=2)
    pg = "#f4ecd8"
    p.path(smooth([(cx - 2, 90, 0), (cx - 30, 84), (cx - 60, 90, 0), (cx - 48, 46, 0), (cx - 22, 40), (cx - 2, 46, 0)], t=.6), pg)
    p.path(smooth([(cx + 2, 90, 0), (cx + 30, 84), (cx + 60, 90, 0), (cx + 48, 46, 0), (cx + 22, 40), (cx + 2, 46, 0)], t=.6), pg)
    for i in range(5):
        yy = 52 + i * 7
        p.stroke("M%s,%s L%s,%s" % (f(cx - 44 + i), f(yy), f(cx - 10), f(yy - 2)), "#a69a80", 1.6)
        p.stroke("M%s,%s L%s,%s" % (f(cx + 10), f(yy - 2), f(cx + 44 - i), f(yy)), "#a69a80", 1.6)
    p.tube("M%s,%s L%s,%s" % (f(cx), f(80), f(cx + 6), f(112)), "#b8312f", 3, width=1.2)


# ---- case pieces -----------------------------------------------------------------------------------------------------------
def cornice(p, x, y, w, h, dx, dy, wood, over=6):
    p.box(x - over, y - h, w + 2 * over, h, dx, dy, shade(wood, .04))
    p.rect(x - over, y - h * .45, w + 2 * over, 3, shade(wood, -.2), line=False)


@A("wardrobe", "Wardrobe", "items/furniture/plain-wardrobe", "wardrobe", note="front view")
def wardrobe(p):
    wood = "#c99560"
    p.shadow(128, 190)
    x, w, dx, dy, y = 60, 128, 16, 10, 34
    p.box(x - 2, GROUND - 12, w + 4, 12, dx, dy, shade(wood, -.15))
    fd, td, sd, cells = cabinet(p, x, y, w, GROUND - 12 - y, dx, dy, wood, [("door", .82, 2), ("drawer", .18)], seed=2, gap=3)
    cornice(p, x, y, w, 12, dx, dy, wood)


@A("armoire", "Armoire", "items/furniture/armoire", "wardrobe", note="carved French cupboard with a bonnet top")
def armoire(p):
    wood = "#8b5a33"
    p.shadow(128, 200)
    x, w, dx, dy, y = 54, 140, 18, 12, 52
    feet(p, "claw", x, w, GROUND - 14, dx, dy, 14, wood, inset=8)
    fd, td, sd, cells = cabinet(p, x, y, w, GROUND - 14 - y, dx, dy, wood, [("blank", 1)], seed=6)
    # bonnet: an arched carved crest over the cornice
    crest = smooth([(x - 8, y + 2, 0), (x - 8, y - 6), (x + 20, y - 12), (x + w / 2, y - 34), (x + w - 20, y - 12), (x + w + 8, y - 6), (x + w + 8, y + 2, 0)], t=.9)
    p.box(x - 8, y - 6, w + 16, 8, dx, dy, shade(wood, .06))
    p.path(crest, shade(wood, .06))
    p.path(smooth([(x + w / 2 - 14, y - 8), (x + w / 2 - 10, y - 22), (x + w / 2, y - 27), (x + w / 2 + 10, y - 22), (x + w / 2 + 14, y - 8), (x + w / 2, y - 4, 0)], t=.9),
           shade(wood, .2), width=2)
    for k in (-8, 0, 8):
        p.stroke("M%s,%s L%s,%s" % (f(x + w / 2), f(y - 6), f(x + w / 2 + k * 1.3), f(y - 22)), shade(wood, -.25), 1.4)
    # two doors with arched shaped panels, a carved apron below
    dh = GROUND - 14 - y - 40
    for i in range(2):
        dx0 = x + 8 + i * (w - 16) / 2
        dw = (w - 16) / 2 - 2
        p.rect(dx0, y + 10, dw, dh, shade(wood, .06), width=2.2)
        for (py, ph) in ((y + 20, dh * .55), (y + 28 + dh * .55, dh * .3)):
            pan = smooth([(dx0 + 8, py + ph, 0), (dx0 + 8, py + 12), (dx0 + 14, py + 4), (dx0 + dw / 2, py), (dx0 + dw - 14, py + 4), (dx0 + dw - 8, py + 12),
                          (dx0 + dw - 8, py + ph, 0)], t=.8)
            pd = p.path(pan, shade(wood, -.1), width=1.8)
            grain(p, pd, dx0 + 8, py, dx0 + dw - 8, py + ph, shade(wood, -.3), n=2, vertical=True, seed=i * 2)
    keyhole(p, x + w / 2 + 3, y + 10 + dh * .5, plate=BRASS)
    p.path(smooth([(x + 2, GROUND - 40, 0), (x + w - 2, GROUND - 40, 0), (x + w - 2, GROUND - 22), (x + w * .75, GROUND - 16), (x + w / 2, GROUND - 24),
                   (x + w * .25, GROUND - 16), (x + 2, GROUND - 22)], t=.8), shade(wood, .04))
    p.oval(x + w / 2, GROUND - 28, 8, 5, shade(wood, .2), width=2)


@A("chest-of-drawers", "Chest of drawers", "items/furniture/chest-of-drawers", "chest of drawers")
def chest_of_drawers(p):
    wood = MAHOGANY
    p.shadow(128, 220)
    x, w, dx, dy = 38, 164, 28, 20
    fh = 14
    y = 92
    feet(p, "bracket", x, w, GROUND - fh, dx, dy, fh, wood)
    cabinet(p, x, y, w, GROUND - fh - y, dx, dy, wood, [("drawer", .22), ("drawer", .25), ("drawer", .26), ("drawer", .27)], handles="knob", seed=4)
    p.box(x - 5, y - 8, w + 10, 8, dx, dy, shade(wood, .05))
    p.oval(x + w * .7 + dx * .5, y - 8 - dy * .5, 20, 6, "#e8e2d4", width=2)


@A("dresser", "Kitchen dresser", "items/furniture/dresser", note="plate rack over cupboards")
def dresser(p):
    wood = "#b9895a"
    p.shadow(128, 220)
    x, w, dx, dy = 36, 172, 22, 16
    base_y = 140
    feet(p, "square", x, w, GROUND - 8, dx, dy, 8, wood, inset=6)
    cabinet(p, x, base_y, w, GROUND - 8 - base_y, dx, dy, wood, [("drawer", .32, 3), ("door", .68, 2)], seed=7)
    p.box(x - 4, base_y - 6, w + 8, 6, dx, dy, shade(wood, .05))
    # rack: back boards, two side boards, three shelves with plates and cups
    rx, rw, ry = x + 8, w - 16, 30
    rdx, rdy = dx * .35, dy * .35
    ry1 = base_y - 6 - dy + rdy
    p.rect(rx + rdx, ry, rw - rdx, ry1 - ry, shade(wood, -.35))
    plates = ["#f2f0ea", "#3f6fb2", "#f2f0ea", "#c75b39"]
    for j, sy_ in enumerate((ry + 34, ry + 68, ry1 - 2)):
        for i in range(4 if j < 2 else 0):
            cx = rx + 24 + i * (rw - 30) / 4 + rdx
            r = 14
            c = plates[(i + j) % 4]
            p.circle(cx, sy_ - r - 1, r, c, width=2)
            p.circle(cx, sy_ - r - 1, r * .55, shade(c, -.12) if c != "#3f6fb2" else "#f2f0ea", line=False)
        p.rect(rx, sy_, rw, 5, wood, width=2)
    for i in range(5):
        hx = rx + 20 + i * (rw - 30) / 4
        p.stroke("M%s,%s L%s,%s" % (f(hx), f(ry1 - 30), f(hx), f(ry1 - 22)), "#7a6a55", 1.5)
        p.path(smooth([(hx - 6, ry1 - 22, 0), (hx + 6, ry1 - 22, 0), (hx + 5, ry1 - 10), (hx - 5, ry1 - 10)], t=.6),
               ["#f2f0ea", "#3f6fb2", "#e2c25a"][i % 3], width=2)
    for sx in (rx, rx + rw - 6):
        p.rect(sx, ry - 4, 8, ry1 - ry + 4, wood, width=2)
    cornice(p, rx, ry, rw, 10, rdx, rdy, wood, over=4)


@A("cupboard", "Cupboard", "items/furniture/cupboard", "cupboard", note="a simple painted cupboard")
def cupboard(p):
    paint = "#8fae9c"
    p.shadow(128, 200)
    x, w, dx, dy, y = 52, 140, 26, 18, 72
    feet(p, "square", x, w, GROUND - 10, dx, dy, 10, shade(paint, -.2), inset=6)
    cabinet(p, x, y, w, GROUND - 10 - y, dx, dy, paint, [("door", 1, 2)], knobc="#e8e2d0", grain_on=False, seed=1)
    p.box(x - 4, y - 7, w + 8, 7, dx, dy, shade(paint, .1))
    # a jug on top
    p.path(smooth([(x + 32, y - 4, 0), (x + 54, y - 4, 0), (x + 56, y - 22), (x + 50, y - 34), (x + 52, y - 40, 0), (x + 34, y - 40, 0), (x + 36, y - 34),
                   (x + 30, y - 22)], t=.8), "#d9c9a3")


@A("cabinet", "Cabinet", "items/furniture/chinese-cabinet", "cabinet", note="Chinese lacquered cabinet with brass fittings")
def cabinet_(p):
    lac = "#a8322c"
    p.shadow(128, 190)
    x, w, dx, dy, y = 62, 124, 22, 14, 40
    lh = 18
    for xx, yy, c in ((x + w - 6 + dx, GROUND - dy, shade(EBONY, -.2)), (x + 6, GROUND, EBONY), (x + w - 6, GROUND, EBONY)):
        p.rect(xx - 6, yy - lh - 2, 12, lh + 2, c)
    p.box(x, GROUND - lh - 10, w, 10, dx, dy, EBONY)
    p.path(smooth([(x + 10, GROUND - lh, 0), (x + w - 10, GROUND - lh, 0), (x + w - 22, GROUND - lh + 8), (x + 22, GROUND - lh + 8)], t=.6), EBONY)
    fd, td, sd, cells = cabinet(p, x, y, w, GROUND - lh - 10 - y, dx, dy, lac, [("door", 1, 2)], frame=8, knobc=BRASS, grain_on=False,
                                cell_fill=shade(lac, .06))
    p.box(x - 6, y - 8, w + 12, 8, dx, dy, EBONY)
    hy = GROUND - lh - 10
    for _, cx, cy, cw, rh in cells:
        for k in (.18, .82):
            p.rect(cx + 1, cy + rh * k - 7, 12 if cx < x + w / 2 else 0, 14, BRASS, width=1.6) if cx < x + w / 2 else \
                p.rect(cx + cw - 13, cy + rh * k - 7, 12, 14, BRASS, width=1.6)
    p.path(oval_d(x + w / 2, y + 66, 22, 22), BRASS, width=2)
    p.rect(x + w / 2 - 4, y + 52, 8, 30, shade(BRASS, -.1), r=2, width=1.6)
    p.circle(x + w / 2 - 12, y + 66, 3, shade(BRASS, -.3), line=False)
    p.circle(x + w / 2 + 12, y + 66, 3, shade(BRASS, -.3), line=False)
    for _, cx, cy, cw, rh in cells:
        p.path(regular_d(cx + cw / 2, cy + rh * .62, 10, 4), GILT, width=1.5, opacity=.9)


@A("display-cabinet", "Display cabinet", word="display cabinet", note="glass-fronted vitrine")
def display_cabinet(p):
    wood = "#6e3b22"
    p.shadow(128, 180)
    x, w, dx, dy, y = 66, 116, 24, 16, 36
    lh = 22
    for i, xx in enumerate((x + 8 + dx, x + w - 8 + dx)):
        leg(p, "tapered", xx, GROUND - lh - dy, GROUND - dy, 10, shade(wood, -.25))
    h = GROUND - lh - y
    # glass side: a frame with the inside seen through
    sd = poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)])
    p.path(sd, shade(wood, -.2))
    p.path(poly([(x + w + 5, y + 4), (x + w + dx - 4, y - dy + 7), (x + w + dx - 4, y + h - dy - 7), (x + w + 5, y + h - 4)]), mix(GLASS, wood, .35), width=1.5)
    p.poly([(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)], shade(wood, .12))
    p.rect(x, y, w, h, wood)
    ix, iy, iw, ih = x + 9, y + 9, w - 18, h - 18
    inner = p.rect(ix, iy, iw, ih, "#efe6d6", width=2)
    shelves = [iy + ih * k for k in (.34, .67)]
    with p.clip(inner):
        p.rect(ix, iy, iw, ih, "#d9cdb8", line=False)
        for yy in shelves:
            p.rect(ix, yy, iw, 5, shade(wood, .1), width=1.5)
        # plates, a vase, cups, a teapot
        for k, c in ((.28, "#3f6fb2"), (.72, "#f6f4ee")):
            p.circle(ix + iw * k, iy + ih * .34 - 18, 16, c, width=2)
            p.circle(ix + iw * k, iy + ih * .34 - 18, 8, "#ffffff" if c != "#f6f4ee" else "#3f6fb2", line=False, opacity=.8)
        p.path(smooth([(ix + iw / 2 - 8, shelves[1], 0), (ix + iw / 2 + 8, shelves[1], 0), (ix + iw / 2 + 12, shelves[1] - 22), (ix + iw / 2 + 4, shelves[1] - 38),
                       (ix + iw / 2 + 6, shelves[1] - 46, 0), (ix + iw / 2 - 6, shelves[1] - 46, 0), (ix + iw / 2 - 4, shelves[1] - 38), (ix + iw / 2 - 12, shelves[1] - 22)]), "#2f7f8a", width=2)
        for k in (.18, .82):
            p.path(smooth([(ix + iw * k - 9, shelves[1] - 16, 0), (ix + iw * k + 9, shelves[1] - 16, 0), (ix + iw * k + 6, shelves[1], 0), (ix + iw * k - 6, shelves[1], 0)], t=0), "#f6f4ee", width=2)
        for k in (.3, .7):
            p.path(smooth([(ix + iw * k - 12, iy + ih - 2, 0), (ix + iw * k - 14, iy + ih - 16), (ix + iw * k, iy + ih - 26), (ix + iw * k + 14, iy + ih - 16),
                           (ix + iw * k + 12, iy + ih - 2, 0)]), "#d9a233" if k < .5 else "#c75b39", width=2)
        p.rect(ix, iy, iw, ih, GLASS, line=False, opacity=.3)
        for k in (.1, .55):
            p.poly([(ix + iw * k, iy + ih), (ix + iw * k + 14, iy + ih), (ix + iw * k + 54, iy), (ix + iw * k + 40, iy)], WHITE, line=False, opacity=.4)
    p.rect(x + w / 2 - 2, y + 4, 4, h - 8, wood, width=2)
    keyhole(p, x + w / 2 + 6, y + h / 2, plate=BRASS)
    p.box(x - 5, y - 8, w + 10, 8, dx, dy, shade(wood, .05))
    for i, xx in enumerate((x + 8, x + w - 8)):
        leg(p, "tapered", xx, GROUND - lh, GROUND, 11, wood)


@A("bookcase", "Bookcase", "items/furniture/bookcase", "bookshelf")
def bookcase(p):
    wood = "#a26b3e"
    p.shadow(128, 200)
    x, w, dx, dy, y = 52, 144, 22, 14, 38
    p.box(x - 2, GROUND - 12, w + 4, 12, dx, dy, shade(wood, -.15))
    cabinet(p, x, y, w, GROUND - 12 - y, dx, dy, wood, [("books", .25), ("books", .25), ("books", .25), ("books", .25)], frame=7, gap=6, seed=2)
    cornice(p, x, y, w, 12, dx, dy, wood)


@A("shelf", "Wall shelf", word="shelf", note="hangs on the wall; no ground shadow")
def shelf(p):
    wood = "#b07a46"
    x, w, y = 30, 196, 150
    # brackets under the board
    for bx in (x + 30, x + w - 40):
        p.path(smooth([(bx, y + 8, 0), (bx + 10, y + 8, 0), (bx + 10, y + 58, 0), (bx + 4, y + 50), (bx - 4, y + 30), (bx - 24, y + 12), (bx - 26, y + 8, 0)], t=.8), shade(wood, -.12))
        p.circle(bx + 5, y + 46, 2, IRON, line=False)
    p.box(x, y, w, 10, 10, 14, wood)
    # on the board: books, a plant, a jar, a clock
    books(p, x + 10, x + 70, y, 54, seed=3)
    pot = smooth([(x + 98, y, 0), (x + 120, y, 0), (x + 124, y - 26, 0), (x + 94, y - 26, 0)], t=0)
    for a in (-60, -30, 0, 30, 60):
        ang = math.radians(a - 90)
        p.leaf((x + 109, y - 26), (x + 109 + 34 * math.cos(ang), y - 26 + 34 * math.sin(ang) * .9), 12, "#4f9a4a", bend=.1)
    p.path(pot, "#c4693a")
    p.rect(x + 92, y - 30, 34, 6, shade("#c4693a", .1), width=2)
    p.path(smooth([(x + 140, y, 0), (x + 166, y, 0), (x + 168, y - 30), (x + 162, y - 36, 0), (x + 144, y - 36, 0), (x + 138, y - 30)], t=.6), GLASS)
    p.rect(x + 142, y - 44, 22, 8, "#c9302c", r=2, width=2)
    p.path(smooth([(x + 144, y - 30), (x + 146, y - 4)], closed=False), "none", line=WHITE, width=3)
    p.circle(x + 184, y - 20, 16, "#e9e2d0")
    p.stroke("M%s,%s L%s,%s L%s,%s" % (f(x + 184), f(y - 30), f(x + 184), f(y - 20), f(x + 192), f(y - 16)), BLACK, 2)


# ---- chests -------------------------------------------------------------------------------------------------------------------
@A("chest", "Chest", "items/furniture/plank-chest", "chest", note="plank chest with iron bands")
def chest(p):
    wood, iron = "#8a5a32", "#45474c"
    p.shadow(128, 230)
    x, w, h, dx, dy = 30, 170, 88, 34, 24
    y = GROUND - h
    fd, td, sd = p.box(x, y, w, h, dx, dy, wood)
    for k in (.33, .66):
        p.stroke("M%s,%s L%s,%s" % (f(x), f(y + h * k), f(x + w), f(y + h * k)), shade(wood, -.3), 1.6)
        p.stroke("M%s,%s L%s,%s" % (f(x + w), f(y + h * k), f(x + w + dx), f(y + h * k - dy)), shade(wood, -.45), 1.4)
    grain(p, fd, x, y, x + w, y + h, shade(wood, -.25), n=4, seed=1)
    p.stroke("M%s,%s L%s,%s L%s,%s" % (f(x), f(y + 16), f(x + w), f(y + 16), f(x + w + dx), f(y + 16 - dy)), shade(wood, -.5), 2.5)
    # iron straps over the lid and down the front, studs; a hasp and a padlock
    for k in (.2, .8):
        sx = x + w * k
        p.poly([(sx - 7, y), (sx + 7, y), (sx + 7 + dx, y - dy), (sx - 7 + dx, y - dy)], iron, width=2)
        p.rect(sx - 7, y, 14, h, iron, width=2)
        for j in range(4):
            p.circle(sx, y + 10 + j * (h - 20) / 3, 2.2, shade(iron, .5), line=False)
    for yy in (y + 6, y + h - 8):
        p.poly([(x + w, yy), (x + w + dx, yy - dy), (x + w + dx, yy - dy + 8), (x + w, yy + 8)], iron, width=2)
    p.rect(x + w / 2 - 7, y + 4, 14, 28, iron, r=3, width=2)
    p.path("M%s,%s A9,9 0 0 1 %s,%s" % (f(x + w / 2 - 8), f(y + 36), f(x + w / 2 + 8), f(y + 36)), "none", line="#8d8f94", width=4)
    p.rect(x + w / 2 - 11, y + 36, 22, 18, "#c9a24a", r=3, width=2)
    keyhole(p, x + w / 2, y + 44)
    p.path("M%s,%s q8,6 0,14" % (f(x + w + dx * .5 + 2), f(y + h * .42 - dy * .5)), "none", line=iron, width=4)


@A("cassone", "Cassone", "items/furniture/cassone", "chest", note="painted and gilded Italian marriage chest")
def cassone(p):
    wood, gilt = "#5f2c1e", GILT
    p.shadow(128, 236)
    x, w, dx, dy = 22, 196, 24, 16
    fh = 18
    by, ty = GROUND - fh, 106
    # lion-paw feet
    for xx, yy, c in ((x + w - 10 + dx, by - dy, shade(gilt, -.3)), (x + 12, by, gilt), (x + w - 12, by, gilt)):
        p.path(smooth([(xx - 9, yy - 2, 0), (xx + 9, yy - 2, 0), (xx + 10, yy + fh * .6), (xx + 14, yy + fh, 0), (xx - 14, yy + fh, 0), (xx - 10, yy + fh * .6)]), c)
        for k in (-7, 0, 7):
            p.stroke("M%s,%s L%s,%s" % (f(xx + k), f(yy + fh * .7), f(xx + k), f(yy + fh)), shade(c, -.4), 1.3)
    # body: a sarcophagus shape (narrower at the base, a bulging moulding)
    side = poly([(x + w, ty), (x + w + dx, ty - dy), (x + w + dx - 8, by - dy), (x + w - 8, by)])
    p.path(side, shade(wood, -.2))
    body = poly([(x, ty), (x + w, ty), (x + w - 8, by), (x + 8, by)])
    p.path(body, wood)
    p.rect(x + 6, by - 12, w - 12, 12, gilt, width=2)
    # the painted panel: sky, hills, a castle and a tree, in a gilt frame
    px, py, pw, ph = x + 26, ty + 22, w - 52, by - ty - 46
    p.rect(px - 6, py - 6, pw + 12, ph + 12, gilt, width=2)
    pd = p.rect(px, py, pw, ph, "#8fc0e0", width=2)
    with p.clip(pd):
        p.path(smooth([(px - 10, py + ph * .7), (px + pw * .25, py + ph * .45), (px + pw * .55, py + ph * .66), (px + pw * .85, py + ph * .5), (px + pw + 10, py + ph * .6),
                       (px + pw + 10, py + ph + 10, 0), (px - 10, py + ph + 10, 0)]), "#6f9a4a", line=False)
        p.rect(px + pw * .6, py + ph * .22, 22, 26, "#efe2c2", width=1.5)
        p.poly([(px + pw * .6 - 2, py + ph * .22), (px + pw * .6 + 11, py + ph * .06), (px + pw * .6 + 24, py + ph * .22)], "#c4503a", width=1.5)
        p.rect(px + pw * .25, py + ph * .45, 4, 20, "#6b4226", line=False)
        p.circle(px + pw * .25 + 2, py + ph * .38, 10, "#3f7a3a", width=1.5)
        p.circle(px + pw * .42, py + ph * .62, 4, "#c4503a", line=False)
        p.rect(px + pw * .42 - 3, py + ph * .62 + 2, 6, 12, "#3f6aa3", line=False)
    for xx in (x + 12, x + w - 18):
        p.rect(xx, ty + 10, 6, by - ty - 22, gilt, width=1.5)
    # lid: a moulded slab
    p.box(x - 6, ty - 16, w + 12, 16, dx, dy, shade(wood, .08))
    p.rect(x - 6, ty - 6, w + 12, 4, gilt, line=False)
    p.circle(x + w / 2, ty + 10, 5, gilt, width=1.5)


@A("strongbox", "Strongbox", "items/furniture/strongbox", "safe", note="iron-bound box with a big lock")
def strongbox(p):
    wood, iron = "#5c3b26", "#3e4146"
    p.shadow(128, 200)
    x, w, h, dx, dy = 52, 132, 92, 30, 22
    y = GROUND - h
    fd, td, sd = p.box(x, y, w, h, dx, dy, wood)
    # dense iron banding: a grid over every face, studs at the crossings
    for k in (0, .5, 1):
        sx = x + 4 + (w - 8) * k
        p.rect(sx - 5, y, 10, h, iron, width=1.6)
        p.poly([(sx - 5, y), (sx + 5, y), (sx + 5 + dx, y - dy), (sx - 5 + dx, y - dy)], iron, width=1.6)
    for k in (0, .5, 1):
        yy = y + 4 + (h - 8) * k
        p.rect(x, yy - 5, w, 10, iron, width=1.6)
        p.poly([(x + w, yy - 5), (x + w + dx, yy - 5 - dy), (x + w + dx, yy + 5 - dy), (x + w, yy + 5)], shade(iron, -.15), width=1.6)
    for k in (0, .5, 1):
        p.poly([(x + w + dx * k - 4, y - dy * k), (x + w + dx * k + 4, y - dy * k), (x + w + dx * k + 4, y - dy * k + h), (x + w + dx * k - 4, y - dy * k + h)], shade(iron, -.15), width=1.4) if 0 < k < 1 else None
    for kx in (0, .5, 1):
        for ky in (0, .5, 1):
            p.circle(x + 4 + (w - 8) * kx, y + 4 + (h - 8) * ky, 2.6, shade(iron, .45), line=False)
    # lock plate + keyhole; a ring handle on the side
    p.rect(x + w / 2 - 22, y + 18, 44, 40, "#55585e", r=4, width=2)
    for xx, yy in ((x + w / 2 - 16, y + 24), (x + w / 2 + 16, y + 24), (x + w / 2 - 16, y + 52), (x + w / 2 + 16, y + 52)):
        p.circle(xx, yy, 2.2, shade(iron, .5), line=False)
    keyhole(p, x + w / 2, y + 36, fill="#111", plate=None)
    p.path(oval_d(x + w + dx * .5, y + h * .55 - dy * .5, 7, 11), "none", line="#6b6e73", width=4)


@A("safe", "Safe", word="safe", note="steel safe with a combination dial")
def safe(p):
    steel = "#3f5a50"
    p.shadow(128, 200)
    x, w, h, dx, dy = 56, 130, 160, 28, 20
    y = GROUND - 10 - h
    for xx, yy in ((x + w - 10 + dx, GROUND - dy), (x + 12, GROUND), (x + w - 12, GROUND)):
        p.rect(xx - 7, yy - 12, 14, 12, "#2c2f33", r=2)
    fd, td, sd = p.box(x, y, w, h, dx, dy, steel)
    p.rect(x + 8, y + 8, w - 16, h - 16, shade(steel, .08), r=3)
    p.rect(x + 13, y + 13, w - 26, h - 26, "none", line="#d6b24a", width=1.5)
    for yy in (y + 30, y + h - 40):
        p.rect(x + 2, yy, 8, 20, "#c9ced4", r=2, width=2)
    # dial with ticks, a spoked handle, a brass keyhole
    cx, cy = x + w / 2, y + 62
    p.circle(cx, cy, 24, "#c9ced4")
    p.circle(cx, cy, 18, "#2c2f33", width=2)
    for i in range(12):
        a = math.radians(i * 30)
        p.stroke("M%s,%s L%s,%s" % (f(cx + 19.5 * math.cos(a)), f(cy + 19.5 * math.sin(a)), f(cx + 23 * math.cos(a)), f(cy + 23 * math.sin(a))), "#2c2f33", 1.3)
    p.circle(cx, cy, 7, "#c9ced4", width=2)
    p.poly([(cx - 3, cy - 30), (cx + 3, cy - 30), (cx, cy - 25)], "#c9302c", line=False)
    hy = y + 116
    for a in (0, 120, 240):
        r = math.radians(a - 90)
        p.tube("M%s,%s L%s,%s" % (f(cx), f(hy), f(cx + 20 * math.cos(r)), f(hy + 20 * math.sin(r))), "#c9ced4", 5, width=2)
        p.circle(cx + 20 * math.cos(r), hy + 20 * math.sin(r), 4.5, "#c9ced4", width=2)
    p.circle(cx, hy, 7, "#c9ced4", width=2)
    p.sheen(fd, x + 20, x + 32, opacity=.15)


# ---- beds -------------------------------------------------------------------------------------------------------------------------
def bedding(p, x, y, L, h, ox, oy, sheet=WHITE, cover=None, cover_from=.4, pillows=("#ffffff",), pillow_w=34):
    """a mattress (front face x, y, L long, h high, receding by (ox, -oy)) with pillows at its left (head) end and a cover
    over its right part hanging down the front; returns the mattress top's y"""
    cushion(p, x, y, L, h, ox, oy, sheet, r=7)
    n = len(pillows)
    for i, c in reversed(list(enumerate(pillows))):
        k = (i + .5) / n
        pillow(p, x + 24 + ox * k, y - 6 - oy * k, pillow_w, 20, c, rot=-28)
    if cover:
        cx0 = x + L * cover_from
        top = smooth([(cx0, y + 2, 0), (cx0 + ox * .5 - 6, y - oy * .5), (cx0 + ox - 2, y - oy, 0), (x + L + ox + 2, y - oy - 1, 0), (x + L + ox + 4, y - oy + h * .9),
                      (x + L + 4, y + h + 10, 0), (x + L * .8, y + h + 14), (x + L * .6, y + h + 10), (cx0 + 4, y + h + 12, 0)], t=.7)
        d = p.path(top, cover)
        with p.clip(d):
            p.path(poly([(x + L + 3, y - 4), (x + L + ox + 10, y - oy - 4), (x + L + ox + 10, y + h + 30), (x + L + 3, y + h + 30)]), shade(cover, -.2), line=False)
            p.path(poly([(cx0 - 10, y + 3), (x + L + 4, y + 3), (x + L + 4, y + h + 30), (cx0 - 10, y + h + 30)]), shade(cover, -.08), line=False)
        p.path(top, "none", line=outline(cover))
        # the turned-back edge
        p.path(ribbon_d([(cx0 + 1, y + h + 8), (cx0 + 2, y + 2), (cx0 + ox * .5 - 4, y - oy * .5), (cx0 + ox - 1, y - oy)], 7), shade(cover, .3), width=2)
    return y


@A("bed", "Bed", "items/modern/furniture/bed", "bed", note="double bed, headboard at the left")
def bed(p):
    wood = "#a8743e"
    p.shadow(128, 236)
    x0, x1, ox, oy = 22, 206, 40, 36
    p.box(x0 - 10, 62, 10, 158, ox, oy, wood)                                # headboard (its inner face shows)
    p.box(x0, 170, x1 - x0, 28, ox, oy, wood)                              # base
    bedding(p, x0 + 2, 146, x1 - x0 - 10, 26, ox, oy, cover="#4f84b8", pillows=("#ffffff", "#f1ece0"), pillow_w=40)
    p.box(x1 - 8, 132, 10, 80, ox, oy, wood)                               # footboard
    for xx in (x0 - 5, x1 - 3):
        p.rect(xx - 5, 198, 10, 34, shade(wood, -.15))


@A("four-poster", "Four-poster bed", "items/furniture/four-poster", "bed", note="posts, canopy and drapes")
def four_poster(p):
    wood, drape = "#6d3f22", "#9a2f3a"
    p.shadow(128, 236)
    x0, x1, ox, oy = 26, 196, 34, 26
    top = 58
    post = lambda x, y0, y1, c: leg(p, "turned", x, y0, y1, 11, c)
    bpost = lambda x, y0, y1, c: p.path(leg_d("turned", x, y0, y1, 11), c)
    # back posts and the back drapes
    for xx in (x0 + ox, x1 + ox):
        bpost(xx, top - oy, GROUND - oy, shade(wood, -.2))
    p.path(smooth([(x0 + ox - 4, top - oy + 8, 0), (x0 + ox + 22, top - oy + 8, 0), (x0 + ox + 16, 120 - oy), (x0 + ox + 24, 200 - oy, 0), (x0 + ox - 4, 200 - oy, 0)], t=.8),
           shade(drape, -.2))
    p.box(x0 - 4, 70, 8, 130, ox, oy, wood)                              # headboard
    p.box(x0, 170, x1 - x0, 26, ox, oy, wood)
    bedding(p, x0 + 4, 146, x1 - x0 - 8, 24, ox, oy, cover="#e8d6a6", pillows=("#ffffff", "#f4eee0"), pillow_w=34)
    # front posts
    for xx in (x0, x1):
        post(xx, top, GROUND, wood)
    # canopy frame + valance, drapes tied at the front posts
    p.box(x0 - 6, top - 6, x1 - x0 + 12, 10, ox, oy, wood)
    val = [(x0 - 6, top + 4, 0), (x1 + 6, top + 4, 0)]
    n = 6
    for i in range(n, -1, -1):
        xx = x0 - 6 + (x1 - x0 + 12) * i / n
        val.append((xx, top + 22 if i % 1 == 0 else top + 16, 0 if i in (0, n) else 1))
    pts = [(x0 - 6, top + 4, 0), (x1 + 6, top + 4, 0)]
    for i in range(n, 0, -1):
        xa = x0 - 6 + (x1 - x0 + 12) * i / n
        xb = x0 - 6 + (x1 - x0 + 12) * (i - 1) / n
        pts += [(xa, top + 20, 0), ((xa + xb) / 2, top + 26)]
    pts.append((x0 - 6, top + 20, 0))
    p.shape(pts, drape)
    p.poly([(x1 + 6, top + 4), (x1 + 6 + ox, top + 4 - oy), (x1 + 6 + ox, top + 20 - oy), (x1 + 6, top + 20)], shade(drape, -.2))
    for xx, s in ((x0, 1), (x1, -1)):
        d = smooth([(xx - 4 * s, top + 24, 0), (xx + 30 * s, top + 24, 0), (xx + 10 * s, 120), (xx + 4 * s, 136), (xx + 14 * s, 200), (xx - 6 * s, 200, 0), (xx - 2 * s, 136), (xx - 8 * s, 100)], t=.8)
        p.path(d, drape)
        folds(p, [[(xx + 14 * s, top + 30), (xx + 4 * s, 110)], [(xx + 6 * s, 150), (xx + 6 * s, 196)]], shade(drape, -.3))
        p.oval(xx + 2 * s, 136, 7, 5, GILT, width=2)
    for xx in (x0, x1):
        p.circle(xx, top - 14, 6, wood)


@A("bunk-bed", "Bunk bed", "items/modern/household/bunk-bed", "bunk bed", note="two beds stacked, ladder at the foot")
def bunk_bed(p):
    wood = "#c99a62"
    p.shadow(128, 236)
    x0, x1, ox, oy = 18, 190, 32, 26
    top = 40
    for xx in (x0 + ox, x1 + ox):
        p.rect(xx - 6, top - oy, 12, GROUND - top, shade(wood, -.2))
    for (y, cover) in ((182, "#d9533c"), (96, "#3f78b5")):
        p.box(x0, y + 18, x1 - x0, 14, ox, oy, wood)
        bedding(p, x0 + 4, y, x1 - x0 - 8, 18, ox, oy, cover=cover, pillows=("#ffffff",), pillow_w=36, cover_from=.35)
        p.rect(x0 - 2, y + 18, x1 - x0 + 4, 14, wood, r=2)
    # upper guard rail
    p.rect(x0 + 4, 70, x1 - x0 - 50, 9, wood, r=3)
    for xx in (x0 + 50, x0 + 100):
        p.rect(xx - 3, 78, 6, 20, wood, width=2)
    # front posts
    for xx in (x0, x1):
        p.rect(xx - 7, top, 14, GROUND - top, wood, r=3)
        p.rect(xx - 7, top, 14, 8, shade(wood, .15), r=3, width=2)
    # ladder at the foot end, leaning on the front
    lx = x1 + 14
    for xx in (lx, lx + 26):
        p.path(ribbon_d([(xx - 4, GROUND), (xx + 6, 92)], 7), shade(wood, .05))
    for j in range(5):
        yy = GROUND - 22 - j * 27
        k = (GROUND - yy) / (GROUND - 92) * 10
        p.rect(lx - 4 + k, yy, 26, 6, shade(wood, .1), r=2, width=2)


@A("cradle", "Cradle", "items/furniture/cradle", "cradle", note="side view, hood at the head")
def cradle(p):
    wood = "#b77b45"
    p.shadow(128, 210)
    # rockers (far, then near)
    for o, c in ((10, shade(wood, -.25)), (0, wood)):
        p.path(ribbon_d([(30 + o, 196 - o), (70 + o, 220 - o), (128 + o, 228 - o), (186 + o, 220 - o), (226 + o, 196 - o)], 10), c)
    # body: flared box
    body = [(48, 116), (208, 116), (196, 198), (60, 198)]
    p.poly([(208, 116), (226, 102), (214, 186), (196, 198)], shade(wood, -.22))
    p.poly([(48, 116), (208, 116), (226, 102), (66, 102)], shade(wood, -.55))
    p.path(smooth([(64, 106), (100, 98), (200, 98), (220, 106), (200, 116, 0), (60, 116, 0)], t=.6), "#f4e9d8")
    pillow(p, 92, 104, 36, 14, WHITE)
    p.path(smooth([(116, 116, 0), (118, 100), (150, 94), (214, 100), (210, 116, 0)], t=.7), "#e8a7b0")
    fd = p.poly(body, wood)
    for k in (.33, .66):
        y = 116 + 82 * k
        p.stroke("M%s,%s L%s,%s" % (f(48 + 12 * k), f(y), f(208 - 12 * k), f(y)), shade(wood, -.3), 1.6)
    p.path(regular_d(128, 156, 14, 6, 30), shade(wood, .15), width=2)
    p.circle(128, 156, 4, shade(wood, -.2), line=False)
    # hood over the head (left)
    # a bonnet: high at the head end, curving down over the pillow
    p.path(smooth([(44, 118, 0), (42, 60), (60, 42), (92, 46), (116, 72), (124, 104, 0), (114, 104, 0)], t=.8), shade(wood, -.45))
    hood = smooth([(42, 118, 0), (40, 64), (52, 44), (76, 38), (100, 50), (114, 78), (118, 104, 0), (100, 102), (92, 78), (78, 64), (62, 66), (58, 118, 0)], t=.8)
    p.path(hood, shade(wood, -.02))
    p.path(ribbon_d([(52, 46), (76, 40), (100, 52), (114, 78), (117, 102)], 5), shade(wood, .2), line=False)
    for xx in (44, 210):
        p.rect(xx - 5, 116, 10, 84, shade(wood, .05), width=2)


@A("cot", "Cot", "items/modern/household/cot", note="barred baby bed")
def cot(p):
    wood = "#f0ebe2"
    p.shadow(128, 230)
    x0, x1, ox, oy = 26, 194, 30, 24
    top, bed_y = 66, 156
    for xx in (x0 + ox, x1 + ox):
        p.rect(xx - 6, top - oy - 6, 12, GROUND - top + 6, shade(wood, -.18))
    # far side bars
    p.rect(x0 + ox, top - oy, x1 - x0, 8, shade(wood, -.15), r=3)
    for i in range(1, 14):
        xx = x0 + ox + (x1 - x0) * i / 14
        p.rect(xx - 2.5, top - oy + 6, 5, bed_y - top, shade(wood, -.18), width=1.6)
    # mattress + blanket + a teddy
    cushion(p, x0 + 4, bed_y, x1 - x0 - 8, 14, ox, oy, "#d6ecf2", r=5)
    p.path(smooth([(x0 + 70, bed_y + 2, 0), (x0 + 76 + ox * .5, bed_y - oy * .5), (x0 + 80 + ox, bed_y - oy, 0), (x1 + ox - 6, bed_y - oy, 0), (x1 - 4, bed_y + 2, 0)], t=.5),
           "#f4c95d")
    bx, by = x0 + 40 + ox * .5, bed_y - oy * .5
    p.circle(bx, by - 14, 12, "#b8814e")
    p.circle(bx - 9, by - 24, 5, "#b8814e"); p.circle(bx + 9, by - 24, 5, "#b8814e")
    p.circle(bx - 4, by - 16, 1.6, BLACK, line=False); p.circle(bx + 4, by - 16, 1.6, BLACK, line=False)
    p.oval(bx, by - 11, 4, 3, "#e2c49b", line=False)
    # end panels
    for xx in (x0, x1):
        p.poly([(xx, top), (xx + ox, top - oy), (xx + ox, bed_y + 30 - oy), (xx, bed_y + 30)], shade(wood, -.06), width=2.5)
    # front side: rails and bars
    p.rect(x0, bed_y + 14, x1 - x0, 14, wood, r=2)
    for i in range(1, 14):
        xx = x0 + (x1 - x0) * i / 14
        p.rect(xx - 3, top + 6, 6, bed_y + 10 - top, wood, width=2)
    p.rect(x0, top, x1 - x0, 10, wood, r=4)
    for xx in (x0, x1):
        p.rect(xx - 7, top - 8, 14, GROUND - top + 8, wood, r=4)
        p.circle(xx, top - 12, 6, "#9ad0e0")


@A("futon", "Futon", "items/furniture/futon", "mattress", note="Japanese floor bed on a tatami mat")
def futon(p):
    p.shadow(128, 240, h=10)
    ox, oy = 56, 44
    # tatami mat with a cloth border
    mat = [(8, 226), (190, 226), (190 + ox, 226 - oy), (8 + ox, 226 - oy)]
    p.poly(mat, "#cfc583")
    p.stroke(" ".join("M%s,%s L%s,%s" % (f(8 + ox * i / 10), f(226 - oy * i / 10), f(190 + ox * i / 10), f(226 - oy * i / 10)) for i in range(1, 10)), "#b0a663", 1.2)
    p.poly([(190, 226), (190 + ox, 226 - oy), (190 + ox, 231 - oy), (190, 231)], "#2f3a2c", width=2)
    p.rect(8, 226, 182, 5, "#3e4a3a", width=2)
    # mattress (shikibuton), quilt (kakebuton) folded back, pillow
    x0, L, y = 22, 172, 196
    cushion(p, x0, y, L, 16, ox - 14, oy - 12, "#f6f2e8", r=7)
    q = "#5e7fb5"
    d = p.path(smooth([(x0 + 70, y + 2, 0), (x0 + 72 + (ox - 14) * .5, y - (oy - 12) * .5), (x0 + 76 + ox - 14, y - oy + 12, 0), (x0 + L + ox - 12, y - oy + 11, 0),
                       (x0 + L + ox - 10, y - oy + 26), (x0 + L + 4, y + 16, 0), (x0 + 70, y + 18, 0)], t=.6), q)
    with p.clip(d):
        for i in range(12):
            xx = x0 + 70 + i * 16
            p.circle(xx, y + 4 - (i % 3) * 8, 3, "#f3e8c8", line=False)
    p.path(ribbon_d([(x0 + 70, y + 16), (x0 + 72, y + 2), (x0 + 72 + (ox - 14) * .5, y - (oy - 12) * .5), (x0 + 76 + ox - 14, y - oy + 12)], 10), shade(q, .2), width=2)
    p.path(capsule_d((x0 + 22, y - 4), (x0 + 22 + 28, y - 24), 16, 16), "#c9a77a")


@A("hammock", "Hammock", "items/furniture/hammock", "hammock", note="a net slung between two posts")
def hammock(p):
    wood, rope = "#8a5a32", "#e8d9b0"
    p.shadow(128, 236)
    for xx in (22, 234):
        p.rect(xx - 8, 40, 16, GROUND - 40, wood, r=3)
        p.rect(xx - 10, 36, 20, 8, shade(wood, .15), r=3)
    # cords from the posts to the spreader bars
    for (px, bx) in ((26, 64), (230, 192)):
        for k in (-14, -5, 5, 14):
            p.stroke("M%s,%s L%s,%s" % (f(px), f(62), f(bx + k), f(98)), shade(rope, -.3), 1.5)
    # the net bed, sagging
    upper = [(64, 98), (128, 128), (192, 98)]
    lower = [(192, 98), (150, 162), (106, 162), (64, 98)]
    net = smooth([(56, 96, 0), (128, 120), (200, 96, 0), (196, 110), (168, 158), (128, 170), (88, 158), (60, 110)], t=.8)
    p.path(net, shade(rope, -.45), opacity=.35)
    with p.clip(net):
        for i in range(-8, 16):
            p.stroke("M%s,%s L%s,%s" % (f(40 + i * 12), f(80), f(40 + i * 12 + 90), f(180)), shade(rope, -.05), 3.6)
            p.stroke("M%s,%s L%s,%s" % (f(40 + i * 12), f(180), f(40 + i * 12 + 90), f(80)), shade(rope, -.05), 3.6)
    p.path(net, "none", line=shade(rope, -.45), width=2.5)
    p.path(smooth([(56, 96), (128, 120), (200, 96)], closed=False), "none", line=shade(rope, -.1), width=5)
    for bx in (64, 192):
        p.rect(bx - 20, 94, 40, 7, wood, r=3, width=2)


@A("egyptian-bed", "Egyptian bed", "items/furniture/egyptian-bed", "bed", note="side view: lion legs on drums, a footboard and a separate headrest")
def egyptian_bed(p):
    gilt, eb, linen = GILT, "#4a3326", "#efe6cf"
    p.shadow(128, 240)
    def lion(x, y0, c, o):
        """a lion's leg: the haunch swelling on the outer side o (-1 left, +1 right), a slim concave shin, the paw
        always pointing to the head (left), on a small ribbed drum"""
        G = GROUND - 10
        out = [(x + o * 10, y0, 0), (x + o * 17, y0 + 14), (x + o * 9, y0 + 32), (x + o * 4, y0 + 50), (x + o * 5, G - 16), (x + o * 8, G - 9)]
        inn = [(x - o * 9, y0, 0), (x - o * 10, y0 + 14), (x - o * 6, y0 + 34), (x - o * 4, G - 22), (x - o * 8, G - 12)]
        right, left = (out, inn) if o > 0 else (inn, out)
        pts = right + [(x + 9, G, 0), (x - 20, G, 0), (x - 21, G - 5), (x - 14, G - 10)] + left[::-1]
        p.shape(pts, c, t=.8)
        for k in (-17, -12, -7):
            p.stroke("M%s,%s L%s,%s" % (f(x + k), f(G - 5), f(x + k + 1), f(G)), outline(c), 1.4)
        p.rect(x - 16, G, 26, 10, shade(c, -.15), r=1, width=2)
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(x - 16), f(G + 3.5), f(x + 10), f(G + 3.5), f(x - 16), f(G + 6.5), f(x + 10), f(G + 6.5)), outline(c), 1.2)
    far = shade(gilt, -.3)
    lion(54 + 12, 154 - 8, far, -1); lion(194 + 12, 160 - 8, far, 1)
    # footboard at the foot (right): a panel of inlaid bands
    p.box(208, 86, 14, 82, 12, 8, eb)
    for j in range(4):
        p.rect(210, 92 + j * 18, 10, 12, gilt if j % 2 else "#3f7fb0", width=1.2)
    # a cord deck covered in linen on a frame sloping down to the foot
    p.path(smooth([(24, 150, 0), (28, 138), (60, 134), (208, 146), (210, 160, 0)], t=.6), linen)
    folds(p, [[(80, 140), (110, 143)], [(140, 145), (172, 148)]], shade(linen, -.2))
    p.path(ribbon_d([(22, 153), (214, 163)], 9), eb)
    p.path(ribbon_d([(22, 153), (214, 163)], 3.5), gilt, line=False)
    lion(54, 156, gilt, -1); lion(194, 162, gilt, 1)
    # the headrest standing on the bed at the head
    hx, hy = 62, 136
    p.path(smooth([(hx - 24, hy - 36), (hx, hy - 18), (hx + 24, hy - 36), (hx + 22, hy - 29), (hx, hy - 9), (hx - 22, hy - 29)], t=.8), "#e2d2ae")
    p.rect(hx - 5, hy - 11, 10, 7, "#e2d2ae", width=2)
    p.rect(hx - 17, hy - 5, 34, 6, "#e2d2ae", r=2, width=2)


@A("charpai", "Charpai", "items/furniture/charpai", "bed", note="woven rope cot on four turned legs")
def charpai(p):
    wood, rope = "#9b5e32", "#e3d2a2"
    p.shadow(128, 240)
    x0, x1, ox, oy = 16, 192, 46, 46
    y = 172
    # back legs
    for xx in (x0 + ox, x1 + ox):
        leg(p, "turned", xx, y - oy, GROUND - oy, 14, shade(wood, -.25))
    # woven top: a diagonal lattice clipped to the frame
    top = poly([(x0, y), (x1, y), (x1 + ox, y - oy), (x0 + ox, y - oy)])
    p.path(top, shade(rope, -.5))
    with p.clip(top):
        A = " ".join("M%s,%s L%s,%s" % (f(x0 - 40 + i * 12), f(y + 5), f(x0 + 10 + i * 12), f(y - oy - 5)) for i in range(-10, 26))
        B = " ".join("M%s,%s L%s,%s" % (f(x0 + 10 + i * 12), f(y + 5), f(x0 - 40 + i * 12), f(y - oy - 5)) for i in range(-10, 26))
        p.stroke(A, rope, 6)
        p.stroke(B, shade(rope, .12), 5)
    # frame rails
    p.path(ribbon_d([(x0 + ox, y - oy), (x1 + ox, y - oy)], 8), shade(wood, -.15))
    p.path(ribbon_d([(x1, y), (x1 + ox, y - oy)], 8), shade(wood, -.1))
    p.path(ribbon_d([(x0, y), (x0 + ox, y - oy)], 8), shade(wood, -.1))
    p.path(ribbon_d([(x0, y + 2), (x1, y + 2)], 10), wood)
    # front legs painted with bands
    for xx in (x0, x1):
        d = leg(p, "turned", xx, y - 4, GROUND, 16, wood)
        with p.clip(d):
            for yy, c in ((y + 18, "#c9302c"), (y + 40, "#2f8f5a"), (y + 62, "#e0b030")):
                p.rect(xx - 10, yy, 20, 5, c, line=False)
        p.circle(xx, y - 6, 6, shade(wood, .1))


@A("roman-couch", "Roman couch", "items/furniture/roman-couch", "couch", note="a dining couch (lectus) with a curved head-end (fulcrum)")
def roman_couch(p):
    wood, bronze, cloth = "#7a4628", "#b98a3c", "#e2d3b0"
    p.shadow(128, 236)
    ox, oy = 26, 18
    def tleg(x, y0, c):
        p.path(profile_d(x, y0, GROUND, [(0, 7), (.1, 9), (.18, 5), (.3, 10), (.42, 6), (.55, 11), (.66, 5), (.8, 7), (.9, 4), (1, 6)]), c)
    for xx in (48 + ox, 206 + ox):
        tleg(xx, 158 - oy, shade(bronze, -.25))
    p.box(30, 150, 196, 14, ox, oy, wood)
    # mattress + a striped cover
    cushion(p, 34, 130, 190, 20, ox, oy, cloth, r=8)
    with p.clip(rect_d(34, 130, 190, 20)):
        for xx in range(40, 230, 24):
            p.rect(xx, 130, 6, 20, "#a8322c", line=False)
    th = "#6b3d8a"
    p.poly([(150, 131), (150 + ox * .9, 131 - oy * .9), (214 + ox * .9, 131 - oy * .9), (214, 131)], shade(th, .12))
    p.path(smooth([(150, 131, 0), (214, 131, 0), (216, 150), (212, 166), (196, 162), (182, 168), (166, 162), (152, 166), (148, 148)], t=.7), th)
    folds(p, [[(172, 134), (170, 160)], [(196, 134), (198, 158)]], shade(th, -.3))
    # the fulcrum: a curved headrest rising at the left end, with a bronze medallion
    fu = smooth([(26, 152, 0), (24, 110), (30, 86), (50, 72), (66, 80), (60, 92), (46, 98), (48, 132, 0), (52, 150, 0)], t=.8)
    p.path(fu, wood)
    p.circle(54, 80, 8, bronze)
    p.circle(30, 136, 7, bronze)
    pillow(p, 72, 122, 34, 16, "#a8322c", rot=-20)
    for xx in (48, 206):
        tleg(xx, 164, bronze)


# ---- room fixtures -----------------------------------------------------------------------------------------------------------------
@A("mirror", "Wall mirror", "items/furniture/wall-mirror", "mirror", note="hangs on the wall; no ground shadow")
def mirror(p):
    cx, cy = 128, 140
    p.stroke("M%s,%s L%s,%s L%s,%s" % (f(cx - 46), f(cy - 70), f(cx), f(22), f(cx + 46), f(cy - 70)), "#6b5a44", 2.5)
    p.circle(cx, 20, 4, "#8d8f94")
    # crest + frame
    p.path(smooth([(cx - 30, cy - 82), (cx - 22, cy - 104), (cx - 8, cy - 98), (cx, cy - 116, 0), (cx + 8, cy - 98), (cx + 22, cy - 104), (cx + 30, cy - 82), (cx, cy - 86)], t=.9), GILT)
    p.oval(cx, cy, 74, 96, GILT)
    p.oval(cx, cy, 66, 88, shade(GILT, -.15), width=2)
    for i in range(16):
        a = math.radians(i * 22.5)
        p.circle(cx + 70 * math.cos(a), cy + 92 * math.sin(a), 2.6, shade(GILT, .45), line=False)
    g = p.oval(cx, cy, 58, 80, "#cfe4ec", width=2)
    with p.clip(g):
        p.oval(cx + 24, cy + 30, 50, 70, "#b5d2de", line=False)
        p.poly([(cx - 50, cy + 10), (cx - 34, cy + 10), (cx + 6, cy - 80), (cx - 10, cy - 80)], WHITE, line=False, opacity=.7)
        p.poly([(cx - 24, cy + 30), (cx - 18, cy + 30), (cx + 22, cy - 60), (cx + 16, cy - 60)], WHITE, line=False, opacity=.6)
    p.circle(cx, cy + 96, 6, GILT)


@A("folding-screen", "Folding screen", "items/furniture/folding-screen", note="four painted panels standing in a zigzag")
def folding_screen(p):
    frame, ground = "#3a2622", "#ead7a6"
    p.shadow(128, 236)
    xs = [18, 74, 128, 184, 238]
    lift = [0, -20, 0, -20, 0]
    top, bot = 46, 222
    inners = []
    for i in range(4):
        x0, x1 = xs[i], xs[i + 1]
        a, b = lift[i], lift[i + 1]
        p.poly([(x0, top + a), (x1, top + b), (x1, bot + b), (x0, bot + a)], frame)
        inners.append([(x0 + 6, top + a + 7), (x1 - 6, top + b + 7), (x1 - 6, bot + b - 16), (x0 + 6, bot + a - 16)])
    d = p.path(" ".join(poly(q) for q in inners), ground, width=2)
    with p.clip(d):
        # one picture across the panels: hills, a branch of blossom, a crane
        p.path(smooth([(0, 200), (60, 170), (110, 186), (170, 160), (256, 190), (256, 256, 0), (0, 256, 0)]), "#7d9a6a", line=False)
        p.path(smooth([(40, 150), (80, 120), (120, 130), (150, 110), (200, 130), (220, 160)], closed=False), "none", line="#5a3b2a", width=5)
        p.path(smooth([(80, 120), (96, 92), (112, 80)], closed=False), "none", line="#5a3b2a", width=3.5)
        blossoms = [(96, 92), (112, 80), (120, 130), (150, 110), (170, 118), (60, 136), (200, 130), (84, 112)]
        p.path(" ".join(oval_d(bx + 4 * math.cos(math.radians(k * 72)), by + 4 * math.sin(math.radians(k * 72)), 3, 3) for bx, by in blossoms for k in range(5)),
               "#f0a8b8", line=False)
        p.path(" ".join(oval_d(bx, by, 1.8, 1.8) for bx, by in blossoms), "#c9302c", line=False)
        p.circle(188, 82, 16, "#d8553a", line=False)
        p.path(" ".join(poly(inners[i]) for i in (1, 3)), "#000", line=False, opacity=.14)
    p.path(d, "none", line=outline(ground), width=2)
    for i, x in enumerate(xs):
        p.rect(x - 4, top + lift[i] - 4, 8, bot - top + 8, shade(frame, .1), r=2, width=2)
        p.rect(x - 6, bot + lift[i] + 2, 12, 6, shade(frame, .1), r=2, width=2)
    for i in range(1, 4):
        for yy in (top + lift[i] + 30, bot + lift[i] - 40):
            p.rect(xs[i] - 3, yy, 6, 10, BRASS, width=1.4)


@A("grandfather-clock", "Grandfather clock", "items/furniture/longcase-clock", "clock", note="longcase clock")
def grandfather_clock(p):
    wood = "#7b4426"
    p.shadow(128, 120)
    cx, dx, dy = 118, 18, 12
    # base, waist, hood
    p.box(cx - 40, 174, 80, 52, dx, dy, wood)
    p.rect(cx - 30, 184, 60, 32, shade(wood, -.1), r=2, width=2)
    p.box(cx - 44, 224, 88, 8, dx, dy, shade(wood, -.12))
    p.box(cx - 30, 92, 60, 82, dx, dy, wood)
    win = p.rect(cx - 16, 102, 32, 62, "#2e2522", r=(14, 14, 2, 2), width=2)
    with p.clip(win):
        p.stroke("M%s,%s L%s,%s" % (f(cx), f(100), f(cx), f(146)), BRASS, 2.5)
        p.circle(cx, 148, 9, BRASS)
        p.circle(cx - 3, 145, 3, shade(BRASS, .5), line=False)
        p.poly([(cx - 16, 164), (cx - 6, 164), (cx + 16, 110), (cx + 16, 100)], WHITE, line=False, opacity=.15)
    p.box(cx - 36, 84, 72, 8, dx, dy, shade(wood, .08))
    p.box(cx - 32, 22, 64, 62, dx, dy, wood)
    p.path(smooth([(cx - 36, 24, 0), (cx - 30, 12), (cx - 14, 4), (cx, 2), (cx + 14, 4), (cx + 30, 12), (cx + 36, 24, 0)], t=.8), shade(wood, .1))
    for xx in (cx - 30, cx, cx + 30):
        p.circle(xx, 2 if xx == cx else 14, 4, BRASS, width=2)
    for xx in (cx - 28, cx + 28):
        p.rect(xx - 3, 26, 6, 56, shade(wood, .12), width=1.6)
    # dial
    dcx, dcy = cx, 54
    p.rect(cx - 23, 30, 46, 48, BRASS, r=3, width=2)
    p.circle(dcx, dcy, 20, "#f5efdf", width=2)
    for i in range(12):
        a = math.radians(i * 30)
        p.stroke("M%s,%s L%s,%s" % (f(dcx + 15 * math.cos(a)), f(dcy + 15 * math.sin(a)), f(dcx + 18 * math.cos(a)), f(dcy + 18 * math.sin(a))), BLACK, 1.6)
    p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(dcx), f(dcy), f(dcx), f(dcy - 14), f(dcx), f(dcy), f(dcx + 9), f(dcy + 4)), BLACK, 2)
    p.circle(dcx, dcy, 2, BLACK, line=False)


@A("radiator", "Radiator", "items/modern/household/radiator", "radiator", note="ribbed cast-iron radiator")
def radiator(p):
    iron = "#d8d4c8"
    p.shadow(128, 220)
    n, x0, w, top, bot = 10, 28, 19, 80, 212
    # the near-side pipe + valve at the left
    p.tube("M%s,%s L%s,%s L%s,%s" % (f(10), f(GROUND), f(10), f(bot - 14), f(x0 + 4), f(bot - 14)), "#b9bec4", 9)
    p.rect(4, bot - 30, 20, 12, "#b9bec4", r=3, width=2)
    p.oval(14, bot - 36, 10, 5, "#c9302c", width=2)
    p.path(" ".join(rect_d(x0 + i * w + 4, top + 6, w, bot - top - 12, 8) for i in range(n)), shade(iron, -.3))
    p.path(" ".join(rect_d(x0 + i * w, top - 2, w, bot - top + 4, 9) for i in range(n)), iron)
    p.path(" ".join(rect_d(x0 + i * w + 4, top + 8, 4, bot - top - 16, 2) for i in range(n)), WHITE, line=False, opacity=.7)
    p.path(" ".join(rect_d(x0 + i * w + w - 6, top + 30, 3, bot - top - 60, 1.5) for i in range(n)), shade(iron, -.15), line=False)
    p.path(" ".join(rect_d(x0 + i * w - 1, yy, w + 2, 5, 2) for i in range(n) for yy in (top + 16, bot - 21)), shade(iron, -.08), width=1.5)
    for xx in (x0 + 18, x0 + n * w - 20):
        p.rect(xx - 7, bot, 14, GROUND - bot, shade(iron, -.2), r=2)


@A("tiled-stove", "Tiled stove", word="stove", note="a tall stove clad in glazed tiles (Kachelofen)")
def tiled_stove(p):
    tile = "#3f8a6a"
    p.shadow(128, 190)
    x, w, dx, dy = 62, 112, 26, 18
    def tiled(y, h, cols, rows, c):
        fd, td, sd = p.box(x if cols else 0, y, w, h, dx, dy, c)
        return fd, sd
    # plinth
    p.box(x - 8, 214, w + 16, 18, dx, dy, "#8c7a6a")
    # the lower body (firebox) and the upper tower, each a grid of tiles
    for (y0, h, x1, w1, rows) in ((128, 86, x - 4, w + 8, 3), (40, 80, x + 6, w - 12, 3)):
        fd, td, sd = p.box(x1, y0, w1, h, dx, dy, tile)
        cols = 4 if w1 > 100 else 3
        tw, th = w1 / cols, h / rows
        cells = [(x1 + i * tw, y0 + j * th) for i in range(cols) for j in range(rows)]
        p.path(" ".join(rect_d(tx + 2, ty + 2, tw - 4, th - 4, 3) for tx, ty in cells), shade(tile, .06), width=1.6)
        p.path(" ".join(oval_d(tx + tw / 2, ty + th / 2, tw * .26, th * .26) for tx, ty in cells), shade(tile, .2), line=shade(tile, -.2), width=1.2)
        with p.clip(sd):
            for j in range(1, rows):
                yy = y0 + j * th
                p.stroke("M%s,%s L%s,%s" % (f(x1 + w1), f(yy), f(x1 + w1 + dx), f(yy - dy)), shade(tile, -.45), 1.5)
            for k in (.5,):
                p.stroke("M%s,%s L%s,%s" % (f(x1 + w1 + dx * k), f(y0 - dy * k), f(x1 + w1 + dx * k), f(y0 + h - dy * k)), shade(tile, -.45), 1.5)
        p.box(x1 - 6, y0 - 8, w1 + 12, 8, dx, dy, "#e8dcc0")
    # crown
    for i in range(3):
        cx_ = x + 26 + i * (w - 52) / 2
        p.path("M%s,%s A13,13 0 0 1 %s,%s Z" % (f(cx_ - 13), f(32), f(cx_ + 13), f(32)), "#e8dcc0")
        p.oval(cx_, 26, 5, 4, shade(tile, .2), width=1.5)
    # firebox door
    p.rect(x + w / 2 - 22, 176, 44, 34, BLACK, r=3)
    p.rect(x + w / 2 - 17, 181, 34, 24, "#4a4d53", r=2, width=1.6)
    for k in range(3):
        p.rect(x + w / 2 - 12 + k * 9, 186, 5, 14, "#e2742a", r=2, line=False)
    p.rect(x + w / 2 + 14, 190, 8, 4, BRASS, r=2, width=1.4)


@A("fireplace", "Fireplace", word="fireplace", note="front view: mantel, a fire in a grate")
def fireplace(p):
    stone, brick = "#e6dccb", "#a04a32"
    p.shadow(128, 240, h=10)
    # hearth
    p.box(14, 218, 228, 14, 0, 0, shade(stone, -.15))
    # surround: pilasters, frieze, mantel shelf
    p.rect(24, 80, 208, 140, stone)
    fb = p.rect(64, 116, 128, 104, "#2a1e1a")
    with p.clip(fb):
        for js, c in ((range(3), shade(brick, -.35)), (range(3, 7), shade(brick, -.25))):
            p.path(" ".join(rect_d(64 + i * 18 + (9 if j % 2 else 0), 116 + j * 14, 17, 13) for j in js for i in range(-1, 9)), c, line=False)
        p.path(poly([(64, 116), (92, 140), (92, 220), (64, 220)]), "#000", line=False, opacity=.25)
        p.path(poly([(192, 116), (164, 140), (164, 220), (192, 220)]), "#000", line=False, opacity=.25)
    p.path(fb, "none", line=outline(stone))
    # fire on a grate: logs, flames
    p.path(smooth([(96, 196), (104, 160), (114, 176), (122, 140), (134, 168), (144, 150), (152, 180), (160, 170), (160, 200, 0), (96, 200, 0)], t=.8), "#f29a2e")
    p.path(smooth([(110, 198), (116, 176), (124, 186), (130, 164), (138, 182), (146, 176), (148, 198, 0)], t=.8), "#ffd85a", line=False)
    p.path(capsule_d((92, 200), (150, 192), 12, 12), "#6b4226")
    p.path(capsule_d((106, 192), (166, 202), 12, 12), "#7b4c2c")
    p.circle(166, 202, 5, "#d9a873", width=1.5)
    p.rect(82, 204, 92, 6, IRON, r=2)
    for xx in (88, 168):
        p.rect(xx - 3, 204, 6, 14, IRON, width=2)
    for xx in (24, 192):
        p.rect(xx, 80, 40, 140, shade(stone, -.06))
        p.rect(xx + 8, 96, 24, 112, shade(stone, -.12), width=2)
    p.rect(24, 80, 208, 32, shade(stone, .1))
    p.rect(14, 68, 228, 14, shade(stone, .05))
    # on the mantel: a clock and two candlesticks
    p.path(smooth([(110, 68, 0), (146, 68, 0), (146, 46), (138, 34), (128, 30), (118, 34), (110, 46)], t=.8), "#7b4426")
    p.circle(128, 48, 9, "#f5efdf", width=2)
    p.stroke("M128,48 L128,42 M128,48 L132,50", BLACK, 1.5)
    for xx in (40, 216):
        p.rect(xx - 3, 44, 6, 24, BRASS, width=2)
        p.oval(xx, 66, 8, 3, BRASS, width=2)
        p.rect(xx - 3, 30, 6, 14, "#f3ead2", r=2, width=1.6)
        p.path(smooth([(xx, 18), (xx + 3, 26), (xx, 30), (xx - 3, 26)]), "#f6b73c", width=1.5)


@A("toilet", "Toilet", "items/modern/furniture/toilet", "toilet bowl", note="side view, a little from above")
def toilet(p):
    c = PORCELAIN
    p.shadow(128, 190)
    # cistern at the back (left)
    p.box(46, 40, 52, 96, 18, 12, c)
    p.box(42, 32, 60, 10, 18, 12, shade(c, .5))
    p.rect(68, 22, 20, 8, "#c9ced4", r=3, width=2)
    p.rect(46, 128, 34, 16, shade(c, -.1), width=2)
    # bowl: side profile on its pedestal
    bowl = smooth([(74, 140, 0), (200, 140, 0), (198, 162), (182, 184), (150, 196), (140, 200), (138, 232, 0), (94, 232, 0), (96, 206), (80, 190), (74, 170)], t=.8)
    d = p.path(bowl, c)
    with p.clip(d):
        p.path(smooth([(160, 150), (210, 150), (210, 240, 0), (130, 240, 0), (140, 200)]), shade(c, -.1), line=False)
        p.rect(96, 220, 42, 14, shade(c, -.06), line=False)
    p.path(bowl, "none", line=outline(c))
    # seat + lid (down) seen a little from above
    p.path("M74,132 A63,11 0 0 0 200,132 L200,138 A63,11 0 0 1 74,138 Z", shade(c, -.1))
    p.oval(137, 132, 63, 11, WHITE)
    p.oval(137, 133, 44, 6, shade(c, -.04), line=False)
    p.rect(74, 124, 12, 10, "#c9ced4", r=3, width=2)
    p.sheen(d, 86, 94, opacity=.8)


@A("bathtub", "Bathtub", "items/furniture/bathtub", "bath", note="claw-foot tub")
def bathtub(p):
    c, foot = "#f3f1ec", GILT
    p.shadow(128, 236)
    # claw feet (far right, then near)
    def claw(x, y, s):
        # a cabriole leg flaring out to a ball gripped by a claw
        p.path(ribbon_d([(x, y - 4), (x + s * 2, y + 8), (x + s * 8, y + 22)], [16, 10, 9]), foot)
        p.circle(x + s * 9, y + 30, 7, shade(foot, -.12))
        for k in (-5, 0, 5):
            p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x + s * 8 + k * .6), f(y + 22), f(x + s * 9 + k * 1.6), f(y + 26), f(x + s * 9 + k * 1.2), f(y + 33)), outline(foot), 2)
    claw(204, 182, 1); claw(56, 186, -1)
    # body: the roll-top tub, ends rising
    body = smooth([(18, 104, 0), (238, 104, 0), (232, 130), (216, 176), (196, 196), (128, 202), (60, 196), (40, 176), (24, 130)], t=.8)
    d = p.path(body, c)
    with p.clip(d):
        p.path(smooth([(150, 110), (250, 110), (250, 220), (180, 220), (210, 170)]), shade(c, -.1), line=False)
        p.sheen(body, 44, 54, opacity=.8)
    p.path(body, "none", line=outline(c))
    # rim and the inside (water)
    p.oval(128, 104, 112, 14, shade(c, .3))
    p.oval(128, 104, 100, 9, "#9fd0e0", width=2)
    p.oval(110, 102, 30, 3, WHITE, line=False, opacity=.8)
    for x, y in ((80, 98), (88, 94), (98, 97), (150, 99), (160, 95)):
        p.circle(x, y, 4, WHITE, width=1.4)
    claw(70, 188, -1); claw(186, 188, 1)
    # mixer tap + hand shower at the left end
    p.tube("M%s,%s L%s,%s L%s,%s" % (f(34), f(98), f(34), f(72), f(50), f(72)), CHROME, 6, width=2)
    p.circle(28, 82, 5, CHROME, width=2); p.circle(40, 82, 5, CHROME, width=2)
    p.rect(22, 60, 8, 16, CHROME, r=3, width=2)


@A("washbasin", "Washbasin", "items/modern/household/pedestal-basin", "washbasin", note="basin on a pedestal")
def washbasin(p):
    c = PORCELAIN
    p.shadow(128, 140)
    # pedestal
    ped = smooth([(110, 120, 0), (146, 120, 0), (140, 170), (144, 216), (152, 232, 0), (104, 232, 0), (112, 216), (116, 170)], t=.8)
    d = p.path(ped, c)
    p.sheen(d, 132, 144, color=shade(c, -.25), opacity=.6)
    p.path(ped, "none", line=outline(c))
    # basin: a bowl with a broad rim seen a little from above
    bowl = smooth([(36, 84, 0), (220, 84, 0), (214, 104), (190, 124), (128, 132), (66, 124), (42, 104)], t=.8)
    d = p.path(bowl, c)
    p.sheen(d, 170, 230, color=shade(c, -.2), opacity=.6)
    p.path(bowl, "none", line=outline(c))
    p.oval(128, 82, 94, 18, shade(c, .4))
    p.oval(128, 84, 74, 12, shade(c, -.12), width=2)
    p.oval(128, 88, 6, 2.5, "#8d969f", width=1.5)
    # mixer tap on the rim
    p.rect(122, 56, 12, 20, CHROME, r=3, width=2)
    p.tube("M%s,%s Q%s,%s %s,%s" % (f(128), f(60), f(128), f(48), f(146), f(54)), CHROME, 6, width=2)
    p.rect(118, 44, 22, 6, CHROME, r=3, width=2)
    p.oval(128, 74, 10, 3, shade(CHROME, -.1), width=1.6)


@A("washstand", "Washstand", "items/furniture/washstand", note="marble-topped stand with a basin and jug")
def washstand(p):
    wood, marble = "#9a5b34", "#ece9e2"
    p.shadow(128, 200)
    x, w, dx, dy, y = 46, 150, 24, 16, 130
    for xx in (x + w - 8 + dx,):
        leg(p, "turned", xx, y + 24 - dy, GROUND - dy, 12, shade(wood, -.25))
    p.box(x + 4, 194, w - 8, 6, dx, dy, shade(wood, -.1))
    p.box(x, y + 8, w, 22, dx, 0, wood)
    p.rect(x + 30, y + 12, w - 60, 14, shade(wood, .07), r=2, width=2)
    knob(p, x + w / 2, y + 19, 3.6)
    for xx in (x + 8, x + w - 8):
        leg(p, "turned", xx, y + 28, GROUND, 13, wood)
    # marble top with a splashback
    p.box(x + dx * .9 - 2, y - 40, w + 4, 22, 4, 4, shade(wood, .05))
    fd, td, sd = p.box(x - 4, y, w + 8, 9, dx, dy, marble, top="#f6f4f0")
    p.stroke(smooth([(x + 20, y - 8), (x + 60, y - 12), (x + 100, y - 6)], closed=False), "#c9c3ba", 1.2)
    # towel rail at the right side with a towel
    p.tube("M%s,%s L%s,%s" % (f(x + w + 4), f(y + 18), f(x + w + dx + 6), f(y + 18 - dy)), shade(wood, .1), 5, width=2)
    p.path(smooth([(x + w + 6, y + 16, 0), (x + w + dx + 4, y + 16 - dy, 0), (x + w + dx + 6, y + 70 - dy), (x + w + 8, y + 74)], t=.6), "#f4f2ec")
    p.stroke("M%s,%s L%s,%s" % (f(x + w + 7), f(y + 62)), "#c75b39", 2) if False else None
    p.rect(x + w + 7, y + 60, 4, 4, "#c75b39", line=False) if False else None
    # basin and jug (china, blue band)
    bx, by = x + w / 2 + dx * .5 - 10, y - dy * .5
    p.path(smooth([(bx - 46, by - 22, 0), (bx + 46, by - 22, 0), (bx + 30, by - 2), (bx, by + 2), (bx - 30, by - 2)], t=.8), "#f6f4ee")
    p.oval(bx, by - 22, 46, 9, "#e4e0d6")
    jx = bx + 6
    jug = smooth([(jx - 14, by - 28, 0), (jx + 14, by - 28, 0), (jx + 20, by - 54), (jx + 12, by - 76), (jx + 14, by - 88), (jx + 24, by - 92, 0), (jx - 14, by - 90, 0),
                  (jx - 12, by - 76), (jx - 20, by - 54)], t=.8)
    p.tube("M%s,%s Q%s,%s %s,%s" % (f(jx - 13), f(by - 82), f(jx - 32), f(by - 70), f(jx - 16), f(by - 44)), "#f6f4ee", 6, width=2)
    d = p.path(jug, "#f6f4ee")
    with p.clip(d):
        p.rect(jx - 30, by - 62, 60, 6, "#3f6fb2", line=False)
        p.rect(jx + 6, by - 100, 30, 80, shade("#f6f4ee", -.12), line=False)
    p.path(jug, "none", line=outline("#f6f4ee"))


@A("sink", "Kitchen sink", word="sink", note="sink unit with a tap")
def sink(p):
    top, unit = "#e1d8c8", "#7fa3b8"
    p.shadow(128, 236)
    x, w, dx, dy, y = 24, 192, 30, 22, 112
    cabinet(p, x + 4, y + 10, w - 8, GROUND - 12 - y - 10, dx, dy, unit, [("door", 1, 2)], knobc=CHROME, grain_on=False)
    p.rect(x + 8, GROUND - 12, w - 16, 12, shade(unit, -.45))
    fd, td, sd = p.box(x, y, w, 12, dx, dy, top)
    # the steel basin let into the worktop, and a drainer
    bx0, bx1 = x + 50, x + 134
    basin = poly([(bx0, y - 3), (bx1, y - 3), (bx1 + dx * .8, y - dy * .85), (bx0 + dx * .8, y - dy * .85)])
    p.path(basin, STEEL, width=2.5)
    with p.clip(basin):
        p.poly([(bx0, y - 3), (bx0 + dx * .8, y - dy * .85), (bx1 + dx * .8, y - dy * .85), (bx1 + dx * .8 - 6, y - dy * .85 + 4), (bx0 + 6, y - 3)], shade(STEEL, -.3), line=False)
    p.oval((bx0 + bx1) / 2 + dx * .45, y - dy * .45, 5, 2.5, "#5a5f66", width=1.4)
    for i in range(5):
        xx = bx1 + 12 + i * 10
        p.stroke("M%s,%s L%s,%s" % (f(xx), f(y - 4), f(xx + dx * .7), f(y - dy * .75)), shade(top, -.25), 1.6)
    # gooseneck tap
    tx, ty = (bx0 + bx1) / 2 + dx * .85, y - dy * .95
    p.rect(tx - 5, ty - 18, 10, 18, CHROME, r=2, width=2)
    p.tube(smooth([(tx, ty - 14), (tx, ty - 44), (tx - 14, ty - 54), (tx - 26, ty - 44), (tx - 26, ty - 34)], closed=False), CHROME, 6, width=2)
    p.tube("M%s,%s L%s,%s" % (f(tx + 4), f(ty - 12), f(tx + 18), f(ty - 22)), CHROME, 4, width=1.8)
    p.oval(tx - 26, ty - 28, 2.5, 4, "#7cc6e8", line=False)


@A("tap", "Tap", word="tap", note="chrome tap, front view, with a falling drop")
def tap(p):
    c = CHROME
    # wall plate, body, cross-head handle, spout
    p.rect(30, 70, 26, 60, shade(c, -.05), r=6)
    p.rect(52, 88, 40, 24, c, r=4)
    body = p.path(smooth([(88, 76), (150, 76), (166, 92), (166, 112), (150, 124), (88, 124)], t=.6), c)
    p.sheen(body, 96, 106, opacity=.8)
    # spout curving down
    sp = smooth([(150, 92), (190, 92), (206, 104), (210, 128), (210, 146, 0), (194, 146, 0), (194, 130), (190, 116), (176, 112), (150, 112)], t=.8)
    d = p.path(sp, c)
    p.sheen(d, 198, 202, opacity=.8)
    p.oval(202, 146, 8, 3, shade(c, -.3), width=2)
    # handle on top: a stem and a cross head with a blue/red cap
    p.rect(116, 50, 12, 28, c, r=2)
    p.path(capsule_d((80, 46), (164, 46), 12, 12), c)
    p.path(capsule_d((122, 24), (122, 60), 12, 12), shade(c, -.06))
    p.circle(122, 46, 9, c)
    p.circle(122, 46, 5, "#3f78c8", width=1.5)
    p.sheen(capsule_d((80, 46), (164, 46), 12, 12), 84, 90, opacity=.8)
    # a drop of water
    p.path(smooth([(202, 166, 0), (208, 180), (202, 188), (196, 180)]), "#7cc6e8")
    p.oval(200, 180, 1.6, 3, WHITE, line=False)
    p.path(smooth([(202, 206, 0), (206, 216), (202, 222), (198, 216)]), "#9fd6ee")
