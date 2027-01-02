"""THE SPORTS GROUNDS (2027-01-01; docs/modern.md): the football pitch, the tennis court, the basketball court, the
running track, the ice-hockey rink -- each its
whole marked surface at the size its rules give, with what stands on it. Origin on the ground under the middle, the
length along x, the goals, baselines and baskets at +-x. The surface's top is at TOP, the lines LINE over it."""
import math
from kit import item, box, rod, lathe, sphere, plate, each, write

GROUP = "sports"
GROUPS = {GROUP: "sports grounds"}
TOP, LINE = 0.04, 0.008


# ---- THE LINES: all of them `w` wide, laid on the surface ---------------------------------------------------------------
def slab(id_, mat, xr, zr, y0=0.0, y1=TOP, **k):
    return box(id_, mat, [xr[1] - xr[0], y1 - y0, zr[1] - zr[0]], [(xr[0] + xr[1]) / 2, (y0 + y1) / 2, (zr[0] + zr[1]) / 2], **k)


def along_x(id_, x0, x1, z, w, **k): return slab(id_, "line", (x0, x1), (z - w / 2, z + w / 2), TOP, TOP + LINE, **k)
def along_z(id_, z0, z1, x, w, **k): return slab(id_, "line", (x - w / 2, x + w / 2), (z0, z1), TOP, TOP + LINE, **k)


def arc_line(id_, cx, cz, r, a0, a1, w, n=24, **k):
    """a curved line of radius r to its outer edge, from angle a0 to a1 (degrees, +x toward +z)"""
    P = lambda q, a: [cx + q * math.cos(math.radians(a)), cz + q * math.sin(math.radians(a))]
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    return plate(id_, "line", [P(r, a) for a in A] + [P(r - w, a) for a in A[::-1]], LINE, [0, TOP + LINE / 2, 0, 0, 90, 0], **k)


def circle(id_, r, w, **k):
    return lathe(id_, "line", [[r, TOP], [r, TOP + LINE], [r - w, TOP + LINE], [r - w, TOP]], [0, 0, 0], sides=48, caps=False, **k)


def net(id_, mat, A, B, C, D, cell, r=0.004, **k):
    """a NET over the four corners A B C D (A to B its foot, D over A, C over B): its cords both ways, about `cell` apart"""
    mix = lambda p, q, t: [p[i] + (q[i] - p[i]) * t for i in range(3)]
    n, m = (max(1, round(math.dist(p, q) / cell)) for p, q in ((A, B), (A, D)))
    return each(f"{id_}Up", [rod("", mat, r, mix(A, B, i / n), mix(D, C, i / n), 3, **k) for i in range(n + 1)]) + \
           each(f"{id_}Across", [rod("", mat, r, mix(A, D, j / m), mix(B, C, j / m), 3, **k) for j in range(m + 1)])


# ---- FOOTBALL ----------------------------------------------------------------------------------------------------------
def football_pitch():
    # 105 x 68 m, the lines 12 cm; mown in twenty bands; the goals 7.32 x 2.44 m, the net hung back on two stanchions
    X, Z, W, gw, gh = 52.5, 34.0, 0.12, 7.32 / 2, 2.44
    band = 2 * X / 20
    parts = [slab("surround", "grass", (-X - 4, -X), (-Z - 4, Z + 4), mirror="x"), slab("margin", "grass", (-X, X), (Z, Z + 4), mirror="z"),
             *[box(f"mown{k}", mat, [band, TOP, 2 * Z], [0, TOP / 2, 0], along={"n": 10, "from": [-X + band * (k + .5), 0, 0], "to": [X - band * (1.5 - k), 0, 0]}) for k, mat in enumerate(("grass", "grassDark"))],
             along_x("touchline", -X, X, Z - W / 2, W, mirror="z"), along_z("goalLine", -Z + W, Z - W, X - W / 2, W, mirror="x"),
             along_z("halfway", -Z + W, Z - W, 0, W), circle("centreCircle", 9.15, W),
             lathe("spots", "line", [[0, TOP], [0.11, TOP], [0.11, TOP + LINE + .002], [0, TOP + LINE + .002]], [[0, 0, 0], [X - 11, 0, 0], [11 - X, 0, 0]], sides=12)]
    for nm, d, half in (("penaltyArea", 16.5, 20.16), ("goalArea", 5.5, 9.16)):
        parts += [along_z(nm, -half, half, X - d + W / 2, W, mirror="x"),
                  *[along_x(f"{nm}{s}", X - d + W, X - W, s * (half - W / 2), W, mirror="x") for s in (1, -1)]]
    a = math.degrees(math.acos(5.5 / 9.15))   # (the D: the ten yards round the spot, only outside the area)
    parts += [arc_line("penaltyArc", X - 11, 0, 9.15, 180 - a, 180 + a, W, 12, mirror="x"),
              *[arc_line(f"corner{s}", X, s * Z, 1.0, 180, 180 + s * 90, W, 8, mirror="x") for s in (1, -1)],
              *[rod(f"flagPole{s}", "flagPole", 0.02, [X, 0, s * Z], [X, 1.55, s * Z], 6, mirror="x") for s in (1, -1)],
              *[box(f"flag{s}", "flag", [0.42, 0.3, 0.012], [X - 0.22, 1.38, s * Z], mirror="x") for s in (1, -1)]]
    # the goal at +x, its posts on the goal line: 12 cm round, the net from the bar back to the stanchions and down to the ground
    g, px, back, deep = 0.06, X - W / 2, X + 1.0, X + 2.0
    parts += [*[rod(f"post{s}", "goal", g, [px, 0, s * (gw + g)], [px, gh + 2 * g, s * (gw + g)], 12, mirror="x") for s in (1, -1)],
              rod("crossbar", "goal", g, [px, gh + g, -gw - g], [px, gh + g, gw + g], 12, mirror="x"),
              *[rod(f"stanchion{s}", "steel", 0.025, [px, gh + g, s * (gw + g)], [back, gh + g, s * (gw + g)], 6, mirror="x") for s in (1, -1)],
              *[rod(f"stay{s}", "steel", 0.025, [back, gh + g, s * (gw + g)], [deep, 0.02, s * (gw + g)], 6, mirror="x") for s in (1, -1)],
              rod("backBar", "steel", 0.025, [deep, 0.03, -gw - g], [deep, 0.03, gw + g], 6, mirror="x"),
              *net("netTop", "net", [px, gh + g, -gw], [px, gh + g, gw], [back, gh + g, gw], [back, gh + g, -gw], 0.24, mirror="x"),
              *net("netBack", "net", [deep, 0.03, -gw], [deep, 0.03, gw], [back, gh + g, gw], [back, gh + g, -gw], 0.24, mirror="x")]
    for s in (1, -1):   # (the side nets: narrow at the bar, wide at the ground)
        parts += net(f"netSide{s}", "net", [px, 0.03, s * (gw + g)], [deep, 0.03, s * (gw + g)], [back, gh + g, s * (gw + g)], [px, gh + g, s * (gw + g)], 0.24, mirror="x")
    return item("Football pitch", "infrastructure",
        "an association football pitch at the international size, 105 x 68 m in a grass margin of 4 m: mown in twenty bands, light and dark; every line of the Laws, 12 cm wide -- the halfway line and the centre circle (9.15 m), the penalty areas with their spots at 11 m and the arc of the D, the goal areas, the corner arcs; the goals 7.32 m wide and 2.44 m high, their nets hung back on stanchions; a flag at each corner. The goals stand at +-x",
        {"grass": "#5f8a3a", "grassDark": "#4f7a31", "line": "#f2f2ec", "goal": "paint-white", "steel": "steel", "net": "#e8e8e4", "flagPole": "#e9d23c", "flag": {"pick": ["paint-red", "paint-yellow"]}},
        parts, era="1891-2030")


