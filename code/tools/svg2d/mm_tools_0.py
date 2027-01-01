"""mm_tools_0.py -- tools (objects/tools/...) and medical things (objects/medical/...).

Hand tools lie at a slant, working end up (toolslib's local frame via kitchenlib.placed: the tip at (0, 0), the tool
running down +y); big things (anvil, wheelbarrow, mower, beds) stand on the ground in side or 3/4 view.
Materials: forged iron dark with hammer marks and a worn bright edge; steel/chrome grey with a white sheen band;
wooden handles warm with grain lines; modern tools in saturated plastic with black ribbed rubber.
Old tools and their modern kin are told apart by material and shape (brace vs power drill, adze vs axe, pit saw vs
handsaw, hearing trumpet, plague mask, albarello)."""
import math, random
from contextlib import contextmanager
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import placed, capsule_d, vessel, ring, rim_ellipse, lathe_d, band_d, flat_ellipse, _ell
from householdlib import rod, eo, dashed, hatch, dots_d, rpoly_d, soft_box, speckle, seg
from furniturelib import grain
from toolslib import (union, band, metal, forged, wood_handle, rubber_grip, ferrule, teeth_pts, zig, threads, gear_d,
                      twist_bit, hex_side, tool_shadow, pts_rot, STEEL, STEEL_D, CHROME, IRON, IRON_L, HICKORY, BEECH,
                      ASH, WOOD_D, WALNUT, BRASS, RUBBER, RED, ORANGE, YELLOW, GREEN, BLUE, WHITE, LEATHER)

T, M = "objects/tools/", "objects/medical/"


def A(id_, title, three_d="-", word="-", note="", group=T):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(group + id_, title, **meta)


def Med(id_, title, three_d="-", word="-", note=""):
    return A(id_, title, three_d, word, note, group=M)


@contextmanager
def clip_eo(p, d):
    """like Pic.clip, but the clip path is even-odd (a shape with holes punched through)"""
    p._id += 1; cid = "c%d" % p._id
    p.defs.append('<clipPath id="%s"><path d="%s" clip-rule="evenodd"/></clipPath>' % (cid, d))
    p.out.append('<g clip-path="url(#%s)">' % cid)
    yield
    p.out.append("</g>")


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


def jaw_d(cx, cy, R, s, depth, ang):
    """a spanner's open jaw: a disc of radius R with a slot s wide and depth deep opening towards ang (deg, 0 = +x)"""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    dl = math.degrees(math.asin(min(.95, s / 2 / R)))
    pts = [(cx + R * math.cos(math.radians(ang + t)), cy + R * math.sin(math.radians(ang + t)))
           for t in [dl + (360 - 2 * dl) * i / 16 for i in range(17)]]
    pts[0] = (*pts[0], 0); pts[-1] = (*pts[-1], 0)
    bx, by = cx + ux * (R - depth), cy + uy * (R - depth)
    pts += [(bx - nx * s / 2 + ux * 3, by - ny * s / 2 + uy * 3, 0), (bx - nx * s / 2, by - ny * s / 2, 0),
            (bx + nx * s / 2, by + ny * s / 2, 0), (bx + nx * s / 2 + ux * 3, by + ny * s / 2 + uy * 3, 0)]
    # (order: around the back from one slot edge to the other, then down the slot and back up)
    return smooth(pts, t=.9)


# ---- hammers and axes --------------------------------------------------------------------------------------------------
@A("hammer", "Hammer", "items/tools/hammer", "hammer", "claw hammer, shown diagonally, working end up")
def hammer(p):
    tool_shadow(p)
    L = 230
    with placed(p, 122, 132, 40, L):
        wood_handle(p, 24, L, 20, 25, HICKORY)
        neck = rect_d(-15, 0, 30, 44, 4)
        face = smooth([(14, 8, 0), (36, 6), (40, 2, 0), (50, 2, 0), (50, 40, 0), (40, 40, 0), (36, 36), (14, 34, 0)], t=.6)
        claw = smooth([(-14, 4, 0), (-34, 7), (-52, 20), (-62, 40), (-64, 58, 0), (-54, 46), (-40, 34), (-14, 30, 0)], t=.8)
        union(p, [neck, face, claw], STEEL)
        band(p, face, 16, 44, WHITE, 0)
        with p.clip(neck + " " + face + " " + claw):
            p.rect(-80, 6, 140, 7, WHITE, line=False, opacity=.55)
            p.rect(-80, 28, 140, 12, STEEL_D, line=False, opacity=.6)
        p.stroke(smooth([(-16, 18), (-40, 24), (-56, 40)], closed=False), outline(STEEL), 2.4)
        p.rect(46, 2, 5, 38, shade(STEEL, .25), r=2, width=2)


@A("sledgehammer", "Sledgehammer", "-", "hammer", "long handle, heavy head")
def sledgehammer(p):
    tool_shadow(p, w=190)
    L = 240
    with placed(p, 120, 136, 46, L):
        wood_handle(p, 36, L, 22, 27, ASH, butt=1.1)
        head = smooth([(-40, 0, 0), (40, 0, 0), (46, 6, 0), (46, 42, 0), (40, 48, 0), (-40, 48, 0), (-46, 42, 0), (-46, 6, 0)])
        forged(p, head, (-44, 2, 44, 46), IRON, seed=3, marks=7)
        with p.clip(head):
            p.rect(-50, 4, 100, 8, IRON_L, line=False, opacity=.8)
            p.rect(-50, 38, 100, 12, shade(IRON, -.3), line=False, opacity=.7)
        for x in (-46, 40):
            p.rect(x, 4, 6, 40, "#9aa1a9", r=2, width=2)
        p.rect(-12, -3, 24, 6, shade(ASH, -.1), r=2, width=2)


@A("mallet", "Mallet", "items/tools/mallet", "-", "wooden mallet, shown diagonally, working end up")
def mallet(p):
    tool_shadow(p)
    L = 214
    with placed(p, 122, 134, 36, L):
        wood_handle(p, 50, L, 18, 23, ASH)
        body = smooth([(-46, 0, 0), (36, 0, 0), (36, 56, 0), (-46, 56, 0), (-50, 42), (-51, 28), (-50, 14)], t=.6)
        p.path(body, BEECH)
        grain(p, body, -50, 4, 40, 52, shade(BEECH, -.3), n=3, seed=2)
        with p.clip(body):
            p.rect(-60, 38, 110, 20, shade(BEECH, -.15), line=False)
            p.rect(-60, 6, 110, 6, shade(BEECH, .35), line=False, opacity=.8)
        end = oval_d(36, 28, 11, 28)
        p.path(end, shade(BEECH, .18))
        with p.clip(end):
            p.stroke(oval_d(37, 29, 6, 17) + oval_d(38, 30, 2.4, 7), shade(BEECH, -.3), 1.3)
        p.rect(-10, -4, 20, 6, shade(ASH, -.15), r=2, width=2)


def axe_head(p, scale=1.0, fill=IRON, polished=False, beard=0.0):
    """an axe head at the top of a local-frame helve: eye round the helve top, the blade to +x, a poll to -x"""
    s = scale
    blade = smooth([(-14 * s, 0, 0), (14 * s, 2 * s), (40 * s, -4 * s), (62 * s, -14 * s, 0), (68 * s, 8 * s), (68 * s, 30 * s),
                    (62 * s, (52 + beard) * s, 0), (36 * s, (40 + beard * .5) * s), (14 * s, 36 * s), (-14 * s, 36 * s, 0),
                    (-18 * s, 30 * s), (-18 * s, 6 * s)], t=.7)
    if polished:
        metal(p, blade, fill, -10 * s, -2 * s, .6)
    else:
        forged(p, blade, (-16 * s, 0, 60 * s, 40 * s), fill, seed=5, marks=6)
    edge = smooth([(62 * s, -14 * s), (68 * s, 8 * s), (68 * s, 30 * s), (62 * s, (52 + beard) * s)], closed=False)
    with p.clip(blade):
        p.stroke(edge, "#e7ebee" if not polished else WHITE, 16 * s, .9)
        p.stroke(edge, outline(fill), 2)
        p.stroke("M%s,%s L%s,%s" % (f(-18 * s), f(18 * s), f(14 * s), f(18 * s)), shade(fill, -.25), 1.4, .6)
    p.path(blade, "none", line=outline(fill))
    return blade


@A("axe", "Axe", "items/tools/felling-axe", "axe", "felling axe with a long helve")
def axe(p):
    tool_shadow(p, w=200)
    L = 266
    with placed(p, 114, 128, 32, L):
        d = smooth([(-11, 30, 0), (11, 30, 0), (12, 120), (6, 200), (10, L - 34), (17, L - 12), (8, L), (-9, L - 2), (-12, L - 24),
                    (-9, 200), (-12, 120)], t=.8)
        p.path(d, HICKORY)
        with p.clip(d):
            p.path(smooth([(3, 20), (20, 20), (24, 300), (2, 300), (-2, 200), (3, 120)]), shade(HICKORY, -.16), line=False)
            for x in (-4, 2):
                p.stroke(smooth([(x, 40), (x + 2, 120), (x - 4, 200), (x - 1, L - 16)], closed=False), shade(HICKORY, -.32), 1.3, .55)
            p.stroke(smooth([(-7, 40), (-8, 120), (-4, 200), (-7, L - 16)], closed=False), shade(HICKORY, .35), 3, .8)
        axe_head(p, 1.0)
        p.oval(0, 2, 10, 3, shade(HICKORY, -.2), width=2)


@A("hatchet", "Hatchet", "items/tools/hatchet", "axe", "small one-hand axe")
def hatchet(p):
    tool_shadow(p, w=150)
    L = 196
    with placed(p, 116, 136, 30, L):
        p.tube(oval_d(-2, L + 2, 9, 18), LEATHER, 4)
        wood_handle(p, 30, L, 21, 24, BEECH, butt=1.32)
        p.circle(0, L - 16, 4.5, shade(BEECH, -.45), line=False)
        axe_head(p, 1.05, "#a9b1b9", polished=True, beard=14)


@A("adze", "Adze", "-", "-", "blade set across the handle (its edge square to the handle), unlike an axe's")
def adze(p):
    tool_shadow(p, w=170)
    L = 236
    with placed(p, 134, 136, 22, L):
        wood_handle(p, 28, L, 22, 25, ASH)
        blade = smooth([(-14, 2, 0), (-36, 4), (-60, 18), (-80, 44), (-98, 70, 0), (-60, 86, 0), (-60, 62), (-46, 40),
                        (-30, 32), (-14, 32, 0)], t=.8)
        forged(p, blade, (-90, 4, -14, 76), IRON, seed=9, marks=5)
        with p.clip(blade):
            p.stroke("M-98,70 L-60,86", "#e7ebee", 16, .9)
            p.stroke("M-98,70 L-60,86", outline(IRON), 2)
            p.stroke(smooth([(-16, 10), (-50, 20), (-76, 50)], closed=False), IRON_L, 4, .7)
        p.path(blade, "none", line=outline(IRON))
        poll = smooth([(-16, 0, 0), (16, 0, 0), (22, 4), (26, 12, 0), (26, 24, 0), (16, 34, 0), (-16, 34, 0)], t=.6)
        forged(p, poll, (-14, 2, 24, 32), IRON, seed=2, marks=3, edge=(-12, -5))


# ---- saws ------------------------------------------------------------------------------------------------------------
def saw_handle(p, x, y, fill=BEECH, s=1.0):
    """a handsaw's closed pistol grip (its blade end at the right, x, y the top of the blade joint)"""
    out = smooth([(x + 6 * s, y - 14 * s, 0), (x + 4 * s, y + 66 * s), (x - 18 * s, y + 96 * s, 0), (x - 66 * s, y + 92 * s, 0),
                  (x - 74 * s, y + 76 * s), (x - 60 * s, y + 46 * s), (x - 70 * s, y + 4 * s), (x - 54 * s, y - 22 * s, 0),
                  (x - 30 * s, y - 24 * s)], t=.8)
    hole = smooth([(x - 14 * s, y + 6 * s), (x - 14 * s, y + 56 * s), (x - 26 * s, y + 70 * s), (x - 46 * s, y + 68 * s),
                   (x - 40 * s, y + 40 * s), (x - 48 * s, y + 10 * s), (x - 34 * s, y - 4 * s)], t=.9)
    eo(p, out + " " + hole, fill)
    with clip_eo(p, out + " " + hole):
        p.path(poly([(x - 30 * s, y - 40 * s), (x + 20 * s, y - 40 * s), (x + 20 * s, y + 120 * s), (x - 40 * s, y + 120 * s)]), shade(fill, -.15), line=False)
        p.stroke(smooth([(x - 62 * s, y - 6 * s), (x - 52 * s, y + 30 * s), (x - 64 * s, y + 70 * s)], closed=False), shade(fill, .35), 3, .8)
    eo(p, out + " " + hole, "none", line=outline(fill))
    return out


@A("saw", "Handsaw", "items/tools/saw", "saw", "toothed blade, wooden grip")
def saw(p):
    tool_shadow(p, w=200)
    with p.group("rotate(-16 128 136) translate(128,136) scale(.94) translate(-136,-136)"):
        bl = [(70, 92, 0), (250, 138, 0), (252, 166, 0)] + teeth_pts((252, 166), (70, 166), 34, 5, side=-1)[1:]
        d = poly(bl)
        p.path(d, STEEL)
        with p.clip(d):
            p.path(poly([(60, 150), (260, 150), (260, 180), (60, 180)]), STEEL_D, line=False, opacity=.6)
            p.path(poly([(120, 80), (150, 80), (112, 180), (82, 180)]), WHITE, line=False, opacity=.55)
            p.path(poly([(170, 80), (180, 80), (142, 180), (132, 180)]), WHITE, line=False, opacity=.4)
        p.circle(240, 150, 3, shade(STEEL, -.2), width=1.5)
        saw_handle(p, 92, 92, BEECH)
        for x, y in ((80, 102), (80, 140), (62, 122)):
            p.circle(x, y, 4.5, BRASS, width=1.8)


@A("pit-saw", "Pit saw", "items/tools/pit-saw", "saw", "long two-man saw: a T tiller handle at the top, a box handle below")
def pit_saw(p):
    L = 274
    tool_shadow(p, w=200)
    with placed(p, 124, 130, 46, L):
        bl = [(-15, 30, 0)] + teeth_pts((15, 30), (11, L - 40), 18, 9, side=-1) + [(-11, L - 40, 0)]
        d = poly(bl)
        p.path(d, "#9da5ad")
        with p.clip(d):
            p.path(poly([(-20, 0), (-6, 0), (-6, L), (-20, L)]), WHITE, line=False, opacity=.45)
            p.path(poly([(6, 0), (40, 0), (40, L), (6, L)]), shade("#9da5ad", -.18), line=False)
        # the tiller: an iron strap up to a wooden cross-handle
        p.rect(-5, 8, 10, 30, IRON, r=2)
        rod(p, (-34, 10), (34, 10), 15, HICKORY)
        p.circle(0, 34, 3, IRON_L, width=1.5)
        # the box handle
        frame = rect_d(-26, L - 46, 52, 46, 7) + " " + rect_d(-14, L - 32, 28, 22, 4)
        eo(p, frame, HICKORY)
        p.rect(-11, L - 50, 22, 10, IRON, r=2)
        for y in (L - 44, L - 40):
            p.circle(0, y, 2, IRON_L, line=False)


