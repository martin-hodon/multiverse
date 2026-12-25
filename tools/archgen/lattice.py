"""LATTICE TOWERS (2026-12-23, tokyo_tower.py): a steel tower's legs, shaft and mast as members between stations -- the
chords up the corners, the struts round each station, the braces across each face in a PATTERN that may change with
height -- given as LINES for `bars` parts (kit: 8 triangles a member with `caps: false`), so the caller can colour, size
and leave out members one by one (a stair passing through a leg, the paint's bands).

    from lattice import table, stations, square, lattice, clear_of, band_of

    Wo = table([(0, 49.0), (40, 26.1), ...])                      # a smooth profile of half-widths against height
    ys = stations(1.5, 84.0, lambda y: .7 * (Wo(y) - Wi(y)), fixed=(30.3, 40.0, 53.0))
    L = lattice([square(Wi(y), Wo(y), Wi(y), Wo(y), y) for y in ys], pattern="xh")
    L["chord"], L["strut"], L["brace"]                             # [[x0, y0, z0, x1, y1, z1], ...]

Patterns (each face of each panel, the face from corner a to corner b, bottom station S, top T):
  "x"   both diagonals;                   "xh"  both diagonals and a horizontal through their crossing (K-free X+H);
  "n"   one diagonal, alternating panels  (a Warren zigzag up the face);
  "k"   a chevron: both bottom corners to the top strut's middle (a K/V brace -- the narrow tops of towers);
  "w"   two X side by side (a wide face: the strut's middle a node, a vertical up it);
  "x2"  the great X and, in each half of the panel over and under the horizontal through it, a small X (a secondary lattice);
  "none" chords and struts only.
A section is a closed ring of corners (n >= 3) -- or n == 2, a flat girder (one face).
"""
import bisect, math

r3 = lambda v: round(v, 3)


def table(rows):
    """a smooth curve through (y, value) rows: a cubic Hermite through each span, slopes from the neighbours
    (Catmull-Rom on uneven knots -- the Eiffel Tower's and Tokyo Tower's half-widths); flat beyond the ends"""
    ys = [r[0] for r in rows]; vs = [r[1] for r in rows]; n = len(ys)
    d = [(vs[min(i + 1, n - 1)] - vs[max(i - 1, 0)]) / (ys[min(i + 1, n - 1)] - ys[max(i - 1, 0)]) for i in range(n)]
    def f(y):
        if y <= ys[0]: return vs[0]
        if y >= ys[-1]: return vs[-1]
        i = max(0, min(n - 2, bisect.bisect_right(ys, y) - 1)); h = ys[i + 1] - ys[i]; t = (y - ys[i]) / h
        return ((2 * t**3 - 3 * t**2 + 1) * vs[i] + (t**3 - 2 * t**2 + t) * h * d[i] + (-2 * t**3 + 3 * t**2) * vs[i + 1] + (t**3 - t**2) * h * d[i + 1])
    return f


def stations(y0, y1, step, fixed=(), least=1.5):
    """panel heights from y0 to y1: each `step(y)` above the last (a share of the width there), landing exactly on every
    height of `fixed` that lies between (a band's edge, a deck, where the legs meet); a last sliver merged"""
    fx = sorted(f for f in fixed if y0 + 1e-6 < f < y1 - 1e-6) + [y1]
    out, y = [y0], y0
    for f in fx:
        while f - y > 1e-6:
            n = max(1, round((f - y) / max(least, step(y))))
            y = y + (f - y) / n
            out.append(r3(y))
        y = f; out[-1] = r3(f)
    return out


def square(x0, x1, z0, z1, y):
    """a rectangular section's corners at height y, wound x toward z"""
    return [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]]


def _mid(a, b, t=.5): return [a[k] + (b[k] - a[k]) * t for k in range(3)]


def _line(a, b): return [r3(a[0]), r3(a[1]), r3(a[2]), r3(b[0]), r3(b[1]), r3(b[2])]


