"""mm_electronics_0.py -- electrical and electronic things (objects/electronics/...): telephones of every era, sound
(gramophone to boombox), radios, screens and computers, cameras, small electrical parts, household machines, office
machines. Eras read apart by shape and material: wood and brass, black bakelite, beige plastic, silver, glass slabs.
Desk things sit in a gentle 3/4 view (Pic.box / electronicslib.rbox); flat things (discs, cassettes, sockets) face front;
screens show soft generic content (electronicslib.screen) -- no text, numerals or logos."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import vessel, flat_ellipse, capsule_d, lathe_d, rim_ellipse, _ell
from householdlib import rod, eo, dashed, seg, hatch, dots_d, rpoly_d, soft_box, speckle
from electronicslib import (screen, device_screen, glare, grille, cone, knob, dial_ticks, keys, led, cable, coil_cable, lens,
                            reel, disc, antenna, rbox, BLACK_P, BAKELITE, BEIGE, BEIGE_D, GREY_P, GREY_L, SILVER, CHROME, WOOD,
                            WOOD_D, WOOD_L, BRASS, SCREEN, GLASS, WHITE, RED, GREEN_LED, AMBER, SKY)

E = "objects/electronics/"


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(E + id_, title, **meta)


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


def grain(p, d, x0, y0, x1, y1, col, n=4, seed=0, vertical=False):
    R = random.Random(seed)
    parts = []
    for i in range(n):
        if vertical:
            x = x0 + (x1 - x0) * (i + .5) / n + R.uniform(-3, 3)
            parts.append(smooth([(x, y0), (x + R.uniform(-3, 3), (y0 + y1) / 2), (x + R.uniform(-2, 2), y1)], closed=False))
        else:
            y = y0 + (y1 - y0) * (i + .5) / n + R.uniform(-2, 2)
            parts.append(smooth([(x0, y), ((x0 + x1) / 2, y + R.uniform(-3, 3)), (x1, y + R.uniform(-2, 2))], closed=False))
    with p.clip(d):
        p.stroke(" ".join(parts), col, 1.4, .55)


def handset(p, x0, y0, x1, y1, fill, w=16, cup=17, line=True):
    """a telephone handset lying from (x0, y0) (ear cup) to (x1, y1) (mouth cup): a bar with two cups below it"""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    if ny < 0: nx, ny = -nx, -ny
    for (cx, cy) in ((x0, y0), (x1, y1)):
        p.path(smooth([(cx - ux * cup * .7, cy - uy * cup * .7), (cx - ux * cup + nx * cup * .9, cy - uy * cup + ny * cup * .9),
                       (cx + ux * cup + nx * cup * .9, cy + uy * cup + ny * cup * .9), (cx + ux * cup * .7, cy + uy * cup * .7)], t=.8), fill)
    bar = capsule_d((x0 - ux * cup * .6, y0 - uy * cup * .6), (x1 + ux * cup * .6, y1 + uy * cup * .6), w, w)
    p.path(bar, fill)
    p.stroke(seg(x0 + ux * 4 - nx * w * .22, y0 + uy * 4 - ny * w * .22, x1 - ux * 4 - nx * w * .22, y1 - uy * 4 - ny * w * .22),
             shade(fill, .5), 2.4, .6)
    return bar


# ---- telephones ---------------------------------------------------------------------------------------------------------
@A("candlestick-phone", "Candlestick telephone", word="telephone", note="1900s-1920s upright stand, earpiece on its hook")
def candlestick_phone(p):
    blk = BAKELITE
    p.shadow(124, 140)
    # the cord from the base round to the earpiece
    cable(p, [(84, 220), (62, 214), (56, 196), (70, 180), (86, 168)], "#4a3a2e", 4)
    # foot: a stepped dome
    p.path(smooth([(76, 230, 0), (80, 214), (100, 204), (124, 200), (148, 204), (168, 214), (172, 230, 0)], t=.8), blk)
    p.oval(124, 230, 48, 5, shade(blk, .1), width=2)
    p.path(smooth([(100, 206), (124, 190), (148, 206)], closed=False), "none", line=shade(blk, .4), width=2)
    # the stem with a nickel band
    stem = rect_d(116, 70, 16, 134, 4)
    p.path(stem, blk)
    p.sheen(stem, 119, 123, opacity=.35)
    p.rect(113, 190, 22, 8, CHROME, r=3, width=2)
    p.rect(113, 84, 22, 8, CHROME, r=3, width=2)
    # mouthpiece: neck and cone facing the viewer, a little to the right
    p.path(rect_d(118, 52, 12, 22, 3), blk)
    p.path(smooth([(112, 56, 0), (104, 34), (110, 20), (138, 20), (144, 34), (136, 56, 0)], t=.6), blk)
    p.oval(124, 24, 20, 9, shade(blk, .15))
    p.oval(124, 25, 12, 5, "#141110", line=False)
    p.stroke(arc_d(124, 24, 16, 6, 200, 260), shade(blk, .55), 2, .7)
    # the hook arm on the left and the earpiece hanging from it
    p.tube(smooth([(118, 104), (100, 104), (86, 96)], closed=False), CHROME, 5, width=2)
    ear = smooth([(82, 90, 0), (96, 90, 0), (94, 118), (94, 160), (98, 168), (80, 168), (84, 160), (84, 118)], t=.6)
    p.path(ear, blk)
    p.sheen(ear, 86, 89, opacity=.35)
    p.oval(89, 92, 13, 6, shade(blk, .15))
    p.oval(89, 92, 7, 3, "#141110", line=False)
    p.rect(82, 132, 14, 6, CHROME, r=2, width=1.8)


@A("wall-crank-phone", "Wall telephone (crank)", word="telephone", note="wooden wall set: two bells, crank, hanging receiver")
def wall_crank_phone(p):
    w = "#9a5c2e"
    # the shelf and battery box below, the upper bell box
    low = rect_d(76, 150, 104, 84, 4)
    p.path(low, w)
    grain(p, low, 76, 150, 180, 234, shade(w, -.3), 4, 2)
    p.rect(88, 162, 80, 60, shade(w, -.1), r=3, width=2)
    p.circle(128, 192, 3, BRASS, width=1.4)
    p.poly([(66, 140), (190, 140), (196, 152), (60, 152)], shade(w, .15))
    top = rect_d(80, 34, 96, 106, 5)
    p.path(top, w)
    grain(p, top, 80, 34, 176, 140, shade(w, -.3), 5, 5)
    p.rect(88, 60, 80, 70, shade(w, -.08), r=3, width=2)
    # two brass bells and their striker
    for x in (106, 150):
        p.path(smooth([(x - 17, 34, 0), (x - 15, 22), (x, 14), (x + 15, 22), (x + 17, 34, 0)], t=.8), BRASS)
        p.circle(x - 5, 22, 3, WHITE, line=False, opacity=.6)
    p.circle(128, 28, 4, CHROME, width=1.6)
    # the mouthpiece on an arm
    p.rect(122, 74, 12, 26, BAKELITE, r=3)
    p.path(smooth([(116, 100, 0), (112, 118), (144, 118), (140, 100, 0)], t=.6), BAKELITE)
    p.oval(128, 118, 16, 6, shade(BAKELITE, .2))
    p.oval(128, 118, 9, 3, "#141110", line=False)
    # the crank on the right side
    p.circle(180, 92, 7, "#55585e")
    p.tube(seg(180, 92, 206, 108), "#55585e", 6, width=2)
    rod(p, (206, 108), (208, 128), 9, "#2c2a28")
    # the receiver hanging on the left hook, its cord
    p.tube(smooth([(80, 70), (64, 66), (58, 58)], closed=False), CHROME, 5, width=2)
    cable(p, [(66, 128), (60, 150), (70, 158), (82, 152)], "#4a3a2e", 4)
    ear = smooth([(48, 62, 0), (66, 62, 0), (64, 90), (63, 116), (68, 128), (46, 128), (51, 116), (50, 90)], t=.6)
    p.path(ear, BAKELITE)
    p.oval(57, 64, 13, 6, shade(BAKELITE, .2))
    p.oval(57, 64, 7, 3, "#141110", line=False)


@A("rotary-phone", "Rotary telephone", word="telephone", note="black desk set with a finger dial (1930s-1970s)")
def rotary_phone(p):
    blk = "#2b2b30"
    p.shadow(128, 200, h=12)
    coil_cable(p, [(50, 196), (26, 198), (14, 214), (28, 230)], blk, 3.5, 8, 4)
    # body: a sloped front, rounded shoulders
    body = smooth([(38, 226, 0), (46, 160), (60, 118), (196, 118), (210, 160), (218, 226, 0)], t=.6)
    p.path(body, blk)
    with p.clip(body):
        p.path(poly([(180, 110), (230, 110), (230, 240), (200, 240)]), shade(blk, -.35), line=False)
        p.path(smooth([(60, 124), (128, 116), (196, 124), (200, 136), (56, 136)]), shade(blk, .18), line=False)
    # cradle forks and the handset across them
    for x in (74, 182):
        p.path(smooth([(x - 10, 128, 0), (x - 12, 104), (x + 12, 104), (x + 10, 128, 0)], t=.5), shade(blk, .08))
    handset(p, 56, 88, 200, 88, blk, w=20, cup=24)
    # dial: chrome finger wheel on a white face, ten holes, finger stop
    cx, cy = 128, 178
    p.circle(cx, cy, 44, "#f1ede4", line=outline(blk))
    holes = [oval_d(cx + 32 * math.cos(math.radians(a)), cy + 32 * math.sin(math.radians(a)), 7.5, 7.5)
             for a in [-60 - 30 * i for i in range(10)]]
    eo(p, oval_d(cx, cy, 42, 42) + " " + " ".join(holes), CHROME)
    p.circle(cx, cy, 18, "#f1ede4", line=shade(CHROME, -.45), width=2)
    p.circle(cx, cy, 9, shade(CHROME, -.1), width=1.8)
    p.stroke(arc_d(cx, cy, 39, 39, 200, 250), WHITE, 2.4, .8)
    p.tube(seg(cx + 30, cy + 28, cx + 40, cy + 38), CHROME, 4, width=1.6)


@A("push-button-phone", "Push-button phone", "items/modern/electronics/desk-phone", "telephone", "desk phone with a keypad (1970s-2000s)")
def push_button_phone(p):
    g = "#e7e3da"
    p.shadow(128, 214, h=12)
    # a wedge body: low front, the top sloping up to the back
    rbox(p, 40, 180, 176, 42, 16, 70, g, r=8, top=shade(g, .1), side=shade(g, -.18))
    # the cradle hollow along the back, the handset in it: thick ear and mouth ends, a slim neck
    p.path(rpoly_d([(54, 128), (210, 128), (222, 104), (66, 104)], 8), shade(g, -.14), width=2)
    hc = shade(g, -.02)
    p.path(rect_d(78, 102, 108, 14, 7), hc)
    for x in (56, 168):
        p.path(rect_d(x, 92, 42, 32, 12), hc)
        p.stroke(seg(x + 8, 99, x + 32, 99), WHITE, 3, .75)
    p.stroke(seg(96, 106, 170, 106), WHITE, 2.4, .7)
    p.stroke(seg(66, 116, 88, 116), shade(hc, -.25), 2)
    # curly cord from the handset's mouth end down to the body's side
    coil_cable(p, [(208, 114), (226, 130), (232, 156), (226, 180)], shade(g, -.25), 3.5, 9, 4)
    # 3 x 4 keypad on the sloped front (sheared onto it), star and hash on the bottom row
    with p.group("matrix(1,0,-0.23,1,40,0)"):
        cs = keys(p, 92, 136, 3, 4, 26, 8, 6, 3, "#fbfaf7", r=2)
        (sx, sy), (hx, hy) = cs[9], cs[11]
        p.stroke(seg(sx - 3, sy, sx + 3, sy) + seg(sx - 2, sy - 2.5, sx + 2, sy + 2.5) + seg(sx + 2, sy - 2.5, sx - 2, sy + 2.5), "#55585e", 1.2)
        p.stroke(seg(hx - 4, hy - 1.4, hx + 4, hy - 1.4) + seg(hx - 4, hy + 1.4, hx + 4, hy + 1.4) +
                 seg(hx - 1.5, hy - 3, hx - 1.5, hy + 3) + seg(hx + 1.5, hy - 3, hx + 1.5, hy + 3), "#55585e", 1.1)
        p.rect(194, 136, 16, 8, "#d24a3c", r=2, width=1.6)
        p.rect(194, 147, 16, 8, shade(g, -.25), r=2, width=1.6)
    p.rect(52, 138, 32, 12, "#9fb08e", r=2, width=1.8)


@A("brick-phone", "Brick mobile phone", word="mobile phone", note="1980s handset: a big block, stub antenna, tiny display")
def brick_phone(p):
    g = "#3e4046"
    p.shadow(128, 90)
    with rot(p, 128, 140, 8):
        antenna(p, 150, 44, 152, 12, 7, BLACK_P, 2)
        body = rect_d(96, 40, 66, 190, 10)
        p.path(rpoly_d([(96, 40), (162, 40), (166, 230), (92, 230)], 10), g)
        with p.clip(rpoly_d([(96, 40), (162, 40), (166, 230), (92, 230)], 10)):
            p.rect(150, 30, 20, 210, shade(g, -.3), line=False)
            p.rect(100, 30, 6, 210, shade(g, .25), line=False, opacity=.7)
        grille(p, rect_d(112, 50, 34, 14, 4), (112, 50, 146, 64), "slots", "#18191c", 4.5, 2)
        p.rect(106, 72, 46, 22, "#7f9a6e", r=2, width=2)
        p.stroke(seg(112, 80, 140, 80) + seg(112, 87, 130, 87), "#3f5634", 2.4)
        keys(p, 106, 104, 3, 2, 12, 9, 5, 4, "#5b5e66", r=3)
        keys(p, 104, 132, 3, 5, 14, 11, 4, 5, "#d6d8dc", r=3)
        grille(p, rect_d(116, 214, 26, 8, 3), (116, 214, 142, 222), "vslots", "#18191c", 4, 1.8)


@A("flip-phone", "Flip phone", word="mobile phone", note="clamshell (late 1990s-2000s), open, front view")
def flip_phone(p):
    s = "#b9c0c9"
    p.shadow(128, 90)
    # upper half: screen and earpiece; lower half: keypad
    up = rect_d(90, 18, 76, 104, 14)
    p.path(rect_d(90, 18, 76, 104, (16, 16, 6, 6)), s)
    p.sheen(rect_d(90, 18, 76, 104, (16, 16, 6, 6)), 96, 104, opacity=.45)
    p.rect(110, 26, 36, 5, shade(s, -.45), r=2.5, line=False)
    device_screen(p, 98, 38, 60, 74, "landscape", 4, "#24272c", 4)
    p.rect(96, 120, 64, 12, shade(s, -.25), r=5)
    low = rect_d(88, 128, 80, 104, (6, 6, 18, 18))
    p.path(low, s)
    with p.clip(low):
        p.rect(150, 120, 30, 120, shade(s, -.15), line=False)
    p.circle(128, 152, 13, shade(s, .2), width=2)
    p.circle(128, 152, 5, shade(s, -.1), width=1.6)
    p.rect(98, 145, 14, 8, shade(s, .2), r=3, width=1.6)
    p.rect(144, 145, 14, 8, shade(s, .2), r=3, width=1.6)
    p.rect(98, 156, 14, 7, "#5cbf6a", r=3, width=1.6)
    p.rect(144, 156, 14, 7, "#e0574a", r=3, width=1.6)
    keys(p, 100, 172, 3, 4, 16, 9, 4, 4, shade(s, .25), r=3)


@A("smartphone", "Smartphone", "items/modern/electronics/smartphone", "smartphone", "glass slab with app tiles (2010s-)")
def smartphone(p):
    p.shadow(128, 110)
    with p.group("translate(0,12) rotate(6 128 128)"):
        p.path(rect_d(82, 14, 96, 200, 18), "#25272c")
        device_screen(p, 84, 16, 92, 196, "widgets", 16, None, 4, sr=13)
        p.circle(130, 28, 3.4, "#121316", line=False)
        p.rect(178, 60, 3, 22, "#4a4c52", r=1.5, line=False)


@A("telegraph-key", "Telegraph key", word="telegram", note="a morse key: brass lever on a wooden base")
def telegraph_key(p):
    p.shadow(128, 220, h=12)
    fd, td, sd = p.box(22, 190, 196, 30, 16, 26, WOOD, top=WOOD_L, side=WOOD_D)
    grain(p, fd, 22, 190, 218, 220, shade(WOOD, -.3), 2, 3)
    grain(p, td, 22, 164, 234, 190, shade(WOOD_L, -.25), 2, 6)
    # binding posts at the back left, the pivot frame, the spring post, the contact
    for x in (40, 66):
        p.rect(x - 6, 158, 12, 18, BRASS, r=2, width=2)
        p.oval(x, 158, 8, 3.5, shade(BRASS, .25), width=1.8)
    cable(p, [(40, 160), (28, 166), (14, 190), (8, 226)], "#7a2b22", 2.6)
    cable(p, [(66, 160), (50, 162), (26, 196), (22, 230)], "#2b3a6a", 2.6)
    p.poly([(92, 176), (100, 132), (112, 132), (120, 176)], BRASS)
    p.rect(178, 160, 10, 18, BRASS, r=2, width=2)
    p.tube(smooth([(150, 168), (150, 150)], closed=False), "#b8bec5", 3, width=1.4)
    for y in (166, 162, 158, 154):
        p.stroke(seg(145, y, 155, y - 2), "#8d949c", 1.8)
    # the lever arm from the pivot to the knob
    arm = poly([(96, 128), (206, 140), (206, 148), (96, 140)])
    p.path(arm, BRASS)
    p.stroke(seg(100, 131, 200, 142), shade(BRASS, .45), 2, .9)
    p.circle(106, 134, 5, shade(BRASS, -.2), width=1.8)
    p.path(rect_d(196, 138, 12, 14, 2), BRASS)
    p.oval(203, 130, 22, 8, "#2a2725")
    p.path(smooth([(181, 130, 0), (184, 118), (203, 112), (222, 118), (225, 130, 0)], t=.8), "#2a2725")
    p.oval(197, 119, 7, 3, "#5a5450", line=False)


def horn_bell(p, cx, cy, rx, ry, col, rot_=0, segs=8, mouth=None):
    """a horn's mouth seen at a slant: the rim ellipse, the dark throat, petal seams"""
    with p.group("rotate(%s %s %s)" % (f(rot_), f(cx), f(cy))):
        p.oval(cx, cy, rx, ry, col)
        p.oval(cx + rx * .08, cy, rx * .82, ry * .82, mouth or shade(col, -.35), line=False)
        p.oval(cx + rx * .2, cy, rx * .35, ry * .35, shade(col, -.6), line=False)
        parts = []
        for i in range(segs):
            a = 2 * math.pi * (i + .5) / segs
            parts.append(seg(cx + rx * .25 * math.cos(a) + rx * .2, cy + ry * .25 * math.sin(a), cx + rx * .82 * math.cos(a) + rx * .08,
                             cy + ry * .82 * math.sin(a)))
        p.stroke(" ".join(parts), shade(col, -.5), 1.6, .8)


