"""THE FRONT OF THE PALAZZO POLI (trevi.py): Salvi's triumphal arch -- four giant Corinthian columns before the middle, pilasters before the wings, the coffered
niche on its Ionic columns, niches, reliefs, windows, the attic with the inscription, the seasons, the papal arms with two Fames, the balustrade.
Widths and heights are read off rectified photographs against OpenStreetMap's 49.7 m."""
from trevi_kit import *
from trevi_clay import A, Clay, curve, kept, leaf, merge, rot, turned, unit
from segovia_kit import flat
import inspect

COLS = (-10.4, -4.95, 4.95, 10.4); PIL = (15.05, 19.35, 23.8); BAYS = (12.9, 17.2, 21.5); NW = 3.45; RD = 2.65; SPR = 13.35
ZW, ZC, ZK = .0, .75, 2.5                                 # the wings' wall, the middle's, the front of what stands forward with the columns
CZ = 1.72                                                 # the columns' middle line


def sweep(m, P, prof, y=0, side=1):
    """a moulding (e out, y up) along an open line P seen from its right hand, mitred at its corners"""
    n = len(P); N = []
    for i in range(n):
        d = [unit(A(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1])) for j in (i - 1, i) if 0 <= j < n - 1]; v = [A(-a[1], a[0]) * side for a in d]
        N.append(v[0] if len(v) == 1 else (v[0] + v[1]) / max(.3, 1 + v[0] @ v[1]))
    o = len(m.V); k = len(prof); m.V += [(P[i][0] + N[i][0] * e, y + h, P[i][1] + N[i][1] * e) for i in range(n) for e, h in prof]
    for i in range(n - 1):
        for j in range(k - 1): a, b, c, d = o + i * k + j, o + (i + 1) * k + j, o + (i + 1) * k + j + 1, o + i * k + j + 1; m.F += [(a, b, c), (a, c, d)] if side > 0 else [(a, c, b), (a, d, c)]
    return m


def broken(w, c, k, half=.86, end=24.87):
    """the line of the front from left to right: wings at w, the middle at c, the columns' blocks at k"""
    P = [(-end, w), (-11.55, w), (-11.55, c)]
    for x in COLS: P += [(max(x - half, -11.5), c), (max(x - half, -11.5), k), (min(x + half, 11.5), k), (min(x + half, 11.5), c)]
    return P + [(11.55, c), (11.55, w), (end, w)]


# ---- letters ----------------------------------------------------------------------------------------------------------
T_, N_ = .13, .065      # (thick and thin strokes of a letter one high)
def _letters():
    v = lambda x, w=T_: [("l", x, 0, x, 1, w), ("s", x, 0, w), ("s", x, 1, w)]; h = lambda x0, x1, y, w=N_: [("l", x0, y, x1, y, w)]; arc = lambda cx, cy, rx, ry, a, b: [("a", cx, cy, rx, ry, a, b)]
    return {"A": (.8, [("l", .06, 0, .4, 1, N_), ("l", .4, 1, .74, 0, T_), ("s", .06, 0, N_), ("s", .74, 0, T_)] + h(.18, .6, .34)), "B": (.62, v(.12) + h(.1, .32, .97) + h(.1, .34, .53) + h(.1, .34, .03) + arc(.3, .75, .2, .22, -90, 90) + arc(.32, .28, .24, .25, -90, 90)), "C": (.8, arc(.45, .5, .38, .47, 45, 315)), "D": (.82, v(.12) + h(.1, .36, .97) + h(.1, .36, .03) + arc(.34, .5, .38, .47, -90, 90)),
            "E": (.56, v(.12) + h(.12, .5, .97) + h(.12, .44, .52) + h(.12, .52, .03)), "F": (.54, v(.12) + h(.12, .5, .97) + h(.12, .44, .52)), "G": (.84, arc(.45, .5, .38, .47, 45, 310) + [("l", .72, .08, .72, .46, T_)]), "H": (.82, v(.12) + v(.7) + h(.12, .7, .52)), "I": (.26, v(.13)), "L": (.54, v(.12) + h(.12, .52, .03)), "M": (.95, [("l", .1, 0, .2, 1, N_), ("l", .2, 1, .48, .08, T_), ("l", .48, .08, .76, 1, N_), ("l", .76, 1, .86, 0, T_), ("s", .1, 0, N_), ("s", .86, 0, T_)]),
            "N": (.82, [("l", .12, 0, .12, 1, N_), ("l", .12, 1, .7, 0, T_), ("l", .7, 0, .7, 1, N_), ("s", .12, 0, N_), ("s", .7, 1, N_)]), "O": (.9, arc(.45, .5, .38, .47, 0, 360)), "P": (.6, v(.12) + h(.1, .32, .97) + h(.1, .32, .47) + arc(.3, .72, .23, .25, -90, 90)), "Q": (.92, arc(.45, .5, .38, .47, 0, 360) + [("l", .5, .1, .92, -.16, T_)]), "R": (.7, v(.12) + h(.1, .32, .97) + h(.1, .32, .47) + arc(.3, .72, .23, .25, -90, 90) + [("l", .34, .48, .64, 0, T_)]),
            "S": (.54, arc(.27, .74, .18, .22, 40, 270) + arc(.27, .27, .2, .25, -140, 90)), "T": (.68, v(.34)[:2] + h(.03, .65, .97)), "V": (.78, [("l", .06, 1, .39, 0, T_), ("l", .39, 0, .72, 1, N_), ("s", .06, 1, T_), ("s", .72, 1, N_)]), "X": (.76, [("l", .08, 1, .68, 0, T_), ("l", .08, 0, .68, 1, N_)]), ".": (.3, [("l", .1, .5, .2, .5, .1)]), " ": (.34, [])}
LET = _letters()


