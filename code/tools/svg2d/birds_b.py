"""birds_b.py -- the 2D birds, second batch (grey parrot .. pheasant), drawn on birdlib's anatomy (+ birdlib2's owl
faces, pouches, casques, trains and the registering wrapper). Side view facing right, standing on GROUND, perching on
a short branch or riding the water; posture by kind -- the upright raptor and owl, the level wader and gull, the
crouched gamebird; the field marks (bill shape and colour, eye ring, wing bars, crest, tail shape) big and true."""
import math
from core import GROUND, shade, mix, outline
from birdlib import (BF, LF, body, wing, spread_wing, tail, streamer, leg, legs, beak, nostril, eye, crest, comb, wattle,
                     mark, shp, line, strand, tube, bars, vbars, spots, scales, streaks, vermic, branch, water, pool, rock, ell,
                     lerp)
from quadlib import rsmooth
from birdlib2 import plume, wing_d, test, scales2, streaks2, dots2, bird, facial_disc, owl_eye, tufts, pouch, casque, fan_crest, eyespots, dots, grid_pts, hair

G = GROUND
BLK = "#18181a"
WHITE = "#f6f6f2"


# ==== parrots ====================================================================================================================
@bird("grey-parrot", "Grey parrot")
def grey_parrot(p):
    """the African grey on a branch: ash-grey, every feather edged paler (scalloped head and breast), the pale rump,
    the bare white face round the pale yellow eye, the black hooked bill, the short square scarlet tail"""
    grey, pale, red = "#8e9298", "#c4c8cc", "#d8262a"
    branch(p, [(6, 190), (130, 184), (250, 178)], 14, leaves=[((70, 190), (44, 216), 14)])
    F = BF(124, 128, 50, 34, 62)
    tail(p, F(-.88, 0), 108, 44, 26, red, "square", lines=1)
    legs(p, F(-.1, .6), (130, 172), (136, 184), "#5a5a60", 5, toes="zygo", toe=13, by=184, dx=8)
    b = body(p, F, (156, 64, 27, 25), grey, nw=(50, 44))
    ok = test(b.ds, [wing_d(F(.55, -.6), F(-1.15, -.35), 40)])
    with b.clip():
        mark(p, [(60, 150), (100, 150), (110, 190), (60, 190)], pale)
        scales2(p, (110, 40, 200, 150), pale, ok, r=5, w=1.6)
    wing(p, F(.55, -.6), F(-1.15, -.35), 40, shade(grey, -.08), prim=shade(grey, -.3), edges=True, lines=2, scallop=True)
    shp(p, [(160, 48), (178, 46), (186, 58), (182, 72), (168, 74), (158, 64)], "#f2f0ea", 2)
    eye(p, 172, 60, 3.6, iris="#f2ecb0", pupil="#151210")
    beak(p, (180, 66), 26, 22, 20, "#1e1e20", "parrot")


# ==== gamebirds ==================================================================================================================
@bird("guineafowl", "Helmeted guineafowl")
def guineafowl(p):
    """on the ground, hunched: the round slate-black body densely pearl-spotted white, the short drooping tail, the
    small bare blue head on its thin neck with the bony horn helmet and the red-tipped wattles, grey legs"""
    slate, blue, red, horn = "#3a3c48", "#6a9ad0", "#d02a2a", "#c89a5a"
    p.shadow(124, 150)
    F = BF(118, 164, 64, 44, 4)
    tail(p, F(-.9, -.1), 160, 30, 34, slate, "round", lines=0)
    legs(p, F(.15, .6), (132, 206), (140, 230), "#4a4a52", 6, toes="perch", toe=16, dx=14)
    b = body(p, F, (198, 98, 12, 12), slate, neck=[F(.78, -.5), (186, 124), (194, 104)], nw=(30, 12), profile="round")
    ok = test(b.ds[:1], [wing_d(F(.55, -.7), F(-.9, -.45), 50, "round")])
    with b.clip():
        mark(p, [(180, 80), (220, 80), (220, 114), (196, 116), (188, 126), (178, 110)], blue)
        dots2(p, (44, 112, 200, 214), 8.5, 1.8, WHITE, lambda x, y: ok(x, y) or (x > 168 and 126 < y < 140))
    w = wing(p, F(.55, -.7), F(-.9, -.45), 50, slate, shape="round", edges=False)
    dots2(p, w.box, 8.5, 1.8, WHITE, test([w.d], margin=2))
    shp(p, [(190, 90), (196, 74, 0), (204, 90)], horn, 2.2)
    shp(p, [(204, 104), (210, 104), (210, 118), (204, 120)], red, 1.8)
    eye(p, 200, 96, 2.6)
    beak(p, (208, 100), 16, 13, 10, "#c8a070", "chicken")


# ==== seabirds ===================================================================================================================
@bird("gull", "Herring gull")
def gull(p):
    """standing on the shore: white, the pale grey mantle and folded wings, the black wingtips with white spots
    crossing over the white tail, the stout yellow bill with the red spot near the tip of the lower mandible, the
    pale eye in an orange ring, pink legs and webbed feet"""
    grey, yel = "#b4bcc6", "#f2d03a"
    p.shadow(124, 140)
    F = BF(118, 150, 64, 32, 10)
    tail(p, F(-.9, -.1), 182, 28, 18, WHITE, "round", lines=0)
    legs(p, F(.12, .6), (130, 198), (136, 230), "#eaa8a0", 5, toes="web", toe=20, dx=14)
    body(p, F, (190, 92, 21, 19), WHITE, nw=(38, 30), profile="boat")
    w = wing(p, F(.62, -.75), F(-1.45, -.15), 40, grey, prim=BLK, prim_from=.68, edges=False)
    with w.clip():
        dots(p, [w.W(.86, .3), w.W(.95, .18)], 3, WHITE)
        line(p, [w.W(.12, .92), w.W(.6, .62)], WHITE, 3)
    p.path(w.d, "none", line=outline(grey))
    eye(p, 196, 86, 3.4, iris="#f0eccc", pupil="#151210", ring="#f08a2a", ring_w=1.4)
    T = beak(p, (206, 94), 8, 34, 14, yel, "seabird")
    p.circle(*T(29, 6), 3.2, "#e03020", line=False)


# ==== raptors ====================================================================================================================
@bird("haasts-eagle", "Haast's eagle", note="extinct (about 1400): a reconstruction after the golden eagle, its kin",
      dx=-4)
def haasts_eagle(p):
    """New Zealand's giant moa-hunting eagle on a rock, as reconstructed: a heavy dark-brown eagle with the tawny
    streaked crown and nape, the shortish broad wings and longish tail, the huge deep yellow-horn bill and the
    tiger-sized yellow feet with their great black talons"""
    brown, tawny, yel = "#3e2a1c", "#b0783a", "#e8b838"
    rock(p, 40, 238, 196)
    F = BF(118, 132, 70, 46, 56)
    tail(p, F(-.85, .05), 106, 62, 34, shade(brown, -.1), "round", lines=2)
    legs(p, F(-.2, .45), (130, 182), (140, 196), yel, 10, toes="talon", toe=22, by=196, thigh=shade(brown, .08),
                  thigh_w=34, dx=18)
    b = body(p, F, (170, 58, 28, 24, 8), brown, nw=(56, 46))
    ok = test(b.ds, [wing_d(F(.6, -.55), F(-1.1, -.35), 58)])
    with b.clip():
        mark(p, [(120, 26), (200, 30), (198, 56), (176, 62), (156, 90), (134, 96)], tawny)
        streaks2(p, (128, 32, 196, 100), shade(brown, -.1), ok, L=8, w=1.6, gap=8)
        streaks2(p, (150, 110, 200, 170), shade(brown, .2), ok, L=9, w=1.6, gap=10)
    wing(p, F(.6, -.55), F(-1.1, -.35), 58, shade(brown, .06), prim=shade(brown, -.25), cov=shade(brown, .18), cov_to=.4)
    eye(p, 182, 52, 4.4, iris="#e8c860", pupil="#151210")
    line(p, [(170, 44), (182, 42), (194, 48)], outline(brown), 3)
    beak(p, (192, 62), 12, 40, 30, "#e2c060", "hook", cere=yel, cere_to=.25)


@bird("harpy-eagle", "Harpy eagle")
def harpy_eagle(p):
    """perched upright: the pale grey head with its split crest raised, the slate-black chest band, back and wings,
    the white belly, white thighs barred black, the long grey tail barred black, the black hooked bill and the huge
    yellow feet"""
    grey, slate, yel = "#a8a8ac", "#2a2c32", "#f0c030"
    branch(p, [(8, 206), (130, 200), (250, 194)], 16, twig=[(60, 204), (40, 222)])
    F = BF(118, 132, 62, 42, 64)
    d, T = tail(p, F(-.85, .05), 104, 74, 30, "#8a8a90", "square", lines=0)
    with p.clip(d):
        for k in (.3, .62, .94): line(p, [T(k, -.6), T(k, .6)], BLK, 7)
    p.path(d, "none", line=outline("#8a8a90"))
    legs(p, F(-.2, .45), (130, 180), (138, 198), yel, 9, toes="talon", toe=20, by=198, thigh=WHITE, thigh_w=30, dx=16)
    with p.clip(ell(130, 166, 18, 18)):
        bars(p, (100, 150, 160, 190), BLK, gap=5, w=1.6, slant=4)
    b = body(p, F, (158, 60, 28, 26), WHITE, nw=(56, 48))
    with b.clip():
        mark(p, [(100, 20), (200, 20), (200, 74), (170, 82), (130, 90)], grey)
        mark(p, [(100, 74), (156, 76), (190, 84), (200, 112), (160, 116), (110, 124)], slate)
    wing(p, F(.5, -.85), F(-1.2, -.55), 44, slate, prim=shade(slate, -.2), edges=True, lines=2)
    for t in ((108, 22), (114, 12), (124, 8), (134, 10)):
        p.leaf((146, 46), t, 8, "#4a4a50", round_=.3, width=2)
    eye(p, 170, 56, 4.2, iris="#3a2a20")
    line(p, [(160, 48), (172, 46), (182, 52)], shade(grey, -.4), 2.6)
    beak(p, (182, 64), 14, 28, 22, "#26262a", "hook")


@bird("harrier", "Hen harrier", dx=14)
def harrier(p):
    """the grey male on a tussock: a slim long-winged, long-tailed hawk -- pale ash-grey above and on the hood, white
    belly, the black wingtips, the white rump over the long grey tail, the owlish face, the yellow eye, long thin
    yellow legs"""
    grey, yel = "#b6bcc4", "#f0c830"
    shp(p, [(70, G + 2, 0), (84, 210), (110, 204), (150, 206), (172, 214), (186, G + 2, 0)], "#8a8a52", 2.4)
    for x in range(84, 176, 12):
        line(p, [(x, 214), (x + 4, 200), (x + 10, 192)], "#6a6a3a", 1.6)
    F = BF(112, 134, 56, 26, 40)
    d, T = tail(p, F(-.88, .0), 172, 80, 15, grey, "square", lines=0)
    with p.clip(d):
        for k in (.5, .66, .82, .96): line(p, [T(k, -.6), T(k, .6)], shade(grey, -.18), 2)
    p.path(d, "none", line=outline(grey))
    legs(p, F(.1, .6), (126, 176), (130, 206), yel, 4.5, toes="talon", toe=12, by=206, thigh=WHITE, thigh_w=18, dx=10)
    b = body(p, F, (160, 80, 20, 19), WHITE, nw=(36, 32))
    with b.clip():
        mark(p, [(60, 80), (130, 60), (150, 56), (190, 60), (190, 96), (176, 112), (156, 120), (130, 120), (80, 140)], grey)
    wing(p, F(.62, -.6), F(-1.55, -.15), 38, grey, prim=BLK, prim_from=.62, edges=False, shape="long")
    shp(p, [F(-.72, -.62), F(-.9, -.66), F(-1.06, -.42), F(-1.02, -.1), F(-.86, -.26)], WHITE, 2)
    line(p, [(154, 70), (148, 84), (156, 98)], shade(grey, -.25), 2)
    eye(p, 168, 76, 3.6, iris="#f2d040", pupil="#151210")
    beak(p, (176, 84), 18, 16, 13, "#2a2a30", "hook", cere=yel, cere_to=.3)


