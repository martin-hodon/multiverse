"""mm_farm_0.py -- farm and craft equipment (objects/farm-craft/...), a fishing reel (objects/sports/...) and old
horse-drawn, carried and pedalled vehicles (vehicles/historical/...).

Old and new are told apart by material and shape: the wooden hook ard vs the iron mouldboard plough on a wheel; the
hand sickle vs the long-snathed scythe; the straw skep vs the painted box hive; the distaff and drop spindle vs the
treadle spinning wheel; the warp-weighted loom (clay weights) vs the treadle floor loom. Materials: forged iron dark
with a worn light edge, wood warm with grain lines, wicker and straw as short strokes, leather brown with stitching.
Vehicles in side view facing right; carriages show their pole or shafts, the two-wheelers (gig, hansom) their horse.
Parts from farmlib.py (beams, spoked wheels, rope, straw, ox, elephant, dog) and the older libs."""
import math, random, re
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import placed, capsule_d, vessel, rim_ellipse, lathe_d, flame
from householdlib import rod, eo, dashed, hatch, weave, speckle, seg, quad_pt, quad_cell
from furniturelib import grain
from toolslib import union, band, metal, forged, wood_handle, ferrule, tool_shadow, STEEL, STEEL_D, CHROME, HICKORY, ASH, WHITE
from vehiclelib import (wheel, bike_wheel, horse, figure, arm, glass, window_row, lamp, compact, rrect_d, circles_d,
                        track_bed, rail, rail_wheel, stamp, GLASS, TYRE, RIM)
from farmlib import (OAK, WOOD_L, WOOD_D, IRON, IRON_L, STRAW, HAY, LEATHER, ROPE, CLAY, STONE, CANVAS, WATER, GOLD,
                     beam, beam_d, planks, spoked, disc_wheel, rope, straw, water, ox, elephant, dog, bee, ring_d, eo_path)

G = GROUND
FC, VH = "objects/farm-craft/", "vehicles/historical/"


def A(id_, title, three_d="-", word="-", note="", group=FC):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    full = group + id_
    def wrap(fn):
        def draw(p):
            fn(p)
            compact(p)
            p.out = [_D.sub(lambda m: 'd="%s"' % _NUM.sub(_rnd, m.group(1)), e) for e in p.out]
            p.defs = [_D.sub(lambda m: 'd="%s"' % _NUM.sub(_rnd, m.group(1)), e) for e in p.defs]
        return asset(full, title, **meta)(draw)
    return wrap


_D = re.compile(r'd="([^"]*)"')
_NUM = re.compile(r"-?\d*\.\d+")


def _rnd(m):
    """path numbers: whole pixels, one decimal below 10 (small radii, bees, rivets keep their shape)"""
    v = float(m.group(0))
    return f(round(v)) if abs(v) >= 10 else f(round(v, 1))


def V(id_, title, three_d="-", word="-", note=""):
    return A(id_, title, three_d, word, note, group=VH)


def P(pts):
    return poly(pts, closed=False)


# ======================================================================================================================
# field: ploughs, harrow, yoke, reaping and threshing
# ======================================================================================================================
@A("plough", "Plough", "items/tools/plough", "plough", "iron mouldboard plough: a beam on a land wheel, coulter, share and a curved mouldboard, two handles")
def plough(p):
    p.raw('<g transform="translate(128 232) scale(.96) translate(-128 -232)">')
    p.shadow(132, 224)
    wood = OAK
    # the land wheel on its stand under the beam's front
    spoked(p, 214, 208, 22, 10, wood=IRON_L, tyre=IRON, hub=5)
    p.path(beam_d((212, 128), (214, 208), 7), IRON, width=2)
    # the far handle (darker), spreading up and back from the beam's tail
    p.tube("M104,176 L52,62", shade(wood, -.25), 9)
    p.path(capsule_d((52, 62), (46, 48), 10, 9), shade(WOOD_D, -.2), width=2)
    # the beam from the handles forward to the hitch
    beam(p, (84, 128), (236, 120), 14, wood)
    p.path(rect_d(204, 112, 18, 18, 2), IRON, width=2)
    p.tube("M236,120 L240,120", IRON, 4, width=1.4)
    p.circle(243, 120, 4, "none", line=IRON, width=2.6)
    # the coulter knife and the iron standard down from the beam
    p.path(poly([(176, 126), (186, 126), (198, 210), (188, 214)]), STEEL, width=2.2)
    p.path(poly([(136, 126), (158, 126), (164, 206), (140, 210)]), IRON, width=2.4)
    # the mouldboard: a twisted plate, narrow at the share, widening and curling up and over to the rear
    mb = smooth([(200, 230, 0), (176, 220), (146, 200), (118, 176), (96, 156, 0), (104, 180), (114, 206), (134, 226), (156, 232, 0)], t=.8)
    metal(p, mb, "#9aa3ab")
    with p.clip(mb):
        p.path(smooth([(96, 160), (130, 186), (166, 212), (196, 230), (160, 232), (126, 214), (104, 186)], t=.8), shade("#9aa3ab", -.25), line=False)
        p.tube(smooth([(102, 164), (132, 194), (166, 218), (192, 230)], closed=False), WHITE, 6, line=False)
    p.path(poly([(150, 224), (214, 228, 0), (196, 233), (148, 233)]), STEEL, width=2.2)              # the share's point
    for x, y in ((146, 134), (150, 150)): p.circle(x, y, 2.6, IRON_L, width=1.2)
    # the near handle, the cross-rung between the two, the grips
    p.tube("M64,98 L44,92", shade(wood, -.1), 7, width=1.6)
    p.tube("M116,170 L24,76", wood, 11)
    p.stroke("M114,166 L26,78", shade(wood, .35), 2.4, .7)
    p.circle(92, 146, 3, IRON_L, width=1.2)
    p.path(capsule_d((24, 76), (12, 62), 12, 11), WOOD_D, width=2)
    p.raw("</g>")


@A("ard", "Ard (scratch plough)", "-", "plough", "the old wooden scratch plough: a crooked draught pole, one stilt, a hooked wooden share with an iron tip, no wheel or mouldboard")
def ard(p):
    p.shadow(128, 200)
    wood = "#a77443"
    # the draught pole rising to the yoke peg, a stilt handle at the back, the sole-and-share dragging on the ground
    pole = smooth([(96, 204), (130, 176), (180, 140), (232, 104), (242, 98)], closed=False)
    p.tube(pole, wood, 11)
    p.stroke(pole, shade(wood, .3), 2.5, .7)
    for y in (100, 112): p.circle(236 - (y - 100) * .6, y - 2, 2.6, WOOD_D, width=1.2)
    sole = smooth([(40, 222), (90, 218), (150, 224, 0), (168, 230, 0), (140, 232), (60, 232), (36, 228)], t=.7)
    p.path(sole, shade(wood, -.08), width=2.6)
    grain(p, sole, 40, 220, 160, 232, shade(wood, -.35), n=2)
    p.path(poly([(146, 223), (172, 229, 0), (148, 232)]), IRON, width=2)                        # the iron tip
    stilt = smooth([(70, 222), (64, 170), (52, 120), (38, 84)], closed=False)
    p.tube(stilt, wood, 12)
    p.stroke(stilt, shade(wood, .3), 2.5, .7)
    p.tube("M30,80 L48,72", shade(wood, -.15), 10)                                              # the hand-hold
    p.tube("M88,206 L78,224", wood, 10)                                                          # the pole morticed into the sole
    rope(p, "M80,214 C86,206 96,202 104,198", 3)
    for x, y in ((182, 230), (212, 231), (120, 231)):                                           # scratched soil
        p.path(oval_d(x, y, 9, 3), "#8a6a48", line=False, opacity=.6)


@A("harrow", "Harrow", "-", "-", "wooden frame harrow lying on the ground, rows of iron teeth under its bars, a chain to pull it")
def harrow(p):
    p.shadow(128, 230, y=G - 2)
    Q = ((24, 212), (214, 212), (236, 128), (60, 128))
    teeth = []
    for i in range(5):
        for j in range(4):
            x, y = quad_pt(Q, (i + .5) / 5, j / 3)
            teeth.append(poly([(x - 3, y + 3), (x + 3, y + 3), (x, y + 18 - j * 3)]))
    wood = OAK
    for j in (1, 0.66, .33, 0):
        a, b = quad_pt(Q, -.02, j), quad_pt(Q, 1.02, j)
        p.path(beam_d(a, b, 11 - 3 * j), shade(wood, -.12 * (1 - j)), width=2.4)
    for i in range(5):
        a, b = quad_pt(Q, (i + .5) / 5, -.05), quad_pt(Q, (i + .5) / 5, 1.05)
        beam(p, b, a, 10, wood, grain=False)
    p.path(" ".join(teeth), IRON, width=1.6)
    for i in range(5):
        for j in range(4):
            x, y = quad_pt(Q, (i + .5) / 5, j / 3)
            p.circle(x, y, 2.6, IRON_L, width=1.2)
    for k in range(5):
        x, y = 18 - k * 1, 205 - k * 12
        p.path(oval_d(x, y, 4, 6), "none", line=IRON, width=2.6)
    p.circle(26, 210, 4, IRON, width=1.4)


@A("yoke", "Ox yoke", "-", "yoke", "a double neck yoke: a carved beam with two U-shaped bows pinned through it and an iron ring in the middle")
def yoke(p):
    wood = "#b5834e"
    p.shadow(128, 200, y=226)
    p.raw('<g transform="translate(0 36)">')
    # the bows behind the beam: thick U's of bent wood, their ends up through the beam with pegs
    for cx in (70, 186):
        bow = "M%s,96 C%s,200 %s,200 %s,96" % (f(cx - 34), f(cx - 36), f(cx + 36), f(cx + 34))
        p.tube(bow, shade(wood, -.12), 11)
        p.stroke(bow, shade(wood, .25), 2.5, .6)
    bd = smooth([(10, 92, 0), (14, 70), (40, 64), (70, 78), (100, 70), (128, 66), (156, 70), (186, 78), (216, 64), (242, 70), (246, 92, 0),
                 (232, 108), (214, 102), (200, 120), (172, 120), (158, 104), (128, 110), (98, 104), (84, 120), (56, 120), (42, 102), (24, 108)], t=.7)
    p.path(bd, wood)
    with p.clip(bd):
        p.path(poly([(0, 96), (256, 96), (256, 130), (0, 130)]), shade(wood, -.2), line=False)
        p.path(poly([(0, 60), (256, 60), (256, 74), (0, 74)]), shade(wood, .3), line=False, opacity=.6)
    grain(p, bd, 14, 70, 244, 110, shade(wood, -.38), n=2)
    for cx in (70, 186):
        for x in (cx - 34, cx + 34):
            p.path(rect_d(x - 6, 58, 12, 10, 2), shade(wood, -.12), width=2)
            p.tube("M%s,62 L%s,62" % (f(x - 10), f(x + 10)), WOOD_D, 3.5, width=1.2)
    p.path(rect_d(120, 102, 16, 12, 2), IRON, width=2)
    p.circle(128, 130, 13, "none", line=IRON, width=5)
    p.circle(128, 130, 13, "none", line=IRON_L, width=1.5)
    p.raw("</g>")