def lettering(text, h, gap=.12, width=None, fine=True):
    """Roman capitals, thick and thin, their middle at x = 0 and foot at y = 0, in the plane z = 0"""
    m = M3(); x = 0; g = gap; sx = 1
    if width:      # (set wide where there is room, the letters drawn narrower where there is not)
        w0 = sum(LET[c][0] for c in text); g = min(.5, (width / h - w0) / max(1, len(text) - 1))
        if g < .13: sx = width / h / (w0 + .13 * (len(text) - 1)); g = .13
    def quad(a, b, w):
        d = unit(A(b[0] - a[0], b[1] - a[1])); n = (-d[1] * w / 2, d[0] * w / 2); o = len(m.V); m.V += [((x + p[0] + s * n[0]) * h, (p[1] + s * n[1]) * h, 0) for p, s in ((a, -1), (b, -1), (b, 1), (a, 1))]; m.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    for ch in text:
        w, S = LET[ch]
        for s in S:
            if s[0] == "l": quad((s[1], s[2]), (s[3], s[4]), s[5])
            elif s[0] == "s":
                if fine: quad((s[1] - s[3] * .5 - .05, .02 if s[2] == 0 else .98), (s[1] + s[3] * .5 + .05, .02 if s[2] == 0 else .98), .04)
            else:
                _, cx, cy, rx, ry, a, b = s; k = max(3, round(abs(b - a) / (36 if fine else 50))); L = [math.radians(a + (b - a) * i / k) for i in range(k + 1)]; o = len(m.V)
                for t in L: th = N_ + (T_ - N_) * abs(math.cos(t)); m.V += [((x + cx + (rx + f * th / 2) * math.cos(t)) * h, (cy + (ry + f * th / 2) * math.sin(t)) * h, 0) for f in (-1, 1)]
                for i in range(k): q = o + 2 * i; m.F += [(q, q + 1, q + 3), (q, q + 3, q + 2)]
        x += w + g
    c = (x - g) * h / 2; m.V = [((a - c) * sx, b, z) for a, b, z in m.V]; return m


# ---- orders -----------------------------------------------------------------------------------------------------------
def acanthus(p, d, H, w, out):
    """one leaf: up the bell, its tip curling forward"""
    up = A(0, 1, 0); p = A(*p); return leaf([p, p + up * H * .45 + d * out * .12, p + up * H * .82 + d * out * .38, p + up * H * .98 + d * out * .8, p + up * H * .86 + d * out], [w * .8, w * 1.05, w * .95, w * .6, w * .15], d, .03, 1)


