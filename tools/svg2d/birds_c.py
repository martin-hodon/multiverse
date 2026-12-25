"""birds_c.py -- the 2D birds, third batch (pigeon .. zebra finch), drawn on birdlib's anatomy (birds_a.py the first
batch). Side view facing right, standing on GROUND or perching (a few in flight or a special pose: see their notes);
posture by kind, the field marks big and true."""
import math
from core import GROUND, asset, shade, mix, outline
from birdlib import (compact, oval, leaf, patch, shaggy_pts, rsmooth, BF, LF, body, wing, spread_wing, tail, streamer, leg,
                     legs, beak, nostril, eye, crest, comb, wattle, mark, shp, line, strand, tube, bars, vbars, spots, scales,
                     streaks, dashes, vermic, branch, water, pool, rock, post, trunk, reeds, ell, lerp)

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


@bird("pigeon", "Feral pigeon", dx=10)
def pigeon(p):
    """a feral rock pigeon walking: plump and blue-grey, the head darker, the neck glossed green and purple, two black
    bars across the pale folded wing, the dark band at the tail's end; the white cere over the short dark bill, the
    orange eye, red legs"""
    grey, dark, blk, pale = "#8e96a6", "#5e6676", "#26282e", "#aab2c0"
    p.shadow(128, 140)
    F = BF(118, 152, 62, 38, 16)
    tail(p, F(-.9, -.1), 190, 58, 24, dark, "round", tip=blk, tip_w=.22, lines=1)
    legs(p, F(.15, .6), (128, 204), (136, 230), "#c84a4a", 5, toes="perch", toe=14, dx=14)
    b = body(p, F, (186, 104, 19, 18), grey, nw=(46, 36))
    with b.clip():
        mark(p, [(160, 80), (210, 84), (208, 120), (176, 128), (164, 112)], shade(grey, -.12))
        mark(p, [(156, 112), (190, 118), (190, 132), (160, 140)], "#3a8a6a")
        mark(p, [(150, 132), (190, 128), (192, 146), (150, 152)], "#7a4a8a")
    wing(p, F(.6, -.5), F(-1.25, -.3), 46, pale, bars=[(.18, .7, .42, .12, blk), (.24, .76, .68, .12, blk)], prim=dark, edges=False)
    eye(p, 192, 100, 3.4, iris="#e8802a", pupil="#151210")
    beak(p, (203, 106), 14, 16, 8, "#2a2a2e", "thin", cere="#ecece4", cere_to=.38)


@bird("pipit", "Meadow pipit")
def pipit(p):
    """in rough grass: a slim, long-tailed little ground bird, olive-brown above streaked dark, the pale eyebrow, buff-
    white beneath with the breast and flanks thickly streaked; the thin straight bill, white outer tail feathers, pink
    legs with the long hind claw"""
    olive, buff, dark = "#94865a", "#efe2c4", "#4a3e2a"
    p.shadow(132, 130)
    F = BF(126, 154, 56, 30, 18)
    tail(p, F(-.88, -.1), 188, 66, 20, shade(olive, -.2), "notch", lines=1, edge="#f4f2ec")
    legs(p, F(.1, .6), (132, 204), (140, 230), "#d8a898", 4, toes="perch", toe=15)
    b = body(p, F, (188, 114, 20, 18), buff)
    with b.clip():
        with patch(p, [(30, 150), (90, 124), (150, 112), (200, 100), (214, 106), (186, 106), (160, 126), (100, 150), (50, 166)], olive):
            dashes(p, (30, 96, 200, 160), dark, L=7, w=1.6, gap=9)
        dashes(p, (150, 124, 196, 176), dark, L=8, w=1.8, gap=8)
        line(p, [(180, 106), (192, 104), (204, 108)], "#f2ead0", 2.4)
    w = wing(p, F(.6, -.5), F(-1.25, -.3), 40, olive, prim=shade(olive, -.2), tert=shade(olive, -.1), edges=True, lines=2)
    with w.clip(): dashes(p, w.box, dark, L=8, w=1.8, gap=11)
    p.path(w.d, "none", line=outline(olive))
    eye(p, 194, 110, 3.2)
    beak(p, (206, 116), 8, 18, 7, "#5a4a3a", "thin", lo="#c8a888")


@bird("plover", "Ringed plover")
def plover(p):
    """on the beach: small, round and big-headed, sandy-brown above, white below; the black mask through the eye, the
    white forehead under the black band across the forecrown, the white collar and the black breast band; the short
    orange bill tipped black, orange legs"""
    sand, white, blk, org = "#b8a07a", "#f8f6f0", "#18181a", "#f0a030"
    p.shadow(124, 120)
    F = BF(118, 164, 52, 34, 8)
    tail(p, F(-.9, -.15), 190, 32, 18, shade(sand, -.15), "square", lines=0)
    legs(p, F(.1, .6), (126, 206), (130, 230), org, 5, toes="wader", toe=16, dx=12)
    b = body(p, F, (174, 122, 22, 21), white, nw=(52, 44), profile="plump")
    with b.clip():
        mark(p, [(40, 150), (90, 132), (146, 128), (160, 140), (100, 160), (60, 170)], sand)
        mark(p, [(156, 102), (200, 100), (198, 108), (160, 116)], sand)
        mark(p, [(176, 100), (194, 100), (194, 106), (178, 108)], blk)
        mark(p, [(178, 114), (200, 118), (198, 126), (170, 132), (160, 126)], blk)
        mark(p, [(150, 140), (186, 138), (192, 152), (152, 156)], blk)
    wing(p, F(.6, -.55), F(-1.2, -.35), 34, sand, prim=shade(sand, -.3), edges=False)
    eye(p, 184, 118, 3.2)
    beak(p, (192, 124), 8, 22, 10, org, "dagger", tip=blk, tip_from=.55)


@bird("potoo", "Common potoo", note="by day, posing bolt upright as a stump on a broken branch")
def potoo(p):
    """bolt upright on the end of a broken stump, the bill raised: mottled and streaked grey-brown like bark, the big
    flat head with the huge yellow eye, the tiny bill over a vast gape, the long tail hanging down the stump"""
    bark, dark, pale = "#8a7a66", "#4a3e30", "#c8b8a0"
    trunk(p, 90, 142, top=160, col="#7a6a54")
    p.shadow(116, 80)
    F = BF(118, 102, 70, 30, 86)
    d, T = tail(p, F(-.92, 0), 92, 56, 22, shade(bark, -.1), "round", lines=0)
    with p.clip(d): bars(p, (100, 150, 140, 240), dark, gap=7, w=2, slant=-2)
    p.path(d, "none", line=outline(bark))
    b = body(p, F, (124, 38, 23, 19, -30), bark, nw=(50, 42))
    with b.clip():
        dashes(p, (90, 30, 150, 170), dark, L=10, w=1.6, gap=9)
        mark(p, [(128, 54), (148, 46), (152, 64), (134, 72)], pale)
    w = wing(p, F(.7, -.6), F(-.95, -.7), 32, shade(bark, -.05), edges=False)
    with w.clip(): dashes(p, w.box, dark, L=8, w=1.6, gap=8)
    p.path(w.d, "none", line=outline(bark))
    eye(p, 132, 32, 7, iris="#f0d030", pupil="#151210")
    line(p, [(122, 23), (134, 21), (144, 25)], dark, 2.2)
    beak(p, (144, 34), -62, 14, 14, "#3a3028", "thin")


@bird("puffin", "Atlantic puffin")
def puffin(p):
    """standing upright on the cliff top: stocky, black above and white below, the pale grey-white face under the black
    crown and over the black collar; the big flat-sided triangular bill banded blue-grey at its root, a yellow ridge,
    orange-red at the tip; the red eye ring and the dark triangle over the eye; orange webbed feet"""
    blk, white, face, org = "#1c1e22", "#f6f4ee", "#e6e6e2", "#e8502a"
    rock(p, 30, 236, 200, "#8e8a84")
    F = BF(118, 142, 58, 34, 64)
    tail(p, F(-.9, 0), 112, 22, 18, blk, "point", lines=0)
    legs(p, F(-.25, .55), (122, 190), (126, 200), "#f07a30", 6, toes="web", toe=22, gy=202, dx=10)
    b = body(p, F, (150, 80, 25, 23), blk, nw=(52, 46))
    with b.clip():
        mark(p, [(134, 112), (160, 100), (172, 140), (160, 190), (132, 196), (128, 150)], white)
        mark(p, [(138, 72), (174, 64), (178, 96), (156, 104), (134, 94)], face)
    T = beak(p, (170, 82), 14, 26, 30, org, "cone", cere="#7a8ea0", cere_to=.3)
    line(p, [T(8, -13), T(9, 12)], "#f0d040", 2.4)
    for k in (.55, .75): line(p, [T(k * 26, -9 + k * 6), T(k * 26 + 2, 6)], "#f4a080", 1.6)
    eye(p, 160, 76, 2.8, ring="#e85030", ring_w=1.2)
    shp(p, [(152, 70), (160, 66), (166, 70)], "#3a3a40", 1.4)


@bird("quail", "Common quail")
def quail(p):
    """crouching in the corn: tiny, round and almost tailless, sandy-brown streaked with long pale buff shaft streaks,
    the striped head -- the pale crown stripe, the pale stripe over the eye and the dark line through it -- the
    cock's dark throat anchor; the warm buff breast; short pinkish legs"""
    sand, buff, dark, pale = "#a88a5e", "#d8b07a", "#4a3a26", "#f0e0b8"
    p.shadow(130, 150)
    F = BF(122, 182, 62, 38, 6)
    tail(p, F(-.92, -.2), 196, 20, 18, shade(sand, -.1), "round", lines=0)
    legs(p, F(.15, .6), (132, 214), (138, 230), "#d8a890", 4.5, toes="perch", toe=14, dx=12)
    b = body(p, F, (182, 148, 19, 18), sand, nw=(48, 38), profile="plump")
    with b.clip():
        mark(p, [(140, 170), (190, 160), (200, 190), (170, 220), (140, 214)], buff)
        dashes(p, (140, 166, 196, 214), shade(buff, -.25), L=7, w=1.4, gap=9)
        p.stroke("".join("M%d,%d l-18,4" % (60 + k * 16, 156 + (k % 3) * 9) for k in range(6)), pale, 3)
        line(p, [(168, 134), (184, 130), (198, 134)], pale, 2.6)
        line(p, [(176, 144), (190, 142), (200, 146)], pale, 2.6)
        line(p, [(178, 150), (190, 149)], dark, 2.4)
        line(p, [(184, 158), (194, 164), (200, 160)], dark, 3)
    w = wing(p, F(.6, -.6), F(-1.0, -.45), 36, shade(sand, -.06), shape="round", edges=False)
    with w.clip():
        bars(p, w.box, dark, gap=8, w=2, slant=8)
        p.stroke("".join("M%d,%d l-16,3" % (80 + k * 18, 150 + (k % 2) * 10) for k in range(5)), pale, 2.6)
    p.path(w.d, "none", line=outline(sand))
    eye(p, 188, 144, 3)
    beak(p, (198, 150), 14, 12, 9, "#5a4a3a", "chicken")


