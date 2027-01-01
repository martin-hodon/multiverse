"""THE AQUEDUCT OF SEGOVIA (about AD 112, under Trajan or Hadrian), as it stands in 2026 -> assets/architecture/segovia-aqueduct.json. 2026-12-25.

    python3 code/tools/archgen/segovia_aqueduct.py          (writes the asset, its finish and doors, and the patterns "painted/segovia ...")

segovia_kit.py    dry masonry block by block, the ground from the IGN's height model
this file         the monumental stretch on its true line (OpenStreetMap): 167 arches, from the settling house of San Gabriel to the Plaza de Avendano, 776 m
segovia_site.py   the Azoguejo and the Plaza de la Artilleria: stairs, the Postigo del Consuelo and the town wall, paving, statue, terraces, houses
segovia_rooms.py  what one goes into: the settling house, the roast house beside the arches, the visitor centre
segovia_paint.py  colours, the sgraffito, and the files

THE LINE, s metres from the Plaza de Avendano; the bays by stretch after Murguia (1858) and the city's leaflets: 6 + 25 + 44 single arches, 44 double, 4 single.
HEIGHTS are measured down from the channel's top, as the masons' cornices are: they run level through the valley while the ground falls away from them.
"""
import math, random
from segovia_kit import *

A, B, BEND, C, D_, E_, H_ = (-66.0, -95.0), (-43.2, -58.8), (-9.4, .1), (96.1, 169.7), (359.0, 191.9), (482.0, 244.7), (532.0, 281.3)
LINE = [A, B, BEND, C, D_, E_, H_]
S = [0]
for a, b in zip(LINE, LINE[1:]): S.append(S[-1] + math.dist(a, b))
HIGH = S[2] + 14
TOP = lambda s: 30.1 + (.0035 * (s - HIGH) if s < S[3] else .0035 * (S[3] - HIGH) + .0075 * (s - S[3]))       # 28.1 m over the Azoguejo; the fall is an estimate from the two ends

CH, COPE, RING, IMP, PL = 1.15, .42, .72, .36, .5
R1, R2, RD = 2.3, 2.075, 1.95                       # the arches' half spans: upper and single tier, lower tier, the narrower second stretch
W1, D1, W2, D2 = 1.45, 1.9, 1.9, 2.55               # the piers under them, along the line and across it
CROWN = -(CH + COPE + RING); DECK = -9.1            # (the single piers' ledge and the lower tier's top are one level)
LOW = DECK - .28 - .8                               # the lower arches' crown
BODY = [(W2, D2), (2.1, 2.75), (2.28, 2.92), (2.46, 3.08)]; HB = 4.2
VAR = [.72, .68, .70]; ORDER = [0, 1, 2, 1, 2, 0]           # the courses' heights, six to a body


