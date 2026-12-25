"""mammals_d.py -- the 2D mammals, fourth batch (red panda .. zebra), drawn on quadlib's anatomy. Side view facing
right, standing on GROUND, two or three tones, patterns clipped to the body (core.py THE LOOK; samples.red_fox the
reference). The far legs go under the body, the near legs over it (their tops take the body's coat; the underside
layers are marked with under()), then the head with its own colour patches clipped into it. A few are shown in their
own telling pose: the sea otter afloat on its back, the sloth and the apes hanging from a branch, the sugar glider
gliding, the springbok pronking, the teddy bear sitting."""
import math
import random
from core import GROUND, shade, outline, mix, f
from quadlib import rsmooth as smooth
from quadlib import (belly as under, HEADS, locks, ragged, leg, legs4, Frame, head, ear, round_ear, horn, antler,
                     tail, strand, strand_d, spots, stripes, clipped, restroke, dot, oval, lerp, torso, neck_pts,
                     CLAW, NOSE)
from mammals_a import _felid, line
from mammals_c import mam, whiskers, upright, _long

G = GROUND
BRANCH = "#6a4a2e"


def wedges(segs):
    """one path of many thin tapering stripes (tiger, zebra, thylacine): each (top, bottom, w[, bow]) -- w wide at the top
    narrowing to a point at the bottom, bowed sideways by bow px; integer coords, a few dozen bytes a stripe"""
    d = ""
    for s in segs:
        (x0, y0), (x1, y1), w = s[:3]
        bow = s[3] if len(s) > 3 else 0
        k = s[4] if len(s) > 4 else 0                 # the bottom end's width, a fraction of w (0: a point)
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = (y1 - y0) / L * w / 2, -(x1 - x0) / L * w / 2
        mx, my = (x0 + x1) / 2 + bow, (y0 + y1) / 2
        mk = .7 if not k else (1 + k) / 2
        d += "M%d,%dQ%d,%d %d,%dL%d,%dQ%d,%d %d,%dZ" % (x0 + nx, y0 + ny, mx + nx * mk, my + ny * mk, x1 + nx * k, y1 + ny * k,
                                                        x1 - nx * k, y1 - ny * k, mx - nx * mk, my - ny * mk, x0 - nx, y0 - ny)
    return d


def leg_bars(p, ld, ys, col, fur, w=4.0, slope=3.0):
    """horizontal bars across the near legs (zebra, hyena): clipped into each leg outline, then restroked"""
    for d in ld:
        with clipped(p, d, fur):
            p.path("".join("M20,%sL236,%sL236,%sL20,%sZ" % tuple(f(v) for v in (y - w / 2, y + slope - w / 2, y + slope + w / 2,
                                                                              y + w / 2)) for y in ys), col, line=False)


def _bear(p, fur, *, legs=(168, 150, 60, 152, 180, 70), wf=38, wh=44, body_pts, fr=(176, 116, 64, 16), hk=None,
          muzzle=None, ear_r=10, coat=None, claws=CLAW):
    """a bear: plantigrade legs, the barrel (coat(body) drawn in it), a round ear, the ursid head with its muzzle in
    the muzzle colour; returns (head, F, body)"""
    fx, fy, hx, hy, ffx, hfx = legs
    near = legs4(p, "plant", (fx, fy), (hx, hy), ffx, hfx, fur, wf=wf, wh=wh, claws=claws, spread=12)
    body = smooth(body_pts)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        if coat: coat(body)
    near()
    F = Frame(*fr)
    round_ear(p, F(.2, -.44), ear_r, fur, inner=shade(fur, -.3))
    h = head(p, F, fur, "ursid", nose=False, eye=False, mouth=False, **(hk or {}))
    if muzzle:
        with clipped(p, h["d"], fur):
            p.path(F.d([(.6, -.42), (1.2, -.42), (1.2, .5), (.6, .5)]), muzzle, line=False)
    return h, F, body


def ring_tail(p, pts, w, col, ring, ys, rw=6):
    """a bushy tail with dark rings across it"""
    td = tail(p, pts, w[0], w[1], col)
    with clipped(p, td, col):
        for y in ys: p.path(strand_d([(0, y), (90, y + 6)], (rw, rw)), ring, line=False)
    return td


# ==== bears, the red panda and the toy ====================================================================================
@mam("redpanda", "Red panda")
def redpanda(p):
    """the red panda: rich rusty red, BLACK legs and belly, the long bushy tail ringed in dark red, a round white face
    -- white muzzle, white cheeks and brow spots, a red tear mark from each eye -- big pointed white-rimmed ears"""
    fur, blk, white, ring = "#bc5228", "#2a1a14", "#f4ece0", "#7a3216"
    p.shadow(128, 196)
    near = legs4(p, "plant", (170, 182), (82, 178), 180, 84, blk, wf=18, wh=22, spread=10, claws=True)
    ring_tail(p, [(64, 170), (42, 176), (26, 196), (24, 222)], (24, 20), fur, ring, range(184, 230, 13))
    body = smooth([(60, 176), (78, 146), (130, 138), (170, 142), (196, 158), (192, 186), (150, 194), (100, 194), (66, 190)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(60, 204), (120, 188), (210, 176), (210, 210), (60, 210)]), blk, line=False)
    near()
    F = Frame(180, 144, 46, 4)
    ear(p, F(.06, -.3), F(-.06, -.86), 18, shade(white, -.06), inner=shade(fur, -.3))
    ear(p, F(.24, -.36), F(.24, -.92), 18, white, inner=fur)
    h = head(p, F, fur, "felid", eye=False, nose=False, mouth=False, m=.66, hs=.5, hm=.16, md=.14, jd=.38)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.48, .02), (.7, -.08), (.86, -.14), (1.2, -.14), (1.2, .6), (.36, .6)]), white, line=False)
        oval(p, *F(.56, -.38), 4, 3, white, line=False)
        p.path(strand_d([F(.6, -.1), F(.62, .12), F(.54, .4)], (5, 4)), shade(fur, -.15), line=False)
    oval(p, *F(.98, -.08), 3.4, 2.8, NOSE, line=False)
    p.eye(*F(.6, -.18), 3, iris="#1a1210")


@mam("sloth-bear", "Sloth bear")
def sloth_bear(p):
    """the sloth bear: a shaggy black coat, longest over the shoulders in a ragged mane, a long mobile pale grey
    snout with loose lips, a creamy V on the chest, long curved WHITE claws"""
    fur, snout, cream = "#221d1c", "#b4aaa2", "#efe4cc"
    p.shadow(124, 206)

    def coat(b):
        p.path(strand_d([(176, 126), (190, 152), (204, 130)], (10, 9)), cream, line=False)

    for i in range(11):                                                  # the shaggy mane: long hair, lying back
        x = 96 + i * 9
        y = 100 - math.sin(i / 10 * 3.1) * 14
        p.leaf((x + 4, y + 14), (x - 14, y - 10 + (i % 3) * 4), 12, fur, round_=.3, line=False)
    h, F, body = _bear(p, fur, legs=(166, 152, 62, 154, 180, 70), wf=34, wh=40, coat=coat, claws=True,
                       body_pts=[(28, 146), (44, 110), (100, 98), (146, 86), (180, 94), (202, 124), (198, 162),
                                 (160, 178), (100, 180), (40, 174)],
                       fr=(178, 120, 66, 14), hk=dict(m=.44, hs=.4, hm=.12, md=.16, jd=.34), muzzle=snout, ear_r=11)
    p.path(F.d([(.92, -.2), (1.03, -.16), (1.05, .02), (.94, .04)]), shade(snout, -.45), line=False)
    line(p, [F(1.0, .14), F(.86, .26), F(.66, .24)], shade(snout, -.5), 1.8)                     # the loose lip
    p.eye(*F(.44, -.16), 2.6, iris="#0e0a09", glint="#a8a09a")


@mam("spectacled-bear", "Spectacled bear")
def spectacled_bear(p):
    """the spectacled bear of the Andes: black, a short muzzle, and the cream 'spectacles' -- pale rings round the
    eyes running down into a cream muzzle, throat and chest bib"""
    fur, cream = "#262120", "#e8d6aa"
    p.shadow(124, 200)

    def coat(b):
        p.path(smooth([(160, 140), (190, 126), (206, 150), (196, 176), (172, 168)]), cream, line=False)

    h, F, body = _bear(p, fur, legs=(164, 150, 62, 152, 178, 70), wf=34, wh=40, coat=coat,
                       body_pts=[(30, 144), (46, 108), (100, 96), (144, 84), (176, 92), (198, 122), (196, 160),
                                 (160, 176), (100, 178), (42, 172)],
                       fr=(176, 116, 54, 14), hk=dict(m=.56, hs=.46, hm=.16, md=.16, jd=.4), ear_r=9)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.7, -.24), (1.2, -.2), (1.2, .6), (.44, .6), (.4, .2)]), cream, line=False)
        p.path(strand_d([F(.38, -.42), F(.5, -.44), F(.62, -.32), F(.68, -.1)], (7, 6)), cream, line=False)
    oval(p, *F(.97, -.1), 4, 3.4, NOSE, line=False)
    p.eye(*F(.52, -.18), 2.8)


@mam("sun-bear", "Sun bear")
def sun_bear(p):
    """the sun bear, the smallest bear: short sleek black fur, a golden-orange U-shaped crescent on the chest, a short
    pale orange-buff muzzle, small round ears, long curved claws on big inturned paws"""
    fur, gold, muz = "#1f1b1a", "#e0a24a", "#d8b88a"
    p.shadow(126, 190)

    def coat(b):
        p.path(strand_d([(170, 122), (184, 152), (200, 150), (208, 124)], (10, 12)), gold, line=False)

    h, F, body = _bear(p, fur, legs=(166, 156, 70, 156, 178, 76), wf=30, wh=34, coat=coat, claws=True,
                       body_pts=[(38, 150), (52, 118), (100, 108), (144, 98), (178, 106), (200, 132), (196, 166),
                                 (160, 180), (104, 182), (48, 176)],
                       fr=(176, 120, 46, 12), hk=dict(m=.6, hs=.48, hm=.16, md=.16, jd=.42), muzzle=muz, ear_r=7)
    oval(p, *F(.97, -.12), 3.6, 3, NOSE, line=False)
    p.eye(*F(.5, -.18), 2.4, iris="#0e0a09", glint="#a8a09a")


@mam("teddy-bear", "Teddy bear", note="the toy")
def teddy_bear(p):
    """a teddy bear sitting facing us: honey-brown plush, a round head with round ears and a pale snout, black button
    eyes and a stitched nose, arms out to the sides, the legs forward with pale round foot pads, a red bow"""
    fur, pale, red, blk = "#c08a4c", "#f0d8b0", "#c8343a", "#2a2220"
    p.shadow(128, 150)
    for s in (-1, 1):                                                   # the arms
        p.path(strand_d([(128 + s * 36, 132), (128 + s * 60, 160), (128 + s * 66, 180)], (26, 22)), fur)
        oval(p, 128 + s * 66, 182, 10, 9, pale, width=2.4)
    p.path(smooth([(80, 220), (78, 160), (100, 122), (156, 122), (178, 160), (176, 220), (128, 230)]), fur)
    oval(p, 128, 180, 26, 32, pale, line=False)
    for s in (-1, 1):                                                   # the legs, toward us
        p.path(strand_d([(128 + s * 26, 206), (128 + s * 46, 216), (128 + s * 56, 220)], (34, 30)), fur)
        oval(p, 128 + s * 62, 216, 13, 16, pale, width=2.6)
    p.stroke("M128,152 L128,210" + "".join(" M124,%d L132,%d" % (y, y) for y in range(156, 210, 8)), shade(pale, -.35), 1.4)
    for s in (-1, 1):
        oval(p, 128 + s * 38, 56, 16, 16, fur)
        oval(p, 128 + s * 38, 57, 9, 9, pale, line=False)
    oval(p, 128, 88, 46, 42, fur)
    oval(p, 128, 104, 20, 15, pale, width=2.4)
    p.shape([(119, 96), (137, 96), (128, 106, 0)], blk, t=.5)
    p.stroke("M128,106 L128,112 M120,114 Q128,120 136,114", blk, 2)
    for s in (-1, 1):
        oval(p, 128 + s * 18, 80, 5, 5, blk, width=1.5)
        dot(p, 128 + s * 18 + 1.5, 78.5, 1.5, 1.5, "#ffffff")
    p.shape([(128, 130), (98, 118), (100, 142, 0)], red, t=.4)
    p.shape([(128, 130), (158, 118), (156, 142, 0)], red, t=.4)
    oval(p, 128, 130, 7, 6, shade(red, -.1))


