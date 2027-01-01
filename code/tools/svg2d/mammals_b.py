"""mammals_b.py -- the 2D mammals, second batch (dog .. lemur), drawn on quadlib's anatomy plus quadlib2's builders
(quad: a whole standing quadruped; hop_leg, quills, fringe, ringed, palm_antler, scutes). Side view facing right,
standing on GROUND, two or three tones, patterns clipped to the body (core.py THE LOOK)."""
import random, re
from core import GROUND, asset, shade, mix, outline
from quadlib import rsmooth as smooth
from quadlib import (HEADS, spiral_horn, locks, ragged, brow, leg, legs4, foot, Frame, head, ear, round_ear, horn, antler,
                     tail, strand, strand_d, spots, rosettes, stripes, bands, blotches, clipped, restroke, contour, dot,
                     oval, lerp, torso, neck_pts, primate_body, claw_col, HOOF, CLAW, NOSE)
from quadlib2 import (quad, hair_tail, under, drop_ear, fringe, quills, whiskers, hop_leg, ringed, palm_antler, scutes,
                      branch, rosettes2, small, spots2, blotches2, strokes, spines, inside, open_spiral)

G = GROUND
M = "animals/mammals/"
K = "creatures/mammals/"


_D = re.compile(r'd="([^"]*)"')
_NUM = re.compile(r"-?\d+\.\d+")


def _lean(s):
    """whole-pixel numbers in a big path's d (a 256 box with 3 px outlines does not need tenths); small paths (claws,
    whiskers, glints) keep theirs"""
    def one(m):
        d = m.group(1)
        v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", d)]
        if len(v) < 8: return m.group(0)
        xs, ys = v[0::2], v[1::2]
        if max(xs) - min(xs) < 24 and max(ys) - min(ys) < 24: return m.group(0)
        return 'd="%s"' % _NUM.sub(lambda n: str(round(float(n.group()))), d)
    return _D.sub(one, s)


FEET = "#f2c8bf"          # (the small mammals' pale pink feet; see below)
FEET_FAR = shade(FEET, -.12)
FEET_LINE = "#4a3a34"
_STROKE = re.compile(r'<path d="([^"]*)" (fill="none" stroke=[^>]*)/>$')
_CLIP = re.compile(r'<clipPath id="(\w+)">(.*)</clipPath>$')


def _compact(p):
    """the picture written leaner, drawing the same: whole-pixel numbers in big paths; runs of line-only paths with the
    same stroke merged into one path (a horn's ridge rings, hatching); repeated elements dropped; clip paths with the
    same shape shared"""
    out = []
    for e in (_lean(e) for e in p.out):
        for c in (FEET, FEET_FAR):
            if 'fill="%s" stroke="%s"' % (c, outline(c)) in e:
                e = e.replace('stroke="%s"' % outline(c), 'stroke="%s"' % FEET_LINE)
        if out and e == out[-1] and not e.startswith("<g") and not e.startswith("</"): continue
        m1, m2 = _STROKE.match(e), out and _STROKE.match(out[-1])
        if m1 and m2 and m1.group(2) == m2.group(2):
            out[-1] = '<path d="%s %s" %s/>' % (m2.group(1), m1.group(1), m1.group(2)); continue
        out.append(e)
    seen, alias, defs = {}, {}, []
    for e in (_lean(e) for e in p.defs):
        m = _CLIP.match(e)
        if m and m.group(2) in seen: alias[m.group(1)] = seen[m.group(2)]; continue
        if m: seen[m.group(2)] = m.group(1)
        defs.append(e)
    if alias:
        out = [re.sub(r'url\(#(\w+)\)', lambda u: "url(#%s)" % alias.get(u.group(1), u.group(1)), e) for e in out]
    p.out[:], p.defs[:] = out, defs


def mam(id_, title, note=None, dx=0, dy=0, s=1.0):
    """register animals/mammals/<id_> (its 3-D key creatures/mammals/<id_>); dx, dy shift the whole picture, s scales it
    about the middle of the ground line (a big-antlered or tall beast drawn smaller to fit the box)"""
    def wrap(fn):
        def draw(p):
            if not (dx or dy or s != 1): fn(p)
            else:
                tr = "translate(%d,%d)" % (dx, dy)
                if s != 1: tr += " translate(128,%d) scale(%s) translate(-128,-%d)" % (G, s, G)
                with p.group(tr): fn(p)
            _compact(p)
        asset(M + id_, title, three_d=K + id_, **({"note": note} if note else {}))(draw)
        return fn
    return wrap


def line(p, pts, col, w=2.2):
    p.stroke(smooth(pts, closed=False), col, w)


def socks(p, legs, y, col):
    """dark (or white) lower legs: col below y in each near leg's outline"""
    for d in legs:
        with clipped(p, d, col):
            p.path(smooth([(0, y), (256, y), (256, 240), (0, 240)], t=0), col, line=False)


# ==== horses ================================================================================================================
def _equid(p, fur, *, mane_c, F, legs=(166, 140, 70, 136, 172, 78), rump=(52, 110), withers=(150, 98), chest=(188, 142),
           belly=152, wf=26, wh=34, low=(9, 10), tail_pts=None, tail_w=(10, 9), tail_c=None, tuft=None, pattern=None,
           near_pat=None, hk=None, ears=None, upright=False, far=None, tail_fn=None):
    h = quad(p, fur, ftop=legs[:2], htop=legs[2:4], ffx=legs[4], hfx=legs[5], rump=rump, withers=withers, chest=chest,
             belly=belly, F=F, kind="equid", hk=hk, back=[(100, withers[1] + 8)], tuck=2, crest=6, wf=wf, wh=wh,
             lowf=low[0], lowh=low[1], hock=.42, foot_="hoof", far=far, tail_pts=tail_pts, tail_w=tail_w,
             tail_col=tail_c or mane_c, tuft=tuft, tuft_len=16, shadow=(122, 188), pattern=pattern, near_pat=near_pat,
             behind=lambda F: ears(F) if ears else None, eye=False, nose=False, tail_fn=tail_fn)
    k = h["k"]
    nape = F(.06, -k["hs"] * .5)
    crest = [(withers[0] + 6, withers[1] - 2), lerp((withers[0], withers[1] - 6), nape, .5), (nape[0] + 2, nape[1] - 2)]
    if upright:   # a short brush standing up off the crest (donkey, zebra)
        p.shape(fringe(crest[::-1], 9, n=10, seed=2, jag=.3), mane_c, t=.6)
    else:         # a long mane falling down the near side of the neck
        p.shape(fringe(crest, 16, n=9, seed=3, jag=.4), mane_c, t=.6)
    return h


@mam("horse", "Horse", note="a bay: red-brown with black mane, tail and lower legs")
def horse(p):
    """a bay horse: long legs, a deep chest, the arched neck flowing up from the withers, a long head carried
    nose-down; red-brown with the black mane, the long black tail, black lower legs; a white star"""
    bay, blk = "#9a5a30", "#2a201c"
    F = Frame(190, 56, 64, 56)

    def ears(F):
        ear(p, F(.1, -.2), F(.0, -.62), 10, shade(bay, -.2))
    h = _equid(p, bay, mane_c=blk, F=F, tail_fn=lambda: hair_tail(p, (50, 112), (24, 200), 20, blk, bend=.08),
               far=shade(bay, -.28), near_pat=lambda L: socks(p, L, 196, blk), ears=ears)
    ear(p, F(.14, -.2), F(.1, -.66), 11, bay, inner=blk)
    p.shape(fringe([F(.12, -.2), F(.2, -.24)], 9, n=3, seed=4), blk, t=.6)
    p.eye(*F(.3, -.12), 3.2, iris="#2a1a10")
    oval(p, *F(.94, -.06), 2.6, 2, "#3a2418", line=False)


@mam("donkey", "Donkey")
def donkey(p):
    """the donkey: smaller and stockier than the horse, a big heavy head, VERY long upright ears dark-edged; grey-dun with
    the dark stripe down the back and the cross over the shoulders, a pale muzzle, eye ring and belly; a short upright
    brush mane; a thin cow-like tail with a dark tuft"""
    dun, dark, pale = "#9a8e82", "#4a4038", "#ece6dc"
    F = Frame(182, 92, 64, 50)

    def pat(b):
        under(p, 166, pale, slope=-8)
        p.path(strand_d([(54, 116), (100, 106), (150, 104), (170, 84), (184, 72)], (6, 5)), dark, line=False)
        p.path(strand_d([(150, 106), (144, 130), (140, 150)], (6, 3)), dark, line=False)

    def ears(F):
        ear(p, F(.08, -.2), F(-.2, -1.1), 16, shade(dun, -.2), inner=dark)
    h = _equid(p, dun, mane_c=dark, F=F, legs=(160, 154, 74, 150, 166, 80), rump=(54, 120), withers=(146, 110),
           chest=(186, 156), belly=166, wf=26, wh=32, low=(10, 11), tail_pts=[(54, 122), (46, 142), (44, 178)], tail_w=(5, 4),
           tail_c=dun, tuft=dark, pattern=pat, ears=ears, upright=True, hk=dict(hs=.32, jd=.4), far=shade(dun, -.25))
    with clipped(p, h["d"], dun):
        p.path(F.d([(.72, -.5), (1.2, -.5), (1.2, .7), (.72, .7)]), pale, line=False)
    ear(p, F(.14, -.22), F(.04, -1.14), 17, dun, inner=dark)
    p.eye(*F(.3, -.12), 3.2, ring=pale)
    oval(p, *F(.95, -.04), 2.6, 2, "#5a4a40", line=False)


# ==== antelopes, goats, deer, giraffe =========================================================================================
@mam("eland", "Common eland")
def eland(p):
    """the largest antelope, ox-like: a heavy deep body, the hump over the shoulders, the pendulous DEWLAP -- a shallow
    fold from the chin to between the forelegs, a dark tuft on its front edge; tawny-fawn with thin white stripes down
    the flanks, a dark forehead tuft; thick-based straight horns angled back with a tight spiral keel; a tufted tail"""
    fur, white, dark, hc = "#c39a6a", "#f2ead8", "#5a4030", "#4a3e34"
    F = Frame(184, 96, 50, 40)

    def pat(b):
        for x in range(94, 150, 11): line(p, [(x, 112), (x - 2, 136), (x - 4, 158)], white, 2)
        under(p, 168, shade(fur, .3), slope=-6)

    def horns(base, c, w):
        spiral_horn(p, [base, (base[0] - 16, base[1] - 27), (base[0] - 32, base[1] - 54)], w, c, turns=2.2, amp=2.4, rings=4)

    def behind(F):
        horns(F(.12, -.28), shade(hc, .15), 10)
        ear(p, F(.08, -.14), F(-.3, -.36), 14, fur, inner=white)
    h = quad(p, fur, ftop=(164, 150), htop=(68, 146), ffx=170, hfx=78, rump=(46, 122), withers=(146, 104),
             chest=(188, 160), belly=168, F=F, kind="cervid", back=[(98, 116)], sag=4, hump=10, crest=2, wf=28, wh=36,
             lowf=9, lowh=10, tail_pts=[(48, 124), (42, 142), (42, 164)], tail_w=(5, 4), tuft=dark, shadow=(124, 186),
             pattern=pat, behind=behind, hk=dict(jd=.32), eye=False)
    # the dewlap: a shallow fold of skin along the throat line from the chin to the chest (no lower than the elbow),
    # a fringe of dark hair on its front edge
    c0, c1 = F(.36, .28), (188, 160)
    P = lambda t, o: (c0[0] + (c1[0] - c0[0]) * t + o, c0[1] + (c1[1] - c0[1]) * t + o * .2)
    p.path(smooth([c0, P(.3, 8), P(.62, 10), P(.88, 6), c1, P(.6, -4), P(.25, -4)]), shade(fur, -.05))
    strokes(p, [(P(t, 9), (P(t, 9)[0] + 3, P(t, 9)[1] + 7)) for t in (.42, .5, .58)], dark, 3)
    p.shape([F(.16, -.3), F(.32, -.42), F(.4, -.26)], dark)
    p.eye(*F(.34, -.13), 3)
    horns(F(.2, -.3), hc, 12)