@A("gramophone", "Gramophone", note="wind-up disc player: wooden case, turntable, brass flower horn")
def gramophone(p):
    p.shadow(116, 200, h=12)
    fd, td, sd = p.box(26, 168, 150, 62, 28, 28, WOOD, top=WOOD_L, side=WOOD_D)
    grain(p, fd, 26, 168, 176, 230, shade(WOOD, -.3), 3, 2)
    p.rect(40, 180, 122, 40, shade(WOOD, -.1), r=3, width=2)
    p.circle(101, 200, 4, BRASS, width=1.5)
    # the crank on the side
    p.tube(seg(196, 190, 216, 196), "#55585e", 5, width=2)
    rod(p, (216, 196), (218, 214), 8, "#2c2a28")
    # turntable and record
    flat_ellipse(p, 100, 152, 58, 13, "#2a2a2e", 4)
    p.oval(100, 152, 50, 10.5, "#1d1d21", width=2)
    p.oval(100, 152, 15, 3.5, "#c8473a", line=False)
    # the horn: from a tone arm at the back right, an arm curving up, the bell opening to the front left
    hc = "#d8ad48"
    p.tube(smooth([(168, 148), (178, 132), (176, 112)], closed=False), hc, 8, width=2)
    p.tube(smooth([(150, 152), (164, 150), (170, 146)], closed=False), CHROME, 4, width=1.6)
    neck = smooth([(170, 118, 0), (180, 112, 0), (172, 92), (148, 62), (116, 34), (92, 52), (130, 84), (164, 112)], t=.7)
    p.path(neck, hc)
    p.sheen(neck, 150, 158, opacity=.4, slant=-30)
    horn_bell(p, 88, 52, 62, 42, hc, -30, 10)


@A("phonograph", "Phonograph cylinder player", note="Edison type: a wax cylinder on a mandrel, a long horn")
def phonograph(p):
    with p.group("translate(4,18.6) scale(.92)"):
        p.shadow(110, 190, h=12)
        fd, td, sd = p.box(20, 176, 150, 54, 20, 22, WOOD_D, top=shade(WOOD_D, .25), side=shade(WOOD_D, -.25))
        grain(p, fd, 20, 176, 170, 230, shade(WOOD_D, -.35), 3, 4)
        p.rect(32, 186, 126, 34, shade(WOOD_D, .08), r=3, width=2)
        # the mechanism: an iron bed with the mandrel and a dark wax cylinder across it
        iron = "#3c3e42"
        p.rect(40, 150, 120, 12, iron, r=2)
        p.rect(44, 136, 10, 20, iron, r=2)
        p.rect(146, 136, 10, 20, iron, r=2)
        cyl = rect_d(56, 126, 86, 26, 6)
        p.path(cyl, "#3a2e2a")
        with p.clip(cyl):
            p.stroke(" ".join(seg(56 + i * 5, 126, 56 + i * 5, 152) for i in range(18)), "#57463f", 1.2)
            p.rect(56, 130, 86, 5, "#7a665b", line=False, opacity=.8)
        p.rect(52, 116, 100, 6, CHROME, r=3, width=1.8)
        # the reproducer on its carriage, the horn going up and out to the right
        p.rect(92, 104, 18, 16, BRASS, r=3, width=2)
        p.circle(101, 104, 10, BRASS, width=2)
        p.circle(101, 104, 5, shade(BRASS, -.3), width=1.6)
        hc = "#2c2b30"
        horn = smooth([(98, 96, 0), (106, 92, 0), (150, 78), (196, 56), (222, 22), (246, 72), (196, 88), (150, 96), (108, 104, 0)], t=.6)
        p.path(horn, hc)
        with p.clip(horn):
            p.path(smooth([(100, 92), (150, 80), (200, 60), (230, 30), (230, 40), (190, 76), (150, 88)]), shade(hc, .3), line=False, opacity=.8)
        p.oval(234, 47, 14, 28, BRASS, rot=-28)
        p.oval(235, 47, 9.5, 22, "#1a1a1d", rot=-28, line=False)
        # a crane holding the horn
        p.tube(smooth([(166, 176), (176, 120), (172, 84)], closed=False), iron, 4, width=1.8)


@A("record-player", "Record player", note="turntable with a raised smoked lid (1960s-80s)")
def record_player(p):
    p.shadow(128, 224, h=12)
    # the lid raised behind, smoked clear plastic
    lid = poly([(46, 120), (222, 120), (232, 34), (56, 34)])
    p.path(lid, "#9aa3ae", line="#4b525b", opacity=.45)
    p.path(lid, "none", line="#4b525b")
    p.stroke(seg(64, 42, 200, 42), WHITE, 3, .5)
    # plinth: a wood box, a wide top
    fd, td, sd = p.box(20, 196, 200, 30, 24, 72, WOOD, top="#cfd3d8", side=WOOD_D)
    grain(p, fd, 20, 196, 220, 226, shade(WOOD, -.3), 2, 7)
    for x in (34, 150, 166):
        p.rect(x, 206, 10, 8, SILVER, r=2, width=1.6)
    led(p, 200, 210, 3, RED)
    # platter with a record
    flat_ellipse(p, 112, 160, 74, 22, "#b5bcc4", 5)
    p.oval(112, 160, 68, 19, "#1f1f23", width=2)
    p.stroke(oval_d(112, 160, 54, 15) + oval_d(112, 160, 40, 11), "#3a3a40", 1.3)
    p.oval(112, 160, 20, 5.6, "#3d7bc4", width=1.6)
    p.circle(112, 159, 1.6, "#ddd", line=False)
    # the tonearm from its pivot at the right
    p.circle(208, 146, 10, "#8d949c", width=2)
    p.circle(208, 146, 5, "#3a3c40", width=1.4)
    p.tube(smooth([(208, 146), (200, 168), (170, 180)], closed=False), CHROME, 4, width=1.6)
    p.poly([(160, 178), (174, 174), (176, 184), (162, 186)], "#3a3c40", width=1.8)
    # the lid's hinges
    p.rect(64, 118, 14, 8, "#3a3c40", r=2, width=1.6)
    p.rect(196, 118, 14, 8, "#3a3c40", r=2, width=1.6)


@A("vinyl-record", "Vinyl record", word="record", note="black disc with a plain label, sliding out of its sleeve")
def vinyl_record(p):
    sl = "#2f6ea8"
    p.path(rect_d(18, 36, 158, 158, 3), sl)
    with p.clip(rect_d(18, 36, 158, 158, 3)):
        p.circle(64, 150, 54, "#e9b440", line=False)
        p.rect(18, 172, 158, 22, shade(sl, -.25), line=False)
    p.path(rect_d(18, 36, 158, 158, 3), "none", line=outline(sl))
    disc(p, 158, 115, 84, "vinyl", "#d8442f")


def cassette_face(p, x, y, w, col="#2d2e33", label="#f0e6c8", stripe="#e0574a"):
    """a compact cassette seen front-on at (x, y), w wide (h = .63 w): label, window with two reels, the head-side
    trapezoid and its holes"""
    h = w * .63
    k = w / 200
    shell = rect_d(x, y, w, h, 8 * k)
    p.path(shell, col)
    for sx, sy in ((x + 9 * k, y + 9 * k), (x + w - 9 * k, y + 9 * k), (x + 9 * k, y + h - 9 * k), (x + w - 9 * k, y + h - 9 * k)):
        p.circle(sx, sy, 3.2 * k + .8, shade(col, .35), width=1.2)
    lab = rect_d(x + 18 * k, y + 14 * k, w - 36 * k, h * .6, 4 * k)
    p.path(lab, label, width=2)
    with p.clip(lab):
        p.rect(x, y + 14 * k + h * .6 - 22 * k, w, 9 * k, stripe, line=False)
        p.stroke(seg(x + 28 * k, y + 26 * k, x + w * .62, y + 26 * k), shade(label, -.3), 2.2 * k + .6)
    win = rect_d(x + 58 * k, y + 44 * k, w - 116 * k, 34 * k, 8 * k)
    p.path(win, "#4a3a32", width=2)
    with p.clip(win):
        p.circle(x + 76 * k, y + 61 * k, 22 * k, "#6b4a36", line=False)
        p.circle(x + w - 76 * k, y + 61 * k, 14 * k, "#6b4a36", line=False)
        p.rect(x + 58 * k, y + 44 * k, w - 116 * k, 34 * k, "#cfe0ea", line=False, opacity=.25)
    for cx in (x + 76 * k, x + w - 76 * k):
        p.path(regular_d(cx, y + 61 * k, 9 * k, 6, 0), WHITE, width=1.6)
        p.circle(cx, y + 61 * k, 4 * k, "#3a3a3a", line=False)
    tr = poly([(x + 36 * k, y + h), (x + 46 * k, y + h - 24 * k), (x + w - 46 * k, y + h - 24 * k), (x + w - 36 * k, y + h)])
    p.path(tr, shade(col, .12), width=2)
    p.path(" ".join(oval_d(cx, y + h - 11 * k, 4.5 * k, 4.5 * k) for cx in (x + 62 * k, x + w - 62 * k)), "#151518", line=False)
    p.path(" ".join(rect_d(cx - 5 * k, y + h - 14 * k, 10 * k, 7 * k, 1) for cx in (x + 86 * k, x + w - 86 * k, x + w / 2)), "#151518", line=False)
    return shell


@A("cassette", "Cassette tape", note="compact cassette, front view (1970s-90s)")
def cassette(p):
    p.shadow(128, 200, h=8, y=200)
    cassette_face(p, 28, 64, 200)


@A("reel-to-reel", "Reel-to-reel tape recorder", note="open reels on an upright deck (1950s-70s)")
def reel_to_reel(p):
    p.shadow(128, 210, h=12)
    body = "#c9ced4"
    fd, td, sd = p.box(30, 30, 180, 198, 14, 10, body, side=shade(body, -.25))
    p.rect(30, 158, 180, 70, "#3b3d42")
    reel(p, 76, 86, 44, SILVER, 34, "#6a4430")
    reel(p, 164, 86, 44, SILVER, 20, "#6a4430")
    # the tape path: down off each reel to the head block
    p.stroke(seg(48, 112, 90, 146) + seg(190, 104, 150, 146), "#5a3a2a", 2.2)
    p.rect(88, 134, 64, 18, "#55585e", r=3, width=2)
    p.rect(110, 138, 20, 10, "#c9ced4", r=2, width=1.4)
    p.circle(96, 146, 4, CHROME, width=1.4)
    p.circle(144, 146, 4, CHROME, width=1.4)
    # meters (needles, no numbers), keys, knobs
    for x in (46, 102):
        m = rect_d(x, 168, 44, 26, 3)
        p.path(m, "#f2e6c0", width=2)
        p.path(arc_d(x + 22, 196, 18, 18, 215, 325), "none", line="#7a6a4a", width=1.4)
        p.stroke(seg(x + 22, 194, x + 14 + (x % 3) * 5, 174), "#c43a2e", 1.6)
    keys(p, 46, 204, 5, 1, 14, 12, 4, 0, "#e5e7ea", r=2)
    for x, c in ((164, BLACK_P), (190, BLACK_P)):
        knob(p, x, 180, 10, c, ridges=12)
    knob(p, 177, 210, 8, "#c43a2e", -30)


@A("personal-cassette-player", "Portable cassette player", note="pocket tape player with headphones (1980s-90s)")
def personal_cassette_player(p):
    b = "#3a3c42"
    p.shadow(132, 236, h=10)
    # headphones laid on the ground at the left: a thin band arching over two black pads; their cord into the player's top
    p.tube(arc_d(62, 216, 44, 64, 190, 350), SILVER, 4, width=1.6)
    for x in (18, 106):
        p.rect(x - 3, 196, 6, 18, "#8d949c", r=2, width=1.4)
        p.oval(x, 216, 15, 12, "#2a2b30")
        p.oval(x, 214, 9, 6, "#4a4c52", line=False)
    cable(p, [(106, 204), (118, 170), (140, 118), (152, 104)], "#2a2b30", 2.6)
    # the player standing on the ground, a cassette behind its window
    fd, td, sd = p.box(118, 120, 112, 110, 12, 10, b, side=shade(b, -.25))
    p.sheen(fd, 124, 130, opacity=.2)
    keys(p, 122, 108, 4, 1, 16, 10, 4, 0, "#c9ced4", r=2)
    p.rect(122, 108, 16, 10, "#d8453a", r=2, width=1.6)
    with p.clip(rect_d(126, 132, 96, 62, 6)):
        cassette_face(p, 124, 132, 100, "#55585e", "#f4f4f4", "#8d949c")
    p.path(rect_d(126, 132, 96, 62, 6), "#cfe0ea", line=shade(b, -.5), width=2.4, opacity=.3)
    p.rect(126, 204, 40, 10, "#d8453a", r=3, width=1.6)
    p.stroke(seg(180, 206, 220, 206) + seg(180, 212, 220, 212), "#55585e", 2)
    p.rect(148, 99, 7, 6, "#1a1b1e", r=1, line=False)


