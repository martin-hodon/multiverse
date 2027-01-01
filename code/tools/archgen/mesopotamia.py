"""MESOPOTAMIAN PIECES shared by the generators (2026-12-22, written for ishtar.py; for ur, samarra, a ziggurat or a palace
of Babylon, Nineveh or Persepolis's Babylonian-tiled kin):

  GLAZED BRICK as patterns (tiles family, one line each in assets/patterns/tiles.json, a rerun replaces it in place):
    "babylon brick" / "babylon brick light"   the lapis-blue (or turquoise) ground in courses of 33 x 8.5 cm bricks
    "babylon rosettes"                        a border of white ten-petalled rosettes with gold hearts between black,
                                              white and gold lines (a band 0.6 m deep); "babylon rosettes 2": two rows
                                              (the plinth of the Processional Way, 1.2 m)
    "babylon merlon"                          a stepped merlon's glaze, edged white and yellow (H: the step's height)
    "babylon tower edge"                      a buttress's face: blue, black and white lines down both edges (`whole`)
    "babylon <figure>[ left]"                 ONE relief figure to a plaque (see below): bull (the aurochs of Adad),
                                              dragon (the mushhushshu of Marduk), lion white / lion yellow (Ishtar's)
  RELIEF FIGURES as geometry -- a moulded-brick relief stands a few centimetres proud, so each figure is a `screen` cut to
  its own SILHOUETTE (the union of its body, far legs, horns, tail: `silhouette`), its face painted with its own pattern
  (`whole` + `align: part`, so the tile is the plaque):
    figure_part(kind, places, flip, t)        the screen part of one figure, placed at [[x, y, z, yaw], ...] (its foot's
                                              middle; yaw turns its face, local +z, out of the wall -- set it ON the face)
    plaque_rule(name, kind, flip)             its finish rule
    row_places(face, t0, t1, ys, n, ...)      plaques along a wall face (n to a row, evenly), several rows
  Merlons(mw, mh, t, step)                    STEPPED MERLONS, three-tier little ziggurats, by group: .rect(...) round a
                                              block's head, .run(...) along a line, .write(D, name, group) -> 3 box parts
  mudbrick_wall(D, name, x0, x1, z0, z1, h, towers)   a city wall's stretch of crude brick with towers and merlons
                                              (Babylon's Imgur-Enlil and Nemetti-Enlil, Khorsabad's, Ur's temenos)
  install(PAT)                                writes pattern dicts into tiles.json under the patterns lock

Figures face +x (to the viewer's right) unless `flip`; a pattern's u runs to the viewer's right on every face
(code/js/arch/finish.js: u = (n.z, -n.x)), so a `left` pattern goes with a flipped outline.
"""
import os, re, json, math, fcntl

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TILES = os.path.join(ROOT, "assets/patterns/tiles.json")
r4 = lambda v: round(v, 4)

BLUE, BLUE_D, TURQ, TURQ_D = "#1d4f9c", "#16397a", "#3f8fb4", "#2f7398"
GOLD, GOLD_D, TEAL, CREAM, CREAM_D, WHITE, BLACK = "#d8a13a", "#a8742a", "#2b8c88", "#efe6cc", "#cdbf98", "#f3efe2", "#1b1b22"
YELLOW, RED_MANE, ORANGE = "#e2b544", "#b5482c", "#c9772e"   # (the red manes, green now where the glaze has decayed: Koldewey -- drawn as made)


def pts(seq, dx=0.0, dy=0.0, s=1.0, flip=False):
    """the points moved to (dx, dy), scaled, mirrored; a third value 1 (a corner of a spline) kept"""
    return [[round(dx + (-q[0] if flip else q[0]) * s, 4), round(dy + q[1] * s, 4), *q[2:]] for q in seq]


def spline(seq, fill, **kw):
    return {"shape": "spline", "points": seq, "fill": fill, **kw}


# ---- the figures, in metres, facing +x, the feet at their y0 (drawn on the gate's 13 courses: ~1.08 m high) -----------
# THE AUROCHS of Adad: gold, its horns, hooves, back hair and tail tuft blue-green
BULL = [(-0.62, 0.20), (-0.30, 0.26), (0.05, 0.27), (0.27, 0.33), (0.44, 0.28), (0.56, 0.22), (0.66, 0.12), (0.73, -0.02), (0.73, -0.07, 1),
        (0.64, -0.09), (0.52, -0.06), (0.44, -0.18), (0.40, -0.30), (0.40, -0.47), (0.44, -0.52, 1), (0.33, -0.52, 1), (0.31, -0.36), (0.27, -0.24),
        (0.05, -0.22), (-0.30, -0.23), (-0.37, -0.30), (-0.38, -0.47), (-0.35, -0.52, 1), (-0.47, -0.52, 1), (-0.50, -0.36), (-0.58, -0.22),
        (-0.66, -0.04)]
BULL_FAR = [[(0.20, -0.2), (0.26, -0.47), (0.29, -0.52, 1), (0.19, -0.52, 1), (0.14, -0.3)], [(-0.50, -0.2), (-0.53, -0.47), (-0.51, -0.52, 1), (-0.62, -0.52, 1), (-0.61, -0.25)]]
BULL_HORN = [(0.50, 0.22), (0.55, 0.34), (0.64, 0.45), (0.72, 0.50, 1), (0.66, 0.40), (0.60, 0.27), (0.57, 0.20)]
BULL_TAIL = [(-0.63, 0.15), (-0.70, 0.02), (-0.72, -0.18), (-0.70, -0.30), (-0.68, -0.18), (-0.66, 0.02), (-0.61, 0.12)]
BULL_TUFT = [(-0.71, -0.26), (-0.76, -0.40), (-0.70, -0.46, 1), (-0.66, -0.38)]
HOOVES = [[(0.40, -0.45), (0.45, -0.45), (0.45, -0.52, 1), (0.33, -0.52, 1), (0.33, -0.45)], [(-0.38, -0.45), (-0.34, -0.45), (-0.35, -0.52, 1), (-0.47, -0.52, 1), (-0.48, -0.45)]]
BACK_HAIR = [(0.02, 0.26), (0.12, 0.31), (0.25, 0.36), (0.38, 0.33), (0.44, 0.26), (0.30, 0.27), (0.12, 0.24)]

# THE MUSHHUSHSHU of Marduk (rev. 2026-12-22 after the critic: it had read as a spotted dog): a slim scaly body, a LONG
# UPRIGHT SERPENT NECK and a flat snake's head with ONE STRAIGHT HORN laid back and a forked tongue, a lion's forelegs, an
# EAGLE's hind legs with splayed talons, the tail raised in a curve to a scorpion's sting
DRAGON = [(-0.42, 0.10), (-0.20, 0.13), (0.05, 0.12), (0.20, 0.15), (0.28, 0.25), (0.33, 0.38), (0.37, 0.50), (0.41, 0.58), (0.50, 0.625),
          (0.62, 0.615), (0.72, 0.59, 1), (0.66, 0.555), (0.54, 0.545), (0.47, 0.52), (0.45, 0.42), (0.42, 0.29), (0.39, 0.16), (0.37, 0.04),
          (0.37, -0.08), (0.38, -0.30), (0.39, -0.46), (0.45, -0.50), (0.46, -0.53, 1), (0.30, -0.53, 1), (0.30, -0.44), (0.28, -0.20),
          (0.20, -0.10), (-0.13, -0.09), (-0.19, -0.15), (-0.21, -0.27), (-0.235, -0.45), (-0.17, -0.495), (-0.06, -0.535, 1), (-0.18, -0.52),
          (-0.245, -0.51), (-0.33, -0.53), (-0.41, -0.54, 1), (-0.30, -0.50), (-0.275, -0.45), (-0.25, -0.27), (-0.33, -0.15), (-0.42, -0.06),
          (-0.45, 0.03)]