# ==== dogs, hyenas, marsupial hunters =====================================================================================
@mam("wolf", "Grey wolf")
def wolf(p):
    """the grey wolf: big and long-legged, grizzled grey with a darker saddle, buff legs and a creamy throat, belly
    and cheeks, a broad head with a pale muzzle, upright ears, the bushy tail hanging, dark-tipped"""
    fur, pale, buff, dk = "#8e877c", "#ece4d4", "#c4ae8a", "#4a4440"
    p.shadow(130, 186)
    near = legs4(p, "paw", (180, 146), (80, 146), 190, 84, buff, wf=20, wh=28, spread=12)
    tail(p, [(58, 132), (42, 156), (36, 190), (40, 206)], 18, 14, fur)
    p.leaf((40, 196), (42, 214), 15, dk)
    body = smooth([(58, 134), (90, 116), (140, 116), (180, 110), (206, 128), (198, 158), (150, 166), (100, 164), (66, 156)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(110, 176), (150, 158), (190, 150), (214, 140), (214, 190), (110, 190)]), pale, line=False)
        p.path(smooth([(66, 120), (130, 108), (190, 110), (140, 126), (80, 130)]), dk, line=False)
    near()
    F = Frame(186, 104, 60, 8)
    ear(p, F(.08, -.28), F(.0, -.66), 15, shade(fur, -.2), inner="#3a3430")
    h = head(p, F, fur, "canid", eye=False, m=.48, hs=.38, hm=.12, md=.12, jd=.34)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.36, .02), (.6, .0), (1.1, .02), (1.1, .5), (.3, .5)]), pale, line=False)
        p.path(F.d([(.5, -.5), (1.1, -.5), (1.1, -.12), (.6, -.08)]), shade(fur, -.12), line=False)
    ear(p, F(.22, -.32), F(.2, -.7), 15, fur, inner="#e6dccc")
    p.eye(*F(.42, -.12), 3, iris="#b88a20")


@mam("shepherd-dog", "German Shepherd", note="the German Shepherd dog")
def shepherd_dog(p):
    """the German Shepherd: tan with the black saddle over the back, a black muzzle and mask, the big erect pointed
    ears, a long back sloping down to angled hind legs, the bushy tail carried low in a curve"""
    tan, blk = "#c88a44", "#231c18"
    p.shadow(128, 186)
    near = legs4(p, "paw", (180, 148), (76, 152), 190, 70, tan, wf=20, wh=30, spread=12, hock=.5)
    tp = [(54, 140), (40, 166), (34, 192), (30, 212)]
    td = tail(p, tp, 16, 12, tan)
    with clipped(p, td, tan): p.path(smooth([(20, 130), (64, 130), (52, 180), (20, 180)]), blk, line=False)
    body = smooth([(54, 144), (86, 126), (140, 120), (180, 110), (204, 128), (198, 160), (150, 168), (100, 166), (62, 162)])
    with clipped(p, body, tan):
        p.path(body, tan, line=False)
        p.path(smooth([(54, 132), (90, 116), (150, 112), (184, 112), (170, 138), (120, 146), (70, 150)]), blk, line=False)
    near()
    F = Frame(186, 104, 58, 10)
    ear(p, F(.08, -.24), F(-.02, -.84), 20, shade(tan, -.2), inner=blk)
    h = head(p, F, tan, "canid", eye=False, nose=False, m=.48, hs=.38, jd=.32)
    with clipped(p, h["d"], tan):
        p.path(F.d([(.5, -.5), (1.1, -.5), (1.1, .5), (.6, .5), (.44, .1)]), blk, line=False)
        p.path(F.d([(.3, -.5), (.46, -.5), (.4, -.2), (.3, -.24)]), blk, line=False)
    ear(p, F(.24, -.28), F(.26, -.94), 22, tan, inner="#3a2c22")
    oval(p, *F(.97, -.1), 3.6, 3, NOSE, line=False)
    p.eye(*F(.42, -.12), 3, iris="#5a3a14", glint="#d8c8b4")


@mam("striped-hyena", "Striped hyena")
def striped_hyena(p):
    """the striped hyena: pale grey-buff with black stripes across the body and legs, the back sloping down from high
    shoulders, a tall erect MANE of long grey-black hair along the whole back, big pointed ears, a black throat patch
    and muzzle, a bushy tail"""
    fur, blk, mane = "#bcb09a", "#231e1c", "#5a544e"
    p.shadow(126, 184)
    near = legs4(p, "paw", (176, 140), (76, 160), 186, 72, fur, wf=22, wh=24, spread=12, hock=.46)
    tail(p, [(54, 150), (40, 170), (36, 198)], 16, 14, fur)
    p.leaf((38, 186), (36, 210), 14, blk)
    sheet = []
    for i in range(15):                                                 # the mane's ragged crest
        x = 194 - i * 9.6
        y = 110 + (194 - x) * .3
        sheet.append((x, y - 14, 0) if i % 2 else (x, y - 2, 0))
    p.shape(sheet + [(56, 156), (190, 124)], mane, t=.6)
    body = smooth([(54, 154), (80, 136), (130, 124), (176, 108), (204, 124), (198, 158), (150, 168), (100, 170), (62, 166)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        stripes(p, body, range(70, 186, 15), 118, 172, blk, w=5, slant=-6, taper=.4)
    leg_bars(p, near(), range(178, 224, 9), blk, fur, w=3.6)
    F = Frame(184, 112, 56, 14)
    ear(p, F(.14, -.26), F(.0, -.9), 20, fur, inner="#3a302c")
    h = head(p, F, fur, "canid", eye=False, m=.52, hs=.42, hm=.14, md=.16, jd=.4)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.6, -.5), (1.1, -.5), (1.1, .6), (.6, .6)]), blk, line=False)
        for u in (.22, .34): p.path(strand_d([F(u, -.1), F(u + .04, .3)], (3, 3)), blk, line=False)
    p.eye(*F(.42, -.14), 2.8, iris="#4a3418")


@mam("thylacine", "Thylacine", note="extinct (1936): the 'Tasmanian tiger', a marsupial")
def thylacine(p):
    """the thylacine: dog-shaped, sandy yellow-brown with dark brown BANDS across the back, rump and base of the
    tail, a stiff thick tail tapering straight out like a kangaroo's, a long head, short rounded upright ears, pale
    around the eyes and muzzle"""
    fur, band, pale = "#b8905c", "#4a3020", "#e6d4b2"
    p.shadow(128, 194)
    near = legs4(p, "paw", (178, 154), (82, 152), 188, 80, fur, wf=18, wh=26, spread=12, hock=.48)
    td = tail(p, [(62, 140), (40, 156), (18, 176)], 20, 4, fur, tip=True)
    with clipped(p, td, fur):
        for x in (52, 42): p.path(strand_d([(x, 136), (x - 8, 172)], (5, 4)), band, line=False)
    body = smooth([(58, 144), (90, 128), (140, 126), (178, 120), (202, 134), (196, 164), (150, 172), (100, 172), (64, 164)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(100, 184), (150, 166), (210, 158), (210, 190), (100, 190)]), pale, line=False)
        stripes(p, body, range(62, 140, 9), 118, 160, band, w=5.6, slant=4, taper=.2)
    near()
    F = Frame(186, 114, 58, 10)
    round_ear(p, F(.16, -.42), 7, fur, ry=10, inner=shade(fur, -.3))
    h = head(p, F, fur, "canid", eye=False, m=.46, hs=.36, hm=.1, md=.12, jd=.32)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.3, -.24), (.5, -.3), (.56, -.06), (.36, .0)]), pale, line=False)
        p.path(F.d([(.4, .1), (1.1, .06), (1.1, .5), (.4, .5)]), pale, line=False)
    p.eye(*F(.44, -.14), 2.8)


@mam("tasmanian-devil", "Tasmanian devil")
def tasmanian_devil(p):
    """the Tasmanian devil: a stocky black marsupial with a big broad head, a white band across the chest and another
    across the rump, pink ears, a short thick tail"""
    fur, white, pink = "#1e1a19", "#f1ece2", "#d88a84"
    p.shadow(126, 184)
    near = legs4(p, "plant", (166, 186), (80, 184), 176, 82, fur, wf=22, wh=26, spread=10, claws=True)
    tail(p, [(56, 172), (40, 184), (30, 196)], 16, 9, fur)
    body = smooth([(52, 184), (62, 152), (110, 140), (160, 142), (190, 160), (190, 192), (150, 202), (90, 202), (56, 198)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(strand_d([(170, 140), (178, 170), (190, 200)], (16, 16)), white, line=False)
        p.path(strand_d([(70, 142), (64, 170)], (12, 10)), white, line=False)
    near()
    F = Frame(176, 158, 52, 14)
    ear(p, F(.16, -.3), F(.06, -.74), 18, pink, inner=shade(pink, -.2), round_=.7)
    head(p, F, fur, "ursid", eye=False, nose=False, mouth=False, m=.56, hs=.46, hm=.16, md=.18, jd=.44)
    oval(p, *F(.97, -.1), 3.6, 3, "#c48a84", line=False)
    line(p, [F(.97, .1), F(.66, .2)], "#4a3a38", 1.8)
    p.eye(*F(.48, -.16), 2.8, iris="#0e0a09", glint="#b0a8a2")


@mam("thylacoleo", "Thylacoleo", note="extinct (Pleistocene Australia): the 'marsupial lion'")
def thylacoleo(p):
    """the marsupial lion: a heavy leopard-sized marsupial hunter, powerful forearms with a huge hooked THUMB claw,
    a short deep broad-faced head with big front incisors, a thick tail, tawny with faint dark stripes over the back
    and rump"""
    fur, band, pale = "#a88a5e", "#6a5236", "#dcc8a4"
    p.shadow(128, 192)
    near = legs4(p, "plant", (170, 152), (78, 152), 182, 78, fur, wf=30, wh=32, spread=12, claws=True)
    tail(p, [(54, 140), (36, 160), (26, 190), (30, 210)], 18, 10, fur)
    body = smooth([(52, 146), (80, 126), (130, 122), (172, 114), (198, 130), (194, 166), (150, 174), (100, 172), (58, 166)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(100, 186), (150, 168), (210, 160), (210, 190), (100, 190)]), pale, line=False)
        stripes(p, body, range(58, 124, 13), 120, 152, band, w=5, slant=4, taper=.3)
    near()
    F = Frame(176, 112, 52, 10)
    round_ear(p, F(.2, -.48), 7, fur, inner=shade(fur, -.3))
    h = head(p, F, fur, "felid", eye=False, nose=False, mouth=False, m=.7, hs=.46, hm=.2, md=.22, jd=.5)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.62, .06), (1.2, .0), (1.2, .7), (.56, .7)]), pale, line=False)
    p.path(F.d([(.88, .1), (.97, .1), (.95, .34), (.88, .32)]), "#f2ecd8", width=1.6)
    oval(p, *F(.97, -.12), 3.6, 3, NOSE, line=False)
    p.eye(*F(.6, -.18), 3, iris="#5a4014")


