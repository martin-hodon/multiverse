"""mm_road_0.py -- 2D pictures of road vehicles (vehicles/road/...): cycles, motorcycles, cars of every era, vans and
buses, lorries and service trucks, steam road engines, farm and building machines, a tank, a snowmobile, a pram, and
two car parts. All in side view facing right (the steering wheel from the driver's seat, the tyre at a slight angle),
standing on GROUND; parts from vehiclelib.py."""
import math
from core import GROUND, asset, shade, outline, mix, smooth, poly, f, limb_d, ellipse_d, leaf_d
from vehiclelib import (TYRE, RIM, CHROME, GLASS, LAMP, TAIL, AMBER, RUBBER, STEEL, IRON, WOOD, BRASS,
                        rrect_d, circles_d, rect, ellipse, ellipses_d, polygon, body, arch, tube, line, wheel, bike_wheel, track, glass, window_row,
                        door, handle, lamp, bumper, mudguard, sheen, beacon, horse)

G = GROUND
BLACK = "#2a2a2e"


def A(id_, title, three_d=None, word=None):
    meta = {}
    if word: meta["word"] = word
    return asset("vehicles/road/" + id_, title, three_d=three_d, **meta)


# ======================================================================================================================
# cycles
# ======================================================================================================================
def saddle(p, x, y, col="#3a2f2a", w=26, post=None):
    if post: tube(p, post, (x + 2, y + 2), 4, STEEL, width=1.5)
    p.shape([(x - w * .45, y - 3), (x + w * .2, y - 4), (x + w * .55, y - 1, 0), (x + w * .2, y + 3), (x - w * .45, y + 4)], col, t=.7, width=2)


def chainring(p, x, y, r=12, col=STEEL, teeth=True):
    if teeth:
        d = ""
        for i in range(20):
            a = 2 * math.pi * i / 20
            d += "M%s,%s L%s,%s " % (f(x + r * math.cos(a)), f(y + r * math.sin(a)), f(x + (r + 2.5) * math.cos(a)), f(y + (r + 2.5) * math.sin(a)))
        p.stroke(d, outline(col), 2.2)
    p.circle(x, y, r, col, width=2)
    p.circle(x, y, r * .55, shade(col, .3), width=1.5)


def crank(p, x, y, ang, L=18, col="#55585e", far=False):
    a = math.radians(ang)
    ex, ey = x + L * math.cos(a), y + L * math.sin(a)
    c = shade(col, -.3) if far else col
    tube(p, (x, y), (ex, ey), 5, c, width=1.5)
    rect(p, ex - 7, ey - 2.5, 14, 5, shade(c, -.2), r=1.5, width=1.5)


def chain(p, a, ra, b, rb, col="#4b4d52"):
    (ax, ay), (bx, by) = a, b
    p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(ax), f(ay - ra), f(bx), f(by - rb), f(ax), f(ay + ra), f(bx), f(by + rb)), col, 2.2)
    p.circle(bx, by, rb, shade(col, .2), width=1.5)


def bike(p, rear, front, r, bb, seat, head_top, head_bot, col, tw=5, bars="flat", knobs=False, susp=False, saddle_col="#3a2f2a",
         top_from=None, fenders=None, rim=RIM, spokes=18, disc=False):
    """a diamond-frame cycle: wheels, chain, stays, main triangle, fork, cranks, saddle, bars"""
    crank(p, *bb, -110, far=True)
    for c in (rear, front):
        bike_wheel(p, *c, r, tw=tw, spokes=spokes, knobs=knobs, rim=rim)
        if disc: p.circle(c[0], c[1], r * .2, "#b8bcc2", line="#5a5e64", width=1.5)
    if fenders:
        mudguard(p, *rear, r + tw / 2 + 1, 190, 330, 4, fenders, width=1.5)
        mudguard(p, *front, r + tw / 2 + 1, 210, 345, 4, fenders, width=1.5)
    chain(p, bb, 12, rear, 6)
    sx, sy = seat
    top_a = top_from or (sx + (bb[0] - sx) * .08, sy + (bb[1] - sy) * .08)
    tube(p, bb, rear, 4.5, col)                                     # chainstay
    tube(p, (sx + (bb[0] - sx) * .1, sy + (bb[1] - sy) * .1), rear, 4, col)   # seatstay
    tube(p, bb, (sx, sy), 6, col)                                   # seat tube
    tube(p, bb, head_bot, 7, col)                                   # down tube
    tube(p, top_a, head_top, 5.5, col)                              # top tube
    # fork
    fx, fy = front
    if susp:
        mid = (head_bot[0] + (fx - head_bot[0]) * .45, head_bot[1] + (fy - head_bot[1]) * .45)
        tube(p, head_bot, mid, 6, CHROME, width=1.5)
        tube(p, mid, front, 9, "#303236", width=1.5)
    else:
        p.path(limb_d(head_bot, (fx + 2, fy), 5, 4), col, width=1.5)
    tube(p, (head_top[0] - .8, head_top[1] - 2), head_bot, 8, shade(col, -.1))
    chainring(p, *bb)
    crank(p, *bb, 70)
    # saddle
    saddle(p, sx - 4, sy - 14, saddle_col, post=(sx, sy))
    # stem and bars
    hx, hy = head_top
    sx2, sy2 = hx + 3, hy - 8
    tube(p, (hx, hy), (sx2, sy2), 4.5, "#55585e", width=1.5)
    if bars == "drop":
        p.stroke(smooth([(sx2, sy2), (sx2 + 10, sy2 - 1), (sx2 + 15, sy2 + 6), (sx2 + 12, sy2 + 16), (sx2 + 3, sy2 + 17)], closed=False, t=.8),
                 outline(BLACK), 6.5)
        p.stroke(smooth([(sx2, sy2), (sx2 + 10, sy2 - 1), (sx2 + 15, sy2 + 6), (sx2 + 12, sy2 + 16), (sx2 + 3, sy2 + 17)], closed=False, t=.8),
                 BLACK, 4)
        tube(p, (sx2 + 10, sy2 - 1), (sx2 + 13, sy2 + 7), 4, "#55585e", width=1)   # brake hood
    elif bars == "riser":
        tube(p, (sx2, sy2), (sx2 - 6, sy2 - 6), 4, "#55585e", width=1.5)
        tube(p, (sx2 - 6, sy2 - 6), (sx2 - 16, sy2 - 6), 6, BLACK, width=1.5)
    else:   # upright touring bar sweeping back
        p.stroke(smooth([(sx2, sy2), (sx2 - 6, sy2 - 3), (sx2 - 16, sy2 - 2)], closed=False), "#55585e", 3.5)
        tube(p, (sx2 - 9, sy2 - 2.5), (sx2 - 19, sy2 - 2), 6, BLACK, width=1.5)


@A("bicycle", "Bicycle", "items/modern/vehicles/bicycle", "bicycle")
def bicycle(p):
    p.shadow(128, 200)
    bike(p, (62, 188), (194, 188), 40, (124, 194), (110, 116), (178, 114), (182, 136), "#2f7fc1", tw=5, fenders="#c9ced4")
    # rear rack and front lamp
    tube(p, (44, 150), (98, 150), 4, "#55585e", width=1.5); tube(p, (52, 150), (62, 186), 3, "#55585e", width=1.2)
    tube(p, (186, 134), (194, 134), 3, "#55585e", width=1)
    lamp(p, 196, 134, 4.5, 5)


@A("racing-bike", "Racing bike", word="bike")
def racing_bike(p):
    p.shadow(128, 204)
    bike(p, (60, 186), (196, 186), 42, (122, 192), (106, 108), (180, 114), (184, 132), "#d12f3a", tw=3.4, bars="drop",
         rim="#2d2e33", spokes=20, saddle_col="#222")
    sheen(p, 112, 112, 176, 112, 1.5, .45)


@A("mountain-bike", "Mountain bike", word="bike")
def mountain_bike(p):
    p.shadow(128, 200)
    bike(p, (62, 192), (194, 192), 34, (124, 194), (110, 124), (178, 120), (183, 142), "#e0762a", tw=8.5, bars="riser",
         knobs=True, susp=True, saddle_col="#222", top_from=(112, 140), disc=True, rim="#3b3d42")
    # rear shock between seat tube and stays
    tube(p, (116, 150), (90, 152), 7, "#303236", width=1.5); tube(p, (106, 151), (96, 152), 5, "#e8c23a", width=1)


@A("tandem", "Tandem", word="bicycle")
def tandem(p):
    p.shadow(128, 226)
    col = "#2e8a5a"
    r = 32
    rear, front = (40, 196), (214, 196)
    b1, b2 = (94, 200), (152, 200)
    crank(p, *b1, -110, far=True); crank(p, *b2, -110, far=True)
    for c in (rear, front): bike_wheel(p, *c, r, tw=4.5, spokes=18)
    chain(p, b1, 12, rear, 6)
    p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (94, 188, 152, 188, 94, 212, 152, 212), "#4b4d52", 2.2)
    s1, s2, ht, hb = (82, 124), (142, 124), (196, 124), (198, 144)
    tube(p, b1, rear, 4.5, col); tube(p, (83, 132), rear, 4, col)
    tube(p, b1, s1, 6, col); tube(p, b2, s2, 6, col)
    tube(p, b1, b2, 6, col); tube(p, (84, 130), ht, 5.5, col); tube(p, b1, hb, 6, col)
    tube(p, (143, 132), ht, 5, col)
    p.path(limb_d(hb, (front[0] + 2, front[1]), 5, 4), col, width=1.5)
    tube(p, (ht[0] - .8, ht[1] - 2), hb, 8, shade(col, -.1))
    chainring(p, *b1); chainring(p, *b2)
    crank(p, *b1, 70); crank(p, *b2, 70)
    saddle(p, 78, 110, post=s1); saddle(p, 138, 110, post=s2)
    # the stoker's bar clamped to the front seat post, the captain's bar on the stem
    tube(p, (142, 118), (136, 106), 4, "#55585e", width=1.5); tube(p, (136, 106), (124, 106), 6, BLACK, width=1.5)
    tube(p, ht, (199, 116), 4.5, "#55585e", width=1.5)
    p.stroke(smooth([(199, 116), (193, 113), (183, 114)], closed=False), "#55585e", 3.5)
    tube(p, (190, 113.5), (180, 114), 6, BLACK, width=1.5)


@A("penny-farthing", "Penny-farthing", word="bicycle")
def penny_farthing(p):
    p.shadow(122, 200)
    F, R = (164, 142), (46, 211)
    bike_wheel(p, *R, 17, tw=5, spokes=12, rim="#3a3a3e")
    bike_wheel(p, *F, 84, tw=6, spokes=40, rim="#3a3a3e")
    col = "#2a2b30"
    bb = smooth([(156, 50), (120, 58), (90, 82), (66, 122), (52, 170), (46, 208)], closed=False)
    p.stroke(bb, outline(col), 9); p.stroke(bb, col, 6)
    tube(p, (52, 196), (40, 196), 4, col, width=1.2)   # mounting step
    rect(p, 32, 193, 10, 4, "#6b6e73", r=1, width=1.2)
    # fork from the head to the hub
    tube(p, (160, 46), (165, 142), 7, col, width=1.5)
    tube(p, (157, 40), (161, 52), 10, shade(col, .1), width=1.5)
    crank(p, 164, 142, 60, L=16)
    p.circle(164, 142, 5, "#6b6e73", width=1.5)
    # saddle on a spring, the moustache bars
    p.stroke(smooth([(150, 51), (132, 50), (124, 54)], closed=False), "#6b6e73", 3)
    saddle(p, 138, 44, "#4a3426", w=24)
    tube(p, (158, 40), (152, 32), 4, col, width=1.2)
    p.stroke(smooth([(152, 32), (164, 30), (176, 34)], closed=False), col, 4)
    p.blob(176, 35, 6, 3, "#8a5a32", rot=20, width=1.5)


@A("draisine", "Dandy horse", word="bicycle")
def draisine(p):
    p.shadow(128, 210)
    wood, dark = "#b07c44", "#7d5530"
    wheel(p, 58, 196, 36, "wood", tyre=IRON, rim=wood, spokes=10, rim_r=.86)
    wheel(p, 196, 196, 36, "wood", tyre=IRON, rim=wood, spokes=10, rim_r=.86)
    # rear and front forks (iron straps)
    tube(p, (64, 146), (58, 196), 5, IRON, width=1.5)
    tube(p, (186, 138), (196, 196), 5, IRON, width=1.5)
    # the wooden beam the rider sits astride
    body(p, [(42, 150, 0), (60, 142), (120, 140), (190, 132), (204, 130, 0), (204, 142, 0), (150, 148), (90, 154), (44, 158, 0)], wood, t=.5)
    p.stroke("M60,149 C100,146 150,142 196,137", shade(wood, -.2), 1.4)
    # the armrest board on its post, the saddle pad
    tube(p, (152, 142), (150, 118), 5, dark, width=1.5)
    rect(p, 134, 112, 34, 7, wood, r=3, width=2)
    p.shape([(88, 138), (98, 128), (126, 126), (134, 134), (126, 140), (94, 142)], "#5d6f3a", t=.8, width=2)
    # the steering tiller
    tube(p, (192, 132), (188, 98), 5, IRON, width=1.5)
    tube(p, (178, 98), (200, 98), 7, wood, width=1.5)


@A("boneshaker", "Boneshaker", word="bicycle")
def boneshaker(p):
    p.shadow(124, 210)
    wood = "#9c6b3c"
    wheel(p, 58, 198, 34, "wood", tyre=IRON, rim=wood, spokes=12, rim_r=.88)
    wheel(p, 184, 186, 46, "wood", tyre=IRON, rim=wood, spokes=14, rim_r=.88)
    col = "#3d3f45"
    bb = smooth([(176, 118), (140, 124), (104, 140), (76, 168), (58, 198)], closed=False)
    p.stroke(bb, outline(col), 10); p.stroke(bb, col, 7)
    tube(p, (66, 176), (58, 198), 5, col, width=1.5)
    # the leaf spring the saddle rides on
    p.stroke(smooth([(152, 120), (120, 112), (86, 136)], closed=False), outline(STEEL), 6)
    p.stroke(smooth([(152, 120), (120, 112), (86, 136)], closed=False), STEEL, 3.5)
    saddle(p, 118, 106, "#4a3426", w=26)
    tube(p, (176, 112), (184, 186), 7, col, width=1.5)
    tube(p, (174, 104), (178, 122), 10, shade(col, .15), width=1.5)
    crank(p, 184, 186, 60, L=17)
    p.circle(184, 186, 6, "#6b6e73", width=1.5)
    tube(p, (175, 104), (176, 92), 5, col, width=1.2)
    tube(p, (160, 92), (184, 92), 5, col, width=1.2)
    p.blob(160, 92, 6, 3.5, wood, width=1.5)


@A("tricycle", "Tricycle")
def tricycle(p):
    p.shadow(128, 190)
    red = "#d8352c"
    wheel(p, 94, 212, 18, "hub", tyre=shade(TYRE, .15), rim=shade(RIM, -.1))     # far rear wheel
    tube(p, (76, 212), (96, 212), 5, shade(STEEL, -.2), width=1.5)                # axle
    fr = (182, 198)
    crank(p, *fr, -110, L=14, far=True)
    wheel(p, *fr, 34, "hub", rim="#f3f3f0", rim_r=.5)
    frame = smooth([(172, 132), (150, 148), (126, 172), (100, 196), (76, 210)], closed=False)
    p.stroke(frame, outline(red), 11); p.stroke(frame, red, 8)
    rect(p, 50, 200, 40, 7, "#55585e", r=2, width=2)                              # the step plate
    wheel(p, 76, 212, 18, "hub", rim="#f3f3f0", rim_r=.5)
    tube(p, (172, 128), (182, 198), 7, red, width=2)
    tube(p, (126, 168), (118, 144), 5, STEEL, width=1.5)
    p.shape([(98, 140), (110, 132), (136, 134), (140, 142), (130, 148), (102, 148)], "#2a6fc2", t=.7, width=2)
    crank(p, *fr, 70, L=14)
    p.circle(*fr, 5, "#6b6e73", width=1.5)
    tube(p, (172, 128), (170, 106), 5, CHROME, width=1.5)
    tube(p, (170, 106), (152, 104), 5, CHROME, width=1.5)
    p.blob(150, 104, 6, 4, "#2a6fc2", width=1.5)
    for k, c in enumerate(("#f2c230", "#2a6fc2", "#ffffff")):
        p.stroke("M146,%s q-10,6 -18,%s" % (104 + k, 14 + k * 4), c, 2)