# ==== finches ====================================================================================================================
@bird("hawfinch", "Hawfinch")
def hawfinch(p):
    """on a twig: chunky and big-headed, the huge steel-blue cone of a bill, the orange-brown head, the grey collar,
    the black bib and lores, the warm brown back, black wings with the broad white shoulder patch, pinkish-buff
    below, the short tail tipped white"""
    tan, buff, grey, brown = "#c27a42", "#dcb8a0", "#9a9aa2", "#7a4a2c"
    branch(p, [(6, 186), (130, 182), (250, 176)], 14, leaves=[((60, 186), (36, 212), 14)])
    F = BF(118, 130, 52, 38, 26)
    tail(p, F(-.88, -.05), 160, 44, 22, brown, "notch", lines=1, tip=WHITE, tip_w=.28)
    legs(p, F(.15, .6), (126, 172), (132, 182), "#c8a090", 4.5, toes="perch", toe=12, by=182, dx=8)
    b = body(p, F, (166, 84, 30, 28), buff, nw=(66, 58), profile="plump")
    with b.clip():
        mark(p, [(40, 120), (100, 90), (140, 92), (120, 116), (80, 150)], brown)
        mark(p, [(120, 50), (200, 50), (200, 110), (176, 106), (150, 104), (130, 96)], tan)
        mark(p, [(120, 92), (146, 94), (150, 106), (130, 114)], grey)
        mark(p, [(178, 96), (198, 92), (198, 110), (184, 112)], BLK)
        line(p, [(184, 82), (198, 86)], BLK, 3)
    wing(p, F(.55, -.6), F(-1.05, -.3), 40, BLK, cov=WHITE, cov_to=.38, prim="#1e2a4a", edges=False)
    eye(p, 178, 80, 3.4)
    beak(p, (190, 88), 10, 26, 28, "#6a7a96", "cone", lo="#8a9ab4")


# ==== waders =====================================================================================================================
@bird("heron", "Grey heron")
def heron(p):
    """standing tall and watchful: the big deep grey body held up at a slant on long yellowish legs, the long grey wings
    folded over it, black at the bend and along the flank; the thick neck drawn into its S, white in front with a line
    of black streaks; the white head, the black stripe from the eye back into the long nape plumes; shaggy pale plumes
    hanging off the lower breast; the heavy yellow dagger of a bill"""
    grey, yel, pale = "#98a2ac", "#e8b838", "#e4e6e8"
    p.shadow(118, 110)
    F = BF(98, 128, 66, 38, 46)
    tail(p, F(-.95, 0), 136, 24, 24, grey, "round", lines=0)
    legs(p, F(-.05, .65), (118, 190), (122, 230), "#d8b050", 5.5, toes="wader", toe=22, dx=14)
    b = body(p, F, (178, 32, 15, 12), WHITE, neck=[F(.85, -.3), (150, 72), (146, 52), (166, 36)], nw=(36, 26, 21, 19))
    with b.clip():
        p.path(b.ds[0], grey, line=False)
        mark(p, [(120, 60), (136, 54), (140, 74), (132, 90), (118, 84)], shade(grey, .12))
        mark(p, [(166, 22), (196, 26), (194, 32), (172, 32), (158, 40)], BLK)
        for k in range(6):
            y = 44 + k * 8
            line(p, [(158 - k * 1.2 + (6 if k < 2 else 0), y), (157 - k * 1.2 + (6 if k < 2 else 0), y + 5)], BLK, 2.4)
        line(p, [F(.75, .55), F(-.2, .95)], BLK, 7)
    strand(p, [(166, 30), (140, 28), (118, 36)], (5, 3, 0), BLK, tip=True)
    for k in range(5):
        x = 130 + k * 5
        p.leaf((x, 92 + k * 2), (x - 4 + k, 128 + k * 3), 7, pale, round_=.3, width=1.6)
    w = wing(p, F(.75, -.6), F(-1.3, -.15), 46, grey, prim="#3a4048", prim_from=.7, edges=True, lines=2)
    with w.clip(): line(p, [w.W(-.04, .25), w.W(.02, .55), w.W(.1, .85)], BLK, 8)
    p.path(w.d, "none", line=outline(grey))
    eye(p, 182, 30, 3.2, iris="#f0d040", pupil="#151210")
    beak(p, (190, 34), 10, 52, 16, yel, "dagger")


@bird("hoatzin", "Hoatzin")
def hoatzin(p):
    """on a branch over the water: a pheasant-sized bird with the spiky rufous crest, the bare blue face and red eye,
    the bronze-brown back streaked buff, the buff throat and breast, the chestnut belly and wing, the long dark tail
    tipped buff"""
    brown, buff, chest, blue = "#5a3e2a", "#e6c48e", "#a8462a", "#3a7ac8"
    branch(p, [(6, 186), (130, 180), (250, 172)], 14, leaves=[((200, 176), (226, 200), 14)])
    F = BF(118, 132, 56, 32, 36)
    tail(p, F(-.88, 0), 122, 84, 30, shade(brown, -.1), "round", lines=2, tip=buff, tip_w=.2)
    legs(p, F(.1, .6), (124, 168), (130, 180), "#4a4040", 5, toes="perch", toe=12, by=180, dx=8)
    b = body(p, F, (170, 84, 18, 16), buff, nw=(30, 26))
    with b.clip():
        mark(p, [(40, 110), (120, 76), (156, 70), (170, 66), (150, 96), (120, 120), (80, 150)], brown)
        mark(p, [(100, 150), (150, 140), (160, 170), (110, 180)], chest)
    crest(p, (162, 72), [(142, 40), (150, 36), (160, 38), (170, 44)], 6, chest)
    w = wing(p, F(.6, -.55), F(-1.2, -.25), 38, brown, prim=chest, prim_from=.6, edges=False)
    with w.clip():
        for k in range(4): line(p, [w.W(.1 + k * .12, .25), w.W(.2 + k * .12, .45)], buff, 1.8)
    p.path(w.d, "none", line=outline(brown))
    p.blob(176, 82, 7, 6, blue, width=1.6)
    eye(p, 177, 82, 3, iris="#c82020", pupil="#151210")
    beak(p, (186, 88), 12, 14, 11, "#5a5450", "chicken")


@bird("hoopoe", "Hoopoe")
def hoopoe(p):
    """on the ground, the crest fanned: pinkish-cinnamon head, breast and back, the long fan crest tipped black, the
    wings and tail boldly barred black and white, the white rump, the long thin down-curved bill"""
    pink = "#dca078"
    p.shadow(124, 130)
    F = BF(118, 158, 56, 30, 18)
    d, T = tail(p, F(-.9, -.1), 186, 54, 24, BLK, "square", lines=0)
    with p.clip(d): line(p, [T(.55, -.6), T(.62, .6)], WHITE, 6)
    p.path(d, "none", line=outline(BLK))
    legs(p, F(.1, .6), (124, 204), (132, 230), "#4a4448", 4.5, toes="perch", toe=14, dx=12)
    fan_crest(p, (172, 108), 7, 40, 200, 292, pink, tip=BLK, w=11)
    b = body(p, F, (182, 116, 18, 16), pink, nw=(34, 28))
    with b.clip(): mark(p, [(50, 150), (66, 140), (72, 170), (54, 176)], WHITE)
    w = wing(p, F(.55, -.6), F(-1.2, -.3), 40, BLK, edges=False)
    with w.clip():
        for k in range(5):
            u = .12 + k * .17
            mark(p, [w.W(u, -.2), w.W(u + .07, -.2), w.W(u + .07, 1.2), w.W(u, 1.2)], WHITE)
    p.path(w.d, "none", line=outline(BLK))
    eye(p, 188, 112, 3)
    beak(p, (198, 118), 14, 40, 8, "#2a2a2a", "decurved", curve=.12)


@bird("hornbill", "Great hornbill", dx=2)
def hornbill(p):
    """on a branch: black with the white neck and belly, the white wing bar, the white tail with its black band; the
    huge down-curved yellow bill reddish at the base and the broad flat-topped yellow casque over it, the red eye"""
    yel, red = "#f2c83a", "#d8642a"
    branch(p, [(6, 196), (130, 190), (250, 184)], 16)
    F = BF(104, 140, 58, 32, 32)
    d, T = tail(p, F(-.88, 0), 128, 80, 30, WHITE, "round", lines=0)
    with p.clip(d): mark(p, [T(.4, -1), T(.62, -1), T(.62, 1), T(.4, 1)], BLK)
    p.path(d, "none", line=outline(WHITE))
    legs(p, F(.1, .6), (110, 178), (116, 190), "#4a4a4e", 6, toes="perch", toe=14, by=190, dx=10)
    b = body(p, F, (150, 84, 20, 18), mix(WHITE, yel, .25), nw=(40, 34))
    with b.clip():
        mark(p, [(40, 140), (90, 110), (130, 104), (140, 140), (100, 180), (40, 180)], BLK)
        mark(p, [(110, 150), (160, 140), (160, 190), (110, 190)], WHITE)
        mark(p, [(130, 60), (170, 64), (168, 78), (150, 80)], BLK)
    w = wing(p, F(.6, -.55), F(-1.2, -.25), 40, BLK, bars=[(.05, .9, .5, .16, WHITE)], prim=BLK, edges=False)
    T = beak(p, (160, 84), 18, 80, 28, yel, "dagger", curve=.14, cere=red, cere_to=.2)
    top = T.P([(-.08, -.46), (.12, -.42), (.28, -.36), (.42, -.28), (.52, -.22)])
    lift = (13, 16, 14, 15)
    up = [(x, y - h) for (x, y), h in zip(top[:4], lift)]
    (fx, fy) = top[4]
    casque(p, up + [(fx + 10, fy - 26, 0), (fx + 3, fy - 13, 0), (fx + 9, fy - 6, 0), (fx, fy + 2)]
           + [(x, y + 2) for x, y in reversed(top[:4])], yel)
    line(p, [up[0], up[2], (fx + 4, fy - 15)], "#c89a2a", 1.6)
    eye(p, 156, 78, 3.2, iris="#d82a2a", pupil="#151210")


@bird("hammerkop", "Hammerkop")
def hammerkop(p):
    """standing at the water's edge: dull umber-brown all over, the head a hammer -- the thick crest sticking straight
    back balancing the flat, slightly hooked black bill in front; short black legs"""
    brown = "#7e5e40"
    p.shadow(122, 120)
    F = BF(112, 150, 56, 34, 22)
    tail(p, F(-.9, -.05), 186, 40, 24, shade(brown, -.08), "square", lines=1)
    legs(p, F(.1, .6), (122, 196), (128, 230), "#2a2624", 5.5, toes="wader", toe=18, dx=12)
    crest_d = rsmooth([(194, 78), (156, 82), (126, 94, 0), (156, 106), (184, 110)], t=.7)
    b = body(p, F, (184, 96, 19, 17), brown, nw=(40, 30), extra=[crest_d])
    with b.clip():
        line(p, [(132, 88), (160, 90)], shade(brown, -.25), 1.6)
    wing(p, F(.6, -.55), F(-1.25, -.3), 42, shade(brown, -.06), prim=shade(brown, -.25), edges=True, lines=2)
    eye(p, 190, 92, 3.2, iris="#3a2a1a")
    beak(p, (198, 98), 12, 36, 14, "#1c1c1e", "seabird")


