"""mammals_c.py -- the 2D mammals, third batch (leopard .. rat), drawn on quadlib's anatomy. Side view facing right,
standing on GROUND, two or three tones, patterns clipped to the body (core.py THE LOOK; samples.red_fox the reference).
The far legs go under the body, the near legs over it (their tops take the body's coat; the underside layers are
marked with under()), then the head with its own colour patches clipped into it."""
import math
import random
from core import GROUND, asset, shade, mix, outline
from quadlib import rsmooth as smooth
from quadlib import (belly as under, HEADS, spiral_horn, locks, ragged, brow, leg, legs4, foot, Frame, head, ear,
                     round_ear, horn, tail, strand, strand_d, spots, rosettes, stripes, bands, clipped, restroke, dot,
                     oval, lerp, torso, neck_pts, primate_body, scales, CLAW, NOSE)
from mammals_a import _felid, line

G = GROUND
M = "animals/mammals/"
K = "creatures/mammals/"


def mam(id_, title, note=None, dx=0):
    """register animals/mammals/<id_> (its 3-D key creatures/mammals/<id_>); dx shifts the whole picture sideways"""
    def wrap(fn):
        def draw(p):
            if not dx: return fn(p)
            with p.group("translate(%d,0)" % dx): fn(p)
        asset(M + id_, title, three_d=K + id_, **({"note": note} if note else {}))(draw)
        return fn
    return wrap


def whiskers(p, F, col="#f4efe6", u=.92, v=.06, n=3, L=.3):
    for i in range(n):
        a, b = F(u, v + i * .05), F(u + L, v - .08 + i * .1)
        p.stroke("M%d,%d L%d,%d" % (*a, *b), col, 1.2)


def upright(p, fur, *, hip, top, w, head_fr, kind="mustelid", tail_pts=None, tail_w=(8, 4), arm_c=None, foot_c=None,
            hk=None):
    """a small mammal sitting up on its haunches (meerkat, prairie dog): the tail behind, the body upright from the
    hip (x, y) to the shoulders' top y, w wide, the thigh and big foot, the short arms held in front; returns (body d,
    head)"""
    hx, hy = hip
    foot_c = foot_c or shade(fur, -.15)
    if tail_pts: tail(p, tail_pts, *tail_w, fur, tip=True)
    body = smooth([(hx - w * .55, G - 4), (hx - w * .62, hy - (hy - top) * .4), (hx - w * .35, top + 8), (hx + w * .1, top),
                   (hx + w * .45, top + 12), (hx + w * .5, hy - (hy - top) * .35), (hx + w * .45, G - 8), (hx, G - 2)])
    p.path(body, fur)
    thigh = p.path(smooth([(hx - w * .5, G - 6), (hx - w * .45, G - 34), (hx - w * .05, G - 40), (hx + w * .2, G - 18),
                           (hx + w * .1, G - 4)]), fur)
    p.shape([(hx - w * .2, G - 7), (hx + w * .5, G - 8), (hx + w * .62, G, 0), (hx - w * .25, G, 0)], foot_c, t=.6)
    F = Frame(*head_fr)
    h = head(p, F, fur, kind, eye=False, **(hk or {}))
    return body, thigh, h, F


# ==== cats ===============================================================================================================
@mam("leopard", "Leopard")
def leopard(p):
    """a leopard: golden with black ROSETTES over the body, solid spots on the head and legs, long tail curling up at
    the tip; strong, low on its legs, a broad head with small round ears"""
    fur, ros = "#d9a95a", "#2a2018"
    mid = shade(fur, -.14)
    p.shadow(130, 190)

    def pat(b):
        """rosettes: rings of three or four thick black arcs round a centre darker than the coat"""
        rng = random.Random(3)
        d = ""
        with p.clip(b):
            for row, y in enumerate(range(114, 172, 19)):
                for x in range(50 + (11 if row % 2 else 0), 210, 22):
                    cx, cy, r = x + rng.uniform(-3, 3), y + rng.uniform(-3, 3), rng.uniform(6, 8)
                    dot(p, cx, cy, r * .8, r * .65, mid)
                    a0 = rng.uniform(0, 6.28)
                    for i in range(3):
                        import math
                        a1, a2 = a0 + i * 2.1, a0 + i * 2.1 + 1.4
                        d += "M%d,%d A%d,%d 0 0,1 %d,%d " % (cx + math.cos(a1) * r, cy + math.sin(a1) * r * .8, r, r * .8,
                                                             cx + math.cos(a2) * r, cy + math.sin(a2) * r * .8)
            p.stroke(d, ros, 2.6)       # all the rings as one path: stored once, however often it is drawn

    def lp(ld):
        for d in ld:
            spots(p, d, (60, 160, 200, 226), ros, r=2.2, gap=12, seed=5, squash=1)
            restroke(p, d, fur)
    tl = [(54, 136), (34, 158), (24, 192), (34, 214), (52, 212)]
    h = _felid(p, fur, tail_pts=tl, tail_w=(10, 8), legs=(176, 152, 80, 148, 188, 84),
               body_pts=[(52, 138), (90, 124), (140, 126), (176, 118), (200, 132), (196, 162), (150, 170), (100, 168), (60, 160)],
               fr=(184, 114, 46, 6), wf=22, wh=28, low=11, pattern=pat, leg_pat=lp,
               ears=lambda F: round_ear(p, F(.26, -.44), 6, fur, inner=ros))
    with clipped(p, strand_d(tl, (10, 8)), fur):
        spots(p, strand_d(tl, (10, 8)), (16, 130, 64, 220), ros, r=2.4, gap=10, seed=2, squash=1)
    F = h["F"]
    with clipped(p, h["d"], fur):
        spots(p, h["d"], (F(.0, 0)[0], F(0, -.5)[1], F(.6, 0)[0], F(0, .4)[1]), ros, r=1.5, gap=9, seed=8, squash=1)
    p.eye(*F(.6, -.14), 3, iris="#8a6a1a")


@mam("lion", "Lion", note="a male, with his mane")
def lion(p):
    """a male lion: plain tawny, the big dark-tipped mane round the head and over the shoulders and chest, a broad
    muzzle, the tail ending in a black tuft"""
    fur, mane, dk = "#c99a58", "#8a5426", "#5a3418"
    p.shadow(128, 206)
    tl = [(42, 126), (24, 152), (20, 186), (28, 204)]

    def manef(F):
        pts = [F(.5, -.66), F(.2, -.9), F(-.2, -.86), F(-.55, -.56), F(-.68, -.06), F(-.62, .5), F(-.36, .98),
               F(.02, 1.16), F(.36, 1.02), F(.56, .7), F(.62, .3)]
        for a, b in ((-.3, -.7), (-.55, -.4), (-.66, .0), (-.6, .44), (-.4, .84), (-.04, 1.1), (.3, 1.04)):
            p.leaf(F(a * .5 + .1, b * .5), F(a * 1.25, b * 1.22), 20, dk, round_=.3)
        p.shape(pts, mane, t=.9)
        round_ear(p, F(.24, -.5), 6, fur, inner=dk)
    h = _felid(p, fur, tail_pts=tl, tail_w=(10, 7), legs=(174, 146, 70, 140, 186, 74),
               body_pts=[(40, 128), (80, 112), (130, 114), (166, 106), (194, 120), (194, 156), (160, 168), (110, 166), (60, 162), (36, 144)],
               fr=(186, 104, 50, 10), wf=26, wh=32, low=12, hk=dict(m=.66, hs=.42, hm=.2, md=.18), ears=manef)
    p.leaf((26, 198), (32, 222), 13, "#3a2614")
    F = h["F"]
    p.eye(*F(.58, -.14), 3.2, iris="#8a5a1a")


@mam("lynx", "Eurasian lynx")
def lynx(p):
    """the Eurasian lynx: long legs with big paws, a SHORT black-tipped tail, grey-buff with dark spots, a ruff of
    long pale cheek hair, black-edged pointed ears ending in long black tufts"""
    fur, spot, pale, blk = "#bfa07a", "#6e5038", "#efe4d2", "#2a221c"
    p.shadow(128, 176)

    def pat(b): spots(p, b, (60, 120, 200, 168), spot, r=2.6, gap=13, seed=4, squash=.9)

    def ears(F):
        for (a, b, t), c in (((F(-.02, -.22), F(.3, -.32), F(.06, -.92)), shade(fur, -.2)), ((F(.18, -.3), F(.54, -.34), F(.3, -.98)), fur)):
            p.stroke("M%d,%d L%d,%d" % (*t, t[0] - 2, t[1] - 14), blk, 2.6)
            p.shape([a, (*t, 0), b], c, t=.5)
            p.shape([lerp(a, t, .5), (*t, 0), lerp(b, t, .5)], blk, line=False, t=.3)
    h = _felid(p, fur, tail_pts=[(60, 136), (48, 144), (44, 156)], tail_w=(11, 10), legs=(178, 146, 84, 142, 188, 88),
               body_pts=[(58, 138), (90, 124), (140, 126), (178, 120), (198, 134), (194, 160), (150, 166), (100, 164), (64, 156)],
               fr=(184, 112, 44, 6), wf=20, wh=26, low=12, pattern=pat, belly=pale, ears=ears)
    p.leaf((44, 152), (42, 162), 11, blk)
    F = h["F"]
    p.path(smooth([F(.3, .1), F(.52, .3), F(.6, .62), (*F(.48, .86), 0), F(.4, .66), (*F(.26, .78), 0), F(.16, .4)]), pale)
    for u in (.34, .46): line(p, [F(u, .3), F(u - .02, .6)], spot, 1.5)
    p.eye(*F(.6, -.14), 3.2, iris="#9a7a2a", ring=pale)


@mam("puma", "Puma")
def puma(p):
    """the puma (cougar): plain tawny-grey, long and lithe, a small round head with a white muzzle and dark marks
    beside it, the long heavy tail with a dark tip"""
    fur, pale, dk = "#b88c5c", "#ece0cc", "#3a2a20"
    p.shadow(128, 196)
    tl = [(50, 136), (30, 160), (22, 196), (34, 218)]
    h = _felid(p, fur, tail_pts=tl, tail_w=(12, 10), legs=(176, 148, 80, 144, 188, 84),
               body_pts=[(48, 138), (86, 122), (140, 124), (178, 118), (198, 132), (194, 160), (150, 168), (100, 166), (58, 158)],
               fr=(186, 114, 40, 4), wf=22, wh=28, low=11, belly=pale,
               ears=lambda F: round_ear(p, F(.24, -.4), 5, shade(fur, -.1), inner=dk))
    p.leaf((32, 210), (38, 226), 13, dk)
    F = h["F"]
    p.stroke(smooth([F(.72, -.02), F(.78, .12)], closed=False), dk, 2.2)
    p.eye(*F(.6, -.14), 3, iris="#a8802a", ring=pale)


