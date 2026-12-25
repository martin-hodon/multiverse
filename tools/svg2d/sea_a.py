"""sea_a.py -- the 2D sea creatures, first batch (ammonite .. pliosaur), drawn on sealib's anatomy. Fish, whales and
marine reptiles in side view facing right, swimming in the middle of the frame (no ground shadow); things that live on
the bottom on a strip of seabed. Fins first (behind), the body, its patterns clipped to it, then the near fins and face."""
import math, random
from core import shade, outline, mix, smooth, f, poly
from producelib import stamp, circle_d, oval, sweep_d, clipd
from sealib import (G, sea, sfin, paint, whale, eel_body, tentacles, Body, tail, fin, side_fin, fish_face, under, back, bars, spots, scales, lateral, barbel, teeth,
                    flukes, flipper, arm, curl, jleg, claw, seg_body, spiral_shell, cone_shell, seabed, lerp, rays, SAND)


# ======================================================================================================================
# bony fish
# ======================================================================================================================
@sea("fish", "Fish")
def fish(p):
    # a roach: a silver pond fish, blue-green back, red eye, red-orange fins, a deeply forked tail
    sil, bk, fn = "#c8d0d4", "#5a7a78", "#e0603a"
    b = Body(232, 64, 124, 40, tm=.34, ped=.24, snout=.16, hump=.05)
    tail(p, b, "forked", 50, 42, fn)
    fin(p, b, .38, .55, 34, -1, "tri", fn)
    fin(p, b, .6, .74, 22, 1, "tri", fn)
    def pat():
        scales(p, b, shade(sil, -.2), 9)
        lateral(p, b, shade(sil, -.3), .1)
    paint(p, b, sil, "#eef2f2", .3, bk, -.3, pat)
    sfin(p, b, (178, 146), (150, 166), 14, fn)
    sfin(p, b, (138, 160), (116, 182), 14, fn)
    fish_face(p, b, .1, -.2, 6, ring="#d83a2a", mouth=.5, mouth_k=.1)


@sea("anchovy", "Anchovy")
def anchovy(p):
    # slim, a blue-green back, a broad silver stripe along the flank, the snout overhanging a mouth gaping far back
    sil, bk, fn = "#d4dce0", "#3a6a7a", "#b8c4c8"
    b = Body(238, 54, 128, 26, tm=.32, ped=.26, snout=.18, low=-.15)
    tail(p, b, "forked", 44, 34, fn)
    fin(p, b, .42, .54, 26, -1, "tri", fn)
    fin(p, b, .64, .76, 14, 1, "tri", fn)
    def pat():
        p.path(smooth([(b.x(t), b.mid(t) - 2) for t in (.15, .4, .7, 1.02)] + [(b.x(t), b.mid(t) + 8) for t in (1.02, .7, .4, .15)], t=.7), "#e8eef2", line=False)
        p.stroke(smooth([(b.x(t), b.mid(t) - 2) for t in (.15, .4, .7, 1.02)], closed=False), "#8aa0aa", 1.4)
    paint(p, b, sil, None, .3, bk, -.1, pat)
    sfin(p, b, (186, 144), (162, 156), 10, fn)
    fish_face(p, b, .08, -.15, 6.5, ring="#d8dcd8", mouth=0)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(b.nose - 4), f(b.at(0, .3)[1] + 2), f(b.nose - 20), f(b.at(0, .3)[1] + 8), f(b.x(.17)), f(b.at(.17, .1)[1])), outline("#555555"), 2.2)


@sea("barbel", "Barbel")
def barbel_(p):
    # long and round-bellied, bronze-olive, an underslung mouth with four barbels, reddish lower fins
    col, bk, pale, fn, red = "#b89a5a", "#6a6a3a", "#f0e4c4", "#a88a5a", "#c8603a"
    b = Body(234, 56, 126, 32, tm=.3, ped=.26, snout=.2, hump=.1, low=.12)
    tail(p, b, "forked", 46, 38, fn)
    fin(p, b, .36, .5, 34, -1, "tri", fn, lean=.4)
    fin(p, b, .66, .78, 20, 1, "tri", red)
    def pat():
        scales(p, b, shade(col, -.22), 9)
        lateral(p, b, shade(col, -.35), .05)
    paint(p, b, col, pale, .4, bk, -.25, pat)
    sfin(p, b, (190, 146), (164, 162), 12, red)
    sfin(p, b, (140, 156), (120, 174), 12, red)
    nx, ny = b.at(0, .5)
    for tip in [(nx + 8, ny + 16), (nx - 2, ny + 20), (nx - 14, ny + 18)]:
        barbel(p, (nx - 6, ny), tip, "#c8a878", 2.4, -.1)
    fish_face(p, b, .12, -.35, 5, ring="#c8b070", mouth=.35, mouth_k=.6)


@sea("barracuda", "Barracuda")
def barracuda(p):
    # long and pike-like, silver with dark slanting bars on the back, black spots by the tail, a jutting lower jaw
    # with fangs, two well-separated dorsal fins, a forked tail
    sil, bk, fn = "#c8d0d4", "#4a5a68", "#6a7480"
    b = Body(244, 40, 132, 22, tm=.38, ped=.32, snout=.06, low=.1)
    tail(p, b, "forked", 34, 30, fn)
    fin(p, b, .42, .5, 20, -1, "spiny", fn, n=5)
    fin(p, b, .72, .8, 14, -1, "tri", fn)
    fin(p, b, .73, .81, 12, 1, "tri", fn)
    def pat():
        bars(p, b, [lerp(.3, .85, i / 9) for i in range(10)], shade(bk, .1), 5, -1.2, -.25, slant=8)
        spots(p, b, 10, 2.4, "#2a2e34", -.2, .6, .7, .98, 4)
    paint(p, b, sil, "#eef2f4", .35, bk, -.5, pat)
    sfin(p, b, (200, 142), (180, 152), 8, fn)
    sfin(p, b, (150, 150), (134, 160), 8, fn)
    # the jaw: a long slit, the lower jaw jutting, a row of fangs
    p.stroke("M246,134 L208,136", outline(sil), 2)
    teeth(p, [(234, 135), (226, 135.5), (218, 136)], 4, True)
    fish_face(p, b, .2, -.3, 5.5, ring="#d8d0a0", mouth=0, gill_t=.3)


@sea("carp", "Carp")
def carp(p):
    # deep and humped, bronze-gold under big scales, a long dorsal fin, barbels at the small mouth, a forked tail
    col, bk, pale, fn = "#c8a04a", "#7a6a3a", "#ecdcaa", "#a07a44"
    b = Body(228, 66, 128, 46, tm=.36, ped=.2, snout=.18, hump=.18, low=.15)
    tail(p, b, "forked", 50, 44, fn)
    fin(p, b, .34, .74, 26, -1, "long", fn, lean=.3, n=10)
    fin(p, b, .7, .8, 20, 1, "tri", fn)
    def pat():
        scales(p, b, shade(col, -.22), 12, .2, .98)
        lateral(p, b, shade(col, -.35), .1)
    paint(p, b, col, pale, .45, bk, -.3, pat)
    sfin(p, b, (180, 154), (156, 174), 14, fn)
    sfin(p, b, (134, 168), (114, 188), 14, fn)
    nx, ny = b.at(0, .4)
    barbel(p, (nx - 4, ny + 2), (nx - 4, ny + 16), "#b89060", 2.6, .1)
    barbel(p, (nx - 10, ny + 4), (nx - 16, ny + 14), "#b89060", 2.2, .1)
    fish_face(p, b, .12, -.3, 5.5, ring="#e0c060", mouth=.3, mouth_k=.4)


@sea("catfish", "Wels catfish")
def catfish(p):
    # long, a huge broad flat head and wide mouth, two very long whiskers and four short chin ones, a tiny dorsal
    # fin, a very long anal fin running to the rounded tail; mottled olive-brown, the belly pale
    col, bk, pale, fn = "#6a6a4a", "#3e3e2c", "#d8d4b8", "#5a5a40"
    b = Body(238, 34, 126, 32, tm=.22, ped=.3, snout=.42, hump=-.1, belly=.1, power=.7)
    tail(p, b, "round", 26, 30, fn)
    fin(p, b, .3, .38, 18, -1, "tri", fn)
    fin(p, b, .42, 1.0, 18, 1, "long", fn, lean=.2, n=12)
    def pat():
        rr = random.Random(5)
        stamp(p, "M-5,0 C-5,-4 3,-5 5,-1 C6,3 -2,5 -5,0 Z", [b.at(rr.uniform(.05, 1), rr.uniform(-1, .3)) for _ in range(30)], shade(bk, -.1), line=False)
    paint(p, b, col, pale, .35, None, -.3, pat)
    sfin(p, b, (196, 150), (170, 168), 14, fn)
    # the wide mouth line and the whiskers
    p.stroke("M240,132 Q226,140 208,138", outline(col), 2.4)
    for pts, c, w in (([(230, 124), (248, 146), (238, 192), (206, 218), (176, 220)], "#5a5a40", 3.4), ([(226, 126), (240, 150), (222, 194), (190, 206), (164, 204)], shade("#5a5a40", -.2), 2.6)):
        d = smooth(pts, closed=False)
        p.stroke(d, outline(c), w + 2); p.stroke(d, c, w)
    for tip in [(236, 160), (224, 164), (212, 160)]:
        barbel(p, (tip[0] + 4, 142), tip, "#6a6a4a", 2.2, .05)
    fish_face(p, b, .06, -.45, 3.5, ring="#c8c080", mouth=0, gill_t=.22)


@sea("clownfish", "Clownfish")
def clownfish(p):
    # orange with three white bands edged black, the fins rounded and edged black
    org, wh, bl = "#f07a1a", "#fbfaf4", "#1a1612"
    b = Body(222, 72, 128, 50, tm=.38, ped=.36, snout=.3, hump=.05)
    tail(p, b, "round", 40, 40, org, ray=False)
    fin(p, b, .2, .5, 28, -1, "spiny", org, ray=False, n=7)
    fin(p, b, .5, .82, 34, -1, "round", org, ray=False)
    fin(p, b, .62, .84, 30, 1, "round", org, ray=False)
    def pat():
        for t, w in ((.18, 20), (.5, 26), (.93, 16)):
            bars(p, b, [t], bl, w + 8, -1.4, 1.4)
            bars(p, b, [t], wh, w, -1.4, 1.4)
    paint(p, b, org, then=pat)
    sfin(p, b, (168, 140), (146, 160), 20, org, ray=False)
    sfin(p, b, (150, 174), (136, 196), 14, org, ray=False)
    fish_face(p, b, .12, -.2, 7, ring="#f0a040", mouth=.25, mouth_k=.3, gill=False)


