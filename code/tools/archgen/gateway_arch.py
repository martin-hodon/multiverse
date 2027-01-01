# THE GATEWAY ARCH, St Louis (Eero Saarinen, engineers Severud-Elstad-Krueger; built 1963-65), in the Gateway Arch
# National Park: a weighted catenary of stainless steel 630 ft (192 m) high and as wide between the outer faces of its
# feet, its section an EQUILATERAL TRIANGLE -- 54 ft a side at the ground, 17 ft at the top -- with one face on the
# outside of the curve and an edge on the inside (630 ft is the outer face's height and span; the centroid line's
# 625 ft plus a third of the triangle).
#
# SOURCES: the published equation of the centroid line (NPS, from the Saarinen office drawings)
#     y = fc - fc / (Qb/Qt - 1) * (cosh(A x / L) - 1),  fc 625.0925 ft, Qb 1262.6651 ft^2, Qt 125.1406 ft^2,
#     L 299.2239 ft, A 3.0022; the section's area Q runs from Qb at the feet to Qt at the top in proportion to the height;
# en.wikipedia "Gateway Arch" and NPS fact sheets: 142 stainless sections 12 ft long (a seam every 12 ft), 1/4 in
# grade 304 plates over a carbon-steel inner wall, concrete to 300 ft; the OBSERVATION DECK over 65 ft long and 7 ft
# wide, 16 windows a side 7 x 27 in; the TRAMS -- a train of eight five-seat capsules in each leg, 4 minutes up;
# the emergency STAIRS, 1,076 steps in each leg; the Grand Staircase to the riverfront some 65 steps. The site plan --
# the legs' footprint (the arch's own outline: 191 m between the outer faces, its plane 17.7 degrees east of north),
# the 2018 west entrance (a glass crescent), its reflecting pool, the Kiley walkways, the lawns, the Grand Staircase,
# Leonor K. Sullivan Boulevard and the levee, Luther Ely Smith Square -- from OpenStreetMap ((c) OpenStreetMap
# contributors, ODbL 1.0; code/tools/archgen/osm/gateway-arch.json).
#
# FRAME: x along the arch's plane (+x the NORTH leg), +z east toward the Mississippi, -z west toward the Old
# Courthouse; y 0 the arch grounds at the feet.
#
# THE SHELL is ONE `sweep` along the centroid line with `pitch` (the section square to the curve) and `scale` (the
# triangle shrinking with the height, code/js/arch/sweep.js 2026-12-22): its profile the outer triangle and the inner one
# (the inner wall, 5.5 % of the side in: 0.9 m at the feet, 0.3 m at the top) joined by a hair-wide slit at the inner
# edge, so it is HOLLOW: the trams and the stairs run inside. The seams: a raised band round it every 12 ft.
#     python3 code/tools/archgen/gateway_arch.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add

D = Doc(); add = D.add
NAME = "gateway-arch"
FT = .3048
FC, QB, QT, L, A = 625.0925, 1262.6651, 125.1406, 299.2239, 3.0022
K = FC / (QB / QT - 1)
SQ3 = math.sqrt(3)
WR = .0547                                     # the wall (outer skin to inner wall face) as a share of the side
RI = 1 - 2 * SQ3 * WR                          # the inner triangle's side over the outer's


# ---- the curve, in metres ---------------------------------------------------------------------------------------
def cy(x):          # the centroid's height at x (m)
    return (FC - K * (math.cosh(A * x / FT / L) - 1)) * FT
def slope(x):       # dy/dx of the centroid line
    return -K * A / L * math.sinh(A * x / FT / L)
def side(y):        # the triangle's side (m) at the centroid's height y (m): its area in proportion to the height
    q = QB + (QT - QB) * (y / FT) / FC
    return math.sqrt(4 * q / SQ3) * FT
def x_at(y):        # the centroid's x (>= 0) at height y (m)
    return L * FT / A * math.acosh(1 + (FC - y / FT) / K)
def frame(x):       # the centroid, the unit tangent (toward +x) and the unit "outward" normal (up at the crown)
    s = slope(x); n = math.hypot(1, s); tx, ty = 1 / n, s / n
    return (x, cy(x)), (tx, ty), (-ty, tx)
def tri(x):         # (side, height) of the outer triangle, (side, height) of the inner, at the curve's x
    s = side(cy(x)); si = s * RI
    return s, s * SQ3 / 2, si, si * SQ3 / 2


def foot_x(y):      # where the centroid line passes height y beyond the feet (y may be under the ground: the curve goes on)
    lo, hi = 0.0, 200.0
    for _ in range(60):
        m = (lo + hi) / 2
        if cy(m) > y: lo = m
        else: hi = m
    return (lo + hi) / 2


def local(p):       # a point (x, y, z) in the section's frame (u across = z, v outward, the curve's x) -- on its own half
    X, Y, Z = p; sx = 1 if X >= 0 else -1; X = abs(X)
    lo, hi = 0.0, foot_x(-12.0)
    f = lambda xc: (X - xc) * frame(xc)[1][0] + (Y - cy(xc)) * frame(xc)[1][1]
    for _ in range(50):                        # the normal plane through the point: (p - C) . T = 0
        m = (lo + hi) / 2
        if f(m) > 0: lo = m
        else: hi = m
    xc = (lo + hi) / 2; (cx_, cy_), _, (nx, ny) = frame(xc)
    return Z, (X - cx_) * nx + (Y - cy_) * ny, xc


def inside(p, m=0.0):
    """is the point inside the arch's HOLLOW, at least m from the inner wall?"""
    u, v, xc = local(p); _, _, si, hi = tri(xc)
    if v > hi / 3 - m: return False
    # the two sloping walls: from the inner edge (0, -2hi/3) up to the corners (+-si/2, hi/3); their inward distance
    d = ((v + 2 * hi / 3) * .5 - abs(u) * SQ3 / 2)         # (the wall's unit normal (-+.866, .5) dotted)
    return d >= m


# ---- the shell ---------------------------------------------------------------------------------------------------
Y_CUT = -1.25                                   # the shell's ends: under the granite round the feet (the load zones below)
XE = foot_x(Y_CUT)
# (points even along the curve's own length, dense where it is steep: the length tabulated)
tab = [(0.0, 0.0)]
N_ = 4000
XT = foot_x(-7.0)                               # (on down past the load zones' floor: the tram's track)
for i in range(1, N_ + 1):
    xa, xb = XT * (i - 1) / N_, XT * i / N_
    tab.append((xb, tab[-1][1] + math.hypot(xb - xa, cy(xb) - cy(xa))))
def s_of_x(x):      # the curve's length from the crown to x
    i = min(N_, int(x / XT * N_)); return tab[i][1]
HALF = s_of_x(XE)
def x_of_s(s):      # the curve's x (>= 0) at length s from the crown
    lo, hi = 0, len(tab) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if tab[m][1] < s: lo = m
        else: hi = m
    (x0, s0), (x1, s1) = tab[lo], tab[hi]
    return x0 + (x1 - x0) * (s - s0) / ((s1 - s0) or 1)
path = []
for i in range(-120, 121):
    x = math.copysign(x_of_s(abs(i) / 120 * HALF), i)
    path.append([r4(x), r4(cy(x)), 0])