@bird("hummingbird", "Ruby-throated hummingbird", note="hovering at a flower, the wings a blur")
def hummingbird(p):
    """the cock hovering at a red trumpet flower: a tiny compact body on the long straight needle of a bill, the
    glittering emerald back and crown, the ruby gorget edged black under the chin, greyish-white below, the short
    forked dark tail, the long narrow wings raised over the back"""
    green, ruby, pale = "#3a9a5a", "#d8203a", "#e8ece4"
    strand(p, [(236, 250), (232, 190), (224, 140)], (5, 3), "#5a8a3a")
    p.leaf((232, 196), (250, 176), 10, "#5d8f3e", vein="#3e6a2a", width=2)
    shp(p, [(214, 120), (236, 112, 0), (232, 124), (238, 142), (226, 146), (222, 130)], "#e03a2a", 2.4)
    shp(p, [(202, 114), (216, 108), (226, 146, 0), (214, 150)], "#e84a3a", 2.4)
    spread_wing(p, (112, 112), (60, 22), 26, shade(green, -.2, -.2), side=-1, tip_col=shade(green, -.35, -.3))
    F = BF(116, 128, 40, 20, 26)
    tail(p, F(-.88, .1), 150, 40, 22, "#2a3a30", "fork", lines=0)
    b = body(p, F, (156, 106, 15, 14), pale, nw=(30, 26))
    with b.clip():
        mark(p, [(60, 100), (110, 96), (150, 86), (176, 92), (170, 104), (150, 110), (126, 124), (80, 140)], green)
        mark(p, [(156, 112), (172, 108), (174, 120), (160, 128), (148, 124)], ruby)
        line(p, [(150, 124), (162, 128), (172, 120)], BLK, 2)
    spread_wing(p, (118, 114), (80, 30), 24, green, side=-1, tip_col=shade(green, -.3, -.2))
    eye(p, 164, 104, 2.8)
    dots(p, [(170, 108)], 1.5, WHITE)
    beak(p, (169, 108), 6, 46, 5, "#1e1e1e", "thin")


@bird("ibis", "Scarlet ibis")
def ibis(p):
    """wading: brilliant scarlet all over, the black wingtips, the long down-curved bill darker toward the tip, long
    scarlet legs, the long neck held forward"""
    red = "#e0402e"
    p.shadow(118, 120)
    F = BF(108, 132, 58, 28, 10)
    tail(p, F(-.9, 0), 184, 26, 18, red, "round", lines=0)
    legs(p, F(.1, .6), (116, 184), (122, 230), shade(red, -.05), 4.5, toes="wader", toe=18, dx=12)
    body(p, F, (176, 74, 13, 12), red, neck=[F(.72, -.3), (158, 110), (164, 90), (174, 78)], nw=(28, 18, 15, 14), profile="slim")
    wing(p, F(.62, -.6), F(-1.3, -.15), 38, shade(red, .05), prim=BLK, prim_from=.8, edges=False)
    eye(p, 180, 72, 2.6)
    beak(p, (186, 78), 30, 58, 9, "#a8302a", "decurved", curve=.22, tip="#4a2420", tip_from=.65)


@bird("jacana", "African jacana")
def jacana(p):
    """stepping over a lily pad on its enormous toes: the deep chestnut body and wings, the black crown and hindneck,
    the white face and throat washing to gold on the breast, the slim pale-blue bill and frontal shield, grey legs"""
    chest, gold, blue = "#8a3a1e", "#e8b83a", "#7aaad8"
    pool(p, 214, bottom=248)
    p.blob(124, 220, 82, 10, "#4a9a4a", width=2.4)
    line(p, [(124, 212), (150, 226)], "#2e6a2e", 2)
    F = BF(116, 142, 50, 28, 12)
    tail(p, F(-.9, 0), 192, 18, 18, chest, "round", lines=0)
    legs(p, F(.1, .6), (126, 182), (132, 218), "#6a7a7a", 4, toes="wader", toe=36, gy=219, dx=18)
    b = body(p, F, (178, 88, 16, 14), chest, neck=[F(.72, -.3), (166, 112), (176, 92)], nw=(30, 22, 20), profile="slim")
    with b.clip():
        mark(p, [(156, 120), (190, 88), (200, 100), (190, 124), (170, 140), (150, 140)], gold)
        mark(p, [(170, 94), (200, 88), (200, 104), (182, 112), (168, 106)], WHITE)
        mark(p, [(160, 70), (180, 70), (190, 78), (176, 84), (166, 96), (160, 130), (148, 124)], BLK)
    wing(p, F(.62, -.6), F(-1.15, -.3), 32, chest, prim=shade(chest, -.3), edges=False)
    shp(p, [(186, 74), (194, 74), (196, 86), (188, 88)], blue, 1.8)
    eye(p, 182, 84, 2.8)
    beak(p, (192, 90), 6, 24, 8, blue, "dagger")


# ==== crows ======================================================================================================================
@bird("jackdaw", "Jackdaw")
def jackdaw(p):
    """on the ground: a small compact crow, black with a grey sheen, the silvery-grey nape and neck sides, the dark
    cap, the striking pale silver-white eye, the short stout black bill"""
    blk, grey = "#26262c", "#8c9096"
    p.shadow(130, 130)
    F = BF(126, 152, 56, 34, 22)
    tail(p, F(-.9, -.05), 190, 56, 22, blk, "square", lines=1)
    legs(p, F(.1, .6), (134, 200), (142, 230), "#1a1a1a", 5, toes="perch", toe=16)
    b = body(p, F, (188, 104, 22, 20), blk, nw=(44, 38))
    with b.clip():
        mark(p, [(150, 100), (170, 90), (186, 104), (196, 126), (176, 138), (156, 130)], grey)
    wing(p, F(.62, -.5), F(-1.25, -.25), 44, shade(blk, .08), prim=shade(blk, -.1))
    eye(p, 192, 98, 4.2, iris="#e8ecf0", pupil="#151210")
    beak(p, (206, 104), 8, 22, 13, "#141416", "heavy")


@bird("jay", "Eurasian jay")
def jay(p):
    """on a branch: the pinkish-brown body, the streaky crest, the black moustache stripe, the white throat, the
    wing with its bright blue patch barred black and the white patch, the black wing and tail, the white rump"""
    pink, blue, buff = "#c49a8a", "#3a7ad0", "#e8d8cc"
    branch(p, [(6, 188), (130, 182), (250, 176)], 14, twig=[(190, 180), (220, 160)])
    F = BF(118, 130, 56, 32, 30)
    tail(p, F(-.88, 0), 140, 70, 24, BLK, "round", lines=0)
    shp(p, [F(-1.02, -.35), F(-.7, -.7), F(-.6, 0), F(-.9, .25)], WHITE, 2.2)
    legs(p, F(.1, .6), (126, 170), (132, 182), "#c8a090", 4.5, toes="perch", toe=12, by=182, dx=8)
    b = body(p, F, (172, 84, 22, 20), pink, nw=(42, 36))
    with b.clip():
        mark(p, [(170, 92), (196, 92), (194, 108), (176, 110)], buff)
        line(p, [(180, 94), (178, 108)], BLK, 3.4)
        mark(p, [(156, 60), (188, 62), (188, 72), (160, 72)], buff)
        streaks(p, (156, 60, 186, 72), BLK, L=6, w=1.4, gap=6)
    w = wing(p, F(.6, -.55), F(-1.2, -.3), 40, BLK, cov=blue, cov_to=.34, edges=False)
    with w.clip():
        for k in range(4): line(p, [w.W(.04 + k * .08, .1), w.W(.07 + k * .08, .5)], BLK, 1.8)
        mark(p, [w.W(.36, .2), w.W(.5, .2), w.W(.5, .6), w.W(.36, .6)], WHITE)
    p.path(w.d, "none", line=outline(BLK))
    eye(p, 178, 80, 3.4, iris="#7aa8d0", pupil="#151210")
    beak(p, (192, 86), 8, 22, 12, BLK, "heavy")


@bird("kagu", "Kagu")
def kagu(p):
    """the ghost bird of New Caledonia's forest floor: pale ash-grey all over, the loose shaggy crest of long plumes
    trailing down the nape, the big red eye, the stout orange-red bill and long orange-red legs; the folded wing barred
    dark"""
    grey, red = "#b8bcc0", "#e0563a"
    p.shadow(124, 120)
    F = BF(116, 148, 52, 32, 20)
    tail(p, F(-.9, -.05), 186, 34, 22, shade(grey, -.1), "round", lines=1)
    legs(p, F(.1, .6), (126, 196), (132, 230), red, 5, toes="wader", toe=18, dx=12)
    for k, c in ((0, shade(grey, -.15)), (1, grey)):
        strand(p, [(176, 84), (150, 84 + k * 6), (128, 96 + k * 8)], (10, 6, 0), c, tip=True)
    b = body(p, F, (180, 94, 20, 18), grey, nw=(40, 32))
    w = wing(p, F(.6, -.55), F(-1.2, -.3), 40, shade(grey, -.06), prim=shade(grey, -.3), edges=False)
    with w.clip():
        bars(p, (60, 110, 170, 170), shade(grey, -.35), gap=8, w=2, slant=-14)
    p.path(w.d, "none", line=outline(grey))
    eye(p, 188, 90, 4, iris="#d02a1a", pupil="#151210")
    beak(p, (198, 96), 12, 28, 12, red, "dagger")


# ==== parrots of New Zealand ======================================================================================================
@bird("kakapo", "Kakapo")
def kakapo(p):
    """the flightless night parrot crouched on the forest floor: big and plump, moss-green above finely barred black
    and yellow, the owlish yellow-green face disc with its whisker feathers, the pale grey-horn bill, yellowish-green
    below, grey feet"""
    moss, yg, face = "#6a8a2a", "#b8c460", "#c8c070"
    p.shadow(126, 160)
    F = BF(118, 168, 66, 46, 10)
    tail(p, F(-.92, -.1), 182, 38, 30, moss, "round", lines=1)
    legs(p, F(.15, .6), (130, 212), (138, 230), "#8a8a8e", 7, toes="zygo", toe=18, dx=16)
    b = body(p, F, (184, 118, 28, 26), moss, nw=(62, 56), profile="plump")
    okb = test(b.ds, [wing_d(F(.6, -.65), F(-1.1, -.35), 48, "round")])
    with b.clip():
        mark(p, [(100, 210), (150, 170), (190, 140), (220, 140), (220, 230), (100, 230)], yg)
        streaks2(p, (50, 110, 230, 230), "#2e3a10", okb, L=6, w=1.8, gap=11, slant=-2, seed=2)
        streaks2(p, (54, 114, 230, 230), "#d8d070", okb, L=5, w=1.4, gap=12, slant=2, seed=7)
        facial_disc(p, 196, 118, 20, 22, face)
        hair(p, [(184, 108), (196, 136)], shade(face, -.3), n=6, L=8, w=1.2, ang=20)
    w = wing(p, F(.6, -.65), F(-1.1, -.35), 48, moss, shape="round", edges=False)
    with w.clip():
        streaks2(p, w.box, "#2e3a10", test([w.d]), L=7, w=2, gap=10, slant=-3, seed=3)
        streaks2(p, w.box, "#d8d070", test([w.d], margin=2), L=5, w=1.4, gap=11, slant=-2, seed=9)
    p.path(w.d, "none", line=outline(moss))
    eye(p, 196, 112, 3.6)
    beak(p, (210, 122), 30, 20, 20, "#d8d0c0", "parrot")