# ==== dogs ==============================================================================================================
@mam("maned-wolf", "Maned wolf")
def maned_wolf(p):
    """South America's 'fox on stilts': red-orange, VERY long black legs, a black mane on the nape and shoulders, big
    upright ears, a white throat, a dark muzzle, a bushy tail with a white tip"""
    fur, blk, white = "#c8622a", "#1f1a18", "#f2ece2"
    p.shadow(130, 170)
    near = legs4(p, "paw", (176, 132), (86, 128), 184, 90, blk, wf=16, wh=22, lowf=7, lowh=7, spread=12)
    tail(p, [(64, 116), (50, 136), (44, 162)], 16, 15, fur)
    p.leaf((46, 156), (42, 176), 15, white)
    body = smooth([(64, 118), (100, 104), (150, 104), (178, 98), (200, 112), (196, 140), (160, 146), (110, 144), (72, 138)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(130, 96), (176, 88), (210, 100), (196, 112), (170, 106), (140, 106)]), blk, line=False)
    near()
    fr = Frame(186, 90, 56, 10)
    ear(p, fr(.08, -.24), fr(-.02, -.98), 18, shade(fur, -.15), inner="#3a2418")
    h = head(p, fr, fur, "canid", eye=False, nose=False)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.55, -.4), (1.2, -.4), (1.2, .6), (.55, .6)]), blk, line=False)
        p.path(fr.d([(.1, .2), (.5, .16), (.6, .6), (.1, .6)]), white, line=False)
    ear(p, fr(.2, -.26), fr(.2, -1.0), 20, fur, inner="#f0dcc8")
    p.eye(*fr(.42, -.12), 2.8, iris="#6a4a1a")


@mam("mutt", "Mutt", note="a mixed-breed dog")
def mutt(p):
    """a medium mixed-breed dog: brown with a white chest, blaze and socks, one ear flopping, the tail up and wagging"""
    fur, white = "#a8723c", "#f4efe6"
    p.shadow(128, 168)
    near = legs4(p, "paw", (172, 160), (84, 156), 180, 88, fur, wf=20, wh=26, spread=12)
    tail(p, [(66, 146), (52, 124), (50, 100), (58, 86)], 10, 6, fur)
    body = smooth([(64, 148), (96, 132), (150, 134), (180, 126), (200, 142), (194, 172), (150, 180), (100, 178), (70, 168)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(170, 140), (204, 136), (210, 190), (176, 190), (172, 160)]), white, line=False)
    ld = near()
    for d in ld:
        with clipped(p, d, fur): p.path(smooth([(60, 214), (210, 214), (210, 240), (60, 240)]), white, line=False)
    fr = Frame(184, 118, 54, 10)
    h = head(p, fr, fur, "canid", eye=False, m=.5, hs=.38, md=.14, jd=.34)
    with clipped(p, h["d"], fur):
        p.path(strand_d([fr(.3, -.44), fr(.6, -.2), fr(1.1, -.06)], (6, 12)), white, line=False)
        p.path(fr.d([(.62, .12), (1.1, .08), (1.1, .6), (.62, .6)]), white, line=False)
    p.eye(*fr(.42, -.12), 3, iris="#4a2a12")
    ear(p, fr(.16, -.28), fr(-.04, .3), 16, shade(fur, -.25), round_=.6)


# ==== weasels, raccoon, small hunters ===================================================================================
def _long(p, fur, *, legc=None, y=196, x0=60, x1=196, h=30, fr, kind="mustelid", tail_pts=None, tail_w=(12, 8),
          tip=False, hk=None, wf=14, wh=18, pat=None, low=None, arch=0):
    """a long low body on short legs (weasels, quolls, rats): returns (body, head, F)"""
    legc = legc or fur
    near = legs4(p, "short", (x1 - 18, y), (x0 + 22, y - 2), x1 - 10, x0 + 26, legc, wf=wf, wh=wh, spread=10, lowf=low, lowh=low)
    if tail_pts: tail(p, tail_pts, *tail_w, fur, tip=tip)
    top = y - h
    body = smooth([(x0, y - 4), (x0 + 14, top + 6 - arch * .5), ((x0 + x1) / 2, top - arch), (x1 - 12, top + 4), (x1 + 6, y - h * .45),
                   (x1 - 6, y + 6), ((x0 + x1) / 2, y + 10), (x0 + 14, y + 8)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        if pat: pat(body)
    near()
    F = Frame(*fr)
    hd = head(p, F, fur, kind, eye=False, **(hk or {}))
    return body, hd, F


@mam("mink", "American mink")
def mink(p):
    """the mink: long and low, glossy dark chocolate all over, a white chin spot, small round ears, a fairly bushy tail"""
    fur = "#3c2a22"
    p.shadow(128, 190)
    body, h, F = _long(p, fur, y=200, x0=62, x1=190, h=34, fr=(184, 172, 38, 10), tail_pts=[(64, 190), (42, 198), (22, 204)],
                       tail_w=(14, 10), wf=14, wh=18)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.62, .04), (.9, .0), (1.2, .04), (1.2, .6), (.6, .6)]), "#f4efe6", line=False)   # white lip and chin
    round_ear(p, F(.18, -.36), 5, fur, inner=shade(fur, .2))
    p.eye(*F(.52, -.12), 2.4, iris="#0e0a08", glint="#c8c0b8")


@mam("otter", "Eurasian otter")
def otter(p):
    """the otter: a long streamlined brown body, short legs with webbed feet, the thick tapering tail, a broad flat
    head with small ears and whiskers, a pale throat"""
    fur, pale = "#6e4c32", "#cdb494"
    p.shadow(126, 214)
    near = legs4(p, "short", (170, 204), (78, 202), 180, 82, fur, wf=16, wh=22, spread=10)
    tail(p, [(64, 192), (40, 204), (16, 214)], 22, 3, fur, tip=True)
    body = smooth([(60, 200), (74, 168), (130, 158), (176, 160), (204, 172), (198, 200), (150, 212), (90, 212)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(170, 190), (196, 172), (214, 176), (214, 210), (170, 210)]), pale, line=False)
    near()
    F = Frame(194, 164, 42, 6)
    h = head(p, F, fur, "mustelid", eye=False, m=.6, hs=.34, hm=.18, md=.18, jd=.36)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.3, .12), (1.1, .12), (1.1, .6), (.3, .6)]), pale, line=False)
    round_ear(p, F(.14, -.3), 4, fur)
    p.eye(*F(.5, -.12), 2.4, iris="#0e0a08", glint="#c8c0b8")
    whiskers(p, F, "#e8dcc8")


@mam("polecat", "European polecat")
def polecat(p):
    """the polecat: dark brown-black legs and tail, the body paler buff under dark guard hairs, the bandit face -- white
    patches before the ears and on the muzzle round a dark mask over the eyes; white-rimmed ears"""
    fur, buff, white, dk = "#4a382c", "#b89a68", "#f2ece0", "#2a1e18"
    p.shadow(128, 190)
    near = legs4(p, "short", (172, 200), (84, 198), 180, 88, dk, wf=14, wh=18, spread=10)
    tail(p, [(64, 188), (42, 196), (24, 204)], 13, 8, dk)
    body = smooth([(62, 196), (76, 170), (130, 164), (174, 168), (196, 182), (188, 202), (130, 208), (80, 206)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(70, 196), (100, 176), (160, 176), (186, 190), (150, 206), (90, 206)]), buff, line=False)
    near()
    F = Frame(184, 174, 38, 10)
    h = head(p, F, dk, "mustelid", eye=False)
    with clipped(p, h["d"], dk):
        p.path(F.d([(.04, -.5), (.34, -.5), (.4, .0), (.1, .1)]), white, line=False)
        p.path(F.d([(.7, .0), (1.1, -.04), (1.1, .6), (.6, .6)]), white, line=False)
        p.path(strand_d([F(.56, -.6), F(.64, -.3), F(.68, -.04)], (5, 4)), white, line=False)
    round_ear(p, F(.16, -.36), 5, white, inner=dk)
    p.eye(*F(.52, -.12), 2.4, iris="#0e0a08", glint="#c8c0b8")


@mam("raccoon", "Raccoon")
def raccoon(p):
    """the raccoon: grizzled grey, the back humped with the rump high, the black bandit mask with white above and
    below, pale-rimmed ears, a bushy tail ringed black, dark hand-like paws"""
    fur, blk, white = "#8c8780", "#24201e", "#f0ece6"
    p.shadow(128, 186)
    near = legs4(p, "plant", (170, 168), (76, 164), 180, 82, shade(fur, -.3), wf=18, wh=24, spread=10, foot_="hand",
                 fcol="#3a3432")
    tl = [(50, 150), (30, 170), (22, 200)]
    td = tail(p, tl, 20, 15, fur)
    with clipped(p, td, fur):
        for y in (158, 172, 186, 200): p.path(strand_d([(10, y), (60, y - 6)], (7, 7)), blk, line=False)
    body = smooth([(48, 160), (62, 124), (110, 112), (160, 124), (190, 146), (186, 176), (140, 186), (80, 184)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(70, 128), (120, 112), (160, 124), (120, 132)]), shade(fur, -.18), line=False)
    near()
    F = Frame(176, 142, 46, 10)
    ear(p, F(.16, -.3), F(.08, -.72), 15, white, inner=blk)
    h = head(p, F, fur, "canid", eye=False, nose=False, m=.5, hs=.4, md=.12)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.3, -.5), (1.1, -.3), (1.1, .6), (.3, .6)]), white, line=False)
        p.path(strand_d([F(.2, -.08), F(.5, -.16), F(.8, -.06)], (14, 9)), blk, line=False)
        p.path(F.d([(.86, -.2), (1.1, -.2), (1.1, .04), (.86, .02)]), shade(fur, -.2), line=False)
    oval(p, *F(.97, -.08), 3, 2.4, NOSE, line=False)
    p.eye(*F(.5, -.12), 2.6, iris="#0e0a08", glint="#d8d0c8")


@mam("quoll", "Spotted-tailed quoll")
def quoll(p):
    """Australia's cat-sized marsupial hunter: rich brown with bold WHITE spots on the body AND tail, a pointed pink
    nose, rounded ears"""
    fur, white = "#7e4e2e", "#f4efe6"
    p.shadow(128, 186)

    def pat(b): spots(p, b, (60, 160, 200, 206), white, r=3.2, gap=12, seed=6, squash=.9)
    tl = [(64, 188), (40, 196), (20, 212)]
    body, h, F = _long(p, fur, y=202, x0=62, x1=190, h=42, fr=(184, 170, 44, 10), tail_pts=tl, tail_w=(12, 6), tip=True,
                       wf=16, wh=22, pat=pat, kind="canid", hk=dict(nose=False, m=.5))
    with clipped(p, strand_d(tl, (12, 6)), fur):
        spots(p, strand_d(tl, (12, 6)), (14, 182, 64, 218), white, r=2.2, gap=8, seed=3, squash=1)
    oval(p, *F(.98, -.06), 3, 2.4, "#d08a84", line=False)
    round_ear(p, F(.18, -.34), 6, fur, inner="#d8a094")
    p.eye(*F(.46, -.12), 2.6)