@A("chainsaw", "Chainsaw", "-", "chainsaw", "motor body, chain bar")
def chainsaw(p):
    p.shadow(128, 220)
    # the guide bar and chain
    bar = rect_d(128, 150, 120, 30, 15)
    p.path(rect_d(124, 146, 128, 38, 19), "#3a3c40")
    p.path(bar, "#aab1b9")
    band(p, bar, 0, 0, WHITE, 0)
    with p.clip(bar):
        p.rect(120, 154, 140, 6, WHITE, line=False, opacity=.5)
    p.stroke(zig((132, 146), (236, 146), 18, -4) + zig((236, 184), (132, 184), 18, -4), "#3a3c40", 3)
    p.circle(234, 165, 4, "#7b8188", width=1.5)
    # the rear handle loop and body
    loop = "M52,150 L26,152 Q12,153 12,168 L12,196 Q12,210 28,210 L56,208"
    p.tube(loop, RUBBER, 13)
    p.path("M20,170 L36,172 L36,188 L20,186 Z", RED, width=2)
    body = smooth([(46, 150, 0), (70, 118), (120, 110), (146, 124), (150, 150), (146, 208, 0), (60, 214, 0), (48, 196)], t=.8)
    p.path(body, ORANGE)
    with p.clip(body):
        p.path(poly([(40, 186), (160, 186), (160, 230), (40, 230)]), shade(ORANGE, -.22), line=False)
        p.path(smooth([(60, 132), (100, 118), (130, 124)], closed=False), "none", line=shade(ORANGE, .4), width=5)
        for i in range(5):
            p.stroke("M%d,%d l10,0" % (64 + i * 0, 150 + i * 7), shade(ORANGE, -.4), 3)
    cover = smooth([(110, 140, 0), (150, 140), (150, 196), (110, 200, 0)], t=.5)
    p.path(cover, RUBBER)
    p.circle(130, 170, 7, "#5a5d63", width=2)
    # the top handle and hand guard
    p.tube(smooth([(56, 150), (66, 96), (108, 80), (130, 104), (128, 128)], closed=False), RUBBER, 12)
    p.poly([(138, 132), (150, 82), (160, 86), (152, 132)], "#4a4d53")
    p.rect(82, 202, 26, 9, RUBBER, r=4)
    p.oval(84, 112, 7, 4, "#e8e2d4", width=2)


# ---- drivers, spanners, pliers -------------------------------------------------------------------------------------------
@A("screwdriver", "Screwdriver", "-", "screwdriver", "flat-blade screwdriver, shown diagonally, working end up")
def screwdriver(p):
    tool_shadow(p)
    L = 250
    with placed(p, 128, 128, 40, L):
        shaft = smooth([(-8, 0, 0), (8, 0, 0), (7, 14, 0), (5, 26, 0), (5, 124, 0), (-5, 124, 0), (-5, 26, 0), (-7, 14, 0)])
        metal(p, shaft, CHROME, -3.5, -1.2, .8)
        p.rect(-8, -1, 16, 4, "#9aa1a9", r=1, width=1.8)
        rubber_grip(p, 118, L, 36, RED, ribs=0, accent=RUBBER, w1=34)
        p.rect(-12, 112, 24, 12, RED, r=4)


@A("spanner", "Spanner", "-", "spanner", "open-ended spanner, shown diagonally, working end up")
def spanner(p):
    tool_shadow(p)
    L = 250
    with placed(p, 128, 128, 40, L):
        top = jaw_d(0, 30, 30, 28, 30, -100)
        bot = jaw_d(0, L - 24, 24, 21, 24, 75)
        shaft = rect_d(-11, 40, 22, L - 80, 6)
        union(p, [shaft, top, bot], CHROME)
        p.rect(-5, 64, 10, L - 128, shade(CHROME, -.14), r=5, width=1.6)
        for d in (shaft, top, bot):
            band(p, d, -10, -6, WHITE, .8)
        with p.clip(top + bot):
            p.rect(-60, 0, 120, L + 20, CHROME, line=False, opacity=0)


@A("pliers", "Pliers", "-", "pliers", "combination pliers, shown diagonally, working end up")
def pliers(p):
    tool_shadow(p)
    L = 244
    with placed(p, 128, 128, 40, L):
        # handles: steel necks into red dipped grips
        for s in (-1, 1):
            rod(p, (s * 7, 96), (s * 24, 150), 16, "#8f979f", w1=13)
            rod(p, (s * 22, 140), (s * 34, L - 6), 18, RED, w1=20)
        nose = smooth([(0, 0, 0), (9, 6), (15, 40), (20, 72), (16, 100, 0), (-16, 100, 0), (-20, 72), (-15, 40), (-9, 6)], t=.8)
        metal(p, nose, "#a3abb3", -12, -6, .55)
        with p.clip(nose):
            p.path(poly([(4, -5), (30, -5), (30, 110), (4, 110)]), shade("#a3abb3", -.2), line=False)
        p.stroke("M0,4 L0,52", outline(STEEL), 2)
        p.stroke("".join("M-4,%d L4,%d" % (y, y + 2) for y in range(10, 46, 5)), outline(STEEL), 1.3, .8)
        p.path(smooth([(0, 54, 0), (5, 62), (0, 70, 0), (-5, 62)]), "#3b3e44", width=1.5)
        p.circle(0, 84, 8.5, CHROME, width=2.2)
        p.circle(-2, 82, 2.5, WHITE, line=False)


@A("tongs", "Blacksmith's tongs", "items/tools/tongs", "-", "long iron tongs gripping a glowing bar")
def tongs(p):
    L = 262
    tool_shadow(p, w=170)
    with placed(p, 122, 136, 46, L):
        for s in (-1, 1):
            rod(p, (s * 5, 84), (s * 15, L), 10, IRON, w1=8)
        # the glowing work piece held in the jaws
        hot = rect_d(-38, 6, 76, 16, 5)
        p.path(hot, "#e8572a", line="#8a2410")
        p.rect(-34, 10, 68, 6, "#ffc23a", r=3, line=False)
        for s in (-1, 1):
            jaw = smooth([(s * 4, 80), (s * 16, 52), (s * 16, 30), (s * 6, 12)], closed=False)
            p.tube(jaw, IRON, 12)
            p.stroke(jaw, IRON_L, 3, .7)
        p.circle(0, 76, 8, IRON_L, width=2.4)
        p.circle(0, 76, 3, IRON, line=False)
        # a ring slid over the reins to hold the grip
        p.rect(-16, L - 70, 32, 9, IRON_L, r=4, width=2.2)


# ---- the smithy --------------------------------------------------------------------------------------------------------
@A("anvil", "Anvil", "items/furniture/anvil", "anvil", "horned anvil on a stump")
def anvil(p):
    p.shadow(128, 140)
    # the stump
    BARK = "#6e4a2c"
    st = smooth([(70, 160, 0), (186, 160, 0), (188, 226), (176, 232), (128, 234), (80, 232), (68, 226)], t=.8)
    p.path(st, BARK)
    with p.clip(st):
        p.path(poly([(150, 150), (200, 150), (200, 240), (156, 240)]), shade(BARK, -.25), line=False)
        p.stroke("M86,172 L84,226 M104,176 L106,230 M140,174 L138,232 M164,170 L168,228", shade(BARK, -.4), 2)
        p.stroke("M96,170 L95,220 M124,172 L126,224", shade(BARK, .25), 2, .8)
    p.oval(128, 160, 58, 12, "#d9b07a")
    p.stroke(oval_d(128, 160, 40, 8) + oval_d(128, 160, 20, 4), shade("#d9b07a", -.25), 1.3)
    body = smooth([(12, 100, 0), (40, 90), (76, 86, 0), (76, 80, 0), (222, 80, 0), (222, 106, 0), (198, 108), (172, 112, 0),
                   (160, 132), (170, 150), (186, 160, 0), (72, 160, 0), (88, 150), (98, 132), (98, 118, 0), (64, 114), (34, 106)], t=.7)
    forged(p, body, (20, 84, 216, 158), IRON, seed=4, marks=7)
    with p.clip(body):
        p.path(poly([(0, 140), (256, 140), (256, 170), (0, 170)]), shade(IRON, -.3), line=False, opacity=.7)
        p.path(poly([(30, 94), (96, 90), (96, 96), (30, 100)]), IRON_L, line=False, opacity=.6)
        p.path(poly([(30, 110), (100, 116), (100, 124), (30, 118)]), shade(IRON, -.3), line=False, opacity=.7)
    p.rect(76, 79, 144, 7, "#c9cfd5", r=1.5, width=2)
    p.rect(198, 81, 9, 4, "#2a2c30", line=False)
    p.circle(186, 83, 2, "#2a2c30", line=False)


@A("bellows", "Bellows", "items/furniture/bellows", "bellows", "leather bellows with handles")
def bellows(p):
    p.shadow(130, 200)
    with p.group("translate(128,232) scale(.93) translate(-128,-232)"):
        W = "#b37a48"
        # bottom board (its edge), the pleated leather, the top board seen from above, a brass nozzle
        bot = smooth([(50, 196, 0), (110, 210), (176, 214), (212, 206), (214, 216), (176, 226), (108, 222), (48, 204, 0)], t=.8)
        p.path(bot, shade(W, -.2))
        rod(p, (206, 212), (246, 214), 12, shade(W, -.1))
        lea = smooth([(56, 186, 0), (100, 150), (160, 130), (206, 132), (224, 160), (214, 208), (176, 216), (110, 212), (54, 198, 0)], t=.8)
        p.path(lea, LEATHER)
        with p.clip(lea):
            for i in range(5):
                x = 96 + i * 26
                p.stroke(smooth([(x, 140), (x + 6, 170), (x - 2, 214)], closed=False), shade(LEATHER, -.35), 2.2)
                p.stroke(smooth([(x + 8, 140), (x + 14, 170), (x + 7, 214)], closed=False), shade(LEATHER, .25), 2, .7)
        top = smooth([(52, 170, 0), (94, 128), (150, 104), (196, 104), (222, 122), (216, 152), (176, 168), (110, 178), (54, 184, 0)], t=.8)
        p.path(top, W)
        grain(p, top, 70, 110, 220, 176, shade(W, -.3), n=3, seed=4)
        with p.clip(top):
            p.path(smooth([(60, 186), (120, 172), (190, 160), (230, 140), (240, 200), (60, 200)]), shade(W, -.16), line=False)
        rod(p, (212, 128), (248, 112), 14, W)
        for x, y in ((80, 182), (110, 186), (140, 182), (170, 172), (198, 160)):
            p.circle(x, y, 2.6, BRASS, width=1.3)
        noz = poly([(8, 196), (56, 178), (60, 196), (12, 204)])
        metal(p, noz, BRASS, 0, 0, 0)
        with p.clip(noz):
            p.stroke("M8,198 L58,184", shade(BRASS, .45), 3, .8)
        p.rect(50, 176, 14, 26, shade(BRASS, -.1), r=3, width=2.2)


# ---- edge tools ---------------------------------------------------------------------------------------------------------
@A("chisel", "Chisel", "-", "chisel", "wood chisel, shown diagonally, working end up")
def chisel(p):
    tool_shadow(p)
    L = 250
    with placed(p, 128, 128, 40, L):
        blade = poly([(-15, 0), (15, 0), (13, 108), (6, 122), (-6, 122), (-13, 108)])
        metal(p, blade, STEEL, -11, -5, .6)
        p.poly([(-15, 0), (15, 0), (14.6, 14), (-14.6, 14)], "#e1e6ea", width=2)
        p.rect(-8, 118, 16, 16, STEEL_D, r=2, width=2)
        ferrule(p, 130, 30, 12, BRASS)
        wood_handle(p, 140, L - 12, 30, 33, BEECH, swell=False)
        p.rect(-16, L - 16, 32, 10, STEEL_D, r=3, width=2)
        p.rect(-13, L - 8, 26, 8, BEECH, r=(0, 0, 6, 6), width=2)


@A("wood-plane", "Hand plane", "-", "-", "wooden smoothing plane: coffin body, iron and wedge in the mouth, a shaving")
def wood_plane(p):
    p.shadow(128, 220)
    fd, td, whole = soft_box(p, 18, 158, 196, 58, 30, 30, BEECH, r=16)
    grain(p, fd, 20, 162, 210, 212, shade(BEECH, -.3), n=3, seed=1)
    with p.clip(td):
        p.stroke("M60,146 C100,140 150,150 200,140", shade(BEECH, -.25), 1.3, .5)
    # the mouth: a dark slot in the top, the wedge and the iron leaning back out of it
    p.poly([(118, 150), (150, 150), (162, 138), (130, 138)], "#3b2a1e", width=2)
    iron = poly([(126, 148), (146, 148), (112, 76), (92, 76)])
    metal(p, iron, STEEL, 96, 104, .6)
    wedge = smooth([(132, 148, 0), (152, 148, 0), (128, 96), (122, 70), (108, 64), (100, 74), (110, 100)], t=.7)
    p.path(wedge, shade(BEECH, .12))
    with p.clip(wedge):
        p.stroke("M146,146 L112,70", shade(BEECH, -.2), 6)
    # a curled shaving coming out of the mouth
    sh = "#f2d7a4"
    p.path(smooth([(148, 142), (176, 120), (206, 108), (226, 118), (222, 138), (204, 140), (198, 126), (184, 128),
                   (170, 140), (156, 146)], t=.8), sh, line=shade(sh, -.4), width=2)
    p.stroke(smooth([(158, 138), (186, 118), (212, 116)], closed=False), shade(sh, -.2), 1.4)


# ---- drills, files, bars --------------------------------------------------------------------------------------------------
@A("brace-drill", "Brace and bit", "-", "drill", "cranked hand drill: a wooden head pad, the crank's wooden grip, a chuck and an auger bit")
def brace_drill(p):
    p.shadow(130, 90, opacity=.14)
    crank = smooth([(122, 48), (122, 70, 0), (178, 92, 0), (178, 150, 0), (122, 170, 0), (122, 178)], closed=False, t=.35)
    p.tube(crank, STEEL, 9)
    p.stroke(crank, WHITE, 2.4, .6)
    # the head pad and the crank grip, both turned wood
    p.rect(114, 40, 16, 12, STEEL_D, r=2, width=2)
    head = smooth([(84, 40, 0), (88, 26), (104, 16), (140, 16), (156, 26), (160, 40, 0)], t=.8)
    p.path(head, WALNUT)
    with p.clip(head):
        p.rect(84, 32, 80, 10, shade(WALNUT, -.25), line=False)
        p.stroke("M96,24 Q122,16 146,22", shade(WALNUT, .4), 3, .8)
    g = rect_d(166, 98, 24, 46, 11)
    p.path(g, BEECH)
    with p.clip(g):
        p.rect(180, 90, 14, 60, shade(BEECH, -.18), line=False)
        p.rect(170, 92, 5, 60, shade(BEECH, .35), line=False, opacity=.8)
    # the chuck and an auger bit with its lead screw
    ch = poly([(110, 176), (134, 176), (130, 202), (114, 202)])
    metal(p, ch, STEEL, 114, 119, .7)
    p.stroke("M112,186 H132 M113,192 H131", STEEL_D, 1.5)
    with p.group("translate(122,232) rotate(180)"):
        twist_bit(p, 0, 34, 12, STEEL, shank=.05)