@mam("gerenuk", "Gerenuk", dx=-4, s=.9)
def gerenuk(p):
    """the giraffe-gazelle: slender, long-legged, the VERY long thin neck carried steeply up to a small wedge head with
    big rounded ears and a white eye ring; a red-brown saddle over paler fawn flanks, white belly; the buck's thick
    ridged horns curving back then hooking forward at the tips"""
    fawn, saddle, white = "#d6a873", "#a8683a", "#f4ece0"
    F = Frame(196, 40, 38, 30)

    def pat(b):
        p.path(smooth([(40, 144), (100, 146), (150, 142), (164, 124), (160, -20), (20, -20)]), saddle, line=False)
        under(p, 162, white, slope=-6)

    def behind(F):
        ear(p, F(.1, -.1), F(-.32, -.46), 20, shade(fawn, -.2), inner=white)
    h = quad(p, fawn, ftop=(164, 150), htop=(78, 146), ffx=168, hfx=86, rump=(56, 128), withers=(156, 120),
             chest=(180, 152), belly=162, F=F, kind="cervid", back=[(104, 126)], tuck=6, crest=0, wf=18, wh=26, lowf=6,
             lowh=7, hock=.46, tail_pts=[(56, 130), (50, 144)], tail_w=(6, 4), tuft="#2a2420", shadow=(124, 160),
             pattern=pat, behind=behind, hk=dict(hs=.26, jd=.26, m=.4), eye=False)
    ear(p, F(.16, -.14), F(-.12, -.56), 20, fawn, inner=white)
    p.eye(*F(.36, -.12), 3, ring=white)
    b = F(.22, -.26)
    horn(p, [b, (b[0] - 6, b[1] - 16), (b[0] - 16, b[1] - 28), (b[0] - 14, b[1] - 40), (b[0] - 6, b[1] - 46)], 8, "#2e2622",
         rings=6, ring_col="#6a5e52")


@mam("giant-elk", "Giant elk", note="extinct (Pleistocene Eurasia): Megaloceros, the 'Irish elk', with the widest antlers of any deer", dx=-2, s=.8)
def giant_elk(p):
    """a heavy red-deer build with a shoulder hump and a dark neck collar; its mark the HUGE palmate antlers -- a short
    beam from the skull with one forward brow tine, then a broad flat palm rising up and back, short tines along its
    OUTER rim only; the near palm big and in front, the far one behind it, offset back and shaded"""
    fur, dark, pale, ac = "#9a6a40", "#5a3a24", "#e2cca6", "#d8c49c"
    F = Frame(194, 104, 46, 34)

    def pat(b):
        oval(p, 44, 132, 12, 18, pale, line=False)
        p.path(smooth([(166, 110), (186, 92), (220, 100), (206, 140), (190, 160), (174, 134)]), dark, line=False)
        under(p, 170, shade(fur, -.18), slope=-6)

    def rack(off, k, col):
        bx, by = F(.16, -.3)
        X = lambda dx_, dy_: (bx + off[0] + dx_ * k, by + off[1] + dy_ * k)
        beam_end = X(-8, -16)
        palm = [beam_end, X(-30, -18), X(-66, -26), X(-104, -40), X(-132, -60), X(-138, -80), X(-118, -88), X(-86, -84),
                X(-56, -72), X(-30, -54), X(-14, -34)]
        rim = [(X(-136, -76), X(-158, -78)), (X(-128, -86), X(-142, -104)), (X(-108, -88), X(-114, -110)),
               (X(-86, -84), X(-86, -106)), (X(-64, -76), X(-58, -98)), (X(-42, -64), X(-30, -82)), (X(-24, -46), X(-8, -60))]
        strand(p, [X(-2, -6), X(14, -8), X(26, -16)], (6, 2), col, tip=True)
        palm_antler(p, X(0, 0), palm, [[a, b] for a, b in rim], 10, col)

    quad(p, fur, ftop=(160, 150), htop=(68, 146), ffx=166, hfx=78, rump=(46, 122), withers=(150, 106), chest=(190, 158),
         belly=168, F=F, kind="cervid", back=[(98, 118)], tuck=4, hump=10, crest=4, wf=26, wh=34, lowf=8, lowh=9,
         hock=.44, tail_pts=[(48, 124), (44, 136)], tail_w=(8, 6), shadow=(124, 186), pattern=pat,
         behind=lambda F: (rack((-36, -6), .9, shade(ac, -.25)), ear(p, F(.12, -.16), F(-.24, -.46), 13, fur, inner=pale)))
    rack((0, 0), 1.0, ac)


@mam("giraffe", "Giraffe", s=.96)
def giraffe(p):
    """the tallest animal: long legs, the back sloping down from high withers, the VERY long neck with a short upright
    mane, a small head with two skin-covered ossicones tufted black; big chestnut patches separated by a network of
    thin pale cream lines; a thin tail with a black tassel"""
    cream, patch = "#efe0bc", "#a85e2a"
    F = Frame(190, 24, 46, 40)

    def pat(b):
        blotches2(p, b, (50, 0, 230, 170), patch, None, r=12.5, gap=23, seed=4, stretch=1.0)

    def legpat(L):
        for d in L:
            blotches2(p, d, (56, 140, 200, 190), patch, None, r=8, gap=16, seed=7)
            restroke(p, d, cream)

    def behind(F):
        for u, c in ((.1, shade(patch, -.2)), (.2, patch)):
            strand(p, [F(u, -.26), F(u - .06, -.64)], (6, 5), c)
            oval(p, *F(u - .06, -.66), 4.5, 4.5, "#2a2018")
        ear(p, F(.08, -.12), F(-.3, -.22), 11, cream, inner=shade(cream, -.2))
    h = quad(p, cream, ftop=(150, 140), htop=(80, 140), ffx=156, hfx=88, rump=(62, 114), withers=(146, 94),
             chest=(184, 138), belly=154, F=F, kind="cervid", back=[(106, 104)], tuck=4, crest=9, wf=24, wh=30, lowf=8,
             lowh=9, hock=.4, tail_pts=[(62, 116), (56, 144), (56, 172)], tail_w=(4, 3), tuft="#2a2018", tuft_len=16,
             shadow=(122, 130), pattern=pat, behind=behind, hk=dict(hs=.32, jd=.28, m=.46), eye=False,
             far=shade(cream, -.25))
    nape = F(.06, -.16)
    mid = lerp((146, 94), nape, .5)
    p.shape(fringe([nape, (mid[0] - 7, mid[1] - 6), (150, 88)], 6, n=14, seed=2, jag=.2), shade(patch, -.15), t=.5)
    with clipped(p, h["d"], cream):
        oval(p, *F(.46, -.06), 7, 5, patch, line=False)
    p.eye(*F(.36, -.12), 3.2)


@mam("goat", "Goat", note="a white billy: beard, short swept-back horns, drooping ears")
def goat(p):
    """a domestic billy goat: white, a straight back and an upright short tail, the beard under the chin, short horns
    swept back from the crown, long drooping ears held out sideways, slender legs"""
    white, hc, pink = "#f2eee4", "#9a8e7c", "#e0b8a8"

    def pat(b): under(p, 160, shade(white, -.06), slope=-4)
    F = Frame(184, 94, 42, 46)
    h = quad(p, white, ftop=(160, 148), htop=(76, 144), ffx=164, hfx=84, rump=(56, 118), withers=(150, 112),
             chest=(184, 150), belly=160, F=F, kind="cervid", back=[(104, 116)], sag=3, crest=2, wf=22, wh=30, lowf=8,
             lowh=9, hock=.42, tail_pts=[(58, 118), (52, 104), (50, 98)], tail_w=(8, 5), shadow=(122, 164), pattern=pat,
             far=shade(white, -.2), hk=dict(hs=.3, jd=.28), eye=False,
             behind=lambda F: _goat_horn(p, F(.12, -.3), 9, shade(hc, -.2)))
    _goat_horn(p, F(.2, -.32), 10, hc)
    p.leaf(F(.2, -.14), F(-.12, .26), 14, white)
    p.leaf(F(.18, -.1), F(-.04, .16), 6, pink, line=False)
    cx, cy = F(.74, .22)
    p.shape([(cx - 12, cy - 4), (cx + 2, cy - 2), (cx - 2, cy + 12), (cx - 8, cy + 24, 0), (cx - 12, cy + 8)], shade(white, -.15))
    p.eye(*F(.34, -.12), 3, iris="#6a4a14")


def _goat_horn(p, b, w, col):
    """a billy's horn: up from the crown and swept back in a curve"""
    horn(p, [b, (b[0] - 6, b[1] - 16), (b[0] - 18, b[1] - 28), (b[0] - 34, b[1] - 30)], w, col, rings=5)


@mam("greater-kudu", "Greater kudu", dx=-8, s=.88)
def greater_kudu(p):
    """the bull kudu: tall and slender, grey-brown with seven to nine thin white stripes down the flanks, a white
    chevron between the eyes, huge rounded ears, a fringe of hair along the throat; the long OPEN SPIRAL horns of two
    and a half turns rising up and back"""
    fur, white, dark = "#9c8872", "#f4efe6", "#4a4036"
    F = Frame(194, 96, 46, 36)

    def pat(b):
        for x in range(80, 160, 11): line(p, [(x, 108), (x - 3, 130), (x - 6, 156)], white, 2.6)
        p.path(strand_d([(60, 114), (110, 108), (156, 104), (180, 84)], (4, 3)), white, line=False)
        under(p, 164, shade(fur, .2), slope=-6)

    def behind(F):
        _kudu_horn(p, F(.12, -.3), shade("#5a4a3a", -.2), -10)
        ear(p, F(.1, -.14), F(-.3, -.62), 24, fur, inner=shade(fur, .4))
    h = quad(p, fur, ftop=(162, 148), htop=(72, 144), ffx=168, hfx=82, rump=(52, 120), withers=(150, 108),
             chest=(190, 152), belly=164, F=F, kind="cervid", back=[(104, 114)], tuck=6, hump=4, crest=2, wf=22, wh=30,
             lowf=7, lowh=8, hock=.46, tail_pts=[(54, 122), (48, 138), (48, 152)], tail_w=(6, 4), tuft=dark,
             shadow=(124, 170), pattern=pat, behind=behind, eye=False)
    p.shape(fringe([F(.4, .3), (196, 140), (190, 154)], 7, n=6, seed=3), dark, t=.6)
    with clipped(p, h["d"], fur):
        p.path(strand_d([F(.3, -.3), F(.42, -.12), F(.52, -.3)], (4, 4)), white, line=False)
        oval(p, *F(.82, .16), 6, 4, white, line=False)
    ear(p, F(.16, -.16), F(-.18, -.66), 26, fur, inner=shade(fur, .4))
    p.eye(*F(.34, -.12), 3)
    _kudu_horn(p, F(.2, -.3), "#5a4a3a", 0)


def _kudu_horn(p, b, col, back):
    """the kudu bull's horn: an open spiral of two and a half wide turns, rising up and a little back from the crown"""
    open_spiral(p, [b, (b[0] - 8 + back, b[1] - 34), (b[0] - 10 + back, b[1] - 68), (b[0] - 6 + back, b[1] - 96)], 10, col,
                turns=2.2, amp=13, keel=shade(col, .3))


@mam("ibex", "Alpine ibex")
def ibex(p):
    """the Alpine ibex billy: stocky, grey-brown with darker legs and flank line, a short beard, and the mark: HUGE
    scimitar horns sweeping up and back in an arc over the back, thick, with knobbed ridges along their fronts"""
    fur, dark, hc = "#8c7a62", "#4a3c2e", "#b4a68c"
    F = Frame(188, 104, 44, 30)

    def pat(b):
        p.path(strand_d([(60, 156), (120, 160), (178, 150)], (8, 8)), dark, line=False)
        under(p, 164, shade(fur, .3), slope=-4)
    quad(p, fur, ftop=(160, 154), htop=(72, 150), ffx=166, hfx=80, rump=(52, 126), withers=(146, 116), chest=(184, 160),
         belly=166, F=F, kind="cervid", back=[(100, 122)], sag=2, hump=4, crest=3, wf=26, wh=32, lowf=9, lowh=10, hock=.4,
         legcol=fur, tail_pts=[(54, 126), (48, 136)], tail_w=(7, 5), tail_col=dark, shadow=(122, 168), pattern=pat,
         near_pat=lambda L: socks(p, L, 200, dark), eye=False, hk=dict(hs=.32, jd=.3),
         behind=lambda F: (horn(p, [F(.14, -.3), F(.02, -.9), F(-.4, -1.5), F(-1.1, -1.7)], 14, shade(hc, -.25), rings=6),
                           ear(p, F(.08, -.16), F(-.24, -.3), 10, fur, inner=dark)))
    p.shape([F(.62, .24), F(.8, .2), F(.74, .48), (*F(.68, .6), 0)], dark)
    p.eye(*F(.34, -.12), 2.8, iris="#8a6a1a")
    horn(p, [F(.22, -.3), F(.16, -.94), F(-.24, -1.6), F(-.96, -1.86)], 16, hc, rings=8, ring_col="#6a5e4a")