@A("boombox", "Boombox", note="portable stereo: two speakers, a tape deck, handle (1980s)")
def boombox(p):
    p.shadow(128, 224, h=12)
    s = "#c3c9d0"
    antenna(p, 190, 70, 236, 14, 5, CHROME, 3)
    p.tube(smooth([(56, 76), (60, 46), (196, 46), (200, 76)], closed=False, t=.4), BLACK_P, 9)
    fd, td, sd = rbox(p, 14, 74, 220, 150, 10, 8, s, r=10)
    p.rect(14, 74, 220, 26, shade(s, -.18), r=(10, 10, 0, 0))
    # tuning strip, two big speakers, the deck in the middle
    p.rect(66, 80, 116, 14, "#2a2d33", r=3, width=2)
    p.stroke(" ".join(seg(74 + i * 9, 84, 74 + i * 9, 90) for i in range(12)), "#9fa7b0", 1.2)
    p.stroke(seg(118, 82, 118, 92), RED, 2)
    for x in (58, 190):
        p.circle(x, 160, 42, "#2a2b30")
        p.stroke("".join(oval_d(x, 160, r, r) for r in (20, 25, 30, 35)), "#101114", 2.6)
        p.circle(x, 160, 14, "#3a3c42", width=2)
        p.circle(x - 4, 156, 3, WHITE, line=False, opacity=.4)
    cassette_face(p, 98, 116, 52, "#2d2e33", "#f0e6c8", "#e0574a")
    p.path(rect_d(96, 114, 56, 37, 3), "#cfe0ea", line="#4a4f57", width=2, opacity=.3)
    keys(p, 98, 158, 5, 1, 8, 10, 3, 0, "#3a3c42", r=1.5)
    for x in (108, 140):
        knob(p, x, 190, 8, "#2a2b30")
    p.stroke(" ".join(seg(104, y, 144, y) for y in (206, 212)), shade(s, -.35), 2)
    led(p, 124, 186, 2.8, RED)


@A("cd", "Compact disc", note="silver disc with its jewel case (1980s-2000s)")
def cd(p):
    case = rect_d(18, 46, 150, 140, 3)
    p.path(case, "#dfe7ee", line="#6f7b88", opacity=.8)
    p.rect(18, 46, 14, 140, "#2b2d33", r=(3, 0, 0, 3))
    p.path(rect_d(38, 54, 122, 124, 2), "#5f9fd0", line=False, opacity=.8)
    p.path(rect_d(38, 54, 122, 124, 2), "#f2c45a", line=False, opacity=.0)
    with p.clip(rect_d(38, 54, 122, 124, 2)):
        p.circle(70, 150, 36, "#f2c45a", line=False)
    p.stroke(seg(40, 50, 100, 50), WHITE, 2.4, .8)
    disc(p, 158, 126, 80, "cd")
    p.path(arc_d(158, 126, 64, 64, 215, 245), "none", line=WHITE, width=5)


@A("valve-radio", "Valve radio", word="radio", note="1930s cathedral set: arched wooden cabinet, cloth grille, tuning dial")
def valve_radio(p):
    w = "#8f5428"
    p.shadow(128, 170, h=12)
    cab = smooth([(50, 228, 0), (48, 110), (60, 54), (92, 24), (128, 16), (164, 24), (196, 54), (208, 110), (206, 228, 0)], t=.9)
    p.path(cab, w)
    grain(p, cab, 48, 16, 208, 228, shade(w, -.3), 4, 3, vertical=True)
    with p.clip(cab):
        p.path(smooth([(186, 30), (230, 80), (230, 240), (194, 240), (196, 110)]), shade(w, -.2), line=False)
    # the arched grille: tan cloth behind wooden fret bars
    gr = smooth([(70, 150, 0), (70, 96), (82, 60), (106, 40), (128, 36), (150, 40), (174, 60), (186, 96), (186, 150, 0)], t=.9)
    p.path(gr, "#d8c08a", line=outline(w))
    grille(p, gr, (70, 36, 186, 150), "cloth", "#a8905a", 3.5, 1, op=.45)
    with p.clip(gr):
        bars = smooth([(128, 150), (128, 30)], closed=False) + " " + " ".join(
            smooth([(128 + k * 18, 150), (128 + k * 20, 90), (128 + k * 14, 40)], closed=False) for k in (-2, -1, 1, 2))
        p.stroke(bars, outline(w), 9)
        p.stroke(bars, w, 6)
    p.path(gr, "none", line=outline(w))
    # dial window with ticks and a needle, three knobs
    p.path(smooth([(98, 186, 0), (102, 166), (128, 160), (154, 166), (158, 186, 0)], t=.8), "#f3e2b0", line=outline(w))
    dial_ticks(p, 128, 190, 18, 24, -60, 60, 10, "#6a5530", 1.2)
    p.stroke(seg(128, 188, 138, 166), "#b83a2e", 1.8)
    for x in (82, 174):
        knob(p, x, 200, 10, "#4a2c18", -30, ridges=10)
    knob(p, 128, 206, 8, "#4a2c18", 20, ridges=8)
    p.rect(50, 222, 156, 8, shade(w, -.3), r=2)


@A("transistor-radio", "Transistor radio", word="radio", note="1960s pocket portable: perforated grille, thumb-wheel dial, strap")
def transistor_radio(p):
    c = "#3fa6a0"
    p.shadow(128, 150, h=10)
    p.tube(smooth([(70, 66), (58, 40), (64, 20), (84, 18), (92, 40), (86, 66)], closed=False), "#7a4a2a", 6)
    p.rect(66, 56, 24, 10, CHROME, r=3, width=2)
    wheel = rect_d(188, 112, 20, 76, 9)
    p.path(wheel, CHROME)
    p.stroke(" ".join(seg(196, 118 + i * 5, 207, 118 + i * 5) for i in range(14)), shade(CHROME, -.4), 1.4)
    body = rect_d(60, 60, 140, 166, 16)
    p.path(body, c)
    with p.clip(body):
        p.rect(184, 50, 30, 190, shade(c, -.2), line=False)
    p.sheen(body, 66, 74, opacity=.35)
    # chrome perforated grille, the dial wheel on the side and its scale window
    gr = rect_d(74, 76, 112, 92, 8)
    p.path(gr, CHROME)
    grille(p, gr, (74, 76, 186, 168), "dots", "#4a5058", 7, 3.4)
    p.path(gr, "none", line=outline(CHROME))
    p.rect(74, 180, 112, 30, "#f5efe0", r=5)
    p.stroke(" ".join(seg(82 + i * 8, 186, 82 + i * 8, 186 + (8 if i % 2 else 5)) for i in range(13)), "#6a6a6a", 1.3)
    p.stroke(seg(124, 184, 124, 206), RED, 2)


@A("radio", "Radio", "items/modern/electronics/radio", "radio", "modern kitchen radio: digital display, one big knob")
def radio(p):
    c = "#f1ece2"
    p.shadow(128, 216, h=12)
    p.tube(smooth([(64, 80), (66, 46), (190, 46), (192, 80)], closed=False, t=.4), "#7b8794", 9)
    fd, td, whole = rbox(p, 26, 82, 186, 140, 18, 14, c, r=16, side=shade(c, -.2))
    p.rect(26, 82, 186, 140, c, r=16)
    # fabric speaker panel on the left, display and knobs on the right
    gr = rect_d(38, 96, 100, 112, 10)
    grille(p, gr, (38, 96, 138, 208), "cloth", "#5c6670", 3.2, 1.1, base="#8a96a3", op=.5)
    p.path(gr, "none", line=outline("#8a96a3"))
    sc = rect_d(150, 98, 50, 26, 4)
    p.path(sc, "#273038")
    p.stroke(seg(156, 106, 190, 106) + seg(156, 114, 180, 114), "#9fd7ea", 2.6)
    knob(p, 175, 160, 22, "#c9ced4", -30, ridges=0, mark="#6b737c")
    keys(p, 152, 194, 3, 1, 12, 8, 7, 0, "#c9ced4", r=3)
    p.rect(28, 218, 182, 6, "#8a6a4a", r=2, line=False, opacity=0)


@A("loudspeaker", "Loudspeaker", "items/modern/electronics/loudspeaker", "loudspeaker", "speaker box: tweeter, woofer and a bass port")
def loudspeaker(p):
    p.shadow(128, 140, h=12)
    fd, td, sd = p.box(70, 26, 106, 200, 20, 14, "#2c2d32", top=WOOD_L, side=WOOD)
    grain(p, sd, 176, 10, 196, 226, shade(WOOD, -.3), 3, 2, vertical=True)
    cone(p, 123, 70, 22, "#3a3b40", "#8a8f96")
    cone(p, 123, 146, 42, "#3a3b40", "#55585e")
    p.oval(123, 206, 16, 7, "#0e0e10", width=2)
    for x, y in ((80, 36), (166, 36), (80, 216), (166, 216)):
        p.circle(x, y, 2.4, "#6a6c72", line=False)


@A("microphone", "Microphone", word="microphone", note="studio microphone in a ring mount on a desk stand")
def microphone(p):
    p.shadow(128, 120, h=10)
    # cable off the base's back edge to the left
    cable(p, [(100, 216), (70, 214), (40, 222), (8, 220)], "#1e1f23", 5)
    p.oval(128, 222, 50, 10, "#2c2d32")
    p.path(rect_d(78, 214, 100, 10, 5), "#2c2d32")
    rod(p, (128, 214), (128, 150), 9, "#8d949c")
    # shock mount: a ring round the body on elastic cross-strings, held by a yoke from the stand
    ring = "#3a3c42"
    p.tube(smooth([(128, 152), (128, 142)], closed=False), ring, 7)
    p.tube(arc_d(128, 118, 44, 13, 180, 360), ring, 6)
    body = rect_d(110, 64, 36, 96, 10)
    head = smooth([(106, 74, 0), (106, 46), (115, 26), (128, 20), (141, 26), (150, 46), (150, 74, 0)], t=.9)
    p.path(body, "#b8bec5")
    p.sheen(body, 115, 121, opacity=.5)
    p.path(head, "#c9ced4")
    grille(p, head, (106, 20, 150, 74), "mesh", "#6d747c", 4.5, 1.2)
    p.path(head, "none", line=outline("#c9ced4"))
    p.rect(104, 70, 48, 8, "#8d949c", r=3)
    p.stroke(seg(86, 114, 112, 96) + seg(86, 122, 112, 140) + seg(170, 114, 144, 96) + seg(170, 122, 144, 140), "#b8323a", 2.2)
    p.tube(arc_d(128, 118, 44, 13, 0, 180), ring, 6)
    p.tube(smooth([(128, 131), (128, 146)], closed=False), ring, 7)
    p.tube(smooth([(84, 120), (90, 146), (128, 150), (166, 146), (172, 120)], closed=False, t=.6), ring, 4)


@A("headphones", "Headphones", word="headphones", note="over-ear headphones, front view")
def headphones(p):
    c = "#2f3136"
    p.shadow(128, 150, h=10)
    band = arc_d(128, 128, 84, 98, 182, 358)
    p.tube(band, c, 14)
    p.path(arc_d(128, 128, 84, 98, 230, 310), "none", line="#6a6d74", width=3)
    p.tube(arc_d(128, 128, 76, 90, 205, 335), "#8a5a3a", 6, width=1.8)
    for cx, s in ((50, 1), (206, -1)):
        p.rect(cx - 6, 116, 12, 38, SILVER, r=3, width=2)
        p.path(rect_d(cx - 18, 146, 36, 78, 16), c)
        p.path(rect_d(cx - 18 + (14 if s > 0 else 0), 150, 22, 70, 10), "#4a4c52")
        p.stroke(seg(cx - 10 * s, 160, cx - 10 * s, 210), "#6a6d74", 3, .8)
    p.oval(40, 184, 3, 22, WHITE, line=False, opacity=.3)


@A("megaphone", "Megaphone", note="battery loudhailer with a pistol grip, its bell turned to the viewer")
def megaphone(p):
    w = "#f2f2ef"
    p.shadow(128, 170, h=12)
    p.path(smooth([(116, 150, 0), (112, 200), (120, 222), (140, 222), (142, 200), (136, 150, 0)], t=.7), "#33353a")
    p.path(smooth([(126, 176), (110, 178), (108, 192), (118, 190)], closed=False), "none", line="#33353a", width=4)
    p.rect(60, 112, 60, 46, w, r=10)
    p.rect(30, 118, 34, 34, "#d8453a", r=8)
    p.rect(26, 122, 10, 26, "#33353a", r=4)
    bell = smooth([(110, 112, 0), (200, 44), (216, 70), (226, 136), (212, 200), (200, 226), (110, 158, 0)], t=.5)
    p.path(bell, w)
    with p.clip(bell):
        p.path(poly([(110, 136), (240, 120), (240, 240), (110, 240)]), shade(w, -.12), line=False)
        p.rect(140, 30, 14, 220, "#d8453a", line=False)
    p.path(bell, "none", line=outline(w))
    p.oval(206, 135, 24, 90, shade(w, -.05))
    p.oval(209, 135, 18, 76, "#2c2d32", line=False)
    grille(p, oval_d(209, 135, 18, 76), (190, 59, 227, 211), "dots", "#4a4c52", 6, 2.6,
           inside=lambda u, v: ((u - 209) / 19) ** 2 + ((v - 135) / 77) ** 2 < 1)


def crt_d(x, y, w, h, bulge=6):
    """a CRT face: a rounded rectangle whose sides bow outward"""
    b = bulge
    return smooth([(x + 8, y), (x + w / 2, y - b * .6), (x + w - 8, y), (x + w + b * .3, y + 8 - b * .2),
                   (x + w + b * .6, y + h / 2), (x + w + b * .3, y + h - 8 + b * .2), (x + w - 8, y + h), (x + w / 2, y + h + b * .6),
                   (x + 8, y + h), (x - b * .3, y + h - 8 + b * .2), (x - b * .6, y + h / 2), (x - b * .3, y + 8 - b * .2)], t=.9)


@A("crt-tv", "CRT television", word="television", note="1960s-80s set: a deep box, bowed screen, knobs, rabbit-ear aerial")
def crt_tv(p):
    w = "#8a5530"
    p.shadow(128, 210, h=12)
    for a, b in (((132, 58), (84, 10)), ((140, 58), (196, 16))):
        antenna(p, *a, *b, 4, CHROME, 3)
    p.oval(136, 60, 18, 6, "#2c2d32")
    p.rect(118, 56, 36, 8, "#2c2d32", r=3)
    for x in (44, 196):
        p.poly([(x - 4, 212), (x + 4, 212), (x + 8 + (x - 120) * .05, 232), (x + (x - 120) * .05, 232)], "#2c2d32")
    fd, td, sd = p.box(22, 64, 196, 150, 18, 14, w, top=shade(w, .2), side=shade(w, -.25))
    grain(p, fd, 22, 64, 218, 214, shade(w, -.3), 3, 3)
    p.rect(32, 74, 134, 128, "#2c2d32", r=14)
    d = crt_d(42, 86, 114, 104, 8)
    screen(p, d, (36, 80, 162, 196), "landscape")
    with p.clip(d):
        p.path(d, "#cfe6f2", line=False, opacity=.12)
    p.path(d, "none", line="#1a1b1e", width=2.4)
    # the control panel: two channel knobs, a speaker grille
    p.rect(172, 74, 38, 128, shade(w, -.1), r=4, width=2)
    knob(p, 191, 98, 12, "#2c2d32", -20, ridges=12)
    knob(p, 191, 130, 9, "#2c2d32", 40, ridges=10)
    gr = rect_d(178, 150, 26, 44, 3)
    grille(p, gr, (178, 150, 204, 194), "slots", "#2c2d32", 5, 2.4, base=shade(w, -.25))