@A("power-drill", "Power drill", "-", "drill", "cordless drill, shown diagonally, working end up")
def power_drill(p):
    tool_shadow(p, w=170)
    TEAL = "#c6cacf"   # light grey housing
    SLATE = "#6f7f91"
    with p.group("rotate(-30 128 150) translate(-4,10)"):
        # the bit and chuck at the front (right)
        with p.group("translate(250,98) rotate(90)"):
            twist_bit(p, 0, 52, 11, STEEL, shank=.2)
        ch = smooth([(168, 80, 0), (200, 84, 0), (204, 92), (204, 104), (200, 112, 0), (168, 116, 0)], t=.6)
        p.path(ch, RUBBER)
        p.rect(168, 78, 10, 40, "#9aa1a9", r=2, width=2)
        with p.clip(ch):
            p.stroke("M182,84 V114 M189,84 V114 M196,86 V112", "#55585e", 2)
        # the handle and battery
        hd = smooth([(84, 116, 0), (126, 116, 0), (122, 150), (128, 188, 0), (86, 190, 0), (84, 150)], t=.7)
        p.path(hd, "#3a3c40")
        with p.clip(hd):
            p.stroke("".join("M80,%d L130,%d" % (y, y - 4) for y in range(140, 192, 9)), "#4b4f55", 2)
        bat = smooth([(62, 184, 0), (150, 184, 0), (152, 218, 0), (60, 218, 0)], t=.5)
        p.path(rpoly_d([(62, 184), (150, 184), (152, 218), (60, 218)], 6), "#222327")
        p.rect(66, 196, 82, 8, SLATE, r=3, width=2)
        # the motor housing
        body = smooth([(50, 92), (60, 70), (100, 64), (150, 66), (170, 76, 0), (170, 120, 0), (130, 124), (90, 124), (58, 118)], t=.8)
        p.path(body, TEAL)
        with p.clip(body):
            p.path(poly([(40, 104), (180, 108), (180, 140), (40, 140)]), shade(TEAL, -.25), line=False)
            p.stroke("M70,74 Q110,66 150,70", shade(TEAL, .45), 4, .8)
            p.stroke("M62,88 V108 M70,86 V110 M78,86 V110", outline(TEAL), 2.4)
        p.path(smooth([(118, 120, 0), (130, 120), (136, 134), (126, 142, 0)], t=.8), "#2b2d31", width=2)
        p.rect(140, 70, 18, 12, RUBBER, r=4, width=2)


@A("file", "File", "-", "file", "steel file with a cross-cut face and a bare tang")
def file_(p):
    tool_shadow(p)
    L = 250
    FC = "#7b838b"
    with placed(p, 124, 132, 38, L):
        blade = smooth([(-8, 0, 0), (8, 0, 0), (13, 30), (15, 90), (15, 176, 0), (-15, 176, 0), (-15, 90), (-13, 30)], t=.7)
        p.path(blade, FC)
        with p.clip(blade):
            s = "".join("M-20,%d L20,%d" % (y, y - 16) for y in range(0, 200, 5))
            p.stroke(s, shade(FC, -.35), 1.2, .9)
            s = "".join("M-20,%d L20,%d" % (y, y + 9) for y in range(-10, 190, 8))
            p.stroke(s, shade(FC, .3), 1.0, .7)
            p.rect(-8, -5, 5, 190, WHITE, line=False, opacity=.35)
        p.path(blade, "none", line=outline(FC))
        tang = poly([(-12, 174), (12, 174), (8, 192), (2, L), (-2, L), (-8, 192)])
        metal(p, tang, "#9aa1a9", -5, -2, .5)


@A("crowbar", "Crowbar", "-", "crowbar", "curved iron bar: a gooseneck nail claw at one end, a flat chisel at the other")
def crowbar(p):
    tool_shadow(p, w=160)
    L = 250
    with placed(p, 118, 132, 24, L):
        bar = "M0,%d L0,62 C0,22 14,4 38,4 C56,4 66,20 62,40" % (L - 26)
        p.tube(bar, RED, 15)
        p.stroke("M-3,%d L-3,62 C-3,24 12,8 36,8" % (L - 30), shade(RED, .35), 3, .8)
        claw = smooth([(56, 30, 0), (72, 30, 0), (70, 52), (62, 64, 0), (54, 52)], t=.7)
        metal(p, claw, "#9aa1a9", 0, 0, 0)
        p.stroke("M63,34 L63,58", outline(STEEL), 2)
        tip = poly([(-7.5, L - 30), (7.5, L - 30), (12, L - 6), (8, L), (-6, L + 2)])
        metal(p, tip, "#9aa1a9", -5, -1, .5)


@A("pickaxe", "Pickaxe", "items/tools/pickaxe", "pickaxe", "pointed pick head: a point one end, a narrow chisel the other")
def pickaxe(p):
    tool_shadow(p, w=180)
    L = 236
    with placed(p, 126, 138, 28, L):
        wood_handle(p, 18, L, 22, 26, ASH)
        head = smooth([(-104, 52, 0), (-70, 16), (-30, 0), (0, -4), (30, 0), (68, 14), (96, 36, 0), (92, 50, 0), (60, 32),
                       (28, 22), (0, 20), (-28, 22), (-66, 34)], t=.8)
        forged(p, head, (-90, 0, 90, 30), IRON, seed=7, marks=7)
        with p.clip(head):
            p.stroke(smooth([(-90, 34), (-50, 10), (0, 2), (50, 8), (88, 32)], closed=False), IRON_L, 4, .8)
        p.path(head, "none", line=outline(IRON))
        p.rect(-15, -8, 30, 32, shade(IRON, .12), r=4)
        p.oval(0, -6, 9, 3, shade(ASH, -.2), width=2)


# ---- digging -----------------------------------------------------------------------------------------------------------
@A("shovel", "Shovel", "-", "shovel", "scoop shovel with turned-up sides and a D grip, shown diagonally, working end up")
def shovel(p):
    tool_shadow(p, w=180)
    L = 330
    BC = "#5d7f9c"
    with p.group("translate(124,134) scale(.76) translate(-124,-134)"), placed(p, 124, 134, 38, L):
        wood_handle(p, 112, L - 34, 20, 20, ASH, swell=False)
        eo(p, smooth([(-10, L - 40, 0), (10, L - 40, 0), (24, L - 22), (24, L - 2, 0), (-24, L - 2, 0), (-24, L - 22)], t=.7) + " " +
           smooth([(-14, L - 12), (14, L - 12), (12, L - 20), (0, L - 28), (-12, L - 20)], t=.8), RUBBER)
        bl = smooth([(-46, 0, 0), (46, 0, 0), (46, 70), (38, 92), (14, 104, 0), (-14, 104, 0), (-38, 92), (-46, 70)], t=.7)
        p.path(bl, BC)
        with p.clip(bl):
            p.path(smooth([(-34, -4, 0), (34, -4, 0), (32, 72), (14, 90), (-14, 90), (-32, 72)], t=.7), shade(BC, .18), line=False)
            p.path(poly([(34, -10), (60, -10), (60, 120), (34, 120)]), shade(BC, -.25), line=False)
            p.rect(-50, -4, 100, 6, "#c9ced4", line=False, opacity=.9)
            p.stroke("M-22,14 L-24,72", WHITE, 4, .4)
        p.path(bl, "none", line=outline(BC))
        p.stroke("M-34,4 L-32,72 M34,4 L32,72", shade(BC, -.35), 2, .8)
        sock = poly([(-12, 98), (12, 98), (10, 128), (-10, 128)])
        p.path(sock, shade(BC, -.1))
        p.circle(0, 118, 2.6, STEEL, width=1.4)


@A("spade", "Spade", "items/tools/spade", "spade", "flat-blade digging spade with a wooden D grip, standing on its blade")
def spade(p):
    p.shadow(128, 120)
    with p.group("rotate(6 128 232) translate(128,232) scale(1.03) translate(-128,-232)"):
        # the D handle
        eo(p, smooth([(116, 62, 0), (104, 38), (102, 22), (154, 22), (152, 38), (140, 62, 0)], t=.7) + " " +
           smooth([(114, 32), (142, 32), (140, 40), (128, 52), (116, 40)], t=.8), HICKORY)
        rod(p, (106, 24), (150, 24), 12, HICKORY)
        # the shaft into the blade's straps
        sh = rect_d(119, 56, 18, 104, 3)
        p.path(sh, ASH)
        with p.clip(sh):
            p.rect(130, 50, 10, 120, shade(ASH, -.18), line=False)
            p.rect(122, 50, 4, 120, shade(ASH, .35), line=False, opacity=.8)
        strap = poly([(118, 158), (138, 158), (140, 112), (136, 110), (132, 150), (124, 150), (120, 110), (116, 112)])
        p.path(strap, "#9aa1a9", width=2.2)
        bl = smooth([(92, 150, 0), (164, 150, 0), (162, 214), (160, 230, 0), (96, 230, 0), (94, 214)], t=.6)
        metal(p, bl, STEEL, 100, 112, .6)
        with p.clip(bl):
            p.rect(80, 150, 100, 10, shade(STEEL, -.25), line=False)
            p.rect(80, 222, 100, 10, "#e6eaee", line=False)
            p.rect(148, 150, 20, 90, shade(STEEL, -.15), line=False)
        p.path(bl, "none", line=outline(STEEL))
        p.path(smooth([(116, 150, 0), (140, 150, 0), (134, 166), (128, 168), (122, 166)], t=.7), "#9aa1a9", width=2)


def trowel(p, s=1.0, mortar=False, BL="#b9c1c9"):
    """a mason's pointing trowel lying on its blade (local coordinates: heel at (0, 0), tip to +x), handle up to -x"""
    blade = smooth([(0, -18 * s, 0), (120 * s, -2 * s, 0), (2 * s, 22 * s, 0), (-8 * s, 12 * s), (-8 * s, -8 * s)], t=.6)
    p.path(poly([(2 * s, 26 * s), (120 * s, 2 * s), (120 * s, -2 * s), (2 * s, 22 * s)]), shade(BL, -.35), width=2)
    metal(p, blade, BL, 0, 0, 0)
    with p.clip(blade):
        p.path(poly([(0, -30), (130 * s, -4 * s), (130 * s, 40), (0, 40)]), shade(BL, -.12), line=False)
        p.stroke("M%s,%s L%s,%s" % (f(4 * s), f(-12 * s), f(100 * s), f(-3 * s)), WHITE, 3 * s, .7)
    if mortar:
        p.shape([(30 * s, 4 * s), (44 * s, -16 * s), (70 * s, -20 * s), (90 * s, -6 * s), (80 * s, 10 * s), (50 * s, 14 * s)], "#a9a49b")
        p.oval(52 * s, -10 * s, 9 * s, 4 * s, "#c8c3ba", line=False)
    shank = smooth([(-2 * s, 0), (-12 * s, -22 * s, 0), (-30 * s, -30 * s)], closed=False)
    p.tube(shank, "#8d969f", 5 * s)
    with p.group("translate(%s,%s) rotate(%s)" % (f(-30 * s), f(-30 * s), 66)):
        p.rect(-7 * s, 0, 14 * s, 8 * s, BRASS, r=2, width=2)
        wood_handle(p, 8 * s, 64 * s, 14 * s, 17 * s, WALNUT, n=1)
    return blade


@A("trowel", "Trowel", "-", "-", "mason's pointing trowel: a diamond steel blade, cranked shank, wooden handle")
def trowel_(p):
    p.shadow(140, 200, y=GROUND - 22)
    with p.group("translate(110,176) rotate(-8) scale(1.12)"):
        trowel(p, 1.0)


@A("spirit-level", "Spirit level", "-", "-", "aluminium bar with bubble vials")
def spirit_level(p):
    p.shadow(128, 236)
    Y = "#c3c9cf"
    p.raw('<g transform="translate(0,44)">')
    fd, td, sd = p.box(12, 138, 220, 48, 12, 12, Y)
    with p.clip(fd):
        p.rect(0, 174, 256, 14, shade(Y, -.18), line=False)
        p.rect(0, 142, 256, 4, shade(Y, .4), line=False)
    for x in (12, 210):
        p.rect(x, 138, 22, 48, "#6b7178", r=2)
    # the vials: the middle one level, the end one plumb
    p.rect(94, 146, 68, 32, "#2f3338", r=6, width=2)
    v = rect_d(100, 152, 56, 20, 10)
    p.path(v, "#c6e06a")
    p.oval(126, 160, 9, 5, "#f4fbe0", line=False)
    p.stroke("M118,152 V172 M138,152 V172", "#2f3338", 1.6)
    p.rect(46, 146, 30, 32, "#2f3338", r=6, width=2)
    p.rect(54, 149, 14, 26, "#c6e06a", r=7)
    p.oval(61, 156, 3.5, 4, "#f4fbe0", line=False)
    p.rect(180, 152, 20, 20, "#2f3338", r=10)
    p.raw("</g>")


@A("tape-measure", "Tape measure", "-", "tape", "retractable tape, shown diagonally, working end up")
def tape_measure(p):
    p.shadow(100, 140)
    # the blade, rising from the case's mouth to its hook
    tp = poly([(124, 206), (224, 44), (240, 52), (138, 212)])
    p.path(tp, YELLOW)
    with p.clip(tp):
        p.stroke("".join("M%s,%s l%s,%s" % (f(126 + 100 * t / 20), f(206 - 162 * t / 20), 6 if t % 2 else 10, 4 if t % 2 else 6.4)
                         for t in range(1, 20)), "#2a2a2a", 1.6)
        p.stroke("M138,212 L240,52", shade(YELLOW, -.25), 4)
    hook = poly([(220, 40), (236, 30), (248, 50), (242, 54), (234, 40), (226, 46)])
    p.path(hook, STEEL, width=2.2)
    # the case: yellow body in a black rubber bumper, a lock slider and a belt clip
    case = rpoly_d([(26, 112), (128, 112), (142, 126), (142, 226), (26, 226)], 22)
    p.path(case, "#5d636b")
    inner = oval_d(82, 170, 46, 46)
    p.path(inner, "#cdd3d9")
    with p.clip(inner):
        p.path(poly([(100, 120), (140, 120), (140, 220), (70, 220)]), shade("#cdd3d9", -.18), line=False)
        p.stroke("M54,140 Q70,128 92,128", WHITE, 4, .8)
    p.circle(82, 170, 14, "#aeb6bf", width=2)
    p.circle(82, 170, 5, "#5a5d63", line=False)
    p.rect(40, 104, 34, 12, "#3a3c40", r=5, width=2)
    p.rect(118, 200, 26, 16, "#5a5d63", r=3, width=2)