@mam("impala", "Impala")
def impala(p):
    """the impala ram: slender, glossy red-brown back over paler fawn flanks, a white belly, the black stripe down each
    buttock and tail (the M seen from behind), black tufts on the hind heels; the long lyre horns, ridged, rising
    up and back then up and out"""
    red, fawn, white, blk = "#b4703a", "#d8a46c", "#f6efe4", "#2a2220"
    F = Frame(190, 92, 44, 36)

    def pat(b):
        p.path(smooth([(40, 132), (100, 140), (160, 138), (200, 130), (220, 200), (30, 200)]), fawn, line=False)
        under(p, 158, white, slope=-6)
        p.path(strand_d([(54, 126), (60, 142), (62, 156)], (4, 3)), blk, line=False)

    def legpat(L):
        with p.clip(L[1]): oval(p, 70, 204, 4, 6, blk, line=False)
    quad(p, red, ftop=(162, 146), htop=(76, 142), ffx=168, hfx=84, rump=(54, 120), withers=(150, 110), chest=(184, 148),
         belly=158, F=F, kind="cervid", back=[(102, 116)], tuck=8, crest=2, wf=20, wh=28, lowf=7, lowh=7, hock=.46,
         walk=5, tail_pts=[(56, 122), (50, 138)], tail_w=(7, 5), tail_col=white, shadow=(124, 164), pattern=pat,
         near_pat=legpat, eye=False,
         behind=lambda F: (horn(p, [F(.12, -.28), F(-.12, -.9), F(-.24, -1.36), F(-.06, -1.8)], 6, "#2a2420", rings=10,
                                ring_col="#6a5e52"), ear(p, F(.1, -.14), F(-.24, -.5), 13, red, inner=white)))
    p.eye(*F(.36, -.12), 3, ring=white)
    horn(p, [F(.2, -.3), F(.0, -.92), F(-.08, -1.38), F(.14, -1.82)], 7, "#3a302a", rings=10, ring_col="#7a6e62")


# ==== pachyderms, extinct giants ===============================================================================================
@mam("elephant", "African elephant", dx=-4)
def elephant(p):
    """the African bush elephant bull: highest at the shoulder, the back dipping into a saddle then sloping to the rump,
    pillar legs; the huge Africa-shaped ear hanging over the shoulder, the long trunk hanging nearly to the ground and
    curled at its tip, long curved ivory tusks"""
    skin = "#8e8680"
    p.shadow(122, 210)
    near = legs4(p, "pillar", (160, 140), (64, 140), 166, 70, skin, wf=40, wh=42)
    tail(p, [(30, 100), (24, 124), (26, 152)], 5, 3, skin, tuft=shade(skin, -.4), tuft_len=10)
    body = smooth([(30, 98), (60, 70), (100, 64), (130, 70), (160, 56), (190, 66), (206, 100), (200, 140), (176, 156),
                   (110, 162), (60, 158), (28, 130)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        under(p, 150, shade(skin, -.14), slope=-6)
    near(body)
    hd = smooth([(176, 72), (206, 50), (234, 62), (240, 96), (238, 130), (226, 138), (204, 130), (186, 108)])
    p.path(hd, skin)
    strand(p, [(232, 118), (238, 150), (234, 184), (238, 204), (248, 204)], (24, 10), skin)
    for y in (140, 156, 172, 188): line(p, [(228, y), (244, y + 1)], shade(skin, -.3), 1.4)
    horn(p, [(226, 128), (236, 152), (248, 166), (254, 158)], 11, "#f0e8d4")
    p.eye(220, 82, 3)
    ed = p.path(smooth([(188, 62), (204, 52), (212, 74), (210, 110), (200, 140), (184, 158), (170, 142), (160, 110),
                        (166, 78)]), shade(skin, -.04))
    line(p, [(200, 66), (204, 100), (190, 140)], shade(skin, -.25), 1.6)


@mam("elasmotherium", "Elasmotherium", note="extinct (Pleistocene steppe): the 'Siberian unicorn', a giant rhino with one huge horn on the forehead", dx=-6)
def elasmotherium(p):
    """a giant woolly rhinoceros: a HUGE shoulder hump, the back falling to the rump, long legs; a long head held low,
    and from the FOREHEAD (not the nose) one enormous horn sweeping up and forward; a shaggy brown coat hanging below"""
    fur, dark, hc = "#6e5240", "#4a3628", "#4a4038"
    p.shadow(124, 206)
    near = legs4(p, "pillar", (162, 156), (66, 152), 166, 70, shade(fur, -.08), wf=32, wh=36, far=shade(fur, -.3))
    tail(p, [(32, 118), (26, 136), (28, 152)], 6, 3, fur, tuft=dark, tuft_len=10)
    body = smooth([(30, 118), (70, 104), (110, 84), (150, 66), (184, 82), (200, 116), (198, 154), (178, 170), (120, 172),
                   (64, 170), (28, 148)])
    hem = fringe([(198, 160), (140, 172), (80, 170), (36, 152)], 10, n=14, seed=4, jag=.3)
    p.shape(hem, dark, t=.6)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(110, 90), (150, 62), (190, 84), (160, 100)]), shade(fur, .14), line=False)
    near(body)
    fr = Frame(180, 136, 66, 20)
    k = dict(m=.42, hs=.3, hm=.18, md=.16, jd=.32)
    ear(p, fr(.12, -.26), fr(-.04, -.6), 12, fur, inner=dark)
    head(p, fr, fur, "bovid", eye=False, **k)
    horn(p, [fr(.32, -.24), fr(.36, -.8), fr(.42, -1.2), fr(.54, -1.56)], 20, hc, rings=0)
    p.eye(*fr(.38, -.1), 3)


@mam("entelodon", "Entelodon", note="extinct (Oligocene-Miocene): an entelodont, the 'hell pig' -- not a true pig", dx=-4)
def entelodon(p):
    """a 'hell pig': long-legged on two-toed hooves, a hump over the shoulders, the back sloping to a small rump; a
    HUGE long head -- bony flanges bulging from the cheeks below the eye and knobs under the long jaw (bumps in the
    head's own outline), big conical teeth at the front; dark bristly brown-grey"""
    fur, dark, tooth = "#55463c", "#3a2e28", "#ece2c8"
    F = Frame(172, 104, 78, 26)

    def pat(b):
        p.path(smooth([(80, 100), (140, 80), (176, 96), (130, 108)]), shade(fur, -.25), line=False)
        under(p, 162, shade(fur, -.15), slope=-4)

    def behind(F):
        ear(p, F(.12, -.24), F(.02, -.5), 12, fur, inner=dark)
        # the cheek flange and the jaw knob: drawn first, the head over them -- only their bulge below the jaw shows,
        # joined to the head's outline
        p.path(F.d([(.24, .2), (.36, .26), (.44, .44), (.36, .48), (.26, .36)]), fur)
        p.path(F.d([(.58, .1), (.7, .12), (.72, .3), (.6, .3)]), fur)
    quad(p, fur, ftop=(156, 150), htop=(64, 146), ffx=162, hfx=74, rump=(44, 124), withers=(140, 92), chest=(178, 156),
         belly=164, F=F, kind="pig", back=[(96, 108)], hump=12, crest=4, wf=28, wh=32, lowf=9, lowh=9, spread=8,
         tail_pts=[(46, 124), (38, 140), (38, 156)], tail_w=(4, 3), tuft=dark, tuft_len=10, shadow=(124, 196),
         pattern=pat, eye=False, nose=False, hk=dict(m=.36, hs=.3, hm=.16, md=.18, jd=.34), behind=behind)
    contour(p, [F(.26, .12), F(.34, .2), F(.4, .34)], fur)
    for u in (.86, .78):
        p.shape([F(u, .1), F(u + .04, .1), (*F(u + .02, .28), 0)], tooth, width=1.6, t=.4)
    p.path(F.d([(.94, -.18), (1.02, -.16), (1.02, .08), (.94, .08)]), dark)
    p.eye(*F(.32, -.14), 2.6)


