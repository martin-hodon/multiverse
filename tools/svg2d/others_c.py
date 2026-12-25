"""others_c.py -- the 2D "others", third batch (thorny devil .. zebra longwing: reptiles, a frog, a tick, a wasp, a
woodworm beetle, butterflies) and the butterflies set (animals/butterflies/...). Reptiles, frogs and insects in side
view facing right on the ground; butterflies from above, wings spread, on buglib's lep() with buglib3's wing helpers.
The butterflies are the showcase: each species' wing pattern as it is (veins, eyespots, bands, tails)."""
import math
from core import shade, outline, smooth, f, poly, limb_d, leaf_d, ellipse_d
from producelib import stamp, circle_d, oval, clipd
from buglib import (WHITE, bug, painted, open_d, blotches, Legs, antenna, ceye,
                    wing, seg_abdomen, beetle, lep, lizard, frog, spider_leg, mirrored)
from others_a import coil_body, wedge_head
from buglib3 import TOP, fly, WINGS, scaled, along, edge, veins, eyespot, bars, dots

BK = "#1e1a18"


# ======================================================================================================================
# butterflies (top view)
# ======================================================================================================================
def _monarch(p, viceroy=False):
    org, bk = ("#e8801e", BK)
    fw, hw = WINGS["danaus"]
    if viceroy: fw, hw = scaled(fw, .9), scaled(hw, .9)
    R = lambda q: (128 + (q[0] - 128) * (.9 if viceroy else 1), 110 + (q[1] - 110) * (.9 if viceroy else 1))

    def fpat(p):
        p.path(smooth([R((196, 26)), R((256, 16)), R((256, 90)), R((236, 84)), R((224, 64)), R((206, 50))]), bk, line=False)
        veins(p, R((134, 96)), [R(q) for q in ((206, 42), (226, 40), (240, 56), (236, 80), (224, 100), (206, 120), (176, 128))], bk, 3.2)
        edge(p, fw, 1, 6, 9, bk)
        edge(p, fw, 6, 8, 4, bk)
        dots(p, along(fw, 3, 6, 9, .04, R((134, 96))), 2, WHITE)
        if not viceroy: dots(p, along(fw, 3, 6, 9, .1, R((134, 96))), 1.6, WHITE)
        dots(p, [R(q) for q in ((214, 50), (224, 56), (230, 46), (206, 60), (218, 66))], 3.2, WHITE)
        dots(p, [R(q) for q in ((232, 66), (226, 76))], 3, "#f0a848")

    def hpat(p):
        veins(p, R((134, 118)), [R(q) for q in ((200, 134), (218, 156), (220, 182), (206, 202), (184, 212), (160, 208))], bk, 3.4)
        edge(p, hw, 2, 6, 10, bk)
        edge(p, hw, 0, 1, 3, bk)
        if viceroy:
            p.stroke(open_d([R((158, 118)), R((184, 134)), R((194, 160)), R((184, 186)), R((158, 198))]), bk, 10)
        dots(p, along(hw, 2, 6, 10, .04, R((134, 120))), 2, WHITE)
        if not viceroy: dots(p, along(hw, 2, 6, 10, .11, R((134, 120))), 1.6, WHITE)
    lep(p, fw, hw, org, org, fpat, hpat, body=bk, ant="club", fw_line=bk, hw_line=bk,
        mark=lambda p, d, y0, L: dots(p, [(124 + (i % 2) * 8, y0 + 6 + i * 7) for i in range(7)], 1.6, WHITE))


@fly("monarch", "Monarch")
def monarch(p):
    # tawny orange cut by thick black veins, the black margin with two rows of white spots, the forewing's tip black
    # with a band of white and orange spots; a black body dotted white
    _monarch(p)


@bug("viceroy", "Viceroy", note=TOP + "; the monarch's mimic -- smaller, the black line across the hindwing")
def viceroy(p):
    # the monarch's look-alike: a little smaller, one row of white spots in the border, and the BLACK LINE curving
    # across the hindwing parallel to its edge
    _monarch(p, viceroy=True)


@fly("blue-morpho", "Blue morpho")
def blue_morpho(p):
    # big rounded wings of brilliant iridescent blue (two blues, no gradient: a paler sheen laid in the middle), the
    # forewing's costa and tip broadly black with a few white spots, a black border round the hindwing
    blue, sheen, deep, bk = "#2a7ee0", "#6cc4f6", "#1a52b0", "#16141a"
    fw, hw = WINGS["morpho"]

    def fpat(p):
        oval(p, 150, 100, 26, 20, deep, rot=-20, line=False)
        oval(p, 190, 96, 30, 16, sheen, rot=-24, line=False, opacity=.75)
        edge(p, fw, 1, 6, 18, bk)
        p.path(smooth([(200, 22), (256, 14), (256, 96), (238, 92), (228, 66), (208, 48)]), bk, line=False)
        dots(p, [(226, 46), (236, 58), (232, 74), (218, 56)], 2.8, WHITE)
        edge(p, fw, 6, 8, 4, bk)

    def hpat(p):
        oval(p, 146, 138, 18, 26, deep, line=False)
        oval(p, 186, 166, 26, 22, sheen, rot=30, line=False, opacity=.75)
        edge(p, hw, 2, 6, 11, bk)
        dots(p, along(hw, 2, 6, 6, .05, (134, 120)), 2.2, "#9ad4f8")
    lep(p, fw, hw, blue, blue, fpat, hpat, body="#3a2e24", fur="#5a4a36", ant="club", ant_col="#3a2e24", fw_line=bk,
        hw_line=bk)


