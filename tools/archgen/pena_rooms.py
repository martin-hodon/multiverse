"""PENA PALACE (pena_palace.py): inside -- the vaults, the Stag Room's palm of stone, the chapel's altarpiece, the Great Hall's torch-bearers, the kitchen's copper --
and the rooms crowded as Queen Amelia and King Carlos left them in 1910."""
from collections import defaultdict
from pena_site import *

RI = random.Random(1910); MISS = set(); G_ = defaultdict(list); ITEMS = []; AFTER = []; LATE = {}
own = lambda role, name, key, make, at: Y.share(role, name, key, make, at)
#          width, depth, height, what may stand on it (height), item, options
K = {"sofa": (2.1, .85, 1.1), "settle": (1.46, .5, 1.54), "fauteuil": (.63, .6, .97), "baroque-armchair": (.66, .57, 1.23), "console-table": (1.02, .5, .78), "armoire": (1.9, .9, 2.28), "bookcase": (1.08, .42, 2.18), "bureau": (.92, .72, 1.04), "cassone": (1.64, .67, .68),
     "chest-of-drawers": (.95, .74, .85), "cupboard": (1.0, .5, 1.59), "dresser": (1.56, .52, 2.12), "gothic-chair": (.68, .54, 1.74), "gothic-chest": (1.2, .6, .67), "longcase-clock": (.55, .33, 2.25), "low-table": (.81, .81, .39), "tripod-table": (.7, .7, .72), "upright-piano": (1.5, .72, 1.28), "washstand": (1.0, .5, 1.1),
     "gate-leg-table": (1.2, 1.1, .72), "refectory-table": (2.23, .82, .76), "kitchen-table": (1.32, .75, .76), "folding-screen": (2.5, .2, 1.6), "roman-couch": (2.1, 1.0, .9), "bench": (1.43, .3, .45), "bathtub": (1.7, .8, .83), "four-poster": (2.19, 1.65, 2.47), "harpsichord": (2.3, .9, 1.06), "lectern": (.55, .5, 1.26), "joint-stool": (.45, .28, .52),
     "mantel": (1.7, .42, 1.25), "easel": (.8, .8, 1.9), "jar": (.5, .5, 1.1), "stove": (.7, .7, 2.2)}
TOPS = {"console-table": .785, "low-table": .392, "tripod-table": .722, "chest-of-drawers": .852, "gate-leg-table": .722, "cassone": .685, "gothic-chest": .67, "upright-piano": 1.282, "mantel": 1.215}
CLOTH = {"red": "damask-red", "green": "damask-green", "blue": "damask-blue", "velvet": "velvet-red", "moss": "velvet-green", "gold": "brocade"}


def shut(kind, fr, x, y, z, yaw):
    """does it stand in a door's way?"""
    w, d = K.get(kind, (.4, .4))[:2]; X, Z = fr.pt(x, z); t = fr.yaw + yaw; c, s = math.cos(t), math.sin(t); E_ = [(X + a * c + b * s, Z - a * s + b * c) for i in range(5) for j in range(5) for a, b in ((w * (i / 4 - .5), d * (j / 4 - .5)),)]
    for at, dw in [(d[0], d[1]) for d in W.doors] + [(o.place((o.t0 + o.t1) / 2, o.sill), o.w) for o in W.ops if o.kw.get('floor') is not None and getattr(o, 't0', None) is not None]:
        if abs(at[1] - Y0 - y) > .8: continue
        c, s = math.cos(at[3]), math.sin(at[3])
        if any(abs((p - at[0]) * c - (q - at[2]) * s) < dw / 2 + .12 and abs((p - at[0]) * s + (q - at[2]) * c) < 1.3 for p, q in E_): return True
def item(kind, fr, x, y, z, yaw=0, lib="furniture", solid=None, mats=None, **params):
    if lib == "furniture" and solid is None and shut(kind, fr, x, y, z, yaw): MISS.add((kind, *(r4(v) for v in fr.pt(x, z)), y)); return
    G_[(f"items/{lib}/{kind}", json_key(params), solid, json_key(mats or {}))].append(fr.place(x, y, z, yaw))
def carpet(fr, x, y, z, yaw, l, w): own(f"carpet {'red' if (l * 10) % 4 < 2 else 'blue'}", f"carpets {l} x {w}", 1, lambda: M3().block(-l / 2, l / 2, -w / 2, w / 2, -.006, .012), fr.place(x, y, z, yaw))
def light_(fr, x, y, z, yaw=0): own("gilt", "chandeliers", 1, small_lustre, fr.place(x, y, z, yaw)); own("candle", "chandeliers, candles", 1, lambda: candles([(.5 * math.cos(PI * i / 4), -1.02, .5 * math.sin(PI * i / 4)) for i in range(8)]), fr.place(x, y, z, yaw))
def small_lustre():
    m = lathe([(.02, 0), (.02, -.7), (.09, -.8), (.04, -.92), (.13, -1.1), (.05, -1.25), (.02, -1.38)], 8)
    for i in range(8): c, s = math.cos(PI * i / 4), math.sin(PI * i / 4); tube(m, [(.05 * c, -1.05, .05 * s), (.28 * c, -1.2, .28 * s), (.47 * c, -1.14, .47 * s), (.5 * c, -1.03, .5 * s)], .014, 3); m.rings([[(.5 * c + r * math.cos(a), y, .5 * s + r * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)] for y, r in ((-1.06, .02), (-1.02, .055))])
    return m
def json_key(d): return tuple(sorted(d.items()))


# ---- the palace's own small things, each drawn once ------------------------------------------------------------------
def vase(k=0):
    m = lathe([(.06, 0), (.11, .14), (.045, .28), (.07, .33)], 6); return m
def posy(k=0):
    m = M3(); [knob(m, (.08 * math.cos(2.1 * i), .36 + .05 * (i % 3), .08 * math.sin(2.1 * i)), .095, 2, 6) for i in range(3)]; return m
