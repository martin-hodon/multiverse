"""dressing.py -- WHAT FURNISHES A GREAT BUILDING (2027-01-01), a part of great.py's Great: figures in pediments, seated lions, candelabra, flagpoles, graves,
and a church's furniture -- high altar, side altars, pews, pulpit, organ -- so that what is entered is no empty shell."""
import math
from castlekit import PI, Q
from garden import ribbon
from kit import r4
from meshkit import Mesh

PAINT = {"oak": {"pattern": "timber/wood", "palette": ["#5f4430", "#523a29", "#6e5039", "#443022"]}, "altar": {"pattern": "stone/marble", "palette": "marble-rose"}, "picture": {"pattern": "panels/dom altarpiece", "align": "part"}, "small picture": {"pattern": "panels/dom altarpiece", "align": "part", "scale": 0.42}, "coffer ground": ("#7a3b30", "#6a3128"), "cloister wall": {"pattern": "stone/plaster", "palette": ["#e6dcc6", "#dccfb5", "#efe7d6", "#cbbd9f"]}, "vault": {"pattern": "stone/plaster", "palette": ["#f1eee6", "#e9e5da", "#f7f4ee", "#dedacd"]}, "organ pipes": ("#c9cdd0", "#a9aeb2"), "cloth": ("#efece2", "#d9d5c8"), "red cloth": ("#9a2f2c", "#7f2421"), "flag": ("#e9e7df", "#d3d0c5")}


def man(M, x, y, z, h, lean=0.0, s=1):
    """a robed figure in relief, its head away by `lean`"""
    f = lambda v: (x + lean * v * h * s, y + v * h * math.sqrt(max(.1, 1 - lean * lean)))
    return M.rings([[(f(v)[0] + r * h * math.cos(2 * PI * i / 7), f(v)[1] + (r * h * .5 * abs(lean) * math.sin(2 * PI * i / 7)), z + r * h * .8 * math.sin(2 * PI * i / 7)) for i in range(7)] for v, r in ((0, .17), (.3, .15), (.52, .12), (.74, .16), (.82, .06), (.87, .075), (.94, .075), (1, .02))])


