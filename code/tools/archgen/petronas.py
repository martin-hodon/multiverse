# THE PETRONAS TWIN TOWERS, Kuala Lumpur City Centre (Cesar Pelli & Associates, 1992-98; structure Thornton Tomasetti / Ranhill Bersekutu):
# two 88-storey towers on the Rub el Hizb -- two squares turned on each other, a circle's segment in each of the eight inner
# corners -- each with its 44-storey round annex (the "bustle"), joined at floors 41 and 42 by the skybridge; at their foot the
# concert hall (Dewan Filharmonik Petronas) between them and the crescent of the Suria KLCC mall, on the axis from the fountains
# to the lake of the KLCC Park.
#
# PUBLISHED (Wikipedia "Petronas Towers"; the Aga Khan Award's review and B. Tetik's sheet after Pelli & Crosbie, METU BS536; Thornton Tomasetti):
#   451.9 m to the tip, the roof 405.5, the pinnacle 73.5 (a spire, a mast ball, a ring ball of 14 rings); storeys 4.0 m, ceilings 2.65; the core
#   23 x 23 m; sixteen columns, 2.4 m thick at the foot; the skybridge 58.44 m long, 5.29 wide, 9.45 high, 170 m up, on a two-hinged arch
#   of 51 m legs from level 29; the deck of level 86 at 370 m; the setbacks at floors 60, 73, 82, 85 and 88.
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/petronas-towers.json): the towers' outline (star tips 28.9 m from
#   the centre, inner corners' circles 4.5 m), their centres 106.8 m apart, each turned 6.5 degrees to the axis, the annexes 43.1 m out and 11.5 m
#   in radius; the mall's outline (30 m high): the crescent's two edges 119.5 and 159.5 m from one centre, the park front, the arc between the
#   towers; the pools, the lake, the paths. The floor plan's making: CMG Lee, "Petronas Towers level 43 plan" (Wikimedia Commons).
# ESTIMATED from photographs: the upper tiers' widths, the crown's steps, the core's inside (corridor, two lifts, stair, lift banks), the
#   lobby's height (14 m, so that floor 41 lies at 170 with storeys of 4.0), storeys of 4.45 over the bridge (so that 86 lies at 370),
#   the mall's bays, stairs and shop depths, the concert hall's inside (920 seats published).
# SIMPLIFIED: only the ground floor, 20 (a typical office), 41, 42 and 86 are hollow; two lifts for the 38 of each tower; the mall's
#   concourse below ground, its department stores and car parks are solid. NOT BUILT: Tower 3, Maxis Tower, the mosque, the aquarium.
# Frame: x along the bridge (+x to Tower 1, the south-west one), +z to the fountains (north-west), -z to the park.
#     python3 code/tools/archgen/petronas.py
import os, sys, math, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, tiles, split, FLAT, plant, ROOT
from geom import area2, rot, clip, along, wall_line_at
from tower import curtain_lights
from osmplan import Site, ATTRIBUTION

NAME = "petronas-towers"
D = Doc(); A = D.add
PI, Q = math.pi, math.pi / 2
sin, cos, rad = math.sin, math.cos, math.radians
cw = lambda p: [[r4(x), r4(z)] for x, z in (p if area2(p) < 0 else p[::-1])]
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": [[r4(v) for v in a] for a in at], **kw}
prism = lambda pts, y0, y1, well=None, at=None, **kw: {"type": "prism", "plan": {"points": cw(pts), **({"well": well} if well else {})}, "height": r4(y1 - y0),
                                                      "at": at or [[0, r4(y0), 0, 0]], **kw}
sweep = lambda path, prof, closed=False, **kw: {"type": "sweep", "path": [[r4(c) for c in p] for p in path], "profile": [[r4(u), r4(v)] for u, v in prof], "closed": closed, "sharp": True, "step": 999, **kw}
circle = lambda r, n, x=0, z=0: [[x + r * cos(2 * PI * k / n), z + r * sin(2 * PI * k / n)] for k in range(n)]
mirror = lambda pts: [[-x, z] for x, z in pts]

# ---------------------------------------------------------------- THE NUMBERS
TX, YAW = 53.4, rad(6.5)                               # the towers' centres, their turn (each toward the other's back)
TW = [(-TX, YAW), (TX, -YAW)]                          # Tower 2 (NE), Tower 1 (SW)
RT, RL, RC = 28.9, 4.5, 22.12                          # a star tip, a corner circle, its centre
AZ, AR, AN = 43.1, 11.5, 10.4                          # the annex: how far out, its radius, half its neck
Y2, Y42, Y86 = 14.0, 174.0, 370.0
H, HU = 4.0, (Y86 - Y42) / 44


def Y(n):
    """the floor of level n"""
    return 0.0 if n == 1 else Y2 + H * (n - 2) if n <= 42 else Y42 + HU * (n - 42)


SL = .5
TIERS = [(44, 60, 28.9, 11.5), (60, 73, 25.2, 11.5), (73, 82, 20.8, 9.5), (82, 85, 16.6, 7.0), (85, 88, 13.4, 5.0)]   # floors, tip radius, half the core
CROWN = [(0, 4.4, 10.2), (4.4, 8.4, 7.9), (8.4, 12.0, 5.8), (12.0, 15.2, 3.9), (15.2, 18.2, 2.4)]


def tw(places, k=None):
    """places in a tower's own frame (tips at +-x and +-z, its annex at +z), put on both towers (or on tower k)"""
    out = []
    for cx, yaw in (TW if k is None else [TW[k]]):
        for x, y, z, a in places:
            X, Z = rot(x, z, yaw)
            out.append([r4(cx + X), r4(y), r4(Z), r4(a + yaw)])
    return out


both = lambda y=0.0, k=None: tw([(0, y, 0, 0)], k)
wpt = lambda p, k: (lambda q: [TW[k][0] + q[0], q[1]])(rot(p[0], p[1], TW[k][1]))    # a tower's plan point in the world


def star(r=RT, annex=False, cut=None, seg=5):
    """the towers' plan: eight tips, a circle's segment in every inner corner; with the annex on its neck at +z; the tip `cut` left out (a
    flat face from circle to circle, where the skybridge comes in)"""
    s, out = r / RT, []
    for k in range(8):
        t = rad(45 * k)
        if k != cut and not (annex and k == 2): out.append([r * cos(t), r * sin(t)])
        f = rad(45 * k + 22.5); c = [RC * s * cos(f), RC * s * sin(f)]
        a0, a1 = f - rad(67.5), f + rad(67.5)
        lim = math.acos((AN - RC * sin(rad(22.5))) / RL)
        if annex and k == 1: a1 = lim
        if annex and k == 2: a0 = PI - lim
        n = seg if not annex or k not in (1, 2) else 3
        out += [[c[0] + RL * s * cos(a0 + (a1 - a0) * i / n), c[1] + RL * s * sin(a0 + (a1 - a0) * i / n)] for i in range(n + 1)]
        if annex and k == 1:
            j = math.asin(math.sqrt(AR ** 2 - AN ** 2) / AR)
            out += [[AR * cos(-j + (PI + 2 * j) * i / 22), AZ + AR * sin(-j + (PI + 2 * j) * i / 22)] for i in range(23)]
    return out[::-1]


def opened(pts, cut):
    """the loop as an open path that begins and ends on either side of the face left by the tip `cut`"""
    t = rad(45 * cut); face = lambda i: math.dist([(pts[i][0] + pts[i - 1][0]) / 2, (pts[i][1] + pts[i - 1][1]) / 2], [23.6 * cos(t), 23.6 * sin(t)])
    i = min(range(len(pts)), key=face)
    return pts[i:] + pts[:i]


CUTS = (0, 4)                                          # the tip each tower gives up to the bridge
BASE = star(annex=True)
CUT = [star(annex=True, cut=c) for c in CUTS]
GLASS, STEEL, FLOOR, CEIL, WHITE, FILM = [], [], [], [], [], []  # the finish's part names

# ---------------------------------------------------------------- THE SKIN: ribbons of glass; at every floor a steel spandrel with its sunshades
BAND = [(-.05, -.95), (.72, -.86), (.78, -.72), (.14, -.5), (.14, .16), (.42, .28), (.42, .58), (.12, .78), (-.05, .78)]
CROWNED = [(-.05, -1.3), (1.0, -1.0), (1.15, .1), (1.0, 1.0), (.55, 1.0), (.55, .06), (-.05, .06)]


def bands(name, pts, ys, k=None, closed=True, prof=BAND, about=None):
    STEEL.append(A(name, {**sweep([[x, 0, z] for x, z in pts], prof, closed), "at": [p for y in ys for p in both(y, k)], "cantilever": 2.0, "flatRoof": True}, about))


bands("base sunshades", BASE, [Y(n) for n in range(2, 45) if n not in (41, 42, 44)],
      about="at every floor a steel spandrel: a teardrop sunshade over the window, a bullnose under the next -- round the star and its annex, floors 2 to 44")
for k in (0, 1): bands(f"bridge floor sunshades {k + 1}", opened(CUT[k], CUTS[k]), [Y(41), Y(42)], k, closed=False)
bands("annex parapet", BASE, [Y(44)], prof=CROWNED)
for i, (f0, f1, r, c) in enumerate(TIERS):
    bands(f"tier {i + 1} sunshades", star(r), [Y(n) for n in range(f0 + (i == 0), f1)])
    bands(f"tier {i + 1} parapet", star(r), [Y(f1)], prof=CROWNED, about="each tier ends in a deeper cornice, the next stands back inside it" if i == 0 else None)

square = lambda c: [[c, c], [c, -c], [-c, -c], [-c, c]]
solid = lambda nm, pts, y0, y1, c, **kw: GLASS.append(A(nm, prism(pts, y0, y1, well={"rect": [2 * c, 2 * c]} if c else None, at=both(y0), flatRoof=True, railing=False, **kw)))
solid("base storeys low", BASE, Y2, Y(20) - SL, 11.5, _about="the storeys as one glass body round the hollow core, cut open at the floors that are walked")
solid("base storeys", BASE, Y(21), Y(41) - SL, 11.5)
solid("base storeys top", BASE, Y(43), Y(44), 11.5)
for i, (f0, f1, r, c) in enumerate(TIERS[:4]): solid(f"tier {i + 1}", star(r), Y(f0), Y(f1), c)
solid("tier 5", star(13.4), Y(85), Y(86) - SL, 5.0)
solid("tier 5 top", star(13.4), Y(87), Y(88), 0)

# the sixteen bright pipes in the re-entrant angles, tier by tier
feet = lambda r, skip=(): [[p[0] * r / RT, p[1] * r / RT] for k in range(8) for s in (-1, 1) if (k, s) not in skip
                           for f in [rad(45 * k + 22.5)] for p in [[RC * cos(f) + (RL + .25) * cos(f + s * rad(67.5)), RC * sin(f) + (RL + .25) * sin(f + s * rad(67.5))]]]
SK = ((1, 1), (2, -1))
for nm, r, y0, y1, skip in [("base", RT, Y2, Y(44), SK)] + [(f"tier {i + 1}", t[2], Y(t[0]), Y(t[1]), ()) for i, t in enumerate(TIERS)]:
    if nm == "base": runs = [(Y2, Y(41) - 1), (Y(43), Y(44))]
    else: runs = [(y0, y1)]
    for j, (a, b) in enumerate(runs):
        STEEL.append(A(f"{nm} pipes{' upper' if j else ''}", {"type": "column", "radius": r4(.36 * r / RT), "height": r4(b - a), "sides": 6, "at": tw([(x, a, z, 0) for x, z in feet(r, skip)])},
                       "bright steel pipes up the angles between the points and the rounds" if nm == "base" and not j else None))

# the annex's top: a louvred drum set back, under a flat ring of a canopy
YA = Y(44)
STEEL.append(A("annex drum", {"type": "column", "radius": 9.9, "height": 7.0, "sides": 32, "at": tw([(0, YA, AZ, 0)])}, "the annex's plant drum, set back over its 44th floor ..."))
STEEL.append(A("annex louvres", {"type": "sweep", "closed": True, "sharp": True, "step": 99, "path": [[r4(x), r4(z)] for x, z in circle(9.9, 32)[::-1]],
                                 "profile": [[-.02, 0], [.3, .05], [.3, .3], [-.02, .5]], "at": tw([(0, YA + .9 + .95 * k, AZ, 0) for k in range(6)])}))
