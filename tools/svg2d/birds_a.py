"""birds_a.py -- the 2D birds, first batch (albatross .. great crested grebe), drawn on birdlib's anatomy. Side view
facing right, standing on GROUND or perching on a short branch (a few in flight or display: see their notes); posture
by kind -- the upright raptor, the level wader, the crouched gamebird; the field marks (bill shape and colour, eye ring,
wing bars, crest, tail shape) big and true."""
import math
from core import GROUND, asset, shade, mix, outline
from birdlib import (compact, oval, leaf, patch, shaggy_pts, rsmooth, BF, LF, body, wing, spread_wing, tail, streamer, leg, legs, beak, nostril, eye, crest, comb, wattle,
                     mark, shp, line, strand, tube, bars, vbars, spots, scales, streaks, vermic, branch, water, pool, rock, ell,
                     lerp, uclip)

G = GROUND
B = "animals/birds/"
K = "creatures/birds/"


def bird(id_, title, note=None, dx=0, dy=0):
    """register animals/birds/<id_> (its 3-D key creatures/birds/<id_>); dx, dy shift the whole picture"""
    def wrap(fn):
        def draw(p):
            if not (dx or dy): fn(p)
            else:
                with p.group("translate(%d,%d)" % (dx, dy)): fn(p)
            compact(p)
        asset(B + id_, title, three_d=K + id_, **({"note": note} if note else {}))(draw)
        return fn
    return wrap


@bird("albatross", "Wandering albatross", note="shown gliding, seen from above: the long narrow wings")
def albatross(p):
    """the wandering albatross gliding, seen from above: the extremely long, narrow wings held straight out sideways --
    the inner wing level to the wrist, only the hand swept a little back -- white over the coverts with the black tips
    and trailing edge; the white body, the rounded head with the big pink bill straight forward, the short rounded
    white tail with the pink feet trailing just past it"""
    white, blk, pink = "#f6f6f2", "#26282c", "#eab0a0"
    for y in (121, 133):
        shp(p, [(58, y - 3), (72, y - 3), (74, y + 3), (58, y + 3), (52, y)], pink, 2)
    tail(p, (96, 127), 180, 24, 26, white, "round", lines=0)
    up = [(160, 120), (166, 84), (168, 50), (160, 24), (142, 4, 0), (136, 22), (140, 52), (138, 86), (132, 120)]
    for pts in (up, [(x, 256 - y, *r) for x, y, *r in up]):
        d = shp(p, pts, white, t=.8)
        with p.clip(d):
            top = pts[4][1] < 128
            mark(p, [(100, 30 if top else 226), (200, 30 if top else 226), (200, 0 if top else 256), (100, 0 if top else 256)], blk)
            p.stroke(rsmooth([(x - 2, y) for x, y, *r in pts[5:]], closed=False), blk, 14)
        p.path(d, "none", line=outline(white))
    F = BF(140, 127, 50, 17, 0)
    body(p, F, (190, 127, 15, 14), white, profile="slim", neck=False)
    eye(p, 192, 119, 2.4); eye(p, 192, 135, 2.4)
    T = beak(p, (200, 127), 0, 32, 12, pink, "seabird", tip="#e8d090", tip_from=.82)
    nostril(p, T, .3, -.2, pink)


@bird("avocet", "Avocet")
def avocet(p):
    """the pied avocet wading: white, the black cap down the hindneck, black bands over the back and wing, black wing
    tips; the long fine up-curved black bill; long blue-grey legs"""
    white, blk, bl = "#f6f6f2", "#18181a", "#7fa4bc"
    p.shadow(116, 110)
    F = BF(98, 122, 60, 28, 6)
    tail(p, F(-.92, -.05), 186, 24, 14, white, "point", lines=0)
    legs(p, F(.05, .6), (104, 180), (112, 230), bl, 4.5, toes="wader", toe=18, dx=14)
    b = body(p, F, (174, 62, 15, 13), white, neck=[F(.72, -.3), (166, 90), (170, 70)], nw=(26, 18), profile="slim")
    with b.clip():
        mark(p, [(156, 40), (196, 46), (190, 62), (172, 68), (164, 90), (158, 104), (150, 98), (154, 66)], blk)
    wing(p, F(.62, -.6), F(-1.3, -.32), 34, white, prim=blk, bars=[(.02, .55, .18, .2, blk), (.2, .62, .56, .16, blk)], edges=False)
    eye(p, 178, 60, 3, iris="#3a2a22")
    beak(p, (186, 64), 6, 58, 6.5, blk, "recurved")


@bird("bald-eagle", "Bald eagle")
def bald_eagle(p):
    """the adult perched upright: dark brown body and wings, the snow-white head and white tail, the big hooked yellow
    bill, the pale yellow eye under the brow, yellow feet with black talons"""
    brown, white, yel = "#4a3220", "#f6f4ee", "#f0c030"
    branch(p, [(8, 208), (130, 204), (250, 198)], 16, twig=[(60, 206), (40, 224)])
    F = BF(116, 136, 66, 42, 62)
    tail(p, F(-.85, .05), 112, 66, 30, white, "wedge")
    legs(p, F(-.25, .45), (128, 188), (134, 202), yel, 7, toes="talon", toe=16, by=202, thigh=brown, thigh_w=26, dx=14)
    b = body(p, F, (164, 66, 28, 23, 8), brown, nw=(52, 42))
    with b.clip():
        mark(p, [(116, 30), (200, 30), (214, 84), (176, 96), (148, 112), (130, 106), (124, 66)], white)
    wing(p, F(.6, -.55), F(-1.35, -.35), 54, shade(brown, .06), prim=shade(brown, -.2), cov=shade(brown, .14))
    eye(p, 174, 60, 4.4, iris="#efe6a0", pupil="#151210")
    line(p, [(164, 52), (175, 51), (186, 56)], outline(white), 2.6)
    beak(p, (186, 68), 10, 34, 24, yel, "hook")


@bird("bearded-vulture", "Bearded vulture")
def bearded_vulture(p):
    """the lammergeier on a rock: rusty-orange head, neck and underparts, the slate-grey back and long wings with pale
    shaft streaks, the long wedge tail; the cream crown, the black mask through the eye into the bristly black beard,
    the scarlet eye ring; feathered legs"""
    orange, slate, cream, blk = "#d98a4a", "#3e424a", "#ecdcc0", "#1a1a1c"
    rock(p, 30, 236, 188)
    F = BF(126, 126, 62, 34, 58)
    tail(p, F(-.85, 0), 104, 72, 30, shade(slate, -.08), "wedge")
    legs(p, F(-.3, .45), (130, 170), (136, 188), "#6a6460", 6, toes="talon", toe=14, by=188, thigh=orange, thigh_w=22, dx=12)
    b = body(p, F, (162, 58, 22, 18, 6), orange, nw=(44, 34))
    with b.clip():
        mark(p, [(136, 30), (196, 34), (196, 56), (170, 58), (146, 70)], cream)
        mark(p, [(158, 56), (182, 52), (190, 60), (168, 64), (150, 70)], blk)
    w = wing(p, F(.62, -.5), F(-1.45, -.28), 46, slate, prim=shade(slate, -.15), cov=shade(slate, .08))
    with w.clip():
        for i in range(5):
            u = .15 + i * .14
            line(p, [w.W(u, .25), w.W(u + .1, .7)], "#a8acb4", 1.6)
    p.path(w.d, "none", line=outline(slate))
    eye(p, 174, 56, 3.4, iris="#f4ecd8", pupil="#151210", ring="#e02a2a", ring_w=2)
    T = beak(p, (182, 62), 14, 26, 13, "#8a8278", "hook")
    for i in range(3):
        leaf(p, (182 + i * 3, 68), (184 + i * 5, 84 - i), 5, blk, width=1.4)


@bird("bee-eater", "European bee-eater")
def bee_eater(p):
    """slim, on a twig: the chestnut crown, nape and back, golden shoulders, the bright yellow throat edged black, the
    black mask, turquoise breast and belly, green-blue wings and the pointed tail with its two central pins; the long,
    slender, down-curved black bill"""
    turq, chest, gold, yel, blk, green = "#3ab0c0", "#a04a22", "#e0b030", "#f2d02a", "#141414", "#4aa070"
    branch(p, [(6, 182), (130, 178), (250, 170)], 12, leaves=[((200, 174), (226, 196), 14)])
    F = BF(116, 132, 56, 26, 32)
    tail(p, F(-.88, 0), 142, 66, 18, green, "point", lines=1)
    streamer(p, F(-.88, 0), [(40, 188), (20, 208)], 5, green)
    legs(p, F(.1, .6), (124, 168), (130, 178), "#7a5a4a", 4, toes="perch", toe=10, by=178, dx=8)
    b = body(p, F, (172, 90, 21, 18, 6), turq, nw=(36, 30), profile="slim")
    with b.clip():
        mark(p, [(60, 100), (120, 84), (152, 62), (196, 66), (196, 84), (160, 88), (140, 112), (80, 130)], chest)
        mark(p, [(166, 98), (194, 92), (198, 110), (176, 118), (160, 112)], yel)
        line(p, [(160, 112), (176, 120), (198, 112)], blk, 3)
        mark(p, [(150, 86), (194, 84), (196, 92), (172, 96), (150, 96)], blk)
    wing(p, F(.6, -.55), F(-1.3, -.2), 34, green, cov=gold, cov_to=.4, prim="#2a8a8a", edges=True, lines=2)
    eye(p, 178, 88, 3.2, iris="#c8202a", pupil="#151210")
    beak(p, (190, 92), 10, 40, 9, blk, "decurved", curve=.14)


@bird("bird-of-paradise", "Greater bird-of-paradise", note="the cock in display: the golden plumes raised in a fountain")
def bird_of_paradise(p):
    """the greater bird-of-paradise cock displaying on a branch: maroon-brown, the golden-yellow crown and nape, the
    iridescent emerald face and throat, the pale blue bill; from under the wings the cascade of filmy golden plumes
    raised over the back and falling behind; two long wire tail streamers"""
    maroon, gold, pale, green = "#5a2a1c", "#f0c040", "#f8e8a8", "#1e7a4a"
    branch(p, [(6, 196), (130, 190), (250, 186)], 14)
    for pts in ([(112, 158), (70, 200), (60, 238)], [(112, 158), (86, 206), (92, 244)]):
        line(p, pts, "#2a1410", 2.2)
    for i, (tx, ty) in enumerate([(70, 22), (40, 34), (20, 60), (10, 92), (12, 124), (24, 154), (46, 176)]):
        q = [(126, 146), ((126 + tx) / 2 + 6, (146 + ty) / 2 - 22), (tx, ty)]
        strand(p, q, (16, 22, 0), mix(gold, "#c87028", .15 * (i % 2)), tip=True)
        line(p, [lerp(q[1], q[2], .2), lerp(q[1], q[2], .85)], pale, 3)
    F = BF(150, 150, 40, 26, 22)
    legs(p, F(.1, .6), (156, 180), (160, 190), "#8a98a8", 4.5, toes="perch", toe=12, by=190, dx=8)
    b = body(p, F, (192, 116, 19, 17), maroon, nw=(36, 30))
    with b.clip():
        mark(p, [(160, 92), (210, 96), (206, 112), (190, 112), (178, 132), (162, 132)], gold)
        mark(p, [(192, 112), (216, 106), (214, 130), (196, 140), (184, 132)], green)
    wing(p, F(.6, -.55), F(-1.2, -.3), 30, shade(maroon, .06), prim=shade(maroon, -.15), edges=False)
    eye(p, 198, 112, 3, iris="#f0d040", pupil="#151210")
    beak(p, (208, 116), 8, 22, 10, "#9ab0c0", "heavy")