@mam("thylacosmilus", "Thylacosmilus", note="extinct (Miocene-Pliocene South America): the 'pouched sabretooth'")
def thylacosmilus(p):
    """the marsupial sabretooth: a low heavy body on short strong legs, a big head with the enormous sabre canines
    reaching down past the chin into a bony FLANGE of the lower jaw that guards them; brown"""
    fur, pale, fang = "#8a6844", "#d4bc94", "#f2ead2"
    p.shadow(128, 190)
    near = legs4(p, "plant", (168, 170), (74, 168), 180, 76, fur, wf=26, wh=30, spread=12, claws=True)
    tail(p, [(52, 156), (34, 172), (26, 200)], 14, 8, fur)
    body = smooth([(50, 162), (72, 138), (130, 130), (170, 128), (196, 144), (192, 180), (150, 190), (100, 188), (56, 182)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(100, 202), (150, 184), (210, 176), (210, 210), (100, 210)]), pale, line=False)
        p.path(smooth([(70, 134), (130, 124), (180, 130), (130, 142)]), shade(fur, -.18), line=False)
    near()
    F = Frame(176, 124, 58, 12)
    round_ear(p, F(.18, -.44), 7, fur, inner=shade(fur, -.3))
    h = head(p, F, fur, "felid", eye=False, nose=False, mouth=False, m=.72, hs=.44, hm=.2, md=.2, jd=.42)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.6, .08), (1.2, .0), (1.2, .7), (.5, .7)]), pale, line=False)
    p.path(F.d([(.58, .3), (.9, .34), (.96, .86), (.84, 1.02), (.66, .66)]), fur)            # the chin flange guarding it
    p.leaf(F(.8, .06), F(.8, .96), 9, fang, bend=-.12, round_=.25, width=2)                   # the sabre, beside it
    oval(p, *F(.97, -.12), 3.6, 3, NOSE, line=False)
    p.eye(*F(.56, -.18), 2.8, iris="#4a3414")


# ==== cats ================================================================================================================
@mam("tiger", "Tiger")
def tiger(p):
    """the tiger: big and long, orange with narrow black STRIPES down the flanks, legs and tail (rings), white belly,
    white cheek ruffs and spots over the eyes, black stripes on the forehead, small round ears black-backed with a
    white spot"""
    fur, blk, white = "#dc7a2a", "#1e1816", "#f4ece0"
    p.shadow(130, 204)
    tl = [(46, 128), (28, 152), (22, 186), (32, 208)]

    def pat(b):
        rng = random.Random(4)
        segs = []
        for i, x in enumerate(range(52, 186, 11)):
            segs.append(((x, 104), (x - 3 + rng.uniform(-3, 3), 152 - (i % 2) * 10), 6, rng.uniform(-3, 3)))
            if i % 3 == 1: segs.append(((x + 6, 176), (x + 4, 150), 4))
        with p.clip(b): p.path(wedges(segs), blk, line=False)

    def lp(ld): leg_bars(p, ld, range(184, 222, 11), blk, fur, w=3.6, slope=-6)

    def ears(F):
        round_ear(p, F(.22, -.44), 7, blk)
        dot(p, *F(.24, -.46), 2.6, 2.6, white)
    h = _felid(p, fur, tail_pts=tl, tail_w=(11, 9), legs=(178, 148, 76, 144, 190, 78),
               body_pts=[(44, 132), (80, 116), (130, 118), (172, 110), (198, 124), (196, 158), (160, 168), (100, 166), (54, 158)],
               fr=(184, 106, 50, 6), wf=26, wh=32, low=12, pattern=pat, belly=white, ears=ears, leg_pat=lp)
    td = strand_d(tl, (11, 9))
    with clipped(p, td, fur):
        for y in (150, 168, 186, 202): p.path(strand_d([(10, y), (60, y + 6)], (4.4, 4.4)), blk, line=False)
    p.leaf((28, 200), (34, 214), 10, blk)
    F = h["F"]
    with clipped(p, h["d"], fur):
        p.path(F.d([(.2, .02), (.5, .1), (.62, .5), (.1, .6)]), white, line=False)                 # the cheek ruff
        oval(p, *F(.6, -.34), 4, 2.4, white, line=False)
        for u, v in ((.38, -.4), (.48, -.44), (.3, -.2)): p.path(strand_d([F(u, v), F(u + .06, v + .14)], (3, 1)), blk, line=False)
        for v in (.1, .24): p.path(strand_d([F(.14, v), F(.36, v + .06)], (3, 1)), blk, line=False)
    p.eye(*F(.6, -.16), 3, iris="#c08a1a")


@mam("smilodon", "Smilodon", note="extinct (Ice Age Americas): the sabre-toothed cat")
def smilodon(p):
    """the sabre-toothed cat: heavier and more bear-like than a lion, very powerful forelimbs, the back sloping down to
    lower hindquarters, a SHORT bobbed tail, plain tawny; the two huge flat curved sabre canines hanging well below
    the chin"""
    fur, fang = "#c09a62", "#f4ecd6"
    p.shadow(128, 196)
    h = _felid(p, fur, tail_pts=[(56, 138), (46, 146), (42, 156)], tail_w=(12, 10), legs=(174, 140, 74, 148, 188, 78),
               body_pts=[(52, 142), (84, 124), (130, 118), (172, 104), (200, 120), (198, 156), (160, 168), (104, 168), (60, 162)],
               fr=(184, 98, 52, 10), wf=32, wh=30, low=12, hk=dict(m=.7, hs=.44, md=.2, jd=.42),
               ears=lambda F: round_ear(p, F(.22, -.42), 6, fur, inner=shade(fur, -.35)))
    F = h["F"]
    with clipped(p, h["d"], fur):
        p.path(F.d([(.1, -.6), (.6, -.6), (.5, -.3), (.1, -.2)]), shade(fur, -.12), line=False)
    for u in (.74, .8):
        p.leaf(F(u, .08), F(u - .02, .98), 10, fang if u > .76 else shade(fang, -.2), bend=-.14, round_=.3, width=2)
    p.eye(*F(.6, -.16), 3, iris="#8a6a1a")


# ==== deer, antelopes, sheep =============================================================================================
@mam("reindeer", "Reindeer")
def reindeer(p):
    """the reindeer: thick-set, grey-brown with a pale cream neck and a shaggy white throat mane, white rump and a pale
    stripe above the belly, big broad hooves; the huge sweeping antlers -- beams curving back then up and forward, a
    flattened BROW SHOVEL reaching down over the face, palmed tips"""
    fur, pale, ac = "#7e6a58", "#ece4d4", "#cbb898"
    p.shadow(122, 178)
    near = legs4(p, "hoof", (156, 154), (70, 150), 162, 80, fur, wf=24, wh=30, lowf=9, lowh=10, hock=.44)
    tail(p, [(46, 128), (42, 138)], 9, 7, pale)
    fr = Frame(192, 108, 46, 34)
    nape, throat = neck_pts(fr, HEADS["cervid"])
    body = torso((48, 128), (150, 120), (188, 160), 170, nape=nape, throat=throat, back=[(100, 124)], tuck=2, crest=3)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(158, 118), (180, 98), (212, 100), (204, 150), (190, 172), (166, 150)]), pale, line=False)
        oval(p, 44, 136, 13, 16, pale, line=False)
        with under(p): p.path(strand_d([(70, 164), (130, 166), (170, 160)], (6, 6)), pale, line=False)
    near()
    locks(p, [(178, 152), (184, 146), (190, 140), (196, 134)], 18, pale, w=11, lean=-4, seed=3, line=False)

    def rack(dx, dy, c):
        T = lambda q: (q[0] + dx, q[1] + dy)
        antler(p, [T(q) for q in [(192, 96), (168, 84), (146, 64), (138, 40), (148, 20), (168, 10)]],
               [(.78, [T((146, 30)), T((132, 22))]), (.9, [T((152, 16)), T((158, 6))])], 7, c)
        p.leaf(T((166, 11)), T((186, 10)), 9, c, round_=.6)                                       # the palmed tip
        if dx == 0:
            strand(p, [(192, 92), (200, 84), (208, 86)], (5, 4), c)
            p.leaf((204, 86), (226, 102), 12, c, round_=.7)                                     # the brow shovel
    rack(-14, 6, shade(ac, -.3))
    ear(p, fr(.12, -.16), fr(-.24, -.36), 12, fur, inner=pale)
    h = head(p, fr, fur, "cervid", eye=False, m=.44, hs=.32, hm=.16, md=.16)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.7, -.5), (1.2, -.5), (1.2, .6), (.7, .6)]), shade(fur, .3), line=False)
    p.eye(*fr(.34, -.14), 3)
    rack(0, 0, ac)


@mam("sable-antelope", "Sable antelope")
def sable_antelope(p):
    """the sable antelope bull: glossy jet BLACK with a white belly, white face stripes (from the eye down the muzzle)
    and a white chin, an upright black mane; the huge ridged horns sweeping up and back in a scimitar arc"""
    blk, white, hc = "#211b19", "#f2ece2", "#2e2622"
    p.shadow(124, 172)
    near = legs4(p, "hoof", (160, 150), (68, 146), 166, 78, blk, wf=22, wh=30, lowf=8, lowh=9, hock=.44)
    tail(p, [(44, 124), (36, 146), (34, 166)], 6, 4, blk, tuft=blk, tuft_len=14)
    fr = Frame(192, 92, 50, 40)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((46, 124), (150, 114), (190, 152), 164, nape=nape, throat=throat, back=[(100, 118)], tuck=4, crest=5)
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        with under(p): p.path(smooth([(60, 172), (110, 156), (160, 158), (176, 176), (60, 180)]), white, line=False)
    near()
    p.path(strand_d([(150, 114), (170, 98), (186, 84)], (7, 5)), shade(blk, .12), line=False)       # the upright mane
    horn(p, [(192, 84), (184, 56), (166, 32), (140, 20), (124, 22)], 11, shade(hc, .18), rings=10, ring_col="#5a524a")
    ear(p, fr(.1, -.2), fr(-.24, -.5), 11, blk, inner=white)
    h = head(p, fr, blk, "bovid", eye=False, nose=False, m=.42, hs=.3, hm=.18, md=.16)
    with clipped(p, h["d"], blk):
        p.path(strand_d([fr(.3, -.1), fr(.6, .0), fr(1.0, .08)], (7, 5)), white, line=False)
        p.path(fr.d([(.36, .2), (.8, .14), (1.1, .2), (1.1, .5), (.36, .5)]), white, line=False)
        oval(p, *fr(.3, -.3), 4, 3, white, line=False)
    p.eye(*fr(.3, -.14), 2.8, iris="#120e0c", glint="#d8d0c8")
    horn(p, [(198, 84), (192, 54), (176, 28), (150, 14), (132, 14)], 12, hc, rings=10, ring_col="#6a625a")


