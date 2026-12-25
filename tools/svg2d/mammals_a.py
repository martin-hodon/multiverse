"""mammals_a.py -- the 2D mammals, first batch (aardvark .. diprotodon), drawn on quadlib's anatomy. Side view facing
right, standing on GROUND, two or three tones, patterns clipped to the body (core.py THE LOOK; samples.red_fox the
reference). Legs are drawn before the body (the far pair in shade), the body over their tops, then the head."""
from core import GROUND, asset, shade, mix, outline
from quadlib import rsmooth as smooth
from quadlib import (belly as under, HEADS, spiral_horn, locks, ragged, brow, leg, legs4, foot, Frame, head, ear, round_ear, horn, antler, tail, strand, strand_d, spots, rosettes,
                     stripes, bands, blotches, clipped, restroke, contour, dot, oval, lerp, torso, neck_pts, primate_body, claw_col, HOOF, CLAW, NOSE)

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


def line(p, pts, col, w=2.2):
    p.stroke(smooth(pts, closed=False), col, w)


# ==== hoofed: cattle, antelopes, deer, camels, pigs ====================================================================
@mam("cow", "Cow")
def cow(p):
    """a Holstein: white with black patches, a black head with a white blaze, pink nose and udder, short horns"""
    white, black, pink = "#f6f3ec", "#2b2726", "#e8a8a0"
    p.shadow(124, 204)
    near = legs4(p, "hoof", (170, 150), (60, 148), 174, 74, white, far=shade(white, -.2), wf=32, wh=42, lowf=12, lowh=12)
    tail(p, [(28, 104), (22, 140), (22, 186)], 6, 4, white, tuft=black, tuft_len=18)
    body = smooth([(30, 102), (80, 94), (140, 98), (176, 88), (204, 94), (214, 126), (204, 150), (192, 170), (160, 178),
                   (110, 180), (86, 174), (62, 172), (32, 160), (22, 128)])
    with clipped(p, body, white):
        p.path(body, white, line=False)
        p.shape([(72, 88), (122, 90), (132, 128), (112, 150), (82, 142), (66, 116)], black, line=False)
        p.shape([(150, 86), (196, 82), (210, 120), (186, 140), (156, 124)], black, line=False)
        p.shape([(18, 110), (44, 96), (52, 128), (34, 150), (16, 146)], black, line=False)
    p.shape([(94, 172), (124, 174), (124, 194), (110, 199), (96, 192)], pink)
    for x in (101, 110, 119): p.limb((x, 194), (x, 204), 5, 4, pink, width=2)
    near()
    fr = Frame(200, 90, 64, 62)
    ear(p, fr(.16, -.02), (fr(.16, -.02)[0] - 10, fr(.16, -.02)[1] + 26), 15, black, inner=pink)
    h = head(p, fr, black, "bovid", nose=False, mouth=False)
    with clipped(p, h["d"], black):
        p.path(fr.d([(.06, -.08), (.5, -.12), (.85, -.08), (.85, .12), (.5, .08), (.2, .1)]), white, line=False)
        p.path(fr.d([(.8, -.5), (1.2, -.5), (1.2, .5), (.8, .5)]), pink, line=False)
    p.eye(*fr(.3, -.17), 3.6)
    oval(p, *fr(.95, -.12), 2.8, 2.1, "#8a5450", line=False)
    horn(p, [fr(.1, -.26), fr(.04, -.44), fr(.16, -.56)], 8, "#e6dcc4")


@mam("deer", "Red deer", dx=-14)
def deer(p):
    """a red deer stag: red-brown, the darker shaggy neck, the pale rump patch; the antlers' beams sweep back then up,
    curved tines forward and up, a crown of points at the top; the far antler behind"""
    fur, pale, ac = "#9c5f34", "#e9d6b4", "#c9b48a"
    p.shadow(122, 170)
    near = legs4(p, "hoof", (154, 150), (68, 142), 160, 80, fur, wf=24, wh=32, lowf=7, lowh=8, hock=.44, walk=4)
    tail(p, [(46, 124), (42, 136)], 8, 6, fur)
    fr = Frame(194, 90, 48, 40)
    nape, throat = neck_pts(fr, HEADS["cervid"])
    body = torso((48, 122), (150, 112), (188, 148), 160, nape=nape, throat=throat, back=[(100, 116)], tuck=4, crest=3)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        oval(p, 44, 132, 13, 18, pale, line=False)
        p.path(smooth([(162, 104), (180, 80), (222, 88), (206, 126), (190, 148), (172, 124)]), shade(fur, -.22), line=False)
    near()

    def rack(dx, dy, c):
        T = lambda pts: [(x + dx, y + dy) for x, y in pts]
        for t in ([(208, 80), (220, 76), (230, 66)], [(203, 73), (215, 67), (223, 57)], [(193, 58), (204, 52), (211, 42)],
                  [(187, 42), (196, 34), (201, 24)], [(186, 30), (193, 20), (199, 13)], [(185, 30), (182, 18), (184, 9)]):
            strand(p, T(t), (5, 2.5), c)
        strand(p, T([(211, 84), (198, 70), (188, 52), (184, 38), (186, 28)]), (9, 6), c)
    rack(-16, 4, shade(ac, -.32))
    ear(p, fr(.14, -.18), fr(-.26, -.5), 14, fur, inner=pale)
    head(p, fr, fur, "cervid")
    rack(0, 0, ac)


@mam("addax", "Addax")
def addax(p):
    """the Sahara's white antelope, heavy-bodied: near-white, the head and neck grey-brown, a dark brown forelock tuft
    between the horns, a white band across the face over a brown nose; long corkscrew horns of two open turns, ridged,
    rising up and back with a slight flare; broad hooves"""
    white, neck, dark = "#ece4d4", "#a89582", "#4a3424"
    p.shadow(124, 176)
    near = legs4(p, "hoof", (162, 152), (68, 146), 166, 80, white, far=shade(white, -.2), wf=24, wh=32, lowf=9, lowh=10, hock=.42)
    tail(p, [(42, 124), (36, 140), (36, 158)], 6, 4, white, tuft=dark, tuft_len=12)
    fr = Frame(188, 90, 46, 36)
    nape, throat = neck_pts(fr, HEADS["cervid"])
    body = torso((44, 122), (150, 112), (190, 150), 164, nape=nape, throat=throat, back=[(100, 116)], tuck=3, crest=2)
    with clipped(p, body, white):
        p.path(body, white, line=False)
        p.path(smooth([(160, 116), (174, 92), (214, 84), (204, 130), (192, 152), (170, 138)]), neck, line=False)
    near()
    spiral_horn(p, [(186, 76), (176, 52), (160, 32), (144, 22), (136, 24)], 8, "#d8ccb4", turns=2.2, amp=4.5, ring_col="#8a7e6a")
    ear(p, fr(.12, -.14), fr(-.24, -.3), 12, white, inner=neck)
    h = head(p, fr, neck, "cervid", nose=False, eye=False)
    with clipped(p, h["d"], neck):
        p.path(strand_d([fr(.36, -.4), fr(.44, -.02), fr(.56, .3)], (9, 9)), white, line=False)
        p.path(fr.d([(.6, -.5), (1.2, -.5), (1.2, .08), (.6, .08)]), shade(neck, -.2), line=False)
        p.path(fr.d([(.7, .06), (1.2, .02), (1.2, .5), (.7, .5)]), white, line=False)
    p.eye(*fr(.34, -.14), 3)
    for (a, b), (c, d_), w in (((.02, -.4), (.34, -.2), 10), ((.1, -.5), (.44, -.3), 12), ((.2, -.48), (.5, -.2), 9),
                               ((.06, -.32), (.3, -.08), 8)):
        p.leaf(fr(a, b), fr(c, d_), w, dark, round_=.3)     # the shaggy brown forelock between the horns


@mam("african-buffalo", "African buffalo")
def african_buffalo(p):
    """the Cape buffalo: black and massive, the heavy broad muzzle carried low; the horns fused over the crown into
    the boss -- a helmet as wide as the head -- then sweeping out and DOWN past the ears and up to hooked tips; the
    fringed ears drooping below them"""
    blk, hc = "#3a3533", "#77706a"
    p.shadow(124, 206)
    near = legs4(p, "hoof", (168, 152), (60, 148), 174, 70, blk, wf=36, wh=44, lowf=12, lowh=12)
    tail(p, [(28, 108), (22, 146), (24, 180)], 7, 5, blk, tuft=shade(blk, -.3), tuft_len=14)
    fr = Frame(184, 136, 60, 46)
    k = dict(hs=.32, hm=.3, md=.3, jd=.36, m=.44)
    nape, throat = neck_pts(fr, {**HEADS["bovid"], **k})
    body = torso((28, 106), (146, 90), (196, 170), 180, nape=nape, throat=throat, back=[(86, 98)], sag=5, hump=6)
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        p.path(smooth([(80, 100), (140, 86), (176, 100), (130, 108)]), shade(blk, .16), line=False)
    near()
    ear(p, fr(.14, .1), (152, 180), 22, blk, inner="#6a5e58")
    head(p, fr, blk, "bovid", eye=False, **k)
    p.eye(*fr(.34, -.12), 3, iris="#120e0c", glint="#cfc6bb")
    hp = [(204, 122), (190, 126), (178, 138), (174, 152), (166, 156), (158, 148), (156, 134), (161, 124)]
    horn(p, [(186 + (x - 186) * 1.2, 124 + (y - 124) * 1.2) for x, y in hp], 18, hc)
    p.path(fr.d([(-.1, -.28), (-.06, -.46), (.18, -.56), (.42, -.5), (.5, -.34), (.2, -.3)]), hc)
    line(p, [fr(.02, -.42), fr(.2, -.48), fr(.38, -.44)], outline(hc), 1.6)


@mam("aurochs", "Aurochs", note="extinct (1627): the wild ancestor of cattle; the black bull with its pale eel stripe")
def aurochs(p):
    """the bull: tall and athletic, a deep chest, a dewlap and a shoulder hump; black with a pale eel stripe down the
    back and a pale muzzle; a big head with long pale dark-tipped horns curving out, FORWARD and up (a forward lyre)"""
    blk, pale, hc = "#2f2826", "#c8b494", "#e6dcc2"
    p.shadow(124, 198)
    near = legs4(p, "hoof", (168, 146), (62, 140), 176, 72, blk, wf=32, wh=42, lowf=10, lowh=11, walk=4)
    tail(p, [(28, 102), (22, 140), (24, 178)], 6, 4, blk, tuft=shade(blk, -.3), tuft_len=14)
    fr = Frame(186, 106, 60, 42)
    k = dict(hs=.32, jd=.34)
    nape, throat = neck_pts(fr, {**HEADS["bovid"], **k})
    body = torso((28, 102), (142, 82), (198, 160), 170, nape=nape, throat=throat, back=[(84, 96)], sag=4, hump=10)
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        p.path(strand_d([(34, 106), (90, 99), (140, 80), (176, 86)], (5, 7)), pale, line=False)
    p.path(smooth([throat, (192, 150), (198, 170), (186, 166), (178, 146)]), blk)
    near()
    far = horn(p, [fr(.02, -.3), (184, 78), (194, 62), (210, 54), (222, 40)], 9, shade(hc, -.22))
    with p.clip(far): oval(p, 222, 40, 9, 9, "#2a2420", line=False)
    ear(p, fr(.14, .02), fr(-.28, .22), 14, blk, inner=shade(blk, .3))
    h = head(p, fr, blk, "bovid", eye=False, nose=False, **k)
    with clipped(p, h["d"], blk):
        p.path(fr.d([(.78, -.5), (1.2, -.5), (1.2, .5), (.74, .5)]), pale, line=False)
    p.eye(*fr(.32, -.14), 3.2, iris="#120e0c", glint="#cfc6bb")
    near_h = horn(p, [fr(.1, -.28), (192, 80), (204, 66), (220, 60), (234, 46)], 11, hc)
    with p.clip(near_h): oval(p, 234, 46, 10, 10, "#2a2420", line=False)