@A("kick-scooter", "Kick scooter", "items/modern/garden/kick-scooter", "scooter")
def kick_scooter(p):
    p.shadow(128, 200)
    alu, blue = "#c5cad1", "#2b9bd6"
    for x in (52, 202):
        wheel(p, x, 216, 14, "hub", tyre="#3d3f45", rim=blue, rim_r=.55)
    # the rear brake fender
    mudguard(p, 52, 216, 15, 190, 300, 5, "#3d3f45", width=1.5)
    # deck with grip tape
    body(p, [(44, 204, 0), (186, 204, 0), (194, 212, 0), (186, 216, 0), (48, 216, 0), (40, 210, 0)], alu, t=.3)
    rect(p, 52, 201, 128, 4, "#2f3034", r=1.5, width=1.5)
    # the neck and steering column
    tube(p, (186, 208), (196, 196), 8, alu, width=2)
    tube(p, (196, 196), (202, 216), 6, blue, width=1.5)
    tube(p, (200, 204), (184, 70), 8, alu, width=2)
    rect(p, 186, 128, 10, 8, blue, r=2, width=1.5)                                # the folding clamp
    tube(p, (166, 70), (204, 70), 7, alu, width=2)
    tube(p, (162, 70), (176, 70), 9, "#2f3034", width=1.5)
    tube(p, (196, 70), (208, 70), 9, "#2f3034", width=1.5)


# ======================================================================================================================
# motorcycles
# ======================================================================================================================
@A("motorbike", "Motorbike", "items/modern/vehicles/motorcycle", "motorbike")
def motorbike(p):
    p.shadow(128, 206)
    red, blk = "#c8302c", "#2c2d31"
    wheel(p, 60, 198, 33, "alloy", rim="#3a3c42", rim_r=.72, spokes=6)
    wheel(p, 196, 198, 33, "alloy", rim="#3a3c42", rim_r=.72, spokes=6)
    for cx in (60, 196): p.circle(cx, 198, 12, "#b9bdc3", line="#55585e", width=1.5)    # brake discs
    # swingarm, rear shock, exhaust
    tube(p, (118, 178), (60, 198), 9, blk, width=2)
    tube(p, (100, 140), (84, 186), 6, AMBER, width=1.5)
    tube(p, (126, 198), (96, 206), 5, CHROME, width=1.5)                                    # the exhaust, low
    p.path(limb_d((100, 204), (44, 194), 9, 7), CHROME, width=2)
    # engine block with fins
    eng = body(p, [(104, 152, 0), (150, 146, 0), (162, 166), (154, 198, 0), (112, 200, 0), (100, 180)], "#8b9097", t=.4)
    with p.clip(eng):
        for y in range(152, 176, 6): p.stroke("M100,%d H164" % y, shade("#8b9097", -.35), 1.6)
    p.circle(124, 184, 11, "#b9bdc3", width=2)
    # front fork, mudguard
    tube(p, (172, 112), (196, 198), 9, "#b9bdc3", width=2)
    mudguard(p, 196, 198, 36, 200, 320, 6, red, width=2)
    # tail, seat, tank, fairing
    body(p, [(36, 128, 0), (70, 134), (110, 140), (112, 154, 0), (78, 156), (48, 146)], red, t=.6)
    p.shape([(56, 134), (80, 128), (112, 130), (116, 140), (80, 144), (52, 142)], blk, t=.7, width=2)
    tank = body(p, [(108, 132), (128, 114), (160, 112), (174, 124), (166, 148), (112, 150)], red, t=.7)
    sheen(p, 128, 120, 158, 118, 3, .5)
    body(p, [(166, 110), (186, 96), (200, 104), (204, 126), (190, 140), (172, 136)], red, t=.7)
    lamp(p, 199, 120, 6, 8)
    glass(p, [(170, 100), (178, 82), (190, 88), (186, 98)], "#9cb8c8", width=2)
    lamp(p, 39, 132, 3, 4, TAIL)
    tube(p, (172, 106), (158, 100), 5, blk, width=1.5)


@A("early-motorcycle", "Early motorcycle", word="motorbike")
def early_motorcycle(p):
    p.shadow(128, 206)
    red, nickel = "#9b2b23", "#c9ced4"
    bike_wheel(p, 60, 190, 38, tw=6.5, spokes=28, tyre="#cfc3a6", rim=nickel)
    bike_wheel(p, 196, 190, 38, tw=6.5, spokes=28, tyre="#cfc3a6", rim=nickel)
    # loop frame
    for a, b in [((112, 200), (60, 190)), ((104, 126), (60, 190)), ((112, 200), (104, 120)), ((104, 124), (178, 116)),
                 ((112, 200), (176, 136))]:
        tube(p, a, b, 5, "#2b2b30", width=1.5)
    # V-twin with cooling fins
    for (bx, by), ang in (((128, 186), -32), ((144, 186), 22)):
        a = math.radians(ang)
        tx, ty = bx + 36 * math.sin(a), by - 36 * math.cos(a)
        p.limb((bx, by), (tx, ty), 16, 14, "#8b9097", width=2, end=False)
        for k in range(1, 6):
            t = .25 + k * .12
            cx, cy = bx + (tx - bx) * t, by + (ty - by) * t
            p.stroke("M%s,%s L%s,%s" % (f(cx - 10 * math.cos(a)), f(cy - 10 * math.sin(a)), f(cx + 10 * math.cos(a)), f(cy + 10 * math.sin(a))),
                     shade("#8b9097", -.35), 2)
    p.blob(136, 192, 20, 11, "#9aa0a6", width=2)
    p.stroke("M120,182 C100,196 80,198 40,196", outline(nickel), 6); p.stroke("M120,182 C100,196 80,198 40,196", nickel, 3.5)
    # the long slim tank between the top tubes
    body(p, [(108, 124, 0), (176, 117, 0), (178, 132, 0), (110, 140, 0)], red, t=.3)
    p.stroke("M114,131 L172,126", "#e8d9a6", 2)
    # sprung fork, low bars, saddle
    tube(p, (178, 116), (196, 190), 6, "#2b2b30", width=1.5)
    tube(p, (172, 110), (188, 168), 4, nickel, width=1.2)
    tube(p, (178, 112), (184, 104), 4, "#2b2b30", width=1.2)
    p.stroke(smooth([(184, 104), (172, 108), (160, 118)], closed=False), "#2b2b30", 4)
    p.blob(158, 119, 5, 3, "#6a4a2e", width=1.5)
    saddle(p, 96, 112, "#6a4a2e", w=28, post=(104, 126))
    crank(p, 112, 200, 70, L=13)


@A("sidecar", "Motorbike with sidecar", word="motorbike")
def sidecar(p):
    p.shadow(128, 224)
    cream, maroon, blk = "#efe4c8", "#7c2630", "#2c2d31"
    # the motorbike behind
    bike_wheel(p, 42, 200, 28, tw=7, spokes=24)
    bike_wheel(p, 214, 200, 28, tw=7, spokes=24)
    mudguard(p, 214, 200, 32, 190, 330, 5, maroon, width=1.5)
    mudguard(p, 42, 200, 32, 190, 330, 5, maroon, width=1.5)
    tube(p, (196, 112), (214, 200), 6, blk, width=1.5)
    body(p, [(118, 120), (138, 106), (176, 106), (190, 118), (178, 134), (122, 136)], maroon, t=.7)
    sheen(p, 140, 112, 172, 112, 2.5, .5)
    p.shape([(68, 112), (96, 108), (114, 114), (110, 124), (72, 122)], blk, t=.7, width=2)
    tube(p, (196, 104), (182, 98), 5, blk, width=1.5)
    lamp(p, 204, 118, 7, 7, col=LAMP)
    # the sidecar in front: a bullet-nosed tub on its own wheel, a little screen, the passenger's seat back
    wheel(p, 120, 208, 22, "wire", tyre=TYRE, rim=CHROME, spokes=18)
    mudguard(p, 120, 208, 25, 200, 340, 5, cream, width=2)
    tub = body(p, [(60, 140, 0), (124, 132), (176, 134), (206, 150), (204, 168), (186, 180), (130, 184), (72, 184), (56, 170)], cream, t=.7)
    with p.clip(tub):
        p.path(smooth([(40, 172), (130, 170), (220, 160), (220, 200), (40, 200)]), shade(cream, -.15), line=False)
    p.stroke("M66,158 C120,154 170,152 204,158", maroon, 3)
    p.shape([(66, 138), (72, 118), (88, 116), (94, 136)], "#5a3a2a", t=.5, width=2)
    glass(p, [(150, 134, 0), (160, 116, 0), (172, 118, 0), (170, 134, 0)], "#c8dbe4", width=2)
    rect(p, 196, 150, 9, 7, LAMP, r=3, width=1.5)


@A("moped", "Moped", word="moped")
def moped(p):
    p.shadow(128, 196)
    blue, blk = "#4f8fc8", "#2c2d31"
    bike_wheel(p, 64, 204, 26, tw=6, spokes=20)
    bike_wheel(p, 188, 204, 26, tw=6, spokes=20)
    mudguard(p, 188, 204, 30, 200, 330, 5, CHROME, width=1.5)
    mudguard(p, 64, 204, 30, 190, 320, 5, CHROME, width=1.5)
    crank(p, 118, 198, -110, L=13, far=True)
    tube(p, (112, 190), (64, 204), 6, blk, width=1.5)
    tube(p, (100, 140), (72, 196), 5, "#b9bdc3", width=1.5)          # rear shock
    # the step-through frame: one swooping pressed-steel beam, the little engine under it
    fr = [(172, 112), (162, 140), (138, 180), (118, 192), (98, 186), (92, 150), (84, 136), (96, 132), (108, 148), (112, 176),
          (130, 172), (152, 136), (164, 110)]
    body(p, [(170, 106, 0), (176, 114), (160, 146), (140, 176), (118, 194), (100, 188), (94, 158), (84, 140), (96, 132),
             (110, 150), (116, 172), (130, 170), (148, 140), (162, 110, 0)], blue, t=.7)
    eng = body(p, [(104, 178, 0), (134, 176, 0), (140, 196), (126, 204), (104, 200, 0)], "#8b9097", t=.5)
    p.stroke("M126,198 C110,206 90,208 70,204", outline(CHROME), 6); p.stroke("M126,198 C110,206 90,208 70,204", CHROME, 3.5)
    crank(p, 118, 198, 70, L=13)
    # rack, saddle, fork, bars, lamp
    tube(p, (40, 136), (86, 136), 4, CHROME, width=1.2); tube(p, (48, 136), (62, 200), 3, CHROME, width=1)
    saddle(p, 88, 124, "#2c2d31", w=34, post=(94, 140))
    tube(p, (170, 108), (188, 204), 6, CHROME, width=1.5)
    tube(p, (168, 104), (172, 92), 5, blk, width=1.2)
    p.stroke(smooth([(172, 92), (164, 88), (152, 90)], closed=False), CHROME, 3.5)
    tube(p, (156, 90), (146, 92), 6, blk, width=1.5)
    lamp(p, 180, 100, 7, 7)


@A("motor-scooter", "Motor scooter", word="scooter")
def motor_scooter(p):
    p.shadow(128, 196)
    mint, cream = "#8fcdbd", "#f3ead2"
    wheel(p, 66, 214, 18, "steel", rim="#e8e8e4", rim_r=.62, spokes=5)
    wheel(p, 188, 214, 18, "steel", rim="#e8e8e4", rim_r=.62, spokes=5)
    # front fork link and mudguard
    tube(p, (180, 150), (188, 214), 7, shade(mint, -.15), width=1.5)
    body(p, [(166, 196), (176, 186), (198, 186), (208, 196), (206, 206, 0), (196, 202), (180, 200), (168, 206, 0)], mint, t=.7)
    # the floorboard and the legshield rising to the headset
    body(p, [(100, 200, 0), (160, 200), (170, 128), (178, 108), (186, 110), (182, 150), (176, 206, 0), (100, 208, 0)], mint, t=.6)
    rect(p, 104, 198, 60, 5, "#5a5c60", r=2, width=1.5)
    # the rounded rear cowl over the engine and the rear wheel
    cowl = body(p, [(30, 196, 0), (28, 176), (40, 150), (70, 138), (106, 140), (124, 160), (122, 188), (110, 204, 0), (88, 204, 0),
                    (88, 196), (80, 186), (62, 184), (50, 192), (48, 204, 0), (34, 204, 0)], mint, t=.7)
    with p.clip(cowl):
        p.path(smooth([(20, 180), (60, 174), (120, 176), (140, 210), (20, 210)]), shade(mint, -.12), line=False)
    sheen(p, 52, 150, 90, 144, 3, .5)
    p.stroke("M60,168 L100,164 M62,176 L102,172", shade(mint, -.35), 1.8)
    lamp(p, 30, 172, 3, 5, TAIL)
    # the saddle, the headset with its lamp, the bars
    p.shape([(46, 138), (60, 126), (110, 126), (118, 134), (108, 142), (54, 144)], "#7a4a2e", t=.7, width=2)
    body(p, [(162, 106), (178, 96), (196, 100), (200, 112), (186, 118), (166, 116)], mint, t=.7)
    lamp(p, 196, 106, 5, 6)
    tube(p, (172, 100), (152, 100), 5, CHROME, width=1.5)
    tube(p, (158, 100), (146, 100), 6, "#2c2d31", width=1.5)
    p.blob(186, 142, 4, 3, AMBER, width=1.2)


# ======================================================================================================================
# cars, oldest first
# ======================================================================================================================
@A("first-motor-car", "Motor tricycle (1886)", word="car")
def first_motor_car(p):
    p.shadow(128, 216)
    blk, leather, copper = "#2c2b2e", "#3b2a24", "#c97a3a"
    # the engine low at the back: its cylinder, the big horizontal flywheel edge-on, the small water tank above
    rect(p, 26, 150, 44, 20, "#8b9097", r=3)
    p.stroke("M34,152 V168 M40,152 V168 M46,152 V168", shade("#8b9097", -.35), 1.6)
    p.blob(46, 178, 32, 5, "#55585e", width=2)
    rect(p, 36, 122, 26, 26, copper, r=4)
    tube(p, (48, 148), (48, 152), 4, copper, width=1)
    bike_wheel(p, 84, 186, 44, tw=5, spokes=28, tyre="#3a3836", rim="#9a9ea4")
    # the light carriage chassis: bent tubes level at axle height, curving up into the steering head
    ch = smooth([(30, 172), (90, 172), (160, 170), (186, 160), (196, 140)], closed=False)
    p.stroke(ch, outline(blk), 7); p.stroke(ch, blk, 4.5)
    tube(p, (70, 186), (170, 180), 4, blk, width=1.2)
    p.stroke("M70,160 L120,174 M70,166 L120,178", "#5a3a22", 2.2)                           # the drive belt
    p.circle(120, 176, 6, "#8b9097", width=1.5)
    # the low tufted bench with its low curved back on two little uprights
    tube(p, (100, 170), (100, 156), 4, blk, width=1.2); tube(p, (148, 170), (148, 156), 4, blk, width=1.2)
    p.shape([(88, 156), (92, 146), (150, 144), (156, 152), (150, 158), (92, 160)], leather, t=.6, width=2)
    p.shape([(88, 150), (84, 128), (92, 120), (100, 126), (100, 148)], leather, t=.7, width=2)
    p.path(circles_d([(106, 151), (118, 150), (130, 150), (142, 150), (91, 132), (93, 142)], 1.3), "#7a5a48", line=False)
    # the fork, the small front wheel, the vertical tiller with its crank handle
    tube(p, (196, 140), (202, 204), 4.5, blk, width=1.2)
    bike_wheel(p, 202, 204, 27, tw=5, spokes=18, tyre="#3a3836", rim="#9a9ea4")
    tube(p, (194, 146), (190, 104), 4, blk, width=1.2)
    tube(p, (190, 104), (172, 104), 4, blk, width=1.2)
    tube(p, (172, 104), (172, 96), 5, "#8a5a32", width=1.2)
    p.blob(204, 150, 5, 6, BRASS, width=1.8)


def first_motor_car(p):
    p.shadow(128, 214)
    blk, wood = "#2c2b2e", "#7b4f2c"
    bike_wheel(p, 80, 184, 45, tw=5, spokes=28, tyre="#3a3836", rim="#9a9ea4")
    # the tubular frame
    for a, b in [((80, 186), (150, 178)), ((150, 178), (198, 168)), ((80, 176), (196, 160))]:
        tube(p, a, b, 5, blk, width=1.5)
    tube(p, (196, 158), (202, 206), 5, blk, width=1.5)
    bike_wheel(p, 202, 204, 25, tw=5, spokes=18, tyre="#3a3836", rim="#9a9ea4")
    # the engine at the back with its horizontal flywheel (seen edge-on), the belt to the countershaft
    rect(p, 26, 146, 40, 24, "#8b9097", r=3)
    p.blob(46, 176, 30, 5, "#55585e", width=2)
    p.limb((44, 146), (44, 118), 10, 8, "#b5793a", width=2)                      # water/vapour pipe
    p.stroke("M60,152 L116,160 M60,160 L116,166", "#5a3a22", 2.5)
    p.circle(116, 163, 7, "#8b9097", width=1.5)
    # the seat box and the buttoned bench
    rect(p, 64, 136, 80, 30, wood, r=3)
    p.stroke("M70,151 H138", shade(wood, -.25), 1.4)
    p.shape([(70, 136), (66, 96), (80, 92), (84, 126), (134, 126), (140, 136)], blk, t=.5, width=2)
    for x in (74, 74, 100, 120):
        p.circle(x, 112 if x == 74 else 131, 1.5, "#55585e", line=False)
    # the steering tiller with its handle, a little brass lamp
    tube(p, (196, 160), (166, 104), 4.5, blk, width=1.2)
    tube(p, (166, 104), (150, 104), 5, "#8a5a32", width=1.2)
    p.blob(210, 150, 6, 7, BRASS, width=2)