@sea("cod", "Atlantic cod")
def cod(p):
    # heavy, mottled brown-green with a pale curving lateral line, three dorsal and two anal fins, a chin barbel,
    # a square tail, a white belly
    col, bk, pale, fn = "#9a8a5a", "#6a6038", "#ece6d2", "#8a7a50"
    b = Body(234, 54, 126, 36, tm=.3, ped=.22, snout=.25, belly=.1)
    tail(p, b, "truncate", 34, 34, fn)
    for t0, t1, h in ((.3, .44, 26), (.5, .66, 22), (.72, .86, 20)):
        fin(p, b, t0, t1, h, -1, "round", fn, lean=.2)
    for t0, t1 in ((.5, .66), (.72, .86)):
        fin(p, b, t0, t1, 18, 1, "round", fn, lean=.2)
    def pat():
        spots(p, b, 40, 3, shade(col, -.25), -1, .2, .05, .98, 7)
        p.stroke(smooth([b.at(.22, -.2), b.at(.45, -.5), b.at(.7, -.1), b.at(1, 0)], closed=False), "#f0ead8", 3)
    paint(p, b, col, pale, .3, None, -.3, pat)
    sfin(p, b, (190, 140), (166, 156), 14, fn)
    sfin(p, b, (196, 158), (182, 176), 10, fn)
    nx, ny = b.at(.03, .5)
    barbel(p, (nx - 8, ny + 2), (nx - 12, ny + 14), "#c8b888", 2.2)
    fish_face(p, b, .1, -.3, 6, ring="#d8d0a0", mouth=.6, mouth_k=.3)


@sea("flounder", "Flounder", note="seen from above, the eyed side up, as a flatfish is known")
def flounder(p):
    # the European plaice: a flat oval, a fin fringe all round, both eyes on the upper side, brown with orange spots
    col, fn = "#8a6a44", "#7a5a3a"
    body = smooth([(214, 128), (200, 96), (160, 74), (110, 76), (70, 96), (56, 128), (70, 158), (110, 180), (160, 182), (200, 160)])
    # the fringe of fins and the tail
    p.path(smooth([(60, 122), (40, 102, 0), (22, 110), (16, 128), (22, 146), (40, 154, 0), (60, 134)], t=.7), fn)
    fringe = smooth([(208, 112), (196, 80), (156, 60), (106, 62), (66, 84), (50, 112), (50, 144), (66, 172), (106, 194), (156, 196), (196, 176), (208, 146)])
    p.path(fringe, fn)
    with clipd(p, fringe):
        rays(p, [(128, 128)] * 40, [(128 + 120 * math.cos(i * math.pi / 20), 128 + 90 * math.sin(i * math.pi / 20)) for i in range(40)], shade(fn, -.2), 1.2)
    p.path(fringe, "none", line=outline(fn))
    p.path(body, col)
    with clipd(p, body):
        spots(p, Body(214, 56, 128, 50, tm=.5, ped=.6, snout=.6), 26, 4, shade(col, -.16), -1, 1, .1, .9, 3)
        spots(p, Body(214, 56, 128, 50, tm=.5, ped=.6, snout=.6), 14, 2, shade(col, .16), -1, 1, .1, .9, 8)
        p.stroke("M200,122 Q150,116 100,126 Q80,128 62,124", shade(col, -.25), 2)
    p.path(body, "none", line=outline(col))
    side_fin(p, (186, 112), (172, 92), 12, fn)
    # the eyes on turrets close together on the upper side, the twisted mouth
    p.circle(206, 108, 6, shade(col, .1), width=2); p.eye(206, 107, 3.8, ring=None)
    p.circle(198, 96, 6, shade(col, .1), width=2); p.eye(198, 95, 3.8)
    p.stroke("M214,124 q-4,6 -10,6", outline(col), 2.2)


@sea("grayling", "Grayling")
def grayling(p):
    # slim and silver-grey, a huge sail of a dorsal fin spotted and edged red-purple, scattered small dark spots
    # on the front, a little adipose fin, a forked tail, a pointed snout
    sil, bk, fn, sail = "#b8bcc4", "#5a6070", "#8a8a94", "#7a5a7a"
    b = Body(234, 50, 140, 26, tm=.32, ped=.26, snout=.1, low=.05)
    tail(p, b, "forked", 44, 34, fn)
    d = fin(p, b, .28, .64, 50, -1, "round", sail, lean=.7, n=9)
    with clipd(p, d):
        spots(p, Body(170, 90, 100, 26, tm=.5, ped=1, snout=1), 14, 3, "#c83a4a", -1, 1, 0, 1, 2)
        p.stroke(" ".join("M%s,%s l-16,-60" % (f(x), f(140 - 26)) for x in range(196, 100, -14)), shade(sail, -.3), 1.4)
    p.path(d, "none", line=outline(sail))
    fin(p, b, .8, .86, 10, -1, "adipose", fn, ray=False)
    fin(p, b, .68, .8, 16, 1, "tri", fn)
    def pat():
        spots(p, b, 12, 2.2, "#2a2a34", -.8, .2, .15, .45, 9)
        lateral(p, b, shade(sil, -.25), -.05)
    paint(p, b, sil, "#eceef0", .35, bk, -.4, pat)
    sfin(p, b, (190, 154), (168, 166), 10, fn)
    sfin(p, b, (140, 162), (122, 178), 10, "#8a6a7a")
    fish_face(p, b, .09, -.2, 5, ring="#d0c8a0", mouth=.4, mouth_k=.2)


@sea("herring", "Herring")
def herring(p):
    # slim, a blue-green back over bright silver flanks, one dorsal fin mid-back, a deeply forked tail, the lower
    # jaw jutting a little, a big eye
    sil, bk, fn = "#dce4e8", "#2a5a78", "#a8b8c0"
    b = Body(234, 56, 128, 30, tm=.34, ped=.22, snout=.14, low=.05)
    tail(p, b, "forked", 48, 40, fn)
    fin(p, b, .4, .54, 28, -1, "tri", fn)
    fin(p, b, .74, .84, 12, 1, "tri", fn)
    def pat():
        p.path(smooth([(240, 120), (150, 104), (60, 118), (60, 200), (240, 200)], t=.6), "#c0ccd8", line=False)
        under(p, b, "#f2f6f8", .1)
        scales(p, b, "#b0c0c8", 9, .25, .98)
    paint(p, b, sil, None, .3, bk, -.35, pat)
    sfin(p, b, (186, 146), (162, 158), 10, fn)
    sfin(p, b, (140, 154), (124, 168), 9, fn)
    fish_face(p, b, .1, -.1, 7, ring="#e0e4e8", mouth=.5, mouth_k=.0)


@sea("huchen", "Huchen")
def huchen(p):
    # the Danube salmon: long and torpedo-round, coppery-red flanks, the back brown-grey, small dark X-spots,
    # a broad head with a big mouth, an adipose fin
    col, bk, pale, fn = "#c08a64", "#6a5a52", "#ecdcd0", "#8a6a5a"
    b = Body(240, 40, 128, 28, tm=.3, ped=.3, snout=.18, low=.05)
    tail(p, b, "emarginate", 38, 34, fn)
    fin(p, b, .42, .54, 24, -1, "tri", fn)
    fin(p, b, .84, .9, 9, -1, "adipose", fn, ray=False)
    fin(p, b, .74, .84, 16, 1, "tri", fn)
    def pat():
        p.path(smooth([(240, 130), (150, 122), (50, 128), (50, 156), (240, 156)], t=.6), "#c8704a", line=False, opacity=.6)
        stamp(p, "M-1.8,-1.8 L1.8,1.8 M1.8,-1.8 L-1.8,1.8", [b.at(t, k) for t, k in [(lerp(.12, .95, (i * .37) % 1), -.9 + ((i * .61) % 1) * 1.1) for i in range(24)]], "none", line="#3a2a26", width=1.4)
    paint(p, b, col, pale, .4, bk, -.4, pat)
    sfin(p, b, (194, 146), (172, 160), 10, fn)
    sfin(p, b, (138, 152), (120, 166), 9, fn)
    fish_face(p, b, .08, -.3, 4.5, ring="#d8b8a0", mouth=1.3, mouth_k=.15)


@sea("lionfish", "Lionfish")
def lionfish(p):
    # bold bands of maroon and white, as wide as each other, over head and body; tall separate banded venomous spines;
    # huge fan pectorals spreading wide behind the head, their long banded rays joined by pale membrane
    red, wh, fn = "#8a2a22", "#f6ece0", "#b8584a"
    b = Body(214, 96, 132, 30, tm=.36, ped=.36, snout=.3, hump=.12)
    # the fan pectorals: wide wings behind the head, up and down, bigger than the body
    cx, cy = 172, 140
    for a0, a1, R in ((130, 250, 112), (100, 150, 84)):
        edge = []
        for i in range(17):
            a = math.radians(lerp(a0, a1, i / 16))
            r = R * (1 if i % 2 == 0 else .86)
            pt_ = (cx + r * math.cos(a), cy + r * math.sin(a) * .9)
            edge.append((*pt_, 0) if i % 2 == 0 else pt_)
        d = smooth([(cx, cy)] + edge, t=.5)
        p.path(d, mix(red, wh, .72), width=2)
        with clipd(p, d):
            tips = [(e[0], e[1]) for e in edge[::2]]
            rays(p, [(cx, cy)] * len(tips), tips, red, 3.2)
            for k in (.3, .48, .66, .84):
                p.stroke(smooth([(cx + R * k * math.cos(math.radians(a)), cy + R * k * .9 * math.sin(math.radians(a))) for a in (a0, (a0 + a1) / 2, a1)], closed=False), wh, 4)
        p.path(d, "none", line=outline(red), width=2)
    tail(p, b, "round", 38, 34, mix(red, wh, .6))
    # the tall separate spines, banded, each with a flag of membrane
    for i in range(10):
        t = .14 + i * .066
        x, y = b.x(t), b.top(t) + 4
        tip = (x - 18 - i * 2.4, y - 78 + i * 3.4)
        p.path(smooth([(x + 3, y), (tip[0] + 7, tip[1] + 22), (*tip, 0), (x - 6, y)], t=.6), mix(red, wh, .65), width=1.6)
        seg = []
        for j in range(6):
            u0, u1 = j / 6, (j + .5) / 6
            seg.append("M%s,%s L%s,%s" % (f(lerp(x, tip[0], u0)), f(lerp(y, tip[1], u0)), f(lerp(x, tip[0], u1)), f(lerp(y, tip[1], u1))))
        p.stroke("M%s,%s L%s,%s" % (f(x), f(y), f(tip[0]), f(tip[1])), wh, 3)
        p.stroke(" ".join(seg), red, 3)
    fin(p, b, .74, .94, 26, -1, "round", mix(red, wh, .6))
    fin(p, b, .7, .9, 24, 1, "round", mix(red, wh, .6))
    def pat():
        ts = [lerp(0, 1.04, i / 8) for i in range(9)]
        bars(p, b, ts, red, 8.5, -1.5, 1.5, slant=-5)
    paint(p, b, wh, then=pat)
    ex, ey = b.at(.12, -.3)
    p.leaf((ex, ey - 6), (ex + 8, ey - 28), 8, wh, width=2)
    fish_face(p, b, .12, -.3, 6.5, ring="#c83a2a", mouth=.5, mouth_k=.3, gill=False)