H1 = SQ3 / 2
E_ = 1e-4
def tri_profile(k, slit=False):
    a, r_, l_ = (0, -2 * H1 / 3 * k), (.5 * k, H1 / 3 * k), (-.5 * k, H1 / 3 * k)
    return a, r_, l_
oa, orr, ol = tri_profile(1)
ia, ir, il = tri_profile(RI)
ofs = lambda p, d: (p[0] + d[0] * E_, p[1] + d[1] * E_)
prof = [ofs(oa, (.5, H1)), orr, ol, ofs(oa, (-.5, H1)), ofs(ia, (-.5, H1)), il, ir, ofs(ia, (.5, H1))]
SCALE = [[r4(y), r4(side(y))] for y in [-4, 0] + list(range(10, 190, 10)) + [cy(0) + 1]]
add("shell", {"type": "sweep", "path": path, "profile": [[r4(u), r4(v)] for u, v in prof], "pitch": True, "scale": SCALE, "step": 1.5,
              "at": [[0, 0, 0, 0]]},
    about="THE SHELL: the triangle carried along the catenary, square to it and shrinking with the height -- the stainless skin outside, the inner wall inside, hollow")
# the seams: 142 sections, 71 a leg up from the feet (12 ft along the outer face; each a band 6 cm wide standing out
# of the skin)
s_foot = tab[[i for i in range(len(tab)) if cy(tab[i][0]) <= 0][0]][1]          # the curve's length from the crown to the ground
SEC = s_foot / 71
seams = []
k = 1
while s_foot - k * SEC > .5:
    s = s_foot - k * SEC
    for sx in (-1, 1):
        x0, x1 = x_of_s(s), x_of_s(max(0, s - .06))
        seams.append([[r4(sx * x0), r4(cy(x0)), 0], [r4(sx * x1), r4(cy(x1)), 0]])
    k += 1
DS = .005
add("seams", {"type": "sweep", "paths": seams, "pitch": True, "scale": SCALE, "step": 1,
              "profile": [[r4(u), r4(v)] for u, v in [ofs(tri_profile(1 + DS)[0], (.5, H1)), tri_profile(1 + DS)[1], tri_profile(1 + DS)[2], ofs(tri_profile(1 + DS)[0], (-.5, H1)),
                                                      ofs(tri_profile(1 - DS)[0], (-.5, H1)), tri_profile(1 - DS)[2], tri_profile(1 - DS)[1], ofs(tri_profile(1 - DS)[0], (.5, H1))]],
              "at": [[0, 0, 0, 0]]},
    about="the seams between the 142 stainless sections, every 12 ft up each leg (%d)" % len(seams))
print("seams", len(seams), "s_foot %.1f" % s_foot)

# ---- the observation deck ----------------------------------------------------------------------------------------
ZF = 1.5                                       # the deck's floor over the inner edge (square to the curve)
DECK = 10.0                                    # half its length along x (65 ft and more)
_, _, si0, hi0 = tri(0)
def floor_v(x):
    _, _, si, hi = tri(x); return -2 * hi / 3 + ZF
def floor_pt(x, sx=1):
    (cx_, cy_), _, (nx, ny) = frame(abs(x)); v = floor_v(abs(x))
    return (sx * (cx_ + nx * v), cy_ + ny * v)
wf = si0 * ZF / hi0 - .04
v0 = floor_v(0)
add("deck floor", {"type": "sweep", "path": [[r4(x), r4(cy(abs(x))), 0] for x in [i * DECK / 8 for i in range(-8, 9)]], "pitch": True, "step": .5,
                   "profile": [[-wf / 2, r4(v0 - .2)], [wf / 2, r4(v0 - .2)], [wf / 2, r4(v0)], [-wf / 2, r4(v0)]], "at": [[0, 0, 0, 0]]},
    about="the observation deck's floor, carpeted, curving with the arch over the inner edge: %.1f m wide" % wf)
# the windows: 16 a side in the sloping faces, 7 x 27 in, a row along the deck at a sill over the floor
_, h0, _, _ = tri(0)
s0 = side(cy(0))
w_out = WR * s0                                 # (the wall's depth square to the faces)
dface = (.5, H1)                               # along the +u face, up
nface = (H1, -.5)                              # out of it
vc = v0 + .55                                  # the windows' middle (square to the curve)
uc = (vc + 2 * h0 / 3) / h0 * s0 / 2           # on the outer +u face at that v
win_prof = []
for a, b in ((-.09, .012), (.09, .012), (.09, -w_out - .04), (-.09, -w_out - .04)):
    win_prof.append([r4(uc + dface[0] * a + nface[0] * b), r4(vc + dface[1] * a + nface[1] * b)])
wins = []
for i in range(16):
    xm = (-7.5 + i) * 1.15
    x0, x1 = xm - .343, xm + .343
    wins.append([[r4(x0), r4(cy(abs(x0))), 0], [r4(x1), r4(cy(abs(x1))), 0]])
add("deck windows", {"type": "sweep", "paths": wins, "pitch": True, "step": 1, "profile": win_prof, "at": [[0, 0, 0, 0], [0, 0, 0, math.pi]]},
    about="the deck's windows, sixteen a side, 7 by 27 inches, through the sloping faces")

# the deck's lining: the inner wall round the deck painted, a skin 1-2 cm inside the steel (the windows through it)
LK0, LK1 = RI - .0025, RI - .011
lin_prof = [ofs(tri_profile(LK0)[0], (.5, H1)), tri_profile(LK0)[1], tri_profile(LK0)[2], ofs(tri_profile(LK0)[0], (-.5, H1)),
            ofs(tri_profile(LK1)[0], (-.5, H1)), tri_profile(LK1)[2], tri_profile(LK1)[1], ofs(tri_profile(LK1)[0], (.5, H1))]
LX = DECK + .6
add("deck lining", {"type": "sweep", "path": [[r4(x), r4(cy(abs(x))), 0] for x in [i * LX / 10 for i in range(-10, 11)]], "pitch": True,
                    "scale": SCALE, "step": .5, "profile": [[r4(u), r4(v)] for u, v in lin_prof], "at": [[0, 0, 0, 0]]},
    about="the deck's lining: the inner wall round it painted a pale grey-beige, plain")
# the ledges: a padded sill along each side under the windows, sloping back to the wall, where one leans to look out
def u_in(v): return (v + 2 * hi0 / 3) / hi0 * si0 / 2 * (LK1 / RI)
LT = v0 + .42
led = [(u_in(v0) - .005, v0), (u_in(LT) - .005, LT), (u_in(LT) - .2, LT), (u_in(v0) - .14, v0)]
add("deck ledges", {"type": "sweep", "path": [[r4(x), r4(cy(abs(x))), 0] for x in [i * DECK / 8 for i in range(-8, 9)]], "pitch": True, "step": .5,
                    "profile": [[r4(u), r4(v)] for u, v in led], "at": [[0, 0, 0, 0], [0, 0, 0, math.pi]]},
    about="the padded ledges along both sides under the windows, sloping back to the wall")

