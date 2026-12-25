"""buglib3.py -- butterfly wing helpers for others_c.py (the butterflies set and the others2 butterflies), drawn on
buglib's lep() (top view, wings spread, the right wings drawn and mirrored). Additions only: buglib.py and buglib2.py
are other agents'.
  fly(id, title, note)                    register animals/butterflies/<id> (3-D key butterflies/<id>), slimmed
  WINGS[kind]                             (forewing, hindwing) outlines by family: nymphalid, scalloped, pierid,
                                          gonepteryx, papilio, iphiclides, morpho, heliconius, lycaenid, danaus
  scaled(pts, k, c)                       an outline scaled about c (a smaller species)
  along(pts, i0, i1, n, k, root)          n points evenly along the outline's smooth curve from point i0 to i1, moved
                                          a share k of the way toward root (spot rows inside a margin)
  edge(p, pts, i0, i1, w, col)            a band w px deep along the outline from i0 to i1 (draw it in the wing's
                                          pattern: the wing's clip keeps the inner half)
  veins(p, root, ends, col, w, bow)       veins from root out to each end, a little bowed
  eyespot(p, x, y, r, cols, ...)          rings of colours from the outside in (an eyespot, an ocellus)
  bars(p, pts, col)                       wedge bars: [(a, b, w0, w1), ...] from a to b, w0 wide at a, w1 at b
"""
import math
from core import asset, f, poly
from producelib import stamp, circle_d, oval
from flowerlib import slim
from buglib import lp, cr_pts, open_d

TOP = "seen from above, wings spread"


def fly(id_, title, note=TOP):
    reg = asset("animals/butterflies/" + id_, title, three_d="butterflies/" + id_, **({"note": note} if note else {}))

    def wrap(fn):
        reg(slim(fn))
        return fn
    return wrap


# outlines of the RIGHT wings (x >= 128); the forewing's points: root, along the costa to the apex, down the outer
# margin to the tornus, back along the inner margin; the hindwing's: root, costa, outer margin, inner margin
WINGS = {
    "nymphalid": ([(132, 84), (166, 56), (214, 38), (242, 42), (246, 62), (232, 100), (208, 126), (168, 130), (136, 110)],
                  [(134, 112), (176, 120), (210, 142), (220, 172), (206, 204), (170, 216), (142, 198), (132, 150)]),
    "danaus": ([(132, 84), (166, 56), (216, 34), (244, 34), (248, 52), (236, 86), (214, 118), (170, 128), (136, 110)],
               [(134, 112), (176, 118), (212, 140), (224, 170), (208, 202), (172, 214), (144, 196), (132, 150)]),
    "scalloped": ([(132, 84), (168, 54), (216, 36), (244, 38, 0), (240, 56), (246, 72, 0), (234, 94), (222, 116, 0),
                   (206, 126), (168, 130), (136, 110)],
                  [(134, 112), (178, 118), (212, 138), (224, 158, 0), (216, 170), (218, 186, 0), (206, 196), (202, 210, 0),
                   (182, 212), (168, 220, 0), (146, 200), (132, 150)]),
    "pierid": ([(132, 84), (166, 56), (214, 40), (240, 44), (246, 66), (234, 102), (208, 126), (168, 130), (136, 110)],
               [(134, 112), (176, 120), (210, 140), (220, 170), (206, 202), (170, 214), (142, 198), (132, 150)]),
    "gonepteryx": ([(132, 84), (170, 58), (214, 38), (246, 30, 0), (238, 62), (228, 96), (208, 124), (168, 130), (136, 110)],
                   [(134, 112), (176, 120), (210, 140), (222, 170, 0), (208, 196), (172, 214), (144, 200), (132, 150)]),
    "papilio": ([(132, 84), (164, 58), (210, 38), (244, 32), (242, 56), (228, 94), (206, 122), (166, 128), (136, 110)],
                [(134, 112), (174, 118), (206, 136), (218, 162), (214, 184), (202, 198), (198, 214), (197, 232), (195, 242),
                 (191, 242), (190, 230), (189, 214), (180, 210), (160, 212), (146, 204), (138, 178), (132, 150)]),
    "iphiclides": ([(132, 84), (164, 56), (212, 34), (246, 26), (240, 52), (224, 92), (200, 120), (164, 126), (136, 110)],
                   [(134, 112), (172, 116), (202, 132), (214, 156), (210, 176), (198, 190), (194, 216), (186, 246), (178, 246),
                    (180, 210), (172, 200), (156, 202), (144, 194), (138, 172), (132, 150)]),
    "morpho": ([(132, 84), (166, 52), (216, 30), (246, 28), (250, 50), (240, 92), (214, 124), (170, 132), (136, 110)],
               [(134, 112), (180, 118), (220, 138), (234, 170), (220, 206), (178, 224), (146, 206), (132, 150)]),
    "ulysses": ([(132, 84), (166, 54), (214, 34), (244, 32), (246, 54), (234, 92), (210, 122), (168, 130), (136, 110)],
                [(134, 112), (176, 118), (208, 136), (222, 162), (216, 186), (204, 200), (200, 214), (198, 230), (196, 242),
                 (192, 242), (191, 228), (190, 214), (176, 212), (158, 214), (144, 204), (136, 178), (132, 150)]),
    "heliconius": ([(132, 86), (172, 64), (222, 44), (250, 42), (248, 58), (230, 78), (194, 98), (158, 106), (136, 100)],
                   [(134, 104), (178, 108), (214, 122), (230, 140), (218, 158), (182, 168), (150, 160), (136, 132)]),
    "lycaenid": ([(132, 86), (166, 60), (208, 46), (232, 52), (236, 76), (222, 110), (198, 130), (164, 132), (136, 112)],
                 [(134, 114), (172, 122), (206, 140), (216, 166), (204, 192), (170, 206), (144, 192), (132, 150)]),
}