@bird("black-grouse", "Black grouse")
def black_grouse(p):
    """the cock at the lek, low and crouched: glossy blue-black, the scarlet comb over the eye, the white wing bar and
    shoulder spot; the white undertail fanned up like a powder puff, joined to the body in front of the tail, and
    behind it the black lyre -- a broad fan whose two outer feathers curve outward and down into curls"""
    blk, white, red = "#1c1e2c", "#f4f4f2", "#e02a2a"
    p.shadow(130, 170)
    strand(p, [(44, 92), (24, 80), (8, 90), (10, 106), (22, 108)], (12, 9, 6, 5, 4), blk)
    strand(p, [(96, 86), (118, 68), (136, 74), (138, 92), (126, 96)], (12, 9, 6, 5, 4), blk)
    shp(p, [(88, 156), (46, 120), (34, 92), (50, 76), (74, 70), (100, 78), (112, 104), (102, 150)], blk)
    puff = []
    for k in range(13):
        a = math.radians(150 + k * 20)
        r = 30 if k % 2 else 25
        puff.append((84 + r * math.cos(a), 140 + r * .95 * math.sin(a)))
    shp(p, [(104, 168), (64, 164)] + puff[2:-1] + [(112, 140)], white, 2.6)
    F = BF(130, 168, 64, 38, 10)
    legs(p, F(.1, .6), (142, 210), (150, 230), "#5a5450", 6, toes="feathered", thigh="#2a2a32", thigh_w=16, toe=16, dx=14)
    b = body(p, F, (196, 120, 21, 19), blk, nw=(48, 34), profile="plump")
    with b.clip():
        mark(p, [(152, 130), (186, 130), (196, 160), (166, 176)], "#2a3866", opacity=.6)
    wing(p, F(.62, -.6), F(-1.05, -.45), 44, shade(blk, .1), prim="#3a3a42", bars=[(.05, .6, .62, .2, white)], edges=False, shape="round")
    oval(p, 164, 144, 5, 4, white, width=2)
    shp(p, [(190, 112), (200, 103), (211, 108), (206, 116), (194, 116)], red, 2.2)
    eye(p, 202, 118, 3)
    beak(p, (214, 124), 14, 14, 11, "#2a2a2a", "chicken")


@bird("blackbird", "Blackbird")
def blackbird(p):
    """the cock on the lawn: all black, a little glossy, the orange-yellow bill and the yellow ring round the eye, the
    long tail, slim dark legs"""
    blk, gold = "#1e1d1f", "#f0a820"
    p.shadow(134, 130)
    F = BF(132, 150, 60, 36, 24)
    tail(p, F(-.9, -.05), 190, 66, 22, blk, "round")
    legs(p, F(.1, .6), (138, 204), (148, 230), "#4a3a30", 5, toes="perch", toe=16)
    body(p, F, (196, 104, 24, 22), blk)
    wing(p, F(.62, -.45), F(-1.25, -.25), 46, shade(blk, .1), prim=shade(blk, -.1))
    eye(p, 200, 100, 4.2, ring=gold, ring_w=2.4)
    beak(p, (214, 106), 8, 28, 13, gold, "thin")


@bird("blue-footed-booby", "Blue-footed booby", note="one foot raised, as in its strutting dance")
def blue_footed_booby(p):
    """on the rocks, one bright blue webbed foot raised: brown back and wings scaled paler, white below, the pale
    streaked head and neck, the long blue-grey dagger of a bill, the pale yellow eye"""
    white, brown, head, blue = "#f6f4ee", "#5e4834", "#d6c8b2", "#2ab0d6"
    p.shadow(122, 120)
    F = BF(114, 146, 58, 34, 42)
    tail(p, F(-.88, 0), 148, 52, 22, "#3e3024", "wedge")
    leg(p, F(-.2, .6), (116, 206), (120, 230), shade(blue, -.2), 6, toes="web", toe=30)
    leg(p, F(.1, .65), (150, 196), (160, 206), blue, 6, toes="web", toe=30, gy=208)
    b = body(p, F, (162, 82, 21, 19), white, nw=(42, 32))
    with b.clip():
        mark(p, [(120, 60), (200, 58), (196, 104), (172, 118), (140, 126), (128, 100)], head)
        streaks(p, (124, 60, 196, 120), shade(head, -.35), L=6, w=1.4, gap=8)
    w = wing(p, F(.62, -.55), F(-1.3, -.3), 50, brown, prim=shade(brown, -.25), edges=False)
    with w.clip(): scales(p, w.box, shade(brown, .3), r=7)
    p.path(w.d, "none", line=outline(brown))
    eye(p, 168, 78, 3.6, iris="#f0e080", pupil="#151210")
    mark(p, [(172, 82), (184, 80), (184, 92), (174, 94)], "#4a5a70")
    T = beak(p, (178, 86), 22, 46, 14, "#7e9cb4", "dagger")


@bird("blue-jay", "Blue jay")
def blue_jay(p):
    """on a branch: bright blue above with the pointed crest, the greyish-white face and underparts, the black
    necklace round the throat; the wings and long tail barred black, white wing bar and tail corners; black bill"""
    blue, pale, blk, white = "#3e72c4", "#e8eaee", "#18181a", "#f8f8f8"
    branch(p, [(6, 186), (130, 182), (250, 176)], 14, twig=[(190, 180), (220, 160)])
    F = BF(116, 128, 54, 32, 36)
    d, T = tail(p, F(-.88, 0), 126, 84, 22, blue, "round", lines=0)
    with p.clip(d):
        for k in range(1, 8): line(p, [T(k * .12, -.6), T(k * .12, .6)], blk, 2)
        mark(p, [T(.86, -1), T(1.2, -1), T(1.2, 1), T(.86, 1)], white)
    p.path(d, "none", line=outline(blue))
    legs(p, F(.1, .6), (124, 168), (130, 182), "#26262a", 4.5, toes="perch", toe=12, by=182, dx=8)
    b = body(p, F, (170, 82, 23, 21), pale, nw=(42, 36), extra=[rsmooth([(152, 74), (138, 42, 0), (166, 58), (176, 62), (168, 76)])])
    with b.clip():
        mark(p, [(60, 120), (120, 70), (136, 36), (190, 58), (188, 74), (168, 72), (160, 96), (130, 120), (100, 150)], blue)
        line(p, [(150, 86), (160, 104), (178, 110), (196, 102), (200, 92)], blk, 4)
        line(p, [(184, 82), (196, 80)], blk, 3)
    w = wing(p, F(.6, -.55), F(-1.3, -.3), 36, blue, prim="#2a5aa8", bars=[(.05, .5, .5, .1, white), (.2, .6, .82, .12, white)], edges=False)
    with w.clip():
        for k in range(2, 7): line(p, [w.W(k * .1, .45), w.W(k * .1 + .02, 1)], blk, 1.8)
    p.path(w.d, "none", line=outline(blue))
    eye(p, 176, 78, 3.4)
    beak(p, (190, 84), 8, 22, 11, blk, "heavy")


@bird("budgie", "Budgerigar")
def budgie(p):
    """the wild-type cock on a twig: grass-green below, the yellow face with the throat spots and the violet cheek
    patch, crown, nape, back and wings barred black on yellow, the long blue tail, the blue cere over the small
    hooked bill"""
    green, yel, blk, blue = "#6ec24a", "#f2e03a", "#1c1c1c", "#2a4aa0"
    branch(p, [(6, 168), (130, 162), (250, 156)], 13, leaves=[((60, 168), (34, 196), 14)])
    F = BF(124, 116, 48, 30, 66)
    tail(p, F(-.85, 0), 104, 100, 16, blue, "point", lines=1)
    legs(p, F(-.1, .6), (130, 150), (136, 160), "#8a8aa0", 4.5, toes="zygo", toe=12, by=160, dx=8)
    b = body(p, F, (150, 62, 24, 22), green, nw=(40, 38))
    with b.clip():
        with patch(p, [(110, 28), (196, 28), (192, 72), (170, 90), (150, 92), (124, 80)], yel):
            bars(p, (100, 36, 160, 120), blk, gap=5, w=1.8, slant=10)
        mark(p, [(156, 38), (186, 40), (192, 74), (176, 90), (160, 90), (150, 66)], yel)
        oval(p, 167, 69, 3.5, 4.5, "#6a4ab0", line=False)
        for x, y in ((150, 82), (158, 80), (165, 76)): p.circle(x, y, 2.4, blk, line=False)
    wing(p, F(.55, -.55), F(-1.3, -.3), 32, yel, prim=shade(green, -.2), rows=[(.15, blk), (.4, blk), (.65, blk)], edges=False)
    eye(p, 164, 54, 3.4, ring="#f4f0d8", ring_w=1.4)
    beak(p, (172, 64), 22, 13, 14, "#c8b880", "parrot", cere=blue, cere_to=.32)


@bird("bullfinch", "Bullfinch")
def bullfinch(p):
    """the cock on a twig: plump and bull-necked, the glossy black cap round the stubby black bill to the chin, rose-red
    cheeks and breast, the blue-grey back, black wings with the broad pale wing bar, the white rump, black tail"""
    rose, grey, blk, white = "#e25a4e", "#8c8a92", "#161618", "#f2f0ec"
    branch(p, [(6, 190), (130, 186), (250, 180)], 14, leaves=[((70, 188), (50, 214), 14)])
    F = BF(118, 132, 56, 42, 26)
    tail(p, F(-.85, -.05), 148, 64, 22, blk, "notch", lines=1)
    legs(p, F(.15, .6), (124, 176), (130, 186), "#5a4a48", 4.5, toes="perch", toe=12, by=186, dx=8)
    b = body(p, F, (170, 90, 28, 26), rose, nw=(64, 54), profile="plump")
    with b.clip():
        mark(p, [(40, 120), (90, 90), (140, 70), (160, 92), (120, 118), (80, 150)], grey)
        mark(p, [(60, 150), (90, 160), (100, 190), (60, 190)], white)
        mark(p, [(130, 70), (170, 56), (200, 64), (204, 98), (192, 106), (186, 92), (166, 88), (148, 88)], blk)
    wing(p, F(.55, -.6), F(-1.15, -.35), 42, blk, cov=grey, cov_to=.3, bars=[(.02, .55, .42, .2, "#d8d6d8")], prim="#26262a", edges=False)
    eye(p, 180, 86, 3.6)
    beak(p, (194, 94), 12, 15, 17, blk, "cone")