# ---- the emergency stairs in the legs: 1,076 steps each -------------------------------------------------------
# Where the leg stands steep (more than ~50 degrees) the stair goes up in SWITCHBACKS against the outer face -- two
# flights a storey across the leg (along z), each storey moved in with the face as the leg leans; where it lies
# flatter it climbs along the curve in steep straight flights (a ship's stair, 21 on 22 cm) to the deck's ends.
Y0 = -5.0                                       # the load zones' floor, under the feet (the visitor center's level)
SW, GAP, LD = .7, .05, .75                       # a flight's width, the gap between the two lanes, a landing's depth
KINDS = [(8, .18, .26), (6, .2175, .25)]          # a storey's flights: steps, rise, run (the second once the first no longer fits)
def face_x(y, sx=1):                            # the inner face of the leg's outer wall at height y, z 0
    lo, hi = 0.0, 110.0
    xin = None
    for i in range(1100):                        # (coarse, from outside in)
        x = hi - i * .1
        if inside((x, y, 0)): xin = x; break
    if xin is None: return None
    a, b = xin, xin + .1
    for _ in range(20):
        m = (a + b) / 2
        if inside((m, y, 0)): a = m
        else: b = m
    return a
def box_in(x0, x1, y0, y1, z0, z1, m=.05):      # the box's corners all in the hollow (the hollow is convex in a slice)
    return all(inside((x, y, z), m) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1))

def leg_stairs(sx):
    """the switchbacks up the leg on the side sx (+1 the north, +x): [(y, n, R, Lf, xa, xb, z0, rise, run)], the parts, the steps.
    Lane B (each storey's second flight) against the outer face, lane A inside it; a storey's flights start at z0 (the
    first storey's foot: when the flights grow shorter higher up they still start from the landing below)"""
    yaw = -sx * math.pi / 2                     # (the flights climb local +x = world z * sx; local +z = world -x * sx: inward)
    levels = []
    y = Y0; kind = 0; z0 = None
    while kind < len(KINDS):
        n, rise, run = KINDS[kind]
        R = n * rise; Lf = n * run; zz = -Lf / 2
        fx = face_x(y + 2 * R + 2.1)
        ok = fx is not None
        if ok:
            xb = fx - .25 - SW / 2; xa = xb - SW - GAP      # (B, the second flight, against the face; A inside it)
            za, zb = zz, zz + Lf; z1 = zb + LD
            # each walking surface's corners with a walker's head room over them (a tread's or a landing's corner may
            # dig into the inner wall a little -- it is 0.4 m thick up there -- the head room is kept clear)
            pts = ([(xa + e, za, y) for e in (-SW / 2, SW / 2)] + [(xa + e, zb, y + R) for e in (-SW / 2, SW / 2)] +
                   [(xb + e, zb, y + R) for e in (-SW / 2, SW / 2)] + [(xb + e, za, y + 2 * R) for e in (-SW / 2, SW / 2)] +
                   [(x_, z_, y + R) for x_ in (xa - SW / 2, xb + SW / 2) for z_ in (zb, z1)] +
                   [(x_, z_, y + 2 * R) for x_ in (xa - SW / 2, xb + SW / 2) for z_ in (za, za - LD)])
            ok = all(inside((x, h + dh, z), -.25 if dh < 1 else 0.0) for x, z, h in pts for dh in (.1, 2.0))
            # (and over the foot, half a metre out on the landing below: the walker's head as the flight begins)
            ok = ok and all(inside((xa + e, y + dh, za - .5), .05) for e in (-SW / 2, 0, SW / 2) for dh in (.05, 1.0, 2.15))
            ok = ok and all(inside((xb + e, y + R + dh, zb + .5), .05) for e in (-SW / 2, 0, SW / 2) for dh in (.05, 1.0, 2.15))
        if not ok:
            kind += 1; continue
        levels.append((y, n, R, Lf, xa, xb, zz, rise, run))
        y += 2 * R
    out, steps = [], 0
    G = SW + GAP
    for k, (y, n, R, Lf, xa, xb, z0, rise, run) in enumerate(levels):
        xa2 = levels[k + 1][4] if k + 1 < len(levels) else xa   # the next storey's first lane
        # (lateral, in the first flight's frame: inward from lane A. Lane B outside it at -G, against the face; the
        #  next storey's lane A drifts in, at dl -- away from B, so no flight climbs under one going the other way)
        dl = xa - xa2; lo = min(-G, dl) - SW / 2 - .03; hi = max(-G, dl) + SW / 2 + .03
        st = {"type": "staircase", "rise": r4(rise), "run": run, "soffit": .25, "flight": n, "width": SW,
              "landing": {"depth": LD, "width": r4(2 * SW + GAP), "shift": r4(-G / 2),
                          "then": [{"from": "back", "at": r4(-G / 2), "flight": n, "width": SW,
                                    "landing": {"depth": LD, "width": r4(hi - lo), "shift": r4(-((lo + hi) / 2 + G))}}]},
              "at": [[r4(sx * xa), r4(y), r4(sx * z0), r4(yaw)]]}
        out.append(st); steps += 2 * n
        if k and levels[k - 1][6] < z0 - .01:     # (shorter flights from here, centred: a step of floor from the landing below to the foot)
            zp = levels[k - 1][6]
            out.append({"type": "box", "width": SW, "length": r4(z0 - zp + .4), "height": .2, "at": [[r4(sx * xa), r4(y - .2), r4(sx * (zp + z0 - .4) / 2), 0]]})
    return levels, out, steps

from stairs import flight_foot
def lean_stairs(sx, levels):
    """on up where the leg leans too fast for storeys stacked plumb: each flight drawn askew, moving in with the face as
    it climbs, so the switchback keeps its place against the outer face (separate flights and landing slabs). Returns
    the storeys [(y, R, xa_top, xb_top, z0)], the flights, the landings, the steps"""
    n, rise, run0 = KINDS[-1]
    R = n * rise; Lz = n * run0
    y0, _, R0, _, _, _, z0, _, _ = levels[-1]
    y = y0 + 2 * R0
    G = SW + GAP
    def xo(h): return face_x(h + 2.15) - .3 - SW / 2      # the outer lane against the face, at height h
    LL = LD + .1
    out, lands, storeys, steps = [], [], [], 0
    while True:
        # (here the FIRST flight takes the outer lane and the second the inner: as each moves in with the face, the one
        #  coming back always stays inside the one it left, and the next storey's first flight outside it)
        try:
            first = not storeys
            g0 = SW + GAP if first else 0.0        # (the first one a lane in: inside the last plumb storey's outer flight)
            a0, a1 = xo(y) - g0, xo(y + R) - g0
            # the lanes far enough apart that the next storey's first flight, moved in, still passes outside this one's second
            Gk = max(SW + GAP, SW + .1 + (xo(y + R) - xo(y + 3 * R)))
            b1, b2 = a1 - Gk, xo(y + 2 * R) - g0 - Gk
        except TypeError:
            break
        za, zb = z0, z0 + Lz
        L1 = (b1 - SW / 2, a1 + SW / 2, zb - .3, zb + LL, y + R)
        L2 = (b2 - SW / 2, xo(y + 2 * R) + SW / 2 + .6, za - LL, za + .3, y + 2 * R)
        mid = [(a0, za, y), (a1, zb, y + R), (b1, zb, y + R), (b2, za, y + 2 * R), (a0, za - .5, y), (b1, zb + .5, y + R), (xo(y + 2 * R), za - .5, y + 2 * R)]
        edge = [(x + e, z, h) for x, z, h in mid[:4] for e in (-SW / 2, SW / 2)]
        corners = [(x_, z_, Lr[4]) for Lr in (L1, L2) for x_ in Lr[:2] for z_ in Lr[2:4]]
        ok = all(inside((x, h + dh, z), .05 if dh < 1 else 0.0) for x, z, h in mid for dh in (.05, 1.0, 2.15))
        ok = ok and all(inside((x, h + dh, z), -.25 if dh < 1 else 0.0) for x, z, h in edge + corners for dh in (.1, 2.05))
        if not ok: break
        for (fx0, fz0), (fx1, fz1), base in (((a0, za), (a1, zb), y), ((b1, zb), (b2, za), y + R)):
            dx, dz = fx1 - fx0, fz1 - fz0; ln = math.hypot(dx, dz)
            X, Z, yw = flight_foot((sx * fx0, sx * fz0), (sx * dx / ln, sx * dz / ln), SW)
            out.append({"type": "flight", "width": SW, "run": r4(ln / n), "rise": r4(rise), "base": r4(base), "top": r4(base + R), "landing": 0, "soffit": .25,
                        "at": [[r4(X), 0, r4(Z), r4(yw)]]})
        for x0_, x1_, z0_, z1_, h in (L1, L2):
            lands.append((r4(x1_ - x0_), r4(z1_ - z0_), [r4(sx * (x0_ + x1_) / 2), r4(h - .2), r4(sx * (z0_ + z1_) / 2), 0]))
        storeys.append((y, R, b2, xo(y + 2 * R), z0))
        steps += 2 * n; y += 2 * R
    return storeys, out, lands, steps