@A("vice", "Vice", "-", "clamp", "bench vice in cast iron: jaws with steel plates, a T-bar screw handle")
def vice(p):
    p.shadow(130, 200)
    VB = "#2d5f9a"
    p.rect(60, 212, 150, 14, shade(VB, -.15), r=4)
    p.oval(140, 212, 62, 7, shade(VB, -.25))
    # the slide bar and the screw going out to the left
    p.rect(52, 146, 110, 18, shade(VB, -.2), r=3)
    sc = rect_d(18, 172, 60, 12, 3)
    p.path(sc, "#9aa1a9")
    with p.group("translate(48,178) rotate(90)"):
        threads(p, sc.replace("", ""), -30, 30, 6, 6, STEEL_D)
    rod(p, (22, 132), (22, 222), 9, "#c9ced4")
    p.circle(22, 130, 7, "#c9ced4", width=2.4)
    p.circle(22, 224, 7, "#c9ced4", width=2.4)
    # the moving jaw (left) and the fixed body (right) with its anvil
    mj = smooth([(70, 90, 0), (116, 90, 0), (116, 190, 0), (84, 196, 0), (72, 170), (64, 150, 0), (72, 130)], t=.6)
    p.path(mj, VB)
    fb = smooth([(124, 90, 0), (170, 90, 0), (172, 106, 0), (214, 106, 0), (214, 132, 0), (190, 140), (196, 212, 0), (126, 212, 0)], t=.6)
    p.path(fb, VB)
    for d in (mj, fb):
        with p.clip(d):
            p.path(poly([(150, 80), (230, 80), (230, 220), (156, 220)]), shade(VB, -.2), line=False)
            p.stroke("M74,98 V180 M132,98 V200", shade(VB, .3), 4, .7)
    p.rect(172, 104, 42, 8, "#9aa1a9", r=2, width=2)
    for x in (104, 124):
        jp = rect_d(x, 86, 12, 30, 1)
        p.path(jp, "#9aa1a9", width=2)
        with p.clip(jp):
            p.stroke("".join("M%d,%d l12,-6" % (x, y) for y in range(92, 120, 5)), STEEL_D, 1.3)
    p.circle(96, 168, 6, "#9aa1a9", width=2)


@A("clamp", "G-clamp", "-", "clamp", "C-shaped clamp, shown diagonally, working end up")
def clamp(p):
    tool_shadow(p, w=150)
    CB = RED
    with p.group("rotate(-24 128 128) translate(-12,8) scale(.94)"):
        frame = "M200,52 L118,52 C76,52 62,74 62,104 L62,134 C62,166 76,184 118,184 L196,184"
        p.tube(frame, CB, 26)
        p.stroke("M200,52 L118,52 C76,52 62,74 62,104 L62,134 C62,166 76,184 118,184 L196,184", shade(CB, -.2), 9)
        p.stroke("M196,46 L118,46 C82,46 68,66 68,96", shade(CB, .35), 3, .8)
        p.rect(184, 48, 30, 30, CB, r=3)
        p.rect(182, 172, 32, 26, CB, r=4)
        # the screw with its swivel pad and T bar
        sc = rect_d(190, 98, 12, 132, 2)
        p.path(sc, "#b7bec6")
        with p.group("translate(196,0)"):
            threads(p, "M-6,98 h12 v100 h-12 Z", 102, 196, 6, 6, STEEL_D)
        p.rect(178, 90, 36, 10, "#9aa1a9", r=3, width=2.2)
        rod(p, (168, 226), (224, 226), 8, "#c9ced4")


@A("toolbox", "Toolbox", "-", "toolbox", "red steel box, lid open, a lift-out tray of tools")
def toolbox(p):
    p.shadow(128, 210)
    TB = RED
    # the lid, opened back on its hinge
    lid = poly([(54, 106), (234, 106), (220, 46), (40, 46)])
    p.path(lid, shade(TB, -.35))
    p.path(poly([(62, 100), (226, 100), (216, 54), (52, 54)]), shade(TB, -.45), line=False)
    # the tray and the tools in it
    p.path(poly([(30, 124), (210, 124), (234, 106), (54, 106)]), "#3a2a28")
    rod(p, (70, 116), (120, 88), 12, YELLOW)
    p.path(capsule_d((118, 90), (160, 66), 4, 3), CHROME)
    p.path(jaw_d(166, 62, 11, 10, 9, -40), CHROME, width=2.2)
    rod(p, (140, 118), (196, 96), 10, HICKORY)
    p.rect(186, 82, 16, 30, "#5a5d63", r=3, width=2.2)
    p.path(poly([(36, 128), (204, 128), (226, 112), (226, 122), (204, 140), (36, 140)]), "#9aa1a9", width=2.2)
    # the box
    fd, td, sd = p.box(30, 128, 180, 96, 24, 22, TB, top=TB)
    with p.clip(fd):
        p.rect(30, 128, 180, 12, shade(TB, .25), line=False)
        p.rect(30, 212, 180, 12, shade(TB, -.2), line=False)
    for x in (62, 166):
        p.rect(x - 10, 144, 20, 26, "#c9ced4", r=3, width=2)
        p.rect(x - 4, 150, 8, 8, "#7d8289", r=1, line=False)
    p.rect(98, 176, 44, 8, shade(TB, -.25), r=3, width=2)


# ---- fixings --------------------------------------------------------------------------------------------------------------
@A("nail", "Nail", "-", "-", "iron nail, shown diagonally, point up")
def nail(p):
    tool_shadow(p, w=120)
    L = 236
    NC = "#9aa1a9"
    with placed(p, 128, 128, 40, L):
        sh = poly([(0, 0), (8, 40), (8, L - 14), (-8, L - 14), (-8, 40)])
        metal(p, sh, NC, -5, -2, .6)
        with p.clip(sh):
            p.stroke("".join("M-10,%d L10,%d" % (y, y - 3) for y in range(L - 40, L - 14, 5)), shade(NC, -.3), 1.6)
        hd = rect_d(-24, L - 16, 48, 12, 4)
        metal(p, hd, NC, -16, -8, .6)


@A("screw", "Screw", "-", "screw", "brass wood screw, shown diagonally, point up")
def screw(p):
    tool_shadow(p, w=120)
    L = 226
    with placed(p, 128, 128, 40, L):
        l_edge = [(0, 0, 0)] + [(-(2 + 9 * min(1, y / 90)) - (4 if i % 2 else 0), y, 0) for i, y in enumerate(range(8, 156, 8))]
        r_edge = [((2 + 9 * min(1, y / 90)) + (4 if i % 2 == 0 else 0), y + 4, 0) for i, y in enumerate(range(8, 156, 8))]
        sh = poly(l_edge + [(-11, L - 24), (11, L - 24)] + r_edge[::-1])
        metal(p, sh, BRASS, -6, -2, .6)
        with p.clip(sh):
            p.stroke("".join("M-14,%d L14,%d" % (y + 4, y) for y in range(8, 156, 8)), shade(BRASS, -.35), 1.6)
        hd = poly([(-11, L - 26), (11, L - 26), (27, L - 4), (27, L), (3, L), (3, L - 7), (-3, L - 7), (-3, L), (-27, L), (-27, L - 4)])
        metal(p, hd, BRASS, -16, -8, .6)


@A("nut-bolt", "Nut and bolt", "-", "bolt", "hex bolt with a nut run onto its thread")
def nut_bolt(p):
    tool_shadow(p, w=130)
    L = 220
    ZC = "#b9c1c9"
    with placed(p, 128, 128, 40, L):
        sh = poly([(-8, 0), (8, 0), (11, 4), (11, L - 26), (-11, L - 26), (-11, 4)])
        metal(p, sh, ZC, -7, -3, .6)
        threads(p, sh, 4, 128, 12, 6, shade(ZC, -.35))
        p.rect(-22, L - 30, 44, 6, shade(ZC, -.1), r=2, width=2)
        hex_side(p, -24, L - 26, 48, 26, ZC)
        p.rect(-28, 92, 56, 6, shade(ZC, .1), r=2, width=2)
        hex_side(p, -26, 66, 52, 26, ZC)


# ---- ladders, barrows, rope --------------------------------------------------------------------------------------------
@A("ladder", "Ladder", "items/tools/ladder", "ladder", "wooden ladder leaning, its rails closing a little to the top")
def ladder(p):
    p.shadow(116, 110)
    with rot(p, 128, 232, 14):
        for i in range(8):
            y = 206 - i * 26
            k = (232 - y) / 216
            x0, x1 = 86 + 14 * k, 170 - 14 * k
            rod(p, (x0, y), (x1, y), 10, shade(HICKORY, -.08))
        for x0, x1, s in ((80, 96, 0), (176, 160, 1)):
            r = poly([(x0 - 8, 232), (x0 + 8, 232), (x1 + 7, 16), (x1 - 7, 16)])
            p.path(r, HICKORY)
            grain(p, r, x0 - 10, 16, x0 + 30, 232, shade(HICKORY, -.3), n=2, vertical=True, seed=s)
            with p.clip(r):
                p.path(poly([(x0 + 2, 240), (x0 + 12, 240), (x1 + 12, 0), (x1 + 2, 0)]), shade(HICKORY, -.18), line=False)


@A("stepladder", "Stepladder", "items/modern/household/stepladder", "ladder", "aluminium A-frame step ladder")
def stepladder(p):
    p.shadow(132, 190)
    AL = "#c4cad0"
    # back legs
    for a, b in (((112, 36), (178, 226)), ((140, 36), (214, 226))):
        p.path(capsule_d(a, b, 9, 10), shade(AL, -.12), width=2.4)
    p.path(capsule_d((130, 150), (190, 156), 4, 4), "#8d969f", width=2)
    # the front: rails and treads
    for i, y in enumerate((80, 122, 164, 206)):
        k = (232 - y) / 196
        xl, xr = 52 + 34 * k, 152 - 24 * k
        p.poly([(xl, y), (xr, y), (xr + 10, y - 8), (xl + 10, y - 8)], shade(AL, .15), width=2)
        p.rect(xl, y, xr - xl, 8, shade(AL, -.1), r=1, width=2)
    for x0, x1 in ((52, 86), (152, 128)):
        r = poly([(x0 - 6, 230), (x0 + 6, 230), (x1 + 5, 36), (x1 - 5, 36)])
        metal(p, r, AL, x0 - 3, x0 + 1, .6)
        p.rect(x0 - 8, 224, 16, 8, RUBBER, r=2, width=2)
    p.rect(214 - 8, 222, 16, 8, RUBBER, r=2, width=2)
    p.rect(178 - 8, 222, 16, 8, RUBBER, r=2, width=2)
    p.box(76, 30, 70, 12, 14, 8, "#4f6f8f")


@A("wheelbarrow", "Wheelbarrow", "items/tools/wheelbarrow", "wheelbarrow", "single wooden wheel, wooden tray on two shafts, side view facing right")
def wheelbarrow(p):
    p.shadow(124, 214)
    W = "#b9814a"
    from vehiclelib import wheel
    sy = lambda x: 132 + (x - 10) * .32   # the near shaft's top line
    # the far shaft and far leg, the wheel, the tray, the near leg and shaft
    p.path(capsule_d((22, 126), (206, 186), 10, 10), shade(W, -.25), width=2.4)
    p.path(poly([(108, 160), (118, 160), (114, 226), (104, 226)]), shade(W, -.25), width=2.4)
    wheel(p, 206, 194, 34, kind="wood", tyre=IRON, rim=shade(W, .05), spokes=8)
    tray = poly([(36, 100), (220, 88), (186, sy(186) + 2), (84, sy(84) + 2)])
    p.path(tray, W)
    with p.clip(tray):
        for k in (.36, .68):
            p.stroke("M20,%s L240,%s" % (f(100 + 64 * k - 2), f(88 + 98 * k - 14)), shade(W, -.4), 2)
        p.path(poly([(160, 70), (240, 70), (210, 200), (150, 200)]), shade(W, -.15), line=False)
        p.stroke("M40,104 L216,93", shade(W, .4), 3, .8)
    p.path(poly([(36, 100), (220, 88), (216, 97), (40, 108)]), shade(W, .15), width=2)
    for x0, x1 in ((98, 104), (166, 170)):
        p.poly([(x0 - 4, 99), (x0 + 4, 99), (x1 + 4, sy(x1)), (x1 - 4, sy(x1))], IRON, width=1.6)
    p.path(poly([(92, sy(92)), (104, sy(104)), (98, 228), (86, 228)]), W, width=2.6)
    p.path(capsule_d((10, 138), (206, 200), 12, 12), W, width=2.6)
    p.stroke("M16,135 L120,167", shade(W, .4), 2.4, .8)
    p.circle(206, 194, 6, "#7d8289", width=2)


def ribbon(pts, w):
    from furniturelib import ribbon_d
    return ribbon_d(pts, w)


@A("rope-coil", "Coil of rope", "items/tools/rope-coil", "rope", "coiled hemp rope, its end whipped")
def rope_coil(p):
    p.shadow(128, 220, y=GROUND - 4)
    RC = "#d2ac6e"
    cy = 168
    # the loose end leaves the outer turn and trails off to the right
    end = smooth([(200, 190), (226, 206), (238, 222)], closed=False)
    for rx in (98, 80, 62, 44):
        d = oval_d(128, cy, rx, rx * .44)
        p.tube(d, RC, 16)
        dashed(p, d, shade(RC, -.35), 13, "2.5 5", cap="butt")
        p.stroke(arc_d(128, cy, rx, rx * .44, 200, 340), shade(RC, .35), 3, .7)
    for rx in (70, 52):
        d = arc_d(128, cy - 14, rx, rx * .44, 150, 390, n=16)
        p.tube(d, shade(RC, .05), 16)
        dashed(p, d, shade(RC, -.35), 13, "2.5 5", cap="butt")
    p.tube(end, RC, 16)
    dashed(p, end, shade(RC, -.35), 13, "2.5 5", cap="butt")
    p.oval(238, 222, 8, 6, shade(RC, -.15), rot=60, width=2)
    p.stroke("M228,204 L236,214", RED, 14)
    p.oval(128, cy - 2, 26, 9, shade(RC, -.55), line=False, opacity=.5)


