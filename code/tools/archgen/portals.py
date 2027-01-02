"""portals.py -- THE PARTS OF A GATE'S FRONT (2027-01-01), set before a gate's arch and each with its own numbers: piers, columns, rustication, voussoirs, entablatures,
gables, tablets, arms, masks, scrolls. star_gates.py puts a fort's own front together from them.

    g = Portal(K, "gate front", c, n, y, stone=palette, tablet=palette, ...)      # c: the arch's middle on the wall's face, n: the way out, y: the threshold; a stuff for each role
    g.pier(2.4, .9, 0, 5.2, .5, course=.5).arch(.6, .3).entablature(-3, 3, 5.2, .9, .6).gable(-3.2, 3.2, 6.1, 1.4, .5); g.done("what it is")
x along the wall, y up from the threshold, z out of the wall; `both` sides at once where a part says so. (a library)"""
import math
from castlekit import PI
from garden import ears
from geom import area2
from lettering import raised
from meshkit import Mesh

# outlines, one metre high, facing +x
LION = [(-.18, 0), (-.01, 0), (.01, .07), (-.08, .13), (-.01, .28), (.1, .2), (.1, .07), (.3, .06), (.31, .13), (.2, .17), (.2, .33), (.09, .45), (.15, .54), (.33, .46), (.43, .52), (.39, .6), (.24, .62), (.21, .69), (.36, .71), (.42, .8), (.31, .86), (.23, .96), (.08, 1), (-.06, .96), (-.15, .82), (-.15, .64), (-.21, .44), (-.29, .37), (-.39, .48), (-.37, .64), (-.45, .76), (-.53, .7), (-.47, .62), (-.48, .46), (-.39, .32), (-.28, .25), (-.24, .12)]
WALKING = [(-.62, 0), (-.44, 0), (-.42, .07), (-.5, .14), (-.36, .36), (-.1, .32), (.18, .34), (.22, .08), (.2, 0), (.4, 0), (.42, .08), (.38, .36), (.5, .2), (.64, .2), (.66, .28), (.56, .34), (.5, .52), (.62, .6), (.74, .66), (.76, .76), (.66, .84), (.56, .96), (.38, 1), (.22, .9), (.12, .7), (-.2, .66), (-.5, .68), (-.66, .78), (-.7, .96), (-.8, .98), (-.82, .88), (-.76, .68), (-.64, .56), (-.64, .34), (-.68, .14)]
EAGLE = [(-.07, .12), (-.2, .0), (-.06, .04), (0, -.02), (.06, .04), (.2, 0), (.07, .12), (.12, .3), (.24, .14), (.27, .34), (.36, .22), (.38, .44), (.48, .36), (.46, .62), (.5, .86), (.36, .94), (.24, .78), (.12, .7), (.08, .78), (.17, .86), (.08, .96), (-.04, 1), (-.1, .9), (-.07, .72), (-.24, .78), (-.36, .94), (-.5, .86), (-.46, .62), (-.48, .36), (-.38, .44), (-.36, .22), (-.27, .34), (-.24, .14), (-.12, .3)]
TWO_HEADED = EAGLE[:16] + [(.12, .72), (.1, .82), (.2, .88), (.1, .97), (.02, .9), (0, .78), (-.02, .9), (-.1, .97), (-.2, .88), (-.1, .82), (-.12, .72)] + EAGLE[25:]
CASTLE = [(-.32, 0), (-.08, 0), (-.08, .24), (.08, .24), (.08, 0), (.32, 0), (.32, .62), (.38, .62), (.38, .82), (.24, .82), (.24, .7), (.1, .7), (.1, 1), (-.1, 1), (-.1, .7), (-.24, .7), (-.24, .82), (-.38, .82), (-.38, .62), (-.32, .62)]
CROSS = [(-.14, 0), (.14, 0), (.14, .36), (.5, .36), (.5, .64), (.14, .64), (.14, 1), (-.14, 1), (-.14, .64), (-.5, .64), (-.5, .36), (-.14, .36)]
SHIELD = [(-.42, 1), (.42, 1), (.42, .42), (.3, .18), (0, 0), (-.3, .18), (-.42, .42)]
OVAL = [(.42 * math.sin(k * PI / 9), .5 + .5 * math.cos(k * PI / 9)) for k in range(18)]
DISC = [(.5 * math.sin(k * PI / 8), .5 + .5 * math.cos(k * PI / 8)) for k in range(16)]

