"""trees_b.py -- 2D pictures of conifers, palms, cycads and tree ferns, savanna trees, shrubs and vines, tree-like cacti
and succulents, and the extinct trees of the first forests: plants/trees/<id>. Broadleaf trees are in trees_a.py;
helpers in treelib.py."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, poly
from producelib import stamp, oval
from treelib import (TITLES, _ref, fit, G, crown, clump, wood, tube, trunk, balls, dots, flowers, leaves, edge, inside, clusters, bark_lines, loop,
                     ell_pts, cloud_d, strand_d, curve, masses, rim_leaves, rim_compound, compounds, tiers, pinnate, fan, rings,
                     teeth_d, palm_crown, fan_crown, fans, pompoms, centroid, rnd, stroke2, stamps)


def A(id_, title=None, k=None):
    """register plants/trees/<id_>; k: drawn scaled by k about the foot (a tree too big for the frame)"""
    reg = asset("plants/trees/" + id_, title or TITLES[id_], three_d="plants/trees/" + id_)
    if not k: return reg
    def wrap(fn):
        def scaled(p):
            with fit(p, k): fn(p)
        scaled.__doc__ = fn.__doc__
        reg(scaled)
        return fn
    return wrap


def fissures(xs, y0, y1, col, w=1.8, wig=2):
    def m(p):
        bark_lines(p, [[(x, y0 - 2), (x + wig, (y0 + y1) / 2 + 4), (x - wig * .5, y1)] for x in xs], col, w)
    return m


def needles(p, blobs, col, seed=0, out=5, back=-.12, light=.14, dark=-.26, n=None, flat=False):
    """conifer foliage masses with a toothed (needle) rim"""
    return masses(p, blobs, col, seed=seed, edge_="teeth", out=out, clumps=False, light=light, dark=dark, n=n, fine=True, flat=flat)


# ---- conifers ----------------------------------------------------------------------------------------------------------------
@A("spruce")
def spruce(p):
    """the Norway spruce: a straight leader to a spire, whorls of branches from near the ground, the lower ones
    sweeping down and up again at their tips; long cones hanging from the top"""
    p.shadow(128, 150)
    bark, lf = "#75503c", "#2f5a34"
    trunk(p, 128, 190, 16, 12, bark)
    tiers(p, 128, 12, 214, 10, 70, 8, lf, droop=14, teeth=6, seed=2, tooth=6)
    for x, y in [(146, 66), (112, 86), (150, 124), (104, 150)]:
        oval(p, x, y + 9, 3.6, 9, "#8a5a36", width=2)


@A("fir")
def fir(p):
    """the silver fir: a straight trunk under a neat, symmetrical, blunt-topped spire of level whorls, the sprays flat and
    dark with silver undersides; cones standing upright on the top branches"""
    p.shadow(128, 150)
    bark, lf = "#8c8a84", "#2c5a3a"
    trunk(p, 128, 190, 16, 12, bark, dark=-.2)
    tiers(p, 128, 14, 210, 12, 64, 7, lf, droop=3, teeth=7, seed=5, tooth=4, up=4, sag=.05, overlap=.35)
    for x, y in [(118, 44), (138, 42), (110, 72), (146, 70), (128, 30)]:
        p.limb((x, y), (x, y - 15), 7, 6, "#6a4a5a", width=2)
    dots(p, [(x - 1.5, y - 6) for x, y in [(118, 44), (138, 42), (110, 72), (146, 70), (128, 30)]], 1.2, "#b090a0")


@A("douglas")
def douglas(p):
    """the Douglas fir: a giant of the Pacific woods, a thick deeply furrowed red-brown bole, a tall, rather open, uneven
    pyramid of drooping branches; hanging cones with three-pointed bracts"""
    p.shadow(128, 160)
    bark, lf = "#6e5040", "#4e7c46"
    wood(p, [tube([(128, G), (128, 160), (128, 40)], 24, 6, .6)], bark, marks=fissures([120, 128, 136], 230, 160, shade(bark, -.4)))
    tiers(p, 128, 10, 196, 8, 72, 9, lf, droop=12, teeth=4, seed=7, tooth=7, overlap=.1, sag=.16)
    for x, y in [(98, 120), (164, 98), (150, 160), (112, 64)]:
        oval(p, x, y + 10, 4.5, 9, "#9a6a44", width=2)
        p.stroke("M%s,%s l-3,5 M%s,%s l0,6 M%s,%s l3,5" % (f(x - 2), f(y + 12), f(x), f(y + 12), f(x + 2), f(y + 12)), "#d8c890", 1.4)


@A("hemlock")
def hemlock(p):
    """the eastern hemlock: a graceful conifer of cool damp woods, its leader nodding over to one side like a bent fishing
    rod; soft drooping sprays of short flat needles; tiny cones at the twig tips"""
    p.shadow(128, 160)
    bark, lf = "#5e4438", "#2c5a30"
    trunk(p, 128, 190, 18, 12, bark)
    tiers(p, 128, 34, 212, 10, 74, 7, lf, droop=18, teeth=8, seed=9, tooth=4, sag=.22)
    p.path(rnd(smooth([(122, 46), (124, 28), (134, 14), (150, 16), (160, 28, 0), (148, 24), (138, 26), (134, 36), (134, 50)], t=.8)), lf)
    balls(p, [(70, 186), (186, 186), (96, 120), (162, 118), (110, 160)], 3, "#9a7a50", width=1.4)


@A("larch")
def larch(p):
    """the European larch: a slender spire, its branches level and their twigs hanging; soft fresh-green needles in tufts;
    small upright cones; reddish scaly bark showing between the open whorls"""
    p.shadow(128, 140)
    bark, lf = "#7a4e3a", "#8ab84a"
    wood(p, [tube([(128, G), (128, 120), (128, 14)], 16, 3, .5)], bark)
    tiers(p, 128, 16, 208, 6, 62, 9, lf, droop=12, teeth=9, seed=11, tooth=3, overlap=-.15, sag=.05, dark=-.22)
    stamp(p, smooth([(-3, 3), (-3, -4), (0, -7, 0), (3, -4), (3, 3)]), [(106, 96), (152, 116), (98, 160), (160, 172), (140, 64)], "#a86a5a",
          line=outline("#a86a5a"), width=1.4)


@A("cedar", k=0.95)
def cedar(p):
    """the cedar of Lebanon: a massive trunk dividing into great limbs that hold the blue-green foliage in wide, flat,
    level tiers like tables; barrel-shaped cones sitting upright on them"""
    p.shadow(128, 230)
    bark, lf = "#5e5850", "#456a56"
    wood(p, [tube([(128, G), (124, 190), (128, 150)], 34, 24, .6), tube([(124, 160), (96, 130), (54, 112)], 16, 6, flat=False),
             tube([(132, 158), (166, 128), (212, 112)], 16, 6, flat=False), tube([(128, 156), (120, 110), (112, 64)], 14, 5, flat=False),
             tube([(126, 110), (160, 82), (186, 62)], 10, 4, flat=False), tube([(122, 186), (90, 170), (40, 164)], 12, 5, flat=False)],
         bark, marks=fissures([118, 128, 138], 230, 170, shade(bark, -.4)))
    plates = [(56, 104, 50, 13), (204, 104, 46, 13), (40, 156, 34, 10), (184, 60, 40, 12), (108, 58, 40, 12), (100, 104, 36, 11),
              (152, 110, 40, 12), (140, 28, 30, 10), (196, 152, 30, 9)]
    for i, (x, y, rx, ry) in enumerate(plates):
        rim = loop([(x - rx, y + ry * .4), (x - rx * .7, y - ry), (x + rx * .7, y - ry * 1.1), (x + rx, y + ry * .3), (x + rx * .4, y + ry),
                    (x - rx * .4, y + ry)], int(rx / 5), i, .2)
        crown(p, None, lf if i % 3 else shade(lf, -.06), rim=rim, edge="teeth", out=4, seed=i, off=(0, 5), lights=[(x - rx * .3, y - ry * .5, rx * .5, ry * .4)])
    for x, y in [(70, 90), (190, 48), (120, 46), (160, 98)]:
        oval(p, x, y - 4, 4.5, 6.5, "#8a7a5a", width=1.8)


@A("pine")
def pine(p):
    """the Scots pine: a tall bole, grey-brown and plated below, orange and flaking above; the lower branches shed, a high,
    flat-topped, uneven crown of a few heavy limbs with tufts of needles at their ends"""
    p.shadow(128, 170)
    bark, lf = "#c8743e", "#41603a"
    def marks(p):
        p.path("M100,240 L160,240 L156,150 L100,166 Z", "#7a6a5a", line=False)
        bark_lines(p, [[(118, 226), (122, 200)], [(132, 224), (130, 196)], [(126, 210), (128, 176)]], "#4a3e34", 2)
    wood(p, [tube([(124, G), (126, 160), (134, 90), (132, 60)], 18, 8, .5), tube([(132, 98), (100, 76), (66, 64)], 9, 3, flat=False),
             tube([(134, 86), (166, 66), (200, 56)], 9, 3, flat=False), tube([(130, 120), (100, 108), (76, 104)], 7, 2.5, flat=False),
             tube([(134, 114), (170, 104), (196, 96)], 7, 2.5, flat=False)], bark, marks=marks, dark=-.2)
    needles(p, [(70, 56, 36, 16, -.08), (196, 50, 36, 16, -.08), (130, 40, 44, 22), (78, 96, 24, 11), (192, 90, 24, 11), (156, 66, 30, 14),
                (100, 62, 30, 13)], lf, seed=13, out=5)
    stamp(p, smooth([(0, -6, 0), (3, -2), (3, 3), (0, 6), (-3, 3), (-3, -2)]), [(90, 74), (176, 70), (140, 56)], "#8a6a40", line=outline("#8a6a40"), width=1.4)


@A("cypress")
def cypress(p):
    """the Italian cypress: a narrow dark flame, its branches swept up close round the leader, dense with scale-leaf
    sprays to the ground; small round grey-brown cones"""
    p.shadow(128, 80)
    bark, lf = "#6c5848", "#30552e"
    trunk(p, 128, 200, 12, 10, bark)
    crown(p, [(128, 6), (140, 40), (150, 110), (148, 170), (138, 212), (128, 218), (118, 212), (108, 170), (106, 110), (116, 40)], lf, n=34,
          seed=15, round_=.6, off=(5, 4), lights=[(118, 60, 6, 26), (116, 130, 6, 22)], clumps=[(130, 90, 14), (124, 150, 16), (132, 190, 14)])
    balls(p, [(120, 120), (138, 160), (124, 186)], 3, "#7a6a54", width=1.4, gloss=0)


@A("thuja")
def thuja(p):
    """the arborvitae: a dense, neat, narrow cone to the ground, its foliage in flat fan-like sprays of tiny scale leaves;
    little upright cones"""
    p.shadow(128, 110)
    lf = "#3e7034"
    _, rim = crown(p, [(128, 14), (150, 60), (170, 130), (176, 200), (156, 226), (128, 228), (100, 226), (80, 200), (86, 130), (106, 60)], lf,
                   n=30, seed=17, round_=.7, edge="cloud", clumps=[(110, 120, 26), (146, 160, 30), (120, 196, 30), (134, 80, 20)],
                   lights=[(112, 80, 12, 34), (102, 160, 12, 26)])
    stamp(p, smooth([(0, -6, 0), (3, -2), (2, 3), (-2, 3), (-3, -2)]), [(118, 100), (144, 136), (116, 176), (148, 196)], "#9a7a4e", line=outline("#9a7a4e"), width=1.4)


@A("juniper")
def juniper(p):
    """the Greek juniper: a small, slow, gnarled tree of dry stony hillsides, broad and irregular when old; reddish
    peeling bark in strips; cord-like blue-green foliage; round dark blue berry-cones under a pale bloom"""
    p.shadow(128, 190)
    bark, lf = "#8a5a40", "#4e6e58"
    wood(p, [tube([(122, G), (112, 206), (126, 186), (116, 160)], 22, 12, .6), tube([(124, 190), (150, 170), (168, 150)], 12, 5, flat=False),
             tube([(116, 166), (90, 150), (70, 140)], 10, 4, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(114, 228), (110, 206), (118, 188)], [(126, 228), (124, 210)]], shade(bark, .25), 2))
    rims = masses(p, [(80, 128, 40, 30, -.08), (174, 130, 40, 30, -.08), (124, 92, 46, 50), (118, 56, 28, 30), (156, 108, 30, 30), (94, 104, 30, 26)],
                  lf, seed=19, out=4, fine=True, clumps=False, round_=.95)
    pts = [q for i, rim in enumerate(rims) for q in inside(rim, 3, seed=i, gap=12)]
    balls(p, pts, 4, "#4a5080", width=1.4, gloss=0)
    dots(p, [(x - 1, y - 1) for x, y in pts], 1.8, "#9aa0c8")


@A("yew")
def yew(p):
    """the yew: a short thick fluted bole of red-brown bark shedding in strips, a low, broad, dense dome of very dark
    needles; bright red fleshy cups each round a dark seed"""
    p.shadow(128, 220)
    bark, lf = "#7a4636", "#2e4a26"
    wood(p, [tube([(118, G), (116, 196), (108, 170)], 26, 16, .5), tube([(138, G), (142, 196), (150, 170)], 26, 16, .5)], bark,
         marks=lambda p: bark_lines(p, [[(x, 230), (x + 2, 200), (x - 1, 176)] for x in (108, 118, 128, 140, 150)], shade(bark, .2), 2))
    rims = masses(p, [(76, 128, 54, 48, -.04), (182, 126, 54, 48, -.04), (128, 92, 70, 60), (128, 150, 80, 34)], lf, seed=21, light=.3,
                  edge_="teeth", out=3.5, clumps=False, fine=True)
    pts = [q for i, rim in enumerate(rims) for q in inside(rim, 3, seed=i + 3, gap=18)]
    balls(p, pts, 4.6, "#d8202a", width=1.6)
    dots(p, [(x, y + 1) for x, y in pts], 1.6, "#2a3a22")


@A("cryptomeria", k=0.96)
def cryptomeria(p):
    """the Japanese cedar (sugi): a straight trunk in soft reddish-brown bark shredding in long strips; a narrow conical
    crown of rope-like foliage in tufted clumps along the stem; little spiky round cones"""
    p.shadow(128, 140)
    bark, lf = "#8a5238", "#4a7a3a"
    wood(p, [tube([(128, G), (128, 120), (128, 14)], 22, 4, .6)], bark, marks=fissures([121, 128, 135], 230, 150, shade(bark, -.35)))
    blobs = []
    for i, y in enumerate(range(26, 190, 22)):
        w = 12 + (y - 20) * .27
        blobs += [(128 - w * .75, y + 6, w * .6, 13), (128 + w * .75, y, w * .6, 13)]
    blobs.append((128, 20, 12, 14))
    needles(p, [b + ((-.1 if i % 2 else 0),) for i, b in enumerate(blobs)], lf, seed=23, out=4, n=9, flat=True)
    for x, y in [(104, 120), (154, 100), (118, 70), (150, 170)]:
        p.path(rnd(teeth_d(loop(ell_pts(x, y, 4, 4, 8), 8, x), 2.5)), "#8a6a44", width=1.6)


@A("redwood")
def redwood(p):
    """the coast redwood, the tallest tree on earth: a straight column of a trunk in thick soft fibrous red-brown bark,
    bare for half its height, its foot flared; above, a narrow, irregular spire of short drooping sprays to a point"""
    p.shadow(128, 100)
    bark, lf = "#a05a3a", "#3e6634"
    wood(p, [tube([(128, G), (128, 150), (128, 12)], 26, 5, .7)], bark,
         marks=fissures([119, 124, 129, 134], 230, 110, shade(bark, -.35), w=1.8))
    rng = random.Random(25)
    blobs, spr = [(128, 18, 5, 12)], []
    for i, y in enumerate(range(28, 132, 10)):
        w = 6 + (y - 14) * .2 + rng.uniform(-3, 4)
        sd = 1 if i % 2 else -1
        x = 128 + sd * w * .45
        blobs.append((x, y, w * .62, 7 + rng.uniform(0, 2)))
        spr.append("M%d,%dq%d,0 %d,%d" % (x + sd * w * .5, y, sd * 6, sd * 9, 8))
        if i % 3 == 1: blobs.append((128 - sd * w * .3, y + 4, w * .4, 6))
    needles(p, blobs, lf, seed=25, out=3, n=8, flat=True)
    p.stroke("".join(spr), outline(lf), 5); p.stroke("".join(spr), shade(lf, .1), 2.6)


@A("sequoia", k=0.95)
def sequoia(p):
    """the giant sequoia, the largest tree on earth: a colossal column of a trunk in deeply furrowed cinnamon-red bark,
    flared at the foot; far up, a rounded, conical crown of blue-green scale foliage in dense clumps"""
    p.shadow(128, 160)
    bark, lf = "#b4603e", "#4f6e5a"
    wood(p, [tube([(128, G), (128, 170), (128, 60)], 52, 26, .6), tube([(132, 118), (156, 104), (172, 100)], 10, 4, flat=False),
             tube([(124, 130), (100, 116), (84, 114)], 10, 4, flat=False)], bark,
         marks=fissures([110, 118, 126, 134, 142], 230, 110, shade(bark, -.35), w=2.4, wig=3))
    masses(p, [(128, 36, 30, 28, -.06), (100, 74, 30, 26, -.04), (158, 70, 30, 28, -.04), (90, 108, 26, 18), (168, 104, 26, 18), (128, 84, 30, 26)],
           lf, seed=27, clumps=False, round_=.9)


@A("metasequoia")
def metasequoia(p):
    """the dawn redwood, a living fossil: a fluted trunk of red-brown bark, strongly flared and buttressed at the foot,
    deep hollows under each limb; a neat soft cone of fine, feathery, drooping fresh green sprays"""
    p.shadow(128, 130)
    bark, lf = "#8e5a40", "#84b450"
    wood(p, [tube([(128, G), (128, 196), (128, 30)], 28, 6, 1.4, pow_=9)], bark,
         marks=lambda p: bark_lines(p, [[(x, 232), (x * .6 + 128 * .4, 214), (x * .3 + 128 * .7, 190)] for x in (100, 112, 122, 136, 146, 158)],
                                    shade(bark, -.32), 2.2))
    tiers(p, 128, 10, 178, 6, 62, 9, lf, droop=12, teeth=7, seed=29, tooth=6, overlap=.3, sag=.12, dark=-.2, light=.14)


@A("baldcypress")
def baldcypress(p):
    """the bald cypress of the southern swamps: a trunk swollen at its foot into a broad fluted buttress standing in
    water, woody 'knees' poking up round it; a flat-topped crown of feathery pale green, hung with grey Spanish moss"""
    bark, lf = "#8a6a56", "#6a9a44"
    oval(p, 128, 222, 120, 16, "#6a8aa0", width=2.5)
    wood(p, [tube([(128, 222), (128, 180), (128, 70)], 52, 16, .4, pow_=3), tube([(128, 110), (98, 86), (70, 76)], 10, 4, flat=False),
             tube([(129, 100), (160, 82), (190, 74)], 10, 4, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(x, 222), (x + 2, 196), (x, 170)] for x in (110, 120, 136, 146)], shade(bark, -.3), 2.2))
    for x, h in [(64, 14), (84, 10), (180, 12), (200, 16), (220, 8)]:
        p.shape([(x - 5, 216), (x - 3, 216 - h), (x, 214 - h - 3), (x + 3, 216 - h), (x + 5, 216)], bark, width=2)
    p.stroke("M30,224 h40 M170,226 h44 M96,232 h40", shade("#6a8aa0", .3), 2)
    rims = needles(p, [(72, 70, 44, 22, -.06), (186, 64, 46, 24, -.06), (128, 46, 52, 26), (100, 92, 34, 16), (160, 90, 34, 16)], lf, seed=31, out=4)
    r = random.Random(3)
    d = " ".join("M%d,%d q%d,%d %d,%d q%d,%d %d,%d" % (x, y, -3, 8, 0, 14, 3, 6, r.choice((-2, 2)), r.uniform(10, 18))
                 for x, y in [(52, 84), (58, 86), (76, 88), (176, 80), (182, 82), (204, 78), (110, 100), (116, 101), (150, 100), (226, 72), (34, 80)])
    p.stroke(d, "#5a5e54", 4.4); p.stroke(d, "#b4b8aa", 2.4)


@A("araucaria", k=.94)
def araucaria(p):
    """the monkey puzzle: one straight grey trunk, wrinkled in rings like an elephant's hide, rising through a high crown
    of long rope-like branches in whorls, level then turned up at their ends, clad in sharp overlapping leaves; big round
    cones at the ends of the upper branches"""
    p.shadow(128, 150)
    bark, lf = "#7a746a", "#3a5e2e"
    wood(p, [tube([(128, G), (128, 120), (128, 22)], 20, 6, .5)], bark, dark=-.2,
         marks=lambda p: bark_lines(p, [[(120, y), (128, y + 2), (136, y)] for y in range(224, 140, -10)], shade(bark, -.3), 1.6))
    ropes = []
    for i, (y, L) in enumerate([(134, 92), (112, 86), (90, 74), (70, 60), (52, 44), (36, 28)]):
        rise = 22 + i * 2
        for sd in (-1, 1):
            ropes.append(tube([(128, y), (128 + sd * L * .55, y + 6), (128 + sd * L * .92, y - rise * .3), (128 + sd * L, y - rise)], 11, 8, flat=False))
    ropes.append(tube([(128, 34), (128, 10)], 10, 8, flat=False))
    def scales(p):
        p.raw('<g fill="none" stroke="%s" stroke-width="1.4">' % shade(lf, -.35))
        for t in ropes:
            sp = t["spine"]
            p.raw('<path d="%s" stroke-dasharray="2 4"/>' % rnd(smooth(sp, closed=False)))
        p.raw("</g>")
    wood(p, ropes, lf, marks=scales, dark=-.25)
    balls(p, [(54, 112), (204, 110), (78, 66), (180, 64)], 7, "#7a7a3a", gloss=0)


@A("wollemia")
def wollemia(p):
    """the Wollemi pine, a living fossil found in 1994: a few thin straight stems in knobbly 'bubbling' brown bark, and up
    them a ladder of short, level, fuzzy rope-like branches -- bottle-brushes of flat needles, lime green at the growing
    tips -- with sky between; round cones at some branch ends"""
    p.shadow(128, 120)
    bark, lf, lime = "#6e4a36", "#3e6a2e", "#a6cc44"
    trunks = [(116, 96, 24, 10), (134, 136, 44, 9), (148, 174, 84, 7)]
    wood(p, [tube([(x0, G), (x0 + (x1 - x0) * .4, 140), (x1, top)], w, 3, .4, n=4) for x0, x1, top, w in trunks], bark,
         marks=lambda p: dots(p, [(x0 + (x1 - x0) * (G - y) / (G - top) + (i % 2) * 2 - 1, y) for x0, x1, top, w in trunks
                                  for i, y in enumerate(range(G - 6, top + 30, -9))], 1.4, shade(bark, .22)))
    rng = random.Random(4)
    ropes, tips, cones = [], [], []
    for j, (x0, x1, top, w) in enumerate(trunks):
        for i, y in enumerate(range(top + 2, 190 - j * 6, 18)):
            x = x0 + (x1 - x0) * (G - y) / (G - top)
            for sd in (-1, 1):
                if (i + j) % 3 == 2 and sd == (-1) ** i: continue
                L = (12 + (y - top) * .14 + rng.uniform(-3, 4)) * sd
                yy = y + (sd > 0) * 7
                ropes.append("M%d,%dq%d,%d %d,%d" % (x, yy, L * .5, 6, L, 3))
                tips.append("M%d,%dq%d,%d %d,%d" % (x + L, yy + 3, sd * 4, 0, sd * 7, -4))
                if rng.random() < .1: cones.append((x + L + sd * 3, yy - 6))
            if i == 0: tips.append("M%d,%dl%d,-9" % (x, y + 4, (x1 - x0) * .05))
    d, t = "".join(ropes), "".join(tips)
    oc = outline(lf)
    di, ti = _ref(p, d), _ref(p, t)
    for dd, c, w, da in ((di, oc, 13, "1.8 1.2"), (ti, oc, 11, "1.8 1.2"), (di, oc, 6, ""), (di, lf, 4.4, ""), (di, shade(lf, .12), 10, "1 2"),
                         (ti, lime, 8.5, "1 2"), (ti, lime, 3.5, "")):
        p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (dd, c, w, ' stroke-dasharray="%s"' % da if da else ""))
    balls(p, cones, 4.2, "#7a8a3a", dark=-.2)


@A("podocarpus", k=0.95)
def podocarpus(p):
    """the yellowwood: a conifer without needles -- a dense, upright column of long narrow leathery leaves, dark and
    glossy; seeds each on a swollen red-purple fleshy stalk"""
    p.shadow(128, 140)
    bark, lf = "#7a5e4c", "#2e5a2a"
    trunk(p, 128, 190, 18, 14, bark)
    rims = masses(p, [(128, 52, 34, 40, -.04), (110, 110, 38, 40), (148, 104, 38, 44), (128, 160, 48, 36), (128, 100, 30, 30)], lf, seed=33,
                  fringe=("lance", None, 18, 2), light=.26)
    pts = [(104, 96), (152, 80), (120, 150), (150, 140), (110, 60), (140, 180)]
    dots(p, pts, 4, "#8c2a4c", line=outline("#8c2a4c"), width=1.4)
    dots(p, [(x, y - 6) for x, y in pts], 3.2, "#6a8a4a", line=outline("#6a8a4a"), width=1.4)


@A("archaeopteris", k=0.96)
def archaeopteris(p):
    """Archaeopteris (late Devonian, ~370 million years ago), the first true tree: a woody conifer-like trunk and a
    spire-shaped crown of flat, fern-like branch systems held in spirals, frond on frond"""
    p.shadow(128, 140)
    bark, lf = "#6a6250", "#4e7a2e"
    wood(p, [tube([(128, G), (128, 150), (128, 20)], 22, 5, .6)], bark, marks=fissures([122, 130], 230, 160, shade(bark, -.35)))
    for i, y in enumerate(range(186, 20, -20)):
        L = 22 + (y - 20) * .38
        for sd in (-1, 1):
            tip = (128 + sd * L, y + 10 + L * .15)
            pinnate(p, (128, y), tip, 11 + L * .08, shade(lf, -.12 if (i + (sd > 0)) % 2 else 0), bow=-sd * .08, n=max(5, int(L / 5)), ang=60, hang=.2,
                    width=1.6, start=.12)
    pinnate(p, (128, 30), (128, 4), 8, lf, bow=0, n=4, ang=50, hang=0, width=1.6, comb=False)


# ---- palms, cycads, tree ferns --------------------------------------------------------------------------------------------
def palm_trunk(p, ctrl, w0, w1, col, scars="ring", every=8, flare=.5):
    ids = []
    t = tube(ctrl, w0, w1, flare)
    def marks(p):
        if scars == "ring":
            bark_lines(p, rings(ctrl, lambda s: w0 + (w1 - w0) * s, every, tilt=1.5), shade(col, -.35), 1.6)
        elif scars == "diamond":   # old leaf bases: a criss-cross
            r = rings(ctrl, lambda s: w0 + (w1 - w0) * s, every, tilt=0)
            bark_lines(p, [[a, (b[0], b[1] + every * .6), c] for a, b, c in r], shade(col, -.35), 1.8)
            bark_lines(p, [[a, (b[0], b[1] - every * .5), c] for a, b, c in r], shade(col, .15), 1.4)
        elif scars == "fibre":
            r = rings(ctrl, lambda s: w0 + (w1 - w0) * s, every, tilt=-2, jit=2, seed=1)
            bark_lines(p, [[a, (b[0], b[1] + 4), c] for a, b, c in r], shade(col, -.4), 2.2)
    return wood(p, [t], col, marks=marks)


@A("palm")
def date_palm(p):
    """the date palm: a leaning bole patterned with old leaf bases spiralling up, a crown of long arching feather fronds,
    the oldest hanging, the youngest standing up; heavy orange date clusters below the crown"""
    p.shadow(128, 150)
    bark, lf = "#8a7458", "#6b8f3a"
    top = (142, 80)
    palm_trunk(p, [(118, G), (126, 166), (136, 120), top], 24, 18, bark, "diamond", 9)
    palm_crown(p, top, [(-178, 104, .55), (-2, 104, .55), (-150, 106, .3), (-30, 106, .3)], lf, w=26, n=15, ang=38, hang=.35)
    for x, y in [(128, 90), (154, 90)]:
        p.stroke("M%s,%s q2,10 0,24" % (f(x), f(y)), "#c8902a", 3)
        balls(p, [(x - 5 + (i % 3) * 5 + (i // 3 % 2) * 2, y + 14 + (i // 3) * 5) for i in range(12)], 3, "#e0802a", width=1.2, gloss=0)
    palm_crown(p, top, [(-128, 84, .14), (-52, 84, .14), (-102, 70, .04), (-76, 72, .04), (-165, 96, .42), (-15, 96, .42)], lf, w=26, n=15,
               ang=38, hang=.35, back=-.08)


@A("coconut")
def coconut(p):
    """the coconut palm: a tall slender grey trunk ringed by old frond scars, swollen at its foot and curving up from a
    lean; a crown of long drooping feather fronds; a cluster of green coconuts under it"""
    p.shadow(110, 150)
    bark, lf = "#8e8678", "#6f9a36"
    top = (160, 70)
    palm_trunk(p, [(84, G), (98, 180), (128, 120), top], 22, 14, bark, "ring", 7, flare=.8)
    palm_crown(p, top, [(-175, 96, .7), (5, 90, .8), (-140, 96, .45), (-40, 92, .5)], lf, w=24, n=15, ang=34, hang=.6)
    balls(p, [(148, 84), (160, 88), (172, 84), (154, 96), (166, 96)], 8, "#8a9a2c", dark=-.15)
    palm_crown(p, top, [(-115, 70, .25), (-65, 72, .3), (-158, 92, .65), (-22, 90, .65), (-92, 56, .08)], lf, w=24, n=14, ang=34, hang=.6, back=-.06)


def shaggy(p, cx, y0, y1, w0, w1, col, seed=0, lean=0, hair=5):
    """a straight trunk wrapped in coarse hanging fibre: a ragged outline, its locks hanging down, and fibre strokes"""
    rng = random.Random(seed)
    L, R, st = [], [], []
    n = int((y0 - y1) / hair)
    for i in range(n + 1):
        y = y0 - (y0 - y1) * i / n
        s = i / n
        w = (w0 + (w1 - w0) * s) / 2
        x = cx + lean * s
        o = rng.uniform(3, 7)
        if i: L += [(x - w + 1, y, 0), (x - w - o, y + hair * .8, 0)]; R += [(x + w + o, y + hair * .8, 0), (x + w - 1, y, 0)]
        else: L.append((x - w, y, 0)); R.append((x + w, y, 0))
        if 0 < i < n:
            for _ in range(2):
                u = rng.uniform(-.8, .8) * w
                st.append("M%d,%dl%d,%d" % (x + u, y - 4, rng.uniform(-2, 2), rng.randint(6, 10)))
    q = L[::-1] + R
    p.raw('<path d="M%sZ" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round"/>' % ("L".join("%d,%d" % v[:2] for v in q), col, outline(col)))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-linecap="round"/>' % ("".join(st), shade(col, -.32)))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.2" stroke-linecap="round" opacity=".7"/>' % ("".join(st[1::3]), shade(col, .22)))


def thatch(p, cx, top, bot, wt, wb, col, seed=0, n=9):
    """the skirt of dead fan leaves hanging down a palm's trunk: straw-brown, ragged at the hem, streaked"""
    rng = random.Random(seed)
    hem = []
    for i in range(n + 1):
        x = cx - wb / 2 + wb * i / n
        hem.append((x, bot + (rng.uniform(6, 14) if i % 2 == 0 else rng.uniform(-4, 2)), 0))
    pts = [(cx - wt / 2, top), (cx + wt / 2, top), (cx + wb / 2 + 2, bot - (bot - top) * .4)] + hem[::-1] + [(cx - wb / 2 - 2, bot - (bot - top) * .4)]
    p.shape(pts, col, t=.5)
    st = "".join("M%d,%dL%d,%d" % (cx + (rng.uniform(-.45, .45)) * wt, top + 4, cx + (u := rng.uniform(-.48, .48)) * wb, bot - rng.uniform(0, 8))
                 for _ in range(n + 4))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round"/>' % (st, shade(col, -.3)))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.2" stroke-linecap="round"/>' % (st[:len(st) // 3].rsplit("M", 1)[0], shade(col, .18)))