@bird("bunting", "Yellowhammer", dx=12)
def bunting(p):
    """the yellowhammer cock: the lemon-yellow head and underparts, olive streaks over the crown and cheek, the
    chestnut-washed breast and streaked flanks, the warm brown back streaked dark, the chestnut rump; the long notched
    tail with white outer feathers; the small grey cone of a bill"""
    yel, chest, brown, dark = "#f0d034", "#b8643a", "#a8703e", "#4a3a2e"
    p.shadow(130, 130)
    F = BF(124, 152, 56, 32, 22)
    tail(p, F(-.88, -.1), 190, 66, 22, dark, "notch", lines=1, edge="#e8e4dc")
    legs(p, F(.1, .6), (130, 204), (138, 230), "#c8a090", 4.5, toes="perch", toe=14)
    b = body(p, F, (186, 110, 22, 20), yel)
    with b.clip():
        mark(p, [(40, 140), (90, 120), (150, 110), (140, 140), (80, 170), (50, 178)], chest)
        mark(p, [(136, 130), (180, 124), (176, 150), (140, 156)], mix(yel, chest, .55))
        streaks(p, (120, 150, 170, 184), chest, L=8, w=1.6, gap=10)
        line(p, [(170, 96), (184, 92), (196, 94)], "#7a7a30", 2.4)
        line(p, [(178, 116), (192, 116)], "#7a7a30", 2)
    w = wing(p, F(.6, -.5), F(-1.25, -.3), 40, brown, prim=dark, tert="#8a5a34", edges=True, lines=2)
    with w.clip(): streaks(p, (60, 110, 170, 170), dark, L=8, w=1.8, gap=12)
    p.path(w.d, "none", line=outline(brown))
    eye(p, 192, 106, 3.4)
    beak(p, (206, 112), 8, 14, 11, "#7a7c84", "cone")


@bird("buzzard", "Common buzzard")
def buzzard(p):
    """perched upright on a fence post: dark brown, the pale mottled band across the breast, the round head and short
    hooked dark bill with the yellow cere, the short barred fanned tail, yellow feet"""
    brown, pale, yel = "#5e4029", "#d8c4a0", "#f0c030"
    shp(p, [(110, 176), (150, 176), (152, 234, 0), (108, 234, 0)], "#8a6a4a", t=.2)
    line(p, [(120, 186), (122, 226)], "#5a4430", 1.6)
    F = BF(122, 116, 60, 42, 60)
    d, T = tail(p, F(-.85, 0), 106, 58, 32, shade(brown, .1), "fan", lines=0)
    with p.clip(d): bars(p, (60, 150, 140, 240), shade(brown, -.3), gap=8, w=2.4, slant=-6)
    p.path(d, "none", line=outline(brown))
    legs(p, F(-.25, .45), (128, 166), (132, 178), yel, 6, toes="talon", toe=14, by=178, thigh=brown, thigh_w=22, dx=12)
    b = body(p, F, (160, 50, 26, 23), brown, nw=(52, 44))
    with b.clip():
        mark(p, [(120, 110), (150, 84), (190, 90), (178, 130), (150, 150), (126, 142)], pale)
        streaks(p, (124, 80, 186, 150), brown, L=8, w=2, gap=10)
        mark(p, [(150, 58), (190, 56), (186, 74), (164, 76)], "#7a5a3a")
    wing(p, F(.6, -.55), F(-1.3, -.35), 54, shade(brown, .05), prim=shade(brown, -.2), cov=shade(brown, .18), rows=[(.35, shade(brown, .3))])
    eye(p, 170, 44, 4.2, iris="#6a3a18")
    line(p, [(160, 37), (172, 36), (180, 40)], outline(brown), 2.4)
    beak(p, (182, 52), 14, 22, 17, "#2e2a28", "hook", cere=yel, cere_to=.3)


@bird("canary", "Canary")
def canary(p):
    """the domestic canary on a perch: a small round finch, bright yellow all over, deeper on the wing, the short pink
    horn cone of a bill, a round head, the notched tail, pink legs"""
    yel, deep = "#f4d43c", "#e0b82a"
    branch(p, [(6, 188), (130, 184), (250, 178)], 13, leaves=[((90, 186), (70, 210), 14)])
    F = BF(118, 132, 54, 38, 30)
    tail(p, F(-.86, 0), 144, 66, 22, shade(deep, -.08), "notch", lines=1)
    legs(p, F(.1, .6), (124, 174), (130, 184), "#e2b6a6", 4.5, toes="perch", toe=12, by=184, dx=8)
    b = body(p, F, (170, 88, 27, 25), yel, nw=(60, 50), profile="plump")
    with b.clip():
        mark(p, [(120, 140), (180, 110), (190, 150), (140, 180)], shade(yel, .3))
    wing(p, F(.55, -.6), F(-1.2, -.3), 42, deep, prim=shade(deep, -.12), cov=shade(deep, .12), lines=3)
    eye(p, 180, 84, 3.8)
    beak(p, (196, 92), 10, 15, 14, "#e8c8b0", "cone")


@bird("capercaillie", "Capercaillie", note="the cock displaying: the tail fanned and raised, the head stretched up")
def capercaillie(p):
    """the displaying cock: slate-black, the tail fanned up behind with its white flecks, the head stretched up with the
    beard raised, the ivory hooked bill, the scarlet brow wattle; the glossy bottle-green breast shield, the brown
    wings drooped with a white shoulder spot, the belly flecked white; feathered legs"""
    slate, blk, brown, green, ivory = "#30333a", "#1c1c20", "#6a4a2e", "#1e5a3e", "#ece4cc"
    p.shadow(124, 170)
    fan = [(70, 150), (44, 124), (28, 90), (30, 52), (50, 26), (78, 14), (100, 22), (106, 60), (92, 130)]
    d = shp(p, fan, blk)
    with p.clip(d):
        for k in range(8):
            a = -1.2 + k * .38
            line(p, [(88, 140), (88 + 90 * __import__("math").cos(a + 3.8), 140 + 90 * __import__("math").sin(a + 3.8))], outline(blk), 1.6)
        spots(p, (20, 10, 110, 70), "#e8e4dc", r=2.2, gap=11)
    p.path(d, "none", line=outline(blk))
    F = BF(126, 162, 66, 42, 18)
    shp(p, [(70, 160), (96, 170), (90, 190), (66, 184)], "#e8e4dc", 2.4)
    legs(p, F(.05, .65), (136, 206), (144, 230), "#6a645c", 7, toes="feathered", thigh="#3a3a3c", thigh_w=20, toe=18, dx=16)
    b = body(p, F, (192, 74, 20, 18, -20), slate, neck=[F(.6, -.4), (186, 112), (190, 84)], nw=(56, 40, 32), profile="plump")
    with b.clip():
        mark(p, [(150, 120), (190, 112), (204, 140), (186, 182), (156, 176)], green)
        mark(p, [(80, 190), (150, 186), (180, 200), (90, 214)], blk)
        spots(p, (90, 184, 170, 210), "#e8e4dc", r=1.8, gap=10)
        vermic(p, (160, 70, 210, 120), shade(slate, .2), gap=5)
    wing(p, F(.5, -.6), F(-1.2, -.2), 50, brown, prim=shade(brown, -.25), shape="round", lines=3)
    oval(p, 150, 140, 5, 4, "#f4f2ee", width=2)
    for i in range(5):
        leaf(p, (186 + i * 3, 86), (178 + i * 5, 110 + i * 2), 6, blk, width=1.6)
    shp(p, [(186, 64), (196, 58), (206, 64), (196, 70)], "#e02a2a", 2)
    eye(p, 196, 70, 3)
    beak(p, (206, 72), -24, 22, 16, ivory, "chicken")


@bird("caracara", "Crested caracara")
def caracara(p):
    """striding on long yellow legs: a black body, the black cap with its short shaggy crest, the bare orange-red face,
    the deep hooked pale blue-white bill, the white cheeks, throat and neck, the breast barred black on white; the
    white tail barred black with a broad black end, pale primaries"""
    blk, white, red, bill = "#22201e", "#f2ece0", "#e85a2a", "#c8d4dc"
    p.shadow(118, 150)
    F = BF(116, 130, 56, 34, 26)
    d, T = tail(p, F(-.88, 0), 164, 56, 24, white, "square", lines=0, tip=blk, tip_w=.3)
    with p.clip(d):
        for k in range(1, 6): line(p, [T(k * .12, -.7), T(k * .12, .7)], blk, 2.4)
    p.path(d, "none", line=outline(white))
    leg(p, F(-.1, .6), (100, 182), (92, 230), shade("#f0c030", -.25), 6, toes="perch", toe=16)
    leg(p, F(.1, .6), (122, 184), (134, 230), "#f0c030", 6, toes="perch", toe=16)
    b = body(p, F, (178, 68, 23, 21), blk, nw=(44, 36), extra=[rsmooth([(164, 50), (144, 48, 0), (150, 58), (162, 66)])])
    with b.clip():
        mark(p, [(134, 80), (164, 66), (204, 70), (200, 100), (174, 128), (154, 140), (134, 120)], white)
        bars(p, (124, 110, 184, 150), blk, gap=7, w=2.6, slant=-8)
        mark(p, [(140, 40), (200, 44), (196, 58), (174, 58), (150, 70)], blk)
        mark(p, [(180, 58), (202, 58), (204, 76), (184, 76)], red)
    w = wing(p, F(.62, -.5), F(-1.25, -.3), 40, blk, prim=mix(white, blk, .3), edges=False)
    with w.clip(): bars(p, w.box, blk, gap=6, w=1.6, slant=6)
    p.path(w.d, "none", line=outline(blk))
    eye(p, 186, 64, 3.4, iris="#5a3a1a")
    beak(p, (200, 70), 14, 30, 20, bill, "hook", cere=red, cere_to=.2)


@bird("cardinal", "Northern cardinal")
def cardinal(p):
    """the cock on a branch: red all over, duller on the back and wings, the tall pointed crest, the black mask round
    the big coral-red cone of a bill to the chin; the long tail"""
    red, dull, blk, bill = "#d42a30", "#a8242a", "#18181a", "#ee6a2e"
    branch(p, [(6, 190), (130, 186), (250, 180)], 14, twig=[(60, 188), (34, 168)], leaves=[((36, 170), (14, 150), 14)])
    F = BF(118, 132, 54, 34, 34)
    tail(p, F(-.86, 0), 130, 78, 24, shade(dull, -.1), "round", lines=2)
    legs(p, F(.1, .6), (126, 176), (132, 186), "#a8807a", 4.5, toes="perch", toe=12, by=186, dx=8)
    b = body(p, F, (172, 86, 24, 22), red, nw=(46, 38),
             extra=[__import__("birdlib").rsmooth([(150, 76), (142, 36, 0), (170, 58), (182, 66), (168, 80)])])
    with b.clip():
        mark(p, [(168, 84), (196, 80), (204, 100), (184, 112), (172, 100)], blk)
    wing(p, F(.55, -.55), F(-1.25, -.3), 38, dull, prim=shade(dull, -.15), cov=shade(dull, .1), lines=2)
    eye(p, 182, 82, 3.4)
    beak(p, (194, 90), 10, 18, 17, bill, "cone")