legs_info = {}
for sx in (1, -1):
    levels, parts, steps = leg_stairs(sx)
    nm = "north" if sx > 0 else "south"
    for k, st in enumerate(parts):
        if st["type"] == "box":
            add(f"{nm} stair floor", st, about="a strip of floor where the storeys' flights grow shorter"); continue
        add(f"{nm} stair {k + 1}", st, about=(f"the emergency stair in the {nm} leg: switchbacks up the outer face, storey by storey moved in as the leg leans" if k == 0 else None))
    y, n, R, Lf, xa, xb, z0, _, _ = levels[-1]
    print(nm, "switchbacks", len(levels), "storeys to %.1f" % (y + 2 * R), "steps", steps, "last lanes %.1f %.1f" % (xa, xb))
    storeys, fl, lands, st2 = lean_stairs(sx, levels)
    for k, f in enumerate(fl):
        add(f"{nm} leaning flight {k + 1}", f, about=("higher up, where the leg leans faster than plumb storeys can follow, the flights drawn askew, moving in with the face" if k == 0 else None))
    sizes = {}
    for w_, l_, at_ in lands: sizes.setdefault((w_, l_), []).append(at_)
    for k, ((w_, l_), ats) in enumerate(sorted(sizes.items())):
        add(f"{nm} leaning landing {k + 1}", {"type": "box", "width": w_, "length": l_, "height": .2, "at": ats}, about=("their landings" if k == 0 else None))
    if storeys:
        y_, R_, xa_, xb_, z0_ = storeys[-1]
        levels = levels + [(y_, 0, R_, Lf, xa_, xb_, z0_, 0, 0)]
    legs_info[sx] = (levels, steps + st2)
    print(nm, "leaning storeys", len(storeys), "to %.1f" % (levels[-1][0] + 2 * levels[-1][2]))

SU = 1.0             # (the upper flights' width: the walker's circle on any grid finds its way up between their sides)
RMAX = .295          # (a steep flight's highest step: as steep as `steep` goes, the tube is steeper than anything gentler)
WALK_Z = .62         # (half the width the walker needs in a flight: a grid cell's slack and its radius past the tread)
def v_aim(x):        # where in the section the upper stair walks: the middle of its band (the deck's floor line at the least)
    _, _, si, hi = tri(x); lo = -2 * hi / 3 + ZF; up = hi / 3 - 2.3
    return max(lo, (lo + up) / 2)
def y_aim(xw):      # the height of that line over the world's x
    a, b = 0.0, 80.0
    for _ in range(50):
        m = (a + b) / 2; (cx_, cy_), _, (nx, ny) = frame(m)
        if cx_ + v_aim(m) * nx < xw: a = m
        else: b = m
    (cx_, cy_), _, (nx, ny) = frame(a); return cy_ + v_aim(a) * ny

def upper_stairs(sx, levels):
    """from the last switchback's near landing along the curve to the deck's end: steep straight flights (`steep`, up to
    30 on 22 cm, a ship's stair), each ending on a short landing; a level walk first, from the landing to the middle"""
    y, n, R, Lf, xa, xb, z0, _, _ = levels[-1]
    yL = y + 2 * R
    x0 = min(xa, xb) - SW / 2                   # the near landing's inner edge
    zs = sx * (z0 - LD)                         # its far side in z (the flights went +z * sx; this landing is at the foot end)
    walk = (x0 - 1.0, x0 + .02)
    parts = [("walk", {"type": "box", "width": 1.02, "length": r4(abs(zs) + SU / 2), "height": .2,
                       "at": [[r4(sx * (x0 - .49)), r4(yL - .2), r4((zs + sx * SU / 2) / 2), 0]]})]
    x, yy = x0 - 1.0, yL
    xd, yd = floor_pt(DECK)                     # (the deck floor's end, in the world)
    LDU = 1.0
    flights, lands = [], []
    while x > xd + .1:
        # aim at the middle of the section where this flight will end (the deck's floor line near the top); the last
        # one arrives on the deck's floor itself
        best = None
        for nn in list(range(80, 3, -2)) + [3, 2, 1]:
            for q in (.22, .24, .26, .28, .3, .34, .4):
                xe = x - nn * q
                if xe < xd - .01: continue
                last = xe <= xd + .3
                if not last and xe - LDU < xd + .3: continue
                yt = yd if last else y_aim(xe - LDU)
                rt = (yt - yy) / nn; r = min(RMAX, max(.15, rt))
                if last:
                    if not .125 <= rt <= RMAX: continue
                    r = rt
                # (a tread's outer corner may dig into the inner wall's depth a little; the head room is kept clear)
                ok = all(inside((sx * (x - k * q - q / 2), yy + (k + 1) * r + dh, e), .15 if dh > 1 else .03) for k in range(nn) for dh in (.1, 2.2) for e in (-SU / 2, SU / 2))
                # (and the game's walker -- its circle, on the access walk's grid -- fits between the walls from knee to head)
                ok = ok and all(inside((sx * (x - k * q - q / 2), yy + (k + 1) * r + dh, e), 0.0) for k in range(nn) for dh in (.5, 1.1, 1.7) for e in (-WALK_Z, WALK_Z))
                if not last:
                    ok = ok and all(inside((sx * (xe - f * LDU), yy + nn * r + dh, e), .15 if dh > 1 else .03) for f in (.5, 1) for dh in (.1, 2.2) for e in (-SU / 2, SU / 2))
                score = abs(r - rt) + .02 * abs(r - .2) - .002 * nn + (0 if ok else 9)
                if best is None or score < best[0]: best = (score, nn, q, r, ok, last)
        if best is None: raise SystemExit(f"upper stair stuck at x {x:.2f} y {yy:.2f}")
        _, nn, q, r, ok, last = best
        if not ok: print(f"  (upper flight at x {x:.1f} y {yy:.1f}: not all in the hollow)")
        X, Z, yw = flight_foot((sx * x, 0), (-sx, 0), SU)
        flights.append({"type": "flight", "width": SU, "run": q, "rise": r4(r), "base": r4(yy), "top": r4(yy + nn * r), "landing": 0, "steep": True, "soffit": .5,
                        "at": [[r4(X), 0, r4(Z), r4(yw)]]})
        x -= nn * q; yy += nn * r
        if last: break
        lands.append([r4(sx * (x - LDU / 2)), r4(yy - .25), 0, 0])
        x -= LDU
    parts.append(("landings", {"type": "box", "width": LDU, "length": SU, "height": .25, "at": lands}))
    return parts, flights, yL

