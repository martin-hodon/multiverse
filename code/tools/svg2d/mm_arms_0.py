"""mm_arms_0.py -- arms and armour (objects/arms-armour/...) as museum / encyclopedia plates.

Weapons are shown at rest: swords and hafted weapons lie at a slant, point up and away (armslib's local frame via
kitchenlib.placed: the point at (0, 0), the weapon running down +y), or stand upright on a low display plinth (the
pieces the list asks for upright); bows hang upright, guns stand muzzle up, siege engines stand side-on facing right.
Helmets and shields face the viewer or turn side-on where their profile is what tells them apart (galea, bascinet,
pickelhaube, brodie). No people, no gore, no real national symbols (shield devices are plain heraldic partitions or
simple motifs). Eras are told apart by material (bronze, iron, steel, lacquer), blade profile and hilt."""
import math
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, leaf_d, f
from kitchenlib import placed, capsule_d
from householdlib import rod, eo, hatch, dashed
from toolslib import union, band, forged, tool_shadow, metal
from vehiclelib import compact, wheel
from armslib import (twice, body, flintlock, trigger_guard, blade_geo, blade, fuller, cross, grip, pommel, haft, socket, rivets, mail, lames, boss, rim, tassel,
                     stand_base, ribbon_d, mirrored, STEEL, STEEL_L, STEEL_M, STEEL_D, IRON, IRON_L, BRONZE, BRONZE_L, BRASS, GOLD, LEATHER,
                     LEATHER_D, WOOD, WOOD_L, WOOD_D, OAK, RED, LACQUER, SILK_BLUE, CLOTH, WHITE)

G = "objects/arms-armour/"
BONE = "#e8dcbc"
HORN = "#5b4636"


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    def wrap(fn):
        def run(p):
            fn(p); compact(p)
        run.__name__ = fn.__name__
        run.__module__ = __name__
        return asset(G + id_, title, **meta)(run)
    return wrap


def lying(p, L, ang=45, cx=128, cy=126, shadow=True, k=1.0):
    """a weapon L long lying at a slant, point up-right, centred on (cx, cy) and scaled by k"""
    if shadow: tool_shadow(p, 128, 200, op=.1)
    return p.group("translate(%s,%s) rotate(%s) scale(%s) translate(0,%s)" % (f(cx), f(cy), f(ang), f(k), f(-L / 2)))


def upright(p, L, cx=128, top=None, base_w=60, plinth=True):
    """an upright piece standing on a plinth: returns a group whose local frame has the point at (0, 0)"""
    h = 14 if plinth else 0
    if plinth: stand_base(p, cx, base_w)
    else: p.shadow(cx, base_w, opacity=.16)
    y0 = GROUND - h - L if top is None else top
    return p.group("translate(%s,%s)" % (f(cx), f(y0)))


# ---- swords --------------------------------------------------------------------------------------------------------
STRAIGHT = [(0, 0, 0), (.13, .4, .4), (1, .5, .5)]


@A("sword", "Sword", "items/weapons/sword", "sword", "a straight double-edged arming sword, cruciform hilt, lying at a slant")
def sword(p):
    Lb = 196
    with lying(p, 268):
        g = blade_geo(Lb, 21, STRAIGHT)
        blade(p, g, ridge=False)
        fuller(p, g, .2, .97, 5)
        grip(p, Lb + 3, Lb + 48, 11, LEATHER, "leather", w1=10)
        cross(p, Lb + 2, 31, 8, STEEL, droop=2)
        pommel(p, Lb + 47, 10, "disc")


@A("gladius", "Gladius", "items/weapons/gladius", "sword", "short Roman sword: parallel edges, long point, bone grip with finger ridges, round guard and ball pommel")
def gladius(p):
    Lb = 140
    with lying(p, 228, cx=126, cy=128):
        g = blade_geo(Lb, 28, [(0, 0, 0), (.22, .5, .5, "e"), (.6, .46, .46), (1, .5, .5)])
        g.keys[1] = (.22, .5, .5, "e")
        blade(p, g)
        p.path(oval_d(0, Lb + 4, 21, 8), BONE)
        p.path(rect_d(-14, Lb - 1, 28, 6, 2), BRASS, width=2)
        grip(p, Lb + 10, Lb + 50, 14, BONE, "ridged", w1=13)
        p.path(oval_d(0, Lb + 66, 16, 14), BONE)
        p.path(oval_d(-5, Lb + 62, 5, 6), WHITE, line=False, opacity=.5)
        p.circle(0, Lb + 81, 4, BRASS, width=1.6)


@A("xiphos", "Xiphos", "items/weapons/xiphos", "sword", "Greek leaf-bladed short sword: the blade swells towards the point, a small bar guard, a disc pommel")
def xiphos(p):
    Lb = 160
    with lying(p, 236):
        g = blade_geo(Lb, 30, [(0, 0, 0), (.14, .42, .42), (.34, .5, .5), (.8, .33, .33), (1, .36, .36)])
        blade(p, g)
        p.path(rect_d(-20, Lb - 2, 40, 9, 4), BRONZE, width=2.4)
        grip(p, Lb + 7, Lb + 50, 12, WOOD_D, "leather", w1=13, n=1)
        rivets(p, [(0, Lb + 20), (0, Lb + 38)], 2.3, BRONZE_L)
        p.path(rect_d(-15, Lb + 50, 30, 10, 5), BRONZE, width=2.4)
        p.path(oval_d(0, Lb + 66, 10, 7), BRONZE, width=2.4)


@A("khopesh", "Khopesh", "-", "sword", "Egyptian bronze sickle-sword standing upright on a plinth: a straight shank, the sharp outer curve of the hook")
def khopesh(p):
    stand_base(p, 128, 70)
    B = BRONZE
    # the hilt: a wooden-inlaid grip down to the plinth, then the shank and the hooked blade
    y0 = GROUND - 14
    d = smooth([(120, y0 - 56, 0), (122, 136), (124, 104), (136, 74), (160, 54), (192, 50), (218, 66), (232, 94), (234, 124, 0),
                (220, 104), (202, 92), (182, 92), (164, 104), (152, 124), (146, 142), (143, y0 - 56, 0)], t=.9)
    p.path(d, B)
    with p.clip(d):
        p.path(smooth([(110, 140), (114, 100), (130, 64), (160, 42), (196, 40), (226, 58), (244, 96), (246, 130), (232, 120), (226, 90),
                       (208, 66), (190, 58), (162, 62), (140, 84), (130, 110), (128, 150)]), BRONZE_L, line=False)
        p.stroke(smooth([(134, 160), (138, 124), (152, 98), (176, 78), (204, 76), (222, 92)], closed=False), shade(B, -.3), 1.6, .8)
    p.path(d, "none", line=outline(B))
    # grip with dark wood inlay and a flared bronze end
    gd = rect_d(119, y0 - 58, 22, 54, 4)
    p.path(gd, B)
    p.path(rect_d(123, y0 - 54, 14, 46, 4), "#3e2a1e", width=1.6)
    p.stroke("M126,%s h8 M126,%s h8 M126,%s h8" % (f(y0 - 42), f(y0 - 30), f(y0 - 18)), BRONZE_L, 1.6)
    p.path(rect_d(115, y0 - 6, 30, 7, 3), B, width=2.2)


@A("viking-sword", "Viking sword", "items/weapons/viking-sword", "sword", "a broad, near-parallel blade with a rounded point and a wide fuller, a short thick lower guard, a short grip and a lobed pommel on its upper guard bar")
def viking_sword(p):
    Lb = 196
    with lying(p, 258):
        g = blade_geo(Lb, 26, [(0, 0, 0), (.07, .42, .42), (.18, .48, .48), (1, .5, .5)])
        blade(p, g, ridge=False)
        fuller(p, g, .14, .98, 10)
        grip(p, Lb + 5, Lb + 36, 12, LEATHER_D, "leather", n=3)
        p.path(rect_d(-20, Lb - 2, 40, 10, 3), IRON_L)
        p.stroke("M-16,%s h32" % f(Lb + 3), GOLD, 1.6, .9)
        P_ = IRON_L
        p.path(rect_d(-16, Lb + 35, 32, 7, 2), P_)
        union(p, [oval_d(-10, Lb + 45, 6.5, 6), oval_d(10, Lb + 45, 6.5, 6), oval_d(0, Lb + 47, 8, 8)], P_, width=1.4)
        p.stroke("M-4,%s l-2,7 M4,%s l2,7" % (f(Lb + 42), f(Lb + 42)), shade(P_, -.35), 1.4)
        p.stroke("M-12,%s h24" % f(Lb + 38.5), GOLD, 1.4, .9)


@A("longsword", "Longsword", "items/weapons/longsword", "sword", "hand-and-a-half sword standing upright on a plinth: long cross, long grip, wheel pommel")
def longsword(p):
    Lb = 152
    with upright(p, 208):
        g = blade_geo(Lb, 20, [(0, 0, 0), (.15, .38, .38), (1, .5, .5)])
        blade(p, g)
        fuller(p, g, .45, .98, 4)
        grip(p, Lb + 3, Lb + 42, 11, LEATHER_D, "wire", w1=10)
        cross(p, Lb + 2, 40, 7, STEEL, droop=0)
        pommel(p, Lb + 41, 8, "wheel")


@A("claymore", "Claymore", "items/weapons/claymore", "sword", "Scottish two-handed sword: quillons sloping towards the blade, ending in quatrefoils, langets, long grip")
def claymore(p):
    Lb = 200
    with lying(p, 300):
        g = blade_geo(Lb, 21, [(0, 0, 0), (.12, .38, .38), (1, .5, .5)])
        blade(p, g)
        grip(p, Lb + 3, Lb + 64, 12, LEATHER_D, "leather", w1=10, n=5)
        p.path(poly([(-5, Lb - 16), (5, Lb - 16), (7, Lb + 4), (-7, Lb + 4)]), STEEL_M, width=2)
        vguard(p, Lb + 4, 36, 18, 6, STEEL_M)
        pommel(p, Lb + 63, 9, "wheel", STEEL_M)


@A("zweihander", "Zweihänder", "items/weapons/zweihander", "sword", "huge two-hander: a leather-wrapped ricasso with parrying hooks, a wide cross, a long grip and pear pommel")
def zweihander(p):
    Lb = 196
    with lying(p, 318, cx=126, cy=126):
        g = blade_geo(Lb, 24, [(0, 0, 0), (.12, .4, .4), (.78, .5, .5, "e"), (.8, .3, .3, "e"), (1, .3, .3)])
        g.keys[2] = (.78, .5, .5, "b")
        blade(p, g, ridge=True)
        grip(p, Lb * .8 + 6, Lb - 1, 15, RED, "leather", n=2)
        # the parrying hooks
        for s in (-1, 1):
            p.path(smooth([(s * 6, Lb * .8 + 4), (s * 18, Lb * .8 - 2), (s * 24, Lb * .8 - 12, 0), (s * 19, Lb * .8 + 2), (s * 7, Lb * .8 + 11)]), STEEL_M, width=2.2)
        grip(p, Lb + 4, Lb + 72, 13, LEATHER_D, "leather", w1=12, n=3)
        p.path(oval_d(0, Lb + 38, 9, 6), LEATHER_D)
        cross(p, Lb + 3, 44, 8, STEEL_M, droop=-6, ends="flare")
        pommel(p, Lb + 71, 9, "pear", STEEL_M)


@A("rapier", "Rapier", "items/weapons/rapier", "rapier", "a long thin blade with a swept hilt: straight quillons, a knuckle bow to the pommel, two small rings on the ricasso and a sweep bar")
def rapier(p):
    Lb = 218
    with lying(p, 296):
        g = blade_geo(Lb, 11, [(0, 0, 0), (.05, .3, .3), (1, .5, .5)])
        blade(p, g, edge_line=False)
        H = Lb + 4
        grip(p, H, H + 40, 10, "#6b6f76", "wire", w1=9)
        for sx in (-1, 1):   # the pas d'ane rings
            p.path(oval_d(sx * 9, H - 10, 6, 8), "none", line=outline(STEEL), width=5)
            p.path(oval_d(sx * 9, H - 10, 6, 8), "none", line=STEEL, width=2.6)
        for d in ("M-37,%s C-34,%s -18,%s -5,%s" % (f(H), f(H + 30), f(H + 44), f(H + 45)),
                  "M-27,%s C-32,%s -26,%s -15,%s" % (f(H + 24), f(H + 10), f(H - 6), f(H - 10))):
            p.tube(d, STEEL, 3, width=1.4)
        cross(p, H, 38, 5, STEEL, droop=0, ends="ball", waist=1)
        pommel(p, H + 40, 9, "pear")