@mam("hippo", "Hippopotamus", dx=-4)
def hippo(p):
    """a huge barrel slung low on very short pillar legs; a massive boxy head, the muzzle broader than the brow with
    swollen lip pads, the eyes, small ears and nostrils raised on top in a line; grey-purple, pinkish below and round
    the eyes and mouth; a short flat tail"""
    skin, pink = "#857880", "#d9a294"
    p.shadow(124, 220)
    near = legs4(p, "pillar", (156, 182), (62, 182), 160, 66, skin, wf=34, wh=38, far=shade(skin, -.25))
    tail(p, [(26, 136), (18, 150), (20, 160)], 8, 4, skin)
    body = smooth([(22, 150), (40, 112), (90, 96), (150, 96), (184, 110), (200, 140), (192, 184), (150, 204), (90, 206),
                   (40, 196), (22, 176)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        under(p, 196, pink, slope=-12)
        p.path(smooth([(80, 104), (150, 98), (186, 114), (140, 112)]), shade(skin, .16), line=False)
    near(body)
    hd = smooth([(174, 112), (196, 98), (212, 102), (228, 118, 0), (248, 124), (252, 150), (244, 178), (214, 184),
                 (190, 176), (176, 152)])
    with clipped(p, hd, skin):
        p.path(hd, skin, line=False)
        p.path(smooth([(214, 160), (260, 150), (260, 200), (214, 196)]), pink, line=False)
    line(p, [(206, 162), (232, 168), (250, 160)], outline(skin), 2)
    oval(p, 204, 104, 8, 7, skin)
    p.eye(206, 104, 2.8)
    round_ear(p, (186, 100), 5, skin, inner=pink)
    oval(p, 240, 124, 4, 2.6, outline(skin), line=False)


@mam("indian-rhinoceros", "Indian rhinoceros", dx=-4)
def indian_rhino(p):
    """the greater one-horned rhino: grey skin hanging in great armour-plate folds -- at the neck, behind the shoulder,
    before the thigh, across the rump -- studded with round knobs; ONE short thick blunt horn on the nose, a pointed
    upper lip, tube ears with fringed tips; pillar legs"""
    skin = "#8a8078"
    sd = shade(skin, -.32)
    p.shadow(124, 210)
    near = legs4(p, "pillar", (160, 162), (62, 160), 166, 68, skin, wf=34, wh=40, far=shade(skin, -.25))
    tail(p, [(26, 122), (20, 140), (22, 160)], 6, 3, skin, tuft=sd, tuft_len=8)
    body = smooth([(24, 124), (50, 98), (100, 90), (150, 92), (184, 104), (200, 136), (196, 170), (170, 184), (110, 188),
                   (54, 184), (24, 158)])
    with clipped(p, body, skin):
        p.path(body, skin, line=False)
        under(p, 178, shade(skin, -.14), slope=-6)
        spots2(p, body, (30, 120, 200, 186), shade(skin, -.2), r=2.4, gap=17, seed=3, squash=1)
        for pts in ([(150, 92), (142, 130), (152, 184)], [(84, 92), (96, 130), (88, 184)], [(30, 142), (60, 150), (84, 140)]):
            line(p, pts, sd, 3)
        p.path(smooth([(150, 88), (140, 128), (152, 190), (160, 190), (150, 128), (158, 88)]), shade(skin, .12), line=False)
    near(body)
    fr = Frame(182, 130, 60, 22)
    k = dict(m=.46, hs=.3, hm=.2, md=.16, jd=.34)
    ear(p, fr(.08, -.24), fr(-.06, -.58), 13, skin, inner=sd)
    h = head(p, fr, skin, "bovid", eye=False, nose=False, mouth=False, **k)
    with p.clip(h["d"]): line(p, [fr(.0, .1), fr(.2, .2), fr(.14, .44)], sd, 2.6)
    p.shape([fr(.9, .02), fr(1.06, .1), (*fr(1.02, .2), 0), fr(.9, .2)], skin)
    horn(p, [fr(.76, -.2), fr(.82, -.5), fr(.76, -.7)], 22, "#5a524a")
    p.eye(*fr(.42, -.12), 2.6)
    for pts in ([(176, 106), (170, 132), (182, 160)], [(166, 106), (160, 134), (170, 166)]):
        line(p, pts, sd, 2.6)


# ==== dogs, cats, bears and kin ===============================================================================================
@mam("dog", "Dog", note="a farm dog: golden with a white chest, drop ears")
def dog(p):
    """a medium farm dog: a deep chest and tucked waist, a broad skull with a marked stop over a blunt muzzle, soft
    DROP ears, the tail carried up in a curve; golden-tan with a white chest, muzzle and feet"""
    fur, white = "#c58a4a", "#f3ebdd"
    F = Frame(180, 104, 56, 10)

    def pat(b):
        under(p, 170, shade(fur, .35), slope=-6)
        p.path(smooth([(176, 126), (206, 134), (204, 168), (186, 178), (170, 154)]), white, line=False)
    h = quad(p, fur, ftop=(172, 156), htop=(80, 152), ffx=180, hfx=84, rump=(60, 130), withers=(158, 122), chest=(200, 158),
             belly=172, F=F, kind="canid", hk=dict(m=.5, stop=.12, hm=.15, md=.15, hs=.42, jd=.36), back=[(110, 128)],
             tuck=12, crest=4, wf=26, wh=34, lowf=11, lowh=11, legkind="paw", hock=.34,
             tail_pts=[(60, 132), (46, 118), (42, 98), (52, 84)],
             tail_w=(10, 6), shadow=(128, 180), pattern=pat, eye=False, nose=False, spread=12,
             near_pat=lambda L: socks(p, L, 214, white))
    with clipped(p, h["d"], fur):
        p.path(F.d([(.56, .02), (.8, -.06), (1.2, 0), (1.2, .6), (.56, .6)]), white, line=False)
        p.path(strand_d([F(.36, -.36), F(.52, -.24), F(.6, -.12)], (5, 4)), white, line=False)
    oval(p, *F(.97, -.1), 4, 3.2, NOSE, line=False)
    p.eye(*F(.44, -.14), 3.2, iris="#3a2210")
    drop_ear(p, F, shade(fur, -.2), u=.2, L=.5, w=.3, swing=.14)


@mam("fox", "Fox", note="the red fox, trotting (samples.py's red-fox is the engine's reference picture)", dx=5)
def fox(p):
    """a red fox trotting: slender, long in the body and short in the leg; a narrow pointed muzzle with white lips,
    chin and throat, big pointed ears black behind, black stockings, and the full brush carried level with its white tip"""
    fur, pale, blk = "#d4672a", "#f4e8d6", "#2e2420"
    F = Frame(184, 120, 50, 4)

    def brush():
        d = p.path(smooth([(70, 142), (44, 146), (18, 154), (4, 164), (12, 176), (40, 172), (66, 160)]), fur)
        with clipped(p, d, fur): oval(p, 6, 168, 16, 13, pale, line=False)

    def pat(b):
        under(p, 168, pale, slope=-10)
    h = quad(p, fur, ftop=(172, 156), htop=(84, 154), ffx=184, hfx=86, rump=(68, 140), withers=(160, 132), chest=(196, 160),
             belly=170, F=F, kind="canid", hk=dict(m=.46, hs=.34, hm=.08, md=.08, jd=.28), back=[(116, 136)], tuck=6,
             crest=2, wf=18, wh=24, legkind="paw", hock=.34, walk=8, far=shade(blk, .1), tail_fn=brush, shadow=(126, 176),
             pattern=pat, eye=False, nose=False, near_pat=lambda L: socks(p, L, 196, blk),
             behind=lambda F: ear(p, F(.1, -.24), F(.04, -.84), 17, blk))
    with clipped(p, h["d"], fur):
        p.path(F.d([(.3, .06), (.7, .04), (1.2, .02), (1.2, .5), (.3, .5)]), pale, line=False)
    ear(p, F(.24, -.28), F(.24, -.9), 19, fur, inner=blk)
    oval(p, *F(.98, -.03), 3.2, 2.6, NOSE, line=False)
    p.eye(*F(.46, -.12), 3, iris="#a8601a")


@mam("fennec", "Fennec fox")
def fennec(p):
    """the desert fox: tiny, sand-cream, with ENORMOUS upright ears as tall as its head is long, pale inside; big dark
    eyes with a dark streak below, a short pointed muzzle; the bushy tail tipped black"""
    fur, pale, blk = "#e6c896", "#f8efe0", "#3a2c24"
    F = Frame(176, 150, 40, 6)

    def brush():
        d = p.path(smooth([(80, 170), (58, 172), (38, 184), (34, 198), (50, 200), (66, 190), (82, 180)]), fur)
        with clipped(p, d, fur): oval(p, 36, 196, 12, 10, blk, line=False)

    def pat(b): under(p, 190, pale, slope=-8)
    h = quad(p, fur, ftop=(160, 182), htop=(92, 180), ffx=166, hfx=94, rump=(78, 168), withers=(154, 162), chest=(184, 186),
             belly=194, F=F, kind="canid", hk=dict(m=.56, hs=.42, hm=.1, md=.1, jd=.32), back=[(116, 166)], tuck=4,
             crest=2, wf=15, wh=20, legkind="paw", hock=.34, tail_fn=brush, shadow=(126, 140), pattern=pat, eye=False,
             behind=lambda F: ear(p, F(.06, -.3), F(-.3, -1.6), 30, shade(fur, -.15), inner=pale))
    with clipped(p, h["d"], fur):
        p.path(F.d([(.4, .06), (.8, .02), (1.2, .02), (1.2, .5), (.4, .5)]), pale, line=False)
    ear(p, F(.22, -.32), F(.1, -1.66), 32, fur, inner=pale)
    p.eye(*F(.5, -.12), 4, iris="#2a1a10")
    line(p, [F(.54, -.02), F(.66, .1)], shade(fur, -.4), 2)


@mam("jackal", "Golden jackal")
def jackal(p):
    """the golden jackal: a small slim wolf-shape; sandy gold with a grizzled darker saddle, rufous legs and ears, a
    pale throat and belly; mid-sized ears, a narrow muzzle, the short bushy tail hanging to the hocks with a black tip"""
    fur, rufous, pale = "#d0a462", "#c48e50", "#efe2cc"
    saddle = shade(fur, -.12)
    F = Frame(184, 108, 52, 8)

    def pat(b):
        p.path(smooth([(56, 126), (110, 114), (160, 118), (174, 126), (150, 138), (100, 140), (60, 136)]), saddle, line=False)
        under(p, 160, pale, slope=-8)
    h = quad(p, fur, ftop=(176, 148), htop=(82, 146), ffx=186, hfx=86, rump=(60, 130), withers=(162, 120), chest=(198, 152),
             belly=162, F=F, kind="canid", hk=dict(m=.5), back=[(110, 124)], tuck=10, crest=3, wf=18, wh=24,
             legkind="paw", legcol=rufous, hock=.36, spread=12, tail_pts=[(60, 132), (48, 156), (46, 186)], tail_w=(14, 10),
             shadow=(128, 180), pattern=pat, eye=False, behind=lambda F: ear(p, F(.12, -.26), F(.04, -.74), 16, shade(rufous, -.2)))
    p.leaf((46, 178), (46, 198), 12, "#2a2220")
    with clipped(p, h["d"], fur):
        p.path(F.d([(.3, .08), (.7, .06), (1.2, .06), (1.2, .5), (.3, .5)]), pale, line=False)
    ear(p, F(.24, -.28), F(.22, -.78), 18, rufous, inner="#4a3a2c")
    p.eye(*F(.44, -.12), 3, iris="#6a4416")


@mam("hyena", "Spotted hyena")
def hyena(p):
    """the spotted hyena: the high massive forequarters on long forelegs, the back sloping DOWN to low hindquarters on
    short crouched hind legs; a thick neck with a short dark mane; a massive broad head with a dark muzzle and ROUND
    ears; sandy fawn with dark brown spots; a short dark-tufted tail"""
    fur, spot, dark = "#c4a674", "#4a3424", "#3a2c24"
    F = Frame(182, 104, 58, 14)

    def pat(b):
        spots2(p, b, (40, 104, 200, 176), spot, r=4, gap=14, seed=5, squash=.85)
    h = quad(p, fur, ftop=(164, 150), htop=(70, 160), ffx=172, hfx=74, rump=(52, 140), withers=(150, 98), chest=(192, 150),
             belly=166, F=F, kind="canid", hk=dict(m=.52, hs=.44, hm=.18, md=.16, jd=.4, stop=.04), back=[(100, 120)],
             tuck=6, crest=6, wf=26, wh=28, legkind="paw", hock=.28, tail_pts=[(52, 142), (44, 158), (44, 172)],
             tail_w=(6, 5), tuft=dark, tuft_len=14, shadow=(124, 180), pattern=pat, eye=False,
             near_pat=lambda L: [spots2(p, d, (50, 150, 200, 210), spot, r=3, gap=15, seed=9, squash=1) for d in L],
             behind=lambda F: round_ear(p, F(.1, -.48), 9, shade(fur, -.2)))
    a, b = (146, 106), F(.1, -.14)
    mid = lerp(a, b, .5)
    p.shape(fringe([b, (mid[0] - 2, mid[1] - 2), a], 12, n=8, seed=3, jag=.3), dark, t=.6)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.58, -.5), (1.2, -.5), (1.2, .6), (.58, .6)]), dark, line=False)
        spots2(p, h["d"], (150, 90, 200, 130), spot, r=2.4, gap=10, seed=2, squash=1)
    round_ear(p, F(.22, -.5), 10, fur, inner=dark)
    p.eye(*F(.42, -.14), 3, iris="#2a1a10")


@mam("fossa", "Fossa", dx=4)
def fossa(p):
    """Madagascar's top predator, built like a small cat but LOW and LONG: short legs, the back level, a very long thick
    tail nearly as long as the body; a small rounded head, round ears, a short dog-ish muzzle; plain reddish-brown"""
    fur = "#8e5e3c"
    F = Frame(186, 146, 42, 8)

    def pat(b): under(p, 184, shade(fur, .22), slope=-4)
    h = quad(p, fur, ftop=(170, 176), htop=(72, 174), ffx=178, hfx=76, rump=(56, 150), withers=(158, 150), chest=(196, 176),
             belly=188, F=F, kind="felid", hk=dict(m=.66, hs=.46, jd=.36), back=[(110, 148)], tuck=2, crest=2, wf=20,
             wh=26, legkind="paw", hock=.28, tail_pts=[(58, 154), (32, 160), (14, 178), (10, 204), (22, 218)],
             tail_w=(13, 8), shadow=(122, 216), pattern=pat, eye=False, nose=False, mouth=False,
             behind=lambda F: round_ear(p, F(.18, -.46), 7, shade(fur, -.2)))
    round_ear(p, F(.32, -.48), 8, fur, inner=shade(fur, -.3))
    oval(p, *F(.97, -.1), 3, 2.4, "#3a2620", line=False)
    p.eye(*F(.62, -.14), 3.2, iris="#8a6a1a")
    whiskers(p, F(.9, .02), shade(fur, .5), L=14)


