"""mm_music_0.py -- musical instruments (objects/music/...) and the church bell. Each must read as ITS instrument:
string counts, body outlines and heads drawn from the real thing (violin < cello < double bass by proportion, the bass's
sloped shoulders and machine heads; guitar / lute / oud / sitar / balalaika / banjo told apart by body and head), wind by
bore, bell and keywork, brass in brass with a light line along the tubing, wood with grain. Stringed instruments stand
upright in their front view (a few lean); every string is one stroke. No text, no makers' marks."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import capsule_d, lathe_d, vessel, rim_ellipse
from householdlib import rod, eo, dashed, seg, hatch, dots_d, rpoly_d
from toolslib import union
from furniturelib import grain, ribbon_d
from electronicslib import knob, led
from musiclib import (ref, use, clip_ref, body, outline_again, arc_a, rot, fan, spread, sym_d, sym_pts, wood_body, strings, fingerboard, frets, pegs_side, tuners, scroll,
                      f_holes, rosette, bridge, bow, brass_tube, bell_d, bell, valve, rotary, wind_body, tone_holes,
                      drum_shell, stick, keys_front, keys_top,
                      SPRUCE, SPRUCE_D, MAPLE, VARNISH, VARNISH_D, WALNUT, ROSEWOOD, EBONY, PEAR, BOXWOOD, CANE, BRASS,
                      BRASS_D, BRASS_L, COPPER, SILVER, NICKEL, STRING, GUT, SKIN, BLACK, IVORY, RED, GREEN, BLUE, GOLD, WHITE)

M = "objects/music/"


def A(id_, title, three_d="-", word="-", note="", group=M):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(group + id_, title, **meta)


# ---- the violin family ------------------------------------------------------------------------------------------------
VIOLIN = [(0, 0), (.02, .1), (.07, .185), (.16, .232), (.25, .222), (.3, .2), (.33, .222, 0), (.37, .165), (.45, .152),
          (.53, .158), (.59, .2), (.615, .25, 0), (.68, .282), (.79, .292), (.9, .262), (.965, .17), (1, 0)]
BASS = [(0, 0), (.015, .065), (.06, .11), (.14, .17), (.23, .225), (.3, .245), (.35, .262, 0), (.39, .205), (.47, .19), (.55, .198),
        (.6, .24), (.625, .3, 0), (.7, .325), (.8, .332), (.9, .3), (.965, .2), (1, 0)]


def fiddle(p, cx, yb, L, wood=VARNISH, prof=VIOLIN, neck=.37, head=.3, machine=False, chinrest=False, pin=0.0, seed=0):
    """a violin-family instrument, front view, upright; body top at yb, body length L. Returns the endpin's foot y"""
    W = L
    top = 0 if prof[0][1] == 0 else prof[0][1]
    nut = yb - L * neck
    # endpin
    if pin:
        rod(p, (cx, yb + L), (cx, yb + L + L * pin), 4, NICKEL, 2.5)
    # neck (behind the fingerboard) and the head
    nw0, nw1 = L * .07, L * .085
    p.path(poly([(cx - nw0 / 2, nut - 2), (cx + nw0 / 2, nut - 2), (cx + nw1 / 2, yb + 6), (cx - nw1 / 2, yb + 6)]), wood, width=2.4)
    pb = L * head
    box_w = L * .075
    peg_ys = [nut - pb * (.22 + .17 * i) for i in range(4)]
    if machine:
        # the bass: a flat head with geared tuners, a small scroll on top
        hd = rect_d(cx - box_w / 2, nut - pb * .9, box_w, pb * .9 + 2, 3)
        p.path(hd, wood, width=2.4)
        for i, y in enumerate(peg_ys):
            s = -1 if i % 2 == 0 else 1
            x0 = cx + s * box_w / 2
            p.rect(min(x0, x0 + s * 9), y - 2, 9, 4, BRASS, width=1.4)
            p.path(smooth([(x0 + s * 9, y - 1), (x0 + s * 14, y - 6), (x0 + s * 19, y - 5), (x0 + s * 19, y + 5), (x0 + s * 14, y + 6), (x0 + s * 9, y + 1)], t=.7), BRASS, width=1.8)
            p.circle(x0 + s * 15, y, 1.6, BRASS_D, line=False)
        p.rect(cx - box_w * .22, nut - pb * .82, box_w * .44, pb * .74, shade(wood, -.4), r=3, line=False)
        scroll(p, cx, nut - pb * .98, box_w * .62, wood)
    else:
        pegs_side(p, cx, peg_ys, box_w, EBONY, L=L * .075, head=L * .045)
        p.path(poly([(cx - box_w / 2, nut), (cx + box_w / 2, nut), (cx + box_w * .42, nut - pb * .8), (cx - box_w * .42, nut - pb * .8)]), wood, width=2.4)
        p.rect(cx - box_w * .22, nut - pb * .74, box_w * .44, pb * .68, shade(wood, -.45), r=2, line=False)
        scroll(p, cx, nut - pb * .9, box_w * .62, wood)
    # the body
    d = sym_d(cx, yb, L, W, prof)
    wood_body(p, d, (cx - L * .34, yb, cx + L * .34, yb + L), wood, grain_n=0, seed=seed, light=False)
    with clip_ref(p, d):
        k, my = .92, yb + L / 2
        p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="1.3" transform="translate(%s,%s) scale(%s)"/>' % (
            ref(p, d), shade(wood, -.35), f(cx * (1 - k)), f(my * (1 - k)), k))
        p.path(smooth([(cx - L * .2, yb + L * .08), (cx - L * .12, yb + L * .2), (cx - L * .14, yb + L * .7), (cx - L * .24, yb + L * .82),
                       (cx - L * .26, yb + L * .7), (cx - L * .2, yb + L * .5)]), shade(wood, .3), line=False, opacity=.55)
        p.path(smooth([(cx + L * .14, yb + L * .1), (cx + L * .3, yb + L * .2), (cx + L * .34, yb + L * .9), (cx + L * .2, yb + L * .95), (cx + L * .2, yb + L * .5)]),
               shade(wood, -.18), line=False, opacity=.8)
    yb_br = yb + L * .56
    f_holes(p, cx, yb_br, L * .1, L * .2, shade(wood, -.7))
    # chinrest (violin, viola) left of the tailpiece
    if chinrest:
        p.path(smooth([(cx - L * .28, yb + L * .88), (cx - L * .2, yb + L * .8), (cx - L * .07, yb + L * .86), (cx - L * .07, yb + L * .97), (cx - L * .2, yb + L * .99)]), EBONY, width=2)
    # tailpiece
    tp = smooth([(cx - L * .065, yb + L * .67, 0), (cx + L * .065, yb + L * .67, 0), (cx + L * .045, yb + L * .93), (cx, yb + L * .96), (cx - L * .045, yb + L * .93)], t=.8)
    p.path(tp, EBONY, width=2)
    # fingerboard
    fb_end = yb + L * .4
    fingerboard(p, cx, nut, fb_end, L * .06, L * .1, EBONY)
    p.rect(cx - L * .032, nut - 2, L * .064, 3, IVORY, line=False)
    bridge(p, cx, yb_br, L * .16, L * .055, MAPLE)
    tops = [(x, nut) for x in spread(cx, L * .045, 4)]
    brs = [(x, yb_br - L * .02) for x in spread(cx, L * .11, 4)]
    tails = [(x, yb + L * .69) for x in spread(cx, L * .08, 4)]
    strings(p, tops, brs, STRING, max(1, L * .009))
    strings(p, brs, tails, STRING, max(1, L * .009))
    return yb + L + L * pin


@A("violin", "Violin", word="violin", note="violin with a bow: four strings, pegs and scroll, f-holes, chinrest; held off the ground")
def violin(p):
    p.shadow(128, 150, y=GROUND - 2, opacity=.13)
    bow(p, (52, 224), (222, 70))
    with rot(p, 118, 122, -24):
        fiddle(p, 118, 94, 124, VARNISH, chinrest=True, seed=1)


@A("cello", "Cello", word="cello", note="cello standing on its spike, its bow leaning against it: pegs, deep body, long endpin")
def cello(p):
    p.shadow(128, 120)
    L = 116
    with rot(p, 128, GROUND, -6):
        fiddle(p, 128, GROUND - L - L * .17, L, "#a8501e", neck=.4, head=.27, pin=.17, seed=2)
    bow(p, (196, 226), (214, 58))


@A("double-bass", "Double bass", word="bass", note="tall double bass, upright on its spike: sloped shoulders, machine heads")
def double_bass(p):
    p.shadow(128, 116)
    L = 124
    fiddle(p, 128, GROUND - L - 6, L, "#7e3d1d", prof=BASS, neck=.42, head=.25, machine=True, pin=.05, seed=3)


# ---- guitars and lutes --------------------------------------------------------------------------------------------------
GUITAR = [(0, 0), (.02, .14), (.08, .245), (.19, .28), (.31, .25), (.43, .21), (.55, .262), (.7, .35), (.85, .345),
          (.95, .25), (1, 0)]


def headstock(p, cx, y, w, h, fill, n_left, n_right, flare=1.25, top_curve=True, tuner_fill=SILVER):
    """a flat headstock above the nut at y: widening to `flare` w at the top; tuners down each side"""
    d = smooth([(cx - w / 2, y, 0), (cx - w * flare / 2, y - h * .9), (cx - w * .3, y - h), (cx, y - h * .94), (cx + w * .3, y - h),
                (cx + w * flare / 2, y - h * .9), (cx + w / 2, y, 0)], t=.6)
    p.path(d, fill, width=2.4)
    with p.clip(d): p.rect(cx + w * .2, y - h - 4, w, h + 8, shade(fill, -.18), line=False)
    ys = lambda n: [y - h * (.25 + .6 * i / max(1, n - 1)) for i in range(n)] if n > 1 else [y - h * .55]
    for yy in ys(n_left): tuners(p, cx - w * .06, [yy], w * (1 + (y - yy) / h * (flare - 1)) * .9, sides=[-1], fill=tuner_fill)
    for yy in ys(n_right): tuners(p, cx + w * .06, [yy], w * (1 + (y - yy) / h * (flare - 1)) * .9, sides=[1], fill=tuner_fill)
    return d


@A("guitar", "Acoustic guitar", three_d="items/tools/guitar", word="guitar", note="six strings, round sound hole and rosette, pin bridge, three-a-side head")
def guitar(p):
    cx, L = 128, 112
    yb = GROUND - L - 2
    p.shadow(cx, 96, opacity=.14)
    nut = yb - 74
    headstock(p, cx, nut, 20, 34, ROSEWOOD, 3, 3)
    p.path(poly([(cx - 10, nut), (cx + 10, nut), (cx + 12, yb + 8), (cx - 12, yb + 8)]), "#b0763e", width=2.4)
    d = sym_d(cx, yb, L, L, GUITAR)
    wood_body(p, d, (cx - L * .36, yb, cx + L * .36, yb + L), SPRUCE, grain_n=6, seed=4)
    p.path(sym_d(cx, yb + 2, L - 4, L * .96, GUITAR), "none", line="#6b3f22", width=1.6)
    rosette(p, cx, yb + L * .33, L * .11, rings=2)
    # pickguard
    p.path(smooth([(cx + L * .06, yb + L * .43), (cx + L * .18, yb + L * .37), (cx + L * .23, yb + L * .47), (cx + L * .13, yb + L * .52)]), "#5a2e18", width=1.6, opacity=.9)
    fb = fingerboard(p, cx, nut, yb + L * .2, 17, 22, EBONY)
    frets(p, cx, nut, yb + L * .2, 17, 22, 14, k=.95, width=1.4, dots=(3, 5, 7, 9, 12))
    p.rect(cx - 9, nut - 2, 18, 3, IVORY, line=False)
    bridge(p, cx, yb + L * .72, L * .36, 9, ROSEWOOD, "guitar")
    p.stroke(dots_d([(x, yb + L * .72 + 2) for x in spread(cx, L * .2, 6)]), IVORY, 2.4)
    tops = [(x, nut) for x in spread(cx, 13, 6)]
    bots = [(x, yb + L * .72) for x in spread(cx, L * .2, 6)]
    strings(p, tops, bots, STRING, 1.1)


@A("electric-guitar", "Electric guitar", word="guitar", note="solid double-cutaway body, two pickups, three knobs and a switch, three-a-side head")
def electric_guitar(p):
    cx, L = 128, 100
    yb = GROUND - L - 4
    p.shadow(cx, 90, opacity=.14)
    nut = yb - 88
    headstock(p, cx, nut, 18, 30, BLACK, 3, 3, flare=1.4, tuner_fill=NICKEL)
    p.path(poly([(cx - 8.5, nut), (cx + 8.5, nut), (cx + 10, yb + 30), (cx - 10, yb + 30)]), MAPLE, width=2.4)
    # body: an offset double cutaway with horns
    W = L
    body = smooth([(cx - 12, yb + 26), (cx - 22, yb + 14), (cx - 34, yb + 16), (cx - 42, yb + 32), (cx - 52, yb + 56), (cx - 54, yb + 80),
                   (cx - 38, yb + 100), (cx, yb + 104), (cx + 40, yb + 100), (cx + 54, yb + 78), (cx + 46, yb + 50), (cx + 40, yb + 26),
                   (cx + 32, yb + 10), (cx + 20, yb + 12), (cx + 12, yb + 26)])
    red = "#c8302b"
    wood_body(p, body, (cx - 52, yb - 6, cx + 50, yb + 102), red, grain_n=0, light=False)
    guard = smooth([(cx - 12, yb + 24), (cx - 30, yb + 30), (cx - 36, yb + 62), (cx - 24, yb + 84), (cx + 6, yb + 82), (cx + 18, yb + 64),
                    (cx + 30, yb + 54), (cx + 30, yb + 34), (cx + 14, yb + 22)])
    p.path(guard, "#f4f1ea", width=1.8)
    with p.clip(body):
        p.path(smooth([(cx - 48, yb + 20), (cx - 40, yb + 40), (cx - 46, yb + 80), (cx - 56, yb + 80)]), shade(red, .3), line=False, opacity=.7)
    fingerboard(p, cx, nut, yb + 40, 15, 19, ROSEWOOD)
    frets(p, cx, nut, yb + 40, 15, 19, 21, k=.95, width=1.2, dots=(3, 5, 7, 9, 12, 15, 17))
    for y in (yb + 50, yb + 70):
        p.rect(cx - 13, y - 5, 26, 10, BLACK, r=2, width=1.6)
        p.stroke(dots_d([(x, y - 2.2) for x in spread(cx, 18, 6)] + [(x, y + 2.2) for x in spread(cx, 18, 6)]), NICKEL, 2)
    p.rect(cx - 14, yb + 80, 28, 7, NICKEL, r=2, width=1.6)
    for i, (x, y) in enumerate([(cx + 24, yb + 72), (cx + 30, yb + 84), (cx + 20, yb + 88)]):
        knob(p, x, y, 4.2, BLACK, ang=-30 + i * 40)
    p.tube(seg(cx + 26, yb + 60, cx + 32, yb + 54), BLACK, 2, width=1.2)
    tops = [(x, nut) for x in spread(cx, 11, 6)]
    bots = [(x, yb + 81) for x in spread(cx, 18, 6)]
    strings(p, tops, bots, "#eceff2", 1.1)


@A("banjo", "Banjo", note="round drum body with a white head and a ring of brackets, long neck, five strings with the short fifth string's peg")
def banjo(p):
    cx, r = 128, 52
    cy = GROUND - r - 4
    p.shadow(cx, 100, opacity=.14)
    nut = 40
    headstock(p, cx, nut, 16, 28, ROSEWOOD, 2, 2, flare=1.3)
    p.path(poly([(cx - 8, nut), (cx + 8, nut), (cx + 10, cy - r + 6), (cx - 10, cy - r + 6)]), "#9a5a2e", width=2.4)
    # the pot: resonator rim, bracket ring, head
    p.circle(cx, cy, r + 4, "#8a4b24", width=2.4)
    p.circle(cx, cy, r, NICKEL, width=2)
    p.stroke(" ".join(seg(cx + (r - 1) * math.cos(math.radians(a)), cy + (r - 1) * math.sin(math.radians(a)),
                          cx + (r + 5) * math.cos(math.radians(a)), cy + (r + 5) * math.sin(math.radians(a))) for a in range(0, 360, 15)), "#5d646b", 2.4)
    p.circle(cx, cy, r - 5, "#f5f0e2", line="#8a8f94", width=1.6)
    p.oval(cx - 18, cy - 20, 14, 9, WHITE, rot=-35, line=False, opacity=.7)
    fingerboard(p, cx, nut, cy - r * .55, 13, 17, EBONY)
    ys = frets(p, cx, nut, cy - r * .55, 13, 17, 19, k=.95, width=1.2, dots=(5, 7, 10, 12))
    # fifth string peg on the neck's side at the fifth fret
    y5 = ys[4]
    tuners(p, cx + 7, [y5], 2, sides=[1])
    # tailpiece and bridge
    p.path(poly([(cx - 7, cy + r * .45), (cx + 7, cy + r * .45), (cx + 4, cy + r - 2), (cx - 4, cy + r - 2)]), NICKEL, width=1.8)
    p.rect(cx - 14, cy + r * .2 - 2.5, 28, 5, "#d9b27a", r=1.5, width=1.6)
    tops = [(x, nut) for x in spread(cx - 1.5, 8, 4)] + [(cx + 6.5, y5)]
    brs = [(x, cy + r * .2) for x in spread(cx, 20, 5)]
    tails = [(x, cy + r * .46) for x in spread(cx, 10, 5)]
    order = [1, 2, 3, 4, 0]
    strings(p, [tops[i] for i in range(4)] + [tops[4]], [brs[i] for i in order[:4]] + [brs[0]], STRING, 1.1)
    strings(p, brs, tails, STRING, 1.1)