@mam("babirusa", "Babirusa")
def babirusa(p):
    """Sulawesi's deer-pig: near-hairless wrinkled grey skin, slim legs; the boar's thick ivory upper tusks grow UP
    THROUGH the top of the snout and curve back toward the eyes; a shorter pair from the corners of the mouth"""
    skin, tusk = "#8d8580", "#efe6cf"
    p.shadow(126, 168)
    near = legs4(p, "hoof", (166, 156), (72, 152), 170, 80, skin, wf=22, wh=28, lowf=8, lowh=8)
    tail(p, [(42, 124), (36, 140), (36, 156)], 4, 3, skin, tuft=shade(skin, -.3), tuft_len=8)
    fr = Frame(180, 122, 63, 18)
    nape, throat = neck_pts(fr, HEADS["pig"])
    body = torso((44, 120), (150, 108), (188, 160), 170, nape=nape, throat=throat, back=[(96, 108)], sag=3)
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        p.path(smooth([(90, 176), (150, 160), (200, 156), (200, 190), (90, 190)]), shade(skin, .16), line=False)
        for x in (164, 172, 180): line(p, [(x, 114), (x - 4, 132), (x, 150)], shade(skin, -.3), 1.8)
    near()
    ear(p, fr(.2, -.3), fr(.04, -.62), 12, skin, inner=shade(skin, -.25))
    head(p, fr, skin, "pig", nose=False)
    p.path(fr.d([(.94, -.2), (1.04, -.18), (1.04, .14), (.94, .14)]), "#b29a92")
    # the lower pair: from the corner of the mouth, curving up in front of the snout's side
    horn(p, [fr(.8, .16), fr(.92, .06), fr(.96, -.14), fr(.9, -.3)], 8, tusk)
    # the upper pair: out through the TOP of the snout midway between nose and eye, up and back toward the forehead
    horn(p, [fr(.74, -.02), fr(.8, -.42), fr(.72, -.72), fr(.56, -.78), fr(.48, -.54)], 11, tusk)
    oval(p, *fr(.74, -.1), 7, 3, skin, rot=18)


@mam("boar", "Wild boar")
def boar(p):
    """the wild boar: dark bristly grey-brown, deep in front and narrow behind, the ragged bristly crest along the
    back, the head carried low with a long snout ending in the disc, tusks curling up past the snout, upright ears"""
    fur = "#4f4339"
    import random
    rng = random.Random(5)
    p.shadow(126, 186)
    near = legs4(p, "hoof", (168, 162), (66, 160), 174, 74, fur, wf=24, wh=30, lowf=8, lowh=8, spread=8)
    tail(p, [(40, 124), (32, 140), (32, 158)], 4, 3, fur, tuft=shade(fur, -.3), tuft_len=10)
    fr = Frame(178, 126, 66, 26)
    nape, throat = neck_pts(fr, HEADS["pig"])
    crest = []
    for i in range(18):
        x = 176 - i * 6.5
        y = 92 + (176 - x) * .2 + (0 if x > 150 else (150 - x) * .05)
        crest.append((x + 2, y - rng.uniform(4, 10), 0) if i % 2 == 0 else (x, y + 1))
    body = smooth([(36, 150), (42, 122), (64, 114)] + crest[::-1] + [(180, 96), nape, throat, (196, 160), (176, 174),
                   (120, 178), (72, 172)], t=.7)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(70, 182), (130, 162), (200, 160), (200, 200), (70, 200)]), shade(fur, -.2), line=False)
        p.path(smooth([(80, 112), (130, 98), (178, 90), (130, 108)]), shade(fur, -.3), line=False)
    near()
    ear(p, fr(.18, -.3), fr(.06, -.7), 14, fur, inner=shade(fur, -.3))
    head(p, fr, fur, "pig", nose=False)
    p.path(fr.d([(.94, -.22), (1.06, -.2), (1.06, .14), (.94, .14)]), "#3a302a")
    horn(p, [fr(.74, .1), fr(.86, -.08), fr(.86, -.3), fr(.76, -.38)], 6, "#efe6d2")


@mam("bison", "American bison")
def bison(p):
    """the plains bison: the huge woolly hump and forequarters, the head carried low with a beard, short curved black
    horns, small lean hindquarters"""
    body_c, cape, dark = "#5c3e27", "#8a6238", "#3a2719"
    p.shadow(126, 196)
    near = legs4(p, "hoof", (162, 160), (70, 150), 166, 80, dark, wf=30, wh=32, lowf=11, lowh=11)
    tail(p, [(48, 120), (42, 138), (42, 156)], 5, 4, body_c, tuft=dark, tuft_len=12)
    body = smooth([(48, 118), (90, 110), (130, 82), (160, 64), (190, 80), (206, 118), (200, 156), (186, 182), (160, 186),
                   (120, 170), (80, 166), (44, 146)])
    with clipped(p, body, body_c):
        p.path(body, body_c, line=False)
        p.path(smooth([(116, 60), (170, 50), (214, 90), (210, 190), (150, 196), (126, 150), (118, 100)]), cape, line=False)
        p.path(smooth([(150, 150), (190, 150), (210, 196), (160, 200)]), dark, line=False)
    near()
    fr = Frame(184, 126, 56, 58)
    p.shape([(196, 152), (214, 156), (212, 180), (204, 194, 0), (194, 176)], dark)
    h = head(p, fr, dark, "bovid", eye=False, hs=.38, jd=.36)
    with clipped(p, h["d"], dark):
        p.path(fr.d([(-.3, -.7), (.56, -.7), (.5, -.2), (.3, .0), (-.3, .2)]), cape, line=False)
    p.eye(*fr(.42, -.1), 3, iris="#120e0c", glint="#cfc6bb")
    horn(p, [fr(.18, -.36), fr(.02, -.6), fr(.2, -.74)], 9, "#2a2420")


@mam("cervicapra", "Blackbuck", note="Antilope cervicapra, the male: black above, white below, corkscrew horns", dx=-8)
def cervicapra(p):
    """the blackbuck male: glossy black-brown back and sides, white belly, inner legs, eye ring and chin; long
    corkscrew horns rising in a V"""
    blk, white = "#2e2622", "#f4efe4"
    p.shadow(124, 166)
    near = legs4(p, "hoof", (162, 150), (72, 144), 166, 84, white, far=shade(white, -.2), wf=20, wh=28, lowf=7, lowh=8)
    tail(p, [(48, 124), (44, 138)], 7, 5, blk)
    body = smooth([(48, 122), (100, 118), (150, 118), (168, 104), (180, 84), (196, 80), (204, 96), (192, 124), (178, 150),
                   (148, 160), (106, 160), (68, 156), (44, 138)])
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        with under(p):
            p.path(smooth([(30, 200), (30, 150), (66, 144), (100, 146), (150, 144), (178, 140), (196, 124), (230, 130),
                           (230, 200)]), white, line=False)
    near()
    fr = Frame(188, 84, 42, 36)
    ear(p, fr(.14, -.16), fr(-.22, -.42), 11, blk, inner=white)
    h = head(p, fr, blk, "cervid", eye=False)
    with clipped(p, h["d"], blk):
        p.path(fr.d([(.6, .04), (1.2, .02), (1.2, .5), (.6, .5)]), white, line=False)
    p.eye(*fr(.36, -.13), 2.8, ring=white)
    hc = "#3a322c"
    horn(p, [fr(.22, -.3), fr(.06, -.9), fr(-.04, -1.5), fr(.04, -2.1)], 7, hc, rings=10, ring_col="#7a6e62")
    horn(p, [fr(.3, -.3), fr(.4, -.9), fr(.36, -1.5), fr(.5, -2.0)], 6, shade(hc, -.2), rings=9, ring_col="#6a5e52")


@mam("chamois", "Chamois")
def chamois(p):
    """the Alpine chamois in winter coat: dark brown, a white face with a black stripe from the eye to the muzzle, a
    pale throat, short upright horns hooked back at the tips"""
    fur, white = "#4b382a", "#eee6d6"
    p.shadow(124, 170)
    near = legs4(p, "hoof", (162, 152), (74, 146), 166, 84, fur, wf=24, wh=32, lowf=9, lowh=10)
    tail(p, [(46, 124), (42, 136)], 7, 5, fur)
    body = smooth([(48, 122), (100, 112), (150, 112), (170, 100), (182, 84), (200, 84), (200, 118), (184, 152),
                   (150, 164), (104, 164), (68, 160), (42, 140)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(186, 110), (206, 100), (206, 130), (190, 140)]), shade(fur, .4), line=False)
    near()
    fr = Frame(188, 88, 42, 34)
    ear(p, fr(.16, -.2), fr(-.04, -.6), 11, fur, inner=white)
    h = head(p, fr, white, "cervid", eye=False)
    with clipped(p, h["d"], white):
        p.path(strand_d([fr(.2, -.18), fr(.5, -.06), fr(.95, .08)], (8, 6)), "#2a201a", line=False)
    p.eye(*fr(.36, -.12), 2.8)
    hc = "#2a2420"
    horn(p, [fr(.26, -.3), fr(.28, -.8), fr(.12, -1.04), fr(-.02, -.92)], 6, hc)


@mam("camel", "Dromedary camel")
def camel(p):
    """the one-humped camel: sandy, long legs with broad pads, the single high hump, a long neck curving down and up,
    the overhanging lip"""
    fur = "#c9a46a"
    p.shadow(122, 160)
    near = legs4(p, "hoof", (152, 146), (70, 140), 158, 76, fur, wf=22, wh=30, lowf=8, lowh=9, foot_="pad", fcol=shade(fur, -.15))
    tail(p, [(46, 116), (40, 134), (40, 152)], 5, 3, fur, tuft=shade(fur, -.4), tuft_len=10)
    body = smooth([(48, 114), (76, 96), (100, 64), (124, 60), (148, 88), (168, 108), (186, 120), (200, 96), (204, 62),
                   (222, 56), (220, 76), (210, 122), (190, 146), (164, 152), (100, 152), (64, 148), (44, 132)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(60, 160), (120, 144), (180, 140), (200, 170), (60, 170)]), shade(fur, -.15), line=False)
    near()
    fr = Frame(206, 54, 36, 22)
    head(p, fr, fur, "camelid", mouth=False, nose=False)
    oval(p, *fr(.92, .12), 5, 4, fur)
    line(p, [fr(.9, -.12), fr(.96, -.06)], outline(fur), 2)
    round_ear(p, fr(.14, -.3), 4, fur)