@A("fanpalm")
def fanpalm(p):
    """the California fan palm: a stout straight grey column; a round head of great pleated fans on long stalks; below it
    the dead leaves kept for years in a straw-brown petticoat hanging well down the trunk"""
    p.shadow(128, 150)
    bark, lf = "#8a8274", "#7a9e4c"
    palm_trunk(p, [(128, G), (128, 160), (128, 100)], 38, 32, bark, "ring", 9, flare=.3)
    thatch(p, 128, 94, 166, 40, 46, "#b8985e", seed=3, n=8)
    fans(p, (128, 90), [(-150, 34, .9), (-30, 34, .9), (-100, 38, .6), (-70, 38, .7), (-175, 30, .45), (-5, 30, .45),
                        (160, 26, .5), (20, 26, .5), (-125, 30, 1), (-55, 30, 1), (-90, 22, .95)], lf, r=38, n=12, stalk="#9a9258")


@A("washingtonia")
def washingtonia(p):
    """the Mexican fan palm: a very tall, thin, reddish-grey column, flared at the foot, and high up a small compact head
    of bright green fans over a long hanging brown thatch of dead ones -- the palm of every warm promenade"""
    p.shadow(128, 90)
    bark, lf = "#8c7a6a", "#6aa044"
    palm_trunk(p, [(124, G), (126, 150), (130, 66)], 20, 12, bark, "ring", 6, flare=.7)
    thatch(p, 130, 58, 132, 26, 28, "#a88450", seed=5, n=6)
    fans(p, (130, 56), [(-150, 20, .8), (-30, 20, .8), (-95, 22, .6), (-175, 18, .4), (-5, 18, .4), (155, 16, .5), (25, 16, .5),
                        (-125, 18, 1), (-60, 18, 1)], lf, r=26, n=10, stalk="#8a8a4a", width=1.6, sw=2)


