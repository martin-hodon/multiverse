"""early_mosques.py -- THE GREAT HYPOSTYLE MOSQUES (2026-12-26): Ibn Tulun in Cairo (879), the Umayyad Mosque of Damascus (715).
The qibla (the way of prayer) is -z, the court lies towards +z.

    row(A, name, (x0, z0), (x1, z1), h, t, n, w, spr, ...)   an arcade of n arches along a line, a small window over each pier if asked
    python3 code/tools/archgen/early_mosques.py [ibn-tulun umayyad-mosque]"""
import math, sys
from kit import at, r4, wall_at
from meshkit import Mesh
from monument import R, Site, add_patterns, box
from interiors import GILT
PI = math.pi; Q = PI / 2; SEMI = {"profile": "semicircular"}; PT = {"profile": "pointed", "spread": .5}
o = lambda x, w, sill, spr, head=PT, **k: {"at": r4(x), "width": r4(w), "sill": r4(sill), "springing": r4(spr), "head": head, **k}


def row(A, nm, a, b, h, t, n, w, spr, y=0.0, head=PT, small=None, ends=True, about=None, glass=False, pairs=None, **kw):
    """an arcade; `small` (w, sill, springing): an opening through every pier; `pairs` (w, gap): two small arches to a bay instead"""
    L = math.dist(a, b); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0]); p = L / n; ops = []
    for i in range(n):
        c = (i + .5) * p
        ops += [o(c + q * (pairs[0] + pairs[1]) / 2, pairs[0], 0, spr, head) for q in (-1, 1)] if pairs else [o(c, w, 0, spr, head)]
        if small and i: ops.append(o(i * p, small[0], small[1], small[2], head))
    ops.sort(key=lambda q: q["at"]); A(nm, {"type": "wall", "width": r4(L), "height": r4(h), "thickness": t, "glass": glass, "openings": ops, "at": [wall_at((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2, yaw, t)], **kw}, about=about)
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
def room(A, nm, w, l, h, x, z, y=0): A(nm, {"type": "interior", "plan": {"rect": [r4(w), r4(l)]}, "height": r4(h), "at": [at(x, y, z)]})
def crest(A, nm, runs, y, step, unit, about=None):
    P = []
    for (x0, z0), (x1, z1) in runs:
        L = math.dist((x0, z0), (x1, z1)); n = max(1, round(L / step)); yaw = math.atan2(-(z1 - z0), x1 - x0); P += [at(x0 + (x1 - x0) * (i + .5) / n, y, z0 + (z1 - z0) * (i + .5) / n, yaw) for i in range(n)]
    A(nm, unit.part(at=P), about=about)
def outwall(A, nm, a, b, h, t, ops, about=None, **kw):
    """a wall whose outer face runs from a to b, seen from outside left to right"""
    L = math.dist(a, b); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0]); A(nm, {"type": "wall", "width": r4(L), "height": h, "thickness": t, "openings": ops(L) if callable(ops) else ops, "at": [at((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, yaw)], **kw}, about=about)
def minbar(A, x, z, n=13, w=1.1, run=.32, rise=.24, name="minbar"):
    """the pulpit: a stair away from the qibla wall, its sides, the seat's canopy with a cap; its back at z"""
    m = Mesh(); L = n * run
    for i in range(n): m.box(x, z + 1.2 + L - (i + .5) * run, w, run, 0, (i + 1) * rise)
    H = n * rise; m.box(x, z + .6, w, 1.2, 0, H)
    for q in (-1, 1): m.plate([(z + 1.2 + L + .3, 0), (z + 1.2 + L + .3, 1.0), (z + 1.2, H + .95), (z, H + .95), (z, 0)], x + q * w / 2 - .06, x + q * w / 2 + .06, axis="x")
    for q in (-1, 1):
        for e in (.12, 1.1): m.box(x + q * w / 2, z + e, .12, .12, H + .9, H + 2.6)
        m.box(x + q * w / 2, z + 1.2 + L + .3, .16, .16, 0, 2.7)
    m.box(x, z + .6, w + .3, 1.3, H + 2.6, H + 2.8); m.box(x, z + 1.2 + L + .3, w + .3, .3, 2.7, 3.0); m.lathe([(.62, H + 2.8), (.7, H + 3.2), (.4, H + 3.7), (.05, H + 4.2), (.0, H + 4.6)], 10, x, z + .6); A(name, m.part(), about="the minbar, the preacher's pulpit")
def lamps(A, nm, pts, top, low, r=.3):
    m = Mesh(); m.lathe([(.02, low + .5), (.1, low + .45), (r * .6, low + .3), (r, low), (r * .8, low - .25), (.0, low - .35)], 8); m.box(0, 0, .02, .02, low + .45, top); A(nm, m.part(at=[at(x, 0, z) for x, z in pts]), about="hanging lamps")
def mihrab(A, z, w, h, d=1.3, nm="mihrab", x=0, about="the MIHRAB, the niche that shows the way to Mecca"):
    """a round-headed niche standing on the wall's face at z: frame, the hollow, two colonnettes"""
    m = Mesh(); s = h * .58; n = 12; r = w / 2; arc = [(r * math.cos(PI * i / n), s + r * math.sin(PI * i / n)) for i in range(n + 1)]; fr = [(r, 0), *arc, (-r, 0)]; W, H = w / 2 + .9, h + .7
    out = [(W, 0)] + [(W, H) if c > .3 else (-W, H) if c < -.3 else (0, H) for c in (math.cos(PI * i / n) for i in range(n + 1))] + [(-W, 0)]
    for (p0, p1), (q0, q1) in zip(zip(fr, fr[1:]), zip(out, out[1:])): m.rings([[(x + u, v, z + e) for u, v in (p0, p1, q1, q0)] for e in (0, .45)])
    k = Mesh(); back = [[(x + r * .98 * math.cos(PI * j / 8), y, z + .42 - .4 * math.sin(PI * j / 8)) for j in range(9)] for y in (0, s)]; k.sheet(back, .03) if hasattr(k, "sheet") else k.rings([[(a, y, b) for a, b in [(p[0], p[2]) for p in back[0]]] for y in (0, s)])
    A(nm, m.part(), about=about); hollow = Mesh(); hollow.plate(fr, z + .02, z + .06, x=x); A(nm + " hollow", hollow.part()); c = Mesh(); [c.lathe([(.2, 0), (.2, .25), (.13, .4), (.12, s - .5), (.22, s - .15), (.22, s)], 10, x + q * (r + .22), z + .6) for q in (-1, 1)]; A(nm + " colonnettes", c.part())


# ================================================================ IBN TULUN
def tulun():
    S = Site("ibn-tulun", "Mosque of Ibn Tulun"); A = S.D.add; X, Z0, Z1 = 61.0, -86.0, 54.4; C = 46.0; CZ0 = Z1 - 14.6 - 2 * C + .0; CZ1 = Z1 - 14.6; T = 1.7; H = 10.6; ZX, ZZ = 80.5, 74.0
    A("ground", {**box(2 * ZX + 14, ZZ - Z0 + 20, .5, [at(0, -.5, (ZZ + Z0) / 2)]), "walked": True})
    # the outer enclosure (the ziyada), on three sides
    door = lambda n, L, w=2.4, h=3.2: [o(L * (i + .5) / n, w, 0, h, {"profile": "flat"}) for i in range(n)]
    for nm, a, b, n in (("north", (-ZX, ZZ), (ZX, ZZ), 5), ("east", (ZX, ZZ), (ZX, Z0), 7), ("west", (-ZX, Z0), (-ZX, ZZ), 7)): outwall(A, f"ziyada {nm}", a, b, 8.2, 1.4, lambda L, n=n: door(n, L), about="the ZIYADA, the outer enclosure that keeps the town's noise from the mosque on three sides" if nm == "north" else None, glass=False)
    for q in (-1, 1): outwall(A, f"ziyada end {q}", *(((-ZX, Z0), (-X, Z0))[::-1 if q > 0 else 1] if 0 else ((X, Z0), (ZX, Z0))[::-1] if q > 0 else ((-X, Z0), (-ZX, Z0))), 8.2, 1.4, [], glass=False)
    # the mosque's own walls: doors, a row of windows with stucco grilles, niches between
    def ops(L):
        n = round(L / 4.37); k = [o(L * (i + .5) / n, 1.7, 5.6, 7.4) for i in range(n)]; d = {round(n * f) for f in (.1, .23, .36, .5, .64, .77, .9)}
        return [o(L * (i + .5) / n, 1.9, 0, 3.0, {"profile": "flat"}, glass=False) if i in d else k[i] for i in range(n)]
    HW = 11.6
    for nm, a, b in (("north", (-X, Z1), (X, Z1)), ("east", (X, Z1), (X, Z0)), ("south", (X, Z0), (-X, Z0)), ("west", (-X, Z0), (-X, Z1))):
        outwall(A, f"wall {nm}", a, b, HW, T, ops if nm != "south" else (lambda L: [q for q in ops(L) if q["sill"] > 0 and abs(q["at"] - L / 2) > 4]), about="the mosque's own wall, brick under plaster: doors opposite those of the outer one, 128 pointed windows with grilles of stucco" if nm == "north" else None)
    # the crest: brick openwork like a row of linked figures
    u = Mesh(); [u.box(p, 0, .26, .4, 0, 1.0) for p in (-.5, .5)]; u.box(0, 0, 1.68, .4, 1.0, 1.25); u.box(0, 0, .5, .4, 1.25, 1.7); [u.box(p, 0, .3, .4, 1.25, 1.5) for p in (-.69, .69)]; u.box(0, 0, 1.68, .4, 1.7, 1.9); u.box(0, 0, .42, .4, 1.9, 2.35); u.box(0, 0, .24, .3, 2.35, 2.6)
    i_ = .5; crest(A, "crest", [((-X + i_, Z1 - i_), (X - i_, Z1 - i_)), ((X - i_, Z1 - i_), (X - i_, Z0 + i_)), ((X - i_, Z0 + i_), (-X + i_, Z0 + i_)), ((-X + i_, Z0 + i_), (-X + i_, Z1 - i_))], HW, 1.7, u, "the CREST: openwork of brick, like figures linked arm in arm")
    crest(A, "ziyada crest", [((-ZX + i_, ZZ - i_), (ZX - i_, ZZ - i_)), ((ZX - i_, ZZ - i_), (ZX - i_, Z0 + i_)), ((-ZX + i_, Z0 + i_), (-ZX + i_, ZZ - i_))], 8.2, 1.7, u)
    # the arcades: piers of brick 2.5 m wide with a colonnette at each corner, a small arched window over every pier
    w, spr, sm = 4.62, 4.2, (1.15, 5.0, 6.5); piers = []
    XI = X - T; nq = 17; ys = [CZ0 - 6.35 * k for k in range(5)]; P = 2 * C / 13
    for k, z in enumerate(ys): piers += row(A, f"qibla arcade {k + 1}", (-XI + .45, z - .65 if k == 0 else z), (XI - .45, z - .65 if k == 0 else z), H, 1.3, nq, w, spr, small=sm, about="the PRAYER HALL: five rows of seventeen pointed arches on brick piers, before the pointed arch was known in Europe" if k == 0 else None)
    piers += row(A, "north arcade 1", (-C, CZ1 + .65), (C, CZ1 + .65), H, 1.3, 13, w, spr, small=sm, about="the galleries on the court's three other sides, two rows deep"); piers += row(A, "north arcade 2", (-XI + .45, CZ1 + 7.0), (XI - .45, CZ1 + 7.0), H, 1.3, nq, w, spr, small=sm); side = []
    for q, nm in ((-1, "west"), (1, "east")):
        side += row(A, f"{nm} arcade 1", (q * (C + .65), CZ0 - .0), (q * (C + .65), CZ1), H, 1.3, 13, w, spr, small=sm); side += row(A, f"{nm} arcade 2", (q * (C + 7.0), CZ0), (q * (C + 7.0), CZ1), H, 1.3, 13, w, spr, small=sm)
    c = Mesh(); [c.lathe([(.2, 0), (.2, .2), (.15, .3), (.15, 3.6), (.25, 3.95), (.27, 4.2)], 8, a, b) for a in (-1.16, 1.16) for b in (-.6, .6)]
    A("colonnettes", c.part(at=[at(x, 0, z) for x, z in piers if abs(x) < XI - 1.6] + [at(x, 0, z, Q) for x, z in side if CZ0 + 1 < z < CZ1 - 1]), about="the engaged colonnettes at the piers' corners, their capitals of stucco")
    # stucco bands round the arches, the rosettes of the court's fronts
    b = Mesh(); n = 14
    a_ = w / 2; cen = .5 * a_; arc = lambda R_: [(-cen + R_ * math.cos(t), spr + R_ * math.sin(t)) for t in (math.acos(cen / R_) * i / 8 for i in range(9))]; half = list(zip(arc(a_ * 1.5), arc(a_ * 1.5 + .38))); L = []
    for (p0, q0), (p1, q1) in zip(half, half[1:]):
        for e in (-1, 1):
            for z_ in (-.71, .64): b.rings([[(e * u, v, z_ + g) for u, v in (p0, q0, q1, p1)] for g in (0, .07)])
    if 1:
        for zz, n_, x0, x1 in [(ys[0] - .65, nq, -XI + .45, XI - .45)] + [(z, nq, -XI + .45, XI - .45) for z in ys[1:]] + [(CZ1 + .65, 13, -C, C), (CZ1 + 7.0, nq, -XI + .45, XI - .45)]: L += [at(x0 + (x1 - x0) * (i + .5) / n_, 0, zz) for i in range(n_)]
        for q in (-1, 1):
            for x in (C + .65, C + 7.0): L += [at(q * x, 0, CZ0 + (CZ1 - CZ0) * (i + .5) / 13, Q) for i in range(13)]
        A("arch bands", b.part(at=L), about="bands of carved stucco round every arch")
    r = Mesh(); r.lathe([(.5, 0), (.5, .1), (.3, .16), (.28, .08), (.1, .1), (.0, .2)], 8); R = Mesh(); R.V = [(x, z, y) for x, y, z in r.V]; R.F = [f[::-1] for f in r.F]
    p13 = [(-C + 2 * C * i / 13 + e) for i in range(1, 13) for e in (-1.05, 1.05)]; A("rosettes", R.part(at=[at(x, 8.6, CZ0 + .0) for x in p13] + [at(x, 8.6, CZ1, PI) for x in p13] + [at(q * C, 8.6, CZ0 + x + C, -q * Q) for q in (-1, 1) for x in p13]))
    # the roofs: palm beams, boards, the frieze of nearly two kilometres of Koran under them
    y = H; zq = (Z0 + T + CZ0) / 2; lq = CZ0 - Z0 - T; ln = Z1 - T - CZ1; xs = (C + XI) / 2; ws = XI - C; lc = CZ1 - CZ0
    A("roof", {"type": "box", "width": r4(2 * XI), "length": r4(lq), "height": .5, "flatRoof": True, "at": [at(0, y, zq)]}); A("roof north", {"type": "box", "width": r4(2 * XI), "length": r4(ln), "height": .5, "flatRoof": True, "at": [at(0, y, CZ1 + ln / 2)]}); A("roof sides", {"type": "box", "width": r4(ws), "length": r4(lc), "height": .5, "flatRoof": True, "at": [at(q * xs, y, (CZ0 + CZ1) / 2) for q in (-1, 1)]})
    bm = lambda L: box(.24, L, .28, [])
    A("beams of the hall", {**bm(6.3 - 1.3), "at": [at(-XI + .8 + 1.18 * i, H - .28, z - 3.2 - (.65 / 2 if k == 0 else 0)) for k, z in enumerate(ys) for i in range(int((2 * XI - 1.6) / 1.18) + 1)]}, about="the ceilings of palm trunks cased in boards")
    A("beams of the sides", {**box(5.05, .24, .28, []), "at": [at(q * x, H - .28, CZ0 + .6 + 1.18 * i) for q in (-1, 1) for x in (C + 3.82, C + 10.2) for i in range(int((lc - 1.2) / 1.18) + 1)]}); A("beams of the north", {**bm(5.0), "at": [at(-XI + .8 + 1.18 * i, H - .28, z) for z in (CZ1 + 3.82, CZ1 + 10.15) for i in range(int((2 * XI - 1.6) / 1.18) + 1)]})
    A("Koran frieze", {**box(2 * XI - 1, .06, .55, [at(0, H - .9, (z - .65 if k == 0 else z) + e * .67) for k, z in enumerate(ys) for e in (-1, 1)] + [at(0, H - .9, CZ1 + 7.0 + e * .67) for e in (-1, 1)])}, about="the wooden frieze under the ceilings, about a fifteenth part of the Koran in Kufic letters")
    A("parapet", {"type": "enclosure", "plan": {"rect": [r4(2 * C + 1.2), r4(lc + 1.2)]}, "thickness": .6, "height": 1.0, "openings": [], "at": [at(0, H + .5, (CZ0 + CZ1) / 2)]})
    room(A, "hall", 2 * XI, lq, H, 0, zq); room(A, "north gallery", 2 * XI, ln, H, 0, CZ1 + ln / 2); room(A, "west gallery", ws, lc, H, -xs, (CZ0 + CZ1) / 2); room(A, "east gallery", ws, lc, H, xs, (CZ0 + CZ1) / 2)
    # the court's fountain (Sultan Lajin, 1296): a cube on four arches, an octagon, a dome
    cz = (CZ0 + CZ1) / 2; B = 13.4; A("fountain house", {"type": "enclosure", "plan": {"rect": [B, B]}, "thickness": 1.9, "height": 9.6, "openings": [o(0, 4.6, 0, 4.0)], "glass": False, "interior": True, "at": [at(0, 0, cz)]}, about="the FOUNTAIN of the court (Sultan Lajin, 1296) under its dome")
    crest(A, "fountain crest", [((-B / 2 + .3, cz + q * (B / 2 - .3)), (B / 2 - .3, cz + q * (B / 2 - .3))) for q in (-1, 1)] + [((q * (B / 2 - .3), cz - B / 2 + .6), (q * (B / 2 - .3), cz + B / 2 - .6)) for q in (-1, 1)], 9.6, 1.1, (lambda m: (m.box(0, 0, .7, .35, 0, .5), m.box(0, 0, .4, .35, .5, .9), m)[-1])(Mesh()))
    A("fountain slab", {"type": "prism", "plan": {"rect": [B - .4, B - .4], "well": {"radius": 4.75, "sides": 32}}, "height": .4, "flatRoof": True, "railing": False, "at": [at(0, 9.3, cz)]}); A("fountain drum", {"type": "ring", "count": 8, "turn": .5, "rOuter": 6.0, "rInner": 4.9, "height": 3.6, "y": 9.7, "place": [at(0, 0, cz)], "opening": {"width": 1.1, "sill": .8, "springing": 2.1, "head": PT}})
    A("fountain dome", {"type": "dome", "radius": 5.6, "thickness": .6, "sides": 32, "head": {"profile": "pointed", "spread": .35}, "at": [at(0, 13.28, cz)]}); b = Mesh(); b.lathe([(2.3, 0), (2.3, .15), (2.0, .2), (2.0, 1.0), (2.2, 1.1), (1.75, 1.1), (1.7, .4), (.3, .4), (.3, 1.4), (.7, 1.6), (.7, 1.7), (.0, 1.5)], 8, 0, cz); A("fountain", b.part()); v = Mesh(); v.lathe([(1.74, .8), (1.74, .86), (.3, .86)], 16, 0, cz); A("fountain water", v.part())
    # the minaret in the outer court: a square foot, a round shaft, the stair winding round the outside of both, a Mamluk head
    mx, mz = -9.0, 64.4; K = 9.2; st = 1.55; n = 104; ri = .2; m = Mesh(); peri = []; e = K / 2 + st / 2
    for (xa, za), (xb, zb) in (((e, e), (-e, e)), ((-e, e), (-e, -e)), ((-e, -e), (e, -e)), ((e, -e), (e, e - st))): peri.append(((xa, za), (xb, zb)))
    tot = sum(math.dist(*p) for p in peri); H1 = n * ri
    for i in range(n):
        d = tot * (i + .5) / n
        for a, b_ in peri:
            l = math.dist(a, b_)
            if d <= l: break
            d -= l
        f = d / l; x, z = a[0] + (b_[0] - a[0]) * f, a[1] + (b_[1] - a[1]) * f; g = tot / n + .02; al = abs(b_[0] - a[0]) > abs(b_[1] - a[1]); m.box(x, z, g if al else st, st if al else g, 0, (i + 1) * ri)
    [m.box(p * e, q * e, st, st, 0, h) for p, q, h in ((-1, 1, tot and round(n * math.dist(*peri[0]) / tot) * ri), (-1, -1, round(n * (math.dist(*peri[0]) + math.dist(*peri[1])) / tot) * ri), (1, -1, round(n * sum(math.dist(*p) for p in peri[:3]) / tot) * ri))]
    A("minaret foot", box(K, K, H1, [at(mx, 0, mz)], walked=True), about="the MINARET, of stone, with its stair on the OUTSIDE, after the spiral ones of Samarra: a square storey, a round one, an octagonal head of 1296 in the shape of an incense burner"); A("minaret stair", {**m.part(at=[at(mx, 0, mz)]), "walked": True})
    R2 = 2.7; n2 = 42; s2 = Mesh(); H2 = H1 + n2 * ri
    for i in range(n2):
        t0, t1 = Q / 2 - i * 1.9 * PI / n2, Q / 2 - (i + 1.08) * 1.9 * PI / n2; s2.rings([[(a_ * math.sin(t), yy, a_ * math.cos(t)) for a_, t in ((R2 - .1, t1), (R2 - .1, t0), (R2 + 1.25, t0), (R2 + 1.25, t1))] for yy in (H1, H1 + (i + 1) * ri)])
    A("minaret round", {"type": "column", "radius": R2, "height": r4(H2 - H1), "sides": 24, "at": [at(mx, H1, mz)]}); A("minaret upper stair", {**s2.part(at=[at(mx, 0, mz)]), "walked": True})
    A("minaret lantern", {"type": "ring", "count": 8, "turn": .5, "rOuter": 2.5, "rInner": 1.9, "height": 4.2, "y": r4(H2), "place": [at(mx, 0, mz)], "glass": False, "opening": {"width": 1.0, "sill": 0, "springing": 2.4, "head": PT}}); h = Mesh(); y = H2 + 4.2
    h.lathe([(2.9, y - .3), (3.0, y), (2.9, y + .15), (1.7, y + .2), (1.7, y + 2.6), (2.1, y + 2.9), (2.1, y + 3.1), (1.5, y + 3.15), (1.62, y + 3.9), (1.35, y + 4.7), (.7, y + 5.3), (.2, y + 5.6), (.12, y + 6.4), (.3, y + 6.7), (.0, y + 7.1)], 16); A("minaret head", h.part(at=[at(mx, 0, mz)])); pr = Mesh(); 
    # before the qibla wall
    zi = Z0 + T; mihrab(A, zi, 2.6, 5.4); minbar(A, 4.2, zi + .1); k = Mesh(); zd = ys[1] - .2
    [k.box(p * 2.2, zd - 3.2 + q * 1.5, .3, .3, 0, 2.6) for p in (-1, 1) for q in (-1, 1)]; k.box(0, zd - 3.2, 5.0, 3.6, 2.6, 2.85); [k.box(0, zd - 3.2 + q * 1.75, 5.0, .08, 2.85, 3.7) for q in (-1, 1)]; [k.box(q * 2.46, zd - 3.2, .08, 3.5, 2.85, 3.7) for q in (-1, 1)]; A("dikka", k.part(), about="the DIKKA, the platform of the reciters")
    lamps(A, "lamps", [(P * i, z - 3.2) for z in ys for i in range(-7, 8, 2)], H + .05, 4.6)
    LM = ["#c8b18a", "#b99f77", "#d6c29f", "#9f875f"]; PL = ["#d9c7a4", "#cbb891", "#e4d5b8", "#b5a17b"]; WD = {"color": "#6b4a2e", "accent": "#4b321e", "pat": "wood"}
    S.write("THE MOSQUE OF IBN TULUN, Cairo (876-79), the oldest in Egypt that keeps its first form: brick piers and pointed arches after Samarra, where Ahmad ibn Tulun grew up. MEASURED (Wikipedia): 26,318 square metres with the outer enclosure; five aisles before the qibla, two on the other sides; 128 windows; nineteen doors in the outer wall. WELL KNOWN: the mosque about 122 by 140 m, the court 92 m square, thirteen arches to a side, the minaret with its stair on the outside about 40 m high, the fountain house of 1296. ESTIMATED: the piers, the arches' heights, the walls. NOT BUILT: the five flat mihrabs, the minaret's bridge to the roof, the houses that lean on the wall (the Gayer-Anderson Museum). (code/tools/archgen/early_mosques.py)",
            [{"parts": ["Koran frieze"], "pattern": "tiles/kufic band", "palette": ["#6b4a2e", "#d8bf8e", "#4b321e", "#8c6841"]}, {"parts": ["minbar", "dikka", "beams of the hall", "beams of the sides", "beams of the north"], **WD}, {"parts": ["lamps"], **GILT}, {"parts": ["mihrab hollow"], "pattern": "mosaic/gold scales"}, {"parts": ["mihrab", "mihrab colonnettes", "fountain"], "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["fountain water"], "color": "#4f7f86", "accent": "#3d6a72"},
             {"parts": ["arch bands"], "pattern": "stone/plaster", "palette": ["#e6d8ba", "#d8c8a6", "#efe4cc", "#c4b28c"]}, {"parts": ["kind:glass"], "map": "opening", "pattern": "panels/jali", "palette": ["#e2d3b2", "#3a332a", "#cdbb94", "#efe4cc"]}, {"parts": ["roof", "roof north", "roof sides"], "side": "in", **WD}, {"parts": ["ground"], "pattern": "floors/flagstones", "palette": LM},
             {"parts": ["minaret foot", "minaret stair", "minaret round", "minaret upper stair", "minaret lantern", "minaret head"], "pattern": "stone/ashlar", "palette": LM}, {"parts": ["fountain dome", "fountain drum", "fountain house"], "pattern": "stone/plaster", "palette": PL}, {"surface": "floor", "side": "in", "pattern": "carpets/prayer rows", "palette": "carpet-red"}, {"surface": "roof", "pattern": "stone/plaster", "palette": LM}, {"pattern": "stone/plaster", "palette": PL}],
            {"color": PL[0], "accent": PL[1], "pat": "plaster"}, era="879-today", region="Egypt")


# ================================================================ THE UMAYYAD MOSQUE
def barada():
    """the mosaics' great landscape: tall trees, pavilions and houses on a gold ground, the river Barada under them"""
    import random
    q = random.Random(7); c = lambda x, y, rad, f, **k: {"shape": "circle", "r": rad, "at": [r4(x), r4(y)], "fill": f, **k}; L = [R(6.4, .62, 0, -1.89, 3)] + [R(.9, .05, -2.8 + 1.13 * i + (j % 2) * .5, -2.08 + .16 * j, 4) for i in range(6) for j in range(3)] + [R(6.4, .1, 0, -1.55, 2)]
    for x, h, k in ((-2.55, 3.0, 1.0), (.1, 3.4, 1.15), (2.2, 2.7, .9)):
        L.append(R(.15 * k, h * .62, x, -1.5 + h * .31, 5)); L += [R(.07, .5, x + e * .2, -1.5 + h * .55, 5) for e in (-1, 1)]
        for i in range(17): a = q.uniform(0, 6.28); d = q.uniform(0, .62) * k; L.append(c(x + d * math.cos(a), -1.5 + h * .82 + d * .8 * math.sin(a), .2 * k, 1 if i % 3 else 2))
        L += [c(x + q.uniform(-.55, .55) * k, -1.5 + h * .82 + q.uniform(-.4, .4) * k, .05, 6) for _ in range(9)]
    for x, w, h in ((-1.25, 1.1, 1.2), (1.15, 1.0, 1.55), (3.1, .5, 1.0), (-3.1, .5, 1.0)):
        L += [R(w, .1, x, -1.45, 7), R(w * 1.08, .1, x, -1.5 + h, 7)] + [R(.09, h - .1, x + w * e, -1.5 + h / 2, 7) for e in (-.42, -.14, .14, .42)] + [{"shape": "poly", "n": 3, "r": w * .6, "at": [x, -1.5 + h + w * .28], "fill": 6}, c(x, -1.5 + h + w * .95, .07, 7)]
    add_patterns("mosaic", {"barada": {"size": [6.4, 4.4], "palette": ["#c9a03c", "#3f7a4a", "#5f9a55", "#3a6f96", "#a9c9d6", "#5a3f28", "#a4452f", "#efe6d0"], "ground": 0, "res": 1024, "_about": "the Umayyad Mosque's landscape of trees, pavilions and the river (code/tools/archgen/early_mosques.py)", "layers": L + [{"shape": "rect", "w": .075, "h": .075, "grid": {"n": [80, 55]}, "stroke": 5, "line": .006, "alpha": .22}]}})
def umayyad():
    barada(); S = Site("umayyad-mosque", "Umayyad Mosque"); A = S.D.add; X, Z = 78.0, 48.5; T = 2.2; HW = 14.0; XH = 68.0; ZF = -Z + T + 37.0; CX = 61.25; CZ1 = Z - T - 9.0
    A("ground", {**box(2 * X + 24, 2 * Z + 24, .5, [at(0, -.5, 0)]), "walked": True}); mg = 5.6
    gate = lambda L, *g: [o(L * f, w, 0, h, {"profile": "flat"}, glass=False) for f, w, h in g]
    # the walls of the Roman temple's court
    def wn(L, skip=(), n=26): return [o(L * (i + .5) / n, 1.8, 8.4, 10.6, SEMI) for i in range(n) if not any(abs(L * (i + .5) / n - L * f) < 3.4 for f in skip)]
    srt = lambda q: sorted(q, key=lambda p: p["at"])
    outwall(A, "wall south", (X, -Z), (-X, -Z), HW, T, lambda L: srt([p for p in wn(L)]), about="the four outer walls, in their lower courses still the Roman temple of Jupiter's, squared stone more than two metres thick")
    outwall(A, "wall north", (-X, Z), (X, Z), HW, T, lambda L: srt(gate(L, (.56, 4.0, 6.0)))); outwall(A, "wall east", (X, Z), (X, -Z), HW, T, lambda L: srt(gate(L, (.27, 2.6, 5.0), (.335, 4.6, 7.6), (.40, 2.6, 5.0)))); outwall(A, "wall west", (-X, -Z), (-X, Z), HW, T, lambda L: srt(gate(L, (.665, 4.6, 7.4))))
    # the hall: three aisles along the qibla wall, two rows of columns, great arches with pairs of little ones over them, cut in two by the transept
    zi = -Z + T; aw = 37.0 / 3; TW = 11.2; n = 11; cy = 6.6; h1 = 4.0; h2 = 3.0; Hh = cy + h1 + h2; cols = []
    for k in (1, 2):
        z = zi + aw * k
        for q in (-1, 1):
            a, b = sorted((q * TW, q * XH)); P = row(A, f"arches {k} {'west' if q < 0 else 'east'}", (a, z), (b, z), h1, .95, n, 4.15, .7, y=cy, head=SEMI, about="the HALL: two rows of great arches on Corinthian columns out of older temples and churches, pairs of little arches over them" if (k, q) == (1, -1) else None, standsOn=["columns"])
            row(A, f"little arches {k} {'west' if q < 0 else 'east'}", (a, z), (b, z), h2, .85, n, 0, 1.5, y=cy + h1, head=SEMI, pairs=(1.5, .7)); cols += P[1:-1]; cols += [(q * (TW + .55), z), (q * (XH - .55), z)]
    c = Mesh(); c.box(0, 0, 1.3, 1.3, 0, .35); c.lathe([(.62, .35), (.66, .5), (.52, .68), (.5, .8), (.43, 5.3), (.5, 5.38), (.46, 5.42), (.52, 5.75), (.72, 6.15), (.78, 6.25)], 16); c.box(0, 0, 1.3, 1.3, 6.25, cy)
    for i in range(8): t = PI / 4 * i; c.box(.6 * math.cos(t), .6 * math.sin(t), .2, .2, 5.6, 6.1)
    A("columns", c.part(at=[at(x, 0, z) for x, z in cols]), about="Corinthian columns, no two rows from one quarry"); S.D.build.remove("columns"); S.D.build.insert(1, "columns")
    # the hall's front to the court: piers and doors below, pairs of windows above
    L = XH - TW
    for q in (-1, 1): A(f"hall front {'west' if q < 0 else 'east'}", {"type": "wall", "width": r4(L), "height": 9.0, "thickness": 1.3, "openings": [o(L * (i + .5) / n, 3.5, 0, 6.2, SEMI) for i in range(n)], "at": [at(q * (TW + XH) / 2, 0, ZF)]}); A(f"hall front windows {'west' if q < 0 else 'east'}", {"type": "wall", "width": r4(L), "height": r4(Hh + 1.2 - 9), "thickness": 1.3, "openings": [o(L * (i + .5) / n + e * .85, 1.1, 1.0, 2.7, SEMI) for i in range(n) for e in (-1, 1)], "at": [at(q * (TW + XH) / 2, 9.0, ZF)], "standsOn": [f"hall front {'west' if q < 0 else 'east'}"]})
    A("carpets", {**box(XH - TW - .4, 36.2, .05, [at(q * (XH + TW) / 2, 0, zi + 18.3) for q in (-1, 1)]), "walked": True}, about="the hall's carpets, row by row"); A("transept carpet", {**box(2 * TW - 2.9, 35.4, .05, [at(0, 0, zi + 18.0)]), "walked": True})
    A("hall ends", {"type": "wall", "width": 37.0, "height": r4(Hh + 1.2), "thickness": 1.2, "openings": [o(6 + 12.5 * i, 2.0, 7.0, 9.6, SEMI) for i in range(3)], "at": [at(q * (XH + 1.2), 0, zi + 18.5, q * Q) for q in (-1, 1)]})
    A("aisle roofs", {"type": "roof", "form": "gable", "width": r4(aw), "length": r4(XH - TW + .8), "pitch": 24, "overhang": 0, "at": [at(q * (XH + TW + .8) / 2, Hh + .3, zi + aw * (k + .5), Q) for q in (-1, 1) for k in range(3)]}, about="a gabled roof over each aisle"); A("ceiling", {"type": "box", "width": r4(XH - TW + .8), "length": 37.0, "height": .3, "flatRoof": True, "at": [at(q * (XH + TW + .8) / 2, Hh, zi + 18.5) for q in (-1, 1)]}); 
    bm = 4.2; A("ceiling beams", {**box(.3, 36.6, .35, [at(q * (TW + 1.5 + 2.55 * i), Hh - .35, zi + 18.5) for q in (-1, 1) for i in range(22)])})
    # the transept: a higher nave from the court to the great mihrab, the Dome of the Eagle over its middle
    HT = 21.0; ops = [{"h": Hh, "openings": [o(6.17 - 18.5 + aw * k, 7.6 if k != 1 else 8.4, 0, 6.6, SEMI) for k in range(3)]}, {"openings": [o(-13 + 5.2 * i, 1.5, 2.2, 4.4, SEMI) for i in range(6)]}]
    A("transept", {"type": "enclosure", "plan": {"rect": [2 * TW, 37.0 + 1.6]}, "thickness": 1.4, "height": HT, "openings": [], "interior": True, "at": [at(0, 0, zi + 18.5 + .8)], "faces": {"1": ops, "3": ops, "0": [{"h": 13.6, "openings": [o(-6.4, 3.6, 0, 7.4, SEMI, glass=False), o(0, 4.6, 0, 8.4, SEMI, glass=False), o(6.4, 3.6, 0, 7.4, SEMI, glass=False)]}, {"openings": [o(-5.2, 2.2, .8, 3.0, SEMI), o(0, 2.8, .8, 3.6, SEMI), o(5.2, 2.2, .8, 3.0, SEMI)]}], "2": [{"h": Hh, "openings": []}, {"openings": [o(p, 1.8, 1.8, 4.4, SEMI) for p in (-4, 0, 4)]}]}}, about="the TRANSEPT, the high nave from the court to the great mihrab, its front covered with mosaic")
    gz = ZF + 1.6; g = Mesh(); g.plate([(-TW, HT), (TW, HT), (0, HT + 5.2)], gz - 1.2, gz); A("transept gable", g.part()); dz = zi + 18.5; DR = 8.2
    for nm, z0, z1 in (("north", dz + 10.2, gz - .3), ("south", zi, dz - 10.2)): A(f"transept roof {nm}", {"type": "roof", "form": "gable", "width": r4(2 * TW + .4), "length": r4(z1 - z0), "pitch": 24, "overhang": 0, "at": [at(0, HT + .35, (z0 + z1) / 2)]})
    A("transept ceiling", {"type": "prism", "plan": {"rect": [r4(2 * TW - .4), 38.2], "well": {"radius": DR, "sides": 32}}, "height": .5, "flatRoof": True, "railing": False, "at": [at(0, HT - .1, dz)]}); A("dome's base", {"type": "prism", "plan": {"rect": [21.6, 20.6], "well": {"radius": DR, "sides": 32}}, "height": 1.6, "flatRoof": True, "railing": False, "at": [at(0, HT + .35, dz)]})
    A("drum", {"type": "ring", "count": 16, "turn": .5, "rOuter": 9.6, "rInner": DR, "height": 4.6, "y": HT + 1.9, "place": [at(0, 0, dz)], "opening": {"width": 1.5, "sill": .9, "springing": 2.8, "head": PT}}, about="the DOME OF THE EAGLE on its octagon, 36 m high, rebuilt in stone after the fire of 1893"); A("dome", {"type": "dome", "radius": 9.1, "thickness": .7, "sides": 48, "head": {"profile": "pointed", "spread": .12}, "at": [at(0, HT + 6.46, dz)]}); A("dome finial", {"type": "column", "radius": .16, "height": 2.6, "sides": 8, "taper": .3, "at": [at(0, 0, dz)], "atop": "dome", "standsOn": ["dome"]})
    pr = Mesh(); [pr.box(p * (TW - 2.1), dz + q * 9.6, 1.4, 1.4, 0, HT - .1) for p in (-1, 1) for q in (-1, 1)]; A("dome's piers", pr.part()); A("dome's arches", {"type": "wall", "width": r4(2 * TW - 5.6), "height": 5.6, "thickness": 1.2, "glass": False, "openings": [o(TW - 2.8, 2 * TW - 7.4, 0, .1, {"profile": "segmental", "rise": 4.4})], "at": [wall_at(0, HT - 5.7, dz + q * 9.6, 0, 1.2) for q in (-1, 1)], "standsOn": ["dome's piers"]})
    # the court: galleries on three sides, a pier after every two columns, pairs of arches over them
    ch, gh1, gh2 = 5.6, 3.7, 2.7; Hg = ch + gh1 + gh2; gal = []
    def side(nm, a, b, n, about=None):
        P = row(A, f"{nm} gallery", a, b, gh1, .95, n, 3.7, .55, y=ch, head=SEMI, about=about, standsOn=["gallery columns", "gallery piers"]); row(A, f"{nm} gallery, upper", a, b, gh2, .85, n, 0, 1.3, y=ch + gh1, head=SEMI, pairs=(1.35, .7)); return P
    P = side("north", (-CX, CZ1), (CX, CZ1), 24, "the COURT's galleries on three sides: a pier after every two columns, great arches and little ones"); W = side("west", (-CX, ZF + .0), (-CX, CZ1), 9); E = side("east", (CX, ZF + .0), (CX, CZ1), 9); al = [(p, i) for i, p in enumerate(P)] + [(p, i) for i, p in enumerate(W[:-1])] + [(p, i) for i, p in enumerate(E[:-1])]
    s = ch / cy; cc = Mesh(); cc.box(0, 0, 1.1, 1.1, 0, .3); cc.lathe([(.5, .3), (.53, .42), (.42, .56), (.36, ch - 1.15), (.42, ch - 1.1), (.44, ch - .8), (.6, ch - .4), (.64, ch - .3)], 14); cc.box(0, 0, 1.1, 1.1, ch - .3, ch); A("gallery columns", cc.part(at=[at(x, 0, z) for (x, z), i in al if i % 3])); A("gallery piers", box(1.15, 1.15, ch, [at(x, 0, z) for (x, z), i in al if i % 3 == 0]))
    for k in ("gallery piers", "gallery columns"): S.D.build.remove(k); S.D.build.insert(1, k)
    gn = Z - T - CZ1; gs = X - T - CX; lz = CZ1 - ZF
    A("north gallery ceiling", {"type": "box", "width": r4(2 * (X - T)), "length": r4(gn + .5), "height": .3, "flatRoof": True, "at": [at(0, Hg, CZ1 + gn / 2 - .25)]}); A("side gallery ceilings", {"type": "box", "width": r4(gs + .5), "length": r4(lz - .3), "height": .3, "flatRoof": True, "at": [at(q * (CX + gs / 2 - .25), Hg, (ZF + CZ1) / 2) for q in (-1, 1)]})
    A("north gallery roof", {"type": "roof", "form": "shed", "width": r4(gn + .8), "length": r4(2 * (X - T)), "pitch": 9, "overhang": 0, "at": [at(0, Hg + .3, CZ1 + gn / 2 - .3, Q)]}); A("side gallery roofs", {"type": "roof", "form": "shed", "width": r4(gs + .8), "length": r4(lz), "pitch": 9, "overhang": 0, "at": [at(-(CX + gs / 2 - .3), Hg + .3, (ZF + CZ1) / 2, 0), at(CX + gs / 2 - .3, Hg + .3, (ZF + CZ1) / 2, PI)]})
    for q, nm in ((-1, "west"), (1, "east")): room(A, f"hall {nm}", XH - TW, 37.0, Hh, q * (XH + TW) / 2, zi + 18.5); room(A, f"gallery {nm}", gs, lz, Hg, q * (CX + gs / 2), (ZF + CZ1) / 2)
    room(A, "gallery north", 2 * (X - T), gn, Hg, 0, CZ1 + gn / 2); rx = X - T - XH - 1.2; A("end rooms", {"type": "box", "width": r4(rx), "length": 37.0, "height": .4, "flatRoof": True, "at": [at(q * (XH + 1.2 + rx / 2), 11.5, zi + 18.5) for q in (-1, 1)]}); A("end rooms' fronts", {"type": "wall", "width": r4(rx), "height": 11.5, "thickness": 1.2, "openings": [o(rx / 2, 1.8, 0, 3.0, SEMI)], "at": [at(q * (XH + 1.2 + rx / 2), 0, ZF) for q in (-1, 1)]}); [room(A, f"end room {q}", rx, 36, 11.5, q * (XH + 1.2 + rx / 2), zi + 18) for q in (-1, 1)]
    # the pavilions of the court
    tx, tz = -44.0, (ZF + CZ1) / 2 + 3; zc = (ZF + CZ1) / 2 + 2
    def pavilion(nm, x, z, ch_, R, h, about, dome="pointed"):
        q = Mesh(); q.box(0, 0, .8, .8, 0, .25); q.lathe([(.4, .25), (.32, .45), (.28, ch_ - .8), (.34, ch_ - .7), (.5, ch_ - .2), (.5, ch_)], 12); A(nm + " columns", q.part(at=[at(x + (R - .5) * math.sin(PI / 4 * (i + .5)), 0, z + (R - .5) * math.cos(PI / 4 * (i + .5))) for i in range(8)])); A(nm, {"type": "prism", "plan": {"sides": 8, "radius": R}, "height": h, "flatRoof": True, "at": [at(x, ch_, z)], "standsOn": [nm + " columns"]}, about=about)
        A(nm + " dome", {"type": "dome", "radius": R - .5, "thickness": 0, "sides": 32, "head": {"profile": "pointed", "spread": .15}, "at": [at(x, ch_ + h, z)], "standsOn": [nm]})
    pavilion("treasury", tx, tz, 4.0, 3.5, 4.6, "the DOME OF THE TREASURY (789), a strong-room on eight Roman columns, covered with mosaic"); pavilion("clock dome", 44.0, tz, 3.6, 2.8, .7, "the Dome of the Clock over against it")
    A("ablution house", {"type": "enclosure", "plan": {"rect": [7.2, 7.2]}, "thickness": .7, "height": 5.4, "glass": False, "openings": {"pattern": "3", "width": 1.5, "gap": .5, "pier": .7, "sill": 0, "springing": 3.2, "head": SEMI}, "at": [at(0, 0, zc)]}, about="the fountain of ablutions, a pavilion after the late Ottoman one"); A("ablution roof", {"type": "roof", "form": "pyramid", "width": 8.6, "length": 8.6, "pitch": 16, "at": [at(0, 5.4, zc)], "standsOn": ["ablution house"]}); b = Mesh(); b.lathe([(1.9, 0), (1.9, .8), (2.0, .9), (1.6, .9), (1.55, .4), (.25, .4), (.25, 1.5), (.7, 1.7), (.7, 1.8), (.0, 1.6)], 8, 0, zc); A("ablution basin", b.part())
    # the minarets
    def minaret(nm, x, z, w, hs, head, about):
        y = HW if abs(x) > 40 else HW
        A(nm, {"type": "enclosure", "plan": {"rect": [w, w]}, "thickness": 1.0, "height": hs[0], "glass": False, "tiers": [{"h": r4(hs[0] - 9), "openings": []}, {"openings": {"pattern": "2", "width": 1.0, "gap": .7, "pier": .9, "sill": 3.4, "springing": 5.6, "head": SEMI}}], "at": [at(x, 0, z)]}, about=about); y = hs[0]
        g = Mesh(); g.box(0, 0, w + .5, w + .5, y, y + .4); g.box(0, 0, w + 1.6, w + 1.6, y + .4, y + .75)
        for q in (-1, 1): g.box(q * (w / 2 + .7), 0, .12, w + 1.5, y + .75, y + 1.7); g.box(0, q * (w / 2 + .7), w + 1.5, .12, y + .75, y + 1.7)
        y += .75; r = w * .36
        for i, h in enumerate(hs[1:]):
            g.lathe([(r, y), (r, y + h - .8), (r + .35, y + h - .4), (r + .95, y + h - .15), (r + .95, y + h), (r + .95, y + h + .85), (r + .85, y + h + .85), (r + .85, y + h), (r * .8, y + h)], 8); y += h; r *= .8
        if head == "cone": g.lathe([(r, y), (r, y + 3.4), (r + .25, y + 3.6), (r + .25, y + 3.8), (.05, y + 13.0), (.1, y + 13.2), (.25, y + 13.6), (.0, y + 14.6)], 12); top = y + 14.6
        else: g.lathe([(r * .75, y), (r * .75, y + 3.4), (r, y + 3.8), (r * .7, y + 4.0), (r * .95, y + 5.2), (r * .9, y + 6.4), (r * .35, y + 7.8), (.1, y + 8.4), (.1, y + 9.4), (.28, y + 9.8), (.0, y + 10.4)], 12); top = y + 10.4
        A(nm + " upper", g.part(at=[at(x, 0, z)])); return top
    minaret("Minaret of Jesus", X - 4.0, -Z + 4.0, 6.6, [40.0, 11.6, 10.0], "cone", "the MINARET OF JESUS (1247, its head Ottoman), 77 m, down which he is to come on the last day"); minaret("Minaret of Qaitbay", -X + 4.0, -Z + 4.0, 6.4, [33.0, 10.0, 8.0], "bulb", "the Minaret of Qaitbay (1488)"); minaret("Minaret of the Bride", -3.0, Z - 2.6, 5.6, [36.0, 7.0, 5.0], "cone", "the Minaret of the Bride in the north wall, the oldest")
    # inside: the shrine of John the Baptist, mihrab, minbar, chandeliers
    sx, sz = 27.0, zi + aw * 1.5; A("shrine", {"type": "enclosure", "plan": {"rect": [6.6, 5.4]}, "thickness": .5, "height": 5.4, "openings": {"pattern": "3", "width": 1.1, "gap": .55, "pier": .6, "sill": .7, "springing": 3.2, "head": SEMI}, "at": [at(sx, 0, sz)]}, about="the SHRINE OF JOHN THE BAPTIST, green-paned and domed, where his head is said to lie"); A("shrine slab", box(7.0, 5.8, .3, [at(sx, 5.4, sz)])); A("shrine drum", {"type": "column", "radius": 2.2, "height": 1.0, "sides": 16, "at": [at(sx, 5.7, sz)]}); A("shrine dome", {"type": "dome", "radius": 2.2, "thickness": 0, "sides": 24, "head": {"profile": "pointed", "spread": .3}, "at": [at(sx, 6.7, sz)]})
    mihrab(A, zi + 1.4, 3.4, 7.0); mihrab(A, zi, 2.2, 4.6, nm="Companions' mihrab", x=34.0, about="the mihrab of the Companions of the Prophet"); mihrab(A, zi, 2.2, 4.6, nm="west mihrab", x=-34.0, about="the mihrab of the Hanafis"); minbar(A, 5.0, zi + 1.5, 17); ch_ = Mesh(); yl = 7.0
    ch_.rings([[(a * math.cos(2 * PI * i / 24), b_, a * math.sin(2 * PI * i / 24)) for a, b_ in ((1.7, yl), (1.78, yl), (1.78, yl + .25), (1.7, yl + .25))] for i in range(24)], caps=False, loop=True); [ch_.lathe([(.07, yl + .25), (.12, yl + .5), (.06, yl + .8), (.0, yl + .85)], 6, 1.74 * math.cos(PI / 6 * i), 1.74 * math.sin(PI / 6 * i)) for i in range(12)]; [ch_.rings([[(1.74 * q_ * math.cos(t) + .02 * e, yy, 1.74 * q_ * math.sin(t) + .02 * f) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q_, yy in ((1, yl + .2), (.02, yl + 2.2))]) for t in (0, 2 * PI / 3, 4 * PI / 3)]; ch_.box(0, 0, .04, .04, yl + 2.1, Hh + .05)
    A("chandeliers", ch_.part(at=[at(q * (TW + 5.2 * (2 * i + 1.5)), 0, zi + aw * (k + .5)) for q in (-1, 1) for i in range(5) for k in range(3) if not (q > 0 and i == 1 and k == 1)]), about="brass chandeliers")
    ST = ["#cdbd9c", "#bfae8b", "#dacdb0", "#a49472"]; MO = {"pattern": "mosaic/barada"}; GS = {"pattern": "mosaic/gold scales"}; W_ = {"color": "#5a3b22", "accent": "#c79a4b", "pat": "wood"}
    S.write("THE UMAYYAD MOSQUE, Damascus (al-Walid I, 706-15), on the ground of the temple of Jupiter and the church of St John, the oldest great mosque that still stands as it was planned. MEASURED (Wikipedia): 156 by 97 m, the hall 136 by 37 m, eleven arches a side of the transept in each of its two rows, the Dome of the Eagle 36 m high, the Minaret of Jesus 77 m. WELL KNOWN: the mosaics of gardens and rivers on the court's fronts, a pier after every two columns, the Dome of the Treasury on eight Roman columns, the shrine of John the Baptist. ESTIMATED: the court (122 m wide), the storeys, the other two minarets (about 62 and 56 m), the gates. NOT BUILT: the mosaics' own pictures (one landscape after them, repeated), Saladin's tomb outside, the shrine of Husayn, the marble grilles of the west gallery. (code/tools/archgen/early_mosques.py)",
            [{"parts": ["dome"], "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"}, {"parts": ["dome"], "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": ["carpets", "transept carpet"], "pattern": "carpets/prayer rows", "palette": "carpet-red"}, {"parts": ["treasury", "transept gable"], **MO}, {"parts": ["transept", "north gallery", "west gallery", "east gallery", "north gallery, upper", "west gallery, upper", "east gallery, upper"], "side": "out", "surface": "wall", "above": 6.4, **MO, "_about": "the mosaics"}, {"parts": ["mihrab hollow", "Companions' mihrab hollow", "west mihrab hollow"], **GS}, {"parts": ["chandeliers", "dome finial"], **GILT}, {"parts": ["minbar", "mihrab", "Companions' mihrab", "west mihrab", "mihrab colonnettes", "Companions' mihrab colonnettes", "west mihrab colonnettes", "shrine", "shrine slab", "shrine drum", "ablution basin"], "pattern": "stone/marble", "palette": "carrara"},
             {"parts": ["shrine dome"], "color": "#3f7d5c", "accent": "#2f6248"}, {"parts": ["ceiling", "ceiling beams", "north gallery ceiling", "side gallery ceilings", "transept ceiling"], **W_}, {"parts": ["columns", "gallery columns", "treasury columns", "clock dome columns"], "pattern": "stone/marble", "palette": ["#c9c0b2", "#b1a493", "#d8d2c7", "#8f8375"]}, {"parts": ["dome", "treasury dome", "clock dome dome", "aisle roofs", "transept roof north", "transept roof south", "ablution roof", "north gallery roof", "side gallery roofs"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead"}, 
             {"parts": ["ground"], "pattern": "stone/marble", "palette": ["#d6d0c3", "#c4bcac", "#e2ddd2", "#a9a08f"]}, {"parts": ["kind:glass"], "map": "opening", "pattern": "glass/grisaille lattice", "palette": "chartres"}, {"parts": ["hall west", "hall east", "transept", "wall south"], "surface": "wall", "side": "in", "below": 4.6, "pattern": "stone/revetment", "palette": "carrara"}, {"surface": "floor", "side": "in", "pattern": "carpets/prayer rows", "palette": "carpet-red"}, {"side": "in", "surface": "wall", "pattern": "stone/ashlar", "palette": ["#ddd2ba", "#d0c4a9", "#e8dfcb", "#b8ab8f"]}, {"pattern": "stone/ashlar", "palette": ST}],
            {"color": ST[0], "accent": ST[1], "pat": "ashlar"}, era="715-today", region="Syria")


ALL = {"ibn-tulun": tulun, "umayyad-mosque": umayyad}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