@mam("jaguar", "Jaguar")
def jaguar(p):
    """the jaguar: STOCKY, a deep chest and heavy forequarters on short thick legs, a big broad head with heavy jaws, a
    short tail; golden-tawny with big black rosettes that hold a spot inside, solid spots on the head and legs, a
    white belly"""
    fur, blk, mid = "#d9a450", "#2a2018", "#c48a3a"
    F = Frame(184, 120, 50, 8)

    def pat(b):
        under(p, 170, "#f2e6cc", slope=-8)
        rosettes2(p, b, (40, 116, 200, 176), blk, mid, r=8.5, gap=26, seed=4)

    def legpat(L):
        for d in L:
            spots2(p, d, (50, 160, 200, 226), blk, r=3, gap=13, seed=6, squash=1)
            restroke(p, d, fur)
    h = quad(p, fur, ftop=(170, 160), htop=(78, 158), ffx=180, hfx=80, rump=(52, 130), withers=(160, 122), chest=(198, 160),
             belly=176, F=F, kind="felid", hk=dict(hs=.54, jd=.46, m=.72), back=[(104, 126)], tuck=3, crest=2, wf=26,
             wh=32, legkind="paw", lowf=13, lowh=13, hock=.3, spread=12, tail_pts=[(54, 132), (36, 150), (30, 180), (38, 196)],
             tail_w=(11, 9), shadow=(124, 188), pattern=pat, near_pat=legpat, eye=False, nose=False, mouth=False,
             behind=lambda F: round_ear(p, F(.16, -.46), 7, shade(fur, -.2)))
    with clipped(p, h["d"], fur):
        spots2(p, h["d"], (180, 92, 220, 120), blk, r=2, gap=9, seed=2, squash=1)
        p.path(F.d([(.62, .04), (.9, 0), (1.2, .1), (1.2, .6), (.62, .6)]), "#f2e6cc", line=False)
    round_ear(p, F(.3, -.5), 8, fur, inner=blk)
    n = F(.97, -.12)
    p.shape([(n[0] - 5, n[1] - 2), (n[0] + 2, n[1] - 3), (n[0] + 1, n[1] + 3, 0)], "#b8706a", width=1.5)
    p.eye(*F(.62, -.16), 3.2, iris="#9a7a1a")


@mam("honey-badger", "Honey badger")
def honey_badger(p):
    """the ratel: stocky and low, the back flat; jet black below -- legs, belly, face -- with the broad grey-white MANTLE
    from the crown down the whole back to the tail; a broad blunt head with tiny ears; long front claws"""
    blk, grey = "#262220", "#c9c6bc"
    p.shadow(126, 200)
    near = legs4(p, "plant", (164, 186), (70, 184), 176, 74, blk, wf=24, wh=28, claws="#a8a090", spread=10)
    tail(p, [(42, 168), (28, 172), (20, 184)], 12, 6, blk)
    body = smooth([(36, 178), (46, 150), (90, 140), (150, 140), (184, 150), (200, 176), (188, 202), (140, 210), (80, 210),
                   (42, 200)])
    with clipped(p, body, blk):
        p.path(body, blk, line=False)
        p.path(smooth([(20, 166), (60, 138), (120, 134), (190, 140), (230, 150), (214, 168), (150, 166), (90, 170), (40, 182)]),
               grey, line=False)
    near(body)
    F = Frame(184, 164, 48, 14)
    h = head(p, F, blk, "mustelid", eye=False, nose=False, hs=.38, jd=.32, m=.62)
    with clipped(p, h["d"], blk):
        p.path(F.d([(-.3, -.8), (.8, -.8), (.66, -.3), (.3, -.18), (-.3, -.1)]), grey, line=False)
    round_ear(p, F(.2, -.24), 3.5, blk)
    oval(p, *F(.97, -.06), 3, 2.6, "#111", line=False)
    p.eye(*F(.52, -.12), 2.4, iris="#0e0c0b", glint="#c8c0b4")


@mam("giantpanda", "Giant panda")
def giantpanda(p):
    """the giant panda: a heavy white barrel, the rump round and high, on thick black legs; the broad black band over
    the shoulders into the forelegs, black hind legs; a big ROUND white head with black round ears and the black eye
    patches, a short black-nosed muzzle"""
    white, blk = "#f2efe8", "#262322"
    p.shadow(124, 206)
    near = legs4(p, "plant", (164, 160), (70, 158), 176, 74, blk, wf=36, wh=40, spread=12, far=shade(blk, .12))
    body = smooth([(28, 150), (44, 112), (100, 98), (150, 98), (184, 110), (200, 140), (194, 176), (160, 188), (100, 190),
                   (40, 182)])
    with clipped(p, body, white):
        p.path(body, white, line=False)
        p.path(smooth([(140, 90), (176, 96), (196, 150), (186, 200), (150, 200), (134, 150)]), blk, line=False)
        oval(p, 70, 176, 30, 36, blk, line=False)
    near(False)      # (the legs are black up into the band and the thigh patch: their tops keep the leg's own black)
    F = Frame(160, 118, 72, 10)
    round_ear(p, F(.12, -.5), 13, blk)
    h = head(p, F, white, "ursid", eye=False, nose=False, mouth=False, hs=.6, jd=.5, m=.7, hm=.16, md=.14, stop=.04)
    round_ear(p, F(.28, -.56), 13, blk)
    oval(p, *F(.56, -.12), 12, 7.5, blk, rot=-55, line=False)
    p.eye(*F(.58, -.16), 2.8)
    oval(p, *F(.96, -.1), 5.5, 4.4, NOSE, line=False)
    line(p, [F(.96, .04), F(.9, .12), F(.82, .12)], outline(white), 2)


