"""rooms.py -- A HOUSE OF ROOMS (2027-01-01): what the White House, the Reichstag, Casa Batllo, Burg Eltz and the Louvre's pavilions
are laid out with. A SHELL on its outline whose doors and windows are said by where they stand on the plan (not by face and
offset), walls inside on a line with their doorways, floors with holes, the stair of a shaft through all its storeys, an
oval room in its square of masonry.

    from rooms import House, Shell, op_, ellipse
    H = House(D)              a kit.Doc
    S = Shell(points, storeys); S.put((x, z), storey, width, sill, height, ROUND); S.write(H, "residence")"""
import math
from kit import FLAT, ROUND, at, r4, tiles, split
from geom import wall_line_at, along, area2

Q, PI = math.pi / 2, math.pi
r3 = lambda v: round(v, 3)
rect = lambda x0, z0, x1, z1: [[r3(x0), r3(z1)], [r3(x1), r3(z1)], [r3(x1), r3(z0)], [r3(x0), r3(z0)]]   # (faces: 0 +z, 1 +x, 2 -z, 3 -x)
def op_(u, w, sill, h, head=FLAT, sur=None, **kw):
    """an opening `h` high to its crown"""
    prof = head["profile"]; rise = w / 2 if prof == "semicircular" else head.get("rise", 0) if prof == "segmental" else w / 2 * math.sqrt(1 + 2 * head["spread"]) if prof == "pointed" else 0
    return {"at": r4(u), "width": r4(w), "sill": r4(sill), "springing": r4(sill + h - rise), "head": head, **({"surround": sur} if sur else {}), **kw}
def ellipse(cx, cz, rx, rz, a0, a1, n):
    """n + 1 points of an ellipse, the angle from -z toward +x (degrees)"""
    return [[r3(cx + rx * math.sin(math.radians(a0 + (a1 - a0) * i / n))), r3(cz - rz * math.cos(math.radians(a0 + (a1 - a0) * i / n)))] for i in range(n + 1)]

def curve(pts, step):
    """a Catmull-Rom curve through the points, a point about every `step` metres: [(x, z), ...] (sweep.js runs the same one)"""
    out = []
    for i in range(len(pts) - 1):
        q = [pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]]; n = max(1, round(math.dist(q[1], q[2]) / step))
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2 * q[1][k] + (q[2][k] - q[0][k]) * t + (2 * q[0][k] - 5 * q[1][k] + 4 * q[2][k] - q[3][k]) * t * t + (3 * q[1][k] - q[0][k] - 3 * q[2][k] + q[3][k]) * t ** 3) for k in (0, 1)))
    return out + [tuple(pts[-1])]


class Shell:
    """the outer walls: an outline (turning as `rect` does), its storeys, and openings put where they stand"""
    def __init__(self, pts, storeys, t=.9, y=0.0):
        self.pts, self.st, self.t, self.y, self.ops = [[r3(a), r3(b)] for a, b in pts], list(storeys), t, y, {}

    def face(self, p):
        """the face nearest the point, and how far along it from its middle"""
        best = None
        for i, a in enumerate(self.pts):
            b = self.pts[(i + 1) % len(self.pts)]; L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            s = (p[0] - a[0]) * e[0] + (p[1] - a[1]) * e[1]; c = min(L, max(0, s)); d = math.hypot(a[0] + e[0] * c - p[0], a[1] + e[1] * c - p[1])
            if best is None or d < best[0] - 1e-6: best = (d, i, s - L / 2)
        return best[1], best[2]

    def put(self, p, k, w, sill, h, head=FLAT, sur=None, **kw):
        i, u = self.face(p); self.ops.setdefault((i, k), []).append(op_(u, w, sill, h, head, sur, **kw)); return self

    def door(self, p, k, w, h, head=FLAT, sur=None, **kw): return self.put(p, k, w, 0, h, head, sur, glass=False, **kw)

    def part(self, **kw):
        n, K = len(self.pts), len(self.st)
        faces = {str(i): [{**({"h": self.st[k]} if k < K - 1 else {}), "openings": self.ops.get((i, k), [])} for k in range(K)] for i in range(n)}
        return {"type": "enclosure", "plan": {"points": self.pts}, "thickness": self.t, "height": r4(sum(self.st)), "glass": True, "interior": True, "courses": True,
                "faces": faces, "at": [[0, r4(self.y), 0, 0]], **kw}


