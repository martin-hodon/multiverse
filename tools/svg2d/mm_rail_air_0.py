"""mm_rail_air_0.py -- 2D pictures of rail vehicles (vehicles/rail/...) and aircraft and spacecraft (vehicles/air-space/...).
Trains stand on a track seen side-on (vehiclelib.track_bed / rail), facing right; the eras read apart: the 1829
Rocket, the wild-west 4-4-0, the classic tender engine, the 1930s streamliner, hood diesel, box-cab electric, the
high-speed power car, the duckbill bullet train, the maglev on its guideway. Fixed-wing aircraft fly facing right,
seen a little from below-side so the near wing shows as a swept shape under the fuselage; rockets stand upright."""
import math
from core import GROUND, asset, shade, outline, smooth, poly, f, oval_d, arc_d, regular_d
from vehiclelib import (TYRE, LAMP, TAIL, WOOD, BRASS, vsmooth, rrect_d, circles_d, rect, ellipse, ellipses_d, body, tube, wheel, glass,
                        window_row, door, handle, RAIL_Y, track_bed, rail, rail_wheel, pin, rods, axle_guard, bogie, buffer, coupler,
                        pantograph, prop_disc, rotor_blur, gear_leg, portholes, compact)

G = GROUND
RY = RAIL_Y
BLACK = "#2a2b2e"
COPPER = "#c0703a"


def lamp(p, x, y, rx, ry=None, col=LAMP):
    ry = ry or rx
    ellipse(p, x, y, rx, ry, col, width=2)
    ellipse(p, x - rx * .2, y - ry * .25, rx * .35, ry * .3, "#ffffff", line=False, opacity=.8)


def A(group, id_, title, three_d=None, word=None):
    meta = {}
    if word: meta["word"] = word
    reg = asset("vehicles/%s/%s" % (group, id_), title, three_d=three_d, **meta)

    def wrap(fn):
        def draw(p):
            fn(p)
            compact(p)
        reg(draw)
        return fn
    return wrap


def R(id_, title, three_d=None, word=None): return A("rail", id_, title, three_d, word)


def AS(id_, title, three_d=None, word=None): return A("air-space", id_, title, three_d, word)


# ======================================================================================================================
# steam locomotive parts
# ======================================================================================================================
def boiler(p, x0, x1, y0, y1, col, bands=(), band_col=None):
    d = rect(p, x0, y0, x1 - x0, y1 - y0, col, r=3)
    with p.clip(d):
        p.path(rrect_d(x0, y0 + (y1 - y0) * .18, x1 - x0, (y1 - y0) * .14), "#ffffff", line=False, opacity=.28)
        p.path(rrect_d(x0, y1 - (y1 - y0) * .25, x1 - x0, (y1 - y0) * .25), shade(col, -.3), line=False, opacity=.6)
        for bx in bands:
            p.path(rrect_d(bx - 2, y0 - 2, 4, y1 - y0 + 4), band_col or BRASS, line=outline(band_col or BRASS), width=1)
    return d


def chimney(p, x, ytop, ybot, w, col=BLACK, kind="plain", cap=None):
    """plain: a straight stack with a lip (cap: a copper top); balloon: the wide wood-burner's funnel; tall: 1830s"""
    if kind == "balloon":
        p.path(poly([(x - w * .3, ybot), (x - w * .35, ytop + 34), (x - w * 1.1, ytop + 6), (x + w * 1.1, ytop + 6), (x + w * .35, ytop + 34),
                     (x + w * .3, ybot)]), col, width=2)
        rect(p, x - w * 1.2, ytop, w * 2.4, 8, shade(col, .15), r=2, width=2)
        p.path(rrect_d(x - w * 1.05, ytop + 8, w * 2.1, 5), "#55585e", line=False, opacity=.8)   # the spark-arrester mesh
        return
    if kind == "tall":
        rect(p, x - w / 2, ytop + 6, w, ybot - ytop - 6, col, r=1, width=2)
        p.path(poly([(x - w / 2 - 4, ytop + 6), (x - w / 2 - 6, ytop), (x + w / 2 + 6, ytop), (x + w / 2 + 4, ytop + 6)]), shade(col, .1), width=2)
        p.path(rrect_d(x - w / 2 + 2, ytop + 8, 3, ybot - ytop - 12), "#ffffff", line=False, opacity=.25)
        return
    rect(p, x - w / 2, ytop + 5, w, ybot - ytop - 5, col, r=1, width=2)
    rect(p, x - w / 2 - 3, ytop, w + 6, 7, cap or col, r=2, width=2)
    p.path(rrect_d(x - w / 2 + 2, ytop + 8, 3, ybot - ytop - 10), "#ffffff", line=False, opacity=.25)


def dome(p, x, y, w, h, col=BRASS):
    p.path(vsmooth([(x - w / 2 - 4, y, 0), (x - w / 2, y - h * .45), (x - w * .3, y - h), (x + w * .3, y - h), (x + w / 2, y - h * .45), (x + w / 2 + 4, y, 0)], t=.6),
           col, width=2)
    p.path(vsmooth([(x - w * .3, y - h * .5), (x - w * .15, y - h * .9), (x - w * .05, y - h * .85), (x - w * .2, y - h * .45)], t=.8), "#ffffff", line=False, opacity=.5)


def steam_cab(p, x0, x1, y0, y1, col, roof=BLACK, window=True, back_open=True):
    d = rect(p, x0, y0, x1 - x0, y1 - y0, col, r=2)
    if back_open:   # the cab side cut-out at the back
        p.path(vsmooth([(x0, y0 + 26, 0), (x0 + (x1 - x0) * .35, y0 + 30), (x0 + (x1 - x0) * .38, y0 + 52), (x0, y0 + 56, 0)], t=.5), shade(col, -.5), width=2)
    if window:
        glass(p, [(x1 - 20, y0 + 8, 0), (x1 - 6, y0 + 8, 0), (x1 - 6, y0 + 26, 0), (x1 - 20, y0 + 26, 0)], t=.2, width=2)
    rect(p, x0 - 4, y0 - 6, x1 - x0 + 8, 7, roof, r=2, width=2)
    return d


def drivers(p, xs, cy, r, col, crank=35, cyl=None, rod_col="#b8bec5", main=1, spokes=None, counter=True):
    """the driving wheels with their coupling rod; cyl=(x, y): the crosshead, a main rod to driver `main`"""
    pins = [rail_wheel(p, x, cy, r, "spoked", col, crank=crank, counter=counter, spokes=spokes) for x in xs]
    if len(pins) > 1: rods(p, pins, rod_col, 5)
    if cyl:
        rods(p, [pins[main], cyl], rod_col, 6)
    return pins


def cylinder(p, x0, x1, y, h, col, slide=None):
    rect(p, x0, y - h / 2, x1 - x0, h, col, r=3, width=2)
    p.stroke("M%s,%s V%s M%s,%s V%s" % (f(x0 + 4), f(y - h / 2 + 2), f(y + h / 2 - 2), f(x1 - 4), f(y - h / 2 + 2), f(y + h / 2 - 2)), shade(col, .3), 1.5)
    if slide:   # the slide bars and the piston rod back to the crosshead
        p.stroke("M%s,%s H%s" % (f(slide), f(y - 4), f(x0)), "#8d949c", 2)
        p.stroke("M%s,%s H%s" % (f(slide), f(y + 1), f(x0)), "#c9ced4", 2.4)
        rect(p, slide - 4, y - 5, 9, 9, "#8d949c", r=1.5, width=1.5)


def cylinder_block(p, x0, x1, y, h, col):
    """an outside steam cylinder: a rounded block centred on the piston's line y, with its end covers"""
    rect(p, x0, y - h / 2, x1 - x0, h, col, r=h * .3, width=2)
    p.path(rrect_d(x0 + 3, y - h / 2 + 3, 4, h - 6, 1.5) + rrect_d(x1 - 7, y - h / 2 + 3, 4, h - 6, 1.5), shade(col, .25), width=1.2)
    p.path(rrect_d(x0 + 9, y - h / 2 + 3, x1 - x0 - 18, 3, 1.5), "#ffffff", line=False, opacity=.3)


def motion(p, pins, main, x_cyl, y, x_head, col="#b8bec5"):
    """the coupling rod through the crank pins, the slide bar with the crosshead, the piston rod into the cylinder at
    x_cyl and the main rod from the crosshead to the pin of driver `main` (all at the piston's height y)"""
    rods(p, pins, col, 5)
    p.stroke("M%s,%s H%s" % (f(x_head - 10), f(y - 6), f(x_cyl)), "#5a5e64", 2.4)
    p.stroke("M%s,%s H%s" % (f(x_head), f(y), f(x_cyl)), "#dfe3e8", 3)
    rods(p, [(x_head, y), pins[main]], col, 6)
    rect(p, x_head - 6, y - 5, 12, 10, shade(col, -.15), r=2, width=1.5)


def tender_coal(p, x0, x1, y):
    p.path(smooth([(x0, y + 2, 0), (x0 + 6, y - 6), (x0 + (x1 - x0) * .3, y - 12), (x0 + (x1 - x0) * .55, y - 9), (x0 + (x1 - x0) * .8, y - 13),
                   (x1 - 4, y - 5), (x1, y + 2, 0)], t=.8), "#2b2b30", width=2)
    p.path(circles_d([(x0 + 14, y - 5), (x0 + 30, y - 9), (x0 + 46, y - 6), (x1 - 16, y - 8)], 2), "#5a5d66", line=False)


def lined(p, x, y, w, h, col=BRASS, width=1.5):
    p.path(rrect_d(x, y, w, h, 4), "none", line=col, width=width)


# ======================================================================================================================
# steam
# ======================================================================================================================
@R("steam-locomotive", "Steam locomotive", "items/modern/rail/steam-locomotive", "locomotive")
def steam_locomotive(p):
    grn, red = "#2f6b3a", "#b8322a"
    track_bed(p)
    # the tender: wheels under a frame, the tank with lining and a heap of coal
    for x in (24, 50, 76): rail_wheel(p, x, RY - 11, 11, "spoked", BLACK, spokes=6)
    rect(p, 10, 188, 76, 12, BLACK, r=2)
    for x in (24, 50, 76): rect(p, x - 5, 196, 10, 9, shade(BLACK, .15), r=1.5, width=1.5)
    tender_coal(p, 14, 80, 128)
    td = rect(p, 8, 126, 80, 64, grn, r=3)
    rect(p, 6, 122, 84, 7, shade(grn, -.15), r=2)
    lined(p, 15, 136, 66, 44)
    # the engine: frames, the drivers, the cylinder ahead of them behind the pony wheel, the rods
    rect(p, 90, 178, 146, 18, BLACK, r=2)
    pins = [rail_wheel(p, x, RY - 19, 19, "spoked", grn, spokes=8, crank=-32, counter=True) for x in (100, 140, 180)]
    cylinder_block(p, 210, 236, 200, 22, grn)
    rail_wheel(p, 226, RY - 10, 10, "spoked", grn, spokes=6)
    motion(p, pins, 1, 210, 200, 203)
    # boiler, smokebox, firebox, chimney, dome, safety valve
    boiler(p, 122, 210, 134, 176, grn, bands=(150, 180), band_col=BRASS)
    rect(p, 206, 130, 32, 48, BLACK, r=4)
    p.path(rrect_d(232, 134, 4, 40, 2), shade(BLACK, .25), line=False)
    chimney(p, 222, 98, 132, 14, BLACK, cap=COPPER)
    dome(p, 168, 134, 20, 16)
    rect(p, 132, 122, 8, 12, BRASS, r=3, width=1.8)
    # the cab with its roof, the running plate and the red buffer beam
    steam_cab(p, 84, 126, 102, 178, grn, back_open=False)
    lined(p, 90, 142, 30, 30)
    rect(p, 82, 174, 162, 7, BLACK, r=2)
    p.stroke("M86,183 H236", red, 2)
    rect(p, 236, 176, 8, 16, red, r=2)
    buffer(p, 244, 184, 1)
    rail(p)


@R("early-steam-locomotive", "Early steam locomotive", word="locomotive")
def early_steam_locomotive(p):
    yel, blk = "#e8b52e", "#2c2b2a"
    track_bed(p)
    # the tender: a flat wooden wagon with a water barrel
    for x in (28, 74): rail_wheel(p, x, RY - 13, 13, "spoked", "#e3c46a", spokes=8)
    rect(p, 8, 182, 90, 14, WOOD, r=2)
    p.stroke("M30,182 V196 M54,182 V196 M78,182 V196", shade(WOOD, -.35), 1.4)
    bar = rect(p, 18, 120, 70, 62, "#8a5a30", r=14)
    with p.clip(bar):
        p.path(rrect_d(18, 128, 70, 8), "#ffffff", line=False, opacity=.2)
    for bx in (30, 53, 76): p.path(rrect_d(bx - 2, 118, 4, 66, 2), "#3a3330", line=False)
    rect(p, 46, 112, 14, 9, "#6e4524", r=2, width=1.8)
    # the engine: frame, the big front drivers and the small rear wheels
    rect(p, 104, 178, 126, 10, blk, r=2)
    pin_r = rail_wheel(p, 130, RY - 17, 17, "spoked", "#e3c46a", spokes=10, crank=200)
    pin_f = rail_wheel(p, 196, RY - 30, 30, "spoked", "#e3c46a", spokes=14, crank=200)
    # the boiler barrel, the copper firebox behind, the tall chimney in front
    boiler(p, 116, 222, 140, 176, yel, bands=(142, 168, 196), band_col=blk)
    rect(p, 100, 132, 22, 48, COPPER, r=8)
    p.path(rrect_d(104, 136, 4, 38, 2), "#ffffff", line=False, opacity=.35)
    chimney(p, 214, 44, 142, 13, blk, kind="tall")
    rect(p, 206, 136, 18, 8, blk, r=2)
    # the inclined cylinder on the boiler's side at the back, its rod driving down to the front wheel
    rods(p, [(166, 170), pin_f], "#b8bec5", 5)
    with p.group("rotate(36 146 150)"):
        rect(p, 124, 142, 44, 16, yel, r=3)
        p.stroke("M128,144 V156 M164,144 V156", shade(yel, -.3), 1.5)
    pin(p, 166, 170, 4)
    rect(p, 96, 176, 14, 5, WOOD, r=1)
    rail(p)


@R("wild-west-locomotive", "Wild West locomotive", word="locomotive")
def wild_west_locomotive(p):
    red, blue, blk = "#b8322a", "#3c4f6e", "#2a2a2e"
    track_bed(p)
    # the tender: a red box heaped with firewood
    for x in (20, 56): rail_wheel(p, x, RY - 10, 10, "spoked", red, spokes=6)
    rect(p, 6, 188, 66, 10, blk, r=2)
    logs = [(16, 126), (30, 124), (44, 125), (58, 127), (23, 117), (37, 116), (51, 118)]
    for x, y in logs:
        p.circle(x, y, 7, "#8a5a30", width=1.8)
        p.circle(x, y, 3.5, "#d6aa6a", line=False)
    td = rect(p, 6, 130, 66, 60, red, r=3)
    rect(p, 4, 126, 70, 7, BRASS, r=2)
    lined(p, 12, 140, 54, 40, BRASS)
    # the frame, the leading truck, the two big drivers
    rect(p, 74, 178, 150, 14, blk, r=2)
    pins = [rail_wheel(p, x, RY - 24, 24, "spoked", red, spokes=12, crank=-90, counter=True) for x in (100, 148)]
    for x in (192, 214): rail_wheel(p, x, RY - 10, 10, "spoked", red, spokes=6)
    cylinder_block(p, 180, 216, 180, 24, blk)
    motion(p, pins, 0, 180, 180, 174)
    pin(p, 148, 188, 4)
    # the boiler with brass bands, smokebox, balloon stack, domes, bell and the big headlamp
    boiler(p, 114, 214, 126, 172, blue, bands=(130, 160, 190), band_col=BRASS)
    rect(p, 196, 124, 26, 52, blk, r=4)
    chimney(p, 210, 64, 126, 12, blk, kind="balloon")
    dome(p, 136, 126, 18, 18)
    dome(p, 174, 126, 16, 14)
    p.path(poly([(150, 126), (150, 104), (164, 104), (164, 126)]), "none", line=blk, width=2)
    p.path(vsmooth([(150, 117), (152, 104), (162, 104), (164, 117), (166, 119, 0), (148, 119, 0)], t=.6), BRASS, width=1.8)
    rect(p, 196, 104, 28, 22, blk, r=3)
    p.path(poly([(222, 107), (232, 104), (232, 126), (222, 123)]), LAMP, width=2)
    rect(p, 200, 98, 20, 6, BRASS, r=2, width=1.8)
    # the wooden cab with arched windows
    cab = rect(p, 70, 96, 46, 82, red, r=2)
    glass(p, [(98, 106, 0), (108, 106, 0), (108, 130, 0), (98, 130, 0)], t=.2, width=1.8)
    glass(p, [(78, 106, 0), (90, 106, 0), (90, 130, 0), (78, 130, 0)], t=.2, width=1.8)
    lined(p, 76, 140, 34, 30, BRASS)
    p.path(vsmooth([(64, 98, 0), (70, 88), (93, 84), (116, 88), (122, 98, 0)], t=.8), blk, width=2)
    # the running board, the cowcatcher
    rect(p, 66, 172, 160, 6, blk, r=2)
    cow = p.path(poly([(222, 186), (230, 186), (252, RY - 1), (222, RY - 1)]), red, width=2)
    with p.clip(cow):
        p.stroke("".join("M%s,186 L%s,226 " % (f(x), f(x + 6)) for x in range(222, 252, 6)), shade(red, -.45), 2)
    rect(p, 222, 182, 12, 6, blk, r=1, width=1.5)
    rail(p)