@sea("loach", "Stone loach")
def loach(p):
    # a small slim bottom fish, mottled olive-brown in blotchy bars, a small underslung mouth with six barbels,
    # a rounded dorsal and an almost square tail
    col, bk, pale, fn = "#a08a5a", "#5a4a30", "#ece0c4", "#a08a64"
    b = Body(238, 44, 136, 24, tm=.25, ped=.55, snout=.36, hump=-.05, belly=-.05, low=.1)
    tail(p, b, "truncate", 30, 28, fn)
    fin(p, b, .44, .58, 22, -1, "round", fn)
    fin(p, b, .7, .8, 14, 1, "round", fn)
    def pat():
        rr = random.Random(3)
        stamp(p, "M-6,0 C-6,-6 4,-7 6,-2 C7,4 -2,6 -6,0 Z", [b.at(rr.uniform(.05, .98), rr.uniform(-1, .5)) for _ in range(26)], bk, line=False)
        spots(p, b, 20, 1.6, "#3a2e1e", -.4, .3, .4, 1, 5)
    paint(p, b, col, pale, .4, None, -.3, pat)
    sfin(p, b, (200, 152), (176, 166), 10, fn)
    sfin(p, b, (150, 156), (130, 168), 9, fn)
    nx, ny = b.at(.02, .4)
    for tip in [(nx + 10, ny + 8), (nx + 4, ny + 14), (nx - 6, ny + 14)]:
        barbel(p, (nx - 2, ny), tip, "#c8b080", 2, .1)
    fish_face(p, b, .09, -.45, 3.6, ring="#d0c090", mouth=.25, mouth_k=.6, gill_t=.2)


@sea("mackerel", "Atlantic mackerel")
def mackerel(p):
    # a torpedo, the green-blue back crossed by black wavy bars, the flanks and belly silver-white; two dorsal
    # fins spaced apart, little finlets toward the forked tail
    sil, bk, fn = "#dce4e8", "#2a7a8a", "#4a6a78"
    b = Body(238, 46, 128, 28, tm=.36, ped=.14, snout=.06)
    tail(p, b, "forked", 44, 40, fn)
    fin(p, b, .3, .42, 24, -1, "spiny", fn, n=7)
    fin(p, b, .55, .63, 16, -1, "tri", fn)
    fin(p, b, .57, .65, 14, 1, "tri", fn)
    # the finlets
    for t in (.7, .76, .82, .88):
        for side, y in ((-1, b.top(t)), (1, b.bot(t))):
            x = b.x(t)
            p.path("M%s,%s L%s,%s L%s,%s Z" % (f(x + 3), f(y), f(x - 5), f(y + side * 8), f(x - 3), f(y)), fn, width=1.6)
    def pat():
        ds = []
        for i in range(14):
            t = .2 + i * .057
            x0, y0 = b.at(t, -1.2); x1, y1 = b.at(t, -.05)
            ds.append("M%s,%s Q%s,%s %s,%s T%s,%s" % (f(x0), f(y0), f(x0 - 8), f(y0 + 8), f(x0 - 2), f((y0 + y1) / 2), f(x1 + 4), f(y1)))
        p.stroke(" ".join(ds), "#1a2a30", 3.2)
        p.stroke(smooth([b.at(t, .05) for t in (.25, .5, .75, 1)], closed=False), "#9aaab4", 1.4)
    paint(p, b, sil, "#f4f6f8", .35, bk, -.05, pat)
    sfin(p, b, (190, 144), (168, 154), 9, fn)
    fish_face(p, b, .1, -.2, 6, ring="#d8dce0", mouth=.6, mouth_k=.12)


@sea("monkfish", "Monkfish")
def monkfish(p):
    # the anglerfish: mostly head -- an enormous wide flat-topped head half its length, a huge gape with the lower jaw
    # jutting forward and up, inward-curved teeth, a fringe of skin flaps along the jaw and flanks; the body tapering fast
    # to a narrow tail; stubby arm-like pectorals; the lure on the first dorsal spine; mottled brown, a low wedge
    col, bk, fn = "#8a6a4a", "#5a4430", "#7a5a40"
    tl = smooth([(56, 128), (24, 106), (14, 128, 0), (24, 150)], t=.9)
    p.path(tl, fn)
    with clipd(p, tl):
        rays(p, [(56, 128)] * 6, [(4, 100 + i * 11) for i in range(6)], shade(fn, -.2), 1.2)
    p.path(tl, "none", line=outline(fn))
    p.path(smooth([(112, 106), (100, 86), (84, 96), (80, 116)], t=.8), fn, width=2.4)
    p.path(smooth([(104, 148), (90, 164), (72, 152), (70, 138)], t=.8), fn, width=2.4)
    body = smooth([(240, 102, 0), (214, 88), (170, 84), (132, 94), (96, 112), (58, 124, 0), (58, 134, 0), (96, 146), (140, 172), (190, 184), (232, 178), (252, 150, 0)], t=.8)
    p.path(body, col)
    with clipd(p, body):
        rr = random.Random(4)
        stamp(p, "M-6,0 C-6,-5 4,-6 6,-1 C6,4 -3,5 -6,0 Z", [(rr.uniform(60, 230), rr.uniform(88, 150)) for _ in range(30)], bk, line=False)
        p.path(smooth([(252, 160), (180, 166), (100, 144), (58, 134), (58, 200), (252, 200)], t=.6), "#c8b08c", line=False)
    p.path(body, "none", line=outline(col))
    # the huge gape: the upper jaw's edge over a dark mouth, the lower jaw jutting forward and up beyond it
    mouth = smooth([(240, 104, 0), (212, 116), (176, 128, 0), (196, 150), (226, 160), (252, 150, 0)], t=.8)
    p.path(mouth, "#3a1e1a")
    def curved(pts, up):
        s_ = -1 if up else 1
        d = " ".join("M%s,%s q%s,%s %s,%s q%s,%s %s,%s Z" % (f(x - 2.6), f(y), f(-1), f(s_ * 5), f(-4), f(s_ * 9), f(3), f(-s_ * 5), f(6.6), f(-s_ * 9)) for x, y in pts)
        p.path(d, "#f2eee4", line=outline("#b0a890"), width=1)
    curved([(234 - i * 10, 108 + i * 3.6) for i in range(5)], False)
    curved([(246 - i * 10, 152 + i * .6) for i in range(5)], True)
    # the skin fringe along the lower jaw and flanks
    stamp(p, "M-4,0 Q0,9 4,0 Z", [(232 - i * 14, 178 - i * 4.2 + (i % 2) * 2) for i in range(10)], "#a08060", line=outline(col), width=1.2)
    # the stubby arm-like pectoral
    p.limb((146, 160), (132, 184), 12, 10, shade(col, -.1))
    side_fin(p, (132, 182), (110, 196), 18, fn)
    # the lure on its spine from the head
    p.stroke("M200,86 Q210,48 240,54", outline(col), 4.4); p.stroke("M200,86 Q210,48 240,54", "#a08060", 2.2)
    p.path(smooth([(236, 48), (246, 52), (244, 62), (234, 60)], t=.9), "#e8d8a0", width=2)
    p.eye(186, 94, 4.5, ring="#c8b070")


@sea("perch", "European perch")
def perch(p):
    # olive-gold, five to seven dark bars over a humped back, a spiny first dorsal with a black spot at its rear,
    # orange-red pelvic and anal fins
    col, bk, pale, fn, red = "#a8a84a", "#4a5a2a", "#ece4b4", "#9a9450", "#e0582a"
    b = Body(230, 58, 136, 40, tm=.36, ped=.22, snout=.16, hump=.22, low=.2)
    tail(p, b, "emarginate", 42, 38, fn)
    d = fin(p, b, .24, .5, 34, -1, "spiny", fn, n=11, lean=.2)
    with clipd(p, d):
        p.circle(b.x(.47), b.top(.47) - 18, 9, "#1a1a14", line=False)
    p.path(d, "none", line=outline(fn))
    fin(p, b, .54, .72, 26, -1, "tri", fn)
    fin(p, b, .7, .8, 22, 1, "tri", red)
    def pat():
        bars(p, b, [.3, .42, .54, .64, .74, .84], "#3a4224", [10, 12, 12, 10, 9, 8], -1.4, .5, wave=3)
    paint(p, b, col, pale, .45, bk, -.4, pat)
    sfin(p, b, (180, 154), (158, 168), 12, fn)
    sfin(p, b, (162, 170), (142, 192), 12, red)
    fish_face(p, b, .11, -.2, 6, ring="#e0a83a", mouth=.6, mouth_k=.25)


@sea("pike", "Northern pike")
def pike(p):
    # long, a flat duck-bill snout, dorsal and anal fins far back by the tail; green with rows of pale bean spots
    col, bk, pale, fn = "#6a8a4a", "#3a5a2a", "#ece8c0", "#8a7a4a"
    b = Body(246, 46, 128, 26, tm=.4, ped=.36, snout=.08, low=.05, power=.6)
    tail(p, b, "forked", 38, 34, fn)
    fin(p, b, .76, .9, 24, -1, "round", fn)
    fin(p, b, .78, .92, 22, 1, "round", fn)
    def pat():
        rr = random.Random(2)
        stamp(p, "M-5,0 C-5,-3 5,-3 5,0 C5,3 -5,3 -5,0 Z", [b.at(lerp(.3, .98, (i * .29) % 1), lerp(-.8, .5, (i * .53) % 1)) for i in range(34)], "#d8d89a", line=False)
    paint(p, b, col, pale, .45, bk, -.4, pat)
    sfin(p, b, (190, 146), (168, 158), 10, fn)
    sfin(p, b, (124, 152), (106, 166), 10, fn)
    p.stroke("M248,128 Q228,134 196,136", outline(col), 2.2)
    fish_face(p, b, .2, -.45, 5, ring="#e0c040", mouth=0, gill_t=.3)


