#!/usr/bin/env python3
"""THE ORCHESTRA, THE BAND AND THE PARLOUR (2027-01-01; docs/items.md "Crafts and trades" has the first instruments):
the instruments the world still lacked, in craftgen2.py's manner (its helpers, its frame, materials as roles):

- BOWED: the cello and the double bass (`bowed`: one viol of a body outline, a depth, a string length), on their endpins
- BRASS: the trombone (its slide a `slide`), the tuba, the French horn -- conical tubes laid by `horn`
- REED: the clarinet, the alto saxophone, the Highland bagpipes, the accordion (piano or button keyed)
- PLUCKED: the five-string banjo, the prima balalaika
- the DRUM KIT (the snare is tools/drum's)

    python3 code/tools/instrumentgen.py [name ...]     # -> assets/items/tools/*.json, registered (all of them without a name)

THE FRAME is craftgen's: an instrument's neck up +y, its face +z (the lute's); a brass or a saxophone bell toward +x, as
the trumpet's; what stands on the floor (cello, bass, tuba, drums) has its origin there.
"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "modern"))
from kit import use, slide
from craftgen2 import item, box, rod, sphere, lathe, plate, loft, euler, sweep, band, smooth, write, toward, orient, LUTE_HOLD, ROOT

UP = {"axis": [0, 1, 0], "face": [1, 0, 0]}   # (carried as it is drawn: +y up, +x ahead)
MUSIC = "tools/music"


# ---- helpers ----------------------------------------------------------------------------------------------------
def arcs(c, r, a0, a1, n=6, plane="xy"):
    """n + 1 points round c from a0 to a1 degrees; `plane` the two axes the angle runs in (the first at 0)"""
    i, j = "xyz".index(plane[0]), "xyz".index(plane[1])
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n); p = list(c)
        p[i] += r * math.cos(a); p[j] += r * math.sin(a); out.append(p)
    return out


def even(path, n):
    """n + 1 points evenly spaced along a polyline (a sweep spreads its `radii` by point, not by length)"""
    d = [0]
    for a, b in zip(path, path[1:]): d.append(d[-1] + math.dist(a, b))
    out, k = [], 0
    for i in range(n + 1):
        s = d[-1] * i / n
        while k < len(d) - 2 and d[k + 1] < s: k += 1
        t = (s - d[k]) / ((d[k + 1] - d[k]) or 1)
        out.append([path[k][j] + (path[k + 1][j] - path[k][j]) * t for j in range(3)])
    return out


def horn(id_, mat, path, r0, r1, n, grow=1.0, **k):
    """a conical tube along a path, r0 to r1 wide (`grow` over 1: narrow for long, then opening)"""
    return sweep(id_, mat, even(path, n), radii=[r0 + (r1 - r0) * (i / n) ** grow for i in range(n + 1)], seg=2, **k)


def bell(id_, mat, prof, at, t=0.0015, **k):
    """a flared bell from its throat to its rim [[r, y]...], rolled over at the edge and seen from inside too"""
    r, y = prof[-1]
    return lathe(id_, mat, prof + [[r + t, y + t], [r, y + 2 * t], [r - 2 * t, y + t]], at, caps=False, double=True, smooth=True, **{"sides": 24, **k})


def mouthpiece(id_, mat, at, k=1.0):
    """a brass instrument's: the shank at 0, the cup's rim at the far end, k times a trumpet's"""
    return lathe(id_, mat, [[a * k, b * k] for a, b in ([0.0045, 0], [0.005, 0.045], [0.0085, 0.065], [0.0135, 0.082], [0.0135, 0.088], [0.009, 0.088], [0.0, 0.07])], at, sides=12, smooth=True)


def loop(x, y0, y1, z, w):
    """a valve's tuning slide: a U down from y0 to y1, w across, in the plane z"""
    return [[x - w / 2, y0, z], [x - w / 2, y1 + w / 2, z], *arcs([x, y1 + w / 2, z], w / 2, 180, 360, 4)[1:-1], [x + w / 2, y1 + w / 2, z], [x + w / 2, y0, z]]


# ==== BOWED ========================================================================================================
def viol_outline(bouts, k=1.0, n=2):
    """a viol's outline from its right half, bottom to top, in three curves [(y, half-width)...] -- the lower bout, the
    waist and the upper bout: between them stand the corners, which one curve through all would round off"""
    half = [q for b in bouts for q in smooth(b, n)]
    y0, y1 = half[0][0], half[-1][0]
    right = [[hw * k, y] for y, hw in half if hw > 1e-6]
    return [[0, y0]] + right + [[0, y1]] + [[-x, y] for x, y in reversed(right)]


