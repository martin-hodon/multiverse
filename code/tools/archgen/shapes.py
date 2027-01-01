# The profiles' own arithmetic (code/js/arch/profiles.js), for placing things ON them: how tall a dome of a given profile
# stands, and at what height it has narrowed to a given radius -- where a lantern of that radius can sit on it.
import math

def onion_height(a, bulge=1.25, neck=1.0):
    R1, R2 = a * max(1, bulge), a * max(.05, neck)
    yc = math.sqrt(max(0, R1 * R1 - a * a))
    return yc + math.sqrt(R1 * R1 + 2 * R1 * R2)

def onion_y_at(a, r, bulge=1.25, neck=1.0):
    """the height near the tip where an onion is r across its radius (on its concave neck)"""
    R2, H = a * max(.05, neck), onion_height(a, bulge, neck)
    return H - math.sqrt(max(0, R2 * R2 - (R2 - r) ** 2))

def bell_height(a, waist=.78, lift=1.0):
    return a * (lift + waist)

def tent_y_at(a, rise, r):
    """a cone (trigonal) `rise` tall over radius a: the height at which it is r across"""
    return rise * (1 - r / a)

def bell_y_at(a, r, waist=.78, lift=1.0):
    """the height at which a bell's round crown is r across (r <= its waist)"""
    R2, cy = a * waist, a * lift
    return cy + math.sqrt(max(0, R2 * R2 - r * r))


# PLANS (build.js planPoints' winding: x0*z1 - x1*z0 summing negative, the outside on each edge's left), for setting
# things out round an outline as the engine does: insetPoints' mitred offset, and each edge's frame
def inset_points(pts, d):
    """the outline `pts` moved in by `d` (out if negative), each corner mitred"""
    n = len(pts); lines = []
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, z1 - z0); ex, ez = (x1 - x0) / L, (z1 - z0) / L
        lines.append((x0 + ez * d, z0 - ex * d, ex, ez))
    out = []
    for i in range(n):
        xa, za, ea, fa = lines[i - 1]; xb, zb, eb, fb = lines[i]
        u = ((xb - xa) * fb - (zb - za) * eb) / (ea * fb - fa * eb)
        out.append([round(xa + ea * u, 4), round(za + fa * u, 4)])
    return out


def plan_edges(pts):
    """each edge of an outline: its middle, direction `e`, inward normal `n_in`, length, and the yaw laying a part's x along it"""
    out = []
    for i in range(len(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        L = math.hypot(x1 - x0, z1 - z0); ex, ez = (x1 - x0) / L, (z1 - z0) / L
        out.append({"mid": ((x0 + x1) / 2, (z0 + z1) / 2), "e": (ex, ez), "n_in": (ez, -ex), "L": L, "yaw": math.atan2(-ez, ex)})
    return out


# WAISTED SOLIDS OF REVOLUTION (2026-12-22, brasilia_cathedral.py): the meridian of a hyperboloid -- or of a softer
# waist -- and RIBS laid along it, as loft sections (axis y; place a rib at plan bearing phi with yaw -phi: the engine
# turns local +x to (cos yaw, -sin yaw)), and the flat PANELS between neighbouring ribs (glass, infill).
def hyperboloid_r(y, r0, rw, yw, r1=None, h=None):
    """the radius at y of a hyperboloid of one sheet (a ruled surface) r0 at y 0, drawn in to rw at yw; above the
    waist its own sheet through r1 at h when given (a crown flaring faster or slower than the foot)"""
    c0 = yw / math.sqrt((r0 / rw) ** 2 - 1)
    c = c0 if y <= yw or r1 is None else (h - yw) / math.sqrt((r1 / rw) ** 2 - 1)
    return rw * math.sqrt(1 + ((y - yw) / c) ** 2)


def waisted_r(y, r0, rw, yw, r1, h, p0=1.5, p1=1.5):
    """a waist drawn in smoothly, vertical at the waist: rw + (r0 - rw)(1 - y/yw)^p0 below it, rw + (r1 - rw)
    ((y - yw)/(h - yw))^p1 above -- a curved rib's line (the boomerangs of Brasilia), a cooling tower's softer one"""
    if y <= yw: return rw + (r0 - rw) * max(0.0, 1 - y / yw) ** p0
    return rw + (r1 - rw) * min(1.0, (y - yw) / (h - yw)) ** p1


def rib_sections(meridian, stations, n=2.0):
    """loft sections for a rib whose middle line is meridian(y) out from the axis: stations [(y, out, in, half_width)]
    -- `out` its depth outward of the line, `in` inward, half_width round -- (`n` the section: 2 an ellipse, under 2 a
    lozenge, the ridge outward)"""
    return [{"s": round(y, 4), "u": round(meridian(y), 4), "a": round(o, 4), "a2": round(i, 4), "b": round(w, 4), "n": n}
            for y, o, i, w in stations]


def bay_panel_sections(meridian, ys, count, t=.04, trim=0.0, n=4.0):
    """loft sections for the flat panel across one bay of `count` ribs round: the chord between neighbouring ribs'
    middle lines at each y, t thick (half), `trim` short of each rib's line; place it at the bay's middle bearing"""
    h = math.pi / count
    return [{"s": round(y, 4), "u": round(meridian(y) * math.cos(h), 4), "a": t, "b": round(max(.02, meridian(y) * math.sin(h) - trim), 4), "n": n}
            for y in ys]