@A("sickle", "Sickle", "items/tools/sickle", "-", "a hand sickle: a crescent blade with a toothed inner edge on a short wooden handle")
def sickle(p):
    tool_shadow(p, 128, 140)
    with placed(p, 150, 128, 10, 214):
        wood_handle(p, 132, 214, 18, 22, HICKORY)
        ferrule(p, 126, 16, 10, STEEL_D)
        # the blade: a crescent rising from the tang and curling over to the left, its point turned down;
        # the outer edge a circle round (cx, cy), the inner edge a smaller circle a little lower, both meeting at the point
        cx, cy, R, r, dy = -50, 64, 62, 48, 10
        a0, a1 = 25, -205
        n = 14
        out = [(cx + R * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + R * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        inn = [(cx + 4 + r * math.cos(math.radians(a1 + 8 + (a0 - 4 - a1 - 8) * i / n)), cy + dy + r * math.sin(math.radians(a1 + 8 + (a0 - 4 - a1 - 8) * i / n))) for i in range(n + 1)]
        pts = [(-6, 128, 0), (-2, 100)] + out[1:-1] + [(*out[-1], 0)] + inn[1:] + [(8, 100), (6, 128, 0)]
        bl = smooth(pts, t=.9)
        metal(p, bl, "#b9c0c6")
        with p.clip(bl):
            p.stroke(smooth([(cx + 4 + (r + 4) * math.cos(math.radians(a)), cy + dy + (r + 4) * math.sin(math.radians(a))) for a in range(-190, 20, 20)], closed=False), WHITE, 4, .6)
            p.stroke(smooth([(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(-200, 30, 20)], closed=False), STEEL_D, 8, .7)
        # the fine teeth along the inner edge
        tt = ""
        for a in range(-185, 0, 9):
            x, y = cx + 4 + r * math.cos(math.radians(a)), cy + dy + r * math.sin(math.radians(a))
            tt += "M%s,%s l%s,%s " % (f(x), f(y), f(-3 * math.cos(math.radians(a))), f(-3 * math.sin(math.radians(a))))
        p.stroke(tt, STEEL_D, 1.4)


@A("scythe", "Scythe", "items/tools/scythe", "scythe", "long curved blade on a tall bent snath with two hand nibs")
def scythe(p):
    p.shadow(116, 180, y=G - 2, opacity=.12)
    snath = smooth([(206, 14), (196, 60), (176, 112), (156, 160), (142, 206), (140, 222)], closed=False)
    p.tube(snath, ASH, 10)
    p.stroke(snath, shade(ASH, .35), 2.5, .8)
    p.stroke(smooth([(208, 16), (198, 62), (178, 114), (158, 162), (144, 206)], closed=False), shade(ASH, -.25), 2.5, .6)
    for a, b in (((188, 80), (156, 70)), ((160, 150), (128, 144))):
        p.path(capsule_d(a, b, 9, 10), HICKORY, width=2.2)
        p.path(capsule_d(b, (b[0] - 6, b[1] - 12), 10, 9), HICKORY, width=2.2)
    # the blade: long, thin, curving from the heel at the snath's foot to a fine point at the left
    bl = smooth([(146, 214, 0), (110, 210), (70, 212), (34, 220), (10, 232, 0), (40, 224), (80, 222), (120, 222), (148, 226, 0)], t=.8)
    metal(p, bl, "#b9c0c6")
    with p.clip(bl):
        p.path(smooth([(150, 211), (110, 207), (70, 209), (30, 217), (10, 230), (40, 216), (80, 214), (120, 214), (150, 216)], t=.8), WHITE, line=False, opacity=.5)
    p.path(rect_d(134, 206, 16, 14, 3), IRON, width=2)


@A("flail", "Flail", "items/tools/threshing-flail", "-", "threshing flail: a long handle and a shorter heavy swingle joined by a leather thong")
def flail(p):
    tool_shadow(p, 128, 190)
    handle = ((44, 226), (150, 54))
    p.path(capsule_d(*handle, 13, 11), ASH, width=2.6)
    p.stroke("M%s,%s L%s,%s" % (50, 216, 146, 64), shade(ASH, .35), 2.5, .7)
    grain(p, capsule_d(*handle, 13, 11), 40, 50, 160, 230, shade(ASH, -.35), n=2)
    sw = ((172, 66), (238, 190))
    p.path(capsule_d(*sw, 24, 21), "#a46e3e", width=2.6)
    p.stroke("M176,74 L232,180", shade("#a46e3e", .3), 3.5, .6)
    # leather caps on both ends, the thong looping through them
    p.path(capsule_d((152, 50), (146, 62), 18, 16), LEATHER, width=2)
    p.path(capsule_d((170, 60), (176, 72), 22, 20), LEATHER, width=2)
    dashed(p, "M144,60 L152,50", shade(LEATHER, .4), 1.2, "2 2")
    p.tube("M152,46 C160,30 176,40 172,58", shade(LEATHER, -.1), 5, width=1.4)
    p.tube("M148,50 C150,40 166,34 170,58", LEATHER, 4, width=1.2)


@A("pitchfork", "Pitchfork", "items/tools/pitchfork", "pitchfork", "hay fork: a long ash handle and three long slender curved tines")
def pitchfork(p):
    tool_shadow(p, 128, 190)
    L = 244
    with placed(p, 128, 126, 32, L):
        wood_handle(p, 70, L, 13, 14, ASH, butt=1.0, swell=False)
        ferrule(p, 64, 16, 16, IRON)
        ds = [smooth([(x, 0), (x * 1.04, 30), (x * .9, 48), (x * .4, 62), (0, 70)], closed=False) for x in (-20, 20)] + ["M0,0 L0,70"]
        ds.append("M-18,50 Q0,62 18,50")
        for d in ds: p.stroke(d, outline(STEEL), 7.5)
        for d in ds: p.stroke(d, "#aeb5bc", 4.5)
        for d in ds[:3]: p.stroke(d, WHITE, 1.4, .6)


@A("threshing-sledge", "Threshing board", "items/tools/threshing-sledge", "-", "the threshing sledge tipped up to show its underside: planks studded with rows of flint chips, the front curving up")
def threshing_sledge(p):
    p.shadow(130, 236, y=G - 8)
    wood = "#c49058"
    # loose straw on the threshing floor round it
    straw(p, rect_d(8, 196, 240, 40), (10, 200, 246, 232), STRAW, n=22, ang=-8, spread=40, L=26, seed=6, w=1.8)
    # the heavy plank board lying flat, seen from above at a slant; its front (right) end curved up like a runner
    near = [(14, 196), (180, 206)]
    far = [(54, 150), (204, 156)]
    top = poly([near[0], near[1], far[1], far[0]])
    edge = poly([near[0], near[1], (180, 218), (14, 208)])
    # flint chips set in the underside, sticking out below the near edge
    chips = []
    for i in range(16):
        x = 20 + i * 10.4
        y = 208 + (x - 14) * 10 / 166
        chips.append(poly([(x - 4, y - 1), (x + 4, y - 1), (x + 1 + (i % 3 - 1) * 2, y + 7)]))
    p.path(" ".join(chips), "#d8d6cf", width=1.4)
    p.path(edge, shade(wood, -.3))
    p.path(top, wood)
    planks(p, top, (14, 150, 204, 206), 3, wood)
    with p.clip(top):
        p.stroke("M20,192 L184,202 M40,170 L196,180", shade(wood, -.35), 1.4, .5)
    # the upturned front: the board bending up from the ground line
    p.path(smooth([(180, 206, 0), (192, 196), (204, 174), (206, 186), (194, 206), (180, 218, 0)], t=.7), shade(wood, -.3))
    lip = smooth([(180, 206, 0), (204, 156, 0), (216, 150), (230, 126, 0), (204, 174), (192, 196)], t=.7)
    p.path(lip, shade(wood, .12))
    with p.clip(lip): p.stroke("M188,190 L220,140 M196,176 L224,132", shade(wood, -.25), 1.3, .6)
    # the ring and rope at the front, stones on top for weight
    p.circle(222, 136, 7, "none", line=IRON, width=3.2)
    rope(p, "M226,130 C236,118 242,112 246,96", 4)
    for x, y, rx, c in ((82, 174, 16, "#9b968c"), (120, 180, 12, "#b5afa4"), (144, 170, 14, "#8e8a82")):
        p.path(oval_d(x, y, rx, rx * .62), c)
        p.path(oval_d(x - rx * .3, y - rx * .25, rx * .35, rx * .18), shade(c, .35), line=False)


@A("sheaf", "Sheaf", "items/tools/sheaf", "-", "a sheaf of wheat standing: stalks fanned below a twisted straw band, the ears fanned above")
def sheaf(p):
    p.shadow(128, 140)
    st = "#d9ae4e"
    stalks = smooth([(70, 232, 0), (186, 232, 0), (152, 160), (140, 126, 0), (116, 126, 0), (104, 160)], t=.8)
    p.path(stalks, st)
    straw(p, stalks, (60, 120, 196, 232), st, n=26, ang=90, spread=12, L=40, seed=2, w=1.6)
    with p.clip(stalks):
        for i in range(9):
            x = 74 + 110 * i / 8
            p.path(oval_d(x, 230, 3, 2), shade(st, -.4), line=False)
    # the ears: long grain heads with awns, fanning up and out
    heads = []
    for i in range(15):
        a = math.radians(-90 + (i - 7) * 8.5)
        L = 70 + 12 * math.cos(i * 1.7)
        bx, by = 128 + 6 * math.cos(a + math.pi / 2) * (i - 7) / 3, 122
        tx, ty = bx + L * math.cos(a), by + L * math.sin(a)
        p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(bx + (tx - bx) * .55), f(by + (ty - by) * .55)), shade(st, -.2), 2.4)
        heads.append(((bx + (tx - bx) * .55, by + (ty - by) * .55), (tx, ty), a))
    for (b, t, a) in heads:
        p.leaf(b, t, 10, shade(st, .05), width=1.6)
        aw = ""
        for k in range(3):
            u = .35 + .25 * k
            x, y = b[0] + (t[0] - b[0]) * u, b[1] + (t[1] - b[1]) * u
            for sgn in (-1, 1):
                aa = a + sgn * .45
                aw += "M%s,%s l%s,%s " % (f(x), f(y), f(10 * math.cos(aa)), f(10 * math.sin(aa)))
        p.stroke(aw, shade(st, -.25), .9, .8)
    band_ = smooth([(110, 118), (146, 118), (148, 134), (108, 134)], t=.4)
    p.path(band_, shade(st, -.12), width=2.4)
    with p.clip(band_):
        p.stroke(" ".join("M%s,116 l8,20" % f(102 + 8 * i) for i in range(7)), shade(st, -.4), 2)


@A("hay-bale", "Hay bale", "items/tools/bale", "bale", "a small rectangular bale of hay in 3/4 view, two bands of twine")
def hay_bale(p):
    p.shadow(128, 230)
    x, y, w, h, dx, dy = 22, 110, 168, 118, 46, 40
    fd, td, sd = p.box(x, y, w, h, dx, dy, HAY, top=shade(HAY, .16), side=shade(HAY, -.2))
    straw(p, fd, (x, y, x + w, y + h), HAY, n=26, ang=0, spread=25, L=30, seed=1, w=1.6)
    straw(p, td, (x, y - dy, x + w + dx, y), shade(HAY, .16), n=12, ang=-20, spread=25, L=26, seed=2, w=1.6)
    straw(p, sd, (x + w, y - dy, x + w + dx, y + h), shade(HAY, -.2), n=10, ang=-110, spread=40, L=20, seed=3, w=1.6)
    with p.clip(sd):
        p.path(" ".join(oval_d(x + w + 10 + 26 * (i % 3) % 40, y + 10 + 22 * i, 5, 3) for i in range(5)), shade(HAY, -.4), line=False, opacity=.5)
    for u in (.3, .7):
        xx = x + w * u
        tw = "M%s,%s L%s,%s L%s,%s" % (f(xx), f(y + h), f(xx), f(y), f(xx + dx), f(y - dy))
        p.stroke(tw, "#2f6b4a", 4.5)
        p.stroke(tw, "#4f9a6a", 2)
    # a few loose wisps on the ground
    p.stroke("M30,230 l16,-4 M200,226 l14,2 M60,231 l10,-6", shade(HAY, -.2), 1.6)


@A("scarecrow", "Scarecrow", "items/tools/scarecrow", "scarecrow", "a cross of sticks dressed in a patched coat and a straw hat, straw at the cuffs, a crow on its arm")
def scarecrow(p):
    p.shadow(128, 90)
    wood = "#8a6036"
    p.tube("M128,232 L128,60", wood, 10)
    p.tube("M30,104 L226,104", wood, 9)
    coat = "#5f7d4a"
    # sleeves along the cross stick, the coat body hanging from them
    for s in (-1, 1):
        sl = poly([(128 + s * 24, 92), (128 + s * 92, 94), (128 + s * 96, 118), (128 + s * 30, 128)])
        p.path(sl, coat if s < 0 else shade(coat, -.1))
        p.stroke("M%s,94 L%s,122" % (f(128 + s * 70), f(128 + s * 72)), outline(coat), 1.6, .7)
        for k in range(5):
            a = math.radians(-30 + 15 * k)
            x0 = 128 + s * 96
            p.stroke("M%s,%s l%s,%s" % (f(x0), f(104 + (k - 2) * 4), f(s * 16 * math.cos(a)), f(14 * math.sin(a))), STRAW, 2.4)
    bd = smooth([(100, 92, 0), (156, 92, 0), (164, 150), (172, 196, 0), (138, 188), (124, 198), (84, 196, 0), (92, 150)], t=.5)
    p.path(bd, coat)
    with p.clip(bd):
        p.rect(140, 150, 22, 20, "#b5533a", line=outline("#b5533a"), width=1.5)
        dashed(p, rect_d(142, 152, 18, 16), "#f0e2c0", 1.2, "2 2")
        p.path(poly([(126, 90), (130, 90), (132, 200), (124, 200)]), shade(coat, -.25), line=False)
    for y in (116, 136, 156): p.circle(122, y, 3, "#d8c9a0", width=1.2)
    p.stroke("M92,198 l-6,12 M100,198 l0,14 M156,196 l6,12 M164,196 l10,10", STRAW, 2.4)
    # sack head with a stitched face, the straw hat
    hd = oval_d(128, 70, 22, 24)
    p.path(hd, "#d9c49a")
    p.stroke("M118,66 l6,0 M132,66 l6,0", "#3a2a1c", 2.2)
    dashed(p, "M114,80 Q128,90 142,80", "#3a2a1c", 1.6, "3 2")
    p.stroke("M110,92 l-8,8 M146,92 l8,8 M128,94 l0,8", STRAW, 2)
    p.path(oval_d(128, 52, 46, 8), STRAW)
    p.path(smooth([(106, 52, 0), (110, 28), (128, 22), (146, 28), (150, 52, 0)], t=.6), STRAW)
    straw(p, smooth([(106, 52, 0), (110, 28), (128, 22), (146, 28), (150, 52, 0)], t=.6), (100, 20, 156, 54), STRAW, n=20, ang=80, L=8, seed=5)
    p.path(rect_d(108, 40, 40, 7), "#b5533a", width=1.6)
    # a crow perched on the left arm
    p.path(smooth([(44, 92), (52, 76), (66, 72), (74, 78, 0), (68, 82), (60, 92), (40, 96, 0)], t=.8), "#2e3036")
    p.path(poly([(74, 76), (82, 78), (74, 80)]), "#e2a83a", width=1.2)
    p.circle(68, 77, 1.5, "#ffffff", line=False)
    p.stroke("M54,92 l0,6 M60,92 l0,6", "#e2a83a", 1.6)


# ======================================================================================================================
# bees
# ======================================================================================================================
@A("beehive-skep", "Skep", "items/tools/skep", "beehive", "the old woven straw dome hive: coils of straw bound round, a small entrance at the foot, on a wooden board")
def beehive_skep(p):
    p.shadow(128, 200)
    p.box(36, 206, 172, 12, 18, 10, WOOD_L)
    p.path(rect_d(52, 218, 10, 14), WOOD_D, width=2); p.path(rect_d(184, 218, 10, 14), WOOD_D, width=2)
    sk = smooth([(48, 210, 0), (52, 160), (70, 104), (100, 70), (128, 62), (156, 70), (186, 104), (204, 160), (208, 210, 0)], t=.9)
    p.path(sk, STRAW)
    with p.clip(sk):
        for i in range(11):
            y = 72 + i * 13.5
            p.path(rect_d(20, y, 216, 11, 5.5), shade(STRAW, .12 if i % 2 else 0), line=outline(STRAW), width=1.6)
            st = " ".join("M%s,%s l3,11" % (f(30 + 16 * k + (8 if i % 2 else 0)), f(y)) for k in range(13))
            p.stroke(st, "#8a6232", 2, .8)
        p.path(smooth([(160, 60), (210, 120), (216, 220), (176, 220), (172, 130)], t=.8), shade(STRAW, -.25), line=False, opacity=.55)
    p.path(sk, "none")
    p.path(smooth([(114, 210, 0), (116, 196), (128, 192), (140, 196), (142, 210, 0)], t=.8), "#3a2a1a", width=2)
    for x, y, s in ((128, 186, 1.1), (164, 150, 1), (88, 140, .9), (200, 100, 1.1), (56, 108, 1), (150, 200, .9)):
        bee(p, x, y, s * 1.4)


@A("beehive-box", "Beehive", "-", "beehive", "a modern box hive: stacked painted wooden supers under a flat roof, a landing board at the entrance, on a stand")
def beehive_box(p):
    p.shadow(128, 190)
    x, w, dx, dy = 54, 130, 34, 22
    for xx in (60, 168): p.path(rect_d(xx, 206, 12, 26), WOOD_D, width=2)
    p.box(48, 196, 144, 12, dx, dy, OAK)
    # the brood box and two supers, a little gap line between, each with a hand hold
    cols = ["#e8d9a8", "#f4f1e6", "#8fb5c9"]
    tops = [146, 104, 70]
    hs = [50, 42, 34]
    for c, y, h in zip(cols, tops, hs):
        fd, td, sd = p.box(x, y, w, h, dx, dy, c, top=shade(c, .1), side=shade(c, -.2))
        p.path(rect_d(x + w / 2 - 14, y + h * .35, 28, 6, 3), shade(c, -.35), line=False)
        p.path(poly([(x + w + dx * .3, y + h * .35 - dy * .3), (x + w + dx * .7, y + h * .35 - dy * .7), (x + w + dx * .7, y + h * .35 - dy * .7 + 6), (x + w + dx * .3, y + h * .35 - dy * .3 + 6)]),
               shade(c, -.45), line=False)
    # the telescoping roof
    p.box(46, 50, 146, 22, dx + 2, dy + 2, "#9aa1a9", top="#c3c9cf", side="#7d848c")
    p.sheen(rect_d(46, 50, 146, 22), 60, 76, opacity=.5)
    # entrance slot and landing board
    p.path(rect_d(x + 20, 190, 90, 6, 2), "#2e2a28", width=1.5)
    p.path(poly([(x + 10, 196), (x + 120, 196), (x + 126, 204), (x + 4, 204)]), WOOD_L, width=2)
    for bx, by, s in ((100, 188, 1.2), (150, 178, 1.1), (210, 150, 1.2), (30, 160, 1.1), (222, 96, 1)):
        bee(p, bx, by, s * 1.3)


# ======================================================================================================================
# horse tack, the cow's bell, the shepherd
# ======================================================================================================================
@A("horseshoe", "Horseshoe", "-", "horseshoe", "forged iron horseshoe, heels down: a groove of nail holes round it, two nails")
def horseshoe(p):
    p.shadow(128, 150, y=226)
    o = smooth([(72, 216, 0), (52, 170), (46, 118), (62, 66), (98, 34), (128, 28), (158, 34), (194, 66), (210, 118), (204, 170), (184, 216, 0),
                (148, 216, 0), (164, 170), (170, 122), (160, 84), (142, 68), (128, 66), (114, 68), (96, 84), (86, 122), (92, 170), (108, 216, 0)], t=.9)
    forged(p, o, (46, 28, 210, 216), "#6a6e74", seed=4, marks=8)
    with p.clip(o):
        p.stroke(smooth([(60, 200), (56, 120), (90, 54), (128, 44), (166, 54), (200, 120), (196, 200)], closed=False), shade("#6a6e74", .35), 5, .6)
        p.stroke(smooth([(84, 214), (72, 160), (72, 108), (94, 66), (128, 54), (162, 66), (184, 108), (184, 160), (172, 214)], closed=False), shade("#6a6e74", -.4), 3, .9)
    holes = []
    for t in (.1, .22, .34, .46, .66, .78, .9):
        a = math.radians(180 + 180 * t)
        cx, cy = 128 + 57 * math.cos(a), 120 + 72 * math.sin(a)
        if t < .1 or t > .9: continue
        holes.append(rect_d(cx - 3, cy - 2.5, 6, 5, 1))
    holes += [rect_d(70, 150, 6, 5, 1), rect_d(180, 150, 6, 5, 1)]
    p.path(" ".join(holes), "#1e1f22", line=False)
    for x, y, a in ((60, 120, -30), (196, 120, 30)):
        with p.group("rotate(%s %s %s)" % (a, x, y)):
            p.path(poly([(x - 4, y - 4), (x + 4, y - 4), (x + 1, y + 22), (x - 1, y + 22)]), STEEL, width=1.6)
            p.path(rect_d(x - 5, y - 8, 10, 6, 1), STEEL, width=1.6)


@A("saddle", "Saddle", "-", "saddle", "an English leather riding saddle, side view facing right: seat, cantle and pommel, the flap, a stirrup hanging")
def saddle(p):
    p.shadow(130, 170)
    lt = "#9a5a2e"
    dk = shade(lt, -.25)
    # the panel under the seat, the big flap, the seat with its raised cantle (back, left) and pommel (front, right)
    p.path(smooth([(46, 110), (110, 116), (196, 108), (206, 124), (186, 140), (110, 142), (52, 136), (38, 124)], t=.8), shade(lt, .25, -.15))
    flap = smooth([(98, 116, 0), (178, 112, 0), (184, 150), (176, 196), (154, 208, 0), (96, 206, 0), (86, 170)], t=.7)
    p.path(flap, lt)
    with p.clip(flap):
        p.path(poly([(150, 100), (200, 100), (200, 220), (160, 220)]), dk, line=False, opacity=.6)
    dashed(p, smooth([(100, 124), (174, 120), (180, 152), (172, 194), (154, 200), (102, 200), (94, 170)], closed=False), shade(lt, .35), 1.3, "3 2.5")
    seat = smooth([(26, 74, 0), (36, 70), (56, 96), (100, 108), (150, 104), (190, 88), (206, 76), (216, 82, 0), (210, 100), (196, 116), (150, 124),
                   (90, 124), (50, 116), (30, 96)], t=.8)
    p.path(seat, shade(lt, -.08))
    with p.clip(seat):
        p.path(smooth([(40, 86), (90, 104), (150, 100), (196, 86), (196, 94), (150, 110), (90, 112), (40, 96)], t=.8), shade(lt, .3), line=False, opacity=.8)
    p.stroke("M64,104 Q110,118 172,104", outline(lt), 1.6, .6)
    # the stirrup leather from under the seat, its buckle, the iron at the bottom
    p.path(rect_d(130, 120, 9, 86, 2), dk, width=2)
    p.path(rect_d(128, 140, 13, 10, 2), "none", line=STEEL_D, width=2.5)
    st = smooth([(118, 206, 0), (124, 202), (146, 202), (152, 206, 0), (160, 222), (150, 232, 0), (120, 232, 0), (110, 222)], t=.7)
    eo(p, st + " " + smooth([(122, 214), (134, 208), (148, 214), (146, 226, 0), (124, 226, 0)], t=.6), "#b9c0c6", width=2.4)
    # girth strap hanging down the far side
    p.path(rect_d(180, 120, 10, 70, 3), shade(lt, -.4), width=2)


@A("bridle", "Bridle", "-", "bridle", "a leather bridle hanging from a peg: crownpiece, browband and noseband, cheekpieces to the snaffle bit rings, the reins looped below")
def bridle(p):
    lt = "#7d4a2a"
    p.path(rect_d(108, 8, 40, 16, 4), WOOD_D, width=2)                                     # peg board
    p.tube("M128,24 L128,36", WOOD_L, 8)
    # the reins: a long loop below the bit
    p.tube("M84,170 C70,214 100,236 128,236 C156,236 186,214 172,170", lt, 6, width=1.6)
    dashed(p, "M84,170 C70,214 100,236 128,236 C156,236 186,214 172,170", shade(lt, .35), 1, "3 3")
    # crownpiece over the peg, cheekpieces down to the bit rings
    head = "M86,166 C74,120 80,60 128,36 C176,60 182,120 170,166"
    p.tube(head, lt, 9, width=1.6)
    dashed(p, head, shade(lt, .35), 1, "3 3")
    p.tube("M84,74 C110,86 146,86 172,74", "#a33a2e", 7, width=1.6)                          # coloured browband
    p.tube("M76,136 C100,150 156,150 180,136", lt, 9, width=1.6)                           # noseband
    p.tube("M84,74 C96,100 96,110 92,120", shade(lt, -.15), 5, width=1.2)                  # throatlatch
    for x in (84, 172):
        for y in (78, 140):
            p.path(rect_d(x - 6, y - 4, 12, 8, 1.5), "none", line="#c9ced4", width=2)
    # the snaffle: two rings and a jointed mouthpiece
    p.tube("M92,170 L126,178 L130,178 L164,170", "#c9ced4", 5, width=1.4)
    p.circle(128, 178, 3, "#c9ced4", width=1.2)
    for x in (84, 172):
        p.circle(x, 170, 12, "none", line=outline("#c9ced4"), width=6.5)
        p.circle(x, 170, 12, "none", line="#c9ced4", width=3.5)


@A("stirrup", "Stirrup", "-", "stirrup", "a steel stirrup iron: an arch over a broad tread with a rubber pad, its leather through the eye at the top")
def stirrup(p):
    p.shadow(128, 140)
    p.path(rect_d(112, 6, 32, 62, 3), LEATHER, width=2.2)
    dashed(p, "M116,10 V64 M140,10 V64", shade(LEATHER, .35), 1.3, "3 2.5")
    p.path(rect_d(112, 30, 32, 14, 2), "none", line=STEEL_D, width=3)
    o = smooth([(110, 60, 0), (146, 60, 0), (148, 72), (176, 92), (198, 150), (204, 214, 0), (52, 214, 0), (58, 150), (80, 92), (108, 72)], t=.85)
    i_ = smooth([(118, 74, 0), (138, 74, 0), (140, 84), (164, 104), (180, 150), (184, 194, 0), (72, 194, 0), (76, 150), (92, 104), (116, 84)], t=.85)
    eo(p, o + " " + i_, "#c3cad1", width=2.6)
    with p.clip(o):
        p.stroke(smooth([(66, 190), (72, 140), (96, 96), (124, 78)], closed=False), WHITE, 4, .7)
        p.stroke(smooth([(190, 190), (184, 140), (162, 98)], closed=False), STEEL_D, 5, .7)
    p.path(rect_d(118, 62, 20, 10, 2), "#1e1f22", line=False)
    tread = rect_d(46, 196, 164, 24, 5)
    metal(p, tread, "#c3cad1")
    p.path(rect_d(56, 194, 144, 10, 3), "#34373c", width=2)
    p.stroke(" ".join("M%s,195 v8" % f(66 + 12 * i) for i in range(12)), "#5a5e64", 2)


@A("spur", "Spur", "-", "spur", "a rowel spur: a curved heel band with a strap, the neck reaching back to a spiked rowel wheel")
def spur(p):
    p.shadow(132, 210, y=G - 10)
    p.raw('<g transform="translate(14 10) scale(.92)">')
    st = "#b9c0c6"
    lt = LEATHER
    # the far arm of the U-shaped heel band, the heel curve, the near arm (3/4 view from above and behind the heel)
    far = smooth([(44, 84), (100, 78), (150, 84), (176, 104)], closed=False)
    near = smooth([(176, 104), (186, 140), (160, 182), (100, 196), (36, 190)], closed=False)
    p.tube(far, shade(st, -.25), 16)
    # the strap from the far arm's button over the instep (left) to the near arm's button, its buckle
    strap = "M44,84 C4,96 -2,170 36,190"
    p.tube(strap, lt, 18, width=2)
    dashed(p, strap, shade(lt, .4), 1.3, "3 3")
    p.path(rect_d(4, 126, 22, 26, 3), "none", line="#d4a845", width=4)
    p.tube(near, st, 18)
    p.stroke(smooth([(178, 108), (184, 136), (160, 176), (100, 190), (40, 184)], closed=False), WHITE, 3, .7)
    for x, y in ((44, 84), (36, 190)):
        p.circle(x, y, 10, st, width=2.2); p.circle(x, y, 3.5, "#2e2f33", line=False)
    # the short neck out from the heel, the big rowel
    p.path(smooth([(178, 130, 0), (196, 128), (204, 126, 0), (206, 142, 0), (196, 144), (180, 150, 0)], t=.6), st, width=2.4)
    pts = []
    for i in range(16):
        a = 2 * math.pi * i / 16 - math.pi / 2
        r = 34 if i % 2 == 0 else 11
        pts.append((218 + r * math.cos(a), 136 + r * math.sin(a), 0))
    p.path(poly(pts), "#d4a845", width=2.2)
    p.circle(218, 136, 7, shade("#d4a845", -.2), width=1.8)
    p.path(rect_d(200, 124, 12, 24, 3), st, width=2)
    p.raw("</g>")


@A("whip", "Whip", "-", "whip", "a riding crop: a long slim black shaft with a leather keeper at the tip and a knobbed grip with a wrist loop")
def whip(p):
    tool_shadow(p, 128, 190)
    L = 236
    with placed(p, 128, 128, 38, L):
        shaft = capsule_d((0, 18), (0, 176), 5, 10)
        p.path(shaft, "#2f3034", width=2)
        p.stroke("M-1,24 L-2,172", "#7d8189", 1.4, .7)
        p.path(rect_d(-9, 0, 18, 22, 3), LEATHER, width=2)                                       # the keeper
        p.stroke("M-9,10 h18", shade(LEATHER, -.35), 1.4)
        p.path(rect_d(-4, 18, 8, 6, 1), "#c9ced4", width=1.2)
        grip = rect_d(-8, 170, 16, 52, 6)
        p.path(grip, "#6b3a22", width=2)
        hatch(p, grip, [(-10, 170 + 7 * i, 10, 178 + 7 * i) for i in range(8)], shade("#6b3a22", -.4), 1.6, .9)
        p.path(oval_d(0, 224, 11, 9), "#c9a23e", width=2)
        p.tube("M-4,230 C-30,250 -24,268 0,266 C20,264 16,246 4,230", LEATHER, 4.5, width=1.3)
        p.path(rect_d(-9, 166, 18, 6, 2), "#c9a23e", width=1.4)


@A("horse-collar", "Horse collar", "-", "collar", "a padded draught collar, front view: a thick leather ring with iron-tipped wooden hames along its sides and trace hooks")
def horse_collar(p):
    p.shadow(128, 150)
    lt = "#3d2c24"
    o = smooth([(128, 24), (168, 34), (190, 80), (196, 150), (176, 206), (128, 222), (80, 206), (60, 150), (66, 80), (88, 34)], t=.9)
    i_ = smooth([(128, 54), (152, 62), (164, 98), (164, 150), (150, 186), (128, 194), (106, 186), (92, 150), (92, 98), (104, 62)], t=.9)
    eo(p, o + " " + i_, lt)
    with p.clip(o):
        p.path(smooth([(70, 70), (100, 40), (128, 34), (128, 50), (104, 58), (88, 90), (82, 150), (96, 190), (80, 200), (66, 150)], t=.8), shade(lt, .3), line=False, opacity=.8)
    # leather facing in a lighter brown along the inside
    p.path(i_, "none", line="#8a5a36", width=7)
    p.path(i_, "none", line=outline(lt), width=1.6)
    # the hames: curved wooden bars with brass knobs, trace hooks halfway down
    for s in (-1, 1):
        h = smooth([(128 + s * 50, 24), (128 + s * 70, 70), (128 + s * 76, 140), (128 + s * 58, 206)], closed=False)
        p.tube(h, "#b5834e", 10)
        p.stroke(h, shade("#b5834e", .3), 2.5, .7)
        p.circle(128 + s * 50, 20, 7, "#d4a845", width=2)
        p.path(smooth([(128 + s * 76, 138), (128 + s * 92, 136), (128 + s * 100, 146), (128 + s * 92, 156), (128 + s * 84, 150)], closed=False), "none", line=IRON, width=4)
    p.tube("M72,36 L184,36", "#d4a845", 3.5, width=1.2)
    p.tube("M82,210 L174,210", LEATHER, 5, width=1.2)


@A("cowbell", "Cowbell", "-", "cowbell", "a big Alpine cow bell of hammered brass on a broad embroidered leather strap with a buckle")
def cowbell(p):
    p.shadow(128, 120, y=G - 2)
    # the strap: a wide arc over the top, red with an edging stitch and a small pattern
    stp = "M108,116 C70,20 186,20 148,116"
    p.tube(stp, "#a52f2a", 22, width=2)
    dashed(p, stp, "#f0d28a", 1.6, "4 3")
    p.raw('<path d="%s" fill="none" stroke="#ffffff" stroke-width="5" stroke-dasharray="1 9" stroke-linecap="round" opacity=".85"/>' % stp)
    p.path(rect_d(90, 58, 22, 22, 3), "none", line="#d4a845", width=3.5)
    # the bell: a flared tall body, a pressed shoulder, the clapper in the mouth
    bell = smooth([(82, 120, 0), (174, 120, 0), (178, 150), (192, 196), (204, 222, 0), (52, 222, 0), (64, 196), (78, 150)], t=.7)
    br = "#c99a3a"
    p.path(bell, br)
    with p.clip(bell):
        p.path(poly([(150, 110), (220, 110), (220, 230), (170, 230)]), shade(br, -.25), line=False)
        p.path(poly([(84, 110), (100, 110), (86, 230), (66, 230)]), shade(br, .35), line=False, opacity=.8)
        speckle(p, bell, (60, 124, 200, 220), 24, 3.5, shade(br, -.15), seed=2, op=.6)
    p.path(oval_d(128, 222, 76, 9), shade(br, -.5), width=2.4)
    p.path(oval_d(128, 224, 10, 7), "#4a4d53", width=1.6)
    p.path(rect_d(104, 108, 48, 16, 3), shade(br, -.1), width=2.2)


@A("shepherds-crook", "Shepherd's crook", "items/tools/crook", "-", "a tall hazel staff with a carved horn crook curling at its top")
def shepherds_crook(p):
    p.shadow(128, 60)
    p.raw('<g transform="translate(0 12) scale(1 .95)">')
    wood = "#8f6238"
    staff = "M128,232 L128,64"
    p.tube(staff, wood, 10)
    p.stroke("M126,226 L126,70", shade(wood, .35), 2.4, .7)
    for y in (196, 150, 108): p.path(oval_d(130, y, 3, 2), WOOD_D, line=False)
    p.path(rect_d(122, 60, 12, 14, 3), "#c9a23e", width=2)
    horn = "#e4d6b4"
    crook = smooth([(128, 62), (126, 36), (138, 16), (164, 10), (186, 22), (192, 46), (184, 66), (172, 72), (166, 60)], closed=False)
    p.tube(crook, horn, 14)
    p.stroke(crook, shade(horn, .4), 3, .8)
    p.stroke(smooth([(132, 50), (138, 26), (164, 18), (184, 32)], closed=False), shade(horn, -.2), 1.5, .7)
    p.circle(166, 64, 8, horn, width=2.2)
    p.raw("</g>")


@A("trough", "Trough", "items/tableware/trough", "trough", "a long wooden water trough of planks in 3/4 view, iron bands, on short legs, water inside")
def trough(p):
    p.shadow(128, 236)
    wood = "#a8743e"
    vx, vy = 30, -26                                   # the one depth vector: front -> back
    A, B, C, D = (20, 122), (206, 122), (196, 196), (30, 196)
    b = lambda q, k=1: (q[0] + vx * k, q[1] + vy * k)
    # back legs under the back-bottom corners, then the far wall's inner face, the water, the near wall, the end
    for q in (b(D), b(C)):
        p.path(rect_d(q[0] - 6, q[1] - 6, 12, G + vy - q[1] + 6, 2), shade(WOOD_D, -.25), width=2)
    p.path(poly([b(A), b(B), (b(B)[0] - 4, b(B)[1] + 18), (b(A)[0] + 4, b(A)[1] + 18)]), shade(wood, -.3))
    wl = poly([(A[0] + 6, A[1] - 2), (b(A)[0] + 6, b(A)[1] + 16), (b(B)[0] - 6, b(B)[1] + 16), (B[0] - 4, B[1] - 2)])
    water(p, wl, WATER, (A[0] + 10, b(A)[1] + 14, B[0] + vx - 10, A[1]))
    p.path(poly([b(A), b(B), (b(B)[0], b(B)[1] + 5), (b(A)[0], b(A)[1] + 5)]), shade(wood, .2), width=2)   # far rim
    for q in (D, C): p.path(rect_d(q[0] - 7, q[1] - 6, 14, G - q[1] + 6, 2), WOOD_D, width=2)
    near = poly([A, B, C, D])
    p.path(near, wood)
    planks(p, near, (A[0], A[1], B[0], C[1]), 3, wood)
    end = poly([B, b(B), b(C), C])
    p.path(end, shade(wood, -.18))
    planks(p, end, (B[0], b(B)[1], b(C)[0], C[1]), 3, shade(wood, -.18))
    p.path(poly([(A[0] - 2, A[1] - 4), (B[0] + 2, B[1] - 4), (B[0] + 2, B[1] + 4), (A[0] - 2, A[1] + 4)]), shade(wood, .15), width=2.4)
    p.path(poly([(B[0] + 2, B[1] - 4), (b(B)[0] + 2, b(B)[1] - 4), (b(B)[0] + 2, b(B)[1] + 4), (B[0] + 2, B[1] + 4)]), shade(wood, .05), width=2.4)
    for x in (66, 160):
        p.path(poly([(x, A[1] + 4), (x + 10, A[1] + 4), (x + 8, C[1]), (x - 2, C[1])]), IRON, width=1.6)
        p.path(circles_d([(x + 5, A[1] + 16), (x + 4, C[1] - 12)], 1.6), IRON_L, line=False)


# ======================================================================================================================
# fishing and trapping
# ======================================================================================================================
@A("fishing-rod", "Fishing rod", "items/tools/fishing-rod", "fishing rod", "a long tapered rod bending a little, a cork handle and a round reel, line through the rings to a float")
def fishing_rod(p):
    p.shadow(110, 150, y=G - 2, opacity=.12)
    rd = smooth([(30, 224), (92, 168), (150, 108), (198, 58), (234, 26)], closed=False, t=.8)
    p.stroke(rd, outline("#3a5a7a"), 7.5)
    p.stroke(smooth([(30, 224), (92, 168), (150, 108)], closed=False), "#3a5a7a", 5)
    p.stroke(smooth([(150, 108), (198, 58), (234, 26)], closed=False), "#3a5a7a", 3)
    p.path(capsule_d((22, 232), (66, 190), 12, 11), "#d8b582", width=2)
    speckle(p, capsule_d((22, 232), (66, 190), 12, 11), (20, 188, 70, 234), 16, 1.4, shade("#d8b582", -.3), seed=3)
    p.path(capsule_d((66, 190), (80, 177), 9, 8), "#c9a23e", width=1.6)
    # the reel under the rod
    p.circle(56, 214, 17, "#8d949c", width=2.2)
    p.circle(56, 214, 12, "#c9ced4", width=1.6)
    p.circle(56, 214, 4, "#55585e", line=False)
    p.tube("M56,214 L68,224", "#55585e", 3, width=1)
    p.circle(70, 226, 3.5, "#2f3034", width=1)
    # rings along the rod, the line hanging from the tip to a red-and-white float
    for t, r in ((.35, 4), (.55, 3.5), (.75, 3), (.92, 2.5)):
        x, y = 30 + (234 - 30) * t, 224 - (224 - 26) * t
        p.circle(x + 3, y + 3, r, "none", line="#c9ced4", width=1.8)
    p.stroke("M56,198 L96,166 L144,118 L196,66 L234,28 C238,80 236,140 230,176", "#ffffff", 1.2, .9)
    p.stroke("M234,28 C238,80 236,140 230,176", "#6a7a88", .8)
    fl = oval_d(230, 186, 7, 12)
    p.path(fl, "#ffffff", width=1.6)
    with p.clip(fl): p.rect(220, 172, 22, 12, "#d23f31", line=False)
    p.stroke("M230,170 v-6", "#d23f31", 2)


@A("fishing-reel", "Fishing reel", "-", "reel", "a spinning reel under a rod butt: the foot on the reel seat, body and crank handle, the spool of line and the wire bail", group="objects/sports/")
def fishing_reel(p):
    p.shadow(132, 170, y=G - 4, opacity=.14)
    # the rod butt: cork grip and a reel seat with locking rings, slanting up to the right
    with p.group("rotate(-12 128 70)"):
        cork = rect_d(4, 60, 100, 20, 9)
        p.path(cork, "#d8b582", width=2)
        speckle(p, cork, (4, 60, 104, 80), 26, 1.5, shade("#d8b582", -.3), seed=4)
        p.path(rect_d(104, 58, 64, 24, 4), "#2f3034", width=2)
        for x in (110, 150): p.path(rect_d(x, 56, 10, 28, 2), "#c9ced4", width=1.8)
        p.path(rect_d(168, 62, 84, 16, 6), "#3a5a7a", width=2)
        p.path(rect_d(168, 60, 8, 20, 2), "#c9ced4", width=1.4)
        foot = smooth([(116, 82, 0), (156, 82, 0), (146, 90), (142, 120), (130, 120), (126, 90)], t=.6)
        metal(p, foot, "#8d949c")
    # the body with the crank, the spool forward (right), the bail arm round it
    bd = smooth([(96, 150), (118, 120), (152, 116), (170, 136), (168, 172), (140, 186), (106, 182)], t=.9)
    metal(p, bd, "#5f6670", 104, 116)
    p.path(oval_d(132, 152, 16, 16), "#c9ced4", width=2)
    p.path(oval_d(132, 152, 6, 6), "#8d949c", width=1.6)
    p.tube("M132,152 L104,196", "#8d949c", 6, width=1.6)
    p.path(rect_d(92, 192, 16, 26, 6), "#2f3034", width=2)
    p.path(rect_d(168, 124, 18, 52, 4), "#8d949c", width=2)                                   # rotor
    sp = rect_d(184, 118, 36, 64, 8)
    p.path(sp, "#d4a845", width=2.2)
    with p.clip(sp):
        p.rect(184, 128, 36, 44, "#e9eef2", line=False)
        hatch(p, sp, [(184, 130 + 4 * i, 220, 128 + 4 * i) for i in range(11)], "#9aa8b4", 1, .8)
    p.path(rect_d(218, 112, 8, 76, 3), "#d4a845", width=2)
    p.stroke("M178,124 C200,92 236,104 232,150 C230,170 214,186 182,178", outline("#c9ced4"), 5)
    p.stroke("M178,124 C200,92 236,104 232,150 C230,170 214,186 182,178", "#dfe3e8", 2.6)
    p.stroke("M200,132 C220,120 240,90 250,60", "#ffffff", 1.2, .9)


@A("fishing-net", "Fishing net", "-", "fishing net", "a fishing net hung from its float line: cork floats along the top, diamond mesh, lead sinkers along the foot")
def fishing_net(p):
    p.shadow(128, 220, y=G - 2)
    for x in (16, 240):
        p.tube("M%s,232 L%s,40" % (x, x), "#8a6036", 9)
    top = "M16,52 C80,62 176,62 240,52"
    rope(p, top, 4)
    net = smooth([(18, 54, 0), (80, 62), (176, 62), (238, 54, 0), (230, 120), (210, 176), (170, 212), (128, 218), (86, 212), (46, 176), (26, 120)], t=.8)
    with p.clip(net):
        s = ""
        for i in range(-20, 30):
            x = i * 14
            s += "M%s,40 l200,200 M%s,40 l-200,200 " % (f(x), f(x + 200))
        p.stroke(s, outline("#6f8a8c"), 3.2, .9)
        p.stroke(s, "#a8c2bd", 1.6)
    foot = smooth([(26, 120), (46, 176), (86, 212), (128, 218), (170, 212), (210, 176), (230, 120)], closed=False)
    rope(p, foot, 3.5, "#6f8a8c")
    for x in (44, 82, 120, 158, 196, 230):
        y = 56 + 4 * math.sin((x - 16) / 224 * math.pi) * 1.5
        p.path(oval_d(x - 12 if x == 230 else x, y + 2, 10, 7), "#d6582c" if x % 3 else "#e2b856", width=2)
    for t in (.12, .3, .5, .7, .88):
        a = math.pi * (1 - t)
        x, y = 128 + 102 * math.cos(a), 120 + 98 * math.sin(a)
        p.path(rect_d(x - 5, y - 3, 10, 7, 2), "#6e737a", width=1.6)


@A("fish-hook", "Fish hook", "-", "fish hook", "a big steel fish hook upright: the eye, a long shank, the J bend, the point and its barb, a knot of line")
def fish_hook(p):
    p.shadow(128, 90, y=G - 4, opacity=.12)
    hook = smooth([(150, 46), (150, 150), (146, 196), (124, 214), (98, 206), (86, 180), (90, 140)], closed=False, t=.9)
    p.tube(hook, "#b9c0c6", 10)
    p.stroke(smooth([(146, 50), (146, 150), (142, 190), (124, 206), (102, 200), (92, 180)], closed=False, t=.9), WHITE, 2.4, .7)
    # the point with its barb
    p.path(poly([(84, 146), (90, 120), (98, 144)]), "#b9c0c6", width=2.2)
    p.path(poly([(94, 140), (106, 156), (96, 152)]), "#b9c0c6", width=2)
    p.circle(150, 36, 12, "none", line=outline("#b9c0c6"), width=10)
    p.circle(150, 36, 12, "none", line="#b9c0c6", width=6)
    p.stroke("M150,24 C150,8 166,6 180,14 C196,22 214,18 236,12", "#3a6aa0", 2)
    p.path(oval_d(150, 25, 6, 4), "#3a6aa0", width=1.2)


@A("animal-trap", "Trap", "-", "trap", "a steel leg-hold trap lying open, seen from above at a slant: round jaws, the pan in the middle, a long spring each side, a chain")
def animal_trap(p):
    p.raw('<g transform="translate(128 200) scale(.93) translate(-128 -200)">')
    p.shadow(128, 240, y=G - 6)
    p.raw('<g transform="translate(0 36)">')
    st, dk = "#7d828a", "#4f5258"
    # chain from the left spring to a ring
    for k in range(5):
        p.path(oval_d(32 - k * 6, 172 + k * 5, 6, 4, 30), "none", line=dk, width=3)
    p.circle(16, 194, 6, "none", line=dk, width=3)
    # the two flat springs (long loops), the base bar
    for s in (-1, 1):
        x0 = 128 + s * 40
        sp = "M%s,150 L%s,146 C%s,140 %s,172 %s,166 L%s,162" % (f(x0), f(128 + s * 106), f(128 + s * 122), f(128 + s * 122), f(128 + s * 106), f(x0))
        p.tube(sp, st, 9, width=2)
        p.stroke(sp, shade(st, .4), 2, .7)
        p.path(rect_d(128 + s * 100 - 7, 142, 14, 28, 3), dk, width=2)
    p.path(rect_d(84, 148, 88, 16, 3), dk, width=2)
    # the open jaws: a ring of two half hoops with teeth on the inner edge, lying flat
    jo, ji = oval_d(128, 156, 62, 30), oval_d(128, 156, 52, 23)
    eo(p, jo + " " + ji, st, width=2.6)
    tt = []
    for i in range(18):
        a = 2 * math.pi * i / 18
        x, y = 128 + 52 * math.cos(a), 156 + 23 * math.sin(a)
        tt.append(poly([(x - 3 * math.sin(a), y + 1.5 * math.cos(a)), (128 + 44 * math.cos(a), 156 + 18 * math.sin(a)), (x + 3 * math.sin(a), y - 1.5 * math.cos(a))]))
    p.path(" ".join(tt), shade(st, .2), width=1.2)
    with p.clip(jo): p.path(oval_d(116, 146, 50, 18), "none", line=shade(st, .5), width=2.5, opacity=.6)
    # the pan and its dog
    p.path(oval_d(128, 158, 18, 9), shade(st, .15), width=2)
    p.path(oval_d(128, 156, 18, 9), shade(st, .3), width=2)
    p.tube("M110,156 L84,150", dk, 4, width=1.4)
    p.raw("</g>")
    p.raw("</g>")


@A("shaduf", "Shaduf", "items/tools/shaduf", "-", "the shaduf: a long sweep pole on a forked post, a mud counterweight on its short end, a bucket on a rope over the water")
def shaduf(p):
    p.raw('<g transform="translate(128 232) scale(.95) translate(-128 -232)">')
    p.path(rect_d(150, 204, 98, 34, 10), "#e2c48a", line=False)
    water(p, rect_d(158, 212, 82, 18, 8), WATER, (164, 214, 236, 226))
    p.path(rect_d(150, 204, 98, 8, 4), "#c8a26a", line=False)
    p.shadow(80, 120)
    # the post: two uprights and a crossbar (the pivot)
    p.tube("M70,232 L76,104", "#8a6036", 12)
    p.tube("M98,232 L92,104", shade("#8a6036", -.15), 12)
    p.tube("M66,104 L102,104", "#8a6036", 9)
    # the sweep pole, the counterweight hung on its short (left) end, the long end high over the water
    pole = "M18,140 L232,40"
    p.tube(pole, "#b08a52", 9)
    p.stroke("M18,138 L232,38", shade("#b08a52", .35), 2, .7)
    p.circle(84, 108, 5, IRON, width=1.4)
    cw = smooth([(14, 132), (40, 128), (50, 146), (44, 170), (26, 176), (8, 164), (6, 146)], t=.9)
    p.path(cw, "#8c6a4a")
    speckle(p, cw, (6, 128, 50, 176), 10, 3, shade("#8c6a4a", -.25), seed=7)
    rope(p, "M14,134 L30,124 L44,132", 3)
    rope(p, "M230,42 L224,166", 3)
    bk = smooth([(206, 166, 0), (242, 166, 0), (236, 196), (212, 196)], t=.4)
    p.path(bk, "#9a6a3c")
    planks(p, bk, (206, 166, 242, 196), 3, "#9a6a3c", vertical=True)
    p.tube("M208,166 C210,150 238,150 240,166", IRON, 2.6, width=1)
    p.raw("</g>")


@A("dog-collar", "Dog collar and lead", "-", "dog collar", "a studded red leather dog collar, buckled, with a lead clipped to its ring and looping up to a hand loop")
def dog_collar(p):
    p.shadow(128, 160)
    lt = "#b8322a"
    # the back half of the collar ring (darker), the lead, then the front half with studs and buckle
    p.path(arc_d(128, 176, 76, 34, 180, 360), "none", line=outline(lt), width=26)
    p.path(arc_d(128, 176, 76, 34, 180, 360), "none", line=shade(lt, -.3), width=20)
    lead = "M128,210 C120,160 76,130 92,84 C100,64 114,60 124,60"
    p.tube(lead, "#2f5d8a", 8, width=1.6)
    dashed(p, lead, shade("#2f5d8a", .4), 1.2, "3 3")
    p.tube(oval_d(140, 40, 22, 22), "#2f5d8a", 8, width=1.6)
    p.path(arc_d(128, 176, 76, 34, 0, 180), "none", line=outline(lt), width=26)
    p.path(arc_d(128, 176, 76, 34, 0, 180), "none", line=lt, width=20)
    p.path(arc_d(128, 170, 76, 32, 20, 160), "none", line=shade(lt, .3), width=3, opacity=.7)
    studs = []
    for i in range(9):
        a = math.radians(18 + 144 * i / 8)
        studs.append((128 + 76 * math.cos(a), 176 + 34 * math.sin(a)))
    for x, y in studs:
        if abs(x - 128) < 12: continue
        p.circle(x, y, 4, "#dfe3e8", width=1.5)
    p.path(rect_d(52, 168, 22, 26, 3), "none", line="#d4a845", width=4)
    p.circle(128, 218, 9, "none", line="#c9ced4", width=4)
    p.path(rect_d(122, 200, 12, 16, 3), "#c9ced4", width=1.6)


@A("woodpile", "Woodpile", "items/furniture/woodpile", "firewood", "split logs stacked end-on, and a chopping block with an axe in it")
def woodpile(p):
    p.shadow(120, 236)
    R = random.Random(11)
    bark, wood = "#6e4a2e", "#e2b87c"
    # the stack: offset rows of log ends of a few sizes -- round billets and split quarters -- the top uneven
    rows = [(216, 6, 0), (188, 6, 9), (160, 5, 2), (132, 4, 14), (106, 2, 30)]
    barks, faces, rings = [], [], []
    for y, n, x0 in rows:
        x = 12 + x0
        for i in range(n):
            r = R.choice((12, 13, 15, 16))
            cx = x + r
            k = R.random()
            if k < .35:   # a split quarter: the bark on the round back, the two split faces showing
                d = smooth([(cx - r, cy_ := y + r * .9, 0), (cx + r, cy_, 0), (cx + r * .8, y - r * .1), (cx, y - r, 0)], t=.9)
                barks.append(d)
                faces.append(poly([(cx - r + 4, cy_ - 3), (cx + r - 4, cy_ - 3), (cx, y - r + 6)]))
                rings.append("M%s,%s L%s,%s" % (f(cx - 2), f(cy_ - 4), f(cx + 1), f(y - r + 10)))
            else:
                ry = r * R.uniform(.85, 1)
                barks.append(oval_d(cx, y, r, ry))
                faces.append(oval_d(cx + 1, y + 1, r * .75, ry * .72))
                rings.append(oval_d(cx + 2, y + 2, r * .35, ry * .32))
            x += 2 * r + R.uniform(1, 3)
    p.path(" ".join(barks), bark, width=2.2)
    p.path(" ".join(faces), wood, line=False)
    p.path(" ".join(rings), "none", line=shade(wood, -.3), width=1.3)
    # the chopping block and the axe
    blk = lathe_d([(178, 26), (232, 28)], cx=218, tilt=.3)
    p.path(blk, bark)
    with p.clip(blk):
        p.stroke(" ".join("M%s,180 v60" % f(196 + 8 * i) for i in range(6)), shade(bark, -.3), 1.6, .7)
    p.path(oval_d(218, 178, 26, 8), wood)
    p.path(oval_d(218, 178, 14, 4), "none", line=shade(wood, -.25), width=1.2)
    with placed(p, 196, 140, -30, 120):
        wood_handle(p, 30, 120, 10, 12, HICKORY)
    head = poly([(210, 162), (230, 172), (224, 186), (206, 182)])
    forged(p, head, (204, 160, 232, 188), IRON, seed=2, marks=3)
    p.path(poly([(226, 174), (230, 172), (226, 184), (224, 186)]), "#c9ced4", width=1.4)


# ======================================================================================================================
# spinning, weaving, pottery, painting, glass, sewing
# ======================================================================================================================
@A("spinning-wheel", "Spinning wheel", "items/furniture/spinning-wheel", "-", "a treadle spinning wheel: a slanted bench on turned legs, the big spoked wheel, the drive band to the flyer and bobbin, a treadle")
def spinning_wheel(p):
    p.shadow(128, 220)
    wood = "#a8743e"
    # legs and treadle
    for a, b in (((60, 160), (40, 230)), ((200, 150), (226, 230)), ((150, 152), (160, 222))):
        p.path(capsule_d(a, b, 10, 8), shade(wood, -.15), width=2.2)
    p.path(poly([(90, 214), (176, 206), (178, 214), (92, 222)]), wood, width=2.2)
    p.tube("M168,210 L172,128", shade(wood, -.25), 3, width=1.2)                         # the footman to the crank
    # the bench
    beam(p, (30, 166), (226, 146), 16, wood)
    # the uprights holding the wheel, the wheel itself
    beam(p, (152, 150), (148, 100), 10, shade(wood, -.1), grain=False)
    beam(p, (192, 146), (188, 100), 10, shade(wood, -.1), grain=False)
    spoked(p, 170, 90, 62, 12, wood=wood, tyre=shade(wood, -.25), felloe=7, hub=9, bolts=False)
    p.tube("M170,90 L172,128", IRON, 3, width=1)
    # the mother-of-all: maidens and the flyer with its bobbin of wool, the drive band
    beam(p, (44, 164), (44, 104), 8, wood, grain=False)
    beam(p, (84, 160), (84, 104), 8, wood, grain=False)
    beam(p, (34, 106), (96, 106), 10, wood, grain=False)
    p.path(oval_d(64, 96, 18, 10), "#f0e8d6", width=2)                                    # the bobbin of yarn
    p.tube("M38,96 L92,96", IRON_L, 3, width=1.2)
    p.path(poly([(42, 96), (52, 82), (76, 82), (86, 96), (80, 96), (72, 86), (56, 86), (48, 96)]), shade(wood, .1), width=1.6)
    p.circle(92, 96, 6, shade(wood, -.2), width=1.6)
    p.stroke("M92,90 L170,28 M92,102 L170,152", "#e8dcc4", 1.6)
    p.stroke("M38,96 C28,98 24,106 22,114", "#f0e8d6", 2)
    p.path(smooth([(12, 114), (24, 108), (32, 120), (22, 130), (10, 126)], t=.9), "#f4eee0", width=1.6)


@A("distaff", "Distaff and spindle", "items/tools/distaff", "spindle", "a distaff dressed with a cloud of wool, ribbon tied, and a drop spindle hanging from the thread, a cop of yarn on it")
def distaff(p):
    p.shadow(100, 100)
    wood = "#b5834e"
    p.tube("M70,232 L100,40", wood, 9)
    p.stroke("M68,226 L97,46", shade(wood, .35), 2, .7)
    p.path(oval_d(70, 228, 16, 5), shade(wood, -.2), width=2)
    # the wool wrapped high on the staff, a ribbon criss-crossing it
    wool = smooth([(96, 28), (122, 40), (126, 72), (120, 110), (104, 128), (84, 124), (76, 96), (78, 58), (84, 34)], t=.9)
    p.path(wool, "#f4eee0")
    with p.clip(wool):
        p.stroke(" ".join("M%s,%s q10,-6 20,0" % (f(78 + (i % 3) * 14), f(40 + i * 10)) for i in range(9)), shade("#f4eee0", -.18), 1.6)
    p.stroke("M80,50 L124,82 M78,90 L122,60 M84,118 L118,96", "#c0392b", 3)
    p.circle(100, 26, 5, "#c0392b", width=1.4)
    # the yarn drawn out and twisted, down to the spindle; the spindle: a shaft, a cop of yarn, the whorl at the foot
    p.stroke("M122,96 C150,104 170,110 178,120", "#e8dcc4", 1.8)
    p.stroke("M178,120 C180,126 178,130 180,136", "#e8dcc4", 1.4)
    p.tube("M180,128 L180,226", "#8a6036", 5, width=1.6)
    cop = smooth([(180, 140), (192, 152), (194, 176), (186, 196), (180, 198), (174, 196), (166, 176), (168, 152)], t=.9)
    p.path(cop, "#efe4cc")
    hatch(p, cop, [(164, 146 + 5 * i, 196, 142 + 5 * i) for i in range(12)], shade("#efe4cc", -.25), 1.1, .8)
    p.path(oval_d(180, 208, 18, 6), "#9a6a3c", width=2)
    p.path(rect_d(162, 208, 36, 5), shade("#9a6a3c", -.25), width=1.6)


@A("upright-loom", "Warp-weighted loom", "items/furniture/upright-loom", "loom", "the ancient upright loom: two leaning posts and a cloth beam, the warp hanging in bunches to rows of clay loom weights")
def upright_loom(p):
    p.shadow(128, 220)
    wood = "#9a6a3c"
    p.path(capsule_d((40, 232), (58, 20), 12, 10), shade(wood, -.15), width=2.4)
    p.path(capsule_d((216, 232), (198, 20), 12, 10), shade(wood, -.15), width=2.4)
    # the woven cloth at the top, rolled on the beam; the hanging warp below it; the shed rod and heddle bar
    cloth = poly([(62, 40), (194, 40), (194, 96), (62, 96)])
    p.path(cloth, "#c8553d")
    with p.clip(cloth):
        for i, c in enumerate(("#e8c66a", "#2f5d62", "#e8c66a")):
            p.rect(60, 54 + i * 14, 140, 5, c, line=False)
        p.stroke(" ".join("M%s,40 v60" % f(64 + 4 * i) for i in range(33)), shade("#c8553d", -.2), .8, .6)
    s = ""
    for i in range(32):
        x = 64 + 4.1 * i
        g = i // 4
        xb = 72 + g * 16
        s += "M%s,96 L%s,190 " % (f(x), f(xb))
    p.stroke(s, "#e8dcc4", 1.3)
    p.stroke(s, shade("#e8dcc4", -.35), .5, .6)
    beam(p, (46, 38), (210, 38), 14, wood)
    beam(p, (50, 120), (206, 120), 7, shade(wood, .1), grain=False)
    beam(p, (52, 146), (204, 146), 7, shade(wood, .1), grain=False)
    p.tube("M60,30 l-12,-10 M196,30 l12,-10", wood, 6)
    for g in range(8):
        x = 72 + g * 16
        p.circle(x, 202, 8, CLAY, width=2)
        p.circle(x, 202, 2.6, shade(CLAY, -.5), line=False)
        p.stroke("M%s,190 L%s,194" % (f(x), f(x)), "#e8dcc4", 1.5)


@A("floor-loom", "Floor loom", "items/furniture/floor-loom", "loom", "a treadle floor loom from the front: a box frame, the castle with two heddle shafts, the beater with its reed, striped cloth on the breast beam, treadles below")
def floor_loom(p):
    p.shadow(128, 236)
    wood = "#b5834e"
    dk = shade(wood, -.2)
    # far (back) frame, the warp from the back beam, the castle on top with the heddle shafts
    for x in (34, 222): p.path(rect_d(x - 6, 24, 12, 208, 2), dk, width=2.2)
    beam(p, (28, 30), (228, 30), 12, dk)
    beam(p, (48, 108), (208, 108), 8, wood, grain=False)
    warp = "".join("M%s,40 L%s,166 " % (f(60 + 4.4 * i), f(60 + 4.4 * i)) for i in range(32))
    p.stroke(warp, "#efe4cc", 1.1)
    for k, y in enumerate((44, 70)):
        fr = rect_d(54, y, 148, 22, 2)
        p.path(fr, "none", line=shade(wood, .1), width=5)
        p.path(fr, "none", line=outline(wood), width=1.2)
        p.stroke("".join("M%s,%s v22 " % (f(62 + 4.4 * i + 2.2 * k), f(y)) for i in range(0, 32, 2)), "#55585e", .9, .9)
    p.stroke("M80,36 v8 M176,36 v8 M80,66 v4 M176,66 v4", "#6b5a44", 1.6)
    # the beater swinging from above: two swords and the reed between its rails
    for x in (46, 210): p.path(rect_d(x - 4, 34, 8, 138, 2), wood, width=2)
    p.path(rect_d(42, 150, 172, 12, 3), wood, width=2)
    p.path(rect_d(42, 120, 172, 6, 2), wood, width=2)
    p.path(rect_d(52, 126, 152, 24), "#cfd3d6", width=1.6, opacity=.85)
    p.stroke("".join("M%s,126 v24 " % f(54 + 3.6 * i) for i in range(42)), "#8d949c", .8)
    # the woven cloth from the fell over the breast beam
    cl = poly([(56, 162), (200, 162), (204, 196), (52, 196)])
    p.path(cl, "#3f6a9a")
    with p.clip(cl):
        for i, c in enumerate(("#f0e2c0", "#c8553d", "#f0e2c0")):
            p.rect(40, 168 + i * 9, 180, 4, c, line=False)
    beam(p, (24, 196), (232, 196), 12, wood)
    # near posts, treadles and a crossbar
    for x in (22, 234): p.path(rect_d(x - 7, 120, 14, 112, 2), wood, width=2.2)
    for i in range(4):
        x = 92 + i * 20
        p.path(poly([(x, 214), (x + 12, 214), (x + 14, 230), (x - 2, 230)]), shade(wood, -.1), width=1.8)
    p.tube("M98,214 L98,92 M158,214 L158,92", "#6b5a44", 1.4, width=.6)
    beam(p, (22, 224), (234, 224), 8, dk, grain=False)


@A("potters-wheel", "Potter's wheel", "items/furniture/kick-wheel", "-", "a wooden kick wheel: a heavy flywheel near the floor, the shaft up to the wheel head with a wet clay pot on it, the seat at the back")
def potters_wheel(p):
    p.shadow(128, 230)
    wood = "#a8743e"
    # frame: back posts and seat, front posts
    for x in (32, 214):
        p.path(rect_d(x - 5, 120, 10, 110, 2), shade(wood, -.2), width=2)
    p.box(14, 112, 60, 10, 12, 8, wood)
    # the flywheel low down
    p.path(oval_d(128, 206, 82, 18), shade(STONE, -.25))
    p.path(oval_d(128, 198, 82, 18), STONE)
    p.path(oval_d(110, 194, 40, 7), shade(STONE, .25), line=False, opacity=.7)
    p.tube("M128,198 L128,124", IRON, 7, width=1.6)
    # the tray round the head, the head, the clay pot being thrown
    p.path(poly([(56, 124), (200, 124), (190, 140), (66, 140)]), wood, width=2.2)
    p.path(oval_d(128, 124, 72, 14), shade(wood, -.25))
    p.path(oval_d(128, 122, 64, 11), shade(wood, -.45), line=False)
    p.path(oval_d(128, 122, 38, 8), "#8d949c", width=2)
    clay = "#9b7a5e"
    vessel(p, [(70, 18), (84, 14), (98, 22), (110, 30), (120, 22)], clay, cx=128, inside=shade(clay, -.4), depth=.4)
    p.stroke("M104,90 Q128,94 152,90 M100,104 Q128,108 156,104", shade(clay, .3), 1.8, .7)
    for x in (32, 214):
        p.path(rect_d(x - 5, 140, 10, 92, 2), wood, width=2)
    beam(p, (24, 224), (222, 224), 8, wood, grain=False)


@A("kiln", "Pottery kiln", "-", "furnace", "a domed brick pottery kiln, front view: the arched fire mouth glowing, a vent at the crown, smoke; pots drying beside it")
def kiln(p):
    p.shadow(128, 240)
    br = "#b8653a"
    dome = smooth([(40, 232, 0), (40, 150), (60, 90), (100, 56), (128, 50), (156, 56), (196, 90), (216, 150), (216, 232, 0)], t=.9)
    p.path(dome, br)
    with p.clip(dome):
        s = ""
        for j in range(14):
            y = 228 - j * 13
            s += "M20,%s H236 " % f(y)
            for i in range(14):
                x = 30 + i * 16 + (8 if j % 2 else 0)
                s += "M%s,%s v13 " % (f(x), f(y - 13))
        p.stroke(s, shade(br, -.4), 1.4, .7)
        p.path(smooth([(160, 50), (220, 110), (230, 240), (184, 240), (180, 140)], t=.8), shade(br, -.25), line=False, opacity=.5)
        p.path(smooth([(64, 120), (90, 74), (110, 62), (94, 100), (82, 150)], t=.8), shade(br, .3), line=False, opacity=.5)
    # the fire mouth: a brick arch, the fire inside
    mo = smooth([(96, 232, 0), (96, 186), (128, 164), (160, 186), (160, 232, 0)], t=.9)
    p.path(mo, "#2a1a14")
    with p.clip(mo):
        flame(p, 116, 232, 22, 46)
        flame(p, 140, 232, 20, 40)
        p.rect(96, 222, 64, 12, "#ffcb52", line=False, opacity=.8)
    p.path(arc_d(128, 200, 38, 40, 180, 360), "none", line=shade(br, .1), width=9)
    p.path(arc_d(128, 200, 38, 40, 180, 360), "none", line=outline(br), width=1.4)
    p.path(oval_d(128, 52, 16, 6), "#2a1a14", width=2.4)
    for i, (x, y) in enumerate(((132, 42), (140, 30), (132, 19))):
        p.path(oval_d(x, y, 10 + i * 3, 7 + i * 2), "#b5bbc2", line=False, opacity=.7 - .15 * i)
    for x, h, c in ((27, 34, "#c98a5a"), (231, 26, "#b87a4a")):
        vessel(p, [(G - h, 8), (G - h + 6, 10), (G - h * .5, 14), (G - 2, 9)], c, cx=x, inside=shade(c, -.4))


@A("easel", "Easel", "-", "easel", "a wooden tripod easel holding a canvas with a painted landscape on its ledge, the back leg behind")
def easel(p):
    p.shadow(128, 190)
    wood = "#b5834e"
    p.path(capsule_d((128, 30), (176, 230), 9, 9), shade(wood, -.3), width=2)                # back leg
    p.path(capsule_d((112, 14), (52, 232), 11, 11), wood, width=2.2)
    p.path(capsule_d((144, 14), (204, 232), 11, 11), wood, width=2.2)
    p.path(capsule_d((128, 8), (128, 200), 10, 10), shade(wood, .08), width=2.2)
    # the canvas: a stretched frame with a little landscape, the ledge under it, the top clamp
    cv = rect_d(62, 34, 132, 104)
    p.path(cv, "#f6f1e4", width=2.4)
    with p.clip(rect_d(68, 40, 120, 92)):
        p.rect(60, 30, 140, 110, "#a9d0e6", line=False)
        p.circle(160, 64, 12, "#f2c14e", line=False)
        p.shape([(60, 110), (96, 84), (130, 100), (160, 86), (200, 104), (200, 140), (60, 140)], "#6fa75a", line=False)
        p.shape([(60, 124), (110, 112), (200, 126), (200, 140), (60, 140)], "#4f8a4a", line=False)
        p.path(poly([(84, 104), (92, 86), (100, 104)]), "#3d6e3c", line=False)
    p.path(cv, "none", line=outline("#f6f1e4"), width=2.4)
    p.path(rect_d(104, 24, 48, 12, 2), wood, width=2)
    p.box(52, 140, 152, 9, 8, 6, wood)
    p.path(rect_d(104, 186, 48, 8, 2), wood, width=1.8)
    # a few brushes and a tube on the ledge
    p.stroke("M180,138 L196,112", "#c0392b", 2.6)
    p.stroke("M172,138 L180,110", "#2f5d8a", 2.6)


@A("palette", "Palette", "-", "palette", "a painter's kidney-shaped wooden palette with a thumb hole, dabs of paint round its edge, two brushes")
def palette(p):
    p.shadow(128, 200, y=G - 10, opacity=.14)
    wood = "#d2a06a"
    o = smooth([(40, 120), (60, 66), (120, 44), (190, 56), (230, 100), (224, 156), (186, 196), (124, 206), (74, 190), (64, 168), (92, 160),
                (98, 138), (80, 126), (54, 140)], t=.9)
    th = oval_d(74, 150, 13, 10, -20)
    eo(p, o + " " + th, wood, width=2.6)
    with p.clip(o):
        p.path(smooth([(150, 210), (230, 160), (240, 220)], t=.8), shade(wood, -.2), line=False)
        p.stroke("M70,84 Q140,50 214,90 M100,190 Q180,190 220,140", shade(wood, -.25), 1.3, .6)
    for x, y, c in ((88, 92, "#ffffff"), (122, 72, "#f2c14e"), (158, 70, "#e07b2c"), (192, 88, "#c0392b"), (208, 126, "#7d3a8c"),
                    (196, 162, "#2f5d8a"), (160, 184, "#3f8a4f"), (120, 186, "#5a3a22")):
        p.shape([(x - 9, y), (x - 4, y - 8), (x + 6, y - 7), (x + 10, y + 1), (x + 3, y + 8), (x - 6, y + 7)], c, width=1.8)
        p.path(oval_d(x - 2, y - 3, 3, 2), "#ffffff", line=False, opacity=.6)
    p.path(smooth([(130, 120), (150, 112), (176, 124), (160, 142), (134, 140)], t=.9), mix("#2f5d8a", "#ffffff", .3), width=1.8)
    # brushes through the thumb hole
    for (a, b, c) in (((20, 196), (150, 104), "#2f3034"), ((30, 206), (166, 120), "#a83a2e")):
        p.path(capsule_d(a, b, 5, 7), c, width=1.6)
        ux, uy = (b[0] - a[0]) / 158, (b[1] - a[1]) / 158
        p.path(capsule_d(b, (b[0] + ux * 16, b[1] + uy * 16), 7, 7), "#c9ced4", width=1.4)
        p.path(smooth([(b[0] + ux * 16 - 3, b[1] + uy * 16 + 3), (b[0] + ux * 30, b[1] + uy * 30, 0), (b[0] + ux * 16 + 3, b[1] + uy * 16 - 3)], t=.8), "#3a2a1c", width=1.4)


@A("paintbrush", "Paintbrush", "-", "paintbrush", "an artist's round brush: a long slim lacquered handle, a crimped metal ferrule and a pointed tuft dipped in paint")
def paintbrush(p):
    tool_shadow(p, 128, 170)
    L = 236
    with placed(p, 128, 128, 40, L):
        h = smooth([(-7, 64, 0), (7, 64, 0), (9, 100), (6, 200), (4, 234), (0, 236), (-4, 234), (-6, 200), (-9, 100)], t=.7)
        p.path(h, "#b8322a")
        band(p, h, -5, -2, WHITE, .55)
        p.path(rect_d(-6, 218, 12, 18, 5), "#2f3034", width=1.6)
        fe = rect_d(-8, 30, 16, 36, 2)
        metal(p, fe, "#c9ced4", -5, -1)
        p.stroke("M-8,58 h16 M-8,62 h16", STEEL_D, 1.4)
        tuft = smooth([(-8, 32, 0), (-9, 18), (-4, 6), (0, 0, 0), (4, 6), (9, 18), (8, 32, 0)], t=.8)
        p.path(tuft, "#5a3a22")
        with p.clip(tuft):
            p.path(smooth([(-12, 16), (0, 20), (12, 14), (12, -4), (-12, -4)], t=.6), "#2f6fb5", line=False)
            p.stroke("M-3,30 L-1,6 M3,30 L1,8", shade("#5a3a22", .35), 1, .7)


@A("glassblowing-pipe", "Glassblower's pipe", "-", "glassblower", "the long steel blowpipe: a wooden grip at the mouth end, a glowing bulb of molten glass gathered on the far end")
def glassblowing_pipe(p):
    tool_shadow(p, 128, 200, op=.1)
    pipe = ((24, 222), (176, 82))
    p.path(capsule_d(*pipe, 8, 8), "#8d949c", width=2)
    p.stroke("M26,218 L174,82", WHITE, 1.6, .6)
    p.path(capsule_d((18, 228), (24, 222), 10, 10), "#55585e", width=1.6)
    gr = capsule_d((34, 212), (84, 166), 14, 14)
    p.path(gr, "#9a6a3c", width=2)
    hatch(p, gr, [(30 + 8 * i, 220 - 8 * i, 40 + 8 * i, 230 - 8 * i) for i in range(0)], WOOD_D)
    p.stroke("M40,212 L84,172", shade("#9a6a3c", .3), 2, .6)
    # the glow: a soft halo, then the bulb (orange to yellow at its heart)
    p.path(oval_d(200, 62, 50, 46), "#ffb347", line=False, opacity=.25)
    p.path(oval_d(200, 62, 40, 37), "#ffcf6a", line=False, opacity=.3)
    bulb = smooth([(168, 86), (172, 64), (190, 40), (214, 36), (232, 52), (234, 78), (218, 96), (192, 98)], t=.9)
    p.path(bulb, "#f07a22", line="#a8401a")
    with p.clip(bulb):
        p.path(oval_d(206, 64, 22, 20), "#ffb03a", line=False)
        p.path(oval_d(210, 60, 11, 10), "#ffe08a", line=False)
    p.path(oval_d(194, 52, 6, 4, -40), "#ffffff", line=False, opacity=.6)


@A("dress-form", "Dressmaker's dummy", "items/furniture/dress-form", "mannequin", "a padded linen torso with seam lines and a neck cap, on a turned pole and a three-footed stand")
def dress_form(p):
    p.shadow(128, 150)
    wood = "#8a5532"
    for a, b in (((128, 206), (64, 230)), ((128, 206), (192, 230)), ((128, 206), (140, 222))):
        p.path(capsule_d(a, b, 10, 9), wood, width=2.2)
    p.path(oval_d(128, 204, 12, 6), shade(wood, -.15), width=2)
    p.path(capsule_d((128, 150), (128, 204), 10, 12), wood, width=2.2)
    p.path(rect_d(120, 160, 16, 8, 2), "#c9a23e", width=1.6)
    lin = "#e8dcc4"
    t = smooth([(116, 22, 0), (140, 22, 0), (142, 34), (176, 44), (186, 60), (180, 80), (176, 100), (166, 118), (162, 130), (174, 146), (176, 156, 0),
                (80, 156, 0), (82, 146), (94, 130), (90, 118), (80, 100), (76, 80), (70, 60), (80, 44), (114, 34)], t=.8)
    p.path(t, lin)
    with p.clip(t):
        p.path(smooth([(150, 20), (200, 40), (200, 170), (150, 170), (160, 120), (170, 80)], t=.8), shade(lin, -.15), line=False)
        p.stroke("M106,40 C100,80 112,110 104,156 M150,40 C156,80 144,110 152,156 M128,36 V156", shade(lin, -.3), 1.4, .8)
        dashed(p, "M76,118 C110,126 146,126 180,118", "#c0392b", 1.6, "4 3")
    p.path(oval_d(128, 22, 13, 5), "#c9a23e", width=2)
    p.path(rect_d(124, 8, 8, 12, 2), "#c9a23e", width=1.6)
    # a few pins and a tape draped over the shoulder
    for x, y in ((92, 70), (164, 66), (136, 100)):
        p.stroke("M%s,%s l5,-5" % (x, y), "#8d949c", 1.4); p.circle(x + 5, y - 5, 2.2, "#c0392b", width=1)
    p.tube("M150,36 C166,40 172,70 166,96", "#f2c14e", 5, width=1.2)


@A("oil-press", "Olive press", "items/tools/olive-press", "-", "a wooden screw press: a heavy frame, the big screw turned by a bar, the plate pressing a stack of mats, oil running from the stone basin into a jar")
def oil_press(p):
    p.shadow(128, 236)
    wood = "#8a5a32"
    # the stone basin with its spout
    bs = lathe_d([(170, 98), (214, 92)], cx=118, tilt=.25)
    p.path(bs, STONE)
    with p.clip(bs): p.path(poly([(160, 160), (230, 160), (230, 230), (180, 230)]), shade(STONE, -.2), line=False)
    p.path(oval_d(118, 170, 98, 22), shade(STONE, .2))
    p.path(oval_d(118, 170, 84, 17), "#c9a23e", line=shade("#c9a23e", -.4), width=1.6)
    p.path(poly([(206, 180), (232, 186), (232, 194), (206, 196)]), STONE, width=2)
    p.stroke("M230,192 C234,200 234,206 232,212", "#c9a23e", 4)
    vessel(p, [(206, 12), (214, 18), (226, 16), (232, 10)], CLAY, cx=230, inside=shade(CLAY, -.45), contents="#c9a23e")
    # the frame posts and the head beam
    for x in (30, 196): p.path(rect_d(x, 20, 16, 160), shade(wood, -.1), width=2.4)
    beam(p, (20, 40), (216, 40), 26, wood)
    # the mats stacked on the basin bed, the pressing plate
    for i in range(5):
        y = 162 - i * 12
        p.path(oval_d(118, y, 48, 8), "#c8a46a" if i % 2 else "#b58e52", width=2)
        p.stroke("M74,%s h88" % f(y + 1), shade("#b58e52", -.35), 1, .7)
    p.box(64, 98, 108, 12, 0, 0, OAK)
    # the screw from the beam down to the plate, the turning bar through it
    sc = rect_d(108, 52, 20, 46, 3)
    p.path(sc, "#b5834e", width=2)
    with p.clip(sc):
        p.stroke(" ".join("M100,%s L136,%s" % (f(54 + 7 * i), f(48 + 7 * i)) for i in range(8)), shade("#b5834e", -.45), 2.4)
    p.path(rect_d(104, 10, 28, 20, 3), "#b5834e", width=2)
    beam(p, (40, 26), (210, 13), 9, "#b08a52", grain=False)


# ======================================================================================================================
# water, wind and the yard
# ======================================================================================================================
def paddle_wheel(p, cx, cy, r, n=12, wood=OAK, a0=0.0, buckets=True):
    """a mill's water wheel side-on: a double rim, spokes, paddles standing out round the rim"""
    pads = []
    for i in range(n * 2 if buckets else n):
        a = a0 + 2 * math.pi * i / (n * 2 if buckets else n)
        c, s = math.cos(a), math.sin(a)
        r0, r1 = r - 4, r + 12
        pads.append(poly([(cx + r0 * c - 4 * s, cy + r0 * s + 4 * c), (cx + r1 * c - 4 * s, cy + r1 * s + 4 * c),
                          (cx + r1 * c + 4 * s, cy + r1 * s - 4 * c), (cx + r0 * c + 4 * s, cy + r0 * s - 4 * c)]))
    p.path(" ".join(pads), shade(wood, -.1), width=2)
    spoked(p, cx, cy, r, n, wood=wood, tyre=shade(wood, -.3), felloe=r * .12, hub=r * .16, a0=a0, bolts=False)
    p.circle(cx, cy, r * .62, "none", line=outline(wood), width=7)
    p.circle(cx, cy, r * .62, "none", line=shade(wood, -.05), width=4)


@A("water-wheel", "Water wheel", "-", "watermill", "an overshot wooden water wheel: water pouring from a wooden chute onto its paddles, the axle on a stone pier, the tail race below")
def water_wheel(p):
    water(p, rect_d(8, 210, 240, 24, 12), WATER, (14, 214, 242, 230))
    p.path(rect_d(104, 104, 40, 128, 2), STONE)
    speckle(p, rect_d(104, 104, 40, 128, 2), (104, 104, 144, 232), 10, 4, shade(STONE, -.2), seed=3)
    paddle_wheel(p, 128, 128, 84, 12, OAK, a0=.1)
    p.circle(128, 128, 9, IRON, width=2)
    # the chute (flume) from the left over the top, water spilling onto the wheel's right side
    p.path(poly([(10, 20), (150, 26), (150, 40), (10, 34)]), shade(OAK, -.1))
    planks(p, poly([(10, 20), (150, 26), (150, 40), (10, 34)]), (10, 20, 150, 40), 2, OAK)
    p.path(rect_d(14, 34, 10, 196, 2), shade(OAK, -.25), width=2)
    fall = smooth([(150, 30), (166, 34), (196, 60), (218, 110), (226, 160), (214, 214, 0), (196, 214, 0), (204, 160), (198, 110), (180, 70), (150, 42)], t=.8)
    p.path(fall, "#7fc0e6", line=False, opacity=.85)
    p.stroke("M160,38 C186,60 206,100 210,160 M170,44 C192,70 200,110 202,170", "#ffffff", 2, .7)
    for x, y, r in ((196, 216, 10), (218, 214, 8), (176, 220, 7), (234, 220, 6)):
        p.path(oval_d(x, y, r, r * .6), "#eef6fb", line=False, opacity=.9)


@A("windmill", "Windmill", "architecture/windmill", "windmill", "a post mill: a weatherboarded body with a gabled roof on a central post and trestle, four lattice sails, the tail pole and ladder at the back")
def windmill(p):
    p.shadow(128, 200)
    p.raw('<g transform="translate(128 232) scale(.88) translate(-128 -232)">')
    wood = "#b08a5a"
    # the trestle and post
    for a, b in (((128, 150), (70, 226)), ((128, 150), (186, 226))):
        p.path(capsule_d(a, b, 10, 10), shade(wood, -.25), width=2.2)
    beam(p, (56, 224), (200, 224), 10, shade(wood, -.2), grain=False)
    p.path(rect_d(120, 140, 16, 90, 2), shade(wood, -.12), width=2.2)
    # ladder and tail pole at the back (left)
    p.path(capsule_d((92, 150), (28, 226), 6, 6), WOOD_D, width=1.8)
    p.path(capsule_d((104, 150), (42, 228), 6, 6), WOOD_D, width=1.8)
    p.stroke(" ".join("M%s,%s l14,1" % (f(92 - 64 * t), f(150 + 76 * t)) for t in (.15, .3, .45, .6, .75, .9)), WOOD_D, 3)
    # the body: weatherboarding, a little door and window, the gable roof
    bd = rect_d(84, 66, 88, 86, 2)
    p.path(bd, "#e8dcc4")
    with p.clip(bd):
        p.stroke(" ".join("M80,%s H176" % f(74 + 9 * i) for i in range(10)), shade("#e8dcc4", -.25), 1.4)
        p.path(poly([(150, 60), (180, 60), (180, 160), (150, 160)]), shade("#e8dcc4", -.18), line=False, opacity=.8)
    p.path(rect_d(96, 118, 20, 34, 2), "#7a4f2a", width=2)
    p.path(rect_d(140, 84, 14, 14, 1), "#3a4a58", width=1.8)
    roof = poly([(78, 68), (128, 34), (178, 68)])
    p.path(roof, "#7a5a3a")
    p.stroke("M92,58 L164,58 M106,48 L150,48", shade("#7a5a3a", -.35), 1.4)
    # sails: four lattice frames on whips round the hub high on the front
    hx, hy = 128, 70
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        p0, p1 = (hx + ux * 10, hy + uy * 10), (hx + ux * 112, hy + uy * 112)
        q = [(hx + ux * 30, hy + uy * 30), (hx + ux * 110, hy + uy * 110), (hx + ux * 110 + nx * 26, hy + uy * 110 + ny * 26), (hx + ux * 30 + nx * 22, hy + uy * 30 + ny * 22)]
        sl = poly(q)
        p.path(sl, "#f4eedc", width=2, opacity=.95)
        with p.clip(sl):
            s = ""
            for i in range(1, 9):
                t = 30 + 80 * i / 9
                s += "M%s,%s l%s,%s " % (f(hx + ux * t), f(hy + uy * t), f(nx * 30), f(ny * 30))
            s += "M%s,%s L%s,%s" % (f(q[0][0] + nx * -11 + nx * 22), f(q[0][1] + ny * 11), f(q[1][0] + nx * 13), f(q[1][1] + ny * 13))
            p.stroke(s, "#7a5a3a", 1.8)
        p.path(sl, "none", line="#5a3e26", width=2)
        p.path(beam_d(p0, p1, 7), "#6e4a2e", width=1.8)
    p.circle(hx, hy, 9, "#5a3e26", width=2)
    p.circle(hx, hy, 3, IRON_L, line=False)
    p.raw("</g>")


@A("watermill", "Watermill", "architecture/village/watermill", "watermill", "a stone mill house with a tiled roof, its undershot water wheel turning in the mill stream at the side")
def watermill(p):
    water(p, rect_d(130, 204, 118, 34, 12), WATER, (136, 208, 240, 230))
    p.shadow(80, 160)
    st = "#c9bfae"
    # the house: stone walls, a small window and a door, a steep red-tiled roof, a chimney
    wl = rect_d(14, 110, 150, 122)
    p.path(wl, st)
    with p.clip(wl):
        R = random.Random(2)
        s = []
        for j in range(6):
            y = 112 + j * 20
            x = 14 - R.uniform(0, 18)
            while x < 166:
                w = R.uniform(26, 38)
                s.append(rect_d(x, y, w - 2, 18, 4)); x += w
        p.path(" ".join(s), shade(st, .1), line=shade(st, -.35), width=1.2)
        p.path(poly([(120, 100), (170, 100), (170, 240), (120, 240)]), shade(st, -.2), line=False, opacity=.6)
    p.path(rect_d(36, 172, 30, 60, (14, 14, 0, 0)), "#7a4f2a", width=2.4)
    planks(p, rect_d(36, 172, 30, 60), (36, 172, 66, 232), 3, "#7a4f2a", vertical=True)
    for x in (84, 124):
        p.path(rect_d(x, 136, 22, 22, 2), "#3a4a58", width=2.2)
        p.stroke("M%s,136 v22 M%s,147 h22" % (f(x + 11), f(x)), "#e8dcc4", 2)
    p.path(rect_d(120, 34, 16, 40), "#9a8a7a", width=2)
    roof = poly([(4, 114), (52, 40), (126, 40), (176, 114)])
    p.path(roof, "#b5533a")
    with p.clip(roof):
        p.stroke(" ".join("M0,%s H180" % f(50 + 10 * i) for i in range(7)), shade("#b5533a", -.35), 1.5)
        p.stroke(" ".join("M%s,40 l-6,80" % f(20 + 12 * i) for i in range(14)), shade("#b5533a", -.25), 1, .6)
    # the wheel at the gable end, its lower part in the stream
    paddle_wheel(p, 190, 174, 40, 10, OAK, a0=.2)
    p.path(rect_d(178, 168, 14, 12, 3), IRON, width=1.6)
    p.circle(190, 174, 6, IRON, width=2)
    p.path(rect_d(140, 214, 108, 24, 12), WATER, line=False, opacity=.7)
    p.stroke("M150,220 h30 M200,226 h40 M168,232 h24", "#ffffff", 2, .7)


@A("well", "Well", "architecture/village/well", "well", "a round stone well with a little shingled roof on two posts, a windlass with a crank, the rope down to a bucket on the rim")
def well(p):
    p.shadow(128, 200)
    p.raw('<g transform="translate(128 232) scale(.9) translate(-128 -256)">')
    st = "#b5ab9a"
    wood = "#8a6036"
    for x in (52, 198): p.path(rect_d(x - 6, 50, 12, 120, 2), wood, width=2.2)
    roof = poly([(28, 64), (128, 18), (228, 64), (216, 70), (128, 32), (40, 70)])
    p.path(poly([(28, 64), (128, 18), (228, 64), (128, 34)]), "#7a5a3a")
    with p.clip(poly([(28, 64), (128, 18), (228, 64), (128, 34)])):
        p.stroke(" ".join("M0,%s H256" % f(30 + 8 * i) for i in range(6)), shade("#7a5a3a", -.35), 1.4)
    p.path(roof, shade("#7a5a3a", -.2), width=2)
    # the windlass roller, the crank, the rope and a bucket standing on the rim
    p.path(rect_d(52, 92, 146, 16, 6), "#a8743e", width=2)
    rope(p, "M90,100 h40", 14, ROPE, twist=True)
    p.tube("M198,100 L214,100 L214,124 L226,124", IRON, 4, width=1.4)
    rope(p, "M118,108 L118,150", 3)
    # the well: a stone drum seen a little from above (the dark water inside), its rim
    body = lathe_d([(150, 92), (232, 92)], cx=128, tilt=.26)
    p.path(body, st)
    with p.clip(body):
        R = random.Random(3)
        s = []
        for j in range(5):
            y = 152 + j * 17
            x = 30 - R.uniform(0, 20)
            while x < 226:
                w = R.uniform(28, 40)
                s.append(rect_d(x, y, w - 2, 15, 4)); x += w
        p.path(" ".join(s), shade(st, .08), line=shade(st, -.3), width=1.2)
        p.path(poly([(170, 140), (230, 140), (230, 240), (184, 240)]), shade(st, -.22), line=False, opacity=.7)
    p.path(oval_d(128, 150, 96, 24), shade(st, .15))
    p.path(oval_d(128, 150, 78, 17), "#26323a", line=False)
    bk = smooth([(100, 116, 0), (136, 116, 0), (132, 150), (104, 150)], t=.4)
    p.path(bk, "#9a6a3c")
    planks(p, bk, (100, 116, 136, 150), 3, "#9a6a3c", vertical=True)
    p.stroke("M101,126 h34 M102,142 h32", IRON, 2.4)
    p.tube("M102,116 C104,102 132,102 134,116", IRON, 2.4, width=1)
    p.raw("</g>")


@A("village-pump", "Hand pump", "items/furniture/village-pump", "pump", "a cast-iron village pump: a fluted column with a cap and knob, a long curved lever handle, the spout running into a stone trough")
def village_pump(p):
    p.shadow(128, 210)
    ir = "#2f4a3c"
    tr = rect_d(130, 196, 112, 36, 3)
    p.box(130, 196, 112, 36, 0, 0, STONE)
    p.path(rect_d(134, 192, 104, 8, 2), "#5a8fb4", width=1.6)
    # the column
    col = smooth([(88, 228, 0), (82, 214), (86, 200), (90, 80, 0), (130, 80, 0), (134, 200), (138, 214), (132, 228, 0)], t=.6)
    p.path(col, ir)
    with p.clip(col):
        p.stroke(" ".join("M%s,80 V214" % f(96 + 7 * i) for i in range(5)), shade(ir, .35), 2, .7)
        p.path(poly([(118, 70), (140, 70), (140, 230), (122, 230)]), shade(ir, -.3), line=False, opacity=.7)
    p.path(rect_d(78, 222, 64, 10, 2), ir, width=2.2)
    p.path(rect_d(84, 64, 52, 18, 4), ir, width=2.2)
    p.path(smooth([(90, 64, 0), (96, 46), (110, 40), (124, 46), (130, 64, 0)], t=.8), ir, width=2.2)
    p.circle(110, 36, 6, ir, width=2)
    # the spout
    p.path(smooth([(130, 112, 0), (172, 110), (184, 118), (186, 134, 0), (174, 134, 0), (170, 124), (130, 126, 0)], t=.6), ir, width=2.2)
    p.stroke("M180,136 L180,192", "#9ccbe8", 4, .9)
    # the lever handle: pivot on the column top, sweeping down to the left
    lv = smooth([(98, 72), (70, 64), (40, 72), (20, 92), (14, 112)], closed=False)
    p.tube(lv, ir, 9)
    p.stroke(lv, shade(ir, .35), 2, .7)
    p.circle(14, 116, 7, ir, width=2)
    p.circle(100, 72, 5, shade(ir, .3), width=1.6)


@A("kennel", "Kennel", "items/furniture/kennel", "kennel", "a wooden dog house, front view: a red gabled roof, plank walls, an arched doorway, a bowl and a bone")
def kennel(p):
    p.shadow(128, 220)
    wood = "#c49058"
    wl = poly([(44, 232), (212, 232), (212, 112), (128, 60), (44, 112)])
    p.path(wl, wood)
    planks(p, wl, (44, 60, 212, 232), 7, wood, vertical=True, seed=3)
    with p.clip(wl):
        p.path(poly([(40, 112), (220, 112), (220, 124), (40, 124)]), shade(wood, -.3), line=False, opacity=.6)
    door = smooth([(96, 232, 0), (96, 170), (128, 140), (160, 170), (160, 232, 0)], t=.9)
    p.path(door, "#2a201a", width=2.6)
    p.path(door, "none", line=shade(wood, -.15), width=6)
    p.path(door, "none", line=outline(wood), width=1.4)
    p.path(poly([(28, 120), (128, 46), (228, 120), (216, 128), (128, 66), (40, 128)]), "#b5332a")
    p.path(poly([(118, 52), (138, 52), (138, 60), (118, 60)]), shade("#b5332a", -.2), width=1.6)
    p.path(rect_d(112, 86, 32, 14, 4), "#e8dcc4", width=1.8)
    # bowl and a bone
    p.path(smooth([(170, 222), (226, 222), (220, 234, 0), (176, 234, 0)], t=.5), "#3f6aa3", width=2)
    p.path(oval_d(198, 222, 28, 5), shade("#3f6aa3", .2), width=1.6)
    p.path(oval_d(198, 222, 20, 3), "#8a5a32", line=False)
    p.path(capsule_d((30, 228), (64, 222), 6, 6), "#f4eee0", width=1.6)
    for x, y in ((30, 228), (64, 222)):
        p.circle(x - 2, y - 3, 4, "#f4eee0", width=1.4); p.circle(x + 2, y + 3, 4, "#f4eee0", width=1.4)


@A("dovecote", "Dovecote", "architecture/village/dovecote", "-", "a white pole dovecote: a little house on a tall post, tiers of arched holes with landing ledges, a pointed roof, doves")
def dovecote(p):
    p.shadow(128, 80)
    p.path(rect_d(120, 120, 16, 112, 2), "#8a6036", width=2.2)
    p.path(poly([(100, 232), (120, 212), (136, 212), (156, 232)]), shade("#8a6036", -.15), width=2)
    for s in (-1, 1):
        p.path(capsule_d((128 + s * 6, 150), (128 + s * 40, 124), 6, 6), "#8a6036", width=1.6)
    # the house: two tiers of holes, ledges, the roof
    wl = rect_d(76, 54, 104, 72, 2)
    p.path(wl, "#f4f0e6")
    with p.clip(wl):
        p.path(poly([(150, 40), (190, 40), (190, 140), (150, 140)]), shade("#f4f0e6", -.15), line=False)
    for row, y in enumerate((66, 98)):
        for i in range(3):
            x = 92 + i * 36
            p.path(smooth([(x - 8, y + 18, 0), (x - 8, y + 8), (x, y), (x + 8, y + 8), (x + 8, y + 18, 0)], t=.9), "#2a2522", width=2)
        p.path(rect_d(72, y + 18, 112, 6, 2), "#c49058", width=1.8)
    p.path(rect_d(70, 122, 116, 8, 2), "#c49058", width=2)
    p.path(poly([(64, 58), (128, 12), (192, 58)]), "#4f6a8a")
    p.stroke("M84,46 H172 M100,34 H156", shade("#4f6a8a", -.35), 1.4)
    p.circle(128, 10, 4, "#c9a23e", width=1.4)

    def dove(x, y, flip=1, c="#e9ecef"):
        with p.group("translate(%s %s) scale(%s 1)" % (x, y, flip)):
            p.path(smooth([(-14, 0), (-4, -8), (6, -8), (10, -14), (16, -12), (14, -6), (6, 4), (-10, 6), (-20, 4, 0)], t=.8), c, width=1.6)
            p.path(poly([(16, -12), (21, -11), (16, -9)]), "#e2a83a", width=1)
            p.circle(12, -11, 1.2, "#1d1a18", line=False)
            p.path(smooth([(-8, -4), (2, -4), (-6, 2)], t=.7), shade(c, -.15), width=1.2)
    dove(96, 96, 1); dove(168, 64, -1, "#b8bfc8")
    with p.group("translate(214 92)"):
        p.path(smooth([(-16, 0), (0, -6), (16, 0), (4, 2)], t=.8), "#e9ecef", width=1.6)
        p.path(smooth([(-2, -2), (-14, -24), (6, -4)], t=.7), "#e9ecef", width=1.4)
        p.path(smooth([(2, -2), (14, -20, 0), (8, -2)], t=.7), shade("#e9ecef", -.12), width=1.4)


# ======================================================================================================================
# vehicles: carts and wagons, carriages, carried chairs, pulled and pedalled cabs
# ======================================================================================================================
def shaft(p, a, b, w=6, col=WOOD_D):
    p.path(capsule_d(a, b, w, w * .8), col, width=1.8)
    p.stroke("M%s,%s L%s,%s" % (f(a[0]), f(a[1] - w * .2), f(b[0]), f(b[1] - w * .2)), shade(col, .35), 1.4, .6)


def tophat(p, x, y, s=1.0, col="#26272b"):
    """a top hat on a vehiclelib.figure whose head is at (x, y)"""
    p.path(rect_d(x - 10 * s, y - 6 * s, 20 * s, 3.5 * s, 1.5 * s), col, width=1.4)
    p.path(rect_d(x - 6.5 * s, y - 20 * s, 13 * s, 15 * s, 1.5 * s), col, width=1.4)


def coachman(p, x, y, s=1.0, coat="#2f3a4a", hat="top", whip=None):
    """a seated driver, head at (x, y), facing right with the reins (and a whip) in his hands"""
    figure(p, x, y, s, shirt=coat, legs=False, hair="#4a3222", hat="cap" if hat == "cap" else None, hat_col="#4a3a2a")
    p.tube("M%s,%s L%s,%s L%s,%s" % (f(x - 2 * s), f(y + 26 * s), f(x + 10 * s), f(y + 27 * s), f(x + 12 * s), f(y + 40 * s)), "#3a3c48", 7 * s, width=1.3)
    arm(p, [(x, y + 11 * s), (x + 6 * s, y + 20 * s), (x + 14 * s, y + 18 * s)], coat, 5 * s)
    if hat == "top": tophat(p, x, y, s)
    if whip: p.stroke("M%s,%s L%s,%s Q%s,%s %s,%s" % (f(x + 14 * s), f(y + 18 * s), f(whip[0]), f(whip[1]), f(whip[0] + 20), f(whip[1] - 4), f(whip[0] + 30), f(whip[1] + 14)), "#2a2622", 1.4)
    return x + 14 * s, y + 18 * s


def reins(p, a, b, col="#3a2a1c"):
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(a[0]), f(a[1]), f((a[0] + b[0]) / 2), f(max(a[1], b[1]) + 8), f(b[0]), f(b[1])), col, 1.6)