def bowed(bouts, depth, pin, bridge, height, string, board, width, peg_z, pegs):
    """the parts of a cello or a bass standing on its endpin (`pin` long): the body of `bouts` and `depth`, the bridge at
    y `bridge` over the body's foot and `height` high, the strings `string` long to the nut, the fingerboard `board` long
    and `width` (nut, end) wide, the nut `peg_z` before the belly; `pegs` the head's parts, given the nut's place"""
    top, nut = depth / 2, pin + bridge + string
    shift = lambda o: [[x, y + pin] for x, y in o]
    H = bouts[-1][-1][0] + pin                                        # (the body's top)
    zn, zb = top + peg_z, top + height                                # (the strings' two ends)
    fall = (zb - zn) / string
    a = math.degrees(math.atan(fall))
    zs = lambda y: zn + (nut - y) * fall                             # (the strings' height over the belly at y)
    yb = pin + bridge
    wn, we = width
    mid = nut - board / 2
    fh = [bouts[1][0][0] + pin, bouts[1][-1][0] + pin]               # (the f-holes lie between the corners)
    fx = lambda f: bouts[1][len(bouts[1]) // 2][1] * f
    s = string / 0.69
    return [
        plate("back", "body", shift(viol_outline(bouts)), 0.006, [0, 0, -depth / 2 + 0.003]),
        plate("ribs", "body", shift(viol_outline(bouts, 0.965)), depth - 0.008, [0, 0, 0]),
        plate("belly", "top", shift(viol_outline(bouts)), 0.006, [0, 0, depth / 2 - 0.003]),
        sweep("fholes", "dark", [[fx(0.42), fh[1] - 0.02, top + 0.0006], [fx(0.5), fh[1] - 0.035, top + 0.0006], [fx(0.56), (fh[0] + fh[1]) / 2 + 0.02, top + 0.0006],
                                 [fx(0.66), (fh[0] + fh[1]) / 2 - 0.04, top + 0.0006], [fx(0.78), fh[0] + 0.005, top + 0.0006], [fx(0.88), fh[0] + 0.02, top + 0.0006]], section=[0.008 * s, 0.002], up=[0, 0, 1], mirror="x"),
        # the neck rising out of the body's shoulder behind the fingerboard, the board laid at the strings' slope
        plate("heel", "body", [[H - 0.008, -depth * 0.2], [H + 0.014 * s, -depth * 0.2], [H + 0.06 * s, zs(H) - 0.05 * s], [H + 0.06 * s, zs(H) - 0.022 * s], [H - 0.008, zs(H) - 0.022 * s]], wn * 1.12, [0, 0, 0, *euler([0, 1, 0], [0, 0, 1], [1, 0, 0])]),
        sweep("neck", "body", [[0, H + 0.02, zs(H + 0.02) - 0.03 * s], [0, (H + nut) / 2, zs((H + nut) / 2) - 0.03 * s], [0, nut, zn - 0.026 * s]], section=[wn * 1.1, 0.034 * s], up=[0, 0, 1]),
        plate("fingerboard", "fittings", [[-we / 2, -board / 2], [we / 2, -board / 2], [wn / 2, board / 2], [-wn / 2, board / 2]], 0.012 * s, [0, mid, zs(mid) - 0.012 * s, 0, -a, 0]),
        box("nut", "fittings", [wn, 0.006, 0.014 * s], [0, nut, zn - 0.006]),
        plate("bridge", "bridgeWood", [[-0.045 * s, 0], [-0.02 * s, 0], [0, height * 0.28], [0.02 * s, 0], [0.045 * s, 0], [0.03 * s, height * 0.5], [0.042 * s, height * 0.86], [0, height], [-0.042 * s, height * 0.86], [-0.03 * s, height * 0.5]],
              0.009 * s, [0, yb, top, 0, 90, 0]),
        *[rod(f"string{i}", "string", r * s, [x * we * 0.9, yb, zb - dz * s], [x * wn * 0.8, nut, zn + 0.001], 4) for i, (x, r, dz) in enumerate(((-0.45, 0.0011, 0.006), (-0.16, 0.0009, 0.001), (0.16, 0.0007, 0.001), (0.45, 0.0006, 0.006)))],
        plate("tailpiece", "fittings", [[-0.014 * s, -0.115 * s], [0.014 * s, -0.115 * s], [0.032 * s, 0.1 * s], [0, 0.11 * s], [-0.032 * s, 0.1 * s]], 0.01 * s,
              [0, pin + 0.13 * s, top + 0.02 * s + height * 0.25, 0, math.degrees(math.atan(height * 0.5 / (0.22 * s))), 0]),
        rod("tailgut", "string", 0.002 * s, [0, pin + 0.02 * s, top + 0.02 * s], [0, pin - 0.004, 0], 4),
        *[rod(f"after{i}", "string", 0.0008 * s, [x * we * 0.9, yb, zb - 0.003 * s], [x * 0.05 * s, pin + 0.225 * s, top + 0.026 * s + height * 0.48], 4) for i, x in enumerate((-0.45, -0.16, 0.16, 0.45))],
        # the endpin in its button
        lathe("button", "fittings", [[0.012 * s, 0], [0.018 * s, 0.006], [0.02 * s, 0.03]], [0, pin - 0.026, 0], sides=10),
        lathe("endpin", "steel", [[0, 0], [0.004, 0.018], [0.005, 0.024], [0.005, pin]], sides=8),
        *pegs(nut, zn - 0.012 * s),
    ]


def scroll(y, z, s):
    """the volute over the pegbox: one and a half turns, drawing in"""
    turn = [[0, y + 0.014 * s + r * math.sin(a), z - 0.012 * s + r * math.cos(a)] for a, r in ((math.radians(-60 + 60 * i), (0.034 - 0.0033 * i) * s) for i in range(9))]
    return [sweep("scroll", "body", turn, section=[0.034 * s, 0.014 * s], up=[1, 0, 0], seg=2), rod("eye", "body", 0.009 * s, [-0.028 * s, y + 0.016 * s, z - 0.012 * s], [0.028 * s, y + 0.016 * s, z - 0.012 * s], 8)]


# ---- THE CELLO: the Cremona pattern settled about 1710 -- a 0.755 m body, 0.69 m strings, 1.22 m over the scroll -- on
# the endpin players have used since the 1840s; its bow across the strings where it plays
CELLO = [[(0, 0), (0.004, 0.07), (0.028, 0.15), (0.085, 0.205), (0.155, 0.219), (0.225, 0.205), (0.27, 0.183), (0.282, 0.188)],
         [(0.288, 0.184), (0.31, 0.146), (0.355, 0.119), (0.41, 0.119), (0.455, 0.138), (0.478, 0.166)],
         [(0.484, 0.169), (0.5, 0.162), (0.55, 0.17), (0.61, 0.17), (0.67, 0.15), (0.72, 0.105), (0.748, 0.05), (0.755, 0)]]


def cello():
    pin = 0.3
    def pegs(y, z):
        return [sweep("pegbox", "body", [[0, y - 0.005, z], [0, y + 0.08, z - 0.012], [0, y + 0.16, z - 0.03]], section=[0.04, 0.034], up=[0, 0, 1], radii=[0.04, 0.036, 0.03]),
                *scroll(y + 0.17, z - 0.03, 1.25),
                *[lathe(f"peg{i}", "fittings", [[0.006, 0], [0.0055, 0.045], [0.007, 0.05], [0.014, 0.062], [0.015, 0.075], [0.006, 0.084], [0, 0.085]], [sx * -0.022, y + 0.03 + 0.034 * i, z - 0.005 - 0.006 * i, 0, 0, -90 * sx], sides=8) for i, sx in enumerate((1, -1, 1, -1))]]
    y, z = pin + 0.45, 0.06 + 0.078
    return item("Cello", MUSIC, "THE CELLO on its endpin, 1.5 m to the scroll: the Cremona pattern of about 1710 -- the long body with its four corners and f-holes, deep ribs, the strings over a high bridge, the fingerboard standing clear of the belly, a pegbox with four side pegs under the scroll -- and its bow laid across the strings where it plays (`bow`). The player sits behind it, the body between the knees",
        {"bow": 1},
        {"body": {"pick": ["cherry", "mahogany", "walnut"]}, "top": "cherry", "fittings": "ebony", "bridgeWood": "birch", "string": "steel", "steel": "steel", "dark": "mouth-dark", "hair": "hair-white", "stick": "mahogany"}, [
            *bowed(CELLO, 0.12, pin, 0.33, 0.085, 0.69, 0.58, (0.032, 0.062), 0.012, pegs),
            sweep("stick", "stick", [[-0.14, y + 0.01, z + 0.034], [0.2, y - 0.006, z + 0.024], [0.55, y - 0.03, z + 0.034]], r=0.0045, sides=6, when="bow"),
            box("hair", "hair", [0.68, 0.011, 0.0015], [0.205, y - 0.01, z + 0.0115, 0, 0, -3.3], when="bow"),
            box("frog", "fittings", [0.05, 0.014, 0.024], [0.52, y - 0.0285, z + 0.0225, 0, 0, -3.3], when="bow"),
            box("tip", "fittings", [0.012, 0.01, 0.026], [-0.135, y + 0.0095, z + 0.022, 0, 0, -3.3], when="bow"),
        ], hold={"grip": [0, 1.15, 0.07], "axis": [0, 1, 0], "face": [0, 0, 1], "carry": UP, "follow": 0, "rest": "ground"}, era="1700-2030", region="everywhere")


# ---- THE DOUBLE BASS: a three-quarter bass, 1.05 m strings, in the viol's form most keep -- shoulders sloping into the
# neck, a flat back -- with geared machine heads for its pegs
BASS = [[(0, 0), (0.006, 0.1), (0.045, 0.23), (0.13, 0.31), (0.235, 0.332), (0.34, 0.31), (0.4, 0.278), (0.415, 0.284)],
        [(0.423, 0.278), (0.46, 0.225), (0.53, 0.187), (0.61, 0.185), (0.67, 0.21), (0.7, 0.243)],
        [(0.708, 0.247), (0.73, 0.238), (0.79, 0.248), (0.86, 0.24), (0.94, 0.195), (1.01, 0.13), (1.07, 0.075), (1.12, 0.04)]]


def double_bass():
    def pegs(y, z):
        ys = [y + 0.045 + 0.045 * i for i in range(4)]
        return [sweep("pegbox", "body", [[0, y - 0.005, z], [0, y + 0.12, z - 0.02], [0, y + 0.24, z - 0.05]], section=[0.058, 0.05], up=[0, 0, 1], radii=[0.058, 0.054, 0.046]),
                *scroll(y + 0.25, z - 0.05, 1.7),
                box("machinePlates", "brass", [0.003, 0.18, 0.034], [0.029, y + 0.112, z - 0.018, 0, -9, 0], mirror="x"),
                *[rod(f"gear{i}", "brass", 0.017, [sx * 0.03, yy, z - 0.012 - 0.008 * i], [sx * 0.037, yy, z - 0.012 - 0.008 * i], 12) for i, (sx, yy) in enumerate(zip((1, -1, 1, -1), ys))],
                *[rod(f"worm{i}", "steel", 0.005, [sx * 0.042, yy, z - 0.02 - 0.008 * i], [sx * 0.042, yy, z - 0.066 - 0.008 * i], 6) for i, (sx, yy) in enumerate(zip((1, -1, 1, -1), ys))],
                *[rod(f"key{i}", "brass", 0.017, [sx * 0.039, yy, z - 0.072 - 0.008 * i], [sx * 0.045, yy, z - 0.072 - 0.008 * i], 10) for i, (sx, yy) in enumerate(zip((1, -1, 1, -1), ys))]]
    return item("Double bass", MUSIC, "THE DOUBLE BASS, 1.9 m on its endpin: the deep voice of the orchestra and the plucked pulse of the dance band -- a three-quarter bass in the viol's form, its shoulders sloping into the neck, flat-backed, the strings 1.05 m over a tall bridge, geared machine heads at the scroll. The player stands or leans on a high stool behind it",
        {}, {"body": {"pick": ["walnut", "mahogany", "cherry"]}, "top": {"pick": ["cherry", "mahogany"]}, "fittings": "ebony", "bridgeWood": "birch", "string": "steel", "steel": "steel", "brass": "brass", "dark": "mouth-dark"},
        bowed(BASS, 0.2, 0.16, 0.45, 0.15, 1.05, 0.84, (0.044, 0.09), 0.016, pegs),
        hold={"grip": [0, 1.3, 0.11], "axis": [0, 1, 0], "face": [0, 0, 1], "carry": UP, "follow": 0, "rest": "ground"}, era="1650-2030", region="everywhere")


# ==== BRASS ========================================================================================================
# ---- THE TROMBONE: a tenor, 1.1 m with its slide in; the mouthpiece at the origin and the player behind it at -x, the
# slide out ahead under the lips, the bell section set square to it over the left shoulder (-z)
def trombone():
    Z = -0.125
    lo = -0.088
    bow = [[0.69, 0, 0], *arcs([0.71, lo / 2, 0], -lo / 2, 90, -90, 6), [0.69, lo, 0]]
    # (the bell section: the gooseneck back from the slide, the tuning slide's bow behind the shoulder, forward to the bell)
    crook = [[0.03, lo, 0], [-0.24, lo, 0], *arcs([-0.26, lo, Z / 2], -Z / 2, 0, -180, 8, "zx"), [-0.24, lo, Z], [-0.04, lo, Z]]
    return item("Trombone", MUSIC, "THE TENOR TROMBONE, its bell toward +x: two long parallel tubes with the slide running on them -- drawn out by `open`, seven places down it for the seven positions -- the hand brace the right hand moves and the left hand's brace on the cork barrels; the bell section set square to the slide, its tuning bow behind the left shoulder, a 20 cm bell. The slide has been so since the sackbut of about 1450, the wide bell since about 1800",
        {"open": 0},
        {"brass": {"pick": ["brass", "brass", "gilt"]}, "nickel": "silver"}, [
            mouthpiece("mouthpiece", "nickel", [0.03, 0, 0, 0, 0, 90], 1.35),
            rod("barrels", "brass", 0.0105, [0.02, 0, 0], [0.085, 0, 0], 10, at=[[0, 0, 0], [0, lo, 0]]),
            rod("inner", "nickel", 0.0066, [0.08, 0, 0], [0.66, 0, 0], 8, at=[[0, 0, 0], [0, lo, 0]]),
            rod("stay", "nickel", 0.0045, [0.06, 0, 0], [0.06, lo, 0], 6),
            slide("slide", [0.55, 0, 0], [
                rod("outer", "brass", 0.0078, [0.1, 0, 0], [0.69, 0, 0], 10, at=[[0, 0, 0], [0, lo, 0]]),
                rod("collars", "nickel", 0.0095, [0.098, 0, 0], [0.125, 0, 0], 10, at=[[0, 0, 0], [0, lo, 0]]),
                rod("handBrace", "nickel", 0.005, [0.112, 0, 0], [0.112, lo, 0], 6),
                sweep("slideBow", "brass", bow, r=0.0078, seg=2, sides=10),
                rod("bowStay", "nickel", 0.0035, [0.68, 0, 0], [0.68, lo, 0], 6),
                rod("bumper", "nickel", 0.006, [0.752, lo / 2, 0], [0.768, lo / 2, 0], 8),
                sweep("waterKey", "nickel", [[0.7, lo - 0.012, 0], [0.665, lo - 0.017, 0], [0.635, lo - 0.013, 0]], r=0.0022, sides=5),
            ]),
            rod("receiver", "nickel", 0.0125, [0.03, lo, 0], [-0.03, lo, 0], 10),
            horn("crook", "brass", crook, 0.0074, 0.0125, 26, sides=10),
            rod("ferrules", "nickel", 0.0125, [-0.2, lo, 0], [-0.23, lo, 0], 10, at=[[0, 0, 0], [0, 0, Z]]),
            rod("bellStays", "nickel", 0.004, [0, lo, 0], [0, lo, Z], 6, at=[[-0.02, 0, 0], [-0.17, 0, 0]]),
            bell("bell", "brass", [[0.0122, 0], [0.0145, 0.1], [0.0185, 0.2], [0.026, 0.28], [0.038, 0.335], [0.056, 0.37], [0.079, 0.39], [0.101, 0.4]], [-0.045, lo, Z, 0, 0, -90], sides=28),
        ], hold={"grip": [0.06, lo / 2, 0], "axis": [0, 1, 0], "face": [1, 0, 0], "carry": UP, "follow": 0, "rest": "body"}, era="1450-2030", region="everywhere")


# ---- THE TUBA: a four-valved upright bass tuba as the bands carry it, 1 m high on its bottom bow: the bore widening
# all the way from the valves, down, up and round, to the bell straight up
def tuba():
    path = [[0.03, 0.34, 0.075], [0.03, 0.27, 0.07], [0.03, 0.235, 0.045], [0.03, 0.245, 0.015], [0.03, 0.3, 0], [0.03, 0.45, 0], [0.03, 0.62, 0],
            *arcs([0.0815, 0.64, 0], 0.0515, 180, 0, 6), [0.133, 0.6, 0], [0.134, 0.4, 0], [0.134, 0.2, 0], *arcs([0.012, 0.1735, 0], 0.122, 0, -180, 10), [-0.11, 0.2, 0], [-0.11, 0.36, 0], [-0.11, 0.52, 0]]
    vx = [-0.055, -0.018, 0.019, 0.056]
    vz = 0.1
    return item("Tuba", MUSIC, "THE TUBA, a bass of 1835 and after, its bell up, 1 m high on its bottom bow: the bore widening all the way from the valves round three branches to a 42 cm bell; four piston valves upright at the front with their slides hanging under them, the leadpipe coming round to the player behind. Held on the lap or slung from a strap in the marching band",
        {}, {"brass": {"pick": ["brass", "brass", "silver"]}, "nickel": "silver", "pearl": "pearl"}, [
            horn("branches", "brass", path, 0.013, 0.066, 30, 1.15, sides=14),
            bell("bell", "brass", [[0.0655, 0], [0.074, 0.1], [0.086, 0.2], [0.104, 0.3], [0.13, 0.38], [0.166, 0.44], [0.21, 0.475]], [-0.11, 0.51, 0], t=0.003, sides=32),
            lathe("garland", "nickel", [[0.0705, 0], [0.0715, 0.012], [0.0705, 0.024]], [-0.11, 0.51, 0], sides=18, caps=False),
            lathe("valves", "brass", [[0, 0], [0.018, 0], [0.018, 0.01], [0.0155, 0.01], [0.0155, 0.19], [0.018, 0.19], [0.018, 0.204], [0.006, 0.21], [0, 0.21]], [[x, 0.33, vz] for x in vx], sides=12),
            rod("stems", "nickel", 0.0035, [0, 0.53, vz], [0, 0.565, vz], 6, at=[[x, 0, 0] for x in vx]),
            lathe("buttons", "pearl", [[0.011, 0], [0.011, 0.006], [0, 0.007]], [[x, 0.565, vz] for x in vx], sides=10),
            *[sweep(f"valveSlide{i}", "brass", loop(x, 0.36, y, vz + 0.02, w), r=0.0078, sides=8) for i, (x, y, w) in enumerate(zip(vx, (0.2, 0.25, 0.14, 0.17), (0.026, 0.024, 0.027, 0.027)))],
            rod("valveLinks", "brass", 0.0085, [vx[0], 0, vz], [vx[3], 0, vz], 8, at=[[0, 0.44, 0], [0, 0.39, 0]]),
            sweep("toBranches", "brass", [[0.056, 0.39, vz], [0.05, 0.37, vz - 0.014], [0.034, 0.352, 0.077], [0.03, 0.33, 0.075]], r=0.0125, sides=8),
            sweep("leadpipe", "brass", [[-0.055, 0.47, vz], [-0.03, 0.49, vz + 0.022], [0.06, 0.52, vz + 0.02], [0.16, 0.58, 0.07], [0.2, 0.64, -0.01], [0.17, 0.69, -0.09], [0.1, 0.705, -0.14]], radii=[0.009, 0.0085, 0.008, 0.0075, 0.007, 0.0068, 0.0065], sides=8),
            mouthpiece("mouthpiece", "nickel", toward([0.115, 0.703, -0.13], [-0.7, 0.1, -0.55]), 1.5),
            rod("stays", "nickel", 0.005, [-0.05, 0.56, 0], [0.01, 0.56, 0], 6, at=[[0, 0, 0], [0, -0.22, 0]]),
            rod("stays2", "nickel", 0.005, [0.05, 0.42, 0], [0.1, 0.42, 0], 6),
            rod("valveStays", "nickel", 0.005, [-0.055, 0.5, vz], [-0.085, 0.5, 0.05], 6),
            sweep("leadStay", "nickel", [[0.15, 0.575, 0.072], [0.148, 0.57, 0.03]], r=0.004, sides=5),
        ], hold={"grip": [0.02, 0.45, 0.12], "axis": [0, 1, 0], "face": [0, 0, 1], "carry": UP, "follow": 0, "rest": "body"}, era="1835-2030", region="everywhere")


# ---- THE FRENCH HORN: a double horn -- the tube wound in a hoop round its rotary valves, the throat leaving the hoop's
# foot into the wide bell, which opens toward +x (behind the player's right hip, the hand in it)
def french_horn():
    coil = []
    for i in range(41):
        t = i / 40; a = math.radians(-90 - 430 * (1 - t)); r = 0.108 + 0.027 * t
        coil.append([r * math.cos(a), r * math.sin(a), -0.022 * (1 - t)])
    return item("French horn", MUSIC, "THE FRENCH HORN, a double horn of about 1900: four metres of tube wound in a hoop a foot across round four rotary valves, their slides filling the hoop, flat levers for the left hand; the throat leaves the hoop's foot and opens suddenly into a 31 cm bell, which the player turns behind them and stops with the right hand",
        {}, {"brass": {"pick": ["brass", "brass", "silver", "copper-bright"]}, "nickel": "silver"}, [
            horn("hoop", "brass", [[-0.062, 0, -0.004], [-0.08, -0.012, -0.015]] + coil + [[0.02, -0.1355, 0], [0.05, -0.137, 0]], 0.0062, 0.0235, 36, 1.6, sides=10),
            bell("bell", "brass", [[0.0228, 0], [0.03, 0.05], [0.041, 0.095], [0.06, 0.135], [0.088, 0.165], [0.12, 0.185], [0.153, 0.197]], [0.045, -0.137, 0, 0, 0, -94], t=0.002, sides=32),
            sweep("leadpipe", "brass", [[-0.2, 0.19, 0.022], [-0.12, 0.178, 0.022], [-0.03, 0.16, 0.022], [0.06, 0.142, 0.02], [0.125, 0.09, 0.02], [0.147, 0.02, 0.022], [0.12, -0.045, 0.026], [0.07, -0.045, 0.026], [0.056, -0.012, 0.022]], r=0.006, sides=8),
            mouthpiece("mouthpiece", "nickel", toward([-0.185, 0.188, 0.022], [-1, 0.16, 0]), 0.95),
            lathe("rotors", "brass", [[0, 0], [0.0175, 0], [0.0175, 0.034], [0.019, 0.034], [0.019, 0.038], [0.012, 0.041], [0, 0.041]], [[x, 0, -0.006, 0, 90, 0] for x in (-0.054, -0.018, 0.018, 0.054)], sides=14),
            rod("links", "brass", 0.0065, [-0.055, 0, 0.012], [0.055, 0, 0.012], 8),
            *[sweep(f"upSlide{i}", "brass", [[x - 0.008, 0.012, 0.018], [x - 0.008, y, 0.018], *arcs([x, y, 0.018], 0.008, 180, 0, 4)[1:-1], [x + 0.008, y, 0.018], [x + 0.008, 0.012, 0.018]], r=0.0052, sides=7) for i, (x, y) in enumerate(((-0.054, 0.055), (-0.018, 0.082), (0.018, 0.064)))],
            *[sweep(f"downSlide{i}", "brass", loop(x, -0.012, y, 0.006, 0.016), r=0.0052, sides=7) for i, (x, y) in enumerate(((-0.036, -0.082), (0.0, -0.092), (0.036, -0.075)))],
            rod("ferrules", "nickel", 0.0066, [0, 0.03, 0.018], [0, 0.04, 0.018], 8, at=[[x + s * 0.008, 0, 0] for x in (-0.054, -0.018, 0.018) for s in (-1, 1)]),
            # the three levers on their axle, each a flat paddle before the hoop's left side, its rod to its rotor
            rod("axle", "nickel", 0.004, [-0.1, -0.03, 0.042], [-0.1, 0.045, 0.042], 7),
            *[sweep(f"lever{i}", "nickel", [[-0.155, 0.03 - 0.022 * i, 0.055], [-0.13, 0.031 - 0.022 * i, 0.05], [-0.1, 0.034 - 0.022 * i, 0.044]], section=[0.016, 0.0025], up=[0, 0, 1]) for i in range(3)],
            *[rod(f"leverRod{i}", "nickel", 0.0022, [-0.1, 0.034 - 0.022 * i, 0.044], [x, 0.012, 0.037], 5) for i, x in enumerate((-0.054, -0.018, 0.018))],
            rod("axleFoot", "nickel", 0.003, [-0.1, 0.0, 0.042], [-0.118, 0.0, -0.005], 5),
            rod("stays", "nickel", 0.0035, [0, 0, 0], [0, 0.03, 0], 5, at=[0.0, 0.13, 0.016]),
            sweep("pinkyHook", "nickel", [[-0.135, -0.035, 0.008], [-0.15, -0.045, 0.02], [-0.158, -0.06, 0.02]], r=0.003, sides=5),
        ], hold={"grip": [-0.125, 0.0, 0.03], "axis": [0, 1, 0], "face": [-1, 0, 0], "carry": {"axis": [0.2, 1, 0], "face": [1, 0, 0]}, "follow": 0, "rest": "body"}, era="1830-2030", region="everywhere")


# ==== REED =========================================================================================================
# ---- THE CLARINET, held as the recorder is: a Boehm B flat, 0.66 m; the keys on +z, the thumb behind
def clarinet():
    wood = [[0, 0], [0.021, 0], [0.0295, 0.0], [0.0295, 0.006], [0.0215, 0.035], [0.0165, 0.07], [0.0155, 0.1], [0.0138, 0.112], [0.0134, 0.345], [0.0148, 0.35], [0.0148, 0.372], [0.0134, 0.377],
            [0.0134, 0.55], [0.0152, 0.557], [0.0165, 0.58], [0.0152, 0.608], [0.0132, 0.615], [0.0128, 0.64], [0, 0.64]]
    hole = lambda y: [0, y, 0.0128, 0, 90, 0]
    return item("Clarinet", MUSIC, "THE CLARINET, a B flat of Boehm's pattern (1843), 0.67 m: five joints of blackwood -- the beak with its reed, the barrel, two joints of cylindrical bore, the small bell -- bound with silver rings; six finger rings on their rods, the throat keys, the little fingers' clusters, the pads standing over their holes",
        {}, {"wood": {"pick": ["ebony", "ebony", "mahogany"]}, "silver": "silver", "dark": "mouth-dark", "reed": "cane"}, [
            lathe("body", "wood", wood, sides=14),
            lathe("bore", "dark", [[0.022, -0.0004], [0, -0.0004]], sides=14),
            # the beak: round below, cut away to the lips behind (-z), the reed on it under its ligature
            loft("beak", "wood", [[0.638, 0.0112, -0.0112, 0.0112], [0.675, 0.0108, -0.0112, 0.0085], [0.705, 0.0085, -0.0112, -0.002], [0.716, 0.0075, -0.0112, -0.0085]], 0.009, at=[0, 0, 0, *euler([0, 1, 0], [0, 0, 1], [1, 0, 0])]),
            box("reed", "reed", [0.012, 0.066, 0.0016], [0, 0.682, -0.0118]),
            lathe("ligature", "silver", [[0.0132, 0], [0.0138, 0.002], [0.0138, 0.02], [0.0132, 0.022]], [0, 0.646, 0], sides=14, caps=False),
            lathe("joints", "silver", [[0.0146, 0], [0.0162, 0.0015], [0.0162, 0.0045], [0.0146, 0.006]], [[0, y, 0] for y in (0.1, 0.347, 0.368, 0.55, 0.608)], sides=14, caps=False),
            lathe("bellRing", "silver", [[0.0292, 0], [0.0306, 0.002], [0.0295, 0.006]], sides=18, caps=False),
            lathe("fingerRings", "silver", [[0.0058, 0], [0.0078, 0.001], [0.0078, 0.003], [0.0058, 0.0036], [0.0058, 0]], [hole(y) for y in (0.505, 0.472, 0.437, 0.318, 0.285, 0.25)], sides=10, caps=False),
            rod("holes", "dark", 0.0045, [0, 0, 0.0125], [0, 0, 0.0142], 8, at=[[0, y, 0] for y in (0.505, 0.472, 0.437, 0.318, 0.285, 0.25)]),
            lathe("pads", "silver", [[0.0088, 0], [0.0088, 0.0025], [0.003, 0.004], [0, 0.004]], [hole(y) for y in (0.205, 0.165, 0.131)] + [[s * 0.0125, y, 0.0045, s * 70, 90, 0] for s, y in ((1, 0.226), (-1, 0.185), (1, 0.405), (-1, 0.455), (1, 0.53))], sides=10),
            rod("rodUpper", "silver", 0.0018, [0.0115, 0.39, 0.0098], [0.0115, 0.54, 0.0098], 5),
            rod("rodLower", "silver", 0.0018, [0.0115, 0.12, 0.0098], [0.0115, 0.335, 0.0098], 5),
            rod("rodLeft", "silver", 0.0018, [-0.0115, 0.135, 0.0098], [-0.0115, 0.33, 0.0098], 5),
            sphere("posts", "silver", 0.0029, [[s * 0.0112, y, 0.0092] for s, y in ((1, 0.39), (1, 0.54), (1, 0.12), (1, 0.228), (1, 0.335), (-1, 0.135), (-1, 0.33))], sides=6),
            # the throat keys at the top, the little fingers' spatulas: four on the right of the lower joint, two on the left
            box("throat", "silver", [0.0065, 0.028, 0.0018], [[0.004, 0.532, 0.0155], [-0.005, 0.526, 0.0155]]),
            box("spatulas", "silver", [0.0062, 0.018, 0.0018], [[0.0135, 0.224, 0.0125, 30, 0, 0], [0.0172, 0.215, 0.0075, 45, 0, 0], [0.0135, 0.2, 0.0125, 30, 0, 0], [0.0172, 0.193, 0.0075, 45, 0, 0], [-0.0145, 0.232, 0.0115, -35, 0, 0], [-0.0145, 0.21, 0.0115, -35, 0, 0]]),
            sweep("registerKey", "silver", [[-0.002, 0.478, -0.0155], [0, 0.505, -0.0172], [0, 0.535, -0.015]], section=[0.006, 0.0018], up=[0, 0, 1]),
            sweep("thumbRest", "silver", [[0, 0.3, -0.0132], [0, 0.285, -0.015], [0, 0.283, -0.026]], section=[0.012, 0.002], up=[0, 0, 1]),
        ], hold={"grip": [0, 0.28, 0], "axis": [0, 1, 0], "face": [0, 0, 1], "carry": {"axis": [-0.5, 1, 0], "face": [1, 0.5, 0]}, "follow": 0, "rest": "body"}, era="1843-2030", region="everywhere")


# ---- THE SAXOPHONE: an alto, 0.7 m: the crook back to the player at -x, the body widening down to the bow, the bell
# turned up ahead toward +x; the key cups on the right (+z), the stacks' pearls in front
def saxophone():
    r = lambda y: 0.0125 + (0.60 - y) * 0.0315   # (the body's cone, top at .60 to the bow)
    body = [[0, 0.6, 0], [0, 0.45, 0], [0, 0.3, 0], [0, 0.15, 0], [0, 0.09, 0], *arcs([0.0475, 0.085, 0], 0.0475, 180, 340, 7), [0.099, 0.13, 0], [0.104, 0.17, 0]]
    cup = [[0.0, 0], [1, 0], [1, 0.0035], [0.35, 0.006], [0, 0.006]]
    cups = lambda id_, R, ats: lathe(id_, "brass", [[q * R, h] for q, h in cup], ats, sides=14)
    stack = [0.5, 0.465, 0.428, 0.39, 0.318, 0.28, 0.238, 0.192]
    return item("Saxophone", MUSIC, "THE ALTO SAXOPHONE, Adolphe Sax's of 1846 as the bands and jazz took it up: a brass cone 0.7 m high, the crook bent back to the beak, the bow at its foot, the bell turned up ahead (+x); the padded cups standing over their holes down the front and side, pearl touches, the long rods on their posts, the wire guards over the bell's low notes",
        {}, {"brass": {"pick": ["brass", "gilt", "brass", "silver"]}, "pearl": "pearl", "black": "ebony", "cork": "pine", "reed": "cane"}, [
            horn("body", "brass", body, 0.0125, 0.0335, 26, 0.95, sides=14),
            bell("bell", "brass", [[0.033, 0], [0.0365, 0.06], [0.0405, 0.11], [0.048, 0.15], [0.058, 0.172], [0.0625, 0.178]], toward([0.1035, 0.165, 0], [0.13, 1, 0]), sides=24),
            band("bowRings", "brass", 0.0285, 0.01, 0.0022, [0, 0.1, 0], sides=14),
            lathe("bellRing", "brass", [[0.0325, 0], [0.0355, 0.003], [0.0355, 0.009], [0.0335, 0.012]], toward([0.1035, 0.165, 0], [0.13, 1, 0]), sides=18, caps=False),
            # the crook, its cork and the beak
            lathe("collar", "brass", [[0.0125, 0], [0.0155, 0.002], [0.0155, 0.018], [0.0125, 0.02]], [0, 0.59, 0], sides=12),
            sweep("crook", "brass", [[0, 0.605, 0], [0, 0.64, 0], [-0.012, 0.672, 0], [-0.045, 0.69, 0], [-0.09, 0.686, 0], [-0.13, 0.672, 0]], radii=[0.0118, 0.011, 0.0102, 0.0094, 0.0086, 0.0078], sides=10),
            rod("cork", "cork", 0.0084, [-0.118, 0.6765, 0], [-0.143, 0.6675, 0], 10),
            lathe("beak", "black", [[0.0095, 0], [0.0118, 0.004], [0.0122, 0.04], [0.0095, 0.06], [0.006, 0.08], [0, 0.081]], toward([-0.132, 0.6715, 0], [-1, -0.36, 0]), sides=12, smooth=True),
            lathe("ligature", "brass", [[0.0122, 0], [0.0131, 0.002], [0.0131, 0.02], [0.0122, 0.022]], toward([-0.15, 0.665, 0], [-1, -0.36, 0]), sides=12, caps=False),
            # the two stacks: cups down the front (+x, turned a little to the right), their rod alongside, the pearls over them
            *[cups(f"cup{i}", 0.0095 + 0.0012 * i, toward([(r(y) + 0.002) * math.cos(0.5), y, (r(y) + 0.002) * math.sin(0.5)], [math.cos(0.5), 0, math.sin(0.5)])) for i, y in enumerate(stack)],
            lathe("pearls", "pearl", [[0.0072, 0], [0.0072, 0.003], [0, 0.0045]], [toward([(r(y) + 0.008) * math.cos(0.5), y, (r(y) + 0.008) * math.sin(0.5)], [math.cos(0.5), 0, math.sin(0.5)]) for y in (0.5, 0.465, 0.428, 0.318, 0.28, 0.238)], sides=10),
            *[rod(f"stackRod{i}", "brass", 0.0026, [(r(a) + 0.007) * math.cos(1.25), a, (r(a) + 0.007) * math.sin(1.25)], [(r(b) + 0.007) * math.cos(1.25), b, (r(b) + 0.007) * math.sin(1.25)], 6) for i, (a, b) in enumerate(((0.52, 0.375), (0.335, 0.175)))],
            *[rod(f"sideRod{i}", "brass", 0.0022, [r(a) * math.cos(t) + 0.006 * math.cos(t), a, (r(a) + 0.006) * math.sin(t)], [(r(b) + 0.006) * math.cos(t), b, (r(b) + 0.006) * math.sin(t)], 6) for i, (a, b, t) in enumerate(((0.57, 0.24, 1.75), (0.55, 0.27, 2.05), (0.42, 0.12, -0.9)))],
            sphere("posts", "brass", 0.0045, [[(r(y) + 0.003) * math.cos(t), y, (r(y) + 0.003) * math.sin(t)] for y, t in ((0.52, 1.25), (0.375, 1.25), (0.335, 1.25), (0.175, 1.25), (0.565, 1.75), (0.4, 1.75), (0.245, 1.75), (0.545, 2.05), (0.275, 2.05), (0.415, -0.9), (0.27, -0.9), (0.125, -0.9))], sides=6),
            # the palm and side keys' small cups, the low notes' big ones on the bow and the bell under their guards
            cups("sideCups", 0.0085, [toward([(r(y) + 0.002) * math.cos(t), y, (r(y) + 0.002) * math.sin(t)], [math.cos(t), 0, math.sin(t)]) for y, t in ((0.55, -0.6), (0.525, -1.1), (0.56, 1.4), (0.35, 2.2))]),
            cups("lowCup", 0.0185, [toward([0.0475, 0.066, 0.031], [0, 0.0, 1]), toward([0.106, 0.215, 0.037], [0.1, 0.0, 1]), toward([0.11, 0.262, 0.0385], [0.1, -0.1, 1])]),
            *[sweep(f"guard{i}", "brass", [[x - 0.024, y, z - 0.012], [x - 0.017, y, z + 0.014], [x + 0.017, y, z + 0.014], [x + 0.024, y, z - 0.012]], r=0.0022, sides=5) for i, (x, y, z) in enumerate(((0.0475, 0.066, 0.034), (0.106, 0.215, 0.041), (0.11, 0.262, 0.043)))],
            box("pinkyTable", "brass", [0.003, 0.03, 0.03], [r(0.365) * -0.2, 0.365, -r(0.365) - 0.006, 75, 0, 0]),
            rod("bellStay", "brass", 0.0032, [0.02, 0.245, 0], [0.078, 0.245, 0], 6),
            sweep("strapRing", "brass", [[-0.02, 0.37, 0], [-0.03, 0.375, 0], [-0.034, 0.365, 0], [-0.03, 0.355, 0], [-0.02, 0.36, 0]], r=0.0018, sides=5),
        ], hold={"grip": [0.0, 0.34, 0.03], "axis": [0, 1, 0], "face": [1, 0, 0], "carry": {"axis": [-0.15, 1, 0], "face": [1, 0.15, 0]}, "follow": 0, "rest": "body"}, era="1846-2030", region="everywhere")


# ---- THE BAGPIPES, the player facing +x: the bag under the left arm (-z), the chanter hanging before the chest, the
# blowpipe up to the mouth, the drones back over the left shoulder
def drone(L, r=0.0105):
    """a drone's turned profile, L from its stock: the tuning joint, the projecting mount, the flared ring cap"""
    return [[r * 1.15, 0], [r * 1.45, 0.01], [r * 1.45, 0.05], [r * 0.95, 0.058], [r * 0.95, L * 0.42], [r * 1.5, L * 0.44], [r * 1.5, L * 0.52], [r, L * 0.54], [r, L - 0.085], [r * 1.35, L - 0.07], [r * 2.1, L - 0.04], [r * 2.1, L - 0.012], [r * 1.5, L], [r * 0.5, L], [0, L - 0.004]]


def bagpipes():
    lean = lambda x, z: [x, 1, z]
    stocks = [("bass", [0.07, 0.085, -0.135], lean(-0.46, 0.0), 0.78), ("tenorA", [0.0, 0.09, -0.15], lean(-0.62, -0.2), 0.42), ("tenorB", [-0.07, 0.085, -0.165], lean(-0.78, -0.42), 0.42)]
    at = lambda p, d, s: [p[i] + d[i] / math.sqrt(sum(c * c for c in d)) * s for i in range(3)]
    parts = [
        sweep("bag", "bag", [[-0.3, -0.06, -0.19], [-0.22, -0.02, -0.18], [-0.1, 0.005, -0.165], [0.03, 0.005, -0.15], [0.14, -0.01, -0.11], [0.21, -0.03, -0.05], [0.25, -0.06, 0]], radii=[0.03, 0.085, 0.115, 0.115, 0.08, 0.042, 0.026], sides=14, seg=3),
        sweep("fringe", "cord", [[-0.24, 0.07, -0.175], [-0.1, 0.122, -0.16], [0.03, 0.121, -0.148], [0.15, 0.062, -0.1], [0.23, -0.018, -0.03]], r=0.006, sides=5),
        # the chanter: its stock in the bag's neck, seven holes, the broad sole
        lathe("chanterStock", "wood", [[0.014, 0], [0.018, 0.006], [0.0175, 0.07], [0.021, 0.074], [0.021, 0.082], [0.012, 0.084]], toward([0.245, -0.045, 0], [0.12, -1, 0]), sides=12),
        lathe("chanter", "wood", [[0.012, 0], [0.008, 0.02], [0.0095, 0.22], [0.0125, 0.31], [0.0125, 0.335], [0.026, 0.34], [0.026, 0.348], [0.006, 0.35]], toward([0.255, -0.127, 0], [0.12, -1, 0]), sides=12),
        rod("holes", "dark", 0.0032, [0, 0, 0], [0.0012, 0, 0], 7, at=[[0.2655 + 0.12 * s + 0.0006 * k, -0.127 - s, 0, 0, 0, 7] for k, s in enumerate((0.075, 0.1, 0.125, 0.15, 0.18, 0.205, 0.23))]),
        lathe("blowStock", "wood", [[0.015, 0], [0.018, 0.006], [0.017, 0.06], [0.0205, 0.064], [0.0205, 0.072], [0.01, 0.074]], toward([0.15, 0.045, -0.095], [0.3, 1, 0.28]), sides=12),
        lathe("blowpipe", "wood", [[0.0105, 0], [0.0095, 0.02], [0.009, 0.15], [0.014, 0.16], [0.014, 0.175], [0.006, 0.185], [0.005, 0.25], [0.007, 0.255], [0, 0.256]], toward(at([0.15, 0.045, -0.095], [0.3, 1, 0.28], 0.072), [0.3, 1, 0.28]), sides=10),
    ]
    for n, p, d, L in stocks:
        q = at(p, d, 0.07); f = lambda s: at(q, d, s)
        parts += [lathe(f"{n}Stock", "wood", [[0.014, 0], [0.017, 0.006], [0.016, 0.06], [0.0205, 0.064], [0.0205, 0.072], [0.01, 0.074]], toward(p, d), sides=12),
                  lathe(n, "wood", drone(L), toward(q, d), sides=12),
                  lathe(f"{n}Mounts", "ivory", [[0.0105, -0.007], [0.0195, -0.004], [0.0195, 0.004], [0.0105, 0.007]], [toward(f(s), d) for s in (0.056, L * 0.53, L - 0.078)], sides=12),
                  lathe(f"{n}Cap", "ivory", [[0.0165, 0], [0.0165, 0.003], [0.005, 0.0045], [0.005, 0.001]], toward(f(L - 0.001), d), sides=12)]
    tie = [at(at(p, d, 0.07), d, 0.3) for _, p, d, _ in stocks]
    parts += [sweep(f"cord{i}", "cord", [a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.045, (a[2] + b[2]) / 2], b], r=0.004, sides=5) for i, (a, b) in enumerate(zip(tie, tie[1:]))]
    parts += [lathe("tassels", "cord", [[0.003, 0], [0.008, -0.012], [0.006, -0.018], [0.011, -0.07], [0, -0.07]], [[tie[2][0], tie[2][1], tie[2][2] - 0.012], [tie[2][0] - 0.012, tie[2][1] - 0.02, tie[2][2] + 0.008]], sides=7)]
    return item("Bagpipes", MUSIC, "THE GREAT HIGHLAND BAGPIPES, the player facing +x: the bag in its tartan cover under the left arm, filled through the blowpipe and pressed to keep the sound unbroken; the chanter with its broad sole hanging before the chest for both hands; three drones back over the shoulder, one bass and two tenors, blackwood with ivory mounts, corded together. Bagpipes drone from Galicia to India; this third drone is of the 18th century",
        {}, {"bag": {"pick": [{"pattern": "fabrics/tartan", "palette": "tartan-green"}, {"pattern": "fabrics/tartan", "palette": "tartan-red"}, "velvet-green"]}, "cord": {"pick": ["cord-red", "cord-green"]}, "wood": "ebony", "ivory": {"pick": ["ivory", "silver"]}, "dark": "mouth-dark"},
        parts, hold={"grip": [0.285, -0.25, 0], "axis": [0, 1, 0], "face": [1, 0, 0], "carry": UP, "follow": 0, "rest": "body"}, era="1700-2030", region="Europe")


