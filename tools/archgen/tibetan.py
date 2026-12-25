"""TIBETAN BUILDING PARTS, shared (2026-12-22, from potala.py): the vocabulary of the dzong and the Lhasa palaces --
whitewashed or crimson masses whose walls lean in (battered), rows of small windows each in a black TRAPEZOID frame
(wider at the foot) under a little projecting lintel, the dark red-brown PENBU band (bundled tamarisk twigs, the cut
ends outward) round the top storey with gilt mirrors (melong) on it, the parapet over it, the gilt cylindrical victory
banners (gyaltsen) on the corners, and the gilt Chinese-style roofs (gyaphib) set on the top over a shrine's chapel.

    from tibetan import Block, battered, windows, penbu, parapet, gyaltsen, golden_roof
    B = battered(D, "white palace", x0, x1, z0, z1, y0, H, out)   # a battered rect mass (its plan the TOP), a Block
    WIN += B.windows([y, ...], every=4.0, faces="swe")            # window places on its leaning faces
    windows(D, "windows", WIN)                                     # the frames (and lintels) of every window at once
    penbu(D, "white palace penbu", B, h=2.4)                      # band, parapet (and coping) round its top
    golden_roof(D, "gilt roof", [(x, y, z, w, l, tiers), ...])    # the chapels' gilt roofs, each on its little hall

Frame: x east, z south, y up (the asset's). A Block's faces: "s" (+z), "n" (-z), "e" (+x), "w" (-x).
"""
import math

r4 = lambda v: round(v, 4)
Q = math.pi / 2


class Block:
    """a battered rectangular mass: its plan the TOP (x0..x1, z0..z1), standing at y0, H tall, the foot `out` wider each
    side (power 1: a straight talus)"""

    def __init__(self, x0, x1, z0, z1, y0, H, out, power=1.0):
        self.x0, self.x1, self.z0, self.z1, self.y0, self.H, self.out, self.power = x0, x1, z0, z1, y0, H, out, power

    @property
    def top(self):
        return self.y0 + self.H

    def part(self, **kw):
        return {"type": "prism", "plan": {"rect": [r4(self.x1 - self.x0), r4(self.z1 - self.z0)]}, "height": r4(self.H),
                **({"batter": {"out": r4(self.out), **({"power": self.power} if self.power != 1 else {})}} if self.out > 0 else {}),
                "at": [[r4((self.x0 + self.x1) / 2), r4(self.y0), r4((self.z0 + self.z1) / 2), 0]], **kw}

    def off(self, y):
        """how far the face stands out past the top's plan at height y"""
        t = min(1.0, max(0.0, (self.y0 + self.H - y) / self.H))
        return self.out * t ** self.power

    def windows(self, rows, every=4.0, faces="swe", margin=3.0, blank=None, jitter=None, keep=None):
        """window places [x, y, z, yaw] on the faces named (each a row at every height of `rows`, `every` apart, `margin`
        clear of the corners); blank {face: [(a, b), ...]}: stretches along the face (x for s/n, z for e/w) kept blind;
        keep(i, j): whether bay i of row j has its window (a face's rhythm broken: bays left out, pairs -- see `rhythm`)"""
        out = []
        for f in faces:
            a0, a1 = (self.x0, self.x1) if f in "sn" else (self.z0, self.z1)
            L = a1 - a0 - 2 * margin
            if L < 0: continue
            n = max(0, int(L / every))
            for j, y in enumerate(rows):
                o = self.off(y)
                for i in range(n + 1):
                    a = a0 + margin + (L * i / n if n else L / 2)
                    if blank and any(p <= a <= q for p, q in blank.get(f, ())): continue
                    if keep and not keep(i, j): continue
                    if f == "s": out.append([r4(a), r4(y), r4(self.z1 + o), 0.0])
                    elif f == "n": out.append([r4(a), r4(y), r4(self.z0 - o), r4(math.pi)])
                    elif f == "e": out.append([r4(self.x1 + o), r4(y), r4(a), r4(Q)])
                    else: out.append([r4(self.x0 - o), r4(y), r4(a), r4(-Q)])
        return out