def snow(p, y=G - 6):
    p.path(smooth([(-4, y + 4), (60, y - 2), (140, y + 2), (210, y - 3), (262, y + 2), (262, 252), (-4, 252)], t=.8), "#eef3f8", line="#b8c8d8", width=2)


@V("chariot", "Chariot", "-", "-", "a two-wheeled war chariot: an open car with a high curved front on one axle, a charioteer, the pole to a horse")
def chariot(p):
    p.shadow(128, 244)
    horse(p, 104, .72, col="#c9b49a", mane="#f4eee0", collar="#a8323a")
    shaft(p, (88, 186), (190, 160), 6, "#7a3a2a")
    # the charioteer standing in the car
    figure(p, 62, 96, 1.3, shirt="#d9c9a0", trousers="#d9c9a0", hat=None, hair="#3a2a1c")
    p.path(smooth([(52, 92, 0), (54, 80), (62, 76), (70, 80), (72, 92, 0)], t=.8), "#d4a845", width=1.8)
    p.path(poly([(62, 76), (60, 66), (66, 66)]), "#c0392b", width=1.2)
    arm(p, [(62, 112), (80, 118), (96, 114)], "#d9c9a0", 6.5)
    reins(p, (96, 114), (205, 136))
    # the car: the breastwork curving up at the front, open behind, the axle low
    car = smooth([(26, 172, 0), (96, 172, 0), (112, 150), (112, 118), (104, 112, 0), (96, 140), (78, 152), (30, 152, 0)], t=.6)
    p.path(car, "#a8323a")
    with p.clip(car):
        p.path(smooth([(96, 140), (108, 116), (114, 120), (110, 152), (100, 168)], t=.8), shade("#a8323a", -.25), line=False)
        p.stroke("M30,160 H100", GOLD, 3)
        p.circle(68, 162, 5, GOLD, width=1.4)
    p.path(car, "none", line=GOLD, width=2)
    p.path(car, "none", line=outline("#a8323a"), width=1)
    spoked(p, 60, 192, 40, 6, wood="#8a5a32", tyre="#5a4a3a", felloe=6, hub=8, bolts=False)