class House:
    def __init__(self, D): self.D, self.n = D, {}

    def name(self, k):
        self.n[k] = self.n.get(k, 0) + 1; return k if self.n[k] == 1 else f"{k} {self.n[k]}"

    def add(self, k, d, about=None): return self.D.add(self.name(k), d, about)

    def wall(self, k, a, b, y, h, t=.3, ways=(), **kw):
        """a wall on the middle line a -> b, `ways` its doorways: (x, z, width, height[, head])"""
        L, p = wall_line_at(a, b, t, y)
        ops = [op_(along(a, b, q[:2]), q[2], 0, q[3], q[4] if len(q) > 4 else FLAT, glass=False) for q in ways]
        return self.add(k, {"type": "wall", "width": r4(L), "height": r4(h), "thickness": t, "tiers": [{"openings": ops}], "glass": False, "at": [p], **kw})

    def floor(self, k, rects, top, t=.3, holes=(), **kw):
        """a floor whose top is at `top`, less its holes, pieces of a width as one part"""
        groups = {}
        for R in rects:
            for a, b, c, d in tiles(*R, list(holes)): groups.setdefault((r4(c - a), r4(d - b)), []).append(at((a + c) / 2, top - t, (b + d) / 2))
        for (w, l), places in sorted(groups.items()):
            if w > .02 and l > .02: self.add(k, {"type": "box", "width": w, "length": l, "height": t, "at": places, **kw})

    def block(self, k, pts, y, h, **kw):
        """a prism on an outline, whichever way it turns"""
        pts = pts if area2(pts) < 0 else pts[::-1]
        return self.add(k, {"type": "prism", "plan": {"points": [[r3(a), r3(b)] for a, b in pts]}, "height": r4(h), "railing": False, "at": [[0, r4(y), 0, 0]], **kw})

    def box(self, k, x0, x1, z0, z1, y, h, **kw): return self.add(k, {"type": "box", "width": r4(x1 - x0), "length": r4(z1 - z0), "height": r4(h), "at": [at((x0 + x1) / 2, y, (z0 + z1) / 2)], **kw})

    def shaft(self, k, foot, yaw, y, flights, rise, run, w, gap, depth, side=1, soffit=.25, **kw):
        """the stair of a shaft: flights there and back, one over another; `side` -1: the way back on the other hand"""
        s = side * (w + gap) / 2
        def node(i):
            land = {"depth": depth, "width": r4(2 * w + gap), "shift": r4(s)}
            if i + 1 < len(flights): land["then"] = [{"from": "back", "at": r4(s), **node(i + 1)}]
            return {"flight": flights[i], "width": w, "landing": land}
        return self.add(k, {"type": "staircase", "rise": r4(rise), "run": r4(run), "soffit": soffit, **node(0), "at": [[r4(foot[0]), r4(y), r4(foot[1]), r4(yaw)]], **kw})

    def items(self, k, item, places, **kw):
        return self.add(k, {"type": "item", "item": item if "/" in item else f"items/furniture/{item}", "at": [at(*p) for p in places], **kw})

    def lines(self, k, paths, w, h, **kw):
        return self.add(k, {"type": "bars", "w": w, "h": h, "paths": [[[r3(v) for v in p] for p in q] for q in paths], **kw})

    def rail(self, k, runs, h=1.0, every=.13, post=.025, **kw):
        """an iron railing along the runs [(x, y, z), ...] at their own heights: a rail above, one below, bars between"""
        up = lambda p, d: [p[0], p[1] + d, p[2]]; bars = []
        for q in runs:
            for a, b in zip(q, q[1:]):
                n = max(1, round(math.dist(a, b) / every)); bars += [[up([a[i] + (b[i] - a[i]) * j / n for i in range(3)], d) for d in (0, h - .03)] for j in range(n + 1)]
        self.lines(k, bars, post, post, caps=False, kind="iron", **kw)
        self.lines(k + " rails", [[up(p, d) for p in q] for q in runs for d in (h - .03, .12)], .05, .04, kind="iron")


def oval_poche(H, k, cx, cz, rx, rz, X, z_back, z_front, sz, y, h, door_h, dz, dw=1.4, back=.85, n=14):
    """AN OVAL ROOM IN ITS SQUARE: the masonry between the oval (its long axis along z) and the walls x = cx +- X, from the
    bow's wall `z_front` to the wall behind `z_back`; sz +1: the bow looks toward -z. A door through each flank at z = dz and
    one `back` half wide in the middle of the wall behind."""
    xo = lambda z: rx * math.sqrt(max(0, 1 - ((z - cz) / rz) ** 2)); za, zb = dz - sz * dw / 2, dz + sz * dw / 2
    arc = lambda p, q: [(xo(p + (q - p) * i / n), p + (q - p) * i / n) for i in range(n + 1)]
    zt = cz - sz * rz * math.sqrt(1 - (back / rx) ** 2)
    for s in (1, -1):
        P = lambda pts: [(cx + s * x, z) for x, z in pts]
        H.block(k, P([(X, zb), (X, z_back), (back, z_back)] + arc(zt, zb)), y, h)
        H.block(k, P([(X, z_front), (X, za)] + arc(za, z_front)), y, h)
        H.block(k, P([(X, za), (X, zb), (xo(zb), zb), (xo(za), za)]), y + door_h, h - door_h)
