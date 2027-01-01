"""mm_water_0.py -- 2D pictures of boats and ships (vehicles/water/...) and a few water-sports things
(objects/sports/...). Craft are side views facing right, sitting IN a band of water (vehiclelib.water_back before the
hull, water_front after: the hull below the waterline shows through the band). The eras read apart: log raft, dugout,
reed boat and coracle; the Egyptian river ship, trireme and galley; longship, cog, carrack, caravel, galleon, ship of
the line, frigate, clipper; junk and treasure ship; dhow and felucca; paddle steamer to container ship. Rigs read
apart too: square sails (broadside), lateen triangles on slanting yards, junk battened lugs, fore-and-aft Bermuda
and gaff sails."""
import math
from core import GROUND, asset, shade, outline, mix, smooth, poly, f, oval_d, arc_d, regular_d, rect_d
from vehiclelib import (TYRE, GLASS, LAMP, WOOD, BRASS, STEEL, IRON, vsmooth, rrect_d, circles_d, rect, ellipse, glass,
                        window_row, portholes, compact, stamp, prop_disc, dots,
                        WATER, FOAM, SAIL, ROPE, TAR, water_back, water_front, ripple, foam, sheer_pts, sheer_d, sheer_band_d,
                        hull, mast, spar, rig, sail, sq_sail, lateen, fa_sail, batten_sail, oars, pennant, flag, funnel, gunports,
                        figure, arm)

G = GROUND
WHITE, NAVY, RED = "#f2f1ec", "#24344f", "#c0392b"
DKWOOD, LTWOOD = "#6e4a2c", "#c99a62"
BOOT = "#a8362e"
GREY = "#8a939c"


def A(group, id_, title, three_d=None, word=None, wl=None, waves=None, scale=1.0):
    """register a picture; wl: the waterline (the picture is drawn between water_back and water_front; anything the
    function returns as a callable is drawn after the front water: spray, a wake); scale: the craft drawn smaller
    about the waterline's centre (tall ships), the water left full size"""
    meta = {}
    if word: meta["word"] = word
    reg = asset("%s/%s" % (group, id_), title, three_d=three_d, **meta)

    def wrap(fn):
        def draw(p):
            if wl is not None: water_back(p, wl)
            if scale != 1: p.raw('<g transform="translate(128 %s) scale(%s) translate(-128 -%s)">' % (f(wl), f(scale), f(wl)))
            after = fn(p)
            if scale != 1: p.raw("</g>")
            if wl is not None: water_front(p, wl, waves=waves if waves is not None else vehiclelib_waves())
            if callable(after): after(p)
            compact(p)
            rep = ' stroke-linecap="round" stroke-linejoin="round"'
            p.out = [e.replace(rep, "") for e in p.out]
        reg(draw)
        return fn
    return wrap


def vehiclelib_waves():
    from vehiclelib import WAVES
    return WAVES


def W(id_, title, three_d=None, word=None, wl=196, waves=None, scale=1.0):
    return A("vehicles/water", id_, title, three_d and "items/" + three_d, word, wl, waves, scale)


def S(id_, title, three_d=None, word=None):
    return A("objects/sports", id_, title, three_d and "items/" + three_d, word)