# ---- THE ACCORDION (`style`), its front to +z: a PIANO accordion (1850s on: 41 keys, 120 basses) or a BUTTON one (the
# melodeon, the garmon: two rows of buttons); the player's right hand on the keys at -x, the left working the bellows at +x
def accordion():
    P, B = {"style": "piano"}, {"style": "button"}
    def reeds(id_, x0, x1, h, d, when):
        """a wooden reed box from x0 to x1, its edges rounded, a band of trim at the bellows' side"""
        return loft(id_, "shell", [[x0, d / 2, -h / 2, h / 2], [x1, d / 2, -h / 2, h / 2]], 0.014, seg=1, when=when)
    def bellows(id_, x0, x1, h, d, n, when):
        """the bellows: n pleats of card and cloth, a square turned on its side and drawn out to the box's oblong"""
        prof = [q for i in range(n) for q in ([0.5, x0 + (x1 - x0) * i / n], [0.46, x0 + (x1 - x0) * (i + 0.5) / n])] + [[0.5, x1]]
        k = math.sqrt(2)
        return [lathe(id_, "bellows", [[r * k, y] for r, y in prof], orient([0, 0, 0], ("y", 45), ("z", -90)), sides=4, faceted=True, caps=False, stretch=[1, h, d], when=when),
                *[box(f"{id_}Corner{i}", "metal", [(x1 - x0) / n * 0.5, 0.009, 0.009], [x0 + (x1 - x0) / n, sy * (h / 2 - 0.004), d / 2 - 0.004], along={"n": n - 1, "from": [0, 0, 0], "to": [(x1 - x0) * (n - 2) / n, 0, 0]}, when=when) for i, sy in enumerate((-1, 1))]]
    n_white, pitch = 24, 0.0182
    y0 = -n_white * pitch / 2
    sharps = [i for i in range(n_white - 1) if i % 7 not in (2, 6)]   # (from F's octave: the gaps at E-F and B-C)
    return item("Accordion", MUSIC, "THE ACCORDION, its front to +z: reeds sounded by a bellows between two boxes -- a piano accordion (style piano: 41 keys down the right hand's side at -x, a hundred and twenty bass buttons on the left's) or the older button kind, the melodeon and the Russian garmon (button: two rows of buttons, a row of basses); a pierced grille over the reeds, metal corners on the pleats, straps for the shoulders and the left hand",
        {"style": {"pick": ["piano", "button"]}},
        {"shell": {"pick": ["lacquer-black", "paint-red", "pearl", "walnut"]}, "bellows": {"pick": ["paint-maroon", "paint-black", "paint-navy"]}, "metal": "chrome", "grille": {"pick": ["gilt", "chrome"]}, "dark": "mouth-dark",
         "ivory": "ivory", "ebony": "ebony", "strap": {"pick": ["leather", "leather-dark"]}}, [
            reeds("treble", -0.19, -0.085, 0.44, 0.19, P), reeds("bass", 0.085, 0.19, 0.44, 0.19, P),
            *bellows("pleats", -0.086, 0.086, 0.425, 0.18, 14, P),
            box("grille", "grille", [0.085, 0.4, 0.006], [-0.1375, 0, 0.097], when=P),
            box("slots", "dark", [0.06, 0.006, 0.002], [-0.1375, 0, 0.1005], along={"n": 16, "from": [0, -0.18, 0], "to": [0, 0.18, 0]}, when=P),
            # the keyboard: a board out to -x, its keys lying across it, their faces to the front
            box("keyboard", "shell", [0.15, 0.445, 0.04], [-0.262, 0, 0.005], when=P),
            box("whites", "ivory", [0.13, pitch - 0.0012, 0.012], [-0.262, 0, 0.03], along={"n": n_white, "from": [0, y0 + pitch / 2, 0], "to": [0, -y0 - pitch / 2, 0]}, when=P),
            box("sharps", "ebony", [0.08, 0.009, 0.012], [[-0.236, round(y0 + (i + 1) * pitch, 4), 0.0395] for i in sharps], when=P),
            rod("basses", "ivory", 0.0042, [0.188, 0, 0], [0.196, 0, 0], 6, at=[[0, -0.17 + 0.0178 * i + 0.006 * j, -0.07 + 0.0135 * j] for i in range(20) for j in range(6)], when=P),
            sweep("handStrap", "strap", [[0.188, -0.2, 0.02], [0.212, -0.16, 0.035], [0.222, 0, 0.04], [0.212, 0.16, 0.035], [0.188, 0.2, 0.02]], section=[0.05, 0.003], up=[1, 0, 0], when=P),
            # the button accordion: smaller and squarer, a wooden board with its two rows, a few basses
            reeds("trebleB", -0.15, -0.075, 0.28, 0.16, B), reeds("bassB", 0.075, 0.15, 0.28, 0.16, B),
            *bellows("pleatsB", -0.076, 0.076, 0.268, 0.15, 11, B),
            box("grilleB", "grille", [0.055, 0.24, 0.006], [-0.1125, 0, 0.082], when=B),
            *[lathe(f"roundelsB{i}", "dark", [[0.011, 0], [0, 0]], [-0.1125 + dx, 0, 0.0856, 0, 90, 0], sides=10, along={"n": 8, "from": [0, -0.1, 0], "to": [0, 0.1, 0]}, when=B) for i, dx in enumerate((-0.013, 0.013))],
            box("boardB", "shell", [0.052, 0.27, 0.03], [-0.174, 0, -0.01], when=B),
            rod("buttonsB", "ivory", 0.0052, [0, 0, 0.004], [0, 0, 0.012], 8, at=[[x, round(-0.11 + 0.022 * i + dy, 4), 0] for x, dy, n in ((-0.164, 0, 11), (-0.185, 0.011, 10)) for i in range(n)], when=B),
            rod("bassesB", "ivory", 0.006, [0.148, 0, 0], [0.158, 0, 0], 8, at=[[0, round(-0.06 + 0.03 * i, 3), z] for i in range(5) for z in (-0.045, -0.02)], when=B),
            sweep("handStrapB", "strap", [[0.148, -0.125, 0.025], [0.172, -0.1, 0.035], [0.18, 0, 0.038], [0.172, 0.1, 0.035], [0.148, 0.125, 0.025]], section=[0.04, 0.003], up=[1, 0, 0], when=B),
            sweep("shoulderStraps", "strap", [[-0.12, 0.21, -0.094], [-0.12, 0.2, -0.16], [-0.1, 0.04, -0.25], [-0.11, -0.14, -0.2], [-0.12, -0.2, -0.094]], section=[0.035, 0.004], up=[0, 0, 1], when=P),
            sweep("shoulderStrapR", "strap", [[0.12, 0.21, -0.094], [0.12, 0.2, -0.16], [0.1, 0.04, -0.25], [0.11, -0.14, -0.2], [0.12, -0.2, -0.094]], section=[0.035, 0.004], up=[0, 0, 1], when=P),
            sweep("shoulderStrapB", "strap", [[-0.11, 0.13, -0.079], [-0.1, 0.12, -0.14], [-0.03, 0.02, -0.22], [-0.09, -0.1, -0.16], [-0.11, -0.13, -0.079]], section=[0.032, 0.004], up=[0, 0, 1], when=B),
        ], hold={"grip": [-0.2, 0, 0.05], "axis": [0, 1, 0], "face": [0, 0, 1], "carry": UP, "follow": 0, "rest": "body"}, era="1830-2030", region="everywhere")