@R("streamliner-steam", "Streamlined steam locomotive", word="locomotive")
def streamliner_steam(p):
    blue, red, stl = "#2c4f8c", "#8e2a2a", "#c9ced4"
    track_bed(p)
    # the streamlined tender with its skirt
    for x in (22, 46, 70): rail_wheel(p, x, RY - 10, 10, "disc", red)
    rect(p, 6, 186, 78, 12, BLACK, r=2)
    tdd = body(p, [(6, 196, 0), (6, 110), (14, 100), (84, 100), (84, 196, 0)], blue, t=.4)
    with p.clip(tdd):
        p.path(rrect_d(0, 160, 100, 4), stl, line=False)
        p.path(rrect_d(0, 116, 100, 5), "#ffffff", line=False, opacity=.25)
    # the frame and the big red drivers below the valance
    rect(p, 88, 186, 150, 12, BLACK, r=2)
    rail_wheel(p, 230, RY - 9, 9, "disc", red)
    drivers(p, (112, 152, 192), RY - 22, 22, red, crank=330, cyl=(222, 196), main=1, spokes=14)
    # the casing: cab, boiler and the rounded wedge nose in one sweep, a valance skirting the wheels' tops
    pts = [(88, 190, 0), (86, 104), (94, 96), (126, 96), (134, 110), (166, 110), (196, 114), (222, 124), (240, 142), (250, 164), (254, 188),
           (252, 200, 0), (216, 200), (212, 190, 0)]
    d = body(p, pts, blue, t=.6)
    with p.clip(d):
        p.path(smooth([(80, 176), (200, 176), (232, 182), (260, 190), (260, 260), (80, 260)]), shade(blue, -.25), line=False)
        p.path(smooth([(80, 164), (200, 164), (236, 170), (260, 180), (260, 185), (236, 175), (200, 168), (80, 168)]), stl, line=False)
        p.path(smooth([(214, 118), (246, 140), (262, 176), (262, 210), (250, 210), (244, 168)]), BLACK, line=False, opacity=.4)    # the dark wedge front

        p.path(rrect_d(80, 124, 180, 5), "#ffffff", line=False, opacity=.25)
    glass(p, [(102, 106, 0), (122, 106, 0), (122, 124, 0), (102, 124, 0)], t=.2, width=2)
    rect(p, 172, 108, 10, 7, BLACK, r=2, width=1.5)                                          # the flush chimney
    p.stroke("M132,116 V190", outline(blue), 1.6, .8)
    rail(p)


# ======================================================================================================================
# diesel and electric
# ======================================================================================================================
@R("diesel-locomotive", "Diesel locomotive", "items/modern/rail/diesel-locomotive", "locomotive")
def diesel_locomotive(p):
    mar, crm, gry = "#8a2622", "#e8dcc0", "#3a3c40"
    track_bed(p)
    bogie(p, 66, RY - 13, 46, 13, gry)
    bogie(p, 190, RY - 13, 46, 13, gry)
    rect(p, 96, 184, 66, 20, gry, r=8)                                                        # fuel tank
    p.path(rrect_d(100, 188, 58, 4, 2), "#ffffff", line=False, opacity=.25)
    rect(p, 14, 172, 230, 14, gry, r=2)                                                       # the frame / walkway
    # the long hood, the cab, the short hood
    hd = p.rect(22, 104, 138, 68, mar, r=(8, 4, 0, 0))
    with p.clip(hd):
        p.path(rrect_d(0, 152, 256, 8), crm, line=False)
        p.stroke("".join("M%s,110 V148 " % f(x) for x in (46, 72, 98, 124)), outline(mar), 1.5, .8)
        p.path("".join(rrect_d(x, 116, 16, 22, 1) for x in (28, 52, 78, 104, 130)), shade(mar, -.3), line=False)
        p.stroke("".join("M%s,%s h12 " % (f(x), f(y)) for x in (30, 54, 80, 106, 132) for y in (120, 124, 128, 132)), shade(mar, .2), 1.2)
    rect(p, 40, 96, 12, 9, gry, r=2, width=1.5)
    rect(p, 64, 96, 12, 9, gry, r=2, width=1.5)                                               # exhaust stacks
    rect(p, 104, 98, 40, 7, shade(gry, .2), r=3, width=1.5)                                   # radiator fan
    cab = body(p, [(158, 172, 0), (158, 88, 0), (200, 86), (206, 94), (206, 172, 0)], mar, t=.3)
    with p.clip(cab): p.path(rrect_d(150, 152, 80, 8), crm, line=False)
    glass(p, [(164, 98, 0), (182, 98, 0), (182, 126, 0), (164, 126, 0)], t=.2)
    glass(p, [(188, 98, 0), (202, 98, 0), (202, 126, 0), (188, 126, 0)], t=.2)
    sh = p.rect(206, 124, 32, 48, mar, r=(0, 6, 0, 0))
    with p.clip(sh): p.path(rrect_d(200, 152, 50, 8), crm, line=False)
    lamp(p, 236, 132, 3, 4)
    # handrails along the walkway
    p.stroke("M18,150 H156 M208,150 H242", "#d6d2c4", 2)
    p.stroke("".join("M%s,150 V172 " % f(x) for x in (18, 60, 110, 156, 208, 242)), "#d6d2c4", 1.6)
    p.path(poly([(236, 186), (246, 186), (252, RY - 6), (236, RY - 6)]), gry, width=2)       # the pilot
    p.stroke("M238,198 H247 M238,206 H249", shade(gry, .4), 1.6)
    coupler(p, 244, 190)
    coupler(p, 14, 190, -1)
    rail(p)


@R("electric-locomotive", "Electric locomotive", "items/modern/rail/electric-locomotive", "locomotive")
def electric_locomotive(p):
    grn, wht, gry = "#2c6e49", "#eef0ea", "#3a3c40"
    track_bed(p)
    pantograph(p, 170, 98, 48, wire=(0, 256))
    # the rear pantograph folded down
    rect(p, 64, 91, 40, 5, gry, r=2, width=1.5)
    p.tube("M70,88 L104,84 L74,80", gry, 3, width=1.2)
    bogie(p, 62, RY - 14, 48, 14, gry)
    bogie(p, 194, RY - 14, 48, 14, gry)
    d = body(p, [(12, 190, 0), (10, 112), (18, 98), (238, 98), (246, 112), (244, 190, 0)], grn, t=.4)
    with p.clip(d):
        p.path(rrect_d(0, 164, 256, 6), wht, line=False)
        p.path(rrect_d(0, 182, 256, 10), shade(grn, -.3), line=False)
        p.path(rrect_d(0, 104, 256, 4), "#ffffff", line=False, opacity=.3)
    # the cab windows at both ends, the side windows and grilles, the doors
    glass(p, [(16, 110, 0), (34, 110, 0), (34, 136, 0), (14, 136, 0)], t=.2)
    glass(p, [(222, 110, 0), (240, 110, 0), (242, 136, 0), (222, 136, 0)], t=.2)
    for x in (40, 204): rect(p, x, 108, 14, 54, shade(grn, -.12), r=2, width=1.8)
    p.path("".join(rrect_d(x, 112, 26, 34, 2) for x in (66, 98, 130, 162)), shade(grn, -.35), width=1.6)
    p.stroke("".join("M%s,%s h20 " % (f(x + 3), f(y)) for x in (66, 98, 130, 162) for y in range(117, 144, 5)), shade(grn, .15), 1.4)
    lamp(p, 242, 176, 3, 4)
    lamp(p, 12, 176, 3, 4, TAIL)
    buffer(p, 244, 196, 1)
    buffer(p, 12, 196, -1)
    rail(p)


# ======================================================================================================================
# high speed
# ======================================================================================================================
@R("high-speed-train", "High-speed train", word="train")
def high_speed_train(p):
    wht, red, gry = "#f1f2f0", "#c8283a", "#7c8590"
    track_bed(p)
    pantograph(p, 60, 106, 40, wire=(0, 256), head_w=30)
    bogie(p, 58, RY - 12, 40, 12, "#4a4d52")
    bogie(p, 186, RY - 12, 40, 12, "#4a4d52")
    bellows(p, 6, 112, 196)
    pts = [(8, 202, 0), (8, 112), (14, 106), (140, 106), (172, 110), (210, 128), (238, 152), (251, 176), (252, 196), (246, 202, 0)]
    d = body(p, pts, wht, t=.5)
    with p.clip(d):
        p.path(smooth([(0, 176), (150, 176), (210, 168), (260, 150), (260, 192), (0, 192)]), red, line=False)
        p.path(rrect_d(0, 192, 256, 14), gry, line=False)
        p.path(rrect_d(0, 112, 180, 4), "#ffffff", line=False, opacity=.5)
    glass(p, [(184, 118), (214, 132), (230, 148, 0), (196, 146, 0), (182, 128)], col="#3d5568", t=.4)
    p.path("".join(rrect_d(x, 126, 22, 18, 4) for x in (16, 48, 80, 112)), "#3d5568", width=1.8)
    door(p, [(140, 124), (140, 188)], wht)
    door(p, [(160, 124), (162, 188)], wht)
    lamp(p, 246, 184, 3, 3)
    rail(p)


@R("bullet-train", "Bullet train", word="train")
def bullet_train(p):
    wht, blu = "#f4f5f2", "#1f4fa0"
    track_bed(p)
    bogie(p, 50, RY - 11, 38, 11, "#4a4d52")
    bogie(p, 160, RY - 11, 38, 11, "#4a4d52")
    # a long, low duckbill: the roof falls early, the cab bulges, the bill runs flat out to the tip
    bellows(p, 6, 116, 196)
    pts = [(8, 200, 0), (8, 118), (14, 112), (86, 112), (118, 118), (140, 124), (156, 126), (172, 132), (190, 150), (214, 166), (240, 176),
           (252, 186), (250, 196), (238, 200, 0)]
    d = body(p, pts, wht, t=.55)
    with p.clip(d):
        p.path(smooth([(0, 170), (170, 170), (222, 180), (260, 186), (260, 180), (222, 174), (170, 163), (0, 163)]), blu, line=False)
        p.path(smooth([(0, 178), (170, 178), (218, 184), (230, 188), (218, 186), (170, 181), (0, 181)]), blu, line=False)
        p.path(rrect_d(0, 192, 256, 12), "#c9cdd2", line=False)
        p.path(rrect_d(0, 118, 120, 4), "#ffffff", line=False, opacity=.6)
    glass(p, [(134, 126), (156, 128), (170, 136, 0), (150, 140), (132, 136, 0)], col="#2b3d52", t=.5)
    p.path("".join(rrect_d(x, 132, 16, 14, 3) for x in (10, 34, 58, 82)), "#3d5568", width=1.6)
    door(p, [(106, 128), (106, 186)], wht)
    door(p, [(124, 132), (126, 186)], wht)
    rect(p, 30, 104, 34, 9, "#dfe1e4", r=4, width=1.8)                                       # the pantograph's shroud
    lamp(p, 238, 182, 3.5, 2.5)
    rail(p)


@R("maglev", "Maglev train", word="train")
def maglev(p):
    wht, teal, con = "#f2f3f1", "#1f8a9a", "#c4c0b6"
    # the guideway: a concrete beam on two piers
    for x in (54, 190):
        rect(p, x - 9, 208, 18, 24, shade(con, -.1), r=1)
        rect(p, x - 15, 226, 30, 6, shade(con, -.2), r=1, width=2)
    p.shadow(128, 220, y=G, h=4, opacity=.12)
    gd = rect(p, 0, 190, 256, 20, con, r=1)
    with p.clip(gd): p.path(rrect_d(0, 204, 256, 6), shade(con, -.15), line=False)
    # the body wraps the beam's top: no wheels, just the gap
    pts = [(10, 196, 0), (8, 124), (14, 114), (150, 112), (186, 118), (220, 132), (242, 150), (252, 172), (250, 190), (240, 196, 0)]

    d = body(p, pts, wht, t=.55)
    with p.clip(d):
        p.path(smooth([(0, 160), (160, 160), (230, 168), (260, 176), (260, 186), (230, 176), (160, 170), (0, 170)]), teal, line=False)
        p.path(rrect_d(0, 182, 256, 16), "#4a5560", line=False)
        p.path(rrect_d(0, 120, 180, 4), "#ffffff", line=False, opacity=.6)
    glass(p, [(204, 128), (228, 142), (240, 158, 0), (214, 154, 0), (200, 138)], col="#2b3d52", t=.5)
    p.path("".join(rrect_d(x, 128, 26, 20, 5) for x in (12, 48, 84, 120, 156)), "#3d5568", width=1.6)
    p.stroke("M8,193 H246", "#7fd3e0", 2, .9)                                               # the levitation gap's light


# ======================================================================================================================
# coaches and wagons
# ======================================================================================================================
def bellows(p, x, y0, y1, col="#3a3c40"):
    rect(p, x - 4, y0, 8, y1 - y0, col, r=2, width=1.5)
    p.stroke("".join("M%s,%s V%s " % (f(x + dx), f(y0 + 3), f(y1 - 3)) for dx in (-1.5, 1.5)), shade(col, .3), 1)


@R("passenger-carriage", "Passenger carriage", "items/modern/rail/carriage", "carriage")
def passenger_carriage(p):
    wht, blu = "#efece4", "#2f5d8a"
    track_bed(p)
    bogie(p, 58, RY - 12, 40, 12)
    bogie(p, 198, RY - 12, 40, 12)
    bellows(p, 8, 110, 192); bellows(p, 248, 110, 192)
    d = body(p, [(10, 196, 0), (10, 112), (18, 102), (238, 102), (246, 112), (246, 196, 0)], wht, t=.4)
    with p.clip(d):
        p.path(rrect_d(0, 150, 256, 46), blu, line=False)
        p.path(rrect_d(0, 146, 256, 4), "#e0a030", line=False)
        p.path(rrect_d(0, 106, 256, 4), "#ffffff", line=False, opacity=.5)
        p.path(rrect_d(0, 188, 256, 10), shade(blu, -.3), line=False)
    window_row(p, 40, 216, 116, 142, 6, gap=6, col="#a9c6d6")
    for x in (16, 222):
        rect(p, x, 112, 18, 80, shade(wht, -.08), r=2, width=1.8)
        glass(p, [(x + 4, 118, 0), (x + 14, 118, 0), (x + 14, 140, 0), (x + 4, 140, 0)], t=.2, width=1.4)
        handle(p, x + 6, 160, wht, 6)
    rail(p)