@bird("quetzal", "Resplendent quetzal", note="the cock, his long tail plumes hanging below the branch")
def quetzal(p):
    """the cock on a cloud-forest branch: shining green head, breast, back and wings, the crimson belly, the rounded
    bristly crest over the forehead, the small yellow bill; the long green tail-covert plumes hanging far below the
    branch over the white underside of the tail"""
    green, crim, white = "#2aa060", "#d0203a", "#f4f4f0"
    branch(p, [(6, 124), (130, 120), (250, 114)], 14, leaves=[((200, 118), (226, 140), 16), ((40, 122), (20, 100), 14)], leaf_col="#4a8a3e")
    for pts, w in (([(110, 140), (100, 196), (82, 250)], 15), ([(118, 140), (120, 200), (112, 252)], 13)):
        streamer(p, pts[0], pts[1:], w, shade(green, -.1 if w > 14 else .05))
    F = BF(134, 86, 50, 34, 66)
    d, T = tail(p, F(-.9, 0), 100, 54, 20, white, "square", lines=0)
    with p.clip(d): bars(p, (100, 120, 150, 170), "#2a2a2a", gap=8, w=2)
    p.path(d, "none", line=outline(white))
    legs(p, F(-.1, .6), (140, 112), (144, 120), "#8a8a5a", 4.5, toes="zygo", toe=10, by=120, dx=6)
    b = body(p, F, (156, 38, 23, 21), green, nw=(46, 40), extra=[rsmooth([(140, 28), (148, 10), (168, 10), (182, 26), (176, 36)])])
    with b.clip():
        mark(p, [(128, 92), (160, 80), (176, 110), (150, 142), (118, 130)], crim)
        mark(p, [(130, 40), (160, 30), (150, 70), (130, 80)], shade(green, .15))
    wing(p, F(.6, -.55), F(-1.2, -.25), 34, shade(green, -.08), prim="#1e3a2a", edges=False)
    eye(p, 168, 34, 3.8)
    beak(p, (176, 42), 16, 14, 10, "#f0d040", "chicken")


@bird("rail", "Water rail")
def rail(p):
    """in the reeds: a secretive marsh bird, narrow from side to side, the long, slightly down-curved red bill; olive-
    brown streaked black above, the face and breast slate-grey, the flanks barred black and white, the short cocked
    tail over white undertail; pinkish legs with long toes"""
    slate, olive, blk, red = "#6a7280", "#8a7046", "#1c1c1c", "#d03a2a"
    reeds(p, [26, 52, 206, 232], top=40)
    p.shadow(122, 140)
    F = BF(116, 160, 58, 28, 10)
    tail(p, F(-.88, -.2), 204, 30, 18, shade(olive, -.15), "round", lines=0)
    shp(p, [(60, 162), (76, 164), (76, 176), (60, 174)], "#f4f2ec", 2.2)
    legs(p, F(.1, .6), (124, 198), (132, 230), "#c88070", 5, toes="wader", toe=24, dx=14)
    b = body(p, F, (174, 126, 16, 15), slate, nw=(36, 28), profile="slim")
    with b.clip():
        with patch(p, [(40, 150), (100, 136), (150, 130), (170, 118), (182, 112), (190, 120), (160, 140), (100, 154), (50, 168)], olive):
            dashes(p, (40, 110, 190, 160), blk, L=8, w=2, gap=9)
        with patch(p, [(60, 166), (130, 170), (150, 178), (110, 192), (70, 190)], blk):
            vbars(p, (50, 160, 160, 200), "#f4f2ec", gap=7, w=2.6, slant=-4)
    wing(p, F(.6, -.55), F(-1.0, -.4), 30, olive, prim=shade(olive, -.25), edges=False)
    eye(p, 180, 122, 3, iris="#c8202a", pupil="#151210")
    beak(p, (188, 128), 14, 40, 9, red, "decurved", curve=.07)


@bird("raven", "Common raven", dx=3)
def raven(p):
    """the great black crow: glossy black all over, the massive arched bill, the shaggy throat hackles, the flat crown
    and the long wedge-shaped tail; black legs"""
    blk = "#18181c"
    p.shadow(128, 160)
    F = BF(116, 146, 66, 38, 20)
    tail(p, F(-.9, -.05), 190, 56, 26, shade(blk, -.1), "wedge", lines=2)
    leg(p, F(0, .6), (108, 196), (100, 230), shade(blk, .15), 6.5, toes="perch", toe=20)
    leg(p, F(.15, .6), (128, 198), (138, 230), blk, 6.5, toes="perch", toe=20)
    b = body(p, F, (190, 94, 26, 22, -6), blk, nw=(50, 42))
    with b.clip(): mark(p, [(60, 120), (130, 110), (170, 116), (120, 136)], "#2a3048", opacity=.8)
    for k in range(5):
        leaf(p, (182 + k * 4, 106), (176 + k * 4, 126 + (k % 2) * 4), 8, shade(blk, .1), width=1.8)
    wing(p, F(.6, -.5), F(-1.4, -.25), 46, "#24262e", prim="#16161a", lines=3)
    eye(p, 198, 88, 3.6, iris="#2a2220")
    T = beak(p, (208, 96), 12, 38, 22, "#141414", "heavy", curve=.06)
    mark(p, T.P([(-.1, -.5), (.3, -.4), (.32, .05), (-.1, .1)]), "#26262c")


@bird("rhea", "Greater rhea")
def rhea(p):
    """striding over the pampas: smaller than an ostrich, grey-brown, the plumage soft and loose hanging in drooping
    locks; the long neck feathered to the head, grey, black at its foot (the cock); the flat bill, long grey legs with
    three toes"""
    grey, neck, blk, leg_c = "#8a8070", "#9a9a96", "#2a2828", "#7a7468"
    p.shadow(118, 150)
    F = BF(102, 110, 64, 44, 4)
    leg(p, F(0, .6), (88, 172), (80, 230), shade(leg_c, -.2), 10, toes="ratite", toe=24)
    leg(p, F(.15, .6), (112, 174), (126, 230), leg_c, 10, toes="ratite", toe=24)
    for x, L in ((46, 30), (72, 34), (98, 30), (124, 26)):
        leaf(p, (x, 140), (x - 8, 140 + L), 14, shade(grey, -.06), width=2.2)
    b = body(p, F, (204, 24, 14, 12), grey, neck=[F(.82, -.3), (168, 70), (182, 36), (198, 24)], nw=(38, 22, 18, 17),
             body_pts=shaggy_pts(F, n=20, depth=.3, seed=7))
    with b.clip():
        mark(p, [(160, 90), (172, 50), (190, 16), (222, 18), (200, 50), (184, 100)], neck)
        mark(p, [(128, 96), (150, 66), (172, 58), (192, 72), (190, 104), (170, 120), (140, 118)], blk)
        p.stroke("".join("M%d,%d l-6,%d" % (40 + k * 14, 90 + k % 2 * 8, 50 + k % 3 * 6) for k in range(10)), shade(grey, -.25), 1.6)
    wing(p, F(.5, -.5), F(-.8, -.1), 40, shade(grey, .08), shape="round", edges=False)
    eye(p, 208, 20, 2.8)
    beak(p, (216, 26), 8, 18, 9, "#5a5650", "duck")


@bird("roadrunner", "Greater roadrunner", note="running", dx=6)
def roadrunner(p):
    """on the desert track, running: slim and long-legged, the long dark tail cocked up and tipped white, the shaggy
    crest; streaked brown-black and buff above, the neck and breast buff streaked dark; the bare blue and red skin
    behind the eye; the long dark bill; blue-grey legs, two toes forward and two back"""
    buff, dark, tailc = "#d8c8a0", "#3a3026", "#2a2a30"
    p.shadow(126, 160)
    F = BF(126, 142, 52, 26, 16)
    tail(p, F(-.9, -.1), 204, 84, 22, tailc, "round", tip="#f4f2ec", tip_w=.12, lines=1, edge="#5a4a3a")
    leg(p, F(0, .6), (106, 182), (92, 226), shade("#8a9aa8", -.2), 5, toes="zygo", toe=16)
    leg(p, F(.15, .6), (140, 186), (152, 230), "#8a9aa8", 5, toes="zygo", toe=16)
    crest_d = rsmooth([(170, 80), (156, 70, 0), (164, 66), (176, 70), (166, 60, 0), (184, 70), (192, 84)])
    b = body(p, F, (184, 92, 17, 15), buff, nw=(34, 28), extra=[crest_d])
    with b.clip():
        with patch(p, [(40, 140), (90, 120), (150, 116), (160, 60), (200, 76), (180, 90), (166, 128), (100, 150), (60, 156)], dark):
            dashes(p, (40, 56, 200, 160), buff, L=8, w=1.8, gap=9)
        dashes(p, (160, 100, 196, 150), dark, L=6, w=1.4, gap=8)
    w = wing(p, F(.6, -.5), F(-1.2, -.3), 30, dark, edges=False)
    with w.clip(): dashes(p, w.box, buff, L=7, w=1.6, gap=10)
    p.path(w.d, "none", line=outline(dark))
    mark(p, [(184, 96), (192, 94), (192, 100), (184, 102)], "#3a7ac8")
    mark(p, [(178, 98), (184, 96), (184, 102), (178, 102)], "#e04a2a")
    eye(p, 192, 88, 3, iris="#d8a030", pupil="#151210")
    beak(p, (198, 94), 8, 34, 10, "#2a2622", "dagger", curve=.03)


