# bigC_lib.py (2026-11-21, code/tools/creaturegen/rework/bigmam/): helpers for the ungulate rework of the cheap kin [COPIED 2026-12-19 to rework/mammalsA/aung.py for the okapi and saiga]
# (wildebeest, muskox, pronghorn, pony). On dozen/dlib.py (load, scale, shapes by id, save one shape a line, render).
#   lower_body(d, dy, hip_y): legs shortened by dy -- everything above the legs moved down, the leg shapes squeezed
#   shot(path, name, views, close=[(tag, [x, y], dist, side)]): cshot renders plus close-ups aimed at rig points
import sys, os, json, math, re, copy, subprocess
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(CG, "dozen"))
from dlib import *            # noqa: F401,F403,E402
import dlib                   # noqa: E402
OUT = "/home/martin/store/apps/multiverse/temp/shots/species/mammalsA/"
FR = REPO + "assets/creatures/frames/"

def frame(name): return read(FR + name + ".json")
def ev(v, P):
    """a frame value (an expression over the params, a list of them, a gated {when, v}) as numbers"""
    if isinstance(v, str):
        try: return round(eval(v, {}, dict(P)), 5)
        except Exception: return v
    if isinstance(v, list): return [ev(x, P) for x in v]
    if isinstance(v, dict): return {k: (x if k == "when" else ev(x, P)) for k, x in v.items()}
    return v

LEGB = re.compile(r"^(leg|foot)")
def lower_body(d, dy, hip_front, hip_hind, rig=True):
    """the legs shortened by dy (metres): every body/neck/head/tail shape moved down dy; the shapes on the leg bones
    squeezed between the ground and the hip (y' = y * (hip - dy) / hip, each pair its own hip), feet left. The rig
    (when `rig`): rear/front/neck/head/muzzle/nose/ears/eyes/tail lowered, the hips lowered and the upper bones shortened"""
    for s in shapes(d):
        b = s.get("bone") or "body"
        if b.startswith("foot"): continue
        if b.startswith("leg"):
            hy = hip_front if "F" in b[3:5] else hip_hind
            f = (hy - dy) / hy
            for k in ("c", "a", "b"):
                if k in s and isinstance(s[k], list): s[k] = [s[k][0], round(s[k][1] * f, 4), s[k][2]]
            if "pts" in s: s["pts"] = [[p[0], round(p[1] * f, 4)] + list(p[2:]) for p in s["pts"]]
        else:
            move(d, s["id"], dy=-dy)
    e = d["sculpt"].get("eyes")
    if e:
        for k in ("at", "from"): e[k] = [e[k][0], round(e[k][1] - dy, 4), e[k][2]]
    sh = d["sculpt"].get("shade")
    if rig:
        def low(v, idx):
            vv = v["v"] if isinstance(v, dict) else v
            for i in idx: vv[i] = round(vv[i] - dy, 5)
        for k, idx in (("rear", [1]), ("front", [1]), ("neck", [1, 4]), ("head", [1]), ("muzzle", [1, 4]), ("nose", [1]), ("ears", [1, 4]), ("eyes", [1])):
            if k in d: low(d[k], idx)
        L = d["legs"]
        for k in ("front", "hind"):
            hx, hy, hz, up = L[k]
            f = (hy - dy) / hy
            L[k] = [hx, round(hy - dy, 5), hz, round(up * f, 5)]
        T = d.get("tail")
        if T and "c" in T: T["c"] = [T["c"][0], round(T["c"][1] - dy, 5)]
        if T and "path" in T: T["path"] = [[p[0], round(p[1] - dy, 5)] for p in T["path"]]

def rig_from_frame(d, fr, P):
    """the frame's rig fields evaluated at params P written onto d (numbers), unless d has its own"""
    for k in ("rear", "front", "neck", "head", "muzzle", "nose", "ears", "eyes", "legs", "tail"):
        if k in fr:
            base = ev(fr[k], P)
            if k in d and isinstance(d[k], dict) and isinstance(base, dict) and "when" not in base:
                base.update(ev(d[k], P)); d[k] = base
            elif k in d: d[k] = ev(d[k], P)
            else: d[k] = base

LOOKAT = """(() => {{ const v = __assets.assetBox().min.clone(); const at = v.clone().set({ax}, {ay}, {az}), eye = v.clone().set({ex}, {ey}, {ez});
  __assets.nav.lookAt(eye, at); return 1; }})()"""
def shot(path, name, views=("side", "q", "head"), close=(), dress=None):
    """renders: the standard views and close-ups -- each (tag, [x, y] in the rig's side plane, distance, angle deg from
    the front (0 front, 90 side))"""
    extra = []
    for tag, (x, y), dist, ang in close:
        a = math.radians(ang)
        extra.append({"js": LOOKAT.format(ax=0, ay=y, az=x, ex=round(dist * math.sin(a), 3), ey=round(y + dist * .15, 3), ez=round(x + dist * math.cos(a), 3)),
                      "wait": 700, "shot": os.path.join(OUT, f"{name}_{tag}.png")})
    return render(path, name, views=views, out=OUT, dress=dress, extra=extra)

def check(name):
    r = subprocess.run(["node", "check.mjs", "creatures/mammals/" + name], cwd=os.path.dirname(os.path.abspath(__file__)), capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr[-1500:])
