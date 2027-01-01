# sl.py -- the sea-life rework's helpers (2026-12-19, code/tools/creaturegen/rework/sea2/): seahorse, jellyfish, starfish,
# lobster, squid, moray, sunfish, nautilus. A copy of rework/fish/flib.py's helpers (not imported: each group keeps its
# own) plus `chain` (ellipsoids laid along a 3-D centreline, each turned to its tangent) and `index`.
#
# Every species is AUTHORED AT UNIT SIZE (x forward, y up, z to the animal's left) and the overlay, the rig and the eyes
# scaled by L (metres) on writing. Built on sc/sea2/gen/sealib.py (loft, the swimmer's rig, shapes) and finsheet.py (a
# fin as ONE membrane sheet).
import sys, os, json, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../sc/sea2/gen"))
from sealib import S, loft, smooth_profile, fish_rig, bone_by_x, dumps_def, Rig, tube_part, REPO, add, sub, mul, lerp, norm, cross, dot, arc
from finsheet import mfin

FIN_R = 0.0011


def F(pts, color, id, bone="body", mirror=False, smooth=1, r=FIN_R, rays=True, pat=None, frame=None):
    """a fin: ONE membrane through its outline (unit coordinates), its corners rounded, rays fanning from its root"""
    return mfin([list(p) for p in pts], r, color, bone=bone, id=id, mirror=mirror, smooth=smooth, rays=rays and pat is None, pat=pat, frame=frame)


def rot_to(t):
    """Euler XYZ degrees turning an ellipsoid's own x onto the direction t (no roll)"""
    t = norm(t)
    return [0, round(math.degrees(math.atan2(-t[2], t[0])), 3), round(math.degrees(math.asin(max(-1, min(1, t[1])))), 3)]


def chain(pts, color, id, bone=None, over=1.25, k=None, kc=None, pat=None, frame=None, mirror=False):
    """ellipsoids along a centreline: pts [[x, y, z, ry, rz], ...] (ry the half depth -- in the plane of x and y, across
    the tangent --, rz the half width); one ellipsoid per point, its length `over` times the spacing, turned to the local
    tangent. `bone` a name or a function of the point"""
    out = []
    n = len(pts)
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        t = sub(b[:3], a[:3])
        seg = math.dist(a[:3], b[:3]) / (2 if 0 < i < n - 1 else 1)
        rx = max(seg * over, min(p[3], p[4]) * 0.9)
        bn = bone(p) if callable(bone) else bone
        out.append(S("ell", id=f"{id}{i}", bone=bn, c=list(p[:3]), r=[rx, p[3], p[4]], rot=rot_to(t), k=k if k is not None else round(0.35 * min(p[3], p[4]), 5),
                     kc=kc, color=color, pat=pat, frame=frame, mirror=True if mirror else None))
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


def scale_rig(parts, L):
    """a Rig authored at unit size, scaled: the parts' positions and their shapes' sizes"""
    out = []
    for p in parts:
        p = json.loads(json.dumps(p))
        p["pos"] = [v * L for v in p["pos"]]
        sz = p.get("size", {})
        for k, v in list(sz.items()):
            if isinstance(v, list): sz[k] = [x * L for x in v]
            elif isinstance(v, (int, float)) and k != "bulge": sz[k] = v * L
        out.append(p)
    return out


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
    top, bot, hw = smooth_profile(st, x)
    cy, ry = (top + bot) / 2, max(1e-6, (top - bot) / 2)
    t = min(1.0, abs(y - cy) / ry)
    return hw * math.sqrt(max(0.0, 1 - t * t)) + out


def index(names):
    """list the species in assets/index.json -- under the shared lock, by prehistoric/rept.py's index_add only"""
    code = ("import sys; sys.path.insert(0,'code/tools/creaturegen/prehistoric'); import rept; "
            f"rept.index_add({[f'creatures/sea/{n}' for n in names]!r}, 'creatures/sea/')")
    subprocess.run(["flock", "/home/martin/store/apps/multiverse/temp/index.lock", "python3", "-c", code], cwd=REPO, check=True)