@V("roman-cart", "Ox cart", "items/components/cart-medium", "cart", "a two-wheeled ox cart: a slatted box on solid plank wheels, sacks in it, its pole yoked to an ox")
def roman_cart(p):
    p.shadow(128, 244)
    yp = ox(p, 120, .8, col="#9a8a78", yoke=OAK)
    shaft(p, (122, 172), (yp[0], yp[1] + 2), 7, OAK)
    # sacks, the slatted box, the wheel
    for x, y in ((46, 132), (84, 128)):
        p.path(smooth([(x - 20, 150), (x - 18, y), (x, y - 12), (x + 18, y), (x + 20, 150)], t=.8), "#d8c49a", width=2)
        p.stroke("M%s,%s l8,-4" % (f(x - 4), f(y - 6)), shade("#d8c49a", -.4), 2)
    bx = poly([(12, 140), (128, 140), (124, 176), (16, 176)])
    p.path(bx, OAK)
    with p.clip(bx):
        p.stroke(" ".join("M%s,140 V176" % f(26 + 16 * i) for i in range(7)), shade(OAK, -.4), 2.2)
        p.rect(0, 154, 140, 6, shade(OAK, -.15), line=outline(OAK), width=1.4)
    p.path(rect_d(8, 136, 124, 7, 2), shade(OAK, .12), width=2)
    disc_wheel(p, 66, 192, 38, "#a07040")