def vguard(p, y, half, rise, h, fill):
    """straight quillons angled towards the point (a claymore's V), each ending in a quatrefoil of four rings"""
    for s in (-1, 1):
        ex, ey = s * half, y - rise
        p.path(capsule_d((0, y), (ex, ey), h * 1.3, h), fill, width=2.4)
        r = h * .55
        cx, cy = ex + s * r * 1.4, ey - r * .9
        d2 = " ".join(oval_d(cx + dx * r, cy + dy * r, r, r) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        union(p, [d2], fill, width=1.3)
        p.circle(cx, cy, r * .5, shade(fill, -.35), line=False)
    p.path(rect_d(-8, y - 5, 16, 10, 3), fill, width=2.4)


def knuckle_bow(p, H, gl, side, fill, w=4.5, out=16):
    d = "M%s,%s C%s,%s %s,%s %s,%s" % (f(side * 6), f(H), f(side * out), f(H + 4), f(side * out), f(H + gl - 6), f(side * 3), f(H + gl + 2))
    p.tube(d, fill, w, width=1.8)


@A("sabre", "Sabre", "items/weapons/sabre", "sword", "a curved single-edged cavalry sword with a brass stirrup guard (knuckle bow), a wire-bound grip")
def sabre(p):
    Lb = 206
    with lying(p, 272, ang=40):
        g = blade_geo(Lb, 19, [(0, -.25, .25), (.15, .5, .44), (1, .5, .5)], bend=.075, tip=.25)
        blade(p, g, "single")
        fuller(p, g, .3, .92, 4, off=4)
        H = Lb + 6
        grip(p, H, H + 44, 12, LACQUER, "wire", w1=11)
        p.path(rect_d(-9, Lb - 2, 18, 9, 3), BRASS, width=2.2)
        p.path(smooth([(-9, Lb + 2), (-22, Lb + 4), (-24, Lb + 9, 0), (-8, Lb + 9)]), BRASS, width=2.2)
        knuckle_bow(p, Lb + 6, 44, -1, BRASS, out=19)
        p.path(rect_d(-7, H + 42, 14, 10, (2, 2, 7, 3)), BRASS, width=2.2)


@A("cutlass", "Cutlass", "-", "sword", "a short broad naval sabre with a black iron cup (shell) guard round the grip")
def cutlass(p):
    Lb = 156
    with lying(p, 238, ang=40, cx=124, cy=130):
        g = blade_geo(Lb, 30, [(0, -.3, .3), (.17, .5, .38), (1, .5, .5)], bend=.09, tip=.3)
        blade(p, g, "single")
        H = Lb + 6
        # the cup guard: a dished iron shell on the edge side, its lit inside facing us, the grip in front of it
        cup = smooth([(10, Lb - 3), (-12, Lb - 8), (-34, Lb + 8), (-38, Lb + 30), (-26, Lb + 48), (-6, Lb + 54, 0), (2, Lb + 46), (10, Lb + 6, 0)], t=.8)
        p.path(cup, IRON)
        p.path(smooth([(2, Lb + 2), (-14, Lb), (-29, Lb + 12), (-31, Lb + 30), (-22, Lb + 43), (-6, Lb + 47), (-2, Lb + 30)], t=.8), IRON_L, line=False)
        p.path(oval_d(-22, Lb + 18, 4, 9, 20), shade(IRON_L, .4), line=False, opacity=.7)
        grip(p, H, H + 42, 13, WOOD_D, "cord", w1=12)
        p.path(rect_d(-8, H + 40, 16, 9, (2, 2, 6, 6)), IRON, width=2.2)


@A("scimitar", "Scimitar", "items/weapons/shamshir", "sword", "a strongly curved, slender Persian blade (shamshir) with a cross guard and a hooked pistol-grip pommel")
def scimitar(p):
    Lb = 196
    with lying(p, 250, ang=30, cx=122, cy=120):
        g = blade_geo(Lb, 17, [(0, 0, 0), (.08, .42, .42), (.4, .5, .48), (1, .5, .5)], bend=.26, tip=0)
        blade(p, g, "single", bevel=.45)
        H = Lb + 5
        grip(p, H, H + 34, 11, HORN, "leather", w1=11, n=1)
        p.path(smooth([(-6, H + 32), (6, H + 32), (5, H + 40), (-8, H + 48), (-18, H + 50, 0), (-12, H + 42), (-6, H + 38)]), HORN)
        p.path(smooth([(-6, H + 32), (6, H + 32), (5, H + 38), (-6, H + 38)], t=0), GOLD, width=2)
        cross(p, Lb + 2, 20, 7, GOLD, ends="ball", waist=.9)
        p.path(smooth([(-4, Lb - 10, 0), (4, Lb - 10, 0), (5, Lb, 0), (-5, Lb, 0)], t=0), GOLD, width=2)


@A("katana", "Katana", "items/weapons/katana", "sword", "Japanese sword: a gently curved blade with its temper line, the round iron guard (tsuba), a long braided grip")
def katana(p):
    Lb = 196
    with lying(p, 292, ang=42):
        g = blade_geo(Lb, 16, [(0, -.48, .48), (.12, .5, .5), (1, .5, .5)], bend=.06, tip=.48)
        blade(p, g, "single", hamon=True, bevel=.45)
        H = Lb + 6
        p.path(rect_d(-9, Lb - 6, 18, 10, 2), GOLD, width=2)
        p.path(oval_d(0, Lb + 6, 17, 5.5), IRON)
        p.path(oval_d(0, Lb + 4, 13, 3), IRON_L, line=False, opacity=.6)
        grip(p, H + 5, H + 80, 13, "#1f2a44", "ito", w1=12)
        p.path(rect_d(-7, H + 78, 14, 8, (1, 1, 6, 6)), "#2a2a2e", width=2)


@A("dao", "Dao", "items/weapons/dao", "sword", "Chinese sabre standing upright on a plinth: a broad single-edged blade swelling towards the point, a disc guard, a cord-wrapped grip")
def dao(p):
    Lb = 140
    with upright(p, 210, cx=126):
        g = blade_geo(Lb, 26, [(0, -.4, .4), (.2, .72, .4), (.5, .55, .45), (1, .42, .42)], bend=.08, tip=.4)
        blade(p, g, "single")
        p.path(rect_d(-9, Lb - 6, 18, 8, 2), BRASS, width=2)
        p.path(oval_d(0, Lb + 5, 19, 6), BRASS)
        grip(p, Lb + 10, Lb + 62, 12, "#7a2420", "cord", w1=11)
        pommel(p, Lb + 62, 8, "cap", BRASS)


@A("jian", "Jian", "items/weapons/jian", "sword", "Chinese straight sword: a slim double-edged ridged blade, a winged guard, a red tassel on the pommel")
def jian(p):
    Lb = 196
    with lying(p, 272, cx=134, cy=120, k=.95):
        g = blade_geo(Lb, 15, [(0, 0, 0), (.08, .4, .4), (1, .5, .5)])
        blade(p, g)
        H = Lb + 6
        p.path(smooth([(-16, Lb - 6, 0), (-6, Lb), (6, Lb), (16, Lb - 6, 0), (14, Lb + 6), (0, Lb + 8), (-14, Lb + 6)], t=.7), BRASS)
        grip(p, H, H + 46, 10, "#2c2320", "cord", w1=10)
        p.path(smooth([(-6, H + 46, 0), (6, H + 46, 0), (9, H + 52), (6, H + 58, 0), (-6, H + 58, 0), (-9, H + 52)]), BRASS)
        tassel(p, 0, H + 58, 26, RED)


@A("dagger", "Dagger", "items/weapons/dagger", "dagger", "a double-edged dagger standing upright on a plinth: ridged blade, ball-ended cross, wire grip")
def dagger(p):
    Lb = 112
    with upright(p, 182, cx=128, base_w=56):
        g = blade_geo(Lb, 28, [(0, 0, 0), (.6, .4, .4), (1, .5, .5)])
        blade(p, g)
        grip(p, Lb + 4, Lb + 46, 13, "#6b6f76", "wire", w1=12)
        cross(p, Lb + 3, 25, 8, STEEL, droop=3, ends="ball")
        pommel(p, Lb + 46, 11, "ball")


@A("tanto", "Tanto", "items/weapons/tanto", "dagger", "Japanese knife upright on a plinth: a short single-edged blade with temper line, a small tsuba and braided grip")
def tanto(p):
    Lb = 106
    with upright(p, 182, cx=128, base_w=56):
        g = blade_geo(Lb, 22, [(0, -.48, .48), (.2, .5, .5), (1, .5, .5)], bend=.02, tip=.48)
        blade(p, g, "single", hamon=True, bevel=.45)
        p.path(rect_d(-12, Lb - 6, 24, 10, 2), GOLD, width=2)
        p.path(oval_d(0, Lb + 6, 18, 5), IRON)
        grip(p, Lb + 11, Lb + 70, 16, "#5a1f22", "ito", w1=15)
        p.path(rect_d(-8.5, Lb + 68, 17, 8, (1, 1, 6, 6)), "#2a2a2e", width=2)


@A("seax", "Seax", "items/weapons/seax", "dagger", "Saxon single-edged knife: a broken-back blade angling down to the point, a long wooden grip, no guard")
def seax(p):
    Lb = 158
    with lying(p, 238, ang=42):
        g = blade_geo(Lb, 30, [(0, .5, -.5), (.38, .5, .5, "b"), (1, .45, .45)], tip=-.5)
        blade(p, g, "single", bevel=.3)
        with p.clip(g.d):
            p.stroke(smooth([g.at(s, 4) for s in (.42, .6, .8, .98)], closed=False), shade(STEEL, -.3), 1.4)
        p.path(rect_d(-10, Lb - 2, 20, 8, 2), BRONZE, width=2)
        from toolslib import wood_handle
        with p.group("translate(0,%s)" % f(Lb + 6)):
            wood_handle(p, 0, 66, 17, 15, OAK, butt=1.08)
        p.path(rect_d(-8, Lb + 70, 16, 6, 3), BRONZE, width=2)


@A("kris", "Kris", "-", "dagger", "Malay dagger upright on a plinth: the evenly waved blade (nine waves) with faint pamor, the wide asymmetric base with its notch, a ring collar and a forward-bent carved hilt")
def kris(p):
    Lb = 136
    with upright(p, 196, cx=124, base_w=56):
        g = blade_geo(Lb, 17, [(0, 0, 0), (.16, .36, .36), (.85, .5, .5), (1, .52, .52)], wave=(.32, 9))
        d = blade(p, g, fill=STEEL_M, ridge=False, edge_line=False)
        with p.clip(d):
            pm = [g.at(s, 0) for s in [i / 18 for i in range(1, 18)]]
            p.stroke(smooth([(x - 3, y) for x, y in pm], closed=False) + smooth([(x + 3, y) for x, y in pm], closed=False), shade(STEEL_M, .55), 1.1, .7)
        p.path(smooth([(-11, Lb - 3, 0), (4, Lb - 6), (18, Lb - 5), (29, Lb - 2, 0), (27, Lb + 5, 0), (16, Lb + 6, 0), (13, Lb + 2, 0), (10, Lb + 7, 0),
                       (-11, Lb + 7, 0)], t=.6), "#8a929b", width=2.2)
        p.path(rect_d(-9, Lb + 7, 18, 6, 2), GOLD, width=1.8)
        rivets(p, [(-5, Lb + 10), (0, Lb + 10), (5, Lb + 10)], 1.1, GOLD, line=False)
        W = "#7a4a28"
        hd = smooth([(-8, Lb + 13, 0), (8, Lb + 13, 0), (10, Lb + 28), (16, Lb + 42), (21, Lb + 53), (12, Lb + 60), (0, Lb + 55), (-8, Lb + 41), (-10, Lb + 26)])
        with body(p, hd, W):
            p.stroke("M-10,%s q9,-6 20,1 M-10,%s q10,-6 22,2 M-6,%s q10,-5 22,4" % (f(Lb + 24), f(Lb + 34), f(Lb + 46)), shade(W, -.35), 1.5)
            p.path(rect_d(-12, Lb + 10, 8, 50), shade(W, .3), line=False, opacity=.5)


@A("scabbard", "Scabbard", "-", "scabbard", "a sword in its leather scabbard with brass locket and chape, the hilt showing")
def scabbard(p):
    Lb = 196
    with lying(p, 268):
        sd = smooth([(-6, 2, 0), (6, 2, 0), (14, Lb * .4), (15, Lb - 2, 0), (-15, Lb - 2, 0), (-14, Lb * .4)], t=.6)
        p.path(sd, LEATHER)
        with p.clip(sd):
            p.path(rect_d(3, -5, 20, Lb + 10), shade(LEATHER, -.2), line=False)
            p.path(rect_d(-10, -5, 4, Lb + 10), shade(LEATHER, .3), line=False, opacity=.7)
            dashed(p, "M0,%s V%s" % (f(30), f(Lb - 40)), shade(LEATHER, -.45), 1.3, "3 3")
        p.path(sd, "none", line=outline(LEATHER))
        p.path(smooth([(-6.5, 0, 0), (6.5, 0, 0), (10, 22), (5, 32), (0, 38, 0), (-5, 32), (-10, 22)]), BRASS)
        p.path(rect_d(-16.5, Lb - 34, 33, 32, 3), BRASS)
        band(p, rect_d(-16.5, Lb - 34, 33, 32, 3), -11, -5, WHITE, .5)
        p.circle(0, Lb - 20, 4.5, shade(BRASS, -.2), width=1.6)
        p.path(rect_d(-12, Lb * .55, 24, 8, 2), BRASS, width=2)
        grip(p, Lb + 3, Lb + 48, 11, LEATHER_D, "wire", w1=10)
        cross(p, Lb + 2, 31, 8, STEEL, droop=2)
        pommel(p, Lb + 47, 10, "disc")


@A("pocket-knife", "Pocket knife", "-", "pocket knife", "a red folding multi-tool knife lying open: the main blade, a corkscrew and a small blade unfolded")
def pocket_knife(p):
    tool_shadow(p, 132, 190, y=GROUND - 46, op=.12)
    with p.group("translate(4,6) rotate(-14 128 150)"):
        # unfolded tools first (they come out of the ends of the body)
        bl = smooth([(176, 140, 0), (176, 126), (210, 120), (244, 112), (232, 128), (206, 140, 0)], t=.6)
        p.path(bl, STEEL)
        p.path(smooth([(178, 128), (210, 122), (242, 113), (224, 124), (180, 134)], t=.6), STEEL_L, line=False)
        p.path(bl, "none", line=outline(STEEL))
        p.path(smooth([(60, 146, 0), (58, 132), (34, 120), (24, 122), (40, 138), (60, 156, 0)], t=.6), STEEL)
        hx = [(68 - t * .9 + 7 * math.sin(t * 1.6), 128 - t * 4.4) for t in [i * .5 for i in range(19)]]
        p.tube("M70,142 L68,128 " + smooth(hx, closed=False)[1:].replace("M", "L", 0), STEEL_M, 3.6, width=1.6)
        body = rect_d(56, 136, 130, 36, 18)
        p.path(rect_d(56, 140, 130, 36, 18), STEEL_D)
        p.path(body, "#d8322a")
        band(p, body, 0, 300, WHITE, 0)
        with p.clip(body):
            p.path(rect_d(50, 160, 150, 20), shade("#d8322a", -.18), line=False)
            p.path(rect_d(70, 140, 100, 6, 3), shade("#d8322a", .4), line=False, opacity=.7)
        p.path(body, "none", line=outline("#d8322a"))
        rivets(p, [(74, 154), (168, 154)], 3.2, STEEL)
        p.circle(178, 162, 5, STEEL_L, width=1.8)


# ---- polearms --------------------------------------------------------------------------------------------------------
def butt_spike(p, y, w, L=12, fill=IRON):
    p.path(smooth([(-w / 2, y, 0), (w / 2, y, 0), (w * .3, y + L * .6), (0, y + L, 0), (-w * .3, y + L * .6)]), fill, width=2.2)


@A("spear", "Spear", "items/weapons/spear", "spear", "a leaf-headed spear standing upright on its butt: iron head with a midrib, socket, ash shaft")
def spear(p):
    with upright(p, 220, base_w=26, plinth=False):
        g = blade_geo(54, 26, [(0, 0, 0), (.2, .38, .38), (.55, .5, .5), (1, .14, .14)])
        haft(p, 60, 214, 8, OAK)
        butt_spike(p, 212, 9, 8)
        socket(p, 50, 72, 7, 11)
        blade(p, g, fill=STEEL, edge_line=True)


@A("pilum", "Pilum", "items/weapons/pilum", "spear", "Roman heavy javelin: a small pyramidal point on a long thin iron shank, socketed into a wooden shaft")
def pilum(p):
    with lying(p, 330, ang=46, k=.92):
        p.path(smooth([(0, 0, 0), (5.5, 12, 0), (2, 16, 0), (-2, 16, 0), (-5.5, 12, 0)]), STEEL, width=2.2)
        p.path(poly([(0, 0), (5.5, 12), (2, 16), (0, 16)]), STEEL_L, line=False)
        p.path(rect_d(-2, 15, 4, 100), IRON, width=1.8)
        p.path(smooth([(-6, 112, 0), (6, 112, 0), (8, 134, 0), (-8, 134, 0)]), IRON_L, width=2.2)
        rivets(p, [(0, 120), (0, 128)], 1.6, STEEL)
        haft(p, 134, 326, 10, WOOD_L)
        p.path(rect_d(-6, 220, 12, 30, 3), LEATHER_D, width=2)
        hatch(p, rect_d(-6, 220, 12, 30, 3), [(-8, 222 + i * 5, 8, 226 + i * 5) for i in range(6)], shade(LEATHER_D, -.4), 1.1)
        butt_spike(p, 324, 9, 8)


@A("lance", "Lance", "-", "lance", "a knight's tilting lance: a painted, spiralled conical shaft, the crowned blunt tip, a steel vamplate over the grip")
def lance(p):
    with lying(p, 326, ang=45, cx=124, cy=130, k=.9):
        p.path(smooth([(-6, 6, 0), (-6, 0, 0), (-2, 4, 0), (0, -2, 0), (2, 4, 0), (6, 0, 0), (6, 6, 0), (7, 14, 0), (-7, 14, 0)]), STEEL, width=2)
        sd = smooth([(-6, 14, 0), (6, 14, 0), (12, 200, 0), (-12, 200, 0)])
        p.path(sd, "#f2ede2")
        with p.clip(sd):
            p.path(" ".join(poly([(-20, y), (20, y - 18), (20, y - 8), (-20, y + 10)]) for y in range(30, 210, 26)), "#2f5fa8", line=False)
            p.path(rect_d(4, 10, 12, 200), "#000", line=False, opacity=.12)
        p.path(sd, "none", line=outline("#2f5fa8"), width=2.4)
        vp = smooth([(-10, 196, 0), (10, 196, 0), (34, 226), (36, 234, 0), (-36, 234, 0), (-34, 226)], t=.6)
        p.path(vp, STEEL)
        band(p, vp, -26, -14, WHITE, .55)
        p.path(rect_d(-36, 230, 72, 6, 3), STEEL_M, width=2)
        grip(p, 236, 278, 12, LEATHER, "leather", n=3)
        p.path(smooth([(-9, 278, 0), (9, 278, 0), (11, 300), (9, 320), (0, 326), (-9, 320), (-11, 300)]), "#2f5fa8", width=2.4)


@A("pike", "Pike", "items/weapons/pike", "-", "a very long infantry spear: a small narrow head with long iron langets down the shaft")
def pike(p):
    with lying(p, 342, ang=45, cx=128, cy=126, k=.86):
        haft(p, 30, 342, 7, WOOD_L)
        p.stroke("M-3.5,30 V84 M3.5,30 V84", IRON, 2.6)
        rivets(p, [(0, 48), (0, 66), (0, 80)], 1.4, IRON_L, line=False)
        g = blade_geo(30, 12, [(0, 0, 0), (.4, .5, .5), (1, .22, .22)])
        blade(p, g, edge_line=False)
        socket(p, 28, 40, 6, 8, rings=False)


@A("halberd", "Halberd", "items/weapons/halberd", "halberd", "a long polearm whose head combines a spike, an axe blade and a back hook")
def halberd(p):
    with lying(p, 330, ang=45, cx=124, cy=130, k=.88):
        haft(p, 70, 326, 9, WOOD)
        butt_spike(p, 322, 9, 8)
        g = blade_geo(60, 12, [(0, 0, 0), (.3, .5, .5), (1, .3, .3)])
        blade(p, g)
        ax = smooth([(-4, 60, 0), (-14, 56), (-30, 44, 0), (-40, 62), (-42, 84), (-38, 108, 0), (-26, 100), (-14, 96), (-4, 96, 0)], t=.8)
        forged(p, ax, (-44, 40, 0, 110), STEEL_M, seed=3, marks=4)
        with p.clip(ax):
            p.path(smooth([(-30, 44), (-44, 62), (-44, 86), (-38, 110), (-34, 100), (-36, 84), (-36, 62), (-27, 50)]), STEEL_L, line=False)
        p.path(ax, "none", line=outline(STEEL_M))
        hk = smooth([(4, 66, 0), (16, 66), (30, 76), (34, 92, 0), (24, 82), (12, 80), (4, 82, 0)], t=.8)
        p.path(hk, STEEL_M)
        p.path(rect_d(-5, 58, 10, 42, 2), IRON)
        p.stroke("M-3,100 V150 M3,100 V150", IRON, 2.4)
        rivets(p, [(0, 70), (0, 88), (0, 120), (0, 140)], 1.6, STEEL)


@A("naginata", "Naginata", "items/weapons/naginata", "-", "Japanese polearm: a long curved blade on a black lacquered shaft with metal collars and a butt cap")
def naginata(p):
    with lying(p, 326, ang=45, cx=124, cy=130, k=.9):
        haft(p, 96, 324, 11, LACQUER)
        for y in (118, 132):
            p.path(rect_d(-7, y, 14, 6, 2), GOLD, width=1.8)
        p.path(rect_d(-7, 300, 14, 26, (2, 2, 6, 6)), GOLD, width=2)
        g = blade_geo(86, 20, [(0, -.45, .45), (.2, .5, .5), (1, .45, .45)], bend=.12, tip=.45)
        blade(p, g, "single", hamon=True, bevel=.45)
        p.path(rect_d(-8, 82, 16, 10, 2), GOLD, width=2)
        p.path(oval_d(0, 95, 15, 4.5), IRON, width=2.2)


@A("guandao", "Guandao", "items/weapons/guandao", "-", "Chinese glaive: a heavy, broad single-edged blade continuing the shaft, widening to a swept-back point, a notch and spike on the spine, a brass dragon-mouth collar and red tassel, on a red shaft")
def guandao(p):
    with lying(p, 324, ang=44, cx=124, cy=130, k=.86):
        haft(p, 148, 318, 11, "#a3302a")
        butt_spike(p, 314, 11, 10, BRASS)
        g = blade_geo(136, 52, [(0, -.45, .45), (.22, .62, .42), (.55, .5, .32), (1, .3, .3)], bend=.1, tip=.45)
        d = blade(p, g, "single", bevel=.33)
        a, b = g.at(.56, g.widths(.56)[1] - 1), g.at(.64, g.widths(.64)[1] - 1)
        p.path(smooth([a, (*g.at(.66, g.widths(.66)[1] + 13), 0), b], t=.5), STEEL_M, width=2)
        p.path(poly([g.at(.44, g.widths(.44)[1] + 1), g.at(.47, g.widths(.47)[1] - 7), g.at(.5, g.widths(.5)[1] + 1)]), "#3a3f45", line=False)
        dc = smooth([(-13, 132, 0), (13, 132, 0), (16, 142), (10, 154, 0), (-10, 154, 0), (-16, 142)])
        p.path(dc, BRASS)
        p.stroke("M-12,139 q6,-4 12,0 t12,0 M-10,147 q5,-4 10,0 t10,0", shade(BRASS, -.4), 1.4)
        p.circle(-8, 138, 2, "#2a2422", line=False)
        tassel(p, -7, 152, 34, RED, w=14)


@A("trident", "Trident", "items/tools/trident", "-", "a three-pronged barbed spear standing upright on its butt")
def trident(p):
    with upright(p, 220, base_w=26, plinth=False):
        haft(p, 66, 216, 8, WOOD)
        P = STEEL_M
        prongs = [capsule_d((x0, 58), (x1, 4), 6, 4) for x0, x1 in ((-20, -24), (0, 0), (20, 24))]
        bar = smooth([(-24, 64, 0), (-22, 52), (0, 50), (22, 52), (24, 64, 0), (0, 58)], t=.8)
        barbs = [poly([(x - s * 1, 18), (x - s * 9, 30, 0), (x - s * 1, 24)]) for x, s in ((-24, 1), (24, -1), (-2, 1), (2, -1))]
        union(p, prongs + [bar] + barbs, P, width=1.5)
        for x0, x1 in ((-20, -24), (0, 0), (20, 24)):
            p.path(poly([(x1 - 2, 0), (x1 + 2, 0), (x1 + 4, 12), (x1 - 4, 12)]), P, width=1.8)
            p.stroke("M%s,10 L%s,52" % (f(x1 - 1), f(x0 - 1)), STEEL_L, 1.4, .8)
        socket(p, 58, 78, 8, 11)


# ---- axes, maces, clubs ----------------------------------------------------------------------------------------------
def axe_head(p, d, box, fill=STEEL_M, edge=None):
    forged(p, d, box, fill, seed=5, marks=4)
    if edge:
        with p.clip(d):
            p.path(edge, STEEL_L, line=False)
        p.path(d, "none", line=outline(fill))


@A("battle-axe", "Battle axe", "items/weapons/battle-axe", "axe", "a long-hafted battle axe with a broad crescent blade")
def battle_axe(p):
    with lying(p, 300, ang=40, cx=114, cy=130, k=.9):
        haft(p, 4, 296, 11, OAK)
        p.path(rect_d(-7, 280, 14, 16, (2, 2, 6, 6)), IRON, width=2)
        d = smooth([(4, 18, 0), (16, 22), (38, 0, 0), (48, 26), (52, 50), (48, 74), (38, 102, 0), (16, 80), (4, 84, 0)], t=.8)
        e = smooth([(38, 0), (54, 26), (58, 50), (54, 74), (38, 102), (42, 74), (44, 50), (42, 26)])
        axe_head(p, d, (0, 0, 54, 104), edge=e)
        p.path(rect_d(-8, 14, 16, 76, 3), IRON)
        rivets(p, [(0, 26), (0, 78)], 1.8, IRON_L)


@A("bearded-axe", "Bearded axe", "items/weapons/bearded-axe", "axe", "a Viking axe whose blade hooks down below the eye into a long 'beard'")
def bearded_axe(p):
    with lying(p, 262, ang=40):
        haft(p, 2, 256, 11, WOOD_L)
        d = smooth([(4, 10, 0), (36, 6, 0), (42, 26), (40, 52), (32, 84, 0), (24, 62), (14, 38), (4, 34, 0)], t=.8)
        e = smooth([(36, 6), (48, 26), (46, 54), (32, 84), (34, 56), (34, 28)])
        axe_head(p, d, (0, 0, 46, 86), edge=e)
        p.path(smooth([(-9, 4, 0), (6, 4, 0), (6, 38, 0), (-9, 38, 0), (-11, 21)]), IRON)


@A("tomahawk", "Tomahawk", "-", "axe", "a small throwing axe with a straight wooden haft, a leather wrap and hanging thongs")
def tomahawk(p):
    with lying(p, 214, ang=36, cx=124):
        haft(p, 0, 210, 10, WOOD_L)
        d = smooth([(4, 6, 0), (24, 4), (34, 0, 0), (38, 18), (34, 36, 0), (24, 30), (4, 26, 0)], t=.8)
        e = smooth([(34, 0), (42, 18), (34, 36), (36, 18)])
        axe_head(p, d, (0, 0, 40, 38), edge=e)
        p.path(smooth([(-6, 4, 0), (4, 4, 0), (4, 28, 0), (-6, 28, 0), (-12, 22, 0), (-12, 10, 0)]), IRON)
        p.path(smooth([(-12, 9, 0), (-24, 6, 0), (-26, 12), (-24, 26, 0), (-12, 23, 0)], t=.6), IRON_L, width=2.2)
        p.path(oval_d(-25, 16, 2.5, 7), "#2a2422", line=False)
        wr = rect_d(-6, 140, 12, 44, 2)
        p.path(wr, LEATHER)
        hatch(p, wr, [(-8, 142 + i * 6, 8, 146 + i * 6) for i in range(8)], shade(LEATHER, -.4), 1.2)


@A("mace", "Mace", "items/weapons/flanged-mace", "-", "a knight's mace: an iron head of radiating flanges on an iron haft with a leather grip")
def mace(p):
    with lying(p, 236, ang=40):
        p.path(rect_d(-5, 40, 10, 150, 3), IRON_L)
        band(p, rect_d(-5, 40, 10, 150, 3), -3, -1, WHITE, .5)
        grip(p, 150, 212, 12, LEATHER_D, "leather", n=4)
        pommel(p, 212, 9, "disc", IRON_L)
        F = STEEL_M
        for s in (-1, 1):   # side flanges, then the front one
            p.path(smooth([(0, 2), (s * 12, 4), (s * 26, 22, 0), (s * 22, 40), (s * 9, 56, 0), (0, 52)], t=.6), shade(F, -.12 if s > 0 else .1))
        for s in (-1, 1):
            p.path(smooth([(0, 0), (s * 7, 4), (s * 14, 22, 0), (s * 12, 40), (s * 5, 56, 0), (0, 52)], t=.6), shade(F, .15 if s < 0 else -.05), width=2.2)
        p.path(rect_d(-7, 52, 14, 10, 3), IRON, width=2)
        p.circle(0, -2, 5, F, width=2)


@A("morning-star", "Morning star", "items/weapons/morning-star", "-", "a spiked iron ball fixed on a wooden shaft")
def morning_star(p):
    with lying(p, 236, ang=38):
        haft(p, 40, 232, 13, WOOD)
        p.path(rect_d(-9, 50, 18, 10, 2), IRON, width=2)
        p.path(rect_d(-9, 200, 18, 8, 2), IRON, width=2)
        cx, cy, r = 0, 26, 24
        sp = ""
        for i in range(12):
            a = math.radians(i * 30 + 15)
            if 70 < (i * 30 + 15) % 360 < 110: continue
            c, s = math.cos(a), math.sin(a)
            sp += poly([(cx + (r - 2) * c - 5 * s, cy + (r - 2) * s + 5 * c), (cx + (r + 14) * c, cy + (r + 14) * s), (cx + (r - 2) * c + 5 * s, cy + (r - 2) * s - 5 * c)]) + " "
        p.path(sp, STEEL_M, width=2)
        p.circle(cx, cy, r, IRON)
        p.path(oval_d(cx - 8, cy - 9, 7, 5, -35), WHITE, line=False, opacity=.35)
        sp2 = ""
        for x, y in ((-6, 22), (8, 32), (4, 12), (-10, 36)):
            sp2 += poly([(x - 4, y + 3), (x, y - 5), (x + 4, y + 3)]) + " "
        p.path(sp2, STEEL, width=1.6)


@A("war-hammer", "War hammer", "items/weapons/war-hammer", "hammer", "a late-medieval war hammer: a toothed hammer face, a curved back beak, a top spike and long langets")
def war_hammer(p):
    with lying(p, 280, ang=40):
        haft(p, 30, 276, 10, WOOD_D)
        grip(p, 210, 262, 12, LEATHER, "leather", n=3)
        p.path(rect_d(-7, 262, 14, 14, (2, 2, 6, 6)), IRON, width=2)
        g = blade_geo(34, 10, [(0, 0, 0), (.4, .5, .5), (1, .4, .4)])
        blade(p, g, edge_line=False)
        hd = smooth([(-6, 34, 0), (-20, 32, 0), (-24, 28, 0), (-34, 28, 0), (-34, 52, 0), (-24, 52, 0), (-20, 48, 0), (-6, 46, 0)])
        p.path(hd, STEEL_M)
        p.stroke("M-34,34 h4 M-34,40 h4 M-34,46 h4", STEEL_D, 1.6)
        bk = smooth([(6, 32, 0), (22, 34), (36, 46), (42, 64, 0), (30, 52), (18, 48), (6, 48, 0)], t=.8)
        p.path(bk, STEEL_M)
        band(p, bk, 0, 60, WHITE, 0)
        p.path(rect_d(-7, 28, 14, 24, 3), IRON)
        p.stroke("M-3.5,52 V120 M3.5,52 V120", IRON, 2.6)


@A("club", "Club", "items/weapons/club", "club", "a heavy knobbed wooden club tapering to a grip")
def club(p):
    with lying(p, 232, ang=38):
        d = smooth([(0, 0), (16, 4), (26, 22), (28, 50), (22, 90), (14, 130), (9, 190), (10, 222), (0, 230), (-10, 222), (-9, 190), (-14, 130),
                    (-22, 90), (-28, 50), (-26, 22), (-16, 4)])
        p.path(d, WOOD)
        with p.clip(d):
            p.path(smooth([(6, -6), (40, 10), (40, 240), (4, 240), (6, 130), (12, 60)]), shade(WOOD, -.18), line=False)
            p.stroke("M-10,30 C-14,70 -6,120 -4,200 M8,40 C8,90 4,140 3,200", shade(WOOD, -.35), 1.4, .6)
            p.path(smooth([(-16, 14), (-10, 10), (-14, 80), (-10, 160), (-14, 160), (-20, 80)]), shade(WOOD, .3), line=False, opacity=.7)
        p.path(d, "none", line=outline(WOOD))
        for x, y, r in ((-24, 30, 6), (22, 48, 6), (-20, 72, 5), (-2, 4, 6), (14, 20, 5), (20, 90, 5)):
            p.circle(x, y, r, shade(WOOD, -.08), width=2)
            p.circle(x - r * .3, y - r * .3, r * .35, shade(WOOD, .35), line=False)
        p.path(rect_d(-11, 176, 22, 30, 3), LEATHER_D, width=2)


@A("macuahuitl", "Macuahuitl", "-", "club", "Aztec wooden club-sword: a flat paddle edged on both sides with set obsidian blades")
def macuahuitl(p):
    with lying(p, 248, ang=40):
        OB = "#2a2834"
        for s in (-1, 1):
            d = ""
            for i in range(8):
                y = 12 + i * 20
                d += poly([(s * 18, y), (s * 31, y + 4), (s * 32, y + 14), (s * 18, y + 18)]) + " "
            p.path(d, OB, width=1.8)
            p.path(" ".join(poly([(s * 22, 14 + i * 20), (s * 28, 17 + i * 20), (s * 28, 20 + i * 20), (s * 22, 20 + i * 20)]) for i in range(8)), "#8f8ba6", line=False, opacity=.7)
        pd = smooth([(-20, 6), (0, 0), (20, 6), (22, 180, 0), (8, 186), (8, 238), (0, 246), (-8, 238), (-8, 186), (-22, 180, 0)], t=.6)
        p.path(pd, WOOD_L)
        with p.clip(pd):
            p.path(rect_d(4, 0, 30, 250), shade(WOOD_L, -.15), line=False)
            p.stroke("M-10,20 V170 M10,24 V176 M0,190 V236", shade(WOOD_L, -.32), 1.2, .6)
        p.path(rect_d(-9, 196, 18, 34, 3), RED, width=2)
        hatch(p, rect_d(-9, 196, 18, 34, 3), [(-10, 198 + i * 5, 10, 201 + i * 5) for i in range(7)], shade(RED, -.4), 1.1)


# ---- bows and missiles -----------------------------------------------------------------------------------------------
STRING = "#ece4cf"


def bow_limb(p, pts, widths, fill, bone=False):
    d = ribbon_d(pts, widths, n=4)
    with body(p, d, fill):
        p.stroke(smooth([(x - 2, y) for x, y in pts], closed=False), shade(fill, .35), 2, .8)
        if bone: p.stroke(smooth([(x + 3, y) for x, y in pts[1:]], closed=False), BONE, 3, .9)
    return d


@A("bow", "Longbow", "items/weapons/longbow", "bow", "a tall plain yew longbow standing braced, string straight, a leather grip in the middle")
def bow(p):
    p.shadow(128, 70, opacity=.14)
    p.raw('<g transform="translate(8,0)">')
    p.stroke("M106,14 L106,224", outline(STRING), 3.6); p.stroke("M106,14 L106,224", STRING, 1.6)
    pts = [(106, 12), (128, 50), (140, 90), (143, 119), (140, 148), (128, 188), (106, 226)]
    bow_limb(p, pts, [3, 8, 11, 13, 11, 8, 3], "#c98a44")
    p.path(rect_d(135, 106, 15, 28, 4), LEATHER, width=2.2)
    hatch(p, rect_d(135, 106, 15, 28, 4), [(134, 110 + i * 5, 152, 108 + i * 5) for i in range(5)], shade(LEATHER, -.4), 1.1)
    for y in (12, 226):
        p.circle(106, y, 4, BONE, width=1.8)
    p.raw("</g>")


@A("recurve-bow", "Recurve bow", "items/weapons/recurve-bow", "bow", "a short composite bow whose tips curve away from the archer, a bound grip, the string resting on the recurves")
def recurve_bow(p):
    p.shadow(128, 80, opacity=.14)
    sd = "M119,16 Q107,22 106,40 V196 Q107,214 119,220"
    p.stroke(sd, outline(STRING), 3.6); p.stroke(sd, STRING, 1.6)
    up = [(122, 16), (108, 28), (110, 52), (126, 80), (138, 104), (140, 118)]
    for pts in (up, [(x, 236 - y) for x, y in up]):
        bow_limb(p, pts, [4, 7, 10, 12, 13, 14], "#7a3e26", bone=True)
    gd = rect_d(132, 100, 17, 36, 6)
    p.path(gd, "#e0c890", width=2.4)
    hatch(p, gd, [(130, 104 + i * 5, 152, 102 + i * 5) for i in range(7)], shade("#e0c890", -.4), 1.1)
    for y in (16, 220):
        p.path(rect_d(116, y - 4, 10, 8, 3), BONE, width=1.6)


def fletch(p, x, y0, y1, col, w=9):
    for s, c in ((-1, col), (1, shade(col, -.15))):
        p.path(smooth([(x, y0, 0), (x + s * w * .5, y0 + 6), (x + s * w, y1 - 4, 0), (x + s * w * .8, y1), (x, y1 - 2, 0)], t=.6), c, width=2)


@A("arrow", "Arrow", "items/weapons/arrow", "arrow", "a fletched wooden arrow shown upright: a steel broadhead, binding, three feathers, a nock")
def arrow(p):
    p.shadow(128, 30, opacity=.14)
    with p.group("translate(128,0)"):
        haft(p, 38, 222, 6, WOOD_L, grain=False)
    fletch(p, 128, 172, 214, RED, w=10)
    p.path(rect_d(124, 214, 8, 10, 2), LACQUER, width=1.8)
    p.rect(125, 168, 6, 5, "#d8cdb5", r=1, width=1.4)
    p.rect(125, 212, 6, 4, "#d8cdb5", r=1, width=1.4)
    with p.group("translate(128,10)"):
        g = blade_geo(36, 22, [(0, 0, 0), (.85, .5, .5, "e"), (.86, .12, .12), (1, .12, .12)])
        g.keys[1] = (.85, .5, .5, "e")
        blade(p, g, edge_line=False)
        p.path(rect_d(-3.5, 32, 7, 10, 2), IRON, width=1.8)
    p.stroke("M128,186 V208", "#fff", 1.2, .9)


@A("quiver", "Quiver", "-", "quiver", "a leather quiver holding fletched arrows, with a carrying strap")
def quiver(p):
    p.shadow(128, 90, opacity=.15)
    with p.group("rotate(12 128 140)"):
        cols = [RED, "#f2ede2", RED, "#2f5fa8", "#f2ede2"]
        for i, (x, c) in enumerate(zip((104, 116, 128, 140, 152), cols)):
            y = 22 + (i % 2) * 10
            p.stroke("M%s,%s V80" % (f(x), f(y + 30)), outline(WOOD_L), 6); p.stroke("M%s,%s V80" % (f(x), f(y + 30)), WOOD_L, 3)
            fletch(p, x, y, y + 34, c, w=6)
            p.rect(x - 2.5, y - 6, 5, 7, LACQUER, r=1.5, width=1.4)
        q = smooth([(92, 60, 0), (164, 60, 0), (160, 200), (150, 228, 0), (106, 228, 0), (96, 200)], t=.6)
        p.path(q, LEATHER)
        with p.clip(q):
            p.path(rect_d(136, 50, 40, 190), shade(LEATHER, -.2), line=False)
            p.path(rect_d(102, 50, 8, 190), shade(LEATHER, .3), line=False, opacity=.7)
            dashed(p, "M96,96 H164 M96,196 H164", shade(LEATHER, .4), 1.4, "3 3")
            p.path(rect_d(80, 100, 100, 14), LEATHER_D, line=outline(LEATHER_D), width=2)
        p.path(q, "none", line=outline(LEATHER))
        p.path(rect_d(90, 56, 76, 12, 4), LEATHER_D)
        p.tube("M94,108 C60,120 52,170 70,212 C80,232 98,226 106,212", LEATHER_D, 5, width=1.6)


@A("crossbow", "Crossbow", "items/weapons/crossbow", "crossbow", "a medieval crossbow lying on its back, seen from above: wooden tiller, steel prod with its string, the foot stirrup")
def crossbow(p):
    tool_shadow(p, 128, 210, op=.1)
    with p.group("rotate(-28 128 128) translate(128,132) scale(.86) translate(-128,-132)"):
        # the stock (tiller), wide at the butt
        sd = smooth([(120, 40, 0), (136, 40, 0), (138, 150), (146, 200), (148, 236, 0), (108, 236, 0), (110, 200), (118, 150)], t=.7)
        p.path(sd, WOOD)
        with p.clip(sd):
            p.path(rect_d(130, 30, 30, 220), shade(WOOD, -.18), line=False)
            p.stroke("M124,60 V140 M120,170 C118,200 116,220 116,236", shade(WOOD, -.35), 1.2, .6)
        p.path(sd, "none", line=outline(WOOD))
        p.path(rect_d(126, 44, 4, 92, 2), shade(WOOD, -.45), line=False)
        # the steel prod, its string drawn across behind the nut
        prod = [(16, 92), (46, 72), (86, 62), (128, 60), (170, 62), (210, 72), (240, 92)]
        p.stroke("M18,94 L128,124 L238,94", outline(STRING), 3.4); p.stroke("M18,94 L128,124 L238,94", STRING, 1.6)
        d = ribbon_d(prod, [4, 6, 8, 9, 8, 6, 4])
        p.path(d, STEEL_M)
        with p.clip(d):
            p.stroke(smooth([(x, y - 2) for x, y in prod], closed=False), STEEL_L, 2.4, .9)
        p.path(d, "none", line=outline(STEEL_M))
        p.path(rect_d(116, 52, 24, 20, 3), IRON)
        p.tube("M118,52 C112,24 144,24 138,52", IRON_L, 4.5, width=1.6)
        p.circle(128, 124, 7, BONE, width=2)
        p.path(rect_d(126, 117, 4, 6, 1), shade(BONE, -.4), line=False)
        rivets(p, [(128, 148), (128, 162)], 2.2, STEEL)


@A("sling", "Sling", "-", "-", "a shepherd's cord sling lying open: a woven leather pouch holding a stone, a finger loop and a release knot")
def sling(p):
    tool_shadow(p, 128, 210, op=.1)
    CORD = "#c7a571"
    for d in ("M118,150 C90,120 60,100 36,96", "M140,152 C170,130 196,96 212,70"):
        p.tube(d, CORD, 3.6, width=1.4)
        dashed(p, d, shade(CORD, -.35), 1.2, "2 3")
    p.circle(30, 98, 8, "none", line=outline(CORD), width=6.5)
    p.circle(30, 98, 8, "none", line=CORD, width=3.6)
    p.circle(214, 66, 6, CORD)
    po = smooth([(112, 146, 0), (130, 138), (148, 148, 0), (148, 166), (130, 178), (112, 166)], t=.9)
    p.path(po, LEATHER)
    p.circle(130, 156, 13, "#9a958c")
    p.path(oval_d(125, 151, 5, 3.5, -30), WHITE, line=False, opacity=.5)
    with p.clip(po):
        p.path(smooth([(110, 160), (130, 168), (150, 160), (150, 180), (110, 180)]), LEATHER, line=False)
        p.stroke("M112,162 C124,172 138,172 150,162", outline(LEATHER), 2.4)


@A("slingshot", "Slingshot", "-", "-", "a wooden Y-fork catapult with a rubber band and leather pouch hanging slack")
def slingshot(p):
    p.shadow(128, 60, opacity=.15)
    Y = "#b97b45"
    union(p, [capsule_d((128, 222), (128, 128), 20, 18), capsule_d((128, 136), (84, 44), 17, 13), capsule_d((128, 136), (172, 44), 17, 13)], Y, width=1.6)
    with p.clip(capsule_d((128, 222), (128, 128), 20, 18) + " " + capsule_d((128, 136), (84, 44), 17, 13) + " " + capsule_d((128, 136), (172, 44), 17, 13)):
        p.stroke("M134,220 V140 L176,50 M126,140 L84,50", shade(Y, -.2), 6, .9)
        p.stroke("M122,212 V150 L90,58", shade(Y, .35), 2.4, .8)
    p.path(rect_d(116, 168, 24, 40, 6), LEATHER_D, width=2)
    hatch(p, rect_d(116, 168, 24, 40, 6), [(114, 172 + i * 6, 142, 168 + i * 6) for i in range(7)], shade(LEATHER_D, -.4), 1.2)
    RB = "#c8513a"
    p.tube("M86,52 C96,96 108,128 116,150", RB, 5, width=1.4)
    p.tube("M170,52 C160,96 148,128 140,150", RB, 5, width=1.4)
    p.path(smooth([(112, 144), (128, 150), (144, 144), (146, 158), (128, 166), (110, 158)]), LEATHER)
    for x in (86, 170):
        p.path(rect_d(x - 9, 44, 18, 9, 3), shade(RB, -.25), width=1.6)


# ---- guns ----------------------------------------------------------------------------------------------------------




def long_gun(p, L, bx, se, flare=0, brass=False, bands=(), pipes=(), lock_s=1.2, W="#8a5532"):
    """a muzzle-loader drawn muzzle to +x along y = 0: the butt (comb, toe, brass butt plate) at x = 0, the wrist, the
    fore-end to x = se under the barrel (bx..L), the flintlock on the wrist behind the breech, trigger guard, ramrod pipes"""
    sd = smooth([(0, -7, 0), (24, -4), (56, 0), (84, 2), (se, 3, 0), (se + 2, 10, 0), (100, 12), (86, 13), (66, 14), (40, 22), (0, 38, 0)], t=.6)
    with body(p, sd, W):
        p.path(smooth([(0, 14), (40, 10), (90, 8), (se + 4, 7), (se + 4, 20), (0, 50)], t=0), shade(W, -.2), line=False)
        p.stroke("M6,-2 C30,0 50,2 70,4", shade(W, .3), 1.6, .7)
    p.path(smooth([(0, -7, 0), (5, -7, 0), (9, 36, 0), (5, 40, 0), (0, 38, 0)]), BRASS, width=1.8)
    p.stroke("M100,8 H%s" % f(L - 6), outline(WOOD_L), 3.6); p.stroke("M100,8 H%s" % f(L - 6), WOOD_L, 1.8)
    for x in pipes:
        p.path(rect_d(x, 5, 6, 6, 1.5), BRASS, width=1.3)
    BR = BRASS if brass else STEEL_D
    bd = smooth([(bx, -4, 0), (L - 36, -4), (L - 10, -4.5 - flare * .4), (L, -4 - flare, 0), (L, 5 + flare, 0), (L - 10, 5 + flare * .4), (L - 36, 4), (bx, 4, 0)], t=.6)
    with body(p, bd, BR, width=2.4):
        p.path(rect_d(bx, -6 - flare, L, 3.2 + flare * .4), WHITE, line=False, opacity=.45)
    for x in bands:
        p.path(rect_d(x, -5, 5, 16, 1.5), BRASS, width=1.5)
    trigger_guard(p, 70, 96, 12)
    flintlock(p, bx - 2, 9, lock_s)


@A("musket", "Musket", "items/weapons/musket", "gun", "an 18th-century flintlock musket shown lying at a slant, muzzle up: walnut full stock with comb and brass butt plate, a big flintlock (cock, flint, frizzen over the pan), trigger guard, barrel bands, ramrod in its pipes")
def musket(p):
    tool_shadow(p, 128, 200, op=.1)
    with p.group("translate(138,128) rotate(-45) scale(1.08) translate(-118,-8)"):
        long_gun(p, 236, 82, 220, bands=(136, 178, 214), pipes=(120, 160, 198), lock_s=.95)


@A("flintlock-pistol", "Flintlock pistol", "items/weapons/pistol", "pistol", "an 18th-century flintlock pistol stood muzzle up: the lock on the side of the wrist behind the breech (cock behind, frizzen over the pan), a curved walnut butt with a bulbous brass cap, brass trigger guard")
def flintlock_pistol(p):
    p.shadow(118, 90, opacity=.15)
    with p.group("translate(100,184) rotate(-62) scale(1.3)"):
        W = "#8a5532"
        sd = smooth([(30, -3, 0), (100, -2), (104, 5, 0), (40, 8), (22, 18), (4, 46), (-4, 52, 0), (-14, 44), (6, 14), (12, -1, 0)], t=.6)
        with body(p, sd, W):
            p.path(smooth([(40, 8), (22, 18), (4, 48), (-6, 54), (-12, 62), (60, 62), (60, 4)]), shade(W, -.2), line=False)
        bd = smooth([(34, -4, 0), (128, -3.5), (132, -4, 0), (132, 5, 0), (34, 5, 0)], t=.6)
        with body(p, bd, STEEL_D, width=2.2):
            p.path(rect_d(30, -6, 110, 3.4), WHITE, line=False, opacity=.45)
        p.path(rect_d(124, -5, 6, 11, 1.5), BRASS, width=1.4)
        p.path(oval_d(-10, 50, 10, 8, 30), BRASS, width=2)
        p.path(oval_d(-13, 48, 3.5, 2.5, 30), WHITE, line=False, opacity=.6)
        trigger_guard(p, 26, 46, 8, 10)
        flintlock(p, 34, 7, .68)


@A("blunderbuss", "Blunderbuss", "-", "gun", "a short brass-barrelled flintlock with a flared bell muzzle, standing upright on its butt")
def blunderbuss(p):
    p.shadow(128, 56, opacity=.16)
    with p.group("translate(106,214) rotate(-72) scale(1.3)"):
        long_gun(p, 154, 66, 122, flare=11, brass=True, bands=(108,), pipes=(), lock_s=.85)


@A("powder-horn", "Powder horn", "-", "gunpowder", "a cow-horn gunpowder flask: a wooden plug at the wide end, a stoppered spout, a carrying cord")
def powder_horn(p):
    p.shadow(128, 190, opacity=.13, y=GROUND - 40)
    pts = [(44, 130), (80, 112), (124, 106), (164, 116), (196, 136), (220, 150)]
    d = ribbon_d(pts, [56, 50, 40, 28, 18, 12])
    H = "#e5d4a8"
    p.tube("M52,104 C80,40 200,50 222,146", "#7a4a2a", 3, width=1.4)
    p.path(d, H)
    with p.clip(d):
        p.path(ribbon_d([(x, y + 12) for x, y in pts], [40, 32, 26, 18, 12, 8]), shade(H, -.15), line=False)
        p.stroke(smooth([(x, y - 10) for x, y in pts[:-1]], closed=False), WHITE, 3, .5)
        p.stroke("M70,90 C68,110 68,130 72,150 M180,124 C178,130 178,140 180,150", shade(H, -.45), 1.4, .8)
        p.stroke("M120,96 C114,104 116,114 122,118 C128,122 128,112 136,112", shade(H, -.45), 1.4, .7)
    p.path(d, "none", line=outline(H))
    p.path(oval_d(42, 130, 10, 28), WOOD, width=2.4)
    p.path(oval_d(38, 130, 6, 22), WOOD_D, width=2)
    rivets(p, [(48, 108), (50, 130), (48, 152)], 1.8, BRASS)
    p.path(rect_d(214, 142, 12, 16, 3, ), BRASS, width=2, ) if False else None
    p.path(smooth([(214, 144, 0), (226, 148, 0), (228, 158, 0), (216, 156, 0)]), BRASS, width=2)
    p.path(rect_d(224, 146, 12, 12, 4), WOOD_D, width=2)


# ---- siege engines -------------------------------------------------------------------------------------------------
TIMBER, TIMBER_D = "#b58350", "#8a5d32"


def beam(p, a, b, w, fill=TIMBER):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    d = poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    p.path(d, fill, width=2.2)
    p.stroke("M%s,%s L%s,%s" % (f(x0 - nx * .5), f(y0 - ny * .5), f(x1 - nx * .5), f(y1 - ny * .5)), shade(fill, .3), 1.4, .7)
    return d


@A("cannon", "Cannon", "items/components/cannon", "cannon", "a bronze muzzle-loading cannon on a wooden field carriage with spoked wheels, side view facing right")
def cannon(p):
    p.shadow(130, 210, opacity=.16)
    # the trail to the ground
    tr = smooth([(18, 220, 0), (30, 214, 0), (120, 160, 0), (150, 162, 0), (150, 180, 0), (34, 230, 0), (16, 230, 0)])
    p.path(tr, TIMBER_D)
    with p.clip(tr):
        p.stroke("M24,218 L134,162", shade(TIMBER_D, .3), 2, .8)
    p.path(rect_d(60, 186, 10, 12, 2), IRON, width=1.8)
    # the barrel: breech with its cascabel knob at the left, rings, muzzle swell at the right
    B = BRONZE
    bd = smooth([(64, 138), (70, 126), (90, 122, 0), (210, 132, 0), (216, 129, 0), (226, 130, 0), (228, 146, 0), (216, 147, 0), (210, 144, 0), (90, 158, 0), (70, 154)], t=.6)
    p.circle(58, 140, 7, B, width=2.2)
    p.path(bd, B)
    with p.clip(bd):
        p.path(poly([(60, 120), (230, 126), (230, 133), (60, 130)]), BRONZE_L, line=False)
        p.path(poly([(60, 150), (230, 142), (230, 160), (60, 170)]), shade(B, -.18), line=False)
        p.stroke("M96,120 V160 M104,120 V160 M150,120 V160 M206,120 V160", outline(B), 2)
    p.path(bd, "none", line=outline(B))
    p.circle(130, 141, 6, shade(B, -.15), width=2)
    wheel(p, 128, 180, 46, kind="wood", tyre=IRON, rim=TIMBER, spokes=12)


@A("trebuchet", "Trebuchet", "items/siege/trebuchet", "-", "a counterweight trebuchet at rest, side view: the timber frame, the long throwing arm with its sling, the weight box hanging")
def trebuchet(p):
    p.shadow(128, 230, opacity=.15)
    beam(p, (14, 222), (242, 222), 12, TIMBER_D)
    for x in (20, 236): p.rect(x - 8, 214, 16, 14, TIMBER_D, r=2, width=2)
    beam(p, (74, 222), (128, 92), 10)
    beam(p, (182, 222), (128, 92), 10)
    beam(p, (40, 222), (114, 110), 7, TIMBER_D)
    beam(p, (100, 172), (156, 172), 8)
    # the arm: the long end up and away to the left, the short end over the weight box
    beam(p, (40, 28), (168, 122), 9, "#c89560")
    p.circle(128, 92, 7, IRON, width=2)
    p.stroke("M168,122 L160,150 M168,122 L184,150", "#5a4a3a", 2.2)
    wb = p.box(142, 150, 44, 44, 12, 8, TIMBER_D)
    with p.clip(wb[0]):
        p.stroke("M142,165 H186 M142,180 H186", shade(TIMBER_D, -.35), 1.6)
    # the sling hanging from the tip with its pouch
    p.stroke("M40,28 C34,60 30,90 34,118 M44,32 C46,64 44,96 38,120", "#5a4a3a", 1.8)
    p.path(smooth([(28, 116), (44, 116), (42, 130), (30, 130)]), LEATHER, width=2)


@A("catapult", "Catapult", "items/siege/onager", "-", "a Roman torsion catapult (onager), side view: the low frame, the twisted rope skein, the upright arm with its sling against the padded crossbeam")
def catapult(p):
    p.shadow(128, 220, opacity=.15)
    beam(p, (24, 204), (232, 204), 14, TIMBER_D)
    for x in (54, 196):
        p.circle(x, 214, 16, TIMBER, width=2.4)
        p.circle(x, 214, 5, IRON, width=1.8)
    # the A frame with its padded stop beam
    beam(p, (150, 200), (170, 100), 9)
    beam(p, (210, 200), (170, 100), 9)
    p.rect(154, 92, 34, 16, "#a8683a", r=6)
    p.stroke("M160,95 V105 M168,95 V105 M176,95 V105", shade("#a8683a", -.35), 1.4)
    # the arm, from the skein up to the stop, its sling hanging
    beam(p, (82, 192), (158, 70), 10, "#c89560")
    p.stroke("M158,70 C150,94 146,116 148,140 M162,74 C164,98 158,120 152,140", "#5a4a3a", 1.8)
    p.path(oval_d(150, 142, 8, 6), LEATHER, width=2)
    p.circle(82, 192, 16, "#c7a571")
    p.stroke("M70,184 C78,190 86,190 94,184 M68,194 C78,200 86,200 96,194", shade("#c7a571", -.4), 1.6)
    p.circle(82, 192, 5, IRON, width=1.8)


@A("ballista", "Ballista", "items/siege/ballista", "-", "a Roman ballista, side view: the torsion frame with its two twisted rope skeins, straight rigid arms, the string to the slider, the bolt in the trough and the windlass at the rear, on a column-and-tripod mount")
def ballista(p):
    p.shadow(128, 200, opacity=.15)
    ROPE = "#d8bf8e"
    beam(p, (128, 196), (70, 228), 9, TIMBER_D)
    beam(p, (128, 196), (186, 228), 9, TIMBER_D)
    beam(p, (128, 132), (128, 228), 12)
    p.rect(108, 128, 40, 12, TIMBER_D, r=2)
    with p.group("rotate(-6 128 120)"):
        # the far arm and the far skein (behind the frame)
        p.path(ribbon_d([(196, 104), (164, 86), (132, 66)], [9, 7.5, 6]), shade(TIMBER_D, -.15))
        p.rect(194, 70, 16, 82, shade(ROPE, -.25), r=6)
        # the stock with its trough and the slider
        p.rect(30, 112, 188, 15, TIMBER, r=2)
        p.stroke("M36,116 H214", shade(TIMBER, -.35), 2.4)
        # the frame (capitulum): top and bottom beams, the near skein between iron washers
        p.rect(170, 66, 46, 10, TIMBER_D, r=2)
        p.rect(170, 146, 46, 10, TIMBER_D, r=2)
        p.rect(206, 70, 8, 82, TIMBER_D, r=2)
        sk = rect_d(176, 72, 18, 78, 7)
        with body(p, sk, ROPE):
            p.stroke("".join("M174,%s L196,%s" % (f(y), f(y - 9)) for y in range(80, 160, 7)), shade(ROPE, -.35), 1.6)
            p.path(rect_d(188, 70, 8, 82), "#000", line=False, opacity=.12)
        for y in (64, 150):
            p.rect(173, y, 24, 7, IRON, r=2, width=2)
        # the near arm, straight and rigid, angling back towards us
        p.path(ribbon_d([(186, 120), (156, 136), (124, 152)], [10, 8, 6.5]), TIMBER_D)
        p.circle(124, 152, 3.4, IRON, width=1.4)
        p.circle(132, 66, 3, IRON, width=1.4)
        # the string from both arm tips to the claw on the slider
        st = "M124,152 L72,114 L132,66"
        p.stroke(st, outline(STRING), 3.4); p.stroke(st, STRING, 1.6)
        p.path(rect_d(62, 106, 22, 10, 2), IRON, width=2)
        p.path(poly([(80, 106), (86, 100), (88, 106)]), IRON, width=1.4)
        # a bolt in the trough
        p.stroke("M86,110 H206", outline(WOOD_L), 5); p.stroke("M86,110 H206", WOOD_L, 3)
        p.path(poly([(206, 106), (222, 110), (206, 114)]), IRON, width=1.6)
        p.path(smooth([(88, 110, 0), (98, 103), (108, 103, 0), (100, 110, 0)], t=.5), CLOTH, width=1.4)
        # the windlass at the rear: a drum across the stock with two cross handles, its rope to the slider
        p.stroke("M50,120 L62,112", "#5a4a3a", 2)
        p.circle(46, 122, 10, TIMBER_D, width=2.2)
        for a in (45, 135):
            c, s_ = math.cos(math.radians(a)) * 20, math.sin(math.radians(a)) * 20
            p.tube("M%s,%s L%s,%s" % (f(46 - c), f(122 - s_), f(46 + c), f(122 + s_)), TIMBER, 4.5, width=1.6)
        p.circle(46, 122, 4, IRON, width=1.6)


@A("battering-ram", "Battering ram", "items/siege/battering-ram", "battering ram", "a siege ram: a roofed timber shed on wheels, the iron-capped log slung inside on chains, side view facing right")
def battering_ram(p):
    p.shadow(128, 230, opacity=.16)
    # the frame and the hide-covered roof
    for x in (40, 128, 216):
        beam(p, (x, 196), (x, 98), 9, TIMBER_D)
    beam(p, (28, 196), (228, 196), 12, TIMBER_D)
    beam(p, (30, 98), (226, 98), 8, TIMBER_D)
    for x in (70, 170):
        p.stroke("M%s,98 L%s,140" % (f(x), f(x)), IRON, 2.2)
        p.stroke("M%s,98 L%s,140" % (f(x + 6), f(x + 6)), IRON, 1.4, .7)
    lg = rect_d(38, 134, 182, 22, 11)
    p.path(lg, "#a87445")
    with p.clip(lg):
        p.path(rect_d(30, 146, 200, 12), shade("#a87445", -.2), line=False)
        p.stroke("M50,140 H200 M60,150 H180", shade("#a87445", -.35), 1.2, .6)
    p.path(lg, "none", line=outline("#a87445"))
    p.path(smooth([(214, 130, 0), (232, 132), (246, 145), (232, 158), (214, 160, 0)]), IRON)
    p.path(rect_d(206, 130, 10, 30, 2), IRON_L, width=2)
    # the long roof seen side-on: a sloping hide-covered pent from the ridge down to the eaves, its gable end at the front
    p.path(poly([(18, 106), (34, 56), (222, 56), (238, 106)]), "#8a6a4a")
    hide = smooth([(22, 104, 0), (36, 60, 0), (220, 60, 0), (234, 104, 0), (206, 100), (178, 106), (150, 100), (122, 106), (94, 100), (66, 106), (40, 100)], t=.8)
    p.path(hide, "#c9a478")
    with p.clip(hide):
        dashed(p, "M30,82 H226", shade("#c9a478", -.4), 1.4, "4 3")
        p.stroke("M80,58 L74,106 M128,58 L128,106 M176,58 L182,106", shade("#c9a478", -.3), 1.4, .7)
        p.path(rect_d(20, 56, 220, 10), shade("#c9a478", .25), line=False, opacity=.7)
    p.path(rect_d(30, 52, 196, 8, 3), TIMBER_D, width=2.2)
    for x in (62, 194):
        wheel(p, x, 202, 26, kind="wood", tyre=IRON, rim=TIMBER, spokes=8)


# ---- helmets -------------------------------------------------------------------------------------------------------
def helm_shadow(p, w=170):
    p.shadow(128, w, opacity=.17)


@A("helmet", "Helmet", "-", "helmet", "a plain round-topped steel helmet with a brow band and a nose guard (Norman nasal helm), front view")
def helmet(p):
    helm_shadow(p, 150)
    S = STEEL
    d = smooth([(62, 196, 0), (60, 140), (72, 84), (100, 46), (128, 34), (156, 46), (184, 84), (196, 140), (194, 196, 0)], t=.9)
    p.path(d, S)
    with p.clip(d):
        p.path(smooth([(128, 20), (210, 60), (210, 210), (128, 210)]), shade(S, -.12), line=False)
        p.path(smooth([(84, 70), (104, 48), (116, 44), (100, 80), (88, 140), (78, 150)]), STEEL_L, line=False, opacity=.8)
        p.stroke("M128,34 V180", shade(S, -.3), 2.2)
    p.path(d, "none", line=outline(S))
    bb = smooth([(60, 172, 0), (128, 166), (196, 172, 0), (196, 196, 0), (128, 190), (60, 196, 0)])
    p.path(bb, STEEL_M)
    rivets(p, [(76, 184), (100, 180), (156, 180), (180, 184)], 2.6, STEEL_L)
    p.path(smooth([(118, 178, 0), (138, 178, 0), (136, 226, 0), (128, 230), (120, 226, 0)]), STEEL_M)
    p.stroke("M124,186 V222", STEEL_L, 2, .8)


@A("corinthian-helmet", "Corinthian helmet", "-", "helmet", "Greek bronze helmet, front view: the closed face with almond eye openings, the nose guard and the open slit down to the chin")
def corinthian(p):
    helm_shadow(p, 150)
    B = BRONZE
    d = smooth([(68, 224, 0), (60, 180), (56, 120), (70, 66), (100, 34), (128, 28), (156, 34), (186, 66), (200, 120), (196, 180), (188, 224, 0),
                (150, 218), (142, 226, 0), (114, 226, 0), (106, 218)], t=.9)
    p.path(d, B)
    with p.clip(d):
        p.path(smooth([(128, 10), (220, 60), (220, 240), (128, 240)]), shade(B, -.15), line=False)
        p.path(smooth([(80, 70), (102, 44), (118, 40), (96, 80), (78, 150), (72, 120)]), BRONZE_L, line=False, opacity=.9)
        p.stroke(smooth([(70, 104), (100, 90), (128, 96), (156, 90), (186, 104)], closed=False), shade(B, -.4), 2)
    p.path(d, "none", line=outline(B))
    # the T-shaped opening: two almond eyes either side of the nasal, a slit down to the chin
    hole = smooth([(70, 128, 0), (92, 112), (120, 116), (122, 122), (122, 176), (116, 224, 0), (140, 224, 0), (134, 176), (134, 122), (136, 116),
                   (164, 112), (186, 128, 0), (164, 142), (140, 140), (136, 146), (138, 226, 0), (118, 226, 0), (120, 146), (116, 140), (92, 142)], t=.7)
    hole = smooth([(68, 130, 0), (90, 112), (116, 114), (124, 126), (124, 170), (120, 226, 0), (136, 226, 0), (132, 170), (132, 126), (140, 114),
                   (166, 112), (188, 130, 0), (166, 144), (140, 144), (136, 152), (136, 226, 0), (120, 226, 0), (120, 152), (116, 144), (90, 144)], t=.7)
    eye = lambda s: smooth([(128 + s * 60, 130, 0), (128 + s * 40, 114), (128 + s * 14, 114), (128 + s * 6, 124), (128 + s * 6, 140, 0),
                            (128 + s * 10, 148), (128 + s * 40, 146)], t=.7)
    for s in (-1, 1):
        p.path(eye(s), "#3a2a1e", line=outline(B), width=2.6)
    p.path(smooth([(122, 146, 0), (134, 146, 0), (138, 226, 0), (118, 226, 0)], t=0), "#3a2a1e", line=outline(B), width=2.6)
    p.path(smooth([(122, 112, 0), (134, 112, 0), (133, 150), (128, 158), (123, 150)], t=.6), B, width=2.4)


@A("roman-helmet", "Roman legionary helmet", "clothes/crested-helmet", "helmet", "the galea in side view facing right: the steel bowl with its brow ridge, a wide neck guard, a hinged bronze cheek piece and a red crest")
def roman_helmet(p):
    helm_shadow(p, 170)
    S = STEEL
    # the crest on its holder
    cr = smooth([(70, 74), (84, 30), (128, 14), (176, 28), (196, 60), (184, 64), (166, 44), (128, 36), (94, 52), (84, 78)], t=.8)
    p.path(cr, RED)
    with p.clip(cr):
        p.stroke("".join("M%s,10 L%s,90" % (f(x), f(x - 10)) for x in range(70, 210, 7)), shade(RED, -.3), 1.4, .8)
    p.path(rect_d(124, 50, 10, 20, 2), BRASS, width=2)
    bowl = smooth([(48, 168, 0), (46, 120), (64, 82), (100, 62), (140, 60), (176, 76), (196, 110), (200, 150, 0), (178, 156), (150, 160),
                   (98, 158), (70, 170), (40, 196, 0), (22, 200, 0), (30, 186)], t=.8)
    p.path(bowl, S)
    with p.clip(bowl):
        p.path(smooth([(40, 140), (120, 120), (210, 140), (210, 220), (20, 220)]), shade(S, -.15), line=False)
        p.path(smooth([(70, 92), (100, 70), (140, 68), (110, 84), (84, 110)]), STEEL_L, line=False, opacity=.8)
        p.stroke("M30,186 C60,166 100,152 150,154", STEEL_D, 2)
    p.path(bowl, "none", line=outline(S))
    p.path(smooth([(150, 112, 0), (176, 98), (204, 112), (206, 126, 0), (180, 116), (152, 126, 0)], t=.7), STEEL_M, width=2.4)
    rivets(p, [(70, 120), (90, 104)], 3, BRASS)
    ck = smooth([(118, 150, 0), (162, 148, 0), (172, 180), (160, 212), (144, 226, 0), (136, 210), (130, 190), (118, 176)], t=.8)
    p.path(ck, BRONZE)
    with p.clip(ck):
        p.path(smooth([(150, 150), (176, 150), (176, 230), (150, 230)]), shade(BRONZE, -.18), line=False)
    p.path(ck, "none", line=outline(BRONZE))
    p.path(rect_d(124, 144, 36, 9, 2), BRASS, width=2)
    rivets(p, [(144, 186)], 4, BRASS)


@A("viking-helmet", "Viking helmet", "clothes/conical-helmet", "helmet", "a rounded iron helmet (Gjermundbu type) front view: cross bands, the spectacle guard round eyes and nose, a mail curtain")
def viking_helmet(p):
    helm_shadow(p, 160)
    S = IRON_L
    cur = smooth([(56, 140, 0), (200, 140, 0), (204, 214), (180, 226), (128, 230), (76, 226), (52, 214)], t=.7)
    p.path(cur, STEEL_M)
    mail(p, cur, (50, 140, 210, 232), 4, STEEL_D)
    p.path(cur, "none", line=outline(STEEL_M))
    p.path(rect_d(92, 150, 72, 80), "#3a3634", line=False)
    p.path(oval_d(128, 150, 36, 22), "#3a3634", line=False)
    dome = smooth([(54, 156, 0), (56, 104), (80, 56), (128, 38), (176, 56), (200, 104), (202, 156, 0)], t=.9)
    p.path(dome, S)
    with p.clip(dome):
        p.path(smooth([(128, 20), (220, 60), (220, 200), (128, 200)]), shade(S, -.15), line=False)
        p.path(smooth([(80, 80), (104, 54), (114, 52), (94, 88), (80, 130)]), shade(S, .35), line=False, opacity=.7)
        p.path(rect_d(120, 30, 16, 140), IRON, line=outline(IRON), width=2)
        p.path(rect_d(40, 136, 180, 18), IRON, line=outline(IRON), width=2)
    p.path(dome, "none", line=outline(S))
    p.circle(128, 38, 6, IRON, width=2)
    rivets(p, [(128, 60), (128, 90), (128, 118), (72, 145), (100, 145), (156, 145), (184, 145)], 2.2, STEEL)
    sp = smooth([(80, 150, 0), (176, 150, 0), (178, 168), (164, 184), (144, 184), (136, 176), (134, 210, 0), (122, 210, 0), (120, 176), (112, 184),
                 (92, 184), (78, 168)], t=.8)
    hole = " ".join(oval_d(cx, 167, 13, 9) for cx in (104, 152))
    eo(p, sp + " " + hole, IRON)
    p.path(hole, "#2b2624", line=False)


@A("great-helm", "Great helm", "-", "helmet", "a 13th-century flat-topped great helm, front view: the eye slits split by a cross-shaped reinforcing strap, breathing holes")
def great_helm(p):
    helm_shadow(p, 160)
    S = STEEL
    d = smooth([(66, 224, 0), (62, 120), (64, 50, 0), (86, 36), (128, 32), (170, 36), (192, 50, 0), (194, 120), (190, 224, 0), (128, 228)], t=.6)
    p.path(d, S)
    with p.clip(d):
        p.path(rect_d(140, 20, 80, 220), shade(S, -.14), line=False)
        p.path(rect_d(76, 50, 12, 170), STEEL_L, line=False, opacity=.8)
        p.path(rect_d(56, 26, 150, 24), shade(S, -.05), line=outline(S), width=2)
    p.path(d, "none", line=outline(S))
    for s in (-1, 1):
        p.path(rect_d(128 + (8 if s > 0 else -60), 104, 52, 9, 4), "#1f2226", line=outline(S), width=2)
    p.path(rect_d(120, 50, 16, 172), STEEL_M)
    p.path(rect_d(62, 90, 132, 14), STEEL_M)
    p.path(rect_d(120, 90, 16, 14), STEEL_M, line=False)
    p.path(" ".join(oval_d(150 + (i % 3) * 13, 140 + (i // 3) * 16 + (i % 3) * 2, 2.6, 2.6) for i in range(12)), "#1f2226", line=False)
    rivets(p, [(128, 62), (128, 160), (128, 196), (76, 97), (180, 97)], 2.2, STEEL_L)


@A("bascinet", "Bascinet with visor", "-", "helmet", "a 14th-century bascinet in side view on a museum stand: the pointed skull, the beaked 'pig-face' visor with sights and breaths, a mail aventail")
def bascinet(p):
    stand_base(p, 118, 70)
    p.path(rect_d(112, 170, 12, 50, 2), WOOD_D, width=2.2)
    S = STEEL
    av = smooth([(58, 128, 0), (148, 146, 0), (160, 190), (150, 212), (110, 214), (70, 206), (46, 180)], t=.7)
    p.path(av, STEEL_M)
    mail(p, av, (40, 128, 166, 216), 4, STEEL_D)
    p.path(av, "none", line=outline(STEEL_M))
    sk = smooth([(56, 150, 0), (50, 110), (62, 66), (88, 34), (110, 20, 0), (130, 46), (150, 70), (160, 100), (156, 150, 0)], t=.8)
    p.path(sk, S)
    with p.clip(sk):
        p.path(smooth([(40, 120), (170, 110), (170, 170), (40, 170)]), shade(S, -.15), line=False)
        p.path(smooth([(72, 60), (96, 34), (104, 32), (86, 70), (70, 110)]), STEEL_L, line=False, opacity=.8)
    p.path(sk, "none", line=outline(S))
    vi = smooth([(124, 74, 0), (150, 70), (180, 92), (222, 122, 0), (184, 144), (160, 160), (130, 156, 0), (126, 114)], t=.8)
    p.path(vi, STEEL_L)
    with p.clip(vi):
        p.path(smooth([(126, 122), (222, 122), (184, 150), (160, 166), (126, 160)]), shade(STEEL_L, -.22), line=False)
    p.path(vi, "none", line=outline(S))
    p.path(smooth([(142, 98, 0), (186, 104, 0), (184, 110, 0), (142, 106, 0)], t=0), "#1f2226", line=False)
    p.path(" ".join(oval_d(x, y, 2.2, 2.2) for x, y in ((160, 132), (170, 128), (180, 124), (166, 140), (176, 136), (156, 142))), "#1f2226", line=False)
    rivets(p, [(130, 92), (60, 140), (90, 146), (122, 150)], 2.6, STEEL_L)


@A("kabuto", "Kabuto", "-", "helmet", "a Japanese samurai helmet, front view: riveted black lacquer bowl, gilt horn crest (kuwagata), turned-back wings and the laced, flared neck guard")
def kabuto(p):
    helm_shadow(p, 200)
    L = LACQUER
    # the neck guard (shikoro): flaring laced lames
    for i in range(4, -1, -1):
        w = 64 + i * 12
        y = 120 + i * 20
        lm = smooth([(128 - w, y + 26, 0), (128 - w * .9, y), (128, y - 8), (128 + w * .9, y), (128 + w, y + 26, 0), (128, y + 18)], t=.8)
        p.path(lm, L, width=2.4)
        with p.clip(lm):
            p.stroke("".join("M%d,%sv40" % (128 + k * 12, f(y - 10)) for k in range(-11, 12)), SILK_BLUE, 6)
            p.stroke(smooth([(128 - w, y + 22), (128, y + 14), (128 + w, y + 22)], closed=False), GOLD, 2.4, .9)
    for s in (-1, 1):   # the turned-back wings (fukigaeshi)
        p.path(smooth([(128 + s * 54, 116, 0), (128 + s * 86, 104, 0), (128 + s * 92, 128), (128 + s * 76, 150, 0), (128 + s * 58, 142)], t=.6), L)
        p.path(smooth([(128 + s * 62, 118), (128 + s * 82, 110), (128 + s * 84, 126), (128 + s * 72, 140)], t=.6), GOLD, line=False, opacity=.85)
    bowl = smooth([(60, 132, 0), (62, 92), (82, 62), (128, 50), (174, 62), (194, 92), (196, 132, 0), (128, 124)], t=.85)
    p.path(bowl, L)
    with p.clip(bowl):
        for k in range(-5, 6):
            p.stroke("M128,40 Q%s,80 %s,140" % (f(128 + k * 10), f(128 + k * 14)), shade(L, .3), 1.4)
        p.stroke("".join("M%s,%sh0" % (f(128 + k * 12.5), f(62 + abs(k) * 1.5 + j * 13)) for k in range(-5, 6) for j in range(5)), shade(L, .55), 3.6)
        p.path(smooth([(80, 70), (104, 54), (110, 56), (90, 80), (74, 110)]), WHITE, line=False, opacity=.25)
    p.path(bowl, "none", line=outline(L))
    p.path(smooth([(62, 132, 0), (128, 120), (194, 132, 0), (190, 140, 0), (128, 130), (66, 140, 0)]), GOLD, width=2)
    p.circle(128, 50, 6, GOLD, width=2)
    # the gilt horn crest from a front plate
    for s in (-1, 1):
        p.path(smooth([(128 + s * 6, 108, 0), (128 + s * 18, 70), (128 + s * 40, 30), (128 + s * 52, 12, 0), (128 + s * 34, 30), (128 + s * 20, 64), (128 + s * 4, 96)], t=.8), GOLD)
    p.path(smooth([(116, 112, 0), (140, 112, 0), (136, 92), (128, 86), (120, 92)], t=.6), GOLD)


@A("pickelhaube", "Spiked helmet", "-", "helmet", "a black leather spiked helmet (pickelhaube), side view facing right: brass spike and base, front and rear peaks, a plain brass front plate, scaled chin strap")
def pickelhaube(p):
    helm_shadow(p, 180)
    p.raw('<g transform="translate(0,40)">')
    K = "#2a2b30"
    d = smooth([(52, 170, 0), (54, 120), (74, 82), (110, 64), (150, 68), (182, 92), (196, 132), (198, 166, 0)], t=.85)
    p.path(smooth([(40, 182, 0), (54, 160, 0), (90, 166), (60, 180)], t=.6), K)
    p.path(smooth([(196, 160, 0), (236, 174), (230, 184, 0), (190, 176, 0)], t=.6), K)
    p.path(d, K)
    with p.clip(d):
        p.path(smooth([(40, 140), (130, 130), (210, 140), (210, 200), (40, 200)]), shade(K, -.3), line=False)
        p.path(smooth([(76, 96), (106, 72), (124, 70), (96, 96), (74, 130)]), WHITE, line=False, opacity=.3)
    p.path(d, "none", line=outline(K))
    p.path(smooth([(52, 160, 0), (198, 158, 0), (198, 170, 0), (52, 172, 0)], t=0), shade(K, .15), width=2)
    # the spike on its cross base
    p.path(smooth([(108, 70, 0), (146, 70, 0), (140, 58), (114, 58)], t=.6), BRASS, width=2.4)
    p.path(smooth([(120, 58, 0), (134, 58, 0), (130, 20), (127, 8, 0), (124, 20)], t=.6), BRASS)
    p.path(rect_d(118, 50, 18, 9, 3), BRASS, width=2)
    band(p, smooth([(120, 58, 0), (134, 58, 0), (130, 20), (127, 8, 0), (124, 20)], t=.6), 122, 126, WHITE, .6)
    # a plain brass front plate and the chin scales
    fp = smooth([(176, 92), (190, 104), (192, 128), (180, 144), (166, 130), (164, 106)], t=.8)
    p.path(fp, BRASS)
    p.path(regular_d(178, 118, 8, 8), shade(BRASS, -.15), width=1.6)
    p.path(" ".join(oval_d(70 + i * 12, 172 + i * 2.2, 6, 4) for i in range(10)), BRASS, width=1.6)
    p.circle(70, 170, 6, BRASS, width=2)
    p.raw("</g>")


@A("steel-helmet", "Steel helmet", "clothes/steel-cap", "helmet", "a First World War 'brodie' steel helmet: a shallow bowl with a wide flat brim, olive drab, leather chin strap")
def steel_helmet(p):
    helm_shadow(p, 220)
    p.raw('<g transform="translate(0,22)">')
    O = "#6b7048"
    p.tube("M68,170 C80,214 176,214 188,170", LEATHER, 4, width=1.6)
    br = oval_d(128, 160, 106, 30, -4)
    p.path(br, shade(O, -.1))
    with p.clip(br):
        p.path(oval_d(128, 150, 100, 24, -4), shade(O, .12), line=False)
    p.path(br, "none", line=outline(O))
    dm = smooth([(52, 160, 0), (58, 120), (86, 88), (128, 80), (170, 88), (198, 116), (204, 156, 0), (128, 166)], t=.85)
    p.path(dm, O)
    with p.clip(dm):
        p.path(smooth([(140, 70), (220, 100), (220, 180), (140, 180)]), shade(O, -.16), line=False)
        p.path(smooth([(78, 112), (100, 92), (116, 88), (96, 112), (84, 140)]), shade(O, .4), line=False, opacity=.6)
        from householdlib import speckle
        speckle(p, dm, (50, 80, 206, 166), 40, 1.1, shade(O, -.3), seed=2, op=.6)
    p.path(dm, "none", line=outline(O))
    p.circle(128, 84, 3.4, shade(O, -.2), width=1.6)
    p.raw("</g>")


# ---- armour --------------------------------------------------------------------------------------------------------
def t_stand(p, cx=128, top=40, bottom=GROUND - 14, arm=None):
    stand_base(p, cx, 80)
    p.path(rect_d(cx - 6, top, 12, bottom - top, 2), WOOD_D, width=2.2)
    if arm: p.path(rect_d(cx - arm, top + 14, 2 * arm, 10, 3), WOOD_D, width=2.2)


def plate(p, d, fill=STEEL, light=None, dark=None):
    """a polished plate: the body, a darker far half and a light band near the lit edge"""
    if not (light or dark):
        p.path(d, fill); return
    with body(p, d, fill):
        if dark: p.path(dark, shade(fill, -.15), line=False)
        if light: p.path(light, STEEL_L, line=False, opacity=.85)


@A("suit-of-armour", "Suit of armour", "-", "armour", "a full suit of 15th-century plate armour on a display stand, front view: armet with visor slit, pauldrons, breastplate and fauld with tassets, arms close to the body, long leg harness with pointed sabatons")
def suit_of_armour(p):
    stand_base(p, 128, 110)
    S = STEEL
    with twice(p):
        # leg: cuisse, poleyn with its side wing, greave, pointed sabaton
        plate(p, rect_d(106, 122, 21, 42, (3, 3, 6, 6)), S, light=rect_d(109, 118, 4, 50))
        p.path(smooth([(107, 164, 0), (99, 159), (98, 174), (107, 174)], t=.6), STEEL_M, width=2)
        plate(p, oval_d(116, 169, 10, 7), STEEL_M)
        plate(p, smooth([(107, 175, 0), (125, 175, 0), (124, 198), (121, 207, 0), (110, 207, 0), (107, 198)], t=.6), S, light=rect_d(109, 172, 4, 38))
        p.path(smooth([(109, 205, 0), (123, 205, 0), (124, 214), (126, 218, 0), (98, 218, 0), (106, 212)], t=.6), STEEL_M, width=2.4)
        for i in range(2):   # tassets from the fauld
            plate(p, smooth([(103, 110 + i * 8), (124, 110 + i * 8), (125, 122 + i * 8, 0), (102, 124 + i * 8, 0)], t=.5), STEEL_M if i else S)
        # arm close to the body: rerebrace, couter with wing, vambrace, gauntlet at the hip
        plate(p, rect_d(85, 72, 12, 26, 6), S, light=rect_d(87, 66, 3.5, 36))
        plate(p, oval_d(91, 101, 8, 6.5), STEEL_M)
        p.path(smooth([(84, 99, 0), (77, 96), (79, 107), (85, 106)], t=.6), STEEL_M, width=2)
        plate(p, rect_d(85, 106, 12, 22, (3, 3, 5, 5)), S, light=rect_d(87, 102, 3.5, 28))
        p.path(smooth([(83, 128, 0), (99, 128, 0), (100, 140), (95, 148), (87, 148), (83, 140)], t=.7), STEEL_M, width=2.4)
        p.stroke("M85,136 h14 M85,142 h12", outline(STEEL_M), 1.3)
        for i in range(3):   # pauldron lames
            y = 58 + i * 6
            plate(p, smooth([(112, y - 2), (98, y - 6), (84, y + 1), (82, y + 12, 0), (98, y + 8), (110, y + 10, 0)], t=.8), S if i == 0 else STEEL_M,
                  light=smooth([(86, y + 2), (98, y - 3), (100, y), (88, y + 8)]) if i == 0 else None)
    bp = smooth([(100, 60, 0), (156, 60, 0), (160, 80), (150, 104, 0), (106, 104, 0), (96, 80)], t=.8)
    plate(p, bp, S, light=smooth([(106, 66), (122, 64), (118, 98), (108, 100)]), dark=rect_d(128, 56, 40, 52))
    p.stroke("M128,62 V102", outline(S), 1.8)
    for i in range(2):
        p.path(smooth([(104, 103 + i * 6, 0), (152, 103 + i * 6, 0), (154, 112 + i * 6, 0), (102, 112 + i * 6, 0)], t=0), STEEL_M, width=2.4)
    p.path(smooth([(106, 50, 0), (150, 50, 0), (158, 62, 0), (98, 62, 0)], t=0), STEEL_M, width=2.4)
    hd = smooth([(108, 54, 0), (103, 34), (110, 18), (128, 12), (146, 18), (153, 34), (148, 54, 0)], t=.85)
    plate(p, hd, S, light=smooth([(112, 24), (122, 16), (116, 40), (110, 48)]), dark=rect_d(128, 6, 30, 52))
    p.path(smooth([(109, 30, 0), (147, 30, 0), (145, 42), (128, 52), (111, 42)], t=.7), STEEL_M, width=2.2)
    p.path(rect_d(112, 33, 32, 3.4, 1.7), "#1f2226", line=False)
    p.stroke("M128,12 V30", outline(S), 1.6)
    rivets(p, [(100, 66), (156, 66)], 2.2, BRASS)


@A("chain-mail", "Chain mail", "clothes/mail", "armour", "a knee-length mail hauberk with elbow sleeves and a slit hem, interlinked riveted rings, shown upright on a wooden display stand")
def chain_mail(p):
    t_stand(p, top=26)
    M = "#626a73"
    half = [(104, 46), (80, 52), (46, 66), (30, 116, 0), (54, 126, 0), (70, 98), (72, 150), (66, 214, 0), (120, 214, 0), (126, 180, 0)]
    pts = [(128, 54)] + half[::-1][:0] + []
    pts = [(152, 46), (128, 54), (104, 46)] + half[1:] + [(130, 180, 0), (136, 214, 0), (190, 214, 0), (184, 150), (186, 98), (202, 126, 0), (226, 116, 0), (210, 66), (176, 52)]
    d = smooth(pts, t=.6)
    with body(p, d, M):
        mail(p, d, (24, 40, 232, 216), 4.6, "#3b4047", op=1, w=1.3, ring="#b9c1c9")
        p.path(smooth([(170, 40), (240, 60), (240, 220), (164, 220), (176, 120)]), "#000", line=False, opacity=.16)
        p.path(smooth([(24, 60), (76, 90), (80, 220), (20, 220)]), "#000", line=False, opacity=.12)
        p.path(smooth([(90, 60), (104, 56), (98, 140), (90, 196), (84, 196), (86, 120)]), WHITE, line=False, opacity=.22)
    p.path(oval_d(128, 50, 24, 8), "#3a3c40", width=2.2)
    p.path(rect_d(122, 40, 12, 10, 2), WOOD_D, line=False)


@A("cuirass", "Cuirass", "clothes/cuirass", "armour", "a steel cuirass, front view: the shaped breastplate with a rolled neck and scooped armholes, central ridge, waist and flared lip, the back plate's edge behind, leather straps and buckles")
def cuirass(p):
    p.shadow(128, 140, opacity=.16)
    S = STEEL
    half = [(112, 60), (102, 46, 0), (88, 42, 0), (84, 56), (76, 80), (72, 104, 0), (80, 140), (84, 172), (78, 198, 0)]
    full = [(128, 64)] + [(x, y, *r) for x, y, *r in half[::-1][::-1]]
    pts = [(128, 64)] + half + [(76, 214, 0), (128, 222)] + [(256 - x, y, *r) for x, y, *r in [(76, 214, 0)]] + [(256 - x, y, *r) for x, y, *r in half[::-1]]
    d = smooth(pts, t=.8)
    with p.group("translate(128,130) scale(1.07,1.02) translate(-128,-130)"):
        p.path(d, STEEL_D)
    with body(p, d, S):
        p.path(smooth([(80, 60), (106, 62), (104, 150), (96, 210), (80, 200)]), STEEL_L, line=False, opacity=.85)
        p.path(smooth([(128, 40), (200, 40), (200, 230), (128, 230)], t=0), shade(S, -.15), line=False)
        p.path(smooth([(70, 196, 0), (186, 196, 0), (186, 230, 0), (70, 230, 0)], t=0), STEEL_M, line=False)
        p.stroke("M70,197 C100,204 156,204 186,197", outline(S), 2)
        p.stroke("M128,66 C130,120 130,170 128,200", outline(S), 1.8)
    p.stroke(smooth([(102, 47), (112, 61), (128, 65), (144, 61), (154, 47)], closed=False), STEEL_L, 3)
    for s in (-1, 1):
        p.stroke(smooth([(128 + s * 44, 57), (128 + s * 52, 80), (128 + s * 55, 102)], closed=False), STEEL_L, 2.6)
        x = 128 + s * 33
        p.path(rect_d(x - 8, 18, 16, 34, 3), LEATHER, width=2.2)
        p.path(rect_d(x - 9, 42, 18, 11, 2), BRASS, width=2)
        p.path(rect_d(x - 4.5, 45, 9, 5, 1.5), shade(BRASS, -.3), line=False)
    rivets(p, [(98, 70), (158, 70), (84, 204), (172, 204)], 2.6, BRASS)


@A("lorica", "Lorica segmentata", "-", "armour", "Roman banded armour on a display stand, front view: overlapping iron girth hoops, nested curved shoulder bands like a cap over each shoulder, brass hinges and buckles")
def lorica(p):
    t_stand(p, top=24)
    S = "#b3bbc4"
    for i in range(6, -1, -1):   # the girth hoops, lowest first so each laps over the one below
        y = 100 + i * 15
        w = 62 - i * 1.5
        d = smooth([(128 - w, y, 0), (128, y - 4), (128 + w, y, 0), (128 + w + 2, y + 17, 0), (128, y + 13), (128 - w - 2, y + 17, 0)], t=.8)
        p.path(d, S)
        p.stroke(smooth([(128 - w + 2, y + 2), (128, y - 1.5), (128 + w - 2, y + 2)], closed=False), STEEL_L, 1.6, .9)
    for s in (-1, 1):   # breast and collar plates
        bp = smooth([(128 + s * 4, 64, 0), (128 + s * 52, 66, 0), (128 + s * 58, 102, 0), (128 + s * 4, 104, 0)], t=0)
        p.path(bp, S if s < 0 else shade(S, -.1))
        p.path(rect_d(128 + s * 28 - 6, 92, 12, 8, 2), BRASS, width=1.6)
    for s in (-1, 1):   # the shoulder guards: nested strips, convex up, the lower ones longer, dropping over the upper arm
        for k in range(5, -1, -1):
            pts = [(128 + s * (42 + k * 1.5), 64 + k * 6), (128 + s * (58 + k * 1.5), 57 + k * 6), (128 + s * (72 + k * 1.8), 64 + k * 6.5),
                   (128 + s * (76 + k * 2), 74 + k * 7.5)]
            sh = ribbon_d(pts, [8, 8.5, 8.5, 8], n=2)
            p.path(sh, S if k % 2 == 0 else shade(S, -.1))
            p.stroke(smooth([(x, y - 2.5) for x, y in pts[:3]], closed=False), STEEL_L, 1.3, .8)
    p.path(rect_d(118, 44, 20, 18, 3), WOOD_D, line=False)
    rivets(p, [(128 + s * x, 80) for s in (-1, 1) for x in (16, 40)] + [(120, 120 + i * 15) for i in range(6)] + [(136, 120 + i * 15) for i in range(6)], 1.8, BRASS)


def laced_symbol(p, L=LACQUER, lace="#2f4f8f", rows=3):
    """a laced lacquer panel 40 x 40 (lames and odoshi lacing) written once in <defs>; returns its id"""
    p._id += 1; sid = "l%d" % p._id
    laces = "".join("M%d,1V39" % x for x in range(4, 40, 6))
    lam = "".join("M0,%sH40" % f(40 * (k + 1) / (rows + 1)) for k in range(rows))
    gold = "".join("M0,%sH40" % f(40 * (k + 1) / (rows + 1) + 1.8) for k in range(rows))
    p.defs.append('<g id="%s"><rect width="40" height="40" fill="%s"/><path d="%s" stroke="%s" stroke-width="3.4"/>'
                  '<path d="%s" stroke="%s" stroke-width="2.6"/><path d="%s" stroke="%s" stroke-width=".9"/>'
                  '<rect width="40" height="40" fill="none" stroke="%s" stroke-width="2.6"/></g>'
                  % (sid, L, laces, lace, lam, L, gold, GOLD, outline(L)))
    return sid


@A("samurai-armour", "Samurai armour", "-", "armour", "a samurai's o-yoroi displayed seated on its armour box: kabuto with gilt crest over a dark lacquer half-mask, throat guard, square laced shoulder boards hanging angled out, laced body narrowing to the waist, five flaring skirt panels")
def samurai_armour(p):
    p.shadow(128, 200, opacity=.16)
    L = LACQUER
    RED_L = "#b23a2c"
    bx = p.box(74, 184, 108, 42, 12, 7, L)
    with p.clip(bx[0]):
        p.path(rect_d(82, 192, 92, 26, 3), "none", line=GOLD, width=1.6)
    sid = laced_symbol(p)

    def use(tr, sx, sy):
        p.raw('<use href="#%s" transform="%s scale(%s,%s)"/>' % (sid, tr, f(sx / 40), f(sy / 40)))

    for i, a in enumerate((-12, -6, 0, 6, 12)):   # the skirt panels (kusazuri), flaring
        use("translate(%s,140) rotate(%s) translate(-11,0)" % (f(84 + i * 22), f(a)), 22, 46)
    do = poly([(84, 84), (172, 84), (164, 142), (92, 142)])
    with p.clip(do):
        use("translate(84,84)", 88, 58)
    p.path(do, "none", line=outline(L))
    p.path(poly([(86, 84), (170, 84), (167, 104), (89, 104)]), "#6a4a2e", width=2.4)
    p.stroke("M90,94 h76", GOLD, 1.4, .7)
    p.path(rect_d(90, 136, 76, 8, 2), RED_L, width=2)
    for s in (-1, 1):   # the shoulder boards (o-sode), narrower at the top, angled out
        x = 128 + s * 70
        with p.group("rotate(%s %s 74)" % (f(s * -8), f(x))):
            sd = poly([(x - 18, 74), (x + 18, 74), (x + 22, 144), (x - 22, 144)])
            with p.clip(sd):
                use("translate(%s,74)" % f(x - 22), 44, 70)
            p.path(sd, "none", line=outline(L))
            p.path(rect_d(x - 19, 70, 38, 8, 2), L, width=2.2)
    use("translate(110,78)", 36, 14)   # the throat guard (nodowa)
    # the kabuto: neck guard lames, the lacquer half-mask, the riveted bowl, turnbacks and crest
    for i in range(2, -1, -1):
        w = 38 + i * 9
        y = 52 + i * 8
        lm = smooth([(128 - w, y + 12, 0), (128, y - 6), (128 + w, y + 12, 0), (128, y + 8)], t=.8)
        with p.clip(lm):
            use("translate(%s,%s)" % (f(128 - w), f(y - 8)), 2 * w, 22)
        p.path(lm, "none", line=outline(L))
    mk = smooth([(112, 58, 0), (144, 58, 0), (146, 70), (138, 80), (128, 82), (118, 80), (110, 70)], t=.8)
    p.path(mk, "#3a2a28")
    p.stroke("M128,60 L125,70 L131,70 M121,76 H135", shade("#3a2a28", .35), 1.6)
    bowl = smooth([(94, 58, 0), (96, 40), (110, 26), (128, 22), (146, 26), (160, 40), (162, 58, 0), (128, 54)], t=.85)
    with body(p, bowl, L):
        p.stroke("".join("M128,18 Q%s,38 %s,62" % (f(128 + k * 7), f(128 + k * 10)) for k in range(-4, 5)), shade(L, .3), 1.2)
    for s in (-1, 1):
        p.path(smooth([(128 + s * 34, 56, 0), (128 + s * 48, 50, 0), (128 + s * 50, 64), (128 + s * 40, 70, 0)], t=.6), L, width=2.2)
        p.path(smooth([(128 + s * 4, 48, 0), (128 + s * 14, 30), (128 + s * 26, 14), (128 + s * 31, 8, 0), (128 + s * 21, 18), (128 + s * 12, 30), (128 + s * 2, 42)], t=.8), GOLD, width=2)
    p.path(regular_d(128, 48, 7, 6), GOLD, width=2)


@A("gauntlet", "Gauntlet", "-", "glove", "a plate gauntlet standing upright on a plinth, back of the hand: flared cuff, hand plate, knuckle lames, jointed fingers and thumb")
def gauntlet(p):
    stand_base(p, 128, 80)
    S = STEEL
    cuff = smooth([(88, 218, 0), (168, 218, 0), (160, 170), (148, 146, 0), (108, 146, 0), (96, 170)], t=.6)
    plate(p, cuff, S, light=smooth([(98, 214), (110, 150), (116, 150), (106, 214)]), dark=rect_d(140, 140, 40, 90))
    p.stroke("M92,206 C110,212 146,212 164,206", STEEL_L, 2)
    for i, (x, top) in enumerate(((100, 40), (118, 30), (136, 32), (152, 46))):
        segs = 4
        for k in range(segs - 1, -1, -1):
            y0 = 96 - k * (96 - top) / segs
            hgt = (96 - top) / segs + 4
            d = rect_d(x - 7, y0 - hgt, 15, hgt + 2, (7, 7, 3, 3) if k == segs - 1 else 3)
            plate(p, d, S if k % 2 == 0 else STEEL_M)
    th = ribbon_d([(104, 136), (80, 118), (66, 98), (62, 84)], [18, 16, 14, 13])
    plate(p, th, STEEL_M)
    with p.clip(th):
        p.stroke("M70,118 L92,104 M62,100 L80,92", outline(S), 1.6)
    hd = smooth([(92, 100, 0), (164, 100, 0), (162, 130), (150, 148, 0), (106, 148, 0), (94, 130)], t=.6)
    plate(p, hd, S, light=smooth([(100, 104), (114, 104), (110, 142), (102, 140)]), dark=rect_d(140, 96, 40, 60))
    for i in range(3):
        y = 92 + i * 6
        plate(p, smooth([(92, y, 0), (164, y, 0), (164, y + 8, 0), (92, y + 8, 0)], t=0), STEEL_M if i % 2 else S)
    rivets(p, [(100, 122), (156, 122), (128, 138)], 2.4, BRASS)


# ---- shields -------------------------------------------------------------------------------------------------------
def rnd(p, cx, cy, r, face, rim_col=IRON, rim_w=7):
    d = oval_d(cx, cy, r, r)
    p.path(d, face)
    return d


@A("shield", "Shield", "items/shields/shield", "shield", "a plain round shield, front view: a leather-faced face in one colour, a steel rim with rivets, a small domed boss")
def shield(p):
    p.shadow(128, 150, opacity=.15)
    F = "#3f6fa8"
    d = oval_d(128, 124, 96, 96)
    p.path(d, F)
    with p.clip(d):
        p.path(oval_d(150, 146, 96, 96), shade(F, -.14), line=False)
        p.path(oval_d(98, 92, 40, 26, -40), WHITE, line=False, opacity=.15)
    rim(p, arc_d(128, 124, 91, 91, 0, 360, 24), STEEL_M, 9)
    rivets(p, [(128 + 80 * math.cos(math.radians(a)), 124 + 80 * math.sin(math.radians(a))) for a in range(0, 360, 30)], 2.4, STEEL_L)
    boss(p, 128, 124, 20, STEEL_M)


@A("round-shield", "Viking round shield", "items/shields/round", "shield", "a Viking round shield, front view: painted lime-wood boards, a domed iron boss, a rawhide rim with clench nails")
def round_shield(p):
    p.shadow(128, 150, opacity=.15)
    d = oval_d(128, 124, 98, 98)
    p.path(d, "#efe6d2")
    with p.clip(d):
        for k in range(4):
            a0 = k * 90 + 20
            if k % 2 == 0:
                p.path("M128,124 L%s,%s A140,140 0 0 1 %s,%s Z" % (f(128 + 140 * math.cos(math.radians(a0))), f(124 + 140 * math.sin(math.radians(a0))),
                                                                   f(128 + 140 * math.cos(math.radians(a0 + 90))), f(124 + 140 * math.sin(math.radians(a0 + 90)))), RED, line=False)
        p.stroke("".join("M%s,20 V230" % f(x) for x in range(52, 230, 24)), "#6a4a30", 1.4, .5)
        p.path(oval_d(150, 146, 100, 100), "#000", line=False, opacity=.1)
    p.path(d, "none", line=outline(RED))
    rim(p, arc_d(128, 124, 94, 94, 0, 360, 24), "#9a6a40", 7)
    rivets(p, [(128 + 94 * math.cos(math.radians(a)), 124 + 94 * math.sin(math.radians(a))) for a in range(10, 370, 24)], 1.8, IRON_L)
    boss(p, 128, 124, 24, IRON, rivets_n=5)


@A("kite-shield", "Kite shield", "items/shields/kite", "shield", "a Norman kite shield standing on its point: rounded top tapering to a point, painted in two plain halves, iron rim and studs, a small boss")
def kite_shield(p):
    p.shadow(128, 60, opacity=.15)
    F = "#3c6b3a"
    pts = [(128, 12), (176, 22), (196, 56), (186, 110), (160, 170), (128, 228, 0), (96, 170), (70, 110), (60, 56), (80, 22)]
    d = smooth(pts, t=.9)
    p.path(d, F)
    with p.clip(d):
        p.path(rect_d(128, 0, 120, 240), "#efe6d2", line=False)
        p.path(smooth([(128, 0), (240, 30), (200, 240), (128, 240)], t=0), "#000", line=False, opacity=.1)
        p.path(smooth([(72, 40), (90, 26), (96, 40), (88, 120), (100, 170), (94, 172), (78, 120)]), WHITE, line=False, opacity=.15)
    p.path(d, "none", line=outline(F))
    rim(p, smooth(pts, t=.9), IRON_L, 6)
    rivets(p, [(128, 34), (96, 64), (160, 64), (100, 120), (156, 120), (128, 200), (112, 166), (144, 166)], 2.4, STEEL_L)
    boss(p, 128, 67, 13, IRON_L)


@A("heater-shield", "Heater shield", "items/shields/heater", "shield", "a knight's heater shield, front view: flat top, curved sides to a point, painted with a plain heraldic chevron")
def heater_shield(p):
    p.shadow(128, 70, opacity=.15)
    F = RED
    pts = [(46, 24, 0), (210, 24, 0), (208, 110), (190, 170), (128, 228, 0), (66, 170), (48, 110)]
    d = smooth(pts, t=.8)
    p.path(d, F)
    with p.clip(d):
        p.path(poly([(30, 170), (128, 74), (226, 170), (226, 206), (128, 110), (30, 206)]), "#f2e6c6", line=False)
        p.path(smooth([(150, 0), (240, 0), (240, 240), (150, 240)], t=0), "#000", line=False, opacity=.1)
        p.path(smooth([(60, 30), (90, 30), (80, 120), (70, 150)]), WHITE, line=False, opacity=.15)
    p.path(d, "none", line=outline(F))
    rim(p, smooth(pts, t=.8), STEEL_M, 5)


@A("scutum", "Scutum", "items/shields/scutum", "shield", "a Roman legionary scutum in 3/4 view showing its curve: a red curved rectangle, brass edging, a central iron boss and a painted wing-and-bolt device")
def scutum(p):
    p.shadow(128, 140, opacity=.16)
    F = "#b3322a"
    edge = smooth([(66, 22, 0), (50, 60), (44, 124), (50, 188), (66, 226, 0), (76, 226, 0), (60, 188), (54, 124), (60, 60), (76, 22, 0)], t=.8)
    p.path(edge, "#7a5030")
    d = smooth([(76, 22, 0), (130, 14), (196, 22, 0), (206, 124), (196, 226, 0), (130, 234), (76, 226, 0), (60, 188), (54, 124), (60, 60)], t=.8)
    p.path(d, F)
    with p.clip(d):
        p.path(smooth([(150, 0), (230, 0), (230, 250), (150, 250)], t=0), "#000", line=False, opacity=.12)
        p.path(smooth([(70, 30), (96, 24), (88, 124), (96, 220), (70, 214), (62, 124)]), WHITE, line=False, opacity=.14)
        G_ = GOLD
        for sy in (-1, 1):   # the wings above and below the boss
            p.path(smooth([(128, 124 + sy * 26), (100, 124 + sy * 40), (80, 124 + sy * 70), (104, 124 + sy * 60), (128, 124 + sy * 50, 0),
                           (152, 124 + sy * 60), (176, 124 + sy * 70), (156, 124 + sy * 40)], t=.8), G_, line=outline(G_), width=1.6)
        for sx in (-1, 1):   # the bolts left and right
            p.path(poly([(128 + sx * 26, 120), (128 + sx * 44, 112), (128 + sx * 40, 122), (128 + sx * 64, 116), (128 + sx * 44, 132), (128 + sx * 48, 124), (128 + sx * 26, 130)]), G_, line=outline(G_), width=1.4)
    p.path(d, "none", line=outline(F))
    rim(p, smooth([(76, 22, 0), (130, 14), (196, 22, 0), (206, 124), (196, 226, 0), (130, 234), (76, 226, 0), (60, 188), (54, 124), (60, 60)], t=.8), BRASS, 4)
    p.path(rect_d(116, 18, 24, 212, 4), shade(F, -.08), width=2)
    boss(p, 128, 124, 18, IRON_L)


@A("aspis", "Hoplon", "items/shields/aspis", "shield", "the Greek hoplite's round shield (aspis), front view: a broad bronze-faced dish with a wide flat rim and a painted black scorpion device")
def aspis(p):
    p.shadow(128, 150, opacity=.15)
    d = oval_d(128, 124, 100, 100)
    with body(p, d, BRONZE):
        p.path(oval_d(146, 142, 100, 100), shade(BRONZE, -.15), line=False)
    p.circle(128, 124, 82, BRONZE_L, line=outline(BRONZE), width=2.4)
    inner = oval_d(128, 124, 74, 74)
    with body(p, inner, "#c94a2e", width=2, line=outline(BRONZE)):
        p.path(oval_d(146, 142, 74, 74), "#000", line=False, opacity=.12)
        p.path(oval_d(100, 96, 30, 18, -40), WHITE, line=False, opacity=.18)
    K = "#2a2422"
    # a scorpion: claws up, body, segmented tail curling round to the sting
    p.stroke("M118,112 L104,98 L96,82 M138,112 L152,98 L160,82", K, 5)
    for s, x, y in ((-1, 96, 82), (1, 160, 82)):
        p.path(leaf_d((x, y + 4), (x - s * 8, y - 18), 12, bend=s * .25), K, line=False)
        p.path(leaf_d((x, y + 4), (x + s * 9, y - 15), 9, bend=-s * .25), K, line=False)
    legs = "".join("M%s,%s l%s,%s l%s,%s" % (f(128 + s * 8), f(y), f(s * 16), f(-4 + i * 3), f(s * 6), f(8))
                   for s in (-1, 1) for i, y in enumerate((118, 126, 134, 142)))
    p.stroke(legs, K, 2.4)
    p.path(oval_d(128, 126, 11, 20), K, line=False)
    tail = [(128, 146), (126, 162), (132, 176), (148, 180), (160, 168), (160, 152)]
    p.stroke(smooth(tail, closed=False), K, 12)
    p.stroke("".join("M%s,%s l3,-3" % (f(x - 4), f(y + 1)) for x, y in tail[1:-1]), "#5a4a44", 1.4)
    p.path(poly([(156, 150), (168, 140), (162, 154)]), K, line=False)
    p.stroke(arc_d(128, 124, 92, 92, 200, 260), WHITE, 3, .5)


@A("pavise", "Pavise", "items/shields/pavise", "shield", "a tall crossbowman's pavise standing on the ground on its prop, 3/4 view: a raised central ridge, painted per pale with a small generic escutcheon")
def pavise(p):
    p.shadow(128, 170, opacity=.16)
    p.path(poly([(176, 70), (214, 228), (204, 230), (168, 76)]), WOOD_D, width=2.2)
    W1, W2 = "#2f5e9e", "#efe6d2"
    d = smooth([(56, 30, 0), (90, 18), (128, 12), (166, 18), (200, 30, 0), (194, 226, 0), (62, 226, 0)], t=.7)
    p.path(d, W1)
    with p.clip(d):
        p.path(rect_d(128, 0, 90, 240), W2, line=False)
        p.path(rect_d(140, 0, 90, 240), "#000", line=False, opacity=.08)
    p.path(d, "none", line=outline(W1))
    rd = smooth([(116, 16, 0), (140, 16, 0), (138, 224, 0), (118, 224, 0)], t=0)
    p.path(rd, shade(W2, -.12), width=2.4)
    p.path(poly([(116, 16), (126, 16), (124, 224), (118, 224)]), shade(W2, .3), line=False)
    p.path(poly([(132, 16), (140, 16), (138, 224), (132, 224)]), shade(W2, -.3), line=False)
    p.path(rd, "none", line=outline("#6a4a30"), width=2.4)
    # a small painted escutcheon on the ridge: green with three gold roundels
    hs = smooth([(104, 96, 0), (152, 96, 0), (150, 128), (128, 152, 0), (106, 128)], t=.8)
    p.path(hs, "#3c6b3a", line=outline(GOLD), width=2.4)
    p.path(" ".join(oval_d(x, y, 6, 6) for x, y in ((117, 110), (139, 110), (128, 132))), GOLD, width=1.4)
    rim(p, smooth([(56, 30, 0), (90, 18), (128, 12), (166, 18), (200, 30, 0), (194, 226, 0), (62, 226, 0)], t=.7), "#6a4a30", 4)
    rivets(p, [(70, 40), (186, 40), (72, 214), (184, 214)], 2.6, IRON_L)