def scroll(p, d, r, w, turns=1.6, n=9):
    """a volute at p in the plane of d and the upright"""
    s = np.cross((0, 1, 0), d); P = [A(*p) + (A(*d) * math.cos(t) + A(0, 1, 0) * math.sin(t)) * r * (1 - .78 * i / (n - 1)) for i, t in enumerate(np.linspace(2.6, 2.6 - turns * 2 * PI, n))]; m = M3(); m.rings([[tuple(q + s * a * w / 2 + (unit(q - A(*p))) * b * r * .17) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q in P]); return np.array(m.V), np.array(m.F)


def corinthian(r, H, flat_=False):
    """a capital r wide at its neck and H high: two rows of acanthus, corner volutes, a hollowed abacus with its flower; `flat_`: a pilaster's, half as deep as wide"""
    out = []; c = M3(); ab = 1.42
    if not flat_:
        c.lathe([(r * 1.0, 0), (r * 1.12, .04), (r * 1.12, .1), (r * .98, .14), (r * .95, H * .5), (r * 1.12, H * .82), (r * 1.2, H * .88)], 14); P = []
        for k in range(4):
            a = k * PI / 2
            for t in (-.92, -.5, 0, .5, .92): z = r * ab * (1 - .2 * (1 - t * t)); P.append((t * r * ab * math.cos(a) + z * math.sin(a), -t * r * ab * math.sin(a) + z * math.cos(a)))
        c.rings([[(x * f, y, z * f) for x, z in P] for y, f in ((H * .87, .93), (H * .93, .97), (H * .94, 1.03), (H, 1.03))]); out.append((np.array(c.V), np.array(c.F)))
        for i in range(8): a = i * PI / 4; d = A(math.sin(a), 0, math.cos(a)); out.append(acanthus(d * r * .98 + A(0, .1, 0), d, H * .42, r * .74, r * .34)); a += PI / 8; d = A(math.sin(a), 0, math.cos(a)); out.append(acanthus(d * r * .98 + A(0, .14, 0), d, H * .66, r * .7, r * .44))
        for i in range(4): a = i * PI / 2 + PI / 4; d = A(math.sin(a), 0, math.cos(a)); out.append(scroll(d * r * 1.42 + A(0, H * .76, 0), d, r * .27, r * .24)); a -= PI / 4; d = A(math.sin(a), 0, math.cos(a)); f = Clay().ell(d * r * 1.17 + A(0, H * .93, 0), (r * .2, r * .18, r * .2)); out.append(f.skin(r * .13)); s = np.cross((0, 1, 0), d); out += [scroll(d * r * 1.1 + s * j * r * .3 + A(0, H * .72, 0), s * j, r * .17, r * .14, 1.2, 7) for j in (-1, 1)]
    else:
        w = r; dp = .32; c.rings([[(x * w * f, y, z * dp * g) for x, z in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, f, g in ((0, 1, 1), (.04, 1.05, 1.2), (.1, 1.05, 1.2), (.14, .97, 1), (H * .5, .97, 1), (H * .86, 1.12, 1.25))])
        P = [(-1.38, 0), (1.38, 0), (1.36, 1.75), (.6, 1.4), (0, 1.32), (-.6, 1.4), (-1.36, 1.75)]; c.rings([[(x * w * f, y, z * dp * f) for x, z in P] for y, f in ((H * .87, .95), (H * .93, .97), (H * .94, 1.03), (H, 1.03))]); out.append((np.array(c.V), np.array(c.F))); F = A(0, 0, 1)
        out += [acanthus((x * w, .1, dp), F, H * .42, w * .58, .24) for x in (-.72, 0, .72)] + [acanthus((x * w, .14, dp), F, H * .66, w * .56, .3) for x in (-.37, .37)] + [acanthus((s * w * .97, .1, dp * .5), A(s, 0, 0), H * .42, .36, .2) for s in (-1, 1)]
        for s in (-1, 1): d = unit(A(s, 0, .75)); out.append(scroll((s * w * 1.22, H * .76, dp * 1.3), d, w * .27, w * .24)); out.append(scroll((s * w * .32, H * .72, dp * 1.3), A(s, 0, 0), w * .17, w * .14, 1.2, 7))
        out.append(Clay().ell((0, H * .93, dp * 1.45), (w * .2, w * .17, w * .17)).skin(w * .13))
    return merge(out)


def ionic(r, H):
    """Scamozzi's Ionic: four volutes turned to the corners, a festoon between them"""
    c = M3(); c.lathe([(r, 0), (r * 1.1, .03), (r * 1.1, .07), (r, .1), (r, H * .45), (r * 1.25, H * .72), (r * 1.25, H * .8)], 14); P = [(math.sin(a) * f, math.cos(a) * f) for k in range(4) for a, f in ((k * PI / 2 - .7, r * 1.75), (k * PI / 2, r * 1.2), (k * PI / 2 + .7, r * 1.75))]; c.rings([[(x * f, y, z * f) for x, z in P] for y, f in ((H * .8, .95), (H * .9, .97), (H, 1.04))]); out = [(np.array(c.V), np.array(c.F))]
    for i in range(4): a = i * PI / 2 + PI / 4; d = A(math.sin(a), 0, math.cos(a)); out.append(scroll(d * r * 1.5 + A(0, H * .52, 0), d, r * .46, r * .34, 1.8, 11)); a -= PI / 4; d = A(math.sin(a), 0, math.cos(a)); s = np.cross((0, 1, 0), d); g = M3(); g.rings([[tuple(d * r * (1.22 + .1 * math.cos(b)) + s * t * r * .95 + A(0, H * (.42 - .34 * (1 - t * t)) + r * .1 * math.sin(b), 0)) for b in (.5, 2.1, 3.7, 5.3)] for t in (-1, -.5, 0, .5, 1)]); out.append((np.array(g.V), np.array(g.F)))
    return merge(out)


BASE = lambda r, h: [(r * 1.38, 0), (r * 1.42, h * .1), (r * 1.42, h * .28), (r * 1.34, h * .4), (r * 1.18, h * .45), (r * 1.13, h * .55), (r * 1.2, h * .66), (r * 1.27, h * .74), (r * 1.27, h * .84), (r * 1.15, h * .92), (r * 1.06, h * .95), (r * 1.03, h)]
SHAFT = lambda r, y0, y1: [(r * (1 - .15 * max(0, (t - .3) / .7) ** 1.6), y0 + (y1 - y0) * t) for t in (0, .33, .5, .67, .84, 1)]


# ---- the pieces ---------------------------------------------------------------------------------------------------------
def baluster(h, r): return M3().lathe([(r * .9, 0), (r * .9, h * .1), (r * .5, h * .16), (r, h * .36), (r * .42, h * .74), (r * .8, h * .88), (r * .8, h)], 6)


def balustrade(Y, fr, x0, x1, y, h, name, role="travertine", piers=(), d=.3, pitch=.3):
    """a run of balusters between a foot and a rail"""
    m = M3().block(x0, x1, -d / 2, d / 2, y, y + h * .14).block(x0, x1, -d / 2 - .03, d / 2 + .03, y + h * .84, y + h)
    for p in piers: m.block(p - .28, p + .28, -d / 2 - .05, d / 2 + .05, y, y + h + .06)
    Y.put(role, f"{name} rails", m, [fr.place()]); E = [x0, *[v for p in sorted(piers) for v in (p - .28, p + .28)], x1]
    for a, b in zip(E[::2], E[1::2]):
        n = max(1, round((b - a) / pitch))
        if b - a > .3: [Y.share(role, "balusters", r4(h), lambda: baluster(h * .7, .085 * min(1.2, h / .9)), fr.place(a + (b - a) * (i + .5) / n, y + h * .14, 0)) for i in range(n)]


def frame_(m, w, y0, y1, t=.2, d=.12, z=0, sill=False):
    """an architrave round an opening, its foot open unless `sill`"""
    P = [(-w / 2, y0), (-w / 2, y1), (w / 2, y1), (w / 2, y0)]
    for a, dd, b in ((0, d * .6, t * .55), (t * .55, d, t)): m.strip([(-w / 2 - b, y0), (-w / 2 - b, y1 + b), (w / 2 + b, y1 + b), (w / 2 + b, y0)], [(-w / 2 - a, y0), (-w / 2 - a, y1 + a), (w / 2 + a, y1 + a), (w / 2 + a, y0)], z, z + dd)
    if sill: m.block(-w / 2 - t - .06, w / 2 + t + .06, z, z + d + .08, y0 - .16, y0)
    return m


def window_low():
    """the lower windows: architrave, frieze, a triangular pediment"""
    m = frame_(M3(), 1.3, 0, 2.95, .22, .13); m.block(-.9, .9, 0, .1, 3.17, 3.42); m.block(-1.0, 1.0, 0, .3, 3.42, 3.52); m.strip([(-1.08, 3.6), (0, 4.16), (1.08, 3.6)], [(-1.08, 3.52), (0, 4.02), (1.08, 3.52)], 0, .36); m.strip([(-.95, 3.55), (0, 4.03), (.95, 3.55)], [(-.95, 3.51), (0, 3.51), (.95, 3.51)], 0, .1)
    for s in (-1, 1): m.block(s * .86 - .1, s * .86 + .1, 0, .22, 3.02, 3.42)
    return m


def window_up():
    m = frame_(M3(), 1.25, 0, 2.3, .2, .12); m.block(-.92, .92, 0, .24, 2.52, 2.62); a = [(1.0 * math.sin(t), 2.62 + .42 * math.cos(t) - .12) for t in np.linspace(-1.28, 1.28, 9)]; m.strip([(x, y + .1) for x, y in a], a, 0, .32); m.strip(a, [(x, 2.6) for x, y in a], 0, .08); return m


def balcony(y=0.0, d=.75, w=2.1):
    """a balcony's slab on two scrolled brackets"""
    m = M3().block(-w / 2, w / 2, 0, d, -.16, 0).block(-w / 2 + .05, w / 2 - .05, 0, d - .06, -.24, -.16)
    for s in (-1, 1): p = s * .78; m.rings([[(p - .11, y_, z_) for y_, z_ in q] for q in [[(-.24, .05), (-.24, d - .1), (-.42, d - .16), (-.55, .3), (-.8, .16), (-.8, .05)]]] + [[(p + .11, y_, z_) for y_, z_ in [(-.24, .05), (-.24, d - .1), (-.42, d - .16), (-.55, .3), (-.8, .16), (-.8, .05)]]])
    return m


def dome():
    """the half dome, cut into lozenges, a flower in each"""
    m = M3(); I, J = 20, 9; R = RD
    def at(i, j, r): u = PI * min(max(i, 0), I) / I; v = PI / 2 * min(max(j, 0), J) / J * .985; return (-r * math.cos(u) * math.cos(v), SPR + r * math.sin(v), .15 - r * math.sin(u) * math.cos(v))
    for j in range(0, J + 1):
        for i in range(0, I + 1):
            if (i + j) % 2: continue
            C = [(i - 1, j), (i, j - 1), (i + 1, j), (i, j + 1)]; ring = lambda f, r: [at(min(max(i + (a - i) * f, 0), I), min(max(j + (b - j) * f, 0), J), r) for a, b in C]; m.rings([ring(1, R), ring(.8, R), ring(.66, R + .1), ring(.02, R + .1)], caps=False)
            if 0 < i < I and 0 < j < J - 1: o = len(m.V); P = ring(.36, R + .09); q = at(i, j, R - .0); m.V += P + [q]; m.F += [(o + k, o + (k + 1) % 4, o + 4) for k in range(4)]
    # (every face turned to look at the middle)
    V = np.array(m.V); T = np.array(m.F); a, b, c = V[T].transpose(1, 0, 2); n = np.cross(b - a, c - a); k = np.einsum("ij,ij->i", n, (0, SPR, .15) - a) < 0; T[k] = T[k][:, ::-1]; ok = np.linalg.norm(n, axis=1) > 1e-7; return V, T[ok]


def niche(Y):
    m = M3(); n = 20; Z0 = .15; H = lambda r, y, k: (-r * math.cos(PI * k / n), y, Z0 - r * math.sin(PI * k / n))
    # the round wall behind the columns and its plinth
    w = M3(); o = len(w.V); w.V += [H(NW, y, k) for k in range(n + 1) for y in (ORDER, 11.95)]; w.F += [f for k in range(n) for q in [o + 2 * k] for f in ((q, q + 2, q + 3), (q, q + 3, q + 1))]
    for s in (-1, 1): o = len(w.V); w.V += [(s * NW, y, z) for z in (ZC, Z0) for y in (ORDER, 11.95)]; w.F += [(o, o + 2, o + 3), (o, o + 3, o + 1)] if s < 0 else [(o, o + 3, o + 2), (o, o + 1, o + 3)]
    Y.put("travertine", "niche wall", w)
    # its entablature: straight at the jambs, then round over the four columns
    L = [(-NW - .02, ZC + .02), (-RD, ZC + .02)] + [(-RD * math.cos(PI * k / 24), Z0 - RD * math.sin(PI * k / 24)) for k in range(25)] + [(RD, ZC + .02), (NW + .02, ZC + .02)]
    prof = [(-.6, 0), (.02, 0), (.02, .16), (.05, .16), (.05, .3), (.1, .34), (.02, .36), (.02, .84), (.08, .88), (.1, .98), (.2, 1.0), (.3, 1.1), (.34, 1.18), (.34, 1.26), (.4, 1.4), (-.3, 1.4)]
    Y.put("travertine", "niche entablature", sweep(m, L, prof, 11.95)); Y.put("letters gold", "niche lettering", ring_text("CLEMENTIS XIII PONT MAX OPVS CVM", RD - .03, .3, 12.4, Z0))
    for k in range(1, 48): t = PI * k / 48; Y.share("travertine", "small dentils", 1, lambda: M3().block(-.05, .05, -.02, .1, 0, .12), [r4(-(RD - .08) * math.cos(t)), 12.82, r4(Z0 - (RD - .08) * math.sin(t)), r4(PI / 2 - t)])
    V, T = dome(); Y.put("travertine dark", "coffered half dome", raw((V, T), 4))
    # the front over the impost: a square of wall with the arch cut out, the archivolt with its garland, a shell at the crown
    a = [(-RD * math.cos(PI * k / 24), SPR + RD * math.sin(PI * k / 24)) for k in range(25)]; top = [(max(-NW, min(NW, x * 1.6)), 17.62) for x, y in a]; f = M3().strip([(-NW, 17.62), *top[1:-1], (NW, 17.62)], a, Z0 - .02, ZC)
    for s in (-1, 1): f.tris([(s * NW, SPR, z) for z in (Z0, ZC)] + [(s * RD, SPR, z) for z in (Z0, ZC)] + [(s * NW, 17.62, z) for z in (Z0, ZC)], [(1, 3, 5), (0, 4, 2), (0, 2, 3), (0, 3, 1), (2, 4, 5), (2, 5, 3), (0, 1, 5), (0, 5, 4)])
    Y.put("travertine", "arch over the niche", f); v = M3()
    for r0, r1, d in ((RD, RD + .2, .1), (RD + .2, RD + .58, .05), (RD + .58, RD + .74, .16)): v.strip([(-r1 * math.cos(PI * k / 24), SPR + r1 * math.sin(PI * k / 24)) for k in range(25)], [(-r0 * math.cos(PI * k / 24), SPR + r0 * math.sin(PI * k / 24)) for k in range(25)], ZC - .02, ZC + d)
    Y.put("travertine", "archivolt", v)
    for k in range(1, 25): t = PI * k / 25; Y.share("travertine", "archivolt flowers", 1, lambda: m3(merge([leaf([(0, 0, .02), (.1 * math.cos(b), .1 * math.sin(b), .08), (.17 * math.cos(b), .17 * math.sin(b), .05)], [.04, .12, .03], (0, 0, 1), .02, 1) for b in (0, 1.57, 3.14, 4.71)])), [r4(-(RD + .39) * math.cos(t)), r4(SPR + (RD + .39) * math.sin(t)), ZC + .03, 0])
    sh = Clay(); [sh.cone((0, 15.72, ZC + .08), .07, (.42 * math.sin(b), 15.75 + .42 * math.cos(b), ZC + .26), .085, .02) for b in np.linspace(-1.5, 1.5, 9)]; sh.ell((0, 15.68, ZC + .12), (.2, .11, .12), k=.03); Y.put("travertine", "shell over the arch", raw(sh.skin(.045)))
    r = .335; h = 6.95; q = m3(merge([(np.array(b.V), np.array(b.F)) for b in [M3().block(-.52, .52, -.52, .52, 0, .42).lathe([(a_, .42 + b_) for a_, b_ in BASE(r, .3)], 20).lathe(SHAFT(r, .72, h - .62), 20)]]))
    cap = ionic(r * .87, .62)
    for x, z in ((-2.98, .32), (2.98, .32), (-2.0, -1.95), (2.0, -1.95)): a_ = math.atan2(-x, 2.2) if z < 0 else 0; Y.share("travertine smooth", "ionic columns", 1, lambda: q, [x, ORDER, z, r4(a_)]); Y.share("travertine", "ionic capitals", 1, lambda: m3(cap), [x, r4(ORDER + h - .62), z, r4(a_)])
    Y.put("travertine flags", "niche floor", flat([(-NW, ZC), *[(-NW * math.cos(PI * k / 12), Z0 - NW * math.sin(PI * k / 12)) for k in range(13)], (NW, ZC)][::-1], ORDER - .3, ORDER))


def ring_text(text, r, h, y, z0):
    """a line of letters bent round the inside of the niche"""
    m = lettering(text, h, .16); m.V = [(r * math.sin(x / r), y + v, z0 - r * math.cos(x / r)) for x, v, _ in m.V]; return m


def arms():
    """the arms of Clement XII Corsini: a shield with a bend on bars, under the tiara and the crossed keys, in scrolls and palms"""
    c = Clay(); K = 0; Z = .0; ov = lambda s, t: (1.18 * s * (math.sin(t)) * (1 - .1 * math.cos(t)), 2.15 + 1.5 * -math.cos(t)); c.ell((0, 2.2, Z), (1.12, 1.45, .3), k=.05)
    c.chain([(*ov(1, t), Z + .12) for t in np.linspace(0, 2 * PI, 25)], .13, .03)
    for i in range(-3, 4): y = 2.2 + i * .38; w = 1.0 * math.sqrt(max(0, 1 - ((y - 2.2) / 1.45) ** 2)); c.cone((-w, y + .12, Z + .3 * math.sqrt(1 - (i * .38 / 1.45) ** 2) * .55), .07, (w, y - .12, Z + .3 * math.sqrt(1 - (i * .38 / 1.45) ** 2) * .55), .07, .02).cone((-w * .5, y + .06, Z + .3), .07, (w * .5, y - .06, Z + .3), .07, .02) if i % 2 else None
    c.chain([(-.72, 3.1, Z + .2), (0, 2.2, Z + .36), (.72, 1.3, Z + .2)], .13, .02, flat=((0, 0, 1), 1.6))
    for s in (-1, 1):
        for p, r, d in (((1.25, .95), .34, 1), ((1.42, 3.2), .3, -1), ((.62, .42), .26, 1)): c.chain([(s * (p[0] + r * (1 - i / 13) * math.cos(d * i * .62 + 1)), p[1] + r * (1 - i / 13) * math.sin(d * i * .62 + 1), Z + .1 + .012 * i) for i in range(12)], np.linspace(.12, .07, 12), .02)
        c.chain([(s * 1.2, 1.3, Z), (s * 1.55, 2.1, Z + .05), (s * 1.3, 3.0, Z)], [.12, .1, .12], .03); c.chain([(s * .2, 3.55, Z - .1), (s * 1.15, 4.5, Z - .05)], .075, .02); c.chain([(s * (1.25 + .2 * math.cos(b)), 4.62 + .2 * math.sin(b), Z - .05) for b in np.linspace(0, 6.28, 9)], .06, .02); c.cone((s * .55, 3.85, Z - .05), .06, (s * .3, 4.12, Z - .05), .06, .02)      # (keys)
    c.chain([(0, 3.7, Z), (0, 4.0, Z), (0, 4.45, Z), (0, 4.85, Z), (0, 5.1, Z)], [.44, .5, .46, .33, .16], .05, n=9); [c.chain([(R * math.cos(b), y, Z + R * math.sin(b)) for b in np.linspace(0, 6.283, 17)], .055, .02) for R, y in ((.52, 3.95), (.51, 4.33), (.42, 4.68))]
    for R, y in ((.54, 4.05), (.52, 4.43), (.43, 4.77)): [c.ell((R * math.cos(b), y, Z + R * math.sin(b)), (.05, .1, .05), k=.02) for b in np.linspace(0, 5.6, 9)]
    c.ball((0, 5.25, Z), .1, .02).cone((0, 5.3, Z), .035, (0, 5.62, Z), .035, .01).cone((-.12, 5.48, Z), .035, (.12, 5.48, Z), .035, .01)
    out = [thin(*c.skin(.05), 6500)]
    for s in (-1, 1):
        for i in range(9): b = .35 + i * .17; out.append(leaf([(s * .7, .7, Z - .15), (s * (.7 + 1.3 * math.cos(b)), .7 + 1.5 * math.sin(b), Z - .2), (s * (.7 + 1.75 * math.cos(b - .12)), .7 + 2.3 * math.sin(b - .12), Z - .1)], [.1, .26, .03], (0, 0, 1), .03, 1, 6))
    return merge(out)


def garland(L, sag, r):
    """a festoon of fruit hung between two points L apart"""
    c = Clay(); q = random.Random(3); n = max(9, int(L / .17))
    for i in range(n + 1): t = i / n * 2 - 1; w = r * (1.25 - .55 * abs(t)); [c.ball((t * L / 2 + q.uniform(-.4, .4) * r, -sag * (1 - t * t) + q.uniform(-.6, .6) * w, q.uniform(.1, .9) * w), w * .62, .01) for _ in range(2)]
    for s in (-1, 1): c.cone((s * L / 2, .06, .05), r * .6, (s * L / 2, -sag * .9, .05), r * .25, .02).ball((s * L / 2, .05, .08), r * .8, .01)
    m = c.skin(r * .42); return thin(*m, int(L * 260)) if len(m[1]) > L * 260 else m


# ---- all of it --------------------------------------------------------------------------------------------------------
def build(Y):
    import trevi_figures as fg, trevi_clay; figs = inspect.getsource(trevi_clay) + inspect.getsource(fg)
    LX, RX = -24.87, 24.88
    # the podium: rusticated courses, its plinths under the columns
    P = broken(ZW + .5, ZC + .35, ZK + .1, .98); prof = [(.12, 0), (.12, .55), (.04, .6)] + [q for i in range(5) for y in [.6 + .74 * i] for q in ((.04, y), (.04, y + .7), (.0, y + .72), (.0, y + .74))] + [(.02, 4.3), (.02, 4.42), (.1, 4.5), (.22, 4.6), (.26, 4.7), (.26, 4.8), (.06, 4.98), (-.6, 5.0)]
    Y.put("travertine", "podium", sweep(M3(), P, prof, 0))
    for x in COLS: Y.put("travertine", "podium tops", M3().block(x - .97, x + .97, ZC, ZK + .1, 4.9, ORDER))
    Y.put("travertine", "podium top of the middle", M3().block(-11.55, -NW, ZC - .05, ZC + .36, 4.9, ORDER).block(NW, 11.55, ZC - .05, ZC + .36, 4.9, ORDER))
    # the columns and the pilasters
    r = .66; h = CAP - ORDER; hc = 1.62; col = lambda: M3().block(-.98, .98, -.98, .98, 0, .26).lathe([(a, .26 + b) for a, b in BASE(r, .5)], 28).lathe(SHAFT(r, .76, h - hc), 28); cap = kept("cap", figs + inspect.getsource(corinthian) + inspect.getsource(acanthus) + inspect.getsource(scroll), lambda: corinthian(.565, hc)); capf = kept("capf", figs + inspect.getsource(corinthian) + inspect.getsource(acanthus) + inspect.getsource(scroll), lambda: corinthian(.6, hc, True))
    for x in COLS: Y.share("travertine smooth", "giant columns", 1, col, [x, ORDER, CZ, 0]); Y.share("travertine", "corinthian capitals", 1, lambda: m3(cap), [x, r4(CAP - hc), CZ, 0])
    def pil(d):
        def f(): m = M3(); m.rings([[(s * (.66 + e), y, z) for s, z in ((-1, 0), (1, 0))] + [(s * (.66 + e), y, d + e) for s in (1, -1)] for y, e in ((0, .2), (.26, .2), (.26, .16), (.38, .19), (.5, .12), (.58, .05), (.66, .1), (.74, .02), (.76, 0), (h - hc, -.05))]); return m
        return f
    for x in PIL:
        for s in (-1, 1): Y.share("travertine smooth", "giant pilasters", 1, pil(.32), [s * x, ORDER, ZW, 0]); Y.share("travertine", "pilaster capitals", 1, lambda: m3(capf), [s * x, r4(CAP - hc), ZW, 0])
    for x in COLS: Y.share("travertine smooth", "pilasters behind the columns", 1, pil(.2), [x, ORDER, ZC, 0])
    for s, x in ((-1, LX), (1, RX)): Y.share("travertine smooth", "return pilasters", 1, pil(.12), [x, ORDER, -.66, s * PI / 2])
    # the wings' foot under the pilasters stands on the podium's top
    for s in (-1, 1): Y.put("travertine", "podium top of the wings", M3().block(*sorted((s * 11.55, s * 24.87)), -.05, ZW + .5, 4.9, ORDER))
    # the entablature
    P = broken(ZW + .34, ZC + .22, ZK - .12, .72); prof = [(-.35, 0), (0, 0), (0, .24), (.03, .25), (.03, .54), (.06, .56), (.12, .66), (.12, .7), (.0, .72), (.0, 1.52), (.05, 1.56), (.12, 1.66), (.12, 1.92), (.2, 1.97), (.3, 2.02), (.3, 2.2), (.78, 2.24), (.8, 2.48), (.84, 2.52), (.96, 2.78), (.98, 2.88), (-.6, 2.9)]
    Y.put("travertine", "giant entablature", sweep(M3(), P, prof, CAP))
    for i, x in enumerate(COLS): Y.put("travertine", "entablature blocks", M3().block(x - .7, x + .7, ZC, ZK - .14, CAP, CAP + 2.86))
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        L = math.dist((x0, z0), (x1, z1)); f = along((x0, z0), (x1, z1))
        for pitch, w, d, a, hh, nm in ((.4, .23, .13, 1.68, .24, "dentils"), (.86, .3, .42, 2.03, .2, "modillions")):
            n = max(1, round(L / pitch)) if L > .5 else 0
            for i in range(n): X, Z = f.pt(L * (i + .5) / n, .12 if nm == "dentils" else .3); Y.share("travertine", nm, 1, lambda w=w, d=d, hh=hh: M3().block(-w / 2, w / 2, -.05, d, 0, hh), [r4(X), r4(CAP + a), r4(Z), r4(f.yaw)])
    zf = ZC + .22 + .012
    for t, x, w in (("PERFECIT", -7.68, 3.5), ("BENEDICTVS XIV", 0, 7.6), ("PON . MAX", 7.68, 3.4)): Y.put("letters bronze", "frieze lettering", lettering(t, .5, width=w), [[x, r4(CAP + .86), r4(zf), 0]])
    # the middle's bays: niches, their frames, the band, the reliefs
    fr = lambda x, z=ZC: Frame(x, z)
    m = M3(); frame_(m, 2.5, 6.05, 11.75, .2, .12); m.block(-1.5, 1.5, 0, .3, 5.8, 6.05); b = M3(); [b.block(-1.95, 1.95, 0, d, y0, y1) for y0, y1, d in ((12.0, 12.16, .1), (12.16, 12.3, .16), (13.06, 13.22, .14), (13.22, 13.36, .24))]; b.block(-1.95, 1.95, 0, .06, 12.3, 13.06); q = M3(); w, y0, y1 = 2.5, 13.95, 16.95
    for a, d in ((0, .08), (.12, .15), (.24, .06)): q.strip([(-w / 2 - a - .12, y0 - a - .12), (-w / 2 - a - .12, y1 + a + .12), (w / 2 + a + .12, y1 + a + .12), (w / 2 + a + .12, y0 - a - .12), (-w / 2 - a - .12, y0 - a - .12)], [(-w / 2 - a, y0 - a), (-w / 2 - a, y1 + a), (w / 2 + a, y1 + a), (w / 2 + a, y0 - a), (-w / 2 - a, y0 - a)], 0, d)
    for s in (-1, 1): Y.share("travertine", "side niche frames", 1, lambda: m, [s * 7.68, 0, ZC, 0]); Y.share("travertine", "bands between the columns", 1, lambda: b, [s * 7.68, 0, ZC, 0]); Y.share("travertine", "relief frames", 1, lambda: q, [s * 7.68, 0, ZC, 0])
    Y.put("letters gold", "band lettering", lettering("POSITIS SIGNIS ET ANA", .34, width=3.5), [[-7.68, 12.51, ZC + .072, 0]]); Y.put("letters gold", "band lettering", lettering("SOLVTVM A DOM MDCCLXII", .34, width=3.6), [[7.68, 12.51, ZC + .072, 0]])
    s = 2.66; pl = lambda: M3().block(-1.15, 1.15, -.72, .5, 0, .3).box(0, -.1, 1.9, 1.0, .3, .42, .94)
    for x in (-7.68, 7.68): Y.share("travertine", "statue plinths", 1, pl, [x, 6.05, ZC - .55, 0])
    for n, x, f, by in (("abundance", -7.68, fg.abundance, "Abundance, by Filippo della Valle"), ("salubrity", 7.68, fg.salubrity, "Salubrity, by Filippo della Valle")): V, T = fitted(n, figs, f, 14500); Y.put("marble", n, raw((V * s + A(x, 6.47, ZC - .55), T)), None, by, cantilever=True)
    for k, x, n, by in ((0, -7.68, "relief of agrippa", "Agrippa approves the aqueduct, by Andrea Bergondi or Giovanni Grossi (sources differ)"), (1, 7.68, "relief of the virgin", "the girl shows the soldiers the spring, by Andrea Bergondi or Giovanni Grossi (sources differ)")):
        V, T = fitted(n, figs, lambda: fg.scene(k), 11500); V = V * A(min(1.42, 2.44 / np.ptp(V[:, 0])), 1.42, 1.42); V[:, 0] = np.clip(V[:, 0] - (V[:, 0].min() + V[:, 0].max()) / 2, -1.235, 1.235); V[:, 1] = np.minimum(V[:, 1] + 14.0, 16.94); g = M3().block(-1.24, 1.24, 0, .34, 13.96, 14.06); g.put(V + A(0, 0, .02), T); Y.put("marble", n, g, [[x, 0, r4(ZC - .22), 0]], by, cantilever=True)
    # the windows
    for x in BAYS:
        for s in (-1, 1):
            f = Frame(s * x, ZW); Y.share("travertine", "lower window frames", 1, window_low, f.place(0, 6.42)); Y.share("travertine", "upper window frames", 1, window_up, f.place(0, 14.0)); Y.share("travertine", "balconies", 1, balcony, f.place(0, 6.3)); Y.share("travertine", "balconies", 1, balcony, f.place(0, 13.9)); Y.share("travertine", "small window frames", 1, lambda: frame_(M3(), .95, 0, .95, .14, .09, sill=True), f.place(0, 21.05)); Y.share("travertine", "cellar window frames", 1, lambda: frame_(M3(), 1.15, 0, 2.2, .18, .09), [s * x, 2.0, .52, 0]); Y.share("iron", "cellar grilles", 1, grille, [s * x, 2.0, .6, 0]); Y.share("dark glass", "cellar panes", 1, lambda: M3().block(-.58, .58, 0, .02, 0, 2.2), [s * x, 2.0, .55, 0]); Y.share("dark glass", "small panes", 1, lambda: M3().block(-.48, .48, 0, .02, 0, .95), f.place(0, 21.05, -.2))
            Y.share("sash", "small sashes", 1, lambda: sash(.95, .95, 2), f.place(0, 21.05, -.17))
            for y in (6.3, 13.9):
                Y.share("travertine", "balcony rails", 1, lambda: M3().block(-1.05, 1.05, .52, .75, 0, .12).block(-1.05, 1.05, .5, .77, .72, .86).block(-1.05, -.85, .52, .75, .12, .72).block(.85, 1.05, .52, .75, .12, .72).block(-1.05, -.88, 0, .52, .72, .86).block(.88, 1.05, 0, .52, .72, .86).block(-1.05, -.88, 0, .52, 0, .12).block(.88, 1.05, 0, .52, 0, .12), f.place(0, y))
                for i in range(6): Y.share("travertine", "balusters", .6, lambda: baluster(.6, .075), f.place(-.7 + .28 * i, y + .12, .635))
                for sg in (-1, 1): Y.share("travertine", "balusters", .6, lambda: 0, f.place(sg * .965, y + .12, .28))
        for s in (-1, 1): Y.put("travertine", "string courses", M3().block(*sorted((s * 11.55, s * 24.87)), -.02, .12, 12.1, 12.3).block(*sorted((s * 11.55, s * 24.87)), -.02, .18, 12.3, 12.42)) if x == 12.9 else None
    fest = kept("festoon", figs + inspect.getsource(garland), lambda: garland(2.3, .42, .1))
    for x in (15.05, 19.35, 23.3):
        for s in (-1, 1): Y.share("travertine", "attic festoons", 1, lambda: m3(fest), [s * x, 21.85, ZW, 0]) if x < 23 else None
    # the attics
    for s in (-1, 1): Y.put("travertine", "wing attic cornice", sweep(M3(), [(s * 11.4, ZW), (s * 24.87, ZW)][::s], [(-.2, 0), (.05, 0), (.08, .1), (.2, .16), (.3, .26), (.32, .36), (-.6, .4)], WING - .4)); Y.put("travertine", "wing attic foot", M3().block(*sorted((s * 11.5, s * 24.87)), -.05, .1, ENT, ENT + .3))
    y = ENT; za = .45; m = M3().block(-11.5, 11.5, -3.6, za, y, ATTIC - .4).block(-11.5, 11.5, za, za + .1, y, y + .35)
    Y.put("travertine", "middle attic", m); Y.put("travertine", "middle attic cornice", sweep(M3(), [(-11.5, -3.6), (-11.5, za), (-3.95, za), (-3.95, za + .22), (3.95, za + .22), (3.95, za), (11.5, za), (11.5, -3.6)], [(-.3, 0), (.04, 0), (.06, .1), (.2, .16), (.34, .28), (.36, .4), (-.8, .42)], ATTIC - .42)); Y.put("travertine", "middle attic top", M3().block(-11.5, 11.5, -3.6, za, ATTIC - .4, ATTIC))
    d = M3(); d.block(-3.95, 3.95, za, za + .2, y + .35, ATTIC - .4)
    for a, dd in ((0, .06), (.1, .12)): d.strip([(-3.6 - a - .1, 21.2 - a - .1), (-3.6 - a - .1, 24.2 + a + .1), (3.6 + a + .1, 24.2 + a + .1), (3.6 + a + .1, 21.2 - a - .1), (-3.6 - a - .1, 21.2 - a - .1)], [(-3.6 - a, 21.2 - a), (-3.6 - a, 24.2 + a), (3.6 + a, 24.2 + a), (3.6 + a, 21.2 - a), (-3.6 - a, 21.2 - a)], za + .2, za + .2 + dd)
    Y.put("travertine", "inscription tablet", d); T = [("CLEMENS XII . PONT . MAX .", .46, 6.6, 23.55), ("AQVAM VIRGINEM", .4, 4.3, 22.98), ("COPIA ET SALVBRITATE COMMENDATAM", .36, 6.8, 22.46), ("CVLTV MAGNIFICO ORNAVIT", .36, 5.1, 21.94), ("ANNO DOMINI MDCCXXXV . PONTIF . VI .", .34, 6.6, 21.42)]
    for t, hh, w, yy in T: Y.put("letters bronze", "inscription", lettering(t, hh, width=w), [[0, yy, r4(za + .212), 0]])
    q = M3(); [q.strip([(-1.3 - a, 21.4 - a), (-1.3 - a, 24.0 + a), (1.3 + a, 24.0 + a), (1.3 + a, 21.4 - a), (-1.3 - a, 21.4 - a)], [(-1.3 - a + .12, 21.4 - a + .12), (-1.3 - a + .12, 24.0 + a - .12), (1.3 + a - .12, 24.0 + a - .12), (1.3 + a - .12, 21.4 - a + .12), (-1.3 - a + .12, 21.4 - a + .12)], 0, dd) for a, dd in ((.0, .06), (.14, .12))]
    for s in (-1, 1): Y.share("travertine", "empty panels", 1, lambda: q, [s * 7.68, 0, za, 0])
    for i, x in enumerate(COLS):
        Y.share("travertine", "statue pedestals", 1, lambda: M3().block(-.68, .68, -.62, .62, 0, .45).block(-.74, .74, -.68, .68, .45, .58), [x, y, 1.42, 0]); V, T = fitted(f"season{i}", figs, lambda: fg.season(i), 7000); k = 2.02; Y.put("marble", ["Abundance of Fruits", "Fertility of the Fields", "Riches of Autumn", "Amenity of the Gardens"][i], raw((V * k + A(x, y + .57, 1.42), T)), None, ["Agostino Corsini", "Bernardino Ludovisi", "Francesco Queirolo", "Bartolomeo Pincellotti"][i], cantilever=True)
    F = Frame(0, .2)
    for s in (-1, 1): balustrade(Y, F, *sorted((s * 3.6, s * 11.35)), ATTIC, BAL - ATTIC, "attic balustrade", piers=[s * 10.4, s * 7.68, s * 4.95], pitch=.36)
    # the arms on their block, the Fames, the festoons
    Y.put("travertine", "block under the arms", M3().block(-3.3, 3.3, -.55, .75, ATTIC, ATTIC + .75).block(-1.9, 1.9, -.4, .7, ATTIC + .75, ATTIC + 1.1)); V, T = kept("arms", figs + inspect.getsource(arms), arms); Y.put("marble", "papal arms", raw((V * .98 + A(0, ATTIC + .72, .3), T)), None, "the arms of Clement XII Corsini", cantilever=True)
    V, T = fitted("fame", figs, fg.fame, 8500)
    for s in (1, -1): Q = V * 1.92; Q = Q * (s, 1, 1) + A(-s * 2.28, ATTIC + .62, .42); Y.put("marble", f"fame {'left' if s > 0 else 'right'}", raw((Q, T if s > 0 else T[:, ::-1])), None, "a winged Fame, by Paolo Benaglia", cantilever=True)
    for s in (-1, 1): Y.share("travertine", "festoons of the arms", 1, lambda: m3(kept("festoon2", figs + inspect.getsource(garland), lambda: garland(1.7, .35, .12))), [s * 2.55, r4(ATTIC + .62), .76, 0])
    niche(Y)


def grille():
    m = M3(); [m.block(x - .014, x + .014, -.014, .014, 0, 2.2) for x in (-.45, -.27, -.09, .09, .27, .45)]; [m.block(-.57, .57, -.02, .02, y - .02, y + .02) for y in (.35, 1.1, 1.85)]; return m


def sash(w, h, k=3):
    """a casement of two leaves, its glazing bars"""
    m = M3(); t = .06
    for a in (-w / 2, w / 2 - t, -t / 2 - .02): m.block(a, a + t + (.04 if a == -t / 2 - .02 else 0), 0, .05, 0, h)
    for b in (0, h - t): m.block(-w / 2 + t, w / 2 - t, 0, .05, b, b + t)
    for j in range(1, k): m.block(-w / 2 + t, w / 2 - t, .01, .04, h * j / k - .015, h * j / k + .015)
    return m
