# hornlib.py (2026-12-21, code/tools/creaturegen/rework/living3/): HORN CENTRELINES for `horn` shapes ([x, y, z, r] points), shared
# by kudu.py (spiral), sable.py (scimitar) and addax.py (spiral). Pure functions: importing this has no side effects.
import math

def nrm(v):
    l = math.sqrt(sum(x * x for x in v)); return [x / l for x in v]

def crs(p, q):
    return [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]

def spiral_horn(base, axis, length, turns, rho, r0, n=50, side=(0, 0, 1)):
    """an OPEN SPIRAL horn's points [x, y, z, r] for a `horn` shape: a helix of `turns` round the line from `base` along
    `axis` (`length` m), its radius off that line rho(t) (t 0 base .. 1 tip; the first point on the base), the horn's
    girth r0 at the base tapering to 0. `side` fixes the helix's phase (the turn starts away from it); mirror the shape for
    the pair (the twist mirrors with it, as a real pair's does). Kudu, addax, nyala, eland, markhor, blackbuck; a ram's
    curl is the same helix round a sideways axis with few turns and a large rho."""
    AX = nrm(axis); U = nrm(crs(AX, side)); V = crs(AX, U); out = []
    for i in range(n):
        t = i / (n - 1); ang = 2 * math.pi * turns * t; rr = rho(t)
        p = [base[j] + AX[j] * length * t + rr * (math.cos(ang) * U[j] + math.sin(ang) * V[j]) - rho(0) * U[j] for j in range(3)]
        out.append([round(v, 4) for v in p] + [round(r0 * (1 - t) ** 0.85 + 0.002 if i < n - 1 else 0.0, 4)])
    return out

def scimitar(base, length, th0, th1, r0, spread, n=40):
    """a SCIMITAR horn [x, y, z, r] points: the centreline's heading turns evenly from th0 to th1 (degrees from +x in the
    side plane; 100 = up, a little back; 190 = back, a little down), `spread` metres outward (z) at the tip. Sable, roan,
    oryx (th1 ~ 120: nearly straight), scimitar oryx, ibex (a thick r0)"""
    p = list(base); out = []; ds = length / (n - 1)
    for i in range(n):
        t = i / (n - 1)
        out.append([round(p[0], 4), round(p[1], 4), round(base[2] + spread * t ** 1.3, 4), round(r0 * (1 - t) ** 0.8 + 0.002 if i < n - 1 else 0.0, 4)])
        a = math.radians(th0 + (th1 - th0) * t)
        p[0] += math.cos(a) * ds; p[1] += math.sin(a) * ds
    return out
