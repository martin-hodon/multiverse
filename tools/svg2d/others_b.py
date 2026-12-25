"""others_b.py -- the 2D "others", second batch (grass snake .. termite): insects, spiders and their kin, a leech, a
slug and a snail, reptiles and a frog, drawn on buglib's anatomy (+ buglib2's horns, rattle, shell, pincers). Insects,
reptiles and amphibians in side view facing right on the ground; butterflies and moths from above, wings spread (and
the louse and the shield bug from above) -- said in each one's note."""
import math
from core import shade, outline, mix, smooth, f, poly, limb_d, leaf_d, ellipse_d
from producelib import stamp, circle_d, oval, clipd
from buglib import (G, WHITE, GLASS, bug, painted, lerp, lp, cr_pts, open_d, Tube, tube, rings, bands, blotches, mirrored,
                    jleg, Legs, antenna, ceye, wing, seg_abdomen, elytra_d, beetle, lep, spider_leg, sprawl, lizard, snake,
                    frog)
from buglib2 import taper_d, taper, rattle, coil, banded, hairs, dots, chela, legs_top, edge_pts, veins, lerp_pt

from others_a import coil_body, s_near, wedge_head
from others_c import swallowtail as _bf_swallowtail, peacock as _bf_peacock

TOP = "seen from above, wings spread"


# ======================================================================================================================
# snakes
# ======================================================================================================================
@bug("grass-snake", "Grass snake", note="the head raised")
def grass_snake(p):
    # olive green lying in loose loops on the ground, one crossing the other, the front third raised on an S of neck;
    # black bars down the flanks, the yellow collar behind the head edged by black crescents, a pale belly; a distinct
    # head broader than the neck, round pupils
    ol, bel = "#6e7c46", "#e8e2c4"
    p.shadow(128, 236, y=226, h=12)
    spine = [(204, 124), (196, 142), (190, 166), (180, 192), (156, 210), (116, 218), (70, 214), (38, 200), (34, 178), (60, 166),
             (104, 168), (146, 184), (166, 206), (150, 226), (110, 232), (70, 230), (40, 226)]
    ws = [8, 9, 10, 12, 13, 14, 14, 14, 14, 14, 13, 12, 11, 9, 6, 3, 0]
    def pat(p, tb):
        p.path(tb.band_d(0, .025, -1.3, 1.3), "#f2d23a", line=False)
        p.path(tb.band_d(.025, .05, -1.3, 1.3), "#141410", line=False)
        s_ = ""
        for i in range(30):
            s = .07 + i * .031
            if s > .95: break
            x0, y0 = tb.at(s, -.75); x1, y1 = tb.at(s + .004, -.2)
            s_ += "M%s,%s L%s,%s " % (f(x0), f(y0), f(x1), f(y1))
            x0, y0 = tb.at(s + .015, .1); x1, y1 = tb.at(s + .017, .55)
            s_ += "M%s,%s L%s,%s " % (f(x0), f(y0), f(x1), f(y1))
        p.stroke(s_, "#1e1e14", 2.6)
    tb = Tube(spine, ws, k=3)
    s0 = s_near(tb, (160, 208))
    coil_body(p, spine, ws, ol, bel, pat, overs=[(s0 - .07, s0 + .07)])
    def hpat(p, H):
        p.path(smooth([H(-.1, -1.1), H(.1, -1.1), H(.12, 1.1), H(-.1, 1.1)]), "#141410", line=False)
    wedge_head(p, (202, 126), -14, 32, 11, ol, jowl=1.1, eye_at=(.62, -.35), eye_r=4, eye_col="#2a2010", pat=hpat,
               chin=bel)


@bug("snake", "Corn snake", note="lying in loose loops")
def snake_(p):
    # slim and orange, lying flat in loose loops with one crossing the other, the head down on the ground: red saddles
    # edged black down the back, small dark blotches low on the flanks, a chequered pale belly; a spearpoint of red
    # stripes on the crown
    org, sad, bel = "#e8904a", "#c8321e", "#f2e8d0"
    p.shadow(128, 236, y=226, h=12)
    spine = [(206, 196), (184, 196), (160, 200), (126, 210), (90, 214), (54, 206), (36, 188), (56, 172), (96, 170), (134, 184),
             (150, 206), (140, 226), (104, 232), (70, 230), (44, 226)]
    ws = [7, 8, 10, 12, 13, 13, 13, 13, 13, 12, 11, 9, 6, 3, 0]
    def pat(p, tb):
        for i in range(18):
            s = .05 + i * .052
            if s > .93: break
            x, y = tb.at(s, -.2)
            oval(p, x, y, 6, tb.w(s) * .55, sad, rot=round(tb.ang(s)), line="#1a1410", width=1.8)
            p.circle(*tb.at(s + .026, .5), 1.8, "#8a2a1a", line=False)
    tb = Tube(spine, ws, k=3)
    s0 = s_near(tb, (146, 202))
    coil_body(p, spine, ws, org, bel, pat, overs=[(s0 - .07, s0 + .07)])
    def hpat(p, H):
        p.path(smooth([H(.9, -.2), H(.4, -.75), H(-.1, -.7), H(-.1, .1), H(.4, -.1)]), sad, line=False)
        p.stroke(open_d([H(.9, -.45), H(.55, -.3), H(.15, .3)]), sad, 2.6)
    wedge_head(p, (204, 196), -4, 30, 10, org, jowl=1.1, eye_at=(.62, -.4), eye_r=3.4, eye_col="#c8641e", pat=hpat,
               chin=bel)


@bug("python", "Burmese python")
def python_(p):
    # massive and heavy in looping coils that cross: tan with a network of big chocolate-brown blotches edged black,
    # the tan showing between them as a pale net; a long head with the dark arrowhead on the crown and a dark stripe
    # through the eye
    tan, blot, edge = "#cfb07a", "#7a5232", "#24180e"
    p.shadow(128, 236, y=226, h=12)
    spine = [(196, 142), (188, 162), (178, 188), (150, 208), (106, 216), (60, 212), (30, 196), (30, 174), (64, 160), (116, 162),
             (166, 174), (206, 194), (226, 214), (206, 230), (170, 232)]
    ws = [9, 11, 15, 19, 22, 23, 23, 23, 23, 22, 20, 16, 11, 5, 0]
    def pat(p, tb):
        for i in range(17):
            s = .05 + i * .056
            if s > .95: break
            w = tb.w(s)
            for kk, rx, ry in ((-.35 if i % 2 else .1, 10, w * .55),):
                x, y = tb.at(s, kk)
                oval(p, x, y, rx, ry, blot, rot=round(tb.ang(s)) + (14 if i % 2 else -14), line=edge, width=2.6)
            if i % 2 == 0:
                x, y = tb.at(s + .028, .72)
                oval(p, x, y, 5, w * .2, blot, rot=round(tb.ang(s)), line=edge, width=2)
    tb = Tube(spine, ws, k=3)
    s0 = s_near(tb, (196, 188))
    coil_body(p, spine, ws, tan, "#eee2c0", pat, overs=[(s0 - .07, s0 + .07)])
    def hpat(p, H):
        p.path(smooth([H(.95, -.2), H(.3, -.8), H(-.1, -.7), H(-.1, .2), H(.4, 0)]), blot, line=False)
        p.stroke(open_d([H(.85, -.55), H(.55, -.4), H(.2, .4)]), edge, 2.6)
    wedge_head(p, (194, 144), -30, 40, 14, tan, jowl=1.2, eye_at=(.62, -.5), eye_r=3.4, eye_col="#a8783a", pupil=True,
               pat=hpat, chin="#eee2c0")


@bug("rattlesnake", "Western diamondback rattlesnake", note="coiled on guard, the rattle raised")
def rattlesnake(p):
    # coiled on the ground in an S with the loops crossing, the neck raised in a tight S and the broad flat triangular
    # pit-viper head poised on its thin neck; grey-brown with dark diamonds edged pale down the back; the tail's
    # black-and-white rings and the rattle held up out of the coil
    gb, dia = "#a8967a", "#5e4a36"
    p.shadow(128, 236, y=226, h=12)
    spine = [(188, 120), (176, 136), (184, 156), (200, 176), (190, 200), (150, 214), (96, 218), (52, 208), (36, 188), (58, 170),
             (104, 168), (150, 180), (168, 200), (150, 222), (112, 226), (88, 214), (80, 190), (82, 166), (88, 148)]
    ws = [6, 7, 8, 10, 13, 15, 16, 16, 16, 15, 14, 13, 11, 9, 7, 6, 5, 4, 3]
    def pat(p, tb):
        for i in range(20):
            s = .1 + i * .05
            if s > .76: break
            a, b = tb.at(s, 0), tb.at(s + .044, 0)
            m, n = tb.at(s + .022, -.75), tb.at(s + .022, .75)
            p.path(poly([a, m, b, n]), dia, line="#ece0c4", width=2.2)
        for i in range(5):
            s = .82 + i * .036
            p.path(tb.band_d(s, s + .02, -1.4, 1.4), "#1a1816", line=False)
            p.path(tb.band_d(s + .02, s + .04, -1.4, 1.4), "#f0ece4", line=False)
    tb = Tube(spine, ws, k=3, ends=(False, False))
    s0 = s_near(tb, (164, 210))
    coil_body(p, spine, ws, gb, "#e6dcc2", pat, overs=[(s0 - .06, s0 + .06), (.9, 1)])
    rattle(p, tb.at(1, 0), -75, 6, "#d8c49a", size=8)
    def hpat(p, H):
        p.stroke(open_d([H(.95, -.55), H(.55, -.3), H(.1, .4)]), "#3a2e22", 3)
        p.stroke(open_d([H(.95, -.85), H(.55, -.62), H(.05, 0)]), "#ece0c4", 2)
    wedge_head(p, (186, 122), -16, 34, 15, gb, jowl=1.45, eye_at=(.6, -.5), eye_r=3.4, eye_col="#b88a3a", pupil=True,
               pat=hpat, chin="#e6dcc2")


