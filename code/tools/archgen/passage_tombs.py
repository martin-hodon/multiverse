# TWO CORBELLED TOMBS UNDER THEIR MOUNDS (2026-12-26):
#   newgrange            Bru na Boinne, Ireland, c. 3200 BC
#   treasury-of-atreus   Mycenae, c. 1300-1250 BC
#     python3 code/tools/archgen/passage_tombs.py [name...]
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, FLAT, rough_stone, lying_stone, wall_at
from meshkit import Mesh
from monument import Site, box, heightfield, lines, add_patterns, R, FR

Q = math.pi / 2


class Skin:
    """quads and triangles gathered as one open skin (each quad's corners as given: outward is up to the caller)"""
    def __init__(self): self.V, self.F = [], []
    def poly(self, *p):
        o = len(self.V) // 3
        for q in p: self.V += [r4(c) for c in q]
        for i in range(1, len(p) - 1): self.F += [o, o + i, o + i + 1]
    def part(self, **kw): return {"type": "mesh", "verts": self.V, "faces": self.F, **kw}


def corbel(rows, cut, n=40, step=True):
    """THE INSIDE OF A CORBELLED VAULT: rows [(y0, y1, radius)] of courses, each ring standing in over the last; `cut(a, y)` true: that
    cell is open (a door). Seen from within. (x, z) at bearing a: r sin a, r cos a"""
    S = Skin(); A = [2 * math.pi * k / n for k in range(n + 1)]; P = lambda r, a, y: (r * math.sin(a), y, r * math.cos(a))
    for i, (y0, y1, r) in enumerate(rows):
        r2 = rows[i + 1][2] if i + 1 < len(rows) else 0
        for a, b in zip(A, A[1:]):
            m = (a + b) / 2
            if not cut(m, (y0 + y1) / 2): S.poly(P(r, b, y0), P(r, a, y0), P(r, a, y1), P(r, b, y1))
            if r2 < r and not (i + 1 < len(rows) and cut(m, (rows[i + 1][0] + rows[i + 1][1]) / 2) and cut(m, (y0 + y1) / 2)):
                S.poly(P(r, b, y1), P(r, a, y1), P(r2, a, y1), P(r2, b, y1)) if r2 else S.poly(P(r, b, y1), P(r, a, y1), P(0, a, y1))
    return S


def spiral(cx, cy, r, turns, sx=1, a0=0.0, fill=1, w=.035):
    """a pecked spiral as short strokes"""
    L = []; n = int(turns * 16)
    for k in range(n):
        t = k / n; a = a0 + sx * turns * 2 * math.pi * t; q = r * (t * .94 + .06); s = q * 2 * math.pi / 16 * 1.25
        L.append(R(s, w, cx + q * math.cos(a), cy + q * math.sin(a), fill, rot=r4(math.degrees(a) + 90)))
    return L


def basin(a, b, h, places):
    """a shallow stone dish, a by b its half-lengths"""
    m = Mesh().lathe([(.92, 0), (1.0, h * .8), (.86, h), (.4, h * .62), (0, h * .55)], n=20)
    m.V = [(x * a, y, z * b) for x, y, z in m.V]
    return m.part(at=places)


