"""relief.py -- FIGURES CUT IN A WALL'S FACE (2027-01-01; nile_kush, roman_far, byzantine_rus): flat shapes a few centimetres proud of it, laid one over the other.
    R = Relief(P)                     P(u, v, d): the wall's place u along it, v up, d out from it
    R.egyptian(u, y, h, face, crown=, pose=, woman=)     one standing in the Egyptian way, h to the top of the head, walking to `face` (1: along u, -1: back)
    R.lion(u, y, h, face), R.vine(u0, u1, y, r), R.eros(u, y, h, face), R.mask(u, y, r)
    R.part(at=...)"""
import math
from meshkit import Mesh
T2 = 2 * math.pi
CROWNS = {
 "white": [[(-.06, .95), (.055, .95), (.045, 1.06), (.012, 1.19), (-.03, 1.19), (-.07, 1.05)]],
 "plumes": [[(-.06, .95), (.055, .95), (.05, 1.0), (-.055, 1.0)], [(-.055, .99), (-.005, .99), (-.003, 1.3), (-.03, 1.34), (-.055, 1.3)], [(.0, .99), (.05, .99), (.05, 1.3), (.025, 1.34), (.0, 1.3)]],
 "disc": [[(.062 * math.cos(k), 1.06 + .062 * math.sin(k)) for k in [T2 * i / 12 for i in range(12)]], [(-.05, .97), (-.03, .97), (-.08, 1.1), (-.1, 1.14)], [(.03, .97), (.05, .97), (.1, 1.14), (.08, 1.1)]],
 "throne": [[(-.045, .97), (.045, .97), (.045, 1.04), (.0, 1.04), (.0, 1.17), (-.045, 1.17)]],
 "atef": [[(-.05, .95), (.05, .95), (.05, 1.05), (.015, 1.2), (-.02, 1.2), (-.055, 1.05)], [(-.1, .98), (-.06, .97), (-.06, 1.12), (-.1, 1.14)], [(.06, .97), (.1, .98), (.1, 1.14), (.06, 1.12)]]}