@A("chamaerops")
def chamaerops(p):
    """the dwarf fan palm, Europe's own: a low bushy clump -- several short shaggy stems leaning out from the middle, hidden
    in a mound of many stiff, deeply cut, grey-green fans on long thin stalks"""
    p.shadow(128, 200)
    lf, fib = "#7e9a78", "#7a6040"
    tops = [(100, 176), (156, 174), (128, 164)]
    for i, (x, y) in enumerate(tops):
        shaggy(p, (x + 128) / 2, G, y, 15, 13, fib, seed=i, lean=(x - 128) / 1.2, hair=7)
    sp = [(-170, 40, .7), (-10, 40, .7), (-150, 34, 1), (-30, 34, 1), (-120, 40, .8), (-60, 40, .8), (-195, 30, .5), (15, 30, .5), (-90, 38, .95)]
    for i, (x, y, o, k) in enumerate([(110, 172, -30, 7), (146, 170, 30, 7), (100, 160, -10, 5), (156, 158, 10, 5), (128, 166, 0, 9)]):
        q = [(a + o, L, s) for a, L, s in sp]
        fans(p, (x, y), q[:k] if k < 9 else q, shade(lf, -.06 * (i < 2) + .04 * (i == 4)), r=21, n=11,
             split=.38, droop=.15, spread=68, stalk="#8a9466", width=1.5, sw=2)


