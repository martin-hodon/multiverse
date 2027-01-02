# h2lib.py (2026-12-19) -- helpers for rework/herps2 (axolotl, poison-dart frog, gharial, thorny devil, tuatara, giant
# tortoise): rework/herps/lizlib.py's (the wall lizard's rig, sweep tails, limbs, toes, claws, the skin probe, Marks) used
# as they are, plus this folder's own views() (the framing hshot.py reads) and a few helpers of its own.
import sys, os, math, json, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "herps"))
from lizlib import *
MYDIR = os.path.dirname(os.path.abspath(__file__))
VIEWS = os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(MYDIR)); os.makedirs(VIEWS, exist_ok=True)   # (each one's framing, for hshot.py)
ROOT = "/home/martin/store/apps/multiverse"

def views(name, lo, hi, head, headR):
    json.dump({"box": [lo, hi], "head": head, "headR": headR}, open(os.path.join(VIEWS, name + ".json"), "w"))

def listed(sp):
    """put creatures/<sp> into assets/index.json under the shared lock (the probe needs it listed)"""
    if f'"creatures/{sp}"' in open(ROOT + "/assets/index.json").read(): return
    import subprocess
    d = "creatures/" + sp.rsplit("/", 1)[0] + "/"
    subprocess.run(["flock", "/home/martin/store/apps/multiverse/temp/index.lock", "python3", "-c",
                    "import sys; sys.path.insert(0,'code/tools/creaturegen/prehistoric'); import rept; "
                    f"rept.index_add(['creatures/{sp}'], '{d}')"], cwd=ROOT, check=True)

def skin_frame(n, hint=(1, 0, 0)):
    """two tangents at a skin point of normal n: along the hint projected, and across"""
    a = nrm(sub(hint, mul(n, dot(hint, n))))
    return a, nrm(crs(n, a))

def spike_on(h, n, L, r, lean=(0, 0, 0), sink=None):
    """a conical spike as a horn's points rooted at skin point h along normal n (+ lean), its root sunk under the skin"""
    d = nrm(add(n, lean))
    s = sink if sink is not None else r * 1.2
    a = add(h, d, -s)
    return [add(a, d, (L + s) * t) + [r * (1 - t) ** .9 if t < 1 else 0.0] for t in (0, .3, .6, .85, 1)]

def as_strands(shapes, pre, n=2, sides=5, far=False):
    """SMALL SHARP HORNS MADE STRANDS (2026-12-21, the triangle budget): each horn whose id starts with one of `pre` turned
    in place into a sharp.js STRAND (`strand: true`: n even segments past pts[1], `sides` round, no fair, no flattening)
    -- a thorny devil's 470 spines were 90k of its 105k near triangles (a faired horn's rings bunch at its root), as
    strands ~25 each; NEAR mesh only unless `far` (a few millimetres of spine is under a pixel past the near distance)."""
    for s in shapes:
        if s.get("type") == "horn" and s["id"].startswith(tuple(pre)):
            for key in ("fair", "up", "aspect", "flat"): s.pop(key, None)
            s.update({"strand": True, "n": n, "sides": sides})
            if far: s["far"] = True