STEEL.append(A("annex canopy", {"type": "sweep", "closed": True, "sharp": True, "step": 99, "path": [[r4(x), r4(z)] for x, z in circle(9.9, 48)[::-1]],
                                "profile": [[-9.0, 0], [2.6, .1], [2.9, .35], [2.6, .6], [-9.0, .7]], "at": tw([(0, YA + 7.0, AZ, 0)]), "cantilever": 4}, "... under its flat round canopy"))

# ---------------------------------------------------------------- THE CROWN AND THE PINNACLE
YC = Y(88)
for i, (a, b, r) in enumerate(CROWN):
    GLASS.append(A(f"crown {i + 1}", prism(star(r, seg=4), YC + a, YC + b, at=both(YC + a), flatRoof=True), "the crown: the star again and again, smaller, into a cone" if i == 0 else None))
    bands(f"crown {i + 1} sunshades", star(r, seg=4), [YC + a + (b - a) * .5, YC + b], prof=[(u * (.45 + .055 * r), v * .6) for u, v in BAND])
    STEEL.append(A(f"crown {i + 1} pipes", {"type": "column", "radius": r4(.1 + .014 * r), "height": r4(b - a + 1.2), "sides": 6, "at": tw([(x, YC + a, z, 0) for x, z in feet(r)])}))
YM, YB, TIP = YC + 18.2, 403.6, 451.9
tube = lambda r0, y0, r1, y1, n=16: {"type": "column", "radius": r4(r0), "height": r4(y1 - y0), "sides": n, "taper": r4(r1 / r0), "at": both(y0)}
STEEL.append(A("mast foot", tube(2.0, YM - .2, 1.25, YB), "the pinnacle, 73.5 m from its foot inside the crown: the mast ..."))
STEEL.append(A("mast", tube(1.25, YB, .42, TIP - 3.4), "... the tapering spire ..."))
ball = lambda R, h, n=9: [{"s": r4(h * (1 - cos(PI * k / n)) / 2), "a": r4(max(.05, R * sin(PI * k / n))), "b": r4(max(.05, R * sin(PI * k / n)))} for k in range(n + 1)]
STEEL.append(A("ring ball heart", {"type": "loft", "axis": "y", "sides": 24, "sections": ball(3.46, 9.8), "at": both(YB - 4.9)}))
RB = [(3.55 * sin(PI * (k + 1) / 15), YB - 4.9 * cos(PI * (k + 1) / 15)) for k in range(14)]
for k, (r, y) in enumerate(RB[:7]):
    STEEL.append(A(f"ring ball {k + 1}", {"type": "sweep", "closed": True, "sharp": True, "step": 99, "round": True, "path": [[r4(x), r4(z)] for x, z in circle(max(r, 1.3), 24)[::-1]],
                                          "profile": [[r4(.26 * cos(j * PI / 3)), r4(.26 * sin(j * PI / 3))] for j in range(6)], "at": both(y) + both(2 * YB - y)}, "... the ring ball: fourteen steel rings round the mast ..." if k == 0 else None))
STEEL.append(A("mast ball", {"type": "loft", "axis": "y", "sides": 14, "sections": ball(1.0, 2.4, 6), "at": both(TIP - 4.6)}, "... the mast ball and the point"))
STEEL.append(A("tip", tube(.3, TIP - 2.4, .08, TIP, 8)))

# ---------------------------------------------------------------- THE CORE: concrete all the way up, in it the stair and two lifts
CORE = [(0, Y(44), 11.5)] + [(Y(a), Y(b), c) for a, b, _, c in TIERS[:4]] + [(Y(85), Y(87), 5.0)]
STOPS = [Y(1), Y(20), Y(41), Y(42), Y(86)]
DW, DH = 3.0, 2.7


def between(y0, y1, gaps):
    """[y0, y1] less the gaps [(from, to)]"""
    out, y = [], y0
    for a, b in sorted(g for g in gaps if g[0] < y1 and g[1] > y0):
        if a - y > .02: out.append((y, a))
        y = b
    return out + ([(y, y1)] if y1 - y > .02 else [])


CEILY = {Y(1): Y2, Y(20): Y(21), Y(41): Y(42) - SL, Y(42): Y(43), Y(86): Y(87)}
for i, (a, b, c) in enumerate(CORE):
    for j, (u, v) in enumerate(between(a, b, [(y, CEILY[y]) for y in STOPS])):
        WHITE.append(A(f"core wall {i + 1}.{j + 1}", {"type": "enclosure", "plan": {"points": cw(square(c))}, "thickness": .6, "height": r4(v - u), "openings": [], "at": both(u)},
                       "the core's concrete walls, 23 m square, narrowing with the tiers" if i == j == 0 else None))

# the stair: a switchback in its own shell from the lobby to the deck on 86, three parts for the three storey heights
SW, SG, SZ = 1.1, .2, -3.2                              # a flight, the wall between the two, the stair's middle line
SX = 3.02
ABOUT = {"lobby stair": "the stair in the core, from the lobby ...", "low stair": "... past forty storeys to the skybridge's floors ...", "high stair": "... and on to the deck on 86"}
for nm, n, times, y0, y1, run in (("lobby stair", 14, 6, 0, Y2, .26), ("low stair", 12, 80, Y2, Y42, .28), ("high stair", 13, 88, Y42, Y86, .26)):
    s = r4((SW + SG) / 2); land = {"depth": r4(SX - n * run / 2), "width": r4(2 * SW + SG), "shift": s}
    WHITE.append(A(nm, {"type": "staircase", "rise": round((y1 - y0) / (n * times), 6), "run": run, "soffit": .22, "railing": False, "flight": n, "width": SW,
                        "landing": {**land, "then": [{"from": "back", "at": s, "flight": n, "width": SW, "times": times - 1, "landing": land}]},
                        "at": tw([(-n * run / 2, y0, SZ - (SW + SG) / 2, 0)])}, ABOUT[nm]))
YT = Y(87)
SH = [(y, y + 2.2) for y in STOPS]
A("stair shell", box(2 * SX + .4, .2, YT, tw([(0, 0, SZ - 1.3, 0)])), "the stair's own walls")
A("stair ends", box(.2, 2.4, YT, tw([(s * (SX + .1), 0, SZ, 0) for s in (-1, 1)])))
A("stair spine", box(SX * 2 - 2.4, .12, YT - 4, tw([(0, 0, SZ, 0)])))
A("stair front", box(2 * SX - 1.2 + .2, .2, YT, tw([(.7, 0, SZ + 1.3, 0)])))
for j, (u, v) in enumerate(between(0, YT, SH)): A(f"stair front {j + 2}", box(1.4, .2, v - u, tw([(-SX + .5, u, SZ + 1.3, 0)])))
SHELL = ["stair shell", "stair ends", "stair spine", "stair front"] + [f"stair front {j + 2}" for j in range(len(between(0, YT, SH)))]
# the lifts, side by side across the corridor: one from the lobby to the bridge, one from the bridge to the deck (as one changes there)
HX, HZ, WT, LZ = .85, 1.0, .15, 2.95
LIFTS = [("bridge lift", -1.3, 0, Y(43), STOPS[:4], "from the lobby to the office floor on 20 and the two floors of the skybridge"), ("deck lift", 1.3, Y(41) - SL, YT, STOPS[2:], "from the skybridge's floors to the deck on 86")]
for nm, x, y0, y1, stops, about in LIFTS:
    SHELL.append(A(f"{nm} back", box(2 * HX + 2 * WT, WT, y1 - y0, tw([(x, y0, LZ + HZ + WT / 2, 0)])), "a lift's shaft: " + about))
    SHELL.append(A(f"{nm} sides", box(WT, 2 * HZ, y1 - y0, tw([(x + s * (HX + WT / 2), y0, LZ, 0) for s in (-1, 1)]))))
    for j, (u, v) in enumerate(between(y0, y1, [(y, y + 2.3) for y in stops])): SHELL.append(A(f"{nm} front {j + 1}", box(2 * HX + 2 * WT, WT, v - u, tw([(x, u, LZ - HZ - WT / 2, 0)]))))
    SHELL.append(A(f"{nm} jambs", box(HX + WT - .5, WT, 2.3, tw([(x + s * (.5 + (HX + WT - .5) / 2), y, LZ - HZ - WT / 2, 0) for s in (-1, 1) for y in stops]))))
    A(nm, {"type": "marker", "role": "elevator", "at": tw([(x, stops[0], LZ, Q)]), "data": {"ys": [r4(y) for y in stops], "door": r4(HZ + WT), "wall": WT, "shaft": [-HZ, HZ, -HX, HX], "speed": 7}}, "the lift: " + about)

# ---------------------------------------------------------------- THE FLOORS THAT ARE WALKED
HOLES = [(-SX - .2, SZ - 1.4, SX + .2, SZ + 1.4)]
LH = {nm: (x - 1.0, LZ - 1.15, x + 1.0, LZ + 1.15) for nm, x, *_ in LIFTS}


def faces(pts, h, sill, doors={}, k=None, bay=2.6):
    """a storey's glass, face by face; doors {(x, z) near a face's middle: (where on it, width, height)}"""
    out = {}
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]; m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; L = math.dist(a, b)
        ops = [{"at": 0, "width": r4(L - .16), "sill": sill, "springing": r4(h - .55), "head": FLAT, "glass": True}] if .7 < L < 2.4 else curtain_lights(L, sill, r4(h - .55), bay=bay, pier=.12, end=.1)
        for p, (q, w, dh) in doors.items():
            if math.dist(p, m) < 1.2:
                at = along(a, b, q) if q else 0
                ops = ([] if L < w + 3 else [o for o in ops if abs(o["at"] - at) > (o["width"] + w) / 2 + .1]) + [{"at": r4(at), "width": w, "sill": 0, "springing": dh, "head": FLAT, "glass": False}]
        out[str(i)] = ops
    return out


def storey(nm, y, pts, h, c, k=None, sill=.78, doors={}, about=None, floor=True, film=True, **kw):
    """a hollow storey: its tinted glass, its slab round the core, the core's own floor and ceiling"""
    p = cw(pts)
    GLASS.append(A(f"{nm} glass", {"type": "enclosure", "plan": {"points": p}, "thickness": .14, "height": r4(h), "interior": True, "openings": [], "faces": faces(p, h, sill, doors, **kw), "at": both(y, k)}, about))
    if film:
        cut = CUTS[k] if k is not None else None
        FILM.append(A(f"{nm} tint", {**sweep([[x, 0, z] for x, z in (pts if cut is None else opened(pts, cut))], [(.03, .8), (.05, .8), (.05, h - .5), (.03, h - .5)], cut is None), "at": both(y, k)}))
    if floor: FLOOR.append(A(f"{nm} floor", prism(pts, y - SL, y, well={"rect": [2 * c, 2 * c]}, at=both(y - SL, k), walked=True, railing=False)))


def core_floor(nm, y, c, stops, t=SL, **kw):
    holes = [h for h in HOLES] + [LH[l] for l in stops]
    n = D.slabs(nm, tiles(-c, -c, c, c, holes), y - t, h=t, **kw)
    for q in n: D.parts[q]["at"] = tw(D.parts[q]["at"])
    return n


ENT = {(s * 20.44, 16.7): (None, 3.4, 3.0) for s in (-1, 1)}
FLOOR.append(A("lobby floor", prism(BASE, 0, .03, at=both(0), walked=True), "the entrance lobbies' floors: marble laid in the towers' star, after songket weaving"))
storey("lobby", .0, BASE, Y2, 11.5, sill=.5, doors=ENT, floor=False, film=False, about="the entrance lobby, 14 m high round the core: doors to the forecourt and, on the other side, to the hall between the towers", bay=3.8)
storey("office", Y(20), BASE, H, 11.5, about="floor 20: a typical office floor, the ring corridor round the core, the open floor to the windows, the round annex")
for k in (0, 1):
    sx = 1 if k == 0 else -1
    for n in (41, 42):
        storey(f"level {n} tower {2 - k}", Y(n), CUT[k], [H - SL, HU][n - 41], 11.5, k, doors={(sx * 23.62, 0): ((sx * 23.62, 1.75), 3.1, 2.75)},
               about="the sky lobbies on 41 and 42: across the corridor from the lifts the way out to the skybridge" if k == 0 and n == 41 else None)
