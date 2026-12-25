"""THE HERRERIAN KIT (2026-12-22, from the Escorial): the pieces Juan de Herrera's granite-and-slate style is made of,
and that his followers repeated across Spain (the Alcazar of Madrid's and Toledo's towers, Valladolid, the Plaza
Mayor, Uclés, the Lerma palace, the Casas de Oficios): plain parts for a generator that keeps its own `add(name, part)`.

    chapitel(add, name, places, w, y, rise, ...)  the slate SPIRE of a square tower: a steep pyramid, its little dormers
                                                  in rows up the faces, the iron spike, the ball and the cross on top
    ball_finials(add, name, places, h, ...)       the granite PYRAMID WITH A BALL on its pedestal (the "piramide con bola")
                                                  that stands on the corners of a front, a tower's cornice, a gate
    dormer_rows(add, name, runs, y, pitch, ...)   rows of small slate DORMERS ("buhardillas") along the eaves of a range's
                                                  roof: each a narrow box standing on the wall head, set back, its window
                                                  and its own little gabled roof
Every function returns the parts' names (and chapitel the top of its cross). Frames: x, z the plan, y up.
"""
import math
from gaudi import balls

r4 = lambda v: round(v, 4)


def chapitel(add, name, places, w, y, rise, dormers=(.16, .42), dormer_w=None, spike=3.6, ball=.75, cross=2.6,
             cornice=.8, about=None):
    """the slate spire of a square tower `w` across, its foot at y on a granite cornice `cornice` thick: a pyramid
    rising `rise`, a dormer on every face at each height share in `dormers`, the spike, ball and cross. -> (names, top y)"""
    names = []
    pitch = math.degrees(math.atan2(rise, w / 2))
    P = lambda x, yy, z, yaw=0.0: [r4(x), r4(yy), r4(z), r4(yaw)]
    names.append(add(f"{name} cornice", {"type": "box", "width": r4(w + 1.0), "length": r4(w + 1.0), "height": cornice, "flatRoof": True,
                                         "at": [P(p[0], y, p[2]) for p in places]}))
    y0 = y + cornice
    names.append(add(f"{name} spire", {"type": "roof", "form": "pyramid", "width": r4(w + .3), "length": r4(w + .3), "pitch": r4(pitch), "overhang": 0,
                                       "at": [P(p[0], y0, p[2]) for p in places]}, about=about))
    # the dormers: a box whose front stands where the face is at that height, its foot sunk into the spire's body
    dw = dormer_w or max(.8, w * .09)
    dd, dl = [], []
    for f in dormers:
        h = rise * f                                  # its sill's height up the spire
        half = (w + .3) / 2 * (1 - f)                 # the face's distance from the axis there
        dh = dw * 1.5
        for p in places:
            for k in range(4):
                yaw = k * math.pi / 2
                sx, sz = math.sin(yaw), math.cos(yaw)
                # (the box runs back 1.6 x its own height into the spire; its middle half that in from the face)
                back = dh * 1.6
                dd.append(P(p[0] + sx * (half - back / 2 + .05), y0 + h - .3, p[2] + sz * (half - back / 2 + .05), yaw))
                dl.append(P(p[0] + sx * (half - back / 2 + .05), y0 + h - .3 + dh, p[2] + sz * (half - back / 2 + .05), yaw))
    if dormers:
        names.append(add(f"{name} dormers", {"type": "box", "width": r4(dw), "length": r4(dw * 1.5 * 1.6), "height": r4(dw * 1.5), "at": dd},
                         about="little dormers in rows up the slate"))
        names.append(add(f"{name} dormer roofs", {"type": "roof", "form": "gable", "width": r4(dw + .2), "length": r4(dw * 1.5 * 1.6), "pitch": 55, "overhang": .05,
                                                  "at": dl}))
    yt = y0 + rise - .35
    names.append(add(f"{name} spike", {"type": "column", "radius": r4(max(.18, w * .025)), "height": spike, "sides": 8, "taper": .45,
                                       "at": [P(p[0], yt, p[2]) for p in places]}))
    yb = yt + spike + ball * .9
    names.append(balls(add, f"{name} ball", [[p[0], yb, p[2]] for p in places], ball, sides=12))
    yc = yb + ball * .8
    names.append(add(f"{name} cross", {"type": "box", "width": .16, "length": .16, "height": cross, "at": [P(p[0], yc, p[2]) for p in places]}))
    names.append(add(f"{name} cross arm", {"type": "box", "width": r4(cross * .45), "length": .16, "height": .16,
                                           "at": [P(p[0], yc + cross * .68, p[2]) for p in places]}))
    return names, yc + cross