@V("hay-wagon", "Hay wagon", "items/components/cart-large", "cart", "a four-wheeled farm wagon with ladder sides, piled high with hay, a pitchfork stuck in the load")
def hay_wagon(p):
    p.shadow(128, 244)
    # the hay load overhanging the bed
    hay = smooth([(14, 150, 0), (8, 110), (24, 66), (70, 42), (140, 36), (200, 48), (236, 82), (242, 122), (234, 150, 0)], t=.9)
    p.path(hay, HAY)
    straw(p, hay, (8, 36, 242, 150), HAY, n=30, ang=10, spread=40, L=34, seed=4, w=1.8)
    with p.clip(hay):
        p.path(smooth([(150, 30), (250, 70), (250, 160), (170, 160), (200, 100)], t=.8), shade(HAY, -.2), line=False, opacity=.6)
    with placed(p, 190, 58, 20, 90):
        wood_handle(p, 20, 90, 6, 7, ASH, butt=1.0, swell=False)
        for x in (-6, 6): p.tube("M%s,0 L%s,20" % (x, x * .5), "#aeb5bc", 3, width=1.2)
    # the bed and its ladder side
    bed = poly([(20, 146), (230, 146), (226, 176), (24, 176)])
    p.path(bed, "#a8743e")
    with p.clip(bed):
        p.stroke(" ".join("M%s,146 V176" % f(36 + 18 * i) for i in range(11)), shade("#a8743e", -.4), 3)
    beam(p, (14, 146), (236, 146), 8, shade("#a8743e", .1), grain=False)
    beam(p, (20, 176), (230, 176), 8, "#8a5a32", grain=False)
    shaft(p, (198, 196), (240, 182), 7, "#8a5a32")
    p.path(rect_d(238, 172, 6, 20, 2), "#8a5a32", width=1.6)
    spoked(p, 62, 194, 36, 12, wood="#c0392b", tyre=IRON, felloe=6)
    spoked(p, 196, 204, 28, 10, wood="#c0392b", tyre=IRON, felloe=5)