@mam("saiga", "Saiga antelope")
def saiga(p):
    """the saiga: a stocky sandy antelope on short thin legs, the big bulbous drooping NOSE hanging over the mouth,
    the male's pale amber ringed horns rising nearly straight, a pale underside"""
    fur, pale, hc = "#c8a674", "#efe4d0", "#e2d0a4"
    p.shadow(126, 170)
    near = legs4(p, "hoof", (164, 164), (78, 160), 170, 84, fur, wf=20, wh=26, lowf=7, lowh=8, hock=.44)
    tail(p, [(56, 140), (50, 150)], 7, 5, fur)
    fr = Frame(184, 118, 46, 28)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((56, 138), (154, 130), (190, 166), 176, nape=nape, throat=throat, back=[(104, 132)], crest=2)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(50, 178), (120, 164), (200, 168), (200, 200), (50, 200)]), pale, line=False)
    near()
    horn(p, [fr(.16, -.3), fr(.12, -.8), fr(.2, -1.14)], 8, hc, rings=8, ring_col=shade(hc, -.3))
    ear(p, fr(.1, -.18), fr(-.2, -.44), 12, fur, inner=pale)
    head(p, fr, fur, "bovid", eye=False, nose=False, mouth=False, m=.44, hs=.32, hm=.2, md=.2)
    p.path(fr.d([(.6, -.36), (.84, -.4), (1.06, -.24), (1.12, .06), (1.04, .34), (.9, .32), (.84, .14), (.66, .1)]), fur)
    p.path(fr.d([(1.0, .04), (1.08, .06), (1.06, .2), (.98, .16)]), shade(fur, -.45), line=False)    # the nostrils
    for u in (.7, .78): p.stroke("M%d,%d l2,8" % fr(u, -.3), outline(fur), 1.4)
    p.eye(*fr(.36, -.14), 3)


@mam("springbok", "Springbok", note="shown pronking: leaping stiff-legged, back arched, the white crest raised")
def springbok(p):
    """the springbok pronking: all four legs held stiff and straight under it in mid-air, the back arched, the fold of
    white hair along the back fanned open; cinnamon back, a dark brown band along the flank, white belly, a white
    face with a brown stripe through the eye, short lyre-shaped ridged horns"""
    fur, band, white, blk = "#c88a4c", "#5a3420", "#f4efe6", "#231e1c"
    p.shadow(126, 150, opacity=.12)
    gy = G - 34
    near = legs4(p, "hoof", (156, 140), (78, 138), 158, 76, fur, wf=18, wh=24, lowf=6, lowh=7, spread=6, gy=gy, bend=.2)
    tail(p, [(52, 118), (44, 130)], 6, 4, white, tuft=blk, tuft_len=8)
    fr = Frame(186, 84, 44, 30)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((52, 120), (148, 110), (184, 144), 152, nape=nape, throat=throat, back=[(100, 104)], tuck=6, crest=2)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(40, 150), (120, 140), (200, 140), (200, 190), (40, 190)]), white, line=False)
        p.path(strand_d([(54, 140), (110, 138), (166, 136)], (8, 8)), band, line=False)
        oval(p, 48, 128, 10, 14, white, line=False)
    # the fold along the rear half of the back opened: short upright white strands
    s = "".join("M%s,%s l%s,-%s " % (f(x), f(118 - (x - 56) * .28), f((x - 84) * .04), f(15 - abs(x - 84) * .2)) for x in range(60, 112, 3))
    p.stroke(s, shade(white, -.42), 4.6)
    p.stroke(s, white, 2.4)
    p.stroke(smooth([(58, 118), (84, 110), (110, 104)], closed=False), white, 3)
    near()
    horn(p, [fr(.2, -.3), fr(.12, -.62), fr(.2, -.86), fr(.32, -.9)], 7, blk, rings=6, ring_col="#5a524a")
    ear(p, fr(.12, -.18), fr(-.16, -.6), 11, fur, inner=white)
    h = head(p, fr, white, "bovid", eye=False, nose=False, m=.44, hs=.3, hm=.14, md=.14)
    with clipped(p, h["d"], white):
        p.path(strand_d([fr(.2, -.2), fr(.6, -.02), fr(1.0, .1)], (6, 4)), band, line=False)
        p.path(fr.d([(-.1, -.5), (.4, -.5), (.4, -.28), (-.1, -.2)]), fur, line=False)
    p.eye(*fr(.34, -.14), 2.8, iris="#120e0c", glint="#d8d0c8")


@mam("sheep", "Sheep", note="a domestic ewe")
def sheep(p):
    """a domestic ewe: a thick lumpy fleece of cream wool over the whole body, the black face and ears sticking
    out sideways (as a Suffolk's), thin black legs below the wool"""
    wool, blk = "#ece4d0", "#2a2422"
    p.shadow(124, 176)
    near = legs4(p, "hoof", (164, 184), (74, 182), 168, 78, blk, wf=12, wh=16, lowf=6, lowh=7)
    pts = []
    for i in range(26):
        a = math.pi * 2 * i / 26
        r = 1 + (.07 if i % 2 else 0)
        pts.append((116 + math.cos(a) * 78 * r, 152 + math.sin(a) * 40 * r))
    body = smooth(pts)
    with clipped(p, body, wool):
        p.path(body, wool, line=False)
        rng = random.Random(5)
        d = ""
        for i in range(14):
            x, y = rng.uniform(50, 186), rng.uniform(122, 186)
            d += "M%d,%d a5,5 0 1,1 8,0 " % (x, y)
        p.stroke(d, shade(wool, -.18), 1.6)
    near(body=False)
    F = Frame(182, 124, 42, 34)
    p.path(F.d([(-.16, -.44), (.3, -.56), (.38, -.2), (.1, .16), (-.2, .1)]), wool)
    ear(p, F(.14, -.16), F(-.24, .0), 11, blk)
    head(p, F, blk, "bovid", eye=False, nose=False, m=.42, hs=.3, hm=.16, md=.16)
    oval(p, *F(.96, -.06), 2.4, 2, "#6a5a56", line=False)
    p.eye(*F(.4, -.12), 2.6, iris="#a08a20", glint="#f0e8d0")


# ==== cattle, buffalo, bison, yak ========================================================================================
@mam("water-buffalo", "Water buffalo")
def water_buffalo(p):
    """the water buffalo: big, slate-grey to black and nearly hairless, a straight back, the head held out level, the
    huge ridged horns growing out SIDEWAYS from the forehead and sweeping back in a wide flat crescent; paler grey
    lower legs, a pale chevron on the throat"""
    skin, legc, hc = "#3e3a38", "#8a8480", "#4e4844"
    p.shadow(124, 206)
    near = legs4(p, "hoof", (166, 156), (62, 152), 172, 72, skin, wf=32, wh=40, lowf=11, lowh=12, foot_="cloven")
    tail(p, [(30, 112), (24, 146), (24, 180)], 6, 4, skin, tuft=shade(skin, -.3), tuft_len=14)
    fr = Frame(186, 120, 60, 26)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((32, 110), (150, 100), (196, 160), 176, nape=nape, throat=throat, back=[(90, 104)], sag=4)
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
    ld = near()
    for d in ld:
        with clipped(p, d, skin): p.path(smooth([(40, 196), (220, 196), (220, 240), (40, 240)]), legc, line=False)
    horn(p, [(204, 104), (186, 100), (168, 94), (156, 80), (158, 64), (168, 56)], 14, shade(hc, -.15), rings=6, ring_col="#2a2624")
    ear(p, fr(.14, -.08), fr(-.16, .16), 13, skin, inner="#8a7a74")
    h = head(p, fr, skin, "bovid", eye=False, nose=False, m=.42, hs=.32, hm=.24, md=.2)
    with clipped(p, h["d"], skin):
        p.path(fr.d([(.86, -.5), (1.2, -.5), (1.2, .5), (.86, .5)]), "#5a5250", line=False)
    p.eye(*fr(.3, -.16), 3)
    horn(p, [(208, 106), (188, 108), (164, 104), (146, 92), (140, 72), (146, 54), (160, 46)], 18, hc, rings=10, ring_col="#2a2624")


@mam("steppe-bison", "Steppe bison", note="extinct (Ice Age Eurasia and North America): Bison priscus, of the cave paintings")
def steppe_bison(p):
    """the steppe bison: like the plains bison but longer-horned -- a huge hump over the shoulders, a shaggy mane and
    beard, lean hindquarters; red-brown with a darker front; the long black horns curving out, up and forward"""
    body_c, cape, dark = "#7a4a2a", "#a0683a", "#3a2416"
    p.shadow(126, 196)
    near = legs4(p, "hoof", (162, 162), (70, 152), 166, 80, dark, wf=28, wh=30, lowf=11, lowh=11)
    tail(p, [(48, 122), (42, 140), (42, 158)], 5, 4, body_c, tuft=dark, tuft_len=12)
    body = smooth([(48, 120), (90, 112), (124, 80), (150, 56), (182, 68), (204, 110), (200, 156), (186, 184), (160, 188),
                   (120, 172), (80, 168), (44, 148)])
    with clipped(p, body, body_c):
        p.path(body, body_c, line=False)
        p.path(smooth([(116, 54), (166, 44), (214, 86), (210, 190), (150, 196), (126, 150), (114, 96)]), cape, line=False)
        p.path(smooth([(150, 150), (190, 150), (210, 196), (160, 200)]), dark, line=False)
    near()
    fr = Frame(184, 126, 54, 58)
    p.shape([(196, 152), (214, 156), (212, 182), (204, 196, 0), (194, 176)], dark)
    h = head(p, fr, dark, "bovid", eye=False, hs=.38, jd=.36)
    with clipped(p, h["d"], dark):
        p.path(fr.d([(-.3, -.7), (.56, -.7), (.5, -.2), (.3, .0), (-.3, .2)]), cape, line=False)
    p.eye(*fr(.42, -.1), 3, iris="#120e0c", glint="#cfc6bb")
    horn(p, [fr(.2, -.36), fr(-.02, -.66), fr(.08, -1.0), fr(.34, -1.14)], 10, "#2a2420")


@mam("yak", "Yak")
def yak(p):
    """the yak: a big black-brown ox with a hump over the shoulders, a SKIRT of very long shaggy hair hanging from the
    flanks and chest nearly to the ground, a bushy horse-like tail, pale grey muzzle, long pale horns curving out, up
    and forward with dark tips"""
    fur, hair, hc = "#2c2420", "#3c322c", "#d8ccb4"
    p.shadow(124, 200)
    near = legs4(p, "hoof", (166, 176), (70, 174), 170, 74, fur, wf=24, wh=28, lowf=9, lowh=10)
    near(body=False)
    p.path(smooth([(40, 112), (26, 140), (14, 180), (20, 204, 0), (30, 190), (36, 206, 0), (44, 186), (50, 150), (52, 120)]),
           hair)                                                                                  # the bushy plume tail
    body = smooth([(34, 112), (80, 98), (122, 84), (150, 52), (186, 70), (204, 126), (200, 160), (180, 168), (60, 168), (30, 150)])
    p.path(body, fur)
    # the skirt: long shaggy locks from the lower flanks and the chest, ending well above the hooves
    sk = ragged([(206, 128), (196, 146), (130, 150), (46, 140)], 192, 40, 204, 14, seed=3, depth=18)
    p.shape(sk, hair, t=.5)
    with clipped(p, smooth(sk, t=.5), hair):
        p.stroke("".join("M%s,%s l-2,40 " % (f(x), f(156 + (x * 7) % 9)) for x in range(52, 204, 8)), shade(hair, .16), 1.6)
    fr = Frame(184, 126, 50, 44)
    h = head(p, fr, fur, "bovid", eye=False, nose=False, m=.42, hs=.3, hm=.24, md=.22)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.78, -.5), (1.2, -.5), (1.2, .6), (.78, .6)]), "#8a8078", line=False)
    ear(p, fr(.14, -.14), fr(-.12, .06), 11, fur)
    p.eye(*fr(.34, -.16), 2.8, iris="#120e0c", glint="#cfc6bb")
    for dx, dy, c in ((12, -6, shade(hc, -.25)), (0, 0, hc)):
        T = lambda q: (q[0] + dx, q[1] + dy)
        horn(p, [T(q) for q in [(198, 118), (184, 104), (180, 86), (188, 70), (202, 62)]], 10, c)
        horn(p, [T(q) for q in [(191, 68), (196, 64.5), (202, 62)]], 2.6, "#2a2420")        # the dark tip