def tourer_top(p, x0, x1, y_top, y_low, col="#262628"):
    """a folding canvas hood raised on its bows"""
    p.shape([(x0, y_low, 0), (x0 + 6, y_top + 10), (x0 + 22, y_top), (x1, y_top, 0), (x1, y_top + 8, 0), (x0 + 26, y_top + 10),
             (x0 + 16, y_low, 0)], col, t=.6)


@A("early-car", "Early car (1910s)", word="car")
def early_car(p):
    p.shadow(128, 220)
    blk, brass, wood = "#26272b", BRASS, "#6b4528"
    wheel(p, 62, 202, 29, "wood", tyre="#2e2c2b", rim=wood, spokes=12)
    wheel(p, 192, 202, 29, "wood", tyre="#2e2c2b", rim=wood, spokes=12)
    rect(p, 40, 176, 176, 7, blk, r=2, width=2)                                       # chassis
    # the tall tub with its doors, the cowl, the short bonnet, the brass radiator
    body(p, [(30, 178, 0), (28, 140), (36, 132, 0), (150, 132, 0), (156, 178, 0)], blk, t=.5)
    door(p, [(96, 136), (96, 174)], blk); door(p, [(126, 136), (126, 174)], blk)
    body(p, [(148, 178, 0), (150, 134, 0), (160, 128, 0), (162, 178, 0)], blk, t=.2)
    body(p, [(160, 138, 0), (210, 136, 0), (212, 176, 0), (160, 176, 0)], blk, t=.2)
    p.stroke(" ".join("M%d,146 v20" % x for x in range(170, 208, 7)), "#55575c", 1.5)
    rect(p, 208, 126, 12, 52, brass, r=3)
    p.stroke("M211,132 V172", shade(brass, .35), 2)
    sheen(p, 40, 140, 140, 140, 2, .3)
    # the long curved wings sweeping into the running board and up over the rear wheel
    wing = [(228, 200, 0), (224, 184), (210, 172), (190, 168), (172, 174), (158, 184), (148, 188, 0), (86, 188, 0), (80, 180),
            (66, 170), (48, 170), (34, 178), (26, 194, 0), (34, 196, 0), (40, 184), (52, 178), (66, 180), (76, 190), (80, 194, 0),
            (152, 194, 0), (166, 186), (180, 178), (196, 176), (212, 182), (220, 200, 0)]
    body(p, wing, blk, t=.6)
    # seats under the raised hood; the windscreen on the cowl; the hood strapped to its top
    p.shape([(40, 132), (42, 114), (60, 112), (62, 132)], "#5a2a22", t=.5, width=2)
    p.shape([(104, 132), (106, 116), (122, 114), (124, 132)], "#5a2a22", t=.5, width=2)
    tube(p, (156, 130), (156, 88), 3.5, brass, width=1.2)
    glass(p, [(150, 92, 0), (157, 92, 0), (157, 126, 0), (150, 126, 0)], width=1.5, glint=False)
    p.shape([(156, 84, 0), (156, 92, 0), (50, 96), (38, 106), (34, 134, 0), (26, 134, 0), (28, 102), (40, 88), (60, 84)], "#262628", t=.6)
    p.stroke("M96,94 V132 M60,92 L56,132", "#3a3a3e", 2)                                     # the bows
    p.stroke("M156,90 L150,94", brass, 2)
    tube(p, (140, 132), (148, 114), 3, blk, width=1)
    p.blob(146, 113, 8, 2.5, blk, width=1.5)
    p.blob(222, 150, 6, 8, brass, width=2)
    p.blob(160, 120, 4, 5, brass, width=1.5)


def early_car(p):
    p.shadow(128, 216)
    blk, brass, wood = "#26272b", BRASS, "#6b4528"
    wheel(p, 62, 202, 30, "wood", tyre="#2e2c2b", rim=wood, spokes=12)
    wheel(p, 192, 202, 30, "wood", tyre="#2e2c2b", rim=wood, spokes=12)
    # chassis and running board with its curved wings
    rect(p, 40, 178, 180, 8, blk, r=2, width=2)
    mudguard(p, 192, 202, 32, 186, 340, 7, blk, width=2)
    mudguard(p, 62, 202, 32, 200, 354, 7, blk, width=2)
    rect(p, 92, 184, 70, 5, blk, r=2, width=2)
    # the tall body tub, the short bonnet and the brass radiator
    tub = body(p, [(30, 178, 0), (28, 140), (36, 132, 0), (152, 132, 0), (158, 150), (160, 178, 0)], blk, t=.5)
    door(p, [(96, 136), (96, 176)], blk); door(p, [(126, 136), (126, 176)], blk)
    body(p, [(158, 140, 0), (210, 136, 0), (212, 178, 0), (158, 178, 0)], blk, t=.2)
    for x in range(170, 208, 7): p.stroke("M%d,146 v22" % x, "#55575c", 1.5)
    rect(p, 208, 128, 12, 52, brass, r=3)
    p.stroke("M211,134 V174", shade(brass, .35), 2)
    # the upright windscreen, the folding hood on its bows, the seats
    tube(p, (156, 132), (156, 92), 3.5, brass, width=1.2)
    glass(p, [(150, 96, 0), (158, 96, 0), (158, 128, 0), (150, 128, 0)], width=1.5, glint=False)
    p.shape([(40, 132), (42, 114), (60, 112), (62, 132)], "#5a2a22", t=.5, width=2)
    p.shape([(106, 132), (108, 116), (124, 114), (126, 132)], "#5a2a22", t=.5, width=2)
    tourer_top(p, 22, 150, 80, 134)
    tube(p, (140, 132), (150, 114), 3, blk, width=1)
    p.blob(148, 113, 8, 2.5, blk, width=1.5)                                          # the wheel, edge-on
    # brass lamps
    p.blob(222, 150, 6, 8, brass, width=2)
    p.blob(160, 120, 4, 5, brass, width=1.5)
    sheen(p, 40, 140, 140, 140, 2, .3)


@A("vintage-roadster", "1920s roadster", word="car")
def vintage_roadster(p):
    p.shadow(128, 226)
    cream, maroon, blk = "#ece0c2", "#7c2630", "#2a2a2e"
    rect(p, 18, 150, 13, 46, TYRE, r=6)                                                # the spare on the tail, edge-on
    p.stroke("M21,156 V190 M25,154 V192 M29,156 V190", shade(TYRE, .3), 1.4)
    wheel(p, 60, 204, 27, "wire", tyre=TYRE, rim=CHROME, spokes=24)
    wheel(p, 196, 204, 27, "wire", tyre=TYRE, rim=CHROME, spokes=24)
    # long sweeping wings joined by the running board
    wing = [(238, 204, 0), (234, 186), (220, 172), (198, 166), (176, 170), (160, 180), (144, 192), (124, 198), (92, 198), (84, 188),
            (72, 176), (54, 172), (38, 178), (30, 192), (28, 202, 0), (38, 202, 0), (42, 190), (54, 182), (70, 186), (80, 198),
            (90, 206, 0), (126, 206), (148, 200), (164, 188), (180, 178), (198, 175), (216, 180), (228, 204, 0)]
    body(p, wing, blk, t=.6)
    # the low two-seat tub (maroon) and the long cream bonnet with louvres
    body(p, [(30, 184, 0), (32, 162), (40, 150), (60, 146), (114, 148, 0), (118, 180, 0), (88, 186, 0)], maroon, t=.6)
    bon = body(p, [(114, 146, 0), (214, 150, 0), (216, 178, 0), (116, 182, 0)], cream, t=.2)
    with p.clip(bon):
        for x in range(150, 206, 8): p.stroke("M%d,156 v16" % x, shade(cream, -.3), 2)
    sheen(p, 120, 151, 210, 154, 2.5, .6)
    rect(p, 212, 142, 12, 40, CHROME, r=3)
    p.stroke("M216,148 V176 M220,148 V176", shade(CHROME, -.35), 1.4)
    # windscreen, seat back, steering wheel, the big lamp
    glass(p, [(110, 148, 0), (112, 124, 0), (120, 124, 0), (118, 148, 0)], width=1.5, glint=False)
    p.shape([(52, 148), (54, 130), (78, 128), (80, 148)], "#3e2a22", t=.5, width=2)
    tube(p, (106, 148), (98, 132), 3, blk, width=1)
    p.blob(96, 131, 8, 2.5, blk, width=1.5)
    lamp(p, 228, 160, 7, 8, col="#f4f2ea")
    p.stroke("M34,166 H112", cream, 2.5)


@A("saloon-1930s", "1930s saloon", word="car")
def saloon_1930s(p):
    p.shadow(128, 224)
    grn, blk = "#2f5a4a", "#232427"
    wheel(p, 64, 204, 28, "hub", tyre=TYRE, rim="#2e3a35", rim_r=.6)
    wheel(p, 190, 204, 28, "hub", tyre=TYRE, rim="#2e3a35", rim_r=.6)
    for cx in (64, 190): p.circle(cx, 204, 9, CHROME, width=1.5)
    # the upright body with its bustle boot
    bd = body(p, [(24, 186, 0), (20, 160), (28, 140), (44, 132), (50, 102), (62, 90), (140, 88), (152, 96), (160, 130, 0),
                  (216, 134, 0), (220, 182, 0), (34, 186, 0)], grn, t=.6)
    glass(p, [(62, 98), (98, 96, 0), (98, 128, 0), (58, 128, 0)], t=.4, width=2)
    glass(p, [(104, 96, 0), (142, 96), (150, 128, 0), (104, 128, 0)], t=.4, width=2)
    door(p, [(100, 94), (100, 180)], grn); door(p, [(152, 130), (152, 180)], grn)
    handle(p, 88, 140, grn); handle(p, 140, 140, grn)
    with p.clip(bd):
        for x in range(170, 212, 7): p.stroke("M%d,142 v18" % x, shade(grn, -.25), 2)
    sheen(p, 30, 138, 216, 138, 2, .35)
    # the flared wings, the running board, the radiator shell and the bucket lamp on the wing
    wing = [(236, 200, 0), (232, 184), (220, 172), (196, 168), (176, 174), (160, 190), (150, 196, 0), (98, 196, 0), (92, 184),
            (80, 174), (60, 170), (42, 176), (30, 190), (28, 200, 0), (38, 202, 0), (44, 190), (64, 182), (82, 190),
            (88, 204, 0), (160, 204, 0), (176, 186), (196, 180), (218, 188), (226, 200, 0)]
    body(p, wing, blk, t=.6)
    rect(p, 214, 128, 10, 54, CHROME, r=3)
    p.stroke("M217,134 V176 M221,134 V176", shade(CHROME, -.35), 1.4)
    lamp(p, 214, 158, 8, 8, col="#f4f2ea")
    bumper(p, 222, 188, 14, 6); bumper(p, 14, 188, 16, 6)


def shell(p, col, top, rw, fw, R, ybot, t=.5, skirt=False):
    """a modern unit body: `top` runs from the rear foot over the roof to the front foot; the bottom gets the two
    wheel arches (skirt: the rear arch closed, the wheel half hidden)"""
    pts = list(top) + arch(fw, ybot, R) + ([] if skirt else arch(rw, ybot, R))
    return body(p, pts, col, t=t)


def greenhouse(p, pts, col, pillars=(), glass_col=GLASS):
    """the side glass (the whole daylight opening), then the pillars over it in the body colour"""
    d = glass(p, pts, glass_col, t=.35)
    with p.clip(d):
        for a, b, w in pillars:
            p.path(limb_d(a, b, w, w, end=False), col, line=outline(col), width=1.5)
    return d


def wheels(p, xs, cy, r, kind="alloy", liner=None, **kw):
    """wheels at xs; liner=(R, y): first darken the wheel arches (radius R, centre height y) so no light shows round
    the tyres"""
    if liner:
        R, y = liner
        for x in xs:
            p.path("M%s,%s A%s,%s 0 0 1 %s,%s Z" % (f(x - R + 1), f(y), f(R - 1), f(R - 1), f(x + R - 1), f(y)), "#2a2a2e", line=False)
    for x in xs: wheel(p, x, cy, r, kind, **kw)


@A("car", "Car", "items/modern/vehicles/car", "car")
def car(p):
    p.shadow(128, 222)
    red = "#d0372e"
    wheels(p, (66, 186), 208, 23, "alloy", liner=(27, 206))
    d = shell(p, red, [(28, 206, 0), (22, 178), (24, 150), (36, 132), (60, 114), (100, 108), (140, 110), (168, 136), (204, 142),
                       (226, 152), (234, 172), (232, 200), (226, 206, 0)], 66, 186, 27, 206)
    with p.clip(d):
        p.path(rrect_d(10, 192, 240, 30), shade(red, -.2), line=False)
    sheen(p, 40, 148, 200, 146, 2.5, .4)
    greenhouse(p, [(42, 138, 0), (62, 120), (100, 114), (136, 116), (160, 138, 0)], red,
               [((108, 112), (106, 142), 7), ((54, 116), (60, 142), 9)])
    door(p, [(106, 140), (106, 200)], red); door(p, [(162, 138), (160, 196)], red)
    handle(p, 92, 148, red); handle(p, 146, 148, red)
    p.shape([(158, 132), (170, 128), (172, 138), (160, 140)], red, t=.4, width=2)            # mirror
    lamp(p, 224, 156, 9, 5, rot=18)
    lamp(p, 26, 150, 4, 9, TAIL)


def saloon_body(p, col, decor=None, rim=RIM):
    wheels(p, (64, 190), 208, 23, "alloy", rim=rim, liner=(27, 206))
    d = shell(p, col, [(24, 206, 0), (18, 182), (20, 160), (30, 148), (64, 142), (86, 114), (128, 106), (150, 110), (180, 140),
                       (214, 148), (236, 158), (240, 178), (238, 200), (232, 206, 0)], 64, 190, 27, 206)
    with p.clip(d):
        p.path(rrect_d(10, 194, 240, 30), shade(col, -.2), line=False)
        if decor: decor(d)
    sheen(p, 34, 152, 214, 152, 2.5, .4)
    greenhouse(p, [(70, 142, 0), (90, 118), (128, 112), (150, 116), (174, 142, 0)], col,
               [((126, 108), (124, 146), 7)])
    door(p, [(124, 146), (124, 200)], col); door(p, [(176, 144), (174, 198)], col); door(p, [(72, 144), (76, 198)], col)
    handle(p, 108, 152, col); handle(p, 160, 152, col)
    p.shape([(172, 138), (184, 134), (186, 144), (174, 146)], col, t=.4, width=2)
    lamp(p, 230, 162, 9, 5, rot=12)
    lamp(p, 20, 158, 4, 7, TAIL)
    return d


@A("saloon", "Saloon car", "items/modern/vehicles/saloon", "car")
def saloon(p):
    p.shadow(128, 226)
    saloon_body(p, "#5f86ad")


@A("taxi", "Taxi", "items/modern/vehicles/taxi", "taxi")
def taxi(p):
    p.shadow(128, 226)
    yel = "#f2c21b"

    def chequer(d):
        p.path(" ".join(rrect_d(16 + i * 8, 166 + row * 6, 8, 6) for i in range(30) for row in (0, 1) if (i + row) % 2 == 0), "#26272b", line=False)
    saloon_body(p, yel, chequer)
    # the roof sign
    rect(p, 116, 104, 6, 6, "#26272b", width=1.5)
    rect(p, 98, 88, 42, 16, "#fbf3d0", r=4)
    rect(p, 104, 92, 30, 8, yel, r=2, line=False)


@A("police-car", "Police car", word="police")
def police_car(p):
    p.shadow(128, 226)
    wht, blue = "#f2f3f5", "#2856a8"

    def stripes(d):
        p.path(poly([(10, 160), (250, 160), (250, 178), (10, 178)]), blue, line=False)
        p.path(poly([(10, 180), (250, 180), (250, 184), (10, 184)]), "#f2c21b", line=False)
    saloon_body(p, wht, stripes)
    # the light bar on the roof
    rect(p, 96, 98, 50, 9, "#3a3b40", r=3, width=2)
    rect(p, 98, 92, 22, 8, "#3d7fe0", r=3, width=1.5)
    rect(p, 122, 92, 22, 8, "#e04040", r=3, width=1.5)
    p.blob(106, 94, 4, 1.5, "#ffffff", line=False, opacity=.8)