storey("deck", Y(86), star(13.4), HU, 5.0, about="the observation deck on 86, 370 m up")
CF = {20: ["bridge lift"], 41: ["bridge lift", "deck lift"], 42: ["bridge lift", "deck lift"], 86: ["deck lift"]}
for n, ls in CF.items(): FLOOR += core_floor(f"core floor {n}", Y(n), 5.0 if n == 86 else 11.5, ls, walked=True)
for n, ls in ((2, ["bridge lift"]), (21, ["bridge lift"]), (43, ["deck lift"])): CEIL += core_floor(f"core ceiling {n}", Y(n) + .2, 11.5, ls, t=.2, flatRoof=True)
# the core on a walked floor: its wall with the corridor through it, the lift banks and shafts either side
MASS = [(-5.0, 4.12, 5.0, 11.0), (2.32, 1.8, 11.0, 4.12), (-11.0, 1.8, -2.32, 4.12), (5.0, 4.12, 11.0, 11.0), (-11.0, 4.12, -5.0, 11.0),
        (SX + .2, SZ - 1.4, 11.0, -1.8), (-11.0, SZ - 1.4, -SX - .2, -1.8), (-11.0, -11.0, 11.0, SZ - 1.4)]
INNER = [(2.32, 1.8, 4.4, 4.12), (-4.4, 1.8, -2.32, 4.12), (SX + .2, SZ - 1.4, 4.4, -1.8), (-4.4, SZ - 1.4, -SX - .2, -1.8)]
for n in (1, 20, 41, 42, 86):
    y, c = Y(n), 5.0 if n == 86 else 11.5; h = CEILY[y] - y
    way = [{"at": 0, "width": DW, "sill": 0, "springing": DH, "head": FLAT, "glass": False}]
    wc = [{"at": s * 2.4, "width": 1.2, "sill": 0, "springing": 2.2, "head": FLAT, "glass": False} for s in (-1, 1)] if n in (20, 41, 42) else []
    pts = cw(square(c)); side = lambda i: ((pts[i][0] + pts[(i + 1) % 4][0]) / 2, (pts[i][1] + pts[(i + 1) % 4][1]) / 2)
    A(f"core {n}", {"type": "enclosure", "plan": {"points": pts}, "thickness": .6, "height": r4(h), "openings": [], "interior": True, "at": both(y),
                    "faces": {str(i): way if abs(side(i)[0]) > 1 else wc if side(i)[1] > 1 else [] for i in range(4)}}, "the core's wall on this floor, the corridor to the lifts through it" if n == 1 else None)
    rects = INNER if n == 86 else [r for r in MASS if not (wc and r[1] == 4.12 and r[0] == -5.0)]
    for j, (x0, z0, x1, z1) in enumerate(rects): A(f"lift bank {n}.{j + 1}", box(x1 - x0, z1 - z0, h, tw([((x0 + x1) / 2, y, (z0 + z1) / 2, 0)])))
    if wc: A(f"wc wall {n}", box(.15, 6.9, h, tw([(0, y, 7.7, 0)]))); A(f"wc back {n}", box(9.6, .1, h, tw([(0, y, 4.2, 0)])))
BANKX = [s * x for s in (-1, 1) for x in (3.4, 5.2, 7.0, 8.8)]
STEEL.append(A("lift doors", box(1.1, .08, 2.3, tw([(x, Y(n), 1.78, 0) for x in BANKX for n in (1, 20, 41, 42)] + [(x, Y(n), -1.78, 0) for x in BANKX if abs(x) > 4 for n in (1, 20, 41, 42)])), "the other lifts' doors along the corridor: double-deck cars, 29 to a tower"))
cols = [(22.4 * cos(rad(11.25 + 22.5 * k)), 22.4 * sin(rad(11.25 + 22.5 * k))) for k in range(16)]
STEEL.append(A("lobby columns", {"type": "column", "radius": 1.2, "height": Y2, "sides": 20, "at": tw([(x, 0, z, 0) for x, z in cols])}, "the sixteen columns of the tower's ring, 2.4 m thick, cased in steel"))
WHITE.append(A("office columns", {"type": "column", "radius": 1.0, "height": H, "sides": 16, "at": tw([(x, Y(20), z, 0) for x, z in cols])}))
WHITE.append(A("sky lobby columns", {"type": "column", "radius": .9, "height": r4(Y(43) - Y(41)), "sides": 16, "at": tw([(x, Y(41), z, 0) for x, z in cols])}))
acols = [(9.9 * cos(rad(15 + 30 * k)), AZ + 9.9 * sin(rad(15 + 30 * k))) for k in range(12)]
WHITE.append(A("annex columns", {"type": "column", "radius": .55, "height": H, "sides": 12, "at": tw([(x, Y(20), z, 0) for x, z in acols])}))
STEEL.append(A("annex lobby columns", {"type": "column", "radius": .7, "height": Y2, "sides": 14, "at": tw([(x, 0, z, 0) for x, z in acols])}))

# ---------------------------------------------------------------- THE SKYBRIDGE
BX, BW, B0, B1, BT = 30.2, 5.29, Y(41), Y(42), Y(43)
nb = 23; bay = 2 * BX / nb
FLOOR.append(A("bridge floors", box(2 * BX / 4, BW, SL, [(-BX + BX / 4 + BX / 2 * k, y - SL, 0, 0) for k in range(4) for y in (B0, B1)], walked=True), "the skybridge, 58 m from tower to tower at 170 m: two floors, one over the other"))
for nm, h, y in (("bridge walls", B1 - SL - B0, B0), ("bridge walls upper", BT - B1, B1)):
    STEEL.append(A(nm, {"type": "wall", "width": r4(2 * BX), "height": r4(h), "thickness": .12, "tiers": [{"openings": [{"at": r4(-BX + bay * (k + .5)), "width": r4(bay - .22), "sill": .35, "springing": r4(h - .6), "head": FLAT, "glass": True} for k in range(1, nb - 1)]}],
                        "at": [[0, r4(y), r4(BW / 2), 0], [0, r4(y), r4(-BW / 2), r4(PI)]]}))
STEEL.append(A("bridge roof", box(2 * BX, BW + .5, .45, [(0, BT, 0, 0)])))
A("bridge air", {"type": "interior", "plan": {"rect": [r4(2 * BX), BW]}, "height": r4(BT - B0), "at": [[0, B0, 0, 0]]})
STEEL.append(A("bridge bands", {"type": "sweep", "sharp": True, "step": 99, "profile": [[0, -.85], [.5, -.78], [.55, -.6], [.1, -.4], [.1, .1], [.3, .2], [.3, .36], [0, .42]],
                                "paths": [[[-BX + .6, r4(y), -BW / 2], [BX - .6, r4(y), -BW / 2]][::-1] for y in (B0, B1 - .05, BT + .5)] + [[[-BX + .6, r4(y), BW / 2], [BX - .6, r4(y), BW / 2]] for y in (B0, B1 - .05, BT + .5)]}, "its sunshades run on from the towers'"))
STEEL.append(A("bridge rails", {"type": "bars", "w": .05, "caps": False, "inside": True, "lines": [[-BX + 1, r4(y + h), s * (BW / 2 - .25), BX - 1, r4(y + h), s * (BW / 2 - .25)] for y in (B0, B1) for h in (.3, .5, .7, .9, 1.1) for s in (-1, 1)]
                                 + [[r4(-BX + bay * k), r4(y), s * (BW / 2 - .25), r4(-BX + bay * k), r4(y + 1.1), s * (BW / 2 - .25)] for y in (B0, B1) for s in (-1, 1) for k in range(1, nb)]}, "the rails along its windows"))
STEEL.append(A("bridge posts", {"type": "column", "radius": .16, "height": r4(B1 - SL - B0), "sides": 10, "at": [[r4(-BX + bay * k), y, s * (BW / 2 - .42), 0] for k in range(2, nb - 1, 3) for s in (-1, 1) for y in (B0, B1)]}))
tubep = lambda r, n=12: [[r4(r * cos(2 * PI * j / n)), r4(r * sin(2 * PI * j / n))] for j in range(n)]
LF, LY = 28.4, Y(29) + 2.0
STEEL.append(A("bridge legs", {"type": "sweep", "sharp": True, "step": 999, "pitch": True, "round": True, "profile": tubep(.55),
                               "paths": [[[s * LF, LY, t * 1.55], [s * 1.3, B0 - 2.4, t * 1.55]] for s in (-1, 1) for t in (-1, 1)]}, "the two-hinged arch that carries its middle: two pairs of steel legs from the towers' level 29"))
STEEL.append(A("bridge node", box(5.2, 4.6, .9, [(0, B0 - 3.0, 0, 0)]), "the hinge at their head ..."))
STEEL.append(A("bridge struts", {"type": "bars", "w": .45, "lines": [[s * 1.8, B0 - 2.3, t * 1.55, s * u, B0 - SL, t * 1.55] for s in (-1, 1) for t in (-1, 1) for u in (1.2, 5.0)]}, "... and the forks up to the bridge's girders"))
STEEL.append(A("bridge feet", box(2.6, 4.8, 2.6, [(s * (LF + .9), LY - 1.6, 0, 0) for s in (-1, 1)], cantilever=3), "their hinges on the towers"))

# ---------------------------------------------------------------- THE MALL: a crescent of six storeys round a void, a rotunda under a dome in its middle
MZ, R0, R1, RV, RG = 73.0, 119.5, 159.5, 138.0, 9.0    # the crescent's centre, its edges, the void's middle line, half the void and galleries
VR, GR, AE = 13.0, 18.0, rad(52.2)                     # the rotunda's void, its gallery, the crescent's ends
FH, NF, MH, ST = 5.0, 6, 30.0, .4
pol = lambda a, r: [r * sin(a), MZ - r * cos(a)]
arc = lambda r, a0, a1, n: [pol(a0 + (a1 - a0) * k / n, r(a0 + (a1 - a0) * k / n) if callable(r) else r) for k in range(n + 1)]
sector = lambda r0, r1, a0, a1, n: arc(r0, a0, a1, n) + arc(r1, a0, a1, n)[::-1]
VW = 4.5
def swell(a, lo, R):
    s = abs(a) * RV
    return max(lo, math.sqrt(max(0, R * R - s * s)))
ri, ro = (lambda a: RV - swell(a, VW, VR)), (lambda a: RV + swell(a, VW, VR))
WX0, WX1, WZ = -21.3, 31.1, -121.0                     # the park wing: its sides, its front
WC_ = (WX0 + WX1) / 2
aw0, aw1 = math.asin(WX0 / R1), math.asin(WX1 / R1)
MALL, BLOCKS = [], []
FLOOR.append(A("mall floor", prism(sector(R0, R1, -AE, AE, 36), 0, .03, walked=True), "Suria KLCC: the ground floor of the crescent"))
FLOOR.append(A("wing floor", prism(arc(R1, aw0, aw1, 6) + [[WX1, WZ], [WX0, WZ]], 0, .03, walked=True), "the wing to the park"))
cutsA = [-AE, -.42, -VR / RV, VR / RV, .42, AE]
for j, (a, b) in enumerate(zip(cutsA, cutsA[1:])):
    n = 16 if j == 2 else 8
    places = [[0, r4(FH * k - ST), 0, 0] for k in range(1, NF)]
    FLOOR.append(A(f"gallery floor in {j + 1}", prism(sector(R0, ri, a, b, n), 0, ST, at=places, walked=True), "five gallery floors over it on either side of the void" if j == 0 else None))
    FLOOR.append(A(f"gallery floor out {j + 1}", prism(sector(ro, R1, a, b, n), 0, ST, at=places, walked=True)))
    CEIL.append(A(f"mall roof in {j + 1}", prism(sector(R0, ri if j != 2 else (lambda q: RV - swell(q, VW, GR)), a, b, n), MH - ST, MH + .3, flatRoof=True)))
    CEIL.append(A(f"mall roof out {j + 1}", prism(sector(ro if j != 2 else (lambda q: RV + swell(q, VW, GR)), R1, a, b, n), MH - ST, MH + .3, flatRoof=True)))
WV = [12.0, 22.0]
wing = arc(R1, aw0, aw1, 6) + [[WX1, WZ], [WX0, WZ]]
WWELL = {"rect": WV, "at": [r4(WC_), -103.5]}
FLOOR.append(A("wing galleries", prism(wing, 0, ST, well=WWELL, at=[[0, r4(FH * k - ST), 0, 0] for k in range(1, NF)], walked=True, railing=False)))
CEIL.append(A("wing roof", prism(wing, MH - ST, MH + .3, well=WWELL, flatRoof=True, railing=False)))