DRAGON_FAR = [[(0.24, -0.08), (0.24, -0.44), (0.28, -0.50), (0.28, -0.53, 1), (0.15, -0.53, 1), (0.16, -0.42), (0.15, -0.10)],
              [(-0.30, -0.10), (-0.33, -0.28), (-0.35, -0.46), (-0.28, -0.505), (-0.19, -0.535, 1), (-0.31, -0.525), (-0.45, -0.54, 1),
               (-0.37, -0.50), (-0.385, -0.30), (-0.40, -0.12)]]
DRAGON_CREST = [(0.41, 0.585), (0.36, 0.63), (0.31, 0.62, 1), (0.35, 0.58), (0.33, 0.55, 1), (0.38, 0.54)]   # (the tuft behind the head)
DRAGON_HORN = [(0.43, 0.60), (0.37, 0.70), (0.31, 0.79, 1), (0.40, 0.71), (0.48, 0.62)]
DRAGON_TONGUE = [(0.70, 0.578), (0.78, 0.582), (0.84, 0.605, 1), (0.80, 0.578), (0.84, 0.55, 1), (0.78, 0.568), (0.70, 0.565)]
DRAGON_TAIL = [(-0.42, 0.06), (-0.56, 0.05), (-0.69, 0.11), (-0.77, 0.24), (-0.78, 0.37), (-0.73, 0.47), (-0.70, 0.43), (-0.73, 0.36),
               (-0.72, 0.25), (-0.65, 0.16), (-0.53, 0.12), (-0.42, 0.13)]
STING = [(-0.73, 0.47), (-0.69, 0.53), (-0.62, 0.55), (-0.58, 0.51, 1), (-0.64, 0.51), (-0.70, 0.44)]
TALONS = [[(-0.10, -0.515), (-0.06, -0.535, 1), (-0.12, -0.535)], [(-0.16, -0.51), (-0.12, -0.54, 1), (-0.19, -0.535)],
          [(-0.35, -0.52), (-0.41, -0.54, 1), (-0.34, -0.535)], [(0.44, -0.50), (0.49, -0.535, 1), (0.44, -0.53)]]   # (long, spread: an eagle's)