# ======================================================================================================================
# lizards
# ======================================================================================================================
@bug("green-iguana", "Green iguana")
def green_iguana(p):
    # big and green, the row of tall spines down the neck and back, the great dewlap under the throat with its spiked
    # front edge, the round pale cheek scale, the tail banded black, long clawed toes
    gr = "#5a9a3a"
    legs = [((184, 168), (172, 192), (194, 226), 1), ((108, 176), (130, 196), (100, 226), -1)]
    def pat(p, tb):
        for i in range(5):
            s = .6 + i * .08
            p.path(tb.band_d(s, s + .035), "#2a3a1e", line=False)
        for i in range(4):
            s = .3 + i * .07
            p.path(tb.band_d(s, s + .02, -1.4, .2), shade(gr, -.25), line=False, opacity=.6)
    tb = lizard(p, snout=(244, 128), head_len=46, head_h=22, neck=(192, 146), trunk=((166, 154), (128, 160)), vent=(96, 170),
                tail=((64, 186), (36, 200), (18, 216), (10, 230)), body_w=21, neck_w=15, tail_w=12, col=gr, belly="#a8cc6a",
                belly_k=.5, legs=legs, legw=11, pat=pat, eye_r=3.8, eye_col="#c8782a", eye_ring=shade(gr, .2),
                crest=(.12, .55, 11, 12), crest_col="#7ab84a", snout_w=6, dy=10, toes=5)
    a, b = tb.at(.05, .9), tb.at(.17, .9)
    d = smooth([a, (a[0] - 4, a[1] + 16, 0), (lerp(a[0], b[0], .45), a[1] + 30), (b[0] - 2, b[1] + 10), b])
    with painted(p, d, "#7ab04a"):
        p.stroke("".join("M%s,%s l%s,%s " % (f(a[0] - 4 + i * 2), f(a[1] + 4 + i * 5), f(-3), f(1)) for i in range(4)), "#3a5a2a", 2)
    c = tb.at(.11, .35)
    p.circle(c[0], c[1], 6, "#dcd8b8", line=outline("#dcd8b8"), width=1.6)


@bug("monitor", "Nile monitor")
def monitor(p):
    # long and powerful, the neck held up, the long narrow head, the forked tongue out; dark olive-grey with bands of
    # yellow spots across the back and yellow bars on the long tail; strong clawed legs
    ol, yel = "#3e4434", "#d8c44a"
    legs = [((180, 168), (170, 192), (192, 226), 1), ((104, 180), (126, 198), (96, 226), -1)]
    def pat(p, tb):
        pts = []
        for i in range(6):
            s = .22 + i * .06
            pts += [tb.at(s, k) for k in (-.8, -.4, 0, .4)]
        dots(p, pts, 2.6, yel)
        for i in range(6):
            s = .6 + i * .065
            p.path(tb.band_d(s, s + .025, -1.4, .4), yel, line=False)
        p.stroke(tb.line_d(.02, .1, -.2, 3), yel, 2.4)
    tb = lizard(p, snout=(244, 120), head_len=44, head_h=17, neck=(192, 142), trunk=((164, 154), (124, 162)), vent=(90, 174),
                tail=((60, 190), (32, 206), (16, 220), (8, 230)), body_w=19, neck_w=13, tail_w=12, col=ol, belly="#b8b07a",
                belly_k=.6, legs=legs, legw=11, pat=pat, eye_r=3.2, eye_col="#8a6a2a", snout_w=4.5, dy=12, toes=5)
    x, y = tb.at(0, .1)
    p.stroke("M%s,%s l12,2 l6,-5 M%s,%s l6,4" % (f(x), f(y), f(x + 12), f(y + 2)), "#5a5a8a", 2.2)


@bug("skink", "Five-lined skink", note="the young, with its bright blue tail")
def skink(p):
    # a smooth shiny cylinder of a lizard, no waist, short legs: black-brown with five cream stripes from the snout down
    # the back, and the electric-blue tail of the young
    bk, cr, bl = "#2a2420", "#eee2b0", "#2a7ad8"
    legs = [((178, 176), (170, 196), (186, 226), 1), ((100, 182), (118, 200), (94, 226), -1)]
    def pat(p, tb):
        for k in (-.75, -.35, .1):
            p.path(tb.strip_d(.02, .56, k - .08, k + .08, 16), cr, line=False)
        p.path(tb.band_d(.54, 1), bl, line=False)
        p.path(tb.strip_d(.56, 1, -.6, -.2, 10), "#6ab0f0", line=False, opacity=.6)
    lizard(p, snout=(240, 158), head_len=36, head_h=17, neck=(198, 164), trunk=((170, 166), (128, 168)), vent=(94, 176),
           tail=((64, 190), (36, 204), (18, 216), (8, 226)), body_w=15, neck_w=14, tail_w=12, col=bk, belly="#5a5048",
           belly_k=.6, legs=legs, legw=8, pat=pat, eye_r=3, eye_col="#1a1410", snout_w=5, jowl=.95, dy=12)


@bug("slowworm", "Slow worm", note="a legless lizard")
def slowworm(p):
    # smooth and glossy like polished bronze, the same girth from head to tail; copper-brown above with a thin dark line
    # down the back, darker sides, a small head with eyelids (a lizard's), the short notched tongue
    br = "#a8743e"
    spine = [(240, 178), (218, 178), (196, 190), (168, 206), (134, 206), (108, 190), (82, 182), (54, 192), (32, 208),
             (16, 220), (6, 228)]
    def pat(p, tb):
        p.path(tb.strip_d(.04, 1, .25, 1.5, 16), "#4a3220", line=False)
        p.stroke(tb.line_d(.08, .98, -.25, 16), "#4a3220", 1.8)
        p.path(tb.strip_d(.04, 1, -.85, -.45, 16), WHITE, line=False, opacity=.3)
    tb = snake(p, spine, w=13, col=br, belly=None, pat=pat, head_w=12, head_len=26, eye_k=-.3, eye_r=3, eye_col="#6a3a1a",
               tail_w=4, tongue="#c84040", shadow=(130, 226, 236, 8))
    x, y = tb.at(.035, -.3)
    p.stroke("M%s,%s q4,-3 8,0" % (f(x - 4), f(y - 2)), "#5a3a20", 1.4)


# ======================================================================================================================
# amphibians
# ======================================================================================================================
@bug("poison-dart-frog", "Dyeing poison dart frog", note="the blue 'azureus' form")
def poison_dart_frog(p):
    # sitting up: brilliant sky-blue, the back and head spotted black, the legs deep cobalt with small black spots, the
    # big black eye, round toe pads
    sky, cob = "#3a8ae0", "#1a3a9a"
    def pat(p, bd, T):
        for x, y, r in ((150, 116, 7), (120, 128, 6), (172, 124, 5), (96, 150, 7), (136, 148, 5), (74, 178, 6),
                        (200, 128, 4), (110, 174, 5)):
            p.blob(*T(x, y), r, r * .85, "#0e1020", line=False)
    def legpat(p, T):
        for x, y in ((80, 180), (110, 170), (96, 200), (128, 192)):
            p.circle(*T(x, y), 4, "#0e1020", line=False)
    frog(p, sky, "#2a5ac0", leg=cob, pat=pat, legpat=legpat, eye_col="#0e0e14", pupil="r", pads=True)


# ======================================================================================================================
# beetles
# ======================================================================================================================
@bug("ground-beetle", "Violet ground beetle")
def ground_beetle(p):
    # long and black with a violet sheen, the wing cases and the heart-shaped pronotum rimmed bright violet-blue, a
    # narrow head with strong sickle jaws, thread antennae, long running legs
    bk, vi = "#1e1a24", "#7a4ad0"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        p.stroke(open_d([(x0 - 4, yb - h * .1), (lerp(x0, x1, .4), yb - 2), (x1 + 4, yb - 4)]), vi, 9)
        p.stroke(open_d([(x0 + 6, yb - h * .55), (lerp(x0, x1, .5), yb - h * .95), (x1, yb - h * .9)]), "#3a2a5a", 3)
    def ppat(p, g):
        p.stroke(open_d([(g["px0"], g["yb"] - 2), (g["px1"], g["yb"] - 4)]), vi, 8)
    beetle(p, x0=18, x1=236, yb=170, h=70, el=bk, pro=bk, head=bk, leg="#141218", ant="thread",
           ant_pts=[(222, 128), (234, 100), (248, 70)], ant_col="#141218", jaws=True, peak=.5, rear=.4, legw=6.5,
           pro_len=.2, head_len=.13, pro_h=.62, spines=2, tar=18, gloss=.35, pat=pat, pro_pat=ppat, eye_col="#0a0a0a")


@bug("hercules-beetle", "Hercules beetle", note="the male, with his horns")
def hercules_beetle(p):
    # the giant male: olive-khaki wing cases spotted black, a glossy black pronotum whose long horn arches forward
    # over the head (a fringe of rust hair under it), the head's own horn curving up to meet it like pincers
    ol, bk = "#b8a85a", "#141210"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        for x, y, r in ((.2, .5, 6), (.38, .78, 7), (.55, .4, 5), (.66, .72, 6), (.8, .5, 4), (.3, .25, 4)):
            p.circle(lerp(x0, x1, x), yb - h * y, r, "#2a2414", line=False)
    g = beetle(p, x0=12, x1=176, yb=176, h=76, el=ol, pro=bk, head=bk, leg=bk, ant="fan",
               ant_pts=[(168, 156), (176, 150), (180, 144)], ant_col=bk, ant_kw={"n": 3, "size": 3}, pat=pat, peak=.5,
               rear=.5, pro_len=.26, head_len=.12, pro_h=.86, head_h=.36, legw=8, spines=2, gloss=.45, shadow=False)
    p.shadow(130, 236, h=9)
    hx, hy = g["hx1"] - 6, g["yb"] - g["h"] * .32
    taper(p, [(hx - 8, hy + 4), (hx + 20, hy - 2), (hx + 46, hy - 22), (hx + 54, hy - 40)], 7, 1.5, bk)
    for i in range(2): p.circle(hx + 24 + i * 9, hy - 8 - i * 9, 2.4, bk, line=False)
    px = g["px1"] - 10
    top = g["yb"] - g["h"] * .86
    d = taper_d([(px - 30, top + 10), (px + 10, top - 14), (px + 56, top - 16), (px + 86, top + 4), (px + 94, top + 22)], 11, 2)
    with painted(p, d, bk):
        p.stroke(open_d([(px - 10, top + 16), (px + 40, top + 6), (px + 82, top + 18)]), "#b0602a", 7)
    p.path(ellipse_d(px + 20, top - 6, 18, 4, -8, n=10), WHITE, line=False, opacity=.3)