@R("old-carriage", "Compartment carriage", word="carriage")
def old_carriage(p):
    teak, gry = "#a0632e", "#3a3532"
    track_bed(p)
    for x in (52, 128, 204):
        rail_wheel(p, x, RY - 14, 14, "mansell", "#5a4636")
        axle_guard(p, x, RY - 14, 14, gry)
    rect(p, 18, 180, 220, 8, gry, r=2)
    rect(p, 24, 196, 208, 4, WOOD, r=1, width=1.5)                                           # footboard
    buffer(p, 238, 184, 1, gry); buffer(p, 18, 184, -1, gry)
    with p.group("translate(0 -12)"):
        roof = body(p, [(14, 124, 0), (20, 114), (128, 110), (236, 114), (242, 124, 0)], "#8a8580", t=.6)
        for x in (52, 104, 156, 208): rect(p, x - 6, 104, 12, 9, "#3a3a3e", r=3, width=1.6)       # the oil-lamp tops
        d = rect(p, 18, 122, 220, 70, teak, r=4)
        with p.clip(d):
            p.path(rrect_d(18, 124, 220, 5), "#ffffff", line=False, opacity=.25)
        # four compartment doors, each with a droplight, and quarter lights between
        for x in (30, 84, 138, 192):
            rect(p, x, 128, 34, 60, shade(teak, -.08), r=5, width=1.8)
            glass(p, [(x + 6, 134, 0), (x + 28, 134, 0), (x + 28, 156, 0), (x + 6, 156, 0)], t=.5, width=1.6, glint=x == 30)
            lined(p, x + 6, 162, 22, 20, shade(teak, -.35), 1.2)
            handle(p, x + 24, 160, "#e0b84a", 6)
        for x in (66, 120, 174):
            glass(p, [(x + 2, 134, 0), (x + 14, 134, 0), (x + 14, 152, 0), (x + 2, 152, 0)], t=.5, width=1.4, glint=False)
            lined(p, x + 2, 160, 12, 22, shade(teak, -.35), 1.2)
    rail(p)


@R("sleeping-car", "Sleeping car", word="carriage")
def sleeping_car(p):
    blu, gold = "#1f2f5a", "#d6b04a"
    track_bed(p)
    bogie(p, 54, RY - 12, 40, 12)
    bogie(p, 202, RY - 12, 40, 12)
    bellows(p, 8, 112, 192); bellows(p, 248, 112, 192)
    rf = body(p, [(8, 116, 0), (16, 102), (128, 98), (240, 102), (248, 116, 0)], "#6f7378", t=.6)
    d = rect(p, 10, 112, 236, 84, blu, r=3)
    with p.clip(d):
        p.path(rrect_d(0, 116, 256, 3), gold, line=False)
        p.path(rrect_d(0, 172, 256, 3), gold, line=False)
        p.path(rrect_d(0, 188, 256, 10), shade(blu, -.35), line=False)
    # small square compartment windows with blinds half down, entrance doors at the ends
    for i in range(8):
        x = 40 + i * 22
        g = glass(p, [(x, 128, 0), (x + 15, 128, 0), (x + 15, 150, 0), (x, 150, 0)], t=.2, width=1.6, glint=i % 3 == 0)
        p.path(rrect_d(x + 1.5, 129.5, 12, 7, 1), "#e9dfc2", line=False)
    for x in (16, 222):
        rect(p, x, 120, 18, 74, shade(blu, .1), r=2, width=1.8)
        glass(p, [(x + 4, 128, 0), (x + 14, 128, 0), (x + 14, 148, 0), (x + 4, 148, 0)], t=.2, width=1.4, glint=False)
        handle(p, x + 6, 164, "#e0b84a", 6)
    rect(p, 98, 156, 60, 10, gold, r=2, width=1.4)                                          # blank coat-of-arms band
    rail(p)


@R("box-wagon", "Goods wagon", "items/modern/rail/box-wagon")
def box_wagon(p):
    brn, gry = "#7a3a26", "#3a3532"
    track_bed(p)
    for x in (70, 186):
        rail_wheel(p, x, RY - 15, 15, "disc", "#3b3d42")
        axle_guard(p, x, RY - 15, 15, gry)
    rect(p, 22, 178, 212, 10, gry, r=2)
    buffer(p, 234, 183, 1, gry); buffer(p, 22, 183, -1, gry)
    with p.group("translate(0 -12)"):
        body(p, [(24, 106, 0), (30, 96), (128, 92), (226, 96), (232, 106, 0)], "#9a9690", t=.6)
        d = rect(p, 26, 104, 204, 88, brn, r=2)
        with p.clip(d):
            p.stroke("".join("M%s,104 V192 " % f(x) for x in range(38, 230, 12)), shade(brn, -.25), 1.2)
        # the corner and middle stanchions, the sliding door with its brace
        for x in (26, 78, 172, 222): rect(p, x, 104, 8, 88, shade(brn, -.2), r=1, width=1.6)
        dd = rect(p, 98, 108, 60, 84, shade(brn, .08), r=2, width=2)
        p.stroke("M100,112 L156,188 M100,188 L156,112", shade(brn, -.35), 3)
        p.stroke("M92,106 H164 M92,194 H164", gry, 3)
        handle(p, 150, 150, brn, 6)
    rail(p)


@R("flat-wagon", "Flat wagon", "items/modern/rail/flat-wagon")
def flat_wagon(p):
    gry, wood = "#4a4d52", "#a8743e"
    track_bed(p)
    bogie(p, 56, RY - 12, 40, 12, gry, kind="diamond")
    bogie(p, 200, RY - 12, 40, 12, gry, kind="diamond")
    # the load: a stack of logs chained down between stakes
    for x0, x1, y, r in ((26, 230, 174, 13), (30, 226, 148, 13), (38, 218, 124, 12)):
        dd = rect(p, x0, y - r, x1 - x0, 2 * r, "#7a5030", r=r, width=2)
        with p.clip(dd):
            p.stroke("M%s,%s H%s M%s,%s H%s" % (f(x0 + 20), f(y - r * .3), f(x1 - 40), f(x0 + 60), f(y + r * .35), f(x1 - 20)), shade("#7a5030", -.35), 1.3)
        p.oval(x1 - r * .35, y, r * .35, r, "#d9b07a", width=1.6)
        p.oval(x1 - r * .35, y, r * .15, r * .45, "none", line=shade("#d9b07a", -.3), width=1)
    for x in (20, 236):
        rect(p, x - 3, 106, 6, 84, wood, r=1, width=1.5)
    p.stroke("M60,190 L72,112 M196,190 L184,112", "#8d949c", 2.5)                            # the chains
    d = rect(p, 10, 188, 236, 12, gry, r=2)
    p.path(rrect_d(12, 186, 232, 4, 1), wood, width=1.2)
    buffer(p, 246, 196, 1, gry); buffer(p, 10, 196, -1, gry)
    rail(p)


@R("tank-wagon", "Tank wagon", word="tanker")
def tank_wagon(p):
    slv, gry = "#c9ced4", "#3a3c40"
    track_bed(p)
    bogie(p, 58, RY - 12, 40, 12, gry, kind="diamond")
    bogie(p, 198, RY - 12, 40, 12, gry, kind="diamond")
    rect(p, 14, 186, 228, 12, gry, r=2)
    buffer(p, 242, 192, 1, gry); buffer(p, 14, 192, -1, gry)
    for x in (52, 204): rect(p, x - 8, 176, 16, 12, gry, r=1, width=1.5)                     # cradles
    d = rect(p, 18, 110, 220, 70, slv, r=35)
    with p.clip(d):
        p.path(rrect_d(0, 120, 256, 10), "#ffffff", line=False, opacity=.55)
        p.path(rrect_d(0, 160, 256, 22), shade(slv, -.2), line=False)
        p.path(rrect_d(0, 142, 256, 7), "#e07a2a", line=False)
    p.stroke("M48,110 V180 M208,110 V180", shade(slv, -.3), 1.4)
    rect(p, 114, 96, 28, 16, slv, r=4)                                                        # the dome and hatch
    rect(p, 110, 92, 36, 6, shade(slv, -.15), r=2, width=1.8)
    p.stroke("M150,110 V184 M158,110 V184", gry, 2)                                         # ladder
    p.stroke("".join("M150,%s H158 " % y for y in range(118, 184, 9)), gry, 1.6)
    p.stroke("M100,104 H160", gry, 2)
    rail(p)


@R("caboose", "Caboose")
def caboose(p):
    red, gry, yel = "#b43224", "#3a3532", "#e8c23a"
    track_bed(p)
    bogie(p, 74, RY - 12, 38, 12, gry, kind="diamond")
    bogie(p, 182, RY - 12, 38, 12, gry, kind="diamond")
    rect(p, 20, 186, 216, 10, gry, r=2)
    coupler(p, 236, 191); coupler(p, 20, 191, -1)
    # the cupola, roof walk, body
    cup = rect(p, 104, 82, 48, 34, red, r=2)
    glass(p, [(110, 90, 0), (126, 90, 0), (126, 106, 0), (110, 106, 0)], t=.2, width=1.6)
    glass(p, [(130, 90, 0), (146, 90, 0), (146, 106, 0), (130, 106, 0)], t=.2, width=1.6, glint=False)
    rect(p, 100, 78, 56, 6, gry, r=2, width=1.6)
    rect(p, 40, 112, 176, 6, gry, r=2, width=1.6)
    d = rect(p, 44, 116, 168, 72, red, r=2)
    with p.clip(d):
        p.stroke("".join("M%s,116 V188 " % f(x) for x in range(52, 212, 8)), shade(red, -.18), 1)
        p.path(rrect_d(40, 176, 180, 12), shade(red, -.25), line=False)
    for x in (70, 166): glass(p, [(x, 130, 0), (x + 20, 130, 0), (x + 20, 152, 0), (x, 152, 0)], t=.2, width=1.8)
    rect(p, 118, 128, 20, 52, shade(red, -.1), r=2, width=1.8)
    glass(p, [(122, 134, 0), (134, 134, 0), (134, 150, 0), (122, 150, 0)], t=.2, width=1.4, glint=False)
    # the end platforms with railings and steps
    for x0, x1 in ((22, 44), (212, 234)):
        p.stroke("M%s,186 V150 H%s V186 M%s,166 H%s" % (f(x0), f(x1), f(x0), f(x1)), yel, 2.4)
        p.stroke("M%s,186 L%s,206" % (f(x0 + 4), f(x0 + 4)), gry, 2)
        rect(p, x0, 202, 12, 3, gry, r=1, width=1)
    p.stroke("M46,186 V106 M53,186 V106", gry, 1.8)                                          # the end ladder to the roof
    p.stroke("".join("M46,%s H53 " % y for y in range(112, 184, 8)), gry, 1.5)
    lamp(p, 236, 146, 4, 5, TAIL)
    rail(p)


# ======================================================================================================================
# trams, metro, monorail
# ======================================================================================================================
@R("tram", "Tram", "items/modern/rail/tram", "tram")
def tram(p):
    lg, blu, dk = "#e6e8ea", "#1f6fb2", "#2b3644"
    track_bed(p, ballast="#9a9a96")
    pantograph(p, 128, 92, 40, wire=(0, 256), head_w=28)
    for x in (36, 66, 190, 220): rail_wheel(p, x, RY - 9, 9, "disc")
    # three modules joined by bellows, a rounded nose
    pts = [(4, 210, 0), (4, 104), (12, 94), (222, 94), (238, 102), (248, 124), (252, 160), (252, 210, 0)]
    d = body(p, pts, lg, t=.45)
    with p.clip(d):
        p.path(rrect_d(0, 170, 256, 50), blu, line=False)
        p.path(rrect_d(0, 98, 256, 4), "#ffffff", line=False, opacity=.6)
        p.path(rrect_d(0, 200, 256, 12), shade(blu, -.3), line=False)
        for x in (86, 170):
            p.path(rrect_d(x - 3, 90, 6, 130), "#3a3c40", line=False)
    g = glass(p, [(12, 112, 0), (236, 112), (246, 130), (248, 160, 0), (12, 160, 0)], col=dk, t=.25)
    with p.clip(g):
        for x in (86, 170): p.path(rrect_d(x - 3, 100, 6, 70), "#3a3c40", line=False)
        p.path(rrect_d(224, 100, 5, 70), lg, line=False)
        p.path(rrect_d(0, 100, 256, 70), "#9fc2d6", line=False, opacity=.25)
    for x in (40, 124, 196):
        rect(p, x, 116, 30, 94, "#9fb3c2", r=3, width=1.8)
        p.stroke("M%s,118 V208" % f(x + 15), "#3a4a5a", 1.6)
        p.path(rrect_d(x + 3, 120, 9, 84, 2) + rrect_d(x + 18, 120, 9, 84, 2), dk, width=1.2)
    lamp(p, 246, 182, 3.5, 3)
    rail(p)


@R("old-tram", "Vintage tram", word="tram")
def old_tram(p):
    red, crm, wood = "#a8282a", "#efe2bd", "#8b5a32"
    track_bed(p, ballast="#9a9a96")
    # the trolley pole trailing back to the wire
    p.stroke("M0,30 H256", "#3a3b40", 2)
    tube(p, (150, 92), (64, 31), 3.5, "#3a3b40", width=1.2)
    p.blob(64, 32, 4, 3, "#26272b", width=1.2)
    rect(p, 142, 86, 20, 8, "#3a3b40", r=2, width=1.5)
    # the single truck
    rect(p, 84, 196, 88, 10, "#2e2f33", r=2)
    for x in (100, 156): rail_wheel(p, x, RY - 13, 13, "spoked", "#2e2f33", spokes=8)
    # the saloon: cream window band, red waist panels, clerestory roof
    rect(p, 18, 94, 220, 8, crm, r=3)
    rect(p, 66, 86, 124, 10, crm, r=3)
    p.path("".join(rrect_d(x, 88, 10, 6, 1) for x in range(74, 184, 16)), "#a9c6d6", line=False)
    d = rect(p, 56, 100, 144, 98, red, r=2)
    with p.clip(d):
        p.path(rrect_d(50, 100, 160, 52), crm, line=False)
        lined(p, 64, 160, 128, 30, "#e0b84a", 1.4)
    window_row(p, 62, 194, 106, 146, 5, gap=5, r=6, col="#a9c6d6")
    # the open end platforms: dashboards, posts, headlamp, steps, lifeguard trays
    for x0, x1, s in ((20, 56, -1), (200, 236, 1)):
        p.stroke("M%s,102 V160 M%s,102 V160" % (f(x0 + 4 if s < 0 else x1 - 4), f(x0 + 18 if s < 0 else x1 - 18)), wood, 3)
        body(p, [(x0, 196, 0), (x0, 160, 0), (x1, 160, 0), (x1, 196, 0)], red, t=0)
        p.path(rrect_d(x0, 194, x1 - x0, 6, 1), "#2e2f33", width=1.5)
        rect(p, x0 + 4, 204, x1 - x0 - 8, 4, "#2e2f33", r=1, width=1.2)
    lamp(p, 228, 176, 5, 5)
    rail(p)


def light_horse(p, x, y=G, col="#7a4b2a", mane="#2e2019", harness="#4a2e1a"):
    """a slender horse standing in harness, facing right: its hind hooves near x, ~105 px rump to muzzle, legs longer
    than the body is deep; a collar with hames, a belly band and traces running back"""
    P = lambda u, v, *k: (x + u, y - v, *k)
    far = shade(col, -.25)

    def leg(pts, c):   # (hip/shoulder, knee or hock, fetlock) as tapering pieces, a dark hoof at the bottom
        (a, wa), (b, wb), (cc, wc) = pts
        (ax, ay), (bx, by), (cx_, cy_) = P(*a), P(*b), P(*cc)
        p.path(smooth([(ax - wa / 2, ay, 0), (bx - wb / 2, by), (cx_ - wc / 2, cy_, 0), (cx_ + wc / 2, cy_, 0), (bx + wb / 2, by),
                       (ax + wa / 2, ay, 0)], t=.5), c, width=1.6)
        hx, hy = cx_, cy_
        p.path(poly([(hx - 4, hy - 1), (hx + 4, hy - 1), (hx + 6, y), (hx - 5, y)]), "#2b2420", width=1.2)

    leg((((16, 62), 14), ((8, 30), 7), ((12, 4), 6)), far)            # far hind: hock bent back
    leg((((68, 60), 11), ((62, 30), 7), ((58, 4), 6)), far)           # far fore
    p.path(smooth([P(4, 66), P(-6, 52), P(-8, 30), P(-2, 28), P(2, 48), P(8, 60)], t=.8), mane, width=1.5)   # tail
    body_d = p.path(smooth([P(4, 64), P(14, 78), P(40, 76), P(62, 80), P(74, 74), P(78, 58), P(68, 50), P(40, 50), P(14, 52)], t=.9), col, width=2)
    leg((((10, 60), 16), ((4, 30), 7), ((6, 4), 6)), col)             # near hind
    leg((((72, 58), 12), ((74, 30), 7), ((74, 4), 6)), col)           # near fore, straight
    # the neck rising forward, the long tapered head, ear, eye, mane
    p.path(smooth([P(60, 76), P(74, 98), P(84, 108), P(92, 104), P(86, 86), P(80, 62)], t=.8), col, width=2)
    p.path(smooth([P(62, 80), P(76, 102), P(86, 110), P(82, 100), P(70, 84)], t=.8), mane, width=1.2)
    p.path(smooth([P(84, 110), P(92, 108), P(108, 88, 0), P(106, 82), P(98, 82), P(86, 96)], t=.7), col, width=2)
    p.leaf(P(86, 108), P(84, 120), 6, col, width=1.5)
    p.eye(*P(92, 101), r=1.8)
    p.circle(*P(104, 85), 1.2, outline(col), line=False)
    # the collar round the base of the neck, hames, the belly band, bridle and the traces back to the car
    p.path(oval_d(*P(78, 76), 6, 15, -24), harness, width=1.6)
    p.stroke("M%s,%s L%s,%s" % (*map(f, P(74, 90)), *map(f, P(84, 64))), BRASS, 2)
    p.stroke("M%s,%s L%s,%s" % (*map(f, P(52, 79)), *map(f, P(52, 50))), harness, 3)
    p.stroke("M%s,%s L%s,%s L%s,%s" % (*map(f, P(88, 104)), *map(f, P(104, 88)), *map(f, P(86, 98))), harness, 1.6)
    return body_d


