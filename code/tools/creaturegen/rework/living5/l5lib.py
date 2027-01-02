# l5lib.py (2027-01-01): the fifth "living" group's helpers. Everything that reshapes a base is IMPORTED -- dozen/dlib.py (shapes by id),
# rework/carn/clib.py (point maps by region: lift, snout, head_scale, tail_arc ...), living3/hornlib.py (horn lines) -- and a group's
# script (mammals.py, deer.py, sea.py ...) is a list of species, each a function under @sp(path, after): it returns the definition.
#   python3 rework/living5/<group>.py [names]     writes, folds, registers and build-checks them (none: all of the group)
import sys, os, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); CG = os.path.normpath(os.path.join(HERE, "..", "..")); REPO = os.path.normpath(os.path.join(CG, "../../..")) + "/"
sys.path[:0] = [HERE, os.path.join(HERE, "..", "living3"), os.path.join(HERE, "..", "carn")]
from clib import *                         # noqa: F401,F403
from clib import map_shape, region         # noqa: F401
from hornlib import spiral_horn, scimitar  # noqa: F401
sys.path.append(CG); import creaturefold   # noqa: E402
BY = "code/tools/creaturegen/rework/living5/" + os.path.basename(sys.argv[0])
SPECIES = {}


def sp(path, after):
    """a species' function: its path under assets/creatures, the asset it is listed after"""
    def keep(f): SPECIES[path.split("/")[1]] = (path, after, f); return f
    return keep


def tidy(v, nd=6):
    if isinstance(v, float): return round(v, nd)
    if isinstance(v, (list, tuple)): return [tidy(x, nd) for x in v]
    return {k: tidy(x, nd) for k, x in v.items()} if isinstance(v, dict) else v


def put(path, d, after):
    """the definition written folded, listed after its sibling, built once in node"""
    d = {k: v for k, v in d.items() if not k.startswith("_") or k in ("_about", "_coats", "_variants")}
    creaturefold.write(REPO + f"assets/creatures/{path}.json", tidy(d))
    register(path, after); check("creatures/" + path)


def register(path, after):
    if f'"creatures/{path}"' not in open(REPO + "assets/index.json").read():
        subprocess.run([sys.executable, REPO + "code/tools/register.py", "creatures/" + path, "--after", "creatures/" + after], check=True)


def main():
    for name in sys.argv[1:] or SPECIES:
        path, after, f = SPECIES[name]; d = f(); d["name"] = name; put(path, d, after)


def base(path, f=1.0):
    """a base species at f of its size, its notes and looks left behind"""
    d = load(path)
    for k in ("variants", "coats", "_variants", "_coats", "_params", "mount", "_about"): d.pop(k, None)
    d["sculpt"].pop("_about", None)
    return resized(d, f)


def resized(d, f):
    """the whole animal at f of its size: a frame's `s`, what the file says in metres over its frame, the sculpt"""
    if isinstance((d.get("params") or {}).get("s"), (int, float)): d["params"]["s"] *= f
    scale_rig(d, f); scale_sculpt(d["sculpt"], f)
    return d


def slimmer(d, regs, fx=1.0, fy=1.0, fz=1.0):
    """the shapes of those regions thinner or fatter about themselves (ells by axis, cones and tubes by fz)"""
    for s in shapes(d):
        if region(s) not in regs or s.get("op") == "paint": continue
        t = s.get("type", "ell")
        if t == "ell" and isinstance(s["r"], list): s["r"] = [s["r"][0] * fx, s["r"][1] * fy, s["r"][2] * fz]
        elif t == "cone": s["ra"] *= fz; s["rb"] *= fz
        elif t == "tube": s["pts"] = [p[:3] + [p[3] * fz] + p[4:] for p in s["pts"]]


def numbered(d):
    """a frame species' rig as numbers at its own params, so that the regions' point maps can move it"""
    P = {"s": 1, **d["params"]}; n = lambda v: eval(v, {}, P) if isinstance(v, str) else [n(x) for x in v] if isinstance(v, list) else v
    for k in RIG_LISTS:
        if k in d: d[k] = n(d[k])
    for o in (d.get("legs"), d.get("tail")):
        for k in o or {}: o[k] = n(o[k]) if isinstance(o[k], (list, str)) else o[k]
    return d


def horned(id, pts, color, bone="head", mirror=True, **kw):
    return {"id": id, "type": "horn", "bone": bone, "pts": pts, "color": color, **({"mirror": True} if mirror else {}), **kw}


def curve(pts, n=10):
    """a smooth centreline through points of any length (Catmull-Rom), n steps in all"""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(n + 1):
        u = i / n * (len(pts) - 1); k = min(int(u), len(pts) - 2); t = u - k; a, b, c, e = P[k:k + 4]
        out.append([.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in range(len(b))])
    return out


def carry(d, base, deg, tilt=0.0):
    """the neck carried higher: turned `deg` about `base` [x, y] (the neck's shapes the more the nearer they are to the head), the head with
    it and then tipped `tilt` about the neck's end; rig and sculpt alike"""
    n = d["neck"]; end = [n[3], n[4]]; reach = math.dist(base, end)

    def turn(p, o, a):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = p[0] - o[0], p[1] - o[1]
        return [o[0] + x * c - y * s_, o[1] + x * s_ + y * c, *p[2:]]
    joint = turn(end, base, deg); head = lambda p: turn(turn(p, base, deg), joint, tilt); part = lambda p: max(0, min(1, math.dist(base, p[:2]) / reach))
    for s in shapes(d):
        reg = region(s)
        if reg not in ("head", "neck"): continue
        a = deg + tilt if reg == "head" else deg * part(s["c"]) if "c" in s else 0
        map_shape(s, head if reg == "head" else (lambda p: turn(p, base, deg * part(p))))
        if s.get("type", "ell") in ("ell", "box") and a: r = s.get("rot", [0, 0, 0]); s["rot"] = [r[0], r[1], round(r[2] + a, 2)]
    n[3:5] = joint
    for k in ("head", "muzzle", "nose", "ears", "eyes"):
        v = d.get(k)
        if isinstance(v, list): v[:2] = head(v[:2]); v[3:5] = head(v[3:5]) if k in ("muzzle", "ears") and len(v) > 6 else v[3:5]
    for k in ("at", "from"): e = d["sculpt"]["eyes"]; e[k] = head(e[k])


def framed(d):
    """a species of the deer's frame as numbers, with the chest the frame itself has (for the point maps)"""
    d.setdefault("front", ["0.22*s", "0.89*s", 0, "0.5*s", "0.38*s*bulk", "0.28*s*bulk"]); return numbered(d)


def oval_ear(d, H, W, up, side, wide=.42, **kw):
    """the ear's sheet redrawn on its own root: an oval H high and 2 W wide, its broadest at `wide` of the height"""
    s = shape(d, "ear"); r0, r1 = s["root"]; c = [(r0[i] + r1[i]) / 2 for i in range(3)]; E = []
    for i in range(21):
        a = math.pi * (1.14 - 1.28 * i / 20); u, v = math.cos(a) * W, (wide + (1 - wide) * max(-.55, math.sin(a))) * H
        E.append([c[j] + up[j] * v + side[j] * u for j in range(3)])
    s["edge"] = E if math.dist(E[0], r0) < math.dist(E[0], r1) else E[::-1]
    s.pop("corners", None); s.update(kw)
    return lambda v, u=0: [c[j] + up[j] * v * H + side[j] * u * W for j in range(3)]   # (a place on it: shares of its height and half width)