@bug("ulysses", "Ulysses swallowtail", note=TOP)
def ulysses(p):
    # electric blue in the middle of the wings framed by WIDE black edges -- the forewing black over its outer half,
    # the blue a patch at its base; the tailed hindwing blue inside a broad black border
    blue, sheen, bk = "#18a2e6", "#60d0f8", "#141418"
    fw, hw = WINGS["ulysses"]

    def fpat(p):
        p.path(smooth([(138, 98), (174, 70), (204, 70), (214, 100), (196, 124), (150, 124)]), blue, line=False)
        oval(p, 178, 98, 14, 8, sheen, rot=-20, line=False, opacity=.8)
        veins(p, (134, 98), [(214, 60), (210, 90), (200, 116), (176, 128)], bk, 1.6)

    def hpat(p):
        p.path(smooth([(138, 120), (180, 124), (200, 146), (198, 176), (178, 192), (150, 186), (138, 156)]), blue, line=False)
        oval(p, 172, 156, 16, 14, sheen, line=False, opacity=.8)
        veins(p, (134, 120), [(200, 150), (196, 178), (176, 196)], bk, 1.6)
    lep(p, fw, hw, bk, bk, fpat, hpat, body=bk, ant="club", fw_line="#000", hw_line="#000")


@fly("brimstone", "Brimstone")
def brimstone(p):
    # the male: sulphur yellow, a small orange spot in each wing's middle, the forewing's tip hooked like a leaf's and
    # the hindwing pointed too; fine leaf-like veins; a rose-pink edge to the costa
    yel, org, vn = "#f2e23a", "#f08a1e", "#c8b82a"
    fw, hw = WINGS["gonepteryx"]

    def fpat(p):
        veins(p, (134, 94), [(236, 40), (236, 64), (228, 96), (206, 124), (176, 130)], vn, 1.4)
        edge(p, fw, 0, 3, 2, "#d8865a")
        p.circle(194, 92, 5, org, line=False)

    def hpat(p):
        veins(p, (134, 118), [(210, 146), (220, 170), (206, 196), (176, 212), (152, 204)], vn, 1.4)
        p.circle(184, 158, 6.5, org, line=False)
    lep(p, fw, hw, yel, yel, fpat, hpat, body="#4a4a30", fur="#a8a870", ant="club", ant_col="#c87a7a", fw_line="#9a9028",
        hw_line="#9a9028")


@fly("cabbage-white", "Large white")
def cabbage_white(p):
    # white: the forewing's tip black, the black running down the outer margin, two round black spots and a dash on
    # the inner margin (the female); a black spot on the hindwing's front edge; grey dusting at the bases
    wh, bk = "#f6f4ee", "#24201e"
    fw, hw = WINGS["pierid"]

    def fpat(p):
        p.path(smooth([(196, 30), (256, 26), (256, 70), (232, 74), (214, 54)]), bk, line=False)
        edge(p, fw, 3, 5, 9, bk)
        p.circle(196, 92, 7, bk, line=False)
        p.circle(190, 114, 6, bk, line=False)
        p.blob(176, 128, 9, 3.4, bk, rot=-8, line=False)
        oval(p, 136, 96, 6, 12, "#9a9a96", line=False, opacity=.5)
        veins(p, (134, 94), [(230, 50), (238, 76), (226, 104), (200, 126)], "#d8d6ce", 1.2)

    def hpat(p):
        p.blob(176, 121, 9, 5, bk, line=False)
        oval(p, 136, 140, 5, 16, "#9a9a96", line=False, opacity=.45)
        veins(p, (134, 118), [(212, 150), (214, 178), (196, 204), (168, 212)], "#d8d6ce", 1.2)
    lep(p, fw, hw, wh, wh, fpat, hpat, body=bk, fur="#6a6866", ant="club", fw_line="#6a6a68", hw_line="#6a6a68",
        ant_col="#3a3836")


@fly("common-blue", "Common blue")
def common_blue(p):
    # the male: small, violet-blue, darker at the bases, a thin black line round the edge and a WHITE FRINGE outside it
    blue, deep = "#7a8cec", "#5a64c8"
    fw, hw = WINGS["lycaenid"]

    def fpat(p):
        oval(p, 142, 100, 18, 18, deep, line=False, opacity=.8)
        veins(p, (134, 98), [(212, 56), (228, 80), (216, 112), (190, 130)], shade(blue, -.15), 1.2)
        edge(p, fw, 3, 7, 4, WHITE)
        p.path(open_d([q[:2] for q in along(fw, 3, 7, 14, .04)]), "none", line="#2a2a3a", width=1.8)

    def hpat(p):
        oval(p, 142, 138, 14, 22, deep, line=False, opacity=.8)
        veins(p, (134, 120), [(204, 148), (210, 172), (192, 196), (164, 204)], shade(blue, -.15), 1.2)
        edge(p, hw, 2, 6, 4, WHITE)
        p.path(open_d([q[:2] for q in along(hw, 2, 6, 14, .04, (134, 120))]), "none", line="#2a2a3a", width=1.8)
        dots(p, along(hw, 3, 5, 4, .1, (134, 120)), 2.2, "#3a3a5a")
    lep(p, fw, hw, blue, blue, fpat, hpat, body="#2e2e3a", fur="#7a7a90", ant="club", ant_col="#3a3a48",
        fw_line="#9aa0c0", hw_line="#9aa0c0", abd_len=50, ant_len=.8)