@A("trachycarpus")
def trachycarpus(p):
    """the windmill palm, the hardy palm of temperate gardens: one slim trunk wrapped in a coarse shaggy brown mat of fibre
    and old leaf bases; a head of stiff round fans held out on long stalks, the fingers drooping at their tips"""
    p.shadow(128, 100)
    lf = "#5e9440"
    shaggy(p, 128, G, 92, 24, 20, "#6e5034", seed=7, hair=7)
    fans(p, (128, 90), [(-150, 36, .85), (-30, 36, .85), (-105, 42, .65), (-75, 40, .75), (-178, 30, .4), (2, 30, .4), (150, 30, .55), (30, 30, .55),
                        (110, 22, .4), (-128, 34, 1), (-52, 34, 1), (-90, 30, .9)], lf, r=34, n=13, split=.32, droop=.35, stalk="#7a7444", sw=2)


@A("fishtail")
def fishtail(p):
    """the fishtail palm: a single grey ringed trunk crowned with huge twice-divided leaves -- the only palms so -- their
    leaflets ragged wedges like a fish's tail; long hanging tassels of flowers and red-black fruit"""
    p.shadow(128, 140)
    bark, lf = "#8a8678", "#3e6c2c"
    top = (128, 84)
    palm_trunk(p, [(128, G), (128, 150), top], 22, 18, bark, "ring", 9)
    for x, L in [(104, 70), (116, 90), (144, 84), (156, 64)]:
        p.stroke("M%s,%s q-2,%s 0,%s" % (f(x), f(top[1] + 14), f(L / 2), f(L)), "#7a6a40", 2)
        dots(p, [(x + (k % 2) * 2 - 1, top[1] + 24 + k * 6) for k in range(int(L / 6) - 1)], 2.6, "#6a2a24")
    wedge = smooth([(0, 0, 0), (7, -8), (5, -14, 0), (1, -11), (-2, -15, 0), (-5, -9)], t=.5)
    for i, (a, L, sag) in enumerate([(-175, 100, .55), (-5, 100, .55), (-140, 96, .2), (-40, 96, .2), (-112, 70, 0), (-68, 70, 0)]):
        r = math.radians(a)
        tip = (top[0] + L * math.cos(r), top[1] + L * math.sin(r) + L * sag)
        mid = ((top[0] + tip[0]) / 2 + (0 if abs(math.cos(r)) < .3 else 0), (top[1] + tip[1]) / 2 - L * .18)
        col = shade(lf, -.12) if i < 2 else lf
        p.stroke("M%d,%d Q%d,%d %d,%d" % (top[0], top[1], mid[0], mid[1], tip[0], tip[1]), outline(lf), 3.5)
        p.stroke("M%d,%d Q%d,%d %d,%d" % (top[0], top[1], mid[0], mid[1], tip[0], tip[1]), "#6a7a3a", 1.8)
        pl = []
        for k in range(1, 8):
            s = k / 8
            x = (1 - s) ** 2 * top[0] + 2 * (1 - s) * s * mid[0] + s * s * tip[0]
            y = (1 - s) ** 2 * top[1] + 2 * (1 - s) * s * mid[1] + s * s * tip[1]
            for sd in (-1, 1):
                pl.append((x, y, (math.degrees(r) + 90) + sd * 60 + 30 * s * sd))
        p.raw('<g fill="%s" stroke="%s" stroke-width="1.4" stroke-linejoin="round">' % (col, outline(lf)))
        pid = __import__("treelib")._ref(p, wedge)
        p.raw("".join('<use href="#%s" transform="translate(%d %d) rotate(%d) scale(1.3)"/>' % (pid, x, y, a2) for x, y, a2 in pl) + "</g>")


@A("cycad")
def cycad(p):
    """the sago cycad, a living fossil of the dinosaurs' age: a short stout trunk armoured in old leaf bases, a rosette
    of stiff, glossy, dark feather leaves arching out, a golden cone in the middle"""
    p.shadow(128, 200)
    bark, lf = "#6e6050", "#4a7a30"
    top = (128, 150)
    palm_trunk(p, [(128, G), (128, 196), top], 46, 40, bark, "diamond", 8, flare=.2)
    palm_crown(p, top, [(-180, 96, .25), (0, 96, .25), (-155, 98, .05), (-25, 98, .05)], lf, w=20, n=18, ang=50, hang=.1, arch=.12)
    palm_crown(p, top, [(-130, 92, -.12), (-50, 92, -.12), (-110, 82, -.2), (-70, 82, -.2), (-168, 90, .3), (-12, 90, .3)], lf, w=20, n=18,
               ang=50, hang=.1, arch=.12, back=-.06)
    p.shape([(116, 152), (118, 132), (128, 120), (138, 132), (140, 152)], "#c8943e", t=.8)
    bark_lines(p, [[(118, 144), (128, 138), (138, 144)], [(120, 134), (128, 128), (136, 134)]], "#8a5a20", 1.6)


@A("treefern")
def treefern(p):
    """the tree fern: a fern grown into a little tree, unchanged since the coal forests -- one slender trunk, brown-black
    and shaggy with old frond bases and roots, crowned by a great spreading shuttlecock of lacy fronds; uncurling
    fiddleheads in the middle"""
    p.shadow(128, 160)
    bark, lf = "#5a4636", "#5a8a32"
    top = (128, 80)
    palm_trunk(p, [(126, G), (124, 150), top], 26, 18, bark, "fibre", 6)
    fr = [(-175, 104, .55), (-5, 104, .55), (-150, 100, .25), (-30, 100, .25), (-125, 92, .05), (-55, 92, .05)]
    palm_crown(p, top, fr[:4], lf, w=20, n=20, ang=62, hang=.1, arch=.16, back=-.14)
    for x, y, s in [(116, 62, 1), (138, 58, -1)]:
        p.stroke("M%s,%s q%s,-16 %s,-26 a6,6 0 1 %s %s,-4" % (f(x + 4 * s), f(y + 20), f(-2 * s), f(2 * s), 1 if s > 0 else 0, f(8 * s)), outline("#8a9a4a"), 5)
        p.stroke("M%s,%s q%s,-16 %s,-26 a6,6 0 1 %s %s,-4" % (f(x + 4 * s), f(y + 20), f(-2 * s), f(2 * s), 1 if s > 0 else 0, f(8 * s)), "#9aaa52", 2.6)
    palm_crown(p, top, fr[4:] + [(-170, 96, .45), (-10, 96, .45)], lf, w=20, n=20, ang=62, hang=.1, arch=.16, back=-.06)


# ---- savanna and desert trees --------------------------------------------------------------------------------------------
@A("acacia")
def acacia(p):
    """the umbrella thorn of the savanna: a short trunk forking low into several leaning stems that fan out and level off
    under a wide, flat-topped canopy of tiny feathery grey-green leaves; long white thorns in pairs"""
    p.shadow(128, 236)
    bark, lf = "#5a4c40", "#7a8c4e"
    wood(p, [tube([(124, G), (122, 200), (128, 184)], 22, 16, .6), tube([(124, 190), (96, 150), (60, 112), (40, 96)], 12, 4, flat=False),
             tube([(130, 188), (160, 148), (196, 112), (216, 98)], 12, 4, flat=False), tube([(126, 186), (118, 140), (110, 100)], 10, 4, flat=False),
             tube([(128, 186), (142, 140), (156, 100)], 10, 4, flat=False)], bark,
         marks=lambda p: p.stroke("M108,206 l-6,-4 M140,200 l6,-4 M78,138 l-6,0 M180,136 l6,0", "#f0ece0", 2))
    crown(p, [(8, 96), (24, 74), (80, 62), (128, 58), (180, 60), (236, 72), (250, 94), (224, 106), (176, 98), (128, 104), (76, 100), (30, 108)],
          lf, n=30, seed=3, round_=.6, lights=[(70, 72, 40, 7), (170, 70, 44, 7)], clumps=[(60, 96, 40), (128, 94, 50), (196, 92, 40)], off=(0, 5))


@A("baobab")
def baobab(p):
    """the baobab: an enormous swollen bottle of a bole, smooth grey-pink and folded, carrying a few short stout limbs
    that spread like roots in the air, thinly leafed; velvety fruit hanging on long stalks"""
    p.shadow(128, 200)
    bark, lf = "#a8968a", "#5a8a32"
    wood(p, [tube([(128, G), (124, 170), (128, 100)], 88, 40, .2, pow_=1.5), tube([(110, 108), (90, 76), (60, 64), (36, 46)], 18, 6, flat=False),
             tube([(146, 108), (168, 78), (198, 66), (222, 46)], 18, 6, flat=False), tube([(122, 104), (112, 62), (98, 34)], 16, 6, flat=False),
             tube([(134, 104), (146, 66), (164, 36)], 16, 6, flat=False), tube([(90, 76), (82, 48)], 8, 4, flat=False),
             tube([(168, 78), (180, 54)], 8, 4, flat=False)], bark, dark=-.18,
         marks=lambda p: bark_lines(p, [[(x, 230), (x + 2, 190), (x - 2, 130)] for x in (100, 118, 138, 156)], shade(bark, -.25), 2.2))
    needles(p, [(36, 44, 18, 10), (98, 30, 20, 10), (164, 32, 20, 10), (222, 44, 18, 10), (82, 46, 14, 8, -.1), (180, 52, 14, 8, -.1)], lf, seed=35, out=3, n=8, flat=True)
    pts = [(62, 92), (196, 90), (106, 82)]
    p.stroke(" ".join("M%d,%d l1,22" % (x, y - 22) for x, y in pts), "#5a4a30", 1.6)
    stamp(p, smooth([(0, -6), (5, -2), (5, 8), (0, 12), (-5, 8), (-5, -2)]), pts, "#9aa088", line=outline("#9aa088"), width=1.8)


@A("dragon")
def dragon(p):
    """the dragon blood tree of Socotra: a stout smooth grey trunk that forks in two, and each fork in two again, over
    and over, into a dense, upturned-umbrella crown packed with stiff leaves"""
    p.shadow(128, 200)
    bark, lf = "#8a8a82", "#4a6e3a"
    tubes = [tube([(128, G), (128, 160), (128, 140)], 30, 26, .4)]
    def fork(x, y, a, L, w, d):
        if d == 0: return
        for sd in (-1, 1):
            b = math.radians(a + sd * (22 + 6 * d))
            ex, ey = x + L * math.sin(b), y - L * math.cos(b)
            tubes.append(tube([(x, y), (ex, ey)], w, w * .72, flat=False, n=3))
            fork(ex, ey, a + sd * (22 + 6 * d) * .6, L * .72, w * .7, d - 1)
    fork(128, 144, 0, 44, 20, 3)
    wood(p, tubes, bark, dark=-.2)
    crown(p, [(14, 76), (40, 48), (90, 32), (128, 28), (166, 32), (216, 48), (242, 76), (210, 82), (170, 80), (128, 84), (86, 80), (46, 82)], lf,
          n=26, seed=37, edge="teeth", out=5, off=(0, 5), lights=[(90, 42, 40, 6), (166, 42, 40, 6)], clumps=[])