@bug("jewel-scarab", "Jewel scarab", note="Chrysina resplendens, all mirror gold")
def jewel_scarab(p):
    # a rounded, high, convex oval, the whole beetle shining metallic gold -- wing cases, pronotum, head and legs --
    # coppery at the edges, a bright highlight band along its back
    au, cu = "#e0b23a", "#a8702a"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        p.path(smooth([(x0 - 6, yb - h * .3), (x1 + 6, yb - h * .2), (x1 + 6, yb + 10), (x0 - 6, yb + 10)]), cu, line=False, opacity=.7)
        p.path(ellipse_d(lerp(x0, x1, .5), yb - h * .76, (x1 - x0) * .38, h * .1, -3, n=14), "#fff4c0", line=False, opacity=.8)
        p.path(ellipse_d(lerp(x0, x1, .4), yb - h * .5, (x1 - x0) * .2, h * .05, -6, n=10), "#fff4c0", line=False, opacity=.5)
    def ppat(p, g):
        p.path(ellipse_d(lerp(g["px0"], g["px1"], .45), g["yb"] - g["h"] * .62, 14, 5, -10, n=10), "#fff4c0", line=False, opacity=.8)
    beetle(p, x0=22, x1=226, yb=168, h=110, el=au, pro=au, head=au, leg="#c8962e", ant="fan",
           ant_pts=[(214, 142), (226, 130), (232, 118)], ant_col=cu, ant_kw={"n": 3, "size": 4}, pat=pat, pro_pat=ppat,
           peak=.5, rear=.62, pro_len=.18, head_len=.1, pro_h=.66, head_h=.34, legw=7.5, spines=2, gloss=0,
           under="#8a5a20", eye_col="#3a2210")


@bug("ladybird", "Seven-spot ladybird")
def ladybird(p):
    # a glossy round red dome with black spots (one shared on the front, three on each case); the black pronotum with
    # a white patch at each front corner, the small black head with white cheek spots, short black legs
    red, bk = "#e0281e", "#141212"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        for x, y, r in ((.9, .92, 13), (.6, .6, 15), (.3, .82, 12), (.28, .3, 11), (.7, .18, 9)):
            p.circle(lerp(x0, x1, x), yb - h * y, r, bk, line=False)
    def ppat(p, g):
        p.path(ellipse_d(lerp(g["px0"], g["px1"], .78), g["yb"] - g["h"] * .3, 9, 12, 0, n=10), WHITE, line=False)
    def hpat(p, g):
        p.circle(g["hx0"] + 14, g["yb"] - g["h"] * .2, 4, WHITE, line=False)
    beetle(p, x0=24, x1=226, yb=180, h=128, el=red, pro=bk, head=bk, leg=bk, ant="club",
           ant_pts=[(214, 164), (226, 152), (232, 140)], ant_col=bk, ant_kw={"club": (5, 3)}, pat=pat, pro_pat=ppat,
           head_pat=hpat, peak=.48, rear=.72, low=0, pro_len=.16, head_len=.1, pro_h=.46, head_h=.28, legw=7, tar=10,
           gloss=.55, eye_col="#000000")


@bug("leaf-beetle", "Rosemary beetle")
def leaf_beetle(p):
    # a small convex oval, metallic green striped lengthwise with purple-red, a broad shining pronotum, short antennae
    # thickening to the tip, short metallic legs
    gr, pu = "#2e8a52", "#9a2a5a"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        for k in (.2, .48, .76):
            p.stroke(open_d([(x0 - 4, yb - h * k * .5), (lerp(x0, x1, .3), yb - h * k * .95), (lerp(x0, x1, .7), yb - h * k * 1.04),
                             (x1 + 6, yb - h * k)]), pu, 9)
    beetle(p, x0=26, x1=226, yb=172, h=104, el=gr, pro=gr, head=gr, leg="#2a6a44", ant="beads",
           ant_pts=[(214, 140), (228, 126), (238, 108)], ant_col="#2a4a3a", ant_kw={"size": 6}, pat=pat, peak=.5,
           rear=.58, pro_len=.17, head_len=.1, pro_h=.62, head_h=.34, legw=7, gloss=.55, eye_col="#141414")


@bug("longhorn-beetle", "Rosalia longhorn")
def longhorn_beetle(p):
    # long and parallel-sided, velvety ash-blue with black velvet marks (a spot at the shoulder, a broad band mid-way,
    # a spot near the tip), a black patch on the pronotum; the very long antennae banded blue and black with tufts at
    # the joints, swept back
    bl, bk = "#6a9ac8", "#141418"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        p.path(ellipse_d(lerp(x0, x1, .84), yb - h * .6, 14, 18, 0, n=12), bk, line=False)
        p.path(smooth([(lerp(x0, x1, .42), yb - h - 4), (lerp(x0, x1, .6), yb - h - 4), (lerp(x0, x1, .58), yb + 6), (lerp(x0, x1, .44), yb + 6)]), bk, line=False)
        p.path(ellipse_d(lerp(x0, x1, .16), yb - h * .5, 10, 13, 0, n=12), bk, line=False)
    def ppat(p, g):
        p.path(ellipse_d(lerp(g["px0"], g["px1"], .6), g["yb"] - g["h"] * .62, 10, 8, 0, n=10), bk, line=False)
    g = beetle(p, x0=28, x1=214, yb=190, h=58, el=bl, pro=bl, head=bl, leg=bk, ant=None, pat=pat, pro_pat=ppat, peak=.5,
               rear=.36, pro_len=.18, head_len=.11, pro_h=.8, head_h=.5, legw=6, tar=14, gloss=.15, eye_col="#0e0e10")
    banded(p, [(204, 156), (214, 120), (190, 70), (150, 40), (100, 26), (52, 30), (20, 44)], [bl, bk], w=4, n=11, tuft=bk)
    banded(p, [(198, 158), (196, 124), (170, 82), (130, 62), (90, 58), (58, 70)], [shade(bl, -.2), bk], w=3.4, n=10)


@bug("oil-beetle", "Black oil beetle", note="the female, heavy with eggs")
def oil_beetle(p):
    # a huge soft swollen abdomen, blue-black and ringed by its segments, with two short wing cases overlapping over its
    # front only, gaping apart behind; a narrow neck, a broad head, beaded antennae kinked in the middle
    bk = "#1e2030"
    p.shadow(128, 236, h=9)
    tb = seg_abdomen(p, (150, 148), (10, 174), 34, 60, "#2e3458", rings_col="#5a6090", n=6, bulge=2)
    with clipd(p, tb.d):
        p.path(tb.strip_d(.05, .9, -1.2, -.7), "#5a6090", line=False, opacity=.4)
    p.path(tb.d, "none", line=outline(bk))
    beetle(p, x0=112, x1=236, yb=176, h=58, el=bk, pro=bk, head=bk, leg="#1a1a26", ant="beads",
           ant_pts=[(220, 138), (232, 116), (226, 96), (236, 78)], ant_col="#1a1a26", ant_kw={"size": 6.5}, peak=.6,
           rear=.8, low=-6, pro_len=.18, head_len=.18, pro_h=.6, head_h=.62, legw=7, tar=12, gloss=.3, shadow=False,
           hips=[(206, 178), (176, 182), (154, 182)], knees=[(222, 196), (176, 206), (128, 198)],
           feet=[(238, 230), (188, 230), (100, 230)])


@bug("rose-chafer", "Rose chafer")
def rose_chafer(p):
    # broad-shouldered and flat-topped, brilliant metallic golden-green, the wing cases narrowing behind with a few
    # small white cross-marks on their back half; a trapezoid pronotum, a small head, fanned antennae
    gr = "#3aa85a"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        p.path(smooth([(x0 - 6, yb - h * .25), (x1 + 6, yb - h * .15), (x1 + 6, yb + 10), (x0 - 6, yb + 10)]), "#b8a83a", line=False, opacity=.45)
        for x, y in ((.2, .6), (.32, .35), (.42, .7), (.55, .45), (.26, .82)):
            p.stroke("M%s,%s l8,-2 M%s,%s l2,6" % (f(lerp(x0, x1, x) - 4), f(yb - h * y), f(lerp(x0, x1, x) - 1), f(yb - h * y - 3)), WHITE, 2.6)
        p.path(ellipse_d(lerp(x0, x1, .6), yb - h * .82, (x1 - x0) * .25, h * .06, -4, n=10), "#d8ffd0", line=False, opacity=.6)
    beetle(p, x0=26, x1=228, yb=172, h=86, el=gr, pro=gr, head=gr, leg="#2a6a3a", ant="fan",
           ant_pts=[(216, 142), (228, 128), (234, 114)], ant_col="#2a3a2a", ant_kw={"n": 3, "size": 5}, pat=pat, peak=.62,
           rear=.4, pro_len=.2, head_len=.1, pro_h=.82, head_h=.38, legw=7.5, spines=2, gloss=0, eye_col="#101410")


@bug("stag-beetle", "Stag beetle", note="the male, with his antler jaws")
def stag_beetle(p):
    # the male: a broad flat black head carrying the huge chestnut-red antler jaws, curving in, a tooth on the inside
    # halfway, the tip forked, held up and open; a black pronotum, chestnut-brown wing cases, elbowed antennae
    ch, bk, jaw = "#6a3420", "#181412", "#a8402a"
    g = beetle(p, x0=16, x1=176, yb=178, h=62, el=ch, pro=bk, head=bk, leg=bk, ant="elbow",
               ant_pts=[(166, 160), (176, 140), (196, 150)], ant_col=bk, ant_kw={"club": (5, 3)}, peak=.5, rear=.4,
               pro_len=.22, head_len=.2, pro_h=.86, head_h=.7, legw=7, tar=14, spines=2, gloss=.35, shadow=False,
               eye_col="#000000")
    p.shadow(130, 236, h=9)
    hx, hy = g["hx1"] - 8, g["yb"] - g["h"] * .4
    for dx, dy, c in ((-8, -10, shade(jaw, -.28)), (0, 0, jaw)):
        P = lambda x, y: (hx + x + dx, hy + y + dy)
        taper(p, [P(18, -6), P(26, -26)], 5, 1, c, width=2)
        taper(p, [P(46, -58), P(60, -64)], 4.5, 1, c, width=2)
        taper(p, [P(-6, 4), P(24, 0), P(46, -14), P(54, -36), P(48, -60)], 10, 3.4, c, width=2.6)



# ======================================================================================================================
# butterflies and moths (top view)
# ======================================================================================================================
FW = [(132, 84), (166, 56), (214, 38), (242, 42), (246, 62), (232, 100), (208, 126), (168, 130), (136, 110)]
HW = [(134, 112), (176, 120), (210, 142), (220, 172), (206, 204), (170, 216), (142, 198), (132, 150)]
BASE = (132, 104)
FW_TIPS = [(200, 44), (236, 50), (240, 76), (226, 104), (204, 124), (172, 128)]
HW_TIPS = [(214, 156), (216, 184), (196, 208), (170, 214), (148, 204)]