@mam("bactrian", "Bactrian camel")
def bactrian(p):
    """the two-humped camel: brown, two humps with long dark hair on their tops, a shorter heavier neck with a shaggy
    throat beard, long hair on the upper forelegs; broad pads"""
    fur, shag = "#8d6740", "#5e4126"
    p.shadow(122, 168)
    near = legs4(p, "hoof", (156, 146), (66, 140), 162, 72, fur, wf=26, wh=32, lowf=9, lowh=10, foot_="pad", fcol=shade(fur, -.15))
    tail(p, [(42, 114), (36, 132), (36, 150)], 5, 3, fur, tuft=shag, tuft_len=10)
    fr = Frame(204, 70, 38, 22)
    body = smooth([(40, 132), (44, 112), (66, 92), (78, 66), (94, 62), (106, 90), (120, 92), (130, 68), (146, 62), (160, 90),
                    (176, 108), (190, 104), (198, 82), fr(.06, -.15), fr(.14, .24), (210, 118), (198, 148), (166, 156),
                    (100, 156), (60, 152)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
    near()
    for x0 in (70, 124):
        p.shape([(x0, 70), (x0 + 6, 58), (x0 + 20, 56), (x0 + 30, 64), (x0 + 30, 74, 0), (x0 + 26, 80), (x0 + 22, 72, 0),
                 (x0 + 16, 80), (x0 + 12, 72, 0), (x0 + 6, 80), (x0 + 3, 72, 0)], shag, t=.6)
    p.shape([(194, 96), (204, 98), (212, 116), (208, 140, 0), (202, 128), (198, 142, 0), (192, 124), (190, 108)], shag, t=.6)
    p.shape([(146, 146), (170, 146), (172, 168, 0), (166, 160), (160, 172, 0), (154, 160), (148, 170, 0)], shag, t=.6)
    head(p, fr, fur, "camelid", mouth=False, nose=False)
    oval(p, *fr(.92, .12), 5, 4, fur)
    round_ear(p, fr(.14, -.3), 4, fur)
    locks(p, [fr(.1, -.3), fr(.22, -.34)], 8, shag, w=7, seed=8)


# ==== the big extinct hoofed and their kin ============================================================================
@mam("arsinoitherium", "Arsinoitherium", note="extinct (Eocene-Oligocene Africa): an embrithopod, kin of elephants and hyraxes", dx=-18)
def arsinoitherium(p):
    """a rhino-sized beast: two HUGE conical bony horns side by side growing from the NOSE, pointing forward and up,
    nearly as long as the head; two small knobs behind them; a long head on a short thick neck; pillar legs"""
    skin = "#8a7a6a"
    hc = shade(skin, .15)
    p.shadow(122, 200)
    near = legs4(p, "pillar", (164, 152), (64, 150), 168, 68, skin, wf=32, wh=38)
    tail(p, [(30, 116), (24, 134), (26, 150)], 6, 3, skin)
    fr = Frame(170, 132, 66, 14)
    k = dict(m=.4, hs=.3, hm=.2, md=.16, jd=.34)
    nape, throat = neck_pts(fr, {**HEADS["bovid"], **k})
    body = torso((32, 114), (140, 100), (182, 168), 176, nape=nape, throat=throat, back=[(80, 102)], sag=3, crest=2)
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        p.path(smooth([(60, 186), (130, 168), (200, 162), (200, 200), (60, 200)]), shade(skin, -.15), line=False)
    near()
    horn(p, [fr(.64, -.16), fr(.9, -.48), fr(1.16, -.8)], 20, shade(hc, -.28))
    ear(p, fr(.1, -.26), fr(-.06, -.52), 10, skin, inner=shade(skin, -.25))
    head(p, fr, skin, "bovid", **k)
    horn(p, [fr(.3, -.26), fr(.34, -.46)], 10, hc)
    horn(p, [fr(.74, -.12), fr(1.0, -.42), fr(1.28, -.72)], 22, hc)


@mam("brontotherium", "Brontotherium", note="extinct (Eocene North America): a brontothere, a giant rhino-like odd-toed hoofed mammal")
def brontotherium(p):
    """the brontothere bull: a high hump over the shoulders, the back sloping down to the rump, pillar legs, a long head
    with the blunt forked Y-shaped bony horn on the nose"""
    skin = "#7c6c5e"
    p.shadow(122, 200)
    near = legs4(p, "pillar", (166, 146), (64, 150), 170, 68, skin, wf=34, wh=36)
    tail(p, [(30, 124), (24, 140), (26, 156)], 6, 3, skin)
    body = smooth([(32, 122), (70, 110), (110, 92), (150, 78), (180, 92), (198, 124), (194, 160), (172, 176), (120, 178),
                   (70, 176), (28, 152)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        p.path(smooth([(60, 186), (130, 166), (200, 160), (200, 200), (60, 200)]), shade(skin, -.15), line=False)
    near()
    fr = Frame(174, 132, 56, 18)
    hc = shade(skin, .15)
    strand(p, [fr(.7, -.5), fr(.62, -.74), fr(.6, -.96)], (14, 12), shade(hc, -.18))
    head(p, fr, skin, "bovid", m=.42, hs=.3, hm=.2, md=.16, jd=.34, eye=False)
    strand(p, [fr(.7, -.16), fr(.74, -.42), fr(.86, -.7), fr(.96, -.9)], (24, 14), hc)
    p.eye(*fr(.4, -.14), 3)
    ear(p, fr(.1, -.26), fr(-.06, -.52), 10, skin, inner=shade(skin, -.25))


@mam("chalicotherium", "Chalicotherium", note="extinct (Miocene Eurasia): a clawed odd-toed hoofed mammal, kin of horses and rhinos")
def chalicotherium(p):
    """a horse-like head on a long neck flowing from high withers, LONG forelegs and short hind legs (the back sloping
    down to the rump); the front feet walk on their knuckles with the big hooked claws curled in"""
    fur = "#7a5a3c"
    far = shade(fur, -.22)
    cc = claw_col("#d8ccb4")
    p.shadow(122, 184)

    def claws(x):
        for i in range(2):
            cx = x + 6 - i * 5
            p.shape([(cx, G - 14), (cx + 9, G - 16), (cx + 13, G - 8), (cx + 8, G - 2, 0), (cx + 7, G - 9)], cc, width=1.8)
    leg(p, "arm", (152, 128), 172, far, w=26, foot_="knuckle")
    claws(172)
    leg(p, "plant", (58, 162), 60, far, w=30, front=False)
    tail(p, [(38, 142), (32, 158), (32, 172)], 6, 3, fur)
    fr = Frame(190, 66, 56, 42)
    nape, throat = neck_pts(fr, HEADS["equid"])
    body = torso((40, 142), (150, 92), (178, 140), 168, nape=nape, throat=throat, back=[(96, 116)], tuck=6, crest=4,
                 buttock=(34, 160))
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(strand_d([(150, 94), (176, 74), (196, 60)], (8, 6)), shade(fur, -.3), line=False)
    leg(p, "arm", (144, 128), 158, fur, w=26, foot_="knuckle", muscle=24)
    claws(158)
    leg(p, "plant", (70, 160), 78, fur, w=30, front=False, muscle=26)
    ear(p, fr(.14, -.2), fr(-.08, -.6), 12, fur, inner=shade(fur, -.3))
    head(p, fr, fur, "equid")


@mam("deinotherium", "Deinotherium", note="extinct (Miocene-Pliocene): a giant proboscidean with down-curved lower tusks")
def deinotherium(p):
    """a tall elephant-kin on long slender pillar legs, a shorter trunk, smallish ears set low, and its mark -- thick
    tusks from the tip of the LOWER jaw hooking down and back"""
    skin = "#857766"
    p.shadow(120, 196)
    near = legs4(p, "pillar", (158, 130), (68, 128), 162, 70, skin, wf=30, wh=34)
    tail(p, [(34, 92), (28, 112), (30, 132)], 5, 3, skin, tuft=shade(skin, -.35), tuft_len=10)
    body = smooth([(36, 90), (80, 66), (130, 62), (170, 70), (190, 96), (188, 136), (164, 152), (110, 154), (66, 152), (30, 124)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        p.path(smooth([(60, 162), (130, 142), (200, 138), (200, 180), (60, 180)]), shade(skin, -.15), line=False)
    near()
    strand(p, [(208, 118), (216, 148), (212, 176), (222, 194)], (20, 10), skin)
    p.shape([(188, 118), (208, 122), (212, 134), (200, 138), (186, 132)], shade(skin, -.08))
    p.path(smooth([(170, 70), (200, 62), (222, 84), (220, 114), (206, 124), (186, 120), (172, 100)]), skin)
    horn(p, [(204, 134), (208, 152), (198, 168), (184, 170)], 9, "#eee4cc")
    p.path(smooth([(168, 90), (186, 88), (190, 110), (178, 124), (164, 112)]), shade(skin, -.12))
    p.eye(204, 92, 3)


@mam("diprotodon", "Diprotodon", note="extinct (Pleistocene Australia): the largest marsupial, a rhino-sized 'giant wombat'")
def diprotodon(p):
    """the giant wombat: a low bulky barrel on short pillar legs with in-turned clawed feet, a stub of a tail, a big
    deep wombat head -- a broad flat-ended snout with a wide bare nose, small eyes, small rounded ears set high"""
    fur, nose = "#8a6a4e", "#3a2c24"
    p.shadow(122, 206)
    near = legs4(p, "plant", (164, 160), (62, 160), 176, 70, shade(fur, -.1), wf=38, wh=42, claws=CLAW, spread=12, foot_="sole")
    body = smooth([(24, 150), (40, 114), (90, 96), (150, 96), (186, 110), (200, 140), (192, 174), (150, 186), (90, 188), (34, 180)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(60, 196), (130, 176), (200, 172), (200, 200), (60, 200)]), shade(fur, -.18), line=False)
        p.path(smooth([(70, 100), (130, 92), (180, 108), (130, 112)]), shade(fur, .15), line=False)
    near()
    fr = Frame(176, 132, 64, 18)
    round_ear(p, fr(.14, -.42), 8, fur, inner=shade(fur, -.3))
    head(p, fr, fur, "bovid", m=.5, hs=.38, stop=0, hm=.3, md=.26, jd=.4, eye=False, nose=False, mouth=False)
    p.path(fr.d([(.86, -.32), (1.0, -.3), (1.02, .0), (.9, -.02)]), nose)
    p.stroke(smooth([fr(.98, .14), fr(.8, .2)], closed=False), outline(fur), 2)
    p.eye(*fr(.4, -.16), 2.6)


@mam("andrewsarchus", "Andrewsarchus", note="extinct (Eocene Mongolia): known from a huge skull; reconstructed as a heavy-bodied hunter")
def andrewsarchus(p):
    """a MASSIVE long-jawed skull -- as deep as half the body -- on a heavy wolf/bear-like body, a few big conical teeth
    at the jaw's edge, blunt-toed feet, a long tail; dark grey-brown"""
    fur = "#5a4c40"
    p.shadow(122, 206)
    near = legs4(p, "paw", (148, 156), (56, 154), 156, 60, fur, wf=28, wh=34, lowf=14, lowh=14, claws=True)
    tail(p, [(34, 132), (20, 152), (14, 186)], 12, 5, fur)
    fr = Frame(150, 118, 98, 10)
    k = dict(m=.36, hs=.27, hm=.13, md=.16, jd=.3)
    nape, throat = neck_pts(fr, {**HEADS["canid"], **k})
    body = torso((34, 134), (130, 104), (172, 160), 172, nape=nape, throat=throat, back=[(80, 110)], crest=1)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(60, 182), (130, 164), (200, 160), (200, 200), (60, 200)]), shade(fur, .15), line=False)
    near()
    ear(p, fr(.1, -.2), fr(-.02, -.42), 13, fur, inner=shade(fur, -.3))
    h = head(p, fr, fur, "canid", mouth=False, eye=False, **k)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.3, .08), (1.1, .04), (1.1, .4), (.3, .4)]), shade(fur, .2), line=False)
    line(p, [fr(.98, .05), fr(.6, .07), fr(.32, .12)], outline(fur), 2.6)
    for u, s in ((.86, 1), (.74, 1.3), (.6, .9), (.48, .8)):
        p.shape([fr(u, .055), fr(u + .02, .055 + .07 * s), fr(u + .045, .055)], "#efe6d2", width=1.5)
        p.shape([fr(u - .05, .07), fr(u - .03, .07 - .06 * s), fr(u - .01, .065)], "#efe6d2", width=1.5)
    p.eye(*fr(.3, -.12), 3.4)