@bird("robin", "European robin")
def robin(p):
    """on the ground, upright and round: olive-brown above, the orange-red face and breast edged blue-grey, the white
    belly; the big dark eye, the thin insect-eater's bill, long slim legs"""
    olive, org, grey, white = "#8a7a56", "#ea6e2c", "#9aa4b0", "#f2eee6"
    p.shadow(132, 120)
    F = BF(124, 156, 52, 38, 30)
    tail(p, F(-.88, -.05), 196, 54, 22, shade(olive, -.12), "square", lines=1)
    legs(p, F(.15, .6), (132, 206), (138, 230), "#8a6a5a", 4, toes="perch", toe=14, dx=10)
    b = body(p, F, (176, 110, 25, 23), olive, nw=(56, 46), profile="plump")
    with b.clip():
        mark(p, [(122, 184), (170, 166), (180, 200), (124, 210)], white)
        line(p, [(150, 94), (148, 124), (146, 150), (150, 176)], grey, 6)
        mark(p, [(156, 92), (196, 100), (204, 126), (180, 168), (156, 180), (148, 140)], org)
    wing(p, F(.55, -.55), F(-1.15, -.3), 40, shade(olive, -.05), prim=shade(olive, -.2), lines=2)
    eye(p, 186, 104, 4.4)
    beak(p, (200, 112), 10, 16, 8, "#2a2420", "thin")


@bird("rockhopper-penguin", "Southern rockhopper penguin")
def rockhopper(p):
    """on the rocks: the smallest crested penguin, slate-black above and on the head and throat, white below; the
    spiky yellow eyebrow plumes flaring back from over the red eye; the stubby orange-red bill, pink feet, the
    flipper held a little out"""
    blk, white, yel, red = "#22262e", "#f6f4ee", "#f2d030", "#d04a2a"
    rock(p, 24, 240, 204, "#8a8680")
    F = BF(118, 140, 64, 36, 84)
    tail(p, F(-.92, 0), 100, 18, 14, blk, "point", lines=0)
    legs(p, F(-.5, .5), (126, 198), (130, 204), "#e8a0a0", 6, toes="web", toe=22, gy=206, dx=12)
    b = body(p, F, (130, 66, 24, 22), blk, nw=(56, 48), profile="plump")
    with b.clip():
        mark(p, [(128, 106), (150, 96), (162, 150), (152, 200), (124, 208), (132, 150)], white)
    wing(p, F(.55, -.3), F(-.45, .5), 22, shade(blk, .1), shape="round", edges=False)
    for t in ((96, 44), (94, 58), (100, 34), (104, 66)):
        leaf(p, (140, 56), t, 6, yel, width=1.6)
    line(p, [(150, 56), (140, 55)], yel, 3)
    eye(p, 146, 60, 3, iris=red, pupil="#151210")
    beak(p, (152, 70), 16, 20, 14, "#d8502a", "heavy")


@bird("roller", "European roller")
def roller(p):
    """on a dead branch: stout and big-headed, the head, neck and underparts bright turquoise-blue, the back cinnamon-
    chestnut, the folded wing turquoise at the shoulder and deep violet-blue along the flight feathers; the strong black
    bill slightly hooked, the dark line through the eye"""
    turq, chest, light, deep = "#3aa8c8", "#b8703a", "#5ac8e0", "#1e3e9a"
    branch(p, [(6, 188), (130, 184), (250, 178)], 14, twig=[(200, 182), (228, 160)])
    F = BF(116, 132, 56, 36, 30)
    tail(p, F(-.86, 0), 144, 62, 24, "#3a8aa8", "square", tip=deep, tip_w=.15, lines=1)
    legs(p, F(.1, .6), (124, 176), (130, 188), "#c8b090", 5, toes="perch", toe=12, by=186, dx=8)
    b = body(p, F, (170, 86, 26, 24), turq, nw=(58, 48), profile="plump")
    with b.clip():
        mark(p, [(40, 130), (100, 96), (140, 84), (152, 100), (110, 132), (70, 152)], chest)
        line(p, [(178, 88), (196, 86)], "#1a2a3a", 3)
    wing(p, F(.55, -.55), F(-1.25, -.3), 44, "#2a6ac0", cov=light, cov_to=.4, prim=deep, edges=True, lines=2)
    eye(p, 180, 82, 3.6)
    beak(p, (194, 90), 10, 26, 15, "#18181a", "heavy", curve=.08)


@bird("rooster", "Rooster")
def rooster(p):
    """a cock standing proud: the tall serrated red comb and long wattles, the white ear lobe, the gold-orange hackles
    over the neck and the saddle feathers falling over the wing's end, the deep red back, the black breast, the
    arching black-green sickle feathers of the tail; the yellow bill, yellow legs with spurs"""
    red, gold, blk, sick, comb_c = "#9a2a1a", "#e8902a", "#1e2420", "#1d3a30", "#d8282a"
    p.shadow(126, 150)
    for pts, w in (([(84, 128), (60, 66), (28, 56), (10, 90)], 13), ([(80, 132), (52, 84), (24, 82), (14, 112)], 12),
                   ([(84, 134), (70, 60), (48, 42), (34, 58)], 11), ([(78, 140), (44, 112), (26, 126), (24, 146)], 11)):
        strand(p, pts, (w, w * .8, w * .5), sick, tip=True)
    F = BF(122, 150, 58, 40, 26)
    leg(p, F(0, .6), (114, 200), (108, 230), shade("#e8b030", -.2), 7, toes="perch", toe=18)
    leg(p, F(.15, .6), (134, 200), (140, 230), "#e8b030", 7, toes="perch", toe=18)
    b = body(p, F, (190, 80, 18, 18), red, neck=[F(.6, -.4), (176, 110), (186, 86)], nw=(48, 38, 34))
    with b.clip():
        mark(p, [(150, 120), (192, 110), (204, 150), (180, 196), (140, 194)], blk)
        with patch(p, [(160, 58), (212, 64), (206, 100), (196, 130), (170, 146), (150, 132), (154, 96)], gold):
            dashes(p, (150, 90, 210, 146), "#c86a1a", L=12, w=1.6, gap=9)
    for k in range(5):
        leaf(p, (110 - k * 6, 118 + k * 2), (70 - k * 4, 150 + k * 4), 12, gold if k % 2 else "#d87a20", width=2)
    wing(p, F(.5, -.5), F(-.95, -.35), 50, "#7a1e14", prim=sick, tert="#a0401e", shape="round", edges=False)
    comb(p, [(172, 64), (204, 66)], comb_c, n=5, h=16)
    mark(p, [(194, 74), (208, 74), (210, 90), (196, 92)], comb_c)
    wattle(p, (202, 92), 22, 11, comb_c)
    oval(p, 184, 88, 4, 5, "#f0ece4", width=1.6)
    eye(p, 196, 78, 3, iris="#e0901e", pupil="#151210")
    beak(p, (206, 84), 18, 16, 11, "#e8c040", "chicken")


@bird("saddle-billed-stork", "Saddle-billed stork")
def saddle_billed_stork(p):
    """wading: the tallest stork, the black head, neck, wing coverts and tail on the white body and flight feathers;
    the huge bill red with the black band and the yellow saddle shield at its root; long black legs with pink 'knees'
    and pink feet; the yellow eye"""
    white, blk, red, yel, pink = "#f4f4f0", "#18181a", "#d82a2a", "#f0c830", "#e890a0"
    p.shadow(108, 110)
    F = BF(98, 112, 56, 28, 8)
    tail(p, F(-.92, -.1), 190, 30, 20, blk, "square", lines=0)
    legs(p, F(.05, .6), (104, 172), (110, 228), blk, 5, toes="wader", toe=18, dx=14)
    for x in (90, 104): p.circle(x, 172, 4.6, pink, line=outline(pink), width=1.4)
    for x in (96, 110): line(p, [(x, 230), (x + 18, 230)], pink, 4)
    b = body(p, F, (170, 34, 13, 12), white, neck=[F(.78, -.3), (156, 84), (162, 56), (168, 40)], nw=(26, 16, 14, 14))
    with b.clip(): mark(p, [(140, 110), (150, 60), (156, 20), (190, 22), (178, 50), (168, 90), (156, 120)], blk)
    wing(p, F(.62, -.6), F(-1.2, -.3), 40, blk, sec=white, prim=white, edges=False)
    T = beak(p, (178, 38), 14, 60, 14, red, "dagger")
    mark(p, T.P([(.34, -.42), (.5, -.32), (.5, .36), (.34, .4)]), blk)
    shp(p, T.P([(-.05, -.62), (.2, -.66), (.22, -.38), (-.05, -.36)]), yel, 1.6)
    eye(p, 172, 30, 2.6, iris=yel, pupil="#151210")


@bird("sage-grouse", "Greater sage-grouse", note="the cock displaying at the lek")
def sage_grouse(p):
    """the displaying cock, upright: the spiky fan of stiff pointed tail feathers raised behind him, the great white ruff
    of the breast with the two bare yellow air sacs blown out, the black throat and bib, the small head with the yellow
    comb over the eye and the plumes at the nape; mottled grey-brown above, the black belly; feathered legs"""
    brown, white, blk, yel = "#8a7a64", "#f4f2ec", "#1e1c1a", "#e8d878"
    p.shadow(122, 140)
    pts, dots = [(92, 160, 0)], ""
    for k in range(23):
        a = math.radians(140 + k * 6)
        L = (80 if k % 4 == 0 else 70) if k % 2 == 0 else 40
        pts.append((86 + L * math.cos(a), 146 + L * math.sin(a), 0))
        if k % 2 == 0: dots += "M%d,%dh0" % (86 + (L - 7) * math.cos(a), 146 + (L - 7) * math.sin(a))
    d = shp(p, pts, "#4a3a2a", 2)
    with p.clip(d): p.stroke("".join("M86,146L%d,%d" % (86 + 76 * math.cos(math.radians(140 + k * 12)), 146 + 76 * math.sin(math.radians(140 + k * 12))) for k in range(12)), "#2a2018", 1.6)
    p.stroke(dots, "#f0ece4", 4)
    F = BF(120, 154, 54, 38, 50)
    legs(p, F(-.1, .6), (126, 206), (132, 230), "#8a8070", 6, toes="feathered", thigh="#6a5a4a", thigh_w=16, toe=14, dx=12)
    b = body(p, F, (170, 72, 15, 14), brown, nw=(40, 30))
    with b.clip():
        mark(p, [(100, 190), (150, 180), (170, 210), (110, 214)], blk)
        mark(p, [(160, 70), (186, 72), (182, 96), (166, 100)], blk)
    ruff = shp(p, [(146, 96), (176, 90), (198, 112), (200, 150), (184, 182), (152, 184), (138, 150)], white, 2.4)
    with p.clip(ruff): scales(p, (140, 96, 204, 186), "#d8d4cc", r=8, w=1.6)
    p.path(ruff, "none", line=outline(white))
    for cy in (120, 148):
        oval(p, 184, cy, 9, 11, yel, width=2)
    w = wing(p, F(.5, -.55), F(-1.0, -.3), 40, shade(brown, -.06), edges=False)
    with w.clip(): spots(p, w.box, "#d8ccb0", r=2, gap=9)
    p.path(w.d, "none", line=outline(brown))
    for k in range(3): line(p, [(160, 64 + k * 3), (146, 54 + k * 6)], blk, 1.6)
    shp(p, [(168, 62), (178, 58), (184, 64), (174, 68)], "#f0d040", 1.6)
    eye(p, 176, 70, 2.6)
    beak(p, (184, 74), 10, 10, 8, "#2a2622", "chicken")