upper_steps = {}
for sx in (1, -1):
    nm = "north" if sx > 0 else "south"
    levels, steps = legs_info[sx]
    walk, flights, yL = upper_stairs(sx, levels)
    add(f"{nm} stair walk", walk[0][1], about="a level walk from the last switchback to the middle of the leg")
    for k, f in enumerate(flights):
        add(f"{nm} upper flight {k + 1}", f, about=("the steep flights along the curve up to the deck's end" if k == 0 else None))
        if k < len(walk[1][1]["at"]):
            add(f"{nm} upper landing {k + 1}", {**walk[1][1], "at": [walk[1][1]["at"][k]]}, about=("the landings between them" if k == 0 else None))
    n_up = sum(round((f["top"] - f["base"]) / ((f["top"] - f["base"]) / max(1, round((f["top"] - f["base"]) / .2)))) for f in flights)
    upper_steps[sx] = sum(round((f["top"] - f["base"]) / 1) for f in flights)
    print(nm, "upper flights", len(flights), "from %.1f" % yL, [(f["base"], f["top"], f["run"]) for f in flights][:3], "...", flights[-1]["top"])

# ---- the trams: a train of eight capsules in each leg -------------------------------------------------------------
def rail_pt(x, sx=1, off=.7):
    (cx_, cy_), _, (nx, ny) = frame(x); _, _, si, hi = tri(x); v = -2 * hi / 3 + off
    return sx * (cx_ + nx * v), cy_ + ny * v
x_lo = foot_x(Y0 + .3)
while rail_pt(x_lo)[1] > Y0 + .25: x_lo += .05      # (the rail's foot just over the load zone's floor)
rails = []
for sx in (1, -1):
    line = []                                  # (even points along the curve from the foot to the deck's end)
    s_lo = next(t for xx, t in tab if xx >= x_lo) if x_lo < tab[-1][0] else tab[-1][1]
    s_hi = next(t for xx, t in tab if xx >= DECK + 2.5)
    for i in range(0, 121):
        x = x_of_s(s_lo + (s_hi - s_lo) * i / 120)
        px, py = rail_pt(x, sx)
        line.append((px, py))
    for zr in (-.4, .4):
        rails.append([[r4(px), r4(py), zr] for px, py in line])
add("tram rails", {"type": "sweep", "paths": rails, "pitch": True, "step": 3.0, "profile": [[-.04, 0], [.04, 0], [.04, .12], [-.04, .12]], "at": [[0, 0, 0, 0]]},
    about="the tram's track up each leg near its inner edge, from the load zone to the top")
caps = []
for sx in (1, -1):
    s_lo = next(t for xx, t in tab if xx >= x_lo)
    for k in range(8):
        x = x_of_s(s_lo - 1.6 - 1.95 * k)
        px, py = rail_pt(x, sx, .7 + .62)
        caps.append([r4(px), r4(max(Y0 + .3, py - .75)), 0, 0])
add("tram capsules", {"type": "loft", "axis": "y", "sides": 10, "smooth": 2, "at": caps,
                      "sections": [{"s": 0, "a": .35, "b": .3}, {"s": .25, "a": .72, "b": .62}, {"s": 1.2, "a": .74, "b": .64}, {"s": 1.5, "a": .45, "b": .4}, {"s": 1.6, "a": .05, "b": .05}]},
    about="a train of eight five-seat capsules parked at the foot of each leg -- barrels that swing to stay upright as the train climbs")
print("capsules from y %.1f to %.1f" % (min(c[1] for c in caps), max(c[1] for c in caps)))
# the ride: a `lift` marker from the load zone to the deck's end (the game's way up, 4 minutes as a click)
for sx in (1, -1):
    nm = "north" if sx > 0 else "south"
    bx = sx * 78.0
    tx, ty = floor_pt(DECK + .3, sx)
    add(f"{nm} tram", {"type": "marker", "role": "lift", "at": [[bx, Y0, 0, 0]], "data": {"dx": r4(tx - bx), "dy": r4(ty - Y0), "dz": 0}},
        about=f"the {nm} tram: board in the load zone, out at the deck's end")

# ==== THE SITE: the Gateway Arch National Park on its OpenStreetMap plan ========================================
from geom import clip
from osmplan import Site, ATTRIBUTION
S_ = Site("gateway-arch", origin=(38.6247, -90.1848), yaw=72.34)      # (the arch's plane turned onto x)
_r = S_.find(name="Gateway Arch")[0].outer
OX = (min(p[0] for p in _r) + max(p[0] for p in _r)) / 2
_mid = [p[1] for p in _r if abs(p[0] - OX) < 10]; OZ = (min(_mid) + max(_mid)) / 2
def LP(p): return (p[0] - OX, p[1] - OZ)
print("OSM: the arch's outline %.1f m between its ends" % (max(p[0] for p in _r) - min(p[0] for p in _r)))

CELL, TX0, TX1, TZ0, TZ1 = 5.0, -250.0, 250.0, -335.0, 105.0
MUSEUM = [(-30, -155, 30, -60), (-15, -60, 15, -10), (-100, -10, 100, 10)]   # the visitor center under the lawn (cells)
SKY = (-30, -155, 30, -150)                     # the glass roof behind the west entrance
PADS = [(80, -10, 100, 10), (-100, -10, -80, 10)]
def in_rects(x, z, rects): return any(a <= x <= c and b <= z <= d for a, b, c, d in rects)
def cell_in(i, j, rects):                       # the cell whose low corner is grid point (i, j)
    x, z = TX0 + (i + .5) * CELL, TZ0 + (j + .5) * CELL
    return any(a < x < c and b < z < d for a, b, c, d in rects)
STAIR_X, ST_Z0, ST_Z1 = 30.0, 45.0, 78.1        # the Grand Staircase: 60 m wide, from the arch grounds down to the levee
LEVEE_Y = -10.0
def h0(x, z):
    if z > ST_Z1: return LEVEE_Y
    if z > 45: return LEVEE_Y * (z - 45) / 37
    if z >= -100: return 0.0
    if z >= -150: return -(-100 - z) / 50          # the lawn over the museum sloping down to the west entrance
    return -1.0 - min(1.0, (-150 - z) / 55)
PLAZA = (-10.0, -190.0, 10.0, -160.0)           # the sunken entrance plaza round the reflecting pool
def H(x, z):
    if abs(z + 155) < .01 and abs(x) <= 10.01: return Y0
    if abs(x) < STAIR_X - .01 and ST_Z0 < z < 82: return -10.5     # (under the Grand Staircase)
    a, b, c, d = PLAZA
    dx = max(0, a - x, x - c); dz = (b - z) if z < b else (z - d if z > d else 0)
    bowl = Y0 + .2 * dx + (.12 if z < b else .6) * dz
    return round(min(h0(x, z), bowl), 3)