def rhythm(seed=0, gap=11, pairs=3):
    """a `keep` for Block.windows: a face's rows not a grid -- now and then a bay left blind (about one in `gap`, shifting
    row to row), and in every `pairs`-th row the windows in pairs (each third bay blind)"""
    def keep(i, j):
        if (i * 7 + j * 3 + seed) % gap == 0: return False
        if pairs and (j + seed) % pairs == 1 and (i + j) % 3 == 2: return False
        return True
    return keep


def battered(D, name, x0, x1, z0, z1, y0, H, out, about=None, **kw):
    """a battered mass as a `prism` part (`out` the foot's spread each side, H tall from y0): returns its Block"""
    B = Block(x0, x1, z0, z1, y0, H, out)
    D.add(name, B.part(**kw), about)
    return B


def windows(D, name, places, w=1.25, h=1.8, flare=.16, depth=.3, sink=.12, lintel=True, about=None):
    """THE WINDOWS: each a black TRAPEZOID frame (`w` wide at its head, `flare` wider each side at its foot, `h` tall) on
    the wall's face at its place [x, y (its sill), z (the face), yaw], `sink` into the wall; over each a small lintel
    standing out (the painted cornice of the window's head). Parts `name` (the frames) and `name` + " lintels" """
    def put(p, d, dy=0.0):
        x, y, z, yaw = p
        nx, nz = (math.sin(yaw), math.cos(yaw))           # the face's outward normal (yaw 0: +z)
        k = d / 2 - sink
        return [r4(x + nx * k), r4(y + dy), r4(z + nz * k), r4(yaw)]
    D.add(name, {"type": "prism", "plan": {"rect": [r4(w), r4(depth)]}, "height": r4(h), "batter": {"out": r4(flare)},
                 "at": [put(p, depth) for p in places]},
          about or "the WINDOWS: small, in rows, each framed in a black trapezoid wider at its foot")
    if lintel:
        D.add(name + " lintels", {"type": "box", "width": r4(w + .5), "length": r4(depth + .25), "height": .28,
                                  "at": [put(p, depth + .25, h) for p in places]},
              "over each window its lintel, a little cornice standing out")


def ring_rects(x0, x1, z0, z1, t, gaps=None):
    """the four sides of a rectangle's rim `t` wide (inside its outline) as rectangles (x0, z0, x1, z1); gaps
    {face: [(a, b)]} leave openings in a side (along x for s/n, z for e/w)"""
    sides = {"n": (x0, z0, x1, z0 + t), "s": (x0, z1 - t, x1, z1), "w": (x0, z0 + t, x0 + t, z1 - t), "e": (x1 - t, z0 + t, x1, z1 - t)}
    out = []
    for f, (a, b, c, d) in sides.items():
        cuts = sorted((gaps or {}).get(f, ()))
        lo, hi = (a, c) if f in "sn" else (b, d)
        segs, cur = [], lo
        for p, q in cuts:
            if p > cur: segs.append((cur, min(p, hi)))
            cur = max(cur, q)
        if cur < hi: segs.append((cur, hi))
        for p, q in segs:
            if q - p < .2: continue
            out.append((p, b, q, d) if f in "sn" else (a, p, c, q))
    return out