@mam("numbat", "Numbat")
def numbat(p):
    """the banded anteater: red-brown in front, darker behind with bold WHITE bands across the rear back, a dark stripe
    through the eye edged white, a pointed snout, a long bushy grizzled tail carried up"""
    fur, dk, white = "#b0644a", "#4a2e24", "#f2ece2"
    p.shadow(128, 176)
    tail(p, [(64, 186), (46, 168), (36, 140), (40, 112)], 16, 20, shade(fur, -.2))
    near = legs4(p, "short", (170, 204), (82, 202), 178, 86, shade(fur, -.15), wf=14, wh=20, spread=10)
    body = smooth([(60, 196), (72, 170), (120, 162), (168, 166), (194, 180), (186, 204), (130, 210), (80, 210)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(40, 150), (110, 150), (130, 220), (40, 220)]), dk, line=False)
        for x in (70, 84, 98, 112): p.path(strand_d([(x, 160), (x - 4, 196)], (6, 3)), white, line=False)
    near()
    F = Frame(186, 176, 40, 14)
    h = head(p, F, fur, "canid", eye=False, m=.56, hs=.32, md=.08, jd=.26)
    with clipped(p, h["d"], fur):
        p.path(strand_d([F(.1, -.14), F(.5, -.12), F(.86, -.02)], (6, 3)), white, line=False)
        p.path(strand_d([F(.1, -.08), F(.5, -.04), F(.86, .04)], (5, 2)), dk, line=False)
    ear(p, F(.16, -.26), F(.12, -.62), 10, fur, inner=dk)
    p.eye(*F(.48, -.06), 2.2)


@mam("opossum", "Virginia opossum")
def opossum(p):
    """the Virginia opossum: grizzled grey-white, black legs, a long WHITE pointed face with a pink nose, black
    rounded naked ears, a long naked pink tail dark at its base"""
    fur, white, blk, pink = "#b8b2aa", "#f0ece4", "#262220", "#e8b0a8"
    p.shadow(128, 186)
    near = legs4(p, "plant", (168, 186), (82, 182), 178, 86, blk, wf=16, wh=22, spread=10, foot_="hand", fcol="#e0c8c0")
    tail(p, [(60, 176), (40, 190), (24, 212), (30, 226)], 10, 3, pink)
    p.path(strand_d([(62, 176), (50, 182)], (11, 10)), blk)
    body = smooth([(56, 178), (72, 142), (120, 132), (164, 140), (190, 160), (184, 190), (130, 198), (76, 196)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(70, 140), (120, 126), (170, 140), (120, 146)]), shade(fur, -.2), line=False)
    near()
    F = Frame(176, 156, 54, 14)
    round_ear(p, F(.16, -.36), 7, blk)
    h = head(p, F, white, "canid", eye=False, nose=False, m=.6, hs=.36, md=.06, jd=.28)
    oval(p, *F(.98, -.04), 3, 2.6, pink, line=False)
    p.eye(*F(.42, -.12), 2.6)
    whiskers(p, F, "#5a5452", u=.9, v=.02)


# ==== rodents, rabbit, mole =============================================================================================
@mam("marmot", "Alpine marmot")
def marmot(p):
    """the marmot: a chunky grizzled brown ground squirrel on short strong legs, a darker head with a pale muzzle,
    small round ears, a short bushy dark-tipped tail"""
    fur, pale, dk = "#8e6c48", "#d8c4a4", "#4a3626"
    p.shadow(126, 190)
    tail(p, [(52, 186), (36, 192), (24, 200)], 16, 14, fur)
    p.leaf((28, 198), (14, 204), 14, dk)
    near = legs4(p, "short", (166, 204), (74, 202), 176, 78, shade(fur, -.15), wf=20, wh=28, spread=10, claws=True)
    body = smooth([(48, 196), (56, 158), (100, 140), (150, 142), (184, 160), (190, 196), (140, 212), (80, 212)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(70, 150), (120, 138), (170, 150), (120, 156)]), shade(fur, .18), line=False)
    near()
    F = Frame(176, 158, 46, 12)
    h = head(p, F, shade(fur, -.2), "rodent", eye=False, m=.56, hs=.46, hm=.28, md=.22)
    with clipped(p, h["d"], shade(fur, -.2)):
        p.path(F.d([(.66, -.14), (1.1, -.14), (1.1, .6), (.6, .6)]), pale, line=False)
    round_ear(p, F(.2, -.4), 5, shade(fur, -.2), inner=dk)
    p.eye(*F(.46, -.16), 2.8)


@mam("muskrat", "Muskrat")
def muskrat(p):
    """the muskrat: a round glossy brown body, small hidden ears, a blunt face, a long dark scaly tail flattened
    side-to-side, held trailing"""
    fur, tl = "#6c4a30", "#3a2e28"
    p.shadow(130, 190)
    td = strand(p, [(64, 196), (40, 208), (18, 220), (8, 222)], (9, 4), tl, tip=True)
    with clipped(p, td, tl):
        for x in range(14, 62, 6): line(p, [(x, 196), (x - 2, 230)], shade(tl, .2), 1)
    near = legs4(p, "short", (164, 208), (80, 206), 172, 84, shade(fur, -.2), wf=14, wh=20, spread=10)
    body = smooth([(58, 198), (70, 162), (120, 150), (164, 156), (190, 178), (184, 206), (130, 216), (76, 214)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(90, 222), (130, 206), (194, 196), (194, 226), (90, 226)]), shade(fur, .25), line=False)
    near()
    F = Frame(180, 170, 40, 14)
    h = head(p, F, fur, "rodent", eye=False, m=.52, hs=.44, hm=.3, md=.24)
    round_ear(p, F(.2, -.36), 4, fur)
    p.eye(*F(.46, -.16), 2.4)
    whiskers(p, F, "#d8ccb8")


@mam("naked-mole-rat", "Naked mole-rat")
def naked_mole_rat(p):
    """the naked mole-rat: hairless wrinkled pink-grey skin, a sausage body on stubby legs, tiny eyes, no outer ears,
    the long buck teeth sticking out in front of the lips, a thin tail"""
    skin = "#e2a99a"
    p.shadow(128, 190)
    tail(p, [(52, 206), (36, 212), (24, 214)], 5, 2, skin)
    near = legs4(p, "short", (176, 214), (74, 212), 184, 78, skin, wf=12, wh=16, spread=8)
    body = smooth([(50, 208), (60, 180), (120, 172), (176, 176), (200, 190), (196, 214), (130, 222), (70, 220)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        for x in range(68, 190, 12): line(p, [(x, 176), (x - 4, 194), (x + 2, 216)], shade(skin, -.18), 1.6)
    near()
    F = Frame(192, 186, 36, 10)
    h = head(p, F, skin, "rodent", eye=False, nose=False, mouth=False, m=.56, hs=.5, hm=.34, md=.3)
    for dx in (0, 3): p.path(smooth([(*F(.9, .2), 0), (*F(1.12, .18), 0), (*F(1.12, .3), 0), (*F(.9, .32), 0)]), "#f0dca0", width=1.6)
    line(p, [F(.3, -.08), F(.5, -.06)], shade(skin, -.3), 1.6)
    dot(p, *F(.5, -.16), 1.2, 1.2, "#2a1a14")
    dot(p, *F(.95, -.08), 1.4, 1.2, "#8a5048")


@mam("pika", "Pika")
def pika(p):
    """the pika: a little round grey-brown ball with no visible tail, big rounded pale-rimmed ears, short legs"""
    fur = "#9a8870"
    p.shadow(130, 150)
    near = legs4(p, "short", (156, 214), (98, 212), 162, 100, shade(fur, -.15), wf=12, wh=16, spread=8)
    body = smooth([(70, 206), (82, 168), (120, 150), (160, 156), (182, 180), (176, 212), (120, 222)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(90, 226), (130, 210), (190, 204), (190, 230), (90, 230)]), shade(fur, .3), line=False)
    near()
    F = Frame(160, 170, 42, 16)
    round_ear(p, F(.18, -.44), 11, "#e8dccb", inner=fur)
    head(p, F, fur, "rodent", eye=False, m=.62, hs=.5, hm=.3, md=.26)
    p.eye(*F(.5, -.16), 3.2)
    whiskers(p, F, "#3a3028", u=.9, v=.08)


@mam("porcupine", "Crested porcupine", dx=6)
def porcupine(p):
    """the crested porcupine: a dark stocky body bristling with long black-and-white banded quills swept back, the
    crest of long spines raised along the back, a blunt dark face with small eyes"""
    fur, white, blk = "#3a302a", "#f0ebe2", "#1e1a18"
    p.shadow(124, 196)
    near = legs4(p, "short", (170, 208), (80, 206), 178, 84, fur, wf=16, wh=22, spread=10, claws=True)
    body = smooth([(54, 204), (66, 168), (120, 150), (170, 160), (196, 186), (186, 212), (120, 220), (70, 216)])
    rng = random.Random(5)
    p.path(body, fur)
    for i in range(17):                             # long banded quills fanning BACK and up from the shoulders
        t = i / 16
        b0 = (176 - t * 100, 172 - 18 * math.sin(t * 3.1) + rng.uniform(-3, 3))
        ang = math.radians(150 + t * 40 + rng.uniform(-6, 6) - 30 * (1 - t))
        L = 70 + 30 * math.sin(t * 3.1) + rng.uniform(-8, 8)
        tip = (b0[0] + math.cos(ang) * L, b0[1] - math.sin(ang) * L)
        p.leaf(b0, tip, 6, blk if i % 2 else shade(blk, .12), round_=.15, line=False)
        p.stroke("M%d,%d L%d,%d M%d,%d L%d,%d" % (*lerp(b0, tip, .3), *lerp(b0, tip, .48), *lerp(b0, tip, .64), *lerp(b0, tip, .78)),
                 white, 2.8)
    near()
    F = Frame(182, 178, 40, 16)
    for k in range(7):                              # the crest of long thin bristles on the head and nape
        b0 = F(.3 - k * .12, -.36 + k * .02)
        p.stroke("M%d,%d l%d,%d" % (*b0, -10 - k * 2, -20 + k), "#d8d0c4" if k % 2 else "#5a504a", 1.6)
    head(p, F, fur, "rodent", eye=False, m=.56, hs=.46, hm=.3, md=.26)
    round_ear(p, F(.2, -.34), 4, fur)
    p.eye(*F(.46, -.16), 2.4, iris="#0e0a08", glint="#a8a098")


@mam("rabbit", "Rabbit")
def rabbit(p):
    """a wild rabbit crouched: grey-brown, the rounded back, long upright ears with dark tips, the big hind foot flat on
    the ground, the fluffy white scut"""
    fur, white = "#9a8068", "#f4efe6"
    p.shadow(128, 160)
    leg(p, "short", (152, 196), 158, shade(fur, -.2), w=12)
    body = smooth([(64, 210), (70, 170), (110, 148), (150, 154), (172, 178), (166, 214), (110, 222)])
    p.path(body, fur)
    oval(p, 70, 184, 11, 10, white)                                                           # the scut, tucked on the rump
    p.path(smooth([(72, 224), (72, 190), (96, 176), (120, 188), (128, 214), (120, 226)]), fur)
    p.shape([(76, 224), (130, 222), (140, 232, 0), (72, 232, 0)], shade(fur, -.1), t=.6)
    leg(p, "short", (160, 200), 166, fur, w=13)
    F = Frame(156, 158, 46, 22)
    ear(p, F(.1, -.3), F(-.3, -1.5), 15, shade(fur, -.2))
    h = head(p, F, fur, "rodent", eye=False, m=.6, hs=.48, hm=.3, md=.26)
    ear(p, F(.2, -.34), F(-.1, -1.6), 16, fur, inner="#e8c4b8")
    p.path(strand_d([F(-.18, -1.4), F(-.12, -1.58)], (7, 0)), "#3a2e24", line=False)
    p.eye(*F(.48, -.18), 3.6, iris="#2a1a10")
    whiskers(p, F, "#efe6d8")


@mam("rat", "Brown rat")
def rat(p):
    """the brown rat: grey-brown, a long pointed snout with a pink nose and whiskers, thin pink round ears, a LONG
    naked scaly pink tail, pink feet"""
    fur, pink = "#7c7064", "#e2aaa0"
    p.shadow(126, 170)
    tail(p, [(70, 202), (44, 212), (24, 220), (10, 224)], 7, 2, pink)
    near = legs4(p, "short", (170, 212), (90, 210), 178, 94, fur, wf=12, wh=18, spread=8, foot_="pad", fcol=pink)
    body = smooth([(66, 206), (78, 176), (124, 164), (166, 172), (190, 190), (184, 212), (130, 220), (84, 218)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(100, 226), (140, 210), (200, 200), (200, 230), (100, 230)]), shade(fur, .3), line=False)
    near()
    F = Frame(180, 180, 44, 14)
    round_ear(p, F(.18, -.4), 7, pink, inner=shade(pink, -.12))
    head(p, F, fur, "rodent", eye=False, nose=False, m=.5, hs=.4, hm=.18, md=.14, jd=.3)
    oval(p, *F(.98, -.04), 2.8, 2.4, pink, line=False)
    p.eye(*F(.46, -.14), 2.8)
    whiskers(p, F, "#4a4038", u=.88, v=.02)