@R("horse-tram", "Horse tram", word="tram")
def horse_tram(p):
    yel, brn, crm = "#d9a62e", "#6e3f22", "#efe2bd"
    track_bed(p, ballast="#9a9a96")
    rail(p, 128, 254)
    light_horse(p, 138, col="#7a4b2a")
    # the small car: open platforms both ends, a curved roof, a sign board (blank)
    for x in (36, 88): rail_wheel(p, x, RY - 11, 11, "spoked", brn, spokes=6)
    rect(p, 18, 196, 92, 8, "#2e2f33", r=2)
    rect(p, 4, 100, 120, 8, crm, r=3)
    rect(p, 30, 92, 68, 9, yel, r=3)
    d = rect(p, 22, 106, 84, 90, yel, r=2)
    with p.clip(d):
        p.path(rrect_d(10, 150, 110, 46), brn, line=False)
        lined(p, 28, 158, 72, 30, crm, 1.2)
    window_row(p, 26, 102, 112, 142, 3, gap=4, r=8, col="#bcd3de")
    for x0, x1 in ((4, 22), (106, 124)):
        p.stroke("M%s,106 V196" % f(x0 + 2 if x0 < 20 else x1 - 2), brn, 2.5)
        rect(p, x0, 196, x1 - x0, 5, "#2e2f33", r=1, width=1.2)
        p.path(poly([(x0, 196), (x0, 168), (x1, 168), (x1, 196)]), brn, width=1.8)
    # the draw bar from the platform and the traces up to the collar
    tube(p, (124, 186), (140, 180), 3, "#3a2a1c", width=1)
    p.stroke("M138,180 L212,166", "#4a2e1a", 2.2)
    rail(p, 2, 128)


@R("metro", "Metro train", word="underground")
def metro(p):
    slv, red, dk = "#d9dde2", "#c8282c", "#2b3644"
    track_bed(p, ballast="#8f8c86")
    # the conductor rail on its insulators beside the running rail
    p.path("".join(rrect_d(x, RY + 4, 6, 6, 1) for x in range(20, 250, 46)), "#e9e4d6", width=1.2)
    bogie(p, 56, RY - 11, 36, 11, "#3a3c40")
    bogie(p, 196, RY - 11, 36, 11, "#3a3c40")
    rect(p, 40, RY - 4, 20, 3, "#3a3c40", r=1, width=1)
    # the tube profile: a deep roof curve, flat end with a door
    pts = [(6, 200, 0), (6, 120), (18, 104), (60, 96), (200, 96), (232, 102), (244, 116), (248, 200, 0)]
    d = body(p, pts, slv, t=.55)
    with p.clip(d):
        p.path(rrect_d(0, 190, 256, 12), shade(slv, -.3), line=False)
        p.path(rrect_d(0, 104, 256, 4), "#ffffff", line=False, opacity=.6)
    for x in (38, 104, 170):
        rect(p, x, 112, 34, 82, red, r=2, width=1.8)
        p.stroke("M%s,114 V192" % f(x + 17), outline(red), 1.6)
        p.path(rrect_d(x + 4, 120, 10, 34, 2) + rrect_d(x + 20, 120, 10, 34, 2), "#9fb3c2", width=1.2)
    for x in (12, 76, 142, 208):
        rect(p, x + 4, 116, 18 if x != 208 else 14, 30, "#9fb3c2", r=3, width=1.4)
    glass(p, [(228, 112, 0), (242, 116), (244, 146, 0), (228, 146, 0)], col=dk, t=.3, width=1.8)
    rect(p, 214, 112, 12, 76, shade(slv, -.1), r=2, width=1.6)
    lamp(p, 244, 176, 3, 3)
    rail(p)


@R("monorail", "Monorail")
def monorail(p):
    red, wht, con = "#d63a3a", "#f2f1ec", "#c4c0b6"
    # one tall pier, the beam on it running out past both ends of the car
    rect(p, 114, 196, 28, 32, shade(con, -.1), r=1)
    rect(p, 100, 226, 56, 6, shade(con, -.2), r=1, width=2)
    p.path(poly([(104, 196), (152, 196), (142, 206), (114, 206)]), shade(con, -.1), width=2)
    p.shadow(128, 160, y=G, h=4, opacity=.12)
    bd = rect(p, -4, 166, 264, 30, con, r=1)
    with p.clip(bd): p.path(rrect_d(0, 188, 256, 8), shade(con, -.15), line=False)
    # the car straddles the beam: its skirt hangs down over the beam's top
    pts = [(26, 178, 0), (20, 126), (30, 96), (60, 84), (190, 84), (222, 92), (240, 112), (246, 140), (240, 178, 0)]
    d = body(p, pts, wht, t=.55)
    with p.clip(d):
        p.path(rrect_d(0, 146, 256, 40), red, line=False)
        p.path(rrect_d(0, 168, 256, 12), shade(red, -.3), line=False)
        p.path(rrect_d(0, 90, 256, 4), "#ffffff", line=False, opacity=.6)
    g = glass(p, [(30, 102, 0), (218, 100), (232, 112), (236, 132, 0), (28, 132, 0)], col="#3d5568", t=.25)
    with p.clip(g):
        p.path("".join(rrect_d(x, 94, 5, 44) for x in (70, 114, 158, 200)), wht, line=False)
    door(p, [(92, 136), (92, 176)], red)
    door(p, [(180, 136), (180, 176)], red)
    lamp(p, 238, 154, 3, 3)


# ======================================================================================================================
# cable and slope railways, the handcar
# ======================================================================================================================
@R("funicular", "Funicular")
def funicular(p):
    k = .44                                 # the slope: y falls k px per px to the right
    yb = lambda x: 236 - k * x
    nx, ny = k / math.hypot(1, k), -1 / math.hypot(1, k)     # the slope's upward normal
    grs = "#7fae5a"
    p.path(poly([(0, 256), (0, yb(0) + 8), (256, yb(256) + 8), (256, 256)]), grs, width=2)
    # the track up the slope: sleepers and the rail
    p.path("".join(poly([(x, yb(x) + 2), (x + 10, yb(x + 10) + 2), (x + 10, yb(x + 10) + 8), (x, yb(x) + 8)]) + " " for x in range(4, 250, 20)),
           "#5c4a3c", width=1.5)
    # the cable running up from the car
    p.stroke("M200,%s L256,%s" % (f(yb(200) - 4), f(yb(256) - 4)), "#3a3b40", 2)
    # the wheels standing on the inclined rail
    for x in (64, 172):
        rail_wheel(p, x + nx * 11, yb(x) + ny * 11, 11, "disc")
    # the car: floor along the slope, compartments stepped up the hill
    xs = [36, 78, 120, 162, 204]
    H = 66
    pts = [(xs[0], yb(xs[0]) - 18, 0)]
    for i in range(len(xs) - 1):
        top = yb(xs[i + 1]) - 18 - H
        pts += [(xs[i], top, 0), (xs[i + 1], top, 0)]
    pts += [(xs[-1], yb(xs[-1]) - 18, 0)]
    red, crm = "#c0392b", "#efe6cc"
    d = body(p, pts, red, t=0)
    with p.clip(d):
        p.path(poly([(0, yb(0) - 30), (256, yb(256) - 30), (256, 256), (0, 256)]), shade(red, -.2), line=False)
    for i in range(len(xs) - 1):
        top = yb(xs[i + 1]) - 18 - H
        glass(p, [(xs[i] + 6, top + 8, 0), (xs[i + 1] - 6, top + 8, 0), (xs[i + 1] - 6, top + 34, 0), (xs[i] + 6, top + 34, 0)], t=.2, width=1.8,
              glint=i % 2 == 0)
        rect(p, xs[i] - 3, top - 4, 48, 6, crm, r=2, width=1.6)
    p.path(poly([(30, yb(30) - 12), (210, yb(210) - 12), (210, yb(210) - 19), (30, yb(30) - 19)]), "#3a3c40", width=1.8)
    p.path(poly([(0, yb(0) - 1), (256, yb(256) - 1), (256, yb(256) + 3), (0, yb(0) + 3)]), "#8a8f96", width=1.5)


@R("cable-car", "Cable car", word="cable car")
def cable_car(p):
    red, gry = "#c8302c", "#4a4d52"
    yc = lambda x: 22 + x * .12
    p.stroke("M0,%s L256,%s" % (f(yc(0)), f(yc(256))), "#2e2f33", 3)
    p.stroke("M0,%s L256,%s" % (f(yc(0) + 12), f(yc(256) + 12)), "#2e2f33", 1.8)
    # the carriage on the rope with its rollers, the hanger arm
    rect(p, 100, yc(128) - 8, 56, 16, gry, r=4)
    for x in (110, 146): p.circle(x, yc(x) - 2, 6, "#8a8f96", width=1.5)
    p.tube("M128,%s L128,62 C128,80 124,86 124,96" % f(yc(128) + 6), gry, 6, width=1.5)
    # the cabin
    d = body(p, [(60, 104, 0), (196, 104, 0), (202, 198, 0), (194, 214), (62, 214), (54, 198, 0)], red, t=.3)
    with p.clip(d):
        p.path(rrect_d(40, 194, 180, 30), shade(red, -.25), line=False)
    body(p, [(56, 104, 0), (76, 92), (180, 92), (200, 104, 0)], "#d9dde2", t=.4)
    g = glass(p, [(66, 112, 0), (190, 112, 0), (194, 170, 0), (62, 170, 0)], col="#a9c6d6", t=.15)
    with p.clip(g):
        p.path(rrect_d(124, 100, 8, 80), red, line=False)
        p.path(rrect_d(0, 140, 256, 3), "#5a6a78", line=False, opacity=.6)
    door(p, [(92, 112), (92, 196)], red)
    door(p, [(124, 172), (124, 200)], red)


@R("chairlift", "Chairlift")
def chairlift(p):
    gry, seat, bar = "#4a4d52", "#2f6db5", "#8a8f96"
    yc = lambda x: 26 + x * .1
    p.stroke("M0,%s L256,%s" % (f(yc(0)), f(yc(256))), "#2e2f33", 3)
    # the grip on the rope, the hanger: down, then back round behind the backrest and under the seat
    rect(p, 116, yc(126) - 8, 22, 15, gry, r=4)
    p.tube("M127,%s V104 C127,122 112,126 98,128 C86,130 82,140 82,152 V192 C82,200 88,203 98,203 H140" % f(yc(126) + 6), bar, 6, width=1.5)
    # the chair: a padded backrest leaning back a little, the seat cushion
    body(p, [(86, 134, 0), (104, 132, 0), (110, 192, 0), (92, 194, 0)], seat, t=.3)
    p.path(poly([(92, 140), (98, 139), (102, 186), (96, 187)]), "#ffffff", line=False, opacity=.3)
    body(p, [(96, 184, 0), (168, 178, 0), (170, 194, 0), (98, 200, 0)], seat, t=.3)
    p.path(poly([(100, 187), (162, 182), (162, 185), (100, 190)]), "#ffffff", line=False, opacity=.35)

    # the safety bar: hinged on the hanger, down in front of the seat to the footrest
    p.tube("M127,110 L178,128 V212 L168,218", bar, 4.5, width=1.4)
    rect(p, 150, 214, 40, 7, gry, r=2, width=1.5)