@A("joshua")
def joshua(p):
    """the Joshua tree of the Mojave: a shaggy trunk clad in old dead leaves, branching irregularly into a few crooked
    arms, each ending in a tight spiky rosette of stiff blue-green daggers; creamy flower clusters"""
    p.shadow(128, 200)
    bark, lf = "#9a8a72", "#7a9468"
    arms = [tube([(128, G), (126, 180), (130, 140)], 26, 20, .4), tube([(128, 150), (100, 128), (82, 96), (70, 66)], 16, 12, flat=False),
            tube([(130, 146), (160, 124), (176, 96), (194, 78)], 16, 12, flat=False), tube([(128, 144), (134, 110), (128, 74)], 15, 12, flat=False),
            tube([(92, 112), (64, 108), (46, 90)], 12, 10, flat=False), tube([(176, 100), (204, 108), (220, 96)], 12, 10, flat=False)]
    def shag(p):
        bark_lines(p, [[(x, y), (x - 2, y + 7)] for x in range(110, 150, 6) for y in range(140, 232, 12)] +
                   [[(x, y), (x + 1, y + 6)] for x in range(64, 200, 7) for y in range(84, 136, 11)], shade(bark, -.35), 1.6)
    wood(p, arms, bark, marks=shag)
    for x, y in [(70, 62), (194, 74), (128, 70), (46, 86), (220, 92)]:
        pts = [(x, y + 6, 0)]
        for k in range(15):
            a = math.radians(-170 + k * 160 / 14)
            L = 26 if k % 2 else 20
            pts += [(x + L * math.cos(a), y + 4 + L * math.sin(a), 0), (x + 8 * math.cos(a + .11), y + 4 + 8 * math.sin(a + .11))]
        p.path(rnd(poly(pts)), lf, width=1.6)
    clusters(p, [((128, 50), 12), ((70, 42), 10)], "#ece6c4", 12, up=True)


@A("yucca", k=0.93)
def yucca(p):
    """the giant yucca: a thick grey trunk swollen at its foot, forking into a few stout arms, each crowned by a rosette of
    long glossy sword leaves; a tall spike of creamy bells above"""
    p.shadow(128, 200)
    bark, lf = "#8e8676", "#4e7a34"
    wood(p, [tube([(128, G), (126, 190), (128, 150)], 40, 22, .4, pow_=2), tube([(124, 156), (100, 124), (86, 96)], 16, 12, flat=False),
             tube([(132, 154), (156, 126), (172, 92)], 16, 12, flat=False), tube([(128, 150), (130, 110), (128, 74)], 14, 11, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(116, y), (140, y + 2)] for y in range(224, 160, -9)], shade(bark, -.3), 1.4))
    from flowerlib import blade_d
    bl = rnd(blade_d((0, 0), (0, -38), 9))
    for sh in (1, 0):
        stamps(p, bl, [(x, y + 4, -90 + k * 22.5, 1 if 2 < k < 6 else .88) for x, y in [(86, 92), (172, 88), (128, 70)] for k in range(9) if k % 2 == sh],
               shade(lf, -.12 if sh else 0), line=outline(lf), width=2.4)
    p.stroke("M128,40 L128,8", outline("#8a8a5a"), 4); p.stroke("M128,40 L128,8", "#9a9a62", 2)
    clusters(p, [((128, 34), 30)], "#f4f0dc", 14, up=True)


@A("ponytail")
def ponytail(p):
    """the ponytail palm: a great grey swollen foot like an elephant's, its water store, narrowing fast to a slender stem
    that ends in a fountain of long thin leaves falling in curls like hair"""
    p.shadow(128, 140)
    bark, lf = "#9a9282", "#5e7e3a"
    body = {"pts": [(84, G, 0), (80, 214), (90, 190), (112, 172), (124, 150), (128, 110), (129, 82), (135, 82), (136, 110), (136, 150), (146, 172),
                    (168, 190), (176, 214), (172, G, 0)], "spine": [(128, G), (128, 180), (132, 82)], "w": (60, 8)}
    wood(p, [body], bark, dark=-.2, band=0,
         marks=lambda p: (p.path("M150,180 Q176,196 176,232 L150,232 Z", shade(bark, -.2), line=False),
                          bark_lines(p, [[(96 + i * 14, 226), (100 + i * 12, 206), (110 + i * 8, 190)] for i in range(5)], shade(bark, -.3), 1.6)))
    r = random.Random(2)
    top = (132, 78)
    for layer, col in ((0, shade(lf, -.15)), (1, lf)):
        d = []
        for k in range(12):
            a = math.radians(-170 + k * 160 / 11 + r.uniform(-4, 4))
            ex, ey = top[0] + 52 * math.cos(a), top[1] + 24 * math.sin(a)
            fx, fy = ex + 18 * math.cos(a), ey + 70 + r.uniform(-10, 20) - layer * 14
            d.append("M%d,%d Q%d,%d %d,%d q%d,%d %d,%d" % (top[0], top[1], ex + 10 * math.cos(a), ey - 26, fx, fy, r.choice((-6, 6)), 6, 0, 10))
        p.stroke(" ".join(d), outline(lf), 5); p.stroke(" ".join(d), col, 2.8)


@A("alluaudia")
def alluaudia(p):
    """Alluaudia, the octopus tree of Madagascar's spiny forest: a cluster of tall thin grey stems rising from near the
    ground, barely branched, leaning and wavering like a creature's arms, set all the way up with grey spines and little
    round green leaves in pairs"""
    p.shadow(128, 150)
    bark, lf = "#a4a096", "#6a9a46"
    stems = [[(118, G), (100, 150), (86, 90), (70, 24)], [(126, G), (126, 140), (120, 70), (128, 12)], [(134, G), (150, 160), (160, 90), (182, 30)],
             [(124, G), (110, 180), (64, 130), (44, 80)], [(132, G), (160, 190), (196, 140), (214, 96)]]
    wood(p, [tube(c, 14, 7, .3) for c in stems], bark, dark=-.2)
    pl, sp = [], []
    for c in stems:
        pts = curve(c, 24)
        for i, (x, y) in enumerate(pts[3:-1]):
            sd = 1 if i % 2 else -1
            pl.append((x + sd * 7, y, sd * 80))
            sp.append("M%d,%d l%d,-3" % (x - sd * 4, y + 3, -sd * 5))
    p.stroke(" ".join(sp), "#e8e4d8", 1.6)
    leaves(p, "round", pl, lf, 9, vein=False, width=1.3)


@A("saguaro")
def saguaro(p):
    """the saguaro of the Sonoran desert: one great green column pleated in ribs studded with spine clusters, rounded at
    the top, with a few arms that bend out and turn straight up; white flowers crowning the tips"""
    p.shadow(128, 150)
    col = "#6c8c52"
    tubes = [tube([(128, G), (128, 120), (128, 22)], 40, 34, .1), tube([(110, 150), (78, 148), (70, 120), (72, 72)], 24, 24, flat=False),
             tube([(146, 124), (180, 122), (186, 96), (184, 56)], 24, 24, flat=False)]
    def ribs(p):
        bark_lines(p, [[(x, 228), (x, 30)] for x in (116, 124, 132, 140)] + [[(x, 150), (x, 76)] for x in (66, 74)] + [[(x, 124), (x, 60)] for x in (180, 188)],
                   shade(col, -.3), 1.8)
        p.raw('<path d="%s" fill="none" stroke="#f0ead0" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="0.1 9"/>' %
              " ".join("M%d,%d V%d" % (x, a, b) for x, a, b in [(120, 34, 228), (128, 30, 228), (136, 34, 228), (70, 78, 146), (184, 62, 120)]))
    wood(p, tubes, col, marks=ribs, dark=-.22)
    flowers(p, [(118, 24), (134, 22), (126, 16), (70, 64), (186, 48)], 7, "#f4f0dc", eye="#e8c040", line="#a09a7a")


@A("cardon", k=0.97)
def cardon(p):
    """the cardon, the tallest cactus on earth: a short thick trunk branching low into many massive upright ribbed
    columns, grey-green, a candelabra"""
    p.shadow(128, 200)
    col = "#6c8060"
    tubes = [tube([(128, G), (128, 200), (128, 170)], 46, 40, .1)]
    for x0, y0, x1, top, w in [(112, 196, 62, 46, 24), (118, 186, 92, 26, 26), (138, 186, 164, 22, 26), (144, 196, 194, 40, 24), (128, 180, 128, 14, 28),
                               (108, 206, 36, 86, 20), (148, 206, 222, 80, 20)]:
        tubes.append(tube([(x0, y0), ((x0 + x1) / 2, y0 - 6), (x1, y0 - 30), (x1, top)], w, w * .9, flat=False))
    def ribs(p):
        bark_lines(p, [[(x, 230), (x, 170)] for x in (118, 128, 138)] +
                   [[(x1 + dx, y0 - 32), (x1 + dx, top + 8)] for x0, y0, x1, top in [(112, 196, 62, 46), (118, 186, 92, 26), (138, 186, 164, 22),
                                                                                     (144, 196, 194, 40), (128, 180, 128, 14), (108, 206, 36, 86), (148, 206, 222, 80)] for dx in (-5, 4)],
                   shade(col, -.3), 1.8)
    wood(p, tubes, col, marks=ribs, dark=-.22)
    flowers(p, [(62, 40), (92, 20), (164, 16), (194, 34), (128, 8)], 5, "#f4f0e0", eye="#e8d070", line="#a09a7a")


def hairy(p, x, top, w, seed=0, col="#f4f2ea", lean=0):
    """a column smothered in long white silky hair: a dome-topped body whose outline is all hanging locks, wavy hairs
    streaming down it and wisps falling over its edges"""
    rng = random.Random(seed)
    r = w / 2
    L, R = [], []
    ys = list(range(G, int(top + r), -10))
    for i, y in enumerate(ys):
        s = (G - y) / (G - top)
        xx = x + lean * s
        o = rng.uniform(4, 8)
        L.append((xx - r, y - 3, 0)); L.append((xx - r - o, y + 2))
        o = rng.uniform(4, 8)
        R.append((xx + r, y - 3, 0)); R.append((xx + r + o, y + 2))
    cx = x + lean
    dome = [(cx + r * math.cos(math.radians(a)) * 1.08, top + r - r * math.sin(math.radians(a)) * 1.08 + (3 if k % 2 else 0)) for k, a in enumerate(range(160, 10, -30))]
    pts = L + dome + R[::-1]
    d = rnd(smooth(pts, t=.8))
    p.path(d, col, line="#77756a", width=2)
    p.raw('<path d="M%d,%dL%d,%d" stroke="#dfdbcf" stroke-width="%d" stroke-linecap="round"/>' % (cx + r * .5, top + r, x + r * .5, G - 6, r * .7))
    hs, ws = [], []
    for k in range(int(w / 5)):
        hx = x - r + 3 + k * 5
        for y in range(G - 36, int(top + r * .5), -26):
            s = (G - y) / (G - top)
            hs.append("M%d,%dq%d,8 %d,16q%d,8 %d,16" % (hx + lean * s, y, rng.choice((-3, 3)), rng.uniform(-1, 1), rng.choice((-3, 3)), rng.uniform(-1, 1)))
    for y in range(G - 20, int(top + r), -18):
        s = (G - y) / (G - top)
        for sd in (-1, 1):
            ex = x + lean * s + sd * (r - 2)
            ws.append("M%d,%dq%d,5 %d,%d" % (ex - sd * 4, y - 6, sd * 7, sd * rng.uniform(5, 9), rng.uniform(10, 16)))
    p.raw('<path d="%s" fill="none" stroke="#c4c0b0" stroke-width="1.2" stroke-linecap="round"/>' % "".join(hs))
    w_ = "".join(ws)
    p.raw('<path d="%s" fill="none" stroke="#9a9888" stroke-width="3.6" stroke-linecap="round"/>' % w_)
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round"/>' % (w_, col))
    p.raw('<path d="M%d,%dq%d,%d %d,0" fill="none" stroke="#d8d0a0" stroke-width="4" stroke-linecap="round"/>' % (cx - r * .6, top + 6, r * .6, -6, r * 1.2))


@A("oldman")
def oldman(p):
    """the old man cactus: slim pale columns with rounded tops, branching from the foot, their ribs hidden under long,
    white, silky hairs like an old man's beard; a few pink flowers near the top"""
    p.shadow(128, 120)
    hairy(p, 98, 108, 26, seed=2, lean=-6)
    hairy(p, 158, 80, 28, seed=3, lean=6)
    hairy(p, 126, 30, 32, seed=1)
    flowers(p, [(116, 44), (138, 50)], 6, "#f0a0b8", eye="#f8e0a0", line="#a05070")