@mam("mole", "European mole")
def mole(p):
    """the mole: a velvety black cylinder with no neck, the huge pink spade-shaped forefeet turned outward with claws,
    a long naked pink snout, eyes hidden in the fur, a short stubby tail"""
    fur, pink = "#2a2628", "#e4a99a"
    p.shadow(128, 186)
    tail(p, [(52, 200), (40, 194)], 5, 4, fur)
    leg(p, "short", (78, 212), 84, fur, w=14, front=False, foot_="pad", fcol=pink)
    body = smooth([(50, 204), (60, 178), (110, 166), (168, 170), (196, 188), (192, 214), (130, 224), (70, 222)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(80, 176), (130, 168), (180, 178), (130, 182)]), shade(fur, .25), line=False)
    p.path(strand_d([(196, 196), (214, 198), (224, 200)], (14, 6)), pink)
    p.path(smooth([(158, 204), (178, 198), (194, 210), (196, 228, 0), (160, 230, 0)]), pink)
    for x in (172, 180, 188, 196): p.leaf((x, 226), (x + 6, 232), 4, "#3a3028", round_=.3)


@mam("prairie-dog", "Prairie dog")
def prairie_dog(p):
    """the black-tailed prairie dog sitting up on guard: plump tan, small ears, the forepaws held at the chest, a short
    tail with a black tip"""
    fur, pale, blk = "#c4a072", "#ecdcc0", "#2a221c"
    p.shadow(122, 96)
    tail(p, [(98, 222), (82, 226), (70, 222)], 8, 6, fur)
    p.leaf((74, 222), (62, 216), 9, blk)
    body, thigh, h, F = upright(p, fur, hip=(118, 200), top=118, w=60, head_fr=(112, 112, 42, 12), kind="rodent",
                                hk=dict(m=.6, hs=.5, hm=.3, md=.26))
    with clipped(p, body, fur):
        with under(p): p.path(smooth([(128, 130), (160, 140), (160, 230), (130, 230)]), pale, line=False)
    restroke(p, thigh, fur)
    for y in (0, 6): leg(p, "short", (140, 146 + y), 150 + y, fur, w=9, gy=176 + y, foot_="pad")
    round_ear(p, F(.16, -.4), 4, fur, inner=shade(fur, -.3))
    p.eye(*F(.46, -.16), 3)


@mam("meerkat", "Meerkat")
def meerkat(p):
    """the meerkat on sentry: standing tall on its hind legs, slim and sandy-grey with faint dark bands on the back,
    the thin tail propped on the ground, the dark eye patches, small dark crescent ears, a pointed snout"""
    fur, dk = "#c4a684", "#3a2c20"
    p.shadow(118, 96)
    tail(p, [(98, 216), (74, 226), (52, 230)], 8, 3, fur, tip=True)
    p.leaf((60, 230), (46, 230), 5, dk)
    body = smooth([(98, 230), (94, 190), (98, 140), (110, 112), (130, 112), (140, 140), (138, 196), (134, 230)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        for y in range(150, 214, 9): p.path(strand_d([(90, y), (104, y + 4)], (4, 2)), shade(fur, -.3), line=False)
    p.shape([(108, 228), (140, 228), (146, 232, 0), (104, 232, 0)], shade(fur, -.2), t=.6)
    for x in (0, 5):
        p.path(strand_d([(130 + x, 140), (138 + x, 154), (136 + x, 166)], (8, 5)), fur)
    F = Frame(108, 104, 38, 16)
    h = head(p, F, fur, "mustelid", eye=False, nose=False, m=.6, hs=.44, md=.08, jd=.32)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.82, -.2), (1.1, -.2), (1.1, .2), (.86, .14)]), dk, line=False)
    oval(p, *F(.48, -.12), 5, 4, dk, line=False)
    p.eye(*F(.5, -.12), 2.2, iris="#0e0a08", glint="#c8c0b8")
    oval(p, *F(.12, -.14), 4, 6, dk, line=False)


@mam("quokka", "Quokka")
def quokka(p):
    """the quokka: a small round brown-grey wallaby crouched on its long hind feet, short forelimbs, small round ears,
    a dark nose and the famous 'smile', a short tapering tail"""
    fur, dk = "#8c7a62", "#2e2620"
    p.shadow(126, 140)
    tail(p, [(70, 214), (56, 222), (46, 226)], 9, 3, fur, tip=True)
    body = smooth([(68, 216), (70, 170), (100, 138), (140, 136), (160, 160), (162, 200), (140, 226), (90, 228)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(140, 150), (170, 160), (170, 230), (130, 230)]), shade(fur, .25), line=False)
        spots(p, body, (70, 140, 160, 220), shade(fur, -.14), r=1.4, gap=11, seed=2, squash=1)
    p.path(smooth([(76, 224), (78, 190), (106, 180), (124, 206), (124, 224, 0)]), fur)
    p.shape([(80, 224), (150, 224), (158, 232, 0), (78, 232, 0)], shade(fur, -.15), t=.6)
    leg(p, "short", (154, 176), 166, fur, w=9, gy=212, foot_="pad")
    F = Frame(146, 132, 42, 14)
    round_ear(p, F(.14, -.5), 7, fur, inner=shade(fur, -.3))
    h = head(p, F, fur, "rodent", eye=False, nose=False, mouth=False, m=.62, hs=.54, hm=.34, md=.3, jd=.44)
    oval(p, *F(.97, -.08), 3.4, 2.8, dk, line=False)
    line(p, [F(.95, .1), F(.88, .22), F(.78, .22), F(.72, .14)], dk, 1.8)                    # the upturned 'smile' 
    p.eye(*F(.5, -.14), 3)


# ==== primates ==========================================================================================================
@mam("macaque", "Japanese macaque")
def macaque(p):
    """the snow monkey: thick shaggy grey-brown fur, the bare RED face and red rump, a short muzzle, deep-set eyes
    under the brow, a short stubby tail; on all fours, the rump about as high as the shoulders"""
    fur, red = "#a29684", "#d2645a"
    p.shadow(128, 170)
    tail(p, [(62, 140), (52, 138), (46, 144)], 9, 7, fur)
    body, near = primate_body(p, fur, shoulder=(156, 162), hip=(86, 154), aw=20, lw=26, hand="hand", plan="monkey",
                              arch=8, hcol=shade(fur, -.3))
    oval(p, 62, 154, 6, 8, red, line=False)
    near()
    F = Frame(164, 134, 48, 8)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.34, hs=.56)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.5, -.34), (.8, -.36), (1.1, -.2), (1.1, .44), (.56, .44), (.46, .0)]), red, line=False)
    brow(p, F, red, u=(.52, .78), v=-.3)
    p.eye(*F(.66, -.18), 2.6, iris="#5a3418")
    dot(p, *F(.96, .02), 1.4, 1.2, "#7a2a24")
    line(p, [F(.98, .22), F(.84, .26)], "#7a2a24", 1.6)


