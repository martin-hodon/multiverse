"""packlib.py -- shared parts for 2D pictures of PACKAGED shop goods (mm_shop_food_*.py), in core.py's look.

Shop products are drawn small in the game (24-40 px on a shelf), so: one bold silhouette per product, a clear colour
identity, a simple label picture (a tomato, a wheat ear), no lettering. Everything stands on GROUND (232).

CYLINDERS / BOTTLES (lathe profiles seen a little from above, kitchenlib's vessel):
  sit(r) / even(prof) / lathe(prof, cx)                                 the base y for a lathe of base radius r whose near rim touches the ground
  bottle(p, prof, fill, ...)             a closed lathe body (shaded right side, a light sheen); returns its path
  glass_bottle(p, prof, glass, ...)      the same in glass: drink colour inside up to a level, glint, outline in the glass's dark
  cap(p, cx, y, r, h, fill, ribs)        a screw / crown cap: a short cylinder with a top ellipse sitting on y
  tin(p, cx, top, bot, r, fill, ...)     a can / tin: body, rims and the lid's ellipse (pull ring optional)
  band(p, prof, y0, y1, fill, body)      a label band bent round a lathe body (kitchenlib.ring)
BOXES AND BAGS:
  carton(p, x, y, w, h, dx, dy, front)   a 3/4 box (Pic.box) -> (front, top, side) paths
  pillow_d(cx, top, bot, w, bulge)       a pillow bag (crisps, frozen peas) without its crimps; crimp(p, ...) the crimped seals
  pouch_d(cx, top, bot, w)               a stand-up pouch (muesli, coffee) with a gusseted bottom
  sack_d(cx, top, bot, w)                a soft sack tied at the neck (rice, kibble)
PICTOGRAMS (label pictures, drawn at (cx, cy) with size s ~ their radius):
  tomato, orange, wheat, fish, bowl, paw, leafy, bean, bubble(s), steam, frost (white flecks clipped to a body)
"""
import math
from contextlib import contextmanager
from core import GROUND, STROKE, shade, outline, mix, smooth, poly, rect_d, oval_d, f
from kitchenlib import TILT, lathe_d, band_d, ring, vessel, r_at, GLASS, WHITE, STEEL, STEEL_D

WHITE = "#ffffff"
TOMATO = "#e2402f"
LEAF = "#4f9a3a"
GOLD = "#d9a93a"
CREAM = "#f6eedb"
KRAFT = "#c89a62"


def sit(r, tilt=TILT, gap=2):
    """the base y of a lathe whose base half width is r, so its near rim just touches the ground"""
    return GROUND - r * tilt - gap