# the shops: bays of 3.66 degrees on both sides, a glass front with its door, a wall between each two
NB, A0 = 12, rad(8.3)
da = (AE - A0) / NB
bays = [s * (A0 + da * (i + .5)) for s in (-1, 1) for i in range(NB)]
shut = lambda a: a > aw0 - .03 and a < aw1 + .03                              # (no shops where the park wing opens)


def front(name, r, inner, ks, h, doors=True):
    L = 2 * r * math.tan(da / 2)
    w = (L - 1.8 - .9) / 2
    ops = [{"at": r4(s * (.9 + .15 + w / 2)), "width": r4(w), "sill": .25, "springing": 3.2, "head": FLAT, "glass": True} for s in (-1, 1)] + [{"at": 0, "width": 1.8, "sill": 0, "springing": 2.7, "head": FLAT, "glass": False}]
    at = []
    for a in bays:
        if not inner and shut(a): continue
        x, z = pol(a, r)
        for k in ks: at.append([r4(x), r4(FH * k + (.03 if k == 0 else 0)), r4(z), r4(-a + (0 if inner else PI))])
    MALL.append(A(name, {"type": "wall", "width": r4(L + .02), "height": r4(h), "thickness": .2, "tiers": [{"openings": ops}], "at": at}, "a shop front to every bay" if inner else None))


front("shop fronts in", RV - RG, True, range(NF), FH - ST - .03)
front("shop fronts out", RV + RG, False, range(NF), FH - ST - .03)
edges = [s * (A0 + da * i) for s in (-1, 1) for i in range(NB + 1)]
MALL.append(A("shop walls in", box(.16, RV - RG - .2 - R0, FH - ST, [[*pol(a, (RV - RG - .2 + R0) / 2)[:1], FH * k, pol(a, (RV - RG - .2 + R0) / 2)[1], -a] for a in edges for k in range(NF)])))
MALL.append(A("shop walls out", box(.16, R1 - RV - RG - .2, FH - ST, [[pol(a, (R1 + RV + RG + .2) / 2)[0], FH * k, pol(a, (R1 + RV + RG + .2) / 2)[1], -a] for a in edges if not (aw0 < a < aw1) for k in range(NF)])))
BLOCKS.append(A("crescent back west", prism(sector(R0 - .5, R0, rad(24), AE, 12), 0, MH + 1.2)))
BLOCKS.append(A("crescent back east", prism(sector(R0 - .5, R0, -AE, -rad(24), 12), 0, MH + 1.2)))
BLOCKS.append(A("crescent back over", prism(sector(R0 - .5, R0, -rad(11.7), rad(11.7), 6), FH - ST, MH + 1.2)))
A("mall air", {"type": "interior", "plan": {"points": cw(sector(R0, R1, -AE, AE, 24))}, "height": MH, "at": [[0, 0, 0, 0]]})
A("wing air", {"type": "interior", "plan": {"points": cw(wing)}, "height": MH, "at": [[0, 0, 0, 0]]})


def rails(name, runs, about=None):
    """a glass balustrade and its steel handrail along the runs [(x, y, z), ...], on the floor of each"""
    glass, bars = [], []
    for run in runs:
        for p, q in zip(run, run[1:]):
            glass.append([p[0], p[1] + .53, p[2], q[0], q[1] + .53, q[2]]); bars.append([p[0], p[1] + 1.08, p[2], q[0], q[1] + 1.08, q[2]])
    A(f"{name} panels", {"type": "bars", "w": .03, "h": .94, "caps": False, "lines": [[r4(v) for v in l] for l in glass]}, about)
    STEEL.append(A(f"{name} handrails", {"type": "bars", "w": .07, "caps": False, "lines": [[r4(v) for v in l] for l in bars]}))


WHITE.append(A("gallery columns", {"type": "column", "radius": .4, "height": MH - ST, "sides": 14, "at": [[r4(v) for v in (pol(s * (A0 + da * i), RV + e * (VW + .75))[0], 0, pol(s * (A0 + da * i), RV + e * (VW + .75))[1], 0)] for s in (-1, 1) for i in range(0, NB, 2) for e in (-1, 1)]}, "the columns along the void"))
# the stairs across the void: two footbridges a storey, and a flight from one up to the other, there and back
ASC, FL, LANE = rad(30), 4.2, 1.7
BR = [(s * ASC, e) for s in (-1, 1) for e in (-1, 1)]                          # (which stair, which of its two bridges)
def loc(a, s, r): return [pol(a, RV)[0] + s * cos(a) + r * sin(a), pol(a, RV)[1] + s * sin(a) - r * cos(a)]
FLOOR.append(A("footbridges", box(3.0, 2 * VW + .5, ST, [[*loc(a, e * (FL + 1.5), 0)[:1], FH * k - ST, loc(a, e * (FL + 1.5), 0)[1], -a] for a, e in BR for k in range(1, NF)], walked=True), "footbridges across the void"))
flights = []
for a in (-ASC, ASC):
    for k in range(NF - 1):
        d = 1 if k % 2 == 0 else -1
        x, z = loc(a, -d * FL, -d * LANE)
        yaw = -a + (0 if d > 0 else PI)
        ox, oz = rot(0, .7, yaw)                         # (a flight lies on its local -z side)
        flights.append([r4(x + ox), r4(FH * k + (.03 if k == 0 else 0)), r4(z + oz), r4(yaw)])
for nm, sel, h in (("mall stairs ground", [f for f in flights if f[1] < 1], FH - .03), ("mall stairs", [f for f in flights if f[1] > 1], FH)):
    STEEL.append(A(nm, {"type": "flight", "width": 1.4, "run": .28, "steps": 30, "top": h, "landing": 0, "soffit": .3, "at": sel}, "the stairs from bridge to bridge, storey over storey" if "ground" in nm else None))
RUNS = []
for k in range(1, NF):
    y = FH * k
    for f, sg in ((ri, -1), (ro, 1)):
        gaps = [(s * ASC + e * (FL + 1.5) / RV, 1.5 / RV) for s in (-1, 1) for e in (-1, 1)] + ([(0, 1.1 / RV)] if sg < 0 else [])
        for u, v in between(-AE + .001, AE - .001, [(g - w, g + w) for g, w in gaps]):
            n = max(1, round((v - u) / .035)); RUNS.append([[*pol(u + (v - u) * i / n, f(u + (v - u) * i / n) - sg * -.06)[:1], y, pol(u + (v - u) * i / n, f(u + (v - u) * i / n) + sg * .06)[1]] for i in range(n + 1)])
    for a, e in BR:
        line = lambda s, r0, r1: [[loc(a, s, r0)[0], y, loc(a, s, r0)[1]], [loc(a, s, r1)[0], y, loc(a, s, r1)[1]]]
        RUNS.append(line(e * (FL + 2.95), -VW, VW))
        used = []
        if e < 0 and k % 2 == 0: used = [-LANE, LANE] if k < NF - 1 else [LANE]
        if e > 0 and k % 2 == 1: used = [-LANE, LANE] if k < NF - 1 else [-LANE]
        for u, v in between(-VW, VW, [(q - .75, q + .75) for q in used]): RUNS.append(line(e * (FL + .05), u, v))
    x0, x1, z0, z1 = WC_ - 6.06, WC_ + 6.06, -114.56, -92.44
    RUNS.append([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], [x0, y, z0]])
rails("mall", RUNS, "glass balustrades round the void")
# the panoramic lift in the rotunda, its tower ringed in steel
LX, LZ2 = 0.0, MZ - (RV - VR) - 1.2
ML = [FH * k for k in range(NF)]
for nm, d in (("back", box(2 * HX + 2 * WT, WT, MH - .4, [(LX, 0, LZ2 - HZ - WT / 2, 0)])), ("sides", box(WT, 2 * HZ, MH - .4, [(LX + s * (HX + WT / 2), 0, LZ2, 0) for s in (-1, 1)])),
              ("front", box(2 * HX + 2 * WT, WT, FH - 2.3, [(LX, y + 2.3, LZ2 + HZ + WT / 2, 0) for y in ML[:-1]])), ("head", box(2 * HX + 2 * WT, WT, 2.3, [(LX, 27.3, LZ2 + HZ + WT / 2, 0)])),
              ("jambs", box(HX + WT - .5, WT, 2.3, [(LX + s * (.5 + (HX + WT - .5) / 2), y, LZ2 + HZ + WT / 2, 0) for s in (-1, 1) for y in ML]))):
    STEEL.append(A(f"mall lift {nm}", d, "the lift tower in the rotunda" if nm == "back" else None))
A("mall lift", {"type": "marker", "role": "elevator", "at": [[LX, 0, r4(LZ2), r4(-Q)]], "data": {"ys": ML, "door": HZ + WT, "wall": WT, "shaft": [-HZ, HZ, -HX, HX], "speed": 2}}, "the lift from the ground floor to the mall's five galleries")
half = [[LX + 2.5 * cos(t), LZ2 + .2 + 2.5 * sin(t)] for t in [-PI * k / 12 for k in range(13)]]
STEEL.append(A("mall lift rings", {"type": "sweep", "sharp": True, "step": 99, "path": [[r4(x), r4(z)] for x, z in half], "profile": [[-1.3, 0], [.2, .05], [.2, .45], [-1.3, .5]], "at": [[0, r4(y), 0, 0] for y in [FH * k - .5 for k in range(1, NF)] + [MH - .9]]}, "the steel rings round it"))
# the dome: metal between twelve glazed rays, an eye of glass; the glass vaults over the void either way
DY = MH + .3
WHITE.append(A("dome drum", {"type": "sweep", "closed": True, "sharp": True, "step": 99, "path": [[r4(x), r4(z)] for x, z in circle(GR, 48, 0, MZ - RV)[::-1]], "profile": [[-.5, 0], [.4, 0], [.5, 1.2], [-.5, 1.2]], "at": [[0, DY - .3, 0, 0]]}))
DR, DRISE = GR + .2, 6.4
SR = (DR * DR + DRISE * DRISE) / (2 * DRISE)
dome_y = lambda r: DY + .8 + math.sqrt(SR * SR - r * r) - (SR - DRISE)
half_a = rad(4)
for nm, w0, w1, into, about in (("dome shell", half_a, rad(30) - half_a, CEIL, "the dome over the rotunda: metal between ..."), ("dome rays", -half_a, half_a, MALL, "... twelve rays of glass")):
    V, F = [], []
    for k in range(12):
        c0 = rad(30 * k); b0 = len(V) // 3; nr, na = 5, 3 if nm == "dome shell" else 1
        for lay in (0, .18):
            for i in range(nr + 1):
                r = 3.2 + (DR - 3.2) * i / nr
                for j in range(na + 1):
                    t = c0 + w0 + (w1 - w0) * j / na; V += [r4(r * cos(t)), r4(dome_y(r) + lay), r4(MZ - RV + r * sin(t))]
        m = na + 1; N = (nr + 1) * m
        for i in range(nr):
            for j in range(na):
                a, b, c, d = b0 + i * m + j, b0 + i * m + j + 1, b0 + (i + 1) * m + j + 1, b0 + (i + 1) * m + j
                F += [a, d, c, a, c, b]; F += [N + a, N + c, N + d, N + a, N + b, N + c]
    into.append(A(nm, {"type": "mesh", "verts": V, "faces": F, "kind": "roof"}, about))
rib = lambda t, y: [[r4(r * cos(t)), r4(dome_y(r) + y), r4(MZ - RV + r * sin(t))] for r in (3.2, 7, 11, 14.5, DR)]
WHITE.append(A("dome trusses", {"type": "bars", "w": .22, "h": .3, "caps": False, "inside": True, "paths": [rib(rad(30 * k + s * 4), -.18) for k in range(12) for s in (-1, 1)] + [rib(rad(30 * k), -1.1)[1:] for k in range(12)]
                                  + [[[r4(r * cos(rad(15 * j))), r4(dome_y(r) - .2), r4(MZ - RV + r * sin(rad(15 * j)))] for j in range(25)] for r in (7, 11, 14.5)]
                                  + [[rib(rad(30 * k), -1.1)[i], rib(rad(30 * k + s * 4), -.18)[i + 1]] for k in range(12) for i in range(1, 4) for s in (-1, 1)]}, "the white trusses under it"))