@V("covered-wagon", "Covered wagon", "-", "cart", "a prairie schooner: a boat-shaped blue wagon box under a white canvas bonnet on hoops, red wheels, the tongue forward")
def covered_wagon(p):
    p.shadow(128, 244)
    can = CANVAS
    # the canvas bonnet flaring out at both ends, the hoops showing through, the puckered rear opening
    top = smooth([(30, 146, 0), (12, 88), (14, 64), (40, 50), (128, 44), (214, 50), (240, 64), (242, 88), (222, 146, 0)], t=.9)
    p.path(top, can)
    with p.clip(top):
        p.path(smooth([(150, 40), (250, 60), (250, 150), (170, 150), (190, 90)], t=.8), shade(can, -.12), line=False)
        p.stroke(" ".join("M%s,46 C%s,80 %s,120 %s,146" % (f(x), f(x + 2), f(x + 1), f(x)) for x in (64, 100, 136, 172, 206)), shade(can, -.28), 2)
    p.path(oval_d(26, 96, 10, 26), shade(can, -.35), width=2)
    p.path(oval_d(28, 96, 4, 14), "#3a2a1c", line=False)
    # the box: blue, boat-shaped (higher at the ends), a toolbox and a bucket
    bx = smooth([(22, 130, 0), (60, 142), (128, 146), (196, 142), (232, 130, 0), (220, 178, 0), (34, 178, 0)], t=.6)
    p.path(bx, "#3f6aa3")
    with p.clip(bx):
        p.stroke(" ".join("M%s,130 V180" % f(50 + 30 * i) for i in range(6)), shade("#3f6aa3", -.35), 2)
        p.rect(0, 166, 256, 12, shade("#3f6aa3", -.2), line=False)
    p.path(rect_d(100, 158, 40, 14, 2), "#8a5a32", width=1.8)
    p.path(smooth([(162, 180), (180, 180), (178, 198, 0), (164, 198, 0)], t=.4), "#9aa1a9", width=1.6)
    shaft(p, (190, 194), (240, 186), 7, "#a8323a")
    p.path(rect_d(238, 176, 6, 20, 2), "#a8323a", width=1.6)
    beam(p, (40, 182), (210, 182), 8, "#a8323a", grain=False)
    spoked(p, 64, 190, 42, 14, wood="#b5332a", tyre=IRON, felloe=6)
    spoked(p, 196, 202, 30, 12, wood="#b5332a", tyre=IRON, felloe=5)


@V("vardo", "Gypsy wagon", "-", "caravan", "a Romani vardo: a painted wooden living wagon, wider at the top, a curved roof with a stove pipe, carved scrolls, a porch and steps at the front, shafts")
def vardo(p):
    p.shadow(128, 244)
    grn, red, yel = "#2f6a4a", "#b5332a", "#e0b53c"
    shaft(p, (206, 176), (240, 168), 6, red)
    p.path(rect_d(238, 158, 6, 20, 2), red, width=1.6)
    # the body flaring out to the eaves, the curved roof and its mollicroft, the chimney
    bd = poly([(46, 178), (194, 178), (210, 82), (30, 82)])
    p.path(bd, grn)
    with p.clip(bd):
        p.stroke(" ".join("M%s,80 L%s,180" % (f(30 + 18 * i), f(46 + 15.6 * i)) for i in range(11)), shade(grn, -.3), 1.6)
        p.rect(0, 160, 256, 18, red, line=outline(red), width=1.4)
    for x in (48, 192):
        p.path(smooth([(x - 6, 178), (x, 150), (x + 6 if x < 100 else x - 14, 120), (x + 2 if x < 100 else x - 10, 100)], closed=False), "none", line=yel, width=3)
    p.path(smooth([(22, 84, 0), (38, 60), (128, 46), (218, 60), (234, 84, 0)], t=.8), red)
    p.path(rect_d(60, 38, 120, 12, 6), shade(red, -.2), width=2)
    p.path(rect_d(156, 14, 10, 30, 1), IRON, width=2)
    p.path(rect_d(152, 10, 18, 6, 1), IRON, width=1.6)
    # a window with shutters, gilt scrolls, the porch at the front with its door and steps
    p.path(rect_d(82, 100, 50, 38, 3), "#cfe4ec", width=2.2)
    p.stroke("M107,100 v38 M82,119 h50", "#e8dcc4", 2)
    for x in (70, 134): p.path(rect_d(x, 98, 12, 42, 2), red, width=2)
    for x in (60, 158):
        p.path(smooth([(x, 140), (x + 10, 132), (x + 20, 140), (x + 10, 148)], t=.9), "none", line=yel, width=2.4)
    p.path(rect_d(172, 96, 24, 64, 3), shade(red, -.1), width=2)
    p.path(rect_d(176, 100, 16, 22, 2), "#cfe4ec", width=1.6)
    for i in range(3):
        p.path(rect_d(196 + i * 6, 182 + i * 12, 20, 5, 1), "#8a5a32", width=1.6)
    spoked(p, 58, 192, 40, 12, wood=yel, tyre=IRON, felloe=6)
    spoked(p, 180, 204, 28, 10, wood=yel, tyre=IRON, felloe=5)