def lamp(k=0): return lathe([(.09, 0), (.025, .05), (.07, .26), (.03, .38)], 6)
def shade(k=0): return lathe([(.17, .36), (.08, .57)], 8)
def photo(k=0):
    m = M3(); m.rings([[(sx * r[0], .02 + (sy + 1) * r[1] / 2 + (.13 - r[1] / 2), z - .25 * (.02 + (sy + 1) * r[1] / 2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in (((.09, .24), 0), ((.09, .24), .03), ((.065, .19), .03), ((.065, .19), .02))]); return m
def trinket(fr, x, y, z, yaw, k):
    at = fr.place(x, y, z, yaw)
    if k == 0: own("porcelain", "vases", 1, vase, at); own("flowers", "flowers in vases", 1, posy, at)
    elif k == 1: own("gilt", "lamp stands", 1, lamp, at); own("lamp shade", "lamp shades", 1, shade, at)
    elif k == 2: own("gilt", "photograph frames", 1, photo, at)
    else: item("candlestick", fr, x, y, z, yaw, "tools", False)
def trinkets(kind, fr, x, y, z, yaw):
    if kind not in TOPS or (kind, *(r4(v) for v in fr.pt(x, z)), y) in MISS: return
    w = K[kind][0] * .34; h = y + TOPS[kind]; c, s = math.cos(yaw), math.sin(yaw); U = [(-w, RI.choice((0, 1, 2))), (w * .8, RI.choice((0, 2, 3)))] if w > .3 else [(0, RI.choice((0, 1)))]
    for u, k in U: trinket(fr, x + c * u, h, z - s * u, yaw + RI.uniform(-.3, .3), k)
def mantel():
    m = M3(); [m.block(s * .72 - .13, s * .72 + .13, -.2, .16, 0, 1.0) for s in (-1, 1)]; m.block(-.85, .85, -.2, .18, .95, 1.13); m.block(-.92, .92, -.2, .24, 1.13, 1.215); [m.block(s * .72 - .16, s * .72 + .16, -.2, .2, 0, .12) for s in (-1, 1)]; [knob(m, (x * .17, 1.04, .18), .055) for x in range(-4, 5)]; return m
def telegraph():
    """a dial telegraph of the 1860s: its box, the two bobbins, the reel of paper"""
    m = M3(); m.block(-.2, .2, -.13, .13, 0, .09); [m.lathe([(.035, .09), (.035, .2), (.045, .2), (.045, .22), (0, .22)], 8, x=x, z=-.04) for x in (-.13, -.04)]; tube(m, [(.12 + .08 * math.cos(a), .19 + .08 * math.sin(a), 0) for a in [PI * i / 5 for i in range(11)]], .02, 4); m.beam((-.17, .13, .08), (.06, .13, .08), .02, .02); return m
def hearth(): m = M3(); m.block(-.6, .6, -.2, -.02, 0, .95); return m
def fender(): m = M3(); tube(m, [(-.6, .12, .3), (.6, .12, .3)], .02, 5); [tube(m, [(-.6 + .12 * i, 0, .3), (-.6 + .12 * i, .12, .3)], .012, 4) for i in range(11)]; return m
def frame_(w, h): m = M3(); m.rings([[(sx * (w / 2 + a), sy * (h / 2 + a), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in ((.09, 0), (.09, .03), (.045, .06), (0, .025))]); return m
def canvas(w, h): b = Buf(); b.poly([(-w / 2, -h / 2, .028), (w / 2, -h / 2, .028), (w / 2, h / 2, .028), (-w / 2, h / 2, .028)], (0, 0, 1)); return b
PIC = {"landscape": (1.15, .8), "seapiece": (1.0, .65), "portrait": (.72, .95), "still life": (.75, .55)}
def picture(fr, x, y, z, yaw, k=None): k = k or RI.choice(list(PIC)); w, h = PIC[k]; at = fr.place(x, y, z, yaw); own("gilt", "picture frames", k, lambda: frame_(w, h), at); own(f"picture {k}", f"pictures, {k}", 1, lambda: canvas(w, h), at)
def plates(fr, x, y, z, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    for u, v in ((-.45, 0), (0, .28), (.45, 0), (0, -.24)): own("plate", "plates on the wall", 1, lambda: M3().rings([[(r * math.cos(2 * PI * i / 12), r * math.sin(2 * PI * i / 12), q) for i in range(12)] for r, q in ((.17, .035), (.12, .02), (.02, .02))]), fr.place(x + c * u, y + v, z - s * u, yaw))
def easel():
    m = M3(); [m.beam((s * .3, 0, .25), (s * .06, 1.85, -.02), .04, .03) for s in (-1, 1)]; m.beam((0, 0, -.45), (0, 1.8, -.06), .04, .03); m.block(-.38, .38, .06, .18, .7, .75); return m
def jar(): return lathe([(.14, 0), (.15, .05), (.24, .45), (.25, .62), (.14, .86), (.12, .95), (.18, 1.0)], 12)
def palm():
    b = Buf()
    for i in range(13):
        a = 2.4 * i; k = .55 + .45 * (i % 3) / 2; f = lambda r, y, w: (r * math.cos(a) - w * math.sin(a), y, r * math.sin(a) + w * math.cos(a)); P = [(0, .98, .012), (.13 * k, 1.35, .045), (.33 * k, 1.5 + .08 * (i % 2), .04), (.55 * k, 1.36, .004)]
        for (r0, y0, w0), (r1, y1, w1) in zip(P, P[1:]): q = [f(r0, y0, -w0), f(r1, y1, -w1), f(r1, y1, w1), f(r0, y0, w0)]; b.poly(q, (0, 1, 0)); b.poly([(x, y - .008, z) for x, y, z in q], (0, -1, 0))
    return b
def stove(): return lathe([(.34, 0), (.34, .25), (.3, .3), (.28, 1.2), (.33, 1.28), (.25, 1.35), (.24, 1.95), (.3, 2.05), (.12, 2.18), (.04, 2.35)], 10)
OWN = {"mantel": lambda at: (own("mantel stone", "chimneypieces", 1, mantel, at), own("soot", "hearths", 1, hearth, at), own("brass", "fenders", 1, fender, at)), "easel": lambda at: own("dark wood", "easels", 1, easel, at),
       "jar": lambda at: (own("porcelain", "great jars", 1, jar, at), own("fern", "palms in jars", 1, palm, at)), "stove": lambda at: own("tile stove", "tiled stoves", 1, stove, at)}


# ---- a room furnished: along its walls between doors and windows, a picture over each low piece, a group in the middle ----
WINS = []
def look():
    for o in W.ops:
        if not getattr(o, "t0", None) is None and any(getattr(h, "__qualname__", "").startswith("sash") for h in o.kw.get("dress", ())): WINS.append((o.pt(0, o.t0), o.sill, o.top, o.w, o))
def busy(fr, r, y, side):
    """what a wall holds already: doors (u, half) and windows (u, half, sill)"""
    x0, x1, z0, z1 = r; D, V = [], []
    for at, w, h, *_ in W.doors: a, c = fr.inv(at[0], at[2]); D.append((a, c, w / 2 + .3)) if abs(at[1] - Y0 - y) < .6 else None
    for (x, z), s, t, w, o in WINS: a, c = fr.inv(x, z); V.append((a, c, w / 2 + .32, s - y)) if y - .2 < s < y + 3 else None
    near = {"N": lambda a, c: abs(c - z0) < .75 and x0 - .3 < a < x1 + .3, "S": lambda a, c: abs(c - z1) < .75 and x0 - .3 < a < x1 + .3, "W": lambda a, c: abs(a - x0) < .75 and z0 - .3 < c < z1 + .3, "E": lambda a, c: abs(a - x1) < .75 and z0 - .3 < c < z1 + .3}[side]
    f = (lambda a, c: a) if side in "NS" else (lambda a, c: c); return [(f(a, c), h) for a, c, h in D if near(a, c)], [(f(a, c), h, s) for a, c, h, s in V if near(a, c)]
def spot(fr, r, side, u, off): x0, x1, z0, z1 = r; return {"N": (u, z0 + off, 0), "S": (u, z1 - off, PI), "W": (x0 + off, u, PI / 2), "E": (x1 - off, u, -PI / 2)}[side]
def span_(kind, x, z, yaw):
    w, d = K.get(kind, (.6, .6))[:2]; c, s = abs(math.cos(yaw)), abs(math.sin(yaw)); a, b = (w * c + d * s) / 2, (w * s + d * c) / 2; return x - a, x + a, z - b, z + b
def furnish(fr, r, y, walls, cloth="red", wood=None, middle=(), rug=None, hang="pictures", light=None, h=4.2, sides="NESW", gap=.22):
    BX = []; x0, x1, z0, z1 = r; L = list(walls); mats = {"cloth": CLOTH.get(cloth, cloth), **({"wood": wood} if wood else {})}; n = 0
    for side in sides:
        D, V = busy(fr, r, y, side); lo, hi = (x0, x1) if side in "NS" else (z0, z1); u = lo + (.35 if side in "NS" else .95); end = hi - (.35 if side in "NS" else .95)
        while u < end - .5 and L:
            for k in range(len(L)):
                w, d, t = K[L[k]][:3]; c = u + w / 2
                if u + w > end or any(abs(c - a) < b + w / 2 for a, b in D) or any(abs(c - a) < b + w / 2 and t > s + .06 for a, b, s in V): continue
                kind = L.pop(k); L.append(kind); x, z, yaw = spot(fr, r, side, c, d / 2 + .05)
                if kind in OWN:
                    if shut(kind, fr, x, y, z, yaw): u += .25; break
                    OWN[kind](fr.place(x, y, z, yaw))
                else: item(kind, fr, x, y, z, yaw, mats=mats if kind in ("sofa", "fauteuil", "baroque-armchair", "roman-couch") else ({"wood": wood} if wood and kind in ("armoire", "console-table", "bureau") else None))
                trinkets(kind, fr, x, y, z, yaw); n += 1; BX.append(span_(kind, x, z, yaw))
                if t < 1.5 and not any(abs(c - a) < b + .3 for a, b, s in V): px, pz, _ = spot(fr, r, side, c, .02); None if hang == "none" else (plates if hang == "plates" else picture)(fr, px, y + max(1.95, t + .75), pz, yaw) if hang != "mirror" or n % 3 else item("wall-mirror", fr, px, y + max(0, t - .8), pz, yaw, solid=False)
                u += w + gap; break
            else: u += .25
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if rug: carpet(fr, cx, y + .008, cz, 0 if x1 - x0 >= z1 - z0 else PI / 2, rug[0], rug[1])
    for kind, dx, dz, yaw in middle:
        if shut(kind, fr, cx + dx, y, cz + dz, yaw):      # (drawn aside from the door's way, clear of the rest)
            for _, a, b in sorted((math.hypot(a, b), a, b) for a in [i * .25 for i in range(-7, 8)] for b in [i * .25 for i in range(-7, 8)]):
                q = span_(kind, cx + dx + a, cz + dz + b, yaw)
                if q[0] < x0 + .1 or q[1] > x1 - .1 or q[2] < z0 + .1 or q[3] > z1 - .1 or any(q[0] < o[1] + .1 and o[0] < q[1] + .1 and q[2] < o[3] + .1 and o[2] < q[3] + .1 for o in BX) or shut(kind, fr, cx + dx + a, y, cz + dz + b, yaw): continue
                dx, dz = dx + a, dz + b; break
        BX.append(span_(kind, cx + dx, cz + dz, yaw))
        if kind in OWN: None if shut(kind, fr, cx + dx, y, cz + dz, yaw) else OWN[kind](fr.place(cx + dx, y, cz + dz, yaw))
        else: item(kind, fr, cx + dx, y, cz + dz, yaw, mats=mats if kind in ("sofa", "fauteuil", "baroque-armchair", "roman-couch") else None)
        trinkets(kind, fr, cx + dx, y, cz + dz, yaw)
    if light is not None: light_(fr, cx, y + h - .02, cz, 0); own("gilt", "ceiling roses", 1, lambda: lathe([(.03, -.12), (.2, -.05), (.32, -.02), (.36, 0)], 14), fr.place(cx, y + h, cz))
def around(k, R_=.95, a0=0, kind="fauteuil"): return [(kind, R_ * math.sin(a0 + 2 * PI * i / k), R_ * math.cos(a0 + 2 * PI * i / k), a0 + 2 * PI * i / k + PI) for i in range(k)]
def drapes():
    """curtains of the upholstered rooms, a pelmet over them"""
    INN = [(ROOMS[n][0], ROOMS[n][1]) for n in ROOMS if any(w in n for w in ("Great Hall", "Triton room", "Indian", "tower", "Queen's", "King's studio", "King's bedroom", "King's dress", "chamberlain", "waiting", "tea", "lady", "ladies", "adjutant", "princes")) and "bathroom" not in n]
    for (x, z), s, t, w, o in WINS:
        p = o.pt(0, o.t0 - .3)
        if not any(inside(p, P) and y < s < y + 3.5 for P, y in INN): continue
        y = next(y for P, y in INN if inside(p, P) and y < s < y + 3.5); H_ = min(t + .3, y + (3.9 if y > 6 else 2.85)) - y; q = o.pt(0, o.t0 - .02); at = SITE.place(q[0], y, q[1], o.yaw() + PI)
        def cloth(w=w, H_=H_):
            b = Buf()
            for sd in (-1, 1):
                n = 7; R_ = [[(sd * (w / 2 + .26 - (i / n) * (.36 if v == H_ else .3 if v > 1 else .24)), v, .07 + .035 * (i % 2)) for i in range(n + 1)] for v in (.03, 1.1, H_)]
                for A_, B_ in zip(R_, R_[1:]): [b.poly([A_[i], A_[i + 1], B_[i + 1], B_[i]], (0, 0, 1)) for i in range(n)]
            for i in range(8): x0, x1 = -w / 2 - .3 + (w + .6) * i / 8, -w / 2 - .3 + (w + .6) * (i + 1) / 8; d = lambda i: .22 + .1 * abs(math.sin(PI * i / 2.66)); b.poly([(x0, H_ + .08, .16), (x1, H_ + .08, .16), (x1, H_ - d(i + 1), .16), (x0, H_ - d(i), .16)], (0, 0, 1))
            return b
        own("curtain red" if y > 6 else "curtain green", "curtains", (r4(w), r4(H_)), cloth, at); own("gilt", "curtain rails", r4(w), lambda w=w: M3().block(-w / 2 - .34, w / 2 + .34, 0, .19, 0, .07), [at[0], r4(at[1] + H_ + .06), at[2], at[3]])


def vaults():
    """the vaulted rooms"""
    def bays(role, name, fr, xs, zs, ys, yc, n=8, ribs="stone trim", boss=True, w=.14, d=.14):
        m = M3()
        for x0, x1 in zip(xs, xs[1:]):
            for z0, z1 in zip(zs, zs[1:]):
                Y.put(role, name, vault(x0, x1, z0, z1, ys, yc, n), [fr.place()])
                if ribs: rib(m, (x0, z0), (x1, z1), ys, yc, w, d, n); rib(m, (x1, z0), (x0, z1), ys, yc, w, d, n)
                if boss: m.lathe([(.02, yc - .22), (.13, yc - .16), (.16, yc - .05), (.1, yc + .02)], 8, x=(x0 + x1) / 2, z=(z0 + z1) / 2)
        if ribs: Y.put(ribs, f"{name}, ribs", m, [fr.place()])
    bays("vault web", "vault of the vaulted hall", N, (-13.8, -9.85, -5.9), (-10.4, -6.9, -3.4), G + 1.75, G + 3.05); col("stone trim", "vaulted hall column", [(-9.85, G, -6.9, 0)], 1.85, .2, 12)
    bays("vault web", "vault of the carriage passage", N, (-17.3, -14.6), (-10.9, -8.2, -5.5, -2.8), 3.7, 5.65); bays("vault web", "vault of the Triton passage", N, (.1, 3.8), (-10.4, -6.95, -3.5), 3.9, 5.95)
    bays("vault web", "vault of the dining room", M, (5.6, 10.8), (-12.2, -7.8, -3.4), B + 1.3, B + 3.05, 10, w=.2, d=.18); m = M3()
    for z0, z1 in ((-12.2, -7.8), (-7.8, -3.4)):      # (its net: ribs between the middles of the sides)
        c = ((5.6 + 10.8) / 2, (z0 + z1) / 2)
        for q in ((5.6, c[1]), (10.8, c[1]), (c[0], z0), (c[0], z1)): f = (lambda t: B + 3.02); m.bar([(c[0] + (q[0] - c[0]) * t, f(t), c[1] + (q[1] - c[1]) * t) for t in (0, .5, 1)], [(-.07, .03), (-.05, -.12), (.05, -.12), (.07, .03)])
    Y.put("stone trim", "dining room net", m, [M.place()])
    bays("vault web", "vault of the kitchen", N, (-54.3, -48.7, -44.2, -39.5), (-3.7, 1.7, 7.1), KF + 1.75, KF + 4.25, ribs=None, boss=False)
    for x in (-48.7, -44.2): Y.put("stone trim", "kitchen piers", M3().box(x, 1.7, .62, .62, KF, KF + 1.6).box(x, 1.7, .76, .76, KF + 1.6, KF + 1.78)); Y.put("stone trim", "kitchen piers", M3().box(x, 1.7, .74, .74, KF, KF + .22))
    bays("vault web", "vault of the chapel", C, (.8, 5.45, 10.1, 15.0), (.8, 6.7), 10.6, 13.1, 10, w=.18, d=.2)
    for y, h, nm in ((B, 3.1, "lower"), (A, 3.7, "upper")):      # (the cloister: white webs, dark bosses)
        xs, zs = (11.4, 13.35, 15.62, 17.9, 20.17, 22.45, 24.5), (-21.7, -19.95, -17.62, -15.3, -12.97, -10.65, -8.9); m, b = M3(), M3(); web = Buf(); ys, yc = y + h - .95, y + h - .08
        for i in range(6):
            for j in range(6):
                if 0 < i < 5 and 0 < j < 5: continue
                w_ = vault(xs[i], xs[i + 1], zs[j], zs[j + 1], ys, yc, 4); o = len(web.V); web.V += w_.V; web.F += [tuple(q + o for q in f) for f in w_.F]
                c = ((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2); rib(m, (xs[i], zs[j]), (xs[i + 1], zs[j + 1]), ys, yc, .1, .09, 4); rib(m, (xs[i + 1], zs[j]), (xs[i], zs[j + 1]), ys, yc, .1, .09, 4); b.lathe([(.02, yc - .17), (.09, yc - .13), (.11, yc - .03)], 6, x=c[0], z=c[1])
        Y.put("vault web", f"vaults of the {nm} cloister", web, [M.place()]); Y.put("stone trim", f"vaults of the {nm} cloister, ribs", m, [M.place()]); Y.put("dark boss", f"vaults of the {nm} cloister, bosses", b, [M.place()])


def antlers():
    m = M3()
    for s in (-1, 1): tube(m, [(s * .06, .3, .3), (s * .2, .46, .24), (s * .34, .7, .2), (s * .33, .95, .26)], [.026, .023, .019, .008], 5); [tube(m, [a, b_], [.018, .005], 4) for a, b_ in (((s * .1, .36, .29), (s * .16, .42, .5)), ((s * .26, .56, .22), (s * .3, .62, .42)), ((s * .34, .72, .2), (s * .52, .88, .22)), ((s * .34, .8, .22), (s * .22, 1.0, .2)))]
    return m
def deer():
    m = M3(); tube(m, [(0, -.12, 0), (0, .02, .14), (0, .2, .24)], [.17, .13, .1], 8); tube(m, [(0, .26, .2), (0, .24, .32), (0, .16, .44), (0, .1, .54)], [.085, .1, .065, .045], 8); ellipsoid(m, (0, .23, .22), (.1, .1, .1), 7, 4); [ellipsoid(m, (s * .15, .3, .2), (.085, .035, .03), 5, 3) for s in (-1, 1)]; return m
def stag_room():
    c = TW; prof = [(.42, 3.0), (.62, 3.9), (1.1, 4.8), (1.9, 5.55), (2.8, 5.95), (3.6, 5.95), (4.3, 5.6), (4.75, 5.0), (5.02, 4.2)]; b = Buf(); n = 40; p = lambda r, y, i: (c[0] + r * math.cos(2 * PI * i / n), y, c[1] + r * math.sin(2 * PI * i / n))
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(n): m_ = 2 * PI * (i + .5) / n; dr, dy = r1 - r0, y1 - y0; b.poly([p(r0, y0, i), p(r0, y0, i + 1), p(r1, y1, i + 1), p(r1, y1, i)], (dy * math.cos(m_), -dr, dy * math.sin(m_)))
    Y.put("vault web", "Stag Room vault", b)
    m = M3()
    for k in range(20): a = 2 * PI * (k + .5) / 20; tube(m, [(c[0] + (r + .0) * math.cos(a), y - .03, c[1] + r * math.sin(a)) for r, y in prof], [.05, .06, .07, .075, .075, .07, .065, .06, .05], 5)
    Y.put("palm rib", "Stag Room ribs, the palm's branches", m)
    Y.put("palm rib", "Stag Room column", lathe([(.75, -.9), (.75, -.65), (.55, -.5), (.4, -.35), *[(.36 + .035 * (k % 2), -.3 + .25 * k) for k in range(12)], (.42, 2.7), (.55, 2.85), (.5, 3.1)], 14, x=c[0], z=c[1]))
    f = Buf()
    for i in range(12):
        a = 2 * PI * i / 12; q = lambda r, y, w: (c[0] + r * math.cos(a) - w * math.sin(a), y, c[1] + r * math.sin(a) + w * math.cos(a)); L = [(.45, 2.75, .05), (.7, 3.05, .12), (.95, 3.0, .11), (1.1, 2.75, .02)]
        for (r0, y0, w0), (r1, y1, w1) in zip(L, L[1:]): P = [q(r0, y0, -w0), q(r1, y1, -w1), q(r1, y1, w1), q(r0, y0, w0)]; f.poly(P, (0, 1, 0)); f.poly([(x, y - .02, z) for x, y, z in P], (0, -1, 0))
    Y.put("palm rib", "Stag Room palm leaves", f)
    for k in range(20):
        a = -40 + 18 * k; th = math.radians(a); x, z = polar(TW, 4.9, a); yaw = math.atan2(-math.cos(th), -math.sin(th))
        if k not in (0,): own("deer", "stags' heads", 1, deer, SITE.place(x, 2.45, z, yaw)); own("antler", "stags' antlers", 1, antlers, SITE.place(x, 2.45, z, yaw)); own("dark wood", "stags' shields", 1, lambda: M3().rings([[(u, v, w) for u, v in ((-.2, .25), (-.2, -.12), (0, -.36), (.2, -.12), (.2, .25), (0, .34))] for w in (-.05, .035)]), SITE.place(x, 2.45, z, yaw))
        if k % 2 and k not in (1, 19): x, z = polar(TW, 4.45, a); item("gothic-chair" if k % 4 == 1 else "settle", SITE, x, -.9, z, yaw)
    for k in range(7): a = 45 * k + 20; x, z = polar(TW, 2.05, a); th = math.radians(a); item("gothic-chair", SITE, x, -.9, z, math.atan2(-math.cos(th), -math.sin(th)))
    Y.put("dark wood", "Stag Room round table", lathe([(1.5, -.18), (1.5, -.12), (.76, -.12)], 28, x=c[0], z=c[1])); Y.put("dark wood", "Stag Room round table", lathe([(.78, -.2), (1.5, -.2), (1.5, -.17)], 28, x=c[0], z=c[1])); [Y.put("dark wood", "Stag Room table legs", M3().box(*polar(TW, 1.25, 60 * k), .12, .12, -.9, -.19)) for k in range(6)]
    for k in range(8): x, z = polar(TW, 1.18, 45 * k + 20); item("plate", SITE, x, -.115, z, 0, "tableware", False); x, z = polar(TW, .98, 45 * k + 34); item("goblet", SITE, x, -.115, z, 0, "tableware", False)


def person(k):
    """a Turkish torch-bearer of the Great Hall, a little over life size: 1 face and hands, 2 jacket, sash, slippers and plinth, 3 the wide trousers"""
    m = M3(); E = lambda c, r, n=10, j=7: ellipsoid(m, c, r, n, j); A_ = (((-.21, 1.55, 0), (-.34, 1.32, .06), (-.24, 1.26, .27)), ((.21, 1.55, 0), (.37, 1.38, .1), (.19, 1.6, .29)))
    if k == 1:
        m.lathe([(.075, 1.58), (.066, 1.78)], 9, z=.01); E((0, 1.885, .025), (.09, .125, .105), 12, 9); m.rings([[(sx * w, y, z) for sx, z in ((-1, .11), (1, .11), (.4, z1), (-.4, z1))] for w, y, z1 in ((.02, 1.845, .165), (.017, 1.87, .155), (.008, 1.92, .13))])
        for s in (-1, 1): E((s * .09, 1.875, .02), (.015, .03, .02), 5, 3)
        for p, q in ((A_[0][2], (-.045, 1.27, .345)), (A_[1][2], (.04, 1.63, .35))): tube(m, [p, q], [.036, .03], 6); E(q, (.045, .05, .042), 7, 5)
    elif k == 2:
        m.lathe([(.38, 0), (.4, .05), (.35, .1), (.35, .28), (.39, .33), (.02, .34)], 14); m.lathe([(.2, 1.0), (.215, 1.15), (.235, 1.38), (.22, 1.52), (.14, 1.6), (.085, 1.64), (.09, 1.7), (.075, 1.7)], 12); m.lathe([(.215, .98), (.235, 1.03), (.235, 1.1), (.215, 1.15)], 12); E((0, 1.785, .115), (.055, .02, .025), 7, 4)
        for q in A_: tube(m, q, [.09, .085, .06], 8)
        for s in (-1, 1): E((s * .125, .385, .07), (.052, .045, .14), 8, 4); knob(m, (s * .036, 1.9, .118), .012)
    else:
        m.lathe([(.2, 1.06), (.235, .98), (.25, .88), (.22, .78), (.1, .74)], 14, z=.01)
        for s in (-1, 1): m.lathe([(.05, .4), (.055, .5), (.1, .53), (.142, .6), (.155, .68), (.15, .78), (.13, .9)], 12, x=s * .125, z=.01)
    return m
def turban():
    m = M3(); [tube(m, [(.1 * math.cos(a) * (1.1 - .15 * k), 1.965 + .055 * k + .02 * math.sin(a * 2 + k), .02 + .105 * math.sin(a) * (1.1 - .15 * k)) for a in [2 * PI * i / 10 for i in range(11)]], .05, 6) for k in range(3)]; ellipsoid(m, (0, 2.1, .02), (.06, .07, .06), 7, 4); return m
def torch():
    m = M3(); m.lathe([(.05, .36), (.022, .4), (.022, 1.9), (.05, 1.95), (.03, 2.0), (.03, 2.35), (.08, 2.42), (.03, 2.5), (.03, 2.8), (.02, 2.95)], 7, z=.36)
    for k in range(9): a = 2 * PI * k / 9; y0 = 2.38; r = .34 - .08 * (k % 2); q = (r * math.cos(a), .36 + r * math.sin(a)); tube(m, [(0, y0, .36), (q[0] * .6, y0 - .06, .36 + (q[1] - .36) * .6), (q[0], y0 + .1 + .2 * (k % 2), q[1])], .013, 4); m.lathe([(.04, 0), (.045, .02), (.015, .03)], 6, x=q[0], z=q[1], y=y0 + .1 + .2 * (k % 2)) if False else m.box(q[0], q[1], .07, .07, y0 + .1 + .2 * (k % 2), y0 + .12 + .2 * (k % 2))
    return m
def candles(P): m = M3(); [m.box(x, z, .024, .024, y, y + .14) for x, y, z in P]; return m
TORCH = [(lambda a, r: (r * math.cos(a), 2.5 + .2 * (k % 2), .36 + r * math.sin(a)))(2 * PI * k / 9, .34 - .08 * (k % 2)) for k in range(9)]
def lustre():
    """the Great Hall's chandelier of gilt bronze, three crowns of lights"""
    m = M3(); m.lathe([(.03, 0), (.03, -.9), (.12, -1.0), (.05, -1.1), (.16, -1.3), (.1, -1.5), (.06, -1.6), (.2, -1.85), (.24, -2.0), (.1, -2.2), (.03, -2.4)], 10); P = []
    for n, r, y in ((8, .55, -1.05), (12, .95, -1.45), (16, 1.3, -1.9)):
        tube(m, [(r * .8 * math.cos(2 * PI * i / 20), y - .06, r * .8 * math.sin(2 * PI * i / 20)) for i in range(21)], .025, 4)
        for k in range(n): a = 2 * PI * k / n; c, s = math.cos(a), math.sin(a); tube(m, [(.06 * c, y, .06 * s), (r * .5 * c, y - .14, r * .5 * s), (r * .85 * c, y - .1, r * .85 * s), (r * c, y + .06, r * s)], .016, 4); m.box(r * c, r * s, .08, .08, y + .05, y + .07); P.append((r * c, y + .07, r * s))
    return m, P
def great_hall():
    r = (-25.7, -5.9, -10.4, -3.4); cx, cz = -15.8, -6.9; m, P = lustre()
    for x in (-20.6, -11.0): Y.share("gilt", "Great Hall chandeliers", 1, lambda: m, SITE.place(x, A + 5.2, cz)); Y.share("candle", "Great Hall chandeliers, candles", 1, lambda: candles(P), SITE.place(x, A + 5.2, cz)); carpet(SITE, x, A + .008, cz, 0, 5.2, 3.4)
    for x, z, yaw in ((-25.15, -7.5, PI / 2), (-25.15, -4.2, PI / 2), (-6.45, -6.2, -PI / 2), (-6.45, -4.2, -PI / 2)): at = SITE.place(x, A, z, yaw); own("skin", "Turkish torch-bearers, faces and hands", 1, lambda: person(1), at); own("robe", "Turkish torch-bearers, jackets", 1, lambda: person(2), at); own("breeches", "Turkish torch-bearers, trousers", 1, lambda: person(3), at); own("turban", "Turkish torch-bearers, turbans", 1, turban, at); own("gilt", "Turkish torch-bearers, torches", 1, torch, at); own("candle", "Turkish torch-bearers, candles", 1, lambda: candles(TORCH), at)
    furnish(SITE, (-24.7, -6.9, -10.4, -3.4), A, ["sofa", "console-table", "baroque-armchair", "cassone", "baroque-armchair", "jar", "sofa", "console-table", "fauteuil", "mantel"], "green", hang="mirror", sides="NS")
    for x in (-20.6, -11.0): [item("sofa", SITE, x + s * 0, A, cz + s * .5, 0 if s > 0 else PI, mats={"cloth": "damask-green"}) for s in (-1, 1)]; [item("tripod-table", SITE, x + s * 1.7, A, cz) for s in (-1, 1)]; [trinkets("tripod-table", SITE, x + s * 1.7, A, cz, 0) for s in (-1, 1)]; [item("fauteuil", SITE, x + s * 2.6, A, cz, -s * PI / 2, mats={"cloth": "damask-red"}) for s in (-1, 1)]
    item("upright-piano", SITE, -15.8, A, -6.9 - .4, PI); item("joint-stool", SITE, -15.8, A, -8.1); trinkets("upright-piano", SITE, -15.8, A, -7.3, PI)
    m = M3()      # (ribs of stucco across the ceiling, a rail of pilasters on the walls)
    for x in (-22.4, -19.1, -15.8, -12.5, -9.2): m.bar([(x, A + 5.2, -10.4), (x, A + 5.2, -3.4)], [(-.16, .02), (-.12, -.16), (.12, -.16), (.16, .02)])
    Y.put("stucco trim", "Great Hall ceiling ribs", m)


def saint():
    m = M3(); m.lathe([(.17, 0), (.18, .05), (.13, .5), (.16, .75), (.13, .98), (.05, 1.04)], 9); ellipsoid(m, (0, 1.14, .01), (.065, .09, .075), 7, 5); [tube(m, [(s * .13, .95, .02), (s * .19, .75, .06), (s * .06, .72, .16)], [.05, .05, .03], 5) for s in (-1, 1)]; return m
def chapel():
    c0, d0 = 14.95, 3.75; y0 = FC + .5; al, bl = M3(), M3(); f = C.place(c0, 0, d0, -PI / 2)      # (local: x across, z out into the nave)
    al.block(-2.6, 2.6, 0, .55, y0, y0 + 1.0); bl.block(-2.7, 2.7, 0, .6, y0 + 1.0, y0 + 1.12); al.block(-2.6, 2.6, 0, .2, y0 + 1.12, y0 + 5.4); nb = Buf(); T_ = [1.12, 2.75, 4.2]
    for y, h in ((1.12, 1.63), (2.75, 1.45)):
        for u in (-2.45, -1.25, 1.25, 2.45): bl.lathe([(.1, y0 + y), (.1, y0 + y + .08), (.07, y0 + y + .14), (.06, y0 + y + h - .22), (.1, y0 + y + h - .1), (.11, y0 + y + h - .08)], 8, x=u, z=.38); al.block(u - .16, u + .16, .15, .5, y0 + y + h - .1, y0 + y + h)
        bl.block(-2.7, 2.7, 0, .56, y0 + y + h - .02, y0 + y + h + .12)
        for u in (-1.85, 1.85): outline = [(-.42, .02), *[(-.42 * math.cos(PI * i / 10), h * .58 + .42 * math.sin(PI * i / 10)) for i in range(11)], (.42, .02)]; al.rings([[(u + a * k, y0 + y + b_ * (1 if k < 1.05 else 1.04), z) for a, b_ in outline] for k, z in ((1.14, .19), (1.14, .27), (1, .27), (.96, .2))]); nb.poly([(u + a * .95, y0 + y + b_ * .97, .285) for a, b_ in outline], (0, 0, 1)); Y.share("alabaster", "altarpiece saints", 1, saint, C.place(c0 - .4, y0 + y + .02, d0 + u, -PI / 2))
    al.rings([[(a * k, y0 + 1.15 + b_ * k, z) for a, b_ in [(-1.0, 0), *[(-1.0 * math.cos(PI * i / 14), 1.7 + 1.0 * math.sin(PI * i / 14)) for i in range(15)], (1.0, 0)]] for k, z in ((1.1, .18), (1.1, .4), (.98, .4), (.93, .24))])
    nb.poly([(a * .92, y0 + 1.15 + b_ * .92, .415) for a, b_ in [(-1.0, 0), *[(-1.0 * math.cos(PI * i / 14), 1.7 + 1.0 * math.sin(PI * i / 14)) for i in range(15)], (1.0, 0)]], (0, 0, 1)); nb.poly([(-1.45 * math.cos(PI * i / 14), y0 + 4.36 + 1.15 * math.sin(PI * i / 14), .352) for i in range(15)], (0, 0, 1)); Y.put("niche shade", "altarpiece, grounds of the niches", nb, [f])
    al.lathe([(.36, y0 + 1.12), (.36, y0 + 1.3), (.28, y0 + 1.4), (.28, y0 + 1.95), (.34, y0 + 2.0), (.2, y0 + 2.25), (.05, y0 + 2.45), (.02, y0 + 2.7)], 12, z=.42); O = [(-1.6, y0 + 4.32), *[(-1.6 * math.cos(PI * i / 16), y0 + 4.32 + 1.35 * math.sin(PI * i / 16)) for i in range(17)], (1.6, y0 + 4.32)]
    al.rings([[(a, b_, z) for a, b_ in O] for z in (.02, .34)]); bl.bar([(a, b_, .3) for a, b_ in O[1:-1]], [(-.1, -.06), (.1, -.06), (.1, .1), (-.1, .1)]); [ellipsoid(al, (s * 2.1, y0 + 4.55, .3), (.17, .3, .17), 8, 5) for s in (-1, 1)]
    for u, v, s in ((0, 3.0, 1.0), (-.45, 2.9, .8), (.45, 2.9, .8), (0, 4.4, .95)): Y.share("alabaster", "altarpiece saints", 1, saint, C.place(c0 - .56, y0 + v, d0 + u, -PI / 2))
    Y.put("alabaster", "altarpiece, alabaster", al, [f]); Y.put("black marble", "altarpiece, black limestone", bl, [f]); own("alabaster", "altar", 1, lambda: M3().block(-1.3, 1.3, -.4, .4, 0, .95).block(-1.4, 1.4, -.46, .46, .95, 1.04), C.place(13.6, y0, d0, -PI / 2))
    for s in (-.9, .9): item("candlestick", C, 13.6, y0 + 1.04, d0 + s, 0, "tools", False)
    for c in (2.9, 3.9, 4.9): [item("bench", C, c, FC, d, PI / 2) for d in (2.0, 5.5)]
    for d in (1.1, 6.4): [item("gothic-chair", C, c, y0, d, 0 if d < 3 else PI) for c in ((9.8, 10.6, 11.4, 12.2) if d > 3 else (8.0, 8.8, 11.6, 12.4))]
    item("lectern", C, 9.4, y0, 2.2, -PI / 2); carpet(C, 11.4, y0 + .008, d0, 0, 3.4, 1.7); own("brass", "sanctuary lamp", 1, lambda: lathe([(.012, 0), (.012, -2.6), (.09, -2.7), (.14, -2.85), (.08, -3.0), (.02, -3.1)], 8), C.place(7.8, 13.0, d0))
    m = M3(); m.block(-2.9, -.8, -.05, .05, 0, .95); m.block(.8, 2.9, -.05, .05, 0, .95); Y.put("dark wood", "chancel rail", m, [C.place(6.35, FC, d0, PI / 2)])


def cloister():
    q = M.pt(17.9, -15.3); shell_ = Buf(); n = 24
    for (r0, y0), (r1, y1) in (((.2, .95), (.75, 1.08)), ((.75, 1.08), (1.25, 1.4))):
        for i in range(n):
            a, e = 2 * PI * i / n, 2 * PI * (i + 1) / n; k = lambda j, r: r * (1 + .05 * (-1) ** j); p = lambda j, t, r, y: (k(j, r) * math.cos(t), y + (.05 * (-1) ** j if r > 1 else 0), k(j, r) * math.sin(t)); P = [p(i, a, r0, y0), p(i + 1, e, r0, y0), p(i + 1, e, r1, y1), p(i, a, r1, y1)]; shell_.poly(P, (0, 1, 0)); shell_.poly([(x, y - .07, z) for x, y, z in P], (0, -1, 0))
    at = [SITE.place(q[0], B, q[1])]; Y.put("carved stone", "shell fountain foot", lathe([(.8, 0), (.8, .18), (.45, .3), (.3, .55), (.36, .8), (.5, .96), (.2, 1.0)], 14), at); Y.put("carved stone", "shell fountain", shell_, at); Y.put("fern", "ferns in the shell", treefern(1, 1.0)[1], at); Y.put("soil", "earth in the shell", lathe([(.9, 1.12), (.02, 1.2)], 14), at)
    for a, b in ((14.5, -18.8), (21.3, -18.8), (14.5, -11.8), (21.3, -11.8)): at = M.place(a, B, b); own("porcelain", "great jars", 1, jar, at); own("fern", "palms in jars", 1, palm, at)
    for a, b, yw in ((12.0, -12.0, PI / 2), (12.0, -20.0, PI / 2), (23.9, -13.5, -PI / 2), (18.0, -21.2, 0), (20.4, -9.4, PI)):
        for y in (B, A): item("bench", M, a, y, b, yw)


def pan():
    m = M3(); m.lathe([(.02, 0), (.12, 0), (.14, .015), (.145, .11)], 8); m.rings([[(.14 + x, .1 + v, u) for u, v in ((-.014, -.006), (.014, -.006), (.014, .006), (-.014, .006))] for x in (0, .24)]); m.V = [(-z, .24 - x, y) for x, y, z in m.V]; return m
def kitchen():
    x0, x1, z0, z1 = -54.3, -39.5, -3.7, 7.1; m = M3(); L = [(-54.25, z, PI / 2) for z in (1.6, 2.2, 2.8)] + [(-54.25, z, PI / 2) for z in (5.2, 5.8, 6.4)] + [(x, z0 + .05, 0) for x in (-53.6, -53.0, -52.4, -51.8, -51.2, -48.3, -47.7, -45.2, -44.6, -44.0)] + [(x, z1 - .05, PI) for x in (-53.8, -53.2, -49.8, -49.2, -48.6, -48.0, -47.4, -46.9, -44.4)] + [(x1 - .05, z, -PI / 2) for z in (-.8, -.2, .4, 1.0, 1.6, 2.2, 2.8)]
    for x, z, yaw in L:
        for k, y in enumerate((KF + 1.52, KF + 1.98)):
            a = SITE.place(x, y, z, yaw); own("copper", "copper pans", 1, pan, a)
            own("iron", "pan rails", 1, lambda: M3().block(-.3, .3, 0, .02, .1, .13), SITE.place(x, y - .05, z, yaw))
    # the range under its hood, brick and iron
    Y.put("iron", "kitchen range", M3().block(-52.6, -49.7, 2.7, 4.0, KF, KF + .82).block(-52.7, -49.6, 2.6, 4.1, KF + .82, KF + .88)); h = M3(); [h.block(-52.55 + .72 * i, -51.95 + .72 * i, 4.0, 4.03, KF + .2, KF + .65) for i in range(4)]; tube(h, [(-52.6, KF + .74, 4.16), (-49.7, KF + .74, 4.16)], .02, 6); Y.put("brass", "range doors", h)
    b = Buf(); O_ = [(-52.8, 2.5), (-49.5, 2.5), (-49.5, 4.2), (-52.8, 4.2)]; I_ = [(-51.9, 3.0), (-50.4, 3.0), (-50.4, 3.7), (-51.9, 3.7)]; ys = [(O_, .72), (O_, .95), (I_, 1.95), (I_, 3.0)]      # (the smoke hood over it, on iron rods)
    for (P0, h0), (P1, h1) in zip(ys, ys[1:]):
        for i in range(4): j = (i + 1) % 4; q = [(P0[i][0], h0, P0[i][1]), (P0[j][0], h0, P0[j][1]), (P1[j][0], h1, P1[j][1]), (P1[i][0], h1, P1[i][1])]; nx = (P0[j][1] - P0[i][1], .5, -(P0[j][0] - P0[i][0])); b.poly(q, nx); b.poly(q, tuple(-c for c in nx))
    Y.put("kitchen wall", "smoke hood", b); own("copper", "copper band of the hood", 1, lambda: M3().rings([[(x, y, z) for x, z in ((-52.84, 2.46), (-49.46, 2.46), (-49.46, 4.24), (-52.84, 4.24))] for y in (.7, .78)]), SITE.place())
    for x, z, k in ((-52.1, 3.0, "cauldron"), (-51.4, 3.6, "cooking-pot"), (-50.7, 3.0, "kettle"), (-50.1, 3.6, "cooking-pot"), (-51.3, 2.95, "frying-pan")): item(k, SITE, x, KF + .885, z, .4, "tableware", False)
    for x in (-46.6, -42.0): [item("kitchen-table", SITE, x + s * .67, KF, -1.0 if x < -44 else 4.0) for s in (-1, 1)]; [item(k, SITE, x - 1.0 + .45 * i, KF + .765, (-1.0 if x < -44 else 4.0) + .12 * (-1) ** i, i, "tableware", False) for i, k in enumerate(("bowl", "jug", "plate", "cooking-pot", "plate"))]
    furnish(SITE, (x0, x1, z0, z1), KF, ["dresser", "cupboard", "dresser", "joint-stool"], hang="none", sides="NE") if False else None
    for x, z, yaw, k in ((-49.9, -3.4, 0, "dresser"), (-47.2, 6.8, PI, "cupboard") if False else (-53.2, 6.75, PI, "dresser"), (-39.85, -2.6, -PI / 2, "cupboard"), (-39.85, 5.6, -PI / 2, "dresser"), (-48.6, 6.8, PI, "cupboard")): item(k, SITE, x, KF, z, yaw)
    for x, z in ((-53.7, -3.1), (-53.1, -3.2), (-40.0, 3.3)): item("storage-jar", SITE, x, KF, z, 0, "tools")
    furnish(SITE, (-54.3, -48.3, 7.9, 14.4), KF, ["cupboard", "bench", "dresser", "gothic-chest", "cupboard", "bench"], hang="plates", middle=[("kitchen-table", 0, 0, 0), ("bench", 0, .75, PI), ("bench", 0, -.75, 0)], h=3.6)


def terrace():
    """the Queen's Terrace: the sundial with the little cannon that the noon sun fires"""
    x, z = 20.0, 6.0; Y.put("stone trim", "sundial cannon, its pillar", lathe([(.5, A), (.5, A + .15), (.28, A + .25), (.22, A + .8), (.42, A + .92), (.42, A + 1.0)], 12, x=x, z=z)); m = M3(); m.lathe([(.05, 0), (.062, .02), (.055, .2), (.04, .5), (.05, .55), (.02, .56)], 10); m.V = [(a, c * .1 + 1.12, b_ - .25) for a, b_, c in [(p[0], p[1], p[2] * 10) for p in m.V]]; m.block(-.09, .09, -.18, .12, 1.0, 1.09); tube(m, [(-.16, 1.0, 0), (-.16, 1.4, -.05), (.16, 1.4, -.05), (.16, 1.0, 0)], .012, 5); Y.put("bronze figure", "sundial cannon", m, [SITE.place(x, A, z, .5)])
    for px, pz in ((23.3, 5.3), (26.4, 14.0), (18.7, 5.2)): own("porcelain", "great jars", 1, jar, SITE.place(px, A, pz)); own("fern", "palms in jars", 1, palm, SITE.place(px, A, pz))
    for x, z, yaw in ((22.7, 2.2, 1.2), (26.6, 8.6, .9 - PI), (45.4, 6.2, .5), (-16.0, -12.2, 0), (-8.5, -12.2, 0), (-3.4, -26.4, 0), (7.0, -25.7, -.4)): item("bench", SITE, x, B if x > 40 else G if z < -11 else A, z, yaw)
    for x, z, yaw in ((-24.6, -13.0, 0), (-19.5, -12.5, 0), (6.0, -12.4, 0), (-5.0, -25.2, 0), (4.0, -27.2, 0), (9.5, -25.4, 0), (-12.4, -20.6, 0), (9.0, 2.4, .2)): own("porcelain", "great jars", 1, jar, SITE.place(x, G, z)); own("fern", "palms in jars", 1, palm, SITE.place(x, G, z))


def rooms():
    R_ = {n: (M, ROOM_B[n][0], ROOM_B[n][1], ROOM_B[n][2]) for n in ROOM_B}
    mb = lambda n, *a, **k: furnish(*R_[n][:3], *a, h=R_[n][3], **k)
    P_ = ["console-table", "fauteuil", "cassone", "baroque-armchair", "cupboard", "jar"]
    mb("dining room", ["dresser", "console-table", "dresser", "cupboard", "longcase-clock", "console-table"], hang="plates"); cx, cz = 8.2, -7.8
    for k in (-1, 0, 1): item("refectory-table", M, cx, B, cz + 2.23 * k, PI / 2)
    for k in range(7):
        for s in (-1, 1): z = cz - 3.0 + 1.0 * k; item("baroque-armchair", M, cx + s * .85, B, z, -s * PI / 2, mats={"cloth": "leather-red"}); item("plate", M, cx + s * .27, B + .765, z, 0, "tableware", False); item("goblet", M, cx + s * .2, B + .765, z + .2, 0, "tableware", False)
    for z in (-2.2, 0, 2.2): trinket(M, cx, B + .765, cz + z, 0, 0 if z == 0 else 3)
    mb("pantry", ["cupboard", "dresser", "cupboard", "kitchen-table", "dresser"], hang="plates")
    mb("King's studio", ["bureau", "easel", "bookcase", "fauteuil", "cassone", "easel", "mantel", "bookcase"], "moss", rug=(3.0, 2.0), middle=[("easel", -.6, .2, .4), ("joint-stool", -.4, 1.1, 0), ("fauteuil", 1.1, .2, -1.2)], light=1)
    mb("King's bedroom", ["armoire", "chest-of-drawers", "fauteuil", "mantel", "bureau", "console-table", "gothic-chest"], "red", rug=(4.0, 2.4), middle=[("four-poster", -.8, 0, 0), ("fauteuil", 1.5, .3, -.9), ("tripod-table", 1.55, -.8, 0)], light=1)
    mb("King's bathroom", ["washstand", "cupboard", "fauteuil", "washstand", "console-table"], "blue", hang="mirror", middle=[("bathtub", 0, 0, PI / 2)])
    mb("King's dressing room", ["armoire", "chest-of-drawers", "bureau", "armoire", "console-table", "fauteuil"], "blue", rug=(3.0, 2.0), hang="mirror", middle=[("tripod-table", 0, .2, 0), ("fauteuil", .1, 1.1, PI), ("fauteuil", -.2, -.8, 0)], light=1)
    mb("chamberlain's room", ["bookcase", "bureau", "sofa", "armoire", "console-table", "cassone", "fauteuil"], "moss", rug=(4.0, 2.2), middle=[("gate-leg-table", 0, 1.2, 0), ("fauteuil", 0, 2.2, PI), ("fauteuil", 0, .2, 0), ("four-poster", 0, -1.9, PI / 2)], light=1)
    BLK = "ebony"
    mb("waiting room", ["sofa", "console-table", "baroque-armchair", "cupboard", "jar", "baroque-armchair"], "red", BLK, rug=(3.2, 2.0), middle=[("low-table", 0, 0, 0), *around(3, 1.05, .5, "baroque-armchair")], light=1)
    mb("tea room", ["console-table", "sofa", "fauteuil", "cassone", "jar", "fauteuil", "mantel"], "blue", BLK, rug=(3.4, 2.4), hang="mirror", middle=[("gate-leg-table", 0, 0, 0), *around(4, 1.32, PI / 4)], light=1)
    mb("Queen's cabinet", ["bureau", "upright-piano", "sofa", "console-table", "bookcase", "fauteuil", "jar", "mantel"], "red", BLK, rug=(4.0, 2.4), middle=[("low-table", 0, -.6, 0), *around(3, 1.0, .3)[:0], ("sofa", 0, .55, PI), ("fauteuil", -.95, -1.3, .6), ("fauteuil", .95, -1.3, -.6)], light=1)
    mb("Queen's bedroom", ["armoire", "console-table", "chest-of-drawers", "fauteuil", "mantel", "bureau", "cassone", "fauteuil"], "gold", BLK, rug=(4.6, 2.8), hang="mirror", middle=[("four-poster", 1.2, .1, 0), ("low-table", -1.6, 0, 0), ("fauteuil", -1.7, .95, PI), ("fauteuil", -1.7, -.95, 0)], light=1)
    mb("Queen's dressing room", ["armoire", "chest-of-drawers", "console-table", "fauteuil", "armoire", "sofa"], "green", rug=(3.0, 2.0), hang="mirror", middle=[("tripod-table", 0, 0, 0), ("fauteuil", .1, -.95, 0), ("folding-screen", 0, 1.0, PI)], light=1)
    mb("Queen's bathroom", ["washstand", "cupboard", "washstand", "fauteuil", "console-table"], "blue", hang="mirror", middle=[("bathtub", 0, 0, 0)])
    mb("Queen's study", ["bookcase", "bureau", "sofa", "bookcase", "console-table", "easel", "mantel"], "moss", rug=(4.0, 2.2), middle=[("gate-leg-table", 0, .9, 0), ("fauteuil", 0, 1.85, PI), ("fauteuil", 0, -.1, 0), ("easel", .4, -1.6, 2.6)], light=1)
    mb("lady-in-waiting's room", ["armoire", "bureau", "chest-of-drawers", "fauteuil", "console-table", "sofa"], "blue", rug=(3.6, 2.2), middle=[("four-poster", 0, -1.2, PI / 2), ("tripod-table", 0, 1.1, 0), ("fauteuil", 0, 1.95, PI)], light=1)
    mb("ladies' sitting room", ["sofa", "upright-piano", "bookcase", "console-table", "fauteuil", "cassone", "jar"], "green", rug=(3.6, 2.2), middle=[("low-table", 0, 0, 0), *around(4, 1.05, .4)], light=1)
    mb("Arab Room", ["roman-couch", "low-table", "roman-couch", "jar"], "red", rug=(2.6, 1.8), hang="none", middle=[("low-table", 0, 0, 0)], light=1)
    n_ = lambda r, y, *a, **k: furnish(N, r, y, *a, **k)
    n_((-25.7, -18.1, -10.4, -3.4), G, ["gothic-chest", "bench", "cupboard", "settle", "gothic-chair", "bench"], middle=[("refectory-table", 0, 0, 0), ("bench", 0, .8, PI), ("bench", 0, -.8, 0)], h=3.1); n_((-13.8, -5.9, -10.4, -3.4), G, ["settle", "gothic-chest", "gothic-chair", "cassone", "jar"], h=3.1)
    n_((-25.7, -18.1, -10.4, -3.4), B, ["armoire", "bureau", "bookcase", "fauteuil", "chest-of-drawers", "sofa", "mantel"], "moss", rug=(4.6, 2.6), middle=[("four-poster", -1.4, 0, 0), ("gate-leg-table", 1.6, 0, 0), ("fauteuil", 1.6, 1.0, PI), ("fauteuil", 1.6, -1.0, 0)], light=1, h=3.1)
    n_((-13.8, -5.9, -10.4, -3.4), B, ["dresser", "console-table", "cupboard", "longcase-clock", "mantel", "console-table"], "red", rug=(5.0, 2.6), hang="plates", middle=[("refectory-table", 0, 0, 0), *[("baroque-armchair", dx, s * .85, 0 if s < 0 else PI) for dx in (-.75, 0, .75) for s in (-1, 1)]], light=1, h=3.1)
    n_((-.4, 4.4, -10.2, -3.5), A, ["sofa", "bureau", "console-table", "fauteuil", "upright-piano", "jar"], "blue", BLK, rug=(3.6, 2.4), hang="mirror", middle=[("low-table", 0, 1.0, 0), ("fauteuil", -.9, 1.7, 2.4), ("fauteuil", .9, 1.7, -2.4), ("sofa", 0, -.3, 0)], light=1, h=4.9)
    n_((5.2, 8.6, -10.2, -2.3), A, ["console-table", "cupboard", "baroque-armchair", "cassone", "jar", "baroque-armchair"], "gold", BLK, rug=(4.2, 1.5), light=1, h=4.8)
    furnish(C, (6.3, 10.0, 8.4, 16.4), A, ["cassone", "cupboard", "settle", "armoire", "gothic-chest"], hang="pictures", h=4.6); furnish(C, (10.7, 16.4, 8.4, 12.9), A, ["cupboard", "gothic-chest", "cupboard", "bookcase"], hang="pictures", middle=[("refectory-table", 0, 0, 0)], light=1, h=4.6)
    furnish(M, (1.4, 4.9, -16.0, -9.0), B, ["cupboard", "dresser", "bookcase", "cupboard", "console-table"], hang="plates", h=3.1, sides="NSE"); furnish(M, (1.4, 4.9, -16.0, -9.0), G, ["settle", "gothic-chest", "bench"], h=3.1, sides="NSE"); furnish(M, (1.4, 4.9, -25.0, -16.6), G, ["settle", "cassone", "gothic-chair", "jar"], h=6.3, sides="NSW")
    furnish(M, (25.2, 30.1, -7.5, -.7), A, [], h=4.2) if False else None
    for y, cl, mid_ in ((A, "green", [("sofa", 0, 1.0, PI), ("low-table", 0, 0, 0), ("upright-piano", 0, 1.8, 0)]), (UP, "moss", [("four-poster", 0, 0, 0), ("low-table", 0, 1.6, 0)])):      # (the round rooms of the great tower)
        carpet(SITE, *(TW[0], y + .008, TW[1]), 0, 5.0, 3.6); light_(SITE, TW[0], y + (5.55 if y == A else 4.55), TW[1], 0)
        for k, dx, dz, yw in mid_: item(k, SITE, TW[0] + dx, y, TW[1] + dz, yw, mats={"cloth": CLOTH[cl]} if k == "sofa" else None); trinkets(k, SITE, TW[0] + dx, y, TW[1] + dz, yw)
        for i, k in enumerate(("console-table", "sofa", "cupboard", "fauteuil", "bureau", "cassone", "fauteuil", "chest-of-drawers", "bookcase", "sofa")):
            a = -40 + 36 * i + 18; w, d, t = K[k]; p = polar(TW, 4.93 - d / 2 - .12 - w * w / 40, a); th = math.radians(a); yaw = math.atan2(-math.cos(th), -math.sin(th))
            if any(math.dist(p, (at[0], at[2])) < w / 2 + 1.15 and abs(at[1] - Y0 - y) < .7 for at, *_ in W.doors) or (y == UP and math.dist(p, TT) < 4.6): continue
            if t > .9 and any(math.dist(p, q) < w / 2 + .9 and y < s < y + 2 for q, s, *_ in WINS): k = "cassone"
            item(k, SITE, p[0], y, p[1], yaw, mats={"cloth": CLOTH[cl]} if k in ("sofa", "fauteuil") else None); trinkets(k, SITE, p[0], y, p[1], yaw)
    # the king's bust on the main stair, the gallery's long runner
    at = M.place(8.2, G, -23.6); Y.put("mantel stone", "bust of the king, its pillar", lathe([(.3, B / 2), (.3, B / 2 + .1), (.2, B / 2 + .18), (.18, B / 2 + 1.05), (.27, B / 2 + 1.15)], 10), [at]); m = M3(); ellipsoid(m, (0, B / 2 + 1.42, 0), (.24, .2, .14), 9, 5); m.lathe([(.07, B / 2 + 1.55), (.065, B / 2 + 1.7)], 8); ellipsoid(m, (0, B / 2 + 1.82, .02), (.09, .13, .11), 9, 6); ellipsoid(m, (0, B / 2 + 1.74, .1), (.065, .05, .045), 7, 4); m.lathe([(.12, B / 2 + 1.13), (.1, B / 2 + 1.28)], 8); Y.put("alabaster", "bust of the king", m, [at])
    for x, z, yaw in ((11.5, -10.4, 0), (14.2, -10.4, 0), (17.0, -10.4, 0)): item("console-table" if x != 14.2 else "cassone", SITE, x, A, z, yaw, mats={"wood": "ebony"} if x != 14.2 else None); trinkets("console-table" if x != 14.2 else "cassone", SITE, x, A, z, yaw); picture(SITE, x, A + 2.4, -10.77, 0)
    carpet(SITE, 14.0, A + .008, -9.0, -.04, 6.0, 1.6)
    for n, (fr, r, y, h) in R_.items():
        if n in ("pantry", "main stair", "stair to the upper cloister"): continue
    for k in range(5): x, y, z, yaw = M.place(7.0 + .02, G, -18.6); 
    item("cassone", M, 7.0, G, -16.75, PI); trinkets("cassone", M, 7.0, G, -16.75, PI)
    for a, b, yaw in ((-6.0, 0, 0),): pass
    for x, z in ((-4.75, 6.75),): col("stone trim", "telegraph room column", [(x, .1, z, 0)], 2.75, .16, 12); [item("bench", SITE, *(lambda p: (p[0], .1, p[1]))(polar((x, z), 2.35, a)), math.atan2(-math.cos(math.radians(a)), -math.sin(math.radians(a)))) for a in (20, 90, 160)]; q = polar((x, z), 1.75, 328); item("console-table", SITE, q[0], .1, q[1], math.radians(90 - 328) + PI); own("brass", "telegraph instruments", 1, telegraph, SITE.place(q[0], .1 + .785, q[1], math.radians(90 - 328) + PI)); item("joint-stool", SITE, *(lambda p: (p[0], .1, p[1]))(polar((x, z), 1.05, 318))); [picture(SITE, *(lambda p: (p[0], 1.9, p[1]))(polar((x, z), 2.655, a)), math.atan2(-math.cos(math.radians(a)), -math.sin(math.radians(a))), "seapiece") for a in (-52 + 0, 20, 92, 164)]


def close():
    print('left out before doors:', len(MISS), sorted((m[0], round(m[1]), round(m[2]), m[3]) for m in MISS))
    for i, ((it, params, solid, mats), at) in enumerate(sorted(G_.items(), key=lambda q: str(q[0]))):
        d = {"type": "item", "item": it, "at": at, **({"params": dict(params)} if params else {}), **({"materials": dict(mats)} if mats else {}), **({"solid": solid} if solid is not None else {})}; ITEMS.append((f"{it.split('/')[-1]} {i + 1}", d, None))


LATE_ = ("vases", "flowers in", "lamp s", "photograph", "copper pans", "plates on", "picture", "chandeliers", "ceiling roses", "curtain", "candle", "sanctuary", "altarpiece saints", "fern", "palms in", "kerbs of", "drawbridge", "terrace blind", "telegraph instr", "window surrounds plain 2", "carpets", "fenders", "great jars", "pan rails", "merlons", "scallop", "Great Hall ch", "earth in")
AFTER += [look, vaults, stag_room, great_hall, chapel, cloister, kitchen, terrace, rooms, drapes, close]