def border(p, pts, col, w):
    """a dark border round the wing (its outline stroked wide inside the clip)"""
    p.stroke(smooth(pts), col, w * 2)


@bug("monarch", "Monarch", note=TOP)
def monarch(p):
    # tawny orange cut by thick black veins, the forewing's tip black with pale orange and white spots, a broad black
    # border round both wings set with two rows of white dots; the black body dotted white
    org, bk = "#ec8a1e", "#1a1412"
    def fpat(p):
        veins(p, BASE, FW_TIPS, bk, 4)
        p.path(smooth([(204, 30), (256, 30), (256, 96), (238, 92), (222, 64), (206, 56)]), bk, line=False)
        border(p, FW, bk, 9)
        dots(p, [(222, 52), (232, 60), (214, 62), (236, 74)], 3.4, "#f4c060")
        dots(p, edge_pts(FW, 12, 4.5, .28, .72), 2, WHITE)
    def hpat(p):
        veins(p, BASE, HW_TIPS, bk, 4)
        border(p, HW, bk, 11)
        dots(p, edge_pts(HW, 12, 4, .1, .7), 2, WHITE)
        dots(p, edge_pts(HW, 10, 9, .12, .66), 1.6, WHITE)
    lep(p, FW, HW, org, org, fpat, hpat, body=bk, ant="club", ant_col=bk,
        mark=lambda p, d, y0, L: dots(p, [(124, y0 + 6), (132, y0 + 14), (126, y0 + 26)], 1.8, WHITE))


@bug("queen", "Queen", note=TOP)
def queen(p):
    # the monarch's darker cousin: chestnut-orange, the forewing veins faint, the hindwing veins black; a black border
    # with rows of small white dots and white spots scattered across the forewing's outer part
    ch, bk = "#b8581e", "#1a1412"
    def fpat(p):
        veins(p, BASE, FW_TIPS, shade(ch, -.25), 2)
        border(p, FW, bk, 8)
        p.path(smooth([(214, 32), (256, 30), (256, 80), (238, 78), (226, 56)]), bk, line=False)
        dots(p, [(196, 84), (206, 92), (214, 76), (224, 66), (230, 80), (186, 98)], 3, WHITE)
        dots(p, edge_pts(FW, 11, 4, .3, .72), 1.8, WHITE)
    def hpat(p):
        veins(p, BASE, HW_TIPS, bk, 3)
        border(p, HW, bk, 10)
        dots(p, edge_pts(HW, 11, 4.5, .1, .7), 1.8, WHITE)
    lep(p, FW, HW, ch, ch, fpat, hpat, body=bk, ant="club", ant_col=bk)


# the swallowtail and the peacock are the same species as the butterflies set's (others_c.py): the same pictures, so
# the two groups agree
bug("swallowtail", "Swallowtail", note=TOP)(_bf_swallowtail)
bug("peacock-butterfly", "Peacock butterfly", note=TOP)(_bf_peacock)


@bug("nireus", "Narrow blue-banded swallowtail", note=TOP)
def nireus(p):
    # velvet black with a blue-green band across both wings (wider on the hindwing), two blue-green spots near the
    # forewing's tip, small white spots in the scalloped hindwing's border
    bk, bl = "#141416", "#3ac0b8"
    hw = [(134, 112), (176, 120), (210, 140), (220, 168), (212, 186), (206, 200, 0), (194, 204), (186, 214, 0), (170, 214),
          (158, 210, 0), (142, 198), (132, 150)]
    def fpat(p):
        p.path(smooth([(150, 112), (176, 80), (196, 66), (206, 74), (186, 98), (168, 128)]), bl, line=False)
        dots(p, [(214, 56), (226, 62)], 4, bl)
    def hpat(p):
        p.path(smooth([(136, 132), (168, 120), (196, 140), (190, 170), (160, 178), (138, 164)]), bl, line=False)
        dots(p, edge_pts(hw, 7, 6, .14, .62), 2.2, WHITE)
    lep(p, FW, hw, bk, bk, fpat, hpat, body=bk, ant="club", ant_col=bk)


@bug("southern-festoon", "Southern festoon", note=TOP)
def southern_festoon(p):
    # a small swallowtail of the Mediterranean spring: yellow with black zigzag bands across both wings, a chequered
    # black-and-yellow border, a row of red spots on the hindwing
    yel, bk, red = "#f0d24a", "#1a1614", "#d8302a"
    hw = [(134, 112), (176, 120), (210, 142), (220, 172), (206, 204), (170, 216), (142, 198), (132, 150)]
    def zig(p, a, b, n, w):
        pts = [lerp_pt(a, b, i / n, 6 if i % 2 else -6) for i in range(n + 1)]
        p.stroke(open_d(pts, t=.4), bk, w)
    def fpat(p):
        p.path(smooth([(120, 70), (150, 58), (150, 120), (124, 118)]), bk, line=False)
        zig(p, (168, 54), (182, 128), 6, 6)
        zig(p, (196, 44), (210, 122), 6, 6)
        p.stroke(smooth(FW), bk, 16)
        dots(p, edge_pts(FW, 12, 4, .28, .72), 3, yel)
    def hpat(p):
        zig(p, (150, 118), (166, 212), 6, 6)
        zig(p, (184, 128), (200, 204), 5, 5)
        p.stroke(smooth(hw), bk, 18)
        dots(p, edge_pts(hw, 6, 14, .14, .62), 4, red)
        dots(p, edge_pts(hw, 10, 4, .1, .7), 2.6, yel)
    lep(p, FW, hw, yel, yel, fpat, hpat, body=bk, ant="club", ant_col=bk)


@bug("orange-tip", "Orange tip", note=TOP)
def orange_tip(p):
    # the male: white, the forewing's outer half bright orange and its very tip grey-black, a small black spot; the
    # hindwing white with the mossy green-grey marbling of its underside showing through
    wh, org = "#f6f4ee", "#f08a2a"
    fw = [(132, 84), (166, 58), (210, 44), (236, 48), (240, 66), (228, 98), (206, 120), (168, 126), (136, 110)]
    hw = [(134, 112), (174, 118), (204, 138), (212, 164), (198, 196), (166, 206), (142, 192), (132, 150)]
    def fpat(p):
        p.path(smooth([(178, 30), (256, 30), (256, 130), (190, 130), (178, 80)]), org, line=False)
        p.path(smooth([(222, 36), (256, 36), (256, 80), (236, 74)]), "#5a5a58", line=False)
        p.circle(182, 84, 3.6, "#1a1614", line=False)
        p.blob(136, 96, 10, 14, "#9a9a96", line=False, opacity=.5)
    def hpat(p):
        for x, y, r in ((160, 150, 10), (186, 160, 9), (170, 186, 9), (196, 184, 6), (150, 176, 7)):
            p.blob(x, y, r, r * .7, "#a8b498", line=False, opacity=.7)
    lep(p, fw, hw, wh, wh, fpat, hpat, body="#2a2826", fur="#7a7a76", ant="club", fw_line="#7a7a76", hw_line="#7a7a76",
        ant_col="#3a3836")


@bug("purple-emperor", "Purple emperor", note=TOP)
def purple_emperor(p):
    # the male: dark brown wings flashing purple-blue from their bases, a broken white band across both wings, white
    # spots near the forewing's tip, a small orange-ringed eye on the hindwing near its inner corner
    br, pu = "#3a2c26", "#5a4ac0"
    def fpat(p):
        p.path(smooth([(120, 60), (180, 60), (186, 104), (150, 126), (120, 120)]), pu, line=False, opacity=.5)
        for x, y, r in ((176, 106, 8), (188, 92, 7), (198, 80, 6), (214, 58, 4), (226, 62, 3.6), (230, 76, 3)):
            p.blob(x, y, r, r * .7, WHITE, rot=-40, line=False)
    def hpat(p):
        p.path(smooth([(124, 120), (176, 126), (180, 160), (150, 180), (124, 170)]), pu, line=False, opacity=.5)
        p.path(smooth([(150, 140), (176, 130), (188, 146), (176, 176), (156, 192), (146, 180), (164, 160)]), WHITE, line=False)
        p.circle(190, 196, 7, "#e08a2a", line=False)
        p.circle(190, 196, 4, "#1a1414", line=False)
    lep(p, FW, HW, br, br, fpat, hpat, body="#2a201c", ant="club", ant_col="#2a201c")


@bug("sister", "California sister", note=TOP)
def sister(p):
    # dark brown-black with a wide white band running across both wings, and a big orange patch at the forewing's tip
    bk, org = "#2a2220", "#ec8a2a"
    def fpat(p):
        p.path(smooth([(160, 54), (182, 48), (186, 128), (164, 128)]), WHITE, line=False)
        p.path(smooth([(208, 38), (246, 42), (246, 72), (226, 82), (210, 66)]), org, line=False)
        border(p, FW, bk, 5)
    def hpat(p):
        p.path(smooth([(158, 110), (182, 116), (178, 214), (156, 210)]), WHITE, line=False)
        border(p, HW, bk, 5)
        dots(p, edge_pts(HW, 8, 8, .14, .62), 2, "#8a8aa8")
    lep(p, FW, HW, bk, bk, fpat, hpat, body=bk, ant="club", ant_col=bk)


@bug("moth", "Large yellow underwing", note=TOP)
def moth(p):
    # a brown noctuid with its wings spread: the long forewings warm brown and mottled, two pale-ringed marks and a
    # dark spot near the tip; the hindwings bright orange-yellow with a black band near the edge; furry and
    # stout-bodied, thread antennae
    br, yel = "#8a6a46", "#f0b430"
    fw = [(132, 86), (164, 66), (212, 58), (238, 66), (236, 88), (216, 116), (176, 126), (138, 112)]
    hw = [(134, 112), (172, 116), (202, 132), (210, 156), (196, 180), (166, 188), (142, 176), (132, 144)]
    def fpat(p):
        for x, y, r in ((160, 96, 10), (196, 88, 12), (222, 80, 7), (182, 112, 9)):
            p.blob(x, y, r, r * .7, shade(br, -.15), line=False, opacity=.7)
        p.circle(172, 92, 6, "none", line="#d8c8a8", width=2)
        p.circle(196, 96, 7, "none", line="#d8c8a8", width=2)
        p.circle(226, 72, 4, "#2a1c12", line=False)
        p.stroke(open_d([(150, 70), (160, 90), (150, 112)]), "#5a4028", 2)
    def hpat(p):
        p.stroke(open_d([(180, 116), (206, 140), (200, 170), (172, 182), (146, 178)]), "#1a1410", 9)
    lep(p, fw, hw, br, yel, fpat, hpat, body="#6a5038", fur="#8a6a46", ant="thread", ant_col="#4a3a28", abd_w=10,
        ant_len=.8)


