import math
# flib.py -- the fish rework's helpers (2026-11-21, code/tools/creaturegen/rework/fish/).
#
# Every species is AUTHORED AT UNIT LENGTH: the snout's tip at x = +0.5, the tail's tip at x = -0.5 (x forward, y up,
# z to the fish's left), then the whole overlay, the rig and the eyes scaled by the animal's true total length L
# (metres) on writing. Built on sc/sea2/gen/sealib.py (loft, the swimmer's rig, shapes) and finsheet.py (a fin as ONE
# membrane sheet): a body is ~10 trunk ellipsoids, a fin is one outline (one `membrane` shape), not a fan of triangles.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../sc/sea2/gen"))
from sealib import S, loft, smooth_profile, fish_rig, bone_by_x, dumps_def, Rig, tube_part, REPO, add, sub, mul, lerp, norm, cross, dot, arc
from finsheet import mfin

FIN_R = 0.0011          # (a fin's half thickness at unit length: pike 0.9 mm on 80 cm)


def F(pts, color, id, bone="body", mirror=False, smooth=1, r=FIN_R, rays=True, pat=None, frame=None):
    """a fin: ONE membrane through its outline (unit coordinates), its corners rounded once, rays fanning from its root"""
    return mfin([list(p) for p in pts], r, color, bone=bone, id=id, mirror=mirror, smooth=smooth, rays=rays and pat is None, pat=pat, frame=frame)


def bars(xs, y, h, w, color="@bar", depth=0.2, kc=0.006, id="bar", lean=0, taper=None):
    """dark vertical bars painted across the flanks: one flat paint ellipsoid each (x centre, its top-to-bottom reach
    from y with half height h, half width w along the body); `lean` tilts them (deg, + leans the top back)"""
    out = []
    for i, x in enumerate(xs):
        hh = h * (taper[i] if taper else 1)
        out.append(S("ell", id=f"{id}{i}", c=[x, y, 0], r=[w, hh, depth], rot=[0, 0, lean] if lean else None, k=0.001, kc=kc, color=color, op="paint"))
    return out


def scale_shape(s, L):
    s = dict(s)
    for k in ("c", "a", "b"):
        if k in s and isinstance(s[k], list): s[k] = [v * L for v in s[k]]
    if "r" in s:
        s["r"] = [v * L for v in s["r"]] if isinstance(s["r"], list) else s["r"] * L
    for k in ("k", "kc", "len", "base", "tip"):
        if k in s and isinstance(s[k], (int, float)): s[k] = s[k] * L
    if "pts" in s: s["pts"] = [[v * L for v in p] for p in s["pts"]]
    if s.get("frame"):
        f = dict(s["frame"]); f["o"] = [v * L for v in f["o"]]; f["r"] = f["r"] * L; s["frame"] = f
    return s


def scale_eyes(e, L):
    e = dict(e)
    for k in ("at", "from"): e[k] = [v * L for v in e[k]]
    e["r"] = e["r"] * L
    return e


def swimmer_rig(L, XM, XS, XT, hz, body_r, degs=(3, 9, 15)):
    return fish_rig(XM * L, XS * L, XT * L, hz, body_r * L, 0.5 * L, -0.5 * L, degs=degs)


def write(name, L, d, shapes, eyes, cell, tris=(3600, 1200), shade=None, digits=5, extra_sculpt=None):
    """the asset WHOLE: the overlay scaled to L metres, one shape a line, to assets/creatures/sea/<name>.json"""
    sc = {"keep": [], "mesh": {"cell": round(cell * L, 6), "tris": list(tris)}}
    if shade:
        sh = dict(shade); sh["k"] = sh["k"] * L; sh["at"] = sh["at"] * L; sc["shade"] = sh
    sc["shape"] = [scale_shape(s, L) for s in shapes]
    if eyes: sc["eyes"] = scale_eyes(eyes, L)
    if extra_sculpt: sc.update(extra_sculpt)
    d = dict(d); d["sculpt"] = sc
    path = REPO + f"assets/creatures/sea/{name}.json"
    open(path, "w").write(dumps_def(d, digits))
    from collections import Counter
    print("wrote", path, "shapes", len(sc["shape"]), dict(Counter(s["type"] for s in sc["shape"])))


def surf_z(st, x, y, out=0.004):
    """the skin's z at (x, y) on the lofted profile's ellipse (top, bottom, half width), set `out` beyond it (the trunks'
    blend swells the skin a little past the stations)"""
    top, bot, hw = smooth_profile(st, x)
    cy, ry = (top + bot) / 2, max(1e-6, (top - bot) / 2)
    t = min(1.0, abs(y - cy) / ry)
    return hw * math.sqrt(max(0.0, 1 - t * t)) + out


def gape(st, xy, r, id="mouth", color="@dark", inset=1.0, k=0.003, kc=0.0025, front=0.009):
    """the mouth: ONE clean thin dark line along the jaw (2026-11-21: a carved tube drew a ragged torn hole and a painted
    stroke a zig-zag where the mesh snaps to it -- so it is a `horn`, a smooth swept detail laid ON the skin (surf_z),
    tapering to the mouth's corner); xy [(x, y)...] from the snout's tip back, the first on the midline"""
    pts = []
    n = len(xy)
    for i, (x, y) in enumerate(xy):
        rr = r * 0.7 * (1 - 0.5 * i / max(1, n - 1)) if i < n - 1 else 0
        f = 1 - i / max(1, n - 1)                  # (the snout's swell -- its head and jaw shapes -- set further out in front)
        z = 0 if i == 0 else surf_z(st, x, y, 0.004 + front * f) * inset + 0.3 * rr
        pts.append([x + (0.004 if i == 0 else 0), y, z, rr])
    return S("horn", id=id, pts=pts, color=color, mirror=True)