@bird("cassowary", "Southern cassowary")
def cassowary(p):
    """standing in the forest: the great black body under coarse hair-like plumage hanging in locks, the bare bright
    blue neck and head, purple-red at the nape, the two red wattles hanging from the throat, the tall brown casque;
    thick grey legs with the long dagger claw on the inner toe"""
    blk, blue, red, casque = "#18181a", "#2d6ac8", "#d82a2a", "#8a6a44"
    p.shadow(122, 150)
    F = BF(110, 112, 64, 44, 10)
    legs(p, F(.05, .6), (112, 180), (124, 230), "#68705e", 12, toes="ratite", toe=28, dx=18)
    b = body(p, F, (196, 54, 14, 13), blk, neck=[F(.82, -.2), (172, 86), (186, 62)], nw=(40, 22, 20),
             body_pts=shaggy_pts(F, n=20, depth=.32))
    with b.clip():
        mark(p, [(150, 110), (164, 80), (182, 46), (214, 50), (204, 70), (186, 96), (178, 130), (160, 140)], blue)
        mark(p, [(164, 82), (178, 60), (184, 70), (172, 96)], "#8a2a6a")
        p.stroke("".join("M%d,%d l-6,%d" % (50 + k * 14, 96 + k % 2 * 8, 40 + k % 3 * 6) for k in range(9)), "#3a3a3e", 1.6)
    shp(p, [(186, 46), (182, 22), (192, 6, 0), (204, 24), (206, 46)], casque, t=.8)
    for x, L in ((184, 26), (192, 20)): leaf(p, (x, 70), (x - 2, 70 + L), 9, red, width=2)
    eye(p, 198, 52, 3, iris="#a04a20", pupil="#151210")
    beak(p, (206, 58), 12, 22, 11, "#1c1c1c", "heavy")


@bird("chaffinch", "Chaffinch")
def chaffinch(p):
    """the cock on the ground: the slate-blue crown and nape, the rusty-pink face and breast, the chestnut back and
    green rump; black wings with the big white shoulder patch and the white wing bar, the white outer tail feathers;
    the blue-grey cone of a bill"""
    pink, slate, chest, green, blk, white = "#d4927c", "#5e7290", "#8a5e44", "#7a9a50", "#26262a", "#f8f8f6"
    p.shadow(132, 130)
    F = BF(128, 152, 56, 32, 22)
    tail(p, F(-.88, -.1), 190, 66, 22, "#3a3a3c", "notch", lines=1, edge=white)
    legs(p, F(.1, .6), (134, 204), (142, 230), "#a88a80", 4.5, toes="perch", toe=14)
    b = body(p, F, (190, 110, 22, 20), pink)
    with b.clip():
        mark(p, [(80, 160), (130, 176), (160, 186), (100, 200)], "#ece2da")
        mark(p, [(30, 140), (100, 110), (150, 106), (140, 130), (90, 150), (50, 160)], chest)
        mark(p, [(60, 130), (84, 124), (86, 146), (62, 150)], green)
        mark(p, [(150, 96), (180, 84), (214, 94), (210, 100), (186, 98), (176, 112), (156, 120)], slate)
    wing(p, F(.6, -.5), F(-1.25, -.3), 40, blk, cov=white, cov_to=.3, bars=[(.06, .6, .5, .16, white)], prim="#2a2a2e", lines=2,
         edge_col="#c8c060")
    eye(p, 196, 106, 3.4)
    beak(p, (210, 112), 8, 16, 11, "#7a8896", "cone")


@bird("chicken", "Chicken", note="a brown hen")
def chicken(p):
    """a brown hen scratching about: the plump body, breast forward and the short tail raised, the golden hackles over
    the neck, the red serrated comb, wattles and bare face, the small yellow bill, yellow legs and four toes"""
    brown, gold, tailc, red = "#a0582c", "#c87a38", "#4c2e1f", "#d03a2a"
    p.shadow(126, 160)
    for t, c in (((30, 108), shade(tailc, -.15)), ((40, 88), tailc), ((58, 78), shade(tailc, .12)), ((76, 82), tailc)):
        leaf(p, (78, 142), t, 26, c, width=2.6)
    F = BF(116, 154, 64, 44, 14)
    legs(p, F(.15, .6), (128, 204), (136, 230), "#e0a83c", 6.5, toes="perch", toe=20, dx=16)
    b = body(p, F, (190, 92, 21, 21), brown, nw=(56, 40), profile="plump")
    with b.clip():
        mark(p, [(150, 78), (210, 80), (206, 120), (176, 150), (150, 140)], gold)
        streaks(p, (152, 104, 200, 146), shade(brown, -.25), L=12, w=1.8, gap=10)
        mark(p, [(150, 160), (180, 150), (190, 190), (150, 200)], "#b8703a")
    wing(p, F(.55, -.5), F(-1.0, -.4), 54, shade(brown, -.08), prim="#7a3a1e", shape="round", lines=3)
    comb(p, [(174, 76), (206, 78)], red, n=5, h=10)
    mark(p, [(196, 86), (210, 86), (212, 100), (198, 102)], red)
    wattle(p, (204, 102), 14, 9, red)
    oval(p, 186, 98, 4, 5, "#e8e0d0", width=1.6)
    eye(p, 200, 88, 3, iris="#c8861e", pupil="#151210")
    beak(p, (208, 94), 16, 14, 11, "#e0a83c", "chicken")


@bird("cock-of-the-rock", "Andean cock-of-the-rock")
def cock_of_the_rock(p):
    """the cock at its lek on a mossy branch: brilliant scarlet-orange and chunky, the crest a tall thin half-disc on
    edge from the bill over the crown to the nape, its front edge coming down over the bill so only the yellow tip
    shows, the eye low near its front; black wings with the big pale grey tertials, the short black tail, orange legs"""
    org, rim, blk, grey = "#ee541c", "#d4301a", "#141416", "#b8bcc4"
    branch(p, [(6, 194), (130, 190), (250, 184)], 16, leaves=[((40, 192), (20, 216), 16), ((214, 186), (238, 206), 14)], leaf_col="#4a8a3e")
    F = BF(116, 144, 56, 40, 24)
    tail(p, F(-.88, 0), 160, 50, 24, blk, "square", lines=1)
    legs(p, F(.1, .6), (124, 184), (130, 190), "#e0a030", 5, toes="perch", toe=13, by=190, dx=8)
    body(p, F, (176, 100, 24, 22), org, nw=(66, 52), profile="plump")
    wing(p, F(.55, -.55), F(-1.2, -.3), 42, blk, tert=grey, prim="#202024", edges=False)
    beak(p, (206, 104), 14, 26, 10, "#e8b040", "cone")
    disc = shp(p, [(150, 92), (148, 62), (162, 40), (186, 30), (208, 38), (222, 58), (228, 84), (226, 106, 0), (208, 100),
                   (184, 96), (160, 98, 0)], org, t=.9)
    with p.clip(disc): p.path(disc, "none", line=rim, width=8)
    p.path(disc, "none", line=outline(org))
    eye(p, 208, 88, 3.4, iris="#e8e0a0", pupil="#151210")


@bird("cockatiel", "Cockatiel")
def cockatiel(p):
    """on a perch: slim and grey, the long upright yellow crest, the yellow face with the round orange cheek patch, the
    broad white patch on the wing, the long pointed grey tail; the small grey hooked bill"""
    grey, yel, org, white = "#8c8c92", "#f0d23a", "#ee8a3a", "#f4f4f2"
    branch(p, [(6, 172), (130, 168), (250, 162)], 13)
    F = BF(124, 120, 48, 30, 64)
    tail(p, F(-.85, 0), 102, 86, 16, shade(grey, -.15), "point", lines=1)
    legs(p, F(-.1, .6), (130, 154), (136, 166), "#8a8486", 4.5, toes="zygo", toe=12, by=166, dx=8)
    for t, c, bd in (((136, 8), shade(yel, -.1), .12), ((150, 4), yel, .1), ((164, 12), shade(yel, .1), .06)):
        leaf(p, (156, 54), t, 9, c, bend=bd, width=2.2)
    b = body(p, F, (152, 64, 23, 21), grey, nw=(40, 36))
    with b.clip():
        mark(p, [(140, 36), (190, 40), (190, 80), (166, 90), (148, 76)], yel)
    p.circle(168, 76, 7, org, line=False)
    wing(p, F(.55, -.55), F(-1.3, -.3), 32, grey, bars=[(.02, .48, .5, .5, white)], prim=shade(grey, -.2), edges=False)
    eye(p, 164, 62, 3.2)
    beak(p, (174, 70), 22, 12, 13, "#7e7a7c", "parrot")


@bird("cockatoo", "Sulphur-crested cockatoo")
def cockatoo(p):
    """on a branch: stocky and white, the long sulphur-yellow crest raised and curving forward, the heavy black hooked
    bill, the bare pale ring round the dark eye; grey feet, two toes forward and two back"""
    white, yel, blk = "#f6f5f0", "#f2d838", "#2c2c32"
    branch(p, [(6, 182), (130, 178), (250, 172)], 15)
    F = BF(122, 122, 52, 36, 60)
    d, T = tail(p, F(-.85, 0), 104, 76, 24, white, "square", lines=1)
    legs(p, F(-.1, .6), (130, 166), (136, 176), "#4a4a50", 6, toes="zygo", toe=14, by=176, dx=8)
    for i, (t, w) in enumerate((((120, 30), 10), ((136, 12), 11), ((158, 6), 12), ((178, 14), 11), ((192, 30), 9))):
        leaf(p, (150 + i * 4, 56), t, w, yel if i % 2 else shade(yel, -.1), bend=-.15 if i > 2 else .1, width=2.2)
    b = body(p, F, (156, 64, 26, 24), white, nw=(46, 42))
    with b.clip(): mark(p, [(156, 64), (176, 62), (180, 76), (164, 80)], "#f6eaa0")
    wing(p, F(.55, -.55), F(-1.3, -.3), 40, shade(white, -.04), prim=shade(white, -.1), lines=3)
    eye(p, 168, 58, 3.8, ring="#dce8f0", ring_w=2.4)
    beak(p, (178, 68), 22, 22, 24, blk, "parrot")


@bird("condor", "Andean condor")
def condor(p):
    """the cock on a crag, hunched: black, the fluffy white ruff round the foot of the bare neck, the great white panel
    of the folded wing; the bare dusky-red head with the dark comb on the crown, the hooked bill pale at the tip"""
    blk, white, skin, comb_c = "#1c1c1e", "#f2f0ea", "#9a5a50", "#4a2a28"
    rock(p, 24, 240, 196, "#8a847a")
    F = BF(116, 132, 70, 46, 36)
    tail(p, F(-.9, 0), 140, 50, 30, blk, "square", lines=2)
    legs(p, F(-.1, .6), (128, 182), (136, 196), "#7a7a78", 7, toes="perch", toe=18, by=196, dx=14)
    b = body(p, F, (192, 66, 17, 15), blk, neck=[F(.7, -.3), (176, 88), (188, 70)], nw=(40, 22, 20))
    with b.clip():
        mark(p, [(168, 100), (176, 76), (186, 52), (214, 56), (206, 80), (190, 98)], skin)
    shp(p, [(150, 96), (164, 84), (180, 90), (186, 104), (176, 116), (156, 114)], white, 2.4)
    w = wing(p, F(.62, -.55), F(-1.3, -.3), 60, blk, bars=[(.15, .7, .5, .42, white)], prim="#141416", lines=2)
    with w.clip(): line(p, [w.W(.2, .5), w.W(.7, .5)], "#c8c6c0", 1.6)
    shp(p, [(184, 54), (190, 44), (204, 46), (206, 56)], comb_c, 2)
    eye(p, 196, 60, 3, iris="#8a2a20", pupil="#151210")
    beak(p, (204, 66), 14, 22, 13, "#3a3634", "hook", tip="#e8e0d0", tip_from=.65)