@A("ukulele", "Ukulele", note="small four-string guitar: rounder body, short neck with twelve frets, two-and-two pegs")
def ukulele(p):
    cx, L = 128, 98
    yb = GROUND - L - 2
    p.shadow(cx, 80, opacity=.14)
    prof = [(0, 0), (.03, .16), (.1, .25), (.22, .27), (.36, .225), (.48, .21), (.6, .27), (.76, .33), (.9, .3), (.97, .2), (1, 0)]
    koa = "#c77a3a"
    nut = yb - 66
    headstock(p, cx, nut, 22, 30, koa, 2, 2, flare=1.15)
    p.path(poly([(cx - 11, nut), (cx + 11, nut), (cx + 12, yb + 8), (cx - 12, yb + 8)]), shade(koa, -.1), width=2.4)
    d = sym_d(cx, yb, L, L, prof)
    wood_body(p, d, (cx - L * .34, yb, cx + L * .34, yb + L), koa, grain_n=5, seed=6, grain_col=shade(koa, -.3))
    p.path(sym_d(cx, yb + 2, L - 4, L * .95, prof), "none", line=IVORY, width=1.4)
    rosette(p, cx, yb + L * .37, L * .13, rings=1, ring="#f0e2c0")
    fingerboard(p, cx, nut, yb + L * .2, 19, 23, ROSEWOOD)
    frets(p, cx, nut, yb + L * .2, 19, 23, 12, k=.94, width=1.4, dots=(5, 7, 10))
    p.rect(cx - 10, nut - 2, 20, 3, IVORY, line=False)
    bridge(p, cx, yb + L * .75, L * .3, 8, ROSEWOOD, "guitar")
    strings(p, [(x, nut) for x in spread(cx, 14, 4)], [(x, yb + L * .75) for x in spread(cx, 18, 4)], STRING, 1.3)