@A("sports-car", "Sports car", word="car")
def sports_car(p):
    p.shadow(128, 228)
    yel = "#f2c21b"
    wheels(p, (60, 196), 208, 24, "alloy", rim="#9aa0a8", rim_r=.7, spokes=10, liner=(28, 204))
    d = shell(p, yel, [(20, 204, 0), (14, 186), (16, 168), (24, 158, 0), (60, 154), (90, 136), (114, 128), (134, 130),
                       (166, 154), (214, 164), (240, 178), (244, 196), (238, 204, 0)], 60, 196, 28, 204)
    with p.clip(d):
        p.path(rrect_d(10, 196, 240, 30), shade(yel, -.25), line=False)
        p.path(smooth([(78, 168), (104, 164), (100, 186), (82, 186)]), "#26272b", line=False)   # side intake
    sheen(p, 28, 162, 220, 170, 2.5, .5)
    greenhouse(p, [(90, 154, 0), (112, 136), (132, 136), (160, 156, 0)], yel, [((112, 134), (106, 156), 5)])
    door(p, [(106, 156), (102, 196)], yel); door(p, [(162, 158), (160, 194)], yel)
    p.shape([(14, 158, 0), (40, 156), (40, 151, 0), (16, 150, 0)], "#26272b", t=.3, width=2)   # spoiler lip
    lamp(p, 228, 176, 10, 4, rot=22)
    lamp(p, 20, 170, 3, 6, TAIL)


@A("suv", "SUV", word="car")
def suv(p):
    p.shadow(128, 226)
    grn = "#3e6b55"
    wheels(p, (62, 194), 204, 27, "alloy", rim_r=.66, liner=(32, 198))
    d = shell(p, grn, [(22, 198, 0), (16, 170), (16, 110), (24, 94), (60, 88), (148, 88), (158, 94), (184, 130), (222, 138),
                       (238, 148), (240, 182), (236, 198, 0)], 62, 194, 32, 198)
    with p.clip(d):
        p.path(rrect_d(8, 182, 240, 30), "#38393e", line=False)
    for cx in (62, 194): mudguard(p, cx, 198, 31, 180, 360, 6, "#38393e", width=2)
    sheen(p, 24, 142, 224, 144, 2.5, .4)
    greenhouse(p, [(24, 130, 0), (26, 102), (144, 98), (154, 104), (178, 132, 0)], grn,
               [((70, 96), (70, 134), 8), ((122, 96), (120, 134), 7)])
    door(p, [(120, 134), (120, 184)], grn); door(p, [(70, 134), (72, 184)], grn); door(p, [(180, 134), (176, 182)], grn)
    handle(p, 104, 142, grn); handle(p, 158, 142, grn)
    rect(p, 30, 80, 118, 5, "#2b2c30", r=2, width=1.5)                                    # roof rails
    for x in (36, 140): rect(p, x, 84, 6, 5, "#2b2c30", width=1.2)
    p.shape([(176, 128), (190, 124), (192, 136), (178, 138)], grn, t=.4, width=2)
    lamp(p, 230, 150, 9, 5, rot=10)
    lamp(p, 18, 124, 3.5, 10, TAIL)


@A("car-1950s-fins", "1950s car with fins", word="car")
def car_1950s_fins(p):
    p.shadow(128, 230)
    pink, roof = "#e98aa7", "#f6f1e8"
    wheel(p, 70, 208, 24, "hub", rim=CHROME, white=True, rim_r=.5)
    wheel(p, 188, 208, 24, "hub", rim=CHROME, white=True, rim_r=.5)
    top = [(14, 204, 0), (10, 184), (12, 158), (16, 132, 0), (52, 146), (84, 148), (100, 126), (150, 122), (172, 146),
           (226, 150), (244, 160), (246, 186), (242, 204, 0)]
    pts = top + arch(188, 204, 28) + [(40, 206, 0)]
    d = body(p, pts, pink, t=.5)
    with p.clip(d):
        p.path(poly([(80, 100), (180, 100), (180, 148), (80, 150)]), roof, line=outline(pink), width=1.5)
        p.path(smooth([(40, 170), (120, 166), (200, 166), (224, 170), (200, 176), (120, 176), (40, 180)]), roof, line=False)
    p.stroke("M18,168 C60,166 140,164 230,164", outline(CHROME), 4.5); p.stroke("M18,168 C60,166 140,164 230,164", CHROME, 2.5)
    sheen(p, 30, 156, 220, 156, 2, .4)
    greenhouse(p, [(90, 148, 0), (104, 130), (150, 128), (168, 148, 0)], roof, [((128, 126), (128, 150), 4)])
    door(p, [(122, 150), (122, 200)], pink); handle(p, 108, 156, pink)
    lamp(p, 15, 148, 3, 10, TAIL)
    lamp(p, 242, 164, 4, 5)
    bumper(p, 226, 190, 24, 9); bumper(p, 4, 190, 26, 9)
    # the wrap-round windscreen's corner post
    tube(p, (170, 146), (160, 128), 3, CHROME, width=1)


@A("rear-engine-small-car", "Rear-engine small car (1940s)", word="car")
def rear_engine_small_car(p):
    p.shadow(128, 216)
    blue = "#7fa9c9"
    wheels(p, (72, 184), 208, 23, "hub", rim=shade(blue, .1), rim_r=.58)
    for x in (72, 184): p.circle(x, 208, 7, CHROME, width=1.5)
    # the domed body
    bd = body(p, [(32, 196, 0), (30, 170), (44, 138), (70, 106), (110, 94), (146, 104), (168, 136), (206, 160), (222, 178),
                  (222, 196, 0)], blue, t=.8)
    glass(p, [(62, 134, 0), (82, 110), (108, 104), (110, 134, 0)], t=.5, width=2)
    glass(p, [(116, 104), (138, 108), (156, 134, 0), (116, 134, 0)], t=.5, width=2)
    door(p, [(114, 106), (116, 136), (118, 192)], blue); door(p, [(160, 138), (166, 190)], blue)
    handle(p, 140, 144, blue)
    with p.clip(bd):
        for x in (40, 46, 52): p.stroke("M%d,150 l8,-14" % x, shade(blue, -.35), 2)        # engine-lid louvres
    sheen(p, 70, 120, 150, 118, 2, .35)
    # the separate round wings and the running board
    rect(p, 92, 196, 66, 6, "#3a3b40", r=2, width=2)
    for cx, a0, a1 in ((72, 180, 352), (184, 188, 360)):
        p.path(smooth([(cx - 34, 204, 0), (cx - 30, 186), (cx - 16, 174), (cx + 4, 172), (cx + 22, 178), (cx + 32, 192), (cx + 34, 204, 0),
                       (cx + 24, 204, 0), (cx + 20, 192), (cx + 6, 184), (cx - 10, 184), (cx - 22, 192), (cx - 24, 204, 0)], t=.6), blue)
    lamp(p, 204, 178, 6, 7)
    lamp(p, 46, 180, 3, 5, TAIL)
    bumper(p, 214, 192, 14, 5); bumper(p, 22, 192, 14, 5)


@A("racing-car", "Racing car", word="car")
def racing_car(p):
    p.shadow(132, 236)
    red, blk, wht = "#d3262e", "#26272b", "#f4f4f4"
    # the rear wing on short endplates, just behind and above the rear tyre
    rect(p, 30, 186, 4, 18, blk, width=1.5)
    body(p, [(14, 176, 0), (48, 174, 0), (48, 184, 0), (14, 186, 0)], red, t=.2, width=2)
    rect(p, 12, 170, 7, 28, blk, r=1.5, width=1.8)
    # the long low fuselage: engine cover rising to the airbox over the driver's head, a thin nose sloping down
    fus = body(p, [(34, 212, 0), (32, 200), (46, 192), (84, 186), (96, 168), (108, 164), (116, 182), (146, 188), (180, 196),
                   (216, 204), (244, 210), (244, 214, 0), (200, 216), (120, 216), (40, 216, 0)], red, t=.5)
    with p.clip(fus):
        p.path(poly([(0, 206), (256, 208), (256, 230), (0, 230)]), blk, line=False)
        p.path(poly([(0, 200), (256, 204), (256, 208), (0, 206)]), wht, line=False)
    p.blob(103, 171, 4, 3, blk, line=False)                                                 # airbox intake
    # the sidepod between the wheels
    body(p, [(64, 194), (84, 190, 0), (150, 194), (158, 206, 0), (66, 208, 0)], shade(red, -.12), t=.4, width=2)
    p.stroke("M86,198 H146", blk, 3)
    # the driver: a helmet low in the cockpit, the cockpit rim in front of it
    p.blob(124, 180, 8, 7.5, wht, width=2)
    p.path(poly([(125, 176), (132, 176), (132, 181), (126, 182)]), "#2b3a55", line=False)
    p.stroke("M116,184 C124,188 138,188 146,188", outline(red), 2.5)
    # the open wheels and the front wing ahead of the front wheel
    wheel(p, 60, 214, 18, "hub", tyre="#232326", rim="#3a3c42", rim_r=.6)
    wheel(p, 198, 215, 17, "hub", tyre="#232326", rim="#3a3c42", rim_r=.6)
    body(p, [(220, 218, 0), (250, 216, 0), (250, 222, 0), (220, 224, 0)], blk, t=.2, width=2)
    rect(p, 240, 206, 8, 18, red, r=1.5, width=1.8)


def racing_car(p):
    p.shadow(128, 232)
    red, blk = "#d3262e", "#26272b"
    # rear wing on its pylons, behind everything
    tube(p, (30, 150), (40, 186), 5, blk, width=1.5)
    body(p, [(12, 128, 0), (50, 124, 0), (52, 134, 0), (14, 140, 0)], red, t=.2)
    rect(p, 10, 122, 8, 32, blk, r=1, width=2)
    # the far wheels (dark), then the fuselage, then the near wheels
    wheel(p, 62, 200, 30, "hub", tyre="#232326", rim="#3a3c42", rim_r=.55)
    fus = body(p, [(28, 196, 0), (32, 178), (64, 160), (92, 140), (110, 138), (124, 156), (160, 164), (210, 180), (246, 196),
                   (244, 206, 0), (150, 206), (90, 208), (30, 208, 0)], red, t=.5)
    with p.clip(fus):
        p.path(poly([(0, 188), (256, 194), (256, 220), (0, 220)]), "#f4f4f4", line=False)
        p.path(poly([(0, 196), (256, 200), (256, 220), (0, 220)]), blk, line=False)
    sheen(p, 130, 168, 220, 184, 2.5, .5)
    # sidepod, airbox, the driver's helmet
    body(p, [(66, 174), (110, 166, 0), (150, 172), (150, 194, 0), (66, 196, 0)], shade(red, -.12), t=.4, width=2)
    p.path(smooth([(84, 186), (110, 176), (140, 178), (140, 190), (84, 192)]), blk, line=False)
    p.blob(124, 148, 13, 12, "#f4f4f4", width=2)
    p.path(smooth([(126, 142), (138, 142), (138, 150), (128, 152)], t=.4), "#2b3a55", width=1.5)
    p.stroke("M112,154 C118,146 126,138 136,138", "#f2c21b", 3)
    # front wing with its endplate
    body(p, [(206, 212, 0), (250, 212, 0), (250, 220, 0), (208, 222, 0)], blk, t=.2)
    rect(p, 236, 200, 10, 22, red, r=1.5, width=2)
    wheel(p, 62, 200, 30, "hub", tyre="#232326", rim="#3a3c42", rim_r=.55)
    wheel(p, 196, 206, 25, "hub", tyre="#232326", rim="#3a3c42", rim_r=.55)
    tube(p, (176, 182), (196, 206), 3, blk, width=1)                                      # suspension arm
    for x, y, r in ((62, 200, 30), (196, 206, 25)):
        p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(x - r + 3), f(y), f(r - 3), f(r - 3), f(x), f(y - r + 3)), "#f2c21b", 2.5, .9)


@A("open-off-roader", "Open off-road car (1940s)", word="car")
def open_off_roader(p):
    p.shadow(124, 226)
    olive, dk = "#66703e", "#3b4126"
    wheels(p, (62, 192), 204, 28, "steel", rim=olive, tread=18, rim_r=.55)
    # the flat-sided tub with its door cut-out, simple wheel cut-outs
    tub = body(p, [(26, 192, 0), (26, 146, 0), (88, 146, 0), (98, 162, 0), (122, 162, 0), (130, 146, 0), (142, 146, 0), (142, 192, 0)]
               + arch(62, 192, 32), olive, t=.2)
    p.stroke("M30,156 H86", shade(olive, -.25), 1.6)
    # bonnet, the flat-topped front wing from the cowl to the grille, the slotted grille with the lamp in it
    rect(p, 136, 144, 78, 16, olive, r=2)
    body(p, [(140, 192, 0), (140, 160, 0), (216, 160, 0), (218, 176, 0), (226, 192, 0)] + arch(192, 192, 32), olive, t=.2)
    for cx in (62, 192):
        p.stroke("M%s,192 A32,32 0 0 1 %s,192" % (f(cx - 32), f(cx + 32)), dk, 3)        # the flare's edge
    grille = rect(p, 212, 142, 12, 50, shade(olive, -.08), r=2)
    p.stroke(" ".join("M%d,%d V%d" % (x, 168, 188) for x in (215, 218, 221)), dk, 1.6)
    lamp(p, 218, 155, 4.5, 5)
    # the spare on the tail, edge-on
    rect(p, 12, 140, 16, 52, TYRE, r=7)
    p.stroke("M15,148 V184 M20,146 V186 M25,148 V184", shade(TYRE, .3), 1.5)
    # the upright screen frame on the cowl, seat backs, steering wheel
    body(p, [(132, 146, 0), (136, 104, 0), (144, 104, 0), (142, 146, 0)], olive, t=.2, width=2)
    glass(p, [(136, 142, 0), (138, 110, 0), (141, 110, 0), (140, 142, 0)], width=1.2, glint=False)
    p.shape([(52, 146), (54, 120), (78, 118), (80, 146)], "#4b4a3a", t=.5, width=2)
    p.shape([(98, 148), (100, 124), (118, 122), (120, 148)], "#4b4a3a", t=.5, width=2)
    tube(p, (132, 146), (122, 128), 3, "#2a2a2e", width=1)
    p.blob(120, 127, 9, 2.5, "#2a2a2e", width=1.5)


def open_off_roader(p):
    p.shadow(128, 226)
    olive = "#66703e"
    wheels(p, (62, 202), 202, 27, "steel", rim=olive, tread=18, rim_r=.55, liner=(33, 186))
    # the flat tub with the low cut-out where the doors would be
    tub = body(p, [(26, 186, 0), (26, 144, 0), (88, 144, 0), (98, 160, 0), (122, 160, 0), (130, 144, 0), (212, 146, 0), (214, 184, 0),
                   (202, 186, 0)] + arch(202, 186, 33) + arch(62, 186, 33), olive, t=.2)
    p.stroke("M30,154 H86 M132,154 H208", shade(olive, -.25), 1.6)
    # the flat front wing, the bonnet, the grille edge
    body(p, [(150, 168, 0), (226, 166, 0), (228, 174, 0), (150, 176, 0)], olive, t=.2)
    rect(p, 208, 144, 10, 40, shade(olive, -.12), r=2)
    # fold-down windscreen frame, seat backs, the steering wheel
    body(p, [(126, 144, 0), (132, 100, 0), (140, 100, 0), (136, 144, 0)], olive, t=.2, width=2)
    glass(p, [(130, 140, 0), (134, 106, 0), (138, 106, 0), (135, 140, 0)], width=1.2, glint=False)
    p.shape([(56, 144), (58, 120), (80, 118), (82, 144)], "#4b4a3a", t=.5, width=2)
    p.shape([(98, 146), (100, 124), (118, 122), (120, 146)], "#4b4a3a", t=.5, width=2)
    tube(p, (128, 142), (120, 126), 3, "#2a2a2e", width=1)
    p.blob(118, 125, 9, 2.5, "#2a2a2e", width=1.5)
    lamp(p, 214, 158, 5, 5)
    rect(p, 12, 140, 16, 52, TYRE, r=7)                                                     # the spare on the tail, edge-on
    p.stroke("M15,148 V184 M20,146 V186 M25,148 V184", shade(TYRE, .3), 1.5)