@bird("secretary-bird", "Secretary bird", note="striding through the grass")
def secretary_bird(p):
    """an eagle's hooked head on a crane's frame, striding: pale grey, the black flight feathers, the crest of long black
    quills behind the head, the bare orange face, the long legs feathered black above and bare pinkish below; the long
    graduated tail with its two long central feathers"""
    grey, blk, org, leg_c = "#b0b2b4", "#1c1c1c", "#f08030", "#e8b8a0"
    p.shadow(118, 150)
    F = BF(112, 96, 54, 26, 12)
    d, T = tail(p, F(-.9, -.05), 176, 56, 22, shade(grey, -.1), "wedge", lines=0, tip=blk, tip_w=.25)
    streamer(p, T(.8, 0), [(24, 106), (10, 108)], 7, shade(grey, -.1), tip_col=blk)
    leg(p, F(0, .6), (100, 168), (88, 230), shade(leg_c, -.2), 6, toes="perch", toe=16, thigh="#141414", thigh_w=16)
    leg(p, F(.15, .6), (130, 170), (146, 230), leg_c, 6, toes="perch", toe=16, thigh=blk, thigh_w=16)
    for k in range(6):
        strand(p, [(160, 46 + k * 3), (140 - k * 2, 30 + k * 6), (124 - k * 3, 26 + k * 8)], (5, 4, 3), blk)
    b = body(p, F, (174, 52, 16, 14), grey, nw=(36, 28))
    with b.clip(): mark(p, [(172, 46), (190, 44), (192, 62), (176, 64)], org)
    wing(p, F(.6, -.55), F(-1.25, -.3), 38, grey, sec=blk, prim=blk, edges=False)
    eye(p, 180, 50, 3, iris="#8a5a2a", pupil="#151210")
    beak(p, (188, 56), 12, 20, 14, "#8a8a90", "hook")


@bird("shoebill", "Shoebill")
def shoebill(p):
    """standing stock-still in the swamp: tall and slate blue-grey, the enormous clog of a bill, broad and deep, horn-
    coloured blotched grey, its keel ending in a sharp hooked nail, held down against the breast; the small tuft at the
    back of the head, the pale staring eye; long dark legs"""
    slate, horn = "#7a8a9a", "#c8b890"
    p.shadow(116, 120)
    F = BF(108, 124, 56, 36, 32)
    tail(p, F(-.88, 0), 160, 36, 22, shade(slate, -.1), "round", lines=0)
    legs(p, F(0, .6), (110, 186), (116, 230), "#4a4a50", 7, toes="wader", toe=26, dx=14)
    leaf(p, (150, 54), (130, 44), 10, slate, width=2.2)
    b = body(p, F, (166, 66, 26, 24), slate, nw=(52, 44))
    wing(p, F(.6, -.55), F(-1.2, -.3), 48, shade(slate, -.06), prim=shade(slate, -.25), edges=False)
    eye(p, 174, 58, 4, iris="#e8e8c0", pupil="#151210")
    T = beak(p, (186, 70), 32, 54, 34, horn, "hook")
    with p.clip(rsmooth(T.P([(.05, -.45), (.85, -.1), (.85, .35), (.05, .45)]))):
        spots(p, (180, 56, 240, 130), "#8a8a80", r=3, gap=12)


@bird("shrike", "Red-backed shrike")
def shrike(p):
    """the cock on a thorn bush: the ash-grey crown and nape, the bold black mask from the bill through the eye, the
    chestnut back and wings, the white throat and pinkish breast; the long black tail with white sides; the hooked
    black bill"""
    pink, grey, chest, blk, white = "#f0dcd4", "#9aa0aa", "#a85a34", "#18181a", "#f8f6f2"
    branch(p, [(6, 186), (130, 182), (250, 176)], 12, twig=[(60, 184), (36, 160)])
    p.stroke("M30,186 l-6,8 M80,183 l4,-9 M110,183 l-5,9 M160,181 l5,-9 M200,179 l-4,9 M226,178 l5,-8", "#4a3a2a", 2)
    F = BF(118, 132, 52, 30, 30)
    tail(p, F(-.86, 0), 144, 66, 20, blk, "round", lines=0, edge=white)
    legs(p, F(.1, .6), (124, 174), (130, 182), "#2a2a2a", 4, toes="perch", toe=12, by=182, dx=8)
    b = body(p, F, (170, 86, 22, 20), pink)
    with b.clip():
        mark(p, [(40, 130), (100, 92), (140, 84), (150, 100), (110, 130), (70, 150)], chest)
        mark(p, [(140, 76), (164, 62), (196, 68), (190, 78), (166, 80), (150, 92)], grey)
        mark(p, [(166, 82), (198, 80), (200, 92), (168, 94)], blk)
        mark(p, [(170, 96), (196, 94), (192, 110), (172, 112)], white)
    wing(p, F(.55, -.55), F(-1.25, -.3), 36, chest, prim="#3a2a22", edges=False)
    eye(p, 180, 86, 3.2)
    beak(p, (192, 92), 10, 18, 12, blk, "hook")


@bird("sparrow", "House sparrow")
def sparrow(p):
    """the cock on the ground: a compact streaked bird, the warm brown back streaked black, the grey crown, chestnut from
    the eye round the nape, pale grey cheeks, the black bib; the white wing bar; the grey breast; the stubby dark cone
    of a bill, pinkish legs"""
    grey, brown, chest, blk, white = "#b0b0ac", "#a8784a", "#8a4a26", "#1c1c1c", "#f4f2ee"
    p.shadow(132, 124)
    F = BF(126, 154, 54, 34, 20)
    tail(p, F(-.88, -.1), 190, 56, 22, "#5a4a3a", "notch", lines=1)
    legs(p, F(.1, .6), (132, 204), (140, 230), "#b88a78", 4.5, toes="perch", toe=14)
    b = body(p, F, (186, 112, 22, 21), grey)
    with b.clip():
        with patch(p, [(30, 150), (90, 124), (150, 116), (160, 136), (100, 156), (50, 170)], brown):
            dashes(p, (30, 110, 160, 160), blk, L=8, w=2, gap=10)
        mark(p, [(164, 96), (204, 94), (204, 100), (186, 104), (176, 118), (170, 130), (160, 124)], chest)
        mark(p, [(168, 90), (200, 90), (198, 98), (172, 100)], "#8a8a8a")
        mark(p, [(184, 120), (206, 118), (204, 142), (188, 150), (178, 134)], blk)
    w = wing(p, F(.6, -.5), F(-1.2, -.3), 42, chest, prim="#4a3a2a", bars=[(.1, .55, .55, .1, white)], tert="#6a4a30", edges=False)
    with w.clip(): dashes(p, (w.box[0], w.box[1], w.box[2], w.box[1] + 20), blk, L=7, w=2, gap=10)
    p.path(w.d, "none", line=outline(chest))
    eye(p, 192, 106, 3.2)
    beak(p, (206, 114), 8, 15, 12, "#2a2a2c", "cone")


@bird("spoonbill", "Eurasian spoonbill")
def spoonbill(p):
    """wading: all white, the long flat black bill spreading at its end into the round spatula tipped yellow; the
    shaggy crest of the breeding bird hanging from the nape, the buff wash on the breast; long black legs"""
    white, blk, buff, yel = "#f6f6f2", "#1c1c1e", "#f0d890", "#e8c840"
    p.shadow(108, 110)
    F = BF(96, 120, 56, 28, 8)
    tail(p, F(-.92, -.1), 188, 26, 18, white, "round", lines=0)
    legs(p, F(.05, .6), (102, 178), (108, 230), blk, 5, toes="wader", toe=18, dx=14)
    for k in range(5):
        leaf(p, (154, 58 + k), (124 - k * 3, 52 + k * 6), 9, shade(white, -.04), width=2)
    b = body(p, F, (166, 64, 15, 13), white, neck=[F(.78, -.3), (152, 96), (156, 74), (162, 66)], nw=(28, 20, 18, 18))
    with b.clip(): mark(p, [(136, 112), (152, 100), (164, 116), (150, 130)], buff)
    wing(p, F(.62, -.6), F(-1.2, -.3), 36, white, prim=shade(white, -.1), edges=True, lines=2)
    eye(p, 170, 60, 2.8, iris="#c82a2a", pupil="#151210")
    T = LF((176, 64), 22)
    sp = shp(p, [T(0, -5), T(36, -3), T(44, -4), T(52, -8), T(60, -6), T(63, 0), T(60, 6), T(52, 8), T(44, 4), T(36, 3), T(0, 5)], blk, 2.2, t=.7)
    with p.clip(sp): mark(p, [T(55, -12), T(70, -12), T(70, 12), T(55, 12)], yel)
    p.path(sp, "none", line=outline(blk), width=2.2)


