# xlib.py (2026-12-21) -- the EXTINCT2 group (rework/extinct2/): ammonite, sea scorpion, giganotosaurus, apatosaurus,
# corythosaurus, deinonychus, rhamphorhynchus, ouranosaurus. Each species' script loads its nearest existing asset
# (dozen/dlib.py load), reshapes it and writes the file whole (dlib.save): re-running reproduces it. Nothing new is
# shared here: rework/mesozoic/mlib.py (shift, squash_legs, along, back_line, sail_fin, cone_teeth, tail_fringe,
# feathers_move, tilt, index, check) and rework/sea2/sl.py (chain, rot_to) are imported as they are, only the shots'
# folder pointed at this group's own.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("PREHIST_TMP", "/home/martin/store/apps/multiverse/temp/shots/extinct2/probe")
sys.path.insert(0, os.path.join(HERE, "..", "mesozoic"))
os.makedirs(os.environ["PREHIST_TMP"], exist_ok=True)
import mlib   # noqa: E402
from mlib import *   # noqa: E402,F401,F403
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct2"

def check(names):
    """this folder's check.mjs (the mesozoic one, copied): build each asset, print prims and box"""
    r = subprocess.run(["node", "--import", "../../reg.mjs", "check.mjs"] + names, cwd=HERE, capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-2000:])

def tris(path):
    r = subprocess.run(["node", "--import", "../../reg.mjs", "check.mjs", path.removeprefix("creatures/")], cwd=os.path.join(HERE, "..", "insects"), capture_output=True, text=True)
    print(r.stdout.strip()[-400:], r.stderr[-500:])

def head_scale(d, C, f, fx=None, bone="head", pat=None):
    """every shape on `bone` (or whose id matches `pat`) scaled about C=[x, y] (fx along x, f across), and the sculpt's eyes"""
    fx = f if fx is None else fx
    P = lambda p: [C[0] + (p[0] - C[0]) * fx, C[1] + (p[1] - C[1]) * f, p[2] * f] + list(p[3:])
    for q in shapes(d):
        if not (q.get("bone") == bone if pat is None else re.search(pat, q.get("id", ""))): continue
        for k in ("c", "a", "b"):
            if isinstance(q.get(k), list) and isinstance(q[k][0], (int, float)): q[k] = P(q[k])
        if isinstance(q.get("r"), list): q["r"] = [q["r"][0] * fx, q["r"][1] * f, q["r"][2] * f]
        elif isinstance(q.get("r"), (int, float)): q["r"] *= f
        for k in ("ra", "rb"):
            if k in q: q[k] *= f
        if "pts" in q: q["pts"] = [[C[0] + (p[0] - C[0]) * fx, C[1] + (p[1] - C[1]) * f, p[2] * f] + ([p[3] * f] if len(p) > 3 else []) + list(p[4:]) for p in q["pts"]]
        for k in ("root", "edge"):
            if k in q: q[k] = [P(p[:3]) + list(p[3:]) for p in q[k]]
    e = d["sculpt"].get("eyes")
    if e and pat is None:
        for k in ("at", "from"): e[k] = P(e[k][:3])
        e["r"] *= f