@bird("coot", "Eurasian coot")
def coot(p):
    """on the bank: rotund and sooty black, the head blackest, the short white pointed bill and the narrow white
    shield up the forehead to the crown, the red eye behind it; strong grey-green legs and the long toes with their
    scalloped lobes"""
    blk, slate, white, leg_c = "#1c1c1e", "#36363c", "#f2f0ea", "#8e9c5a"
    p.shadow(126, 150)
    F = BF(116, 154, 64, 42, 14)
    tail(p, F(-.9, -.2), 196, 30, 22, blk, "round", lines=0)
    legs(p, F(.15, .6), (128, 202), (134, 230), leg_c, 6, toes="lobed", toe=30, dx=16, tibia=leg_c)
    b = body(p, F, (182, 106, 20, 19), slate, nw=(48, 36), profile="plump")
    with b.clip(): mark(p, [(150, 70), (210, 80), (204, 120), (170, 150), (150, 140)], blk)
    wing(p, F(.55, -.55), F(-1.1, -.4), 48, shade(slate, .05), prim=blk, shape="round", lines=2)
    eye(p, 186, 102, 3.2, iris="#c8202a", pupil="#151210")
    sh = rsmooth([(195, 112, 0), (195, 94), (197, 85), (200, 84), (202, 90), (203, 106), (204, 112, 0)], t=.9)
    p.path(sh, white, line=outline(white), width=2.2)
    beak(p, (198, 110), 12, 20, 12, white, "cone", width=2.2)
    p.path(sh, white, line=False)


def post(p, x0, x1, top, col="#8a6a4a"):
    """a wooden post / pile from the ground up to `top` (a perch for raptors and cormorants)"""
    shp(p, [(x0, top + 2), (x0 + 4, top - 2), (x1 - 4, top - 2), (x1, top + 2), (x1 + 1, G + 2, 0), (x0 - 1, G + 2, 0)], col, t=.3)
    line(p, [(x0 + 8, top + 12), (x0 + 10, G - 8)], outline(col), 1.6)
    p.shadow((x0 + x1) / 2, (x1 - x0) * 1.8)


@bird("cormorant", "Great cormorant")
def cormorant(p):
    """standing upright on a post: a big black diver, the bronze wing coverts scaled black, the long neck in an S, the
    long slim bill hooked at the tip over the bare yellow throat skin, the white cheek and chin, the green eye; the
    stiff wedge tail propped down"""
    blk, bronze, white, yel = "#1c2022", "#6a5a3a", "#efece4", "#e8c040"
    post(p, 104, 146, 178)
    F = BF(118, 126, 60, 32, 64)
    tail(p, F(-.86, 0), 102, 56, 22, "#121414", "wedge", lines=2)
    legs(p, F(-.2, .5), (124, 166), (128, 178), "#1a1a1a", 6, toes="perch", toe=18, by=178, dx=10)
    b = body(p, F, (174, 46, 18, 15), blk, neck=[F(.75, -.3), (138, 84), (150, 60), (164, 50)], nw=(36, 26, 24, 26))
    with b.clip():
        mark(p, [(172, 52), (190, 50), (194, 62), (178, 64), (166, 58)], white)
        mark(p, [(184, 52), (196, 52), (194, 60), (186, 60)], yel)
    w = wing(p, F(.62, -.55), F(-1.3, -.3), 44, bronze, prim="#202426", edges=False)
    with w.clip(): scales(p, w.box, "#1a1c1c", r=5, w=2)
    p.path(w.d, "none", line=outline(bronze))
    eye(p, 178, 42, 3.2, iris="#2ab070", pupil="#151210")
    beak(p, (186, 46), 6, 40, 10, "#3a3632", "seabird", lo="#c8a860")


@bird("crane", "Common crane")
def crane(p):
    """stalking: tall and ash-grey, the black head and neck with the white stripe from behind the eye down the neck,
    the red crown, the long dagger bill; the bustle of drooping dark tertials over the tail; long black legs"""
    grey, blk, white, red = "#9a9ea4", "#1e1e20", "#f2f2f0", "#d8282a"
    p.shadow(112, 120)
    F = BF(102, 112, 58, 30, 8)
    tail(p, F(-.92, -.1), 190, 30, 20, "#3a3a3e", "square", lines=0)
    leg(p, F(-.05, .6), (92, 172), (86, 230), shade(blk, .1), 5, toes="wader", toe=20)
    leg(p, F(.1, .6), (112, 174), (120, 230), blk, 5, toes="wader", toe=20)
    b = body(p, F, (182, 36, 13, 11), grey, neck=[F(.8, -.3), (160, 80), (168, 52), (178, 38)], nw=(32, 18, 15, 16))
    with b.clip():
        mark(p, [(150, 96), (156, 60), (170, 30), (200, 30), (198, 46), (180, 56), (170, 90), (160, 110)], blk)
        mark(p, [(176, 42), (186, 44), (172, 66), (164, 92), (158, 86), (164, 62)], white)
        mark(p, [(174, 26), (190, 26), (188, 32), (176, 32)], red)
    wing(p, F(.62, -.6), F(-1.1, -.35), 40, grey, prim="#4a4a50", edges=False)
    for i, (tx, ty) in enumerate([(30, 120), (22, 136), (34, 150), (50, 152)]):
        leaf(p, (90, 98 + i * 4), (tx, ty), 16, "#3a3a40" if i % 2 else "#4a4a52", bend=.12, width=2.2)
    eye(p, 186, 34, 2.8, iris="#c84a2a", pupil="#151210")
    beak(p, (192, 38), 12, 38, 9, "#9a9a7a", "dagger")


@bird("crossbill", "Red crossbill")
def crossbill(p):
    """the cock on a pine twig by a cone: a stocky big-headed finch, brick-red, the wings and short forked tail dark
    brown; the bill's tips crossed -- the upper hooks down, the lower up past it"""
    red, dark = "#c44a3e", "#4a3a34"
    branch(p, [(6, 184), (130, 180), (250, 174)], 13)
    p.stroke("".join("M%d,180 l10,-14 M%d,182 l10,14" % (x, x + 4) for x in range(20, 240, 14)), "#3a6a3a", 2)
    cone = shp(p, [(206, 186), (220, 190), (226, 214), (214, 238), (202, 214)], "#8a5a34")
    with p.clip(cone): scales(p, (196, 190, 232, 240), "#5a3a20", r=5, w=1.8)
    p.path(cone, "none", line=outline("#8a5a34"))
    F = BF(110, 128, 52, 36, 28)
    tail(p, F(-.86, 0), 150, 56, 22, dark, "fork", lines=1)
    legs(p, F(.1, .6), (118, 170), (124, 180), "#4a3c38", 4.5, toes="perch", toe=12, by=180, dx=8)
    b = body(p, F, (160, 86, 27, 25), red, nw=(58, 48), profile="plump")
    with b.clip(): mark(p, [(60, 140), (110, 160), (130, 190), (70, 180)], "#b89a8a")
    wing(p, F(.55, -.6), F(-1.2, -.3), 40, dark, cov=shade(dark, .15), prim=shade(dark, -.15), lines=2)
    eye(p, 170, 80, 3.6)
    shp(p, [(180, 90), (194, 92), (202, 86), (207, 70, 0), (202, 90), (192, 100), (180, 100)], "#9a8e86", 2.2)
    shp(p, [(180, 72), (194, 73), (204, 82), (206, 102, 0), (200, 90), (190, 86), (180, 88)], "#5a504c", 2.2)


@bird("crow", "Carrion crow", dx=8)
def crow(p):
    """walking: all black with a faint blue-green gloss, the heavy black bill with its bristled base, the flat crown,
    the square tail reached by the folded wingtips; black legs, a sturdy stride"""
    blk = "#1c1c20"
    p.shadow(126, 150)
    F = BF(118, 146, 62, 36, 20)
    tail(p, F(-.9, -.05), 192, 62, 24, shade(blk, -.1), "square", lines=2)
    leg(p, F(0, .6), (110, 196), (102, 230), shade(blk, .15), 6, toes="perch", toe=18)
    leg(p, F(.15, .6), (130, 198), (140, 230), blk, 6, toes="perch", toe=18)
    b = body(p, F, (186, 98, 25, 21, -6), blk, nw=(48, 40))
    with b.clip(): mark(p, [(60, 120), (130, 110), (170, 116), (120, 136)], "#2a3440", opacity=.8)
    wing(p, F(.6, -.5), F(-1.4, -.25), 44, "#24262c", prim="#18181c", lines=3)
    eye(p, 194, 92, 3.6, iris="#2a2220")
    T = beak(p, (204, 98), 10, 38, 18, "#141414", "heavy")
    mark(p, T.pts([(-2, -8), (12, -7), (14, 0), (-2, 2)]), "#2a2a2e")


@bird("crowned-crane", "Grey crowned crane", dy=5)
def crowned_crane(p):
    """stalking: slender and pale grey, the black velvet forehead and the crown of stiff golden bristles, the bare white
    cheek topped red, the red wattle under the chin; the wing's white panel, golden-straw plumes drooping over the
    back, dark flight feathers; long black legs"""
    grey, pale, blk, white, gold, red = "#7a8088", "#b4b8bc", "#18181a", "#f4f2ee", "#e0b84a", "#d82a2a"
    p.shadow(112, 120)
    F = BF(100, 116, 56, 32, 10)
    tail(p, F(-.92, -.1), 196, 30, 20, "#3a3c42", "square", lines=0)
    legs(p, F(.05, .6), (106, 174), (114, 230), blk, 5, toes="wader", toe=20, dx=16)
    import math
    d1, d2 = [], []
    for i in range(17):
        a = -2.75 + i * .12
        r = 28 + (i % 3) * 4
        x2, y2 = 170 + r * math.cos(a), 38 + r * math.sin(a)
        d1.append("M170,38 L%d,%d" % (x2, y2))
        d2.append("M%d,%d L%d,%d" % (170 + r * .4 * math.cos(a), 38 + r * .4 * math.sin(a), x2, y2))
    p.stroke("".join(d1), shade(gold, -.35), 3.4)
    p.stroke("".join(d2), gold, 2)
    b = body(p, F, (180, 46, 14, 12), grey, neck=[F(.78, -.3), (160, 84), (170, 56), (176, 48)], nw=(30, 22, 18, 18))
    with b.clip():
        mark(p, [(150, 130), (156, 70), (170, 50), (184, 60), (168, 90), (170, 130)], pale)
        mark(p, [(172, 30), (196, 34), (196, 48), (184, 44), (170, 42)], blk)
        mark(p, [(170, 44), (186, 42), (190, 54), (176, 58), (166, 52)], white)
        mark(p, [(170, 40), (184, 38), (184, 44), (172, 46)], red)
    wing(p, F(.62, -.6), F(-1.25, -.3), 40, grey, cov=white, cov_to=.45, prim="#2a2a2e", edges=False)
    for i, (tx, ty) in enumerate([(40, 112), (34, 126), (46, 138)]):
        leaf(p, (96, 100 + i * 4), (tx, ty), 14, gold if i % 2 else shade(gold, -.12), bend=.1, width=2.2)
    wattle(p, (190, 54), 10, 6, red)
    eye(p, 186, 46, 2.6, iris="#e8e8e8", pupil="#151210")
    beak(p, (192, 50), 14, 16, 9, "#2a2a2c", "dagger")


