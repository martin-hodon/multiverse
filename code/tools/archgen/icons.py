# THREE LANDMARKS OF THE 20TH CENTURY (2026-12-29), at their true size, all to be walked:
#   space-needle        Seattle, Edward E. Carlson, John Graham and Victor Steinbrueck, 1962
#   lotus-temple        Delhi, Fariborz Sahba, 1986
#   hallgrimskirkja     Reykjavik, Gudjon Samuelsson, 1945-86
#     python3 code/tools/archgen/icons.py [name...]
# WELL KNOWN and ESTIMATED: over each building's function. Around each only its own ground.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import POINTED, at, r4
from monument import box
from meshkit import Mesh
from statuary import statue, FACE_PZ
from ravenna import rails
from towers import Tower, cw, lengths, SR, G, WHITE
from towers_east import O, PAVE, Q, SHAFT, STEEL, T2, glass, lit, order, turned

WELL = SR + .03                                                                      # (a lift's well through what is turned about it)
lerp = lambda a, b, k: a + (b - a) * k
polar = lambda r, t, y: (r * math.sin(t), y, r * math.cos(t))
turns = lambda n, t0=0.0, y=0.0: [at(0, y, 0, t0 + T2 * k / n) for k in range(n)]


def along(P, v):
    """the point at the share v of a smooth curve through the points P (Catmull-Rom)"""
    s = min(max(v, 0), 1) * (len(P) - 1); i = min(int(s), len(P) - 2); t = s - i; a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
    return [.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s_) * t * t + (3 * q - p - 3 * r + s_) * t ** 3) for p, q, r, s_ in zip(a, b, c, d)]


def rib_ring(L, mid, w, d):
    """the rings of a flat rib under the curve L about x = mid"""
    def inward(i): p, q = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; l = math.dist(p, q); return (-(q[1] - p[1]) / l, (q[0] - p[0]) / l)
    return [[(mid + x + n[0] * u, y + n[1] * u, z) for z, u in ((-w, -.05), (w, -.05), (w, d), (-w, d))] for i, (x, y) in enumerate(L) for n in (inward(i),)]


def finish(T, about, rules, stone, year, region, **facts):
    T.write(about + " (code/tools/archgen/icons.py)", rules, {"color": stone[0], "accent": stone[1], "pat": "plaster"}, era=year, region=region, facts={k: {"value": v, "src": "Wikipedia"} for k, v in facts.items()})