@A("flat-tv", "Flat-screen TV", "items/modern/electronics/television", "television", "thin wide screen on a pedestal (2000s-)")
def flat_tv(p):
    p.shadow(128, 120, h=8)
    p.path(smooth([(70, 232, 0), (78, 222), (178, 222), (186, 232, 0)], t=.5), "#2c2d32")
    p.poly([(116, 202), (140, 202), (136, 224), (120, 224)], "#3a3b40")
    device_screen(p, 8, 52, 240, 150, "landscape", 4, "#1f2024", 6, sr=1)
    led(p, 128, 199, 1.4, RED)


@A("remote-control", "Remote control", word="remote control", note="TV remote: power key, number pad, arrow ring")
def remote_control(p):
    c = "#2f3136"
    p.shadow(128, 90)
    with rot(p, 128, 130, 14):
        body = smooth([(100, 30), (156, 30), (160, 120), (158, 222), (98, 222), (96, 120)], t=.25)
        p.path(rect_d(98, 24, 60, 204, 16), c)
        with p.clip(rect_d(98, 24, 60, 204, 16)):
            p.rect(146, 20, 20, 214, shade(c, -.3), line=False)
            p.rect(100, 24, 6, 210, shade(c, .3), line=False, opacity=.6)
        p.rect(110, 20, 36, 8, "#5a1e26", r=3, width=1.6)
        p.circle(114, 44, 6, RED, width=1.6)
        keys(p, 108, 58, 3, 4, 12, 8, 4, 5, "#c9ced4", r=3)
        p.circle(128, 136, 18, "#55585e")
        p.circle(128, 136, 8, "#8d949c", width=1.6)
        for a in range(4):
            x, y = 128 + 13 * math.sin(math.pi / 2 * a), 136 - 13 * math.cos(math.pi / 2 * a)
            p.path(regular_d(x, y, 3.2, 3, a * 90), "#c9ced4", line=False)
        keys(p, 108, 166, 2, 3, 16, 10, 8, 6, "#55585e", r=4)
        keys(p, 108, 208, 4, 1, 7, 6, 2.7, 0, "#5ebf6a", r=2, light=False)


def vhs(p, x, y, w):
    """a VHS cassette lying flat seen from the front edge: black shell, the label window, two reels behind smoke glass"""
    h = w * .56
    p.rect(x, y, w, h, "#232428", r=4)
    p.rect(x + w * .08, y + h * .14, w * .84, h * .42, "#f2efe6", r=2, width=1.8)
    p.rect(x + w * .08, y + h * .14, w * .84, h * .1, "#d24a3c", r=1, line=False)
    win = rect_d(x + w * .25, y + h * .64, w * .5, h * .24, 3)
    p.path(win, "#3a3c42", width=1.6)
    with p.clip(win):
        for cx in (x + w * .36, x + w * .64):
            p.circle(cx, y + h * .76, h * .2, "#5a3a2a", line=False)
            p.circle(cx, y + h * .76, h * .07, WHITE, line=False)


@A("video-recorder", "Video recorder", word="video", note="VHS deck with a tape in front of its slot (1980s-90s)")
def video_recorder(p):
    c = "#3a3c42"
    p.shadow(128, 220, h=12)
    fd, td, sd = p.box(14, 112, 212, 62, 16, 22, c, top=shade(c, .2), side=shade(c, -.3))
    p.rect(26, 122, 92, 28, "#222327", r=3, width=2)
    p.rect(30, 128, 84, 6, "#2e2f34", r=1, line=False)
    p.stroke(seg(34, 131, 110, 131), "#55585e", 1.6)
    d = rect_d(132, 122, 58, 22, 3)
    p.path(d, "#1b2a24")
    p.stroke(seg(138, 130, 168, 130) + seg(138, 137, 158, 137), "#6fe08a", 2.6, .9)
    keys(p, 132, 152, 5, 1, 10, 8, 3, 0, SILVER, r=2)
    keys(p, 26, 158, 2, 1, 14, 8, 4, 0, "#55585e", r=2)
    led(p, 204, 132, 3, RED)
    for x in (24, 210):
        p.rect(x, 174, 12, 6, "#222", r=2, line=False)
    vhs(p, 20, 186, 82)


@A("games-console", "Games console", word="video game", note="console box with its gamepad")
def games_console(p):
    c = "#2c2e34"
    p.shadow(128, 224, h=12)
    fd, td, sd = rbox(p, 30, 108, 180, 40, 20, 34, c, r=6, top=shade(c, .18), side=shade(c, -.25))
    p.stroke(seg(44, 128, 150, 128), "#4a4d55", 2)
    led(p, 194, 124, 3, "#4aa3df")
    p.rect(160, 120, 24, 8, "#1b1c20", r=2, line=False)
    cable(p, [(118, 148), (110, 170), (80, 176), (62, 190)], "#1e1f23", 4)
    # the gamepad in front
    pad = "#e8e9ec"
    gp = smooth([(70, 186), (100, 178), (156, 178), (186, 186), (206, 216), (198, 234), (176, 232), (160, 214), (96, 214), (80, 232),
                 (58, 234), (50, 216)], t=.8)
    p.path(gp, pad)
    with p.clip(gp):
        p.path(smooth([(40, 222), (128, 206), (220, 222), (220, 240), (40, 240)]), shade(pad, -.15), line=False)
    p.path(gp, "none", line=outline(pad))
    p.path(rect_d(74, 190, 6, 18, 1) + rect_d(68, 196, 18, 6, 1), "#3a3c42", line=False)
    for (x, y, col) in ((176, 190, "#8d949c"), (186, 198, "#55585e"), (166, 198, "#55585e"), (176, 206, "#8d949c")):
        p.circle(x, y, 4, col, width=1.4)
    for x in (108, 148):
        p.circle(x, 204, 7, "#3a3c42", width=1.6)
        p.circle(x, 203, 4, "#55585e", line=False)


@A("handheld-console", "Handheld game console", word="video game", note="handheld held sideways: wide screen, cross pad, four buttons")
def handheld_console(p):
    c = "#2f9a94"
    p.shadow(128, 200, y=228, h=8)
    with p.group("translate(0,36)"):
        body = smooth([(40, 84), (216, 84), (238, 110), (242, 168), (226, 186), (190, 178), (66, 178), (30, 186), (14, 168), (18, 110)], t=.7)
        p.path(body, c)
        with p.clip(body):
            p.path(smooth([(0, 160), (128, 168), (256, 160), (256, 200), (0, 200)]), shade(c, -.25), line=False)
            p.rect(0, 84, 256, 8, shade(c, .3), line=False, opacity=.6)
        p.path(body, "none", line=outline(c))
        device_screen(p, 74, 92, 108, 74, "landscape", 5, "#22252b", 6, sr=1)
        p.path(rect_d(38, 112, 10, 32, 2) + rect_d(27, 123, 32, 10, 2), "#25272c")
        for (x, y, col) in ((212, 112, "#d8453a"), (224, 126, "#d8453a"), (200, 126, "#d8453a"), (212, 140, "#d8453a")):
            p.circle(x, y, 6.5, col, width=1.8)
        p.circle(44, 158, 8, "#25272c", width=2)
        p.circle(212, 160, 8, "#25272c", width=2)
        p.rect(108, 170, 14, 5, "#25272c", r=2.5, line=False)
        p.rect(134, 170, 14, 5, "#25272c", r=2.5, line=False)


@A("mainframe", "Mainframe computer", word="computer", note="1960s-70s room computer: tape-drive cabinets and a light panel")
def mainframe(p):
    p.shadow(128, 248, h=12)
    cab, trim = "#dcd6c6", "#3f6c9e"
    # three tall cabinets, each front-on, a little depth on the right one
    p.box(166, 40, 76, 192, 8, 6, cab, side=shade(cab, -.25))
    for x0 in (14, 90, 166):
        p.rect(x0, 40, 76, 192, cab)
        p.rect(x0, 40, 76, 14, trim)
    # two tape drives: reels behind glass
    for x0 in (14, 166):
        win = rect_d(x0 + 8, 62, 60, 92, 4)
        p.path(win, "#2b2f36")
        reel(p, x0 + 38, 84, 18, SILVER, 14, "#6a4430")
        reel(p, x0 + 38, 130, 18, SILVER, 9, "#6a4430")
        glare(p, win, (x0 + 8, 62, x0 + 68, 154), .15)
        p.path(win, "none", line=outline(cab), width=2.4)
        p.rect(x0 + 10, 166, 56, 18, shade(cab, -.12), r=2, width=2)
        p.stroke(" ".join(seg(x0 + 10, y, x0 + 66, y) for y in (196, 204, 212, 220)), shade(cab, -.3), 2)
    # the console: rows of lamps and switches
    panel = rect_d(98, 62, 60, 80, 3)
    p.path(panel, "#2c3038")
    cols = ["#f2b134", "#e0574a", "#ece7d8", "#5cbf6a"]
    for j in range(5):
        for i in range(5):
            p.circle(108 + i * 10, 72 + j * 11, 2.6, cols[(i * 3 + j * 2) % 4] if (i + j) % 3 else "#55585e", line=False)
    keys(p, 100, 150, 6, 1, 6, 14, 3.6, 0, "#e0574a", r=1.5, light=False)
    keys(p, 100, 170, 6, 1, 6, 14, 3.6, 0, "#ece7d8", r=1.5, light=False)
    p.rect(98, 196, 60, 30, shade(cab, -.1), r=2, width=2)


def monitor_crt(p, x, y, w, h, c, kind="grey", depth=28, stand=True):
    """a boxy CRT monitor seen front-on with its deep back showing at the top right"""
    D = depth
    back = rpoly_d([(x + 10, y + 4), (x + w * .22, y - D * .42), (x + w + D * .5, y - D * .32), (x + w + D * .72, y + h * .14),
                    (x + w + D * .72, y + h * .62), (x + w - 4, y + h - 10)], 10)
    p.path(back, shade(c, -.22))
    p.path(rpoly_d([(x + 10, y + 4), (x + w * .22, y - D * .42), (x + w + D * .5, y - D * .32), (x + w - 4, y + 6)], 8), shade(c, -.08))
    if stand:
        p.path(smooth([(x + w * .3, y + h + 12, 0), (x + w * .36, y + h), (x + w * .64, y + h), (x + w * .7, y + h + 12, 0)], t=.6), shade(c, -.15))
    fr = rect_d(x, y, w, h, 8)
    p.path(fr, c)
    d = crt_d(x + w * .11, y + h * .1, w * .78, h * .72, 5)
    p.path(rect_d(x + w * .07, y + h * .06, w * .86, h * .8, 6), shade(c, -.25), width=2)
    screen(p, d, (x + w * .08, y + h * .06, x + w * .92, y + h * .86), kind)
    p.path(d, "none", line="#22252b", width=2.2)
    led(p, x + w * .88, y + h * .93, 2.2, GREEN_LED)
    return fr


@A("home-computer", "Home computer (1980s)", word="computer", note="the computer inside a wedge keyboard, a small monitor on it")
def home_computer(p):
    p.shadow(128, 236, h=12)
    c = "#4a4846"
    monitor_crt(p, 58, 46, 128, 104, BEIGE, "green", 30)
    # the wedge: thick back, keys on the slope, a stripe
    wedge = rpoly_d([(18, 226), (238, 226), (232, 166), (24, 166)], 6)
    p.path(rpoly_d([(18, 226), (238, 226), (238, 212), (18, 212)], 4), shade(c, -.25))
    p.path(rpoly_d([(18, 216), (238, 216), (230, 160), (26, 160)], 6), c)
    p.rect(26, 160, 204, 8, shade(c, .2), r=3, width=2)
    with p.group("matrix(1,0,-0.12,1,24,0)"):
        keys(p, 40, 174, 13, 3, 11, 8, 3.4, 3, "#3a3836", r=2, line=True)
        keys(p, 68, 207, 1, 1, 100, 6, 0, 0, "#3a3836", r=2)
        p.rect(204, 174, 20, 8, "#d2a24a", r=2, width=1.6)
    p.rect(196, 162, 24, 4, "#d2a24a", line=False)
    led(p, 186, 164, 2, RED)


@A("desktop-computer", "Desktop computer", "items/modern/electronics/desktop-computer", "computer", "tower, flat monitor, keyboard and mouse (2000s-)")
def desktop_computer(p):
    p.shadow(128, 248, h=12)
    t = "#2f3136"
    # tower on the right
    fd, td, sd = p.box(180, 86, 46, 144, 16, 10, t, side=shade(t, -.3))
    p.rect(186, 96, 34, 12, "#1f2024", r=2, width=1.6)
    p.rect(186, 114, 34, 12, "#1f2024", r=2, width=1.6)
    p.circle(203, 146, 6, "#3a3c42", width=1.6)
    led(p, 203, 146, 2, "#4aa3df")
    grille(p, rect_d(188, 170, 30, 50, 3), (188, 170, 218, 220), "slots", "#1b1c20", 5, 2)
    # flat monitor on a stand
    p.poly([(84, 172), (102, 172), (106, 196), (80, 196)], "#3a3b40")
    p.path(rect_d(62, 192, 62, 8, 4), "#2c2d32")
    device_screen(p, 14, 52, 158, 112, "grey", 4, "#1f2024", 6, sr=1)
    # keyboard and mouse
    p.path(rpoly_d([(14, 230), (150, 230), (144, 206), (22, 206)], 4), "#d8dbe0")
    with p.group("matrix(1,0,-0.25,1,54,0)"):
        keys(p, 24, 210, 12, 2, 8, 5, 2.4, 2.4, "#f4f5f7", r=1.4, light=False, width=1.2)
        keys(p, 40, 224, 1, 1, 60, 3, 0, 0, "#f4f5f7", r=1, light=False, width=1.2)
    p.path(oval_d(166, 222, 10, 7), "#d8dbe0")
    p.stroke(seg(166, 215, 166, 221), shade("#d8dbe0", -.4), 1.4)


@A("crt-monitor", "CRT monitor", word="monitor", note="1990s beige monitor: deep back, bowed glass, swivel foot")
def crt_monitor(p):
    p.shadow(128, 190, h=12)
    p.oval(122, 222, 56, 9, shade(BEIGE, -.2))
    monitor_crt(p, 30, 46, 168, 148, BEIGE, "blue", 40)
    keys(p, 54, 182, 3, 1, 10, 6, 4, 0, shade(BEIGE, -.15), r=2, light=False, width=1.4)


@A("laptop", "Laptop", "items/modern/electronics/laptop", "laptop", "open laptop seen from the front and a little above")
def laptop(p):
    c = "#b9c0c9"
    p.shadow(128, 236, h=12)
    p.path(rect_d(30, 30, 196, 132, 8), "#2a2c31")
    device_screen(p, 30, 30, 196, 132, "landscape", 8, None, 9, sr=1)
    p.circle(128, 35, 1.8, "#555", line=False)
    base = rpoly_d([(30, 162), (226, 162), (248, 222), (8, 222)], 5)
    p.path(rpoly_d([(8, 220), (248, 220), (246, 230), (10, 230)], 4), shade(c, -.25))
    p.path(base, c)
    with p.group("matrix(1,0,-0.36,1,62,0)"):
        pass
    # keys rows narrowing toward the back (each row its own shear-free strip)
    for j, (y, x0, x1) in enumerate(((168, 42, 214), (178, 38, 218), (188, 34, 222), (198, 30, 226))):
        n = 13
        kw = (x1 - x0 - (n - 1) * 3) / n
        keys(p, x0, y, n, 1, kw, 7, 3, 0, "#33363c", r=1.5, light=False, width=1.2)
    p.rect(98, 207, 60, 12, shade(c, -.1), r=3, width=1.6)