@bird("kea", "Kea")
def kea(p):
    """on a mountain rock: the olive-green parrot, each feather edged black (scaled), the long narrow curved grey
    upper bill, the scarlet-orange under the wing and on the rump peeping out, the blue-green flight feathers"""
    olive, orange = "#6a7a3a", "#e8642a"
    rock(p, 40, 230, 196)
    F = BF(118, 140, 54, 36, 40)
    tail(p, F(-.88, 0), 140, 58, 24, shade(olive, -.1), "square", lines=1, tip="#d8c030", tip_w=.15)
    legs(p, F(.1, .6), (126, 184), (132, 196), "#7a7a7e", 5, toes="zygo", toe=14, by=196, dx=8)
    b = body(p, F, (170, 86, 25, 23), olive, nw=(48, 42))
    ok = test(b.ds, [wing_d(F(.6, -.6), F(-1.15, -.3), 44)])
    with b.clip():
        mark(p, [(60, 150), (90, 140), (98, 176), (60, 180)], orange)
        scales2(p, (110, 60, 210, 180), shade(olive, -.45), ok, r=5, w=1.4)
    w = wing(p, F(.6, -.6), F(-1.15, -.3), 44, olive, prim="#3a7a8a", edges=True, lines=2)
    with w.clip():
        wt = test([w.d])
        scales2(p, w.box, shade(olive, -.45), lambda x, y: wt(x, y) and y < w.W(.55, 0)[1] + 20 and x > w.W(.6, 0)[0], r=5, w=1.4)
        line(p, [w.W(.1, .98), w.W(.5, .9)], orange, 3)
    p.path(w.d, "none", line=outline(olive))
    eye(p, 180, 80, 3.4)
    beak(p, (192, 88), 40, 30, 14, "#5a5a60", "parrot", curve=.12)


# ==== vultures ===================================================================================================================
@bird("king-vulture", "King vulture")
def king_vulture(p):
    """perched: the creamy-white body and wing coverts, the black flight feathers and tail, the ash-grey ruff, the bare
    head in orange, red, yellow and purple, the orange wattle (caruncle) over the bill, the white iris in a red ring"""
    cream, grey, orange, purple = "#f0e8d8", "#8c8c90", "#f08a2a", "#8a4a90"
    branch(p, [(8, 204), (130, 198), (250, 192)], 16)
    F = BF(116, 140, 60, 40, 50)
    tail(p, F(-.88, .05), 116, 52, 30, BLK, "square", lines=0)
    legs(p, F(-.15, .5), (126, 186), (132, 196), "#8a8a8a", 7, toes="talon", toe=16, by=196, thigh=cream, thigh_w=22, dx=14)
    b = body(p, F, (174, 70, 16, 17), cream, neck=[F(.7, -.4), (160, 90), (170, 76)], nw=(36, 22, 18))
    with b.clip():
        mark(p, [(140, 64), (190, 50), (200, 94), (160, 94), (140, 84)], orange)
        mark(p, [(150, 74), (176, 60), (186, 64), (178, 84), (160, 90)], purple)
        mark(p, [(162, 50), (186, 54), (184, 62), (170, 62)], "#d83a2a")
    p.blob(152, 96, 16, 9, grey, rot=-40, width=2.4)
    wing(p, F(.55, -.6), F(-1.25, -.3), 50, cream, prim=BLK, prim_from=.42, edges=False)
    shp(p, [(186, 62), (194, 56), (198, 64), (192, 70)], orange, 1.8)
    eye(p, 180, 66, 3, iris="#f4f0e8", pupil="#151210", ring="#d02a2a", ring_w=1.4)
    beak(p, (188, 74), 14, 18, 13, "#e8c0a0", "hook", cere=orange, cere_to=.35)


# ==== kingfishers ================================================================================================================
@bird("kingfisher", "Common kingfisher")
def kingfisher(p):
    """on a perch over the stream: the big head and the long black dagger bill, the electric-blue back and wings
    spotted paler, the bright cyan stripe down the back, the orange cheek and underparts, the white throat and neck
    patch, the stump of a tail, tiny red feet"""
    blue, cyan, orange = "#1e6ab0", "#3ad0e0", "#ec7a2a"
    branch(p, [(6, 186), (130, 180), (250, 174)], 14, twig=[(60, 184), (40, 160)])
    F = BF(118, 136, 46, 30, 34)
    tail(p, F(-.88, 0), 140, 30, 20, blue, "square", lines=0)
    legs(p, F(.1, .6), (124, 172), (128, 180), "#e03a2a", 4, toes="perch", toe=9, by=180, dx=6)
    b = body(p, F, (160, 90, 26, 24), orange, nw=(52, 46))
    with b.clip():
        mark(p, [(40, 120), (100, 80), (150, 64), (200, 70), (200, 84), (164, 84), (150, 96), (120, 110), (90, 150)], blue)
        mark(p, [(166, 86), (190, 84), (192, 100), (176, 98)], orange)
        mark(p, [(168, 104), (192, 102), (186, 116), (172, 114)], WHITE)
        mark(p, [(146, 92), (158, 88), (160, 102), (148, 104)], WHITE)
        dots2(p, (150, 68, 194, 80), 6, 1.2, cyan, test(b.ds))
    w = wing(p, F(.6, -.55), F(-1.05, -.25), 36, "#1e7a90", edges=False)
    with w.clip():
        dots2(p, w.box, 7, 1.4, cyan, test([w.d], margin=1))
    p.path(w.d, "none", line=outline("#1e7a90"))
    with b.clip(): line(p, [F(.5, -1.0), F(-.95, -.45)], cyan, 5)
    eye(p, 172, 84, 3.4)
    beak(p, (182, 92), 8, 50, 15, BLK, "dagger")


# ==== ratites ====================================================================================================================
@bird("kiwi", "Brown kiwi")
def kiwi(p):
    """probing the leaf litter: the round tailless pear of a body in shaggy hair-like brown feathers streaked darker, the
    small head, the very long thin pale bill with the nostrils at its tip, the long whiskers, short strong legs"""
    brown, dark, bill = "#8a6440", "#4a3420", "#d8c49a"
    p.shadow(130, 160)
    F = BF(118, 168, 64, 46, -4)
    legs(p, F(.2, .7), (136, 206), (144, 230), "#9a8a7a", 8, toes="perch", toe=18, dx=18)
    b = body(p, F, (180, 150, 16, 15), brown, nw=(40, 30), profile="round")
    with b.clip():
        streaks(p, (50, 120, 200, 220), dark, L=11, w=2, gap=9, slant=-3)
    hair(p, [F(-.95, .3), F(-.7, .75), F(0, 1), F(.6, .8)], dark, n=6, L=10, w=1.6, ang=100)
    for a in (-6, 2, 10):
        line(p, [(190, 154), (200, 154 + a * .6), (212, 150 + a)], dark, 1.2)
    eye(p, 184, 146, 2.4)
    T = beak(p, (192, 154), 48, 60, 9, bill, "thin", curve=.05)
    nostril(p, T, .95, .05, bill, 1.2)


@bird("kookaburra", "Laughing kookaburra")
def kookaburra(p):
    """on a branch: a big stocky kingfisher, the off-white head and underparts, the dark brown eye stripe and crown
    streaks, the brown wings spangled pale blue, the long rufous tail barred black, the huge bill -- dark above, horn
    below"""
    cream, brown, rufous, blue = "#f0e8d8", "#5e4430", "#c06a2e", "#8ab4d8"
    branch(p, [(6, 190), (130, 184), (250, 178)], 16)
    F = BF(116, 132, 52, 34, 34)
    d, T = tail(p, F(-.88, 0), 118, 74, 26, rufous, "round", lines=0)
    with p.clip(d):
        for k in range(1, 8): line(p, [T(k * .12, -.6), T(k * .12, .6)], BLK, 2.4)
    p.path(d, "none", line=outline(rufous))
    legs(p, F(.1, .6), (124, 172), (130, 184), "#8a8a7a", 5, toes="perch", toe=12, by=184, dx=8)
    b = body(p, F, (164, 82, 28, 25), cream, nw=(52, 46))
    with b.clip():
        mark(p, [(40, 120), (100, 90), (130, 96), (110, 130), (60, 160)], brown)
        mark(p, [(140, 70), (170, 74), (186, 80), (176, 86), (156, 86), (140, 90)], brown)
        streaks(p, (140, 56, 186, 70), shade(brown, .2), L=6, w=1.4, gap=7)
    w = wing(p, F(.6, -.55), F(-1.1, -.3), 40, brown, prim=shade(brown, -.25), edges=False)
    with w.clip():
        dots2(p, (w.box[0] + 6, w.box[1], w.box[0] + 40, w.box[3]), 7, 2, blue, test([w.d]))
    p.path(w.d, "none", line=outline(brown))
    eye(p, 176, 80, 3.4)
    beak(p, (186, 88), 14, 40, 22, "#3a3430", "heavy", lo="#d8c8a8")


# ==== waders and shorebirds =======================================================================================================
@bird("lapwing", "Northern lapwing")
def lapwing(p):
    """on the field: the dark back glossed green and purple, the long thin wispy crest swept up from the crown, the
    black crown, face marks and broad breast band, the white face and belly, the orange-buff undertail, the short black
    bill, dull pink legs"""
    green, buff = "#2a4a3a", "#e8a050"
    p.shadow(124, 130)
    F = BF(118, 154, 56, 32, 16)
    tail(p, F(-.9, -.05), 188, 34, 22, WHITE, "square", lines=0, tip=BLK, tip_w=.4)
    legs(p, F(.1, .6), (126, 200), (132, 230), "#c88a80", 4.5, toes="wader", toe=16, dx=12)
    strand(p, [(176, 102), (160, 84), (154, 64), (164, 56)], (4, 3, 1.5, 0), BLK, tip=True)
    b = body(p, F, (184, 110, 19, 17), WHITE, nw=(38, 30))
    with b.clip():
        mark(p, [(40, 140), (100, 124), (150, 120), (170, 126), (130, 140), (60, 170)], green)
        mark(p, [(150, 124), (190, 124), (206, 132), (190, 152), (160, 152)], BLK)
        mark(p, [(164, 92), (204, 94), (200, 104), (176, 104), (168, 106)], BLK)
        line(p, [(186, 112), (178, 118), (190, 124)], BLK, 3)
        mark(p, [(50, 160), (80, 160), (80, 190), (50, 190)], buff)
    wing(p, F(.62, -.55), F(-1.25, -.3), 40, green, prim=BLK, cov="#3a5a6a", cov_to=.3, edges=False)
    eye(p, 190, 106, 3.2)
    beak(p, (200, 112), 8, 16, 8, BLK, "dagger")