@sea("piranha", "Red-bellied piranha")
def piranha(p):
    # deep and compressed, steel-grey with silver flecks, a bright red throat and belly, a blunt head, the lower jaw
    # jutting with triangular teeth, a black band at the tail's base, an adipose fin
    col, bk, red, fn = "#8a949e", "#4a5260", "#d8382a", "#6a7078"
    b = Body(222, 70, 130, 50, tm=.36, ped=.18, snout=.36, hump=.05, low=.15)
    tail(p, b, "emarginate", 40, 38, "#3a3a40")
    fin(p, b, .42, .58, 26, -1, "tri", fn)
    fin(p, b, .76, .84, 10, -1, "adipose", fn, ray=False)
    fin(p, b, .5, .86, 22, 1, "long", red, lean=.3)
    def pat():
        under(p, b, red, .05)
        spots(p, b, 50, 1.4, "#d8e0e8", -1, .1, .1, .95, 3)
    paint(p, b, col, None, .3, bk, -.5, pat)
    sfin(p, b, (186, 150), (164, 162), 10, red)
    # the jutting jaw and its teeth
    p.path(smooth([(226, 146, 0), (200, 160), (200, 166), (228, 160)], t=.8), shade(col, -.1), width=2.4)
    teeth(p, [(222, 147), (215, 150), (208, 153)], 5, True)
    fish_face(p, b, .12, -.15, 6.5, ring="#d83a2a", mouth=0)


@sea("betta", "Siamese fighting fish")
def betta(p):
    # a small slim body under huge flowing fins: a deep blue body, the veil fins red shading to blue at the edges
    col, fn, edge = "#2a3ab0", "#c8283c", "#3a3ab8"
    b = Body(214, 104, 124, 24, tm=.35, ped=.5, snout=.3, low=-.1)
    def veil(d):
        p.path(d, fn)
        with clipd(p, d):
            p.path(d, "none", line=edge, width=14)
            rays(p, [(b.x(.8), b.mid(.8))] * 14, [(b.x(.8) - 140 * math.cos(a), b.mid(.8) + 140 * math.sin(a)) for a in (math.radians(-80 + i * 13) for i in range(14))], shade(fn, -.25), 1.4)
        p.path(d, "none", line=outline(fn))
    veil(smooth([(b.x(1) + 6, 110), (70, 50), (24, 70), (14, 128), (24, 196), (70, 214), (b.x(1) + 6, 140)], t=.85))
    veil(smooth([(176, 104, 0), (150, 70), (100, 50), (60, 60), (96, 92), (118, 108, 0)], t=.85))
    veil(smooth([(172, 144, 0), (150, 190), (110, 230), (62, 226), (80, 190), (110, 146, 0)], t=.85))
    paint(p, b, col, None, then=lambda: scales(p, b, "#6a8ae8", 6, .2, .98))
    p.leaf((176, 140), (160, 196), 8, fn, width=2)
    sfin(p, b, (180, 128), (164, 138), 9, "#9aa0e8", ray=False)
    fish_face(p, b, .12, -.15, 4.5, ring="#a83040", mouth=.3, mouth_k=-.3, gill_t=.22, mouth_col=col)


# ======================================================================================================================
# eels
# ======================================================================================================================


@sea("eel", "European eel")
def eel(p):
    # snake-long and round, dark olive above, yellowish only along the belly, a low dorsal fin from a third of the way
    # back running round the pointed tail into the anal fin, a small rounded pectoral, a pointed head, the lower jaw
    # a little longer
    col, bk, pale, fn = "#5a6236", "#3a4022", "#d8c87a", "#5a5a38"
    spine = [(244, 108), (222, 104), (196, 110), (170, 128), (146, 146), (120, 154), (94, 146), (72, 128), (50, 116), (30, 118), (14, 130)]
    eel_body(p, spine, 22, col, fn, 6, pale, bk, head_w=16, dorsal=.33, anal=.5, taper=.85, belly_k=.62)
    p.leaf((214, 114), (202, 124), 8, fn, width=2)
    p.stroke("M250,112 Q244,114 232,113", outline(col), 2)
    p.eye(234, 104, 2.8, ring="#c8b860")


@sea("moray", "Moray eel")
def moray(p):
    # long and muscular, dark brown with a net of yellow spots; a continuous high dorsal fin from just behind the head
    # to the compressed finned tail, no pectorals; the deep head raised behind the eyes, the mouth gaping on long teeth
    col, fn, sp = "#4a3a24", "#5a4a30", "#e8c84a"
    spine = [(240, 92), (214, 88), (186, 96), (160, 114), (134, 134), (106, 146), (78, 144), (52, 128), (32, 112), (14, 104)]
    def pat(d):
        rr = random.Random(6)
        pts = []
        for i in range(150):
            k = rr.uniform(0, len(spine) - 1.01)
            j = int(k); u = k - j
            x = lerp(spine[j][0], spine[j + 1][0], u); y = lerp(spine[j][1], spine[j + 1][1], u)
            pts.append((x + rr.uniform(-12, 12), y + rr.uniform(-14, 14)))
        stamp(p, circle_d(2.3), pts, sp, line=False)
        # the gaping mouth, part of the head
        p.path(smooth([(252, 88, 0), (230, 92), (212, 96), (230, 100), (252, 100, 0)], t=.7), "#6a1e1e", line=outline(col), width=2)
        p.path("M246,90 l2,6 l3,-6 Z M238,91 l2,6 l3,-6 Z M230,93 l2,5 l3,-5 Z M246,99 l2,-6 l3,6 Z M238,98 l2,-5 l3,5 Z", "#f2eee4", line=False)
    eel_body(p, spine, 30, col, fn, 10, then=pat, head_w=30, dorsal=.08, anal=.45, taper=.75)
    p.eye(226, 80, 3.6, ring="#d8c060")


# ======================================================================================================================
# sturgeons, sharks and armoured fish
# ======================================================================================================================
@sea("beluga-sturgeon", "Beluga sturgeon")
def beluga_sturgeon(p):
    # a huge sturgeon: grey back and white belly, a short pointed snout over a wide crescent mouth with flat barbels,
    # rows of bony white scutes along the back and flank, the dorsal far back, a shark-like upturned tail
    col, bk, pale, fn = "#8a949e", "#4a5664", "#eceeee", "#6a7480"
    b = Body(244, 50, 132, 30, tm=.3, ped=.22, snout=.08, low=.25, bend=-2)
    tail(p, b, "heterocercal", 48, 40, fn, up=10)
    fin(p, b, .74, .86, 22, -1, "tri", fn)
    fin(p, b, .76, .86, 16, 1, "tri", fn)
    def pat():
        under(p, b, pale, .2)
    paint(p, b, col, None, .3, bk, -.4, pat)
    scute = "M-4,1 L0,-4 L4,1 L0,3 Z"
    stamp(p, scute, [(b.x(t), b.top(t) + 1) for t in (lerp(.2, .72, i / 9) for i in range(10))], "#eceae0", line="#6a6a60", width=1.2)
    stamp(p, scute, [b.at(t, -.1) for t in (lerp(.25, .95, i / 14) for i in range(15))], "#e0e0d8", line="#6a6a60", width=1.2)
    sfin(p, b, (200, 152), (176, 166), 10, fn)
    sfin(p, b, (120, 158), (104, 170), 9, fn)
    nx, ny = b.at(.04, .8)
    for dx in (0, -6):
        barbel(p, (nx - 6 + dx, ny), (nx - 8 + dx, ny + 14), "#c8ccd0", 3, .1)
    p.stroke("M216,152 Q206,158 196,152", outline(col), 2.2)
    fish_face(p, b, .1, -.4, 3.4, ring="#c8ccd0", mouth=0, gill_t=.2)


@sea("megalodon", "Megalodon", note="restored as a giant great white-like shark")
def megalodon(p):
    # a giant shark: slate-grey back, white belly, a blunt conical snout, the jaws lined with big triangular teeth,
    # five gill slits, a tall stiff dorsal, long pectorals, a crescent tail
    col, pale = "#6a7684", "#eceeee"
    b = Body(246, 46, 124, 40, tm=.34, ped=.12, snout=.2, low=.0)
    tail(p, b, "lunate", 44, 50, col, ray=False, up=6)
    fin(p, b, .38, .54, 40, -1, "falcate", col, lean=.3)
    fin(p, b, .74, .8, 10, -1, "falcate", col)
    fin(p, b, .74, .8, 10, 1, "falcate", col)
    paint(p, b, col, pale, .1, shade(col, -.15), -.3)
    # the jaws
    p.path(smooth([(240, 134, 0), (214, 146), (194, 146), (200, 136), (230, 128)], t=.8), "#6a2a2a", width=2.2)
    teeth(p, [(232 - i * 8, 132 + i * 2.5) for i in range(4)], 7, False)
    teeth(p, [(226 - i * 8, 145) for i in range(4)], 6, True)
    p.stroke(" ".join("M%s,%s q-4,12 0,24" % (f(176 - i * 8), f(116 + i)) for i in range(5)), outline(col), 2)
    sfin(p, b, (170, 148), (128, 188), 22, col, ray=False, bend=.1)
    p.eye(222, 114, 3.8)


@sea("dunkleosteus", "Dunkleosteus", note="the armoured head plates of the fossils; the body behind them shark-like (soft parts not preserved)")
def dunkleosteus(p):
    # an armoured fish: the head and shoulders in heavy bony plates with a joint, the jaws two shearing blades
    # with fangs; the body behind them a dark grey-green shark-like trunk
    col, arm_c, pale, fn = "#5a6a66", "#9a8a6a", "#c8ccc0", "#4a5856"
    b = Body(236, 46, 128, 42, tm=.3, ped=.16, snout=.45, low=0)
    tail(p, b, "heterocercal", 40, 44, fn, ray=False, up=6)
    fin(p, b, .42, .54, 30, -1, "falcate", fn)
    paint(p, b, col, pale, .4, shade(col, -.2), -.4)
    # the armour: the head shield and the trunk shield, their plate sutures
    head = smooth([(246, 122, 0), (236, 96), (204, 84), (170, 86), (152, 108), (150, 150), (170, 166), (206, 168), (230, 152)], t=.8)
    p.path(head, arm_c)
    with clipd(p, head):
        p.stroke("M200,84 L196,126 L160,140 M196,126 L232,138 M176,88 L172,124", shade(arm_c, -.3), 2)
        p.blob(210, 108, 30, 14, shade(arm_c, .15), line=False)
    p.path(head, "none", line=outline(arm_c))
    # the shearing jaw blades (no true teeth: bony fangs)
    p.path(smooth([(244, 124, 0), (224, 132), (208, 132), (212, 140), (240, 138)], t=.8), "#3a2420", width=2)
    p.path(smooth([(250, 130, 0), (240, 140), (222, 150), (202, 150), (206, 140), (232, 138)], t=.7), shade(arm_c, -.1), width=2.4)
    p.path("M246,122 L240,132 L236,122 Z", "#f0eadc", width=1.4)
    p.path("M246,138 L242,128 L236,138 Z", "#f0eadc", width=1.4)
    sfin(p, b, (150, 150), (122, 174), 14, fn, ray=False)
    p.circle(222, 108, 7, shade(arm_c, -.1), width=2)
    p.eye(222, 108, 4.6)


