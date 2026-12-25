"""JUGENDSTIL / SECESSION ORNAMENT (2026-12-22, the Secession Building): the pieces Olbrich's house is dressed with, kept
here so another Vienna Secession or Art Nouveau front can use them --

  face_pt                 a point in a FACE's frame (u along it, v up, w out of it) -> the asset's; a face's `yaw` turns
                          its outward normal from +z (yaw 0: faces +z; pi/2: +x; -pi/2: -x; pi: -z)
  lettering / text_paths  JUGENDSTIL CAPITALS as strokes (a `bars` part laid on a face): tall narrow letters, the waist
                          of E, F, H, R set high (.6), the round letters drawn as polygons -- "DER ZEIT IHRE KVNST"
  Leaves                  LAUREL LEAVES laid flat on faces: one loft (a lens, pointed at both ends) per tilt in the face's
                          plane, every leaf an instance of the nearest tilt; berries with them
  Strokes                 bars on faces (stems, snakes, door ornament) gathered a part per face
  laurel_tree             a stylised laurel tree in relief: stems rising up a face to an oval crown of leaves and berries
  festoon / leaf_band     a garland of leaves hung between two points; a straight band of leaves in herringbone
  owl                     Moser's owl in relief: body, head, eye discs, beak, ear tufts, the perch
  wreath_bearer           Moser's wreath-bearer (the Secession's rear): a dancing woman in a long gown holding up a wreath
  frieze_figure           the Beethoven Frieze's figures as silhouettes in relief (genii, knight, Typhoeus, gorgons, poetry,
                          choir, the kiss)
  gorgon                  a Gorgon mask in relief (Schimkowitz's over the Secession's door): face, brows, eyes, mouth, and
                          snakes writhing out round it
  leaf_dome               THE OPENWORK LAUREL DOME ("golden cabbage"): an iron frame of meridians and rings on a ring at
                          the cut, the leaves strewn over the sphere (Fibonacci points, jittered in and out) each a thin
                          flat bar in the tangent plane at its own angle, and the berries among them
  turtle_bowl             Oerley's plant bowl carried on bronze turtles (the Secession's steps), its laurel bush
  sphere_sections, balls  (as gaudi.py's: a copy, so this module does not lean on that one)
Frame: metres, y up; placements [x, y, z, yaw] as the engine's (x' = x cos + z sin, z' = -x sin + z cos).
"""
import math, random
from kit import r4

r3 = lambda v: round(v, 3)


def sphere_sections(r, n=4, y=0.0):
    return [{"s": r3(y - r * math.cos(math.pi * k / n)), "a": r3(r * math.sin(math.pi * k / n)), "b": r3(r * math.sin(math.pi * k / n))} for k in range(n + 1)]


def balls(add, name, pts, r, about=None, sides=8, n=4):
    """balls of radius r centred at the points [x, y, z] (or [x, y, z, yaw]): one instanced loft"""
    d = {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": sphere_sections(r, n),
         "at": [[r3(p[0]), r3(p[1]), r3(p[2]), r3(p[3] if len(p) > 3 else 0)] for p in pts]}
    if about: d["_about"] = about
    return add(name, d)


def face_pt(o, yaw, u, v, w=0.0):
    """the point (u along the face, v up, w out of it) of a face whose origin is o and outward normal is yaw from +z"""
    c, s = math.cos(yaw), math.sin(yaw)
    return [o[0] + u * c + w * s, o[1] + v, o[2] - u * s + w * c]