# ==== PLUCKED ======================================================================================================
# ---- THE BANJO, held as the lute is: a skin head strained over a round pot by its brackets, the short fifth string's
# peg part-way up the neck
def banjo():
    R, nut, br = 0.14, 0.61, -0.06
    fret = lambda n: round(nut - (nut - br) * (1 - 2 ** (-n / 12)), 4)
    fifth = fret(5) + 0.012
    sx = [-0.0115 + 0.0077 * i for i in range(4)]
    return item("Banjo", MUSIC, "THE FIVE-STRING BANJO, 0.95 m, neck up +y and face +z: West African lutes with skin bellies remade in America, and in this form since the 1840s -- a calfskin head strained over a round pot by a ring of brackets, a long fretted neck, and the short fifth string, the thumb's drone, tuned at its own peg part-way up it; `back` the wooden resonator of the 1920s, or the open pot",
        {"back": {"pick": ["open", "open", "resonator"]}},
        {"pot": {"pick": ["walnut", "cherry", "mahogany"]}, "neck": {"pick": ["walnut", "mahogany"]}, "board": "ebony", "skin": "paint-cream", "metal": {"pick": ["silver", "brass"]}, "string": "steel", "pearl": "pearl", "bridge": "birch"}, [
            lathe("rim", "pot", [[R - 0.012, -0.035], [R, -0.035], [R, 0.03], [R - 0.012, 0.03]], [0, 0, 0, 0, 90, 0], sides=32, caps=False, double=True),
            lathe("head", "skin", [[R + 0.002, 0.026], [R, 0.034], [0, 0.034]], [0, 0, 0, 0, 90, 0], sides=32, caps=False),
            lathe("headBack", "skin", [[R - 0.01, 0.029], [0, 0.029]], [0, 0, 0, 0, 90, 0], sides=24, double=True, when={"back": "open"}),
            lathe("hoop", "metal", [[R + 0.003, 0.022], [R + 0.0085, 0.022], [R + 0.0085, 0.036], [R + 0.003, 0.036], [R + 0.003, 0.022]], [0, 0, 0, 0, 90, 0], sides=32, caps=False),
            lathe("bracketBand", "metal", [[R, -0.012], [R + 0.004, -0.01], [R + 0.004, -0.004], [R, -0.002]], [0, 0, 0, 0, 90, 0], sides=32, caps=False),
            rod("hooks", "metal", 0.0023, [0, 0, -0.022], [0, 0, 0.036], 5, around={"n": 20, "r": R + 0.0105, "plane": "xy", "start": 9}),
            box("shoes", "metal", [0.01, 0.011, 0.012], [0, 0, -0.008], around={"n": 20, "r": R + 0.008, "plane": "xy", "start": 9}),
            rod("coRod", "pot", 0.01, [0, -R + 0.004, -0.008], [0, R - 0.004, -0.008], 8, when={"back": "open"}),
            lathe("resonator", "pot", [[0, -0.062], [0.1, -0.058], [0.165, -0.046], [0.172, -0.036], [0.172, -0.006], [0.166, -0.006], [0.164, -0.036], [0, -0.05]], [0, 0, 0, 0, 90, 0], sides=32, when={"back": "resonator"}),
            lathe("flange", "metal", [[R + 0.002, -0.014], [0.1665, -0.014]], [0, 0, 0, 0, 90, 0], sides=32, caps=False, double=True, when={"back": "resonator"}),
            # the neck, its board, the frets; the headstock leaned back with four pegs, the fifth's in the neck's shoulder
            sweep("neckWood", "neck", [[0, R - 0.002, 0.006], [0, R + 0.05, 0.016], [0, 0.35, 0.022], [0, nut + 0.005, 0.023]], radii=[0.046, 0.042, 0.038, 0.032], section=[0.046, 0.024], up=[0, 0, 1]),
            plate("fingerboard", "board", [[-0.0165, nut], [0.0165, nut], [0.0195, fifth], [0.0205, R + 0.001], [-0.0265, R + 0.001], [-0.0255, fifth], [-0.0175, fifth + 0.006]], 0.005, [0, 0, 0.0365]),
            box("frets", "metal", [0.034, 0.0016, 0.0018], [[0.001, fret(n), 0.0395] for n in range(1, 18)]),
            rod("dots", "pearl", 0.0034, [0, 0, 0.0385], [0, 0, 0.0394], 8, at=[[0.001, (fret(n) + fret(n - 1)) / 2, 0] for n in (5, 7, 10, 12, 15)]),
            box("nut", "pearl", [0.033, 0.005, 0.009], [0, nut, 0.039]),
            plate("headstock", "neck", [[-0.0165, 0], [0.0165, 0], [0.03, 0.03], [0.026, 0.075], [0.033, 0.13], [0.018, 0.15], [0, 0.142], [-0.018, 0.15], [-0.033, 0.13], [-0.026, 0.075], [-0.03, 0.03]], 0.015, [0, nut, 0.027, 0, -12, 0]),
            rod("posts", "metal", 0.0035, [0, 0, -0.03], [0, 0, 0.018], 6, at=[[sx_ * 0.019, nut + y, 0.027 - 0.21 * y] for sx_, y in ((-1, 0.045), (1, 0.045), (-1, 0.11), (1, 0.11))]),
            sphere("pegs", "pearl", 0.009, [[sx_ * 0.019, nut + y, -0.008 - 0.21 * y] for sx_, y in ((-1, 0.045), (1, 0.045), (-1, 0.11), (1, 0.11))], sides=8, stretch=[1.3, 0.5, 0.9]),
            rod("fifthPost", "metal", 0.003, [-0.02, fifth - 0.004, 0.045], [-0.032, fifth - 0.004, 0.03], 6),
            sphere("fifthPeg", "pearl", 0.008, [-0.038, fifth - 0.004, 0.024], sides=8, stretch=[1, 1.3, 0.6]),
            # four strings over the bridge to the nut, the fifth to its own peg; the tailpiece
            plate("bridge", "bridge", [[-0.034, 0], [-0.024, 0], [-0.018, 0.008], [-0.006, 0.008], [-0.003, 0], [0.003, 0], [0.006, 0.008], [0.018, 0.008], [0.024, 0], [0.034, 0], [0.028, 0.015], [-0.028, 0.015]], 0.004, [0, br, 0.034, 0, 90, 0]),
            *[rod(f"string{i}", "string", 0.0005, [-0.0135 + 0.012 * i, br, 0.0492], [x, nut, 0.0435], 3) for i, x in enumerate(sx)],
            rod("fifthString", "string", 0.0005, [-0.0255, br, 0.0492], [-0.0215, fifth - 0.004, 0.0448], 3),
            rod("tails", "string", 0.0005, [0, br, 0.0492], [0, -0.108, 0.041], 3, along={"n": 5, "from": [-0.018, 0, 0], "to": [0.018, 0, 0]}),
            sweep("tailpiece", "metal", [[0, -0.1, 0.041], [0, -R - 0.004, 0.0405], [0, -R - 0.0125, 0.028], [0, -R - 0.0115, -0.012]], section=[0.045, 0.002], up=[0, 0, 1]),
        ], hold={"grip": [0, -0.04, 0.05], **LUTE_HOLD}, era="1840-2030", region="everywhere")