@A("opuntia")
def opuntia(p):
    """the prickly pear: a sprawling heap of flat oval pads joined end to end, each grown from the rim of the last at its
    own angle, dotted with spine clusters; yellow flowers and red-purple fruit along the rims"""
    p.shadow(128, 220)
    col = "#6a9a46"
    pads = [(128, 200, 28, 36, 0, 0), (82, 166, 24, 32, -30, -.08), (176, 164, 24, 32, 28, -.08), (128, 136, 24, 34, 4, 0), (52, 116, 20, 28, -40, -.04),
            (100, 102, 20, 28, -18, .04), (156, 98, 20, 28, 20, .04), (204, 116, 20, 28, 40, -.04), (128, 70, 18, 26, 6, .06)]
    for x, y, rx, ry, rot, k in pads:
        c = shade(col, k)
        d = rnd(cloud_d(loop(ell_pts(x, y, rx, ry, 10, rot=rot), 12, 0), .25))
        p.path(d, c)
        with p.clip(d):
            oval(p, x + rx * .35, y + ry * .35, rx * .9, ry * .9, shade(c, -.18), rot=rot, line=False)
        pts = [(x + u * rx * .55 * math.cos(math.radians(rot)) - v * ry * .5 * math.sin(math.radians(rot)),
                y + u * rx * .55 * math.sin(math.radians(rot)) + v * ry * .5 * math.cos(math.radians(rot))) for u in (-1, 0, 1) for v in (-1, 0, 1) if (u + v) % 2 == 0]
        dots(p, pts, 1.6, "#f0e8b0")
    for x, y in [(118, 44), (40, 90), (214, 88), (166, 72)]:
        p.shape([(x - 5, y + 10), (x - 6, y), (x, y - 4), (x + 6, y), (x + 5, y + 10)], "#a82a5a", width=2)
    flowers(p, [(140, 46), (92, 76), (196, 140)], 8, "#f0c830", eye="#c89020", line="#a07a10")


# ---- shrubs and bushes ---------------------------------------------------------------------------------------------------
def stems(p, bark, base, tops, w=8, w1=4):
    """many stems fanning up from a stool at the ground"""
    return wood(p, [tube([(base + (i - len(tops) / 2) * 5, G), ((base + tx) / 2, (G + ty) / 2 + 10), (tx, ty)], w, w1, .3, n=4) for i, (tx, ty) in enumerate(tops)], bark)


@A("box")
def box(p):
    """box, clipped: a slow evergreen of tiny glossy leaves, shorn since the Romans into balls, cones and the low hedges of
    formal gardens -- here a clipped ball and a cone"""
    p.shadow(128, 220)
    lf = "#3a6a2a"
    _, rim = crown(p, [(150, 230), (150, 210)] and ell_pts(160, 168, 62, 58, 14), lf, n=40, seed=39, round_=.45, light=.26, clumps=[],
                   lights=[(136, 140, 26, 20)])
    dots(p, inside(rim, 40, seed=2, gap=11, shrink=.9), 1.6, shade(lf, -.25))
    _, rim2 = crown(p, [(66, 40), (94, 140), (106, 226), (66, 230), (26, 226), (38, 140)], shade(lf, .04), n=30, seed=40, round_=.45, light=.26,
                    clumps=[], lights=[(56, 120, 10, 40)])
    dots(p, inside(rim2, 22, seed=3, gap=11, shrink=.9), 1.6, shade(lf, -.25))


@A("tea")
def tea(p):
    """tea: the Camellia kept as a waist-high bush, its top shorn flat into a 'plucking table' of glossy dark leaves,
    the fresh pale shoots (two leaves and a bud) standing on it; a few white flowers"""
    p.shadow(128, 236)
    bark, lf = "#6e6450", "#2e5a22"
    stems(p, bark, 128, [(70, 150), (100, 140), (128, 140), (156, 140), (186, 150)], 9, 5)
    _, rim = crown(p, [(14, 120), (40, 98), (128, 92), (216, 98), (242, 120), (236, 170), (200, 188), (128, 184), (56, 188), (20, 170)], lf, n=30,
                   seed=41, round_=.55, light=.22, clumps=[(70, 150, 40), (128, 140, 44), (190, 150, 40)], off=(0, 8), lights=[(128, 104, 100, 6)])
    leaves(p, "lance", [(x, 100, a) for x in range(34, 226, 16) for a in ((-14,) if x % 32 else (14,))], "#8ab84a", 13, width=1.3, vein=False)
    flowers(p, [(66, 140), (150, 156), (204, 128)], 7, "#f8f6ec", eye="#e8c040", line="#9a9a88")


@A("cotton")
def cotton(p):
    """cotton: a waist-high bushy herb of many thin reddish stems and broad, rounded leaves of three to five lobes; a creamy
    flower with a red eye; and the bolls split into dry brown stars, each with white locks of fluff bursting out"""
    p.shadow(128, 190)
    bark, lf = "#8a4a36", "#4a7a30"
    rng = random.Random(6)
    tips = [(54, 120), (76, 84), (104, 58), (128, 46), (154, 58), (182, 82), (204, 118), (90, 128), (166, 126)]
    sd, ld, pl = [], [], []
    for i, (x, y) in enumerate(tips):
        bx = 128 + (i - 4) * 2
        c = (bx + (x - bx) * .25, G - (G - y) * .55)
        sd.append("M%d,%dQ%d,%d %d,%d" % (bx, G, c[0], c[1], x, y))
        for u in (.45, .7, .92):
            px = (1 - u) ** 2 * bx + 2 * u * (1 - u) * c[0] + u * u * x
            py = (1 - u) ** 2 * G + 2 * u * (1 - u) * c[1] + u * u * y
            s_ = 1 if (i + int(u * 10)) % 2 else -1
            ex, ey = px + s_ * 10, py - 6
            ld.append("M%d,%dL%d,%d" % (px, py, ex, ey))
            pl.append((ex, ey, s_ * rng.uniform(35, 75)))
    d = "".join(sd)
    p.stroke(d, outline(bark), 5); p.stroke(d, bark, 2.6)
    p.stroke("".join(ld), bark, 1.6)
    rng.shuffle(pl)
    leaves(p, "grape", pl[::2], shade(lf, -.1), 34)
    leaves(p, "grape", pl[1::2], lf, 34)
    husk = rnd(smooth([(0, -12, 0), (4, -4), (12, -4, 0), (5, 2), (8, 10, 0), (0, 5), (-8, 10, 0), (-5, 2), (-12, -4, 0), (-4, -4)], t=.4))
    bolls = [tips[k] for k in (0, 1, 3, 5, 6, 7, 8)] + [(110, 96), (150, 100), (128, 140)]
    stamps(p, husk, [(x, y + 4) for x, y in bolls], "#7a5030", line=outline("#7a5030"), width=1.6)
    fl = rnd(cloud_d(loop(ell_pts(0, 0, 11, 9, 8), 7, 0), .9))
    stamps(p, fl, [(x, y - 3) for x, y in bolls], "#fbfaf4", line="#a8a49a", width=1.8)
    p.stroke("".join("M%d,%dl%d,%d" % (x - 3, y - 6, 3, 5) for x, y in bolls), "#d0ccc0", 1.4)
    flowers(p, [(154, 58), (104, 58)][:1], 9, "#f2e6a6", eye="#c03040", line="#a8985a")


@A("hydrangea")
def hydrangea(p):
    """the hydrangea: a rounded shrub of many cane-like stems, big broad toothed leaves in pairs, and through the summer
    great round mopheads of blue flowers"""
    p.shadow(128, 220)
    bark, lf = "#8a7c64", "#4f7c38"
    masses(p, [(128, 150, 100, 68)], lf, seed=43, fringe=("oval", None, 24, 1), clumps=False)
    for i, (x, y, r) in enumerate([(70, 140, 24), (186, 136, 24), (128, 112, 28), (100, 170, 22), (160, 170, 22), (128, 150, 18)]):
        c = ["#7f98dc", "#8a88d8", "#6e90d8"][i % 3]
        rim = loop(ell_pts(x, y, r, r * .9, 10), 13, i)
        crown(p, None, c, rim=rim, round_=.9, off=(3, 4), lights=[(x - r * .3, y - r * .35, r * .4, r * .3)], clumps=[])
        flowers(p, inside(rim, 6, seed=i, gap=9, shrink=.8), 4.5, shade(c, .3), line=shade(c, -.3), width=1)


@A("rhododendron", k=0.93)
def rhododendron(p):
    """the rhododendron: a big evergreen shrub of crooked spreading stems, long leathery dark leaves gathered in whorls,
    and in May domed trusses of purple-pink funnel flowers at every tip"""
    p.shadow(128, 230)
    bark, lf = "#7a6a5a", "#2f5428"
    stems(p, bark, 128, [(60, 150), (100, 120), (128, 110), (160, 120), (196, 150)], 9, 5)
    masses(p, [(70, 140, 56, 50, -.04), (186, 140, 56, 50, -.04), (128, 108, 66, 56), (128, 170, 90, 40)], lf, seed=45, clumps=False,
           fringe=("lance", None, 24, 2), light=.24)
    tr = [(62, 116), (128, 70), (194, 110), (96, 150), (166, 150), (128, 128), (40, 160), (216, 162)]
    rims = masses(p, [(x, y, 18, 15) for x, y in tr], "#b46cc0", seed=3, round_=.95, clumps=False, flat=True)
    flowers(p, [q for i, rim in enumerate(rims) for q in inside(rim, 4, seed=i, gap=8, shrink=.75)], 5, "#d090d8", eye="#7a2a80", line="#7a3a88", width=1)


@A("lilac")
def lilac(p):
    """the lilac in May: a big suckering shrub of many grey stems, heart-shaped leaves in pairs, and dense upright cone-
    shaped panicles of sweet-scented mauve flowers"""
    p.shadow(128, 220)
    bark, lf = "#7a766a", "#3e7a2e"
    stems(p, bark, 128, [(70, 140), (100, 110), (128, 100), (158, 110), (188, 140)], 9, 5)
    masses(p, [(76, 132, 52, 46, -.04), (180, 130, 52, 46, -.04), (128, 108, 58, 50), (128, 170, 84, 36)], lf, seed=47, clumps=False,
           fringe=("heart", None, 20, 2))
    clusters(p, [((x, y), 34) for x, y in [(70, 116), (104, 90), (140, 76), (176, 102), (204, 132), (52, 150), (120, 128), (160, 140)]], "#a880d0",
             18, up=True, dark=-.2, eye="#e8d8f0")


@A("hibiscus")
def hibiscus(p):
    """the Chinese hibiscus: a big evergreen shrub dense with glossy dark toothed leaves, and all through the warm months
    great red trumpet flowers, five broad petals round a long column of stamens"""
    p.shadow(128, 220)
    bark, lf = "#6e6a56", "#3a6a2a"
    stems(p, bark, 128, [(80, 150), (110, 120), (146, 120), (176, 150)], 8, 5)
    masses(p, [(76, 132, 52, 50, -.04), (180, 128, 52, 50, -.04), (128, 104, 60, 54), (128, 168, 84, 38)], lf, seed=49, clumps=False,
           fringe=("oval", None, 20, 2))
    for x, y, s in [(84, 112, 1), (166, 96, 1.1), (122, 150, 1), (190, 156, .9), (118, 70, .9)]:
        pid = __import__("treelib")._ref(p, rnd(cloud_d(ell_pts(0, 0, 14, 14, 5, a0=-1.57), 1.0)))
        p.raw('<use href="#%s" transform="translate(%d %d) scale(%s)" fill="#d8202a" stroke="#6a0a10" stroke-width="2"/>' % (pid, x, y, f(s)))
        dots(p, [(x, y)], 4 * s, "#8a0a1a")
        p.stroke("M%d,%d l%d,%d" % (x, y, 12 * s, -10 * s), "#f0d040", 2.4)
        dots(p, [(x + 12 * s, y - 10 * s)], 2.4, "#f8e070")