# ======================================================================================================================
# whales and the manatee
# ======================================================================================================================


@sea("dolphin", "Bottlenose dolphin")
def dolphin(p):
    # grey, darker on the back and fading to a pale belly; a short tapering beak a little upturned at its tip under a
    # bulging melon, all one outline, the crease a short shade line; a tall curved dorsal fin mid-back
    col, pale = "#7a8a98", "#e2e6ea"
    up = [(0, .06), (.05, .12), (.09, .17), (.12, .42), (.17, .74), (.26, .92), (.4, 1), (.6, .78), (.82, .36), (1, .17)]
    lo = [(0, .04), (.06, .14), (.11, .26), (.2, .66), (.36, 1), (.55, .9), (.8, .4), (1, .17)]
    b = Body(248, 50, 124, 30, upper=up, lower=lo, tip=-2, n=16, bend=3)
    def pat():
        back(p, b, shade(col, -.2), -.25)
        under(p, b, mix(col, pale, .5), .0)
        under(p, b, pale, .4)
        cx, cy = b.x(.11), b.top(.11)
        p.stroke("M%s,%s q-3,5 -2,10" % (f(cx + 2), f(cy + 2)), shade(col, -.3), 1.8)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(b.x(0)), f(b.axis(0) + 1), f(b.x(.06)), f(b.axis(.06) + 3), f(b.x(.13)), f(b.axis(.13) + 2)), outline(col), 1.8)
    whale(p, b, col, then=pat, fl=48, dors=(.42, .56, 30, "falcate"), flip=((184, 146), (162, 170), 14))
    p.eye(b.x(.2), b.mid(.2) - 4, 3)


@sea("orca", "Orca")
def orca(p):
    # black above, white below: the white eye patch, the white belly swinging up the flank behind, a grey saddle,
    # a tall upright dorsal fin, big paddle flippers
    bl, wh = "#1e2228", "#f4f4f0"
    b = Body(240, 54, 128, 36, tm=.34, ped=.1, snout=.22, low=.12, hump=.05)
    def pat():
        under(p, b, wh, .45)
        p.path(smooth([(170, 154), (130, 148), (104, 136), (84, 140), (98, 166), (150, 172)], t=.8), wh, line=False)
        p.path(smooth([(208, 112), (190, 106), (176, 110), (186, 116)], t=.8), wh, line=False)
        p.path(smooth([(152, 94), (124, 92), (96, 100), (110, 108), (140, 106)], t=.8), "#a4a8b0", line=False)
        p.stroke("M238,132 Q222,136 204,134", "#4a4e56", 2)
    whale(p, b, bl, then=pat, fl=50, flH=None, dors=(.36, .5, 52, "falcate", .1), flip=((196, 150), (176, 186), 22, .05), eye=(206, 120), eye_r=3)


@sea("beluga", "Beluga whale")
def beluga(p):
    # all white, a bulging rounded melon over a short beak, no dorsal fin (a low ridge), small broad flippers
    col = "#eceee8"
    b = Body(238, 58, 130, 34, tm=.3, ped=.12, snout=.2, low=.35, hump=.2, bend=2)
    def pat():
        under(p, b, shade(col, -.06), .4)
        p.stroke("M234,146 Q222,150 210,146", "#8a8e88", 2)
        p.stroke(" ".join("M%s,%s q-6,4 -14,2" % (f(b.x(t)), f(b.top(t) + 6)) for t in (.42, .5, .58, .66)), "#c8cac4", 1.8)
    whale(p, b, col, then=pat, fl=48, flH=None, flip=((192, 156), (176, 180), 16), eye=(206, 136))


@sea("narwhal", "Narwhal")
def narwhal(p):
    # mottled grey on white, darker on the back, a round head without a beak, the long spiral tusk straight forward,
    # no dorsal fin, small upturned flippers
    col, dark = "#c8ccc8", "#4a5058"
    b = Body(206, 48, 136, 34, tm=.3, ped=.12, snout=.4, low=.1, hump=.05, bend=2)
    # the tusk: from the upper lip, long and spiralled
    tusk = sweep_d([(200, 130), (226, 116), (252, 102)], [6, 4.4, 1.4], ends=(False, True))
    tusk = "M200,128 L250,100 L252,103 L204,134 Z"
    p.path(tusk, "#ece4cc", width=2.4)
    p.stroke(" ".join("M%s,%s l3,6" % (f(206 + i * 6), f(124 - i * 3.3)) for i in range(7)), "#a89a7a", 1.4)
    def pat():
        back(p, b, "#7a8088", -.1)
        under(p, b, "#f0f0ec", .4)
        rr = random.Random(7)
        stamp(p, "M-4,0 C-4,-3 3,-3 4,0 C4,3 -3,3 -4,0 Z", [b.at(rr.uniform(.05, 1), rr.uniform(-1, .4)) for _ in range(46)], dark, line=False)
    whale(p, b, col, then=pat, fl=44, flH=None, flip=((162, 160), (146, 182), 14), eye=(184, 134), eye_r=3)


@sea("blue-whale", "Blue whale")
def blue_whale(p):
    # immensely long and slim, mottled blue-grey, a broad flat head, a tiny dorsal fin far back, pleats on the throat,
    # small slim flippers
    col, pale = "#6a8098", "#b8c8d4"
    b = Body(250, 52, 124, 24, tm=.28, ped=.1, snout=.14, low=.1, power=.8)
    def pat():
        rr = random.Random(2)
        stamp(p, "M-4,0 C-4,-2.4 3,-2.4 4,0 C4,2.4 -3,2.4 -4,0 Z", [b.at(rr.uniform(.05, 1), rr.uniform(-1, .5)) for _ in range(60)], shade(col, .25), line=False)
        p.path(smooth([(252, 132), (200, 150), (150, 150), (150, 170), (252, 170)], t=.6), pale, line=False)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(240 - i * 4), f(136 + i * 1.6), f(150 + i * 2), f(140 + i * 1.6)) for i in range(5)), shade(pale, -.25), 1.4)
        p.stroke("M250,128 Q230,132 206,130", outline(col), 2)
    whale(p, b, col, then=pat, fl=44, flH=None, dors=(.74, .79, 7, "falcate"), flip=((188, 140), (166, 160), 9), eye=(206, 124), eye_r=2.6)


@sea("humpback", "Humpback whale")
def humpback(p):
    # dark slate with a white belly, very long white-edged flippers, knobs along the head, a little humped fin,
    # grooved throat
    col, pale = "#3a3e48", "#e8e8e4"
    b = Body(244, 58, 112, 32, tm=.3, ped=.1, snout=.2, low=.1, belly=.15)
    def pat():
        under(p, b, pale, .4)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(236 - i * 2), f(128 + i * 4.6), f(150 + i * 4), f(132 + i * 5)) for i in range(4)), shade(pale, -.25), 1.6)
        stamp(p, circle_d(2.4), [(240 - i * 7, 110 - i * .6) for i in range(5)] + [(232 - i * 7, 124 - i * .2) for i in range(4)], shade(col, .2), line=False)
        p.stroke("M242,116 Q222,124 200,122", "#1a1e24", 2)
    whale(p, b, col, then=pat, fl=52, flH=None, dors=(.6, .7, 12, "round", .3))
    # the very long flipper, white below
    d = smooth([(186, 138), (160, 168), (124, 200), (112, 208, 0), (118, 194), (136, 170), (170, 136)], t=.9)
    p.path(d, "#eceae6", line=outline(col))
    with clipd(p, d):
        p.path(smooth([(170, 130), (150, 160), (114, 196), (124, 170), (160, 130)], t=.8), col, line=False)
        stamp(p, circle_d(2.6), [(162 - i * 9, 164 + i * 9) for i in range(4)], "#c8c6c0", line=False)
    p.path(d, "none", line=outline(col))
    p.eye(198, 122, 2.8)