def even(prof, step=24):
    """the profile with long segments split (Catmull-Rom overshoots where a long side follows a short shoulder step)"""
    out = [prof[0]]
    for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
        n = max(1, int(abs(y1 - y0) // step))
        out += [(y0 + (y1 - y0) * k / n, r0 + (r1 - r0) * k / n) for k in range(1, n + 1)]
    return out


def lathe(prof, cx=128, tilt=TILT):
    return lathe_d(even(prof), cx, tilt)


def cached_clips(p, long_=160):
    """make p reuse its long paths: a path longer than long_ is put in the defs once and drawn / clipped with <use>
    (a bottle's body is filled, clipped three times and outlined: written once); returns p"""
    refs = {}
    plain = p.path

    def ref(d):
        if d not in refs:
            p._id += 1; refs[d] = "r%d" % p._id
            p.defs.append('<path id="%s" d="%s"/>' % (refs[d], d))
        return refs[d]

    def path(d, fill, line=True, width=STROKE, opacity=1.0):
        if len(d) < long_: return plain(d, fill, line, width, opacity)
        p.out.append('<use href="#%s" %s/>' % (ref(d), p._attrs(fill, line, width, opacity)))
        return d

    @contextmanager
    def clip(d):
        key = ("clip", d)
        if key not in refs:
            p._id += 1; refs[key] = "c%d" % p._id
            body = '<use href="#%s"/>' % ref(d) if len(d) >= long_ else '<path d="%s"/>' % d
            p.defs.append('<clipPath id="%s">%s</clipPath>' % (refs[key], body))
        p.out.append('<g clip-path="url(#%s)">' % refs[key])
        yield
        p.out.append("</g>")
    p.path, p.clip = path, clip
    return p


# ---- cylinders --------------------------------------------------------------------------------------------------------
def bottle(p, prof, fill, cx=128, side=-.2, sheen=(-.72, -.5), light=.45, line=True):
    v = vessel(p, even(prof), fill, cx=cx, open_=False, side=side, sheen=sheen, light=light, line=line)
    return v["d"]


def glass_bottle(p, prof, glass, drink=None, level=None, cx=128, glint=True):
    """a glass bottle: glass tone, the drink inside below `level` (y), a long glint on the left, outline last"""
    prof = even(prof)
    d = lathe_d(prof, cx)
    ln = outline(glass)
    p.path(d, glass, line=False)
    with p.clip(d):
        if drink:
            p.rect(0, level, 256, 256, drink, line=False)
            p.stroke("M0,%s L256,%s" % (f(level), f(level)), shade(drink, .3), 2)
        p.path(band_d(prof, cx, .5, 1.3), "#000", line=False, opacity=.16)
        if glint: p.path(band_d(prof, cx, -.75, -.55), WHITE, line=False, opacity=.55)
    p.path(d, "none", line=ln)
    return d


def cap(p, cx, y, r, h, fill, ribs=0, line=True):
    """a short cylinder standing on y (r half width, h high): screw cap, crown cap, lid"""
    prof = [(y - h, r), (y, r)]
    d = bottle(p, prof, fill, cx=cx, sheen=(-.7, -.45), line=line)
    if ribs:
        with p.clip(d):
            for i in range(1, ribs):
                x = cx - r + 2 * r * i / ribs
                p.stroke("M%s,%s L%s,%s" % (f(x), f(y - h), f(x), f(y + r * TILT)), shade(fill, -.3), 1.4)
    p.oval(cx, y - h, r, r * TILT, shade(fill, .15), line=outline(fill) if line else False, width=2.4)
    return d


def tin(p, cx, top, bot, r, fill, lid=STEEL, ring_pull=False, rims=True):
    """a straight tin from top to bot, radius r; the lid ellipse on top (concentric rings), optional pull ring"""
    prof = [(top, r), (bot, r)]
    d = bottle(p, prof, fill, cx=cx, sheen=(-.78, -.58), light=.5)
    if rims:
        ring(p, prof, top, top + 6, lid, d)
        ring(p, prof, bot - 6, bot, lid, d)
    ry = r * TILT
    p.oval(cx, top, r, ry, lid, line=outline(lid))
    p.oval(cx, top + 1, r * .82, ry * .78, shade(lid, -.08), line=STEEL_D, width=1.5)
    if ring_pull:
        p.oval(cx + r * .18, top + 1, r * .28, ry * .42, shade(lid, .12), line=STEEL_D, width=2)
        p.oval(cx + r * .18, top + 1, r * .13, ry * .18, shade(lid, -.25), line=False)
    return d, prof


def band(p, prof, y0, y1, fill, body, cx=128):
    ring(p, prof, y0, y1, fill, body, cx=cx)


# ---- boxes and bags ---------------------------------------------------------------------------------------------------
def carton(p, x, y, w, h, dx, dy, front, top=None, side=None):
    return p.box(x, y, w, h, dx, dy, front, top, side)


def pillow_d(cx, top, bot, w, bulge=.1):
    """a pillow bag between its seals at y top and bot, w wide (the seals' width); the sides bulge out by bulge * w"""
    h = bot - top; b = w * bulge
    L, R = cx - w / 2, cx + w / 2
    return smooth([(L, top, 0), (cx, top + h * .04), (R, top, 0), (R + b, top + h * .3), (R + b * 1.1, top + h * .6),
                   (R, bot, 0), (cx, bot - h * .03), (L, bot, 0), (L - b * 1.1, top + h * .6), (L - b, top + h * .3)])


def crimp(p, cx, y, w, h, fill, teeth=11, up=True):
    """a crimped seal strip w wide, h tall, its toothed edge outward (up=True: teeth on top, strip below y)"""
    L = cx - w / 2
    pts = []
    for i in range(teeth * 2 + 1):
        x = L + w * i / (teeth * 2)
        pts.append((x, y - (h if up else -h) - (3 if i % 2 else 0) * (1 if up else -1)))
    base = [(cx + w / 2, y), (L, y)]
    d = poly(pts + base)
    p.path(d, fill)
    for i in range(1, teeth):
        x = L + w * i / teeth
        p.stroke("M%s,%s L%s,%s" % (f(x), f(y - (h - 2 if up else -(h - 2))), f(x), f(y)), shade(fill, -.22), 1.4)
    return d


def pouch_d(cx, top, bot, w):
    """a stand-up pouch: straight top seal, sides swelling a little, the bottom gusset rounded"""
    L, R = cx - w / 2, cx + w / 2
    return smooth([(L, top, 0), (R, top, 0), (R + 4, top + (bot - top) * .45), (R + 8, bot - 18), (R + 2, bot, 0),
                   (L - 2, bot, 0), (L - 8, bot - 18), (L - 4, top + (bot - top) * .45)], t=.8)


def sack_d(cx, top, bot, w, neck=.3):
    """a soft sack tied at the neck (y = top): gathered top tuft, round shoulders, flat bottom"""
    L, R = cx - w / 2, cx + w / 2; h = bot - top
    nw = w * neck / 2
    return smooth([(cx - nw, top + 10), (cx - nw * .6, top + 16), (L + 8, top + h * .28), (L - 2, top + h * .62),
                   (L + 4, bot, 0), (R - 4, bot, 0), (R + 2, top + h * .62), (R - 8, top + h * .28), (cx + nw * .6, top + 16),
                   (cx + nw, top + 10)], t=.9)


# ---- pictograms ---------------------------------------------------------------------------------------------------------
def tomato(p, cx, cy, s, col=TOMATO):
    p.oval(cx, cy, s, s * .86, col, width=2.4)
    p.oval(cx - s * .38, cy - s * .32, s * .26, s * .17, WHITE, rot=-30, line=False, opacity=.6)
    for a in (-70, -20, 30, 80, 130):
        x, y = cx + s * .5 * math.cos(math.radians(a - 90)), cy - s * .78 + s * .2 * math.sin(math.radians(a - 90))
        p.leaf((cx, cy - s * .78), (x, y + 1), s * .22, LEAF, line=outline(LEAF), width=1.6)


def orange(p, cx, cy, s, col="#f29a1f", leaf=True):
    p.oval(cx, cy, s, s * .96, col, width=2.4)
    p.oval(cx - s * .36, cy - s * .36, s * .24, s * .16, WHITE, rot=-35, line=False, opacity=.55)
    if leaf: p.leaf((cx + s * .05, cy - s * .9), (cx + s * .85, cy - s * 1.25), s * .42, LEAF, line=outline(LEAF), width=1.8)


def wheat(p, cx, cy, s, col=GOLD, rot=0):
    """an ear of wheat, stalk down, s ~ half its height"""
    with p.group("rotate(%s %s %s)" % (f(rot), f(cx), f(cy)) if rot else ""):
        p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy + s), f(cx), f(cy - s * .7)), shade(col, -.25), max(2, s * .09))
        for i in range(4):
            y = cy - s * .55 + i * s * .3
            for sd in (-1, 1):
                p.leaf((cx, y + s * .12), (cx + sd * s * .3, y - s * .14), s * .2, col, line=outline(col), width=1.4)
        p.leaf((cx, cy - s * .55), (cx, cy - s * .98), s * .18, col, line=outline(col), width=1.4)


