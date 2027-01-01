"""mm_lighting_street_0.py -- lights (objects/lighting/...) and street furniture (objects/street/...).

Lights run through the ages so each reads of its era: rush/oil (Roman clay lamp, diya), candle (candle, candlestick,
candelabrum, lantern), kerosene (hurricane lamp, table lamp), gas (wall bracket, street lantern), electric (bulb,
lamps, searchlight). A lit lamp shows its light as flat translucent ovals (lightinglib.glow) or beams (light_cone).
Standing things are on GROUND with their soft shadow; hanging lamps hang from a ceiling stub (lightinglib.ceiling).
Signs carry no text and no country's sign faces: shapes, colours and generic pictograms only."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f, SIZE
from kitchenlib import lathe_d, vessel, band_d, ring, rim_ellipse, flat_ellipse, capsule_d, _ell, r_at, TILT
from householdlib import rod, eo, seg, hatch, dashed, dots_d, speckle, rpoly_d
from furniturelib import grain, leg
from vehiclelib import compact, bike_wheel, stamp
from lightinglib import (glow, light_cone, flame, fire, candle, cyl, turned, post, ceiling, chain_v, stripes, wire,
                         lattice, panes, pictogram_bus, cup, WAX, FLAME_OUT, FLAME_MID, FLAME_CORE, GLOW, LITGLASS, BRASS,
                         BRASS_D, IRON, STEEL, STEEL_D, GLASS, CLAY, STONE, PLASTER, POST_RED, POST_GREEN, WOOD,
                         WOOD_D, WOOD_L, WHITE, BLACK)

G = GROUND


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    def wrap(fn):
        def draw(p):
            fn(p); compact(p)
        return asset(id_, title, **meta)(draw)
    return wrap


def LI(id_, *a, **k): return A("objects/lighting/" + id_, *a, **k)
def ST(id_, *a, **k): return A("objects/street/" + id_, *a, **k)


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


# ==== flame and oil ==================================================================================================
@LI("candle", "Candle", word="candle", note="pillar candle, lit, with wax drips")
def candle_(p):
    p.shadow(128, 120)
    glow(p, 128, 62, 50, op=.13)
    candle(p, 128, 96, 226, 34, drips=((-.55, 30), (.25, 46), (.7, 18)), wick=9, flame_h=54)


@LI("candlestick", "Candlestick", "items/tools/candlestick", "candlestick", note="turned brass candlestick, drip pan, a white taper")
def candlestick(p):
    p.shadow(128, 128)
    glow(p, 128, 50, 40, op=.13)
    turned(p, [(196, 16), (204, 34), (214, 52), (222, 56), (226, 56)], BRASS)
    turned(p, [(122, 9), (128, 8), (136, 15), (144, 9), (170, 7), (180, 13), (188, 9), (198, 15)], BRASS)
    flat_ellipse(p, 128, 120, 32, 9, BRASS, thick=5)
    rim_ellipse(p, 128, 120, 32, 9, BRASS, inside=shade(BRASS, -.1))
    vessel(p, [(102, 14), (122, 12)], BRASS, open_=False)
    p.oval(128, 102, 14, 4.2, shade(BRASS, -.3))
    candle(p, 128, 66, 104, 10, wax="#f7f3ea", drips=((.3, 14),), wick=6, flame_h=30)


@LI("candelabrum", "Candelabrum", word="candlestick", note="five branches, front view")
def candelabrum(p):
    p.shadow(128, 120)
    xs = [40, 84, 128, 172, 216]
    cup_y = {40: 112, 84: 104, 128: 92, 172: 104, 216: 112}
    for x in xs:
        glow(p, x, cup_y[x] - 48, 20, op=.2, n=1)
    arm = BRASS
    p.tube("M40,%d C40,176 216,176 216,%d" % (cup_y[40] + 6, cup_y[216] + 6), arm, 7)
    p.tube("M84,%d C84,154 172,154 172,%d" % (cup_y[84] + 6, cup_y[172] + 6), arm, 7)
    for x in (40, 216):   # little scrolls under the outer arms
        s = 1 if x < 128 else -1
        p.tube("M%d,150 q%d,6 %d,-8" % (x + s * 6, s * 10, s * 4), arm, 4)
    turned(p, [(198, 14), (208, 28), (220, 46), (226, 48)], BRASS)
    turned(p, [(96, 8), (112, 12), (124, 7), (156, 7), (166, 12), (200, 15)], BRASS)
    def arm_top(p):
        cup(p, 0, 0, 8)
        candle(p, 0, -38, -4, 6.5, wax="#f7f3ea", wick=5, flame_h=22, drips=((.2, 8),))
    for x in xs:
        stamp(p, "cup", x, cup_y[x], arm_top)


@LI("lantern", "Lantern", "items/tools/lantern", "lantern", note="black iron hand lantern, four glass panes, a candle inside")
def lantern(p):
    p.shadow(128, 132)
    glow(p, 128, 148, 92, op=.11)
    iron = "#34383e"
    # glass and the candle inside
    p.rect(84, 100, 88, 100, LITGLASS)
    with p.clip(rect_d(84, 100, 88, 100)):
        glow(p, 128, 140, 40, col="#ffffff", op=.25, n=2)
        p.rect(164, 100, 10, 100, shade(LITGLASS, -.12), line=False)
    vessel(p, [(186, 16), (198, 16)], iron, open_=False)
    candle(p, 128, 150, 188, 9, wick=5, flame_h=28)
    # frame: posts, bars, the base and the hood
    for x in (84, 172):
        p.rect(x - 5, 94, 10, 112, iron, r=2)
    p.stroke(seg(84, 196, 172, 196), iron, 2)
    p.stroke(seg(96, 112, 110, 98) + seg(98, 128, 120, 106), WHITE, 2.4, .8)
    p.stroke(seg(140, 124, 158, 106), WHITE, 2.2, .6)
    p.path(poly([(70, 206), (186, 206), (180, 222), (76, 222)]), iron)
    p.rect(80, 220, 16, 6, iron, r=2); p.rect(160, 220, 16, 6, iron, r=2)
    p.path(poly([(72, 94), (184, 94), (176, 84), (80, 84)]), shade(iron, .1))
    p.path(poly([(84, 84), (172, 84), (140, 56), (116, 56)]), iron)
    with p.clip(poly([(84, 84), (172, 84), (140, 56), (116, 56)])):
        p.poly([(128, 50), (176, 90), (128, 90)], shade(iron, -.25), line=False)
        for x in (104, 128, 152):
            p.rect(x - 4, 70, 8, 5, "#1f2226", line=False, r=2)
    p.rect(112, 48, 32, 10, iron, r=3)
    p.circle(128, 32, 15, "none", line=outline(iron), width=9)
    p.circle(128, 32, 15, "none", line=iron, width=5)
    p.stroke(arc_d(128, 32, 15, 15, 200, 250), shade(iron, .5), 1.6)


@LI("hurricane-lamp", "Hurricane lamp", word="lantern", note="red tin kerosene storm lantern: globe, wire guard, side tubes, bail")
def hurricane(p):
    red = "#c33a2e"
    p.shadow(128, 140)
    glow(p, 128, 132, 78, op=.12)
    # tank, tubes, cap
    turned(p, [(176, 46), (184, 58), (200, 62), (216, 56), (224, 48)], red, top=shade(red, .12))
    # globe with its flame
    gd = smooth([(104, 88, 0), (152, 88, 0), (160, 106), (166, 134), (158, 166), (152, 178, 0), (104, 178, 0), (98, 166), (90, 134), (96, 106)])
    p.path(gd, LITGLASS, line="#a99a6a")
    with p.clip(gd):
        p.path(band_d([(88, 30), (134, 38), (178, 26)], 128, .45, 1.3), shade(LITGLASS, -.1), line=False)
        glow(p, 128, 150, 30, col="#ffffff", op=.28, n=2)
    p.rect(118, 166, 20, 10, BRASS, r=2)
    flame(p, 128, 168, 20, 40)
    p.stroke(seg(106, 118, 114, 102), WHITE, 3, .8)
    # wire guard over the globe
    for x0, xm in ((112, 102), (144, 154)):
        p.tube("M%s,90 Q%s,134 %s,176" % (x0, xm, x0), "#7a7e84", 2.5, width=1.4)
    p.tube("M128,90 L128,104", "#7a7e84", 2.5, width=1.4)
    p.oval(170, 196, 7, 6, BRASS)
    for x in (70, 186):
        post(p, x, 74, 192, 9, red)
    p.path(smooth([(70, 80, 0), (186, 80, 0), (174, 64), (128, 52), (82, 64)]), red)
    p.rect(60, 74, 136, 10, shade(red, -.12), r=4)
    p.path(smooth([(108, 56, 0), (148, 56, 0), (142, 42), (114, 42)]), shade(red, .1))
    with p.clip(smooth([(70, 80, 0), (186, 80, 0), (174, 64), (128, 52), (82, 64)])):
        p.stroke(seg(78, 74, 120, 60), shade(red, .4), 3, .7)
    # the wire bail
    p.tube("M66,78 C62,24 194,24 190,78", "#6a6e74", 3, width=1.6)
    p.rect(112, 24, 32, 9, WOOD, r=4)


@LI("oil-lamp", "Oil lamp (Roman)", "items/tools/oil-lamp", "lamp", note="mould-made clay lamp: discus with a filling hole, nozzle, ring handle")
def oil_lamp(p):
    clay = "#c27447"
    p.shadow(122, 200, h=12)
    glow(p, 204, 124, 40, op=.14)
    # ring handle at the back
    p.tube("M40,184 C14,180 14,140 46,150", clay, 11)
    body = smooth([(30, 178), (42, 156), (80, 144), (124, 144), (156, 150), (206, 156, 0), (214, 170), (206, 182, 0), (160, 190),
                   (130, 214), (112, 220), (70, 214), (38, 198)])
    p.path(body, clay)
    with p.clip(body):
        p.path(smooth([(40, 196), (90, 186), (140, 192), (180, 186), (220, 190), (220, 240), (30, 240)]), shade(clay, -.2), line=False)
        p.stroke(smooth([(40, 172), (80, 160), (124, 160), (150, 164)], closed=False), shade(clay, .3), 3, .7)
    p.rect(84, 216, 56, 10, shade(clay, -.1), r=3)
    # discus with its rings and filling hole
    p.oval(98, 160, 48, 13, shade(clay, -.08))
    p.oval(98, 161, 38, 9.5, shade(clay, .06), line=shade(clay, -.4), width=1.6)
    p.stroke(dots_d([(98 + 30 * math.cos(math.radians(a)), 161 + 7.5 * math.sin(math.radians(a))) for a in range(0, 360, 30)]), shade(clay, -.35), 3)
    p.oval(102, 162, 6, 2.6, "#3a2216", line=False)
    # nozzle, wick and flame
    p.oval(204, 162, 9, 4, "#3a2216", line=outline(clay), width=2)
    p.stroke("M204,163 l1,-6", "#2b2523", 3)
    flame(p, 205, 160, 22, 54, lean=3)


@LI("diya", "Diya", word="lamp", note="open clay oil lamp with a pinched spout, ghee and a cotton wick")
def diya(p):
    clay = "#c8643a"
    p.shadow(124, 190, h=12)
    glow(p, 204, 120, 38, op=.15)
    cx, cy = 116, 162
    rim = smooth([(cx - 84, cy), (cx - 60, cy - 20), (cx, cy - 26), (cx + 56, cy - 22), (cx + 92, cy - 8, 0), (cx + 60, cy + 18), (cx, cy + 24), (cx - 60, cy + 18)])
    bowl = smooth([(cx - 84, cy, 0), (cx + 92, cy - 8, 0), (cx + 66, cy + 26), (cx + 30, cy + 54), (cx, cy + 62), (cx - 34, cy + 58), (cx - 70, cy + 34)])
    p.path(bowl, clay)
    with p.clip(bowl):
        p.path(smooth([(cx + 20, cy), (cx + 100, cy), (cx + 80, cy + 80), (cx + 10, cy + 80)]), shade(clay, -.2), line=False)
        z = [(cx - 72 + i * 9, cy + 30 + (8 if i % 2 else 0)) for i in range(17)]
        p.stroke(smooth(z, closed=False, t=0), "#f6e3b4", 2.6)
        p.stroke(dots_d([(cx - 60 + i * 18, cy + 48 - abs(i - 3.5) * 1.2) for i in range(8)]), "#f6e3b4", 4)
    p.path(rim, shade(clay, .08))
    p.path(smooth([(cx - 72, cy + 2), (cx - 50, cy - 13), (cx, cy - 18), (cx + 50, cy - 14), (cx + 78, cy - 6, 0), (cx + 50, cy + 10), (cx, cy + 14), (cx - 50, cy + 12)]), "#e0a33c", line=shade("#e0a33c", -.35), width=1.6)
    p.oval(cx - 26, cy - 6, 16, 3.5, "#f6d27a", line=False, opacity=.8)
    # the cotton wick lies in the spout
    p.tube("M%s,%s Q%s,%s %s,%s" % (cx + 20, cy + 2, cx + 60, cy - 6, cx + 86, cy - 12), "#f3ecd8", 5, width=1.6)
    flame(p, cx + 88, cy - 12, 24, 60, lean=2)


@LI("kerosene-lamp", "Kerosene table lamp", word="lamp", note="glass font with oil, brass burner and wick knob, tall glass chimney")
def kerosene_lamp(p):
    p.shadow(128, 120)
    glow(p, 128, 76, 66, op=.11)
    turned(p, [(196, 18), (204, 32), (218, 44), (226, 46)], BRASS)
    turned(p, [(174, 10), (188, 12), (198, 18)], BRASS)
    font = [(116, 20), (124, 40), (142, 54), (162, 50), (178, 24)]
    d = lathe_d(font)
    p.path(d, "#d9ecf0", line="#8aa9b2")
    with p.clip(d):
        p.rect(60, 142, 140, 44, "#e7b04a", line=False, opacity=.8)
        p.stroke(arc_d(128, 142, 54, 7, 0, 180), "#c58d2c", 2)
        p.path(band_d(font, 128, -.75, -.5), WHITE, line=False, opacity=.7)
    p.path(d, "none", line="#8aa9b2")
    # burner and knob
    turned(p, [(100, 22), (108, 26), (120, 22)], BRASS)
    p.rect(150, 106, 10, 6, BRASS_D, r=1)
    p.circle(166, 109, 8, BRASS)
    p.circle(166, 109, 3, BRASS_D, line=False)
    # chimney with its flame
    ch = [(22, 13), (36, 14), (56, 18), (76, 26), (90, 24), (102, 18)]
    cd = lathe_d(ch)
    p.path(cd, LITGLASS, line="#a99a6a")
    with p.clip(cd):
        glow(p, 128, 88, 22, col="#ffffff", op=.3, n=2)
    p.stroke(smooth([(116, 96), (108, 80), (112, 62), (116, 36)], closed=False), WHITE, 3, .75)
    p.rect(116, 92, 24, 8, "#7a7e84", r=1)
    flame(p, 128, 94, 16, 34)


@LI("gas-lamp", "Gas lamp", word="lamp", note="wall gas bracket: backplate, tap, glowing mantle in a frosted tulip shade")
def gas_lamp(p):
    p.shadow(116, 190, h=11)
    # the wall it is fixed to: a short plastered pier
    p.rect(20, 14, 44, 214, PLASTER)
    p.rect(20, 14, 10, 214, shade(PLASTER, -.1), line=False)
    p.rect(14, 214, 56, 14, shade(PLASTER, -.15), r=2)
    glow(p, 172, 82, 64, col="#fff3c4", op=.16)
    # backplate, arm, tap
    p.oval(62, 156, 10, 22, BRASS)
    p.oval(62, 156, 5, 13, shade(BRASS, -.15), line=False)
    p.tube("M66,156 L140,156 C160,156 172,148 172,126", BRASS, 10)
    p.stroke("M70,151 L138,151", shade(BRASS, .45), 2, .9)
    p.rect(100, 144, 8, 24, BRASS_D, r=2)
    p.path(poly([(96, 140), (112, 140), (108, 146), (100, 146)]), BRASS)
    turned(p, [(112, 9), (122, 7), (128, 10)], BRASS, cx=172)
    sd = smooth([(146, 104, 0), (160, 116), (184, 116), (198, 104, 0), (210, 80), (216, 50, 0), (204, 56), (172, 60), (140, 56), (128, 50, 0), (134, 80)])
    p.path(sd, "#f8f3e4", line="#b8b09a", opacity=.85)
    with p.clip(sd):
        p.oval(172, 86, 22, 26, "#fffbe6", line=False, opacity=.8)
        p.path(band_d([(50, 44), (80, 38), (112, 18)], 172, .55, 1.3), "#e2dccb", line=False, opacity=.8)
    # the mantle (a glowing white sock) inside the frosted tulip shade
    p.path(smooth([(164, 112, 0), (180, 112, 0), (182, 96), (178, 76), (172, 70), (166, 76), (162, 96)]), "#fffbe8", line="#d9c98a", width=2)
    p.path(sd, "#f8f3e4", line=False, opacity=.3)
    p.path(sd, "none", line="#b8b09a")
    p.oval(172, 54, 44, 7, "#efe9d6", line="#b8b09a")
    p.stroke(smooth([(140, 66), (146, 90), (156, 106)], closed=False), WHITE, 3, .8)


@LI("miners-safety-lamp", "Miner's safety lamp", word="lamp", note="Davy lamp: brass oil pot, gauze cylinder round the flame, pillars, hook")
def miners_lamp(p):
    p.shadow(128, 110)
    glow(p, 128, 128, 48, op=.12)
    # the flame seen through the gauze
    gd = lathe_d([(78, 24), (176, 24)])
    p.path(gd, "#5c5e62")
    with p.clip(gd):
        glow(p, 128, 150, 22, op=.5, n=2)
        flame(p, 128, 172, 14, 36, line=False)
        hx = [seg(96 + i * 5, 70, 96 + i * 5, 184) for i in range(14)]
        hy = [seg(96, 76 + j * 5, 162, 76 + j * 5) for j in range(22)]
        p.stroke(" ".join(hx + hy), "#9aa0a6", 1.2, .85)
        p.path(band_d([(78, 24), (176, 24)], 128, .5, 1.3), "#2c2e31", line=False, opacity=.35)
    p.path(gd, "none", line="#3a3c40")
    # pot, rings, pillars, cap, hook
    turned(p, [(176, 36), (184, 38), (212, 38), (222, 34)], BRASS, top=shade(BRASS, .15))
    p.rect(88, 196, 80, 4, BRASS_D, line=False)
    for x in (92, 164):
        post(p, x, 66, 180, 6, BRASS)
    post(p, 128, 66, 78, 6, BRASS)
    flat_ellipse(p, 128, 70, 40, 11, BRASS, thick=7)
    turned(p, [(48, 9), (56, 12), (66, 12)], BRASS, top=shade(BRASS, .15))
    p.tube("M128,48 L128,38", BRASS_D, 4)
    p.circle(128, 26, 12, "none", line=outline(BRASS), width=8)
    p.circle(128, 26, 12, "none", line=BRASS, width=4)


@LI("torch-fire", "Torch", "items/tools/torch", note="pitch torch: a wooden stick, a tarred rag head bound with cord, burning")
def torch_fire(p):
    p.shadow(132, 90, h=8)
    glow(p, 120, 78, 54, col="#ffb84a", op=.12)
    rod(p, (136, 226), (122, 112), 13, WOOD, w1=15)
    head = rpoly_d([(110, 112), (138, 116), (140, 82), (104, 78)], 6)
    p.path(head, "#4a3a2c")
    with p.clip(head):
        p.stroke(seg(100, 90, 144, 96) + seg(100, 102, 144, 108), "#7a6046", 4)
        p.stroke(seg(104, 84, 140, 112), "#2c2219", 2, .7)
    fire(p, 121, 84, 58, 70, seed=3, lean=6)


@LI("flashlight", "Flashlight", word="torch", note="electric torch lying on the ground, beam shining to the right")
def flashlight(p):
    p.shadow(98, 150, y=G - 2, h=8)
    with rot(p, 98, 196, -14):
        light_cone(p, (166, 172), (166, 220), (236, 150), (236, 244), col="#fff4c6", op=.16)
        body = "#3d5f85"
        p.rect(20, 182, 104, 28, body, r=8)
        with p.clip(rect_d(20, 182, 104, 28, 8)):
            p.stroke(" ".join(seg(32 + i * 7, 182, 32 + i * 7, 210) for i in range(8)), shade(body, -.35), 2)
            p.rect(20, 184, 104, 6, shade(body, .35), line=False, opacity=.7)
        p.rect(90, 176, 16, 8, "#e0503a", r=3)
        head = poly([(122, 180), (148, 170), (160, 170), (160, 222), (148, 222), (122, 212)])
        p.path(head, STEEL)
        with p.clip(head):
            p.rect(120, 172, 50, 10, WHITE, line=False, opacity=.5)
        p.rect(156, 168, 10, 56, shade(STEEL, -.2), r=3)
        p.oval(166, 196, 5, 25, "#fff6cc", line="#c9b46a", width=2)
        p.rect(14, 186, 10, 20, "#2b2e33", r=3)


@LI("light-bulb", "Light bulb", word="light bulb", note="incandescent bulb standing on its screw cap, filament glowing")
def light_bulb(p):
    p.shadow(128, 90)
    glow(p, 128, 86, 86, ry=78, op=.11)
    gd = smooth([(102, 158, 0), (100, 140), (84, 124), (66, 94), (68, 58), (90, 30), (128, 18), (166, 30), (188, 58), (190, 94), (172, 124), (156, 140), (154, 158, 0)])
    p.path(gd, LITGLASS, line="#b7a66a")
    with p.clip(gd):
        p.oval(150, 60, 50, 70, shade(LITGLASS, -.06), line=False)
        glow(p, 128, 80, 40, col="#ffffff", op=.35, n=2)
    p.path(smooth([(84, 70), (94, 42), (118, 30)], closed=False), "none", line=WHITE, width=5)
    # stem, support wires, the coiled filament
    p.path(poly([(118, 158), (138, 158), (132, 124), (124, 124)]), "#eef3ef", line="#b7c2bd", width=1.5)
    p.stroke("M122,126 L106,86 M134,126 L150,86 M128,124 L128,74", "#9a8a66", 1.6)
    coil = [(106 + i * 4, 86 - (5 if i % 2 else 0)) for i in range(12)]
    p.stroke(poly(coil, closed=False), "#ff9b2e", 3.2)
    p.stroke(poly(coil, closed=False), "#fff1a8", 1.4)
    # screw cap
    cap = rect_d(102, 156, 52, 50, (2, 2, 6, 6))
    p.path(cap, "#c9ced4")
    with p.clip(cap):
        for y in range(160, 206, 10):
            p.path(smooth([(96, y), (160, y + 5), (160, y + 9), (96, y + 4)], t=0), shade("#c9ced4", -.25), line=False)
        p.rect(108, 150, 10, 60, WHITE, line=False, opacity=.45)
    p.path(cap, "none", line=outline("#c9ced4"))
    p.path(rect_d(110, 204, 36, 12, (0, 0, 6, 6)), "#2f3134")
    p.path(rect_d(120, 214, 16, 12, (0, 0, 6, 6)), "#b7914c")


@LI("table-lamp", "Table lamp", word="lamp", note="ceramic ginger-jar base, pleated fabric empire shade, lit")
def table_lamp(p):
    p.shadow(128, 140)
    light_cone(p, (60, 120), (196, 120), (36, 226), (220, 226), col="#fff1c2", op=.12, n=2)
    glow(p, 128, 32, 40, ry=14, op=.18, n=2)
    base = "#3f8f8a"
    turned(p, [(216, 30), (220, 34), (226, 36)], shade(base, -.2))
    jar = [(140, 18), (152, 36), (170, 46), (190, 44), (208, 32), (216, 26)]
    d = vessel(p, jar, base, open_=False)["d"]
    with p.clip(d):
        p.stroke(smooth([(80, 176), (110, 166), (128, 178), (146, 166), (176, 176)], closed=False), "#e9e2c8", 3)
        p.stroke(dots_d([(96 + i * 16, 190) for i in range(5)]), "#e9e2c8", 5)
    post(p, 128, 120, 142, 7, BRASS)
    # the shade
    shd = smooth([(84, 38, 0), (172, 38, 0), (212, 120, 0), (192, 128), (128, 132), (64, 128), (44, 120, 0)], t=.6)
    p.path(shd, "#f4dfaa")
    with p.clip(shd):
        p.path(poly([(150, 30), (180, 30), (230, 140), (180, 140)]), shade("#f4dfaa", -.12), line=False)
        p.stroke(" ".join(seg(84 + i * 8, 38, 44 + i * 16.8, 130) for i in range(1, 11)), shade("#f4dfaa", -.25), 1.4, .7)
    p.path(shd, "none", line=outline("#f4dfaa"))
    p.oval(128, 38, 44, 7, "#fff6d8", line=outline("#f4dfaa"), width=2)
    p.stroke(arc_d(128, 122, 84, 9, 10, 170), "#c99a4a", 3)


@LI("desk-lamp", "Desk lamp", "items/modern/furniture/desk-lamp", "lamp", note="balanced-arm desk lamp with springs, light falling on the desk")
def desk_lamp(p):
    col = "#2e6f9e"
    p.shadow(130, 210, h=9)
    light_cone(p, (161, 126), (226, 96), (136, 226), (244, 226), col="#fff3c4", op=.15)
    p.path(rect_d(32, 208, 92, 18, 8), col)
    p.oval(78, 208, 46, 8, shade(col, .2))
    p.rect(68, 196, 20, 14, shade(col, -.2), r=3)
    joints = [(78, 196), (108, 104), (184, 66)]
    for (a, b), off in ((joints[:2], 8), (joints[1:], 8)):
        nx, ny = -(b[1] - a[1]), b[0] - a[0]
        L = math.hypot(nx, ny); nx, ny = nx / L * off, ny / L * off
        p.tube(seg(a[0] + nx, a[1] + ny, b[0] + nx, b[1] + ny), "#c3cad1", 4, width=1.6)
        p.tube(seg(a[0] - nx, a[1] - ny, b[0] - nx, b[1] - ny), "#c3cad1", 4, width=1.6)
    # springs beside the lower arm
    pts = [(86 + (98 - 86) * t + (4 if i % 2 else -4), 186 + (126 - 186) * t) for i, t in enumerate([j / 16 for j in range(17)])]
    p.stroke(poly(pts, closed=False), "#6b7076", 1.8)
    for x, y in joints: p.circle(x, y, 7, shade(col, -.1))
    # the head: a cone opening down to the right
    with rot(p, 196, 92, -25):
        hd = smooth([(178, 64, 0), (192, 64, 0), (198, 74), (222, 108, 0), (150, 108, 0), (172, 74)], t=.6)
        p.path(hd, col)
        with p.clip(hd):
            p.poly([(186, 60), (230, 60), (230, 112), (196, 112)], shade(col, -.2), line=False)
            p.stroke(seg(176, 76, 160, 102), shade(col, .45), 3, .8)
        p.oval(186, 108, 36, 7, "#fff6cc", line=outline(col), width=2.4)


@LI("floor-lamp", "Floor lamp", "items/modern/furniture/floor-lamp", "lamp", note="tall standard lamp: weighted disc base, long slim pole, small linen drum shade")
def floor_lamp(p):
    p.shadow(128, 96)
    glow(p, 128, 40, 50, ry=32, op=.11)
    metal = "#3a3d42"
    flat_ellipse(p, 128, 216, 36, 9, shade(metal, .15), thick=8, edge=metal)
    post(p, 128, 56, 214, 5, "#b39556")
    p.rect(124, 150, 8, 7, "#8a7443", r=2, width=2)
    lin = "#efe6d2"
    sd = smooth([(96, 20, 0), (160, 20, 0), (160, 58, 0)] + _ell(128, 58, 32, 7, 0, 180)[1:-1] + [(96, 58, 0)])
    p.path(sd, lin)
    with p.clip(sd):
        p.rect(144, 10, 20, 60, shade(lin, -.1), line=False)
        p.rect(96, 10, 14, 60, WHITE, line=False, opacity=.35)
    p.oval(128, 20, 32, 6, "#fff8e2", line=outline(lin), width=2)
    p.stroke(arc_d(128, 55, 32, 7, 5, 175), shade(lin, -.22), 2)
    p.tube("M136,64 L136,82", "#c9b46a", 1.4, width=1)
    p.circle(136, 84, 2.6, BRASS, width=1.2)


@LI("stained-glass-lamp", "Stained-glass lamp", word="lampshade", note="leaded coloured-glass dome shade on a bronze base, lit")
def stained_glass_lamp(p):
    p.shadow(128, 124)
    glow(p, 128, 84, 100, ry=60, op=.1, n=2)
    bronze = "#7a5a34"
    turned(p, [(204, 22), (212, 40), (222, 50), (226, 50)], bronze)
    turned(p, [(116, 8), (150, 9), (176, 12), (196, 18), (206, 24)], bronze)
    # the dome, built from rows of cells
    cx, top, bot = 128, 32, 120
    def r(y):
        t = (y - top) / (bot - top)
        return 96 * math.sqrt(max(0, t * (2 - t * .9))) + 6
    rows = [top + 2, 50, 70, 92, 108, bot]
    cols_ = ["#e3a33a", "#3f8f52", "#c4462f", "#e8c455", "#2f6f9a", "#5aa565", "#d9772b"]
    R = random.Random(4)
    dome = smooth([(cx - r(bot), bot, 0)] + [(cx - r(y), y) for y in (100, 76, 54, 38)] + [(cx - 12, top, 0), (cx + 12, top, 0)]
                  + [(cx + r(y), y) for y in (38, 54, 76, 100)] + [(cx + r(bot), bot, 0)] + _ell(cx, bot, r(bot), 10, 0, 180)[1:-1])
    p.path(dome, "#e3a33a", line="#3a2a1a")
    leads = []
    with p.clip(dome):
        for i, (y0, y1) in enumerate(zip(rows, rows[1:])):
            n = 4 + i * 2
            for j in range(n):
                a0, a1 = -90 + 180 * j / n, -90 + 180 * (j + 1) / n
                if i % 2: a0, a1 = a0 + 90 / n, a1 + 90 / n
                pts = []
                for y, aa in ((y0, a0), (y0, a1), (y1, a1), (y1, a0)):
                    sag = 10 * (1 - abs(aa) / 90) * (y - top) / (bot - top)
                    pts.append((cx + r(y) * math.sin(math.radians(aa)), y + sag))
                c = cols_[R.randrange(len(cols_))] if i != 4 else "#2f6f9a"
                p.poly(pts, c, line="#3a2a1a", width=2)
        p.path(smooth([(cx + 40, 20), (cx + 130, 60), (cx + 120, 140), (cx + 50, 140)]), "#000000", line=False, opacity=.14)
        p.path(smooth([(cx - 70, 70), (cx - 50, 50), (cx - 30, 60), (cx - 54, 96)]), WHITE, line=False, opacity=.22)
    p.path(dome, "none", line="#3a2a1a")
    p.circle(cx, top - 3, 8, bronze)


@LI("lava-lamp", "Lava lamp", word="lamp", note="tapered glass bottle of purple liquid with orange wax blobs on a cone base")
def lava_lamp(p):
    p.shadow(128, 104)
    glow(p, 128, 104, 64, ry=84, col="#d47cff", op=.08)
    chrome = "#c9ced4"
    turned(p, [(148, 22), (226, 46)], chrome, sheen=None) if False else turned(p, [(148, 22), (226, 46)], chrome)
    gl = [(48, 14), (70, 22), (104, 34), (130, 32), (150, 24)]
    d = lathe_d(gl)
    liq = "#7a3fc0"
    p.path(d, liq, line="#4a2478")
    with p.clip(d):
        p.path(band_d(gl, 128, .45, 1.3), shade(liq, -.2), line=False)
        wax = "#ff8a3a"
        for cx, cy, rx, ry in ((132, 140, 30, 12), (120, 116, 13, 16), (138, 88, 10, 12), (124, 64, 7, 8), (142, 126, 8, 7)):
            p.oval(cx, cy, rx, ry, wax, line=shade(wax, -.3), width=1.6)
            p.oval(cx - rx * .35, cy - ry * .35, rx * .3, ry * .25, "#ffd0a0", line=False, opacity=.8)
        p.path(band_d(gl, 128, -.7, -.45), WHITE, line=False, opacity=.35)
    p.path(d, "none", line="#4a2478")
    turned(p, [(28, 10), (50, 15)], chrome, top=shade(chrome, .2))


@LI("chandelier", "Chandelier", "items/furniture/chandelier", "chandelier", note="gilt chandelier: six candle arms, crystal swags and drops, hung on a chain")
def chandelier(p):
    gilt = "#d0a542"
    y0 = ceiling(p, 128)
    chain_v(p, 128, y0, 56, BRASS_D)
    arms = [(30, 120), (72, 132), (184, 132), (226, 120), (98, 96), (158, 96)]
    for x, y in arms:
        glow(p, x, y - 40, 17, op=.2, n=1)
    # back arms first (upper tier), then the column, then the front arms
    for x, y in arms[4:]:
        s = 1 if x > 128 else -1
        p.tube("M128,110 C%s,112 %s,%s %s,%s" % (128 + s * 22, x, y + 26, x, y + 6), gilt, 6)
    turned(p, [(56, 8), (96, 9), (118, 19), (140, 11), (172, 5)], gilt)
    for x, y in arms[:4]:
        s = 1 if x > 128 else -1
        p.tube("M128,150 C%s,160 %s,%s %s,%s" % (128 + s * 50, x, y + 34, x, y + 6), gilt, 6)
    # crystal swags between neighbouring arms, drops under each cup
    cryst = "#e4f1f6"
    order = [(30, 120), (72, 132), (128, 146), (184, 132), (226, 120)]
    beads = []
    for (xa, ya), (xb, yb) in zip(order, order[1:]):
        for i in range(1, 5):
            t = i / 5
            beads.append((xa + (xb - xa) * t, ya + 10 + (yb - ya) * t + 16 * math.sin(math.pi * t)))
    p.stroke(dots_d(beads), "#8fb3c2", 5.4)
    p.stroke(dots_d(beads), cryst, 3.2)
    def arm_top(p):
        cup(p, 0, 0, 6, gilt)
        candle(p, 0, -28, -2, 5, wax="#f7f3ea", wick=4, flame_h=18)
    def arm_drop(p):
        arm_top(p)
        p.path("M0,10 Q6,22 0,30 Q-6,22 0,10 Z", cryst, line="#7fa3b2", width=1.6)
    for x, y in arms:
        if (x, y) in arms[4:]: stamp(p, "top", x, y, arm_top)
        else: stamp(p, "drop", x, y, arm_drop)
    p.path(smooth([(128, 172, 0), (138, 196), (128, 216, 0), (118, 196)]), cryst, line="#7fa3b2", width=2)
    p.stroke("M124,186 l3,-6", WHITE, 2)


@LI("paper-lantern", "Paper lantern", word="lantern", note="round red paper lantern on a cord, ribbed, gold caps and a tassel, lit")
def paper_lantern(p):
    red = "#d63a2c"
    y0 = ceiling(p, 128, w=30)
    p.stroke(seg(128, y0, 128, 44), "#3a2a1a", 2.4)
    glow(p, 128, 122, 112, ry=92, col="#ff8a4a", op=.09)
    body = oval_d(128, 122, 92, 74)
    p.path(body, red)
    with p.clip(body):
        p.oval(128, 122, 72, 66, shade(red, .22, .05), line=False)
        p.oval(128, 118, 40, 46, "#ff9a60", line=False, opacity=.5)
        ribs = " ".join(arc_d(128, 122, 92 * k, 74, -90, 90) for k in (.2, .45, .7, .9)) + " " + " ".join(arc_d(128, 122, 92 * k, 74, 90, 270) for k in (.2, .45, .7, .9))
        p.stroke(ribs + " M128,40 L128,204", shade(red, -.3), 1.8, .85)
    p.path(body, "none", line=outline(red))
    gold = "#e2b33f"
    p.path(rect_d(98, 42, 60, 14, 3), "#2b2522")
    p.rect(98, 52, 60, 4, gold, line=False)
    p.path(rect_d(98, 188, 60, 14, 3), "#2b2522")
    p.rect(98, 188, 60, 4, gold, line=False)
    p.stroke(seg(128, 202, 128, 214), gold, 3)
    p.circle(128, 214, 5, gold, width=2)
    tas = smooth([(122, 218, 0), (134, 218, 0), (138, 244, 0), (118, 244, 0)], t=.4)
    p.path(tas, red)
    p.stroke(" ".join(seg(121 + i * 3.5, 222, 120 + i * 4, 242) for i in range(5)), shade(red, -.35), 1.2)


@LI("andon", "Andon", "items/furniture/andon", "lantern", note="Japanese floor lamp: dark wooden frame, paper panels lit from within")
def andon(p):
    p.shadow(132, 148)
    glow(p, 132, 120, 96, op=.1)
    wood = "#5a3a22"
    paper = "#fbefcf"
    x, y, w, h, dx, dy = 76, 52, 96, 154, 24, 14
    p.path(poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)]), shade(paper, -.12))
    p.path(rect_d(x, y, w, h), paper)
    glow(p, x + w / 2, y + h * .55, 34, col="#ffffff", op=.3, n=2)
    # kumiko grid on the front and side
    p.stroke(" ".join([seg(x + w / 3, y, x + w / 3, y + h), seg(x + 2 * w / 3, y, x + 2 * w / 3, y + h)]
                      + [seg(x, y + h * k, x + w, y + h * k) for k in (.25, .5, .75)]), wood, 2.4)
    p.stroke(" ".join([seg(x + w + dx / 2, y - dy / 2, x + w + dx / 2, y + h - dy / 2)]
                      + [seg(x + w, y + h * k, x + w + dx, y + h * k - dy) for k in (.25, .5, .75)]), wood, 2)
    # frame: corner posts, top and bottom rails
    for xx, yy in ((x, y), (x + w, y), (x + w + dx, y - dy)):
        p.rect(xx - 4, yy - 6, 8, h + 30 if xx != x + w + dx else h + 22, wood, r=1)
    p.path(poly([(x - 6, y), (x + w + 6, y), (x + w + dx + 6, y - dy), (x + dx - 6, y - dy)]), "none", line=wood, width=6)
    p.rect(x - 6, y + h - 4, w + 12, 9, wood)
    p.path(poly([(x + w + 6, y + h - 4), (x + w + dx + 6, y + h - dy - 4), (x + w + dx + 6, y + h - dy + 5), (x + w + 6, y + h + 5)]), shade(wood, -.2))
    # the carrying handle
    p.tube("M%s,%s L%s,%s L%s,%s L%s,%s" % (x + 14, y - 4, x + 20, y - 34, x + w + dx - 20, y - 34 - dy * .5, x + w + dx - 12, y - dy - 4), wood, 6)


@LI("stone-lantern", "Stone lantern", "items/furniture/stone-lantern", "lantern", note="Japanese garden lantern (toro): base, post, fire box, curled roof, jewel")
def stone_lantern(p):
    st = "#a8a597"
    p.shadow(128, 170, h=12)
    def slab(y, h, w, col=st):
        p.rect(128 - w / 2, y, w, h, col, r=2)
        p.rect(128 + w / 2 - w * .22, y + 1.5, w * .22 - 1.5, h - 3, shade(col, -.15), line=False)
    slab(208, 18, 120)
    p.path(smooth([(100, 210, 0), (156, 210, 0), (152, 192), (104, 192)], t=.5), st)
    post_d = rect_d(110, 146, 36, 50)
    p.path(post_d, st)
    p.rect(134, 148, 10, 46, shade(st, -.15), line=False)
    for yy in (158, 180): p.stroke(seg(110, yy, 146, yy), shade(st, -.3), 2)
    p.path(smooth([(82, 148, 0), (174, 148, 0), (164, 132), (92, 132)], t=.5), st)
    # the fire box with its lit window
    p.rect(92, 92, 72, 42, st, r=2)
    p.rect(152, 94, 10, 38, shade(st, -.15), line=False)
    glow(p, 128, 112, 28, op=.22, n=2)
    p.rect(112, 100, 32, 28, "#ffe08a", line=shade(st, -.45), width=2.4)
    p.stroke(seg(128, 100, 128, 128), shade(st, -.45), 2.4)
    # roof with its curled corners and jewel finial
    roof = smooth([(26, 90, 0), (40, 92), (72, 92), (184, 92), (216, 92), (230, 90, 0), (220, 84), (178, 72), (140, 56), (128, 52), (116, 56), (78, 72), (36, 84)], t=.7)
    p.path(roof, st)
    with p.clip(roof):
        p.path(poly([(128, 48), (240, 88), (240, 100), (128, 100)]), shade(st, -.15), line=False)
        p.stroke(seg(128, 54, 128, 92), shade(st, -.3), 2)
    p.path(smooth([(28, 90, 0), (230, 90, 0), (222, 96), (34, 96)], t=.4), shade(st, -.22))
    p.path(smooth([(116, 56, 0), (140, 56, 0), (138, 46), (118, 46)], t=.4), st)
    p.path(smooth([(128, 14, 0), (138, 26), (142, 38), (128, 48), (114, 38), (118, 26)]), st)
    speckle(p, roof, (40, 60, 220, 94), 18, 3, "#6f8a4c", seed=3, op=.8)
    speckle(p, rect_d(68, 208, 120, 18, 2), (68, 208, 188, 226), 9, 3, "#6f8a4c", seed=5, op=.8)


@LI("jack-o-lantern", "Jack-o'-lantern", word="lantern", note="carved pumpkin with a candle glowing through its face")
def jack_o_lantern(p):
    orange = "#e8822a"
    p.shadow(128, 200, h=12)
    glow(p, 128, 150, 118, ry=88, col="#ffb340", op=.1, n=2)
    lobes = [(128, 150, 50, 74), (88, 152, 44, 70), (168, 152, 44, 70), (56, 154, 34, 62), (200, 154, 34, 62)]
    for cx, cy, rx, ry in sorted(lobes, key=lambda l: -abs(l[0] - 128)):
        k = -.12 * abs(cx - 128) / 72
        p.oval(cx, cy, rx, ry, shade(orange, k))
    p.path(smooth([(122, 82, 0), (134, 82, 0), (140, 60), (150, 46, 0), (142, 42), (126, 56)]), "#6d7a2e")
    p.stroke(smooth([(80, 120), (84, 108), (96, 100)], closed=False), shade(orange, .4), 4, .7)
    inner = "#ffd34a"
    for pts in ([(72, 140), (106, 140), (90, 112)], [(150, 140), (184, 140), (166, 112)], [(118, 158), (138, 158), (128, 144)]):
        p.poly(pts, inner, line="#8a3a10", width=2.4)
    mouth = [(64, 170), (80, 180), (90, 172), (104, 186), (118, 176), (128, 190), (140, 176), (152, 186), (166, 172), (176, 180), (194, 170),
             (184, 200), (164, 192), (150, 206), (138, 196), (128, 208), (116, 196), (104, 206), (92, 192), (74, 200)]
    p.poly(mouth, inner, line="#8a3a10", width=2.4)
    p.oval(128, 196, 28, 6, "#fff3b8", line=False, opacity=.8)


@LI("searchlight", "Searchlight", word="spotlight", note="big drum lamp with a wide lens, trunnions in a yoke on a turntable, beam up to the right")
def searchlight(p):
    col = "#5a6448"
    p.shadow(112, 150, h=10)
    light_cone(p, (131, 52), (175, 146), (198, 12), (246, 112), col="#fff4c8", op=.17)
    # pedestal, turntable, yoke
    p.path(poly([(72, 226), (152, 226), (138, 186), (86, 186)]), shade(col, -.12))
    p.path(flat_ellipse(p, 112, 182, 50, 11, col, thick=6), col)
    p.path(poly([(74, 182), (90, 182), (100, 120), (82, 116)]), shade(col, -.25))
    with rot(p, 116, 116, -25):
        drum = rect_d(66, 64, 76, 104, (16, 2, 2, 16))
        p.path(drum, col)
        with p.clip(drum):
            p.rect(60, 66, 90, 16, shade(col, .3), line=False, opacity=.8)
            p.rect(60, 146, 90, 22, shade(col, -.25), line=False)
            p.rect(88, 60, 6, 110, shade(col, -.15), line=False)
        p.rect(56, 92, 14, 48, shade(col, -.25), r=4)
        p.rect(140, 58, 14, 116, shade(col, .08), r=4)
        p.oval(156, 116, 16, 54, "#fff6cc", line="#b9a65e", width=2.5)
        p.oval(156, 116, 10, 36, "#ffffff", line=False, opacity=.7)
        p.stroke(arc_d(156, 116, 11, 44, -80, 60), "#e0d08a", 2)
    p.path(poly([(140, 182), (154, 182), (142, 118), (128, 120)]), col)
    p.circle(116, 116, 11, shade(col, -.2))
    p.circle(116, 116, 4, STEEL, line=False)


@LI("lighthouse-lens", "Fresnel lens", word="lighthouse", note="beehive of stepped glass prisms in a brass frame, bull's-eye panel, on a pedestal")
def fresnel(p):
    p.shadow(128, 140)
    glow(p, 128, 118, 108, ry=96, op=.09)
    brass = BRASS
    pr = [(32, 30), (48, 52), (72, 70), (100, 78), (124, 80), (148, 78), (172, 70), (190, 58)]
    d = lathe_d(pr, tilt=.12)
    p.path(d, "#cfe6ea", line="#6e8f96")
    with p.clip(d):
        ys = [36, 44, 52, 60, 68, 76, 84, 96, 140, 152, 162, 172, 182]
        for i, y in enumerate(ys):
            r = r_at(pr, y) * 1.1
            p.path(smooth([(128 - r, y), (128 + r, y), (128 + r, y + 5), (128 - r, y + 5)], t=0), "#9cc6cf" if i % 2 else "#e6f4f6", line=False)
        p.path(band_d(pr, 128, .45, 1.3, tilt=.12), "#7fa9b3", line=False, opacity=.35)
        # the bull's-eye panel: concentric rings
        for k, c in ((40, "#a8d0d8"), (30, "#e9f6f8"), (20, "#a8d0d8"), (10, "#fff8d0")):
            p.oval(128, 118, k, k * .9, c, line="#6e8f96", width=1.4)
        glow(p, 128, 118, 14, col="#ffffff", op=.5, n=2)
        p.stroke(" ".join(seg(128 + 80 * math.sin(math.radians(a)), 20, 128 + 80 * math.sin(math.radians(a)), 200) for a in (-62, -26, 26, 62)), brass, 4)
        p.stroke(seg(40, 96, 216, 96) + seg(40, 140, 216, 140), brass, 4)
    p.path(d, "none", line=BRASS_D)
    turned(p, [(20, 12), (32, 30)], brass, tilt=.2)
    p.circle(128, 16, 6, brass)
    ci = "#3d4147"
    cyl(p, 128, 200, 224, 36, ci, tilt=.15)
    flat_ellipse(p, 128, 192, 62, 9, shade(ci, .2), thick=7, edge=ci)
    p.rect(118, 206, 20, 10, "#9aa0a6", r=2, width=2)


# ==== street ==========================================================================================================
@ST("traffic-light", "Traffic light", "items/modern/street/traffic-light", "traffic light", note="three-aspect signal head on a pole: red lit, amber and green dark")
def traffic_light(p):
    pole = "#8d969f"
    p.shadow(128, 70)
    post(p, 128, 150, 226, 14, pole)
    p.rect(118, 214, 20, 12, shade(pole, -.2), r=2)
    p.rect(82, 22, 92, 156, "#2b2e33", r=6)
    p.rect(96, 16, 64, 156, "#3a3e44", r=10)
    for i, (c, lit) in enumerate((("#e8382c", True), ("#f2a31d", False), ("#2fae5a", False))):
        y = 48 + i * 50
        if lit: glow(p, 128, y, 34, col="#ff6a4a", op=.2, n=2)
        p.circle(128, y, 19, c if lit else shade(c, -.45), line="#15171a")
        if lit:
            p.circle(128, y, 12, shade(c, .35), line=False)
        p.circle(122, y - 7, 4, WHITE, line=False, opacity=.55 if lit else .25)
        p.path("M%s,%s A24,24 0 0 1 %s,%s L%s,%s A20,20 0 0 0 %s,%s Z" % (104, y - 2, 152, y - 2, 148, y - 2, 108, y - 2), "#2b2e33", width=1.6)


@ST("street-lamp", "Street lamp", "items/modern/street/street-lamp", "street lamp", note="modern steel column, curved outreach arm, flat LED head lighting the road")
def street_lamp(p):
    col = "#7b858f"
    p.shadow(116, 190, h=9)
    light_cone(p, (148, 44), (214, 42), (100, 228), (246, 228), col="#fff4c8", op=.11)
    post(p, 62, 40, 226, 12, col, w1=16)
    p.rect(50, 196, 24, 30, shade(col, -.15), r=3)
    p.tube("M62,46 C62,22 92,18 140,30", col, 9)
    hd = smooth([(132, 28, 0), (214, 30), (226, 38, 0), (216, 46), (150, 44, 0), (132, 38)], t=.5)
    p.path(hd, shade(col, -.12))
    with p.clip(hd):
        p.rect(130, 26, 100, 6, shade(col, .4), line=False, opacity=.8)
    p.path(smooth([(150, 44, 0), (214, 46, 0), (204, 50), (156, 50)], t=.3), "#fff6d0", line="#b9a65e", width=1.6)


@ST("gas-street-lamp", "Gas street lamp", "items/modern/street/heritage-lamp", "streetlight", note="tall fluted cast-iron post with a ladder bar and a crowned glass lantern, gaslit")
def gas_street_lamp(p):
    iron = "#2f3b36"
    p.shadow(128, 84)
    glow(p, 128, 66, 50, col="#ffe08a", op=.13)
    turned(p, [(188, 10), (198, 15), (212, 22), (220, 26), (226, 27)], iron)
    pd = turned(p, [(98, 5), (130, 6), (190, 9)], iron)
    with p.clip(pd):
        p.stroke(" ".join(seg(125 + i * 3, 98, 124.5 + i * 3.5, 190) for i in range(3)), shade(iron, .35), 1.3)
    for y in (130, 168): p.rect(118, y, 20, 6, shade(iron, .1), r=2)
    # the ladder bar
    p.tube("M102,104 L154,104", iron, 5)
    for x in (102, 154): p.circle(x, 104, 4.5, iron)
    # lantern: base, tapering glass, crown roof, finial
    p.path(poly([(112, 98), (144, 98), (150, 90), (106, 90)]), iron)
    gd = poly([(110, 90), (146, 90), (158, 52), (98, 52)])
    p.path(gd, LITGLASS)
    with p.clip(gd):
        p.poly([(128, 90), (146, 90), (158, 52), (128, 52)], shade(LITGLASS, -.08), line=False)
        glow(p, 128, 72, 16, col="#ffffff", op=.4, n=2)
        p.oval(128, 76, 5, 7, "#fffbe8", line=False)
    p.stroke(seg(119, 90, 114, 52) + seg(137, 90, 142, 52), iron, 2.6)
    p.path(gd, "none", line=outline(iron))
    p.stroke(seg(104, 86, 110, 58), WHITE, 2.2, .6)
    p.path(poly([(92, 52), (164, 52), (156, 45), (100, 45)]), iron)
    p.path(smooth([(100, 45, 0), (156, 45, 0), (146, 34), (128, 29), (110, 34)]), iron)
    p.stroke(seg(112, 41, 124, 33), shade(iron, .4), 2)
    p.path(smooth([(128, 18, 0), (132, 29), (124, 29)]), iron)


@ST("post-box", "Post box", "items/modern/street/post-box", "letterbox", note="plain red cylindrical post box: flat-domed top, slot, door, short grey base")
def post_box(p):
    red = POST_RED
    p.shadow(128, 116)
    cyl(p, 128, 206, 222, 50, "#8d969f")
    body = [(60, 46), (210, 46)]
    d = vessel(p, body, red, open_=False)["d"]
    with p.clip(d):
        p.path(rect_d(96, 116, 64, 70, 6), shade(red, -.06), line=outline(red), width=2)
        p.circle(150, 152, 3.5, "#c9ced4", width=1.4)
    p.rect(102, 88, 52, 7, "#1e1a1a", r=3)
    p.path(smooth([(82, 62, 0), (174, 62, 0), (170, 50), (150, 42), (128, 40), (106, 42), (86, 50)]), shade(red, .06))
    p.oval(106, 50, 12, 4, shade(red, .4), rot=-12, line=False, opacity=.8)


@ST("letterbox", "Mailbox", "items/modern/garden/letterbox", "letterbox", note="rural tunnel mailbox on a wooden post, its flag raised")
def mailbox(p):
    p.shadow(124, 110)
    beam_ = rect_d(116, 126, 20, 100)
    p.path(beam_, WOOD)
    grain(p, beam_, 116, 126, 136, 226, WOOD_D, n=2, vertical=True)
    p.rect(98, 120, 56, 10, WOOD_D, r=2)
    grey = "#9aa3ab"
    # tunnel box, side view facing left with its door
    side = smooth([(40, 122, 0), (40, 72), (60, 50), (186, 50, 0), (210, 50), (214, 72), (214, 122, 0)], t=.6)
    p.path(side, grey)
    with p.clip(side):
        p.rect(30, 56, 190, 10, shade(grey, .4), line=False, opacity=.8)
        p.rect(30, 104, 190, 20, shade(grey, -.15), line=False)
        p.stroke(seg(70, 50, 70, 122) + seg(180, 50, 180, 122), shade(grey, -.25), 1.6)
    p.path(side, "none", line=outline(grey))
    door = smooth([(34, 124, 0), (34, 72), (46, 52), (58, 48, 0), (58, 124, 0)], t=.6)
    p.path(door, shade(grey, -.08))
    p.rect(26, 80, 10, 14, STEEL_D, r=2)
    # flag
    red = "#d8372c"
    p.rect(196, 54, 8, 56, red, r=2)
    p.path(rect_d(196, 30, 34, 26, 3), red)
    p.circle(200, 104, 4, STEEL_D, width=1.4)


@ST("phone-box", "Phone box", "items/modern/street/phone-box", "phone box", note="red telephone kiosk: low pitched roof, a header with a handset pictogram, tall glass panes")
def phone_box(p):
    red = "#cf2a22"
    p.shadow(132, 160)
    x0, x1, dx, dy = 70, 176, 18, 10
    p.rect(x0 - 6, 214, x1 - x0 + dx + 12, 12, "#8d969f", r=2)
    # side (in 3/4), front frame
    side = poly([(x1, 54), (x1 + dx, 54 - dy), (x1 + dx, 214 - dy), (x1, 214)])
    p.path(side, shade(red, -.2))
    p.poly([(x1 + 4, 92), (x1 + dx - 4, 92 - dy * .8), (x1 + dx - 4, 200 - dy * .8), (x1 + 4, 200)], "#9fb9c4", line=shade(red, -.5), width=2)
    p.rect(x0, 54, x1 - x0, 160, red)
    # the door: two tall panes, a dim phone behind, a handle
    with p.clip(rect_d(82, 90, 82, 112)):
        p.rect(82, 90, 82, 112, "#bcd3dc", line=False)
        p.rect(112, 120, 22, 30, "#2b2e33", r=2, width=1.6)
        p.stroke(seg(118, 156, 118, 170), "#2b2e33", 2)
    p.rect(82, 90, 82, 112, "none", line=shade(red, -.5), width=3)
    p.stroke(seg(123, 90, 123, 202), red, 6)
    p.stroke(seg(91, 128, 109, 104) + seg(132, 128, 150, 104), WHITE, 2.6, .7)
    p.rect(154, 146, 5, 22, "#cfcac0", r=1, line="#5a5752", width=1.2)
    # header with a handset pictogram
    p.rect(84, 62, 78, 20, "#fbf3d8", r=2, line=shade(red, -.45), width=2)
    hs = "#2b2e33"
    p.stroke("M108,68 Q123,62 138,68", hs, 3.4)
    p.rect(102, 66, 10, 9, hs, r=3, line=False)
    p.rect(134, 66, 10, 9, hs, r=3, line=False)
    # low pitched roof
    p.path(poly([(x0 - 6, 54), (x1 + 6, 54), (x1 + dx + 4, 54 - dy), (x1 + dx - 2, 40), (x0 + 10, 40)]), shade(red, .1))
    p.path(poly([(x0 - 6, 54), (x1 + 6, 54), (x1 - 4, 42), (x0 + 4, 42)]), red)


@ST("fire-hydrant", "Fire hydrant", "items/modern/street/hydrant", note="pillar hydrant, front view: bonnet, pentagon nut, side outlets with chained caps")
def fire_hydrant(p):
    red = "#d8372c"
    cap = "#c9ced4"
    p.shadow(128, 140)
    p.path(flat_ellipse(p, 128, 214, 52, 12, red, thick=10), red)
    for s in (-1, 1):   # side outlets
        x = 128 + s * 50
        p.rect(min(x, x - s * 22) - (0 if s > 0 else 0), 120, 22, 30, red, r=3) if False else None
        p.path(rect_d(128 + (34 if s > 0 else -60), 118, 26, 32, 3), red)
        p.path(rect_d(128 + (58 if s > 0 else -72), 114, 14, 40, 4), cap)
        p.path(regular_d(128 + s * 65, 134, 6, 5), shade(cap, -.2), width=1.6)
        p.stroke("M%s,154 q%s,22 %s,8" % (128 + s * 64, -s * 4, -s * 26), "#6a6e74", 1.8)
    body = [(84, 38), (208, 40)]
    d = vessel(p, body, red, open_=False)["d"]
    with p.clip(d):
        p.rect(80, 96, 100, 8, shade(red, -.25), line=False)
    p.path(rect_d(106, 148, 44, 26, 4), cap)
    p.path(regular_d(128, 160, 8, 5), shade(cap, -.2), width=1.6)
    p.rect(84, 76, 88, 12, shade(red, -.1), r=4)
    bonnet = smooth([(86, 80, 0), (170, 80, 0), (164, 58), (146, 46), (110, 46), (92, 58)])
    p.path(bonnet, red)
    with p.clip(bonnet):
        p.oval(108, 60, 14, 6, shade(red, .35), line=False, opacity=.8)
    p.path(regular_d(128, 38, 12, 5), cap)
    p.rect(120, 46, 16, 6, shade(cap, -.2), r=1)


@ST("bench-park", "Park bench", "items/modern/street/bench", "bench", note="wooden slats on cast-iron ends (front leg, rear leg, scrolled arm), 3/4 view")
def park_bench(p):
    iron = "#2d3134"
    wood = "#b07a45"
    p.shadow(134, 236, h=16)
    XL, XR = 34, 178
    def P(xe, d, h): return (xe + d * .55, 226 - h * 1.25 - d * .8)
    def path(xe, pts): return smooth([P(xe, d, h) for d, h in pts], closed=False, t=.5)
    def slat(d0, h0, d1, h1, col, x0=XL - 6, x1=XR + 6):
        q = [P(x0, d0, h0), P(x1, d0, h0), P(x1, d1, h1), P(x0, d1, h1)]
        p.poly(q, col, width=2.2)
        return q
    def frame(xe, c):
        p.tube(path(xe, [(58, 0), (54, 24), (50, 46), (54, 70), (60, 100)]), c, 8)   # rear leg rising into the back post
        p.tube(path(xe, [(0, 46), (50, 46)]), c, 6)                                    # seat rail
        p.tube(path(xe, [(6, 0), (4, 24), (4, 46), (3, 68)]), c, 8)                     # front leg and arm post
        p.tube(path(xe, [(-2, 70), (12, 74), (34, 74), (52, 72)]), c, 7)                # armrest
        x, y = P(xe, -3, 66)
        p.circle(x, y, 5, c)
        for d in (6, 58):
            fx, fy = P(xe, d, 0)
            p.rect(fx - 7, fy - 3, 14, 6, c, r=3, width=2)
    frame(XR, shade(iron, .12))                    # the far end, mostly behind the slats
    for d0, h0, d1, h1 in ((51, 52, 53, 62), (53, 67, 55.5, 78), (56, 83, 58.5, 94)):     # back slats on the back posts
        q = slat(d0, h0, d1, h1, wood)
        p.stroke(seg(*q[3], *q[2]), shade(wood, .3), 2)
    for d in (34, 18, 2):                          # seat slats, the front one with its edge
        q = slat(d, 46, d + 13, 46, shade(wood, .12))
        if d == 2: p.poly([q[0], q[1], (q[1][0], q[1][1] + 6), (q[0][0], q[0][1] + 6)], shade(wood, -.2), width=2)
    frame(XL, iron)


@ST("litter-bin", "Litter bin", "items/modern/street/litter-bin", "bin", note="green steel street bin with a hooded top, front view")
def litter_bin(p):
    col = "#2f6b4a"
    p.shadow(128, 140)
    p.rect(110, 200, 36, 26, shade(col, -.25), r=2)
    body = rect_d(70, 70, 116, 136, (6, 6, 18, 18))
    p.path(body, col)
    with p.clip(body):
        for x in range(78, 186, 12):
            p.rect(x, 70, 7, 140, shade(col, -.14), line=False)
        p.rect(70, 70, 22, 140, shade(col, .2), line=False, opacity=.7)
        p.rect(164, 70, 22, 140, shade(col, -.25), line=False, opacity=.8)
    p.path(body, "none", line=outline(col))
    p.rect(66, 160, 124, 8, shade(col, -.1), r=3)
    hood = smooth([(62, 74, 0), (194, 74, 0), (190, 50), (170, 34), (128, 28), (86, 34), (66, 50)])
    p.path(hood, shade(col, .05))
    p.path(smooth([(90, 62, 0), (166, 62, 0), (160, 48), (128, 44), (96, 48)], t=.6), "#14231b")
    with p.clip(hood):
        p.oval(96, 40, 18, 6, shade(col, .4), rot=-14, line=False, opacity=.7)


@ST("bus-stop", "Bus stop", "items/modern/street/bus-stop", "stop", note="stop pole: round sign with a generic bus pictogram, a timetable case")
def bus_stop(p):
    p.shadow(128, 90)
    post(p, 128, 40, 226, 10, "#a9b1b8")
    p.rect(116, 214, 24, 12, "#6b7178", r=2)
    # the sign: a disc in a yellow ring with a bus pictogram
    p.circle(128, 54, 44, "#f2c230")
    p.circle(128, 54, 34, "#2f8a4f", line=outline("#2f8a4f"), width=2)
    pictogram_bus(p, 128, 52, 1.0)
    # the timetable case
    p.rect(98, 112, 60, 82, "#3a3e44", r=4)
    p.rect(104, 118, 48, 70, "#f4f1ea", r=2, line="#8a8f96", width=1.4)
    rows = " ".join(seg(110, 126 + j * 7, 110 + 12 + (j * 13) % 22, 126 + j * 7) for j in range(9))
    rows += " " + " ".join(seg(136, 126 + j * 7, 146 - (j * 5) % 8, 126 + j * 7) for j in range(9))
    p.stroke(rows, "#8a8f96", 2)
    p.rect(104, 118, 48, 6, "#2f8a4f", line=False)
    p.stroke(seg(108, 186, 128, 130), WHITE, 3, .35)


@ST("road-sign", "Road sign", "items/modern/street/road-sign", "road sign", note="warning triangle with a red border and a generic exclamation mark")
def road_sign(p):
    p.shadow(128, 90)
    post(p, 128, 140, 226, 10, "#a9b1b8")
    for y in (150, 196): p.rect(118, y, 20, 8, "#6b7178", r=2)
    tri = rpoly_d([(128, 22), (226, 190), (30, 190)], 14)
    p.path(tri, "#d22a22")
    p.path(rpoly_d([(128, 52), (200, 176), (56, 176)], 6), "#f8f6f0", line=shade("#d22a22", -.2), width=2)
    p.path(rpoly_d([(122, 86), (134, 86), (132, 140), (124, 140)], 3), "#1e1e20", line=False)
    p.circle(128, 156, 7, "#1e1e20", line=False)


@ST("stop-sign", "Stop sign", "items/modern/street/sign-stop", "road sign", note="red octagon with a white border, front view (no lettering)")
def stop_sign(p):
    p.shadow(128, 90)
    post(p, 128, 140, 226, 10, "#a9b1b8")
    p.rect(118, 200, 20, 8, "#6b7178", r=2)
    p.path(regular_d(128, 88, 78, 8, 22.5), "#f8f6f0", line="#8a8f96")
    p.path(regular_d(128, 88, 71, 8, 22.5), "#cf1f1f", line=False)
    p.path(regular_d(128, 88, 64, 8, 22.5), "none", line="#f8f6f0", width=2.4)
    with p.clip(regular_d(128, 88, 71, 8, 22.5)):
        p.poly([(50, 10), (110, 10), (50, 110)], WHITE, line=False, opacity=.12)


@ST("signpost", "Signpost", "items/furniture/fingerpost", note="wooden finger post with three arrow arms and a ball finial (blank)")
def signpost(p):
    p.shadow(128, 100)
    post_d = rect_d(118, 40, 20, 186)
    p.path(post_d, WOOD)
    grain(p, post_d, 118, 40, 138, 226, WOOD_D, n=2, vertical=True)
    p.rect(132, 40, 6, 186, shade(WOOD, -.18), line=False)
    p.path(post_d, "none", line=outline(WOOD))
    p.circle(128, 32, 12, WOOD)
    p.oval(124, 28, 4, 3, shade(WOOD, .4), line=False)
    arms = [(-1, 56, 0), (1, 92, 0), (-1, 130, 8)]
    for s, y, tilt in arms:
        if s > 0: pts = [(140, y), (220, y), (238, y + 13), (220, y + 26), (140, y + 26)]
        else: pts = [(116, y), (36, y), (18, y + 13), (36, y + 26), (116, y + 26)]
        with rot(p, 128, y + 13, tilt * s):
            d = poly(pts)
            p.path(d, "#efe6cf")
            p.path(poly([(q[0], q[1] + (0 if q[1] == y else 0)) for q in pts]), "none", line=outline("#efe6cf"))
            p.stroke(seg(min(pts[0][0], pts[1][0]) + 14, y + 13, max(pts[0][0], pts[1][0]) - 14, y + 13), "#c8bfa6", 2, .7)
    for y in (69, 105, 143): p.circle(128, y, 2.5, "#3a3a3a", line=False)


@ST("milestone", "Milestone", "items/furniture/milestone", "milestone", note="squat weathered roadside stone, domed top, a carved arrow and tally marks (no numbers)")
def milestone(p):
    st = "#b9b2a2"
    p.shadow(132, 176, h=12)
    pts = [(56, 226, 0), (56, 150), (66, 122), (100, 104), (140, 104), (174, 122), (184, 150), (184, 226, 0)]
    with p.group("translate(26 -14)"):
        p.path(smooth(pts), shade(st, -.22))
    p.poly([(184, 150), (210, 136), (210, 212), (184, 226)], shade(st, -.22), line=False)
    front = smooth(pts)
    p.path(front, st)
    with p.clip(front):
        p.path(smooth([(76, 152), (84, 134), (104, 124), (136, 124), (156, 134), (164, 152), (164, 196, 0), (76, 196, 0)]), shade(st, -.08), line=shade(st, -.4), width=2)
        p.stroke("M92,150 L140,150 M130,140 L144,150 L130,160 M96,176 L96,188 M106,176 L106,188 M116,176 L116,188 M126,176 L126,188", shade(st, -.45), 3.4)
        speckle(p, front, (56, 100, 184, 226), 14, 4, "#8ea05a", seed=7, op=.75)
    for x in (52, 72, 180, 204):
        p.path(smooth([(x - 8, 228, 0), (x - 4, 214), (x, 206, 0), (x + 3, 216), (x + 8, 204, 0), (x + 9, 216), (x + 14, 228, 0)], t=.5), "#5f8d3f", width=2)


@ST("traffic-cone", "Traffic cone", word="-", note="orange cone with two white reflective bands on a square base")
def traffic_cone(p):
    orange = "#f2651f"
    p.shadow(128, 170)
    base = poly([(52, 214), (204, 214), (222, 226), (34, 226)])
    p.path(poly([(34, 226), (222, 226), (222, 230), (34, 230)]), "#202226", width=2)
    p.path(base, "#2b2d31")
    cone = smooth([(114, 26, 0), (142, 26, 0), (186, 214, 0)] + _ell(128, 214, 58, 10, 0, 180)[1:-1] + [(70, 214, 0)])
    p.path(cone, orange)
    with p.clip(cone):
        for y0, y1 in ((70, 100), (138, 166)):
            p.rect(40, y0, 180, y1 - y0, "#f4f4f0", line=False)
        p.poly([(140, 20), (200, 240), (240, 240), (150, 20)], shade(orange, -.18), line=False, opacity=.5)
        p.poly([(112, 20), (100, 20), (60, 240), (80, 240)], WHITE, line=False, opacity=.3)
    p.path(cone, "none", line=outline(orange))
    p.oval(128, 26, 14, 4, shade(orange, -.3), width=2)


@ST("bollard", "Bollard", "items/modern/street/bollard", note="dark steel bollard, domed top and a reflective band, front view")
def bollard(p):
    col = "#3b3f45"
    p.shadow(128, 120)
    p.path(flat_ellipse(p, 128, 222, 52, 9, "#9a948a", thick=4), "#9a948a")
    d = vessel(p, [(68, 36), (220, 38)], col, open_=False, light=.4)["d"]
    with p.clip(d):
        p.rect(80, 84, 100, 22, "#e9eef2", line=False)
        p.rect(80, 84, 100, 22, "#f2c230", line=False, opacity=.0)
        p.rect(80, 92, 100, 6, "#c9ced4", line=False)
        p.rect(80, 188, 100, 6, shade(col, -.3), line=False)
    dome = smooth([(92, 70, 0), (164, 70, 0), (160, 46), (128, 34), (96, 46)])
    p.path(dome, col)
    with p.clip(dome):
        p.oval(108, 48, 12, 6, shade(col, .45), rot=-20, line=False, opacity=.8)


@ST("parking-meter", "Parking meter", "items/modern/street/parking-meter", note="coin meter head on a post: domed window with a needle dial, coin slot, crank")
def parking_meter(p):
    p.shadow(128, 90)
    post(p, 128, 150, 226, 16, "#8d969f")
    p.rect(114, 214, 28, 12, "#5d646b", r=2)
    head = smooth([(80, 150, 0), (176, 150, 0), (178, 70), (166, 40), (128, 26), (90, 40), (78, 70)], t=.8)
    grey = "#6f7d74"
    p.path(head, grey)
    with p.clip(head):
        p.rect(150, 20, 40, 140, shade(grey, -.2), line=False)
    p.path(head, "none", line=outline(grey))
    p.oval(128, 74, 36, 30, "#e9eef0", line="#3a3e44")
    with p.clip(oval_d(128, 74, 36, 30)):
        p.path("M96,84 A34,28 0 0 1 160,84 L128,90 Z", "#f2c230", line=False, opacity=.8)
        p.path("M96,84 A34,28 0 0 1 112,58 L128,90 Z", "#d8372c", line=False, opacity=.85)
        p.stroke(seg(128, 92, 150, 58), "#1e1e20", 2.6)
        p.circle(128, 92, 4, "#1e1e20", line=False)
        p.oval(110, 58, 14, 6, WHITE, rot=-25, line=False, opacity=.6)
    p.rect(118, 114, 20, 5, "#1e1e20", r=2)
    p.circle(164, 128, 8, "#c9ced4")
    p.tube("M164,128 L176,136", "#c9ced4", 5)
    p.rect(104, 134, 30, 8, shade(grey, -.3), r=2, width=1.6)


@ST("advertising-column", "Advertising column", "items/modern/street/advertising-column", note="round green poster pillar with a crown cornice, posters without text")
def advertising_column(p):
    col = "#2f5a43"
    p.shadow(128, 140)
    turned(p, [(210, 60), (226, 62)], col)
    prof = [(56, 52), (210, 54)]
    d = vessel(p, prof, "#e9e4d6", open_=False)["d"]
    with p.clip(d):
        posters = [(70, 60, 54, 70, "#d8442f"), (128, 62, 56, 64, "#2f6f9a"), (64, 132, 70, 56, "#f2c230"), (136, 128, 60, 60, "#4f9a5a")]
        for x, y, w, h, c in posters:
            p.rect(x, y, w, h, c, line=shade(c, -.4), width=1.6)
        p.circle(98, 90, 14, "#f6d27a", line=False)
        p.poly([(130, 116), (152, 82), (172, 104), (184, 92), (184, 126), (130, 126)], "#e9e4d6", line=False, opacity=.85)
        p.oval(100, 160, 18, 18, "#d8442f", line=False)
        p.rect(146, 140, 40, 8, WHITE, line=False); p.rect(146, 154, 28, 6, WHITE, line=False, opacity=.8)
        p.path("M60,174 A70,21 0 0 0 196,174 L196,240 L60,240 Z", col, line=outline(col), width=2)
        p.path(band_d(prof, 128, .5, 1.3), "#000000", line=False, opacity=.16)
    p.path(d, "none", line=outline("#e9e4d6"))
    turned(p, [(44, 60), (56, 56)], col)
    dome = smooth([(70, 46, 0), (186, 46, 0), (176, 26), (128, 16), (80, 26)])
    p.path(dome, col)
    with p.clip(dome):
        p.oval(100, 26, 20, 6, shade(col, .35), rot=-10, line=False, opacity=.7)
    p.circle(128, 12, 6, col)


@ST("billboard", "Billboard", word="billboard", note="big poster hoarding on steel legs with lamps and a catwalk; the poster a plain landscape")
def billboard(p):
    steel = "#6b7178"
    p.shadow(128, 200, h=10)
    for x in (78, 178):
        p.rect(x - 7, 150, 14, 76, steel)
        p.stroke(seg(x - 6, 222, x + 26, 160) if x < 128 else seg(x + 6, 222, x - 26, 160), steel, 5)
    p.rect(14, 154, 228, 6, "#8d969f", r=1, width=2)
    p.stroke(" ".join(seg(20 + i * 12, 160, 20 + i * 12, 172) for i in range(19)), "#8d969f", 1.6)
    p.stroke(seg(16, 172, 240, 172), "#8d969f", 2)
    p.rect(14, 36, 228, 116, "#e9ecef")
    pic = rect_d(22, 44, 212, 100)
    with p.clip(pic):
        p.rect(22, 44, 212, 100, "#8fd0ee", line=False)
        p.circle(190, 74, 16, "#ffd34a", line=False)
        p.path(smooth([(10, 120), (60, 92), (110, 112), (160, 96), (250, 118), (250, 160), (10, 160)]), "#5aa565", line=False)
        p.path(smooth([(10, 136), (80, 118), (150, 132), (250, 124), (250, 160), (10, 160)]), "#3f8a4a", line=False)
    p.path(pic, "none", line="#8a8f96", width=2)
    for x in (56, 128, 200):
        p.tube("M%s,36 L%s,22" % (x, x), steel, 3)
        p.path(poly([(x - 12, 18), (x + 6, 18), (x + 10, 28), (x - 8, 28)]), "#4d5359", width=2)


@ST("bike-rack", "Bicycle rack", "items/modern/street/bike-stand", "bicycle", note="steel hoop stands with a bicycle parked against one")
def bike_rack(p):
    steel = "#b8c0c8"
    p.shadow(128, 236, h=10)
    for x in (36, 128, 220):
        p.tube("M%s,226 L%s,140 Q%s,118 %s,118 Q%s,118 %s,140 L%s,226" % (x - 22, x - 22, x - 22, x, x + 22, x + 22, x + 22), steel, 7)
    # the bike, side view, in front of the middle hoop
    fr = "#d23f31"
    rw, fw = (68, 190), (186, 190)
    bike_wheel(p, *rw, 36, spokes=14)
    bike_wheel(p, *fw, 36, spokes=14)
    bb = (124, 192); seat = (106, 130); head = (170, 132)
    d = "M%s,%s L%s,%s L%s,%s L%s,%s Z M%s,%s L%s,%s L%s,%s M%s,%s L%s,%s" % (
        *rw, *bb, *seat, *rw, *seat, *head, *bb, *head, *fw)
    p.stroke(d, outline(fr), 8)
    p.stroke(d, fr, 5)
    p.stroke("M%s,%s L%s,%s" % (*seat, 102, 118), "#3a3a3a", 4)
    p.path(smooth([(88, 118, 0), (114, 114), (118, 118, 0), (96, 122)], t=.4), "#2b2b2f", width=2)
    p.stroke("M170,132 L166,116 L180,112 L186,118", "#3a3a3a", 4)
    p.circle(*bb, 9, "#5a5e64", width=2)
    p.stroke("M124,192 L132,206 M124,192 L116,178", "#3a3a3a", 3)


@ST("barrier", "Barrier", "items/modern/infra/crossing-barrier", "barrier", note="boom barrier: post with a counterweight, red-and-white striped arm on a rest")
def barrier(p):
    p.shadow(130, 236, h=10)
    box_c = "#d8d4c8"
    p.rect(26, 86, 40, 140, box_c, r=4)
    p.rect(54, 86, 12, 140, shade(box_c, -.18), line=False)
    p.rect(20, 214, 52, 12, "#6b7178", r=2)
    p.rect(14, 96, 20, 26, "#3a3e44", r=3)
    arm = rect_d(46, 100, 192, 16, 3)
    p.path(arm, "#f6f4ee")
    stripes(p, arm, (46, 100, 238, 116), ["#d22a22", None], w=20, ang=60)
    p.path(arm, "none", line="#7a7470")
    p.circle(48, 108, 9, "#8d969f")
    p.circle(48, 108, 3, "#3a3e44", line=False)
    # the rest at the far end
    post(p, 224, 118, 226, 8, "#3a3e44")
    p.tube("M214,112 L224,124 L234,112", "#3a3e44", 4)
    p.rect(216, 216, 16, 10, "#6b7178", r=2)
    p.circle(232, 108, 4, "#e8382c", width=1.4)


@ST("crash-barrier", "Crash barrier", "items/modern/street/crash-barrier", "crash barrier", note="galvanised W-beam guard rail on spacer blocks and posts, its end ramped into the ground")
def crash_barrier(p):
    steel = "#b5bec6"
    dk = shade(steel, -.35)
    p.shadow(128, 240, h=8)
    for x in (80, 160, 232):
        p.rect(x - 6, 150, 12, 76, shade(steel, -.2))                   # post (behind the rail)
        p.rect(x - 6, 150, 4, 76, shade(steel, .1), line=False)
        p.rect(x - 9, 170, 18, 14, "#5d646b", r=1, width=2)              # spacer block
    rail = smooth([(10, 226, 0), (22, 212), (40, 170), (52, 136, 0), (240, 136, 0), (240, 178, 0), (56, 178, 0), (46, 196), (30, 226, 0)], t=.5)
    p.path(rail, steel)
    with p.clip(rail):
        p.path(poly([(0, 136), (256, 136), (256, 140), (0, 140)]), dk, line=False)
        p.path(poly([(0, 141), (256, 141), (256, 147), (0, 147)]), shade(steel, .4), line=False)      # upper rib
        p.path(poly([(0, 153), (256, 153), (256, 161), (0, 161)]), dk, line=False)                     # groove
        p.path(poly([(0, 164), (256, 164), (256, 170), (0, 170)]), shade(steel, .4), line=False)      # lower rib
        p.path(poly([(0, 174), (256, 174), (256, 178), (0, 178)]), dk, line=False)
    p.path(rail, "none", line=outline(steel))
    # the W cross-section at the cut end
    p.path("M240,136 L247,141 L247,147 L241,157 L247,167 L247,173 L240,178 Z", shade(steel, -.15), line=outline(steel), width=2)
    for x in (80, 160):
        p.stroke(dots_d([(x - 4, 157), (x + 4, 157)]), "#3d4147", 4)
    p.rect(118, 150, 10, 14, "#f2c230", r=2, width=1.6)


@ST("manhole-cover", "Manhole cover", word="manhole cover", note="round cast-iron lid in its frame, seen at a slant, raised grid pattern")
def manhole_cover(p):
    iron = "#4a4d53"
    p.shadow(128, 222, y=168, h=56, opacity=.12)
    flat_ellipse(p, 128, 148, 110, 62, "#6b6e73", thick=10)
    lid = oval_d(128, 148, 92, 50)
    p.path(lid, iron)
    with p.clip(lid):
        p.stroke(" ".join(seg(20, 148 + k * 10 + (x - 20) * 0, 240, 148 + k * 10) for k, x in zip(range(-6, 7), [20] * 13)), shade(iron, .25), 3)
        p.stroke(" ".join(seg(128 + k * 18, 90, 128 + k * 18, 210) for k in range(-6, 7)), shade(iron, .25), 3)
        p.oval(128, 148, 40, 22, iron, line=shade(iron, .3), width=3)
        p.oval(128, 148, 24, 13, shade(iron, .12), line=False)
        p.oval(96, 124, 40, 12, WHITE, rot=-8, line=False, opacity=.12)
    p.oval(128, 148, 92, 50, "none", line=shade(iron, -.5), width=3)
    p.oval(56, 148, 6, 3, "#1e1e20", line=False)
    p.oval(200, 148, 6, 3, "#1e1e20", line=False)


@ST("drinking-fountain", "Drinking fountain", word="fountain", note="cast-iron pillar fountain with a bowl and a bubbler jet, on a step")
def drinking_fountain(p):
    iron = "#2f5a5a"
    p.shadow(128, 150)
    p.path(flat_ellipse(p, 128, 214, 66, 12, "#a9a59a", thick=10), "#a9a59a")
    turned(p, [(110, 14), (150, 16), (190, 22), (204, 34), (212, 36)], iron)
    for y in (150, 184): p.rect(110, y, 36, 6, shade(iron, .15), r=2)
    # bowl with water, jet arcing back into it
    turned(p, [(92, 16), (104, 14)], iron)
    flat_ellipse(p, 128, 86, 58, 14, iron, thick=4)
    p.path(smooth([(70, 86, 0), (186, 86, 0), (170, 104), (128, 112), (86, 104)]), iron)
    p.oval(128, 86, 58, 14, shade(iron, .1))
    p.oval(128, 88, 48, 10, "#7fc3e6", line=outline("#7fc3e6"), width=1.6)
    p.rect(120, 64, 8, 22, "#c9ced4", r=2, width=1.6)
    p.stroke("M124,64 C126,30 170,30 172,84", "#9fd4ef", 5, .9)
    p.stroke("M124,64 C126,30 170,30 172,84", WHITE, 1.6, .9)
    p.oval(170, 88, 8, 3, WHITE, line=False, opacity=.8)


@ST("fountain", "Fountain", "items/modern/street/plaza-fountain", "fountain", note="three-tier stone fountain, water falling from each bowl, front view")
def fountain(p):
    st = "#cfc6b4"
    water = "#7fc3e6"
    p.shadow(128, 240, h=10)
    # the big basin
    p.path(poly([(16, 226), (240, 226), (240, 182), (16, 182)]), st)
    p.rect(10, 174, 236, 12, shade(st, .1), r=3)
    with p.clip(rect_d(16, 186, 224, 40)):
        for x in range(16, 240, 32): p.rect(x, 186, 2, 40, shade(st, -.2), line=False)
    p.rect(22, 168, 212, 8, water, line=outline(water), width=1.6)
    turned(p, [(112, 10), (170, 14)], st)
    # middle bowl, falling curtain, upper bowl, jet
    def bowl(y, r, h):
        p.path(smooth([(128 - r, y, 0), (128 + r, y, 0), (128 + r * .6, y + h), (128, y + h * 1.2), (128 - r * .6, y + h)]), st)
        p.oval(128, y, r, r * .14, water, line=outline(st), width=2)
    for r, y0, y1 in ((76, 120, 170), (40, 66, 118)):
        for s in (-1, 1):
            p.path("M%s,%s Q%s,%s %s,%s L%s,%s Q%s,%s %s,%s Z" % (128 + s * r, y0, 128 + s * (r + 10), y0 + 6, 128 + s * (r + 14), y1,
                                                                 128 + s * (r + 6), y1, 128 + s * (r + 4), y0 + 10, 128 + s * (r - 4), y0 + 2), water, line=False, opacity=.75)
            p.stroke("M%s,%s Q%s,%s %s,%s" % (128 + s * (r + 2), y0 + 4, 128 + s * (r + 9), y0 + 12, 128 + s * (r + 10), y1 - 4), WHITE, 1.6, .8)
    bowl(118, 76, 24)
    turned(p, [(70, 8), (112, 10)], st)
    bowl(64, 40, 16)
    p.stroke("M128,62 L128,26", water, 6, .9)
    for s in (-1, 1):
        p.stroke("M128,28 Q%s,14 %s,60" % (128 + s * 22, 128 + s * 36), water, 3.5, .85)
    p.stroke(dots_d([(118, 172), (140, 171), (60, 171)]), WHITE, 3)


@ST("ticket-machine", "Ticket machine", "items/modern/infra/ticket-machine", "ticket", note="free-standing ticket machine: blank touch screen, buttons, card and coin slots, tray")
def ticket_machine(p):
    col = "#c9d0d6"
    p.shadow(128, 140)
    fd, td, sd = p.box(70, 40, 100, 186, 22, 12, col)
    with p.clip(sd):
        p.rect(170, 0, 30, 60, "#2f6f9a", line=False)
    p.rect(70, 40, 100, 22, "#2f6f9a")
    p.stroke(seg(80, 51, 120, 51), "#cfe1ee", 3, .8)
    p.rect(80, 72, 80, 58, "#26303a", r=4)
    p.rect(86, 78, 68, 46, "#3f8fc4", r=2, line=False)
    for i in range(3):
        p.rect(92, 84 + i * 13, 56, 9, "#cfe7f6", r=2, line=False, opacity=.85)
    p.poly([(86, 124), (112, 78), (124, 78), (98, 124)], WHITE, line=False, opacity=.14)
    for j in range(3):
        for i in range(3):
            p.rect(84 + i * 15, 142 + j * 12, 11, 8, "#f2f4f6", r=2, width=1.4)
    p.rect(134, 142, 26, 8, "#1e1e20", r=2)
    p.rect(138, 158, 8, 16, "#1e1e20", r=2)
    p.circle(152, 166, 4, "#2fae5a", width=1.4)
    p.rect(88, 186, 64, 22, "#3a3e44", r=4)
    p.rect(94, 192, 52, 10, "#1e1e20", r=2, line=False)


@ST("kiosk", "Kiosk", word="kiosk", note="wooden newspaper kiosk, front view: striped awning, hatch, racks of papers (blank)")
def kiosk(p):
    col = "#3f7a5a"
    p.shadow(128, 220, h=10)
    p.rect(30, 70, 196, 156, col)
    with p.clip(rect_d(30, 70, 196, 156)):
        for x in range(42, 226, 16): p.stroke(seg(x, 160, x, 226), shade(col, -.2), 2)
    p.rect(54, 86, 148, 70, "#f6efd8")
    p.rect(54, 86, 148, 70, "#3a3530", line=False, opacity=.0)
    p.rect(56, 88, 144, 66, "#5d4a3a", line=False)
    with p.clip(rect_d(56, 88, 144, 66)):
        p.rect(56, 88, 144, 12, "#8a7a68", line=False, opacity=.6)
        books = [(62, "#d8442f"), (80, "#2f6f9a"), (98, "#f2c230"), (116, "#e9e4d6"), (134, "#4f9a5a"), (152, "#c47bb0"), (170, "#e9e4d6")]
        for x, c in books:
            p.rect(x, 104 + (x % 3) * 2, 16, 24, c, r=1, width=1.4)
        p.rect(56, 130, 144, 6, "#3a2c22", line=False)
    p.rect(50, 154, 156, 10, shade(WOOD, -.05), r=2)
    # papers on the front racks
    for i, c in enumerate(("#f4f1ea", "#f2e2b0", "#f4f1ea", "#e7eef4", "#f4f1ea")):
        x = 42 + i * 36
        p.rect(x, 172, 30, 40, c, r=1, width=1.6)
        p.rect(x + 4, 176, 22, 5, "#5d646b", line=False)
        p.stroke(" ".join(seg(x + 4, 186 + k * 5, x + 26 - (k % 2) * 6, 186 + k * 5) for k in range(4)), "#9aa0a6", 1.6)
        p.rect(x + 4, 204, 10, 4, "#d8442f" if i % 2 else "#2f6f9a", line=False)
    # awning and roof
    aw = poly([(22, 70), (234, 70), (244, 96), (12, 96)])
    p.path(aw, "#f4f1ea")
    n = 12
    with p.clip(aw):
        for i in range(0, n, 2):
            t0, t1 = i / n, (i + 1) / n
            p.poly([(22 + 212 * t0, 70), (22 + 212 * t1, 70), (12 + 232 * t1, 96), (12 + 232 * t0, 96)], "#d8442f", line=False)
    p.path(aw, "none", line="#7a2a22")
    for i in range(n):
        x, w = 12 + 232 * i / n, 232 / n
        p.path("M%s,95 a%s,8 0 0 0 %s,0 Z" % (f(x), f(w / 2), f(w)), "#d8442f" if i % 2 == 0 else "#f4f1ea", line="#7a2a22", width=2)
    p.path(poly([(18, 70), (238, 70), (222, 46), (34, 46)]), shade(col, -.1))
    p.rect(110, 30, 36, 18, shade(col, -.25), r=3)


@ST("statue", "Statue", word="statue", note="bronze figure (verdigris) holding a scroll, on a stone plinth")
def statue(p):
    st = "#d4ccbb"
    br = "#5f9e8a"
    p.shadow(128, 150)
    p.rect(66, 212, 124, 14, shade(st, -.1), r=2)
    p.rect(80, 158, 96, 56, st)
    p.rect(160, 158, 16, 56, shade(st, -.15), line=False)
    p.rect(88, 170, 80, 32, shade(st, -.05), line=shade(st, -.4), width=2)
    p.rect(72, 148, 112, 12, shade(st, .1), r=2)
    with p.group("translate(128 150) scale(1.15) translate(-128 -132)"):
        _statue_figure(p, br)


def _statue_figure(p, br):
    # the figure: a whole standing bronze, weight on one leg (contrapposto), right arm raised, a book in the left
    p.rect(98, 122, 60, 10, shade(br, -.15), r=2)
    dk = shade(br, -.18)
    p.tube("M136,84 L142,104 L146,119", dk, 11)                          # the free, bent leg
    p.oval(149, 121, 8, 4, dk, width=2)
    p.tube("M121,84 L120,104 L118,119", br, 12)                          # the standing leg
    p.oval(115, 121, 9, 4, br, width=2)
    tunic = smooth([(112, 46), (144, 44), (146, 60), (142, 78), (146, 94, 0), (112, 96, 0), (116, 78), (110, 60)])
    p.path(tunic, br)
    with p.clip(tunic):
        p.path(poly([(132, 40), (150, 40), (150, 100), (136, 100)]), dk, line=False, opacity=.8)
        p.stroke("M118,80 L144,90 M116,64 L126,94 M134,58 L140,94", shade(br, -.32), 1.8)
    p.path(tunic, "none", line=outline(br))
    p.stroke(seg(114, 78, 144, 76), shade(br, -.35), 3)                 # belt, tilted with the hips
    p.tube("M142,50 L154,36 L157,18", br, 10)                            # raised arm
    p.circle(157, 14, 5.5, br)
    p.tube("M114,50 L106,70 L112,86", br, 10)                            # lowered arm with a book
    with rot(p, 112, 88, -14):
        p.rect(104, 80, 16, 13, shade(br, -.28), r=2, width=2)
    p.rect(123, 36, 10, 10, dk, line=False)
    p.circle(128, 30, 9.5, br)
    p.path(smooth([(118, 29, 0), (120, 22), (128, 19), (137, 22), (138, 29, 0), (132, 25), (124, 25)]), shade(br, -.22), width=2)
    p.oval(124, 31, 2.2, 3.4, shade(br, .4), line=False, opacity=.8)


@ST("weather-vane", "Weather vane", word="-", note="cockerel over an arrow and compass arms, on a roof ridge")
def weather_vane(p):
    iron = "#2f3236"
    p.shadow(128, 180, h=10)
    roof = poly([(40, 226), (216, 226), (128, 178)])
    p.path(roof, "#b0533a")
    with p.clip(roof):
        for y in range(184, 226, 9): p.stroke(seg(30, y, 230, y), shade("#b0533a", -.25), 2)
    p.rect(118, 166, 20, 18, "#8a8f96", r=2)
    post(p, 128, 96, 168, 5, iron)
    # compass arms (balls only, no letters)
    p.stroke(seg(70, 142, 186, 142), outline(iron), 7)
    p.stroke(seg(70, 142, 186, 142), iron, 4)
    p.stroke(seg(96, 154, 160, 130), outline(iron), 7)
    p.stroke(seg(96, 154, 160, 130), iron, 4)
    for x, y in ((70, 142), (186, 142), (96, 154), (160, 130)): p.circle(x, y, 5, BRASS)
    p.circle(128, 142, 6, BRASS)
    # the arrow
    p.path(poly([(30, 106), (196, 106), (196, 100), (230, 110), (196, 120), (196, 114), (30, 114)]), iron)
    p.path(poly([(30, 96), (56, 110), (30, 124), (40, 110)]), iron)
    # the cockerel: sickle tail, round body, neck and combed head, standing on the arrow
    p.stroke(seg(126, 92, 124, 106) + seg(138, 92, 140, 106), iron, 3)
    for base, tip, w, bend in (((112, 80), (82, 36), 16, .18), ((116, 76), (98, 26), 14, .14), ((118, 74), (116, 30), 11, .08)):
        p.leaf(base, tip, w, iron, bend=bend, round_=.45)
    body = smooth([(106, 82), (118, 70), (140, 70), (150, 60), (152, 46), (158, 38), (166, 40), (170, 48), (178, 52, 0), (168, 54),
                   (164, 62), (160, 80), (146, 94), (124, 96), (108, 92)])
    p.path(body, iron)
    p.path(poly([(156, 38), (158, 28), (162, 34), (166, 27), (168, 36), (166, 41)]), "#c33a2e", width=1.6)
    p.path(smooth([(166, 54), (170, 62), (164, 64)]), "#c33a2e", width=1.4)
    p.circle(163, 45, 1.8, BRASS, line=False)
    p.stroke(smooth([(120, 82), (134, 80), (146, 72)], closed=False), shade(iron, .35), 2)


@ST("flagpole", "Flagpole", word="flag", note="white pole with a gilt ball, halyard and a blank red pennant")
def flagpole(p):
    p.shadow(96, 90)
    p.path(flat_ellipse(p, 96, 218, 32, 7, "#b5b0a4", thick=8), "#b5b0a4")
    post(p, 96, 24, 218, 9, "#eef0f2", w1=12)
    p.circle(96, 18, 7, "#e2b33f")
    p.stroke("M101,26 L101,190", "#8a8f96", 1.2)
    pen = smooth([(100, 32, 0), (150, 38), (196, 48), (240, 62, 0), (194, 70), (150, 78), (100, 86, 0)])
    p.path(pen, "#d8372c")
    with p.clip(pen):
        p.poly([(100, 62), (240, 62), (240, 100), (100, 100)], shade("#d8372c", -.18), line=False)
        p.stroke(smooth([(110, 46), (150, 52), (180, 60)], closed=False), shade("#d8372c", .35), 2.5, .7)
    p.rect(98, 196, 6, 8, "#8a8f96", r=1, width=1.2)


@ST("fence", "Fence", "architecture/components/fence", "fence", note="white picket fence, front view")
def fence(p):
    paint = "#f4f1ea"
    p.shadow(128, 244, h=8)
    for y in (106, 180):
        p.rect(10, y, 236, 12, shade(paint, -.12), width=2.4)
    for i in range(11):
        x = 16 + i * 21.6
        tall = i in (0, 5, 10)
        top = 46 if tall else 66
        d = poly([(x, top + 12), (x + 7, top), (x + 14, top + 12), (x + 14, 226), (x, 226)]) if not tall else rect_d(x - 2, top + 4, 18, 226 - top - 4, 2)
        p.path(d, paint, line="#8a8478")
        p.stroke(seg(x + 10 + (2 if tall else 0), top + 14, x + 10 + (2 if tall else 0), 222), shade(paint, -.12), 3)
        if tall: p.rect(x - 4, top - 4, 22, 8, paint, r=2, line="#8a8478")
    p.stroke(dots_d([(23 + i * 21.6, y) for i in range(11) for y in (112, 186)]), "#8a8478", 2.6)
    for x in (30, 90, 160, 220):
        p.path(smooth([(x - 8, 228, 0), (x - 3, 216), (x, 208, 0), (x + 3, 218), (x + 9, 210, 0), (x + 9, 220), (x + 14, 228, 0)], t=.5), "#5f8d3f", width=2)


@ST("gate", "Garden gate", word="gate", note="wooden garden gate with a Z brace, between two posts, front view")
def gate(p):
    p.shadow(128, 230, h=9)
    for x in (24, 208):
        pd = rect_d(x, 40, 24, 186)
        p.path(pd, WOOD_D)
        p.rect(x + 17, 40, 7, 186, shade(WOOD_D, -.2), line=False)
        p.path(poly([(x - 3, 40), (x + 12, 26), (x + 27, 40)]), shade(WOOD_D, .1))
    wood = "#c39260"
    boards = []
    for i in range(7):
        x = 54 + i * 21.4
        top = 62 + abs(i - 3) * 7
        d = rect_d(x, top, 19, 214 - top, (6, 6, 1, 1))
        p.path(d, wood)
        grain(p, d, x, top, x + 19, 214, shade(wood, -.3), n=1, vertical=True, seed=i)
    for y in (88, 186):
        p.rect(50, y, 156, 14, shade(wood, -.12))
    br = poly([(60, 190), (76, 186), (198, 98), (184, 98)])
    p.path(br, shade(wood, -.12))
    for y in (92, 190):
        p.rect(36, y + 1, 30, 7, IRON, r=3)
        p.circle(62, y + 4.5, 2, "#8a8f96", line=False)
    p.rect(196, 132, 20, 10, IRON, r=3)
    p.circle(200, 146, 4, IRON)


@ST("utility-pole", "Telegraph pole", "items/modern/energy/utility-pole", "pole", note="wooden pole with two cross-arms of glass insulators and the wires")
def utility_pole(p):
    pole = "#8a6a4a"
    p.shadow(128, 90)
    for y, xs in ((50, (60, 92, 164, 196)), (86, (72, 100, 156, 184))):
        for x in xs:
            wire(p, (x, y - 8), (8 if x < 128 else 248, y + 2), 6, "#2e2f33", 1.4)
    post(p, 128, 22, 226, 16, pole, w1=20)
    with p.clip(rect_d(110, 22, 36, 204)):
        p.stroke(seg(124, 40, 122, 220) + seg(132, 60, 134, 210), shade(pole, -.3), 1.4, .7)
    for y, x0, x1 in ((50, 48, 208), (86, 60, 196)):
        p.rect(x0, y, x1 - x0, 10, shade(pole, -.08), r=2)
        p.stroke(seg(120, y + 10, 104, y + 28) + seg(136, y + 10, 152, y + 28), "#6b7178", 3)
    for y, xs in ((50, (60, 92, 164, 196)), (86, (72, 100, 156, 184))):
        for x in xs:
            p.rect(x - 2, y - 3, 4, 4, "#6b7178", line=False)
            p.path(smooth([(x - 6, y - 3, 0), (x + 6, y - 3, 0), (x + 5, y - 10), (x, y - 14), (x - 5, y - 10)]), "#6fb39a", line="#2f6b58", width=1.6)
    for y in range(120, 200, 18):
        p.stroke(seg(124 if (y // 18) % 2 else 132, y, 108 if (y // 18) % 2 else 148, y), "#6b7178", 3)


@ST("power-pylon", "Pylon", "items/modern/energy/power-pylon", note="steel lattice transmission tower, front view, insulator strings and conductors")
def power_pylon(p):
    steel = "#8d969f"
    p.shadow(128, 160, h=9)
    def side(y):
        t = (y - 14) / (226 - 14)
        return 8 + 64 * t ** 1.3
    ys = [14, 40, 66, 92, 118, 146, 176, 204, 226]
    L = [(128 - side(y), y) for y in ys]
    R = [(128 + side(y), y) for y in ys]
    lattice(p, L, R, steel, 1.8)
    for pts in (L, R):
        p.stroke(poly(pts, closed=False), outline(steel), 6)
        p.stroke(poly(pts, closed=False), steel, 4)
    for y, w in ((40, 92), (92, 112)):
        arm = poly([(128 - w, y), (128 + w, y), (128 + side(y) + 4, y + 14), (128 - side(y) - 4, y + 14)])
        p.path(arm, "none", line=outline(steel), width=6)
        p.path(arm, "none", line=steel, width=3)
        p.stroke(seg(128 - w + 8, y, 128 - side(y), y + 14) + seg(128 + w - 8, y, 128 + side(y), y + 14), steel, 1.6)
        for s in (-1, 1):
            x = 128 + s * (w - 6)
            p.stroke(seg(x, y, x, y + 26), "#5d646b", 1.4)
            p.stroke(dots_d([(x, y + 6 + k * 5) for k in range(4)]), "#5f8fa8", 5)
            wire(p, (x, y + 28), (8 if s < 0 else 248, y + 36), 4, "#2e2f33", 1.4)
    p.stroke(seg(128, 8, 128, 14), steel, 3)
    for x in (128 - side(226), 128 + side(226)):
        p.rect(x - 8, 220, 16, 7, "#a9a59a", r=1, width=2)


@ST("wind-turbine", "Wind turbine", "items/modern/energy/wind-turbine", "wind turbine", note="three-blade turbine, front view: tapered tower, nacelle, hub")
def wind_turbine(p):
    white = "#eef1f3"
    p.shadow(128, 70)
    p.path(poly([(121, 100), (135, 100), (142, 226), (114, 226)]), white, line="#8a9298")
    p.rect(134, 100, 4, 126, shade(white, -.15), line=False)
    p.rect(112, 210, 32, 16, "#c9ced4", r=1, width=2)
    hub = (128, 98)
    for a in (0, 120, 240):
        bl = smooth([(-5, -10, 0), (-10, -34), (-9, -62), (-3, -86), (0, -90, 0), (5, -72), (8, -40), (6, -10, 0)])
        with p.group("translate(%s %s) rotate(%s)" % (hub[0], hub[1], a)):
            p.path(bl, white, line="#8a9298")
            p.path(smooth([(1, -12), (6, -40), (4, -70), (0, -84)], closed=False), "none", line=shade(white, -.15), width=2)
    p.oval(128, 98, 18, 14, shade(white, -.06), line="#8a9298")
    p.circle(128, 98, 9, white, line="#8a9298")
    p.circle(125, 95, 3, WHITE, line=False)