@mam("ambulocetus", "Ambulocetus", note="extinct (Eocene Pakistan): the 'walking whale', an amphibious ambush hunter")
def ambulocetus(p):
    """an early whale on four short legs: a long low crocodile-like body, a long-jawed crocodile head a third of the
    body's length, big webbed hind feet (paddles), a thick tapering tail; dark brown with a pale jaw"""
    skin, pale = "#5a4a3a", "#c8b49a"
    far = shade(skin, -.2)
    p.shadow(126, 226)

    def paddle(x, c):
        p.shape([(x - 8, G - 8), (x + 4, G - 10), (x + 30, G - 8), (x + 34, G, 0), (x - 8, G, 0)], c, t=.6)
        for i in range(3): line(p, [(x + 6 + i * 7, G - 7), (x + 14 + i * 7, G - 1)], outline(c), 1.5)
    leg(p, "short", (132, 186), 146, far, w=15, foot_="paw")
    leg(p, "short", (62, 184), 52, far, w=22, front=False, foot_="none")
    paddle(48, far)
    tail(p, [(44, 178), (22, 196), (6, 220)], 24, 6, skin, tip=True)
    body = smooth([(34, 184), (60, 164), (110, 158), (150, 162), (176, 172), (176, 196), (140, 206), (90, 210), (50, 204)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        with under(p): p.path(smooth([(90, 214), (130, 202), (190, 192), (190, 220), (90, 220)]), pale, line=False)
    leg(p, "short", (140, 192), 150, skin, w=15, foot_="paw", muscle=12)
    leg(p, "short", (72, 190), 76, skin, w=22, front=False, foot_="none", muscle=16)
    paddle(72, skin)
    fr = Frame(166, 176, 82, 4)
    h = head(p, fr, skin, "canid", m=.3, hs=.2, stop=.02, hm=.07, md=.07, jd=.18, mouth=False, eye=False, nose=False)
    with clipped(p, h["d"], skin):
        p.path(fr.d([(.14, .03), (1.1, .01), (1.1, .4), (.14, .4)]), pale, line=False)
    line(p, [fr(.99, .01), fr(.6, .03), fr(.24, .07)], outline(skin), 2.2)
    for u in (.4, .5, .6, .7, .8, .9):
        p.shape([fr(u, .02), fr(u + .015, .08), fr(u + .03, .02)], "#f2ead8", width=1.2)
    oval(p, *fr(.24, -.14), 5, 4, skin)
    p.eye(*fr(.24, -.13), 2.6)


# ==== carnivores: dogs, cats, bears, small hunters ====================================================================
@mam("coyote", "Coyote")
def coyote(p):
    """grizzled grey-buff with a tawny face, ears and legs, a pale throat and belly, a narrow muzzle, big upright ears,
    the bushy black-tipped tail carried low"""
    fur, pale, tawny = "#a8916f", "#efe5d2", "#c69a62"
    p.shadow(130, 184)
    near = legs4(p, "paw", (180, 148), (80, 148), 190, 84, tawny, wf=18, wh=26, spread=12)
    tail(p, [(58, 134), (42, 158), (36, 192), (42, 206)], 18, 12, fur)
    p.leaf((44, 196), (44, 214), 14, "#3a3028")
    body = smooth([(58, 136), (90, 120), (140, 118), (180, 116), (204, 132), (196, 160), (150, 168), (100, 164), (66, 156)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(110, 176), (150, 160), (190, 150), (214, 140), (214, 190), (110, 190)]), pale, line=False)
        p.path(smooth([(70, 122), (150, 110), (190, 116), (150, 128), (80, 132)]), shade(fur, -.25), line=False)
    near()
    fr = Frame(184, 108, 60, 8)
    h = head(p, fr, tawny, "canid", eye=False)
    with clipped(p, h["d"], tawny):
        p.path(fr.d([(.3, .1), (.7, .06), (1.1, .06), (1.1, .5), (.3, .5)]), pale, line=False)
        p.path(fr.d([(-.1, -.5), (.4, -.5), (.42, -.18), (-.1, .0)]), fur, line=False)
    p.eye(*fr(.44, -.11), 3, iris="#4a3420")
    ear(p, fr(.18, -.24), fr(.1, -.82), 20, tawny, inner="#4a3a2c")


@mam("african-wild-dog", "African wild dog")
def african_wild_dog(p):
    """the painted dog: lanky with a tucked belly, a ragged patchwork of black, tan and white, huge round dark ears,
    a broad short black muzzle with a black line up the forehead; the bushy tail tan at the base, black in the middle,
    white at the tip"""
    tan, blk, white = "#b88a4a", "#2c2622", "#ece4d2"
    p.shadow(130, 182)
    near = legs4(p, "paw", (176, 140), (82, 138), 186, 82, tan, far=shade(tan, -.3), wf=17, wh=23, spread=12, lowf=8, lowh=8, hock=.38)
    td = tail(p, [(58, 128), (46, 150), (42, 184), (44, 204)], 12, 11, tan)
    with clipped(p, td, tan):
        p.path(smooth([(20, 146), (70, 146), (70, 188), (20, 188)]), blk, line=False)
        p.path(smooth([(20, 186), (70, 186), (70, 230), (20, 230)]), white, line=False)
    fr = Frame(180, 104, 52, 12)
    nape, throat = neck_pts(fr, {**HEADS["canid"], "m": .56})
    body = torso((58, 128), (164, 112), (198, 146), 156, nape=nape, throat=throat, back=[(110, 118)], tuck=10)
    with clipped(p, body, tan):
        p.path(body, tan, line=False)
        blotches(p, body, (56, 108, 210, 160), blk, None, r=9, gap=26, seed=5)
        blotches(p, body, (68, 114, 204, 160), white, None, r=5, gap=24, seed=9)
    a, b = near()
    for d, box in ((a, (160, 150, 200, 232)), (b, (60, 120, 110, 232))):
        blotches(p, d, box, blk, None, r=7, gap=30, seed=3)
        restroke(p, d, tan)
    round_ear(p, fr(.08, -.5), 12, shade(blk, .1), ry=16)
    round_ear(p, fr(.26, -.56), 13, blk, inner="#5a4a3c", ry=17)
    h = head(p, fr, tan, "canid", m=.56, hm=.14, md=.14, eye=False)
    with clipped(p, h["d"], tan):
        p.path(fr.d([(.52, -.5), (1.2, -.5), (1.2, .5), (.52, .5)]), blk, line=False)
        p.path(strand_d([fr(.14, -.34), fr(.6, -.18)], (5, 4)), blk, line=False)
    p.eye(*fr(.44, -.12), 3.2, iris="#3a2414", ring="#3a2a1e")


@mam("bat-eared-fox", "Bat-eared fox")
def bat_eared_fox(p):
    """a small grey fox with ENORMOUS broad ears, a black mask and muzzle, black legs, a bushy black-topped tail"""
    fur, blk, pale = "#a59a8a", "#2c2826", "#ebe3d4"
    p.shadow(130, 170)
    near = legs4(p, "paw", (172, 160), (86, 158), 180, 86, blk, wf=16, wh=22, spread=12)
    tail(p, [(64, 144), (46, 162), (38, 196)], 18, 14, fur)
    p.path(strand_d([(60, 142), (44, 162), (38, 200)], (8, 10)), blk, line=False)
    body = smooth([(64, 146), (100, 134), (150, 132), (180, 134), (196, 150), (186, 172), (140, 176), (96, 172), (70, 164)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(110, 184), (150, 170), (200, 160), (200, 196), (110, 196)]), pale, line=False)
    near()
    fr = Frame(180, 128, 46, 6)
    ear(p, fr(.12, -.3), fr(-.36, -1.48), 36, fur, inner=shade(fur, .5), round_=.42)
    ear(p, fr(.26, -.3), fr(.18, -1.5), 38, fur, inner=shade(fur, .5), round_=.42)
    h = head(p, fr, fur, "canid", m=.56, eye=False)
    with clipped(p, h["d"], fur):
        p.path(strand_d([fr(.3, -.1), fr(.7, 0), fr(1.1, 0)], (14, 16)), blk, line=False)
        p.path(fr.d([(.2, .1), (.6, .1), (.6, .5), (.2, .5)]), pale, line=False)
    p.eye(*fr(.44, -.1), 3, iris="#120e0c", glint="#d8d0c4")


@mam("bear", "Brown bear")
def bear(p):
    """a brown bear: a barrel on four pillars, the shoulder hump higher than the rump, a broad head with a dished face
    and tan muzzle, small round ears, long pale front claws"""
    fur = "#7a4f2e"
    p.shadow(124, 210)
    near = legs4(p, "plant", (168, 150), (60, 152), 180, 70, fur, wf=38, wh=44, claws=CLAW, spread=12)
    body = smooth([(26, 140), (44, 104), (100, 92), (146, 76), (176, 86), (200, 118), (198, 160), (160, 176), (100, 178), (40, 172)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(100, 92), (146, 70), (180, 86), (160, 100), (120, 102)]), shade(fur, .18), line=False)
    near()
    fr = Frame(176, 116, 64, 16)
    round_ear(p, fr(.2, -.44), 10, fur, inner=shade(fur, -.3))
    h = head(p, fr, fur, "ursid", nose=False, eye=False)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.62, -.4), (1.2, -.4), (1.2, .5), (.62, .5)]), shade(fur, .3), line=False)
    oval(p, *fr(.97, -.1), 4.6, 3.8, NOSE, line=False)
    p.eye(*fr(.46, -.16), 3)