@mam("mandrill", "Mandrill")
def mandrill(p):
    """the male mandrill: olive-brown with a yellowish beard, the long muzzle coloured -- a RED stripe down the ridge
    of the nose to the red nostrils, ridged electric-BLUE cheeks on either side, the yellow-orange beard below; a
    blue-violet and red rump, a stubby tail"""
    fur, red, blue, beard = "#5e5e3e", "#d42a20", "#4a7ccc", "#e0a63a"
    p.shadow(128, 186)
    tail(p, [(58, 136), (50, 132), (44, 138)], 9, 7, fur)
    body, near = primate_body(p, fur, shoulder=(158, 156), hip=(82, 148), aw=22, lw=28, hand="hand", plan="monkey",
                              arch=6, hcol="#2e2c24")
    oval(p, 60, 150, 9, 12, "#7c62c0")
    oval(p, 58, 150, 4, 7, "#d24a6a", line=False)
    near()
    F = Frame(166, 120, 66, 14)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=1.0)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.34, -.2), (.6, -.3), (1.1, -.26), (1.1, .3), (.4, .34)]), blue, line=False)
        for v in (.06, .14, .22): line(p, [F(.46, v), F(.86, v - .02)], shade(blue, -.3), 1.4)
        p.path(strand_d([F(.42, -.1), F(.7, -.08), F(1.02, -.04)], (6, 11)), red, line=False)
        p.path(F.d([(.2, .28), (.9, .26), (.9, .7), (.2, .7)]), beard, line=False)
    p.path(F.d([(.24, .3), (.56, .32), (.62, .46), (.44, .6), (.28, .52)]), beard, line=False)
    oval(p, *F(.98, -.16), 3.6, 3, red, width=1.6)
    brow(p, F, fur, u=(.24, .42), v=-.3)
    p.eye(*F(.36, -.2), 2.6, iris="#d09a2a")


@mam("orangutan", "Bornean orangutan", note="a flanged adult male")
def orangutan(p):
    """the flanged male orangutan: long shaggy RED-ORANGE hair hanging from the arms and body, very long arms on the
    fists, short bent legs, no tail; the bare dark grey face framed by the broad curved cheek flanges standing out from
    brow to chin, small eyes, a throat sac below the chin"""
    fur, face, lk = "#b6562a", "#5c4c44", "#c4642e"
    p.shadow(126, 196)
    body, near = primate_body(p, fur, shoulder=(160, 112), hip=(78, 164), aw=22, lw=20, hand="knuckle", plan="ape",
                              hcol="#4a3c34")
    locks(p, [(x, 160 - (x - 80) * .3) for x in range(84, 150, 10)], 32, lk, w=16, lean=-6, seed=2, line=False)
    leg_d, arm_d = near()
    locks(p, [(160, 132), (163, 146), (166, 160), (169, 174)], 26, lk, w=13, lean=-12, seed=3, line=False)
    F = Frame(176, 106, 42, 14)
    p.path(smooth([F(.4, .34), F(.86, .36), F(.92, .86), F(.6, 1.0), F(.34, .74)]), shade(face, .12))   # the throat sac
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.4, hs=.56)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.48, -.4), (.8, -.38), (1.1, -.2), (1.1, .5), (.5, .5), (.44, .0)]), face, line=False)
    # the cheek flanges: a broad curved plate standing out round the face from brow to chin
    p.path(F.d([(.56, -.56), (.3, -.5), (.14, -.04), (.3, .62), (.6, .78), (.5, .5), (.38, .02), (.48, -.38)], t=.8),
           shade(face, .22), width=2.6)
    p.eye(*F(.66, -.18), 2.2, iris="#3a2010")
    line(p, [F(.98, .24), F(.8, .28)], shade(face, -.4), 1.6)
    dot(p, *F(.96, .04), 1.4, 1.2, "#2a1e1a")


@mam("proboscis-monkey", "Proboscis monkey", note="a male")
def proboscis_monkey(p):
    """the male proboscis monkey: the long pendulous NOSE hanging over the mouth, a pot belly, red-brown back and
    cap, a creamy collar, pale grey arms, legs and the long tail"""
    fur, grey, cream, skin = "#c27848", "#d6d0c4", "#ecdcc0", "#e2a080"
    p.shadow(128, 200)
    tail(p, [(62, 144), (40, 156), (24, 186), (22, 218)], 9, 6, grey)
    body, near = primate_body(p, grey, shoulder=(156, 156), hip=(84, 150), aw=18, lw=24, hand="hand", plan="monkey",
                              hcol="#8a7a6c", chest_drop=24)
    with clipped(p, body, grey):
        p.path(smooth([(40, 110), (170, 100), (196, 126), (156, 146), (110, 150), (60, 152)]), fur, line=False)
        p.path(smooth([(136, 110), (190, 112), (196, 176), (150, 176), (140, 140)]), cream, line=False)
    p.path(smooth([(96, 166), (124, 160), (152, 166), (156, 184), (132, 196), (104, 190)]), mix(grey, cream, .5))  # the paunch
    near()
    F = Frame(166, 128, 44, 8)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.3, hs=.5)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.46, -.3), (.8, -.32), (1.1, -.2), (1.1, .5), (.46, .5)]), skin, line=False)
        p.path(F.d([(.2, .2), (.7, .26), (.7, .7), (.2, .7)]), cream, line=False)
    p.path(smooth([F(.8, -.16), F(1.04, -.06), F(1.16, .2), F(1.1, .46), F(.94, .44), F(.86, .12)]), skin)
    p.eye(*F(.64, -.18), 2.4, iris="#3a2010")


# ==== hoofed ============================================================================================================
@mam("llama", "Llama")
def llama(p):
    """the llama: woolly, a long straight upright neck, long banana-shaped ears curving in, a short upturned tail, slim
    legs on two-toed padded feet; white with a brown head and neck patches"""
    wool, brn = "#eee4d2", "#8a5a36"
    p.shadow(122, 150)
    near = legs4(p, "hoof", (152, 156), (76, 152), 158, 82, wool, far=shade(wool, -.2), wf=22, wh=28, lowf=8, lowh=9,
                 foot_="pad", fcol=shade(wool, -.35))
    tail(p, [(52, 130), (44, 122), (40, 114)], 9, 7, wool)
    body = smooth([(52, 128), (80, 116), (130, 118), (160, 112), (172, 80), (180, 46), (198, 40), (198, 64), (190, 108),
                   (178, 150), (150, 166), (100, 166), (60, 160), (46, 146)])
    with clipped(p, body, wool):
        p.path(body, wool, line=False)
        p.path(smooth([(160, 120), (172, 70), (182, 40), (210, 40), (200, 100), (186, 130)]), brn, line=False)
        p.path(smooth([(60, 116), (100, 116), (110, 150), (70, 156)]), brn, line=False)
    hem = ragged([(176, 150), (130, 162), (70, 158)], 164, 64, 172, 14, seed=4, depth=4)
    p.shape(hem, wool, t=.7)
    near()
    F = Frame(182, 42, 36, 30)
    for c, (b, t) in ((shade(brn, -.25), (F(.06, -.3), F(-.06, -.86))), (brn, (F(.16, -.32), F(.22, -.9)))):
        ear(p, b, t, 9, c, bend=.12)
    h = head(p, F, brn, "camelid", eye=False)
    p.eye(*F(.34, -.14), 2.8)


@mam("macrauchenia", "Macrauchenia", note="extinct (South America, to the end of the Ice Age): a litoptern")
def macrauchenia(p):
    """a camel-shaped South American litoptern: long slender legs on three-toed feet, a long neck, a small head with
    the nostrils high and a SHORT TRUNK drooping from the snout"""
    fur = "#8e7256"
    p.shadow(122, 170)
    near = legs4(p, "hoof", (150, 144), (70, 140), 158, 76, fur, wf=24, wh=30, lowf=9, lowh=10, foot_="pillar")
    tail(p, [(46, 120), (40, 134), (40, 148)], 6, 4, fur)
    body = smooth([(46, 120), (80, 104), (130, 104), (160, 98), (180, 70), (196, 40), (214, 38), (210, 64), (194, 110),
                   (180, 140), (150, 156), (100, 156), (60, 150), (42, 134)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(60, 170), (120, 148), (190, 140), (200, 170), (60, 170)]), shade(fur, .18), line=False)
        p.path(smooth([(60, 104), (130, 96), (170, 90), (130, 110)]), shade(fur, -.15), line=False)
    near()
    F = Frame(194, 36, 44, 24)
    round_ear(p, F(.12, -.3), 6, fur)
    h = head(p, F, fur, "camelid", eye=False, nose=False, mouth=False, hm=.2, md=.2)
    n = F(.94, -.02)
    strand(p, [n, (n[0] + 2, n[1] + 11), (n[0] + 3, n[1] + 22)], (12, 9), fur)                  # the short soft trunk
    dot(p, n[0] + 3, n[1] + 21, 2, 1.4, shade(fur, -.45))
    p.eye(*F(.32, -.14), 2.6)


@mam("moose", "Moose")
def moose(p):
    """the bull moose: very dark brown, pale grey-brown legs, the high humped shoulders over a lower rump, a long
    heavy overhanging muzzle, the hanging bell under the throat, the broad PALMATE antlers with points on their rim"""
    fur, legc, ant = "#3c2c22", "#aa9a88", "#cdb98e"
    p.shadow(122, 186)
    near = legs4(p, "hoof", (158, 136), (66, 132), 164, 74, legc, far=shade(legc, -.25), wf=26, wh=32, lowf=8, lowh=9)
    tail(p, [(44, 110), (40, 120)], 7, 5, fur)
    fr = Frame(186, 100, 60, 34)
    nape, throat = neck_pts(fr, dict(HEADS["equid"], hs=.36))
    body = torso((44, 108), (140, 84), (184, 138), 148, nape=nape, throat=throat, back=[(96, 100)], hump=8, crest=4)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
    ld = near()
    for d in ld:
        with clipped(p, d, legc): p.path(smooth([(40, 120), (220, 120), (220, 156), (40, 156)]), fur, line=False)
    t = fr(.42, .4)
    p.leaf((t[0] + 2, t[1] - 4), (t[0] - 4, t[1] + 30), 13, fur, round_=.55)               # the bell: a hairy flap

    def palm(dx, dy, c):
        """one antler: a short beam out of the skull, then a broad flat shovel reaching back and up, its upper rim
        fringed with short points"""
        cx, cy, rx, ry, tl = 158 + dx, 60 + dy, 44, 17, math.radians(14)

        def E(th, s, corner=False):                 # a point on the palm's tilted ellipse (back end higher), s x its radius
            x, y = math.cos(th) * rx * s, -math.sin(th) * ry * s
            q = (cx + x * math.cos(tl) - y * math.sin(tl), cy + x * math.sin(tl) + y * math.cos(tl))
            return (*q, 0) if corner else q
        strand(p, [(196 + dx, 84 + dy), (192 + dx, 76 + dy), E(math.radians(-20), 1)], (10, 9), c)     # the short beam
        rim = []
        for i in range(9):                          # the short points fringing the upper / outer rim, back to front
            th = math.radians(176 - i * 19)
            rim += [E(th, 1.26, True), E(th - math.radians(9.5), 1.02, True)]
        low = [E(math.radians(a), 1) for a in (-20, -60, -100, -140, -170)]
        p.path(smooth(rim[:-1] + low, t=.7), c)
    palm(-16, -4, shade(ant, -.3))
    ear(p, fr(.1, -.2), fr(-.26, -.42), 13, fur, inner=shade(fur, .2))
    h = head(p, fr, fur, "equid", eye=False, nose=False, m=.4, hs=.36, hm=.22, md=.24, jd=.38)
    p.path(fr.d([(.84, -.26), (1.04, -.2), (1.06, .1), (.9, .1)]), shade(fur, -.2), line=False)
    p.eye(*fr(.3, -.14), 2.8)
    palm(0, 10, ant)