@bird("lark", "Skylark")
def lark(p):
    """on the ground: a stocky streaked sandy-brown bird, the short blunt crest raised, the pale eyebrow, the buff
    breast streaked dark, white belly, the stoutish bill, the long hind claw; the folded wing with pale-edged
    coverts, white edges to the tail"""
    sand, buff, dark = "#b8925e", "#e8d4ae", "#5a4028"
    p.shadow(130, 130)
    F = BF(124, 158, 54, 32, 22)
    tail(p, F(-.9, -.05), 184, 50, 20, shade(sand, -.2), "notch", lines=1, edge=WHITE)
    legs(p, F(.1, .6), (132, 204), (138, 230), "#d0a888", 4.5, toes="perch", toe=16)
    crest_d = rsmooth([(168, 100), (176, 84, 0), (190, 98)], t=.6)
    b = body(p, F, (182, 112, 21, 19), buff, nw=(42, 34), extra=[crest_d])
    ok = test(b.ds, [wing_d(F(.6, -.55), F(-1.25, -.3), 42)])
    with b.clip():
        mark(p, [(40, 150), (100, 120), (140, 96), (170, 80), (200, 84), (200, 104), (186, 104), (164, 108), (130, 130), (80, 170)], sand)
        streaks2(p, (100, 78, 200, 130), dark, ok, L=6, w=1.4, gap=8)
        streaks2(p, (156, 124, 206, 150), dark, ok, L=7, w=1.6, gap=8, seed=3)
        line(p, [(172, 104), (186, 100), (198, 102)], "#f4ecd8", 2.6)
    w = wing(p, F(.6, -.55), F(-1.25, -.3), 42, sand, prim=shade(sand, -.3), tert=shade(sand, -.15), edges=True, lines=2)
    with w.clip():
        for k in range(4): line(p, [w.W(.06 + k * .1, .2), w.W(.12 + k * .1, .55)], dark, 2)
    p.path(w.d, "none", line=outline(sand))
    eye(p, 188, 108, 3.2)
    beak(p, (200, 114), 8, 18, 11, "#a89070", "cone")


# ==== owls =======================================================================================================================
def _owl_face(p, hx, hy, r, disc, rim, iris, bill="#2a2624", brow=None, lid=None):
    """the owl's head turned to face us: the facial disc (rimmed), both big eyes, the small hooked bill between them"""
    facial_disc(p, hx, hy + r * .08, r * .9, r * .78, disc, rim=rim, rim_w=2.6)
    if brow:
        for s in (-1, 1):
            line(p, [(hx + s * r * .12, hy - r * .05), (hx + s * r * .4, hy - r * .4), (hx + s * r * .72, hy - r * .3)], brow, 3.6)
    for s in (-1, 1):
        owl_eye(p, hx + s * r * .4, hy - r * .02, r * .27, iris, lid=lid)
    shp(p, [(hx - r * .1, hy + r * .16), (hx + r * .1, hy + r * .16), (hx + r * .03, hy + r * .48, 0)], bill, 1.8, t=.6)


@bird("little-owl", "Little owl")
def little_owl(p):
    """on a fence post, facing us: small, round and flat-headed, earth-brown spotted and barred white, the white
    'eyebrows' giving the frown, the lemon-yellow eyes, the pale streaked breast, the longish feathered legs"""
    brown, pale = "#7a5a3e", "#e8dcc8"
    shp(p, [(84, G + 2, 0), (88, 178), (164, 176), (168, G + 2, 0)], "#8a6a4a", 2.6, t=.3)
    line(p, [(100, 190), (104, 226)], "#5a4430", 1.6)
    F = BF(122, 132, 48, 36, 74)
    tail(p, F(-.9, 0), 104, 30, 26, brown, "square", lines=0)
    legs(p, F(-.3, .4), (126, 166), (128, 176), "#e8dcc8", 6, toes="talon", toe=10, by=176, thigh=pale, thigh_w=16, dx=14)
    b = body(p, F, (132, 72, 32, 28), brown, nw=(64, 58))
    with b.clip():
        mark(p, [(120, 110), (170, 100), (180, 170), (140, 180), (122, 150)], pale)
        streaks2(p, (124, 104, 176, 170), brown, test(b.ds), L=8, w=2.4, gap=9)
        dots2(p, (100, 40, 166, 60), 7, 1.8, pale, test(b.ds))
    w = wing(p, F(.5, -.62), F(-1.05, -.4), 40, shade(brown, .05), prim=shade(brown, -.15), shape="round", edges=False)
    with w.clip(): dots2(p, w.box, 8, 2, pale, test([w.d], margin=2))
    p.path(w.d, "none", line=outline(brown))
    _owl_face(p, 136, 76, 28, mix(brown, pale, .45), shade(brown, -.25), "#f4dc3a", brow=WHITE)


@bird("long-eared-owl", "Long-eared owl")
def long_eared_owl(p):
    """on a pine branch, facing us, tall and slim: the long dark ear tufts raised, the orange facial disc rimmed black,
    the deep orange eyes with the white 'V' between them, the buff body streaked and barred dark brown"""
    buff, brown, orange = "#c89a62", "#4a3420", "#e08a3a"
    branch(p, [(6, 200), (130, 194), (250, 188)], 14, leaves=[((200, 192), (228, 214), 12)], leaf_col="#3e6a3a")
    F = BF(120, 134, 58, 32, 78)
    tail(p, F(-.9, 0), 98, 36, 22, shade(buff, -.15), "round", lines=0)
    legs(p, F(-.3, .4), (124, 182), (126, 194), "#d8c49a", 5, toes="talon", toe=10, by=194, thigh=buff, thigh_w=16, dx=12)
    tufts(p, [(124, 48), (138, 46)], [(116, 12), (146, 12)], 9, brown)
    b = body(p, F, (130, 66, 26, 24), buff, nw=(54, 48))
    with b.clip():
        streaks2(p, (100, 96, 170, 190), brown, test(b.ds), L=11, w=2.6, gap=10)
    w = wing(p, F(.5, -.6), F(-1.1, -.4), 34, shade(buff, -.12), prim=shade(buff, -.3), shape="round", edges=False)
    with w.clip(): streaks2(p, w.box, brown, test([w.d]), L=10, w=2.4, gap=9, slant=-2)
    p.path(w.d, "none", line=outline(buff))
    _owl_face(p, 132, 70, 26, orange, BLK, "#f07a1a")
    line(p, [(124, 52), (132, 66), (140, 52)], WHITE, 3)


@bird("owl", "Eurasian eagle-owl")
def owl(p):
    """on a rock, facing us: massive and barrel-chested, the head small for the body; the long feathered ear tufts set
    wide and slanting outward and back; the dark brows from the tufts down to the bill in a frowning V over the deep
    orange half-lidded eyes; the white throat; the buff-orange breast boldly streaked black above, finely barred
    below; the wing mottled dark; big feathered feet"""
    tawny, dark, disc, buff = "#a87440", "#2a1c10", "#c89a62", "#d8a868"
    rock(p, 40, 236, 200)
    F = BF(124, 138, 70, 54, 78)
    tail(p, F(-.92, 0), 100, 30, 32, shade(tawny, -.15), "round", lines=0)
    tufts(p, [(110, 50), (156, 48)], [(84, 18), (180, 16)], 13, shade(tawny, -.25))
    b = body(p, F, (134, 66, 30, 26), tawny, nw=(84, 70))
    ok = test(b.ds)
    with b.clip():
        mark(p, [(110, 96), (160, 92), (196, 120), (196, 210), (120, 210), (104, 150)], buff)
        streaks2(p, (112, 102, 196, 150), dark, ok, L=16, w=3.6, gap=11)
        for k in range(8):
            y = 156 + k * 6
            line(p, [(118, y), (134, y + 2), (150, y), (166, y + 2), (186, y)], shade(dark, .25), 1.4)
    w = wing(p, F(.45, -.72), F(-1.05, -.5), 52, shade(tawny, -.05), prim=shade(tawny, -.22), shape="round", edges=False)
    with w.clip():
        streaks2(p, w.box, dark, test([w.d]), L=10, w=3.2, gap=13, slant=-3, seed=5)
    p.path(w.d, "none", line=outline(tawny))
    legs(p, (128, 196), (130, 200), (134, 202), buff, 9, toes="talon", toe=14, by=202, thigh=buff, thigh_w=30, dx=26)
    facial_disc(p, 136, 70, 27, 22, disc, rim=dark, rim_w=2.6)
    p.path(ell(136, 98, 14, 7), WHITE, line=False)
    for s in (-1, 1):
        owl_eye(p, 136 + s * 11, 68, 7.4, "#f06a10", lid=disc)
    for s in (-1, 1):
        line(p, [(136 + s * 26, 46), (136 + s * 14, 58), (136 + s * 3, 66)], dark, 4.4)
    shp(p, [(132, 74), (140, 74), (137, 86, 0)], "#2a2624", 1.8, t=.6)


# ==== divers and parrots ==========================================================================================================
@bird("loon", "Common loon", note="in summer plumage, riding low in the water")
def loon(p):
    """riding deep in the water: the long low body, the black head glossed green, the heavy black dagger of a bill,
    the red eye; the white necklace of fine stripes round the neck, the striped breast sides, the black back
    chequered white"""
    blk = "#1a1e22"
    F = BF(116, 170, 74, 30, 4)
    b = body(p, F, (196, 112, 21, 17), blk, neck=[F(.7, -.5), (184, 140), (192, 118)], nw=(42, 30, 28), profile="boat")
    with b.clip():
        dots2(p, (44, 140, 160, 180), 7, 2, WHITE, test(b.ds[:1], margin=2))
        for k in range(8):
            line(p, [(172 + k * 3.4, 124), (176 + k * 3.4, 134)], WHITE, 2)
        mark(p, [(200, 126), (230, 126), (230, 132), (196, 134)], "#1e3a2a")
    pool(p, 184)
    eye(p, 202, 106, 3.2, iris="#c82020", pupil="#151210")
    beak(p, (214, 112), 8, 42, 13, BLK, "dagger")


@bird("lovebird", "Rosy-faced lovebird")
def lovebird(p):
    """on a twig: small and stocky, grass-green, the rose-pink face and throat with the red forehead, the bright blue
    rump, the short rounded tail, the horn-coloured hooked bill, the white eye ring"""
    green, pink, red, blue = "#5ab84a", "#f0909a", "#e0303a", "#3a7ad0"
    branch(p, [(6, 186), (130, 180), (250, 174)], 14, leaves=[((70, 186), (44, 212), 14)])
    F = BF(120, 128, 48, 36, 46)
    tail(p, F(-.88, 0), 128, 40, 24, green, "round", lines=1, tip=blue, tip_w=.2)
    shp(p, [F(-1.0, -.2), F(-.82, -.66), F(-.6, -.4), F(-.8, .2)], blue, 2.2)
    legs(p, F(.1, .6), (126, 168), (132, 180), "#8a8a9a", 4.5, toes="zygo", toe=12, by=180, dx=8)
    b = body(p, F, (160, 76, 27, 25), green, nw=(54, 48))
    with b.clip():
        mark(p, [(150, 48), (196, 52), (196, 110), (176, 116), (160, 104), (154, 80)], pink)
        mark(p, [(168, 50), (196, 54), (194, 66), (176, 62)], red)
        mark(p, [(80, 160), (130, 150), (140, 200), (80, 200)], shade(green, .25))
    wing(p, F(.55, -.6), F(-1.0, -.35), 40, shade(green, -.08), prim=shade(green, -.3), edges=True, lines=2)
    eye(p, 172, 70, 3.2, ring=WHITE, ring_w=1.8)
    beak(p, (182, 78), 24, 20, 18, "#e8d8a0", "parrot")