# ---- THE SPACE NEEDLE -------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: 184 m high, its top house 42 m across, the open deck at 158.5 m, the turning glass floor under it, the Skyline level at 30 m, three pairs of steel legs drawn in to a waist at
# 114 m. ESTIMATED: the legs' spread (18 m from the middle at the ground, 4.7 at the waist), their boxes, the storeys of the top house. NOT BUILT: the shop's ramp round the foot, the lifts on the core's outside (one runs inside).
def needle():
    T = Tower("space-needle", "Space Needle"); A = T.A; WAIST, LOUPE, DECK = 114.0, 152.0, 158.5
    A("plaza", {"type": "column", "radius": 26, "height": G, "sides": 48, "at": O, "walked": True})
    spread = lambda y: along([(18.0,), (13.2,), (9.0,), (6.0,), (4.7,), (6.4,), (12.6,)], y / WAIST * 4 / 6 if y <= WAIST else (4 + 2 * (y - WAIST) / (150.5 - WAIST)) / 6)[0]
    def leg(side):
        """one steel box of a pair, along the leg's curve"""
        ring = lambda y: [(side * 1.15 + sx * lerp(.62, .4, y / 150), y, spread(y) + sz * lerp(1.3, .6, min(1, y / WAIST))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return [ring(150.5 * i / 30) for i in range(31)]
    A("legs", Mesh().rings(leg(-1)).rings(leg(1)).part(at=turns(3)), about="THREE PAIRS OF LEGS of welded steel, drawn in to a waist and opening again under the top house")
    ys = [12 + 11.5 * i for i in range(13)]; X = [[*polar(spread(a) * .98, 0, a), *polar(3.0, 0, a)] for a in ys]; A("leg ties", rails([[l[0] + s, *l[1:3], l[3] + s, *l[4:]] for l in X for s in (-1.15, 1.15)] + [[-1.15, a, spread(a), 1.15, a, spread(a)] for a in ys], .18) | {"at": turns(3)}, about="what ties the legs to the core")
    A("core", turned([(3.2, 5.2), (2.8, 147), (WELL, 147), (WELL, 5.2)], 6).part(at=O), about="THE CORE: lifts and 848 steps")
    A("skyline level", turned([(8, 29.0), (14.6, 30.4), (15.2, 31.2), (15.2, 35.0), (14.2, 35.6), (3.0, 36.2), (3.0, 29.0)], 48).part(at=O), about="the SKYLINE LEVEL at 30 m, a banquet hall")
    A("skyline glass", turned([(15.3, 31.5), (15.3, 34.6), (15.1, 34.6), (15.1, 31.5)], 48).part(at=O))
    h0 = 5.0; A("hall", {"type": "enclosure", "plan": {"sides": 18, "radius": 11}, "thickness": .25, "height": h0, "interior": True, "openings": [], "faces": lit(11, 18, h0, (0, 6, 12)), "at": [at(0, G, 0)]}, about="THE HALL at its foot"); A("hall roof", turned([(12.4, G + h0 - .02), (12.4, G + h0 + .5), (WELL, G + h0 + .5), (WELL, G + h0 - .02)], 36).part(at=O))
    # the top house: a dish, the turning storey, the halo, the deck, the roof
    A("dish", turned([(2.9, 146.4), (6.5, 147.4), (12.4, 150.4), (14.4, LOUPE - .5), (14.4, LOUPE), (WELL, LOUPE), (WELL, 146.4)], 60).part(at=O, walked=True), about="THE TOP HOUSE: its dish")
    hh = 3.4; A("loupe", {"type": "enclosure", "plan": {"sides": 36, "radius": 14.2}, "thickness": .1, "height": hh, "interior": True, "openings": [], "faces": lit(14.2, 36, hh, sill=.1), "at": [at(0, LOUPE, 0)]}, about="THE LOUPE at 152 m, the storey that turns once an hour, once the Eye of the Needle restaurant")
    y = LOUPE + hh; A("deck", turned([(15.4, y - .02), (18.6, DECK - 1.1), (18.6, DECK), (WELL, DECK), (WELL, y - .02)], 60).part(at=O, walked=True), about="THE DECK at 158.5 m, open all round")
    A("halo", turned([(18.4, DECK - 2.0), (21.0, DECK - 1.7), (21.0, DECK - 1.1), (18.4, DECK - 1.2)], 72).part(at=O), about="THE HALO, 42 m across, what makes a saucer of it"); A("halo fins", rails([[0, y + .2, 15.2, 0, DECK - 1.65, 20.8]], .13) | {"at": turns(48)})
    A("deck glass", turned([(18.4, DECK), (18.9, DECK + 1.5), (18.82, DECK + 1.5), (18.32, DECK)], 48).part(at=O), about="leaning panes in place of the old cage"); A("deck rail", rails([[*polar(18.86, T2 * k / 48, DECK + 1.5), *polar(18.86, T2 * (k + 1) / 48, DECK + 1.5)] for k in range(48)], .04))
    hd = 3.5; A("deck room", {"type": "enclosure", "plan": {"sides": 18, "radius": 11.6}, "thickness": .15, "height": hd, "interior": True, "openings": [], "faces": lit(11.6, 18, hd, (0, 3, 6, 9, 12, 15), .5), "at": [at(0, DECK, 0)]}, about="the room behind the deck")
    y = DECK + hd; A("roof", turned([(11.6, y - .02), (15.6, y + .1), (15.7, y + .5), (11.0, y + 1.7), (6.4, y + 3.4), (6.2, y + 4.6), (5.0, y + 5.4), (.35, y + 9.0), (.05, y + 9.0), (.05, y + 4.0), (WELL, y + 4.0), (WELL, y - .02)], 60).part(at=O), about="its roof, a low cone")
    A("spire", {"type": "column", "radius": .34, "height": r4(184.4 - y - 8.9), "sides": 10, "taper": .3, "at": [at(0, y + 8.9, 0)]}, about="THE SPIRE, to 184 m")
    T.elevator([(G, h0), (LOUPE, hh), (DECK, hd)], 4.5); T.items("tables", "furniture/tripod-table", [(*polar(12.2, T2 * k / 12, LOUPE), 0) for k in range(12)]); T.items("hall sofas", "furniture/sofa", [(*polar(7.5, T2 * (k + .5) / 3, G), math.degrees(T2 * (k + .5) / 3)) for k in range(3)])
    order(T, ["plaza"], ["leg ties"])
    finish(T, "THE SPACE NEEDLE, Seattle (Edward E. Carlson, John Graham, Victor Steinbrueck, 1961-62), raised for the World's Fair: a saucer on a tripod. WELL KNOWN: 184 m, 42 m across the top house, the deck at 158.5 m. ESTIMATED: the legs' spread, the storeys. The hall, the Loupe and the deck are walked, a lift between.",
           [glass(["deck glass", "hall glass", "loupe glass", "deck room glass"], .22), glass(["skyline glass"], .85, "#4c5a62", "#3f4c54"), PAVE(["plaza"]), PAVE(["dish", "deck"], ("#8f9392", "#838786", "#9b9f9e", "#6d7170")), SHAFT, {"parts": ["core"], "color": "#a9adad", "accent": "#8f9494", "pat": "metal", "moss": False}, {"parts": ["roof"], "side": "out", "color": "#efeee8", "accent": "#d9d7cf", "pat": "plaster", "moss": False}, STEEL],
           ("#e6e9ea", "#aeb6b9"), "1962", "Pacific Northwest", height=184)


# ---- THE LOTUS TEMPLE ----------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: 27 free-standing petals clad in white marble from Penteli, in threes round nine sides: the entrance leaves opening outward, the outer leaves leaning in over the hall's edge, the inner leaves a bud
# 34.3 m high; nine doors to one hall 70 m across with its podium, seats for 1300 (2500 at most); nine pools. ESTIMATED: the petals' curves (spheres, cones and toruses in truth), the inner dome with its ribs, the benches.
# NOT BUILT: the gardens, the information centre.
def petal(profile, half, bow, thick, cup=0.0, n=10, m=18):
    """a leaf standing on its foot, seen from outside: profile [(r, y)] its middle line, `half` [widths] its half width from foot to tip, `bow` how far its edges are rounded back, `cup` how far they rise"""
    def ring(v):
        r, y = along(profile, v); a, b = along(profile, v - .01), along(profile, v + .01); d = math.dist(a, b); nr, ny = (b[1] - a[1]) / d, -(b[0] - a[0]) / d; w = max(.06, along([(h,) for h in half], v)[0])
        skin = lambda t: [(u * w, y + ny * t + cup * w * u * u, r + nr * t - bow * w * u * u) for u in [2 * i / n - 1 for i in range(n + 1)]]
        return skin(0) + skin(-thick)[::-1]
    return Mesh().rings([ring(i / m) for i in range(m + 1)])


def lotus():
    T = Tower("lotus-temple", "Lotus Temple"); A = T.A; N = 9; STEP, NS = .18, 8; F = r4(G + STEP * NS); door = T2 / N
    A("plaza", {"type": "column", "radius": 60, "height": G, "sides": 72, "at": O, "walked": True})
    for k in range(NS): A(f"podium {k + 1}", {"type": "column", "radius": r4(38 - .42 * k), "height": STEP, "sides": 72, "at": [at(0, G + STEP * k, 0)], "walked": True}, about="the podium's steps, all round" if not k else None)
    # the hall: a ring of glass, a roof over it, the dome on that
    R, H, D = 26.0, 5.0, 21.6; A("hall", {"type": "enclosure", "plan": {"sides": 4 * N, "radius": R}, "thickness": .3, "height": H, "interior": True, "openings": [], "faces": lit(R, 4 * N, H, [k for k in range(4 * N) if k % 4 in (0, 3)], .4), "at": [at(0, F, 0, door / 8)]}, about="THE HALL, nine doors to it, no side the front")
    y = F + H; dome = lambda e, m=16: [(r4((D + e) * math.cos(t)), r4(y + 1.3 + (21.5 + e) * math.sin(t))) for t in [1.36 * i / m for i in range(m + 1)]]
    A("hall roof", turned([(R + 1.4, y - .02), (R + 1.4, y + .5), (D + .6, y + 1.9), (D, y + 1.3), (D, y - .02)], 72).part(at=O)); A("dome", turned(dome(.3) + dome(0)[::-1], 72).part(at=O), about="THE INNER DOME on its ribs"); p = dome(-.05)
    A("dome ribs", rails([[0, a[1], a[0], 0, b[1], b[0]] for a, b in zip(p, p[1:])], .16) | {"at": turns(54)}, about="54 ribs, crossing daylight"); r, yt = p[-1]; A("oculus", turned([(r + .5, yt), (r + .5, yt + .3), (.05, yt + 1.4), (.05, yt)], 36).part(at=O), about="the light in the bud's heart")
    A("columns", {"type": "column", "radius": .42, "height": H, "sides": 16, "at": [at(*polar(D + .1, door * (k + s * .27), F)) for k in range(N) for s in (-1, 1)]}, about="what the dome stands on")
    # the petals
    A("inner leaves", petal([(24.6, y + .2), (25.6, 15), (23.4, 22), (18.0, 28.6), (9.6, 34.27)], [6.4, 8.6, 8.8, 7.2, 4.0, .06], .42, .3).part(at=turns(N, door / 2)), about="THE INNER LEAVES, nine, a bud not quite open, 34 m high")
    A("outer leaves", petal([(29.4, F), (31.6, 7), (32.0, 13), (29.6, 18.4), (24.6, 22.5)], [5.4, 8.0, 8.8, 7.4, 4.2, .06], .42, .3).part(at=turns(N, door / 2)), about="THE OUTER LEAVES, nine, folded in over the hall's edge")
    A("entrance leaves", petal([(27.0, y + .2), (30.0, y + .9), (33.6, y + 2.2), (37.4, y + 4.6)], [7.0, 7.4, 5.6, 3.0, .06], 0, .3, .3, 10, 12).part(at=turns(N)), about="THE ENTRANCE LEAVES, nine, turned outward over the doors")
    # the pools between the ways to the doors
    def sector(r0, r1, half, y, n=9): q = lambda i: lerp(-half, half, i / n); return [polar(r1, q(i), y) for i in range(n + 1)] + [polar(r0, q(n - i), y) for i in range(n + 1)]
    pool = lambda d, y: sector(41 + d, 55.5 - d, .235 - d / 48, y); A("pool rims", Mesh().rings([pool(0, G), pool(0, G + .45), pool(.45, G + .45), pool(.45, G)], loop=True).part(at=turns(N, door / 2)), about="NINE POOLS, the leaves the flower floats on"); A("water", Mesh().rings([pool(.46, G), pool(.46, G + .3)]).part(at=turns(N, door / 2)))
    seat = Mesh(); seat.box(0, 0, 2.5, .42, 0, .44); seat.box(0, .24, 2.5, .07, .4, .9); rows = [at(*polar(r, t, F), t) for r in (8.5, 10, 11.5, 13, 14.5, 16, 17.5) for k in range(round(T2 * r / 2.9)) for t in [T2 * k / round(T2 * r / 2.9)] if min(abs((t + door / 2) % door - door / 2), 9) * r > 2.1]
    A("benches", seat.part(at=rows), about="benches facing the middle, ways between them to all nine doors"); A("dais", {"type": "column", "radius": 3.2, "height": .18, "sides": 36, "at": [at(0, F, 0)], "walked": True}); T.items("lectern", "furniture/lectern", [(0, r4(F + .18), 0, 0)], about="no pulpit, no image: only a stand to read the scriptures of all faiths from")
    order(T, ["plaza"], ["inner leaves", "outer leaves", "entrance leaves"]); MARBLE = {"pattern": "stone/marble", "palette": ["#f1efe8", "#e8e5dc", "#f8f6f1", "#d6d2c8"]}
    finish(T, "THE LOTUS TEMPLE, the Bahai House of Worship in Delhi (Fariborz Sahba, 1986): a flower of 27 marble petals afloat on nine pools. WELL KNOWN: 34.3 m high, 70 m across, nine doors, 1300 seats. ESTIMATED: the petals' curves, the inner dome. The hall is walked. NOT BUILT: the gardens.",
           [glass(["hall glass"], .25), glass(["oculus"], .4), {"parts": ["water"], "color": "#4d8f9c", "accent": "#3d7a88", "pat": "plaster", "opacity": .85, "moss": False}, PAVE(["plaza"], ("#b98a70", "#a97b62", "#c69a80", "#8f6650")), PAVE(["podium 1", "podium 8", "dais"], ("#e4e1d8", "#d9d5cb", "#eeebe4", "#bdb8ac")), {"parts": ["benches"], "color": "#cfc6b4", "accent": "#b9ae99", "pat": "plaster"}, {"parts": ["dome", "dome ribs", "columns"], **WHITE}, MARBLE],
           ("#f1efe8", "#d6d2c8"), "1986", "India", height=34.27)


# ---- HALLGRIMSKIRKJA -------------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: 74.5 m, the tallest church in Iceland, of white concrete; the front's wings rising like columns of basalt, as at Svartifoss; a tall pale nave of pointed vaults, the organ 15 m high over the door (1992),
# a view from the tower. ESTIMATED: the plan (the nave 19 m by 48, a round choir as wide), the vaults' height (23.5 m), how the columns step. NOT BUILT: Leif Eriksson's statue, the crypt.
def hallgrim():
    T = Tower("hallgrimskirkja", "Hallgrimskirkja", (-3.3, 30.2)); A = T.A; W, Z0, Z1, HW, HR = 9.6, -24.0, 24.6, 13.5, 27.0
    A("forecourt", box(56, 88, G, [at(0, 0, 3)], walked=True))
    # LEIF ERIKSSON before it (Alexander Stirling Calder, 1930): the bronze on a ship's stem of pink granite, the gift of America for the Althing's thousand years
    ZL = 41.0; stem = lambda w, l: [[-w, -l * .45], [w, -l * .45], [w * .8, l * .1], [0, l * .55], [-w * .8, l * .1]]
    for i, (w, l, y0, y1) in enumerate(((2.6, 6.4, 0, .45), (1.7, 4.8, .45, 1.6), (1.15, 3.7, 1.6, 4.6))): A(f"stem {i + 1}", {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in stem(w, l)][::-1]}, "height": r4(y1 - y0), "flatRoof": True, "at": [at(0, G + y0, ZL)]}, about="a ship's stem of granite" if i == 2 else None)
    A("Leif Eriksson", statue((0, G + 4.6, ZL), kind="man", style="norse", pose="stand", stone="copper", scale=1.95, seed=11, face=FACE_PZ, hold={"R": "items/weapons/dane-axe"}))
    # nave and choir: one wall, a round end
    ns = 12; P = [(W, Z1), (-W, Z1), (-W, Z0)] + [(-W * math.cos(math.pi * i / ns), Z0 - W * math.sin(math.pi * i / ns)) for i in range(1, ns)] + [(W, Z0)]; C = cw(P); NB = 8; bay = (Z1 - Z0) / NB; win = lambda q, w=1.15: {"at": r4(q), "width": w, "sill": 1.6, "springing": 8.4, "head": POINTED, "glass": True}; f = {}
    for i, l in lengths(C):
        (x0, z0), (x1, z1) = C[i], C[(i + 1) % len(C)]
        f[str(i)] = [{"at": 0, "width": 2.6, "sill": 0, "springing": 3.0, "head": POINTED, "glass": False}] if z0 == z1 == Z1 else [win(-l / 2 + bay * (k + .5)) for k in range(NB)] if x0 == x1 else [win(0, 1.0)]
    A("church", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in C]}, "thickness": .6, "height": HW, "interior": True, "openings": [], "faces": f, "at": [at(0, G, 0)]}, about="THE NAVE and the round choir, clear glass in every bay")
    def sweep(line, n=ns):
        """a cross section [(x, y)] from the eaves to the ridge, run down the nave and turned about the choir: each ring one stand of it"""
        path = [(1, 0, Z1)] + [(math.cos(math.pi * i / n), -math.sin(math.pi * i / n), Z0) for i in range(n + 1)] + [(-1, 0, Z1)]; return [[(x * c, y, z + x * s) for x, y in line] for c, s, z in path]
    e = G + HW; A("roof", Mesh().rings(sweep([(W + .5, e - .55), (W + .5, e - .1), (.02, HR + .3), (.02, HR - .3), (W - .55, e + .25), (W - .55, e), (W, e)])).part(at=O), about="its steep roof")
    A("gable", Mesh().plate([(-W, e), (W, e), (0, HR)], Z1 - .6, Z1).part(at=O))
    # the pointed vaults on their piers
    a, sp, top = 5.9, 11.8, 23.5; rad = (a * a + (top - sp) ** 2) / (2 * a); arch = lambda half, foot, r, n: [(half - r + r * math.cos(t), foot + r * math.sin(t)) for t in [math.acos((r - half) / r) * i / n for i in range(n + 1)]]
    nave = arch(a, sp, rad, 10); A("nave vault", Mesh().rings(sweep([(x + .25, y) for x, y in nave] + nave[::-1])).part(at=O), about="THE VAULTS, pointed and bare")
    b0, b1 = a, W - .6; mid, hb = (b0 + b1) / 2, (b1 - b0) / 2; small = arch(hb, sp - 3.0, (hb * hb + 2.6 ** 2) / (2 * hb), 5); full = small + [(-x, y) for x, y in small[-2::-1]]
    A("aisle vaults", Mesh().rings(sweep([(mid + x, y + .2) for x, y in full] + [(mid + x, y) for x, y in full[::-1]])).part(at=O)); A("arcade", Mesh().rings(sweep([(a + .24, sp - 3.0), (a + .24, sp + .05), (a, sp + .05), (a, sp - 3.0)])).part(at=O))
    zs = [r4(Z1 - .6 - bay * k) for k in range(1, NB + 1)]; half = [(a, G)] + nave; A("ribs", Mesh().rings(rib_ring(half + [(-x, y) for x, y in half[-2::-1]], 0, .3, .42)).part(at=[at(0, 0, z) for z in zs]), about="piers that run on into the ribs, floor to ridge without a break")
    A("aisle ribs", Mesh().rings(rib_ring(full, mid, .22, .25)).part(at=[at(0, 0, z) for z in zs] + [at(0, 0, z, math.pi) for z in zs])); choir = [T2 * k / 12 for k in range(4, 9)]
    A("choir piers", {"type": "column", "radius": .42, "height": r4(sp - 2.9 - G), "sides": 12, "at": [at(a * math.sin(t), G, Z0 + a * math.cos(t)) for t in choir]}); A("choir ribs", rails([[0, p[1], p[0] - .06, 0, q[1], q[0] - .06] for p, q in zip([(a, sp - 3.0)] + nave, nave)], .16) | {"at": [at(0, 0, Z0, t) for t in choir]})
    A("buttresses", Mesh().rings([[(x, y, z) for x, z in ((0, -.45), (d, -.45), (d, .45), (0, .45))] for y, d in ((0, 1.7), (6, 1.5), (6.01, 1.1), (11, .9), (13.4, .06))]).part(at=[at(W, G, r4(Z1 - bay * k)) for k in range(1, NB + 1)] + [at(-W, G, r4(Z1 - bay * k), math.pi) for k in range(1, NB + 1)]))
    # the tower: a porch below, a view above, concrete between
    X, Z2 = 5.7, Z1 + 11.0; plan = [(-X, Z1), (X, Z1), (X, Z2), (-X, Z2)]; V, HV, HP = 60.6, 4.2, 8.4; C = cw(plan)
    def sides(front, back, side): return {str(i): (front if C[i][1] == Z2 else back) if C[i][1] == C[(i + 1) % 4][1] else side for i in range(4)}
    gate = lambda w, s: [{"at": 0, "width": w, "sill": 0, "springing": s, "head": POINTED, "glass": False}]; T.room("porch", plan, G, HP, sides(gate(3.2, 4.0), gate(2.6, 3.0), []), t=.7, about="THE PORCH under the tower; the lift stands to the left"); T.slab("tower", plan, G + HP, V, walked=True, about="THE TOWER of white concrete")
    look = [{"at": q, "width": 1.5, "sill": 1.0, "springing": 2.7, "head": POINTED, "glass": True} for q in (-3, 0, 3)]; T.room("view", plan, V, HV, sides(look, look, look), t=.45, about="THE VIEW over Reykjavik, 60 m up, behind the clocks")
    y = V + HV; M = Mesh(); zc = (Z1 + Z2) / 2
    for w, d, h0, h1 in ((X, 5.5, 0, 1.1), (4.3, 4.2, 1.1, 2.6), (2.9, 2.9, 2.6, 4.2), (1.6, 1.6, 4.2, 5.6)): M.rings([[(sx * w * k, y + h, zc + sz * d * k) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, k in ((h0, 1), (h1, .93))])
    A("tower steps", M.part(at=O), about="its stepped top"); yc = y + 5.6; A("cross", rails([[0, yc - .1, zc, 0, 74.5, zc], [-1.0, 73.2, zc, 1.0, 73.2, zc]], .12), about="the cross, to 74.5 m")
    hexa = lambda r, x, z, y0: [(x + r * math.cos(T2 * k / 6), y0, z + r * math.sin(T2 * k / 6)) for k in range(6)]
    def basalt(x, z, h, r=.72, away=1): return [hexa(r, x, z, 0), [(px, h - .5 * away * (px - x) - .35 * abs(pz - z), pz) for px, _, pz in hexa(r, x, z, h)]]
    M = Mesh(); rise = lambda d: 3.2 + 46 * math.exp(-d / 4.6)
    for s in (-1, 1):
        for k in range(12):
            d = .62 + 1.16 * k
            for j, dz in enumerate((0, 1.1, 2.2)): M.rings(basalt(s * (X + d), Z2 - 1.4 - dz - .16 * k, G + rise(d + j * .7), away=s))
        for k, h in enumerate((50.5, 53.5, 56.5)): M.rings(basalt(s * (X - .7 - 1.1 * k), Z2 + .1, G + h, .6, s))
    A("basalt columns", M.part(at=O), about="THE WINGS, columns of concrete stepping up to the tower as basalt does by the Svartifoss fall")
    # inside
    zo = Z1 - .6; A("organ loft", box(17.6, 3.2, .4, [at(0, 6.0, zo - 1.6)], walked=True), about="the organ's loft over the door"); A("loft posts", {"type": "column", "radius": .2, "height": r4(6.0 - G), "sides": 12, "at": [at(s * x, G, zo - 2.9) for s in (-1, 1) for x in (2.2, 5.9)]})
    n = 35; A("loft stair", {"type": "flight", "width": 1.1, "run": .27, "rise": r4((6.4 - G) / n), "base": G, "top": 6.4, "landing": 0, "soffit": .14, "at": [at(-8.6, 0, r4(zo - 3.2 - .27 * n), -Q)]}, about="the organist's stair, in the aisle")
    zr = zo - 3.12; A("loft rail", rails([[-7.3, 6.4 + h, zr, 8.8, 6.4 + h, zr] for h in (.15, 1.05)] + [[x, 6.4, zr, x, 7.45, zr] for x in [r4(-7.3 + .35 * k) for k in range(47)]], .025))
    A("organ case", box(8.8, 1.3, 3.0, [at(0, 6.4, zo - .75)])); M = Mesh()
    for k in range(-17, 18): h = 12.6 - 7.2 * (abs(k) / 17) ** .8; M.lathe([(.05, 0), (.105, .5), (.105, h), (.09, h)], 8, k * .245, .16 * (abs(k) % 2))
    A("organ pipes", M.part(at=[at(0, 9.4, zo - 1.15)]), about="THE ORGAN of Johannes Klais, Bonn, 1992: 5275 pipes, 15 m high")
    seat = Mesh(); seat.box(0, 0, 4.0, .42, 0, .44); seat.box(0, .24, 4.0, .07, .4, .92); A("pews", seat.part(at=[at(s * 3.1, G, z) for s in (-1, 1) for z in [r4(-16 + 1.15 * k) for k in range(30)]]), about="pews")
    A("choir step", box(10.6, 6.0, .3, [at(0, G, Z0 + .6)], walked=True)); A("altar", box(2.6, 1.0, 1.0, [at(0, G + .3, Z0 - .6)]))
    T.elevator([(G, HP), (V, HV)], 3); order(T, ["forecourt"], ["organ loft", "loft stair", "loft rail", "organ case", "organ pipes", "ribs", "choir ribs", "basalt columns"]); CONC = {"color": "#d8d6cf", "accent": "#c6c4bc", "pat": "plaster"}
    finish(T, "HALLGRIMSKIRKJA, Reykjavik (Gudjon Samuelsson, designed 1937, built 1945-86), after the basalt, the mountains and the glaciers of Iceland. WELL KNOWN: 74.5 m, white concrete, the organ of 5275 pipes. ESTIMATED: the plan, the vaults' height, the steps of the columns. The church and the view from the tower are walked, a lift between. Before it Leif Eriksson (Calder, 1930) on his ship's stem, sizes ESTIMATED.",
           [glass(["church glass", "view glass"], .3), {"parts": ["roof"], "side": "out", "color": "#a9aeae", "accent": "#949a9a", "pat": "plaster"}, PAVE(["forecourt"], ("#8b8d8c", "#7c7e7d", "#9a9c9b", "#646665")), SHAFT, {"parts": ["pews", "organ case", "organ loft", "loft posts", "loft stair", "loft rail"], "pattern": "timber/wood", "palette": "oak"}, {"parts": ["organ pipes", "cross"], "color": "#cfd2d3", "accent": "#aeb3b5", "pat": "metal", "moss": False}, {"parts": ["stem 1", "stem 2", "stem 3"], "color": "#a98d82", "accent": "#8d746b", "pat": "granite"}, {"parts": ["altar"], "color": "#4c4d4f", "accent": "#3f4042", "pat": "plaster"}, CONC],
           ("#d8d6cf", "#a9a69c"), "1986", "Iceland", height=74.5)


ALL = {"space-needle": needle, "lotus-temple": lotus, "hallgrimskirkja": hallgrim}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