@sea("manatee", "Manatee")
def manatee(p):
    # grey-brown and rotund, a rounded paddle tail, small flippers with nails, a square whiskery snout, a small eye
    col = "#8a8a7e"
    b = Body(236, 44, 128, 42, tm=.3, ped=.32, snout=.5, low=.15, belly=.05, power=.8)
    x, yt, yb, y = b.tail_base()
    p.path(smooth([(x + 12, y - 12), (x - 14, y - 34), (24, y - 40), (8, y - 6), (14, y + 26), (x - 16, y + 36), (x + 12, y + 14)], t=1), shade(col, -.06))
    def pat():
        under(p, b, shade(col, .14), .45)
        rr = random.Random(3)
        p.stroke(" ".join("M%s,%s q-6,3 -12,0" % (f(b.x(t)), f(b.mid(t) + kk * 20)) for t, kk in [(rr.uniform(.2, .9), rr.uniform(-1.5, 1)) for _ in range(12)]), shade(col, -.2), 1.4)
    paint(p, b, col, then=pat)
    flipper(p, (196, 152), (182, 184), 16, shade(col, -.05), bend=.1)
    stamp(p, circle_d(1.6), [(184, 180), (188, 182), (192, 182)], "#d8d0c0", line=False)
    # the snout: a fat upper lip, whisker dots
    p.blob(228, 140, 16, 13, col)
    stamp(p, circle_d(1.2), [(226 + (i % 3) * 5, 134 + (i // 3) * 4) for i in range(9)], "#3a3a34", line=False)
    p.circle(238, 130, 1.8, "#2a2a24", line=False)
    p.eye(204, 122, 2.4)


# ======================================================================================================================
# marine reptiles and the first whale
# ======================================================================================================================
@sea("ichthyosaur", "Ichthyosaur")
def ichthyosaur(p):
    # a dolphin-shaped reptile: dark above and pale below, a long narrow toothy snout, a huge eye in a bony ring, a
    # triangular dorsal fin, two pairs of flippers, a tall crescent tail
    col, pale = "#4a5664", "#d8dcd8"
    b = Body(250, 54, 122, 30, tm=.42, ped=.1, snout=.04, low=.15, power=.9)
    tail(p, b, "lunate", 44, 48, col, ray=False, up=4)
    fin(p, b, .48, .6, 22, -1, "falcate", col, ray=False)
    flipper(p, (96, 140), (80, 158), 10, shade(col, -.2))
    flipper(p, (180, 140), (160, 168), 14, shade(col, -.2))
    paint(p, b, col, pale, .2)
    p.stroke("M250,123 L204,128", outline(col), 2)
    teeth(p, [(244 - i * 7, 123.6 + i * .7) for i in range(5)], 3.5, False)
    flipper(p, (186, 142), (164, 172), 14, col)
    flipper(p, (104, 140), (88, 160), 10, col)
    p.circle(206, 116, 9, "#c8b888", width=2)
    p.eye(206, 116, 6)


@sea("mosasaurus", "Mosasaurus")
def mosasaurus(p):
    # a sea lizard: a long narrow head with lizard jaws merging into a long slender body, four small paddles, a LONG
    # tail -- half its length -- ending in a down-turned crescent fluke; dark above, pale below
    col, pale = "#4a5a58", "#dcdcd0"
    far = shade(col, -.2)
    up = [(0, .1), (.1, .32), (.2, .5), (.26, .6), (.36, 1), (.48, .95), (.6, .66), (.8, .38), (1, .26)]
    lo = [(0, .1), (.12, .32), (.22, .56), (.36, 1), (.5, .9), (.62, .6), (.8, .34), (1, .26)]
    b = Body(252, 52, 116, 24, upper=up, lower=lo, tip=0, n=18, bend=3)
    tail(p, b, "hypocercal", 44, 46, col, ray=False)
    flipper(p, (b.x(.3), 128), (b.x(.3) - 18, 150), 11, far)
    flipper(p, (b.x(.52), 130), (b.x(.52) - 16, 152), 10, far)
    paint(p, b, col, pale, .3, shade(col, -.2), -.5)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(b.x(0)), f(b.axis(0) + 1), f(b.x(.1)), f(b.axis(.1) + 3), f(b.x(.2)), f(b.axis(.2) + 2)), outline(col), 2)
    teeth(p, [(b.x(.02 + i * .03), b.axis(.02 + i * .03) + 1.5) for i in range(5)], 4, False)
    flipper(p, (b.x(.32), 132), (b.x(.32) - 16, 156), 12, col)
    flipper(p, (b.x(.54), 134), (b.x(.54) - 14, 156), 11, col)
    p.eye(b.x(.13), b.top(.13) + 5, 3, ring="#c8c090")


@sea("plesiosaurus", "Plesiosaurus")
def plesiosaurus(p):
    # a broad turtle-like barrel of a body, a long slim neck rising smoothly out of its front to a small head, four long
    # tapered wing-like flippers swept back (the front pair larger), a short tapering tail
    col, pale = "#6a6a5a", "#d8d4c0"
    far = shade(col, -.2)
    flipper(p, (78, 146), (22, 176), 15, far, bend=.22)
    flipper(p, (142, 146), (78, 192), 18, far, bend=.22)
    spine = [(14, 142), (40, 140), (70, 134), (104, 130), (136, 128), (160, 118), (180, 98), (198, 76), (214, 60), (228, 50)]
    ws = [2, 16, 36, 46, 42, 24, 15, 12, 11, 10]
    d = sweep_d(spine, ws, ends=(True, False))
    p.path(d, col)
    with clipd(p, d):
        p.path(sweep_d([(x, y + w * .38) for (x, y), w in zip(spine, ws)], [w * .45 for w in ws], ends=(True, True)), pale, line=False)
    p.path(d, "none", line=outline(col))
    head = smooth([(220, 44), (236, 40), (252, 50, 0), (238, 58), (222, 58)], t=.85)
    p.path(head, col)
    p.stroke("M252,50 L234,52", outline(col), 1.6)
    flipper(p, (86, 150), (28, 196), 17, col, bend=.22)
    flipper(p, (148, 148), (86, 212), 21, col, bend=.22)
    p.eye(234, 46, 2.4)


@sea("pliosaur", "Pliosaur")
def pliosaur(p):
    # a short-necked giant: a long crocodile-like skull a quarter of its length, merging into a short thick neck and a
    # streamlined teardrop of a body deepest at the front flippers, four big flippers, a short tail tapering to a point
    col, pale = "#5a5e5a", "#d4d4c8"
    far = shade(col, -.2)
    up = [(0, .06), (.1, .18), (.2, .3), (.27, .38), (.33, .56), (.45, .92), (.55, 1), (.75, .62), (.92, .2), (1, .05)]
    lo = [(0, .06), (.1, .2), (.22, .32), (.3, .5), (.42, .9), (.52, 1), (.72, .62), (.92, .18), (1, .05)]
    b = Body(252, 8, 124, 40, upper=up, lower=lo, tip=0, n=18)
    flipper(p, (b.x(.82), 140), (b.x(.82) - 40, 172), 15, far, bend=.18)
    flipper(p, (b.x(.52), 144), (b.x(.52) - 40, 188), 19, far, bend=.18)
    paint(p, b, col, pale, .3, shade(col, -.15), -.5)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(b.x(0)), f(b.axis(0) + 1), f(b.x(.12)), f(b.axis(.12) + 2), f(b.x(.26)), f(b.axis(.26))), outline(col), 2.4)
    teeth(p, [(b.x(.02 + i * .032), b.axis(.02 + i * .032) + 1) for i in range(7)], 5, False)
    teeth(p, [(b.x(.035 + i * .032), b.axis(.035 + i * .032) + 2) for i in range(6)], 4.5, True)
    flipper(p, (b.x(.78), 144), (b.x(.78) - 44, 184), 17, col, bend=.18)
    flipper(p, (b.x(.48), 148), (b.x(.48) - 40, 200), 21, col, bend=.18)
    p.eye(b.x(.2), b.top(.2) + 6, 3.6, ring="#c8c090")


@sea("basilosaurus", "Basilosaurus", note="the early whale: eel-long, toothed jaws, tiny hind legs")
def basilosaurus(p):
    # an early whale: eel-long and slim, a long head with toothed jaws, front flippers, tiny hind legs, small flukes
    col, pale = "#6a6a60", "#d8d4c4"
    spine = [(212, 112), (180, 114), (146, 124), (112, 136), (80, 140), (52, 134), (30, 124)]
    ws = [18, 24, 24, 22, 18, 12, 7]
    x, y = spine[-1]
    p.path(smooth([(x + 4, y - 4), (x - 10, y - 8), (12, y - 22, 0), (16, y - 6), (x - 2, y), (14, y + 6), (10, y + 18, 0), (x - 10, y + 6), (x + 4, y + 4)], t=.8), shade(col, -.2))
    d = sweep_d(spine, ws, ends=(True, False))
    p.path(d, col)
    with clipd(p, d):
        p.path(sweep_d([(sx, sy + 10) for sx, sy in spine], [w * .6 for w in ws], ends=(True, True)), pale, line=False)
    p.path(d, "none", line=outline(col))
    # the long head with its jaws
    head = smooth([(200, 104), (222, 98), (252, 108, 0), (230, 118), (200, 122)], t=.8)
    p.path(head, col)
    p.stroke("M252,109 L214,114", outline(col), 2)
    teeth(p, [(244 - i * 8, 110.5 + i * .7) for i in range(4)], 4.5, False)
    flipper(p, (190, 122), (172, 144), 11, col)
    p.limb((62, 134), (56, 144), 3, 2, shade(col, -.1), width=1.8)
    p.eye(218, 104, 2.8)


# ======================================================================================================================
# shelled cephalopods
# ======================================================================================================================


@sea("ammonite", "Ammonite")
def ammonite(p):
    # a coiled, ribbed shell, its mouth forward; the soft body with its arms and eye at the opening
    col, rib, body = "#c8a878", "#8a6a44", "#c87a6a"
    tentacles(p, 186, 168, 9, 50, body, 70, 30, 5)
    p.path(smooth([(170, 140), (200, 146), (212, 168), (196, 186), (168, 184)], t=.9), body)
    spiral_shell(p, 116, 116, 96, col, turns=4, rib_col=rib, ribs=34, k=.1, rot=40)
    p.eye(196, 160, 4, ring="#e8c8a8")


@sea("nautilus", "Nautilus")
def nautilus(p):
    # a smooth coiled shell, white with brown flame stripes over its back, the hood and many thin tentacles at the
    # mouth, a pinhole eye
    col, st, body = "#f2ece0", "#a85a2a", "#c8907a"
    tentacles(p, 190, 160, 12, 46, body, 60, 15, 3.4, 4)
    spiral_shell(p, 114, 116, 96, col, turns=2.4, stripes=st, k=.16, rot=40)
    p.path(smooth([(168, 130), (204, 128), (222, 146), (206, 172), (172, 178)], t=.9), "#8a5a3a")
    p.circle(204, 150, 5, "#2a1e1a", line=False)


@sea("orthoceras", "Orthoceras")
def orthoceras(p):
    # a long straight cone-shaped shell banded brown, its open end forward with the head, eyes and tentacles
    col, band, body = "#d8c4a0", "#9a6a44", "#c88a6a"
    tentacles(p, 196, 128, 10, 44, body, 60, 0, 4, 2)
    cone_shell(p, (190, 128), (14, 108), 42, 6, col, rings=14, bands=band)
    p.path(smooth([(184, 108), (204, 112), (214, 128), (204, 144), (184, 148)], t=.9), body)
    p.eye(200, 122, 4, ring="#e8c8a8")


# ======================================================================================================================
# soft cephalopods
# ======================================================================================================================
@sea("octopus", "Common octopus")
def octopus(p):
    # a soft bulb of a mantle swept up and back over the eyes, eight arms curling out below, suckers along them
    col, suck = "#c86a4a", "#f2c8b0"
    # the arms: out to both sides and down, curling at their tips (far ones darker)
    arms = [(165, 104, 18), (15, 104, -18), (140, 100, 22), (40, 100, -22), (115, 92, -20), (65, 92, 20), (100, 70, -26), (80, 70, 26)]
    for i, (a, L, k) in enumerate(arms):
        x0 = 128 + math.cos(math.radians(a)) * 22
        pts = curl(x0, 148, a, L, k, 9)
        arm(p, (x0, 144), pts, 16, 2, shade(col, -.15 if i < 4 and i % 2 else 0 if i < 4 else -.08), suckers=suck, sucker_side=1 if k > 0 else -1)
    mantle = smooth([(96, 150), (88, 110), (100, 60), (128, 40), (160, 52), (172, 92), (164, 140), (128, 160)], t=.9)
    p.path(mantle, col)
    with clipd(p, mantle):
        spots(p, Body(172, 88, 100, 50, tm=.5, ped=1, snout=1), 18, 3, shade(col, .2), -1, 1, 0, 1, 3)
        p.blob(116, 70, 12, 20, shade(col, .2), line=False)
    p.path(mantle, "none", line=outline(col))
    for x in (110, 148):
        p.circle(x, 130, 10, shade(col, .05), width=2.4)
        p.blob(x, 131, 6, 3.4, "#e8d890", line=False)
        p.blob(x, 131, 5, 1.6, "#1a1412", line=False)


