"""others_a.py -- the 2D "others", first batch (agama .. gnat): insects, a centipede and an earthworm, reptiles and
amphibians, drawn on buglib's anatomy. Insects, reptiles and amphibians in side view facing right on the ground;
butterflies and moths (and the dragonfly, the bedbug and the centipede) from above -- said in each one's note."""
import math
from core import shade, outline, mix, smooth, f, poly, limb_d, leaf_d, ellipse_d, rot_pts
from producelib import stamp, circle_d, oval, clipd
from buglib import (G, WHITE, GLASS, bug, painted, lerp, lp, cr_pts, open_d, Tube, tube, rings, bands, blotches, mirrored, jleg,
                    Legs, antenna, ceye, wing, seg_abdomen, elytra_d, beetle, lep, spider_leg, sprawl, lizard, snake,
                    dome_shell, frog, gills)

TOP = "seen from above, wings spread"


def coil_body(p, spine, widths, col, belly, pat=None, overs=(), k=3, chunks=10):
    """a snake's body lying in loops that cross: the whole tube, then each span in overs (s0, s1) drawn again on top
    (filled, its pattern again, only its two sides outlined). The belly shows as a pale edge on the side facing down"""
    tb = Tube(spine, widths, k=k, ends=(False, True))
    def inner(s0=0.0, s1=1.0):
        d = ""
        for i in range(chunks):
            a, b = lerp(s0, s1, i / chunks), lerp(s0, s1, (i + 1) / chunks)
            m = (a + b) / 2
            sg = 1 if tb.at(m, 1)[1] > tb.at(m, -1)[1] else -1
            d += tb.strip_d(a, min(1, b + .006), sg * .62, sg * 1.5, 2)
        p.path(d, belly, line=False)
        if pat: pat(p, tb)
    i = len(p.out)
    inner()
    body = "".join(p.out[i:]); del p.out[i:]
    p._id += 1; gid = "g%d" % p._id
    p.defs.append('<g id="%s">%s</g>' % (gid, body))
    with painted(p, tb.d, col):
        p.raw('<use href="#%s"/>' % gid)
    oc = outline(col)
    for s0, s1 in overs:
        d = tb.strip_d(s0, s1, -1, 1, 10)
        p.path(d, col, line=False)
        with clipd(p, d):
            p.raw('<use href="#%s"/>' % gid)
        p.stroke(tb.line_d(s0, s1, -1, 10) + " " + tb.line_d(s0, s1, 1, 10), oc, 3)
    return tb


def s_near(tb, pt):
    """the s along a tube nearest a point"""
    best = min(range(len(tb.S)), key=lambda i: (tb.S[i][0] - pt[0]) ** 2 + (tb.S[i][1] - pt[1]) ** 2)
    return tb.L[best] / tb.L[-1]


def wedge_head(p, back, ang, L, W, col, jowl=1.0, eye_at=(.6, -.45), eye_r=3.4, eye_col="#1a1410", pupil=False,
               nostril=(.92, -.35), tongue="#c03030", pat=None, chin=None):
    """a snake's head: a flat wedge from its back (on the neck) forward along ang (degrees), L long, W half-wide at the
    jowls; the back edge left open so it flows into the neck. pat(p, H) draws on it (clipped); H(a, b) local -> screen"""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    if vy < 0: vx, vy = -vx, -vy
    H = lambda s, t: (back[0] + ux * L * s + vx * W * t, back[1] + uy * L * s + vy * W * t)
    pts = [H(0, .72), H(.05, .9 * jowl), H(.3, .95 * jowl), H(.75, .7), H(1, .3), H(1.03, -.1), H(.9, -.6), H(.5, -.95 * jowl),
           H(.15, -1.0 * jowl), H(0, -.8)]
    d = smooth(pts)
    p.path(d, col, line=False)
    with clipd(p, d):
        if chin: p.path(smooth([H(1.1, .25), H(.5, .45), H(-.1, .5), H(-.1, 1.2), H(1.1, 1.2)]), chin, line=False)
        p.stroke(open_d([H(1.0, .18), H(.6, .36), H(.2, .45)]), outline(col), 1.8)
        if pat: pat(p, H)
    p.stroke(open_d(pts), outline(col), 3)
    ex, ey = H(*eye_at)
    p.eye(ex, ey, eye_r, iris=eye_col)
    if pupil: p.path(ellipse_d(ex, ey, .9, eye_r * .8, 0, n=8), "#000", line=False)
    p.circle(*H(*nostril), 1.4, outline(col), line=False)
    if tongue:
        tx, ty = H(1.03, .15)
        bx, by = tx + ux * 10, ty + uy * 10
        p.stroke("M%s,%s L%s,%s l%s,%s M%s,%s l%s,%s" % (f(tx), f(ty), f(bx), f(by), f(ux * 5 - vx * 4), f(uy * 5 - vy * 4),
                                                       f(bx), f(by), f(ux * 5 + vx * 4), f(uy * 5 + vy * 4)), tongue, 2)
    return H