@A("chain", "Chain", "items/tools/chain", "chain", "iron chain links, flat and edge-on in turn")
def chain(p):
    tool_shadow(p, w=170)
    n, ang, sp = 7, -40, 34
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    x0, y0 = 128 - ux * 3 * sp, 128 - uy * 3 * sp
    flat, edge = [], []
    for i in range(n):
        cx, cy = x0 + ux * i * sp, y0 + uy * i * sp
        (flat if i % 2 == 0 else edge).append((cx, cy))
    for cx, cy in flat:
        d = oval_d(cx, cy, 27, 16, ang) + " " + oval_d(cx, cy, 16, 6.5, ang)
        eo(p, d, IRON)
        with p.group("translate(%s,%s) rotate(%s)" % (f(cx), f(cy), f(ang))):
            p.stroke(arc_d(0, 0, 22, 11, 205, 320), IRON_L, 3, .9)
    for cx, cy in edge:
        d = capsule_d((cx - ux * 27, cy - uy * 27), (cx + ux * 27, cy + uy * 27), 11, 11)
        p.path(d, shade(IRON, .08))
        p.stroke("M%s,%s L%s,%s" % (f(cx - ux * 19 - 2), f(cy - uy * 19 - 2), f(cx + ux * 19 - 2), f(cy + uy * 19 - 2)), IRON_L, 2.6, .9)


@A("pulley", "Pulley", "-", "pulley", "block and tackle: two wooden blocks seen from the cheek, rope over the sheaves, a hook below")
def pulley(p):
    RP = "#d9bf8c"
    IR = IRON
    p.rect(40, 4, 176, 16, WALNUT, r=3)
    p.tube(oval_d(128, 30, 8, 9), IR, 5)
    p.tube("M128,38 L128,46", IR, 6)
    # the falls between the blocks and the hauling end, short
    for x in (104, 152):
        p.tube("M%d,74 L%d,178" % (x, x), RP, 6)
    p.tube("M128,104 L128,160", RP, 6)
    p.tube("M100,76 L94,212 C92,226 100,230 108,224", RP, 6)
    for cy, rx, ry in ((76, 30, 34), (180, 26, 28)):
        p.stroke(arc_d(128, cy, rx - 4, ry - 4, 180, 360), RP, 6)
        blk = oval_d(128, cy, rx, ry)
        p.path(blk, BEECH)
        with p.clip(blk):
            p.path(oval_d(140, cy + 8, rx, ry), shade(BEECH, -.18), line=False)
            p.stroke(arc_d(128, cy, rx * .7, ry * .7, 200, 260), shade(BEECH, .4), 4, .8)
        p.tube(arc_d(128, cy, rx + 1, ry + 1, 190, 350), RP, 6)
        p.circle(128, cy, 7, "#9aa1a9", width=2)
        p.circle(128, cy, 2.5, IR, line=False)
    p.tube("M128,208 L128,214 C128,240 154,240 154,220", IR, 7)
    p.path(poly([(150, 222), (160, 214), (158, 226)]), IR, width=2)


@A("grindstone", "Grindstone", "items/tools/grindstone", "-", "sandstone wheel in a wooden frame, a crank and a water trough")
def grindstone(p):
    p.shadow(128, 220)
    SS = "#cdb98f"
    W = "#9a6a3c"
    # far frame, trough, the stone (rim then face), axle, crank, near frame
    for x0, x1 in ((54, 92), (206, 168)):
        p.path(capsule_d((x0 + 10, 230), (x1 + 6, 150), 12, 12), shade(W, -.25), width=2.4)
    tr = poly([(72, 176), (190, 176), (180, 214), (82, 214)])
    p.path(tr, W)
    p.path(poly([(72, 176), (190, 176), (186, 186), (76, 186)]), "#6fa3c2", width=2)
    p.oval(140, 108, 70, 70, shade(SS, -.25))
    st = oval_d(128, 108, 70, 70)
    p.path(st, SS)
    speckle(p, st, (60, 40, 196, 176), 26, 2.4, shade(SS, -.18), seed=3)
    with p.clip(st):
        p.stroke(oval_d(128, 108, 56, 56), shade(SS, -.1), 2, .6)
        p.path(oval_d(150, 130, 70, 70), shade(SS, -.12), line=False, opacity=.6)
    for x0, x1 in ((40, 80), (220, 176)):
        p.path(capsule_d((x0, 230), (x1, 150), 14, 14), W, width=2.6)
    rail = rect_d(30, 146, 200, 14, 4)
    p.path(rail, W)
    grain(p, rail, 30, 146, 230, 160, shade(W, -.3), n=1)
    p.tube("M128,108 L188,150", IRON, 9)
    p.oval(194, 156, 13, 9, HICKORY, rot=35)
    p.oval(190, 152, 4, 3, shade(HICKORY, .4), line=False)
    p.circle(128, 108, 11, IRON_L, width=2.4)
    p.circle(128, 108, 4, IRON, line=False)


@A("paintbrush-house", "Paint brush", "-", "brush", "decorator's brush, shown diagonally, bristles up, paint on the tips")
def paintbrush(p):
    tool_shadow(p)
    L = 240
    PB = "#e9dcc2"
    PAINT = "#2f6fb5"
    with placed(p, 124, 132, 38, L):
        br = smooth([(-32, 76, 0), (-34, 30), (-30, 6), (-18, 0), (0, 2), (18, 0), (30, 6), (34, 30), (32, 76, 0)], t=.6)
        p.path(br, PB)
        with p.clip(br):
            p.path(smooth([(-40, -4), (40, -4), (40, 26), (24, 32), (10, 24), (-4, 34), (-22, 26), (-40, 30)]), PAINT, line=False)
            p.stroke("".join("M%d,0 L%d,80" % (x, x) for x in range(-28, 32, 7)), shade(PB, -.3), 1.3, .8)
            p.stroke("M-26,10 L-26,26", shade(PAINT, .4), 3, .8)
        p.path(br, "none", line=outline(PB))
        fe = rect_d(-35, 74, 70, 26, 4)
        metal(p, fe, "#b9c1c9", -26, -18, .6)
        p.stroke("M-35,86 H35", STEEL_D, 1.6)
        hd = smooth([(-24, 98, 0), (24, 98, 0), (13, 124), (12, 160), (17, L - 22), (10, L), (-10, L), (-17, L - 22), (-12, 160), (-13, 124)], t=.8)
        p.path(hd, HICKORY)
        with p.clip(hd):
            p.rect(3, 90, 30, 200, shade(HICKORY, -.16), line=False)
            p.rect(-10, 90, 4, 200, shade(HICKORY, .35), line=False, opacity=.8)
        p.circle(0, L - 16, 4, "#f4f1ea", line=outline(HICKORY), width=2)


@A("sandpaper", "Sandpaper", "-", "sandpaper", "sheets of sandpaper, a corner curled to show the paper back")
def sandpaper(p):
    p.shadow(128, 220, y=GROUND - 14)
    g2 = poly([(28, 160), (172, 126), (234, 172), (86, 214)])
    p.path(g2, "#5a5f66")
    speckle(p, g2, (28, 120, 236, 216), 28, 1.5, "#8d939b", seed=2)
    GR = "#c48a4e"
    g1 = smooth([(20, 140, 0), (166, 104, 0), (230, 148, 0), (200, 156), (182, 176), (184, 198, 0), (80, 198, 0)], t=.6)
    p.path(g1, GR)
    speckle(p, g1, (20, 100, 232, 200), 44, 1.4, shade(GR, -.3), seed=5)
    speckle(p, g1, (20, 100, 232, 200), 20, 1.3, shade(GR, .3), seed=7)
    curl = smooth([(230, 148, 0), (220, 170), (196, 196), (184, 198, 0), (182, 176), (200, 156)], t=.8)
    p.path(curl, "#efe4cf")
    p.stroke("M222,160 L196,186 M212,154 L192,176", shade("#efe4cf", -.2), 1.4)


@A("lock-pick", "Lock pick", "-", "lock pick", "a set of picks and a tension wrench on a leather roll")
def lock_pick(p):
    p.shadow(128, 220, y=GROUND - 12)
    roll = rpoly_d([(24, 120), (226, 96), (236, 196), (34, 220)], 12)
    p.path(roll, LEATHER)
    dashed(p, rpoly_d([(34, 128), (216, 106), (225, 188), (42, 210)], 8), shade(LEATHER, .4), 1.6, "5 4")
    tips = ["hook", "diamond", "rake", "ball", "hook2"]
    for i, t in enumerate(tips):
        x = 62 + i * 30
        with p.group("translate(%d,%d) rotate(%d)" % (x, 196 - i * 3, -6 + i * 3)):
            p.rect(-7, -30, 14, 44, RUBBER, r=6)
            p.stroke("M0,-30 L0,-110", "#4a4d53", 6)
            p.stroke("M0,-30 L0,-110", "#c9ced4", 3.2)
            if t == "hook": p.stroke("M0,-110 q0,-8 6,-10", "#4a4d53", 6); p.stroke("M0,-110 q0,-8 6,-10", "#c9ced4", 3.2)
            if t == "hook2": p.stroke("M0,-110 q2,-6 9,-6", "#4a4d53", 6); p.stroke("M0,-110 q2,-6 9,-6", "#c9ced4", 3.2)
            if t == "diamond": p.poly([(0, -106), (6, -114), (0, -124), (0, -106)], "#c9ced4", width=2)
            if t == "rake": p.stroke("M0,-108 l4,-4 -4,-4 4,-4 -4,-4", "#4a4d53", 6); p.stroke("M0,-108 l4,-4 -4,-4 4,-4 -4,-4", "#c9ced4", 3)
            if t == "ball": p.circle(0, -114, 5, "#c9ced4", width=2)
    p.stroke("M200,190 L200,120 L214,120", "#4a4d53", 7)
    p.stroke("M200,190 L200,120 L214,120", "#c9ced4", 3.6)


@A("fire-extinguisher", "Fire extinguisher", "-", "fire extinguisher", "red cylinder with a hose, a gauge and a squeeze handle")
def fire_extinguisher(p):
    p.shadow(130, 100)
    body = rpoly_d([(90, 92), (98, 76), (158, 76), (166, 92), (166, 220), (160, 230), (96, 230), (90, 220)], 10)
    p.path(body, RED)
    with p.clip(body):
        p.rect(140, 60, 40, 180, shade(RED, -.2), line=False)
        p.rect(102, 60, 10, 180, shade(RED, .4), line=False, opacity=.8)
        p.rect(80, 130, 100, 50, "#f4f1ea", line=False)
        p.rect(140, 130, 40, 50, "#d9d4c8", line=False)
        p.stroke("M110,146 H146 M110,156 H140 M110,166 H144", "#b9b3a6", 3)
    p.path(body, "none", line=outline(RED))
    # the valve head, gauge, levers, hose and nozzle
    p.rect(114, 58, 28, 22, "#c9ced4", r=3)
    p.circle(104, 62, 10, WHITE, line="#5a5d63", width=2.6)
    p.stroke("M104,62 L109,56", RED, 2)
    p.poly([(120, 54), (176, 46), (178, 54), (124, 62)], RUBBER, width=2.4)
    p.poly([(124, 68), (180, 66), (180, 74), (128, 76)], RUBBER, width=2.4)
    hose = "M142,66 C190,64 200,110 196,150 C192,186 186,198 176,206"
    p.tube(hose, RUBBER, 10)
    p.path(poly([(170, 196), (186, 208), (178, 226), (164, 214)]), RUBBER, width=2.4)


@A("hose-reel", "Garden hose", "items/modern/garden/hose-reel", "garden hose", "green hose wound on a reel cart")
def hose_reel(p):
    p.shadow(128, 210)
    HG = "#3e9b4a"
    FR = "#8f969d"
    from vehiclelib import wheel
    # the A-frame stands behind the drum, its handle above it
    for a, b in (((112, 34), (54, 214)), ((150, 34), (206, 214))):
        p.path(capsule_d(a, b, 10, 10), FR, width=2.6)
    p.path(capsule_d((104, 30), (158, 30), 11, 11), RUBBER, width=2.4)
    p.path(capsule_d((80, 150), (180, 150), 7, 7), shade(FR, -.15), width=2)
    # the drum: the far flange, the wound hose as bold rings, a hub disc and its crank
    p.circle(130, 122, 70, YELLOW)
    p.stroke(arc_d(130, 122, 64, 64, 200, 260), shade(YELLOW, .4), 4, .8)
    for r in (56, 42, 28):
        p.tube(oval_d(130, 122, r, r), HG, 12)
        p.stroke(arc_d(130, 122, r, r, 200, 255), shade(HG, .45), 3, .9)
    p.circle(130, 122, 16, "#c9ced4", width=2.4)
    p.circle(130, 122, 5, "#7d8289", line=False)
    p.tube("M130,122 L168,138", "#c9ced4", 6)
    rod(p, (166, 138), (182, 146), 11, RUBBER)
    wheel(p, 54, 214, 16, kind="hub")
    wheel(p, 206, 214, 16, kind="hub")
    # the hose's free end trailing on the ground with a spray nozzle
    p.tube("M100,170 C80,200 110,226 150,224 L222,222", HG, 10)
    p.path(rpoly_d([(218, 213), (246, 211), (246, 230), (218, 230)], 4), ORANGE, width=2.4)


@A("rake", "Rake", "items/tools/rake", "rake", "toothed garden rake, shown diagonally, teeth up")
def rake(p):
    tool_shadow(p)
    L = 256
    RK = "#5f666d"
    with placed(p, 120, 142, 36, L):
        wood_handle(p, 62, L, 18, 22, ASH, butt=1.1)
        for s in (-1, 1):
            p.tube("M%d,34 C%d,48 %d,56 %d,64" % (s * 46, s * 44, s * 14, s * 6), RK, 5)
        p.path(rect_d(-8, 56, 16, 22, 3), RK)
        teeth = "".join("M%d,30 L%d,6" % (x, x) for x in range(-50, 56, 11))
        p.stroke(teeth, outline(RK), 10)
        p.stroke(teeth, RK, 5)
        p.rect(-58, 24, 116, 12, RK, r=3)
        p.stroke("M-54,27 H54", shade(RK, .45), 2.4, .8)


@A("garden-fork", "Garden fork", "-", "-", "four-tined digging fork with a D grip, shown diagonally, tines up")
def garden_fork(p):
    tool_shadow(p, w=180)
    L = 300
    FK = "#8d969f"
    with p.group("translate(124,132) scale(.84) translate(-124,-132)"), placed(p, 124, 132, 36, L):
        wood_handle(p, 150, L - 40, 20, 20, ASH, swell=False)
        eo(p, smooth([(-10, L - 46, 0), (10, L - 46, 0), (26, L - 24), (26, L - 2, 0), (-26, L - 2, 0), (-26, L - 24)], t=.7) + " " +
           smooth([(-15, L - 12), (15, L - 12), (13, L - 22), (0, L - 32), (-13, L - 22)], t=.8), HICKORY)
        # the strap socket up the shaft, the crown, four straight square tines
        p.path(poly([(-11, 116), (11, 116), (12, 186), (7, 190), (5, 128), (-5, 128), (-7, 190), (-12, 186)]), FK, width=2.4)
        p.rect(-12, 112, 24, 24, shade(FK, -.1), r=3)
        crown = smooth([(-12, 124, 0), (12, 124, 0), (40, 112), (46, 100, 0), (-46, 100, 0), (-40, 112)], t=.7)
        metal(p, crown, FK, -30, -20, .5)
        for x in (-39, -13, 13, 39):
            t = poly([(x - 5, 104), (x + 5, 104), (x + 4, 10), (x, 0), (x - 4, 10)])
            metal(p, t, FK, x - 3, x - 1, .6)