# ---- NEWGRANGE ---------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; O'Kelly 1982; newgrange.com): the mound 85 m wide at its widest and 12-13 m high, 97 kerbstones round it, the
# entrance stone 3.2 (about three) by 1.2-1.6 m; the passage 19 m long, 22 uprights on its left and 21 on its right about 1.5 m high, more
# toward the chamber; the chamber cruciform, 5.2 by 6.5 m, its corbelled roof 6 m high; its floor some 2 m over the entrance's, on a level
# with the ROOF-BOX, through which the sun enters on the winter solstice; the great circle outside, 12 stones left of some 35.
# Frame: +z the entrance, the south-east (azimuth 134). ESTIMATED: the mound's curve, each stone's shape, where the circle's stones stand.
# The passage is made a hand wider and higher than it is (visitors there stoop and turn sideways), so that one can walk it.
# The white quartz front as M. J. O'Kelly rebuilt it in 1967-75 -- many doubt it ever stood so steep.
def newgrange():
    S = Site("newgrange", "Newgrange"); A = S.D.add; G = random.Random(3200)
    Rf = lambda b: 39.5 + 2.6 * math.cos(2 * b + .4) - 1.6 * math.cos(b) ** 6      # the kerb's radius at a bearing (0 = the entrance)
    R0 = Rf(0); FH = 3.0
    front = lambda b: max(0.0, min(1.0, (1.25 - abs((b + math.pi) % (2 * math.pi) - math.pi)) / .55))   # where the quartz wall stands, how tall
    foot = lambda b: 1.0 + (FH - 1.0) * front(b)
    top = lambda b, t: foot(b) + (11.6 - foot(b)) * math.sin(t * Q) ** .92          # t: 0 at the edge, 1 in the middle
    n = 96; B = [2 * math.pi * k / n for k in range(n)]
    S_ = Skin(); T = [0, .06, .13, .22, .34, .5, .7, 1.0]
    P = lambda b, t: (lambda r: (r * math.sin(b), top(b, t), r * math.cos(b)))((Rf(b) - .9) * (1 - t))
    for i in range(n):
        b0, b1 = B[i], B[(i + 1) % n]
        for t0, t1 in zip(T, T[1:]):
            S_.poly(P(b0, t0), P(b1, t0), P(b1, t1), P(b0, t1)) if t1 < 1 else S_.poly(P(b0, t0), P(b1, t0), P(b0, 1.0))
    A("mound", S_.part(walked=True), about="THE MOUND, turf over 200,000 tonnes of river stones and sods, 85 m across")
    A("ground", {"type": "prism", "plan": {"sides": 72, "radius": 62, "well": {"radius": 37.2, "sides": 72}}, "height": .1, "at": [at(0, 0, 0)], "walked": True, "railing": False}, about="the ridge over the Boyne")
    # the quartz wall either side of the entrance, the plain kerb's bank elsewhere
    gap = 3.55 / R0
    for nm, front_only in (("quartz wall", True), ("mound foot", False)):
        W_ = Skin()
        for i in range(n):
            b0, b1 = B[i], B[(i + 1) % n] or 2 * math.pi; m = (b0 + b1) / 2; q = front(m) > .02
            if q != front_only: continue
            b0, b1 = max(b0, gap), min(b1, 2 * math.pi - gap)                 # (the recess at the entrance)
            if b1 <= b0: continue
            pt = lambda b, y, d: ((Rf(b) - d) * math.sin(b), y, (Rf(b) - d) * math.cos(b))
            h0, h1 = foot(b0), foot(b1)
            W_.poly(pt(b0, 0, .35), pt(b1, 0, .35), pt(b1, h1, .9), pt(b0, h0, .9))
        A(nm, W_.part(), about="THE WHITE FRONT: quartz from Wicklow, 60 km south, studded with round grey granite cobbles, as rebuilt" if front_only else None)
    # the recess at the entrance: dark curved walls either side, made so that visitors can pass the entrance stone
    ze = R0 - 4.2
    for s in (-1, 1):
        W_ = Skin(); K = 6; p = [(s * (1.15 + 2.45 * (k / K) ** 1.6), ze + (R0 - .4 - ze) * (k / K)) for k in range(K + 1)]
        for (x0, z0), (x1, z1) in zip(p, p[1:]):
            q = [(x0, 0, z0), (x1, 0, z1), (x1, FH, z1), (x0, FH, z0)]; W_.poly(*(q if s < 0 else q[::-1]))
            t = [(x0, FH, z0), (x1, FH, z1), (s * 3.75, FH, z1), (s * 3.75, FH, z0)]; W_.poly(*(t if s < 0 else t[::-1]))
        A(f"entrance wall {'right' if s > 0 else 'left'}", W_.part(), about="the modern recess of dark stone round the entrance" if s < 0 else None)
    A("entrance paving", box(6.0, 4.6, .14, [at(0, 0, ze + 2.2)], walked=True))
    A("entrance lintel", box(3.4, 1.1, .5, [at(0, 2.05, ze - .3)])); A("over the entrance", box(6.6, .9, .5, [at(0, 2.95, ze - .1)]))
    A("entrance cheeks", box(2.7, .5, 2.05, [at(s * (.62 + 1.35), 0, ze - .3) for s in (-1, 1)])); A("entrance cheeks upper", box(2.6, .5, .95, [at(s * (.79 + 1.3), 2.05, ze - .35) for s in (-1, 1)]))
    # THE ROOF-BOX over it
    A("roof box sides", box(.35, 1.2, .62, [at(s * .62, 2.5, ze - .2) for s in (-1, 1)])); A("roof box lintel", box(1.7, 1.2, .24, [at(0, 3.1, ze - .2)]), about="THE ROOF-BOX: on the mornings round 21 December the sun comes through this slot and along the passage, and for seventeen minutes lights the chamber's floor; its lintel is carved with lozenges")
    # the passage, rising to the chamber
    PL = 19.0; zi = ze - PL; F0, F1 = .14, 2.05; fy = lambda z: F0 + (F1 - F0) * max(0, min(1, (ze - z) / PL))
    zz = [ze + .1 - (PL + .3) * k / 20 for k in range(21)]
    fl = Skin()
    for a, b in zip(zz, zz[1:]): fl.poly((-1.1, fy(a), a), (1.1, fy(a), a), (1.1, fy(b), b), (-1.1, fy(b), b))
    A("passage floor", fl.part(walked=True), about="the PASSAGE, 19 m, its floor climbing two metres so that the chamber lies level with the roof-box")
    hw = lambda z: .66 + .1 * math.sin(z * 1.7); ph = lambda z: 1.95 + .85 * max(0, min(1, (ze - z) / PL)) ** 1.5       # half its width, its height
    W_ = Skin()
    for a, b in zip(zz, zz[1:]):
        for s in (-1, 1):
            q = [(s * (hw(a) + .16), fy(a) - .1, a), (s * (hw(b) + .16), fy(b) - .1, b), (s * (hw(b) + .16), fy(b) + ph(b) + .25, b), (s * (hw(a) + .16), fy(a) + ph(a) + .25, a)]
            W_.poly(*(q if s > 0 else q[::-1]))
    A("passage packing", W_.part(), about="the packing behind the uprights")
    for s, m in ((-1, 22), (1, 21)):
        for k in range(m):
            z = ze - .35 - (k + .5) * (PL - .6) / m; h = ph(z)
            A(f"orthostat {'left' if s < 0 else 'right'} {k + 1}", {**rough_stone(.82, .34, h, seed=k * 7 + (5 if s > 0 else 0), sink=.15, taper=.9, rough=.07, sides=10, n=4.0), "at": [at(s * (hw(z) + .12), fy(z), z, Q + G.uniform(-.06, .06))]}, about="the UPRIGHTS of the passage, twenty-two on the left, twenty-one on the right" if k == 0 and s < 0 else None)
    A("passage roof", {"type": "mesh", **slabs([(z, ph) for z in [ze - .3 - (PL - .1) * k / 15 for k in range(16)]], fy, ph, 1.05, .3)}, about="its roof slabs, their joints caulked with burnt soil and sea sand against the rain, dry for five thousand years")
    # THE CHAMBER: twelve-odd courses of corbels over a cross-shaped floor
    cz = zi - 2.35; CR = 2.05; F = F1
    A("chamber floor", box(8.2, 7.2, .2, [at(0, F - .2, cz - .3)], walked=True))
    y, r, rows = F, CR, []
    H = [2.35] + [.33] * 10 + [.3]
    for i, h in enumerate(H):
        rows.append((y, y + h, r)); y += h; r = CR * (1 - ((i + 1) / 12.0) ** 1.35) + .3
    doors = [0.0, Q, math.pi, 3 * Q]
    cut = lambda a, yy: yy < F + 2.35 and any(abs((a - d + math.pi) % (2 * math.pi) - math.pi) < (.3 if d == 0 else .62 if d == Q else .5) for d in doors)
    A("chamber vault", corbel(rows, cut, n=42).part(at=[at(0, 0, cz)]), about="THE CORBELLED ROOF, 6 m high, slab over slab without mortar, a single capstone closing it; no drop of water has come through it")
    A("capstone", box(1.7, 1.5, .35, [at(0, y - .02, cz)]))
    # the three recesses, the right-hand (north-east) one the largest, each with a basin of stone
    rec = (("right", 1, 0, 2.35, 2.0, 2.2), ("back", 0, -1, 1.9, 1.8, 2.0), ("left", -1, 0, 1.9, 1.7, 1.95))
    for nm, dx, dz, w, l, h in rec:
        yaw = math.atan2(dx, dz); c, s_ = math.cos(yaw), math.sin(yaw); D0 = CR - .42
        pt = lambda u, v, yy, turn=0.0: at(u * c + (D0 + v) * s_, F + yy, cz - u * s_ + (D0 + v) * c, yaw + turn)
        A(f"recess {nm} sides", box(.4, l, h + .1, [pt(s * (w / 2 + .2), l / 2, -.1) for s in (-1, 1)]), about=f"the {nm} RECESS, a cell of great slabs")
        A(f"recess {nm} back", box(w + .8, .4, h + .1, [pt(0, l + .2, -.1)])); A(f"recess {nm} roof", box(w + 1.2, l + .7, .4, [pt(0, l / 2 + .2, h)]))
        A(f"basin {nm}", basin(.43 * w, .62, .2, [pt(0, l * .5, 0)]), about="a BASIN STONE, where the burnt bones of the dead were laid" if nm == "right" else None)
    A("basin upper", basin(.68, .52, .22, [at(CR - .42 + 1.0, F + .2, cz)]), about="a second basin on the first, of granite")
    A("chamber", {"type": "interior", "plan": {"sides": 16, "radius": CR + .1}, "height": 5.6, "at": [at(0, F, cz)]})
    A("passage", {"type": "interior", "plan": {"rect": [1.2, PL]}, "height": 3.6, "at": [at(0, F0, ze - PL / 2)]})
    A("triskele", {"type": "box", "width": 1.15, "length": .03, "height": 1.15, "at": [at(.945, F + .55, cz - 2.55, -Q)]}, about="THE TRIPLE SPIRAL, 30 cm across, pecked on an upright by the back recess")
    # the kerb: 97 stones, the entrance stone (K1) and K52 opposite it carved over their whole face
    big = 97; per = [0.0]
    for k in range(400): b = 2 * math.pi * k / 400; per.append(per[-1] + Rf(b) * 2 * math.pi / 400)
    def bearing(s):
        s %= per[-1]
        for i in range(400):
            if per[i + 1] >= s: return 2 * math.pi * (i + (s - per[i]) / (per[i + 1] - per[i])) / 400
    for g in range(4):
        P_ = []
        for k in range(1, big):
            if k % 4 != g or k == 51: continue
            b = bearing(k * per[-1] / big); r = Rf(b) + .12; P_.append(at(r * math.sin(b), 0, r * math.cos(b), b))
        A(f"kerbstones {g + 1}", {**lying_stone(2.35, .62, (1.15, 1.3, 1.05, 1.4)[g], seed=11 + g, sink=.12, rough=.09, sides=12), "at": P_}, about="NINETY-SEVEN KERBSTONES of greywacke hold the mound's foot" if g == 0 else None)
    A("entrance stone", {**lying_stone(3.2, .75, 1.32, seed=5, sink=.1, rough=.03, sides=16, n=4.0), "at": [at(0, 0, R0 + .75)]}, about="THE ENTRANCE STONE, its whole face carved with spirals and lozenges, a groove down its middle pointing at the entrance")
    A("entrance stone carving", {"type": "box", "width": 2.75, "length": .06, "height": 1.0, "at": [at(0, .14, R0 + 1.115)]})
    b52 = bearing(51 * per[-1] / big); r = Rf(b52)
    A("kerbstone 52", {**lying_stone(2.9, .7, 1.45, seed=52, sink=.1, rough=.03, n=4.0), "at": [at((r + .1) * math.sin(b52), 0, (r + .1) * math.cos(b52), b52)]}, about="K52, at the back, straight through from the entrance stone, carved as richly")
    A("kerbstone 52 carving", {"type": "box", "width": 2.4, "length": .06, "height": 1.05, "at": [at((r + .45) * math.sin(b52), .16, (r + .45) * math.cos(b52), b52)]})
    # the great circle
    CB = [-.62, -.33, -.13, .12, .33, .58, 1.1, 1.62, 2.4, 3.1, 4.05, 4.7]; rc = lambda b: Rf(b) + 11.5
    for k, b in enumerate(CB):
        h = 2.4 if abs(b) < .4 else G.uniform(1.0, 2.1)
        A(f"circle stone {k + 1}", {**rough_stone(1.5 + .3 * (k % 3), .8, h, seed=70 + k, taper=.72, top=.7, rough=.12, sides=12, flat_top=False), "at": [at(rc(b) * math.sin(b), .08, rc(b) * math.cos(b), b + G.uniform(-.2, .2))]}, about="THE GREAT CIRCLE, raised some centuries later: twelve stones left of about thirty-five" if k == 0 else None)
    # patterns
    QZ = ["#e9e6df", "#d6d2c9", "#f5f3ee", "#b9b5ac", "#6d6c6a"]
    cob = []; g = random.Random(8)
    for j in range(9):
        for i in range(8):
            x, y = -1 + (i + .5 + (j % 2) * .5) * .25, -1 + (j + .5) * 2 / 9; cob.append({"shape": "ellipse", "rx": r4(g.uniform(.09, .13)), "ry": r4(g.uniform(.075, .1)), "at": [r4(x + g.uniform(-.02, .02)), r4(y)], "rot": g.randint(-30, 30), "fill": g.choice((0, 0, 2, 1))})
    cob += [{"shape": "ellipse", "rx": .1, "ry": .075, "at": [r4(x), r4(y)], "fill": 4} for x, y in ((-.6, -.4), (.35, .1), (-.2, .72), (.8, -.75))]
    add_patterns("stone", {"quartz front": {"size": [2, 2], "palette": QZ, "ground": 3, "_about": "white quartz lumps with a few round grey granite cobbles: Newgrange's rebuilt front", "layers": cob}})
    ST = ["#7f8078", "#55574f", "#94958b", "#6c6d66"]
    K1 = [{"field": "cloud", "colors": [0, 3], "freq": 2, "amount": .6}]
    for cx, cy, r_, sx, a0 in ((-.52, .22, .22, 1, 0), (-.2, .16, .2, -1, 1), (-.36, -.18, .22, 1, 2), (.32, .2, .19, -1, 0), (.7, .12, .2, 1, 1), (.98, -.18, .18, -1, 2)): K1 += spiral(cx, cy, r_, 3, sx, a0, w=.03)
    K1 += [R(.035, .95, .06, 0, 1)] + [{**R(.26, .028, -1.02 + (k % 3) * .12 + s * .055, -.32 + (k // 3) * .24, 1), "rot": 48 * s} for k in range(9) for s in (-1, 1)] + [{**R(.24, .028, .42 + (k % 4) * .16 + s * .05, -.36 + (k // 4) * .17, 1), "rot": 42 * s} for k in range(8) for s in (-1, 1)]
    TR = [{"field": "cloud", "colors": [0, 3], "freq": 2, "amount": .6}] + spiral(-.2, .17, .19, 3.5, 1, 2.2, w=.024) + spiral(.2, .17, .19, 3.5, -1, .9, w=.024) + spiral(0, -.19, .19, 3.5, 1, .5, w=.024)
    K52 = [{"field": "cloud", "colors": [0, 3], "freq": 2, "amount": .6}, R(.035, 1.0, 0, 0, 1)] + spiral(-.75, .18, .2, 3, 1) + spiral(-.33, .18, .2, 3, -1) + [{**R(.24, .026, -.95 + (k % 6) * .17 + s * .05, -.18 - (k // 6) * .17, 1), "rot": 42 * s} for k in range(12) for s in (-1, 1)] \
        + [{"shape": "ellipse", "rx": r4(.17 - .05 * q), "ry": r4(.13 - .04 * q), "at": [r4(.28 + i * .4), r4(.26 - j * .32)], "fill": (1, 0)[q % 2]} for i in range(3) for j in range(2) for q in range(3)]
    add_patterns("panels", {"newgrange k1": {"size": [2.75, 1.0], "res": 1024, "palette": ST, "ground": 0, "_about": "the entrance stone: triple spirals left of the groove, spirals and lozenges right of it", "layers": K1},
                            "newgrange k52": {"size": [2.4, 1.05], "res": 1024, "palette": ST, "ground": 0, "_about": "kerbstone 52: spirals and lozenges, a groove, cupmarks in ovals", "layers": K52},
                            "newgrange triskele": {"size": [1.15, 1.15], "res": 512, "palette": ST, "ground": 0, "_about": "the triple spiral of the chamber", "layers": TR}})
    dark = ["passage packing", "recess right sides", "recess right back", "recess right roof", "recess back sides", "recess back back", "recess back roof", "recess left sides", "recess left back", "recess left roof", "passage roof", "capstone"]
    S.D.first([n for n in S.D.build if n != "mound"])
    S.write("NEWGRANGE, in the bend of the Boyne, Ireland (c. 3200 BC, older than Stonehenge and the pyramids; +z the entrance, the south-east): a MOUND 85 m across held by ninety-seven KERBSTONES, its front WHITE QUARTZ as rebuilt after 1967. Behind the carved ENTRANCE STONE a "
            "PASSAGE of 19 m between standing slabs climbs to a cross-shaped CHAMBER under a corbelled roof 6 m high that has never let in the rain, with BASIN STONES for the dead in its three recesses and the TRIPLE SPIRAL on its wall. "
            "Through the ROOF-BOX over the door the rising sun reaches the chamber's floor at the winter solstice. Outside, what is left of a great CIRCLE of stones. (code/tools/archgen/passage_tombs.py)",
            [{"parts": ["mound", "ground", "mound foot"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["quartz wall"], "pattern": "stone/quartz front", "_about": "the white quartz"},
             {"parts": ["entrance stone carving"], "pattern": "panels/newgrange k1", "map": "face", "align": "part"},
             {"parts": ["kerbstone 52 carving"], "pattern": "panels/newgrange k52", "map": "face", "align": "part"},
             {"parts": ["triskele"], "pattern": "panels/newgrange triskele", "map": "face", "align": "part"},
             {"parts": ["entrance wall right", "entrance wall left", "over the entrance", "entrance cheeks", "entrance cheeks upper"], "pattern": "stone/rubble long", "palette": ["#5d5c59", "#4a4a48", "#6f6e6a", "#3a3a39"], "_about": "the dark recess of 1970s stone"},
             {"parts": ["passage floor", "chamber floor", "entrance paving"], "pattern": "stone/pebbles", "palette": "gravel"},
             {"parts": ["chamber vault"], "pattern": "stone/rubble long", "palette": ["#7b7a70", "#66665d", "#8e8d82", "#53534c"], "scale": 1.6},
             {"parts": dark, "pattern": "stone/sarsen", "palette": ["#73736b", "#5f6059", "#86867d", "#4c4d47"]},
             {"pattern": "stone/sarsen", "palette": ["#80817a", "#6a6b65", "#969790", "#565751"], "_about": "greywacke and slate"}],
            {"color": "#80817a", "accent": "#565751", "pat": "rubble"}, era="-3200-today", region="Ireland")


def slabs(zs, fy, ph, hw, t):
    """roof slabs laid across a rising passage, each a box on the uprights' heads"""
    V, F = [], []
    for (a, _), (b, _) in zip(zs, zs[1:]):
        y = max(fy(a) + ph(a), fy(b) + ph(b)) - .06; o = len(V) // 3; jog = .05 if int(a * 3) % 2 else 0
        for yy in (y + jog, y + jog + t):
            for x, z in ((-hw, b), (hw, b), (hw, a), (-hw, a)): V += [r4(x), r4(yy), r4(z)]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)): F += [o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]]
    return {"verts": V, "faces": F}


# ---- THE TREASURY OF ATREUS -----------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; Wace 1949; Cavanagh & Mee 1999): the way in (DROMOS) 36 m long and 6 wide between walls rising from 0.5 to 10.5 m; the front 10.5 m; the
# door 5.40 m high, 2.70 wide at its foot and 2.45 at its head, 5.4 deep; the inner lintel 8.3 by 5.2 by 1.2 m, 120 tonnes; the vault 14.6 m across and 13.5
# high in 33 courses; the side chamber 6 by 6 by 5.8 m. +z the east. ESTIMATED: the vault's curve, the hill round it, the side door (1.4 by 2.5 m).
# NOT BUILT: the front's green marble half-columns and carved slabs (Elgin's and others', in London, Athens, Munich); their sockets are drawn.
def atreus():
    S = Site("treasury-of-atreus", "Treasury of Atreus"); A = S.D.add
    RT, HT, DW, DH, DD = 7.3, 13.4, 1.32, 5.40, 5.4; zd = math.sqrt(RT * RT - DW * DW); zf = zd + DD; DL = 36.0; ze = zf + DL
    F = .1
    N = 33; H = [HT / N] * N; cur = lambda y: RT * (1 - (max(0, y) / (HT + .35)) ** 2.05) ** .62
    # courses, so cut that one joint falls on the lintel's foot, one on the side door's
    ys = sorted({r4(HT * k / N) for k in range(N + 1)} | {DH, 2.5}); ys = [y for i, y in enumerate(ys) if y in (DH, 2.5) or all(abs(y - q) > .15 for q in (DH, 2.5))]
    rows = [(a, b, cur(a)) for a, b in zip(ys, ys[1:])]
    n = 60; a_d, a_s = math.asin(DW / RT), math.asin(.72 / RT)
    cut = lambda a, y: (y < DH and abs((a + math.pi) % (2 * math.pi) - math.pi) < a_d * .98) or (y < 2.5 and abs(a - Q) < a_s * .98)
    A("vault", bevel(rows, cut, [a_d, -a_d, Q - a_s, Q + a_s], n).part(at=[at(0, F, 0)]), about="THE VAULT (tholos): thirty-three rings of conglomerate blocks, each standing in over the last and then dressed to one curve, the widest dome in the world for more than a thousand years, until Hadrian's")
    A("vault floor", {"type": "prism", "plan": {"sides": 48, "radius": RT + .15}, "height": F, "at": [at(0, 0, 0)], "walked": True, "railing": False}, about="the floor, the rock levelled")
    A("tholos", {"type": "interior", "plan": {"sides": 32, "radius": RT}, "height": 10.5, "at": [at(0, F, 0)]})
    R_ = random.Random(5); P = []
    for y in (3.2, 4.8, 6.4, 8.0):
        m = max(6, round(2 * math.pi * cur(y) / 2.4)); P += [at((cur(y) - .015) * math.sin(b), F + y, (cur(y) - .015) * math.cos(b), b + math.pi) for b in [2 * math.pi * (k + .5) / m for k in range(m)] if not (y < 5.6 and abs(math.sin(b / 2)) < .3)]
    A("nail holes", {"type": "box", "width": .07, "length": .05, "height": .07, "at": P}, about="holes of the bronze nails that once held rosettes on the vault")
    # the front and the door
    FW = 6.3
    A("front", {"type": "wall", "width": FW, "height": DH + 1.2, "thickness": r4(DD - 1.1), "openings": [op(FW / 2, 2 * DW, 0, DH, FLAT, glass=False)], "beam": 9, "at": [wall_at(0, F, zf - (DD - 1.1) / 2, 0, DD - 1.1)]},
      about="THE FRONT, 10.5 m of dressed conglomerate, the door narrowing upward, over it the RELIEVING TRIANGLE that keeps the weight off the lintel")
    A("front head", {"type": "wall", "width": FW, "height": r4(10.5 - DH - 1.2), "thickness": r4(DD - 1.1), "openings": [op(FW / 2, 2.7, .1, .1, {"profile": "trigonal", "rise": 3.1}, glass=False)], "at": [wall_at(0, F + DH + 1.2, zf - (DD - 1.1) / 2, 0, DD - 1.1)]})
    A("inner jambs", {"type": "mesh", **jambs(DW, DH, F, 0, zf - (DD - 1.1) + .02, RT)})
    A("lintel", box(5.9, .3, 1.2, [at(0, F + DH, zf + .06)]), about="THE OUTER LINTEL; the inner one behind it, 8.3 by 5.2 by 1.2 m, weighs about 120 tonnes, the heaviest stone the Greeks ever raised")
    A("triangle back", box(3.2, .25, 3.6, [at(0, F + DH + 1.2, zf - 1.2)]), about="the triangle's hollow, once closed by carved slabs of red marble")
    A("door mouldings", box(.16, .1, DH + .1, [at(s * (DW + d), F, zf + .04) for s in (-1, 1) for d in (.14, .42)]), about="the door's two bands")
    A("column bases", box(.75, .62, .3, [at(s * 2.25, F, zf + .3) for s in (-1, 1)]), about="stepped bases of the half-columns of green marble, carved with zigzags and spirals, that stood either side (now in museums)")
    A("sockets", {"type": "box", "width": .14, "length": .03, "height": .14, "at": [at(s * x, F + y, zf + .01) for s in (-1, 1) for x, y in ((2.1, 2.2), (2.4, 4.1), (2.1, 6.2), (2.4, 7.4), (1.9, 8.6), (2.6, 9.4))]})
    A("doorway", {"type": "interior", "plan": {"rect": [2 * DW, DD + 1.0]}, "height": DH, "at": [at(0, F, zd + DD / 2 - .2)]})
    # the side chamber, cut in the rock
    x0 = math.sqrt(RT ** 2 - .72 ** 2); sl = 2.4; CS = 6.0; xc = x0 + sl + CS / 2
    j = Skin()
    j.poly((x0, F, -.72), (x0 + sl, F, -.72), (x0 + sl, F + 2.5, -.72), (x0, F + 2.5, -.72)); j.poly((x0 + sl, F, .72), (x0, F, .72), (x0, F + 2.5, .72), (x0 + sl, F + 2.5, .72)); j.poly((x0, F + 2.5, -.72), (x0 + sl, F + 2.5, -.72), (x0 + sl, F + 2.5, .72), (x0, F + 2.5, .72))
    A("side passage", j.part(), about="a small door in the north wall, with a triangle of its own over it")
    A("side floor", box(sl + CS + .2, 6.0, F, [at(x0 + (sl + CS) / 2 - .1, 0, 0)], walked=True))
    A("side chamber walls", {"type": "enclosure", "plan": {"rect": [CS + 1.0, CS + 1.0]}, "thickness": .5, "height": 5.8, "glass": False, "faces": {"3": [op(0, 1.44, 0, 2.5, FLAT, glass=False)]}, "at": [at(xc, F, 0)]}, about="THE SIDE CHAMBER, hewn out of the rock, 6 by 6 m: a treasury, or a grave")
    A("side chamber roof", box(CS + 1.0, CS + 1.0, .3, [at(xc, F + 5.8, 0)]))
    A("side chamber", {"type": "interior", "plan": {"rect": [CS + .1, CS + .1]}, "height": 5.8, "at": [at(xc, F, 0)]})
    # the dromos' walls, rising with the hill, and the hill
    hl = lambda z: 10.5 + (.5 - 10.5) * max(0, min(1, (z - zf) / DL)) ** .92
    for s in (-1, 1):
        V, Fc = [], []; K = 14
        for k in range(K + 1):
            z = zf - .3 + (DL + .3) * k / K; h = hl(z); t = 3.0 - 1.0 * k / K
            for x, y in ((3.0, 0), (3.0, h), (3.0 + t, h), (3.0 + t, 0)): V += [r4(s * x), r4(y), r4(z)]
        for k in range(K):
            o = 4 * k
            for i in range(4):
                a, b = o + i, o + (i + 1) % 4; q = [a, b, b + 4, a + 4]; q = q if s < 0 else q[::-1]; Fc += [q[0], q[1], q[2], q[0], q[2], q[3]]
        e = [4 * K + i for i in range(4)]; e = e if s < 0 else e[::-1]; Fc += [e[0], e[1], e[2], e[0], e[2], e[3]]; b = [0, 1, 2, 3]; b = b[::-1] if s < 0 else b; Fc += [b[0], b[1], b[2], b[0], b[2], b[3]]
        A(f"dromos wall {'north' if s > 0 else 'south'}", {"type": "mesh", "verts": V, "faces": Fc, "walked": False}, about="THE DROMOS, 36 m between walls that rise from half a metre to ten and a half, the first way of its kind faced in conglomerate throughout" if s < 0 else None)
    A("dromos floor", box(6.0, DL + .2, F, [at(0, 0, zf + DL / 2)], walked=True)); A("door floor", box(2 * DW + .3, DD + .6, F - .002, [at(0, 0, zd + DD / 2 - .1)], walked=True))
    A("terrace", box(27, 12, F, [at(0, 0, ze + 6)], walked=True), about="the terrace before the tomb")
    top = HT + 2.1
    def hill(x, z):
        r = math.hypot(x * .92, min(0, z) * .85 if z < 0 else 0)
        c = 11.6 - .012 * (x * x + (z if z < 0 else 0) ** 2) ** 1.0 * .45
        m = 4.0 * math.exp(-(x * x + z * z) / 60)                          # the mound heaped over the vault's crown
        e = hl(z) if z > zf else 10.5
        g = min(c, e + .25 * 0) if z > zf - 2 else c
        return max(.02, g + m - .15 + .12 * math.sin(x * .8 + z * .5))
    xs = lines(-30, 30, 2.6, -5.0, -3.4, 3.4, 5.0, 0); zs = lines(-26, ze, 2.6, zf - .4, zf - 2.0)
    def f(x, z):
        if abs(x) <= 5.01 and z >= zf - .5: return hl(z) - .02 if abs(x) >= 3.3 else hl(z) - .02
        return max(.02, hill(x, z))
    A("hill", heightfield(xs, zs, f, holes=lambda x, z: abs(x) < 3.4 and z > zf - .4), about="the hill Panagitsa and the mound heaped over the vault")
    CG = ["#a8937a", "#8f7b63", "#bfae95", "#6f6252"]; LM = ["#b5a78e", "#9e9077", "#cabda5", "#837760"]
    late = ("door mouldings", "column bases", "inner jambs", "front head", "lintel", "triangle back", "sockets")
    S.D.first([n for n in S.D.build if n not in ("vault", "front", "nail holes") + late])
    S.write("THE TREASURY OF ATREUS, Mycenae (c. 1300-1250 BC; +z the east, the way in), a king's tomb that Pausanias took for a treasury: a DROMOS 36 m long between walls of conglomerate, a front 10.5 m high with a door that narrows upward under a RELIEVING TRIANGLE, and behind a LINTEL of 120 tonnes "
            "the TROLOS -- a vault of thirty-three corbelled rings 14.6 m across and 13.5 m high, the widest in the world until the Romans', dressed to one smooth curve and once set with bronze rosettes. A small door leads to a SIDE CHAMBER in the rock. "
            "The front's half-columns of green marble are in London and Athens. (code/tools/archgen/passage_tombs.py)".replace("TROLOS", "THOLOS"),
            [{"parts": ["hill"], "pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.3},
             {"parts": ["terrace", "dromos floor", "door floor", "vault floor", "side floor"], "pattern": "stone/pebbles", "palette": "earth"},
             {"parts": ["side chamber walls", "side chamber roof", "side passage"], "pattern": "stone/rock face", "palette": LM},
             {"parts": ["nail holes", "sockets"], "color": "#3c3128", "accent": "#2b231c", "pat": "marble"},
             {"parts": ["triangle back"], "color": "#5a4c3f", "accent": "#463a30", "pat": "plaster"},
             {"parts": ["vault"], "pattern": "stone/ashlar", "palette": CG, "scale": 1.15, "map": "face", "_about": "the vault's conglomerate, smoothed"},
             {"pattern": "stone/ashlar", "palette": CG, "scale": 1.9, "_about": "great blocks of conglomerate"}],
            {"color": CG[0], "accent": CG[3], "pat": "ashlar"}, era="-1275-today", region="Greece")


def bevel(rows, cut, edges, n):
    """a corbelled vault dressed smooth: ring to ring one sloping face, its cells' edges set on `edges` (the doors' jambs)"""
    A = sorted({r4((2 * math.pi * k / n) % (2 * math.pi)) for k in range(n)} | {r4(e % (2 * math.pi)) for e in edges})
    keep = {r4(e % (2 * math.pi)) for e in edges}; A = [a for a in A if a in keep or all(min(abs(a - k), 2 * math.pi - abs(a - k)) > .035 for k in keep)]
    S = Skin(); P = lambda r, a, y: (r * math.sin(a), y, r * math.cos(a)); R1 = [r for _, _, r in rows] + [.0]
    for i, (y0, y1, r) in enumerate(rows):
        r2 = R1[i + 1]
        for a, b in zip(A, A[1:] + [A[0] + 2 * math.pi]):
            if cut((a + b) / 2 % (2 * math.pi), (y0 + y1) / 2): continue
            S.poly(P(r, b, y0), P(r, a, y0), P(r2, a, y1), P(r2, b, y1)) if r2 > .01 else S.poly(P(r, b, y0), P(r, a, y0), P(0, a, y1))
    return S


def jambs(dw, dh, f, y0, z1, RT):
    """the door's sides and soffit from the vault's curve (radius RT) out to the front block at z1"""
    S = Skin(); z0 = math.sqrt(RT * RT - dw * dw); cur = lambda y: RT * (1 - (y / 13.75) ** 2.05) ** .62
    zt = math.sqrt(max(0, cur(dh) ** 2 - dw * dw))
    S.poly((-dw, f, z0), (-dw, f, z1), (-dw, f + dh, z1), (-dw, f + dh, zt)); S.poly((dw, f, z1), (dw, f, z0), (dw, f + dh, zt), (dw, f + dh, z1)); S.poly((-dw, f + dh, z1), (dw, f + dh, z1), (dw, f + dh, zt), (-dw, f + dh, zt))
    return {"verts": S.V, "faces": S.F}


ALL = {"newgrange": newgrange, "treasury-of-atreus": atreus}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