@A("pickup", "Pickup truck", word="car")
def pickup(p):
    p.shadow(128, 228)
    blue = "#3a6ea5"
    wheels(p, (60, 196), 204, 27, "steel", rim="#c9ced4", liner=(32, 198))
    top = [(16, 198, 0), (14, 146, 0), (118, 146, 0), (120, 98, 0), (164, 96), (176, 100), (194, 132), (226, 136), (240, 146),
           (242, 182), (238, 198, 0)]
    d = shell(p, blue, top, 60, 196, 32, 198, t=.3)
    with p.clip(d):
        p.path(rrect_d(8, 184, 240, 30), shade(blue, -.25), line=False)
    sheen(p, 20, 152, 230, 150, 2.5, .4)
    # the load bed: its inside seen over the side, the tailgate line
    rect(p, 18, 140, 98, 8, shade(blue, -.3), r=2, width=2)
    door(p, [(30, 150), (30, 184)], blue)
    greenhouse(p, [(126, 132, 0), (126, 104), (162, 102), (172, 106), (188, 132, 0)], blue, [((152, 100), (150, 134), 7)])
    door(p, [(122, 102), (122, 186)], blue); door(p, [(150, 134), (150, 186)], blue); door(p, [(190, 134), (188, 184)], blue)
    handle(p, 136, 144, blue); handle(p, 176, 144, blue)
    p.shape([(186, 128), (198, 124), (200, 134), (188, 136)], blue, t=.4, width=2)
    lamp(p, 234, 150, 7, 6)
    lamp(p, 16, 156, 3, 8, TAIL)
    bumper(p, 226, 182, 20, 8); bumper(p, 8, 186, 16, 8)


@A("caravan", "Caravan", word="caravan")
def caravan(p):
    p.shadow(120, 210)
    wht, band = "#f4f1e8", "#c9752f"
    # the A-frame drawbar, the hitch and the jockey wheel
    for y in (198, 204): tube(p, (178, y), (236, 202), 5, "#55585e", width=1.5)
    rect(p, 232, 196, 12, 10, "#3a3b40", r=4, width=2)
    tube(p, (214, 196), (214, 218), 5, "#8b9097", width=1.5)
    wheel(p, 214, 224, 7, "hub", rim="#c9ced4")
    wheel(p, 112, 210, 22, "steel", rim="#c9ced4")
    bd = body(p, [(14, 200, 0), (10, 120), (18, 74), (40, 64), (172, 64), (194, 74), (204, 120), (200, 200, 0)] + arch(112, 200, 26),
              wht, t=.5)
    with p.clip(bd):
        p.path(poly([(0, 160), (256, 160), (256, 172), (0, 172)]), band, line=False)
        p.path(poly([(0, 176), (256, 176), (256, 180), (0, 180)]), shade(band, -.2), line=False)
        p.path(poly([(0, 192), (256, 192), (256, 210), (0, 210)]), shade(wht, -.12), line=False)
    # windows: the wide sloped front one, side ones, the door with its own little window
    glass(p, [(186, 84), (196, 92), (200, 130, 0), (180, 130, 0), (178, 90)], t=.5, width=2)
    glass(p, [(102, 90, 0), (160, 90, 0), (160, 130, 0), (102, 130, 0)], t=.2, width=2)
    glass(p, [(20, 90, 0), (40, 90, 0), (40, 130, 0), (20, 130, 0)], t=.2, width=2)
    rect(p, 56, 84, 34, 112, wht, r=3, width=2)
    glass(p, [(62, 92, 0), (84, 92, 0), (84, 120, 0), (62, 120, 0)], t=.2, width=1.8)
    handle(p, 80, 146, wht, w=7)
    rect(p, 74, 196, 22, 6, "#8b9097", r=1, width=1.5)                                  # step
    rect(p, 40, 58, 30, 8, shade(wht, -.1), r=3, width=2)                              # roof light
    lamp(p, 14, 186, 3, 5, TAIL)


@A("motorhome", "Motorhome", word="motorhome")
def motorhome(p):
    p.shadow(128, 226)
    wht, stripe = "#f4f3ef", "#3a7fae"
    wheels(p, (56, 196), 208, 23, "steel", rim="#c9ced4", liner=(27, 206))
    top = [(12, 206, 0), (10, 70), (18, 60), (206, 60), (214, 72), (212, 104, 0), (196, 106, 0), (214, 140), (236, 150),
           (242, 176), (240, 206, 0)]
    d = shell(p, wht, top, 56, 196, 27, 206, t=.3)
    with p.clip(d):
        p.path(smooth([(0, 150), (120, 146), (180, 132), (230, 128), (256, 128), (256, 140), (230, 140), (180, 146), (120, 160), (0, 162)]),
               stripe, line=False)
        p.path(rrect_d(0, 194, 256, 20), shade(wht, -.15), line=False)
    # windows: over-cab bed, cab, two habitation windows, the door
    glass(p, [(178, 72, 0), (206, 72), (206, 94, 0), (178, 94, 0)], t=.3, width=2)
    greenhouse(p, [(176, 136, 0), (176, 110, 0), (198, 110), (214, 136, 0)], wht)
    glass(p, [(24, 84, 0), (60, 84, 0), (60, 118, 0), (24, 118, 0)], t=.2, width=2)
    glass(p, [(122, 84, 0), (160, 84, 0), (160, 118, 0), (122, 118, 0)], t=.2, width=2)
    rect(p, 82, 80, 28, 116, wht, r=3, width=2)
    glass(p, [(87, 88, 0), (105, 88, 0), (105, 114, 0), (87, 114, 0)], t=.2, width=1.6)
    door(p, [(172, 108), (172, 190)], wht)
    rect(p, 30, 50, 40, 10, shade(wht, -.1), r=3, width=2)
    lamp(p, 234, 156, 7, 5)
    lamp(p, 12, 170, 3, 8, TAIL)
    bumper(p, 224, 196, 20, 8, col="#55585e")


@A("camper-van", "Camper van", word="caravan")
def camper_van(p):
    p.shadow(128, 222)
    org, wht = "#e2792b", "#f5efe0"
    wheels(p, (66, 188), 210, 22, "hub", rim=wht, rim_r=.6, liner=(26, 206))
    top = [(22, 206, 0), (16, 170), (16, 104), (24, 84), (44, 76), (200, 76), (220, 84), (232, 110), (236, 150), (234, 206, 0)]
    d = shell(p, org, top, 66, 188, 26, 206, t=.6)
    with p.clip(d):     # white upper half; at the nose it dips into the V of the front
        p.path(smooth([(0, 60), (256, 60), (256, 190), (238, 186, 0), (214, 150), (196, 140), (0, 140, 0)], t=.5), wht, line=outline(org), width=1.5)
    for x0, x1 in ((24, 58), (64, 104), (110, 150)):
        glass(p, [(x0, 92, 0), (x1, 92, 0), (x1, 124, 0), (x0, 124, 0)], t=.2, width=2)
    greenhouse(p, [(166, 92, 0), (206, 92), (222, 112), (222, 124, 0), (166, 124, 0)], wht)
    door(p, [(160, 90), (160, 200)], org); door(p, [(110, 132), (110, 200)], org); door(p, [(156, 132), (156, 200)], org)
    handle(p, 168, 146, org); handle(p, 142, 146, org)
    for x in range(26, 60, 6): p.stroke("M%d,154 v10" % x, shade(org, -.35), 2)       # engine-bay louvres
    lamp(p, 230, 160, 6, 6)
    bumper(p, 224, 196, 18, 7); bumper(p, 10, 196, 18, 7)


@A("van", "Van", "items/modern/vehicles/van", "van")
def van(p):
    p.shadow(128, 226)
    wht = "#eef0ee"
    wheels(p, (58, 192), 208, 23, "steel", rim="#9aa0a6", liner=(27, 206))
    top = [(14, 206, 0), (12, 76), (20, 68), (166, 68), (176, 74), (204, 120), (230, 136), (240, 150), (242, 182), (238, 206, 0)]
    d = shell(p, wht, top, 58, 192, 27, 206, t=.4)
    with p.clip(d):
        p.path(rrect_d(0, 190, 256, 30), "#4a4c52", line=False)
    sheen(p, 18, 140, 230, 142, 2.5, .6)
    greenhouse(p, [(158, 132, 0), (158, 84, 0), (172, 84), (200, 130, 0)], wht)
    door(p, [(152, 76), (152, 190)], wht); door(p, [(202, 132), (200, 186)], wht)
    door(p, [(96, 76), (96, 190)], wht); door(p, [(92, 136), (150, 136)], wht)            # the sliding door and its rail
    handle(p, 166, 144, wht); handle(p, 100, 144, wht)
    p.shape([(196, 126), (210, 122), (212, 134), (198, 136)], wht, t=.4, width=2)
    lamp(p, 232, 152, 8, 5, rot=10)
    lamp(p, 14, 160, 3, 10, TAIL)


# ======================================================================================================================
# buses
# ======================================================================================================================
def bus_doors(p, x, y0, y1, col, w=24):
    rect(p, x, y0, w, y1 - y0, "#3a3d44", r=2, width=2)
    for k in (0, 1):
        glass(p, [(x + 3 + k * w / 2, y0 + 4, 0), (x - 2 + (k + 1) * w / 2, y0 + 4, 0), (x - 2 + (k + 1) * w / 2, y1 - 6, 0),
                  (x + 3 + k * w / 2, y1 - 6, 0)], t=.1, width=1.4, glint=k == 0)


@A("bus", "Bus", "items/modern/vehicles/bus", "bus")
def bus(p):
    p.shadow(128, 240)
    blue, wht = "#2f6db5", "#eef1f4"
    wheels(p, (62, 190), 214, 18, "steel", rim="#c9ced4", liner=(22, 210))
    top = [(8, 210, 0), (6, 92), (12, 82), (238, 82), (246, 92), (248, 210, 0)]
    d = shell(p, wht, top, 62, 190, 22, 210, t=.3)
    with p.clip(d):
        p.path(poly([(0, 160), (256, 160), (256, 220), (0, 220)]), blue, line=False)
        p.path(poly([(0, 154), (256, 154), (256, 160), (0, 160)]), "#f2c21b", line=False)
        p.path(rrect_d(0, 200, 256, 20), shade(blue, -.25), line=False)
    window_row(p, 14, 108, 96, 146, 3, gap=5, col="#9fc0d4")
    window_row(p, 140, 208, 96, 146, 2, gap=5, col="#9fc0d4")
    bus_doors(p, 112, 96, 206, wht, w=24)
    bus_doors(p, 214, 96, 206, wht, w=24)
    glass(p, [(240, 92, 0), (246, 94), (246, 150, 0), (240, 150, 0)], width=1.8)            # the edge of the windscreen
    rect(p, 30, 76, 60, 8, shade(wht, -.1), r=3, width=2)                                    # roof pod
    rect(p, 150, 86, 60, 7, "#26272b", r=2, width=1.5)                                       # destination blind (blank)
    lamp(p, 244, 190, 4, 5)
    lamp(p, 8, 180, 3, 8, TAIL)


@A("double-decker", "Double-decker bus", word="bus")
def double_decker(p):
    p.shadow(128, 216)
    red = "#c8292b"
    wheels(p, (70, 190), 214, 18, "steel", rim="#c9ced4", liner=(22, 210))
    top = [(24, 210, 0), (22, 44), (34, 30), (222, 30), (232, 40), (234, 210, 0)]
    d = shell(p, red, top, 70, 190, 22, 210, t=.4)
    with p.clip(d):
        p.path(poly([(0, 116), (256, 116), (256, 124), (0, 124)]), "#f2efe6", line=False)
        p.path(rrect_d(0, 198, 256, 20), shade(red, -.25), line=False)
    window_row(p, 32, 222, 42, 90, 5, gap=5, col="#9fc0d4")                                  # upper deck
    window_row(p, 32, 180, 134, 178, 4, gap=5, col="#9fc0d4")                                # lower deck
    glass(p, [(222, 134, 0), (232, 136), (232, 180, 0), (222, 180, 0)], width=1.8)
    rect(p, 186, 130, 30, 76, "#3a3d44", r=2, width=2)                                      # the entrance doors
    for k in (0, 1):
        glass(p, [(190 + k * 13, 134, 0), (200 + k * 13, 134, 0), (200 + k * 13, 200, 0), (190 + k * 13, 200, 0)], t=.1, width=1.3, glint=k == 0)
    rect(p, 120, 98, 70, 12, "#26272b", r=2, width=1.5)                                     # blank destination blind
    sheen(p, 30, 104, 224, 104, 3, .25)
    lamp(p, 232, 192, 3, 5)
    lamp(p, 24, 186, 3, 7, TAIL)


@A("coach", "Coach", "items/modern/vehicles/coach", "bus")
def coach(p):
    p.shadow(128, 240)
    silv, teal = "#d9dde2", "#2a8a96"
    wheels(p, (40, 68, 190), 214, 18, "alloy", rim="#c9ced4")
    top = [(8, 210, 0), (6, 76), (16, 62), (214, 62), (234, 70), (246, 116), (248, 210, 0)]
    tandem_arch = [(90, 210, 0), (88, 198), (80, 190), (68, 188), (40, 188), (28, 190), (20, 198), (18, 210, 0)]
    d = body(p, list(top) + arch(190, 210, 22) + tandem_arch, silv, t=.3)
    with p.clip(d):
        p.path(smooth([(0, 176), (120, 170), (200, 150), (256, 140), (256, 160), (200, 168), (120, 186), (0, 192)]), teal, line=False)
        p.path(rrect_d(0, 202, 256, 20), "#4a4c52", line=False)
    # one long band of tinted glass with thin posts, the raked windscreen
    g = glass(p, [(12, 76, 0), (216, 76), (232, 84), (238, 116), (238, 136, 0), (12, 136, 0)], col="#3d5f73", t=.3)
    with p.clip(g):
        for x in (54, 96, 138, 180): p.path(rrect_d(x, 70, 4, 70), silv, line=False)
    # luggage lockers and the front door
    for x in (96, 130, 164): door(p, [(x, 150), (x, 196)], silv)
    door(p, [(96, 150), (164, 150)], silv)
    rect(p, 216, 140, 22, 64, "#3a3d44", r=2, width=2)
    glass(p, [(219, 144, 0), (235, 144, 0), (235, 198, 0), (219, 198, 0)], col="#3d5f73", width=1.3)
    lamp(p, 244, 186, 4, 6)
    lamp(p, 8, 176, 3, 10, TAIL)


@A("school-bus", "School bus", word="bus")
def school_bus(p):
    p.shadow(128, 240)
    yel, blk = "#f3b51c", "#26272b"
    wheels(p, (64, 204), 212, 19, "steel", rim="#e9e6dc", liner=(24, 208))
    # the bonnet in front of the box body
    hood = [(184, 206, 0), (184, 132, 0), (206, 134), (232, 146), (240, 160), (242, 208, 0)]
    d = body(p, hood + arch(204, 208, 24), yel, t=.4)
    rect(p, 236, 156, 8, 40, CHROME, r=2, width=2)
    lamp(p, 232, 150, 5, 5)
    top = [(12, 208, 0), (10, 82), (18, 72), (180, 72), (190, 82), (192, 208, 0)]
    bd = body(p, top + arch(64, 208, 24), yel, t=.3)
    with p.clip(bd):
        for y in (156, 174, 190): p.path(poly([(0, y), (256, y), (256, y + 4), (0, y + 4)]), blk, line=False)
    window_row(p, 18, 156, 90, 130, 6, gap=5, col="#a9c6d6")
    bus_doors(p, 160, 88, 200, yel, w=22)
    glass(p, [(186, 92, 0), (192, 96), (192, 130, 0), (186, 130, 0)], width=1.6, glint=False)
    p.path(poly([(150, 140), (155, 135), (162, 135), (167, 140), (167, 147), (162, 152), (155, 152), (150, 147)]), "#d6382c", width=1.8)
    p.stroke(poly([(152.5, 141), (156, 137.5), (161, 137.5), (164.5, 141), (164.5, 146), (161, 149.5), (156, 149.5), (152.5, 146)]), "#ffffff", 1)
    for x in (30, 90, 150): p.blob(x, 78, 4, 3, "#d6382c", width=1.2)
    bumper(p, 236, 198, 14, 8, col=blk)
    lamp(p, 10, 180, 3, 8, TAIL)


@A("trolleybus", "Trolleybus", word="trolleybus")
def trolleybus(p):
    p.shadow(128, 240)
    grn, crm = "#2f7a5a", "#efe6cc"
    # the overhead wires and the two trolley poles trailing back to them
    p.stroke("M0,16 H256 M0,26 H256", "#3a3b40", 2)
    tube(p, (176, 90), (52, 24), 4, "#3a3b40", width=1.2)
    tube(p, (172, 92), (42, 14), 4, "#55585e", width=1.2)
    for x, y in ((52, 25), (42, 15)): p.blob(x, y, 5, 3, "#26272b", width=1.2)
    wheels(p, (62, 190), 214, 18, "steel", rim="#c9ced4", liner=(22, 210))
    top = [(8, 210, 0), (6, 104), (14, 92), (236, 92), (246, 102), (248, 210, 0)]
    d = shell(p, grn, top, 62, 190, 22, 210, t=.3)
    with p.clip(d):
        p.path(poly([(0, 98), (256, 98), (256, 154), (0, 154)]), crm, line=False)
        p.path(rrect_d(0, 200, 256, 20), shade(grn, -.25), line=False)
    window_row(p, 14, 108, 104, 146, 3, gap=5, col="#a9c6d6")
    window_row(p, 140, 208, 104, 146, 2, gap=5, col="#a9c6d6")
    bus_doors(p, 112, 104, 206, crm, w=24)
    bus_doors(p, 214, 104, 206, crm, w=24)
    rect(p, 150, 84, 40, 10, "#55585e", r=3, width=2)                                    # pole base / roof gear
    lamp(p, 244, 188, 4, 5)
    lamp(p, 8, 178, 3, 8, TAIL)