@mam("muskox", "Muskox")
def muskox(p):
    """the muskox: a dark brown hump of LONG shaggy hair hanging like a skirt nearly to the ground, a pale saddle,
    short pale legs; the horns meet in a broad boss on the forehead, sweep DOWN beside the face and hook up and out"""
    fur, saddle, legc, hc = "#3a2c22", "#8a7660", "#d8ccb4", "#d8ccb6"
    p.shadow(126, 196)
    near = legs4(p, "hoof", (160, 176), (74, 172), 166, 80, legc, far=shade(legc, -.25), wf=20, wh=24, lowf=9, lowh=10)
    near(body=False)          # the skirt of hair hangs OVER all four legs
    body = smooth([(30, 196), (34, 140), (70, 104), (130, 92), (164, 100), (192, 132), (194, 172), (200, 204, 0),
                   (176, 200), (156, 208), (130, 200), (104, 208), (80, 200), (56, 208), (30, 202, 0)], t=.9)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(80, 104), (130, 90), (160, 100), (130, 114), (90, 116)]), saddle, line=False)
        for x in range(44, 196, 10): line(p, [(x, 140), (x - 3, 206)], shade(fur, .14), 1.4)
    restroke(p, body, fur)
    F = Frame(176, 148, 46, 46)
    h = head(p, F, fur, "bovid", eye=False, m=.42, hs=.32, hm=.3, md=.24, jd=.34)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.8, -.3), (1.1, -.3), (1.1, .4), (.8, .4)]), shade(fur, .18), line=False)
    p.path(smooth([(162, 138), (176, 124), (200, 128), (204, 144), (180, 144)]), hc, line=shade(hc, -.5))
    horn(p, [(190, 140), (180, 160), (180, 182), (194, 188), (204, 172)], 16, hc)
    p.eye(*F(.42, -.14), 2.6)


@mam("okapi", "Okapi")
def okapi(p):
    """the okapi, the forest giraffe: a velvety dark chocolate body sloping down to the rump, the hindquarters and
    upper legs striped WHITE like a zebra, white lower legs with dark bands at the fetlocks, a long pale face with a
    dark muzzle, big ears, small skin-covered ossicones"""
    fur, white, face = "#4a2a22", "#f2ece2", "#dccab2"
    p.shadow(124, 178)
    near = legs4(p, "hoof", (158, 140), (74, 146), 164, 80, white, far=shade(white, -.25), wf=22, wh=28, lowf=8, lowh=9)
    tail(p, [(50, 124), (44, 144), (44, 160)], 6, 4, fur, tuft=shade(fur, -.3), tuft_len=10)
    fr = Frame(196, 74, 56, 40)
    nape, throat = neck_pts(fr, HEADS["cervid"])
    body = torso((50, 122), (146, 102), (188, 138), 156, nape=nape, throat=throat, back=[(96, 114)], tuck=2, crest=3)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(20, 110), (70, 114), (86, 180), (20, 180)]), white, line=False)
        for y in range(120, 176, 11): p.path(strand_d([(10, y), (60, y + 2), (92, y + 8)], (6, 2)), fur, line=False)
    ld = near()
    for d, x0 in zip(ld, (150, 60)):
        with clipped(p, d, white):
            p.path(smooth([(40, 120), (210, 120), (210, 150), (40, 150)]), fur, line=False)
            for y in range(158, 200, 10): p.path(strand_d([(x0 - 20, y), (x0 + 40, y + 3)], (5, 2)), fur, line=False)
            p.path(smooth([(40, 214), (210, 214), (210, 222), (40, 222)]), fur, line=False)
    ear(p, fr(.12, -.2), fr(-.18, -.7), 18, fur, inner=face)
    h = head(p, fr, face, "cervid", eye=False, nose=False, m=.42, hs=.3)
    with clipped(p, h["d"], face):
        p.path(fr.d([(-.2, -.5), (.4, -.5), (.3, -.2), (-.2, -.1)]), fur, line=False)
        p.path(fr.d([(.86, -.4), (1.2, -.4), (1.2, .5), (.82, .5)]), fur, line=False)
    horn(p, [fr(.2, -.3), fr(.18, -.5)], 6, fur)
    p.eye(*fr(.36, -.14), 3)


@mam("oryx", "Gemsbok", note="the South African oryx")
def oryx(p):
    """the gemsbok: grey-fawn with bold black marks -- a black stripe along the lower flank, black bands round the
    upper legs, a black tail; a white face with a black stripe down through each eye and a black nose band; long
    straight ringed horns sweeping back in a narrow V"""
    fur, blk, white = "#c4b6a2", "#231e1c", "#f4efe6"
    p.shadow(124, 172)
    near = legs4(p, "hoof", (162, 150), (72, 146), 168, 80, white, far=shade(white, -.2), wf=22, wh=30, lowf=8, lowh=9)
    tail(p, [(50, 128), (44, 148), (44, 170)], 6, 6, blk)
    fr = Frame(192, 96, 50, 34)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((50, 126), (148, 112), (190, 148), 162, nape=nape, throat=throat, back=[(100, 118)], tuck=3, crest=2)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(40, 160), (120, 152), (200, 150), (200, 190), (40, 190)]), white, line=False)
        p.path(strand_d([(54, 150), (120, 148), (178, 140)], (9, 7)), blk, line=False)
        p.path(smooth([(166, 100), (200, 94), (204, 130), (186, 140), (172, 120)]), blk, line=False)
    ld = near()
    for d in ld:
        with clipped(p, d, white):
            p.path(smooth([(40, 120), (210, 120), (210, 176), (40, 176)]), fur, line=False)
            p.path(smooth([(40, 172), (210, 172), (210, 186), (40, 186)]), blk, line=False)
    horn(p, [fr(.16, -.3), fr(-.5, -.8), fr(-1.3, -1.12)], 7, shade(blk, .1), rings=7, ring_col="#5a524a")
    ear(p, fr(.12, -.18), fr(-.2, -.5), 12, fur, inner=white)
    h = head(p, fr, white, "bovid", eye=False, nose=False, m=.42)
    with clipped(p, h["d"], white):
        p.path(strand_d([fr(.2, -.4), fr(.36, -.1), fr(.5, .34)], (9, 9)), blk, line=False)
        p.path(strand_d([fr(.72, -.4), fr(.74, .4)], (8, 8)), blk, line=False)
        p.path(fr.d([(-.2, -.5), (.18, -.5), (.2, .6), (-.2, .6)]), fur, line=False)
    horn(p, [fr(.26, -.32), fr(-.4, -.86), fr(-1.22, -1.2)], 8, blk, rings=7, ring_col="#5a524a")
    p.eye(*fr(.36, -.14), 2.6, iris="#120e0c", glint="#d8d0c8")


@mam("ox", "Ox", note="a working ox", dx=-10)
def ox(p):
    """a big working ox: heavy, deep-chested, red-brown with a darker head and neck, a pale muzzle, a hanging dewlap,
    the long pale horns curving out, forward and up with dark tips"""
    fur, dk, hc = "#94522c", "#5e3018", "#e8dcc0"
    p.shadow(124, 206)
    near = legs4(p, "hoof", (166, 152), (60, 148), 172, 70, fur, wf=34, wh=42, lowf=12, lowh=12)
    tail(p, [(28, 108), (22, 144), (22, 186)], 6, 4, fur, tuft=dk, tuft_len=16)
    fr = Frame(192, 112, 60, 40)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((30, 104), (150, 92), (198, 160), 178, nape=nape, throat=throat, back=[(86, 98)], sag=4, hump=2)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(150, 90), (200, 96), (214, 160), (176, 160)]), dk, line=False)
    near()
    horn(p, [(208, 94), (198, 86), (200, 70), (212, 62), (220, 62)], 9, shade(hc, -.25))      # the far horn
    b = fr(.1, -.16)
    ear(p, b, (b[0] - 24, b[1] + 4), 13, dk, inner="#c09078")
    h = head(p, fr, dk, "bovid", nose=False, eye=False)
    with clipped(p, h["d"], dk):
        p.path(fr.d([(.84, -.5), (1.2, -.5), (1.2, .6), (.82, .6)]), "#d8c0a8", line=False)
    p.eye(*fr(.34, -.16), 3)
    horn(p, [(202, 98), (182, 90), (180, 74), (192, 62), (204, 60)], 11, hc)                     # out, forward and up
    p.path(strand_d([(198, 61), (204, 60)], (5, 0)), "#3a2e24", line=False)