MALL.append(A("dome eye", {"type": "dome", "sides": 24, "radius": 3.3, "thickness": .08, "head": {"profile": "segmental", "rise": .9}, "at": [[0, r4(dome_y(3.2) + .1), r4(MZ - RV), 0]]}, "its glass eye"))
ag = GR / RV - .004
for s, nm in ((-1, "east"), (1, "west")):
    n = 14; path = [pol(s * (ag + (AE - ag) * k / n), RV) for k in range(n + 1)]
    pr = [(VW + .3) * -cos(PI * j / 8) for j in range(9)]
    out = [(u, 2.6 * math.sqrt(max(0, 1 - (u / (VW + .3)) ** 2))) for u in pr]; inn = [(u * .97, v * .95 - .02) for u, v in out][::-1]
    MALL.append(A(f"void vault {nm}", {**sweep(path, out + inn), "at": [[0, DY, 0, 0]], "kind": "roof"}, "the glass vault over the crescent's void" if s < 0 else None))
    WHITE.append(A(f"void vault ribs {nm}", {"type": "bars", "w": .14, "h": .2, "caps": False, "inside": True, "paths": [[[r4(v) for v in (pol(a, RV + u * .97)[0], DY + v * .97, pol(a, RV + u * .97)[1])] for u, v in out] for a in [s * (ag + (AE - ag) * k / n) for k in range(n + 1)]]}))
MALL.append(A("wing skylight", {"type": "roof", "form": "gable", "width": 12.6, "length": 22.6, "pitch": 18, "overhang": 0, "shell": .1, "at": [[r4(WC_), DY, -103.5, 0]]}, "the skylight over the park wing"))
# the crescent's two ends: the street doors, glass over them, a canopy before each (OSM)
for s, nm in ((-1, "east"), (1, "west")):
    p, q = pol(s * AE, R0), pol(s * AE, R1)
    a_, b_ = (p, q) if s > 0 else (q, p)
    L, at_ = wall_line_at(b_, a_, .4, 0)
    ofs = lambda r: along(b_, a_, pol(s * AE, r))
    ops = [{"at": r4(ofs(RV + d)), "width": 4.2, "sill": 0, "springing": 3.4, "head": FLAT, "glass": False} for d in (-4.6, 0, 4.6)]
    BLOCKS.append(A(f"street front {nm}", {"type": "wall", "width": r4(L), "height": MH + 1.2, "thickness": .4, "at": [at_],
                    "tiers": [{"h": FH, "openings": ops}] + [{"h": FH, "openings": [{"at": r4(ofs(RV + d)), "width": 3.9, "sill": .3, "springing": 4.2, "head": FLAT, "glass": True} for d in (-6.3, -2.1, 2.1, 6.3)]}] * 5 + [{"openings": []}]}, "the doors to the street at the crescent's end"))
    c = pol(s * (AE + .055), RV)
    STEEL.append(A(f"street canopy {nm}", box(15, 24, .5, [[c[0], 6.2, c[1], -s * AE]], cantilever=20), "the canopy over the cars" if s < 0 else None))
    STEEL.append(A(f"street canopy posts {nm}", {"type": "column", "radius": .25, "height": 6.2, "sides": 10, "at": [[r4(v) for v in (pol(s * (AE + .1), RV + d)[0], 0, pol(s * (AE + .1), RV + d)[1], 0)] for d in (-10, 10)]}))

# ---- the solid rest of the mall on OSM's outline: the department stores and car parks either side of the park wing, the pockets by the towers
EAST = [[-21.3, -121.9], [-46.7, -146.5], [-62.6, -161.9], [-66.7, -157.6], [-73.6, -164.4], [-108.9, -126.5], [-125.0, -110.7], [-118.7, -104.9], [-121.6, -101.3], [-114.9, -94.8], [-108.9, -86.8], [-105.0, -79.2], [-103.2, -70.8], [-104.1, -62.0], [-117.6, -37.7]]
WEST = [[31.1, -120.7], [49.9, -140.6], [68.6, -160.5], [73.8, -155.5], [79.4, -161.9], [107.7, -133.9], [132.6, -109.4], [124.3, -107.3], [121.7, -97.2], [88.6, -62.7]]
BLOCKS.append(A("east block", prism(arc(R1, -rad(46), aw0, 12) + EAST[:-1], 0, MH + 1.2, flatRoof=True), "the mall's east block, a department store (OSM's outline)"))
BLOCKS.append(A("west block", prism(arc(R1, rad(33.5), aw1, 8) + WEST, 0, MH + 1.2, flatRoof=True), "its west block"))
wstar = [[wpt(p, k) for p in BASE] for k in (0, 1)]
def run_of(k, a, b):
    """a tower's outline (in the world) from the corner nearest a to the one nearest b, the short way"""
    P = wstar[k]; n = len(P); i, j = (min(range(n), key=lambda m: math.dist(P[m], q)) for q in (a, b))
    f = [P[(i + m) % n] for m in range((j - i) % n + 1)]; g = [P[(i - m) % n] for m in range((i - j) % n + 1)]
    return min(f, g, key=len)
IN, S_, OUT = [24.7, -3.2], [56.6, -28.7], [81.6, 3.3]
CX = 24.4                                              # the passages' outer side
back = lambda a0, a1, n: arc(R0 - .5, a0, a1, n)
cxa = math.asin(CX / (R0 - .5))
for s, nm in ((1, "west"), (-1, "east")):
    k = 1 if s > 0 else 0; m = lambda p: [s * p[0], p[1]]
    BLOCKS.append(A(f"pocket {nm}", prism(run_of(k, m(IN), m(S_)) + back(s * rad(28), s * cxa, 6), 0, MH + .6, flatRoof=True), "the mall runs in between the crescent and the towers" if s > 0 else None))
    BLOCKS.append(A(f"pocket outer {nm}", prism(run_of(k, m(S_), m([76, -18.3])) + [m([80, -10]), m([94.8, .7])] + back(s * AE, s * rad(28), 7), 0, MH + .6, flatRoof=True)))
# the park front: four glazed bays in steel, the sign over it
fb = (WX1 - WX0) / 4
BLOCKS.append(A("park front", {"type": "wall", "width": r4(WX1 - WX0), "height": MH + 1.2, "thickness": .5, "at": [[r4(WC_), 0, WZ, r4(PI)]],
                               "tiers": [{"h": FH, "openings": [{"at": r4(fb * (k - 1.5)), "width": 8.0, "sill": 0, "springing": 4.2, "head": FLAT, "glass": False} for k in range(4)]}]
                               + [{"h": FH, "openings": [{"at": r4(fb * (k - 1.5) + d), "width": 3.5, "sill": .25, "springing": 4.55, "head": FLAT, "glass": True} for k in range(4) for d in (-3.75, 0, 3.75)]}] * 5 + [{"openings": []}]}, "the front to the park: glass from side to side between the two stone wings"))
STEEL.append(A("park front posts", box(.9, 1.1, MH + 3.5, [(WX0 + fb * k, 0, WZ - .7, 0) for k in range(5)])))
STEEL.append(A("park front shades", box(WX1 - WX0, 1.3, .22, [(WC_, y, WZ - .85, 0) for k in range(1, 7) for y in (FH * k - .5, FH * k + 1.0) if y < 31], cantilever=2, flatRoof=True)))
STEEL.append(A("park canopy", box(WX1 - WX0 + 2, 5.0, .4, [(WC_, 4.5, WZ - 3.0, 0)], cantilever=6), "the canopy over the doors"))
WHITE.append(A("sign", box(17, .8, 12.4, [(WC_, MH + .3, WZ + 1.2, 0)]), "the mall's sign over it ..."))
STEEL.append(A("sign louvres", box(17.6, .3, .18, [(WC_, MH + 1.6 + .75 * k, WZ + .7, 0) for k in range(15)])))
A("sign sun", {"type": "bars", "w": .75, "h": .4, "paths": [[[r4(WC_ + r * cos(t + .22 * r)), r4(MH + 7.4 + r * sin(t + .22 * r)), r4(WZ + .4)] for r in (1.0, 1.9, 2.8, 3.7, 4.4)] for t in [rad(30 * k) for k in range(12)]]}, "... a whirling sun (suria: the sun)")

# ---------------------------------------------------------------- BETWEEN THE TOWERS: the foyer behind the curved front, the concert hall, the passages to the mall
FRONT = [[39.7, 33.2], [27.9, 37.1], [18.1, 39.5], [9.5, 40.9], [0, 41.5], [-9.5, 40.9], [-18.1, 39.5], [-27.9, 37.1], [-39.7, 33.2]]
YL = 13.4
RW = run_of(1, [40.7, 24.3], IN); RE = run_of(0, [-24.7, -3.2], [-40.7, 24.3])
LINK = FRONT + RE[::-1] + back(-cxa, cxa, 6) + RW[::-1]
HB = [27.0, 60.5, -12.25]                              # the hall's block: width, length, its middle
FLOOR.append(A("foyer floor", prism(LINK, 0, .03, walked=True), "the foyer between the towers and the passages either side of the hall, back to the mall"))
CEIL.append(A("foyer roof", prism(LINK, YL, YL + .6, well={"rect": HB[:2], "at": [0, HB[2]]}, flatRoof=True, railing=False)))
A("foyer air", {"type": "interior", "plan": {"points": cw(LINK)}, "height": YL, "at": [[0, 0, 0, 0]]})
for i, (a, b) in enumerate(zip([RW[0]] + FRONT, FRONT + [RE[-1]])):
    L, at_ = wall_line_at(a, b, .3, 0)
    mid = i in (4, 5); ops = curtain_lights(L, .4, 4.4, bay=2.8, pier=.14, end=.15); up = curtain_lights(L, .5, r4(YL + .6 - 5 - .9), bay=2.8, pier=.14, end=.15)
    if mid: ops = [{"at": r4(u), "width": 3.0, "sill": 0, "springing": 3.0, "head": FLAT, "glass": False} for u in (-2.4, 2.4)]
    GLASS.append(A(f"foyer front {i + 1}", {"type": "wall", "width": r4(L), "height": r4(YL + .6), "thickness": .3, "tiers": [{"h": 5, "openings": ops}, {"openings": up}], "at": [at_]}, "the curved glass front to the forecourt" if i == 0 else None))
fr = [[p[0], 0, p[1]] for p in FRONT]
STEEL.append(A("foyer bands", {**sweep(fr[::-1], [(-.1, 0), (.9, .1), (.95, .35), (-.1, .5)], at=[[0, y, 0, 0] for y in (7.2, 9.4, 11.6, 13.7)])}))
STEEL.append(A("entrance canopy", prism([[p[0], p[1]] for p in FRONT[2:7]] + [[-19.5, 45.5], [-10, 47.4], [0, 48], [10, 47.4], [19.5, 45.5]], 4.9, 5.4, cantilever=9), "the canopy over the doors"))
STEEL.append(A("canopy posts", {"type": "column", "radius": .22, "height": 4.9, "sides": 10, "at": [[x, 0, z, 0] for x, z in ((-17, 44.5), (-8, 46.3), (8, 46.3), (17, 44.5))]}))
# the hall: a shoebox of wood, 22.4 m wide; stage and organ at the park end, the stalls rising to the foyer, a balcony round three sides
HW, HT, HH, Z0, Z1 = 11.2, 2.0, 21.0, -41.0, 16.5
hx = HB[0] / 2; ht = hx - HW
door = lambda at, w, h, sill=0: {"at": r4(at), "width": w, "sill": r4(sill), "springing": r4(sill + h), "head": FLAT, "glass": False}
zc = HB[2]; hp = cw([[hx, zc + 30.25], [hx, zc - 30.25], [-hx, zc - 30.25], [-hx, zc + 30.25]])
YBAL, NS_, ROW, RR = 6.0, 30, 1.1, .12                # the balcony, the stalls' rows
ZF = -25.0                                             # the stalls' foot
ZD, ZBD = ZF - 1.0, -9.0                               # the doors beside the stage, the balcony's doors
hf = {}
for i, a in enumerate(hp):
    b = hp[(i + 1) % 4]
    if abs(a[0] - b[0]) < 1: hf[str(i)] = [{"h": 5.0, "openings": [door(along(a, b, [a[0], ZD]), 1.8, 2.5)]}, {"openings": [door(along(a, b, [a[0], ZBD]), 1.5, 2.3, YBAL - 5.0)]}]