@mam("wildebeest", "Blue wildebeest")
def wildebeest(p):
    """the blue wildebeest (gnu): high front-heavy shoulders sloping down to thin hindquarters, slate grey with dark
    vertical BANDS over the neck and fore-body, a black upright mane, a long black beard under the throat, a long
    black face, cow-like horns curving out, down and up; a long black horse-like tail"""
    fur, blk, hc = "#6e6e70", "#1e1c1c", "#2e2a28"
    p.shadow(126, 184)
    near = legs4(p, "hoof", (164, 140), (74, 142), 172, 80, fur, wf=22, wh=26, lowf=7, lowh=8, hock=.44)
    tail(p, [(50, 124), (42, 150), (40, 182)], 6, 4, blk, tuft=blk, tuft_len=24)
    fr = Frame(188, 98, 58, 60)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((50, 126), (150, 98), (192, 150), 162, nape=nape, throat=throat, back=[(100, 114)], tuck=4, hump=8, crest=4)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        stripes(p, body, range(112, 196, 9), 96, 150, shade(fur, -.32), w=4, slant=-4, taper=.5)
    near()
    locks(p, [(176, 146), (182, 144), (188, 140)], 26, blk, w=9, lean=-2, seed=2, line=False)    # the beard
    p.path(strand_d([(142, 100), (166, 86), (186, 78)], (8, 6)), blk, line=False)                 # the mane
    horn(p, [(206, 90), (216, 94), (226, 98), (232, 88), (228, 76)], 8, shade(hc, .25))          # the far horn
    ear(p, fr(.12, -.14), fr(-.16, -.36), 11, fur)
    h = head(p, fr, fur, "bovid", eye=False, nose=False, m=.4, hs=.3, hm=.2, md=.2)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.3, -.5), (1.2, -.5), (1.2, .12), (.3, .0)]), blk, line=False)
    p.eye(*fr(.28, -.14), 2.8, iris="#120e0c", glint="#cfc6bb")
    oval(p, 204, 92, 10, 6, hc, rot=-20)                                                         # the boss
    horn(p, [(206, 92), (194, 98), (184, 108), (178, 98), (182, 82)], 10, hc)


@mam("zebra", "Plains zebra")
def zebra(p):
    """the plains zebra: white with bold black STRIPES -- vertical on the neck and body, bending back over the rump,
    horizontal round the legs -- an upright striped mane, a black muzzle, the tail with a black tuft"""
    white, blk = "#f4f0e8", "#1e1a1a"
    p.shadow(124, 176)
    near = legs4(p, "hoof", (164, 156), (70, 152), 170, 76, white, far=shade(white, -.2), wf=24, wh=30, lowf=10, lowh=11,
                 foot_="hoof", fcol=blk)
    tail(p, [(46, 128), (36, 152), (34, 180)], 7, 5, white, tuft=blk, tuft_len=16)
    fr = Frame(196, 96, 52, 48)
    nape, throat = neck_pts(fr, HEADS["equid"])
    body = torso((46, 126), (150, 116), (190, 158), 170, nape=nape, throat=throat, back=[(98, 122)], sag=2, crest=8)
    segs = [((x + 4, 76), (x - 8, 172), 8, -2, .5) for x in range(206, 110, -12)]
    segs += [((x, 114), (x - 18, 176), 8, 4, .5) for x in range(104, 70, -12)]
    segs += [((54, 120), (40, 150), 7, 3, .5), ((66, 116), (50, 162), 7, 4, .5)]
    with clipped(p, body, white):
        p.path(body, white, line=False)
        p.path(wedges(segs), blk, line=False)
    leg_bars(p, near(), range(172, 222, 9), blk, white, w=4.4, slope=2)
    p.path(strand_d([(154, 116), (176, 98), (196, 86)], (9, 7)), white)
    with clipped(p, strand_d([(154, 116), (176, 98), (196, 86)], (9, 7)), white):
        p.stroke("".join("M%d,80 L%d,124 " % (x, x) for x in range(152, 200, 7)), blk, 3)
    ear(p, fr(.12, -.24), fr(-.02, -.62), 11, white, inner=blk)
    h = head(p, fr, white, "equid", eye=False)
    with clipped(p, h["d"], white):
        p.path(wedges([(fr(u, -.4), fr(u + .06, .4), 5, 0, .6) for u in (.1, .22, .34, .46, .58)]), blk, line=False)
        p.path(fr.d([(.8, -.5), (1.2, -.5), (1.2, .6), (.78, .6)]), blk, line=False)
    p.eye(*fr(.3, -.14), 2.8)


# ==== rhinos, tapirs, pigs, the horned giants =============================================================================
@mam("rhinoceros", "White rhinoceros", dx=-10)
def rhinoceros(p):
    """the white rhino: a huge grey barrel on short pillar legs, the hump on the neck, the long head carried low with
    the square lips grazing, two horns on the nose -- a long front horn and a shorter one behind -- tubular ears, the
    skin in folds"""
    skin, hc = "#8e8880", "#b4aa98"
    p.shadow(124, 214)
    near = legs4(p, "pillar", (156, 170), (62, 168), 160, 68, skin, wf=34, wh=40)
    tail(p, [(28, 128), (22, 146), (22, 160)], 5, 3, skin, tuft=shade(skin, -.4), tuft_len=8)
    body = smooth([(26, 150), (36, 110), (80, 92), (126, 94), (150, 82), (176, 94), (196, 132), (190, 168), (156, 186),
                   (100, 188), (42, 180)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p): p.path(smooth([(40, 196), (110, 178), (200, 172), (200, 200), (40, 200)]), shade(skin, -.12), line=False)
        for pts in ([(146, 90), (140, 130), (146, 178)], [(64, 96), (58, 136), (62, 178)]):
            line(p, pts, shade(skin, -.25), 2)
    near()
    F = Frame(176, 136, 66, 30)
    ear(p, F(.12, -.32), F(-.04, -.7), 12, skin, inner=shade(skin, -.25), round_=.6)
    head(p, F, skin, "equid", eye=False, nose=False, mouth=False, m=.42, hs=.34, hm=.24, md=.26, jd=.38)
    horn(p, [F(.58, -.26), F(.62, -.46), F(.58, -.58)], 15, hc)
    horn(p, [F(.8, -.22), F(.84, -.54), F(.74, -.84)], 20, hc)
    p.eye(*F(.4, -.12), 2.4)
    for pts in ([F(.3, -.16), F(.24, .2)], [F(.98, .1), F(.82, .14)]): line(p, pts, shade(skin, -.3), 1.8)


@mam("woolly-rhinoceros", "Woolly rhinoceros", note="extinct (Ice Age Eurasia)", dx=-10)
def woolly_rhinoceros(p):
    """the woolly rhino: a stocky rhino in a shaggy red-brown coat, a big shoulder hump, the head carried low, the
    very long FLATTENED front horn sweeping forward and up, a smaller second horn, small ears, short legs"""
    fur, hc = "#7a4c2c", "#3a3028"
    p.shadow(124, 212)
    near = legs4(p, "pillar", (156, 176), (64, 174), 160, 70, fur, wf=30, wh=36)
    tail(p, [(28, 128), (22, 146), (22, 160)], 5, 3, fur, tuft=shade(fur, -.4), tuft_len=10)
    body = smooth([(26, 150), (36, 112), (80, 98), (124, 92), (150, 70), (176, 84), (196, 128), (190, 168), (156, 188),
                   (100, 190), (42, 182)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(116, 92), (150, 64), (180, 80), (170, 102), (130, 106)]), shade(fur, .16), line=False)
    locks(p, [(x, 178) for x in range(40, 190, 12)], 22, shade(fur, -.15), w=12, lean=-3, seed=6, line=False)
    near()
    F = Frame(176, 140, 60, 32)
    ear(p, F(.12, -.32), F(-.02, -.62), 11, fur, round_=.6)
    head(p, F, fur, "equid", eye=False, nose=False, mouth=False, m=.42, hs=.34, hm=.24, md=.26, jd=.38)
    horn(p, [F(.56, -.26), F(.6, -.46), F(.54, -.58)], 13, hc)
    horn(p, [F(.86, -.2), F(.96, -.54), F(.92, -.9), F(.8, -1.14)], 17, hc)
    p.eye(*F(.4, -.12), 2.4)


@mam("tapir", "Malayan tapir")
def tapir(p):
    """the Malayan tapir: a heavy rounded body, BLACK at the front (head, shoulders, forelegs) and on the hind legs, a
    broad WHITE saddle over the back and belly between; a short drooping flexible snout, small oval white-rimmed ears,
    a stubby tail"""
    blk, white = "#221e1e", "#ece8e0"
    p.shadow(124, 200)
    near = legs4(p, "hoof", (164, 176), (66, 172), 168, 70, blk, wf=24, wh=30, lowf=10, lowh=11, foot_="pillar")
    tail(p, [(34, 140), (28, 148)], 6, 4, blk)
    body = smooth([(30, 158), (40, 124), (90, 108), (150, 112), (186, 128), (196, 160), (176, 186), (100, 192), (40, 186)])
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        p.path(smooth([(70, 96), (140, 96), (150, 140), (136, 200), (66, 200), (62, 150)]), white, line=False)
    near()
    F = Frame(178, 136, 54, 26)
    round_ear(p, F(.14, -.42), 6, white, ry=9)
    round_ear(p, F(.16, -.4), 4, blk, ry=7)
    head(p, F, blk, "pig", eye=False, nose=False, mouth=False, m=.5, hs=.4, hm=.18, md=.2, jd=.36)
    strand(p, [F(.86, -.1), F(1.1, .0), F(1.22, .2)], (14, 8), blk)                            # the short trunk
    p.eye(*F(.4, -.14), 2.4, iris="#0e0a09", glint="#a8a09a")