@mam("pig", "Pig")
def pig(p):
    """a domestic pig: pink and nearly bare, a deep barrel on short legs, the flat round snout disc, ears flopping
    forward over the eyes, a curly tail"""
    skin = "#eeb4a8"
    p.shadow(122, 180)
    near = legs4(p, "hoof", (166, 184), (66, 180), 172, 72, skin, wf=22, wh=28, lowf=9, lowh=10, foot_="cloven",
                 fcol=shade(skin, -.3))
    strand(p, [(40, 146), (28, 140), (26, 128), (36, 124), (40, 134)], (4, 3), skin)
    body = smooth([(38, 170), (44, 136), (100, 120), (160, 124), (194, 148), (196, 182), (160, 198), (90, 200), (44, 192)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p): p.path(smooth([(60, 210), (120, 194), (200, 190), (200, 214), (60, 214)]), shade(skin, -.1), line=False)
    near()
    F = Frame(184, 144, 48, 16)
    h = head(p, F, skin, "pig", eye=False, nose=False)
    p.path(F.d([(.92, -.24), (1.04, -.22), (1.04, .14), (.92, .14)]), shade(skin, -.1))
    for v in (-.1, .02): dot(p, *F(1.0, v), 1.3, 1.6, "#a06a62")
    p.eye(*F(.44, -.16), 2.4)
    ear(p, F(.14, -.34), F(.56, -.2), 18, shade(skin, -.06), bend=-.2)


@mam("pony", "Shetland pony")
def pony(p):
    """the Shetland pony: small and stocky with short legs, dark bay, a thick shaggy BLACK mane falling over the neck,
    a long forelock over the eyes and a long full tail nearly to the ground"""
    fur, blk = "#6a3c22", "#1f1a18"
    p.shadow(124, 176)
    near = legs4(p, "hoof", (164, 168), (72, 166), 170, 78, fur, wf=24, wh=30, lowf=10, lowh=11, foot_="hoof", fcol=blk)
    tail(p, [(48, 140), (34, 166), (30, 200), (36, 222)], 16, 12, blk)
    fr = Frame(196, 116, 50, 46)
    nape, throat = neck_pts(fr, HEADS["equid"])
    body = torso((48, 138), (150, 128), (188, 170), 182, nape=nape, throat=throat, back=[(100, 132)], sag=2, crest=6)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
    ld = near()
    for d in ld:
        with clipped(p, d, fur): p.path(smooth([(40, 200), (220, 200), (220, 240), (40, 240)]), blk, line=False)
    strand(p, [(150, 128), (172, 112), (194, 100)], (12, 10), blk)
    for i, (a, b) in enumerate([((152, 126), (148, 152)), ((162, 120), (160, 150)), ((172, 114), (172, 146)), ((182, 108), (184, 140)),
                                ((192, 102), (194, 132))]):
        p.leaf(a, b, 13, blk if i % 2 else shade(blk, .15), round_=.4, line=False)
    ear(p, fr(.12, -.24), fr(.0, -.6), 10, fur)
    head(p, fr, fur, "equid", eye=False)
    p.eye(*fr(.3, -.14), 2.8)
    p.leaf(fr(.06, -.3), fr(.42, -.08), 12, blk, round_=.4)


@mam("pronghorn", "Pronghorn")
def pronghorn(p):
    """the pronghorn: tan above and WHITE below, a big white rump patch, two white bands across the throat, a black
    cheek patch and muzzle, black horns with a forward prong, slender long legs"""
    fur, white, blk = "#c88c4c", "#f4efe6", "#231e1c"
    p.shadow(124, 166)
    near = legs4(p, "hoof", (160, 148), (72, 144), 166, 80, fur, wf=20, wh=28, lowf=7, lowh=8, hock=.42)
    fr = Frame(192, 92, 46, 36)
    nape, throat = neck_pts(fr, HEADS["bovid"])
    body = torso((50, 124), (148, 112), (186, 146), 160, nape=nape, throat=throat, back=[(100, 116)], tuck=4, crest=2)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(40, 150), (120, 140), (200, 146), (200, 190), (40, 190)]), white, line=False)
        oval(p, 50, 132, 14, 18, white, line=False)
        for y in (0, 14): p.path(strand_d([(170, 118 + y), (196, 122 + y)], (6, 6)), white, line=False)
    near()
    ear(p, fr(.1, -.2), fr(-.16, -.6), 11, fur, inner=white)
    h = head(p, fr, fur, "bovid", eye=False, nose=False, m=.42)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.72, -.5), (1.2, -.5), (1.2, .6), (.72, .6)]), blk, line=False)
        p.path(fr.d([(.3, .1), (.6, .14), (.7, .6), (.3, .6)]), white, line=False)
    horn(p, [fr(.22, -.3), fr(.2, -.8), fr(.08, -1.06)], 7, blk)
    horn(p, [fr(.22, -.62), fr(.36, -.7)], 5, blk)
    p.eye(*fr(.34, -.14), 2.8, iris="#120e0c", glint="#d8d0c8")


@mam("quagga", "Quagga", note="extinct (South Africa, 1883): a plains zebra half-striped")
def quagga(p):
    """the quagga: stripes on the head, neck and shoulders only, fading out along the body to a plain warm brown
    rear; whitish legs and belly; an upright striped mane, the tail with a dark tuft"""
    fur, cream, dk, legc = "#8a6440", "#eadcc2", "#3a2618", "#ece4d6"
    p.shadow(124, 176)
    near = legs4(p, "hoof", (164, 156), (70, 152), 170, 76, legc, far=shade(legc, -.2), wf=24, wh=30, lowf=10, lowh=11,
                 foot_="hoof", fcol=dk)
    tail(p, [(46, 128), (36, 152), (34, 180)], 7, 5, fur, tuft=dk, tuft_len=16)
    fr = Frame(196, 96, 52, 48)
    nape, throat = neck_pts(fr, HEADS["equid"])
    body = torso((46, 126), (150, 116), (190, 158), 170, nape=nape, throat=throat, back=[(98, 122)], sag=2, crest=8)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(60, 172), (130, 160), (200, 160), (200, 190), (60, 190)]), legc, line=False)
        for i, x in enumerate(range(208, 112, -9)):
            w = 7 - i * .55
            p.path(strand_d([(x + 4, 80), (x - 2, 120), (x - 6, 168 - i * 4)], (w, w * .5)), cream, line=False)
    near()
    p.path(strand_d([(154, 116), (176, 98), (196, 86)], (9, 7)), fur)
    with clipped(p, strand_d([(154, 116), (176, 98), (196, 86)], (9, 7)), fur):
        for x in range(152, 200, 7): line(p, [(x, 80), (x, 124)], cream, 3)
    ear(p, fr(.12, -.24), fr(-.02, -.62), 11, fur, inner=cream)
    h = head(p, fr, fur, "equid", eye=False)
    with clipped(p, h["d"], fur):
        for u in (.1, .22, .34, .46, .58): p.path(strand_d([fr(u, -.4), fr(u + .04, .4)], (4, 4)), cream, line=False)
        p.path(fr.d([(.82, -.5), (1.2, -.5), (1.2, .6), (.8, .6)]), dk, line=False)
    p.eye(*fr(.3, -.14), 2.8)