def fish(p, cx, cy, s, col="#8aa2b4", face=1):
    """a small fish in profile facing +x (face=-1: facing left)"""
    k = face
    body = smooth([(cx - s * k, cy), (cx - s * .2 * k, cy - s * .42), (cx + s * .6 * k, cy - s * .3), (cx + s * k, cy, 0),
                   (cx + s * .6 * k, cy + s * .3), (cx - s * .2 * k, cy + s * .38)])
    p.poly([(cx - s * .9 * k, cy), (cx - s * 1.35 * k, cy - s * .38), (cx - s * 1.25 * k, cy), (cx - s * 1.35 * k, cy + s * .38)],
           shade(col, -.15), width=2)
    p.path(body, col, width=2.2)
    with p.clip(body):
        p.rect(cx - s * 1.5, cy - s, s * 3, s * .7, shade(col, -.25), line=False)
    p.path(body, "none", line=outline(col), width=2.2)
    p.circle(cx + s * .62 * k, cy - s * .08, max(1.5, s * .1), "#1d1a18", line=False)


def bowl(p, cx, cy, s, col="#f4f0e6", contents="#e8b04a"):
    """a cereal bowl seen from the side, heaped"""
    p.path(smooth([(cx - s * .95, cy - s * .1), (cx - s * .55, cy - s * .55), (cx, cy - s * .7), (cx + s * .55, cy - s * .55),
                   (cx + s * .95, cy - s * .1)]), contents, width=2.2)
    p.path(smooth([(cx - s, cy - s * .12, 0), (cx + s, cy - s * .12, 0), (cx + s * .6, cy + s * .52), (cx, cy + s * .62),
                   (cx - s * .6, cy + s * .52)]), col, width=2.4)