@A("hoe", "Hoe", "items/tools/hoe", "hoe", "flat blade set at a right angle to the handle")
def hoe(p):
    tool_shadow(p)
    L = 256
    HB = "#7a8189"
    with placed(p, 120, 128, 30, L):
        wood_handle(p, 52, L, 18, 22, ASH, butt=1.1)
        p.rect(-8, 46, 16, 22, HB, r=3)
        p.tube("M0,50 C0,30 8,16 28,12", HB, 8)
        bl = smooth([(8, 0, 0), (52, 0, 0), (62, 34, 0), (-2, 34, 0)], t=.4)
        forged(p, bl, (6, 2, 58, 32), HB, seed=2, marks=3)
        with p.clip(bl):
            p.rect(-10, 28, 80, 8, "#d9dee3", line=False, opacity=.9)
            p.rect(-10, -2, 80, 9, shade(HB, .2), line=False)
        p.path(bl, "none", line=outline(HB))


@A("secateurs", "Secateurs", "-", "-", "bypass pruning shears with red handles and a spring, shown diagonally, blades up")
def secateurs(p):
    tool_shadow(p)
    L = 220
    with placed(p, 128, 130, 40, L):
        for s in (-1, 1):
            hd = "M%d,92 C%d,130 %d,170 %d,%d" % (s * 6, s * 24, s * 30, s * 26, L)
            p.tube(hd, "#8f979f", 16)
            p.tube("M%d,124 C%d,150 %d,180 %d,%d" % (s * 18, s * 27, s * 30, s * 26, L - 6), RED, 22)
            p.stroke("M%d,130 C%d,152 %d,178 %d,%d" % (s * 18 - 5, s * 27 - 5, s * 30 - 5, s * 26 - 5, L - 14), shade(RED, .4), 3, .8)
        p.stroke("".join("M-14,%d q14,-6 28,0" % y for y in (100, 106, 112, 118)), "#7d8289", 2.6)
        anvil = smooth([(0, 90, 0), (-18, 60), (-22, 30), (-14, 6, 0), (-6, 30), (-2, 60)], t=.8)
        p.path(anvil, "#5a5f66")
        blade = smooth([(-2, 92, 0), (6, 58), (18, 26), (12, 0, 0), (-2, 22), (-8, 56)], t=.8)
        metal(p, blade, CHROME, 0, 0, 0)
        with p.clip(blade):
            p.stroke("M-6,56 L10,6", WHITE, 4, .7)
        p.circle(0, 84, 7, "#c9ced4", width=2.2)
        p.circle(0, 84, 2.5, "#5a5d63", line=False)


@A("shears", "Hedge shears", "items/tools/shears", "-", "long straight wavy-edged blades, wooden handles, shown diagonally, blades up")
def shears(p):
    tool_shadow(p, w=190)
    L = 262
    with placed(p, 132, 124, 40, L):
        for s in (-1, 1):
            hd = poly([(s * 6, 148), (s * 12, 148), (s * 30, L), (s * 18, L)])
            wood = "M%d,170 L%d,%d" % (s * 14, s * 26, L - 4)
            p.tube(wood, HICKORY, 18)
            p.stroke("M%d,176 L%d,%d" % (s * 14 - 4, s * 26 - 4, L - 12), shade(HICKORY, .35), 3, .8)
            p.rect(-9, 0, 18, 0, "none", line=False)
            with p.group("translate(%d,160) rotate(%d)" % (s * 14, -s * 4)):
                p.rect(-10, 0, 20, 16, "#8d969f", r=3, width=2.2)
        for s in (-1, 1):
            bl = poly([(s * 2, 150), (s * 4, 6), (s * 12, 0), (s * 18, 8), (s * 14, 150)])
            with p.group("rotate(%s 0 150)" % f(s * 3)):
                metal(p, bl, STEEL, s * 8 - 2, s * 8 + 2, .6)
                p.stroke(smooth([(s * 3, 10), (s * 1, 40), (s * 3, 70), (s * 1, 100), (s * 3, 130)], closed=False), outline(STEEL), 1.6)
        p.circle(0, 152, 8, "#c9ced4", width=2.2)
        p.circle(0, 152, 3, "#5a5d63", line=False)


@A("lawnmower", "Lawnmower", "items/modern/garden/lawnmower", "lawnmower", "petrol rotary mower, side view facing right")
def lawnmower(p):
    p.shadow(130, 220)
    DK = "#d23f31"
    from vehiclelib import wheel
    # the handle (far bar), grass bag, deck, engine, near handle, wheels
    p.tube("M98,176 L44,64", "#3a3c40", 8)
    bag = smooth([(22, 140, 0), (90, 146, 0), (100, 196), (96, 210, 0), (30, 214, 0), (18, 180)], t=.7)
    p.path(bag, "#5f7d64")
    with p.clip(bag):
        for x in range(18, 104, 10):
            p.stroke("M%d,140 L%d,216" % (x, x - 4), shade("#5f7d64", -.25), 1.6)
        for y in range(146, 216, 10):
            p.stroke("M10,%d L110,%d" % (y, y + 2), shade("#5f7d64", -.25), 1.6)
    deck = smooth([(84, 170, 0), (110, 156), (190, 152), (226, 164), (234, 196, 0), (84, 200, 0)], t=.7)
    p.path(deck, DK)
    with p.clip(deck):
        p.rect(80, 186, 160, 20, shade(DK, -.25), line=False)
        p.stroke("M112,162 Q170,154 220,166", shade(DK, .4), 4, .8)
    eng = rpoly_d([(126, 112), (190, 112), (196, 158), (120, 158)], 8)
    p.path(eng, "#3a3c40")
    with p.clip(eng):
        p.stroke("M132,124 H184 M132,132 H186 M132,140 H188", "#55585e", 3)
    p.rect(140, 96, 34, 18, "#5a5d63", r=6)
    p.rect(176, 104, 12, 10, YELLOW, r=3, width=2)
    p.tube("M100,178 L36,58", "#3a3c40", 9)
    p.tube("M36,58 L22,64", RUBBER, 14)
    p.tube("M48,72 L66,60", "#9aa1a9", 4)
    wheel(p, 102, 204, 26, kind="hub", rim=shade(DK, .1))
    wheel(p, 204, 208, 22, kind="hub", rim=shade(DK, .1))


@A("compost-bin", "Compost bin", "items/modern/garden/compost-bin", "compost", "slatted wooden bin, compost and peelings on top")
def compost_bin(p):
    p.shadow(128, 220)
    W = "#a9794a"
    CO = "#4a3324"
    fd, td, sd = p.box(30, 98, 166, 130, 30, 30, CO, top=CO, side=CO)
    # the heap rising out of the top
    heap = smooth([(34, 100, 0), (60, 80), (110, 66), (170, 66), (220, 76), (224, 72, 0), (196, 98, 0)], t=.8)
    p.path(heap, CO)
    speckle(p, heap, (40, 60, 220, 100), 16, 3, shade(CO, .25), seed=6)
    p.leaf((90, 78), (110, 66), 10, "#6fa24a")
    p.leaf((150, 72), (176, 68), 9, "#8cb84f")
    p.oval(126, 76, 9, 5, ORANGE, rot=-10, width=2)
    p.oval(190, 80, 8, 4, "#e3d27a", rot=20, width=2)
    # side slats, then front slats with gaps and corner posts
    for i in range(5):
        y = 106 + i * 24
        p.poly([(196, y), (226, y - 30), (226, y - 12), (196, y + 18)], shade(W, -.2), width=2.2)
    for i in range(5):
        y = 106 + i * 24
        r = rect_d(34, y, 158, 18, 2)
        p.path(r, W)
        grain(p, r, 34, y, 192, y + 18, shade(W, -.3), n=1, seed=i)
    for x in (26, 186):
        p.rect(x, 96, 14, 134, shade(W, -.1), r=2)
    p.path(poly([(222, 66), (230, 66), (230, 200), (222, 202)]), shade(W, -.3), width=2.2)


@A("cogwheel", "Cogwheel", "-", "cog", "a brass gear meshing with a smaller steel one")
def cogwheel(p):
    p.shadow(120, 180, opacity=.1)
    R1, n1, n2 = 82, 16, 9
    R2 = R1 * n2 / n1 + 6
    dep = 13
    c1 = (98, 146)
    dist = R1 + R2 - dep - 1
    a = math.radians(-36)
    c2 = (c1[0] + dist * math.cos(a), c1[1] + dist * math.sin(a))
    g1 = gear_d(*c1, R1, n1, dep, rot=-36)
    holes = oval_d(*c1, 14, 14)
    for k in range(5):
        aa = math.radians(k * 72 - 90)
        holes += " " + oval_d(c1[0] + 42 * math.cos(aa), c1[1] + 42 * math.sin(aa), 15, 15)
    eo(p, g1 + " " + holes, BRASS)
    p.stroke(oval_d(*c1, R1 - dep - 7, R1 - dep - 7), shade(BRASS, -.2), 2.4)
    p.stroke(arc_d(*c1, R1 - dep - 3, R1 - dep - 3, 190, 260), shade(BRASS, .45), 4, .8)
    p.stroke(oval_d(*c1, 22, 22), shade(BRASS, -.2), 2.4)
    g2 = gear_d(*c2, R2, n2, dep, rot=-36 + 180 + 180 / n2)
    holes2 = oval_d(*c2, 9, 9)
    eo(p, g2 + " " + holes2, "#b9c1c9")
    p.stroke(oval_d(*c2, 20, 20), shade("#b9c1c9", -.25), 2.4)
    p.stroke(arc_d(*c2, R2 - dep - 4, R2 - dep - 4, 190, 260), WHITE, 3, .7)


@A("brick", "Bricks", "-", "brick", "stack of red bricks with a trowel of mortar")
def brick(p):
    p.shadow(126, 230)
    BR = "#b5523b"
    def br(x, y, w=104, h=34, dx=22, dy=16, seed=0):
        fd, td, sd = p.box(x, y, w, h, dx, dy, BR, top=shade(BR, .16), side=shade(BR, -.24))
        speckle(p, fd, (x, y, x + w, y + h), 9, 1.5, shade(BR, -.3), seed=seed)
        p.stroke("M%s,%s h%s" % (f(x + 5), f(y + 6), f(w - 12)), shade(BR, .3), 2, .6)
    br(8, 194, seed=1); br(116, 194, seed=2)
    br(30, 142, seed=3)
    # a bed of mortar on the right-hand brick, the trowel resting in it
    p.shape([(126, 190), (140, 180), (176, 176), (220, 178), (234, 186), (210, 194), (150, 194)], "#a9a49b")
    p.oval(170, 182, 16, 4, "#c8c3ba", line=False)
    with p.group("translate(146,170) rotate(-14) scale(.78)"):
        trowel(p, 1.0, mortar=True)

# ---- medical ---------------------------------------------------------------------------------------------------------------
GLASS_C = "#d6e9f0"
SKIN = "#e9b48f"


@Med("syringe", "Syringe", "-", "syringe", "glass barrel with a measured dose, a needle, shown diagonally, needle up")
def syringe(p):
    tool_shadow(p, w=150)
    L = 246
    with placed(p, 126, 130, 42, L):
        p.stroke("M0,2 L0,64", outline(STEEL), 5)
        p.stroke("M0,2 L0,64", CHROME, 2.4)
        p.circle(0, -4, 3.4, "#9fd0ea", line="#4f8fb0", width=1.4)
        p.path(poly([(-6, 60), (6, 60), (9, 76), (-9, 76)]), "#7fc6a4", width=2)
        rod_d = rect_d(-7, 120, 14, 104, 2)
        p.path(rod_d, "#f2f4f6")
        p.stroke("M0,124 V222", "#c7ccd2", 3)
        p.rect(-24, 222, 48, 10, "#f2f4f6", r=4)
        barrel = rect_d(-18, 74, 36, 110, 4)
        p.path(barrel, GLASS_C, opacity=.95)
        with p.clip(barrel):
            p.rect(-18, 76, 36, 52, "#e45d6a", line=False, opacity=.85)
            p.rect(-18, 124, 36, 12, RUBBER, line=False)
            p.stroke("".join("M-18,%d h%d" % (y, 10 if (y - 84) % 20 == 0 else 6) for y in range(84, 180, 10)), "#4f6b7a", 1.6)
            p.rect(6, 72, 6, 120, WHITE, line=False, opacity=.7)
        p.path(barrel, "none", line="#7f9aa6")
        p.rect(-34, 182, 68, 9, "#e4e8ec", r=4)


@Med("stethoscope", "Stethoscope", "-", "stethoscope", "ear tubes, rubber tubing and a chest piece, laid flat")
def stethoscope(p):
    p.shadow(130, 200, y=GROUND - 6, opacity=.1)
    TU = "#2d4a7a"
    # the binaural: two metal ear tubes in a spring arch, ear tips at the top
    for s in (-1, 1):
        d = "M%d,112 C%d,88 %d,60 %d,36 C%d,26 %d,24 %d,26" % (110 + s * 10, 110 + s * 40, 110 + s * 46, 110 + s * 36,
                                                            110 + s * 32, 110 + s * 26, 110 + s * 20)
        p.tube(d, CHROME, 6)
        p.oval(110 + s * 20, 26, 8, 6, RUBBER)
    p.tube("M76,70 C90,82 130,82 144,70", "#9aa1a9", 3)
    # the tubing down from the Y to the chest piece
    p.tube("M110,110 C110,170 70,200 92,222 C120,240 168,214 172,188", TU, 10)
    p.stroke("M106,120 C104,160 78,192 88,214", shade(TU, .4), 2.4, .7)
    p.tube("M100,104 L110,118 L120,104", TU, 10)
    p.rect(166, 168, 12, 18, "#9aa1a9", r=3, width=2)
    p.circle(196, 164, 34, CHROME)
    p.circle(196, 164, 26, "#eef1f3", line="#9aa1a9", width=2)
    p.stroke(arc_d(196, 164, 20, 20, 200, 260), WHITE, 4, .9)
    p.circle(196, 164, 6, "#9aa1a9", line=False, opacity=.6)


@Med("thermometer", "Clinical thermometer", "-", "thermometer", "glass mercury thermometer, front view at a slant")
def thermometer(p):
    tool_shadow(p, w=120)
    with rot(p, 128, 128, 34):
        tube = smooth([(116, 26), (128, 14), (140, 26), (141, 196, 0), (115, 196, 0)], t=.6)
        p.path(tube, GLASS_C)
        with p.clip(tube):
            p.rect(128, 10, 16, 200, shade(GLASS_C, -.1), line=False)
            p.rect(120, 10, 4, 200, WHITE, line=False, opacity=.8)
            p.stroke("".join("M134,%d h%d" % (y, 7 if (y - 40) % 30 == 0 else 4) for y in range(40, 190, 6)), "#5a6a74", 1.2)
        p.path(tube, "none", line="#7f9aa6")
        p.rect(126, 110, 5, 92, "#c9ced4", line=False)
        p.stroke("M128.5,110 V200", "#9aa1a9", 2)
        p.path(smooth([(116, 192), (140, 192), (138, 214), (128, 236, 0), (118, 214)], t=.8), "#c9ced4", line="#7f8790")
        p.oval(124, 210, 3, 7, WHITE, line=False, opacity=.8)