@mam("cave-bear", "Cave bear", note="extinct (Pleistocene Europe): a big bear with a domed skull and steep forehead")
def cave_bear(p):
    """bigger and heavier in front than the brown bear, the back sloping down from the high shoulders to the rump, dark
    brown; the skull DOMED with a steep forehead and a sharp stop down to a shorter snout"""
    fur = "#5a3c26"
    p.shadow(124, 214)
    near = legs4(p, "plant", (166, 146), (62, 152), 178, 70, fur, wf=42, wh=42, claws=True, spread=12)
    body = smooth([(24, 150), (34, 118), (90, 104), (146, 72), (180, 82), (204, 116), (200, 160), (160, 178), (100, 182), (36, 176)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(96, 100), (146, 66), (184, 82), (160, 98), (120, 106)]), shade(fur, .16), line=False)
    near()
    fr = Frame(178, 114, 62, 16)
    round_ear(p, fr(.18, -.5), 9, fur, inner=shade(fur, -.3))
    h = head(p, fr, fur, "ursid", m=.56, hs=.58, stop=.24, hm=.16, nose=False, eye=False)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.66, -.4), (1.2, -.4), (1.2, .5), (.66, .5)]), shade(fur, .2), line=False)
    oval(p, *fr(.97, -.1), 4.4, 3.6, NOSE, line=False)
    p.eye(*fr(.5, -.18), 3)


@mam("arctodus", "Short-faced bear", note="extinct (Pleistocene North America): Arctodus simus, the giant short-faced bear")
def arctodus(p):
    """long-legged and short-bodied for a bear, a slim waist, a SHORT broad face with a deep muzzle; brown"""
    fur = "#7a5634"
    p.shadow(124, 196)
    near = legs4(p, "plant", (164, 132), (70, 134), 178, 76, fur, wf=34, wh=38, claws=CLAW, spread=12)
    body = smooth([(36, 130), (58, 98), (110, 90), (148, 74), (182, 86), (200, 116), (194, 150), (150, 162), (110, 158), (54, 158)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(110, 90), (150, 68), (186, 84), (160, 98), (120, 100)]), shade(fur, .2), line=False)
    near()
    fr = Frame(182, 106, 50, 12)
    round_ear(p, fr(.2, -.5), 9, fur, inner=shade(fur, -.3))
    h = head(p, fr, fur, "ursid", m=.62, hs=.5, stop=.04, hm=.26, md=.22, jd=.46, nose=False, eye=False)
    with clipped(p, h["d"], fur):
        p.path(fr.d([(.7, -.5), (1.2, -.5), (1.2, .5), (.7, .5)]), shade(fur, .28), line=False)
    oval(p, *fr(.97, -.18), 4.6, 3.8, NOSE, line=False)
    p.eye(*fr(.52, -.2), 3)


@mam("badger", "European badger")
def badger(p):
    """low and wedge-shaped, broadest at the hips, grizzled grey on short black legs; the white head with two black
    stripes from the nose over the eyes and ears"""
    grey, blk, white = "#a19c96", "#2a2624", "#f2efe8"
    p.shadow(128, 196)
    near = legs4(p, "plant", (166, 178), (70, 172), 176, 76, blk, wf=24, wh=28, claws=CLAW, spread=10)
    tail(p, [(36, 150), (24, 160)], 12, 8, grey)
    body = smooth([(36, 160), (50, 136), (90, 126), (140, 130), (180, 142), (196, 166), (180, 192), (120, 196), (60, 194), (34, 182)])
    with clipped(p, body, grey):
        p.path(body, grey, line=False)
        p.path(smooth([(60, 204), (120, 184), (200, 178), (200, 210), (60, 210)]), blk, line=False)
    near()
    fr = Frame(176, 152, 56, 10)
    h = head(p, fr, white, "mustelid", m=.56, hs=.34, hm=.12, md=.12, jd=.32, eye=False, nose=False, mouth=False)
    with clipped(p, h["d"], white):
        p.path(strand_d([fr(-.1, -.2), fr(.45, -.16), fr(.96, -.04)], (18, 8)), blk, line=False)
        p.path(fr.d([(-.2, .2), (.5, .18), (.7, .5), (-.2, .6)]), blk, line=False)
    oval(p, *fr(.98, -.04), 3.6, 3, NOSE, line=False)
    p.eye(*fr(.5, -.12), 2.2, iris="#0c0a09", glint="#666")
    round_ear(p, fr(.1, -.3), 5, white)