@mam("warthog", "Common warthog")
def warthog(p):
    """the warthog: grey, nearly naked, a long mane of bristly hair down the neck and back, the big flat head with
    the warts on its face, the curving ivory TUSKS up out of the mouth, the thin tail held straight UP with its tuft
    (as it trots), kneeling-short legs"""
    skin, mane, tc = "#8a7e74", "#4a3e36", "#efe6d0"
    p.shadow(126, 180)
    near = legs4(p, "hoof", (168, 172), (78, 170), 176, 82, skin, wf=18, wh=24, lowf=7, lowh=8, spread=8, walk=6)
    tail(p, [(52, 136), (48, 110), (50, 86)], 4, 3, skin, tuft=mane, tuft_len=14)
    sheet = [(x, 120 - (x - 60) * .12 - (9 if i % 2 else 0), 0) for i, x in enumerate(range(176, 54, -10))]
    p.shape(sheet + [(60, 140), (176, 120)], mane, t=.6)
    body = smooth([(50, 160), (58, 132), (100, 122), (150, 120), (180, 124), (196, 150), (186, 178), (130, 182), (70, 178)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
    near()
    F = Frame(166, 134, 80, 30)
    far = shade(skin, -.25)
    # the far warts and upper tusk peep out behind the head
    for u, v0, v1, c in ((.56, -.2, -.5, far), (.76, -.1, -.4, far)):
        p.shape([F(u - .06, v0), F(u + .02, v1, ), F(u + .07, v0)], c, t=.5)
    horn(p, [F(.84, .1), F(.96, -.1), F(.98, -.36), F(.9, -.52)], 7, shade(tc, -.2))
    ear(p, F(.12, -.32), F(.0, -.66), 13, skin, inner=mane)
    # the near warts: conical bumps on the outline, a pair below the eye and a pair by the tusks
    for u, v0, v1 in ((.5, -.16, -.46), (.72, -.08, -.38), (.54, .2, .5), (.74, .18, .44)):
        p.shape([F(u - .06, v0), F(u + .01, v1), F(u + .07, v0)], skin, t=.5)
    head(p, F, skin, "pig", eye=False, nose=False, mouth=False, m=.5, hs=.42, hm=.3, md=.24, jd=.42)
    oval(p, *F(1.0, -.02), 7, 15, "#4a3c36", rot=30)                                              # the snout disc
    for dv in (-.1, .06): oval(p, *F(1.0, dv), 1.8, 2.6, "#1e1614", line=False)
    horn(p, [F(.84, .18), F(.92, .12), F(.94, -.02)], 4.4, tc)                                   # the lower tusk
    horn(p, [F(.8, .16), F(.92, -.04), F(.92, -.34), F(.82, -.52)], 8, tc)                        # the upper tusk
    p.eye(*F(.36, -.22), 2.6)


@mam("uintatherium", "Uintatherium", note="extinct (Eocene North America): a rhino-sized dinocerate")
def uintatherium(p):
    """the uintathere: a rhino-sized, heavy grey beast on pillar legs; the long flat skull crowned with THREE pairs of
    blunt knobby horns -- over the nose, over the eyes, and the biggest at the back of the head -- and the male's
    long dagger-like upper canines reaching down past the chin"""
    skin, knob, tusk = "#7e766c", "#9a8e80", "#efe6d0"
    p.shadow(124, 214)
    near = legs4(p, "pillar", (156, 170), (62, 168), 160, 68, skin, wf=32, wh=38)
    tail(p, [(28, 128), (22, 146), (22, 160)], 5, 3, skin, tuft=shade(skin, -.4), tuft_len=8)
    body = smooth([(26, 150), (36, 110), (90, 96), (150, 96), (180, 110), (196, 140), (190, 170), (156, 186), (100, 188),
                   (42, 180)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p): p.path(smooth([(40, 196), (110, 178), (200, 172), (200, 200), (40, 200)]), shade(skin, -.12), line=False)
    near()
    F = Frame(176, 128, 66, 14)
    head(p, F, skin, "equid", eye=False, nose=False, mouth=False, m=.42, hs=.3, hm=.16, md=.18, jd=.34)
    for (u, a, w, L) in ((.08, -.3, 16, .36), (.44, -.24, 12, .24), (.84, -.12, 10, .18)):    # the three pairs of knobs
        b, t = F(u, a), F(u + .04, a - L)
        p.path(strand_d([b, t], (w, w * .8)), knob)
    p.leaf(F(.72, .08), F(.68, .74), 8, tusk, bend=-.1, round_=.25, width=2)
    round_ear(p, F(.16, -.12), 6, skin)
    p.eye(*F(.4, -.1), 2.4)


# ==== weasels, wolverine, skunk, small ground mammals =====================================================================
@mam("weasel", "Least weasel")
def weasel(p):
    """the weasel: tiny, very long and slender on short legs, warm brown above and WHITE below along a sharp line, a
    small flat head with small round ears, a short brown tail"""
    fur, white = "#9a6232", "#f4efe6"
    p.shadow(128, 186)

    def pat(b):
        with under(p): p.path(smooth([(60, 210), (120, 198), (200, 186), (220, 196), (220, 220), (60, 220)]), white, line=False)
    body, h, F = _long(p, fur, y=198, x0=50, x1=188, h=28, fr=(182, 176, 40, 10), tail_pts=[(52, 188), (36, 194), (22, 198)],
                       tail_w=(9, 7), wf=12, wh=14, pat=pat, arch=6)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.3, .14), (.7, .1), (1.2, .06), (1.2, .6), (.3, .6)]), white, line=False)
    round_ear(p, F(.2, -.34), 5, fur, inner=shade(fur, -.3))
    p.eye(*F(.54, -.12), 2.4, iris="#0e0a08", glint="#c8c0b8")
    whiskers(p, F, "#4a3a2c", u=.9, v=.02)


@mam("wolverine", "Wolverine")
def wolverine(p):
    """the wolverine: a stocky, bear-like big weasel, dark chocolate brown with a broad pale TAN band from the shoulder
    along the flank to the rump and over the base of the tail, a paler grey brow, a bushy tail, big clawed feet"""
    fur, band, pale = "#3a2a20", "#c49a62", "#8a7a6a"
    p.shadow(126, 186)
    near = legs4(p, "plant", (166, 182), (80, 180), 178, 82, fur, wf=24, wh=28, spread=10, claws=True)
    tail(p, [(52, 160), (34, 168), (22, 182)], 20, 14, fur)
    body = smooth([(50, 168), (64, 138), (110, 128), (160, 132), (190, 150), (190, 186), (150, 196), (90, 196), (56, 190)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(strand_d([(40, 160), (90, 148), (140, 150), (176, 150)], (14, 16, 14, 8)), band, line=False)
    near()
    F = Frame(176, 156, 46, 12)
    round_ear(p, F(.2, -.4), 6, fur, inner=pale)
    h = head(p, F, fur, "ursid", eye=False, nose=False, mouth=False, m=.54, hs=.42, hm=.16, md=.16, jd=.38)
    with clipped(p, h["d"], fur):
        p.path(strand_d([F(.1, -.38), F(.4, -.4), F(.66, -.3)], (8, 6)), pale, line=False)
    oval(p, *F(.97, -.1), 3.4, 2.8, NOSE, line=False)
    p.eye(*F(.5, -.14), 2.4, iris="#0e0a08", glint="#c8c0b8")


@mam("skunk", "Striped skunk")
def skunk(p):
    """the striped skunk: glossy black, a thin white stripe up the face and a broad white band from the crown that
    splits into two stripes along the back; the huge bushy plume of a tail raised high, black and white"""
    blk, white = "#1e1a1a", "#f4f0e8"
    p.shadow(128, 176)
    near = legs4(p, "plant", (166, 196), (84, 194), 176, 86, blk, wf=18, wh=22, spread=10, claws=True)
    tp = [(66, 170), (46, 148), (40, 108), (54, 78), (80, 70)]
    td = strand(p, tp, (26, 34, 36, 30, 18), blk)
    with clipped(p, td, blk):
        p.path(strand_d([(58, 168), (44, 140), (42, 104), (58, 80), (82, 72)], (8, 12, 14, 10, 6)), white, line=False)
    body = smooth([(62, 190), (70, 160), (110, 146), (156, 148), (186, 166), (186, 196), (140, 208), (90, 208)])
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        p.path(strand_d([(176, 150), (130, 146), (80, 160)], (16, 10, 8)), white, line=False)
    near()
    F = Frame(178, 168, 44, 14)
    round_ear(p, F(.2, -.38), 5, blk)
    h = head(p, F, blk, "mustelid", eye=False, nose=False, m=.58, hs=.4, hm=.16, md=.14, jd=.34)
    with clipped(p, h["d"], blk):
        p.path(strand_d([F(.1, -.4), F(.5, -.34), F(.86, -.14)], (14, 4)), white, line=False)
    oval(p, *F(.98, -.08), 3, 2.6, "#3a3232", line=False)
    p.eye(*F(.54, -.12), 2.4, iris="#0e0a08", glint="#a8a0a0")


@mam("shrew", "Common shrew")
def shrew(p):
    """the shrew: a tiny mouse-like insect-eater, dark grey-brown above, paler below, a long pointed mobile SNOUT
    bristling with whiskers, tiny eyes, ears hidden in the fur, short legs and a long thin tail"""
    fur, pale, pink = "#5a4a40", "#a89888", "#d8a49a"
    p.shadow(122, 180)
    tail(p, [(60, 204), (38, 212), (18, 218)], 6, 3, fur)
    near = legs4(p, "short", (160, 214), (80, 212), 168, 84, fur, wf=10, wh=14, spread=8, foot_="pad", fcol=pink)
    body = smooth([(56, 206), (66, 176), (110, 164), (160, 170), (186, 190), (178, 214), (120, 222), (72, 220)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(80, 228), (130, 212), (200, 200), (200, 230), (80, 230)]), pale, line=False)
    near()
    F = Frame(170, 184, 56, 14)
    head(p, F, fur, "rodent", eye=False, nose=False, mouth=False, pts=[(0, -.2), (.2, -.34), (.46, -.26), (.8, -.1),
                                                                         (1.0, -.02, 0), (.94, .06), (.6, .12), (.3, .24),
                                                                         (.06, .2)])
    oval(p, *F(.99, -.02), 2.2, 2, pink, line=False)
    p.eye(*F(.36, -.1), 1.8, iris="#0e0a08", glint="#c8c0b8")
    whiskers(p, F, "#3a302a", u=.82, v=-.06, n=4, L=.22)


@mam("star-nosed-mole", "Star-nosed mole")
def star_nosed_mole(p):
    """the star-nosed mole: a dark velvety mole with big clawed digging forefeet and a fairly long scaly tail, its
    nose ringed by the pink fleshy STAR of 22 short tentacles"""
    fur, pink = "#2c2624", "#e48a94"
    p.shadow(128, 186)
    tail(p, [(52, 196), (32, 198), (14, 202)], 9, 5, "#5a4440")
    leg(p, "short", (78, 212), 84, fur, w=14, front=False, foot_="pad", fcol=pink)
    body = smooth([(50, 204), (60, 176), (110, 164), (166, 168), (196, 186), (192, 214), (130, 224), (70, 222)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(80, 174), (130, 166), (180, 176), (130, 180)]), shade(fur, .25), line=False)
    p.path(strand_d([(194, 194), (208, 196)], (14, 10)), fur)
    p.path(smooth([(156, 204), (176, 198), (192, 210), (194, 228, 0), (158, 230, 0)]), shade(pink, -.1))
    for x in (170, 178, 186, 194): p.leaf((x, 226), (x + 6, 232), 4, "#3a3028", round_=.3)
    c = (212, 196)
    for i in range(11):                                     # the star: a ring of fleshy tentacles round the nostrils
        a = math.radians(-100 + i * 20)
        p.leaf((c[0] + math.cos(a) * 3, c[1] + math.sin(a) * 4), (c[0] + math.cos(a) * 16, c[1] + math.sin(a) * 15), 6, pink,
               round_=.5, width=1.6)
    oval(p, *c, 4, 5, shade(pink, -.15), width=1.6)


@mam("vole", "Field vole")
def vole(p):
    """the vole: a small chubby round rodent, grey-brown, a blunt rounded face, small eyes, the small round ears half
    hidden in the fur, short legs and a SHORT tail"""
    fur, pale = "#7a6450", "#b4a490"
    p.shadow(124, 150)
    tail(p, [(66, 206), (54, 212), (46, 214)], 6, 4, fur)
    near = legs4(p, "short", (156, 214), (88, 212), 164, 92, fur, wf=12, wh=16, spread=8, foot_="pad", fcol="#b89a8a")
    body = smooth([(62, 206), (70, 168), (110, 150), (154, 156), (178, 180), (172, 214), (120, 224), (76, 222)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(80, 228), (130, 212), (200, 204), (200, 230), (80, 230)]), pale, line=False)
    near()
    F = Frame(160, 172, 38, 16)
    round_ear(p, F(.24, -.4), 5, fur, inner=shade(fur, -.3))
    head(p, F, fur, "rodent", eye=False, nose=False, m=.62, hs=.52, hm=.34, md=.3, jd=.42)
    oval(p, *F(.97, -.1), 2.6, 2.2, "#3a2e28", line=False)
    p.eye(*F(.52, -.16), 2.4)
    whiskers(p, F, "#3a302a", u=.9, v=-.02)


