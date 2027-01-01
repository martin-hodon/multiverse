"""dinos.py -- 2D pictures of dinosaurs and other prehistoric reptiles: animals/dinosaurs/<id>, side view facing right,
in the current scientific reconstruction (feathered where known; level backs, tails held off the ground).
Anatomy builders in dinolib.py."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, leaf_d, limb_d
from quadlib import oval, dot, rsmooth, restroke, _round, resample
from dinolib import (ragged, merged, fore, feathers, _normals, G, theropod, quadruped, vane, body, spine_d, spine_pts, back_marks, blotch_marks, scale_marks, fuzz, toes, hind, pillar, sprawl, arm, Head,
                     plates, spikes, horn, sail, wing_fan, tail_fan, side_feathers, fringe_tufts, quills, osteoderms, CLAW, TOOTH)

TITLES = {"tyrannosaur": "Tyrannosaurus"}

DEEP = [(0, -.16), (.3, -.24), (.7, -.18), (1, -.04, 0), (.96, .1), (.6, .18), (.25, .24), (.02, .26), (-.05, .08)]
LOW = [(0, -.12), (.3, -.18), (.6, -.12), (1, -.02, 0), (.94, .08), (.5, .14), (.1, .16), (-.05, .04)]
CROC = [(0, -.14), (.25, -.18), (.45, -.1), (.75, -.07), (.92, -.1), (1.02, -.02, 0), (.95, .06), (.6, .06), (.3, .14), (0, .16)]
BEAK = [(0, -.2), (.35, -.26), (.62, -.15), (1, .02, 0), (.6, .1), (.2, .2), (-.04, .06)]
DUCK = [(0, -.2), (.4, -.24), (.7, -.14), (.95, -.12), (1.04, .0, 0), (.98, .12), (.7, .1), (.4, .22), (0, .2)]


def mouth(h, col, u0=.15, u1=.98, v=.06, teeth=0, tu0=.45):
    h.curve([(u0, v * 2), ((u0 + u1) / 2, v), (u1, v * .5)], outline(col), 2.2)
    if teeth: h.teeth(tu0, u1 - .03, v * .9, teeth)



def D(id_, title=None, k=None, dx=0, dy=0):
    """register animals/dinosaurs/<id_>; k / dx / dy: drawn scaled by k about the foot (128, GROUND) and shifted (to keep
    a long animal inside the frame)"""
    reg = asset("animals/dinosaurs/" + id_, title or TITLES.get(id_) or id_.capitalize(), three_d="creatures/dinosaurs/" + id_)
    if not (k or dx or dy): return reg
    def wrap(fn):
        def placed(p):
            with p.group("translate(%s %s) scale(%s) translate(-128 -%d)" % (f(128 + dx), f(G + dy), "%.3g" % (k or 1), G)): fn(p)
        placed.__doc__ = fn.__doc__
        reg(placed)
        return fn
    return wrap


# ---- theropods ---------------------------------------------------------------------------------------------------------------
@D("tyrannosaur", k=0.97, dx=2)
def tyrannosaur(p):
    """Tyrannosaurus rex: the great tyrant -- a huge deep head with a bone-crushing bite, a thick neck, tiny two-fingered
    arms, massive legs, the back level and the heavy tail held straight out behind"""
    col, belly, dark = "#7e6a48", "#d6c8a0", "#5a4a32"
    p.shadow(122, 190)
    J = [(6, 132, 0), (40, 132, 12), (76, 134, 28), (104, 138, 46), (136, 146, 58), (166, 150, 52), (190, 142, 38), (204, 128, 32)]
    hind(p, (98, 146), 112, 32, shade(col, -.2), toe=24)
    body(p, J, col, belly, after=lambda d: back_marks(p, J, dark, every=2, depth=.32, w=6, i0=3, i1=-3))
    arm(p, (170, 166), 18, 8, col, elbow=(.2, .6), hand=(.6, .1), claws=2)
    hind(p, (110, 150), 140, 36, col, toe=26)
    h = Head(p, (184, 112), 62, 10, col, [(0, -.16), (.25, -.27), (.5, -.25), (.62, -.29), (.72, -.22), (.98, -.12), (1.02, .02, 0),
                                          (.96, .12), (.6, .2), (.3, .26), (.05, .3), (-.04, .1)])
    with h.clip():
        h.shape([(-.1, .1), (1.1, .04), (1.1, .4), (-.1, .4)], belly, line=False)
    restroke(p, h.d, col)
    h.curve([(.12, .12), (.5, .08), (.98, .03)], outline(col), 2.4)
    h.teeth(.4, .96, .07, 7)
    h.shape([(.5, -.24), (.62, -.31, 0), (.7, -.24)], shade(col, -.1), width=2)
    h.eye(.5, -.15, 3.6)
    h.nostril(.92, -.06)


@D("velociraptor", k=0.96, dx=18)
def velociraptor(p):
    """Velociraptor: a turkey-sized feathered dromaeosaur -- a long low snout, folded feathered wings, a stiff feathered
    tail held straight out, and the raised sickle claw on each foot"""
    col, belly, wing = "#a8804e", "#e8d8b4", "#6a4a2e"
    p.shadow(126, 170)
    J = [(14, 124, 0), (44, 128, 8), (82, 132, 14), (112, 140, 30), (140, 148, 38), (166, 146, 30), (184, 128, 16), (192, 110, 14)]
    h = theropod(p, col, belly, J, ((118, 146, 130), (124, 150, 152)), 20, ((186, 104), 46, 6, LOW), sh=(160, 150),
                 arm_=dict(L=30, w=9, elbow=(-.1, .55), hand=(.6, .05), claws=3, claw_len=8), feathers=shade(col, -.14), feather_len=22,
                 wing=(wing, 26), marks=lambda d: back_marks(p, J, shade(col, -.25), every=2, depth=.3, w=4, i0=6, i1=-4))
    p.path(rsmooth([(146, 226), (150, 210), (160, 206, 0), (154, 214), (152, 226)]), CLAW, outline(CLAW), 1.6)
    h.curve([(.2, .06), (.6, .05), (.98, .01)], outline(col), 2)
    h.teeth(.55, .95, .045, 5, h=2)
    h.eye(.34, -.06, 3.2, ring="#e8c060")
    h.nostril(.9, -.03)


@D("triceratops", k=1.0, dx=6)
def triceratops(p):
    """Triceratops: a huge four-legged horned dinosaur -- a solid bony frill, two long brow horns and a short nose horn
    over a parrot beak; a barrel body on column legs, a short tail held out"""
    col, belly, frill = "#8a6a46", "#d4c49c", "#a0543a"
    p.shadow(128, 220)
    h, fd = ceratopsian(p, col, belly, [(.3, -.2), (.1, -.56), (-.22, -.8), (-.58, -.68), (-.66, -.3), (-.36, .06), (.2, .2)], frill,
                        HEADC)
    h.curve([(-.3, -.6), (-.1, -.7), (.1, -.5)], shade(frill, -.25), 1.8)
    horn(p, [h.at(.36, -.3), h.at(.5, -.66), h.at(.78, -.92)], 11, "#efe6cc")
    horn(p, [h.at(.7, -.28), h.at(.78, -.44)], 8, "#efe6cc")
    h.eye(.36, -.18, 3.4)
    h.nostril(.7, -.12)


@D("stegosaurus", k=1.0, dx=10)
def stegosaurus(p):
    """Stegosaurus: two rows of great upright plates down the arched back, four tail spikes (the thagomizer), a tiny low
    head, short front legs and long hind legs"""
    col, belly, plate = "#7a7a4a", "#d0c8a0", "#b0703e"
    p.shadow(128, 210)
    J = [(8, 150, 0), (40, 142, 14), (80, 128, 40), (116, 124, 62), (150, 136, 54), (182, 160, 30), (200, 172, 18)]
    pillar(p, (102, 156), 110, 28, shade(col, -.2))
    pillar(p, (166, 168), 170, 20, shade(col, -.2))
    pl = [(52, 138, 22, 22, 30), (72, 124, 34, 30, 22), (94, 112, 44, 38, 14), (118, 108, 46, 40, 4), (140, 114, 38, 34, -6),
          (160, 126, 28, 26, -14), (176, 140, 18, 18, -20)]
    plates(p, [(x + 8, y, h * .9, w * .9, l) for x, y, h, w, l in pl], shade(plate, -.15))
    plates(p, pl, plate)
    spikes(p, [((30, 140), (8, 122), 7), ((36, 140), (18, 116), 7), ((30, 150), (6, 158), 7), ((38, 148), (20, 164), 7)], "#ece2c6")
    body(p, J, col, belly)
    pillar(p, (114, 160), 124, 30, col)
    pillar(p, (176, 170), 182, 22, col)
    h = Head(p, (196, 168), 34, 16, col, [(0, -.2), (.5, -.24), (1, -.04, 0), (.9, .14), (.4, .22), (0, .18)])
    h.eye(.32, -.06, 2.8)
    h.curve([(.4, .06), (.95, .02)], outline(col), 1.6)


# ---- sauropods ----------------------------------------------------------------------------------------------------------------
@D("brachiosaurus", k=1.0, dx=15)
def brachiosaurus(p):
    """Brachiosaurus: the giraffe of the sauropods -- front legs longer than the hind, the back sloping down to the tail,
    the long neck held steeply up, a small head with a high arched nasal crest"""
    col, belly = "#8a8670", "#d4ccb0"
    p.shadow(120, 180)
    J = [(6, 188, 0), (40, 168, 16), (74, 150, 40), (110, 138, 58), (146, 128, 60), (166, 112, 42), (180, 76, 26), (194, 40, 18)]
    pillar(p, (82, 168), 84, 24, shade(col, -.2), foot=1)
    pillar(p, (144, 150), 152, 26, shade(col, -.2))
    body(p, J, col, belly, bk=.38)
    pillar(p, (92, 170), 98, 26, col)
    pillar(p, (156, 152), 168, 28, col)
    h = Head(p, (190, 34), 32, 14, col, [(0, -.16), (.2, -.36), (.45, -.4), (.6, -.2), (1, -.05, 0), (.95, .16), (.4, .26), (0, .2)])
    h.eye(.3, -.06, 2.8)
    h.nostril(.48, -.3)
    h.curve([(.4, .1), (.95, .06)], outline(col), 1.6)


# ---- pterosaurs ---------------------------------------------------------------------------------------------------------------
def pterosaur_top(p, col, wing, span=(120, 128), tip=(52, 14), wrist=(108, 62), back=(94, 92), shoulder=(132, 118), hip=(104, 124)):
    """a pterosaur seen from above as it glides: two long narrow wings of skin, swept back at the wrist (the near/upper
    wing and its mirror below the body's axis at y = span[1])"""
    cy = span[1]
    m = lambda q: (q[0], 2 * cy - q[1]) + tuple(q[2:])
    up = [shoulder, wrist, tip + (0,), back, hip]
    for pts, c in (([m(q) for q in up], shade(wing, -.12)), (up, wing)):
        p.path(rsmooth(pts, t=.8), c)
        bone = rsmooth([pts[0], pts[1], pts[2]], closed=False, t=.8)
        p.stroke(bone, shade(c, -.45), 5.6)
        p.stroke(bone, mix(c, col, .7), 3)


@D("pteranodon")
def pteranodon(p):
    """Pteranodon: a great toothless pterosaur gliding over the sea (seen from above, the head turned in profile) -- long
    narrow swept wings of skin, a long pointed beak and a long backswept crest; no long tail"""
    col, wing = "#ece6da", "#9a8676"
    pterosaur_top(p, col, wing)
    p.path(rsmooth([(86, 128), (98, 120), (136, 116), (150, 122), (154, 128), (150, 134), (136, 140), (98, 136)]), col)
    p.path(rsmooth([(100, 124), (80, 118), (72, 128, 0), (80, 138), (100, 132)]), shade(col, -.15), width=2.4)
    h = Head(p, (154, 120), 92, -2, col, [(-.04, -.12), (.1, -.08), (1, .02, 0), (.12, .1), (0, .08)])
    h.shape([(-.5, -.5, 0), (-.04, -.16), (.08, -.06), (-.08, -.03)], "#c86a3a", width=2.4)
    h.curve([(.15, .04), (.95, .02)], outline(col), 1.4)
    h.eye(.06, -.02, 2.6)


@D("allosaurus", k=0.98, dx=3)
def allosaurus(p):
    """Allosaurus: the great Jurassic hunter -- lighter than a tyrannosaur, a long, narrower head with a small horn in
    front of each eye and a ridge down the snout, strong three-clawed arms, dark bands across the back"""
    col, belly, dark = "#a07c52", "#e0d0aa", "#6a4a30"
    p.shadow(124, 190)
    J = [(6, 128, 0), (40, 130, 12), (76, 134, 24), (106, 140, 42), (138, 148, 48), (166, 150, 42), (188, 140, 28), (200, 124, 24)]
    h = theropod(p, col, belly, J, ((100, 146, 114), (110, 150, 140)), 32, ((188, 112), 56, 8, DEEP), sh=(168, 160),
                 arm_=dict(L=30, w=10, elbow=(.1, .55), hand=(.55, .15), claws=3, claw_len=8),
                 marks=lambda d: back_marks(p, J, dark, every=2, depth=.45, w=6, i0=2, i1=-3))
    mouth(h, col, teeth=7)
    h.shape([(.32, -.2), (.38, -.34, 0), (.46, -.2)], "#b04a2a", width=2)
    h.line([(.5, -.2), (.95, -.1)], shade(col, -.3), 1.6)
    h.eye(.38, -.1, 3.4)
    h.nostril(.9, -.05)


@D("giganotosaurus", k=0.96, dx=0)
def giganotosaurus(p):
    """Giganotosaurus: one of the largest meat-eaters -- a very long, low, narrow-snouted head (not a tyrannosaur's
    broad one), slender three-fingered arms, a long body and tail, grey-brown"""
    col, belly, dark = "#7c7064", "#d4ccb8", "#55493e"
    p.shadow(124, 200)
    J = [(6, 134, 0), (40, 134, 12), (76, 136, 26), (104, 140, 44), (136, 148, 52), (164, 152, 46), (184, 144, 32), (196, 130, 26)]
    h = theropod(p, col, belly, J, ((98, 146, 112), (108, 150, 138)), 32, ((188, 118), 62, 10, [(0, -.14), (.3, -.2), (.7, -.15), (1, -.04, 0),
                 (.96, .08), (.6, .14), (.25, .2), (0, .22), (-.05, .06)]), sh=(166, 164),
                 arm_=dict(L=24, w=8, elbow=(.1, .55), hand=(.55, .15), claws=3, claw_len=6),
                 marks=lambda d: blotch_marks(p, [(60, 132), (96, 130), (132, 136), (166, 138), (110, 146)], dark, r=6, seed=3))
    mouth(h, col, teeth=8, v=.05)
    h.shape([(.55, -.15), (.75, -.2), (.95, -.08)], shade(col, -.1), width=2)
    h.eye(.33, -.09, 3.2)
    h.nostril(.9, -.05)


@D("carnotaurus", k=1.0, dx=11)
def carnotaurus(p):
    """Carnotaurus: the 'meat-eating bull' -- a short deep head with two thick horns over the eyes, stubby useless arms,
    long slim legs, rows of knobbly scales down the sides"""
    col, belly, knob = "#9a5a3c", "#dcc0a0", "#6a3a24"
    p.shadow(126, 180)
    J = [(6, 124, 0), (40, 128, 12), (78, 134, 24), (108, 138, 40), (138, 144, 44), (164, 144, 36), (184, 132, 26), (194, 118, 22)]
    def m(d):
        back_marks(p, J, knob, every=2, depth=.22, w=5, i0=4, i1=-3)
        p.raw("".join('<circle cx="%d" cy="%d" r="2.6" fill="%s"/>' % (x, y, knob) for x, y in
                      [(90, 140), (106, 142), (122, 144), (138, 146), (98, 148), (114, 150), (130, 152), (66, 134), (78, 138)]))
    h = theropod(p, col, belly, J, ((104, 142, 116), (114, 146, 142)), 26, ((184, 108), 44, 6, [(0, -.2), (.3, -.32), (.6, -.3), (.9, -.16),
                 (1.02, 0, 0), (.95, .16), (.5, .26), (.1, .32), (-.05, .1)]), sh=(166, 156),
                 arm_=dict(L=8, w=7, elbow=(.3, .6), hand=(.6, .3), claws=0), marks=m, knee=(.22, .48))
    for u, c in ((.22, shade(col, -.3)), (.36, shade(col, .12))):      # stout bull-like cones over the eyes, out and a little forward
        h.shape([(u - .1, -.14), (u - .06, -.34), (u + .06, -.54), (u + .12, -.54), (u + .14, -.34), (u + .16, -.14)], c, width=2.4)
    mouth(h, col, teeth=5, v=.08)
    h.eye(.44, -.14, 3.2)
    h.nostril(.9, -.06)


@D("baryonyx", k=0.97, dx=2)
def baryonyx(p):
    """Baryonyx: a fish-eating spinosaur -- a long, low, crocodile-like snout with a rosette of teeth at the tip, a small
    crest on the nose, strong arms each with a huge hooked thumb claw; no sail"""
    col, belly, dark = "#6e7458", "#d6d0b0", "#4a5038"
    p.shadow(124, 190)
    J = [(6, 126, 0), (40, 128, 12), (76, 134, 24), (106, 140, 40), (138, 148, 44), (164, 148, 36), (182, 136, 24), (192, 122, 20)]
    h = theropod(p, col, belly, J, ((100, 144, 114), (110, 148, 140)), 28, ((186, 112), 60, 14, CROC), sh=(164, 156),
                 arm_=dict(L=32, w=10, elbow=(.12, .55), hand=(.5, .2), claws=2, claw_len=8), thumb=16,
                 marks=lambda d: back_marks(p, J, dark, every=2, depth=.4, w=5, i0=2, i1=-3))
    h.shape([(.4, -.12), (.5, -.2, 0), (.6, -.1)], shade(col, -.15), width=2)
    mouth(h, col, u0=.2, v=.03, teeth=9, tu0=.35)
    h.eye(.24, -.08, 3)
    h.nostril(.7, -.06)


@D("spinosaurus", k=0.95, dx=0)
def spinosaurus(p):
    """Spinosaurus: the river giant -- a towering sail on its back, a long crocodile snout for fish, short hind legs, and
    a deep, finned, paddle-like tail for swimming"""
    col, belly, sail_c = "#6a6850", "#d8cfb0", "#b0623e"
    p.shadow(120, 190)
    J = [(6, 156, 0), (36, 160, 14), (70, 164, 26), (104, 168, 44), (136, 172, 46), (164, 170, 36), (184, 156, 24), (194, 142, 20)]
    def back():
        sail(p, [(62, 156), (78, 150), (94, 148), (110, 148), (126, 150), (142, 154), (158, 158), (170, 158)],
             [(64, 128), (78, 86), (94, 62), (110, 56), (126, 62), (142, 84), (156, 116), (168, 142)], sail_c)
        # the newt-like tail fin: tall and narrow along most of the tail, deepest mid-tail, above and a little below
        p.path(rsmooth([(8, 156, 0), (24, 142), (44, 134), (64, 138), (84, 148), (100, 162), (70, 168), (40, 166), (20, 162)]), shade(sail_c, -.1))
        p.path(rsmooth([(10, 158, 0), (30, 172), (50, 178), (68, 174), (78, 166), (50, 162)]), shade(sail_c, -.2))
    h = theropod(p, col, belly, J, ((104, 172, 110), (112, 176, 132)), 26, ((188, 132), 64, 14, CROC), sh=(164, 180),
                 arm_=dict(L=24, w=9, elbow=(.12, .5), hand=(.5, .15), claws=3, claw_len=7), before=back, knee=(.22, .5), ankle=.2)
    mouth(h, col, u0=.2, v=.03, teeth=9, tu0=.35)
    h.shape([(.2, -.17), (.28, -.26, 0), (.36, -.15)], shade(col, -.15), width=2)
    h.eye(.22, -.08, 3)
    h.nostril(.6, -.06)


@D("dilophosaurus", k=1.0, dx=11)
def dilophosaurus(p):
    """Dilophosaurus: a slender early theropod with a pair of thin, rounded bony crests along the top of its head and a
    kinked notch in the upper jaw; long neck, long tail (no frill, no venom -- those are films)"""
    col, belly, dark, crest = "#a08a4a", "#e4d8b0", "#5e5030", "#c8603a"
    p.shadow(126, 176)
    J = [(6, 126, 0), (40, 128, 10), (78, 134, 18), (110, 142, 32), (140, 148, 34), (162, 142, 24), (176, 122, 16), (184, 100, 14)]
    h = theropod(p, col, belly, J, ((110, 146, 122), (118, 150, 146)), 24, ((178, 94), 52, 10, LOW), sh=(158, 150),
                 arm_=dict(L=24, w=7, elbow=(.12, .55), hand=(.55, .15), claws=3, claw_len=6),
                 marks=lambda d: back_marks(p, J, dark, every=2, depth=.5, w=5, i0=2, i1=-2))
    for du, dv, c in ((.05, -.07, shade(crest, -.3)), (0, 0, crest)):
        h.shape([(.12 + du, -.16 + dv, 0), (.26 + du, -.34 + dv), (.5 + du, -.4 + dv), (.74 + du, -.3 + dv), (.9 + du, -.1 + dv, 0),
                 (.7 + du, -.16 + dv), (.5 + du, -.18 + dv), (.3 + du, -.16 + dv)], c, width=1.8)
    h.line([(.7, .02), (.75, .1), (.8, .02)], outline(col), 2.2)
    mouth(h, col, teeth=6)
    h.eye(.3, -.07, 3)
    h.nostril(.9, -.04)


@D("coelophysis", k=1.0, dx=13)
def coelophysis(p):
    """Coelophysis: a small, lightly built Triassic hunter -- a long thin neck, a long narrow snout full of small teeth,
    grasping hands, long legs and a very long slender tail"""
    col, belly, dark = "#b4925a", "#ece0c0", "#7a5a34"
    p.shadow(130, 160)
    J = [(6, 118, 0), (40, 124, 6), (80, 132, 12), (114, 142, 24), (142, 146, 24), (162, 136, 14), (176, 114, 10), (186, 94, 9)]
    h = theropod(p, col, belly, J, ((116, 146, 130), (122, 148, 150)), 16, ((180, 88), 46, 12, [(0, -.12), (.3, -.15), (.7, -.08), (1, -.0, 0),
                 (.7, .06), (.3, .1), (0, .14), (-.05, .03)]), sh=(160, 146),
                 arm_=dict(L=26, w=6, elbow=(.12, .55), hand=(.55, .15), claws=3, claw_len=5),
                 marks=lambda d: back_marks(p, J, dark, every=1, depth=.4, w=3.4, i0=3, i1=-2))
    mouth(h, col, v=.03, teeth=8, tu0=.3)
    h.eye(.24, -.05, 2.6)


@D("deinonychus", k=0.93, dx=23)
def deinonychus(p):
    """Deinonychus: the 'terrible claw', the dromaeosaur that showed dinosaurs were active and bird-like -- wolf-sized,
    feathered, long feathered arms folded like wings, a stiff feathered tail, the great sickle claw raised"""
    col, belly, wing = "#5e4c3c", "#c8b898", "#3a3028"
    p.shadow(126, 176)
    J = [(6, 122, 0), (40, 124, 10), (80, 130, 16), (112, 138, 32), (142, 146, 40), (166, 144, 30), (182, 126, 18), (190, 108, 16)]
    h = theropod(p, col, belly, J, ((116, 144, 128), (124, 148, 150)), 22, ((182, 100), 48, 8, DEEP), sh=(160, 150),
                 arm_=dict(L=32, w=9, elbow=(-.1, .55), hand=(.6, .05), claws=3, claw_len=8), feathers=shade(col, -.15),
                 wing=(wing, 30), feather_len=24, marks=lambda d: back_marks(p, J, shade(col, .25), every=3, depth=.2, w=3, i0=6, i1=-3))
    p.path(rsmooth([(144, 226), (148, 208), (160, 202, 0), (153, 212), (151, 226)]), CLAW, outline(CLAW), 1.6)
    mouth(h, col, teeth=6)
    h.eye(.36, -.08, 3.2, ring="#d8a040")
    h.nostril(.9, -.04)


@D("citipati", k=1.0, dx=21)
def citipati(p):
    """Citipati: an oviraptorid -- a short toothless parrot-like beak under a tall rounded crest like a cassowary's, a
    feathered body, long-feathered wings and a tail fan, long legs"""
    col, belly, wing, crest = "#6a5442", "#d8ccb8", "#2e2824", "#c04a2a"
    p.shadow(130, 160)
    J = [(30, 116, 0), (54, 122, 10), (86, 130, 24), (118, 138, 44), (148, 140, 40), (166, 126, 22), (176, 102, 14), (182, 82, 13)]
    tail_fan(p, (40, 118), 190, 34, wing, n=5, spread=26)
    h = theropod(p, col, belly, J, ((118, 148, 128), (126, 150, 150)), 22, ((176, 68), 34, 10, [(0, -.3), (.4, -.36), (.7, -.2), (.96, .1, 0),
                 (.7, .3), (.3, .32), (0, .2)]), sh=(150, 140), arm_=dict(L=30, w=8, elbow=(-.05, .55), hand=(.6, .1), claws=2, claw_len=6),
                 feathers=None, wing=(wing, 40))
    with h.clip():
        h.shape([(.55, -.5), (1.1, -.2), (1.1, .5), (.5, .5)], "#e8c460", line=False)
    restroke(p, h.d, col)
    h.shape([(.18, -.3), (.24, -.9), (.5, -1.06), (.68, -.6), (.66, -.24)], crest, width=2.4)
    h.curve([(.4, .14), (.9, .12)], outline(col), 1.8)
    h.eye(.3, -.08, 3, ring="#e8e0c0")


@D("gallimimus", k=1.0, dx=32)
def gallimimus(p):
    """Gallimimus: an 'ostrich dinosaur' -- a small head with a toothless beak on a long curving neck, long fast legs, a
    feathered body with short winged arms, a long stiff tail"""
    col, belly, wing = "#a8845a", "#ecdcbc", "#6e5236"
    p.shadow(130, 160)
    J = [(6, 108, 0), (40, 116, 8), (80, 124, 16), (112, 130, 34), (140, 134, 34), (160, 122, 20), (172, 96, 12), (178, 64, 10)]
    h = theropod(p, col, belly, J, ((114, 138, 126), (122, 140, 150)), 22, ((174, 58), 36, 8, BEAK), sh=(152, 132),
                 arm_=dict(L=24, w=7, elbow=(-.05, .55), hand=(.6, .15), claws=3, claw_len=5), feathers=shade(col, -.15),
                 wing=(wing, 22), knee=(.24, .42), ankle=.3)
    h.curve([(.4, .06), (.95, .03)], outline(col), 1.8)
    h.eye(.32, -.08, 3)


@D("therizinosaurus")
def therizinosaurus(p):
    """Therizinosaurus: the 'scythe lizard' -- a huge pot-bellied plant-eater standing half upright, a small beaked head
    on a long neck, shaggy with feathers, a short tail, and long arms each ending in three enormous, nearly straight
    scythe-like claws"""
    col, belly, claw = "#6a5a44", "#c8b494", "#ece2c8"
    p.shadow(124, 170)
    J = [(44, 152, 0), (62, 150, 16), (86, 140, 44), (112, 120, 66), (134, 96, 54), (150, 72, 34), (164, 48, 22), (176, 34, 18)]
    def hand(dx, c, cc, arm_c):
        el, hnd = arm(p, (144 + dx, 96), 60, 13, arm_c, elbow=(.1, .55), hand=(.5, .1), claws=0)
        ragged(p, [(144 + dx, 96, 10), (el[0], el[1], 8), (hnd[0], hnd[1], 6)], arm_c, amp=6, back=5)
        p.path(chain_d_pts([(144 + dx, 96, 13), (el[0], el[1], 9), (hnd[0], hnd[1], 7)]), arm_c, False)
        for i, (a, L) in enumerate([(48, 54), (62, 62), (76, 54)]):
            r = math.radians(a)
            b = (hnd[0] + 3 * i - 3, hnd[1])
            t = (b[0] + L * math.cos(r), b[1] + L * math.sin(r))
            p.path(_round(leaf_d(b, t, 8, bend=-.03, round_=.1)), cc, outline(shade(cc, -.3)), 2)
    hand(-26, shade(claw, -.35), shade(claw, -.35), shade(col, -.3))
    hind(p, (98, 150), 100, 34, shade(col, -.25), toe=20, n=4)
    ragged(p, J, col, amp=6, back=6)
    body(p, J, col, belly, bk=.4, line=False)
    hind(p, (108, 156), 124, 36, col, toe=22, n=4)
    hand(0, claw, claw, col)
    h = Head(p, (172, 30), 30, 14, col, BEAK)
    h.curve([(.4, .06), (.95, .03)], outline(col), 1.6)
    h.eye(.32, -.08, 2.6)


@D("archaeopteryx", k=1.0, dx=24)
def archaeopteryx(p):
    """Archaeopteryx: the first bird known -- a magpie-sized feathered dinosaur, its broad wings (raised half open here)
    of long asymmetric flight feathers (the first feather found was black) with three clawed fingers free at the wrist,
    but a small toothed snout and a long bony tail feathered on both sides"""
    col, belly, wing = "#3e3630", "#8a7a68", "#2e2824"
    p.shadow(128, 150)
    J = [(10, 138, 0), (40, 138, 6), (74, 138, 10), (106, 142, 30), (134, 140, 36), (152, 128, 20), (160, 112, 15), (176, 104, 13)]
    def raised(dx, dy, c, cov):
        # the wing rooted at the shoulder, spread up and back away from the head: arm bones along the leading edge,
        # overlapping rounded flight feathers fanning back, the longest primaries outermost, 3 clawed fingers free
        arm_ = [(142 + dx, 128 + dy), (134 + dx, 102 + dy), (120 + dx, 80 + dy), (106 + dx, 64 + dy)]
        P = resample(arm_, 1)
        n = 14
        fl = []
        for i in range(n):
            t = i / (n - 1)
            bx, by = P[int(t * (len(P) - 1))]
            a = math.radians(200 - 62 * t)
            L = 34 + 34 * t ** 1.3
            fl.append(((bx, by), (bx + L * math.cos(a), by - L * math.sin(a))))
        tips = [t for _, t in fl][::-1]                        # outermost first
        d = "M%d,%d" % arm_[0] + "".join(" L%d,%d" % q for q in arm_[1:]) + " L%d,%d" % tips[0]
        for q, r in zip(tips, tips[1:]):
            rad = math.hypot(r[0] - q[0], r[1] - q[1]) * .56
            d += " A%s,%s 0 0 0 %d,%d" % (f(rad), f(rad), r[0], r[1])
        p.path(d + "Z", c, True, 2.4)
        p.stroke(" ".join("M%d,%d L%d,%d" % (b_[0], b_[1], t[0] * .88 + b_[0] * .12, t[1] * .88 + b_[1] * .12) for b_, t in fl[1:]),
                 shade(c, .35), 1.2)
        p.path(chain_d_pts([(x, y, w) for (x, y), w in zip(arm_, (13, 11, 9, 6))]), cov)
        W = arm_[2]
        for k in range(3):
            fx, fy = W[0] + 3 + k * 3, W[1] - 2 + k * 5
            p.path(rsmooth([(fx - 2, fy + 2), (fx + 8, fy - 3, 0), (fx + 1, fy + 3)]), CLAW, outline(CLAW), 1.4)
    raised(-12, 4, shade(wing, -.2), shade(col, -.2))
    side_feathers(p, J[:4], wing, L=22, i0=0, i1=-1, out=.6, w=9)
    hind(p, (102, 150), 104, 18, shade(col, -.25), toe=12, n=3)
    body(p, J, col, belly, bk=.42)
    hind(p, (110, 152), 122, 18, col, toe=13, n=3)
    raised(0, 0, wing, col)
    h = Head(p, (174, 98), 30, 12, col, [(0, -.24), (.4, -.3), (.7, -.15), (1, .02, 0), (.7, .12), (.3, .24), (-.04, .1)])
    h.curve([(.35, .06), (.95, .03)], outline(col), 1.6)
    h.teeth(.5, .92, .05, 4, h=2)
    h.eye(.3, -.08, 3, ring="#c8b070")


@D("plateosaurus", k=1.0, dx=18)
def plateosaurus(p):
    """Plateosaurus: an early long-necked plant-eater of the Triassic, walking on its hind legs -- a small head on a long
    neck, a bulky body, arms ending in grasping hands with a big thumb claw, a long tail"""
    col, belly, dark = "#8e7a52", "#dcd0a8", "#64543a"
    p.shadow(126, 180)
    J = [(6, 132, 0), (40, 130, 14), (80, 132, 30), (110, 136, 52), (140, 132, 50), (162, 116, 30), (178, 92, 20), (190, 70, 16)]
    h = theropod(p, col, belly, J, ((104, 144, 116), (114, 148, 140)), 32, ((186, 62), 30, 12, [(0, -.22), (.4, -.28), (.7, -.18), (1, -.02, 0),
                 (.9, .14), (.4, .24), (0, .2)]), sh=(152, 136), arm_=dict(L=36, w=11, elbow=(.05, .55), hand=(.5, .2), claws=3, claw_len=8),
                 marks=lambda d: back_marks(p, J, dark, every=2, depth=.35, w=5, i0=2, i1=-2), n=4)
    h.curve([(.35, .08), (.95, .04)], outline(col), 1.6)
    h.eye(.3, -.08, 2.8)
    h.nostril(.86, -.06)


# ---- ornithopods, pachycephalosaurs, psittacosaurs -------------------------------------------------------------------------------
@D("iguanodon", k=1.0, dx=8)
def iguanodon(p):
    """Iguanodon: a big plant-eater that walked on all fours or two legs -- a long horse-like head ending in a toothless
    beak, a bulky body, hoofed middle fingers and the famous conical thumb spike"""
    col, belly, dark = "#6e7656", "#d4d0b0", "#4c5238"
    p.shadow(126, 200)
    J = [(6, 128, 0), (40, 128, 16), (78, 130, 38), (110, 132, 60), (144, 138, 56), (168, 140, 38), (186, 128, 24), (196, 116, 20)]
    legs = [(98, 148, 110, 34, {}), (162, 160, 168, 13, {"thumb": True}), (108, 150, 134, 36, {}), (170, 164, 182, 14, {"thumb": True})]
    h = quadruped(p, col, belly, J, legs, ((190, 104), 48, 22, DUCK), kind="hind",
                  marks=lambda d: back_marks(p, J, dark, every=2, depth=.3, w=5, i0=2, i1=-3))
    h.eye(.34, -.1, 3)
    h.nostril(.86, -.04)
    h.curve([(.3, .1), (.8, .06)], outline(col), 1.6)


@D("parasaurolophus", k=1.0, dx=11)
def parasaurolophus(p):
    """Parasaurolophus: a duck-billed hadrosaur with a long hollow tube of a crest sweeping back from its head (it could
    sound through it like a horn); on all fours, a broad duck-like beak"""
    col, belly, crest = "#6e7a50", "#dcd4b0", "#c8783a"
    p.shadow(124, 200)
    J = [(6, 126, 0), (40, 126, 16), (78, 128, 38), (110, 132, 58), (144, 138, 54), (168, 140, 36), (184, 124, 22), (194, 108, 18)]
    legs = [(98, 148, 110, 32, {}), (162, 160, 168, 12, {}), (108, 150, 134, 34, {}), (170, 164, 182, 13, {})]
    h = quadruped(p, col, belly, J, legs, ((188, 100), 42, 20, DUCK), kind="hind",
                  marks=lambda d: back_marks(p, J, shade(col, -.3), every=2, depth=.45, w=5, i0=2, i1=-2))
    horn(p, [h.at(.6, -.2), h.at(.2, -.5), h.at(-.6, -1.0), h.at(-1.2, -1.2)], 14, crest, w1=10)
    h.eye(.4, -.1, 3)
    h.nostril(.86, -.04)
    h.curve([(.4, .1), (.9, .06)], outline(col), 1.6)


@D("corythosaurus", k=1.0, dx=12)
def corythosaurus(p):
    """Corythosaurus: the 'helmet lizard', a duck-billed hadrosaur with a tall, rounded, plate-like crest like a Corinthian
    helmet on its head; on all fours"""
    col, belly, crest = "#5e6a4a", "#d8d0ae", "#e0b050"
    p.shadow(124, 200)
    J = [(6, 128, 0), (40, 128, 16), (78, 130, 38), (110, 134, 58), (144, 140, 54), (168, 142, 36), (184, 126, 22), (194, 110, 18)]
    legs = [(98, 150, 110, 32, {}), (162, 160, 168, 12, {}), (108, 152, 134, 34, {}), (170, 164, 182, 13, {})]
    h = quadruped(p, col, belly, J, legs, ((188, 104), 40, 20, DUCK), kind="hind",
                  marks=lambda d: blotch_marks(p, [(70, 122), (100, 122), (130, 128), (156, 134)], shade(col, -.25), r=6, seed=2))
    h.shape([(.1, -.18), (.0, -.6), (.3, -.86), (.62, -.6), (.66, -.22)], crest, width=2.4)
    h.eye(.36, -.08, 3)
    h.nostril(.86, -.04)
    h.curve([(.4, .1), (.9, .06)], outline(col), 1.6)


@D("ouranosaurus", k=1.0, dx=8)
def ouranosaurus(p):
    """Ouranosaurus: an iguanodont with a tall sail (or hump) along its back and tail, a long flat head with a broad beak
    and two small bumps on the nose; thumb spikes"""
    col, belly, sail_c = "#8a7a56", "#ded2ae", "#b06a42"
    p.shadow(124, 200)
    J = [(6, 130, 0), (40, 130, 16), (78, 132, 36), (110, 136, 54), (144, 140, 50), (168, 142, 34), (184, 128, 22), (194, 114, 18)]
    legs = [(98, 150, 110, 32, {}), (162, 160, 168, 12, {"thumb": True}), (108, 152, 134, 34, {}), (170, 164, 182, 13, {"thumb": True})]
    bases = [(40, 124), (60, 118), (80, 114), (100, 110), (120, 110), (140, 114), (158, 122)]
    tips = [(40, 112), (60, 92), (80, 78), (100, 72), (120, 74), (140, 88), (158, 112)]
    h = quadruped(p, col, belly, J, legs, ((188, 108), 46, 18, DUCK), kind="hind", before=lambda: sail(p, bases, tips, sail_c))
    h.shape([(.6, -.14), (.66, -.24, 0), (.72, -.14)], shade(col, -.1), width=2)
    h.eye(.32, -.1, 3)
    h.nostril(.88, -.04)


@D("pachycephalosaurus")
def pachycephalosaurus(p):
    """Pachycephalosaurus: the 'thick-headed lizard' -- a two-legged plant-eater whose skull rises into a great bony dome,
    ringed with knobs and spikes at the back and on the snout"""
    col, belly, dome = "#7e6a4c", "#d8c8a4", "#c8b48a"
    p.shadow(126, 170)
    J = [(10, 126, 0), (44, 130, 12), (80, 136, 28), (112, 142, 50), (142, 146, 46), (162, 138, 30), (174, 122, 22), (182, 108, 20)]
    h = theropod(p, col, belly, J, ((110, 152, 122), (118, 156, 144)), 28, ((176, 102), 42, 14, [(0, -.1), (.3, -.18), (.7, -.12), (1, .02, 0),
                 (.85, .16), (.4, .26), (0, .22), (-.1, .06)]), sh=(158, 150), arm_=dict(L=20, w=7, elbow=(.1, .55), hand=(.55, .2), claws=3, claw_len=4),
                 marks=lambda d: back_marks(p, J, shade(col, -.3), every=2, depth=.4, w=5, i0=2, i1=-2), n=3, foot="hoof")
    h.shape([(-.12, -.06), (-.02, -.5), (.3, -.66), (.56, -.44), (.62, -.12)], dome, width=2.6)
    spikes(p, [(h.at(-.1, -.1), h.at(-.3, -.22), 5), (h.at(-.06, -.24), h.at(-.24, -.4), 5), (h.at(.72, -.1), h.at(.8, -.26), 4),
               (h.at(.84, -.06), h.at(.94, -.2), 4)], dome, width=2)
    h.eye(.42, -.06, 3)
    h.curve([(.4, .12), (.9, .06)], outline(col), 1.6)


@D("psittacosaurus")
def psittacosaurus(p):
    """Psittacosaurus: the 'parrot lizard', an early ceratopsian -- a short deep head with a parrot-like beak and a horn
    jutting from each cheek, walking on two legs; a row of long bristles up the tail; dark back, pale belly"""
    col, belly, dark = "#7a6448", "#e2d4b4", "#4a3c2c"
    p.shadow(126, 170)
    J = [(10, 136, 0), (40, 136, 12), (76, 138, 26), (110, 142, 46), (140, 146, 44), (162, 138, 28), (174, 122, 22), (182, 106, 20)]
    quills(p, J, "#4a3a2a", L=22, i0=1, i1=7, every=1, width=2.4)
    h = theropod(p, col, belly, J, ((110, 154, 122), (118, 158, 144)), 26, ((174, 96), 42, 8, [(0, -.2), (.35, -.32), (.6, -.3), (.8, -.24), (.94, -.06), (1.02, .18, 0),
                 (.9, .16), (.84, .32), (.55, .36), (.2, .32), (-.06, .1)]), sh=(160, 152), arm_=dict(L=20, w=7, elbow=(.1, .55), hand=(.55, .2), claws=3, claw_len=4),
                 marks=lambda d: blotch_marks(p, [(60, 130), (90, 128), (120, 130), (150, 134)], dark, r=7, seed=5), foot="hoof", n=3)
    parrot(h, col, 1.3)
    spikes(p, [(h.at(.4, .14), h.at(.3, .44), 8)], "#e8dcc0", width=2)
    h.eye(.4, -.08, 3)


# ---- ceratopsians ----------------------------------------------------------------------------------------------------------------
HEADC = [(0, -.28), (.3, -.34), (.56, -.3), (.78, -.18), (.93, -.03), (1.02, .14, 0), (.9, .12), (.84, .24), (.6, .28), (.25, .3), (-.05, .12)]


def parrot(h, col, deep=1.0, horn="#3e3228"):
    """a ceratopsian's hooked parrot beak: the upper rostral sheathing the snout tip and curving down to a sharp point
    over a smaller lower beak"""
    h.shape([(.74, .16 * deep), (.9, .14 * deep), (.86, .28 * deep, 0), (.72, .27 * deep)], shade(horn, .15), width=2)
    h.shape([(.6, -.3 * deep), (.8, -.24 * deep), (.95, -.1 * deep), (1.03, .06 * deep), (1.04, .22 * deep, 0), (.94, .13 * deep),
             (.84, .1 * deep), (.7, .02)], horn, width=2)


def ceratopsian(p, col, belly, frill_pts, frill_col, head_pts=None, headL=70, rot=18, base=(166, 146), J=None, legs=None, marks=None, deep=1.0):
    """the shared plan: a barrel body on columns, a big deep narrow-faced head with a hooked parrot beak, and the frill
    growing up and back from the skull (bone-coloured, its skin panel in frill_col)"""
    J = J or [(6, 158, 0), (32, 154, 16), (64, 150, 42), (98, 146, 64), (132, 150, 64), (158, 160, 50), (172, 168, 36)]
    legs = legs or [(84, 172, 90, 28, {}), (146, 178, 154, 24, {}), (98, 174, 106, 30, {}), (156, 180, 168, 26, {"knee": 4})]
    quadruped(p, col, belly, J, legs, marks=marks)
    h = Head(p, base, headL, rot, col)
    fd = h.shape(frill_pts, shade(col, .06), width=3)
    cx = sum(q[0] for q in frill_pts) / len(frill_pts); cy = sum(q[1] for q in frill_pts) / len(frill_pts)
    h.shape([(cx + (u - cx) * .74 - .04, cy + (v - cy) * .74 - .03) for u, v, *_ in frill_pts], frill_col, line=False)
    h.d = h.shape(head_pts or HEADC, col)
    h.curve([(.3, -.1), (.5, .02), (.8, .1)], shade(col, -.2), 1.6)
    parrot(h, col, deep)
    return h, fd


@D("centrosaurus", k=0.96, dx=0)
def centrosaurus(p):
    """Centrosaurus: a horned dinosaur with one long nose horn curving forward, tiny brow horns, and a short frill edged
    with small knobs and two hooks curling forward over it"""
    col, belly, frill = "#8a6e4a", "#dccca8", "#a84e30"
    p.shadow(130, 210)
    h, fd = ceratopsian(p, col, belly, [(.3, -.2), (.1, -.56), (-.22, -.78), (-.52, -.66), (-.58, -.3), (-.32, .06), (.2, .2)], frill,
                        HEADC)
    horn(p, [h.at(.66, -.3), h.at(.78, -.72), h.at(.96, -.92)], 11, "#efe6cc")
    horn(p, [h.at(-.16, -.76), h.at(-.14, -.96), h.at(.0, -.98)], 7, "#efe6cc")
    horn(p, [h.at(-.38, -.72), h.at(-.38, -.92), h.at(-.24, -.98)], 7, "#efe6cc")
    h.shape([(.34, -.34), (.38, -.44, 0), (.44, -.32)], "#efe6cc", width=2)
    h.eye(.36, -.18, 3.2)


@D("chasmosaurus", k=1.0, dx=8)
def chasmosaurus(p):
    """Chasmosaurus: a horned dinosaur with a very long, broad, rectangular frill (lightened by two great openings, its
    skin often reconstructed boldly coloured) and short horns over the eyes and nose"""
    col, belly, frill = "#7a6e4c", "#d8cca8", "#c8603a"
    p.shadow(130, 210)
    h, fd = ceratopsian(p, col, belly, [(.3, -.24), (.06, -.5), (-.4, -.74), (-1.0, -.98, 0), (-1.08, -.42, 0), (-.5, .02), (.2, .2)], frill,
                        HEADC)
    for q in ([(-.2, -.36), (-.4, -.56), (-.56, -.5), (-.44, -.28)], [(-.62, -.5), (-.86, -.7), (-.92, -.5), (-.72, -.34)]):
        h.shape(q, shade(frill, -.35), width=2)
    horn(p, [h.at(.4, -.32), h.at(.44, -.5)], 8, "#efe6cc")
    horn(p, [h.at(.68, -.28), h.at(.72, -.42)], 7, "#efe6cc")
    h.eye(.36, -.18, 3.2)


@D("styracosaurus", k=1.0, dx=6)
def styracosaurus(p):
    """Styracosaurus: the 'spiked lizard' -- a long upright nose horn and a frill crowned with four to six long spikes
    radiating outward"""
    col, belly, frill = "#8a7050", "#dccca8", "#b8664a"
    p.shadow(130, 210)
    h, fd = ceratopsian(p, col, belly, [(.3, -.2), (.1, -.56), (-.22, -.78), (-.52, -.66), (-.58, -.3), (-.32, .06), (.2, .2)], frill,
                        HEADC)
    spk = [((-.06, -.68), (.04, -1.3)), ((-.2, -.76), (-.24, -1.42)), ((-.36, -.74), (-.6, -1.3)), ((-.5, -.66), (-.92, -1.02)), ((-.58, -.44), (-1.02, -.6))]
    for b, t in spk[::-1]:
        horn(p, [h.at(*b), h.at(*t)], 9, "#efe6cc")
    horn(p, [h.at(.66, -.3), h.at(.72, -.7), h.at(.78, -.96)], 12, "#efe6cc")
    h.eye(.36, -.18, 3.2)


@D("diabloceratops", k=1.0, dx=8)
def diabloceratops(p):
    """Diabloceratops: the 'devil-horned face' -- two long spikes sweeping up from the top of its frill, short horns over
    the eyes and a short nose horn"""
    col, belly, frill = "#7e6448", "#dccca8", "#8e3a2a"
    p.shadow(130, 210)
    h, fd = ceratopsian(p, col, belly, [(.3, -.2), (.1, -.56), (-.22, -.78), (-.52, -.66), (-.58, -.3), (-.32, .06), (.2, .2)], frill,
                        HEADC)
    horn(p, [h.at(-.22, -.76), h.at(-.16, -1.2), h.at(.04, -1.5)], 10, "#efe6cc")
    horn(p, [h.at(-.38, -.72), h.at(-.4, -1.16), h.at(-.22, -1.46)], 9, shade("#efe6cc", -.12))
    horn(p, [h.at(.4, -.32), h.at(.5, -.56)], 8, "#efe6cc")
    horn(p, [h.at(.7, -.28), h.at(.74, -.4)], 7, "#efe6cc")
    h.eye(.36, -.18, 3.2)


@D("protoceratops")
def protoceratops(p):
    """Protoceratops: a sheep-sized early horned dinosaur with no real horns -- a big head, a deep parrot beak, a broad
    frill flaring back from the skull, a stocky body and a tail tall from top to bottom"""
    col, belly, frill = "#a8885a", "#e8dcbc", "#b8784a"
    p.shadow(128, 210)
    J = [(10, 152, 0), (34, 146, 22), (66, 144, 40), (100, 146, 56), (134, 150, 54), (160, 160, 40), (176, 170, 30)]
    legs = [(88, 172, 96, 22, {}), (150, 178, 158, 18, {}), (100, 174, 110, 24, {}), (160, 180, 172, 20, {"knee": 4})]
    h, fd = ceratopsian(p, col, belly, [(.3, -.2), (.1, -.6), (-.3, -.92), (-.6, -.84), (-.5, -.3), (-.1, .1), (.3, .2)], frill,
                        [(0, -.3), (.35, -.4), (.6, -.36), (.8, -.24), (.94, -.06), (1.02, .18, 0), (.9, .16), (.84, .3), (.55, .34),
                         (.1, .34), (-.1, .1)], headL=58, rot=10, base=(176, 150), J=J, legs=legs, deep=1.3)
    h.shape([(.5, -.38), (.58, -.46, 0), (.66, -.36)], shade(col, -.1), width=2)
    h.eye(.36, -.16, 3.4)


# ---- thyreophorans --------------------------------------------------------------------------------------------------------------
@D("ankylosaurus", k=1.0, dx=8)
def ankylosaurus(p):
    """Ankylosaurus: a living tank -- low and very broad, its back covered in rows of bony plates and spikes, a small
    beaked head armoured with horns at the back corners, and a heavy bony club at the end of its tail"""
    col, belly, armour = "#7e7258", "#d4c8a8", "#b0a078"
    p.shadow(128, 220)
    J = [(30, 184, 0), (40, 182, 12), (70, 174, 30), (104, 166, 60), (142, 168, 60), (170, 178, 40), (184, 186, 26)]
    legs = [(94, 192, 98, 26, {}), (156, 196, 162, 22, {}), (106, 194, 114, 28, {}), (166, 198, 176, 24, {})]
    def m(d):
        for row, (dy, r) in enumerate([(-22, 5), (-8, 4.5), (6, 4)]):
            p.raw("".join('<ellipse cx="%d" cy="%d" rx="%s" ry="%s" fill="%s" stroke="%s" stroke-width="1.6"/>' %
                          (x, y + dy + (x - 120) ** 2 / 300, f(r * 1.3), f(r), armour, outline(armour)) for x, y in
                          [(54 + i * 14 + row * 7, 166) for i in range(10 - row)]))
    quadruped(p, col, belly, J, legs, marks=m)
    p.path(rsmooth([(32, 174), (10, 170), (4, 184), (12, 198), (32, 196), (40, 186)]), armour)
    spikes(p, [((76, 184), (56, 196), 10), ((100, 180), (82, 196), 10), ((130, 182), (114, 200), 10), ((150, 186), (140, 204), 9)], "#e4dcc0")
    h = Head(p, (180, 184), 34, 10, col, [(0, -.36), (.4, -.42), (.8, -.3), (1.02, 0, 0), (.9, .3), (.4, .4), (0, .34)])
    spikes(p, [(h.at(.08, -.3), h.at(-.2, -.5), 8), (h.at(.12, .26), h.at(-.12, .42), 8)], "#e4dcc0", width=2)
    h.eye(.4, -.12, 2.6)
    h.curve([(.4, .12), (.95, .1)], outline(col), 1.6)


@D("kentrosaurus", k=1.0, dx=13)
def kentrosaurus(p):
    """Kentrosaurus: a smaller African stegosaur -- narrow plates over the shoulders and neck, then pairs of long sharp
    spikes down the hips and tail, and a long spike jutting from each shoulder"""
    col, belly, plate = "#8a6a40", "#d8c8a4", "#c49a5a"
    p.shadow(128, 200)
    J = [(8, 146, 0), (40, 140, 12), (80, 130, 34), (114, 128, 52), (148, 146, 44), (176, 168, 26), (192, 180, 16)]
    legs = [(100, 154, 106, 24, {}), (160, 176, 164, 16, {}), (112, 158, 120, 26, {}), (170, 178, 176, 18, {})]
    def before():
        plates(p, [(150, 138, 22, 18, -14), (164, 152, 18, 14, -22), (176, 164, 14, 12, -28), (136, 128, 24, 18, -4), (120, 122, 22, 16, 6)], plate)
        spikes(p, [((100, 122), (86, 92), 9), ((80, 128), (62, 100), 8), ((58, 136), (36, 114), 7), ((40, 140), (16, 124), 6),
                   ((26, 143), (4, 134), 5)], "#ece2c6")
    quadruped(p, col, belly, J, legs, before=before,
              marks=lambda d: back_marks(p, J, shade(col, -.3), every=2, depth=.3, w=5, i0=2, i1=-2))
    spikes(p, [((160, 160), (128, 148), 10)], "#ece2c6")
    h = Head(p, (188, 176), 30, 14, col, [(0, -.2), (.5, -.24), (1, -.04, 0), (.9, .14), (.4, .22), (0, .18)])
    h.eye(.32, -.06, 2.6)


# ---- sauropods ------------------------------------------------------------------------------------------------------------------
@D("apatosaurus", k=0.97, dx=3)
def apatosaurus(p):
    """Apatosaurus: a massive, heavy-built diplodocid -- a deep, wide neck held out forward, a bulky body on thick column
    legs, a long tail tapering to a whip; a small head"""
    col, belly = "#7a6e5a", "#d4c8ae"
    p.shadow(124, 200)
    J = [(4, 128, 0), (30, 140, 8), (60, 146, 24), (94, 146, 52), (128, 148, 60), (156, 144, 44), (180, 126, 30), (204, 104, 20), (226, 90, 14)]
    legs = [(88, 168, 92, 26, {}), (144, 168, 150, 24, {}), (98, 170, 104, 28, {}), (152, 170, 162, 26, {})]
    quadruped(p, col, belly, J, legs, marks=lambda d: back_marks(p, J, shade(col, -.25), every=2, depth=.3, w=6, i0=4, i1=-4))
    h = Head(p, (222, 86), 26, 24, col, [(0, -.24), (.5, -.3), (1, -.06, 0), (.94, .2), (.4, .3), (-.04, .2)])
    h.eye(.34, -.1, 2.4)
    h.curve([(.4, .1), (.95, .06)], outline(col), 1.4)


@D("diplodocus", k=0.96, dx=3)
def diplodocus(p):
    """Diplodocus: a very long, slender sauropod -- the long neck held out nearly level, a long low head with peg teeth,
    and an extremely long whip-like tail; a row of small spines down the back"""
    col, belly = "#8a8068", "#d8cfb6"
    p.shadow(124, 190)
    J = [(0, 150, 0), (14, 144, 2), (34, 138, 4), (58, 138, 10), (80, 142, 24), (104, 148, 44), (134, 148, 46), (158, 140, 26), (184, 128, 15), (210, 116, 10), (234, 106, 8)]
    legs = [(100, 168, 104, 22, {}), (144, 166, 150, 20, {}), (110, 170, 116, 24, {}), (152, 168, 162, 22, {})]
    quadruped(p, col, belly, J, legs, before=lambda: osteoderms(p, J, shade(col, -.2), i0=4, i1=-6, h=5, w=6, line=False),
              marks=lambda d: back_marks(p, J, shade(col, -.22), every=2, depth=.28, w=5, i0=5, i1=-6))
    h = Head(p, (230, 102), 22, 28, col, [(0, -.24), (.5, -.26), (1, -.04, 0), (.94, .18), (.4, .26), (-.04, .18)])
    h.eye(.3, -.1, 2.2)


@D("mamenchisaurus", k=0.99, dx=3)
def mamenchisaurus(p):
    """Mamenchisaurus: the sauropod with the longest neck of all -- about half its whole length -- held up and forward
    in a long curve, a relatively short body and tail, a small head"""
    col, belly = "#86745c", "#d8ccb0"
    p.shadow(108, 160)
    J = [(6, 170, 0), (30, 166, 10), (58, 160, 32), (88, 156, 48), (116, 156, 44), (140, 140, 28), (168, 108, 18), (196, 74, 13), (226, 48, 10)]
    legs = [(76, 178, 80, 20, {}), (116, 178, 120, 18, {}), (84, 180, 90, 22, {}), (122, 180, 130, 20, {})]
    quadruped(p, col, belly, J, legs, marks=lambda d: back_marks(p, J, shade(col, -.25), every=2, depth=.28, w=5, i0=4, i1=-6))
    h = Head(p, (222, 44), 22, 20, col, [(0, -.24), (.5, -.3), (1, -.06, 0), (.94, .2), (.4, .3), (-.04, .2)])
    h.eye(.32, -.1, 2.2)


@D("amargasaurus", k=1.0, dx=12)
def amargasaurus(p):
    """Amargasaurus: a small sauropod with two parallel rows of very tall spines down its neck (perhaps sheathed in horn)
    and shorter ones along its back; a short neck held low"""
    col, belly, spine_c = "#7e7058", "#d8ccb0", "#e0d4b6"
    p.shadow(124, 200)
    J = [(6, 136, 0), (30, 144, 10), (58, 148, 30), (90, 146, 52), (122, 146, 54), (150, 138, 34), (178, 116, 20), (204, 96, 15)]
    legs = [(90, 168, 94, 24, {}), (144, 166, 150, 22, {}), (100, 170, 106, 26, {}), (152, 168, 162, 24, {})]
    A = _normals(spine_pts(J[2:], 4))
    S = [0]
    for q, r in zip(A, A[1:]): S.append(S[-1] + math.hypot(r[0] - q[0], r[1] - q[1]))
    def at(s_):                                                # the spine point at arc length s_
        i = min(max(i for i in range(len(S)) if S[i] <= s_), len(A) - 2)
        u = (s_ - S[i]) / ((S[i + 1] - S[i]) or 1)
        return tuple(A[i][j] + (A[i + 1][j] - A[i][j]) * u for j in range(5))
    s0 = next(S[i] for i in range(len(A)) if A[i][0] >= 144)  # the shoulders
    s1 = S[-1] - 7                                             # just behind the head
    P = [(at(s_), 12) for s_ in [S[0] + 18 + 12 * i for i in range(int((s0 - S[0] - 18) / 12))]]
    n = 7
    P += [(at(s0 + (s1 - s0) * i / (n - 1)), 18 + 40 * math.sin(math.pi * (.12 + .76 * i / (n - 1)))) for i in range(n)]
    def row(k, c):
        fl = []
        for (x, y, w, nx, ny), L in P:
            b = (x + k + nx * w * .35, y - k * .4 + ny * w * .35)
            fl.append((b, (b[0] - L * .28, b[1] - L)))
        feathers(p, fl, 4.4, c, 1.5, round_=.2)
    quadruped(p, col, belly, J, legs, before=lambda: row(3, shade(spine_c, -.3)))
    row(0, spine_c)
    h = Head(p, (200, 92), 26, 26, col, [(0, -.24), (.5, -.3), (1, -.06, 0), (.94, .2), (.4, .3), (-.04, .2)])
    h.eye(.32, -.1, 2.4)


@D("quetzalcoatlus")
def quetzalcoatlus(p):
    """Quetzalcoatlus: a giant azhdarchid pterosaur as tall as a giraffe, stalking on all fours on the ground -- long,
    slender, near-upright forelimbs on small three-fingered hands, the wing folded into a narrow strip along the arm with
    the long wing finger folded back and up; shorter sturdy hind legs; a long stiff neck and a huge toothless beak"""
    col, wing, skin = "#ddd5c5", "#7a6a5c", "#b8ac9a"
    p.shadow(122, 130)
    def forelimb(dx, c, wc):
        sh, el, wr, hd = (136 + dx, 112), (128 + dx, 146), (140 + dx, 200), (144 + dx, 226)
        tip = (wr[0] - 56, wr[1] - 96)                      # the folded wing finger: up and back ~30 deg off vertical
        if dx == 0:                                         # the far wing is hidden behind the body and near wing
            p.path("M%d,%d L%d,%d L%d,%d Q%d,%d %d,%dZ" % (wr[0], wr[1], el[0] - 2, el[1] + 4, tip[0], tip[1],
                                                           (wr[0] + tip[0]) / 2 - 2, (wr[1] + tip[1]) / 2 + 6, wr[0], wr[1]), wc, True, 2)
            p.stroke("M%d,%d L%d,%d" % (wr[0], wr[1], tip[0], tip[1]), outline(wc), 3)
        p.path(chain_d_pts([(sh[0], sh[1], 11), (el[0], el[1], 8), (wr[0], wr[1], 6), (hd[0], hd[1], 5)]), c)
        for a in (-10, 10, 30):
            r = math.radians(a)
            p.stroke("M%d,%d l%d,%d" % (hd[0], hd[1], 7 * math.cos(r), 4 + 4 * math.sin(r)), outline(c), 2.4)
    forelimb(-8, shade(col, -.25), shade(wing, -.2))
    for x, c in ((92, shade(col, -.25)), (102, col)):
        p.path(chain_d_pts([(x, 168, 15), (x - 3, 198, 11), (x, 226, 10)]), c)
        toes(p, x, c, 3, 9, 4, "plain")
    J = [(80, 176, 0), (90, 170, 16), (110, 150, 28), (132, 120, 22), (146, 90, 13), (158, 60, 11), (166, 42, 10)]
    p.path(spine_d(J), col)
    forelimb(0, col, wing)
    h = Head(p, (164, 36), 96, 64, col, [(-.14, -.1), (.04, -.12), (.18, -.1), (1, .02, 0), (.18, .1), (0, .1)])
    h.shape([(-.06, -.11), (.1, -.24, 0), (.18, -.1)], "#c04a2a", width=2)
    h.curve([(.2, .02), (.95, .02)], outline(col), 1.4)
    h.eye(.06, -.03, 2.6)


@D("rhamphorhynchus", k=1.0, dx=16)
def rhamphorhynchus(p):
    """Rhamphorhynchus: a small long-tailed pterosaur of the Jurassic seas (seen from above as it flies) -- a long beak
    with forward-pointing teeth for fish, narrow wings, and a long stiff tail ending in a diamond-shaped vane"""
    col, wing = "#a07850", "#7a5a40"
    p.stroke("M100,128 L22,128", outline(col), 4.5); p.stroke("M100,128 L22,128", col, 2.2)
    p.path(rsmooth([(26, 128), (14, 116), (2, 128, 0), (14, 140)]), "#b0402a", width=2.2)
    pterosaur_top(p, col, wing, tip=(70, 16), wrist=(116, 64), back=(108, 92), shoulder=(142, 120), hip=(112, 124))
    p.path(rsmooth([(98, 128), (110, 120), (146, 118), (162, 124), (166, 128), (162, 132), (146, 138), (110, 136)]), col)
    h = Head(p, (164, 122), 58, 2, col, [(0, -.14), (.3, -.1), (1, .02, 0), (.3, .12), (0, .14)])
    h.teeth(.36, .94, .03, 6, h=4)
    h.eye(.14, -.04, 2.6)


@D("deinosuchus", k=0.96, dx=0)
def deinosuchus(p):
    """Deinosuchus: a giant alligator relative of the Late Cretaceous, big enough to prey on dinosaurs -- a long broad
    snout, a heavily armoured back of bony scutes, sprawling legs, a long deep swimming tail"""
    col, belly, scute = "#5a6248", "#c8c09a", "#3e4630"
    p.shadow(128, 230)
    J = [(6, 196, 0), (36, 194, 14), (70, 190, 26), (104, 184, 38), (138, 184, 40), (164, 188, 32), (180, 190, 26)]
    legs = [(98, 196, 86, 18, {"out": 0}), (150, 198, 158, 16, {"out": 0}), (108, 198, 90, 20, {}), (156, 200, 166, 18, {})]
    quadruped(p, col, belly, J, legs, kind="sprawl", before=lambda: osteoderms(p, J, scute, i0=1, i1=-2, h=6, w=7),
              marks=lambda d: scale_marks(p, [(x, y) for x in range(60, 170, 14) for y in (180, 190)], shade(col, -.25)))
    h = Head(p, (172, 186), 76, 2, col, [(0, -.12), (.25, -.14), (.6, -.08), (.95, -.08), (1.02, .02, 0), (.95, .1), (.4, .12), (0, .14)])
    mouth(h, col, u0=.05, v=.03, teeth=10, tu0=.12)
    h.shape([(.1, -.12), (.18, -.2), (.26, -.12)], col, width=2)
    h.eye(.18, -.13, 2.8, iris="#5a4a1a")
    h.nostril(.96, -.06)


@D("desmatosuchus", k=1.0, dx=6)
def desmatosuchus(p):
    """Desmatosuchus: an aetosaur, a Triassic plant-eating cousin of crocodiles -- a low, wide body boxed in bony plates,
    long curved spikes jutting from its shoulders, and a small shovel-like snout"""
    col, belly, plate = "#a08460", "#d8c8a4", "#c8ac80"
    p.shadow(128, 220)
    J = [(8, 186, 0), (40, 180, 14), (76, 172, 30), (112, 166, 44), (146, 168, 42), (170, 176, 28), (184, 182, 20)]
    legs = [(96, 186, 98, 18, {}), (146, 188, 152, 16, {}), (106, 188, 110, 20, {}), (152, 190, 162, 18, {})]
    quadruped(p, col, belly, J, legs, kind="pillar",
              marks=lambda d: [p.stroke(" ".join("M%d,150 L%d,200" % (x, x - 4) for x in range(40, 180, 12)), shade(col, -.28), 1.8),
                               p.stroke("M30,170 Q110,150 180,170", shade(col, -.28), 1.8)])
    spikes(p, [((140, 160), (108, 132), 10), ((156, 164), (124, 122), 12), ((164, 170), (140, 140), 9), ((126, 158), (104, 150), 7)], "#ece2c6")
    h = Head(p, (180, 178), 34, 10, col, [(0, -.24), (.5, -.22), (.9, -.12), (1.04, .04, 0), (.9, .16), (.4, .22), (0, .2)])
    h.eye(.3, -.08, 2.6)


@D("dimetrodon", k=1.0, dx=8)
def dimetrodon(p):
    """Dimetrodon: not a dinosaur but a sail-backed synapsid (nearer mammals than reptiles), long before the dinosaurs --
    a tall sail on long spines, a big head with teeth of different sizes, sprawling legs"""
    col, belly, sail_c = "#8a6a4a", "#d8c4a0", "#c0603a"
    p.shadow(128, 220)
    J = [(6, 198, 0), (40, 192, 10), (76, 182, 22), (110, 176, 34), (144, 178, 34), (170, 182, 24), (184, 178, 22)]
    legs = [(98, 188, 88, 16, {"out": 0}), (150, 190, 158, 15, {"out": 0}), (108, 190, 92, 18, {}), (156, 192, 168, 16, {})]
    bases = [(64, 180), (80, 174), (96, 170), (112, 168), (128, 168), (144, 170), (160, 174), (172, 178)]
    tips = [(62, 160), (76, 118), (92, 82), (110, 66), (126, 70), (142, 94), (158, 130), (172, 164)]
    quadruped(p, col, belly, J, legs, kind="sprawl", before=lambda: sail(p, bases, tips, sail_c),
              marks=lambda d: back_marks(p, J, shade(col, -.3), every=2, depth=.4, w=5, i0=2, i1=-2))
    h = Head(p, (176, 166), 44, 6, col, [(0, -.24), (.4, -.32), (.8, -.24), (1.02, .02, 0), (.94, .2), (.5, .28), (0, .3)])
    mouth(h, col, u0=.1, v=.08, teeth=6, tu0=.3)
    h.eye(.34, -.12, 3)


@D("edaphosaurus", k=1.0, dx=8)
def edaphosaurus(p):
    """Edaphosaurus: a plant-eating sail-backed synapsid -- its sail spines studded with little crossbars, a small head
    on a bulky barrel body, sprawling legs"""
    col, belly, sail_c = "#7a7056", "#d4c8a8", "#a89060"
    p.shadow(128, 220)
    J = [(6, 196, 0), (40, 190, 12), (76, 180, 30), (110, 172, 46), (144, 174, 44), (166, 180, 30), (180, 182, 22)]
    legs = [(98, 190, 88, 18, {"out": 0}), (150, 192, 158, 16, {"out": 0}), (108, 192, 92, 20, {}), (156, 194, 168, 18, {})]
    bases = [(60, 176), (76, 168), (92, 162), (108, 158), (124, 158), (140, 162), (156, 168)]
    tips = [(58, 150), (72, 112), (88, 86), (106, 74), (124, 80), (140, 106), (154, 150)]
    quadruped(p, col, belly, J, legs, kind="sprawl", before=lambda: sail(p, bases, tips, sail_c, cross=True))
    h = Head(p, (176, 172), 28, 8, col, [(0, -.26), (.5, -.3), (1.02, .0, 0), (.9, .22), (.4, .3), (0, .28)])
    h.eye(.4, -.1, 2.6)
    h.curve([(.4, .1), (.95, .06)], outline(col), 1.4)


@D("estemmenosuchus")
def estemmenosuchus(p):
    """Estemmenosuchus: a large Permian therapsid (a forerunner of mammals) -- a bulky body on fairly upright legs and a big
    head bristling with bony branching horns on its brows and cheeks"""
    col, belly, hornc = "#8a6e56", "#d8c6aa", "#c8b090"
    p.shadow(126, 210)
    J = [(20, 168, 0), (40, 166, 14), (72, 156, 46), (110, 148, 66), (146, 152, 60), (168, 160, 42), (182, 160, 34)]
    legs = [(84, 176, 88, 26, {}), (148, 178, 156, 24, {}), (96, 178, 104, 28, {}), (156, 180, 168, 26, {})]
    quadruped(p, col, belly, J, legs, marks=lambda d: blotch_marks(p, [(70, 150), (104, 142), (136, 146), (90, 160)], shade(col, -.2), r=8, seed=7))
    h = Head(p, (176, 150), 56, 8, col, [(0, -.3), (.4, -.36), (.8, -.24), (1.02, .02, 0), (.94, .24), (.5, .34), (0, .34), (-.08, .1)])
    for b, ts in [((.3, -.34), [(.2, -.7), (.42, -.86)]), ((.12, .2), [(-.16, .4), (-.06, .6)])]:
        for t in ts:
            horn(p, [h.at(*b), h.at((b[0] + t[0]) / 2, (b[1] + t[1]) / 2 - .05), h.at(*t)], 9, hornc)
    horn(p, [h.at(.62, -.3), h.at(.66, -.48)], 8, hornc)
    mouth(h, col, u0=.2, v=.1, teeth=4, tu0=.7)
    h.eye(.4, -.14, 3)


@D("postosuchus", k=1.0, dx=10)
def postosuchus(p):
    """Postosuchus: a Triassic rauisuchian, a top predator from the crocodile line -- a big, deep, sharp-toothed head, a
    back lined with bony scutes, and legs held straight under the body"""
    col, belly, scute = "#8a5e40", "#d8c0a0", "#5e3e2a"
    p.shadow(128, 210)
    J = [(6, 156, 0), (40, 152, 12), (76, 150, 26), (110, 150, 42), (142, 152, 42), (166, 150, 30), (182, 140, 24)]
    legs = [(98, 164, 104, 24, {"knee": -4}), (150, 166, 156, 16, {}), (108, 166, 118, 26, {"knee": -4}), (158, 168, 166, 18, {})]
    quadruped(p, col, belly, J, legs, before=lambda: osteoderms(p, J, scute, i0=2, i1=-2, h=5, w=7),
              marks=lambda d: back_marks(p, J, shade(col, -.28), every=2, depth=.4, w=5, i0=2, i1=-2))
    h = Head(p, (176, 128), 56, 14, col, DEEP)
    mouth(h, col, teeth=7)
    h.eye(.36, -.12, 3, iris="#4a3010")
    h.nostril(.9, -.05)


def chain_d_pts(J):
    from quadlib import chain_d
    return chain_d(J)