@mam("ram", "Ram", note="a domestic sheep ram")
def ram(p):
    """a horned ram: a deep fleece of curly cream wool with a lumpy outline, a pale bare face, thin dark legs below the
    wool, and the massive ringed horns curling back and round in a full spiral beside the face"""
    wool, face, legc, hc = "#ece2cc", "#e6dccc", "#5a4a40", "#cfc0a0"
    p.shadow(124, 176)
    near = legs4(p, "hoof", (164, 180), (72, 178), 168, 76, legc, wf=14, wh=18, lowf=7, lowh=8)
    pts = []
    for i in range(22):
        import math
        a = math.pi * 2 * i / 22
        r = 1 + (.06 if i % 2 else 0)
        pts.append((118 + math.cos(a) * 80 * r, 150 + math.sin(a) * 42 * r))
    body = smooth(pts)
    with clipped(p, body, wool):
        p.path(body, wool, line=False)
        rng = random.Random(3)
        for i in range(16):
            x, y = rng.uniform(46, 190), rng.uniform(116, 186)
            p.stroke("M%d,%d a5,5 0 1,1 8,0" % (x, y), shade(wool, -.18), 1.6)
    near()
    F = Frame(180, 124, 44, 30)
    h = head(p, F, face, "bovid", eye=False, nose=False, m=.44, hs=.32, md=.16)
    p.path(F.d([(-.1, -.4), (.3, -.5), (.4, -.2), (.1, .1), (-.14, .0)]), wool)
    import math
    c = F(.12, .04)
    sp = [(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for a, r in
          [(-1.2 - i * .5, 22 - i * 1.5) for i in range(11)]]
    horn(p, sp, 16, hc, rings=9, ring_col=shade(hc, -.25))
    oval(p, *F(.96, -.06), 2.4, 2, "#8a6a60", line=False)
    p.eye(*F(.4, -.12), 2.6, iris="#a08a20")


@mam("pygmy-hippo", "Pygmy hippopotamus")
def pygmy_hippo(p):
    """the pygmy hippo: a small glossy slate-black barrel on short legs, the back sloping forward, a rounded head with
    the eyes at the SIDE (not on top), a broad muzzle, small ears, pinkish-grey cheeks and belly"""
    skin, pinkish = "#4e4a48", "#8e7a76"
    p.shadow(124, 196)
    near = legs4(p, "pillar", (162, 192), (70, 190), 166, 72, skin, wf=28, wh=32, spread=10, far=shade(skin, -.25))
    tail(p, [(40, 162), (32, 172)], 5, 3, skin)
    body = smooth([(38, 180), (46, 140), (100, 124), (150, 130), (184, 150), (188, 186), (150, 206), (80, 206), (42, 196)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p): p.path(smooth([(60, 214), (120, 196), (200, 190), (200, 214), (60, 214)]), pinkish, line=False)
        p.path(smooth([(70, 132), (120, 124), (160, 134), (120, 140)]), shade(skin, .2), line=False)
    near()
    F = Frame(172, 150, 56, 18)
    h = head(p, F, skin, "pig", eye=False, nose=False, mouth=False, m=.46, hs=.44, hm=.34, md=.3, jd=.42)
    with clipped(p, h["d"], skin):
        p.path(F.d([(.5, .1), (1.2, .0), (1.2, .7), (.5, .7)]), pinkish, line=False)
    round_ear(p, F(.14, -.36), 5, skin)
    p.eye(*F(.38, -.12), 2.6)
    dot(p, *F(.96, -.12), 1.6, 1.3, "#1e1a18")
    line(p, [F(.98, .26), F(.7, .3)], shade(skin, -.4), 1.6)


# ==== elephants and the giant extinct beasts ===========================================================================
def _trunked(p, skin, *, body_pts, legs, dome, trunk, trunk_w=(18, 8), ear_c, ear_r, eye, tail_pts, hair=None,
             hair_len=0, tusks=(), far_tusk=None, ivory="#efe4c8"):
    """an elephant-kin: pillar legs, the body, the head dome, a trunk, an ear, tusks (each a horn() curve); hair: the
    colour of a shaggy coat (its locks hang from the belly line)"""
    fx, fy, hx, hy, ffx, hfx, wf, wh = legs
    near = legs4(p, "pillar", (fx, fy), (hx, hy), ffx, hfx, skin, wf=wf, wh=wh)
    tail(p, tail_pts, 5, 3, skin, tuft=shade(skin, -.35), tuft_len=10)
    body = smooth(body_pts)
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p):
            y = max(q[1] for q in body_pts)
            p.path(smooth([(40, y + 10), (120, y - 14), (200, y - 18), (200, y + 20), (40, y + 20)]), shade(skin, -.12), line=False)
    if hair:
        y = max(q[1] for q in body_pts)
        locks(p, [(x, y - 14) for x in range(int(body_pts[0][0]) + 10, int(ffx) + 20, 10)], hair_len, hair, w=12, lean=-3, seed=4,
              line=False)
    near()
    if far_tusk: horn(p, far_tusk, 10, shade(ivory, -.25))
    strand(p, trunk, trunk_w, skin)
    p.path(smooth(dome), skin)
    for t in tusks: horn(p, t, 12, ivory)
    if ear_r: oval(p, *ear_c, ear_r * .8, ear_r, shade(skin, -.1), rot=-10, width=2)
    p.eye(*eye, 2.8)
    return body


@mam("mammoth", "Woolly mammoth", note="extinct (Ice Age Eurasia and North America)", dx=-6)
def mammoth(p):
    """the woolly mammoth: a shaggy brown coat hanging in long locks, the high domed head and a shoulder hump over a
    back sloping down to a low rump, small furry ears, the long tusks curving out, up and in"""
    fur = "#6e4a30"
    p.shadow(122, 208)
    _trunked(p, fur, body_pts=[(34, 140), (50, 106), (100, 84), (146, 70), (174, 80), (192, 110), (190, 150), (160, 168),
                                (100, 170), (46, 166)],
             legs=(160, 150, 70, 150, 164, 74, 30, 34), dome=[(160, 76), (176, 46), (200, 40), (214, 64), (216, 104), (210, 128),
                                                            (194, 132), (176, 120), (164, 100)],
             trunk=[(210, 116), (218, 150), (212, 186), (222, 210)], ear_c=(180, 96), ear_r=10, eye=(200, 90),
             tail_pts=[(36, 130), (30, 146), (30, 160)], hair=shade(fur, -.15), hair_len=24,
             tusks=[[(202, 126), (212, 150), (228, 162), (244, 156), (250, 140)]])
    for x in range(150, 206, 8): line(p, [(x, 70), (x - 4, 90)], shade(fur, -.2), 1.4)


@mam("mastodon", "American mastodon", note="extinct (Ice Age North America)")
def mastodon(p):
    """the American mastodon: longer and lower than a mammoth, a flatter head and a level back, short reddish-brown
    hair, the long tusks nearly straight with a gentle upward curve"""
    fur = "#7c5034"
    p.shadow(122, 210)
    _trunked(p, fur, body_pts=[(28, 130), (44, 100), (100, 86), (156, 84), (184, 96), (194, 130), (186, 162), (150, 172),
                                (90, 172), (36, 164)],
             legs=(160, 152, 66, 150, 166, 70, 30, 34), dome=[(164, 92), (186, 72), (206, 74), (218, 96), (216, 124), (198, 132),
                                                            (180, 124), (168, 110)],
             trunk=[(212, 120), (220, 150), (216, 184), (220, 208)], trunk_w=(16, 7), ear_c=(184, 104), ear_r=12, eye=(200, 96),
             tail_pts=[(30, 122), (24, 140), (24, 156)],
             far_tusk=[(196, 132), (220, 140), (238, 136)],
             tusks=[[(204, 130), (228, 140), (246, 132)]])


@mam("platybelodon", "Platybelodon", note="extinct (Miocene): the 'shovel-tusker'", dx=-8)
def platybelodon(p):
    """the shovel-tusked gomphothere: grey-brown, a long LOWER jaw ending in a broad flat scoop of two flat tusks, the
    short broad trunk lying over it, short upper tusks pointing down"""
    skin = "#857766"
    p.shadow(120, 210)
    _trunked(p, skin, body_pts=[(28, 132), (44, 102), (100, 88), (150, 86), (180, 98), (190, 130), (182, 162), (150, 172),
                                 (90, 172), (36, 164)],
             legs=(156, 152, 64, 150, 160, 68, 30, 34), dome=[(160, 96), (180, 76), (200, 78), (212, 100), (210, 122), (194, 128),
                                                             (176, 122), (164, 110)],
             trunk=[(206, 112), (224, 124), (240, 136)], trunk_w=(18, 14), ear_c=(180, 106), ear_r=12, eye=(198, 98),
             tail_pts=[(30, 124), (24, 142), (24, 158)], tusks=[[(204, 124), (208, 138)]])
    p.path(smooth([(188, 130), (232, 140, 0), (234, 156, 0), (190, 152)]), skin)                    # the long flat lower jaw
    p.path(smooth([(228, 138, 0), (248, 140, 0), (248, 158, 0), (228, 158, 0)]), "#efe4c8")         # its broad ivory blade
    p.path(smooth([(196, 104), (218, 118), (242, 128, 0), (244, 140, 0), (216, 134), (200, 128)]), skin)  # the flat trunk
    p.eye(198, 98, 2.8)


@mam("paraceratherium", "Paraceratherium", note="extinct (Oligocene Asia): the giant hornless rhino")
def paraceratherium(p):
    """the largest land mammal: a hornless rhino on very long pillar legs with a LONG neck and a small long head with a
    hooked upper lip; grey and wrinkled"""
    skin = "#8a8278"
    p.shadow(120, 190)
    near = legs4(p, "pillar", (150, 116), (70, 114), 156, 76, skin, wf=26, wh=32)
    tail(p, [(40, 96), (34, 112), (34, 126)], 5, 3, skin, tuft=shade(skin, -.3), tuft_len=8)
    body = smooth([(40, 104), (62, 72), (120, 64), (160, 68), (190, 60), (214, 36), (230, 34), (226, 54), (200, 96),
                   (176, 126), (140, 134), (90, 134), (50, 126)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p): p.path(smooth([(40, 146), (120, 126), (190, 116), (200, 150), (40, 150)]), shade(skin, -.12), line=False)
        for x in range(176, 214, 8): line(p, [(x, 56 + (x - 176) * -.4), (x - 10, 90)], shade(skin, -.18), 1.4)
    near()
    F = Frame(214, 30, 38, 30)
    round_ear(p, F(.1, -.3), 5, skin)
    head(p, F, skin, "equid", eye=False, nose=False, m=.4, hs=.36, md=.2)
    p.path(F.d([(.86, -.1), (1.08, .02), (1.02, .24), (.9, .16)]), skin)
    p.eye(*F(.34, -.12), 2.4)


@mam("megatherium", "Megatherium", note="extinct (Ice Age South America): the giant ground sloth, rearing to feed")
def megatherium(p):
    """the giant ground sloth reared up on its massive hind legs and thick tail to browse: shaggy brown, a huge
    pear-shaped body, both arms raised UP to a branch, each hand's two long curved sickle claws hooked over it, a
    small long tube-like head with a prehensile upper lip"""
    fur, claw = "#7a6248", "#3a3028"
    p.shadow(118, 150)
    strand(p, [(92, 30), (170, 22), (240, 32)], (10, 7), "#6a4a2e")
    for x, a in ((206, -1), (222, 1), (236, -1)): p.leaf((x, 26), (x + 6 * a, 10), 9, "#6c8a3c", line=False)

    def arm(sh, hand, w, c, cc):
        strand(p, [sh, lerp(sh, hand, .5), hand], (w, w * .62), c)
        x, y = hand
        for dx in (-5, 3):         # two long sickle claws up over the branch, hooking down its far side
            horn(p, [(x + dx, y - 2), (x + dx + 2, y - 16), (x + dx + 12, y - 22), (x + dx + 18, y - 12)], 5.5, cc)
    arm((116, 104), (146, 40), 18, shade(fur, -.22), shade(claw, -.2))
    strand(p, [(78, 204), (52, 218), (24, 230)], (30, 10), fur)
    body = smooth([(62, 212), (58, 160), (74, 112), (100, 86), (124, 84), (140, 104), (144, 150), (130, 196), (104, 222)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        for i in range(10): line(p, [(64 + i * 8, 124 + i * 4), (60 + i * 8, 144 + i * 4)], shade(fur, -.16), 1.4)
    leg(p, "plant", (92, 194), 108, fur, w=40, front=False, claws=True, muscle=30, body=body)
    arm((128, 112), (184, 44), 22, fur, claw)
    F = Frame(110, 86, 40, 18)
    round_ear(p, F(.12, -.28), 4, fur)
    head(p, F, fur, "equid", eye=False, nose=False, mouth=False, m=.42, hs=.36, hm=.12, md=.14, jd=.3)
    p.leaf(F(.9, -.02), F(1.1, .24), 8, fur, bend=.3, round_=.5)                            # the prehensile lip
    dot(p, *F(.95, -.08), 1.4, 1.2, "#2a2220")
    p.eye(*F(.4, -.12), 2.4)


# ==== odd ones ==========================================================================================================
@mam("pangolin", "Ground pangolin")
def pangolin(p):
    """a pangolin: the whole back and the long thick tail armoured in big overlapping brown scales with rounded free
    edges pointing back, a small pointed bare face, short legs with big curved claws"""
    sc, skin = "#9a7650", "#c2a488"
    p.shadow(124, 196)
    near = legs4(p, "short", (164, 206), (88, 202), 172, 92, skin, wf=14, wh=18, spread=10, claws=True)
    tl = [(70, 196), (40, 206), (20, 220), (14, 230)]
    td = strand_d(tl, (34, 8), tip=True)
    body = smooth([(64, 200), (74, 160), (120, 138), (164, 146), (192, 172), (190, 200), (140, 212), (90, 212)])
    p.path(td, sc)
    scales(p, td, (8, 186, 80, 232), sc, r=9, gap=14)
    restroke(p, td, sc)
    p.path(body, sc)
    scales(p, body, (60, 136, 196, 210), sc, r=12, gap=19)
    restroke(p, body, sc)
    near(body=False)
    F = Frame(184, 176, 34, 14)
    head(p, F, skin, "canid", eye=False, nose=False, m=.6, hs=.36, md=.06, jd=.26)
    p.path(F.d([(-.1, -.4), (.5, -.36), (.4, -.1), (-.1, .0)]), sc)
    p.eye(*F(.5, -.1), 2)
    dot(p, *F(.98, -.02), 1.6, 1.4, "#3a2e24")


@mam("platypus", "Platypus")
def platypus(p):
    """the platypus: a low flat dense brown body, the flat dark-grey DUCK BILL, a broad flat beaver-like tail, short
    splayed legs with webbed feet, small eyes"""
    fur, bill = "#6c4a32", "#3e3a38"
    p.shadow(130, 210)
    p.path(smooth([(64, 204), (40, 196), (18, 200), (14, 210), (24, 220), (60, 220)]), shade(fur, -.1))
    near = legs4(p, "short", (166, 214), (84, 212), 178, 90, fur, wf=12, wh=16, spread=12, foot_="pad", fcol="#4a3a34")
    body = smooth([(56, 206), (70, 186), (120, 178), (170, 182), (196, 196), (188, 214), (130, 222), (76, 220)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(80, 230), (130, 214), (200, 210), (200, 230), (80, 230)]), shade(fur, .2), line=False)
    near()
    p.path(smooth([(190, 192), (214, 192), (234, 194), (240, 200), (234, 206), (212, 206), (190, 206)]), bill)
    dot(p, 228, 196, 1.2, 1, "#1a1818")
    p.eye(186, 194, 2)
