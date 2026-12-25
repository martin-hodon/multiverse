# GREEK THEATRE PARTS (2026-12-22, built for Epidaurus): the cavea as WEDGES (kerkides) of seat rows, each wedge one set of
# sweeps placed by instances; the radial stairways as one stepped section placed on every aisle line; the seats of
# honour (proedria) with their backs and arms; and the THREE-CENTRED plan -- the middle of the cavea drawn about the
# orchestra's centre, its two sides about centres moved back across it, so the rows open outward toward the ends.
#
# Frame: the orchestra's centre at the origin, the cavea's axis toward -z; an angle th is measured from -z toward +x
# (the point at radius r is (r sin th, -r cos th)); y up from the orchestra floor.
#
#     cav = Cavea(R0, wedge=17.5, central=8, side_wedge=14.5, sides=2, e=3.5)
#     cav.wedges(half=False)        -> [(region, mid angle, angle)]   (region "c" about O, "e"/"w" about the side centres)
#     cav.place(region, th)         -> [x, 0, z, yaw]: the placement that turns a part drawn on -z about the origin there
#     cav.path(r, y, step)          -> the compound curve at radius r (as measured in the middle), west end to east end
#     cav.locate(x, z)              -> (r, d): the radius-equivalent and the distance out past the cavea's end lines
#     tier(D, name, cav, rows, ...) -> the rows of a tier as instanced wedge sweeps
#     stair_section(levels, ...)    -> a stepped outline [[r, y], ...];  stairs(D, name, cav, section, aisles)
import math
from kit import r4

D2R = math.pi / 180


def u_of(th):
    return math.sin(th), -math.cos(th)


class Cavea:
    """the plan of a cavea of `central` wedges of `wedge` degrees about the orchestra's centre, and `sides` wedges of
    `side_wedge` degrees each side about a centre `e` metres back across the orchestra along the junction's radius (e 0:
    a plain circle). R0 the front row's front radius in the middle; a side wedge's rows are at r + e about its centre."""

    def __init__(self, R0, wedge=17.5, central=8, side_wedge=14.5, sides=2, e=3.5):
        self.R0, self.W, self.nc, self.Ws, self.ns, self.e = R0, wedge * D2R, central, side_wedge * D2R, sides, e
        self.thj = self.W * central / 2                      # the junction: where the side arcs take over
        self.the = self.thj + self.Ws * sides                # the end line's angle, about the side centre
        ux, uz = u_of(self.thj)
        self.C = {"c": (0.0, 0.0), "e": (-e * ux, -e * uz), "w": (e * ux, -e * uz)}
        self.off = {"c": 0.0, "e": e, "w": e}

    def wedges(self, split=1, whole_end=False):
        """every wedge (each cut in `split` equal parts; `whole_end`: the outermost side wedges left whole -- Epidaurus'
        upper tier, 22 wedges over the lower 12): (region, its middle angle about its centre, its angle)"""
        out = []
        for k in range(self.nc * split):
            a = self.W / split
            out.append(("c", -self.thj + a * (k + .5), a))
        for s, reg in ((1, "e"), (-1, "w")):
            for j in range(self.ns):
                n = 1 if (whole_end and j == self.ns - 1) else split
                for k in range(n):
                    a = self.Ws / n
                    out.append((reg, s * (self.thj + self.Ws * j + a * (k + .5)), a))
        return out

    def aisles(self, split=1, whole_end=False):
        """the stairs' lines: (region, angle about its centre), both ends included"""
        out = [("c", -self.thj + self.W / split * k) for k in range(self.nc * split + 1)]
        for s, reg in ((1, "e"), (-1, "w")):
            for j in range(self.ns):
                n = 1 if (whole_end and j == self.ns - 1) else split
                out += [(reg, s * (self.thj + self.Ws * j + self.Ws / n * k)) for k in range(1, n + 1)]
        return out

    def place(self, reg, th, y=0.0):
        cx, cz = self.C[reg]
        return [r4(cx), r4(y), r4(cz), r4(-th)]

    def point(self, reg, th, r):
        """the point at radius r (middle measure) on the line at angle th about the region's centre"""
        cx, cz = self.C[reg]; ux, uz = u_of(th); rr = r + self.off[reg]
        return cx + rr * ux, cz + rr * uz

    def path(self, r, y, step=2.0, ends=0.0):
        """the compound curve at radius r, west end to east end (th rising: a sweep's +u then points in to the orchestra);
        `ends` metres cut off (+) or carried on (-) at each end along the curve"""
        pts = []
        def arc(reg, a0, a1):
            rr = r + self.off[reg]; n = max(1, int(math.ceil(abs(a1 - a0) * rr / step)))
            for k in range(n + 1):
                x, z = self.point(reg, a0 + (a1 - a0) * k / n, r)
                if not pts or math.hypot(pts[-1][0] - x, pts[-1][2] - z) > 1e-3: pts.append([r4(x), r4(y), r4(z)])
        de = ends / (r + self.e)
        arc("w", -self.the + de, -self.thj); arc("c", -self.thj, self.thj); arc("e", self.thj, self.the - de)
        return pts

    def locate(self, x, z):
        """(r, d): the radius this point stands at as the rows count it, and how far it lies out past the end line (<= 0
        inside the cavea's angle)"""
        tho = math.atan2(x, -z)
        if abs(tho) <= self.thj: return math.hypot(x, z), -1.0
        reg = "e" if tho > 0 else "w"; s = 1 if tho > 0 else -1
        cx, cz = self.C[reg]; dx, dz = x - cx, z - cz
        rho = math.hypot(dx, dz); th = math.atan2(dx, -dz)
        phi = s * th - self.the
        if s * th < 0: phi = math.pi                         # (behind the side centre)
        return rho - self.e, (rho * math.sin(min(phi, math.pi / 2)) if phi > 0 else phi * rho)