@sea("cuttlefish", "Cuttlefish")
def cuttlefish(p):
    # a broad oval mantle fringed by a rippling fin, zebra stripes over the back, a big head with a W-shaped pupil,
    # the eight short arms and two tentacles bunched forward
    col, st, fin_c = "#b89a7a", "#4a3a2e", "#e6d8c4"
    tentacles(p, 200, 132, 8, 50, col, 44, -2, 9, 6)
    fringe = smooth([(196, 116), (150, 88), (90, 92), (36, 112), (24, 132), (36, 152), (90, 172), (150, 176), (196, 152)], t=.9)
    p.path(fringe, fin_c, width=2.4)
    with clipd(p, fringe):
        p.stroke(" ".join("M%s,%s l-3,-14" % (f(40 + i * 10), f(116 - 6 * math.sin(i))) for i in range(16)) + " " + " ".join("M%s,%s l-3,14" % (f(40 + i * 10), f(150)) for i in range(16)), shade(fin_c, -.2), 1.2)
    mantle = smooth([(200, 120), (150, 98), (90, 100), (44, 118), (38, 134), (48, 148), (90, 162), (150, 164), (204, 146)], t=.9)
    p.path(mantle, col)
    with clipd(p, mantle):
        p.stroke(" ".join("M%s,%s q-4,10 2,20 t-2,20" % (f(64 + i * 14), f(96 + abs(i - 5) * .8)) for i in range(10)), st, 4.4)
        p.path(smooth([(210, 140), (120, 142), (30, 134), (30, 180), (210, 180)], t=.6), shade(col, .3), line=False)
    p.path(mantle, "none", line=outline(col))
    head = smooth([(192, 116), (214, 112), (226, 126), (218, 144), (192, 148)], t=.9)
    p.path(head, col)
    p.circle(206, 126, 8, "#e8d8a0", width=2)
    p.path("M199,123 L203,129 L206,125 L209,129 L213,123 L211,131 L201,131 Z", "#1a1412", line=False)


# ======================================================================================================================
# jellies
# ======================================================================================================================
@sea("jellyfish", "Moon jelly", note="seen from the side, the bell up")
def jellyfish(p):
    # a moon jelly: a broad translucent saucer of a bell with a scalloped rim, four violet horseshoe gonads seen
    # through it, a fringe of fine tentacles, four frilly oral arms trailing below
    col, gon, arm_c = "#c8d4e8", "#9a70c8", "#d8c4e4"
    for x, sw in ((96, -14), (118, 8), (140, -8), (162, 14)):
        pts = [(x + sw * math.sin(i * .9) * (i / 6), 132 + i * 18) for i in range(1, 7)]
        d = sweep_d([(x, 124)] + pts, [10, 14, 14, 12, 10, 7, 3], ends=(False, True))
        p.path(d, arm_c, width=2, opacity=.9)
        p.stroke(smooth([(x, 124)] + pts, closed=False), shade(arm_c, -.25), 1.4)
    p.stroke(" ".join("M%s,%s q%s,40 %s,96" % (f(48 + i * 9.6), f(128 + abs(i - 8) * .4), f(8 * math.sin(i)), f(-6 + 12 * math.sin(i * 1.7))) for i in range(17)), "#b8c4dc", 1.2)
    bell = smooth([(42, 128, 0), (50, 94), (80, 68), (128, 58), (176, 68), (206, 94), (214, 128, 0)] + [(214 - i * 21.5 + 10.7, 134 if i % 2 == 0 else 128) for i in range(8)], t=.8)
    bell = smooth([(42, 128, 0), (50, 94), (80, 68), (128, 58), (176, 68), (206, 94), (214, 128, 0), (194, 134), (172, 128, 0), (150, 134), (128, 128, 0), (106, 134), (84, 128, 0), (62, 134)], t=.8)
    p.path(bell, col, opacity=.92)
    with clipd(p, bell):
        for x in (74, 108, 148, 182):
            p.stroke("M%s,%s a12,11 0 1 1 18,0" % (f(x - 9), f(112)), gon, 6)
        p.path(smooth([(60, 84), (100, 66), (128, 64), (112, 74), (70, 92)], t=.8), "#ffffff", line=False, opacity=.6)
    p.path(bell, "none", line=outline(col))


@sea("man-o-war", "Portuguese man o' war")
def man_o_war(p):
    # a gas-filled float, translucent blue-violet with a pink crest of a sail along the top, and long blue
    # stinging tentacles trailing far below
    flt, crest, ten = "#9ab8e8", "#d878b0", "#4a6ad0"
    rr = random.Random(4)
    for i in range(12):
        x = 92 + i * 7
        pts = [(x + 14 * math.sin(j * .8 + i), 108 + j * 22) for j in range(7)]
        p.stroke(smooth([(x, 100)] + pts, closed=False), outline(ten), 3.4)
        p.stroke(smooth([(x, 100)] + pts, closed=False), ten if i % 3 else "#8a9ae8", 2)
        stamp(p, circle_d(2.4), [pts[j] for j in range(0, 7, 2)], ten, line=False)
    # the polyps below the float
    p.path(smooth([(90, 98), (110, 118), (140, 120), (170, 110), (168, 94)], t=.9), "#5a7ad8")
    floatd = smooth([(226, 72, 0), (206, 52), (160, 40), (100, 42), (54, 54), (30, 76), (44, 100), (100, 108), (160, 104), (208, 92)], t=.9)
    crestd = smooth([(56, 56), (74, 30), (104, 20), (140, 22), (176, 30), (206, 50), (180, 56), (120, 54)], t=.9)
    p.path(crestd, crest, opacity=.95)
    with clipd(p, crestd):
        p.stroke(" ".join("M%s,56 Q%s,36 %s,18" % (f(72 + i * 18), f(78 + i * 18), f(88 + i * 18)) for i in range(8)), shade(crest, -.2), 1.6)
    p.path(crestd, "none", line=outline(crest))
    p.path(floatd, flt, opacity=.95)
    with clipd(p, floatd):
        p.path(smooth([(40, 86), (80, 80), (140, 82), (190, 76), (220, 70), (220, 120), (40, 120)], t=.6), shade(flt, -.12), line=False)
        p.path(smooth([(60, 60), (110, 50), (160, 50), (120, 60), (70, 70)], t=.8), "#ffffff", line=False, opacity=.6)
    p.path(floatd, "none", line=outline("#5a7ad8"))


@sea("coral", "Staghorn coral")
def coral(p):
    # a thicket of round antler-like branches forking up from the reef floor, pale tan-brown with lighter tips,
    # stippled with little cups; a few fish-free reef pebbles
    col, tip = "#c8a070", "#ecd8b8"
    seabed(p, col="#e6d6a8")
    segs = []
    def br(x, y, ang, L, w, d):
        a = math.radians(ang)
        ex, ey = x + L * math.cos(a), y + L * math.sin(a)
        segs.append((x, y, ex, ey, w, d))
        if d == 0: return
        for da in (-26, 24):
            br(ex, ey, ang + da + random.Random(int(x * 7 + y)).uniform(-8, 8), L * .78, w * .8, d - 1)
    for x, ang, L in [(88, -100, 40), (114, -94, 50), (144, -86, 48), (170, -80, 40), (128, -90, 34)]:
        br(x, G - 12, ang, L, 14, 3)
    by_w = {}
    for x, y, ex, ey, w, d in segs:
        by_w.setdefault(round(w), []).append("M%s,%s L%s,%s" % (f(x), f(y), f(ex), f(ey)))
    for w_, ds in sorted(by_w.items()):
        p.stroke(" ".join(ds), outline(col), w_ + 5)
    for w_, ds in sorted(by_w.items()):
        p.stroke(" ".join(ds), col, w_)
    tips = [(ex, ey) for x, y, ex, ey, w, d in segs if d == 0]
    stamp(p, circle_d(4.4), tips, tip, line=False)
    pts = []
    for x, y, ex, ey, w, d in segs:
        for u in (.3, .7):
            pts.append((lerp(x, ex, u) + (2 if d % 2 else -2), lerp(y, ey, u)))
    stamp(p, circle_d(1.5), pts, shade(col, -.25), line=False)


def crab_legs(p, cx, cy, col, n=4, span=70, low=G - 10, w=8):
    for side in (-1, 1):
        for i in range(n):
            hip = (cx + side * (40 + i * 8), cy + 6 + i * 3)
            knee = (cx + side * (span * .72 + i * 7), cy - 26 + i * 9)
            foot = (cx + side * (span * .98 + i * 3), low - (3 - i) * 3)
            jleg(p, [hip, knee, ((knee[0] + foot[0]) / 2 + side * 4, (knee[1] + foot[1]) / 2), foot], w, shade(col, -.15 if i % 2 else 0))