@A("tablet", "Tablet", word="tablet", note="tablet computer turned sideways, its pen beside it")
def tablet(p):
    p.shadow(128, 210, h=10)
    with rot(p, 128, 128, -4):
        p.path(rect_d(18, 58, 220, 152, 14), "#2a2c31")
        device_screen(p, 18, 58, 220, 152, "photo", 14, None, 9, sr=5)
        p.circle(128, 63, 1.8, "#555", line=False)
    rod(p, (60, 228), (210, 220), 7, "#e4e6ea")
    p.path(poly([(210, 216.5), (224, 219.5), (210, 223.5)]), "#8d949c", width=1.6)


@A("keyboard", "Keyboard", word="keyboard", note="computer keyboard seen a little from above")
def keyboard(p):
    c = "#d8dbe0"
    p.shadow(128, 240, y=206, h=12)
    p.path(rpoly_d([(6, 196), (250, 196), (250, 206), (6, 206)], 5), shade(c, -.28))
    p.path(rpoly_d([(6, 198), (250, 198), (236, 96), (20, 96)], 7), c)
    cable(p, [(128, 98), (132, 70), (150, 50), (178, 44)], "#3a3c42", 5)
    rows = [(104, 17), (124, 14), (144, 14), (164, 13), (184, 0)]
    for j, (y, n) in enumerate(rows[:4]):
        k = (y - 96) / 102
        x0, x1 = 20 - 14 * k + 8, 236 + 14 * k - 54
        h = 14 + 2 * k
        kw = (x1 - x0 - (n - 1) * 3) / n
        keys(p, x0, y - 2, n, 1, kw, h, 3, 0, "#f6f7f9", r=2.5, light=True, width=1.4)
    # space row: modifiers and a long space bar, the numeric block on the right
    keys(p, 12, 183, 3, 1, 16, 15, 3, 0, "#f6f7f9", r=2.5, width=1.4)
    keys(p, 66, 183, 1, 1, 104, 15, 0, 0, "#f6f7f9", r=2.5, width=1.4)
    keys(p, 174, 183, 2, 1, 14, 15, 3, 0, "#f6f7f9", r=2.5, width=1.4)
    keys(p, 198, 106, 3, 5, 10.5, 12.6, 2.4, 3, "#e2e5ea", r=2.5, width=1.4)
    for x in (204, 216):
        led(p, x, 101, 1.4, GREEN_LED)


@A("mouse", "Computer mouse", note="two-button mouse with a scroll wheel and its cable")
def mouse(p):
    c = "#e9ebee"
    p.shadow(132, 120, h=10)
    cable(p, [(128, 66), (126, 40), (146, 20), (188, 22), (210, 46), (200, 76)], "#3a3c42", 5)
    body = smooth([(128, 62), (162, 74), (176, 130), (168, 196), (128, 222), (88, 196), (80, 130), (94, 74)], t=.95)
    p.path(body, c)
    with p.clip(body):
        p.path(smooth([(150, 60), (190, 120), (180, 230), (140, 232), (166, 170), (164, 110)]), shade(c, -.16), line=False)
        p.path(oval_d(104, 120, 8, 26, -8), WHITE, line=False, opacity=.6)
    p.path(body, "none", line=outline(c))
    p.stroke(seg(128, 64, 128, 128) + smooth([(84, 128), (128, 136), (172, 128)], closed=False), shade(c, -.4), 2.2)
    p.path(rect_d(122, 82, 12, 26, 6), "#55585e")
    p.stroke(" ".join(seg(124, y, 132, y) for y in (88, 94, 100)), "#8d949c", 1.4)


@A("floppy-disk", "Floppy disk", note="3.5-inch disk: sliding metal shutter, plain label")
def floppy_disk(p):
    c = "#2f3c58"
    p.shadow(128, 200, h=8, y=238)
    d = rpoly_d([(30, 22), (216, 22), (230, 36), (230, 226), (30, 226)], [6, 3, 3, 6, 6])
    p.path(d, c)
    # the shutter with its window, the hub notch area, the label
    p.path(rect_d(78, 22, 104, 74, 2), SILVER)
    p.sheen(rect_d(78, 22, 104, 74, 2), 86, 96, opacity=.6)
    p.path(rect_d(134, 32, 24, 54, 2), "#20283a")
    lab = rect_d(50, 118, 160, 108, (4, 4, 0, 0))
    p.path(lab, "#f4f1ea")
    with p.clip(lab):
        p.rect(50, 118, 160, 14, "#e0574a", line=False)
        p.stroke(" ".join(seg(62, y, 198, y) for y in (150, 170, 190, 210)), "#c9c3b4", 1.6)
    p.rect(206, 202, 14, 14, "#20283a", r=2, width=1.6)
    p.rect(40, 202, 10, 14, "#20283a", r=2, width=1.6)


@A("usb-stick", "USB stick", word="USB stick", note="memory stick with its metal plug and a key loop")
def usb_stick(p):
    p.shadow(128, 200, h=8, y=226)
    with p.group("translate(4,68) rotate(90 128 130)"):
        p.path(rect_d(108, 26, 40, 48, 2), CHROME)
        p.sheen(rect_d(108, 26, 40, 48, 2), 112, 118, opacity=.6)
        p.path(rect_d(118, 38, 8, 8, 1) + rect_d(130, 38, 8, 8, 1), "#3a3c42", line=False)
        red = "#e0574a"
        body = rect_d(100, 70, 56, 150, 12) + " " + oval_d(128, 206, 6, 6)
        eo(p, body, red)
        with p.clip(rect_d(100, 70, 56, 150, 12)):
            p.rect(140, 60, 20, 170, shade(red, -.2), line=False)
            p.rect(104, 60, 7, 170, shade(red, .35), line=False, opacity=.7)
        p.circle(128, 206, 6, "none", line=outline(red), width=2.4)
        p.path(rect_d(100, 70, 56, 150, 12), "none", line=outline(red))
        p.rect(112, 100, 32, 70, shade(red, -.12), r=6, width=2)
        led(p, 128, 186, 3, GREEN_LED)
        # a split key ring through the hole
        p.stroke(arc_d(128, 224, 16, 16, -60, 255), "#55585e", 5.4)
        p.stroke(arc_d(128, 224, 16, 16, -60, 255), CHROME, 3)
        p.stroke(arc_d(128, 224, 13, 13, 230, 290), CHROME, 2.4)


@A("hard-disk", "Hard disk", word="hard disk", note="opened drive: platter, read arm, cast case")
def hard_disk(p):
    c = "#a9b0b8"
    p.shadow(128, 210, h=10)
    fd, td, whole = soft_box(p, 34, 54, 172, 168, 14, 10, c, r=10)
    p.path(rect_d(42, 62, 156, 152, 8), shade(c, -.1), width=2)
    p.circle(118, 120, 62, "#d7dde4", line="#6f7b88")
    with p.clip(oval_d(118, 120, 62, 62)):
        p.path(poly([(118, 120), (40, 30), (90, 20)]), WHITE, line=False, opacity=.5)
        p.path(poly([(118, 120), (200, 200), (220, 160)]), "#f2c8e0", line=False, opacity=.35)
    p.stroke(oval_d(118, 120, 46, 46) + oval_d(118, 120, 30, 30), "#b8c0ca", 1.2)
    p.circle(118, 120, 16, SILVER, width=2)
    p.path(" ".join(oval_d(118 + 10 * math.cos(a * math.pi / 3), 120 + 10 * math.sin(a * math.pi / 3), 1.6, 1.6) for a in range(6)), "#55585e", line=False)
    # the actuator arm swinging over the platter from its pivot at the lower right
    p.path(smooth([(170, 186, 0), (190, 168), (198, 192), (184, 206, 0)], t=.8), "#3a3c42")
    p.circle(178, 186, 10, "#8d949c", width=2)
    p.path(poly([(174, 180), (136, 112), (130, 116), (170, 190)]), "#c9ced4")
    p.rect(126, 106, 10, 8, "#3a3c42", r=2, width=1.4)
    for x, y in ((48, 68), (192, 68), (48, 208), (192, 208), (118, 208)):
        p.circle(x, y, 3.4, "#6f7780", width=1.4)
    p.rect(60, 196, 34, 12, "#2e7d4a", r=2, width=1.6)


@A("printer", "Printer", "items/modern/electronics/printer", "printer", "inkjet printer, paper in and out")
def printer(p):
    c = "#e9ebee"
    p.shadow(128, 236, h=12)
    p.path(poly([(70, 108), (178, 108), (170, 30), (78, 30)]), WHITE, line="#9aa2ab")
    p.path(poly([(64, 112), (184, 112), (180, 80), (68, 80)]), "#3a3c42")
    fd, td, sd = rbox(p, 16, 120, 206, 86, 20, 26, c, r=10, top=shade(c, .3), side=shade(c, -.2))
    p.rect(40, 150, 160, 14, "#2c2e34", r=3)
    p.rect(28, 182, 184, 26, shade(c, -.12), r=5)
    p.path(poly([(62, 166), (182, 166), (196, 216), (48, 216)]), WHITE, line="#9aa2ab")
    with p.clip(poly([(62, 166), (182, 166), (196, 216), (48, 216)])):
        p.stroke(" ".join(seg(70 + 0 * y, y, 172 + .26 * (y - 166), y) for y in (176, 184, 192)), "#c9cfd6", 2.2)
        p.rect(130, 196, 40, 14, "#9fd0ee", line=False)
    p.rect(166, 130, 36, 12, "#273038", r=2, width=1.6)
    led(p, 154, 136, 2.6, GREEN_LED)


@A("router", "Router", word="router", note="wireless router: low box, three aerials, a row of lights")
def router(p):
    c = "#2c2e34"
    p.shadow(128, 220, h=12)
    for x, a in ((52, -6), (128, 0), (204, 6)):
        p.path(capsule_d((x, 146), (x + a * 5.5, 40), 13, 11), "#3a3c42")
        p.stroke(seg(x - 2, 136, x + a * 5.5 - 2, 50), "#6a6d74", 2, .8)
    fd, td, sd = rbox(p, 20, 150, 204, 50, 14, 22, c, r=10, top=shade(c, .15), side=shade(c, -.25))
    p.stroke(seg(30, 156, 214, 156), shade(c, .25), 2, .7)
    for i in range(7):
        led(p, 58 + i * 20, 178, 3.2, GREEN_LED if i != 2 else "#4aa3df")


@A("smartwatch", "Smartwatch", word="smartwatch", note="square watch screen with soft rings, a crown, a band")
def smartwatch(p):
    st, case = "#4a4f57", "#c9ced4"
    p.shadow(128, 90, h=8)
    # plain strap: upper end with a square buckle, lower end with holes
    p.path(rect_d(104, 18, 48, 70, 6), st)
    p.path(rect_d(104, 166, 48, 64, (0, 0, 10, 10)), st)
    p.path(rect_d(98, 24, 60, 18, 3) + " " + rect_d(104, 29, 48, 8, 1), SILVER, width=2.4)
    p.stroke(" ".join(oval_d(128, y, 2.4, 2.4) for y in (190, 202, 214)), shade(st, -.45), 2)
    # lugs and the square case, two flat push-buttons on the right
    for y in (70, 176):
        p.rect(100, y, 56, 14, shade(case, -.15), r=2)
    p.rect(176, 98, 7, 22, "#8d949c", r=1.5, width=1.8)
    p.rect(176, 132, 7, 22, "#8d949c", r=1.5, width=1.8)
    p.path(rect_d(78, 80, 100, 100, 12), case)
    p.sheen(rect_d(78, 80, 100, 100, 12), 84, 90, opacity=.5)
    d = rect_d(88, 90, 80, 80, 6)
    p.path(d, "#16181c")
    # an abstract dial: twelve ticks, two time bars, one small seconds bar
    cx, cy = 128, 130
    ticks = []
    for i in range(12):
        a = math.radians(30 * i)
        r0 = 28 if i % 3 else 24
        ticks.append(seg(cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + 34 * math.sin(a), cy - 34 * math.cos(a)))
    p.stroke(" ".join(ticks), "#c9d3de", 2.2)
    p.stroke(seg(cx, cy, cx + 13, cy - 13), WHITE, 4.5)
    p.stroke(seg(cx, cy, cx - 6, cy - 22), WHITE, 3.5)
    p.stroke(seg(cx, cy + 6, cx + 4, cy - 24 + 48), "#e0574a", 1.6)
    p.circle(cx, cy, 3.5, "#e0574a", line=False)
    glare(p, d, (88, 90, 168, 170), .1)


@A("robot", "Robot", word="robot", note="toy-like robot: box head, round eyes, claw hands")
def robot(p):
    m, d = "#b9c3cd", "#7d8894"
    p.shadow(128, 150, h=12)
    antenna(p, 128, 38, 128, 12, 4, "#8d949c", 1)
    p.circle(128, 12, 6, RED, width=2)
    # legs and feet
    for x in (104, 152):
        p.rect(x - 9, 168, 18, 44, d)
        p.stroke(" ".join(seg(x - 9, y, x + 9, y) for y in (180, 192)), shade(d, -.4), 2)
        p.path(rect_d(x - 18, 210, 36, 20, (8, 8, 3, 3)), "#55606c")
    # arms with claw hands
    for s in (-1, 1):
        x = 128 + s * 62
        p.tube(smooth([(128 + s * 44, 104), (x, 110), (x + s * 4, 150)], closed=False), d, 12)
        p.circle(128 + s * 46, 104, 8, "#55606c")
        for k in (-1, 1):
            p.path(smooth([(x + s * 4, 150), (x + s * 4 + k * 12, 160), (x + s * 4 + k * 8, 176, 0), (x + s * 4 + k * 3, 162)], t=.6),
                   "#55606c", width=2.4)
    # body with a chest panel
    body = rect_d(82, 90, 92, 82, 8)
    p.path(body, m)
    p.sheen(body, 88, 96, opacity=.45)
    p.rect(96, 104, 64, 40, "#2c3038", r=4)
    for i, col in enumerate(("#f2b134", "#5cbf6a", "#e0574a")):
        led(p, 108 + i * 14, 116, 4, col)
    p.stroke(seg(104, 132, 150, 132), "#4aa3df", 3)
    knob(p, 108, 158, 6, "#55606c", 30)
    knob(p, 148, 158, 6, "#55606c", -40)
    # neck and head
    p.rect(118, 80, 20, 12, d)
    head = rect_d(86, 36, 84, 50, 10)
    p.path(head, m)
    p.sheen(head, 92, 100, opacity=.45)
    for x in (110, 146):
        p.circle(x, 58, 11, "#2c3038")
        p.circle(x, 58, 6, "#7ad3f2", line=False)
        p.circle(x - 2, 56, 2, WHITE, line=False)
    p.rect(110, 74, 36, 5, "#2c3038", r=2, line=False)
    for x in (80, 176):
        p.rect(x - 4, 50, 8, 18, d, r=2)


@A("box-camera", "Box camera", word="camera", note="early 1900s box: a simple lens, a winding knob, a carry strap")
def box_camera(p):
    c = "#2a2826"
    p.shadow(128, 190, h=12)
    p.tube(smooth([(98, 66), (110, 40), (146, 40), (158, 66)], closed=False, t=.5), "#5a3e2a", 8)
    fd, td, sd = p.box(54, 68, 120, 150, 34, 24, c, top=shade(c, .2), side=shade(c, .08))
    with p.clip(fd):
        speckle(p, fd, (54, 68, 174, 218), 40, 1.6, shade(c, .15), seed=4)
    lens(p, 114, 150, 30, "#3a3836", rings=1)
    p.rect(66, 80, 22, 16, "#c9ced4", r=2, width=1.8)
    p.rect(70, 83, 14, 10, "#3a4a62", r=1, line=False)
    p.circle(194, 150, 9, CHROME, width=2)
    p.circle(194, 150, 4, shade(CHROME, -.3), line=False)
    p.rect(144, 196, 18, 8, CHROME, r=2, width=1.6)