WOOD = [A("hall walls", {"type": "enclosure", "plan": {"points": hp}, "thickness": r4(ht), "height": HH, "openings": [], "faces": hf, "interior": True, "at": [[0, 0, 0, 0]]}, "Dewan Filharmonik Petronas: the concert hall between the towers")]
CEIL.append(A("hall roof", box(HB[0], HB[1], .8, [(0, HH, zc, 0)], flatRoof=True)))
WOOD.append(A("hall floor", box(2 * HW, 60.5 - 2 * ht, .06, [(0, 0, zc, 0)], walked=True)))
for i in range(1, NS_): WOOD.append(A(f"stalls {i}", box(2 * HW, ROW * (NS_ - i) + (Z1 - 1.0 - ZF - ROW * NS_), RR, [(0, .06 + RR * (i - 1), (ZF + ROW * i + Z1 - 1.0) / 2, 0)], walked=True), "the stalls, a step to every row" if i == 1 else None))
seat = [(x, .06 + RR * i, ZF + ROW * i + .62, 0) for i in range(NS_) for x in [s * (1.0 + .56 * j) for s in (-1, 1) for j in range(13)]]
seatb = [(s * (HW - .75), YBAL, z, -s * Q) for s in (-1, 1) for z in [-23 + .58 * k for k in range(22)]] + [(s * (HW - .75), YBAL, z, -s * Q) for s in (-1, 1) for z in [-6.5 + .58 * k for k in range(30)]]
SEATS = seat + seatb
RED = [A("seats", box(.5, .46, .44, SEATS), f"{len(SEATS)} seats"), A("seat backs", box(.5, .1, .9, [(x + .24 * sin(a), y, z + .24 * cos(a), a) for x, y, z, a in SEATS]))]
BALW = 2.6
for nm, w, l, at in (("balcony sides", BALW, Z1 - 1.0 + 26.0, [(s * (HW - BALW / 2), YBAL - .35, (Z1 - 1.0 - 26.0) / 2, 0) for s in (-1, 1)]), ("balcony back", 2 * HW - 2 * BALW, 4.0, [(0, YBAL - .35, Z1 - 3.0, 0)])):
    WOOD.append(A(nm, box(w, l, .35, at, walked=True, cantilever=4), "the balcony round three sides, reached from the passages" if "sides" in nm else None))
xi = HW - BALW
WOOD.append(A("balcony fronts", {"type": "bars", "w": .1, "h": 1.0, "caps": True, "paths": [[[s * xi, YBAL + .5, -26.0], [s * xi, YBAL + .5, r4(Z1 - 5.0)], [0, YBAL + .5, r4(Z1 - 5.0)]] for s in (-1, 1)] + [[[s * xi, YBAL + .5, -25.95], [s * HW, YBAL + .5, -25.95]] for s in (-1, 1)]}))
WOOD.append(A("stage", box(19.0, 12.5, .9, [(0, .06, Z0 + 6.25, 0)], walked=True), "the stage"))
WOOD.append(A("stage steps", {"type": "flight", "width": 1.6, "run": .3, "steps": 6, "top": .9, "landing": 0, "railing": False, "at": [[-6.2, .06, r4(Z0 + 12.5 + 1.8), r4(Q)], [7.8, .06, r4(Z0 + 12.5 + 1.8), r4(Q)]]}))
WOOD.append(A("organ case", box(15.0, 1.4, 5.2, [(0, .96, Z0 + .75, 0)]), "the organ, 4,740 pipes behind the stage"))
pipes = [(-6.9 + .345 * i, 5.6 + 3.4 * abs(cos(PI * i / 13.33)) + 2.0 * (1 - abs(i - 20) / 20)) for i in range(41)]
for g in range(5): STEEL.append(A(f"organ pipes {g + 1}", {"type": "column", "radius": .15, "height": r4(5.0 + g * 1.35), "sides": 8, "at": [[r4(x), 6.16, r4(Z0 + .75), 0] for i, (x, h) in enumerate(pipes) if min(4, int((h - 5.6) / 1.1)) == g]}))
WOOD.append(A("hall reflectors", box(4.2, 8.0, .18, [(x, HH - 3.6 - .5 * abs(j), Z0 + 5 + 10.5 * k, 0) for k in range(5) for j, x in ((-1, -4.8), (0, 0), (1, 4.8))], flatRoof=True), "the ceiling's panels, hung to tune the room"))
WOOD.append(A("reflector hangers", box(.24, .24, 4.2, [(x + e, HH - 3.5 - .5 * abs(j), Z0 + 5 + 10.5 * k, 0) for k in range(5) for j, x in ((-1, -4.8), (0, 0), (1, 4.8)) for e in (-1.8, 1.8)])))
WOOD.append(A("hall wall ribs", box(.28, .5, 13.0, [(s * (HW - .14), YBAL + 1.6, z, 0) for s in (-1, 1) for z in [-39 + 2.45 * k for k in range(23)] if abs(z - ZBD) > 1.2], kind="moulding", inside=True)))
# the stairs to the balcony, up the passages against the hall's side
nst, rn = 36, .3
for s, nm in ((1, "west"), (-1, "east")):
    zfoot = ZBD + 1.0 + nst * rn
    STEEL.append(A(f"balcony stair {nm}", {"type": "flight", "width": 1.8, "run": rn, "steps": nst, "top": YBAL - .03, "landing": 2.2, "soffit": .3, "at": [[r4(s * (hx + .02) + (1.8 if s > 0 else 0)), .03, r4(zfoot), r4(Q)]]}, "the stairs in the passages up to the hall's balcony" if s > 0 else None))
    STEEL.append(A(f"balcony stair posts {nm}", {"type": "column", "radius": .12, "height": YBAL - .33, "sides": 8, "at": [[r4(s * (hx + 1.6)), .03, r4(ZBD - 1.0), 0]]}))
# the foyer
item = lambda name, path, pts, about=None, **kw: A(name, {"type": "item", "item": "items/" + path, "at": [[r4(v) for v in p] for p in pts], **kw}, about)
DESK = [A("reception desks", box(5.4, .8, 1.1, tw([(0, .03, 14.6, 0)]) + [[-6, .03, 23, 0], [6, .03, 23, 0]]), "the reception desks: in each lobby, and the hall's box office")]
STEEL.append(A("reception tops", box(5.8, 1.1, .07, tw([(0, 1.13, 14.6, 0)]) + [[-6, 1.13, 23, 0], [6, 1.13, 23, 0]])))
STEEL.append(A("foyer columns", {"type": "column", "radius": .55, "height": YL, "sides": 18, "at": [[s * x, 0, z, 0] for s in (-1, 1) for x, z in ((9, 33), (20, 31), (19, 12), (19.2, -30))]}))
SONG = [A("songket panels", box(3.4, .1, 9.0, tw([(x, 2.6, 11.56, 0) for x in (-8.6, -4.3, 0, 4.3, 8.6)] + [(x, 2.6, -11.56, 0) for x in (-8.6, -4.3, 0, 4.3, 8.6)])), "songket and carved timber on the core's walls"),
        A("songket panels hall", box(.1, 5.0, 5.4, [[s * (hx + .06), 7.2, z, 0] for s in (-1, 1) for z in (10.5, -20.5, -28.5)] ), None), A("songket panels foyer", box(5.0, .1, 7.0, [[x, 5.0, 18.06, 0] for x in (-9.6, -3.2, 3.2, 9.6)]))]

# ---------------------------------------------------------------- FURNISHING
# the office on 20: glass partitions along the ring corridor, desks in rows, meeting tables in the annex
gl = lambda at, w: {"at": at, "width": w, "sill": .1, "springing": 2.65, "head": FLAT, "glass": True}
MALL.append(A("ring partitions", {"type": "wall", "width": 27.6, "height": H, "thickness": .1, "tiers": [{"openings": [door(0, 2.0, 2.3)] + [gl(s * (1.2 + 1.45 + 3.1 * k), 2.9) for s in (-1, 1) for k in range(4)]}],
                                  "at": tw([(13.8 * sin(k * Q), Y(20), 13.8 * cos(k * Q), k * Q) for k in range(4)])}, "the ring corridor round the core, glazed to the offices"))
W4 = [(x, z, a) for k in range(4) for x, z, a in [(*rot(u, v, k * Q), k * Q) for u in (-9.0, -5.8, -2.6, 2.6, 5.8, 9.0) for v in (17.4,)]]
WK = [(x, z, a) for x, z, a in W4 if math.hypot(x, z) < 21.5] + [(x, z, 0) for x in (-4.6, -1.6, 1.6, 4.6) for z in (36.4, 48.6)]
DESK.append(A("desks", box(1.6, .8, .05, tw([(x, Y(20) + .7, z, a) for x, z, a in WK])), "the desks"))
DESK.append(A("desk sides", box(.05, .7, .7, tw([(x + s * .74 * cos(a), Y(20), z - s * .74 * sin(a), a) for x, z, a in WK for s in (-1, 1)]))))
WHITE.append(A("desk screens", box(1.6, .04, .5, tw([(x + .4 * sin(a), Y(20) + .75, z + .4 * cos(a), a) for x, z, a in WK]))))
item("computers", "modern/electronics/laptop", tw([(x, Y(20) + .75, z, a + PI) for x, z, a in WK]))
item("office chairs", "modern/furniture/office-chair", tw([(x - .85 * sin(a), Y(20), z - .85 * cos(a), a) for x, z, a in WK]))
item("meeting table", "modern/furniture/dining-table", tw([(0, Y(20), AZ, 0)]), "the meeting room in the annex")
item("meeting chairs", "modern/furniture/dining-chair", tw([(x, Y(20), AZ + s * 1.0, 0 if s < 0 else PI) for x in (-.5, .5) for s in (-1, 1)]))
item("annex sofas", "modern/furniture/sofa", tw([(s * 5.5, Y(20), 30, -s * Q) for s in (-1, 1)]))
item("toilets", "modern/furniture/toilet", tw([(s * (1.0 + 1.3 * k), Y(n), 4.75, 0) for s in (-1, 1) for k in range(3) for n in (20, 41, 42)]))
item("basins", "modern/household/pedestal-basin", tw([(s * 4.55, Y(n), z, -s * Q) for s in (-1, 1) for z in (7.6, 8.8) for n in (20, 41, 42)]))
item("lobby sofas", "modern/furniture/sofa", tw([(s * 5.2, .03, 31, -s * Q) for s in (-1, 1)] + [(s * 5.2, .03, 35, -s * Q) for s in (-1, 1)]), "seats in the lobbies' round annexes")
item("sky benches", "modern/infra/bench", tw([(x, Y(n), z, a) for n in (41, 42) for x, z, a in ((-8, 17.5, PI), (8, 17.5, PI), (0, -17.5, 0))]))
item("deck benches", "modern/infra/bench", tw([(0, Y(86), -5.6, PI), (0, Y(86), 5.6, 0)]), "the deck: benches, telescopes at the glass")
tele = tw([(8.6 * cos(rad(22.5 + 45 * k)), Y(86), 8.6 * sin(rad(22.5 + 45 * k)), -rad(22.5 + 45 * k)) for k in range(8)])
STEEL.append(A("telescope posts", {"type": "column", "radius": .06, "height": 1.2, "sides": 8, "at": tele}))
STEEL.append(A("telescopes", box(.62, .2, .24, [[p[0], p[1] + 1.2, p[2], p[3]] for p in tele])))
# the shops
SHOP = [(a, k, r) for a in bays for k in range(NF) for r in (0, 1) if r == 0 or not shut(a)]
def shop_at(a, k, r, t, d, turn=0):
    rr = (R0 + .35 + d) if r == 0 else (R1 - .35 - d); x, z = pol(a, rr)
    return (x + t * cos(a), FH * k + (.03 if k == 0 else 0), z + t * sin(a), -a + (0 if r else PI) + turn)
HUES = ["#8c2f39", "#1f4e5f", "#2b2b2e", "#b8862f"]
SIGNS = [A(f"shop signs {i + 1}", box(3.4, .1, .55, [shop_at(a, k, r, 0, (RV - RG - R0 if r == 0 else R1 - RV - RG) - .08, 0)[:1] + (FH * k + 3.5,) + shop_at(a, k, r, 0, (RV - RG - R0 if r == 0 else R1 - RV - RG) - .08, 0)[2:]
           for j, (a, k, r) in enumerate(SHOP) if (j * 7 + k) % 4 == i])) for i in range(4)]