@fly("owl", "Owl butterfly", note="seen from below, wings spread: the underside with its owl's eyes")
def owl(p):
    # the underside, as it is known: marbled grey-brown with fine wavy dark lines, a pale band across the forewing and
    # a small eye by its edge; on each hindwing the great OWL'S EYE -- black pupil with a pale crescent, a yellow iris
    # ring, a black rim
    gb, dk, pale = "#9a8a72", "#5a4a3a", "#d8ccb0"
    fw, hw = WINGS["morpho"]

    def fpat(p):
        p.path(smooth([(172, 66), (196, 56), (226, 110), (210, 122)]), pale, line=False)
        s = "".join(open_d([(138 + i * 16, 70 + i * 6), (150 + i * 16, 90 + i * 6), (146 + i * 16, 114 + i * 4)]) + " " for i in range(6))
        p.stroke(s, dk, 1.4)
        eyespot(p, 224, 94, 7, ["#141210", "#e8c060", "#141210"], glint=WHITE)
        edge(p, fw, 3, 6, 5, dk)

    def hpat(p):
        s = "".join(open_d([(140 + i * 12, 124), (150 + i * 12, 160), (144 + i * 12, 200)]) + " " for i in range(6))
        p.stroke(s, dk, 1.4)
        eyespot(p, 192, 168, 28, ["#141210", "#e4b850", "#e4b850", "#141210", "#141210"])
        p.path(smooth([(184, 154), (196, 150), (202, 160), (194, 158)]), "#e8e4d8", line=False)
        edge(p, hw, 3, 6, 6, dk)
    lep(p, fw, hw, gb, gb, fpat, hpat, body="#4a3a2a", fur="#6a5a44", ant="club", ant_col="#4a3a2a", fw_line=dk,
        hw_line=dk)


def _tortoiseshell(p):
    # orange-red; the costa barred black and yellow, a white spot near the tip; black spots in the forewing; the
    # hindwing's base dark brown; a dark border with a row of BLUE LUNULES round both wings; scalloped edges
    org, dk, yel, blu = "#e2581e", "#2a1e1a", "#f2c63a", "#3a7ad8"
    fw, hw = WINGS["scalloped"]

    def fpat(p):
        oval(p, 140, 100, 14, 22, "#5a3a2a", line=False)
        bars(p, [((166, 50), (172, 82), 13, 10), ((196, 38), (202, 74), 14, 11), ((226, 34), (232, 64), 14, 10)], dk)
        bars(p, [((182, 44), (184, 66), 9, 7), ((212, 36), (214, 60), 9, 6)], yel)
        p.circle(236, 50, 4, WHITE, line=False)
        p.circle(184, 104, 5, dk, line=False)
        p.circle(198, 96, 4.4, dk, line=False)
        p.blob(184, 124, 10, 7, dk, line=False)
        edge(p, fw, 4, 8, 7, dk)
        dots(p, along(fw, 4, 8, 7, .03), 2.4, blu)

    def hpat(p):
        p.path(smooth([(134, 108), (190, 114), (200, 150), (178, 178), (146, 186), (132, 150)]), dk, line=False)
        edge(p, hw, 2, 10, 8, dk)
        dots(p, along(hw, 2, 10, 9, .04, (134, 120)), 2.6, blu)
    lep(p, fw, hw, org, org, fpat, hpat, body="#2e2420", fur="#6a4a36", ant="club", fw_line=dk, hw_line=dk)


@fly("small-tortoiseshell", "Small tortoiseshell")
def small_tortoiseshell(p):
    _tortoiseshell(p)


bug("tortoiseshell", "Small tortoiseshell", note=TOP)(small_tortoiseshell)


@fly("peacock", "Peacock")
def peacock(p):
    # deep maroon-red with a great PEACOCK'S EYE on each wing: on the forewing a lilac-blue eye under a cream-yellow
    # patch on the black-barred costa; on the hindwing a black eye set with blue scales in a pale grey ring; the
    # outer edges dark grey-brown, the scalloped wings' bases dusky
    red, dk, cream, lil, blu = "#a8261e", "#3a2a26", "#e8d48a", "#9a96d8", "#3e6ad0"
    fw, hw = WINGS["scalloped"]

    def fpat(p):
        oval(p, 140, 100, 14, 22, "#5a2a22", line=False)
        edge(p, fw, 4, 8, 7, dk)
        bars(p, [((170, 50), (174, 72), 9, 7), ((188, 42), (192, 64), 9, 7)], dk)
        p.path(smooth([(196, 34), (234, 30), (232, 54), (210, 60), (198, 54)]), cream, line=False)
        eyespot(p, 222, 70, 17, [BK, lil, lil, BK], ry=13, rot=-20)
        dots(p, [(216, 66), (228, 72)], 2.4, WHITE)
        p.circle(206, 46, 4, BK, line=False)

    def hpat(p):
        oval(p, 140, 140, 12, 28, "#4a2a22", line=False)
        edge(p, hw, 2, 10, 9, dk)
        eyespot(p, 190, 170, 22, ["#d8d4cc", BK, BK], ry=20)
        dots(p, [(180, 162), (188, 158), (196, 162), (200, 172), (194, 180), (184, 178)], 3.2, blu)
    lep(p, fw, hw, red, red, fpat, hpat, body="#2a1e1a", fur="#4a3428", ant="club", fw_line=dk, hw_line=dk)


@fly("red-admiral", "Red admiral")
def red_admiral(p):
    # velvet black-brown; an oblique scarlet band across each forewing, white spots at its tip; a scarlet border round
    # the hindwing dotted black, a blue spot at its lower corner
    bk, red = "#24201e", "#e2321e"
    fw, hw = WINGS["nymphalid"]

    def fpat(p):
        p.stroke(open_d([(172, 46), (190, 70), (204, 96), (214, 124)]), red, 21)       # the narrow curved band
        dots(p, [(216, 48), (230, 50), (238, 66), (224, 62), (232, 82)], 3.6, WHITE)
        oval(p, 146, 100, 14, 22, "#3a2a24", line=False, opacity=.7)

    def hpat(p):
        p.path(smooth([(216, 150), (226, 178), (208, 216), (164, 226), (160, 206), (194, 196), (204, 168)]), red, line=False)
        dots(p, [(210, 176), (200, 196), (182, 206)], 3.2, bk)
        p.blob(164, 210, 6, 4, "#3a6ac8", line=False)
    lep(p, fw, hw, bk, bk, fpat, hpat, body="#2a2420", ant="club", ant_col="#2a2420")