@R("handcar", "Handcar")
def handcar(p):
    wood, iron, red = "#a8743e", "#3a3c40", "#b8322a"
    track_bed(p)
    for x in (72, 184): rail_wheel(p, x, RY - 15, 15, "spoked", red, spokes=8)
    rect(p, 40, 192, 176, 10, iron, r=2)
    for x in (72, 184): rect(p, x - 6, 190, 12, 14, shade(iron, .2), r=2, width=1.5)
    # the gear and crank driving the rear axle, the walking beam on its pillar
    p.circle(108, 176, 16, "#6b6e73", width=2)
    p.path(circles_d([(108 + 16 * math.cos(2 * math.pi * i / 16), 176 + 16 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 2.6), "#6b6e73", width=1.2)
    p.circle(108, 176, 4, iron, width=1.5)
    p.path(poly([(118, 186), (124, 112), (132, 112), (138, 186)]), iron, width=2)
    rods(p, [(116, 172), (110, 130)], "#8d949c", 4)
    # the deck
    d = rect(p, 30, 184, 196, 10, wood, r=2)
    with p.clip(d): p.stroke("M30,189 H226", shade(wood, -.3), 1)
    # the seesaw beam, its T handles at each end
    with p.group("rotate(-12 128 112)"):
        rect(p, 58, 107, 140, 10, wood, r=4)
        p.tube("M58,100 V124", wood, 6, width=1.5)
        p.tube("M198,100 V124", wood, 6, width=1.5)
    p.circle(128, 112, 6, "#8d949c", width=1.8)
    rail(p)


# ======================================================================================================================
# aircraft parts: fixed-wing aircraft fly facing right, seen a little from below and the near side, so the near wing
# reaches down-and-back from the fuselage and the far wing's tip shows above it
# ======================================================================================================================
SKY_GLASS = "#3d5568"


def wing(p, rx, ry, chord, dx, dy, tip_chord, col, t=.25, line=True):
    """a wing (or tailplane) from its root's leading edge (rx, ry), root chord `chord` back along -x, to a tip offset
    (dx, dy) with chord tip_chord"""
    pts = [(rx - chord, ry, 0), (rx, ry, 0), (rx + dx, ry + dy), (rx + dx - tip_chord, ry + dy)]
    return p.path(vsmooth(pts, t=t), col, line)


def head(p, x, y, r=7, helmet="#6b4a2e", goggles=True, skin="#e8b48a"):
    """a pilot's head in a leather helmet, facing right"""
    p.circle(x, y, r, skin, width=1.8)
    p.path(vsmooth([(x - r - 1, y + 2, 0), (x - r, y - r * .5), (x - r * .3, y - r - 1), (x + r * .5, y - r * .8), (x + r * .9, y - r * .2, 0),
                    (x - r * .1, y - r * .1), (x - r * .4, y + r * .9, 0)], t=.6), helmet, width=1.6)
    if goggles: rect(p, x + r * .1, y - r * .45, r * .9, r * .55, "#9fc0d4", r=1.5, width=1.3)


def wood_prop(p, cx, cy, L, col="#9a6232", w=7):
    """a still wooden propeller seen side-on: a long slim blade up and down from the hub"""
    p.path(vsmooth([(cx, cy - L), (cx + w * .6, cy - L * .6), (cx + w * .4, cy + L * .6), (cx, cy + L), (cx - w * .5, cy + L * .55),
                    (cx - w * .5, cy - L * .55)], t=.7), col, width=1.6)
    p.circle(cx + 1, cy, 4, shade(col, -.2), width=1.4)


def person(p, x, y, s=1.0, suit="#c0392b", skin="#e8b48a", helmet="#f2f2f0", arms_up=False, legs=True):
    """a small standing / hanging figure with its head at (x, y)"""
    P = lambda u, v: (x + u * s, y + v * s)
    if legs:
        for u, c in ((-4, shade(suit, -.25)), (4, suit)):
            p.tube("M%s,%s L%s,%s" % (*map(f, P(u, 24)), *map(f, P(u * 1.2, 50))), c, 7 * s, width=1.5)
    if arms_up:
        for u, c in ((-8, shade(suit, -.25)), (8, suit)):
            p.tube("M%s,%s L%s,%s" % (*map(f, P(u * .6, 12)), *map(f, P(u * 1.4, -10))), c, 5.5 * s, width=1.4)
    p.path(rrect_d(*P(-9, 8), 18 * s, 22 * s, 7 * s), suit, width=1.8)
    p.circle(*P(0, 0), 7.5 * s, skin, width=1.8)
    p.path(vsmooth([P(-8, 2), P(-7, -6), P(0, -9), P(7, -6), P(8, 2), P(0, -3)], t=.7), helmet, width=1.6)


# ======================================================================================================================
# lighter than air, unpowered flight
# ======================================================================================================================
@AS("hot-air-balloon", "Hot-air balloon", word="balloon")
def hot_air_balloon(p):
    prof = [(12, 0), (18, 44), (30, 70), (52, 88), (80, 94), (106, 88), (132, 70), (154, 46), (170, 30)]   # (y, half width)
    cx = 128
    pts = [(cx, prof[0][0])] + [(cx + w, y) for y, w in prof[1:-1]] + [(cx + prof[-1][1], prof[-1][0], 0), (cx - prof[-1][1], prof[-1][0], 0)] + \
          [(cx - w, y) for y, w in prof[-2:0:-1]]
    p.shadow(128, 70, y=G, h=5, opacity=.12)
    # the ropes and the burner frame down to the basket
    p.stroke("M%s,170 L112,198 M%s,170 L144,198 M128,170 V190" % (f(cx - 30), f(cx + 30)), "#5a4a3a", 1.6)
    rect(p, 118, 182, 20, 9, "#6b6e73", r=2, width=1.5)
    d = p.path(smooth(pts, t=.9), "#d63a3a")
    cols = ["#d63a3a", "#f2c21b", "#2f6db5", "#f2c21b"]
    with p.clip(d):
        ks = [-1, -.72, -.42, -.14, .14, .42, .72, 1]
        for i in range(len(ks) - 1):
            a, b = ks[i], ks[i + 1]
            left = [(cx + a * w * 1.04, y) for y, w in prof]
            right = [(cx + b * w * 1.04, y) for y, w in prof][::-1]
            p.path(smooth(left + right, t=.6), cols[i % 4], line=False)
        p.stroke("".join(smooth([(cx + k * w * 1.04, y) for y, w in prof], closed=False) + " " for k in ks[1:-1]), "#000000", 1.4, .2)
        p.path(rrect_d(0, 140, 256, 12), "#f4efe2", line=False)
        p.stroke("M0,140 H256 M0,152 H256", outline("#d63a3a"), 1.6)
        p.path(smooth([(cx - 70, 40), (cx - 50, 22), (cx - 36, 30), (cx - 56, 60)]), "#ffffff", line=False, opacity=.35)
    p.path(smooth(pts, t=.9), "none", line=outline("#d63a3a"))
    rect(p, cx - 32, 166, 64, 7, "#8b5a32", r=3, width=1.8)                                # the skirt ring
    # the wicker basket
    bk = rect(p, 108, 196, 40, 28, "#b98a52", r=3)
    with p.clip(bk):
        p.stroke("".join("M%s,196 V224 " % f(x) for x in range(112, 148, 5)), shade("#b98a52", -.25), 1.2)
        p.stroke("M108,206 H148 M108,215 H148", shade("#b98a52", -.3), 1.2)
    rect(p, 106, 194, 44, 6, "#7a5030", r=3, width=1.6)


@AS("zeppelin", "Zeppelin", word="airship")
def zeppelin(p):
    slv, dk = "#c9ced4", "#5a5e64"
    und = shade(slv, -.22)
    # the swept fins at the stern: top and lower ones behind the hull's edge
    p.path(poly([(28, 120), (80, 108), (54, 82), (26, 84)]), slv, width=2)
    p.path(poly([(28, 136), (80, 148), (54, 172), (26, 170)]), und, width=2)
    # the hull: a round bow and a long stern cone tapering to a point
    hull = [(8, 128, 0), (40, 116), (90, 100), (150, 96), (206, 99), (236, 110), (248, 128), (236, 146), (206, 157), (150, 160), (90, 156), (40, 140)]
    d = p.path(smooth(hull, t=.8), slv)
    with p.clip(d):
        p.stroke("".join("M%s,90 V170 " % f(x) for x in range(40, 250, 22)), shade(slv, -.18), 1.4)
        p.stroke("M0,128 C80,108 180,106 256,116 M0,128 C80,150 180,150 256,140", shade(slv, -.18), 1.4)
        p.path(smooth([(20, 134), (120, 156), (250, 140), (256, 180), (0, 180)]), und, line=False, opacity=.6)
        p.path(smooth([(60, 108), (150, 100), (230, 108), (150, 106)]), "#ffffff", line=False, opacity=.5)
    p.path(smooth(hull, t=.8), "none", line=outline(slv))
    # the near horizontal fin, seen a little from below
    p.path(poly([(24, 130), (80, 132), (56, 150), (18, 148)]), und, width=2)
    p.stroke("M20,147 L54,149", dk, 1.6)
    # the control gondola under the bow, an engine car hung further aft with its pusher propeller
    body(p, [(164, 158, 0), (210, 154, 0), (216, 162), (206, 176), (168, 176), (160, 166)], "#e8e2d2", t=.4)
    p.path("".join(rrect_d(x, 162, 7, 8, 2) for x in (170, 181, 192, 202)), SKY_GLASS, width=1.3)
    p.stroke("M124,159 L126,170 M136,160 L136,170", dk, 2)
    body(p, [(116, 174), (122, 168), (138, 168), (144, 174), (138, 180), (122, 180)], "#e8e2d2", t=.6)
    prop_disc(p, 112, 174, 10, spinner="#b8bec5")


@AS("glider", "Glider", word="glider")
def glider(p):
    wht, red = "#f4f4f0", "#d63a3a"
    # the long, thin wings: the far one rising behind, the near one reaching towards us
    wing(p, 136, 112, 18, 62, -96, 8, shade(wht, -.18))
    fus = [(24, 98, 0), (40, 102), (110, 108), (150, 104), (196, 104), (226, 110), (242, 120), (228, 130), (190, 136), (150, 134), (110, 120), (40, 110),
           (24, 106, 0)]
    d = body(p, fus, wht, t=.7)
    with p.clip(d): p.path(smooth([(100, 128), (200, 134), (250, 124), (250, 150), (100, 150)]), shade(wht, -.12), line=False)
    p.path(vsmooth([(24, 100, 0), (20, 58, 0), (30, 56, 0), (46, 100, 0)], t=0), wht)           # the fin
    p.path(vsmooth([(12, 56, 0), (44, 56, 0), (44, 62, 0), (12, 62, 0)], t=0), wht, width=2)

    glass(p, [(186, 104), (210, 100), (230, 110), (214, 114, 0), (186, 112, 0)], col=SKY_GLASS, t=.6, width=2)
    nw = wing(p, 132, 116, 18, -76, 112, 8, wht)
    with p.clip(nw):
        p.path(poly([(40, 204), (90, 204), (90, 240), (40, 240)]), red, line=False)



@AS("hang-glider", "Hang glider")
def hang_glider(p):
    sail, sail2, tube_c = "#f08a24", "#2f6db5", "#8a8f96"
    # the delta sail seen from below and the side: nose to the right, the two wing tips swept back
    p.path(vsmooth([(214, 84, 0), (40, 46, 0), (60, 76), (88, 92, 0)], t=.6), shade(sail, -.25))   # far half
    near = body(p, [(214, 84, 0), (88, 92, 0), (70, 110), (24, 140, 0)], sail, t=.6)
    with p.clip(near): p.path(poly([(214, 84), (24, 140), (60, 160), (214, 96)]), sail2, line=False)
    p.tube("M216,84 L90,96", tube_c, 4, width=1.4)                                           # the keel
    # the A-frame control bar hanging under the keel, the pilot prone in a harness
    p.tube("M150,92 L120,176 H176 Z", tube_c, 3.5, width=1.2)
    p.stroke("M146,92 L126,150", "#5a5e64", 1.6)
    hp = body(p, [(70, 150), (90, 140), (150, 142), (158, 152), (150, 162), (90, 162)], "#2f3a4a", t=.6)   # the harness cocoon
    p.tube("M150,148 L170,176", "#c0392b", 5, width=1.4)                                     # arm to the bar
    head(p, 162, 146, 7, helmet="#f2c21b", goggles=False)


@AS("paraglider", "Paraglider", word="parachute")
def paraglider(p):
    c1, c2 = "#2f9e6a", "#f2c21b"
    # the ram-air wing: an arched band of cells seen from the front and a little below
    top = [(24, 96), (52, 56), (100, 36), (156, 36), (204, 56), (232, 96)]
    bot = [(214, 104), (190, 74), (150, 60), (106, 60), (66, 74), (42, 104)]
    d = p.path(smooth(top + bot, t=.8), c1)
    with p.clip(d):
        for k in range(0, 12, 2):
            a0, a1 = math.pi * (1 - k / 12), math.pi * (1 - (k + 1) / 12)
            p.path(poly([(128 + 120 * math.cos(a0), 110 - 90 * math.sin(a0)), (128, 110), (128 + 120 * math.cos(a1), 110 - 90 * math.sin(a1))]),
                   c2, line=False)
        p.path(smooth(bot + [(30, 120), (226, 120)], t=.5), shade(c1, -.35), line=False, opacity=.5)
    p.path(smooth(top + bot, t=.8), "none", line=outline(c1))
    # the lines gathering to the risers, the pilot sitting in the harness
    xs = [46, 70, 100, 128, 156, 186, 210]
    p.stroke("".join("M%s,%s L%s,164 " % (f(x), f(100 if x in (46, 210) else (78 if x in (70, 186) else 62)), f(120 if x < 128 else 136)) for x in xs),
             "#5a5e64", 1)
    # the pilot sitting in the harness: the pod seat, legs stretched forward, hands on the brake lines
    p.tube("M128,200 L152,202 L158,222", "#2f3a4a", 8, width=1.5)
    body(p, [(108, 180, 0), (120, 178, 0), (134, 204, 0), (112, 208, 0)], "#3a3c40", t=.4)
    person(p, 126, 170, .85, suit="#d63a3a", helmet="#f2f2f0", legs=False)
    p.path(rrect_d(110, 200, 30, 6, 2), "#3a3c40", width=1.4)

    p.tube("M120,180 L114,164 M136,180 L142,164", "#d63a3a", 4.5, width=1.3)


@AS("parachute", "Parachute", word="parachute")
def parachute(p):
    c1, c2 = "#e8e6df", "#d63a3a"
    # the round canopy: a dome with coloured gores and a scalloped rim
    rim = [(26, 96)]
    for i in range(8):
        x0, x1 = 26 + i * 25.5, 26 + (i + 1) * 25.5
        rim += [((x0 + x1) / 2, 104), (x1, 96, 0)]
    dome = [(26, 96, 0)] + [(128 + 102 * math.cos(a), 96 - 76 * math.sin(a)) for a in (math.pi * k / 10 for k in range(9, 0, -1))] + [(230, 96, 0)]
    d = p.path(vsmooth(dome + rim[::-1][1:-1], t=.8), c1)
    with p.clip(d):
        for i in range(0, 8, 2):
            x0, x1 = 26 + i * 25.5, 26 + (i + 1) * 25.5
            p.path(poly([(128, 10), (x0, 110), (x1, 110)]), c2, line=False)
        p.path(smooth([(40, 70), (70, 40), (100, 30), (80, 50), (56, 80)]), "#ffffff", line=False, opacity=.35)
    p.path(vsmooth(dome + rim[::-1][1:-1], t=.8), "none", line=outline(c2))
    # the shroud lines to the risers, the parachutist hanging below
    p.stroke("".join("M%s,%s L%s,176 " % (f(26 + i * 25.5), 96, f(120 if i < 4 else 136)) for i in range(9)), "#5a5e64", 1.1)
    person(p, 128, 184, .9, suit="#3a6a3a", helmet="#3a3c40", arms_up=True)


@AS("ornithopter", "Flying machine (ornithopter)")
def ornithopter(p):
    wood, cloth = "#9a6232", "#e8d9b0"
    # two bat-like wings spread from a central mast, wooden ribs under the cloth, a scalloped trailing edge
    for s in (-1, 1):
        X = lambda u: 128 + s * u
        pts = [(X(8), 92, 0), (X(60), 46), (X(118), 30, 0), (X(104), 70), (X(112), 96, 0), (X(90), 92), (X(80), 116, 0), (X(58), 108), (X(46), 130, 0),
               (X(30), 116), (X(14), 128, 0)]
        d = p.path(vsmooth(pts, t=.6), cloth if s > 0 else shade(cloth, -.08))
        with p.clip(d):
            p.stroke("".join("M%s,96 L%s,%s " % (f(X(10)), f(X(u)), f(v)) for u, v in ((118, 30), (112, 96), (80, 116), (46, 130), (14, 128))), wood, 3)
        p.path(vsmooth(pts, t=.6), "none", line=outline(cloth))
        p.tube("M%s,92 C%s,52 %s,40 %s,30" % (f(X(8)), f(X(40)), f(X(80)), f(X(118))), wood, 4, width=1.2)
    # the boat-shaped frame below with the pilot's board, the mast, ropes and pulleys
    p.tube("M128,84 V176", wood, 6, width=1.5)
    p.stroke("M128,100 L64,150 M128,100 L192,150", "#6b5a44", 1.4)
    fr = body(p, [(54, 150, 0), (202, 150, 0), (190, 176), (66, 176)], wood, t=.5)
    with p.clip(fr): p.stroke("M54,158 H202 M54,166 H202", shade(wood, -.3), 1.2)
    for x in (80, 176): p.circle(x, 150, 6, shade(wood, .2), width=1.5)
    rect(p, 98, 176, 60, 8, shade(wood, -.15), r=2, width=1.6)
    p.tube("M100,184 L84,214 M156,184 L172,214", wood, 4, width=1.2)
    p.shadow(128, 120, y=G - 4, h=5, opacity=.1)


# ======================================================================================================================
# early aircraft
# ======================================================================================================================
def biplane_wing(p, cx, y, chord, sdx, sdy, col, edge=None):
    """a straight wing seen a little from below-side: a parallelogram centred on (cx, y), chord along x, the span
    running from the far tip (+sdx, +sdy) to the near tip (-sdx, -sdy)"""
    pts = [(cx + chord / 2 + sdx, y + sdy, 0), (cx + chord / 2 - sdx, y - sdy, 0), (cx - chord / 2 - sdx, y - sdy, 0), (cx - chord / 2 + sdx, y + sdy, 0)]
    d = p.path(vsmooth(pts, t=0), col)
    with p.clip(d):
        p.stroke("".join("M%s,%s L%s,%s " % (f(cx - chord / 2 + k * chord / 6 + sdx), f(y + sdy), f(cx - chord / 2 + k * chord / 6 - sdx), f(y - sdy))
                         for k in range(1, 6)), shade(col, -.12), 1.2)
        p.path(poly([(cx + chord / 2 + sdx, y + sdy), (cx + chord / 2 - sdx, y - sdy), (cx + chord / 2 - sdx - 8, y - sdy), (cx + chord / 2 + sdx - 8, y + sdy)]),
               edge or shade(col, .2), line=False)
    return pts


@AS("early-flyer", "Early flyer (1903)", word="plane")
def early_flyer(p):
    p.shadow(130, 170, y=G - 6, h=5, opacity=.1)
    cloth, wood = "#eadfc4", "#9a6232"
    with p.group("translate(120 120) scale(1.08) translate(-128 -120)"):
        sdx, sdy = 40, -14                       # the half-span seen in perspective: far tips up-right, near tips down-left
        # twin rudders at the back, the canard elevator out front on its outriggers
        for dx in (0, 10):
            p.path(rrect_d(20 + dx, 92 - dx * .7, 10, 56, 2), cloth if dx else shade(cloth, -.15), width=1.8)
        p.stroke("M30,120 L70,112 M30,124 L70,140", wood, 2)
        up = biplane_wing(p, 116, 98, 96, sdx, sdy, cloth)
        p.stroke("M164,140 L214,118 M164,112 L214,118", wood, 2)
        for y in (112, 126): biplane_wing(p, 220, y, 22, 14, -10, cloth)
        # the two pusher propellers behind the wings
        for x, y in ((56, 102), (72, 140)): ellipse(p, x, y, 4, 22, "#dfe6ec", line="#9aa3ab", width=1.2, opacity=.6)
        # the lower wing, struts between the wings, the pilot lying on it, the engine
        lo = biplane_wing(p, 116, 146, 96, sdx, sdy, cloth)
        for k in (.15, .5, .85):
            for side in (1, -1):
                x = 116 + (k - .5) * 90 + side * sdx * .7
                dy = side * sdy * .7
                p.stroke("M%s,%s L%s,%s" % (f(x), f(98 + dy), f(x), f(146 + dy)), wood, 2)
        rect(p, 108, 130, 16, 12, "#4a4d52", r=2, width=1.5)
        body(p, [(118, 142), (132, 138), (150, 140), (150, 146), (118, 148)], "#3a3532", t=.6)
        head(p, 152, 138, 5.5, helmet="#3a3532", goggles=False)
        p.stroke("M80,170 H190 M96,150 L100,170 M170,150 L166,170", wood, 2.4)                  # the skids


@AS("biplane", "Biplane", word="plane")
def biplane(p):
    yel, red = "#f2b632", "#c0392b"
    sdx, sdy = 12, -9
    # the fuselage, tail, cockpit, engine cowling and propeller
    p.path(poly([(30, 106), (60, 112), (52, 120), (18, 122)]), shade(yel, -.2), width=2)         # far tailplane
    fus = [(24, 112, 0), (60, 112), (150, 104), (200, 106, 0), (210, 108), (210, 136), (200, 138, 0), (150, 140), (60, 130), (24, 124, 0)]
    d = body(p, fus, yel, t=.5)
    with p.clip(d):
        p.path(rrect_d(0, 120, 256, 5), red, line=False)
        p.path(rrect_d(0, 130, 256, 16), shade(yel, -.15), line=False)
    p.path(vsmooth([(22, 114, 0), (18, 78), (32, 76), (48, 112, 0)], t=.5), red)                # the fin and rudder
    # the top wing on its cabane struts above the cockpit
    p.stroke("M150,%s L154,106 M170,%s L170,106" % (82 - sdy, 82 - sdy), "#6b4a2e", 2.6)
    biplane_wing(p, 140, 76, 76, sdx, sdy, yel)
    rect(p, 198, 104, 22, 36, red, r=8)                                                      # the cowling
    prop_disc(p, 226, 122, 34, spinner="#c9ced4")
    head(p, 116, 98, 7)
    p.path(poly([(124, 104), (130, 92), (134, 104)]), "#bcd3de", width=1.4)                   # windscreen
    # the lower wing, the interplane struts and bracing wires, the near tailplane
    biplane_wing(p, 146, 142, 76, sdx, sdy, yel)
    p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(112 - sdx), f(84 - sdy), f(178 - sdx), f(138 - sdy), f(178 - sdx), f(84 - sdy), f(112 - sdx), f(138 - sdy)),
             "#5a5e64", 1.2)
    for x in (112, 170):
        p.tube("M%s,%s L%s,%s" % (f(x - sdx), f(80 - sdy), f(x + 6 - sdx), f(142 - sdy)), "#6b4a2e", 3.5, width=1.2)
    p.path(poly([(30, 118), (60, 120), (46, 140), (14, 144)]), yel, width=2)                     # near tailplane
    # the fixed undercarriage with spoked wheels
    p.stroke("M176,148 L184,176 M198,146 L186,176", "#5a5e64", 3)
    wheel(p, 186, 180, 14, "wire", spokes=12)