@A("oleander")
def oleander(p):
    """the oleander: a big evergreen shrub of many upright stems from the ground, arching out with age; long narrow
    leathery leaves in threes; clusters of pink five-petalled flowers at the tips all summer"""
    p.shadow(128, 210)
    bark, lf = "#6a6a58", "#3f6a32"
    stems(p, bark, 128, [(60, 120), (84, 80), (112, 60), (144, 60), (172, 80), (196, 120)], 8, 4)
    rims = masses(p, [(70, 116, 40, 44, -.04), (186, 116, 40, 44, -.04), (100, 80, 40, 46), (156, 80, 40, 46), (128, 150, 76, 46)], lf, seed=51,
                  clumps=False, fringe=("lance", None, 24, 2))
    for i, (x, y) in enumerate([(70, 84), (100, 44), (156, 44), (188, 84), (128, 110), (92, 136), (166, 136)]):
        flowers(p, [(x + dx, y + dy) for dx, dy in ((-7, 0), (7, -2), (0, -8), (0, 6), (10, 8), (-9, 9))], 7, "#e8709a", eye="#fbe0ea", line="#9a3a5a")


@A("bougainvillea")
def bougainvillea(p):
    """bougainvillea: a thorny scrambling shrub climbing a wall and spilling over it, soft green heart-shaped leaves
    almost hidden under masses of papery magenta bracts"""
    p.shadow(128, 230)
    bark, lf = "#6a5e4a", "#4a7a30"
    p.path("M96,120 L240,120 L240,232 L96,232 Z", "#e8d8b8", width=2.5)
    p.path("M92,112 L244,112 L244,124 L92,124 Z", "#d4c4a0", width=2.5)
    p.stroke("M96,150 H240 M96,180 H240 M96,210 H240 M140,124 V150 M200,124 V150 M120,150 V180 M176,150 V180 M224,150 V180 M150,180 V210 M210,180 V210",
             "#c8b490", 1.6)
    wood(p, [tube([(100, G), (104, 180), (120, 130), (150, 96), (190, 84)], 12, 5, .4), tube([(110, 180), (76, 150), (50, 140)], 7, 3, flat=False)], bark)
    rims = masses(p, [(150, 100, 46, 20, -.04), (214, 104, 34, 18, -.04), (84, 110, 40, 34), (50, 160, 30, 30), (128, 136, 26, 22), (196, 140, 22, 30),
                      (226, 160, 16, 30), (168, 128, 18, 18)], "#c8247e", seed=53, clumps=False, light=.3, dark=-.2)
    leaves(p, "heart", [(64, 124, -40), (118, 96, 10), (170, 76, 20), (96, 172, -150), (204, 108, 60), (150, 150, 140)], lf, 13, vein=False, width=1.3)
    flowers(p, [q for i, rim in enumerate(rims) for q in inside(rim, 3, seed=i, gap=12)], 5, "#e858a8", eye="#f8f0d8", line="#8a1050", width=1)


@A("elder", k=0.91)
def elder(p):
    """the elder: the village hedge shrub of Europe, a big shrub of arching corky stems, leaves of five to seven leaflets,
    and in June flat creamy plates of tiny flowers held all over it"""
    p.shadow(128, 220)
    bark, lf = "#8a8068", "#3e7230"
    stems(p, bark, 128, [(60, 120), (96, 90), (128, 80), (160, 90), (196, 120)], 9, 4)
    blobs = [(70, 120, 48, 42, -.04), (186, 118, 48, 42, -.04), (128, 96, 56, 48), (128, 158, 80, 40)]
    for i, (x, y, rx, ry, *_) in enumerate(blobs[:3]):
        rim_compound(p, loop(ell_pts(x, y, rx, ry, 10), 9, i), shade(lf, -.1), L=30, every=2, n=3, w=10, seed=i, skip_below=y + ry * .3, kind="point")
    masses(p, blobs, lf, seed=55, clumps=False)
    for x, y in [(64, 100), (104, 70), (150, 66), (192, 96), (120, 120), (90, 150), (170, 140)]:
        p.path(rnd(cloud_d(loop(ell_pts(x, y, 17, 8, 8), 9, x), .8)), "#f4eed2", line="#9a9470", width=1.8)
        dots(p, [(x + dx, y + dy) for dx in (-10, -5, 0, 5, 10) for dy in (-3, 2) if abs(dx) + abs(dy) * 2 < 13], 1.6, "#e0d8a0")


@A("hazel")
def hazel(p):
    """the hazel: a many-stemmed shrub of straight smooth grey-brown poles from a broad stool, round soft-toothed leaves,
    and the nuts in pairs and threes, each in a frilled green husk"""
    p.shadow(128, 220)
    bark, lf = "#7a6a58", "#4f8034"
    stems(p, bark, 128, [(40, 110), (66, 80), (96, 56), (128, 46), (160, 56), (190, 80), (216, 110)], 8, 3)
    masses(p, [(56, 110, 38, 36, -.04), (200, 110, 38, 36, -.04), (94, 76, 40, 36, -.02), (162, 76, 40, 36, -.02), (128, 56, 36, 30), (128, 120, 66, 40)],
           lf, seed=57, clumps=False, fringe=("round", None, 18, 2))
    nuts = [(x + dx, y) for x, y in [(70, 120), (120, 84), (170, 110), (200, 82), (100, 140)] for dx in (-5, 5)]
    dots(p, [(x, y + 2) for x, y in nuts], 5, "#b08850", line=outline("#b08850"), width=1)
    stamps(p, rnd(teeth_d(loop(ell_pts(0, -4, 6, 4, 8), 6, 1), 2.5)), nuts, "#8ab050", line=outline("#8ab050"), width=1.6)


@A("grape")
def grape(p):
    """the grapevine as grown in a vineyard: a gnarled trunk of shaggy peeling bark trained up a post to the wire and along
    it as a T; green canes rising from the arms, each big round-lobed leaf on its stalk, the canopy overlapping; bunches of
    dark purple grapes hanging under the arms"""
    p.shadow(128, 220)
    bark, lf, cane, post = "#6a5440", "#5e8e34", "#7a8a3a", "#a08458"
    p.path("M20,234 L20,58 L27,58 L27,234 Z", post, width=2); p.path("M229,234 L229,58 L236,58 L236,234 Z", post, width=2)
    p.stroke("M23,108 L233,108 M23,70 L233,70", "#5a5a5a", 1.4)
    wood(p, [tube([(132, G), (122, 196), (134, 150), (128, 112)], 14, 10, .45),
             tube([(130, 112), (90, 104), (40, 108)], 9, 5, flat=False), tube([(126, 112), (170, 104), (218, 108)], 9, 5, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(128, 226), (126, 200), (132, 180)], [(134, 220), (130, 196)], [(128, 170), (132, 140)]], shade(bark, .22), 1.6))
    rng = random.Random(3)
    canes, stalks, pl = [], [], []
    for i, x in enumerate((52, 84, 112, 146, 176, 206)):
        top = (x + rng.uniform(-10, 10), 34 + rng.uniform(0, 8))
        canes.append("M%d,106Q%d,70 %d,%d" % (x, x - 4, top[0], top[1]))
        for j, y in enumerate(range(96, 36, -16)):
            sd = 1 if (i + j) % 2 else -1
            u = (106 - y) / (106 - top[1])
            cx = x + (top[0] - x) * u
            bx, by = cx + sd * 9, y - 3
            stalks.append("M%d,%dL%d,%d" % (cx, y, bx, by))
            pl.append((bx, by, sd * rng.uniform(40, 70)))
        pl.append((top[0], top[1] + 2, rng.uniform(-15, 15)))
    d = "".join(canes)
    p.stroke(d, outline(cane), 4.6); p.stroke(d, cane, 2.4)
    p.stroke("".join(stalks), cane, 1.8)
    pl = [q for q in pl if 22 < q[0] < 234]
    leaves(p, "grape", pl[::2], shade(lf, -.1), 30)
    leaves(p, "grape", pl[1::2], lf, 30)
    p.stroke("M52,106q-8,8 -2,14q4,4 0,8 M206,106q8,8 2,14q-4,4 0,8", cane, 1.4)
    for x, y in [(70, 116), (104, 114), (158, 114), (192, 116)]:
        pts = [(x + (i - (n - 1) / 2) * 8.5, y + 6 + r_ * 7.5) for r_, n in enumerate((4, 4, 3, 3, 2, 1)) for i in range(n)]
        p.stroke("M%d,%d l0,-8" % (x, y + 2), "#6a5440", 2.4)
        balls(p, pts, 5, "#4a2a5a", width=1.6, gloss=.4)


@A("kiwi", k=.92)
def kiwi(p):
    """the kiwi vine grown on a T-frame: a twisting woody stem, bristly red-brown canes trained along wires, a roof of big
    round leaves, and clusters of brown fuzzy egg-shaped fruit hanging beneath"""
    p.shadow(128, 230)
    bark, lf = "#6a4a36", "#3e6e28"
    p.path("M38,100 L218,100 L218,108 L38,108 Z", "#a88a5a", width=2)
    p.path("M38,108 L44,108 L44,232 L38,232 Z", "#a88a5a", width=2)
    p.path("M212,108 L218,108 L218,232 L212,232 Z", "#a88a5a", width=2)
    wood(p, [tube([(128, G), (122, 190), (134, 140), (128, 100)], 14, 9, .4), tube([(128, 104), (90, 98), (30, 92)], 8, 4, flat=False),
             tube([(128, 104), (170, 98), (230, 92)], 8, 4, flat=False)], bark)
    masses(p, [(60, 82, 50, 30, -.06), (196, 82, 50, 30, -.06), (128, 70, 56, 34), (80, 98, 40, 18), (176, 98, 40, 18)], lf, seed=59, clumps=False,
           fringe=("heart", None, 24, 2))
    pts = [(60, 120), (72, 128), (92, 118), (150, 122), (164, 116), (176, 128), (196, 118), (110, 126)]
    p.stroke(" ".join("M%d,%d l0,-12" % (x, y - 6) for x, y in pts), "#5a4030", 1.4)
    stamp(p, smooth([(0, -8), (6, -4), (6, 5), (0, 9), (-6, 5), (-6, -4)]), pts, "#8a6a3e", line=outline("#8a6a3e"), width=1.8)
    dots(p, [(x + dx, y + dy) for x, y in pts for dx, dy in ((-2, -2), (2, 1), (-1, 4))], .8, "#c8a878")


