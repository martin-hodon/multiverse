"""sea_b.py -- the 2D sea creatures, second batch (porpoise .. zander), on sealib's anatomy and sea_a's conventions:
fish, whales and reptiles in side view facing right, swimming in the middle of the frame (no shadow); seals and
walrus on a shore rock; anemone and urchin on the seabed; flat things (ray, starfish, trilobite, sea scorpion, turtle)
seen from above with the head to the right."""
import math, random
from core import shade, outline, mix, smooth, f, poly
from producelib import stamp, circle_d, oval, sweep_d, clipd
from sealib import (G, sea, sfin, paint, whale, eel_body, tentacles, rock, pinniped, whiskers, Body, tail, fin, side_fin,
                    fish_face, under, back, bars, spots, scales, lateral, barbel, teeth, flukes, flipper, arm, curl, jleg,
                    claw, seg_body, seabed, lerp, rays)


# ======================================================================================================================
# whales and sirenians
# ======================================================================================================================
@sea("porpoise", "Harbour porpoise")
def porpoise(p):
    # small and stout, no beak, a blunt rounded head; dark grey back, pale belly, a small triangular dorsal fin,
    # a dark stripe from the mouth to the flipper
    col, pale = "#5a6270", "#dcdee0"
    b = Body(232, 58, 128, 36, tm=.36, ped=.16, snout=.3, low=.1, bend=2)
    def pat():
        under(p, b, pale, .2)
        p.stroke("M222,140 Q204,146 188,150", shade(col, -.1), 4)
        p.stroke("M232,134 Q224,137 214,135", outline(col), 2)
    whale(p, b, col, then=pat, fl=44, dors=(.44, .56, 22, "tri", .3), flip=((190, 150), (174, 172), 13), eye=(208, 126), eye_r=2.8)


@sea("river-dolphin", "Amazon river dolphin")
def river_dolphin(p):
    # the boto: pink, a long narrow toothed beak growing out of the head under a rounded melon (one outline), a low
    # ridge for a dorsal fin, big paddle flippers, tiny eyes
    col, pale = "#e4a0a8", "#f4d4d4"
    up = [(0, .05), (.1, .1), (.2, .16), (.24, .5), (.3, .8), (.4, .96), (.55, 1), (.78, .5), (1, .17)]
    lo = [(0, .05), (.1, .1), (.2, .2), (.3, .6), (.45, 1), (.62, .9), (.82, .42), (1, .17)]
    b = Body(252, 52, 128, 32, upper=up, lower=lo, tip=0, n=18, bend=2)
    def pat():
        under(p, b, pale, .35)
        cx, cy = b.x(.22), b.top(.22)
        p.stroke("M%s,%s q-3,5 -2,10" % (f(cx + 2), f(cy + 2)), shade(col, -.3), 1.8)
        p.stroke("M%s,%s L%s,%s" % (f(b.x(0)), f(b.axis(0)), f(b.x(.22)), f(b.axis(.22) + 3)), outline(col), 1.8)
    whale(p, b, col, then=pat, fl=42, dors=(.55, .72, 10, "round", .3), flip=((b.x(.38), 150), (b.x(.38) - 24, 184), 22, .05))
    teeth(p, [(b.x(.02 + i * .04), b.axis(.02 + i * .04) + .8) for i in range(4)], 3, True)
    p.eye(b.x(.28), b.mid(.28) - 3, 2.4)


@sea("sperm-whale", "Sperm whale")
def sperm_whale(p):
    # the huge box of a head a third of its length, a narrow underslung lower jaw with teeth, wrinkled dark grey skin,
    # a low hump and knuckles along the back, broad flukes
    col = "#5a5a62"
    b = Body(244, 60, 120, 36, tm=.22, ped=.16, snout=.9, low=0, hump=0, power=.9)
    def pat():
        rr = random.Random(5)
        p.stroke(" ".join("M%s,%s q-8,3 -16,0" % (f(b.x(t)), f(b.mid(t) + k * 26)) for t, k in [(rr.uniform(.35, .95), rr.uniform(-1, .8)) for _ in range(14)]), shade(col, -.2), 1.6)
        p.path(smooth([(250, 150), (200, 150), (180, 160), (250, 170)], t=.6), shade(col, .15), line=False)
    whale(p, b, col, then=pat, fl=50, dors=(.52, .6, 10, "round", .3), flip=((178, 146), (164, 164), 12))
    stamp(p, circle_d(3.4), [(b.x(t), b.top(t) + 1) for t in (.66, .72, .78, .84)], col, line=outline(col), width=1.6)
    jaw = smooth([(232, 150), (196, 156), (170, 152), (172, 146), (200, 146)], t=.8)
    p.path(jaw, shade(col, .2), width=2.4)
    teeth(p, [(226 - i * 8, 148 - i * .2) for i in range(5)], 4, True)
    p.eye(184, 136, 2.6)