class Dressing:
    def tympanum(self, name, at, w, rise, n=9, role="statue", about=None):
        """the figures in a pediment (w wide, rise high, its face at `at` [x, y, z, yaw]), the tallest in the middle, the last ones lying in the corners"""
        M = Mesh()
        for i in range(n):
            u = (2 * i / (n - 1) - 1) * .8; room = rise * (1 - abs(u)) * .86; s = 1 if u < 0 else -1; x = u * w / 2
            if abs(u) > .62: man(M, x - s * rise * .1, .04, .22, min(room * 2.2, rise * .8), .86, s); continue
            lean = [0, .18, -.12, .3][i % 4] if i != n // 2 else 0; man(M, x, .02, .22, room, abs(lean), s if lean > 0 else -s)
            for q in (-1, 1): a = .5 * (1 + (i * 7 + q) % 3); M.rings([[(x + q * (room * (.13 + t * .2)) + d, room * (.68 + t * .13 * (a - 1)) + e, .26 + t * .1) for d, e in ((-.05 * room, -.04 * room), (.05 * room, -.04 * room), (.05 * room, .04 * room), (-.05 * room, .04 * room))] for t in (0, 1)])
        self.add(name, M.part(at=[[r4(v) for v in q] for q in at]), about, role)

    def lions(self, name, at, k=1.0, role="bronze", about=None):
        """seated lions, 1.6 m high at k 1: haunches, chest, forelegs, mane, tail; [x, y, z, yaw]"""
        M = Mesh().box(0, -.1, .9, 1.9, 0, .12); el = lambda x, y, z, a, b, c: M.rings([[(x + a * math.sin(PI * max(.04, min(.96, j / 6))) * math.cos(2 * PI * i / 9), y - b * math.cos(PI * j / 6), z + c * math.sin(PI * max(.04, min(.96, j / 6))) * math.sin(2 * PI * i / 9)) for i in range(9)] for j in range(7)])
        el(0, .5, -.5, .38, .42, .46); [el(s * .33, .34, -.42, .15, .3, .34) for s in (-1, 1)]; el(0, .8, 0, .3, .5, .34); [M.rings([[(s * .2 + a * r, y, z + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, r in ((.1, .36, .1), (.18, .34, .08), (.85, .24, .1))]) for s in (-1, 1)]; [el(s * .2, .17, .46, .1, .07, .15) for s in (-1, 1)]; el(0, 1.22, .12, .37, .4, .34); el(0, 1.34, .3, .2, .22, .24); el(0, 1.27, .52, .11, .1, .1); M.rings([[(.3 + .05 * math.cos(2 * PI * i / 5) + x, y + .05 * math.sin(2 * PI * i / 5), z) for i in range(5)] for x, y, z in ((-.1, .25, -.9), (.12, .22, -.7), (.18, .2, -.3), (.16, .2, 0))])
        M.V = [(a * k, b * k, c * k) for a, b, c in M.V]; self.add(name, M.part(at=[[r4(v) for v in q] for q in at]), about, role)

    def candelabra(self, name, at, h=4.0, role="bronze"):
        """bronze candlesticks with a bowl of fire, [x, y, z]"""
        k = h / 4; self.add(name, Mesh().box(0, 0, 1.2 * k, 1.2 * k, 0, .5 * k).lathe([(.5 * k, .5 * k), (.42 * k, .8 * k), (.16 * k, 1.1 * k), (.2 * k, 1.5 * k), (.12 * k, 1.7 * k), (.11 * k, 3.0 * k), (.2 * k, 3.1 * k), (.16 * k, 3.25 * k), (.7 * k, 3.75 * k), (.74 * k, 4 * k), (.5 * k, 3.9 * k), (.02, 3.85 * k)], 12).part(at=[[r4(x), r4(y), r4(z), 0] for x, y, z in at]), None, role)

    def flags(self, name, at, h=12.0, cloth="flag"):
        """flagpoles, their flags hanging a little out: [x, z, yaw]"""
        M = [[r4(x), .05, r4(z), r4(a)] for x, z, a in at]; self.add(f"{name} poles", Mesh().box(0, 0, .7, .7, -.1, .35).lathe([(.1, .3), (.05, h)], 8).lathe([(.02, h - .05), (.14, h + .08), (.02, h + .24)], 8).part(at=M), None, "rail"); C = [[(.06 + 1.3 * u, v - .25 * u, .12 * math.sin(3.2 * u + d) * u + e) for v in (h - .3, h - 4.2) for e in ((-.02, .02) if v > h - 1 else (.02, -.02))] for d in (.4,) for u in (0, .33, .66, 1)]; self.add(name, Mesh().rings(C).part(at=M), None, cloth)

    def graves(self, name, pts, y=.05, flowers="red flowers", role="trim"):
        """slabs lying in the turf, a headstone and a strip of flowers to each, [x, z]"""
        M, f = self.stuff(role), self.stuff(flowers); [(M.box(x, z, .95, 1.9, y - .1, y + .16).box(x, z - .8, .8, .16, y + .1, y + .75), f.box(x, z + 1.15, .9, .35, y - .1, y + .22, .8)) for x, z in pts]; return name

    # ---- a church's furniture
    def altar(self, name, x, z, y, yaw=0.0, w=5.0, h=9.0, statue=True, about=None, stone="altar", about2=None):
        """a retable: mensa, two pairs of columns, a picture in a gilt frame, a broken pediment with a gilt glory; it looks along `yaw`, its back at (x, z)"""
        at = [[r4(x), r4(y), r4(z), r4(yaw)]]; u = w / 2; self.add(name, Mesh().box(0, .5, w, 1.0, 0, h * .18).box(0, .3, w * .86, .6, h * .17, h * .72).box(0, .45, w * 1.05, 1.1, h * .7, h * .77).box(0, 1.9, w * .55, .9, .0, 1.02).box(0, 1.6, w * .8, 2.6, -.05, .15).part(at=at), about, stone)
        C = Mesh(); [C.lathe([(w * .055, h * .18), (w * .045, h * .21), (w * .04, h * .62), (w * .065, h * .7)], 10, s * u * k, .85 if k > .8 else 1.0) for s in (-1, 1) for k in (.9, .66)]; self.add(f"{name} columns", C.part(at=at), None, "column" if "column" in self.roles else "trim")
        G = Mesh(); a, b, c, d = -w * .24, w * .24, h * .23, h * .64
        for p, q, r, s in ((a - .18, b + .18, d, d + .18), (a - .18, b + .18, c - .18, c), (a - .18, a, c, d), (b, b + .18, c, d)): G.box((p + q) / 2, .68, q - p, .3, r, s)
        for s in (-1, 1): G.rings([[(s * p, q, e) for p, q in ((u * 1.02, h * .77), (u * 1.02, h * .8), (u * .4, h * .9), (u * .4, h * .86))] for e in (.3, 1.0)])
        for i in range(16): t = 2 * PI * i / 16; r = w * (.3 if i % 2 else .2); G.rings([[(r0 * math.sin(t) + p * math.cos(t), h * .89 + r0 * math.cos(t) - p * math.sin(t), .55 + e) for p, e in ((-o, -.05), (o, -.05), (o, .05), (-o, .05))] for r0, o in ((.1, .1), (r, .03))])
        G.box(0, 1.9, .5, .4, 1.3, 2.0).lathe([(.16, 1.3), (.05, 1.45), (.04, 2.1), (.1, 2.15)], 8, -w * .2, 1.9).lathe([(.16, 1.3), (.05, 1.45), (.04, 2.1), (.1, 2.15)], 8, w * .2, 1.9); self.add(f"{name} gilding", G.part(at=at), None, "gilt"); self.add(f"{name} picture", Mesh().box(0, .62, b - a, .1, c, d).part(at=at), None, "picture" if w > 4.6 else "small picture"); self.add(f"{name} cloth", Mesh().box(0, 1.9, w * .57, .94, 1.0, 1.06).part(at=at), None, "cloth")
        if statue:
            for s in (-1, 1): q = (s * w * .5, 1.1); self.carve(f"{name} saint {'left' if s < 0 else 'right'}", x + q[0] * math.cos(yaw) + q[1] * math.sin(yaw), r4(y + h * .0 + .9), z - q[0] * math.sin(yaw) + q[1] * math.cos(yaw), yaw, min(2.3, h * .24), "man" if s < 0 else "woman", "gold", "roman", "blessing" if s < 0 else "prayer"); self.add(f"{name} saint's base {'left' if s < 0 else 'right'}", Mesh().box(q[0], q[1], .9, .8, 0, .92).part(at=at), None, "trim")

    def pews(self, name, x, z0, z1, y, w, aisle=2.4, every=1.05):
        """two blocks of pews either side of the middle aisle, from z0 to z1, `w` the half width they fill, looking toward -z"""
        n = int((z1 - z0) / every); b = w - aisle / 2; cx = aisle / 2 + b / 2; at = [[r4(x + s * cx), r4(y), r4(z0 + every * (i + .5)), 0] for s in (-1, 1) for i in range(n)]
        self.add(name, Mesh().box(0, .1, b, .38, .4, .46).box(0, .33, b, .06, .46, .98).box(0, .33, b + .06, .12, .96, 1.03).box(-b / 2 + .04, .12, .08, .62, 0, .95).box(b / 2 - .04, .12, .08, .62, 0, .95).part(at=at), None, "oak")

    def organ(self, name, x, z, y, w=7.0, d=2.6, up=6.0, h=6.0, yaw=PI):
        """a gallery over the door on two columns, an organ on it; its back at (x, z)"""
        at = [[r4(x), r4(y), r4(z), r4(yaw)]]; self.add(f"{name} gallery", Mesh().box(0, d / 2, w, d, up - .4, up).box(0, d - .1, w, .2, up, up + 1.0).box(0, d - .1, w + .1, .34, up + .95, up + 1.08).lathe([(.3, 0), (.2, .3), (.17, up - .8), (.3, up - .4)], 10, -w * .3, d - .4).lathe([(.3, 0), (.2, .3), (.17, up - .8), (.3, up - .4)], 10, w * .3, d - .4).part(at=at), None, "trim")
        C, P, G = Mesh(), Mesh(), Mesh(); k = w * .8
        for u, ww, hh in ((-.4, .2, 1.0), (-.14, .3, .72), (.14, .3, .72), (.4, .2, 1.0)):
            C.box(u * k, .7, ww * k, 1.1, up, up + .9).box(u * k, .55, ww * k, .7, up + .9, up + h * hh); G.box(u * k, .75, ww * k + .14, 1.2, up + h * hh, up + h * hh + .22); n = max(3, round(ww * k / .2))
            for i in range(n): px = u * k + (i - (n - 1) / 2) * ww * k / n * .94; ph = h * hh * (.78 if abs(i - (n - 1) / 2) < n / 4 else .66); P.lathe([(.02, up + .9), (.075, up + 1.3), (.075, up + .9 + ph * .8)], 6, px, 1.05)
        self.add(f"{name} case", C.part(at=at), "the organ", "oak"); self.add(f"{name} pipes", P.part(at=at), None, "organ pipes"); self.add(f"{name} crests", G.part(at=at), None, "gilt")

    def pulpit(self, name, x, z, y, yaw, k=1.0):
        """a pulpit on its stem with a sounding board"""
        self.add(name, Mesh().lathe([(.5, 0), (.25, .2), (.2, 1.5), (.9, 2.2), (.95, 2.3), (.95, 3.3), (1.02, 3.4), (.8, 3.4), (.8, 2.4), (.02, 2.35)], 8).lathe([(.02, 5.1), (1.25, 5.1), (1.3, 5.3), (.5, 5.7), (.3, 6.3), (.05, 6.6)], 8).box(0, -.9, 1.0, .14, 2.3, 5.3).part(at=[[r4(x), r4(y), r4(z), r4(yaw)]]), None, "oak"); self.add(f"{name} gilding", Mesh().lathe([(.98, 2.32), (1.04, 2.4), (.98, 2.48)], 8).lathe([(1.32, 5.1), (1.38, 5.2), (1.32, 5.32)], 8).lathe([(.02, 6.5), (.16, 6.7), (.02, 6.9)], 8).part(at=[[r4(x), r4(y), r4(z), r4(yaw)]]), None, "gilt")