@A("horse-omnibus", "Horse omnibus", "items/modern/carriages/omnibus", "bus")
def horse_omnibus(p):
    p.shadow(128, 244)
    grn, crm, wood = "#2f5a3e", "#efe2bd", "#8b5a32"
    horse(p, 118, .78, col="#5e3a22", far=True)
    with p.group("translate(0 58) scale(.75)"):
        wheel(p, 40, 198, 34, "wood", tyre=IRON, rim="#c8a03a", spokes=14)
        bd = body(p, [(8, 186, 0), (8, 102, 0), (124, 102, 0), (124, 180, 0), (100, 186, 0)], grn, t=.2)
        with p.clip(bd):
            p.path(poly([(0, 102), (256, 102), (256, 110), (0, 110)]), crm, line=False)
            p.path(poly([(0, 146), (256, 146), (256, 162), (0, 162)]), "#c8a03a", line=False)    # blank advertising board
        window_row(p, 14, 118, 114, 140, 4, gap=4, col="#bcd3de")
        rect(p, 4, 96, 124, 8, crm, r=2, width=2)
        rect(p, 30, 76, 80, 18, wood, r=3, width=2)
        p.stroke("M8,80 H124 M8,80 V96 M44,80 V96 M84,80 V96 M124,80 V96", "#26272b", 2)
        p.path(poly([(124, 84), (146, 84), (146, 94), (124, 98)]), wood, width=2)
        p.stroke("M138,94 L146,140", "#26272b", 3)
        p.stroke("M8,104 C-2,130 -2,160 6,186", "#26272b", 3)
        wheel(p, 112, 208, 24, "wood", tyre=IRON, rim="#c8a03a", spokes=12)
    tube(p, (92, 192), (206, 176), 4, wood, width=1.5)                                    # the pole to the horses
    horse(p, 110, .78, col="#7a4b2a")


def horse_omnibus(p):
    p.shadow(128, 244)
    grn, crm, wood = "#2f5a3e", "#efe2bd", "#8b5a32"
    wheel(p, 40, 198, 34, "wood", tyre=IRON, rim="#c8a03a", spokes=14)
    # the saloon box with its row of windows
    bd = body(p, [(8, 186, 0), (8, 102, 0), (124, 102, 0), (124, 180, 0), (100, 186, 0)], grn, t=.2)
    with p.clip(bd):
        p.path(poly([(0, 102), (256, 102), (256, 110), (0, 110)]), crm, line=False)
        p.path(poly([(0, 146), (256, 146), (256, 162), (0, 162)]), "#c8a03a", line=False)    # blank advertising board
    window_row(p, 14, 118, 114, 140, 4, gap=4, col="#bcd3de")
    # the knifeboard seat along the roof with its railing, the driver's box, the stair at the back
    rect(p, 4, 96, 124, 8, crm, r=2, width=2)
    rect(p, 30, 76, 80, 18, wood, r=3, width=2)
    p.stroke("M8,80 H124 M8,80 V96 M44,80 V96 M84,80 V96 M124,80 V96", "#26272b", 2)
    p.path(poly([(124, 84), (146, 84), (146, 94), (124, 98)]), wood, width=2)
    p.stroke("M138,94 L146,140", "#26272b", 3)
    p.stroke("M8,104 C-2,130 -2,160 6,186", "#26272b", 3)
    wheel(p, 112, 208, 24, "wood", tyre=IRON, rim="#c8a03a", spokes=12)
    tube(p, (120, 186), (176, 176), 4, wood, width=1.5)                                   # the pole to the horses
    horse(p, 140, .76, col="#7a4b2a")


# ======================================================================================================================
# lorries and service trucks
# ======================================================================================================================
def truck_cab(p, x0, x1, ytop, col, fw, r, ybot=208, crew=False, low=False):
    """a forward-control lorry cab (flat front at x1) over the front wheel at fw; returns its path"""
    pts = [(x0, ybot, 0), (x0, ytop + 4, 0), (x0 + 4, ytop, 0), (x1 - 8, ytop), (x1 - 1, ytop + 8), (x1 + 2, ytop + 60),
           (x1 + 2, ybot, 0)] + arch(fw, ybot, r + 5)
    d = body(p, pts, col, t=.3)
    with p.clip(d):
        p.path(rrect_d(x0 - 4, ybot - 16, x1 - x0 + 10, 20), shade(col, -.25), line=False)
    sheen(p, x0 + 6, ytop + 4, x1 - 10, ytop + 4, 2.5, .4)
    wy0, wy1 = ytop + 10, ytop + (52 if low else 40)
    wx1 = x1 - 8
    if crew:
        glass(p, [(x0 + 6, wy0, 0), (x0 + (x1 - x0) * .45, wy0, 0), (x0 + (x1 - x0) * .45, wy1, 0), (x0 + 6, wy1, 0)], t=.2, width=2)
        x0d = x0 + (x1 - x0) * .5
    else:
        x0d = x0 + 6
    glass(p, [(x0d, wy0, 0), (wx1 - 6, wy0), (wx1, wy0 + 8), (wx1, wy1, 0), (x0d, wy1, 0)], t=.3, width=2)
    rect(p, x1 - 3, ytop + 8, 6, wy1 - ytop - 4, GLASS, r=2, width=1.5)                  # the windscreen's edge
    door(p, [(x0d - 3, wy0 - 4), (x0d - 3, ybot - 18)], col)
    door(p, [(x1 - 4, wy1 + 4), (fw + r + 4, ybot - 18)], col) if False else None
    handle(p, x0d + 4, wy1 + 10, col)
    tube(p, (x1, wy0 + 4), (x1 + 8, wy0 + 2), 3, "#3a3b40", width=1)
    rect(p, x1 + 6, wy0 - 2, 5, 18, "#3a3b40", r=2, width=1.5)                             # mirror
    lamp(p, x1, ybot - 22, 4, 5)
    bumper(p, x1 - 12, ybot - 12, 16, 9, col="#3a3b40")
    rect(p, x0d + 2, ybot - 12, 18, 4, "#55585e", r=1, width=1.2)                         # step
    return d


@A("lorry", "Lorry", "items/modern/vehicles/lorry", "lorry")
def lorry(p):
    p.shadow(128, 236)
    blue, box = "#2f62a8", "#e9ebee"
    rect(p, 12, 186, 170, 10, "#2f3034", r=2, width=2)                                   # chassis rail
    wheels(p, (62, 198), 212, 20, "steel", rim="#c9ced4")
    mudguard(p, 62, 212, 22, 190, 350, 5, "#2f3034", width=1.5)
    d = rect(p, 10, 58, 166, 128, box, r=3)
    with p.clip(d):
        for x in range(30, 176, 20): p.stroke("M%d,58 V186" % x, shade(box, -.12), 2)
        p.path(rrect_d(0, 58, 256, 6), shade(box, -.15), line=False)
    rect(p, 14, 196, 26, 6, "#3a3b40", r=1, width=1.5)                                    # under-run bar
    truck_cab(p, 178, 238, 90, blue, 198, 20)
    rect(p, 180, 80, 54, 12, blue, r=4)                                                   # roof deflector
    lamp(p, 12, 178, 3, 6, TAIL)


@A("articulated-lorry", "Articulated lorry", word="lorry")
def articulated_lorry(p):
    p.shadow(128, 244)
    red, box = "#b8322c", "#d8dce1"
    # the semi-trailer: a long box on three axles, its landing legs
    rect(p, 6, 180, 178, 8, "#2f3034", r=2, width=2)
    wheels(p, (26, 50, 74), 216, 16, "steel", rim="#c9ced4")
    tube(p, (150, 186), (150, 210), 5, "#55585e", width=1.5)
    rect(p, 144, 208, 12, 4, "#55585e", width=1.2)
    d = rect(p, 4, 72, 180, 110, box, r=3)
    with p.clip(d):
        p.path(poly([(0, 150), (256, 150), (256, 160), (0, 160)]), red, line=False)
        for x in range(24, 184, 22): p.stroke("M%d,72 V182" % x, shade(box, -.12), 1.6)
    # the tractor unit
    rect(p, 150, 190, 60, 8, "#2f3034", r=2, width=2)
    wheels(p, (172, 220), 216, 16, "steel", rim="#c9ced4")
    mudguard(p, 172, 216, 18, 190, 350, 5, "#2f3034", width=1.5)
    truck_cab(p, 190, 244, 98, red, 220, 16, ybot=212)
    rect(p, 192, 74, 48, 26, red, r=5)
    lamp(p, 6, 176, 3, 5, TAIL)


@A("dump-truck", "Dump truck", word="lorry")
def dump_truck(p):
    p.shadow(128, 236)
    org = "#e8862a"
    rect(p, 12, 184, 180, 10, "#2f3034", r=2, width=2)
    wheels(p, (50, 84, 210), 212, 20, "steel", rim="#c9ced4", tread=18)
    # the tipper body, tilted up on its ram
    tube(p, (140, 186), (112, 132), 8, CHROME, width=1.5)
    tube(p, (140, 186), (128, 160), 11, "#55585e", width=1.5)
    with p.group("rotate(-26 40 184)"):
        tip = body(p, [(34, 124, 0), (180, 116, 0), (172, 182, 0), (40, 182, 0)], org, t=.1)
        with p.clip(tip):
            for x in range(60, 176, 26): p.path(rrect_d(x, 112, 6, 72), shade(org, -.18), line=False)
            p.path(rrect_d(0, 112, 256, 10), shade(org, .2), line=False)
        rect(p, 170, 106, 16, 12, org, r=2, width=2)                                     # the cab guard
    p.circle(40, 184, 4, "#3a3b40", width=1.5)                                           # the hinge
    truck_cab(p, 188, 242, 100, org, 210, 20, ybot=210)
    lamp(p, 14, 176, 3, 5, TAIL)


@A("cement-mixer", "Cement mixer", "items/modern/machines/mixer-truck", "concrete")
def cement_mixer(p):
    p.shadow(128, 236)
    cab, drum = "#3a7fc0", "#f2f0ea"
    rect(p, 12, 184, 180, 10, "#2f3034", r=2, width=2)
    wheels(p, (50, 84, 210), 212, 20, "steel", rim="#c9ced4")
    # supports, the chute at the back
    rect(p, 150, 128, 12, 58, "#55585e", r=2, width=2)
    rect(p, 28, 150, 10, 36, "#55585e", r=2, width=2)
    tube(p, (26, 136), (6, 168), 9, "#8b9097", width=2)
    # the drum: a tilted pear with its spiral fins
    with p.group("rotate(-12 100 140)"):
        dr = body(p, [(20, 136), (28, 108, 0), (70, 92), (130, 86), (170, 100), (186, 126), (178, 160), (140, 180), (70, 178),
                      (28, 164, 0)], drum, t=.8)
        with p.clip(dr):
            for k in range(-3, 6):
                x = 26 + k * 34
                p.path(poly([(x, 80), (x + 16, 80), (x + 46, 190), (x + 30, 190)]), "#e8862a", line=False)
            p.path(smooth([(10, 160), (100, 172), (190, 150), (200, 200), (10, 200)]), shade(drum, -.15), line=False, opacity=.6)
        rect(p, 12, 114, 14, 44, "#8b9097", r=3, width=2)
    truck_cab(p, 182, 240, 100, cab, 210, 20, ybot=210)
    lamp(p, 14, 176, 3, 5, TAIL)


@A("fire-engine", "Fire engine", word="fire brigade")
def fire_engine(p):
    p.shadow(128, 238)
    red = "#d0241f"
    rect(p, 12, 186, 160, 10, "#2f3034", r=2, width=2)
    wheels(p, (60, 196), 210, 21, "steel", rim="#e2e5e8")
    bd = rect(p, 10, 110, 150, 86, red, r=3)
    with p.clip(bd):
        for x0, x1 in ((16, 56), (62, 110), (116, 154)):
            rect(p, x0, 118, x1 - x0, 56, "#c9ced4", r=2, width=1.5)
            p.stroke(" ".join("M%d,%d H%d" % (x0 + 2, y, x1 - 2) for y in range(124, 172, 6)), "#9aa0a6", 1.4)
        p.path(poly([(0, 180), (256, 180), (256, 186), (0, 186)]), "#f2c21b", line=False)
    mudguard(p, 60, 210, 23, 190, 350, 5, red, width=1.5)
    d = truck_cab(p, 156, 238, 96, red, 196, 21, ybot=208, crew=True)
    with p.clip(d):
        p.path(poly([(0, 180), (256, 180), (256, 186), (0, 186)]), "#f2c21b", line=False)
    # the ladder on its gantry along the roof, the blue lamps
    rect(p, 110, 96, 10, 16, "#8b9097", width=1.5)
    rect(p, 30, 96, 10, 16, "#8b9097", width=1.5)
    rect(p, 8, 84, 210, 12, "none", line="#55585e", width=6)
    rect(p, 8, 84, 210, 12, "none", line="#c9ced4", width=3.2)
    p.stroke("M" + " M".join("%d,85 v10" % x for x in range(16, 218, 10)), "#c9ced4", 2.4)
    for x in (166, 226): beacon(p, x, 96)
    lamp(p, 12, 176, 3, 5, TAIL)


@A("ambulance", "Ambulance", word="ambulance")
def ambulance(p):
    p.shadow(128, 232)
    wht, red = "#f6f7f5", "#d6302a"
    wheels(p, (56, 196), 208, 23, "steel", rim="#c9ced4", liner=(27, 206))
    top = [(12, 206, 0), (10, 70), (16, 62), (176, 62), (182, 72), (180, 96), (192, 96), (206, 122), (232, 136), (242, 152),
           (244, 182), (240, 206, 0)]
    d = shell(p, wht, top, 56, 196, 27, 206, t=.3)
    with p.clip(d):
        p.path(rrect_d(0, 156, 256, 10), "#f2c21b", line=False)
        p.path(" ".join(rrect_d(i * 8, 156, 8, 10) for i in range(1, 32, 2)), "#3a8a3a", line=False)
        p.path(rrect_d(0, 192, 256, 30), "#55585e", line=False)
    door(p, [(176, 70), (180, 96)], wht)
    # the red cross
    p.path(poly([(84, 92), (100, 92), (100, 108), (116, 108), (116, 124), (100, 124), (100, 140), (84, 140), (84, 124), (68, 124),
                 (68, 108), (84, 108)]), red, width=2.5)
    glass(p, [(24, 80, 0), (50, 80, 0), (50, 104, 0), (24, 104, 0)], t=.2, width=2, col="#c9d8e0")
    greenhouse(p, [(184, 132, 0), (184, 104, 0), (198, 104), (214, 132, 0)], wht)
    door(p, [(178, 100), (178, 190)], wht); door(p, [(128, 66), (128, 190)], wht)
    handle(p, 188, 144, wht)
    for x in (24, 170): beacon(p, x, 62)
    lamp(p, 236, 154, 7, 5)
    lamp(p, 12, 170, 3, 9, TAIL)


@A("garbage-truck", "Bin lorry", word="rubbish collection")
def garbage_truck(p):
    p.shadow(128, 238)
    grn, wht = "#4f9a3c", "#eef0ee"
    rect(p, 30, 184, 160, 10, "#2f3034", r=2, width=2)
    wheels(p, (78, 112, 212), 212, 20, "steel", rim="#c9ced4")
    # the rounded refuse body and the rear loader hopper with its bin lift
    bd = body(p, [(34, 190, 0), (34, 84), (44, 70), (170, 70), (184, 80), (184, 190, 0)], grn, t=.4)
    with p.clip(bd):
        p.path(poly([(0, 150), (256, 150), (256, 160), (0, 160)]), wht, line=False)
        for x in (70, 110, 150): p.stroke("M%d,70 V190" % x, shade(grn, -.2), 2)
    hop = body(p, [(8, 196, 0), (6, 150), (14, 98), (40, 84, 0), (42, 200, 0)], shade(grn, -.12), t=.4)
    p.stroke("M14,150 H40", outline(grn), 2)
    rect(p, 2, 180, 26, 6, "#55585e", r=1, width=1.5)
    rect(p, 8, 186, 18, 6, "#f2c21b", r=1, width=1.2)
    beacon(p, 26, 84, AMBER)
    truck_cab(p, 186, 242, 100, wht, 212, 20, ybot=210, low=True)
    beacon(p, 214, 100, AMBER)