def paw(p, cx, cy, s, col="#5a3a24"):
    p.oval(cx, cy + s * .25, s * .45, s * .38, col, line=False)
    for dx, dy in ((-.52, -.22), (-.2, -.55), (.2, -.55), (.52, -.22)):
        p.oval(cx + dx * s, cy + dy * s, s * .18, s * .22, col, line=False)


def bean(p, cx, cy, s, rot=0, col="#5a3320"):
    p.oval(cx, cy, s, s * .72, col, rot=rot, width=2)
    a = math.radians(rot)
    ux, uy = math.cos(a), math.sin(a)
    p.stroke(smooth([(cx - ux * s * .8, cy - uy * s * .8), (cx - uy * s * .15, cy + ux * s * .15), (cx + ux * s * .8, cy + uy * s * .8)],
                    closed=False), shade(col, -.45), 2)


def bubble(p, cx, cy, r, col="#d6f0fb"):
    p.circle(cx, cy, r, col, line=shade(col, -.35), width=2)
    p.oval(cx - r * .35, cy - r * .35, r * .3, r * .2, WHITE, rot=-35, line=False, opacity=.9)


def steam(p, x, y, h, n=3, gap=16, col="#c9d0d6"):
    """wavy steam wisps rising from (x, y)"""
    for i in range(n):
        x0 = x + (i - (n - 1) / 2) * gap
        p.stroke(smooth([(x0, y), (x0 + 6, y - h * .25), (x0 - 4, y - h * .55), (x0 + 5, y - h * .8), (x0, y - h)], closed=False),
                 col, 5, opacity=.85)


def frost(p, d, pts, col=WHITE):
    """frosty flecks and a white rime inside the body d"""
    with p.clip(d):
        for x, y, r in pts:
            p.path(poly([(x - r, y), (x, y - r * .35), (x + r, y), (x, y + r * .35)]), col, line=False, opacity=.8)
            p.path(poly([(x, y - r), (x + r * .35, y), (x, y + r), (x - r * .35, y)]), col, line=False, opacity=.8)


def shine(p, d, x0, x1, opacity=.45, slant=0):
    p.sheen(d, x0, x1, WHITE, opacity, slant)