GOODS = A("shop shelves", box(5.6, .5, 2.2, [shop_at(a, k, r, 0, 0) for a, k, r in SHOP]), "the shops' shelves")
DESK.append(A("shop counters", box(1.8, .7, .95, [shop_at(a, k, r, 2.4, 3.4) for a, k, r in SHOP])))
GOOD2 = A("shop tables", box(1.6, 1.0, .8, [shop_at(a, k, r, -2.2, 3.6) for a, k, r in SHOP]))
item("mall benches", "modern/infra/bench", [(*pol(a, RV)[:1], .03, pol(a, RV)[1], -a + e) for a in (-.72, -.36, .36, .72) for e in (0,)] + [(WC_ + s * 9, .03, -104, s * Q) for s in (-1, 1)])
# the towers' stand of a model in the deck
STEEL.append(A("model towers", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": .13, "b": .13}, {"s": .75, "a": .12, "b": .12}, {"s": 1.1, "a": .06, "b": .06}, {"s": 1.45, "a": .005, "b": .005}],
                                "at": tw([(-7.4 + s * .0, Y(86) + .8, s * .28, 0) for s in (-1, 1)])}, "a model of the two on the deck"))
DESK.append(A("model stand", box(.8, 1.2, .8, tw([(-7.4, Y(86), 0, 0)]))))

# ---------------------------------------------------------------- THE GROUND: the forecourt with its fountains, the park front, the lake
GX, GZ0, GZ1 = 178.0, -250.0, 184.0
D.slabs("ground", split([(-GX, GZ0, GX, GZ1)], 60), -.4, h=.4, walked=True, about="the paved ground round it all")
S = Site(NAME, origin=(3.15785, 101.7117), yaw=0)
MID, UX = (10.207, -7.621), (-.76128, .64842)
world = lambda ring: [[(x - MID[0]) * UX[0] + (z - MID[1]) * UX[1], -(x - MID[0]) * UX[1] + (z - MID[1]) * UX[0]] for x, z in ring]
from curtain import simplify
lake = world(max((f for f in S.find(natural="water") if "Tasik" in (f.name or "")), key=lambda f: abs(area2(f.rings[0]))).rings[0])
for f in (lambda p: p[1] + 247.0, lambda p: 72 - p[0]): lake = clip(lake, f)
LAKE = [p for i, p in enumerate(lake) if math.dist(p, lake[i - 1]) > 1.2]
WATER = [A("lake", prism(LAKE, 0, .05), "Tasik Simfoni, the lake before the park front (OSM's outline, its near end)")]
KERB = [A("lake kerb", sweep([[x, 0, z] for x, z in cw(LAKE)], [(-.1, 0), (.5, 0), (.5, .22), (-.1, .22)], True))]
POOL = [((-5.6, 1.6), (96.2, 150.4)), ((3.7, 10.9), (96, 150.2)), ((-2.7, 1.2), (45.9 + 4.4, 63.7)), ((4.2, 8.1), (46 + 4.4, 63.8)), ((-1.5, 7.5), (161, 165))]
for i, ((x0, x1), (z0, z1)) in enumerate(POOL):
    WATER.append(A(f"pool {i + 1}", box(x1 - x0, z1 - z0, .3, [((x0 + x1) / 2, 0, (z0 + z1) / 2, 0)]), "the forecourt's long pools on the towers' axis" if i == 0 else None))
    KERB.append(A(f"pool kerb {i + 1}", {"type": "bars", "w": .4, "h": .45, "closed": True, "paths": [[[x0, .22, z0], [x1, .22, z0], [x1, .22, z1], [x0, .22, z1]]]}))
jet = lambda h, r=.16: {"type": "loft", "axis": "y", "sides": 7, "sections": [{"s": 0, "a": r * .5, "b": r * .5}, {"s": h * .7, "a": r, "b": r}, {"s": h * .93, "a": r * 2.2, "b": r * 2.2}, {"s": h, "a": r * .6, "b": r * .6}]}
FOAM = [A("forecourt jets", {**jet(3.2), "at": [[x, .28, z, 0] for x in (-2, 7.3) for z in range(100, 150, 5)]}, "their fountains"),
        A("lake jets", {**jet(9.0, .24), "at": [[r4(-14 + 5.5 * cos(rad(30 * k))), .04, r4(-196 + 5.5 * sin(rad(30 * k))), 0] for k in range(12)]}, "the Symphony Lake's dancing fountains"),
        A("lake jet", {**jet(22.0, .4), "at": [[-14, .04, -196, 0], [-40, .04, -222, 0]]}),
        A("lake arches", {"type": "bars", "w": .14, "caps": False, "paths": [[[r4(-14 + (6 + 8 * u) * cos(rad(18 * k))), r4(.05 + 20 * u * (1 - u)), r4(-196 + (6 + 8 * u) * sin(rad(18 * k)))] for u in [j / 8 for j in range(9)]] for k in range(20)]})]
LAWN = []
def lawn(nm, pts, about=None): LAWN.append(A(nm, prism(pts, -.02, .1, walked=True), about))
ringp = lambda cx, cz, rx, rz, a0, a1, n: [[cx + rx * cos(rad(a0 + (a1 - a0) * k / n)), cz + rz * sin(rad(a0 + (a1 - a0) * k / n))] for k in range(n + 1)]
for s, nm in ((1, "west"), (-1, "east")):
    lawn(f"forecourt lawn {nm}", [[2.5 + s * 17, 100], [2.5 + s * 17, 160]] + ringp(2.5, 128, s * 52, 38, 58, -46, 10), "the forecourt's lawns either side of the pools" if s > 0 else None)
    lawn(f"street lawn {nm}", [[s * 100, 40], [s * 172, 40], [s * 172, 150], [s * 80, 150]])