class Relief:
    def __init__(s, P, d=.05): s.P, s.d, s.M = P, d, Mesh()
    def plate(s, Q, d0=-.03, d1=None):
        """a flat shape, its rim a little drawn in toward its face"""
        d1 = s.d if d1 is None else d1; cx, cy = sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q)
        s.M.rings([[s.P(x + (cx - x) * k, y + (cy - y) * k, d) for x, y in Q] for d, k in ((d0, 0), (d1 * .6, 0), (d1, .06))])
    def limb(s, L, w, d1=None):
        for (a, b), (c, e) in zip(L, L[1:]): l = math.dist((a, b), (c, e)) or 1; u, v = -(e - b) / l * w / 2, (c - a) / l * w / 2; s.plate([(a + u, b + v), (c + u * .8, e + v * .8), (c - u * .8, e - v * .8), (a - u, b - v)], d1=d1)
    def egyptian(s, x, y, h, face=1, crown="white", pose="staff", woman=False, head="man", d=None):
        """pose: staff (one hand on a staff, one down), pray (both hands raised), smite (an axe swung overhead, the other hand out with the foes' hair), embrace, gift; head: man, lion, falcon, ram"""
        d = d or s.d; T = lambda Q: [(x + face * a * h, y + b * h) for a, b in Q]; pl = lambda Q, e=d: s.plate(T(Q), d1=e); li = lambda L, w, e=d * 1.35: s.limb(T(L), w * h, e)
        if woman: pl([(-.06, .035), (.06, .035), (.075, .36), (.06, .56), (-.055, .56), (-.085, .40)]); pl([(-.06, .0), (.1, .0), (.05, .04), (-.05, .04)])
        else:
            pl([(-.17, 0), (-.03, 0), (-.05, .03), (-.1, .05), (-.0, .42), (-.1, .42), (-.165, .05)]); pl([(.08, 0), (.24, 0), (.22, .03), (.155, .05), (.09, .42), (-.03, .42), (.09, .05)], d * 1.15)
            pl([(-.115, .36), (.15, .335), (.065, .56), (-.06, .56)], d * 1.3); s.limb(T([(-.06, .5), (-.14, .36), (-.15, .2)]), .025 * h, d)
        pl([(-.055, .55), (.055, .55), (.10 if woman else .135, .80), (.10, .835), (-.10, .835), (-.10 if woman else -.135, .80)], d * 1.1)
        if woman: pl([(-.06, .97), (.0, .985), (.03, .95), (-.01, .9), (-.03, .72), (-.085, .72)], d * 1.5)
        H = {"man": [(-.035, .82), (.035, .82), (.04, .865), (.065, .875), (.06, .9), (.078, .912), (.06, .945), (.04, .975), (.0, .985), (-.05, .965), (-.06, .9)],
             "lion": [(-.07, .8), (.05, .8), (.06, .86), (.12, .865), (.125, .91), (.06, .945), (.03, .98), (-.05, .985), (-.09, .92)], "falcon": [(-.06, .8), (.05, .8), (.05, .87), (.1, .865), (.095, .905), (.05, .955), (.0, .98), (-.05, .96), (-.075, .9)],
             "ram": [(-.06, .8), (.04, .8), (.05, .86), (.12, .85), (.13, .885), (.05, .96), (.0, .98), (-.05, .96), (-.07, .9)]}[head]; pl(H, d * 1.3)
        if not woman and head == "man": pl([(-.07, .98), (-.01, .99), (-.035, .84), (-.06, .78), (-.09, .78)], d * 1.45)
        if head == "ram": li([(.02, .93), (.07, .9), (.045, .865)], .025)
        for Q in CROWNS.get(crown, ()): pl(Q, d * 1.2)
        A = {"staff": [[(.11, .8), (.16, .66), (.25, .62)], [(-.11, .8), (-.15, .62), (-.14, .46)]], "pray": [[(.11, .8), (.17, .68), (.27, .84)], [(-.09, .8), (.08, .66), (.2, .8)]], "smite": [[(.11, .8), (.2, .68), (.33, .62)], [(-.11, .8), (-.24, .88), (-.16, 1.06)]],
             "embrace": [[(.11, .8), (.2, .74), (.33, .78)], [(-.09, .8), (.08, .62), (.28, .6)]], "gift": [[(.11, .8), (.17, .66), (.3, .68)], [(-.09, .8), (.05, .62), (.26, .64)]]}[pose]
        for L in A: li(L, .042)
        if pose == "staff": li([(.25, .0), (.25, .98)], .014); li([(.21, .97), (.29, 1.0)], .02)
        if pose == "smite": li([(-.22, 1.0), (-.06, 1.28)], .022); pl([(-.08, 1.2), (.02, 1.22), (.0, 1.34), (-.08, 1.33)], d * 1.4)
        if pose == "gift": pl([(.25, .69), (.35, .69), (.33, .76), (.27, .76)])
        return s
    def foes(s, x, y, h, face=1, n=5):
        """the sheaf of kneeling foes, their heads in one fist, arms thrown up"""
        for k in range(n):
            a = x + face * k * .11 * h; T = lambda Q: [(a + face * u * h, y + v * h) for u, v in Q]; e = s.d * (1.3 - .1 * k); s.plate(T([(-.16, 0), (.1, 0), (.12, .07), (.03, .16), (-.03, .2), (-.1, .09)]), d1=e); s.plate(T([(-.05, .16), (.05, .16), (.08, .34), (-.04, .34)]), d1=e); s.plate(T([(.0, .34), (.07, .33), (.09, .4), (.05, .45), (-.01, .43)]), d1=e * 1.1); s.limb(T([(.06, .31), (.16, .36), (.14, .48)]), .025 * h, e)
        return s
    def lion(s, x, y, h, face=1, d=None):
        """a lion walking, a paw raised, its tail over its back; h to the crown of its head"""
        d = d or s.d; T = lambda Q: [(x + face * a * h, y + b * h) for a, b in Q]
        s.plate(T([(-.62, .42), (.35, .38), (.42, .62), (.2, .74), (-.3, .68), (-.62, .7), (-.7, .58)]), d1=d)
        for L, w in (([(-.58, .55), (-.66, .28), (-.56, .03), (-.46, .03)], .13), ([(-.48, .5), (-.42, .26), (-.36, .03), (-.26, .03)], .12), ([(.2, .5), (.18, .25), (.17, .03), (.27, .03)], .12), ([(.32, .5), (.48, .36), (.6, .42)], .11), ([(-.66, .62), (-.86, .72), (-.78, .95), (-.6, .98)], .05)): s.limb(T(L), w * h, d)
        s.plate(T([(.38 + .25 * math.cos(k), .74 + .26 * math.sin(k)) for k in [T2 * i / 11 for i in range(11)]]), d1=d * 1.3); s.plate(T([(.32, .66), (.5, .6), (.66, .64), (.66, .74), (.52, .86), (.36, .88)]), d1=d * 1.9); return s
    def mask(s, x, y, r, lion=False):
        """a head looking straight out of the wall"""
        n = 12; ring = lambda k, d: [s.P(x + r * k * .82 * math.cos(T2 * i / n), y + r * k * math.sin(T2 * i / n) * (1.15 if math.sin(T2 * i / n) < 0 else 1), d * r) for i in range(n)]
        if lion: s.M.rings([ring(1.35, -.1), ring(1.35, .18), ring(1.1, .3)])
        s.M.rings([ring(1, -.1), ring(1, .35), ring(.82, .62), ring(.45, .78)]); b = lambda a, c, w, h, d0, d1: s.M.rings([[s.P(x + r * (a + u * w), y + r * (c + v * h), r * d) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d in (d0, d1)])
        b(0, -.02, .1, .26, .6, .98); b(0, -.5, .3, .05, .5, .8); [b(q * .34, .28, .16, .05, .5, .82) for q in (-1, 1)]; return s
    def vine(s, x0, x1, y, r, d=None):
        """a scroll of acanthus running from x0 to x1, its tendrils turning in and out by turns, a flower in each"""
        n = max(1, round(abs(x1 - x0) / (1.7 * r))); w = (x1 - x0) / n
        for k in range(n):
            c, q = x0 + w * (k + .5), 1 if k % 2 else -1; L = [(c + r * (.86 - .09 * i) * math.cos(.5 * i + .5) * (1 if w > 0 else -1), y + q * r * (.86 - .09 * i) * math.sin(.5 * i + .5)) for i in range(-1, 8)]; s.limb(L, r * .16, d); s.plate([(c + r * (.3 if i % 2 else .16) * math.cos(T2 * i / 10), y + r * (.3 if i % 2 else .16) * math.sin(T2 * i / 10)) for i in range(10)], d1=d)
            for i in (1, 3, 5): a, b = L[i]; t = .5 * (i - 1) + .5; s.plate([(a + r * u * math.cos(t) - r * v * math.sin(t), b + q * (r * u * math.sin(t) + r * v * math.cos(t))) for u, v in ((0, -.14), (.26, .02), (0, .14), (-.06, 0))], d1=d)
        return s
    def eros(s, x, y, h, face=1, d=None):
        """a winged boy running, a spear in his hands"""
        d = d or s.d * 1.5; T = lambda Q: [(x + face * a * h, y + b * h) for a, b in Q]; s.plate(T([(-.09, .42), (.06, .40), (.13, .72), (.02, .78), (-.08, .74)]), d1=d); s.plate(T([(.06 + .1 * math.cos(T2 * i / 9), .88 + .11 * math.sin(T2 * i / 9)) for i in range(9)]), d1=d * 1.2)
        for L, w in (([(.0, .44), (.2, .3), (.14, .04), (.26, .02)], .1), ([(-.03, .44), (-.14, .24), (-.36, .2)], .1), ([(.08, .7), (.22, .56), (.36, .6)], .06), ([(-.05, .7), (-.2, .58), (-.1, .48)], .06), ([(-.35, .42), (.62, .66)], .025)): s.limb(T(L), w * h, d)
        s.plate(T([(-.05, .72), (-.12, .6), (-.42, .74), (-.5, 1.0), (-.3, .96)]), d1=d * .8); return s
    def part(s, **k): return s.M.part(**k)


# ---- FIGURES OF PLATES (trajan.py, gobekli.py, siegessaeule.py, voelkerschlacht.py, precinct.py): a few dozen triangles each, so that hundreds can stand on one wall:
#     man = relief((rect(-.1, 0, .1, .8), .09), (oval(0, .9, .07, .09), .1)); A("men", scaled(man, .6).part(at=[[x, y, z, yaw], ...]))      (+z out of the face)
def relief(*plates, sink=.06):
    """plates (outline [(u, v) ...], how far it stands out) on a face; each goes `sink` into it, and its back is left out"""
    M = Mesh()
    for pts, t in plates:
        k = len(pts); cu, cv = (sum(p[c] for p in pts) / k for c in (0, 1)); o = len(M.V)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts = pts[::-1]
        M.V += [(u, v, -sink) for u, v in pts] + [(cu + (u - cu) * .78, cv + (v - cv) * .84, t) for u, v in pts]
        M.F += [q for i in range(k) for j in ((i + 1) % k,) for q in ((o + i, o + j, o + k + j), (o + i, o + k + j, o + k + i))] + [(o + k, o + k + i, o + k + i + 1) for i in range(1, k - 1)]
    return M


def scaled(M, h, flip=False):
    """`h` times as large; `flip`: looking the other way"""
    M.V = [((-x if flip else x) * h, y * h, z * h) for x, y, z in M.V]
    if flip: M.F = [f[::-1] for f in M.F]
    return M


def oval(x, y, a, b, n=6):
    return [(x + a * math.cos(2 * math.pi * (i + .5) / n), y + b * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]


def rect(x0, y0, x1, y1, lean=0):
    """a block from its foot to its head, the head moved over by `lean`"""
    return [(x0, y0), (x1, y0), (x1 + lean, y1), (x0 + lean, y1)]


def band(pts, w, t):
    """a line (an arm, a snake, a tail) w wide as plates, one a stretch, each run on a little past its ends so that they overlap at the bends"""
    out = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        l = math.hypot(c - a, d - b) or 1; x, y = (c - a) / l * w, (d - b) / l * w
        out.append(([(a - .3 * x + y / 2, b - .3 * y - x / 2), (c + .3 * x + y / 2, d + .3 * y - x / 2), (c + .3 * x - y / 2, d + .3 * y + x / 2), (a - .3 * x - y / 2, b - .3 * y + x / 2)], t))
    return out