def _inside(P, x, y):
    c = False
    for (ax, ay, *_), (bx, by, *_) in zip(P, P[1:] + P[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay): c = not c
    return c


# its scales: rows of small dots over the body and up the neck, kept off the legs and the head
SCALES = [(r4(-0.40 + 0.034 * i + (0.017 if j % 2 else 0)), r4(-0.075 + 0.03 * j)) for j in range(22) for i in range(26)]
SCALES = [q for q in SCALES if _inside(DRAGON, *q) and q[1] > -0.07 and q[1] < 0.50 and (q[1] < 0.11 or q[0] > 0.27)]


# THE LION of the Processional Way (Koldewey: ~2 m long, 46 moulded bricks in 11 courses -- ~1.1 m high): striding, the
# near foreleg forward, jaws open, the mane a ruff of locks over neck, shoulder and belly, the tail raised in an S
LION = [(-0.78, 0.22), (-0.70, 0.27), (-0.45, 0.24), (-0.10, 0.23), (0.12, 0.28), (0.32, 0.37), (0.50, 0.43), (0.60, 0.44), (0.66, 0.42),
        (0.76, 0.38), (0.88, 0.32), (0.96, 0.28, 1), (0.95, 0.22), (0.88, 0.20), (0.78, 0.17, 1), (0.90, 0.10), (0.92, 0.07, 1), (0.84, 0.04), (0.74, 0.03), (0.66, -0.04),
        (0.62, -0.16), (0.68, -0.30), (0.75, -0.47), (0.83, -0.55, 1), (0.63, -0.55, 1), (0.60, -0.46), (0.52, -0.27), (0.44, -0.18),
        (0.20, -0.17), (-0.30, -0.15), (-0.42, -0.26), (-0.49, -0.46), (-0.45, -0.55, 1), (-0.63, -0.55, 1), (-0.66, -0.44), (-0.68, -0.24),
        (-0.76, -0.06), (-0.80, 0.10)]
LION_FAR = [[(0.46, -0.16), (0.45, -0.45), (0.50, -0.55, 1), (0.33, -0.55, 1), (0.34, -0.42), (0.34, -0.16)],
            [(-0.26, -0.15), (-0.22, -0.45), (-0.17, -0.55, 1), (-0.35, -0.55, 1), (-0.37, -0.42), (-0.40, -0.18)]]
LION_MANE = [(0.08, 0.27), (0.22, 0.36), (0.36, 0.44), (0.50, 0.48), (0.60, 0.45), (0.66, 0.36), (0.70, 0.22), (0.68, 0.06), (0.62, -0.08),
             (0.58, -0.20), (0.50, -0.26), (0.42, -0.20), (0.38, -0.12), (0.30, -0.18), (0.26, -0.06), (0.18, -0.02), (0.20, 0.08), (0.10, 0.10),
             (0.14, 0.18)]
LION_TAIL = [(-0.77, 0.23), (-0.84, 0.20), (-0.91, 0.22), (-0.95, 0.30), (-0.94, 0.40), (-0.89, 0.47), (-0.86, 0.51, 1), (-0.88, 0.44),
             (-0.91, 0.39), (-0.91, 0.31), (-0.88, 0.26), (-0.83, 0.245), (-0.77, 0.20)]                  # (an S: down and back, up, the tip turned)
LION_TUFT = [(-0.88, 0.48), (-0.93, 0.56), (-0.87, 0.61, 1), (-0.83, 0.50)]
LION_MOUTH = [(0.95, 0.225), (0.78, 0.165), (0.905, 0.095)]                                              # the open jaws (the snarl)
LION_EAR = [(0.62, 0.42), (0.63, 0.49, 1), (0.69, 0.42)]


def bull(cx=0.0, cy=0.0, flip=False, s=1.0):
    P = lambda q: pts(q, cx, cy, s, flip)
    L = [spline(P(q), GOLD_D) for q in BULL_FAR]
    L += [spline(P(BULL_TAIL), GOLD_D), spline(P(BULL), GOLD, vary=0.04, seed=3), spline(P(BULL_HORN), TEAL), spline(P(BULL_TUFT), TEAL), spline(P(BACK_HAIR), TEAL)]
    L += [spline(P(q), TEAL) for q in HOOVES]
    L += [{"shape": "circle", "r": r4(0.025 * s), "fill": WHITE, "at": P([(0.6, 0.1)])[0][:2]},
          {"shape": "circle", "r": r4(0.012 * s), "fill": BLACK, "at": P([(0.605, 0.1)])[0][:2]},
          {"shape": "spline", "points": P([(0.30, 0.18), (0.36, -0.08), (0.30, -0.20)]), "closed": False, "stroke": GOLD_D, "line": r4(0.014 * s)},
          {"shape": "spline", "points": P([(-0.45, 0.17), (-0.52, -0.05), (-0.46, -0.20)]), "closed": False, "stroke": GOLD_D, "line": r4(0.014 * s)}]
    return L


def dragon(cx=0.0, cy=0.0, flip=False, s=1.0):
    P = lambda q: pts(q, cx, cy, s, flip)
    ln = lambda q, c, w: {"shape": "spline", "points": P(q), "closed": False, "stroke": c, "line": r4(w * s)}
    L = [spline(P(q), CREAM_D) for q in DRAGON_FAR]
    L += [spline(P(DRAGON_TAIL), CREAM, vary=0.03, seed=4), spline(P(STING), GOLD), spline(P(DRAGON_TONGUE), "#b8402e"),
          spline(P(DRAGON), CREAM, vary=0.03, seed=5),
          {"shape": "circle", "r": r4(0.013 * s), "fill": CREAM_D, "at": [q[:2] for q in P(SCALES)]},           # the scales: each a dark
          {"shape": "circle", "r": r4(0.013 * s), "fill": CREAM, "at": [q[:2] for q in P([(x, y + 0.007) for x, y in SCALES])]},   # crescent under a light one
          spline(P(DRAGON_HORN), GOLD), spline(P(DRAGON_CREST), GOLD)]
    L += [spline(P(q), GOLD) for q in TALONS]
    L += [ln([(0.52, 0.565), (0.68, 0.578)], GOLD_D, 0.01),                                          # the mouth
          {"shape": "circle", "r": r4(0.016 * s), "fill": BLACK, "at": P([(0.56, 0.595)])[0][:2]},
          ln([(0.30, -0.10), (0.33, 0.02), (0.36, 0.12)], GOLD_D, 0.012),                             # the lion's shoulder
          ln([(-0.20, -0.14), (-0.27, -0.02), (-0.38, 0.02)], GOLD_D, 0.012),                        # the eagle's thigh
          ln([(-0.235, -0.30), (-0.265, -0.29), (-0.24, -0.36), (-0.27, -0.35), (-0.245, -0.42)], GOLD_D, 0.007)]   # its scaled shank
    return L


def _tufts(poly, color, shade, step=0.065, L=0.10, w=0.05, seed=0):
    """A MANE OF LOCKS: a scallop-edged tuft at every point of a grid inside `poly`, each a teardrop hanging down and back,
    drawn top row first so each row overlaps the one above (a Babylonian lion's mane in rows of locks)"""
    out = []
    xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
    j = 0; y = max(ys) - step * .3
    while y > min(ys):
        x = min(xs) + (step / 2 if j % 2 else 0)
        while x < max(xs):
            if _inside(poly, x, y):
                dx, dy = -0.45 * L, -0.9 * L                    # (hanging down, a little back)
                out.append(spline([(r4(x - w / 2), r4(y + .01)), (r4(x + w / 2), r4(y + .01)), (r4(x + dx * .55 + w * .2), r4(y + dy * .6)),
                                   (r4(x + dx), r4(y + dy), 1), (r4(x + dx * .55 - w * .35), r4(y + dy * .5))], color if (j + int(x * 50)) % 3 else shade))
            x += step
        y -= step * .8; j += 1
    return out


def lion(cx=0.0, cy=0.0, flip=False, s=1.0, body=WHITE, mane=YELLOW):
    """the lion: white with a yellow mane, or yellow with a red one"""
    P = lambda q: pts(q, cx, cy, s, flip)
    ln = lambda q, c, w: {"shape": "spline", "points": P(q), "closed": False, "stroke": c, "line": r4(w * s)}
    shade = "#cfc6ad" if body == WHITE else "#b98d2c"
    mshade = "#c89a2c" if mane == YELLOW else "#8a3320"
    L = [spline(P(q), shade) for q in LION_FAR]
    L += [spline(P(LION_TAIL), body), spline(P(LION_TUFT), mane), spline(P(LION_MOUTH), "#6e2219"), spline(P(LION), body, vary=0.03, seed=11),
          spline(P(LION_MANE), mshade)]
    for t in _tufts([q[:2] for q in LION_MANE], mane, mshade):
        L.append({**t, "points": P(t["points"])})
    L += [spline(P(LION_EAR), shade),
          spline(P([(0.90, 0.205), (0.915, 0.165, 1), (0.93, 0.21)]), WHITE), spline(P([(0.86, 0.12), (0.875, 0.155, 1), (0.89, 0.115)]), WHITE),   # fangs
          ln([(0.80, 0.17), (0.87, 0.16)], "#b8402e", 0.025),                                       # the tongue
          {"shape": "circle", "r": r4(0.022 * s), "fill": WHITE, "at": P([(0.77, 0.33)])[0][:2]},
          {"shape": "circle", "r": r4(0.012 * s), "fill": BLACK, "at": P([(0.775, 0.33)])[0][:2]},
          ln([(0.88, 0.30), (0.81, 0.27), (0.86, 0.23)], shade, 0.012),                             # the snarl's wrinkles
          ln([(0.84, 0.33), (0.80, 0.30)], shade, 0.01),
          ln([(-0.40, 0.16), (-0.52, -0.02), (-0.46, -0.20)], shade, 0.014),                       # the haunch
          ln([(0.0, -0.12), (0.12, -0.04), (0.24, -0.12)], shade, 0.01)]                           # the ribs
    L += [ln([(x, -0.55), (x + 0.03, -0.51)], BLACK, 0.008) for x in (0.66, 0.71, 0.76, -0.60, -0.55, -0.50)]   # claws
    return L


# the shapes each figure's silhouette is the union of (fills only: lines and dots lie inside)
FIGURES = {
    "bull": (lambda: [BULL, BULL_HORN, BULL_TAIL, BULL_TUFT, BACK_HAIR, *BULL_FAR, *HOOVES], bull, {}),
    "dragon": (lambda: [DRAGON, DRAGON_CREST, DRAGON_HORN, DRAGON_TONGUE, DRAGON_TAIL, STING, *DRAGON_FAR, *TALONS], dragon, {}),
    "lion white": (lambda: [LION, LION_MANE, LION_TAIL, LION_TUFT, LION_EAR, LION_MOUTH, *LION_FAR], lion, {"body": WHITE, "mane": YELLOW}),
    "lion yellow": (lambda: [LION, LION_MANE, LION_TAIL, LION_TUFT, LION_EAR, LION_MOUTH, *LION_FAR], lion, {"body": YELLOW, "mane": RED_MANE}),
}


# ---- a silhouette: the outer outline of a union of polygons --------------------------------------------------------
def _fill(polys, cell, x0, y0, nx, ny):
    """scanline fill of every polygon into a grid (row-major, 1 = inside), cell centres tested"""
    g = [bytearray(nx) for _ in range(ny)]
    for poly in polys:
        P = [(q[0], q[1]) for q in poly]
        for j in range(ny):
            y = y0 + (j + .5) * cell
            xs = []
            for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
                if (ay <= y < by) or (by <= y < ay): xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                i0 = max(0, math.ceil((a - x0) / cell - .5)); i1 = min(nx - 1, math.floor((b - x0) / cell - .5))
                for i in range(i0, i1 + 1): g[j][i] = 1
    return g


def _dilate(g, r):
    ny, nx = len(g), len(g[0]); out = [bytearray(nx) for _ in range(ny)]
    for j in range(ny):
        for i in range(nx):
            if g[j][i]:
                for dj in range(-r, r + 1):
                    for di in range(-r, r + 1):
                        if 0 <= j + dj < ny and 0 <= i + di < nx: out[j + dj][i + di] = 1
    return out


def _erode(g, r):
    ny, nx = len(g), len(g[0])
    inv = [bytearray(0 if v else 1 for v in row) for row in g]
    d = _dilate(inv, r)
    return [bytearray(0 if v else 1 for v in row) for row in d]


def _trace(g):
    """the outer boundary of the filled cells as a polygon of cell CORNERS (counter-clockwise, y up): every edge between a
    filled cell and an empty one, directed with the filled side on its left, chained from the lowest row's first cell"""
    ny, nx = len(g), len(g[0])
    F = lambda i, j: 0 <= i < nx and 0 <= j < ny and g[j][i]
    nxt = {}
    for j in range(ny):
        for i in range(nx):
            if not g[j][i]: continue
            if not F(i, j - 1): nxt.setdefault((i, j), []).append((i + 1, j))
            if not F(i + 1, j): nxt.setdefault((i + 1, j), []).append((i + 1, j + 1))
            if not F(i, j + 1): nxt.setdefault((i + 1, j + 1), []).append((i, j + 1))
            if not F(i - 1, j): nxt.setdefault((i, j + 1), []).append((i, j))
    j0 = next(j for j in range(ny) if any(g[j])); i0 = next(i for i in range(nx) if g[j0][i])
    start = (i0, j0); out = [start]; cur = (i0 + 1, j0); prev = start
    while cur != start:
        out.append(cur)
        cands = nxt[cur]
        if len(cands) > 1:                          # (a pinch: turn right, keeping the ring outside the touch)
            dx, dy = cur[0] - prev[0], cur[1] - prev[1]
            cands = sorted(cands, key=lambda q: -((q[0] - cur[0]) * dy - (q[1] - cur[1]) * dx))
        prev, cur = cur, cands[0]
        if len(nxt[prev]) > 1: nxt[prev].remove(cur)
    poly = []
    for k, p in enumerate(out):
        a, b = out[k - 1], out[(k + 1) % len(out)]
        if (p[0] - a[0], p[1] - a[1]) != (b[0] - p[0], b[1] - p[1]): poly.append(p)
    return poly


def _rdp(P, eps):
    if len(P) < 3: return P
    a, b = P[0], P[-1]; L = math.dist(a, b) or 1e-9; k, dm = 0, -1.0
    for i in range(1, len(P) - 1):
        q = P[i]; dd = abs((b[0] - a[0]) * (a[1] - q[1]) - (a[0] - q[0]) * (b[1] - a[1])) / L
        if dd > dm: k, dm = i, dd
    if dm <= eps: return [a, b]
    return _rdp(P[:k + 1], eps)[:-1] + _rdp(P[k:], eps)


def silhouette(polys, cell=0.01, grow=0.012, eps=0.025):
    """THE OUTLINE ROUND A UNION OF POLYGONS [[x, y], ...] (a figure's body, legs, horns, tail), `grow` metres out from
    it (a relief's bevelled edge; it also closes the narrow gaps between a tail and a leg), simplified to within `eps`:
    a simple counter-clockwise polygon of a few dozen points for a `screen`. Pure python: a scanline raster, closed, then
    the boundary walked and thinned (Ramer-Douglas-Peucker)."""
    xs = [q[0] for p in polys for q in p]; ys = [q[1] for p in polys for q in p]
    pad = grow + 3 * cell
    x0, y0 = min(xs) - pad, min(ys) - pad
    nx, ny = int((max(xs) + pad - x0) / cell) + 1, int((max(ys) + pad - y0) / cell) + 1
    g = _fill(polys, cell, x0, y0, nx, ny)
    r = max(1, round(grow / cell)); c = r + 2
    g = _erode(_dilate(g, c), c - r)                # closed (gaps under `2c` cells filled), then grown by r
    ring = [(x0 + i * cell, y0 + j * cell) for i, j in _trace(g)]
    # (thin it as two chains from its two farthest-apart corners, so the closing point is not special)
    k = max(range(len(ring)), key=lambda i: ring[i][0])
    ring = ring[k:] + ring[:k]
    m = min(range(len(ring)), key=lambda i: ring[i][0])
    out = _rdp(ring[:m + 1], eps)[:-1] + _rdp(ring[m:] + ring[:1], eps)[:-1]
    return [[r4(x), r4(y)] for x, y in out]


_SIL = {}
FINE, COARSE = 0.025, 0.045                 # the outlines' tolerance: near the eye, and high up or far off (cheaper plaques)


def figure(kind, eps=FINE):
    """(outline, (w, h), foot) of a figure: its silhouette with its foot at y 0, centred on x 0 -- and the painted figure's
    offset in that frame. A coarser `eps` keeps the fine outline's frame (its extreme points are kept: the outline is
    thinned as two chains between its leftmost and rightmost points), so the same pattern lies on both."""
    if (kind, eps) not in _SIL:
        shapes, _, _ = FIGURES[kind]
        fine = silhouette([[(q[0], q[1]) for q in p] for p in shapes()], eps=FINE)
        out = fine if eps == FINE else silhouette([[(q[0], q[1]) for q in p] for p in shapes()], eps=eps)
        xs = [p[0] for p in fine]; ys = [p[1] for p in fine]
        cx, fy = (min(xs) + max(xs)) / 2, min(ys)
        _SIL[kind, eps] = ([[r4(x - cx), r4(max(0.0, y - fy))] for x, y in out], (r4(max(xs) - min(xs)), r4(max(ys) - min(ys))), (-cx, -fy))
    return _SIL[kind, eps]


def figure_pattern(kind, flip=False, ground=BLUE):
    """ONE FIGURE TO A TILE the size of its plaque (its silhouette's box), the figure drawn where the outline lies and the
    tile's middle the box's middle, so `whole` + `align: part` lay it on the plaque exactly"""
    out, (w, h), (dx, dy) = figure(kind)
    _, draw, kw = FIGURES[kind]
    # (the tile's frame: x 0 the box's middle, y 0 its middle; the outline's frame: x 0 the middle, y 0 the foot)
    ox, oy = dx, dy - h / 2
    if flip: ox = -dx
    about = {"bull": "the AUROCHS of Adad (gold, blue-green horns, hooves and hair)",
             "dragon": "the MUSHHUSHSHU of Marduk (cream, scaled, horned serpent's head, lion's forelegs, eagle's talons, a scorpion's sting)",
             "lion white": "a LION of Ishtar, white with a yellow mane, jaws open",
             "lion yellow": "a LION of Ishtar, yellow with its red mane (gone green on many found), jaws open"}[kind]
    return {"size": [w, h], "res": 512, "ground": 0, "palette": "glazed-blue",
            "_about": f"ONE moulded-brick relief figure of Nebuchadnezzar's Babylon (mesopotamia.py): {about}, walking "
                      f"{'left' if flip else 'right'}, on the glaze's blue -- a tile the size of the figure's plaque (lay it with `whole` and `align: part`)",
            "layers": [{"shape": "rect", "w": w, "h": h, "fill": ground}] + draw(ox, oy, flip, **kw)}


def figure_part(kind, places, flip=False, t=0.05, about=None, eps=FINE):
    """the figure's relief plaque: a `screen` of its silhouette `t` proud, its back on the face it is set at (places:
    [x, y, z, yaw], the foot's middle ON the wall face, yaw turning local +z out of it)"""
    out = figure(kind, eps)[0]
    if flip: out = [[-x, y] for x, y in reversed(out)]
    d = {"type": "screen", "outline": out, "t": t, "at": [[r4(p[0] + t * math.sin(p[3])), r4(p[1]), r4(p[2] + t * math.cos(p[3])), r4(p[3])] for p in places]}
    if about: d["_about"] = about
    return d


def pattern_name(kind, flip):
    return f"babylon {kind}{' left' if flip else ''}"


def plaque_rule(parts, kind, flip):
    return {"parts": parts, "pattern": "tiles/" + pattern_name(kind, flip), "whole": True, "align": "part",
            "_about": "each plaque painted with its own figure"}


FACE = {"+z": (0.0, 1.0), "-z": (0.0, -1.0), "+x": (1.0, 0.0), "-x": (-1.0, 0.0)}      # (a face's outward normal on the plan)


def face_yaw(side):
    """the yaw that turns a plaque's face (local +z) toward a face's outward side: "+z", "-z", "+x" or "-x"."""
    nx, nz = FACE[side]
    return math.atan2(nx, nz)


def row_places(side, face, t0, t1, ys, n, margin=0.0):
    """plaques along a wall face: `side` its outward way ("+z", "-z", "+x", "-x"), `face` its plane's coordinate (z for
    +-z, x for +-x), t0..t1 its extent along the face (x for +-z, z for +-x), `n` figures to a row evenly spaced, one row
    at each foot height in `ys`: [[x, y, z, yaw], ...]"""
    yaw = face_yaw(side); out = []
    for y in ys:
        for k in range(n):
            t = t0 + margin + (t1 - t0 - 2 * margin) * (k + .5) / n
            out.append([t, y, face, yaw] if side[1] == "z" else [face, y, t, yaw])
    return [[r4(a), r4(b), r4(c), r4(d)] for a, b, c, d in out]


def walks_right(side, toward):
    """does a figure on a face looking `side` that walks toward larger t (toward = +1) or smaller (-1) walk to the
    viewer's right? (u, the viewer's right, is (n.z, -n.x): +x on a face looking +z, -x looking -z, -z looking +x,
    +z looking -x)"""
    right = {"+z": 1, "-z": -1, "+x": -1, "-x": 1}[side]
    return right * toward > 0


# ---- the patterns ----------------------------------------------------------------------------------------------------
def bricks(W, H, fill=BLUE, vary=0.1):
    """the glaze in courses of 33 x 8.5 cm bricks, each its own tone, bitumen-dark joints"""
    nx, ny = round(W / 0.33), round(H / 0.085)
    return [{"shape": "rect", "w": r4(W / nx - 0.006), "h": r4(H / ny - 0.006), "fill": fill, "vary": vary, "seed": 7, "grid": {"n": [nx, ny], "offset": 0.5}}]


def rosette_band(y, n, W, r=0.2, ground=BLUE_D):
    """a band of rosettes `n` across the tile, between thin black-white-gold lines"""
    L = [{"shape": "rect", "w": W, "h": r4(r * 2.6), "fill": ground, "at": [0, y]},
         {"shape": "rect", "w": W, "h": 0.03, "fill": GOLD, "at": [[0, r4(y + r * 1.3)], [0, r4(y - r * 1.3)]]},
         {"shape": "rect", "w": W, "h": 0.02, "fill": WHITE, "at": [[0, r4(y + r * 1.3 - 0.03)], [0, r4(y - r * 1.3 + 0.03)]]}]
    xs = [[r4(-W / 2 + W * (k + .5) / n), y] for k in range(n)]
    L += [{"shape": "petals", "n": 10, "r": r, "inner": r4(r * .3), "w": r4(r * .38), "fill": WHITE, "at": xs},
          {"shape": "circle", "r": r4(r * .3), "fill": GOLD, "at": xs}, {"shape": "circle", "r": r4(r * .12), "fill": GOLD_D, "at": xs}]
    return L


def inscription(W=2.0, H=3.4, line=0.085, seed=575):
    """NEBUCHADNEZZAR'S BUILDING INSCRIPTION as a panel (the one set up beside the gate in Berlin): lines of white cuneiform
    -- horizontal and upright wedges and corner wedges (Winkelhaken), sign groups with gaps -- between ruled lines on the
    blue glaze, in a white and yellow frame. Not a reading: a texture of the script, W x H."""
    import random
    R = random.Random(seed)
    hh, hv, hw, tails_h, tails_v, rules = [], [], [], [], [], []
    y = H / 2 - 0.16
    while y > -H / 2 + 0.16:
        rules.append([0, r4(y - line / 2)])
        x = -W / 2 + 0.16
        while x < W / 2 - 0.2:
            for _ in range(R.randint(2, 5)):                         # (a sign: a few wedges)
                k = R.random()
                if k < 0.5: hh.append([r4(x), r4(y + R.uniform(-.012, .012))]); tails_h.append([r4(x + 0.022), r4(y)]); x += 0.03
                elif k < 0.8: hv.append([r4(x), r4(y + 0.018)]); tails_v.append([r4(x), r4(y - 0.004)]); x += 0.018
                else: hw.append([r4(x), r4(y)]); x += 0.022
            x += R.uniform(0.03, 0.06)
        y -= line
    head = 0.016
    return {"size": [W, H], "res": 1024, "ground": 0, "palette": "glazed-blue",
            "_about": "the building inscription of the Ishtar Gate (Nebuchadnezzar II; mesopotamia.py): white cuneiform in ruled lines on the blue glaze, a white and yellow frame -- a texture of the script, not a reading (lay it with `whole` + `align: part`)",
            "layers": [{"shape": "rect", "w": W, "h": H, "fill": BLUE_D}] + bricks(W, H, vary=0.06)
                      + [{"shape": "rect", "w": r4(W - 0.3), "h": 0.004, "fill": TURQ, "at": rules},
                         {"shape": "points", "points": [[-head, head * .6], [-head, -head * .6], [head * .5, 0]], "fill": WHITE, "at": hh},
                         {"shape": "rect", "w": 0.03, "h": 0.005, "fill": WHITE, "at": tails_h},
                         {"shape": "points", "points": [[-head * .6, head], [head * .6, head], [0, -head * .5]], "fill": WHITE, "at": hv},
                         {"shape": "rect", "w": 0.005, "h": 0.03, "fill": WHITE, "at": tails_v},
                         {"shape": "points", "points": [[-head * .8, 0], [head * .6, head * .9], [head * .2, 0], [head * .6, -head * .9]], "fill": WHITE, "at": hw},
                         {"shape": "frame", "w": W, "h": H, "t": 0.1, "fill": GOLD},
                         {"shape": "frame", "w": r4(W - 0.14), "h": r4(H - 0.14), "t": 0.04, "fill": WHITE}]}


def patterns():
    """every Mesopotamian glazed-brick pattern, by name (tiles family)"""
    PAT = {}
    PAT["babylon brick"] = {"size": [1.32, 0.68], "res": 512, "ground": 0, "palette": "glazed-blue",
                            "_about": "Babylon's glazed brick (Nebuchadnezzar II; mesopotamia.py): lapis blue, each brick its own tone, the joints dark",
                            "layers": [{"shape": "rect", "w": 1.32, "h": 0.68, "fill": BLUE_D}] + bricks(1.32, 0.68)}
    PAT["babylon brick light"] = {"size": [1.32, 0.68], "res": 512, "ground": 0, "palette": "glazed-blue",
                                  "_about": "Babylon's glazed brick in the LIGHT blue (turquoise) ground of the Processional Way's lion panels",
                                  "layers": [{"shape": "rect", "w": 1.32, "h": 0.68, "fill": TURQ_D}] + bricks(1.32, 0.68, TURQ)}
    PAT["babylon rosettes"] = {"size": [1.2, 0.6], "res": 512, "ground": 0, "palette": "glazed-blue",
                               "_about": "Babylon's border of white ten-petalled rosettes with gold hearts, between black, white and gold lines (a band 0.6 m deep)",
                               "layers": [{"shape": "rect", "w": 1.2, "h": 0.6, "fill": BLACK}] + rosette_band(0, 3, 1.2, r=0.17)}
    PAT["babylon rosettes 2"] = {"size": [1.2, 1.2], "res": 512, "ground": 0, "palette": "glazed-blue",
                                 "_about": "two rows of Babylon's rosettes (the Processional Way's plinth, Koldewey: 'rows of broad-leaved rosettes'), 1.2 m deep",
                                 "layers": [{"shape": "rect", "w": 1.2, "h": 1.2, "fill": BLACK}] + rosette_band(0.3, 3, 1.2, r=0.17) + rosette_band(-0.3, 3, 1.2, r=0.17)}
    PAT["babylon merlon"] = {"size": [1.32, "H"], "params": {"H": 1.25}, "res": 256, "ground": 0, "palette": "glazed-blue",
                             "_about": "a stepped merlon's glaze: blue, edged along its top with a white and a yellow line (the finish gives H, the step's height: align it to the part)",
                             "layers": [{"shape": "rect", "w": 1.32, "h": "H", "fill": BLUE_D}] + bricks(1.32, 1.275)
                                       + [{"shape": "rect", "w": 1.32, "h": 0.05, "fill": GOLD, "at": [0, "H / 2 - 0.025"]},
                                          {"shape": "rect", "w": 1.32, "h": 0.045, "fill": WHITE, "at": [0, "H / 2 - 0.0725"]}]}
    PAT["babylon tower edge"] = {"size": [3.0, 0.68], "res": 512, "ground": 0, "palette": "glazed-blue",
                                 "_about": "a buttress tower's face on the Processional Way: dark blue, a thin black line down each edge dividing the frieze into panels (Koldewey's black and white lines: the white left out, it read as a seam); `whole`, one tile across a face",
                                 "layers": [{"shape": "rect", "w": 3.0, "h": 0.68, "fill": BLUE_D}] + bricks(3.0, 0.68)
                                           + [{"shape": "rect", "w": 0.05, "h": 0.68, "fill": BLACK, "at": [[-1.475, 0], [1.475, 0]]}]}
    PAT["babylon archivolt"] = {"size": [0.5, 0.5], "res": 256, "ground": 0, "palette": "glazed-blue",
                                "_about": "an arch's border: small white rosettes with gold hearts close-set on black (the same every way, so it follows the curve)",
                                "layers": [{"shape": "rect", "w": 0.5, "h": 0.5, "fill": BLACK}]
                                          + [{"shape": "petals", "n": 8, "r": 0.1, "inner": 0.03, "w": 0.04, "fill": WHITE, "at": [[-0.125, -0.125], [0.125, 0.125]]},
                                             {"shape": "circle", "r": 0.03, "fill": GOLD, "at": [[-0.125, -0.125], [0.125, 0.125]]},
                                             {"shape": "circle", "r": 0.025, "fill": GOLD, "at": [[0.125, -0.125], [-0.125, 0.125]]}]}
    PAT["babylon inscription"] = inscription()
    PAT["babylon edge yellow"] = {"size": [1.0, 1.0], "res": 64, "ground": 0, "palette": "glazed-blue", "_about": "a plain yellow glaze (an arch's edging)",
                                  "layers": [{"shape": "rect", "w": 1.0, "h": 1.0, "fill": GOLD, "vary": 0.04}]}
    PAT["babylon edge white"] = {"size": [1.0, 1.0], "res": 64, "ground": 0, "palette": "glazed-blue", "_about": "a plain white glaze (an arch's edging)",
                                 "layers": [{"shape": "rect", "w": 1.0, "h": 1.0, "fill": WHITE, "vary": 0.03}]}
    PAT["babylon lion plinth edge"] = {"size": [1.2, 0.12], "res": 256, "ground": 0, "palette": "glazed-blue",
                                       "_about": "the orange-yellow line under the Processional Way's lions",
                                       "layers": [{"shape": "rect", "w": 1.2, "h": 0.12, "fill": ORANGE, "vary": 0.05}]}
    for kind in FIGURES:
        for flip in (False, True):
            PAT[pattern_name(kind, flip)] = figure_pattern(kind, flip, ground=TURQ if kind.startswith("lion") else BLUE)
    return PAT


def install(PAT=None, drop=()):
    """the patterns into tiles.json (one line each, replaced in place) under the patterns lock; `drop`: names to remove"""
    PAT = PAT or patterns()
    lock = open("/home/martin/store/apps/multiverse/temp/patterns.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        s = open(TILES).read()
        for k in drop:
            s = re.sub(r'\n    ' + re.escape(json.dumps(k)) + r': .*?,?$', "", s, flags=re.M)
        s = re.sub(r',(\n  \}\n\})', r'\1', s)
        for k, v in PAT.items():
            line = f'    {json.dumps(k)}: {json.dumps(v, separators=(", ", ": "))}'
            m = re.search(r'^    ' + re.escape(json.dumps(k)) + r': .*?(,?)$', s, re.M)
            if m: s = s[:m.start()] + line + m.group(1) + s[m.end():]
            else:
                end = s.rstrip(); i = end.rfind("\n  }\n}")
                s = end[:i] + ",\n" + line + end[i:] + "\n"
        json.loads(s)
        open(TILES, "w").write(s)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
    print("mesopotamia patterns:", len(PAT))


# ---- stepped merlons, city walls -------------------------------------------------------------------------------------
class Merlons:
    """BABYLONIAN STEPPED MERLONS (rev. 2026-12-22): each a little ziggurat of three tiers -- `mw`, 2/3 and 1/3 of it wide,
    each a third of `mh` high, `t` thick -- in rows `step` apart, set straight on the wall heads (no parapet). Collected by
    GROUP (one finish each: glazed, crude brick...) and written as three instanced box parts per group, so a whole
    building's battlements cost three parts a group (Babylon's blue-glazed, Assyria's, a ziggurat's or a temenos wall's).
        m = Merlons(); m.rect("glazed", x, z0, z1, w, y, sides="nsew"); m.run("mud", (x0, z0), (x1, z1), y)
        names = m.write(D, "merlons", "glazed")          # [tier 1, tier 2, tier 3]
    """

    def __init__(self, mw=1.2, mh=1.35, t=.6, step=1.8):
        self.mw, self.mh, self.t, self.step, self.at = mw, mh, t, step, {}

    def run(self, group, a, b, y):
        """a row along the segment a -> b ((x, z) each, the row's middle line), the merlons' foot at y"""
        L = math.dist(a, b); n = max(1, round(L / self.step))
        dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; yaw = math.atan2(-dz, dx)
        for i in range(n):
            u = (i + .5) / n * L
            self.at.setdefault(group, []).append([r4(a[0] + dx * u), r4(y), r4(a[1] + dz * u), r4(yaw)])

    def rect(self, group, x, z0, z1, w, y, sides="nsew"):
        """rows round the head of a block [x +- w/2] x [z0, z1] at height y, set in t/2 from its edges: n the z0 edge, s z1,
        w x - w/2, e x + w/2 (the e/w rows between the n/s ones)"""
        h = self.t / 2; xa, xb = x - w / 2 + h, x + w / 2 - h
        if "n" in sides: self.run(group, (x - w / 2, z0 + h), (x + w / 2, z0 + h), y)
        if "s" in sides: self.run(group, (x - w / 2, z1 - h), (x + w / 2, z1 - h), y)
        za = z0 + (self.t if "n" in sides else 0); zb = z1 - (self.t if "s" in sides else 0)
        if zb - za > self.mw:
            if "w" in sides: self.run(group, (xa, za), (xa, zb), y)
            if "e" in sides: self.run(group, (xb, za), (xb, zb), y)

    def write(self, D, name, group, about=None):
        th = self.mh / 3; out = []
        for k in range(3):
            w = self.mw * (3 - k) / 3
            out.append(D.add(f"{name} {k + 1}", {"type": "box", "width": r4(w), "length": self.t, "height": r4(th),
                                                 "at": [[p[0], r4(p[1] + k * th), p[2], p[3]] for p in self.at.get(group, [])]},
                             about if k == 0 else None))
        return out


def mudbrick_wall(D, name, x0, x1, z0, z1, h, towers=(), merl=None, group="mud", about=None):
    """A CITY WALL'S STRETCH OF CRUDE BRICK running along x from x0 to x1, z0..z1 thick, h high, with TOWERS
    [(x, width, z0, z1, h)] standing across it, each its own box; its merlons (both faces, round the towers' heads) go
    into the Merlons `merl` under `group`. Returns the wall's part names."""
    names = [D.add(name, {"type": "box", "width": r4(x1 - x0), "length": r4(z1 - z0), "height": r4(h), "at": [[r4((x0 + x1) / 2), 0, r4((z0 + z1) / 2), 0]]}, about)]
    if merl: merl.rect(group, (x0 + x1) / 2, z0, z1, x1 - x0, h, sides="ns")
    for k, (tx, tw, tz0, tz1, th) in enumerate(towers):
        names.append(D.add(f"{name} tower {k + 1}", {"type": "box", "width": r4(tw), "length": r4(tz1 - tz0), "height": r4(th), "at": [[r4(tx), 0, r4((tz0 + tz1) / 2), 0]]}))
        if merl: merl.rect(group, tx, tz0, tz1, tw, th)
    return names



# ---- THE ZIGGURAT (2026-12-23, written for ur.py; for any stepped temple tower of baked brick over a mud-brick core) ----
#   Stage(top_w, top_d, H, out, ...)          ONE STAGE: a battered mass whose TOP is the rectangle, its foot `out` wider each
#                                             side; its four faces bowed out by `bow` in plan (the gentle ENTASIS of Ur's
#                                             walls) and swelling in elevation (`power` < 1: the face convex). .part(D, ...)
#                                             writes it; .face(side, u, y) is where its face stands at height y
#   Stage.buttresses(D, name, spans, proj, ...)   shallow vertical BUTTRESSES (pilasters) up the battered faces, leaning
#                                             with them, each from `y0(side, u0, u1)` (the stair that hides its foot) to the top
#   Stage.weepers(D, name, spans, rows, ...)  WEEPER HOLES: the dark slots through the baked-brick skin that drained the core,
#                                             in rows across every recess between the buttresses
#   triple_stair(D, ...)                      THE TRIPLE STAIR of a ziggurat's front: one flight straight out from the middle,
#                                             two up along the face from its ends, meeting on a landing carried to the ground
#   low_walls(D, name, paths, t, h)           EXCAVATED WALLS: wall stubs of eroded mud brick along polylines (one part)
#   rooms_ring(poly, depth, pitch, gates)     the paths of a courtyard building: its outer wall (gaps at the gates), the inner
#                                             wall of its ring of rooms, the cross walls between them
SIDES = {"+z": (0.0, 1.0), "-z": (0.0, -1.0), "+x": (1.0, 0.0), "-x": (-1.0, 0.0)}


class Stage:
    def __init__(self, top_w, top_d, H, out, bow=0.3, power=0.85, segs=8, cx=0.0, cz=0.0, y=0.0):
        self.w, self.d, self.H, self.out, self.bow, self.power, self.segs = top_w, top_d, H, out, bow, power, segs
        self.cx, self.cz, self.y = cx, cz, y
        self.tilt = math.degrees(math.atan(out / H))

    def half(self, side):
        return self.d / 2 if side[1] == "z" else self.w / 2

    def length(self, side):
        return self.w if side[1] == "z" else self.d

    def bulge(self, side, u):
        L = self.length(side)
        return self.bow * max(0.0, 1 - (2 * u / L) ** 2)

    def face(self, side, u, y):
        """how far out from the stage's middle its face stands, at u along that side (x on a z face, z on an x face), at
        height y over the stage's foot"""
        k = min(1.0, max(0.0, 1 - y / self.H))
        return self.half(side) + self.bulge(side, u) + self.out * k ** self.power

    def plan(self):
        a, b, n, pts = self.w / 2, self.d / 2, self.segs, []
        for k in range(n): u = -a + self.w * k / n; pts.append([u, b + self.bulge("+z", u)])
        for k in range(n): u = b - self.d * k / n; pts.append([a + self.bulge("+x", u), u])
        for k in range(n): u = a - self.w * k / n; pts.append([u, -b - self.bulge("-z", u)])
        for k in range(n): u = -b + self.d * k / n; pts.append([-a - self.bulge("-x", u), u])
        return [[r4(x + self.cx), r4(z + self.cz)] for x, z in pts]

    def part(self, D, name, walked=True, steps=5, courses=None, about=None):
        d = {"type": "prism", "plan": {"points": self.plan()}, "height": r4(self.H),
             "batter": {"out": r4(self.out), "power": self.power, "steps": steps}, "at": [[0, r4(self.y), 0, 0]]}
        if walked: d["walked"] = True             # (a walked head is a floor, not a roof)
        else: d["flatRoof"] = True
        if courses: d["courses"] = courses
        return D.add(name, d, about)

    def _place(self, side, u, y, off):
        nx, nz = SIDES[side]
        f = self.face(side, u, y) + off
        if nz: return [r4(self.cx + u), r4(self.y + y), r4(self.cz + nz * f), 0.0]
        return [r4(self.cx + nx * f), r4(self.y + y), r4(self.cz + u), r4(math.pi / 2)]

    def buttresses(self, D, name, spans, proj=1.0, back=0.6, y0=None, top=0.0, about=None):
        """spans {side: [(u0, u1), ...]}: a buttress over each, `proj` proud of the face, `back` into the core, rising from
        y0(side, u0, u1) (default 0) to `top` under the stage's head; one leaning part per side and size"""
        out = []
        for side, sp in spans.items():
            nx, nz = SIDES[side]; groups = {}
            for u0, u1 in sp:
                yb = y0(side, u0, u1) if y0 else 0.0
                h = (self.H - top - yb) / math.cos(math.radians(self.tilt))
                if h < 0.8: continue
                groups.setdefault((r4(u1 - u0), r4(h)), []).append(self._place(side, (u0 + u1) / 2, yb, (proj - back) / 2))
            for k, ((w, h), ats) in enumerate(sorted(groups.items())):
                nm = f"{name} {side}" + (f" {k + 1}" if k else "")
                out.append(D.add(nm, {"type": "box", "width": w, "length": r4(proj + back), "height": h, "at": ats,
                                      "lean": {"deg": r4(self.tilt), "toward": [-nx, -nz], "at": [0, 0, 0], "each": True}},
                                 about if not out else None))
        return out

    def weepers(self, D, name, spans, rows, w=0.22, h=0.62, every=2.4, y0=None, about=None, upright=False, depth=0.1):
        """the WEEPER HOLES: in every gap between the spans (the recesses), `rows` heights, as many slots a row as the gap
        holds at `every`; a slot is a dark plate a hair proud of the face (its finish: a near-black rule on the part) --
        leaning with the face, or `upright` (square to the level courses, `depth` deep, set on the face at its middle)"""
        ats = []
        for side, sp in spans.items():
            sp = sorted(sp); L = self.length(side)
            gaps = [(a[1], b[0]) for a, b in zip(sp, sp[1:]) if b[0] - a[1] > w + 0.8]
            for g0, g1 in gaps:
                n = max(1, int((g1 - g0) // every))
                for i in range(n):
                    u = g0 + (g1 - g0) * (i + .5) / n
                    for y in rows:
                        if y0 and y < y0(side, u - w / 2, u + w / 2) + 0.6: continue
                        ats.append((side, self._place(side, u, y + h / 2, 0.0) if upright else self._place(side, u, y, 0.0)))
        out = []
        for k, side in enumerate(s for s in SIDES if any(a[0] == s for a in ats)):
            nx, nz = SIDES[side]
            pl = [a for s, a in ats if s == side]
            if upright: pl = [[a[0], r4(a[1] - h / 2), a[2], a[3]] for a in pl]       # (the middle on the face; the box from its foot)
            d = {"type": "box", "width": w, "length": depth if upright else 0.1, "height": h, "at": pl}
            if not upright: d["lean"] = {"deg": r4(self.tilt), "toward": [-nx, -nz], "at": [0, 0, 0], "each": True}
            out.append(D.add(f"{name} {side}", d, about if k == 0 else None))
        return out


def triple_stair(D, name, top_z, H, mid_w, mid_foot_z, side_w, side_z, side_x0, side_x1, steps=100, landing=None, about=None, **kw):
    """THE TRIPLE STAIR on a +z face whose head is at z = top_z: the MIDDLE flight straight out, its foot at mid_foot_z,
    climbing to H at the landing's front; the two SIDE flights up along the face (centred on z = side_z) from x = +-side_x0
    (their feet, near the corners) to +-side_x1 (their heads, on the landing); `steps` each (Ur: a hundred). The landing
    (x +-side_x1, from inside the head to the side flights' outer edge) a solid mass to the ground, walked. kw: on each
    flight (its `_about`s aside). Returns the landing's front z."""
    from historicism import flight
    lz1 = side_z + side_w / 2
    # (a climbable tread is 25 cm or more, a riser 12: where the flight is too short for `steps` of them, as many as it holds)
    n_m, n_s = min(steps, int((mid_foot_z - lz1) / .26)), min(steps, int((side_x0 - side_x1) / .26))
    run_m, run_s = (mid_foot_z - lz1) / n_m, (side_x0 - side_x1) / n_s
    out = [D.add(f"{name} landing", {"type": "box", "width": r4(2 * side_x1), "length": r4(lz1 - top_z + 2.0), "height": r4(H), "walked": True,
                                     "at": [[0, 0, r4((lz1 + top_z - 2.0) / 2), 0]]},
                 landing or "the LANDING where the three flights meet, carried down to the ground in brick")]
    out.append(D.add(f"{name} middle", flight((0.0, r4(mid_foot_z)), (0, -1), mid_w, 0, H, run=r4(run_m), rise=r4(H / n_m), **kw), about))
    for s, nm in ((-1, "west"), (1, "east")):
        out.append(D.add(f"{name} {nm}", flight((r4(s * side_x0), r4(side_z)), (-s, 0), side_w, 0, H, run=r4(run_s), rise=r4(H / n_s), **kw)))
    return lz1


def low_walls(D, name, paths, t=1.6, h=1.2, erode=0.3, about=None, **kw):
    """EXCAVATED WALLS: stubs of mud brick `t` thick and `h` high along each polyline [[x, z], ...] (a closed outline:
    repeat its first point), their crests worn `erode` narrower; one sweep part (sharp corners, a ring per corner)"""
    prof = [[r4(-t / 2), 0], [r4(t / 2), 0], [r4(t / 2 - erode), r4(h)], [r4(-t / 2 + erode), r4(h)]]
    return D.add(name, {"type": "sweep", "sharp": True, "step": 1000, "profile": prof,
                        "paths": [[[r4(x), r4(z)] for x, z in p] for p in paths if len(p) > 1], **kw}, about)


def _inset(poly, d):
    """a convex outline (either winding) drawn in by d: each edge moved in, its neighbours met"""
    n = len(poly); a = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sg = 1 if a > 0 else -1
    lines = []
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        e = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); nn = (-e[1] * sg, e[0] * sg)
        lines.append(((p[0] + nn[0] * d, p[1] + nn[1] * d), e))
    out = []
    for i in range(n):
        (p1, e1), (p2, e2) = lines[i - 1], lines[i]
        cr = e1[0] * e2[1] - e1[1] * e2[0]
        t = ((p2[0] - p1[0]) * e2[1] - (p2[1] - p1[1]) * e2[0]) / cr
        out.append((p1[0] + e1[0] * t, p1[1] + e1[1] * t))
    return out


def rooms_ring(poly, depth, pitch, gates=(), inner=True, jitter=0.0, seed=1, door=1.4):
    """a COURTYARD BUILDING's walls as paths: the outer wall round `poly` (convex, [[x, z], ...]), the inner wall `depth`
    in, the cross walls between them every ~`pitch`; `gates` [(edge, t, w)]: a passage w wide through both walls at
    fraction t of edge k (no cross wall there); every room a doorway `door` wide on the court (0: none); `jitter` (a
    share of the pitch) sets the cross walls unevenly, as rooms are (seeded). Returns [path, ...] for low_walls."""
    import random
    rnd = random.Random(seed)
    n = len(poly); inn = _inset(poly, depth)
    paths = []
    def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    # the outer wall, broken at the gates
    cur = [poly[0]]
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        for e, t, w in sorted(g for g in gates if g[0] == k):
            cur.append(lerp(p, q, t - w / 2 / L)); paths.append(cur); cur = [lerp(p, q, t + w / 2 / L)]
        cur.append(q)
    if paths: paths[0] = cur + paths[0][1:]       # (the stretch through the first corner as one: mitred, not two ends)
    else: paths.append(cur)
    # the cross walls, edge by edge
    cuts = []
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        m = max(1, round(L / pitch)); ts = []
        for j in range(1, m):
            t = (j + jitter * (rnd.random() - .5)) / m
            if any(g[0] == k and abs(t - g[1]) * L < g[2] / 2 + 1.0 for g in gates): continue
            ts.append(t); paths.append([lerp(p, q, t), lerp(inn[k], inn[(k + 1) % n], t)])
        cuts.append(ts)
    if not inner: return paths
    # the inner wall: a stretch a room, a doorway in its middle (or the gate's passage through it)
    for k in range(n):
        a, b = inn[k], inn[(k + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        ts = [0.0] + cuts[k] + [1.0]
        for t0, t1 in zip(ts, ts[1:]):
            gs = [g for g in gates if g[0] == k and t0 < g[1] < t1]
            holes = [(g[1], g[2]) for g in gs] or ([((t0 + t1) / 2, door)] if door else [])
            pt = t0
            for c, w in holes:
                h0, h1 = max(t0, c - w / 2 / L), min(t1, c + w / 2 / L)
                if h0 > pt: paths.append([lerp(a, b, pt), lerp(a, b, h0)])
                pt = h1
            if t1 > pt: paths.append([lerp(a, b, pt), lerp(a, b, t1)])
    return paths

if __name__ == "__main__":
    install()
    for k in FIGURES: print(k, len(figure(k)[0]), "points", figure(k)[1])