def _label(kinds, kind, a):
    """a wedge kind's name: middle, side; the wider of two side kinds: side wide"""
    same = sorted(k[1] for k in kinds if k[0] == kind)
    return ("middle" if kind == "c" else "side") + (" wide" if len(same) > 1 and a == same[-1] else "")


def seat_profile(tread, rise, drop=.6, lip=.16, under=.1):
    """a row of seats across (u out from the orchestra negative, v up from the seat): the seat's top, its front cut back
    `lip` at the foot (the shadow line a row reads by), the block's back carried `lip` on under the next row's foot and
    down `drop` under the row in front; five points, so a row costs ten triangles a segment"""
    return [[r4(-tread - lip), r4(-rise - drop)], [r4(-lip), r4(-rise)], [0, r4(-under)], [0, 0], [r4(-tread - lip), 0]]


def tier(D, name, cav, rows, profile, split=1, whole_end=False, bands=((0, None, 1.5),), gap=.375, about=None, walked=True):
    """the rows of a tier: `rows` [(front radius r, seat y), ...] (middle measure), every wedge of `cav` (cut in `split`)
    drawn ONCE per kind -- middle wedges and side wedges -- as a sweep along each row, ending `gap` metres short of the
    aisle line either side, and placed by instances on every wedge. `bands` (first row, end row, step metres): rows
    grouped so the far rows (longer arcs) take a longer step. Returns the part names."""
    names = []
    kinds = {}
    for reg, mid, a in cav.wedges(split, whole_end):
        kinds.setdefault(("c" if reg == "c" else "s", r4(a)), []).append(cav.place(reg, mid))
    tread = max(-p[0] for p in profile) - .16
    for (kind, a), at in sorted(kinds.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        off = 0.0 if kind == "c" else cav.e
        for i0, i1, step in bands:
            paths = []
            for r, y in rows[i0:i1]:
                rr = r + off; h = a / 2 - math.asin(min(.99, gap / (rr + tread / 2)))
                n = max(1, int(math.ceil(2 * h * rr / step)))
                paths.append([[r4(rr * math.sin(-h + 2 * h * k / n)), r4(y), r4(-rr * math.cos(-h + 2 * h * k / n))] for k in range(n + 1)])
            if not paths: continue
            nm = f"{name} {_label(kinds, kind, a)}{f' {i0 + 1}-{i0 + len(paths)}' if len(bands) > 1 else ''}"
            d = {"type": "sweep", "paths": paths, "step": step, "profile": profile, "at": at}
            if walked: d["walked"] = True
            D.add(nm, d, about if not names else None); names.append(nm)
    return names


def stair_section(levels, start_r, start_y=0.0, steps=2, foot=None, depth=1.0):
    """the outline [[r, y], ...] of a radial stairway climbing the rows: `levels` [(row front r, tread, seat y), ...];
    `steps` steps to a row (the half steps of a Greek theatre), each to the row's own seat; `foot` [(r0, y)] extra steps
    before the first row (into a walkway); the underside `depth` under the line of the nosings"""
    top = [[r4(start_r), r4(start_y)]]
    y0 = start_y
    for r, y in (foot or []):
        top += [[r4(r), r4(top[-1][1])], [r4(r), r4(y)]]; y0 = y
    for r, t, y in levels:
        for k in range(steps):
            yy = y0 + (y - y0) * (k + 1) / steps
            rr = r + t * k / steps
            top += [[r4(rr), r4(top[-1][1])], [r4(rr), r4(yy)]]
        y0 = y
    last_r = levels[-1][0] + levels[-1][1]
    top.append([r4(last_r), r4(y0)])
    # (the underside: straight under the nosings, `depth` down)
    under = [[r4(last_r), r4(y0 - depth - .4)], [r4(start_r), r4(start_y - depth)]]
    # (merge collinear repeats)
    out = []
    for p in top + under:
        if not out or abs(out[-1][0] - p[0]) > 1e-4 or abs(out[-1][1] - p[1]) > 1e-4: out.append(p)
    return out


def stairs(D, name, cav, section, aisles, width=.75, about=None):
    """a stepped `section` (radius, y: middle measure) swept `width` across each aisle line -- one part for the middle's
    aisles, one for the sides' (their radii are e more) -- walked; returns the part names"""
    names = []
    for kind in ("c", "s"):
        at = [cav.place(reg, th) for reg, th in aisles if (reg == "c") == (kind == "c")]
        if not at: continue
        off = 0.0 if kind == "c" else cav.e
        prof = [[r4(r + off), y] for r, y in section]
        nm = f"{name}{'' if kind == 'c' else ' side'}"
        D.add(nm, {"type": "sweep", "path": [[r4(width / 2), 0, 0], [r4(-width / 2), 0, 0]], "step": 50.0, "profile": prof, "walked": True, "at": at},
              about if not names else None)
        names.append(nm)
    return names


def proedria(D, name, cav, r, y, tread, split=1, whole_end=False, gap=.375, back=.6, about=None):
    """the seats of honour on the row at (r, y): a back along each wedge's row (leaning a little) and an arm at each
    end of it, instanced like the wedges; returns the part names"""
    names = []
    kinds = {}
    for reg, mid, a in cav.wedges(split, whole_end):
        kinds.setdefault(("c" if reg == "c" else "s", r4(a)), []).append((reg, mid))
    prof = [[r4(-tread + .04), 0], [r4(-tread + .24), 0], [r4(-tread + .14), r4(back)], [r4(-tread), r4(back)]]
    arms = []
    for (kind, a), where in kinds.items():
        off = 0.0 if kind == "c" else cav.e
        rr = r + off; h = a / 2 - math.asin(gap / (rr + tread / 2))
        n = max(2, int(math.ceil(2 * h * rr / 1.5)))
        nm = f"{name} backs {_label(kinds, kind, a)}"
        D.add(nm, {"type": "sweep", "path": [[r4(rr * math.sin(-h + 2 * h * k / n)), r4(y), r4(-rr * math.cos(-h + 2 * h * k / n))] for k in range(n + 1)],
                   "step": 1.5, "profile": prof, "at": [cav.place(reg, mid) for reg, mid in where]}, about if not names else None)
        names.append(nm)
        for reg, mid in where:
            cx, cz = cav.C[reg]
            for s in (-1, 1):
                th = mid + s * (h - .1 / rr)
                ux, uz = u_of(th); rm = rr + tread / 2 - .1
                arms.append([r4(cx + rm * ux), r4(y), r4(cz + rm * uz), r4(-th)])
    D.add(f"{name} arms", {"type": "box", "width": .16, "length": r4(tread - .3), "height": .32, "at": arms})
    names.append(f"{name} arms")
    return names


def cheeks(D, name, cav, levels, start, aisles, gap=.375, t=.025, about=None):
    """thin plates of the stairs' stone at each side of the aisles, standing just in front of the rows' cut ends: from
    above an aisle then reads as one clean pale stripe, not the seats' end faces showing as dark 'sails' over the half
    steps. `levels` [(row front r, tread, seat y), ...], `start` (r, y) where the first row's cheek begins; its top the
    rows' own sawtooth, its foot a straight line under the half steps. Returns the part names."""
    (r0, y0), top = start, []
    top.append([r4(r0), r4(y0)]); yp = y0
    for r, tr, y in levels:
        top += [[r4(r), r4(yp)], [r4(r), r4(y)], [r4(r + tr), r4(y)]]; yp = y
    rl = levels[-1][0] + levels[-1][1]
    sec = []
    for p in top + [[r4(rl), r4(yp - .55)], [r4(r0), r4(y0 - .55)]]:
        if not sec or abs(sec[-1][0] - p[0]) > 1e-4 or abs(sec[-1][1] - p[1]) > 1e-4: sec.append(p)
    names = []
    for kind in ("c", "s"):
        at = [cav.place(reg, th) for reg, th in aisles if (reg == "c") == (kind == "c")]
        if not at: continue
        off = 0.0 if kind == "c" else cav.e
        nm = f"{name}{'' if kind == 'c' else ' side'}"
        D.add(nm, {"type": "sweep", "paths": [[[r4(gap), 0, 0], [r4(gap - t), 0, 0]], [[r4(-gap + t), 0, 0], [r4(-gap), 0, 0]]], "step": 50.0,
                   "profile": [[r4(r + off), y] for r, y in sec], "at": at}, about if not names else None)
        names.append(nm)
    return names