# ---- THE BALALAIKA, a prima as settled in the 1880s: 0.67 m, the three-sided body ribbed behind, three strings
def balalaika():
    nut, br = 0.51, 0.075
    fret = lambda n: round(nut - (nut - br) * (1 - 2 ** (-n / 12)), 4)
    top = [[-0.215, 0.012], [-0.1, 0.003], [0, 0], [0.1, 0.003], [0.215, 0.012], [0.206, 0.03], [0.118, 0.17], [0.05, 0.28], [0.022, 0.315], [-0.022, 0.315], [-0.05, 0.28], [-0.118, 0.17], [-0.206, 0.03]]
    return item("Balalaika", MUSIC, "THE BALALAIKA, a prima of the 1880s, when the peasants' lute was given its set form: 0.67 m, a three-sided body, its back built up of ribs, a spruce belly with a little rose of sound holes and a dark guard, a slender fretted neck, three strings -- two of gut in unison, one of steel -- strummed with the forefinger",
        {}, {"body": {"pick": ["cherry", "walnut", "birch"]}, "top": {"pick": ["pine", "birch"]}, "neck": {"pick": ["cherry", "walnut"]}, "board": "ebony", "guard": {"pick": ["ebony", "paint-maroon"]}, "dark": "mouth-dark", "metal": "brass", "gut": "gut", "steel": "steel", "bone": "bone"}, [
            loft("back", "body", [[0.012, 0.205, -0.03, 0.022, 0.208], [0.06, 0.183, -0.042, 0.022, 0.186], [0.17, 0.112, -0.034, 0.022, 0.116], [0.28, 0.044, -0.008, 0.022, 0.047], [0.314, 0.02, 0.003, 0.022, 0.021]], [0.04, 0.001], at=[0, 0, 0, *euler([0, 1, 0], [0, 0, 1], [1, 0, 0])], seg=1, corner=3),
            plate("belly", "top", top, 0.004, [0, 0, 0.0238]),
            plate("edging", "guard", [[-0.208, 0.016], [0, 0.005], [0.208, 0.016], [0.2, 0.0265], [0, 0.0155], [-0.2, 0.0265]], 0.0016, [0, 0, 0.0262]),
            plate("guard", "guard", [[0.022, 0.255], [0.052, 0.262], [0.1, 0.185], [0.108, 0.135], [0.07, 0.14], [0.03, 0.19]], 0.0016, [0, 0, 0.0262]),
            lathe("rose", "dark", [[0.0085, 0], [0, 0]], [[0, 0.185, 0.0262, 0, 90, 0]], sides=12),
            lathe("roseRound", "dark", [[0.004, 0], [0, 0]], [[0.016 * math.cos(math.radians(a)), 0.185 + 0.016 * math.sin(math.radians(a)), 0.0262, 0, 90, 0] for a in range(0, 360, 60)], sides=8),
            sweep("neckWood", "neck", [[0, 0.3, 0.014], [0, 0.34, 0.019], [0, nut + 0.004, 0.0195]], radii=[0.034, 0.03, 0.026], section=[0.034, 0.016], up=[0, 0, 1]),
            plate("fingerboard", "board", [[-0.0135, nut], [0.0135, nut], [0.0175, 0.265], [-0.0175, 0.265]], 0.005, [0, 0, 0.0284]),
            box("frets", "metal", [0.029, 0.0015, 0.0016], [[0, fret(n), 0.0312] for n in range(1, 17) if fret(n) > 0.27]),
            rod("dots", "bone", 0.0028, [0, 0, 0.0306], [0, 0, 0.0313], 8, at=[[0, (fret(n) + fret(n - 1)) / 2, 0] for n in (2, 5, 7, 10)]),
            box("nut", "bone", [0.027, 0.004, 0.008], [0, nut, 0.03]),
            # the head: leaned back, its waisted outline, the three rollers with their buttons
            plate("headstock", "neck", [[-0.0135, 0], [0.0135, 0], [0.024, 0.025], [0.02, 0.06], [0.028, 0.105], [0.016, 0.13], [0, 0.118], [-0.016, 0.13], [-0.028, 0.105], [-0.02, 0.06], [-0.024, 0.025]], 0.013, [0, nut + 0.001, 0.0215, 0, -9, 0]),
            rod("posts", "metal", 0.003, [0, 0, 0], [0, 0, 0.013], 6, at=[[x, nut + y, 0.0235 - 0.158 * y] for x, y in ((-0.011, 0.03), (0.011, 0.055), (-0.011, 0.085))]),
            rod("keyShafts", "metal", 0.0022, [0, 0, 0], [0.02, 0, 0], 5, at=[[0.019, nut + 0.055, 0.007], [-0.041, nut + 0.03, 0.011], [-0.041, nut + 0.085, 0.002]]),
            sphere("buttons", "bone", 0.0075, [[0.043, nut + 0.055, 0.007], [-0.045, nut + 0.03, 0.011], [-0.045, nut + 0.085, 0.002]], sides=8, stretch=[0.6, 1.2, 1]),
            box("bridge", "guard", [0.05, 0.006, 0.012], [0, br, 0.0315]),
            *[rod(f"string{i}", "gut" if i < 2 else "steel", 0.0006, [x, br, 0.0382], [x * 0.75, nut, 0.0343], 3) for i, x in enumerate((-0.012, 0, 0.012))],
            rod("tails", "gut", 0.0006, [0, br, 0.0382], [0, 0.004, 0.026], 3, along={"n": 3, "from": [-0.011, 0, 0], "to": [0.011, 0, 0]}),
            rod("pins", "metal", 0.0022, [0, -0.003, 0.02], [0, 0.006, 0.0285], 5, along={"n": 3, "from": [-0.011, 0, 0], "to": [0.011, 0, 0]}),
        ], hold={"grip": [0, 0.15, 0.035], **LUTE_HOLD}, era="1700-2030", region="Russia")