@bird("crowned-pigeon", "Victoria crowned pigeon")
def crowned_pigeon(p):
    """walking the forest floor: turkey-sized, blue-grey, the breast maroon, the lacy fan of a crest -- filaments tipped
    with white-edged blue spatules -- over the head, the black mask through the red eye; the white and maroon wing
    bars; dark red legs"""
    blue, maroon, pale, blk = "#7a8ca8", "#6c2a40", "#c8d4e4", "#1c1c24"
    p.shadow(128, 150)
    F = BF(118, 150, 62, 40, 12)
    tail(p, F(-.9, -.1), 192, 52, 26, shade(blue, -.12), "round", tip=pale, tip_w=.2, lines=1)
    leg(p, F(0, .6), (110, 196), (102, 230), shade("#8a5468", -.2), 6, toes="perch", toe=16)
    leg(p, F(.15, .6), (130, 198), (140, 230), "#8a5468", 6, toes="perch", toe=16)
    import math
    for i in range(11):
        a = math.radians(-160 + i * 12)
        bx, by = 178 + 46 * math.cos(a), 88 + 46 * math.sin(a)
        line(p, [(180, 86), (bx, by)], shade(blue, -.1), 1.6)
        leaf(p, (bx - 4 * math.cos(a), by - 4 * math.sin(a)), (bx + 7 * math.cos(a), by + 7 * math.sin(a)), 7, blue, width=1.4)
        p.circle(bx + 6 * math.cos(a), by + 6 * math.sin(a), 2, "#f4f6fa", line=False)
    b = body(p, F, (184, 94, 18, 17), blue, nw=(44, 34))
    with b.clip():
        mark(p, [(150, 130), (184, 120), (196, 160), (180, 190), (150, 176)], maroon)
        mark(p, [(176, 88), (204, 90), (204, 98), (180, 100)], blk)
    wing(p, F(.55, -.55), F(-1.2, -.35), 48, shade(blue, -.05), bars=[(.05, .6, .45, .14, "#f0f2f6"), (.05, .6, .6, .16, maroon)],
         prim=shade(blue, -.3), edges=False)
    eye(p, 190, 92, 3.4, iris="#d02030", pupil="#151210")
    beak(p, (200, 98), 10, 18, 9, "#3a3e48", "thin")


@bird("cuckoo", "Common cuckoo", dx=12)
def cuckoo(p):
    """on a branch, the pointed wings drooped below the tail's root: slate-grey head, breast and back, white beneath
    finely barred grey, the long graduated tail dark, spotted and tipped white; the yellow eye and eye ring, the
    slightly curved dark bill yellow at the base, yellow feet"""
    slate, white, dark, yel = "#6e7680", "#f0ece4", "#3e444e", "#e8c030"
    branch(p, [(-6, 168), (130, 164), (226, 158)], 13, leaves=[((196, 162), (218, 182), 14)])
    F = BF(126, 134, 58, 28, 16)
    d, T = tail(p, F(-.9, -.05), 160, 80, 22, dark, "wedge", lines=0)
    with p.clip(d):
        for k in range(1, 7):
            p.circle(*T(k * .14, -.2), 2.4, white, line=False); p.circle(*T(k * .14 + .07, .2), 2.4, white, line=False)
    p.path(d, "none", line=outline(dark))
    legs(p, F(.15, .7), (134, 156), (140, 162), yel, 4.5, toes="zygo", toe=12, by=162, dx=8)
    b = body(p, F, (192, 104, 20, 17), white, nw=(36, 32), profile="slim")
    with b.clip():
        mark(p, [(40, 120), (130, 96), (170, 86), (216, 90), (212, 112), (190, 118), (170, 124), (130, 124), (60, 140)], slate)
        bars(p, (90, 120, 200, 170), dark, gap=5, w=1.6, slant=-6)
    wing(p, F(.6, -.4), F(-1.15, .5), 30, shade(slate, -.1), prim=dark, edges=True, lines=2)
    eye(p, 198, 100, 3.2, iris="#e8c030", pupil="#151210", ring=yel, ring_w=1.4)
    beak(p, (210, 106), 12, 20, 9, "#2a2a2a", "thin", curve=.08, lo=yel)


@bird("dodo", "Dodo", note="extinct since about 1681: as reconstructed from the bones and the old drawings")
def dodo(p):
    """the dodo of Mauritius: a big flightless pigeon, plump and round, blue-grey, the bare grey face, the massive hooked
    bill pale greenish-yellow with the swollen hook; the tiny wings, the curly tuft of a whitish tail, the stout
    yellow legs"""
    grey, pale, bill, yel = "#80848a", "#a0a4a4", "#c8c8a0", "#dcb42c"
    p.shadow(122, 150)
    for k, (tx, ty) in enumerate([(30, 104), (24, 124), (36, 90)]):
        strand(p, [(60, 140), ((60 + tx) / 2, ty + 6), (tx, ty), (tx + 8, ty + 8)], (14, 8, 4), "#ece6d4", tip=True)
    F = BF(110, 150, 66, 54, 14)
    legs(p, F(.1, .6), (118, 204), (126, 230), yel, 9, toes="perch", toe=20, dx=18)
    b = body(p, F, (174, 86, 26, 24), grey, nw=(60, 46), profile="plump")
    with b.clip():
        mark(p, [(110, 170), (160, 150), (180, 200), (120, 210)], pale)
        mark(p, [(170, 72), (204, 74), (206, 100), (184, 106), (168, 92)], "#a8aaa4")
    wing(p, F(.4, -.4), F(-.5, .1), 34, shade(grey, -.08), prim="#ece6d4", shape="round", edges=False)
    eye(p, 182, 82, 3.6, iris="#e8e0a0", pupil="#151210")
    T = beak(p, (196, 92), 22, 52, 28, bill, "hook", tip="#d8c040", tip_from=.62)
    nostril(p, T, .45, -.2, bill, 2)


@bird("dove", "Turtle dove", dx=6)
def dove(p):
    """on the ground: slim and small-headed, the head blue-grey, neck and breast pinkish, the black-and-white striped
    patch on the side of the neck; the wings scaled black and chestnut, the dark tail edged white; the slender dark
    bill, the red eye ring, pinkish legs"""
    grey, pink, chest, blk = "#a8a6b4", "#d8b0b0", "#b87040", "#2a2420"
    p.shadow(128, 130)
    F = BF(120, 152, 58, 32, 16)
    tail(p, F(-.9, -.1), 192, 66, 22, "#4a4448", "round", tip="#f0eef0", tip_w=.15, lines=1)
    legs(p, F(.15, .6), (128, 204), (136, 230), "#c06070", 5, toes="perch", toe=14)
    b = body(p, F, (184, 106, 18, 17), pink, nw=(40, 32))
    with b.clip():
        mark(p, [(150, 80), (204, 84), (200, 118), (176, 124), (160, 110)], grey)
        mark(p, [(30, 150), (110, 120), (150, 126), (110, 180), (60, 190)], "#7a6a60")
        mark(p, [(140, 170), (180, 160), (190, 190), (140, 196)], "#e8dcd8")
        for k in range(3):
            line(p, [(166, 116 + k * 5), (178, 114 + k * 5)], blk if k % 2 == 0 else "#f4f2ee", 3)
    w = wing(p, F(.6, -.5), F(-1.25, -.3), 44, chest, prim="#5a5054", edges=False)
    with w.clip():
        for v in (.25, .5, .75):
            for i in range(5):
                u = .05 + i * .13
                mark(p, [w.W(u - .04, v - .08), w.W(u + .05, v - .1), w.W(u + .06, v + .04), w.W(u, v + .1), w.W(u - .05, v + .03)], blk)
    p.path(w.d, "none", line=outline(chest))
    eye(p, 188, 102, 3, iris="#e08a30", pupil="#151210", ring="#d04050", ring_w=1.6)
    beak(p, (200, 106), 12, 14, 7, "#2e2a2a", "thin")


@bird("duck", "Mallard", note="the drake")
def duck(p):
    """the drake standing: the glossy bottle-green head, white neck ring, chestnut breast, pale grey flanks, black rump
    with the curled black tail feathers and the white tail, the blue speculum edged white; the yellow bill, orange feet"""
    grey, green, chest, blk = "#c4c0b6", "#1d6a40", "#6e3626", "#161616"
    p.shadow(124, 140)
    F = BF(118, 150, 72, 40, 4)
    tail(p, F(-.92, -.15), 192, 34, 20, "#eeece6", "point", lines=0)
    strand(p, [F(-.82, -.62), (42, 112), (50, 104)], (6, 4), blk)
    legs(p, F(.15, .7), (130, 204), (134, 230), "#f08a2c", 6, toes="web", toe=26, dx=14)
    b = body(p, F, (190, 92, 24, 20, -8), grey, profile="boat", neck=[F(.75, -.3), (186, 112), (188, 96)], nw=(40, 30))
    with b.clip():
        vermic(p, (40, 120, 200, 200), shade(grey, -.12), gap=6)
        mark(p, [(150, 120), (200, 96), (230, 140), (180, 200), (150, 190)], chest)
        mark(p, [(30, 100), (64, 100), (68, 150), (42, 190), (20, 160)], blk)
        mark(p, [(150, 40), (230, 50), (226, 110), (198, 116), (178, 114), (162, 80)], green)
        line(p, [(172, 114), (188, 118), (206, 112)], "#f6f4ee", 4)
    wing(p, F(.62, -.55), F(-1.15, -.42), 44, "#8c8476", prim="#5f584f", tert="#a39684",
         bars=[(.3, .7, .74, .36, "#2c46b0"), (.3, .7, .54, .07, "#f4f2ee"), (.3, .7, .94, .07, "#f4f2ee")], edges=False)
    eye(p, 192, 86, 3.4, iris="#3a2410")
    beak(p, (208, 96), 14, 34, 14, "#e0c040", "duck", nail="#262620")


@bird("eagle", "Golden eagle")
def eagle(p):
    """perched upright on a crag: dark brown all over, the golden crown and nape, the hooked dark bill with the yellow
    cere and gape, the brow over the eye; the long legs feathered down to the yellow toes, black talons; the long
    grey-brown tail"""
    brown, gold, dark, yel = "#3f2b1b", "#c99a52", "#2c1f15", "#e0b030"
    rock(p, 40, 240, 196, "#9a8e80")
    F = BF(118, 130, 64, 42, 62)
    d, T = tail(p, F(-.85, .05), 108, 58, 30, "#5a4a3a", "square", lines=0)
    with p.clip(d): bars(p, (70, 160, 130, 250), "#3a2e22", gap=12, w=3, slant=-8)
    p.path(d, "none", line=outline("#5a4a3a"))
    legs(p, F(-.25, .45), (128, 186), (132, 196), yel, 7, toes="talon", toe=16, by=196, thigh=brown, thigh_w=24, dx=14)
    for x in (118, 132):
        tube(p, [(x, 170), (x + 1, 190)], 12, shade(brown, .08 if x > 120 else -.1))
    b = body(p, F, (164, 62, 26, 22, 6), brown, nw=(52, 42))
    with b.clip(): mark(p, [(140, 34), (190, 34), (190, 50), (170, 58), (150, 80), (130, 84)], gold)
    wing(p, F(.6, -.55), F(-1.35, -.35), 54, shade(brown, .08), prim=dark, cov=shade(brown, .18), rows=[(.3, shade(brown, .26))])
    eye(p, 172, 58, 4, iris="#9a6a1a", pupil="#151210")
    line(p, [(162, 50), (174, 48), (184, 53)], outline(brown), 2.6)
    beak(p, (182, 64), 12, 30, 22, "#3a3430", "hook", cere=yel, cere_to=.28)