@mam("wombat", "Common wombat")
def wombat(p):
    """the wombat: a solid round barrel of a marsupial on very short strong legs, grizzled grey-brown, a broad blunt
    head with small rounded ears and a big naked dark nose, no visible tail"""
    fur, nose = "#7c6c5a", "#2e2622"
    p.shadow(124, 190)
    near = legs4(p, "plant", (164, 200), (76, 198), 172, 78, fur, wf=26, wh=30, spread=10, claws=True)
    body = smooth([(40, 196), (46, 158), (90, 132), (150, 134), (186, 160), (188, 200), (140, 214), (70, 214)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(70, 142), (120, 128), (170, 144), (120, 150)]), shade(fur, .16), line=False)
        spots(p, body, (50, 140, 180, 200), shade(fur, -.14), r=1.4, gap=12, seed=3, squash=1)
    near()
    F = Frame(172, 162, 50, 14)
    round_ear(p, F(.16, -.44), 7, fur, inner=shade(fur, -.3), ry=9)
    head(p, F, fur, "ursid", eye=False, nose=False, mouth=False, m=.56, hs=.46, hm=.2, md=.2, jd=.42)
    p.path(F.d([(.82, -.24), (1.02, -.22), (1.04, .08), (.84, .1)]), nose, line=False)
    p.eye(*F(.48, -.16), 2.4, iris="#0e0a08", glint="#c8c0b8")


@mam("squirrel", "Red squirrel")
def squirrel(p):
    """the red squirrel sitting up: rusty red with a cream belly, the huge bushy tail curled up over its back, tufted
    ears, a nut held in the forepaws"""
    fur, pale = "#b8562a", "#f0e2c8"
    p.shadow(120, 110)
    td = p.path(smooth([(104, 226), (62, 222), (38, 192), (36, 148), (52, 110), (82, 88), (110, 90), (126, 104), (124, 122),
                        (112, 136), (106, 170), (112, 204)], t=.9), fur)   # the bushy tail, a solid plume
    with clipped(p, td, fur):
        p.stroke(smooth([(96, 214), (58, 196), (52, 150), (66, 116), (94, 100)], closed=False), shade(fur, -.18), 2)
    body, thigh, h, F = upright(p, fur, hip=(124, 204), top=128, w=52, head_fr=(118, 124, 40, 10), kind="rodent",
                                hk=dict(m=.6, hs=.48, hm=.28, md=.24))
    with clipped(p, body, fur):
        with under(p): p.path(smooth([(130, 140), (156, 150), (156, 230), (132, 230)]), pale, line=False)
    restroke(p, thigh, fur)
    oval(p, 150, 164, 7, 8, "#8a5a2a")
    p.stroke("M146,158 L154,158", "#5a3a1a", 1.6)
    leg(p, "short", (140, 150), 148, fur, w=9, gy=172, foot_="pad")
    e = F(.16, -.4)
    ear(p, e, (e[0] - 2, e[1] - 18), 10, fur, inner=shade(fur, -.25))
    p.leaf((e[0] - 2, e[1] - 14), (e[0] - 6, e[1] - 26), 6, shade(fur, -.3))                  # the ear tuft
    p.eye(*F(.46, -.16), 3)
    oval(p, *F(.98, -.06), 2.4, 2, "#3a2418", line=False)


@mam("sea-otter", "Sea otter", note="shown floating on its back, a shellfish on its chest")
def sea_otter(p):
    """the sea otter afloat on its back: a dark brown body lying in the water belly-up, the pale grizzled head
    raised, a clam held on its chest in the forepaws, the webbed hind flippers sticking up at the other end"""
    fur, face, water, shell = "#5a4232", "#d8c8b0", "#6a9ac0", "#b8a898"
    strand(p, [(54, 178), (30, 180), (12, 174)], (14, 8), shade(fur, -.15))
    p.leaf((56, 170), (36, 140), 20, shade(fur, -.2), round_=.6)
    p.leaf((64, 168), (52, 136), 20, fur, round_=.6)
    body = smooth([(46, 182), (60, 162), (120, 152), (170, 154), (196, 166), (184, 184), (110, 192), (56, 190)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(80, 160), (130, 150), (176, 156), (130, 164)]), shade(fur, .2), line=False)
    F = Frame(170, 152, 46, -18)
    round_ear(p, F(.18, -.42), 5, shade(face, -.2))
    head(p, F, face, "mustelid", eye=False, nose=False, m=.6, hs=.48, hm=.2, md=.16, jd=.42)
    oval(p, *F(.97, -.06), 3.4, 2.8, NOSE, line=False)
    p.eye(*F(.52, -.14), 2.6, iris="#0e0a08", glint="#c8c0b8")
    whiskers(p, F, "#efe8dc", u=.86, v=.06)
    oval(p, 150, 150, 10, 7, shell, rot=-10)
    for a in (-4, 0, 4): p.stroke("M150,156 L%d,144" % (150 + a * 2), shade(shell, -.3), 1.2)
    for x in (140, 160): oval(p, x, 154, 6, 5, shade(fur, -.2))                            # the forepaws holding it
    wv = [(18, 186)] + [(x, 180 + (4 if (x // 24) % 2 else -2)) for x in range(34, 226, 24)] + [(238, 184), (230, 204), (190, 216),
                                                                                             (66, 216), (24, 204)]
    p.path(smooth(wv, t=.7), water, line=shade(water, -.35), width=2.6)
    p.stroke("M70,200 q12,-5 24,0 q12,5 24,0 M150,206 q12,-5 24,0", shade(water, .25), 2.2)


# ==== in the trees: apes, lemurs, lorises, sloths, gliders ===============================================================
def limb(p, pts, w, col, end=None, end_r=6, end_col=None):
    """an arm or leg as a tapering tube through pts, with a hand or foot (an oval) at its end"""
    d = strand(p, pts, w, col)
    if end: oval(p, *pts[-1], end_r, end_r * .8, end_col or shade(col, -.15), width=2.2)
    return d


@mam("siamang", "Siamang", note="shown hanging from a branch")
def siamang(p):
    """the siamang, the biggest gibbon: shaggy black all over, hanging from a branch by its VERY long arms, short bent
    legs, no tail; a bare dark face and the big grey-pink throat sac blown up under the chin"""
    blk, sac, face = "#1e1a1a", "#c4aaa6", "#3a3232"
    strand(p, [(0, 38), (128, 32), (256, 40)], (12, 10), BRANCH)
    limb(p, [(116, 108), (104, 72), (96, 40)], (14, 10), shade(blk, .12), end=True, end_r=7)
    limb(p, [(126, 176), (106, 196), (116, 214)], (18, 13), shade(blk, .12), end=True, end_r=8)
    body = smooth([(108, 116), (126, 100), (150, 104), (156, 140), (148, 182), (124, 190), (108, 164)])
    p.path(body, blk)
    limb(p, [(144, 180), (164, 198), (152, 216)], (20, 14), blk, end=True, end_r=8)
    limb(p, [(146, 110), (156, 72), (162, 40)], (16, 11), blk, end=True, end_r=7)
    F = Frame(120, 100, 40, 6)
    oval(p, *F(.62, .58), 17, 14, sac)                                                         # the throat sac
    h = head(p, F, blk, "primate", eye=False, nose=False, mouth=False, snout=.3, hs=.56)
    with clipped(p, h["d"], blk):
        p.path(F.d([(.5, -.36), (.8, -.36), (1.1, -.2), (1.1, .5), (.5, .5), (.44, .0)]), face, line=False)
    p.eye(*F(.66, -.18), 2.4, iris="#3a2010", glint="#c8c0b8")
    dot(p, *F(.96, .02), 1.4, 1.2, "#120e0c")


@mam("spider-monkey", "Spider monkey", note="shown hanging by its tail and one arm")
def spider_monkey(p):
    """the black-handed spider monkey: slim, golden-brown with black hands, feet and face-mask, very long thin arms and
    legs, the long PREHENSILE tail wrapped round the branch above, one arm reaching up to it, the others hanging"""
    fur, blk, skin = "#b6844e", "#2a2220", "#d8b494"
    strand(p, [(0, 40), (128, 34), (256, 42)], (12, 10), BRANCH)
    tp = [(98, 130), (84, 96), (76, 62), (78, 40), (90, 26), (100, 36), (92, 46)]
    strand(p, tp, (9, 8, 7, 6, 5, 5, 4), fur)                                                  # the tail, round the branch
    limb(p, [(112, 154), (100, 190), (96, 224)], (11, 8), shade(fur, -.2), end=True, end_r=6, end_col=blk)
    body = smooth([(100, 126), (116, 112), (138, 118), (142, 150), (132, 172), (110, 170), (98, 148)])
    p.path(body, fur)
    limb(p, [(128, 164), (140, 196), (132, 226)], (13, 9), fur, end=True, end_r=6, end_col=blk)
    limb(p, [(132, 124), (150, 84), (160, 40)], (11, 8), fur, end=True, end_r=6, end_col=blk)
    limb(p, [(130, 130), (156, 152), (166, 186)], (11, 8), fur, end=True, end_r=6, end_col=blk)
    F = Frame(136, 114, 38, 14)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.3, hs=.56)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.46, -.4), (.8, -.4), (1.1, -.2), (1.1, .5), (.5, .5), (.42, .0)]), blk, line=False)
        p.path(F.d([(.56, -.3), (.78, -.3), (.78, -.06), (.56, -.06)]), skin, line=False)
    p.eye(*F(.66, -.18), 2.4, iris="#3a2010", glint="#c8c0b8")


@mam("sifaka", "Verreaux's sifaka", note="shown 'dancing': hopping sideways upright on its hind legs")
def sifaka(p):
    """Verreaux's sifaka dancing across open ground: upright on its long hind legs, arms held up and out for balance,
    creamy-white fur, a chocolate-brown crown, a bare black face with yellow-orange eyes, the long white tail"""
    white, cap, face = "#f0ece2", "#6a4a34", "#2a2420"
    p.shadow(128, 140)
    strand(p, [(108, 180), (80, 196), (58, 214), (36, 222)], (16, 13, 10, 7), white)
    limb(p, [(116, 186), (96, 206), (110, 230)], (20, 14), shade(white, -.12), end=True, end_r=9)
    limb(p, [(124, 112), (102, 92), (96, 70)], (11, 8), shade(white, -.12), end=True, end_r=5, end_col=face)
    body = smooth([(108, 186), (106, 150), (116, 112), (136, 104), (148, 120), (146, 160), (134, 194)])
    p.path(body, white)
    limb(p, [(130, 186), (154, 206), (144, 230)], (22, 15), white, end=True, end_r=9)
    limb(p, [(140, 114), (164, 100), (176, 80)], (11, 8), white, end=True, end_r=5, end_col=face)
    F = Frame(128, 96, 36, 8)
    h = head(p, F, white, "primate", eye=False, nose=False, mouth=False, snout=.5, hs=.56)
    with clipped(p, h["d"], white):
        p.path(F.d([(-.1, -.8), (.6, -.8), (.56, -.36), (.1, -.3)]), cap, line=False)
        p.path(F.d([(.48, -.3), (.8, -.3), (1.1, -.2), (1.1, .5), (.56, .5), (.46, .1)]), face, line=False)
    p.eye(*F(.66, -.16), 2.8, iris="#e0a020", ring="#120e0c")