@sea("steller-sea-cow", "Steller's sea cow", note="extinct; reconstructed from the 1741 accounts and skeletons")
def steller_sea_cow(p):
    # an enormous sirenian: a small head with a bristly down-turned muzzle on a very bulky body, dark bark-like
    # furrowed skin, short stump forelimbs, a forked whale-like tail fluke
    col = "#4a423a"
    up = [(0, .14), (.05, .3), (.1, .32), (.15, .34), (.24, .8), (.4, 1.1), (.6, .95), (.8, .5), (1, .14)]
    lo = [(0, .36), (.05, .42), (.1, .4), (.15, .44), (.26, .95), (.42, 1.15), (.62, .95), (.82, .45), (1, .14)]
    b = Body(240, 54, 122, 46, upper=up, lower=lo, n=16, low=.0)
    def pat():
        under(p, b, shade(col, .1), .55)
        rr = random.Random(9)
        ds = []
        for _ in range(26):
            t = rr.uniform(.18, .95); k = rr.uniform(-1, .9)
            x, y = b.at(t, k)
            ds.append("M%s,%s q-6,-3 -12,0 t-12,0" % (f(x), f(y)))
        p.stroke(" ".join(ds), shade(col, -.35), 1.8)
    whale(p, b, col, then=pat, fl=50)
    p.limb((b.x(.24), b.bot(.24) - 12), (b.x(.24) - 6, b.bot(.24) + 12), 15, 12, shade(col, .06))
    nx, ny = b.x(0), b.axis(0)
    p.path(smooth([(nx - 16, ny - 6), (nx + 2, ny + 6), (nx, ny + 22), (nx - 12, ny + 24), (nx - 20, ny + 12)], t=.9), shade(col, .08))
    stamp(p, "M0,0 l2,5", [(nx - 14 + (i % 4) * 4, ny + 8 + (i // 4) * 5) for i in range(12)], "none", line="#d8d0c0", width=1.2)
    p.eye(b.x(.1), b.top(.1) + 6, 2.2)


# ======================================================================================================================
# seals and the walrus
# ======================================================================================================================
@sea("seal", "Harbour seal")
def seal(p):
    # lying on a rock: a plump grey spindle dappled with dark spots, a round dog-like head with no ear flaps, big dark
    # eyes and whiskers, small front flippers, the hind flippers together behind
    col = "#9a9a94"
    rock(p, 20, 240, 174)
    b = Body(222, 50, 148, 30, tm=.22, ped=.22, snout=.3, low=-.6, hump=-.1, belly=.15, bend=-4)
    def pat():
        under(p, b, "#d8d4c8", .3)
        spots(p, b, 40, 2.6, "#4a4a48", -1, .3, .05, .95, 4, ry=1.8)
    pinniped(p, b, col, then=pat, hind=36)
    flipper(p, (176, 160), (164, 178), 10, shade(col, -.08), bend=.1)
    p.circle(226, 130, 1.8, "#2a2a28", line=False)
    p.eye(208, 122, 4.4)
    whiskers(p, 222, 134, 4, 16)


@sea("sea-lion", "California sea lion")
def sea_lion(p):
    # propped up on its big front flippers on a rock: a long neck, a slim dog-like head with little ear flaps, a
    # sleek dark brown body, the hind flippers turned forward under it
    col = "#6a5040"
    rock(p, 16, 244, 186)
    p.path(smooth([(70, 190), (40, 196), (22, 190, 0), (34, 184), (66, 180)], t=.8), shade(col, -.2))
    body = smooth([(64, 186), (60, 164), (90, 142), (140, 120), (170, 92), (182, 66), (198, 54), (214, 58), (212, 80), (196, 116), (180, 160), (160, 188), (110, 194)], t=.9)
    p.path(body, col)
    with clipd(p, body):
        p.path(smooth([(214, 76), (196, 120), (176, 170), (150, 200), (230, 200)], t=.6), shade(col, .15), line=False)
    p.path(body, "none", line=outline(col))
    flipper(p, (170, 140), (186, 188), 16, shade(col, -.1), bend=.05)
    head = smooth([(186, 62), (206, 44), (228, 48), (246, 58, 0), (230, 66), (208, 72)], t=.8)
    p.path(head, col)
    p.leaf((200, 50), (194, 42), 5, shade(col, -.15), width=1.6)
    p.circle(244, 57, 1.8, "#1e1612", line=False)
    p.eye(218, 52, 3.2)
    whiskers(p, 238, 62, 4, 14)


@sea("walrus", "Walrus")
def walrus(p):
    # a huge rotund wrinkled pinkish-brown mass lying heavily on a rock, the belly resting on it; a thick neck merging
    # into the large rounded raised head; front flippers propping the chest, the rear flippers turned forward under the
    # hindquarters; a broad whiskered muzzle, the tusks straight down over the chin
    col = "#b8806a"
    rock(p, 16, 244, 194)
    p.path(smooth([(70, 202), (40, 210), (20, 204, 0), (32, 196), (66, 192)], t=.8), shade(col, -.22))
    p.path(smooth([(86, 206), (58, 216), (38, 212, 0), (50, 204), (82, 198)], t=.8), shade(col, -.12))
    body = smooth([(30, 186), (40, 150), (74, 122), (122, 104), (164, 96), (190, 80), (214, 66), (236, 70), (248, 92), (246, 118), (234, 132), (212, 140), (200, 170), (176, 200), (120, 208), (60, 204)], t=.9)
    p.path(body, col)
    with clipd(p, body):
        p.path(smooth([(30, 196), (120, 186), (200, 160), (220, 210), (30, 220)], t=.6), shade(col, -.12), line=False)
        rr = random.Random(6)
        p.stroke(" ".join("M%s,%s q-6,4 -14,1" % (f(x), f(y)) for x, y in [(rr.uniform(50, 200), rr.uniform(110, 196)) for _ in range(26)]), shade(col, -.25), 1.6)
        p.stroke("M196,90 q-8,20 -4,44 M180,98 q-6,18 -2,40", shade(col, -.2), 1.8)
    p.path(body, "none", line=outline(col))
    flipper(p, (196, 168), (220, 204), 18, shade(col, -.08), bend=-.05)
    for dx in (0, -12):
        p.path(smooth([(236 + dx, 124), (240 + dx, 160), (236 + dx, 192, 0), (230 + dx, 160), (228 + dx, 126)], t=.8), "#f2ead4", width=2.2)
    pad = smooth([(222, 104), (240, 98), (252, 110), (248, 128), (228, 130)], t=.9)
    p.path(pad, shade(col, .1))
    stamp(p, circle_d(1.3), [(230 + (i % 4) * 5, 108 + (i // 4) * 6) for i in range(12)], "#4a3428", line=False)
    whiskers(p, 244, 112, 4, 10, "#e8dcc8")
    p.eye(222, 86, 2.6)


# ======================================================================================================================
# bony fish
# ======================================================================================================================
@sea("pufferfish", "Porcupine pufferfish", note="puffed up")
def pufferfish(p):
    # blown up into a ball bristling with spines, sandy yellow with dark spots, a white belly, big eyes, a beak-like
    # mouth, small fins at the back
    col, fn = "#d8c07a", "#c8a860"
    cx, cy, R = 124, 128, 78
    tail(p, Body(214, 46, cy, 20, tm=.3, ped=.6), "round", 22, 24, fn)
    side_fin(p, (60, 110), (34, 90), 16, fn)
    spines = []
    for i in range(36):
        a = i * math.pi * 2 / 36
        x0, y0 = cx + R * .9 * math.cos(a), cy + R * .85 * math.sin(a)
        spines.append("M%s,%s L%s,%s" % (f(x0), f(y0), f(cx + (R + 14) * math.cos(a + .08)), f(cy + (R + 12) * math.sin(a + .08))))
    p.stroke(" ".join(spines), outline(col), 4.4); p.stroke(" ".join(spines), "#f0e4c0", 2.2)
    ball = smooth([(cx + R * math.cos(a), cy + R * .94 * math.sin(a)) for a in (i * math.pi / 8 for i in range(16))])
    p.path(ball, col)
    with clipd(p, ball):
        p.path(smooth([(40, 150), (128, 160), (210, 150), (210, 220), (40, 220)], t=.6), "#f6f0e0", line=False)
        spots(p, Body(206, 46, cy, 60, tm=.5, ped=1, snout=1), 26, 5, "#5a4628", -1, .2, 0, 1, 7)
    p.path(ball, "none", line=outline(col))
    sfin(p, Body(202, 46, cy, 70, tm=.5, ped=1, snout=1), (170, 140), (150, 154), 16, fn)
    p.path(smooth([(204, 128), (214, 124), (216, 136), (204, 138)], t=.8), "#e8dcc0", width=2.2)
    p.stroke("M206,131 L215,130", outline(col), 1.6)
    p.eye(178, 106, 9, ring="#4a8a6a")


@sea("sprat", "Sprat")
def sprat(p):
    # a little herring-kin: slim, a green-blue back over bright silver, a keeled saw-edged belly, the single dorsal
    # fin set behind the pelvics, a forked tail
    sil, bk, fn = "#dde4e8", "#3a7a7a", "#b0c0c0"
    b = Body(232, 60, 126, 30, tm=.36, ped=.2, snout=.12, belly=.15, low=.05)
    tail(p, b, "forked", 44, 38, fn)
    fin(p, b, .5, .62, 22, -1, "tri", fn)
    fin(p, b, .76, .86, 10, 1, "tri", fn)
    def pat():
        under(p, b, "#f4f6f8", 0)
        lateral(p, b, "#9ab0b8", -.1)
    paint(p, b, sil, None, .3, bk, -.45, pat)
    stamp(p, "M-3,-2 L3,-2 L0,3 Z", [(b.x(t), b.bot(t) - 1) for t in (lerp(.22, .72, i / 9) for i in range(10))], sil, line=outline(sil), width=1)
    sfin(p, b, (150, 150), (134, 164), 9, fn)
    sfin(p, b, (192, 144), (170, 154), 9, fn)
    fish_face(p, b, .1, -.1, 6.5, ring="#e0e4e8", mouth=.5, mouth_k=-.1)


@sea("tetra", "Neon tetra")
def tetra(p):
    # tiny and slim, a huge eye, an electric blue-green stripe from the eye to the back of the body, below it a red
    # stripe from the belly to the tail; clear fins
    col, fn = "#c8c4b8", "#d8dcd8"
    b = Body(222, 62, 128, 34, tm=.38, ped=.3, snout=.34, low=.05)
    tail(p, b, "forked", 40, 36, fn)
    fin(p, b, .46, .58, 26, -1, "tri", fn)
    fin(p, b, .8, .86, 9, -1, "adipose", fn, ray=False)
    fin(p, b, .56, .82, 18, 1, "long", fn, lean=.3)
    def pat():
        p.path(smooth([(b.x(t), b.at(t, k)[1]) for t, k in ((.45, .1), (.7, .2), (1.05, .2))] + [(b.x(t), b.at(t, k)[1]) for t, k in ((1.05, 1.2), (.7, 1.2), (.45, 1.2))], t=.6), "#d8282a", line=False)
        p.path(smooth([(b.x(t), b.at(t, k)[1]) for t, k in ((.06, -.55), (.4, -.6), (.86, -.45))] + [(b.x(t), b.at(t, k)[1]) for t, k in ((.86, -.05), (.4, -.05), (.06, -.2))], t=.6), "#18b8d0", line=False)
        under(p, b, "#f0f0ea", .85)
    paint(p, b, col, None, .3, "#6a7480", -.6, pat)
    sfin(p, b, (176, 140), (156, 150), 10, fn)
    fish_face(p, b, .12, -.15, 10, ring="#58a8c8", mouth=.3, mouth_k=.3, gill=False)


@sea("trout", "Brown trout")
def trout(p):
    # golden-brown, black spots on the back and flanks and red spots with pale rings along the side, an adipose fin
    # tipped orange, a broad square tail, a big mouth
    col, bk, pale, fn = "#b8955a", "#6a5a38", "#f0e4b8", "#9a7a50"
    b = Body(236, 50, 128, 32, tm=.34, ped=.28, snout=.22, low=.05)
    tail(p, b, "truncate", 40, 36, fn)
    fin(p, b, .4, .54, 28, -1, "tri", fn)
    fin(p, b, .82, .88, 10, -1, "adipose", "#e0803a", ray=False)
    fin(p, b, .72, .82, 18, 1, "tri", fn)
    red = [(.3, .1), (.42, -.1), (.54, .15), (.66, -.05), (.78, .1), (.48, .4), (.6, .45)]
    def pat():
        spots(p, b, 30, 2.8, "#2a2018", -1, .1, .08, .9, 3)
        stamp(p, circle_d(4.2), [b.at(t, k) for t, k in red], "#f4ecd8", line=False)
        stamp(p, circle_d(2.6), [b.at(t, k) for t, k in red], "#d8382a", line=False)
    paint(p, b, col, pale, .45, bk, -.45, pat)
    sfin(p, b, (192, 146), (170, 160), 11, fn)
    sfin(p, b, (138, 156), (120, 170), 10, fn)
    fish_face(p, b, .11, -.3, 5.5, ring="#e0c070", mouth=1.0, mouth_k=.2)


@sea("zander", "Zander")
def zander(p):
    # the pikeperch: long, grey-green with dark saddle bars, two separate dorsal fins (the first spiny and spotted),
    # a big glassy eye, fangs in a long mouth, a white belly
    col, bk, pale, fn = "#9aa892", "#6a7a66", "#eceee4", "#8a8a7a"
    b = Body(240, 46, 128, 28, tm=.32, ped=.26, snout=.16, low=.05)
    tail(p, b, "emarginate", 40, 34, fn)
    d = fin(p, b, .26, .46, 30, -1, "spiny", fn, n=9, lean=.2)
    with clipd(p, d):
        spots(p, Body(200, 130, 96, 14, tm=.5, ped=1, snout=1), 14, 2.4, "#2a2a24", -1, 1, 0, 1, 2)
    p.path(d, "none", line=outline(fn))
    fin(p, b, .5, .68, 22, -1, "round", fn)
    fin(p, b, .66, .78, 18, 1, "tri", fn)
    def pat():
        bars(p, b, [.3, .42, .54, .66, .78, .9], "#3e4a3e", [12, 12, 12, 10, 10, 8], -1.3, -.05, wave=3)
    paint(p, b, col, pale, .4, bk, -.55, pat)
    sfin(p, b, (196, 146), (172, 158), 10, fn)
    sfin(p, b, (180, 156), (164, 172), 10, fn)
    p.stroke("M240,132 L206,134", outline(col), 2)
    teeth(p, [(232, 133), (222, 133.5)], 5, True)
    fish_face(p, b, .12, -.3, 6.5, ring="#c8c8b0", iris="#2a3a38", mouth=0)


@sea("sturgeon", "Sturgeon")
def sturgeon(p):
    # a European sturgeon: long, olive-brown back, a long pointed upturned snout, four barbels before the small
    # mouth underneath, five rows of bony scutes, the dorsal fin far back, a shark-like upturned tail
    col, bk, pale, fn = "#8a7a5a", "#4a4232", "#ece4cc", "#6a5e48"
    b = Body(250, 52, 130, 24, tm=.34, ped=.24, snout=.04, low=-.3, bend=-2)
    tail(p, b, "heterocercal", 46, 38, fn, up=10)
    fin(p, b, .74, .86, 20, -1, "tri", fn)
    fin(p, b, .76, .86, 14, 1, "tri", fn)
    paint(p, b, col, pale, .3, bk, -.45)
    scute = "M-4,1 L0,-4 L4,1 L0,3 Z"
    stamp(p, scute, [(b.x(t), b.top(t) + 1) for t in (lerp(.25, .72, i / 9) for i in range(10))], "#e8e0c8", line="#5a5040", width=1.2)
    stamp(p, scute, [b.at(t, -.05) for t in (lerp(.3, .95, i / 14) for i in range(15))], "#e0d8c0", line="#5a5040", width=1.2)
    stamp(p, scute, [b.at(t, .85) for t in (lerp(.35, .7, i / 6) for i in range(7))], "#e0d8c0", line="#5a5040", width=1.2)
    sfin(p, b, (196, 146), (174, 158), 10, fn)
    for x in (226, 220, 214, 208):
        t = (250 - x) / 198
        barbel(p, (x, b.bot(t) - 1), (x - 2, b.bot(t) + 10), "#c8b898", 2, .05)
    fish_face(p, b, .14, -.4, 3.4, ring="#c8c0a0", mouth=0, gill_t=.26)


@sea("swordfish", "Swordfish")
def swordfish(p):
    # a long flat sword of a bill, a tall stiff sickle dorsal fin, a huge crescent tail, dark bronze-purple back,
    # silver belly, no pelvic fins
    col, pale = "#4a4a6a", "#d8dce4"
    b = Body(196, 48, 128, 28, tm=.32, ped=.12, snout=.2, low=.05)
    tail(p, b, "lunate", 40, 50, col, ray=False, up=2)
    fin(p, b, .2, .32, 46, -1, "falcate", col, lean=.2)
    fin(p, b, .72, .78, 12, 1, "falcate", col)
    paint(p, b, col, pale, .15, shade(col, -.2), -.4)
    p.path("M190,118 L252,120 L190,128 Z", shade(col, .1), width=2.4)
    sfin(p, b, (166, 140), (136, 168), 12, col, ray=False)
    fish_face(p, b, .1, -.1, 6, ring="#c8c8d8", mouth=0, gill_t=.24)


@sea("sunfish", "Ocean sunfish")
def sunfish(p):
    # the mola: a huge flat disc of a body, as deep as long, no tail -- the body cut off behind by a scalloped
    # rudder (clavus) -- a tall dorsal fin above and an anal fin below set far back, a small mouth, grey-silver
    col, pale = "#8a949c", "#d4d8dc"
    fin_c = shade(col, -.12)
    p.path(smooth([(98, 90), (86, 40), (78, 14, 0), (64, 30), (62, 92)], t=.8), fin_c)
    p.path(smooth([(98, 166), (86, 216), (78, 244, 0), (64, 226), (62, 164)], t=.8), fin_c)
    clav = smooth([(66, 80), (44, 74), (30, 100), (24, 128), (30, 156), (44, 182), (66, 176)], t=.9)
    p.path(clav, shade(col, -.05))
    stamp(p, circle_d(2.4), [(30 + 4 * math.sin(i), 96 + i * 12) for i in range(6)], shade(col, -.3), line=False)
    disc = smooth([(220, 124), (206, 84), (164, 64), (110, 66), (68, 88), (58, 128), (68, 168), (110, 190), (164, 190), (206, 168)], t=.9)
    p.path(disc, col)
    with clipd(p, disc):
        p.path(smooth([(230, 150), (150, 160), (50, 150), (50, 210), (230, 210)], t=.6), pale, line=False)
        rr = random.Random(5)
        stamp(p, "M-5,0 C-5,-3 4,-3 5,0 C5,3 -4,3 -5,0 Z", [(rr.uniform(70, 200), rr.uniform(70, 150)) for _ in range(16)], shade(col, .15), line=False)
    p.path(disc, "none", line=outline(col))
    side_fin(p, (176, 124), (162, 134), 12, fin_c, ray=False)
    p.blob(220, 126, 4, 5, "#3a3a3e", line=False)
    p.eye(198, 112, 5)


@sea("shark", "Great white shark")
def shark(p):
    # a heavy spindle, the conical pointed snout over an underslung mouth, the dark grey back sharply edged against
    # the white belly, a black eye, five gill slits, a tall triangular dorsal, long pectorals, a crescent tail
    col, pale = "#6a7480", "#f2f2f0"
    b = Body(248, 46, 124, 34, tm=.34, ped=.12, snout=.08, low=-.1)
    tail(p, b, "lunate", 44, 50, col, ray=False, up=6)
    fin(p, b, .38, .54, 38, -1, "falcate", col, lean=.25)
    fin(p, b, .76, .82, 9, -1, "falcate", col)
    fin(p, b, .74, .8, 9, 1, "falcate", col)
    def pat():
        p.path(smooth([(250, 126), (222, 136), (200, 136, 0), (190, 128), (180, 140), (150, 134), (120, 140), (80, 132), (40, 128), (40, 200), (250, 200)], t=.6), pale, line=False)
    paint(p, b, col, then=pat)
    p.stroke("M240,134 Q228,142 212,142", "#4a2a2a", 2.4)
    teeth(p, [(234 - i * 7, 139 + i * 1.2) for i in range(3)], 4, False)
    p.stroke(" ".join("M%s,%s q-3,10 0,20" % (f(186 - i * 7), f(118 + i)) for i in range(5)), outline(col), 1.8)
    sfin(p, b, (178, 144), (136, 182), 20, col, ray=False, bend=.1)
    p.circle(222, 118, 3.4, "#0e0e10", line=False)


# ======================================================================================================================
# the seahorse
# ======================================================================================================================
@sea("seahorse", "Seahorse", note="upright, as it swims")
def seahorse(p):
    # an upright S: the horse's head at a right angle on a distinct neck, the long tube snout forward, a little crown;
    # a straight back, the chest and belly bulging forward, clear bony ring plates with knobs at their corners round
    # trunk and tail, a small fan of a dorsal fin, the tapering tail winding into a tight spiral
    col = "#e0a030"
    rows = [(78, 18), (96, 26), (116, 38), (136, 46), (156, 48), (174, 42), (190, 30), (204, 20), (216, 15)]
    sp = [(110 + w / 2 + (4 if 100 < y < 180 else 0), y) for y, w in rows]
    ws = [w for y, w in rows]
    cx, cy = 140, 222
    spiral = []
    for k in range(1, 12):
        a = math.radians(180 - k * 38)
        r = 27 * (1 - k / 13)
        spiral.append((cx + r * math.cos(a), cy - 6 + r * math.sin(a)))
    tail_ws = [lerp(13, 3, k / 10) for k in range(11)]
    allsp, allw = sp + spiral, ws + tail_ws
    fin_d = smooth([(112, 136), (90, 124), (82, 146), (92, 166), (112, 160)], t=.9)
    p.path(fin_d, shade(col, .25), width=2.2)
    with clipd(p, fin_d):
        rays(p, [(112, 148)] * 5, [(78, 118 + i * 12) for i in range(5)], shade(col, -.1), 1.2)
    p.path(fin_d, "none", line=outline(col), width=2.2)
    d = sweep_d(allsp, allw, ends=(True, True))
    p.path(d, col)
    with clipd(p, d):
        p.path(smooth([(140, 100), (160, 130), (160, 178), (140, 200), (200, 200), (200, 90)], t=.6), shade(col, .2), line=False)
    p.path(d, "none", line=outline(col))
    # the ring plates: a line across at each joint, a knob at each end
    cuts, knobs = [], []
    for i in range(1, len(allsp) - 2):
        (ax, ay), (bx, by) = allsp[i - 1], allsp[i + 1]
        L = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / L, (bx - ax) / L
        x, y = allsp[i]; w = allw[i] * .5
        cuts.append("M%s,%s L%s,%s" % (f(x + nx * w), f(y + ny * w), f(x - nx * w), f(y - ny * w)))
        knobs += [(x + nx * w * .92, y + ny * w * .92), (x - nx * w * .92, y - ny * w * .92)]
    p.stroke(" ".join(cuts), outline(col), 1.8)
    stamp(p, circle_d(2.2), knobs, shade(col, -.1), line=outline(col), width=1)
    head = smooth([(112, 74), (116, 52), (132, 40), (150, 46), (164, 58), (198, 62), (206, 68, 0), (198, 76), (164, 76), (146, 88), (126, 90)], t=.8)
    p.path(head, col)
    with clipd(p, head):
        p.path(smooth([(150, 70), (206, 72), (206, 90), (140, 90)], t=.6), shade(col, .18), line=False)
    p.path(head, "none", line=outline(col))
    p.path("M120,48 L118,32 L126,40 L132,28 L138,42 Z", col, width=2)
    p.stroke("M138,80 q-4,6 -10,6", shade(col, -.25), 1.6)
    p.eye(148, 58, 4.4, ring="#f0c870")


# ======================================================================================================================
# squid
# ======================================================================================================================
@sea("squid", "European squid")
def squid(p):
    # a slender torpedo of a mantle with two triangular fins making an arrowhead at its rear, a head with big eyes, a
    # bundle of eight arms a third of the mantle long, two tentacles as long as the mantle ending in widened clubs;
    # pink-red with dark spots
    col = "#d88a7a"
    hx = 150
    for dy, L, k in ((-5, 74, -2), (5, 70, 2)):
        pts = curl(hx + 10, 128 + dy, dy * 1.5, L, k, 8)
        arm(p, (hx + 10, 128 + dy), pts, 3.6, 3, shade(col, -.1))
        x, y = pts[-1]
        p.path(smooth([(x - 8, y), (x + 2, y - 5), (x + 12, y), (x + 2, y + 5)], t=.9), shade(col, -.05), width=2)
    for i in range(8):
        dy = -9 + i * 2.6
        pts = [(hx + 22, 128 + dy * 1.2), (hx + 44, 128 + dy * 1.5 + (i % 2) * 2)]
        arm(p, (hx + 8, 128 + dy * .8), pts, 6, 2.4, shade(col, -.12 if i % 2 else 0))
    fins = smooth([(76, 128), (40, 96), (16, 128, 0), (40, 160)], t=.8)
    p.path(fins, shade(col, -.06))
    mantle = smooth([(hx + 2, 116), (110, 110), (60, 116), (22, 128, 0), (60, 140), (110, 146), (hx + 2, 140)], t=.9)
    p.path(mantle, col)
    with clipd(p, mantle):
        p.path(smooth([(hx + 4, 136), (90, 136), (20, 130), (20, 160), (hx + 4, 160)], t=.6), shade(col, .25), line=False)
        spots(p, Body(hx, 22, 128, 16, tm=.3, ped=.1, snout=1), 34, 1.8, "#8a3a3a", -1, .3, .02, .9, 3)
    p.path(mantle, "none", line=outline(col))
    head = smooth([(hx - 4, 115), (hx + 12, 116), (hx + 18, 128), (hx + 12, 140), (hx - 4, 141)], t=.9)
    p.path(head, col)
    p.eye(hx + 6, 124, 5, ring="#e8d8b0")


# ======================================================================================================================
# on the bottom, or seen from above
# ======================================================================================================================
@sea("sea-anemone", "Beadlet anemone")
def sea_anemone(p):
    # on a rock: a soft deep-red column with a ring of bright blue beads round its rim, a crown of short thick red
    # tentacles spread above
    col, bead = "#c8282a", "#3a7ad8"
    seabed(p)
    p.path(smooth([(70, 232, 0), (60, 200), (84, 186), (128, 182), (172, 186), (196, 200), (188, 232, 0)], t=.8), "#8a8a84")
    rr = random.Random(5)
    for row, (r0, L, c) in enumerate(((54, 54, shade(col, -.15)), (40, 50, col), (24, 40, shade(col, .1)))):
        for i in range(13 - row * 2):
            u = -1 + 2 * i / (12 - row * 2)
            a = math.radians(-90 + u * (80 - row * 14))
            bx, by = 128 + u * r0, 112 + row * 4
            pts = [(bx + L * .5 * math.cos(a), by + L * .5 * math.sin(a)), (bx + L * math.cos(a) + rr.uniform(-4, 4), by + L * math.sin(a))]
            arm(p, (bx, by), pts, 12 - row, 5, c)
    col_d = smooth([(80, 196), (84, 150), (96, 116), (128, 108), (160, 116), (172, 150), (176, 196)], t=.8)
    p.path(col_d, col)
    with clipd(p, col_d):
        p.path(smooth([(150, 112), (176, 150), (180, 200), (150, 200), (160, 150)], t=.8), shade(col, -.2), line=False)
    p.path(col_d, "none", line=outline(col))
    stamp(p, circle_d(4.6), [(96 + i * 10.6, 116 + abs(i - 3) * 1.4) for i in range(7)], bead, line=outline(bead), width=1.4)


@sea("sea-urchin", "Sea urchin")
def sea_urchin(p):
    # on the seabed: a dark purple ball bristling with long sharp spines all round
    col = "#5a2a5a"
    seabed(p)
    cx, cy, R = 128, 186, 46
    rr = random.Random(3)
    ds = []
    for i in range(26):
        a = math.radians(rr.uniform(-200, 20))
        L = R + rr.uniform(38, 60)
        ds.append("M%s,%s L%s,%s" % (f(cx + R * .6 * math.cos(a)), f(cy + R * .6 * math.sin(a)), f(cx + L * math.cos(a)), f(min(G - 12, cy + L * math.sin(a)))))
    p.stroke(" ".join(ds), outline(col), 4.4); p.stroke(" ".join(ds), mix(col, "#a070a8", .2), 2.4)
    ball = smooth([(cx - R, cy + 30), (cx - R, cy), (cx - R * .7, cy - R * .7), (cx, cy - R), (cx + R * .7, cy - R * .7), (cx + R, cy), (cx + R, cy + 30)], t=.8)
    p.path(ball, col)
    with clipd(p, ball):
        stamp(p, circle_d(2), [(cx + r * math.cos(a), cy + r * math.sin(a)) for r in (14, 26, 38) for a in (math.radians(-180 + k * 20) for k in range(10))], shade(col, .25), line=False)
    p.path(ball, "none", line=outline(col))
    ds = []
    for i in range(14):
        a = math.radians(-170 + i * 12 + rr.uniform(-4, 4))
        L = R + rr.uniform(30, 52)
        ds.append("M%s,%s L%s,%s" % (f(cx + R * .9 * math.cos(a)), f(cy + R * .9 * math.sin(a)), f(cx + L * math.cos(a)), f(cy + L * math.sin(a))))
    p.stroke(" ".join(ds), outline(col), 4.4); p.stroke(" ".join(ds), "#8a5a90", 2.4)


@sea("starfish", "Common starfish", note="seen from above")
def starfish(p):
    # five broad arms tapering to blunt tips from a small disc, orange with rows of pale knobs
    col = "#e0702a"
    cx, cy = 128, 134
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        if i % 2:
            pts.append((cx + 44 * math.cos(a), cy + 44 * math.sin(a)))
        else:
            for da, r in ((-7, 104), (0, 112), (7, 104)):
                aa = math.radians(-90 + i * 36 + da)
                pts.append((cx + r * math.cos(aa), cy + r * math.sin(aa)))
    d = smooth(pts, t=.8)
    p.path(d, col)
    with clipd(p, d):
        knobs = []
        for i in range(5):
            a = math.radians(-90 + i * 72)
            for k in range(1, 8):
                r = 10 + k * 13
                for o in (-1, 0, 1):
                    if k > 5 and o: continue
                    w = (30 - k * 3) * .45 * o
                    knobs.append((cx + r * math.cos(a) - w * math.sin(a), cy + r * math.sin(a) + w * math.cos(a)))
        stamp(p, circle_d(2.6), knobs, "#f8d0a0", line=False)
        p.circle(cx, cy, 14, shade(col, -.1), line=False)
    p.path(d, "none", line=outline(col))


@sea("ray", "Common stingray", note="seen from above, head to the right")
def ray(p):
    # a flat diamond of a disc with a pointed snout, olive-grey above, the eyes raised on top with the spiracles behind,
    # a long whip of a tail with its serrated sting
    col = "#8a8268"
    p.stroke("M84,128 Q50,130 30,140 Q16,148 6,150", outline(col), 7)
    p.stroke("M84,128 Q50,130 30,140 Q16,148 6,150", col, 4.6)
    p.path("M46,134 l-14,4 l2,-4 Z", "#d8d0b8", width=1.4)
    disc = smooth([(236, 128, 0), (196, 96), (150, 40), (132, 22, 0), (112, 60), (82, 112), (74, 128), (82, 144), (112, 196), (132, 234, 0), (150, 216), (196, 160)], t=.8)
    p.path(disc, col)
    with clipd(p, disc):
        p.path(smooth([(214, 128), (170, 108), (110, 112), (90, 128), (110, 144), (170, 148)], t=.9), shade(col, .1), line=False)
    p.path(disc, "none", line=outline(col))
    for side in (-1, 1):
        p.eye(178, 128 + side * 12, 4.4, ring="#a89a70")
        p.blob(166, 128 + side * 13, 4, 2.6, shade(col, -.35), line=False)


@sea("sea-turtle", "Green sea turtle", note="seen from above, swimming, head to the right")
def sea_turtle(p):
    # a smooth flat heart-shaped carapace of big olive-brown scutes with pale rays, long curved blade-like front flippers
    # set in its front third right behind the head and sweeping back, small rear flippers, a blunt head with a short beak
    shell, skin = "#6a6a3a", "#8a8a5a"
    for side in (-1, 1):
        d = smooth([(176, 128 + side * 26), (180, 128 + side * 60), (160, 128 + side * 96), (118, 128 + side * 118, 0), (136, 128 + side * 90), (150, 128 + side * 50)], t=.85)
        p.path(d, skin)
        flipper(p, (74, 128 + side * 30), (48, 128 + side * 52), 16, skin, bend=side * .1)
    p.limb((60, 128), (40, 128), 8, 3, skin)
    head = smooth([(186, 114), (222, 110), (240, 128, 0), (222, 146), (186, 142)], t=.8)
    p.path(head, skin)
    with clipd(p, head):
        stamp(p, "M-4,-3 L4,-3 L4,3 L-4,3 Z", [(204, 118), (214, 122), (214, 134), (204, 138), (200, 128)], shade(skin, .2), line=shade(skin, -.3), width=1)
    p.path(head, "none", line=outline(skin))
    p.eye(220, 118, 2.4); p.eye(220, 138, 2.4)
    cara = smooth([(196, 128), (182, 84), (130, 64), (74, 82), (52, 128, 0), (74, 174), (130, 192), (182, 172)], t=.9)
    p.path(cara, shade(shell, -.05))
    with clipd(p, cara):
        sc = [(170, 128, 16, 20), (130, 128, 18, 22), (90, 128, 16, 20), (150, 92, 18, 14), (110, 92, 18, 14), (150, 164, 18, 14), (110, 164, 18, 14), (76, 100, 12, 12), (76, 156, 12, 12)]
        for x, y, rx, ry in sc:
            oval(p, x, y, rx, ry, shell, line=outline(shell), width=2)
        p.stroke(" ".join("M%s,%s l%s,%s" % (f(x), f(y), f(rx * .7 * math.cos(a)), f(ry * .7 * math.sin(a))) for x, y, rx, ry in sc for a in (0, 2.1, 4.2)), shade(shell, .35), 1.6)
    p.path(cara, "none", line=outline(shell))


@sea("trilobite", "Trilobite", note="seen from above, head to the right")
def trilobite(p):
    # a narrow raised segmented axis down the middle between two broad flat side lobes; ten thoracic segments running
    # the full width; a semicircular head shield with a bulbous glabella, crescent eyes on the cheeks and genal spines
    # sweeping back from its rear corners; a small rounded tail shield
    col = "#8a7a64"
    for side in (-1, 1):
        p.path(smooth([(194, 128 + side * 46), (170, 128 + side * 56), (104, 128 + side * 62, 0), (166, 128 + side * 46)], t=.8), shade(col, -.1), width=2.4)
    pyg = smooth([(80, 96), (56, 102), (44, 128), (56, 154), (80, 160)], t=.9)
    p.path(pyg, col)
    for i in range(9, -1, -1):
        x = 186 - i * 10.4
        w = 46 - i * 1.4
        p.path(smooth([(x + 5, 128 - w), (x - 7, 128 - w + 2, 0), (x - 7, 128 + w - 2, 0), (x + 5, 128 + w)], t=.6), shade(col, -.04 * (i % 2)), width=2)
    axis = sweep_d([(194, 128), (150, 128), (100, 128), (62, 128)], [20, 18, 15, 12], ends=(False, True))
    p.path(axis, shade(col, .14), width=2.2)
    with clipd(p, axis):
        p.stroke(" ".join("M%s,118 q-4,10 0,20" % f(186 - i * 10.4) for i in range(11)), shade(col, -.25), 1.6)
    head = smooth([(194, 80, 0), (222, 84), (244, 104), (250, 128), (244, 152), (222, 172), (194, 176, 0)], t=.9)
    p.path(head, col)
    with clipd(p, head):
        p.blob(222, 128, 22, 15, shade(col, .16), width=2.2)
        p.stroke("M214,116 q-4,12 0,24 M204,118 q-4,10 0,20", shade(col, -.2), 1.4)
    p.path(head, "none", line=outline(col))
    for side in (-1, 1):
        p.path(smooth([(214, 128 + side * 20), (206, 128 + side * 30), (196, 128 + side * 28), (204, 128 + side * 22)], t=.8), "#3a3228", width=1.4)


@sea("sea-scorpion", "Sea scorpion (eurypterid)", note="Eurypterus, extinct; seen from above, head to the right")
def sea_scorpion(p):
    # a eurypterid: a small rounded-square head shield with the eyes near its front, four pairs of short jointed walking
    # legs radiating from under it, a pair of big oar paddles from its rear corners, an abdomen of twelve overlapping
    # plates widest just behind the head, narrowing to a long tail spike
    col = "#7a6a4a"
    hx0, hx1 = 180, 228
    for side in (-1, 1):
        for i, a in enumerate((40, 18, -6, -30)):
            # four short legs, three segments each, fanning sideways from under the head, the front ones reaching forward
            x, y = 224 - i * 11, 128 + side * 16
            pts = [(x, y)]
            for L, turn in ((14, 0), (12, 12), (9, 24)):
                ang = math.radians(a + turn * (1 if a >= 0 else -1))
                x, y = x + L * math.sin(ang), y + side * L * math.cos(ang)
                pts.append((x, y))
            jleg(p, pts, 5, shade(col, -.12), width=1.8)
        # the oar paddle from the head's rear corner
        p.limb((hx0 + 4, 128 + side * 20), (156, 128 + side * 46), 8, 7, col, width=2.4)
        p.path(smooth([(160, 128 + side * 40), (136, 128 + side * 62), (110, 128 + side * 76, 0), (128, 128 + side * 54), (152, 128 + side * 46)], t=.8), shade(col, .08), width=2.4)
    p.path("M40,125 L4,128 L40,131 Z", shade(col, -.1), width=2.2)
    # the abdomen: twelve plates, back to front, each overlapping the one behind
    for i in range(11, -1, -1):
        u = i / 11
        x = lerp(184, 44, u)
        w = lerp(30, 6, u ** 1.3) if i else 30
        w = 30 * (1 - .78 * u ** 1.2) + (2 if i < 3 else 0)
        L = 13
        d = smooth([(x + 2, 128 - w), (x - L, 128 - w * .96, 0), (x - L - 2, 128), (x - L, 128 + w * .96, 0), (x + 2, 128 + w)], t=.6)
        p.path(d, shade(col, .06 * (i % 2)), width=2.2)
    head = smooth([(hx0, 106, 0), (218, 102), (232, 112), (234, 144), (218, 154), (hx0, 150, 0)], t=.8)
    p.path(head, col)
    with clipd(p, head):
        p.path(smooth([(232, 128), (218, 116), (200, 118), (200, 138), (218, 140)], t=.9), shade(col, .12), line=False)
    p.path(head, "none", line=outline(col))
    for side in (-1, 1):
        p.blob(220, 128 + side * 14, 4, 6.5, "#2a2218", rot=side * -20, line=False)