@Med("pills", "Pills", "-", "pill", "blister pack of tablets, one pushed out, a capsule beside")
def pills(p):
    p.shadow(128, 220, y=GROUND - 10)
    with p.group("rotate(-10 128 128)"):
        fd = rect_d(36, 54, 150, 170, 10)
        p.path(rect_d(42, 60, 150, 170, 10), "#9aa1a9")
        p.path(fd, "#d7dce1")
        p.sheen(fd, 50, 80, WHITE, .5, slant=-20)
        for i in range(2):
            for j in range(4):
                x, y = 78 + i * 66, 86 + j * 38
                if (i, j) == (1, 1):
                    p.oval(x, y, 24, 14, "#b9c0c7", width=2)
                    p.path(poly([(x - 18, y - 6), (x - 4, y - 14), (x + 4, y - 4), (x + 16, y - 12), (x + 20, y + 4), (x + 4, y + 10), (x - 16, y + 8)]),
                           "#eef1f3", width=1.5)
                    continue
                p.oval(x, y, 24, 14, "#eef1f3", line="#9aa1a9", width=2)
                p.oval(x, y - 1, 18, 9, WHITE, line="#c3cad1", width=1.4)
                p.oval(x - 6, y - 4, 5, 2.5, WHITE, line=False)
    # loose: the pushed-out tablet and a capsule
    p.oval(206, 206, 18, 9, WHITE, line="#9aa1a9")
    p.stroke("M196,205 L216,205", "#c3cad1", 1.6)
    with rot(p, 196, 168, -30):
        p.path(rect_d(176, 158, 22, 20, (10, 0, 0, 10)), "#d9453b")
        p.path(rect_d(196, 158, 22, 20, (0, 10, 10, 0)), "#f2d24a")
        p.rect(180, 161, 30, 4, WHITE, line=False, opacity=.6, r=2)


@Med("medicine-bottle", "Medicine bottle", "-", "medicine", "brown glass bottle with a white cap and a paper label")
def medicine_bottle(p):
    p.shadow(128, 140)
    AM = "#8a4a1f"
    prof = [(92, 34), (104, 54), (118, 60), (226, 60)]
    v = vessel(p, prof, AM, open_=False, light=.4, sheen=(-.72, -.5))
    p.path(rect_d(104, 70, 48, 26, 4), AM)
    cap = rect_d(98, 34, 60, 42, 6)
    p.path(cap, "#f3f3f0")
    with p.clip(cap):
        p.stroke("".join("M%d,34 V76" % x for x in range(102, 158, 6)), "#c9c9c4", 1.6)
        p.rect(140, 30, 20, 50, "#d9d9d4", line=False, opacity=.6)
    lab = rect_d(68, 132, 120, 74, 3)
    with p.clip(v["d"]):
        p.path(lab, "#f4ecd8", line="#b9a98a", width=2)
        p.rect(68, 132, 120, 14, "#3f8a4f", line=False)
        p.stroke("M82,166 H170 M82,178 H156 M82,190 H164", "#b9a98a", 3)
    p.path(v["d"], "none", line=outline(AM))


@Med("plaster", "Sticking plaster", "-", "plaster", "two adhesive bandage strips crossed")
def plaster(p):
    p.shadow(128, 200, y=GROUND - 16, opacity=.1)
    for ang, TA in ((32, "#d6a477"), (-32, "#e9b98c")):
        with rot(p, 128, 136, ang):
            st = rect_d(30, 112, 196, 48, 24)
            if ang < 0:
                p.path(rect_d(30, 116, 196, 48, 24), "#000", line=False, opacity=.14)
            p.path(st, TA)
            with p.clip(st):
                p.stroke(dots_d([(x, y) for x in range(44, 216, 12) for y in (124, 136, 148) if not 96 < x < 160]), shade(TA, -.2), 2.6)
                p.rect(30, 148, 196, 12, shade(TA, -.1), line=False)
            p.rect(98, 116, 60, 40, shade("#f6ece2", -.05 if ang > 0 else 0), r=6, line=shade(TA, -.25), width=2)
            p.stroke(dots_d([(x, y) for x in range(106, 156, 9) for y in (126, 136, 146)]), "#e2d3c2", 2.4)


@Med("bandage", "Bandage", "-", "bandage", "roll of gauze bandage, its end unrolled along the ground")
def bandage(p):
    p.shadow(140, 220)
    GZ = "#f5f2ea"
    LN = "#b9b3a6"
    # the unrolled tail lying on the ground, then the roll: a cylinder lying on its side, its end face to the left
    tail = smooth([(100, 206, 0), (150, 202), (200, 206), (248, 214, 0), (246, 228, 0), (198, 224), (150, 226), (100, 226, 0)], t=.6)
    p.path(tail, GZ, line=LN)
    with p.clip(tail):
        p.stroke("".join("M%d,196 l-5,40" % x for x in range(100, 256, 6)), "#ddd7ca", 1.2)
        p.stroke("M100,212 L248,220 M100,219 L248,226", "#ddd7ca", 1.2)
    cx, cy, rx, ry, L = 64, 170, 26, 54, 84
    body = "M%s,%s L%s,%s A%s,%s 0 0 1 %s,%s L%s,%s Z" % (f(cx), f(cy - ry), f(cx + L), f(cy - ry), f(rx), f(ry), f(cx + L), f(cy + ry),
                                                          f(cx), f(cy + ry))
    p.path(body, shade(GZ, -.05), line=LN)
    with p.clip(body):
        p.stroke("".join("M%d,%d V%d" % (x, cy - ry, cy + ry) for x in range(cx + 6, cx + L + 40, 6)), "#dcd6c9", 1.2)
        p.stroke("".join("M%d,%d H%d" % (cx, y, cx + L + 40) for y in range(int(cy - ry) + 5, int(cy + ry), 6)), "#e4dfd3", 1.1)
        p.path("M%s,%s H260 V%s H%s Z" % (f(cx), f(cy + ry * .45), f(cy + ry + 4), f(cx)), shade(GZ, -.12), line=False)
        p.stroke("M%s,%s H%s" % (f(cx), f(cy - ry * .6), f(cx + L + 20)), WHITE, 6, .8)
    end = oval_d(cx, cy, rx, ry)
    p.path(end, "#fbf9f4", line=LN)
    for k in (.78, .56, .34):
        p.stroke(oval_d(cx + 1, cy, rx * k, ry * k), "#d3ccbd", 1.6)
    p.oval(cx + 1, cy, rx * .14, ry * .14, "#e3ddd0", line=LN, width=1.5)


@Med("crutch", "Crutch", "items/tools/crutch", "crutch", "wooden underarm crutch, front view")
def crutch(p):
    p.shadow(128, 70)
    W = HICKORY
    for s in (-1, 1):
        d = "M%d,34 C%d,80 %d,130 %d,166" % (128 + s * 34, 128 + s * 40, 128 + s * 22, 128 + s * 6)
        p.tube(d, W, 11)
        p.stroke("M%d,40 C%d,80 %d,130 %d,160" % (128 + s * 34 - 3, 128 + s * 40 - 3, 128 + s * 22 - 3, 128 + s * 6 - 3), shade(W, .35), 2.4, .8)
    p.rect(116, 160, 24, 26, W, r=4)
    p.circle(128, 172, 3, "#9aa1a9", width=1.4)
    leg = rect_d(121, 184, 14, 34, 2)
    metal(p, leg, "#c3cad1", 123, 126, .6)
    for y in (192, 202, 212):
        p.circle(128, y, 2.2, "#5a5d63", line=False)
    p.path(smooth([(118, 216, 0), (138, 216, 0), (142, 228), (138, 232, 0), (118, 232, 0), (114, 228)], t=.7), RUBBER)
    p.rect(88, 100, 80, 14, RUBBER, r=7)
    p.rect(76, 18, 104, 22, "#8f969d", r=11)
    p.stroke("M88,24 H168", shade("#8f969d", .4), 3, .8)


@Med("stretcher", "Stretcher", "-", "stretcher", "canvas stretcher: two poles with bare handle ends, spreader bars, small steel feet")
def stretcher(p):
    p.shadow(128, 236)
    CV = "#a9a27a"
    PO = "#b9814a"
    IR = "#5a5d63"
    # the far pole, the sagging canvas between the spreaders, the spreaders, the near pole and the feet
    rod(p, (26, 164), (242, 164), 10, shade(PO, -.14))
    cv = smooth([(58, 164, 0), (210, 164, 0), (206, 196), (190, 208), (128, 214), (66, 208), (54, 196)], t=.7)
    p.path(cv, CV)
    with p.clip(cv):
        p.stroke("M64,174 Q128,184 202,174", shade(CV, .3), 3, .7)
        p.stroke("M60,204 Q128,214 200,204", shade(CV, -.25), 3, .7)
    p.path(cv, "none", line=outline(CV))
    for x in (54, 206):
        p.tube("M%d,164 L%d,194" % (x + 4, x), IR, 5)
    rod(p, (14, 194), (242, 194), 13, PO)
    for x in (66, 166):
        p.tube("M%d,200 v24 h24 v-24" % x, IR, 5)


@Med("first-aid-kit", "First aid kit", "-", "-", "green box with a white cross and a carrying handle")
def first_aid_kit(p):
    p.shadow(128, 220)
    G = "#2f9a5a"
    p.tube("M98,92 C98,62 158,62 158,92", RUBBER, 10)
    fd, td, sd = p.box(30, 98, 172, 122, 26, 22, G)
    with p.clip(fd):
        p.rect(30, 98, 172, 10, shade(G, .25), line=False)
        p.rect(30, 140, 172, 4, shade(G, -.25), line=False)
    p.path(poly([(86, 136), (106, 136), (106, 116), (126, 116), (126, 136), (146, 136), (146, 156), (126, 156), (126, 176), (106, 176),
                 (106, 156), (86, 156)]), WHITE, line=shade(G, -.3), width=2)
    for x in (44, 176):
        p.rect(x, 134, 12, 16, "#c9ced4", r=2, width=2)


@Med("scalpel", "Scalpel", "-", "scalpel", "surgical knife with a curved blade, front view at a slant")
def scalpel(p):
    tool_shadow(p, w=140)
    L = 240
    with placed(p, 128, 130, 40, L):
        blade = smooth([(-4, 0, 0), (12, 26), (16, 48), (10, 70, 0), (-8, 70, 0), (-8, 30)], t=.8)
        metal(p, blade, CHROME, 2, 6, .7)
        p.stroke("M-6,6 L-6,66", shade(CHROME, -.2), 2)
        hd = poly([(-10, 66), (10, 66), (12, 92), (12, L - 8), (6, L), (-6, L), (-12, L - 8), (-12, 92)])
        metal(p, hd, "#aeb6bf", -8, -4, .6)
        with p.clip(hd):
            p.stroke("".join("M-14,%d L14,%d" % (y, y - 8) for y in range(110, 170, 6)), shade("#aeb6bf", -.3), 1.3)
            p.stroke("".join("M-14,%d L14,%d" % (y, y + 8) for y in range(102, 162, 6)), shade("#aeb6bf", -.3), 1.3)


@Med("x-ray", "X-ray image", "-", "X-ray", "film of a hand: bones pale on dark, held by a clip")
def x_ray(p):
    FI = "#1d2a3a"
    BO = "#dbe7f2"
    with rot(p, 128, 128, -4):
        film = rect_d(40, 26, 176, 214, 8)
        p.path(film, FI)
        with p.clip(film):
            hand = smooth([(98, 234), (94, 176), (64, 132), (58, 112), (74, 110), (96, 138), (92, 70), (104, 64), (112, 112), (118, 52),
                           (132, 52), (134, 112), (144, 60), (156, 64), (152, 118), (168, 80), (180, 86), (164, 160), (158, 234)], t=.8)
            p.path(hand, "#4a5f78", line=False, opacity=.7)
            bones = []
            for x0, ang, segs in ((100, -6, (40, 30, 22, 16)), (124, -1, (42, 34, 24, 18)), (144, 4, (40, 30, 22, 16)),
                                  (160, 12, (34, 24, 18, 14)), (84, -38, (30, 26, 20))):
                a = math.radians(ang - 90)
                ux, uy = math.cos(a), math.sin(a)
                x, y = (x0, 178) if ang > -30 else (96, 186)
                for i, L in enumerate(segs):
                    x1, y1 = x + ux * L, y + uy * L
                    bones.append(capsule_d((x + ux * 2, y + uy * 2), (x1 - ux * 2, y1 - uy * 2), 9 - i * 1.2, 7 - i * 1.2))
                    x, y = x1 + ux * 3, y1 + uy * 3
            for cx, cy in ((106, 192), (120, 188), (134, 190), (148, 194), (112, 204), (128, 204), (142, 206)):
                bones.append(oval_d(cx, cy, 7, 6))
            bones.append(capsule_d((112, 214), (104, 250), 12, 14))
            bones.append(capsule_d((140, 214), (146, 250), 10, 12))
            p.path(" ".join(bones), BO, line=False, opacity=.92)
            p.stroke(" ".join(bones[:3]), WHITE, 1, .0)
        p.path(film, "none", line="#0f1620")
        p.rect(104, 14, 48, 22, "#c9ced4", r=4)
        p.circle(128, 22, 4, "#7d8289", line=False)


@Med("hearing-trumpet", "Ear trumpet", "-", "-", "Victorian horn hearing aid: a brass bell, a curved tube to an ear piece")
def hearing_trumpet(p):
    p.shadow(140, 170, opacity=.12)
    BR = BRASS
    horn = smooth([(96, 134, 0), (140, 124), (180, 102), (206, 76, 0), (206, 186, 0), (180, 160), (140, 142), (96, 144, 0)], t=.7)
    p.path(horn, BR)
    with p.clip(horn):
        p.path(poly([(90, 139), (220, 139), (220, 200), (90, 200)]), shade(BR, -.2), line=False)
        p.stroke("M100,132 Q160,120 204,84", shade(BR, .5), 4, .8)
    with p.clip(horn):
        for x in (128, 166):
            p.rect(x, 60, 6, 140, shade(BR, -.3), line=False, opacity=.8)
            p.rect(x + 6, 60, 3, 140, shade(BR, .4), line=False, opacity=.8)
    p.path(horn, "none", line=outline(BR))
    p.oval(206, 131, 18, 56, shade(BR, -.1))
    p.oval(208, 131, 12, 48, "#3b2a12", line=False)
    p.oval(212, 131, 6, 34, "#5a4220", line=False)
    p.tube("M98,139 C70,139 52,128 48,104 C46,90 50,80 58,74", BR, 10)
    p.stroke("M96,135 C72,135 56,124 52,104", shade(BR, .5), 2.4, .8)
    p.path(smooth([(50, 66), (62, 62), (70, 70), (64, 82), (52, 80)], t=.9), "#2e2a26")