def frond(p, base, tip, col, bow=.15, n=9, fl=7.0, w=2.6):
    """an axolotl gill stalk: a thin curved rachis lined both sides with fine filaments, like a fern frond"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    nx, ny = -(ty - by) / L, (tx - bx) / L
    mid = ((bx + tx) / 2 + nx * L * bow, (by + ty) / 2 + ny * L * bow)
    P = cr_pts([base, mid, tip], 6)
    s = ""
    for i in range(2, len(P) - 1):
        (x0, y0), (x1, y1) = P[i - 1], P[i + 1]
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy) or 1
        ox, oy = -dy / l, dx / l
        r = fl * (1 - .5 * i / len(P))
        x, y = P[i]
        for sg in (-1, 1):
            s += "M%s,%s l%s,%s " % (f(x), f(y), f(sg * ox * r + dx / l * r * .5), f(sg * oy * r + dy / l * r * .5))
    p.stroke(s, col, 1.6)
    p.stroke(open_d([base, mid, tip]), col, w)


# ======================================================================================================================
# reptiles
# ======================================================================================================================
@bug("agama", "Rainbow agama")
def agama(p):
    # the male: an indigo-blue body and legs, the head and neck flame orange, the tail pale at the root, orange in the
    # middle, dark at the tip; head held up on straight front legs
    blue, org = "#3a46a6", "#ec6a22"
    def pat(p, tb):
        p.path(tb.band_d(0, .19, -1.4, 1.4), org, line=False)
        p.path(tb.band_d(.19, .23, -1.4, 1.4), mix(org, blue, .5), line=False)
        p.path(tb.band_d(.46, .6, -1.4, 1.4), "#c8d2e8", line=False)
        p.path(tb.band_d(.6, .82, -1.4, 1.4), "#e88a3a", line=False)
        p.path(tb.band_d(.82, 1, -1.4, 1.4), "#3a3030", line=False)
        p.path(tb.strip_d(.0, .2, .3, 1.5), "#f0a060", line=False)
    legs = [((182, 160), (174, 186), (190, 226), 1), ((104, 172), (124, 194), (100, 226), -1)]
    lizard(p, snout=(244, 112), head_len=40, head_h=20, neck=(196, 134), trunk=((168, 148), (124, 160)),
           vent=(92, 170), tail=((60, 186), (34, 204), (20, 222), (40, 230)), body_w=19, neck_w=13, tail_w=10, col=blue,
           leg="#3e4aa8", legs=legs, pat=pat, eye_r=3.6, eye_ring="#e88a3a", crest=(.17, .3, 6, 5), crest_col=org, legw=11, dy=12)


@bug("anaconda", "Green anaconda")
def anaconda(p):
    # massive and olive green lying in heavy loops that cross: big black oval blotches down the back, black spots
    # ringed orange along the flanks; thickest at mid-body, a narrow neck and a short pointed tail; a flat wedge of a
    # head with the eyes and nostrils on top and an orange-and-black stripe behind each eye
    ol, bel = "#6a7836", "#d6cc7c"
    p.shadow(128, 236, y=226, h=12)
    spine = [(212, 150), (198, 168), (184, 194), (160, 212), (118, 220), (70, 218), (36, 206), (28, 186), (52, 170), (104, 164),
             (156, 168), (202, 180), (230, 196), (236, 214), (220, 226), (196, 230)]
    ws = [8, 10, 14, 18, 21, 22, 22, 22, 22, 21, 19, 16, 12, 8, 4, 0]
    def pat(p, tb):
        for i in range(15):
            s = .05 + i * .062
            oval(p, *tb.at(s, .15 if i % 2 else -.15), 9, 6.5, "#1c200e", rot=round(tb.ang(s)), line=False)
        for i in range(11):
            for kk in (-.68, .68):
                x, y = tb.at(.08 + i * .08 + (.04 if kk > 0 else 0), kk)
                p.circle(x, y, 3.6, "#1c200e", line="#e0902a", width=2.2)
    tb = Tube(spine, ws, k=3)
    s_cross = s_near(tb, (200, 190))
    coil_body(p, spine, ws, ol, bel, pat, overs=[(0, .2)])
    def hpat(p, H):
        p.path(smooth([H(.55, -.5), H(-.1, -.35), H(-.1, -.1), H(.5, -.25)]), "#e0902a", line=False)
        p.stroke(open_d([H(.6, -.62), H(.2, -.55), H(-.1, -.45)]), "#1c200e", 2.4)
        stamp(p, circle_d(2.4), [H(.3, .1), H(.1, -.05)], "#1c200e")
    wedge_head(p, (208, 152), -28, 36, 12, ol, eye_at=(.62, -.72), eye_r=3.2, nostril=(.94, -.5), pat=hpat, chin=bel)


@bug("anole", "Green anole")
def anole(p):
    # slim and leaf green, a long pointed head, the pink-red dewlap fanned out under the throat, long slender toes with
    # pads, a whip of a tail
    gr = "#4ea83a"
    legs = [((184, 160), (176, 184), (194, 224), 1), ((112, 166), (132, 186), (106, 224), -1)]
    tb = lizard(p, snout=(246, 134), head_len=46, head_h=16, neck=(194, 150), trunk=((170, 156), (130, 160)), vent=(102, 166),
                tail=((70, 180), (40, 196), (16, 214), (12, 230)), body_w=14, neck_w=10, tail_w=8, col=gr, belly="#b8e08a",
                belly_k=.5, legs=legs, legw=9, toes=5, pads=True, eye_r=3.6, eye_ring="#8ac85a", snout_w=3.5, dy=16)
    # the dewlap: a fan of pink skin hanging from the throat
    a, b = tb.at(.04, .85), tb.at(.13, .9)
    d = smooth([a, (a[0] - 2, a[1] + 14), (lerp(a[0], b[0], .5), a[1] + 34), (b[0] - 4, b[1] + 20), b])
    with painted(p, d, "#e8406a"):
        p.stroke("".join("M%s,%s l%s,%s " % (f(lerp(a[0], b[0], .5)), f(a[1] + 2), f(-14 + i * 7), f(30)) for i in range(5)), "#c02a50", 1.6)


@bug("boa", "Boa constrictor")
def boa(p):
    # tan-grey lying in a heavy S with the body crossing itself: dark saddle blotches with pale centres down the
    # back, turning red-brown and widely spaced toward the short tail; an arrow-shaped head clearly wider than the
    # neck, a dark stripe down its middle and another through the eye
    tan, sad, red = "#bcaa84", "#5a4030", "#8a3020"
    p.shadow(128, 236, y=226, h=12)
    spine = [(190, 140), (176, 158), (156, 180), (124, 196), (86, 202), (50, 194), (30, 174), (44, 154), (86, 148), (134, 158),
             (172, 182), (194, 210), (172, 228), (124, 230), (78, 226), (48, 220)]
    ws = [7, 9, 12, 15, 17, 18, 18, 18, 18, 17, 16, 14, 11, 7, 3, 0]
    def pat(p, tb):
        for i in range(14):
            s = .05 + i * .066
            c = red if s > .66 else sad
            w = tb.w(s)
            x, y = tb.at(s, 0)
            oval(p, x, y, 11, w * .9, c, rot=round(tb.ang(s)), line=False)
            oval(p, x, y, 2.4, w * .22, "#e8dcb8", rot=round(tb.ang(s)), line=False)
    tb = Tube(spine, ws, k=3)
    s0 = s_near(tb, (180, 196))
    coil_body(p, spine, ws, tan, "#ece2c8", pat, overs=[(s0 - .09, s0 + .08)])
    def hpat(p, H):
        p.stroke(open_d([H(1.0, -.2), H(.5, -.1), H(-.1, 0)]), sad, 3)
        p.stroke(open_d([H(.9, -.55), H(.55, -.6), H(.1, -.75)]), sad, 3)
    wedge_head(p, (186, 144), -40, 38, 13, tan, jowl=1.3, eye_at=(.6, -.45), eye_r=3.4, eye_col="#b89a6a", pupil=True,
               pat=hpat, chin="#ece2c8")


@bug("cobra", "Indian cobra", note="reared with the hood spread, seen from behind so the spectacle mark shows; the head in profile")
def cobra(p):
    # reared up with a broad flaring hood, its back to us: the spectacle mark in the hood's upper half -- two large
    # pale rings with dark centres joined by a thick curved bridge like eyeglass frames; faint scale rows; the head in
    # profile on top; the body in stacked coils on the ground, a thin tail tip poking out
    br, bel, dk = "#8a6538", "#e6d6aa", "#22160c"
    p.shadow(128, 220, y=228, h=12)
    def coil(cx, cy, rx, ry, w):
        outer = ellipse_d(cx, cy, rx + w, ry + w * .55)
        with painted(p, outer, br):
            p.path(ellipse_d(cx, cy + w * .5, rx + w, ry + w * .25), bel, line=False)
            p.path(ellipse_d(cx, cy + w * .2, rx + w * .9, ry + w * .2), br, line=False)
            p.path(ellipse_d(cx, cy - 2, rx - w * .2, ry - w * .45), shade(br, -.4), line=False)
            stamp(p, ellipse_d(0, 0, 4, 2.5, 0, n=8), [(cx + rx * math.cos(t) * .95, cy + ry * math.sin(t) * .95 + w * .3)
                                                       for t in [i * .45 + .2 for i in range(14)]], shade(br, -.3))
    coil(124, 214, 84, 10, 14)
    # the tail tip poking out at the front right
    tl = Tube([(184, 222), (212, 228), (238, 226)], [8, 5, 0], k=3, ends=(False, True))
    p.path(tl.d, br)
    coil(124, 200, 62, 8, 13)
    # the neck rising from the top coil to the hood
    neck = Tube([(126, 204), (122, 178), (124, 150)], [19, 18, 18], k=3, ends=(False, False))
    with painted(p, neck.d, br):
        p.path(neck.strip_d(0, 1, .4, 1.4), shade(br, -.15), line=False)
    # the hood: flaring to ~2.5 times the neck, its top flowing up into the back of the head
    hood = smooth([(118, 30), (150, 36), (174, 58), (188, 90), (184, 118), (162, 146), (144, 168), (108, 168), (90, 146),
                   (68, 118), (64, 88), (82, 52)])
    with painted(p, hood, br):
        p.path(smooth([(70, 120), (184, 116), (196, 170), (60, 170)]), shade(br, -.12), line=False)
        p.stroke("".join("M%s,46 Q%s,110 %s,166 " % (f(x), f(x + (x - 126) * .15), f(126 + (x - 126) * .45)) for x in (84, 100, 152, 168)),
                 shade(br, -.2), 1.6)
        # the spectacle
        # a pale line pattern: two loops joined by a curved bridge, the hood's own colour inside
        lines = (open_d([(112, 84), (126, 74), (140, 84)]) + " " + ellipse_d(98, 90, 14, 15, 0, n=14) + " "
                 + ellipse_d(154, 90, 14, 15, 0, n=14))
        p.stroke(lines, shade(br, -.4), 9)
        p.stroke(lines, bel, 4.5)
        p.circle(101, 94, 2.6, shade(br, -.4), line=False)
        p.circle(157, 94, 2.6, shade(br, -.4), line=False)
    # the head on top, in profile facing right, flowing back into the hood's top
    hd = smooth([(110, 46), (118, 30), (146, 20), (182, 24), (206, 36, 0), (198, 48), (166, 54), (140, 56)])
    p.path(hd, br, line=False)
    p.stroke(open_d([(146, 20), (182, 24), (206, 36), (198, 48), (166, 54)]), outline(br), 3)
    p.stroke(open_d([(204, 40), (180, 44), (160, 44)]), outline(br), 1.8)
    p.eye(168, 31, 4, iris="#1a120a")
    p.circle(198, 32, 1.5, outline(br), line=False)
    p.stroke("M206,41 l10,2 l5,-4 M216,43 l5,4", "#b02a2a", 2)


@bug("crocodile", "Nile crocodile")
def crocodile(p):
    with p.group("translate(0 6)"): _crocodile(p)


def _crocodile(p):
    # low and long, olive-bronze with dark cross bands; a broad snout with the jaw line kinked and the teeth showing
    # outside it; eyes and nostrils high; the back armoured with rows of keeled scutes; a tall double-crested tail
    ol, bel = "#6a6c3a", "#d8cc98"
    legs = [((182, 182), (170, 200), (190, 226), 1), ((96, 186), (118, 202), (92, 226), -1)]
    def pat(p, tb):
        for i in range(9):
            s = .22 + i * .085
            p.path(tb.band_d(s, s + .03, -1.4, .3), shade(ol, -.3), line=False)
        x0, y0 = tb.at(0, .25)
        x1, y1 = tb.at(.16, .3)
        p.stroke(open_d([(x0 - 4, y0 + 1), (lerp(x0, x1, .5), y0 + 1), (x1, y1)]), outline(ol), 2)
        stamp(p, "M-3,0 l3,6 l3,-6Z", [(x0 - 8 - i * 7, y0 + 1) for i in range(9)], "#f4ecd0", line="#5a5030", width=1)
        stamp(p, "M-3,0 l3,-6 l3,6Z", [(x0 - 12 - i * 7, y0 + 1) for i in range(8)], "#f4ecd0", line="#5a5030", width=1)
    tb = lizard(p, snout=(248, 176), head_len=70, head_h=20, neck=(170, 174), trunk=((150, 168), (100, 170)), vent=(76, 180),
                tail=((48, 186), (24, 196), (8, 210)), body_w=20, neck_w=16, tail_w=13, col=ol, belly=bel, belly_k=.5,
                legs=legs, legw=12, pat=pat, mouth=False, eye=(196, 160), eye_r=3.4, eye_col="#a88a30", snout_w=6, jowl=.95,
                crest=(.24, .97, 6, 22), crest_col=shade(ol, -.15))
    # the eye's bump and the nostril's knob
    p.path(smooth([(188, 164), (192, 152), (204, 152), (208, 164)]), ol)
    p.eye(198, 158, 3.2, iris="#a88a30")
    p.path("M195,158 l0,0", "none")
    p.circle(240, 166, 4, ol, line=outline(ol), width=2)


@bug("gharial", "Gharial", note="the old male's ghara knob on the snout tip")
def gharial(p):
    with p.group("translate(0 6)"): _gharial(p)


def _gharial(p):
    # olive-grey, the snout very long and pencil-thin with rows of small interlocking teeth, the old male's bulbous
    # ghara on its tip; eyes high on a broad skull; scutes along the back; a deep tail
    ol, bel = "#7a7c62", "#dcd6b0"
    legs = [((166, 184), (156, 202), (174, 226), 1), ((86, 188), (106, 204), (82, 226), -1)]
    def pat(p, tb):
        for i in range(8):
            s = .3 + i * .08
            p.path(tb.band_d(s, s + .026, -1.4, .2), shade(ol, -.28), line=False)
    tb = lizard(p, snout=(204, 180), head_len=30, head_h=20, neck=(162, 178), trunk=((140, 172), (94, 174)), vent=(70, 182),
                tail=((44, 188), (22, 198), (8, 212)), body_w=19, neck_w=16, tail_w=13, col=ol, belly=bel, belly_k=.5,
                legs=legs, legw=11, pat=pat, mouth=False, eye=(190, 166), eye_r=3.2, eye_col="#a89a50", snout_w=12,
                crest=(.18, .97, 6, 20), crest_col=shade(ol, -.15), nostril=False)
    # the long thin snout and its knob
    sn = smooth([(190, 170), (238, 175), (238, 186), (190, 190)], t=.3)
    p.path(sn, ol)
    p.stroke("M206,181 L236,181", outline(ol), 1.6)
    p.stroke("".join("M%s,181 l1,%s " % (f(208 + i * 5), "3" if i % 2 else "-3") for i in range(6)), "#f4ecd0", 1.8)
    p.blob(240, 176, 10, 9, shade(ol, -.08))
    p.circle(242, 172, 2, outline(ol), line=False)
    p.path(smooth([(182, 168), (186, 156), (198, 156), (200, 168)]), ol)
    p.eye(191, 162, 3, iris="#a89a50")


@bug("gecko", "Moorish gecko")
def gecko(p):
    # grey-brown and rough with rows of knobbly tubercles, faint dark bands, a big flat triangular head, huge lidless
    # eyes, the toes broad with adhesive pads
    gr, band = "#9e947e", "#5e564a"
    legs = [((176, 164), (166, 186), (186, 224), 1), ((104, 170), (126, 190), (96, 224), -1)]
    def pat(p, tb):
        for i in range(8):
            s = .24 + i * .085
            p.path(tb.band_d(s, s + .035, -1.4, .5), band, line=False, opacity=.6)
        pts = [tb.at(.2 + i * .03, -.55 + (i % 3) * .3) for i in range(24)]
        stamp(p, circle_d(2.2), pts, "#d6ceb8", line=outline(gr), width=1)
    lizard(p, snout=(244, 140), head_len=44, head_h=22, neck=(190, 150), trunk=((166, 154), (126, 158)), vent=(98, 166),
           tail=((70, 178), (44, 192), (22, 210), (14, 226)), body_w=17, neck_w=13, tail_w=11, col=gr, belly="#e4dccb",
           belly_k=.55, legs=legs, legw=10, toes=5, pads=True, pat=pat, eye=(222, 132), eye_r=6.5, eye_col="#6a6248",
           eye_ring=shade(gr, .2), snout_w=5, jowl=1.12, dy=24)
    p.path(ellipse_d(223, 156, 1.3, 5.2, 0, n=8), "#141010", line=False)


@bug("gila-monster", "Gila monster")
def gila(p):
    # heavy and low, beaded black skin blotched and banded pink-orange, a blunt black head, a fat sausage of a tail
    # banded black and pink, short strong legs
    blk, pink = "#2a2220", "#e8866a"
    legs = [((180, 176), (170, 198), (190, 226), 1), ((96, 182), (118, 200), (90, 226), -1)]
    def pat(p, tb):
        blotches(p, tb, [(.24, -.4, 10, 7), (.3, .2, 8, 6), (.37, -.5, 11, 6), (.43, .1, 9, 7), (.49, -.35, 10, 8),
                         (.55, .3, 7, 5)], pink)
        for i in range(4):
            s = .64 + i * .085
            p.path(tb.band_d(s, s + .042, -1.4, 1.4), pink, line=False)
        pts = [tb.at(.18 + i * .022, -.8 + (i * 7 % 10) / 5.5) for i in range(36)]
        stamp(p, circle_d(1.3), pts, shade(blk, .25))
    lizard(p, snout=(240, 168), head_len=40, head_h=22, neck=(194, 166), trunk=((168, 162), (122, 164)), vent=(92, 176),
           tail=((62, 186), (36, 198), (16, 212)), body_w=23, neck_w=19, tail_w=17, col=blk, belly=None, legs=legs,
           leg="#3a2e2a", legw=14, pat=pat, eye_r=3, eye_col="#141010", snout_w=10, jowl=1.0, dy=16)


@bug("giant-tortoise", "Galápagos giant tortoise")
def giant_tortoise(p):
    # a huge smooth high dome in one arch from back to front, its front edge flared up over the neck (a hint of the
    # saddleback), scutes with concentric growth rings, a scalloped marginal rim; thick scaly elephant legs, the front
    # one bent at the elbow, stubby claws; a long wrinkled neck and a blunt head
    sh, sk = "#5e5644", "#857e6a"
    p.shadow(122, 224, h=10)
    far = shade(sk, -.25)
    p.path(limb_d((58, 178), (54, 222), 30, 28, end=False), far)
    p.path(Tube([(168, 172), (186, 196), (176, 224)], [14, 13, 13], k=3).d, far)
    # the long neck from under the flared front, wrinkled; the blunt head
    nk = Tube([(176, 168), (202, 146), (220, 120), (230, 104)], [15, 13, 11, 10], k=3, ends=(False, False))
    with painted(p, nk.d, sk):
        p.path(nk.strip_d(0, 1, .4, 1.4), shade(sk, -.12), line=False)
        rings(p, nk, [.2, .32, .44, .56, .68], shade(sk, -.25), 1.6, .8)
    hd = smooth([(220, 104), (226, 88), (242, 86), (252, 98), (250, 112), (236, 118), (222, 116)])
    p.path(hd, sk)
    p.stroke(open_d([(251, 104), (240, 108), (228, 106)]), outline(sk), 2)
    p.eye(236, 95, 3.2, iris="#1e1a14")
    p.circle(249, 95, 1.3, outline(sk), line=False)
    # the shell
    d = smooth([(20, 184), (24, 140), (46, 96), (90, 64), (140, 60), (180, 78), (204, 112), (214, 146, 0), (200, 152), (184, 170),
                (120, 182), (60, 186)])
    with painted(p, d, sh):
        p.path(smooth([(10, 150), (120, 160), (224, 132), (224, 200), (10, 200)]), shade(sh, -.12), line=False)
        def scute(cx, cy, rx, ry):
            for k, w in ((1, 2.6), (.66, 1.4), (.36, 1.4)):
                pts = [(cx + rx * k * math.cos(math.radians(a)), cy + ry * k * math.sin(math.radians(a)), 0) for a in range(0, 360, 60)]
                p.path(smooth(pts, t=.5), "none", line=shade(sh, -.32 if k == 1 else -.18), width=w)
        for cx, cy in ((74, 92), (118, 76), (162, 90)):
            scute(cx, cy, 22, 14)
        for cx, cy in ((44, 140), (90, 126), (136, 124), (180, 134)):
            scute(cx, cy, 24, 20)
        # the marginal rim: a band of plates, its lower edge scalloped
        rim = open_d([(20, 168), (80, 172), (140, 166), (192, 152), (212, 140)])
        p.stroke(rim, shade(sh, -.3), 2.4)
        p.stroke("".join("M%s,%s l0,14 " % (f(30 + i * 20), f(170 - max(0, i - 5) * 3)) for i in range(9)), shade(sh, -.3), 2)
    stamp(p, "M-10,0 a10,6 0 0 0 20,0", [(30 + i * 20, 184 - max(0, i - 5) * 3) for i in range(8)], sh, line=outline(sh), width=2.2)
    # near legs: thick and scaly; the hind a column, the front bent at the elbow; stubby pale claws
    def scales(pts):
        stamp(p, ellipse_d(0, 0, 3.4, 2.4, 0, n=8), pts, shade(sk, .12), line=shade(sk, -.2), width=1)
    hl = smooth([(48, 176), (82, 176), (84, 230), (44, 230)], t=.4)
    with painted(p, hl, sk):
        scales([(52 + (j % 2) * 8 + i * 12, 190 + j * 10) for i in range(3) for j in range(4)])
    fl = Tube([(176, 174), (204, 200), (196, 226)], [17, 15, 16], k=3, ends=(False, False))
    with painted(p, fl.d, sk):
        scales([fl.at(s, kk) for s in (.2, .4, .6, .8) for kk in (-.4, .4)])
    for x, y in ((50, 230), (60, 231), (70, 231), (188, 231), (198, 231), (208, 230)):
        p.path(smooth([(x - 3, y - 3), (x + 4, y - 3), (x + 5, y + 1, 0), (x - 3, y + 1)], t=.5), "#d8d0b8", width=1.4)


# ======================================================================================================================
# amphibians
# ======================================================================================================================
@bug("frog", "Common frog")
def frog_(p):
    # olive-brown, dark blotches, the dark mask from the snout through the eye to the eardrum, ridges along the back,
    # the hind legs barred dark, the pupil a horizontal bar, the throat pale
    col = "#7c8444"
    def pat(p, bd, T):
        for x, y, r in ((150, 118, 7), (120, 134, 6), (96, 156, 8), (170, 132, 5), (76, 186, 6)):
            p.blob(*T(x, y), r, r * .75, "#3e3a1e", line=False)
    def legpat(p, T):
        for i in range(4):
            x = 72 + i * 22
            p.path(poly([T(x, 150), T(x + 10, 150), T(x + 4, 220), T(x - 6, 220)]), "#3e3a1e", line=False)
    frog(p, col, "#e6dcb4", pat=pat, legpat=legpat, mask="#4e3e22", tymp="#5c4628", ridge=shade(col, .25), eye_col="#c89a3a")


@bug("fire-salamander", "Fire salamander")
def fire_salamander(p):
    # glossy black with bold yellow blotches and lines along the back and head, the parotoid glands bulging behind the
    # big black eyes, a blunt round head, stout limbs with yellow spots, a round tail
    blk, yel = "#1e1c1c", "#f4c418"
    legs = [((176, 172), (166, 194), (186, 226), 1), ((96, 178), (118, 196), (90, 226), -1)]
    def pat(p, tb):
        blotches(p, tb, [(.03, -.4, 7, 5), (.1, -.55, 9, 6), (.18, -.6, 8, 6), (.26, -.5, 12, 6), (.36, -.6, 10, 6),
                         (.46, -.45, 13, 6), (.56, -.55, 8, 5), (.66, -.5, 10, 5), (.76, -.4, 8, 4), (.86, -.3, 6, 4),
                         (.3, .35, 6, 4), (.5, .4, 5, 4)], yel)
    tb = lizard(p, snout=(240, 164), head_len=36, head_h=21, neck=(196, 168), trunk=((168, 166), (122, 168)), vent=(94, 178),
                tail=((64, 188), (36, 196), (12, 204)), body_w=19, neck_w=17, tail_w=12, col=blk, legs=legs, leg=blk,
                legw=13, toes=4, pat=pat, eye=(222, 156), eye_r=5.5, eye_col="#0a0a0a", snout_w=11, jowl=1.05, nostril=True, dy=14)
    # parotoid gland: a yellow swelling behind the eye
    p.blob(200, 168, 10, 6, yel, rot=-8)
    for (hip, elbow, foot, td) in legs:
        p.circle(hip[0] + (elbow[0] - hip[0]) * .5, hip[1] + 14 + (elbow[1] + 8 - hip[1] - 14) * .5, 3.6, yel, line=False)


@bug("axolotl", "Axolotl", note="the pink (leucistic) form")
def axolotl(p):
    # pale pink, a broad flat rounded head with a smile, tiny dark eyes; three feathery red gill stalks a side fanning up
    # and back from behind the head, each a thin rachis fringed with fine filaments; a fin from the back to the tail
    # tip; sturdy limbs with spread fingers
    pk, gl = "#f2b4b4", "#d8485a"
    legs = [((168, 196), (160, 210), (178, 228), 1), ((96, 198), (112, 212), (88, 228), -1)]
    fin = smooth([(156, 176), (120, 166), (70, 170), (30, 176), (6, 190), (22, 204), (64, 202), (110, 196), (156, 192)])
    p.path(fin, shade(pk, .35), line=shade(pk, -.3), width=2.4)
    far = shade(gl, -.25)
    for tip in ((172, 132), (196, 124), (214, 136)):
        frond(p, (198, 172), tip, far, -.1, fl=5.5)
    lizard(p, snout=(232, 190), head_len=40, head_h=18, neck=(188, 192), trunk=((162, 188), (118, 190)), vent=(92, 196),
           tail=((62, 198), (34, 198), (10, 194)), body_w=15, neck_w=15, tail_w=10, col=pk, belly="#f8dcd4", belly_k=.5,
           legs=legs, legw=11, toes=4, snout_w=10, mouth=False, eye=(0, 0), eye_r=.1, nostril=False)
    hd = smooth([(184, 176), (204, 166), (228, 168), (246, 182), (244, 198), (224, 206), (196, 206), (182, 194)])
    with painted(p, hd, pk):
        p.path(smooth([(180, 200), (250, 196), (250, 220), (180, 220)]), "#f8dcd4", line=False)
    p.stroke(open_d([(244, 192), (230, 198), (212, 194)]), outline(pk), 2.4)
    p.eye(226, 180, 3.4, iris="#3a1418")
    p.circle(242, 184, 1.4, outline(pk), line=False)
    for base, tip in (((196, 184), (142, 166)), ((198, 180), (152, 132)), ((202, 176), (180, 118))):
        frond(p, base, tip, gl, -.12, fl=6.5)


@bug("chameleon", "Veiled chameleon", note="on a branch")
def chameleon(p):
    # tall and flattened, the back arched with a serrated crest; a towering helmet (casque) on the head; a turret eye;
    # bright green banded yellow and turquoise; mitten feet gripping the branch; the tail curled in a coil
    gr, yel, tq = "#4ea83e", "#e8c63a", "#4ab0a0"
    brn = "#7a5a3a"
    p.path(limb_d((4, 206), (252, 194), 14, 11), brn)
    p.stroke("M40,204 q20,-4 40,-2 M150,198 q20,-3 40,-2", shade(brn, -.25), 1.6)
    far = shade(gr, -.3)
    p.path(Tube([(170, 166), (190, 178), (190, 196)], [6, 5, 4], k=3).d, far, width=2.4)
    p.path(Tube([(108, 168), (124, 182), (114, 198)], [6, 5, 4], k=3).d, far, width=2.4)
    # the curled tail
    tl = Tube([(92, 160), (66, 168), (46, 186), (42, 210), (56, 226), (74, 222), (78, 206), (66, 200), (60, 210)],
              [12, 10, 9, 8, 7, 5.5, 4.5, 3.5, 2], k=4, ends=(False, False))
    with painted(p, tl.d, gr):
        for i in range(6): p.path(tl.band_d(.06 + i * .15, .1 + i * .15), yel, line=False)
    # the body
    bd = smooth([(84, 158), (96, 112), (126, 88), (162, 92), (190, 112), (200, 146), (182, 172), (136, 182), (98, 176)])
    with painted(p, bd, gr):
        for i, x in enumerate((112, 136, 160, 182)):
            p.path(smooth([(x - 6, 86), (x + 6, 86), (x + 4, 180), (x - 8, 180)], t=.4), yel if i % 2 == 0 else tq, line=False)
        p.path(smooth([(84, 166), (200, 150), (210, 190), (84, 190)]), shade(gr, -.15), line=False)
        stamp(p, circle_d(2), [(100 + i * 12, 140 + (i % 3) * 8) for i in range(8)], "#e8f0a0")
    # crest of small spines along the back
    stamp(p, "M0,0 l3,-7 l3,7Z", [(98 + i * 9, 112 - math.sin((i + 1) / 10 * math.pi) * 22) for i in range(10)], gr, line=outline(gr), width=1.4)
    # head with its casque
    hd = smooth([(184, 124), (192, 60, 0), (216, 82), (238, 116), (242, 134, 0), (226, 146), (200, 150)])
    with painted(p, hd, gr):
        p.path(smooth([(186, 64), (214, 84), (236, 120), (210, 116), (192, 96)]), shade(gr, .15), line=False)
        p.path(smooth([(200, 144), (242, 132), (244, 160), (200, 160)]), yel, line=False)
    p.stroke(open_d([(241, 134), (226, 140), (208, 138)]), outline(gr), 2.4)
    p.circle(216, 122, 11, gr, line=outline(gr))
    p.stroke("M216,111 l0,6 M206,118 l5,2 M226,118 l-5,2", outline(gr), 1.6)
    p.eye(219, 123, 3.6, iris="#1a1410")
    # near legs: mitten feet round the branch
    for hip, knee, ft in (((180, 162), (204, 176), (204, 196)), ((112, 166), (96, 182), (108, 198))):
        p.path(Tube([hip, knee, ft], [8, 6, 5], k=3).d, gr, width=2.4)
        p.path(smooth([(ft[0] - 9, ft[1] - 2), (ft[0] + 9, ft[1] - 2), (ft[0] + 8, ft[1] + 10), (ft[0] - 8, ft[1] + 10)], t=.7), gr, width=2.2)
        p.stroke("M%s,%s l0,10" % (f(ft[0]), f(ft[1] - 1)), outline(gr), 1.6)


# ======================================================================================================================
# insects -- beetles
# ======================================================================================================================
@bug("beetle", "Ground beetle")
def beetle_(p):
    # a Poecilus ground beetle: metallic green-black, the wing cases finely grooved, a square pronotum, a narrow head
    # with crossing jaws and long thread antennae, long running legs
    gr = "#2e5e36"
    beetle(p, x0=16, x1=232, yb=172, h=72, el=gr, pro="#33683c", head="#2a5432", leg="#1a1a1a", ant="thread",
           ant_pts=[(220, 128), (232, 100), (246, 64)], ant_col="#1a1a1a", jaws=True, stria=5, peak=.5, rear=.42, legw=7,
           pro_len=.24, head_len=.12, spines=2, gloss=.45, eye_col="#101010")


@bug("bark-beetle", "Spruce bark beetle")
def bark_beetle(p):
    # a dark brown hairy cylinder: the pronotum a long rough hood that hides the head, the wing cases ending in a steep
    # hollow declivity rimmed with teeth; short legs, elbowed antennae with a round club
    br = "#4a2e1e"
    def pat(p, g):
        x0, yb, h = g["ex0"], g["yb"], g["h"]
        p.path(smooth([(x0 - 6, yb - h * .9), (x0 + 22, yb - h * .82), (x0 + 30, yb - h * .3), (x0 + 16, yb + 6), (x0 - 6, yb + 6)]), shade(br, .12), line=False)
        stamp(p, "M0,0 l5,-5 l2,6Z", [(x0 + 22 + i * 2, yb - h * (.78 - i * .17)) for i in range(4)], shade(br, -.4))
        stamp(p, circle_d(1.4), [(x0 + 40 + i * 16 + (j % 2) * 8, yb - h * .2 - j * h * .16) for i in range(6) for j in range(5)], shade(br, -.3))
    def ppat(p, g):
        stamp(p, circle_d(2.4), [(g["px0"] + 30 + i * 12 + (j % 2) * 6, g["yb"] - g["h"] * (.3 + j * .15)) for i in range(5) for j in range(4)], shade(br, .15), line=shade(br, -.35), width=1)
    beetle(p, x0=24, x1=232, yb=170, h=96, el=br, pro="#3e2618", head="#2e1c12", leg="#5a3a22", ant="elbow",
           ant_kw={"club": (7, 6)}, ant_pts=[(222, 154), (232, 138), (242, 150), (246, 160)], ant_col="#7a5232",
           pat=pat, pro_pat=ppat, peak=.6, rear=.95, pro_len=.38, head_len=.06, pro_h=.98, head_h=.34, low=0, legw=7,
           gloss=.2)


@bug("burying-beetle", "Burying beetle")
def burying_beetle(p):
    # flat and black; the wing cases cut off square, the last segments of the abdomen bare behind them; two jagged
    # orange bands across the wing cases; clubbed antennae with orange clubs
    bk, org = "#1e1c1c", "#ec7a1e"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        L = x1 - x0
        for a, b in ((.1, .32), (.56, .78)):
            pts = [(x0 + L * a, yb + 8), (x0 + L * (a - .02), yb - h * .35, 0), (x0 + L * (a + .04), yb - h * .55, 0),
                   (x0 + L * (a + .01), yb - h * .8, 0), (x0 + L * (a + .03), yb - h * 1.1),
                   (x0 + L * (b + .02), yb - h * 1.1), (x0 + L * b, yb - h * .75, 0), (x0 + L * (b + .04), yb - h * .5, 0),
                   (x0 + L * b, yb - h * .25, 0), (x0 + L * (b + .02), yb + 8)]
            p.path(poly(pts), org, line=False)
    beetle(p, x0=20, x1=234, yb=172, h=72, el=bk, pro="#242222", head="#1e1c1c", leg="#282424", ant="club",
           ant_pts=[(222, 134), (234, 116), (240, 98)], ant_col="#282424", ant_kw={"club": (9, 7)}, pat=pat, peak=.45,
           rear=.85, show_abd=.16, abd_col="#2c2828", pro_len=.2, head_len=.13, legw=8, spines=3, gloss=.3)
    oval(p, 240, 96, 9, 7, org, rot=-70, line=outline(org), width=1.6)


@bug("cockchafer", "Cockchafer")
def cockchafer(p):
    # a stout May bug: chestnut wing cases with faint ribs, a black pronotum and head furred grey, white triangles down
    # the side of the abdomen below the wing cases, the tail drawn out in a point, fanned antennae (the male's seven
    # leaves)
    ch, bk = "#9a5a2a", "#2a2422"
    p.shadow(130, 210, h=9)
    # the pointed tail and the white triangles, below/behind the wing cases
    p.path(smooth([(60, 140), (14, 164, 0), (60, 172)]), "#b07a44")
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        for k in (.3, .52, .74):
            p.stroke(open_d([(x0, yb - h * k * .7), (lerp(x0, x1, .5), yb - h * k * 1.05), (x1 + 4, yb - h * k * .95)]), shade(ch, -.2), 2)
        p.path(smooth([(x0, yb - h), (x1, yb - h), (x1, yb + 10), (x0, yb + 10)]), WHITE, line=False, opacity=.12)
    def ppat(p, g):
        stamp(p, "M0,0 l3,-4", [(g["px0"] + 8 + i * 7, g["yb"] - g["h"] * (.2 + (i % 4) * .17)) for i in range(10)], "none", line="#9a9690", width=1.4)
    beetle(p, x0=40, x1=226, yb=168, h=84, el=ch, pro=bk, head=bk, leg="#7a4420", ant="fan", ant_pts=[(216, 140), (230, 128), (236, 112)],
           ant_col="#6a3a1a", ant_kw={"n": 7, "size": 6}, pat=pat, pro_pat=ppat, peak=.55, rear=.6, low=2, pro_len=.2,
           head_len=.11, legw=7, spines=2, gloss=.25, shadow=False)
    # the abdomen's side showing below the wing cases: a dark band with its row of bold white triangles
    band = smooth([(52, 160), (150, 162), (150, 176), (60, 174)], t=.4)
    with painted(p, band, "#3a302c"):
        stamp(p, "M0,0 l14,0 l-7,-13Z", [(56 + i * 16, 176) for i in range(6)], "#f8f4ea")


@bug("colorado-beetle", "Colorado potato beetle")
def colorado_beetle(p):
    # a high round dome of cream-yellow wing cases with five black stripes on each, an orange pronotum spotted black,
    # an orange head, orange legs with black joints
    cr, org = "#f0dc8a", "#e08a2a"
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        for i, k in enumerate((.12, .32, .52, .72, .9)):
            pts = [(x0 - 4, yb - h * k * .45), (x0 + (x1 - x0) * .25, yb - h * k * .92), (x0 + (x1 - x0) * .6, yb - h * k * 1.02), (x1 + 6, yb - h * k * .95)]
            p.stroke(open_d(pts), "#1a1614", 6.5 if i else 5)
    def ppat(p, g):
        px0, px1, yb, h = g["px0"], g["px1"], g["yb"], g["h"]
        for x, y, r in ((.3, .78, 4.5), (.55, .55, 4), (.25, .45, 4), (.7, .8, 3.5), (.5, .28, 3.5)):
            p.circle(lerp(px0, px1, x), yb - h * y, r, "#1a1614", line=False)
    def hpat(p, g):
        p.circle(g["hx0"] + 8, g["yb"] - g["h"] * .55, 5, "#1a1614", line=False)
    beetle(p, x0=20, x1=228, yb=168, h=112, el=cr, pro=org, head=org, leg=org, ant="club", ant_pts=[(216, 138), (230, 122), (238, 102)],
           ant_col="#2a2220", ant_kw={"club": (7, 4)}, pat=pat, pro_pat=ppat, head_pat=hpat, peak=.5, rear=.3, low=0, pro_len=.16,
           head_len=.11, pro_h=.6, head_h=.34, legw=8, gloss=.4)


@bug("diving-beetle", "Great diving beetle", note="swimming")
def diving_beetle(p):
    # a smooth streamlined oval, glossy olive-black with a yellow rim round the pronotum and the wing cases; the hind
    # legs flattened oars fringed with hair, swept back to row
    ob, yel = "#2e3220", "#e0c040"
    # water lines
    p.stroke("M10,214 q30,-8 60,0 t60,0 t60,0 t60,0", "#8ab4c8", 3)
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        p.path(smooth([(x0 - 8, yb - h * .12), (x1 + 6, yb - h * .02), (x1 + 6, yb + 12), (x0 - 8, yb + 12)]), yel, line=False)
    def ppat(p, g):
        p.path(smooth([(g["px0"] - 4, g["yb"] - g["h"] * .14), (g["px1"] + 6, g["yb"] - g["h"] * .25), (g["px1"] + 6, g["yb"] + 12), (g["px0"] - 4, g["yb"] + 12)]), yel, line=False)
        p.path(smooth([(g["px1"] - 4, g["yb"] - g["h"] * .9), (g["px1"] + 6, g["yb"] - g["h"] * .9), (g["px1"] + 6, g["yb"] + 12), (g["px1"] - 4, g["yb"] + 12)]), yel, line=False)
    def hpat(p, g):
        p.path(poly([(g["hx1"] - 12, g["yb"] - 60), (g["hx1"] + 4, g["yb"] - 60), (g["hx1"] + 4, g["yb"]), (g["hx1"] - 12, g["yb"])]), yel, line=False)
    # hind oar legs (far one first)
    def oar(c, dy):
        jleg(p, (100, 168 + dy), (62, 186 + dy), (30, 176 + dy), c, 9, tar=0)
        p.path(leaf_d((64, 186 + dy), (16, 170 + dy), 16, -.05), c, line=outline(c), width=2)
        p.stroke("".join("M%s,%s l-3,7 " % (f(24 + i * 6), f(176 + dy + i * 1.2)) for i in range(7)), "#b8a060", 1.4)
    oar(shade(ob, -.2), -6)
    beetle(p, x0=26, x1=230, yb=160, h=64, el=ob, pro=ob, head=ob, leg="#5a5a30", ant="thread", ant_pts=[(218, 136), (234, 124), (248, 120)],
           ant_col="#6a6a3a", pat=pat, pro_pat=ppat, head_pat=hpat, peak=.5, rear=.25, low=0, pro_len=.2, head_len=.12,
           pro_h=.7, head_h=.5, legw=6, gloss=.55, shadow=False,
           hips=[(176, 164), (150, 166), (110, 168)], knees=[(196, 182), (160, 190), (120, 192)], feet=[(220, 196), (182, 204), (140, 204)])
    oar(shade(ob, .05), 0)


@bug("dung-beetle", "Sacred scarab", note="rolling its dung ball, head down, pushing with the hind legs")
def dung_beetle(p):
    # matt black, broad and flat; the head a rake-toothed shield; broad toothed front legs; long hind legs gripping a
    # ball of dung behind it as it walks backwards, head down
    bk, dung = "#262422", "#8a6a44"
    p.shadow(128, 230, h=10)
    p.circle(62, 176, 54, dung)
    with clipd(p, ellipse_d(62, 176, 54, 54)):
        p.blob(80, 200, 50, 38, shade(dung, -.2), line=False)
        stamp(p, circle_d(3), [(40, 150), (70, 140), (90, 170), (52, 190), (30, 170), (78, 210), (100, 150)], shade(dung, .15))
    def inv(x, y, a=math.radians(28), cx=170, cy=160):
        # a point given where it should end up, taken back through the beetle's tilt
        dx, dy = x - cx, y - cy
        return (cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a))
    jleg(p, (140, 156), (118, 96), (84, 124), "#1a1816", 6.3, tar=10, spines=3)
    with p.group("rotate(28 170 160)"):
        def hpat(p, g):
            stamp(p, "M0,0 l6,0 l-3,6Z", [(g["hx1"] - 4, g["yb"] - 30 + i * 7) for i in range(4)], shade(bk, -.3))
        beetle(p, x0=104, x1=242, yb=168, h=58, el=bk, pro=bk, head=bk, leg="#2e2a28", ant="fan", ant_pts=[(224, 152), (232, 146)],
               ant_col="#5a4a30", ant_kw={"n": 3, "size": 4}, peak=.45, rear=.35, pro_len=.26, head_len=.13, pro_h=.8,
               head_h=.4, legw=7, spines=3, stria=4, gloss=.12, shadow=False, head_pat=hpat,
               hips=[(196, 172), (170, 174), (148, 174)], knees=[inv(230, 200), inv(178, 204), (150, 180)],
               feet=[inv(240, 230), inv(190, 231), (152, 184)], tar=13)
    # the hind legs raised back onto the ball, pushing
    jleg(p, (146, 160), (128, 104), (96, 132), "#2e2a28", 7, tar=10, spines=3)


@bug("firefly", "Firefly", note="its lantern glowing")
def firefly(p):
    # long and soft: the pronotum a yellow shield over the head with a black centre and pink sides, dark wing cases
    # edged pale yellow, the last abdominal segments a glowing yellow-green lantern
    dk, yel, glow = "#2a2622", "#e8d050", "#d8f060"
    p.circle(42, 176, 40, glow, line=False, opacity=.25)
    p.circle(42, 176, 26, glow, line=False, opacity=.35)
    lamp = smooth([(70, 160), (20, 166), (18, 182), (40, 192), (76, 190)])
    p.path(lamp, "#f0fa90", line="#b8c840")
    def pat(p, g):
        x0, x1, yb, h = g["ex0"], g["ex1"], g["yb"], g["h"]
        p.path(smooth([(x0 - 8, yb - h * .14), (x1 + 6, yb - h * .1), (x1 + 6, yb + 12), (x0 - 8, yb + 12)]), "#e8dc98", line=False)
    def ppat(p, g):
        px0, px1, yb, h = g["px0"], g["px1"], g["yb"], g["h"]
        p.path(smooth([(px0 - 4, yb + 6), (px0, yb - h), (px1 + 6, yb - h), (px1 + 10, yb + 6)]), "#e8a0a0", line=False)
        p.blob(lerp(px0, px1, .4), yb - h * .62, 12, 14, "#1e1a18", line=False)
        p.path(smooth([(px1 - 8, yb - h * .9), (px1 + 12, yb - h * .9), (px1 + 12, yb + 6), (px1 - 14, yb + 6)]), yel, line=False)
    beetle(p, x0=30, x1=234, yb=170, h=56, el=dk, pro=yel, head="#2a2420", leg="#2a2622", ant="thread",
           ant_pts=[(224, 152), (238, 130), (246, 104)], ant_col="#2a2420", pat=pat, pro_pat=ppat, peak=.6, rear=.3, low=0,
           show_abd=.12, abd_col="#e8f080", pro_len=.18, head_len=.08, pro_h=1.0, head_h=.42, legw=6, gloss=.2,
           eye_col="#101010")


# ======================================================================================================================
# insects -- others, side view
# ======================================================================================================================
@bug("ant", "Red wood ant")
def ant(p):
    # three parts on a waist: a big head with jaws and elbowed antennae, a humped red-brown mesosoma, a one-noded
    # petiole, a round black-brown gaster; long legs
    red, blk = "#b04a26", "#2a1e1a"
    p.shadow(130, 210, h=8)
    lg = Legs([(184, 150), (162, 154), (146, 152)], [(206, 174), (164, 186), (104, 166)], [(236, 230), (152, 230), (58, 230)], red, 6, tar=16, spines=0)
    lg.far(p)
    # gaster with its red front
    gd = ellipse_d(72, 150, 56, 42, -12)
    with painted(p, gd, blk):
        p.blob(124, 150, 22, 40, "#7a3420", line=False)
        p.stroke("M60,108 q-14,40 6,84 M86,104 q-14,40 6,84", shade(blk, .25), 2)
        p.blob(70, 126, 26, 8, WHITE, rot=-20, line=False, opacity=.25)
    # petiole node
    p.shape([(122, 156), (130, 126), (138, 128), (142, 156)], "#9a3e22")
    # mesosoma
    md = smooth([(140, 150), (150, 128), (174, 116), (196, 120), (200, 140), (186, 156), (160, 160)])
    with painted(p, md, red):
        p.blob(176, 120, 18, 5, WHITE, line=False, opacity=.3)
        p.path(smooth([(140, 150), (200, 140), (200, 170), (140, 170)]), shade(red, -.2), line=False)
    # head
    hd = smooth([(194, 128), (204, 104), (226, 96), (244, 110), (244, 134), (230, 148), (206, 146)])
    p.path(hd, "#8a3a20")
    p.path(smooth([(236, 140), (250, 146), (246, 154, 0), (232, 150)]), "#4a2214", width=2)
    ceye(p, 222, 116, 7, 8, "#1a1210")
    antenna(p, [(234, 108), (226, 72), (240, 80), (250, 100)], "elbow", "#5a2414", w=3.2)
    lg.near(p)


@bug("aphid", "Pea aphid")
def aphid(p):
    # a soft green pear, broad behind; a small head with red eyes, antennae longer than the body swept back over it;
    # two long tubes sticking up and back from the rear, a short tail; long thin legs
    gr = "#7ab84a"
    p.shadow(124, 200, h=8)
    lg = Legs([(190, 160), (164, 166), (130, 168)], [(212, 172), (166, 198), (106, 188)], [(234, 230), (178, 230), (72, 230)], "#8ac060", 5, tar=12)
    lg.far(p)
    # siphunculi
    for c, dx in ((shade(gr, -.3), -8), (gr, 0)):
        p.path(limb_d((66 + dx, 128), (38 + dx, 106), 9, 6), c)
    bd = smooth([(40, 150), (60, 112), (110, 100), (170, 116), (206, 134), (210, 160), (180, 174), (110, 178), (56, 176)])
    with painted(p, bd, gr):
        p.path(smooth([(40, 170), (200, 150), (220, 180), (40, 190)]), shade(gr, -.15), line=False)
        rings(p, Tube([(206, 146), (130, 140), (44, 150)], [30, 40, 30]), [.25, .4, .55, .7], shade(gr, -.12), 1.6, 1.2)
        p.blob(108, 116, 34, 7, WHITE, rot=-6, line=False, opacity=.3)
    p.shape([(44, 166), (26, 170, 0), (46, 176)], gr)
    hd = ellipse_d(220, 144, 18, 16)
    p.path(hd, gr)
    ceye(p, 222, 138, 6, 6, "#c02a2a")
    antenna(p, [(230, 130), (214, 92), (150, 70), (70, 72), (24, 96)], "thread", "#5a8a3a", w=2.4)
    lg.near(p)


@bug("bedbug", "Bedbug", note="seen from above (it is flat)")
def bedbug(p):
    # flat, rusty mahogany: a broad oval abdomen a little longer than wide with fine segment lines and a fringe of
    # hairs; tiny wing pads at its front; the pronotum a wide crescent hugging the small head, its corners swept
    # forward either side; small bulging eyes at the head's sides; four-jointed antennae; legs bent along the sides
    rb = "#8a3a1e"
    lc = shade(rb, .12)
    with mirrored(p):
        for hip, knee, foot in (((150, 92), (190, 76), (204, 112)), ((156, 118), (204, 118), (214, 156)), ((160, 150), (206, 172), (204, 214))):
            jleg(p, hip, knee, foot, lc, 6, tar=12)
        # antenna: four joints
        pts = [(136, 46), (150, 34), (166, 28), (180, 18), (194, 14)]
        for i in range(4):
            p.path(limb_d(pts[i], pts[i + 1], 4.2 - i * .4, 3.6 - i * .4), lc, width=1.8)
    ab = ellipse_d(128, 162, 62, 70)
    p.stroke("".join("M%s,%s l%s,%s " % (f(128 + 64 * math.cos(t)), f(162 + 72 * math.sin(t)), f(4 * math.cos(t)), f(4 * math.sin(t)))
                     for t in [i * .26 for i in range(25)]), shade(rb, .25), 1.4)
    with painted(p, ab, rb):
        for i in range(8):
            y = 112 + i * 14
            p.stroke("M50,%s q78,%s 156,0" % (f(y), f(-12 + i * 1.2)), shade(rb, -.28), 1.6)
        p.blob(128, 214, 70, 26, shade(rb, -.15), line=False)
        p.blob(102, 124, 18, 6, WHITE, rot=-12, line=False, opacity=.3)
    for sx in (-1, 1):
        p.shape([(128 + sx * 6, 92), (128 + sx * 30, 92), (128 + sx * 28, 104), (128 + sx * 6, 106)], shade(rb, -.05), width=2.2)
    pr = smooth([(70, 52, 0), (76, 74), (98, 92), (128, 96), (158, 92), (180, 74), (186, 52, 0), (168, 64), (148, 74), (128, 76),
                 (108, 74), (88, 64)])
    p.path(pr, shade(rb, .06))
    hd = smooth([(128, 34), (142, 42), (144, 72), (112, 72), (114, 42)])
    p.path(hd, shade(rb, -.04))
    for sx in (-1, 1): p.circle(128 + sx * 16, 58, 5.5, "#2a0e08", line=outline(rb), width=1.6)
    p.stroke("M128,36 l0,-8", outline(rb), 3)


@bug("bee", "Honeybee")
def bee(p):
    # the worker: a fawn-haired head and thorax, big hairy eyes, elbowed antennae; the gaster amber with black-brown
    # bands and pale hair rings; clear veined wings over the back; a pollen basket on the hind leg
    am, fawn, dk = "#d09a3a", "#b88a52", "#3a2618"
    p.shadow(130, 200, h=8)
    lg = Legs([(170, 162), (150, 166), (136, 164)], [(192, 186), (150, 194), (108, 184)], [(214, 230), (158, 230), (82, 230)], "#3a2a1e", 5.5, tar=14)
    lg.far(p)
    wing(p, (150, 120), (40, 84), 34, GLASS, .55, 4, bend=.05, cells=3)
    tb = seg_abdomen(p, (138, 146), (24, 176), 18, 38, am, n=5, bands_col=dk, band_k=(.5, .95), bulge=4, hair="#f4e0b0")
    p.shape([(26, 172), (12, 178, 0), (28, 182)], dk)
    th = ellipse_d(162, 140, 32, 30)
    with painted(p, th, fawn):
        p.blob(170, 116, 30, 12, shade(fawn, -.25), line=False)
        stamp(p, "M0,0 l-3,-6", [(136 + i * 6, 112 + (i % 3) * 3) for i in range(10)], "none", line=shade(fawn, .3), width=1.5)
    hd = ellipse_d(210, 146, 24, 26, 10)
    p.path(hd, "#3a2a1e")
    ceye(p, 206, 138, 11, 16, "#2a1e16", rot=10)
    antenna(p, [(222, 128), (230, 100), (244, 112), (248, 124)], "elbow", "#2a1e16", w=3)
    p.stroke("M226,164 l8,14", "#4a3420", 3)
    wing(p, (156, 116), (50, 70), 40, GLASS, .55, 4, bend=.06, cells=3)
    lg.near(p)
    p.blob(116, 196, 10, 13, "#f0b828", rot=-20, width=2)


@bug("bumblebee", "Buff-tailed bumblebee")
def bumblebee(p):
    # round and furry: black with a dark-yellow collar on the front of the thorax and a yellow band on the gaster, the
    # tail buff-white; short smoky wings
    bk, yel, buff = "#242020", "#e8b828", "#f4ecd8"
    p.shadow(128, 210, h=10)
    lg = Legs([(166, 176), (148, 180), (130, 180)], [(188, 196), (150, 204), (100, 196)], [(212, 230), (160, 230), (72, 230)], "#2a2424", 7, tar=14)
    lg.far(p)
    wing(p, (148, 112), (52, 84), 30, "#c8c4c0", .6, 3, bend=.04)
    gd = ellipse_d(92, 160, 68, 54, -6)
    with painted(p, gd, bk):
        p.path(poly([(120, 100), (138, 100), (126, 220), (104, 220)]), yel, line=False)
        p.path(poly([(0, 90), (52, 90), (44, 230), (0, 230)]), buff, line=False)
        stamp(p, "M0,0 l-4,-6", [(30 + i * 11, 110 + (i % 2) * 4) for i in range(10)], "none", line=shade(bk, .35), width=1.5)
    th = ellipse_d(166, 142, 36, 38)
    with painted(p, th, bk):
        p.path(poly([(178, 90), (210, 90), (210, 200), (190, 200)]), yel, line=False)
        stamp(p, "M0,0 l-3,-6", [(140 + i * 7, 108 + (i % 3) * 3) for i in range(9)], "none", line=shade(bk, .35), width=1.5)
    hd = ellipse_d(212, 154, 20, 22, 10)
    p.path(hd, bk)
    ceye(p, 210, 146, 8, 12, "#141010", rot=10)
    antenna(p, [(222, 138), (232, 112), (242, 120), (246, 132)], "elbow", "#1a1616", w=3)
    wing(p, (156, 110), (60, 66), 36, "#c8c4c0", .6, 3, bend=.06)
    lg.near(p)


@bug("cicada", "Great cicada")
def cicada(p):
    # a stout bug: a broad blunt head with big wide-set eyes bulging at its sides, tiny bristle antennae, a beak under
    # it; black and olive; long clear wings held like a roof, reaching well past the abdomen, their leading edges and
    # veins green
    bk, ol, gv = "#2a2a22", "#6a6a3a", "#5a8a3a"
    p.shadow(128, 206, h=8)
    lg = Legs([(186, 172), (164, 174), (146, 172)], [(206, 190), (166, 200), (124, 192)], [(222, 230), (176, 230), (104, 230)], "#5a4a2a", 7, tar=10)
    lg.far(p)
    seg_abdomen(p, (158, 150), (60, 164), 30, 34, bk, rings_col=ol, n=6)
    th = smooth([(150, 124), (180, 106), (210, 116), (214, 152), (192, 174), (150, 174)])
    with painted(p, th, bk):
        p.path(smooth([(166, 112), (198, 108), (204, 132), (170, 136)]), ol, line=False)
        p.stroke("M158,126 q22,-8 48,0", "#a8a060", 2.4)
    hd = smooth([(204, 118), (230, 116), (246, 134), (244, 158), (226, 170), (206, 166)])
    with painted(p, hd, bk):
        p.stroke("M244,140 l-10,4 M245,148 l-10,4 M244,156 l-10,4", "#6a6a4a", 1.8)
    p.stroke("M228,168 l6,24", "#3a3020", 3.4)
    ceye(p, 222, 120, 13, 11, "#8a7a4a")
    antenna(p, [(238, 132), (248, 124)], "bristle", "#2a2a22")
    d = wing(p, (182, 118), (8, 154), 56, GLASS, .55, 6, bend=.03, vein_col=gv, cells=2)
    p.stroke(open_d([(182, 114), (110, 116), (40, 128), (10, 150)]), gv, 3.4)
    lg.near(p)


@bug("cockroach", "American cockroach")
def cockroach(p):
    # flat and glossy reddish brown; a pale pronotum shield over the head with a dark blotch; wings lying flat over the
    # whole abdomen; very long antennae; spiny legs; the cerci at the tail
    rb = "#8a3e1e"
    p.shadow(126, 220, h=8)
    lg = Legs([(180, 176), (150, 178), (126, 178)], [(206, 188), (152, 204), (96, 196)], [(232, 230), (166, 230), (54, 230)], "#7a3e22", 6, tar=16, spines=4)
    lg.far(p)
    p.stroke("M30,178 l-20,8", outline(rb), 4)
    ab = smooth([(26, 168), (60, 150), (140, 146), (190, 156), (200, 176), (150, 186), (60, 186)])
    p.path(ab, shade(rb, -.2))
    wd = smooth([(18, 170), (40, 150), (110, 136), (176, 140), (196, 160), (186, 172), (100, 174), (30, 178)])
    with painted(p, wd, rb):
        p.blob(110, 144, 50, 6, WHITE, rot=-3, line=False, opacity=.35)
        p.stroke("M40,166 q60,-12 150,-8", shade(rb, -.3), 2)
    pr = smooth([(176, 142), (206, 136), (230, 148), (232, 168), (210, 176), (180, 174)])
    p.path(pr, "#d8a860")
    p.blob(208, 154, 14, 9, "#5a2a14", line=False)
    p.path(pr, "none", line=outline("#d8a860"))
    hd = smooth([(222, 166), (240, 168), (244, 186), (232, 194), (220, 184)])
    p.path(hd, "#6a3018")
    ceye(p, 232, 174, 5, 6, "#1a1010")
    antenna(p, [(240, 170), (246, 130), (226, 80), (180, 52), (120, 40)], "thread", "#5a2a14", w=2)
    lg.near(p)


@bug("cricket", "Field cricket")
def cricket(p):
    # stout and glossy black, a big round head, very long antennae, a box of a pronotum, the wings flat on the back with
    # a yellowish base, thick hind thighs, two cerci at the tail
    bk = "#1e1c1a"
    p.shadow(128, 220, h=8)
    lg = Legs([(184, 180), (160, 182)], [(204, 196), (162, 206)], [(226, 230), (178, 230)], "#2a2624", 7, tar=12, spines=3)
    lg.far(p)
    def hl(c):
        # the big jumping thigh along the flank, the spined shank back down to the ground
        jleg(p, (72, 136), (72, 136), (36, 230), c, 7, tar=16, spines=5)
        th = smooth([(152, 178), (122, 148), (84, 126), (64, 128), (66, 144), (110, 176), (140, 190)])
        with painted(p, th, c, line="#000"):
            p.stroke(open_d([(76, 132), (110, 150), (140, 176)]), "#5a524a", 3)
            stamp(p, "M0,0 l6,8", [(80 + i * 10, 140 + i * 6) for i in range(6)], "none", line="#141210", width=1.6)
    p.stroke("M40,170 l-26,-8 M40,174 l-24,4", "#2a2624", 3)
    ab = smooth([(36, 160), (70, 140), (150, 140), (186, 160), (170, 188), (80, 190), (40, 180)])
    p.path(ab, shade(bk, .08))
    wd = smooth([(34, 160), (60, 136), (150, 130), (176, 150), (170, 172), (100, 168), (40, 172)])
    with painted(p, wd, "#2e2a26"):
        p.path(smooth([(130, 120), (190, 120), (190, 180), (140, 180)]), "#a88a3a", line=False)
        p.stroke("M50,160 q50,-18 120,-12 M60,150 l30,6 l20,-8 l20,8", "#5a524a", 1.6)
    pr = smooth([(164, 138), (200, 134), (206, 176), (168, 180)], t=.5)
    p.path(pr, bk)
    p.blob(184, 142, 14, 4, WHITE, line=False, opacity=.3)
    hd = ellipse_d(222, 160, 24, 26)
    p.path(hd, bk)
    p.blob(218, 146, 12, 5, WHITE, rot=-20, line=False, opacity=.3)
    ceye(p, 226, 152, 6, 7, "#3a2a1a")
    antenna(p, [(238, 150), (240, 110), (220, 60), (180, 30), (130, 18)], "thread", "#2a2624", w=2)
    hl("#2e2a28")
    lg.near(p)


@bug("damselfly", "Azure damselfly", note="perched, wings closed along the body")
def damselfly(p):
    # slender as a needle: a hammer head with the blue eyes far apart, a sky-blue thorax with black stripes, a very
    # long thin abdomen ringed blue and black; the four narrow clear wings held closed together above the abdomen
    bl, bk = "#4aa8e0", "#1a1e24"
    p.stroke("M6,212 L250,206", "#7a9a4a", 6)
    lg = Legs([(200, 168), (190, 170), (182, 170)], [(212, 182), (194, 186), (176, 184)], [(222, 206), (204, 208), (190, 208)], "#2a2a2a", 3.5, tar=6)
    lg.far(p)
    for i, dy in enumerate((0, 6)):
        p.path(leaf_d((182, 150 + dy), (40, 130 + dy), 16, .02, .75), GLASS, line="#7a8a94", width=1.6, opacity=.85)
    tb = Tube([(184, 160), (140, 162), (80, 164), (24, 166)], [6, 4.5, 4.5, 5], k=4, ends=(False, False))
    with painted(p, tb.d, bl):
        for i in range(9):
            s = .08 + i * .1
            p.path(tb.band_d(s, s + .03), bk, line=False)
        p.path(tb.band_d(.15, .2), bk, line=False)
        p.path(tb.band_d(.88, 1), bk, line=False)
    th = smooth([(180, 154), (200, 146), (216, 156), (210, 172), (186, 172)])
    with painted(p, th, bl): p.stroke("M186,152 l24,18 M196,148 l18,18", bk, 3)
    p.blob(226, 152, 9, 11, bl)
    ceye(p, 228, 148, 7, 7, "#2a6aa8")
    p.circle(220, 146, 2.5, "#b8e4f8", line=False)
    p.path(leaf_d((186, 150), (36, 124), 16, .02, .75), GLASS, line="#7a8a94", width=1.6, opacity=.85)
    lg.near(p)


@bug("earwig", "Common earwig")
def earwig(p):
    # long, flat and glossy chestnut; a heart-shaped head with beaded antennae; a pronotum with pale sides; short pale
    # wing cases; a long ringed abdomen ending in the curved forceps
    ch = "#7a3a1e"
    p.shadow(126, 220, h=8)
    lg = Legs([(184, 166), (158, 170), (140, 170)], [(204, 178), (160, 192), (118, 186)], [(226, 228), (172, 230), (90, 230)], "#c8a060", 5, tar=12)
    lg.far(p)
    # the forceps: curved pincers rising from the tail
    p.path(smooth([(50, 162), (24, 164), (8, 158), (6, 146, 0), (16, 154), (34, 154), (54, 154)]), "#5a2a14", width=2.4)
    tb = seg_abdomen(p, (136, 156), (40, 160), 16, 19, ch, rings_col=shade(ch, -.35), n=7)
    p.path(smooth([(50, 160), (26, 158), (12, 150), (14, 136, 0), (20, 148), (36, 150), (52, 152)]), "#6a3218", width=2.4)
    wc = smooth([(130, 144), (170, 136), (176, 156), (166, 170), (130, 170)], t=.6)
    p.path(wc, "#c8a06a")
    p.shape([(132, 142), (118, 146), (122, 154), (136, 152)], "#e8d8b0", width=2)
    pr = smooth([(170, 140), (194, 138), (198, 168), (172, 170)], t=.6)
    with painted(p, pr, ch): p.path(poly([(170, 160), (200, 160), (200, 172), (170, 172)]), "#c8a06a", line=False)
    hd = smooth([(194, 142), (218, 136), (236, 150), (226, 166), (196, 166)])
    p.path(hd, "#6a2e16")
    ceye(p, 216, 148, 5, 5, "#1a0e08")
    antenna(p, [(226, 144), (236, 120), (248, 96)], "beads", "#7a4a2a", size=5)
    lg.near(p)


@bug("flea", "Cat flea")
def flea(p):
    # flattened side to side: a tall narrow shiny red-brown body of overlapping banded plates with short backward
    # bristles; a small pointed head low at the front with a comb of spines; no wings; small front and middle legs and
    # HUGE hind legs -- the thick thigh folded under the body, the long jointed shank and foot reaching the ground far
    # behind
    rb, lg = "#7a3018", "#a0582e"
    p.shadow(128, 226, h=8)
    L = Legs([(176, 170), (150, 180)], [(198, 194), (164, 206)], [(214, 230), (178, 230)], lg, 6, tar=12, spines=2)
    L.far(p)
    # far hind leg
    jleg(p, (98, 182), (140, 204), (40, 222), shade(lg, -.3), 10, tar=30, spines=4)
    bd = smooth([(54, 150), (60, 90), (92, 46), (136, 36), (170, 56), (190, 100), (194, 150), (176, 184), (120, 196), (74, 188)])
    with painted(p, bd, rb):
        for i in range(6):
            x = 76 + i * 20
            p.path(poly([(x, 30), (x + 8, 30), (x - 2, 200), (x - 10, 200)]), shade(rb, -.25), line=False)
            p.stroke("M%s,30 Q%s,110 %s,200" % (f(x + 8), f(x + 2), f(x - 2)), "#3a1006", 2)
        stamp(p, "M0,0 l-6,-2", [(84 + i * 20 + (j % 2) * 4, 56 + j * 26 + abs(i - 3) * 3) for i in range(6) for j in range(5)],
              "none", line="#2a0c04", width=1.6)
        p.blob(112, 58, 30, 8, WHITE, rot=-20, line=False, opacity=.35)
        p.path(smooth([(50, 176), (200, 150), (200, 210), (50, 210)]), shade(rb, -.25), line=False)
    hd = smooth([(184, 118), (210, 140), (230, 172, 0), (210, 182), (186, 176), (178, 150)])
    p.path(hd, shade(rb, .05))
    stamp(p, "M0,0 l3,9", [(194 + i * 5, 176 + i * .5) for i in range(4)], "none", line="#1a0a04", width=2)
    p.circle(200, 150, 3.4, "#1a0a04", line=False)
    p.stroke("M222,176 l2,16", "#4a1a0a", 2.4)
    # the near hind leg: the big coxa plate on the flank, the thick thigh folded forward under the body, the long
    # shank and foot back to the ground far behind
    p.path(smooth([(72, 140), (118, 142), (122, 186), (96, 196), (72, 178)]), shade(rb, .1), width=2.6)
    p.path(smooth([(96, 178), (128, 176), (150, 196), (142, 212), (110, 204)]), lg, width=2.6)
    jleg(p, (140, 204), (140, 204), (24, 226), lg, 9, tar=30, spines=5)
    L.near(p)


@bug("fly", "Housefly")
def fly(p):
    # grey thorax with four black stripes and bristles; the abdomen buff at the sides, chequered grey on top; big
    # red-brown eyes; one pair of clear wings angled back; a sponge mouth
    gr = "#7a7874"
    p.shadow(128, 200, h=8)
    lg = Legs([(170, 172), (150, 176), (132, 174)], [(196, 190), (150, 202), (104, 192)], [(218, 230), (162, 230), (72, 230)], "#2a2826", 5, tar=14, spines=2)
    lg.far(p)
    wing(p, (148, 128), (30, 112), 42, GLASS, .5, 4, bend=.05)
    tb = seg_abdomen(p, (138, 158), (54, 170), 24, 34, "#c8a868", n=4, bands_col="#5a5650", band_k=(.0, .35), bulge=6)
    with clipd(p, tb.d):
        p.path(tb.strip_d(.05, 1, -1.4, -.35), "#8a8680", line=False)
        p.stroke(tb.line_d(.05, .95, -.7), "#3a3834", 4)
    p.path(tb.d, "none", line=outline("#c8a868"))
    th = ellipse_d(166, 146, 34, 32)
    with painted(p, th, gr):
        p.stroke("M134,124 q32,-14 66,0 M134,136 q32,-14 66,0", "#2a2826", 5)
        stamp(p, "M0,0 l-2,-8", [(144 + i * 9, 116 - (i % 2) * 2) for i in range(6)], "none", line="#1a1816", width=1.6)
    hd = ellipse_d(212, 150, 22, 24)
    p.path(hd, "#c8c4bc")
    ceye(p, 212, 140, 16, 18, "#8a2a1a")
    antenna(p, [(228, 150), (234, 156)], "bristle", "#2a2826", w=4)
    p.path(limb_d((218, 170), (226, 190), 6, 10), "#4a4440", width=2)
    wing(p, (156, 124), (40, 84), 44, GLASS, .5, 4, bend=.05)
    lg.near(p)


@bug("fleshfly", "Flesh fly")
def fleshfly(p):
    # a big grey fly: the thorax with three bold black stripes, the abdomen chequered grey and black like a board, its
    # tip red; red eyes set wide apart with a silvery face; bristly legs
    gr = "#9a9894"
    p.shadow(128, 210, h=8)
    lg = Legs([(170, 172), (150, 176), (132, 174)], [(198, 190), (150, 204), (102, 194)], [(222, 230), (162, 230), (70, 230)], "#1e1c1a", 6, tar=14, spines=3)
    lg.far(p)
    wing(p, (148, 128), (30, 116), 42, GLASS, .5, 4, bend=.05)
    tb = seg_abdomen(p, (138, 156), (44, 172), 26, 38, gr, n=4, bulge=6)
    with clipd(p, tb.d):
        for i in range(4):
            for j in range(3):
                if (i + j) % 2: p.path(tb.band_d(.08 + i * .22, .08 + (i + 1) * .22, -1.3 + j * .9, -1.3 + (j + 1) * .9, 2), "#2a2826", line=False)
        p.path(tb.band_d(.9, 1), "#c03a2a", line=False)
    p.path(tb.d, "none", line=outline(gr))
    th = ellipse_d(166, 146, 36, 34)
    with painted(p, th, gr):
        p.stroke("M130,118 q36,-14 72,0 M130,132 q36,-14 72,0 M130,146 q36,-14 72,0", "#1e1c1a", 5.5)
        stamp(p, "M0,0 l-2,-8", [(140 + i * 9, 114 - (i % 2) * 2) for i in range(7)], "none", line="#1a1816", width=1.6)
    hd = ellipse_d(214, 152, 22, 24)
    p.path(hd, "#dcdad4")
    ceye(p, 212, 142, 14, 17, "#b02a1a")
    antenna(p, [(230, 150), (236, 158)], "bristle", "#2a2826", w=4)
    p.path(limb_d((220, 172), (228, 192), 6, 10), "#4a4440", width=2)
    wing(p, (156, 124), (40, 86), 44, GLASS, .5, 4, bend=.05)
    lg.near(p)


@bug("gnat", "Fungus gnat")
def gnat(p):
    # a tiny delicate black fly: a humped black thorax, a slender dark abdomen, a small head with big black eyes and
    # long beaded antennae, very long thin legs, smoky grey wings
    bk = "#2a2828"
    p.shadow(128, 200, h=8)
    lg = Legs([(160, 138), (150, 142), (140, 142)], [(206, 120), (156, 104), (80, 116)], [(238, 230), (168, 230), (40, 230)], "#3a3634", 3.5, tar=24)
    lg.far(p)
    wing(p, (146, 116), (40, 86), 30, "#b8b8bc", .55, 3, bend=.04)
    tb = seg_abdomen(p, (140, 132), (40, 150), 11, 13, bk, rings_col=shade(bk, .25), n=7)
    th = smooth([(136, 132), (150, 104), (180, 102), (190, 126), (176, 144), (146, 144)])
    p.path(th, bk)
    p.blob(166, 108, 12, 4, WHITE, line=False, opacity=.3)
    p.blob(202, 128, 14, 14, bk)
    ceye(p, 204, 124, 10, 11, "#101010")
    antenna(p, [(212, 118), (226, 86), (240, 50), (246, 24)], "beads", "#3a3634", size=5.2)
    wing(p, (152, 112), (50, 64), 32, "#b8b8bc", .55, 3, bend=.05)
    lg.near(p)


# ======================================================================================================================
# insects -- top view: dragonfly, butterflies, moths
# ======================================================================================================================
@bug("dragonfly", "Dragonfly", note=TOP)
def dragonfly(p):
    # a hawker seen from above: four long clear wings straight out, a dark spot (pterostigma) near each tip; a head
    # nearly all eye, a striped thorax, a long thin abdomen ringed dark, spotted blue and green
    bl, gr, bk = "#3a8ad0", "#7ac03a", "#1e2a24"
    with mirrored(p):
        for base, tip, w in (((134, 84), (248, 66), 26), ((134, 96), (246, 116), 28)):
            d = wing(p, base, tip, w, GLASS, .6, 4, bend=-.02, vein_col="#6a8090", cells=5)
            ux, uy = tip[0] - base[0], tip[1] - base[1]
            p.path(ellipse_d(base[0] + ux * .88, base[1] + uy * .88 - w * .3, 5, 2.5, math.degrees(math.atan2(uy, ux)), n=8), "#3a2a1a", line=False)
    tb = Tube([(128, 100), (128, 160), (128, 248)], [7, 5, 4.5], k=4, ends=(False, False))
    with painted(p, tb.d, bk):
        for i in range(8):
            s = .04 + i * .12
            p.path(tb.band_d(s, s + .06, -.9, -.1), bl, line=False)
            p.path(tb.band_d(s, s + .06, .1, .9), bl, line=False)
    th = ellipse_d(128, 86, 15, 22)
    with painted(p, th, "#4a5a2a"): p.stroke("M118,70 l4,30 M138,70 l-4,30", gr, 4)
    for sx in (-1, 1):
        ceye(p, 128 + sx * 10, 56, 12, 11, bl)
    p.blob(128, 66, 8, 5, "#4a5a2a")


def _veins(p, root, ends, col, w=1.6):
    p.stroke("".join("M%s,%s L%s,%s " % (f(root[0]), f(root[1]), f(x), f(y)) for x, y in ends), col, w)


@bug("apollo", "Apollo", note=TOP)
def apollo(p):
    # rounded, semi-translucent white wings, glassy grey toward the forewing's edge; black spots on the forewing; two
    # red eyespots ringed black on each hindwing; a dusky black-haired base; a black furry body
    wh, bk, red = "#f4f2ea", "#1e1c1a", "#d8282a"
    fw = [(132, 86), (166, 56), (214, 40), (242, 46), (246, 66), (232, 104), (206, 130), (168, 132), (136, 110)]
    hw = [(134, 110), (176, 118), (210, 140), (218, 172), (204, 204), (170, 216), (142, 198), (132, 150)]
    def fpat(p):
        p.path(smooth([(222, 30), (256, 40), (256, 110), (222, 124), (214, 90), (228, 60)]), "#c8cac8", line=False, opacity=.8)
        for x, y, r in ((168, 74, 8), (196, 64, 9), (200, 96, 6), (176, 118, 7), (226, 70, 4)):
            p.circle(x, y, r, bk, line=False)
        p.blob(132, 96, 14, 24, "#5a5a58", line=False, opacity=.6)
        _veins(p, (132, 92), [(214, 40), (242, 50), (246, 66), (232, 104), (206, 130), (170, 132)], "#b8b8b4", 1.2)
    def hpat(p):
        p.blob(136, 150, 20, 44, "#4a4a48", line=False, opacity=.7)
        for x, y, r in ((176, 140, 13), (192, 178, 11)):
            p.circle(x, y, r, red, line=bk, width=4)
            p.circle(x - 2, y - 1, r * .3, WHITE, line=False)
        _veins(p, (134, 120), [(210, 140), (218, 172), (204, 204), (170, 216)], "#b8b8b4", 1.2)
    lep(p, fw, hw, wh, wh, fpat, hpat, body=bk, fw_line="#5a5a58", hw_line="#5a5a58", ant="club", fur="#3a3836")


@bug("atlas-moth", "Atlas moth", note=TOP)
def atlas_moth(p):
    # huge rust red-brown wings, each with a big triangular translucent window ringed black; a white-and-black line
    # crossing every wing; the forewing tips hooked and patterned like a snake's head (yellow with a black eye); a broad
    # pale buff band along the hindwing's edge with a wavy dark line; feathery antennae
    rust, buff = "#a84a26", "#e8c88a"
    fw = [(132, 84), (164, 64), (210, 46), (238, 30), (250, 34), (246, 56), (232, 72), (226, 98), (210, 124), (168, 132), (136, 110)]
    hw = [(134, 110), (176, 122), (216, 138), (236, 166), (230, 196), (196, 220), (158, 222), (140, 196), (132, 150)]
    def fpat(p):
        p.path(smooth([(214, 30), (256, 20), (256, 70), (234, 80), (222, 62)]), "#e8c048", line=False)
        p.circle(240, 48, 5, "#1a1414", line=False)
        p.stroke(open_d([(222, 74), (212, 54), (216, 36)]), "#5a2a14", 3)
        p.stroke(open_d([(150, 70), (176, 106), (210, 120)]), WHITE, 4)
        p.stroke(open_d([(150, 68), (174, 102), (208, 116)]), "#2a1a14", 2)
        p.path(poly([(176, 76), (196, 72), (184, 96)]), "#f4ecd8", line="#1a1414", width=3)
        p.path(smooth([(204, 124), (226, 98), (240, 130), (220, 140)]), buff, line=False)
        p.stroke(open_d([(208, 128), (226, 108), (234, 132)]), "#6a2a14", 2)
    def hpat(p):
        p.path(smooth([(240, 150), (240, 210), (200, 232), (150, 232), (150, 206), (192, 202), (222, 180)]), buff, line=False)
        p.stroke(open_d([(152, 210), (170, 202), (186, 208), (202, 196), (216, 184), (226, 168)]), "#5a2a14", 2.4)
        p.stroke(open_d([(140, 130), (172, 148), (200, 152)]), WHITE, 4)
        p.stroke(open_d([(140, 128), (172, 145), (200, 149)]), "#2a1a14", 2)
        p.path(poly([(170, 158), (188, 158), (176, 176)]), "#f4ecd8", line="#1a1414", width=3)
    lep(p, fw, hw, rust, rust, fpat, hpat, body="#8a3a1e", fur="#b05a2e", ant="feather", ant_col="#8a5a2a", ant_len=.6,
        ant_size=6, abd_len=54, abd_w=9, top=72)


@bug("birdwing", "Common birdwing", note=TOP)
def birdwing(p):
    # a giant swallowtail: long narrow velvet-black forewings streaked grey-white between the veins; small rounded
    # golden-yellow hindwings with black veins and a black border with black spots; the body black, the abdomen yellow
    bk, gold = "#1e1a1a", "#f0c418"
    fw = [(132, 80), (172, 54), (220, 32), (248, 26), (246, 46), (228, 78), (196, 108), (164, 118), (136, 104)]
    hw = [(134, 106), (168, 112), (196, 128), (210, 156), (198, 190), (172, 206), (148, 200), (136, 160)]
    def fpat(p):
        for a, b in (((150, 80), (228, 40)), ((152, 90), (232, 58)), ((154, 100), (220, 80)), ((156, 108), (204, 100))):
            p.stroke(open_d([a, lp(a, b, .5), b]), "#a8a4a0", 3.4)
        _veins(p, (132, 86), [(248, 28), (240, 52), (228, 78), (196, 108)], "#000", 1.4)
    def hpat(p):
        p.path(smooth([(196, 116), (230, 150), (214, 212), (160, 226), (150, 196), (182, 184), (196, 156)]), bk, line=False)
        for x, y in ((188, 140), (190, 168), (172, 188)):
            p.circle(x, y, 6, bk, line=False)
        _veins(p, (134, 110), [(196, 128), (206, 156), (196, 186), (172, 204)], "#4a3a10", 1.6)
        p.blob(136, 140, 10, 34, bk, line=False)
    lep(p, fw, hw, bk, gold, fpat, hpat, body=bk, abd="#e8c020", ant="club", abd_len=62, fw_line="#000",
        mark=lambda p, d, y0, L: p.stroke("".join("M110,%s l40,0 " % f(y0 + 10 + i * 12) for i in range(4)), "#3a2a10", 2))


@bug("blue-tiger", "Blue tiger", note=TOP)
def blue_tiger(p):
    # dark brown-black, streaked and spotted pale blue: broad blue streaks out from the wing roots between the veins,
    # rows of pale blue spots toward the margins
    dk, pb = "#2a2420", "#a8d0e8"
    fw = [(132, 84), (166, 58), (212, 42), (242, 46), (244, 66), (232, 100), (206, 126), (168, 130), (136, 110)]
    hw = [(134, 112), (176, 120), (210, 142), (220, 172), (206, 204), (170, 216), (142, 198), (132, 150)]
    def fpat(p):
        p.path(leaf_d((140, 96), (196, 70), 14), pb, line=False)
        p.path(leaf_d((146, 108), (194, 108), 12), pb, line=False)
        p.path(leaf_d((150, 118), (186, 124), 8), pb, line=False)
        stamp(p, ellipse_d(0, 0, 4.2, 3.2, 0, n=8), [(206, 58), (220, 66), (226, 82), (212, 92), (198, 104), (228, 52), (236, 70), (232, 96), (216, 112)], pb)
    def hpat(p):
        for a, b, w in (((136, 120), (196, 140), 12), ((138, 132), (198, 168), 14), ((138, 146), (184, 192), 12), ((136, 160), (156, 200), 9)):
            p.path(leaf_d(a, b, w), pb, line=False)
        for x, y in ((212, 160), (214, 182), (202, 200), (184, 210), (164, 212)):
            p.circle(x, y, 3.6, pb, line=False)
    lep(p, fw, hw, dk, dk, fpat, hpat, body="#1e1a18", ant="club",
        mark=lambda p, d, y0, L: stamp(p, circle_d(2), [(124 + (i % 2) * 8, y0 + 6 + i * 6) for i in range(8)], WHITE))


@bug("brimstone", "Brimstone", note=TOP)
def brimstone(p):
    # the male: sulphur yellow, a small orange spot in the middle of each wing, the forewing's tip hooked like a leaf's
    # and the hindwing pointed too
    yel, org = "#f0e040", "#f08a1e"
    fw = [(132, 84), (170, 58), (214, 38), (246, 30, 0), (238, 62), (228, 96), (208, 124), (168, 130), (136, 110)]
    hw = [(134, 112), (176, 120), (210, 140), (222, 170, 0), (208, 196), (172, 214), (144, 200), (132, 150)]
    def fpat(p):
        p.circle(192, 84, 5, org, line=False)
        _veins(p, (132, 92), [(240, 40), (236, 66), (226, 98), (204, 124), (170, 130)], shade(yel, -.15), 1.4)
    def hpat(p):
        p.circle(186, 158, 6, org, line=False)
        _veins(p, (134, 118), [(208, 140), (220, 170), (204, 198), (172, 212)], shade(yel, -.15), 1.4)
    lep(p, fw, hw, yel, yel, fpat, hpat, body="#4a4a30", fur="#9a9a6a", ant="club", ant_col="#c87a7a", fw_line="#8a8a2a", hw_line="#8a8a2a")


@bug("butterfly", "Red admiral", note=TOP)
def butterfly(p):
    # velvet black-brown; an oblique scarlet band across each forewing and white spots at its tip; a scarlet border
    # round the hindwing dotted black, a blue spot at its lower corner
    bk, red = "#24201e", "#e0301e"
    fw = [(132, 84), (166, 56), (214, 38), (242, 42), (246, 62), (232, 100), (208, 126), (168, 130), (136, 110)]
    hw = [(134, 112), (176, 120), (210, 142), (220, 172), (206, 204), (170, 216), (142, 198), (132, 150)]
    def fpat(p):
        p.stroke(open_d([(174, 44), (190, 70), (203, 97), (212, 128)]), red, 19)
        for x, y, r in ((216, 48, 4.5), (230, 50, 4), (238, 64, 3.6), (224, 62, 3.4), (232, 80, 3.4)):
            p.circle(x, y, r, WHITE, line=False)
        p.blob(150, 100, 14, 22, "#3a2a24", line=False, opacity=.6)
    def hpat(p):
        p.path(smooth([(216, 150), (224, 178), (208, 214), (166, 224), (162, 206), (194, 196), (204, 168)]), red, line=False)
        for x, y in ((210, 176), (200, 196), (182, 206)):
            p.circle(x, y, 3.2, bk, line=False)
        p.blob(166, 212, 6, 4, "#3a6ac8", line=False)
    lep(p, fw, hw, bk, bk, fpat, hpat, body="#2a2420", ant="club", ant_col="#2a2420")


@bug("cabbage-white", "Large white", note=TOP)
def cabbage_white(p):
    # white, the forewing's tip black, two black spots on the forewing (the female); a smudge on the hindwing's
    # leading edge; the body black, grey-haired
    wh, bk = "#f6f4ee", "#24201e"
    fw = [(132, 84), (166, 56), (214, 40), (242, 44), (246, 62), (232, 100), (208, 126), (168, 130), (136, 110)]
    hw = [(134, 112), (176, 120), (210, 140), (220, 170), (206, 202), (170, 214), (142, 198), (132, 150)]
    def fpat(p):
        p.path(smooth([(204, 30), (256, 30), (256, 100), (238, 96), (232, 72), (214, 56)]), bk, line=False)
        p.circle(196, 92, 7, bk, line=False)
        p.circle(186, 116, 6, bk, line=False)
        p.blob(136, 96, 10, 16, "#8a8a88", line=False, opacity=.6)
    def hpat(p):
        p.blob(174, 120, 8, 4, "#4a4a48", line=False, opacity=.8)
        p.blob(136, 140, 8, 20, "#8a8a88", line=False, opacity=.5)
    lep(p, fw, hw, wh, wh, fpat, hpat, body=bk, fur="#6a6866", ant="club", fw_line="#6a6a68", hw_line="#6a6a68",
        ant_col="#3a3836")


@bug("deaths-head-hawkmoth", "Death's-head hawkmoth", note=TOP)
def deaths_head(p):
    # long narrow forewings, dark brown mottled ochre and black; yellow hindwings with two black bands; a thick body:
    # the thorax with the pale skull mark, the abdomen yellow banded black with a blue-grey stripe down its middle
    br, yel = "#4a3626", "#f0b82a"
    fw = [(132, 82), (170, 62), (214, 48), (248, 50, 0), (238, 70), (210, 96), (176, 112), (140, 108)]
    hw = [(136, 104), (168, 108), (196, 120), (208, 140), (192, 162), (162, 168), (140, 150)]
    def fpat(p):
        for x, y, rx, ry in ((172, 80, 18, 6), (206, 70, 14, 5), (190, 96, 16, 5), (228, 60, 8, 4)):
            p.blob(x, y, rx, ry, "#a88a5a", rot=-14, line=False, opacity=.8)
        p.stroke(open_d([(150, 70), (166, 100), (190, 106)]), "#1e1610", 3)
        p.stroke(open_d([(196, 56), (210, 84), (226, 82)]), "#1e1610", 3)
        p.circle(186, 82, 3, "#f0e0b0", line=False)
    def hpat(p):
        p.stroke(open_d([(150, 108), (186, 120), (200, 140)]), "#1e1610", 6)
        p.stroke(open_d([(144, 136), (172, 152), (196, 156)]), "#1e1610", 6)
    def mark(p, d, y0, L):
        for i in range(6):
            p.path(poly([(100, y0 + 4 + i * 9), (156, y0 + 4 + i * 9), (156, y0 + 9 + i * 9), (100, y0 + 9 + i * 9)]), "#1e1610", line=False)
        p.path(poly([(124, y0), (132, y0), (132, y0 + L), (124, y0 + L)]), "#7a86a0", line=False)
    ty = lep(p, fw, hw, br, yel, fpat, hpat, body="#3a2a1e", abd=yel, fur="#3a2a1e", ant="thread", ant_len=.6,
             abd_len=70, abd_w=12, thorax_r=(13, 18), head_r=9, mark=mark, top=66)
    # the skull on the thorax
    p.blob(128, ty - 2, 8, 7, "#e8d8a0", line=False)
    p.circle(125, ty - 3, 2, "#3a2a1e", line=False); p.circle(131, ty - 3, 2, "#3a2a1e", line=False)


@bug("fritillary", "Dark green fritillary", note=TOP)
def fritillary(p):
    # tawny orange chequered with black: rows of black spots and bars, black chevrons round the margin, the bases
    # dusky
    org, bk = "#e8862a", "#2a1a12"
    fw = [(132, 84), (166, 56), (214, 40), (242, 44), (246, 62), (232, 100), (208, 126), (168, 130), (136, 110)]
    hw = [(134, 112), (176, 120), (210, 140), (220, 170), (206, 202), (170, 214), (142, 198), (132, 150)]
    def fpat(p):
        p.blob(136, 98, 14, 22, "#6a4a2a", line=False, opacity=.8)
        stamp(p, "M-6,0 q6,-6 12,0 q-6,4 -12,0Z", [(160, 80), (172, 72), (166, 96), (180, 100), (190, 82), (200, 70), (210, 100), (198, 114), (222, 86), (176, 118)], bk)
        stamp(p, circle_d(4), [(214, 56), (226, 72), (232, 92), (222, 110), (204, 122), (184, 126)], bk)
        stamp(p, "M-5,0 l5,-5 l5,5", [(230, 50), (240, 68), (238, 88), (230, 106), (212, 124)], "none", line=bk, width=2.6)
    def hpat(p):
        p.blob(140, 150, 16, 40, "#6a5a3a", line=False, opacity=.8)
        stamp(p, "M-6,0 q6,-6 12,0 q-6,4 -12,0Z", [(166, 132), (178, 150), (190, 140), (196, 164), (180, 178), (162, 168)], bk)
        stamp(p, circle_d(4), [(206, 160), (204, 184), (188, 200), (168, 206)], bk)
        stamp(p, "M-5,0 l5,-5 l5,5", [(216, 170), (212, 192), (196, 210), (174, 216)], "none", line=bk, width=2.6)
    lep(p, fw, hw, org, org, fpat, hpat, body="#4a3a2a", fur="#7a6a4a", ant="club", fw_line=outline(org))


@bug("garden-tiger-moth", "Garden tiger moth", note=TOP)
def garden_tiger(p):
    # the forewings cream crossed by a bold chocolate-brown network; the hindwings orange-red with big blue-black
    # spots; the thorax brown with a red collar, the abdomen orange banded black
    cr, ch, org = "#f2e8d2", "#5a3420", "#e84a1e"
    fw = [(132, 82), (166, 58), (210, 44), (238, 48), (242, 68), (226, 100), (200, 122), (164, 126), (136, 108)]
    hw = [(134, 110), (172, 118), (204, 138), (214, 166), (200, 198), (168, 208), (142, 194), (132, 150)]
    def fpat(p):
        p.path(smooth([(134, 60), (170, 60), (172, 74), (150, 80), (140, 96), (130, 96)]), ch, line=False)
        p.path(smooth([(160, 100), (176, 78), (196, 66), (210, 80), (196, 96), (184, 120), (164, 122)]), ch, line=False)
        p.path(smooth([(194, 104), (210, 88), (230, 86), (228, 104), (210, 118)]), ch, line=False)
        p.path(smooth([(196, 48), (226, 46), (236, 60), (218, 70), (204, 62)]), ch, line=False)
        p.path(smooth([(140, 110), (156, 108), (158, 126), (140, 126)]), ch, line=False)
    def hpat(p):
        for x, y, r in ((180, 140, 11), (196, 172, 10), (166, 186, 9), (154, 154, 7)):
            p.circle(x, y, r, "#1e2234", line=False)
        p.blob(136, 140, 6, 22, "#3a2a2a", line=False, opacity=.6)
    lep(p, fw, hw, cr, org, fpat, hpat, body="#5a3420", abd=org, fur=ch, ant="thread", ant_len=.7, fw_line=outline(ch),
        mark=lambda p, d, y0, L: stamp(p, circle_d(3.2), [(128, y0 + 10 + i * 11) for i in range(5)], "#1e1a1a"))
    p.path(smooth([(116, 92), (140, 92), (138, 100), (118, 100)]), "#d8301e", line=False)


# ======================================================================================================================
# worms, larvae, centipede
# ======================================================================================================================
@bug("caterpillar", "Monarch caterpillar")
def caterpillar(p):
    # a plump smooth tube ringed black, yellow and white on every segment; a small round striped head; short black
    # true legs, stubby prolegs; a pair of black filaments at each end
    wh, bk, yel = "#f2f0e6", "#141414", "#f0c61a"
    p.shadow(128, 230, h=8)
    spine = [(222, 202), (196, 192), (160, 188), (120, 188), (80, 193), (48, 202), (22, 210)]
    tb = Tube(spine, [17, 20, 22, 22, 21, 18, 12], k=4, ends=(False, False))
    # legs (under the body): three pairs of short pointed true legs, then stubby prolegs
    for x in (206, 194, 182):
        p.path(limb_d((x, 214), (x + 4, 230), 6, 3), bk, width=2)
    for x in (130, 112, 94, 76, 30):
        p.path(smooth([(x - 7, 212), (x + 7, 212), (x + 5, 226), (x - 5, 226)], t=.5), "#d8d6cc", line="#2a2a2a", width=2)
        p.path(smooth([(x - 6, 225), (x + 6, 225), (x + 5, 231), (x - 5, 231)], t=.5), "#2a2a2a", width=1.6)
    # filaments
    for a, b in (((200, 170), (222, 130)), ((194, 172), (232, 140)), ((44, 184), (22, 150)), ((50, 184), (34, 146))):
        p.stroke(open_d([a, lp(a, b, .5), b]), bk, 3)
    p.path(tb.d, wh)
    with clipd(p, tb.d):
        for i in range(10):
            s = .04 + i * .096
            p.path(tb.band_d(s, s + .032), bk, line=False)
            p.path(tb.band_d(s + .046, s + .074), yel, line=False)
        p.path(tb.strip_d(0, 1, .7, 1.4), shade(wh, -.3), line=False, opacity=.5)
    p.path(tb.d, "none", line=outline(bk))
    hd = ellipse_d(232, 208, 15, 15)
    with painted(p, hd, wh, line=outline(bk)):
        p.stroke("M222,186 l-6,34 M236,186 l-4,36", bk, 4)
        p.stroke("M228,186 l-4,36", yel, 3)
    p.circle(240, 216, 2.4, bk, line=False)


@bug("centipede", "Brown centipede", note="seen from above")
def centipede(p):
    # flat and glossy chestnut: fifteen pairs of legs, one to each trunk segment, sticking out sideways; the back plates
    # alternately long and short; long many-jointed antennae; the poison claws under the head; long last legs
    ch = "#a0562a"
    spine = [(230, 64), (190, 70), (150, 96), (120, 140), (96, 176), (60, 196), (24, 200)]
    tb = Tube(spine, [10, 13, 13, 13, 13, 12, 8], k=5, ends=(False, False))
    s = ""
    lc = shade(ch, .15)
    for i in range(15):
        u = .06 + i * .062
        for k in (-1, 1):
            a = tb.at(u, k * .7)
            b = tb.at(u, k * 2.7)
            mid = tb.at(u - .015, k * 2.1)
            s += open_d([a, (mid[0], mid[1]), (b[0] - 6, b[1] + 6)], t=.6) + " "
    p.stroke(s, outline(lc), 5.2)
    p.stroke(s, lc, 2.6)
    # last legs trailing
    for k in (-1, 1):
        a = tb.at(.985, k * .5)
        p.stroke(open_d([a, (a[0] - 20, a[1] + k * 10), (a[0] - 34, a[1] + k * 24)]), outline(lc), 4.6)
        p.stroke(open_d([a, (a[0] - 20, a[1] + k * 10), (a[0] - 34, a[1] + k * 24)]), lc, 2.2)
    with painted(p, tb.d, ch):
        rings(p, tb, [.05 + i * .062 for i in range(15)], shade(ch, -.4), 2, 1.4)
        p.path(tb.strip_d(0, 1, -.5, -.1), WHITE, line=False, opacity=.25)
    p.path(ellipse_d(236, 62, 14, 12, -10), shade(ch, -.12))
    for k in (-1, 1):
        p.path(smooth([(240, 62 + k * 8), (250, 60 + k * 4), (248, 58, 0)]), "#3a1a0a", width=1.6)
    antenna(p, [(244, 58), (240, 30), (210, 14), (176, 14)], "thread", shade(ch, .1), w=2.6)
    antenna(p, [(244, 68), (248, 96), (244, 130), (230, 156)], "thread", shade(ch, .1), w=2.6)


@bug("earthworm", "Earthworm")
def earthworm(p):
    # a long smooth ringed tube, pinkish brown, darker and redder at the front; the clitellum, a thick orange-pink
    # saddle a third of the way back; the tail end flattened
    pk = "#c87a70"
    p.shadow(128, 230, h=8)
    spine = [(244, 168), (214, 150), (184, 156), (160, 186), (130, 210), (94, 204), (70, 178), (44, 170), (22, 186), (14, 212)]
    tb = Tube(spine, [7, 10, 11, 11, 11, 11, 10, 10, 9, 6], k=5, ends=(False, False))
    with painted(p, tb.d, pk):
        p.path(tb.band_d(0, .25), "#b05a52", line=False, opacity=.7)
        p.path(tb.band_d(.22, .32), "#e0907a", line=False)
        rings(p, tb, [i * .018 for i in range(1, 56)], shade(pk, -.25), 1.2, 1.4)
        p.path(tb.strip_d(0, 1, -.7, -.3), WHITE, line=False, opacity=.3)