@bug("hawkmoth", "Elephant hawk-moth", note=TOP)
def hawkmoth(p):
    # a fat spindle body olive green striped rosy pink; long narrow olive forewings swept back into a delta, banded and
    # edged pink; small pink hindwings black at the base
    ol, pk = "#8a8a46", "#e0708a"
    fw = [(132, 86), (160, 70), (206, 84), (244, 110), (240, 124), (200, 126), (154, 120), (134, 106)]
    hw = [(134, 110), (168, 118), (196, 134), (194, 152), (164, 160), (138, 144)]
    def fpat(p):
        p.stroke(open_d([(138, 108), (190, 104), (238, 116)]), pk, 7)
        p.stroke(open_d([(150, 82), (200, 88), (240, 110)]), pk, 4)
        p.stroke(smooth(fw), pk, 6)
        p.circle(170, 96, 2.4, WHITE, line=False)
    def hpat(p):
        p.path(smooth([(126, 104), (164, 114), (160, 140), (128, 148)]), "#2a2020", line=False)
    def mark(p, d, y0, L):
        for k in (-4, 4): p.stroke("M%s,%s l0,%s" % (f(128 + k), f(y0), f(L)), pk, 3)
    lep(p, fw, hw, ol, pk, fpat, hpat, body=ol, fur=ol, ant="thread", ant_col="#e8e0d0", abd_w=13, abd_len=72,
        thorax_r=(12, 16), mark=mark, ant_len=.7)


@bug("luna-moth", "Luna moth", note=TOP)
def luna_moth(p):
    # pale lime-green wings, the hindwings drawn out into long trailing tails; a small eyespot on each wing, a maroon
    # leading edge to the forewing; the fat white furry body, feathery antennae
    lime, mar = "#bce08a", "#8a2a4a"
    fw = [(132, 84), (160, 62), (204, 46), (230, 52), (230, 80), (210, 110), (170, 124), (136, 108)]
    hw = [(134, 112), (170, 116), (200, 138), (206, 166), (192, 192), (182, 224), (178, 248, 0), (168, 226), (154, 198),
          (132, 150)]
    def fpat(p):
        p.stroke(open_d([(126, 86), (160, 60), (206, 44), (232, 50)]), mar, 6)
        p.circle(186, 88, 8, "#e8d060", line=False)
        p.circle(186, 88, 5, "#8a5a3a", line=False)
        p.stroke(open_d([(150, 72), (186, 82), (212, 100)]), shade(lime, -.2), 2)
    def hpat(p):
        p.circle(178, 158, 8, "#e8d060", line=False)
        p.circle(178, 158, 5, "#8a5a3a", line=False)
        p.stroke(open_d([(140, 130), (176, 150), (186, 210)]), shade(lime, -.2), 2)
    lep(p, fw, hw, lime, lime, fpat, hpat, body="#f0ece0", fur="#f4f0e6", ant="feather", ant_col="#a8a070", abd_w=10,
        fw_line="#7a9a5a", hw_line="#7a9a5a", ant_len=.75)


# ======================================================================================================================
# other insects (side view)
# ======================================================================================================================
def _hopper(p, col, wcol, legc, *, wing_to=36, wing_pat=None, eye_pat=None, ant_len=1.0, femur_pat=None, keel=None):
    """a grasshopper / locust: the blunt head with its vertical face, the saddle of a pronotum, the leathery forewings
    along the back, the great drumstick of a hind femur, the tibia folded down to the ground"""
    p.shadow(128, 220, h=8)
    lg = Legs([(196, 182), (176, 184)], [(212, 200), (180, 206)], [(230, 230), (192, 230)], legc, 6, tar=12, spines=2)
    lg.far(p)
    jleg(p, (88, 140), (88, 140), (54, 230), shade(legc, -.3), 6.5, tar=18, spines=4)
    ab = smooth([(40, 168), (80, 156), (170, 160), (190, 176), (168, 194), (80, 190), (44, 180)])
    p.path(ab, shade(col, -.05))
    with clipd(p, ab):
        p.stroke(" ".join("M%s,150 l-4,50" % f(70 + i * 16) for i in range(7)), shade(col, -.3), 1.6)
    p.path(ab, "none", line=outline(col))
    wd = smooth([(wing_to, 158), (70, 140), (150, 136), (186, 146), (180, 164), (110, 166), (wing_to + 4, 166)], t=.9)
    with painted(p, wd, wcol):
        p.stroke("M%s,152 q60,-12 140,-6 M%s,160 q60,-8 130,0" % (f(wing_to + 10), f(wing_to + 14)), shade(wcol, -.25), 1.6)
        if wing_pat: wing_pat(p)
    # the hind femur, the big drumstick lying along the flank
    fd = smooth([(176, 178), (150, 152), (110, 126), (84, 128), (82, 142), (118, 166), (156, 190)])
    with painted(p, fd, col):
        p.stroke("M168,176 L96,134 M156,180 L100,146", shade(col, -.22), 1.8)
        if femur_pat: femur_pat(p)
    pr = smooth([(176, 132), (206, 128), (212, 150), (206, 178), (180, 182), (172, 156)], t=.7)
    with painted(p, pr, col):
        p.stroke("M178,144 q14,-6 30,0", keel or shade(col, .3), 3)
        p.stroke("M180,168 q14,4 26,0", shade(col, -.25), 2)
    hd = smooth([(204, 128), (226, 118), (240, 132), (244, 170), (236, 186), (214, 186), (206, 160)])
    with painted(p, hd, col):
        p.stroke("M238,176 l6,4", outline(col), 2)
    ceye(p, 226, 140, 9, 11, "#4a3a2a")
    if eye_pat: eye_pat(p)
    antenna(p, [(234, 128), (238, 128 - 40 * ant_len), (232, 128 - 76 * ant_len)], "thread", shade(col, -.3), w=2.4)
    lg.near(p)
    jleg(p, (96, 142), (96, 142), (64, 230), legc, 7, tar=20, spines=5)


@bug("grasshopper", "Field grasshopper")
def grasshopper(p):
    # brown-green, a big blunt head with a vertical face, large eyes and short antennae, a saddle-shaped pronotum with
    # pale keels down its sides, leathery forewings a little shorter than the body, the big hind legs
    br = "#8a8a4e"
    _hopper(p, br, "#9a8a5a", "#7a7a46", wing_to=50, ant_len=.7, keel="#d8d0a0")


@bug("locust", "Desert locust")
def locust(p):
    # the swarming grasshopper, longer: yellow in its swarming phase, the pronotum keeled, short antennae, striped eyes;
    # the long forewings reaching well past the abdomen, spotted brown; the hind legs' femurs ribbed
    yel = "#d8b03a"
    def wp(p):
        for x, y in ((60, 154), (82, 150), (104, 156), (130, 148), (150, 156), (72, 160), (118, 158)):
            p.circle(x, y, 3, "#7a5a2a", line=False)
    def ep(p):
        for k in range(3): p.stroke("M%s,132 l0,18" % f(222 + k * 4), "#c8a868", 1.6)
    _hopper(p, yel, "#c8a85a", "#b8902a", wing_to=14, wing_pat=wp, eye_pat=ep, ant_len=.8, keel="#f0e0a0",
            femur_pat=lambda p: p.stroke("M150,150 l-40,-16", "#7a5a2a", 3))


@bug("grub", "Cockchafer grub", note="the larva, curled on its side in the soil")
def grub(p):
    # a fat soft C curled tight on its side, creamy white and wrinkled into fat segments, the swollen hind end
    # translucent grey-blue where the gut shows; a hard orange-brown head with dark jaws; three pairs of short jointed
    # brown legs behind the head, on the inside of the curl
    cr = "#f0e8d4"
    p.path(smooth([(18, 234), (60, 226), (196, 226), (238, 234), (196, 240), (60, 240)]), "#8a6a4a", width=2.2)
    cx, cy, R = 128, 160, 50
    angs = [70, 30, -10, -50, -90, -130, -170, -210, -236]
    spine = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)) * .96) for a in angs]
    ws = [13, 15, 16, 17, 17, 18, 19, 20, 17]
    tb = Tube(spine, ws, k=5, ends=(True, True))
    inner = lambda s: 1 if math.hypot(*(q - c for q, c in zip(tb.at(s, 1), (cx, cy)))) < math.hypot(*(q - c for q, c in zip(tb.at(s, -1), (cx, cy)))) else -1
    ki = inner(.5)
    p.circle(*lp(spine[-1], spine[-2], -.12), 17, "#c4ccd6", line=outline(cr), width=3)
    with painted(p, tb.d, cr):
        p.path(tb.band_d(.68, 1, -1.5, 1.5), "#a8b4c4", line=False, opacity=.8)
        p.path(tb.band_d(.74, .98, -.4 * ki, .5 * ki), "#7a8494", line=False, opacity=.5)
        rings(p, tb, [.06 + i * .055 for i in range(17)], shade(cr, -.22), 1.8, 1.3)
        p.path(tb.strip_d(.05, 1, -.95 * ki, -.45 * ki), WHITE, line=False, opacity=.5)
        hairs(p, [tb.at(.1 + i * .07, -.9 * ki) for i in range(12)], shade(cr, -.35), 4, 1, -90)
    lc = "#a8642a"
    for s in (.06, .15, .24):
        hip = tb.at(s, .85 * ki)
        x, y = hip
        dx, dy = cx - x, cy - y; l = math.hypot(dx, dy)
        ux, uy = dx / l, dy / l
        knee = (x + ux * 18 - uy * 5, y + uy * 18 + ux * 5)
        foot = (knee[0] + ux * 4 + uy * 12, knee[1] + uy * 4 - ux * 12)
        jleg(p, hip, knee, foot, lc, 4.4, tar=0)
    (x0, y0), (x1, y1) = spine[0], spine[1]
    l = math.hypot(x1 - x0, y1 - y0)
    hx, hy = x0 - (x1 - x0) / l * 10, y0 - (y1 - y0) / l * 10
    a = math.degrees(math.atan2(y0 - y1, x0 - x1))
    hd = ellipse_d(hx, hy, 17, 15, a, n=16)
    with painted(p, hd, "#c0662a"):
        p.blob(hx + 2, hy - 6, 7, 3.4, WHITE, rot=a, line=False, opacity=.35)
    p.path(smooth([(hx - 14, hy + 6), (hx - 22, hy - 4), (hx - 24, hy + 6, 0), (hx - 16, hy + 12)]), "#2a160c", width=1.8)
    p.path(smooth([(hx - 10, hy + 10), (hx - 16, hy + 4), (hx - 20, hy + 14, 0), (hx - 10, hy + 16)]), "#2a160c", width=1.8)