@fly("painted-lady", "Painted lady")
def painted_lady(p):
    # salmon orange; the forewing's tip black with a white bar and white spots, black blotches across its middle, the
    # bases dusky olive; on the hindwing rows of black spots inside the edge
    org, bk, ol = "#e8904c", "#262020", "#8a7058"
    fw, hw = WINGS["nymphalid"]

    def fpat(p):
        oval(p, 144, 100, 16, 24, ol, line=False)
        p.path(smooth([(196, 30), (256, 30), (256, 104), (236, 100), (224, 82), (212, 70), (200, 62)]), bk, line=False)
        p.path(leaf_d((206, 56), (232, 60), 8), WHITE, line=False)
        dots(p, [(236, 76), (230, 88), (240, 60), (220, 76)], 3, WHITE)
        p.path(smooth([(176, 86), (194, 80), (206, 96), (196, 106), (204, 118), (186, 124), (176, 108)]), bk, line=False)
        p.blob(166, 76, 7, 5, bk, line=False)

    def hpat(p):
        oval(p, 142, 140, 14, 30, ol, line=False)
        dots(p, along(hw, 2, 5, 6, .16, (134, 120)), 4.4, bk)
        dots(p, along(hw, 2, 5, 8, .05, (134, 120)), 2.4, bk)
        edge(p, hw, 2, 5, 3, bk)
    lep(p, fw, hw, org, org, fpat, hpat, body="#3a3028", fur="#8a7a60", ant="club", fw_line="#5a3a22", hw_line="#5a3a22")


@fly("swallowtail", "Swallowtail")
def swallowtail(p):
    # yellow with black veins, the forewing's base dusted black and its costa barred black; a broad black band down the
    # outer edges with yellow spots in it; blue scales in the hindwing's band, a red eye at its inner corner; black tails
    yel, bk, blu, red = "#f2d23a", "#1e1a18", "#4a7ad0", "#d8341e"
    fw, hw = WINGS["papilio"]

    def fpat(p):
        oval(p, 140, 98, 16, 22, bk, line=False)
        bars(p, [((164, 52), (170, 80), 10, 8), ((186, 44), (190, 70), 8, 6), ((206, 38), (206, 62), 8, 6)], bk)
        veins(p, (134, 96), [(232, 42), (236, 64), (226, 94), (206, 120), (174, 128)], bk, 1.4)
        edge(p, fw, 2, 6, 16, bk)
        dots(p, along(fw, 3, 6, 7, .08), 3.6, yel)
        dots(p, along(fw, 3, 6, 7, .015), 1.8, yel)

    def hpat(p):
        oval(p, 138, 138, 9, 26, bk, line=False)
        veins(p, (134, 118), [(206, 140), (214, 164), (208, 190), (194, 204), (168, 212)], bk, 1.4)
        edge(p, hw, 2, 12, 18, bk)
        dots(p, along(hw, 2, 5, 5, .14, (134, 120)), 3.8, blu)
        dots(p, along(hw, 2, 5, 5, .03, (134, 120)), 3.6, yel)
        eyespot(p, 152, 200, 8, [bk, red, red])
    lep(p, fw, hw, yel, yel, fpat, hpat, body=bk, abd="#3a3420", ant="club", fw_line=bk, hw_line=bk)


@fly("scarce-swallowtail", "Scarce swallowtail")
def scarce_swallowtail(p):
    # pale cream barred black like a tiger: wedge bars from the forewing's costa, running on across the hindwing; the
    # hindwing's edge black with blue lunules, an orange eye with blue at its inner corner, very long black tails
    # tipped white
    cr, bk, blu, org = "#f2ecd2", "#1e1a18", "#6a8ad8", "#f0901e"
    fw, hw = WINGS["iphiclides"]

    def fpat(p):
        bars(p, [((146, 70), (144, 114), 7, 9), ((166, 56), (166, 122), 9, 11), ((184, 46), (186, 120), 8, 6),
                 ((204, 38), (196, 96), 12, 6), ((222, 32), (212, 70), 10, 6)], bk)
        edge(p, fw, 3, 6, 10, "#4a4440")
        edge(p, fw, 3, 6, 4, bk)

    def hpat(p):
        bars(p, [((150, 112), (154, 190), 8, 4), ((136, 118), (140, 196), 9, 8)], bk)
        edge(p, hw, 2, 12, 12, bk)
        dots(p, along(hw, 3, 6, 5, .06, (134, 120)), 2.8, blu)
        eyespot(p, 158, 198, 8, [bk, org, org, blu])
        p.path(leaf_d((182, 218), (182, 246), 5), WHITE, line=False)
    lep(p, fw, hw, cr, cr, fpat, hpat, body="#2a2622", abd="#d8d0b8", ant="club", fw_line="#3a3632", hw_line="#3a3632")