@bird("starling", "Common starling")
def starling(p):
    """upright and short-tailed, the flat crown and the long, sharp yellow bill: glossy black shot with green on the
    back and purple on the head and breast, spangled all over with pale buff speckles; the wings edged buff; pinkish
    red legs"""
    blk, green, purple, buff = "#1c1c24", "#1e5a3a", "#5a2a6a", "#e8d4a8"
    p.shadow(130, 120)
    F = BF(124, 152, 54, 34, 30)
    tail(p, F(-.88, -.05), 196, 44, 22, blk, "square", lines=1)
    legs(p, F(.15, .6), (130, 204), (138, 230), "#c88070", 5, toes="perch", toe=15, dx=10)
    b = body(p, F, (180, 102, 21, 18, -4), blk, nw=(46, 36))
    with b.clip():
        mark(p, [(40, 140), (110, 104), (150, 100), (130, 140), (80, 160)], green, opacity=.7)
        mark(p, [(150, 80), (206, 86), (200, 150), (160, 170), (146, 130)], purple, opacity=.6)
        spots(p, (50, 76, 206, 196), buff, r=1.8, gap=11, seed=4)
    w = wing(p, F(.6, -.5), F(-1.3, -.3), 42, "#24242c", prim="#1a1a20", edges=False)
    with w.clip(): scales(p, w.box, "#b89a6a", r=7, w=1.6)
    p.path(w.d, "none", line=outline(blk))
    eye(p, 186, 98, 3.2)
    beak(p, (198, 104), 8, 28, 9, "#f0c830", "dagger")


@bird("stork", "White stork")
def stork(p):
    """on the meadow: tall and white, the black flight feathers along the folded wing's rear half, the long straight
    red bill, the neck carried straight and a little forward, the long red legs"""
    white, blk, red = "#f6f6f2", "#1a1a1c", "#e04a3a"
    p.shadow(108, 120)
    F = BF(98, 112, 58, 30, 8)
    tail(p, F(-.92, -.1), 190, 28, 18, white, "square", lines=0)
    leg(p, F(-.05, .6), (92, 172), (86, 230), shade(red, -.2), 5, toes="wader", toe=20)
    leg(p, F(.1, .6), (110, 172), (118, 230), red, 5, toes="wader", toe=20)
    b = body(p, F, (174, 52, 14, 13), white, neck=[F(.78, -.3), (158, 84), (168, 62)], nw=(30, 20, 18))
    wing(p, F(.62, -.6), F(-1.25, -.3), 42, white, sec=blk, prim=blk, edges=False)
    eye(p, 178, 48, 2.6)
    beak(p, (186, 54), 16, 52, 12, red, "dagger")


@bird("swallow", "Barn swallow")
def swallow(p):
    """perched on a twig: slim, glossy blue-black above, the brick-red throat and forehead under the dark breast band,
    cream below; the long pointed wings crossing to the deep fork of the tail and its long outer streamers; the tiny
    bill, short dark legs"""
    blue, red, cream = "#1e2a5a", "#b83a2a", "#f2e4cc"
    branch(p, [(96, 171), (160, 168), (240, 164)], 8, col="#6a5040")
    F = BF(126, 134, 48, 24, 30)
    d, T = tail(p, F(-.86, 0), 160, 40, 26, blue, "deep", lines=0)
    line(p, [T(.9, -.35), (16, 186)], blue, 2.4)
    line(p, [T(.9, .35), (10, 172)], shade(blue, -.2), 2.4)
    legs(p, F(.1, .6), (132, 162), (136, 168), "#2a2a2a", 3.5, toes="perch", toe=9, by=168, dx=6)
    b = body(p, F, (168, 96, 18, 16), cream, nw=(34, 30))
    with b.clip():
        mark(p, [(60, 140), (120, 100), (150, 80), (186, 80), (180, 92), (160, 96), (140, 120), (100, 150)], blue)
        mark(p, [(166, 98), (190, 94), (190, 112), (170, 116)], red)
        mark(p, [(150, 116), (176, 114), (180, 124), (152, 126)], blue)
        mark(p, [(180, 84), (192, 86), (190, 92), (182, 92)], red)
    wing(p, F(.6, -.55), F(-1.35, -.2), 24, blue, shape="long", prim=shade(blue, -.2), edges=False)
    eye(p, 174, 92, 3)
    beak(p, (184, 98), 10, 9, 7, "#1a1a1a", "thin")


@bird("swan", "Mute swan", note="afloat")
def swan(p):
    """afloat: the long full boat of a body, the wings a little arched over the back, the neck in its S, the orange-red bill
    with the black knob at its root and the black skin to the eye; all white"""
    white, org, blk = "#f8f8f4", "#f08a2a", "#1a1a1a"
    F = BF(110, 172, 80, 34, 4)
    tail(p, F(-.92, -.3), 200, 24, 18, white, "point", lines=0)
    b = body(p, F, (192, 70, 15, 13, 20), white, neck=[F(.75, -.4), (178, 130), (166, 96), (176, 70), (188, 66)],
             nw=(40, 26, 22, 20, 20), profile="boat")
    wing(p, F(.5, -.7), F(-.95, -1.5), 62, shade(white, -.03), shape="round", prim=shade(white, -.08), edges=True, lines=3)
    eye(p, 194, 66, 2.6)
    T = beak(p, (200, 74), 30, 28, 11, org, "duck", nail=blk)
    oval(p, 200, 68, 5, 4, blk, line=False)
    mark(p, [(192, 70), (200, 66), (202, 76), (194, 76)], blk)
    pool(p, 190)


@bird("swift", "Common swift", note="in flight, seen from below: it hardly ever lands")
def swift(p):
    """in flight, seen from below: all dark sooty black-brown, the small pale whitish throat; the long narrow scythe
    wings swept back in a crescent, the short torpedo body, the short forked tail"""
    dark, pale = "#2e2a26", "#cfc8bc"
    tail(p, (94, 128), 180, 34, 26, dark, "fork", lines=0)
    up = [(150, 120), (158, 84), (154, 50), (136, 22), (108, 6, 0), (124, 34), (130, 62), (128, 92), (124, 120)]
    for pts in (up, [(x, 256 - y, *r) for x, y, *r in up]):
        shp(p, pts, dark, t=.8)
    F = BF(126, 128, 42, 15, 0)
    body(p, F, (168, 128, 15, 14), dark, profile="slim", neck=False)
    p.circle(178, 128, 7, pale, line=False)
    eye(p, 174, 121, 2.2); eye(p, 174, 135, 2.2)
    beak(p, (182, 128), 0, 8, 7, "#1a1a1a", "thin")


@bird("tawny-owl", "Tawny owl", note="facing us, as owls are known")
def tawny_owl(p):
    """on a branch, the face turned to us: plump, the big round head with NO ear tufts over the egg-shaped body; warm
    brown mottled darker, the row of pale spots along the shoulder; buff below with dark streaks and fine bars; the
    two-lobed facial disc rimmed dark, the big dark eyes under pale brows, the small yellowish hooked bill; feathered
    feet on the branch"""
    brown, buff, dark, disc = "#9a6638", "#d8b88a", "#4a2e18", "#c09a6a"
    branch(p, [(6, 214), (128, 210), (250, 206)], 16)
    for x in (110, 146):
        oval(p, x, 210, 9, 7, "#d8c4a0", width=2)
        for k in (-5, 0, 5): p.stroke("M%d,212 q1,5 3,6" % (x + k), "#2a2420", 2)
    for s in (-1, 1):
        leaf(p, (128 + s * 30, 190), (128 + s * 20, 236), 22, shade(brown, -.15), width=2.4)
    F = BF(128, 150, 62, 50, 90)
    b = body(p, F, (128, 80, 54, 48), brown, profile="round", neck=False)
    with b.clip():
        with patch(p, [(96, 120), (160, 120), (170, 200), (128, 214), (86, 200)], buff):
            dashes(p, (90, 120, 170, 210), dark, L=10, w=1.8, gap=10)
            bars(p, (80, 124, 176, 210), shade(buff, -.2), gap=6, w=1.2)
        dashes(p, (74, 34, 182, 70), dark, L=6, w=1.6, gap=10)
    for s in (-1, 1):
        w = shp(p, [(128 + s * 34, 112), (128 + s * 58, 130), (128 + s * 60, 170), (128 + s * 48, 206), (128 + s * 34, 190)], shade(brown, -.08))
        with p.clip(w):
            for k in range(3): p.circle(128 + s * 44, 128 + k * 10, 3, "#f0e4cc", line=False)
            bars(p, (60, 160, 200, 210), dark, gap=8, w=1.6)
        p.path(w, "none", line=outline(brown))
    for s in (-1, 1):
        d = shp(p, [(128, 92), (128 + s * 10, 60), (128 + s * 30, 52), (128 + s * 46, 70), (128 + s * 44, 98), (128 + s * 26, 112), (128 + s * 8, 108)], disc, 2.6)
    for s in (-1, 1): line(p, [(128 + s * 34, 66), (128 + s * 18, 62), (128 + s * 4, 70), (128 + s * 2, 86)], "#f0e4cc", 3)
    for s in (-1, 1):
        eye(p, 128 + s * 20, 80, 10, iris="#1a120c")
    beak(p, (128, 90), 90, 14, 10, "#e0c890", "hook")


@bird("tern", "Common tern")
def tern(p):
    """on a mooring post: slender and pale grey above, white below, the black cap from the bill to the nape; the long
    pointed wings reaching past the deeply forked tail and its streamers; the red bill tipped black, the short red
    legs"""
    grey, white, blk, red = "#c4ccd4", "#f8f8f6", "#18181a", "#e0302a"
    post(p, 100, 150, 176, "#7a6450")
    F = BF(124, 146, 56, 24, 14)
    tail(p, F(-.88, -.05), 192, 66, 22, white, "deep", lines=0)
    legs(p, F(.15, .6), (130, 168), (134, 176), red, 4, toes="web", toe=10, by=176, dx=8)
    b = body(p, F, (182, 118, 16, 14), white, nw=(32, 26))
    with b.clip():
        mark(p, [(40, 140), (100, 124), (170, 120), (180, 130), (120, 140), (60, 152)], grey)
        mark(p, [(164, 116), (174, 102), (196, 104), (200, 118), (186, 116), (172, 122)], blk)
    wing(p, F(.6, -.55), F(-2.0, -.2), 30, grey, shape="long", prim="#6a7480", edges=False)
    eye(p, 188, 114, 2.8)
    beak(p, (196, 120), 6, 32, 9, red, "dagger", tip=blk, tip_from=.78)