@bird("egyptian-vulture", "Egyptian vulture")
def egyptian_vulture(p):
    """a small, slim, dirty-white vulture: the bare yellow face, the long thin bill yellow at the base and black at the
    hook, the shaggy hackles round the nape; the folded wing white over the black flight feathers; the white wedge
    tail; pinkish legs"""
    white, blk, yel = "#ece4d4", "#1e1c1a", "#f0c22a"
    p.shadow(116, 140)
    F = BF(112, 138, 60, 36, 28)
    tail(p, F(-.88, 0), 160, 60, 28, shade(white, -.04), "wedge", lines=2)
    legs(p, F(.05, .6), (118, 194), (126, 230), "#e8c4a0", 6, toes="perch", toe=16, dx=14)
    b = body(p, F, (176, 82, 18, 16), white, nw=(40, 30))
    with b.clip(): mark(p, [(170, 66), (204, 70), (204, 96), (186, 104), (174, 94)], yel)
    for i in range(5):
        leaf(p, (168 - i * 2, 72 + i * 6), (146 - i * 3, 82 + i * 9), 9, shade(white, -.06), width=2)
    wing(p, F(.62, -.55), F(-1.3, -.3), 46, white, sec=blk, prim=blk, edges=False)
    eye(p, 184, 78, 3, iris="#c88a2a", pupil="#151210")
    beak(p, (194, 86), 10, 26, 11, yel, "hook", tip=blk, tip_from=.6)


@bird("elephant-bird", "Elephant bird", note="extinct about a thousand years ago: a reconstruction")
def elephant_bird(p):
    """Aepyornis of Madagascar, the heaviest bird that ever lived: a massive body under coarse hair-like brown plumage,
    the thick long neck, the small head with a stout bill, the huge pillar legs and broad three-toed feet"""
    brown, dark, leg_c = "#5a4836", "#3e3226", "#5a544a"
    p.shadow(122, 170)
    F = BF(104, 108, 72, 48, 6)
    legs(p, F(.05, .6), (104, 182), (116, 230), leg_c, 18, toes="ratite", toe=30, dx=24)
    b = body(p, F, (200, 34, 14, 12), brown, neck=[F(.8, -.25), (170, 80), (184, 44), (196, 34)], nw=(46, 26, 22, 20),
             body_pts=shaggy_pts(F, n=22, depth=.3, seed=5))
    with b.clip():
        p.stroke("".join("M%d,%d l-6,%d" % (38 + k * 14, 92 + k % 2 * 8, 50 + k % 3 * 6) for k in range(11)), dark, 1.8)
        mark(p, [(170, 60), (190, 30), (214, 34), (196, 60), (184, 90)], shade(brown, -.15))
    eye(p, 204, 30, 2.6)
    beak(p, (210, 36), 14, 20, 11, "#8a7a62", "heavy")


@bird("emu", "Emu")
def emu(p):
    """on the plains: tall and flightless, the great rounded body under a shaggy coat of drooping grey-brown feathers
    hanging in locks, the long neck bare blue-grey in its upper half, the dark-feathered head, the long grey legs"""
    brown, dark, blue, leg_c = "#6e5a46", "#4a3c2e", "#6a7c94", "#55524c"
    p.shadow(118, 150)
    F = BF(102, 102, 64, 44, 4)
    legs(p, F(.1, .6), (100, 172), (110, 230), leg_c, 11, toes="ratite", toe=26, dx=20)
    b = body(p, F, (196, 32, 15, 13), brown, neck=[F(.82, -.3), (166, 70), (178, 42), (192, 34)], nw=(38, 22, 18, 18),
             body_pts=shaggy_pts(F, n=22, depth=.34, seed=2))
    with b.clip():
        mark(p, [(166, 60), (176, 36), (196, 34), (190, 50), (180, 72)], blue)
        mark(p, [(184, 20), (214, 26), (206, 40), (190, 42)], "#2a2622")
        streaks(p, (30, 56, 170, 160), dark, L=14, w=2, gap=11)
    eye(p, 200, 30, 3, iris="#c88a40", pupil="#151210")
    beak(p, (208, 34), 10, 20, 10, "#2a2622", "dagger")


@bird("falcon", "Peregrine falcon")
def falcon(p):
    """perched upright on a ledge: slate-blue above, the black hood and the broad black moustache down the white cheek,
    the pale breast and the barred flanks and belly; the yellow cere, eye ring and feet; the long pointed wings
    reaching the barred tail's tip"""
    slate, blk, pale, yel = "#4e5c6c", "#222830", "#f0e8da", "#e8c030"
    rock(p, 40, 240, 192, "#8a8680")
    F = BF(120, 126, 56, 36, 62)
    d, T = tail(p, F(-.85, .05), 104, 64, 24, slate, "square", lines=0)
    with p.clip(d): bars(p, (70, 150, 130, 240), blk, gap=8, w=2.4, slant=-8)
    p.path(d, "none", line=outline(slate))
    legs(p, F(-.25, .45), (130, 180), (134, 192), yel, 6, toes="talon", toe=16, by=192, thigh=pale, thigh_w=20, dx=12)
    b = body(p, F, (162, 58, 24, 21), pale, nw=(46, 40))
    with b.clip():
        bars(p, (120, 100, 190, 180), blk, gap=7, w=2.2, slant=-6)
        mark(p, [(130, 30), (200, 34), (196, 54), (176, 50), (170, 74), (156, 84), (140, 80)], blk)
        mark(p, [(172, 58), (184, 54), (196, 62), (188, 70), (176, 70)], pale)
    w = wing(p, F(.6, -.55), F(-1.6, -.3), 46, slate, prim=blk, edges=True, lines=3)
    with w.clip(): scales(p, (w.box[0], w.box[1], w.box[2], w.box[1] + 60), "#36404c", r=6)
    p.path(w.d, "none", line=outline(slate))
    eye(p, 170, 52, 4, ring=yel, ring_w=1.8)
    beak(p, (180, 60), 14, 20, 16, "#3a4048", "hook", cere=yel, cere_to=.3)


@bird("flamingo", "Greater flamingo")
def flamingo(p):
    """standing: the pale pink oval body on the very long pink legs (the backward 'knee' halfway), the neck in an S,
    the thick bill bent down at its middle, pale pink with a black tip; the coral wing coverts and black flight
    feathers"""
    pink, pale, coral, blk = "#f2a8b0", "#f7d0d4", "#e8607a", "#151214"
    p.shadow(108, 90)
    F = BF(96, 98, 50, 26, 6)
    tail(p, F(-.92, -.1), 192, 22, 14, pink, "point", lines=0)
    legs(p, F(.1, .6), (108, 168), (104, 230), "#e5808e", 5, toes="web", toe=18, dx=10)
    b = body(p, F, (192, 54, 13, 12), pink, neck=[F(.78, -.3), (156, 78), (150, 46), (162, 22), (182, 30), (188, 50)], nw=(22, 13, 12, 12, 12, 14))
    with b.clip():
        mark(p, [(60, 104), (140, 100), (150, 130), (60, 130)], pale)
    wing(p, F(.62, -.5), F(-1.25, -.15), 36, coral, prim=blk, tert="#f0a0b0", edges=False)
    eye(p, 194, 50, 2.8, iris="#f0d84a", pupil="#151210")
    beak(p, (200, 54), 28, 34, 13, "#f2d2d0", "decurved", curve=.55, tip=blk, tip_from=.5)


@bird("frigatebird", "Magnificent frigatebird", note="the cock with his red throat pouch inflated", dx=16)
def frigatebird(p):
    """the cock perched on the mangroves, all angles: a slim black body on tiny legs, the long, narrow wings crossing
    past the long, deeply forked tail, the long slender grey bill hooked at the tip, the scarlet throat pouch blown up
    like a balloon"""
    blk, red, grey = "#141416", "#e0282a", "#8a9098"
    branch(p, [(-10, 176), (130, 172), (220, 166)], 14, leaves=[((14, 174), (0, 196), 14), ((200, 168), (216, 190), 14)], leaf_col="#4a8a3e")
    F = BF(108, 130, 50, 26, 26)
    tail(p, F(-.86, 0), 152, 74, 32, blk, "deep", lines=0)
    legs(p, F(.1, .6), (114, 164), (118, 172), "#2a2a2c", 4, toes="perch", toe=10, by=172, dx=6)
    shp(p, [(150, 104), (176, 100), (196, 116), (196, 144), (180, 160), (156, 158), (142, 136)], red)
    with p.clip(ell(170, 130, 28, 30)): mark(p, [(176, 108), (188, 114), (184, 124), (176, 120)], "#f4a0a0")
    body(p, F, (160, 76, 17, 15), blk, nw=(32, 28), profile="slim")
    wing(p, F(.6, -.55), F(-1.85, .1), 38, shade(blk, .1), prim=blk, shape="long", lines=2)
    eye(p, 166, 72, 3)
    beak(p, (174, 78), 12, 46, 9, grey, "seabird")


@bird("gannet", "Northern gannet")
def gannet(p):
    """on the cliff ledge: a big white cigar of a seabird, the head and neck washed golden-buff, the long stout dagger
    of a bill blue-grey with fine black lines, the bare black skin at its base, the pale eye in a blue ring; the black
    wing tips; dark legs and webbed feet"""
    white, buff, blk, bill = "#f6f6f4", "#ecd496", "#1c1c1e", "#aab8c4"
    rock(p, 30, 236, 196, "#8e8a84")
    F = BF(116, 144, 62, 30, 28)
    tail(p, F(-.88, 0), 160, 50, 20, white, "wedge", lines=1)
    legs(p, F(.1, .6), (124, 184), (128, 196), "#2a2c2e", 6, toes="perch", toe=18, by=196, dx=10)
    b = body(p, F, (176, 90, 20, 17), white, nw=(40, 32), profile="slim")
    with b.clip(): mark(p, [(150, 70), (210, 72), (204, 110), (180, 124), (160, 118)], buff)
    wing(p, F(.62, -.55), F(-1.5, -.3), 34, white, prim=blk, prim_from=.62, edges=False)
    mark(p, [(182, 92), (196, 90), (196, 104), (186, 104)], blk)
    eye(p, 186, 86, 3, iris="#d0e8f0", pupil="#151210", ring="#4a6a9a", ring_w=1.4)
    T = beak(p, (194, 94), 14, 46, 15, bill, "dagger")
    line(p, [T(2, -3), T(40, 1)], "#2a2c30", 1.4)