@mam("kinkajou", "Kinkajou", note="shown on a branch, the prehensile tail wrapped round it")
def kinkajou(p):
    """the honey bear: a long lithe golden-brown body on short legs, a ROUND head with a short blunt muzzle, big dark
    eyes and small round ears set low; the long PREHENSILE tail curled round the branch"""
    fur = "#b27a3e"
    gy = 186
    branch(p, [(0, 196), (130, 190), (256, 186)], 16)
    td = tail(p, [(60, 142), (34, 152), (24, 180), (32, 206), (52, 208), (58, 196)], 14, 8, shade(fur, -.06))
    near = legs4(p, "short", (162, 156), (76, 154), 174, 82, fur, wf=20, wh=26, spread=10, gy=gy, claws="#4a3020")
    body = smooth([(56, 152), (66, 126), (110, 116), (156, 120), (184, 136), (184, 158), (150, 166), (100, 166), (64, 164)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        under(p, 158, shade(fur, .25), slope=-4)
    near(body)
    strand(p, [(0, 196), (60, 194)], (16, 15), "#6a4a2e")
    F = Frame(176, 126, 44, 4)
    round_ear(p, F(.24, -.34), 6, fur, inner=shade(fur, -.3))
    h = head(p, F, fur, "felid", eye=False, nose=False, mouth=False, hs=.5, jd=.42, m=.72)
    oval(p, *F(.97, -.06), 3.2, 2.6, "#3a2418", line=False)
    p.eye(*F(.6, -.16), 4, iris="#1a1210")


# ==== small mammals: rodents, shrews, hyrax, hares, spiny ones ================================================================
PINK = "#e6a8a0"          # ears' insides, noses; FEET / FEET_FAR (above): pale pink feet outlined in a plain dark


@mam("house-mouse", "House mouse")
def house_mouse(p):
    """the house mouse: slim, grey-brown above, a little paler below; a pointed snout with a pink nose out in front of
    long whiskers, BIG round thin ears, bulging black eyes, pink feet; the long thin naked pink tail"""
    fur, pale = "#8c8278", "#c4bcb2"
    F = Frame(166, 162, 58, 14)
    h = small(p, fur, [(64, 200), (72, 168), (104, 150), (144, 150), (172, 164), (186, 188), (174, 208), (128, 214), (82, 212)],
              ftop=(166, 202), htop=(92, 200), ffx=178, hfx=96, F=F, wf=10, wh=18, fcol=FEET, pale=pale, by=200,
              tail_fn=lambda: strand(p, [(70, 202), (40, 212), (18, 222), (8, 230)], (6, 2), PINK), shadow=(124, 150),
              hk=dict(m=.5, hs=.4, hm=.14, md=.1, jd=.3), nose=False,
              behind=lambda F: round_ear(p, F(.1, -.44), 13, shade(fur, -.15), inner=PINK))
    round_ear(p, F(.24, -.48), 15, fur, inner=PINK)
    oval(p, *F(.99, -.06), 3.2, 2.8, PINK, line=False)
    p.eye(*F(.58, -.16), 4.2)
    whiskers(p, F(.9, .02), "#5a5048", L=22, spread=14)


@mam("gerbil", "Mongolian gerbil")
def gerbil(p):
    """the Mongolian gerbil: compact, sandy agouti brown above, white below; a fairly big head, big dark eyes in a pale
    ring, small rounded ears, crouched on long narrow hind feet; the long tail furred all along, ending in a dark tuft"""
    fur, white = "#c09a68", "#f2ece2"
    F = Frame(160, 150, 56, 22)

    def tl():
        strand(p, [(72, 196), (44, 194), (24, 182), (12, 164)], (8, 6), shade(fur, -.1))
        p.leaf((16, 170), (8, 146), 10, "#3a2c22")
    h = small(p, fur, [(62, 196), (66, 166), (96, 146), (136, 144), (166, 164), (176, 192), (160, 214), (110, 218), (72, 212)],
              ftop=(158, 204), htop=(86, 196), ffx=168, hfx=94, F=F, wf=10, wh=26, hkind="plant", lowh=10, fcol=FEET,
              pale=white, by=204, tail_fn=tl, shadow=(124, 150), hk=dict(m=.56, hs=.44, hm=.2, md=.14, jd=.34), nose=False,
              behind=lambda F: round_ear(p, F(.18, -.4), 8, shade(fur, -.2), inner=PINK))
    with clipped(p, h["d"], fur):
        p.path(F.d([(.5, .1), (1.2, .1), (1.2, .6), (.5, .6)]), white, line=False)
    oval(p, *F(.99, -.04), 3, 2.6, "#b88078", line=False)
    p.eye(*F(.56, -.18), 4.8, ring=white)
    whiskers(p, F(.9, .04), "#5a4a3a", L=18)


@mam("dormouse", "Edible dormouse")
def dormouse(p):
    """the fat dormouse: soft and plump, ash-grey above and white below; a short rounded face, big black eyes each in a
    dark ring, thin rounded ears, long whiskers; the BUSHY squirrel-like grey tail as long as the body, curving up
    behind"""
    fur, white = "#9c978e", "#efebe4"
    F = Frame(164, 146, 50, 14)

    def tl():
        strand(p, [(76, 188), (50, 186), (30, 168), (24, 140), (32, 112), (50, 98)], (16, 28, 30, 28, 24, 16), shade(fur, -.06))
    h = small(p, fur, [(66, 196), (70, 164), (100, 144), (140, 144), (170, 160), (182, 186), (168, 208), (120, 214), (78, 210)],
              ftop=(162, 202), htop=(88, 198), ffx=172, hfx=92, F=F, wf=12, wh=20, fcol=FEET, pale=white, by=198,
              tail_fn=tl, shadow=(124, 156), hk=dict(m=.64, hs=.48, hm=.22, md=.16, jd=.36), nose=False,
              behind=lambda F: round_ear(p, F(.16, -.44), 9, shade(fur, -.2), inner="#c8a8a0"))
    round_ear(p, F(.3, -.48), 10, fur, inner="#c8a8a0")
    with clipped(p, h["d"], fur):
        p.path(F.d([(.5, .12), (1.2, .1), (1.2, .6), (.5, .6)]), white, line=False)
    oval(p, *F(.98, -.06), 3, 2.6, "#a8908a", line=False)
    p.eye(*F(.6, -.18), 5, ring="#3a3430")
    whiskers(p, F(.9, .02), "#3a3430", L=22, spread=14)


@mam("hamster", "Golden hamster")
def hamster(p):
    """the Syrian hamster: a round ball of a body nearly as deep as long, no neck, legs so short only the pink feet
    show; golden over white, the white up onto the cheeks; the CHEEK POUCHES swelling the head's sides; big dark eyes,
    small round upright ears; a stub of a tail"""
    gold, white = "#d8964c", "#f4ece0"
    p.shadow(126, 150)
    for x in (88, 166): p.shape([(x - 8, G - 6), (x + 10, G - 6), (x + 14, G, 0), (x - 10, G, 0)], FEET_FAR, t=.6)
    body = smooth([(56, 196), (64, 150), (100, 118), (150, 118), (190, 142), (204, 178), (190, 216), (140, 228), (80, 226)])
    with clipped(p, body, gold):
        p.path(body, gold, line=False)
        under(p, 196, white, slope=-14)
        p.path(smooth([(170, 150), (214, 150), (220, 210), (176, 214), (160, 180)]), white, line=False)
        p.path(strand_d([(150, 168), (166, 158), (182, 160)], (6, 4)), shade(gold, -.35), line=False)
    for x in (98, 176): p.shape([(x - 9, G - 8), (x + 9, G - 8), (x + 14, G - 1, 0), (x - 10, G - 1, 0)], FEET, t=.6)
    F = Frame(150, 146, 62, 12)
    round_ear(p, F(.3, -.44), 9, gold, inner=PINK)
    h = head(p, F, gold, "rodent", eye=False, nose=False, mouth=False, m=.6, hs=.48, hm=.26, md=.2, jd=.52)
    with clipped(p, h["d"], gold):
        p.path(F.d([(.2, .08), (.7, .06), (1.2, .04), (1.2, .8), (.2, .8)]), white, line=False)
        p.path(strand_d([F(.3, -.02), F(.44, .1), F(.5, .3)], (5, 3)), shade(gold, -.35), line=False)
    p.eye(*F(.6, -.16), 4.6)
    oval(p, *F(.97, -.06), 3, 2.4, "#c07870", line=False)
    whiskers(p, F(.9, .04), "#6a5040", L=16)
    oval(p, 58, 196, 5, 4, gold)


@mam("guinea-pig", "Guinea pig", note="a tortoiseshell-and-white coat")
def guinea_pig(p):
    """the guinea pig: a tailless brick of a rodent, the rump rounded off square, very short legs, a big blunt
    round-nosed head on no neck, large eyes, small drooping petal ears; patched tortoiseshell-and-white"""
    white, ginger, blk = "#f4eee4", "#d4823a", "#2e2622"
    p.shadow(126, 190)
    for x in (80, 160): p.shape([(x - 8, G - 8), (x + 10, G - 8), (x + 12, G, 0), (x - 10, G, 0)], FEET_FAR, t=.6)
    body = smooth([(40, 200), (44, 160), (70, 136), (150, 132), (196, 150), (214, 186), (204, 214), (150, 224), (70, 224),
                   (44, 216)])
    with clipped(p, body, white):
        p.path(body, white, line=False)
        p.path(smooth([(30, 130), (90, 126), (100, 180), (70, 230), (30, 230)]), ginger, line=False)
        p.path(smooth([(86, 126), (130, 120), (138, 170), (110, 196), (90, 170)]), blk, line=False)
        p.path(smooth([(180, 140), (230, 140), (230, 190), (196, 196), (176, 170)]), ginger, line=False)
        p.path(smooth([(196, 150), (230, 160), (230, 200), (206, 190)]), blk, line=False)
    for x in (92, 172): p.shape([(x - 8, G - 8), (x + 10, G - 8), (x + 12, G - 1, 0), (x - 10, G - 1, 0)], FEET, t=.6)
    F = Frame(170, 160, 58, 24)
    h = head(p, F, white, "rodent", eye=False, nose=False, mouth=False, m=.5, hs=.5, hm=.34, md=.3, jd=.46)
    with clipped(p, h["d"], white):
        p.path(F.d([(-.2, -.7), (.62, -.7), (.5, -.1), (-.2, .1)]), ginger, line=False)
        p.path(F.d([(-.2, -.1), (.34, -.12), (.4, .7), (-.2, .7)]), blk, line=False)
    p.leaf(F(.2, -.4), F(.0, -.16), 16, shade(blk, .15))
    p.eye(*F(.5, -.2), 4.6)
    oval(p, *F(.96, -.1), 2.6, 2.2, "#b07070", line=False)
    whiskers(p, F(.9, .02), "#4a4440", L=14)


@mam("hyrax", "Rock hyrax", note="shown on its rock")
def hyrax(p):
    """the rock hyrax resting on its rock: a compact tailless loaf, the back arched and the rump round, only the short
    black padded feet showing below; a blunt face with a short deep muzzle and black nose, small round ears close to
    the head; grizzled grey-brown with a paler patch over the eye"""
    fur, rock, sole = "#7c6a56", "#a8a294", "#2a2420"
    p.shape([(6, 232, 0), (14, 206), (40, 194), (120, 190), (210, 194), (244, 210), (250, 232, 0)], rock, t=.6)
    line(p, [(60, 210), (100, 222), (140, 216)], shade(rock, -.3), 1.8)
    for x in (92, 176):
        p.shape([(x - 10, 186), (x + 8, 186), (x + 14, 192), (x + 12, 196, 0), (x - 12, 196, 0)], shade(sole, .15), t=.6)
    body = smooth([(46, 176), (56, 138), (100, 120), (146, 124), (178, 144), (186, 172), (166, 190), (110, 194), (62, 192)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        under(p, 182, shade(fur, .2), slope=-4)
        spots2(p, body, (50, 118, 190, 190), shade(fur, .2), r=1.4, gap=10, seed=3, squash=1)
    contour(p, [(66, 150), (60, 172), (72, 188)], fur)
    for x in (80, 164):
        p.shape([(x - 10, 186), (x + 8, 186), (x + 14, 192), (x + 12, 196, 0), (x - 12, 196, 0)], sole, t=.6)
        for i in range(3): oval(p, x + 4 + i * 4, 195, 2.2, 1.6, "#4a4038", line=False)
    F = Frame(168, 150, 52, 14)
    h = head(p, F, fur, "rodent", eye=False, nose=False, m=.56, hs=.44, hm=.26, md=.2, jd=.38)
    round_ear(p, F(.18, -.36), 7, fur, inner=shade(fur, -.3))
    oval(p, *F(.46, -.34), 3.6, 2.6, "#d8c8b0", line=False)
    p.eye(*F(.5, -.18), 3.2)
    oval(p, *F(.97, -.06), 3.6, 3, "#1a1614", line=False)


@mam("ground-squirrel", "European ground squirrel", note="sitting up on its haunches, on watch")
def ground_squirrel(p):
    """the souslik on watch: sitting bolt upright on its haunches, the forepaws held at the chest; a slim burrower,
    plain sandy yellow-grey, paler below; a round head with big dark eyes in a pale ring set high, ears only low rims,
    a short muzzle; a short thin tail flat on the ground behind"""
    fur, pale = "#b49a70", "#ece2cc"
    p.shadow(120, 120)
    strand(p, [(100, 226), (76, 228), (58, 222)], (9, 6), shade(fur, -.15))
    body = smooth([(92, 226), (88, 180), (100, 130), (122, 96), (150, 98), (160, 136), (160, 190), (150, 226)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(140, 100), (176, 120), (170, 230), (140, 230), (146, 170)]), pale, line=False)
    hop_leg(p, (110, 200), 24, 110, 150, fur, fcol=shade(fur, -.1))
    strand(p, [(140, 124), (154, 140), (160, 150)], (12, 9), fur)
    strand(p, [(146, 126), (162, 142), (168, 146)], (10, 8), fur)
    F = Frame(118, 82, 52, 10)
    h = head(p, F, fur, "rodent", eye=False, nose=False, m=.56, hs=.46, hm=.24, md=.18, jd=.4)
    oval(p, *F(.26, -.38), 6, 3.6, fur)
    oval(p, *F(.97, -.06), 3, 2.6, "#4a3a2e", line=False)
    p.eye(*F(.52, -.18), 4.6, ring=pale)


@mam("elephant-shrew", "Elephant shrew")
def elephant_shrew(p):
    """the sengi: tiny, carried high on LONG THIN legs, the hind ones longer; the long thin flexible trunk-like snout,
    big dark eyes in a white ring, upright rounded ears; rufous-grey above, pale below; a long thin tail"""
    fur, pale = "#a48466", "#ece2d4"
    F = Frame(164, 134, 76, 14)
    h = small(p, fur, [(70, 166), (78, 140), (112, 126), (148, 128), (172, 144), (176, 166), (152, 180), (104, 182), (76, 178)],
              ftop=(160, 168), htop=(86, 164), ffx=170, hfx=90, F=F, legkind="paw", wf=10, wh=18, lowf=4, lowh=5, fcol=FEET,
              pale=pale, by=172, tail_fn=lambda: strand(p, [(76, 166), (48, 176), (24, 194), (12, 212)], (6, 2), shade(fur, -.1)),
              shadow=(124, 150), kind="canid", hk=dict(m=.36, hs=.3, hm=.06, md=.05, jd=.22), nose=False,
              behind=lambda F: round_ear(p, F(.08, -.34), 8, shade(fur, -.2), inner=PINK))
    round_ear(p, F(.16, -.38), 9, fur, inner=PINK)
    oval(p, *F(1.0, 0), 2.6, 2.4, "#3a2c28", line=False)
    p.eye(*F(.3, -.08), 4.2, ring=pale)
    whiskers(p, F(.6, .04), "#4a3a2e", L=16)


@mam("hare", "Brown hare")
def hare(p):
    """the brown hare: the back arched up to the high haunches over LONG hind legs and longer hind feet, slim forelegs;
    very long ears tipped black; big amber eyes set high; tawny grizzled, the belly white, the tail black above"""
    fur, white, blk = "#b48a58", "#f2ece0", "#2a2420"
    p.shadow(124, 190)
    leg(p, "paw", (168, 170), 186, shade(fur, -.22), w=13, low=6)
    hop_leg(p, (70, 172), 30, 56, 110, shade(fur, -.22))
    p.path(smooth([(46, 150), (36, 140), (40, 128), (54, 132)]), blk)
    body = smooth([(44, 168), (50, 136), (90, 118), (140, 124), (176, 140), (186, 168), (160, 188), (110, 190), (64, 192)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        under(p, 180, white, slope=-6)
        spots2(p, body, (50, 116, 186, 176), shade(fur, -.2), r=1.4, gap=9, seed=2, squash=1)
    hop_leg(p, (78, 170), 32, 72, 128, fur)
    leg(p, "paw", (172, 170), 176, fur, w=13, low=6, muscle=12)
    F = Frame(168, 128, 52, 20)
    ear(p, F(.18, -.3), F(-.6, -1.4), 16, shade(fur, -.2), inner=blk)
    h = head(p, F, fur, "rodent", eye=False, nose=False, m=.56, hs=.42, hm=.22, md=.16, jd=.36)
    e = ear(p, F(.26, -.34), F(-.4, -1.56), 18, fur, inner=shade(fur, .3))
    p.leaf(lerp(F(.26, -.34), F(-.4, -1.56), .78), F(-.42, -1.6), 9, blk)
    p.eye(*F(.46, -.16), 4.4, iris="#b07818", ring="#2a2420")
    oval(p, *F(.97, -.06), 2.6, 2, "#6a4a40", line=False)
    whiskers(p, F(.9, .04), "#4a3a2e", L=16)


@mam("jerboa", "Lesser Egyptian jerboa", dx=4)
def jerboa(p):
    """the jerboa: a tiny desert mouse held half upright on two VERY long hind legs with long feet, the tiny forelegs
    tucked under the chin; big ears, big dark eyes, sandy above and white below; the tail far longer than the body,
    ending in a black-and-white tuft"""
    fur, white, blk = "#d0aa74", "#f6f0e6", "#2a2420"
    p.shadow(120, 150)
    strand(p, [(108, 180), (70, 186), (36, 196), (16, 210)], (7, 3), fur)
    p.leaf((26, 204), (4, 216), 12, blk)
    p.leaf((10, 213), (-2, 220), 7, white, line=False)
    body = smooth([(98, 196), (98, 160), (118, 130), (148, 118), (168, 132), (166, 166), (148, 196), (120, 206)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(150, 126), (190, 140), (180, 220), (130, 220), (150, 180)]), white, line=False)
    hop_leg(p, (118, 186), 26, 112, 176, fur, fcol=shade(fur, .2), shank_w=10)
    strand(p, [(160, 152), (170, 162), (174, 160)], (6, 4), fur)
    F = Frame(146, 112, 50, 20)
    ear(p, F(.16, -.3), F(-.3, -1.1), 22, fur, inner=PINK)
    h = head(p, F, fur, "rodent", eye=False, nose=False, m=.56, hs=.44, hm=.2, md=.14, jd=.34)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.5, .1), (1.2, .1), (1.2, .6), (.5, .6)]), white, line=False)
    p.eye(*F(.52, -.16), 5.4)
    oval(p, *F(.98, -.04), 2.4, 2, "#b08078", line=False)
    whiskers(p, F(.9, .04), "#5a4a3a", L=20)