@bird("lyrebird", "Superb lyrebird", note="the cock with its tail raised in display")
def lyrebird(p):
    """the cock on the forest floor with the tail up: the plain dark brown bird with long strong grey legs, the rufous
    throat; the tail as long as the bird raised in an arch over the back -- the two broad lyrate outer feathers banded
    bronze with dark notches, between them the lacy filmy plumes and two wire-thin central feathers"""
    brown, rufous, bronze = "#5a4634", "#b0663a", "#b88a4a"
    p.shadow(150, 120)
    for k in range(9):
        line(p, [(118, 150), (104 - k * 3, 96 - k * 2), (92 - k * 6, 40 + k * 3), (84 - k * 7, 20 + k * 6)], "#e0d8c8", 1.4)
    for pts, ws in (([(116, 150), (92, 110), (66, 62), (44, 28), (28, 22), (22, 36)], (5, 10, 13, 12, 9, 5)),
                    ([(120, 150), (108, 104), (100, 54), (104, 22), (118, 12), (126, 22)], (5, 10, 13, 12, 9, 5))):
        d = strand(p, pts, ws, bronze, tip=True)
        with p.clip(d):
            for i in range(1, len(pts) - 1):
                for t in (.0, .5):
                    (x0, y0), (x1, y1) = lerp(pts[i], pts[i + 1], t), lerp(pts[i], pts[i + 1], t + .1)
                    nx, ny = y1 - y0, x0 - x1
                    k = 14 / max(1e-6, (nx * nx + ny * ny) ** .5)
                    line(p, [(x0 - nx * k, y0 - ny * k), (x0 + nx * k, y0 + ny * k)], "#4a2a14", 3.4)
        p.path(d, "none", line=outline(bronze))
    for pts in ([(118, 150), (112, 70), (88, 10)], [(118, 150), (114, 70), (96, 14)]):
        line(p, pts, "#3a2a1c", 1.6)
    F = BF(150, 160, 46, 28, 26)
    legs(p, F(.1, .6), (160, 202), (166, 230), "#6a6a6e", 5.5, toes="perch", toe=18, dx=12)
    b = body(p, F, (196, 122, 17, 15), brown, nw=(34, 28))
    with b.clip():
        mark(p, [(190, 128), (216, 124), (214, 150), (196, 156)], rufous)
    wing(p, F(.6, -.55), F(-1.1, -.3), 36, shade(brown, .06), prim=shade(brown, -.2), edges=False)
    eye(p, 202, 118, 3)
    beak(p, (210, 124), 10, 18, 9, BLK, "dagger")


@bird("macaw", "Scarlet macaw")
def macaw(p):
    """sitting upright on a branch: the scarlet head, body and shoulders, the folded wing with its broad band of yellow
    coverts tipped green over the deep blue flight feathers, the very long tail red above, blue at the tip; the bare
    white face lined with tiny red feathers, the massive hooked bill pale horn above, black below"""
    red, yel, green, blue = "#e02a22", "#f2c42a", "#3a9a4a", "#2a5ac0"
    branch(p, [(6, 170), (130, 164), (250, 158)], 15, leaves=[((200, 162), (224, 186), 14)])
    F = BF(134, 106, 44, 30, 66)
    d, T = tail(p, F(-.88, 0), 104, 100, 22, red, "point", lines=1)
    with p.clip(d): mark(p, [T(.55, -1), T(1.2, -1), T(1.2, 1), T(.55, 1)], blue)
    p.path(d, "none", line=outline(red))
    legs(p, F(-.1, .6), (138, 152), (144, 164), "#7a7a80", 5, toes="zygo", toe=12, by=164, dx=8)
    b = body(p, F, (160, 46, 24, 22), red, nw=(46, 40))
    w = wing(p, F(.55, -.6), F(-1.3, -.35), 38, blue, cov=yel, cov_to=.42, edges=False)
    with w.clip():
        mark(p, [w.W(.3, -.2), w.W(.46, -.2), w.W(.46, .6), w.W(.3, .6)], green)
        mark(p, [w.W(-.2, -.3), w.W(.12, -.3), w.W(.12, .6), w.W(-.2, .6)], red)
    p.path(w.d, "none", line=outline(blue))
    shp(p, [(160, 36), (176, 34), (184, 44), (182, 60), (168, 62), (160, 50)], "#f6f0ea", 1.6)
    for k in range(3): line(p, [(166, 50 + k * 4), (176, 50 + k * 4)], "#c83a2a", 1)
    eye(p, 172, 42, 3.4, iris="#f0e0a0", pupil="#151210")
    beak(p, (182, 48), 28, 30, 26, "#f0e6d2", "parrot", lo=BLK)


@bird("parrot", "Parrot", note="a scarlet macaw in flight", dx=12)
def parrot(p):
    """a scarlet macaw in flight: the slim scarlet body and the very long pointed tail streaming behind, the long
    pointed wings -- scarlet at the shoulder, the yellow band of coverts tipped green, the blue flight feathers; the
    bare white face and the massive hooked bill, pale horn above, black below"""
    red, yel, blue = "#e02a22", "#f2c42a", "#2a5ac0"
    spread_wing(p, (126, 112), (64, 16), 34, red, side=-1, under=yel, tip_col=blue, tip_from=.42, lead_bend=.06)
    F = BF(130, 124, 50, 22, 6)
    d, T = tail(p, F(-.9, 0), 172, 84, 18, red, "point", lines=1)
    with p.clip(d): mark(p, [T(.5, -1), T(1.2, -1), T(1.2, 1), T(.5, 1)], blue)
    p.path(d, "none", line=outline(red))
    body(p, F, (192, 108, 19, 17), red, nw=(36, 30), profile="slim")
    spread_wing(p, (134, 120), (96, 234), 36, red, under=yel, tip_col=blue, tip_from=.42, trail_col=blue, lead_bend=.08)
    shp(p, [(192, 98), (204, 96), (210, 106), (206, 118), (196, 118), (190, 108)], "#f6f0ea", 1.6)
    eye(p, 200, 104, 3, iris="#f0e0a0", pupil="#151210")
    beak(p, (208, 108), 30, 24, 22, "#f0e6d2", "parrot", lo=BLK)


@bird("magpie", "Eurasian magpie", dx=12)
def magpie(p):
    """on the ground: pied -- the black head, breast and back, the white belly and the broad white shoulder patch, the
    black wings glossed blue with white in the primaries, the very long graduated tail glossed green and purple, the
    black bill and legs"""
    blk = "#141418"
    p.shadow(128, 140)
    F = BF(140, 150, 48, 30, 24)
    d, T = tail(p, F(-.9, -.05), 176, 104, 26, "#1e3a3a", "wedge", lines=0)
    with p.clip(d): mark(p, [T(.6, -1), T(1.2, -1), T(1.2, 1), T(.6, 1)], "#3a2a5a")
    p.path(d, "none", line=outline("#1e3a3a"))
    legs(p, F(.1, .6), (146, 198), (152, 230), "#1a1a1a", 4.5, toes="perch", toe=16)
    b = body(p, F, (192, 106, 19, 18), blk, nw=(38, 32))
    with b.clip():
        mark(p, [(100, 170), (130, 144), (160, 142), (184, 156), (176, 190), (110, 190)], WHITE)
    w = wing(p, F(.62, -.7), F(-1.2, -.5), 32, "#1e2a4a", cov=WHITE, cov_to=.42, prim=blk, edges=False)
    with w.clip(): mark(p, [w.W(.6, .3), w.W(.95, .25), w.W(.95, .5), w.W(.6, .7)], WHITE)
    p.path(w.d, "none", line=outline("#1e2a4a"))
    eye(p, 198, 100, 3.2)
    beak(p, (208, 106), 8, 24, 12, blk, "heavy")


@bird("marabou", "Marabou stork")
def marabou(p):
    """standing hunched: the huge wedge of a bill, the bare scabby pink head and neck, the pink throat sac hanging
    from the neck, the white ruff at the neck's base, the slate-grey back and wings, white below, the long grey legs
    whitened"""
    slate, pink = "#4a5058", "#e8a898"
    p.shadow(112, 120)
    F = BF(104, 126, 58, 38, 20)
    tail(p, F(-.9, 0), 190, 26, 22, slate, "round", lines=0)
    legs(p, F(.1, .6), (112, 180), (118, 230), "#c8c8c4", 6, toes="wader", toe=20, dx=14)
    b = body(p, F, (162, 70, 17, 15), WHITE, neck=[F(.72, -.4), (156, 92), (162, 74)], nw=(30, 18, 16))
    with b.clip():
        mark(p, [(40, 110), (100, 92), (140, 90), (150, 80), (176, 60), (176, 100), (150, 100), (120, 140), (40, 140)], slate)
        mark(p, [(140, 40), (190, 40), (190, 100), (150, 100), (148, 80)], pink)
        dots2(p, (150, 50, 186, 96), 6, 1.4, "#a8584a", test(b.ds[1:]))
    shp(p, [(170, 90), (184, 98), (188, 122), (178, 136), (166, 126), (164, 104)], pink, 2.2)
    shp(p, [(134, 90), (150, 82), (162, 92), (152, 104), (136, 104)], WHITE, 2)
    wing(p, F(.6, -.65), F(-1.25, -.3), 44, slate, prim=shade(slate, -.3), edges=True, lines=2)
    eye(p, 166, 66, 2.8)
    beak(p, (172, 74), 30, 64, 24, "#d8ccb4", "dagger")


@bird("moa", "Giant moa", note="extinct (about 1445): a reconstruction", s=.9)
def moa(p):
    """the South Island giant moa browsing, as reconstructed: the tallest bird that ever lived -- no wings at all, the
    great rounded body in a shaggy cloak of long hair-like reddish-brown feathers, the long neck carried forward, the
    small flat head with the short down-curved bill, the massive legs with their three heavy toes"""
    brown, dark, leg = "#8a6038", "#4a321e", "#7a7468"
    p.shadow(122, 150)
    F = BF(96, 116, 62, 44, 8)
    legs(p, F(.05, .6), (110, 172), (112, 230), leg, 13, toes="ratite", toe=26, thigh=brown, thigh_w=40, dx=24)
    b = body(p, F, (224, 54, 13, 10), brown, neck=[F(.8, -.3), (164, 86), (194, 64), (216, 56)], nw=(40, 22, 17, 15),
             profile="round")
    with b.clip():
        streaks2(p, (30, 60, 180, 160), dark, test(b.ds[:1]), L=14, w=2, gap=11, slant=-3)
    hair(p, [F(-.95, .25), F(-.7, .75), F(-.1, 1), F(.5, .85)], dark, n=6, L=14, w=1.8, ang=100)
    eye(p, 226, 50, 2.6)
    beak(p, (234, 56), 24, 16, 8, "#a89a80", "decurved")


@bird("nightingale", "Common nightingale", note="singing")
def nightingale(p):
    """on a twig, singing: plain and sleek, warm russet-brown above, the bright rufous rump and long rounded tail,
    greyish-buff below with the whitish throat, the large dark eye in a pale ring, the thin bill open in song, the
    long pinkish legs"""
    brown, rufous, buff = "#8a6040", "#b8582a", "#ded2c0"
    branch(p, [(6, 186), (130, 180), (250, 174)], 13, leaves=[((70, 186), (44, 210), 13)])
    F = BF(118, 130, 52, 30, 32)
    tail(p, F(-.88, 0), 150, 70, 26, rufous, "round", lines=1)
    legs(p, F(.1, .6), (126, 168), (132, 180), "#c89a88", 4, toes="perch", toe=12, by=180, dx=8)
    b = body(p, F, (170, 84, 21, 19), buff, nw=(38, 32))
    with b.clip():
        mark(p, [(40, 120), (100, 92), (150, 66), (196, 70), (190, 84), (164, 86), (140, 104), (100, 140)], brown)
        mark(p, [(170, 96), (196, 92), (194, 110), (174, 112)], "#f4f0e8")
    wing(p, F(.6, -.55), F(-1.15, -.3), 36, shade(brown, .05), prim=shade(brown, -.2), edges=True, lines=2)
    eye(p, 176, 80, 4, ring="#f0e8dc", ring_w=1.6)
    beak(p, (188, 86), -14, 18, 8, "#4a3a30", "thin")
    beak(p, (188, 88), 12, 16, 7, "#6a5a50", "thin")