def ball_finials(add, name, places, h, base=None, about=None):
    """granite pyramids with a ball on each (h: pedestal, pyramid and ball in all) at places [x, y, z(, yaw)]"""
    b = base or h * .32
    P = lambda p, dy: [r4(p[0]), r4(p[1] + dy), r4(p[2]), r4(p[3] if len(p) > 3 else 0)]
    ped, pyr = h * .28, h * .5
    names = [add(f"{name} pedestals", {"type": "box", "width": r4(b), "length": r4(b), "height": r4(ped), "at": [P(p, 0) for p in places]}, about=about)]
    names.append(add(f"{name} pyramids", {"type": "roof", "form": "pyramid", "width": r4(b * .8), "length": r4(b * .8),
                                          "pitch": r4(math.degrees(math.atan2(pyr, b * .4))), "overhang": 0, "at": [P(p, ped) for p in places]}))
    rb = h * .11
    names.append(balls(add, f"{name} balls", [[p[0], p[1] + ped + pyr + rb * .7, p[2]] for p in places], rb, sides=10))
    return names


def dormer_rows(add, name, runs, y, pitch, every=9.0, ends=4.0, w=1.5, h=2.0, back=1.4, about=None):
    """small slate dormers along eaves. `runs`: [(a, b, out), ...] -- an eave line from a to b (plan points on the wall
    plane) and `out` the unit plan vector pointing away from the roof. Each dormer: its front `back` m behind the wall
    plane, standing on the wall head at y, rising h clear of the slope; spaced `every`, `ends` clear of each end."""
    tp = math.tan(math.radians(pitch))
    lift = back * tp                                  # (the slope's height over the wall head where the front stands)
    H = lift + h
    D = 2 * back + .6                                 # (its body runs back into the roof)
    bodies, wins, roofs = [], [], []
    for a, b, out in runs:
        L = math.dist(a, b)
        n = max(0, int((L - 2 * ends) // every) + 1)
        if n <= 0: continue
        span = (n - 1) * every
        ex, ez = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        yaw = math.atan2(out[0], out[1])
        for i in range(n):
            s = (L - span) / 2 + i * every
            px, pz = a[0] + ex * s, a[1] + ez * s
            cx, cz = px - out[0] * (back + D / 2), pz - out[1] * (back + D / 2)
            bodies.append([r4(cx), r4(y), r4(cz), r4(yaw)])
            fx, fz = px - out[0] * (back - .04), pz - out[1] * (back - .04)
            wins.append([r4(fx), r4(y + lift + .35), r4(fz), r4(yaw)])
            roofs.append([r4(cx), r4(y + H), r4(cz), r4(yaw)])
    if not bodies: return []
    names = [add(f"{name}", {"type": "box", "width": w, "length": r4(D), "height": r4(H), "at": bodies}, about=about),
             add(f"{name} windows", {"type": "box", "width": r4(w * .55), "length": .1, "height": r4(h * .58), "at": wins}),
             add(f"{name} roofs", {"type": "roof", "form": "gable", "width": r4(w + .25), "length": r4(D), "pitch": 52, "overhang": .08, "at": roofs})]
    return names