def penbu(D, name, B, h=2.2, proud=.22, parapet=.85, t=.7, coping=.22, mirrors="s", every=7.0, gaps=None, about=None, inner=.6):
    """THE PENBU round a Block's top: the dark band `h` tall standing `proud` out of the wall under the roof, carried up
    as the PARAPET `parapet` over the roof (`t` thick, its rim), a thin white coping on it; gilt mirrors (melong) on the
    band along the faces named, `every` apart. The roof inside is the Block's top (walked). gaps: openings in the
    parapet (ring_rects); inner: how far the band's ring reaches into the wall (less: no roof, rock or terrace under a
    neighbour's band read as a room inside it). Parts: name (the band), name + " parapet", " coping", " mirrors" """
    y = B.top; o = B.off(y - h) + proud
    x0, x1, z0, z1 = B.x0 - o, B.x1 + o, B.z0 - o, B.z1 + o
    # (a ring standing out of the wall, not a slab through the mass: a block stood on this one's roof has no false room in it)
    D.slabs(name, ring_rects(x0, x1, z0, z1, proud + inner, None), r4(y - h), h,
            about or "the PENBU: the dark band of tamarisk twigs round the top storey, under the parapet")
    D.slabs(name + " parapet", ring_rects(x0, x1, z0, z1, t, gaps), y, parapet)
    if coping:
        D.slabs(name + " coping", ring_rects(x0 - .06, x1 + .06, z0 - .06, z1 + .06, t + .12, gaps), r4(y + parapet), coping)
    if mirrors:
        pl = []
        for f in mirrors:
            a0, a1 = (x0, x1) if f in "sn" else (z0, z1)
            n = max(1, int((a1 - a0 - 4.0) / every))
            for i in range(n + 1):
                a = a0 + 2.0 + (a1 - a0 - 4.0) * i / n
                ym = y - h / 2 - .45
                if f == "s": pl.append([r4(a), r4(ym), r4(z1 + .04), 0])
                elif f == "n": pl.append([r4(a), r4(ym), r4(z0 - .04), 0])
                elif f == "e": pl.append([r4(x1 + .04), r4(ym), r4(a), r4(Q)])
                else: pl.append([r4(x0 - .04), r4(ym), r4(a), r4(Q)])
        D.add(name + " mirrors", {"type": "box", "width": .9, "length": .16, "height": .9, "at": pl},
              "the gilt mirrors (melong) on the penbu")
    return (x0, x1, z0, z1)


def parapet(D, name, B, h=.9, t=.6, gaps=None, about=None):
    """a plain PARAPET round a Block's roof (no penbu: the lower walls, the terraces), `t` thick, `h` over the roof"""
    D.slabs(name, ring_rects(B.x0 - .1, B.x1 + .1, B.z0 - .1, B.z1 + .1, t, gaps), B.top, h, about)


def gyaltsen(D, name, places, r=.55, h=2.8, about=None):
    """GYALTSEN, the gilt victory banners on a roof's corners: a cylinder on a short post, a knob on top (places
    [x, y, z]: its foot on the roof or the parapet)"""
    D.add(name, {"type": "column", "radius": r4(r), "height": r4(h), "sides": 8, "taper": .82,
                 "at": [[r4(x), r4(y), r4(z), 0] for x, y, z in places]}, about or "the GYALTSEN: gilt victory banners on the roofs' corners")
    D.add(name + " knobs", {"type": "column", "radius": r4(r * .45), "height": r4(r * .9), "sides": 6, "taper": .3,
                            "at": [[r4(x), r4(y + h), r4(z), 0] for x, y, z in places]})