def lattice(secs, pattern="x", faces=None, struts=True, top=True, bottom=True):
    """the members of a lattice between the sections `secs` (each a list of corners [x, y, z], all of one count):
    {"chord": [...], "strut": [...], "brace": [...]} as [x0, y0, z0, x1, y1, z1] lines. `pattern` is one name or a
    function (panel index, y) -> name, so the bracing can change up the height; `faces` the faces braced (the index of
    the corner each starts from; None all); `top`/`bottom` whether the end sections get their ring of struts."""
    n = len(secs[0]); nf = 1 if n == 2 else n
    want = (lambda f: True) if faces is None else (lambda f: f in faces)
    out = {"chord": [], "strut": [], "brace": []}
    for c in range(n):
        for S, T in zip(secs, secs[1:]): out["chord"].append(_line(S[c], T[c]))
    if struts:
        for i, S in enumerate(secs):
            if (i == 0 and not bottom) or (i == len(secs) - 1 and not top): continue
            for f in range(nf):
                if want(f): out["strut"].append(_line(S[f], S[(f + 1) % n]))
    for i, (S, T) in enumerate(zip(secs, secs[1:])):
        pat = pattern(i, S[0][1]) if callable(pattern) else pattern
        for f in range(nf):
            if not want(f): continue
            g = (f + 1) % n
            a, b, c, d = S[f], S[g], T[f], T[g]           # bottom left, bottom right, top left, top right
            B = out["brace"]
            if pat in ("x", "xh"):
                B += [_line(a, d), _line(b, c)]
                if pat == "xh": B.append(_line(_mid(a, c), _mid(b, d)))
            elif pat == "n":
                B.append(_line(a, d) if i % 2 == 0 else _line(b, c))
            elif pat == "x2":
                e, g2 = _mid(a, c), _mid(b, d)
                B += [_line(a, d), _line(b, c), _line(e, g2), _line(a, g2), _line(b, e), _line(e, d), _line(g2, c)]
            elif pat == "k":
                m = _mid(c, d); B += [_line(a, m), _line(b, m)]
            elif pat == "w":
                ms, mt = _mid(a, b), _mid(c, d)
                B += [_line(a, mt), _line(ms, c), _line(ms, d), _line(b, mt), _line(ms, mt)]
            elif pat != "none":
                raise ValueError(f"lattice: no pattern {pat!r}")
    return out


def _seg_box(p, q, box):
    """does the segment p-q pass through the box (x0, y0, z0, x1, y1, z1)? (slab test)"""
    t0, t1 = 0.0, 1.0
    for k in range(3):
        d = q[k] - p[k]; lo, hi = box[k], box[k + 3]
        if abs(d) < 1e-12:
            if p[k] < lo or p[k] > hi: return False
            continue
        a, b = (lo - p[k]) / d, (hi - p[k]) / d
        if a > b: a, b = b, a
        t0, t1 = max(t0, a), min(t1, b)
        if t0 > t1: return False
    return True


def clear_of(lines, boxes, w=0.0):
    """(kept, dropped): the lines that do not pass through any box (x0, y0, z0, x1, y1, z1) grown by w/2 -- a stair's
    way and headroom through a leg's bracing"""
    g = [(b[0] - w / 2, b[1] - w / 2, b[2] - w / 2, b[3] + w / 2, b[4] + w / 2, b[5] + w / 2) for b in boxes]
    keep, drop = [], []
    for L in lines:
        p, q = L[:3], L[3:]
        (drop if any(_seg_box(p, q, b) for b in g) else keep).append(L)
    return keep, drop


def band_of(bands, y):
    """the band (y0, y1, colour) a height lies in (the paint's bands), the last one past the top"""
    for b in bands:
        if b[0] <= y < b[1]: return b
    return bands[-1] if y >= bands[-1][1] else bands[0]