@bug("hornet", "European hornet")
def hornet(p):
    # the largest wasp in Europe: the head yellow-orange in front, chestnut behind; a chestnut-and-black thorax; the
    # gaster's first ring chestnut-brown, then yellow banded with black; narrow amber wings folded along the back
    ch, yel, bk = "#8a3a1e", "#f0c030", "#2a1a14"
    p.shadow(130, 210, h=8)
    lg = Legs([(170, 168), (154, 172), (140, 170)], [(192, 190), (152, 198), (112, 188)], [(214, 230), (162, 230), (84, 230)],
              "#a8582a", 5.5, tar=14)
    lg.far(p)
    tb = seg_abdomen(p, (128, 154), (16, 178), 14, 36, yel, n=5, bands_col=bk, band_k=(.02, .3), bulge=4)
    with clipd(p, tb.d):
        p.path(tb.band_d(0, .2), ch, line=False)
        dots(p, [tb.at(.32 + i * .17, -.2) for i in range(3)], 3, bk)
    p.path(tb.d, "none", line=outline(yel))
    p.stroke("M128,154 L142,150", bk, 10)
    th = ellipse_d(164, 144, 30, 28)
    with painted(p, th, ch):
        p.path(smooth([(140, 120), (190, 120), (184, 140), (146, 146)]), bk, line=False)
    hd = ellipse_d(206, 148, 22, 26, 8)
    with painted(p, hd, yel):
        p.path(smooth([(180, 120), (204, 118), (200, 174), (182, 170)]), ch, line=False)
    ceye(p, 204, 140, 8, 15, "#3a2014", rot=10)
    antenna(p, [(218, 128), (228, 104), (244, 112), (248, 126)], "elbow", "#3a2014", w=3)
    p.path(smooth([(218, 168), (230, 172), (226, 182, 0), (216, 176)]), "#3a2014", width=2)
    wing(p, (156, 124), (34, 128), 20, "#d8a860", .6, 3, bend=.02)
    lg.near(p)


@bug("horsefly", "Band-eyed horsefly")
def horsefly(p):
    # stout and broad: a wide head that is almost all eye -- big green-bronze eyes crossed by shining purple bands;
    # short stout antennae jutting forward, the blade of a mouth; a grey-brown thorax, a broad abdomen with pale
    # triangles down its middle; smoky wings held out in a shallow roof
    gb = "#7a6a58"
    p.shadow(128, 210, h=8)
    lg = Legs([(168, 172), (150, 176), (134, 174)], [(190, 192), (150, 202), (104, 192)], [(212, 230), (160, 230), (76, 230)],
              "#4a3a30", 5.5, tar=14)
    lg.far(p)
    wing(p, (150, 128), (30, 128), 34, "#b8aa98", .55, 4, bend=-.04)
    tb = seg_abdomen(p, (138, 156), (34, 172), 26, 38, "#8a7a62", rings_col="#4a3e30", n=5, bulge=4)
    with clipd(p, tb.d):
        stamp(p, "M0,0 l-6,10 l12,0Z", [tb.at(.15 + i * .18, -.7) for i in range(5)], "#e8dcc0")
    p.path(tb.d, "none", line=outline("#8a7a62"))
    th = ellipse_d(166, 146, 32, 30)
    with painted(p, th, gb):
        p.stroke("M138,128 q30,-12 60,0", "#4a3e30", 4)
    hd = ellipse_d(212, 150, 22, 28)
    p.path(hd, "#5a5048")
    ed = ellipse_d(212, 146, 19, 25)
    with painted(p, ed, "#3a8a4a"):
        for y in (130, 144, 158):
            p.stroke("M190,%s q22,-6 44,0" % f(y), "#7a3a9a", 4)
        p.blob(204, 132, 6, 4, WHITE, line=False, opacity=.5)
    antenna(p, [(230, 146), (246, 140)], "thread", "#3a2a1e", w=4)
    p.path(limb_d((222, 172), (230, 196), 5, 3), "#3a2a1e", width=2)
    wing(p, (156, 126), (40, 96), 36, "#b8aa98", .55, 4, bend=.04)
    lg.near(p)


@bug("lacewing", "Green lacewing")
def lacewing(p):
    # delicate and pale green, shining golden eyes, long thread antennae; four big clear wings held like a roof over the
    # slender body, each a fine net of green veins
    gr = "#8ac85a"
    p.shadow(128, 200, h=8)
    lg = Legs([(172, 164), (158, 166), (146, 166)], [(194, 184), (160, 192), (118, 184)], [(214, 230), (170, 230), (94, 230)],
              "#a8d88a", 3.6, tar=14)
    lg.far(p)
    wing(p, (150, 136), (20, 118), 44, "#e4f4dc", .55, 5, bend=-.03, vein_col="#6aa84a", cells=6)
    tb = seg_abdomen(p, (148, 158), (60, 172), 9, 12, gr, rings_col=shade(gr, -.25), n=7)
    th = ellipse_d(170, 150, 24, 17)
    with painted(p, th, gr):
        p.stroke("M150,140 L192,140", "#e8f0b0", 3)
    hd = ellipse_d(200, 150, 13, 13)
    p.path(hd, gr)
    ceye(p, 204, 146, 8, 8, "#d8a82a")
    antenna(p, [(208, 140), (224, 100), (236, 56), (238, 18)], "thread", "#9ac87a", w=2)
    wing(p, (156, 134), (24, 90), 50, "#e8f6e0", .5, 5, bend=.04, vein_col="#6aa84a", cells=7)
    lg.near(p)


@bug("louse", "Head louse", note="seen from above (it is flat)")
def louse(p):
    # flat, wingless and greyish, half translucent: a small head with short five-jointed antennae and tiny dark eyes,
    # a squat thorax, a long oval abdomen with dark plates along its sides; six stout legs, each with a big hooked claw
    gr = "#c8bca8"
    with mirrored(p):
        for hip, knee, foot in (((140, 104), (178, 96), (196, 70)), ((144, 118), (190, 122), (212, 104)),
                                ((144, 130), (186, 150), (210, 176))):
            jleg(p, hip, knee, foot, shade(gr, -.1), 7, tar=0)
            p.path(smooth([foot, (foot[0] + 8, foot[1] - 4), (foot[0] + 4, foot[1] + 8, 0)]), "#5a4a3a", width=1.6)
        antenna(p, [(134, 66), (150, 50), (160, 34)], "beads", shade(gr, -.25), size=7)
    ab = ellipse_d(128, 176, 52, 66)
    with painted(p, ab, gr):
        for i in range(6):
            y = 128 + i * 16
            p.stroke("M76,%s q52,10 104,0" % f(y), shade(gr, -.2), 1.6)
            for sx in (-1, 1):
                p.blob(128 + sx * 44, y + 6, 8, 5, "#5a4a3a", line=False)
        p.blob(128, 170, 14, 30, "#8a3a2a", line=False, opacity=.5)
    th = ellipse_d(128, 116, 26, 18)
    p.path(th, shade(gr, -.05))
    hd = smooth([(128, 54), (146, 66), (146, 96), (110, 96), (110, 66)])
    p.path(hd, gr)
    for sx in (-1, 1): p.circle(128 + sx * 17, 80, 3.4, "#2a2018", line=False)


@bug("shield-bug", "Green shield bug", note="seen from above")
def shield_bug(p):
    # a flat green shield: the broad pronotum with rounded shoulders, the big triangular scutellum down the middle of
    # the back, the wings' dark membrane tips overlapping behind it, a small head with five-jointed antennae
    gr = "#4a9a3a"
    with mirrored(p):
        for hip, knee, foot in (((140, 110), (180, 100), (198, 74)), ((146, 140), (190, 148), (214, 130)),
                                ((146, 166), (186, 192), (206, 222))):
            jleg(p, hip, knee, foot, "#6aa84a", 6, tar=0)
        antenna(p, [(136, 46), (156, 30), (176, 14)], "beads", "#3a6a2a", size=6)
    bd = smooth([(128, 86), (186, 92), (196, 112), (184, 170), (164, 214), (128, 232), (92, 214), (72, 170), (60, 112), (70, 92)])
    with painted(p, bd, gr):
        p.path(smooth([(92, 200), (164, 200), (150, 240), (106, 240)]), "#4a3a2a", line=False)
        dots(p, [(x, y) for x in range(70, 190, 9) for y in range(96, 200, 9) if (x + y) % 2], 1, shade(gr, -.25))
    sc = poly([(96, 118), (160, 118), (128, 200)])
    with painted(p, sc, shade(gr, .08)):
        pass
    pr = smooth([(128, 74), (174, 80), (198, 106), (180, 118), (128, 118), (76, 118), (58, 106), (82, 80)])
    with painted(p, pr, gr):
        p.blob(108, 92, 16, 5, WHITE, rot=-8, line=False, opacity=.3)
    hd = smooth([(128, 40), (144, 50), (146, 78), (110, 78), (112, 50)])
    p.path(hd, gr)
    for sx in (-1, 1): p.circle(128 + sx * 16, 66, 4, "#7a3a2a")