def _zebra_longwing(p):
    # long, narrow BLACK wings striped lemon yellow: three bands on the forewing (along its front from the base, along
    # its middle from the base, and a broken band toward the tip), one band across the hindwing and a row of small
    # yellow dots by its edge; very long antennae; a slim body
    bk, yel = "#1a1614", "#f4e04a"
    fw, hw = WINGS["heliconius"]

    def fpat(p):
        p.path(leaf_d((140, 82), (204, 56), 9, .05), yel, line=False)
        p.path(leaf_d((142, 96), (206, 82), 11, .04), yel, line=False)
        dots(p, [(214, 62), (224, 58), (232, 62), (222, 70)], 4.2, yel)

    def hpat(p):
        p.path(leaf_d((140, 116), (214, 130), 12, .06), yel, line=False)
        dots(p, along(hw, 2, 5, 8, .07, (134, 112)), 1.8, yel)
    lep(p, fw, hw, bk, bk, fpat, hpat, body=bk, ant="club", ant_len=1.3, abd_len=64, abd_w=6, fw_line="#000", hw_line="#000",
        mark=lambda p, d, y0, L: dots(p, [(124, y0 + 8 + i * 9) for i in range(6)], 1.5, yel))


@fly("zebra-longwing", "Zebra longwing")
def zebra_longwing(p):
    _zebra_longwing(p)


bug("zebra-longwing", "Zebra longwing", note=TOP)(zebra_longwing)


@bug("white-admiral", "White admiral", note=TOP)
def white_admiral(p):
    # velvet black-brown with a WHITE BAND across both wings -- broken into spots on the forewing, a few more white
    # spots toward its tip; a row of small dark spots inside the hindwing's edge; the fringe chequered black and white
    bk, wh = "#2a2420", "#f6f2ea"
    fw, hw = WINGS["nymphalid"]

    def fpat(p):
        for x, y, rx, ry in ((172, 120, 12, 8), (188, 103, 10, 7.4), (200, 87, 8, 6.4), (208, 72, 5.6, 5)):
            oval(p, x, y, rx, ry, wh, rot=-52, line=False)
        dots(p, [(220, 52), (230, 58), (212, 62)], 3, wh)
        stamp(p, "M-1.6,-2h3.2v4h-3.2z", along(fw, 3, 7, 10, .0), wh)

    def hpat(p):
        p.path(smooth([(168, 116), (192, 120), (184, 158), (170, 198), (154, 194), (160, 156)]), wh, line=False)
        dots(p, along(hw, 2, 5, 6, .14, (134, 120)), 2.6, "#141010")
        stamp(p, "M-1.6,-2h3.2v4h-3.2z", along(hw, 2, 6, 11, .0, (134, 120)), wh)
    lep(p, fw, hw, bk, bk, fpat, hpat, body="#2a2420", fur="#4a4038", ant="club", ant_col="#2a2420")


# ======================================================================================================================
# reptiles and a frog (side view)
# ======================================================================================================================
@bug("thorny-devil", "Thorny devil")
def thorny_devil(p):
    # a small squat lizard: drawn a fifth larger about the middle of its feet, so it fills the frame like the others
    with p.group("translate(136 228) scale(1.2) translate(-136 -228)"):
        _thorny_devil(p)


def _thorny_devil(p):
    # the Australian desert agamid: squat and wide, EVERY part covered in conical spines -- big ones along the back
    # and flanks, a big horn over each eye, a spiny 'false head' knob on the nape; sandy ochre and rust blotched dark
    # red-brown, a pale stripe down the back; the tail short and spiny, held up
    sand, rust, dk, pale = "#d8a058", "#b0582a", "#6a3220", "#f0d49a"
    legs = [((182, 178), (172, 198), (192, 226), 1), ((106, 184), (126, 202), (100, 226), -1)]

    def pat(p, tb):
        blotches(p, tb, [(.24, -.2, 12, 9), (.36, .1, 10, 8), (.46, -.3, 11, 8), (.56, .15, 9, 7), (.7, -.2, 8, 6),
                         (.84, -.1, 6, 5)], rust)
        blotches(p, tb, [(.3, -.55, 6, 4), (.42, .3, 6, 4), (.52, -.6, 6, 4), (.64, .3, 5, 4)], dk)
        p.path(tb.strip_d(.2, .9, -.85, -.62, 10), pale, line=False)
        stamp(p, "M-2.6,1 L0,-5 L2.6,1Z", [tb.at(.18 + i * .028, -.4 + (i * 7 % 9) / 7.5) for i in range(26)], shade(sand, .12),
              line=outline(sand), width=1.2)
    tb = lizard(p, snout=(238, 172), head_len=32, head_h=18, neck=(204, 168), trunk=((178, 160), (122, 160)), vent=(92, 172),
                tail=((70, 166), (50, 148), (38, 128)), body_w=27, neck_w=17, tail_w=10, col=sand, belly=pale, legs=legs,
                leg=sand, legw=13, toes=5, pat=pat, eye_r=3.4, eye_col="#2a1a10", snout_w=6, jowl=1.0, dy=18)
    # big spines on the outline: along the back and the tail, under the flank, one over the eye, the nape knob
    sp = ""
    for i in range(22):
        s = .14 + i * .038
        x, y = tb.at(s, -1.0)
        nx, ny = tb.at(s, -1.6)
        L = 9 if i % 2 else 6
        dx, dy = nx - x, ny - y; l = math.hypot(dx, dy) or 1
        ax, ay = -dy / l * 3.4, dx / l * 3.4
        sp += poly([(x - ax, y - ay), (x + dx / l * L, y + dy / l * L), (x + ax, y + ay)])
    for s in (.3, .5, .7):
        x, y = tb.at(s, .95)
        sp += poly([(x - 3, y), (x, y + 6), (x + 3, y)])
    p.path(sp, sand, width=1.8)
    p.circle(196, 170, 9, sand, width=2.2)                                                       # the false head
    p.path(poly([(190, 166), (190, 152), (196, 164)]) + poly([(198, 164), (204, 150), (204, 166)]), sand, width=1.8)
    p.path(poly([(220, 174), (222, 158), (228, 174)]), sand, width=1.8)                          # the horn over the eye