@mam("slow-loris", "Slow loris", note="shown on a branch")
def slow_loris(p):
    """the slow loris sitting hunched on a branch, its face turned to us: a compact round woolly grey-brown body, a
    dark stripe from the crown down the spine, no visible tail; a round head, HUGE round eyes in dark rings with a
    WHITE stripe down the nose between them, small round ears half hidden in the fur; four short limbs of equal length,
    the hands and feet gripping the branch (thumb and big toe opposed, under it)"""
    fur, dk, white, hand = "#a8886a", "#5a3a2a", "#f4ece0", "#3e2e26"
    by = lambda x: 212 - x * .05
    strand(p, [(4, by(4)), (128, by(128)), (252, by(252))], (12, 11), BRANCH)
    far = shade(fur, -.22)

    def grip(x, w, col):
        """a hand or foot wrapped round the branch: the fingers over its top, the thumb under it"""
        y = by(x)
        p.path(strand_d([(x - 2, y - 14), (x + 8, y - 12), (x + 14, y - 2)], (w * .5, w * .4)), col, width=2.2)
        p.path(strand_d([(x - 4, y - 8), (x - 6, y + 4), (x + 2, y + 10)], (w * .35, w * .3)), col, width=2.2)

    def limb_(top, x, w, col):
        y = by(x) - 12
        p.path(strand_d([top, lerp(top, (x, y), .5), (x, y)], (w, w * .75)), col, width=2.6)
        grip(x, w, hand if col == fur else shade(hand, -.2))
    limb_((92, 150), 74, 22, far)
    limb_((160, 140), 186, 20, far)
    body = smooth([(70, 188), (60, 150), (76, 112), (116, 92), (156, 98), (176, 126), (168, 172), (130, 194), (90, 196)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(170, 150), (176, 196), (110, 200), (126, 170)]), shade(fur, .14), line=False)
        p.path(strand_d([(150, 104), (116, 106), (92, 122), (80, 152), (82, 196)], (6, 7, 6.5, 6, 5)), dk, line=False)
    limb_((104, 166), 112, 24, fur)
    limb_((150, 150), 158, 22, fur)
    # the head, face on
    cx, cy = 176, 96
    for sx in (-1, 1): round_ear(p, (cx + sx * 26, cy - 22), 7, shade(fur, -.08), inner=dk)
    hd = smooth([(cx - 32, cy + 2), (cx - 28, cy - 24), (cx, cy - 34), (cx + 28, cy - 24), (cx + 32, cy + 2),
                 (cx + 20, cy + 26), (cx, cy + 32), (cx - 20, cy + 26)])
    with clipped(p, hd, fur):
        p.path(hd, fur, line=False)
        p.path(strand_d([(cx, cy - 40), (cx, cy - 26)], (7, 6)), dk, line=False)
        for sx in (-1, 1):
            oval(p, cx + sx * 13, cy - 2, 14, 15, dk, rot=sx * -18, line=False)
        p.path(strand_d([(cx, cy - 30), (cx, cy - 4), (cx, cy + 16)], (4, 3.4, 5.5)), white, line=False)
        oval(p, cx, cy + 22, 12, 8, shade(fur, .3), line=False)
    p.path(hd, "none", line=outline(fur), width=3)
    for sx in (-1, 1): p.eye(cx + sx * 13, cy - 2, 8, iris="#b8741a", ring="#120e0c")
    dot(p, cx, cy + 15, 3.4, 2.4, "#2a1a14")
    p.stroke("M%s,%s q4,3 8,0" % (f(cx - 4), f(cy + 22)), "#3a2a20", 1.6)


@mam("tarsier", "Tarsier", note="shown clinging to an upright stem")
def tarsier(p):
    """the tarsier clinging upright to a thin stem, the head turned to us: a round head with two ENORMOUS round eyes,
    big thin naked ears; a small grey-buff body; the hind legs folded like a frog's -- a long thigh up to the knee by
    the stem, the shin back down, then the VERY long ankle and foot pressed flat along the stem; long thin fingers and
    toes ending in round disc pads gripping it; the long thin naked tail hanging straight down with a small tuft"""
    fur, skin, pad = "#b09a7c", "#cfae9c", "#e2c4b4"
    far = shade(fur, -.2)
    sx0 = 162
    # the tail hangs behind the stem
    p.path(strand_d([(118, 190), (126, 214), (132, 238)], (3.4, 2.4)), skin, width=2)
    p.leaf((131, 226), (134, 250), 6, fur, width=2)
    strand(p, [(sx0 + 2, 252), (sx0, 128), (sx0 + 4, 4)], (9, 8), BRANCH)

    def digits(base, ends, col, w=2.6):
        for e in ends:
            p.stroke("M%s,%sL%s,%s" % (f(base[0]), f(base[1]), f(e[0]), f(e[1])), outline(col), w + 2.4)
            p.stroke("M%s,%sL%s,%s" % (f(base[0]), f(base[1]), f(e[0]), f(e[1])), col, w)
            p.circle(e[0], e[1], 3.6, pad, line=outline(pad), width=1.4)
    # the far leg and arm (just the feet / hand showing past the stem)
    digits((sx0 - 4, 206), [(sx0 + 10, 198), (sx0 + 12, 208), (sx0 + 10, 218)], far)
    digits((sx0 - 4, 122), [(sx0 + 10, 114), (sx0 + 12, 124)], far)
    # body
    body = smooth([(104, 186), (98, 150), (106, 116), (128, 106), (146, 118), (148, 156), (136, 184), (118, 194)])
    p.path(body, fur)
    with clipped(p, body, fur):
        oval(p, 138, 150, 12, 30, shade(fur, .16), line=False)
    # the near hind leg: long foot pressed on the stem, the shin, the thigh
    foot = smooth([(132, 192), (146, 188), (sx0 - 4, 204), (sx0 - 3, 236), (sx0 - 10, 242), (146, 214)])
    p.path(foot, skin, width=2.4)
    digits((sx0 - 6, 236), [(sx0 + 8, 228), (sx0 + 10, 238), (sx0 + 6, 247)], skin, 2.4)
    p.path(strand_d([(150, 152), (140, 176), (136, 196)], (8, 6)), shade(fur, -.08), width=2.4)
    thigh = smooth([(100, 182), (108, 158), (134, 140), (154, 146), (150, 160), (128, 178), (114, 194)])
    p.path(thigh, fur, width=2.6)
    # the near arm: elbow down, the long hand on the stem
    p.path(strand_d([(136, 118), (140, 134), (sx0 - 8, 128)], (6, 4.6)), fur, width=2.4)
    digits((sx0 - 8, 128), [(sx0 + 6, 118), (sx0 + 8, 128), (sx0 + 6, 138)], skin, 2.2)
    # the head, turned to us
    cx, cy = 122, 80
    for s in (-1, 1):
        ear(p, (cx + s * 20, cy - 18), (cx + s * 36, cy - 52), 22, skin, inner=shade(skin, -.12))
    hd = smooth([(cx - 34, cy), (cx - 28, cy - 24), (cx, cy - 32), (cx + 28, cy - 24), (cx + 34, cy), (cx + 20, cy + 24),
                 (cx, cy + 30), (cx - 20, cy + 24)])
    p.path(hd, fur)
    for s in (-1, 1): p.eye(cx + s * 15, cy - 2, 14, iris="#9a6a18", ring="#2a2220")
    dot(p, cx, cy + 17, 2.6, 1.8, "#3a2a24")
    p.stroke("M%s,%s q5,3 10,0" % (f(cx - 5), f(cy + 23)), "#5a4434", 1.6)


@mam("sloth", "Brown-throated three-toed sloth", note="shown hanging upside down from a branch")
def sloth(p):
    """the three-toed sloth hanging under a branch: shaggy grey-brown fur tinged green, all four limbs hooked over the
    branch by long curved claws, the small round head turned toward us -- a pale face with the dark stripe through each
    eye and the gentle 'smile'"""
    fur, face, claw = "#8a7c68", "#e4d8c0", "#3a3028"
    strand(p, [(0, 54), (128, 46), (256, 56)], (14, 12), BRANCH)

    def hang(base, top, w, c):
        strand(p, [base, lerp(base, top, .5), top], (w, w * .7), c)
        for dx in (-4, 0, 4):
            horn(p, [(top[0] + dx, top[1] + 4), (top[0] + dx + 2, top[1] - 8), (top[0] + dx + 10, top[1] - 12),
                     (top[0] + dx + 14, top[1] - 4)], 4, claw)
    hang((80, 112), (66, 54), 18, shade(fur, -.18))
    hang((176, 110), (184, 52), 16, shade(fur, -.18))
    body = smooth([(56, 112), (80, 92), (140, 88), (186, 96), (200, 120), (180, 140), (120, 146), (70, 136)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(80, 96), (140, 92), (180, 100), (140, 106)]), mix(fur, "#7a8a5a", .5), line=False)
        for x in range(70, 196, 10): line(p, [(x, 122), (x - 4, 142)], shade(fur, -.16), 1.4)
    hang((100, 106), (94, 52), 20, fur)
    hang((160, 104), (156, 50), 18, fur)
    oval(p, 206, 124, 24, 22, fur)
    oval(p, 210, 126, 16, 14, face, line=False)
    for s in (-1, 1):
        p.path(strand_d([(210 + s * 6, 122), (210 + s * 16, 128)], (5, 3)), "#3a2a20", line=False)
        p.eye(210 + s * 7, 122, 2.2, iris="#120e0c", glint="#d8d0c8")
    oval(p, 210, 130, 3, 2.2, "#3a2a20", line=False)
    p.stroke("M203,134 Q210,139 217,134", "#5a4434", 1.8)


@mam("sugar-glider", "Sugar glider", note="shown gliding, from above, its membranes spread")
def sugar_glider(p):
    """a sugar glider seen from above as it glides: the furred gliding membrane spread square between the fore and hind
    limbs, soft grey with a dark stripe from the nose down the back, cream edges, big ears and big dark eyes, the long
    bushy black-tipped tail trailing"""
    fur, dk, cream = "#9a9a9e", "#2e2a2c", "#efe8dc"
    tail(p, [(128, 170), (126, 204), (132, 240)], 16, 12, fur)
    p.leaf((131, 226), (133, 250), 14, dk)
    mem = smooth([(76, 96), (96, 104), (128, 100), (160, 104), (180, 96, 0), (172, 130), (178, 168, 0), (152, 160), (128, 168),
                  (104, 160), (78, 168, 0), (84, 130)], t=.8)
    p.path(mem, fur)
    with clipped(p, mem, fur):
        p.path(mem, cream, line=False)
        p.path(smooth([(86, 104), (128, 108), (170, 104), (164, 130), (170, 160), (128, 156), (86, 160), (92, 130)]), fur, line=False)
    for (a, b) in (((96, 112), (76, 96)), ((160, 112), (180, 96)), ((104, 152), (78, 168)), ((152, 152), (178, 168))):
        strand(p, [a, b], (8, 6), fur)
        oval(p, *b, 4, 4, "#d8b8b0", width=2)
    p.path(smooth([(112, 106), (128, 98), (144, 106), (146, 150), (128, 166), (110, 150)]), fur)
    p.path(strand_d([(128, 74), (128, 120), (128, 160)], (5, 7, 4)), dk, line=False)
    for s in (-1, 1):
        ear(p, (128 + s * 10, 72), (128 + s * 22, 52), 12, fur, inner="#d8b8b0")
    oval(p, 128, 80, 16, 18, fur)
    p.path(strand_d([(128, 64), (128, 94)], (5, 3)), dk, line=False)
    oval(p, 128, 94, 7, 5, cream, line=False)
    for s in (-1, 1): p.eye(128 + s * 9, 80, 4.4, iris="#120e0c", ring=dk)
    dot(p, 128, 97, 2.4, 1.8, "#d89a96")