def scaled(pts, k, c=(128, 110)):
    return [(c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k, *q[2:]) for q in pts]


def _even(P, n):
    L = [0.0]
    for i in range(1, len(P)): L.append(L[-1] + math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))
    out, j = [], 0
    for i in range(n):
        t = L[-1] * (i + .5) / n
        while j < len(L) - 2 and L[j + 1] < t: j += 1
        u = (t - L[j]) / ((L[j + 1] - L[j]) or 1)
        out.append(lp(P[j], P[j + 1], u))
    return out


def along(pts, i0, i1, n, k=0.0, root=(134, 100)):
    """n points evenly spaced along the outline from point i0 to i1, moved a share k toward root"""
    P = cr_pts([q[:2] for q in pts[i0:i1 + 1]], 6)
    return [lp(q, root, k) for q in _even(P, n)]


def edge(p, pts, i0, i1, w, col, opacity=1.0):
    """a band w px deep along the outline from i0 to i1 (in a clipped pattern)"""
    p.path(open_d([q[:2] for q in pts[i0:i1 + 1]]), "none", line=col, width=w * 2)


def veins(p, root, ends, col, w=2.0, bow=.08):
    s = ""
    for x, y in ends:
        mx, my = (root[0] + x) / 2, (root[1] + y) / 2
        dx, dy = x - root[0], y - root[1]
        s += "M%s,%s Q%s,%s %s,%s " % (f(root[0]), f(root[1]), f(mx - dy * bow), f(my + dx * bow), f(x), f(y))
    p.stroke(s, col, w)


def eyespot(p, x, y, r, cols, ry=None, rot=0, glint=None):
    """concentric rings, cols from the outside in, each ring an equal share of r"""
    ry = ry or r
    n = len(cols)
    for i, c in enumerate(cols):
        k = 1 - i / n
        oval(p, x, y, r * k, ry * k, c, rot=rot, line=False)
    if glint: p.circle(x - r * .18, y - ry * .2, r / n * .7, glint, line=False)


def bars(p, spec, col):
    """wedge bars: [(a, b, w0, w1)] each a quadrilateral from a (w0 wide) to b (w1 wide), one path"""
    s = ""
    for a, b, w0, w1 in spec:
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        s += poly([(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2),
                   (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)])
    p.path(s, col, line=False)


def dots(p, pts, r, col):
    """many small round spots: one def, a <use> each"""
    stamp(p, circle_d(r), pts, col)