@V("stagecoach", "Stagecoach", "items/modern/carriages/stagecoach", "carriage", "a Concord stagecoach: an egg-shaped red body slung on leather braces, the driver up front, luggage on the roof rail, a leather boot behind")
def stagecoach(p):
    p.shadow(128, 244)
    red = "#a8323a"
    # the running gear and the leather thoroughbraces
    beam(p, (40, 176), (206, 182), 8, "#4a3a2a", grain=False)
    for x0, x1 in ((40, 70), (206, 178)):
        p.path(rect_d(min(x0, x1) - 4, 160, 8, 20, 2), "#4a3a2a", width=1.6)
    p.stroke("M40,162 Q90,184 140,180 Q182,184 206,162", "#6b3a22", 5)
    shaft(p, (206, 196), (240, 186), 7, "#4a3a2a")
    p.path(rect_d(238, 176, 6, 20, 2), "#4a3a2a", width=1.6)
    # the boot behind, the body, the window and door, gold lining
    p.path(poly([(30, 110), (62, 98), (62, 160), (34, 150)]), "#4a3a2a", width=2.2)
    bd = smooth([(62, 88), (180, 88), (194, 112), (188, 156), (160, 176), (90, 176), (62, 158), (56, 118)], t=.8)
    p.path(bd, red)
    with p.clip(bd):
        p.path(smooth([(60, 150), (128, 160), (200, 150), (200, 190), (60, 190)], t=.6), shade(red, -.2), line=False)
    p.path(smooth([(70, 96), (172, 96), (184, 116), (178, 152), (156, 166), (94, 166), (72, 152), (66, 118)], t=.8), "none", line=GOLD, width=2)
    p.path(rect_d(108, 98, 34, 30, 3), "#cfe4ec", width=2)
    p.path(rect_d(78, 100, 22, 22, 3), "#cfe4ec", width=1.8)
    p.path(rect_d(150, 100, 22, 22, 3), "#cfe4ec", width=1.8)
    p.stroke("M106,96 V164 M144,96 V164", outline(red), 1.6)
    p.path(rect_d(136, 140, 6, 3, 1), GOLD, line=False)
    # roof rail with trunks, the driver's box and the driver
    p.path(rect_d(58, 80, 130, 10, 3), shade(red, -.3), width=2)
    for x, w, h, c in ((70, 34, 22, "#6b4a2a"), (106, 26, 16, "#3f6aa3"), (134, 30, 20, "#8a5a32")):
        p.path(rect_d(x, 80 - h, w, h, 2), c, width=1.8)
        p.stroke("M%s,%s v%s" % (f(x + w * .3), f(80 - h), f(h)), shade(c, -.4), 2)
    p.stroke("M60,70 H188 M60,70 V80 M188,70 V80", IRON, 2)
    p.path(poly([(186, 96), (214, 96), (222, 134), (196, 130)]), "#4a3a2a", width=2)
    coachman(p, 200, 54, 1.2, coat="#6b4a2a", hat="cap", whip=(212, 34))
    spoked(p, 58, 190, 42, 12, bolts=False, wood="#e0b53c", tyre=IRON, felloe=6)
    spoked(p, 198, 202, 30, 12, bolts=False, wood="#e0b53c", tyre=IRON, felloe=5)


@V("carriage", "Carriage", "items/modern/carriages/brougham", "carriage", "a closed brougham: a compact dark body with a bowed front window and a door, the coachman's box in front, small front wheels, lamps, shafts")
def carriage(p):
    p.shadow(128, 244)
    bl = "#2a3a4a"
    shaft(p, (190, 190), (240, 176), 6, "#2a2622")
    p.path(rect_d(238, 166, 6, 20, 2), "#2a2622", width=1.6)
    p.stroke("M60,176 Q72,190 96,188 M150,188 Q176,192 196,182", "#2a2622", 4)
    # the cabin: square back, the bowed front, a door with a window
    bd = smooth([(56, 80, 0), (156, 80, 0), (166, 100), (170, 150), (156, 182, 0), (64, 182, 0), (56, 160, 0)], t=.6)
    p.path(bd, bl)
    with p.clip(bd):
        p.rect(40, 150, 140, 40, shade(bl, -.25), line=False)
        p.stroke("M60,150 H170", "#c9a23e", 2)
    p.path(smooth([(144, 90, 0), (158, 90), (164, 108), (164, 140), (150, 142, 0)], t=.6), "#bcd3de", width=2)
    p.path(rect_d(88, 90, 44, 46, 3), "#bcd3de", width=2)
    p.stroke("M84,86 V178 M136,86 V178", outline(bl), 2)
    p.path(rect_d(124, 142, 8, 3, 1), "#c9a23e", line=False)
    p.path(rect_d(52, 74, 110, 10, 3), shade(bl, -.2), width=2)
    # the box seat and the coachman, a lamp at the front corner
    p.path(poly([(160, 110), (206, 104), (210, 116), (166, 128)]), "#2a2622", width=2)
    p.path(poly([(190, 116), (214, 150), (204, 152), (182, 124)]), "#2a2622", width=2)
    coachman(p, 186, 70, 1.15, coat="#3a2a2a", whip=(214, 40))
    lamp(p, 170, 96, 5, 7)
    p.path(rect_d(166, 86, 8, 6, 1), "#c9a23e", width=1.2)
    spoked(p, 86, 192, 40, 12, bolts=False, wood="#2a2622", tyre="#1e1e22", felloe=5, paint="#3a3a3e")
    spoked(p, 190, 204, 28, 12, bolts=False, wood="#2a2622", tyre="#1e1e22", felloe=4, paint="#3a3a3e")


@V("royal-coach", "State coach", "-", "carriage", "a gilded state coach: a curved gold body with red painted panels and big windows, a crown on the roof, slung on gilt braces between red-and-gold wheels")
def royal_coach(p):
    p.shadow(128, 244)
    gd, rd = "#d9a832", "#a8232e"
    # the perch and braces, the scroll-ended springs rising at each end
    beam(p, (40, 180), (210, 184), 9, gd, grain=False)
    for x, s in ((40, 1), (210, -1)):
        p.tube("M%s,180 C%s,150 %s,120 %s,110 C%s,104 %s,116 %s,124" % (x, x - 4 * s, x + 6 * s, x + 20 * s, x + 30 * s, x + 30 * s, x + 22 * s), gd, 8)
    p.stroke("M60,114 Q80,150 128,150 Q176,150 194,114", "#7a2a1a", 5)
    shaft(p, (206, 198), (240, 190), 7, gd)
    p.path(rect_d(238, 180, 6, 20, 2), gd, width=1.6)
    # the body: a deep curved bowl, red panels, windows, gilded carving
    bd = smooth([(60, 70), (196, 70), (206, 100), (192, 150), (160, 168), (96, 168), (64, 150), (50, 100)], t=.8)
    p.path(bd, gd)
    with p.clip(bd):
        p.path(smooth([(60, 160), (128, 170), (210, 156), (210, 190), (40, 190)], t=.6), shade(gd, -.25), line=False)
    for d in (smooth([(70, 112), (104, 112), (104, 150), (80, 150), (68, 132)], t=.5), smooth([(152, 112), (186, 112), (188, 132), (176, 150), (152, 150)], t=.5)):
        p.path(d, rd, width=2)
    p.path(rect_d(110, 80, 36, 66, 4), "#cfe4ec", width=2.2)
    p.path(rect_d(72, 80, 30, 28, 4), "#cfe4ec", width=2)
    p.path(rect_d(154, 80, 30, 28, 4), "#cfe4ec", width=2)
    p.stroke("M128,80 v66", gd, 2)
    for x in (62, 194): p.circle(x, 70, 8, gd, width=2)
    p.path(rect_d(56, 60, 144, 12, 5), shade(gd, -.1), width=2)
    # the crown on the roof, held up by small figures' worth of scrolls
    cr = poly([(108, 58), (104, 34), (116, 44), (128, 26), (140, 44), (152, 34), (148, 58)])
    p.path(cr, gd, width=2)
    for x, y in ((104, 32), (128, 24), (152, 32)): p.circle(x, y, 3.4, "#f4f0e6", width=1.2)
    p.path(rect_d(110, 50, 36, 6), rd, width=1.4)
    p.stroke(" ".join("M%s,62 q4,-6 8,0" % f(66 + 12 * i) for i in range(11)), shade(gd, -.4), 1.4)
    spoked(p, 58, 188, 44, 12, bolts=False, wood=gd, tyre="#3a2a1a", felloe=7, paint=rd)
    spoked(p, 196, 198, 34, 12, bolts=False, wood=gd, tyre="#3a2a1a", felloe=6, paint=rd)
    for cx, cy, r in ((58, 188, 44), (196, 198, 34)):
        p.circle(cx, cy, r - 5, "none", line=gd, width=2.5)
        p.circle(cx, cy, r * .22, gd, width=1.6)


@V("hansom-cab", "Hansom cab", "items/modern/carriages/hansom", "carriage", "a hansom cab: the passenger box slung between two tall wheels, folding doors in front, the driver high up behind the roof, long shafts to the horse")
def hansom_cab(p):
    p.shadow(128, 244)
    bl = "#2a2e36"
    horse(p, 132, .62, col="#5e3a22")
    shaft(p, (64, 178), (212, 172), 6, "#2a2622")
    # the box: a curved-front cab with its windows, the low folding doors, the roof running back to the driver
    bd = smooth([(56, 96, 0), (118, 92), (134, 104), (140, 150), (132, 176, 0), (70, 178, 0), (56, 150)], t=.6)
    p.path(bd, bl)
    with p.clip(bd):
        p.path(poly([(110, 92), (150, 92), (150, 180), (120, 180)]), shade(bl, .15), line=False)
    p.path(smooth([(118, 98), (130, 106), (134, 140), (118, 140, 0)], t=.6), "#bcd3de", width=2)
    p.path(rect_d(72, 104, 30, 32, 3), "#bcd3de", width=2)
    p.path(poly([(120, 146), (140, 146), (138, 176), (122, 176)]), shade(bl, .25), width=1.8)
    p.path(poly([(34, 92), (120, 86), (124, 96), (40, 100)]), shade(bl, -.2), width=2)
    # the driver's perch behind, the driver with his whip, the reins over the roof
    p.path(rect_d(30, 74, 26, 10, 2), "#3a2a1c", width=2)
    p.path(poly([(36, 84), (52, 84), (54, 130), (40, 130)]), shade(bl, -.1), width=2)
    coachman(p, 40, 44, 1.15, coat="#4a3a2a", whip=(70, 20))
    reins(p, (56, 64), (226, 156))
    spoked(p, 84, 182, 50, 12, bolts=False, wood="#2a2622", tyre="#1e1e22", felloe=5, paint="#3a3a3e")


@V("gig", "Gig", "items/modern/carriages/gig", "carriage", "a gig: a light two-wheeled trap, a small seat over tall thin wheels, a curved dash, shafts to one horse")
def gig(p):
    p.shadow(128, 244)
    horse(p, 122, .66, col="#8a5a32")
    shaft(p, (40, 158), (204, 170), 5, "#8a5a32")
    # the seat body with its curved dash, the driver
    bd = smooth([(30, 120, 0), (92, 120, 0), (98, 138), (90, 156, 0), (40, 156, 0), (30, 140)], t=.5)
    p.path(bd, "#c8a35a")
    planks(p, bd, (30, 120, 100, 156), 3, "#c8a35a")
    p.path(rect_d(26, 112, 18, 30, 4), "#6b2a2a", width=2)
    p.stroke("M92,124 C108,116 116,104 112,92", outline("#2a2622"), 5)
    p.stroke("M92,124 C108,116 116,104 112,92", "#2a2622", 3)
    coachman(p, 56, 76, 1.2, coat="#3f5a7a", hat="top", whip=(96, 40))
    reins(p, (73, 98), (218, 140))
    p.stroke("M48,156 Q64,168 84,166", "#2a2622", 4)
    spoked(p, 64, 182, 50, 12, bolts=False, wood="#8a5a32", tyre="#2a2622", felloe=5)


@V("sleigh", "Sleigh", "-", "sledge", "a horse sleigh: a curved red body with a swan-neck dash, a padded seat and a rug, on steel runners curling up at the front, shafts")
def sleigh(p):
    snow(p)
    p.shadow(128, 230, y=G - 6)
    red = "#b5232e"
    shaft(p, (176, 196), (240, 176), 6, "#2a2622")
    p.path(rect_d(238, 166, 6, 20, 2), "#2a2622", width=1.6)
    # the runners: long steel bands sweeping up and curling over at the front, the knees up to the body
    run = "M24,214 L170,214 C210,214 226,190 220,160 C216,140 196,140 198,156"
    p.tube(run, "#9aa1a9", 6, width=2)
    p.stroke(run, WHITE, 1.4, .6)
    for x in (46, 96, 146):
        p.path(rect_d(x - 3, 182, 7, 32, 2), "#2a2622", width=1.6)
    # the body: a deep curve, the seat back high at the rear, the swan-neck dash at the front
    bd = smooth([(22, 96, 0), (40, 92), (52, 120), (120, 130), (160, 128), (176, 100), (192, 82), (206, 90), (196, 112), (180, 160), (150, 186), (60, 188), (26, 160)], t=.7)
    p.path(bd, red)
    with p.clip(bd):
        p.path(smooth([(20, 160), (100, 180), (200, 150), (200, 200), (20, 200)], t=.6), shade(red, -.25), line=False)
        p.stroke("M30,150 Q100,170 176,150", GOLD, 2.5)
    p.path(bd, "none", line=GOLD, width=2)
    p.path(bd, "none", line=outline(red), width=1)
    p.path(smooth([(32, 104), (48, 100), (56, 124), (40, 132)], t=.8), "#3a4a6a", width=2)
    p.path(smooth([(54, 124), (130, 132), (140, 150), (110, 160), (60, 150)], t=.8), "#2f6a4a", width=2)       # the rug
    p.stroke("M64,140 L130,142", shade("#2f6a4a", .3), 2, .8)
    p.circle(204, 88, 5, GOLD, width=1.4)


@V("dog-sled", "Dog sled", "-", "sledge", "a wooden basket sled with its driving bow and long runners, drawn over snow by a team of huskies on a gangline")
def dog_sled(p):
    snow(p)
    p.shadow(128, 240, y=G - 6, opacity=.12)
    wood = "#b5834e"
    # the gangline from the sled's bow to the lead pair; each pair a near dog and a darker far dog a little ahead
    p.stroke("M96,206 L228,198", "#c0392b", 2.4)
    # (each kind of dog is drawn once and repeated with <use>: the picture stays small)
    for x in (94, 160):
        stamp(p, "far", x + 8, 215, lambda q: dog(q, 0, 0, 1.06, col="#3e4148", phase=1))
        p.stroke("M%s,%s L%s,%s" % (f(x + 4), f(204 - (x - 96) * .05), f(x + 6), f(196)), "#c0392b", 1.6)
        stamp(p, "near", x, 228, lambda q: dog(q, 0, 0, 1.1, col="#7a7e86", phase=0))
    p.raw('<g transform="translate(6 0)">')
    # the sled: runners with their tails out behind, stanchions, the slatted bed and load, the curved bow
    run = "M2,226 L84,226 C98,226 102,214 98,202"
    p.tube(run, wood, 5, width=1.8)
    for x in (34, 58, 82): p.tube("M%s,224 L%s,194" % (x, x), wood, 4.5, width=1.4)
    p.path(rect_d(28, 188, 66, 9, 2), wood, width=1.8)
    p.path(smooth([(32, 188), (38, 166), (68, 160), (90, 172), (92, 188)], t=.8), "#3f6aa3", width=2)
    rope(p, "M38,178 L88,178", 2.4, "#e8dcc4", twist=False)
    p.tube("M98,202 C96,192 92,188 90,188", wood, 4, width=1.4)
    # the handlebar rising at the back, the musher standing on the runner tails
    p.tube("M30,192 L28,146", wood, 5, width=1.6)
    p.tube("M22,148 L36,144", wood, 5, width=1.6)
    p.tube("M10,186 L8,226 M18,186 L22,226", "#2f3a5a", 9, width=1.6)
    p.path(smooth([(2, 132), (24, 130), (28, 168), (22, 192), (4, 192), (0, 166)], t=.6), "#c0392b", width=2)       # parka
    p.path(oval_d(14, 120, 11, 12), "#e8b48a", width=1.8)
    p.path(smooth([(1, 122), (2, 106), (14, 100), (26, 106), (27, 122), (14, 114)], t=.7), "#f0e8d6", width=1.8)    # fur hood
    p.tube("M18,140 L30,146", "#c0392b", 7, width=1.4)
    p.circle(31, 146, 4.5, "#2f3a5a", width=1.2)
    p.raw("</g>")


@V("travois", "Travois", "-", "-", "a Plains travois: two long poles crossing over a horse's withers, their ends dragging behind on the ground, a bundle lashed on the frame between them")
def travois(p):
    p.shadow(128, 244)
    wood = "#a8743e"
    horse(p, 96, .86, col="#b88a5a", mane="#3a2a1c", collar="#b88a5a")
    wx, wy = 96 + 104 * .86, G - 104 * .86
    # the far pole, the frame and the bundle, the near pole crossing over the withers
    p.path(capsule_d((wx + 10, wy - 14), (24, 226), 6, 6), shade(wood, -.25), width=1.8)
    for t in (.45, .7):
        a = (wx + (16 - wx) * t, wy + (230 - wy) * t)
        p.tube("M%s,%s l14,-8" % (f(a[0] - 4), f(a[1] + 4)), shade(wood, -.1), 5, width=1.4)
    bun = smooth([(50, 196), (60, 168), (96, 156), (126, 164), (118, 192), (80, 204)], t=.9)
    p.path(bun, "#c8a46a")
    p.stroke("M64,180 L122,168 M78,200 L96,156", "#7a3a2a", 3)
    p.stroke(" ".join("M%s,%s l6,0" % (f(62 + 10 * i), f(186 - 3 * i)) for i in range(5)), "#2f6aa3", 3)
    p.path(capsule_d((wx + 14, wy - 22), (12, 230), 6.5, 6.5), wood, width=1.8)
    rope(p, "M%s,%s l-4,22" % (f(wx + 2), f(wy - 8)), 3)


@V("sedan-chair", "Sedan chair", "-", "-", "an 18th-century sedan chair: a tall lacquered box with a domed roof, windows and a front door, carried on two long poles")
def sedan_chair(p):
    p.shadow(128, 140)
    red = "#7a2a2e"
    gd = GOLD
    for x in (76, 180): p.path(rect_d(x - 6, 222, 12, 10, 2), "#2a2622", width=1.6)
    bd = rect_d(72, 52, 112, 172, 4)
    p.path(bd, red)
    with p.clip(bd):
        p.rect(150, 40, 40, 200, shade(red, -.25), line=False)
    for x, w in ((80, 64), (152, 26)):
        p.path(rect_d(x, 160, w, 56, 3), "none", line=gd, width=2)
    p.path(rect_d(80, 70, 64, 70, 3), "#cfe4ec", width=2.2)
    p.stroke("M112,70 v70", gd, 2)
    p.path(rect_d(154, 70, 22, 70, 3), "#cfe4ec", width=2)
    p.circle(158, 180, 3, gd, width=1)
    p.path(smooth([(66, 54, 0), (80, 30), (128, 20), (176, 30), (190, 54, 0)], t=.8), shade(red, -.1))
    p.path(rect_d(64, 48, 128, 10, 3), gd, width=2)
    p.circle(128, 16, 6, gd, width=1.6)
    # the poles through brackets on the sides
    for x in (84, 172): p.path(rect_d(x - 7, 140, 14, 22, 2), gd, width=1.8)
    p.path(capsule_d((12, 151), (244, 151), 9, 9), "#5a3a22", width=2)
    p.stroke("M16,148 L240,148", shade("#5a3a22", .35), 2, .7)
    for x in (10, 238): p.path(rect_d(x, 145, 8, 12, 2), GOLD, width=1.4)