@bird("terror-bird", "Terror bird", note="Phorusrhacos, extinct: reconstruction", dx=2)
def terror_bird(p):
    """Phorusrhacos, an extinct flightless predator of South America: tall and powerful, the huge deep head with the
    great hooked bill, the long strong neck, the small wings; dull grey-brown, paler below, the long running legs with
    the clawed toes (a reconstruction)"""
    grey, pale, dark, horn = "#7a6e60", "#b8aa94", "#4a4038", "#d8c8a0"
    p.shadow(116, 160)
    F = BF(92, 118, 62, 42, 10)
    tail(p, F(-.9, -.2), 196, 30, 26, dark, "round", lines=0)
    leg(p, F(0, .6), (80, 182), (70, 230), shade("#8a7a62", -.2), 10, toes="talon", toe=24, thigh=shade(grey, -.15), thigh_w=26)
    leg(p, F(.15, .6), (108, 184), (122, 230), "#8a7a62", 10, toes="talon", toe=24, thigh=grey, thigh_w=26)
    b = body(p, F, (182, 50, 30, 24, -8), grey, neck=[F(.78, -.3), (150, 92), (162, 62), (176, 52)], nw=(46, 34, 32, 30),
             body_pts=shaggy_pts(F, n=16, depth=.18, seed=3))
    with b.clip():
        mark(p, [(80, 150), (140, 120), (160, 100), (170, 74), (184, 76), (176, 110), (150, 150), (100, 166)], pale)
        dashes(p, (40, 80, 140, 130), dark, L=9, w=1.6, gap=11)
    wing(p, F(.5, -.45), F(-.5, -.2), 30, shade(grey, -.08), shape="round", edges=False)
    eye(p, 188, 40, 4, iris="#d8a030", pupil="#151210")
    shp(p, [(176, 32), (190, 28), (200, 34)], dark, 2)
    beak(p, (200, 50), 4, 48, 36, horn, "hook", lo=shade(horn, -.1))