def L(pts):
    return " ".join("M%s,%s L%s,%s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])) for a, b in pts)


# ======================================================================================================================
# the oldest craft
# ======================================================================================================================
@W("raft", "Raft", word="raft", wl=184)
def raft(p):
    logs = ("#a8743e", "#94622f", "#b07c45", "#8d5c2c", "#a06c38")
    # a square cloth on a short mast, a steering oar over the stern
    mast(p, 132, 44, 156, 6, DKWOOD)
    sq_sail(p, 132, 54, 136, 80, 88, "#e8dcc0", belly=8, seams=2, yard=DKWOOD)
    spar(p, (56, 142), (22, 214), 4, DKWOOD)
    p.path(oval_d(26, 206, 10, 4, 115), DKWOOD, width=1.4)
    # the logs, the far ones a little higher and further right (seen from a little above)
    for i in range(5):
        y = 150 + i * 8; x0 = 40 - i * 4; x1 = 230 - i * 4
        p.path(rrect_d(x0, y - 7, x1 - x0, 14, 7), logs[i], width=2)
        p.stroke("M%s,%s H%s" % (f(x0 + 10), f(y - 2), f(x1 - 30)), shade(logs[i], .25), 1.6, .7)
        ellipse(p, x1 - 5, y, 5, 6.5, LTWOOD, width=1.5)
        ellipse(p, x1 - 5, y, 2, 2.6, shade(LTWOOD, -.25), line=False)
    # rope lashings across the logs
    p.stroke(L([((64, 142), (48, 186)), ((128, 142), (112, 186)), ((192, 142), (176, 186))]), "#d8c08a", 4)
    p.stroke(L([((64, 142), (48, 186)), ((128, 142), (112, 186)), ((192, 142), (176, 186))]), "#7a6038", 1, .6)
    rig(p, [[(132, 46), (36, 150)], [(132, 46), (224, 148)]])


@W("dugout", "Dugout canoe", "ships/dugout", "boat", wl=176)
def dugout(p):
    bark, inner = "#6f4e33", "#4a3020"
    d = hull(p, [(24, 146, 0), (130, 150), (214, 146), (238, 140, 0), (240, 152), (228, 174), (204, 190), (70, 194), (30, 186), (22, 170)], bark, t=.6,
             lines=["M40,164 C80,166 140,168 200,164", "M50,178 C90,182 150,182 196,178", "M150,156 C170,158 190,156 220,152"])
    # the hollowed top: a lens of cut wood with the dark hollow in it
    p.path(vsmooth([(26, 148, 0), (80, 141), (180, 139), (236, 141, 0), (180, 152), (80, 154)], t=.8), LTWOOD, width=2)
    p.path(vsmooth([(40, 148, 0), (90, 144), (176, 142), (220, 143, 0), (176, 148), (90, 150)], t=.8), inner, width=1.5)
    # the flat-cut stern with its end grain
    ellipse(p, 26, 166, 7, 20, LTWOOD, width=2)
    p.path(oval_d(26, 166, 3.5, 11), "none", line=shade(LTWOOD, -.3), width=1.2)
    # a paddle lying across it
    spar(p, (60, 138), (176, 132), 4, "#b88550")
    p.path(vsmooth([(176, 128, 0), (204, 126), (214, 132), (204, 138), (176, 136, 0)], t=.7), "#b88550", width=1.6)


@W("canoe", "Canoe", "ships/birchbark-canoe", wl=180)
def canoe(p):
    birch, wood = "#efe6cf", "#b07a44"
    figure(p, 150, 104, 1.15, shirt="#b8352c", legs=False)
    d = hull(p, [(20, 112, 0), (40, 138), (84, 154), (128, 158), (176, 154), (218, 138), (236, 110, 0), (242, 130), (234, 160), (206, 182), (128, 190),
                 (50, 182), (22, 160), (14, 134)], birch, t=.7)
    with p.clip(d):
        dd = ""
        for x, y, w in ((40, 160, 16), (70, 172, 22), (104, 166, 14), (140, 178, 18), (176, 168, 12), (200, 158, 20), (226, 140, 10), (90, 182, 14),
                        (158, 160, 10), (60, 148, 12), (24, 128, 8), (120, 174, 8), (184, 182, 16)):
            dd += rrect_d(x, y, w, 2.6, 1.3)
        p.path(dd, "#3a332c", line=False, opacity=.75)
    p.path(d, "none", line=outline(birch), width=3)
    # the wooden gunwale along the sheer, the stitched bark ends
    p.tube(vsmooth([(22, 116), (44, 140), (86, 155), (128, 159), (174, 155), (214, 140), (234, 114)], closed=False), wood, 5, width=1.4)
    p.stroke("M24,124 l6,3 M22,134 l7,2 M24,144 l7,1 M232,122 l-6,3 M234,132 l-7,2 M232,142 l-7,1", "#6a4a2a", 1.8)
    # the paddle, the arms holding it
    spar(p, (176, 80), (194, 190), 4.5, wood)
    p.path(vsmooth([(190, 176, 0), (202, 184), (206, 214), (196, 222), (188, 196)], t=.8), wood, width=1.6)
    p.path(rrect_d(170, 76, 14, 5, 2.5), wood, width=1.3)
    arm(p, [(158, 114), (170, 108), (177, 92)], "#b8352c")
    arm(p, [(144, 116), (164, 132), (184, 140)], "#b8352c")


@W("kayak", "Kayak", "ships/kayak", "kayak", wl=176)
def kayak(p):
    yel, vest = "#f2b632", "#d6382c"
    figure(p, 126, 104, 1.2, shirt=vest, legs=False, hat="cap", hat_col="#2c6fa8")
    d = hull(p, [(12, 166, 0), (60, 158), (128, 152), (200, 154), (244, 158, 0), (214, 172), (128, 184), (46, 178)], yel, t=.7,
             bands=[(vsmooth([(12, 166), (60, 160), (128, 156), (200, 158), (244, 158), (200, 162), (128, 162), (60, 166)], t=.7), shade(yel, -.2))])
    p.path(oval_d(126, 152, 22, 4), "#2f2e33", width=1.6)
    # the double paddle: one blade high behind, one dipping ahead
    spar(p, (60, 98), (204, 168), 4, "#3a3c42")
    p.path(oval_d(54, 94, 14, 6, 26), "#2c6fa8", width=1.6)
    p.path(oval_d(212, 172, 14, 6, 26), "#2c6fa8", width=1.6)
    arm(p, [(120, 116), (106, 124), (98, 118)], vest)
    arm(p, [(134, 116), (150, 130), (162, 147)], vest)


@W("outrigger-canoe", "Outrigger canoe", "ships/outrigger-canoe", "boat", wl=176)
def outrigger_canoe(p):
    wood, mat, pole = "#8a5530", "#d9b679", "#a0703e"
    # the float on the far side, set back (higher), sitting in its own water; mostly hidden by the hull
    water_back(p, 146)
    p.path(vsmooth([(58, 141, 0), (126, 133), (196, 135), (214, 141, 0), (196, 150), (70, 150)], t=.8), "#7a4a28", width=2.2)
    ripple(p, 46, 226, 146, h=14)
    # the crab-claw sail: two spars fanning up from the mast foot, a concave mat between them
    mast(p, 132, 70, 160, 5, DKWOOD, lean=-4)
    a, b, c = (140, 158), (68, 30), (224, 44)
    sail(p, [a, b, c], mat, belly=(-4, -22, -4), seams=4, seam_edges=((0, 1), (0, 2)))
    spar(p, a, (b[0] - 4, b[1] - 3), 4, DKWOOD); spar(p, a, (c[0] + 4, c[1] - 2), 4, DKWOOD)
    rig(p, [[(130, 72), (30, 158)], [(130, 72), (232, 152)]])
    hull(p, [(20, 154, 0), (80, 164), (180, 164), (236, 144, 0), (232, 160), (206, 180), (60, 184), (28, 172)], wood, t=.6,
         bands=[(sheer_band_d(10, 246, 164, 6, 10, 20), "#b8352c")])
    # two booms lying across the gunwale, bent down at the far end where they are lashed to the float
    p.tube("M66,168 L92,160 L120,142 C124,139 127,139 128,143 M160,168 L186,160 L208,142 C212,139 215,139 216,143", pole, 4.5, width=1.4)
    p.stroke("M123,141 l6,4 M211,141 l6,4", "#d8c08a", 2.4)


@W("coracle", "Coracle", "ships/coracle", "boat", wl=192)
def coracle(p):
    hide, willow = "#5b3b26", "#b08a50"
    cx, cy, rx, ry = 128, 146, 84, 16
    p.path(oval_d(cx, cy, rx, ry), "#3a271a", line=outline(willow), width=2)
    figure(p, 124, 94, 1.3, shirt="#3f6e48", legs=False, hat="cap", hat_col="#8a3a2a")
    pts = [(cx - rx, cy, 0)] + [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in range(165, 0, -15)] + \
          [(cx + rx, cy, 0), (cx + rx - 6, cy + 36), (cx + 46, cy + 58), (cx, cy + 64), (cx - 46, cy + 58), (cx - rx + 6, cy + 36)]
    d = p.path(vsmooth(pts, t=.8), hide, width=3)
    with p.clip(d):
        s = ""
        for x in range(-40, 300, 22): s += "M%s,130 l50,90 M%s,130 l-50,90 " % (x, x)
        p.stroke(s, shade(hide, .25), 2, .55)
    p.path(d, "none", line=outline(hide), width=3)
    p.tube(arc_d(cx, cy, rx, ry, 180, 0), willow, 6, width=1.4)
    # the paddle worked over the front
    spar(p, (150, 100), (216, 214), 4, LTWOOD)
    p.path(oval_d(212, 206, 13, 6, 60), LTWOOD, width=1.6)
    arm(p, [(118, 106), (132, 118), (156, 112)], "#3f6e48")
    arm(p, [(132, 106), (156, 124), (176, 140)], "#3f6e48")


def _reed_curves(x0, x1, mid_top, mid_bot, end_top, end_bot, k=4):
    n = 16
    top, bot = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; u = (x - (x0 + x1) / 2) / ((x1 - x0) / 2)
        top.append((x, mid_top - (mid_top - end_top) * abs(u) ** k)); bot.append((x, mid_bot - (mid_bot - end_bot) * abs(u) ** (k * 1.1)))
    return top, bot


@W("reed-boat", "Reed boat", "ships/reed-boat", "boat", wl=180)
def reed_boat(p):
    straw, band = "#d8b65c", "#8a6a34"
    figure(p, 120, 84, 1.2, shirt="#b8352c", hat="cap", hat_col="#e8c24a", trousers="#3a3c48")
    spar(p, (150, 40), (196, 230), 4, DKWOOD)
    arm(p, [(114, 96), (130, 108), (156, 66)], "#b8352c")
    arm(p, [(126, 96), (144, 110), (164, 100)], "#b8352c")
    top, bot = _reed_curves(14, 242, 148, 186, 96, 104, k=2.2)
    pts = [(*top[0], 0)] + top[1:-1] + [(*top[-1], 0)] + bot[-2:0:-1]
    d = p.path(vsmooth(pts, t=.8), straw, width=3)
    with p.clip(d):
        # the lower bundle shaded, reed lines along both
        p.path(vsmooth([(x, (y + b) / 2 + 2) for (x, y), (_, b) in zip(top, bot)] + [(x, y + 30) for x, y in reversed(bot)], t=.8), shade(straw, -.15), line=False)
        s = ""
        for u in (.18, .34, .62, .8):
            s += vsmooth([(x, y + (b - y) * u) for (x, y), (_, b) in zip(top, bot)], closed=False) + " "
        p.stroke(s, shade(straw, -.38), 1.3, .6)
    p.path(d, "none", line=outline(straw), width=3)
    # paired rope bindings round the bundles
    s = ""
    for i in (2, 4, 7, 9, 12, 14):
        for dx in (-3, 3):
            (xa, ya), (xb, yb) = top[i], bot[i]
            s += "M%s,%s L%s,%s " % (f(xa + dx), f(ya - 1), f(xb + dx + (xb - xa) * .02), f(yb + 1))
    p.stroke(s, band, 3.4)


# ======================================================================================================================
# small boats
# ======================================================================================================================
@W("rowing-boat", "Rowing boat", "ships/skiff", "boat", wl=186)
def rowing_boat(p):
    paint = "#3f7cb8"
    # the far oar's loom above the gunwale, the near oar through its rowlock into the water
    spar(p, (92, 132), (140, 152), 4.5, LTWOOD)
    d = hull(p, [(34, 146, 0), (128, 156), (230, 134, 0), (220, 164), (196, 190), (90, 198), (48, 190), (40, 168, 0)], paint, t=.5,
             bands=[(sheer_band_d(20, 240, 156, 6, 12, 26), "#f2f1ec")],
             lines=[sheer_d(20, 240, 170, 12, 26), sheer_d(20, 240, 181, 6, 18), sheer_d(20, 240, 191, 2, 10)])
    p.tube(sheer_d(34, 230, 156, 10, 22), LTWOOD, 5, width=1.4)
    p.path(rrect_d(130, 150, 6, 8, 2), BRASS, width=1.2)
    spar(p, (104, 138), (190, 214), 5, LTWOOD)
    p.path(oval_d(184, 206, 14, 6, 42), LTWOOD, width=1.6)
    p.path(rrect_d(100, 134, 10, 6, 3), shade(LTWOOD, -.2), width=1.2)


@W("punt", "Punt", "ships/punt-ship", "boat", wl=184)
def punt(p):
    wood = "#b07a44"
    figure(p, 50, 78, 1.35, shirt="#f2f1ec", hat="straw", trousers="#3a4a6a")
    hull(p, [(14, 146, 0), (240, 146, 0), (230, 172, 0), (26, 172, 0)], wood, t=0,
         bands=[(146, 6, shade(wood, .2))], lines=["M18,158 H236", "M22,166 H232"])
    # cushions for passengers
    p.path(rrect_d(150, 132, 46, 15, 6), "#b8352c", width=2)
    p.path(rrect_d(102, 136, 40, 11, 5), "#2f6f5a", width=2)
    # the long pole held near-upright, its foot in the water astern
    spar(p, (84, 16), (58, 236), 4, "#c9a86a")
    arm(p, [(44, 94), (56, 102), (69, 106)], "#f2f1ec")
    arm(p, [(56, 92), (66, 82), (73, 76)], "#f2f1ec")


@W("gondola", "Gondola", "ships/gondola", wl=190)
def gondola(p):
    blk, gold = "#24272c", "#d6a73c"
    figure(p, 62, 60, 1.3, shirt="#f4f2ee", hat="straw", trousers="#24272c")
    with p.clip(rrect_d(51, 70.4, 22.1, 28.6, 8.5)):
        p.stroke("M40,76 H90 M40,82 H90 M40,88 H90 M40,94 H90", "#2a3f7a", 2.4)
    d = hull(p, [(24, 112, 0), (40, 132), (90, 152), (150, 156), (200, 144), (222, 120), (230, 108, 0), (234, 124), (224, 156), (196, 184), (128, 196),
                 (66, 190), (36, 166), (22, 134)], blk, t=.7)
    p.stroke(sheer_d(30, 226, 154, 34, 40), gold, 2, .9)
    # the steel ferro on the bow: a curved blade with six teeth
    p.path(vsmooth([(222, 122, 0), (226, 76), (232, 60), (246, 56, 0), (240, 66), (236, 80), (234, 124, 0)], t=.6), "#d3d8de", width=1.8)
    p.path("".join(rrect_d(234, y, 9, 3.4, 1.5) for y in (84, 92, 100, 108, 116)), "#d3d8de", width=1.2)
    # the red seat amidships, the forcola rowlock, the long oar
    p.path(rrect_d(124, 138, 48, 18, 6), "#a8302a", width=2)
    p.path(rrect_d(120, 134, 8, 22, 3), gold, width=1.4)
    p.path(vsmooth([(86, 150, 0), (84, 134), (92, 126), (98, 132), (94, 150, 0)], t=.7), "#7a4a28", width=1.6)
    spar(p, (60, 98), (136, 228), 4, "#b88550")
    p.path(oval_d(130, 218, 14, 5, 60), "#b88550", width=1.4)
    arm(p, [(56, 74), (66, 88), (80, 100)], "#f4f2ee")
    arm(p, [(68, 74), (80, 86), (92, 120)], "#f4f2ee")


@W("sampan", "Sampan", "ships/sampan", "boat", wl=184)
def sampan(p):
    wood, mat = "#8b5e34", "#c9a35e"
    figure(p, 44, 78, 1.25, shirt="#3d5e8a", hat="cone", trousers="#2a2f3a")
    # the arched woven cover amidships
    cv = p.path(vsmooth([(90, 152, 0), (92, 124), (106, 112), (164, 112), (178, 124), (180, 152, 0)], t=.8), mat, width=2.4)
    with p.clip(cv):
        p.stroke("".join("M%s,100 V160 " % x for x in range(100, 180, 12)), shade(mat, -.35), 1.6, .7)
        p.path(vsmooth([(84, 154, 0), (88, 128), (100, 118), (104, 128), (104, 154, 0)], t=.8), "#3a2a1c", line=False, opacity=.8)
    hull(p, [(18, 148, 0), (130, 154), (228, 136, 0), (236, 144), (216, 172), (128, 188), (42, 184), (22, 170)], wood, t=.6,
         bands=[(sheer_band_d(10, 246, 152, 6, 4, 20), shade(wood, .25))], lines=[sheer_d(10, 246, 168, 2, 14)])
    # the stern sculling oar
    spar(p, (64, 100), (16, 222), 4.5, LTWOOD)
    p.path(oval_d(20, 212, 13, 5, 112), LTWOOD, width=1.4)
    arm(p, [(38, 92), (48, 104), (58, 112)], "#3d5e8a")
    arm(p, [(50, 92), (60, 98), (66, 98)], "#3d5e8a")


@W("fishing-boat", "Fishing boat", "ships/fishing-boat", "fishing boat", wl=194)
def fishing_boat(p):
    blue, orange = "#2f5a8a", "#e07b2a"
    # the stern gantry and its warps into the water, the mast with its derrick
    p.path(poly([(30, 150), (38, 74), (64, 74), (70, 150), (62, 150), (56, 84), (44, 84), (38, 150)]), orange, width=2)
    rig(p, [[(40, 80), (6, 214)], [(56, 80), (14, 220)]], col="#5a5e64", w=1.4)
    mast(p, 126, 40, 150, 6, WHITE)
    spar(p, (126, 60), (210, 104), 4, orange)
    spar(p, (124, 64), (40, 94), 4, orange)
    rig(p, [[(126, 42), (210, 104)], [(126, 42), (40, 94)], [(210, 104), (214, 140)]], col="#5a5e64")
    # the hull with a high bow
    d = hull(p, [(16, 148, 0), (110, 152), (196, 144), (240, 124, 0), (234, 152), (222, 184), (200, 206), (48, 208), (22, 198), (16, 172, 0)], blue, t=.5,
             boot=BOOT, boot_y=200, bands=[(sheer_band_d(8, 248, 150, 6, 4, 30), WHITE)])
    p.tube(sheer_d(16, 240, 150, 2, 26), WHITE, 4, width=1.4)
    # net drum, wheelhouse forward
    p.path(rrect_d(70, 124, 34, 26, 3), "#3a7a4a", width=2)
    p.stroke("M74,130 H100 M74,137 H100 M74,144 H100", shade("#3a7a4a", .35), 1.6)
    p.path(rrect_d(66, 132, 42, 8, 2), "#5a5e64", width=1.5)
    rect(p, 146, 96, 52, 50, WHITE, r=3)
    p.path(poly([(142, 96), (202, 96), (206, 88), (146, 88)]), "#c9ced4", width=2)
    window_row(p, 152, 196, 104, 120, 3, gap=4, r=2)
    mast(p, 172, 54, 90, 3, "#c9ced4")
    p.circle(172, 54, 3, "#f0a531", width=1.2)
    p.path(rrect_d(132, 108, 10, 38, 3), "#c9ced4", width=1.8)
    p.circle(160, 134, 7, "#e8483a", width=1.6); p.circle(160, 134, 3.4, WHITE, width=1.2)
    portholes(p, 210, 226, 160, 7, 2)


@W("speedboat", "Speedboat", word="speedboat", wl=190)
def speedboat(p):
    red = "#d0382c"
    # the driver behind the windscreen, a seat back, the outboard motor on the transom
    figure(p, 118, 112, 1.15, shirt="#f2f1ec", hat="cap", hat_col="#2f2e33", legs=False)
    p.path(rrect_d(90, 116, 12, 30, 4), "#2c3a52", width=1.8)
    p.path(vsmooth([(4, 122, 0), (26, 118), (34, 126), (34, 150, 0), (30, 154), (28, 208, 0), (18, 208, 0), (18, 154), (6, 148, 0)], t=.5), "#2f2e33", width=2)
    p.path(rrect_d(8, 126, 22, 4, 2), "#c9ced4", line=False)
    hull(p, [(26, 144, 0), (120, 142), (200, 134), (248, 124, 0), (228, 148), (170, 172), (40, 192, 0)], WHITE, t=.5,
         bands=[(vsmooth([(20, 158, 0), (120, 154), (244, 132, 0), (240, 140, 0), (120, 164), (20, 168, 0)], t=.5), red)], boot="#2c3a52", boot_y=180)
    glass(p, [(132, 142, 0), (148, 116, 0), (162, 116, 0), (170, 138, 0)], t=0, width=2)
    p.tube("M126,142 H200", "#c9ced4", 3, width=1.2)

    def after(p):
        foam(p, [(-6, 176, 0), (8, 168), (30, 176), (54, 190, 0), (30, 200), (-6, 200, 0)])
        foam(p, [(150, 190, 0), (172, 176), (196, 164), (192, 180), (176, 192, 0)])
        p.stroke("M54,198 C90,200 120,198 160,196 M70,208 C110,210 140,208 180,204", "#ffffff", 2.2, .8)
    return after


@W("hovercraft", "Hovercraft", wl=204, waves=((10, 20, 30), (200, 22, 40), (40, 40, 32), (150, 42, 48)))
def hovercraft(p):
    red, rubber = "#cf3b30", "#2c2d31"
    # two ducted fans and their rudders at the back
    for x in (36, 58):
        p.path(rrect_d(x - 14, 72, 28, 82, 9), shade(GREY, -.15 if x == 36 else 0), width=2.2)
        p.path(rrect_d(x - 8, 78, 16, 70, 6), "#3a3c42", width=1.2)
        p.path(rrect_d(x - 2, 82, 4, 62, 2), "#c9ced4", width=1)
    p.path(poly([(14, 86), (22, 86), (22, 146), (14, 146)]), red, width=1.8)
    # the skirt: a black rubber cushion with fingers at its foot
    sk = p.path(vsmooth([(16, 172, 0), (240, 172, 0), (246, 186), (240, 204, 0), (16, 204, 0), (10, 186)], t=.7), rubber, width=2.4)
    with p.clip(sk): p.stroke("".join("M%s,190 V210 " % x for x in range(22, 240, 10)), "#4a4b50", 2)
    # the body: a red deck band, the white cabin with a raked front
    hull(p, [(12, 152, 0), (232, 152, 0), (244, 172, 0), (12, 174, 0)], WHITE, t=0, bands=[(162, 12, red)])
    p.path(vsmooth([(72, 152, 0), (74, 116), (80, 110), (186, 110), (214, 122), (226, 152, 0)], t=.4), WHITE, width=2.6)
    window_row(p, 88, 176, 118, 134, 6, gap=4, r=2)
    glass(p, [(184, 116, 0), (206, 124, 0), (216, 140, 0), (184, 140, 0)], t=0, width=2)
    p.path(rrect_d(110, 98, 34, 12, 3), "#c9ced4", width=2)

    def after(p):
        for x0, x1 in ((2, 30), (226, 254), (60, 90), (150, 190)):
            foam(p, [(x0, 210, 0), ((x0 + x1) / 2, 196), (x1, 210, 0), ((x0 + x1) / 2, 214)])
    return after


# ======================================================================================================================
# under sail: fore-and-aft rigs, lateen, junk
# ======================================================================================================================
@W("sailing-boat", "Sailing boat", word="sailing boat", wl=196)
def sailing_boat(p):
    blue = "#2f6db0"
    mast(p, 122, 26, 172, 5, "#c9ced4")
    fa_sail(p, (124, 30), (124, 160), (46, 162), "#f7f5ee", belly=12, seams=3, battens=3)
    fa_sail(p, (121, 46), (214, 164), (138, 158), "#f7f5ee", belly=8, seams=2)
    spar(p, (124, 162), (44, 164), 4, "#c9ced4")
    rig(p, [[(122, 28), (40, 172)]], col="#5a5e64")
    pennant(p, 122, 24, "#d6382c", 18, 6)
    hull(p, [(40, 168, 0), (140, 172), (218, 162, 0), (208, 184), (178, 200), (66, 202), (44, 194)], blue, t=.5,
         bands=[(sheer_band_d(30, 228, 170, 5, 4, 10), WHITE)])
    p.path(poly([(104, 200), (128, 200), (124, 230), (112, 230)]), shade(blue, -.2), width=2)


@W("yacht", "Yacht", word="yacht", wl=196, scale=.92)
def yacht(p):
    navy = "#1f2b45"
    mast(p, 126, 12, 176, 5, "#c9ced4")
    # a great striped spinnaker ahead of the mast, the battened mainsail behind it
    def stripes(p):
        p.path(poly([(150, 0), (190, 0), (170, 200), (150, 200)]), "#f2c232", line=False)
        p.path(poly([(210, 0), (260, 0), (260, 200), (200, 200)]), "#2c6fa8", line=False)
    sp = p.path(vsmooth([(130, 20, 0), (196, 30), (240, 76), (246, 130), (232, 162, 0), (196, 150), (156, 166, 0), (148, 112), (136, 58)], t=.9), RED, width=2.2)
    with p.clip(sp): stripes(p)
    p.path(sp, "none", line=outline(RED), width=2.2)
    fa_sail(p, (128, 16), (128, 168), (36, 170), "#eef0f2", belly=16, seams=0, battens=5, batten_col="#3a3c42")
    spar(p, (128, 170), (32, 172), 4, "#3a3c42")
    rig(p, [[(126, 14), (24, 176)], [(232, 162), (240, 172)], [(156, 166), (150, 176)]], col="#5a5e64")
    # the fin keel and spade rudder under water, the sleek low hull
    p.path(poly([(110, 194), (136, 194), (130, 232), (118, 232)]), "#3a3c42", width=2)
    p.path(oval_d(124, 234, 16, 5), "#3a3c42", width=2)
    p.path(poly([(44, 196), (58, 196), (54, 222), (46, 222)]), "#3a3c42", width=2)
    hull(p, [(20, 176, 0), (130, 178), (242, 168, 0), (226, 188), (196, 200), (48, 200), (24, 192)], navy, t=.5,
         bands=[(sheer_band_d(10, 250, 182, 3, 2, 10), "#d6a73c")])


@W("catamaran", "Catamaran", wl=198)
def catamaran(p):
    teal = "#1f8a8a"
    far_wl = 164
    hk = [(18, 178, 0), (210, 176, 0), (207, 192), (196, 206), (40, 206), (22, 198)]
    fk = [(x + 40, y - 34, *r) for x, y, *r in hk]
    # the water reaches back to the far hull's waterline; the far hull sits in it
    water_back(p, far_wl)
    hull(p, fk, shade(WHITE, -.18), t=.5, bands=[(fk[0][1] + 4, 5, shade(teal, -.2))])
    ripple(p, 52, 256, far_wl, h=22)
    # the open trampoline between the hulls: beams and a net, water seen through it
    net = poly([(40, 178), (204, 177), (244, 143), (80, 144)])
    with p.clip(net):
        p.stroke("".join("M%s,180 l40,-40 " % x for x in range(0, 260, 12)) + "".join("M%s,140 l40,40 " % x for x in range(0, 260, 12)), "#3a3c42", 1.1, .7)
    p.tube("M40,178 L80,144 M142,177 L182,143 M204,177 L244,143", "#c9ced4", 5, width=1.4)
    p.stroke("M80,144 H244", "#5a5e64", 1.6, .8)
    mast(p, 158, 12, 160, 5, "#c9ced4")
    sail(p, [(160, 16), (104, 20), (64, 146), (160, 144)], "#eef0f2", belly=(0, 14, 3, 0), seams=4, seam_edges=((0, 3), (1, 2)))
    fa_sail(p, (157, 34), (224, 158), (176, 148), "#eef0f2", belly=7, seams=2)
    spar(p, (160, 146), (60, 148), 4, "#3a3c42")
    rig(p, [[(158, 14), (30, 180)], [(158, 14), (236, 146)]], col="#5a5e64")
    hull(p, hk, WHITE, t=.5, bands=[(182, 6, teal)])


@W("felucca", "Felucca", "ships/felucca", "sail", wl=194, scale=.92)
def felucca(p):
    wood = "#2f7fb8"
    mast(p, 166, 92, 166, 6, DKWOOD, lean=6)
    lateen(p, (230, 146), (40, 14), (46, 154), "#f7f3e8", belly=16, seams=3, yard=DKWOOD)
    rig(p, [[(172, 92), (226, 156)], [(46, 154), (40, 164)]])
    hull(p, [(30, 160, 0), (130, 168), (226, 150, 0), (218, 170), (194, 190), (64, 194), (38, 184)], WHITE, t=.6,
         bands=[(sheer_band_d(20, 236, 166, 8, 4, 16), wood), (sheer_band_d(20, 236, 178, 4, 2, 10), "#d6a73c")])
    p.tube(sheer_d(30, 226, 164, 4, 14), DKWOOD, 4, width=1.3)


@W("dhow", "Dhow", "ships/dhow", wl=198, scale=.92)
def dhow(p):
    teak, cream = "#5e3a20", "#efe4c8"
    # two masts raked forward, each with a lateen sail
    mast(p, 156, 50, 146, 7, DKWOOD, lean=10)
    mast(p, 74, 78, 130, 5, DKWOOD, lean=6)
    lateen(p, (118, 104), (30, 38), (36, 122), cream, belly=10, seams=2, yard=DKWOOD, yard_w=3.5)
    lateen(p, (236, 112), (84, 10), (96, 136), cream, belly=16, seams=3, yard=DKWOOD)
    rig(p, [[(166, 52), (238, 120)], [(166, 52), (100, 140)], [(80, 78), (24, 128)]])
    # the hull: a long raking stem, the high square stern with its carved transom and rail
    d = hull(p, [(20, 112, 0), (60, 124), (130, 140), (196, 134), (234, 112), (254, 96, 0), (238, 122), (214, 170), (190, 202), (64, 206), (32, 194), (24, 152)],
             teak, t=.6, bands=[(sheer_band_d(14, 250, 132, 5, 18, 30), "#e8dcc0")], lines=[sheer_d(14, 250, 152, 14, 26), sheer_d(14, 250, 172, 8, 18)],
             boot="#ece6d6", boot_y=184)
    # the carved stern gallery: a square box with arched lights over the stern
    p.path(rrect_d(12, 92, 50, 30, 2), "#8a5a32", width=2.2)
    p.path(rrect_d(10, 88, 54, 6, 2), "#c9a35e", width=1.6)
    p.path("".join(rect_d(x, 100, 8, 14, (4, 4, 0, 0)) for x in (18, 32, 46)), "#2a1c10", line="#c9a35e", width=1.4)
    p.path(poly([(26, 196), (14, 200), (12, 228), (30, 214)]), DKWOOD, width=1.8)


@W("junk", "Junk", "ships/junk", wl=198, scale=.92)
def junk(p):
    hullc, sailc = "#5a3a24", "#b5532f"
    for x, top, bot, h in ((64, 40, 124, 1), (152, 14, 134, 1), (214, 54, 128, 1)):
        mast(p, x, top - 4, bot + 6, 6, DKWOOD, lean=6 if x == 214 else 0)
    batten_sail(p, 64, 46, 116, 8, 44, sailc, n=5, rise=10, belly=10, sheet_to=(30, 128))
    batten_sail(p, 152, 18, 130, 14, 74, sailc, n=7, rise=16, belly=16, sheet_to=(70, 140))
    batten_sail(p, 218, 58, 124, 10, 40, sailc, n=5, rise=10, belly=10, sheet_to=(196, 136))
    # a high overhanging stern, a flat raised bow, the rudder hung astern
    p.path(poly([(22, 150), (36, 150), (40, 222), (16, 214)]), DKWOOD, width=2)
    hull(p, [(14, 104, 0), (46, 112), (76, 132), (140, 142), (200, 136), (234, 116, 0), (242, 120, 0), (226, 172), (200, 200), (66, 204), (40, 190),
             (26, 150)], hullc, t=.6,
         bands=[(sheer_band_d(6, 248, 136, 7, 34, 26), "#c0392b"), (sheer_band_d(6, 248, 146, 3, 30, 22), "#e2b23c")],
         lines=[sheer_d(6, 248, 164, 24, 18), sheer_d(6, 248, 180, 14, 12)])
    p.path(poly([(12, 96), (50, 104), (50, 112), (12, 104)]), "#c0392b", width=1.8)
    # the eye on the bow
    p.path(oval_d(214, 146, 9, 6), WHITE, width=1.6)
    p.circle(216, 146, 3.6, "#1d1a18", line=False)


@W("egyptian-boat", "Egyptian boat", "ships/egyptian-boat", "boat", wl=196)
def egyptian_boat(p):
    ochre, green, blue = "#c8913f", "#3f8a5a", "#2f6fa8"
    # one mast with a broad square sail between two yards, the lifts from the masthead
    mast(p, 132, 28, 150, 7, DKWOOD)
    sq_sail(p, 132, 44, 112, 142, 150, "#f4efe2", belly=5, seams=3, yard=DKWOOD, foot_yard=True)
    rig(p, [[(132, 30), (66, 44)], [(132, 30), (90, 44)], [(132, 30), (174, 44)], [(132, 30), (198, 44)], [(132, 30), (28, 136)], [(132, 30), (226, 132)]])
    # the cabin on deck, the crescent hull with papyrus-bundle ends
    p.path(rrect_d(56, 120, 40, 26, 2), "#e8dcc0", width=2)
    with p.clip(rrect_d(56, 120, 40, 26, 2)): p.stroke("M62,120 V146 M72,120 V146 M82,120 V146 M92,120 V146", "#b8352c", 3)
    top = [(16, 92), (30, 120), (60, 142), (128, 150), (196, 142), (224, 124), (238, 102)]
    bot = [(240, 112), (232, 150), (204, 186), (128, 198), (52, 186), (24, 150), (14, 112)]
    d = p.path(vsmooth([(*top[0], 0)] + top[1:-1] + [(*top[-1], 0)] + bot[:-1] + [(*bot[-1], 0)], t=.8), ochre, width=3)
    with p.clip(d):
        for y, c in ((150, blue), (158, ochre), (162, green), (170, shade(ochre, -.15))):
            p.path(vsmooth([(x, yy + (y - 150) + 8) for x, yy in top] + [(x, yy + (y - 150) + 14) for x, yy in reversed(top)], t=.8), c, line=False)
    p.path(d, "none", line=outline(ochre), width=3)
    # the papyrus-umbel finials, the stern curling inboard
    p.path(vsmooth([(14, 96, 0), (10, 78), (24, 66), (36, 72), (30, 80), (22, 82), (22, 94, 0)], t=.8), green, width=2)
    p.path(vsmooth([(238, 106, 0), (236, 86), (248, 76, 0), (250, 92), (244, 104, 0)], t=.8), green, width=2)
    # the steering oars on their posts at the stern
    mast(p, 40, 110, 146, 5, DKWOOD)
    spar(p, (52, 112), (22, 226), 4.5, LTWOOD)
    p.path(oval_d(26, 214, 16, 6, 104), LTWOOD, width=1.6)


# ======================================================================================================================
# oared warships and northern ships
# ======================================================================================================================
@W("trireme", "Trireme", "ships/trireme", wl=196, waves=((10, 40, 30), (150, 44, 34), (200, 48, 42)))
def trireme(p):
    dark, red, bronze = "#3b2a22", "#b8352c", "#c08a3c"
    mast(p, 128, 50, 146, 6, DKWOOD)
    sq_sail(p, 128, 58, 120, 88, 96, "#f1e8d2", belly=6, seams=2, yard=DKWOOD)
    rig(p, [[(128, 52), (30, 142)], [(128, 52), (222, 146)]])
    # the hull: the curling stern ornament, the bronze ram at the waterline
    d = hull(p, [(30, 92, 0), (20, 104), (24, 132), (40, 146), (128, 150), (222, 146, 0), (230, 152), (228, 186, 0), (210, 200), (60, 202), (36, 190),
                 (22, 160), (14, 120), (16, 96), (26, 84)], dark, t=.6,
             bands=[(sheer_band_d(10, 240, 148, 7, 6, 4), red), (sheer_band_d(10, 240, 156, 30, 6, 4), "#86664a")])
    # the outrigger rail for the top bank; three rows of ports, each staggered; parallel oars, the top bank longest
    p.path(sheer_band_d(30, 226, 152, 5, 4, 2), "#7a5a40", width=1.6)
    # (the two lower banks show as port rows with the oar looms just leaving them, the top bank as full oars)
    low = [(68 + i * 20, 166) for i in range(8)] + [(60 + i * 20, 178) for i in range(8)]
    p.path(circles_d(low, 2.8), "#1a1210", line=False)
    oars(p, low, -4, 12, col="#b8965e", w=2.6, blade=None)
    top = [(58 + i * 20, 154) for i in range(8)]
    p.path(circles_d(top, 2.6), "#1a1210", line=False)
    oars(p, top, -19, 58, col="#e0c488", w=2.8, blade=(8, 3.2))
    p.path(vsmooth([(222, 182, 0), (248, 188, 0), (250, 196, 0), (226, 204, 0)], t=0), bronze, width=2)
    p.stroke("M228,186 L244,190 M228,194 L246,196", shade(bronze, -.3), 1.4)
    p.path(oval_d(212, 160, 9, 5), WHITE, width=1.5)
    p.circle(214, 160, 3, "#1d1a18", line=False)


@W("galley", "Galley", "ships/galley", wl=196, waves=((10, 30, 30), (146, 34, 34), (112, 48, 48)))
def galley(p):
    hullc, red = "#7a1f1c", "#d6a73c"
    # two lateen masts
    mast(p, 170, 56, 150, 6, DKWOOD, lean=4)
    mast(p, 104, 68, 150, 5, DKWOOD, lean=3)
    lateen(p, (146, 100), (52, 30), (60, 140), "#f4efe2", belly=10, seams=2, yard=DKWOOD, yard_w=3.5)
    lateen(p, (236, 120), (110, 20), (124, 142), "#f4efe2", belly=14, seams=3, yard=DKWOOD)
    rig(p, [[(174, 56), (230, 150)], [(108, 68), (40, 150)]])
    # one bank of long sweeps
    # the low hull with its outrigger rail, the beak forward, the awning over the raised stern
    hull(p, [(18, 136, 0), (60, 148), (130, 154), (214, 150), (230, 144, 0), (228, 160), (210, 190), (60, 196), (28, 180)], hullc, t=.6,
         bands=[(sheer_band_d(10, 246, 152, 6, 12, 6), red), (sheer_band_d(10, 246, 160, 8, 12, 6), "#5a1a18")])
    p.path(poly([(222, 148), (252, 144), (226, 158)]), DKWOOD, width=1.8)
    oars(p, [(54 + i * 12, 164) for i in range(15)], -24, 56, col="#d8bc80", w=2.6, blade=(8, 3))
    p.path(vsmooth([(14, 136, 0), (16, 116), (40, 108), (70, 116), (72, 136, 0)], t=.7), "#e8dcc0", width=2)
    with p.clip(vsmooth([(14, 136, 0), (16, 116), (40, 108), (70, 116), (72, 136, 0)], t=.7)):
        p.stroke("M24,100 V140 M38,100 V140 M52,100 V140 M66,100 V140", "#b8352c", 5)
    p.path(rrect_d(10, 98, 8, 12, 3), "#f0c050", width=1.4)


@W("longship", "Longship", "ships/longship", wl=196)
def longship(p):
    wood = "#7a5230"
    mast(p, 128, 24, 150, 7, DKWOOD)
    sq_sail(p, 128, 32, 118, 120, 130, "#f2ece0", belly=7, seams=0, yard=DKWOOD,
            stripes=["#f2ece0", RED, "#f2ece0", RED, "#f2ece0", RED, "#f2ece0", RED, "#f2ece0"])
    rig(p, [[(128, 26), (26, 120)], [(128, 26), (226, 112)]])
    # the symmetric clinker hull, its high stem and stern posts
    top = sheer_pts(14, 236, 152, 70, 76, n=6)
    d = hull(p, [(14, 82, 0), (24, 116), (46, 142), (128, 154), (210, 142), (230, 116), (236, 80, 0), (242, 96), (238, 136), (216, 176), (180, 194),
                 (128, 198), (76, 194), (40, 176), (18, 136), (10, 100)], wood, t=.7,
             lines=[sheer_d(0, 256, 166, 70, 76), sheer_d(0, 256, 178, 58, 62), sheer_d(0, 256, 190, 44, 46)])
    oars(p, [(66 + i * 17.5, 164) for i in range(8)], -18, 48, col="#d8bc80", w=2.4, blade=(8, 3))
    # shields along the gunwale
    for i, c in enumerate(("#d6a73c", RED, "#2f5a8a", "#d6a73c", RED, "#2f5a8a", "#d6a73c", RED, "#2f5a8a")):
        x = 58 + i * 17.5
        p.circle(x, 152 - (6 if i in (0, 8) else 0), 8, c, width=1.6)
        p.circle(x, 152 - (6 if i in (0, 8) else 0), 2.6, "#c9ced4", width=1)
    # the dragon head on the stem, the curled tail on the stern
    p.path(vsmooth([(232, 84, 0), (234, 66), (242, 54), (252, 56, 0), (246, 62), (250, 66, 0), (242, 68), (240, 86, 0)], t=.6), "#d6a73c", width=2)
    p.circle(243, 59, 1.8, "#1d1a18", line=False)
    p.path(vsmooth([(234, 62, 0), (228, 50), (236, 56, 0)], t=.5), RED, width=1.4)
    p.tube(vsmooth([(14, 86), (12, 70), (22, 64), (28, 72), (22, 76)], closed=False), wood, 6, width=1.6)


@W("cog", "Cog", "ships/cog", wl=200, scale=.92)
def cog(p):
    wood, castle = "#8b5e36", "#a8743e"
    mast(p, 130, 14, 146, 8, DKWOOD)
    sq_sail(p, 130, 30, 120, 112, 124, "#f2ece0", belly=8, seams=3, yard=DKWOOD)
    p.path(rrect_d(120, 12, 20, 10, 2), castle, width=2)
    rig(p, [[(130, 16), (22, 112)], [(130, 16), (236, 118)], [(124, 18), (40, 134)], [(136, 18), (210, 134)]])
    # a deep round clinker hull with straight raked stem and sternpost, the rudder hung on the sternpost
    p.path(poly([(28, 150), (40, 150), (48, 214), (30, 208)]), DKWOOD, width=2)
    hull(p, [(22, 126, 0), (128, 138), (232, 124, 0), (210, 206, 0), (54, 208, 0)], wood, t=.4,
         lines=[sheer_d(0, 256, 150, 14, 16), sheer_d(0, 256, 164, 10, 10), sheer_d(0, 256, 178, 6, 6), sheer_d(0, 256, 192, 2, 2)])
    # castles at both ends, crenellated
    def castle_box(x0, x1, y0, y1):
        top = "".join(rrect_d(x, y0 - 6, 6, 7) for x in range(int(x0) + 2, int(x1) - 4, 10))
        p.path(top, castle, width=1.6)
        p.path(rrect_d(x0, y0, x1 - x0, y1 - y0, 1), castle, width=2.2)
        p.stroke("".join("M%s,%s V%s " % (f(x), f(y0 + 3), f(y1 - 3)) for x in range(int(x0) + 10, int(x1) - 4, 12)), shade(castle, -.3), 1.4)
    castle_box(18, 70, 102, 128)
    castle_box(192, 240, 102, 126)
    p.path(poly([(192, 126), (240, 126), (226, 140), (200, 138)]), shade(castle, -.2), width=1.8)


# ======================================================================================================================
# square-rigged ships: carrack to clipper
# ======================================================================================================================
def square_mast(p, x, foot, levels, col=SAIL, yard=DKWOOD, mast_col=DKWOOD, w=6, top=None, belly=7, seams=2, tops=()):
    """a mast with a stack of square sails: levels (top, bot, wt, wb) listed from the course (lowest) up; the upper
    sails are drawn first so each lower sail's yard lies across the foot of the one above; tops: y of round fighting
    tops / crosstrees"""
    mast(p, x, top if top is not None else levels[-1][0] - 10, foot, w, mast_col)
    for t, b, wt, wb in reversed(levels):
        sq_sail(p, x, t, b, wt, wb, col, belly=belly * (b - t) / 70, seams=seams if b - t > 24 else 0, yard=None)
    if yard: p.tube("".join("M%s,%s H%s " % (f(x - wt / 2 - 5), f(t), f(x + wt / 2 + 5)) for t, b, wt, wb in levels), yard, 4.5, width=1.4)
    for y in tops: p.path(rrect_d(x - 9, y - 3, 18, 6, 2), mast_col, width=1.6)


def jibs(p, mast_top, mast_x, mast_foot, boom_end, n=2, col=SAIL):
    """head sails on the stays from the foremast to the bowsprit"""
    for i in range(n):
        u = .15 + i * .3
        head = (mast_x + 2, mast_top + (mast_foot - mast_top) * (u * .5))
        tack = (boom_end[0] - (n - 1 - i) * 14 * 0 - i * 16, boom_end[1] + i * 6)
        clew = (mast_x + 12 + i * 10, mast_foot - 8 - i * 4)
        fa_sail(p, head, tack, clew, col, belly=6, seams=0)


def stern_windows(p, x, y, w, h, n, col="#f0c050", frame="#5a3a24"):
    p.path(rrect_d(x, y, w, h, 2), frame, width=1.6)
    window_row(p, x + 3, x + w - 3, y + 3, y + h - 3, n, gap=3, r=1.5, col=col, glint=False, width=1)


@W("carrack", "Carrack", "ships/carrack", wl=200, scale=.9)
def carrack(p):
    wood, castle, band = "#7a4a2a", "#9a6a3c", "#d6a73c"
    spar(p, (232, 104), (254, 78), 4, DKWOOD)
    mast(p, 60, 26, 100, 5, DKWOOD)
    lateen(p, (100, 76), (26, 24), (32, 86), SAIL, belly=8, seams=2, yard=DKWOOD, yard_w=3.5)
    square_mast(p, 206, 112, [(58, 110, 60, 68), (34, 56, 34, 42)], tops=(56,))
    square_mast(p, 132, 136, [(42, 120, 92, 102), (16, 40, 48, 62)], tops=(40,))
    rig(p, [[(132, 14), (60, 28)], [(132, 14), (206, 32)], [(206, 32), (250, 82)], [(132, 40), (26, 92)], [(206, 56), (244, 98)]])
    # the round hull, the tall castles fore and aft
    hull(p, [(20, 126, 0), (128, 138), (214, 128), (232, 124, 0), (228, 150), (214, 188), (196, 208), (64, 210), (34, 196), (22, 160)], wood, t=.5,
         bands=[(sheer_band_d(0, 256, 146, 5, 10, 14), band), (sheer_band_d(0, 256, 172, 4, 6, 8), shade(wood, -.25))],
         lines=[sheer_d(0, 256, 160, 8, 10), sheer_d(0, 256, 186, 4, 4)])
    for pts in ([(14, 84), (82, 90), (84, 132), (22, 132)], [(176, 100), (248, 92), (238, 116), (222, 132), (178, 134)]):
        d = p.path(poly(pts), castle, width=2.2)
        with p.clip(d):
            y0 = min(q[1] for q in pts)
            p.path(rrect_d(0, y0 + 6, 256, 5), RED, line=False)
            p.stroke("".join("M%s,%s V%s " % (x, f(y0 + 14), f(y0 + 24)) for x in range(10, 250, 7)), shade(castle, -.35), 1.4)
        p.path(d, "none", line=outline(castle), width=2.2)
    stern_windows(p, 24, 108, 40, 12, 4)
    pennant(p, 132, 10, RED, 28, 7)


@W("caravel", "Caravel", "ships/caravel", wl=200, scale=.9)
def caravel(p):
    wood, band = "#c28c52", "#e0c070"
    for x, top, foot, lean in ((74, 50, 124, 3), (138, 18, 144, 5), (196, 52, 140, 6)):
        mast(p, x, top, foot, 6 if x == 138 else 5, DKWOOD, lean=lean)
    lateen(p, (112, 98), (22, 40), (28, 120), SAIL, belly=8, seams=2, yard=DKWOOD, yard_w=3.5)
    lateen(p, (226, 132), (80, 8), (90, 140), SAIL, belly=14, seams=3, yard=DKWOOD)
    lateen(p, (248, 122), (160, 54), (166, 136), SAIL, belly=9, seams=2, yard=DKWOOD, yard_w=3.5)
    rig(p, [[(143, 20), (230, 140)], [(78, 50), (20, 128)]])
    for x, y in ((143, 16), (79, 48), (202, 50)): pennant(p, x, y, RED, 20, 6)
    hull(p, [(18, 116, 0), (66, 120), (80, 140), (150, 148), (220, 138), (238, 128, 0), (232, 150), (212, 190), (190, 208), (64, 210), (32, 194), (22, 150)],
         wood, t=.5, bands=[(sheer_band_d(0, 256, 148, 5, 30, 18), RED), (sheer_band_d(0, 256, 153, 5, 30, 18), "#f0c040"), (sheer_band_d(0, 256, 170, 4, 22, 10), "#5a3a20")],
         lines=[sheer_d(0, 256, 164, 26, 14), sheer_d(0, 256, 178, 18, 8), sheer_d(0, 256, 192, 8, 4)])
    p.path(poly([(16, 108), (72, 112), (74, 120), (18, 118)]), shade(wood, -.2), width=1.8)
    p.stroke("M24,110 V118 M34,110 V118 M44,111 V119 M54,111 V119 M64,112 V120", shade(wood, .3), 1.4)


@W("galleon", "Galleon", "ships/galleon", wl=202, scale=.9)
def galleon(p):
    wood, gold, red = "#5a3a24", "#d6a73c", "#a8302a"
    spar(p, (226, 128), (256, 96), 4, DKWOOD)
    sq_sail(p, 238, 116, 136, 20, 24, SAIL, belly=3, seams=0, yard=DKWOOD)
    mast(p, 70, 30, 120, 5, DKWOOD)
    lateen(p, (106, 92), (34, 34), (38, 104), SAIL, belly=8, seams=2, yard=DKWOOD, yard_w=3.5)
    square_mast(p, 196, 140, [(70, 128, 62, 70), (40, 68, 40, 52)], tops=(68,))
    square_mast(p, 134, 146, [(56, 136, 92, 102), (26, 54, 56, 70), (10, 24, 30, 38)], tops=(54,))
    rig(p, [[(134, 8), (70, 30)], [(134, 8), (196, 36)], [(196, 36), (252, 100)], [(134, 54), (30, 104)], [(196, 66), (240, 120)]])
    # the long hull, the tall square stern, the low beakhead
    d = hull(p, [(14, 72, 0), (54, 76), (64, 100), (96, 116), (170, 128), (214, 124), (226, 126, 0), (224, 146), (206, 192), (186, 210), (60, 212), (26, 196),
                 (14, 140)], wood, t=.5,
             bands=[(sheer_band_d(0, 256, 142, 5, 52, 10), gold), (sheer_band_d(0, 256, 176, 5, 40, 2), gold), (sheer_band_d(0, 256, 128, 8, 56, 12), red)])
    gunports(p, 70, 206, 7, 162, 8, lid=red, sheer=lambda x: -40 * (1 - (x - 0) / 256) ** 2.2)
    gunports(p, 84, 196, 6, 188, 7, sheer=lambda x: -30 * (1 - (x - 0) / 256) ** 2.2)
    p.path(poly([(222, 128), (252, 138), (248, 146), (222, 146)]), shade(wood, .1), width=2)
    p.path(rrect_d(14, 66, 46, 8, 2), gold, width=1.6)
    stern_windows(p, 16, 80, 36, 14, 3)
    stern_windows(p, 18, 102, 32, 12, 3)
    p.circle(12, 60, 5, "#f0c050", width=1.5)
    for x, y in ((134, 6), (196, 34), (70, 28)): pennant(p, x, y, red, 30, 7)


@W("ship-of-the-line", "Ship of the line", "ships/ship-of-the-line", "warship", wl=204, scale=.9)
def ship_of_the_line(p):
    black, ochre = "#25262a", "#d9a845"
    spar(p, (226, 116), (256, 88), 4.5, DKWOOD)
    square_mast(p, 68, 116, [(46, 106, 60, 66), (24, 44, 42, 50), (10, 22, 26, 32)], seams=1, tops=(44,))
    square_mast(p, 190, 120, [(46, 108, 64, 72), (22, 44, 46, 54), (8, 20, 28, 34)], seams=1, tops=(44,))
    square_mast(p, 128, 120, [(38, 110, 76, 86), (16, 36, 52, 62), (4, 14, 32, 38)], seams=1, tops=(36,))
    fa_sail(p, (196, 24), (250, 92), (212, 100), SAIL, belly=6, seams=0)
    fa_sail(p, (196, 48), (238, 106), (206, 108), SAIL, belly=5, seams=0)
    rig(p, [[(128, 4), (68, 12)], [(128, 4), (190, 10)], [(190, 10), (254, 90)], [(128, 36), (20, 116)], [(190, 44), (236, 116)]])
    # three gun decks: the black hull with three ochre bands, each a row of ports
    d = hull(p, [(14, 96, 0), (60, 104), (128, 112), (214, 108), (230, 112, 0), (228, 140), (212, 190), (190, 212), (60, 214), (26, 200), (16, 150)], black, t=.5,
             bands=[(sheer_band_d(0, 256, 124, 12, 16, 8), ochre), (sheer_band_d(0, 256, 150, 12, 10, 4), ochre), (sheer_band_d(0, 256, 176, 12, 6, 2), ochre)])
    for y, n, a in ((130, 10, 16), (156, 10, 10), (182, 9, 6)):
        gunports(p, 40, 214 - (y - 130) * .3, n, y, 7, sheer=lambda x, a=a: -a * (1 - x / 256) ** 2.2)
    stern_windows(p, 16, 98, 22, 16, 2)
    p.path(poly([(226, 116), (250, 124), (244, 134), (226, 134)]), ochre, width=2)
    pennant(p, 128, 2, RED, 34, 6)


@W("frigate", "Frigate", "ships/frigate", "warship", wl=204, scale=.9)
def frigate(p):
    black, ochre = "#25262a", "#e0b552"
    spar(p, (228, 140), (256, 112), 4.5, DKWOOD)
    square_mast(p, 62, 150, [(70, 130, 58, 66), (44, 68, 42, 50), (26, 42, 28, 34)], seams=1, tops=(68,))
    square_mast(p, 190, 150, [(66, 130, 64, 72), (38, 64, 46, 54), (20, 36, 30, 36)], seams=1, tops=(64,))
    square_mast(p, 126, 154, [(58, 134, 74, 84), (30, 56, 52, 62), (10, 28, 34, 40)], seams=1, tops=(56,))
    fa_sail(p, (196, 40), (252, 116), (210, 126), SAIL, belly=6, seams=0)
    fa_sail(p, (196, 66), (240, 132), (208, 136), SAIL, belly=5, seams=0)
    rig(p, [[(126, 8), (62, 24)], [(126, 8), (190, 18)], [(190, 18), (254, 114)], [(126, 56), (20, 146)], [(190, 64), (236, 142)]])
    # one gun deck: a long low black hull with a single ochre band of ports
    hull(p, [(14, 142, 0), (128, 150), (222, 144), (236, 140, 0), (230, 160), (212, 196), (190, 214), (60, 216), (24, 200), (16, 170)], black, t=.5,
         bands=[(sheer_band_d(0, 256, 158, 12, 8, 6), ochre), (sheer_band_d(0, 256, 184, 3, 4, 2), ochre)])
    gunports(p, 34, 214, 13, 164, 7, sheer=lambda x: -8 * (1 - x / 256) ** 2.2)
    stern_windows(p, 16, 146, 18, 10, 2)
    pennant(p, 126, 6, RED, 34, 6)


@W("clipper", "Clipper", word="ship", wl=204, scale=.9)
def clipper(p):
    black, gold = "#1f2024", "#d6a73c"
    spar(p, (226, 158), (256, 136), 4, DKWOOD)
    square_mast(p, 62, 162, [(92, 146, 56, 62), (64, 90, 46, 54), (42, 62, 36, 44), (26, 40, 28, 34), (14, 24, 20, 26)], seams=1)
    square_mast(p, 184, 160, [(90, 144, 58, 64), (62, 88, 48, 56), (40, 60, 38, 46), (24, 38, 30, 36), (12, 22, 22, 28)], seams=1)
    square_mast(p, 122, 164, [(84, 150, 68, 76), (54, 82, 56, 64), (32, 52, 44, 52), (16, 30, 34, 40), (4, 14, 24, 30)], seams=1)
    for i, (h, t, c) in enumerate((((188, 26), (252, 138), (204, 146)), ((188, 50), (240, 146), (204, 150)), ((188, 74), (228, 152), (200, 154)))):
        fa_sail(p, h, t, c, SAIL, belly=5, seams=0)
    rig(p, [[(122, 2), (62, 12)], [(122, 2), (184, 10)], [(184, 10), (254, 138)], [(122, 84), (20, 160)]])
    # a long sharp hull, the bow sweeping forward over the water
    hull(p, [(14, 160, 0), (128, 168), (210, 160), (244, 146, 0), (236, 160), (214, 194), (196, 214), (54, 216), (24, 200), (18, 176)], black, t=.5,
         bands=[(sheer_band_d(0, 256, 172, 3, 4, 18), gold)], boot="#b8382f", boot_y=208)
    p.path(vsmooth([(238, 150, 0), (248, 144), (244, 156, 0)], t=.6), WHITE, width=1.4)
    pennant(p, 122, 0, RED, 30, 6)


@W("pirate-ship", "Pirate ship", word="pirate", wl=204, scale=.9)
def pirate_ship(p):
    black, sailc = "#202124", "#6b6560"
    spar(p, (222, 136), (256, 106), 4, DKWOOD)
    fa_sail(p, (180, 34), (250, 110), (200, 122), sailc, belly=6, seams=0)
    square_mast(p, 178, 140, [(70, 128, 70, 80), (40, 68, 50, 60), (20, 38, 32, 40)], col=sailc, seams=1, tops=(68,))
    mast(p, 100, 10, 146, 7, DKWOOD)
    sail(p, [(98, 50), (98, 136), (18, 138), (26, 66)], sailc, belly=(0, 3, 12, 0), seams=3, seam_edges=((0, 3), (1, 2)))
    spar(p, (100, 136), (14, 140), 4, DKWOOD); spar(p, (100, 52), (24, 66), 3.5, DKWOOD)
    square_mast(p, 100, 60, [(38, 64, 40, 50), (18, 36, 28, 34)], col=sailc, seams=1, top=10)
    # patches on the sails
    p.path(rrect_d(160, 90, 12, 10, 1) + rrect_d(186, 104, 10, 9, 1) + rrect_d(44, 100, 12, 11, 1), shade(sailc, -.25), width=1.2)
    rig(p, [[(100, 12), (178, 18)], [(178, 18), (254, 108)], [(100, 40), (18, 146)]])
    # the black flag with its white skull and bones
    mast(p, 100, 0, 12, 2.5, DKWOOD)
    flag(p, 99, 2, "#141414", 30, 20)
    p.stroke("M74,9 L92,19 M74,19 L92,9", WHITE, 2.4)
    p.circle(83, 11, 4.6, WHITE, line=False)
    p.circle(81.4, 10.6, 1.1, "#141414", line=False); p.circle(84.6, 10.6, 1.1, "#141414", line=False)
    hull(p, [(14, 130, 0), (60, 136), (140, 144), (214, 138), (230, 132, 0), (226, 154), (210, 194), (188, 214), (60, 216), (24, 200), (16, 160)], black, t=.5,
         bands=[(sheer_band_d(0, 256, 152, 10, 14, 8), "#8a2420")])
    gunports(p, 40, 206, 9, 157, 7, sheer=lambda x: -14 * (1 - x / 256) ** 2.2)
    stern_windows(p, 16, 136, 18, 10, 2, col="#e0a040")


@W("treasure-ship", "Chinese treasure ship", "ships/treasure-ship", "ship", wl=204, scale=.9)
def treasure_ship(p):
    hullc, red, gold, sailc = "#4a2c1c", "#a8322a", "#e2b23c", "#c0602e"
    masts = ((30, 86, 6, 22), (54, 62, 6, 26), (78, 40, 8, 30), (104, 20, 8, 34), (130, 10, 9, 38), (156, 22, 8, 34), (182, 40, 8, 30), (206, 60, 6, 26),
             (230, 82, 6, 22))
    for x, top, fore, aft in masts:
        mast(p, x, top - 4, 140, 4, DKWOOD)
    for x, top, fore, aft in masts:
        batten_sail(p, x, top, 126 - (top - 10) * .12, fore, aft, sailc, n=max(3, int((126 - top) / 16)), rise=6, belly=6)
    # the long high hull with a multi-storey stern castle
    hull(p, [(12, 112, 0), (60, 126), (130, 138), (210, 132), (244, 120, 0), (240, 140), (220, 186), (196, 212), (56, 214), (26, 198), (16, 150)], hullc, t=.5,
         bands=[(sheer_band_d(0, 256, 136, 8, 22, 14), red), (sheer_band_d(0, 256, 146, 3, 20, 12), gold), (sheer_band_d(0, 256, 168, 3, 14, 8), gold)],
         lines=[sheer_d(0, 256, 182, 8, 6), sheer_d(0, 256, 196, 4, 2)])
    p.path(rrect_d(10, 84, 44, 32, 2), red, width=2)
    p.path(poly([(6, 86), (58, 86), (52, 78), (12, 78)]), "#2f5a48", width=1.8)
    window_row(p, 14, 50, 92, 108, 4, gap=3, r=1, col=gold, glint=False, width=1)
    p.path(oval_d(226, 150, 7, 5), WHITE, width=1.4)
    p.circle(228, 150, 2.8, "#1d1a18", line=False)


# ======================================================================================================================
# steam and motor ships
# ======================================================================================================================
def crown(p, x, y, w, col=TAR):
    """the star-crown top of a tall river-steamer stack"""
    pts = []
    for i in range(7):
        pts.append((x - w / 2 - 3 + i * (w + 6) / 6, y - (6 if i % 2 == 0 else 0), 0))
    p.path(poly(pts + [(x + w / 2, y + 4), (x - w / 2, y + 4)]), col, width=1.6)


@W("paddle-steamer", "Paddle steamer", word="steamship", wl=200)
def paddle_steamer(p):
    red = "#b8352c"
    for x in (100, 150):
        funnel(p, x, 30, 122, 14, TAR, cap=None)
        crown(p, x, 30, 14)
    hull(p, [(14, 164, 0), (128, 170), (238, 156, 0), (226, 180), (206, 204), (40, 206), (18, 190)], WHITE, t=.5, boot=red, boot_y=196,
         bands=[(sheer_band_d(0, 256, 170, 4, 4, 14), "#2f4f7a")])
    # two decks of cabins, a pilot house on top
    rect(p, 26, 140, 190, 26, WHITE, r=2)
    window_row(p, 34, 208, 146, 158, 11, gap=5, r=2)
    rect(p, 46, 118, 150, 22, WHITE, r=2)
    p.stroke("".join("M%s,118 V140 " % x for x in range(56, 196, 12)), shade(WHITE, -.35), 1.4)
    p.path(rrect_d(40, 114, 162, 5, 2), red, width=1.6)
    rect(p, 116, 98, 30, 18, WHITE, r=2)
    window_row(p, 120, 142, 102, 110, 2, gap=4, r=1)
    p.path(rrect_d(112, 94, 38, 5, 2), red, width=1.6)
    # the side wheel: its lower paddles in the water, the paddle box over it
    cx, cy, R = 128, 172, 34
    p.circle(cx, cy, R, "none", line="#4a2e1e", width=4)
    for k in range(12):
        a = math.radians(k * 30)
        p.path(rrect_d(cx + (R - 4) * math.cos(a) - 4, cy + (R - 4) * math.sin(a) - 4, 8, 8), "#7a4a28", width=1.2)
    box = vsmooth([(cx - R - 6, cy, 0)] + [(cx + (R + 6) * math.cos(math.radians(a)), cy - (R + 6) * math.sin(math.radians(a))) for a in range(165, 0, -15)] +
                  [(cx + R + 6, cy, 0)], t=.8)
    p.path(box, WHITE, width=2.4)
    with p.clip(box):
        p.stroke("".join("M%s,%s L%s,%s " % (f(cx), f(cy), f(cx + 60 * math.cos(math.radians(a))), f(cy - 60 * math.sin(math.radians(a))))
                         for a in range(15, 180, 15)), red, 4)
    p.path(oval_d(cx, cy - 2, 9, 9), "#d6a73c", width=1.6)
    pennant(p, 100, 22, red, 18, 6)


@W("steamship", "Steamship", word="steamship", wl=202)
def steamship(p):
    black, buff = "#25262a", "#d9a845"
    for x in (52, 198):
        mast(p, x, 34, 150, 4.5, DKWOOD)
    spar(p, (198, 140), (184, 84), 3, DKWOOD); spar(p, (52, 140), (66, 84), 3, DKWOOD)
    rig(p, [[(52, 36), (12, 152)], [(198, 36), (236, 146)], [(52, 36), (198, 36)]])
    funnel(p, 124, 54, 124, 22, buff, rake=6)
    rect(p, 92, 120, 80, 30, WHITE, r=2)
    dots(p, 103, 163, 135, 3.5, 6)
    rect(p, 130, 104, 42, 16, WHITE, r=2)
    window_row(p, 134, 168, 108, 116, 3, gap=3, r=1)
    hull(p, [(12, 146, 0), (128, 154), (238, 142, 0), (230, 208, 0), (52, 210), (30, 198), (20, 180), (10, 164, 0)], black, t=.4, boot=BOOT, boot_y=200,
         bands=[(sheer_band_d(0, 256, 152, 3, 4, 10), WHITE)])
    dots(p, 42, 212, 168, 2.5, 14, col="#d8dde2")


@W("ocean-liner", "Ocean liner", word="ship", wl=204)
def ocean_liner(p):
    black, buff = "#25262a", "#d9a845"
    for x in (22, 230):
        mast(p, x, 34, 138, 3.5, DKWOOD)
    rig(p, [[(22, 36), (230, 36)]])
    for x in (68, 106, 144, 182):
        funnel(p, x, 42, 108, 18, buff, rake=8, cap_h=10)
    rect(p, 30, 104, 180, 20, WHITE, r=2)
    dots(p, 42, 196, 114, 2.6, 18)
    rect(p, 40, 92, 160, 12, WHITE, r=2)
    rect(p, 180, 82, 26, 12, WHITE, r=2)
    window_row(p, 184, 202, 85, 91, 3, gap=2, r=1, glint=False)
    hull(p, [(8, 134, 0), (128, 140), (246, 130, 0), (238, 210, 0), (40, 212), (18, 198), (8, 162, 0)], black, t=.4, boot=BOOT, boot_y=200,
         bands=[(124, 14, WHITE), (sheer_band_d(0, 256, 146, 2, 2, 8), "#d6a73c")])
    dots(p, 26, 224, 160, 2.4, 24, col="#d8dde2")
    dots(p, 32, 218, 176, 2.4, 22, col="#d8dde2")
    for x in (40, 70, 160, 190):
        p.path(rrect_d(x, 98, 16, 6, 3), WHITE, width=1.2)


@W("cruise-ship", "Cruise ship", word="cruise", wl=206)
def cruise_ship(p):
    blue = "#1f4f8a"
    funnel(p, 66, 40, 78, 30, blue, cap=None, rake=10, bands=((8, 6, WHITE),))
    # tall decks stepped back at the stern, a rounded front
    decks = [(18, 214, 148, 164), (20, 222, 132, 148), (24, 226, 116, 132), (30, 226, 100, 116), (38, 222, 84, 100), (50, 214, 70, 84)]
    for x0, x1, y0, y1 in decks:
        p.path(vsmooth([(x0, y1, 0), (x0, y0, 0), (x1 - 8, y0), (x1, y0 + 6), (x1 + 2, y1, 0)], t=.4), WHITE, width=2)
        p.path(rrect_d(x0 + 6, y0 + 4, x1 - x0 - 16, y1 - y0 - 8, 2), "#3a6f9e", width=1.2)
        p.stroke("".join("M%s,%s V%s " % (x, f(y0 + 4), f(y1 - 4)) for x in range(int(x0) + 14, int(x1) - 10, 9)), WHITE, 1.4, .8)
    glass(p, [(196, 72, 0), (214, 72, 0), (224, 84, 0), (196, 84, 0)], t=0, width=1.6)
    # lifeboats along the side
    p.path("".join(rrect_d(56 + i * 22, 152, 18, 9, 4.5) for i in range(7)), "#f08a24", width=1.4)
    hull(p, [(10, 164, 0), (128, 166), (246, 160, 0), (236, 186), (222, 214, 0), (40, 216), (16, 200), (10, 180, 0)], WHITE, t=.5,
         boot=blue, boot_y=198, bands=[(sheer_band_d(0, 256, 186, 4, 0, 6), blue)])
    dots(p, 28, 218, 176, 2, 26, col="#3a6f9e")


@W("ferry", "Ferry", word="ferry", wl=206)
def ferry(p):
    teal = "#1f8a8a"
    funnel(p, 84, 62, 104, 24, WHITE, cap=None, rake=6, bands=((8, 10, teal),))
    rect(p, 30, 120, 186, 26, WHITE, r=2)
    window_row(p, 38, 196, 126, 138, 9, gap=4, r=2)
    rect(p, 54, 102, 150, 18, WHITE, r=2)
    window_row(p, 62, 180, 106, 114, 7, gap=4, r=1, glint=False)
    p.path(vsmooth([(168, 102, 0), (168, 88, 0), (214, 88, 0), (222, 102, 0)], t=0), WHITE, width=2)
    glass(p, [(172, 91, 0), (212, 91, 0), (217, 99, 0), (172, 99, 0)], t=0, width=1.4)
    p.path(vsmooth([(204, 120, 0), (204, 106), (222, 108), (226, 146, 0), (214, 146, 0)], t=.4), WHITE, width=2)
    d = hull(p, [(10, 146, 0), (230, 144, 0), (248, 150, 0), (238, 182), (226, 214, 0), (36, 216), (14, 200), (8, 170, 0)], WHITE, t=.4,
             bands=[(184, 10, teal)], boot="#24344f", boot_y=200)
    # the open car deck with cars on it, the bow visor's seam
    p.path(rrect_d(34, 154, 168, 24, 3), "#3a3f46", width=1.8)
    for x, c in ((44, "#d6382c"), (84, "#f0c050"), (124, "#3d7fe0"), (164, "#8a939c")):
        p.path(vsmooth([(x, 176, 0), (x, 168), (x + 8, 166), (x + 12, 160), (x + 26, 160), (x + 30, 167), (x + 32, 176, 0)], t=.4), c, width=1.4)
        p.circle(x + 7, 176, 3, TYRE, width=1); p.circle(x + 25, 176, 3, TYRE, width=1)
    p.stroke("M220,146 L230,194", outline(WHITE), 1.6, .7)


@W("container-ship", "Container ship", "modern/sea/container-ship", "cargo ship", wl=206)
def container_ship(p):
    navy = "#22334f"
    cols = ("#c0392b", "#2f6db0", "#e08a24", "#3f8a5a", "#8a939c", "#d6b23c", "#7a3f8a", "#2a8a8a")
    # the bridge house aft with its funnel
    funnel(p, 30, 66, 100, 18, WHITE, cap=TAR, cap_h=6, rake=4, bands=((10, 6, RED),))
    rect(p, 38, 76, 34, 80, WHITE, r=2)
    p.path(rrect_d(34, 72, 42, 8, 2), WHITE, width=1.8)
    window_row(p, 42, 68, 84, 92, 3, gap=2, r=1, glint=False, width=1.2)
    p.stroke("M42,104 H68 M42,118 H68 M42,132 H68", shade(WHITE, -.3), 2)
    # the stacks of boxes
    boxes = {}
    for i, x in enumerate(range(80, 226, 18)):
        h = 4 if 1 <= i <= 6 else 3
        for j in range(h):
            boxes.setdefault(cols[(i * 3 + j * 5) % len(cols)], []).append((x, 152 - (j + 1) * 12))
    for c, xy in boxes.items():
        p.path("".join(rrect_d(x, y, 17, 12) for x, y in xy), c, width=1.2)
        p.stroke("".join("M%s,%s v8 M%s,%s v8 M%s,%s v8 " % (f(x + 4), y + 2, f(x + 8.5), y + 2, f(x + 13), y + 2) for x, y in xy), shade(c, -.3), 1, .8)
    hull(p, [(10, 152, 0), (128, 156), (238, 146, 0), (236, 170), (230, 196, 0), (244, 202), (240, 212), (222, 214, 0), (40, 216), (16, 200), (10, 176, 0)],
         navy, t=.4, boot=BOOT, boot_y=198, bands=[(sheer_band_d(0, 256, 156, 3, 0, 8), WHITE)])


@W("tanker", "Oil tanker", word="tanker", wl=204)
def tanker(p):
    hullc = "#2c3138"
    funnel(p, 30, 102, 134, 18, hullc, cap=TAR, cap_h=6, rake=4, bands=((10, 6, RED),))
    rect(p, 38, 108, 32, 56, WHITE, r=2)
    p.path(rrect_d(34, 104, 40, 8, 2), WHITE, width=1.8)
    window_row(p, 42, 66, 116, 124, 3, gap=2, r=1, glint=False, width=1.2)
    mast(p, 54, 86, 104, 2.5, "#c9ced4")
    # the long low deck: pipe runs, a catwalk, manifold and a small crane amidships
    p.path(rrect_d(76, 158, 162, 6, 1), "#8a939c", width=1.4)
    p.stroke("M76,154 H238", "#c9ced4", 3)
    p.stroke("".join("M%s,154 V164 " % x for x in range(84, 238, 16)), "#5a5e64", 1.4)
    for x in (110, 170, 210):
        p.path(oval_d(x, 160, 7, 4), "#c9ced4", width=1.2)
    mast(p, 140, 128, 164, 3, "#e0b552")
    spar(p, (140, 132), (170, 146), 3, "#e0b552")
    hull(p, [(10, 162, 0), (128, 166), (240, 158, 0), (236, 176), (230, 212, 0), (40, 214), (16, 200), (10, 182, 0)], hullc, t=.4, boot=BOOT, boot_y=196,
         bands=[(sheer_band_d(0, 256, 166, 3, 0, 8), WHITE)])


@W("tugboat", "Tugboat", wl=188)
def tugboat(p):
    red, black = "#c8302c", "#25262a"
    funnel(p, 96, 72, 124, 20, black, cap=None, bands=((10, 6, red),))
    rect(p, 88, 120, 104, 34, WHITE, r=2)
    portholes(p, 98, 180, 136, 8, 4)
    rect(p, 128, 76, 54, 44, WHITE, r=3)
    p.path(poly([(124, 76), (186, 76), (190, 70), (128, 70)]), "#c9ced4", width=1.8)
    window_row(p, 134, 178, 84, 100, 3, gap=3, r=2)
    mast(p, 156, 36, 70, 3, "#c9ced4")
    p.circle(156, 40, 3, "#f0a531", width=1.2); spar(p, (148, 52), (164, 52), 2.5, "#c9ced4")
    # the stern towing winch and hook, the tow line astern
    p.path(rrect_d(40, 134, 26, 18, 3), "#e0b552", width=1.8)
    rig(p, [[(52, 138), (0, 200)]], col="#d8c08a", w=3, opacity=1)
    hull(p, [(26, 150, 0), (150, 156), (228, 132, 0), (224, 160), (206, 196), (56, 200), (34, 186), (24, 166)], red, t=.5, boot=black, boot_y=182)
    # the rubber fenders: a thick bow fender, tyres along the side
    p.tube(sheer_d(26, 226, 156, 4, 22), black, 8, width=1.6)
    p.path(vsmooth([(220, 134, 0), (236, 136), (236, 168), (224, 172, 0)], t=.6), black, width=1.8)
    for x in (70, 110, 150, 190):
        p.circle(x, 170, 8, black, width=1.6); p.circle(x, 170, 3.5, "#4a4b50", line=False)


# ======================================================================================================================
# warships and submarines
# ======================================================================================================================
def turret(p, x, y, w, dir_=1, col="#9aa3ab", n=3, L=40, h=15):
    """a gun turret with n barrels pointing forward (dir_=1, right) or aft"""
    bd = "".join(rrect_d(x + (w * .3 if dir_ > 0 else -w * .3 - L), y + 3 + i * 3.6, L, 3, 1.5) for i in range(n))
    p.path(bd, shade(col, -.2), width=1)
    p.path(vsmooth([(x - w / 2, y + h, 0), (x - w / 2 + (6 if dir_ < 0 else 2), y, 0), (x + w / 2 - (6 if dir_ > 0 else 2), y, 0), (x + w / 2, y + h, 0)], t=0), col, width=2)


@W("battleship", "Battleship", word="warship", wl=204, scale=.94)
def battleship(p):
    grey, dark = "#7d8792", "#5a6470"
    # the tower, funnel and secondary superstructure
    p.path(poly([(118, 128), (124, 70), (148, 70), (152, 128)]), grey, width=2)
    p.path(rrect_d(120, 60, 32, 12, 2), shade(grey, .1), width=1.8)
    window_row(p, 124, 148, 63, 69, 3, gap=2, r=1, glint=False, width=1)
    mast(p, 136, 30, 62, 3, dark)
    spar(p, (126, 40), (146, 40), 2.5, dark)
    funnel(p, 108, 86, 128, 20, grey, cap=dark, cap_h=6, rake=4)
    rect(p, 96, 124, 64, 34, grey, r=2)
    dots(p, 104, 152, 140, 2.4, 6, col="#3a3f46")
    # four big turrets: two forward, two aft, the inner ones raised on barbettes
    rect(p, 166, 138, 28, 20, shade(grey, -.08), r=1); rect(p, 58, 138, 28, 20, shade(grey, -.08), r=1)
    turret(p, 180, 124, 34, 1); turret(p, 72, 124, 34, -1)
    turret(p, 206, 142, 34, 1, L=24); turret(p, 46, 142, 34, -1, L=24)
    hull(p, [(10, 156, 0), (128, 160), (246, 148, 0), (238, 168), (226, 212, 0), (40, 212), (16, 196), (10, 176, 0)], grey, t=.4, boot="#6a2a2a", boot_y=200,
         bands=[(sheer_band_d(0, 256, 160, 3, 0, 10), dark)])


@W("aircraft-carrier", "Aircraft carrier", word="warship", wl=206, scale=.92)
def aircraft_carrier(p):
    grey, dark = "#7d8792", "#5a6470"
    # the island with its masts and radar
    rect(p, 150, 86, 34, 54, grey, r=2)
    p.path(rrect_d(146, 82, 42, 8, 2), shade(grey, .1), width=1.8)
    window_row(p, 152, 182, 92, 98, 4, gap=2, r=1, glint=False, width=1)
    mast(p, 166, 44, 84, 4, dark)
    spar(p, (152, 58), (180, 54), 3, dark)
    p.path(rrect_d(156, 66, 22, 8, 2), "#c9ced4", width=1.4)
    hull(p, [(18, 152, 0), (128, 156), (236, 146, 0), (232, 168), (222, 214, 0), (40, 214), (18, 196)], grey, t=.4, boot="#6a2a2a", boot_y=200)
    p.path("".join(rrect_d(x, 156, 26, 14, 1) for x in (40, 80, 120)), "#3a3f46", width=1.4)
    # the long flat flight deck, overhanging both ends, with jets parked on it
    p.path(poly([(2, 140), (254, 136), (250, 150), (12, 152)]), dark, width=2.2)
    p.stroke("M10,144 H246", "#e8e8e8", 1.4, .7)
    for x in (30, 70, 214):
        p.path(vsmooth([(x, 136, 0), (x + 4, 124, 0), (x + 8, 124, 0), (x + 10, 131), (x + 30, 131), (x + 36, 134), (x + 30, 137), (x + 2, 137, 0)], t=.3),
               "#a8b0b8", width=1.4)
        p.path(poly([(x + 14, 134), (x + 22, 134), (x + 16, 139), (x + 10, 139)]), "#8a939c", width=1)


@W("submarine", "Submarine", word="submarine", wl=180, waves=((10, 40, 30), (70, 50, 40), (200, 46, 34)))
def submarine(p):
    hullc = "#2c3036"
    # the cross-shaped stern planes and the propeller
    p.path(poly([(28, 186), (16, 154), (26, 154), (44, 186)]), hullc, width=2)
    p.path(poly([(28, 194), (16, 226), (26, 226), (44, 194)]), hullc, width=2)
    p.path(rrect_d(6, 182, 10, 16, 3), "#a88a4a", width=1.6)
    d = hull(p, [(20, 190, 0), (60, 172), (200, 166), (234, 172), (248, 190), (236, 206), (200, 214), (60, 210)], hullc, t=.8)
    p.path(poly([(12, 186), (48, 186), (48, 194), (12, 194)]), shade(hullc, .1), width=1.8)
    with p.clip(d): p.path(rrect_d(0, 168, 256, 6), "#ffffff", line=False, opacity=.15)
    # the sail with its planes, periscope masts above it
    p.path(vsmooth([(144, 170, 0), (148, 128), (156, 120), (180, 120), (186, 130), (190, 170, 0)], t=.4), hullc, width=2.2)
    p.path(poly([(136, 140), (148, 138), (148, 144), (136, 144)]), hullc, width=1.6)
    p.path(poly([(188, 138), (204, 140), (204, 144), (188, 144)]), hullc, width=1.6)
    mast(p, 164, 100, 122, 3.5, "#4a4f58"); mast(p, 172, 108, 122, 3, "#4a4f58")


@W("early-submarine", "Early submarine", word="submarine", wl=190)
def early_submarine(p):
    iron, brass = "#7a5a3a", "#c8963c"
    # the screw and rudder at the tapered stern
    p.path(poly([(30, 168), (16, 144), (26, 142), (40, 168)]), iron, width=1.8)
    p.path(oval_d(16, 166, 3, 10) + oval_d(16, 182, 3, 10), brass, width=1.4)
    p.path(rrect_d(16, 170, 16, 8, 3), iron, width=1.4)
    # a riveted cigar hull riding high, a pointed bow, a flat deck casing on top
    d = hull(p, [(26, 174, 0), (60, 152), (128, 142), (200, 146), (248, 164, 0), (206, 190), (128, 204), (60, 198)], iron, t=.8)
    with p.clip(d):
        p.path(circles_d([(x, 158) for x in range(50, 230, 10)] + [(x, 182) for x in range(56, 220, 10)], 1.7), shade(iron, .4), line=False)
        p.stroke("M80,130 V210 M128,130 V210 M176,130 V210", shade(iron, -.3), 1.6, .8)
        p.path(rrect_d(0, 148, 256, 5), "#ffffff", line=False, opacity=.18)
    p.path(rrect_d(70, 138, 120, 6, 2), shade(iron, -.15), width=1.6)
    # the little conning tower with its ports, the bow planes, a ventilator
    p.path(vsmooth([(112, 140, 0), (114, 118), (126, 110), (140, 112), (150, 120), (152, 140, 0)], t=.6), brass, width=2)
    p.path(circles_d([(124, 124), (138, 124)], 3.5), "#b8d3e0", line=outline(brass), width=1.2)
    p.path(poly([(206, 172), (232, 178), (228, 182), (206, 178)]), brass, width=1.4)
    p.path(rrect_d(176, 128, 7, 11, 2), brass, width=1.4)


# ======================================================================================================================
# canal and river
# ======================================================================================================================
@W("narrowboat", "Narrowboat", word="barge", wl=196)
def narrowboat(p):
    green, red, yel, black = "#2c5e3f", "#b8352c", "#e8c24a", "#25262a"
    # the cabin with its coach lines, portholes, a painted roses panel
    cab = rect(p, 34, 140, 180, 34, green, r=2)
    with p.clip(cab):
        p.path(rrect_d(30, 140, 190, 5), red, line=False)
    p.path("".join(rrect_d(x, 148, 30, 20, 2) for x in (54, 126)), red, line=yel, width=1.6)
    p.path(circles_d([(100, 158), (176, 158), (198, 158)], 6), GLASS, line=BRASS, width=2)
    p.path(rrect_d(38, 146, 12, 26, 2), red, line=yel, width=1.4)
    for x, c in ((64, red), (74, yel), (69, "#f2f1ec")):
        p.circle(x, 158, 4, c, width=1)
    p.path(rrect_d(30, 136, 188, 6, 3), "#6a6e74", width=1.8)
    # things on the roof: a chimney with brass bands, a painted water can, flower pots
    funnel(p, 206, 112, 136, 7, black, cap=BRASS, cap_h=3, bands=((10, 2.5, BRASS),))
    p.path(rrect_d(146, 120, 14, 16, 3), red, line=outline(red), width=1.6)
    p.circle(153, 128, 3.5, yel, width=1)
    for x in (88, 104):
        p.path(poly([(x - 6, 126), (x + 6, 126), (x + 4, 136), (x - 4, 136)]), "#c06a3a", width=1.4)
        p.circle(x - 3, 122, 4, "#d6382c", width=1); p.circle(x + 3, 121, 4, "#f0c050", width=1)
    # the long black hull with a red strake, the tiller at the stern, the bow fender
    hull(p, [(8, 172, 0), (220, 172, 0), (248, 166, 0), (240, 186), (226, 206, 0), (22, 206, 0), (10, 192)], black, t=.5,
         bands=[(vsmooth([(8, 176, 0), (220, 176, 0), (246, 171, 0), (244, 176, 0), (220, 181, 0), (8, 181, 0)], t=0), red)])
    p.tube("M20,172 L20,138 C20,130 30,128 40,132", BRASS, 4, width=1.4)
    p.path(oval_d(246, 176, 6, 8), "#c9a86a", width=1.6)


@W("barge", "Barge", "ships/barge", "barge", wl=202)
def barge(p):
    black = "#25303a"
    # the wheelhouse aft, its radar mast
    rect(p, 16, 112, 42, 48, WHITE, r=3)
    p.path(poly([(12, 112), (62, 112), (58, 104), (16, 104)]), "#c9ced4", width=1.8)
    glass(p, [(20, 116, 0), (54, 116, 0), (54, 130, 0), (20, 130, 0)], t=0, width=1.6)
    mast(p, 36, 80, 104, 3, "#c9ced4"); spar(p, (26, 86), (46, 86), 3, "#c9ced4")
    # the open hold heaped with sand
    for x0, x1 in ((70, 130), (124, 184), (178, 232)):
        p.path(vsmooth([(x0, 156, 0), (x0 + 14, 140), ((x0 + x1) / 2, 128), (x1 - 14, 140), (x1, 156, 0)], t=.7), "#d8b26a", width=2)
    p.path(rrect_d(64, 150, 172, 12, 2), "#8a939c", width=1.8)
    hull(p, [(8, 160, 0), (238, 160, 0), (248, 166, 0), (240, 186), (232, 214, 0), (16, 214, 0), (8, 190)], black, t=.4, boot=BOOT, boot_y=200,
         bands=[(166, 4, "#e0b552")])
    for x in (80, 150, 220):
        p.circle(x, 176, 7, "#1a1a1e", width=1.6)


# ======================================================================================================================
# ship's gear and water-sports things
# ======================================================================================================================
@A("vehicles/water", "anchor", "Anchor", "items/components/anchor", "anchor")
def anchor(p):
    iron = "#4f565e"
    p.shadow(128, 150, y=G - 4, h=7)
    # a coil of rope through the ring
    p.tube("M140,30 C170,20 190,40 176,58 C164,74 186,86 204,80", "#c9a86a", 5, width=1.4)
    p.circle(128, 32, 13, "none", line=outline(iron), width=9)
    p.circle(128, 32, 13, "none", line=iron, width=5)
    # the shank, the arms sweeping up to their flukes
    d = p.path(poly([(121, 44), (135, 44), (138, 196), (118, 196)]), iron, width=2.6)
    p.sheen(d, 124, 128, opacity=.35)
    arms = vsmooth([(40, 148, 0), (60, 176), (90, 196), (128, 204), (166, 196), (196, 176), (216, 148, 0), (206, 152), (186, 176), (160, 188), (128, 192),
                    (96, 188), (70, 176), (50, 152, 0)], t=.7)
    p.path(arms, iron, width=2.6)
    for s in (-1, 1):
        x = 128 + s * 86
        p.path(poly([(x - s * 2, 134), (x + s * 14, 156), (x + s * 8, 170), (x - s * 20, 160)]), iron, width=2.2)
    p.circle(128, 200, 10, iron, width=2.4)
    # the stock: a crossbar near the ring with ball ends
    p.path(rrect_d(56, 60, 144, 11, 5), shade(iron, .1), width=2.4)
    p.stroke("M64,63 H192", "#ffffff", 1.8, .35)
    p.circle(52, 65.5, 8, iron, width=2.2); p.circle(204, 65.5, 8, iron, width=2.2)


@A("vehicles/water", "ships-wheel", "Ship's wheel")
def ships_wheel(p):
    wood, dark = "#a8743e", "#7a5230"
    cx, cy = 128, 122
    p.shadow(128, 120, y=G, h=7)
    # eight spokes running through the rim to turned handles
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        x0, y0, x1, y1 = cx + 16 * math.cos(a), cy + 16 * math.sin(a), cx + 92 * math.cos(a), cy + 92 * math.sin(a)
        p.tube("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)), wood, 7, width=1.8)
        hx, hy = cx + 100 * math.cos(a), cy + 100 * math.sin(a)
        p.path(oval_d(hx, hy, 9, 5.5, k * 45 + 22.5), wood, width=1.8)
    p.circle(cx, cy, 70, "none", line=outline(wood), width=19)
    p.circle(cx, cy, 70, "none", line=wood, width=13)
    p.circle(cx, cy, 70, "none", line=BRASS, width=3)
    p.circle(cx, cy, 20, dark, width=2.2)
    p.circle(cx, cy, 10, BRASS, width=1.8)
    p.circle(cx - 3, cy - 3, 3, "#fff4c8", line=False)


@W("buoy", "Buoy", word="buoy", wl=196)
def buoy(p):
    red = "#cf3b30"
    # the mooring chain down into the water
    p.stroke("M128,206 C126,222 132,236 128,252", "#4a4d52", 3.5)
    # the lattice tower, the light and the topmark
    for x0, x1 in ((96, 112), (160, 144)):
        p.tube("M%s,170 L%s,78" % (x0, x1), red, 6, width=1.4)
    p.stroke("M104,150 L152,130 M152,150 L104,130 M108,120 L148,100 M148,120 L108,100", red, 3)
    p.path(rrect_d(104, 72, 48, 8, 2), red, width=2)
    p.path(rrect_d(118, 52, 20, 20, 4), "#f6e08a", width=2)
    p.path(rrect_d(120, 58, 16, 4, 1), "#ffffff", line=False, opacity=.7)
    p.path(poly([(116, 52), (140, 52), (128, 26)]), red, width=2)
    # the float
    d = p.path(vsmooth([(76, 172, 0), (180, 172, 0), (188, 186), (176, 206, 0), (80, 206, 0), (68, 186)], t=.6), red, width=2.6)
    with p.clip(d):
        p.path(rrect_d(60, 184, 140, 6), WHITE, line=False)
        p.path(rrect_d(84, 172, 14, 40), "#ffffff", line=False, opacity=.25)
    p.path(d, "none", line=outline(red), width=2.6)


def _diag(p, a, b, w, col, width=2.4):
    p.tube("M%s,%s L%s,%s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])), col, w, width=width)


@S("rowing-oar", "Rowing oar", "tools/oar", "oar")
def rowing_oar(p):
    wood, blade = "#d2aa6c", "#2f6db0"
    ang = math.degrees(math.atan2(170, 186))
    _diag(p, (30, 36), (176, 196), 10, wood)
    # the leather sleeve and button, the spoon blade with its painted tip
    _diag(p, (72, 82), (92, 104), 14, "#7a4a28")
    p.path(oval_d(70, 80, 4, 12, ang), "#5a3a1e", width=1.6)
    bd = vsmooth([(166, 186, 0), (196, 196), (226, 222), (238, 240), (226, 244), (200, 232), (178, 210), (160, 192, 0)], t=.7)
    p.path(bd, wood, width=2.4)
    with p.clip(bd): p.path(poly([(200, 200), (260, 220), (240, 260), (180, 240)]), blade, line=False)
    p.path(bd, "none", line=outline(wood), width=2.4)
    p.stroke("M40,40 L160,172", "#ffffff", 2, .4)
    p.path(oval_d(28, 34, 7, 6, ang), shade(wood, -.15), width=2)


@S("paddle", "Canoe paddle", word="paddle")
def paddle(p):
    wood = "#c8935a"
    _diag(p, (58, 44), (150, 160), 9, wood)
    # a T grip at the top, a broad single blade
    p.path(vsmooth([(34, 50, 0), (62, 24, 0), (70, 32, 0), (42, 58, 0)], t=0), wood, width=2.2)
    bd = vsmooth([(140, 150, 0), (170, 160), (206, 192), (226, 222), (222, 234), (208, 236), (178, 214), (150, 182), (138, 162, 0)], t=.7)
    p.path(bd, wood, width=2.4)
    with p.clip(bd): p.stroke("M146,160 L218,230", shade(wood, -.2), 3, .6)
    p.stroke("M66,50 L144,148", "#ffffff", 2, .35)


@S("surfboard", "Surfboard")
def surfboard(p):
    deck, stripe, rail = "#f6d45a", "#e0533a", "#2a9bb0"
    with p.group("rotate(-30 128 128)"):
        # the fin peeking from under the tail
        p.path(vsmooth([(120, 214, 0), (130, 214, 0), (126, 240), (112, 240, 0)], t=.5), "#3a3c42", width=2)
        d = p.path(vsmooth([(128, 4), (152, 40), (160, 110), (156, 190), (128, 230), (100, 190), (96, 110), (104, 40)], t=.9), deck, width=3)
        with p.clip(d):
            p.path(rrect_d(80, 0, 22, 260), rail, line=False)
            p.path(rrect_d(80, 58, 100, 12), stripe, line=False)
            p.path(rrect_d(80, 74, 100, 5), WHITE, line=False)
            p.path(rrect_d(80, 170, 100, 30), "#ffffff", line=False, opacity=.35)
        p.stroke("M128,8 V226", shade(deck, -.35), 1.6, .8)
        p.path(d, "none", line=outline(deck), width=3)


@S("life-ring", "Lifebuoy", word="buoy")
def life_ring(p):
    red = "#d6382c"
    cx, cy, R, w = 128, 128, 74, 36
    ring = "M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0 Z M%s,%s a%s,%s 0 1 1 %s,0 a%s,%s 0 1 1 %s,0 Z" % (
        f(cx - R - w / 2), f(cy), f(R + w / 2), f(R + w / 2), f(2 * R + w), f(R + w / 2), f(R + w / 2), f(-2 * R - w),
        f(cx - R + w / 2), f(cy), f(R - w / 2), f(R - w / 2), f(2 * R - w), f(R - w / 2), f(R - w / 2), f(-2 * R + w))
    p.out.append('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (ring, red))
    with p.clip(ring):
        for k in range(4):
            a = math.radians(45 + k * 90)
            p.path(poly([(cx, cy), (cx + 200 * math.cos(a - .26), cy + 200 * math.sin(a - .26)), (cx + 200 * math.cos(a + .26), cy + 200 * math.sin(a + .26))]),
                   WHITE, line=False)
        p.stroke(arc_d(cx, cy, R - 4, R - 4, 200, 290), "#ffffff", 7, .45)
    p.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="3" fill-rule="evenodd"/>' % (ring, outline(red)))
    # the grab line round the outside, held by four bands
    p.tube(arc_d(cx, cy, R + w / 2 + 6, R + w / 2 + 6, 0, 360, n=36), "#e8dcb8", 3, width=1.2)
    for k in range(4):
        a = math.radians(k * 90)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        p.tube("M%s,%s L%s,%s" % (f(cx + (R - w / 2 - 2) * math.cos(a)), f(cy + (R - w / 2 - 2) * math.sin(a)), f(cx + (R + w / 2 + 6) * math.cos(a)),
                                  f(cy + (R + w / 2 + 6) * math.sin(a))), "#e8dcb8", 6, width=1.4)


@S("snorkel-mask", "Snorkel and mask")
def snorkel_mask(p):
    skirt, frame, tube = "#2a8ab0", "#2f3236", "#f08a24"
    # the snorkel standing beside the mask: a J tube with its mouthpiece
    p.tube("M196,40 L200,170 C202,196 186,206 168,200", tube, 12, width=2)
    p.path(rrect_d(190, 28, 16, 14, 4), "#2f3236", width=2)
    p.path(rrect_d(156, 192, 18, 16, 5), "#3a3c42", width=1.8)
    p.path(rrect_d(190, 92, 18, 8, 2), skirt, width=1.6)
    # the strap behind, the soft skirt, the frame and the two lenses
    p.tube("M30,124 C20,90 40,70 60,84", "#2a6f90", 10, width=1.8)
    p.tube("M168,104 C180,92 196,92 206,98", "#2a6f90", 10, width=1.8)
    p.path(vsmooth([(40, 96), (100, 84), (170, 96), (176, 140), (150, 168), (124, 160), (100, 172), (50, 160), (36, 132)], t=.9), skirt, width=2.6)
    p.path(vsmooth([(50, 102), (100, 92), (162, 102), (166, 136), (146, 158), (124, 150), (102, 162), (58, 152), (46, 130)], t=.9), frame, width=2)
    for d in (vsmooth([(58, 108), (98, 100), (104, 118), (100, 150), (64, 146), (54, 126)], t=.8),
              vsmooth([(110, 100), (154, 108), (158, 130), (146, 150), (114, 150), (108, 120)], t=.8)):
        p.path(d, "#b8dbea", width=1.8)
        with p.clip(d): p.path(poly([(60, 160), (80, 90), (92, 90), (72, 160)]) + poly([(116, 160), (136, 90), (146, 90), (126, 160)]), "#ffffff", line=False, opacity=.5)