@bird("nuthatch", "Eurasian nuthatch", note="head-down on a tree trunk, as it climbs")
def nuthatch(p):
    """clinging head-down to a trunk, the head lifted out from the bark: blue-grey above, the black band from the bill
    base through the eye to the side of the nape, the white cheeks and throat below it, orange-buff below with
    chestnut flanks, the short stubby tail with a little white at the corners, the strong dark chisel of a bill"""
    blue, buff, chest = "#6a84a4", "#e8b07a", "#a85a2a"
    strand(p, [(56, 256), (56, 128), (52, 0)], (46, 42), "#7a6450")
    for y in (40, 110, 180):
        line(p, [(46, y), (54, y + 14), (50, y + 30)], "#5a4a3a", 1.6)
    F = BF(124, 110, 50, 30, -65)
    d, T = tail(p, F(-.82, -.15), -112, 24, 22, blue, "wedge", lines=0)
    with p.clip(d):
        for y in (-.36, .36): p.circle(*T(.86, y), 3.4, WHITE, line=False)
    p.path(d, "none", line=outline(blue))
    legs(p, F(-.2, .6), (96, 104), (82, 108), "#8a7a6a", 4.5, toes="perch", toe=11, dx=-12, gy=112, fwd=-1)
    legs(p, F(.4, .6), (104, 142), (82, 150), "#8a7a6a", 4.5, toes="perch", toe=11, dx=-12, gy=154, fwd=-1)
    hx, hy = 164, 160
    b = body(p, F, (hx, hy, 21, 19), buff, neck=[F(.6, -.3), (152, 146), (hx - 4, hy - 4)], nw=(44, 40, 38))
    with b.clip():
        mark(p, [(196, 196), (150, 150), F(.5, -.2), F(-1.4, -.2), F(-1.4, -2.2), F(1.8, -2.2)], blue)
        mark(p, [F(-.95, .3), F(-.2, .5), F(-.2, 1.4), F(-.95, 1.4)], chest)
        mark(p, [(180, 184), (150, 156), (140, 168), (150, 186), (172, 192)], WHITE)
        line(p, [(186, 182), (168, 164), (148, 146), (138, 140)], BLK, 5)
    wing(p, F(.55, -.55), F(-1.05, -.3), 32, blue, prim=shade(blue, -.35), edges=True, lines=2)
    eye(p, 170, 166, 3.2)
    beak(p, (178, 176), 45, 28, 11, "#2a2a30", "dagger", lo="#6a6a72")


@bird("oriole", "Eurasian golden oriole")
def oriole(p):
    """the cock in the treetops: brilliant golden yellow, the black wings with the yellow patch at the bend, the black
    tail with yellow corners, the black lores from the bill to the eye, the strong dull-red bill, the red eye"""
    yel = "#f6d020"
    branch(p, [(6, 186), (130, 180), (250, 174)], 13, leaves=[((60, 184), (30, 204), 15), ((200, 178), (230, 198), 15)])
    F = BF(118, 130, 56, 30, 28)
    tail(p, F(-.88, 0), 150, 64, 24, BLK, "square", lines=0, tip=yel, tip_w=.22)
    legs(p, F(.1, .6), (126, 168), (132, 180), "#5a5050", 4.5, toes="perch", toe=12, by=180, dx=8)
    b = body(p, F, (172, 86, 21, 19), yel, nw=(40, 34))
    with b.clip():
        mark(p, [(172, 84), (196, 82), (196, 92), (176, 92)], BLK)
    wing(p, F(.6, -.55), F(-1.15, -.3), 38, BLK, cov=yel, cov_to=.14, edges=True, lines=2,
         bars=[(.3, .7, .9, .14, shade(yel, -.1))])
    eye(p, 178, 82, 3.2, iris="#a8202a", pupil="#151210")
    beak(p, (190, 88), 8, 24, 11, "#c84a4a", "heavy")


@bird("osprey", "Osprey", note="with a fish in its talons")
def osprey(p):
    """on a dead snag with its catch: the white head with the dark stripe through the yellow eye to the nape, the dark
    brown back and long wings, the white underparts with the streaky brown breast band, the short barred tail, the
    black hooked bill, grey feet gripping a fish"""
    brown, pale = "#4a3422", "#f4f0e8"
    strand(p, [(60, 256), (70, 200), (120, 186), (250, 180)], (22, 16, 14, 12), "#8a8478")
    shp(p, [(112, 186), (150, 178), (186, 184), (204, 176, 0), (198, 192, 0), (184, 194), (146, 200)], "#8a9aaa", 2.2)
    with p.clip(rsmooth([(112, 186), (150, 178), (186, 184), (198, 192), (146, 200)])):
        mark(p, [(110, 192), (190, 186), (190, 210), (110, 210)], WHITE)
    F = BF(118, 120, 62, 38, 58)
    d, T = tail(p, F(-.85, .05), 112, 60, 28, shade(brown, .1), "square", lines=0)
    with p.clip(d):
        for k in (.25, .5, .75): line(p, [T(k, -.6), T(k, .6)], pale, 2.4)
    p.path(d, "none", line=outline(brown))
    legs(p, F(-.15, .45), (126, 164), (134, 182), "#9a9aa4", 6, toes="talon", toe=14, by=184, dx=12)
    b = body(p, F, (162, 58, 24, 21, 6), pale, nw=(48, 40))
    with b.clip():
        mark(p, [(144, 60), (180, 58), (200, 56), (190, 66), (168, 70), (150, 86), (120, 90)], brown)
        streaks2(p, (130, 80, 190, 108), shade(brown, .2), test(b.ds), L=8, w=2, gap=7)
    wing(p, F(.62, -.6), F(-1.4, -.35), 48, brown, prim=shade(brown, -.25), cov=shade(brown, .1), edges=True, lines=2)
    eye(p, 172, 56, 3.6, iris="#f2d040", pupil="#151210")
    beak(p, (182, 64), 14, 24, 18, BLK, "hook", cere="#6a7a8a", cere_to=.25)


# ==== ratites ====================================================================================================================
@bird("ostrich", "Common ostrich", s=.92)
def ostrich(p):
    """the cock striding: the black body with the soft drooping white plumes of the wingtips and tail, the long bare
    pinkish-grey neck and thighs, the small flat head with the big eyes and long lashes, the broad flat bill, the long
    bare legs and the two-toed feet"""
    blk, pink = "#1e1c1e", "#d8a6a0"
    p.shadow(118, 140)
    F = BF(96, 110, 56, 40, 10)
    legs(p, F(.15, .55), (112, 168), (106, 230), pink, 10, toes="ratite", toe=24, tibia=pink, dx=-26)
    for k in range(3):
        plume(p, [F(-.8, -.3 + k * .2), (40 - k * 2, 92 + k * 12), (24 - k * 3, 118 + k * 14)], 12, 8, WHITE, n=6)
    b = body(p, F, (186, 26, 13, 10), blk, neck=[F(.7, -.4), (150, 80), (168, 44), (180, 30)], nw=(30, 14, 11, 10),
             profile="round")
    with b.clip():
        mark(p, [(130, 100), (150, 64), (164, 30), (176, 8), (210, 8), (210, 40), (180, 60), (170, 96), (150, 110)], pink)
    for k in range(3):
        plume(p, [F(.3, -.25 + k * .22), F(-.4, .1 + k * .22), F(-.92, .45 + k * .22)], 10, 9, WHITE, n=7)
    eye(p, 188, 24, 3.4)
    line(p, [(184, 20), (190, 18), (194, 20)], BLK, 1.4)
    beak(p, (196, 30), 8, 22, 10, "#d8b098", "duck")


# ==== shorebirds =================================================================================================================
@bird("oystercatcher", "Eurasian oystercatcher")
def oystercatcher(p):
    """on the shore: pied -- the black head, breast and back, the white belly and the white wing bar, the long stout
    orange-red bill, the red eye in its orange ring, the stout pink legs"""
    orange = "#ec5a2a"
    p.shadow(124, 130)
    F = BF(116, 150, 58, 32, 14)
    tail(p, F(-.9, -.05), 186, 34, 22, WHITE, "square", lines=0, tip=BLK, tip_w=.45)
    legs(p, F(.1, .6), (126, 196), (132, 230), "#e8a0a0", 6, toes="wader", toe=16, dx=12)
    b = body(p, F, (182, 104, 19, 17), BLK, nw=(40, 32))
    with b.clip():
        mark(p, [(60, 160), (110, 150), (150, 140), (176, 134), (180, 160), (150, 186), (60, 186)], WHITE)
    wing(p, F(.62, -.55), F(-1.25, -.3), 38, BLK, bars=[(.1, .9, .7, .2, WHITE)], edges=False)
    eye(p, 188, 100, 3.4, iris="#d82020", pupil="#151210", ring="#f08a2a", ring_w=1.4)
    beak(p, (198, 106), 14, 46, 11, orange, "dagger")


# ==== cockatoos ==================================================================================================================
@bird("palm-cockatoo", "Palm cockatoo", dy=4)
def palm_cockatoo(p):
    """on a branch: big and smoky grey-black, the long backswept crest of narrow feathers, the bare scarlet cheek patch
    that flushes with excitement, the enormous black bill that cannot quite close"""
    blk, red = "#2e3034", "#e0303a"
    branch(p, [(6, 188), (130, 182), (250, 176)], 16)
    F = BF(124, 124, 54, 36, 62)
    tail(p, F(-.88, 0), 106, 66, 26, blk, "square", lines=1)
    legs(p, F(-.1, .6), (130, 170), (136, 182), "#4a4a4e", 6, toes="zygo", toe=14, by=182, dx=8)
    for k, t in enumerate([(102, 30), (106, 18), (114, 8), (124, 4)]):
        p.leaf((148, 50), t, 9, shade(blk, .06 * (k % 2)), round_=.35, width=2.2)
    b = body(p, F, (152, 62, 27, 25), blk, nw=(52, 46))
    wing(p, F(.55, -.6), F(-1.2, -.35), 42, shade(blk, .06), prim=shade(blk, -.15), edges=True, lines=2)
    eye(p, 162, 54, 3.4)
    beak(p, (176, 62), 30, 40, 34, "#141416", "parrot")
    shp(p, [(156, 64), (172, 60), (180, 70), (174, 84), (160, 82)], red, 1.8)