@AS("early-monoplane", "Early monoplane", word="plane")
def early_monoplane(p):
    cloth, wood = "#eadfc4", "#9a6232"
    wing(p, 168, 98, 44, 26, -44, 34, shade(cloth, -.18))                                   # the far wing up behind
    # the open wooden lattice of the rear fuselage, the covered front
    p.stroke("M30,98 L130,98 M30,116 L130,126 M30,98 L30,116", wood, 2.4)
    p.stroke("".join("M%s,%s L%s,%s " % (f(x), 98, f(x + 20), f(116 + (x + 20 - 30) * .1)) for x in range(30, 130, 20)), "#8a8f96", 1)
    p.stroke("".join("M%s,98 L%s,%s " % (f(x), f(x), f(116 + (x - 30) * .1)) for x in range(50, 131, 20)), wood, 1.8)
    p.path(poly([(12, 96), (36, 98), (40, 112), (16, 116)]), cloth, width=2)                   # tailplane
    p.path(vsmooth([(20, 100, 0), (16, 74), (30, 70), (36, 100, 0)], t=.5), cloth)            # rudder
    fus = [(124, 96, 0), (196, 94), (210, 98, 0), (210, 130, 0), (196, 134), (124, 128, 0)]
    body(p, fus, cloth, t=.4)
    head(p, 150, 88, 7)
    # the pylon and its bracing wires, the wing, the rotary engine and the wooden propeller
    p.stroke("M168,92 L168,64 M168,64 L120,130 M168,64 L206,126 M168,134 L120,130 M168,134 L206,126", "#5a5e64", 1.2)
    p.tube("M168,94 V62", wood, 3, width=1)
    wing(p, 192, 104, 44, -40, 52, 34, cloth)
    p.circle(214, 114, 14, "#8a8f96", width=2)
    p.path(circles_d([(214 + 9 * math.cos(a), 114 + 9 * math.sin(a)) for a in (2 * math.pi * k / 7 for k in range(7))], 3), "#5a5e64", line=False)
    wood_prop(p, 226, 114, 46, wood)
    # the undercarriage frame with its wheels
    p.stroke("M180,130 L176,168 M204,130 L194,168 M176,168 H200", wood, 3)
    wheel(p, 186, 176, 14, "wire", spokes=12)
    p.shadow(140, 120, y=G - 4, h=5, opacity=.1)


@AS("seaplane", "Seaplane", word="plane")
def seaplane(p):
    red, wht, wat = "#c8302c", "#f2f1ec", "#4f9fd0"
    # the water and the float's ripples
    wd = rect(p, -4, 200, 264, 60, wat, r=0, line=False)
    p.stroke("M10,214 h30 M70,222 h40 M150,216 h34 M200,226 h40 M30,234 h36 M120,236 h50", "#ffffff", 2, .6)
    # the far float, the near wing's far partner, the fuselage
    body(p, [(80, 186), (196, 184), (222, 188), (214, 196), (84, 196)], shade(wht, -.25), t=.3)
    wing(p, 166, 124, 44, -16, -34, 30, shade(wht, -.18))
    p.path(poly([(30, 112), (58, 116), (46, 122), (16, 122)]), shade(red, -.2), width=2)
    fus = [(24, 110, 0), (70, 112), (150, 106), (206, 106, 0), (216, 110), (216, 136), (206, 140, 0), (150, 140), (70, 128), (24, 120, 0)]
    d = body(p, fus, red, t=.5)
    with p.clip(d): p.path(rrect_d(0, 120, 256, 4), wht, line=False)
    p.path(vsmooth([(22, 112, 0), (18, 80), (32, 78), (46, 112, 0)], t=.5), red)
    glass(p, [(146, 106, 0), (158, 92), (184, 92), (192, 106, 0)], col="#9fc0d4", t=.3, width=2)
    rect(p, 204, 106, 16, 34, "#3a3c40", r=6)
    prop_disc(p, 224, 123, 30)
    # struts down to the near float
    p.stroke("M120,136 L112,188 M178,138 L184,188 M120,136 L184,188", "#5a5e64", 3)
    fl = body(p, [(70, 186, 0), (150, 184), (206, 184), (236, 188), (226, 198), (150, 202), (126, 202, 0), (122, 196, 0), (76, 196)], wht, t=.35)
    with p.clip(fl): p.path(rrect_d(0, 196, 256, 10), red, line=False)
    nw = wing(p, 170, 132, 44, -30, 38, 30, red)
    with p.clip(nw): p.path(rrect_d(0, 160, 256, 20), wht, line=False)
    p.path(poly([(30, 118), (58, 120), (44, 134), (12, 136)]), red, width=2)
    p.stroke("M90,204 C110,208 150,208 230,202", "#ffffff", 2, .8)


@AS("propeller-airliner", "Propeller airliner", word="plane")
def propeller_airliner(p):
    slv, blu, wht = "#d0d4d8", "#2f5d8a", "#f4f4f2"
    # the far wing with its two engines, the far tailplane
    wing(p, 150, 118, 40, -16, -32, 20, shade(slv, -.2))
    wing(p, 44, 112, 22, -6, -22, 12, shade(slv, -.2))
    # the curved 'dolphin' fuselage
    fus = [(16, 110, 0), (40, 108), (100, 100), (170, 98), (214, 102), (238, 110), (248, 120), (240, 128), (210, 134), (150, 136), (80, 132), (30, 120)]
    d = body(p, fus, slv, t=.7)
    with p.clip(d):
        p.path(smooth([(0, 90), (260, 90), (260, 112), (180, 108), (100, 110), (0, 114)]), wht, line=False)
        p.path(smooth([(0, 114), (100, 110), (180, 108), (260, 112), (260, 118), (180, 115), (100, 117), (0, 120)]), blu, line=False)
        p.path(smooth([(0, 132), (100, 130), (200, 130), (260, 124), (260, 150), (0, 150)]), shade(slv, -.15), line=False)
    p.path(circles_d([(x, 112 - (x - 150) * .02) for x in range(62, 216, 12)], 3), SKY_GLASS, width=1)
    glass(p, [(222, 106), (234, 108), (238, 114, 0), (224, 114, 0)], col=SKY_GLASS, t=.4, width=1.6, glint=False)
    # the triple tail: three fins on the tailplane
    for x, y, c in ((44, 100, shade(slv, -.22)), (30, 106, shade(slv, -.1)), (16, 116, slv)):
        p.path(vsmooth([(x - 8, y + 4, 0), (x - 10, y - 20), (x - 4, y - 32), (x + 4, y - 30), (x + 8, y + 4, 0)], t=.6), c, width=2.2)

    # the near wing with its two engines and propellers
    wing(p, 158, 128, 44, -44, 44, 20, slv)
    for t in (.3, .72):
        x, y = 158 - 44 * t, 128 + 44 * t
        body(p, [(x - 30, y + 2), (x - 8, y - 6), (x + 12, y - 6), (x + 18, y), (x + 12, y + 6), (x - 8, y + 8)], slv, t=.6)
        p.stroke("M%s,%s h14" % (f(x - 4), f(y - 2)), "#ffffff", 1.6, .6)
        prop_disc(p, x + 18, y, 18, spinner="#e8e8e4")
    wing(p, 46, 120, 22, -14, 24, 12, slv)


def jet_engine(p, x, y, L, h, col, inlet="#3a3c40"):
    """a podded jet engine side-on with its intake at the right end x"""
    body(p, [(x - L, y - h * .3, 0), (x - L * .7, y - h / 2), (x, y - h / 2, 0), (x, y + h / 2, 0), (x - L * .7, y + h / 2), (x - L, y + h * .3, 0)], col, t=.4)
    rect(p, x - 4, y - h / 2 + 2, 7, h - 4, inlet, r=3, width=1.5)
    rect(p, x - L - 6, y - h * .25, 7, h * .5, "#4a4d52", r=2, width=1.4)
    p.stroke("M%s,%s H%s" % (f(x - L * .7), f(y - h * .25), f(x - 6)), "#ffffff", 2, .5)


@AS("airliner", "Jet airliner", "items/modern/air/airliner", "jet")
def airliner(p):
    wht, teal = "#f4f4f2", "#1f7a8c"
    with p.group("translate(0 10)"):
        fus = [(12, 108, 0), (40, 106), (120, 102), (210, 102), (236, 108), (250, 120), (242, 130), (214, 136), (120, 136), (60, 132), (24, 118)]
        wing(p, 150, 120, 40, -24, -32, 12, shade(wht, -.2))                                   # the far wing
        wing(p, 40, 112, 20, -6, -20, 10, shade(wht, -.2))
        d = body(p, fus, wht, t=.7)
        with p.clip(d):
            p.path(rrect_d(0, 126, 256, 20), shade(wht, -.1), line=False)
            p.path(rrect_d(0, 123, 256, 3), teal, line=False)
        p.path(vsmooth([(16, 110, 0), (8, 58), (24, 56), (54, 106, 0)], t=.3), teal)           # the swept fin
        portholes(p, 56, 204, 114, 7, 14, w=5)
        rect(p, 194, 106, 7, 18, shade(wht, -.12), r=2, width=1.4)                              # front door
        glass(p, [(222, 106), (236, 110), (240, 116, 0), (224, 116, 0)], col=SKY_GLASS, t=.4, width=1.6, glint=False)
        # the near wing with its winglet and engine, the near tailplane
        wing(p, 160, 128, 48, -50, 46, 12, wht)
        p.path(poly([(98, 174), (112, 174), (98, 156)]), teal, width=1.8)                      # the winglet
        p.stroke("M138,140 L146,132", "#8a8f96", 5)
        jet_engine(p, 156, 150, 40, 20, "#d9dde2")
        wing(p, 44, 122, 22, -16, 20, 10, wht)


@AS("jumbo-jet", "Jumbo jet", word="jet")
def jumbo_jet(p):
    wht, blu = "#f4f4f2", "#2a4a8a"
    with p.group("translate(128 128) scale(.95) translate(-128 -128)"):
        wing(p, 140, 118, 44, -22, -34, 12, shade(wht, -.2))
        wing(p, 36, 110, 20, -6, -20, 10, shade(wht, -.2))
        # the long fuselage with the hump of the upper deck over the front
        fus = [(8, 108, 0), (36, 104), (110, 100), (160, 98), (186, 86), (214, 82), (234, 92), (248, 110), (250, 122), (240, 132), (210, 138),
               (110, 138), (50, 132), (20, 118)]
        d = body(p, fus, wht, t=.7)
        with p.clip(d):
            p.path(rrect_d(0, 126, 256, 20), shade(wht, -.1), line=False)
            p.path(rrect_d(0, 122, 256, 4), blu, line=False)
        p.path(vsmooth([(12, 108, 0), (4, 50), (22, 48), (52, 102, 0)], t=.3), blu)
        portholes(p, 46, 236, 112, 6, 20, w=4.5)
        portholes(p, 190, 222, 94, 6, 4, w=4.5)
        glass(p, [(226, 90), (236, 94), (240, 100, 0), (228, 100, 0)], col=SKY_GLASS, t=.4, width=1.5, glint=False)
        # the near wing: two engines hanging under it
        wing(p, 156, 130, 54, -60, 54, 12, wht)
        for t, L in ((.25, 36), (.66, 32)):
            x, y = 156 - 60 * t + 2, 130 + 54 * t + 12
            p.stroke("M%s,%s L%s,%s" % (f(x - 16), f(y - 6), f(x - 10), f(y - 14)), "#8a8f96", 5)
            jet_engine(p, x, y, L, 18, "#d9dde2")
        wing(p, 40, 120, 22, -16, 22, 10, wht)


@AS("supersonic-jet", "Supersonic airliner", word="jet")
def supersonic_jet(p):
    wht = "#f4f4f2"
    with p.group("translate(0 10)"):
        p.path(vsmooth([(70, 112, 0), (176, 112, 0), (120, 98), (76, 90, 0)], t=.5), shade(wht, -.22))   # the far half of the delta
        # the needle fuselage with the drooped nose, the tall fin
        fus = [(8, 112, 0), (40, 108), (120, 106), (200, 106), (226, 109), (240, 114), (252, 122, 0), (236, 120), (200, 122), (120, 124), (40, 122), (12, 118)]
        d = body(p, fus, wht, t=.6)
        with p.clip(d): p.path(rrect_d(0, 119, 256, 8), shade(wht, -.12), line=False)
        p.path(vsmooth([(14, 110, 0), (22, 56), (34, 56), (66, 108, 0)], t=.2), wht)
        portholes(p, 70, 206, 113, 4.5, 16, w=3.5)
        glass(p, [(218, 108), (228, 111), (232, 115, 0), (220, 114, 0)], col=SKY_GLASS, t=.4, width=1.4, glint=False)
        # the ogival delta wing towards us, the engine boxes under it
        dw = body(p, [(200, 122, 0), (150, 128), (100, 154), (76, 182, 0), (60, 184, 0), (52, 122, 0)], wht, t=.6)
        with p.clip(dw): p.path(poly([(40, 170), (110, 160), (110, 200), (40, 200)]), shade(wht, -.12), line=False)
        body(p, [(66, 128, 0), (116, 128, 0), (128, 142, 0), (66, 142, 0)], shade(wht, -.08), t=.2)   # the engine nacelle under the wing
        p.stroke("M70,135 H118", shade(wht, -.3), 1.2)
        rect(p, 58, 129, 9, 12, "#4a4d52", r=2, width=1.4)