@bug("mantis", "Praying mantis")
def mantis(p):
    # long and green: the prothorax a long neck raised in front, a small triangular head with big eyes at its corners
    # and thin antennae; the spiny raptorial forelegs folded as if praying; the wings laid flat over the long abdomen;
    # long thin walking legs
    gr = "#6ab04a"
    p.shadow(124, 220, h=8)
    lg = Legs([(150, 166), (130, 168)], [(176, 150), (110, 146)], [(196, 230), (70, 230)], shade(gr, -.08), 4, tar=14)
    lg.far(p)
    tb = seg_abdomen(p, (152, 164), (20, 186), 12, 20, gr, rings_col=shade(gr, -.25), n=7)
    wd = smooth([(150, 156), (100, 154), (36, 172), (40, 180), (110, 170), (152, 168)])
    with painted(p, wd, "#8ac860"):
        p.stroke("M146,160 L46,174", shade(gr, -.25), 1.6)
    th = taper_d([(150, 166), (178, 136), (200, 100)], 9, 6)
    p.path(th, gr)
    hd = smooth([(194, 92), (214, 82), (232, 90, 0), (214, 112, 0), (200, 104)], t=.7)
    p.path(hd, gr)
    ceye(p, 218, 88, 6, 6, "#9ac860")
    antenna(p, [(220, 84), (236, 50), (246, 22)], "thread", shade(gr, -.2), w=1.6)
    # the folded raptorial foreleg: coxa down from the neck, the spiny femur forward and up, the tibia folded back
    p.path(limb_d((196, 108), (200, 144), 9, 7), gr, width=2.4)
    fd = taper_d([(200, 144), (220, 122), (232, 100)], 7, 4)
    p.path(fd, gr, width=2.4)
    hairs(p, [lerp_pt((200, 144), (232, 100), t / 6) for t in range(1, 6)], shade(gr, -.35), 6, 1.6, 40)
    p.path(taper_d([(232, 100), (222, 124), (212, 136)], 4, 1.5), shade(gr, .08), width=2)
    lg.near(p)


@bug("mayfly", "Mayfly", note="the green drake")
def mayfly(p):
    # a dainty, short-lived river fly: the slender cream abdomen curving up behind marked brown, three long tails; the
    # wings held up together over the back like a sail, clear with dark spots and veins; big dark eyes, long front legs
    cr, br = "#e8dcb0", "#6a4a2a"
    p.shadow(130, 190, h=7)
    lg = Legs([(174, 160), (160, 162)], [(188, 180), (156, 186)], [(206, 230), (146, 230)], "#8a7a5a", 3.4, tar=12)
    lg.far(p)
    tb = Tube([(170, 156), (130, 160), (96, 152), (70, 132), (56, 110)], [12, 11, 9, 7, 5], k=5, ends=(False, False))
    with painted(p, tb.d, cr):
        bands(p, tb, [(.1 + i * .17, .16 + i * .17) for i in range(5)], br)
        p.path(tb.strip_d(0, 1, -1.4, -.6), shade(cr, -.12), line=False)
    for a in ((-30, -56), (-44, -40), (-52, -22)):
        p.stroke(open_d([(56, 110), (56 + a[0] * .5, 110 + a[1] * .5 - 6), (56 + a[0], 110 + a[1])]), br, 2)
    for dx, c in ((-8, "#d4d8c4"), (0, "#e8ecd8")):
        wd = smooth([(172 + dx, 146), (160 + dx, 90), (152 + dx, 30), (172 + dx, 20), (192 + dx, 56), (200 + dx, 110), (190 + dx, 146)])
        with painted(p, wd, c, line="#8a8a6a", width=2):
            p.stroke(" ".join("M%s,146 L%s,26" % (f(176 + dx + i * 6), f(160 + dx + i * 10)) for i in range(4)), "#8a8a6a", 1.3)
            if dx == 0: dots(p, [(166, 60), (176, 92), (184, 70), (186, 116), (170, 40)], 3, "#5a4a2a")
    th = ellipse_d(182, 152, 18, 14)
    p.path(th, "#b89a5a")
    hd = ellipse_d(208, 154, 12, 11)
    p.path(hd, "#b89a5a")
    ceye(p, 210, 150, 7, 8, "#2a2018")
    antenna(p, [(218, 148), (226, 140)], "bristle", "#5a4a2a", w=2)
    lg.near(p)
    jleg(p, (196, 160), (224, 150), (244, 176), "#8a7a5a", 3.2, tar=0)


@bug("mosquito", "House mosquito", note="the female")
def mosquito(p):
    # slender and long-legged: a small round head with dark wrap-round eyes, the long proboscis held forward and down,
    # short feathery antennae; a humped brown thorax, the slim abdomen banded pale, narrow scaly wings over the back
    br, pale = "#8a6a46", "#e0d0b0"
    p.shadow(128, 220, h=7)
    lg = Legs([(160, 142), (150, 146), (140, 146)], [(200, 112), (152, 108), (86, 112)], [(240, 230), (166, 230), (24, 230)],
              "#5a4a3a", 2.8, tar=26)
    lg.far(p)
    tb = seg_abdomen(p, (146, 140), (36, 160), 9, 12, br, n=7, bands_col=pale, band_k=(.0, .25))
    wing(p, (150, 124), (30, 138), 18, "#d8d8d4", .6, 3, bend=.01, vein_col="#7a7064")
    th = smooth([(140, 140), (150, 116), (180, 110), (190, 132), (176, 148), (148, 148)])
    with painted(p, th, br):
        p.stroke("M152,120 q16,-8 32,0", pale, 2)
    p.blob(202, 136, 12, 12, "#4a3a2e")
    ceye(p, 204, 132, 9, 10, "#141010")
    antenna(p, [(210, 128), (226, 110)], "feather", "#5a4a3a", w=1.6, size=4)
    p.stroke("M212,142 Q232,150 248,170", "#3a2a1e", 2.4)
    lg.near(p)


@bug("stick-insect", "Indian stick insect")
def stick_insect(p):
    # a twig: a long, thin, round body of segments with little knobs at the joints, no wings; a small head with short
    # beaded antennae; the long thin forelegs stretched out in front alongside them; the other legs long and thin
    col = "#7a8a4a"
    p.shadow(128, 230, h=6)
    lg = Legs([(168, 150), (122, 152), (100, 152)], [(176, 110), (132, 112), (76, 118)], [(198, 230), (142, 230), (52, 230)],
              shade(col, -.05), 3.4, tar=14)
    lg.far(p)
    tb = Tube([(212, 146), (170, 148), (120, 150), (60, 152), (14, 160)], [5, 6, 6, 5, 3], k=4, ends=(False, True))
    with painted(p, tb.d, col):
        rings(p, tb, [.15 + i * .08 for i in range(10)], shade(col, -.3), 1.6, 1.2)
    dots(p, [tb.at(.15 + i * .08, -.9) for i in range(10)], 1.8, shade(col, -.25))
    p.path(ellipse_d(218, 146, 9, 6, -6, n=10), col)
    antenna(p, [(226, 142), (238, 138), (248, 134)], "beads", shade(col, -.2), size=3.4)
    for dy in (-6, 0):
        p.path(limb_d((206, 150 + dy * .2), (248, 140 + dy), 2.6, 2), shade(col, -.05 if dy else -.2), width=1.8)
    lg.near(p)


@bug("termite", "Subterranean termite", note="a worker")
def termite(p):
    # soft and pale cream, the dark gut showing through the thin abdomen; a round yellowish head with beaded antennae and
    # no eyes, small jaws; a narrow thorax, a long soft segmented abdomen, short pale legs
    cr = "#f0e6cc"
    p.shadow(126, 210, h=8)
    lg = Legs([(170, 168), (154, 170), (140, 170)], [(186, 186), (152, 192), (116, 186)], [(204, 230), (160, 230), (98, 230)],
              "#e0d0a8", 5, tar=12)
    lg.far(p)
    tb = seg_abdomen(p, (148, 164), (20, 170), 18, 34, cr, rings_col=shade(cr, -.2), n=8, bulge=2)
    with clipd(p, tb.d):
        p.path(ellipse_d(90, 168, 44, 14, 2, n=12), "#6a5a46", line=False, opacity=.6)
    p.path(tb.d, "none", line=outline(cr))
    th = smooth([(146, 156), (178, 150), (190, 162), (176, 178), (148, 178)])
    p.path(th, shade(cr, -.04))
    hd = ellipse_d(208, 160, 24, 22)
    with painted(p, hd, "#e8c870"):
        p.blob(200, 148, 9, 4, WHITE, line=False, opacity=.4)
    p.path(smooth([(226, 172), (240, 176), (238, 184, 0), (226, 180)]), "#8a5a2a", width=2)
    antenna(p, [(222, 146), (236, 118), (248, 96)], "beads", "#d8b860", size=5.4)
    lg.near(p)


# ======================================================================================================================
# spiders and kin
# ======================================================================================================================
@bug("spider", "Wolf spider")
def spider(p):
    # a hunting spider standing on its eight legs, spread fore and aft with the knees high: a brown carapace with a pale
    # stripe down its middle, on its front the two big forward-looking eyes over a row of small ones; short palps in
    # front; the oval hairy abdomen behind, brown with dark chevrons down its back
    br, dk, pale = "#7a5a3a", "#3a2a1c", "#c8aa7a"
    p.shadow(128, 236, h=9)
    far = shade(br, -.3)
    for hip, knee, foot in (((196, 182), (236, 116), (244, 226)), ((184, 184), (218, 100), (226, 228)),
                            ((160, 186), (126, 96), (96, 226)), ((150, 186), (96, 110), (50, 224))):
        spider_leg(p, (hip[0] - 6, hip[1] - 4), (knee[0] - 12, knee[1] - 6), (foot[0] - 14, foot[1] - 4), far, 5.5)
    ab = ellipse_d(84, 168, 52, 36, -6, n=18)
    with painted(p, ab, br):
        p.blob(86, 194, 50, 12, shade(br, -.2), line=False)
        for i in range(4):
            x = 116 - i * 22
            p.stroke(open_d([(x - 12, 144 + i), (x, 156 + i), (x - 12, 168 + i)]), dk, 4.5)
        hairs(p, [(44 + i * 9, 140 + (i % 3) * 4) for i in range(10)], pale, 4, 1.2, -120)
    for hip, knee, foot in (((202, 170), (240, 108), (250, 228)), ((190, 170), (210, 92), (228, 230)),
                            ((166, 172), (140, 92), (112, 230)), ((154, 172), (98, 104), (60, 228))):
        spider_leg(p, hip, knee, foot, br, 6, mid=lerp_pt(knee, foot, .42, -6 if knee[0] > 160 else 6))
        p.stroke(open_d([lerp_pt(knee, foot, .26), lerp_pt(knee, foot, .32)]), dk, 6.5)
    pr = smooth([(132, 178), (142, 152), (172, 138), (202, 138), (218, 152), (220, 176), (194, 190), (142, 190)])
    with painted(p, pr, br):
        p.path(smooth([(140, 160), (172, 144), (210, 142), (212, 152), (174, 156), (142, 170)]), pale, line=False)
    p.circle(214, 150, 5.6, "#141010", line=False)
    p.circle(213, 148, 1.6, WHITE, line=False)
    dots(p, [(218, 160), (214, 164), (220, 166)], 2.2, "#141010")
    p.path(limb_d((212, 180), (232, 192), 5, 4), shade(br, .05), width=2)
    p.path(limb_d((232, 192), (240, 208), 4, 3.4), shade(br, .05), width=2)