def bowl_lute(p, cx, yb, L, prof, wood, neck, bend, pb, n_str, fretted, roses, guard=None, seed=0, neck_fill=None, rib=True):
    """a bowl-backed lute seen from the soundboard: body from yb (L long), neck up `neck`*L, the pegbox bent back by
    `bend` degrees (drawn in the picture's plane, to the left), pb long"""
    nut = yb - L * neck
    nw = L * .12
    # pegbox (behind): from the nut, turned by `bend`
    a = math.radians(bend)
    ux, uy = -math.sin(a), -math.cos(a)
    nx, ny = -uy, ux
    ex, ey = cx + ux * L * pb, nut + uy * L * pb
    w0, w1 = nw * .95, nw * .6
    box = poly([(cx + nx * w0 / 2, nut + ny * w0 / 2), (ex + nx * w1 / 2, ey + ny * w1 / 2), (ex - nx * w1 / 2, ey - ny * w1 / 2),
                (cx - nx * w0 / 2, nut - ny * w0 / 2)])
    n_pegs = max(4, (n_str + 1) // 2)
    pegs = []
    for i in range(n_pegs):
        t = .18 + .72 * i / max(1, n_pegs - 1)
        s = 1 if i % 2 == 0 else -1
        px, py = cx + ux * L * pb * t, nut + uy * L * pb * t
        w = w0 + (w1 - w0) * t
        pegs.append(seg(px - nx * (w / 2 + 9) * s, py - ny * (w / 2 + 9) * s, px + nx * (w / 2 + 2) * s, py + ny * (w / 2 + 2) * s))
    p.tube(" ".join(pegs), "#3b2a20", 3.2, width=1.6)
    p.path(box, shade(neck_fill or wood, -.05), width=2.4)
    with p.clip(box):
        p.path(poly([(cx + nx * w0 * .25, nut + ny * w0 * .25), (ex + nx * w1 * .2, ey + ny * w1 * .2), (ex - nx * w1 * .2, ey - ny * w1 * .2),
                     (cx - nx * w0 * .25, nut - ny * w0 * .25)]), shade(neck_fill or wood, -.45), line=False)
    # neck
    p.path(poly([(cx - nw / 2, nut), (cx + nw / 2, nut), (cx + nw * .6, yb + 10), (cx - nw * .6, yb + 10)]), neck_fill or wood, width=2.4)
    # body
    d = sym_d(cx, yb, L, L, prof)
    wood_body(p, d, (cx - L * .4, yb, cx + L * .4, yb + L), SPRUCE, grain_n=0, seed=seed)
    # the bowl's ribs peeping round the edge
    if rib:
        p.path(sym_d(cx, yb, L, L * 1.0, prof), "none", line=wood, width=4.5)
        p.path(sym_d(cx, yb, L, L, prof), "none", line=outline(wood), width=1.6)
    fb_end = yb + L * .14
    fingerboard(p, cx, nut, fb_end, nw * .9, nw * 1.1, EBONY)
    if fretted:
        frets(p, cx, nut, fb_end, nw * .9, nw * 1.1, fretted, col="#c9b98e", k=.9, width=1.6)
    for (t, dx, r, carved) in roses:
        rosette(p, cx + dx * L, yb + L * t, r * L, rings=1, carved=carved)
    if guard:
        p.path(guard(cx, yb, L), shade(EBONY, .12), width=1.6)
    by = yb + L * .84
    p.rect(cx - L * .17, by - 3, L * .34, 6, EBONY, r=2, width=1.8)
    tops = [(x, nut) for x in spread(cx, nw * .7, n_str)]
    bots = [(x, by) for x in spread(cx, L * .26, n_str)]
    strings(p, tops, bots, GUT, 1)


LUTE = [(0, .06), (.08, .14), (.25, .26), (.45, .34), (.65, .37), (.8, .34), (.92, .25), (.98, .12), (1, 0)]
OUD = [(0, .07), (.06, .17), (.2, .32), (.4, .41), (.6, .42), (.78, .37), (.92, .25), (.985, .1), (1, 0)]


@A("lute", "Lute", three_d="items/tools/lute", note="Renaissance lute: pear-shaped bowl, carved rose, tied frets, the pegbox bent back sharply")
def lute(p):
    p.shadow(132, 150, y=GROUND - 2, opacity=.12)
    with rot(p, 140, 140, -42):
        bowl_lute(p, 140, 120, 118, LUTE, "#8a5a32", neck=.62, bend=105, pb=.4, n_str=11, fretted=8,
                  roses=[(.36, 0, .11, True)], seed=7)


@A("oud", "Oud", three_d="items/tools/oud", note="fretless Arab lute: big rounder bowl, short neck, three rosettes, pegbox bent back less")
def oud(p):
    p.shadow(130, 150, y=GROUND - 2, opacity=.12)
    with rot(p, 128, 140, -20):
        bowl_lute(p, 128, 108, 132, OUD, "#5a2f1a", neck=.38, bend=58, pb=.36, n_str=11, fretted=0,
                  roses=[(.36, 0, .085, True), (.24, -.2, .045, True), (.24, .2, .045, True)],
                  guard=lambda cx, yb, L: smooth([(cx - L * .1, yb + L * .55), (cx + L * .1, yb + L * .55), (cx + L * .12, yb + L * .72), (cx - L * .12, yb + L * .72)]),
                  seed=8, neck_fill="#4a2818")


@A("sitar", "Sitar", three_d="items/tools/sitar", note="Indian sitar held aslant: big gourd with a flat wooden top and a wide flat bridge, a long wide neck with arched metal frets, main pegs at the head, a row of small sympathetic pegs down the side, the small upper gourd behind")
def sitar(p):
    p.shadow(112, 120, y=GROUND - 4, opacity=.12)
    wood, gourd, tabli = "#8c4a22", "#b5753a", "#d9a35e"
    with p.group("translate(130,126) rotate(38) scale(.76)"):
        gy, gr = 116, 44
        top, nb = -168, gy - gr + 4
        nw = 26
        # the upper gourd (tumba) behind the neck, near its top
        p.circle(4, -112, 19, "#c98d4c", width=2.4)
        p.oval(-4, -120, 6, 4, shade("#c98d4c", .35), rot=-30, line=False)
        # main pegs: two on the head's sides, two on its front
        for y, sd in ((-160, -1), (-150, 1), (-140, -1)):
            p.tube(seg(sd * nw / 2, y, sd * (nw / 2 + 15), y - 3), "#3b2418", 5, width=1.6)
            p.circle(sd * (nw / 2 + 16), y - 3, 4.4, "#3b2418", width=1.6)
        # the neck: long and wide, a bone nut, arched brass frets
        neck = rect_d(-nw / 2, top, nw, nb - top, 3)
        p.path(neck, wood, width=2.6)
        p.rect(-nw / 2 + 3, top + 4, nw - 6, nb - top - 8, shade(wood, .12), r=2, line=False)
        for y in (-150, -130):
            p.circle(0, y, 3.6, "#3b2418", width=1.4)
        p.rect(-nw / 2 - 2, top + 34, nw + 4, 6, IVORY, r=2, width=1.8)
        fy = [top + 50 + i * 12.6 for i in range(19)]
        p.stroke(" ".join(arc_a(0, y + 3, nw * .5, 4, 200, 340) for y in fy), BRASS_D, 3.4)
        p.stroke(" ".join(arc_a(0, y + 3, nw * .5, 4, 200, 340) for y in fy), BRASS_L, 1.6)
        # sympathetic pegs: small, in a row down the neck's side
        sy = [top + 60 + i * 14 for i in range(12)]
        p.stroke(" ".join(seg(nw / 2, y, nw / 2 + 7, y) for y in sy), "#3b2418", 3)
        p.stroke(dots_d([(nw / 2 + 8, y) for y in sy]), IVORY, 4.4)
        # the gourd and its flat wooden top (tabli) with an inlaid rim
        p.circle(0, gy, gr, gourd, width=2.6)
        with p.clip(oval_d(0, gy, gr, gr)):
            p.oval(gr * .5, gy, gr * .7, gr * 1.1, shade(gourd, -.18), line=False)
        p.oval(0, gy - 2, gr * .82, gr * .8, tabli, width=2)
        p.stroke(dots_d([(gr * .72 * math.cos(math.radians(a)), gy - 2 + gr * .7 * math.sin(math.radians(a))) for a in range(0, 360, 45)]), IVORY, 2.4)
        p.path(poly([(-10, nb - 2), (10, nb - 2), (8, gy - gr * .72), (-8, gy - gr * .72)]), wood, width=2)
        # wide flat bone bridge, the small one for the sympathetic strings, the tail
        p.rect(-15, gy + 4, 30, 8, IVORY, r=1.5, width=1.8)
        p.rect(-8, gy - 14, 16, 4, IVORY, r=1, width=1.4)
        p.rect(-4, gy + gr * .62, 8, 6, IVORY, r=2, width=1.6)
        strings(p, [(x, top + 34) for x in spread(0, 12, 5)], [(x, gy + 6) for x in spread(0, 22, 5)], "#efe9dc", 1)
        strings(p, [(x, gy + 10) for x in spread(0, 22, 5)], [(x, gy + gr * .64) for x in spread(0, 6, 5)], "#efe9dc", 1)


@A("balalaika", "Balalaika", note="Russian balalaika: triangular body, small round sound hole, three strings, long fretted neck")
def balalaika(p):
    cx = 128
    p.shadow(cx, 140)
    wood = "#e0b06a"
    ap, base = GROUND - 120, GROUND - 2
    nut = 46
    headstock(p, cx, nut, 16, 28, "#8a5532", 2, 1, flare=1.2)
    p.path(poly([(cx - 8, nut), (cx + 8, nut), (cx + 9, ap + 10), (cx - 9, ap + 10)]), "#8a5532", width=2.4)
    body = smooth([(cx - 6, ap, 0), (cx + 6, ap, 0), (cx + 40, ap + 60), (cx + 74, base - 4, 0), (cx + 70, base + 1), (cx, base + 3),
                   (cx - 70, base + 1), (cx - 74, base - 4, 0), (cx - 40, ap + 60)], t=.6)
    wood_body(p, body, (cx - 74, ap, cx + 74, base), wood, grain_n=5, seed=9)
    p.path(smooth([(cx - 4, ap + 8, 0), (cx + 4, ap + 8, 0), (cx + 36, ap + 62), (cx + 64, base - 7, 0), (cx, base - 3), (cx - 64, base - 7, 0), (cx - 36, ap + 62)], t=.6),
           "none", line="#7a4a22", width=1.4)
    # pick guard shaped like a pointed shield, sound hole
    p.path(smooth([(cx + 12, ap + 66), (cx + 40, ap + 74), (cx + 30, ap + 100), (cx + 8, ap + 92)]), "#6b3a1c", width=1.6)
    rosette(p, cx, ap + 52, 9, rings=2, ring="#7a4a22")
    fingerboard(p, cx, nut, ap + 28, 14, 18, ROSEWOOD)
    frets(p, cx, nut, ap + 28, 14, 18, 16, k=.94, width=1.3)
    by = base - 30
    p.rect(cx - 12, by - 2.5, 24, 5, "#7a4a22", r=1.5, width=1.6)
    p.rect(cx - 5, base - 14, 10, 8, NICKEL, r=2, width=1.6)
    strings(p, [(x, nut) for x in spread(cx, 8, 3)], [(x, by) for x in spread(cx, 14, 3)], "#eef0f2", 1.2)
    strings(p, [(x, by) for x in spread(cx, 14, 3)], [(x, base - 12) for x in spread(cx, 6, 3)], "#eef0f2", 1.2)


@A("harp", "Harp", three_d="items/tools/harp", word="harp", note="concert pedal harp: straight column, curved neck, slanting soundbox, red C and dark F strings, pedals")
def harp(p):
    p.shadow(120, 170)
    gold, wood = GOLD, "#b77b45"
    cx0 = 62
    # base with pedals
    p.path(smooth([(42, GROUND - 2, 0), (46, GROUND - 18), (112, GROUND - 18), (118, GROUND - 2, 0)], t=.5), shade(wood, -.15))
    p.stroke(" ".join(seg(x, GROUND - 6, x - 3, GROUND + 1) for x in range(50, 114, 9)), "#5a4632", 3)
    # soundbox: from low by the column up to the neck's far end
    sb = smooth([(70, GROUND - 14, 0), (88, GROUND - 22), (206, 66), (210, 52, 0), (198, 50, 0), (78, GROUND - 40), (66, GROUND - 22)], t=.6)
    wood_body(p, sb, (66, 50, 210, GROUND - 14), wood, grain_n=2, seed=10)
    sb_line = lambda t: (78 + (204 - 78) * t, GROUND - 30 + (58 - (GROUND - 30)) * t)
    # column (gilt) and the crown
    col = rect_d(cx0 - 7, 34, 14, GROUND - 50, 3)
    p.path(col, gold, width=2.6)
    p.sheen(col, cx0 - 4, cx0 - 1, opacity=.6)
    for y in (60, 190): p.rect(cx0 - 9, y, 18, 6, shade(gold, -.12), r=2, width=1.8)
    p.path(smooth([(cx0 - 12, 36), (cx0 - 10, 18), (cx0, 12), (cx0 + 10, 18), (cx0 + 12, 36)]), gold, width=2.4)
    # the neck (harmonic curve): from the crown down in an S to the soundbox top
    neck_y = lambda u: 26 + 32 * math.sin(math.pi * u * .8)
    neck_top = lambda t: (cx0 + (208 - cx0) * t, neck_y(t))
    pts = [neck_top(i / 10) for i in range(11)]
    p.tube(smooth(pts, closed=False), wood, 14, width=2.4)
    p.stroke(smooth([(x, y - 3) for x, y in pts], closed=False), shade(wood, .35), 2.5, .8)
    # strings: vertical, from the neck down to the soundbox's centre line
    parts = {"n": [], "r": [], "b": []}
    n = 26
    for i in range(n):
        t = (i + 1.2) / (n + 1)
        x, yb = sb_line(t)
        ty = None
        # neck curve height at that x
        u = (x - cx0) / (208 - cx0)
        ty = neck_y(u) + 7
        if yb - ty < 6: continue
        k = "r" if i % 7 == 2 else "b" if i % 7 == 6 else "n"
        parts[k].append(seg(x, ty, x, yb))
    p.stroke(" ".join(parts["n"]), "#f3ead6", 1.3)
    p.stroke(" ".join(parts["r"]), "#d8382e", 1.5)
    p.stroke(" ".join(parts["b"]), "#2d3e7a", 1.5)


@A("lyre", "Lyre", three_d="items/tools/lyre", note="Greek chelys lyre: tortoise-shell sound box, two curved horn arms, a crossbar, seven strings")
def lyre(p):
    cx = 128
    p.shadow(cx, 120)
    horn = "#e6d3a8"
    # arms
    for s in (-1, 1):
        pts = [(cx + s * 30, 168), (cx + s * 50, 130), (cx + s * 62, 84), (cx + s * 54, 46), (cx + s * 40, 24), (cx + s * 30, 20)]
        p.tube(smooth(pts, closed=False), horn, 11, width=2.6)
        p.stroke(smooth([(x - s * 2, y - 1) for x, y in pts[1:-1]], closed=False), shade(horn, .5), 2.5, .8)
    # crossbar (yoke) with the string collars
    p.path(capsule_d((cx - 62, 42), (cx + 62, 42), 11, 11), "#8a5532", width=2.4)
    p.stroke(seg(cx - 54, 39, cx + 54, 39), shade("#8a5532", .4), 2.2, .8)
    xs = spread(cx, 64, 7)
    # the tortoise shell body
    shell = oval_d(cx, 184, 58, 44)
    p.path(shell, "#8a6a3a", width=2.6)
    with p.clip(shell):
        R = random.Random(3)
        plates = [(cx, 170, 14), (cx - 26, 172, 12), (cx + 26, 172, 12), (cx - 13, 196, 12), (cx + 13, 196, 12), (cx - 40, 196, 10), (cx + 40, 196, 10),
                  (cx, 148, 12), (cx - 28, 150, 10), (cx + 28, 150, 10), (cx, 218, 12)]
        p.path(" ".join(regular_d(x, y, r, 6, 30) for x, y, r in plates), "#a8854a", line="#5a3f1e", width=1.6)
        p.oval(cx + 34, 196, 30, 46, shade("#8a6a3a", -.25), line=False, opacity=.45)
    # tailpiece and bridge on the shell
    p.rect(cx - 30, 180, 60, 5, "#5a3f1e", r=2, width=1.6)
    p.rect(cx - 16, 206, 32, 6, "#5a3f1e", r=2, width=1.6)
    for x in xs: p.circle(x, 42, 3.4, "#e8dcc2", width=1.4)
    strings(p, [(x, 44) for x in xs], [(x, 181) for x in xs], GUT, 1.3)
    strings(p, [(x, 184) for x in xs], [(x, 208) for x in spread(cx, 24, 7)], GUT, 1.3)


@A("koto", "Koto", three_d="items/tools/koto", note="long Japanese zither seen lying aslant: thirteen strings over tall movable bridges")
def koto(p):
    p.shadow(128, 220, y=GROUND - 14, opacity=.12)
    wood = "#b8743c"
    with rot(p, 128, 140, -20):
        x0, x1, y0, w = 16, 240, 126, 38
        # the side (depth) below, then the slightly domed top
        p.path(smooth([(x0, y0 + w, 0), (x1, y0 + w, 0), (x1, y0 + w + 12, 0), (x0 + 4, y0 + w + 12, 0)], t=.5), shade(wood, -.3))
        top = smooth([(x0 + 4, y0, 0), (x1 - 8, y0 - 1), (x1, y0 + 4, 0), (x1, y0 + w, 0), (x0, y0 + w, 0), (x0 - 2, y0 + 6)], t=.5)
        wood_body(p, top, (x0, y0, x1, y0 + w), wood, grain_n=3, seed=11, vertical=False, light=False)
        # end caps (dark rosewood)
        p.rect(x0 + 2, y0 - 1, 20, w + 13, "#4a2a1a", r=3, width=2)
        p.rect(x1 - 24, y0 - 1, 22, w + 13, "#4a2a1a", r=3, width=2)
        p.rect(x0 + 2, y0 + w, 20, 13, "#3a2014", line=False)
        ys = [y0 + 4 + (w - 8) * i / 12 for i in range(13)]
        strings(p, [(x0 + 14, y) for y in ys], [(x1 - 16, y) for y in ys], "#f6f0dc", 1.2)
        # bridges (ji): small inverted Y shapes in a slanting run
        for i, y in enumerate(ys):
            bx = 44 + i * 14.5 + (i % 3) * 6
            p.path(poly([(bx - 5.5, y + 4), (bx - 1.2, y - 3), (bx + 1.2, y - 3), (bx + 5.5, y + 4)]), IVORY, width=1.4)


@A("pipa", "Pipa", three_d="items/tools/pipa", note="Chinese pipa: pear-shaped body merging into the neck, four strings, chunky frets running onto the body, no sound hole")
def pipa(p):
    cx, L = 128, 110
    yb = GROUND - L - 2
    p.shadow(cx, 100, opacity=.14)
    wood = "#d6a35c"
    prof = [(0, .1), (.1, .2), (.32, .3), (.6, .36), (.82, .33), (.95, .2), (1, 0)]
    nut = yb - 48
    # pegbox (slightly back-bent), four big pegs, a ruyi-shaped top
    p.path(poly([(cx - 9, nut), (cx + 9, nut), (cx + 7, nut - 40), (cx - 7, nut - 40)]), "#7a3f1e", width=2.4)
    pegs_side(p, cx, [nut - 10, nut - 20, nut - 28, nut - 36], 14, "#5a2d14", L=16, head=6, sides=[-1, 1, -1, 1])
    p.path(smooth([(cx - 6, nut - 40), (cx - 12, nut - 48), (cx - 6, nut - 58), (cx, nut - 52), (cx + 6, nut - 58), (cx + 12, nut - 48), (cx + 6, nut - 40)]), "#7a3f1e", width=2.2)
    # neck blending into the body
    d = smooth([(cx - 9, nut, 0), (cx + 9, nut, 0)] + sym_pts(cx, yb, L, L, prof)[1:-1] + [], t=1)
    body = smooth([(cx - 10, nut, 0), (cx + 10, nut, 0), (cx + L * .1, yb), (cx + L * .2, yb + L * .1), (cx + L * .3, yb + L * .32),
                   (cx + L * .36, yb + L * .6), (cx + L * .33, yb + L * .82), (cx + L * .2, yb + L * .95), (cx, yb + L), (cx - L * .2, yb + L * .95),
                   (cx - L * .33, yb + L * .82), (cx - L * .36, yb + L * .6), (cx - L * .3, yb + L * .32), (cx - L * .2, yb + L * .1), (cx - L * .1, yb)])
    wood_body(p, body, (cx - L * .36, nut, cx + L * .36, yb + L), wood, grain_n=5, seed=12)
    # frets: four wooden xiang on the neck, then thin bamboo frets onto the soundboard
    for i in range(4):
        y = nut + 6 + i * 13
        p.rect(cx - 10 - i * 1.5, y, 20 + i * 3, 6, "#e9d3a0", r=1.5, width=1.6)
    ys = [yb + 6 + i * (L * .42) / 9 * (1 - i * .03) for i in range(10)]
    p.stroke(" ".join(seg(cx - 13 - i, y, cx + 13 + i, y) for i, y in enumerate(ys)), "#efe0b8", 3)
    p.stroke(" ".join(seg(cx - 13 - i, y + 1.6, cx + 13 + i, y + 1.6) for i, y in enumerate(ys)), "#9a7a44", 1)
    # bridge (a long carved bar) near the tail
    by = yb + L * .84
    p.path(smooth([(cx - 26, by + 3), (cx - 20, by - 4), (cx + 20, by - 4), (cx + 26, by + 3)], t=.6), "#5a2d14", width=1.8)
    strings(p, [(x, nut) for x in spread(cx, 10, 4)], [(x, by - 2) for x in spread(cx, 30, 4)], "#f2ecdc", 1.1)


@A("erhu", "Erhu", three_d="items/tools/erhu", note="Chinese two-string fiddle: tall pole with two big pegs, a small hexagonal drum with its snakeskin face to us, the qianjin loop, the bow's hair running between the strings")
def erhu(p):
    cx = 120
    p.shadow(cx + 8, 80)
    wood = "#5e2a18"
    by = 192
    # pole with its curved head and two pegs
    p.path(rect_d(cx - 4, 34, 8, by - 30, 2), wood, width=2.2)
    p.path(smooth([(cx - 4, 36), (cx - 6, 22), (cx + 2, 12), (cx + 12, 16), (cx + 10, 26), (cx + 4, 24), (cx + 4, 36)]), wood, width=2.2)
    for y in (48, 70):
        p.path(smooth([(cx + 4, y - 2.5, 0), (cx + 20, y - 3), (cx + 26, y - 7), (cx + 30, y), (cx + 26, y + 7), (cx + 20, y + 3), (cx + 4, y + 2.5, 0)], t=.8), wood, width=1.8)
        p.path(smooth([(cx - 4, y - 2), (cx - 9, y - 3), (cx - 9, y + 3), (cx - 4, y + 2)]), wood, width=1.6)
    # the drum: one hexagonal box, depth going back up-right, the snakeskin face to us
    r, dx, dy = 22, 14, -9
    pts = [(cx + r * math.cos(math.radians(a)), by + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    back = [(x + dx, y + dy) for x, y in pts]
    p.path(poly(back), shade(wood, -.1), width=2)
    for i in range(6):
        a, b = pts[i], pts[(i + 1) % 6]
        p.path(poly([a, b, back[(i + 1) % 6], back[i]]), shade(wood, .12 if i in (3, 4) else -.05), width=1.8)
    face = poly(pts)
    p.path(face, "#d9cfa8", width=2.4)
    with p.clip(face):
        p.path(" ".join(oval_d(cx - 26 + i * 8 + (j % 2) * 4, by - 24 + j * 6, 3.6, 2.6) for i in range(7) for j in range(9)), "#7a6a3a", line=False, opacity=.55)
    p.rect(cx - 12, by + 20, 30, 8, wood, r=2, width=2)
    # strings, bridge on the skin, the qianjin loop binding them to the pole
    p.stroke(seg(cx - 2, 48, cx - 2, by + 10), "#eef0f2", 1.2)
    p.rect(cx - 6, by + 4, 12, 5, "#e8dcc2", r=1, width=1.2)
    p.path(rect_d(cx - 6, 100, 12, 8, 2), "#e9d9b4", line="#8a6a3a", width=1.4)
    p.stroke(seg(cx - 6, 102.5, cx + 6, 102.5) + seg(cx - 6, 105.5, cx + 6, 105.5), "#8a6a3a", 1)
    # the bow: a slightly curved bamboo stick at a shallow slant, its pale hair band running between the strings
    a, b = (22, 182), (234, 122)
    hair = seg(a[0] + 8, a[1] - 2, b[0] - 2, b[1] + 2)
    p.stroke(hair, "#b8ad94", 6)
    p.stroke(hair, "#f6f1e2", 4)
    p.stroke(seg(cx + 2, 46, cx + 2, by + 10), "#eef0f2", 1.2)        # the near string, over the hair
    p.tube(smooth([(a[0], a[1] - 10), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 16), (b[0], b[1] - 8)], closed=False), "#d8b26a", 3.6, width=1.6)
    p.path(poly([(a[0] - 2, a[1] - 12), (a[0] + 10, a[1] - 12), (a[0] + 10, a[1]), (a[0] - 2, a[1])]), "#3a2418", width=1.4)
    p.stroke(seg(b[0], b[1] - 8, b[0] - 2, b[1] + 2), "#d8b26a", 3)


@A("shamisen", "Shamisen", three_d="items/tools/shamisen", note="Japanese shamisen: square-ish skin-covered body, long thin fretless neck, three strings, three pegs, a bachi plectrum")
def shamisen(p):
    cx = 120
    p.shadow(cx + 10, 110)
    wood = "#5a2a1a"
    by0, by1 = GROUND - 82, GROUND - 6
    # neck and head with three pegs (two on one side, one on the other)
    p.path(rect_d(cx - 5, 34, 10, by0 - 30, 2), wood, width=2.2)
    head = smooth([(cx - 6, 52, 0), (cx - 7, 24), (cx, 16), (cx + 7, 24), (cx + 6, 52, 0)], t=.7)
    p.path(head, wood, width=2.2)
    pegs_side(p, cx, [30, 44, 37], 12, IVORY, L=16, head=6, sides=[-1, -1, 1])
    # body: a square with rounded sides, white skin, a little skin patch
    body = smooth([(cx - 40, by0 + 4), (cx, by0 - 2), (cx + 40, by0 + 4), (cx + 43, (by0 + by1) / 2), (cx + 40, by1 - 4), (cx, by1 + 2),
                   (cx - 40, by1 - 4), (cx - 43, (by0 + by1) / 2)], t=.6)
    p.path(smooth([(cx - 45, by0 + 2), (cx, by0 - 5), (cx + 45, by0 + 2), (cx + 48, (by0 + by1) / 2), (cx + 45, by1 - 2), (cx, by1 + 5),
                   (cx - 45, by1 - 2), (cx - 48, (by0 + by1) / 2)], t=.6), wood, width=2.4)
    p.path(body, "#f6f1e6", line="#9a8a70", width=1.6)
    p.path(smooth([(cx + 14, by0 + 14), (cx + 34, by0 + 16), (cx + 30, by0 + 34), (cx + 14, by0 + 30)]), "#e9dcc2", line=False)
    p.rect(cx - 8, by1 - 18, 16, 5, IVORY, r=1.5, width=1.4)                 # the koma bridge
    p.stroke(seg(cx - 2, by1 + 2, cx + 2, by1 + 2), "#d84a3a", 4)
    strings(p, [(x, 52) for x in spread(cx, 5, 3)], [(x, by1 - 16) for x in spread(cx, 10, 3)], "#f2e9cc", 1.1)
    strings(p, [(x, by1 - 14) for x in spread(cx, 10, 3)], [(cx, by1 + 2)] * 3, "#f2e9cc", 1.1)
    # bachi (plectrum) leaning against the body
    # bachi: a flat ginkgo-leaf blade on a short handle, leaning across the body's lower corner
    with p.group("translate(214,229) rotate(-34)"):
        p.path(smooth([(-4, 0, 0), (4, 0, 0), (5, -34), (26, -76, 0), (0, -72), (-26, -76, 0), (-5, -34)], t=.7), "#efe6cf", width=2)
        p.stroke(seg(-1.5, -6, -2, -40), WHITE, 2, .7)
        p.rect(-5, -16, 10, 6, "#5a2a1a", r=1.5, width=1.4)


@A("hurdy-gurdy", "Hurdy-gurdy", note="crank-wheel fiddle lying as on the lap: body with a long key box over the neck (key heads in a row along its lower side), the arched wheel cover near the tail, an L-shaped crank off the tail, the pegbox ending in a scroll")
def hurdy_gurdy(p):
    p.shadow(128, 200, opacity=.12)
    wood, top = "#b06a32", "#d9a05a"
    cx, L, yb = 128, 116, 84
    prof = [(0, .12), (.15, .28), (.35, .33), (.5, .3), (.72, .4), (.9, .38), (1, .22), (1.02, 0)]
    with p.group("translate(0,22) rotate(-82 130 116)"):
        # the crank: an L-arm off the tail with its knob
        p.tube(poly([(cx, yb + L), (cx, yb + L + 16), (cx + 26, yb + L + 16)], closed=False), "#4a4d53", 4.5, width=1.6)
        p.path(capsule_d((cx + 26, yb + L + 10), (cx + 38, yb + L + 10), 9, 9), "#2f2420", width=1.6)
        # pegbox ending in a scroll, pegs
        hy = yb - 58
        pegs_side(p, cx, [hy + 14, hy + 26, hy + 38, hy + 50], 24, EBONY, L=12, head=5)
        p.path(rect_d(cx - 12, hy, 24, 62, 4), shade(wood, -.15), width=2.4)
        p.rect(cx - 7, hy + 6, 14, 50, shade(wood, -.5), r=2, line=False)
        scroll(p, cx, hy - 6, 11, shade(wood, -.15))
        # body (a little edge of rib showing)
        d = sym_d(cx, yb, L, L, prof)
        p.path(d, top, line=wood, width=4.5)
        with clip_ref(p, d):
            p.rect(cx + L * .18, yb, L * .3, L + 4, shade(top, -.14), line=False)
        outline_again(p, d, wood, 1.6)
        by = yb + L * .9
        strings(p, [(cx - 8, hy + 4), (cx + 8, hy + 4)], [(cx - 20, by), (cx + 20, by)], GUT, 1.2)
        # key box: a long box over the neck, the key heads in a row on one side (the lower side when held)
        kb = rect_d(cx - 12, yb - 6, 24, L * .6, 3)
        p.path(kb, wood, width=2.4)
        p.rect(cx - 12, yb - 6, 24, 8, shade(wood, -.2), r=2, width=1.6)
        p.stroke(seg(cx - 2, yb + 4, cx - 2, yb + L * .58), shade(wood, -.3), 1.6, .7)
        p.path(" ".join(rect_d(cx - 21, yb + 6 + i * 6.6, 9, 4.2) for i in range(10)), IVORY, line="#7a6a4a", width=1.1)
        # the arched wheel cover near the tail, the tailpiece
        wy = yb + L * .68
        p.path(smooth([(cx - 24, wy + 12, 0), (cx - 20, wy - 6), (cx, wy - 13), (cx + 20, wy - 6), (cx + 24, wy + 12, 0)], t=.8), shade(wood, -.08), width=2.2)
        p.stroke(arc_a(cx, wy + 6, 16, 12, 200, 340), shade(wood, .3), 2, .8)
        p.rect(cx - 18, by - 3, 36, 6, EBONY, r=2, width=1.6)


# ---- woodwinds ------------------------------------------------------------------------------------------------------------
def bands(p, a, b, w, ts, fill, h=5):
    """rings (joints, ferrules) across a straight body a->b at the fractions ts"""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for t, ww in ts:
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        p.path(capsule_d((x - ux * h / 2, y - uy * h / 2), (x + ux * h / 2, y + uy * h / 2), ww, ww), fill, width=1.8)


@A("flute", "Flute", three_d="items/tools/flute", word="flute", note="silver Boehm flute held aslant: head joint with lip plate, body with open-hole keys on a rod, foot joint")
def flute(p):
    p.shadow(128, 190, y=GROUND - 22, opacity=.1)
    with rot(p, 128, 128, -26):
        y, x0, x1 = 128, 14, 242
        wind_body(p, (x0 + 6, y), (x1, y), 11, 11, SILVER)
        p.path(capsule_d((x0, y), (x0 + 10, y), 12, 12), shade(SILVER, -.12), width=2)    # crown
        # lip plate with the embouchure hole
        p.oval(48, y - 3, 10, 6, shade(SILVER, .1), width=1.8)
        p.oval(48, y - 3, 4.5, 2.8, "#2a2d33", line=False)
        bands(p, (x0, y), (x1, y), 11, [(.31, 13), (.78, 13)], NICKEL, 4)
        # key rod along the top, then the keys (open-hole cups) and levers
        p.tube(seg(96, y - 7, 228, y - 7), NICKEL, 2.4, width=1.2)
        keys = [100, 112, 124, 140, 152, 164, 178, 190]
        for i, x in enumerate(keys):
            p.circle(x, y + 1, 5.2, NICKEL, line=outline(SILVER), width=1.5)
            if i in (1, 2, 3, 5, 6): p.circle(x, y + 1, 1.8, "#2a2d33", line=False)
        p.stroke(" ".join(seg(x, y - 7, x, y - 4) for x in keys), outline(SILVER), 1.4)
        for x in (208, 218, 228):
            p.circle(x, y + 1, 4.4, NICKEL, line=outline(SILVER), width=1.4)
        p.rect(196, y + 5, 14, 4, NICKEL, r=2, width=1.2)


@A("recorder", "Recorder", three_d="items/tools/recorder", note="baroque wooden recorder, upright: beak and window at the top, turned joints, seven front holes (the low ones doubled), flared foot")
def recorder(p):
    cx = 128
    p.shadow(cx, 50)
    wood = BOXWOOD
    top, bot = 16, GROUND - 2
    body = smooth([(cx - 6, top + 6, 0), (cx - 2, top, 0), (cx + 2, top, 0), (cx + 6, top + 6, 0), (cx + 10, top + 30), (cx + 11, 54, 0),
                   (cx + 8, 64, 0), (cx + 8, 112), (cx + 7, 150, 0), (cx + 10, 156, 0), (cx + 9, 190), (cx + 7, 196), (cx + 12, 212), (cx + 15, bot, 0),
                   (cx - 15, bot, 0), (cx - 12, 212), (cx - 7, 196), (cx - 9, 190), (cx - 10, 156, 0), (cx - 7, 150, 0), (cx - 8, 112), (cx - 8, 64, 0),
                   (cx - 11, 54, 0), (cx - 10, top + 30)], t=.6)
    wood_body(p, body, (cx - 15, top, cx + 15, bot), wood, grain_n=2, seed=14, light=False)
    with p.clip(body):
        p.rect(cx - 5, top, 3.5, bot - top, shade(wood, .4), line=False, opacity=.7)
    # turned rings (darker wood) at the joints
    for y, w in ((56, 24), (152, 22), (198, 16)):
        p.rect(cx - w / 2, y - 3.5, w, 7, shade(wood, -.35), r=3, width=1.6)
    # the window and labium
    p.path(poly([(cx - 5, 36), (cx + 5, 36), (cx + 5, 45), (cx - 5, 45)]), "#3a2814", width=1.4)
    p.path(poly([(cx - 5, 45), (cx + 5, 45), (cx + 3, 49), (cx - 3, 49)]), shade(wood, -.15), line=False)
    ys = [76, 89, 102, 117, 130, 143]
    tone_holes(p, [(cx, y) for y in ys], 2.6, "#2a1a0e")
    tone_holes(p, [(cx - 2.5, 166), (cx + 2.5, 166), (cx - 2.5, 179), (cx + 2.5, 179)], 1.6, "#2a1a0e")
    p.oval(cx, bot - 1, 9, 2.5, "#3a2814", line=False)


@A("pan-pipes", "Pan pipes", word="pipe", note="raft of cane pipes, each shorter than the last, closed at the foot, bound with cord")
def pan_pipes(p):
    p.shadow(128, 190, y=GROUND - 12, opacity=.12)
    n, w, x0, top = 11, 16.5, 38, 46
    cane = CANE
    for i in range(n):
        x = x0 + i * w
        L = 172 - i * 11.5
        d = rect_d(x, top, w, L, (2, 2, 6, 6))
        p.path(d, cane if i % 2 == 0 else shade(cane, -.06), width=2)
        with p.clip(d):
            p.rect(x + w * .62, top, w * .4, L, shade(cane, -.18), line=False)
            p.rect(x + 3, top, 2.5, L, shade(cane, .4), line=False, opacity=.8)
            node = top + L * .62
            p.stroke(seg(x, node, x + w, node), shade(cane, -.35), 2)
        p.oval(x + w / 2, top + 1, w * .36, 3, "#3a2a14", line=False)
    # cord bindings and a split-cane brace across the front
    for y in (78, 100):
        p.path(capsule_d((x0 - 4, y), (x0 + n * w + 4, y), 9, 9), "#a8763a", width=2)
        p.stroke(" ".join(seg(x0 + i * 7, y - 3, x0 + i * 7 + 4, y + 3) for i in range(int(n * w / 7) + 1)), shade("#a8763a", -.3), 1.3)


@A("ney", "Ney", three_d="items/tools/ney", note="end-blown cane flute held aslant: nine segments between nodes, six front holes, a horn cap at the blowing end, metal rings")
def ney(p):
    p.shadow(128, 160, y=GROUND - 6, opacity=.1)
    a, b = (72, 30), (196, 226)
    wind_body(p, a, b, 13, 15, CANE)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -uy, ux
    pt = lambda t, o=0: (a[0] + ux * L * t + nx * o, a[1] + uy * L * t + ny * o)
    for k in range(1, 9):
        t = k / 9
        q0, q1 = pt(t, -7.5), pt(t, 7.5)
        p.stroke(seg(*q0, *q1), shade(CANE, -.35), 2.2)
    bands(p, a, b, 13, [(.03, 16), (.97, 18)], NICKEL, 5)
    p.path(capsule_d(pt(-.06), pt(.02), 11, 14), "#2e2622", width=2)     # the bashpare (blowing cap)
    tone_holes(p, [pt(t) for t in (.56, .62, .68, .76, .82, .88)], 2.4, "#3a2a14")


@A("aulos", "Aulos", three_d="items/tools/aulos", note="ancient Greek double pipe: two reed pipes splayed in a V from bulb-shaped reed sockets, finger holes, bronze rings")
def aulos(p):
    p.shadow(128, 160, y=GROUND - 4, opacity=.12)
    wood = "#c9935a"
    for s in (-1, 1):
        a, b = (128 + s * 8, 52), (128 + s * 66, 222)
        wind_body(p, a, b, 9, 12, wood)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        pt = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        bands(p, a, b, 9, [(.08, 11), (.4, 12), (.72, 13), (.99, 14)], BRASS, 3.5)
        tone_holes(p, [pt(t) for t in (.48, .56, .64, .82, .88)], 2.2, "#3a2414")
        # bulb (holmos) and reed
        p.oval(a[0] + s * 0, a[1] - 10, 6.5, 10, wood, width=2)
        p.path(poly([(a[0] - 2.5, a[1] - 18), (a[0] + 2.5, a[1] - 18), (a[0] + 1.5, a[1] - 32), (a[0] - 1.5, a[1] - 32)]), "#e3c98a", width=1.6)
    # the leather mouth strap (phorbeia) looped behind
    p.stroke(arc_a(128, 36, 30, 14, 200, 340), "#7a4a2a", 4)


@A("clarinet", "Clarinet", word="clarinet", note="black clarinet, upright: mouthpiece and ligature, barrel, two joints with silver keys and rings, flared bell")
def clarinet(p):
    cx = 128
    p.shadow(cx, 60)
    blk, top, bot = "#2c2d33", 14, GROUND - 2
    # mouthpiece with reed and ligature
    p.path(smooth([(cx - 5, top + 2, 0), (cx + 5, top + 2, 0), (cx + 7, top + 28, 0), (cx - 7, top + 28, 0)], t=.3), blk, width=2)
    p.rect(cx - 8, top + 14, 16, 7, SILVER, r=2, width=1.6)
    # barrel, upper and lower joints, bell
    p.rect(cx - 9, top + 28, 18, 18, blk, r=4, width=2.2)
    body = rect_d(cx - 7, top + 46, 14, 150, 1)
    p.path(body, blk, width=2.4)
    p.sheen(body, cx - 4, cx - 1.5, opacity=.25)
    d = smooth([(cx - 7, 202, 0), (cx + 7, 202, 0), (cx + 9, 212), (cx + 15, 222), (cx + 22, bot, 0), (cx - 22, bot, 0), (cx - 15, 222), (cx - 9, 212)], t=.7)
    p.path(d, blk, width=2.4)
    p.sheen(d, cx - 12, cx - 8, opacity=.2)
    for y in (top + 46, 122, 128, 200):
        p.rect(cx - 9, y - 2.5, 18, 5, SILVER, r=2, width=1.4)
    # keys: rings round holes, rods, a few levers
    holes = [72, 84, 96, 146, 158, 170]
    for y in holes:
        p.circle(cx, y, 4.2, SILVER, line=outline(SILVER), width=1.4)
        p.circle(cx, y, 1.9, "#151619", line=False)
    p.tube(seg(cx + 6, 66, cx + 6, 116), SILVER, 2, width=1.1)
    p.tube(seg(cx + 6, 136, cx + 6, 194), SILVER, 2, width=1.1)
    for y in (60, 106, 112, 182, 188):
        p.rect(cx + 2, y - 2, 10, 4, SILVER, r=2, width=1.2)
    p.rect(cx - 12, 186, 8, 5, SILVER, r=2, width=1.2)


@A("saxophone", "Saxophone", word="saxophone", note="brass alto sax, upright: crook and black mouthpiece, conical body with pearl-topped key cups, the U-bow and the up-turned bell")
def saxophone(p):
    p.shadow(132, 110)
    # crook (neck) and mouthpiece
    brass_tube(p, smooth([(98, 34), (106, 38), (112, 48), (114, 60)], closed=False), 7)
    p.path(capsule_d((84, 28), (100, 35), 7, 6), "#26272b", width=1.8)
    # body: one conical ribbon down to the bow and up into the bell tube
    cl = [(114, 56), (117, 96), (122, 140), (130, 180), (144, 204), (164, 212), (182, 202), (189, 180), (191, 156)]
    ws = [12, 15, 19, 24, 28, 30, 31, 32, 34]
    body = ribbon_d(cl, ws)
    p.path(body, BRASS, width=2.6)
    with p.clip(body):
        p.stroke(smooth([(x - w * .25, y) for (x, y), w in zip(cl[:5], ws[:5])], closed=False), BRASS_L, 3.5, .8)
        p.stroke(smooth([(x + w * .3, y) for (x, y), w in zip(cl[1:6], ws[1:6])], closed=False), BRASS_D, 3, .5)
    p.rect(150, 202, 30, 8, BRASS_D, r=3, width=1.8)    # the bow guard
    bell(p, (191, 160), (198, 104), 17, 34, BRASS, k=2.4, mouth=True, depth=.3)
    # key cups with mother-of-pearl tops down the front, side keys and rods
    p.tube(seg(108, 76, 116, 168), BRASS_D, 2, width=1)
    for i, y in enumerate((78, 92, 106, 122, 136, 150)):
        x = 110 + (y - 60) * .1
        p.circle(x, y, 5.2, BRASS_D, line=outline(BRASS), width=1.5)
        p.circle(x, y, 3.1, IVORY, line=False)
    for (x, y) in ((136, 170), (140, 186), (124, 120)):
        p.circle(x, y, 6, BRASS_D, line=outline(BRASS), width=1.6)
    p.oval(102, 30, 3, 2, "#cdbb94", line=False)


# ---- brass ------------------------------------------------------------------------------------------------------------------
def mouthpiece(p, a, b, fill=SILVER):
    p.path(capsule_d(a, b, 5, 3.5), fill, width=1.6)
    p.path(capsule_d((a[0] + (b[0] - a[0]) * -.05, a[1] + (b[1] - a[1]) * -.05), (a[0] + (b[0] - a[0]) * .2, a[1] + (b[1] - a[1]) * .2), 9, 7), fill, width=1.6)


@A("trumpet", "Trumpet", three_d="items/tools/trumpet", word="trumpet", note="trumpet seen from the side, bell to the right: three piston valves, lead pipe, tuning slide, flared bell")
def trumpet(p):
    p.shadow(128, 190, y=GROUND - 30, opacity=.1)
    w = 7
    # the bell's back bow and bell tube along the top
    brass_tube(p, smooth([(118, 134), (82, 134), (64, 112), (82, 92), (150, 92)], closed=False), w)
    # main tuning slide: lead pipe forward, crook, back into the valves
    brass_tube(p, smooth([(40, 114), (150, 114), (188, 114), (198, 124), (188, 136), (150, 136)], closed=False), w)
    # valve slides below
    for x, dy in ((118, 20), (132, 14), (146, 26)):
        brass_tube(p, smooth([(x - 4, 140), (x - 4, 140 + dy), (x + 2, 146 + dy), (x + 8, 140 + dy), (x + 8, 138)], closed=False), 5)
    bell(p, (148, 92), (234, 92), 4, 30, BRASS, k=3.2, mouth=False, depth=.2)
    for x in (118, 132, 146):
        valve(p, x, 100, 12, 46)
    mouthpiece(p, (20, 114), (40, 114))
    # finger hook and a brace
    p.tube(seg(96, 92, 96, 114), BRASS, 3, width=1.4)


@A("trombone", "Trombone", word="trombone", note="slide trombone from the side: the long U-shaped slide, the bell section and its tuning bow, bell to the right")
def trombone(p):
    p.shadow(128, 210, y=GROUND - 40, opacity=.1)
    w = 6
    # bell section: from the slide lock back to the tuning bow, then forward to the bell
    brass_tube(p, smooth([(78, 128), (40, 128), (24, 114), (40, 98), (120, 98)], closed=False), w)
    bell(p, (118, 98), (196, 98), 4, 34, BRASS, k=3.2, depth=.2)
    # the slide: two long parallel tubes, the crook at the far end, a brace
    brass_tube(p, smooth([(72, 140), (232, 140), (244, 149), (232, 158), (84, 158)], closed=False), 6)
    p.tube(seg(84, 140, 84, 158), BRASS_D, 3, width=1.4)
    p.tube(seg(200, 140, 200, 158), BRASS_D, 3, width=1.4)
    p.rect(64, 134, 22, 30, BRASS, r=4, width=2)          # slide lock
    p.tube(seg(78, 128, 78, 136), BRASS, 5, width=1.6)
    p.tube(seg(98, 100, 98, 136), BRASS, 3, width=1.4)
    mouthpiece(p, (44, 140), (64, 140))


@A("french-horn", "French horn", word="horn", note="coiled orchestral horn: round coils of tubing, three rotary valves with levers, a wide bell")
def french_horn(p):
    p.shadow(128, 170, opacity=.12)
    cx, cy = 116, 108
    for r, w in ((70, 7), (60, 6), (50, 6)):
        brass_tube(p, arc_a(cx, cy, r, r * .92, -10, 340), w)
    bell(p, (cx + 26, cy + 62), (cx + 78, cy + 98), 9, 42, BRASS, k=2.2, mouth=True, depth=.3)
    # lead pipe from the mouthpiece into the valve cluster
    brass_tube(p, smooth([(cx - 66, cy - 34), (cx - 40, cy - 20), (cx - 18, cy - 8)], closed=False), 5)
    mouthpiece(p, (cx - 86, cy - 44), (cx - 66, cy - 34))
    # valve block: three rotors on a plate, their tubing slides
    for i in range(3):
        brass_tube(p, smooth([(cx - 4 + i * 16, cy + 4), (cx - 4 + i * 16, cy + 30 + i * 4), (cx + 4 + i * 16, cy + 36 + i * 4), (cx + 12 + i * 16, cy + 24)], closed=False), 4.5)
    p.rect(cx - 14, cy - 18, 54, 22, shade(BRASS, -.08), r=6, width=2)
    for i in range(3):
        rotary(p, cx - 4 + i * 16, cy - 7, 7, BRASS, ang=-110)


@A("tuba", "Tuba", word="tuba", note="large upright tuba: wide bell at the top, a fat conical body down to the bow, four piston valves on the front")
def tuba(p):
    p.shadow(128, 130)
    # the narrow branch on the left rising from the bottom bow to the valves
    brass_tube(p, smooth([(150, 214), (110, 220), (84, 206), (80, 170), (88, 140)], closed=False), 14)
    body = smooth([(140, 90, 0), (176, 90, 0), (180, 150), (178, 200), (162, 220), (140, 224), (124, 214), (138, 196), (144, 150)], t=.8)
    p.path(body, BRASS, width=2.6)
    with p.clip(body):
        p.stroke(smooth([(150, 92), (152, 150), (148, 196), (136, 214)], closed=False), BRASS_L, 5, .8)
        p.stroke(smooth([(172, 96), (174, 160), (168, 204)], closed=False), BRASS_D, 6, .5)
    bell(p, (158, 96), (152, 32), 18, 50, BRASS, k=2.2, mouth=True, depth=.24)
    # tubing loops between the valves and the body
    brass_tube(p, smooth([(84, 128), (66, 108), (78, 84), (108, 86), (118, 104)], closed=False), 7)
    brass_tube(p, smooth([(112, 160), (112, 178), (138, 182)], closed=False), 7)
    for i, x in enumerate((94, 108, 122, 136)):
        valve(p, x, 118, 12, 40)
    brass_tube(p, smooth([(72, 112), (58, 96), (50, 80)], closed=False), 4)
    mouthpiece(p, (44, 66), (52, 80))


@A("hunting-horn", "Hunting horn", three_d="items/tools/hunting-horn", note="valveless coiled hunting horn hung by its cord: one wide ring of tubing with a leather-wrapped grip, a modest bell")
def hunting_horn(p):
    cx, cy, r = 122, 136, 66
    # hung by its cord from a peg
    p.stroke(smooth([(cx - 44, cy - 50), (cx - 4, 20), (cx + 40, cy - 52)], closed=False), "#a83a2a", 3)
    p.circle(cx - 4, 18, 5, "#6e4320", width=1.6)
    brass_tube(p, arc_a(cx, cy, r, r, 20, 380), 8)
    brass_tube(p, arc_a(cx, cy, r - 10, r - 10, 30, 200), 6)
    # leather wrap on the top of the coil
    p.stroke(arc_a(cx, cy, r, r, 235, 300), "#2f5a3a", 13)
    p.stroke(" ".join(seg(cx + (r - 7) * math.cos(math.radians(a)), cy + (r - 7) * math.sin(math.radians(a)),
                          cx + (r + 7) * math.cos(math.radians(a)), cy + (r + 7) * math.sin(math.radians(a))) for a in range(238, 300, 8)), "#1f3d27", 1.6)
    bell(p, (cx + r * .94, cy + r * .34), (cx + 104, cy + 70), 5, 30, BRASS, k=2.6, mouth=True, depth=.3)
    mouthpiece(p, (cx - 30, cy - 10), (cx - 52, cy - 19))


@A("alphorn", "Alphorn", note="very long wooden alpine horn lying aslant, its up-turned bell resting on the ground, bound with cane bands")
def alphorn(p):
    p.shadow(204, 70, opacity=.14)
    wood, a, b = "#c48a4e", (18, 26), (168, 192)
    wind_body(p, a, b, 6, 15, wood)
    p.path(capsule_d((14, 22), (26, 34), 9, 9), "#5a3a22", width=1.8)
    # the bend into the bell, the bell itself
    bend = smooth([(162, 186), (176, 204), (192, 212)], closed=False)
    brass_tube(p, bend, 17, wood, light=False)
    bell(p, (188, 212), (230, 196), 9, 30, wood, k=2.4, mouth=True, depth=.32)
    # cane bindings
    for t in (.2, .42, .62, .8, .93):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        w = 6 + 9 * t
        bands(p, (x - 1, y - 1.1), (x + 1, y + 1.1), w, [(.5, w + 4)], "#6e4320", 4)


@A("didgeridoo", "Didgeridoo", note="Australian didgeridoo: a long hollowed trunk, ochre with painted dot bands, a beeswax mouthpiece")
def didgeridoo(p):
    p.shadow(132, 70)
    with rot(p, 128, GROUND, 8):
        top, bot = 12, GROUND - 2
        tube = smooth([(119, top, 0), (137, top, 0), (139, 80), (142, 150), (146, bot - 8), (145, bot, 0), (111, bot, 0), (110, bot - 8),
                       (114, 150), (117, 80)], t=.7)
        ochre = "#b8542b"
        wood_body(p, tube, (110, top, 146, bot), ochre, grain_n=0, light=False)
        with p.clip(tube):
            p.rect(108, 60, 40, 10, "#e9d6b0", line=False)
            p.rect(108, 120, 40, 22, "#2a1d16", line=False)
            p.stroke(dots_d([(113 + i * 6.5, 131) for i in range(6)]), "#f2e6c8", 3.6)
            p.stroke(" ".join(smooth([(108, y), (118, y - 5), (128, y), (138, y - 5), (148, y)], closed=False) for y in (90, 104, 166, 180)), "#f2c75a", 2.4)
            p.stroke(dots_d([(112 + i * 6, y) for i in range(7) for y in (76, 196, 212)]), "#f6efe2", 3)
            p.rect(108, 150, 40, 6, "#e9d6b0", line=False)
        p.path(tube, "none", line=outline(ochre))
        p.oval(128, top + 2, 10, 4, "#2a1a10", width=2)


def tartan(p, d, box, ground="#b52a2e", a="#1f3f2c", b="#1f2c4a", step=26):
    x0, y0, x1, y1 = box
    with p.clip(d):
        p.rect(x0, y0, x1 - x0, y1 - y0, ground, line=False)
        p.path(" ".join(rect_d(x0 + i * step, y0, step * .38, y1 - y0) for i in range(int((x1 - x0) / step) + 1)), a, line=False, opacity=.6)
        p.path(" ".join(rect_d(x0, y0 + i * step, x1 - x0, step * .38) for i in range(int((y1 - y0) / step) + 1)), a, line=False, opacity=.6)
        p.stroke(" ".join(seg(x0 + i * step + step * .7, y0, x0 + i * step + step * .7, y1) for i in range(int((x1 - x0) / step) + 1)), "#f2d35a", 1.4, .8)
        p.stroke(" ".join(seg(x0, y0 + i * step + step * .7, x1, y0 + i * step + step * .7) for i in range(int((y1 - y0) / step) + 1)), b, 3, .7)


@A("bagpipes", "Bagpipes", note="Highland bagpipes: a tartan-covered bag, three drones with ivory mounts and a cord, the chanter below, the blowpipe")
def bagpipes(p):
    p.shadow(130, 120, y=GROUND - 2, opacity=.12)
    ebony, mount = "#2c2624", IVORY
    # drones (behind the bag): two tenors and the longer bass, going up to the left
    for (a, b, w) in (((114, 120), (72, 40), 9), ((126, 116), (98, 54), 9), ((102, 128), (46, 22), 10)):
        p.path(capsule_d(a, b, w, w * .9), ebony, width=2.2)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        for t in (.35, .62):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            p.circle(x, y, w * .75, mount, width=1.6)
        p.path(capsule_d((b[0] + (a[0] - b[0]) * .04, b[1] + (a[1] - b[1]) * .04), (b[0] - (a[0] - b[0]) * .05, b[1] - (a[1] - b[1]) * .05), w * 1.6, w * 1.6), ebony, width=2)
        p.oval(b[0], b[1], w * .8, w * .5, mount, rot=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + 90, width=1.4)
    # drone cord with tassels
    p.stroke(smooth([(60, 56), (80, 76), (102, 66)], closed=False), "#c8372d", 2.6)
    # blowpipe to the right, up
    p.path(capsule_d((150, 112), (196, 50), 8, 7), ebony, width=2.2)
    p.circle(168, 88, 6, mount, width=1.6)
    p.path(capsule_d((194, 52), (204, 38), 6, 5), "#e9dcc2", width=1.6)
    # the bag (tartan), its velvet edge
    bag = smooth([(92, 126), (122, 104), (164, 108), (192, 136), (188, 176), (160, 196), (120, 190), (96, 166)])
    p.path(bag, "#b52a2e", width=2.6)
    tartan(p, bag, (80, 96, 200, 204))
    p.path(bag, "none", line="#1d1a1a", width=2.6)
    p.stroke(smooth([(96, 130), (124, 108), (164, 112)], closed=False), "#20202a", 5, .6)
    # chanter hanging below with finger holes
    p.path(smooth([(152, 186, 0), (160, 186, 0), (168, 220), (176, 232, 0), (154, 232, 0), (156, 220)], t=.6), ebony, width=2.2)
    p.circle(156, 188, 6, mount, width=1.6)
    tone_holes(p, [(157 + i * 1.3, 198 + i * 6) for i in range(4)], 1.6, "#c9b98e")
    p.rect(152, 226, 26, 5, mount, r=2, width=1.4)


@A("accordion", "Accordion", word="accordion", note="piano accordion from the front: treble keyboard down the left edge, pleated bellows with corner guards, the bass end with its buttons")
def accordion(p):
    p.shadow(128, 200, opacity=.12)
    y0, y1 = 40, 222
    red = "#c62f35"
    # treble box: front face with a chrome grille, the keyboard on its left edge
    tb = rect_d(36, y0, 58, y1 - y0, 6)
    p.path(tb, red, width=2.6)
    with p.clip(tb):
        p.rect(36, y0, 14, y1 - y0, shade(red, .25), line=False, opacity=.4)
    g = rect_d(48, y0 + 12, 38, 64, 4)
    p.path(g, NICKEL, width=1.8)
    with p.clip(g):
        p.stroke(" ".join(seg(48, y0 + 16 + i * 6, 86, y0 + 16 + i * 6) for i in range(10)), "#555a62", 2.2)
    p.stroke(dots_d([(60, 136), (72, 136), (60, 148), (72, 148)]), "#f2f2f2", 4)
    # keyboard (keys lying across, the black ones from the left)
    kx, kw = 18, 20
    n = 20
    kh = (y1 - y0 - 14) / n
    p.rect(kx, y0 + 6, kw, y1 - y0 - 12, IVORY, line="#4a4640", width=1.8)
    p.stroke(" ".join(seg(kx, y0 + 6 + i * kh, kx + kw, y0 + 6 + i * kh) for i in range(1, n)), "#4a4640", 1)
    p.path(" ".join(rect_d(kx, y0 + 6 + (i + 1) * kh - kh * .3, kw * .58, kh * .6, 1) for i in range(n - 1) if i % 7 in (0, 1, 3, 4, 5)), BLACK, line=outline(BLACK), width=1)
    # bellows: vertical pleats, metal corner guards
    bx0, bx1 = 94, 174
    n = 10
    pw = (bx1 - bx0) / n
    for i in range(n):
        x = bx0 + i * pw
        p.path(poly([(x, y0 + 6), (x + pw, y0 + 6), (x + pw, y1 - 6), (x, y1 - 6)]), "#2b2b30" if i % 2 == 0 else "#3d3d46", width=1.6)
    p.stroke(" ".join(seg(bx0 + i * pw + pw / 2, y0 + 8, bx0 + i * pw + pw / 2, y1 - 8) for i in range(n)), "#e8e8ec", 1.2, .6)
    for y in (y0 + 6, y1 - 18):
        p.path(" ".join(rect_d(bx0 + i * pw + 1, y, pw - 2, 12, 2) for i in range(n)), NICKEL, line="#5d646b", width=1.2)
    # bass end with the button board
    p.path(rect_d(174, y0, 52, y1 - y0, 6), red, width=2.6)
    p.path(rect_d(184, y0 + 18, 34, y1 - y0 - 36, 4), shade(red, -.25), width=1.6)
    pts = [(190 + c * 7 + (r % 2) * 3.5, y0 + 26 + r * 9) for r in range(16) for c in range(4)]
    p.stroke(dots_d(pts), "#f4f1ea", 5)
    p.stroke(dots_d(pts[9:10] + pts[37:38]), "#a8b8c8", 5)
    p.path(rect_d(206, y0 + 6, 12, y1 - y0 - 12, 5), "#3a2a22", width=1.6)   # hand strap


@A("harmonica", "Harmonica", note="mouth organ: a wooden comb with ten holes between two chrome cover plates, seen from the front and a little above")
def harmonica(p):
    p.shadow(128, 200, y=GROUND - 50, opacity=.12)
    x, y, w, h, dx, dy = 24, 112, 194, 42, 16, 30
    fd, td, sd = p.box(x, y, w, h, dx, dy, SILVER, top=shade(SILVER, .2), side=shade(SILVER, -.2))
    p.sheen(td, 40, 70, opacity=.6, slant=-60)
    # the comb strip and its holes
    p.rect(x, y + 13, w, 16, "#8a5532", width=1.8)
    holes = [x + 8 + i * (w - 16) / 10 for i in range(10)]
    p.path(" ".join(rect_d(hx + 2, y + 16, (w - 16) / 10 - 4, 10, 1.5) for hx in holes), "#2a1a10", line=False)
    p.rect(x + w, y + 13, 4, 16, shade("#8a5532", -.3), line=False)
    # cover plates: front lip bands, screws
    p.sheen(fd, x + 30, x + 44, opacity=.5)
    p.stroke(dots_d([(x + 8, y + 6), (x + w - 8, y + 6), (x + 8, y + 36), (x + w - 8, y + 36)]), "#7d858e", 3.4)
    p.stroke(seg(x + 4, y + 3, x + w - 4, y + 3), WHITE, 1.4, .7)


@A("whistle", "Whistle", word="whistle", note="metal pea whistle from the side: a round barrel, the flat mouthpiece running into it, the window slot on top (its cork pea glimpsed), a lanyard ring")
def whistle(p):
    p.shadow(140, 150, opacity=.12)
    chrome = SILVER
    cx, cy, r = 164, 146, 52
    # lanyard through the ring under the mouthpiece
    p.stroke(smooth([(70, 136), (54, 172), (60, 210), (82, 214), (90, 176)]), "#d23f31", 4)
    body = smooth([(30, 94, 0), (cx, 94, 0), (cx + r * .72, cy - r * .7), (cx + r, cy), (cx + r * .7, cy + r * .7), (cx, cy + r),
                   (cx - r * .7, cy + r * .7), (cx - r * .98, cy + r * .18), (cx - r * .84, 124, 0), (30, 124, 0)], t=.9)
    p.path(body, chrome, width=2.8)
    with p.clip(body):
        p.oval(cx + 24, cy + 20, 44, 44, shade(chrome, -.15), line=False)
        p.rect(30, 99, 120, 5, WHITE, line=False, opacity=.75)
        p.oval(cx - 22, cy - 6, 10, 26, WHITE, rot=20, line=False, opacity=.5)
    # the barrel's end face, a pressed rim round it
    p.circle(cx, cy, r - 8, "none", line=shade(chrome, -.3), width=1.6)
    p.stroke(arc_a(cx, cy, r - 12, r - 12, 200, 260), WHITE, 2, .7)
    # the mouthpiece's end and the window slot with its cutting edge
    p.rect(26, 92, 10, 34, shade(chrome, -.1), r=3, width=2)
    p.path(poly([(cx - 22, 94), (cx + 8, 94), (cx + 2, 106), (cx - 18, 106)]), "#2d3036", width=1.6)
    p.oval(cx - 8, 104, 6, 2.6, "#c99a5a", line=False)
    # lanyard ring
    p.circle(70, 132, 7, "none", line=outline(chrome), width=5.5)
    p.circle(70, 132, 7, "none", line=chrome, width=2.6)


# ---- keyboards --------------------------------------------------------------------------------------------------------------
def oblique(ox, oy, kx=.55, ky=.32):
    return lambda X, Y, Z: (ox + X + Z * kx, oy - Y - Z * ky)


def _area(pts):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2


def wing(p, P, plan, y0, y1, fill, side=None, top=None):
    """a wing-shaped case: plan = [(X, Z)] round the rim, walls y0..y1; only the walls facing us (by their winding on
    the screen) are drawn, the ones turned more aside in the side tone; then the top rim"""
    side = side or shade(fill, -.15)
    n = len(plan)
    walls = []
    for i in range(n):
        (xa, za), (xb, zb) = plan[i], plan[(i + 1) % n]
        q = [P(xa, y1, za), P(xb, y1, zb), P(xb, y0, zb), P(xa, y0, za)]
        ar = _area(q)
        if ar > 0: walls.append((q, ar / (math.hypot(xb - xa, zb - za) or 1)))
    for q, k in walls:
        p.path(poly(q), fill if k > .55 * max(kk for _, kk in walls) else side, width=2)
    rim = poly([P(x, y1, z) for x, z in plan])
    p.path(rim, top or shade(fill, .1), width=2.2)
    return rim


GRAND = [(0, 0), (1, 0), (1, .07), (.95, .17), (.83, .27), (.69, .37), (.6, .47), (.56, .57), (.5, .67), (.39, .77), (.2, .83), (.05, .82), (0, .77)]


def lid_on_spine(P, plan, y1, a):
    """a lid hinged along the spine (X = 0) at height y1, raised by a degrees: plan points -> screen"""
    a = math.radians(a)
    return lambda x, z: P(x * math.cos(a), y1 + x * math.sin(a), z)


def legx(p, P, X, Z, y0, c, w=13):
    """a grand's tapered leg under the case at (X, Z) (its width along Z), a castor at its foot"""
    p.path(poly([P(X, y0, Z - w / 2), P(X, y0, Z + w / 2), P(X, 6, Z + w * .3), P(X, 6, Z - w * .3)]), c, width=2)
    x, y = P(X, 3, Z)
    p.oval(x, y, w * .4, 3.5, "#c79a3c", width=1.4)


def side_view(ox, oy, W, kx=.3, ky=.4):
    """the keyboard end at the left, the bentside (X = W) nearest: farther things (smaller X) shift up and left"""
    return lambda X, Y, Z: (ox + Z - (W - X) * kx, oy - Y - (W - X) * ky)


@A("piano", "Grand piano", word="piano", note="grand piano from the keyboard end, a little to the right: the wing-shaped case with its curved side, the lid hinged on the straight side and raised on its prop, the key bed, three legs and the pedal lyre")
def piano(p):
    W, D = 112, 176
    P = lambda X, Y, Z: (98 + X - Z * .4, 226 - Y - Z * .32)    # the case recedes up and to the left
    plan = [(x * W, z * D) for x, z in GRAND]
    blk, blk_s, blk_t, gold = "#2a2b30", "#1c1d21", "#3a3b42", "#c79a3c"
    p.shadow(136, 210, opacity=.14)
    y0, y1 = 58, 82

    def leg(X, Z, c, w=12):
        p.path(poly([P(X - w / 2, y0, Z), P(X + w / 2, y0, Z), P(X + w * .3, 6, Z), P(X - w * .3, 6, Z)]), c, width=2)
        x, y = P(X, 3, Z)
        p.oval(x, y, w * .45, 3.5, gold, width=1.4)
    leg(W * .3, D * .74, blk_s)
    wing(p, P, plan, y0, y1, blk, side=blk_s, top=blk_t)
    inner = poly([P(x * .9 + 6, y1, z * .92 + 6) for x, z in plan[1:-1]] + [P(6, y1, plan[-1][1] * .92), P(6, y1, 8)])
    p.path(inner, gold, width=1.6)                            # the gilt iron frame and the strings
    with p.clip(inner):
        p.stroke(" ".join(poly([P(x, y1, 10), P(x * .3 + 8, y1, 160)], closed=False) for x in range(12, 110, 5)), "#f0e6c8", 1, .8)
    # the lid: hinged along the straight left side (the spine), raised; its prop from the rim on the curved side
    a = 40
    L = lid_on_spine(P, plan, y1, a)
    p.tube(poly([P(W * .8, y1, D * .3), L(W * .74, D * .3)], closed=False), "#111216", 3.4, width=1.2)
    lid = poly([L(x, z) for x, z in plan])
    p.path(lid, "#3c3d45", width=2.4)
    with p.clip(lid):
        p.path(poly([L(W * .5, -10), L(W * .68, -10), L(W * .45, D), L(W * .3, D)]), "#8a8c96", line=False, opacity=.35)
    p.stroke(poly([L(0, 0), L(0, plan[-1][1])], closed=False), "#8a8c96", 2)          # the hinge line
    # key bed: cheek blocks, the white keys with black ones in twos and threes, the key slip
    keys_top(p, P, 9, W - 9, -22, 0, y1 - 4, 26, front_h=4, sl=.62)
    p.path(poly([P(0, y1 - 8, -22), P(W, y1 - 8, -22), P(W, y0 - 2, -22), P(0, y0 - 2, -22)]), blk, width=2)
    p.path(poly([P(W, y1 - 8, -22), P(W, y1 - 8, 0), P(W, y0 - 2, 0), P(W, y0 - 2, -22)]), blk_s, width=2)
    for X in (0, W - 9):
        p.path(poly([P(X + 9, y1 + 2, -22), P(X + 9, y1 + 2, 0), P(X + 9, y1 - 8, 0), P(X + 9, y1 - 8, -22)]), blk_s, width=1.6)
        p.path(poly([P(X, y1 + 2, -22), P(X + 9, y1 + 2, -22), P(X + 9, y1 + 2, 0), P(X, y1 + 2, 0)]), blk_t, width=1.6)
        p.path(poly([P(X, y1 + 2, -22), P(X + 9, y1 + 2, -22), P(X + 9, y1 - 8, -22), P(X, y1 - 8, -22)]), blk, width=1.8)
    # front legs and the lyre: two curved arms down to the pedal box, three pedals at its foot
    leg(7, -16, blk); leg(W - 7, -16, blk)
    lx, lz = W / 2, -14
    for k in (-1, 1):
        p.tube(smooth([P(lx + k * 5, y0 - 2, lz), P(lx + k * 11, y0 - 16, lz), P(lx + k * 9, 30, lz), P(lx + k * 5, 16, lz)], closed=False), blk, 4, width=1.6)
    p.stroke(seg(*P(lx, y0 - 4, lz), *P(lx, 18, lz)), gold, 2)
    p.path(poly([P(lx - 12, 16, lz), P(lx + 12, 16, lz), P(lx + 12, 8, lz), P(lx - 12, 8, lz)]), blk, width=1.8)
    for i in (-1, 0, 1):
        x, y = P(lx + i * 7, 10, lz - 4)
        p.rect(x - 2.2, y - 2, 4.4, 5, "#d4a845", r=1.5, width=1.2)

HARPSI = [(0, 0), (1, 0), (1, .06), (.94, .26), (.78, .5), (.6, .7), (.48, .8), (.1, 1), (0, 1)]


@A("harpsichord", "Harpsichord", three_d="items/furniture/harpsichord", note="harpsichord seen from its side, keyboards to the left: a long narrow wing case with an angled tail on a turned-leg stand, two manuals with dark naturals, the lid's inside painted with a landscape")
def harpsichord(p):
    W, D = 80, 214
    P = side_view(58, 226, W, .3, .42)
    plan = [(x * W, z * D) for x, z in HARPSI]
    case, case_s = "#3f6b5a", "#2f5245"
    leg = "#7a4a2a"
    p.shadow(132, 216, opacity=.13)
    y0, y1 = 78, 100
    # the stand's far legs and stretchers
    for (X, Z) in ((6, -6), (6, D * .9)):
        rod(p, P(X, y0, Z), P(X, 0, Z), 7, shade(leg, -.15), 6)
    p.tube(poly([P(6, 22, -6), P(6, 22, D * .9), P(W * .55, 22, D * .72), P(W - 6, 22, -6)], closed=False), leg, 4, width=1.6)
    wing(p, P, plan, y0, y1, case, side=case_s, top=shade(case, .15))
    p.stroke(" ".join(poly([P(x, y0 + 4, z) for x, z in plan[1:6]], closed=False) for _ in (0,)), "#d6a84a", 2.4)
    inner = poly([P(x * .88 + 5, y1, z * .94 + 6) for x, z in plan[1:-1]] + [P(5, y1, D * .94), P(5, y1, 8)])
    p.path(inner, "#e6c98c", width=1.6)                       # the soundboard and strings
    with p.clip(inner):
        p.stroke(" ".join(poly([P(x, y1, 8), P(x * .5 + 6, y1, D)], closed=False) for x in range(10, 78, 5)), "#a07a40", 1, .8)
        p.circle(*P(44, y1, 110), 6, "none", line="#a07a40", width=1.4)
    # two manuals (reversed colours: dark naturals, white sharps), the cheeks
    keys_top(p, P, 8, W - 8, -16, -6, y1 - 4, 17, nat="#2c2624", sharp=IVORY, front_h=3, line="#14100e")
    keys_top(p, P, 8, W - 8, -8, 2, y1 + 3, 17, nat="#2c2624", sharp=IVORY, front_h=3, line="#14100e")
    p.path(poly([P(0, y1 - 4, -16), P(W, y1 - 4, -16), P(W, y0, -16), P(0, y0, -16)]), case, width=2)
    p.path(poly([P(W, y1 - 4, -16), P(W, y1 - 4, 0), P(W, y0, 0), P(W, y0, -16)]), case_s, width=2)
    p.path(poly([P(W - 8, y1 + 8, -16), P(W, y1 + 8, -16), P(W, y1 + 8, 0), P(W, y1 - 4, 0), P(W, y1 - 4, -16)]), case, width=1.8)
    # the lid, hinged on the far spine and raised toward us: its painted inside shows
    L = lid_on_spine(P, plan, y1, 58)
    p.tube(poly([P(W * .8, y1, 80), L(W * .8, 80)], closed=False), leg, 3, width=1.4)
    lid = poly([L(x, z) for x, z in plan])
    p.path(lid, "#a9d3e6", line=outline(case), width=2.4)
    with p.clip(lid):
        p.path(smooth([L(W * .45, -10), L(W * .5, 60), L(W * .3, 120), L(W * .5, 180), L(W * .4, 240), L(-10, 240), L(-10, -10)], closed=True), "#9cc78a", line=False)
        p.path(smooth([L(W * .2, -10), L(W * .25, 80), L(W * .1, 160), L(W * .2, 240), L(-10, 240), L(-10, -10)]), "#6fa86a", line=False)
        p.circle(*L(W * .7, 60), 7, "#f6e7a6", line=False)
    p.path(lid, "none", line="#c79a3c", width=4)
    p.path(lid, "none", line=outline(case), width=1.6)
    # near turned legs
    for (X, Z) in ((W - 6, -6), (W * .55, D * .72)):
        rod(p, P(X, y0 - 2, Z), P(X, 0, Z), 8, leg, 7)
        for yy in (54, 32):
            p.oval(*P(X, yy, Z), 6, 3.2, leg, width=1.6)


@A("upright-piano", "Upright piano", three_d="items/furniture/upright-piano", word="piano", note="upright piano front-on, a little turned: tall walnut case, keyboard ledge, music desk, cheeks, two pedals, castor toes")
def upright_piano(p):
    wood = "#6e3d22"
    p.shadow(130, 200)
    x, w, dx, dy = 36, 172, 18, 12
    fd, td, sd = p.box(x, 34, w, 116, dx, dy, wood)
    grain(p, fd, x, 34, x + w, 150, shade(wood, -.25), n=3, vertical=True, seed=2)
    # top lid edge, panel with a carved frame, the music desk
    p.rect(x + 18, 46, w - 36, 58, shade(wood, -.08), r=3, width=1.8)
    p.rect(x + 30, 56, w - 60, 38, shade(wood, .08), r=3, width=1.4)
    p.rect(x + 40, 104, w - 80, 14, shade(wood, -.12), r=2, width=1.6)
    p.rect(x + 10, 124, w - 20, 10, "#2a1a12", width=2)                 # fallboard (open, its back dark)
    # the key bed seen a little from above: a white band with the black keys in twos and threes
    P = oblique(x + 10, 160, 0, .5)
    keys_top(p, P, 0, w - 20, 0, 34, 6, 26, front_h=5, sl=.6)
    # cheeks either side of the keys, the lower body
    p.box(x - 2, 128, 12, 34, 6, 6, wood)
    p.box(x + w - 10, 128, 12, 34, 6, 6, wood)
    low = p.box(x, 162, w, 56, dx, dy, wood)[0]
    p.rect(x + 14, 170, w - 28, 40, shade(wood, -.08), r=3, width=1.6)
    grain(p, low, x, 162, x + w, 218, shade(wood, -.25), n=2, vertical=True, seed=4)
    for px in (x + w / 2 - 14, x + w / 2 + 6):
        p.rect(px, 214, 9, 6, BRASS, r=2, width=1.4)
    # toes with castors
    for tx in (x + 4, x + w - 18):
        p.box(tx, 218, 14, 8, 4, 2, shade(wood, -.1))
        p.circle(tx + 7, 228, 3.5, BRASS, width=1.4)


@A("pipe-organ", "Pipe organ", three_d="items/furniture/organ", word="organ", note="pipe organ: a carved case with towers of silver front pipes, the console with two manuals and stop knobs, the pedalboard")
def pipe_organ(p):
    wood = "#7a4524"
    p.shadow(128, 220)
    # case
    p.path(poly([(22, 34), (60, 20), (128, 8), (196, 20), (234, 34), (234, 170), (22, 170)]), wood, width=2.6)
    grain(p, rect_d(22, 20, 212, 150), 22, 20, 234, 170, shade(wood, -.25), n=4, vertical=True)
    # pipe towers and flats: each pipe a tube with a conical foot and a mouth
    def pipes(x0, x1, ybase, heights, w):
        n = len(heights)
        bodies, feet, mouths, lights = [], [], [], []
        for i, h in enumerate(heights):
            x = x0 + (x1 - x0) * (i + .5) / n
            top = ybase - h
            bodies.append(rect_d(x - w / 2, top, w, h - 18))
            lights.append(seg(x - w * .2, top + 4, x - w * .2, ybase - 30))
            feet.append(poly([(x - w / 2, ybase - 18), (x + w / 2, ybase - 18), (x + 2, ybase), (x - 2, ybase)]))
            mouths.append(poly([(x - w * .32, ybase - 26), (x + w * .32, ybase - 26), (x, ybase - 21)]))
        p.path(" ".join(bodies), SILVER, width=1.8)
        p.stroke(" ".join(lights), WHITE, w * .2, .65)
        p.path(" ".join(feet), shade(SILVER, -.1), width=1.6)
        p.path(" ".join(mouths), "#3a3e45", line=False)
    p.rect(28, 140, 200, 10, shade(wood, -.2), width=2)
    pipes(30, 74, 140, [72, 82, 92, 82, 72], 8)
    pipes(182, 226, 140, [72, 82, 92, 82, 72], 8)
    pipes(76, 180, 140, [112, 104, 96, 88, 80, 88, 96, 104, 112][::-1] if False else [88, 96, 106, 116, 124, 116, 106, 96, 88], 10.5)
    # console
    con = p.box(54, 166, 148, 56, 0, 0, shade(wood, .05))[0]
    p.rect(60, 172, 136, 14, "#3a2416", width=1.8)
    keys_front(p, 66, 174, 124, 10, 21, sh=.62)
    keys_front(p, 62, 190, 132, 10, 22, sh=.62)
    for side in (0, 1):
        xs = (58,) if side == 0 else (198,)
        for j in range(3):
            p.circle(xs[0] - (0 if side else 0), 176 + j * 9 - 2, 3.2, [IVORY, "#c8372d", IVORY][j], width=1.2)
    # pedalboard
    p.rect(58, 214, 140, 12, "#5a321c", width=1.8)
    p.path(" ".join(rect_d(62 + i * 11, 216, 7, 9) for i in range(12)), "#c8a070", line="#5a321c", width=1)


@A("synthesizer", "Synthesizer", note="analogue synthesizer: a three-octave keyboard, a sloped panel of knobs and sliders, pitch and mod wheels, wooden end cheeks")
def synthesizer(p):
    P = oblique(22, 220, .55, .5)
    blk = "#2c2d33"
    p.shadow(124, 220, y=208, h=22, opacity=.12)
    W, D = 176, 60
    p.path(poly([P(0, y, z) for z, y in [(0, 0), (0, 20), (26, 22), (D + 2, 46), (D + 2, 0)]]), "#7a4422", width=2)
    # body (front face, right side, top)
    p.path(poly([P(0, 0, 0), P(W, 0, 0), P(W, 16, 0), P(0, 16, 0)]), blk, width=2.2)
    # panel: raised and sloped at the back
    panel = poly([P(0, 18, 26), P(W, 18, 26), P(W, 40, D), P(0, 40, D)])
    p.path(poly([P(0, 16, 0), P(W, 16, 0), P(W, 18, 26), P(0, 18, 26)]), shade(blk, .1), width=2)
    p.path(panel, "#3a3c44", width=2.2)
    p.path(poly([P(0, 40, D), P(W, 40, D), P(W, 44, D + 2), P(0, 44, D + 2)]), shade(blk, .2), width=1.6)
    # knobs in rows, a few coloured; sliders
    kn, ptr = {}, []
    for r in range(3):
        for c in range(9):
            if c in (6, 7) and r > 0: continue
            u = (c + .7) / 10 * W
            v = .25 + r * .28
            x, y = P(u, 18 + 22 * v, 26 + (D - 26) * v)
            col = ["#e8e8ea", "#d8502f", "#e8e8ea"][r] if c % 3 else "#f2b632"
            kn.setdefault(col, []).append((x, y))
            a = math.radians(-50 + 25 * ((r * 3 + c) % 5))
            ptr.append(seg(x + 1 * math.sin(a), y - 1 * math.cos(a), x + 3.6 * math.sin(a), y - 3.6 * math.cos(a)))
    for col, pts in kn.items():
        p.stroke(dots_d(pts), outline(col), 13.6)
        p.stroke(dots_d(pts), col, 10.4)
    p.stroke(" ".join(ptr), "#26272b", 1.6)
    for i in range(4):
        x0, y0 = P(140 + i * 9, 18 + 22 * .4, 26 + (D - 26) * .4)
        x1, y1 = P(140 + i * 9, 18 + 22 * .95, 26 + (D - 26) * .95)
        p.stroke(seg(x0, y0, x1, y1), "#15161a", 2.4)
        t = .3 + .15 * i
        p.rect(x0 + (x1 - x0) * t - 4, y0 + (y1 - y0) * t - 2.5, 8, 5, "#e8e8ea", r=1.2, width=1.2)
    # wheels box and keys
    p.path(poly([P(0, 16, 0), P(24, 16, 0), P(24, 16, 24), P(0, 16, 24)]), "#25262b", width=1.6)
    for i, X in enumerate((7, 16)):
        x, y = P(X, 16, 12)
        p.rect(x - 3, y - 9, 6, 16, "#5a5c64", r=2.5, width=1.4)
    keys_top(p, P, 26, W - 4, 0, 24, 16, 21, front_h=5, sl=.55, sw=.72)
    # wooden end cheeks following the panel's profile
    prof = [(0, 0), (0, 20), (26, 22), (D + 2, 46), (D + 2, 0)]
    p.path(poly([P(W + 8, y, z) for z, y in prof]), "#7a4422", width=2)
    for X in (-8, W):
        p.path(poly([P(X, 0, 0), P(X + 8, 0, 0), P(X + 8, 20, 0), P(X, 20, 0)]), "#9a5a2e", width=2)
        p.path(poly([P(X, 20, 0), P(X + 8, 20, 0), P(X + 8, 22, 26), P(X + 8, 46, D + 2), P(X, 46, D + 2), P(X, 22, 26)]), "#b87444", width=1.8)


# ---- percussion -------------------------------------------------------------------------------------------------------------
@A("drum", "Drum", three_d="items/tools/drum", word="drum", note="snare drum seen a little from above: chrome shell, tension lugs, white batter head, snare strainer, a pair of sticks")
def drum(p):
    p.shadow(128, 176)
    shell, head = drum_shell(p, 128, 132, 80, 28, 62, "#c9cfd6", head="#f4f1e8", rods=10, hoop_h=5)
    p.rect(200, 150, 10, 22, NICKEL, r=2, width=1.6)    # the snare strainer
    p.tube(seg(206, 152, 214, 140), NICKEL, 3, width=1.4)
    stick(p, (70, 96), (190, 150), 6, "#e3b77a")
    stick(p, (190, 92), (82, 148), 6, "#d9aa6a")
    for (x, y) in ((70, 96), (190, 92)):
        p.oval(x, y, 4, 3, "#f0d6a8", width=1.4)


@A("drum-kit", "Drum kit", word="drum", note="rock drum kit from the front: bass drum with its pedal, two rack toms, snare, floor tom, hi-hat and a crash cymbal on stands")
def drum_kit(p):
    p.shadow(128, 236, opacity=.14)
    blue, chrome = "#2f5aa8", NICKEL
    cym = "#e0b85a"
    def cymbal(cx, cy, r, ang=0):
        p.oval(cx, cy, r, r * .2, cym, rot=ang, width=2)
        p.oval(cx, cy - r * .06, r * .2, r * .08, shade(cym, -.1), rot=ang, width=1.4)
        p.stroke(arc_a(cx, cy, r * .65, r * .12, 190, 350), shade(cym, .4), 1.6, .8)
    # stands (behind)
    for (x0, y0, y1) in ((30, 64, 226), (214, 44, 226), (56, 150, 226), (200, 150, 226)):
        p.tube(seg(x0, y0, x0, y1), chrome, 3, width=1.2)
        p.tube(poly([(x0 - 14, y1), (x0, y1 - 22), (x0 + 14, y1)], closed=False), chrome, 2.6, width=1.2)
    # crash and hi-hat
    cymbal(214, 44, 32, -12)
    cymbal(30, 92, 26); cymbal(30, 84, 26)
    # floor tom (right) and snare (left)
    drum_shell(p, 202, 150, 34, 10, 58, blue, rods=4, hoop_h=3.5)
    drum_shell(p, 58, 148, 32, 10, 20, NICKEL, rods=3, hoop_h=3.5, lug=False)
    # bass drum: front head facing us
    bx, by, br = 128, 170, 56
    p.circle(bx, by, br + 4, blue, width=2.6)
    p.circle(bx, by, br, "#f4f1e8", line=chrome, width=4)
    p.circle(bx, by, br * .5, "#e6e2d6", line=False)
    p.stroke(" ".join(seg(bx + (br + 2) * math.cos(math.radians(a)), by + (br + 2) * math.sin(math.radians(a)),
                          bx + (br + 6) * math.cos(math.radians(a)), by + (br + 6) * math.sin(math.radians(a))) for a in range(0, 360, 36)), chrome, 4)
    p.tube(seg(bx - 40, by + 40, bx - 48, 228), chrome, 3, width=1.2)
    p.tube(seg(bx + 40, by + 40, bx + 48, 228), chrome, 3, width=1.2)
    # rack toms on the bass drum
    drum_shell(p, 98, 94, 26, 9, 34, blue, rods=3, hoop_h=3)
    drum_shell(p, 158, 94, 28, 9, 36, blue, rods=3, hoop_h=3)
    p.tube(seg(128, 116, 128, 132), chrome, 4, width=1.4)


@A("bass-drum", "Big drum", three_d="items/tools/great-drum", word="drum", note="large rope-tensioned drum on a wooden frame, its head turned to us, a padded beater")
def bass_drum(p):
    p.shadow(128, 210)
    wood, red = "#8a5532", "#b8342c"
    cx, cy = 136, 100
    # frame: two A-legs under the cradle bar
    for x in (70, 194):
        p.path(capsule_d((x, 180), (x - 22, 230), 9, 9), wood, width=2)
        p.path(capsule_d((x, 180), (x + 22, 230), 9, 9), shade(wood, -.15), width=2)
    # shell (behind the head, to the left) and the head
    shell = smooth([(cx - 6, cy - 74, 0), (cx - 40, cy - 74), (cx - 60, cy - 44), (cx - 64, cy), (cx - 60, cy + 44), (cx - 40, cy + 74), (cx - 6, cy + 74, 0)], t=.9)
    p.path(shell, red, width=2.6)
    with p.clip(shell):
        p.path(smooth([(cx - 60, cy - 70), (cx - 50, cy), (cx - 60, cy + 70), (cx - 80, cy)]), shade(red, -.2), line=False)
        # rope zigzag over the shell
        pts = [(cx - 40 + (i % 2) * 34 - 16, cy - 74 + i * 148 / 10) for i in range(11)]
        p.stroke(poly(pts, closed=False), "#efe0b8", 3)
    head_d = oval_d(cx, cy, 54, 72)
    p.path(oval_d(cx, cy, 60, 77), "#d9b06a", width=2.4)       # the hoop
    p.path(head_d, "#f1e6cc", line="#9a8460", width=2)
    p.oval(cx - 18, cy - 28, 14, 20, "#fbf6ea", line=False, opacity=.7)
    p.path(smooth([(46, 176, 0), (80, 182), (cx, 184), (190, 182), (218, 176, 0), (218, 188, 0), (46, 188, 0)], t=.6), wood, width=2)
    # beater
    stick(p, (206, 226), (226, 150), 6, "#d9aa6a", kind="felt")


@A("timpani", "Timpani", word="drum", note="kettle drum: a copper bowl on a frame with a foot pedal, the head ringed by tuning handles")
def timpani(p):
    p.shadow(128, 190)
    cx = 128
    # legs and pedal (behind the bowl)
    for x0, x1 in ((80, 58), (176, 198)):
        p.tube(seg(x0, 170, x1, 226), NICKEL, 5, width=1.6)
        p.circle(x1, 226, 5, "#3a3d42", width=1.4)
    p.tube(seg(cx, 190, cx, 222), NICKEL, 6, width=1.6)
    p.path(poly([(cx - 18, 214), (cx + 18, 214), (cx + 24, 226), (cx - 24, 226)]), "#3a3d42", width=1.8)
    prof = [(96, 88), (110, 86), (134, 78), (158, 60), (180, 34), (194, 8)]
    vessel(p, prof, COPPER, cx=cx, open_=False, tilt=.24)
    # rim hoop, head, tuning handles round it
    p.oval(cx, 96, 92, 22, NICKEL, width=2.4)
    p.oval(cx, 94, 86, 19, "#f2ead6", line="#9a9fa6", width=1.8)
    p.oval(cx - 26, 90, 26, 6, WHITE, line=False, opacity=.6)
    for a in (12, 52, 90, 128, 168):
        x, y = cx + 92 * math.cos(math.radians(a)), 96 + 22 * math.sin(math.radians(a))
        if math.sin(math.radians(a)) < -.3: continue
        p.tube(seg(x, y, x, y + 14), NICKEL, 2.6, width=1.2)
        p.tube(seg(x - 6, y - 4, x + 6, y - 4), NICKEL, 3.2, width=1.2)
        p.tube(seg(x, y - 4, x, y), NICKEL, 2.6, width=1.2)


@A("djembe", "Djembe", word="drum", note="West African goblet drum: a carved wooden bowl and foot, goatskin head, rope tuning laced in a zigzag with rings")
def djembe(p):
    p.shadow(128, 110)
    cx = 128
    wood = "#8e4f24"
    prof = [(52, 52), (70, 50), (100, 42), (130, 28), (150, 20), (168, 22), (196, 28), (226, 40)]
    v = vessel(p, prof, wood, cx=cx, open_=False, tilt=.22)
    with p.clip(v["d"]):
        p.stroke(" ".join(smooth([(cx - 60 + i * 20, 160), (cx - 56 + i * 20, 190), (cx - 60 + i * 20, 226)], closed=False) for i in range(7)), shade(wood, -.3), 1.6, .6)
        p.rect(cx - 50, 182, 100, 6, shade(wood, -.35), line=False)
        p.stroke(dots_d([(cx - 24 + i * 12, 200) for i in range(5)]), "#e2c28c", 4)
    # rings and the zigzag rope (vertical V lacing down the bowl)
    p.oval(cx, 66, 54, 12, "#5a5d63", width=2)
    p.oval(cx, 140, 27, 6, "none", line="#5a5d63", width=3.5)
    zz = []
    for i in range(14):
        x0 = cx - 46 + i * 92 / 13
        x1 = cx - 24 + (i + .5) * 48 / 13.5
        zz.append(seg(x0, 68, x1, 140))
        if i < 13: zz.append(seg(x1, 140, cx - 46 + (i + 1) * 92 / 13, 68))
    with p.clip(v["d"]):
        p.stroke(" ".join(zz), "#e9d9b4", 2.2)
    # the head with its skin tuck
    p.oval(cx, 52, 54, 12, "#efe2c2", line="#9a8460", width=2.2)
    p.stroke(arc_a(cx, 54, 50, 11, 10, 170), "#b8a074", 2.6, .8)
    p.oval(cx - 14, 50, 18, 4, WHITE, line=False, opacity=.5)


@A("taiko", "Taiko", word="drum", note="Japanese nagado-daiko: a barrel-shaped drum on a wooden stand, its hide head ringed by rows of tacks, iron carrying rings, two bachi sticks")
def taiko(p):
    p.shadow(128, 200)
    wood, dark = "#a8662e", "#4a2a18"
    # the stand: a low frame cradling the drum
    p.path(poly([(48, 226), (64, 166), (82, 166), (72, 226)]), dark, width=2)
    p.path(poly([(186, 226), (196, 166), (214, 166), (210, 226)]), dark, width=2)
    p.rect(46, 196, 168, 9, dark, r=2, width=2)
    # barrel side (the bulging staves), seen as the drum turned toward us
    cx, cy = 150, 118
    barrel = smooth([(cx - 4, cy - 76, 0), (cx - 60, cy - 80), (cx - 100, cy - 52), (cx - 110, cy), (cx - 100, cy + 52), (cx - 60, cy + 80), (cx - 4, cy + 76, 0)], t=.9)
    p.path(barrel, wood, width=2.6)
    with p.clip(barrel):
        p.stroke(" ".join(smooth([(cx - 60 - k * 10, cy - 84), (cx - 80 - k * 12, cy), (cx - 60 - k * 10, cy + 84)], closed=False) for k in range(4)), shade(wood, -.25), 1.4, .7)
        p.path(smooth([(cx - 104, cy - 20), (cx - 98, cy - 54), (cx - 80, cy - 70), (cx - 90, cy - 30)]), shade(wood, .3), line=False, opacity=.6)
    p.circle(cx - 70, cy - 28, 9, "none", line="#2a2a2e", width=4)      # iron ring (kan)
    p.rect(cx - 74, cy - 22, 8, 8, "#2a2a2e", r=1.5, line=False)
    # the head: hide stretched over the edge, a double ring of tacks
    p.oval(cx, cy, 62, 78, "#c9a46a", width=2.6)
    p.oval(cx, cy, 52, 66, "#efdcae", line="#a8855a", width=1.8)
    p.oval(cx - 16, cy - 20, 18, 26, "#f8ecd0", line=False, opacity=.7)
    tacks = [(cx + 57 * math.cos(math.radians(a)), cy + 72 * math.sin(math.radians(a))) for a in range(0, 360, 12)]
    tacks += [(cx + 60.5 * math.cos(math.radians(a + 6)), cy + 75.5 * math.sin(math.radians(a + 6))) for a in range(0, 360, 12)]
    p.stroke(dots_d(tacks), "#2a2a2e", 3.4)
    # bachi
    rod(p, (200, 46), (126, 226), 7, "#e3c08a", 6)
    rod(p, (226, 60), (176, 230), 7, "#d9b27a", 6)


@A("tambourine", "Tambourine", note="tambourine tilted to show its frame: a skin head, pairs of brass jingles in slots round the wooden hoop")
def tambourine(p):
    p.shadow(128, 190, opacity=.12)
    cx, cy, rx, ry, h = 128, 116, 92, 56, 22
    wood = "#d9a25e"
    # hoop (side wall) and head
    hoop = smooth([(cx - rx, cy, 0)] + [(cx - rx * math.cos(math.radians(a)), cy + h + ry * math.sin(math.radians(a))) for a in range(15, 180, 15)]
                  + [(cx + rx, cy + h, 0), (cx + rx, cy, 0)])
    p.path(hoop, wood, width=2.6)
    with p.clip(hoop): p.rect(cx + rx * .4, cy, rx, h + ry + 4, shade(wood, -.2), line=False)
    # jingle slots and pairs of jingles on the visible side
    for a in (25, 55, 90, 125, 155):
        x, y = cx - rx * math.cos(math.radians(a)), cy + h / 2 + ry * math.sin(math.radians(a))
        sx = abs(math.sin(math.radians(a)))
        p.rect(x - 13 * sx - 2, y - 8, 26 * sx + 4, 16, "#3a2414", r=3, width=1.4)
        for k in (-1, 1):
            p.oval(x + k * 6 * sx, y + k * 1, 9 * sx + 2, 7, BRASS, width=1.6)
            p.circle(x + k * 6 * sx - 2, y + k - 2, 1.6, BRASS_L, line=False)
    p.oval(cx, cy, rx, ry, wood, width=2.4)
    p.oval(cx, cy, rx - 6, ry - 5, "#f1e6cc", line="#a8855a", width=1.8)
    p.oval(cx - 30, cy - 18, 30, 14, WHITE, line=False, opacity=.5)


@A("cymbals", "Cymbals", note="a pair of brass hand cymbals at the moment before a clash: domed bells, turned rings, leather straps")
def cymbals(p):
    p.shadow(128, 200, opacity=.1)
    cym = "#e0b44e"
    for s in (-1, 1):
        cx, cy = 128 + s * 46, 130
        with rot(p, cx, cy, s * 18):
            p.path(smooth([(cx + s * 6, cy - 14), (cx + s * 40, cy - 18), (cx + s * 46, cy), (cx + s * 40, cy + 18), (cx + s * 6, cy + 14)], closed=False) + " Z",
                   "#6b3a1c", width=2)
            d = oval_d(cx, cy, 30, 88)
            p.path(d, cym, width=2.6)
            with p.clip(d):
                p.stroke(" ".join(oval_d(cx, cy, 30 * k, 88 * k) for k in (.45, .6, .75, .9)), shade(cym, -.16), 1.3, .7)
                p.oval(cx - s * 10, cy - 20, 6, 46, shade(cym, .45), line=False, opacity=.7)
            p.oval(cx, cy, 11, 24, shade(cym, -.08), width=2)
            p.oval(cx - s * 2, cy - 5, 4, 8, shade(cym, .5), line=False)


@A("gong", "Gong", word="gong", note="bossed bronze gong hanging on cords in a wooden frame with upswept ends, a padded beater leaning on it")
def gong(p):
    red, wood = "#a8302a", "#6e3b1e"
    p.shadow(128, 210)
    # posts and feet
    for x in (34, 222):
        p.rect(x - 7, 40, 14, 186, red, r=2, width=2.4)
        p.rect(x - 18, 220, 36, 9, wood, r=2, width=2)
    # top beam with upswept ends
    p.path(smooth([(14, 26, 0), (28, 34), (128, 38), (228, 34), (242, 26, 0), (238, 44, 0), (128, 50), (18, 44, 0)], t=.7), wood, width=2.4)
    cx, cy, r = 128, 136, 76
    p.stroke(seg(96, 48, 108, cy - r + 6) + seg(160, 48, 148, cy - r + 6), "#c8a050", 2.6)
    p.circle(cx, cy, r, "#c8923a", width=2.8)
    p.circle(cx, cy, r - 8, "#d9a548", line=shade("#c8923a", -.3), width=1.6)
    p.circle(cx, cy, 28, "#c8923a", line=shade("#c8923a", -.35), width=1.6)
    p.circle(cx, cy, 14, "#e6b85a", width=2)
    p.circle(cx - 4, cy - 4, 4, "#f6dc8e", line=False)
    with p.clip(oval_d(cx, cy, r - 8, r - 8)):
        p.oval(cx - 34, cy - 34, 20, 34, "#f0c870", rot=40, line=False, opacity=.6)
    stick(p, (206, 222), (192, 156), 6, "#d9aa6a", kind="felt", head="#c8372d")


@A("triangle", "Triangle", word="triangle", note="steel triangle hanging from a clip and a loop of cord, one corner left open, its beater")
def triangle(p):
    p.shadow(128, 120, opacity=.1)
    steel = SILVER
    top, bl, br = (128, 52), (46, 196), (210, 196)
    # the rod: open at the bottom-left corner
    d = poly([(54, 194), (210, 196), top, (52, 182)], closed=False)
    d = smooth([(58, 196, 0), (204, 196, 0), (212, 190), (209, 184, 0), (132, 52, 0), (124, 52, 0), (48, 182, 0)], closed=False, t=.6)
    p.tube(d, steel, 7, width=2.4)
    p.stroke(smooth([(60, 194, 0), (200, 194, 0)], closed=False), WHITE, 2, .7)
    # clip and cord loop
    p.stroke(smooth([(128, 52), (114, 30), (128, 14), (142, 30), (128, 52)], closed=False), "#c8372d", 2.6)
    p.rect(122, 40, 12, 10, "#3a3d42", r=2, width=1.4)
    # beater
    rod(p, (164, 120), (236, 66), 5, steel, 4)
    p.rect(226, 64, 16, 8, "#2c2d33", r=3, width=1.4)


@A("xylophone", "Xylophone", note="xylophone seen a little from above: rosewood bars lying flat across a tapering frame, longest on the left, cords and pins along the rails, resonator tubes below, four legs, two mallets")
def xylophone(p):
    rose, frame, tube = "#a4552e", "#5a3a22", SILVER
    P = oblique(20, 226, .55, .42)
    p.shadow(132, 220, opacity=.13)
    n, step, bw, Y = 11, 15.5, 12, 84
    zc = 46
    half = lambda i: 40 - i * 2.4
    # back legs, the resonator tubes under the bars
    for X, Z in ((4, zc + half(0) * .7), (n * step - 2, zc + half(n - 1) * .7)):
        p.tube(poly([P(X, Y - 6, Z), P(X, 0, Z)], closed=False), frame, 5, width=1.6)
    tubes = []
    for i in range(n):
        X = 8 + i * step + bw / 2
        tl = 58 - i * 3.6
        tubes.append(poly([P(X, Y - 8, zc), P(X, Y - 8 - tl, zc)], closed=False))
    p.stroke(" ".join(tubes), outline(tube), 11)
    p.stroke(" ".join(tubes), tube, 7.6)
    # the frame: two rails converging to the right
    for k in (-1, 1):
        a, b = P(0, Y - 4, zc + k * half(0) * .7), P(n * step + 6, Y - 4, zc + k * half(n - 1) * .7)
        p.path(capsule_d(a, b, 7, 7), frame, width=2)
    # bars: top face, front edge, right side
    pins = []
    for i in range(n):
        X0, X1 = 8 + i * step, 8 + i * step + bw
        z0, z1 = zc - half(i), zc + half(i)
        c = rose if i % 2 else shade(rose, .07)
        p.path(poly([P(X1, Y, z0), P(X1, Y, z1), P(X1, Y - 5, z1), P(X1, Y - 5, z0)]), shade(c, -.28), width=1.6)
        p.path(poly([P(X0, Y, z0), P(X1, Y, z0), P(X1, Y - 5, z0), P(X0, Y - 5, z0)]), shade(c, -.15), width=1.6)
        p.path(poly([P(X0, Y, z0), P(X1, Y, z0), P(X1, Y, z1), P(X0, Y, z1)]), c, width=1.8)
        p.stroke(poly([P(X0 + 3, Y, z0 + 4), P(X0 + 3, Y, z1 - 4)], closed=False), shade(c, .35), 2, .7)
        pins += [P((X0 + X1) / 2, Y, zc - half(i) * .7), P((X0 + X1) / 2, Y, zc + half(i) * .7)]
    for k in (-1, 1):
        p.stroke(poly([P(4, Y + .5, zc + k * half(0) * .7), P(n * step + 4, Y + .5, zc + k * half(n - 1) * .7)], closed=False), "#efe2bf", 1.6, .9)
    p.stroke(dots_d(pins), "#e8dcc2", 3.4)
    # front legs
    for X, Z in ((4, zc - half(0) * .7), (n * step - 2, zc - half(n - 1) * .7)):
        p.tube(poly([P(X, Y - 6, Z), P(X, 0, Z)], closed=False), frame, 5, width=1.6)
    # mallets crossed above the bars
    stick(p, (70, 40), (130, 108), 4, "#d9aa6a", kind="ball", head="#e04a3a")
    stick(p, (200, 40), (146, 108), 4, "#d9aa6a", kind="ball", head="#e04a3a")


@A("maracas", "Maracas", word="rattle", note="a pair of painted gourd maracas crossed: round heads on turned handles")
def maracas(p):
    p.shadow(128, 160)
    for s, col, band in ((-1, "#d84a2a", "#f2b632"), (1, "#2f8a6a", "#f6efe2")):
        cx, cy = 128 + s * 34, 92
        with rot(p, 128 + s * 6, 200, s * 24):
            hx, hy = 128 + s * 6, 92
            rod(p, (hx, hy + 30), (hx, 226), 12, "#c88a4c", 14)
            p.rect(hx - 9, 210, 18, 8, "#8a5532", r=3, width=1.6)
            head = oval_d(hx, hy, 40, 46)
            p.path(head, col, width=2.6)
            with p.clip(head):
                p.path(smooth([(hx - 50, hy - 8), (hx - 20, hy - 18), (hx + 20, hy - 18), (hx + 50, hy - 8), (hx + 50, hy + 8), (hx + 20, hy - 2), (hx - 20, hy - 2), (hx - 50, hy + 8)]), band, line=False)
                p.stroke(poly([(hx - 44 + i * 11, hy + 18 + (i % 2) * 8) for i in range(9)], closed=False), band, 3)
                p.oval(hx + 18, hy + 10, 24, 42, shade(col, -.2), line=False, opacity=.6)
                p.oval(hx - 16, hy - 24, 10, 7, WHITE, rot=-30, line=False, opacity=.6)
            p.path(head, "none", line=outline(col), width=2.6)


@A("music-box", "Music box", note="wooden music box with its lid open: the pinned brass cylinder, the steel comb, a winding crank on the side")
def music_box(p):
    wood = "#9a5a2e"
    p.shadow(128, 200)
    x, y, w, h, dx, dy = 40, 150, 150, 64, 34, 34
    # the open lid, hinged at the back edge, standing up
    lid = poly([(x + dx, y - dy), (x + w + dx, y - dy), (x + w + dx + 8, y - dy - 92), (x + dx + 8, y - dy - 92)])
    p.path(lid, wood, width=2.4)
    p.path(poly([(x + dx + 10, y - dy - 6), (x + w + dx - 6, y - dy - 6), (x + w + dx, y - dy - 84), (x + dx + 16, y - dy - 84)]), "#7a2e3a", width=1.6)
    p.path(regular_d(x + dx + w / 2 + 6, y - dy - 46, 18, 4), "#d9b26a", width=1.6)
    p.circle(x + dx + w / 2 + 6, y - dy - 46, 6, "#7a2e3a", line="#d9b26a", width=1.6)
    fd, td, sd = p.box(x, y, w, h, dx, dy, wood)
    grain(p, fd, x, y, x + w, y + h, shade(wood, -.25), n=3)
    # inside: a dark well, the cylinder with pins and the comb
    well = poly([(x + 8, y - 4), (x + w - 6, y - 4), (x + w + dx - 10, y - dy + 6), (x + dx + 10, y - dy + 6)])
    p.path(well, "#3a2416", width=1.6)
    cy0 = y - 18
    cyl = rect_d(x + 38, cy0 - 9, 90, 18, 8)
    p.path(cyl, BRASS, width=1.8)
    p.sheen(cyl, 0, 400, opacity=0)
    with p.clip(cyl):
        p.rect(x + 38, cy0 - 7, 90, 4, BRASS_L, line=False, opacity=.8)
    R = random.Random(4)
    p.stroke(dots_d([(x + 42 + R.uniform(0, 82), cy0 + R.uniform(-6, 6)) for _ in range(26)]), "#6b5220", 2)
    p.path(poly([(x + 36, cy0 + 12), (x + 132, cy0 + 12), (x + 132, cy0 + 2), (x + 36, cy0 + 2)]), SILVER, width=1.6)
    p.stroke(" ".join(seg(x + 40 + i * 5.5, cy0 + 3, x + 40 + i * 5.5, cy0 + 10) for i in range(17)), "#7d858e", 1.2)
    p.rect(x + 20, cy0 + 4, 14, 12, "#5d646b", r=2, width=1.4)
    # crank on the right side face
    cx, cy = x + w + dx / 2, y + h / 2 - dy / 2
    p.circle(cx, cy, 5, BRASS, width=1.6)
    p.tube(poly([(cx, cy), (cx + 16, cy - 10)], closed=False), BRASS, 4, width=1.4)
    p.path(capsule_d((cx + 16, cy - 10), (cx + 18, cy - 24), 7, 7), "#e9dcc2", width=1.6)
    for fx in (x + 6, x + w - 12):
        p.rect(fx, y + h, 8, 5, shade(wood, -.3), r=1.5, width=1.4)


@A("church-bell", "Church bell", three_d="items/tools/bell", word="bell", group="objects/religious-ceremonial/",
   note="bronze church bell hung from its wooden headstock: crown, waist, flared sound bow with raised bands, the clapper inside")
def church_bell(p):
    p.shadow(128, 150, opacity=.12)
    bronze = "#b8863e"
    cx = 128
    # headstock (yoke) with iron straps and the axle ends
    p.rect(52, 24, 152, 22, "#6e3b1e", r=4, width=2.4)
    grain(p, rect_d(52, 24, 152, 22), 52, 24, 204, 46, shade("#6e3b1e", -.3), n=2)
    p.rect(40, 30, 14, 10, "#4a4d53", r=2, width=1.6)
    p.rect(202, 30, 14, 10, "#4a4d53", r=2, width=1.6)
    p.rect(96, 22, 8, 40, "#4a4d53", r=1.5, width=1.6)
    p.rect(152, 22, 8, 40, "#4a4d53", r=1.5, width=1.6)
    # crown loops
    p.rect(cx - 20, 46, 40, 14, shade(bronze, -.1), r=4, width=2)
    # the bell's profile: shoulder, waist, flaring sound bow, lip
    prof = [(0, .3), (.04, .37), (.12, .4), (.3, .385), (.5, .4), (.66, .46), (.8, .57), (.91, .68), (.98, .73), (1, .71)]
    L = 148
    yt = 58
    d = smooth([(cx - L * prof[-1][1], yt + L, 0)] + [(cx - L * k, yt + L * t) for t, k in reversed(prof[:-1])] +
               [(cx, yt - 7)] + [(cx + L * k, yt + L * t) for t, k in prof[:-1]] + [(cx + L * prof[-1][1], yt + L, 0)], t=1)
    # the dark mouth and the clapper hanging inside it
    p.oval(cx, yt + L, L * .7, 14, "#3a2a16", width=2.4)
    p.tube(seg(cx, yt + L - 16, cx + 4, yt + L + 4), "#4a4d53", 5, width=1.6)
    p.oval(cx + 5, yt + L + 10, 11, 11, "#4a4d53", width=2)
    p.path(d + "", bronze, width=2.8)
    with p.clip(d):
        p.path(smooth([(cx + 30, yt), (cx + 80, yt), (cx + 120, yt + L + 10), (cx + 52, yt + L + 10), (cx + 42, yt + 80)]), shade(bronze, -.2), line=False)
        p.path(smooth([(cx - 44, yt + 10), (cx - 32, yt + 30), (cx - 40, yt + 100), (cx - 72, yt + L - 6), (cx - 84, yt + L - 20), (cx - 60, yt + 80)]), shade(bronze, .35), line=False, opacity=.6)
        for t in (.12, .2, .84, .9):
            y = yt + L * t
            p.stroke(arc_a(cx, y, L * .75, 6, 0, 180), shade(bronze, -.35), 2, .9)
            p.stroke(arc_a(cx, y - 2, L * .75, 6, 0, 180), shade(bronze, .4), 1.4, .7)