@mam("hedgehog", "Hedgehog", dx=3)
def hedgehog(p):
    """the European hedgehog: a domed mantle of brown-and-cream spines over a soft pale-brown skirt, short legs below;
    a pointed face running into a wet black nose, beady eyes, small round ears"""
    skin, spine, tip = "#b8987a", "#5e4430", "#efe2c8"
    p.shadow(122, 200)
    legs4(p, "short", (160, 210), (70, 208), 168, 74, shade(skin, -.2), wf=12, wh=16, spread=8)
    base = [(30, 206), (38, 168), (64, 134), (110, 114), (156, 124), (184, 150), (192, 178)]
    spines(p, base, 13, spine, tip=tip, w=3.6, lean=.9, every=4, seed=3)
    dome = smooth([(30, 212), (34, 170), (60, 132), (110, 112), (160, 122), (188, 150), (194, 196), (176, 214), (110, 220)])
    with p.clip(dome):
        p.path(dome, spine, line=False)
        for k in range(6):
            inner = [(x + (110 - x) * .13 * (k + 1), y + (200 - y) * .14 * (k + 1)) for x, y in base]
            spines(p, inner, 11, spine, tip=tip, w=3.2, lean=1.0, every=5, seed=10 + k)
    p.path(smooth([(150, 186), (186, 170), (210, 176), (230, 194, 0), (214, 206), (180, 214), (150, 212)]), skin)
    oval(p, 230, 194, 4.6, 4, "#1a1614", line=False)
    p.eye(204, 184, 3)
    round_ear(p, (186, 176), 5, skin, inner=shade(skin, -.3))
    leg(p, "short", (170, 210), 180, skin, w=12)


@mam("echidna", "Short-beaked echidna", dx=6)
def echidna(p):
    """the echidna: a low broad dome covered in long stout cream spines with black tips, dark brown fur between; no
    neck, a small furred head running out into a long thin naked tube of a snout; short powerful legs, big digging claws"""
    fur, spine, tip = "#3e2e24", "#efe0b8", "#2a2420"
    p.shadow(122, 210)
    legs4(p, "plant", (164, 206), (72, 204), 176, 74, shade(fur, .1), wf=20, wh=22, spread=8, claws="#c8bca0")
    base = [(26, 206), (32, 170), (60, 136), (110, 120), (158, 130), (184, 160), (192, 190)]
    spines(p, base, 18, spine, tip=tip, w=4, lean=1.0, every=7, seed=5)
    dome = smooth([(24, 214), (30, 172), (60, 138), (110, 122), (160, 132), (190, 160), (196, 200), (178, 218), (110, 222)])
    with p.clip(dome):
        p.path(dome, fur, line=False)
        for k in range(3):
            inner = [(x + (110 - x) * .22 * (k + 1), y + (204 - y) * .26 * (k + 1)) for x, y in base]
            spines(p, inner, 16, spine, tip=tip, w=3.8, lean=1.1, every=9, seed=20 + k)
    strand(p, [(186, 196), (214, 202), (236, 210)], (22, 5), fur)
    p.eye(204, 196, 2.2)
    leg(p, "plant", (170, 206), 186, fur, w=20, claws="#c8bca0")


@mam("flying-squirrel", "Siberian flying squirrel", note="shown gliding, from above")
def flying_squirrel(p):
    """gliding seen from above: the furred skin membrane stretched square between the spread fore and hind legs, a
    round blunt head with small round ears and HUGE black eyes, the flat furred tail behind; silver-grey"""
    fur, edge = "#a8a49c", "#7c786e"
    cx = 128
    td = p.path(smooth([(cx - 12, 176), (cx - 18, 210), (cx - 10, 244), (cx + 10, 244), (cx + 18, 210), (cx + 12, 176)]), shade(fur, -.08))
    mem = smooth([(cx - 66, 78, 0), (cx - 44, 120), (cx - 62, 176, 0), (cx - 20, 168), (cx, 178), (cx + 20, 168),
                  (cx + 62, 176, 0), (cx + 44, 120), (cx + 66, 78, 0), (cx + 24, 86), (cx, 80), (cx - 24, 86)], t=.7)
    with clipped(p, mem, fur):
        p.path(mem, fur, line=False)
        p.path(smooth([(cx - 80, 70), (cx - 50, 120), (cx - 80, 190), (cx - 100, 120)]), edge, line=False)
        p.path(smooth([(cx + 80, 70), (cx + 50, 120), (cx + 80, 190), (cx + 100, 120)]), edge, line=False)
        oval(p, cx, 128, 26, 50, shade(fur, .12), line=False)
    for s in (1, -1):
        p.limb((cx + s * 22, 96), (cx + s * 66, 78), 10, 6, fur)
        p.limb((cx + s * 20, 160), (cx + s * 62, 176), 12, 7, fur)
        for i in range(3):
            p.limb((cx + s * 64, 78), (cx + s * (70 + i * 3), 70 + i * 5), 3, 2, "#3a342e", width=1.4)
            p.limb((cx + s * 62, 176), (cx + s * (70 + i * 3), 174 + i * 4), 3, 2, "#3a342e", width=1.4)
    oval(p, cx, 66, 26, 22, fur)
    for s in (1, -1):
        round_ear(p, (cx + s * 18, 48), 6, fur, inner=shade(fur, -.3))
        p.eye(cx + s * 12, 64, 7.4, glint="#d8d8d8")
    oval(p, cx, 84, 3, 2.4, "#4a3a36", line=False)


# ==== primates ==================================================================================================================
@mam("guenon", "Vervet monkey", note="a guenon: the vervet")
def guenon(p):
    """the vervet: slim on long slender limbs, the back level; olive-grey agouti above, white belly; a small round
    head, the BLACK bare face framed by a WHITE brow band and white cheek whiskers; black hands and feet; the long tail
    carried up in an arch, darker at its tip"""
    fur, white, blk = "#8c8a6a", "#f0ece2", "#262220"
    p.shadow(128, 180)
    td = tail(p, [(64, 140), (44, 116), (32, 82), (40, 50), (56, 38)], 10, 6, fur)
    with p.clip(td): oval(p, 54, 40, 12, 12, blk, line=False)
    body, near = primate_body(p, fur, shoulder=(160, 160), hip=(86, 152), aw=16, lw=22, hand="hand", plan="monkey",
                              hcol=blk)
    with clipped(p, body, fur):
        under(p, 172, white, slope=-4)
    near(body)
    F = Frame(162, 126, 50, 6)
    oval(p, *F(.24, -.08), 5, 6, shade(fur, -.2))
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.34)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.46, -.34), (.66, -.4), (1.1, -.3), (1.1, .5), (.62, .5), (.5, .1)]), white, line=False)
        p.path(F.d([(.6, -.26), (.8, -.3), (1.1, -.2), (1.1, .4), (.76, .44), (.62, .1)]), blk, line=False)
    p.eye(*F(.7, -.16), 2.8, iris="#7a4a18", glint="#e0d8c8")


@mam("lemur", "Ring-tailed lemur")
def lemur(p):
    """the ring-tailed lemur: slim on all fours, the hind legs the longer; grey-brown back and limbs, a white belly; a
    fox-like WHITE face with a black triangle round each orange eye and a black snout, a dark grey cap, white pointed
    ears; the long tail carried up in an arc, ringed black and white"""
    fur, white, blk = "#8e857a", "#f2eee8", "#262220"
    p.shadow(128, 176)
    tp = [(66, 138), (44, 112), (38, 76), (50, 44), (74, 26), (96, 22)]
    td = tail(p, tp, 12, 10, white)
    ringed(p, td, tp, blk, n=8, w=7, start=.05)
    restroke(p, td, white)
    body, near = primate_body(p, fur, shoulder=(160, 158), hip=(86, 150), aw=16, lw=24, hand="hand", plan="monkey",
                              hcol="#3a3430")
    with clipped(p, body, fur): under(p, 172, white, slope=-4)
    near(body)
    F = Frame(166, 128, 48, 10)
    ear(p, F(.14, -.26), F(.04, -.62), 12, white, inner=shade(white, -.15))
    h = head(p, F, white, "canid", eye=False, nose=False, mouth=False, m=.52, hs=.38, hm=.1, md=.1, jd=.3)
    with clipped(p, h["d"], white):
        p.path(F.d([(-.2, -.6), (.36, -.6), (.3, -.26), (-.2, -.1)]), "#5a5650", line=False)
        p.path(F.d([(.32, -.26), (.56, -.24), (.6, -.06), (.44, 0)]), blk, line=False)
        p.path(F.d([(.84, -.3), (1.2, -.3), (1.2, .4), (.86, .4)]), blk, line=False)
    p.eye(*F(.47, -.13), 3.2, iris="#e08a1a")


@mam("gelada", "Gelada")
def gelada(p):
    """the gelada male: a grass-eating baboon -- the long heavy brown CAPE of hair from the shoulders and back hanging
    past the flanks in pointed locks; the bare RED hourglass patch lying on the chest, edged white; a dark face with a
    short deep muzzle and the nose upturned, set back from its end; pale eyelids under a heavy dark brow, the crown
    hair swept back; a tufted tail"""
    fur, cape, face, red = "#7a5a3c", "#5e4428", "#2e2622", "#c8382e"
    p.shadow(128, 186)
    tail(p, [(58, 146), (44, 164), (36, 190)], 8, 6, fur, tuft=cape, tuft_len=14)
    body, near = primate_body(p, fur, shoulder=(162, 156), hip=(84, 148), aw=20, lw=26, hand="hand", plan="monkey",
                              hcol="#3a2c22")
    near(body)
    with p.clip(body):
        hg = smooth([(170, 136), (188, 132), (180, 150), (190, 170), (170, 174), (174, 154)])
        p.path(hg, red, line="#f2ece4", width=2.6)
    # the cape: a sheet over the shoulders and back, then its long pointed locks hanging past the flanks
    p.shape([(182, 112), (168, 104), (146, 108), (116, 120), (94, 134), (100, 150), (150, 144), (172, 130)], cape, t=.8)
    locks(p, [(x, 128 - (x - 100) * .12) for x in range(100, 174, 9)], 40, cape, w=13, lean=-6, seed=5)
    locks(p, [(166, 118), (174, 116)], 34, shade(cape, .08), w=12, lean=-4, seed=8)
    F = Frame(176, 118, 46, 22)
    for tip in ((-26, -10), (-22, -20), (-12, -24)):
        a = F(.2, -.3)
        p.leaf(a, (a[0] + tip[0], a[1] + tip[1]), 10, cape)
    h = head(p, F, cape, "primate", eye=False, nose=False, mouth=False, snout=.5, hs=.52, jd=.5)
    with clipped(p, h["d"], cape):
        p.path(F.d([(.4, -.32), (.62, -.36), (1.1, -.3), (1.1, .7), (.6, .7), (.4, .1)]), face, line=False)
    brow(p, F, "#1e1a18", u=(.42, .66), v=-.32, w=.12)
    oval(p, *F(.55, -.21), 4.2, 2.8, "#ece2d6", line=False)
    p.eye(*F(.56, -.18), 2, iris="#4a2a10")
    oval(p, *F(.9, -.18), 2.6, 1.8, "#141110", rot=-30, line=False)
    line(p, [F(.97, .16), F(.8, .2)], "#141110", 1.8)


@mam("golden-lion-tamarin", "Golden lion tamarin", note="shown on a branch")
def golden_lion_tamarin(p):
    """a small squirrel-like monkey walking along a branch: compact, on SHORT limbs, claw-like nails gripping; a
    brilliant golden-orange silky coat, the lion's MANE a soft cloud of rounded locks over the head and shoulders,
    the small hairless dark face set inside it -- eyes under a brow, a short muzzle; the long tail hanging down"""
    gold, face = "#e8901e", "#5a3424"
    mc = shade(gold, .06)
    lift = 54                                     # primate_body stands on GROUND: the animal is drawn lifted onto the branch
    branch(p, [(0, 186), (128, 180), (256, 176)], 18)
    tail(p, [(72, 140), (58, 160), (54, 192), (58, 226)], 10, 8, shade(gold, -.12))
    with p.group("translate(0,%d)" % -lift):
        body, near = primate_body(p, gold, shoulder=(162, 202), hip=(92, 198), aw=16, lw=22, hand="hand", plan="monkey",
                                  hcol=shade(gold, -.25), arch=4)
        near(body)
        for x in (166, 106):
            for i in range(3): p.stroke("M%d,%d l3,3" % (x + 4 + i * 4, G - 3), "#2a1a10", 1.6)
        F = Frame(172, 166, 40, 12)
        cx, cy = F(.36, .04)
        # the mane: overlapping rounded locks, from the shoulders up over the crown
        for dx, dy, r in ((-30, 18, 16), (-34, -2, 16), (-24, -20, 16), (-6, -28, 15), (12, -24, 13), (-16, 28, 14),
                          (2, 26, 13), (16, 18, 11), (-14, 0, 22)):
            oval(p, cx + dx, cy + dy, r, r * .92, mc)
        for dx, dy in ((-44, 6), (-40, -16), (-26, 36)):
            p.leaf((cx + dx * .6, cy + dy * .6), (cx + dx, cy + dy), 12, mc, round_=.35)
        oval(p, cx - 8, cy, 24, 26, mc, line=False)
        h = head(p, F, face, "primate", eye=False, nose=False, mouth=False, snout=.34, hs=.4, jd=.4)
        brow(p, F, face, u=(.52, .74), v=-.24, w=.08)
        p.eye(*F(.66, -.14), 2.6, iris="#4a2a10")
        oval(p, *F(.95, -.04), 1.6, 1.2, "#1a1210", line=False)