@A("bellows-camera", "Plate camera", word="camera", note="field camera on a tripod: wooden back, pleated bellows, brass lens")
def bellows_camera(p):
    p.shadow(128, 180, h=12)
    # tripod
    leg = "#a8743e"
    for a, b in (((120, 120), (52, 232)), ((132, 120), (204, 232)), ((126, 120), (130, 224))):
        p.path(capsule_d(a, b, 9, 7), leg if b[0] != 130 else shade(leg, -.2))
    p.rect(92, 112, 72, 10, shade(leg, -.2))
    # the base board and rail
    p.path(poly([(48, 110), (206, 110), (214, 100), (56, 100)]), WOOD_L)
    p.rect(48, 106, 158, 6, WOOD)
    # the wooden back with its ground glass
    back = rect_d(42, 26, 40, 80, 3)
    p.path(back, WOOD)
    grain(p, back, 42, 26, 82, 106, shade(WOOD, -.3), 3, 1, vertical=True)
    p.rect(48, 32, 28, 68, "#d8dfe2", r=1, width=2)
    p.rect(40, 20, 44, 8, WOOD_D, r=2)
    # pleated bellows narrowing to the front standard
    bel = poly([(80, 32), (170, 54), (170, 92), (80, 102)])
    p.path(bel, "#2f2a28")
    with p.clip(bel):
        parts = []
        for i in range(9):
            x = 84 + i * 10
            parts.append(seg(x, 20, x + 5, 120))
        p.stroke(" ".join(parts), "#5a504a", 2.2)
        p.stroke(" ".join(seg(84 + i * 10 + 5, 20, 84 + i * 10 + 5, 120) for i in range(9)), "#1a1716", 2)
    p.path(bel, "none", line=outline("#2f2a28"))
    p.rect(166, 44, 18, 62, WOOD, r=2)
    # brass lens barrel facing right
    p.path(rect_d(184, 60, 24, 28, 3), BRASS)
    p.path(rect_d(206, 56, 10, 36, 3), shade(BRASS, -.1))
    p.oval(216, 74, 5, 16, "#2c3550")
    p.stroke(seg(190, 64, 202, 64), shade(BRASS, .45), 2.4, .8)


@A("slr-camera", "SLR camera", word="camera", note="film SLR: chrome top, prism hump, big lens")
def slr_camera(p):
    blk, top = "#2a2b2f", "#cfd4da"
    p.shadow(128, 210, h=12)
    with p.group("translate(0,32)"):
        p.path(rpoly_d([(40, 92), (216, 92), (218, 186), (38, 186)], 10), blk)
        with p.clip(rpoly_d([(40, 92), (216, 92), (218, 186), (38, 186)], 10)):
            speckle(p, rect_d(38, 108, 180, 80), (38, 108, 218, 186), 40, 1.4, "#3a3b40", seed=2)
            p.rect(30, 86, 200, 24, top, line=False)
        p.path(rpoly_d([(40, 92), (216, 92), (218, 186), (38, 186)], 10), "none", line=outline(blk))
        p.stroke(seg(36, 110, 220, 110), outline(top), 2.4)
        # prism hump
        p.path(poly([(98, 94), (106, 56), (150, 56), (158, 94)]), top)
        p.path(poly([(106, 58), (150, 58), (146, 70), (110, 70)]), shade(top, .3), line=False)
        p.rect(112, 76, 32, 12, "#2c3550", r=2, width=1.6)
        # dials on the top plate
        for x, r in ((62, 12), (186, 14)):
            p.path(rect_d(x - r, 76, 2 * r, 16, 3), shade(top, -.1))
            p.stroke(" ".join(seg(x - r + 3 + i * 4, 79, x - r + 3 + i * 4, 90) for i in range(int(r / 2))), shade(top, -.4), 1.2)
        p.tube(seg(204, 82, 210, 74), "#3a3c42", 4, width=1.4)
        # the lens
        p.circle(128, 146, 52, "#3a3b40")
        p.stroke(" ".join(seg(128 + 49 * math.cos(a * math.pi / 18), 146 + 49 * math.sin(a * math.pi / 18),
                              128 + 43 * math.cos(a * math.pi / 18), 146 + 43 * math.sin(a * math.pi / 18)) for a in range(36)), "#1c1d20", 1.6)
        lens(p, 128, 146, 42, "#2a2b2f", rings=2)
        p.circle(206, 120, 5, RED, width=1.6)


@A("instant-camera", "Instant camera", word="camera", note="instant camera pushing out a square print")
def instant_camera(p):
    top, base = "#c9ced4", "#3d6fb0"
    p.shadow(128, 210, h=12)
    for x in (52, 196):
        p.rect(x - 8, 220, 16, 10, "#2c2d32", r=2)
    # the body: grey upper block, mid-blue lower block sloping out at the front
    p.path(rpoly_d([(30, 136), (226, 136), (232, 222), (24, 222)], 10), base)
    with p.clip(rpoly_d([(30, 136), (226, 136), (232, 222), (24, 222)], 10)):
        p.rect(20, 136, 220, 8, shade(base, .25), line=False)
    p.path(rect_d(30, 34, 196, 104, (16, 16, 0, 0)), top)
    p.sheen(rect_d(30, 34, 196, 104, (16, 16, 0, 0)), 38, 48, opacity=.4)
    p.rect(46, 48, 44, 26, "#3a3c42", r=4)
    p.rect(50, 52, 36, 18, "#c9d7e6", r=2, line=False)
    p.rect(176, 48, 34, 20, "#2c3550", r=3)
    lens(p, 128, 118, 34, "#2c2d32", rings=1)
    p.circle(200, 112, 9, "#e0574a", width=2)
    # the front slot near the bottom, the print half out of it and tipped toward the viewer
    p.rect(60, 184, 136, 7, "#1a1b1e", r=3, line=False)
    pr = poly([(78, 188), (178, 188), (186, 228), (70, 228)])
    p.path(pr, WHITE, line="#8d949c")
    ph = poly([(84, 192), (172, 192), (178, 224), (78, 224)])
    screen(p, ph, (78, 192, 178, 224), "landscape", glare_=False)
    p.path(ph, "none", line="#a8adb3", width=1.4)


@A("digital-camera", "Digital camera", word="camera", note="pocket digital compact: flat silver body, small zoom lens, flash")
def digital_camera(p):
    s = "#c9ced4"
    p.shadow(128, 200, h=12)
    with p.group("translate(0,30)"):
        fd, td, sd = rbox(p, 34, 84, 180, 116, 16, 12, s, r=14)
        p.sheen(fd, 44, 56, opacity=.5)
        p.rect(34, 84, 30, 116, shade(s, -.12), r=(14, 0, 0, 14))
        p.path(rect_d(34, 84, 180, 116, 14), "none", line=outline(s))
        p.circle(150, 144, 40, shade(s, .2))
        p.circle(150, 144, 32, "#9aa1a9", width=2)
        lens(p, 150, 144, 26, "#2c2d32", rings=1)
        p.rect(64, 96, 34, 18, "#f4f0e0", r=3, width=1.8)
        p.stroke(" ".join(seg(68 + i * 5, 99, 68 + i * 5, 111) for i in range(6)), "#d6cfb6", 1.2)
        p.rect(168, 74, 26, 10, "#8d949c", r=4)
        led(p, 112, 102, 3, AMBER)


@A("video-camera", "Video camera", word="camera", note="shoulder camcorder in profile: lens and hood to the right, eyepiece at the back")
def video_camera(p):
    c = "#2f3136"
    p.shadow(128, 220, h=12)
    with p.group("translate(0,26)"):
        # body
        body = rpoly_d([(34, 112), (176, 106), (186, 118), (184, 196), (40, 200), (24, 180)], 10)
        p.path(body, c)
        with p.clip(body):
            p.rect(20, 176, 180, 30, shade(c, -.25), line=False)
            p.rect(20, 112, 180, 8, shade(c, .25), line=False, opacity=.7)
        p.path(body, "none", line=outline(c))
        p.rect(56, 132, 74, 40, shade(c, .12), r=4, width=2)
        p.rect(64, 140, 58, 24, shade(c, -.2), r=3, width=1.6)
        # handle with the microphone on the front
        p.tube(smooth([(56, 108), (62, 70), (150, 70), (160, 104)], closed=False, t=.4), shade(c, .1), 10)
        p.path(capsule_d((150, 62), (204, 62), 14, 14), "#3a3c42")
        grille(p, capsule_d((168, 62), (204, 62), 13, 13), (160, 54, 212, 70), "vslots", "#1e1f23", 3, 1.6)
        # lens barrel and hood
        p.rect(184, 126, 34, 56, "#3a3c42", r=4)
        p.stroke(" ".join(seg(190 + i * 4, 128, 190 + i * 4, 180) for i in range(6)), "#24252a", 1.4)
        p.path(poly([(216, 120), (244, 108), (244, 200), (216, 188)]), "#24252a")
        p.oval(244, 154, 6, 44, "#2c3550")
        # the eyepiece tube at the back left
        p.path(capsule_d((16, 104), (60, 104), 18, 18), "#3a3c42")
        p.oval(14, 104, 5, 11, "#1a1b1e")
        led(p, 170, 124, 3, RED)


@A("film-projector", "Film projector", word="projector", note="reel-to-reel cine projector, lens to the right")
def film_projector(p):
    g = "#5f7a6e"
    p.shadow(128, 200, h=12)
    # the two reel arms and reels
    p.tube(seg(96, 150, 72, 64), shade(g, -.2), 8)
    p.tube(seg(150, 150, 176, 82), shade(g, -.2), 8)
    reel(p, 70, 60, 46, SILVER, 38, "#3a2c24", holes=5)
    reel(p, 178, 84, 36, SILVER, 16, "#3a2c24", holes=5)
    # film running down into the gate
    p.stroke(seg(30, 72, 98, 168) + seg(212, 92, 160, 166), "#3a2c24", 2.4)
    # the body, its lamp house and the lens
    fd, td, sd = p.box(40, 150, 150, 70, 14, 12, g, side=shade(g, -.25))
    grille(p, rect_d(52, 162, 50, 46, 3), (52, 162, 102, 208), "slots", shade(g, -.45), 5, 2.4)
    p.rect(118, 164, 34, 34, shade(g, -.12), r=3, width=2)
    knob(p, 135, 181, 9, "#2c2d32", 40, ridges=10)
    p.path(rect_d(196, 168, 26, 26, 3), "#3a3c42")
    p.path(rect_d(220, 164, 12, 34, 3), "#2c2d32")
    p.oval(232, 181, 4, 14, "#c9e2ee")
    p.path(poly([(236, 172), (256, 160), (256, 202), (236, 190)]), "#fff6c4", line=False, opacity=.55)
    for x in (52, 172):
        p.rect(x, 220, 16, 10, "#2c2d32", r=2)


@A("webcam", "Webcam", word="webcam", note="small round camera on a monitor clip, its cable")
def webcam(p):
    c = "#2c2e34"
    p.shadow(128, 120, h=8)
    cable(p, [(140, 196), (170, 206), (200, 230), (236, 232)], "#3a3c42", 5)
    # the clip foot: a hinged L
    p.path(rpoly_d([(84, 178), (172, 178), (176, 196), (80, 196)], 6), "#3a3c42")
    p.path(rpoly_d([(92, 196), (164, 196), (156, 232), (100, 232)], 6), shade("#3a3c42", -.2))
    p.rect(118, 150, 20, 30, "#3a3c42", r=4)
    # the camera: a wide capsule with a lens and a light
    body = rect_d(46, 74, 164, 84, 42)
    p.path(body, c)
    p.sheen(body, 60, 72, opacity=.25)
    p.path(rect_d(54, 82, 148, 68, 34), shade(c, -.25), width=2)
    lens(p, 128, 116, 30, "#1e1f23", rings=1)
    led(p, 178, 116, 3.4, "#4aa3df")
    p.circle(80, 116, 4, "#1a1b1e", line=False)


@A("film-roll", "Film roll", word="film", note="35 mm film cassette with its tongue pulled out")
def film_roll(p):
    p.shadow(128, 190, y=206, h=10)
    # the film's leader pulled out to the right: full width at first, then cut to a half-width tongue; holes on both edges
    fc, fe = "#b06a24", "#5a3418"
    strip = smooth([(140, 84, 0), (240, 86, 0), (246, 92), (246, 122), (240, 128, 0), (212, 128, 0), (200, 150), (194, 172, 0), (140, 172, 0)], t=.6)
    p.path(strip, fc)
    with p.clip(strip):
        p.rect(130, 84, 120, 12, fe, line=False)
        p.rect(130, 160, 120, 14, fe, line=False)
        p.path(" ".join(rect_d(150 + i * 13, 87, 7, 6, 1.5) for i in range(7)) + " " +
               " ".join(rect_d(150 + i * 13, 163, 7, 6, 1.5) for i in range(3)), "#f4f1ea", line=False)
    p.path(strip, "none", line=outline(fe))
    prof = [(66, 52), (190, 52)]
    blue = "#2f6fb8"
    v = vessel(p, prof, blue, cx=110, open_=False, sheen=(-.7, -.45))
    with p.clip(v["d"]):
        p.rect(50, 112, 120, 44, SILVER, line=False)
        p.rect(50, 112, 120, 6, shade(blue, -.35), line=False)
        p.rect(50, 150, 120, 6, shade(blue, -.35), line=False)
    p.path(v["d"], "none", line=outline(blue))
    flat_ellipse(p, 110, 62, 54, 15, "#2c2d32", 6)
    p.oval(110, 62, 18, 5, "#55585e")
    p.path(rect_d(102, 36, 16, 26, 3), "#2c2d32")
    p.oval(110, 37, 8, 2.6, "#55585e", width=1.6)
    p.path(lathe_d([(192, 54), (198, 54)], 110), "#2c2d32")


@A("battery", "Battery", word="battery", note="cylinder cell standing up, its plus cap on top")
def battery(p):
    p.shadow(128, 110, h=10)
    prof = [(52, 44), (226, 44)]
    v = vessel(p, prof, "#3c9b5a", cx=128, open_=False, sheen=(-.7, -.4))
    with p.clip(v["d"]):
        p.path(lathe_d([(44, 50), (100, 50)], 128), "#2c2d32", line=False)
        p.path(band_d_simple(128, 100, 104, 50), "#f2c230", line=False)
    p.path(v["d"], "none", line=outline("#3c9b5a"))
    p.oval(128, 52, 44, 13, SILVER)
    p.oval(128, 52, 32, 9, shade(SILVER, -.1), line=False)
    p.path(lathe_d([(36, 14), (48, 14)], 128), CHROME)
    p.oval(128, 36, 14, 4, shade(CHROME, .2), width=2)
    # a plus sign (a symbol, not text) on the wrapper
    p.path(rect_d(124, 140, 8, 30, 2) + rect_d(113, 151, 30, 8, 2), WHITE, line=False, opacity=.85)


def band_d_simple(cx, y0, y1, r):
    return rect_d(cx - r, y0, 2 * r, y1 - y0)