# ==== THE DRUM KIT =================================================================================================
def drum_kit():
    """the drummer at -z on the stool, the bass drum's front to +z; the snare is tools/drum's"""
    def shell_drum(n, r, h, at, legs=()):
        """a drum of the kit: its shell, heads and hoops, lugs and rods between, round its own +y"""
        k = max(6, round(r * 40)) // 2 * 2
        return [lathe(f"{n}Shell", "shell", [[r, 0.01], [r, h - 0.01]], at, sides=24, caps=False),
                lathe(f"{n}Heads", "head", [[r, 0.006], [0, 0.006]], at, sides=24), lathe(f"{n}Top", "head", [[r, h - 0.004], [0, h - 0.004]], at, sides=24),
                lathe(f"{n}Hoops", "hoop" if n == "bass" else "chrome", [[r, 0], [r + 0.009, 0], [r + 0.009, 0.022], [r, 0.024]], at, sides=24, caps=False),
                lathe(f"{n}HoopT", "hoop" if n == "bass" else "chrome", [[r, h - 0.024], [r + 0.009, h - 0.022], [r + 0.009, h], [r, h]], at, sides=24, caps=False),
                *[rod(f"{n}Rods{i}", "chrome", 0.0045, a, b, 5) for i, (a, b) in enumerate(ring_lines(at, r + 0.012, h, k))]]
    def frame(at):
        """an `at`'s three axes, out of its yaw, pitch and roll (items.js: R = Ry Rx Rz)"""
        y, p, q = (math.radians(a) for a in (at[3:6] if len(at) > 3 else (0, 0, 0)))
        cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(q), math.sin(q)
        return lambda v: [at[0] + (cy * cr + sy * sp * sr) * v[0] + (-cy * sr + sy * sp * cr) * v[1] + sy * cp * v[2],
                          at[1] + cp * sr * v[0] + cp * cr * v[1] - sp * v[2],
                          at[2] + (-sy * cr + cy * sp * sr) * v[0] + (sy * sr + cy * sp * cr) * v[1] + cy * cp * v[2]]
    def ring_lines(at, r, h, k):
        f = frame(at)
        return [(f([r * math.cos(a), 0.012, r * math.sin(a)]), f([r * math.cos(a), h - 0.012, r * math.sin(a)])) for a in (2 * math.pi * (i + 0.5) / k for i in range(k))]
    def cymbal(n, r, at):
        return lathe(n, "bronze", [[r, 0], [r * 0.6, 0.016], [r * 0.2, 0.026], [r * 0.16, 0.04], [r * 0.06, 0.05], [0, 0.05]], at, sides=28, caps=False, double=True, smooth=True)
    def stand(n, x, z, h, feet=0.24, turn=0):
        """a tripod stand: three flat legs from a collar, the tube up to h"""
        out = [rod(f"{n}Tube", "chrome", 0.0115, [x, 0.06, z], [x, h * 0.55, z], 8), rod(f"{n}Rod", "chrome", 0.007, [x, h * 0.55, z], [x, h, z], 6), rod(f"{n}Collars", "chrome", 0.017, [x, h * 0.53, z], [x, h * 0.56, z], 8)]
        for i in range(3):
            a = math.radians(turn + 120 * i); c, s = math.cos(a), math.sin(a)
            out += [rod(f"{n}Leg{i}", "chrome", 0.007, [x + 0.01 * c, 0.24, z + 0.01 * s], [x + feet * c, 0.012, z + feet * s], 6), rod(f"{n}Brace{i}", "chrome", 0.005, [x + 0.008 * c, 0.08, z + 0.008 * s], [x + feet * 0.55 * c, 0.114, z + feet * 0.55 * s], 5),
                    sphere(f"{n}Foot{i}", "rubber", 0.013, [x + feet * c, 0.013, z + feet * s], sides=7)]
        return out
    bass = [0, 0.29, 0.02, 0, 90, 0]
    tilt = lambda x, y, z, yaw: [x, y, z, yaw, -18, 0]
    toms = [("tomA", 0.1525, 0.21, tilt(-0.19, 0.64, 0.2, 14)), ("tomB", 0.165, 0.23, tilt(0.19, 0.64, 0.2, -14))]
    parts = [*shell_drum("bass", 0.279, 0.4, bass),
             *[rod(f"spur{s}", "chrome", 0.008, [s * 0.265, 0.2, 0.33], [s * 0.36, 0.006, 0.43], 6) for s in (-1, 1)],
             *[p for n, r, h, at in toms for p in shell_drum(n, r, h, at)],
             rod("tomPost", "chrome", 0.014, [0, 0.56, 0.24], [0, 0.76, 0.24], 8),
             *[rod(f"tomArm{s}", "chrome", 0.009, [0, 0.745, 0.24], [s * 0.075, 0.745, 0.235], 6) for s in (-1, 1)],
             *shell_drum("floor", 0.203, 0.4, [0.47, 0.18, -0.3]),
             *[rod(f"floorLeg{i}", "chrome", 0.007, [0.47 + 0.222 * math.cos(a), 0.0, -0.3 + 0.222 * math.sin(a)], [0.47 + 0.222 * math.cos(a), 0.42, -0.3 + 0.222 * math.sin(a)], 6) for i, a in enumerate(math.radians(t) for t in (30, 150, 270))],
             # the snare on its basket stand, the hi-hat with its pedal, the crash and the ride
             use("snare", "tools/drum", [-0.27, 0.52, -0.33], {"style": "snare"}, {"shell": "chrome"}),
             *stand("snareStand", -0.27, -0.33, 0.5, 0.2, 30),
             *[rod(f"basket{i}", "chrome", 0.006, [-0.27, 0.46, -0.33], [-0.27 + 0.185 * math.cos(a), 0.515, -0.33 + 0.185 * math.sin(a)], 6) for i, a in enumerate(math.radians(t) for t in (90, 210, 330))],
             *stand("hatStand", -0.62, -0.22, 0.95, 0.22, 90),
             cymbal("hatTop", 0.178, [-0.62, 0.862, -0.22]), cymbal("hatFoot", 0.178, [-0.62, 0.852, -0.22, 0, 180, 0]),
             *stand("crashStand", -0.52, 0.3, 1.16, 0.28, 60), cymbal("crash", 0.203, [-0.52, 1.1, 0.3, 20, -12, 0]),
             *stand("rideStand", 0.62, 0.22, 1.02, 0.28, 0), cymbal("ride", 0.254, [0.62, 0.96, 0.22, -25, -12, 0]),
             # the bass drum's pedal and its beater, the hi-hat's footboard
             box("footboards", "chrome", [0.075, 0.008, 0.25], [[0.0, 0.05, -0.15, 0, -16, 0], [-0.62, 0.05, -0.38, 0, -16, 0]]),
             box("footBases", "chrome", [0.085, 0.01, 0.27], [[0.0, 0.005, -0.15], [-0.62, 0.005, -0.38]]),
             rod("pedalPosts", "chrome", 0.007, [0.05, 0.005, -0.035], [0.05, 0.2, -0.035], 6, at=[[0, 0, 0], [-0.1, 0, 0]]),
             rod("pedalAxle", "chrome", 0.006, [-0.052, 0.195, -0.035], [0.052, 0.195, -0.035], 6), rod("beater", "chrome", 0.004, [0, 0.195, -0.035], [0, 0.32, -0.035], 5),
             rod("pedalChain", "chrome", 0.004, [0, 0.195, -0.04], [0, 0.095, -0.04], 4), rod("hatChain", "chrome", 0.004, [-0.62, 0.095, -0.265], [-0.62, 0.11, -0.225], 4),
             sphere("beaterHead", "felt", 0.024, [0, 0.32, -0.012], sides=10),
             # the stool
             lathe("seat", "seat", [[0, 0], [0.15, 0], [0.165, 0.02], [0.165, 0.06], [0.14, 0.078], [0, 0.082]], [0, 0.45, -0.78], sides=20, smooth=True), *stand("stool", 0, -0.78, 0.46, 0.22, 90)]
    return item("Drum kit", "furniture/music", "THE DRUM KIT of the jazz band and the rock band: one seated player's drums -- the bass drum on its side with its pedal, two toms on a post over it, the floor tom on its legs, the snare (tools/drum) between the knees, the hi-hat with its own pedal, the crash and ride cymbals on tripod stands, the round stool. The bass pedal of 1909 and the hi-hat of the 1920s made one player out of three",
        {}, {"shell": {"pick": ["paint-red", "paint-navy", "lacquer-black", "pearl", "walnut"]}, "hoop": {"pick": ["lacquer-black", "chrome"]}, "head": {"pick": ["plastic-white", "paint-cream"]}, "chrome": "chrome", "bronze": "brass", "rubber": "rubber", "felt": "wool", "seat": "plastic-black"},
        parts, markers=[{"role": "seat", "at": [0, 0.53, -0.78], "data": {"h": 0.53}}], era="1925-2030", region="everywhere")


INSTRUMENTS = {"tools/cello": cello, "tools/double-bass": double_bass, "tools/trombone": trombone, "tools/tuba": tuba, "tools/french-horn": french_horn, "tools/clarinet": clarinet,
               "tools/saxophone": saxophone, "tools/bagpipes": bagpipes, "tools/accordion": accordion, "tools/banjo": banjo, "tools/balalaika": balalaika, "tools/drum-kit": drum_kit}


def publish(makers, names, after):
    """write the items (`names`, or all), each listed in the catalogue after the one before it, the first after `after`"""
    have = open(os.path.join(ROOT, "assets/index.json"), encoding="utf-8").read()
    for k, make in makers.items():
        if not names or k.split("/")[-1] in names:
            doc = make(); write(k, doc)
            if f'"items/{k}"' not in have:
                subprocess.run([sys.executable, os.path.join(ROOT, "code/tools/register.py"), f"items/{k}", "--after", f"items/{after}"], check=True)
            print(k, len(doc["parts"]), "parts")
        after = k


if __name__ == "__main__":
    publish(INSTRUMENTS, sys.argv[1:], "tools/trumpet")