@sea("crab", "Edible crab", note="seen from the front, on the seabed")
def crab(p):
    # a broad oval shell with a crimped pie-crust front edge, red-brown; two big heavy rounded claws held low in front,
    # their fingers tipped black with a gap between; four pairs of jointed walking legs bent at the knee down to the
    # sand, slightly hairy, pointed; the eyes on short stalks under the front edge
    col, tipc = "#c0603a", "#1e1612"
    seabed(p)
    leg_c = shade(col, -.08)
    for side in (-1, 1):
        for i in range(4):
            hip = (128 + side * (60 + i * 5), 150 + i * 3)
            knee = (128 + side * (92 + i * 7), 112 + i * 9)
            ankle = (128 + side * (106 + i * 4), 160 + i * 8)
            foot = (128 + side * (110 + i * 2), G - 12)
            c = shade(leg_c, -.12 * (i % 2))
            jleg(p, [hip, knee, ankle, foot], 13 - i, c, width=2.4)
            p.stroke("M%s,%s l%s,-3 M%s,%s l%s,-3" % (f(ankle[0]), f(ankle[1] + 14), f(side * 5), f(ankle[0] + side * 2), f(ankle[1] + 24), f(side * 5)), outline(c), 1.2)
            p.path("M%s,%s l%s,10 l%s,-10 Z" % (f(foot[0] - 3), f(foot[1] - 8), f(3), f(3)), tipc, line=False)
    shell = smooth([(50, 148), (58, 124), (86, 108), (128, 104), (170, 108), (198, 124), (206, 148), (186, 164), (128, 170), (70, 164)], t=.9)
    p.path(shell, col)
    with clipd(p, shell):
        p.path(smooth([(40, 154), (128, 148), (216, 154), (216, 200), (40, 200)], t=.6), shade(col, -.15), line=False)
        p.path(smooth([(76, 118), (128, 110), (180, 118), (150, 118), (106, 118)], t=.8), shade(col, .15), line=False)
    p.path(shell, "none", line=outline(col))
    # the pie-crust rim along the front edge: a row of rounded lobes
    lobes = []
    for i in range(12):
        u = -1 + 2 * (i + .5) / 12
        x = 128 + u * 70
        y = 156 - (1 - u * u) * 6 + abs(u) * 4
        lobes.append("M%s,%s a7,6 0 1 1 13,0" % (f(x - 6.5), f(y)))
    p.stroke(" ".join(lobes), outline(col), 2.2)
    for side in (-1, 1):
        p.limb((128 + side * 12, 162), (128 + side * 14, 150), 4, 3.4, col, width=2)
        p.eye(128 + side * 14, 148, 3.4)
    # the claws held low in front: the arm, a swollen palm, the fixed finger below and the moving finger above with a
    # gap, black tips pointing inward
    for side in (-1, 1):
        cx, cy = 128 + side * 50, 194
        p.limb((128 + side * 58, 160), (cx + side * 10, cy - 6), 16, 14, shade(col, -.05))
        palm = smooth([(cx + side * 30, cy - 4), (cx + side * 16, cy - 22), (cx - side * 10, cy - 22), (cx - side * 24, cy - 10), (cx - side * 24, cy + 8), (cx - side * 4, cy + 20), (cx + side * 22, cy + 14)], t=.9)
        top_f = smooth([(cx - side * 20, cy - 14), (cx - side * 40, cy - 12), (cx - side * 52, cy - 2, 0), (cx - side * 38, cy - 4), (cx - side * 22, cy - 4)], t=.8)
        low_f = smooth([(cx - side * 20, cy + 4), (cx - side * 38, cy + 10), (cx - side * 52, cy + 4, 0), (cx - side * 40, cy + 14), (cx - side * 20, cy + 16)], t=.8)
        for fd in (top_f, low_f):
            p.path(fd, col, width=2.4)
            with clipd(p, fd):
                p.circle(cx - side * 52, cy + 3, 13, tipc, line=False)
            p.path(fd, "none", line=outline(col), width=2.4)
        p.path(palm, col)
        with clipd(p, palm):
            p.path(smooth([(cx - side * 30, cy + 6), (cx + side * 30, cy + 2), (cx + side * 30, cy + 30), (cx - side * 30, cy + 30)], t=.6), shade(col, -.15), line=False)
        p.path(palm, "none", line=outline(col))


@sea("hermit-crab", "Hermit crab")
def hermit_crab(p):
    # a crab living in a borrowed snail shell: the spired shell behind, the front half out of its mouth -- one claw
    # much bigger than the other, walking legs, long-stalked eyes and antennae
    col, shell = "#d86a3a", "#d8c4a0"
    seabed(p)
    # the whelk shell: a big body whorl, the spire of shrinking whorls pointing up and back, the mouth forward
    whorls = [(112, 160, 54, 46), (76, 112, 32, 27), (56, 84, 20, 17), (44, 66, 12, 10), (37, 55, 7, 6)]
    for i, (x, y, rx, ry) in reversed(list(enumerate(whorls))):
        c = shade(shell, -.06 * (i % 2))
        oval(p, x, y, rx, ry, c, rot=-40)
        p.stroke("M%s,%s a%s,%s -40 0 0 %s,%s" % (f(x - rx * .7), f(y + ry * .1), f(rx), f(ry), f(rx * 1.2), f(-ry * .6)), shade(shell, -.25), 1.8)
    p.stroke(" ".join("M%s,%s q8,10 4,24" % (f(80 + i * 12), f(130 + i * 3)) for i in range(6)), "#a8784a", 3)
    p.path(smooth([(150, 150), (174, 160), (176, 196), (156, 206), (140, 190)], t=.9), "#5a3a2a")
    for i in range(3):
        jleg(p, [(170 - i * 6, 176 + i * 4), (196 + i * 10, 168 + i * 4), (212 + i * 10, G - 10)], 8, shade(col, -.12 if i % 2 else 0))
    p.path(smooth([(160, 170), (172, 150), (192, 150), (198, 170), (180, 186)], t=.9), col)
    # the eye stalks and antennae
    for dx, c in ((0, col), (6, shade(col, -.15))):
        p.limb((186 + dx, 152), (198 + dx, 122), 4, 3, c, width=2)
        p.eye(198 + dx, 120, 3.2)
    p.stroke("M196,150 Q226,110 246,100 M200,152 Q234,124 250,128", outline(col), 1.8)
    claw(p, (190, 172), (236, 150), 24, col, 14)
    claw(p, (190, 182), (226, 192), 14, shade(col, -.1), 10)


@sea("lobster", "European lobster", note="seen from above, head to the right")
def lobster(p):
    # dark blue-black, a long cylindrical carapace with a toothed rostrum, a segmented tail ending in a fan, two big
    # unequal claws held forward, four pairs of legs, long red antennae sweeping back
    col, ant = "#2a3a5a", "#c84a2a"
    p.stroke("M222,122 Q236,70 196,50 Q160,34 120,44 M222,134 Q236,186 196,206 Q160,222 120,212", ant, 2.2)
    for side in (-1, 1):
        for i in range(4):
            jleg(p, [(170 - i * 12, 128 + side * 14), (160 - i * 14, 128 + side * 40), (150 - i * 16, 128 + side * 54)], 6, shade(col, -.1))
    for side, big in ((-1, 1.0), (1, .8)):
        jleg(p, [(196, 128 + side * 12), (204, 128 + side * 40)], 14, col)
        claw(p, (204, 128 + side * 40), (250, 128 + side * (36 + 22 * big)), 30 * big, col, 12)
    # the tail fan
    for a in (-34, -16, 0, 16, 34):
        r = math.radians(180 + a)
        p.leaf((44, 128), (44 + 34 * math.cos(r), 128 + 34 * math.sin(r)), 16, shade(col, -.08 if a else .05), width=2.4)
    seg_body(p, [(48, 128), (66, 128), (84, 128), (102, 128), (120, 128), (138, 128)], [18, 26, 30, 32, 32, 32], col)
    cara = smooth([(136, 110), (176, 106), (204, 112), (228, 128, 0), (204, 144), (176, 150), (136, 146)], t=.9)
    p.path(cara, col)
    with clipd(p, cara):
        p.stroke("M176,108 Q170,128 176,148", shade(col, .3), 2)
        stamp(p, circle_d(1.6), [(150 + i * 9, 120 + (i % 3) * 7) for i in range(8)], shade(col, .35), line=False)
    p.path(cara, "none", line=outline(col))
    p.eye(212, 120, 2.8); p.eye(212, 136, 2.8)


@sea("horseshoe-crab", "Horseshoe crab", note="seen from above, head to the right")
def horseshoe_crab(p):
    # a broad smooth dome of a head shield, a U with only a shallow concave rear edge and two short rear corners, a
    # hexagonal hind shield edged with spines, a long spike of a tail; olive-brown, two compound eyes
    col = "#8a7a4a"
    p.path("M88,124 L8,127 L8,129 L88,132 Z", shade(col, -.1), width=2.4)
    hind = smooth([(150, 92, 0), (106, 86), (80, 106, 0), (74, 128, 0), (80, 150, 0), (106, 170), (150, 164, 0)], t=.5)
    sp = []
    for i in range(6):
        u = i / 5
        x = lerp(140, 86, u)
        for side in (-1, 1):
            y = 128 + side * (lerp(38, 22, u) + 4)
            sp.append("M%s,%s l-12,%s l4,%s Z" % (f(x), f(y), f(side * 4), f(-side * 6)))
    p.path(" ".join(sp), shade(col, -.15), width=1.4)
    p.path(hind, col)
    with clipd(p, hind):
        p.stroke("M150,128 L76,128 M150,116 L80,120 M150,140 L80,136", shade(col, -.2), 1.8)
    p.path(hind, "none", line=outline(col))
    shield = smooth([(246, 128), (240, 78), (210, 42), (168, 30), (132, 40, 0), (142, 80), (148, 128), (142, 176), (132, 216, 0), (168, 226), (210, 214), (240, 178)], t=.9)
    p.path(shield, col)
    with clipd(p, shield):
        p.path(smooth([(236, 128), (222, 96), (184, 90), (158, 128), (184, 166), (222, 160)], t=.9), shade(col, .15), line=False)
        p.stroke("M236,128 L150,128 M206,64 Q182,100 186,128 Q182,156 206,192", shade(col, -.25), 2)
    p.path(shield, "none", line=outline(col))
    p.blob(196, 90, 5, 3, "#2a2a1a", rot=-30, line=False)
    p.blob(196, 166, 5, 3, "#2a2a1a", rot=30, line=False)


@sea("anomalocaris", "Anomalocaris", note="seen from above, as it is reconstructed, head to the right")
def anomalocaris(p):
    # a Cambrian hunter: a body of overlapping swimming flaps down each side, a tail fan of three blade pairs, big
    # stalked eyes on the head and two spiny grasping arms curled under the mouth
    col, flap = "#b8604a", "#d8906a"
    # the tail fan
    for side in (-1, 1):
        for i, a in enumerate((20, 40, 60)):
            r = math.radians(180 + side * a)
            p.leaf((44, 128), (44 + 40 * math.cos(r), 128 + 40 * math.sin(r)), 12, shade(col, -.1 * i), width=2.2)
    # the flaps, back to front
    for i in range(11):
        x = 52 + i * 14
        w = 30 + 14 * math.sin(i / 10 * math.pi)
        for side in (-1, 1):
            p.path(smooth([(x - 6, 128 + side * 10), (x - 14, 128 + side * (w + 6)), (x + 4, 128 + side * (w + 10)), (x + 12, 128 + side * 10)], t=.8), flap if i % 2 else shade(flap, -.08), width=2.2)
    seg_body(p, [(44, 128), (90, 128), (140, 128), (196, 128), (210, 128)], [12, 24, 28, 26, 20], col)
    # the head, stalked eyes and the spiny arms
    p.path(smooth([(196, 112), (222, 114), (232, 128), (222, 142), (196, 144)], t=.9), col)
    for side in (-1, 1):
        p.limb((214, 128 + side * 12), (222, 128 + side * 30), 5, 4, col, width=2)
        p.circle(224, 128 + side * 34, 7, "#2a1e1a", line="#1a1412", width=2)
        pts = [(230, 128 + side * 8), (246, 128 + side * 14), (252, 128 + side * 30), (240, 128 + side * 40), (232, 128 + side * 34)]
        p.stroke(smooth(pts, closed=False), outline(col), 8); p.stroke(smooth(pts, closed=False), "#e0a070", 5)
        stamp(p, "M0,0 l-5,-2 l0,4 Z", pts[1:], "#e0a070", line=outline(col), width=1)