class Aqueduct:
    def __init__(self, Y, ground): self.Y, self.g, self.at, self.make = Y, ground, {}, {}; self.count = [0, 0, 0]; self.n = 0

    def lay(self, name, key, make, place): self.make.setdefault((name, key), make); self.at.setdefault((name, key), []).append(place)

    def done(self):
        for (name, key), make in sorted(self.make.items(), key=lambda t: t[0][0]): (lambda m: m.put(self.Y, name, self.at[name, key]) if isinstance(m, Stones) else self.Y.put("granite joint", name, m, self.at[name, key]))(make())

    def courses(self, fr, x, w, d, y1, y0, name="pier", seq=ORDER, size=.95, cored=False):
        """courses down from y1 to y0; the odd rest is the lowest course"""
        y, i = y1, 0; full = y1 - y0 > 4.15 and seq is ORDER
        if cored: H = r4(round(y1 - y0, 2)); self.lay("upper pier cores", (w, d, H), lambda: M3().block(-w / 2 + GAP, w / 2 - GAP, -d / 2 + GAP, d / 2 - GAP, 0, H), fr.place(x, y1 - H, 0))
        if full: self.lay("pier cores", (w, d), lambda: M3().block(-w / 2 + GAP, w / 2 - GAP, -d / 2 + GAP, d / 2 - GAP, 0, 4.2), fr.place(x, y1 - 4.2, 0))
        while y - y0 > .3:
            v = seq[i % len(seq)]; h = VAR[v]; i += 1; self.n += 1
            if y - y0 - h < .3 and y - y0 < .95: h = r4(math.ceil((y - y0) / .16 - .05) * .16); v = 3      # (the lowest course: a few heights, a little into the ground)
            self.lay(f"{name} {w:g} by {d:g}", (v, h, cored or full and i <= 6), lambda v=v, h=h, c=not (cored or full and i <= 6): Stones(int(w * 100) + v * 7).course(w, d, 0, h, size, core=c), fr.place(x, y - h, 0, PI * (self.n * 5 % 7 % 2))); y -= h

    def cornice(self, fr, x, w, d, y): self.lay("impost" if w == W1 else "cornice", (w, d), lambda: Stones(int(w * 77), holes=0, soft=.09).cornice(w, d, IMP), fr.place(x, y - IMP, 0))

    def down(self, fr, x, y, from_body=0):
        """the stepped lower pier from y to the ground"""
        X, Z = fr.pt(x, 0); foot = min(self.g(X + a, Z + b) for a in (-1.2, 1.2) for b in (-1.2, 1.2)) - .1
        for k, (w, d) in enumerate(BODY[from_body:]):
            if y - foot < .3: return
            e = foot if k + from_body == 3 else max(foot, y - HB); self.courses(fr, x, w, d, y, e); y = e
            if y - foot > .9: self.cornice(fr, x, *BODY[min(3, k + from_body + 1)], y); y -= IMP

    def bay(self, fr, x, p, top, double, cut=0, late=False, r=R1, name=None):
        """from pier to pier: the upper arch at x (its middle), the coping and the channel, and the lower arch"""
        e = .5 if late else 0; rise = arch_curve(r, e)(PI / 2); up = RING + .001; kind = "late" if late else "roman"; tone = dict()
        spring = top + CROWN - rise; k = (round(p, 2), r, kind)
        v = self.n % 2; self.n += 1
        self.lay(f"{kind} arches", (*k, v), lambda: arch(Stones(31 + v * 5, holes=.0), p, r, D1 - .06, RING * (.9 if late else 1), rise + RING, e, 11, .16 if late else .07), fr.place(x, spring, 0, PI * (self.n // 2 % 2)))
        self.lay("coping", (round(p, 2), v), lambda: coping(p, v), fr.place(x - p / 2, top - CH - COPE, 0)); self.count[1 if double else 0] += 1
        self.lay("channel", (round(p, 2), v), lambda: channel(p, v), fr.place(x - p / 2, top - CH, 0))
        if double:
            self.count[2] += 1; dk = top + DECK; self.lay("lower arches", (round(p, 2), v), lambda: arch(Stones(57 + v * 3), p, R2, D2 - .06, .8, R2 + .8, 0, 11, .06), fr.place(x, dk - .28 - .8 - R2, 0, PI * (self.n // 2 % 2)))
            self.lay("deck", (round(p, 2), v), lambda: Stones(71 + v, holes=0).run(p, D2 + .12, 0, .28, 1.3), fr.place(x - p / 2, dk - .28, 0))
        return spring

    def pier(self, fr, x, p, top, double, late=False, r=R1, raised=0, niche=False, bare=False):
        e = .5 if late else 0; rise = arch_curve(r, e)(PI / 2); spring = top + CROWN - rise; kind = "late" if late else "roman"; X, Z = fr.pt(x, 0); g = self.g(X, Z)
        self.lay(f"{kind} spandrels", (round(p, 2), r), lambda: spandrel(Stones(91), p, r, D1 - .06, RING * (.9 if late else 1), rise + RING, e), fr.place(x, spring, 0, PI * (self.n % 2)))
        if double: self.lay("lower spandrels", round(p, 2), lambda: spandrel(Stones(93), p, R2, D2 - .06, .8, R2 + .8), fr.place(x, top + DECK - .28 - .8 - R2, 0, PI * (self.n % 2)))
        if bare or spring - IMP < g: return
        self.cornice(fr, x, W1, D1, spring); y = spring - IMP; dk = top + DECK; foot = max(dk + raised, g - .1) if not double else dk + raised
        if niche: self.lay("niche pier", 1, lambda: niche_pier(y - foot), fr.place(x, foot, 0))
        else:
            if foot > g: self.lay("plinth", 1, lambda: Stones(13, holes=0).course(W1 + .34, D1 + .3, 0, PL, 1.0), fr.place(x, foot, 0)); self.courses(fr, x, W1, D1, y, foot + PL, seq=[0, 2, 1, 2, 0, 1], cored=True)
            else: self.courses(fr, x, W1, D1, y, foot)
        if double:
            sp = dk - .28 - .8 - R2; self.cornice(fr, x, W2, D2, sp); self.down(fr, x, sp - IMP)
        elif foot > g + .6: self.cornice(fr, x, W2, D2 - .2, foot); self.down(fr, x, foot - IMP)
        elif foot > g - .05: self.courses(fr, x, W2, D2 - .2, foot, foot - .8)


def coping(p, v):
    """the round-nosed blocks under the channel, standing out over the arches"""
    st = Stones(17 + v, holes=0); b = D1 / 2 - .1; st.core.block(0, p, -b, b, 0, COPE)
    for s in (1, -1):
        for a, c in st.cuts(p, 1.7):
            o = st.q.uniform(.94, 1.06); e = .025; m = st.t[st.q.choices(range(4), (.3, .3, .25, .15))[0]]
            pf = [(b - .02, .0), (b + .2 * o, .06), (b + .25 * o, .24), (b + .12 * o, .4), (b - .12, COPE + .015)]; m.rings([[(x, y, s * z) for z, y in pf] for x in (a + e, c - e)], caps=False)
    return st


def channel(p, v):
    """the channel's bed of stones and lime, and on it the granite troughs of the 15th century"""
    st = Stones(23 + v, holes=0); q = st.q; m = st.core; n = 2; R = []
    for i in range(n + 1): j = lambda: q.uniform(-.04, .04) if 0 < i < n else 0; R.append([(p * i / n, 0, .74), (p * i / n, .5, .72 + j()), (p * i / n, .80 + j(), .60 + j()), (p * i / n, .86, .36), (p * i / n, .86, -.36), (p * i / n, .80 + j(), -.60 + j()), (p * i / n, .5, -.72 + j()), (p * i / n, 0, -.74)])
    m.rings(R, caps=False)      # (the ends meet the next bay's)
    for a, c in st.cuts(p, 3.0): st.t[q.choice((0, 1, 2))].rings([[(x, y, z) for z, y in ((-.38, .8), (.38, .8), (.37, CH), (.16, CH), (.15, .86), (-.15, .86), (-.16, CH), (-.37, CH))] for x in (a + .004, c - .004)], caps=False)
    return st


def niche_pier(h):
    """the pier with a niche in each face, over the middle of the inscription"""
    st = Stones(5, holes=.3); st.course(W1 + .34, D1 + .3, 0, PL); y0, y1 = PL + .1, PL + 1.75; b, a = D1 / 2 - .05, W1 / 2 - .05
    st.core.block(-a, a, -.42, .42, PL, h); st.core.block(-a, a, -b, b, PL, y0); st.core.block(-a, a, -b, b, y1, h)
    for sx in (-1, 1):
        for s in (-1, 1): st.core.block(*sorted((sx * .38, sx * a)), *sorted((s * .42, s * b)), y0, y1)
    ys = [PL, y0 + .45, y0 + 1.05, y1]
    for u, v in zip(ys, ys[1:]):
        for s in (-1, 1):
            for x0, x1 in ((-a, -.38), (.38, a)): st.boss([(x0, u, s * b), (x1, u, s * b), (x1, v, s * b), (x0, v, s * b)], (0, 0, s), hole=False)
            for c, d in st.cuts(2 * b): st.boss([(s * a, u, c - b), (s * a, u, d - b), (s * a, v, d - b), (s * a, v, c - b)], (s, 0, 0))
    y = y1
    while h - y > .2: e = h if h - y < .9 else y + .6; st.course(W1, D1, y, e, core=False); y = e
    return st


TEXT = ["IMP NERVAE TRAIANI CAES AVG GERM P M TR P II COS II PATRIS PATRIAE IVSSV", "P MVMMIVS MVMMIANVS ET P FABIVS TAVRVS IIVIRI MVNIC FL SEGOVIENSIVM", "AQVAM RESTITVERVNT"]


def attic(L):
    """THE BAND OF THE LOST INSCRIPTION: three courses of dressed blocks between two mouldings, and in both faces the sockets that held the gilt bronze letters"""
    st = Stones(3, holes=0, out=.025, soft=.03); d = D2 - .1; h = [0, .2, .67, 1.12, 1.57, 1.77]
    for i, (a, b) in enumerate(zip(h, h[1:])): st.run(L, d + (.3 if i in (0, 4) else 0), a, b, 1.5, ends=True)
    pegs = {"I": "13", "L": "137", "T": "129", "V": "79a", "A": "a13", "M": "1379", "N": "1379", "E": "1379", "R": "1793", "S": "284", "P": "175"}; G = {"1": (0, 0), "3": (1, 0), "7": (0, 1), "9": (1, 1), "a": (.5, .5), "2": (.5, 1), "8": (.5, 0), "4": (.1, .6), "5": (.8, .7), "6": (.9, .4)}
    q = random.Random(8); m = st.hole; w = d / 2 + .012
    for row, t in enumerate(TEXT):
        y = (1.23, .77, .31)[row]; n = len(t); W = min(L - 1.2, n * .27); u0 = (L - W) / 2
        for s in (1, -1):
            for i, ch in enumerate(t):
                for k in pegs.get(ch, "28") if ch != " " else "":
                    x = u0 + W * (i + .5) / n; x = x if s > 0 else L - x; a, b = G[k]; X, Yy = x + s * (a - .5) * .13 + q.uniform(-.012, .012), y + b * .22 + q.uniform(-.012, .012); c = .013; o = len(m.V)
                    m.V += [(X - s * c, Yy - c, s * w), (X + s * c, Yy - c, s * w), (X + s * c, Yy + c, s * w), (X - s * c, Yy + c, s * w)]; m.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    return st


def virgin():
    """the resin copy (2019) of the Virgin that stands in the niche towards the Azoguejo: crowned, the Child on her arm"""
    m = M3(); m.lathe([(.25, 0), (.27, .1), (.22, .4), (.19, .75), (.17, .9), (.13, 1.05), (.07, 1.1)], 10); m.lathe([(.05, 1.08), (.085, 1.14), (.095, 1.22), (.07, 1.31), (.0, 1.34)], 8); m.lathe([(.09, 1.29), (.115, 1.4), (.0, 1.33)], 8)
    m.lathe([(.08, .78), (.1, .9), (.07, 1.02), (.03, 1.05)], 7, x=.17, z=.1); m.lathe([(.02, 1.03), (.06, 1.08), (.05, 1.15), (0, 1.18)], 7, x=.17, z=.11); m.beam((-.17, .95, .03), (-.1, .78, .2), .09, .09); return m


def build(Y, ground):
    q = Aqueduct(Y, ground); seg = {}
    # the double stretch: eleven bays from the wall to the bend, thirty-three to the Plaza de Diaz Sanz
    fw = along(B, BEND); fe = along(BEND, C); L1, L2 = S[2] - S[1], S[3] - S[2]; p1, p2 = L1 / 11, L2 / 33
    for i in range(11): q.bay(fw, p1 * (i + .5), p1, TOP(S[1] + p1 * (i + .5)), True)
    for i in range(1, 12): q.pier(fw if i < 11 else fe, p1 * i if i < 11 else 0, p1, TOP(S[1] + p1 * i), True, raised=ATT if i == 11 else 0)
    for i in range(33): q.bay(fe, p2 * (i + .5), p2, TOP(S[2] + p2 * (i + .5)), True)
    for i in range(1, 33): q.pier(fe, p2 * i, p2, TOP(S[2] + p2 * i), True, raised=ATT if i < 4 else 0, niche=i == 2)
    y = TOP(S[2] + p2 * 1.5) + DECK; L = 3 * p2 + W1 + .5; attic(L).put(Y, "inscription", [fe.place(-(W1 + .5) / 2, y - .02, 0)], about="the attic over the three highest arches: the text, after the sockets (G. Alfoldy 1992): " + " / ".join(TEXT) + "; the letters are lost, the reading is debated")
    Y.put("statue", "Virgin in the niche", virgin(), [fe.place(p2 * 2, y + ATT + PL + .1, .66)], "a copy of 2019; the niche on the other side, once Saint Sebastian's (and before both, by tradition, Hercules'), is empty")
    # the single stretches
    fs = along(C, D_); L3 = S[4] - S[3]; p3 = L3 / 44; fs2 = along(D_, E_); L4 = S[5] - S[4]; p4 = L4 / 25; f1 = along(E_, H_); p5 = 6.0
    for i in range(44):
        q.bay(fs, p3 * (i + .5), p3, TOP(S[3] + p3 * (i + .5)), False, late=i >= 8)      # (36 rebuilt about 1484-89: which they are is inferred)
    for i in range(25):
        q.bay(fs2, p4 * (i + .5), p4, TOP(S[4] + p4 * (i + .5)), False, r=RD)
    for i in range(6):
        q.bay(f1, p5 * (i + .5) + .9, p5, TOP(S[5] + p5 * (i + .5)), False)
    # the four behind the town wall
    f0 = along(A, B); L0 = S[1]; p0 = 6.0; x0 = L0 - 4 * p0 - 1.9
    for i in range(4): q.bay(f0, x0 + p0 * (i + .5), p0, TOP(x0 + p0 * (i + .5)), False)
    for f, n, p, o, s0, late, r in ((fs, 44, p3, 0, S[3], 9, R1), (fs2, 25, p4, 0, S[4], 99, RD), (f1, 6, p5, .9, S[5], 99, R1), (f0, 4, p0, x0, 0, 99, R1)):
        for i in range(n + 1): q.pier(f, o + p * i, p, TOP(s0 + o + p * i), False, late=i >= late, r=r, bare=i in (0, n))
    for f, x, p, s in ((fw, 0, p1, S[1]), (fe, L2, p2, S[3])): q.pier(f, x, p, TOP(s), True, bare=True)      # (the haunches against the corners)
    # the corners, broad piers from the ground to the coping, and the lengths of plain wall at both ends
    def corner(P, f, s, w, d, yaw=0, lo=None):
        t = TOP(s) - CH - COPE; g = min(ground(P[0] + a, P[1] + b) for a in (-1.5, 1.5) for b in (-1.5, 1.5)) - .1; F = Frame(P[0], P[1], f.yaw + yaw); q.courses(F, 0, w, d, t, lo or g, "corner pier", size=1.05)
        Stones(41, holes=0).course(w + .3, d + .3, 0, COPE).put(Y, "corner coping", [F.place(0, t, 0)]); Y.put("lime bed", "corner channel", M3().block(-w / 2 + .3, w / 2 - .3, -d / 2 + .35, d / 2 - .35, 0, CH - .1), [F.place(0, t + COPE, 0)])
    half = lambda a, b: math.atan2(math.sin(b.yaw - a.yaw), math.cos(b.yaw - a.yaw)) / 2
    corner(C, fe, S[3], 2.5, 2.9, half(fe, fs)); corner(D_, fs, S[4], 2.1, 2.3, half(fs, fs2)); corner(E_, fs2, S[5], 2.1, 2.2, half(fs2, f1)); corner(B, f0, S[1], 3.6, 2.7, half(f0, fw))
    def wall(f, a, b, s0, name, step=4.0):
        n = max(1, round((b - a) / step)); p = (b - a) / n
        for i in range(n):
            x = a + p * i; t = TOP(s0 + x + p / 2); X, Z = f.pt(x + p / 2, 0); g = min(ground(*f.pt(x + u, v)) for u in (0, p) for v in (-1, 1)) - .1; v = i % 3
            y = t - CH - COPE; q.lay("coping", (round(p, 2), v), lambda: coping(p, v), f.place(x, y, 0)); q.lay("channel", (round(p, 2), v), lambda: channel(p, v), f.place(x, y + COPE, 0))
            while y - g > .25: h = .6 if y - g > .9 else r4(math.ceil((y - g) / .16) * .16); q.lay(name, (round(p, 2), h, v), lambda h=h, v=v: Stones(61 + v + int(h * 100), holes=.2).run(p, D1, 0, h, 1.15), f.place(x, y - h, 0)); y -= h; v = (v + 1) % 3
    wall(f1, 6 * p5 + .9, S[6] - S[5] - 3.2, S[5], "low wall"); wall(f0, 1.0, x0, 0, "low wall")
    q.done(); print("arches: single", q.count[0], "double", q.count[2], "in all", q.count[0] + 2 * q.count[2]); return q


ATT = 1.75
if __name__ == "__main__":
    import segovia_site as site, segovia_paint as paint
    Y = Yard(); g = site.ground(LINE); build(Y, g.y); extra = site.build(Y, g, TOP)
    Y.flush(); paint.write(Y, g, extra)