@Med("false-teeth", "Dentures", "-", "-", "a set of false teeth, pink gums, upper and lower, front view")
def false_teeth(p):
    p.shadow(128, 190, opacity=.12)
    GU = "#e58a9a"
    TE = "#fbf8ee"
    def row(y, up, n=8):
        ws = [14, 18, 22, 26, 26, 22, 18, 14][:n]
        x = 128 - sum(ws) / 2
        for i, w in enumerate(ws):
            dy = abs(i - 3.5) * 3.2
            h = 30 - abs(i - 3.5) * 2.6
            if up: p.rect(x + 1, y + dy - 6, w - 2, h + 6, TE, r=(2, 2, 8, 8), line="#b9b09a", width=2)
            else: p.rect(x + 1, y - dy - h, w - 2, h + 6, TE, r=(8, 8, 2, 2), line="#b9b09a", width=2)
            x += w
    # upper set: gum crescent, teeth hanging down; lower: teeth up from its gum
    row(108, True)
    up = smooth([(42, 98, 0), (70, 70), (128, 58), (186, 70), (214, 98, 0), (186, 100), (128, 104), (70, 100)], t=.8)
    p.path(up, GU)
    p.stroke("M70,78 Q128,64 186,78", shade(GU, .35), 4, .8)
    row(174, False)
    lo = smooth([(46, 166, 0), (70, 176), (128, 180), (186, 176), (210, 166, 0), (186, 200), (128, 212), (70, 200)], t=.8)
    p.path(lo, GU)
    p.stroke("M80,198 Q128,208 176,198", shade(GU, -.15), 3, .8)


@Med("face-mask", "Face mask", "-", "face mask", "pleated surgical mask with ear loops, front view")
def face_mask(p):
    MB = "#9ccbe6"
    for s in (-1, 1):
        p.tube(oval_d(128 + s * 92, 128, 26, 40), "#f4f6f8", 4, line="#b9c1c9")
    body = smooth([(48, 84, 0), (128, 76), (208, 84, 0), (212, 128), (206, 172, 0), (128, 184), (50, 172, 0), (44, 128)], t=.7)
    p.path(body, MB)
    with p.clip(body):
        for y in (112, 136, 160):
            p.path(smooth([(30, y), (128, y - 6), (226, y), (226, y + 8), (128, y + 2), (30, y + 8)], t=.7), shade(MB, -.18), line=False)
            p.stroke("M30,%d Q128,%d 226,%d" % (y, y - 12, y), shade(MB, .4), 2, .8)
    p.path(body, "none", line=outline(MB))
    p.stroke("M50,86 Q128,76 206,86", "#f4f6f8", 7)
    p.stroke("M52,170 Q128,186 204,170", "#f4f6f8", 7)
    p.stroke("M100,82 Q128,78 156,82", "#c9ced4", 3)


@Med("gas-mask", "Gas mask", "-", "-", "rubber face piece, two round eye glasses, a filter canister at the mouth")
def gas_mask(p):
    RB = "#4e5a40"
    for s in (-1, 1):
        p.tube("M%d,110 L%d,96" % (128 + s * 70, 128 + s * 104), RUBBER, 10)
        p.tube("M%d,150 L%d,168" % (128 + s * 64, 128 + s * 100), RUBBER, 10)
    face = smooth([(128, 30), (182, 46), (206, 96), (200, 150), (170, 200), (128, 214), (86, 200), (56, 150), (50, 96), (74, 46)], t=.9)
    p.path(face, RB)
    with p.clip(face):
        p.path(oval_d(160, 140, 70, 90), shade(RB, -.2), line=False)
        p.stroke("M86,56 Q128,38 170,56", shade(RB, .35), 4, .8)
    for x in (96, 160):
        p.circle(x, 106, 26, "#9aa1a9")
        g = oval_d(x, 106, 19, 19)
        p.path(g, "#b8d3e0", line="#4f6b7a", width=2)
        p.stroke(arc_d(x, 106, 13, 13, 200, 260), WHITE, 4, .9)
    p.oval(128, 176, 40, 34, shade(RB, -.1))
    can = oval_d(128, 182, 32, 30)
    p.path(can, "#8a8f5a")
    p.stroke(oval_d(128, 182, 22, 20) + oval_d(128, 182, 12, 11), shade("#8a8f5a", -.3), 2)
    p.stroke(dots_d([(128 + 17 * math.cos(a / 3), 182 + 15 * math.sin(a / 3)) for a in range(0, 19, 2)]), shade("#8a8f5a", -.45), 3)
    p.stroke(arc_d(128, 182, 27, 25, 200, 250), shade("#8a8f5a", .4), 3, .8)


@Med("plague-doctor-mask", "Plague doctor's mask", "-", "plague", "17th-century beaked leather mask with glass eyes, three-quarter view")
def plague_mask(p):
    p.shadow(130, 170, opacity=.12)
    LE = "#3d2e25"
    # a smooth rounded leather cowl, the face to the right with two glass eyes, the beak from below them
    cowl = smooth([(44, 132), (52, 76), (90, 40), (140, 36), (176, 62), (184, 110), (172, 168), (136, 204), (86, 206), (54, 180)], t=.9)
    p.path(cowl, LE)
    with p.clip(cowl):
        p.path(oval_d(70, 150, 56, 90), shade(LE, -.2), line=False)
        p.stroke("M74,62 Q110,42 150,52", shade(LE, .35), 4, .7)
        p.stroke("M96,46 Q84,120 104,200", shade(LE, -.35), 2.4, .8)
    beak = smooth([(130, 116, 0), (160, 108), (182, 114), (212, 146), (242, 204, 0), (204, 178), (170, 162), (136, 150, 0)], t=.8)
    p.path(beak, shade(LE, .14))
    with p.clip(beak):
        p.path(smooth([(130, 140), (176, 150), (244, 206), (180, 210), (130, 170)]), shade(LE, -.12), line=False)
        p.stroke("M140,116 Q186,118 236,190", shade(LE, .45), 3, .7)
    dashed(p, "M134,132 Q184,136 236,196", shade(LE, .55), 1.6, "4 4")
    p.circle(214, 172, 2, shade(LE, -.4), line=False)
    for x, y, r in ((124, 94, 15), (166, 92, 12)):
        p.circle(x, y, r + 5, BRASS)
        p.circle(x, y, r, "#b8d3e0", line="#4f6b7a", width=2)
        p.stroke(arc_d(x, y, r * .65, r * .65, 200, 260), WHITE, 3, .9)
    p.tube("M48,124 Q78,126 104,108", shade(LE, .2), 6)
    p.circle(48, 126, 5, BRASS, width=2)


@Med("leech-jar", "Apothecary jar", "-", "pharmacy", "maiolica albarello: waisted jar, blue and yellow bands, a blank label scroll, parchment tied over")
def albarello(p):
    p.shadow(128, 150)
    CE = "#f3efe2"
    BL = "#2f5f9e"
    prof = [(54, 50), (64, 54), (76, 58), (130, 50), (196, 58), (214, 54), (226, 48)]
    v = vessel(p, prof, CE, open_=False, side=-.12, light=.5)
    d = v["d"]
    for y0, y1, c in ((70, 80, BL), (84, 90, YELLOW), (176, 182, YELLOW), (186, 198, BL), (210, 216, BL)):
        ring(p, prof, y0, y1, c, d)
    with p.clip(d):
        scroll = smooth([(84, 116, 0), (172, 116, 0), (178, 132), (172, 150, 0), (84, 150, 0), (78, 132)], t=.7)
        p.path(scroll, "#f8f4e8", line=BL, width=2)
        p.path(poly([(72, 110), (86, 116), (86, 150), (72, 156), (78, 132)]), shade(BL, .3), line=BL, width=2)
        p.path(poly([(184, 110), (170, 116), (170, 150), (184, 156), (178, 132)]), shade(BL, .3), line=BL, width=2)
        for y in (100, 164):
            p.stroke("".join("M%d,%d q4,-6 8,0 q4,6 8,0" % (x, y) for x in range(60, 200, 16)), BL, 2.4)
    p.path(d, "none", line=outline(CE))
    # the parchment cover tied over the mouth
    pa = smooth([(68, 56, 0), (84, 40), (128, 34), (172, 40), (188, 56, 0), (184, 70), (176, 64), (164, 72), (150, 66), (128, 72),
                 (106, 66), (92, 72), (80, 64), (72, 70)], t=.7)
    p.path(pa, "#e8d6a8")
    p.stroke("M74,62 Q128,74 182,62", "#8a3d27", 3)


@Med("plaster-cast", "Plaster cast", "-", "plaster cast", "white plaster cast on a lower leg, toes showing, a walking heel")
def plaster_cast(p):
    p.shadow(140, 150)
    CA = "#f3f1ea"
    # the trouser leg rolled up above the cast, the skin between, the cast and the toes
    p.path(smooth([(96, 22, 0), (164, 22, 0), (168, 46), (160, 60, 0), (100, 60, 0), (92, 46)], t=.7), "#4a6fa5")
    p.stroke("M98,36 Q130,42 164,36", shade("#4a6fa5", -.25), 2.4)
    p.rect(104, 56, 52, 22, SKIN)
    toes = smooth([(196, 196), (226, 194), (240, 202), (238, 218), (224, 224), (196, 220)], t=.8)
    p.path(toes, SKIN)
    p.stroke("M228,198 v20 M219,196 v24 M210,196 v24", shade(SKIN, -.3), 1.6)
    cast = smooth([(100, 72, 0), (160, 72, 0), (162, 120), (156, 170), (172, 190), (206, 192, 0), (210, 222, 0), (150, 226, 0),
                   (110, 222), (98, 196), (102, 150), (96, 110)], t=.7)
    p.path(cast, CA)
    with p.clip(cast):
        p.stroke("".join("M80,%d L190,%d" % (y, y - 18) for y in range(74, 240, 12)), shade(CA, -.1), 2)
        p.path(poly([(140, 60), (200, 60), (200, 240), (130, 240)]), shade(CA, -.08), line=False)
        p.stroke("M114,90 q-4,40 2,90", WHITE, 5, .8)
    p.path(cast, "none", line="#a9a69c")
    p.stroke("M122,118 c-6,-8 -16,0 0,10 c16,-10 6,-18 0,-10", "#d9453b", 2)
    p.circle(140, 150, 9, "none", line="#3f6fb2", width=1.8)
    p.stroke("M136,148 v0 M144,148 v0", "#3f6fb2", 2.4)
    p.stroke("M135,153 q5,4 10,0", "#3f6fb2", 1.6)
    p.rect(150, 222, 30, 10, RUBBER, r=3, width=2)


@Med("dentist-chair", "Dentist's chair", "-", "dentist", "reclining chair on a pillar, an overhead lamp and an instrument tray")
def dentist_chair(p):
    p.shadow(128, 200)
    UP = "#5fb3c4"
    FR = "#e8ecef"
    # the lamp on its arm, the pillar and base
    p.tube("M58,150 L58,24 L150,24", "#c9ced4", 7)
    p.tube("M150,24 L150,38", "#c9ced4", 6)
    p.path(smooth([(126, 40, 0), (174, 40, 0), (168, 58), (132, 58)], t=.6), FR)
    p.oval(150, 58, 18, 4, "#fff6c8", width=2)
    p.oval(124, 226, 60, 8, "#9aa1a9")
    p.rect(110, 156, 28, 70, FR)
    p.rect(124, 158, 10, 66, shade(FR, -.12), line=False)
    # the chair: backrest reclined left, seat, leg rest down to the right
    back = rpoly_d([(34, 70), (52, 60), (100, 140), (82, 150)], 10)
    p.path(back, UP)
    p.path(rpoly_d([(24, 42), (44, 34), (54, 56), (36, 64)], 8), UP)
    p.path(rpoly_d([(84, 132), (166, 132), (166, 154), (84, 154)], 10), UP)
    p.path(rpoly_d([(160, 134), (176, 132), (234, 178), (222, 192)], 10), UP)
    p.rect(224, 186, 24, 10, FR, r=3)
    for d in ("M40,64 L92,140", "M90,136 L162,136", "M168,138 L226,182"):
        p.stroke(d, shade(UP, .4), 3, .8)
    p.rect(88, 118, 48, 9, FR, r=4)
    # the instrument tray on a swing arm
    p.tube("M58,96 L186,96", "#c9ced4", 5)
    p.path(poly([(170, 86), (232, 86), (226, 98), (176, 98)]), FR)
    p.stroke("M182,84 L200,82 M190,88 L214,84 M204,90 L224,86", "#7d8289", 2)


@Med("hospital-bed", "Hospital bed", "-", "bed", "adjustable bed: thick mattress, head section raised at a hinge, blanket, side rail, castors")
def hospital_bed(p):
    p.shadow(128, 236)
    FR = "#c9ced4"
    PN = "#7fa7c9"
    MA = "#eef2f5"
    from vehiclelib import wheel
    p.rect(12, 70, 30, 120, PN, r=8)
    p.rect(216, 112, 28, 78, PN, r=8)
    # the frame on legs and castors
    p.rect(30, 172, 196, 12, FR, r=3)
    for x in (46, 208):
        p.rect(x - 5, 182, 10, 26, FR)
        wheel(p, x, 214, 12, kind="hub")
    p.stroke("M80,184 L128,200 L176,184", "#8d969f", 4)
    # mattress: the raised head section hinged at (94, 150), the flat body section
    p.path(rpoly_d([(94, 128), (216, 128), (216, 172), (94, 172)], 6), MA, line="#9aa4ae")
    p.stroke("M96,140 H214", "#c3cad1", 2)
    p.path(rpoly_d([(40, 96), (68, 78), (112, 134), (98, 172), (70, 170)], 6), MA, line="#9aa4ae")
    p.stroke("M52,104 L96,162", "#c3cad1", 2)
    p.circle(96, 168, 4, "#8d969f", width=1.5)
    p.path(smooth([(48, 92), (66, 80), (88, 106), (86, 122), (64, 118)], t=.9), WHITE, line="#b9c1c9")
    # the blanket over the body section, folded back at its top
    bl = smooth([(110, 122, 0), (214, 122, 0), (220, 158, 0), (112, 158, 0)], t=.5)
    p.path(bl, "#9cc3a6")
    p.rect(108, 120, 18, 38, shade("#9cc3a6", .25), r=4)
    p.stroke("M140,136 Q170,132 210,140", shade("#9cc3a6", -.25), 2)
    # the side rail on the frame, in front of the mattress's lower edge
    rail = rect_d(104, 154, 92, 26, 6) + " " + rect_d(112, 160, 76, 12, 3)
    eo(p, rail, FR)
    for x in (132, 150, 168):
        p.rect(x, 160, 3, 12, FR, line=False)
    p.rect(118, 178, 8, 8, "#8d969f", line=False)
    p.rect(174, 178, 8, 8, "#8d969f", line=False)