lawn("park lawn west", [[82, -175], [172, -122], [172, -244], [82, -244]], "the KLCC Park round the lake")
lawn("park lawn east", [[-90, -172], [-172, -130], [-172, -244], [-90, -244]])
ESP = [A("esplanade", prism([[-20, -128], [30, -128], [66, -168], [30, -168], [14, -158], [-22, -158], [-52, -170], [-58, -168]], 0, .03, walked=True), "the esplanade between the mall and the lake, paved in red and grey")]
A("esplanade steps", {"type": "sweep", "sharp": True, "step": 99, "profile": [[0, 0], [1.2, 0], [1.2, .3], [.8, .3], [.8, .6], [.4, .6], [.4, .9], [0, .9]], "paths": [[[24, 0, -128.5], [33.4, 0, -128.4], [66, 0, -163]][::-1], [[-58, 0, -163], [-24, 0, -129.5], [-15, 0, -129.4]][::-1]]}, "the stepped seats along its planting")
KERB.append("esplanade steps")
rp = lambda pts: [(x, 0, z) for x, z in pts]
plant(D, "palm", rp([(s * 14 + 2.5, z) for s in (-1, 1) for z in range(98, 162, 9)] + [(x, z) for x, z in ((37, -140), (44, -147), (51, -154), (58, -161), (-29, -139), (-37, -147), (-45, -155), (-52, -162))] + [(s * 28, 52) for s in (-1, 1)]), about="palms along the pools and the esplanade")
plant(D, "broadleaf", rp([(2.5 + s * (30 + 9 * (i % 3)), 104 + 8 * i) for s in (-1, 1) for i in range(6)] + [(s * (105 + 13 * (i % 5)), 50 + 17 * (i // 5) + 5 * (i % 2)) for s in (-1, 1) for i in range(25)]
                         + [(s * (97 + 16 * (i % 5)), -184 - 14 * (i // 5) - 4 * (i % 2)) for s in (-1, 1) for i in range(20)]), about="the park's trees")
item("park lamps", "modern/street/street-lamp", [(2.5 + s * 12, 0, z, 0 if s < 0 else PI) for s in (-1, 1) for z in (94, 124, 154)] + [(x, .03, -160, 0) for x in (-20, 6, 32)])
item("park benches", "modern/street/bench", [(x, .03, -156, PI) for x in (-14, -2, 10)] + [(2.5 + s * 13.5, 0, z, -s * Q) for s in (-1, 1) for z in (110, 138)])

# ---------------------------------------------------------------- order, doors, facts
A("doors", {"type": "marker", "role": "door", "at": [[x, 0, 41.0, 0] for x in (-4.8, 4.8)], "data": {"w": 3.0, "h": 3.0}})


LATE = {"reflector hangers": 5, "hall reflectors": 6, "bridge rails": 5, "crescent back over": 20.5, "mall stairs": 6, "organ pipes": 1, **{n: .6 for n in SHELL}}


def low(n):
    """where in the building's making a part comes: by the foot of its highest copy"""
    d = D.parts[n]; base = max((a[1] for a in d["at"]), default=0) if "at" in d else 0
    if d["type"] == "bars":
        base += min(p[1] for l in d.get("lines", []) for p in (l[:3], l[3:])) if d.get("lines") else min(p[1] for q in d["paths"] for p in q)
    elif d["type"] == "sweep":
        ps = d.get("paths", [d.get("path")]); base += min(p[1] if len(p) == 3 else 0 for q in ps for p in q) + min(v for _, v in d["profile"]) * .1
    elif d["type"] == "mesh": base = min(d["verts"][1::3])
    return base


order = {n: i for i, n in enumerate(D.build)}
D.build.sort(key=lambda n: (round(low(n) + LATE.get(n, 0), 1), order[n]))
D.first([n for n in D.build if n.startswith("ground")])
D.write(f"assets/architecture/{NAME}.json", "Petronas Twin Towers",
        "THE PETRONAS TWIN TOWERS, Kuala Lumpur (Cesar Pelli, 1992-98): two towers of 88 storeys, 451.9 m to the tips, their plan two squares turned on each other with a circle's segment in every inner corner, "
        "setting back at floors 60, 73, 82, 85 and 88 to a crown and a pinnacle with its ring ball; each with a round annex of 44 storeys; ribbons of glass under steel sunshades at every floor; the two-storey "
        "skybridge at 170 m on its two-hinged arch. Between them the Dewan Filharmonik Petronas behind a curved foyer; behind, the Suria KLCC mall, a crescent of six storeys round a void with a domed rotunda, "
        "its glass front to the park and Lake Symphony. Walked: the lobbies, the office floor on 20, the sky lobbies on 41 and 42 and the bridge, the deck on 86 (two lifts and a stair of "
        f"{84 + 960 + 1144} steps in each core), the concert hall with its balcony, the mall's six floors. Plans, site: OpenStreetMap, {ATTRIBUTION}. (code/tools/archgen/petronas.py)",
        era="1998-today", region="Malaysia", railing={"type": "iron"},
        facts={"height": {"value": TIP, "parts": ["tip"], "src": "Wikipedia, CTBUH"}, "skybridge": {"value": Y(41), "parts": ["bridge floors"], "src": "Wikipedia"}, "observation deck": {"value": Y(86), "parts": ["deck floor"], "src": "Wikipedia"}},
        signature=["two equal towers on an eight-pointed star with rounds between the points", "bands of steel sunshades at every storey", "the two-storey skybridge on its slanting legs", "a round annex at each tower's shoulder", "stepped crown, ring ball and spire"])

# ---------------------------------------------------------------- THE FINISH
STAR8 = lambda r, inner, f, rt=0: {"shape": "star", "n": 8, "r": r, "inner": inner, "fill": f, **({"rot": rt} if rt else {})}
ring = lambda r, w, f: {"shape": "ring", "r": r, "w": w, "fill": f}
petal = lambda n, r, i, w, f: {"shape": "petals", "n": n, "r": r, "inner": i, "w": w, "fill": f}
MARBLE = ["#e9dfc9", "#7c3f35", "#2f3b3a", "#c2a878", "#f4efe3"]
up = lambda y: r4(y if y < 15.6 else y - 31.2)            # (a tile's middle lies at the ground)
PATTERNS = {
    "materials": {
        "petronas glass": {"size": [1.35, 4.0], "palette": ["#2f4a48", "#4f7370", "#22312f", "#b9c2c4"], "_about": "the Petronas Towers' ribbon windows: grey-green glass, thin mullions", "layers": [
            {"field": "cloud", "colors": [0, 1], "freq": .5, "amount": .8}, {"shape": "vband", "w": .07, "fill": 3, "at": [0, 0]}]},
        "petronas steel": {"size": [2.7, 2.7], "palette": ["#cfd4d8", "#dfe3e6", "#aeb4b9"], "_about": "satin stainless steel in plain sheets, fine joints", "layers": [
            {"field": "cloud", "colors": [0, 1], "freq": .4, "amount": .5}, {"shape": "band", "w": .012, "fill": 2}, {"shape": "vband", "w": .012, "fill": 2}]},
        "suria front": {"size": [9.0, 31.2], "res": 1024, "palette": ["#e0d6c4", "#cbbfa9", "#3c5f63", "#ece5d8", "#a9b0b0"], "_about": "the Suria KLCC mall's stone front, a bay 9 m wide and its whole height: cream slabs in courses, three rows of windows under metal hoods, an arcade", "layers": [
            {"shape": "rect", "w": 1.12, "h": .74, "fill": 0, "grid": [8, 40], "vary": .03}, {"shape": "band", "w": .05, "fill": 1, "grid": [1, 20]},
            *[{"shape": "band", "w": w, "fill": 3, "at": [0, up(y)]} for y, w in ((5.4, .5), (12.6, .35), (25.6, .4), (30.4, 1.2))],
            *[l for y, w, h, n in ((2.3, 6.4, 3.6, 4), (9.2, 5.0, 2.4, 4), (18.0, 5.0, 2.4, 4), (23.0, 5.0, 1.8, 4)) for l in ({"shape": "rect", "w": w, "h": h, "fill": 2, "at": [0, up(y)]},
              *[{"shape": "rect", "w": .12, "h": h, "fill": 4, "at": [w * (j / n - .5), up(y)]} for j in range(1, n)], {"shape": "rect", "w": w + .5, "h": .3, "fill": 4, "at": [0, up(y + h / 2 + .15)]})]]},
        "suria dome": {"size": [1.2, 1.2], "palette": ["#b4b8ad", "#c6cabf", "#989d92"], "_about": "ribbed metal sheet", "layers": [{"shape": "vband", "w": .05, "fill": 2, "grid": [4, 1]}, {"shape": "vband", "w": .06, "fill": 1, "at": [.1, 0], "grid": [4, 1]}]},
        "shop goods": {"size": [2.8, 2.2], "palette": ["#efe9dc", "#b4483a", "#3f6f8c", "#d9a441", "#4d7a55", "#6a4f7a"], "_about": "a shop's shelves, full", "layers": [
            *[{"shape": "rect", "w": .3, "h": h, "fill": 1 + (i * 3 + j) % 5, "at": [-1.2 + .4 * i, -.95 + .55 * j + h / 2 - .1]} for i in range(7) for j in range(4) for h in [.26 + .05 * ((i + 2 * j) % 4)]],
            *[{"shape": "band", "w": .04, "fill": "#8a7a66", "at": [0, -1.07 + .55 * j]} for j in range(5)]]}},
    "floors": {
        "petronas lobby": {"size": [58, 58], "repeat": False, "palette": MARBLE, "res": 2048, "ground": 0, "_about": "the Petronas Towers' lobby floor, a PANEL: the star in marbles round the core, songket's lozenges between its rays", "layers": [
            {"field": "cloud", "colors": [0, 4], "freq": 6, "amount": .5}, STAR8(28.6, .765, 3), STAR8(28.0, .765, 0), ring(24.6, .5, 2), STAR8(24.0, .765, 1), STAR8(23.3, .765, 4), ring(20.2, .3, 3),
            petal(16, 19.9, 14.5, 1.6, 1), petal(16, 19.2, 15.2, .8, 3), petal(32, 23.0, 20.6, .7, 2), STAR8(17.0, .765, 2), STAR8(16.6, .765, 3), STAR8(16.2, .765, 0), {"shape": "rect", "w": 23, "h": 23, "fill": 4},
            *[STAR8(q, .765, f) | {"at": [[-10 + 2.5 * k, 0] for k in range(9)]} for q, f in ((1.05, 3), (.85, 1), (.5, 0))]]},
        "songket floor": {"size": [2.4, 2.4], "palette": MARBLE, "res": 768, "ground": 0, "_about": "polished marble after songket: eight-pointed stars, a lozenge between each four", "layers": [
            {"field": "cloud", "colors": [0, 4], "freq": 2, "amount": .6}, {"shape": "frame", "w": 2.4, "h": 2.4, "t": .05, "fill": 3}, STAR8(.62, .765, 1), STAR8(.5, .765, 4), STAR8(.26, .765, 2),
            {"shape": "poly", "n": 4, "r": .34, "fill": 2, "at": [[1.2, 1.2], [-1.2, 1.2], [1.2, -1.2], [-1.2, -1.2]]}, {"shape": "poly", "n": 4, "r": .2, "fill": 3, "at": [[1.2, 1.2], [-1.2, 1.2], [1.2, -1.2], [-1.2, -1.2]]}]},
        "esplanade": {"size": [6, 6], "palette": ["#8d5a4d", "#75706b", "#a0705f", "#5f5b58"], "res": 768, "_about": "the KLCC esplanade: red and grey pavers", "layers": [
            {"shape": "rect", "w": .28, "h": .28, "fill": 0, "grid": [20, 20], "vary": .09}, {"shape": "poly", "n": 4, "r": 2.1, "fill": 1, "alpha": .75}, {"shape": "poly", "n": 4, "r": 1.1, "fill": 2}, {"shape": "band", "w": .3, "fill": 3, "at": [0, 2.85]}, {"shape": "vband", "w": .3, "fill": 3, "at": [2.85, 0]}]}},
    "fabrics": {"songket": {"size": [.9, 1.2], "palette": ["#4a1a1c", "#c79a3f", "#e7c878", "#23302c"], "res": 768, "_about": "Malay songket: gold thread on dark red, rows of stars (bunga bintang), lozenges, a sawtooth hem (pucuk rebung)", "layers": [
        {"field": "speckle", "colors": [0, 3], "grain": .004, "amount": .4}, STAR8(.2, .5, 1), STAR8(.12, .5, 0), STAR8(.07, .5, 2), {"shape": "poly", "n": 4, "r": .13, "fill": 1, "at": [[.45, 0], [-.45, 0]]}, {"shape": "poly", "n": 4, "r": .07, "fill": 0, "at": [[.45, 0], [-.45, 0]]},
        *[{"shape": "points", "points": [[x - .07, s * .6], [x + .07, s * .6], [x, s * .32]], "fill": 1} for x in (-.375, -.225, -.075, .075, .225, .375) for s in (-1, 1)], *[{"shape": "band", "w": .02, "fill": 2, "at": [0, s * .28]} for s in (-1, 1)]]}}}


def put_patterns():
    """each pattern on a line of its own at the end of its family's file (a line already there is replaced)"""
    for fam, pats in PATTERNS.items():
        path = os.path.join(ROOT, f"assets/patterns/{fam}.json"); text = open(path).read()
        for k in pats: text = re.sub(r',\n    "%s": \{"size".*' % re.escape(k), lambda m: "," if m.group().endswith(",") else "", text)
        text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text); end = re.search(r"\s*\}\s*\}\s*$", text)
        text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
        json.loads(text); open(path, "w").write(text)


put_patterns()
HALLW = ["#b98457", "#a87447", "#c89566", "#8d5d38"]
CREAM = ["#efe8d8", "#e2d8c2", "#f7f2e6", "#d2c6ac"]
GLAZE = {"pattern": "materials/petronas glass"}
names = lambda *heads: [n for n in D.build if any(n.startswith(h) for h in heads)]
steel = {"pattern": "materials/petronas steel", "moss": False}
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Petronas Twin Towers", "building": f"architecture/{NAME}",
    "_about": "The Petronas Towers: stainless steel sunshades over ribbons of grey-green glass; inside marble floors after songket, timber and songket panels; the mall's cream stone, its white galleries and glass; the hall's warm wood.",
    "stone": {"color": "#e6e0d2", "accent": "#d3cab6", "pat": "plaster"},
    "rules": [
        {"parts": WATER, "color": "#4f8f96", "accent": "#3f7c84", "pat": "plaster", "_about": "the water"}, {"parts": FOAM, "color": "#eef4f6", "accent": "#dbe7ea", "pat": "plaster"},
        {"parts": LAWN, "pattern": "materials/grass", "palette": "lawn"},
        {"parts": ["palm fronds", "broadleaf crowns"], "pattern": "materials/grass", "palette": ["#3f6a2c", "#335624", "#4f7d38", "#28431b"]}, {"parts": ["palm trunks", "broadleaf trunks"], "pattern": "timber/bark", "palette": "oak-grey"},
        {"parts": ESP, "surface": "floor", "pattern": "floors/esplanade"}, {"parts": names("ground"), "surface": "floor", "pattern": "floors/flagstones", "palette": ["#b9b2a4", "#a8a092", "#c8c1b3", "#8f887b"], "scale": 1.6}, {"parts": KERB, "pattern": "stone/granite"},
        *[{"parts": ["lobby floor"], "surface": "floor", "pattern": "floors/petronas lobby", "at": [cx, 0], "turn": r4(math.degrees(yaw)), "within": [cx - 34, -34, cx + 34, 29.5]} for cx, yaw in TW],
        {"parts": ["lobby floor", "foyer floor"], "surface": "floor", "pattern": "floors/songket floor"},
        {"parts": ["mall floor", "wing floor"] + names("gallery floor", "wing galleries", "footbridges"), "surface": "floor", "pattern": "floors/songket floor", "palette": ["#e6decd", "#d3c0a2", "#b3a78f", "#d2c4a6", "#eee7d9"], "scale": 1.5},
        {"parts": names("bridge floors"), "surface": "floor", "pattern": "stone/granite", "palette": ["#4a4c4e", "#3a3c3e", "#5b5d60", "#2c2e30"]},
        {"parts": names("office floor", "core floor 20"), "surface": "floor", "pattern": "fabrics/plain", "palette": ["#5d6a70", "#525e64", "#6b787e", "#454f54"], "_about": "the offices' carpet"},
        {"parts": names("level 41", "level 42", "deck floor", "core floor"), "surface": "floor", "pattern": "floors/songket floor", "palette": ["#d8d0c0", "#6d6a64", "#3f4645", "#a89a7c", "#e8e2d6"]},
        {"parts": SONG, "pattern": "fabrics/songket", "scale": 2.0}, {"parts": RED, "color": "#7d2f33", "accent": "#6a262a", "pat": "plaster"},
        {"parts": [GOODS, GOOD2], "surface": "wall", "pattern": "materials/shop goods"}, *[{"parts": [n], "color": h, "accent": h, "pat": "plaster"} for n, h in zip(SIGNS, HUES)], {"parts": ["sign sun"], "color": "#3b3f8c"},
        {"parts": ["mall panels"], "pattern": "materials/paint", "palette": ["#a9cfcc", "#bcdcd8", "#a9cfcc", "#98c0bd"], "moss": False, "opacity": .3},
        {"parts": ["dome rays", "dome eye", "wing skylight"] + names("void vault east", "void vault west"), "pattern": "materials/paint", "palette": ["#d9efee", "#c6e2e2", "#e4f4f4", "#c6e2e2"], "moss": False, "opacity": .5},
        {"parts": ["dome shell"], "pattern": "materials/suria dome"},
        {"parts": ["hall walls", "hall roof"], "side": "out", "above": 13.9, "pattern": "stone/plaster", "palette": CREAM, "moss": False},
        {"parts": WOOD, "surface": "wall", "pattern": "timber/panelling", "palette": HALLW, "scale": 1.6}, {"parts": WOOD, "pattern": "timber/planks", "palette": HALLW, "scale": 1.5},
        {"parts": DESK, "pattern": "timber/panelling", "palette": "walnut"},
        {"parts": names("core 1", "core 41", "core 42", "lift bank 1.", "lift bank 41", "lift bank 42"), "surface": "wall", "pattern": "timber/panelling", "palette": "walnut", "scale": 2, "_about": "the core's timber lining"},
        {"parts": STEEL, **steel, "_about": "the stainless steel"},
        {"parts": BLOCKS, "surface": "wall", "side": "out", "pattern": "materials/suria front"}, {"parts": BLOCKS + CEIL, "surface": "floor", "pattern": "stone/granite", "palette": ["#b8b3a8", "#a8a398", "#c8c3b8", "#8f8a80"]},
        {"parts": names("foyer front"), "surface": "wall", **steel}, {"parts": FILM, "pattern": "materials/paint", "palette": ["#23403d", "#2c4a46", "#1d3633", "#23403d"], "moss": False, "opacity": .55, "_about": "the tint of the walked floors' glass"},
        {"parts": GLASS, "surface": "floor", **steel}, {"parts": GLASS, "surface": "wall", "side": "in", **steel},
        {"parts": GLASS, "surface": "ceiling", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": GLASS, **GLAZE, "_about": "the ribbon windows"},
        {"pattern": "stone/plaster", "palette": CREAM, "moss": False}]})
index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}"))
print(NAME, "seats", len(SEATS), "parts", len(D.parts))