@bug("tuatara", "Tuatara", note="not a lizard: the last of the rhynchocephalians (New Zealand)")
def tuatara(p):
    # olive-grey speckled pale yellow; a BIG deep head with a short blunt snout and a big dark eye; a crest of pale
    # triangular spines from the nape down the back and on along the tail; sturdy sprawled legs with clawed toes
    ol, spk = "#6a6c4a", "#d8cc7a"
    legs = [((180, 170), (170, 192), (190, 226), 1), ((100, 178), (122, 198), (94, 226), -1)]

    def pat(p, tb):
        stamp(p, circle_d(1.8), [tb.at(.08 + i * .021, -.8 + (i * 5 % 11) / 6.5) for i in range(40)], spk)
        for i in range(6):
            s = .62 + i * .06
            p.path(tb.band_d(s, s + .025, -1.4, .2), shade(ol, -.2), line=False)
    lizard(p, snout=(244, 152), head_len=48, head_h=26, neck=(186, 160), trunk=((160, 156), (118, 160)), vent=(90, 172),
           tail=((60, 186), (34, 198), (14, 212)), body_w=21, neck_w=17, tail_w=13, col=ol, belly="#9a9a72", legs=legs,
           legw=12, toes=5, pat=pat, eye_r=6, eye_col="#1a1410", eye_ring=shade(ol, -.15), snout_w=8, jowl=1.2,
           crest=(.17, .9, 9, 18), crest_col="#e6dcb0")


@bug("wall-lizard", "Common wall lizard")
def wall_lizard(p):
    # slender and flat, SPRAWLING: the upper legs out sideways, elbows and knees bent, the toes splayed, the belly
    # near the ground; brown back, a pale line down each side, the flanks dark with a pale-spotted net pattern, a
    # pale orange belly; a short neck, a slim pointed head, the long tapering tail two thirds of its length
    br, dk, pale, bel = "#8a7454", "#3e3024", "#e4d4b0", "#e8b47a"
    legs = [((198, 202), (214, 196), (222, 226), 1), ((132, 206), (150, 198), (152, 228), -1)]

    def pat(p, tb):
        p.path(tb.strip_d(.04, .7, -.45, .55, 12), dk, line=False)
        stamp(p, circle_d(2.4), [tb.at(.08 + i * .018, (-.2, .3, .05)[i % 3]) for i in range(34)], "#b8a47a")
        p.stroke(tb.line_d(.05, .62, -.5, 10), pale, 2.2)
        p.stroke(tb.line_d(.06, .5, -.95, 8), shade(br, -.25), 1.6)
    lizard(p, snout=(246, 186), head_len=32, head_h=15, neck=(212, 192), trunk=((194, 194), (150, 198)), vent=(124, 204),
           tail=((90, 214), (56, 220), (26, 224), (8, 226)), body_w=14, neck_w=11, tail_w=9, col=br, belly=bel, belly_k=.5,
           legs=legs, legw=10, toes=5, pat=pat, eye_r=3.2, eye_col="#2a1a10", snout_w=3.4, far_dx=(-10, -5))


@bug("viper", "Adder", note="the common European viper, resting")
def viper(p):
    # the adder at rest, lying FLAT in a loose S-loop along the ground (seen a little from above), only the head and
    # neck raised a little: stout, tapering smoothly to a short thin tail; the neck narrower than body and head, the
    # head a broad flat spade with a dark V; grey with the bold black ZIGZAG down the back, a plain paler belly edge,
    # a coppery-red eye with a vertical pupil
    gr, bk, bel = "#a8a294", "#1e1a18", "#d8d2c4"
    p.shadow(126, 220, y=228, h=12)
    spine = [(194, 158), (178, 170), (150, 180), (112, 182), (76, 176), (48, 178), (30, 194), (42, 214), (80, 224), (124, 226),
             (166, 222), (198, 216), (216, 212)]
    ws = [8, 11, 15, 17, 18, 18, 18, 17, 16, 14, 10, 4, 0]

    def pat(p, tb):
        z = [(*tb.at(.04 + i * .026, (.45 if i % 2 else -.45)), 0) for i in range(34)]
        p.stroke(open_d(z), bk, 6)
    coil_body(p, spine, ws, gr, bel, pat)

    def hpat(p, H):
        p.stroke(open_d([H(.12, -.75), H(.5, -.15), H(.12, .45)], t=.2), bk, 4)
        p.stroke(open_d([H(-.1, -.1), H(.15, -.15)]), bk, 4)
    wedge_head(p, (190, 158), -16, 46, 16, gr, jowl=1.4, eye_at=(.62, -.42), eye_r=4, eye_col="#b8461e", pupil=True,
               pat=hpat, chin=bel)