NX, NZ = int((TX1 - TX0) / CELL) + 1, int((TZ1 - TZ0) / CELL) + 1
def null_main(i, j):                            # a point every cell round which is the museum's
    return all(cell_in(i + di, j + dj, MUSEUM) for di in (-1, 0) for dj in (-1, 0))
rows = []
for j in range(NZ):
    z = TZ0 + j * CELL
    rows.append(" ".join("-" if null_main(i, j) else ("%g" % H(TX0 + i * CELL, z)) for i in range(NX)))
add("ground", {"type": "terrain", "cell": CELL, "origin": [TX0, TZ0], "base": -12, "bottom": False, "heights": rows, "walked": True, "at": [[0, 0, 0, 0]]},
    about="THE PARK: the arch grounds, the lawn sloping down over the museum to the sunken west entrance, the embankment to the levee, Luther Ely Smith Square to the west")
roof_cells = lambda i, j: cell_in(i, j, MUSEUM) and not cell_in(i, j, [SKY] + PADS)
rows = []
for j in range(NZ):
    z = TZ0 + j * CELL
    rows.append(" ".join(("%g" % H(TX0 + i * CELL, z)) if any(roof_cells(i + di, j + dj) for di in (-1, 0) for dj in (-1, 0) if 0 <= i + di < NX - 1 and 0 <= j + dj < NZ - 1) else "-" for i in range(NX)))
YR = -1.2                                       # the museum's ceiling
add("museum roof", {"type": "terrain", "cell": CELL, "origin": [TX0, TZ0], "base": YR, "heights": rows, "walked": True, "at": [[0, 0, 0, 0]]},
    about="the lawn over the visitor center and museum (its underside the ceiling)")