def golden_roof(D, name, roofs, wall=3.2, pitch=30, about=None, sink=0.0, drop=0.0):
    """THE GILT ROOFS (gyaphib) over the chapels: each (x, y, z, w, l, tiers) a little hall `wall` tall on the roof at
    y (crimson walls under a band of brackets), its roof a hipped gable (xieshan) of gilt copper with the eaves turned
    up at the corners, the ridge with a gilt ganjira (the vase-shaped finial) in its middle and a smaller one at either
    end; tiers 2: a lower skirt roof round the hall and a smaller upper hall over it. w across x, l along z.
    Parts: name + " halls", " brackets", " roofs", " skirts", " upper halls", " ridges", " ganjira". sink: the halls' foot
    let into the roof that far; drop: the halls' tops that much under the brackets, the brackets' band deeper by as much
    (a hall's top under its roof's lowest eave: the roof it stands on read as inside it, not a room) """
    halls, brk, roofs1, skirts, uphalls, ridges, fin, fin2 = [], [], {}, {}, [], [], [], []
    for x, y, z, w, l, tiers in roofs:
        hw, hl = w - 2.0, l - 2.0                       # the hall under its eaves' overhang
        halls.append(((x - hw / 2, z - hl / 2, x + hw / 2, z + hl / 2), y - sink))
        yb = y + wall
        brk.append(((x - hw / 2 - .25, z - hl / 2 - .25, x + hw / 2 + .25, z + hl / 2 + .25), yb - drop))
        yr = yb + .5
        if tiers > 1:
            skirts.setdefault((r4(l), r4(w), r4(hl * .62), r4(hw * .62)), []).append([r4(x), r4(yr), r4(z), r4(Q)])
            uw, ul = hw * .62, hl * .62
            ry = yr + (w - uw) / 2 * math.tan(math.radians(22))
            uphalls.append(((x - uw / 2, z - ul / 2, x + uw / 2, z + ul / 2), ry - .6))
            yr = ry + 2.0; w, l = uw + 2.4, ul + 2.4
        roofs1.setdefault((r4(l), r4(w)), []).append([r4(x), r4(yr), r4(z), r4(Q)])     # (turned: the ridge along x, the hall facing south)
        rise = l / 2 * math.tan(math.radians(pitch)) * .82
        ridges.append(((x - w * .28, z - .45, x + w * .28, z + .45), yr + rise - .35))
        fin.append([r4(x), r4(yr + rise + .3), r4(z), 0])
        fin2 += [[r4(x + s * w * .27), r4(yr + rise + .1), r4(z), 0] for s in (-1, 1)]
    def slab_parts(nm, items, h, about=None):
        groups = {}
        for (a, b, c, d), y in items:
            groups.setdefault((r4(c - a), r4(d - b)), []).append([r4((a + c) / 2), r4(y), r4((b + d) / 2), 0])
        for k, ((w_, l_), at) in enumerate(sorted(groups.items())):
            D.add(nm if k == 0 else f"{nm} {k + 1}", {"type": "box", "width": w_, "length": l_, "height": r4(h), "at": at}, about if k == 0 else None)
    slab_parts(name + " halls", halls, wall + sink - drop, about or "the GILT ROOFS of the chapels: each on its little crimson hall")
    slab_parts(name + " brackets", brk, .5 + drop)
    for k, ((w, l, tw, tl), at) in enumerate(sorted(skirts.items())):
        D.add(f"{name} skirts" + (f" {k + 1}" if k else ""), {"type": "roof", "form": "pent", "width": w, "length": l, "top": [tw, tl], "pitch": 22,
                                                               "overhang": 1.0, "lo": .4, "hi": .8, "upturn": .7, "flare": .4, "at": at})
    if uphalls: slab_parts(name + " upper halls", uphalls, 2.6)
    for k, ((w, l), at) in enumerate(sorted(roofs1.items())):
        D.add(f"{name} roofs" + (f" {k + 1}" if k else ""), {"type": "roof", "form": "gablet", "width": w, "length": l, "pitch": pitch, "hipH": .45,
                                                              "overhang": 1.1, "lo": .35, "hi": 1.1, "upturn": .8, "flare": .45, "at": at},
              "their roofs: hipped gables of gilt copper, the eaves turned up at the corners" if k == 0 else None)
    slab_parts(name + " ridges", ridges, .7)
    D.add(name + " ganjira", {"type": "pinnacle", "w": 1.0, "h": .9, "s": 2.6, "sides": 8, "at": fin}, "the ganjira, the gilt vase finial on each ridge")
    D.add(name + " ganjira small", {"type": "column", "radius": .3, "height": 1.3, "sides": 6, "taper": .25, "at": fin2})