# ---- fruit plants that are not trees -------------------------------------------------------------------------------------
def paddle(p, b, c, e, w, col, tears=(), side=1, n=14):
    """a long oblong banana leaf: its midrib a quadratic curve b -> e (control c), w wide on each side, rounded at the end;
    tears [(u, side)]: slits cut in to the midrib"""
    P, N = [], []
    for i in range(n + 1):
        u = i / n
        x = (1 - u) ** 2 * b[0] + 2 * u * (1 - u) * c[0] + u * u * e[0]
        y = (1 - u) ** 2 * b[1] + 2 * u * (1 - u) * c[1] + u * u * e[1]
        dx = 2 * (1 - u) * (c[0] - b[0]) + 2 * u * (e[0] - c[0]); dy = 2 * (1 - u) * (c[1] - b[1]) + 2 * u * (e[1] - c[1])
        L = math.hypot(dx, dy) or 1
        P.append((x, y)); N.append((-dy / L, dx / L))
    def side_pts(sd):
        out = []
        for i in range(1, n + 1):
            u = i / n
            k = w * min(1, u / .16) ** .7 * (min(1, (1 - u) / .14) ** .5 if u > .86 else 1)
            (x, y), (nx, ny) = P[i], N[i]
            if any(abs(u - tu) < .02 and ts == sd for tu, ts in tears):
                out += [(x + nx * sd * k, y + ny * sd * k, 0), (x + nx * sd * k * .12, y + ny * sd * k * .12, 0), (x + nx * sd * k + 4 * (P[i][0] - P[i - 1][0]) / 6, y + ny * sd * k + 4 * (P[i][1] - P[i - 1][1]) / 6, 0)]
            else: out.append((x + nx * sd * k, y + ny * sd * k))
        return out
    pts = [(b[0], b[1], 0)] + side_pts(1) + [(e[0] + (e[0] - P[-2][0]) * .4, e[1] + (e[1] - P[-2][1]) * .4)] + side_pts(-1)[::-1]
    p.path(rnd(smooth(pts, t=.6)), col, width=2.2)
    vs = "".join("M%d,%dl%d,%d" % (P[i][0] + N[i][0] * sd * 3, P[i][1] + N[i][1] * sd * 3, (N[i][0] * sd * .8 + (P[i + 1][0] - P[i][0]) * .12) * w,
                                     (N[i][1] * sd * .8 + (P[i + 1][1] - P[i][1]) * .12) * w) for i in range(3, n - 1, 2) for sd in (1, -1))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.1"/>' % (vs, shade(col, -.16)))
    p.raw('<path d="M%d,%dQ%d,%d %d,%d" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % (b + c + e + (mix(col, "#f4f0c8", .55),)))


@A("banana")
def banana(p):
    """the banana: no tree but a giant herb -- a soft green stem of tightly rolled leaf sheaths, blotched brown; a crown of
    huge oblong paddle leaves arching out and drooping, some torn into strips by the wind; a hanging bunch of green
    bananas ending in a purple bell"""
    p.shadow(128, 160)
    stem, lf = "#8a9a50", "#5f9a34"
    wood(p, [tube([(126, G), (126, 170), (128, 120)], 30, 22, .3)], stem,
         marks=lambda p: (bark_lines(p, [[(118, y), (130, y - 10)] for y in range(220, 120, -16)], shade(stem, -.25), 1.6),
                          oval(p, 120, 200, 4, 7, "#6a5030", line=False), oval(p, 134, 166, 3, 6, "#6a5030", line=False)))
    b = (128, 122)
    for i, (c, e, w, tears) in enumerate([((70, 40), (14, 118), 15, [(.6, -1), (.78, -1)]), ((186, 40), (244, 112), 15, [(.5, 1), (.7, 1)]),
                                          ((96, 30), (40, 30), 14, [(.66, 1)]), ((166, 24), (214, 40), 14, []),
                                          ((70, 110), (24, 186), 14, [(.55, 1)]), ((120, 40), (122, 10), 12, [])]):
        col = shade(lf, -.14) if i < 2 else lf if i % 2 else shade(lf, .06)
        paddle(p, b, c, e, w, col, tears)
    # the bunch: a stalk hanging from the crown, hands of fingers curving up, the purple bell at its end
    p.stroke("M136,124 q22,16 22,66", outline("#7a8a40"), 6); p.stroke("M136,124 q22,16 22,66", "#7a8a40", 3.5)
    d = " ".join("M%d,%d q%d,%d %d,%d" % (156 + k * 1.5 + sd * 2, 140 + k * 11, sd * 6, 2, sd * 14, -10) for k in range(4) for sd in (-1, 1))
    p.stroke(d, outline("#b8b840"), 8); p.stroke(d, "#c8c444", 5)
    p.shape([(152, 186), (164, 184), (168, 200), (158, 212, 0), (150, 200)], "#7a2a4a", width=2)


def papaya_d(s, k=7):
    """a papaya leaf pointing up from the origin (its stalk end): k deep palmate lobes from a centre, each lobe cut again
    into side points. Returns the outline and the veins."""
    cx, cy = 0, -s * .3
    pts, vs = [(0, 0, 0)], []
    span = 122
    for i in range(k):
        a = -90 - span + 2 * span * (i + .5) / k
        L = s * (.72 - .26 * abs(2 * (i + .5) / k - 1) ** 1.4)
        def at(r, da): return (cx + r * math.cos(math.radians(a + da)), cy + r * math.sin(math.radians(a + da)))
        an = -90 - span + 2 * span * i / k
        if i: pts.append((cx + s * .16 * math.cos(math.radians(an)), cy + s * .16 * math.sin(math.radians(an)), 0))
        pts += [at(L * .4, -15), at(L * .64, -21), at(L * .66, -7, ) + (0,), at(L, 0), at(L * .66, 7) + (0,), at(L * .64, 21), at(L * .4, 15)]
        vs.append("M%d,%dL%d,%d" % ((cx, cy) + at(L * .9, 0)))
    pts.append((0, 0, 0))
    return rnd(smooth(pts, t=.5)), "".join(vs)


@A("papaya")
def papaya(p):
    """the papaya: a fast, short-lived tree-like herb -- one soft unbranched grey-green stem marked with the scars of
    fallen leaves, an umbrella of huge deeply cut palmate leaves on long arching stalks at the top, the lower ones
    drooping, and the fruit crowded round the stem below them"""
    p.shadow(128, 120)
    bark, lf, st = "#8a8a6c", "#4e8a30", "#9ab058"
    wood(p, [tube([(128, G), (128, 160), (128, 106)], 22, 16, .4)], bark,
         marks=lambda p: bark_lines(p, [[(122, y), (128, y + 3), (134, y)] for y in range(222, 110, -10)], shade(bark, -.3), 1.4))
    top = (128, 108)
    bd, vd = papaya_d(62)
    spec = [(-178, 54, 15, -100), (2, 54, -15, 100), (-150, 56, 30, -68), (-30, 56, -30, 68), (-118, 46, 30, -30), (-62, 46, -30, 30),
            (-90, 34, 0, 0), (160, 44, 0, -128), (20, 44, 0, 128)]
    ds, pl = [], []
    for a, L, bow, ang in spec:
        r = math.radians(a)
        ex, ey = top[0] + L * math.cos(r), top[1] + L * math.sin(r)
        ds.append("M%d,%dQ%d,%d %d,%d" % (top[0], top[1], (top[0] + ex) / 2 + bow * .3 * -math.sin(r), (top[1] + ey) / 2 - abs(bow) * .6, ex, ey))
        pl.append((ex, ey, ang))
    d = "".join(ds)
    p.stroke(d, outline(st), 5); p.stroke(d, st, 2.8)
    for grp, c in ((pl[7:], shade(lf, -.16)), (pl[:2], shade(lf, -.1)), (pl[2:7], lf)):
        stamps(p, bd, grp, c, line=outline(lf), width=2)
        stamps(p, vd, grp, "none", extra=' stroke="%s" stroke-width="1.4"' % shade(c, -.28))
    for x, y in [(116, 122), (140, 122), (128, 132), (112, 142), (144, 140)]:
        p.path(smooth([(x - 7, y - 10), (x + 7, y - 10), (x + 9, y + 6), (x, y + 14), (x - 9, y + 6)]), "#c8b030" if x % 3 else "#8aa040", width=2)


@A("bamboo")
def bamboo(p):
    """bamboo: a grove of tall hollow green canes, jointed at ringed nodes, rising straight and arching over at the top;
    sprays of narrow pointed leaves from the nodes"""
    p.shadow(128, 200)
    col, lf = "#7a9a3a", "#5a8a34"
    canes = [[(84, G), (80, 120), (62, 44)], [(104, G), (104, 110), (100, 36)], [(124, G), (128, 120), (144, 40)], [(146, G), (154, 120), (186, 50)],
             [(166, G), (176, 140), (208, 80)], [(94, G), (88, 150), (46, 86)]]
    def nodes(p):
        bark_lines(p, [[q[0], q[2]] for c in canes for q in rings(c, 12, 22, tilt=0)], shade(col, -.35), 2)
        bark_lines(p, [[q[0], q[2]] for c in canes for q in rings(c, 12, 22, tilt=-2.5)], shade(col, .3), 1.4)
    wood(p, [tube(c, 13, 9, 0) for c in canes], col, marks=nodes, dark=-.25)
    pl = []
    r = random.Random(2)
    for c in canes:
        for x, y in curve(c, 7)[3:]:
            sd = r.choice((-1, 1))
            pl += [(x, y, sd * (60 + r.uniform(0, 30))), (x, y, sd * (100 + r.uniform(0, 30))), (x, y, sd * (130 + r.uniform(0, 20)))]
    leaves(p, "lance", pl, lf, 24, width=1.4, vein=False)


# ---- the extinct trees of the coal forests ---------------------------------------------------------------------------------
@A("lepidodendron", k=.9)
def lepidodendron(p):
    """the scale tree (Lepidodendron, Carboniferous, ~300 million years ago), a giant clubmoss: a tall straight trunk
    patterned all over with diamond-shaped leaf scars, forking at the top again and again into a crown of branches
    ending in tufts of grassy leaves, with cones at their tips"""
    p.shadow(128, 140)
    bark, lf = "#7c7a5c", "#72a040"
    tubes = [tube([(128, G), (128, 150), (128, 92)], 30, 22, .5)]
    tips = []
    def fork(x, y, a, L, w, d):
        if d == 0:
            tips.append((x, y)); return
        for sd in (-1, 1):
            b = math.radians(a + sd * 34)
            ex, ey = x + L * math.sin(b), y - L * math.cos(b)
            tubes.append(tube([(x, y), (ex, ey)], w, w * .7, flat=False, n=3))
            fork(ex, ey, a + sd * 22, L * .8, w * .7, d - 1)
    fork(128, 100, 0, 36, 20, 3)
    def scars(p):
        d = " ".join("M%d,232 L%d,90" % (x, x + 60) for x in range(40, 160, 9)) + " " + " ".join("M%d,232 L%d,90" % (x, x - 60) for x in range(96, 220, 9))
        p.stroke(d, shade(bark, -.3), 1.4)
    wood(p, tubes, bark, marks=scars)
    for i, (x, y) in enumerate(tips):
        pts = [(x, y + 6, 0)]
        for k in range(15):
            a = math.radians(-196 + k * 15.7)
            L = 36 if k % 2 else 26
            pts += [(x + L * math.cos(a), y + L * math.sin(a), 0), (x + 9 * math.cos(a + .14), y + 9 * math.sin(a + .14))]
        p.path(rnd(poly(pts)), shade(lf, -.08 * (i % 2)), width=2)
    for x, y in tips[1::2]:
        oval(p, x + 2, y - 30, 4.5, 10, "#8a7a4a", width=1.6)


@A("calamites")
def calamites(p):
    """Calamites (Carboniferous coal swamps, ~300 million years ago), a giant horsetail: a straight hollow trunk ribbed
    lengthwise and jointed at regular nodes, with whorls of branches and of needle-like leaves at every joint, like an
    enormous Equisetum"""
    p.shadow(128, 140)
    bark, lf = "#6e6a48", "#4e7a34"
    main = [(128, G), (128, 120), (128, 18)]
    br = []
    for y, L in [(60, 34), (90, 46), (120, 54), (150, 52)]:
        for sd in (-1, 1):
            br.append([(128, y), (128 + sd * L * .5, y - 8), (128 + sd * L, y - 30)])
    def joints(p):
        bark_lines(p, rings(main, 18, 16, tilt=0) + [q for c in br for q in rings(c, 7, 9, tilt=0)], shade(bark, -.4), 2)
        p.stroke(" ".join("M%d,232 L%d,20" % (x, x) for x in (122, 128, 134)), shade(bark, -.25), 1.2)
    wood(p, [tube(main, 22, 8, .4)] + [tube(c, 7, 3, flat=False) for c in br], bark, marks=joints)
    d = []
    for c in br + [main]:
        pts = curve(c, 12 if c is main else 6)[2:]
        for x, y in pts[::1 if c is main else 1]:
            if c is main and y > 170: continue
            for k in range(-3, 4):
                a = math.radians(k * 24)
                L = 20 if c is not main else 24
                d.append("M%d,%d l%d,%d" % (x, y, L * math.sin(a) * 1.0, L * math.cos(a) * .35 - 3))
    stroke2(p, " ".join(d), lf, 1.8, k=1)