def tri_h(x, z):                                # the ground's height as its triangles have it
    i = min(NX - 2, max(0, int((x - TX0) // CELL))); j = min(NZ - 2, max(0, int((z - TZ0) // CELL)))
    fx, fz = (x - TX0) / CELL - i, (z - TZ0) / CELL - j
    xa, za = TX0 + i * CELL, TZ0 + j * CELL
    a, b, c, d = H(xa, za), H(xa + CELL, za), H(xa + CELL, za + CELL), H(xa, za + CELL)
    if abs(a - c) <= abs(b - d):                # (split a-c)
        return a + (b - a) * fx + (c - b) * fz if fx >= fz else a + (c - d) * fx + (d - a) * fz
    return a + (b - a) * fx + (d - a) * fz if fx + fz <= 1 else c + (d - c) * (1 - fx) + (b - c) * (1 - fz)

# ---- the visitor center and museum under the lawn (2018 west entrance; the 1976 museum under the arch) -----------
from kit import tiles, split
mus_rects = split([r for r in MUSEUM], 20.0)
D.slabs("museum floor", mus_rects, Y0 - 7.0, h=7.0, about="the museum's floor, terrazzo, on its fill down to the foundations")
add("skylight", {"type": "box", "width": 60, "length": 5, "height": .2, "kind": "glass", "at": [[0, YR, -152.5, 0]]},
    about="the glass roof behind the west entrance, its edge flush with the lawn")
# the crescent of glass: the west entrance (OSM's Visitor Center), concave to the plaza, doors in its middle
arc = lambda t: (15 * math.sin(t), -155 + 7 * math.cos(t) ** 1.0)
def arc_pts(t0, t1, n=8): return [[r4(15 * math.sin(t0 + (t1 - t0) * k / n)), Y0, r4(-155 + 7 * math.cos(t0 + (t1 - t0) * k / n))] for k in range(n + 1)]
T_ = math.pi / 2; TD = .16
add("entrance glass", {"type": "sweep", "paths": [arc_pts(-T_, -TD), arc_pts(TD, T_)], "kind": "glass", "step": 1,
                       "profile": [[-.05, 0], [.05, 0], [.05, r4(YR - Y0)], [-.05, r4(YR - Y0)]], "at": [[0, 0, 0, 0]]},
    about="THE WEST ENTRANCE (2018): a crescent of glass facing the Old Courthouse, its doors in the middle")
add("entrance mullions", {"type": "box", "width": .12, "length": .12, "height": r4(YR - Y0), "at":
                          [[r4(15 * math.sin(t)), Y0, r4(-155 + 7 * math.cos(t) - .1), 0] for t in [(-T_ + k * (T_ - TD) / 6) for k in range(7)] + [(TD + k * (T_ - TD) / 6) for k in range(7)]]},
    about="its mullions")
add("plaza paving", {"type": "box", "width": 20, "length": 35, "height": .04, "walked": True, "at": [[0, Y0, -172.5, 0]]},
    about="the sunken entrance plaza, granite")
add("reflecting pool", {"type": "column", "radius": 6.2, "height": .35, "sides": 32, "at": [[0, Y0, -163.4, 0]]},
    about="the reflecting pool before the entrance (OSM)")
add("pool water", {"type": "column", "radius": 5.9, "height": .37, "sides": 32, "at": [[0, Y0, -163.4, 0]]}, about="its water")
# inside: the lobby and the museum's galleries, the ticket desk, benches, the cases of the exhibits
add("ticket desk", {"type": "box", "width": 3.0, "length": 1.2, "height": 1.1, "at": [[-3.4, Y0, -128, 0], [0, Y0, -128, 0], [3.4, Y0, -128, 0]]}, about="the ticket and information counters, three with a way through between them (a counter top is not a floor)")
cases = [[x, Y0, z, 0] for x in (-22, -14, 14, 22) for z in (-115, -100, -85, -70)] + [[x, Y0, z, 0] for x in (-60, -45, -30, 30, 45, 60) for z in (-4, 4)]
add("exhibit cases", {"type": "box", "width": 2.4, "length": 1.2, "height": 1.0, "at": cases}, about="the museum's exhibit cases (westward expansion, the building of the arch)")
add("exhibit case glass", {"type": "box", "width": 2.3, "length": 1.1, "height": .8, "kind": "glass", "at": [[x, y + 1.0, z, a] for x, y, z, a in cases]}, about="their glass")
add("gallery walls", {"type": "box", "width": .3, "length": 14, "height": 3.0, "at": [[x, Y0, -92, 0] for x in (-18, 18)] + [[-1.5 + 0, Y0, z, math.pi / 2] for z in ()]},
    about="the galleries' partitions")
add("lobby lights", {"type": "box", "width": .25, "length": 80, "height": .05, "at": [[x, r4(YR - .05), -105, 0] for x in (-24, -16, -8, 0, 8, 16, 24)]},
    about="light strips along the lobby's ceiling")
add("benches", {"type": "box", "width": 3.0, "length": .6, "height": .45, "at": [[x, Y0, z, 0] for x in (-6, 6) for z in (-110, -80, -50)] + [[x, Y0, 0, 0] for x in (-20, 0, 20)]},
    about="benches")
# the granite round the feet, over the load zones: the leg's triangle cut out of it
def corner_at(u_k, v_k, y, sx=1):               # where the leg's edge (u_k, v_k at a unit side) passes height y
    lo, hi = 70.0, 110.0
    for _ in range(60):
        m = (lo + hi) / 2
        (cx_, cy_), _, (nx, ny) = frame(m); s = side(cy_)
        yy = cy_ + ny * v_k * s
        if yy > y: lo = m
        else: hi = m
    (cx_, cy_), _, (nx, ny) = frame(lo); s = side(cy_)
    return sx * (cx_ + nx * v_k * s), u_k * s
xa_, _ = corner_at(0, -2 * H1 / 3, 0.0); xb_, zb_ = corner_at(.5, H1 / 3, 0.0)
print("the leg at the ground: inner edge x %.2f, outer face x %.2f, %.2f wide" % (xa_, xb_, 2 * zb_))
PT, PB = .02, YR
for sx in (1, -1):
    for sz in (1, -1):
        poly = [(80, 10 * sz), (100, 10 * sz), (100, 0), (xb_, 0), (xb_, zb_ * sz), (xa_, 0), (80, 0)]
        poly = [(r4(sx * x), r4(z)) for x, z in poly]
        add(f"{'north' if sx > 0 else 'south'} foot granite {'e' if sz > 0 else 'w'}", {"type": "prism", "plan": {"points": [list(p) for p in poly]}, "height": r4(PT - PB), "walked": True, "at": [[0, PB, 0, 0]]},
            about=("the granite round the foot of the leg, over its load zone" if sx > 0 and sz > 0 else None))

# ---- the walks: Dan Kiley's curving walkways, tree-lined, and the park's paths (OSM) ------------------------------
def skip_pt(x, z):
    return (abs(x) < STAIR_X + 1 and ST_Z0 - 1 < z < 84) or in_rects(abs(x), z, [(74, -11, 101, 11)]) or z > 81 or not (TX0 + 1 < x < TX1 - 1 and TZ0 + 1 < z)
def dense(line, step=4.0):
    out = []
    for p, q in zip(line, line[1:]):
        n = max(1, math.ceil(math.hypot(q[0] - p[0], q[1] - p[1]) / step))
        out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
    return out + [line[-1]]
def runs(line):
    cur, out = [], []
    for x, z in dense(line):
        if skip_pt(x, z):
            if len(cur) > 1: out.append(cur)
            cur = []
        else: cur.append((x, z))
    if len(cur) > 1: out.append(cur)
    return out
from geom import inside as in_poly
PARK = [LP(p) for p in S_.find(name="Gateway Arch National Park")[0].outer]
LES = [LP(p) for p in S_.find(name="Luther Ely Smith Square")[0].outer]
trail, walks = [], []
for f in S_.features:
    hw = f.tags.get("highway")
    if hw not in ("footway", "pedestrian", "cycleway", "path", "steps"): continue
    for ring in f.rings[:1]:
        line = [LP(p) for p in ring]
        if f.tags.get("area") == "yes" or (hw == "pedestrian" and len(line) > 3 and line[0] == line[-1]): continue
        if f.name != "Gateway Arch Trail" and not any(in_poly(x, z, PARK) or in_poly(x, z, LES) for x, z in line): continue
        for r in runs(line):
            pts3 = [[r4(x), r4(tri_h(x, z)), r4(z)] for x, z in r]
            (trail if f.name == "Gateway Arch Trail" else walks).append(pts3)
add("walkways", {"type": "sweep", "paths": trail, "step": 4, "profile": [[-2.2, -.15], [2.2, -.15], [2.2, .05], [-2.2, .05]], "walked": True, "at": [[0, 0, 0, 0]]},
    about="the Gateway Arch Trail: Kiley's curving walkways from the legs round the grounds (OSM)")
add("paths", {"type": "sweep", "paths": walks, "step": 4, "profile": [[-1.2, -.15], [1.2, -.15], [1.2, .05], [-1.2, .05]], "walked": True, "at": [[0, 0, 0, 0]]},
    about="the park's other paths, Luther Ely Smith Square's and the riverfront's (OSM)")
print("walkways", len(trail), "paths", len(walks))
# the trees: London planes in double rows along the walkways (they replaced Kiley's Rosehill ashes in 2016-18)
trees = []
for line in [l for f in S_.find(name="Gateway Arch Trail") for l in [[LP(p) for p in f.outer]]]:
    d = dense(line, 1.0); acc = 0
    for k in range(1, len(d)):
        acc += math.hypot(d[k][0] - d[k - 1][0], d[k][1] - d[k - 1][1])
        if acc < 9.0: continue
        acc = 0
        (x0_, z0_), (x1_, z1_) = d[k - 1], d[k]; l_ = math.hypot(x1_ - x0_, z1_ - z0_) or 1
        nx_, nz_ = -(z1_ - z0_) / l_, (x1_ - x0_) / l_
        for off in (-5.0, 5.0):
            x, z = d[k][0] + nx_ * off, d[k][1] + nz_ * off
            if skip_pt(x, z) or abs(x) > TX1 - 3 or z < TZ0 + 3 or z > 42: continue
            if in_rects(x, z, [(a - 3, b - 3, c + 3, e + 3) for a, b, c, e in MUSEUM]): continue
            if min(math.hypot(x - sx * 91, z) for sx in (1, -1)) < 22: continue
            if any(math.hypot(x - t[0], z - t[2]) < 6 for t in trees): continue
            trees.append([r4(x), r4(tri_h(x, z)), r4(z), r4((len(trees) * 2.39996) % (2 * math.pi))])
for g in range(5):
    add(f"plane trees {g + 1}", {"type": "marker", "role": "plant", "at": trees[g::5], "data": {"kind": "tree", "species": "plane", "seed": 4100 + 37 * g, "height": r4(11.5 + 1.2 * g)}},
        about=("London plane trees in rows along the walkways (the flora grows them)" if g == 0 else None))
print("trees", len(trees))
# the ponds of the grounds' north and south ends (OSM), as far as the site goes
for nm in ("North Pond", "South Pond"):
    poly = [LP(p) for p in S_.find(name=nm)[0].outer]
    poly = clip(clip(poly, lambda p: TX1 - 2 - p[0]), lambda p: p[0] - (TX0 + 2))
    if len(poly) >= 3:
        add(nm.lower(), {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in poly]}, "height": .06, "at": [[0, r4(min(tri_h(x, z) for x, z in poly) - .02), 0, 0]]},
            about=f"the {nm} of the grounds (OSM; the part of it on this site)")

# ---- the riverfront: the Grand Staircase, Leonor K. Sullivan Boulevard, the levee, the Mississippi ------------------
NST = 22; RISE_G = -LEVEE_Y / (3 * NST); RUN_G = .38
zf = ST_Z1
for k in range(3):
    base = LEVEE_Y + k * NST * RISE_G
    land = 3.0 if k < 2 else 2.0
    X, Z, yw = flight_foot((0, zf), (0, -1), 2 * STAIR_X)
    add(f"grand staircase {k + 1}", {"type": "flight", "width": 2 * STAIR_X, "run": RUN_G, "rise": r4(RISE_G), "base": r4(base), "top": r4(base + NST * RISE_G), "landing": land, "ground": -12,
                                     "at": [[r4(X), 0, r4(Z), r4(yw)]]},
        about=("THE GRAND STAIRCASE from the arch grounds down to the levee: %d steps in three flights" % (3 * NST) if k == 0 else None))
    zf -= NST * RUN_G + land
print("grand staircase top at z %.2f" % zf)
sl = LEVEE_Y / 35.0
add("staircase cheeks", {"type": "prism", "plan": {"rect": [.8, 36.0]}, "height": r4(.8 - sl * (-18.0) - (-12) + sl * 0 - 18.0 * 0) if False else r4(.8 + sl * 18.0 + 12), "slope": [0, r4(sl)],
                         "at": [[r4(sx * (STAIR_X + .4)), -12, 63.0, 0] for sx in (1, -1)]},
    about="the granite cheek walls either side of the Grand Staircase")
add("boulevard", {"type": "box", "width": 500, "length": r4(95 - ST_Z1), "height": .06, "walked": True, "at": [[0, LEVEE_Y, r4((95 + ST_Z1) / 2), 0]]},
    about="Leonor K. Sullivan Boulevard along the levee")
add("promenade", {"type": "box", "width": 500, "length": 10, "height": .08, "walked": True, "at": [[0, LEVEE_Y, 100.0, 0]]},
    about="the riverfront promenade")
lv = ["%g" % (LEVEE_Y - .9 * j) for j in range(6)]
add("levee", {"type": "terrain", "cell": 5, "origin": [TX0, 105.0], "base": -16, "bottom": False, "walked": True,
              "heights": [" ".join([lv[j]] * NX) for j in range(6)], "at": [[0, 0, 0, 0]]},
    about="the cobbled levee sloping into the river")
add("mississippi", {"type": "box", "width": 500, "length": 240, "height": 1.8, "at": [[0, -15.2, 240.0, 0]]},
    about="the Mississippi (its far bank in Illinois, 500 m off)")

# ---- the definition and its finish ----------------------------------------------------------------------------------
D.first(["ground", "levee", "mississippi"] + [n for n in D.build if n.startswith("museum floor")])
TOP = cy(0) + tri(0)[1] / 3
n_steps = {sx: legs_info[sx][1] + sum(int(round((f["top"] - f["base"]) / .2)) for k, f in D.parts.items() if k.startswith(("north" if sx > 0 else "south") + " upper flight")) for sx in (1, -1)}
D.write(f"assets/architecture/{NAME}.json", "Gateway Arch",
        "THE GATEWAY ARCH, St Louis (Eero Saarinen, 1963-65): a weighted catenary of stainless steel %.1f m high and %.1f m wide "
        "between the outer faces of its feet, its section an equilateral triangle 54 ft a side at the ground and 17 ft at the top -- "
        "a flat face outside the curve, an edge inside -- one hollow sweep, its 142 sections' seams standing out. Inside: the "
        "observation deck at the top (a curved floor %.1f m wide, 16 windows a side), a tram of eight capsules in each leg "
        "(a `lift` marker: the load zone to the deck's end) and the emergency stairs (%d steps in the north leg: switchbacks "
        "up the outer face, then steep flights along the curve). Under the lawn the visitor center and museum, entered from the "
        "west by the glass crescent of 2018 off a sunken plaza with its reflecting pool; round it the park: the lawns, Kiley's "
        "curving walkways lined with London planes, the ponds, the Grand Staircase down to Leonor K. Sullivan Boulevard and the "
        "cobbled levee on the Mississippi; Luther Ely Smith Square on the axis to the west. Plan and paths: %s "
        "(code/tools/archgen/osm/gateway-arch.json). (code/tools/archgen/gateway_arch.py)" % (TOP, 2 * xb_, wf, n_steps[1], ATTRIBUTION),
        era="1963-1965", region="United States", railing=False)
STEEL = [n for n in D.build if n.startswith(("north ", "south ")) and any(w in n for w in ("stair", "flight", "landing"))]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Gateway Arch", "building": f"architecture/{NAME}",
    "_about": "The Gateway Arch (code/tools/archgen/gateway_arch.py): polished stainless steel plates in seams, the deck's windows dark, inside the carbon-steel wall painted grey; the park's lawns, concrete walks, granite.",
    "stone": {"color": "#c9ced3", "accent": "#9aa1a8", "pat": "plaster"},
    "rules": [
        {"parts": ["deck windows"], "color": "#1e2226", "accent": "#15181b", "pat": "plaster", "_about": "the windows"},
        {"parts": ["shell"], "pattern": "roofs/sheet metal", "palette": "chrysler-steel", "moss": False, "_about": "the stainless steel skin, its plates in seams (inside too: the inner wall is not told apart)"},
        {"parts": ["seams"], "color": "#e4e8ec", "accent": "#b9c0c6", "pat": "plaster", "moss": False, "_about": "the seams catching the light"},
        {"parts": ["deck lining"], "color": "#cfc9bc", "accent": "#c2bcae", "pat": "plaster", "moss": False, "_about": "the deck's painted inner wall"},
        {"parts": ["deck ledges"], "color": "#6b6f7c", "accent": "#5d616d", "pat": "plaster", "_about": "the padded ledges"},
        {"parts": ["lobby lights"], "color": "#fffcf2", "accent": "#fff8e8", "pat": "plaster", "_about": "the light strips"},
        {"parts": ["deck floor"], "color": "#5a5f6e", "accent": "#4c5160", "pat": "plaster", "_about": "the deck's carpet"},
        {"parts": ["tram capsules"], "color": "#eef0ee", "accent": "#c9cdca", "pat": "plaster", "_about": "the capsules, white, their doors glazed"},
        {"parts": ["tram rails"] + STEEL, "color": "#6e7378", "accent": "#5d6267", "pat": "plaster", "moss": False, "_about": "the steel stairs and track"},
        {"parts": [n for n in D.build if "foot granite" in n] + ["plaza paving", "reflecting pool", "staircase cheeks", "promenade"] + [n for n in D.build if n.startswith("grand staircase")], "pattern": "floors/flagstones", "palette": "granite", "_about": "granite round the feet, the plaza, the Grand Staircase"},
        {"parts": ["pool water", "mississippi", "north pond", "south pond"], "color": "#4f6a6c", "accent": "#435b5d", "pat": "plaster", "_about": "water"},
        {"parts": ["walkways", "paths"], "pattern": "stone/plaster", "palette": "concrete-white", "_about": "the walks, pale concrete"},
        {"parts": ["boulevard"], "color": "#55575a", "accent": "#4a4c4f", "pat": "plaster", "_about": "the boulevard"},
        {"parts": ["levee"], "pattern": "stone/pebbles", "palette": "granite", "_about": "the levee's cobbles"},
        {"parts": ["ground", "museum roof"], "surface": "floor", "pattern": "materials/grass", "palette": "lawn", "_about": "the lawns"},
        {"parts": ["ground", "museum roof"], "color": "#eeebe4", "accent": "#e2ded5", "pat": "plaster", "_about": "the museum's walls and ceiling, the banks' earth faces"},
        {"parts": [n for n in D.build if n.startswith("museum floor")], "pattern": "floors/flagstones", "palette": "travertine", "_about": "the museum's terrazzo"},
        {"parts": ["entrance glass", "skylight", "exhibit case glass"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "_about": "the glass"},
        {"pattern": "stone/plaster", "palette": "concrete-white"}]})
print(NAME, "top %.2f, %.2f between the feet' outer faces; steps north %d south %d" % (TOP, 2 * xb_, n_steps[1], n_steps[-1]),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