# ==== gamebirds ==================================================================================================================
@bird("partridge", "Grey partridge")
def partridge(p):
    """in the stubble: a plump round little gamebird, the orange face and throat, the grey neck and breast finely
    vermiculated, the dark chestnut horseshoe on the belly, the grey flanks barred chestnut, the brown back streaked
    buff, the short rufous tail"""
    grey, orange, chest, brown = "#9a9a98", "#e08a4a", "#7a3a1e", "#8a6a4a"
    p.shadow(124, 150)
    F = BF(118, 168, 62, 40, 10)
    tail(p, F(-.92, -.1), 182, 26, 24, "#b86a3a", "round", lines=0)
    legs(p, F(.15, .6), (130, 208), (138, 230), "#a8908a", 5, toes="perch", toe=14, dx=12)
    b = body(p, F, (186, 124, 21, 19), grey, nw=(48, 40), profile="plump")
    with b.clip():
        mark(p, [(40, 150), (100, 130), (150, 126), (130, 150), (80, 180)], brown)
        mark(p, [(176, 102), (210, 106), (210, 140), (186, 142), (174, 130)], orange)
        mark(p, [(150, 176), (170, 168), (180, 182), (166, 200), (148, 196)], chest)
        vbars(p, (100, 170, 150, 210), "#b86a3a", gap=9, w=3.4, slant=-4)
    w = wing(p, F(.55, -.7), F(-.95, -.45), 42, brown, shape="round", edges=False)
    with w.clip(): streaks2(p, w.box, "#e0c898", test([w.d], margin=2), L=9, w=1.6, gap=10, slant=-3)
    p.path(w.d, "none", line=outline(brown))
    eye(p, 192, 118, 3)
    beak(p, (204, 124), 16, 12, 9, "#8a8a80", "chicken")


@bird("passenger-pigeon", "Passenger pigeon", note="extinct (1914): the cock", dx=6)
def passenger_pigeon(p):
    """the cock on a branch: a slender long-tailed pigeon, the slate-blue head and back, the rosy-copper breast fading
    to white under the tail, the iridescent bronze-violet patch on the neck side, the black spots on the wing coverts,
    the long pointed tail with white edges, the red eye, the small black bill, red legs"""
    slate, rose = "#6a7a94", "#c46a50"
    branch(p, [(6, 182), (130, 176), (250, 170)], 13)
    F = BF(130, 128, 52, 26, 22)
    tail(p, F(-.9, 0), 160, 92, 22, slate, "point", lines=1, edge=WHITE)
    legs(p, F(.1, .6), (138, 164), (142, 176), "#d83a3a", 4, toes="perch", toe=11, by=176, dx=8)
    b = body(p, F, (184, 88, 17, 15), slate, nw=(34, 28), profile="slim")
    with b.clip():
        mark(p, [(150, 98), (180, 96), (206, 104), (190, 140), (150, 160), (130, 158)], rose)
        mark(p, [(80, 150), (130, 150), (126, 170), (80, 170)], WHITE)
        mark(p, [(168, 92), (180, 94), (180, 104), (168, 104)], "#8a5aa0")
    w = wing(p, F(.62, -.55), F(-1.3, -.25), 32, slate, prim=shade(slate, -.3), edges=False)
    with w.clip(): dots(p, [w.W(.18, .3), w.W(.3, .5), w.W(.4, .28), w.W(.22, .62)], 2.2, BLK)
    p.path(w.d, "none", line=outline(slate))
    eye(p, 188, 84, 3.2, iris="#d82020", pupil="#151210")
    beak(p, (198, 90), 10, 14, 7, BLK, "thin")


@bird("peacock", "Indian peafowl", note="the cock, the train trailing")
def peacock(p):
    """the cock walking: the brilliant blue neck and breast, the fan crest of bare-shafted plumes tipped blue, the white
    face stripes, the barred buff wing and the chestnut primaries; the bronze-green train twice the bird's length
    trailing low along the ground behind, its edge feathery, rows of eyes growing larger toward its end"""
    blue, green, buff = "#1e4ab0", "#4e7a34", "#c8b088"
    p.shadow(128, 240)
    edge = []
    for i in range(29):
        t = i / 28
        x = 150 - t * 140
        y = 166 + 52 * t ** 1.2 - 2.2 * abs(math.sin(t * math.pi * 7))
        edge.append((x, y))
    train = rsmooth(edge + [(8, 226), (16, 232), (80, 232), (150, 216), (162, 196)], t=.8)
    p.path(train, green)
    with p.clip(train):
        line(p, [(150, 190), (90, 210), (20, 226)], shade(green, -.25), 1.4)
        cs = []
        for i in range(6):
            t = i / 5
            x, r = 140 - t * 116, 4.5 + t * 3.5
            cs.append(((x, 184 + t * 32 - 3), r))
            if i % 2: cs.append(((x + 6, 200 + t * 26), r * .9))
        for r0 in sorted(set(round(r, 1) for _, r in cs)):
            eyespots(p, [c for c, r in cs if round(r, 1) == r0], r0, ["#c8a040", "#3a9a6a", "#2a5ac0", "#141a40"])
    p.path(train, "none", line=outline(green))
    F = BF(178, 172, 38, 24, 24)
    legs(p, F(.1, .6), (182, 208), (188, 230), "#9a9aa0", 5, toes="perch", toe=15, dx=12)
    b = body(p, F, (224, 94, 12, 11), blue, neck=[F(.7, -.4), (212, 130), (218, 106), (222, 96)], nw=(30, 18, 15, 13))
    with b.clip():
        line(p, [(218, 88), (232, 88)], WHITE, 2.4)
        line(p, [(220, 100), (230, 100)], WHITE, 2.4)
    for k in range(5):
        line(p, [(220, 84), (210 + k * 4, 60 - k * 1.5)], "#1a2a3a", 1.4)
    dots(p, [(210 + k * 4, 60 - k * 1.5) for k in range(5)], 3, blue)
    w = wing(p, F(.62, -.6), F(-1.2, -.25), 30, buff, prim="#a8582a", prim_from=.6, edges=False)
    with w.clip(): bars(p, w.box, "#4a3a2a", gap=6, w=1.6, slant=-8)
    p.path(w.d, "none", line=outline(buff))
    eye(p, 226, 92, 2.6)
    beak(p, (234, 96), 12, 11, 8, "#c8b8a0", "chicken")


# ==== pelicans and penguins =======================================================================================================
@bird("pelican", "Great white pelican")
def pelican(p):
    """standing: big and white with a blush of pink, the long flat bill hooked at the tip, the loose yellow-orange skin
    pouch slung under the whole lower mandible and running back into the throat, the bare pink-yellow skin round the
    eye, the black flight feathers along the folded wing, short pinkish legs and big webbed orange feet"""
    white, pink, sack = "#f6eeea", "#f0d0c8", "#f6d68a"
    p.shadow(116, 150)
    F = BF(108, 160, 66, 40, 18)
    tail(p, F(-.92, -.05), 186, 26, 24, white, "round", lines=0)
    legs(p, F(.1, .6), (118, 210), (124, 230), "#f0a040", 7, toes="web", toe=22, dx=14)
    b = body(p, F, (164, 82, 18, 16), white, neck=[F(.72, -.4), (150, 122), (158, 96), (164, 84)], nw=(42, 24, 20, 18))
    with b.clip():
        mark(p, [(60, 140), (120, 130), (170, 140), (170, 200), (60, 200)], pink, opacity=.6)
        mark(p, [(150, 140), (176, 140), (176, 160), (150, 160)], "#f4e0a0")
    wing(p, F(.62, -.6), F(-1.2, -.25), 44, white, prim=BLK, prim_from=.5, edges=False)
    sd = rsmooth([(164, 92), (232, 104, 0), (222, 116), (200, 130), (178, 130), (162, 118), (156, 104)], t=.8)
    p.path(sd, sack, line=outline(sack), width=2.2)
    with p.clip(sd):
        line(p, [(160, 120), (182, 132), (206, 128), (228, 112)], "#d89a48", 5)
        line(p, [(170, 104), (200, 112)], shade(sack, -.1), 1.4)
    shp(p, [(160, 74), (176, 72), (184, 84), (172, 90), (160, 86)], "#f4c8a0", 1.6)
    beak(p, (176, 84), 14, 64, 11, "#e8bca8", "seabird", lo=sack, tip="#e86a3a", tip_from=.88)
    eye(p, 170, 80, 2.8, iris="#a8202a", pupil="#151210")


@bird("penguin", "King penguin")
def penguin(p):
    """standing upright: the black head, the orange comma of each ear patch running down to the golden upper breast,
    the silky white belly, the silver-grey back edged black down the side, the stiff narrow flipper, the long slender
    bill, black with the orange stripe on the lower mandible; the short black legs and feet"""
    silver, orange, gold = "#8a96a4", "#f28a1a", "#f8d050"
    p.shadow(124, 110)
    F = BF(122, 150, 74, 40, 86)
    tail(p, F(-.95, -.1), 120, 16, 16, BLK, "point", lines=0)
    legs(p, F(-.88, .3), (126, 226), (130, 230), "#2a2a2c", 6, toes="web", toe=18, dx=12)
    b = body(p, F, (130, 56, 22, 19), WHITE, nw=(44, 40), profile="egg")
    with b.clip():
        mark(p, [(80, 40), (118, 60), (126, 90), (120, 150), (110, 220), (80, 230)], silver)
        line(p, [(118, 72), (124, 130), (116, 220)], BLK, 3)
        mark(p, [(100, 20), (170, 20), (166, 74), (148, 82), (132, 80), (110, 70)], BLK)
        mark(p, [(142, 80), (160, 74), (170, 104), (156, 120), (142, 106)], gold)
        mark(p, [(122, 54), (132, 52), (140, 70), (146, 86), (138, 88), (126, 70)], orange)
    strand(p, [F(.5, -.55), F(.05, -.7), F(-.4, -.62)], (18, 15, 6), shade(BLK, .1), tip=True)
    eye(p, 138, 50, 2.8)
    T = beak(p, (148, 58), 14, 44, 9, BLK, "dagger", curve=.06, lo=orange)


@bird("pheasant", "Common pheasant")
def pheasant(p):
    """the cock: copper and gold, each feather edged dark (scalloped), the bottle-green head with the red wattled face
    and the short ear tufts, the white collar, the long tapering tail barred black, the short horn bill, grey legs"""
    copper, gold, green, red = "#c0642a", "#d89a3a", "#1e4a3a", "#e0302a"
    p.shadow(146, 130)
    d, T = tail(p, (110, 150), 192, 100, 24, gold, "point", lines=0)
    with p.clip(d):
        for k in range(1, 9): line(p, [T(k * .1, -.6), T(k * .1 + .02, .6)], "#3a2a1a", 1.8)
    p.path(d, "none", line=outline(gold))
    F = BF(144, 158, 50, 32, 16)
    legs(p, F(.1, .6), (152, 204), (158, 230), "#8a8a90", 5, toes="perch", toe=16, dx=12)
    b = body(p, F, (204, 106, 18, 16), copper, nw=(38, 30))
    with b.clip():
        scales2(p, (100, 130, 200, 196), "#4a2414", test(b.ds[:1], [wing_d(F(.6, -.55), F(-1.05, -.3), 40)]), r=5, w=1.6)
        mark(p, [(180, 80), (230, 80), (230, 128), (200, 128), (186, 120)], green)
        line(p, [(184, 124), (194, 130), (206, 128)], WHITE, 4.6)
    wing(p, F(.6, -.55), F(-1.05, -.3), 40, gold, prim="#8a6a4a", cov=mix(gold, "#a0a8a0", .5), cov_to=.3, edges=True, lines=2)
    shp(p, [(204, 96), (216, 96), (218, 112), (206, 112)], red, 1.8)
    p.leaf((200, 96), (192, 86), 5, green, width=1.6)
    eye(p, 210, 102, 2.8, iris="#e8c860", pupil="#151210")
    beak(p, (218, 108), 14, 13, 9, "#d8c8a0", "chicken")