@mam("banded-mongoose", "Banded mongoose")
def banded_mongoose(p):
    """a small low grizzled grey-brown mongoose, dark bands across the back from shoulders to rump, a short pointed
    face, small round ears, dark legs and a long tapering tail"""
    fur, band, leg_c = "#8e7e68", "#4a3e30", "#4a3e30"
    p.shadow(128, 190)
    near = legs4(p, "short", (168, 196), (76, 194), 178, 80, leg_c, wf=16, wh=20, spread=10)
    tail(p, [(52, 176), (34, 196), (18, 220)], 16, 5, fur, tip=True)
    body = smooth([(50, 180), (70, 160), (120, 154), (170, 158), (196, 172), (186, 196), (130, 204), (80, 202), (52, 194)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        bands(p, body, range(64, 172, 11), 150, 192, band, w=5, slant=-4)
    near()
    fr = Frame(182, 162, 44, 14)
    h = head(p, fr, fur, "mustelid", m=.56)
    round_ear(p, fr(.16, -.34), 5, fur, inner=band)


@mam("binturong", "Binturong")
def binturong(p):
    """the bearcat: shaggy black, long and low, a long thick prehensile tail curled at the tip, tufted ears with white
    rims, long white whiskers, a frosted grey face"""
    blk, grey = "#2a2624", "#77706a"
    p.shadow(132, 204)
    near = legs4(p, "plant", (170, 172), (76, 168), 180, 80, blk, wf=24, wh=28, spread=10)
    tail(p, [(44, 150), (24, 170), (20, 200), (34, 214), (44, 204)], 26, 12, blk)
    body = smooth([(44, 156), (66, 132), (120, 126), (170, 130), (196, 148), (190, 178), (140, 188), (84, 186), (46, 176)])
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        for x in range(60, 190, 12):
            line(p, [(x, 128), (x - 4, 140)], "#4a4440", 2)
    near()
    fr = Frame(184, 140, 46, 12)
    ear(p, fr(.18, -.3), fr(.1, -.72), 14, blk)
    oval(p, *fr(.16, -.34), 6, 7, "#ddd6cc")
    p.leaf(fr(.12, -.6), fr(.06, -.95), 6, blk)
    h = head(p, fr, grey, "canid", m=.56, hs=.4, eye=False)
    for dy in (-2, 2, 6):
        n = fr(.86, .02)
        line(p, [n, (n[0] + 22, n[1] + dy * 2)], "#f4f0ea", 1.3)
    p.eye(*fr(.46, -.12), 3, iris="#5a3a14")


@mam("coati", "Coati")
def coati(p):
    """the white-nosed coati: brown, a long upturned mobile snout, pale marks round the eyes and a pale band on the
    muzzle, small round ears, the long ringed tail held straight up"""
    fur, pale, dark = "#8a5e3a", "#e2d2b8", "#4a3020"
    p.shadow(128, 184)
    near = legs4(p, "plant", (164, 178), (72, 174), 174, 76, dark, wf=20, wh=24, claws=CLAW, spread=10)
    tl = [(58, 158), (42, 128), (36, 84), (44, 40)]
    td = tail(p, tl, 16, 8, fur)
    with clipped(p, td, fur):
        bands(p, td, [], 0, 0, dark)
        for y in range(52, 160, 14):
            p.path(strand_d([(10, y), (80, y + 6)], (6, 6)), dark, line=False)
    body = smooth([(56, 166), (74, 146), (120, 140), (166, 144), (190, 160), (182, 186), (130, 192), (80, 190), (56, 180)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
    near()
    fr = Frame(178, 150, 62, 12)
    h = head(p, fr, fur, "canid", m=.38, hs=.3, hm=.08, md=.06, jd=.26, eye=False, nose=False)
    with clipped(p, h["d"], fur):
        p.path(strand_d([fr(.4, -.02), fr(.5, .14)], (8, 6)), pale, line=False)
        p.path(strand_d([fr(.22, -.22), fr(.44, -.22)], (5, 4)), pale, line=False)
    p.path(fr.d([(.92, -.12), (1.06, -.2), (1.08, -.06), (.94, .02)]), NOSE)
    p.eye(*fr(.34, -.1), 2.8)
    round_ear(p, fr(.14, -.3), 6, fur, inner=pale)


def _felid(p, fur, *, ear_c=None, tail_pts=None, tail_w=(10, 8), legs=(180, 152, 80, 146, 192, 82), body_pts=None,
           fr=(186, 104, 44, 6), belly=None, wf=18, wh=24, low=None, spread=12, pattern=None, hk=None, ears=None, leg_pat=None):
    """a cat: the legs, the tail, the body (pattern(body d) drawn in it), ears(F) (drawn before the head so their bases
    hide behind it), the felid head; returns the head's points"""
    belly = belly or shade(fur, .55)
    fx, fy, hx, hy, ffx, hfx = legs
    near = legs4(p, "paw", (fx, fy), (hx, hy), ffx, hfx, fur, wf=wf, wh=wh, spread=spread, lowf=low, lowh=low)
    if tail_pts: tail(p, tail_pts, *tail_w, fur)
    body = smooth(body_pts)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        y = max(q[1] for q in body_pts)
        with under(p): p.path(smooth([(100, y + 10), (150, y - 10), (220, y - 16), (220, y + 20), (100, y + 20)]), belly, line=False)
        if pattern: pattern(body)
    ld = near()
    if leg_pat: leg_pat(ld)
    F = Frame(*fr)
    if ears: ears(F)
    h = head(p, F, fur, "felid", eye=False, nose=False, mouth=False, **(hk or {}))
    with clipped(p, h["d"], fur):
        p.path(F.d([(.62, .02), (.9, -.04), (1.2, .1), (1.2, .5), (.62, .5)]), belly, line=False)
    n = F(.97, -.12)
    p.shape([(n[0] - 4, n[1] - 2), (n[0] + 2, n[1] - 3), (n[0] + 1, n[1] + 2, 0)], "#c27a6e", width=1.5)
    p.stroke(smooth([F(.95, .04), F(.86, .1), F(.78, .08)], closed=False), outline(fur), 1.8)
    h["F"] = F
    return h


@mam("cheetah", "Cheetah")
def cheetah(p):
    """long thin legs and a deep chest over a tucked waist, a small round head, small low ears, solid black spots on
    tawny, the black tear lines from the eyes to the mouth, the tail ringed black at its end"""
    fur, spot = "#d9b061", "#2a2018"
    p.shadow(130, 180)

    def pat(b): spots(p, b, (46, 100, 210, 164), spot, r=3, gap=11, seed=3, squash=1)
    tl = [(54, 120), (38, 146), (32, 184), (44, 210)]
    h = _felid(p, fur, tail_pts=tl, tail_w=(9, 7), legs=(184, 134, 82, 130, 196, 80),
               body_pts=[(54, 122), (90, 112), (140, 118), (180, 108), (204, 118), (206, 148), (182, 162), (140, 150), (100, 142), (62, 140)],
               fr=(194, 110, 40, 4), wf=16, wh=22, low=8, pattern=pat,
               ears=lambda F: round_ear(p, F(.26, -.46), 6, fur, inner=spot))
    td = strand_d(tl, (9, 7))
    with clipped(p, td, fur):
        for y in (176, 188, 200): p.path(strand_d([(20, y), (60, y + 4)], (5, 5)), spot, line=False)
    F = h["F"]
    p.eye(*F(.6, -.14), 2.8, iris="#6a4a12")
    p.stroke(smooth([F(.64, -.06), F(.68, .08), F(.8, .2)], closed=False), spot, 2.8)


@mam("cat", "Cat", note="a ginger tabby, the coat the 3-D model's first")
def cat(p):
    """a house cat: slim, a round head with big ears and big eyes, the tail carried up and curved at the tip; ginger
    with darker tabby stripes"""
    fur, stripe = "#e08a3c", "#a8541e"
    p.shadow(130, 170)

    def pat(b): stripes(p, b, range(72, 180, 14), 120, 160, stripe, w=7, slant=-6)
    tl = [(60, 142), (40, 120), (34, 84), (46, 64)]
    h = _felid(p, fur, tail_pts=tl, tail_w=(10, 9), legs=(176, 160, 86, 156, 186, 86),
               body_pts=[(58, 146), (90, 130), (140, 132), (176, 126), (196, 140), (190, 166), (150, 172), (100, 170), (66, 164)],
               fr=(180, 118, 48, 4), wf=18, wh=24, low=9, pattern=pat,
               ears=lambda F: (ear(p, F(.06, -.3), F(.02, -.92), 18, shade(fur, -.2)), ear(p, F(.24, -.36), F(.3, -.94), 22, fur, inner="#f0b8a0")))
    td = strand_d(tl, (10, 9))
    with clipped(p, td, fur):
        for y in (76, 92, 108): p.path(strand_d([(20, y), (70, y + 4)], (5, 5)), stripe, line=False)
    F = h["F"]
    with clipped(p, h["d"], fur):
        for u in (.3, .42): p.path(strand_d([F(u, -.5), F(u + .04, -.3)], (4, 2)), stripe, line=False)
    p.eye(*F(.6, -.14), 4.4, iris="#2a2a14", ring="#b8c040")


def _tufted(p, F, blk):
    """the caracal's tall pointed black-backed ears, each with its long black tuft (the far one in shade)"""
    for (a, b, t), c in (((F(-.04, -.2), F(.3, -.3), F(.04, -1.04)), shade(blk, .15)), ((F(.18, -.3), F(.56, -.34), F(.3, -1.08)), blk)):
        p.stroke(smooth([t, (t[0] - 3, t[1] - 15)], closed=False), c, 2.6)
        p.shape([a, (*t, 0), b], c, t=.5)
        p.shape([lerp(a, b, .3), (*lerp(lerp(a, b, .5), t, .72), 0), lerp(a, b, .72)], "#e8dccb", line=False, t=.5)


@mam("caracal", "Caracal")
def caracal(p):
    """the desert lynx: slender and long-legged, plain tawny sandy-red with a pale belly, tall narrow black-backed ears
    ending in long black tufts, black and white marks on the face, a short tail"""
    fur, blk = "#c78a52", "#2a221c"
    p.shadow(130, 172)
    tl = [(56, 132), (44, 146), (40, 164)]
    h = _felid(p, fur, tail_pts=tl, tail_w=(10, 8), legs=(180, 144, 82, 140, 190, 84),
               body_pts=[(56, 134), (90, 120), (140, 122), (178, 116), (198, 130), (194, 156), (150, 162), (100, 160), (64, 152)],
               fr=(184, 110, 44, 4), wf=18, wh=24, low=9, ears=lambda F: _tufted(p, F, blk))
    F = h["F"]
    p.eye(*F(.6, -.14), 3.4, iris="#7a5a1a", ring="#f0e6d4")
    p.stroke(smooth([F(.58, -.28), F(.5, -.42)], closed=False), blk, 2.6)


@mam("cave-lion", "Cave lion", note="extinct (Pleistocene Eurasia): maneless, as the cave paintings draw it")
def cave_lion(p):
    """a big maneless lion, pale grey-buff with faint darker bars on the flanks, the tail ending in a dark tuft"""
    fur, bar = "#c4ad88", "#ab9370"
    p.shadow(126, 206)

    def pat(b): stripes(p, b, range(70, 160, 16), 112, 150, bar, w=7, slant=-5, taper=.2)
    tl = [(40, 120), (24, 150), (22, 186), (30, 204)]
    h = _felid(p, fur, tail_pts=tl, tail_w=(10, 7), legs=(174, 140, 70, 136, 186, 72),
               body_pts=[(38, 122), (80, 106), (130, 108), (172, 100), (200, 116), (198, 150), (160, 162), (110, 160), (60, 156), (34, 140)],
               fr=(182, 100, 52, 8), wf=26, wh=32, low=12, pattern=pat, hk=dict(m=.66, hs=.42, hm=.2, md=.18),
               ears=lambda F: round_ear(p, F(.26, -.42), 7, fur, inner="#5a4a38"))
    p.leaf((30, 198), (34, 220), 12, "#3a2e24")
    F = h["F"]
    p.eye(*F(.58, -.14), 3.2, iris="#7a5a1a")


@mam("clouded-leopard", "Clouded leopard")
def clouded_leopard(p):
    """short stout legs on broad paws, a long low head, a VERY long thick tail ringed black; a pale grey-tawny ground
    with a few LARGE irregular cloud blotches, darker inside, thick black rims; two black bars down the nape, solid
    black spots on the legs and head"""
    fur, cloud, rim = "#c8b48e", "#9c8662", "#2a2420"

    def pat(b):
        blotches(p, b, (62, 130, 196, 176), cloud, rim, r=12, gap=38, seed=4, stretch=1.7, width=3.6)
        for y in (138, 148): p.path(strand_d([(150, y), (178, y - 6), (196, y - 4)], (4, 3)), rim, line=False)

    def legpat(ds):
        for d, box in zip(ds, ((150, 170, 200, 232), (56, 150, 110, 232))):
            spots(p, d, box, rim, r=2.4, gap=13, seed=7, squash=1)
            restroke(p, d, fur)
    tl = [(52, 150), (30, 168), (18, 196), (24, 222)]
    p.shadow(130, 210)
    h = _felid(p, fur, tail_pts=tl, tail_w=(16, 13), legs=(176, 166, 80, 162, 186, 80),
               body_pts=[(50, 152), (86, 136), (140, 136), (176, 132), (198, 148), (194, 170), (150, 182), (100, 180), (58, 172)],
               fr=(180, 128, 50, 8), wf=22, wh=28, low=12, pattern=pat, hk=dict(m=.62, hs=.38, hm=.16, md=.16),
               ears=lambda F: round_ear(p, F(.22, -.4), 6, fur, inner=rim), leg_pat=legpat)
    td = strand_d(tl, (16, 13))
    with clipped(p, td, fur):
        for y in (164, 178, 192, 206, 220): p.path(strand_d([(0, y), (60, y - 8)], (6, 6)), rim, line=False)
    F = h["F"]
    spots(p, h["d"], (180, 104, 214, 132), rim, r=1.8, gap=9, seed=3, squash=1)
    with clipped(p, h["d"], fur):
        p.path(strand_d([F(.36, .0), F(.6, .1)], (3, 3)), rim, line=False)
    p.eye(*F(.58, -.12), 3, iris="#6a5a1a")


# ==== primates ==========================================================================================================
@mam("chimpanzee", "Chimpanzee")
def chimpanzee(p):
    """black, knuckle-walking: long straight arms on the knuckles, short bent legs on grasping feet, the back sloping
    down from high shoulders, no tail; the head low and forward -- a heavy brow, a protruding muzzle, a pale pinkish-grey
    face, big ears; hair hanging at the elbows"""
    fur, face = "#2a2522", "#c4aa9c"
    p.shadow(126, 196)
    body, near = primate_body(p, fur, shoulder=(158, 134), hip=(80, 160), aw=26, lw=28, hand="knuckle", plan="ape",
                              hcol="#4a4240")
    near()
    locks(p, [(150, 178), (156, 180)], 14, fur, w=7, lean=-5, seed=3)
    F = Frame(168, 118, 54, 20)
    round_ear(p, F(.28, -.1), 8, face, inner=shade(face, -.2))
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.5)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.48, -.46), (.8, -.46), (1.1, -.3), (1.1, .6), (.5, .6), (.4, .1)]), face, line=False)
    brow(p, F, face)
    p.eye(*F(.62, -.2), 2.8, iris="#3a2010")
    line(p, [F(.98, .1), F(.84, .16)], outline(face), 2)
    oval(p, *F(.95, -.06), 1.8, 1.4, "#5a4a44", line=False)


@mam("baboon", "Olive baboon")
def baboon(p):
    """a male olive baboon on all fours, the rump as high as the shoulders: grizzled khaki olive-brown fur flecked
    lighter, a heavy mane over the shoulders overhanging the upper arms, the long dog-like dark muzzle with the nose at
    its tip under a heavy brow, fingered hands; the tail arched up from the rump then hanging, the pink callus"""
    fur, face, mane = "#8a7f5c", "#3e3a34", "#7a7052"
    p.shadow(128, 190)
    tail(p, [(56, 134), (50, 112), (38, 108), (28, 124), (26, 150)], 10, 7, fur)
    body, near = primate_body(p, fur, shoulder=(160, 150), hip=(80, 144), aw=20, lw=26, hand="hand", plan="monkey",
                              hcol="#4a4436")
    spots(p, body, (50, 110, 190, 170), shade(fur, .16), r=1.3, gap=14, seed=4, squash=1)
    restroke(p, body, fur)
    oval(p, 62, 146, 8, 7, "#c98a80")
    near()
    sheet = ragged([(190, 130), (176, 112), (150, 112), (124, 122)], 158, 122, 190, 6, seed=2, depth=9)
    sd = p.shape(sheet, mane, t=.7)
    with p.clip(sd):
        spots(p, sd, (110, 100, 200, 180), shade(mane, .16), r=1.3, gap=14, seed=6, squash=1)
    F = Frame(174, 120, 62, 16)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=1.0)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.34, -.3), (.6, -.36), (1.1, -.3), (1.1, .5), (.6, .5), (.34, .1)]), face, line=False)
    brow(p, F, face, u=(.32, .5), v=-.28)
    p.eye(*F(.42, -.2), 2.8, iris="#5a3a10", ring="#d8c8b4")
    oval(p, *F(.98, -.08), 2.8, 2.4, "#1a1614", line=False)
    line(p, [F(.98, .08), F(.7, .12)], "#1a1614", 1.8)