@mam("gorilla", "Gorilla")
def gorilla(p):
    """a silverback: massive, a barrel chest under a hump of shoulder, the back falling to a narrow rump; huge arms
    longer than its legs, knuckle-walking; black, the SILVER saddle across the back; the high crested crown (the
    sagittal crest), a heavy brow, a flat black face with broad nostrils, small ears"""
    blk, silver, face = "#272323", "#a8a49e", "#1a1716"
    p.shadow(126, 210)
    body, near = primate_body(p, blk, shoulder=(160, 126), hip=(76, 160), aw=34, lw=32, hand="knuckle", plan="ape",
                              hcol="#3a3434")
    with clipped(p, body, blk):
        p.path(smooth([(40, 140), (60, 118), (110, 106), (140, 100), (130, 130), (90, 146), (50, 160)]), silver, line=False)
    near(body)
    F = Frame(160, 106, 58, 18)
    h = head(p, F, blk, "primate", eye=False, nose=False, mouth=False, snout=.4, hs=.56, pts=None)
    p.shape([F(.04, -.2), F(.14, -.64), (*F(.32, -.8), 0), F(.52, -.5), F(.56, -.3)], blk)
    with clipped(p, h["d"], blk):
        p.path(F.d([(.5, -.3), (1.1, -.3), (1.1, .5), (.5, .5)]), face, line=False)
    brow(p, F, "#3a3434", u=(.5, .74), v=-.3)
    p.eye(*F(.62, -.2), 2.6, iris="#3a2010")
    oval(p, *F(.92, -.08), 4, 3, "#0e0c0c", line=False)
    round_ear(p, F(.3, -.12), 5, blk)


@mam("gibbon", "Lar gibbon", note="walking upright, the long arms raised for balance")
def gibbon(p):
    """the white-handed gibbon walking upright on short legs, its VERY long arms raised up and out for balance, the long
    hooked hands above its head; slim, tailless; dark brown-black with WHITE hands and feet and a white ring of fur
    round the black face"""
    fur, white, face = "#3a302a", "#efe8dc", "#181412"
    p.shadow(130, 110)
    far = shade(fur, -.25)
    strand(p, [(122, 112), (96, 80), (74, 50)], (14, 10), far)
    strand(p, [(74, 50), (66, 32), (72, 22)], (9, 7), white)
    strand(p, [(118, 168), (100, 196), (96, 226)], (20, 12), far)
    p.shape([(88, 224), (104, 222), (108, 232, 0), (84, 232, 0)], white)
    body = smooth([(110, 172), (108, 130), (120, 104), (142, 100), (156, 118), (152, 160), (138, 182), (118, 184)])
    p.path(body, fur)
    strand(p, [(132, 170), (158, 194), (146, 224)], (22, 12), fur)
    p.shape([(140, 222), (162, 222), (166, 232, 0), (138, 232, 0)], white)
    strand(p, [(144, 112), (176, 80), (196, 46)], (15, 10), fur)
    strand(p, [(196, 46), (204, 26), (196, 16)], (10, 8), white)
    F = Frame(128, 84, 40, 6)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.2, hs=.54)
    with clipped(p, h["d"], fur):
        oval(p, *F(.72, 0), 15, 17, white, line=False)
        oval(p, *F(.8, .02), 10, 12, face, line=False)
    p.eye(*F(.76, -.12), 2.6, iris="#3a2010", glint="#cfc6bb")
    oval(p, *F(.97, .02), 1.8, 1.4, "#3a302a", line=False)


@mam("galago", "Senegal galago", note="the bushbaby, sitting up on a branch")
def galago(p):
    """the bushbaby: a small grey-buff lemur-kin sitting up on a branch on its LONG folded hind legs, HUGE round
    amber-brown eyes, big thin rounded ears that fold, a short face; the long bushy tail hanging down"""
    fur, pale = "#b4a68c", "#ece4d6"
    gy = 166
    branch(p, [(0, 176), (128, 170), (256, 166)], 16)
    p.path(smooth([(96, 160), (80, 176), (72, 206), (70, 230), (86, 230), (92, 200), (108, 172)]), shade(fur, -.1))
    body = smooth([(98, 160), (100, 124), (116, 96), (140, 92), (154, 112), (152, 140), (138, 162)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(140, 96), (170, 110), (160, 170), (136, 170), (146, 130)]), pale, line=False)
    hop_leg(p, (116, 146), 22, 108, 150, fur, gy=gy, fcol=shade(fur, -.1), shank_w=9)
    strand(p, [(144, 118), (158, 140), (164, 160)], (9, 6), fur)
    p.shape([(160, 158), (172, 158), (174, 166, 0), (158, 166, 0)], shade(fur, -.1))
    F = Frame(124, 80, 44, 8)
    ear(p, F(.1, -.3), F(-.2, -.86), 24, shade(fur, -.12), inner=PINK, round_=.6)
    h = head(p, F, fur, "primate", eye=False, nose=False, mouth=False, snout=.4, hs=.5)
    with clipped(p, h["d"], fur):
        p.path(strand_d([F(.6, -.5), F(.78, -.1), F(1.0, 0)], (5, 4)), pale, line=False)
    oval(p, *F(.66, -.14), 8, 9, "#3a2410")
    p.eye(*F(.68, -.14), 6, iris="#8a4a14")
    oval(p, *F(.98, -.02), 2, 1.6, "#3a2c28", line=False)


# ==== marsupials, glyptodon ======================================================================================================
@mam("kangaroo", "Red kangaroo", dx=4)
def kangaroo(p):
    """the red kangaroo standing: a pear tipped up -- the weight low in massive haunches, the chest narrow; short arms
    held in front, black-clawed; the long feet flat on the ground; the thick tail as a third leg; a deer-like head with
    tall upright ears; rust-red with a pale belly and a pale muzzle stripe"""
    fur, pale = "#b8603a", "#efe2d0"
    p.shadow(120, 200)
    strand(p, [(88, 190), (56, 212), (24, 226), (10, 230)], (28, 8), shade(fur, -.1))
    hop_leg(p, (110, 196), 34, 104, 176, shade(fur, -.25))
    body = smooth([(84, 206), (84, 160), (100, 116), (124, 90), (148, 96), (154, 130), (146, 176), (130, 214), (100, 220)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(140, 100), (170, 120), (156, 230), (128, 230), (142, 170)]), pale, line=False)
    hop_leg(p, (104, 192), 38, 96, 170, fur)
    for dx, c in ((6, shade(fur, -.2)), (0, fur)):
        strand(p, [(140 + dx, 116), (154 + dx, 134), (164 + dx, 146)], (11, 7), c)
        p.shape([(162 + dx, 144), (170 + dx, 148, 0), (164 + dx, 150)], "#2a2220", width=1.4)
    F = Frame(132, 74, 54, 18)
    ear(p, F(.12, -.3), F(-.12, -.98), 15, shade(fur, -.2), inner=pale)
    h = head(p, F, fur, "cervid", eye=False, nose=False, m=.44, hs=.32, jd=.3)
    with clipped(p, h["d"], fur):
        p.path(strand_d([F(.5, .04), F(.9, .08)], (5, 4)), pale, line=False)
    ear(p, F(.2, -.32), F(.04, -1.02), 16, fur, inner=pale)
    p.eye(*F(.4, -.12), 3.2)
    oval(p, *F(.97, -.06), 3.6, 3, "#2a2220", line=False)


@mam("koala", "Koala", note="clinging to a eucalyptus trunk")
def koala(p):
    """the koala clinging to a tree trunk: a stocky grey body, a stub of a tail; a broad head with BIG round fluffy
    ears fringed white, small eyes, the large black leathery nose; white chest and chin; the long clawed arms round
    the trunk"""
    fur, white, bark = "#9a9894", "#f2f0ec", "#b8a48c"
    p.shadow(176, 70)
    trunk = p.path(smooth([(170, 0), (204, 0), (208, 232, 0), (166, 232, 0)], t=.2), bark)
    with clipped(p, trunk, bark):
        for x in (178, 192): line(p, [(x, 0), (x + 2, 110), (x - 1, 232)], shade(bark, -.25), 1.6)
    strand(p, [(150, 100), (172, 84), (182, 80)], (14, 10), shade(fur, -.25))
    body = smooth([(98, 180), (96, 136), (108, 104), (140, 94), (166, 116), (170, 160), (156, 196), (124, 206)])
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        p.path(smooth([(150, 100), (180, 120), (176, 200), (150, 200), (160, 150)]), white, line=False)
    for a, b in (((134, 178), (174, 192)), ((150, 112), (176, 106))):
        strand(p, [a, lerp(a, b, .6), b], (18, 12), fur)
        for i in range(3): p.shape([(b[0] + 2, b[1] - 4 + i * 4), (b[0] + 9, b[1] - 3 + i * 4, 0), (b[0] + 3, b[1] + i * 4)], "#2a2420", width=1.2)
    F = Frame(110, 82, 54, 8)
    h = head(p, F, fur, "ursid", eye=False, nose=False, mouth=False, m=.64, hs=.5, jd=.46, hm=.2, md=.16, stop=.06)
    with clipped(p, h["d"], fur):
        p.path(F.d([(.5, .2), (1.2, .2), (1.2, .7), (.5, .7)]), white, line=False)
    e = F(.16, -.42)
    oval(p, e[0], e[1], 22, 20, fur)
    oval(p, e[0] + 3, e[1] + 2, 15, 13, white, line=False)
    oval(p, *F(.9, -.08), 7, 10, "#1e1a1a")
    p.eye(*F(.6, -.16), 2.6)


@mam("glyptodon", "Glyptodon", note="extinct (Pleistocene South America): a car-sized armoured kin of the armadillos", dx=5)
def glyptodon(p):
    """the glyptodon: ONE great rigid domed shell of small rosette plates, high and rounded; a bony cap on the short
    deep head; short thick legs; a tail sheathed in rings of armour"""
    shell, skin = "#8a7258", "#6a5848"
    rim = shade(shell, -.4)
    p.shadow(124, 216)
    legs4(p, "pillar", (170, 190), (74, 190), 176, 70, shade(skin, -.2), wf=30, wh=34, spread=8)
    tp = [(32, 178), (16, 196), (8, 218)]
    td = tail(p, tp, 26, 12, shell)
    ringed(p, td, tp, rim, n=4, w=3, start=.1)
    restroke(p, td, shell)
    leg(p, "pillar", (164, 192), 168, skin, w=30)
    leg(p, "pillar", (80, 192), 82, skin, w=34)
    dome = smooth([(22, 196), (28, 140), (66, 92), (126, 78), (184, 92), (216, 140), (214, 196), (120, 202)])
    with clipped(p, dome, shell):
        p.path(dome, shell, line=False)
        scutes(p, dome, (20, 80, 230, 200), shade(shell, .1), rim, r=9.5, seed=2)
        p.path(strand_d([(20, 194), (120, 200), (220, 194)], (10, 10)), shade(shell, -.2), line=False)
    F = Frame(204, 168, 40, 20)
    h = head(p, F, skin, "bovid", eye=False, nose=False, m=.5, hs=.36, hm=.24, md=.22, jd=.4)
    p.path(F.d([(.02, -.2), (.1, -.42), (.5, -.44), (.66, -.24), (.3, -.2)]), shell)
    p.eye(*F(.44, -.12), 2.4)