@bird("bustard", "Great bustard", dx=4)
def bustard(p):
    """the cock on the steppe: big and heavy on long legs, the thick neck held up, the grey head with the long white
    whiskers sweeping back from the chin, the chestnut band at the foot of the neck; the back and tail cinnamon barred
    black, the white belly and the big white wing panel"""
    cin, grey, white, chest, blk = "#c08a46", "#a4aab0", "#f4f2ec", "#b0602e", "#2a2420"
    p.shadow(120, 150)
    F = BF(106, 134, 68, 42, 12)
    d, T = tail(p, F(-.9, -.15), 196, 40, 26, cin, "round", lines=0, tip=white, tip_w=.22)
    with p.clip(d): vbars(p, (10, 80, 60, 150), blk, gap=8, w=2.6)
    p.path(d, "none", line=outline(cin))
    legs(p, F(.1, .6), (116, 196), (122, 230), "#8a8478", 7, toes="perch", toe=18, dx=16, hind=False)
    b = body(p, F, (186, 52, 19, 17), white, neck=[F(.72, -.3), (170, 94), (180, 60)], nw=(58, 42, 34))
    with b.clip():
        with patch(p, [(28, 120), (70, 92), (150, 94), (160, 116), (120, 128), (60, 140)], cin):
            bars(p, (20, 86, 170, 140), blk, gap=8, w=2.2, slant=-4)
        mark(p, [(150, 124), (160, 80), (166, 36), (210, 34), (206, 70), (196, 112), (180, 132)], grey)
        mark(p, [(146, 116), (196, 104), (200, 126), (152, 140)], chest)
    w = wing(p, F(.55, -.6), F(-1.15, -.35), 52, cin, bars=[(.1, .75, .72, .5, white)], prim="#3a3a3a", edges=False)
    with w.clip(): bars(p, (w.box[0], w.box[1], w.box[2], w.box[1] + 34), blk, gap=7, w=2, slant=-4)
    p.path(w.d, "none", line=outline(cin))
    for k in range(4):
        leaf(p, (198, 62 + k), (166 - k * 3, 66 + k * 5), 5, white, width=1.4)
    eye(p, 190, 48, 3, iris="#5a3a1a")
    beak(p, (200, 54), 10, 18, 11, "#8a8274", "chicken")


@bird("golden-pheasant", "Golden pheasant")
def golden_pheasant(p):
    """the cock: the silky golden crest laid back over the crown and nape, the orange cape barred blue-black, the green
    upper back, the golden rump, the scarlet breast and belly, the dark blue tertials; the very long tail, cinnamon
    spotted black; the yellow face skin and bill, yellow legs"""
    gold, org, green, red, blue, tailc = "#f4c836", "#f08a20", "#2a6a3c", "#d8281a", "#2a3a7a", "#b8884a"
    p.shadow(156, 100)
    d, T = tail(p, (118, 130), 190, 106, 22, tailc, "point", lines=0)
    with p.clip(d):
        p.stroke("".join("M%d,%dh0" % T(.08 + k * .065, -.15 + .3 * (k % 2)) for k in range(14)), "#3a2a1a", 5)
    p.path(d, "none", line=outline(tailc))
    F = BF(156, 150, 48, 30, 10)
    legs(p, F(.15, .6), (164, 196), (172, 230), "#d0b860", 5, toes="perch", toe=16, dx=14)
    b = body(p, F, (212, 96, 15, 14), red, nw=(36, 28))
    with b.clip():
        mark(p, [(100, 120), (150, 116), (140, 150), (104, 156)], gold)
        mark(p, [(140, 116), (180, 110), (184, 130), (150, 134)], green)
        mark(p, [(176, 96), (206, 80), (222, 96), (206, 132), (182, 136), (172, 120)], org)
        p.stroke("".join("M%d,%d l%d,-4" % (176 + k * 4, 102 + k * 9, 20 + k) for k in range(4)), blue, 2.4)
    shp(p, [(204, 82), (214, 80), (226, 86), (220, 91), (202, 93), (184, 104), (172, 108), (184, 92)], gold, 2.4)
    wing(p, F(.55, -.55), F(-1.15, -.35), 34, "#8a4a26", tert=blue, prim="#5a3a20", edges=False)
    mark(p, [(218, 94), (226, 94), (226, 102), (218, 102)], "#f2e070")
    eye(p, 216, 96, 2.8, iris="#f0e080", pupil="#151210")
    beak(p, (224, 102), 12, 12, 9, "#e8d070", "chicken")


@bird("goldfinch", "Goldfinch")
def goldfinch(p):
    """on a twig: the crimson face round the long, sharp ivory cone of a bill, the head pied black and white, the warm
    buff-brown back and breast sides, the white belly; black wings with the broad gold bar and white tips, the black
    tail spotted white"""
    buff, white, red, blk, gold = "#b8906a", "#f4f0ea", "#d8202a", "#18181a", "#f2c81a"
    branch(p, [(6, 188), (130, 184), (250, 178)], 12, leaves=[((60, 186), (40, 208), 13)])
    F = BF(118, 132, 52, 32, 28)
    d, T = tail(p, F(-.86, 0), 146, 58, 20, blk, "notch", lines=0)
    with p.clip(d): p.circle(*T(.8, 0), 3, white, line=False)
    p.path(d, "none", line=outline(blk))
    legs(p, F(.1, .6), (124, 174), (130, 184), "#d8b0a4", 4.5, toes="perch", toe=12, by=184, dx=8)
    b = body(p, F, (168, 88, 23, 21), white, nw=(46, 40))
    with b.clip():
        mark(p, [(40, 130), (110, 90), (150, 96), (150, 124), (120, 140), (80, 156)], buff)
        mark(p, [(136, 120), (164, 116), (160, 140), (136, 146)], buff)
        mark(p, [(144, 74), (166, 62), (186, 66), (178, 78), (164, 82), (160, 104), (150, 112), (140, 96)], blk)
        mark(p, [(180, 76), (196, 78), (198, 100), (186, 104), (178, 92)], red)
    w = wing(p, F(.55, -.55), F(-1.25, -.3), 36, blk, bars=[(.05, .62, .55, .32, gold)], prim="#202022", edges=False)
    with w.clip():
        for k in range(4): p.circle(*w.W(.6 + k * .1, .1 + k * .04), 2.4, white, line=False)
    p.path(w.d, "none", line=outline(blk))
    eye(p, 178, 84, 3.2)
    beak(p, (192, 90), 10, 18, 11, "#ecdcc4", "cone", tip="#8a8070", tip_from=.8)


@bird("goose", "Greylag goose")
def goose(p):
    """standing tall: the heavy grey-brown body barred pale by its feather edges, the long thick neck held high, the big
    orange bill with its pale nail, the white under the tail, pink legs and webbed feet"""
    grey, pale, white, org = "#867c6c", "#b0a898", "#f0ece4", "#e88a3a"
    p.shadow(122, 150)
    F = BF(110, 146, 68, 40, 16)
    tail(p, F(-.9, -.1), 196, 34, 24, "#6e685e", "round", tip=white, tip_w=.25, lines=0)
    shp(p, [(48, 146), (70, 150), (70, 168), (48, 166)], white, 2.4)
    legs(p, F(.15, .6), (122, 200), (126, 230), "#e0a0a0", 7, toes="web", toe=30, dx=16)
    b = body(p, F, (184, 60, 20, 17, -6), grey, neck=[F(.7, -.35), (166, 100), (182, 62)], nw=(52, 34, 32))
    with b.clip():
        mark(p, [(80, 170), (150, 150), (170, 190), (100, 200)], pale)
        vbars(p, (60, 140, 150, 190), shade(grey, -.15), gap=9, w=2)
    w = wing(p, F(.6, -.55), F(-1.2, -.35), 54, shade(grey, -.05), prim="#5a5448", edges=False)
    with w.clip(): scales(p, w.box, "#d8d0c0", r=7, w=2)
    p.path(w.d, "none", line=outline(grey))
    eye(p, 190, 56, 3.2)
    beak(p, (200, 64), 14, 34, 18, org, "duck", nail="#f0ece0")


@bird("great-auk", "Great auk", note="extinct since 1844: the flightless 'first penguin' of the North Atlantic")
def great_auk(p):
    """upright on a rock: black above, white below, the big white oval patch in front of the eye, the deep black bill
    grooved white, the tiny wings; black webbed feet"""
    blk, white = "#16161a", "#f6f4ee"
    rock(p, 30, 236, 204, "#8a8680")
    F = BF(118, 128, 72, 40, 78)
    tail(p, F(-.92, 0), 100, 18, 18, blk, "point", lines=0)
    legs(p, F(-.5, .4), (124, 196), (128, 204), "#1a1a1c", 7, toes="web", toe=26, gy=206, dx=14)
    b = body(p, F, (148, 50, 24, 21), blk, nw=(56, 46), profile="plump")
    with b.clip():
        mark(p, [(140, 86), (160, 76), (176, 120), (166, 190), (140, 210), (130, 150)], white)
        oval(p, 154, 44, 9, 6, white, line=False, rot=-10)
    wing(p, F(.5, -.4), F(-.4, .2), 30, shade(blk, .1), shape="round", edges=False)
    eye(p, 164, 46, 3.2)
    T = beak(p, (170, 54), 16, 32, 22, "#18181a", "hook", lo="#18181a")
    for k in (.35, .5, .65): line(p, [T(k * 32, -9), T(k * 32 + 3, 4)], "#f0f0ea", 1.8)


@bird("great-crested-grebe", "Great crested grebe", note="riding low on the water")
def great_crested_grebe(p):
    """in breeding dress on the water: the long, low body, rufous on the flanks and dark brown above, the slender neck
    held straight up, white in front and dark behind; the white face, the chestnut tippets edged black fanned out
    behind the cheeks, the two black ear tufts up from the crown; the dagger bill pink, the red eye"""
    brown, white, chest, blk, flank = "#4e3e30", "#f6f4f0", "#c06a34", "#141210", "#9a6a44"
    F = BF(112, 178, 76, 30, 4)
    b = body(p, F, (182, 70, 16, 14), flank, neck=[F(.75, -.3), (174, 132), (176, 86)], nw=(32, 22, 20), profile="boat")
    with b.clip():
        mark(p, [(30, 164), (100, 146), (150, 150), (164, 160), (100, 172), (40, 180)], brown)
        mark(p, [(160, 156), (164, 100), (170, 66), (180, 60), (174, 100), (172, 150)], brown)
        mark(p, [(174, 150), (176, 92), (186, 78), (196, 90), (192, 150)], white)
        mark(p, [(178, 62), (200, 66), (198, 86), (180, 88)], white)
        mark(p, [(166, 52), (198, 56), (196, 64), (170, 66)], blk)
    wing(p, F(.55, -.6), F(-1.0, -.5), 30, shade(brown, .05), shape="round", edges=False)
    leaf(p, (172, 60), (158, 36), 11, blk, width=2.2)
    leaf(p, (178, 58), (172, 32), 11, blk, width=2.2)
    for pts in ([(186, 70), (172, 66), (154, 68), (142, 82), (158, 86), (180, 80)],
                [(186, 74), (170, 76), (148, 92), (148, 108), (166, 102), (186, 86)],
                [(188, 78), (178, 92), (166, 112), (180, 114), (194, 94)]):
        d = shp(p, pts, chest, 2.4)
        with p.clip(d): p.path(d, "none", line=blk, width=8)
        p.path(d, "none", line=blk, width=2.4)
    mark(p, [(178, 62), (198, 64), (200, 80), (194, 94), (186, 98), (180, 86), (176, 72)], white)
    eye(p, 188, 68, 2.6, iris="#d02020", pupil="#151210")
    beak(p, (194, 72), 6, 32, 8, "#c8686a", "dagger")
    pool(p, 194, col="#6fa8c8")