@mam("capuchin", "White-faced capuchin")
def capuchin(p):
    """black, compact, rump high and back curved; a big rounded head with a short muzzle, the black cap with its
    widow's peak over a cream face, cream throat, shoulders and upper arms; fingered hands and feet; the prehensile
    tail curled up at its tip"""
    blk, cream, face = "#2a2420", "#eee0c4", "#e2b8a0"
    p.shadow(128, 172)
    tail(p, [(64, 136), (46, 150), (38, 178), (46, 198), (60, 196), (62, 182)], 10, 7, blk)
    body, near = primate_body(p, blk, shoulder=(156, 164), hip=(86, 156), aw=18, lw=24, hand="hand", plan="monkey",
                              arch=10, hcol="#3a322e")
    with clipped(p, body, blk):
        p.path(smooth([(140, 132), (190, 120), (200, 170), (156, 172)]), cream, line=False)
    leg_d, arm_d = near()
    with clipped(p, arm_d, blk):
        p.path(smooth([(130, 120), (190, 120), (190, 178), (130, 178)]), cream, line=False)
    F = Frame(166, 136, 50, 4)
    h = head(p, F, cream, "primate", eye=False, nose=False, mouth=False, snout=.2, hs=.56)
    with clipped(p, h["d"], cream):
        p.path(F.d([(-.2, -.8), (.7, -.8), (.64, -.44), (.56, -.38), (.46, -.5), (.2, -.36), (-.2, -.1)]), blk, line=False)
        p.path(F.d([(.56, -.32), (.8, -.3), (1.1, -.1), (1.1, .5), (.62, .5)]), face, line=False)
    p.eye(*F(.66, -.16), 3, iris="#3a2010")
    oval(p, *F(.95, -.02), 2, 1.6, "#6a4a40", line=False)


@mam("colobus", "Black-and-white colobus", dx=12)
def colobus(p):
    """the guereza: glossy black; a black face framed in white -- a white brow band, white cheeks and beard; the long
    pure-white mantle flowing from the shoulders along the sides in a U, its ragged pointed hem below the belly; the
    long tail ending in a big full white brush"""
    blk, white = "#211d1b", "#f4f1ea"
    p.shadow(128, 180)
    # the tail, longer than the body: a thin black first third, then a long white plume widening to a tassel
    strand(p, [(62, 142), (44, 140), (30, 146)], (6, 5), blk)
    strand(p, [(32, 145), (20, 154), (12, 170), (8, 192), (10, 212), (16, 226)], (5, 7, 9, 11, 14, 0), white)
    body, near = primate_body(p, blk, shoulder=(158, 158), hip=(82, 152), aw=18, lw=24, hand="hand", plan="monkey",
                              hcol="#3a3430")
    near()
    # the mantle: overlapping pointed white locks hanging from a U along the side, BELOW the black back, past the belly
    for i, (x, y) in enumerate([(84, 142), (97, 146), (111, 148), (125, 149), (139, 148), (153, 146), (166, 142),
                                (178, 136)]):
        L = 58 - i * 3.2 + (4, -5, 3, -4, 5, -3, 2, 0)[i]          # longest toward the rear: the U
        p.leaf((x, y), (x - 7 - (i % 3) * 2, y + L), 20 + (i % 2) * 4, white, round_=.35)
    F = Frame(168, 128, 46, 6)
    p.shape([F(.5, .3), F(.9, .32), F(.86, .72), (*F(.7, .96), 0), F(.52, .7)], white)
    h = head(p, F, blk, "primate", eye=False, nose=False, mouth=False, snout=.3)
    with clipped(p, h["d"], blk):
        p.path(F.d([(.36, .0), (.6, .1), (.9, .28), (1.0, .7), (.3, .8)]), white, line=False)
        p.path(strand_d([F(.46, -.4), F(.66, -.38), F(.8, -.3)], (6, 5)), white, line=False)
    p.eye(*F(.66, -.2), 2.6, iris="#3a2010")


@mam("bald-uakari", "Bald uakari")
def bald_uakari(p):
    """the bald uakari: a small bald SCARLET face and crown, a darker red nose and mouth, the eyes under the brow, a
    tiny ear; the red stops at the neck in a fringe of coat; the long shaggy reddish-chestnut coat hanging in locks off
    the flanks and arms; a stubby tail"""
    fur, red = "#a95c34", "#d8392e"
    dk = shade(fur, -.15)
    p.shadow(128, 176)
    tail(p, [(60, 142), (50, 158), (48, 170)], 14, 10, fur)
    locks(p, [(x, 158) for x in range(68, 180, 12)], 30, dk, w=14, lean=-4, seed=2)
    body, near = primate_body(p, fur, shoulder=(156, 160), hip=(84, 152), aw=20, lw=26, hand="hand", plan="monkey",
                              hcol="#5a2a1e")
    leg_d, arm_d = near()
    locks(p, [(148, 176), (156, 178)], 18, dk, w=10, lean=-5, seed=5)
    F = Frame(158, 138, 46, 10)      # low on the shoulders: no neck shows
    h = head(p, F, red, "primate", eye=False, nose=False, mouth=False, snout=.22)
    dr = "#a3221b"
    with clipped(p, h["d"], red):
        p.path(F.d([(.1, -.9), (.6, -.9), (.62, -.5), (.3, -.48)]), shade(red, .12), line=False)   # the bulging crown
    p.path(strand_d([F(.46, -.34), F(.66, -.32), F(.84, -.2)], (7, 5)), dr, line=outline(dr), width=1.6)  # brow shelf
    p.eye(*F(.66, -.14), 2.3, iris="#8a4a12")
    dot(p, *F(.92, .02), 1.3, 1.3, "#6a120e")
    dot(p, *F(.97, .0), 1.3, 1.3, "#6a120e")
    line(p, [F(.82, .22), F(.9, .24), F(.96, .2)], "#6a120e", 1.6)
    oval(p, *F(.24, .02), 3, 4, dr, width=1.6)                                                # a small ear
    # the coat's ruff: pointed locks over the back of the red head
    for (a, b), (c, d_), w in (((.16, -.46), (-.42, -.7), 13), ((.14, -.1), (-.56, -.18), 15), ((.16, .26), (-.44, .44), 13)):
        p.leaf(F(a, b), F(c, d_), w, fur, round_=.3)      # the ruff: locks fanning BACK from behind the head


@mam("aye-aye", "Aye-aye", note="shown crouching on a branch")
def aye_aye(p):
    """a lemur crouched on a branch: a shaggy grizzled dark-brown coat with pale guard hairs, a huge bushy tail as
    long as the body and as thick as the head, huge naked black leathery ears, big amber eyes in a pale short face, a
    pink nose; the long skeletal middle finger"""
    fur, guard, face, ear_c = "#3a3028", "#a89a88", "#bfb3a2", "#1f1b1a"
    by = lambda x: 196 - x * .03
    strand(p, [(0, 204), (130, 198), (256, 194)], (14, 12), "#6a4a2e")
    strand(p, [(196, 196), (222, 214), (240, 220)], (7, 4), "#6a4a2e")
    td = tail(p, [(76, 150), (46, 152), (26, 176), (26, 208), (40, 230)], 34, 28, fur)
    with clipped(p, td, fur):
        for i in range(10): line(p, [(26 + i * 5, 160 + i * 9), (40 + i * 5, 168 + i * 9)], guard, 1.5)
    far = shade(fur, -.25)
    leg(p, "arm", (152, 162), 178, far, w=13, gy=by(178), foot_="hand", fcol="#2a2624")
    leg(p, "bent", (88, 166), 108, far, w=24, gy=by(108), foot_="grasp", fcol="#2a2624")
    body = smooth([(66, 168), (74, 136), (108, 122), (148, 128), (172, 146), (170, 172), (136, 184), (94, 186)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        for x in range(74, 176, 8): line(p, [(x, 126), (x - 4, 142)], guard, 1.5)
    leg(p, "bent", (96, 170), 120, fur, w=26, gy=by(120), foot_="grasp", fcol="#2a2624", muscle=18)
    leg(p, "arm", (158, 164), 190, fur, w=14, gy=by(190), foot_="hand", fcol="#2a2624", muscle=12)
    strand(p, [(196, by(196) - 4), (210, by(210) - 10), (222, by(222) - 8)], (2.6, 2), "#2a2624")
    F = Frame(156, 128, 46, 8)
    e = F(.04, -.84)
    oval(p, e[0], e[1], 16, 24, ear_c, rot=-28)
    oval(p, e[0] + 2, e[1] + 2, 9, 15, "#4a3e3a", rot=-28, line=False)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.36)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.4, -.5), (.8, -.5), (1.1, -.2), (1.1, .5), (.4, .5)]), face, line=False)
    p.eye(*F(.62, -.18), 5, iris="#c08020", ring="#2a2420")
    oval(p, *F(.96, -.06), 3, 2.4, "#d89a96", line=False)