@A("tow-truck", "Tow truck", word="breakdown service")
def tow_truck(p):
    p.shadow(128, 236)
    org = "#e8822a"
    rect(p, 12, 184, 140, 10, "#2f3034", r=2, width=2)
    wheels(p, (58, 192), 210, 21, "steel", rim="#c9ced4")
    # the flat rear deck, the crane boom, its cable and hook
    rect(p, 10, 168, 134, 18, "#55585e", r=2)
    mudguard(p, 58, 210, 23, 190, 350, 5, "#3a3b40", width=1.5)
    rect(p, 50, 150, 30, 20, org, r=2)
    tube(p, (64, 156), (24, 86), 12, org, width=2)
    tube(p, (62, 162), (40, 126), 7, CHROME, width=1.5)
    p.stroke("M24,86 V176", "#2a2a2e", 2)
    p.path(smooth([(20, 176), (28, 176), (28, 186), (22, 194), (16, 188), (18, 184, 0), (22, 188), (24, 184), (20, 180)], t=.6), "#8b9097", width=1.8)
    p.circle(24, 86, 6, "#55585e", width=1.5)
    truck_cab(p, 146, 236, 98, org, 192, 21, ybot=208, crew=False)
    beacon(p, 190, 98, AMBER, w=30, h=8)
    lamp(p, 12, 176, 3, 5, TAIL)


@A("steam-fire-engine", "Steam fire engine", "items/modern/carriages/steam-fire-engine", "fire brigade")
def steam_fire_engine(p):
    p.shadow(128, 244)
    red, brass, copper = "#c8281f", BRASS, "#c97a3a"
    horse(p, 116, .78, col="#5e3a22", far=True)
    with p.group("translate(0 58) scale(.75)"):     # the engine drawn on its own grid, scaled to stand beside the horses
        wheel(p, 40, 198, 34, "wood", tyre=IRON, rim=red, spokes=12)
        rect(p, 8, 164, 132, 10, red, r=2, width=2)
        # the vertical, slightly tapered polished brass boiler with its bands and flared chimney
        bo = body(p, [(14, 166, 0), (18, 84), (26, 76), (54, 76), (62, 84), (66, 166, 0)], brass, t=.4)
        with p.clip(bo):
            p.path(" ".join(rrect_d(6, y, 66, 5) for y in (96, 124, 150)), shade(brass, -.25), line=False)
            p.path(rrect_d(26, 72, 8, 100), shade(brass, .4), line=False)
        p.limb((40, 78), (40, 34), 12, 10, "#2e2c2b", width=2, end=False)
        p.path(poly([(30, 22), (50, 22), (46, 34), (34, 34)]), copper, width=2)
        # the pump and its copper air-vessel dome in front of the boiler
        rect(p, 72, 140, 34, 24, "#55585e", r=3)
        p.path(smooth([(76, 140, 0), (74, 118), (80, 100), (89, 94), (98, 100), (104, 118), (102, 140, 0)], t=.8), copper)
        p.path(rrect_d(80, 102, 4, 30, 2), shade(copper, .4), line=False)
        p.circle(89, 92, 4, brass, width=1.5)
        p.stroke("M84,166 C86,186 70,194 80,202 C92,210 102,198 94,186", "#2e2c2b", 5)        # suction hose, coiled between the wheels
        rect(p, 110, 124, 28, 42, "#3a2a1e", r=2, width=2)                                  # the driver's box
        p.shape([(112, 124), (114, 108), (136, 106), (138, 124)], "#5a3a22", t=.5, width=2)
        wheel(p, 122, 208, 24, "wood", tyre=IRON, rim=red, spokes=10)
    tube(p, (100, 190), (196, 176), 4, "#5a3a22", width=1.5)
    horse(p, 108, .78, col="#7a4b2a")


def steam_fire_engine(p):
    p.shadow(128, 244)
    red, brass, copper = "#c8281f", BRASS, "#c97a3a"
    wheel(p, 38, 198, 34, "wood", tyre=IRON, rim=red, spokes=12)
    # the frame, the tall brass boiler with its chimney, the pump, the driver's box
    rect(p, 8, 164, 120, 10, red, r=2, width=2)
    bo = body(p, [(12, 166, 0), (14, 80), (22, 72), (50, 72), (58, 80), (60, 166, 0)], brass, t=.4)
    with p.clip(bo):
        for y in (92, 120, 148): p.path(rrect_d(6, y, 60, 5), shade(brass, -.25), line=False)
        p.path(rrect_d(22, 72, 8, 96), shade(brass, .35), line=False)
    p.limb((36, 74), (38, 26), 14, 12, "#2e2c2b", width=2, end=False)
    rect(p, 28, 20, 20, 8, copper, r=2, width=2)
    body(p, [(66, 164, 0), (66, 136), (74, 128), (96, 128), (102, 136), (102, 164, 0)], copper, t=.4, width=2.5)
    p.circle(84, 144, 7, brass, width=2)
    tube(p, (84, 128), (84, 110), 8, brass, width=1.5)
    p.circle(84, 106, 7, brass, width=1.5)                                                  # air vessel
    p.stroke("M70,168 C50,184 30,196 10,206", "#2e2c2b", 4)                                 # suction hose
    rect(p, 104, 124, 24, 42, "#3a2a1e", r=2, width=2)                                      # the driver's box
    p.shape([(106, 124), (108, 108), (126, 106), (128, 124)], "#5a3a22", t=.5, width=2)
    wheel(p, 114, 208, 24, "wood", tyre=IRON, rim=red, spokes=10)
    tube(p, (120, 180), (176, 176), 4, "#5a3a22", width=1.5)
    horse(p, 140, .76, col="#7a4b2a")


# ======================================================================================================================
# steam on the road, farm and building machines
# ======================================================================================================================
def strake_wheel(p, cx, cy, r, col, n=10, strakes=True):
    """a steam engine's iron wheel: an iron tyre (diagonal strakes round it on a driving wheel), a painted rim, open
    T-section spokes, the hub"""
    p.circle(cx, cy, r - 4, "none", line=outline(IRON), width=10)
    p.circle(cx, cy, r - 4, "none", line=IRON, width=7)
    if strakes:
        d = ""
        for i in range(36):
            a = 2 * math.pi * i / 36
            c, s = math.cos(a), math.sin(a)
            d += "M%s,%s L%s,%s " % (f(cx + (r - 1) * c), f(cy + (r - 1) * s), f(cx + (r - 7) * c + 4 * s), f(cy + (r - 7) * s - 4 * c))
        p.stroke(d, shade(IRON, .4), 2)
    p.circle(cx, cy, r - 10, "none", line=outline(col), width=6)
    p.circle(cx, cy, r - 10, "none", line=col, width=3.6)
    p.path(" ".join(limb_d((cx, cy), (cx + (r - 11) * math.cos(2 * math.pi * i / n), cy + (r - 11) * math.sin(2 * math.pi * i / n)), r * .1, r * .07)
                    for i in range(n)), col, width=1.5)
    p.circle(cx, cy, r * .2, col, width=2)
    p.circle(cx, cy, r * .08, BRASS, line=False)


def steam_engine(p, grn, wheel_col, front):
    """the shared steam road engine: canopy, tender, firebox, boiler, chimney, cylinder, flywheel; front() draws the
    front wheels or roller under the smokebox"""
    # canopy on its posts
    tube(p, (36, 30), (36, 120), 4, "#2e2c2b", width=1.5)
    tube(p, (206, 30), (206, 104), 4, "#2e2c2b", width=1.5)
    rect(p, 24, 22, 192, 10, grn, r=3)
    # tender and firebox at the back
    rect(p, 26, 116, 52, 56, grn, r=3)
    p.stroke("M30,126 H74", shade(grn, .25), 2)
    rect(p, 74, 98, 30, 74, shade(grn, -.12), r=3)
    # the boiler barrel with brass bands, the smokebox and the tall chimney
    bo = body(p, [(100, 108, 0), (196, 108, 0), (200, 150, 0), (100, 150, 0)], grn, t=.2)
    with p.clip(bo):
        for x in (122, 150, 178): p.path(rrect_d(x, 100, 4, 60), BRASS, line=False)
        p.path(rrect_d(96, 114, 120, 6), shade(grn, .25), line=False)
    rect(p, 194, 104, 24, 50, "#2e2c2b", r=4)
    p.circle(206, 129, 10, "#3a3a3e", width=2)
    p.limb((208, 106), (208, 40), 12, 14, "#2e2c2b", width=2, end=False)
    rect(p, 199, 34, 18, 9, "#c97a3a", r=3, width=2)
    front()
    # the cylinder block on top, the flywheel on the side
    rect(p, 124, 92, 48, 18, shade(grn, -.12), r=3)
    rect(p, 140, 84, 12, 9, BRASS, r=2, width=1.5)
    strake_wheel(p, 112, 96, 26, wheel_col, n=6, strakes=False)


@A("steam-traction-engine", "Traction engine", word="engine")
def steam_traction_engine(p):
    p.shadow(128, 232)
    grn, red = "#2e5d3a", "#b8322c"

    def front():
        tube(p, (200, 150), (200, 200), 8, "#2e2c2b", width=1.5)
        strake_wheel(p, 200, 202, 28, red, n=8, strakes=False)
    steam_engine(p, grn, red, front)
    strake_wheel(p, 62, 180, 50, red, n=10)


@A("steamroller", "Steamroller")
def steamroller(p):
    p.shadow(128, 232)
    grn, red = "#2f3b4a", "#b8322c"

    def front():
        # the headstock fork over the wide front roll
        tube(p, (206, 150), (206, 170), 12, "#2e2c2b", width=1.5)
        rect(p, 176, 166, 60, 10, "#2e2c2b", r=3)
        p.path(poly([(178, 174), (234, 174), (232, 204), (180, 204)]), "#2e2c2b", width=2)
        wheel(p, 206, 198, 34, "roller", rim="#6b6e73")
    steam_engine(p, grn, red, front)
    strake_wheel(p, 62, 182, 48, red, n=10, strakes=False)
    p.circle(62, 182, 48, "none", line="#8b9097", width=3)


@A("tractor", "Tractor", "items/modern/machines/tractor", "tractor")
def tractor(p):
    p.shadow(128, 232)
    grn, yel = "#3a8a3a", "#f2c21b"
    wheel(p, 200, 204, 24, "tractor", rim=yel, spokes=14)
    # bonnet and engine
    bon = body(p, [(110, 110, 0), (218, 112), (232, 122), (234, 170, 0), (110, 170, 0)], grn, t=.4)
    with p.clip(bon):
        for y in range(128, 166, 7): p.stroke("M216,%d H236" % y, shade(grn, -.35), 2.4)
    sheen(p, 118, 117, 214, 118, 3, .45)
    rect(p, 120, 168, 80, 18, "#3a3b40", r=2, width=2)                                      # chassis
    tube(p, (160, 112), (160, 56), 6, "#3a3b40", width=1.5)                                 # exhaust stack
    rect(p, 156, 50, 9, 8, "#2a2a2e", r=1, width=1.2)
    # the glass cab with its roof
    cab = body(p, [(40, 150, 0), (44, 56, 0), (124, 56, 0), (128, 150, 0)], grn, t=.2)
    glass(p, [(50, 66, 0), (82, 66, 0), (82, 136, 0), (50, 136, 0)], t=.2, width=2)
    glass(p, [(88, 66, 0), (118, 66, 0), (120, 136, 0), (88, 136, 0)], t=.2, width=2)
    rect(p, 34, 44, 100, 14, "#f2f3f0", r=4)
    rect(p, 46, 38, 10, 6, AMBER, r=2, width=1.5)
    lamp(p, 128, 50, 4, 3)
    # the big rear wheel and its wing
    wheel(p, 74, 172, 50, "tractor", rim=yel, spokes=22)
    mudguard(p, 74, 172, 58, 190, 330, 8, grn, width=2)
    lamp(p, 228, 128, 4, 5)


@A("vintage-tractor", "Vintage tractor", word="tractor")
def vintage_tractor(p):
    p.shadow(128, 232)
    red = "#c8452d"
    rect(p, 180, 170, 26, 10, "#3a3b40", r=2, width=2)                                     # the front bolster
    tube(p, (194, 176), (194, 208), 9, "#3a3b40", width=1.5)                                # the axle pivot
    wheel(p, 194, 208, 24, "steel", tyre=IRON, rim=red, rim_r=.72, spokes=6)
    p.circle(194, 208, 24, "none", line=shade(IRON, .3), width=2)
    # engine block, fuel tank and bonnet, radiator at the front
    rect(p, 110, 140, 92, 34, "#55585e", r=3)
    for x in range(120, 196, 10): p.stroke("M%d,146 v22" % x, "#3a3b40", 2)
    body(p, [(96, 114, 0), (200, 112, 0), (206, 140, 0), (96, 142, 0)], red, t=.2)
    sheen(p, 104, 118, 196, 118, 3, .45)
    rect(p, 198, 104, 16, 74, "#3a3b40", r=3)
    p.stroke("M202,112 V172 M207,112 V172", "#6b6e73", 1.5)
    tube(p, (150, 112), (150, 80), 6, "#3a3b40", width=1.5)
    # steering column and wheel, the seat on its spring stalk
    tube(p, (110, 116), (86, 90), 4, "#3a3b40", width=1.5)
    p.blob(85, 89, 11, 3, "#2a2a2e", rot=-35, width=1.5)
    p.stroke("M74,150 C60,132 52,116 50,100", outline(STEEL), 6); p.stroke("M74,150 C60,132 52,116 50,100", STEEL, 3.5)
    p.shape([(34, 98), (40, 90), (62, 90), (62, 100)], "#3a3b40", t=.5, width=2)
    rect(p, 60, 140, 52, 30, red, r=3)
    wheel(p, 70, 180, 46, "spade", rim=red, spokes=16)
    mudguard(p, 70, 180, 54, 200, 330, 6, red, width=2)
    tube(p, (8, 172), (26, 172), 6, "#3a3b40", width=1.5)                                    # drawbar


@A("combine-harvester", "Combine harvester", word="combine harvester")
def combine_harvester(p):
    p.shadow(128, 238)
    red, yel, dk = "#c8352d", "#f2c21b", "#3a3b40"
    wheel(p, 50, 212, 20, "hub", rim=shade(red, .2))
    # the body: grain tank on top, louvred side, a ladder up to the cab
    rect(p, 34, 50, 108, 24, shade(red, .12), r=4)
    bd = body(p, [(22, 196, 0), (20, 92), (32, 72, 0), (156, 72, 0), (166, 92), (170, 196, 0)], red, t=.4)
    with p.clip(bd):
        p.path(rrect_d(0, 172, 256, 30), shade(red, -.22), line=False)
        p.stroke(" ".join("M%d,%d H%d" % (40, y, 96) for y in range(108, 152, 8)), shade(red, -.35), 2.4)
        p.path(rrect_d(104, 100, 40, 50, 4), shade(red, -.1), line=outline(red), width=1.5)
    p.stroke("M162,100 V190 M170,100 V190 " + " ".join("M162,%d H170" % y for y in range(106, 190, 10)), dk, 2)
    # the unloading auger folded along the side, its spout at the front
    tube(p, (28, 150), (150, 56), 9, shade(red, -.08), width=2)
    tube(p, (150, 56), (156, 70), 9, shade(red, -.08), width=2)
    # the cab
    body(p, [(138, 96, 0), (142, 36, 0), (192, 36, 0), (204, 96, 0)], red, t=.2)
    glass(p, [(148, 44, 0), (188, 44, 0), (198, 90, 0), (148, 90, 0)], t=.2, width=2)
    rect(p, 136, 28, 62, 10, "#f2f3f0", r=3)
    rect(p, 150, 22, 8, 6, AMBER, r=2, width=1.2)
    # the feeder house down to the header; the header's end plate, its cutter bar and the reel on its arms
    body(p, [(158, 132, 0), (206, 168, 0), (210, 206, 0), (170, 190, 0)], shade(red, -.12), t=.2)
    body(p, [(192, 182, 0), (214, 176), (250, 204, 0), (252, 224, 0), (196, 224, 0)], red, t=.3)
    rect(p, 196, 220, 58, 5, "#8b9097", r=2, width=1.5)
    tube(p, (186, 142), (222, 156), 5, dk, width=1.2)
    rc, r = (222, 156), 30
    p.circle(*rc, r, "none", line=yel, width=2.5)
    p.stroke(" ".join("M%s,%s L%s,%s" % (f(rc[0]), f(rc[1]), f(rc[0] + r * math.cos(2 * math.pi * i / 6 + .3)), f(rc[1] + r * math.sin(2 * math.pi * i / 6 + .3)))
                      for i in range(6)), "#8b9097", 2.2)
    for i in range(6):
        a = 2 * math.pi * i / 6 + .3
        x, y = rc[0] + r * math.cos(a), rc[1] + r * math.sin(a)
        rect(p, x - 4, y - 4, 8, 8, yel, r=2, width=1.5)
    p.circle(*rc, 6, dk, width=1.5)
    wheel(p, 128, 196, 36, "tractor", rim=yel, spokes=16)
    mudguard(p, 128, 196, 42, 190, 350, 6, red, width=2)