@bug("turtle", "Red-eared slider")
def turtle(p):
    # a pond turtle, streamlined: a LOW smooth oval carapace, olive-green with yellow streaks on each scute and a
    # yellow-edged rim; the head and neck stretched forward, green striped yellow with the RED patch behind the eye;
    # webbed paddle feet with long claws, the front ones longest
    ol, yel, sk = "#4e5e2c", "#e2cc4a", "#5a6a30"
    p.shadow(126, 220, h=9)
    far = shade(sk, -.28)

    def foot(a, b, c, col, claw):
        p.path(limb_d(a, b, 16, 13), col, width=2.6)
        web = smooth([(b[0] - 9, b[1] - 6), (b[0] + 9, b[1] - 6), (c[0] + 6, c[1] - 2), (c[0], c[1] + 4), (b[0] - 12, b[1] + 4)])
        p.path(web, col, width=2.4)
        s = "".join("M%s,%s l%s,%s " % (f(c[0] - 6 + i * 5), f(c[1] + (i % 2)), f(claw if c[0] > b[0] else -claw), f(1)) for i in range(4))
        p.stroke(s, "#2a2a1a", 1.8)
    foot((64, 196), (52, 214), (30, 222), far, 6)
    foot((170, 196), (188, 212), (214, 222), far, 9)
    neck = smooth([(176, 188), (200, 174), (220, 166), (240, 166), (250, 176), (242, 188), (220, 192), (196, 202)])
    with painted(p, neck, sk):
        p.stroke(open_d([(180, 196), (206, 182), (230, 176), (250, 180)]) + " " + open_d([(188, 202), (212, 190), (242, 188)]),
                 yel, 2.6)
        p.path(leaf_d((214, 174), (232, 172), 7), "#d42a1e", line=False)
    p.eye(234, 171, 3.4, iris="#c8a030")
    p.stroke(open_d([(250, 181), (242, 183), (234, 181)]), outline(sk), 1.8)
    d = smooth([(28, 196), (40, 166), (80, 146), (126, 140), (172, 146), (204, 166), (212, 194), (196, 204), (44, 204)])
    with painted(p, d, ol):
        p.path(smooth([(20, 186), (220, 182), (220, 210), (20, 210)]), shade(ol, -.12), line=False)
        s = ""
        for i in range(1, 4):
            x = 28 + 184 * i / 4
            s += open_d([(x, 196), (x + (126 - x) * .25, 168), (x + (126 - x) * .45, 144)]) + " "
        s += open_d([(40, 184), (126, 178), (206, 184)]) + " " + open_d([(64, 164), (126, 156), (186, 164)])
        p.stroke(s, shade(ol, -.3), 2.2)
        s = ""
        for i in range(4):
            cx = 28 + 184 * (i + .5) / 4
            s += open_d([(cx - 6, 190), (cx + 2, 176), (cx - 2, 164)]) + " "
        p.stroke(s, yel, 2.4)
        p.stroke(open_d([(28, 196), (126, 200), (212, 194)]), yel, 5)
    foot((74, 198), (62, 214), (38, 226), sk, 6)
    foot((166, 198), (184, 214), (218, 226), sk, 10)


@bug("tree-frog", "European tree frog")
def tree_frog(p):
    # leaf green, smooth and glossy, a cream belly; the DARK SIDE STRIPE from the nostril through the eye and the
    # eardrum along the flank to the groin, edged pale above, hooking up in a loop at the hip; big gold eyes; long
    # fingers and toes ending in round sticky discs
    gr, dk, pale = "#5cb42e", "#4a3a22", "#e8e0a8"

    def pat(p, bd, T):
        P = lambda pts: [T(*q) for q in pts]
        p.stroke(open_d(P([(238, 136), (214, 126), (190, 136), (150, 140), (104, 156), (74, 178), (66, 162), (80, 150)])), pale, 9)
        p.stroke(open_d(P([(238, 140), (214, 130), (190, 140), (150, 144), (104, 160), (74, 182), (64, 166), (78, 154)])), dk, 5)
        p.path(leaf_d(T(130, 116), T(190, 108), 6), WHITE, line=False, opacity=.5)
    frog(p, gr, "#f2ecc8", pat=pat, pads=True, eye_col="#d8a83a", pupil="h", tymp="#4a5a22")


# ======================================================================================================================
# a tick, a wasp, a beetle (side view)
# ======================================================================================================================
@bug("tick", "Castor bean tick", note="a female, seen from above: ticks are arachnids -- eight legs, no waist")
def tick(p):
    # the female sheep tick from above: a flat teardrop body with no waist, red-brown, the small black SCUTUM shield
    # behind the mouthparts; the small capitulum sticking forward with its two club palps; eight black jointed legs,
    # four a side, the front pairs angled forward, the rear pairs back
    rb, sc, lg = "#a8442a", "#1e1614", "#1e1614"
    with mirrored(p):
        for hip, knee, foot in (((140, 104), (176, 80), (204, 46)), ((144, 114), (190, 104), (226, 84)),
                                ((146, 126), (194, 138), (228, 162)), ((142, 138), (180, 172), (206, 212))):
            spider_leg(p, hip, knee, foot, lg, 7.5)
        p.path(leaf_d((132, 92), (138, 58), 9, -.1, .8), shade(sc, .15), width=2.2)                      # a palp
    p.path(smooth([(116, 92), (140, 92), (138, 74), (128, 66, 0), (118, 74)]), shade(sc, .25), width=2.2)  # the hypostome
    bd = smooth([(128, 92), (156, 100), (170, 130), (166, 172), (148, 204), (128, 212), (108, 204), (90, 172), (86, 130), (100, 100)])
    with painted(p, bd, rb):
        p.path(smooth([(128, 112), (152, 120), (156, 160), (142, 196), (128, 200), (114, 196), (100, 160), (104, 120)]),
               shade(rb, .1), line=False)
        p.stroke("M128,150 l0,48 M116,162 l-4,26 M140,162 l4,26", shade(rb, -.25), 2)
        oval(p, 110, 150, 6, 18, WHITE, rot=10, line=False, opacity=.25)
    p.path(smooth([(128, 88), (148, 96), (150, 116), (138, 134), (128, 138), (118, 134), (106, 116), (108, 96)]), sc, width=2.4)
    p.path(smooth([(118, 96), (138, 96), (136, 86), (120, 86)]), shade(sc, .2), width=2)                 # the basis