@V("palanquin", "Palanquin", "-", "-", "an Indian palki: a low curtained litter with a gilt domed canopy, hung from a long arched pole for the bearers")
def palanquin(p):
    p.shadow(128, 200)
    wood = "#8a3a2a"
    gd = GOLD
    # the pole arching over the canopy, the brackets
    p.tube("M12,82 Q128,20 244,82", "#c8a46a", 9)
    p.stroke("M16,80 Q128,18 240,80", "#f0d8a8", 2, .7)
    for x in (12, 244): p.circle(x, 82, 6, GOLD, width=1.6)
    for x in (78, 178): p.tube("M%s,%s L%s,%s" % (x, 56 if x < 100 else 58, x, 88), IRON, 3)
    # the canopy dome and its fringe
    p.path(smooth([(56, 96, 0), (66, 70), (128, 52), (190, 70), (200, 96, 0)], t=.8), gd)
    p.path(rect_d(50, 92, 156, 12, 3), shade(gd, -.15), width=2)
    p.stroke(" ".join("M%s,104 v8" % f(56 + 8 * i) for i in range(19)), "#a8232e", 2.4)
    # the curtains, one drawn back to show the cushion inside
    for x in (60, 192): p.path(rect_d(x - 4, 104, 8, 72, 2), gd, width=1.6)
    p.path(rect_d(64, 108, 128, 66), "#f0e2c0", width=1.6)
    p.path(smooth([(120, 150), (180, 148), (186, 168), (120, 170)], t=.7), "#3f6aa3", width=1.8)
    cur = smooth([(64, 106, 0), (126, 106, 0), (118, 140), (100, 174, 0), (64, 174, 0)], t=.6)
    p.path(cur, "#b5232e")
    with p.clip(cur):
        p.stroke("M80,106 Q78,140 72,174 M96,106 Q94,140 86,174 M112,106 Q106,130 96,174", shade("#b5232e", -.3), 2)
    p.path(smooth([(176, 106, 0), (196, 106, 0), (196, 174, 0), (184, 174, 0), (182, 140)], t=.6), "#b5232e")
    # the base and its short legs
    p.path(rect_d(52, 172, 152, 18, 3), wood, width=2.2)
    p.stroke("M56,181 H200", gd, 2)
    for x in (62, 186): p.path(rect_d(x, 190, 10, 42, 2), shade(wood, -.15), width=2)


@V("rickshaw", "Rickshaw", "-", "-", "a pulled rickshaw: a hooded seat over two tall thin wheels, long shafts forward to the puller who runs between them")
def rickshaw(p):
    p.shadow(128, 244)
    bl = "#2a2e36"
    # the puller between the shafts (drawn first: the near shaft passes in front of him)
    p.tube("M212,182 L198,206 L188,230 M218,182 L228,206 L242,224", "#3a3c48", 12, width=1.6)     # mid-stride
    p.path(rect_d(182, 226, 14, 6, 2), "#2a2622", width=1.4); p.path(rect_d(238, 220, 12, 6, 2), "#2a2622", width=1.4)
    figure(p, 216, 130, 1.9, shirt="#e8dcc4", legs=False, hat="cap", hat_col="#f4f0e6")
    shaft(p, (62, 144), (222, 170), 5, shade("#5a3a22", -.25))
    arm(p, [(210, 152), (206, 166), (220, 172)], shade("#e8dcc4", -.15), 7, hand="#c98a5a")
    # the hood folded up over the seat, ribs showing
    hood = smooth([(30, 128, 0), (26, 80), (44, 46), (84, 36), (108, 44), (110, 64), (96, 128, 0)], t=.8)
    p.path(hood, bl)
    with p.clip(hood):
        p.stroke("M32,128 C30,80 46,50 84,38 M60,128 C56,90 66,60 100,44", shade(bl, .3), 2.2)
    # the seat box and cushion, the footboard, the shafts
    p.path(smooth([(30, 126, 0), (104, 126, 0), (100, 156), (40, 160)], t=.5), "#8a2a2a")
    p.path(rect_d(44, 112, 60, 16, 5), "#c0392b", width=2)
    p.path(poly([(104, 152), (140, 158), (140, 164), (102, 162)]), "#5a3a22", width=1.8)
    shaft(p, (60, 150), (228, 178), 6, "#5a3a22")
    arm(p, [(222, 152), (230, 166), (230, 178)], "#e8dcc4", 7, hand="#c98a5a")
    spoked(p, 76, 186, 46, 16, wood="#2a2622", tyre="#1e1e22", felloe=4, paint="#3a3a3e")


@V("cycle-rickshaw", "Cycle rickshaw", "-", "-", "a cycle rickshaw: the bicycle front with the rider's saddle and handlebar, the passenger bench under a bright folding hood over the rear axle")
def cycle_rickshaw(p):
    p.shadow(128, 244)
    fr = "#2f6a4a"
    bike_wheel(p, 214, 204, 28, spokes=16)
    bike_wheel(p, 74, 204, 28, spokes=16)
    # the frame: from the rear axle cradle forward to the head tube, the saddle post, the chain
    p.tube("M100,180 L176,176 L204,128", fr, 6, width=1.6)
    p.tube("M176,176 L162,128", fr, 5, width=1.6)
    p.tube("M204,128 L214,204", fr, 5, width=1.6)
    p.path(capsule_d((196, 118), (218, 114), 5, 5), "#2a2622", width=1.4)
    p.path(smooth([(150, 122), (172, 122), (176, 128), (152, 130)], t=.6), "#2a2622", width=1.6)
    p.circle(176, 186, 10, "#8d949c", width=1.6)
    p.stroke("M176,186 L186,196 M176,186 L166,176", "#55585e", 3)
    p.stroke("M176,176 L100,196 M176,196 L100,200", "#55585e", 1.4, .9)
    # the passenger seat on the rear axle box, the hood
    p.path(rect_d(40, 148, 76, 46, 4), "#3f6aa3", width=2)
    p.path(rect_d(36, 140, 84, 12, 4), "#e0b53c", width=2)
    p.path(rect_d(116, 160, 12, 20, 2), "#55585e", width=1.6)
    hood = smooth([(36, 142, 0), (30, 90), (46, 54), (90, 44), (126, 56), (122, 70), (98, 142, 0)], t=.8)
    p.path(hood, "#d6382c")
    with p.clip(hood):
        for i, c in enumerate(("#e0b53c", "#3f8a4f", "#e0b53c")):
            p.stroke("M%s,142 C%s,90 %s,60 %s,%s" % (f(40 + i * 18), f(40 + i * 18), f(60 + i * 18), f(100 + i * 10), f(48 + i * 4)), c, 4)
    p.path(rect_d(46, 120, 60, 22, 6), "#e0b53c", width=1.8)
    p.circle(214, 204, 4, "#8d949c", width=1.2)


@V("auto-rickshaw", "Auto rickshaw", "-", "-", "a three-wheeled motor rickshaw: a green and yellow body with an open side, a canvas roof, one front wheel under the driver's cowl")
def auto_rickshaw(p):
    p.shadow(128, 236)
    grn, yel, blk = "#2f8a4f", "#f2c232", "#2a2e36"
    # far rear wheel (behind), the near rear wheel under the bench is drawn after the tub
    wheel(p, 104, 212, 17, "steel", tyre=TYRE, rim=shade("#c9ced4", -.35))
    # the canvas roof over the whole cab, its rear quarter panel
    roof = smooth([(30, 100, 0), (32, 72), (50, 58), (178, 58), (194, 66), (196, 74, 0), (34, 106, 0)], t=.6)
    p.path(roof, blk)
    p.path(smooth([(34, 96, 0), (40, 70), (54, 62), (176, 62), (188, 68), (190, 72, 0)], t=.6), yel, line=False)
    p.path(rect_d(32, 100, 34, 44, 3), grn, width=2.2)
    p.path(rect_d(38, 106, 22, 20, 3), "#bcd3de", width=1.8)
    # inside the open side: the passenger bench, the driver's seat and the handlebar behind the windscreen
    p.path(rect_d(72, 104, 12, 40, 3), blk, width=1.8)
    p.path(rect_d(130, 118, 22, 10, 3), blk, width=1.8)
    p.tube("M170,124 L182,118", "#55585e", 4, width=1.2)
    p.tube("M176,122 L170,146", "#55585e", 3.5, width=1.2)
    p.stroke("M66,100 V146 M154,70 V146", "#55585e", 3.5)
    # the passenger tub: short and tall at the rear
    tub = smooth([(30, 206, 0), (28, 154), (36, 142, 0), (156, 142, 0), (160, 160), (164, 206, 0)], t=.5)
    p.path(tub, grn)
    with p.clip(tub):
        p.rect(0, 150, 256, 7, yel, line=False)
        p.rect(0, 190, 256, 20, shade(grn, -.25), line=False)
    p.path(rect_d(72, 132, 64, 14, 4), blk, width=2)
    # the narrow rounded front cowl tapering down to the single small front wheel, headlamp on the nose
    cowl = smooth([(156, 190, 0), (156, 150), (166, 128), (194, 124), (214, 136), (222, 158), (216, 186), (204, 196, 0)], t=.8)
    p.path(cowl, grn)
    with p.clip(cowl):
        p.rect(150, 150, 80, 7, yel, line=False)
        p.path(oval_d(204, 176, 30, 30), shade(grn, -.2), line=False)
    p.path(poly([(166, 128), (194, 124), (186, 70), (162, 72)]), "#bcd3de", width=2)
    p.stroke("M170,120 L166,80", WHITE, 2, .7)
    p.stroke("M194,124 L186,70", blk, 3.5)
    p.path(oval_d(220, 146, 6, 7), "#fff2bf", width=1.8)
    p.tube("M206,186 L208,208", "#55585e", 5, width=1.4)
    p.path(arc_d(208, 214, 19, 19, 200, 340), "none", line=blk, width=5)
    wheel(p, 208, 214, 15, "steel", tyre=TYRE, rim="#c9ced4")
    wheel(p, 92, 214, 17, "steel", tyre=TYRE, rim="#c9ced4")


@V("bullock-cart", "Bullock cart", "-", "cart", "an Indian bullock cart: a slatted platform with a woven hood on two tall spoked wheels, the long pole yoked to a white humped zebu with painted horns")
def bullock_cart(p):
    p.shadow(128, 244)
    yp = ox(p, 128, .72, col="#e8e2d6", hump=True, horn_paint="#c0392b", yoke="#8a5a32")
    shaft(p, (110, 160), (yp[0] + 4, yp[1] + 2), 7, "#8a5a32")
    # the woven hood over the rear of the platform
    hood = smooth([(10, 140, 0), (8, 106), (30, 84), (72, 80), (96, 96), (100, 140, 0)], t=.8)
    p.path(hood, "#c8a46a")
    weave(p, hood, 6, 78, 104, 142, "#c8a46a", cw=12, ch=8)
    p.path(hood, "none", line=outline("#c8a46a"), width=2.4)
    # the platform and its side rails
    pl = poly([(4, 140), (130, 146), (128, 158), (6, 154)])
    p.path(pl, "#a8743e")
    for x in (14, 40, 66, 92, 118):
        p.tube("M%s,142 L%s,126" % (x, x), "#a8743e", 4, width=1.2)
    p.tube("M10,126 L126,132", "#a8743e", 4, width=1.2)
    spoked(p, 62, 184, 48, 12, bolts=False, wood="#8a5a32", tyre=IRON, felloe=7)


@V("howdah", "Howdah", "-", "-", "an elephant carrying a howdah: a railed seat with a gilt canopy on its back over a red and gold saddle cloth")
def howdah(p):
    p.shadow(128, 240)
    top = elephant(p, 26, .82)
    tx, ty = top
    # the saddle cloth draped over the back, then the howdah on it
    cl = smooth([(tx - 50, ty + 2), (tx + 50, ty + 2), (tx + 46, ty + 56), (tx + 30, ty + 60, 0), (tx - 30, ty + 62, 0), (tx - 46, ty + 56)], t=.6)
    p.path(cl, "#a8232e")
    with p.clip(cl):
        p.stroke("M%s,%s H%s" % (f(tx - 60), f(ty + 50), f(tx + 60)), GOLD, 4)
    p.stroke(" ".join("M%s,%s v6" % (f(tx - 28 + 7 * i), f(ty + 60)) for i in range(9)), GOLD, 2)
    hb = rect_d(tx - 42, ty - 34, 84, 36, 3)
    p.path(hb, GOLD)
    with p.clip(hb):
        p.stroke(" ".join("M%s,%s v40" % (f(tx - 36 + 12 * i), f(ty - 30)) for i in range(7)), shade(GOLD, -.35), 2)
        p.rect(tx - 44, ty - 14, 88, 12, "#a8232e", line=False)
    for x in (tx - 38, tx + 38): p.path(rect_d(x - 3, ty - 70, 6, 38, 1), GOLD, width=1.6)
    p.path(smooth([(tx - 48, ty - 66, 0), (tx - 36, ty - 84), (tx, ty - 94), (tx + 36, ty - 84), (tx + 48, ty - 66, 0)], t=.8), GOLD)
    p.path(rect_d(tx - 50, ty - 70, 100, 8, 3), "#a8232e", width=1.8)
    p.circle(tx, ty - 98, 4, GOLD, width=1.4)


@V("handcart", "Barrow cart", "items/components/cart-small", "cart", "a street vendor's barrow: a wooden tray of fruit crates on two spoked wheels under a striped awning, the handles at the back")
def handcart(p):
    p.shadow(128, 240)
    wood = "#a8743e"
    # the awning on two poles
    for x in (40, 190): p.tube("M%s,154 L%s,52" % (x, x), "#5a3a22", 4, width=1.4)
    aw = poly([(24, 64), (206, 64), (196, 40), (34, 40)])
    p.path(aw, "#f4f0e6")
    with p.clip(aw):
        for i in range(0, 12, 2):
            p.path(poly([(24 + 16 * i, 70), (40 + 16 * i, 70), (40 + 16 * i, 36), (24 + 16 * i, 36)]), "#c0392b", line=False)
    p.path(aw, "none", line=outline("#c0392b"), width=2)
    p.path(" ".join(arc_d(32 + 16 * i, 64, 8, 6, 0, 180).replace("M", "M", 1) for i in range(12)), "none", line=outline("#c0392b"), width=1.5)
    # crates of fruit on the tray
    for x, c in ((46, "#f08a24"), (94, "#d23f31"), (142, "#e8c232")):
        p.path(rect_d(x, 130, 44, 24, 2), WOOD_L, width=1.8)
        p.stroke("M%s,138 h44 M%s,146 h44" % (f(x), f(x)), shade(WOOD_L, -.35), 1.4)
        p.path(" ".join(oval_d(x + 7 + 10 * i, 128 - (i % 2) * 3, 6, 6) for i in range(4)), c, width=1.4)
    # the tray, the handles to the left, a prop leg in front
    tray = poly([(30, 154), (210, 154), (206, 170), (34, 170)])
    p.path(tray, wood)
    planks(p, tray, (30, 154, 210, 170), 2, wood)
    shaft(p, (40, 160), (4, 148), 6, "#5a3a22")
    p.path(rect_d(196, 170, 8, 62, 2), "#5a3a22", width=1.8)
    spoked(p, 110, 196, 36, 10, wood="#8a5a32", tyre=IRON, felloe=5)


@V("mine-cart", "Mine cart", "architecture/components/mine-cart", "-", "a riveted steel mine tub on small flanged wheels on a narrow track, heaped with ore")
def mine_cart(p):
    track_bed(p)
    # the ore heaped above the rim
    ore = smooth([(44, 104), (70, 80), (110, 70), (150, 74), (190, 84), (214, 104)], t=.8) + " Z"
    p.path(ore, "#4a4a4e")
    R = random.Random(9)
    lumps = [oval_d(R.uniform(56, 200), R.uniform(80, 102), R.uniform(5, 9), R.uniform(4, 7), R.uniform(0, 90)) for _ in range(16)]
    with p.clip(ore):
        p.path(" ".join(lumps[:8]), "#6b6b70", line=False)
        p.path(" ".join(lumps[8:]), "#c98a3a", line=False)
    st = "#8a5a3a"
    tub = poly([(36, 100), (220, 100), (204, 196), (52, 196)])
    p.path(tub, st)
    with p.clip(tub):
        p.path(poly([(180, 90), (230, 90), (220, 200), (176, 200)]), shade(st, -.22), line=False)
        p.rect(20, 136, 220, 8, shade(st, -.3), line=False)
        p.path(circles_d([(44 + 14 * i, 108) for i in range(13)] + [(54 + 12.5 * i, 188) for i in range(13)], 2), shade(st, .3), line=False)
    p.path(rect_d(30, 96, 196, 10, 2), shade(st, .1), width=2.4)
    for x in (24, 232): p.path(rect_d(x - 8 if x < 100 else x - 6, 176, 14, 10, 2), IRON, width=1.6)
    p.path(rect_d(64, 192, 128, 10, 2), IRON, width=2)
    rail_wheel(p, 86, 204, 20, kind="spoked", spokes=6)
    rail_wheel(p, 170, 204, 20, kind="spoked", spokes=6)
    rail(p)


@V("wheel", "Wagon wheel", "items/components/cart-wheel", "wheel", "a big wooden wagon wheel standing upright: an iron tyre bolted round a jointed felloe, fourteen spokes, a turned hub")
def wagon_wheel(p):
    p.shadow(128, 160)
    spoked(p, 128, 126, 104, 14, wood="#b5834e", tyre="#4f5258", felloe=16, hub=26, a0=.12)
    for i in range(7):
        a = .12 + 2 * math.pi * i / 7 + math.pi / 14
        x0, y0 = 128 + 86 * math.cos(a), 126 + 86 * math.sin(a)
        x1, y1 = 128 + 102 * math.cos(a), 126 + 102 * math.sin(a)
        p.stroke("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)), outline("#b5834e"), 1.8)
    p.circle(128, 126, 26, "#b5834e", width=2.4)
    p.circle(128, 126, 26, "none", line=shade("#b5834e", -.3), width=5)
    p.circle(128, 126, 14, IRON, width=2)
    p.circle(124, 122, 4, IRON_L, line=False)


@V("hearse", "Horse-drawn hearse", "-", "funeral", "a Victorian horse-drawn hearse: a black carriage with tall glass sides showing the coffin and flowers, black plumes and silver scrolls on the roof, the driver's box in front")
def hearse(p):
    p.shadow(128, 244)
    bl = "#1f2126"
    sv = "#c9ced4"
    shaft(p, (196, 196), (240, 186), 6, "#1f2126")
    p.path(rect_d(238, 176, 6, 20, 2), "#1f2126", width=1.6)
    p.stroke("M40,180 Q60,194 90,192 M156,192 Q186,196 206,184", "#2a2a2e", 4)
    bd = rect_d(36, 82, 160, 104, 3)
    p.path(bd, bl)
    # the glass side: the coffin and a wreath on it, posts between the panes
    gl = rect_d(48, 94, 136, 70, 2)
    p.path(gl, "#bcd3de", width=2)
    with p.clip(gl):
        p.path(poly([(56, 140), (176, 140), (180, 160), (52, 160)]), "#6b3a22", width=2)
        p.stroke("M60,150 H172", "#c9a23e", 2)
        p.circle(118, 132, 13, "none", line="#3f8a4f", width=7)
        p.path(circles_d([(110, 124), (126, 124), (118, 144)], 3.5), "#f4f0e6", line=False)
        p.path(poly([(100, 94), (124, 94), (88, 164), (64, 164)]), "#ffffff", line=False, opacity=.35)
    p.stroke("M94,94 V164 M140,94 V164", sv, 3)
    p.path(gl, "none", line=sv, width=3)
    p.path(rect_d(30, 74, 172, 12, 3), bl, width=2)
    p.stroke(" ".join("M%s,74 q6,-10 12,0" % f(40 + 16 * i) for i in range(10)), sv, 2)
    # plumes at the corners
    for x in (40, 192):
        p.path(smooth([(x - 4, 70), (x - 12, 52), (x - 8, 30), (x, 20), (x + 8, 30), (x + 12, 52), (x + 4, 70)], t=.9), "#2a2a2e", width=2)
        p.stroke("M%s,64 Q%s,40 %s,26" % (f(x), f(x + 2), f(x - 2)), "#55585e", 1.4, .8)
    # the driver's box
    p.path(poly([(196, 100), (228, 96), (232, 108), (198, 116)]), bl, width=2)
    p.path(poly([(212, 108), (232, 140), (222, 142), (204, 114)]), bl, width=2)
    coachman(p, 212, 62, 1.15, coat="#1f2126")
    lamp(p, 200, 90, 4, 6)
    spoked(p, 66, 192, 40, 12, bolts=False, wood=bl, tyre="#111", felloe=5, paint="#2a2a2e")
    spoked(p, 196, 202, 30, 12, bolts=False, wood=bl, tyre="#111", felloe=4, paint="#2a2a2e")