def ram(p, a, b, frac=.55, w=7):
    """a hydraulic ram from a to b: the barrel, then the bright rod"""
    m = (a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac)
    tube(p, m, b, w * .55, CHROME, width=1.2)
    tube(p, a, m, w, "#3a3b40", width=1.5)


@A("excavator", "Excavator", "items/modern/machines/excavator", "excavator")
def excavator(p):
    p.shadow(116, 216)
    yel = "#f2b51b"
    track(p, 20, 170, 192, 228, wheels=5)
    rect(p, 74, 180, 44, 14, "#3a3b40", r=2, width=2)                                       # slewing ring
    # the upper house with the counterweight and the cab
    body(p, [(18, 180, 0), (16, 150), (24, 136, 0), (150, 132, 0), (160, 182, 0)], yel, t=.3)
    rect(p, 12, 140, 34, 40, "#3a3b40", r=6)
    rect(p, 60, 140, 50, 30, shade(yel, -.12), r=2, width=2)
    for x in range(66, 106, 8): p.stroke("M%d,146 v18" % x, outline(yel), 1.6)
    cab = body(p, [(112, 134, 0), (114, 76, 0), (146, 76, 0), (156, 100), (156, 134, 0)], yel, t=.3)
    glass(p, [(120, 84, 0), (142, 84), (150, 102), (150, 126, 0), (120, 126, 0)], t=.2, width=2)
    # boom, stick, bucket with their rams
    boom = [(150, 140), (172, 96), (196, 52)]
    p.path(smooth([(146, 150, 0), (160, 112), (188, 54), (204, 46), (210, 58), (176, 118), (164, 150, 0)], t=.5), yel)
    ram(p, (152, 160), (184, 82), .5, 9)
    p.path(smooth([(196, 46, 0), (212, 46), (236, 140), (230, 152, 0), (222, 146)], t=.4), yel)
    ram(p, (194, 58), (222, 120), .55, 7)
    bucket = [(214, 144, 0), (240, 146, 0), (246, 172), (238, 196, 0), (230, 200, 0), (228, 192), (212, 176)]
    p.path(smooth(bucket, t=.5), "#55585e")
    for y in (192, 198): pass
    p.path(poly([(230, 196), (238, 196), (234, 206)]), "#8b9097", width=1.5)
    p.circle(196, 52, 5, "#3a3b40", width=1.5); p.circle(230, 148, 4, "#3a3b40", width=1.5)


@A("bulldozer", "Bulldozer", "items/modern/machines/bulldozer", "bulldozer")
def bulldozer(p):
    p.shadow(124, 222)
    yel = "#f2b51b"
    # ripper at the back
    tube(p, (36, 170), (18, 186), 8, "#3a3b40", width=1.5)
    p.path(poly([(16, 180), (24, 180), (22, 220), (14, 224)]), "#55585e", width=2)
    track(p, 30, 186, 186, 228, wheels=6)
    # the engine hood, the cab with its ROPS posts, the exhaust
    body(p, [(40, 186, 0), (40, 150, 0), (110, 148, 0), (112, 124, 0), (200, 126, 0), (204, 186, 0)], yel, t=.2)
    for y in range(134, 180, 8): p.stroke("M178,%d H198" % y, outline(yel), 2)
    sheen(p, 116, 130, 196, 131, 3, .45)
    tube(p, (160, 126), (160, 92), 6, "#3a3b40", width=1.5)
    cab = body(p, [(42, 150, 0), (46, 70, 0), (110, 70, 0), (114, 150, 0)], yel, t=.2)
    glass(p, [(52, 80, 0), (104, 80, 0), (106, 140, 0), (52, 140, 0)], t=.2, width=2)
    rect(p, 40, 62, 76, 10, yel, r=3)
    # the push arms and the curved blade
    tube(p, (110, 200), (214, 196), 10, yel, width=2)
    ram(p, (150, 140), (212, 158), .5, 9)
    blade = body(p, [(214, 130, 0), (232, 128, 0), (228, 150), (230, 196), (240, 222, 0), (210, 224, 0), (208, 180), (212, 150)], yel, t=.6)
    with p.clip(blade):
        p.path(smooth([(200, 120), (222, 126), (218, 170), (222, 230), (200, 230)]), shade(yel, -.2), line=False)
    p.path(poly([(208, 218), (242, 218), (242, 226), (208, 226)]), "#8b9097", width=1.5)


@A("forklift", "Forklift truck", "items/modern/machines/forklift", "forklift truck")
def forklift(p):
    p.shadow(132, 210)
    org = "#f08a1c"
    # the mast, the carriage and the forks
    rect(p, 186, 40, 10, 176, "#55585e", r=2)
    rect(p, 196, 52, 8, 164, "#6b6e73", r=2)
    rect(p, 202, 148, 10, 70, "#3a3b40", r=2, width=2)
    p.path(poly([(206, 210), (250, 210), (250, 218), (206, 218)]), "#3a3b40", width=2)
    ram(p, (178, 210), (184, 60), .5, 7)
    # the body with its rounded counterweight
    body(p, [(30, 206, 0), (24, 168), (32, 140), (60, 132), (90, 134, 0), (96, 160, 0), (170, 160, 0), (184, 170, 0), (184, 206, 0)],
         org, t=.5)
    rect(p, 28, 170, 48, 10, "#2a2a2e", r=3, width=2)
    # seat, steering wheel, the overhead guard
    p.shape([(90, 158), (92, 120), (108, 118), (110, 158)], "#2a2a2e", t=.5, width=2)
    tube(p, (150, 160), (140, 128), 4, "#2a2a2e", width=1.2)
    p.blob(138, 126, 10, 3, "#2a2a2e", rot=-30, width=1.5)
    for a, b in (((84, 140), (92, 66)), ((172, 164), (166, 66))):
        tube(p, a, b, 6, "#3a3b40", width=1.5)
    rect(p, 84, 60, 90, 8, "#3a3b40", r=2, width=2)
    p.stroke("M96,64 H170", "#6b6e73", 1.5)
    beacon(p, 100, 60, AMBER)
    wheel(p, 62, 212, 18, "steel", rim="#c9ced4")
    wheel(p, 158, 208, 22, "steel", rim="#c9ced4")
    mudguard(p, 158, 208, 24, 200, 340, 5, org, width=1.5)


@A("tank", "Tank", word="tank")
def tank(p):
    p.shadow(124, 234)
    olive = "#66704a"
    # the hull: sloped glacis at the front, the track guard along the top run
    hull = body(p, [(18, 176, 0), (20, 136, 0), (176, 132, 0), (230, 160, 0), (230, 178, 0)], olive, t=.1)
    with p.clip(hull):
        p.path(rrect_d(0, 132, 256, 6), shade(olive, .2), line=False)
    track(p, 14, 234, 168, 230, wheels=5, wheel_col="#7b845c")
    rect(p, 12, 162, 226, 8, shade(olive, -.15), r=2)
    # the turret with its gun, mantlet and cupola
    p.limb((176, 110), (250, 106), 9, 7, shade(olive, -.08), width=2, end=False)
    rect(p, 244, 102, 8, 9, shade(olive, -.2), r=2, width=2)
    tur = body(p, [(60, 134, 0), (66, 104), (86, 88), (150, 86), (176, 98), (184, 120), (172, 134, 0)], olive, t=.6)
    with p.clip(tur):
        p.path(smooth([(50, 120), (180, 116), (200, 140), (50, 140)]), shade(olive, -.15), line=False)
    rect(p, 168, 100, 16, 22, shade(olive, -.1), r=4)
    rect(p, 92, 76, 30, 12, shade(olive, -.1), r=4)
    p.stroke("M40,148 h24 M70,148 h18", shade(olive, -.35), 3)                              # tools on the hull
    p.circle(32, 150, 6, shade(olive, -.2), width=1.5)


@A("snowmobile", "Snowmobile")
def snowmobile(p):
    p.shadow(130, 232)
    red, blk = "#d3262e", "#26272b"
    # the track at the back, the ski at the front on its strut
    track(p, 30, 150, 196, 226, wheels=3, col="#2f3034", wheel_col="#6b6e73")
    tube(p, (196, 178), (204, 214), 7, blk, width=1.5)
    p.path(smooth([(160, 226, 0), (226, 226), (244, 220), (250, 206), (244, 204), (238, 216), (220, 220), (160, 220, 0)], t=.6),
           "#3a3b40", width=2)
    # the body: long tail, running board, the pointed nose cowl
    bd = body(p, [(22, 196, 0), (24, 176), (60, 170), (120, 168), (150, 150), (190, 140), (226, 160), (246, 182), (230, 196),
                  (190, 200), (150, 200, 0)], red, t=.6)
    with p.clip(bd):
        p.path(smooth([(120, 200), (170, 178), (250, 178), (250, 210), (120, 210)]), blk, line=False)
        p.path(smooth([(160, 150), (200, 146), (232, 170), (200, 168)]), "#ffffff", line=False, opacity=.35)
    rect(p, 60, 186, 90, 8, "#3a3b40", r=2, width=2)
    p.shape([(28, 174), (34, 158), (120, 154), (130, 162), (124, 172), (40, 176)], blk, t=.6)
    glass(p, [(150, 148), (166, 118, 0), (180, 120), (176, 146, 0)], "#a9c6d6", t=.4, width=2)
    tube(p, (150, 150), (140, 130), 4, blk, width=1.2)
    tube(p, (144, 130), (128, 128), 6, blk, width=1.2)
    lamp(p, 234, 172, 6, 4, rot=30)


@A("pram", "Pram", word="pram")
def pram(p):
    p.shadow(126, 200)
    navy, crm = "#26345a", "#efe6cc"
    # far wheels, the chassis and C-springs
    bike_wheel(p, 74, 196, 32, tw=5, spokes=20, tyre="#f2f2ee", rim=CHROME)
    bike_wheel(p, 176, 202, 26, tw=5, spokes=18, tyre="#f2f2ee", rim=CHROME)
    tube(p, (74, 196), (176, 202), 4, CHROME, width=1.2)
    for x, y in ((74, 196), (176, 202)):
        p.stroke("M%s,%s C%s,%s %s,%s %s,%s" % (f(x), f(y), f(x + 20), f(y - 10), f(x + 20), f(y - 26), f(x + 6), f(y - 34)), "#9aa0a6", 3)
    # the boat-shaped body with its pinstripe, the apron cover, the folded-up hood with its ribs
    bd = body(p, [(52, 120), (190, 120, 0), (200, 132), (192, 156), (160, 170), (90, 170), (60, 156), (46, 136)], navy, t=.8)
    p.stroke("M56,140 C80,152 160,154 190,136", crm, 2)
    p.shape([(110, 120), (190, 118, 0), (196, 126), (110, 126, 0)], crm, t=.3, width=2)
    hood = body(p, [(44, 122, 0), (46, 92), (60, 70), (84, 60), (110, 60), (112, 122, 0)], shade(navy, .1), t=.8)
    for k in (.33, .66):
        p.stroke("M%s,122 C%s,%s %s,%s %s,62" % (f(44 + 68 * k), f(44 + 68 * k - 8), f(100 - 20 * k), f(80 + 20 * k), f(62 + 10 * k),
                                                   f(84 + 26 * k)), outline(navy), 1.6)
    # the push handle
    p.stroke("M50,130 L22,96", outline(CHROME), 6); p.stroke("M50,130 L22,96", CHROME, 3.5)
    tube(p, (16, 92), (28, 100), 8, "#2a2a2e", width=1.5)


@A("steering-wheel", "Steering wheel", "items/modern/components/steering-wheel", "steering wheel")
def steering_wheel(p):
    blk, grey = "#2c2d31", "#4a4c52"
    cx, cy, R = 128, 124, 100
    # three spokes running under the rim, then the rim over them with a lighter band, then the padded hub
    for a, b in (((cx - R, cy + 4), (cx - 36, cy + 6)), ((cx + R, cy + 4), (cx + 36, cy + 6))):
        p.path(limb_d(a, b, 22, 30, end=False), grey, width=2.5)
    p.path(limb_d((cx, cy + R), (cx, cy + 20), 26, 34), grey, width=2.5)
    p.circle(cx, cy, R, "none", line=outline(blk), width=24)
    p.circle(cx, cy, R, "none", line=blk, width=19)
    p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(cx - R * .8), f(cy - R * .6), f(R), f(R), f(cx + R * .8), f(cy - R * .6)), "#55585e", 4, .6)
    rect(p, cx - 40, cy - 30, 80, 66, grey, r=24)
    p.path(rrect_d(cx - 30, cy - 22, 60, 48, 18), shade(grey, .12), line=False)
    for x in (cx - 72, cx + 62):
        rect(p, x, cy - 2, 10, 8, "#8b9097", r=2, width=1.5)                            # spoke buttons
    p.blob(cx - 14, cy - 10, 10, 5, "#ffffff", line=False, opacity=.18)


def steering_wheel(p):
    blk, grey = "#2c2d31", "#4a4c52"
    cx, cy, R = 128, 124, 100
    # the rim: a thick ring with thumb grips, a lighter leather band
    p.circle(cx, cy, R, "none", line=outline(blk), width=24)
    p.circle(cx, cy, R, "none", line=blk, width=19)
    p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(cx - R * .8), f(cy - R * .6), f(R), f(R), f(cx + R * .8), f(cy - R * .6)), "#55585e", 4, .6)
    # three spokes and the padded hub
    for a, b in (((cx - R + 6, cy + 4), (cx - 30, cy + 6)), ((cx + R - 6, cy + 4), (cx + 30, cy + 6))):
        p.path(limb_d(a, b, 22, 30, end=False), grey, width=2.5)
    p.path(limb_d((cx, cy + R - 6), (cx, cy + 20), 26, 34), grey, width=2.5)
    hub = rect(p, cx - 40, cy - 30, 80, 66, grey, r=24)
    p.path(rrect_d(cx - 30, cy - 22, 60, 48, 18), shade(grey, .12), line=False)
    for x in (cx - 72, cx + 62):
        rect(p, x, cy - 2, 10, 8, "#8b9097", r=2, width=1.5)                            # spoke buttons
    p.blob(cx - 14, cy - 10, 10, 5, "#ffffff", line=False, opacity=.18)


@A("tyre", "Tyre", word="tyre")
def tyre(p):
    p.shadow(132, 170)
    rub, steel = "#2f2e33", "#b8bec5"
    cx, cy, rx, ry, dx = 116, 130, 74, 98, 30
    # the tread band: the far edge of the tyre, the band between, its blocks
    back = "M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0 Z" % (f(cx + dx - rx), f(cy), f(rx), f(ry), f(2 * rx), f(rx), f(ry), f(-2 * rx))
    p.path(back, shade(rub, .08))
    band = poly([(cx, cy - ry), (cx + dx, cy - ry), (cx + dx, cy + ry), (cx, cy + ry)])
    p.path(band, shade(rub, .08), line=False)
    with p.clip(back):
        d = ""
        for k in range(-14, 15):
            t = k / 14 * 1.35
            y = cy + ry * math.sin(t)
            x = cx + dx + rx * math.cos(t) - 2
            d += poly([(x - 30, y - 4), (x + 2, y - 5), (x + 2, y + 1), (x - 30, y + 2)]) + " "
        p.path(d, shade(rub, .3), line=False)
    p.path(back, "none")
    # the sidewall with a moulded ring, the steel rim, its holes and nuts
    ellipse(p, cx, cy, rx, ry, rub)
    ellipse(p, cx, cy, rx * .86, ry * .86, "none", line=shade(rub, .2), width=1.5)
    ellipse(p, cx, cy, rx * .62, ry * .62, steel)
    ellipse(p, cx + 2, cy, rx * .5, ry * .5, shade(steel, -.15), line=False)
    p.path(ellipses_d([(cx + rx * .4 * math.cos(2 * math.pi * i / 8), cy + ry * .4 * math.sin(2 * math.pi * i / 8)) for i in range(8)], 4.5, 6.5),
           shade(steel, -.5), line=False)
    ellipse(p, cx, cy, rx * .22, ry * .22, steel)
    p.path(ellipses_d([(cx + rx * .14 * math.cos(2 * math.pi * i / 5 - math.pi / 2), cy + ry * .14 * math.sin(2 * math.pi * i / 5 - math.pi / 2))
                       for i in range(5)], 2.2, 2.8), shade(steel, -.4), line=False)
    p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(cx - rx * .55), f(cy - ry * .2), f(rx * .6), f(ry * .6), f(cx - rx * .1), f(cy - ry * .58)), "#ffffff", 2.4, .6)