@A("plug", "Plug", word="plug", note="round two-pin plug and its cable")
def plug(p):
    w = "#eeeeea"
    p.shadow(128, 150, h=10)
    cable(p, [(128, 186), (128, 214), (96, 228), (40, 222), (14, 232)], w, 9)
    p.path(capsule_d((128, 152), (128, 196), 26, 16), w)
    p.stroke(" ".join(seg(116, y, 140, y) for y in (178, 186)), shade(w, -.2), 2)
    # the round face seen from above-front, its pins pointing up
    for x in (108, 148):
        p.path(capsule_d((x, 104), (x, 36), 11, 11), CHROME)
        p.stroke(seg(x - 2, 46, x - 2, 96), WHITE, 2.4, .8)
    body = smooth([(70, 110, 0), (72, 160), (100, 180), (156, 180), (184, 160), (186, 110, 0)], t=.8)
    p.path(body, w)
    with p.clip(body):
        p.rect(150, 100, 50, 90, shade(w, -.15), line=False)
    p.path(body, "none", line=outline(w))
    p.oval(128, 108, 58, 18, shade(w, .05))
    p.oval(128, 108, 46, 13, shade(w, -.08), line=False)
    for x in (108, 148):
        p.oval(x, 106, 6, 3, CHROME, width=1.6)
    for x in (66, 190):
        p.rect(x - 3, 118, 6, 22, SILVER, r=2, width=1.6)


def wall_plate(p, x, y, w, h, fill=WHITE):
    """a square wall plate in a slight 3/4: its depth showing below and to the right"""
    p.path(rect_d(x + 5, y + 5, w, h, 14), shade(fill, -.22))
    pl = rect_d(x, y, w, h, 14)
    p.path(pl, fill, line=shade(fill, -.6))
    p.path(rect_d(x + 6, y + 6, w - 12, h - 12, 10), "none", line=shade(fill, -.12), width=2)
    return pl


@A("socket", "Socket", word="socket", note="earthed wall socket (two holes, two earth clips), front view")
def socket(p):
    wall_plate(p, 46, 46, 164, 164, "#f6f5f1")
    p.circle(128, 128, 54, shade("#f6f5f1", -.14), line=shade("#f6f5f1", -.6))
    p.circle(128, 128, 46, shade("#f6f5f1", -.22), line=False)
    p.path(oval_d(108, 128, 7, 7) + " " + oval_d(148, 128, 7, 7), "#2c2d32", line=False)
    for y in (82, 168):
        p.rect(118, y - 3, 20, 8, CHROME, r=2, width=1.6)


@A("extension-lead", "Extension lead", word="cable", note="four-way socket strip with a lit switch, seen from above")
def extension_lead(p):
    w = "#f2f1ec"
    # (seen from above, lying on the floor: no ground line)
    cable(p, [(236, 128), (248, 160), (236, 196), (200, 204), (150, 212)], w, 9)
    for y in (205, 219):
        p.path(capsule_d((84, y), (112, y), 6, 6), CHROME)
    p.path(smooth([(152, 202, 0), (152, 226, 0), (130, 232), (110, 228), (106, 214), (110, 200), (130, 196)], t=.7), w)
    p.path(rect_d(104, 198, 8, 32, 3), shade(w, -.12), width=2)
    p.path(rect_d(14, 104, 226, 58, 14), shade(w, -.22))
    strip = rect_d(10, 98, 226, 58, 14)
    p.path(strip, w)
    for i in range(4):
        cx = 38 + i * 44
        p.circle(cx, 127, 18, shade(w, -.12))
        p.circle(cx, 127, 14, shade(w, -.2), line=False)
        p.path(oval_d(cx - 6, 127, 3, 3) + " " + oval_d(cx + 6, 127, 3, 3), "#2c2d32", line=False)
    p.rect(198, 112, 26, 30, "#d8453a", r=4)
    p.rect(202, 114, 18, 12, shade("#d8453a", .3), r=2, line=False)

@A("light-switch", "Light switch", word="switch", note="rocker wall switch, front view")
def light_switch(p):
    wall_plate(p, 50, 46, 156, 164, "#f6f5f1")
    rock = rect_d(98, 80, 60, 96, 8)
    p.path(rect_d(94, 76, 68, 104, 10), shade("#f6f5f1", -.2))
    p.path(rock, "#fbfbf9")
    with p.clip(rock):
        p.rect(98, 128, 60, 48, shade("#fbfbf9", -.12), line=False)
    p.path(rock, "none", line=shade("#f6f5f1", -.6))
    p.stroke(seg(108, 88, 148, 88), WHITE, 3, .9)


@A("fuse", "Fuse", word="fuse", note="glass cartridge fuse with its wire, lying at a slant")
def fuse(p):
    p.shadow(128, 200, y=200, h=8)
    with p.group("translate(0,42)"):
        tube = rect_d(70, 104, 116, 48, 6)
        p.path(tube, "#d9edf3", line="#7f9aa6", opacity=.85)
        p.stroke(smooth([(66, 128), (100, 124), (128, 132), (156, 124), (190, 128)], closed=False), "#8d949c", 2.4)
        p.path(oval_d(128, 128, 6, 4), "#8d949c", line=False)
        p.stroke(seg(80, 112, 176, 112), WHITE, 3.4, .8)
        for x in (36, 180):
            cap = rect_d(x, 98, 40, 60, 8)
            p.path(cap, CHROME)
            p.sheen(cap, x + 4, x + 10, opacity=.7)
            p.stroke(seg(x + 20, 98, x + 20, 158), shade(CHROME, -.25), 1.6)


@A("charger", "Charger", word="charger", note="plug-in charger block with its cable and connector")
def charger(p):
    w = "#3a3c42"
    p.shadow(128, 220, h=10)
    # the cable lying in a loop on the ground, its connector flat at the end
    cable(p, [(150, 214), (176, 230), (220, 232), (240, 218), (226, 206), (204, 214)], w, 7)
    p.path(rect_d(176, 208, 30, 14, 4), w)
    p.rect(164, 211, 13, 8, CHROME, r=1.5, width=1.6)
    with p.group("translate(0,34)"):
        # the cube in 3/4, two flat prongs on its top
        for x in (90, 118):
            p.path(rect_d(x, 40, 8, 34, 1.5), CHROME)
            p.stroke(seg(x + 2, 44, x + 2, 70), WHITE, 1.6, .8)
        rbox(p, 64, 88, 92, 108, 22, 22, w, r=12, top=shade(w, -.05), side=shade(w, -.2))
        p.rect(134, 166, 16, 12, "#2a2b30", r=2, width=1.6)
        led(p, 82, 104, 2.6, GREEN_LED)


@A("electric-fan", "Electric fan", "items/modern/household/standing-fan", note="desk fan: wire guard, blades, round foot")
def electric_fan(p):
    c = "#3f8fb8"
    p.shadow(128, 140, h=12)
    p.path(smooth([(70, 230, 0), (76, 214), (128, 206), (180, 214), (186, 230, 0)], t=.8), c)
    keys(p, 108, 214, 3, 1, 10, 6, 4, 0, WHITE, r=2, light=False)
    rod(p, (128, 210), (128, 178), 14, SILVER)
    p.path(rect_d(116, 172, 24, 14, 4), c)
    # blades behind the guard
    blades = []
    for i in range(3):
        a = math.radians(-90 + 120 * i)
        tip = (128 + 70 * math.cos(a), 96 + 70 * math.sin(a))
        blades.append(smooth([(128, 96), (128 + 60 * math.cos(a - .5), 96 + 60 * math.sin(a - .5)), tip,
                              (128 + 40 * math.cos(a + .35), 96 + 40 * math.sin(a + .35))], t=.9))
    p.circle(128, 96, 84, "#eaf3f7", line=False, opacity=.5)
    p.path(" ".join(blades), "#9fd0ea", line=shade("#9fd0ea", -.5), width=2.4)
    p.circle(128, 96, 16, c)
    p.circle(128, 96, 7, shade(c, .3), line=False)
    # guard: a ring and radial wires
    p.stroke(" ".join(seg(128 + 18 * math.cos(a * math.pi / 12), 96 + 18 * math.sin(a * math.pi / 12),
                          128 + 82 * math.cos(a * math.pi / 12), 96 + 82 * math.sin(a * math.pi / 12)) for a in range(24)), "#8d949c", 1.4)
    p.stroke(oval_d(128, 96, 56, 56), "#8d949c", 1.4)
    p.circle(128, 96, 84, "none", line="#55606c", width=5)
    p.circle(128, 96, 84, "none", line=SILVER, width=2.4)


@A("ceiling-fan", "Ceiling fan", "items/modern/household/ceiling-fan", note="four wooden blades round a motor, a light bowl below")
def ceiling_fan(p):
    m = "#c9a14a"
    p.rect(112, 0, 32, 10, m, r=3)
    rod(p, (128, 8), (128, 92), 9, m)
    # four blades seen a little from below: tips on a flat ellipse, the far two in shade, drawn first
    P = lambda r, a: (128 + r * math.cos(a), 100 + r * .24 * math.sin(a))
    angs = [math.radians(d) for d in (200, 290, 20, 110)]
    for a in sorted(angs, key=lambda a: math.sin(a)):
        near = math.sin(a) > 0
        col = WOOD if near else shade(WOOD, -.25)
        bl = smooth([P(30, a - .14), (*P(118, a - .17), 0), P(124, a), (*P(118, a + .17), 0), P(30, a + .14)], t=.5)
        p.path(bl, col)
        p.stroke(smooth([P(40, a), P(112, a)], closed=False), shade(col, .3), 2, .8)
        p.path(poly([P(22, a - .2), P(44, a - .16), P(44, a + .16), P(22, a + .2)]), shade(m, -.2), width=2)
    p.path(smooth([(98, 98, 0), (100, 86), (128, 80), (156, 86), (158, 98, 0), (156, 114), (100, 114)], t=.6), m)
    p.stroke(seg(102, 100, 154, 100), shade(m, -.3), 2)
    # light bowl and pull chain
    p.path(smooth([(104, 116, 0), (110, 140), (128, 150), (146, 140), (152, 116, 0)], t=.8), "#f6efd6")
    p.oval(128, 116, 24, 5, shade(m, -.1))
    p.stroke(" ".join(oval_d(150, y, 1.4, 1.4) for y in range(150, 196, 5)), "#8d949c", 1.4)
    p.circle(150, 198, 3.5, m, width=1.6)


def appliance(p, c=WHITE, x=46, y=26, w=150, h=204, dx=18, dy=12):
    """a white kitchen-machine box in 3/4 with its control strip; returns the front path"""
    fd, td, sd = p.box(x, y, w, h, dx, dy, c, top=shade(c, -.04), side=shade(c, -.18))
    p.stroke(seg(x, y + 36, x + w, y + 36), shade(c, -.25), 2)
    return fd


@A("washing-machine", "Washing machine", "items/modern/electronics/washing-machine", "washing machine",
   "front-loader: round door with water and suds, a soap drawer")
def washing_machine(p):
    c = "#f4f5f6"
    p.shadow(128, 200, h=12)
    appliance(p, c)
    p.rect(54, 32, 46, 22, shade(c, -.1), r=3, width=2)
    p.stroke(seg(60, 48, 94, 48), shade(c, -.3), 2)
    p.rect(118, 34, 30, 14, "#273038", r=2, width=1.6)
    p.stroke(seg(122, 41, 142, 41), "#9fd7ea", 2.4)
    knob(p, 174, 44, 10, "#c9ced4", -50, mark="#55585e")
    # the door
    p.circle(121, 140, 62, "#c9ced4")
    p.circle(121, 140, 52, "#8d949c", width=2)
    d = oval_d(121, 140, 44, 44)
    p.path(d, "#7fb4d6")
    with p.clip(d):
        p.path(smooth([(70, 148), (96, 138), (122, 146), (150, 136), (176, 146), (176, 200), (70, 200)]), "#4f8fc0", line=False)
        p.path(rect_d(96, 150, 34, 22, 8), "#e0574a", line=False)
        p.path(rect_d(124, 156, 30, 22, 8), "#f2c230", line=False)
        p.path(" ".join(oval_d(x, y, r, r) for x, y, r in ((92, 142, 6), (104, 136, 4), (140, 138, 5), (156, 144, 4), (118, 140, 3))),
               WHITE, line=False, opacity=.8)
    glare(p, d, (77, 96, 165, 184), .25)
    p.path(d, "none", line="#55606c", width=2.4)
    p.rect(178, 128, 8, 24, "#8d949c", r=3, width=1.8)


@A("mangle", "Mangle", note="wringer: two wooden rollers on a cast-iron stand, a big hand wheel")
def mangle(p):
    iron = "#3c4046"
    p.shadow(128, 210, h=12)
    # the cast-iron frame: two scrolled side legs and a cross bar
    for x, s in ((60, -1), (178, 1)):
        leg = smooth([(x - 8, 70, 0), (x + 8, 70, 0), (x + 10, 150), (x + 22 * s + 6, 214), (x + 30 * s, 230, 0), (x + 30 * s - 14 * s, 230, 0),
                      (x + 2, 170), (x - 10, 150)], t=.6)
        p.path(leg, iron)
        p.circle(x + 2, 186, 8, "#f4f1ea", line=iron, width=3)
    p.rect(60, 176, 120, 10, iron, r=3)
    # rollers with their screw and spring on top
    for y in (88, 118):
        r = rect_d(64, y, 116, 26, 13)
        p.path(r, WOOD_L)
        p.sheen(r, 64, 180, color=shade(WOOD_L, .3), opacity=0)
        p.stroke(seg(70, y + 7, 174, y + 7), shade(WOOD_L, .4), 3, .8)
        p.stroke(seg(70, y + 19, 174, y + 19), shade(WOOD_L, -.2), 3, .8)
    p.rect(52, 64, 136, 14, iron, r=4)
    p.rect(116, 40, 8, 26, iron, r=2)
    p.path(rect_d(104, 30, 32, 10, 4), iron)
    # the big wheel on the right with its handle
    wx, wy = 210, 104
    p.circle(wx, wy, 38, "none", line=iron, width=9)
    p.stroke(" ".join(seg(wx, wy, wx + 34 * math.cos(a * math.pi / 3 + .3), wy + 34 * math.sin(a * math.pi / 3 + .3)) for a in range(6)), iron, 5)
    p.circle(wx, wy, 8, iron)
    p.stroke(seg(178, 104, wx, wy), iron, 6)
    rod(p, (238, 76), (246, 52), 10, WOOD_D)
    p.circle(237, 78, 4, iron, line=False)


@A("tumble-dryer", "Tumble dryer", word="tumble dryer", note="dryer: big round door with dry laundry, lint filter, vent grille")
def tumble_dryer(p):
    c = "#eef0f2"
    p.shadow(128, 200, h=12)
    appliance(p, c)
    knob(p, 70, 44, 11, "#c9ced4", 60, mark="#55585e")
    keys(p, 96, 38, 4, 1, 12, 10, 5, 0, "#c9ced4", r=2)
    led(p, 176, 44, 3, AMBER)
    # a wide flat door ring, the drum seen through dark glass with dry folded cloth, the filter slot below
    p.circle(121, 132, 66, shade(c, -.06))
    p.circle(121, 132, 54, "#55606c", width=2)
    d = oval_d(121, 132, 46, 46)
    p.path(d, "#3a4450")
    with p.clip(d):
        p.path(smooth([(80, 150), (100, 140), (122, 148), (140, 140), (166, 150), (166, 190), (80, 190)]), "#e8a84a", line=False)
        p.path(smooth([(86, 162), (112, 152), (136, 160), (160, 154), (166, 190), (80, 190)]), "#5b8fc9", line=False)
        p.stroke(" ".join(oval_d(121 + 34 * math.cos(a * math.pi / 6), 132 + 34 * math.sin(a * math.pi / 6), 2, 2) for a in range(12)), "#2a323c", 3)
    glare(p, d, (75, 86, 167, 178), .2)
    p.path(d, "none", line="#2a323c", width=2.4)
    p.path(arc_d(121, 132, 60, 60, 200, 250), "none", line=WHITE, width=3)
    p.rect(68, 206, 106, 14, shade(c, -.12), r=3, width=2)
    grille(p, rect_d(72, 209, 98, 8, 2), (72, 209, 170, 217), "vslots", "#8d949c", 5, 2)