@AS("light-plane", "Light aircraft", "items/modern/air/light-plane", "aircraft")
def light_plane(p):
    wht, blu = "#f4f4f2", "#1f6fb2"
    p.shadow(132, 220)
    # the high wing on top of the cabin, its strut; the tricycle gear standing on the ground
    gear_leg(p, 92, 170, 98, 216, 14)
    gear_leg(p, 200, 172, 204, 218, 12)
    with p.group("translate(0 34)"):
        fus = [(18, 112, 0), (60, 116), (110, 100), (190, 98), (214, 112), (222, 118), (222, 140), (190, 146), (110, 148), (60, 132), (20, 122, 0)]
        d = body(p, fus, wht, t=.5)
        with p.clip(d):
            p.path(smooth([(0, 126), (110, 132), (230, 126), (230, 132), (110, 138), (0, 130)]), blu, line=False)
            p.path(rrect_d(0, 140, 256, 20), shade(wht, -.1), line=False)
        p.path(vsmooth([(22, 114, 0), (16, 70), (34, 68), (56, 116, 0)], t=.4), wht)
        p.path(poly([(18, 116), (54, 118), (40, 126), (8, 126)]), wht, width=2)                   # tailplane
        with p.clip(p.path(vsmooth([(22, 114, 0), (16, 70), (34, 68), (56, 116, 0)], t=.4), "none", line=False)):
            p.path(rrect_d(0, 80, 80, 8), blu, line=False)
        glass(p, [(116, 104, 0), (144, 102, 0), (144, 126, 0), (120, 126, 0)], col=SKY_GLASS, t=.3)
        glass(p, [(150, 102, 0), (182, 102), (196, 120, 0), (150, 126, 0)], col=SKY_GLASS, t=.3)
        rect(p, 104, 88, 104, 11, wht, r=5)                                                       # the wing, seen edge-on
        p.stroke("M110,92 H204", blu, 2.4)
        p.tube("M150,99 L124,142", "#8a8f96", 3.5, width=1.2)                                     # strut
        prop_disc(p, 228, 128, 30)


@AS("wwii-fighter", "WWII fighter", word="fighter")
def wwii_fighter(p):
    grn, brn, und = "#5d6b3a", "#7a6a4a", "#a9b8bf"
    wing(p, 166, 118, 46, -18, -34, 24, shade(grn, -.25))                                    # far wing
    p.path(poly([(28, 110), (56, 112), (44, 120), (16, 118)]), shade(grn, -.2), width=2)
    fus = [(14, 112, 0), (60, 112), (130, 104), (196, 104), (214, 110), (220, 118), (214, 128), (196, 132), (130, 134), (60, 124), (16, 118, 0)]
    d = body(p, fus, grn, t=.6)
    with p.clip(d):
        p.path(smooth([(0, 122), (130, 128), (230, 122), (230, 150), (0, 150)]), und, line=False)
        p.path(smooth([(60, 104), (90, 110), (110, 104), (130, 112), (100, 120), (70, 116)]), brn, line=False)
        p.path(smooth([(150, 102), (176, 112), (200, 106), (190, 120), (160, 118)]), brn, line=False)
    p.path(vsmooth([(16, 114, 0), (14, 88), (24, 76), (40, 82), (50, 112, 0)], t=.6), grn)     # the rounded fin
    glass(p, [(124, 106, 0), (134, 94), (156, 92), (166, 104, 0)], col="#9fc0d4", t=.6, width=2)
    p.stroke("M140,94 V106 M152,92 V106", "#3a4a2a", 1.4)
    rect(p, 196, 104, 22, 28, "#3a3c40", r=8)
    prop_disc(p, 222, 118, 34, spinner=shade(grn, -.2))
    # the elliptical near wing, the radiator under it, the near tailplane
    ew = body(p, [(196, 124, 0), (186, 140), (166, 160), (146, 172), (132, 174), (128, 166), (134, 146), (140, 126, 0)], grn, t=.8)
    with p.clip(ew):
        p.path(smooth([(160, 136), (180, 140), (166, 160), (148, 156)]), brn, line=False)
    rect(p, 142, 140, 18, 7, "#4a4d52", r=3, width=1.4)
    p.path(poly([(34, 118), (60, 120), (44, 136), (18, 138)]), grn, width=2)


@AS("jet-fighter", "Jet fighter", word="jet")
def jet_fighter(p):
    gry = "#8a96a2"
    p.path(poly([(150, 112), (100, 112), (88, 92), (100, 92)]), shade(gry, -.25), width=2)    # far wing tip up behind
    fus = [(12, 110, 0), (60, 108), (150, 106), (196, 108), (230, 114), (252, 120, 0), (230, 124), (196, 128), (150, 132), (60, 130), (12, 128, 0)]
    d = body(p, fus, gry, t=.4)
    with p.clip(d): p.path(rrect_d(0, 124, 256, 12), shade(gry, -.15), line=False)
    p.path(vsmooth([(20, 110, 0), (6, 56, 0), (22, 56, 0), (62, 108, 0)], t=0), gry)       # the swept fin
    rect(p, 4, 112, 12, 16, "#4a4d52", r=3)                                                 # the nozzle
    glass(p, [(170, 108), (182, 96), (204, 98), (216, 110, 0)], col="#c9a94a", t=.6, width=2)   # the gold-tinted canopy
    body(p, [(140, 118), (166, 116, 0), (168, 132, 0), (140, 132)], shade(gry, -.35), t=.3)   # the intake
    # the swept near wing with a missile under the tip, the near tailplane
    nw = wing(p, 150, 128, 74, -62, 52, 16, gry)
    rect(p, 78, 178, 10, 4, "#5a5e64", r=1, width=1.2)
    rect(p, 66, 181, 34, 5, "#f2f1ec", r=2.5, width=1.4)
    p.path(poly([(66, 179), (72, 183.5), (66, 188)]), "#d63a3a", width=1)

    wing(p, 48, 126, 28, -24, 26, 10, gry)
    p.stroke("M200,112 L236,118", "#ffffff", 2, .5)


# ======================================================================================================================
# rotorcraft and small craft
# ======================================================================================================================
def tail_rotor(p, x, y, r=16, col="#3a3b40"):
    ellipse(p, x, y, r, r, "#dfe6ec", line="#9aa3ab", width=1.2, opacity=.45)
    p.path(rrect_d(x - 2, y - r + 2, 4, 2 * r - 4, 2), col, width=1)
    p.circle(x, y, 3.5, shade(col, .2), width=1.2)


@AS("helicopter", "Helicopter", "items/modern/air/helicopter", "helicopter")
def helicopter(p):
    yel, dk = "#f0b429", "#3a3c40"
    p.shadow(132, 150, opacity=.12)
    # the skids, the tail boom and fin, the cabin pod
    p.stroke("M118,172 L112,196 M188,172 L192,196", dk, 4)
    p.tube("M96,198 H206 C214,198 218,194 220,188", "#8a8f96", 5, width=1.4)
    tb = body(p, [(24, 118, 0), (110, 116), (122, 128), (110, 140), (28, 128, 0)], yel, t=.4)
    p.path(vsmooth([(20, 128, 0), (12, 94), (26, 92), (40, 126, 0)], t=.4), yel)
    p.path(poly([(48, 124), (66, 124), (58, 134), (40, 134)]), yel, width=2)
    tail_rotor(p, 22, 102)
    cab = body(p, [(100, 128), (112, 104), (150, 94), (196, 100), (222, 124), (224, 150), (206, 172), (130, 174), (104, 156)], yel, t=.8)
    with p.clip(cab):
        p.path(rrect_d(0, 156, 256, 30), shade(yel, -.18), line=False)
        p.path(rrect_d(0, 146, 256, 5), dk, line=False)
    glass(p, [(170, 104), (196, 106), (216, 126), (220, 146, 0), (176, 146, 0), (170, 126)], col="#9fc0d4", t=.6)
    glass(p, [(132, 112, 0), (160, 106, 0), (162, 140, 0), (132, 140, 0)], col="#9fc0d4", t=.3)
    rect(p, 128, 86, 46, 12, shade(yel, -.1), r=5, width=2)                                   # the engine cowling
    p.tube("M152,86 V72", dk, 6, width=1.4)
    rotor_blur(p, 140, 70, 110)



@AS("rescue-helicopter", "Rescue helicopter", word="rescue helicopter")
def rescue_helicopter(p):
    red, wht, dk = "#d63a3a", "#f2f1ec", "#3a3c40"
    # the wheels, the tail boom and fin, the big cabin
    p.stroke("M150,172 L150,196 M214,168 L216,192", dk, 4)
    wheel(p, 150, 198, 10, "hub"); wheel(p, 216, 196, 9, "hub")
    body(p, [(22, 112, 0), (100, 110), (110, 124), (100, 140), (26, 124, 0)], red, t=.4)
    p.path(vsmooth([(18, 122, 0), (12, 80), (28, 78), (44, 120, 0)], t=.4), red)
    tail_rotor(p, 22, 96, 18)
    cab = body(p, [(90, 112), (108, 98), (190, 94), (222, 106), (240, 132), (238, 156), (222, 176), (104, 178), (90, 160)], wht, t=.55)
    with p.clip(cab):
        p.path(rrect_d(0, 150, 256, 40), red, line=False)
        p.path(rrect_d(0, 144, 256, 5), "#f2c21b", line=False)
    glass(p, [(206, 108), (226, 116), (236, 134, 0), (206, 134, 0)], col="#9fc0d4", t=.4)
    # the open side door with the winch boom above it, its cable and hook
    rect(p, 140, 108, 40, 64, "#2b3036", r=3, width=2)
    rect(p, 120, 108, 20, 60, shade(wht, -.08), r=2, width=1.6)                              # the slid-back door
    p.path(rrect_d(124, 114, 12, 18, 2), "#9fc0d4", width=1.2)
    p.tube("M150,100 V90 H196", dk, 5, width=1.4)
    rect(p, 186, 86, 14, 12, "#8a8f96", r=3, width=1.5)
    p.stroke("M193,98 V214", dk, 1.6)
    p.path("M189,214 h8 v6 c0,6 -10,6 -10,0", "none", line=dk, width=2.4)
    rect(p, 110, 84, 80, 14, shade(wht, -.1), r=6, width=2)                                   # the engine housing
    p.circle(232, 170, 5, LAMP, width=1.5)                                                   # searchlight
    p.tube("M150,84 V70", dk, 6, width=1.4)
    rotor_blur(p, 140, 68, 108)


@AS("autogyro", "Autogyro")
def autogyro(p):
    blu, dk = "#2f5d8a", "#3a3c40"
    # the free-turning rotor on its mast, tilted back a little
    with p.group("rotate(-6 136 64)"):
        rotor_blur(p, 136, 64, 112, thick=4)
    p.stroke("M128,112 L136,68 M146,112 L136,68 M118,114 L136,68", dk, 3)
    # the tail, the fuselage with the open cockpit, the tractor propeller in front
    p.path(poly([(26, 112), (52, 114), (44, 122), (14, 122)]), shade(blu, -.2), width=2)
    fus = [(20, 114, 0), (60, 116), (120, 108), (190, 108), (208, 116), (210, 134), (190, 142), (120, 144), (60, 130), (22, 122, 0)]
    d = body(p, fus, blu, t=.5)
    with p.clip(d): p.path(rrect_d(0, 132, 256, 20), shade(blu, -.2), line=False)
    p.path(vsmooth([(22, 116, 0), (16, 82), (32, 80), (48, 116, 0)], t=.4), blu)
    head(p, 112, 104, 7)
    p.path(poly([(120, 110), (126, 98), (130, 110)]), "#bcd3de", width=1.4)
    rect(p, 200, 110, 16, 30, dk, r=6)
    prop_disc(p, 220, 125, 28)
    p.path(poly([(30, 120), (54, 122), (40, 136), (12, 138)]), blu, width=2)
    # the stub wings and the landing gear
    wing(p, 160, 134, 30, -16, 16, 20, blu)
    p.stroke("M150,142 L158,178 M176,142 L160,178", dk, 3)
    wheel(p, 160, 182, 12, "hub")
    p.stroke("M40,124 L36,140", dk, 2.4); p.circle(36, 142, 4, TYRE, width=1.2)


@AS("drone", "Drone", word="drone")
def drone(p):
    wht, dk = "#e8eaec", "#3a3c40"
    p.shadow(128, 120, opacity=.12)
    # the far motors and rotors behind, then the arms to the near ones
    for x in (78, 178):
        rect(p, x - 5, 94, 10, 14, shade(dk, -.1), r=3, width=1.4)
        ellipse(p, x, 92, 34, 3.5, "#dfe6ec", line="#9aa3ab", width=1, opacity=.5)
    p.tube("M102,122 L44,112 M154,122 L212,112", "#55585e", 7, width=1.5)
    # the legs and the camera on its gimbal
    p.tube("M104,134 L96,170 H82 M152,134 L160,170 H174", "#55585e", 4, width=1.3)
    p.stroke("M128,140 V148", dk, 4)
    p.circle(128, 158, 12, "#2b2d31", width=2)
    p.circle(134, 158, 6, "#4f7fa8", width=1.5)
    p.circle(136, 156, 2, "#ffffff", line=False)
    bd = body(p, [(98, 120), (110, 108), (146, 108), (158, 120), (152, 138), (104, 138)], wht, t=.6)
    with p.clip(bd): p.path(rrect_d(0, 130, 256, 10), shade(wht, -.2), line=False)
    p.path(rrect_d(142, 116, 10, 5, 2), "#3fbf6a", width=1)
    for x in (44, 212):
        rect(p, x - 7, 98, 14, 18, dk, r=3, width=1.6)
        ellipse(p, x, 96, 40, 4, "#dfe6ec", line="#9aa3ab", width=1.2, opacity=.55)
        rect(p, x - 22, 94, 44, 4, "#55585e", r=2, width=1)


@AS("paper-plane", "Paper plane", word="plane")
def paper_plane(p):
    pap = "#f7f7f3"
    p.shadow(128, 140, opacity=.1)
    N = (236, 104)
    p.path(poly([N, (44, 54), (78, 112)]), shade(pap, -.16), width=2.4)                        # the far wing
    p.path(poly([N, (78, 112), (92, 156)]), shade(pap, -.28), width=2.4)                       # the keel fold
    p.path(poly([N, (72, 116), (22, 160)]), pap, width=2.4)                                    # the near wing
    p.stroke("M%s,%s L56,136" % N, shade(pap, -.2), 1.4)
    p.stroke("M%s,%s L84,134" % N, shade(pap, -.35), 1.2)


# ======================================================================================================================
# rockets and spacecraft (upright)
# ======================================================================================================================
@AS("space-rocket", "Space rocket", word="rocket")
def space_rocket(p):
    with p.group("translate(128 232) scale(.93) translate(-128 -232)"):
        wht, blk = "#f4f4f2", "#2a2b2e"
        cx = 128
        rect(p, cx - 46, 226, 92, 8, "#6b6e73", r=2)
        # engine bells and fins at the foot
        for x in (cx - 14, cx, cx + 14): p.path(poly([(x - 5, 214), (x + 5, 214), (x + 8, 226), (x - 8, 226)]), "#4a4d52", width=1.6)
        for s in (-1, 1): p.path(poly([(cx + s * 20, 188), (cx + s * 30, 206), (cx + s * 30, 224), (cx + s * 20, 216)]), blk, width=1.8)
        # the stages, each a little narrower towards the top
        s1 = rect(p, cx - 21, 150, 42, 66, wht, r=1)
        with p.clip(s1):
            p.path(rrect_d(cx - 21, 150, 21, 18) + rrect_d(cx, 186, 21, 30), blk, line=False)
            p.path(rrect_d(cx - 16, 150, 6, 66), "#ffffff", line=False, opacity=.5)
        s2 = rect(p, cx - 21, 96, 42, 54, wht, r=1)
        with p.clip(s2):
            p.path(rrect_d(cx - 21, 96, 42, 8), blk, line=False)
            p.path(rrect_d(cx - 16, 96, 6, 54), "#ffffff", line=False, opacity=.5)
        p.path(poly([(cx - 21, 96), (cx - 14, 84), (cx + 14, 84), (cx + 21, 96)]), wht, width=2)
        s3 = rect(p, cx - 14, 54, 28, 30, wht, r=1)
        with p.clip(s3): p.path(rrect_d(cx, 54, 14, 12), blk, line=False)
        p.path(poly([(cx - 14, 54), (cx - 9, 46), (cx + 9, 46), (cx + 14, 54)]), wht, width=2)
        p.path(poly([(cx - 9, 46), (cx - 9, 40), (cx - 4, 30), (cx + 4, 30), (cx + 9, 40), (cx + 9, 46)]), "#d9dde2", width=2)
        # the escape tower needle
        p.stroke("M%s,30 L%s,12 M%s,30 L%s,12" % (cx - 3, cx, cx + 3, cx), "#d63a3a", 2)
        p.tube("M%s,14 V4" % cx, "#d63a3a", 3, width=1.2)