# ---- TENNIS ------------------------------------------------------------------------------------------------------------
def tennis_court():
    # 23.77 x 10.97 m (the singles court 8.23), the service lines 6.40 from the net, on a ground 36.57 x 18.29; the
    # net 1.07 m at its posts, drawn down to 0.914 in the middle by its strap; baselines 10 cm, the other lines 5
    X, D, S, V, W = 23.77 / 2, 10.97 / 2, 8.23 / 2, 6.40, 0.05
    Xo, Zo, P = 36.57 / 2, 18.29 / 2, D + 0.914
    parts = [slab("court", "court", (-X, X), (-D, D)), slab("runback", "outer", (X, Xo), (-Zo, Zo), mirror="x"), slab("sideRun", "outer", (-X, X), (D, Zo), mirror="z"),
             along_z("baseline", -D, D, X - 0.05, 0.1, mirror="x"),
             along_x("sideline", -X + 0.1, X - 0.1, D - W / 2, W, mirror="z"), along_x("singles", -X + 0.1, X - 0.1, S - W / 2, W, mirror="z"),
             along_z("serviceLine", -S + W, S - W, V - W / 2, W, mirror="x"), along_x("centreLine", -V + W, V - W, 0, W),
             along_x("centreMark", X - 0.2, X - 0.1, 0, W, mirror="x"),
             rod("netPost", "post", 0.04, [0, 0, P], [0, 1.09, P], 12, mirror="z"), sphere("postCap", "post", 0.045, [0, 1.09, P], sides=8, mirror="z"),
             rod("winder", "steel", 0.03, [0.03, 0.8, P], [0.12, 0.8, P], 8)]
    mid, end = 0.914, 1.07
    for s in (1, -1):   # (each half of the net falls from its post to the strap)
        top = lambda z: mid + (end - mid) * abs(z) / P
        parts += net(f"net{s}", "net", [0, TOP + .02, 0], [0, TOP + .02, s * P], [0, top(P) - .05, s * P], [0, top(0) - .05, 0], 0.14, r=0.003)
        L = math.hypot(P, end - mid)
        parts += [box(f"tape{s}", "line", [0.03, 0.06, L], [0, (mid + end) / 2 - .03, s * P / 2, 0, -s * math.degrees(math.atan2(end - mid, P)), 0])]
    parts += [box("strap", "line", [0.035, mid - .06 - TOP, 0.05], [0, (mid - .06 + TOP) / 2, 0]),
              # the umpire's chair by the post: a seat 1.8 m up on a splayed frame, its steps to the back
              *[rod(f"chairLeg{i}", "post", 0.025, [sx * 0.42, 0, P + 1.3 + sz * 0.45], [sx * 0.24, 1.8, P + 1.3 + sz * 0.22], 8) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
              box("chairSeat", "wood", [0.55, 0.05, 0.5], [0, 1.82, P + 1.3]), box("chairBack", "wood", [0.5, 0.4, 0.04], [0, 2.15, P + 1.55]),
              rod("chairBackPost", "post", 0.02, [0.2, 1.82, P + 1.53], [0.2, 2.35, P + 1.53], 6, mirror="x"),
              box("chairTable", "wood", [0.5, 0.03, 0.2], [0, 2.12, P + 1.0]), rod("chairTablePost", "post", 0.02, [0.22, 1.82, P + 1.08], [0.22, 2.12, P + 1.0], 6, mirror="x"),
              *[box(f"chairStep{k}", "wood", [0.62 - 0.09 * k, 0.03, 0.12], [0, 0.45 * (k + 1), P + 1.3 + 0.45 - 0.0575 * (k + 1)]) for k in range(3)]]
    for s in (1, -1):   # the players' benches, either side of the chair
        parts += [box(f"bench{s}", "wood", [1.5, 0.05, 0.38], [s * 2.6, 0.45, P + 1.5]), box(f"benchLeg{s}", "post", [0.05, 0.43, 0.34], [[s * 2.6 - .6, 0.215, P + 1.5], [s * 2.6 + .6, 0.215, P + 1.5]])]
    # the wire fence behind both baselines and round the corners
    Hf, n = 3.0, 6
    parts += [box("fence", "mesh", [0.01, Hf - .1, 2 * Zo], [Xo, Hf / 2 + .05, 0], mirror="x", when="fence"),
              rod("fencePost", "fencePost", 0.03, [Xo, 0, 0], [Xo, Hf + .05, 0], 8, along={"n": n + 1, "from": [0, 0, -Zo], "to": [0, 0, Zo]}, mirror="x", when="fence"),
              rod("fenceRail", "fencePost", 0.022, [Xo, 0, -Zo], [Xo, 0, Zo], 6, at=[[0, Hf, 0], [0, 0.1, 0]], mirror="x", when="fence"),
              *[box(f"fenceEnd{s}", "mesh", [5.0, Hf - .1, 0.01], [Xo - 2.5, Hf / 2 + .05, s * Zo], mirror="x", when="fence") for s in (1, -1)],
              *[rod(f"fenceEndRail{s}", "fencePost", 0.022, [Xo - 5, 0, s * Zo], [Xo, 0, s * Zo], 6, at=[[0, Hf, 0], [0, 0.1, 0]], mirror="x", when="fence") for s in (1, -1)],
              *[rod(f"fenceEndPost{s}", "fencePost", 0.03, [0, 0, s * Zo], [0, Hf + .05, s * Zo], 8, at=[[Xo - 2.5, 0, 0], [Xo - 5, 0, 0]], mirror="x", when="fence") for s in (1, -1)]]
    return item("Tennis court", "infrastructure",
        "a tennis court, 23.77 x 10.97 m (the singles court 8.23 between its inner lines) in its run-off of 36.57 x 18.29: baselines, service lines 6.40 m from the net, the centre line and marks; the net 1.07 m high at its posts and held down to 0.914 in the middle by the white strap; the umpire's high chair at the net (+z) between the players' benches; `fence` 1 the wire netting behind both baselines. The colours are a hard court's, a clay court's or grass, by the seed",
        {"line": "#f4f4ee", "post": "#22382c", "fencePost": "#22382c", "steel": "steel", "net": "#1d1f1f", "wood": "ash",
         "mesh": {"pattern": "materials/paint", "palette": ["#2c4636", "#263d2f"], "opacity": 0.28, "side": "double"}},
        parts, params={"fence": 1}, era="1880-2030") | {"colourways": {"hard": {"court": "#2f5f96", "outer": "#4a7d58"}, "clay": {"court": "#b5623a", "outer": "#a95733"}, "grass": {"court": "#5c8f45", "outer": "#45793c"}}}


# ---- BASKETBALL --------------------------------------------------------------------------------------------------------
def basketball_court():
    # the international court, 28 x 15 m, lines 5 cm: the free-throw lane 4.9 m wide to 5.8 m, the three-point line 6.75 m
    # round the basket (straight 0.9 m from the sidelines), the ring 3.05 m up, 1.575 m in from the baseline
    X, Z, W, B = 14.0, 7.5, 0.05, 14.0 - 1.575
    zs = Z - 0.9; a = math.degrees(math.asin(zs / 6.75)); xs = B - 6.75 * math.cos(math.radians(a))
    parts = [slab("court", "court", (-X + 5.8, X - 5.8), (-Z, Z)), slab("lane", "lane", (X - 5.8, X), (-2.45, 2.45), mirror="x"),
             *[slab(f"courtSide{s}", "court", (X - 5.8, X), tuple(sorted((s * 2.45, s * Z))), mirror="x") for s in (1, -1)],
             slab("surround", "outer", (X, X + 2), (-Z - 2, Z + 2), mirror="x"), slab("surroundSide", "outer", (-X, X), (Z, Z + 2), mirror="z"),
             along_x("sideline", -X, X, Z + W / 2, W, mirror="z"), along_z("baseline", -Z, Z, X + W / 2, W, mirror="x"),
             along_z("halfway", -Z, Z, 0, W), circle("centreCircle", 1.8, W),
             along_z("freeThrow", -2.45, 2.45, X - 5.8 + W / 2, W, mirror="x"),
             *[along_x(f"laneSide{s}", X - 5.8 + W, X, s * (2.45 - W / 2), W, mirror="x") for s in (1, -1)],
             arc_line("keyArc", X - 5.8 + W, 0, 1.8, 90, 270, W, 20, mirror="x"),
             arc_line("threePoint", B, 0, 6.75, 180 - a, 180 + a, W, 36, mirror="x"),
             *[along_x(f"threeSide{s}", xs, X, s * (zs - W / 2), W, mirror="x") for s in (1, -1)],
             arc_line("noCharge", B, 0, 1.25, 90, 270, W, 14, mirror="x")]
    # the basket at +x: a post behind the baseline, its arm, the clear board 1.8 x 1.05 m, its face 1.2 m in from the line
    f, y0, H, r = X - 1.2, 2.9, 3.05, 0.225
    chain = [(0.0, r), (0.16, 0.185), (0.3, 0.15), (0.42, 0.155)]   # (the net: how far under the ring, how wide)
    P = lambda q, y, k: [B + q * math.cos(k * math.pi / 6), H - y, q * math.sin(k * math.pi / 6)]
    parts += [box("foot", "steel", [0.5, 0.03, 0.5], [X + 1.0, TOP + 0.015, 0], mirror="x"), rod("pole", "pole", 0.09, [X + 1.0, TOP, 0], [X + 1.0, 3.3, 0], 14, mirror="x"),
              rod("pad", "pad", 0.17, [X + 1.0, TOP + .05, 0], [X + 1.0, 2.0, 0], 14, mirror="x"),
              rod("arm", "pole", 0.06, [X + 1.0, 3.28, 0], [f + 0.06, 3.28, 0], 8, mirror="x"), rod("strut", "pole", 0.035, [X + 1.0, 2.35, 0], [f + 0.08, 3.2, 0], 8, mirror="x"),
              *[rod(f"brace{s}", "pole", 0.03, [X - 0.1, 3.28, 0], [f + 0.05, 3.6, s * 0.6], 6, mirror="x") for s in (1, -1)],
              box("board", "board", [0.03, 1.05, 1.8], [f + 0.015, y0 + 0.525, 0], mirror="x"),
              box("boardEdge", "line", [0.05, 0.05, 1.9], [[f + .015, y0 - .025, 0], [f + .015, y0 + 1.075, 0]], mirror="x"), *[box(f"boardSide{s}", "line", [0.05, 1.05, 0.05], [f + .015, y0 + .525, s * .925], mirror="x") for s in (1, -1)],
              box("aim", "line", [0.008, 0.05, 0.59], [[f - .002, H + .1, 0], [f - .002, H + .5, 0]], mirror="x"), *[box(f"aimSide{s}", "line", [0.008, 0.35, 0.05], [f - .002, H + .3, s * .27], mirror="x") for s in (1, -1)],
              box("boardBack", "pole", [0.05, 0.5, 0.35], [f + .055, 3.2, 0], mirror="x"),
              box("bracket", "ring", [f - B - r, 0.06, 0.14], [(f + B + r) / 2, H - .03, 0], mirror="x"),
              lathe("ring", "ring", [[r, -.009], [r + .018, -.009], [r + .018, .009], [r, .009], [r, -.009]], [B, H, 0], sides=24, caps=False, mirror="x")]
    for j, ((ya, ra), (yb, rb)) in enumerate(zip(chain, chain[1:])):   # (its cords crossing from row to row)
        parts += [rod(f"cord{j}_{k}_{d}", "net", 0.005, P(ra, ya, k + .5 * (j % 2)), P(rb, yb, k + .5 * (j % 2) + d * .5), 3, mirror="x") for k in range(12) for d in (1, -1)]
    return item("Basketball court", "infrastructure",
        "an outdoor basketball court of the international size, 28 x 15 m in a run-off of 2 m: the free-throw lanes painted in, 4.9 m wide to the line at 5.8, the three-point line 6.75 m round each basket and straight along the sides, the centre circle, the small no-charge arcs under the baskets; each basket on a padded post behind the baseline, its arm reaching in to the clear board (1.8 x 1.05 m, the white aiming square), the orange ring 45 cm across at 3.05 m with its net",
        {"line": "#f4f4ee", "pole": "#30363b", "pad": "paint-blue", "steel": "steel",
         "board": "window-glass", "ring": "#e0611f", "net": "#f0f0ea"},
        parts, era="1950-2030") | {"colourways": {"blue": {"court": "#3a6b8c", "lane": "#274a66", "outer": "#4a7d58"}, "red": {"court": "#a8552f", "lane": "#7d3424", "outer": "#4a7d58"}, "green": {"court": "#4f7d5a", "lane": "#b5483a", "outer": "#3d4f5c"}}}


# ---- ATHLETICS ---------------------------------------------------------------------------------------------------------
def bend(id_, mat, cx, r1, r0, y0, y1, n=32, **k):
    """half a ring round (cx, 0), from +z over +x to -z (mirror="x" gives the other bend), lying from y0 to y1"""
    P = lambda q: [[cx + q * math.sin(math.pi * i / n), q * math.cos(math.pi * i / n)] for i in range(n + 1)]
    return plate(id_, mat, P(r1) + P(r0)[::-1], y1 - y0, [0, (y0 + y1) / 2, 0, 0, 90, 0], **k)


def running_track():
    # the standard track of 400 m: two straights of 84.39 m, two bends of 36.5 m to the kerb, eight lanes of 1.22; the home
    # straight at +z, run toward +x and drawn out at its start for the 110 m hurdles; the football pitch in the middle
    S, R, w, N, W = 84.39 / 2, 36.5, 1.22, 8, 0.05; O = R + N * w; far = -72.0; low = TOP / 2
    pitch = [p for p in football_pitch()["parts"] if p["id"] not in ("surround", "margin")]
    parts = [slab("ground", "grass", (-S - O - 5, S + O + 5), (-O - 7, O + 5), 0, low), *pitch,
             slab("straight", "track", (-S, S), (R, O), mirror="z"), bend("bend", "track", S, O, R, 0, TOP, mirror="x")]
    th = math.acos(R / O)                                       # (the start's run-out, up to where it leaves the bend)
    parts += [plate("chute", "track", [[-S - O * math.sin(th * i / 12), O * math.cos(th * i / 12)] for i in range(13)] + [[far, R], [far, O]], TOP, [0, TOP / 2, 0, 0, 90, 0]),
              # the ends inside the bends, laid with the track's own surface for the field events
              plate("endField", "track", [[57.0, -math.sqrt((R - .3) ** 2 - (57 - S) ** 2)]] + [[S + (R - .3) * math.cos(a), (R - .3) * math.sin(a)] for a in [math.acos((57 - S) / (R - .3)) * (i / 14 - 1) for i in range(1, 28)]] + [[57.0, math.sqrt((R - .3) ** 2 - (57 - S) ** 2)]], TOP, [0, TOP / 2, 0, 0, 90, 0], mirror="x"),
              slab("kerb", "kerb", (-S, S), (R - .05, R), 0, .09, mirror="z"), bend("kerbBend", "kerb", S, R, R - .05, 0, .09, mirror="x")]
    for k in range(1, N + 1):                                   # (the lane lines: each belongs to the lane inside it)
        r = R + w * k
        parts += [along_x(f"lane{k}", -S, S, r - W / 2, W, mirror="z"), bend(f"laneBend{k}", "line", S, r, r - W, TOP, TOP + LINE, mirror="x"), slab(f"laneChute{k}", "line", (far + .5, -S), (r - W, r), TOP, TOP + LINE + .002)]
    along = lambda k: R + (.3 if k == 0 else w * k + .2)         # (where a lane is measured: 30 cm from the kerb, 20 from a line)
    parts += [along_z("finish", R, O, S, W), along_z("start100", R, O, S - 100, W), along_z("start110", R, O, S - 110, W)]
    for k in range(N):                                          # (the staggered start of the 400 m: an outer lane starts as far ahead as its bends are longer)
        a = (4 * S + 2 * math.pi * along(k) - 400) / along(k); m = R + w * (k + .5)
        parts.append(box(f"start400_{k}", "line", [W, LINE + .004, w - .06], [S + m * math.sin(a), TOP + LINE / 2, m * math.cos(a), math.degrees(a), 0, 0]))
        if k: a2 = (2 * S + math.pi * along(k) - 200) / along(k); parts.append(box(f"start200_{k}", "green", [W, LINE + .004, w - .06], [-S - m * math.sin(a2), TOP + LINE / 2, -m * math.cos(a2), math.degrees(a2), 0, 0]))
    lanes, rows = [R + w * (k + .5) for k in range(N)], [S - 110 + 13.72 + 9.14 * i for i in range(10)]
    grid = lambda y, dx=0, dz=0: [[x + dx, y, z + dz] for x in rows for z in lanes]
    parts += [box("hurdleBar", "white", [.02, .07, 1.12], grid(1.03), when="hurdles"), box("hurdlePost", "steel", [.03, 1.0, .03], grid(.52, 0, -.5) + grid(.52, 0, .5), when="hurdles"), box("hurdleFoot", "steel", [.68, .04, .04], grid(TOP + .03, -.32, -.5) + grid(TOP + .03, -.32, .5), when="hurdles"),
              box("blockRail", "steel", [.9, .04, .06], [[S - 110.6, TOP + .025, z] for z in lanes]), *[box(f"blockPad{k}", "red", [.22, .12, .1], [[S - 110.45 - .35 * k, TOP + .09, z + (.1 if k else -.1)] for z in lanes]) for k in (0, 1)],
              rod("finishPost", "white", .03, [S, 0, R - .4], [S, 1.4, R - .4], 8), rod("finishPostOut", "white", .03, [S, 0, O + .4], [S, 1.4, O + .4], 8), box("clock", "dark", [.25, .8, 2.0], [S + 2, 1.2, R - 1.4, -25, 0, 0]), box("clockFace", "lamp", [.02, .4, 1.5], [S + 2 - .13 * math.cos(math.radians(25)), 1.25, R - 1.4 - .13 * math.sin(math.radians(25)), -25, 0, 0]), box("clockFoot", "steel", [.5, .8, .1], [[S + 2, .4, R - 1.4]])]
    # long jump beside the far straight: the run-up, the board, the pit of sand
    z = -O - 3.2
    parts += [slab("jumpRunway", "track", (-30, 14), (z - .61, z + .61)), *[along_x(f"jumpLine{s}", -30, 14, z + s * .64, W) for s in (1, -1)], box("jumpBoard", "white", [.2, .012, 1.2], [12, TOP + .004, z]), slab("pitSand", "sand", (15, 24), (z - 1.4, z + 1.4), 0, TOP), slab("pitEdge", "kerb", (14.9, 24.1), (z + 1.4, z + 1.5), 0, .07), slab("pitEdge2", "kerb", (14.9, 24.1), (z - 1.5, z - 1.4), 0, .07), slab("pitEnd", "kerb", (24, 24.1), (z - 1.4, z + 1.4), 0, .07)]
    # high jump in the end at +x; the cage for discus and hammer and the shot's circle in the other
    q = lambda d, a: [-64 + d * math.cos(math.radians(a)), d * math.sin(math.radians(a))]; cage = [q(4.6, a) for a in (62, 100, 140, 180, 220, 260, 298)]
    parts += [box("jumpMat", "blue", [4.0, .7, 6.0], [70, TOP + .35, 0]), rod("jumpUpright", "white", .035, [67.5, TOP, 2.02], [67.5, 2.6, 2.02], 8, mirror="z"), box("uprightFoot", "steel", [.5, .03, .3], [67.5, TOP + .015, 2.02], mirror="z"), box("barRest", "steel", [.06, .03, .1], [67.5, 1.985, 1.97], mirror="z"), rod("jumpBar", "red", .015, [67.5, 2.015, -2.0], [67.5, 2.015, 2.0], 8),
              *[lathe(f"{nm}Circle", "line", [[r, TOP], [r, TOP + .012], [r - .07, TOP + .012], [r - .07, TOP]], [x, 0, z0], sides=32, caps=False) for nm, r, x, z0 in (("discus", 1.32, -64, 0), ("shot", 1.14, -61, 22))], *[lathe(f"{nm}Floor", "concrete", [[0, TOP], [r, TOP], [r, TOP + .004], [0, TOP + .004]], [x, 0, z0], sides=32) for nm, r, x, z0 in (("discus", 1.25, -64, 0), ("shot", 1.07, -61, 22))], box("stopBoard", "white", [.12, .1, 1.2], [-59.8, TOP + .05, 22]),
              *[rod(f"cagePost{i}", "steel", .05, [p[0], 0, p[1]], [p[0], 6.0, p[1]], 8) for i, p in enumerate(cage)], *[rod(f"cageTop{i}", "steel", .03, [a[0], 5.95, a[1]], [b[0], 5.95, b[1]], 6) for i, (a, b) in enumerate(zip(cage, cage[1:]))], *[p for i, (a, b) in enumerate(zip(cage, cage[1:])) for p in net(f"cageNet{i}", "net", [a[0], .1, a[1]], [b[0], .1, b[1]], [b[0], 5.9, b[1]], [a[0], 5.9, a[1]], .5, r=.006)]]
    base = football_pitch()["materials"]
    return item("Running track", "infrastructure",
        "a running track of 400 m as laid since the 1960s in rubber: two straights of 84.39 m and two bends of 36.5 m radius, eight lanes of 1.22 m, the raised kerb inside; run against the clock, the finish at the end of the home straight (+z, toward +x), which is drawn out behind for the starts of the 100 m and of the 110 m hurdles; the staggered starts of 400 m (white) and 200 m (green); `hurdles` 1 ten rows of hurdles, 1.067 m high and 9.14 m apart, the starting blocks behind them. Inside a football pitch of 105 x 68 m and in the two ends the high jump, the shot's circle, the cage for discus and hammer; the long jump's run-up and sandpit beside the far straight",
        {**base, "track": "#b0503a", "kerb": "#d8d8d2", "white": "paint-white", "red": "paint-red", "blue": "paint-blue", "green": "#3f9a55", "dark": "#1f2224", "lamp": "lamp-amber", "sand": "#d9c08e", "concrete": "concrete"}, parts, params={"hurdles": 1}, era="1968-2030")


# ---- ICE HOCKEY --------------------------------------------------------------------------------------------------------
def ice_rink():
    # the international rink, 60 x 30 m, its corners round to 8.5 m: white boards 1.07 m high, glass over them; the lines lie in the ice
    X, Z, Rc, t, Hb, Hg = 30.0, 15.0, 8.5, .12, 1.07, 1.8; cx, cz = X - Rc, Z - Rc; G = X - 4.0
    def corner(r, sx, sz, n=10): return [[sx * (cx + r * math.cos(math.pi / 2 * i / n)), sz * (cz + r * math.sin(math.pi / 2 * i / n))] for i in range(n + 1)]
    sheet = corner(Rc, 1, 1) + corner(Rc, -1, 1)[::-1] + corner(Rc, -1, -1) + corner(Rc, 1, -1)[::-1]
    flat = lambda id_, mat, pts, y0, y1, **k: plate(id_, mat, pts, y1 - y0, [0, (y0 + y1) / 2, 0, 0, 90, 0], **k)
    def quarter(id_, mat, r1, r0, y0, y1, **k): return [flat(f"{id_}{'ab'[s < 0]}", mat, corner(r1, 1, s) + corner(r0, 1, s)[::-1], y0, y1, mirror="x", **k) for s in (1, -1)]
    def round_line(id_, x, z, r, w, mat, **k): return lathe(id_, mat, [[r, TOP], [r, TOP + LINE], [r - w, TOP + LINE], [r - w, TOP]], [x, 0, z], sides=40, caps=False, **k)
    disc = lambda id_, mat, r, at: lathe(id_, mat, [[0, TOP], [r, TOP], [r, TOP + LINE], [0, TOP + LINE]], at, sides=24)
    gl = cz + math.sqrt(Rc ** 2 - (G - cx) ** 2)                 # (how far the goal line runs, into the corners' curve)
    spots = [[sx * (G - 6.0), 0, sz * 7.0] for sx in (1, -1) for sz in (1, -1)]
    parts = [slab("floor", "floor", (-X - 3.5, X + 3.5), (-Z - 3.5, Z + 3.5), 0, .02), flat("ice", "ice", sheet, 0, TOP), slab("centreLine", "red", (-.15, .15), (-Z, Z), TOP, TOP + LINE), slab("blueLine", "blue", (X - 22.86 - .3, X - 22.86), (-Z, Z), TOP, TOP + LINE, mirror="x"), slab("goalLine", "red", (G - .025, G + .025), (-gl, gl), TOP, TOP + LINE, mirror="x"),
             round_line("centreCircle", 0, 0, 4.5, .05, "blue"), disc("centreSpot", "blue", .15, [0, .002, 0]), *[round_line(f"endCircle{i}", p[0], p[2], 4.5, .05, "red") for i, p in enumerate(spots)], disc("spots", "red", .3, spots + [[sx * (X - 22.86 - .3 - 1.5), 0, sz * 7.0] for sx in (1, -1) for sz in (1, -1)]),
             *[box(f"circleMark{k}", "red", [1.2, LINE, .05], [[p[0] + a, TOP + LINE / 2, p[2] + b] for p in spots]) for k, (a, b) in enumerate((a, b) for a in (-1.25, 1.25) for b in (-.45, .45))],
             plate("crease", "crease", [[G - 1.83 * math.sin(a), 1.83 * math.cos(a)] for a in [math.pi * i / 16 for i in range(17)]], LINE - .002, [0, TOP + LINE / 2 - .001, 0, 0, 90, 0], mirror="x"), arc_line("creaseLine", G, 0, 1.83, 90, 270, .05, 16, mirror="x") | {"material": "red"}]
    # the boards: along the sides with their gates, round the corners, across the ends; the yellow foot, the blue rail on top
    gates = {1: ((-12.0, -11.1), (-3.4, -2.5), (2.5, 3.4), (11.1, 12.0)), -1: ((-3.9, -3.0), (3.0, 3.9))}
    for s, gs in gates.items():
        cuts = [-cx, *[v for g in gs for v in g], cx]
        for i in range(0, len(cuts), 2):
            x0, x1 = cuts[i], cuts[i + 1]; z = lambda a, b: tuple(sorted((s * a, s * b)))
            parts += [slab(f"board{s}{i}", "board", (x0, x1), z(Z, Z + t), 0, Hb), slab(f"kick{s}{i}", "kick", (x0, x1), z(Z - .012, Z), TOP, .25), slab(f"rail{s}{i}", "blue", (x0, x1), z(Z - .01, Z + t + .02), Hb, Hb + .05)]
        for i, (x0, x1) in enumerate(gs):                       # (each gate standing open, swung out on its post)
            parts += [slab(f"gate{s}{i}", "board", (x0 - .07, x0 - .01), z(Z + t + .02, Z + t + .9), .12, Hb), slab(f"gateSill{s}{i}", "kick", (x0, x1), z(Z, Z + t), 0, .06)]
    parts += [*quarter("boardCorner", "board", Rc + t, Rc, 0, Hb), *quarter("kickCorner", "kick", Rc, Rc - .012, TOP, .25), *quarter("railCorner", "blue", Rc + t + .02, Rc - .01, Hb, Hb + .05), slab("boardEnd", "board", (X, X + t), (-cz, cz), 0, Hb, mirror="x"), slab("kickEnd", "kick", (X - .012, X), (-cz, cz), TOP, .25, mirror="x"), slab("railEnd", "blue", (X - .01, X + t + .02), (-cz, cz), Hb, Hb + .05, mirror="x")]
    g0, top = Hb + .05, Hb + .05 + Hg                           # the glass: right round but for the players' benches
    bench = 12.6
    parts += [*quarter("glassCorner", "glass", Rc + .07, Rc + .055, g0, top), slab("glassEnd", "glass", (X + .055, X + .07), (-cz, cz), g0, top, mirror="x"), slab("glassFar", "glass", (-cx, -8.2), (-Z - .07, -Z - .055), g0, top, mirror="x"), slab("glassNear", "glass", (bench, cx), (Z + .055, Z + .07), g0, top, mirror="x"),
              box("glassPostEnd", "steel", [.06, Hg, .04], [[sx * (X + .09), g0 + Hg / 2, z] for sx in (1, -1) for z in (-6.5, -3.9, -1.3, 1.3, 3.9, 6.5)]), box("glassPostSide", "steel", [.04, Hg, .06], [[sx * x, g0 + Hg / 2, sz * (Z + .09)] for sx in (1, -1) for sz, xs in ((1, (12.6, 14.8, 17.0, 19.2, 21.5)), (-1, (8.2, 10.4, 12.6, 14.8, 17.0, 19.2, 21.5))) for x in xs]),
              rod("glassPostCorner", "steel", .025, [0, g0 - .01, 0], [0, top, 0], 6, at=[[sx * (cx + (Rc + .09) * math.cos(math.radians(a))), 0, sz * (cz + (Rc + .09) * math.sin(math.radians(a)))] for sx in (1, -1) for sz in (1, -1) for a in (18, 36, 54, 72)])]
    # behind the boards: the teams' benches (+z), the penalty boxes with the timekeepers between them (-z)
    b0 = Z + t
    parts += [slab("benchFloor", "rubber", (1.6, bench), (b0, b0 + 2.4), 0, .06, mirror="x"), slab("bench", "wood", (4.2, bench - 2.0), (b0 + 1.35, b0 + 1.7), .44, .5, mirror="x"), box("benchLeg", "steel", [.06, .4, .3], [[s * x, .25, b0 + 1.52] for s in (1, -1) for x in (4.4, 6.5, 8.6, 10.4)]), slab("benchWall", "board", (1.6, bench), (b0 + 2.4, b0 + 2.48), 0, 1.2, mirror="x"), slab("benchEnd", "board", (1.52, 1.6), (b0 + .95, b0 + 2.48), 0, 1.2, mirror="x"), slab("benchGlass", "glass", (1.6, bench), (b0 + 2.43, b0 + 2.45), 1.2, 2.4, mirror="x"),
              slab("penaltyFloor", "rubber", (-8.0, 8.0), (-b0 - 1.9, -b0), 0, .06), slab("penaltyBench", "wood", (4.3, 7.6), (-b0 - 1.6, -b0 - 1.25), .44, .5, mirror="x"), box("penaltyLeg", "steel", [.06, .4, .3], [[s * x, .25, -b0 - 1.42] for s in (1, -1) for x in (4.5, 7.4)]), slab("penaltyWall", "board", (-8.08, 8.08), (-b0 - 1.98, -b0 - 1.9), 0, 1.2), slab("penaltySide", "board", (2.3, 2.38), (-b0 - 1.9, -b0 - .02), 0, 1.2, mirror="x"), slab("penaltyEnd", "board", (8.0, 8.08), (-b0 - 1.9, -b0 - .02), 0, 1.2, mirror="x"), slab("timeTable", "wood", (-2.3, 2.3), (-b0 - .5, -b0 - .03), .74, .78), box("timeChair", "blue", [.45, .45, .45], [[x, .28, -b0 - 1.1] for x in (-1.2, 0, 1.2)])]
    # the goals: 1.83 x 1.22 m, red pipe, the net on its rounded frame
    a, h, p, back, up = 1.83 / 2, 1.22, .03, G + 1.1, G + .5
    for s in (1, -1):
        parts += [rod(f"post{s}", "red", p, [G, TOP, s * (a + p)], [G, TOP + h + 2 * p, s * (a + p)], 10, mirror="x"), rod(f"topSide{s}", "white", .02, [G, TOP + h + p, s * (a + p)], [up, TOP + h + p, s * (a - .1)], 6, mirror="x"), rod(f"footSide{s}", "white", .025, [G, TOP + .03, s * (a + p)], [back, TOP + .03, s * (a - .15)], 6, mirror="x"), rod(f"backStay{s}", "white", .02, [up, TOP + h + p, s * (a - .1)], [back, TOP + .03, s * (a - .15)], 6, mirror="x"),
                  *net(f"goalSide{s}", "net", [G, TOP + .04, s * (a + p)], [back, TOP + .04, s * (a - .15)], [up, TOP + h + p, s * (a - .1)], [G, TOP + h + p, s * (a + p)], .1, r=.003, mirror="x")]
    parts += [rod("crossbar", "red", p, [G, TOP + h + p, -a - p], [G, TOP + h + p, a + p], 10, mirror="x"), rod("topBack", "white", .02, [up, TOP + h + p, -a + .1], [up, TOP + h + p, a - .1], 6, mirror="x"), rod("footBack", "white", .025, [back, TOP + .03, -a + .15], [back, TOP + .03, a - .15], 6, mirror="x"),
              *net("goalBack", "net", [back, TOP + .04, -a + .15], [back, TOP + .04, a - .15], [up, TOP + h + p, a - .1], [up, TOP + h + p, -a + .1], .1, r=.003, mirror="x"), *net("goalTop", "net", [G, TOP + h + p, -a], [G, TOP + h + p, a], [up, TOP + h + p, a - .1], [up, TOP + h + p, -a + .1], .1, r=.003, mirror="x")]
    return item("Ice-hockey rink", "infrastructure",
        "an ice-hockey rink of the international size, 60 x 30 m with corners round to 8.5 m: in the ice the red centre line, the two blue lines 22.86 m from the ends, the goal lines 4 m from them, the circle in the middle and the four by the goals, the red spots, the blue creases; the white boards 1.07 m high with their yellow foot and blue rail, and over them the glass, left out before the players' benches (+z); the penalty boxes with the timekeepers between them (-z), the gates to all of them standing open; the goals 1.83 x 1.22 m with their nets",
        {"ice": "#e6f0f4", "floor": "#7c7f80", "line": "#f4f4ee", "red": "#c4342c", "blue": "#2c56a0", "crease": "#a9cfe4", "board": "#eeeeea", "kick": "#e2b92e", "glass": "window-glass", "steel": "steel", "rubber": "#2b2d2f", "wood": "ash", "white": "paint-white", "net": "#eeeeea"},
        parts, era="1920-2030")


def write_all():
    for name, f in (("football-pitch", football_pitch), ("tennis-court", tennis_court), ("basketball-court", basketball_court), ("running-track", running_track), ("ice-rink", ice_rink)):
        write(f"modern/{GROUP}/{name}", f(), GROUP)