@A("generator", "Generator", word="generator", note="portable petrol generator in a tube frame")
def generator(p):
    red, fr = "#d8453a", "#2c2e34"
    p.shadow(128, 224, h=12)
    # engine block, alternator drum, fuel tank on top
    fd, td, sd = p.box(40, 104, 150, 104, 22, 18, "#3a3c42", side=shade("#3a3c42", -.25))
    p.path(rect_d(48, 112, 64, 88, 4), "#55585e")
    grille(p, rect_d(52, 118, 56, 76, 3), (52, 118, 108, 194), "slots", "#2c2e34", 6, 3)
    p.path(rect_d(118, 120, 66, 54, 4), shade(red, -.05))
    p.stroke(" ".join(seg(124, y, 178, y) for y in (132, 142, 152, 162)), shade(red, -.35), 2)
    p.path(rect_d(124, 180, 58, 22, 3), "#2c2e34")
    for x in (138, 166):
        p.circle(x, 191, 7, "#55585e", width=1.6)
        p.path(rect_d(x - 3, 188, 2, 6, .5) + rect_d(x + 1, 188, 2, 6, .5), "#1a1b1e", line=False)
    tank = rpoly_d([(56, 104), (196, 104), (206, 88), (190, 70), (70, 70), (50, 88)], 14)
    p.path(tank, red)
    p.sheen(tank, 76, 88, opacity=.35)
    p.path(capsule_d((150, 64), (150, 72), 22, 22), "#2c2e34")
    # the tube frame round it and two wheels
    frame = "M30,214 L30,64 Q30,54 40,54 L206,54 Q216,54 216,64 L216,214"
    p.tube(frame, fr, 8)
    p.tube("M30,214 L216,214", fr, 8)
    p.tube("M30,64 L52,40 L194,40 L216,64", fr, 6)
    for x in (52, 196):
        p.circle(x, 220, 13, "#25272b")
        p.circle(x, 220, 5, SILVER, width=1.6)
    rod(p, (22, 160), (22, 110), 9, "#55585e")


@A("solar-panel", "Solar panel", word="solar cell", note="a panel of blue cells tilted on its frame")
def solar_panel(p):
    p.shadow(128, 220, h=12)
    for a, b in (((60, 200), (60, 232)), ((196, 154), (196, 232)), ((200, 154), (226, 232)), ((56, 200), (34, 232))):
        p.path(capsule_d(a, b, 6, 6), "#8d949c")
    Q = [(14, 204), (190, 210), (244, 80), (82, 70)]
    pane = poly(Q)
    p.path(poly([Q[0], Q[1], (Q[1][0], Q[1][1] + 7), (Q[0][0], Q[0][1] + 7)]), "#8d949c", width=2)
    p.path(poly([Q[1], Q[2], (Q[2][0], Q[2][1] + 7), (Q[1][0], Q[1][1] + 7)]), "#6f7780", width=2)
    p.path(pane, "#c9ced4", line="#55606c")
    from householdlib import quad_cell, quad_pt
    inner = [quad_pt(Q, .03, .04), quad_pt(Q, .97, .04), quad_pt(Q, .97, .96), quad_pt(Q, .03, .96)]
    cells = []
    for i in range(6):
        for j in range(4):
            u0, u1 = .04 + i * .155, .04 + i * .155 + .14
            v0, v1 = .05 + j * .23, .05 + j * .23 + .21
            cells.append(quad_cell(Q, u0, v0, u1, v1))
    p.path(" ".join(cells), "#2c4f8a", line="#1b2f55", width=1.4)
    with p.clip(" ".join(cells)):
        p.stroke(" ".join(seg(*quad_pt(Q, 0, v), *quad_pt(Q, 1, v)) for v in [.05 + j * .23 + .105 for j in range(4)]), "#5f86c4", 1, .7)
        p.path(poly([quad_pt(Q, .5, 0), quad_pt(Q, .7, 0), quad_pt(Q, .45, 1), quad_pt(Q, .25, 1)]), WHITE, line=False, opacity=.18)


@A("antenna", "TV aerial", word="antenna", note="rooftop yagi aerial on its mast, front view")
def antenna_aerial(p):
    al = "#b8bec5"
    p.shadow(128, 60, h=6)
    bx0, bx1, by = 44, 222, 82
    ex, ey = .55, .45
    # the mast under the boom's middle, the cable taped straight down beside it
    rod(p, (128, 236), (128, 82), 8, "#8d949c")
    p.stroke(seg(136, 96, 136, 236), "#2c2e34", 5)
    p.stroke(seg(136, 96, 136, 236), "#3a3c42", 2.6)
    p.stroke(" ".join(seg(124, y, 140, y) for y in (126, 166, 206)), "#d8d0b0", 4)
    # the reflector at the back: two long bars
    for k in (-6, 6):
        L = 48
        p.tube(seg(bx0 + k - L * ex, by - L * ey, bx0 + k + L * ex, by + L * ey), al, 3.4, width=1.6)
    # dipole and directors, shorter toward the front
    for i in range(9):
        x = 76 + i * 18
        L = 40 - i * 2.2
        p.tube(seg(x - L * ex, by - L * ey, x + L * ex, by + L * ey), al, 3, width=1.5)
    p.tube(seg(bx0 - 6, by, bx1, by), "#8d949c", 6, width=1.8)
    p.path(rect_d(68, 76, 14, 14, 2), "#2c2e34")
    p.stroke(smooth([(80, 90), (104, 96), (136, 98)], closed=False), "#2c2e34", 3)
    p.rect(118, 72, 20, 22, "#55585e", r=2)
    p.circle(128, 83, 2.4, "#8d949c", line=False)


@A("vending-machine", "Vending machine", word="vending machine", note="snack machine: glass front with spiral rows, keypad, coin slot")
def vending_machine(p):
    c = "#c8343a"
    p.shadow(128, 200, h=12)
    fd, td, sd = p.box(40, 14, 156, 218, 16, 10, c, side=shade(c, -.28))
    win = rect_d(50, 24, 106, 162, 3)
    p.path(win, "#2a3038")
    cols = ["#f2b134", "#5cbf6a", "#4aa3df", "#e0574a", "#a77bd6", "#f28a3d"]
    spir = []
    for j in range(5):
        y = 34 + j * 31
        p.rect(52, y + 22, 102, 4, "#8d949c", line=False)
        for i in range(4):
            x = 58 + i * 25
            p.path(rect_d(x, y, 18, 22, 3), cols[(i + j * 2) % 6], line=shade(cols[(i + j * 2) % 6], -.5), width=1.6)
            spir.append("M%s,%sq9,5 18,0" % (f(x), f(y + 24)))
    p.stroke("".join(spir), "#c9ced4", 1.4)
    glare(p, win, (50, 24, 156, 186), .2)
    p.path(win, "none", line=outline(c), width=2.4)
    # the side panel: a little display, a keypad, a coin slot; the flap below
    p.rect(164, 28, 24, 14, "#1b2a24", r=2, width=1.6)
    p.stroke(seg(168, 35, 182, 35), "#6fe08a", 2.4)
    keys(p, 165, 52, 3, 4, 6, 6, 3, 3, "#e9ebee", r=1.4, light=False, width=1.2)
    p.rect(170, 98, 12, 20, "#2c2d32", r=2, width=1.6)
    p.rect(175, 101, 2, 14, "#8d949c", line=False)
    p.rect(166, 128, 20, 10, "#2c2d32", r=2, width=1.6)
    p.rect(54, 196, 98, 26, "#2a3038", r=3)
    p.rect(58, 200, 90, 8, "#3a4048", r=2, line=False)


@A("atm", "Cash machine", word="ATM", note="wall cash machine: screen, keypad, card and cash slots")
def atm(p):
    g = "#8d96a0"
    # the wall surround and the machine front set into it
    p.path(rect_d(28, 14, 200, 228, 6), "#c9b89a")
    hatch(p, rect_d(28, 14, 200, 228, 6), [(28, y, 228, y) for y in range(40, 240, 26)], shade("#c9b89a", -.25), 1.6, .7)
    p.path(rect_d(28, 14, 200, 228, 6), "none", line=outline("#c9b89a"))
    p.path(rect_d(46, 28, 164, 206, 8), g)
    p.path(poly([(46, 28), (210, 28), (196, 44), (60, 44)]), shade(g, -.25))
    device_screen(p, 72, 50, 112, 74, "blue", 4, "#2c2e34", 6, sr=1)
    for y in (64, 82, 100):
        p.rect(58, y, 10, 7, shade(g, .3), r=1.5, width=1.4)
        p.rect(188, y, 10, 7, shade(g, .3), r=1.5, width=1.4)
    # keypad on a sloped shelf, card slot, cash slot
    p.path(poly([(62, 134), (194, 134), (204, 180), (52, 180)]), shade(g, .2))
    with p.group("matrix(1,0,-0.2,1,31,0)"):
        keys(p, 82, 140, 3, 4, 16, 7, 4, 3, "#dfe3e8", r=1.5, width=1.4)
        for k, col in enumerate(("#e0574a", "#f2b134", "#5cbf6a")):
            p.rect(152, 140 + k * 10, 18, 7, col, r=1.5, width=1.4)
    p.rect(150, 190, 38, 10, "#2c2e34", r=2)
    led(p, 194, 195, 2.4, GREEN_LED)
    p.rect(74, 208, 108, 12, "#2c2e34", r=3)
    p.rect(80, 212, 96, 4, "#111", r=2, line=False)


@A("typewriter", "Typewriter", note="black manual typewriter: round keys, platen with a sheet, return lever")
def typewriter(p):
    blk = "#2c2b2e"
    p.shadow(128, 228, h=12)
    # the sheet in the platen, the carriage
    p.path(poly([(84, 20), (172, 20), (176, 86), (80, 86)]), WHITE, line="#a8adb3")
    p.stroke(" ".join(seg(92, y, 160 if y % 3 else 140, y) for y in (34, 44, 54)), "#a8adb3", 2)
    p.path(capsule_d((36, 86), (220, 86), 22, 22), "#1d1c1f")
    p.stroke(seg(44, 80, 212, 80), "#55545a", 2.4)
    for x in (30, 226):
        p.circle(x, 86, 10, CHROME, width=2)
    p.tube(smooth([(40, 76), (24, 62), (10, 60)], closed=False), CHROME, 5, width=1.8)
    # the body, sloping down to the front, its segment of type bars
    body = smooth([(30, 216, 0), (34, 150), (50, 98), (206, 98), (222, 150), (226, 216, 0)], t=.6)
    p.path(body, blk)
    with p.clip(body):
        p.path(smooth([(60, 98), (128, 92), (196, 98), (184, 128), (72, 128)]), "#1a191c", line=False)
        p.stroke(" ".join(seg(128 + 60 * math.cos(math.radians(a)), 128 + 30 * math.sin(math.radians(a)), 128, 108)
                          for a in range(190, 351, 8)), "#77767c", 1.4)
        p.rect(28, 196, 200, 24, shade(blk, -.3), line=False)
    p.path(body, "none", line=outline(blk))
    p.stroke(seg(54, 140, 202, 140), "#d8c070", 2.4, .8)
    # four rows of round keys and a space bar
    parts, light = [], []
    for j, (y, n, x0) in enumerate(((150, 11, 56), (164, 11, 50), (178, 10, 56), (192, 9, 62))):
        for i in range(n):
            x = x0 + i * 14.6 + (j % 2) * 2
            parts.append(oval_d(x, y, 5.4, 5.4))
            light.append(oval_d(x - 1, y - 1.2, 2.2, 2.2))
    p.path(" ".join(parts), "#f3efe4", line="#111012", width=1.8)
    p.path(" ".join(light), WHITE, line=False, opacity=.7)
    p.rect(88, 202, 80, 8, CHROME, r=4, width=1.6)


@A("cash-register", "Cash register", word="till", note="ornate brass till (1900s): key rows, sign flags, a crank, cash drawer")
def cash_register(p):
    b = BRASS
    p.shadow(128, 220, h=12)
    # the drawer and the plinth
    p.path(rect_d(26, 186, 204, 44, 4), WOOD_D)
    p.rect(40, 194, 176, 28, WOOD, r=3)
    p.circle(128, 208, 5, b, width=1.6)
    # the scrolled brass body
    body = smooth([(30, 188, 0), (36, 120), (60, 82), (196, 82), (220, 120), (226, 188, 0)], t=.6)
    p.path(body, b)
    with p.clip(body):
        p.rect(196, 70, 40, 130, shade(b, -.2), line=False)
        p.path(" ".join(smooth([(x, 170), (x + 8, 150), (x + 2, 138), (x - 6, 146)], closed=False) for x in (52, 84, 172, 204)), "none",
               line=shade(b, -.35), width=2)
    p.path(body, "none", line=outline(b))
    # rows of round keys
    parts = []
    for j, y in enumerate((112, 130, 148, 166)):
        for i in range(8):
            parts.append(oval_d(70 + i * 16 + (j % 2) * 2, y - 4, 5.6, 5.6))
    p.path(" ".join(parts), "#f3efe4", line="#3a2a1a", width=1.8)
    p.stroke(" ".join(seg(70 + i * 16 + (j % 2) * 2, y + 2, 70 + i * 16 + (j % 2) * 2, y + 8) for j, y in enumerate((112, 130, 148, 166))
                      for i in range(8)), "#6a5020", 1.6)
    # the top: a crest and a glass box of blank sign flags
    p.path(smooth([(66, 84, 0), (70, 50), (128, 40), (186, 50), (190, 84, 0)], t=.7), shade(b, .1))
    w = rect_d(84, 50, 88, 26, 3)
    p.path(w, "#e8eef0")
    p.path(" ".join(rect_d(90 + i * 20, 56, 14, 16, 2) for i in range(4)), WHITE, line="#8a7a5a", width=1.6)
    glare(p, w, (84, 50, 172, 76), .2)
    p.path(w, "none", line=outline(b), width=2.4)
    p.path(smooth([(104, 44, 0), (112, 26), (128, 18), (144, 26), (152, 44, 0)], t=.8), b)
    # the crank on the right side
    p.tube(seg(222, 140, 244, 150), "#55585e", 6, width=2)
    rod(p, (244, 150), (246, 172), 9, WOOD_D)


@A("scanner", "Flatbed scanner", word="scanner", note="flat scanner with its lid raised, a sheet on the glass")
def scanner(p):
    c = "#e2e5e9"
    p.shadow(128, 230, h=12)
    # lid raised at the back
    lid = poly([(36, 132), (210, 132), (226, 30), (52, 30)])
    p.path(lid, shade(c, -.06))
    p.path(poly([(48, 124), (200, 124), (214, 40), (62, 40)]), WHITE, line=shade(c, -.25), width=2)
    # the base: a flat slab, its top glass with a sheet on it
    Q = [(20, 196), (216, 196), (240, 136), (44, 136)]
    p.path(poly([(20, 196), (216, 196), (216, 214), (20, 214)]), c)
    p.path(poly([(216, 196), (240, 136), (240, 152), (216, 214)]), shade(c, -.2))
    p.path(poly(Q), shade(c, .1))
    from householdlib import quad_pt
    g = [quad_pt(Q, .06, .1), quad_pt(Q, .86, .1), quad_pt(Q, .86, .9), quad_pt(Q, .06, .9)]
    gd = poly(g)
    p.path(gd, "#9fc7dc", line="#55606c", width=2)
    sh = poly([quad_pt(Q, .12, .2), quad_pt(Q, .5, .2), quad_pt(Q, .5, .85), quad_pt(Q, .12, .85)])
    p.path(sh, WHITE, line="#a8adb3", width=1.6)
    with p.clip(sh):
        p.stroke(" ".join(seg(*quad_pt(Q, .16, v), *quad_pt(Q, .44, v)) for v in (.35, .48, .61, .74)), "#b8bec5", 2)
    glare(p, gd, (g[0][0], g[3][1], g[2][0], g[0][1]), .2)
    p.rect(186, 200, 20, 8, "#3a3c42", r=2, width=1.4)
    led(p, 176, 204, 2.4, GREEN_LED)