TOPS = {"ball": [(.1, 0), (.12, .08), *[(.34 * math.sin(a), .42 - .34 * math.cos(a)) for a in [PI * i / 8 for i in range(1, 8)]]], "urn": [(.16, 0), (.08, .1), (.1, .16), (.3, .42), (.32, .55), (.2, .66), (.22, .72), (.06, .84), (.04, .95)],
        "obelisk": [(.2, 0), (.2, .05), (.16, .08), (.09, 1.25), (.02, 1.4)], "flame": [(.12, 0), (.3, .18), (.34, .36), (.24, .54), (.16, .6), (.22, .74), (.14, .9), (.02, 1.1)]}      # what stands on a cornice: (radius, height)
PLAIN = {"ink": ("#7d7464", "#6c6455"), "shadow": ("#57503f", "#484232"), "letters": ("#3a342c", "#2d2822")}


class Portal:
    def __init__(s, K, name, c, n, y, w=3.1, h=4.0, foot=0.0, **stuff):
        """`w`, `h`: the arch; `foot`: metres its piers go down under the threshold; `stuff`: what a role is made of: a palette (fine ashlar) or a finish rule's own words"""
        s.K, s.name, s.at, s.w, s.h, s.foot, s.stuff, s.M, s.words = K, name, [K.spot(c, y, n)], w, h, foot, stuff, {}, []
    def of(s, role): return s.M.setdefault(role, Mesh())
    def block(s, x, w, y0, y1, d, z=0.0, role="stone", tw=1.0):
        s.of(role).box(x, z + d / 2, w, d, y0, y1, tw); return s
    def sides(s, x, *a, **k): [s.block(i * x, *a, **k) for i in (-1, 1)]; return s
    def relief(s, P, x, y, k, z0, z1, role="stone", flip=False, wide=1.0):
        """an outline standing out of the wall, its foot at (x, y), `k` high"""
        P = [(x + u * k * wide * (-1 if flip else 1), y + v * k) for u, v in P]; P = P if area2(P) > 0 else P[::-1]; n = len(P)
        s.of(role).put([(u, v, z) for z in (z0, z1) for u, v in P], [q for t in ears(P) for q in (tuple(i + n for i in t), t[::-1])] + [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, j + n), (i, j + n, i + n))]); return s
    def strip(s, A, B, z0, z1, role="stone"):
        """the band between two lines of as many points"""
        s.of(role).rings([[(*a, z0), (*b, z0), (*b, z1), (*a, z1)] for a, b in zip(A, B)]); return s

    # ---- what carries
    def pier(s, x, w, y0, y1, d, course=0.0, cap=.3, base=.35, role="stone"):
        """a pilaster on both sides, smooth or in blocks `course` high with open joints; down to the gate's foot when it starts at the threshold"""
        for i in (-1, 1):
            X = i * x
            if base: s.block(X, w + .16, y0 - s.foot if y0 == 0 else y0, y0 + base, d + .08, 0, role)
            n = max(1, round((y1 - y0 - base - cap) / course)) if course else 1; q = (y1 - y0 - base - cap) / n
            for k in range(n): s.block(X + i * (.04 if course and k % 2 else 0), w - (.08 if course and k % 2 else 0), y0 + base + q * k + (.02 if course else 0), y0 + base + q * (k + 1) - (.02 if course else 0), d - (.05 if course and k % 2 else 0), 0, role)
            if course: s.block(X, w - .12, y0 + base, y1 - cap, d - .1, 0, role)
            if cap: s.block(X, w + .06, y1 - cap, y1 - cap * .55, d + .05, 0, role).block(X, w + .2, y1 - cap * .55, y1, d + .12, 0, role)
        return s
    def column(s, x, y0, y1, r, z, bands=0, ped=0.0, role="stone"):
        """a Tuscan column on both sides, its middle `z` before the wall, on a pedestal `ped` high, with `bands` of rough blocks round it"""
        for i in (-1, 1):
            X = i * x; M = s.of(role); b = y0 + ped; low = y0 - s.foot if y0 == 0 else y0; s.block(X, r * 3, low, y0 + .3, z + r * 1.5, 0, role)
            if ped: s.block(X, r * 2.7, y0 + .3, b - .2, z + r * 1.35, 0, role).block(X, r * 3, b - .2, b, z + r * 1.5, 0, role)
            H = y1 - b; M.box(X, z, r * 2.7, r * 2.7, b, b + r * .5); M.box(X, z, r * 2.6, r * 2.6, y1 - r * .45, y1)
            M.lathe([(r * 1.3, b + r * .5), (r * 1.3, b + r * .8), (r, b + r)] + [(r * (1 - .14 * t * t), b + r + (H - 2 * r) * t) for t in (.4, .7, 1)] + [(r, y1 - r), (r * .9, y1 - r * .9), (r * 1.2, y1 - r * .45)], 14, X, z)
            for k in range(bands): q = b + r + (H - 2 * r) * (k + .5) / bands; M.lathe([(r * 1.16, q - H / bands * .26), (r * 1.2, q - H / bands * .2), (r * 1.2, q + H / bands * .2), (r * 1.16, q + H / bands * .26)], 14, X, z)
        return s
    def courses(s, x0, x1, y0, y1, d, step=.5, role="stone", down=True):
        """a wall's field of cushioned stones on both sides, x0 .. x1 from the middle"""
        n = max(1, round((y1 - y0) / step)); q = (y1 - y0) / n; m = max(1, round((x1 - x0) / (step * 2)))
        if down and s.foot: s.sides((x0 + x1) / 2, x1 - x0, y0 - s.foot, y0, d, role=role)
        for k in range(n):
            E = sorted({x0, x1, *[x0 + (x1 - x0) * (j + (.5 if k % 2 else 0)) / m for j in range(1 - k % 2, m)]})
            for a, b in zip(E, E[1:]): s.sides((a + b) / 2, b - a - .03, y0 + q * k + .015, y0 + q * (k + 1) - .015, d, role=role)
        return s.sides((x0 + x1) / 2, x1 - x0, y0, y1, d - .05, role=role)
    def arch(s, ring=.55, d=.3, n=11, key=.2, top=None, wide=None, jambs=True, role="stone", y=0.0, w=None, h=None):
        """the arch's stones, the keystone `key` further out; run out to a level `top` and to `wide` from the middle where these are given, as rusticated arches are"""
        w, h = w or s.w, h or s.h; r = w / 2; v = y + h - r; M = s.of(role)
        far = lambda t: min(1e9 if top is None else (top - v) / max(math.sin(t), 1e-6), 1e9 if wide is None else wide / max(abs(math.cos(t)), 1e-6)) if top or wide else r + ring
        for j in range(n):
            t0, t1 = PI * (j + .03) / n, PI * (j + .97) / n; z = d + (key if j == n // 2 else .04 * (j % 2)); e = [(far(t0), t0)]; c = math.atan2(top - v, wide) if top and wide else None
            for a in ((c, PI - c) if c else ()):
                if t0 < a < t1: e.append((far(a), a))
            e.append((far(t1), t1)); P = [(r - .03, t0)] + sorted(e, key=lambda p: p[1]) + [(r - .03, t1)]; M.rings([[(math.cos(t) * q, v + math.sin(t) * q, u) for q, t in P] for u in (0, z)])
        if jambs:
            k = max(2, round((h - r) / .55)); q = (h - r) / k; W = (wide or r + ring) - r + .03
            for j in range(k): b = W - (.12 if j % 2 and not wide else 0); s.sides(r - .03 + b / 2, b, y + q * j + .015 - (s.foot if not j and not y else 0), y + q * (j + 1) - .015, d + .04 * (j % 2), role=role)
        return s

    # ---- what it carries
    def entablature(s, x0, x1, y, h, d, triglyphs=0, role="stone", breaks=()):
        """architrave, frieze and cornice; the frieze with `triglyphs`, the whole coming forward over the columns at `breaks` (x, width)"""
        for a, b, e in [(x0, x1, 0)] + [(i * x - w / 2, i * x + w / 2, .14) for x, w in breaks for i in (-1, 1)]:
            X, W = (a + b) / 2, b - a; s.block(X, W, y, y + h * .28, d + e, 0, role).block(X, W - .1, y + h * .28, y + h * .68, d - .05 + e, 0, role).block(X, W + .2, y + h * .68, y + h * .82, d + .12 + e, 0, role).block(X, W + .5, y + h * .82, y + h, d + .28 + e, 0, role)
        for k in range(triglyphs):
            X = x0 + (x1 - x0) * (k + .5) / triglyphs; [s.block(X + u * h * .13, h * .08, y + h * .3, y + h * .68, .05, d - .06, role) for u in (-1, 0, 1)]
        return s
    def gable(s, x0, x1, y, rise, d, arc=False, gap=0.0, field="stone", role="stone", t=.24):
        """a pediment, pointed or (`arc`) a segment, its middle left open `gap` wide; `field`: its back wall's role, None for none"""
        m, r = (x0 + x1) / 2, (x1 - x0) / 2; f = (lambda x: y + rise * (1 - abs(x - m) / r)) if not arc else (lambda x, R=(r * r + rise * rise) / (2 * rise): y + math.sqrt(max(0, R * R - (x - m) ** 2)) - (R - rise))
        for a, b in (((x0, m - gap / 2), (m + gap / 2, x1)) if gap else ((x0, x1),)):
            X = [a + (b - a) * k / 12 for k in range(13)] if arc else [a, *([m] if a < m < b else []), b]; s.strip([(x, f(x)) for x in X], [(x, f(x) + t * .55) for x in X], 0, d + .1, role).strip([(x, f(x) + t * .5) for x in X], [(x, f(x) + t) for x in X], 0, d + .28, role)
            if field: s.strip([(x, y - .02) for x in X], [(x, f(x) + .03) for x in X], 0, d * .55, field)
        return s
    def tablet(s, x, y, w, h, z, lines=(), rows=0, role="tablet", frame=.14, size=.2, edge="stone"):
        """an inscription's slab in its frame, its foot at y: `lines` to read, or `rows` of strokes where the words are not known or too small"""
        s.block(x, w, y, y + h, .06, z, role); M = s.of(edge)
        for X, W, a, b in ((x, w + 2 * frame, y - frame, y), (x, w + 2 * frame, y + h, y + h + frame), (x - w / 2 - frame / 2, frame, y, y + h), (x + w / 2 + frame / 2, frame, y, y + h)): s.block(X, W, a, b, .13, z, edge)
        q = h / (len(lines) + .6) if lines else 0
        for k, l in enumerate(lines): s.words.append(raised(l, min(size, q * .62), y + h - q * (k + 1) + q * .1, z + .065, depth=.03, x=x, stroke=min(size, q * .62) * .14))
        for k in range(rows):
            v = y + h * (rows - k - .2) / (rows + .4); u = x - w / 2 + .1
            while u < x + w / 2 - .22: a = .1 + .17 * ((k * 7 + len(s.words) + int(u * 91)) % 5) / 4; s.block(u + a / 2, a, v - h / rows * .22, v, .012, z + .06, "ink"); u += a + .07
        return s
    def letters(s, text, h, y, z, width=None, x=0.0): s.words.append(raised(text, h, y, z, width, x, depth=.05)); return s
    def scroll(s, x, y, r, z, d, side=1, turns=1.4, role="stone"):
        """a volute, its eye at (x, y), unrolling down and out to `side`"""
        n = round(16 * turns); R = lambda k: r * (.22 + .78 * k / n); P = [(R(k), -PI / 2 + PI / 8 * (k - n)) for k in range(n + 1)]; w = r * .2
        s.strip([(x + side * math.cos(a) * q, y + math.sin(a) * q) for q, a in P], [(x + side * math.cos(a) * (q - w), y + math.sin(a) * (q - w)) for q, a in P], z, z + d, role); s.relief(DISC, x, y - r * .2, r * .4, z, z + d * 1.15, role); return s
    def top(s, kind, x, y, k, z, role="stone"):
        """what stands on a cornice: a ball, an urn, an obelisk, a grenade with its flame, on a small block"""
        M = s.of(role); M.box(x, z, k * .5, k * .5, y, y + k * .2); M.lathe([(r * k, y + k * (.2 + v)) for r, v in TOPS[kind]], 4 if kind == "obelisk" else 12, x, z); return s
    def mask(s, x, y, k, z, role="stone"):
        """a lion's head, a ring of mane round brow, muzzle and open jaws"""
        mane = [(.5 * math.sin(a) * (1 if i % 2 else .84), .5 + .5 * math.cos(a) * (1 if i % 2 else .84)) for i, a in enumerate(PI * j / 10 for j in range(20))]; s.relief(mane, x, y, k, z, z + k * .16, role); M = s.of(role)
        M.rings([[(x + u * k, y + v * k, z + w * k) for u, v in ((-a, b), (a, b), (a * 1.15, c), (-a * 1.15, c))] for w, a, b, c in ((.1, .24, .14, .82), (.34, .2, .2, .78), (.42, .13, .32, .6), (.58, .1, .36, .53))])
        for i in (-1, 1): s.block(x + i * .15 * k, .09 * k, y + .6 * k, y + .67 * k, .05 * k, z + .36 * k, "shadow"); M.box(x + i * .29 * k, z + .2 * k, .13 * k, .1 * k, y + .76 * k, y + .92 * k)
        s.block(x, .2 * k, y + .2 * k, y + .31 * k, .14 * k, z + .3 * k, "shadow"); M.box(x, z + .3 * k, .24 * k, .34 * k, y + .1 * k, y + .2 * k); return s
    def arms(s, x, y, k, z, charges=(), shape=SHIELD, crown=True, beasts=None, role="arms", wreath=True, apart=.95):
        """a coat of arms `k` high, its foot at y: `charges` (outline, x, y, size in the shield's own measure), a crown over it, scrolls round it, `beasts` (outline, size) holding it"""
        if wreath: s.relief([(u * 1.24, .5 + (v - .5) * 1.16) for u, v in shape], x, y, k, z, z + .1, role); [s.scroll(x + i * k * .5, y + k * v, k * .16, z, .17, i, role=role) for i in (-1, 1) for v in (.12, .92)]
        s.relief(shape, x, y, k, z, z + .18, role)
        for P, u, v, q in charges: s.relief(P, x + u * k, y + v * k, q * k, z + .17, z + .24, role + " charges")
        if crown:
            q = k * .34; v = y + k * 1.06; s.block(x, q * 1.5, v, v + q * .24, .24, z, role); s.relief([(-.75, 0), (.75, 0), (.95, .6), (.52, .34), (.3, .72), (0, .4), (-.3, .72), (-.52, .34), (-.95, .6)], x, v + q * .2, q, z + .04, z + .2, role); s.of(role).lathe([(.02, v + q * .8), (q * .16, v + q * .92), (.02, v + q * 1.08)], 8, x, z + .12)
        for i in (-1, 1) if beasts else (): s.relief(beasts[0], x + i * k * apart, y - .02, k * beasts[1], z, z + .2, role, flip=i > 0).relief([(u * .5 + .09, .56 + (v - .5) * .8) for u, v in DISC], x + i * k * apart, y + k * beasts[1] * .2, k * beasts[1] * .52, z + .18, z + .27, role, flip=i > 0)
        return s
    def niche(s, x, y, w, h, z, role="stone"):
        """a round-headed niche on both sides: its frame, its depth in shadow"""
        for i in (-1, 1):
            P = lambda q: [(i * x - q, y)] + [(i * x - q * math.cos(t), y + h - w / 2 + q * math.sin(t)) for t in [PI * j / 8 for j in range(9)]] + [(i * x + q, y)]; s.strip(P(w / 2), P(w / 2 + .16), z, z + .12, role).block(i * x, w + .5, y - .18, y, .2, z, role); Q = P(w / 2); s.strip([(u, y) for u, _ in Q], Q, z, z + .015, "shadow")
        return s
    def done(s, about=None):
        """the parts of the front on the building, one for each stuff"""
        def put(name, part, role, about=None):
            v = s.stuff.get(role) or s.stuff.get(role.replace(" charges", "")) or role in PLAIN and dict(zip(("color", "accent"), PLAIN[role]), pat="plain"); s.K.add(name, {**part, "at": s.at}, about, "dressed")
            if v: s.K.looks.append({"parts": [name], **(v if isinstance(v, dict) else {"pattern": "stone/ashlar fine", "palette": v})})
        for role, M in s.M.items(): put(s.name if role == "stone" else f"{s.name} {role}", M.part(), role, about if role == "stone" else None)
        for k, w in enumerate(s.words): put(f"{s.name} words" + (f" {k + 1}" if k else ""), w, "letters")