# ---- lettering ------------------------------------------------------------------------------------------------------
def _arc(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# (in units of the capital height; strokes are polylines; the waists high, as Olbrich and Moser drew them)
GLYPHS = {
    "A": [[(0, 0), (.25, 1), (.5, 0)], [(.1, .42), (.4, .42)]],
    "B": [[(0, 0), (0, 1), (.3, 1), (.42, .9), (.42, .7), (.3, .6), (0, .6)], [(.3, .6), (.46, .48), (.46, .12), (.32, 0), (0, 0)]],
    "C": [_arc(.27, .5, .27, .5, 45, 315, 8)],
    "D": [[(0, 0), (0, 1), (.22, 1), (.42, .88), (.5, .66), (.5, .34), (.42, .12), (.22, 0), (0, 0)]],
    "E": [[(.45, 1), (0, 1), (0, 0), (.45, 0)], [(0, .6), (.36, .6)]],
    "F": [[(.45, 1), (0, 1), (0, 0)], [(0, .6), (.36, .6)]],
    "G": [_arc(.27, .5, .27, .5, 45, 330, 8) + [(.54, .45), (.3, .45)]],
    "H": [[(0, 0), (0, 1)], [(.48, 0), (.48, 1)], [(0, .6), (.48, .6)]],
    "I": [[(0, 0), (0, 1)]],
    "K": [[(0, 0), (0, 1)], [(.46, 1), (0, .42)], [(.13, .55), (.48, 0)]],
    "L": [[(0, 1), (0, 0), (.42, 0)]],
    "M": [[(0, 0), (0, 1), (.3, .38), (.6, 1), (.6, 0)]],
    "N": [[(0, 0), (0, 1), (.48, 0), (.48, 1)]],
    "O": [_arc(.27, .5, .27, .5, 0, 360, 12)],
    "P": [[(0, 0), (0, 1), (.32, 1), (.46, .9), (.46, .7), (.32, .6), (0, .6)]],
    "R": [[(0, 0), (0, 1), (.32, 1), (.46, .9), (.46, .72), (.32, .6), (0, .6)], [(.22, .6), (.48, 0)]],
    "S": [[(.46, .88), (.34, 1), (.12, 1), (0, .86), (0, .7), (.12, .58), (.36, .46), (.48, .32), (.48, .14), (.36, 0), (.12, 0), (0, .12)]],
    "T": [[(0, 1), (.5, 1)], [(.25, 1), (.25, 0)]],
    "U": [[(0, 1), (0, .22), (.1, .04), (.24, 0), (.38, .04), (.48, .22), (.48, 1)]],
    "V": [[(0, 1), (.25, 0), (.5, 1)]],
    "W": [[(0, 1), (.16, 0), (.32, .62), (.48, 0), (.64, 1)]],
    "Z": [[(0, 1), (.48, 1), (0, 0), (.48, 0)]],
    ".": [[(.05, .44), (.05, .56)]],
    "\u00b7": [[(.05, .44), (.05, .56)]],
    ",": [[(.05, .1), (.02, -.08)]],
}


def text_paths(text, h, track=.22):
    """the strokes of one line of capitals `h` high, centred on u = 0 with its baseline on v = 0: ([[(u, v), ...]], width)"""
    out, x = [], 0.0
    for ch in text.upper():
        if ch == " ": x += .38 * h; continue
        g = GLYPHS[ch]
        w = max(p[0] for s in g for p in s)
        out += [[(x + p[0] * h, p[1] * h) for p in s] for s in g]
        x += (w + track) * h
    x -= track * h
    return [[(r4(u - x / 2), r4(v)) for u, v in s] for s in out], x


def lettering(add, name, lines, o, yaw, h, depth=.05, stroke=None, lead=1.7, about=None):
    """gilt capitals on a face: `lines` (top to bottom) `h` high, the block centred on o (a point ON the face), the strokes
    `stroke` wide (h * .12) and standing `depth` proud (2 cm set into it) -- a `bars` part placed on the face; returns
    (name, the widest line's width)"""
    stroke = stroke or h * .12
    paths, wid = [], 0.0
    n = len(lines); tot = h + (n - 1) * h * lead
    for i, ln in enumerate(lines):
        ps, w = text_paths(ln, h)
        wid = max(wid, w)
        y0 = tot / 2 - h - i * h * lead
        paths += [[[u, r4(v + y0), r4(depth / 2 - .02)] for u, v in s] for s in ps]
    d = {"type": "bars", "w": depth, "h": r4(stroke), "paths": paths, "at": [[r4(o[0]), r4(o[1]), r4(o[2]), r4(yaw)]]}
    if about: d["_about"] = about
    add(name, d)
    return name, wid


# ---- strokes on faces -----------------------------------------------------------------------------------------------
class Strokes:
    """bars laid on faces (stems, snakes, rods), `w` proud of the face and `h` wide, gathered a part per face"""

    def __init__(self, prefix, w=.05, h=.06):
        self.prefix, self.w, self.h, self.faces = prefix, w, h, {}

    def path(self, o, yaw, pts, w=None):
        """a polyline of (u, v) points on the face (o, yaw); it stands proud by its own w (set 1 cm into the face)"""
        key = (tuple(r4(c) for c in o), r4(yaw))
        ww = self.w if w is None else w
        self.faces.setdefault(key, []).append([[r4(u), r4(v), r4(ww / 2 - .01)] for u, v in pts])

    def emit(self, add, about=None):
        names = []
        for k, ((o, yaw), paths) in enumerate(sorted(self.faces.items())):
            d = {"type": "bars", "w": self.w, "h": self.h, "caps": False, "paths": paths, "at": [[o[0], o[1], o[2], yaw]]}
            if about and not k: d["_about"] = about
            names.append(add(self.prefix if not k else f"{self.prefix} {k + 1}", d))
        return names


# ---- leaves laid on faces -------------------------------------------------------------------------------------------
class Leaves:
    """LAUREL LEAVES flat on faces: a lens L long, W wide, T thick, pointed at both ends; one loft per TILT (its angle in
    the face's plane, degrees from the horizontal), every leaf an instance of the nearest; berries (balls) with them"""
    TILTS = (-60, -30, 0, 30, 60, 90)

    def __init__(self, prefix, L=.34, W=.11, T=.04, berry=.055):
        self.prefix, self.L, self.W, self.T, self.berry = prefix, L, W, T, berry
        self.inst = {t: [] for t in self.TILTS}
        self.berries = []

    def leaf(self, o, yaw, u, v, ang, w=0.0):
        a = ((ang + 90) % 180) - 90
        t = min(self.TILTS, key=lambda q: min(abs(q - a), abs(q - a - 180), abs(q - a + 180)))
        p = face_pt(o, yaw, u, v, w + self.T / 2 - .012)
        self.inst[t].append([r4(p[0]), r4(p[1]), r4(p[2]), r4(yaw)])

    def berry_at(self, o, yaw, u, v, w=0.0):
        p = face_pt(o, yaw, u, v, w + self.berry * .6)
        self.berries.append([r4(p[0]), r4(p[1]), r4(p[2]), r4(yaw)])

    def _loft(self, t):
        L, W, T = self.L, self.W, self.T
        if t == 90:   # (upright: along y, its width across the face, its thickness out of it)
            return {"type": "loft", "axis": "y", "sides": 4, "smooth": 1, "sections": [
                {"s": r4(-L / 2), "a": 0, "b": 0}, {"s": r4(-L * .08), "a": r4(W / 2), "b": r4(T / 2)}, {"s": r4(L / 2), "a": 0, "b": 0}]}
        k = math.tan(math.radians(t)); B = W / 2 / math.cos(math.radians(t))
        return {"type": "loft", "axis": "x", "sides": 4, "smooth": 1, "sections": [
            {"s": r4(-L / 2), "v": r4(-L / 2 * k), "a": 0, "b": 0}, {"s": r4(-L * .08), "v": r4(-L * .08 * k), "a": r4(T / 2), "b": r4(B)},
            {"s": r4(L / 2), "v": r4(L / 2 * k), "a": 0, "b": 0}]}

    def emit(self, add, about=None, berry_about=None):
        names, first = [], True
        for k, t in enumerate(self.TILTS):
            if not self.inst[t]: continue
            d = {**self._loft(t), "at": self.inst[t]}
            if about and first: d["_about"] = about
            first = False
            names.append(add(f"{self.prefix} {k + 1}", d))
        if self.berries:
            names.append(balls(add, f"{self.prefix} berries", self.berries, self.berry, about=berry_about, sides=4, n=2))
        return names

    def count(self):
        return sum(len(v) for v in self.inst.values())


def laurel_tree(lv, st, o, yaw, v0, v1, crown_w, crown_h, stems=3, seed=1, spread=.5, density=1.0):
    """a LAUREL TREE in relief on the face (o, yaw): `stems` slender stems from v0 up to the crown's foot v1, then an oval
    crown crown_w x crown_h of leaves (Leaves lv) and berries over them; the stems on Strokes st"""
    R = random.Random(seed)
    for i in range(stems):
        u0 = (i - (stems - 1) / 2) * spread * .3
        u1 = (i - (stems - 1) / 2) * spread
        st.path(o, yaw, [(u0, v0), (u0 + (u1 - u0) * .3, v0 + (v1 - v0) * .6), (u1, v1 + crown_h * .25)])
    cu, cv = 0.0, v1 + crown_h / 2
    n = int(crown_w * crown_h * 22 * density)
    for _ in range(n):
        while True:
            x, y = R.uniform(-1, 1), R.uniform(-1, 1)
            if x * x + y * y <= 1: break
        u, v = cu + x * crown_w / 2, cv + y * crown_h / 2
        ang = math.degrees(math.atan2(y, x)) + R.uniform(-35, 35)       # (leaves fanning out from the crown's heart)
        lv.leaf(o, yaw, u, v, ang)
    for _ in range(max(3, n // 7)):
        x, y = R.uniform(-.85, .85), R.uniform(-.85, .85)
        if x * x + y * y <= .72: lv.berry_at(o, yaw, cu + x * crown_w / 2, cv + y * crown_h / 2, lv.T * .5)


def festoon(lv, o, yaw, a, b, sag, step=.26, rosette=True):
    """a GARLAND of laurel hung from a to b ((u, v) on the face), sagging `sag` at its middle: leaves along it in pairs
    following the curve, thickest at the middle, berries in it; rosettes (clusters) at its two ends"""
    n = max(4, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t)))
    for i in range(n):
        (u0, v0), (u1, v1) = pts[i], pts[i + 1]
        ang = math.degrees(math.atan2(v1 - v0, u1 - u0)); t = (i + .5) / n
        fat = .5 + 1.2 * math.sin(math.pi * t)
        um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        lv.leaf(o, yaw, um + nx * .05 * fat, vm + ny * .05 * fat, ang + 28)
        lv.leaf(o, yaw, um - nx * .05 * fat, vm - ny * .05 * fat, ang - 28)
        if i % 3 == 1: lv.berry_at(o, yaw, um, vm, lv.T * .4)
    if rosette:
        for (u, v) in (a, b):
            for k in range(4):
                lv.leaf(o, yaw, u + .12 * math.cos(k * math.pi / 2 + .4), v + .12 * math.sin(k * math.pi / 2 + .4), k * 90 + 23)
            lv.berry_at(o, yaw, u, v, lv.T * .5)


def leaf_band(lv, o, yaw, u0, u1, v, step=.16, rows=1, gap=.13):
    """a straight BAND of laurel leaves from u0 to u1 at height v (rows of them `gap` apart), in herringbone"""
    n = max(1, int(abs(u1 - u0) / step))
    for r in range(rows):
        vv = v + (r - (rows - 1) / 2) * gap
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n
            lv.leaf(o, yaw, u, vv + .025 * (1 if i % 2 else -1), 30 if i % 2 else -30)


# ---- relief figures -------------------------------------------------------------------------------------------------
def _blob(rx, ry, rz, sides=8):
    secs = [{"s": r4(rx * t), "u": 0, "v": 0, "a": r4(rz * f), "b": r4(ry * f), "n": 2.0}
            for t, f in ((-1.0, 0.2), (-0.45, 0.9), (0.45, 0.9), (1.0, 0.2))]
    return {"type": "loft", "axis": "x", "sides": sides, "sections": secs}


class Figures:
    """relief features (ellipsoids) gathered by kind: one instanced loft per kind"""

    def __init__(self, prefix):
        self.prefix, self.kinds = prefix, {}

    def blob(self, kind, o, yaw, u, v, w, rx, ry, rz, sides=8):
        key = (kind, r4(rx), r4(ry), r4(rz), sides)
        p = face_pt(o, yaw, u, v, w)
        self.kinds.setdefault(key, []).append([r4(p[0]), r4(p[1]), r4(p[2]), r4(yaw)])

    def emit(self, add, abouts=None):
        names, seen = [], {}
        for (kind, rx, ry, rz, sides), pts in self.kinds.items():
            k = seen.get(kind, 0); seen[kind] = k + 1
            d = {**_blob(rx, ry, rz, sides), "at": pts}
            if abouts and kind in abouts and not k: d["_about"] = abouts[kind]
            names.append(add(f"{self.prefix} {kind}" + (f" {k + 1}" if k else ""), d))
        return names


def owl(fg, st, o, yaw, u, v, S=1.0):
    """MOSER'S OWL in relief, its feet at (u, v) on the face, S its size (1: 1.5 m): a pear of a body, the round head, two
    big eye discs (gilt) with the brows over them, the beak, the ear tufts, the wing's edge and the perch"""
    b = fg.blob
    b("owl body", o, yaw, u, v + .55 * S, 0, .36 * S, .55 * S, .2 * S, 10)
    b("owl head", o, yaw, u, v + 1.12 * S, .04 * S, .34 * S, .28 * S, .18 * S, 10)
    for s in (-1, 1):
        b("owl eyes", o, yaw, u + s * .15 * S, v + 1.13 * S, .17 * S, .12 * S, .12 * S, .05 * S, 8)
        b("owl tufts", o, yaw, u + s * .27 * S, v + 1.36 * S, .05 * S, .07 * S, .11 * S, .06 * S, 6)
        b("owl wings", o, yaw, u + s * .26 * S, v + .55 * S, .07 * S, .12 * S, .42 * S, .1 * S, 8)
    b("owl beak", o, yaw, u, v + 1.02 * S, .2 * S, .04 * S, .07 * S, .05 * S, 6)
    st.path(o, yaw, [(u - .45 * S, v + .02 * S), (u + .45 * S, v + .02 * S)])                     # the perch


def gorgon(fg, st, o, yaw, u, v, S=1.0, seed=1):
    """A GORGON MASK in relief, centred (u, v) on the face, S its size (1: the face .8 m high): the face, cheeks, brows,
    staring eyes, nose and open mouth, and the snakes of her hair writhing out all round (on Strokes st)"""
    R = random.Random(seed)
    b = fg.blob
    b("gorgon face", o, yaw, u, v, 0, .3 * S, .4 * S, .17 * S, 10)
    for s in (-1, 1):
        b("gorgon eyes", o, yaw, u + s * .11 * S, v + .08 * S, .13 * S, .065 * S, .045 * S, .04 * S, 6)
        b("gorgon cheeks", o, yaw, u + s * .14 * S, v - .1 * S, .09 * S, .08 * S, .07 * S, .06 * S, 6)
    b("gorgon nose", o, yaw, u, v - .02 * S, .15 * S, .035 * S, .09 * S, .05 * S, 6)
    b("gorgon mouth", o, yaw, u, v - .22 * S, .12 * S, .08 * S, .035 * S, .04 * S, 6)
    for s in (-1, 1):
        b("gorgon brows", o, yaw, u + s * .12 * S, v + .17 * S, .12 * S, .1 * S, .03 * S, .04 * S, 6)
    for k in range(11):                                                   # the snakes, from the brow and temples round
        a0 = math.radians(-35 + 250 * k / 10)
        r0 = .36 * S; L = R.uniform(.35, .55) * S; ph = R.uniform(0, math.pi)
        pts = []
        for j in range(6):
            t = j / 5; r = r0 + L * t
            wob = math.sin(ph + t * 3 * math.pi) * .07 * S * t
            pts.append((u + r * math.cos(a0) * .95 - wob * math.sin(a0), v + .05 * S + r * math.sin(a0) * 1.05 + wob * math.cos(a0)))
        st.path(o, yaw, pts)


# ---- the openwork laurel dome ---------------------------------------------------------------------------------------
def leaf_dome(add, prefix, c, R, y_cut, leaves=2500, berries=311, meridians=24, rings=8, seed=7, L=.46, W=.2, T=.02,
              about=None):
    """THE OPENWORK LAUREL DOME: a sphere R about c = (x, y, z), cut at y_cut. Its iron frame (`<prefix> frame`):
    `meridians` ribs from the cut to near the crown, `rings` hoops between, the ring at the cut (on what carries it).
    The leaves (`<prefix> leaves`, `<prefix> leaves upright`): `leaves` thin flat bars L x W x T strewn over the sphere
    above the cut on Fibonacci points, jittered 10 cm in and 3 cm out (the leafage is a shell, not a skin), each in the
    sphere's tangent plane along a hoop or a rib, a little askew (the near-horizontal ones as bars W wide across, T deep; the steep
    ones the other way about -- a bar's section turns with its direction). The berries (`<prefix> berries`) small
    cubes among them. Returns (names, top of the leafage)."""
    X, Y, Z = c
    rng = random.Random(seed)
    s_cut = (y_cut - Y) / R                                               # sin of the latitude at the cut
    names = []
    # the frame
    paths = []
    ph0 = math.asin(max(-1.0, min(1.0, s_cut)))
    for k in range(meridians):
        a = 2 * math.pi * (k + .5) / meridians
        pts = []
        for j in range(13):
            ph = ph0 + (math.radians(82) - ph0) * j / 12
            rr = R - .1
            pts.append([r4(X + rr * math.cos(ph) * math.sin(a)), r4(Y + rr * math.sin(ph)), r4(Z + rr * math.cos(ph) * math.cos(a))])
        paths.append(pts)
    for i in range(rings + 1):
        ph = ph0 + (math.radians(82) - ph0) * i / rings
        rr = (R - .1) * math.cos(ph); n = max(12, int(2 * math.pi * rr / .7))
        y = r4(Y + (R - .1) * math.sin(ph)) if i else r4(y_cut + .035)
        rr = rr if i else (R - .1) * math.cos(ph0)
        paths.append([[r4(X + rr * math.sin(2 * math.pi * q / n)), y, r4(Z + rr * math.cos(2 * math.pi * q / n))] for q in range(n + 1)])
    d = {"type": "bars", "w": .07, "h": .07, "caps": False, "paths": paths}
    if about: d["_about"] = about
    names.append(add(prefix + " frame", d))
    # the leaves
    frac = (1 - (s_cut + .04)) / 2                                         # the sphere's share above the cut
    N = int(leaves / frac)
    flat, steep, pts = [], [], []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(N):
        sy = 1 - 2 * (i + .5) / N
        if sy < s_cut + .04: continue
        r = math.sqrt(1 - sy * sy); a = ga * i
        nrm = (r * math.sin(a), sy, r * math.cos(a))
        rr = R + rng.uniform(-.1, .03)
        p = (X + rr * nrm[0], Y + rr * nrm[1], Z + rr * nrm[2])
        pts.append((p, nrm))
    for p, nrm in pts:
        # a tangent frame: e1 along the latitude, e2 up the meridian
        hz = math.hypot(nrm[0], nrm[2])
        e1 = (nrm[2] / hz, 0.0, -nrm[0] / hz) if hz > 1e-6 else (1.0, 0.0, 0.0)
        e2 = (nrm[1] * e1[2] - nrm[2] * e1[1], nrm[2] * e1[0] - nrm[0] * e1[2], nrm[0] * e1[1] - nrm[1] * e1[0])
        th = (0.0 if rng.random() < .5 else math.pi / 2) + rng.choice((-1, 1)) * rng.uniform(.21, .26)   # (along a hoop or a rib, a little askew: 12-15 degrees, so no leaf is within 11.5 of upright, where a bar's section turns arbitrarily)
        t = [math.cos(th) * e1[q] + math.sin(th) * e2[q] for q in range(3)]
        a = [r4(p[q] - t[q] * L / 2) for q in range(3)]; bpt = [r4(p[q] + t[q] * L / 2) for q in range(3)]
        (steep if abs(t[1]) > .7 else flat).append(a + bpt)
    names.append(add(prefix + " leaves", {"type": "bars", "w": T, "h": W, "caps": False, "lines": flat,
                                          "_about": f"the gilded laurel leaves: {len(flat) + len(steep)} thin flat leaves on the frame, laid along the ribs and hoops, each a little askew"}))
    names.append(add(prefix + " leaves upright", {"type": "bars", "w": W, "h": T, "caps": False, "lines": steep}))
    # the berries: little cubes at a share of the leaves' places, a little proud of them
    bl = []
    for p, nrm in rng.sample(pts, min(berries, len(pts))):
        q = [p[k] + nrm[k] * .055 for k in range(3)]
        bl.append([r4(q[0]), r4(q[1] - .04), r4(q[2]), r4(q[0]), r4(q[1] + .04), r4(q[2])])
    names.append(add(prefix + " berries", {"type": "bars", "w": .09, "h": .09, "caps": False, "lines": bl, "_about": f"the {len(bl)} gilded berries among the leaves"}))
    return names, Y + R + .04


# ---- Oerley's plant bowls on turtles --------------------------------------------------------------------------------
def turtle_bowl(add, prefix, places, y, R=.75, about=None):
    """PLANT BOWLS ON TURTLES (Robert Oerley's, either side of the Secession's steps): a wide shallow bowl R in radius on
    three bronze turtles (shell, head, flippers) standing on y, a clipped laurel bush in it. `places` [(x, z), ...]"""
    TH = .34                                                               # the turtles' shells' top: the bowl's foot
    turtles, heads, legs = [], [], []
    for (x, z) in places:
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 6
            tx, tz = x + R * .38 * math.sin(a), z + R * .38 * math.cos(a)
            yaw = a                                                        # (each turtle faces out)
            turtles.append([r4(tx), r4(y), r4(tz), r4(yaw)])
            heads.append([r4(tx + .36 * math.sin(a)), r4(y + .14), r4(tz + .36 * math.cos(a)), r4(yaw)])
            for s in (-1, 1):
                for f in (-1, 1):
                    lx, lz = s * .2, f * .17
                    c_, s_ = math.cos(yaw), math.sin(yaw)
                    legs.append([r4(tx + lx * c_ + lz * s_), r4(y + .04), r4(tz - lx * s_ + lz * c_), r4(yaw)])
    names = []
    names.append(add(prefix + " turtles", {"type": "loft", "axis": "z", "sides": 10, "smooth": 1, "half": True, "at": turtles, "sections": [
        {"s": -.3, "a": .08, "b": .06}, {"s": -.18, "a": .22, "b": TH * .8}, {"s": .05, "a": .26, "b": TH}, {"s": .22, "a": .2, "b": TH * .75}, {"s": .3, "a": .08, "b": .08}]},
        about=about or "the bronze turtles carrying the plant bowls"))
    names.append(add(prefix + " turtle heads", {"type": "loft", "axis": "z", "sides": 6, "smooth": 1, "at": heads, "sections": [
        {"s": -.12, "a": .05, "b": .05}, {"s": 0, "a": .065, "b": .06}, {"s": .09, "a": .055, "b": .05}, {"s": .14, "a": .02, "b": .02}]}))
    names.append(add(prefix + " turtle flippers", {"type": "loft", "axis": "y", "sides": 6, "smooth": 1, "at": legs, "sections": [
        {"s": 0, "a": .07, "b": .05}, {"s": .1, "a": .05, "b": .04}]}))
    yb = y + TH - .03                                                      # (the bowl's foot set into the shells)
    names.append(add(prefix + " bowls", {"type": "loft", "axis": "y", "sides": 24, "smooth": 2, "at": [[r4(x), r4(yb), r4(z), 0] for x, z in places], "sections": [
        {"s": 0, "a": R * .3, "b": R * .3}, {"s": .08, "a": R * .38, "b": R * .38}, {"s": .25, "a": R * .8, "b": R * .8}, {"s": .45, "a": R, "b": R},
        {"s": .52, "a": R * 1.02, "b": R * 1.02}, {"s": .56, "a": R * .9, "b": R * .9}]},
        about="the bowls: wide and shallow, their outsides in mosaic"))
    names.append(add(prefix + " bushes", {"type": "loft", "axis": "y", "sides": 12, "smooth": 2, "at": [[r4(x), r4(yb + .45), r4(z), 0] for x, z in places], "sections": [
        {"s": 0, "a": R * .7, "b": R * .7}, {"s": .35, "a": R * .9, "b": R * .9}, {"s": .9, "a": R * .7, "b": R * .7}, {"s": 1.25, "a": R * .15, "b": R * .15}]},
        about="the clipped laurel bushes in them"))
    return names


def ring_path(u, v, r, n=12):
    """a circle (a wreath, a lyre's frame) as a closed list of (u, v)"""
    return [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]


def wreath_bearer(fg, st, o, yaw, u, v, S=1.0, lean=0.0):
    """MOSER'S WREATH-BEARER in relief, her feet at (u, v): a long gown flaring to the hem, the head with its bound-up
    hair, both arms raised holding a WREATH (a ring on Strokes st) to her side, a little before the next figure; `lean`
    tilts her into the dance (the gown's top moved along u)"""
    b = fg.blob
    b("bearer gown", o, yaw, u + lean * .3, v + .55 * S, 0, .26 * S, .55 * S, .1 * S, 8)
    b("bearer bodice", o, yaw, u + lean * .6, v + 1.2 * S, .02 * S, .15 * S, .26 * S, .09 * S, 8)
    b("bearer head", o, yaw, u + lean * .8, v + 1.58 * S, .03 * S, .1 * S, .12 * S, .08 * S, 8)
    b("bearer hair", o, yaw, u + lean * .8 - .05 * S, v + 1.66 * S, 0, .13 * S, .1 * S, .07 * S, 6)
    st.path(o, yaw, [(u + lean * .6 + .1 * S, v + 1.35 * S), (u + .35 * S, v + 1.6 * S), (u + .5 * S, v + 1.55 * S)])
    st.path(o, yaw, ring_path(u + .62 * S, v + 1.5 * S, .2 * S, 10))


def frieze_figure(fg, st, o, yaw, u, v, kind, S=1.0):
    """the BEETHOVEN FRIEZE's figures in relief at (u, v) on its band (v the band's foot), drawn as Klimt's silhouettes
    read across the room: kind "genius" (a floating figure, long and level, arms forward), "knight" (the knight in golden
    armour, sword upright), "suppliant" (the kneeling weak humanity), "typhoeus" (the giant ape with its blue wings),
    "gorgon" (the three daughters of Typhoeus, standing, their dark hair loose), "poetry" (the woman with the lyre),
    "choir" (one of the choir of angels, standing), "kiss" (the embracing couple, golden)"""
    b = fg.blob
    if kind == "genius":
        b("frieze genii", o, yaw, u, v + 1.65 * S, 0, .62 * S, .1 * S, .07 * S, 6)
        b("frieze genii heads", o, yaw, u + .66 * S, v + 1.7 * S, .02 * S, .08 * S, .08 * S, .06 * S, 6)
    elif kind == "knight":
        b("frieze gold figures", o, yaw, u, v + .9 * S, 0, .26 * S, .75 * S, .1 * S, 8)
        b("frieze gold figures", o, yaw, u, v + 1.78 * S, .02 * S, .13 * S, .15 * S, .09 * S, 8)
        st.path(o, yaw, [(u + .3 * S, v + .2 * S), (u + .3 * S, v + 1.7 * S)])
    elif kind == "suppliant":
        b("frieze pale figures", o, yaw, u, v + .4 * S, 0, .22 * S, .4 * S, .08 * S, 8)
        b("frieze pale figures", o, yaw, u + .08 * S, v + .9 * S, .02 * S, .09 * S, .1 * S, .07 * S, 6)
    elif kind == "typhoeus":
        b("frieze typhoeus", o, yaw, u, v + .95 * S, 0, .75 * S, .85 * S, .14 * S, 10)
        b("frieze typhoeus", o, yaw, u + .1 * S, v + 1.75 * S, .04 * S, .28 * S, .25 * S, .12 * S, 8)
        for s in (-1, 1):
            b("frieze wings", o, yaw, u + s * 1.35 * S, v + 1.2 * S, 0, .85 * S, .4 * S, .07 * S, 8)
    elif kind == "gorgon":
        b("frieze pale figures", o, yaw, u, v + .8 * S, 0, .17 * S, .75 * S, .08 * S, 8)
        b("frieze hair", o, yaw, u, v + 1.6 * S, .02 * S, .2 * S, .3 * S, .08 * S, 8)
    elif kind == "poetry":
        b("frieze pale figures", o, yaw, u, v + .85 * S, 0, .2 * S, .8 * S, .08 * S, 8)
        b("frieze pale figures", o, yaw, u, v + 1.74 * S, .02 * S, .1 * S, .12 * S, .07 * S, 6)
        st.path(o, yaw, ring_path(u + .32 * S, v + 1.15 * S, .22 * S, 10))
    elif kind == "choir":
        b("frieze pale figures", o, yaw, u, v + .7 * S, 0, .14 * S, .62 * S, .07 * S, 6)
        b("frieze pale figures", o, yaw, u, v + 1.4 * S, .02 * S, .08 * S, .1 * S, .06 * S, 6)
    elif kind == "kiss":
        b("frieze gold figures", o, yaw, u, v + 1.0 * S, 0, .42 * S, .95 * S, .1 * S, 10)
        b("frieze gold figures", o, yaw, u - .05 * S, v + 1.85 * S, .03 * S, .12 * S, .13 * S, .08 * S, 8)
        b("frieze pale figures", o, yaw, u + .14 * S, v + 1.78 * S, .05 * S, .09 * S, .1 * S, .06 * S, 6)