@AS("v2-rocket", "Early rocket", word="rocket")
def v2_rocket(p):
    wht, blk = "#f2f1ec", "#2a2b2e"
    cx = 128
    p.shadow(cx, 140)
    # the four fins: two out to the sides, one towards us
    for s in (-1, 1):
        p.path(poly([(cx + s * 20, 160), (cx + s * 56, 212), (cx + s * 56, 230), (cx + s * 18, 214)]), blk if s < 0 else wht, width=2.2)
    pts = [(cx, 26), (cx + 14, 52), (cx + 24, 90), (cx + 25, 150), (cx + 18, 212, 0), (cx - 18, 212, 0), (cx - 25, 150), (cx - 24, 90), (cx - 14, 52)]
    d = body(p, pts, wht, t=.8)
    with p.clip(d):
        p.path(rrect_d(cx - 30, 96, 30, 30) + rrect_d(cx, 126, 30, 40) + rrect_d(cx - 30, 166, 30, 50), blk, line=False)
        p.path(rrect_d(cx, 70, 30, 26), blk, line=False)
        p.path(rrect_d(cx - 16, 40, 6, 170), "#ffffff", line=False, opacity=.35)
    p.path(vsmooth(pts, t=.8), "none", line=outline(blk))
    p.path(poly([(cx - 4, 170), (cx + 4, 170), (cx + 5, 230), (cx - 5, 230)]), shade(wht, -.12), width=2)
    rect(p, cx - 12, 212, 24, 10, "#4a4d52", r=2, width=1.8)


@AS("space-shuttle", "Space shuttle", word="spaceship")
def space_shuttle(p):
    org, wht, blk = "#d9772b", "#f4f4f2", "#2a2b2e"
    # the booster behind on the left, the tank, the orbiter on the right
    rect(p, 72, 54, 22, 160, wht, r=2)
    p.path(vsmooth([(72, 56, 0), (76, 40), (83, 30), (90, 40), (94, 56, 0)], t=.6), wht)
    p.path(poly([(74, 214), (92, 214), (96, 230), (70, 230)]), "#4a4d52", width=1.8)
    p.stroke("M72,100 H94 M72,150 H94 M72,190 H94", shade(wht, -.25), 1.4)
    tk = body(p, [(94, 212, 0), (94, 60), (100, 38), (116, 16), (132, 38), (138, 60), (138, 212, 0)], org, t=.6)
    with p.clip(tk):
        p.path(rrect_d(94, 60, 10, 160), shade(org, -.18), line=False)
        p.path(rrect_d(118, 40, 6, 170), "#ffffff", line=False, opacity=.3)
        p.stroke("M94,96 H138", shade(org, -.3), 1.4)
    # the orbiter: belly against the tank, tail fin out to the right
    p.path(vsmooth([(176, 178, 0), (204, 196), (208, 210, 0), (180, 208, 0)], t=.3), wht)
    ob = body(p, [(140, 208, 0), (140, 100), (146, 76), (156, 62), (166, 76), (176, 104), (180, 208, 0)], wht, t=.6)
    with p.clip(ob):
        p.path(rrect_d(136, 60, 9, 160), blk, line=False)
        p.path(smooth([(140, 56), (172, 56), (172, 80), (140, 84)]), blk, line=False)
        p.path(poly([(140, 150), (158, 200), (158, 212), (140, 212)]), blk, line=False)
        p.stroke("M176,108 V204", shade(wht, -.25), 1.4)
    p.path(poly([(166, 88), (172, 98), (174, 110), (166, 104)]), SKY_GLASS, width=1.4)
    for x in (146, 158, 170): p.path(poly([(x - 5, 208), (x + 5, 208), (x + 7, 222), (x - 7, 222)]), "#8a8f96", width=1.5)
    p.stroke("M138,120 H142 M138,196 H142", blk, 3)


@AS("space-capsule", "Space capsule", word="spaceship")
def space_capsule(p):
    slv, brn = "#d9dde2", "#8a5a30"
    with p.group("rotate(28 128 128)"):
        # the heat shield at the broad base, the cone, the docking probe at the tip
        p.path(vsmooth([(62, 178, 0), (194, 178, 0), (180, 192), (128, 200), (76, 192)], t=.6), brn)
        d = body(p, [(64, 180, 0), (112, 76, 0), (144, 76, 0), (192, 180, 0)], slv, t=0)
        with p.clip(d):
            p.stroke("".join("M%s,70 L%s,190 " % (f(128 + k * 16), f(128 + k * 40)) for k in range(-3, 4)), shade(slv, -.2), 1.2)
            p.path(poly([(150, 60), (200, 60), (200, 200), (180, 200)]), shade(slv, -.25), line=False)
            p.path(poly([(106, 76), (112, 76), (80, 190), (70, 190)]), "#ffffff", line=False, opacity=.5)
        rect(p, 110, 68, 36, 10, shade(slv, -.1), r=3, width=2)
        p.tube("M128,68 V50", "#8a8f96", 4, width=1.3)
        glass(p, [(116, 120, 0), (130, 120, 0), (132, 134, 0), (114, 134, 0)], col=SKY_GLASS, t=.4, width=1.8)
        glass(p, [(140, 118, 0), (150, 118, 0), (154, 130, 0), (142, 130, 0)], col=SKY_GLASS, t=.4, width=1.6, glint=False)
        for x, y in ((92, 160), (162, 156)): rect(p, x - 5, y - 4, 10, 8, "#4a4d52", r=2, width=1.4)


@AS("lunar-module", "Lunar module", word="spaceship")
def lunar_module(p):
    gold, gry, ash = "#d9a62e", "#b8bcc2", "#a6a49e"
    # the grey ground with craters
    p.path(smooth([(-4, 222), (60, 216), (140, 220), (200, 214), (260, 220), (260, 260), (-4, 260)]), ash, width=2)
    p.path(ellipses_d([(40, 234), (176, 238)], 14, 4), shade(ash, -.15), line=False)
    # the legs: two out to the sides, one towards us with the ladder
    for s in (-1, 1):
        p.stroke("M%s,150 L%s,212 M%s,176 L%s,206" % (f(128 + s * 50), f(128 + s * 90), f(128 + s * 40), f(128 + s * 84)), "#c9ced4", 4)
        p.oval(128 + s * 90, 214, 12, 4, "#c9ced4", width=1.8)
    # the gold-foil descent stage
    ds = rect(p, 76, 140, 104, 40, gold, r=2)
    with p.clip(ds):
        p.stroke("M96,140 L90,180 M120,140 L126,180 M150,140 L144,180 M170,140 L166,180", shade(gold, -.25), 1.4)
        p.path(rrect_d(76, 146, 104, 4), "#ffffff", line=False, opacity=.4)
    p.tube("M128,180 V214", "#c9ced4", 5, width=1.4)
    p.stroke("M120,184 V212 M136,184 V212", "#c9ced4", 2)
    p.stroke("M120,192 H136 M120,200 H136 M120,208 H136", "#c9ced4", 1.6)
    p.oval(128, 216, 12, 4, "#c9ced4", width=1.8)
    # the angular ascent stage, its windows, dish antenna and thrusters
    asd = body(p, [(82, 140, 0), (82, 104, 0), (100, 86, 0), (150, 82, 0), (172, 96, 0), (176, 140, 0)], gry, t=0)
    with p.clip(asd):
        p.path(poly([(150, 82), (172, 96), (176, 140), (150, 140)]), shade(gry, -.18), line=False)
        p.path(poly([(82, 120), (176, 120), (176, 140), (82, 140)]), "#2b2b30", line=False, opacity=.75)
    p.path(poly([(130, 96), (148, 94), (140, 112)]), "#2b2b30", width=1.6)
    rect(p, 116, 76, 22, 8, gry, r=2, width=1.6)
    p.stroke("M90,96 L72,74", "#8a8f96", 2.4)
    p.path(vsmooth([(58, 66, 0), (82, 64, 0), (78, 76), (62, 76)], t=.6), "#e8eaec", width=1.8)
    for x in (82, 176): p.path(rrect_d(x - 6, 100, 12, 8, 2), "#6b6e73", width=1.4)
    p.stroke("M160,82 L166,62", "#8a8f96", 1.8)


def solar_wing(p, x, y, w, h, cols=4, rows=2, col="#2f4f8a"):
    d = rect(p, x, y, w, h, col, r=1, width=2)
    with p.clip(d):
        p.stroke("".join("M%s,%s V%s " % (f(x + w * k / cols), f(y), f(y + h)) for k in range(1, cols)) +
                 "".join("M%s,%s H%s " % (f(x), f(y + h * k / rows), f(x + w)) for k in range(1, rows)), "#9fb8e0", 1.2)
        p.path(poly([(x, y), (x + w * .35, y), (x + w * .1, y + h), (x - w * .25, y + h)]), "#ffffff", line=False, opacity=.15)
    return d


@AS("space-station", "Space station")
def space_station(p):
    wht, gold = "#e8eaec", "#d9a62e"
    # the long truss, four pairs of solar wings at its ends
    p.path(rrect_d(10, 122, 236, 12, 1), "#b8bcc2", width=2)
    p.stroke("".join("M%s,122 L%s,134 " % (f(x), f(x + 8)) for x in range(14, 240, 10)), "#7a7e84", 1.2)
    for x in (16, 54, 166, 204):
        p.tube("M%s,122 V40 M%s,134 V216" % (f(x + 18), f(x + 18)), "#8a8f96", 2.2, width=1)
        solar_wing(p, x, 44, 36, 74, 2, 6)
        solar_wing(p, x, 138, 36, 74, 2, 6)
    # the modules in the middle, radiators, a docked capsule
    p.path(poly([(112, 112), (144, 112), (150, 90), (106, 90)]), "#f4f4f2", width=1.8)
    p.stroke("M110,104 H146 M108,96 H148", shade(wht, -.2), 1)
    for x0, y0, w, h in ((92, 120, 72, 18), (120, 84, 16, 40), (120, 136, 16, 40)):
        md = rect(p, x0, y0, w, h, wht, r=6, width=2)
        with p.clip(md): p.path(rrect_d(x0, y0 + h * .65, w, h), shade(wht, -.15), line=False)
    p.path(rrect_d(88, 124, 4, 10) + rrect_d(164, 124, 4, 10), gold, width=1.2)
    body(p, [(120, 176, 0), (136, 176, 0), (142, 196), (114, 196)], "#c9ced4", t=.3)
    solar_wing(p, 92, 184, 18, 8, 2, 1); solar_wing(p, 146, 184, 18, 8, 2, 1)


@AS("satellite", "Satellite", word="satellite")
def satellite(p):
    gold = "#d9a62e"
    # the solar wings on their booms
    p.tube("M84,128 H172", "#8a8f96", 3, width=1.2)
    solar_wing(p, 8, 104, 76, 48, 4, 2)
    solar_wing(p, 172, 104, 76, 48, 4, 2)
    # the foil-wrapped body in a slight 3/4 view, the dish antenna on top
    fd, td, sd = p.box(96, 106, 56, 56, 14, 10, gold)
    with p.clip(fd):
        p.stroke("M104,106 L98,162 M122,106 L130,162 M140,106 L136,162 M96,130 L152,124", shade(gold, -.25), 1.2)
    p.stroke("M124,98 V84", "#8a8f96", 3)
    p.path(vsmooth([(94, 64, 0), (158, 64, 0), (146, 80), (126, 86), (106, 80)], t=.6), "#e8eaec", width=2)
    p.stroke("M126,82 L126,56 M108,66 L126,56 M144,66 L126,56", "#8a8f96", 1.6)
    p.circle(126, 54, 3.5, "#6b6e73", width=1.2)
    p.stroke("M110,162 L100,190 M140,162 L150,186", "#8a8f96", 1.8)
    p.circle(100, 192, 3, "#6b6e73", width=1)


@AS("sputnik", "First satellite", word="satellite")
def sputnik(p):
    slv = "#c9ced4"
    cx, cy, r = 158, 98, 42
    # four long whip antennas swept back
    for (ax, ay), (bx, by) in (((128, 88), (10, 118)), ((126, 104), (18, 168)), ((132, 118), (40, 212)), ((140, 126), (76, 234))):
        p.tube("M%s,%s L%s,%s" % (f(ax), f(ay), f(bx), f(by)), "#8a8f96", 2.4, width=1)
        rect(p, ax - 6, ay - 4, 10, 8, "#8a8f96", r=2, width=1.2)
    d = p.circle(cx, cy, r, slv)
    with p.clip("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0" % (f(cx - r), f(cy), r, r, 2 * r, r, r, -2 * r)):
        p.path(oval_d(cx + 14, cy + 18, r, r), shade(slv, -.2), line=False)
        p.path(oval_d(cx - 14, cy - 16, 14, 10, -30), "#ffffff", line=False, opacity=.75)
    p.path(arc_d(cx, cy, r, 10, 0, 180), "none", line=shade(slv, -.4), width=1.6)


@AS("rover", "Planet rover")
def rover(p):
    ground, wht, gold, dk = "#c4784a", "#e8eaec", "#d9a62e", "#55585e"
    p.path(smooth([(-4, 222), (70, 218), (150, 222), (260, 216), (260, 260), (-4, 260)]), ground, width=2)
    p.path(circles_d([(30, 234), (110, 240), (196, 232), (230, 244)], 3), shade(ground, -.2), line=False)
    # the rocker-bogie links, the wheels
    p.stroke("M58,204 L96,170 L150,186 L198,204 M150,186 L128,204 M96,170 L130,160", dk, 5)
    for x in (58, 128, 198):
        p.circle(x, 204, 17, "#b8bcc2", width=2)
        p.path(circles_d([(x + 14 * math.cos(a), 204 + 14 * math.sin(a)) for a in (2 * math.pi * k / 10 for k in range(10))], 2.4), dk, line=False)
        p.circle(x, 204, 6, dk, width=1.5)
    # the body, the power unit slanting off the back, the deck dish, the mast with its camera head, the arm
    p.tube("M66,148 L36,128", "#3a3c40", 14, width=1.5)
    p.stroke("M44,124 L36,140 M52,130 L44,146 M60,136 L52,150", "#8a8f96", 2)
    bd = rect(p, 64, 140, 128, 30, wht, r=3)
    with p.clip(bd): p.path(rrect_d(60, 162, 140, 10), gold, line=False)
    p.path(regular_d(104, 134, 12, 6, 30), "#c9ced4", width=1.6)
    p.stroke("M104,134 V140", dk, 2)
    p.tube("M176,140 V72", "#c9ced4", 5, width=1.3)
    rect(p, 160, 54, 40, 18, wht, r=3, width=2)
    p.path(circles_d([(194, 60), (194, 66)], 2.6), "#2b2d31", line=False)
    rect(p, 186, 58, 6, 10, "#4f7fa8", r=1, width=1)
    p.tube("M192,160 L222,150 L230,176", "#c9ced4", 4.5, width=1.3)
    rect(p, 222, 174, 18, 12, "#8a8f96", r=3, width=1.5)


@AS("propeller", "Propeller", word="propeller")
def propeller(p):
    wood, wl = "#a06a38", "#c8935a"
    p.shadow(128, 150, opacity=.12)
    with p.group("rotate(-52 128 120)"):
        for s in (-1, 1):
            pts = [(128 - 8, 120), (128 - 13, 120 + s * 40), (128 - 11, 120 + s * 92), (128 - 4, 120 + s * 104), (128 + 6, 120 + s * 102),
                   (128 + 9, 120 + s * 70), (128 + 8, 120)]
            d = p.path(smooth(pts, t=.7), wood)
            with p.clip(d):
                p.path("".join(rrect_d(128 - 20 + k * 8, 0, 4, 256) for k in range(5)), wl, line=False, opacity=.7)
                p.path(rrect_d(100, 120 + s * 86 - (20 if s < 0 else 0), 60, 20), "#d6a73c", line=False)
                p.path(rrect_d(124, 0, 3, 256), "#ffffff", line=False, opacity=.2)
            p.path(smooth(pts, t=.7), "none", line=outline(wood))
        p.circle(128, 120, 17, shade(wood, -.1), width=2)
    p.circle(128, 120, 12, "#b8bec5", width=2)
    p.path(circles_d([(128 + 8 * math.cos(a), 120 + 8 * math.sin(a)) for a in (2 * math.pi * k / 6 for k in range(6))], 1.8), "#4a4d52", line=False)
    p.circle(128, 120, 3.5, "#6b6e73", line=False)