@bug("harvestman", "Harvestman")
def harvestman(p):
    # a tiny round brown body with no waist, slung low between eight immensely long thin legs, each rising steeply to a
    # knee held high above the body, then angling far out and down to the ground; a turret of two eyes on top
    br = "#9a6a3e"
    p.shadow(128, 232, h=8)
    far, oc = shade(br, -.35), outline(br)
    hip = (128, 152)
    def legs(ks, col, w):
        d = " ".join("M%s,%s L%s,%s L%s,%s" % (f(hip[0]), f(hip[1]), f(k[0]), f(k[1]), f(ft[0]), f(ft[1])) for k, ft in ks)
        p.stroke(d, col, w)
    fl = [((146, 30), (184, 228)), ((182, 60), (232, 226)), ((112, 30), (72, 228)), ((76, 60), (26, 226))]
    legs(fl, far, 2.6)
    bd = ellipse_d(128, 152, 18, 13)
    with painted(p, bd, br):
        p.path(ellipse_d(126, 146, 9, 5, 0, n=10), shade(br, -.25), line=False)
    p.path(smooth([(123, 141), (125, 132), (131, 132), (133, 141)]), shade(br, -.1), width=1.6)
    for x in (126, 131): p.circle(x, 135, 1.4, "#141010", line=False)
    p.path(limb_d((144, 156), (152, 166), 3, 2.4), br, width=1.4)
    nl = [((158, 18), (210, 230)), ((190, 44), (250, 230)), ((98, 18), (46, 230)), ((64, 44), (6, 230))]
    legs(nl, oc, 4.2)
    legs(nl, br, 2.4)
    dots(p, [k for k, _ in nl], 2.6, oc)


@bug("mite", "Red velvet mite")
def mite(p):
    # a plump scarlet body thick with velvety hair, narrowed in front where the small dark eyes sit on stalks; eight
    # short red legs, the front pair the longest, held forward like feelers
    red = "#d8261e"
    p.shadow(124, 210, h=9)
    lg = Legs([(170, 182), (140, 188), (110, 188)], [(184, 200), (140, 206), (92, 202)], [(196, 230), (150, 230), (74, 230)],
              shade(red, -.06), 7, tar=10)
    lg.far(p)
    bd = smooth([(232, 170), (212, 132), (160, 100), (96, 98), (46, 124), (30, 168), (54, 200), (130, 206), (200, 198)])
    with painted(p, bd, red):
        p.path(smooth([(20, 180), (240, 176), (240, 220), (20, 220)]), shade(red, -.18), line=False)
        dots(p, [(x + (y % 2) * 7, y) for x in range(40, 230, 15) for y in range(106, 200, 12)], 1.5, "#f06050")
        p.blob(120, 118, 40, 9, WHITE, rot=-6, line=False, opacity=.25)
    for x in (212, 220):
        p.stroke("M%s,152 l4,-10" % f(x), "#3a1010", 2)
        p.circle(x + 4, 141, 3, "#141010", line=False)
    jleg(p, (210, 176), (230, 160), (250, 176), red, 7, tar=0)
    lg.near(p)


@bug("scorpion", "Scorpion")
def scorpion(p):
    # yellow-brown, low on its eight legs: the pincers held forward, the flat body of overlapping plates, the tail of
    # five segments curled up over the back to the bulb and hooked sting pointing forward
    yb = "#c8963e"
    p.shadow(128, 236, h=9)
    lg = Legs([(170, 192), (150, 194), (130, 194), (112, 194)], [(186, 210), (156, 212), (120, 212), (90, 208)],
              [(200, 230), (166, 230), (112, 230), (72, 230)], shade(yb, -.08), 5, tar=10)
    lg.far(p)
    tl = Tube([(96, 186), (62, 172), (40, 140), (44, 102), (70, 76), (104, 70)], [14, 12, 11, 11, 10, 10], k=5,
              ends=(False, False))
    with painted(p, tl.d, yb):
        rings(p, tl, [.18, .36, .54, .72, .9], outline(yb), 2, 1.3)
    p.path(smooth([(100, 60), (126, 64), (134, 80, 0), (120, 84), (102, 82)]), shade(yb, -.05), width=2.4)
    p.path(smooth([(132, 78), (144, 90, 0), (134, 84)]), "#3a2a1a", width=1.6)
    bd = smooth([(84, 188), (110, 166), (170, 164), (204, 174), (214, 190), (190, 202), (110, 204)])
    with painted(p, bd, yb):
        for x in (116, 134, 152, 170): p.stroke("M%s,166 l-4,38" % f(x), outline(yb), 2)
        p.blob(150, 172, 30, 5, WHITE, line=False, opacity=.3)
    p.circle(204, 176, 3, "#141010", line=False)
    p.path(limb_d((206, 188), (222, 196), 7, 6), yb, width=2.2)
    p.path(limb_d((222, 196), (210, 168), 6, 5), yb, width=2.2)
    chela(p, (200, 170), (250, 152), 26, yb, gap=7)
    lg.near(p)


# ======================================================================================================================
# leech, slug, snail
# ======================================================================================================================
@bug("leech", "Medicinal leech", note="looping along, as it moves")
def leech(p):
    # long, flattened and muscular, tapering to the front: dark olive above with orange stripes down it flecked black,
    # a yellow-green belly; the sucker at each end, the back one a broad disc -- arched as it loops along
    ol, org = "#3e4a2a", "#e08a3a"
    p.shadow(130, 220, h=8)
    spine = [(234, 222), (222, 186), (196, 142), (156, 118), (114, 126), (84, 160), (68, 200), (62, 222)]
    tb = Tube(spine, [4, 8, 12, 15, 16, 16, 15, 13], k=5, ends=(False, False))
    with painted(p, tb.d, ol):
        p.path(tb.strip_d(0, 1, .4, 1.5, 16), "#a8b04a", line=False)
        for k in (-.6, -.15):
            p.stroke(tb.line_d(.04, .98, k, 16), org, 3)
        dots(p, [tb.at(.1 + i * .06, -.4 + (i % 2) * .5) for i in range(15)], 1.6, "#141410")
        rings(p, tb, [.04 + i * .035 for i in range(27)], shade(ol, -.25), 1, 1.4)
    p.path(ellipse_d(62, 226, 20, 6, 0, n=12), shade(ol, .1))
    p.path(ellipse_d(236, 226, 8, 4, 0, n=10), shade(ol, .1))


@bug("slug", "Large red slug")
def slug(p):
    # a long soft body raised in a tall rounded dome, bright orange-red: the smooth saddle of the mantle over the front
    # third with the breathing pore at its right edge, behind it rows of wrinkled tubercles running back to a blunt
    # keeled tail; the pale fringe of the foot along the bottom; two long upper tentacles with dark eye-knobs and two
    # short ones below
    red = "#d8502a"
    dk = shade(red, -.25)
    p.shadow(128, 236, h=8)
    for pts, w in (([(224, 182), (238, 150), (246, 124)], 4.4), ([(216, 180), (222, 152), (222, 130)], 3.8),
                   ([(238, 210), (250, 214)], 3.2), ([(234, 216), (246, 224)], 2.8)):
        p.path(taper_d(pts, w, w * .7), shade(red, -.06), width=2)
    for x, y in ((246, 124), (222, 130)): p.circle(x, y, 4, "#3a1a10", line=False)
    bd = smooth([(12, 226), (18, 210), (46, 184), (96, 164), (150, 156), (198, 162), (228, 180), (242, 204), (238, 224),
                 (120, 230)])
    with painted(p, bd, red):
        p.path(smooth([(4, 222), (250, 220), (250, 240), (4, 240)]), "#f0b088", line=False)
        p.stroke(" ".join("M%s,220 l0,8" % f(x) for x in range(20, 240, 7)), shade("#f0b088", -.2), 1.2)
        p.stroke(open_d([(14, 212), (46, 186), (90, 168)]), "#f07a4a", 3)
        cells = []
        for r in range(5):
            y0 = 172 + r * 10
            for i in range(9):
                x = 30 + r * 6 + i * 14 + (7 if r % 2 else 0)
                yy = y0 + (140 - x) * .14 * (1 - r / 5)
                if x < 150 and yy < 214: cells.append((x, yy))
        stamp(p, ellipse_d(0, 0, 6, 3, -12, n=8), cells, "none", line=dk, width=1.4)
        p.blob(110, 172, 40, 5, WHITE, rot=-10, line=False, opacity=.25)
    md = smooth([(140, 168), (168, 154), (206, 158), (230, 180), (236, 198), (214, 206), (168, 206), (142, 194)])
    with painted(p, md, shade(red, .06)):
        p.blob(184, 166, 26, 5, WHITE, rot=4, line=False, opacity=.3)
    p.path(ellipse_d(148, 196, 4.4, 5.4, 0, n=10), "#5a1a0c", line=False)


@bug("snail", "Garden snail")
def snail(p):
    # creeping: the glossy coiled shell, brown with darker spiral bands broken into flecks and a pale lip, carried on
    # the back; the grey-brown wrinkled body stretched out in front, two long eye stalks with the eyes at their tips,
    # two short feelers below
    gb, sh = "#8a7a68", "#b8864a"
    p.shadow(130, 230, h=8)
    bd = smooth([(18, 230), (30, 214), (120, 206), (190, 196), (214, 168), (232, 170), (240, 200), (228, 224), (120, 232),
                 (30, 234)])
    with painted(p, bd, gb):
        for x in range(40, 230, 9): p.stroke("M%s,214 l-2,14" % f(x), shade(gb, -.2), 1.4)
        p.path(smooth([(10, 228), (240, 222), (240, 240), (10, 240)]), "#a89a88", line=False)
    for pts, w in (([(222, 172), (236, 130), (246, 108)], 4), ([(216, 172), (220, 134), (222, 114)], 3.4),
                   ([(236, 194), (250, 196)], 3), ([(232, 200), (246, 208)], 2.6)):
        p.path(taper_d(pts, w, w * .7), shade(gb, -.08), width=2)
    for x, y in ((246, 108), (222, 114)): p.circle(x, y, 3.6, "#2a2018", line=False)
    coil(p, 112, 150, 62, sh, band="#5a3a1e", lip="#f0e0c0")