@bug("wasp", "Common wasp")
def wasp(p):
    # the worker: smooth, glossy, nearly hairless in warning colours -- the gaster yellow with a black band at the
    # front of each ring and a black dot beside it, the pinched waist, a black thorax with yellow lines on its front
    # edge and yellow spots behind; a yellow face, kidney-shaped eyes, black elbowed antennae; smoky wings folded
    # lengthwise along the back; yellow legs, a sting at the tip
    yel, bk = "#f4c818", "#1c1816"
    p.shadow(132, 200, h=8)
    lg = Legs([(176, 160), (160, 164), (148, 162)], [(196, 186), (160, 194), (122, 184)], [(216, 230), (168, 230), (96, 230)],
              "#e0aa1a", 5.2, tar=14)
    lg.far(p)
    tb = seg_abdomen(p, (136, 150), (22, 178), 12, 36, yel, n=5, bands_col=bk, band_k=(0, .38), bulge=4)
    with clipd(p, tb.d):
        stamp(p, circle_d(4), [tb.at(.16 + i * .17, -.15) for i in range(5)], bk)
    p.shape([(26, 174), (10, 180, 0), (26, 182)], bk)
    p.circle(140, 150, 7, bk)                                                                   # the waist
    th = ellipse_d(168, 138, 30, 26)
    with painted(p, th, bk):
        p.stroke(open_d([(190, 120), (196, 136), (192, 154)]), yel, 4)
        dots(p, [(154, 118), (142, 128), (170, 114)], 4, yel)
        oval(p, 172, 118, 14, 4, WHITE, rot=-8, line=False, opacity=.3)
    hd = ellipse_d(210, 146, 20, 24, 10)
    with painted(p, hd, yel):
        p.path(smooth([(196, 120), (226, 124), (230, 136), (212, 138), (196, 140)]), bk, line=False)
        p.path(smooth([(214, 150), (222, 142), (226, 156), (220, 164)]), bk, line=False)
    ceye(p, 204, 144, 8, 16, "#2a1e16", rot=10)
    antenna(p, [(220, 128), (230, 104), (244, 112), (248, 128)], "elbow", bk, w=3)
    p.stroke("M222,166 l8,10 M216,168 l4,10", "#3a2a10", 3)
    wing(p, (160, 118), (44, 150), 18, "#c8b88a", .6, 3, bend=.04)
    wing(p, (164, 116), (52, 142), 22, "#c8b88a", .55, 3, bend=.05)
    lg.near(p)


@bug("woodworm-beetle", "Furniture beetle", note="the common furniture beetle, whose grubs are the woodworm")
def woodworm_beetle(p):
    # slender and cylindrical, mid-brown under fine pale hair; the pronotum a HOOD with a raised hump, the head tucked
    # under it, looking down; rows of small pits along the wing cases; the antennae with the last three segments long;
    # short legs
    br, hood = "#8a5a34", "#7a4e2c"

    def pat(p, geo):
        x0, x1, yb, h = geo["ex0"], geo["ex1"], geo["yb"], geo["h"]
        pts = []
        for r in range(5):
            y = yb - h * (.16 + r * .17)
            pts += [(x, y + (x - x0) * .04 * (r - 2) / 2) for x in range(int(x0) + 14 + r * 3, int(x1) - 6, 9)]
        stamp(p, circle_d(1.7), pts, shade(br, -.35))
        p.path(smooth([(x0, yb - h), (x1, yb - h), (x1, yb - h * .7), (x0, yb - h * .6)]), "#c8a888", line=False, opacity=.3)

    def pro_pat(p, geo):
        stamp(p, circle_d(1.7), [(geo["px0"] + 10 + i * 9, geo["yb"] - 40 - (i % 2) * 14) for i in range(6)], shade(hood, -.35))
    geo = beetle(p, x0=22, x1=222, yb=168, h=78, el=br, pro=hood, head=shade(br, -.1), leg=shade(br, -.1), ant=None,
                 pro_len=.27, head_len=.1, pro_h=.96, head_h=.4, peak=.45, rear=.6, pat=pat, pro_pat=pro_pat, gloss=.2,
                 legw=6, tar=10, eye_col="#1a1410")
    # the hood: the pronotum a rounded humped cowl rising from the wing cases' line over the tucked-in head
    px0, px1, yb, h = geo["px0"], geo["px1"], geo["yb"], geo["h"]
    cowl = smooth([(px0 - 8, yb - h * .86), (px0 + (px1 - px0) * .4, yb - h * 1.1), (px1 + 4, yb - h * .82),
                   (px1 + 10, yb - h * .3), (px1 + 4, yb + 2), (px0 - 4, yb + 3)])
    with painted(p, cowl, hood):
        p.path(smooth([(px0 - 10, yb - 8), (px1 + 12, yb - 16), (px1 + 12, yb + 8), (px0 - 10, yb + 8)]), shade(hood, -.18), line=False)
        pro_pat(p, geo)
        oval(p, px0 + (px1 - px0) * .45, yb - h * .9, 14, 4, WHITE, rot=-8, line=False, opacity=.25)
    ex, ey = geo["eye"]
    ceye(p, px1 + 10, yb - h * .12, 5, 6, "#1a1410")
    # the antenna: small beads, then three long segments, hanging forward
    ex, ey = px1 + 8, yb - h * .2
    bx, by = ex + 8, ey + 8
    stamp(p, circle_d(2.6), [(bx + i * 1.2, by + i * 3.6) for i in range(8)], shade(br, -.25))
    for i in range(3):
        a = (bx + 12 + i * 3, by + 34 + i * 11)
        oval(p, a[0], a[1], 3.4, 6.4, shade(br, -.25), rot=-14, width=1.6)