# ==== odd ones: anteaters, aardvark, armadillo, bat, rodents, marsupials ==============================================
@mam("aardvark", "Aardvark")
def aardvark(p):
    """a heavy arched back highest over the loins, a long tube-like pig snout ending in a flat disc, long upright
    rabbit-like ears, a thick tail tapering to a point; sparse yellowish pink-grey skin, darker legs"""
    skin, legc = "#c2a490", "#7a5a46"
    p.shadow(128, 204)
    near = legs4(p, "plant", (166, 168), (70, 162), 176, 74, legc, wf=22, wh=30, claws=CLAW, spread=10)
    tail(p, [(46, 140), (28, 168), (14, 206)], 30, 2, skin, tip=True)
    body = smooth([(44, 146), (64, 110), (110, 96), (150, 108), (178, 128), (190, 156), (170, 184), (120, 188), (70, 184), (44, 168)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        p.path(smooth([(60, 196), (120, 180), (200, 172), (200, 200), (60, 200)]), shade(skin, -.15), line=False)
    near()
    fr = Frame(172, 134, 76, 22)
    ear(p, fr(.16, -.2), fr(-.06, -.96), 18, skin, inner="#d89a8c")
    ear(p, fr(.22, -.2), fr(.1, -.96), 18, skin, inner="#d89a8c")
    h = head(p, fr, skin, "canid", m=.3, hs=.26, stop=0, hm=.07, md=.07, jd=.26, eye=False, nose=False, mouth=False)
    p.path(fr.d([(.95, -.1), (1.03, -.1), (1.03, .08), (.95, .08)]), "#a07a6e")
    p.eye(*fr(.28, -.1), 2.4)


@mam("anteater", "Giant anteater", dx=4)
def anteater(p):
    """the giant anteater: a long tubular snout, tiny eyes and ears; coarse grey-brown hair, the bold black band edged
    in white from the throat up over the shoulder; WHITE forelegs with a black wrist band walking on their knuckles,
    dark grey-brown hind legs; the long flag of a tail carried low behind, its long hairs hanging"""
    fur, blk, white, hind = "#8e8070", "#2a2624", "#ece4d6", "#5e5246"
    p.shadow(130, 216)
    leg(p, "plant", (164, 168), 176, shade(white, -.3), w=24)
    leg(p, "plant", (68, 166), 70, shade(hind, -.2), w=28, front=False)
    # the tail continues the back line and tapers to a point; long uneven hair hangs from it in locks
    tc = shade(fur, -.12)
    rng = __import__("random").Random(4)
    xs = (60, 52, 44, 37, 30, 24, 18, 13)
    for i, x in enumerate(xs):
        y = 146 - (x - 8) * .14
        mid = 1 - abs(i - 3.5) / 3.5                       # longest at mid-tail
        L = (22 + 26 * mid) * (1.08, .9, 1.0, .86, 1.12, .94, 1.04, .9)[i]
        p.leaf((x, y), (x - 8 - mid * 4 + (i % 2) * 3, y + L), 12 + (i % 2) * 4, tc if i % 2 else shade(tc, -.1), round_=.3)
    strand(p, [(66, 134), (42, 136), (22, 141), (6, 147)], (18, 12, 6, 0), tc)
    body = smooth([(50, 156), (60, 128), (110, 118), (150, 120), (180, 132), (192, 156), (170, 184), (120, 188), (74, 184), (50, 172)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(strand_d([(194, 172), (150, 150), (106, 122)], (22, 10)), white, line=False)
        p.path(strand_d([(194, 168), (150, 146), (104, 118)], (16, 6)), blk, line=False)
        p.path(smooth([(60, 196), (120, 182), (200, 176), (200, 200), (60, 200)]), shade(fur, -.2), line=False)
    leg(p, "plant", (78, 168), 84, hind, w=28, front=False, muscle=24)
    fl = leg(p, "plant", (156, 170), 166, white, w=24, muscle=20)
    with clipped(p, fl, white):
        p.path(strand_d([(150, 204), (180, 204)], (9, 9)), blk, line=False)
    fr = Frame(176, 146, 72, 22)
    p.path(strand_d([fr(0, 0), fr(.6, .02), fr(1.0, .04)], (30, 9)), fur)
    oval(p, *fr(1.0, .04), 3, 3, blk, line=False)
    round_ear(p, fr(.06, -.2), 4, fur)
    p.eye(*fr(.2, -.08), 2)


@mam("armadillo", "Nine-banded armadillo")
def armadillo(p):
    """a high rounded carapace over a small body: the shoulder and hip shields, the movable bands between them, a small
    pointed head with upright ears, a long tapering ringed tail"""
    shell, skin = "#9c8a76", "#c9a99a"
    p.shadow(128, 200)
    near = legs4(p, "short", (162, 196), (76, 196), 170, 80, skin, wf=16, wh=20, claws="#5a4a40", spread=10)
    tl = [(46, 196), (28, 208), (12, 224)]
    td = tail(p, tl, 16, 3, shell, tip=True)
    with clipped(p, td, shell):
        for x in (20, 28, 36): line(p, [(x, 200), (x + 6, 230)], outline(shell), 1.6)
    body = smooth([(44, 204), (50, 168), (80, 136), (130, 128), (170, 140), (190, 170), (190, 206), (120, 212), (60, 212)])
    with clipped(p, body, shell):
        p.path(body, shell, line=False)
        for x in range(96, 152, 7):
            line(p, [(x, 126), (x + 1, 160), (x, 212)], outline(shell), 2)
        p.path(smooth([(30, 206), (100, 200), (200, 200), (200, 220), (30, 220)]), shade(shell, .3), line=False)
    near()
    fr = Frame(182, 178, 42, 24)
    ear(p, fr(.2, -.2), fr(.02, -.68), 12, skin, inner=shade(skin, -.2))
    h = head(p, fr, shell, "canid", m=.4, hs=.3, hm=.12, md=.1, jd=.22, eye=False, mouth=False)
    p.eye(*fr(.36, -.1), 2.2)


@mam("bat", "Bat", note="shown flying, from the front, wings spread")
def bat(p):
    """a big-eared microbat in flight seen from the front: a furry body, a short pug face, big ears, each wing the long
    finger bones fanned from the wrist with the skin stretched between them and back to the feet"""
    fur, wing, bone = "#6a5040", "#4a3a34", "#3a2c26"
    for s in (1, -1):
        cx = 128
        X = lambda x: cx + s * x
        pts = [(X(14), 100), (X(60), 70), (X(102), 56), (X(118), 60, 0), (X(112), 86), (X(116), 120, 0), (X(96), 118),
               (X(84), 140, 0), (X(66), 132), (X(52), 158, 0), (X(36), 146), (X(16), 160, 0)]
        p.shape(pts, wing, t=.6)
        for tip in ((118, 60), (116, 120), (84, 140), (52, 158)):
            p.stroke(smooth([(X(60), 70), (X(tip[0]), tip[1])], closed=False), bone, 2)
        p.stroke(smooth([(X(14), 102), (X(36), 82), (X(60), 70)], closed=False), bone, 2.4)
        p.shape([(X(4), 104), (X(30), 70, 0), (X(22), 112)], fur)
        p.shape([(X(6), 98), (X(24), 76, 0), (X(16), 104)], "#a8807a", line=False)
    oval(p, 128, 132, 18, 30, fur)
    oval(p, 128, 140, 12, 20, shade(fur, .25), line=False)
    oval(p, 128, 108, 18, 15, fur)
    p.eye(120, 106, 3); p.eye(136, 106, 3)
    p.shape([(122, 114), (134, 114), (128, 120, 0)], "#3a2a26", width=1.5)
    for s in (1, -1):
        p.limb((128 + s * 8, 160), (128 + s * 12, 176), 5, 4, fur, width=2)


@mam("beaver", "Beaver")
def beaver(p):
    """hunched, the back highest over the haunches, short legs, big webbed hind feet, a broad blunt head with small ears
    and the orange incisors, the broad flat oval paddle of a tail, scaly; dark brown"""
    fur, tailc = "#6a4428", "#3e3430"
    p.shadow(124, 220)
    td = p.path(smooth([(48, 200), (30, 198), (10, 204), (2, 216), (10, 228), (34, 230), (52, 222)]), tailc)
    with clipped(p, td, tailc):
        for i in range(-4, 60, 7): line(p, [(i, 196), (i + 10, 232)], shade(tailc, .2), 1.3)
        for j in range(198, 232, 7): line(p, [(0, j), (60, j + 4)], shade(tailc, .2), 1.3)
    near = legs4(p, "short", (166, 196), (80, 194), 174, 86, shade(fur, -.1), wf=18, wh=30, spread=10)
    body = smooth([(40, 196), (50, 150), (90, 120), (140, 124), (176, 140), (194, 166), (186, 196), (140, 210), (80, 212), (46, 210)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(90, 124), (130, 116), (170, 140), (130, 136)]), shade(fur, .15), line=False)
    near()
    fr = Frame(180, 152, 48, 14)
    head(p, fr, fur, "rodent", eye=False)
    p.path(fr.d([(.86, .16), (.94, .16), (.92, .36), (.84, .34)]), "#e08a2a", width=1.6)
    p.eye(*fr(.46, -.18), 3)
    round_ear(p, fr(.18, -.36), 5, fur, inner=shade(fur, -.3))


@mam("bilby", "Bilby")
def bilby(p):
    """the greater bilby: crouched rump-high on long hind feet, soft blue-grey fur, very long thin pink ears, a long
    slender pointed snout, the tail black then crested white at the end"""
    fur, pink, blk, white = "#9aa0a6", "#e4a8a0", "#2a2826", "#f2f0ec"
    p.shadow(128, 176)
    leg(p, "short", (162, 196), 176, shade(fur, -.25), w=12, claws="#5a5250")
    leg(p, "plant", (78, 180), 80, shade(fur, -.25), w=26, front=False, foot_="sole", low=14)
    td = tail(p, [(56, 176), (36, 176), (16, 160)], 12, 10, blk)
    with clipped(p, td, blk):
        oval(p, 16, 162, 14, 12, white, line=False)
    leg(p, "short", (156, 196), 166, fur, w=12, claws="#5a5250")
    body = smooth([(56, 184), (64, 148), (100, 136), (146, 150), (176, 170), (176, 196), (130, 206), (80, 204)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(80, 212), (130, 196), (190, 190), (190, 220), (80, 220)]), shade(fur, .5), line=False)
    leg(p, "plant", (92, 182), 100, fur, w=26, front=False, foot_="sole", low=14)
    fr = Frame(166, 164, 54, 22)
    ear(p, fr(.12, -.24), fr(-.3, -1.6), 18, pink, inner=shade(pink, .3))
    h = head(p, fr, fur, "canid", m=.36, hs=.3, hm=.08, md=.06, jd=.24, eye=False, nose=False)
    oval(p, *fr(.99, -.02), 3, 2.6, "#d88a88", line=False)
    ear(p, fr(.2, -.24), fr(0, -1.6), 18, pink, inner=shade(pink, .3))
    p.eye(*fr(.32, -.08), 2.6)


@mam("capybara", "Capybara")
def capybara(p):
    """the largest rodent: a heavy barrel on short legs, no tail, the rump a little higher; a big blunt box of a head
    with the eyes, small round ears and nostrils set high; coarse brown"""
    fur = "#8a6a48"
    p.shadow(126, 200)
    near = legs4(p, "short", (164, 180), (64, 176), 172, 70, shade(fur, -.05), wf=22, wh=30, spread=10, claws=shade(fur, -.5))
    body = smooth([(34, 170), (46, 132), (100, 118), (150, 120), (182, 136), (196, 166), (180, 194), (120, 200), (60, 196), (36, 186)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(60, 206), (120, 190), (200, 184), (200, 210), (60, 210)]), shade(fur, -.15), line=False)
    near()
    fr = Frame(172, 136, 66, 30)
    h = head(p, fr, fur, "rodent", m=.4, hs=.32, hm=.3, md=.26, jd=.36, eye=False, nose=False, mouth=False)
    p.path(fr.d([(.86, -.3), (1.0, -.26), (1.0, -.1), (.88, -.14)]), "#3a2c22")
    p.eye(*fr(.32, -.2), 3)
    round_ear(p, fr(.12, -.3), 6, fur, inner=shade(fur, -.3))


@mam("chipmunk", "Chipmunk")
def chipmunk(p):
    """the eastern chipmunk: small, reddish-brown, five dark stripes down the back with pale ones between, a striped face,
    bulging cheeks, the furry tail held up"""
    fur, dark, pale = "#b8743e", "#3a2818", "#f0e2c8"
    p.shadow(128, 160)
    tl = [(66, 170), (44, 144), (40, 100), (56, 72)]
    tail(p, tl, 20, 18, shade(fur, -.1))
    near = legs4(p, "short", (158, 190), (90, 186), 166, 94, fur, wf=14, wh=26, spread=10)
    body = smooth([(64, 182), (76, 146), (110, 128), (150, 132), (178, 152), (178, 184), (140, 200), (90, 200)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        with under(p): p.path(smooth([(90, 210), (140, 190), (190, 180), (190, 220), (90, 220)]), pale, line=False)
        for i, c in enumerate((dark, pale, dark, pale, dark)):
            off = i * 7
            p.path(strand_d([(76, 150 + off), (120, 130 + off), (170, 146 + off)], (5, 5)), c, line=False)
    near()
    fr = Frame(168, 146, 50, 10)
    h = head(p, fr, fur, "rodent", m=.62, hs=.44, hm=.24, md=.2, jd=.42, eye=False)
    with clipped(p, h["d"], fur):
        p.path(strand_d([fr(.1, -.18), fr(.9, -.12)], (6, 4)), dark, line=False)
        p.path(strand_d([fr(.12, -.3), fr(.8, -.28)], (5, 3)), pale, line=False)
        p.path(strand_d([fr(.12, -.04), fr(.8, .0)], (6, 4)), pale, line=False)
    p.eye(*fr(.5, -.18), 3.6)
    round_ear(p, fr(.2, -.42), 6, fur, inner=shade(fur, -.3))