@bird("thrush", "Song thrush")
def thrush(p):
    """on the lawn, alert: plain warm brown above, the warm buff wash on the breast, white below, boldly spotted with
    black arrow-head spots in lines; the thin pale wing-bar tips, the dark bill, pinkish legs"""
    brown, buff, white, blk = "#8a6a46", "#f0d8a8", "#f8f4ec", "#2a2018"
    p.shadow(132, 128)
    F = BF(124, 156, 56, 34, 24)
    tail(p, F(-.88, -.05), 192, 54, 22, shade(brown, -.06), "square", lines=1)
    legs(p, F(.12, .6), (130, 204), (138, 230), "#d4a090", 4.5, toes="perch", toe=15, dx=10)
    b = body(p, F, (184, 106, 21, 19), white)
    with b.clip():
        mark(p, [(30, 150), (90, 118), (150, 100), (180, 86), (206, 96), (190, 104), (170, 112), (110, 150), (50, 170)], brown)
        mark(p, [(150, 120), (186, 116), (196, 140), (160, 160), (146, 140)], buff)
        p.stroke("".join("M%d,%d l-3,-5 l3,2 l3,-2z" % (140 + (k % 6) * 10 + (k // 6) * 4, 126 + (k // 6) * 13 + (k % 2) * 3)
                         for k in range(30)), blk, 2.6)
        line(p, [(176, 110), (186, 118)], "#5a4a34", 2)
    w = wing(p, F(.6, -.55), F(-1.2, -.3), 42, brown, prim=shade(brown, -.2), cov=shade(brown, .04), edges=True, lines=2)
    with w.clip(): spots(p, (w.box[0], w.box[1] + 10, w.box[2], w.box[1] + 16), "#e8d0a0", r=2, gap=9)
    eye(p, 190, 100, 3.6)
    beak(p, (202, 106), 8, 18, 8, "#3a3028", "thin", lo="#c8a070")


@bird("tit", "Great tit")
def tit(p):
    """on a twig: the glossy black head with the big white cheek patch, the yellow-green back, the yellow breast with
    the black stripe down its middle, the blue-grey wing with the white wing bar, the blue-grey tail edged white; the
    short black bill"""
    blk, white, yel, green, blue = "#18181c", "#f8f8f4", "#f0d040", "#9aac4a", "#7a8ca4"
    branch(p, [(6, 182), (130, 178), (250, 172)], 12, leaves=[((210, 176), (236, 154), 14), ((30, 182), (14, 160), 13)], leaf_col="#6a9a4a")
    F = BF(118, 128, 50, 34, 34)
    tail(p, F(-.86, 0), 150, 54, 20, blue, "square", lines=1, edge=white)
    legs(p, F(.1, .6), (124, 170), (130, 178), "#6a7a8a", 4, toes="perch", toe=11, by=178, dx=8)
    b = body(p, F, (166, 82, 25, 23), yel, nw=(54, 46), profile="plump")
    with b.clip():
        mark(p, [(40, 120), (100, 86), (140, 74), (150, 94), (110, 120), (70, 140)], green)
        mark(p, [(140, 54), (194, 58), (196, 96), (176, 104), (180, 120), (170, 160), (160, 170), (166, 122), (148, 100), (140, 80)], blk)
        mark(p, [(156, 82), (184, 80), (186, 98), (164, 100)], white)
        line(p, [(170, 106), (162, 126), (152, 146), (140, 164)], blk, 9)  # inside the breast edge (critic r2)
    wing(p, F(.55, -.55), F(-1.2, -.3), 38, blue, prim=shade(blue, -.2), bars=[(.04, .5, .25, .14, white)], edges=True, lines=2)
    eye(p, 174, 74, 3.2)
    beak(p, (190, 82), 8, 12, 9, blk, "cone")


@bird("toucan", "Keel-billed toucan")
def toucan(p):
    """on a jungle branch: black, the lemon-yellow face and bib rimmed red below, the red undertail; the enormous light
    bill, green with an orange flank, a red tip and blue along the lower half; the green skin round the eye, the blue
    legs"""
    blk, yel, red, green, org, blue = "#16161a", "#f4dc30", "#d82a2a", "#6ac04a", "#f08a2a", "#4a7ad8"
    branch(p, [(6, 190), (120, 186), (250, 180)], 15, leaves=[((32, 188), (10, 168), 16), ((190, 184), (214, 206), 16)], leaf_col="#3a8a3a")
    F = BF(98, 138, 54, 36, 46)
    tail(p, F(-.9, 0), 130, 56, 24, blk, "round", lines=0)
    legs(p, F(.1, .6), (104, 178), (108, 186), blue, 5, toes="zygo", toe=11, by=186, dx=8)
    b = body(p, F, (130, 82, 24, 22), blk, nw=(52, 44))
    with b.clip():
        mark(p, [(122, 90), (154, 82), (160, 120), (140, 132), (122, 120)], yel)
        line(p, [(126, 128), (142, 136), (158, 126)], red, 5)
        mark(p, [(40, 190), (80, 170), (100, 190), (60, 200)], red)
    wing(p, F(.55, -.55), F(-1.1, -.3), 40, shade(blk, .08), edges=False)
    mark(p, [(126, 70), (140, 68), (142, 82), (128, 84)], "#8ad85a")
    eye(p, 134, 76, 3.4)
    lo = shp(p, [(146, 88), (190, 92), (232, 96), (246, 104), (226, 108), (184, 108), (148, 104)], blue, 2.4)
    up = shp(p, [(144, 70), (160, 58), (204, 58), (234, 70), (248, 94, 0), (230, 92), (196, 94), (150, 96)], green, 2.4)
    with p.clip(up):
        mark(p, [(150, 76), (196, 64), (206, 96), (150, 100)], org)
        mark(p, [(228, 40), (260, 40), (260, 110), (226, 110)], red)
    p.path(up, "none", line=outline(green), width=2.4)


@bird("tropicbird", "Red-billed tropicbird", note="in flight, seen from below: they only come ashore to nest")
def tropicbird(p):
    """in flight from below: white and pigeon-sized, the two very long white central tail streamers trailing behind,
    the black outer primaries, the black stripe through the eye, the fine black barring on the back; the coral-red
    bill"""
    white, blk, red = "#f8f8f6", "#18181a", "#e0302a"
    for dy, k in ((-3, 0), (3, 1)):
        streamer(p, (98, 128 + dy), [(54, 128 + dy * 3 + k * 4), (10, 132 + dy * 5)], 5, white)
    tail(p, (100, 128), 180, 22, 22, white, "wedge", lines=0)
    up = [(148, 120), (154, 86), (148, 52), (134, 28), (112, 10, 0), (122, 36), (126, 66), (124, 96), (120, 120)]
    for pts in (up, [(x, 256 - y, *r) for x, y, *r in up]):
        d = shp(p, pts, white, t=.8)
        with p.clip(d):
            top = pts[4][1] < 128
            mark(p, [(80, 48 if top else 208), (200, 48 if top else 208), (200, 0 if top else 256), (80, 0 if top else 256)], blk)
            bars(p, (110, 96 if top else 136, 160, 120 if top else 160), "#3a3a3a", gap=6, w=1.4)
        p.path(d, "none", line=outline(white))
    F = BF(128, 128, 44, 16, 0)
    body(p, F, (172, 128, 14, 13), white, profile="slim", neck=False)
    for s in (-1, 1):
        line(p, [(164, 128 + s * 9), (176, 128 + s * 10), (184, 128 + s * 6)], blk, 2.6)
        eye(p, 176, 128 + s * 10, 2.2)
    beak(p, (184, 128), 0, 24, 9, red, "dagger")


@bird("turaco", "Green turaco")
def turaco(p):
    """on a forest branch: glossy green, the tall rounded crest tipped white, the white lines over and under the red
    eye ring, the short red-orange bill; the long dark blue-green tail; the flash of crimson in the folded wing"""
    green, dark, crim, white = "#2aa04a", "#1e3a5a", "#d0202a", "#f8f8f4"
    branch(p, [(6, 190), (130, 186), (250, 180)], 15, leaves=[((214, 184), (238, 162), 16), ((48, 189), (26, 210), 14)], leaf_col="#3a7a3a")
    F = BF(110, 134, 54, 32, 40)
    tail(p, F(-.88, 0), 128, 74, 24, dark, "round", lines=1)
    legs(p, F(.1, .6), (116, 176), (120, 186), "#3a3a40", 4.5, toes="perch", toe=11, by=186, dx=8)
    crest_d = rsmooth([(150, 76), (148, 40), (160, 22), (178, 24), (186, 44), (180, 66)])
    b = body(p, F, (166, 74, 21, 19), green, nw=(46, 38), extra=[crest_d])
    with b.clip():
        line(p, [(150, 42), (158, 26), (174, 22), (184, 32)], white, 4)
    w = wing(p, F(.6, -.55), F(-1.2, -.3), 38, "#2a5a6a", sec=crim, prim=crim, edges=False)
    with w.clip(): mark(p, [w.W(-1, -1), w.W(.4, -1), w.W(.4, .2), w.W(-1, .2)], "#2a5a6a")
    p.path(w.d, "none", line=outline("#2a5a6a"))
    line(p, [(160, 64), (176, 60), (186, 64)], white, 2.6)
    line(p, [(166, 82), (180, 80)], white, 2.6)
    eye(p, 176, 72, 3.2, ring="#e02a2a", ring_w=2)
    beak(p, (186, 78), 12, 14, 10, "#e8502a", "chicken")


@bird("turkey", "Wild turkey", note="the gobbler displaying, the tail fanned")
def turkey(p):
    """the gobbler strutting: the great fan of the tail raised behind him, bronze barred with a buff-tipped edge, the
    body puffed, dark bronze glinting copper, the wing tips dragged and barred white; the bare blue-and-red head, the
    red wattle, the snood hanging over the bill, the black beard from the breast; long pinkish legs"""
    bronze, tip, blue, red = "#5a4030", "#d8b890", "#8ab0d8", "#d8282a"
    p.shadow(124, 170)
    def fan(R, n=12):
        pts = [(100, 150, 0)]
        for k in range(n + 1):
            a = math.radians(150 + k * 240 / n * .5 * 1.0 + 0) if False else math.radians(160 + k * 150 / n)
            r = R if k % 2 == 0 else R - 8
            pts.append((100 + r * math.cos(a), 146 + r * .95 * math.sin(a)) + (() if k % 2 else (0,)))
        return pts
    shp(p, fan(88), tip, 2.4)
    d = shp(p, fan(78), "#5a3e2a", 2)
    with p.clip(d):
        p.stroke("".join("M100,146L%d,%d" % (100 + 80 * math.cos(math.radians(160 + k * 10)), 146 + 76 * math.sin(math.radians(160 + k * 10))) for k in range(16)), "#3a2818", 2)
        p.stroke(rsmooth([(100 + 64 * math.cos(math.radians(160 + k * 10)), 146 + 61 * math.sin(math.radians(160 + k * 10))) for k in range(16)], closed=False), "#1e1610", 6)
    F = BF(116, 150, 60, 46, 14)
    legs(p, F(.1, .6), (124, 204), (132, 230), "#d8a0a0", 6, toes="perch", toe=18, dx=14)
    b = body(p, F, (194, 86, 14, 13), bronze, neck=[F(.7, -.3), (178, 118), (186, 94)], nw=(46, 26, 22), profile="round")
    with b.clip():
        scales(p, (50, 104, 176, 196), "#8a6a3a", r=8, w=1.6)
        mark(p, [(176, 74), (212, 74), (206, 100), (190, 122), (176, 112)], blue)
        mark(p, [(178, 100), (200, 98), (190, 124), (172, 128)], red)
    w = wing(p, F(.5, -.4), F(-.7, .6), 38, "#4a3424", shape="round", edges=False)
    with w.clip(): bars(p, w.box, "#f0ece4", gap=8, w=2.4, slant=-6)
    p.path(w.d, "none", line=outline("#4a3424"))
    strand(p, [(178, 140), (184, 160), (182, 176)], (5, 4, 2), "#1a1410")
    wattle(p, (196, 100), 26, 12, red)
    eye(p, 196, 82, 2.8)
    beak(p, (204, 88), 12, 14, 9, "#c8b0a0", "chicken")
    strand(p, [(202, 80), (212, 86), (214, 104)], (4, 4, 3), red)


@bird("umbrellabird", "Amazonian umbrellabird")
def umbrellabird(p):
    """the cock on a branch: all glossy black, the great umbrella of a crest spread over the head and forward over the
    bill, the long feathered wattle hanging from the breast; the pale eye, black bill"""
    blk = "#141418"
    branch(p, [(6, 180), (130, 176), (250, 170)], 15, leaves=[((30, 179), (12, 200), 14), ((216, 172), (240, 150), 15)], leaf_col="#3a7a3a")
    F = BF(110, 124, 56, 36, 34)
    tail(p, F(-.86, 0), 148, 54, 24, blk, "round", lines=1)
    legs(p, F(.1, .6), (116, 166), (122, 176), "#2a2a2e", 5, toes="perch", toe=12, by=176, dx=8)
    strand(p, [(160, 108), (166, 150), (164, 190), (166, 214)], (12, 12, 11, 8), blk)
    b = body(p, F, (162, 80, 21, 19), blk, nw=(46, 38))
    with b.clip(): mark(p, [(40, 120), (110, 90), (150, 100), (90, 140)], "#2a2e44", opacity=.7)
    wing(p, F(.6, -.5), F(-1.2, -.3), 40, "#1e1e24", prim="#0c0c10", lines=2)
    eye(p, 172, 76, 3.2, iris="#e8e8e0", pupil="#151210")
    beak(p, (180, 82), 10, 22, 12, "#18181a", "heavy")
    fringe = [(232, 84, 0), (226, 78, 0), (224, 88, 0), (216, 78, 0), (212, 86, 0), (204, 74, 0), (198, 80, 0), (192, 70, 0),
              (186, 74, 0), (178, 64, 0), (172, 68, 0)]
    um = shp(p, [(152, 72), (150, 50), (166, 32), (194, 26), (220, 36), (234, 56), (236, 76, 0)] + fringe + [(160, 72)], blk, t=.8)
    with p.clip(um): p.stroke("".join("M%d,%d q%d,-26 %d,-30" % (160 + k * 10, 70 + k * 2, 6 + k * 2, 14 + k * 2) for k in range(7)), "#2e2e3a", 2)


@bird("vulture", "Griffon vulture")
def vulture(p):
    """hunched on a rock: huge and broad, sandy-buff, the dark brown flight feathers and short dark tail; the small
    head and long neck covered in short white down, sunk into the fluffy white ruff; the heavy hooked bill, pale
    horn with a dark base; grey feet"""
    buff, dark, white = "#c8a676", "#4a3424", "#f2eee6"
    rock(p, 30, 230, 200, "#8e8a84")
    F = BF(108, 132, 70, 46, 34)
    tail(p, F(-.88, 0), 130, 34, 30, dark, "square", lines=1)
    legs(p, F(.1, .6), (116, 190), (120, 200), "#8a8a8a", 7, toes="talon", toe=16, by=200, dx=14, thigh=buff, thigh_w=22)
    b = body(p, F, (200, 92, 15, 13), buff, neck=[(146, 92), (160, 74), (178, 68), (194, 82)], nw=(30, 15, 13, 13))
    with b.clip():
        mark(p, [(154, 50), (214, 60), (216, 110), (176, 100), (160, 84)], "#ece6da")
        dashes(p, (40, 90, 160, 180), shade(buff, -.15), L=10, w=1.8, gap=11)
    wing(p, F(.6, -.55), F(-1.2, -.25), 62, buff, sec=dark, prim=shade(dark, -.2), cov=shade(buff, .05), edges=False)
    ruff = []
    for k in range(16):
        a = math.radians(k * 22.5)
        r = 26 if k % 2 else 20
        x, y = r * math.cos(a), r * .6 * math.sin(a)
        c, s_ = math.cos(math.radians(-50)), math.sin(math.radians(-50))
        ruff.append((152 + x * c - y * s_, 86 + x * s_ + y * c))
    shp(p, ruff, white, 2.4)
    tube(p, [(158, 80), (166, 70)], 13, "#ece6da")
    eye(p, 202, 88, 2.8, iris="#8a5a2a", pupil="#151210")
    beak(p, (210, 94), 22, 30, 17, "#d8ccb0", "hook", cere="#4a4038", cere_to=.3)


@bird("vulturine-guineafowl", "Vulturine guineafowl", dx=4)
def vulturine_guineafowl(p):
    """the largest guineafowl, tall and long-necked: the small bare blue-grey head with its chestnut nape band, the
    red eye; the long lance-shaped hackles over the neck and breast striped black, white and cobalt-blue; the cobalt
    sides; the body black dotted all over with tiny white spots, the long drooping tail"""
    blk, cobalt, grey = "#1c1c22", "#2a5ac8", "#8a9aa8"
    p.shadow(122, 150)
    F = BF(110, 138, 66, 40, 8)
    tail(p, F(-.9, -.1), 156, 50, 26, blk, "point", lines=0)
    legs(p, F(.1, .6), (116, 194), (124, 230), "#3a3a40", 6, toes="perch", toe=18, dx=14)
    b = body(p, F, (194, 54, 11, 10), blk, neck=[F(.7, -.4), (168, 96), (180, 70), (190, 58)], nw=(40, 18, 14, 12))
    with b.clip():
        spots(p, (44, 96, 176, 186), "#e8ecf4", r=1.8, gap=9)
        mark(p, [(110, 160), (160, 140), (176, 170), (130, 184)], cobalt)
        mark(p, [(178, 46), (206, 48), (204, 64), (184, 72)], grey)
        mark(p, [(178, 52), (184, 48), (186, 66), (180, 68)], "#8a3a2a")
    for k in range(9):
        r0 = (172 + k * .6, 70 + k * 8)
        t = (148 - k * 2, 102 + k * 9)
        leaf(p, r0, t, 10, cobalt if k % 3 == 2 else "#1a1a1a", width=1.6)
        line(p, [lerp(r0, t, .2), lerp(r0, t, .85)], "#f4f4f0", 1.6)
    wing(p, F(.5, -.55), F(-1.0, -.3), 42, blk, shape="round", edges=False)
    eye(p, 198, 52, 2.6, iris="#d8282a", pupil="#151210")
    beak(p, (204, 58), 18, 12, 9, "#a8b0b8", "chicken")


@bird("wagtail", "White wagtail", dx=8)
def wagtail(p):
    """on the path, the long tail raised as it wags: slim, pale grey back, white face and belly, black crown and nape,
    the big black bib; the black wings edged white with two white bars; the long black tail with white sides; thin
    black bill and legs"""
    grey, white, blk = "#a8acb0", "#f8f8f4", "#18181a"
    p.shadow(130, 140)
    F = BF(128, 160, 52, 26, 16)
    tail(p, F(-.88, -.1), 196, 84, 16, blk, "square", lines=0, edge=white)
    legs(p, F(.1, .6), (134, 204), (142, 230), "#2a2a2a", 3.6, toes="perch", toe=14, dx=10)
    b = body(p, F, (186, 120, 17, 15), white, nw=(36, 30))
    with b.clip():
        mark(p, [(30, 156), (90, 136), (160, 130), (168, 140), (100, 160), (50, 176)], grey)
        mark(p, [(170, 104), (200, 104), (196, 112), (180, 116), (168, 132), (160, 124)], blk)
        mark(p, [(172, 128), (200, 128), (200, 152), (170, 160), (162, 146)], blk)
    wing(p, F(.6, -.55), F(-1.2, -.35), 30, blk, bars=[(.05, .5, .3, .14, white), (.1, .6, .62, .1, white)], edges=True, edge_col=white)
    eye(p, 192, 116, 2.8)
    beak(p, (202, 122), 8, 16, 6, blk, "thin")


@bird("wallcreeper", "Wallcreeper", note="on a cliff face, flicking open a wing")
def wallcreeper(p):
    """clinging to a cliff face, a wing flicked open: soft ash-grey, the black throat of summer; the broad rounded wings
    crimson at the base and black at the tips with round white spots; the long, fine, down-curved bill"""
    grey, blk, crim, rockc = "#9aa0a6", "#1c1c1e", "#d82a4a", "#8a8278"
    cliff = shp(p, [(176, -4), (260, -4), (260, 260), (190, 260), (196, 200), (184, 150), (194, 100), (182, 50)], rockc)
    with p.clip(cliff): p.stroke("M190,40 l40,12 M200,120 l50,-8 M196,180 l30,16", shade(rockc, -.2), 2.4)
    p.path(cliff, "none", line=outline(rockc))
    F = BF(150, 132, 40, 24, 80)
    tail(p, F(-.9, 0), 96, 28, 22, "#3a3a3e", "square", lines=0, tip="#f0f0ec", tip_w=.12)
    d, W = spread_wing(p, F(.4, -.4), (40, 60), 40, crim, side=-1, tip_col=blk, tip_from=.55, lead_bend=.04)
    with p.clip(d):
        for x, y in ((70, 64), (60, 82), (82, 80)): p.circle(x, y, 4.2, "#f8f8f4", line=False)
    p.path(d, "none", line=outline(blk))
    legs(p, F(-.3, .6), (168, 160), (180, 168), "#2a2a2a", 3.6, toes="perch", toe=10, by=168, dx=-10)
    b = body(p, F, (162, 82, 15, 13), grey, nw=(32, 26))
    with b.clip(): mark(p, [(164, 92), (184, 90), (186, 116), (170, 120)], blk)
    wing(p, F(.5, .3), F(-.9, .45), 18, crim, prim=blk, edges=False, shape="round")
    eye(p, 168, 78, 2.8)
    beak(p, (176, 82), 10, 40, 6, blk, "decurved", curve=.1)


@bird("woodcock", "Eurasian woodcock")
def woodcock(p):
    """on the leaf litter: plump, short-legged and dead-leaf coloured, rufous and buff marbled black; the black bars
    across the back of the crown, the big dark eye set far up and back; the very long straight bill"""
    rufous, buff, dark = "#a8784a", "#d8b888", "#2a2018"
    p.stroke("M20,232 l14,-4 l6,4 M200,231 l12,-5 l8,4 M60,233 l10,-3", "#a06a3a", 3)
    p.shadow(116, 140)
    F = BF(110, 168, 62, 40, 4)
    tail(p, F(-.88, -.2), 192, 26, 24, dark, "round", lines=0)
    legs(p, F(.12, .6), (118, 212), (124, 230), "#c8a090", 4.5, toes="perch", toe=14, dx=10)
    b = body(p, F, (172, 128, 22, 20), buff, nw=(50, 40), profile="plump")
    with b.clip():
        with patch(p, [(30, 170), (80, 136), (150, 120), (160, 108), (180, 106), (190, 116), (150, 140), (90, 170), (50, 190)], rufous):
            vermic(p, (30, 104, 190, 184), dark, gap=8, w=1.8)
        bars(p, (130, 170, 200, 216), shade(buff, -.3), gap=6, w=1.6)
        for k in range(3): line(p, [(156 + k * 8, 108), (158 + k * 8, 120)], dark, 4)
        line(p, [(180, 132), (194, 136)], dark, 2.4)
    w = wing(p, F(.6, -.55), F(-1.1, -.4), 40, rufous, prim=shade(rufous, -.2), edges=False)
    with w.clip(): vermic(p, w.box, dark, gap=8, w=1.8)
    p.path(w.d, "none", line=outline(rufous))
    eye(p, 174, 120, 4.2)
    beak(p, (190, 130), 10, 58, 8, "#9a7a5a", "thin", tip="#3a2a1a", tip_from=.7)


@bird("woodpecker", "Great spotted woodpecker", note="clinging to a tree trunk, propped on its tail")
def woodpecker(p):
    """the cock clinging to a trunk, propped on his stiff tail: black back, the big white oval shoulder patch, the
    black wings barred with rows of white spots; the white face and cheek, the black moustache to the nape, the
    black crown and the red nape patch; buff-white below, the bright red undertail; the strong chisel bill"""
    blk, white, red, buff = "#18181a", "#f8f8f4", "#e0202a", "#ece4d4"
    trunk(p, 176, 236, "#8a7458")
    F = BF(146, 132, 60, 28, 76)
    tail(p, F(-.92, 0), 100, 46, 20, blk, "point", lines=1)
    legs(p, F(.1, .55), (168, 154), (178, 150), "#5a5a60", 4, toes="zygo", toe=11, by=150, dx=-24)
    b = body(p, F, (162, 62, 19, 17), buff, nw=(40, 32))
    with b.clip():
        mark(p, [(100, 200), (140, 60), (150, 40), (180, 44), (160, 60), (150, 120), (130, 200)], blk)
        mark(p, [(150, 190), (180, 160), (190, 210), (150, 216)], red)
        mark(p, [(144, 38), (176, 40), (174, 50), (150, 52)], blk)
        mark(p, [(140, 52), (150, 46), (156, 58), (144, 62)], red)
        mark(p, [(150, 64), (176, 68), (178, 74), (154, 74), (148, 92), (140, 90)], blk)
    w = wing(p, F(.6, -.6), F(-1.0, -.6), 30, blk, edges=False)
    with w.clip():
        mark(p, [w.W(.3, -.9), w.W(.9, -.9), w.W(.9, .2), w.W(.3, .1)], white)
        spots(p, (w.box[0], w.box[1] + 40, w.box[2], w.box[3]), white, r=2, gap=7)
    p.path(w.d, "none", line=outline(blk))
    with b.clip(): mark(p, [(132, 178), (166, 166), (172, 200), (130, 206)], red)
    eye(p, 168, 58, 3)
    beak(p, (178, 62), 4, 20, 9, "#3a3a3e", "dagger")


@bird("wren", "Wren")
def wren(p):
    """on a mossy log: tiny, round and loud, the short tail cocked straight up; warm russet-brown finely barred darker,
    the long pale eyebrow, the thin slightly curved bill; buff below with barred flanks; pinkish legs"""
    brown, buff, dark = "#8a5a32", "#d8b48a", "#3a2416"
    post(p, 40, 220, 196, "#7a5a3a")
    p.stroke("M60,196 q20,-6 40,0 M150,196 q20,-6 40,0", "#5a8a3a", 5)
    F = BF(124, 150, 56, 40, 14)
    d, T = tail(p, F(-.86, -.3), 252, 52, 20, brown, "round", lines=0)
    with p.clip(d): bars(p, (60, 60, 140, 160), dark, gap=6, w=2)
    p.path(d, "none", line=outline(brown))
    legs(p, F(.1, .6), (132, 188), (138, 196), "#d0a088", 4.5, toes="perch", toe=12, by=196, dx=10)
    b = body(p, F, (174, 118, 22, 20), brown, profile="plump")
    with b.clip():
        mark(p, [(140, 140), (196, 130), (190, 180), (150, 196), (120, 190)], buff)
        bars(p, (60, 100, 200, 200), dark, gap=6, w=1.4)
        line(p, [(160, 106), (176, 104), (192, 108)], "#f2e2c4", 3)
    w = wing(p, F(.55, -.55), F(-1.0, -.4), 40, shade(brown, -.05), shape="round", edges=False)
    with w.clip(): bars(p, w.box, dark, gap=6, w=2, slant=-6)
    p.path(w.d, "none", line=outline(brown))
    eye(p, 184, 114, 3.4)
    beak(p, (196, 120), 10, 18, 7, "#4a3a2a", "decurved", curve=.04)


@bird("zebra-finch", "Zebra finch")
def zebra_finch(p):
    """the cock on a twig: tiny and grey, the coral-red bill, the black-and-white tear stripe below the eye, the orange
    cheek patch, the zebra-barred throat and the black breast bar, the chestnut flanks spotted white; the tail barred
    black and white; orange legs"""
    grey, red, org, chest, blk, white = "#a0a0a4", "#e8402a", "#f08a3a", "#b86a3a", "#18181a", "#f8f8f4"
    branch(p, [(6, 180), (130, 176), (250, 170)], 11, col="#9a8a6a")
    F = BF(120, 128, 50, 32, 26)
    d, T = tail(p, F(-.86, 0), 152, 46, 18, white, "point", lines=0)
    with p.clip(d): vbars(p, (20, 120, 110, 200), blk, gap=8, w=3.4, slant=-8)
    p.path(d, "none", line=outline(white))
    legs(p, F(.1, .6), (126, 168), (132, 176), "#f08a3a", 4, toes="perch", toe=11, by=176, dx=8)
    b = body(p, F, (168, 84, 24, 22), grey, nw=(52, 44), profile="plump")
    with b.clip():
        mark(p, [(110, 140), (180, 110), (190, 160), (120, 170)], "#f2ece0")
        with patch(p, [(100, 120), (140, 116), (160, 132), (130, 150), (96, 146)], chest):
            spots(p, (96, 116, 160, 150), white, r=2.2, gap=8)
        with patch(p, [(170, 94), (200, 96), (198, 112), (172, 112)], white):
            bars(p, (166, 94, 204, 114), blk, gap=4, w=1.6)
        mark(p, [(166, 112), (196, 112), (194, 120), (164, 122)], blk)
        oval(p, 182, 84, 9, 8, org, line=False)
        line(p, [(176, 82), (176, 96)], white, 2.4)
        line(p, [(174, 82), (174, 96)], blk, 2)
    wing(p, F(.55, -.55), F(-1.15, -.3), 36, shade(grey, -.15), prim=shade(grey, -.3), edges=False)
    eye(p, 176, 78, 3.2)
    beak(p, (190, 86), 12, 16, 14, red, "cone")
